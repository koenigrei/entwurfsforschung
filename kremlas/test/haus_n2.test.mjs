// Tests der Hausregeln (23.12.2026, Regeln n2 auch für zweigeschossige Wohnungen): Treppe als Zugang im Geschoss ohne Wohnungstür,
// Treppe erreichbar im Geschoss mit Wohnungstür, kein Ersatz-Wohnraum mit wohnErsatz: false; ohne opt.treppe alles wie bisher (node --test) · CC BY 4.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const BW = require("../bewohnbar.js");

const TREPPE = ["Treppe", "Stair", 4, null, { fest: true, treppe: { typ: "I" } }];
const programm = (raeume, mitTuer) => ({ feld: Object.assign({ b: 6, h: 4, umriss: [[0, 0], [6, 0], [6, 4], [0, 4]], kanten: ["fassade", "fassade", "fassade", "fassade"], tuer: 0.9 },
  mitTuer ? { eingang: [6, 0, 7, 2] } : {}), raeume, paare: [] });
const R = plan => BW.raeumeVon(plan.map(([r, x1, y1, x2, y2]) => ({ r, x1, y1, x2, y2 })));

test("OG ohne Wohnungstür: Räume an der Treppe und dahinter gelten als erreicht", () => {
  const P = programm([TREPPE, ["Zimmer", "Room", 16, 2, { fassade: true }], ["Bad", "Bathroom", 4, 1.5, {}]], false);
  const s = BW.stufe1(P, P.feld.kanten, R([[0, 0, 0, 2, 2], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));
  assert.deepEqual(s.unerreicht, []); assert.equal(s.eingang, null); assert.equal(s.ok, true);
});

test("OG ohne Wohnungstür: ohne Zugang an der Treppe ist jeder Raum unerreicht", () => {
  const P = programm([TREPPE, ["Zimmer", "Room", 16, 2, { fassade: true }], ["Bad", "Bathroom", 4, 1.5, {}]], false);
  const s = BW.stufe1(P, P.feld.kanten, R([[0, 0, 0, 0.8, 0.8], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));   // Treppe berührt nichts über Türbreite
  assert.deepEqual(s.unerreicht.sort(), [1, 2]); assert.equal(s.ok, false);
});

test("EG mit Wohnungstür: Treppe, die kein erreichter Raum berührt, zählt als unerreicht", () => {
  const P = programm([TREPPE, ["Wohnen", "Living", 16, 2, { fassade: true }], ["Bad", "Bathroom", 4, 1.5, {}]], true);
  const gut = BW.stufe1(P, P.feld.kanten, R([[0, 0, 0, 2, 2], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));
  assert.deepEqual(gut.unerreicht, []);
  const schlecht = BW.stufe1(P, P.feld.kanten, R([[0, 0, 0, 0.8, 0.8], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));
  assert.deepEqual(schlecht.unerreicht, [0]);
});

test("ohne opt.treppe unverändert: ein Raum namens Treppe ohne Merkmal bleibt ausgenommen", () => {
  const P = programm([["Treppe", "Stair", 4, null, null], ["Wohnen", "Living", 16, 2, { fassade: true }], ["Bad", "Bathroom", 4, 1.5, {}]], true);
  const s = BW.stufe1(P, P.feld.kanten, R([[0, 0, 0, 0.8, 0.8], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));
  assert.deepEqual(s.unerreicht, []);
  const P2 = programm(P.raeume, false), s2 = BW.stufe1(P2, P2.feld.kanten, R([[0, 0, 0, 0.8, 0.8], [1, 2, 0, 6, 4], [2, 0, 2, 2, 4]]));
  assert.equal(s2.unerreicht, null);                                       // ohne Wohnungstür und ohne Haustreppe: keine Erreichbarkeit wie bisher
});

test("wohnErsatz: false lässt das größte Zimmer ein Zimmer", () => {
  const raeume = [["Zimmer", "Room", 14, 2, { fassade: true }], ["Zimmer", "Room", 10, 2, { fassade: true }]];
  const plan = R([[0, 0, 0, 3.5, 4], [1, 3.5, 0, 6, 4]]);
  const mit = BW.anfrage("x", programm(raeume, false), ["fassade", "fassade", "fassade", "fassade"], null, plan, true);
  const ohne = BW.anfrage("x", Object.assign(programm(raeume, false), { wohnErsatz: false }), ["fassade", "fassade", "fassade", "fassade"], null, plan, true);
  assert.ok(mit.anfrage.rooms.some(r => r.name === "Living room"));
  assert.ok(!ohne.anfrage.rooms.some(r => r.name === "Living room"));
});

test("Luftraum eines Hauses (Void) zählt nicht als Schacht, ein Schacht weiterhin", () => {
  const P = programm([["Luftraum", "Void", 4, null, { fest: true }], ["Schacht", "Shaft", 1, null, { fest: true }], ["Zimmer", "Room", 16, 2, { fassade: true }]], false);
  P.vorbild = [[[0, 0, 2, 2]], [[2, 0, 3, 1]], [[2, 1, 6, 4]]];
  const s = BW.schachtPruefen(P, R([[0, 0, 0, 3, 3], [1, 2, 0, 4, 1], [2, 3, 1, 6, 4]]));
  assert.deepEqual(s.fehlt, [1]); assert.ok(!("0" in s.je));
});
