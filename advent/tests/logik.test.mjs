// node --test advent/tests/
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const require = createRequire(import.meta.url);
const L = require("../logik.js");
const F = JSON.parse(readFileSync(new URL("./faelle.json", import.meta.url), "utf8"));

test("keine Wiederholung in 24 Tagen, fest je id", () => {
  const a = Array.from({ length: 24 }, (_, i) => L.spruchIndex("abc", i + 1, 300));
  assert.equal(new Set(a).size, 24);
  assert.deepEqual(a, Array.from({ length: 24 }, (_, i) => L.spruchIndex("abc", i + 1, 300)));
});

test("verschiedene Personen bekommen meist verschiedene Sprüche", () => {
  let gleich = 0;
  for (let i = 0; i < 50; i++) if (L.spruchIndex("p" + i, 1, 300) === L.spruchIndex("q" + i, 1, 300)) gleich++;
  assert.ok(gleich < 5, `zu oft gleich: ${gleich}`);
});

test("gemeinsame Fälle (auch für PHP)", () => {
  for (const f of F.spruchIndex) assert.equal(L.spruchIndex(f.id, f.tag, f.anzahl), f.index, JSON.stringify(f));
  for (const f of F.namen) assert.equal(L.nameSauber(f.roh), f.soll, JSON.stringify(f));
  for (const [d, t] of F.tage) assert.equal(L.adventTag(d), t, d);
});

test("Zuteilung immer einer der fünf", () => {
  for (const z of [0, 0.19, 0.2, 0.5, 0.999999, 1, -1, NaN]) assert.ok(L.KALENDER.includes(L.zuteilen(z)));
  assert.equal(L.zuteilen(0), "instagram");
  assert.equal(L.zuteilen(0.999), "linkedin");
});

test("Spruch mit Name nimmt name-Liste, ohne Name die anonyme", () => {
  const v = { de: { name: ["Hallo {name}!", "Tschüss {name}."], anonym: ["Hallo du!"] } };
  assert.match(L.spruch(v, "de", "x", 3, "Anna"), /Anna/);
  assert.equal(L.spruch(v, "de", "x", 3, null), "Hallo du!");
  assert.equal(L.spruch(v, "de", "x", 3, "<b>"), "Hallo du!");
  assert.equal(L.spruch(v, "en", "x", 3, null), "Hallo du!");   // fehlende Sprache → de
});
