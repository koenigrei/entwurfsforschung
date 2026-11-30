/* Persönlicher Adventskalender · reine Logik (Wunsch Reinhard König 30.11.2026)
   Zuteilung eines der fünf Kalender, Adventstag, feste Spruchwahl je Person und Tag, Bereinigung des Vornamens.
   Dieselben Funktionen gibt es in logik.php (Mail); tests/faelle.json hält beide gleich.
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic */
(function (wurzel) {
  "use strict";
  const KALENDER = ["instagram", "bluesky", "mastodon", "facebook", "linkedin"];

  function zuteilen(zufall01) {
    const i = Math.min(KALENDER.length - 1, Math.max(0, Math.floor(Number(zufall01) * KALENDER.length) || 0));
    return KALENDER[i];
  }

  /* 1..24 aus dem Berliner Datum „JJJJ-MM-TT“; vor dem 1.12. Tag 1, nach dem 24.12. Tag 24 */
  function adventTag(datum) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(datum || ""));
    if (!m) return 1;
    const j = +m[1], mo = +m[2], t = +m[3];
    if (j < 2026 || (j === 2026 && mo < 12)) return 1;
    if (j > 2026) return 24;
    return Math.min(24, Math.max(1, t));
  }

  /* fester Zufall aus einem Schlüssel (FNV-1a als Samen, dann mulberry32 – wie zufall() in viewer/advent.js),
     Codepunkte statt UTF-16-Einheiten, damit PHP dasselbe rechnet */
  function zufall(schluessel) {
    let h = 2166136261;
    for (const z of String(schluessel)) { h ^= z.codePointAt(0); h = Math.imul(h, 16777619); }
    return function () {
      h = (h + 0x6D2B79F5) | 0;
      let t = h;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /* Permutation des Vorrats mit Samen id, Tag t nimmt Platz t-1: keine Wiederholung in 24 Tagen */
  function spruchIndex(id, tag, anzahl) {
    const n = Math.max(1, anzahl | 0), r = zufall("advent-2026|" + id);
    const perm = Array.from({ length: n }, (_, i) => i);
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); const x = perm[i]; perm[i] = perm[j]; perm[j] = x; }
    return perm[((Math.max(1, tag | 0) - 1) % n)];
  }

  /* Vorname: höchstens 40 Zeichen, nur Buchstaben, Leerzeichen, Bindestrich, Apostroph; sonst null */
  function nameSauber(roh) {
    if (typeof roh !== "string") return null;
    const s = roh.normalize("NFC").replace(/\s+/g, " ").trim();
    if (!s || [...s].length > 40) return null;
    return /^[\p{L}\p{M}](?:[\p{L}\p{M} '’-]*[\p{L}\p{M}])?$/u.test(s) ? s : null;
  }

  function spruch(vorrat, sprache, id, tag, name) {
    const sp = (vorrat && vorrat[sprache]) || (vorrat && vorrat.de) || {};
    const n = nameSauber(name);
    const liste = n ? sp.name : sp.anonym;
    if (!liste || !liste.length) return "";
    return liste[spruchIndex(id, tag, liste.length)].split("{name}").join(n || "");
  }

  const AdventLogik = { KALENDER, zuteilen, adventTag, zufall, spruchIndex, nameSauber, spruch };
  wurzel.AdventLogik = AdventLogik;
  if (typeof module === "object" && module.exports) module.exports = AdventLogik;
})(typeof window !== "undefined" ? window : globalThis);
