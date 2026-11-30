// node --test advent/tests/seite.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
globalThis.AdventLogik = require("../logik.js");
const S = require("../seite.js");

const speicher = obj => ({ getItem: k => (k in obj ? obj[k] : null), setItem: (k, v) => { obj[k] = v; } });

test("gesperrter Speicher ergibt gültigen Zustand", () => {
  const z = S.ladeZustand({ getItem: () => { throw new Error("blockiert"); } }, () => 0.5);
  assert.equal(z.kalender, "mastodon");
  assert.ok(z.id.length >= 16);
  assert.deepEqual(z.offen, []);
  assert.equal(z.gesehen, false);
});

test("gespeicherter Kalender bleibt", () => {
  const z = S.ladeZustand(speicher({ [S.SPEICHER]: JSON.stringify({ id: "abc", kalender: "facebook", offen: [1, 2, 99, "x"], gesehen: true }) }), () => 0);
  assert.equal(z.kalender, "facebook");
  assert.equal(z.id, "abc");
  assert.deepEqual(z.offen, [1, 2]);
});

test("kaputter Speicher und fremder Kalender werden ersetzt", () => {
  assert.equal(S.ladeZustand(speicher({ [S.SPEICHER]: "{kaputt" }), () => 0.99).kalender, "linkedin");
  assert.equal(S.ladeZustand(speicher({ [S.SPEICHER]: JSON.stringify({ kalender: "myspace" }) }), () => 0).kalender, "instagram");
});

test("Mail-Link übernimmt Kalender, Name und Token", () => {
  const z = S.uebernimmIch({ id: "x", kalender: "instagram", name: null, offen: [3] }, "a".repeat(32), { name: "Anna", kalender: "bluesky" });
  assert.equal(z.kalender, "bluesky");
  assert.equal(z.name, "Anna");
  assert.equal(z.id, "a".repeat(32));
  assert.equal(z.gesehen, true);
  assert.deepEqual(z.offen, [3]);
});

test("unbrauchbare Antwort ändert nichts", () => {
  const z0 = { id: "x", kalender: "instagram" };
  assert.equal(S.uebernimmIch(z0, "a".repeat(32), null), z0);
  assert.equal(S.uebernimmIch(z0, "a".repeat(32), { kalender: "myspace" }), z0);
});
