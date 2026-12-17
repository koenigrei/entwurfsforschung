// Knotenseite: Kopf (Titel, Typ, Status, Tags, Verweise), Tabs Notiz / Claude / Gespräch, Editor mit Vorschau und Bildern,
// Vorschläge zum Knoten (annehmen/ablehnen; nach dem Annehmen wird die Seite frisch gelesen, außer es gibt ungespeicherte Änderungen),
// Verbindungen (eine Liste, beide Richtungen; fehlende Ziele), Konfliktansicht bei 409, Papierkorb mit Bestätigung auf der Seite.
// Markdown wird nur über DOMPurify.sanitize(marked.parse(…)) zu HTML; alle übrigen Inhalte gehen über textContent bzw. el().
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import * as api from './api.js';
import { TYPEN, STATUS, medienPfade, wikilinkIds, wikilinksZuMarkdown, verweisZiel } from './modell.js';
import { el } from './dom.js';
import { verkleinern } from './bild.js';
import { vorschlagZeile } from './vorschlaege.js';

const STATUS_NAME = { keim: 'Keim', in_arbeit: 'in Arbeit', umgesetzt: 'umgesetzt', ruht: 'ruht' };
const TABS = ['notiz', 'claude', 'gespraech'];

let aktiv = null;   // die gerade gezeigte Seite: { id, dirty(), tabWaehlen(t), warnen(ziel), hash(), abbauen() }
let zaehler = 0;

export function markdownHtml(md, id, titel) {
  const text = medienPfade(wikilinksZuMarkdown(md, titel || {}), id);
  return DOMPurify.sanitize(marked.parse(text));
}

function htmlSetzen(box, md, id, titel) {
  box.innerHTML = markdownHtml(md, id, titel);   // bereinigt durch DOMPurify
  for (const a of box.querySelectorAll('a[href^="http"]')) { a.setAttribute('rel', 'noopener noreferrer'); a.setAttribute('target', '_blank'); }
}

function datum(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(s || '');
  return m ? m[3] + '.' + m[2] + '.' + m[1] + (m[4] ? ' ' + m[4] + ':' + m[5] : '') : '';
}

const zeilen = (text) => String(text).split('\n').map((z) => z.trim()).filter(Boolean);
const komma = (text) => String(text).split(',').map((z) => z.trim()).filter(Boolean);
const liste = (x) => (Array.isArray(x) ? x : []);
// Wert aus dem Kopf als Text zum Anzeigen (von Hand geschriebene Werte können alles Mögliche sein).
const roh = (x) => (typeof x === 'string' ? x : x === undefined || x === null ? '' : JSON.stringify(x));
const KOPF_FELDER = ['titel', 'typ', 'status', 'tags', 'verweise'];

// Auswahl mit den bekannten Werten; ein unbekannter Wert aus der Datei bleibt als eigene Option sichtbar und gewählt.
function optionen(werte, aktuell, name) {
  const aus = werte.map((t) => el('option', { value: t, selected: t === aktuell }, name ? name(t) : t));
  if (aktuell !== '' && !werte.includes(aktuell)) aus.unshift(el('option', { value: aktuell, selected: true }, aktuell + ' (unbekannt)'));
  return aus;
}

// Wird von haupt.js benutzt: gibt es ungespeicherte Änderungen, und welcher Knoten ist offen?
export function knotenUngespeichert() { return !!(aktiv && aktiv.dirty()); }
export function knotenSeiteAktiv(id, tab) {
  if (!aktiv || aktiv.id !== id) return false;
  aktiv.tabWaehlen(tab);
  return true;
}
export function knotenVerlassen() { zaehler++; if (aktiv) aktiv.abbauen(); aktiv = null; }

// Bei ungespeicherten Änderungen: Hash zurücksetzen, Warnung auf der Seite zeigen. true = Wechsel blockiert.
export function knotenBlockiert(zielHash) {
  if (!aktiv || !aktiv.dirty()) return false;
  const k = new URLSearchParams(zielHash.slice(1)).get('k');
  if (k === aktiv.id) return false;
  history.replaceState(null, '', location.pathname + location.search + aktiv.hash());
  aktiv.warnen(zielHash);
  return true;
}

window.addEventListener('beforeunload', (e) => {
  if (aktiv && aktiv.dirty()) { e.preventDefault(); e.returnValue = ''; }
});
document.addEventListener('keydown', (e) => {
  if (aktiv && (e.ctrlKey || e.metaKey) && !e.altKey && e.key.toLowerCase() === 's') { e.preventDefault(); aktiv.speichern(); }
});

export async function knotenZeigen(container, id, tab, opt = {}) {
  const mein = ++zaehler;
  if (aktiv) aktiv.abbauen();
  aktiv = null;
  const zurueck = opt.zurueck === 'netz' ? ['#netz', '← Netz'] : ['#liste', '← Liste'];
  const rueck = el('a', { class: 'rueck', href: zurueck[0], text: zurueck[1] });
  container.replaceChildren(rueck, el('p', { class: 'leer', text: 'Lädt …' }));
  let d;
  try {
    [d] = await Promise.all([api.knoten(id), opt.bereit]);
  } catch (e) {
    if (mein !== zaehler) return;
    container.replaceChildren(rueck, el('p', { class: 'meldung', role: 'alert', text: e.status === 404 ? 'Diesen Knoten gibt es nicht (mehr).' : 'Laden fehlgeschlagen: ' + (e.message || 'unbekannter Fehler') }));
    return;
  }
  if (mein !== zaehler) return;

  const zustandKnoten = opt.zustand && Array.isArray(opt.zustand.knoten) ? opt.zustand.knoten : [];
  const indexDa = !!(opt.zustand && opt.zustand.geladen && !opt.zustand.fehler);   // sonst nicht als „fehlt“ markieren
  const titelVon = Object.create(null);   // ohne Prototyp: IDs wie „constructor“ sind keine Treffer
  for (const k of zustandKnoten) titelVon[k.id] = k.titel || k.id;
  const kopf0 = d.kopf || {};
  const s = {
    stand: d.stand, rumpf: d.rumpf || '', konflikt: null, tab: TABS.includes(tab) ? tab : 'notiz',
    verbindungen: liste(kopf0.verbindungen).filter((v) => v && typeof v.ziel === 'string'),
    eingehend: liste(d.eingehend),
  };
  const tabDocs = { claude: liste(d.claude), gespraech: liste(d.gespraech) };

  // ---- Kopf ----
  const titel = el('input', { type: 'text', class: 'titelfeld', 'aria-label': 'Titel', value: kopf0.titel || id, maxlength: '200', autocomplete: 'off' });
  const typ = el('select', {}, optionen(TYPEN, roh(kopf0.typ)));
  const status = el('select', {}, optionen(STATUS, roh(kopf0.status), (t) => STATUS_NAME[t]));
  const tags = el('input', { type: 'text', value: Array.isArray(kopf0.tags) ? kopf0.tags.map(roh).join(', ') : roh(kopf0.tags), autocomplete: 'off' });
  const verweise = el('textarea', { rows: '3' });
  verweise.value = Array.isArray(kopf0.verweise) ? kopf0.verweise.map(roh).join('\n') : roh(kopf0.verweise);
  // Von Hand geschriebene Kopfzeilen, die die App nicht versteht: Hinweis; der Server verweigert dann das Speichern.
  const unklar = liste(d.unklar);
  const unklarBox = unklar.length ? el('div', { class: 'bestaetigung', role: 'alert' },
    el('p', { text: 'Die Kopfdaten dieser Datei wurden von Hand bearbeitet und enthalten Zeilen, die die App nicht versteht. '
      + 'Damit nichts verloren geht, speichert die App diesen Knoten nicht, bis die Datei von Hand berichtigt ist:' }),
    el('pre', { class: 'unklar', text: unklar.join('\n') })) : null;
  const verweisListe = el('ul', { class: 'verweise' });
  const feld = (name, steuer) => el('label', { class: 'feld' }, el('span', { class: 'label', text: name }), steuer);
  const kopfBox = el('div', { class: 'kopffelder' },
    feld('Titel', titel),
    el('div', { class: 'kopfzeile' }, feld('Typ', typ), feld('Status', status), feld('Tags (mit Komma trennen)', tags)),
    feld('Verweise (einer pro Zeile: DOI oder Adresse)', verweise), verweisListe);

  function verweiseRendern() {
    verweisListe.replaceChildren(...zeilen(verweise.value).map((v) => {
      const z = verweisZiel(v);
      return el('li', {}, z.href ? el('a', { href: z.href, target: '_blank', rel: 'noopener noreferrer', text: z.text }) : z.text);
    }));
  }

  // ---- Notiz ----
  const text = el('textarea', { class: 'editor', 'aria-label': 'Text der Notiz', spellcheck: 'true', placeholder: 'Text in Markdown. Mit [[id]] verbindest du Knoten.' });
  text.value = s.rumpf;
  if (unklar.length) text.readOnly = true;   // Speichern wäre ohnehin verweigert; so geht keine Eingabe verloren
  const vorschau = el('div', { class: 'vorschau-text', hidden: true });
  const dateiwahl = el('input', { type: 'file', accept: 'image/jpeg,image/png,image/webp', hidden: true, 'aria-label': 'Bilddatei wählen' });
  const vorschauKnopf = el('button', { type: 'button', class: 'knopf', 'aria-pressed': 'false' }, 'Vorschau');
  const bildKnopf = el('button', { type: 'button', class: 'knopf' }, 'Bild einfügen');
  const bildMeldung = el('span', { class: 'hinweis', role: 'status' });

  function vorschauUmschalten(an) {
    if (an) htmlSetzen(vorschau, text.value, id, titelVon);
    vorschau.hidden = !an;
    text.hidden = an;
    vorschauKnopf.textContent = an ? 'Bearbeiten' : 'Vorschau';
    vorschauKnopf.setAttribute('aria-pressed', String(an));
  }
  vorschauKnopf.addEventListener('click', () => vorschauUmschalten(vorschau.hidden));
  bildKnopf.addEventListener('click', () => dateiwahl.click());
  dateiwahl.addEventListener('change', async () => {
    const datei = dateiwahl.files && dateiwahl.files[0];
    dateiwahl.value = '';
    if (!datei) return;
    bildMeldung.textContent = 'Bild wird vorbereitet …';
    try {
      const { blob, name } = await verkleinern(datei);
      const r = await api.bildHochladen(id, blob, name);
      const alt = r.pfad.split('/').pop().replace(/\.[^.]+$/, '');
      const einfuegen = '![' + alt + '](' + r.pfad + ')';
      vorschauUmschalten(false);
      const a = text.selectionStart, b = text.selectionEnd;
      text.setRangeText(einfuegen, a, b, 'end');
      text.focus();
      bildMeldung.textContent = 'Bild eingefügt.';
      aenderung();
    } catch (e) {
      bildMeldung.textContent = 'Bild nicht eingefügt: ' + (e.message || 'unbekannter Fehler');
    }
  });
  const notizPanel = el('div', { class: 'panel', role: 'tabpanel' },
    el('div', { class: 'werkzeugzeile' }, bildKnopf, vorschauKnopf, bildMeldung, dateiwahl), text, vorschau);

  // ---- Claude und Gespräch ----
  function dokumenteRendern(art) {
    const box = el('div', { class: 'panel dokumente', role: 'tabpanel' });
    const docs = tabDocs[art];
    if (!docs.length) box.append(el('p', { class: 'leer', text: art === 'claude' ? 'Noch keine Stände von Claude.' : 'Noch keine Gespräche.' }));
    for (const doc of docs) {
      const inhalt = el('div', { class: 'vorschau-text' });
      htmlSetzen(inhalt, doc.text || '', id, titelVon);
      box.append(el('article', { class: 'dokument' },
        el('header', {}, el('h3', { text: doc.titel }), el('span', { class: 'label', text: datum(doc.datum) })), inhalt));
    }
    return box;
  }
  const panels = { notiz: notizPanel, claude: dokumenteRendern('claude'), gespraech: dokumenteRendern('gespraech') };
  const beschriftung = { notiz: 'Notiz', claude: 'Claude (' + tabDocs.claude.length + ')', gespraech: 'Gespräch (' + tabDocs.gespraech.length + ')' };
  const tabKnoepfe = {};
  const tabLeiste = el('div', { class: 'tabs', role: 'tablist', 'aria-label': 'Inhalt des Knotens' },
    TABS.map((t) => (tabKnoepfe[t] = el('button', { type: 'button', role: 'tab', class: 'tab', onclick: () => tabWaehlen(t, true) }, beschriftung[t]))));
  function tabWaehlen(t, verlauf) {
    if (!TABS.includes(t)) t = 'notiz';
    s.tab = t;
    for (const n of TABS) {
      const an = n === t;
      tabKnoepfe[n].setAttribute('aria-selected', String(an));
      tabKnoepfe[n].tabIndex = an ? 0 : -1;
      panels[n].hidden = !an;
    }
    if (verlauf) history.replaceState(null, '', location.pathname + location.search + hash());
  }
  const hash = () => '#k=' + id + (s.tab === 'notiz' ? '' : '&tab=' + s.tab);

  // ---- Verbindungen ----
  const verbBox = el('section', { class: 'verbindungen', 'aria-label': 'Verbindungen' });
  const verbMeldung = el('p', { class: 'meldung', role: 'alert' });
  function knotenLink(ziel) {
    const da = !indexDa || ziel in titelVon || ziel === id;
    return [el('a', { href: '#k=' + ziel, text: titelVon[ziel] || ziel }), da ? null : el('span', { class: 'fehlt', text: 'fehlt', title: 'Dieser Knoten existiert nicht (mehr).' })];
  }
  function verbindungenRendern() {
    const inListe = new Set(s.verbindungen.map((v) => v.ziel));
    const imText = wikilinkIds(s.rumpf).filter((z) => !inListe.has(z) && z !== id);
    const aus = el('ul', { class: 'ausgehend' });
    for (const v of s.verbindungen) {
      aus.append(el('li', {}, knotenLink(v.ziel),
        v.von === 'claude' ? el('span', { class: 'marke', text: 'Claude' }) : null,
        v.begruendung ? el('span', { class: 'grund', text: v.begruendung }) : null,
        el('button', { type: 'button', class: 'knopf klein', onclick: () => loesen(v.ziel) }, 'lösen')));
    }
    for (const z of imText) aus.append(el('li', {}, knotenLink(z), el('span', { class: 'grund', text: 'im Text' })));
    // Verbindungen gelten in beide Richtungen: eine Liste. Was beim anderen Knoten eingetragen ist, wird dort gelöst.
    const hier = new Set([...inListe, ...imText]);
    const ein = el('ul', { class: 'eingehend' }, s.eingehend.filter((z) => !hier.has(z)).map((z) => el('li', {}, knotenLink(z),
      el('span', { class: 'grund', text: 'dort eingetragen' }))));
    const leer = !aus.children.length && !ein.children.length;
    verbBox.replaceChildren(...[el('h2', { class: 'label', text: 'Verbindungen' }),
      aus.children.length ? aus : null, ein.children.length ? ein : null,
      leer ? el('p', { class: 'leer', text: 'Keine.' }) : null, verbMeldung].filter(Boolean));
  }
  async function loesen(ziel) {
    verbMeldung.textContent = '';
    try {
      const r = await api.verbindungLoesen(id, ziel, s.stand);
      s.stand = r.stand;
      s.verbindungen = s.verbindungen.filter((v) => v.ziel !== ziel);
      verbindungenRendern();
      if (opt.neuLaden) opt.neuLaden();
    } catch (e) {
      verbMeldung.textContent = e.konflikt ? 'Der Knoten wurde inzwischen geändert. Lade die Seite neu und versuche es noch einmal.' : 'Lösen fehlgeschlagen: ' + (e.message || 'unbekannter Fehler');
    }
  }

  // ---- Vorschläge zu diesem Knoten ----
  // Nach dem Annehmen hat der Server den Kopf geändert: ohne offene Bearbeitung liest die Seite neu, sonst bleibt die Bearbeitung
  // unberührt und ein Hinweis erscheint (das nächste Speichern zeigt dann den üblichen Abgleich bei Konflikt).
  const vorBox = el('section', { class: 'vorschlaege', 'aria-label': 'Vorschläge' });
  function vorschlaegeRendern() {
    const meine = liste(opt.zustand && opt.zustand.vorschlaege).filter((v) => v && v.status === 'offen' && liste(v.knoten).includes(id));
    const teile = [];
    if (opt.meldung) teile.push(el('p', { class: 'hinweis', role: 'status', text: opt.meldung }));
    if (meine.length) {
      teile.push(el('h2', { class: 'label', text: 'Vorschläge' }));
      const nachher = (r) => {
        if (r.status !== 'angenommen') return;
        if (!dirty()) { knotenZeigen(container, id, s.tab, { ...opt, meldung: r.text }); return; }
        vorBox.append(el('p', { class: 'meldung', role: 'status',
          text: 'Der Knoten wurde auf dem Server geändert. Deine ungespeicherten Änderungen bleiben unberührt; beim Speichern erscheint, falls nötig, der Abgleich.' }));
      };
      teile.push(el('ul', { class: 'vorschlagliste' }, meine.map((v) => vorschlagZeile(v, titelVon, opt.entscheiden || (async () => ({ fehler: 'Nicht möglich.' })), nachher))));
    }
    vorBox.hidden = !teile.length;
    vorBox.replaceChildren(...teile);
  }

  // ---- Speichern, Änderungen, Konflikt ----
  const formular = () => ({ titel: titel.value.trim(), typ: typ.value, status: status.value, tags: komma(tags.value), verweise: zeilen(verweise.value), rumpf: text.value });
  let basis = JSON.stringify(formular());
  let kopfStart = formular();   // gesendet werden nur Kopffelder, die sich seitdem geändert haben
  const dirty = () => JSON.stringify(formular()) !== basis;
  const stand = el('span', { class: 'hinweis', role: 'status' });
  const meldung = el('p', { class: 'meldung', role: 'alert' });
  const speichernKnopf = el('button', { type: 'button', class: 'knopf haupt', onclick: () => speichern() }, 'Speichern');
  if (unklar.length) speichernKnopf.disabled = true;
  const konfliktBox = el('div', {});
  const warnBox = el('div', {});

  function aenderung() {
    stand.textContent = dirty() ? 'Ungespeicherte Änderungen' : '';
    verweiseRendern();
  }
  for (const f of [titel, typ, status, tags, verweise, text]) { f.addEventListener('input', aenderung); f.addEventListener('change', aenderung); }

  async function speichern(ueberStand) {
    meldung.textContent = '';
    const f = formular();
    if (!f.titel) { meldung.textContent = 'Der Titel darf nicht leer sein.'; titel.focus(); return false; }
    speichernKnopf.disabled = true;
    try {
      const kopf = {};
      for (const k of KOPF_FELDER) if (JSON.stringify(f[k]) !== JSON.stringify(kopfStart[k])) kopf[k] = f[k];
      const r = await api.speichern(id, kopf, f.rumpf, ueberStand || s.stand);
      s.stand = r.stand;
      kopfStart = f;
      s.rumpf = f.rumpf;
      basis = JSON.stringify(f);
      s.konflikt = null;
      konfliktBox.replaceChildren();
      stand.textContent = 'Gespeichert';
      titelVon[id] = f.titel;
      verbindungenRendern();
      if (opt.neuLaden) opt.neuLaden();
      speichernKnopf.disabled = unklar.length > 0;
      return true;
    } catch (e) {
      if (e && e.konflikt && e.aktuell) { konfliktZeigen(e.aktuell); return false; }
      meldung.textContent = 'Speichern fehlgeschlagen: ' + ((e && e.message) || 'unbekannter Fehler');
      speichernKnopf.disabled = unklar.length > 0;
      return false;
    }
  }

  function konfliktZeigen(aktuell) {
    s.konflikt = aktuell;
    const f = formular();
    const k = aktuell.kopf || {};
    const spalte = (name, t, ty, st, tg, rumpf) => el('div', { class: 'spalte' },
      el('div', { class: 'label', text: name }), el('h3', { text: t }),
      el('p', { class: 'hinweis', text: [ty, STATUS_NAME[st] || st, liste(tg).join(', ')].filter(Boolean).join(' · ') }),
      el('div', { class: 'rumpf', text: rumpf }));
    konfliktBox.replaceChildren(el('section', { class: 'konflikt', role: 'alert' },
      el('h2', { text: 'Der Knoten wurde inzwischen woanders geändert' }),
      el('div', { class: 'spalten' },
        spalte('Meine Fassung', f.titel, f.typ, f.status, f.tags, f.rumpf),
        spalte('Fassung auf dem Server', k.titel || id, k.typ, k.status, k.tags, aktuell.rumpf || '')),
      el('div', { class: 'knoepfe' },
        el('button', { type: 'button', class: 'knopf haupt', onclick: () => speichern(aktuell.stand) }, 'Meine behalten'),
        el('button', { type: 'button', class: 'knopf', onclick: async () => { basis = JSON.stringify(formular()); await knotenZeigen(container, id, s.tab, opt); } }, 'Server übernehmen'))));
    speichernKnopf.disabled = unklar.length > 0;
    konfliktBox.scrollIntoView({ block: 'nearest' });
  }

  // ---- Eingang: Notiz wartet auf Claude; Reinhard kann sie von Hand abhaken ----
  const eingangBox = el('div', {});
  if (kopf0.bearbeitet === false) {
    const eingangMeldung = el('p', { class: 'meldung', role: 'alert' });
    const abhaken = el('button', { type: 'button', class: 'knopf', onclick: async () => {
      eingangMeldung.textContent = '';
      abhaken.disabled = true;
      try {
        const r = await api.speichern(id, { bearbeitet: true }, s.rumpf, s.stand);
        s.stand = r.stand;
        eingangBox.replaceChildren();
        if (opt.neuLaden) opt.neuLaden();
      } catch (e) {
        abhaken.disabled = false;
        if (e && e.konflikt && e.aktuell) konfliktZeigen(e.aktuell);
        else eingangMeldung.textContent = 'Markieren fehlgeschlagen: ' + ((e && e.message) || 'unbekannter Fehler');
      }
    } }, 'Als bearbeitet markieren');
    eingangBox.append(el('div', { class: 'bestaetigung eingang', role: 'status' },
      el('p', { text: 'Eingang: Diese Notiz wartet darauf, dass Claude sie zusammenfasst und verbindet.' }), abhaken, eingangMeldung));
  }

  // ---- Papierkorb ----
  const papierBox = el('div', {});
  function papierkorbFragen() {
    papierBox.replaceChildren(el('div', { class: 'bestaetigung', role: 'alert' },
      el('p', { text: 'Wirklich in den Papierkorb? Die Datei bleibt auf dem Server erhalten, taucht aber nicht mehr auf. Verbindungen anderer Knoten zu diesem Knoten werden gelöst (gesichert im Papierkorb).' }),
      el('button', { type: 'button', class: 'knopf haupt', onclick: async () => {
        try {
          await api.papierkorb(id);
          basis = JSON.stringify(formular());
          if (opt.neuLaden) await opt.neuLaden();
          location.hash = zurueck[0];
        } catch (e) { meldung.textContent = 'Papierkorb fehlgeschlagen: ' + (e.message || 'unbekannter Fehler'); }
      } }, 'Ja, in den Papierkorb'),
      el('button', { type: 'button', class: 'knopf', onclick: () => papierBox.replaceChildren() }, 'Abbrechen')));
  }

  // ---- Warnung vor dem Verlassen ----
  function warnen(ziel) {
    const weiter = () => { basis = JSON.stringify(formular()); location.hash = ziel; };
    warnBox.replaceChildren(el('div', { class: 'bestaetigung', role: 'alert' },
      el('p', { text: 'Du hast ungespeicherte Änderungen. Was soll damit geschehen?' }),
      el('button', { type: 'button', class: 'knopf haupt', onclick: async () => { if (await speichern()) weiter(); } }, 'Speichern und weiter'),
      el('button', { type: 'button', class: 'knopf', onclick: weiter }, 'Verwerfen und weiter'),
      el('button', { type: 'button', class: 'knopf', onclick: () => warnBox.replaceChildren() }, 'Hier bleiben')));
    warnBox.scrollIntoView({ block: 'nearest' });
  }

  // ---- Zusammenbau ----
  container.replaceChildren(rueck, warnBox, ...[unklarBox].filter(Boolean), kopfBox, vorBox, eingangBox, tabLeiste, konfliktBox, ...TABS.map((t) => panels[t]),
    el('div', { class: 'leiste-unten' }, speichernKnopf, stand,
      el('button', { type: 'button', class: 'knopf gefahr', onclick: papierkorbFragen }, 'In den Papierkorb')),
    meldung, papierBox, verbBox);
  tabWaehlen(s.tab, false);
  verweiseRendern();
  verbindungenRendern();
  vorschlaegeRendern();
  aktiv = { id, dirty, tabWaehlen: (t) => tabWaehlen(t, false), warnen, hash, speichern, abbauen: () => {} };
}
