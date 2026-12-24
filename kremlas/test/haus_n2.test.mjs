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

// Web-App, Tab Sammlung, Hausmodus mit n2 (23.12.2026): Haus sd021dc35fd4 aus Swiss Dwellings (CC BY 4.0) wie live, mit den Prüfdaten je Geschoss
const M = require("../modell.js"), K = require("../sammlung_laden.js"), { zufall } = require("../../simulationen/_gemeinsam/zufall.js");
const HB = require("./sammlung_haus_n2_beispiel.json"), HID = "sd021dc35fd4", HE = HB[HID], HP = HB.pruefung[HID];

test("Haus mit Bewohnbarkeit: jede Fassung der Regeln hat ihr Obergeschoss mit denselben Regeln", () => {
  const f = K.registriere(M, HID, HE, BW);
  for (const r of ["g", "h", "n", "nh", "n2", "n2h"]) {
    assert.equal(M.FASSUNGEN[f + "_" + r].og, f + "_og_" + r);
    assert.deepEqual(M.PROGRAMME[f + "_og_" + r], r === "nh" || r === "n2h" ? BW.programmMit(BW.programmMit(M.PROGRAMME[f + "_og"], r.slice(0, -1)), "h") : BW.programmMit(M.PROGRAMME[f + "_og"], r));
    assert.ok(M.FASSUNGEN[f + "_og_" + r], "versteckte Fassung des OG");
  }
});

// Ohne Gene sind die Pläne nur angenähert (die Räume wachsen aus den Rechtecken des Plans weiter, wie bei eingeschossigen Einträgen ohne Gene):
// beide Geschosse gültig, dieselben Räume, das Obergeschoss (Treppe fest) auf 0,3 m genau, das Eingangsgeschoss auf 1,0 m
test("Haus ohne Gene im Eintrag: Obergeschoss aus dem Plan, beide Geschosse gültig, Pläne nahe am Lauf", () => {
  const f = K.registriere(M, HID, HE, BW);
  assert.equal(HE.ergebnis.og.gene, null);
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 0, knapp: true, dreh90: true });
  const z = K.startZustand(M, p, HE.ergebnis.plan, zufall, 1, HE.ergebnis.gueltig, HE.ergebnis.gene, HE.ergebnis.og);
  const b = z.eltern[0];
  assert.ok(b.og && b.og.g.length, "Obergeschoss aus dem Plan");
  const PL = K.hausPlan(M, b, { ind: b.og, fest: HE.ergebnis.og.fest }, f + "_n2", true);
  const huelle = L => { const h = {}; for (const q of L.filter(q => !q.z)) { const a = h[q.r] || [1e9, 1e9, -1e9, -1e9]; h[q.r] = [Math.min(a[0], q.x1), Math.min(a[1], q.y1), Math.max(a[2], q.x2), Math.max(a[3], q.y2)]; } return h; };
  for (const [neu, alt, tol] of [[PL.eg, HE.ergebnis.plan, 1.0], [PL.og, HE.ergebnis.og.plan, 0.3]]) {
    const a = huelle(neu), c = huelle(alt);
    assert.deepEqual(Object.keys(a).sort(), Object.keys(c).sort());
    for (const r in a) a[r].forEach((v, i) => assert.ok(Math.abs(v - c[r][i]) < tol, `Raum ${r}: ${a[r]} statt ${c[r]}`));
  }
  M.setzeFeld(M.PROGRAMME[f].feld); M.setzeFest(null);
  assert.equal(M.planPruefung(b, z.paare, f, 300).gueltig, true, "Eingangsgeschoss gültig");
  const PO = M.PROGRAMME[f + "_og"]; M.setzeFeld(PO.feld); M.setzeFest(HE.ergebnis.og.fest);
  assert.equal(M.planPruefung(b.og, PO.paare, f + "_og", 300).gueltig, true, "Obergeschoss gültig");
  M.setzeFeld(null); M.setzeFest(null);
});

test("Haus: Prüfung je Geschoss mit den Hausprogrammen ergibt dasselbe wie der Lauf der Sammlung (n2 bestanden)", () => {
  const f = K.registriere(M, HID, HE, BW), PP = BW.hausProgramme(M.PROGRAMME[f], M.PROGRAMME[f + "_og"]);
  assert.equal(PP.og.wohnErsatz, false);
  const zu = d => ({ baeder: d.b, kuecheOffen: d.o });
  const UE = BW.pruefeGanz(HID, PP.eg, HP.eg.k, zu(HP.eg), HE.ergebnis.plan, false, "n2");
  const UO = BW.pruefeGanz(HID + "_og", PP.og, HP.og.k, zu(HP.og), HE.ergebnis.og.plan, false, "n2");
  assert.deepEqual([UE.maengel[0] + UO.maengel[0], UE.maengel[1] + UO.maengel[1]], [0, 0]);
});

// Zweiter Lauf der Häuser (24.12.2026) schreibt die Gene beider Geschosse mit: „Übernehmen zu KREMLAS“ startet dann genau mit dem Plan der Einzelansicht
// Haus sd7ae50b6603 (Swiss Dwellings, CC BY 4.0) wie live: ohne die Regler des Plans (ergebnis.regler) fehlt im Obergeschoss eine Restfläche
const GID = "sd7ae50b6603", HGE = require("./sammlung_haus_n2_gene.json")[GID];
const rund = L => L.map(q => [q.r, q.x1, q.y1, q.x2, q.y2, !!q.z].map(v => typeof v === "number" ? Math.round(v * 1000) / 1000 : v)).sort((a, c) => String(a).localeCompare(String(c)));
const startPlan = mitReglern => {
  const f = K.registriere(M, GID, HGE, BW), E = HGE.ergebnis;
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 0, knapp: true, dreh90: true });
  const b = K.startZustand(M, p, E.plan, zufall, 1, E.gueltig, E.gene, E.og, mitReglern ? E.regler : undefined).eltern[0];
  const PL = K.hausPlan(M, b, { ind: b.og, fest: E.og.fest }, f + "_n2", true);
  M.setzeFeld(null); M.setzeFest(null);
  return PL;
};
test("Haus mit Genen und Reglern im Eintrag: Start gibt beide Geschosse genau wie im Lauf", () => {
  assert.ok(HGE.ergebnis.gene && HGE.ergebnis.og.gene, "Gene beider Geschosse im Eintrag");
  assert.deepEqual(HGE.ergebnis.regler, { aussenlage: BW.AUSSENLAGE, schmal: true, n2: true });
  const PL = startPlan(true);
  assert.deepEqual(rund(PL.eg), rund(HGE.ergebnis.plan), "Eingangsgeschoss wie im Lauf");
  assert.deepEqual(rund(PL.og), rund(HGE.ergebnis.og.plan), "Obergeschoss wie im Lauf");
  assert.notDeepEqual(rund(startPlan(false).og), rund(HGE.ergebnis.og.plan), "ohne die Regler weicht das Obergeschoss ab");
});
