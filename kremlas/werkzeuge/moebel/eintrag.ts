// KREMLAS · Möblierung im Browser: der SpatialTimber-Furnisher (Bauhaus-InfAU, furnisher-engine) als ein Bündel für Browser und Node.
// Gleicher Ablauf wie furnisher-for-rhino/engine-cli/src/batch.ts (Versuch 0, bei Raumfehlern zwei leicht gestörte Wiederholungen,
// je Raum der erste gelungene Versuch, offene Küche und Wohnraum als Gruppe), damit die App dasselbe Urteil fällt wie die
// Grundrissstudie (Dienstprüfung B3c). Gebaut mit bauen.mjs nach kremlas/moebel.js.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 10.12.2026 · CC BY 4.0 (dieser Rahmen; der Furnisher: siehe QUELLE.md)
import { furnishApartment, apartmentSummaryOf } from "FURNISHER/furnisher-engine/src/engine/apartment";
import polygonClipping from "polygon-clipping";

/** Vereinigung von Vielecken (polygon-clipping, MIT) für die Prüfung in bewohnbar.js */
export const vereinige = (...p: any[]) => (polygonClipping as any).union(...p);

type Pt = [number, number];
const rotate = (p: Pt, deg: number): Pt => { const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; };
const round3 = (p: Pt): Pt => [Math.round(p[0] * 1000) / 1000, Math.round(p[1] * 1000) / 1000];
const STOERUNG: ((p: Pt) => Pt)[] = [p => round3(rotate(p, 0.7)), p => [p[0] + 0.0007, p[1] - 0.0007]];

/** Dichte Suche und Maßstab nach echten Wohnungen (19.12.2026), nur wenn die Anfrage sie verlangt */
const dicht = (req: any) => ({ ...(req.denseSearch ? { denseSearch: true } : {}), ...(req.compactStandard ? { compactStandard: true } : {}), ...(req.keepWays ? { keepWays: true } : {}) });

function gestoert(req: any, f: (p: Pt) => Pt) {
  return { rooms: req.rooms.map((r: any) => ({ ...r, polygon: r.polygon.map((p: Pt) => f(p)), ...(r.doors ? { doors: r.doors.map((p: Pt) => f(p)) } : {}), ...(r.windows ? { windows: r.windows.map((p: Pt) => f(p)) } : {}),
      ...(r.access ? { access: r.access.map((S: Pt[][]) => S.map(s => s.map(p => f(p)))) } : {}) })),
    doors: req.doors?.map((d: Pt) => f(d)), aptType: req.aptType, flexibleKitchen: req.flexibleKitchen, doorSwingArc: req.doorSwingArc, ...dicht(req) };
}

/** Eine Wohnung möblieren: Anfrage wie furnisher-batch.cjs (rooms, doors, aptType, doorSwingArc) → {id, rooms: [...], apartment}
    oder {id, error}. geometrie: Möbel als Linien mitliefern (zum Zeichnen). */
export function moebliere(req: any, geometrie = false) {
  const erg = moebliereEinmal(req, geometrie);
  return req.tuerwahl ? tuerenRuecken(req, erg, geometrie) : erg;
}

// ─── Türlage (19.12.2026) ─────────────────────────────────────────────────────────────────────────────────────────────────────
// Die Pläne von KREMLAS legen fest, welche Räume verbunden sind, nicht wo die Tür in der gemeinsamen Wand sitzt. Bleibt ein Raum mit
// der Tür in der Wandmitte leer, werden andere Lagen auf den geraden gemeinsamen Wandstücken versucht: erst eine Tür des Raums, dann
// zwei zugleich. Angenommen wird nur eine Lage, mit der der Raum möbliert ist und kein vorher möblierter Raum leer wird.
const HALB = 0.5, SCHRITT = 0.5, ABSTAND = 1.0;                       // halbe Tür mit Anschlag, Raster und Mindestabstand zweier Türen (m)
const VERSUCHE_RAUM = 30, VERSUCHE = 80;                               // Grenzen (Zahl der Versuche, nicht Zeit: gleiches Ergebnis auf jedem Rechner)
const weit = (p: Pt, q: Pt) => Math.hypot(p[0] - q[0], p[1] - q[1]);
function aufRand(p: Pt, P: Pt[]): Pt {                                 // wie bewohnbar.js
  let best = Infinity, q: Pt = p;
  P.forEach((a, i) => { const b = P[(i + 1) % P.length], dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
    const t = L ? Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)) : 0, c: Pt = [a[0] + t * dx, a[1] + t * dy], d = weit(c, p);
    if (d < best - 1e-12) { best = d; q = c; } });
  return round3(q);
}
/** Mögliche Lagen einer Tür: Enden der geraden Stücke, dann im Raster dazwischen */
function lagen(w: any): Pt[] {
  const aus: Pt[] = [];
  for (const [a, e] of w.stuecke as [Pt, Pt][]) {
    const L = weit(a, e); if (L < 2 * HALB - 1e-6) continue;
    const bei = (s: number): Pt => [a[0] + (e[0] - a[0]) * s / L, a[1] + (e[1] - a[1]) * s / L], S = [HALB, L - HALB];
    for (let s = HALB + SCHRITT; s < L - HALB; s += SCHRITT) S.push(s);
    for (const s of S) { const q = bei(s); if (weit(q, w.p) > 0.1 && !aus.some(o => weit(o, q) < 0.1)) aus.push(q); }
  }
  return aus;
}
/** Steht die Wand, in der die Tür sitzt, eher senkrecht? (zum Zeichnen) */
function senkrecht(w: any, p: Pt): boolean {
  let best = Infinity, s = false;
  for (const [a, e] of w.stuecke as [Pt, Pt][]) { const d = weit(p, aufRand(p, [a, e])); if (d < best) { best = d; s = Math.abs(e[1] - a[1]) > Math.abs(e[0] - a[0]); } }
  return s;
}
function tuerenRuecken(req: any, erg: any, geometrie: boolean) {
  const W = req.tuerwahl, n = W.paare.length;
  let P: Pt[] = W.paare.map((w: any) => w.p);
  // Türblatt so, wie die Möblierung des Raums es braucht, in den die Tür aufgeht (paar[1], sonst paar[0]): angel = Seite des Bands
  // entlang der Wand (1: größere Koordinate), breit (m), aussen = schlägt aus dem Raum heraus auf
  const blatt = (e: any, w: any, p: Pt) => {
    const k = w.raeume[w.raeume.length - 1], B = k === undefined ? [] : e.rooms[k].tuerblatt || [];
    const b = B.filter((x: any) => weit(x.p, p) < 0.3).sort((x: any, y: any) => weit(x.p, p) - weit(y.p, p))[0];
    if (!b) return {};
    const s = senkrecht(w, p) ? 1 : 0;
    return { angel: b.band[s] > b.p[s] ? 1 : -1, breit: b.breit, ...(b.aussen ? { aussen: true } : {}) };
  };
  const ausgabe = (e: any) => {
    const t = W.paare.map((w: any, i: number) => ({ paar: w.paar, p: round3(P[i]), ...(weit(P[i], w.p) > 0.01 ? { gerueckt: true } : {}), senkrecht: senkrecht(w, P[i]), ...blatt(e, w, P[i]) }));
    e.rooms.forEach((r: any) => delete r.tuerblatt);
    return Object.assign(e, { tueren: t });
  };
  if (erg.error) return erg;
  const voll = (e: any) => e.rooms.map((r: any) => !!(r.furnished && !r.error));
  // jeder Raum bekommt nur seine eigenen Türen (nicht die der Nachbarn, die nah an seiner Wand liegen)
  const mitTueren = (lage: Pt[]) => req.rooms.map((r: any, k: number) => ({ ...r, doors: [...W.fest.filter((f: any) => f.raum === k).map((f: any) => f.p),
    ...W.paare.flatMap((w: any, i: number) => (w.raeume.includes(k) ? [aufRand(lage[i], r.polygon)] : []))] }));
  // Räume mit offener Küche hängen zusammen (Furnisher): immer gemeinsam rechnen
  const offen = req.rooms.some((r: any) => r.open) ? req.rooms.map((r: any, k: number) => (r.name === "Kitchen" || r.name === "Living room" ? k : -1)).filter((k: number) => k >= 0) : [];
  const frei = (i: number, q: Pt, lage: Pt[]) => {                     // Abstand zu den anderen Türen derselben Räume
    const r = new Set<number>(W.paare[i].paar);
    return W.paare.every((w: any, j: number) => j === i || !w.paar.some((x: number) => r.has(x)) || weit(lage[j], q) >= ABSTAND) &&
      W.fest.every((f: any) => !W.paare[i].raeume.includes(f.raum) || weit(f.p, q) >= ABSTAND);
  };
  let f = voll(erg), alle = 0, bewegt = false;
  for (let r = 0; r < f.length && alle < VERSUCHE; r++) {
    if (f[r]) continue;
    const D: [number, Pt[]][] = [];
    W.paare.forEach((w: any, i: number) => { if (w.raeume.includes(r)) D.push([i, lagen(w)]); });
    let hier = 0;
    const gut = (lage: Pt[], geaendert: number[]): boolean => {
      hier++; alle++;
      const K = new Set<number>([r, ...geaendert.flatMap(i => W.paare[i].raeume as number[])]);
      if (offen.some((k: number) => K.has(k))) offen.forEach((k: number) => K.add(k));
      const L = [...K].sort((a, b) => a - b), d = mitTueren(lage);
      const rechne = (T: number[]) => furnishApartment({ rooms: T.map(k => d[k]), aptType: req.aptType, flexibleKitchen: req.flexibleKitchen, doorSwingArc: req.doorSwingArc, ...dicht(req) } as any).rooms.map((x: any) => !!(x.furnished && !x.error));
      try {
        if (!offen.includes(r) && L.length > 1 && !rechne([r])[0]) return false;      // erst der leere Raum allein, dann mit den Nachbarn
        const g = rechne(L);
        return L.every((k, j) => (k === r ? g[j] : g[j] || !f[k]));
      } catch { return false; }
    };
    const genug = () => hier >= VERSUCHE_RAUM || alle >= VERSUCHE;
    let neu: Pt[] | null = null;
    for (const [i, Q] of D) for (const q of Q) {
      if (neu || genug()) break;
      if (!frei(i, q, P)) continue;
      const lage = P.slice(); lage[i] = q; if (gut(lage, [i])) neu = lage;
    }
    for (let x = 0; x < D.length; x++) for (let y = x + 1; y < D.length; y++) for (const p of D[x][1].slice(0, 4)) for (const q of D[y][1].slice(0, 4)) {
      if (neu || genug()) break;
      const lage = P.slice(); lage[D[x][0]] = p; lage[D[y][0]] = q;
      if (frei(D[x][0], p, lage) && frei(D[y][0], q, lage) && gut(lage, [D[x][0], D[y][0]])) neu = lage;
    }
    if (neu) { P = neu; f = f.slice(); f[r] = true; bewegt = true; }
  }
  if (!bewegt || !n) return ausgabe(erg);
  const e2 = moebliereEinmal({ ...req, rooms: mitTueren(P) }, geometrie), z = (e: any) => voll(e).filter((x: boolean) => !x).length;
  if (e2.error || z(e2) >= z(erg)) { P = W.paare.map((w: any) => w.p); return ausgabe(erg); }
  return ausgabe(e2);
}

function moebliereEinmal(req: any, geometrie = false): any {
  const stumm = [console.log, console.debug, console.info];
  console.log = console.debug = console.info = () => {};
  try {
    const opt = { rooms: req.rooms, doors: req.doors, aptType: req.aptType, flexibleKitchen: req.flexibleKitchen, doorSwingArc: req.doorSwingArc, ...dicht(req) };
    const res0: any = furnishApartment(opt as any);
    const merged = res0.rooms.map((room: any) => ({ room, recovered: 0 }));
    const groupOf = res0.rooms.map((_: any, i: number) => {
      const g = new Set<number>([i]);
      for (let grew = true; grew;) { grew = false; for (const j of [...g]) for (const k of res0.rooms[j].openRooms ?? []) if (!g.has(k)) { g.add(k); grew = true; } }
      return [...g].sort((a, b) => a - b);
    });
    for (let attempt = 1; attempt <= STOERUNG.length; attempt++) {
      if (!merged.some((m: any) => m.room.error)) break;
      try {
        const resA: any = furnishApartment(gestoert(req, STOERUNG[attempt - 1]) as any);
        const done = new Set<number>();
        resA.rooms.forEach((_: any, i: number) => {
          if (done.has(i)) return;
          const g = groupOf[i]; g.forEach((j: number) => done.add(j));
          if (!g.some((j: number) => merged[j].room.error)) return;
          if (g.some((j: number) => resA.rooms[j]?.error)) return;
          for (const j of g) merged[j] = { room: resA.rooms[j], recovered: attempt };
        });
      } catch { /* Wiederholung ganz gescheitert: keine Rettung in dieser Runde */ }
    }
    const rooms = merged.map(({ room, recovered }: any) => ({
      name: room.name, score: room.score, furnished: room.furnished, ...(room.error ? { error: room.error } : {}), ...(recovered ? { recovered } : {}),
      ...(req.tuerwahl ? { tuerblatt: room.doors.map((d: any) => ({ p: [(d.rect[0][0] + d.rect[1][0]) / 2, (d.rect[0][1] + d.rect[1][1]) / 2], band: d.rect[d.hingeAtIndex], breit: d.width, ...(d.outward ? { aussen: true } : {}) })) } : {}),
      ...(room.fallback ? { ersatz: room.fallback.id } : {}), ...(room.shared ? { ohne: room.shared } : {}),
      ...(geometrie ? { steps: room.steps.map((s: any) => ({ furnitureName: s.furnitureName, geometry: s.geometry })) } : {}) }));
    return { id: req.id, aptType: res0.aptType, apartment: apartmentSummaryOf(req.rooms, merged.map((m: any) => m.room)), rooms };
  } catch (err: any) {
    return { id: req.id, error: String((err && err.message) || err) };
  } finally { [console.log, console.debug, console.info] = stumm; }
}
