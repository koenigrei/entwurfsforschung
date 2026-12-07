// Tests des Tabs „Sammlung“ (28.11.2026; node --test): Grundriss aus der Grundrisssammlung laden, als Fassung registrieren,
// Plan des Stapellaufs als Startzustand. Beispiel: eine Wohnung aus Swiss Dwellings (CC BY 4.0), siehe test/sammlung_beispiel.json.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const M = require("../modell.js");
const K = require("../sammlung_laden.js");
const { zufall } = require("../../simulationen/_gemeinsam/zufall.js");
const PAKET = JSON.parse(readFileSync(new URL("./sammlung_beispiel.json", import.meta.url), "utf-8"));
const ID = Object.keys(PAKET).find(k => k.startsWith("sd")), E = PAKET[ID];

test("Sammlung: Kennung aus der Adresse (#sd…, ?id=…, nach dem Schreiben der Simulation), Paketname aus id[2:5]", () => {
  assert.equal(K.idAusAdresse("", "#sd00075003b8"), "sd00075003b8");
  assert.equal(K.idAusAdresse("?id=sd00075003b8", "#saat=3&naehe=0"), "sd00075003b8");
  assert.equal(K.idAusAdresse("", "#sd00075003b8&saat=2"), "sd00075003b8");
  assert.equal(K.idAusAdresse("", "#saat=1"), null);
  assert.equal(K.idAusAdresse("?id=sd-0075003b8", ""), null);                 // nur echte Kennungen (ohne Bindestrich)
  assert.equal(K.paketUrl(K.BASIS, "sd00075003b8"), "../../sammlung/daten/kremlas/000.json.gz");        // lab/grundrissstudie/kremlas/sammlung/ → lab/grundrissstudie/sammlung/daten/
  assert.equal(K.paketUrl("b/", "sd0a1b2c3d4e", "7"), "b/0a1.json.gz?v=7");
});

test("Sammlung: Eintrag als Fassung ks_<id>, Regler aus dem Stapellauf, Feld als Vieleck mit Fassade und Vorraum; übrige Fassungen unverändert", () => {
  const vorher = JSON.stringify(Object.keys(M.FASSUNGEN).filter(f => !f.startsWith("ks_")).map(f => [f, M.FASSUNGEN[f]]));
  const f = K.registriere(M, ID, E);
  assert.equal(f, "ks_" + ID);
  assert.equal(M.FASSUNGEN[f].programm, f);
  for (const [k, v] of Object.entries(E.fassung)) if (k !== "programm") assert.deepEqual(M.FASSUNGEN[f][k], v);
  assert.equal(M.FASSUNGEN[f].naehe, 0); assert.equal(M.FASSUNGEN[f].mindest, true);   // freie Suche voreingestellt (7.12.2026)
  M.setzeFeld(M.PROGRAMME[f].feld);
  assert.ok(M.UMRISS && M.UMRISS.length >= 4 && M.FASSADE.length > 0 && M.EINGANG);
  assert.equal(JSON.stringify(Object.keys(M.FASSUNGEN).filter(q => !q.startsWith("ks_")).map(q => [q, M.FASSUNGEN[q]])), vorher);
  M.setzeFeld(null);
});

test("Sammlung: Plan des Stapellaufs als Startzustand – gültig wie im Lauf, gleiche Saat → gleicher Zustand", () => {
  const f = K.registriere(M, ID, E);
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 1, knapp: true, dreh90: true });
  const z = K.startZustand(M, p, E.ergebnis.plan, zufall, 1, E.ergebnis.gueltig);
  assert.equal(z.programm, f);
  assert.equal(z.eltern.length, z.mu);
  const b = M.beste(z), w = M.planPruefung(b, z.paare, z.programm, 300);
  assert.equal(w.gueltig, true);
  assert.ok(M.aehnlichkeit(b, z.programm).mittel > 0.9);                      // im Lauf 0,97
  const z2 = K.startZustand(M, p, E.ergebnis.plan, zufall, 1, E.ergebnis.gueltig);
  assert.deepEqual(M.beste(z2).g.map(g => [g.id, g.x, g.y, g.w, g.h]), b.g.map(g => [g.id, g.x, g.y, g.w, g.h]));
  // Teile eines Raums tragen die Kennungen wie Modell.geneListe (Hauptteil = Raumnummer, weitere ab n) und hängen an ihrem Anker
  const n = M.PROGRAMME[f].raeume.length;
  for (const g of b.g) if (g.id !== g.r) { assert.ok(g.id >= n); assert.ok(g.an != null); }
  // weiterrechnen geht
  M.schritt(z, p); assert.equal(z.t, 1);
});

test("Sammlung: mit den Genen des Stapellaufs (ergebnis.gene) lädt die App genau dessen Plan – gleiche Gene, gleicher Grundriss, gültig", () => {
  const P2 = JSON.parse(readFileSync(new URL("./sammlung_gene_beispiel.json", import.meta.url), "utf-8"));
  const id = Object.keys(P2).find(k => k.startsWith("sd")), e = P2[id];
  const f = K.registriere(M, id, e);
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 1, knapp: true, dreh90: true });
  const z = K.startZustand(M, p, e.ergebnis.plan, zufall, 1, e.ergebnis.gueltig, e.ergebnis.gene);
  const b = M.beste(z);
  assert.deepEqual(b.g.map(g => [g.id, g.x, g.y, g.w, g.h]), e.ergebnis.gene.map(g => [g.id, g.x, g.y, g.w, g.h]));
  assert.equal(M.planPruefung(b, z.paare, z.programm, 300).gueltig, true);
  const plan = M.grundriss(b, 300, M.TEILE_PX).map(q => [q.r, +(q.x1 / M.PX_M).toFixed(3), +(q.y1 / M.PX_M).toFixed(3), +(q.x2 / M.PX_M).toFixed(3), +(q.y2 / M.PX_M).toFixed(3)]);
  assert.deepEqual(plan, e.ergebnis.plan.map(q => [q.r, q.x1, q.y1, q.x2, q.y2]));
});

test("Sammlung: Haus mit zwei Geschossen (29.11.2026) – OG als versteckte Fassung, Gene beider Geschosse aus dem Lauf, Treppe fest, beide gültig", () => {
  const P3 = JSON.parse(readFileSync(new URL("./sammlung_haus_beispiel.json", import.meta.url), "utf-8"));
  const id = Object.keys(P3).find(k => k.startsWith("sd")), e = P3[id];
  const f = K.registriere(M, id, e), fog = f + "_og";
  assert.equal(M.FASSUNGEN[f].og, fog);
  assert.ok(M.PROGRAMME[fog] && M.PROGRAMME[fog].raeume.some(r => r[4] && r[4].treppe));          // Treppe als Raum mit treppe-Angabe
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 1, knapp: true, dreh90: true });
  const z = K.startZustand(M, p, e.ergebnis.plan, zufall, 1, e.ergebnis.gueltig, e.ergebnis.gene, e.ergebnis.og);
  assert.ok(z.og, "Haus: Zustand des zweiten Geschosses");
  const b = z.eltern[0], og = b.og;                                              // bester Elter = Plan des Laufs, mit seinem OG
  assert.ok(og && og.g, "der Plan des Laufs trägt sein zweites Geschoss");
  assert.deepEqual(b.g.map(g => [g.id, g.x, g.y, g.w, g.h]), e.ergebnis.gene.map(g => [g.id, g.x, g.y, g.w, g.h]));
  assert.deepEqual(og.g.map(g => [g.id, g.x, g.y, g.w, g.h]), e.ergebnis.og.gene.map(g => [g.id, g.x, g.y, g.w, g.h]));
  M.setzeFeld(M.PROGRAMME[f].feld); M.setzeFest(null);
  assert.equal(M.planPruefung(b, z.paare, f, 300).gueltig, true);
  const PO = M.PROGRAMME[fog];
  M.setzeFeld(PO.feld); M.setzeFest(e.ergebnis.og.fest);
  assert.equal(M.planPruefung(og, PO.paare, fog, 300).gueltig, true);
  M.setzeFeld(null); M.setzeFest(null);
});

test("Server-Löser (6.12.2026): aufgabeVon liefert das Format von cpsat.py, trefferAusLoesung führt Rechtecke zurück und prüft", () => {
  const f = K.registriere(M, ID, E);
  const p = Object.assign({}, M.STANDARD, ...M.REGLER.map(k => ({ [k]: M.FASSUNGEN[f][k] })), { fassung: f, naehe: 0 });
  const z = M.erzeuge(p, zufall(1)), ind = z.eltern[0], a = M.aufgabeVon(z, ind);
  for (const k of ["px_m", "breite", "hoehe", "wand", "tuer", "hindernis", "fest", "raeume", "paare", "gene", "plan"]) assert.ok(k in a, k);
  assert.equal(a.raeume.length, M.PROGRAMME[z.programm].raeume.length);
  assert.equal(a.gene.length, ind.g.length);
  assert.ok(a.gene.every(g => Number.isInteger(g.id) && Number.isInteger(g.r)));
  assert.doesNotThrow(() => JSON.parse(JSON.stringify(a)));
  // Rückweg: die eigenen Planrechtecke als „Lösung“; Ergebnis ist ein Treffer (gültig) oder null (ungültig), nie ein Fehler
  const T = M.trefferAusLoesung(z, ind, a.plan.filter(q => !q.zusatz), zufall(7), true, 50);
  assert.ok(T === null || (T.quelle === "cpsat" && T.wert.gueltig && T.programm === z.programm));
});
