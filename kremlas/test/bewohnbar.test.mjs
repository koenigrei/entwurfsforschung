// Tests für bewohnbar.js (Grundrissstudie B3c): Programme g und h, Dienstprüfung an Plänen des Prüfteils (Mängel wie in der Studie),
// Varianten _g/_h beim Laden aus der Sammlung. Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 10.12.2026 · CC BY 4.0
import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const B = require("../bewohnbar.js"), M = require("../modell.js"), S = require("../sammlung_laden.js");
const BSP = JSON.parse(readFileSync(new URL("./bewohnbar_beispiel.json", import.meta.url), "utf8"));

test("Regel g: größtes Bad 1,70 m ab 3 m², weiteres 1,20 m ab 1,5 m², Zielbreite − 0,08, höchstens 0,97 · √Fläche", () => {
  const prog = { raeume: [["Bad", "Bathroom", 5, 1.2, null], ["Bad", "Bathroom", 2, 0.9, null], ["Zimmer", "Room", 12, 2.0, { fassade: true }], ["Bad", "Bathroom", 1.0, 0.8, null]] };
  assert.deepEqual(B.mindestNeu(prog, "g"), { 0: 1.62, 1: 1.12 });
  const h = B.mindestNeu(prog, "h");
  assert.equal(h[2], 2.32); assert.equal(h[0], 1.62);
  const klein = { raeume: [["Bad", "Bathroom", 2.5, 0.5, null]] };   // 2,5 m² < 3 m²: das größte Bad bekommt keine Zielbreite
  assert.deepEqual(B.mindestNeu(klein, "g"), {});
  const eng = { raeume: [["Wohnen", "Living", 4, 1.0, null]] };      // 0,97 · √4 = 1,94 < 3,12
  assert.equal(B.mindestNeu(eng, "h")[0], 1.94);
  const p2 = B.programmMit(prog, "h"); assert.equal(p2.raeume[2][3], 2.32); assert.equal(prog.raeume[2][3], 2.0);
});

test("Dienstprüfung: Mängel wie in der Grundrissstudie (Stufe 1, Möblierung, Badregel)", () => {
  for (const b of BSP) {
    const r = B.pruefeGanz(b.id, b.prog, b.kanten, b.zusatz, b.plan);
    assert.deepEqual(r.maengel, b.maengel, b.id + " " + b.quelle);
  }
});

test("Rangfolge: erst Stufe 1, dann Stufe 2", () => {
  assert.ok(B.besser([0, 3], [1, 0])); assert.ok(B.besser([0, 1], [0, 2])); assert.ok(!B.besser([0, 1], [0, 1]));
});

test("Sammlung: mit bewohnbar.js entstehen versteckte Fassungen _g und _h mit breiteren Räumen", () => {
  const e = JSON.parse(readFileSync(new URL("./sammlung_beispiel.json", import.meta.url), "utf8"));
  const id = Object.keys(e).find(k => k.startsWith("sd")), f = S.registriere(M, id, e[id], B);
  assert.ok(M.FASSUNGEN[f + "_g"].versteckt && M.FASSUNGEN[f + "_h"].versteckt);
  assert.equal(M.FASSUNGEN[f + "_h"].programm, f + "_h");
  const P0 = M.PROGRAMME[f].raeume, Ph = M.PROGRAMME[f + "_h"].raeume;
  assert.ok(Ph.every((x, r) => (x[3] || 0) >= (P0[r][3] || 0) - 1e-9));
});
