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

function gestoert(req: any, f: (p: Pt) => Pt) {
  return { rooms: req.rooms.map((r: any) => ({ ...r, polygon: r.polygon.map((p: Pt) => f(p)), ...(r.windows ? { windows: r.windows.map((p: Pt) => f(p)) } : {}) })),
    doors: req.doors?.map((d: Pt) => f(d)), aptType: req.aptType, flexibleKitchen: req.flexibleKitchen, doorSwingArc: req.doorSwingArc };
}

/** Eine Wohnung möblieren: Anfrage wie furnisher-batch.cjs (rooms, doors, aptType, doorSwingArc) → {id, rooms: [...], apartment}
    oder {id, error}. geometrie: Möbel als Linien mitliefern (zum Zeichnen). */
export function moebliere(req: any, geometrie = false) {
  const stumm = [console.log, console.debug, console.info];
  console.log = console.debug = console.info = () => {};
  try {
    const opt = { rooms: req.rooms, doors: req.doors, aptType: req.aptType, flexibleKitchen: req.flexibleKitchen, doorSwingArc: req.doorSwingArc };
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
      ...(geometrie ? { steps: room.steps.map((s: any) => ({ furnitureName: s.furnitureName, geometry: s.geometry })) } : {}) }));
    return { id: req.id, aptType: res0.aptType, apartment: apartmentSummaryOf(req.rooms, merged.map((m: any) => m.room)), rooms };
  } catch (err: any) {
    return { id: req.id, error: String((err && err.message) || err) };
  } finally { [console.log, console.debug, console.info] = stumm; }
}
