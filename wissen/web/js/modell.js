// Reine Logik des Wissensmanagements (kein DOM): Typen, Netz-Elemente, Filter, Positionen, Link-Rückfall, Bildpfade.
// Geprüft mit node --test (modell.test.mjs).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0

export const TYPEN = ['idee', 'konzept', 'quelle', 'technik', 'algorithmus', 'arbeitspapier', 'antrag'];
export const STATUS = ['keim', 'in_arbeit', 'umgesetzt', 'ruht'];

// Formen aus Cytoscape; Farben ohne Füllung-Zwang, in Liste und Netz als Kennfarbe genutzt (hell/dunkel tauglich).
export const TYP_STIL = {
  idee: { form: 'ellipse', farbe: '#d9822b' },
  konzept: { form: 'round-rectangle', farbe: '#4649e1' },
  quelle: { form: 'diamond', farbe: '#2a8f6b' },
  technik: { form: 'hexagon', farbe: '#8a5cc2' },
  algorithmus: { form: 'triangle', farbe: '#c2447a' },
  arbeitspapier: { form: 'rectangle', farbe: '#2b86b8' },
  antrag: { form: 'star', farbe: '#a89a1f' },
};

const liste = (x) => (Array.isArray(x) ? x : []);

export function elementeAusIndex(knoten) {
  const alle = liste(knoten).filter((k) => k && typeof k.id === 'string');
  const ids = new Set(alle.map((k) => k.id));
  const knotenEl = alle.map((k) => ({
    data: { id: k.id, label: k.titel || k.id, typ: k.typ, status: k.status, bearbeitet: k.bearbeitet !== false },
  }));
  // Verbindungen gelten in beide Richtungen: je Knotenpaar eine Kante. Stehen beide Richtungen, gewinnt die
  // aussagekräftigere (gezeichnet vor Claude vor nur im Text), bei Gleichstand die zuerst gefundene.
  const rang = (d) => (d.von === 'hand' ? 2 : d.von === 'claude' ? 1 : 0);
  const paare = new Map();
  const kanten = [];
  for (const k of alle) {
    const vonClaude = new Set(liste(k.von_claude));
    const kopf = new Map(liste(k.kanten).filter((x) => x && typeof x.ziel === 'string').map((x) => [x.ziel, x]));
    for (const ziel of liste(k.verbindungen)) {
      if (!ids.has(ziel) || ziel === k.id) continue;
      const id = k.id + '>' + ziel;
      const paar = k.id < ziel ? k.id + '|' + ziel : ziel + '|' + k.id;
      const data = { id: 'e:' + id, source: k.id, target: ziel };
      // von: 'claude' (Vorschlag), 'hand' (im Netz gezeichnet oder von Hand im Kopf), fehlt: nur im Text verlinkt.
      const x = kopf.get(ziel);
      if (x) { data.von = x.von === 'claude' ? 'claude' : 'hand'; data.grund = typeof x.begruendung === 'string' ? x.begruendung : ''; }
      else if (vonClaude.has(ziel)) data.von = 'claude';
      const vorher = paare.get(paar);
      if (vorher === undefined) { paare.set(paar, kanten.length); kanten.push({ data }); }
      else if (rang(data) > rang(kanten[vorher].data)) kanten[vorher] = { data };
    }
  }
  return knotenEl.concat(kanten);
}

// Vergleicht die gezeigte Übersicht mit einer neu geladenen: geaendert, wenn sich irgendein Eintrag unterscheidet;
// neu: IDs, die bisher nicht da waren (in der Reihenfolge der neuen Übersicht).
export function uebersichtVergleichen(alt, neu) {
  const a = liste(alt);
  const n = liste(neu);
  const bekannt = new Set(a.map((k) => k && k.id));
  return {
    geaendert: JSON.stringify(a) !== JSON.stringify(n),
    neu: n.filter((k) => k && typeof k.id === 'string' && !bekannt.has(k.id)).map((k) => k.id),
  };
}

// Die bestehende Verbindung zwischen a und b in einer der beiden Richtungen ({von, ziel}) oder null.
export function kanteFinden(knoten, a, b) {
  const kn = liste(knoten);
  for (const [x, y] of [[a, b], [b, a]]) {
    const k = kn.find((e) => e && e.id === x);
    if (k && liste(k.verbindungen).includes(y)) return { von: x, ziel: y };
  }
  return null;
}

// Gestrichelte Vorschlagskanten für das Netz: offene Vorschläge der Art verbindung zwischen vorhandenen, noch nicht
// verbundenen Knoten. Sie sind keine Verbindungen (kein Eintrag in der Übersicht) und werden nie gespeichert.
export function vorschlagKanten(vorschlaege, knoten) {
  const ids = new Set(liste(knoten).filter((k) => k && typeof k.id === 'string').map((k) => k.id));
  const aus = [];
  for (const v of liste(vorschlaege)) {
    if (!v || v.art !== 'verbindung' || v.status !== 'offen' || typeof v.id !== 'string') continue;
    const kn = liste(v.knoten);
    if (kn.length !== 2 || !kn.every((x) => typeof x === 'string' && ids.has(x)) || kn[0] === kn[1]) continue;
    if (kanteFinden(knoten, kn[0], kn[1])) continue;
    aus.push({ data: { id: 'v:' + v.id, source: kn[0], target: kn[1], vorschlag: v.id } });
  }
  return aus;
}

// Ein Satz zum Vorschlag. titelVon: Funktion id -> Titel oder Objekt {id: Titel}; fehlt der Titel, steht die ID da.
export function vorschlagText(v, titelVon) {
  const t = (id) => {
    const x = typeof titelVon === 'function' ? titelVon(id)
      : titelVon && Object.prototype.hasOwnProperty.call(titelVon, id) ? titelVon[id] : '';
    return typeof x === 'string' && x ? x : id;
  };
  const kn = liste(v && v.knoten);
  const wert = v && typeof v.wert === 'string' ? v.wert : '';
  switch (v && v.art) {
    case 'verbindung': return t(kn[0]) + ' und ' + t(kn[1]) + ' verbinden';
    case 'tag': return 'Tag ‚' + wert + '‘ für ' + t(kn[0]);
    case 'typ': return 'Typ ‚' + wert + '‘ für ' + t(kn[0]);
    case 'grund': return 'Grund für ' + t(kn[0]) + ' – ' + t(kn[1]) + ': ' + wert;
    default: return 'Vorschlag';
  }
}

// Meldung nach einer Entscheidung; status: der neue Status des Vorschlags.
export function entscheidungText(status) {
  if (status === 'angenommen') return 'Angenommen.';
  if (status === 'abgelehnt') return 'Abgelehnt.';
  return 'Der Vorschlag ist veraltet (der Knoten oder die Verbindung hat sich geändert). Es wurde nichts geschrieben.';
}

export function filtern(knoten, { typ, tag, status, text } = {}) {
  const t = (text || '').trim().toLowerCase();
  const g = (tag || '').trim().toLowerCase();
  return liste(knoten).filter((k) => {
    if (typ && k.typ !== typ) return false;
    if (status && k.status !== status) return false;
    if (g && !liste(k.tags).some((x) => String(x).toLowerCase() === g)) return false;
    if (t) {
      const heu = [k.titel, k.kurz, ...liste(k.tags)].join(' ').toLowerCase();
      if (!heu.includes(t)) return false;
    }
    return true;
  });
}

// Liste für die Suche: Typ, Tag und Status gelten immer. Ein Knoten passt zum Suchtext, wenn Titel, Tags oder Kurztext ihn
// enthalten (sofort, lokal) oder wenn er unter den Volltext-Treffern des Servers ist. suche = {q, treffer: Map(id -> Ausschnitt)};
// sie zählt nur, solange sie zum aktuellen Suchtext gehört.
export function suchFiltern(knoten, filter = {}, suche = null) {
  const q = (filter.text || '').trim();
  const ohneText = filtern(knoten, { ...filter, text: '' });
  if (!q) return ohneText;
  const lokal = new Set(filtern(ohneText, { text: q }).map((k) => k.id));
  const server = suche && suche.q === q && suche.treffer instanceof Map ? suche.treffer : null;
  return ohneText.filter((k) => lokal.has(k.id) || (server !== null && server.has(k.id)));
}

// Alle Tags der Sammlung (nur Texte), eindeutig, deutsch sortiert.
export function alleTags(knoten) {
  const s = new Set();
  for (const k of liste(knoten)) for (const t of liste(k && k.tags)) if (typeof t === 'string' && t.trim()) s.add(t);
  return [...s].sort((a, b) => a.localeCompare(b, 'de'));
}

export function zuletzt(knoten, n) {
  return liste(knoten).slice().sort((a, b) => String(b.geaendert || '').localeCompare(String(a.geaendert || ''))).slice(0, n);
}

function tag(erstellt) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(erstellt || '');
  return m ? Date.UTC(+m[1], +m[2] - 1, +m[3]) / 86400000 : null;
}

// x: Tage seit dem frühesten Knoten mal 40; y: Zeile des Typs mal 140, dazu 22 je weiterem Knoten
// desselben Typs am selben Tag (so überdecken sich gleichzeitige Knoten nicht).
export function zeitlichePositionen(knoten) {
  const alle = liste(knoten).filter((k) => k && typeof k.id === 'string');
  const tage = alle.map((k) => tag(k.erstellt)).filter((t) => t !== null);
  const frueh = tage.length ? Math.min(...tage) : 0;
  const reihenfolge = alle.slice().sort((a, b) => String(a.erstellt || '').localeCompare(String(b.erstellt || '')) || a.id.localeCompare(b.id));
  const zaehler = {};
  const aus = {};
  for (const k of reihenfolge) {
    const t = tag(k.erstellt);
    const x = (t === null ? 0 : t - frueh) * 40;
    const zeile = Math.max(0, TYPEN.indexOf(k.typ));
    const schluessel = x + '|' + zeile;
    const nr = zaehler[schluessel] || 0;
    zaehler[schluessel] = nr + 1;
    aus[k.id] = [x, zeile * 140 + 22 * nr];
  }
  return aus;
}

const b64url = (s) => {
  const bytes = new TextEncoder().encode(s);
  let bin = '';
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
};
const ausB64url = (s) => {
  const std = s.replace(/-/g, '+').replace(/_/g, '/');
  const bin = atob(std + '='.repeat((4 - (std.length % 4)) % 4));
  return new TextDecoder('utf-8', { fatal: true }).decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
};

export function neuLinkBauen(obj) {
  return '#neu=' + b64url(JSON.stringify(obj));
}

export function neuLinkLesen(hash) {
  if (typeof hash !== 'string' || !hash.startsWith('#neu=')) return null;
  try {
    const o = JSON.parse(ausB64url(hash.slice(5)));
    return o && typeof o === 'object' && !Array.isArray(o) ? o : null;
  } catch (e) {
    return null;
  }
}

export function medienPfade(markdown, id) {
  const esc = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const re = new RegExp('\\]\\(medien/' + esc + '/([^)\\s]+)\\)', 'g');
  return String(markdown).replace(re, (_, datei) => '](api.php?aktion=medium&id=' + id + '&datei=' + encodeURIComponent(datei) + ')');
}

// Ziel-IDs aller [[id]] und [[id|Text]] im Text, eindeutig, in Reihenfolge (wie wissen_wikilinks in PHP).
const WIKI = /\[\[([a-z0-9_]{1,80})(?:\|([^\]\n]*))?\]\]/g;
export function wikilinkIds(text) {
  const ids = [];
  for (const m of String(text).matchAll(WIKI)) if (!ids.includes(m[1])) ids.push(m[1]);
  return ids;
}

// [[id]] wird zum Markdown-Link [Titel](#k=id). Die ID ist durch den Ausdruck auf [a-z0-9_] begrenzt, der Linktext
// wird maskiert; HTML entsteht hier nicht, die Bereinigung folgt später durch DOMPurify. titel: {id: Titel}.
export function wikilinksZuMarkdown(text, titel = {}) {
  return String(text).replace(WIKI, (_, id, anzeige) => {
    const eigen = Object.prototype.hasOwnProperty.call(titel, id) && typeof titel[id] === 'string' ? titel[id] : '';   // nie über die Prototypkette (constructor, __proto__)
    const t = (anzeige && anzeige.trim()) || eigen || id;
    return '[' + t.replace(/[[\]\\]/g, '\\$&') + '](#k=' + id + ')';
  });
}

// Ein Verweis wird zum Link, wenn er eine DOI oder eine http(s)-Adresse ist; alles andere bleibt Text (nie javascript: o. ä.).
export function verweisZiel(verweis) {
  const s = String(verweis).trim();
  const doi = /^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)?(10\.\d{4,9}\/\S+)$/i.exec(s);
  if (doi) return { href: 'https://doi.org/' + doi[1].replace(/[\s"<>\\^`{|}]/g, (c) => encodeURIComponent(c)), text: s };
  if (/^https?:\/\//i.test(s)) {
    try {
      const u = new URL(s);
      if (u.protocol === 'http:' || u.protocol === 'https:') return { href: u.href, text: s };
    } catch (e) { /* kein gültiger Link: bleibt Text */ }
  }
  return { href: null, text: s };
}
