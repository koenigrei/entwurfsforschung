// Zugriff auf api.php (JSON). Alle Schreibzugriffe senden X-Wissen: 1; ein 409 beim Speichern wird zu {konflikt: true, aktuell}.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
const BASIS = 'api.php';

async function antwort(r) {
  let d = null;
  try { d = await r.json(); } catch (e) { d = null; }
  if (r.status === 409) throw { konflikt: true, aktuell: d && d.aktuell };
  if (!r.ok) throw Object.assign(new Error((d && d.fehler) || 'Fehler ' + r.status), { status: r.status });
  return d;
}

const lesen = (abfrage) => fetch(BASIS + '?' + new URLSearchParams(abfrage), { credentials: 'same-origin' }).then(antwort);

const schreiben = (koerper) => fetch(BASIS, {
  method: 'POST', credentials: 'same-origin',
  headers: { 'Content-Type': 'application/json', 'X-Wissen': '1' },
  body: JSON.stringify(koerper),
}).then(antwort);

export const uebersicht = () => lesen({ aktion: 'uebersicht' });
export const knoten = (id) => lesen({ aktion: 'knoten', id });
export const suche = (q, typ, tag) => lesen({ aktion: 'suche', q: q || '', typ: typ || '', tag: tag || '' });
export const anlegen = (felder) => schreiben({ aktion: 'anlegen', ...felder });
export const speichern = (id, kopf, rumpf, stand) => schreiben({ aktion: 'speichern', id, kopf, rumpf, stand });
export const verbinden = (id, ziel, begruendung) => schreiben({ aktion: 'verbinden', id, ziel, begruendung: begruendung || '' });
export const verbindungLoesen = (id, ziel, stand) => schreiben({ aktion: 'verbindung_loesen', id, ziel, stand });
export const ansichtSpeichern = (positionen) => schreiben({ aktion: 'ansicht', name: 'frei', positionen });
export const vorschlaege = () => lesen({ aktion: 'vorschlaege' });
export const vorschlagEntscheiden = (id, entscheidung) => schreiben({ aktion: 'vorschlag_entscheiden', id, entscheidung });
export const papierkorb = (id) => schreiben({ aktion: 'papierkorb', id });

export function bildHochladen(id, blob, name) {
  const f = new FormData();
  f.append('id', id);
  f.append('datei', blob, name || 'bild');
  return fetch(BASIS + '?aktion=medium', { method: 'POST', credentials: 'same-origin', headers: { 'X-Wissen': '1' }, body: f }).then(antwort);
}

export const mediumUrl = (id, datei) => BASIS + '?' + new URLSearchParams({ aktion: 'medium', id, datei });
