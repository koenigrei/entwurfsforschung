// Tests der Regeln n (16.12.2026, Reinhard König): Breite nach Raumart, Außenraum mit der Längsseite an der Fassade, schmale Arme
// an beschnittenen Raumteilen (node --test) · CC BY 4.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const M = require("../modell.js"), BW = require("../bewohnbar.js");
const { zufall } = require("../../simulationen/_gemeinsam/zufall.js");
const BEISPIEL = require("./bewohnbar_beispiel.json");

const fassung = (f, q) => Object.assign({}, M.STANDARD, M.FASSUNGEN[f], { fassung: f }, q);
const ind = rs => ({ g: rs.map(r => M.gen(r[0], r[1], r[2], r[3], r[4])), fo: 0, fd: 0 });
const planM = (rs, k) => rs.map(([id, x1, y1, x2, y2]) => [id, (x1 + x2) / 2 * k, (y1 + y2) / 2 * k, (x2 - x1) * k, (y2 - y1) * k]);

/* ---------------------------------------------------------------- Programm n */
test("Programm n: Breite nach Raumart, höchstens wie im Original, nie schmaler als bisher; Bäder wie g", () => {
  const prog = { feld: { b: 10, h: 8, wand: 0.2 },
    raeume: [["Zimmer", "Room", 12, 1.5, { fassade: true }], ["Zimmer", "Room", 9, 1.0, { fassade: true }], ["Küche", "Kitchen", 6, 0.4, null],
             ["Flur", "Hall", 5, 0.3, { erschliessung: true }], ["Abstellraum", "Store", 1.5, 0.4, null], ["Bad", "Bath", 4.5, 1.2, null],
             ["Balkon", "Balcony", 4, 0.8, { aussen: true }], ["Schacht", "Shaft", 0.5, 0.3, { fest: true }], ["Zimmer", "Room", 14, 2.5, { fassade: true }]],
    paare: [],
    // lichte Breite im Original = kürzere Seite − 0,2: 3,0 · 1,6 · 1,8 (breiteste von zwei Rechtecken) · 1,1 · 0,9 · 2,0 · … · 3,3
    vorbild: [[[0, 0, 4, 3.2]], [[4, 0, 9.8, 1.8]], [[0, 4, 0.8, 6], [1, 4, 4, 6]], [[4, 2, 5.3, 6]], [[5.3, 2, 6.4, 3.4]], [[6.4, 2, 8.6, 4.2]],
              [[8, 6, 10, 8]], [[9, 0, 9.5, 1]], [[0, 6, 4, 9.5]]] };
  const { neu, gekappt } = BW.breitenN(prog);
  assert.equal(neu[0], 2.0, "Zimmer 2,0 m");
  assert.equal(neu[1], 1.6, "Zimmer höchstens so breit wie im Original");
  assert.equal(neu[2], 1.5, "Küche 1,5 m (breitestes Rechteck des Originals zählt)");
  assert.equal(neu[3], 1.0, "Flur 1,0 m");
  assert.equal(neu[4], 0.9, "Abstellraum höchstens wie im Original");
  assert.equal(neu[5], 1.62, "Bad behält die Zielbreite der Regel g (1,70 − 0,08)");
  assert.ok(!(6 in neu) && !(7 in neu), "Außenraum und fester Raum bleiben");
  assert.ok(!(8 in neu), "breiter als die Regel: bleibt");
  assert.deepEqual(gekappt.map(q => q.r), [1, 4]);
  const p = BW.programmMit(prog, "n");
  assert.equal(p.raeume[3][3], 1.0); assert.equal(prog.raeume[3][3], 0.3, "Original unverändert");
});

test("Programm n je Teil: kleine Teile bleiben so schmal wie im Original, der Hauptteil bekommt die Regel (höchstens Original)", () => {
  const a = BW.breitenN(BEISPIEL[0].prog);                                 // Flur aus drei Teilen, der dritte im Original 0,43 m licht
  assert.deepEqual(a.teile[4], [1, 1, 0.43]);
  assert.equal(a.neu[4], 0.43, "Wert des Raums = kleinster Teil (für Programme ohne Teile-Angabe)");
  const p = BW.programmMit(BEISPIEL[0].prog, "n");
  assert.deepEqual(p.raeume[4][4].mbTeile, [1, 1, 0.43]); assert.deepEqual(p.raeume[4][4].teile, BEISPIEL[0].prog.raeume[4][4].teile);
  const b = BW.breitenN(BEISPIEL[2].prog);                                 // Flur, Hauptteil im Original 0,80 m licht
  assert.deepEqual(b.teile[0], [0.8, 1]);
  assert.deepEqual(b.gekappt.map(q => [q.r, q.name]), [[0, "Flur"], [9, "Bad"]]);
  assert.equal(b.neu[9], 1.12, "Badregel g geht vor (1,20 − 0,08)");
  const h = BW.programmMit(BW.programmMit(BEISPIEL[3].prog, "n"), "h"); // Wohnen/Essen: h hebt nur den Hauptteil
  assert.deepEqual(h.raeume[2][4].mbTeile, [3.12, 1.949]); assert.equal(h.raeume[2][3], 1.949);
});

test("Prüfung ohne Original mit Regeln n: Küche mit schmalem Arm und Balkon mit der Schmalseite zur Fassade werden Mängel; ohne Regeln wie bisher", () => {
  for (const e of BEISPIEL) {
    const alt = BW.pruefe(e.id, e.prog, e.kanten, e.zusatz, e.plan), alt2 = BW.pruefe(e.id, e.prog, e.kanten, e.zusatz, e.plan, undefined);
    assert.equal(alt.m1, alt2.m1); assert.equal(alt.stufe1.aussenlage, undefined);
  }
  const p3 = BW.pruefe(BEISPIEL[2].id, BEISPIEL[2].prog, BEISPIEL[2].kanten, BEISPIEL[2].zusatz, BEISPIEL[2].plan, "n");
  assert.deepEqual(p3.stufe1.breiten.fehlt, [], "Flur 0,73 m licht, im Original 0,80 m: innerhalb der Rastergenauigkeit");
  assert.deepEqual(p3.stufe1.aussenlage.fehlt, []);
  const p4 = BW.pruefe(BEISPIEL[3].id, BEISPIEL[3].prog, BEISPIEL[3].kanten, BEISPIEL[3].zusatz, BEISPIEL[3].plan, "n");
  assert.deepEqual(p4.stufe1.breiten.fehlt, [5], "Küche mit Arm von 0,9 m");
  assert.deepEqual(p4.stufe1.aussenlage.fehlt, [1], "Balkon 2,1 × 5,2 m, nur 3,1 m an der Fassade");
  assert.equal(p4.m1, 2); assert.equal(p4.stufe1.ok, false);
  const p1 = BW.pruefe(BEISPIEL[0].id, BEISPIEL[0].prog, BEISPIEL[0].kanten, BEISPIEL[0].zusatz, BEISPIEL[0].plan, "n");
  assert.equal(p1.m1, 0, "Balkon mit der Längsseite an der Fassade, alle Räume breit genug");
});

test("Schmale Fläche: L mit Armen von 1 m fällt bei 2 m ganz weg, bei 0,8 m nicht; Rechteck 3 × 3 m bei 2 m nicht", () => {
  const L = [[0, 0], [4, 0], [4, 1], [1, 1], [1, 3], [0, 3]];
  const R = BW.raeumeVon([{ r: 0, x1: 0, y1: 0, x2: 4, y2: 1 }, { r: 0, x1: 0, y1: 1, x2: 1, y2: 3 }, { r: 1, x1: 5, y1: 0, x2: 8, y2: 3 }]);
  const prog = n => ({ feld: { wand: 0 }, raeume: [["Küche", "K", 6, n, null], ["Zimmer", "R", 9, n, { fassade: true }]], paare: [] });
  const b = BW.breitenPruefen(prog(0.5), R);                               // Programm n: Küche 1,5, Zimmer 2,0 (ohne Vorbild ohne Kappung)
  assert.deepEqual(b.fehlt, [0]);
  assert.ok(Math.abs(b.je[0][0] - 6) < 0.3, `L ganz schmal: ${b.je[0]}`);
  assert.equal(b.je[0][1], 0, "ohne Vorbild nichts erlaubt");
  assert.ok(b.je[1][0] < 0.05, `Rechteck 3 × 3 m: ${b.je[1]}`);
  const mitV = Object.assign(prog(0.5), { vorbild: [[[0, 0, 4, 1], [0, 1, 1, 3]], [[5, 0, 8, 3]]] });
  assert.deepEqual(BW.breitenPruefen(mitV, R).fehlt, [], "dieselbe L-Form wie im Vorbild ist erlaubt (höchstens Original)");
  M.setzeFeld({ b: 8, h: 6 }); const k = M.PX_M;
  const Lp = L.map(([x, y]) => [x * k, y * k]);
  assert.ok(Math.abs(M.schmalFlaeche(Lp, 2 * k) / (k * k) - 6) < 0.3);
  assert.ok(M.schmalFlaeche(Lp, 0.8 * k) / (k * k) < 0.05);
  M.setzeFeld(null);
});

/* ---------------------------------------------------------------- Außenlage in modell.js */
// Feld 8 × 6 m, nur die obere Kante ist Fassade, ohne Wand; Balkon 6 m²
M.registriere({ programme: {
  t_bal: { titel: "Balkon", feld: { b: 8, h: 6, umriss: [[0, 0], [8, 0], [8, 6], [0, 6]], kanten: ["fassade", "innen", "innen", "innen"] },
           raeume: [["Wohnen", "Living", 20, 2.0, { fassade: true }], ["Balkon", "Balcony", 6, 1.0, { aussen: true }], ["Flur", "Hall", 4, 1.0, null]],
           paare: [[0, 1], [0, 2]], vorbild: [[[0, 2, 8, 6]], [[0, 0, 3, 2]], [[3, 0, 8, 2]]] } },
  fassungen: { t_bal: { programm: "t_bal" } } });

test("Außenlage: Balkon mit der Längsseite an der Fassade gültig, mit der Schmalseite nicht; nur mit Parameter aussenlage", () => {
  // lückenlose Pläne (sonst wachsen die Räume im abgeleiteten Plan in die Lücken)
  const LANG = [[0, 0, 2, 8, 6], [1, 0, 0, 3, 2], [2, 3, 0, 8, 2]], QUER = [[0, 0, 3, 8, 6], [1, 0, 0, 2, 3], [2, 2, 0, 8, 3]];
  const pr = (plan, q) => { const z = M.erzeuge(fassung("t_bal", q), zufall(1)), k = M.PX_M;
    const I = ind(planM(plan, k)); I.g.forEach(g => { g.r = g.id; });
    return M.planPruefung(I, z.paare, "t_bal", 300); };
  const lang = pr(LANG, { aussenlage: 0.8 }), quer = pr(QUER, { aussenlage: 0.8 }), ohne = pr(QUER, {});
  assert.deepEqual(lang.aussenlage.fehlt, []);
  assert.deepEqual(quer.aussenlage.fehlt, [1]);
  assert.ok(Math.abs(quer.aus - 0.4) < 0.05, `fehlende Berührung 0,8 · 3 − 2 = 0,4 m: ${quer.aus}`);
  assert.equal(quer.gueltig, false);
  assert.equal(ohne.aussenlage, null); assert.equal(ohne.aus, 0);
  assert.ok(Math.abs(quer.f3 - ohne.f3 - 3 * quer.aus) < 1e-9, "Gewicht 3 in f3");
  M.erzeuge(fassung("grundriss6", {}), zufall(1)); M.setzeFeld(null);
});

test("Lösung des Dienstes: regler mit aussenlage und schmal wirkt nur für diese Prüfung", () => {
  M.erzeuge(fassung("t_bal", { aussenlage: 0.8, schmal: true }), zufall(1));
  assert.equal(M.AUSSENLAGE, 0.8); assert.equal(M.SCHMAL, true);
  M.erzeuge(fassung("grundriss6", {}), zufall(1));
  assert.equal(M.AUSSENLAGE, 0); assert.equal(M.SCHMAL, false);
  M.setzeFeld(null);
});

test("Mindestbreite je Teil (opt.mbTeile): eine schmale Nische des Originals bleibt gültig, ohne Angabe gilt die Breite des Raums für jeden Teil", () => {
  const prog = mbt => ({ titel: "Teile", feld: { b: 6, h: 4 }, paare: [[0, 1]], vorbild: [[[0, 0, 3, 4], [3, 0, 3.5, 2]], [[3, 2, 6, 4]]],
    raeume: [["Zimmer", "Room", 13, 2.0, Object.assign({ teile: [0.92, 0.08], buendig: false, anker: [-1, 0], fassade: true }, mbt ? { mbTeile: [2.0, 0.4] } : {})],
             ["Flur", "Hall", 7, 1.0, null]] });
  const pr = mbt => { M.registriere({ programme: { t_mbt: prog(mbt) }, fassungen: { t_mbt: { programm: "t_mbt" } } });
    const z = M.erzeuge(fassung("t_mbt", {}), zufall(1)), k = M.PX_M;
    const I = ind(planM([[0, 0, 0, 3, 4], [2, 3, 0, 3.5, 2], [1, 3.5, 0, 6, 4]], k)); I.g[0].r = 0; I.g[1].r = 0; I.g[1].an = 0; I.g[1].bd = false; I.g[2].r = 1;
    return M.planPruefung(I, [[0, 1]], "t_mbt", 300); };
  const mit = pr(true), ohne = pr(false);
  assert.ok(mit.breite < 0.01, `mit mbTeile: ${mit.breite}`);
  assert.ok(ohne.breite > 1.4, `ohne: Nische 0,5 m gegen 2,0 m: ${ohne.breite}`);
  assert.equal(mit.raeume.find(q => q.id === 2).mb, 0.4);
  M.erzeuge(fassung("grundriss6", {}), zufall(1)); M.setzeFeld(null);
});

test("Schmale Arme (Parameter schmal): ein Arm, den das Vorbild desselben Raums nicht hat, zählt; dieselbe Form wie im Vorbild nicht", () => {
  // Feld 6 × 4 mit Ausschnitt rechts oben (4..6 × 0..1): ein Raum, der bis in die Ecke wächst, wird beschnitten
  const feld = { b: 6, h: 4, umriss: [[0, 0], [4, 0], [4, 1], [6, 1], [6, 4], [0, 4]], kanten: ["fassade", "innen", "innen", "innen", "innen", "innen"] };
  const prog = V => ({ titel: "Arm", feld, paare: [[0, 1]], vorbild: V,
    raeume: [["Zimmer", "Room", 15, 2.0, { fassade: true }], ["Flur", "Hall", 6, 1.0, null]] });
  const pr = (V, q) => { M.registriere({ programme: { t_arm: prog(V) }, fassungen: { t_arm: { programm: "t_arm" } } });
    const z = M.erzeuge(fassung("t_arm", q), zufall(1)), k = M.PX_M;
    // Zimmer 0..6 × 0..2,2 m wird am Ausschnitt beschnitten: L-Form mit einem Arm 4..6 × 1..2,2 m, nur 1,2 m tief (Regel 2,0 m)
    const I = ind(planM([[0, 0, 0, 6, 2.2], [1, 0, 2.2, 6, 4]], k)); I.g.forEach(g => { g.r = g.id; });
    return M.planPruefung(I, [[0, 1]], "t_arm", 300); };
  const ohneV = pr([[[0, 0, 4, 2.2]], [[0, 2.2, 6, 4]]], { schmal: true }), mitV = pr([[[0, 0, 4, 2.2], [4, 1, 6, 2.2]], [[0, 2.2, 6, 4]]], { schmal: true }), aus = pr([[[0, 0, 4, 2.2]], [[0, 2.2, 6, 4]]], {});
  assert.ok(aus.breite < 0.01, `ohne Parameter wie bisher: ${aus.breite}`);
  assert.ok(ohneV.breite > 0.1, `Arm 2 × 1,2 m, im Vorbild nicht: ${ohneV.breite}`);
  assert.ok(mitV.breite < 0.01, `derselbe Arm im Vorbild: ${mitV.breite}`);
  M.erzeuge(fassung("grundriss6", {}), zufall(1)); M.setzeFeld(null);
});

test("Lösung des Dienstes mit schmalem Arm: wird übernommen (der Arm ist ein angezeigter Mangel, keine Ablehnung); schmal danach wieder an", () => {
  const feld = { b: 6, h: 4, umriss: [[0, 0], [4, 0], [4, 1], [6, 1], [6, 4], [0, 4]], kanten: ["fassade", "innen", "innen", "innen", "innen", "innen"] };
  M.registriere({ programme: { t_arm2: { titel: "Arm", feld, paare: [[0, 1]], vorbild: [[[0, 0, 4, 2.2]], [[0, 2.2, 6, 4]]],
    raeume: [["Zimmer", "Room", 10, 2.0, { fassade: true }], ["Flur", "Hall", 9, 1.0, null]] } }, fassungen: { t_arm2: { programm: "t_arm2" } } });
  const z = M.erzeuge(fassung("t_arm2", { schmal: true }), zufall(1)), k = M.PX_M;
  const I = ind(planM([[0, 0, 0, 6, 2.2], [1, 0, 2.2, 6, 4]], k)); I.g.forEach(g => { g.r = g.id; });
  const w = M.planPruefung(I, [[0, 1]], "t_arm2", 300);
  assert.equal(w.gueltig, false, "in der Suche ist der Arm ungültig");
  assert.ok(w.flaeche < 0.01 && w.fehlt === 0 && w.ue < 0.05, `nur die Breite: ${JSON.stringify([w.flaeche, w.fehlt, w.ue, w.breite])}`);
  const rechtecke = I.g.map(g => ({ id: g.id, x1: g.x - g.w / 2, y1: g.y - g.h / 2, x2: g.x + g.w / 2, y2: g.y + g.h / 2 }));
  const T = M.trefferAusLoesung(z, I, rechtecke, zufall(7), false, 0, { funktion: false, schmal: true });
  assert.ok(T, "Lösung des Dienstes wird übernommen");
  assert.ok(M.trefferAusLoesung(z, I, rechtecke, zufall(7), false, 0), "auch ohne regler (Nachfrage ohne Fassade)");
  assert.equal(M.SCHMAL, true, "Parameter der Suche unverändert");
  M.erzeuge(fassung("grundriss6", {}), zufall(1)); M.setzeFeld(null);
});
