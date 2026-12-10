/* KREMLAS · Möblierung im Hintergrund (Web Worker): der Furnisher (moebel.js) rechnet hier, damit die Seite bedienbar bleibt.
   Nachricht {nr, anfrage} → {nr, erg} (Antwort wie KremlasMoebel.moebliere mit Möbelgeometrie). Die Versionskennung (?v=) der Adresse
   geht an moebel.js weiter. Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 10.12.2026 · CC BY 4.0 */
importScripts("moebel.js" + (self.location.search || ""));
self.onmessage = e => {
  const { nr, anfrage } = e.data; let erg;
  try { erg = self.KremlasMoebel.moebliere(anfrage, true); } catch (x) { erg = { id: anfrage && anfrage.id, error: String(x) }; }
  self.postMessage({ nr, erg });
};
