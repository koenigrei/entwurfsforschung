// Möblierung n2 (19.12.2026): dichte Suche, Türen auf der geraden gemeinsamen Wand, Verschieben der Türen; ohne n2 alles wie bisher (node --test) · CC BY 4.0
import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url), B = require("../bewohnbar.js"), Moebel = require("../moebel.js");
const rechteck = (r, x1, y1, x2, y2) => ({ r, x1, y1, x2, y2 });
const raum = (de, en, m2, o) => [de, en, m2, 2, o || {}];
// Bad ragt mit zwei Seiten in den Flur: die Mitte der umlaufenden Berührung liegt auf der Raumecke
const prog = { raeume: [raum("Flur", "Hall", 12), raum("Bad", "Bathroom", 4), raum("Zimmer", "Room", 12)], paare: [[0, 1], [0, 2]],
  feld: { b: 6, h: 6, umriss: [[0, 0], [6, 0], [6, 6], [0, 6]] } };
const plan = [rechteck(1, 0, 0, 2, 2), rechteck(2, 2.0, 3.5, 6, 6), { r: 0, x1: 0, y1: 0, x2: 6, y2: 3.5, poly: [[2, 0], [6, 0], [6, 3.5], [0, 3.5], [0, 2], [2, 2]] }];
const abst = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);

test("ohne n2: Anfrage ohne neue Felder (Prüfung wie bisher)", () => {
  const a = B.anfrage("t", prog, [], null, B.raeumeVon(plan)).anfrage;
  assert.deepEqual(Object.keys(a).sort(), ["aptType", "doorSwingArc", "doors", "id", "rooms"]);
});
test("n2: Türen sitzen in der Mitte eines geraden Wandstücks, nicht auf der Raumecke", () => {
  const alt = B.anfrage("t", prog, [], null, B.raeumeVon(plan)).anfrage, neu = B.anfrage("t", prog, [], null, B.raeumeVon(plan), true).anfrage;
  assert.ok(alt.doors.some(d => abst(d, [2, 2]) < 0.1), "Beispiel trifft den alten Fehler");
  const t = neu.tuerwahl.paare.find(w => w.paar[1] === 1);
  assert.ok(abst(t.p, [2, 2]) > 0.9); assert.ok(t.stuecke.length >= 2); assert.equal(neu.denseSearch, true);
});
test("n2: gerückte Türen liegen auf einem gemeinsamen Wandstück mit 0,5 m zum Ende; kein möblierter Raum wird leer; gleiches Ergebnis bei Wiederholung", () => {
  // schmales Zimmer: Tür in der Mitte der langen Seite lässt Bett und Schrank keinen Platz
  let gerueckt = 0;
  for (const b of [2.2, 2.4, 2.6]) for (const l of [3.4, 3.8, 4.2]) {
    const poly = [[0, 0], [l, 0], [l, b], [0, b]], w = { paar: [0, 1], raeume: [0], p: [l / 2, 0], stuecke: [[[0, 0], [l, 0]]] };
    const req = { id: "t", rooms: [{ name: "Bedroom", polygon: poly, windows: [[l, b / 2]] }], doors: [w.p], aptType: 2, doorSwingArc: true, denseSearch: true };
    const vor = Moebel.moebliere(req), e = Moebel.moebliere({ ...req, tuerwahl: { fest: [], paare: [w] } }), e2 = Moebel.moebliere({ ...req, tuerwahl: { fest: [], paare: [w] } });
    assert.deepEqual(e, e2);
    assert.ok(!vor.rooms[0].furnished || e.rooms[0].furnished);
    const t = e.tueren[0];
    if (t.gerueckt) { gerueckt++; assert.ok(e.rooms[0].furnished && !vor.rooms[0].furnished); assert.ok(t.p[1] === 0 && t.p[0] >= 0.499 && t.p[0] <= l - 0.499); assert.equal(t.senkrecht, false); }
  }
  assert.ok(gerueckt >= 1, "mindestens ein Beispiel braucht das Verschieben");
});
