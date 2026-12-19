// Tests der Regeln n2 (18.12.2026, nach dem Vergleich A1 der Grundrissstudie): Frist der Suche auch innerhalb eines Schritts, schneller
// Test schmaler Arme (gleiches Ergebnis), Regler n2 für Lösungen des Dienstes; ohne n2 alles wie Regeln n (node --test) · CC BY 4.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const M = require("../modell.js"), BW = require("../bewohnbar.js"), S = require("../sammlung_laden.js");
const { zufall } = require("../../simulationen/_gemeinsam/zufall.js");

const E = JSON.parse(readFileSync(new URL("./sammlung_beispiel.json", import.meta.url), "utf8"));
const ID = Object.keys(E).find(k => k.startsWith("sd")), F = S.registriere(M, ID, E[ID], BW);
const param = (f, q) => Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 0, funktion: false, knapp: true, dreh90: true, wand: true }, q);
const N = { aussenlage: BW.AUSSENLAGE, schmal: true };

test("n2: Test schmaler Arme mit Merkliste liefert dieselbe Fläche wie ohne", () => {
  const k = M.PX_M, L = [[[0, 0], [4 * k, 0], [4 * k, 0.6 * k], [1 * k, 0.6 * k], [1 * k, 3 * k], [0, 3 * k]]];
  M.erzeuge(param(F + "_n", N), zufall(1));                               // ohne n2
  const ohne = M.schmalFlaeche(L, 1.2 * k);
  M.erzeuge(param(F + "_n", Object.assign({ n2: true }, N)), zufall(1));  // mit n2: gerechnet, dann aus der Merkliste
  assert.equal(M.schmalFlaeche(L, 1.2 * k), ohne); assert.equal(M.schmalFlaeche(L, 1.2 * k), ohne);
  assert.ok(ohne > 0, "der 0,6 m breite Arm ist schmal");
  M.erzeuge(param(F + "_n", N), zufall(1));
});

test("n2: die Suche hält ihre Frist auch innerhalb eines Schritts ein (Reparatur am Laufende bricht ab)", () => {
  // 2 Generationen, dann Nachbessern mit 10^6 Versuchen: ohne Frist liefe dieser eine Schritt sehr lange
  const p = param(F + "_n", Object.assign({ n2: true }, N)), t0 = Date.now();
  const St = M.sucheNeu(p, zufall, { anzahl: 1, ziel: 3, saat: 1, laeufe: 100000, generationen: 2, versuche: 1e6, bis: t0 + 400 });
  while (!St.fertig && !St.zeitAus && Date.now() - t0 < 20000) M.sucheWeiter(St, 25);
  assert.ok(Date.now() - t0 < 3000, `Frist eingehalten (${Date.now() - t0} ms)`);
  assert.ok(St.zeitAus || St.fertig);
  const vorbei = M.sucheNeu(p, zufall, { anzahl: 1, saat: 1, laeufe: 10, generationen: 100, bis: Date.now() - 1 });
  M.sucheWeiter(vorbei, 25); assert.equal(vorbei.generationen, 0, "Frist vorbei: kein Schritt mehr"); assert.ok(vorbei.zeitAus);
});

test("ohne n2 gilt keine Frist (Regeln n unverändert)", () => {
  const p = param(F + "_n", N), St = M.sucheNeu(p, zufall, { anzahl: 1, saat: 1, laeufe: 10, generationen: 100, bis: Date.now() - 1 });
  M.sucheWeiter(St, 3); assert.equal(St.generationen, 3); assert.ok(!St.zeitAus);
});

test("trefferAusLoesung: Regler n2 wirkt nur während der Umwandlung; Ablehnung mit Grund (LETZTE_ABLEHNUNG)", () => {
  const z = M.erzeuge(param(F + "_nh", N), zufall(1)), ind = { g: z.eltern[0].g.map(g => Object.assign({}, g)), fo: 0, fd: 0 };
  // alle Rechtecke auf einen Punkt: ungültig, Grund wird festgehalten
  const R = ind.g.map(g => ({ id: g.id, x1: 0, y1: 0, x2: 1, y2: 1 }));
  const T = M.trefferAusLoesung(z, ind, R, zufall(7), false, 0, Object.assign({ funktion: false, n2: true }, N));
  assert.equal(T, null);
  const A = M.LETZTE_ABLEHNUNG; assert.ok(A && A.vorher && A.nachher);
  assert.ok(A.vorher.flaeche > 0 || A.vorher.breite > 0, "zu kleine Räume als Grund");
});

/* ---- Balkon und Schacht (19.12.2026, Reinhard König nach der Durchsicht von 58 Plänen) ---- */
// 8 × 6 m: Zimmer links, Schacht 0,6 × 0,8 m (fest) oben in der Mitte, Küche rechts, Balkon unten
const SCH = { titel: "t", feld: { b: 8, h: 6, umriss: [[0, 0], [8, 0], [8, 6], [0, 6]], kanten: ["innen", "innen", "fassade", "innen"], wand: 0 }, paare: [[0, 2], [0, 3]],
  raeume: [["Zimmer", "Room", 18, 2, { fassade: true }], ["Schacht", "Shaft", 0.48, 0.3, { fest: true }], ["Küche", "Kitchen", 16, 1.5, null], ["Balkon", "Balcony", 7.2, 0.5, { aussen: true }]],
  vorbild: [[[0, 0, 4, 4.8]], [[4, 0, 4.6, 0.8]], [[4.6, 0, 8, 4.8]], [[0, 4.8, 8, 6]]] };

test("n2: Balkon mindestens 1,0 m tief, höchstens wie im Original; mit n unverändert", () => {
  assert.equal(BW.programmMit(SCH, "n2").raeume[3][3], 1.0); assert.equal(BW.programmMit(SCH, "n").raeume[3][3], 0.5);
  const schmal = JSON.parse(JSON.stringify(SCH)); schmal.vorbild[3] = [[0, 5.2, 8, 6]];
  assert.equal(BW.programmMit(schmal, "n2").raeume[3][3], 0.8, "Original 0,8 m: die Regel ist nie strenger");
  const plan = [{ r: 0, x1: 0, y1: 0, x2: 4, y2: 5.2 }, { r: 2, x1: 4, y1: 0, x2: 8, y2: 5.2 }, { r: 3, x1: 0, y1: 5.2, x2: 8, y2: 6 }], R = BW.raeumeVon(plan);
  assert.deepEqual(BW.breitenPruefen(SCH, R, true).fehlt, [3], "0,8 m tiefer Balkon, Original 1,2 m");
  assert.deepEqual(BW.breitenPruefen(SCH, R).fehlt, [], "Regeln n prüfen den Balkon nicht");
  assert.deepEqual(BW.breitenPruefen(schmal, R, true).fehlt, []);
});

test("n2: Schacht höchstens 1 m² oder so groß wie im Original", () => {
  const mit = (w, h) => BW.raeumeVon([{ r: 1, x1: 4, y1: 0, x2: 4 + w, y2: h }]);
  assert.deepEqual(BW.schachtPruefen(SCH, mit(1, 1)).fehlt, []); assert.deepEqual(BW.schachtPruefen(SCH, mit(1, 2)).fehlt, [1]);
  const gross = JSON.parse(JSON.stringify(SCH)); gross.vorbild[1] = [[4, 0, 5, 2]]; assert.deepEqual(BW.schachtPruefen(gross, mit(1, 2)).fehlt, []);
  const p = BW.pruefe("t", SCH, null, {}, [{ r: 1, x1: 4, y1: 0, x2: 5, y2: 2 }], "n"); assert.equal(p.stufe1.schacht, undefined, "nur mit n2");
});

test("n2: der Schacht wächst nicht, Nischen daneben gehen an die Nachbarn; mit n wächst er wie bisher", () => {
  const f = "t_schacht"; M.registriere({ programme: { [f]: SCH }, fassungen: { [f]: Object.assign({}, M.FASSUNGEN[F], { programm: f }) } });
  const plan = n2 => {
    const z = M.erzeuge(param(f, Object.assign({ n2 }, N)), zufall(1)), k = M.PX_M;
    const ort = { 0: [0, 0, 4, 4.8], 1: [4, 0.2, 4.6, 1.0], 2: [4.8, 0, 8, 4.8], 3: [0, 4.8, 8, 6] };   // über und rechts neben dem Schacht bleibt ein Streifen
    const g = z.eltern[0].g.filter(q => q.id in ort).map(q => { const [a, b, c, d] = ort[q.id]; return Object.assign({}, q, { x: (a + c) / 2 * k, y: (b + d) / 2 * k, w: (c - a) * k, h: (d - b) * k, a: (c - a) * (d - b) * k * k }); });
    const R = M.grundriss({ g }, 300, M.TEILE_PX), m2 = q => (q.x2 - q.x1) * (q.y2 - q.y1) / k / k;
    return { schacht: m2(R.find(q => q.id === 1)), leer: 48 - R.reduce((s, q) => s + m2(q), 0), R };
  };
  const n = plan(false), n2 = plan(true);
  assert.ok(n.schacht > 1, `mit n schluckt er die Restfläche (${n.schacht.toFixed(2)} m²)`);
  assert.ok(Math.abs(n2.schacht - 0.48) < 0.01, `mit n2 bleibt er ${n2.schacht.toFixed(2)} m² groß`);
  assert.ok(n2.leer < 0.3, `kaum Restfläche (${n2.leer.toFixed(2)} m²)`);
  for (const a of n2.R) for (const b of n2.R) if (a.id < b.id) assert.ok(Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1) < 1 || Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1) < 1, "keine Überlappung");
  M.erzeuge(param(F + "_n", N), zufall(1));
});
