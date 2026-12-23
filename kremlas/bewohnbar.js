/* KREMLAS · Bewohnbarkeit: Programme mit Mindestbreiten (Regeln g und h) und die Dienstprüfung ohne Beweisplan aus der Grundrissstudie
   (Planungsgrundlagen Grundrisse/testfeld/bewohnbar/b3.py, Runde B3c, bestätigt 9.12.2026: bewohnbar auf dem Prüfteil 70,3 → 81,1 %).
   Übernommen in KREMLAS am 10.12.2026 (Reinhard König: „übernimm es in KREMLAS und den Dienst“).

   Programme:
     g  das flächengrößte Bad bekommt die Zielbreite 1,70 m (ab 3,0 m²), jedes weitere 1,20 m (ab 1,5 m²)                (Runde B3a)
     h  wie g, dazu Wohnräume: Zimmer/Schlafzimmer 2,40, Küche 2,20, Wohnen und Wohnen/Essen 3,20, Essen 2,80 m           (Runde B3c)
     Mindestbreite = Zielbreite − 0,08 m (Wandzugabe im abgeleiteten Plan), höchstens 0,97 · √Fläche, nie kleiner als bisher.
     n  (16.12.2026, Reinhard König) lichte Breite nach Raumart: Räume mit Tageslicht 2,0, Küche 1,5, Flure/Bäder/WC/Nebenräume 1,0 m,
        höchstens die breiteste Stelle des Raums im Original; Bäder wie g. Dazu in der Prüfung (pruefe mit regeln "n"): Außenraum mit der
        Längsseite an der Fassade (Berührung ≥ 0,8 · längere Seite) und keine Fläche ≥ 0,5 m² schmaler als die Mindestbreite.
   Dienstprüfung eines Plans (Räume als Rechtecke/Vielecke in m im Rahmen des Programms):
     Stufe 1  jeder Aufenthaltsraum (opt.fassade) hat ≥ 0,9 m Außenwand (jede Kante, die nicht an Nachbarn grenzt, oder Wand zu einem
              Außenraum; ein Essraum darf sein Licht über einen offenen Nachbarn mit Fassade bekommen), die Wohnungstür liegt am Eingang,
              jeder Innenraum ist vom Eingang aus über Wände ≥ Türbreite erreichbar
     Stufe 2  jeder angefragte Raum wird vom Furnisher möbliert (moebel.js), die Bäder erreichen die Zielbreiten der Regel g
     Mängel = (Zahl der Mängel in Stufe 1, Zahl der Mängel in Stufe 2); (0, 0) = bestanden; weniger Mängel (erst Stufe 1) ist besser.
   Geometrie wie die Python-Fassung (shapely): Abstände an Ecken mit Gehrung (Rechtecke um das Spiel vergrößert), Türpunkte und
   Fenster nach denselben Regeln (Planungsgrundlagen Grundrisse/testfeld/pruefer/bewohnbar.py, moebel.py). Reine Funktionen, in Node
   testbar (test/bewohnbar.test.mjs); die Vereinigung von Vielecken kommt aus moebel.js (polygon-clipping).
   UMD: window.KremlasBewohnbar im Browser, module.exports in Node.
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 10.12.2026 · CC BY 4.0 */
(function (wurzel, fabrik) {
  if (typeof module === "object" && module.exports) module.exports = fabrik(require("./moebel.js"));
  else wurzel.KremlasBewohnbar = fabrik(wurzel.KremlasMoebel);
})(typeof self !== "undefined" ? self : this, function (Moebel) {
  "use strict";
  const RAUM_ZIEL = { "Zimmer": 2.4, "Schlafzimmer": 2.4, "Küche": 2.2, "Wohnen": 3.2, "Wohnen/Essen": 3.2, "Essen": 2.8 };
  const ZIEL = [1.70, 1.20], G_FLAECHE = [3.0, 1.5], ABZUG = 0.08, FASSADE_M = 0.9, FENSTER_MIN = 0.9, EPS = 1e-6;
  const opt = raum => raum[4] || {};

  /* ---------------------------------------------------------------- Programme g und h */
  /** {Raum: neue Mindestbreite} nach Regel g bzw. h (b3.py neue_mb) */
  function mindestNeu(prog, regel) {
    if (regel === "n" || regel === "n2") return breitenN(prog, regel === "n2").neu;
    const R = prog.raeume, m = {};
    if (regel === "h") R.forEach((x, r) => { if (RAUM_ZIEL[x[0]] != null && !opt(x).fest && !opt(x).aussen) m[r] = RAUM_ZIEL[x[0]]; });
    const baeder = R.map((x, r) => r).filter(r => R[r][0] === "Bad").sort((a, b) => R[b][2] - R[a][2]);
    baeder.forEach((r, j) => { if (R[r][2] >= G_FLAECHE[Math.min(j, 1)]) m[r] = ZIEL[Math.min(j, 1)]; });
    const neu = {};
    for (const r in m) {
      const alt = R[r][3] || 0, w = Math.max(alt, Math.min(m[r] - ABZUG, 0.97 * Math.sqrt(R[r][2])));
      if (w > alt + 1e-9) neu[r] = Math.round(w * 1000) / 1000;
    }
    return neu;
  }
  /* ---------------------------------------------------------------- Programm n (16.12.2026, Reinhard König) */
  /* Lichte Mindestbreite nach Raumart: Räume mit Tageslicht (opt.fassade) 2,0 m, damit die Bereiche nutzbar sind; Küche 1,5 m; Flure, Bäder,
     WC und Nebenräume 1,0 m. Höchstens so breit wie der Raum im Original (lichte Breite = kürzere Seite des
     Rechtecks im Vorbild − Wand), damit das Programm lösbar bleibt (Entscheidung Reinhard König 16.12.2026: „Regel, höchstens Original“).
     Räume aus mehreren Teilen (opt.teile, je Teil ein Rechteck des Vorbilds) bekommen die Regel je Teil (opt.mbTeile): eine kleine Nische
     bleibt so schmal wie im Original, der Hauptteil wird breiter; der Wert des Raums (Spalte 3) ist der kleinste der Teile.
     Bäder behalten die Zielbreiten der Regel g, kein Wert sinkt unter den bisherigen. Feste Räume, Außenräume und Treppen bleiben.
     Die Werte sind eine Voreinstellung für Wohnungen (Raumart über Eigenschaften, Küche über den Namen), kein Teil des Modells. */
  const BREITE_N = { fassade: 2.0, kueche: 1.5, neben: 1.0 }, KUECHE = new Set(["Küche"]);
  /* Regeln n2 (19.12.2026, Reinhard König: „Balkon mindestens 1,0 m tief reicht“): Außenräume mindestens 1,0 m tief, höchstens wie im Original. */
  const BALKON_TIEFE = 1.0;
  /** Regelbreite der Raumart oder null (Raum bleibt) */
  function regelBreite(x, n2) {
    const o = opt(x);
    if (n2 && o.aussen && !o.fest) return BALKON_TIEFE;
    if (o.fest || o.aussen || o.treppe || x[0] === "Treppe") return null;
    return o.fassade ? BREITE_N.fassade : KUECHE.has(x[0]) ? BREITE_N.kueche : BREITE_N.neben;
  }
  /** Lichte Breite des Raums r im Original: breiteste Stelle (kürzere Seite eines Rechtecks des Vorbilds − Wand) oder null ohne Vorbild */
  function breiteOriginal(prog, r) {
    const V = prog.vorbild && prog.vorbild[r]; if (!V || !V.length) return null;
    const wand = (prog.feld && prog.feld.wand) || 0;
    return Math.max(...V.map(q => Math.min(q[2] - q[0], q[3] - q[1]) - wand));
  }
  /** Programm n mit Befund: {neu: {Raum: Mindestbreite}, teile: {Raum: [Mindestbreite je Teil]}, gekappt: [{r, name, regel, original}],
      teileGekappt: [{r, k, name, regel, original}]} – gekappt: Hauptteil im Original schmaler als die Regel; teileGekappt: weitere Teile */
  function breitenN(prog, n2) {
    const R = prog.raeume, neu = {}, teile = {}, gekappt = [], teileGekappt = [], bad = mindestNeu(prog, "g"), wand = (prog.feld && prog.feld.wand) || 0;
    const r3 = v => Math.round(v * 1000) / 1000;
    R.forEach((x, r) => {
      const z = regelBreite(x, n2); if (z == null) return;
      const alt = x[3] || 0, V = prog.vorbild && prog.vorbild[r], T = opt(x).teile;
      const jeTeil = V && V.length > 1 && T && T.length === V.length;
      // Original je Teil (mit Teilen) bzw. breiteste Stelle des Raums (ohne)
      const O = !V || !V.length ? [null] : jeTeil ? V.map(q => Math.min(q[2] - q[0], q[3] - q[1]) - wand) : [breiteOriginal(prog, r)];
      const W = O.map((o, k) => {
        if (o != null && o < z - 1e-9) (k ? teileGekappt : gekappt).push(Object.assign({ r, name: x[0], regel: z, original: r3(o) }, k ? { k } : {}));
        let w = o != null ? Math.min(z, o) : Math.min(z, 0.97 * Math.sqrt(x[2]));
        if (k === 0 && bad[r] != null) w = Math.max(w, bad[r]);         // Badregel g für den Hauptteil
        return r3(Math.max(alt, w));
      });
      const w = Math.min(...W);
      if (w > alt + 1e-9) neu[r] = w;
      if (W.some(v => v > w + 1e-9)) teile[r] = W;
    });
    return { neu, teile, gekappt, teileGekappt };
  }
  /** Kopie des Programms mit den Mindestbreiten der Regel (g, h oder n). Hat ein Raum schon Breiten je Teil (opt.mbTeile, Programm n),
      heben g und h nur den Hauptteil an. */
  function programmMit(prog, regel) {
    const p = JSON.parse(JSON.stringify(prog));
    if (regel === "n" || regel === "n2") {
      const b = breitenN(prog, regel === "n2");
      for (const r in b.neu) p.raeume[r][3] = b.neu[r];
      for (const r in b.teile) p.raeume[r][4] = Object.assign({}, p.raeume[r][4] || {}, { mbTeile: b.teile[r] });
      return p;
    }
    const neu = mindestNeu(prog, regel);
    for (const r in neu) {
      const o = p.raeume[r][4];
      if (o && o.mbTeile) { o.mbTeile[0] = Math.max(o.mbTeile[0], neu[r]); p.raeume[r][3] = Math.min(...o.mbTeile); }
      else p.raeume[r][3] = neu[r];
    }
    return p;
  }

  /* ---------------------------------------------------------------- Geometrie (m) */
  const flaecheRing = q => { let s = 0; for (let i = 0; i < q.length; i++) { const a = q[i], b = q[(i + 1) % q.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
  const offen = ring => (ring.length > 1 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1]) ? ring.slice(0, -1) : ring.slice();
  function huelle(P) {                                                   // konvexe Hülle (Andrew), gegen den Uhrzeigersinn
    const p = P.map(q => [q[0], q[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); if (p.length < 3) return p;
    const kreuz = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), u = [], l = [];
    for (const q of p) { while (l.length >= 2 && kreuz(l[l.length - 2], l[l.length - 1], q) <= 0) l.pop(); l.push(q); }
    for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (u.length >= 2 && kreuz(u[u.length - 2], u[u.length - 1], q) <= 0) u.pop(); u.push(q); }
    return l.slice(0, -1).concat(u.slice(0, -1));
  }
  /** Räume eines Plans: {r: {stuecke: [konvexe Vielecke], teile: [{aussen: Ring, loecher: [Ringe], flaeche}]}} (Vereinigung je Raum) */
  function raeumeVon(plan) {
    const je = {};
    for (const q of plan) {
      if (q.r == null) continue;
      const v = q.poly ? q.poly.map(p => [p[0], p[1]]) : [[q.x1, q.y1], [q.x2, q.y1], [q.x2, q.y2], [q.x1, q.y2]];
      if (Math.abs(flaecheRing(v)) < 1e-9) continue;
      (je[q.r] = je[q.r] || []).push(v);
    }
    const out = {};
    for (const r in je) {
      const V = je[r].map(v => (flaecheRing(v) < 0 ? v.slice().reverse() : v));
      let mp;
      try { mp = Moebel.vereinige(...V.map(v => [[...v, v[0]]])); } catch (e) { mp = V.map(v => [[...v, v[0]]]); }
      const teile = mp.map(poly => { const aussen = offen(poly[0]), loecher = poly.slice(1).map(offen);
        return { aussen, loecher, flaeche: Math.abs(flaecheRing(aussen)) - loecher.reduce((s, h) => s + Math.abs(flaecheRing(h)), 0) }; })
        .filter(t => t.flaeche > 1e-9);
      out[r] = { stuecke: V.map(huelle), teile };
    }
    return out;
  }
  const groesstes = R => R.teile.reduce((a, t) => (!a || t.flaeche > a.flaeche ? t : a), null);
  /** Konvexes Vieleck um sp mit Gehrung vergrößert (Minkowski-Summe mit dem Quadrat; für Rechtecke genau shapely buffer join_style=2) */
  const gross = (C, sp) => huelle(C.flatMap(([x, y]) => [[x - sp, y - sp], [x + sp, y - sp], [x + sp, y + sp], [x - sp, y + sp]]));
  /** Abschnitt [t0, t1] (0…1) der Strecke a→b in einem konvexen Vieleck (Cyrus-Beck) oder null */
  function clipKonvex(a, b, C) {
    let t0 = 0, t1 = 1; const dx = b[0] - a[0], dy = b[1] - a[1], s = flaecheRing(C) >= 0 ? 1 : -1;
    for (let i = 0; i < C.length; i++) {
      const p = C[i], q = C[(i + 1) % C.length], nx = s * (q[1] - p[1]), ny = -s * (q[0] - p[0]);   // Normale nach außen
      const num = nx * (a[0] - p[0]) + ny * (a[1] - p[1]), den = nx * dx + ny * dy;
      if (Math.abs(den) < 1e-15) { if (num > 1e-12) return null; continue; }
      const t = -num / den;
      if (den > 0) t1 = Math.min(t1, t); else t0 = Math.max(t0, t);
      if (t0 > t1 + 1e-12) return null;
    }
    return [t0, t1];
  }
  const abstandStrecke = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
    let t = L ? ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L : 0; t = Math.max(0, Math.min(1, t)); return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy); };
  function innen(p, C) { const s = flaecheRing(C) >= 0 ? 1 : -1; for (let i = 0; i < C.length; i++) { const a = C[i], b = C[(i + 1) % C.length]; if (s * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) < -1e-12) return false; } return true; }
  const abstandKonvex = (p, C) => innen(p, C) ? 0 : Math.min(...C.map((a, i) => abstandStrecke(p, a, C[(i + 1) % C.length])));
  /** Abschnitt der Strecke a→b im Abstand ≤ r (rund) von einer konvexen Form f (Abstand konvex entlang der Strecke) */
  function clipRund(a, b, f, r) {
    const P = t => [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], d = t => f(P(t));
    let lo = 0, hi = 1;
    for (let i = 0; i < 60; i++) { const m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3; if (d(m1) <= d(m2)) hi = m2; else lo = m1; }
    const tm = (lo + hi) / 2; if (d(tm) > r + 1e-12) return null;
    const rand = (x, y) => { let i0 = x, i1 = y; for (let i = 0; i < 50; i++) { const m = (i0 + i1) / 2; if (d(m) <= r) i1 = m; else i0 = m; } return i1; };
    const t0 = d(0) <= r ? 0 : rand(0, tm), t1 = d(1) <= r ? 1 : (() => { let i0 = tm, i1 = 1; for (let i = 0; i < 50; i++) { const m = (i0 + i1) / 2; if (d(m) <= r) i0 = m; else i1 = m; } return i0; })();
    return [t0, t1];
  }
  const vereinigeIv = L => { const s = L.filter(Boolean).sort((x, y) => x[0] - y[0]), o = [];
    for (const q of s) { if (o.length && q[0] <= o[o.length - 1][1] + 1e-9) o[o.length - 1][1] = Math.max(o[o.length - 1][1], q[1]); else o.push(q.slice()); } return o; };
  /** Teile der Strecke a→b in einer Zone: zone = {gehrung: [konvexe Vielecke, schon vergrößert]} oder {rund: [Abstandsfunktionen], r} */
  function ivStrecke(a, b, zone) {
    const L = zone.gehrung ? zone.gehrung.map(C => clipKonvex(a, b, C)) : zone.rund.map(f => clipRund(a, b, f, zone.r));
    return vereinigeIv(L);
  }
  const laenge = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  /** Zusammenhängende Stücke eines Rings in einer Zone, über Ecken hinweg verbunden: [{len, teile: [[i, t0, t1]]}] */
  function ringStuecke(ring, zone) {
    const n = ring.length, E = [];
    for (let i = 0; i < n; i++) E.push(ivStrecke(ring[i], ring[(i + 1) % n], zone).filter(q => q[1] - q[0] > 1e-12));
    const st = []; let cur = null;
    const start = (() => { for (let i = 0; i < n; i++) { const e = E[i], v = E[(i - 1 + n) % n]; if (!(e.length && e[0][0] <= 1e-9 && v.length && v[v.length - 1][1] >= 1 - 1e-9)) return i; } return 0; })();
    for (let k = 0; k < n; k++) {
      const i = (start + k) % n, Li = laenge(ring[i], ring[(i + 1) % n]);
      for (const [t0, t1] of E[i]) {
        if (cur && t0 <= 1e-9 && cur.offenBis) { cur.teile.push([i, t0, t1]); cur.len += (t1 - t0) * Li; }
        else { if (cur) st.push(cur); cur = { len: (t1 - t0) * Li, teile: [[i, t0, t1]] }; }
        cur.offenBis = t1 >= 1 - 1e-9;
      }
      if (!E[i].length || E[i][E[i].length - 1][1] < 1 - 1e-9) { if (cur) cur.offenBis = false; }
    }
    if (cur) st.push(cur);
    return st;
  }
  /** Punkt auf halber Länge eines Stücks */
  function mitte(ring, s) {
    let rest = s.len / 2; const n = ring.length;
    for (const [i, t0, t1] of s.teile) {
      const a = ring[i], b = ring[(i + 1) % n], L = laenge(a, b) * (t1 - t0);
      if (rest <= L + 1e-12) { const t = t0 + (L ? rest / laenge(a, b) : 0); return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]; }
      rest -= L;
    }
    const [i, , t1] = s.teile[s.teile.length - 1], a = ring[i], b = ring[(i + 1) % n]; return [a[0] + t1 * (b[0] - a[0]), a[1] + t1 * (b[1] - a[1])];
  }
  /** Gerade Stücke der Ränder von P in einer Zone, längstes zuerst: [[Anfang, Ende]] (an Ecken geteilt, kollineare Teile verbunden) */
  function geradeStuecke(P, zone) {
    const aus = [];
    for (const t of P.teile) for (const ring of [t.aussen, ...t.loecher]) for (const s of ringStuecke(ring, zone)) {
      let cur = null;
      for (const [i, t0, t1] of s.teile) {
        const p = ring[i], q = ring[(i + 1) % ring.length], bei = t => [p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])], A = bei(t0), E = bei(t1), L = laenge(A, E);
        if (L < 1e-6) continue;
        const d = [(E[0] - A[0]) / L, (E[1] - A[1]) / L];
        if (cur && Math.abs(cur.d[0] * d[1] - cur.d[1] * d[0]) < 0.05 && cur.d[0] * d[0] + cur.d[1] * d[1] > 0) cur.e = E;
        else { cur = { a: A, e: E, d }; aus.push(cur); }
      }
    }
    return aus.map(x => [x.a, x.e]).sort((x, y) => laenge(...y) - laenge(...x));
  }
  const zoneGehrung = (stuecke, sp) => ({ gehrung: stuecke.map(C => gross(C, sp)) });
  /** Länge der längsten gemeinsamen Wand: Außenring(e) von P in der um sp vergrößerten Form Q (bewohnbar.py wand) */
  function wand(P, Qst, sp) {
    const z = zoneGehrung(Qst, sp); let best = 0;
    for (const t of P.teile) for (const s of ringStuecke(t.aussen, z)) best = Math.max(best, s.len);
    return best;
  }
  /** Lichte Breite: kurze Seite des kleinsten gedrehten umschließenden Rechtecks des größten Teils (masse_beweis.py breite) */
  function breite(R) {
    const t = groesstes(R); if (!t) return 0;
    const h = huelle(t.aussen); if (h.length < 3) return 0;
    let best = null;
    for (let i = 0; i < h.length; i++) {
      const a = h[i], b = h[(i + 1) % h.length], L = laenge(a, b); if (L < 1e-12) continue;
      const ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L;
      let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
      for (const p of h) { const u = p[0] * ux + p[1] * uy, v = -p[0] * uy + p[1] * ux; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
      const A = (u1 - u0) * (v1 - v0); if (!best || A < best.A - 1e-12) best = { A, s: Math.min(u1 - u0, v1 - v0) };
    }
    return best ? best.s : 0;
  }

  /* ---------------------------------------------------------------- Stufe 1 */
  const spiel = prog => 2.0 * Math.max(prog.feld.b, prog.feld.h) / 500 + 0.005;
  const WOHN_ESS = new Set(["Wohnen", "Wohnen/Essen", "Wohnküche", "Küche", "studio"]);
  function fassadeSegmente(prog, kanten) {
    const U = prog.feld.umriss || [], S = [];
    for (let k = 0; k < U.length; k++) if (kanten[k] === "fassade") S.push([U[k], U[(k + 1) % U.length]]);
    return S;
  }
  function fassadeVon(prog, kanten, R, r) {
    const sp = spiel(prog), z = zoneGehrung(R[r].stuecke, sp); let best = 0;
    for (const [a, b] of fassadeSegmente(prog, kanten)) best = Math.max(best, ivStrecke(a, b, z).reduce((s, q) => s + (q[1] - q[0]) * laenge(a, b), 0));
    prog.raeume.forEach((x, q) => { if (opt(x).aussen && R[q]) best = Math.max(best, wand(R[r], R[q].stuecke, sp)); });
    return best;
  }
  /** {Raum: längstes Stück Außenwand} der Räume mit opt.fassade */
  function fassadeJe(prog, kanten, R) {
    const je = {};
    prog.raeume.forEach((x, r) => { if (opt(x).fassade && R[r]) je[r] = Math.round(fassadeVon(prog, kanten, R, r) * 1000) / 1000; });
    return je;
  }
  function stufe1(prog, kanten, R, fassadeM = FASSADE_M) {
    const P = prog.raeume, sp = spiel(prog), fe = prog.feld;
    const tuer = (fe.tuer != null ? fe.tuer : 0.9) + (fe.tuerRand != null ? fe.tuerRand : 0.2);
    const je = fassadeJe(prog, kanten, R);
    let fehlt = Object.keys(je).map(Number).filter(r => je[r] < fassadeM - EPS);
    const essenUeber = [];
    for (const r of fehlt.slice()) {
      if (P[r][0] !== "Essen") continue;
      const ok = P.some((x, q) => q !== r && WOHN_ESS.has(x[0]) && R[q] && wand(R[r], R[q].stuecke, sp) >= tuer - EPS &&
        ((je[q] != null ? je[q] : Math.round(fassadeVon(prog, kanten, R, q) * 1000) / 1000) >= fassadeM - EPS));
      if (ok) { fehlt = fehlt.filter(x => x !== r); essenUeber.push(r); }
    }
    const innenR = P.map((x, r) => r).filter(r => R[r] && !opt(P[r]).fest && !opt(P[r]).aussen && P[r][0] !== "Treppe");
    const ein = fe.eingang; let eingang = null, start = new Set();
    if (ein) {
      const E = [[ein[0], ein[1]], [ein[2], ein[1]], [ein[2], ein[3]], [ein[0], ein[3]]];
      const anliegend = new Set(innenR.filter(r => wand(R[r], [E], sp) >= tuer - EPS));
      const tuerR = new Set(prog.paare.filter(([a, b]) => a === -1 || b === -1).map(([a, b]) => (b === -1 ? a : b)));
      const schnitt = [...tuerR].filter(r => anliegend.has(r));
      eingang = tuerR.size ? schnitt.length > 0 : anliegend.size > 0;
      start = new Set(schnitt.length ? schnitt : anliegend);
    }
    const erreicht = new Set(start), offenL = [...start];
    while (offenL.length) { const a = offenL.pop(); for (const b of innenR) if (!erreicht.has(b) && wand(R[a], R[b].stuecke, sp) >= tuer - EPS) { erreicht.add(b); offenL.push(b); } }
    let unerreicht = start.size ? innenR.filter(r => !erreicht.has(r)) : null;
    /* Haus (neu, 23.12.2026, Reinhard König: n2 auch für zweigeschossige Wohnungen): Räume mit opt.treppe verbinden die Geschosse.
       Im Geschoss mit Wohnungstür muss die Treppe von ihr aus erreichbar sein; im Geschoss ohne Wohnungstür ist die Treppe der Zugang,
       von dem aus jeder Raum erreichbar sein muss. Programme ohne opt.treppe (alle eingeschossigen) bleiben unverändert. */
    const st = P.map((x, r) => r).filter(r => R[r] && opt(P[r]).treppe);
    const anTreppe = (r, s) => wand(R[r], R[s].stuecke, sp) >= tuer - EPS;
    if (st.length && !ein) {
      const s0 = innenR.filter(r => st.some(s => anTreppe(r, s))), er = new Set(s0), of = [...s0];
      while (of.length) { const a = of.pop(); for (const b of innenR) if (!er.has(b) && wand(R[a], R[b].stuecke, sp) >= tuer - EPS) { er.add(b); of.push(b); } }
      unerreicht = innenR.filter(r => !er.has(r));
    } else if (st.length && unerreicht) unerreicht = unerreicht.concat(st.filter(s => ![...erreicht].some(r => anTreppe(r, s))));
    return { fassade: { je, fehlt }, essen_ueber: essenUeber, eingang, unerreicht, ok: !fehlt.length && eingang !== false && !(unerreicht && unerreicht.length) };
  }

  /* ---------------------------------------------------------------- Badregel g ohne Beweisplan */
  function badBreiten(prog, R) {
    return prog.raeume.map((x, r) => r).filter(r => prog.raeume[r][0] === "Bad" && R[r]).map(r => [r, breite(R[r])]).sort((a, b) => b[1] - a[1]);
  }
  function badDienst(prog, R) {
    const fl = prog.raeume.filter(x => x[0] === "Bad").map(x => x[2]).sort((a, b) => b - a);
    const rang = fl.map((a, j) => j).filter(j => fl[j] >= G_FLAECHE[Math.min(j, 1)] && 0.97 * Math.sqrt(fl[j]) >= ZIEL[Math.min(j, 1)] - ABZUG);
    const bb = badBreiten(prog, R);
    return rang.every(j => j >= bb.length || bb[j][1] >= ZIEL[Math.min(j, 1)] - EPS);
  }

  /* ---------------------------------------------------------------- Regeln n ohne Beweisplan (16.12.2026, Reinhard König) */
  const AUSSENLAGE = 0.8, SCHMAL_M2 = 0.5, RASTER = 0.05, TIEF = 0.3;
  /** Punkt in einem Raumteil (Außenring ohne Löcher, gerade-ungerade-Regel) */
  function imTeil(x, y, t) {
    let c = false;
    for (const ring of [t.aussen, ...t.loecher]) for (let i = 0, n = ring.length; i < n; i++) {
      const a = ring[i], b = ring[(i + 1) % n];
      if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c;
    }
    return c;
  }
  /** Fläche (m²) eines Raums, die schmaler ist als s: Raster von 5 cm, Öffnung mit einem achsparallelen Quadrat der Seite s (Erosion, dann
      Dilatation); was dabei wegfällt, ist schmaler. Davon zählt nur, was selbst mindestens TIEF = 0,3 m tief ist (zweite Öffnung): flache
      Nischen und Versprünge des Umrisses sind keine schmalen Arme. Auf etwa eine Rasterweite genau (zugunsten des Plans). */
  function schmalFlaeche(Rr, s, h = RASTER) {
    const T = Rr.teile; if (!T.length) return 0;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const t of T) for (const [x, y] of t.aussen) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    const nx = Math.max(1, Math.ceil((x1 - x0) / h)), ny = Math.max(1, Math.ceil((y1 - y0) / h)), A = new Uint8Array(nx * ny);
    let n = 0;
    for (let i = 0; i < ny; i++) for (let j = 0; j < nx; j++) {
      const x = x0 + (j + 0.5) * h, y = y0 + (i + 0.5) * h;
      if (T.some(t => imTeil(x, y, t))) { A[i * nx + j] = 1; n++; }
    }
    // Fenster [v, v+k-1] (vor = true) bzw. [v-k+1, v] (vor = false) entlang x (achse 0) oder y (achse 1): alle (Erosion) bzw. eines (Dilatation)
    const fenster = (B, achse, alle, vor, k) => {
      const C = new Uint8Array(nx * ny), L = achse ? ny : nx, M2 = achse ? nx : ny, at = (u, v) => (achse ? v * nx + u : u * nx + v);
      for (let u = 0; u < M2; u++) {
        const S = new Int32Array(L + 1); for (let v = 0; v < L; v++) S[v + 1] = S[v] + B[at(u, v)];
        for (let v = 0; v < L; v++) {
          const a = vor ? v : v - k + 1, b = vor ? v + k - 1 : v;
          const lo = Math.max(0, a), hi = Math.min(L - 1, b), z = hi >= lo ? S[hi + 1] - S[lo] : 0;
          C[at(u, v)] = alle ? (a >= 0 && b < L && z === k ? 1 : 0) : (z > 0 ? 1 : 0);
        }
      }
      return C;
    };
    const oeffne = (B, k) => fenster(fenster(fenster(fenster(B, 0, true, true, k), 1, true, true, k), 0, false, false, k), 1, false, false, k);
    const O = oeffne(A, Math.max(1, Math.floor(s / h + 1e-9) - 1)), W = new Uint8Array(A.length);
    for (let q = 0; q < A.length; q++) W[q] = A[q] && !O[q] ? 1 : 0;
    const T2 = oeffne(W, Math.round(TIEF / h)); let weg = 0; for (let q = 0; q < T2.length; q++) weg += T2[q];   // nur Arme ≥ 0,3 m tief
    return weg * h * h;
  }
  /** Breitenregel n ohne Original: Räume mit ≥ SCHMAL_M2 mehr schmaler Fläche als derselbe Raum im Vorbild (höchstens Original);
      schmal = schmaler als die lichte Mindestbreite des Hauptteils (Programm n) plus Wand. {je: {Raum: [schmale Fläche, im Vorbild] in m²},
      fehlt: [Räume]} */
  function breitenPruefen(prog, R, n2) {
    const B = breitenN(prog, n2), wand = (prog.feld && prog.feld.wand) || 0, je = {}, fehlt = [];
    prog.raeume.forEach((x, r) => {
      if (regelBreite(x, n2) == null || !R[r]) return;
      // Räume aus Teilen: gemessen mit der Breite des Hauptteils; so viel schmale Fläche wie im Vorbild ist erlaubt (Nischen, Teile)
      const W = B.teile[r], mb = W ? W[0] : B.neu[r] != null ? B.neu[r] : (x[3] || 0); if (!(mb > 0)) return;
      const f = Math.round(schmalFlaeche(R[r], mb + wand) * 100) / 100; if (f < SCHMAL_M2 - EPS) { je[r] = [f, 0]; return; }
      const V = prog.vorbild && prog.vorbild[r], R0 = V && V.length ? raeumeVon(V.map(q => ({ r, x1: q[0], y1: q[1], x2: q[2], y2: q[3] })))[r] : null;
      const erlaubt = R0 ? Math.round(schmalFlaeche(R0, mb + wand) * 100) / 100 : 0;
      je[r] = [f, erlaubt]; if (f >= erlaubt + SCHMAL_M2 - EPS) fehlt.push(r);
    });
    return { je, fehlt };
  }
  /** Schächte (Regeln n2, 19.12.2026, Reinhard König: „vermutlich selten über 1 qm“; in 518 echten Geschossen sind 97 % von 848 Schächten
      höchstens 1 m² groß): ein fester Raum ohne Treppe ist höchstens 1 m² groß, oder so groß wie im Original, wenn er dort größer ist
      (Spiel 10 %). {je: {Raum: [Fläche, erlaubt] in m²}, fehlt: [Räume]} */
  const SCHACHT_M2 = 1.0;
  function schachtPruefen(prog, R) {
    const je = {}, fehlt = [];
    prog.raeume.forEach((x, r) => {
      const o = opt(x); if (!o.fest || o.treppe || o.aussen || x[0] === "Treppe" || x[1] === "Open to sky" || x[1] === "Void" || !R[r]) return;   // Void: Luftraum eines Hauses (haus.py), kein Schacht (23.12.2026)
      const V = (prog.vorbild && prog.vorbild[r]) || [], im = V.reduce((s, q) => s + (q[2] - q[0]) * (q[3] - q[1]), 0);
      const f = R[r].teile.reduce((s, t) => s + t.flaeche, 0), erlaubt = 1.1 * Math.max(SCHACHT_M2, im, x[2] || 0);
      je[r] = [Math.round(f * 100) / 100, Math.round(erlaubt * 100) / 100]; if (f > erlaubt + EPS) fehlt.push(r);
    });
    return { je, fehlt };
  }
  /** Außenlage ohne Original: jeder Außenraum (opt.aussen) berührt die Fassade auf ≥ anteil · längere Seite seines umschließenden
      Rechtecks (Balkon mit der Längsseite an der Fassade). {je: {Raum: [Berührung m, Längsseite m]}, fehlt: [Räume]} */
  function aussenlagePruefen(prog, kanten, R, anteil = AUSSENLAGE) {
    const sp = spiel(prog), S = fassadeSegmente(prog, kanten), je = {}, fehlt = [];
    prog.raeume.forEach((x, r) => {
      if (!opt(x).aussen || !R[r] || !R[r].teile.length) return;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const t of R[r].teile) for (const [px, py] of t.aussen) { x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); }
      const lang = Math.max(x1 - x0, y1 - y0), z = zoneGehrung(R[r].stuecke, sp);
      const kontakt = S.reduce((s, [a, b]) => s + ivStrecke(a, b, z).reduce((u, q) => u + (q[1] - q[0]) * laenge(a, b), 0), 0);
      je[r] = [Math.round(kontakt * 1000) / 1000, Math.round(lang * 1000) / 1000];
      if (kontakt < anteil * lang - EPS) fehlt.push(r);
    });
    return { je, fehlt };
  }

  /* ---------------------------------------------------------------- Anfrage an den Furnisher (moebel.py anfrage) */
  const TYP = { "Wohnen": "LIVING_ROOM", "Wohnen/Essen": "LIVING_DINING", "Essen": "DINING", "Küche": "KITCHEN", "Wohnküche": "KITCHEN_DINING",
    "Zimmer": "ROOM", "Schlafzimmer": "BEDROOM", "Bad": "BATHROOM", "Flur": "CORRIDOR", "Abstellraum": "STOREROOM" };
  const WOHNEN = new Set(["LIVING_ROOM", "LIVING_DINING", "STUDIO", "KITCHEN_DINING", "DINING"]), ZIMMER = new Set(["ROOM", "BEDROOM"]);
  const r3 = v => Math.round(v * 1000) / 1000;
  function bereinige(poly) {                                             // wie sammlung/werkzeuge/moeblieren.py bereinige
    let out = [];
    for (const q of poly) if (!out.length || Math.abs(q[0] - out[out.length - 1][0]) > .005 || Math.abs(q[1] - out[out.length - 1][1]) > .005) out.push(q);
    if (out.length > 2 && Math.abs(out[0][0] - out[out.length - 1][0]) <= .005 && Math.abs(out[0][1] - out[out.length - 1][1]) <= .005) out.pop();
    let geaendert = true;
    while (geaendert && out.length > 3) {
      geaendert = false;
      for (let i = 0; i < out.length; i++) {
        const a = out[(i - 1 + out.length) % out.length], b = out[i], c = out[(i + 1) % out.length];
        if (Math.abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 0.002) { out.splice(i, 1); geaendert = true; break; }
      }
    }
    if (flaecheRing(out) < 0) out = out.slice().reverse();
    return out.map(([x, y]) => [r3(x), r3(y)]);
  }
  function aufRand(p, poly) {
    let best = null;
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length], dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
      let t = L ? ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L : 0; t = Math.max(0, Math.min(1, t));
      const q = [a[0] + t * dx, a[1] + t * dy], d = Math.hypot(q[0] - p[0], q[1] - p[1]);
      if (!best || d < best.d - 1e-12) best = { d, q };
    }
    return [r3(best.q[0]), r3(best.q[1])];
  }
  /** Anfrage {id, rooms, doors, aptType, doorSwingArc} und index (Raum je Eintrag in rooms). zusatz: {baeder: [Wanne/Dusche je Bad des
      Originals, größtes zuerst: "Bathtube" | "Shower" | null], kuecheOffen: [Räume]} – aus dem Original, je Grundriss der Sammlung vorberechnet */
  /** moebel2 (Regeln n2, 19.12.2026): dichte Suche des Furnishers für Räume, die sonst leer bleiben, und Türen auf der geraden gemeinsamen
      Wand: Grundlage ist die Mitte des längsten geraden Stücks (wie Modell.tueren sie zeichnet; die Mitte der um eine Raumecke laufenden
      Berührung lag bei 4 % der Türen auf der Ecke). tuerwahl nennt dem Furnisher je Paar die geraden Stücke, auf denen er die Tür
      verschieben darf, wenn ein Raum sonst leer bleibt (moebel.js). Dazu der Maßstab nach echten Wohnungen (compactStandard): kleinere
      Möbel, Bad- und WC-Stücke als letzter Ersatz, gemessen an echten Schweizer Wohnungen. Ohne moebel2 alles wie bisher. */
  function anfrage(id, prog, kanten, zusatz, R, moebel2) {
    const P = prog.raeume, U = prog.feld.umriss || [];
    const linien = fassadeSegmente(prog, kanten).slice();
    P.forEach((x, r) => { if (opt(x).aussen && R[r]) for (const t of R[r].teile) for (const ring of [t.aussen, ...t.loecher]) ring.forEach((a, i) => linien.push([a, ring[(i + 1) % ring.length]])); });
    const fz = linien.length ? { rund: linien.map(([a, b]) => p => abstandStrecke(p, a, b)), r: 0.05 } : null;
    const typ = {}; P.forEach((x, r) => { if (!opt(x).fest && !opt(x).aussen) typ[r] = TYP[x[0]] || null; });
    const ids = Object.keys(typ).map(Number), m2 = r => P[r][2], namen = {};
    let wohn = ids.filter(r => WOHNEN.has(typ[r]));
    const zim = ids.filter(r => ZIMMER.has(typ[r]) && m2(r) >= 6).sort((a, b) => m2(b) - m2(a) || a - b);
    if (!wohn.length && zim.length > 1 && prog.wohnErsatz !== false) wohn = [zim.shift()];   // Haus (23.12.2026): kein Ersatz, wenn das andere Geschoss einen Wohnraum hat
    for (const r of wohn) namen[r] = "Living room";
    zim.forEach((r, n) => { namen[r] = n === 0 || n > 4 ? "Bedroom" : `Children ${n}`; });
    const ob = (zusatz && zusatz.baeder) || [], prefer = {};
    ids.filter(r => typ[r] === "BATHROOM").sort((a, b) => m2(b) - m2(a) || a - b).forEach((r, k) => {
      const q = k < ob.length ? ob[k] : null;
      namen[r] = q || m2(r) >= 3.5 ? "Bathroom" : "WC";
      if (q && namen[r] === "Bathroom") prefer[r] = [q];
    });
    const ko = new Set((zusatz && zusatz.kuecheOffen) || []);
    for (const r of ids) if (typ[r] === "KITCHEN") namen[r] = "Kitchen";
    const rooms = [], index = [];
    for (const r of Object.keys(namen).map(Number).sort((a, b) => a - b)) {
      if (!R[r]) continue;
      const t = groesstes(R[r]); if (!t || t.flaeche < 0.5) continue;
      const poly = bereinige(t.aussen); if (poly.length < 3) continue;
      const fen = [];
      if (fz) for (const s of ringStuecke(poly, fz)) if (s.len >= FENSTER_MIN) fen.push(aufRand(mitte(poly, s), poly));
      const raum = { name: namen[r], polygon: poly, windows: fen, area: Math.round(Math.abs(flaecheRing(poly)) * 100) / 100 };
      if (namen[r] === "Kitchen") raum.open = ko.has(r);
      if (prefer[r]) raum.prefer = prefer[r];
      rooms.push(raum); index.push(r);
    }
    const doors = [], ein = prog.feld.eingang, wahl = { fest: [], paare: [] };
    for (const [a, b] of prog.paare) {
      if (a === -1 || b === -1) {
        const r = b === -1 ? a : b, k = index.indexOf(r);
        if (k >= 0 && ein) { const q = aufRand([(ein[0] + ein[2]) / 2, (ein[1] + ein[3]) / 2], rooms[k].polygon); doors.push(q); wahl.fest.push({ raum: k, p: q }); }
        continue;
      }
      if (!R[a] || !R[b]) continue;
      const z = { rund: R[b].stuecke.map(C => p => abstandKonvex(p, C)), r: 0.03 };
      let best = null, ring = null;
      for (const t of R[a].teile) for (const rg of [t.aussen, ...t.loecher]) for (const s of ringStuecke(rg, z)) if (!best || s.len > best.len) { best = s; ring = rg; }
      if (!best || best.len <= 0) continue;
      let c = mitte(ring, best);
      if (moebel2) {
        const st = geradeStuecke(R[a], z);
        if (st.length) c = [(st[0][0][0] + st[0][1][0]) / 2, (st[0][0][1] + st[0][1][1]) / 2];
        wahl.paare.push({ paar: [a, b], raeume: [a, b].map(r => index.indexOf(r)).filter(k => k >= 0), p: c.map(r3), stuecke: st.map(s => s.map(q => q.map(r3))) });
      }
      for (const r of [a, b]) { const k = index.indexOf(r); if (k >= 0) doors.push(aufRand(c, rooms[k].polygon)); }
    }
    // moebel2: jeder Raum nennt seine eigenen Türen (sonst zählt der Furnisher jede Tür, die näher als 0,4 m am Raum liegt)
    if (moebel2) rooms.forEach((r, k) => { r.doors = [...wahl.fest.filter(f => f.raum === k).map(f => f.p), ...wahl.paare.filter(w => w.raeume.includes(k)).map(w => aufRand(w.p, r.polygon))]; });
    const schlaf = Object.values(namen).filter(n => n === "Bedroom" || n.startsWith("Children")).length;
    return { anfrage: Object.assign({ id, rooms, doors, aptType: Math.max(1, Math.min(4, schlaf)), doorSwingArc: true }, moebel2 ? { denseSearch: true, compactStandard: true, keepWays: true, tuerwahl: wahl } : {}), index };
  }

  /* ---------------------------------------------------------------- Dienstprüfung */
  /** Prüfung eines Plans ohne Möblierung: Stufe 1, Badregel, Anfrage an den Furnisher. plan: [{r, x1, y1, x2, y2, poly?}] in m */
  function pruefe(id, prog, kanten, zusatz, plan, regeln) {
    const K = kanten || prog.feld.kanten || [], R = raeumeVon(plan), s1 = stufe1(prog, K, R), bad = badDienst(prog, R);
    const a = anfrage(id, prog, K, zusatz, R, regeln === "n2");
    // Regeln n (16.12.2026): Außenraum mit der Längsseite an der Fassade und Breite nach Raumart zählen in Stufe 1; ohne regeln wie bisher
    // Regeln n2 (19.12.2026): wie n, dazu die bessere Möblierung (anfrage, moebel2)
    if (regeln === "n" || regeln === "n2") { s1.aussenlage = aussenlagePruefen(prog, K, R); s1.breiten = breitenPruefen(prog, R, regeln === "n2");
      if (regeln === "n2") s1.schacht = schachtPruefen(prog, R);
      s1.ok = s1.ok && !s1.aussenlage.fehlt.length && !s1.breiten.fehlt.length && !(s1.schacht && s1.schacht.fehlt.length); }
    return { stufe1: s1, bad, anfrage: a.anfrage, index: a.index,
      m1: s1.fassade.fehlt.length + (s1.eingang === false ? 1 : 0) + (s1.unerreicht ? s1.unerreicht.length : 0) +
          (s1.aussenlage ? s1.aussenlage.fehlt.length : 0) + (s1.breiten ? s1.breiten.fehlt.length : 0) + (s1.schacht ? s1.schacht.fehlt.length : 0) };
  }
  /** Räume ohne Möbel (Antwort des Furnishers; Fehler der ganzen Wohnung = 99 wie in der Studie) */
  const moebelLeer = erg => !erg ? 0 : erg.error ? 99 : (erg.rooms || []).filter(x => !(x.furnished && !x.error)).length;
  /** Mängel (Stufe 1, Stufe 2) aus Prüfung und Antwort des Furnishers */
  const maengel = (p, erg) => [p.m1, (p.anfrage.rooms.length ? moebelLeer(erg) : 0) + (p.bad ? 0 : 1)];
  const besser = (a, b) => !b || a[0] < b[0] || (a[0] === b[0] && a[1] < b[1]);   // a hat weniger Mängel als b
  /** Ganze Prüfung in einem Zug (Node, Tests): Mängel und Einzelbefunde */
  function pruefeGanz(id, prog, kanten, zusatz, plan, geometrie, regeln) {
    const p = pruefe(id, prog, kanten, zusatz, plan, regeln), erg = p.anfrage.rooms.length ? Moebel.moebliere(p.anfrage, !!geometrie) : null;
    return Object.assign(p, { moebel: erg, maengel: maengel(p, erg) });
  }

  /** Haus (23.12.2026, wie haus_n2.cjs der Sammlung): Programme der Prüfung je Geschoss – der Ersatz-Wohnraum der Möblierung gilt nur,
      wenn das ganze Haus keinen Wohnraum hat, und dann nur im Eingangsgeschoss */
  function hausProgramme(eg, og) {
    const o = x => x[4] || {}, wohn = [eg, og].some(p => p.raeume.some(x => WOHNEN.has(TYP[x[0]]) && !o(x).fest && !o(x).aussen));
    return { eg: Object.assign({}, eg, { wohnErsatz: !wohn }), og: Object.assign({}, og, { wohnErsatz: false }) };
  }
  return { RAUM_ZIEL, ZIEL, G_FLAECHE, ABZUG, FASSADE_M, BREITE_N, AUSSENLAGE, mindestNeu, programmMit, regelBreite, breiteOriginal, breitenN,
           breitenPruefen, aussenlagePruefen, schachtPruefen, raeumeVon, breite, wand, stufe1, badDienst, badBreiten,
           anfrage, bereinige, aufRand, pruefe, pruefeGanz, moebelLeer, maengel, besser, hausProgramme };
});
