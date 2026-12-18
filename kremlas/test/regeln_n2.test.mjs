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
