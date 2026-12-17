// Einstieg der Oberfläche: Navigation per Hash (#liste, #netz, #k=<id>[&tab=…], #neu=…), Laden der Übersicht, Kopfleiste.
// Die Übersicht wird regelmäßig neu geholt, solange die Seite sichtbar ist: Knoten aus dem Diktat erscheinen ohne Neuladen.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import * as api from './api.js';
import { neuLinkLesen, uebersichtVergleichen } from './modell.js';
import { listeRendern } from './liste.js';
import { netzZeigen } from './netz.js';
import { knotenZeigen, knotenSeiteAktiv, knotenBlockiert, knotenVerlassen } from './knoten.js';
import { schnellnotiz, neuVorschau } from './notieren.js';
import { PROJEKT_LINK } from './einstellungen.js';

// suche: Volltext-Treffer des Servers zum Suchtext q ({q, treffer: Map(id -> Ausschnitt)}) oder null.
// neu: IDs, die beim letzten Nachsehen dazugekommen sind (kurz hervorgehoben).
const zustand = { knoten: [], ansichten: {}, geladen: false, filter: { typ: '', tag: '', status: '', text: '' }, suche: null, ansicht: '', fehler: '', neu: new Set() };
window.__wissen = { zustand, cy: null };

const $ = (id) => document.getElementById(id);
const ANSICHTEN = ['liste', 'netz', 'knoten'];

function hashLesen() {
  const h = location.hash || '';
  if (h.startsWith('#neu=')) return { ansicht: zustand.ansicht && zustand.ansicht !== 'knoten' ? zustand.ansicht : 'liste', neu: h };
  const p = new URLSearchParams(h.slice(1));
  if (p.get('k')) return { ansicht: 'knoten', id: p.get('k'), tab: p.get('tab') || 'notiz' };
  if (h === '#netz') return { ansicht: 'netz' };
  if (h === '#liste') return { ansicht: 'liste' };
  return { ansicht: null };
}

async function laden() {
  try {
    const d = await api.uebersicht();
    zustand.knoten = Array.isArray(d.knoten) ? d.knoten : [];
    zustand.ansichten = d.ansichten || {};
    zustand.fehler = '';
  } catch (e) {
    zustand.fehler = e.message || 'Laden fehlgeschlagen';
  }
  zustand.geladen = true;
  zeichnen();
}

// Nachsehen: holt die Übersicht still und zeichnet nur, wenn sich etwas geändert hat. Fehler (kurz offline,
// Anmeldung abgelaufen) bleiben still; die gezeigten Daten gelten weiter. Ergebnis: true, wenn neu gezeichnet wurde.
const NACHSEHEN_MS = 20000;
const HERVORHEBEN_MS = 8000;
let nachsehenLaeuft = null;
let zuletztNachgesehen = 0;
let neuZeit = null;
function nachsehen() {
  if (!zustand.geladen) return Promise.resolve(false);
  if (nachsehenLaeuft) return nachsehenLaeuft;
  zuletztNachgesehen = Date.now();
  nachsehenLaeuft = (async () => {
    let d;
    try { d = await api.uebersicht(); } catch (e) { return false; }
    const knoten = Array.isArray(d && d.knoten) ? d.knoten : [];
    const v = uebersichtVergleichen(zustand.knoten, knoten);
    if (!v.geaendert && !zustand.fehler) return false;
    zustand.knoten = knoten;
    // Die eigenen Positionen der Ansicht „frei“ bleiben: sie werden gerade vielleicht noch gespeichert.
    const frei = zustand.ansichten && zustand.ansichten.frei;
    zustand.ansichten = Object.assign({}, (d && d.ansichten) || {}, frei ? { frei } : {});
    zustand.fehler = '';
    zustand.neu = new Set(v.neu);
    clearTimeout(neuZeit);
    if (v.neu.length) neuZeit = setTimeout(() => { zustand.neu = new Set(); }, HERVORHEBEN_MS);
    zeichnen();
    return true;
  })().finally(() => { nachsehenLaeuft = null; });
  return nachsehenLaeuft;
}
window.__wissen.nachsehen = nachsehen;

function sichtbar() { return document.visibilityState !== 'hidden'; }
function nachsehenBeiRueckkehr() {
  // Zurück in den Tab oder das Fenster (etwa vom Claude-Chat): sofort, aber nicht mehrmals in drei Sekunden.
  if (sichtbar() && Date.now() - zuletztNachgesehen > 3000) nachsehen();
}

function zeichnen() {
  $('fehler').textContent = zustand.fehler;
  $('fehler').hidden = !zustand.fehler;
  if (zustand.geladen) listeRendern($('liste'), zustand, zeichnen);
  netzSicherstellen();
}

let netz = null;
let netzKnoten = null;
function netzSicherstellen() {
  if (zustand.ansicht !== 'netz' || !zustand.geladen) return;
  const box = $('netz');
  if (netz && netzKnoten === zustand.knoten) { netz.cy.resize(); netz.filterSetzen(zustand.filter); return; }
  if (netz && zustand.knoten.length) {
    // Neue Übersicht bei bestehendem Netz: Knoten und Kanten abgleichen, Ansicht und Positionen bleiben.
    netzKnoten = zustand.knoten;
    netz.aktualisieren(zustand.neu);
    netz.cy.resize();
    netz.filterSetzen(zustand.filter);
    return;
  }
  if (netz) { netz.zerstoeren(); netz = null; }
  netzKnoten = zustand.knoten;
  if (!zustand.knoten.length) {
    box.replaceChildren();
    const p = document.createElement('p');
    p.className = 'leer';
    p.textContent = zustand.fehler ? 'Die Knoten konnten nicht geladen werden. Bitte die Seite neu laden.' : 'Noch keine Knoten. Mit „Schnell notieren“ entsteht der erste.';
    box.append(p);
    window.__wissen.cy = null;
    return;
  }
  netz = netzZeigen(box, zustand, { beiOeffnen: (id) => { location.hash = '#k=' + id; }, beiAenderung: () => laden() });
}

let neuOffen = false;
let bereit = Promise.resolve();   // erste Übersicht geladen (die Knotenseite braucht die Titel)
let zurueckZu = 'liste';   // Rücklink der Knotenseite: zuletzt gesehene Listen- oder Netzansicht
function route() {
  if (knotenBlockiert(location.hash)) return;
  let r = hashLesen();
  if (r.ansicht === null) {
    const ziel = window.innerWidth < 700 ? '#liste' : '#netz';
    history.replaceState(null, '', location.pathname + location.search + ziel);
    r = hashLesen();
  }
  zustand.ansicht = r.ansicht;
  for (const a of ANSICHTEN) $(a).hidden = a !== r.ansicht;
  for (const l of document.querySelectorAll('[data-ansicht]')) {
    if (l.dataset.ansicht === r.ansicht) l.setAttribute('aria-current', 'page'); else l.removeAttribute('aria-current');
  }
  if (r.ansicht === 'liste' || r.ansicht === 'netz') zurueckZu = r.ansicht;
  if (r.ansicht === 'knoten') {
    if (!knotenSeiteAktiv(r.id, r.tab)) knotenZeigen($('knoten'), r.id, r.tab, { zustand, bereit, zurueck: zurueckZu, neuLaden: laden });
  } else {
    knotenVerlassen();
  }
  netzSicherstellen();
  if (r.neu && !neuOffen) {
    neuOffen = true;
    neuVorschau(neuLinkLesen(r.neu), async (id, tab) => {
      neuOffen = false;
      await laden();
      // Den #neu=-Eintrag ersetzen: „Zurück“ öffnet die Vorschau sonst noch einmal (und legt doppelt an).
      history.replaceState(null, '', location.pathname + location.search + '#k=' + id + '&tab=' + tab);
      route();
    }, () => { neuOffen = false; history.replaceState(null, '', location.pathname + location.search + '#' + (zustand.ansicht || 'liste')); route(); });
  }
}

// Suche: Die Liste filtert nach kurzer Pause lokal (Titel, Tags, Kurztext), nicht bei jedem Tastendruck neu.
// Ab zwei Zeichen fragt sie zusätzlich den Server (Volltext); seine Treffer kommen dazu, Typ, Tag und Status gelten weiter.
let listeZeit = null;
let sucheZeit = null;
let sucheNr = 0;
function suchen(wert) {
  zustand.filter.text = wert;
  if (zustand.ansicht !== 'liste') location.hash = '#liste';
  clearTimeout(listeZeit);
  listeZeit = setTimeout(zeichnen, 120);
  clearTimeout(sucheZeit);
  const nr = ++sucheNr;
  const q = wert.trim();
  if (q.length < 2) { zustand.suche = null; return; }
  sucheZeit = setTimeout(async () => {
    try {
      const d = await api.suche(q);
      if (nr !== sucheNr) return;   // inzwischen weitergetippt
      const treffer = new Map();
      for (const t of Array.isArray(d && d.treffer) ? d.treffer : []) {
        if (t && typeof t.id === 'string') treffer.set(t.id, typeof t.treffer === 'string' ? t.treffer : '');
      }
      zustand.suche = { q, treffer };
      clearTimeout(listeZeit);
      zeichnen();
    } catch (err) {
      // Volltext nicht erreichbar: der lokale Filter bleibt.
    }
  }, 250);
}

function start() {
  if (PROJEKT_LINK) {
    const a = $('idee-erzaehlen');
    a.href = PROJEKT_LINK;
    a.hidden = false;
  }
  $('schnell').addEventListener('click', () => schnellnotiz(async () => { await laden(); }));
  $('suche').addEventListener('input', (e) => suchen(e.target.value));
  window.addEventListener('hashchange', route);
  bereit = laden();
  route();
  setInterval(() => { if (sichtbar()) nachsehen(); }, NACHSEHEN_MS);
  document.addEventListener('visibilitychange', nachsehenBeiRueckkehr);
  window.addEventListener('focus', nachsehenBeiRueckkehr);
}

start();
