/* KREMLAS · Dichte Packung · Bedienung und Darstellung (Modelllogik in modell.js)
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 */
(function () {
  "use strict";
  // Ordner von app.js (alle Tabs laden dieselbe Datei): Furnisher und Web Worker liegen daneben (15.12.2026)
  const BASIS = ((document.currentScript && document.currentScript.src) || location.href).replace(/[?#].*$/, "").replace(/[^/]*$/, "");
  // Tab „Sammlung“ (neu, 28.11.2026): die Seite wartet, bis sammlung_laden.js den Grundriss geholt und als Fassung ks_<id> registriert hat
  const lauf = function () {
  // Seite (neu, 23.11.2026): "packung" (lab/kremlas/) oder "palladio" (lab/kremlas/palladio/, Vorbilder aus vorbilder_palladio.js)
  const SEITE = window.KREMLAS_SEITE || "packung", FA = Modell.FASSUNGEN;
  // Haus mit zwei Geschossen (neu, 15.12.2026, Wunsch Reinhard): in der Fassungsauswahl der dichten Packung das Siza-Haus mit vier Zimmern
  // als freie Variante (Nähe 0) – EG und OG nebeneinander, Treppe in beiden an derselben Stelle, Luftraum über dem Hof
  if (SEITE === "packung" && FA.sz_t4 && !FA.haus2) FA.haus2 = Object.assign({}, FA.sz_t4, { naehe: 0 });
  const VORBILDER = Object.keys(FA).filter(f => f.startsWith(SEITE === "palladio" ? "pal_" : SEITE === "siza" ? "sz_" : SEITE === "sammlung" ? "ks_" : "§") && !FA[f].versteckt);   // Siza: Häuser (EG + OG), das OG läuft versteckt mit
  const START = VORBILDER.includes("pal_emo") ? "pal_emo" : VORBILDER[0];   // Villa Emo: schon ein einzelner Lauf wird gültig (Saat 1: 97 % Ähnlichkeit); Siza: Typ Ab, Erdgeschoss
  const S = SEITE !== "packung" && VORBILDER.length
    ? Object.assign({}, Modell.STANDARD, ...Modell.REGLER.map(k => ({ [k]: FA[START][k] })), { fassung: START, plan: true, topo: false, vorbild: true })
    : Object.assign({ vorbild: false }, Modell.STANDARD);
  // Feld je Zustand (Vorbilder haben eigene Maße): vor dem Zeichnen setzen, B und H danach lesen
  let B = Modell.BREITE, H = Modell.HOEHE;
  const feld = z => { Modell.setzeFeld(z && z.feld); B = Modell.BREITE; H = Modell.HOEHE; };
  const mitVorbild = z => !!(z && z.programm && Modell.PROGRAMME[z.programm].vorbild);
  const G_F = { de: "Fassung", en: "Version" }, G_ES = { de: "Evolutionsstrategie", en: "Evolution strategy" },
        G_K = { de: "Kollisionserkennung", en: "Collision detection" }, G_T = { de: "Topologie", en: "Topology" }, G_D = { de: "Darstellung", en: "Display" };
  const en = () => document.documentElement.lang === "en";
  const zahl = v => Math.round(v).toLocaleString(en() ? "en" : "de");
  const proz = v => Math.round(v * 100) + " %";
  // Farben: Räume grau mit dunklen Wänden wie im Original (Color.Gray, Pen Black), Nachbarschaften orange (Color.Orange)
  const ORANGE = "#f08c00", GRUEN = F => F.dunkel ? "#40c057" : "#2b8a3e", BLAU = F => F.dunkel ? "#748ffc" : "#3b5bdb";
  const raumFarbe = F => F.dunkel ? "#6f6f74" : "#9b9b9f";
  const RECHTS = 170, UNTEN = 110, LUECKE = 14;
  const GESCHOSS = 36, UNTERSCHRIFT = 24;                              // Haus (neu): Abstand zwischen EG und OG, Zeile für die Geschossnamen
  const haus = z => !!(z && z.og);
  const breiteVon = z => haus(z) ? 2 * B + GESCHOSS : B, hoeheVon = z => haus(z) ? H + UNTERSCHRIFT : H;
  const quer = () => window.innerWidth > 900;
  const mitTopo = z => z.ablauf === "topologie";

  /** Verlauf: kleinste Überlappung Sg (grün) und in den Fassungen mit Topologie die Distanzen f2 (blau, gestrichelt), logarithmisch */
  function diagramm(ctx, z, F, x0, y0, w, h) {
    const fs = 10 * F.px, l = x0, r = x0 + w, o = y0 + fs * 1.8, u = y0 + h - fs * 1.6, hh = u - o;
    const V = z.verlauf, D = z.verlaufD, topo = mitTopo(z);
    const vmax = Math.max(1000, ...V.slice(0, 50)), lg = v => Math.log10(Math.max(1, v));
    const X = Math.max(100, (V.length - 1) * z.dichte), sx = i => l + w * i * z.dichte / X;
    const sy = v => u - hh * Math.min(1, lg(v) / lg(vmax));
    ctx.save();
    ctx.font = `${fs}px "Geist Mono", ui-monospace, monospace`;
    ctx.strokeStyle = F.linie; ctx.lineWidth = F.px;
    ctx.beginPath(); ctx.moveTo(l, o); ctx.lineTo(l, u); ctx.lineTo(r, u); ctx.stroke();
    const linie = (L, farbe, strich) => {
      ctx.strokeStyle = farbe; ctx.lineWidth = 1.5 * F.px; ctx.setLineDash(strich ? [4 * F.px, 3 * F.px] : []); ctx.beginPath();
      const s = Math.max(1, Math.floor(L.length / 400));
      for (let i = 0; i < L.length; i += s) { const x = sx(i), y = sy(L[i]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      if (L.length) ctx.lineTo(sx(L.length - 1), sy(L[L.length - 1]));
      ctx.stroke(); ctx.setLineDash([]);
    };
    linie(V, GRUEN(F), false);
    if (topo) linie(D, BLAU(F), true);
    ctx.fillStyle = F.gedaempft; ctx.textAlign = "left";
    ctx.fillText(zahl(vmax), l + 3 * F.px, o - 4 * F.px);
    ctx.fillText("0", l, u + fs * 1.2);
    ctx.textAlign = "right"; ctx.fillText(zahl(X), r, u + fs * 1.2);
    ctx.fillText(en() ? (topo ? "Sg · f2 (log)" : "overlap Sg (log)") : (topo ? "Sg · f2 (log)" : "Überlappung Sg (log)"), r, o - 4 * F.px);
    ctx.restore();
  }

  /* ---------- Grundrissansicht: Räume wachsen in die Restflächen (Modell.grundriss), Wände, Türen, Namen, m² ---------- */
  // Türbreite 0,9 m, folgt dem Maßstab des Feldes (Modell.TUER_PX)
  const planFarbe = F => F.dunkel ? "#2b2b30" : "#fbfaf7", hofFarbe = F => F.dunkel ? "#23362a" : "#e3efe2", restFarbe = F => F.dunkel ? "#4a4a50" : "#c9c7c0";
  const raumName = (z, id) => { const r = Modell.PROGRAMME[z.programm].raeume[id]; return r ? (en() ? r[1] : r[0]) : String(id); };
  const qm = a => (a / (Modell.PX_M * Modell.PX_M)).toLocaleString(en() ? "en" : "de", { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + " m²";
  function gefuellt(R) {                                               // Anteil des Feldes, der von Räumen bedeckt ist (Raster 5 px)
    let k = 0, n = 0;
    for (let y = 2.5; y < H; y += 5) for (let x = 2.5; x < B; x += 5) { n++; if (R.some(r => x > r.x1 && x < r.x2 && y > r.y1 && y < r.y2)) k++; }
    return k / n;
  }
  /** Plan einer Lösung: mit Mindestmaßen werden kleine Überlappungen geteilt (wie in der Prüfung) */
  const planVon = (z, b) => Modell.grundriss(b, 300, z.mindest ? Modell.TEILE_PX : 0);
  const pruefungVon = (z, b) => z.mindest ? Modell.planPruefung(b, z.paare, z.programm, 300) : null;
  // Haus: das Obergeschoss mit seinem eigenen Feld (Umriss) und seinen festen Räumen (Treppe, Hof aus dem EG) zeichnen und prüfen, wie
  // hausBewerten im Modell (29.11.2026; bei Häusern der Sammlung haben die Geschosse verschiedene Umrisse), danach wieder das EG
  function imFeld(feldO, festO, f, zurueck) { Modell.setzeFeld(feldO); Modell.setzeFest(festO); try { return f(); } finally { Modell.setzeFeld(zurueck && zurueck.feld); Modell.setzeFest(zurueck && zurueck.fest); } }
  const imOG = (z, bo, f) => imFeld(z.og.feld, (bo && bo.fest) || z.og.fest, f, z);
  /** Treppe (neu, 25.11.2026): Stufen und Lauflinie mit Punkt am Antritt und Pfeil am Austritt; gerade Treppe (I) längs, zweiläufige
      (U) mit Wendepodest an der Seite gegenüber dem Antritt. tp: {typ, antritt, austritt, halb}, Kanten x0, x1, y0, y1 */
  function zeichneTreppe(ctx, r, tp, F) {
    const k = Modell.PX_M, tritt = 0.27 * k, w = r.x2 - r.x1, h = r.y2 - r.y1;
    ctx.save(); ctx.strokeStyle = F.tinte; ctx.fillStyle = F.tinte; ctx.lineWidth = 1 * F.px;
    const punkt = (x, y) => { ctx.beginPath(); ctx.arc(x, y, 3 * F.px, 0, 2 * Math.PI); ctx.fill(); };
    const pfeil = (x, y, dx, dy) => { const l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l, e = 7 * F.px; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - ux * e - uy * e * 0.5, y - uy * e + ux * e * 0.5); ctx.lineTo(x - ux * e + uy * e * 0.5, y - uy * e - ux * e * 0.5); ctx.closePath(); ctx.fill(); };
    const stufen = (x1, y1, x2, y2, laengs) => {                       // Stufenlinien quer zur Laufrichtung
      ctx.beginPath();
      if (laengs === "y") { const n = Math.max(2, Math.round((y2 - y1) / tritt)); for (let i = 1; i < n; i++) { const y = y1 + (y2 - y1) * i / n; ctx.moveTo(x1, y); ctx.lineTo(x2, y); } }
      else { const n = Math.max(2, Math.round((x2 - x1) / tritt)); for (let i = 1; i < n; i++) { const x = x1 + (x2 - x1) * i / n; ctx.moveTo(x, y1); ctx.lineTo(x, y2); } }
      ctx.stroke();
    };
    const mitte = { x0: [r.x1, (r.y1 + r.y2) / 2], x1: [r.x2, (r.y1 + r.y2) / 2], y0: [(r.x1 + r.x2) / 2, r.y1], y1: [(r.x1 + r.x2) / 2, r.y2] };
    const rein = 0.15 * k;
    if (tp.typ === "U") {
      const quer = tp.antritt[0] === "y", tief = (quer ? w : h) / 2 * 0.85, an = tp.antritt;   // Wendepodest gegenüber dem Antritt
      const lauf = (halb) => quer ? (halb === "x0" ? [r.x1, r.x1 + w / 2] : [r.x1 + w / 2, r.x2]) : (halb === "y0" ? [r.y1, r.y1 + h / 2] : [r.y1 + h / 2, r.y2]);
      const andere = tp.halb === (quer ? "x0" : "y0") ? (quer ? "x1" : "y1") : (quer ? "x0" : "y0");
      const [a1, a2] = lauf(tp.halb), [b1, b2] = lauf(andere);
      if (quer) {
        const yw = an === "y1" ? r.y1 + tief : r.y2 - tief, ya = an === "y1" ? r.y2 : r.y1;
        stufen(a1, Math.min(yw, ya), a2, Math.max(yw, ya), "y"); stufen(b1, Math.min(yw, ya), b2, Math.max(yw, ya), "y");
        ctx.beginPath(); ctx.moveTo(r.x1 + w / 2, Math.min(yw, ya)); ctx.lineTo(r.x1 + w / 2, Math.max(yw, ya)); ctx.moveTo(r.x1, yw); ctx.lineTo(r.x2, yw); ctx.stroke();
        const s = an === "y1" ? -1 : 1, xa = (a1 + a2) / 2, xb = (b1 + b2) / 2, y0 = ya + s * rein, ym = (an === "y1" ? r.y1 : r.y2) - s * tief / 2;
        ctx.setLineDash([]); ctx.beginPath(); ctx.moveTo(xa, y0); ctx.lineTo(xa, ym); ctx.lineTo(xb, ym); ctx.lineTo(xb, y0); ctx.stroke(); punkt(xa, y0); pfeil(xb, y0, 0, -s);
      } else {
        const xw = an === "x1" ? r.x1 + tief : r.x2 - tief, xa0 = an === "x1" ? r.x2 : r.x1;
        stufen(Math.min(xw, xa0), a1, Math.max(xw, xa0), a2, "x"); stufen(Math.min(xw, xa0), b1, Math.max(xw, xa0), b2, "x");
        ctx.beginPath(); ctx.moveTo(Math.min(xw, xa0), r.y1 + h / 2); ctx.lineTo(Math.max(xw, xa0), r.y1 + h / 2); ctx.moveTo(xw, r.y1); ctx.lineTo(xw, r.y2); ctx.stroke();
        const s = an === "x1" ? -1 : 1, ya = (a1 + a2) / 2, yb = (b1 + b2) / 2, x0 = xa0 + s * rein, xm = (an === "x1" ? r.x1 : r.x2) - s * tief / 2;
        ctx.beginPath(); ctx.moveTo(x0, ya); ctx.lineTo(xm, ya); ctx.lineTo(xm, yb); ctx.lineTo(x0, yb); ctx.stroke(); punkt(x0, ya); pfeil(x0, yb, -s, 0);
      }
    } else {
      const laengs = h >= w ? "y" : "x"; stufen(r.x1, r.y1, r.x2, r.y2, laengs);
      const A = mitte[tp.antritt], E = mitte[tp.austritt], dx = Math.sign(E[0] - A[0]), dy = Math.sign(E[1] - A[1]);
      const a = [A[0] + dx * rein, A[1] + dy * rein], e = [E[0] - dx * rein, E[1] - dy * rein];
      ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(e[0], e[1]); ctx.stroke(); punkt(a[0], a[1]); pfeil(e[0], e[1], dx, dy);
    }
    ctx.restore();
  }
  /* Feld als Vieleck (neu, 28.11.2026, Tab Sammlung): Umriss, Fassadenkanten blau, Vorraum der Wohnungstür rot; ohne Umriss wie bisher */
  const ROT = F => F.dunkel ? "#ff6b6b" : "#e03131";
  const umrissPfad = ctx => { ctx.beginPath(); Modell.UMRISS.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); };
  const raumPfad = (ctx, r) => { ctx.beginPath(); if (r.poly) { r.poly.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); } else ctx.rect(r.x1, r.y1, r.x2 - r.x1, r.y2 - r.y1); };
  function rahmen(ctx, F, lw) {
    if (!Modell.UMRISS) { ctx.strokeStyle = F.tinte; ctx.lineWidth = lw; ctx.strokeRect(0, 0, B, H); return; }
    ctx.save(); ctx.lineJoin = "miter"; ctx.lineCap = "butt";
    umrissPfad(ctx); ctx.strokeStyle = F.tinte; ctx.lineWidth = lw * 0.7; ctx.stroke();
    ctx.strokeStyle = BLAU(F); ctx.lineWidth = lw * 1.1;
    for (const [x1, y1, x2, y2] of Modell.FASSADE) { ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
    const E = Modell.EINGANG;
    if (E) {                                                            // Vorraum: liegt außerhalb des Umrisses, oft ganz außerhalb des Felds → am Rand zeigen
      let x1 = Math.max(0, E.x - E.w / 2), x2 = Math.min(B, E.x + E.w / 2), y1 = Math.max(0, E.y - E.h / 2), y2 = Math.min(H, E.y + E.h / 2);
      const m = lw * 0.9;
      if (x2 - x1 < m) { if (x1 >= B - m) x1 = B - m; x2 = x1 + m; }
      if (y2 - y1 < m) { if (y1 >= H - m) y1 = H - m; y2 = y1 + m; }
      ctx.fillStyle = ROT(F); ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
    }
    ctx.restore();
  }
  const MOEBEL_N2 = !/[?&]regeln=(n|b3c)\b/.test(location.search);       // bessere Möblierung (19.12.2026), seit 21.12.2026 Voreinstellung; ?regeln=n oder b3c wie vorher
  /** Türen, die die Möblierung entlang der gemeinsamen Wand verschoben hat (Regeln n2, 19.12.2026; moebel.js tueren), an ihrer neuen Stelle */
  function tuerenGerueckt(T, lage) {
    if (!lage) return T;
    const k = Modell.PX_M;
    return T.map(t => { const l = lage.find(q => q.paar[0] === t.a && q.paar[1] === t.b);
      if (!l || t.treppe) return t;                                    // dazu Anschlag, Breite und Aufschlagrichtung, mit denen die Möblierung geprüft ist
      return Object.assign({}, t, l.gerueckt ? { x: l.p[0] * k, y: l.p[1] * k, senkrecht: l.senkrecht } : {}, l.angel && (l.gerueckt || l.senkrecht === t.senkrecht) ? { angel: l.angel, aussen: l.aussen, l: l.breit * k } : {}); });
  }
  const tuerLage = (z, p, b, ebene) => { if (!(MOEBEL_N2 && p.moebel && z.programm && window.KremlasMoebel && window.KremlasBewohnbar)) return p;
    const e = moebelFuer(z, b, ebene); return e && e.erg && e.erg.tueren ? Object.assign({}, p, { tuerLage: e.erg.tueren }) : p; };
  function zeichnePlan(ctx, z, p, F, b) {
    const R = planVon(z, b), T = tuerenGerueckt(Modell.tueren(R, z.paare, Modell.TUER_PX), p && p.tuerLage), wand = Math.max(3 * F.px, Modell.WAND || 0), W = pruefungVon(z, b);
    // Restflächen schraffiert: erst alles grau, dann die Räume darüber (mit Umriss nur innerhalb, außen Papier)
    if (Modell.UMRISS) { ctx.fillStyle = F.dunkel ? F.flaeche : F.papier; ctx.fillRect(0, 0, B, H); }
    ctx.save(); if (Modell.UMRISS) { umrissPfad(ctx); ctx.clip(); }
    ctx.fillStyle = restFarbe(F); ctx.fillRect(0, 0, B, H);
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, B, H); ctx.clip(); ctx.strokeStyle = F.dunkel ? "#5c5c63" : "#b3b0a8"; ctx.lineWidth = 1;
    ctx.beginPath(); for (let d = -H; d < B; d += 8) { ctx.moveTo(d, H); ctx.lineTo(d + H, 0); } ctx.stroke(); ctx.restore();
    ctx.restore();
    const raumVon = r => r.r == null ? r.id : r.r;                      // L-Räume: Schenkel gehört zum Raum r
    const istHof = id => { const q = z.programm && Modell.PROGRAMME[z.programm].raeume[id]; return !!q && (["Court", "Open to sky"].includes(q[1]) || !!(q[4] && q[4].aussen)); };   // Außenräume (opt.aussen) wie Höfe
    for (const r of R) { ctx.fillStyle = istHof(raumVon(r)) ? hofFarbe(F) : planFarbe(F); raumPfad(ctx, r); ctx.fill(); }
    ctx.fillStyle = F.akzent; ctx.globalAlpha = 0.6;                   // verbliebene Überlappungen
    for (let i = 0; i < R.length; i++) for (let k = i + 1; k < R.length; k++) {
      const x1 = Math.max(R[i].x1, R[k].x1), x2 = Math.min(R[i].x2, R[k].x2), y1 = Math.max(R[i].y1, R[k].y1), y2 = Math.min(R[i].y2, R[k].y2);
      if (x2 > x1 && y2 > y1) ctx.fillRect(x1, y1, x2 - x1, y2 - y1);
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = F.tinte; ctx.lineWidth = wand; ctx.lineCap = "square";
    for (const r of R) { raumPfad(ctx, r); ctx.stroke(); }
    // L-Räume: keine Wand zwischen Hauptteil und Schenkel
    ctx.strokeStyle = planFarbe(F); ctx.lineWidth = wand + 1.5 * F.px; ctx.lineCap = "butt";
    for (const S of R) {
      if (raumVon(S) === S.id) continue;
      const Hp = R.find(q => q.id === (S.zusatz ? S.an : raumVon(S))); if (!Hp) continue;   // Restfläche (zusatz): offen zum Teil, an dem sie hängt
      const y1 = Math.max(Hp.y1, S.y1) + wand, y2 = Math.min(Hp.y2, S.y2) - wand, x1 = Math.max(Hp.x1, S.x1) + wand, x2 = Math.min(Hp.x2, S.x2) - wand;
      ctx.beginPath();
      if (Math.abs(Hp.x2 - S.x1) <= 2 || Math.abs(S.x2 - Hp.x1) <= 2) { const x = Math.abs(Hp.x2 - S.x1) <= 2 ? (Hp.x2 + S.x1) / 2 : (S.x2 + Hp.x1) / 2; if (y2 > y1) { ctx.moveTo(x, y1); ctx.lineTo(x, y2); } }
      else if (Math.abs(Hp.y2 - S.y1) <= 2 || Math.abs(S.y2 - Hp.y1) <= 2) { const y = Math.abs(Hp.y2 - S.y1) <= 2 ? (Hp.y2 + S.y1) / 2 : (S.y2 + Hp.y1) / 2; if (x2 > x1) { ctx.moveTo(x1, y); ctx.lineTo(x2, y); } }
      ctx.stroke();
    }
    ctx.strokeStyle = F.tinte; ctx.lineWidth = wand; ctx.lineCap = "square";
    // Türen: Wand öffnen, Türblatt und Schwenkbereich in den erschlossenen Raum (beim Eingang in den Flur)
    const mitte = id => { const r = R.find(q => q.id === id); return r ? [(r.x1 + r.x2) / 2, (r.y1 + r.y2) / 2] : [B / 2, H / 2]; };
    ctx.lineCap = "butt";
    for (const t of T) {
      const h = t.l / 2, ziel = mitte(t.b === -1 ? t.a : t.b);
      ctx.strokeStyle = planFarbe(F); ctx.lineWidth = wand + 3 * F.px; ctx.beginPath();
      if (t.senkrecht) { ctx.moveTo(t.x, t.y - h); ctx.lineTo(t.x, t.y + h); } else { ctx.moveTo(t.x - h, t.y); ctx.lineTo(t.x + h, t.y); }
      ctx.stroke();
      if (t.treppe) continue;                                          // Treppe: offener Zugang über die ganze Breite, kein Türblatt
      ctx.strokeStyle = F.tinte; ctx.lineWidth = 1.2 * F.px; ctx.beginPath();
      if (t.angel && t.senkrecht) {                                    // Regeln n2: Anschlag aus der Möblierung
        const s = (ziel[0] >= t.x ? 1 : -1) * (t.aussen ? -1 : 1), y0 = t.y + t.angel * h, e = t.angel > 0 ? -Math.PI / 2 : Math.PI / 2;
        ctx.moveTo(t.x, y0); ctx.lineTo(t.x + s * t.l, y0); ctx.arc(t.x, y0, t.l, s > 0 ? 0 : Math.PI, e, (s > 0) === (t.angel > 0));
      } else if (t.angel) {
        const s = (ziel[1] >= t.y ? 1 : -1) * (t.aussen ? -1 : 1), x0 = t.x + t.angel * h, e = t.angel > 0 ? Math.PI : 0;
        ctx.moveTo(x0, t.y); ctx.lineTo(x0, t.y + s * t.l); ctx.arc(x0, t.y, t.l, s * Math.PI / 2, e, (s > 0) !== (t.angel > 0));
      } else if (t.senkrecht) {
        const s = ziel[0] >= t.x ? 1 : -1, y0 = t.y - h;               // Angel oben, Blatt in den Zielraum
        ctx.moveTo(t.x, y0); ctx.lineTo(t.x + s * t.l, y0);
        ctx.moveTo(t.x + s * t.l, y0); ctx.arc(t.x, y0, t.l, s > 0 ? 0 : Math.PI, Math.PI / 2, s < 0);
      } else {
        const s = ziel[1] >= t.y ? 1 : -1, x0 = t.x - h;
        ctx.moveTo(x0, t.y); ctx.lineTo(x0, t.y + s * t.l);
        ctx.moveTo(x0, t.y + s * t.l); ctx.arc(x0, t.y, t.l, s > 0 ? Math.PI / 2 : -Math.PI / 2, 0, s > 0);
      }
      ctx.stroke();
      if (t.b === -1) {                                               // Eingang: kleiner Pfeil von außen
        ctx.fillStyle = F.akzentText; ctx.beginPath();
        const e = 9 * F.px;
        if (t.senkrecht) { const s = t.x < B / 2 ? 1 : -1, x = t.x + s * 3; ctx.moveTo(x, t.y); ctx.lineTo(x + s * e, t.y - e * 0.6); ctx.lineTo(x + s * e, t.y + e * 0.6); }
        else { const s = t.y < H / 2 ? 1 : -1, y = t.y + s * 3; ctx.moveTo(t.x, y); ctx.lineTo(t.x - e * 0.6, y + s * e); ctx.lineTo(t.x + e * 0.6, y + s * e); }
        ctx.fill();
      }
    }
    // Treppen mit Stufen und Lauflinie (neu)
    if (z.programm) for (const r of R) { const tp = r.tr && Modell.treppeVon(z.programm, raumVon(r)); if (tp) zeichneTreppe(ctx, r, Object.assign({}, tp, b.spiegel ? spiegleTreppe(tp, b.spiegel) : {}), F); }
    // Beschriftung: Name und Fläche im Grundriss (ohne Raumprogramm: Raumnummer)
    ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = F.tinte;
    for (const r of R) {
      if (raumVon(r) !== r.id) continue;
      if (r.tr) {                                                      // Treppe: Name klein am Rand, die Stufen bleiben lesbar
        ctx.font = `${9 * F.px}px "Geist Mono", ui-monospace, monospace`; ctx.fillStyle = F.gedaempft;
        ctx.save(); ctx.translate((r.x1 + r.x2) / 2, (r.y1 + r.y2) / 2); if (r.y2 - r.y1 > r.x2 - r.x1) ctx.rotate(-Math.PI / 2);
        ctx.fillText(raumName(z, r.id), 0, 0); ctx.restore(); ctx.fillStyle = F.tinte; continue;
      }                                 // Schenkel: Beschriftung steht im Hauptteil
      const cx = (r.x1 + r.x2) / 2, cy = (r.y1 + r.y2) / 2, teile = R.filter(q => raumVon(q) === r.id);
      const A = W ? W.raeume.find(q => q.id === r.id).flaeche * Modell.PX_M * Modell.PX_M : teile.reduce((q, t) => q + (t.x2 - t.x1) * (t.y2 - t.y1), 0);
      const M2 = W && W.raeume.filter(q => q.raum === r.id), m = M2 && { zuSchmal: M2.some(q => q.zuSchmal), zuKlein: M2.some(q => q.zuKlein) }, mangel = m && (m.zuSchmal || m.zuKlein);
      ctx.font = `${12 * F.px}px "Geist", system-ui, sans-serif`; ctx.fillStyle = mangel ? F.akzentText : F.tinte;
      ctx.fillText(z.programm ? raumName(z, r.id) : (en() ? "Room " : "Raum ") + r.id, cx, cy - 7 * F.px);
      ctx.font = `${10 * F.px}px "Geist Mono", ui-monospace, monospace`; ctx.fillStyle = mangel ? F.akzentText : F.gedaempft;
      ctx.fillText(qm(A), cx, cy + 8 * F.px);
      if (mangel) ctx.fillText(m.zuSchmal ? (en() ? "too narrow" : "zu schmal") : (en() ? "too small" : "zu klein"), cx, cy + 21 * F.px);
      ctx.fillStyle = F.tinte;
    }
    ctx.textBaseline = "alphabetic";
  }

  /** Vorbild (neu): Räume des Vorbilds gestrichelt über dem Plan, in der Spiegelung mit der größten Ähnlichkeit */
  function zeichneVorbild(ctx, z, F, b) {
    const V = Modell.PROGRAMME[z.programm].vorbild, A = Modell.aehnlichkeit(b, z.programm), k = Modell.PX_M;
    const sx = A && A.gespiegelt.x && !Modell.UMRISS, sy = A && A.gespiegelt.y && !Modell.UMRISS;   // mit Umriss (Sammlung): Vorbild in seiner Lage
    ctx.save(); ctx.strokeStyle = F.akzentText; ctx.lineWidth = 2 * F.px; ctx.setLineDash([6 * F.px, 4 * F.px]);
    for (const raum of V) for (const t of raum) {
      let x1 = t[0] * k, y1 = t[1] * k, x2 = t[2] * k, y2 = t[3] * k;
      if (sx) [x1, x2] = [B - x2, B - x1];
      if (sy) [y1, y2] = [H - y2, H - y1];
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    }
    ctx.restore();
  }

  /** Vorbild als eigener Plan unter dem erzeugten Grundriss (neu, Wunsch Reinhard 24.11.2026): gleicher Maßstab, so ausgerichtet
      (gespiegelt), wie es dem erzeugten Plan am besten entspricht; Wände, Türen, Namen und Flächen wie oben */
  const spiegleKante = (k, sp) => (sp.x && k[0] === "x") || (sp.y && k[0] === "y") ? k[0] + (k[1] === "0" ? "1" : "0") : k;
  const spiegleTreppe = (tp, sp) => ({ antritt: spiegleKante(tp.antritt, sp), austritt: spiegleKante(tp.austritt, sp), halb: tp.halb && spiegleKante(tp.halb, sp) });
  /** Vorbild eines Programms als Individuum (gespiegelt wie angegeben), Treppen mit Zugangskante */
  function vorbildInd(programm, sx, sy) {
    const P = Modell.PROGRAMME[programm], k = Modell.PX_M, n = P.raeume.length; let weiter = n;
    const I = { g: [], fo: 0, fd: 0, spiegel: { x: sx, y: sy } };
    P.vorbild.forEach((teile, raum) => teile.forEach((t, j) => {
      let x1 = t[0] * k, y1 = t[1] * k, x2 = t[2] * k, y2 = t[3] * k;
      if (sx) [x1, x2] = [B - x2, B - x1];
      if (sy) [y1, y2] = [H - y2, H - y1];
      const g = Modell.gen(j ? weiter++ : raum, (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1, null, 0.4, 0, raum);
      const tp = Modell.treppeVon(programm, raum); if (tp) { g.tr = true; g.zg = spiegleKante(tp.kante, { x: sx, y: sy }); }
      I.g.push(g);
    }));
    return I;
  }
  function zeichneVorbildPlan(z, p, F, b) {
    const fig = document.getElementById("k-vorbild"); if (!fig) return;
    // Dichte Packung (Fassung „Haus: 2 Geschosse mit Treppe“, 16.12.2026, Wunsch Reinhard): kein Bild des Vorbilds darunter, nur gestrichelt im Plan
    const zeigen = !!(p.plan && mitVorbild(z)) && SEITE !== "packung";
    if (fig.hidden !== !zeigen) fig.hidden = !zeigen;
    if (!zeigen) return;
    const P = Modell.PROGRAMME[z.programm], A = Modell.aehnlichkeit(b, z.programm), sx = A.gespiegelt.x && !Modell.UMRISS, sy = A.gespiegelt.y && !Modell.UMRISS;
    const I = vorbildInd(z.programm, sx, sy);                            // Haus: beide Geschosse in derselben Spiegelung (die des EG)
    const lw = document.getElementById("leinwand"), cssK = parseFloat(lw.style.width) / lw._b;   // CSS-Pixel je Modellpixel wie oben
    const c = document.getElementById("vorbild-leinwand"), dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.round(breiteVon(z) * cssK), h = Math.round(hoeheVon(z) * cssK);
    if (c.style.width !== w + "px") { c.style.width = w + "px"; c.style.height = h + "px"; c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); }
    const ctx = c.getContext("2d"); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, c.width, c.height);
    ctx.setTransform(cssK * dpr, 0, 0, cssK * dpr, 0, 0);
    const Fv = Object.assign({}, F, { px: 1 / cssK });
    zeichnePlan(ctx, Object.assign({}, z, { mindest: false }), p, Fv, I);
    rahmen(ctx, F, 6);
    let am = A.mittel;
    if (haus(z)) {
      const O = z.og, bo = b.og || Modell.beste(O), Ao = imOG(z, bo, () => Modell.aehnlichkeit(bo, O.programm));
      imOG(z, bo, () => { const Io = vorbildInd(O.programm, sx, sy); ctx.save(); ctx.translate(B + GESCHOSS, 0); zeichnePlan(ctx, Object.assign({}, O, { mindest: false }), p, Fv, Io); rahmen(ctx, F, 6); ctx.restore(); });
      geschossNamen(ctx, Fv); am = (A.mittel + Ao.mittel) / 2;
    }
    const titel = document.getElementById("k-vorbild-titel"), sp = !!(sx || sy), ti = haus(z) ? hausTitel(P, true) : (en() ? P.titel_en || P.titel : P.titel);
    const t = en() ? `Model: ${ti}` + (sp ? " (mirrored to match the plan above)" : "") + ` · similarity ${proz(am)}`
                   : `Vorbild: ${ti}` + (sp ? " (gespiegelt wie der Plan oben)" : "") + ` · Ähnlichkeit ${proz(am)}`;
    if (titel.textContent !== t) titel.textContent = t;
  }

  /** Haus: Titel ohne Geschoss, Namen der Geschosse unter den Plänen */
  const hausTitel = (P, mitEn) => ((mitEn && en() ? P.titel_en || P.titel : P.titel) || "").replace(/ · .*$/, "");
  function geschossNamen(ctx, F) {
    ctx.save(); ctx.fillStyle = F.gedaempft; ctx.font = `${11 * F.px}px "Geist Mono", ui-monospace, monospace`; ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
    ctx.fillText(en() ? "GROUND FLOOR" : "ERDGESCHOSS", 0, H + 17 * F.px); ctx.fillText(en() ? "UPPER FLOOR" : "OBERGESCHOSS", B + GESCHOSS, H + 17 * F.px);
    ctx.restore();
  }
  /** Nachbarschaften (DrawConnections): Linien zwischen den Mittelpunkten, erfüllte durchgezogen, offene gestrichelt;
      der Eingang (Nachbar −1) als Linie zur nächsten Feldkante. Im Grundriss gelten die Rechtecke der Packung. */
  function zeichneNachbarn(ctx, z, p, F, G) {
    ctx.strokeStyle = ORANGE; ctx.fillStyle = ORANGE; ctx.lineWidth = 1.5 * F.px;
    for (const [a, c] of z.paare) {
      const A = G.find(q => q.id === a); if (!A) continue;
      const C = c === -1 ? Modell.aussen(A) : G.find(q => q.id === c); if (!C) continue;
      const ziel = c !== -1 ? [C.x, C.y] : C.x < 0 ? [0, A.y] : C.x > B ? [B, A.y] : C.y < 0 ? [A.x, 0] : [A.x, H];
      ctx.setLineDash(Modell.paarDistanz(A, C, p.rlap) < 1 ? [] : [4 * F.px, 3 * F.px]);
      ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(ziel[0], ziel[1]); ctx.stroke();
    }
    ctx.setLineDash([]);
    for (const g of G) { ctx.beginPath(); ctx.arc(g.x, g.y, 2.5 * F.px, 0, 2 * Math.PI); ctx.fill(); }
  }
  /** Die Wahl der Nachbarschaften (Stern/Wohnung), die Mindestmaße und die Lösungssuche wirken nur mit Raumprogramm: sonst ausblenden */
  function auswahlGrundriss(z, p) {
    const d = z.programm ? "" : "none";                                 // style statt hidden: .zeile setzt display selbst
    const sichtbar = { "p-grundrissTopo": !!z.programm && !mitVorbild(z), "p-mindest": !!z.programm, "p-naehe": mitVorbild(z), "p-vorbild": mitVorbild(z), "p-starr": mitVorbild(z), "p-cluster": !!z.programm, "p-wand": !!z.programm, "p-taschen": !!(z.og || (z.fest && z.fest.length)),
                       "p-raeume": !z.programm };
    for (const [id, an] of Object.entries(sichtbar)) {
      const e = document.getElementById(id), zeile = e && e.closest(".zeile"), dd = an ? "" : "none";
      if (zeile && zeile.style.display !== dd) zeile.style.display = dd;
    }
    const L = document.getElementById("loesungen");
    if (L && L.hidden !== !z.programm) L.hidden = !z.programm;
    lWahl(z, p);
    strichSchalter(z, p);
  }
  /** Vorbild-Striche ein/aus direkt unter den Grundrissen (neu, 25.11.2026): koppelt an den Schalter „Vorbild zeigen“ in der Parameterliste */
  function strichSchalter(z, p) {
    let k = document.getElementById("k-strich");
    if (!k) {
      const u = document.querySelector(".buehne .unterzeile"); if (!u) return;
      k = document.createElement("label"); k.id = "k-strich"; k.className = "k-strich mono";
      k.innerHTML = '<input type="checkbox"> <span lang="de">Vorbild gestrichelt im Grundriss zeigen</span><span lang="en">Show the model dashed in the plan</span>';
      u.after(k);
      k.querySelector("input").addEventListener("change", e => { const s = document.getElementById("p-vorbild"); if (s && s.checked !== e.target.checked) { s.checked = e.target.checked; s.dispatchEvent(new Event("change")); } });
    }
    const zeigen = !!(p.plan && mitVorbild(z)), i = k.querySelector("input");
    if (k.hidden !== !zeigen) k.hidden = !zeigen;
    if (i.checked !== !!p.vorbild) i.checked = !!p.vorbild;
  }
  /** L-förmige Räume wählbar je Raum (neu): Kästchen unter „Mindestmaße“; der Wert steckt im verborgenen Regler lform (Bitmaske, in der Adresse) */
  let lSchluessel = "";
  function lWahl(z, p) {
    const lz = document.getElementById("p-lform"), zl = lz && lz.closest(".zeile");
    if (zl && zl.style.display !== "none") zl.style.display = "none";
    const mz = document.getElementById("p-mindest"), mzeile = mz && mz.closest(".zeile"); if (!mzeile) return;
    let box = document.getElementById("l-wahl");
    if (!box) { box = document.createElement("div"); box.id = "l-wahl"; box.className = "l-wahl"; mzeile.after(box); }
    const zeigen = !!z.programm && !mitVorbild(z), d = zeigen ? "" : "none";   // in allen Grundriss-Fassungen sichtbar (nicht bei Vorbildern); ohne Mindestmaße ausgegraut
    if (box.style.display !== d) box.style.display = d;
    if (!zeigen) return;
    const maske = (p && p.lform) || 0, k = [z.programm, maske, en(), !!z.mindest].join("|");
    if (k === lSchluessel) return;
    lSchluessel = k;
    const R = Modell.PROGRAMME[z.programm].raeume;
    box.innerHTML = `<div class="l-titel">${en() ? "L-shaped rooms" : "L-förmige Räume"}</div><div class="l-hinweis">${z.mindest
        ? (en() ? "Tick the rooms that may become L-shaped (made of two rectangles). Greyed out: too small for two legs of minimum width." : "Räume ankreuzen, die L-förmig werden dürfen (aus zwei Rechtecken). Grau: zu klein für zwei Schenkel mit Mindestbreite.")
        : (en() ? "Only with minimum dimensions (switch above)." : "Nur mit Mindestmaßen (Schalter darüber).")}</div>` + R.map((q, i) => {
      const ok = z.mindest && Modell.lMoeglich(z.programm, i), an = ok && Math.floor(maske / 2 ** i) % 2 === 1;
      return `<label class="${ok ? "" : "aus"}" title="${ok ? "" : (en() ? "too small for two legs of minimum width" : "zu klein für zwei Schenkel mit Mindestbreite")}"><input type="checkbox" data-raum="${i}"${an ? " checked" : ""}${ok ? "" : " disabled"}> ${en() ? q[1] : q[0]}</label>`;
    }).join("");
    box.querySelectorAll("input").forEach(e => e.addEventListener("change", () => {
      let m = 0; box.querySelectorAll("input:checked").forEach(c => { m += 2 ** +c.dataset.raum; });
      SIM.setze("lform", m);
    }));
  }

  /* ---------- Möblierung auf Wunsch (neu, 15.12.2026, Wunsch Reinhard): Schalter „Möblierung“ unter Darstellung. Der Furnisher
     (SpatialTimber, moebel.js, derselbe wie beim Schalter „Bewohnbar“ im Tab Sammlung) möbliert den angezeigten Grundriss in einem
     Web Worker, sobald der Plan eine knappe halbe Sekunde ruht; bei Häusern beide Geschosse. moebel.js und bewohnbar.js lädt die Seite
     erst beim ersten Einschalten. Die Raumnamen der Programme werden auf die Raumarten des Furnishers abgebildet (kanonName, nur für
     die Anfrage; die Prüfung in bewohnbar.js bleibt unverändert). Ohne Umriss gilt der Feldrand als Fassade, Höfe und andere
     Außenräume geben Licht; die Wohnungstür sitzt an der Eingangstür des Plans. ---------- */
  let arbeiter = null, arbeitNr = 0; const arbeitWartet = new Map();   // Web Worker des Furnishers (auch für „Bewohnbar“)
  let moebelLaden = null, moebelAktiv = null; const moebelErg = new Map(), moebelKand = {}, moebelStand = {};
  function moebelSkripte() {
    if (window.KremlasMoebel && window.KremlasBewohnbar) return Promise.resolve();
    if (moebelLaden) return moebelLaden;
    const T = document.getElementById("moebel-quellen");                 // in index.html, damit bauen.py die Kennung ?v= anhängt
    const Q = T ? [...T.content.querySelectorAll("script")].map(s => new URL(s.getAttribute("src"), document.baseURI).href)
                : ["moebel.js", "bewohnbar.js"].map(f => new URL(f, BASIS).href);
    const lade = src => new Promise((ok, fehl) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = () => fehl(new Error(src)); document.head.appendChild(s); });
    moebelLaden = (window.KremlasMoebel ? Promise.resolve() : lade(Q[0])).then(() => window.KremlasBewohnbar || lade(Q[1]));
    moebelLaden.catch(() => { moebelLaden = null; });
    return moebelLaden;
  }
  // Raumarten des Furnishers (bewohnbar.js TYP): erst der deutsche, dann der englische Name; Reihenfolge zählt (Bad vor Zimmer: „Bathroom“)
  const KANON = [[/wohn\w*\s*[/+&]\s*ess|living\W*dining/i, "Wohnen/Essen"], [/wohnk(ü|ue)che|kitchen\W*dining|eat-in/i, "Wohnküche"],
    [/wohn|living|lounge|salon|sala/i, "Wohnen"], [/k(ü|ue)che|kitchen|cucina|cozinha/i, "Küche"], [/^ess|\Wess|dining|pranzo/i, "Essen"],
    [/bad|dusch|wc|bath|shower|toilet|bagno/i, "Bad"], [/abstell|lager|vorrat|stor|pantry|ripostiglio/i, "Abstellraum"],
    [/flur|diele|gang|hall|corridor|lobby|vestib|entr/i, "Flur"], [/eltern|schlaf|master|bed|camera|quarto/i, "Schlafzimmer"],
    [/zimmer|kind|room|study|office|arbeit|studio/i, "Zimmer"]];
  const AUSSEN_NAME = /hof|court|terrasse|terrace|balkon|balcony|loggia|garten|garden|open to sky|cortile/i;
  const kanonName = x => { for (const n of [x[0], x[1]]) for (const [re, k] of KANON) if (n && re.test(n)) return k; return null; };
  /** Programm und Fassadenkanten für die Anfrage an den Furnisher (im aktuellen Feld: EG, oder OG innerhalb von imOG) */
  function moebelProgramm(z, R) {
    const P = Modell.PROGRAMME[z.programm], k = Modell.PX_M, f = P.feld || {};
    const raeume = P.raeume.map(x => { const o = Object.assign({}, x[4] || {}); if (!o.aussen && AUSSEN_NAME.test(x[0] + " " + (x[1] || ""))) o.aussen = true;
      return [o.aussen ? x[0] : kanonName(x) || x[0], x[1], x[2], x[3], o]; });
    let umriss = f.umriss, kanten = f.kanten, eingang = f.eingang;
    if (!umriss) { const b = Modell.BREITE / k, h = Modell.HOEHE / k; umriss = [[0, 0], [b, 0], [b, h], [0, h]]; kanten = umriss.map(() => "fassade"); }
    if (!eingang) { const t = Modell.tueren(R, z.paare, Modell.TUER_PX).find(q => q.b === -1 || q.a === -1); if (t) eingang = [t.x / k, t.y / k, t.x / k, t.y / k]; }
    return { prog: Object.assign({}, P, { raeume, paare: z.paare, feld: Object.assign({}, f, { umriss, eingang }) }), kanten: kanten || [] };
  }
  /** Möblierung des Plans b (Ebene "eg"/"og"): fertiges Ergebnis oder null; startet die Rechnung, wenn der Plan ruht */
  function moebelFuer(z, b, ebene) {
    const k = Modell.PX_M, m3 = v => Math.round(v / k * 1000) / 1000, R = planVon(z, b);
    const plan = R.map(q => Object.assign({ r: q.r == null ? q.id : q.r, x1: m3(q.x1), y1: m3(q.y1), x2: m3(q.x2), y2: m3(q.y2) }, q.poly ? { poly: q.poly.map(([x, y]) => [m3(x), m3(y)]) } : {}));
    const schl = [z.programm, ebene, JSON.stringify(z.paare), JSON.stringify(plan)].join("|"), e = moebelErg.get(schl);
    if (e && e !== "rechnet") { moebelStand[ebene] = e; return e; }
    moebelStand[ebene] = "rechnet";
    if (e === "rechnet") return null;
    const jetzt = performance.now(), K = moebelKand[ebene];
    if (!K || K.schl !== schl) { moebelKand[ebene] = { schl, seit: jetzt }; setTimeout(() => window.SIM && SIM.zeichne(), 450); return null; }
    if (jetzt - K.seit < 400 || moebelAktiv) return null;               // erst rechnen, wenn der Plan ruht; immer nur eine Rechnung
    let a;
    try { const { prog, kanten } = moebelProgramm(z, R), BWm = window.KremlasBewohnbar; a = BWm.anfrage("kremlas", prog, kanten, null, BWm.raeumeVon(plan), MOEBEL_N2).anfrage; }
    catch (x) { console.warn("Möblierung:", x); const f = { fehler: String(x) }; moebelErg.set(schl, f); moebelStand[ebene] = f; return null; }
    if (!a.rooms.length) { const f = { erg: null, anfrage: a }; moebelErg.set(schl, f); moebelStand[ebene] = f; return f; }
    moebelAktiv = schl; moebelErg.set(schl, "rechnet");
    moebliereSpaeter(a).then(erg => {
      moebelErg.set(schl, { erg, anfrage: a }); moebelAktiv = null;
      while (moebelErg.size > 40) moebelErg.delete(moebelErg.keys().next().value);
      if (window.SIM) SIM.zeichne();
    });
    return null;
  }
  function moebelEbene(ctx, z, F, b, ebene) {
    if (!z.programm) return;
    if (!(window.KremlasMoebel && window.KremlasBewohnbar)) {
      moebelStand[ebene] = "laedt";
      if (!moebelLaden) moebelSkripte().then(() => window.SIM && SIM.zeichne(), x => { console.warn("Furnisher nicht geladen:", x); moebelStand[ebene] = { fehler: String(x) }; });
      return;
    }
    const e = moebelFuer(z, b, ebene); if (e && e.erg) moebelZeichnen(ctx, e.erg, F, 1.2 * F.px);
  }
  /** Kennzahl: möblierte Räume / angefragte Räume, oder was gerade geschieht */
  function moebelText(ebene) {
    const e = moebelStand[ebene];
    if (!e) return null;
    if (e === "laedt") return { de: "lädt den Furnisher …", en: "loading the Furnisher …" };
    if (e === "rechnet") return { de: "rechnet …", en: "computing …" };
    if (e.fehler) return { de: "Fehler", en: "error" };
    const m = e.anfrage ? e.anfrage.rooms.length : 0, n = e.erg && e.erg.rooms ? e.erg.rooms.filter(x => x.furnished && !x.error).length : 0;
    return m ? { de: `${n} / ${m} Räume`, en: `${n} / ${m} rooms` } : { de: "keine möblierbaren Räume", en: "no furnishable rooms" };
  }
  /** Möbel des Furnishers (Linien in m im Rahmen des Programms, wie der Plan) */
  function moebelZeichnen(ctx, e, F, lw) {
    if (!e || !e.rooms) return;
    const k = Modell.PX_M; ctx.save(); ctx.strokeStyle = F.tinte; ctx.globalAlpha = 0.55; ctx.lineWidth = lw;
    for (const r of e.rooms) for (const s of r.steps || []) for (const g of s.geometry || []) {
      if (!g.points || g.points.length < 2) continue;
      ctx.beginPath(); g.points.forEach(([x, y], i) => (i ? ctx.lineTo(x * k, y * k) : ctx.moveTo(x * k, y * k))); if (g.closed) ctx.closePath(); ctx.stroke();
    }
    ctx.restore();
  }

  const fassungen = Object.keys(FA);
  const folgen = {};
  fassungen.forEach(f => { folgen[f] = { topo: FA[f].ablauf === "topologie" && !FA[f].programm, plan: !!FA[f].programm }; Modell.REGLER.forEach(k => { folgen[f][k] = FA[f][k]; }); });   // show topology: im Original aus

  Sim.starte({
    modell: Modell,
    saat: 1,
    tempo: { min: 1, max: 30, wert: 1 },
    parameter: [
      { id: "fassung", gruppe: G_F, name: SEITE === "palladio" ? { de: "Villa (Vorbild)", en: "Villa (model)" } : SEITE === "sammlung" ? { de: "Grundriss (Vorbild aus der Sammlung)", en: "Floor plan (model from the collection)" } : SEITE === "siza" ? { de: "Haus (Vorbild, Erd- und Obergeschoss)", en: "House (model, ground and upper floor)" } : { de: "Fassung", en: "Version" }, art: "auswahl", wert: S.fassung, neustart: true, folgen,
        optionen: SEITE !== "packung" ? VORBILDER.map(f => { const P = Modell.PROGRAMME[FA[f].programm], h = !!FA[f].og; return { wert: f, name: { de: h ? P.titel.replace(/ · .*$/, "") : P.titel, en: h ? (P.titel_en || P.titel).replace(/ · .*$/, "") : P.titel_en || P.titel } }; }) : [{ wert: "einpassung", name: { de: "Einpassung (ohne Topologie)", en: "Fitting (no topology)" } },
                   { wert: "kollision", name: { de: "Kollision allein", en: "Collision only" } },
                   { wert: "topologie", name: { de: "Topologie: Stern", en: "Topology: star" } },
                   { wert: "gang", name: { de: "Topologie: Gang", en: "Topology: corridor" } },
                   { wert: "grundriss6", name: { de: "Grundriss: 6 Räume", en: "Floor plan: 6 rooms" } },
                   { wert: "grundriss8", name: { de: "Grundriss: 8 Räume", en: "Floor plan: 8 rooms" } },
                   { wert: "grundriss10", name: { de: "Grundriss: 10 Räume", en: "Floor plan: 10 rooms" } },
                   ...(FA.haus2 ? [{ wert: "haus2", name: { de: "Haus: 2 Geschosse mit Treppe", en: "House: 2 storeys with stair" } }] : [])] },
      { id: "belegung", gruppe: G_F, name: { de: "Belegung des Umgebungsrechtecks", en: "Coverage of the bounding rectangle" }, min: 0.3, max: 1, schritt: 0.01, wert: S.belegung, format: proz, neustart: true },
      { id: "minSeite", gruppe: G_F, name: { de: "Kürzeste Seite (· √Fläche)", en: "Shortest side (· √area)" }, min: 0.3, max: 1, schritt: 0.05, wert: S.minSeite, format: v => v.toLocaleString(en() ? "en" : "de", { minimumFractionDigits: 2 }), neustart: true },
      { id: "grundrissTopo", gruppe: G_F, name: { de: "Nachbarschaften im Grundriss", en: "Adjacencies in the floor plan" }, art: "auswahl", wert: S.grundrissTopo, neustart: true,
        optionen: [{ wert: "stern", name: { de: "Stern: alle am Flur (Buch)", en: "Star: all at the hall (book)" } },
                   { wert: "wohnung", name: { de: "Wohnung mit Eingang (angenommen)", en: "Flat with entrance (assumed)" } }] },
      { id: "lform", gruppe: G_F, name: { de: "L-förmige Räume (Bitmaske)", en: "L-shaped rooms (bit mask)" }, min: 0, max: 1023, wert: S.lform, neustart: true },
      { id: "naehe", gruppe: G_F, name: { de: "Nähe zum Vorbild (0 = freie Varianten, 1 = rekonstruieren; neu)", en: "Closeness to the model (0 = free variants, 1 = reconstruct; new)" }, min: 0, max: 1, schritt: 0.1, wert: S.naehe || 0, format: proz },
      { id: "starr", gruppe: G_F, name: { de: "Starre Raumform (zusammengesetzte Räume wie im Vorbild; neu)", en: "Rigid room shape (composite rooms as in the model; new)" }, art: "schalter", wert: !!S.starr, neustart: true },
      { id: "wand", gruppe: G_F, name: { de: "Wände am fertigen Plan verschieben (Nachbesserung; neu)", en: "Shift walls of the finished plan (local search; new)" }, art: "schalter", wert: !!S.wand },
      { id: "taschen", gruppe: G_F, name: { de: "Restflächen neben Treppe und Luftraum zuschlagen (neu)", en: "Assign leftover strips next to stair and void (new)" }, art: "schalter", wert: !!S.taschen },
      ...(SEITE === "sammlung" ? [                                     // Tab Sammlung (neu, 28.11.2026): wie im Stapellauf der ganzen Sammlung
        { id: "knapp", gruppe: G_F, name: { de: "Flächenausgleich bei knappen Fehlern (neu)", en: "Area balance for near misses (new)" }, art: "schalter", wert: true },
        { id: "funktion", gruppe: G_F, name: { de: "Räume mit Fassadenbedarf an die Fassade (Kriterium; neu)", en: "Rooms needing a façade on the façade (criterion; new)" }, art: "schalter", wert: false },
        { id: "dreh90", gruppe: G_F, name: { de: "Ähnlichkeit auch um 90° gedreht (neu)", en: "Similarity also rotated by 90° (new)" }, art: "schalter", wert: true }] : []),
      { id: "mindest", gruppe: G_F, name: { de: "Mindestmaße (Breite, Fläche; neu)", en: "Minimum dimensions (width, area; new)" }, art: "schalter", wert: S.mindest, neustart: true },
      { id: "raeume", gruppe: G_ES, name: { de: "Räume (Rooms, nicht im Grundriss)", en: "Rooms (not in floor plan)" }, min: 2, max: 40, wert: S.raeume, neustart: true },
      { id: "mu", gruppe: G_ES, name: { de: "Eltern μ (Population)", en: "Parents μ (population)" }, min: 1, max: 30, wert: S.mu, neustart: true },
      { id: "druck", gruppe: G_ES, name: { de: "Druck (Pressure) λ ≈ μ · Druck", en: "Pressure λ ≈ μ · pressure" }, min: 1, max: 20, wert: S.druck },
      { id: "plus", gruppe: G_ES, name: { de: "(μ+λ)-ES (aus: (μ,λ))", en: "(μ+λ)-ES (off: (μ,λ))" }, art: "schalter", wert: S.plus },
      { id: "elite", gruppe: G_ES, name: { de: "Elite", en: "Elite" }, art: "schalter", wert: S.elite },
      { id: "kreuzung", gruppe: G_ES, name: { de: "Rekombination (Crossover)", en: "Recombination (crossover)" }, art: "schalter", wert: S.kreuzung },
      { id: "cluster", gruppe: G_ES, name: { de: "Raumgruppe spiegeln: Rate (nach EPSAP; neu)", en: "Mirror room cluster: rate (after EPSAP; new)" }, min: 0, max: 0.1, schritt: 0.01, wert: S.cluster || 0, format: proz },
      { id: "kreuzRate", gruppe: G_ES, name: { de: "Rekombinationsrate", en: "Crossover rate" }, min: 0, max: 1, schritt: 0.01, wert: S.kreuzRate, format: proz },
      { id: "repForce", gruppe: G_K, name: { de: "Abstoßen: Kraft β", en: "Repel force β" }, min: 0, max: 1, schritt: 0.01, wert: S.repForce, format: proz },
      { id: "repRate", gruppe: G_K, name: { de: "Abstoßen: Rate ρL", en: "Repel rate ρL" }, min: 0, max: 1, schritt: 0.01, wert: S.repRate, format: proz },
      { id: "propForce", gruppe: G_K, name: { de: "Proportion: Kraft α", en: "Proportion force α" }, min: 0, max: 1, schritt: 0.01, wert: S.propForce, format: proz },
      { id: "propRate", gruppe: G_K, name: { de: "Proportion: Rate ρG", en: "Proportion rate ρG" }, min: 0, max: 1, schritt: 0.01, wert: S.propRate, format: proz },
      { id: "daempfung", gruppe: G_T, name: { de: "Federdämpfung (spring Damp)", en: "Spring damping" }, min: -1, max: 1, schritt: 0.01, wert: S.daempfung, format: proz },
      { id: "rlap", gruppe: G_T, name: { de: "Durchgangsbreite (Rooms Overlap)", en: "Passage width (rooms overlap)" }, min: 0, max: 100, wert: S.rlap },
      { id: "federRunden", gruppe: G_T, name: { de: "Federrunden je Kind (Original 2)", en: "Spring rounds per child (original 2)" }, min: 1, max: 20, wert: S.federRunden },
      { id: "topo", gruppe: G_D, name: { de: "Topologie zeigen", en: "Show topology" }, art: "schalter", wert: S.topo },
      { id: "plan", gruppe: G_D, name: { de: "Grundriss ableiten (Wände, Türen)", en: "Derive floor plan (walls, doors)" }, art: "schalter", wert: S.plan },
      { id: "moebel", gruppe: G_D, name: { de: "Möblierung (Furnisher, wird für den angezeigten Grundriss berechnet; neu)", en: "Furniture (Furnisher, computed for the floor plan shown; new)" }, art: "schalter", wert: false },
      { id: "vorbild", gruppe: G_D, name: { de: "Vorbild zeigen (gestrichelt)", en: "Show model (dashed)" }, art: "schalter", wert: S.vorbild },
      { id: "nummern", gruppe: G_D, name: { de: "Raumnummern", en: "Room numbers" }, art: "schalter", wert: S.nummern },
      { id: "verlauf", gruppe: G_D, name: { de: "Verlauf zeigen", en: "Show chart" }, art: "schalter", wert: S.verlauf, groesseNeu: true }
    ],
    groesse: (z, p) => (feld(z), !p.verlauf) ? { b: breiteVon(z), h: hoeheVon(z) } : quer() ? { b: breiteVon(z) + LUECKE + RECHTS, h: hoeheVon(z) } : { b: breiteVon(z), h: hoeheVon(z) + UNTEN },
    klick(z, p, x, y, taste, phase) { if (taste === "links" && (x <= B || phase !== "unten")) Modell.ziehe(z, Math.min(x, B), y, phase); },   // Haus: gezogen wird im EG
    zeichne(ctx, z, p, F) {
      feld(z); Modell.setzeTaschen(!!p.taschen);                     // Restflächen auch beim Zeichnen nach dem Schalter (auch angehalten)
      const b = Modell.beste(z), G = b.g;
      ctx.fillStyle = F.dunkel ? F.flaeche : F.papier; ctx.fillRect(0, 0, B, H);
      auswahlGrundriss(z, p);
      zeichneVorbildPlan(z, p, F, b);
      if (p.plan) {
        zeichnePlan(ctx, z, tuerLage(z, p, b, "eg"), F, b); if (p.moebel) moebelEbene(ctx, z, F, b, "eg"); if (p.vorbild && mitVorbild(z)) zeichneVorbild(ctx, z, F, b); if (p.topo) zeichneNachbarn(ctx, z, p, F, G); rahmen(ctx, F, 6);
        if (haus(z)) {                                                   // Haus (neu): Obergeschoss rechts daneben, Treppe und Hof aus dem EG
          const O = z.og, bo = b.og || Modell.beste(O);
          ctx.fillStyle = F.dunkel ? F.flaeche : F.papier; ctx.fillRect(B, 0, GESCHOSS + B, hoeheVon(z)); ctx.fillRect(0, H, B, UNTERSCHRIFT);
          ctx.save(); ctx.translate(B + GESCHOSS, 0);
          imOG(z, bo, () => { zeichnePlan(ctx, O, tuerLage(O, p, bo, "og"), F, bo); if (p.moebel) moebelEbene(ctx, O, F, bo, "og"); if (p.vorbild) zeichneVorbild(ctx, O, F, bo); if (p.topo) zeichneNachbarn(ctx, O, p, F, bo.g); rahmen(ctx, F, 6); });
          ctx.restore();
          geschossNamen(ctx, F);
        }
        const bw = breiteVon(z);
        if (p.verlauf) { if (quer()) diagramm(ctx, z, F, bw + LUECKE, 0, RECHTS, H); else diagramm(ctx, z, F, 0, hoeheVon(z) + 8, bw, UNTEN - 8); }
        return;
      }
      // Räume der besten Lösung (PhenotypeGdi): grau, Wände in Papierfarbe (dunkel) bzw. schwarz (hell)
      ctx.lineWidth = 2; ctx.strokeStyle = F.dunkel ? F.papier : F.tinte;
      for (const g of G) {
        ctx.fillStyle = raumFarbe(F); ctx.fillRect(g.x - g.w / 2, g.y - g.h / 2, g.w, g.h);
        ctx.strokeRect(g.x - g.w / 2, g.y - g.h / 2, g.w, g.h);
      }
      // Überlappungen
      ctx.fillStyle = F.akzent; ctx.globalAlpha = 0.75;
      for (let i = 0; i < G.length; i++) for (let k = i + 1; k < G.length; k++) {
        const r = Modell.schnittRechteck(G[i], G[k]); if (r) ctx.fillRect(r.x1, r.y1, r.w, r.h);
      }
      ctx.globalAlpha = 1;
      if (z.gesperrt >= 0) {
        const g = G.find(q => q.id === z.gesperrt);
        if (g) { ctx.strokeStyle = F.akzentText; ctx.lineWidth = 3; ctx.strokeRect(g.x - g.w / 2, g.y - g.h / 2, g.w, g.h); }
      }
      // Nachbarschaften (DrawConnections): Linien zwischen den Mittelpunkten, erfüllte durchgezogen, offene gestrichelt
      if (p.topo) zeichneNachbarn(ctx, z, p, F, G);
      if (p.nummern || z.programm) {
        ctx.font = `${11 * F.px}px "Geist Mono", ui-monospace, monospace`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillStyle = F.dunkel ? F.tinte : F.papier;
        for (const g of G) ctx.fillText(z.programm ? raumName(z, g.r == null ? g.id : g.r) + (g.r != null && g.r !== g.id ? " (L)" : "") : String(g.id), g.x + (z.programm ? 0 : 8 * F.px), g.y - 8 * F.px);
        ctx.textBaseline = "alphabetic";
      }
      // Umgebungsrechteck (dicker Rahmen wie im Original)
      rahmen(ctx, F, 4);
      if (p.verlauf) {
        if (quer()) diagramm(ctx, z, F, B + LUECKE, 0, RECHTS, H);
        else diagramm(ctx, z, F, 0, H + 8, B, UNTEN - 8);
      }
    },
    legende: (F, p, z) => {
      const vb = p.vorbild && mitVorbild(z) ? [[F.akzentText, { de: "Vorbild (gestrichelt)", en: "Model (dashed)" }]] : [];
      const L = p.plan ? [[planFarbe(F), { de: "Raum", en: "Room" }], ...(z && z.programm ? [[hofFarbe(F), { de: "Hof", en: "Court" }]] : []), [F.tinte, { de: "Wand, Tür", en: "Wall, door" }], [restFarbe(F), { de: "Restfläche", en: "Leftover space" }], [F.akzent, { de: "Überlappung", en: "Overlap" }]]
                       : [[raumFarbe(F), { de: "Raum", en: "Room" }], [F.akzent, { de: "Überlappung", en: "Overlap" }]];
      if (p.plan) L.push(...vb);
      if (p.plan && p.moebel && z && z.programm) L.push([F.gedaempft, { de: "Möbel (Furnisher)", en: "Furniture (Furnisher)" }]);
      if (Modell.UMRISS) L.push([BLAU(F), { de: "Fassade", en: "Façade" }], [ROT(F), { de: "Vorraum der Wohnungstür", en: "Landing at the flat door" }]);
      if (p.topo) L.push([ORANGE, { de: "Nachbarschaft (gestrichelt: offen)", en: "Adjacency (dashed: open)" }]);
      if (p.verlauf) { L.push([GRUEN(F), { de: "Verlauf Sg", en: "chart Sg" }]); if (z && mitTopo(z)) L.push([BLAU(F), { de: "Verlauf f2", en: "chart f2" }]); }
      return L;
    },
    kennzahlen(z, p) {
      feld(z);
      const b = Modell.beste(z), m = z.paare.length;
      const k = [[{ de: "Generation", en: "Generation" }, zahl(z.t)],
                 [{ de: "Überlappung Sg (f1)", en: "Overlap Sg (f1)" }, zahl(b.fo)],
                 [{ de: "Distanzen f2", en: "Distances f2" }, zahl(b.fd)],
                 [{ de: "Nachbarschaften erfüllt", en: "Adjacencies satisfied" }, `${Modell.erfuellt(b, z.paare, p.rlap)} / ${m}`],
                 [{ de: "Selektion", en: "Selection" }, `(${z.mu}${p.plus ? "+" : ","}λ)`],
                 [{ de: "Kinder je Generation", en: "Children per generation" }, zahl(z.kinder)]];
      if (z.aufteilung) k.push([{ de: "Auswahl nach f1 · f2", en: "Selected by f1 · f2" }, `${z.aufteilung[0]} · ${z.aufteilung[1]}`]);
      k.push([{ de: "Belegung", en: "Coverage" }, proz(z.belegung)]);
      if (p.plan) {
        const R = planVon(z, b), T = Modell.tueren(R, z.paare, Modell.TUER_PX);
        k.push([{ de: "Türen im Grundriss", en: "Doors in the plan" }, `${T.length} / ${m}`]);
        k.push([{ de: "Grundriss gefüllt", en: "Plan filled" }, proz(gefuellt(R))]);
      }
      if (z.mindest) {
        const W = Modell.planPruefung(b, z.paare, z.programm, 300), n = q => new Set(W.raeume.filter(r => r[q]).map(r => r.raum)).size;
        k.push([{ de: "Zu schmal · zu klein", en: "Too narrow · too small" }, `${n("zuSchmal")} · ${n("zuKlein")}`]);
        k.push([{ de: "Plan gültig", en: "Plan valid" }, W.gueltig ? { de: "ja", en: "yes" } : { de: "nein", en: "no" }]);
        if (W.funktion && W.funktion.n) k.push([{ de: "Fassadenbedarf erfüllt (Funktionsmaß)", en: "Façade need met (function measure)" }, `${W.funktion.ok} / ${W.funktion.n}`]);
        if (haus(z)) {
          const O = z.og, bo = b.og || Modell.beste(O), Wo = imOG(z, bo, () => Modell.planPruefung(bo, O.paare, O.programm, 300));
          k.push([{ de: "Obergeschoss gültig", en: "Upper floor valid" }, Wo.gueltig ? { de: "ja", en: "yes" } : { de: "nein", en: "no" }]);
          k.push([{ de: "Treppe: Antritt · Austritt", en: "Stair: start · arrival" }, { de: `${W.treppe < 0.05 ? "frei" : "verstellt"} · ${Wo.treppe < 0.05 ? "frei" : "verstellt"}`, en: `${W.treppe < 0.05 ? "clear" : "blocked"} · ${Wo.treppe < 0.05 ? "clear" : "blocked"}` }]);
          feld(z);
        }
        if (mitVorbild(z)) {
          const A = Modell.aehnlichkeit(b, z.programm), sp = A.gespiegelt.x || A.gespiegelt.y;
          if (haus(z)) { const bo = b.og || Modell.beste(z.og), Ao = imOG(z, bo, () => Modell.aehnlichkeit(bo, z.og.programm)); k.push([{ de: "Ähnlichkeit EG · OG", en: "Similarity GF · UF" }, `${proz(A.mittel)} · ${proz(Ao.mittel)}`]); }
          k.push([{ de: "Ähnlichkeit zum Vorbild", en: "Similarity to the model" }, { de: proz(A.mittel) + (sp ? " (gespiegelt)" : ""), en: proz(A.mittel) + (sp ? " (mirrored)" : "") }]);
        }
      }
      if (p.plan && p.moebel && z.programm) {                          // Möblierung (neu, 15.12.2026)
        const eg = moebelText("eg"), og = haus(z) ? moebelText("og") : null;
        if (eg) k.push([{ de: "Möbliert (Furnisher)", en: "Furnished (Furnisher)" }, og ? { de: `EG ${eg.de} · OG ${og.de}`, en: `GF ${eg.en} · UF ${og.en}` } : eg]);
      }
      if (z.gesperrt >= 0) k.push([{ de: "Gezogen", en: "Dragged" }, { de: `Raum ${z.gesperrt}`, en: `room ${z.gesperrt}` }]);
      return k;
    }
  });

  /* ---------- Lösungen: gültige Grundrisse suchen, als Karten zeigen, per Klick in die Einzelansicht laden (neu, 23.11.2026) ---------- */
  const $ = id => document.getElementById(id);
  const ZEIT_MAX = 90000, ZEIT_MAX_HAUS = 300000;                      // Suche endet spätestens nach 90 s, beim Haus (EG + OG) nach 5 min
  let suche = null, karten = [], gewaehlt = -1, schluessel = "";
  const schluesselVon = p => [p.fassung, p.grundrissTopo, p.belegung, p.minSeite, p.mindest, p.rlap, p.federRunden, p.mu, p.lform, p.naehe, p.starr, p.cluster, p.wand].join("|");
  const text = o => en() ? o.en : o.de;
  let statusBasis = "";
  function status(t) { if (t != null) statusBasis = t; $("l-status").textContent = statusBasis + serverZeile(); }

  /* ---------- Exakter Löser auf dem Server (neu, 6.12.2026, Versuch der Grundrissstudie): OR-Tools CP-SAT auf entwurfsforschung.de
     (dienst/cpsat/api.php). Findet die Suche bei einer Wohnung (seit 15.12.2026 auch bei einem Haus: beide Geschosse in einer
     Aufgabe, Modell.hausAufgabe) in den ersten 3 s keinen Grundriss, geht die Aufgabe (Umriss,
     Raumprogramm, Nachbarschaften, Genstruktur; Modell.aufgabeVon) an den Dienst; die Suche läuft weiter. Seine Lösung wird wie in
     der Grundrissstudie geprüft (Modell.trefferAusLoesung, mit Wände verschieben) und erscheint als Karte „Server“. ---------- */
  const DIENST = "/dienst/cpsat/api.php", SERVER_NACH = 3000, SERVER_SOFORT = /[?&]server=sofort/.test(location.search);   // ?server=sofort: zum Testen immer gleich mitrechnen
  let server = null, serverNr = 0;
  // Hinweis, wenn der Server nicht mitrechnet (16.12.2026, Wunsch Reinhard): sonst sieht man nicht, ob er gefragt wurde
  let serverHinweis = null;
  const HINWEIS = { nicht: { de: " · Server: nicht nötig – KREMLAS fand in den ersten 3 s einen Grundriss", en: " · Server: not needed – KREMLAS found a floor plan within the first 3 s" },
                    aus: { de: " · Server: aus (Schalter „Server-Löser“)", en: " · Server: off (switch “server solver”)" } };
  const serverMoeglich = z => !!($("l-server") && $("l-server").checked && z && z.programm && z.mindest && /^https?:$/.test(location.protocol));
  /** Wo der Dienst rechnet (16.12.2026): Rechengerät (Name aus api.php, „labserver“ = Lab-Server infau-research) oder Host Europe selbst */
  const ortVon = e => !e ? null : e.wo === "geraet" ? (!e.geraet || e.geraet === "labserver" ? { de: "Lab-Server", en: "lab server" } : { de: e.geraet, en: e.geraet })
    : e.wo === "server" ? { de: "Host Europe", en: "Host Europe" } : e.wo === "wartet" ? { de: "wartet auf das Rechengerät", en: "waiting for the compute device" } : null;
  function serverZeile() {
    if (!server) return serverHinweis ? text(HINWEIS[serverHinweis]) : "";
    const s = server.t0 ? Math.round((performance.now() - server.t0) / 1000) : 0, o = server.ort ? text(server.ort) + ", " : "", Z = {
      sende: { de: "wird gesendet", en: "sending" }, rechnet: { de: `rechnet (${o}${s} s)`, en: `solving (${o}${s} s)` },
      gefunden: { de: `Grundriss gefunden (${o}${server.sek} s)`, en: `floor plan found (${o}${server.sek} s)` },
      ungueltig: { de: `keine gültige Lösung (${o}${server.sek} s)`, en: `no valid solution (${o}${server.sek} s)` },
      unloesbar: { de: "keine Lösung im Zeitbudget", en: "no solution within the time budget" },
      besetzt: { de: "besetzt, später noch einmal", en: "busy, try again later" }, zuviele: { de: "zu viele Anfragen, später noch einmal", en: "too many requests, try again later" },
      fehler: { de: "nicht erreichbar", en: "not reachable" } }[server.zustand];
    return Z ? text({ de: " · Server: ", en: " · Server: " }) + text(Z) + (server.fassade ? text({ de: " (mit Fassade)", en: " (with façade)" }) : server.nachfrage ? text({ de: " (ohne Fassade)", en: " (without façade)" }) : "") : "";
  }
  /** Rechnung auf dem Server abbrechen, wenn ihre Lösung nicht mehr gebraucht wird (Stopp, neue Suche, andere Regler, alle Grundrisse
      gefunden, Seite verlassen): sonst rechnet sie bis zum Ende ihres Budgets weiter und belegt den einen Kern des Dienstes (Praxistest 7.12.2026) */
  function serverAbbrechen() {
    if (!server || !server.id || server.zustand !== "rechnet") return;
    const u = DIENST + "?aktion=abbrechen&id=" + encodeURIComponent(server.id);
    try { if (!(navigator.sendBeacon && navigator.sendBeacon(u))) fetch(u, { method: "POST", keepalive: true }).catch(() => {}); } catch (e) {}
    server.zustand = "abgebrochen";
  }
  const serverLaeuft = () => !!server && (server.zustand === "sende" || server.zustand === "rechnet");

  /* ---------- Bewohnbarkeit (neu, 10.12.2026, Grundrissstudie Runde B3c; bewohnbar.js, moebel.js): Tab Sammlung, Schalter „Bewohnbar“.
     Kette 1: KREMLAS sucht mit Programm g (Bäder 1,70/1,20 m breit), der Server rechnet mit Programm h (dazu breitere Wohnräume) und
     der Bedingung „jeder Aufenthaltsraum an die Fassade“ – wenn KREMLAS nach 3 s keinen Plan oder keinen mit Fassade hat; scheitert
     das, fragt die App ohne Fassade nach. Jede Karte durchläuft die Dienstprüfung (Fassade, Eingang, Erreichbarkeit, Möblierung,
     Badbreite). Besteht keine, sucht Kette 2 mit Programm h noch einmal. Gewählt wird die Karte mit den wenigsten Mängeln (erst Fassade,
     Eingang und Erreichbarkeit, dann Möblierung und Bad), bei Gleichstand die aus Kette 1. Prüfteil der Studie: 70,3 → 81,1 % bewohnbar. ---------- */
  const BW = window.KremlasBewohnbar, BW_SA = window.KREMLAS_SAMMLUNG;
  const BW_F = SEITE === "sammlung" && BW && BW_SA && BW_SA.fassung && Modell.FASSUNGEN[BW_SA.fassung + "_h"] ? BW_SA.fassung : null;
  /* Regeln n (neu, 16.12.2026, Reinhard König): Kette 1 sucht mit Programm n (lichte Breite nach Raumart: Räume mit Tageslicht 2,0 m,
     Küche 1,5 m, Flure, Bäder und Nebenräume 1,0 m, höchstens wie im Original; Bäder wie g), Kette 2 und der Server mit n und den
     Breiten von h darüber; beide mit den Parametern aussenlage (Balkon mit der Längsseite an der Fassade) und schmal (kein schmaler Arm
     an beschnittenen Raumteilen). Die Prüfung ohne Original zählt Balkon und Breiten in Stufe 1. Mit ?regeln=b3c wie bis zum 16.12.2026. */
  const BW_N = !!BW_F && !/[?&]regeln=b3c\b/.test(location.search) && !!Modell.FASSUNGEN[BW_F + "_n"];
  /* Regeln n2 (neu, 18.12.2026, nach dem Vergleich A1 der Grundrissstudie; seit 21.12.2026 Voreinstellung, ?regeln=n wie vorher): dieselben Regeln, aber die Suche hält
     ihre Zeit auch innerhalb eines Schritts ein (Frist, schneller Test schmaler Arme), und der Dienst bekommt die Außenlage auch ohne
     Fassade und zählt fast achsparallele Fassadenkanten mit (n2 in der Aufgabe) – sonst verwarf die Prüfung seine Lösungen. */
  const BW_N2 = BW_N && !/[?&]regeln=n\b/.test(location.search);       // seit 21.12.2026 Voreinstellung (Reinhard König); ?regeln=n wie bis 20.12.
  const BW_K1 = BW_N2 ? "_n2" : BW_N ? "_n" : "_g", BW_K2 = BW_N2 ? "_n2h" : BW_N ? "_nh" : "_h", BW_REGLER = BW_N ? Object.assign({ aussenlage: BW.AUSSENLAGE, schmal: true }, BW_N2 ? { n2: true } : {}) : {};
  /* Haus mit Regeln n2 (23.12.2026, Reinhard König: „Hausmodus der Web-App auf n2 bringen“), wie der Nachbau der Häuser der Sammlung
     (Planungsgrundlagen Grundrisse/sammlung/kremlas_sammlung/haus_n2.cjs): dieselben Ketten (n2, n2h, Rückfall g, h), jede Fassung mit ihrem
     Obergeschoss derselben Regeln (sammlung_laden.js), Prüfung je Geschoss mit den Hausprogrammen (bewohnbar.js hausProgramme: Ersatz-Wohnraum
     nur im Eingangsgeschoss und nur ohne Wohnraum im Haus), Mängel des Hauses = Summe beider Geschosse, Server mit den Reglern der Kette,
     Suchzeit 10 s je freiem Raum beider Geschosse, 30 bis 300 s. Hausregeln der Prüfung in bewohnbar.js (Treppe als Zugang im OG). */
  const BW_HAUS = BW_N2 && !!(Modell.FASSUNGEN[BW_F + "_n2"] && Modell.FASSUNGEN[BW_F + "_n2"].og && Modell.PROGRAMME[BW_F + "_og"]);
  const freieRaeume = p => p ? p.raeume.filter(x => !(x[4] && x[4].fest)).length : 0;
  const bwZeitHaus = () => 1000 * Math.min(300, Math.max(30, 10 * (freieRaeume(Modell.PROGRAMME[BW_F]) + freieRaeume(Modell.PROGRAMME[BW_F + "_og"]))));
  const bwFrist = (o, h) => BW_N2 ? Object.assign({}, o, { bis: Date.now() + (h ? bwZeitHaus() : ZEIT_MAX) }) : o;   // n2: Frist der Suche (ms wie Date.now())
  const bewohnbarAn = () => !!(BW_F && $("l-bewohnbar") && $("l-bewohnbar").checked);
  let bwStand = null;
  if ($("l-bewohnbar") && !BW_F) $("l-bewohnbar").closest("label").hidden = true;
  function moebliereSpaeter(anfrage) {                                  // Furnisher in einem Web Worker, damit die Seite bedienbar bleibt
    return new Promise(fertig => {
      if (arbeiter === null) {
        try { const v = (document.querySelector('script[src*="moebel.js"]') || {}).src || ""; arbeiter = new Worker(BASIS + "moebel_arbeiter.js" + (v.includes("?") ? v.slice(v.indexOf("?")) : ""));
          arbeiter.onmessage = e => { const f = arbeitWartet.get(e.data.nr); arbeitWartet.delete(e.data.nr); if (f) f(e.data.erg); };
          arbeiter.onerror = () => { arbeiter = false; for (const [nr, f] of arbeitWartet) { arbeitWartet.delete(nr); f(null); } }; }
        catch (e) { arbeiter = false; }
      }
      if (!arbeiter) { setTimeout(() => { let erg; try { erg = window.KremlasMoebel.moebliere(anfrage, true); } catch (x) { erg = { error: String(x) }; } fertig(erg); }, 0); return; }
      const nr = ++arbeitNr; arbeitWartet.set(nr, erg => fertig(erg || window.KremlasMoebel.moebliere(anfrage, true))); arbeiter.postMessage({ nr, anfrage });
    });
  }
  /** Dienstprüfung einer Karte: Stufe 1 und Badregel sofort, Möblierung im Hintergrund (T.bw.maengel, sobald fertig) */
  function bwPruefen(T) {
    if (T.bw || !BW_F || (T.og && !BW_HAUS)) return T.bw;
    if (T.og) return bwPruefenHaus(T);
    feld(window.SIM && SIM.zustand);
    const k = Modell.PX_M, m3 = v => +(v / k).toFixed(3), P0 = Modell.PROGRAMME[BW_F], Z = BW_SA.pruefung || {};
    const plan = (T.plan || Modell.grundriss(T.ind, 300, Modell.TEILE_PX)).map(q => Object.assign({ r: q.r, x1: m3(q.x1), y1: m3(q.y1), x2: m3(q.x2), y2: m3(q.y2) }, q.poly ? { poly: q.poly.map(([x, y]) => [m3(x), m3(y)]) } : {}));
    try { const p = BW.pruefe(BW_SA.id, P0, Z.k || P0.feld.kanten, { baeder: Z.b || [], kuecheOffen: Z.o || [] }, plan, BW_N2 ? "n2" : BW_N ? "n" : undefined); T.bw = { p }; }
    catch (e) { console.warn("Dienstprüfung:", e); T.bw = { p: null, maengel: [99, 99] }; return T.bw; }
    if (!T.bw.p.anfrage.rooms.length) { T.bw.maengel = BW.maengel(T.bw.p, null); return T.bw; }
    moebliereSpaeter(T.bw.p.anfrage).then(erg => { T.bw.erg = erg; T.bw.maengel = BW.maengel(T.bw.p, erg); zeichneKarten(); bwWeiter(); });
    return T.bw;
  }
  /** Haus: beide Geschosse wie im Nachbau der Sammlung (Pläne mit KremlasSammlung.hausPlan, Prüfung mit den Regeln n2 je Geschoss,
      Möblierung beider Geschosse im Hintergrund); T.bw = {p, erg} des Eingangsgeschosses, T.bw.og = {p, erg} des zweiten */
  function bwPruefenHaus(T) {
    const z0 = window.SIM && SIM.zustand, n2 = !(T.kette >= 3), Z = BW_SA.pruefung || {}, zu = d => ({ baeder: (d && d.b) || [], kuecheOffen: (d && d.o) || [] });
    const PP = BW.hausProgramme(Modell.PROGRAMME[BW_F], Modell.PROGRAMME[BW_F + "_og"]);
    try {
      let pl; try { pl = KremlasSammlung.hausPlan(Modell, T.ind, T.og, T.programm, n2); } finally { feld(z0); Modell.setzeFest(z0 && z0.fest); }
      T.bw = { p: BW.pruefe(BW_SA.id, PP.eg, (Z.eg && Z.eg.k) || PP.eg.feld.kanten, zu(Z.eg), pl.eg, "n2"),
               og: { p: BW.pruefe(BW_SA.id + "_og", PP.og, (Z.og && Z.og.k) || PP.og.feld.kanten, zu(Z.og), pl.og, "n2") } };
    } catch (e) { console.warn("Dienstprüfung (Haus):", e); T.bw = { p: null, maengel: [99, 99] }; return T.bw; }
    const teile = [T.bw, T.bw.og];
    teile.forEach(t => { t.erg = t.p.anfrage.rooms.length ? undefined : null; });
    const summe = () => { const a = BW.maengel(T.bw.p, T.bw.erg), b = BW.maengel(T.bw.og.p, T.bw.og.erg); return [a[0] + b[0], a[1] + b[1]]; };
    if (!teile.some(t => t.erg === undefined)) { T.bw.maengel = summe(); return T.bw; }
    teile.forEach(t => { if (t.erg === undefined) moebliereSpaeter(t.p.anfrage).then(erg => {
      t.erg = erg || { error: "keine Antwort" };
      if (!teile.some(u => u.erg === undefined)) { T.bw.maengel = summe(); zeichneKarten(); bwWeiter(); } }); });
    return T.bw;
  }
  const bwFassadeOk = T => { const b = bwPruefen(T); return !!(b && b.p && !b.p.stufe1.fassade.fehlt.length && !(b.og && b.og.p.stufe1.fassade.fehlt.length)); };
  const bwOk = T => !!(T.bw && T.bw.maengel && T.bw.maengel[0] === 0 && T.bw.maengel[1] === 0);
  /** Mängel einer Karte als kurzer Text und als ausführliche Liste (Raumnamen) */
  function bwMaengel(T) {
    const kurz = [], lang = [];
    if (!(T.bw && T.bw.p)) return { kurz: "?", lang: "" };
    const haus = !!T.bw.og, G = [[T.bw.p, T.bw.erg, BW_F, haus ? text({ de: "EG ", en: "GF " }) : ""]].concat(haus ? [[T.bw.og.p, T.bw.og.erg, BW_F + "_og", text({ de: "OG ", en: "UF " })]] : []);
    for (const [p, e, prog, vor] of G) bwMaengelGeschoss(p, e, { programm: prog }, vor, kurz, lang);
    return { kurz: kurz.join(" · "), lang: lang.join("; ") };
  }
  /** Mängel eines Geschosses (Haus: mit EG/OG davor) */
  function bwMaengelGeschoss(p, e, z, vor, kurz, lang) {
    const n = (L, de, en_) => { if (L.length) { kurz.push(`${vor}${text({ de, en: en_ })} ${L.length}`); lang.push(`${vor}${text({ de, en: en_ })}: ${L.map(r => raumName(z, r)).join(", ")}`); } };
    n(p.stufe1.fassade.fehlt, "Fassade", "façade");
    if (p.stufe1.eingang === false) { kurz.push(vor + text({ de: "Eingang", en: "entrance" })); lang.push(vor + text({ de: "Wohnungstür nicht am Eingang", en: "flat door not at the entrance" })); }
    n(p.stufe1.unerreicht || [], "unerreichbar", "unreachable");
    if (p.stufe1.aussenlage) n(p.stufe1.aussenlage.fehlt, "Balkon quer zur Fassade", "balcony end-on to the façade");   // Regeln n
    if (p.stufe1.breiten) n(p.stufe1.breiten.fehlt, "zu schmal", "too narrow");
    if (p.stufe1.schacht) n(p.stufe1.schacht.fehlt, "Schacht zu groß", "shaft too large");   // Regeln n2
    const leer = !e ? [] : e.error ? null : p.index.filter((r, i) => !(e.rooms[i] && e.rooms[i].furnished && !e.rooms[i].error));
    if (leer === null) { kurz.push(vor + text({ de: "Möbel ?", en: "furniture ?" })); lang.push(vor + text({ de: "Möblierung gescheitert", en: "furnishing failed" })); }
    else n(leer, "ohne Möbel", "unfurnished");
    if (!p.bad) { kurz.push(vor + text({ de: "Bad schmal", en: "bath narrow" })); lang.push(vor + text({ de: "Bad schmaler als 1,70 m (weitere 1,20 m)", en: "bathroom narrower than 1.70 m (further ones 1.20 m)" })); }
  }
  /** Rangfolge: weniger Mängel (erst Stufe 1, dann Stufe 2), bei Gleichstand Kette 1 vor Kette 2, sonst die bisherige Reihenfolge */
  function bwSortiere(L) {
    return L.map((T, i) => ({ T, i })).sort((a, b) => {
      const ma = a.T.bw && a.T.bw.maengel || [999, 999], mb = b.T.bw && b.T.bw.maengel || [999, 999];
      return ma[0] - mb[0] || ma[1] - mb[1] || (a.T.kette || 1) - (b.T.kette || 1) || a.i - b.i;
    }).map(x => x.T);
  }
  /** Nach jedem Ereignis (Suche zu Ende, Server fertig, Möblierung fertig): Kette 2 starten oder die Auswahl abschließen */
  function bwWeiter() {
    if (!bwStand || bwStand.fertig || suche || serverLaeuft()) return;
    karten.forEach(bwPruefen);
    if (karten.some(T => T.bw && !T.bw.maengel)) { status(text({ de: "Prüfe die Bewohnbarkeit (Möblierung) …", en: "Checking habitability (furnishing) …" })); return; }
    const L = bwSortiere(karten);
    if (bwStand.kette === 1 && !bwStand.gestoppt && !(L.length && bwOk(L[0]))) { bwKette2(); return; }
    if (bwStand.kette === 2 && BW_N2 && !bwStand.gestoppt && !L.length) { bwRueckfall(3); return; }   // Rückfall (A2 der Grundrissstudie, 21.12.2026)
    if (bwStand.kette === 3 && !bwStand.gestoppt && !(L.length && bwOk(L[0]))) { bwRueckfall(4); return; }
    bwStand.fertig = true; karten = L; karten.forEach((T, i) => { T.empfohlen = i === 0; }); gewaehlt = -1; zeichneKarten();
    const zweite = bwStand.kette >= 3 ? text({ de: " Mit den Regeln n2 fand sich kein Grundriss; die Suche mit den früheren Regeln lief.", en: " No floor plan was found with rules n2; the search with the earlier rules ran." })
      : bwStand.kette === 2 ? text({ de: " Zweite Suche mit breiteren Räumen lief.", en: " A second search with wider rooms ran." }) : "";
    status(!L.length ? text({ de: "Kein gültiger Grundriss gefunden." + zweite, en: "No valid floor plan found." + zweite })
      : bwOk(L[0]) ? text({ de: `Karte 1 besteht die Prüfung der Bewohnbarkeit (Fassade, Eingang, Erreichbarkeit${BW_N ? ", Balkon, Raumbreiten" : ""}, Möblierung, Bad).${zweite} Klick lädt einen Grundriss in die Ansicht oben.`,
                            en: `Card 1 passes the habitability check (façade, entrance, reachability${BW_N ? ", balcony, room widths" : ""}, furnishing, bathroom).${zweite} Click one to load it above.` })
      : text({ de: `Keine Karte ohne Mängel; Karte 1 hat die wenigsten (${bwMaengel(L[0]).kurz}).${zweite} Klick lädt einen Grundriss in die Ansicht oben.`,
               en: `No card without defects; card 1 has the fewest (${bwMaengel(L[0]).kurz}).${zweite} Click one to load it above.` }));
  }
  function bwKette2() {
    const B0 = bwStand.basis; bwStand.kette = 2; bwStand.karten1 = karten.slice();
    const p = Object.assign({}, B0.param, { fassung: BW_F + BW_K2 }, BW_REGLER);
    suche = { anzahl: B0.n, haus: !!bwStand.haus, t0: performance.now(), param: p, serverJa: B0.serverJa && !bwStand.server, server: null, bw: true, kette: 2, S: Modell.sucheNeu(p, Zufall.zufall, bwFrist(B0.opt, bwStand.haus)) };
    $("l-suche").disabled = true; $("l-stopp").disabled = false;
    takt();
  }
  /** Rückfall (Regeln n2, Entscheidung Reinhard König 19.12.2026, seit 21.12.2026 im Werkzeug): geben beide Ketten mit n2 keinen Plan, laufen
      die Ketten der früheren Regeln einmal (3: Programm g, 4: Programm h); ihre Pläne werden mit den Regeln n2 geprüft wie jeder andere. */
  function bwRueckfall(k) {
    const B0 = bwStand.basis; bwStand.kette = k; bwStand.karten1 = k === 4 ? karten.slice() : []; if (k === 3) bwStand.server = false;
    const p = Object.assign({}, B0.param, { fassung: BW_F + (k === 3 ? "_g" : "_h") });
    suche = { anzahl: B0.n, haus: !!bwStand.haus, t0: performance.now(), param: p, serverJa: B0.serverJa && !bwStand.server, server: null, bw: true, kette: k, rf: true, S: Modell.sucheNeu(p, Zufall.zufall, bwFrist(B0.opt, bwStand.haus)) };
    $("l-suche").disabled = true; $("l-stopp").disabled = false;
    takt();
  }
  const sichtbar = S => ((S.kette === 2 || S.kette === 4) && bwStand ? bwStand.karten1 : []).concat(S.S.treffer);

  /** Aufgabe an den Dienst. Mit Bewohnbarkeit (S.bw): Programm h, erst mit Fassade 0,9 m, scheitert das, ohne (nach = erste Anfrage) */
  function serverStart(S, nach) {
    let zS, ind;
    if (nach) { zS = nach.zS; ind = nach.ind; }
    else {
      const L = S.S.lauf; if (!L || !L.z || L.z.t < 1) return;
      const z = L.z; ind = Modell.kopie(z.eltern.reduce((a, e) => (e.f3 < a.f3 ? e : a), z.eltern[0]));
      zS = { feld: z.feld, fest: z.fest, programm: S.bw ? BW_F + (S.rf ? "_h" : BW_K2) : z.programm, paare: z.paare.map(q => q.slice()), eltern: z.eltern.map(Modell.kopie), t: z.t, rlap: z.rlap, og: z.og || null };
      if (S.bw && zS.og) zS.og = Object.assign({}, zS.og, { programm: Modell.FASSUNGEN[zS.programm].og });   // Haus (23.12.2026): OG mit den Regeln der Kette
    }
    const mitF = !!S.bw && !nach, nr = ++serverNr, wand = !!S.param.wand, sch = schluessel;
    server = { nr, zustand: "sende", t0: performance.now(), fassade: mitF, nachfrage: !!nach }; S.server = nr;
    if (S.bw && bwStand) bwStand.server = true;
    const aktuell = () => server && server.nr === nr;
    const fertig = (zustand, sek) => {
      if (!aktuell()) return;
      if (mitF && (zustand === "unloesbar" || zustand === "ungueltig")) { serverStart(S, { zS, ind }); return; }   // B3c: ohne Fassade nachfragen
      server.zustand = zustand; server.sek = sek; if (!suche) $("l-stopp").disabled = true; status(); bwWeiter();
    };
    let aufgabe;
    // Haus (15.12.2026): beide Geschosse in einer Aufgabe, der Dienst hält Treppe und Luftraum deckungsgleich und legt das Podest vor die Treppe
    try { aufgabe = zS.og ? Modell.hausAufgabe(zS, ind) : Modell.aufgabeVon(zS, ind); if (mitF) aufgabe.fassade_m = BW.FASSADE_M; if (mitF && BW_N && !S.rf) aufgabe.aussenlage = BW.AUSSENLAGE;
      if (S.bw && BW_N2 && !S.rf) { aufgabe.n2 = true; aufgabe.aussenlage = BW.AUSSENLAGE; }   // n2: Außenlage auch ohne Fassade
    } catch (e) { fertig("fehler"); return; }
    fetch(DIENST + "?aktion=start", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(aufgabe) })
      .then(r => r.json().then(d => ({ code: r.status, d })))
      .then(({ code, d }) => {
        if (!aktuell()) return;
        if (code === 503) return fertig("besetzt"); if (code === 429) return fertig("zuviele");
        if (code !== 202 || !d.id) return fertig("fehler");
        server.zustand = "rechnet"; server.id = d.id; server.ort = ortVon(d); status();
        const frage = () => {
          if (!aktuell() || server.zustand === "abgebrochen") return;
          fetch(DIENST + "?aktion=status&id=" + encodeURIComponent(d.id)).then(r => r.json()).then(e => {
            if (!aktuell() || server.zustand === "abgebrochen" || e.status === "abgebrochen") return;
            server.ort = ortVon(e) || server.ort;
            if (e.status === "laeuft") { status(); setTimeout(frage, 3000); return; }
            const sek = e.sekunden != null ? Math.round(e.sekunden) : Math.round((performance.now() - server.t0) / 1000);
            if (e.status !== "fertig" || !e.rechtecke) return fertig(e.status === "fertig" ? "unloesbar" : "fehler", sek);
            const rg = mitF ? Object.assign({ funktion: true, fassadeM: BW.FASSADE_M }, S.rf ? {} : BW_REGLER) : S.bw && BW_N2 && !S.rf ? Object.assign({ funktion: false }, BW_REGLER) : null;
            const T = zS.og ? Modell.hausAusLoesung(zS, ind, e.rechtecke, e.og_rechtecke, Zufall.zufall(7), 800, S.bw ? rg : undefined)   // Haus mit n2: Regler wie haus_n2.cjs
              : Modell.trefferAusLoesung(zS, ind, e.rechtecke, Zufall.zufall(7), wand, 800, mitF ? Object.assign({ funktion: true, fassadeM: BW.FASSADE_M }, BW_REGLER)
                : S.bw && BW_N2 ? Object.assign({ funktion: false }, BW_REGLER) : null);
            if (!T) return fertig("ungueltig", sek);
            T.sek = sek; T.fassade = mitF; T.ort = server.ort && server.ort.de !== "wartet auf das Rechengerät" ? server.ort : null; if (S.bw) { T.kette = S.kette; bwPruefen(T); }
            if (suche && suche.server === nr) suche.S.treffer.push(T);
            else if (schluesselVon(SIM.param) === sch) { karten.push(T); zeichneKarten(); }
            fertig("gefunden", sek);
          }).catch(() => fertig("fehler"));
        };
        setTimeout(frage, 2000);
      })
      .catch(() => fertig("fehler"));
  }
  /** Möbel des Furnishers auf einer Karte (Linien in m im Rahmen des Programms, wie der Plan) */
  const zeichneMoebel = (ctx, T, F, lw) => moebelZeichnen(ctx, T.bw && T.bw.erg, F, lw);
  function zeichneKarten() {
    const box = $("l-karten"); box.innerHTML = "";
    const F = Sim.farben();
    feld(window.SIM && SIM.zustand);
    karten.forEach((T, i) => {
      const b = document.createElement("button"); b.type = "button"; b.className = "l-karte" + (T.empfohlen ? " l-empfohlen" : ""); b.setAttribute("aria-pressed", i === gewaehlt);
      const bw = T.og ? 2 * B + GESCHOSS : B, c = document.createElement("canvas"), w = T.og ? 300 : 240, dpr = Math.min(window.devicePixelRatio || 1, 2), k = w / bw;
      c.style.width = w + "px"; c.style.height = Math.round(H * k) + "px"; c.width = Math.round(w * dpr); c.height = Math.round(H * k * dpr);
      const ctx = c.getContext("2d"); ctx.setTransform(k * dpr, 0, 0, k * dpr, 0, 0);
      const zk = { programm: T.programm, paare: T.paare, mindest: true }, Fk = Object.assign({}, F, { px: 1 / k * 0.75 });
      zeichnePlan(ctx, zk, { tuerLage: T.bw && T.bw.erg && T.bw.erg.tueren }, Fk, T.ind);
      if (T.bw && T.bw.erg) zeichneMoebel(ctx, T, F, 0.6 / k);
      rahmen(ctx, F, 6);
      const eo = T.bw && T.bw.og && T.bw.og.erg;                       // Haus mit n2 (23.12.2026): Türen und Möbel des zweiten Geschosses
      if (T.og) imFeld(Modell.PROGRAMME[T.og.programm].feld || null, T.og.fest, () => { ctx.save(); ctx.translate(B + GESCHOSS, 0); zeichnePlan(ctx, { programm: T.og.programm, paare: T.og.paare, mindest: true }, { tuerLage: eo && eo.tueren }, Fk, T.og.ind); if (eo) moebelZeichnen(ctx, eo, F, 0.6 / k); rahmen(ctx, F, 6); ctx.restore(); }, window.SIM && SIM.zustand);
      const t = Modell.tueren(planVon(zk, T.ind), T.paare, Modell.TUER_PX).length;
      const u = document.createElement("span"); u.className = "mono";
      const quelle = T.quelle === "cpsat" ? `Server (CP-SAT${T.ort ? ", " + text(T.ort) : ""})${T.fassade ? text({ de: " mit Fassade", en: " with façade" }) : ""} · ${T.sek} s` : `${text({ de: "Saat", en: "seed" })} ${T.saat} · ${text({ de: "Generation", en: "generation" })} ${T.t}`;
      u.textContent = (T.empfohlen ? text({ de: "Auswahl · ", en: "selected · " }) : "") + `${i + 1} · ${quelle}` +
        ` · ${text({ de: "Türen", en: "doors" })} ${t}/${T.paare.length}` + (T.nachgebessert ? ` · ${text({ de: "nachgebessert", en: "refined" })}` : "") +
        (Modell.PROGRAMME[T.programm].vorbild ? ` · ${text({ de: "Ähnlichkeit", en: "similarity" })} ${proz(T.og ? (Modell.aehnlichkeit(T.ind, T.programm).mittel + Modell.aehnlichkeit(T.og.ind, T.og.programm).mittel) / 2 : Modell.aehnlichkeit(T.ind, T.programm).mittel)}` + (T.og ? text({ de: " (EG + OG)", en: " (GF + UF)" }) : "") : "");
      b.append(c, u);
      if (T.bw) {                                                        // Bewohnbarkeit (B3c): Ergebnis der Dienstprüfung
        const v = document.createElement("span"); v.className = "mono l-bewohnbar-text";
        if (T.kette >= 3) v.append(text({ de: "frühere Regeln · ", en: "earlier rules · " }));
        if (T.kette === 2 || T.kette === 4 || /_n?2?h$/.test(T.programm)) v.append(text({ de: "breitere Räume · ", en: "wider rooms · " }));
        if (!T.bw.maengel) v.append(text({ de: "prüfe Bewohnbarkeit …", en: "checking habitability …" }));
        else if (bwOk(T)) v.append(text({ de: "bewohnbar ✓ (Prüfung ohne Original)", en: "habitable ✓ (check without the original)" }));
        else { const m = bwMaengel(T); v.append(text({ de: "Mängel: ", en: "defects: " }) + m.kurz); v.title = m.lang; }
        b.append(v);
      }
      b.addEventListener("click", () => {
        const p = SIM.param, z = Modell.zustandAusTreffer(p, T, Zufall.zufall(T.saat * 7919 + T.t));
        gewaehlt = i; SIM.lade(z, T.saat); zeichneKarten();
        $("leinwand").scrollIntoView({ behavior: "smooth", block: "nearest" });
      });
      box.append(b);
    });
  }
  function ende(abgebrochen) {
    const S = suche, n = S.anzahl, dt = ((performance.now() - S.t0) / 1000).toLocaleString(en() ? "en" : "de", { maximumFractionDigits: 1 });
    if (S.bw) {                                                          // Bewohnbarkeit: Server-Pläne immer behalten, Kette 1 bleibt sichtbar
      const K = Modell.waehleVerschiedene(S.S.treffer.filter(T => T.quelle !== "cpsat"), n).concat(S.S.treffer.filter(T => T.quelle === "cpsat"));
      K.forEach(T => { if (!T.kette) T.kette = S.kette; });
      karten = (S.kette === 2 || S.kette === 4 ? bwStand.karten1 : []).concat(K); if (abgebrochen) bwStand.gestoppt = true;
    } else karten = Modell.waehleVerschiedene(S.S.treffer, n);
    gewaehlt = -1; zeichneKarten();
    const h = S.S.treffer.length;
    const gleich = S.S.doppelt ? text({ de: ` ${S.S.doppelt} weitere Treffer waren gleich (auch gespiegelt).`, en: ` ${S.S.doppelt} further hits were the same (also mirrored).` }) : "";
    status(h >= n ? text({ de: `${karten.length} Grundrisse aus ${h} Treffern in ${S.S.laeufe} Läufen (${dt} s), möglichst verschieden gewählt.${gleich} Klick lädt einen in die Ansicht oben.`,
                             en: `${karten.length} floor plans from ${h} hits in ${S.S.laeufe} runs (${dt} s), chosen to differ as much as possible.${gleich} Click one to load it above.` })
          : h && S.S.doppelt ? text({ de: `${h} verschiedene${h === 1 ? "r" : ""} Grundriss${h === 1 ? "" : "e"} in ${S.S.laeufe} Läufen (${dt} s).${gleich} Für Varianten die Nähe zum Vorbild senken. Klick lädt einen in die Ansicht oben.`,
                                    en: `${h} different floor plan${h === 1 ? "" : "s"} in ${S.S.laeufe} runs (${dt} s).${gleich} For variants, lower the closeness to the model. Click one to load it above.` })
                  : text({ de: `${abgebrochen ? "Abgebrochen" : "Zeit oder Läufe aufgebraucht"}: ${h} gültige Grundrisse in ${S.S.laeufe} Läufen (${dt} s).` + (h ? " Klick lädt einen in die Ansicht oben." : " Mehr Räume oder Sterntopologie machen es schwerer; im Stern mit zehn Räumen reicht die Wandlänge des Flurs kaum für alle Mindestbreiten."),
                           en: `${abgebrochen ? "Stopped" : "Time or runs used up"}: ${h} valid floor plans in ${S.S.laeufe} runs (${dt} s).` + (h ? " Click one to load it above." : " More rooms or the star topology make it harder; with ten rooms in a star, the hall's walls are barely long enough for every minimum width.") }));
    // alle gewünschten Grundrisse gefunden: Server nicht mehr nötig (mit Bewohnbarkeit nur, wenn einer die Fassade schon hat)
    if (h >= n && (!S.bw || S.S.treffer.some(bwFassadeOk))) serverAbbrechen();
    $("l-suche").disabled = false; $("l-stopp").disabled = !serverLaeuft(); suche = null;   // rechnet nur noch der Server, bleibt „Stopp“ aktiv (Praxistest 7.12.2026)
    if (S.bw) bwWeiter();
  }
  function takt() {
    if (!suche) return;
    const S = suche, t0 = performance.now();
    while (performance.now() - t0 < 30 && !S.S.fertig) Modell.sucheWeiter(S.S, 5);
    if (S.server == null && S.serverJa && (SERVER_SOFORT || (S.bw ? !S.S.treffer.some(bwFassadeOk) : !S.S.treffer.length) && performance.now() - S.t0 > SERVER_NACH)) serverStart(S);
    if (S.server == null && !SERVER_SOFORT) serverHinweis = !S.serverJa ? ($("l-server") && !$("l-server").checked ? "aus" : null)   // ohne Server: warum
      : (S.bw ? S.S.treffer.some(bwFassadeOk) : S.S.treffer.length) ? "nicht" : null;   // Treffer vor 3 s: der Server wird nicht mehr gefragt
    const neu = sichtbar(S);
    if (neu.length !== karten.length) { karten = neu; zeichneKarten(); }
    const L = S.S.lauf, ph = L && L.og ? text({ de: ` · EG gültig, Obergeschoss: Lauf ${L.og.versuch}, Generation ${L.og.z.t}`, en: ` · ground floor valid, upper floor: run ${L.og.versuch}, generation ${L.og.z.t}` }) : L && L.z.og ? text({ de: ` · Erdgeschoss: Generation ${L.z.t}`, en: ` · ground floor: generation ${L.z.t}` }) : "";
    const k2 = S.kette >= 3 ? text({ de: "Suche mit den früheren Regeln: ", en: "Search with the earlier rules: " }) : S.kette === 2 ? text({ de: "Zweite Suche (breitere Räume): ", en: "Second search (wider rooms): " }) : "";
    status(k2 + text({ de: `${k2 ? "" : "Suche … "}Lauf ${S.S.laeufe} · ${S.S.treffer.length} von ${S.S.ziel} Treffern`, en: `${k2 ? "" : "Searching … "}run ${S.S.laeufe} · ${S.S.treffer.length} of ${S.S.ziel} hits` }) + ph);
    if (S.S.fertig || performance.now() - S.t0 > (S.haus ? (S.bw && BW_HAUS ? bwZeitHaus() : ZEIT_MAX_HAUS) : ZEIT_MAX)) ende(false); else setTimeout(takt, 0);   // Haus mit n2: Suchzeit wie haus_n2.cjs
  }
  $("l-suche").addEventListener("click", () => {
    const z = SIM.zustand; if (!z.programm) return;
    if (!z.mindest) { status(text({ de: "Die Suche braucht die Mindestmaße (Schalter unter Fassung).", en: "The search needs the minimum dimensions (switch under Version)." })); return; }
    const n = Math.max(1, Math.min(12, parseInt($("l-anzahl").value, 10) || 3)); $("l-anzahl").value = n;
    SIM.pause();
    const p = Object.assign({}, SIM.param), bw = bewohnbarAn() && (!haus(z) || BW_HAUS);   // Haus nur mit Regeln n2 (23.12.2026)
    serverAbbrechen(); server = null; serverNr++; serverHinweis = null;   // Antworten einer früheren Anfrage nicht mehr annehmen
    const opt = { anzahl: n, saat: SIM.saat, ziel: Math.max(n + 2, Math.ceil(n * 1.5)), laeufe: 400, ...(mitVorbild(z) && +p.naehe > 0 ? { generationen: 400 } : { generationen: 100, versuche: 2400 }) };   // freie Suche: Läufe zu 100 Generationen, 2.400 Reparaturversuche (Grundrissstudie 6.12.2026, Runde D3: 88,8 statt 74,5 % gültig auf dem Prüfteil)
    const ps = bw ? Object.assign({}, p, { fassung: BW_F + BW_K1 }, BW_REGLER) : p;  // Bewohnbarkeit: Kette 1 sucht mit Programm g bzw. n (Regeln n, 16.12.2026)
    suche = { anzahl: n, haus: haus(z), t0: performance.now(), param: ps, serverJa: serverMoeglich(z), server: null, bw, kette: 1, S: Modell.sucheNeu(ps, Zufall.zufall, bw ? bwFrist(opt, haus(z)) : opt) };
    bwStand = bw ? { kette: 1, haus: haus(z), server: false, basis: { n, param: p, opt, serverJa: serverMoeglich(z) }, karten1: null, fertig: false, gestoppt: false } : null;
    schluessel = schluesselVon(p); karten = []; gewaehlt = -1; zeichneKarten();
    $("l-suche").disabled = true; $("l-stopp").disabled = false;
    takt();
  });
  $("l-stopp").addEventListener("click", () => {
    if (bwStand) bwStand.gestoppt = true;
    if (suche) { if (serverLaeuft()) { serverAbbrechen(); server = null; serverNr++; } ende(true); }
    else if (serverLaeuft()) {                                         // KREMLAS ist fertig, nur der Server rechnet noch: ihn anhalten
      serverAbbrechen(); server = null; serverNr++; $("l-stopp").disabled = true;
      status(statusBasis + text({ de: " Server-Rechnung angehalten.", en: " Server computation stopped." }));
      bwWeiter();
    }
  });
  window.addEventListener("pagehide", serverAbbrechen);
  // Karten gehören zu den Einstellungen, mit denen gesucht wurde: ändern sich Fassung, Topologie oder Regler, verschwinden sie
  setInterval(() => { if (!suche && (karten.length || server) && schluesselVon(SIM.param) !== schluessel) { karten = []; gewaehlt = -1; bwStand = null; serverAbbrechen(); server = null; serverNr++; $("l-stopp").disabled = true; zeichneKarten(); status(""); } }, 500);
  setInterval(() => { if (!suche && server && server.zustand === "rechnet") status(); }, 1000);   // Sekunden des Servers weiterzählen, auch nach dem Ende der Suche
  document.querySelectorAll(".sprache, #theme").forEach(e => e.addEventListener("click", () => setTimeout(zeichneKarten, 0)));

  // Maustaste los (pictureBox1_MouseUp): Sperre des gezogenen Raums aufheben
  const los = () => { if (window.SIM && SIM.zustand) { Modell.loslassen(SIM.zustand); SIM.zeichne(); } };
  const c = document.getElementById("leinwand");
  c.addEventListener("pointerup", los); c.addEventListener("pointercancel", los);

  // Tab Sammlung: Plan des Stapellaufs als Startzustand (die Gene werden aus dem Plan abgeleitet, siehe sammlung_laden.js)
  const SA = window.KREMLAS_SAMMLUNG;
  if (SEITE === "sammlung" && SA && SA.eintrag && SA.eintrag.ergebnis && SA.eintrag.ergebnis.plan && window.KremlasSammlung) {
    try { SIM.lade(KremlasSammlung.startZustand(Modell, Object.assign({}, SIM.param), SA.eintrag.ergebnis.plan, Zufall.zufall, SIM.saat, !!SA.eintrag.ergebnis.gueltig, SA.eintrag.ergebnis.gene, SA.eintrag.ergebnis.og, SA.eintrag.ergebnis.regler), SIM.saat); } catch (e) { console.warn("Startzustand aus dem Stapellauf:", e); }
  }
  };
  const L = window.KREMLAS_SEITE === "sammlung" && window.KREMLAS_SAMMLUNG_LADEN;
  if (L) L.then(ok => { if (ok) lauf(); }); else lauf();
})();
