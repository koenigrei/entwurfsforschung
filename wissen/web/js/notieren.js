// Dialoge zum Notieren: Schnellnotiz und Vorschau für den Link-Rückfall (#neu=…, aus einem Diktat im Claude-Projekt).
// Die Schnellnotiz hält ihren Text als Entwurf im Browser (sessionStorage), fragt vor dem Verwerfen auf der Seite nach
// (Abbrechen, Escape, Zurück-Geste) und sperrt „Speichern“, solange gespeichert wird.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import { TYPEN } from './modell.js';
import * as api from './api.js';
import { el } from './dom.js';

// darfZu(): false hält den Dialog bei Escape und der Zurück-Geste (Android) offen; beide lösen „cancel“ aus.
function dialogOeffnen(titel, inhalt, knoepfe, beiSchliessen, darfZu) {
  const meldung = el('p', { class: 'meldung', role: 'alert' });
  const d = el('dialog', { class: 'dialog', 'aria-label': titel },
    el('h2', { text: titel }), inhalt, meldung, el('div', { class: 'knoepfe' }, knoepfe));
  d.addEventListener('close', () => { d.remove(); if (beiSchliessen) beiSchliessen(); });
  d.addEventListener('cancel', (e) => { if (darfZu && !darfZu()) e.preventDefault(); });
  document.body.append(d);
  d.showModal();
  d.zeigeFehler = (text) => { meldung.textContent = text; };
  return d;
}

const knopf = (text, onclick, klasse) => el('button', { type: 'button', class: klasse || 'knopf', onclick }, text);

// Ohne Titel werden die ersten 60 Zeichen des Texts (Leerraum zusammengezogen) zum Titel.
export function titelAusText(text) {
  return Array.from(text.replace(/\s+/g, ' ').trim()).slice(0, 60).join('').trim();
}

const ENTWURF = 'wissen.schnellnotiz.entwurf';
// Der Entwurf liegt in sessionStorage; ein alter Entwurf aus localStorage (früherer Stand) wird einmal übernommen und dort gelöscht.
function entwurfLesen() {
  let alt = '';
  try { alt = localStorage.getItem(ENTWURF) || ''; if (alt) localStorage.removeItem(ENTWURF); } catch (e) { /* kein Speicher */ }
  try {
    const jetzt = sessionStorage.getItem(ENTWURF) || '';
    if (jetzt) return jetzt;
    if (alt) sessionStorage.setItem(ENTWURF, alt);
  } catch (e) { /* kein Speicher */ }
  return alt;
}
function entwurfSchreiben(text) {
  try { if (text.trim()) sessionStorage.setItem(ENTWURF, text); else sessionStorage.removeItem(ENTWURF); } catch (e) { /* ohne Speicher: kein Entwurf */ }
}

export function schnellnotiz(beiAngelegt) {
  const feld = el('textarea', { rows: '6', 'aria-label': 'Text der Notiz', placeholder: 'Was ist dir eingefallen?' });
  feld.value = entwurfLesen();
  feld.addEventListener('input', () => entwurfSchreiben(feld.value));
  let d;
  let laeuft = false;
  const frage = el('div', { class: 'bestaetigung', role: 'alert', hidden: true },
    el('p', { text: 'Die Notiz verwerfen? Der Text geht dann verloren.' }),
    knopf('Verwerfen', () => { entwurfSchreiben(''); d.close(); }, 'knopf haupt'),
    knopf('Weiter schreiben', () => { frage.hidden = true; feld.focus(); }));
  // Schließen ohne Rückfrage nur, wenn nichts verloren geht; sonst die Frage auf der Seite zeigen.
  const darfZu = () => {
    if (laeuft) return false;
    if (!feld.value.trim()) return true;
    frage.hidden = false;
    return false;
  };
  const speichernKnopf = knopf('Speichern', () => speichern(), 'knopf haupt');
  async function speichern() {
    if (laeuft) return;
    const text = feld.value.trim();
    if (!text) { d.zeigeFehler('Bitte einen Text eingeben.'); feld.focus(); return; }
    d.zeigeFehler('');
    frage.hidden = true;
    laeuft = true;
    speichernKnopf.disabled = true;
    feld.readOnly = true;
    try {
      const r = await api.anlegen({
        titel: titelAusText(text), typ: 'idee', rumpf: text, herkunft: 'web', bearbeitet: false,
      });
      entwurfSchreiben('');
      laeuft = false;
      d.close();
      await beiAngelegt(r.id);
    } catch (e) {
      d.zeigeFehler('Speichern fehlgeschlagen: ' + (e.message || 'unbekannter Fehler') + '. Der Text bleibt als Entwurf erhalten.');
    } finally {
      laeuft = false;
      feld.readOnly = false;
      speichernKnopf.disabled = false;
    }
  }
  d = dialogOeffnen('Schnell notieren', el('div', { class: 'felder' }, feld, frage),
    [knopf('Abbrechen', () => { if (darfZu()) d.close(); }), speichernKnopf], null, darfZu);
  feld.focus();
  return d;
}

// Prüft das Objekt aus dem Link und macht daraus Felder für api.anlegen; null, wenn nichts Brauchbares darin steht.
export function neuFelder(o) {
  if (!o || typeof o !== 'object') return null;
  const s = (x) => (typeof x === 'string' ? x : '');
  const text = s(o.text), gespraech = s(o.gespraech);
  const titel = s(o.titel).trim().slice(0, 200) || titelAusText(text);
  if (!titel) return null;
  return {
    titel, typ: TYPEN.includes(o.typ) ? o.typ : 'idee',
    tags: (Array.isArray(o.tags) ? o.tags : []).filter((t) => typeof t === 'string' && t.trim()).map((t) => t.trim()),
    rumpf: text, gespraech, herkunft: 'diktat', bearbeitet: false,
  };
}

export function neuVorschau(obj, beiAngelegt, beiVerwerfen) {
  const felder = neuFelder(obj);
  let d;
  if (!felder) {
    d = dialogOeffnen('Neuer Knoten', el('p', { text: 'Der Link ist nicht lesbar.' }), [knopf('Schließen', () => d.close())], beiVerwerfen);
    return d;
  }
  const zeile = (name, wert) => (wert ? el('p', { class: 'vorschau' }, el('span', { class: 'label', text: name }), wert) : null);
  const inhalt = el('div', { class: 'felder' },
    el('p', { class: 'vorschau-titel', text: felder.titel }),
    zeile('Typ', felder.typ), zeile('Tags', felder.tags.join(', ')),
    felder.rumpf ? el('p', { class: 'vorschau' }, el('span', { class: 'label', text: 'Text' }), el('span', { class: 'block', text: felder.rumpf })) : null,
    felder.gespraech ? el('p', { class: 'vorschau' }, el('span', { class: 'label', text: 'Gespräch' }), el('span', { class: 'block', text: felder.gespraech })) : null);
  let angelegt = false;
  let laeuft = false;
  const anlegenKnopf = knopf('Anlegen', () => anlegen(), 'knopf haupt');
  async function anlegen() {
    if (laeuft || angelegt) return;
    d.zeigeFehler('');
    laeuft = true;
    anlegenKnopf.disabled = true;
    try {
      const r = await api.anlegen(felder);
      angelegt = true;
      d.close();
      await beiAngelegt(r.id, felder.gespraech ? 'gespraech' : 'notiz');
    } catch (e) {
      d.zeigeFehler('Anlegen fehlgeschlagen: ' + (e.message || 'unbekannter Fehler'));
    } finally {
      laeuft = false;
      anlegenKnopf.disabled = false;
    }
  }
  d = dialogOeffnen('Neuer Knoten aus dem Gespräch', inhalt,
    [knopf('Verwerfen', () => d.close()), anlegenKnopf], () => { if (!angelegt) beiVerwerfen(); }, () => !laeuft);
  return d;
}
