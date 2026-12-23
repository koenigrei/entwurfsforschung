/* KREMLAS · Dichte Packung · Modelllogik (ohne DOM, in Node testbar)
   Neuumsetzung des Layoutsolvers „Dichte Packung“ (Einpassung, C#/WinForms, Reinhard König, DFG-Projekt KREMLAS 2009–2011),
   Quelle: cpg_all, Source/Kremlas/ (REvo.cs, RChromosome.cs, RGen.cs, RPopulation.cs, RSpring.cs, Collision.cs, Form1.cs).
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0

   Ein Individuum ist ein Grundriss: n Rechtecke (Räume, „Gene“) mit fester Fläche in einem Umgebungsrechteck 500 × 430.
   Eine Evolutionsstrategie (μ+λ) bzw. (μ,λ) sucht Anordnungen mit möglichst kleiner Überlappung Sg (RChromosome.Overlap):
   - Mutation: zufällige Verschiebung N(0, σ) einzelner Räume, große Sprünge mit kleiner Wahrscheinlichkeit (MoveRandon),
     in den Fassungen mit Topologie auch Änderung der Proportion (VarySize, VarySizeFull) und Inversion der Genreihenfolge.
   - Rekombination: Kreuzung zweier Eltern über einen Abschnitt der Genliste mit Erhalt der Raumnummern (CrossoverTopo, PMX).
   - „Entwicklung“ jedes Kindes durch Kollisionserkennung (DevelopIndividual): Rand (CheckBorder), Proportionsänderung
     (ChangeProportion) und Abstoßen (RepelPolys) nach dem Separating Axis Theorem – das Verfahren nach Cozic (2006),
     hier für achsparallele Rechtecke eigenständig formuliert.
   - Topologie (RunTopo, NextGenerationProportionate): virtuelle Federn ziehen Räume zusammen, die benachbart sein
     sollen (RSpring), zweites Kriterium f2 = Summe der Distanzen (RChromosome.Distances), Selektion getrennt nach f1 und f2.
   - Neu (23.11.2026, nicht im Original): In den Grundriss-Fassungen mit „Mindestmaße“ gelten Mindestbreiten je Raum im Erbgut,
     ein drittes Kriterium f3 bewertet den abgeleiteten Plan (Türen, Breiten, Flächen, Überlappung) und ersetzt f2 in der Selektion;
     eine Suche (sucheNeu, sucheWeiter) sammelt gültige Grundrisse aus vielen kurzen Läufen, bessert Beinahe-Lösungen nach
     (örtliche Suche, memetisch) und wählt möglichst verschiedene aus (Maximin). L-förmige Räume (wählbar je Raum, Regler lform):
     ein Raum aus zwei Rechtecken (Hauptteil + Schenkel), eine innere Feder hält sie an einer Ecke bündig zusammen.
   Ein Schritt = eine Generation (REvo.Run). */
(function (wurzel, fabrik) {
  const M = fabrik();
  if (typeof module === "object" && module.exports) module.exports = M;
  else wurzel.Modell = M;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  /** Zeichenfläche pictureBox1 (Form1.Designer.cs: 500 × 430) = Umgebungsrechteck REvo.Canvas */
  let BREITE = 500, HOEHE = 430;                                       // neu (23.11.2026): je Programm einstellbar (setzeFeld), Voreinstellung wie im Original
  /* Neu (27.11.2026, KREMLAS-Test der Grundrisssammlung), alles nur wirksam, wenn das Programm es angibt bzw. der Parameter gesetzt ist:
     UMRISS   Feld als Vieleck (feld.umriss, px; rechtwinklig oder mit schrägen Kanten), HINDERNIS: Rechtecke der Zellen ganz außerhalb
     FASSADE  Kanten des Umrisses mit der Art "fassade" (feld.kanten) als Strecken [ax, ay, bx, by] in px
     EINGANG  Vorraum vor der Wohnungstür (feld.eingang, Rechteck außerhalb des Umrisses) = Nachbar −1
     WAND     Wandstärke in px (feld.wand): Raum im Modell = Fläche + halbe Wand ringsum
     FUNKTION Parameter „funktion“: Räume mit opt.fassade an der Fassade als Kriterium in f3 und in der Gültigkeit (gemessen wird immer)
     DREH90   Parameter „dreh90“: Ähnlichkeit auch in 90° gedrehter Lage, wenn das Feld annähernd quadratisch ist
     KNAPP    Parameter „knapp“: Flächenausgleich auch für Wohnungen (nicht nur Häuser), wenn nur Fläche oder Breite fehlen
     ANSCHLUSS (28.11.2026, Versuch 6 verschachtelte Packung) weitere Vorräume außerhalb des Umrisses (feld.anschluesse, Rechtecke in m)
              = Nachbarn −2, −3, … (Anschluss j ist Nachbar −2 − j); wie der Eingang, für Teilfelder einer verschachtelten Packung */
  let UMRISS = null, HINDERNIS = [], HINDERNIS_R = [], KANTEN_U = [], SCHRAEG_U = [], FASSADE = [], EINGANG = null, ANSCHLUSS = [], WAND = 0, FUNKTION = false, DREH90 = false, KNAPP = false;
  /* Neu (16.12.2026, Reinhard König, Grundrissstudie): zwei Regeln, nur wirksam mit ihrem Parameter (ohne: alles wie bisher)
     AUSSENLAGE Parameter „aussenlage“ (Anteil, 0 = aus; 0,8 empfohlen): jeder Außenraum (opt.aussen, z. B. Balkon) liegt mit seiner
              Längsseite an der Fassade – Berührung mit Kanten der Art "fassade" ≥ Anteil · längere Seite seines umschließenden Rechtecks
     SCHMAL   Parameter „schmal“: Räume mit am Umriss beschnittenen Teilen (poly) messen ihre Breite an der beschnittenen Form, nicht am
              Rechteck (sonst bleibt ein schmaler Arm neben einer Ecke des Umrisses unbemerkt); erlaubt ist so viel schmale Fläche wie
              im Vorbild desselben Raums (höchstens Original) */
  let AUSSENLAGE = 0, SCHMAL = false;
  /* Regeln n2 (neu, 18.12.2026, nach dem Vergleich A1 der Grundrissstudie): Parameter „n2“ (nur mit ihm wirksam, sonst alles wie n).
     ZEIT     die Suche hält ihre Frist (Option bis von sucheNeu, ms wie Date.now()) auch innerhalb einer Generation ein: Nachbessern,
              Wände verschieben und Flächenausgleich am Ende eines Laufs brechen ab, wenn die Frist erreicht ist. In A1 überzog die
              Suche mit Regeln n bei 707 von 739 Läufen ihr Budget, weil ein einziger Schritt (2.400 Reparaturversuche, jede mit der
              Rasterprüfung schmaler Arme) über 100 s dauern konnte.
     CACHE    schmalFlaeche merkt sich ihr Ergebnis je Form (gleiches Ergebnis, nur schneller; in der Reparatur ändern sich je Versuch
              nur ein oder zwei Räume). */
  let N2 = false, FRIST = Infinity, LETZTE_ABLEHNUNG = null;
  const fristUm = () => FRIST !== Infinity && Date.now() >= FRIST;
  let FASSADE_M = 1.1;                                                 // gemeinsame Kante mit der Fassade für ein Fenster (wie die Tür: 0,9 + 0,2 m); Parameter fassadeM (Grundrissstudie B3b/B3c: 0,9 m)

  /** Fassungen: Ablauf (RunAdjust oder RunTopo) und Voreinstellungen der Regler.
      einpassung: Stand des Programms (REvo.Run → RunAdjust; Form1.Designer.cs: Rooms 25, Population 1, Pressure 2,
                  Cross-Rate 75 %, repel/proport. Force 25 %, Rate 100 %, Rooms Overlap 50, spring Damp 50 %).
      kollision:  Kollisionserkennung allein (Buch Abschn. 5.1.1): μ = 1, Druck 1 → kein Kind wird erzeugt, nur der Elter
                  „entwickelt“ sich; α = 0,1, ρG = 0,5, β = 0,5, ρL = 1, zehn Räume.
      topologie:  RunTopo + NextGenerationProportionate mit Sterntopologie (SetNeighbours), acht Räume (rB_8Rooms),
                  μ = 10 wie die einfache MOES im Buch (Abschn. 5.2.3).
      gang:       wie topologie mit dem Testszenario (SetSzenario): ein Gang, drei Wohnungen zu je fünf Räumen (16 Räume).
      federRunden: wie oft je Kind Federn und Kollisionserkennung abwechseln (Original: zweimal Federn; neu einstellbar,
                  Voreinstellung nach Messung: 10 bei Topologie und Gang, 5 im Grundriss bei 100 % Belegung).
      grundriss6/8/10: Grundriss-Generator mit Raumprogramm (8 und 10 Räume nach dem Buch, 6 Räume angenommen, Voreinstellung der App).
      mindest:    neu (23.11.2026) – Mindestbreiten je Raum im Erbgut, Plan-Bewertung f3 statt f2 in der Selektion, Belegung 96 %
                  (Spielraum, damit nach dem Aufteilen kleiner Überlappungen jeder Raum seine Fläche behält); aus = Stand wie im Buch
                  (dann mit Belegung 100 %). */
  const FASSUNGEN = {
    einpassung: { ablauf: "einpassung", topologie: "stern", belegung: 0.75, minSeite: 0.75, grundrissTopo: "stern", raeume: 25, mu: 1, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 2, mindest: false, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    kollision:  { ablauf: "einpassung", topologie: "stern", belegung: 0.75, minSeite: 0.75, grundrissTopo: "stern", raeume: 10, mu: 1, druck: 1, plus: true, elite: false, kreuzung: false, kreuzRate: 0.75,
                  repForce: 0.5, repRate: 1, propForce: 0.1, propRate: 0.5, daempfung: 0.5, rlap: 50, federRunden: 2, mindest: false, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    topologie:  { ablauf: "topologie", topologie: "stern", belegung: 0.75, minSeite: 0.75, grundrissTopo: "stern", raeume: 8, mu: 10, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 10, mindest: false, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    gang:       { ablauf: "topologie", topologie: "gang", belegung: 0.75, minSeite: 0.75, grundrissTopo: "stern", raeume: 16, mu: 10, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 10, mindest: false, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    grundriss6: { ablauf: "topologie", topologie: "programm", programm: "sechs", belegung: 0.96, minSeite: 0.4, grundrissTopo: "wohnung", raeume: 6, mu: 20, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 5, mindest: true, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    grundriss8: { ablauf: "topologie", topologie: "programm", programm: "acht", belegung: 0.96, minSeite: 0.4, grundrissTopo: "wohnung", raeume: 8, mu: 20, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 5, mindest: true, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false },
    grundriss10:{ ablauf: "topologie", topologie: "programm", programm: "zehn", belegung: 0.96, minSeite: 0.4, grundrissTopo: "wohnung", raeume: 10, mu: 20, druck: 2, plus: true, elite: false, kreuzung: true, kreuzRate: 0.75,
                  repForce: 0.25, repRate: 1, propForce: 0.25, propRate: 1, daempfung: 0.5, rlap: 50, federRunden: 5, mindest: true, lform: 0, naehe: 0, starr: false, cluster: 0, wand: false, taschen: false }
  };

  /** Maßstab der Grundrisse: 50 px = 1 m. Das Feld 500 × 430 ist also 10 × 8,6 m = 86 m² – genau die Summe der Raumprogramme
      (REvo.GrowPolys, auskommentiert: „1000 x 860 Pixel => 500 x 430“, total = 86). */
  let PX_M = 50;

  /** Raumprogramme für den Grundriss-Generator: Flächen aus REvo.GrowPolys (auskommentiert, je 86 m²) = Buch Tab. 8 und 9
      (Szenarien nach Flemming et al. 1992). Nachbarschaften wie im Buch (Kap. 9.1): Sterntopologie, alle Räume grenzen an den
      Flur (grundrissTopo "stern"). Voreinstellung (Reinhard 23.11.2026) ist "wohnung": hier angenommene Nachbarschaften einer Wohnung: Flur (hall) liegt an der Außenwand (Eingang, Nachbar −1)
      und erschließt Wohnen, Schlafräume und Bad,
      Wohnen grenzt an Hof und Küche (bzw. Essen, Essen an Küche), das zweite Bad gehört zum Elternschlafzimmer.
      Je Raum: [Name, name, Fläche m², Mindestbreite m]. Mindestbreiten (neu, 23.11.2026) sind Annahmen, keine Norm: Flur 1,20 m nach
      DIN 18040-2 (barrierefreie Wohnungen); die übrigen nach üblichen Möblierungen (Wohnen 3,00, Eltern 2,80, Zimmer und Essen 2,40,
      Küche 1,80, Bad 1,60, Bad 2 1,40, Hof 2,50 m). Eine geltende Norm mit Mindestbreiten je Raumart gibt es nicht (DIN 18011 zurückgezogen).
      sechs: angenommenes Programm mit sechs Räumen (Reinhard 23.11.2026), gleiche 86 m² wie das Buch, ohne Hof. */
  const PROGRAMME = {
    sechs: {
      raeume: [["Flur", "Hall", 10, 1.2], ["Wohnen", "Living", 28, 3.0], ["Küche", "Kitchen", 10, 1.8], ["Eltern", "Master bedroom", 16, 2.8],
               ["Zimmer", "Bedroom", 14, 2.4], ["Bad", "Bathroom", 8, 1.6]],
      paare: [[0, -1], [0, 1], [0, 3], [0, 4], [0, 5], [1, 2]] },
    acht: {
      raeume: [["Flur", "Hall", 10, 1.2], ["Hof", "Court", 7, 2.5], ["Wohnen", "Living", 22, 3.0], ["Eltern", "Master bedroom", 14, 2.8],
               ["Zimmer 1", "Bedroom 1", 10, 2.4], ["Zimmer 2", "Bedroom 2", 10, 2.4], ["Küche", "Kitchen", 8, 1.8], ["Bad", "Bathroom", 5, 1.6]],
      paare: [[0, -1], [0, 2], [0, 3], [0, 4], [0, 5], [0, 7], [2, 1], [2, 6]] },
    zehn: {
      raeume: [["Flur", "Hall", 10, 1.2], ["Hof", "Court", 7, 2.5], ["Wohnen", "Living", 12, 3.0], ["Eltern", "Master bedroom", 12, 2.8],
               ["Zimmer 1", "Bedroom 1", 10, 2.4], ["Zimmer 2", "Bedroom 2", 8, 2.4], ["Küche", "Kitchen", 8, 1.8], ["Bad", "Bathroom", 5, 1.6],
               ["Bad 2", "Bathroom 2", 4, 1.4], ["Essen", "Dining", 10, 2.4]],
      paare: [[0, -1], [0, 2], [0, 3], [0, 4], [0, 5], [0, 7], [2, 1], [2, 9], [9, 6], [3, 8]] }
  };
  const REGLER = ["belegung", "minSeite", "grundrissTopo", "raeume", "mu", "druck", "plus", "elite", "kreuzung", "kreuzRate", "repForce", "repRate", "propForce", "propRate", "daempfung", "rlap", "federRunden", "mindest", "lform", "naehe", "starr", "cluster", "wand", "taschen"];

  function pick(o, ks) { const r = {}; ks.forEach(k => { r[k] = o[k]; }); return r; }

  /** Voreinstellungen: Grundriss mit sechs Räumen als abgeleiteter Plan (Wunsch Reinhard 23.11.2026); Stand des Programms ist „einpassung“ */
  const STANDARD = Object.assign({ fassung: "grundriss6", topo: false, plan: true, nummern: false, verlauf: true }, pick(FASSUNGEN.grundriss6, REGLER));

  /** Math.Round(decimal) bzw. Math.Round(double) in C#: bei genau .5 zur geraden Zahl */
  function rundeBank(x) {
    const f = Math.floor(x), r = x - f;
    if (Math.abs(r - 0.5) < 1e-9) return f % 2 === 0 ? f : f + 1;
    return r < 0.5 ? f : f + 1;
  }

  /** Normalverteilte Zufallszahl N(0, σ) (Box-Muller). Im Original Troschuetz NormalDistribution (μ = 1) mit „NextDouble() − 1“. */
  function normal(zufall, sigma) {
    let u = 0; while (u === 0) u = zufall();
    return sigma * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * zufall());
  }

  /* ---------------------------------------------------------------- Räume (Gene) */
  /** Gen: Raumnummer id, Mittelpunkt (x, y), Breite w, Höhe h, Fläche a (bleibt fest), Geschwindigkeit (vx, vy) für die Federn */
  /** mb: Mindestbreite in px (neu, nur mit Mindestmaßen; 0 = keine); r: Raum, zu dem das Gen gehört (sonst id; beim Schenkel
      eines L-förmigen Raums dessen Raumnummer) */
  const gen = (id, x, y, w, h, a, ms, mb, r) => ({ id, x, y, w, h, a: a == null ? w * h : a, vx: 0, vy: 0, ms: ms || 0.75, mb: mb || 0, r: r == null ? id : r });
  const kopieGen = g => ({ id: g.id, x: g.x, y: g.y, w: g.w, h: g.h, a: g.a, vx: 0, vy: 0, ms: g.ms, mb: g.mb, r: g.r, bd: g.bd, an: g.an, tr: g.tr, zg: g.zg, zh: g.zh, fp: g.fp });
  const kopie = ind => { const k = { g: ind.g.map(kopieGen), fo: ind.fo, fd: ind.fd, f3: ind.f3 }; if (ind.og) { k.og = kopie(ind.og); k.og.fest = ind.og.fest; k.f3e = ind.f3e; } return k; };   // Haus: das OG reist mit
  const links = g => g.x - g.w / 2, oben = g => g.y - g.h / 2, rechts = g => g.x + g.w / 2, unten = g => g.y + g.h / 2;

  /** Kollision zweier achsparalleler Rechtecke nach dem Separating Axis Theorem (Collision.PolygonCollision, Verfahren nach Cozic).
      null, wenn eine Achse sie trennt (Abstand > 0); sonst der kleinste Verschiebungsvektor für A (weg von B).
      Berühren zählt als Kollision mit Vektor 0. Geprüft werden die Achsen in der Reihenfolge der Kanten von A:
      (0,1), (−1,0), (0,−1), (1,0) – bei gleicher Eindringtiefe gewinnt die erste, also y vor x. */
  function kollision(A, B) {
    const aL = links(A), aR = rechts(A), aO = oben(A), aU = unten(A), bL = links(B), bR = rechts(B), bO = oben(B), bU = unten(B);
    const abst = (minA, maxA, minB, maxB) => minA < minB ? minB - maxA : minA - maxB;     // IntervalDistance, negativ bei Überlappung
    if (abst(aL, aR, bL, bR) > 0 || abst(aO, aU, bO, bU) > 0) return null;
    // Projektion auf die vier Achsen; auf den negativen Achsen sind die Intervalle gespiegelt
    const achsen = [[0, 1, Math.abs(abst(aO, aU, bO, bU))], [-1, 0, Math.abs(abst(-aR, -aL, -bR, -bL))],
                    [0, -1, Math.abs(abst(-aU, -aO, -bU, -bO))], [1, 0, Math.abs(abst(aL, aR, bL, bR))]];
    let best = achsen[0];
    for (let k = 1; k < 4; k++) if (achsen[k][2] < best[2]) best = achsen[k];
    let ax = best[0], ay = best[1];
    if ((A.x - B.x) * ax + (A.y - B.y) * ay < 0) { ax = -ax; ay = -ay; }
    return { x: ax * best[2] + 0, y: ay * best[2] + 0 };
  }

  /** Schnittrechteck (RectangleF.Intersect; leer → null) */
  function schnittRechteck(A, B) {
    const x1 = Math.max(links(A), links(B)), x2 = Math.min(rechts(A), rechts(B));
    const y1 = Math.max(oben(A), oben(B)), y2 = Math.min(unten(A), unten(B));
    return x2 > x1 && y2 > y1 ? { x1, y1, x2, y2, w: x2 - x1, h: y2 - y1 } : null;
  }
  const schnitt = (A, B) => { const r = schnittRechteck(A, B); return r ? r.w * r.h : 0; };
  const FELD = { x: BREITE / 2, y: HOEHE / 2, w: BREITE, h: HOEHE };   // folgt setzeFeld (behoben 24.11.2026: vorher fest 500 × 430)

  /* ---------------------------------------------------------------- Feld als Vieleck (neu, 27.11.2026) */
  /** Vieleck P ([[x, y]]) auf das Rechteck [x1, x2] × [y1, y2] beschneiden (Sutherland–Hodgman; P darf nicht konvex sein,
      die Fläche des Ergebnisses stimmt dann trotzdem) */
  function klippe(P, x1, y1, x2, y2) {
    let out = P;
    for (let s = 0; s < 4 && out.length; s++) {
      const ax = s < 2 ? 0 : 1, g = s === 0 ? x1 : s === 1 ? x2 : s === 2 ? y1 : y2, unten = s === 0 || s === 2;   // Halbebene p[ax] ≥ g bzw. ≤ g
      const inp = out, n = inp.length; out = [];
      for (let i = 0; i < n; i++) {
        const a = inp[(i + n - 1) % n], b = inp[i], ia = unten ? a[ax] >= g : a[ax] <= g, ib = unten ? b[ax] >= g : b[ax] <= g;
        if (ia !== ib) { const t = (g - a[ax]) / (b[ax] - a[ax]), q = [0, 0]; q[ax] = g; q[1 - ax] = a[1 - ax] + t * (b[1 - ax] - a[1 - ax]); out.push(q); }
        if (ib) out.push(b);
      }
    }
    return out;
  }
  /** Fläche eines Vielecks (Gaußsche Trapezformel) */
  function vielFlaeche(P) { let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1]; } return Math.abs(s) / 2; }
  /** Fläche eines Rechtecks innerhalb des Felds (Umriss bzw. Umgebungsrechteck) */
  const imFeld = (x1, y1, x2, y2) => UMRISS ? vielFlaeche(klippe(UMRISS, x1, y1, x2, y2)) : Math.max(0, Math.min(x2, BREITE) - Math.max(x1, 0)) * Math.max(0, Math.min(y2, HOEHE) - Math.max(y1, 0));
  /** Länge der Strecke s = [ax, ay, bx, by] innerhalb des Rechtecks (Liang–Barsky) */
  function streckeIn(s, x1, y1, x2, y2) {
    const t = streckeT(s, x1, y1, x2, y2);
    return t ? (t[1] - t[0]) * Math.hypot(s[2] - s[0], s[3] - s[1]) : 0;
  }
  /** Abschnitt [t0, t1] (0…1) der Strecke s im Rechteck oder null (Liang–Barsky; neu 16.12.2026 aus streckeIn herausgelöst) */
  function streckeT(s, x1, y1, x2, y2) {
    const dx = s[2] - s[0], dy = s[3] - s[1]; let t0 = 0, t1 = 1;
    for (const [p, q] of [[-dx, s[0] - x1], [dx, x2 - s[0]], [-dy, s[1] - y1], [dy, y2 - s[1]]]) {
      if (Math.abs(p) < 1e-12) { if (q < 0) return null; continue; }
      const t = q / p; if (p < 0) { if (t > t1) return null; if (t > t0) t0 = t; } else { if (t < t0) return null; if (t < t1) t1 = t; }
    }
    return [t0, t1];
  }
  /** Abstand der Strecke s zum Rechteck A (0, wenn sie es schneidet) */
  function streckeAbstand(s, A) {
    if (streckeIn(s, A.x1, A.y1, A.x2, A.y2) > 0) return 0;
    const pr = (px, py) => Math.hypot(Math.max(A.x1 - px, 0, px - A.x2), Math.max(A.y1 - py, 0, py - A.y2));
    const ps = (px, py) => { const dx = s[2] - s[0], dy = s[3] - s[1], l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, ((px - s[0]) * dx + (py - s[1]) * dy) / l)) : 0; return Math.hypot(px - s[0] - t * dx, py - s[1] - t * dy); };
    return Math.min(pr(s[0], s[1]), pr(s[2], s[3]), ps(A.x1, A.y1), ps(A.x2, A.y1), ps(A.x1, A.y2), ps(A.x2, A.y2));
  }
  /** Umriss, Hindernisse und Fassade eines Felds in px (je Feld einmal berechnet). Hindernisse: Zellen von 0,1 m, die ganz außerhalb
      des Umrisses liegen, zeilenweise zu Streifen und gleiche Streifen untereinander zu Rechtecken zusammengefasst – an schrägen Kanten
      bleibt so ein Rest innerhalb der Zellen frei, die Räume wachsen bis über die Kante und werden im Plan an ihr beschnitten. */
  const FELD_CACHE = new WeakMap();
  function feldVieleck(f) {
    const c0 = FELD_CACHE.get(f); if (c0 && c0.k === PX_M) return c0;
    const k = PX_M, U = f.umriss.map(([x, y]) => [x * k, y * k]), z = 0.1 * k;
    // Zellgrenzen: Raster 0,1 m; neu (Grundrissstudie Runde 1, 5.12.2026, Schalter feld.hindernisGenau): dazu die Koordinaten der
    // Umrisspunkte, und die Rasterlinien nur dort, wo eine schräge Kante liegt – so enden die Hindernisse genau an achsparallelen
    // Umrisskanten statt am nächsten Rasterpunkt (sonst rückten Räume am Umriss bis 0,1 m auseinander)
    let gx, gy;
    if (f.hindernisGenau) {
      const sx = new Set([0, BREITE]), sy = new Set([0, HOEHE]);
      U.forEach((a, i) => { const b = U[(i + 1) % U.length]; sx.add(Math.min(BREITE, Math.max(0, a[0]))); sy.add(Math.min(HOEHE, Math.max(0, a[1])));
        const w = Math.atan2(Math.abs(b[1] - a[1]), Math.abs(b[0] - a[0])) * 180 / Math.PI;
        if (w > 2 && w < 88) { for (let x = Math.ceil(Math.min(a[0], b[0]) / z) * z; x < Math.max(a[0], b[0]); x += z) sx.add(x); for (let y = Math.ceil(Math.min(a[1], b[1]) / z) * z; y < Math.max(a[1], b[1]); y += z) sy.add(y); } });
      const dicht = v => { const a = [...v].sort((p, q) => p - q), o = [a[0]]; for (const x of a) if (x - o[o.length - 1] > 1e-6) o.push(x); return o; };
      const a = dicht(sx), b = dicht(sy);
      gx = a.slice(1).map((x, i) => [a[i], x]); gy = b.slice(1).map((y, j) => [b[j], y]);
    } else {                                                                 // wie bisher (dieselbe Rechnung, bitgleich)
      const nx = Math.ceil(BREITE / z - 1e-9), ny = Math.ceil(HOEHE / z - 1e-9);
      gx = Array.from({ length: nx }, (_, i) => [i * z, Math.min(BREITE, (i + 1) * z)]); gy = Array.from({ length: ny }, (_, j) => [j * z, Math.min(HOEHE, j * z + z)]);
    }
    const nx = gx.length, ny = gy.length;
    const H = [], offen = new Map();
    for (let j = 0; j < ny; j++) {
      const [y1, y2] = gy[j], laeufe = [];
      const aus = i => vielFlaeche(klippe(U, gx[i][0], y1, gx[i][1], y2)) < 1e-6 * (f.hindernisGenau ? (gx[i][1] - gx[i][0]) * (y2 - y1) : z * z);
      for (let i = 0; i < nx; i++) { if (!aus(i)) continue; let i2 = i; while (i2 + 1 < nx && aus(i2 + 1)) i2++; laeufe.push(i + "-" + i2); i = i2; }
      const neu = new Map();
      for (const l of laeufe) { const r = offen.get(l); if (r) { r[3] = y2; neu.set(l, r); } else { const [a, b] = l.split("-").map(Number); neu.set(l, [gx[a][0], y1, gx[b][1], y2]); } }
      for (const [l, r] of offen) if (!neu.has(l)) H.push(r);
      offen.clear(); for (const [l, r] of neu) offen.set(l, r);
    }
    for (const r of offen.values()) H.push(r);
    const F = [];
    (f.kanten || []).forEach((art, i) => { if (art !== "fassade") return; const a = U[i], b = U[(i + 1) % U.length]; F.push([a[0], a[1], b[0], b[1]]); });
    const kanten = U.map((a, i) => [a[0], a[1], U[(i + 1) % U.length][0], U[(i + 1) % U.length][1]]);
    const schraeg = kanten.filter(e => { const w = Math.atan2(Math.abs(e[3] - e[1]), Math.abs(e[2] - e[0])) * 180 / Math.PI; return w > 2 && w < 88; });
    const c = { k, U, H: H.map(([x1, y1, x2, y2]) => gen(-2, (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1)), F, kanten, schraeg };
    FELD_CACHE.set(f, c);
    return c;
  }

  /** Fitness f1 = Sg (RChromosome.Overlap): Summe der paarweisen Schnittflächen plus die Flächenanteile außerhalb des Umgebungsrechtecks
      (neu: mit Umriss außerhalb des Umrisses) */
  function ueberlappung(ind) {
    const G = ind.g, n = G.length; let s = 0;
    for (let i = 0; i < n; i++) {
      for (let k = i + 1; k < n; k++) s += schnitt(G[i], G[k]);
      s += G[i].w * G[i].h - (UMRISS ? imFeld(links(G[i]), oben(G[i]), rechts(G[i]), unten(G[i])) : schnitt(G[i], FELD));
    }
    return s;
  }

  /** Breite setzen und Höhe aus der Fläche ableiten (RGen.CheckWidtHeight): kürzeste Seite ≥ 0,75·√Fläche, höchstens Feldbreite/-höhe;
      mit Mindestmaßen zusätzlich ≥ Mindestbreite des Raums */
  function setzeBreite(g, w) {
    const min = Math.max(Math.sqrt(g.a) * (g.ms || 0.75), g.mb || 0);  // Mindestseite (Original fest 0,75 · √Fläche)
    if (w < min) w = min; else if (w > BREITE) w = BREITE;
    let h = g.a / w;
    if (h < min) { h = min; w = g.a / h; }
    if (h > HOEHE) { h = HOEHE; w = g.a / h; }
    g.w = w; g.h = h;
  }

  /** Breite variieren mit fester Untergrenze 50 (RChromosome.VarySize/VarySizeFull); mit Mindestmaßen die Mindestbreite, wenn größer */
  function setzeBreite50(g, w) {
    const min = Math.max(50, g.mb || 0);
    if (w < min) w = min; else if (w > BREITE) w = BREITE;
    g.h = g.a / w; g.w = w;
    if (g.h < min) { g.h = min; g.w = g.a / g.h; }
    if (g.h > HOEHE) { g.h = HOEHE; g.w = g.a / g.h; }
  }

  /* ---------------------------------------------------------------- Kollisionserkennung (DevelopIndividual) */
  /** Rand (RChromosome.CheckBorder): Eckpunkte in der Reihenfolge links oben, rechts oben, rechts unten, links unten;
      ragt einer hinaus, wird der Raum um genau diesen Betrag zurückgeschoben. Gesperrte (gezogene) Räume bleiben. */
  function pruefeRand(ind, gesperrt) {
    const rand = g => {
      for (let j = 0; j < 4; j++) {
        const px = j === 0 || j === 3 ? links(g) : rechts(g), py = j < 2 ? oben(g) : unten(g);
        if (px < 0) g.x += -px; else if (px > BREITE) g.x += BREITE - px;
        if (py < 0) g.y += -py; else if (py > HOEHE) g.y += HOEHE - py;
      }
    };
    for (const g of ind.g) {
      if (g.id === gesperrt) continue;
      g.vx = 0; g.vy = 0;
      rand(g);
      if (HINDERNIS.length) {                                             // neu (Umriss): aus den Flächen außerhalb des Umrisses schieben
        for (let runde = 0; runde < 2; runde++) for (let j = 0; j < HINDERNIS.length; j++) {
          const o = HINDERNIS_R[j]; if (rechts(g) <= o.x1 || links(g) >= o.x2 || unten(g) <= o.y1 || oben(g) >= o.y2) continue;   // berührt oder getrennt: kein Schub
          const r = kollision(g, HINDERNIS[j]); if (r) { g.x += r.x; g.y += r.y; }
        }
        rand(g);
      }
    }
  }

  /** Proportionsänderung (RChromosome.ChangeProportion/VaryOnesSize): für jedes kollidierende Paar wird mit Wahrscheinlichkeit
      rate je Raum die Breite um |Abprallvektor · force| verringert, wenn die Mittelpunkte waagerecht weiter auseinander liegen
      als senkrecht, sonst vergrößert; die Höhe folgt aus der Fläche. */
  function proportion(ind, force, rate, zufall, gesperrt) {
    const G = ind.g, n = G.length;
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const A = G[i], B = G[j], r = kollision(A, B);
      if (!r) continue;
      const mag = Math.hypot(r.x, r.y) * force, mx = Math.abs(B.x - A.x), my = Math.abs(B.y - A.y);
      for (const g of [A, B]) {
        if (g.id === gesperrt) continue;
        if (zufall() < rate) setzeBreite(g, mx > my ? g.w - mag : g.w + mag);
      }
    }
  }

  /** Abstoßen (RChromosome.RepelPolys): je Raum i mit Wahrscheinlichkeit rate gegen alle j > i; A wird um Abprallvektor · force
      verschoben, B um das Gegenteil (bei force 0,5 sind beide danach getrennt). */
  function abstossen(ind, force, rate, zufall, gesperrt) {
    const G = ind.g, n = G.length;
    for (let i = 0; i < n; i++) {
      if (!(zufall() < rate)) continue;
      const A = G[i];
      for (let j = i + 1; j < n; j++) {
        const B = G[j], r = kollision(A, B);
        if (!r) continue;
        const tx = r.x * force, ty = r.y * force;
        if (A.id !== gesperrt) { A.x += tx; A.y += ty; }
        if (B.id !== gesperrt) { B.x -= tx; B.y -= ty; }
      }
    }
  }

  /** REvo.DevelopIndividual: Rand, Proportionsänderung, Abstoßen */
  function entwickle(ind, zufall, gesperrt, propForce, propRate, repForce, repRate) {
    pruefeRand(ind, gesperrt);
    proportion(ind, propForce, propRate, zufall, gesperrt);
    if (repRate > 0) abstossen(ind, repForce, repRate, zufall, gesperrt);
  }

  /* ---------------------------------------------------------------- Mutation */
  /** Zufällige Verschiebung (RChromosome.MoveRandon): je Raum mit Wahrscheinlichkeit rate um (N(0,σ), N(0,σ)) */
  function verschiebe(ind, rate, sigma, zufall, gesperrt) {
    for (const g of ind.g) if (zufall() < rate && g.id !== gesperrt) { g.x += normal(zufall, sigma); g.y += normal(zufall, sigma); }
  }

  /** Proportion variieren (RChromosome.VarySize): σ = Sg / round(Fläche des Feldes / 180), selten (1 %) / 10 */
  function variiereGroesse(ind, rate, zufall, gesperrt) {
    for (const g of ind.g) {
      if (!(zufall() < rate)) continue;
      const teiler = zufall() < 0.01 ? rundeBank(HOEHE * BREITE / 10) : rundeBank(HOEHE * BREITE / 180);
      if (g.id !== gesperrt) setzeBreite50(g, g.w + normal(zufall, ind.fo / teiler));
    }
  }

  /** Proportion variieren mit festem σ (RChromosome.VarySizeFull(rate, sigma)) */
  function variiereGroesseVoll(ind, rate, sigma, zufall, gesperrt) {
    for (const g of ind.g) if (zufall() < rate && g.id !== gesperrt) setzeBreite50(g, g.w + normal(zufall, sigma));
  }

  /** Inversion (RChromosome.Inversion): mit Wahrscheinlichkeit rate wird ein Abschnitt der Genreihenfolge umgekehrt
      (ändert keine Geometrie, nur welche Räume bei der nächsten Kreuzung zusammen getauscht werden) */
  function inversion(ind, rate, zufall) {
    const n = ind.g.length;
    if (n < 2 || !(zufall() < rate)) return;
    const r1 = zufall.ganz(Math.max(0, n - 2)), r2 = r1 + zufall.ganz(n - r1 - 1) + 1;
    const teil = ind.g.slice(r1, r2 + 1).reverse();
    for (let i = r1; i <= r2; i++) ind.g[i] = teil[i - r1];
  }

  /* ---------------------------------------------------------------- Rekombination */
  /** Kreuzung (REvo.CrossoverTopo, „Partially Mapped Crossover“): zwei zufällige Eltern, Abschnitt [r1, r2] der Genliste wird
      getauscht, außerhalb behalten die Kinder ihre eigenen Gene, sofern deren Raumnummer noch frei ist; Lücken füllt die
      erste unbenutzte Raumnummer, mit dem Gen des eigenen Elters. Jede Raumnummer kommt im Kind genau einmal vor. */
  function kreuzung(eltern, zufall) {
    const n = eltern[0].g.length;
    const P = [eltern[zufall.ganz(eltern.length)], eltern[zufall.ganz(eltern.length)]];
    const r1 = zufall.ganz(Math.max(0, n - 1)), r2 = r1 + zufall.ganz(n - r1);
    const kind = [new Array(n).fill(null), new Array(n).fill(null)], frei = [P[0].g.map(g => g.id), P[1].g.map(g => g.id)];
    const nimm = (l, id) => { const k = l.indexOf(id); if (k >= 0) l.splice(k, 1); };
    for (let i = r1; i <= r2; i++) {                                // Mittelteil tauschen
      kind[0][i] = kopieGen(P[1].g[i]); nimm(frei[0], P[1].g[i].id);
      kind[1][i] = kopieGen(P[0].g[i]); nimm(frei[1], P[0].g[i].id);
    }
    for (let c = 0; c < 2; c++) {
      for (let i = 0; i < n; i++) {                                 // eigene Gene behalten, wo die Nummer noch frei ist
        if (i >= r1 && i <= r2) continue;
        const id = P[c].g[i].id;
        if (frei[c].includes(id)) { kind[c][i] = kopieGen(P[c].g[i]); nimm(frei[c], id); }
      }
      for (let i = 0; i < n; i++) {                                 // Lücken: erste noch freie Nummer, Gen des eigenen Elters
        if (kind[c][i]) continue;
        const g = P[c].g.find(q => q.id === frei[c][0]);
        kind[c][i] = kopieGen(g); nimm(frei[c], g.id);
      }
    }
    return kind.map((g, c) => ({ g, fo: P[c].fo, fd: P[c].fd }));
  }

  /* ---------------------------------------------------------------- Topologie */
  /** Nachbarschaften als Paare [Raum, Nachbar] wie RChromosome.SetNeighbours (Stern um Raum 0) bzw. SetSzenario
      (Gang 0 mit den Wohnungsfluren 1–3, an jedem vier Räume: 4–7, 8–11, 12–15) */
  function nachbarn(n, art) {
    const P = [];
    if (art === "gang") {
      for (let i = 1; i < 4; i++) if (i < n) P.push([0, i]);
      let c = 4;
      for (let i = 1; i < 4 && i < n; i++) { for (let j = c; j < c + 4; j++) if (j < n) P.push([i, j]); c += 4; }
    } else for (let i = 1; i < n; i++) P.push([0, i]);
    return P;
  }

  /** Kürzester Abstand der Umrisse zweier Rechtecke (Ring.Distance der LinearRings, NetTopologySuite):
      getrennt → Abstand der Rechtecke; Umrisse schneiden oder berühren sich → 0; liegt eines ganz im anderen → Abstand der Kanten */
  function ringAbstand(A, B) {
    const gx = Math.max(links(B) - rechts(A), links(A) - rechts(B)), gy = Math.max(oben(B) - unten(A), oben(A) - unten(B));
    if (gx > 0 || gy > 0) return Math.hypot(Math.max(gx, 0), Math.max(gy, 0));
    const innen = (I, O) => links(I) > links(O) && rechts(I) < rechts(O) && oben(I) > oben(O) && unten(I) < unten(O)
      ? Math.min(links(I) - links(O), rechts(O) - rechts(I), oben(I) - oben(O), unten(O) - unten(I)) : 0;
    return innen(A, B) || innen(B, A);
  }

  /** Fehlende Durchgangsbreite (RChromosome.AdditionalDist): rlap minus Summe der Überdeckungen der Projektionen in x und y,
      mit ganzzahligen Eckpunkten wie im Original (Vector → Point schneidet ab); nie negativ */
  function zusatzAbstand(A, B, rlap) {
    const t = Math.trunc, a = [t(links(A)), t(rechts(A)), t(oben(A)), t(unten(A))], b = [t(links(B)), t(rechts(B)), t(oben(B)), t(unten(B))];
    let innen = 0;
    const dx = a[0] < b[0] ? b[0] - a[1] : a[0] - b[1]; if (dx < 0) innen -= dx;
    const dy = a[2] < b[2] ? b[2] - a[3] : a[2] - b[3]; if (dy < 0) innen -= dy;
    return Math.max(0, rlap - innen);
  }

  /** Zuschlag für tiefe Überlappung zweier Nachbarn (RChromosome.AdditionalDistFromOverlap): kürzere Seite der Schnittfläche minus rlap, nie negativ */
  function zusatzUeberlappung(A, B, rlap) {
    const r = schnittRechteck(A, B), d = r ? Math.min(r.w, r.h) : 0;
    return d <= rlap ? 0 : d - rlap;
  }

  /** Distanzterm eines Nachbarpaars (Summand in RChromosome.Distances); 0 = Nachbarschaft erfüllt */
  function paarDistanz(A, B, rlap) {
    return Math.max(0, ringAbstand(A, B) + zusatzAbstand(A, B, rlap)) + zusatzUeberlappung(A, B, rlap);
  }

  /** Außenraum als Nachbar (Raumnummer −1, Eingang des Flurs): ein Streifen vor der Feldkante, die dem Raum A am nächsten liegt */
  function aussen(A) {
    if (EINGANG) return EINGANG;                                         // neu (Umriss): Vorraum vor der Wohnungstür
    const d = [links(A), BREITE - rechts(A), oben(A), HOEHE - unten(A)], k = d.indexOf(Math.min(...d)), T = 1000;
    return k === 0 ? gen(-1, -T / 2, HOEHE / 2, T, 3 * HOEHE) : k === 1 ? gen(-1, BREITE + T / 2, HOEHE / 2, T, 3 * HOEHE)
         : k === 2 ? gen(-1, BREITE / 2, -T / 2, 3 * BREITE, T) : gen(-1, BREITE / 2, HOEHE + T / 2, 3 * BREITE, T);
  }
  const finde = (ind, id, A) => id === -1 ? (A ? aussen(A) : null) : id <= -2 ? ANSCHLUSS[-2 - id] || null : ind.g.find(g => g.id === id);

  /** Fitness f2 (RChromosome.Distances): Summe der Distanzterme aller geforderten Nachbarschaften, gerundet */
  function distanzen(ind, paare, rlap) {
    let s = 0;
    for (const [a, b] of paare) { const A = finde(ind, a), B = A && finde(ind, b, A); if (A && B) s += paarDistanz(A, B, rlap); }
    return rundeBank(s);
  }

  /** Zahl der erfüllten Nachbarschaften (Distanzterm < 1: berühren sich mit Durchgangsbreite ≥ rlap, ohne tiefe Überlappung) */
  function erfuellt(ind, paare, rlap) {
    let k = 0;
    for (const [a, b] of paare) { const A = finde(ind, a), B = A && finde(ind, b, A); if (A && B && paarDistanz(A, B, rlap) < 1) k++; }
    return k;
  }

  /** Federvektor (RSpring.CalcSpringVector + AdditionalVector): Abstand der Rechtecke je Achse (vorzeichenbehaftet) plus ein
      Zuschlag für fehlende Durchgangsbreite. Im Original ist der Zuschlag immer positiv: Er schob Raum A stets nach rechts/unten
      und den Nachbarn nach links/oben, gleich wo der Nachbar lag – die Hälfte der Federn zog in die falsche Richtung.
      Hier zeigt er zum Nachbarn hin (behoben 22.11.2026). Außerdem wirkt er auch, wenn sich die Räume berühren oder nur
      leicht überlappen, dem Normalfall nach der Kollisionserkennung: Im Original fielen beide Fälle durch alle Abfragen
      (nur > 0 geprüft), die Feder war tot, obwohl die gemeinsame Kante kürzer als die Durchgangsbreite war. Jetzt gilt die
      kleinere Überdeckung als Berührrichtung und die größere als gemeinsame Kante (behoben 23.11.2026). */
  function federVektor(A, B, rlap) {
    const aL = links(A), aR = rechts(A), aO = oben(A), aU = unten(A), bL = links(B), bR = rechts(B), bO = oben(B), bU = unten(B);
    const x = aR < bL ? bL - aR : bR < aL ? -(aL - bR) : 0;
    const y = aU < bO ? bO - aU : bU < aO ? -(aO - bU) : 0;
    let ox = aL < bL ? bL - aR : aL - bR, oy = aO < bO ? bO - aU : aO - bU;   // negativ bei Überdeckung der Projektionen, 0 beim Berühren
    if (ox >= 0 && oy >= 0) { ox = rlap; oy = rlap; }                          // diagonal (auch Ecke an Ecke)
    else if (ox < 0 && (oy >= 0 || oy > ox)) { ox = -ox < rlap ? rlap + ox : 0; oy = 0; }   // gemeinsame Kante waagerecht
    else { oy = -oy < rlap ? rlap + oy : 0; ox = 0; }                          // gemeinsame Kante senkrecht
    const rx = B.x >= A.x ? 1 : -1, ry = B.y >= A.y ? 1 : -1;               // Richtung zum Nachbarn
    return { x: x + rx * ox, y: y + ry * oy };
  }

  /** Virtuelle Federn (RChromosome.RunSprings, RSpring.update): je Paar nur die größere Komponente, · 0,5 · (1 − Dämpfung),
      Raum + / Nachbar −; erst nach allen Federn werden die Räume bewegt (UpdatePos) */
  function federn(ind, paare, daempfung, rlap, gesperrt) {
    const k = 0.5 * (1 - daempfung);
    for (const [a, b] of paare) {
      const A = finde(ind, a), B = A && finde(ind, b, A);
      if (!A || !B) continue;
      const v = federVektor(A, B, rlap);
      if (Math.abs(v.x) > Math.abs(v.y)) v.y = 0; else v.x = 0;
      if (A.id !== gesperrt) { A.vx += v.x * k; A.vy += v.y * k; }
      if (B.id !== gesperrt) { B.vx -= v.x * k; B.vy -= v.y * k; }
    }
    for (const g of ind.g) { g.x += g.vx; g.y += g.vy; g.vx = 0; g.vy = 0; }
  }

  /* ---------------------------------------------------------------- Bewertung und Selektion */
  /** EvaluationOverlap/EvaluationDist: Sortierschlüssel wie FitOverl = 1/Sg (Sg ≥ 1), sonst 1 → Werte unter 1 gelten als gleich gut */
  const schluessel = v => Math.max(1, v);
  const sortiere = (L, feld) => L.sort((a, b) => schluessel(a[feld]) - schluessel(b[feld]));   // stabil
  const bewerte = ind => { ind.fo = ueberlappung(ind); return ind; };

  /** μ Individuen aus einer sortierten Liste; fehlen Kinder, wird von vorn wiederholt (das Original bricht dann ab) */
  function nimmBeste(L, mu) { const R = []; for (let i = 0; i < mu && L.length; i++) R.push(kopie(L[i % L.length])); return R; }

  /** Flächen der Räume: ohne Raumprogramm alle gleich, Belegung · (499 · 429) / n (GrowPolys, im Original fest 0,75);
      mit Raumprogramm m² · 2500 px² · Belegung (bei 100 % füllen die Räume das Feld genau) */
  function flaechen(n, belegung, programm) {
    if (programm && WAND) return PROGRAMME[programm].raeume.map(r => (Math.sqrt(r[2]) * PX_M + WAND) ** 2 * belegung);   // neu: Fläche + halbe Wand ringsum (als Quadrat gerechnet)
    if (programm) return PROGRAMME[programm].raeume.map(r => r[2] * PX_M * PX_M * belegung);
    return new Array(n).fill(((BREITE - 1) * (HOEHE - 1) / n) * belegung);
  }

  /** Startpopulation (REvo-Konstruktor, GrowPolys): Mittelpunkte zufällig im Feld, Flächen siehe flaechen();
      Breite √Fläche + Zufall −10 … 9 (höchstens Feldbreite / 2), Höhe aus der Fläche – je Individuum neu */
  /* ---------------------------------------------------------------- L-förmige Räume (neu, 23.11.2026) */
  /** Ein L-Raum besteht aus Hauptteil (Gen id = Raumnummer, 60 % der Fläche) und Schenkel (Gen id = Räume + k, r = Raumnummer, 40 %).
      Möglich nur mit Mindestmaßen und wenn die Fläche für zwei Teile reicht, die beide in jeder Richtung die Mindestbreite haben
      (Fläche ≥ 2,2 · Mindestbreite²). lform ist eine Bitmaske der Raumnummern (Bit i = Raum i darf L-förmig sein). */
  const L_ANTEIL = 0.6;
  /** Lichte Mindestbreite (m) des Teils k eines Raums: opt.mbTeile[k], sonst die des Raums (neu, 16.12.2026, Programm n: jeder Teil höchstens
      so breit wie dieser Teil im Original – eine kleine Nische eines Wohnraums bleibt so schmal, wie sie ist, der Hauptteil wird breiter) */
  const mbTeil = (P, r, k) => { const q = P[r], o = q[4] || {}; return o.mbTeile && k != null && o.mbTeile[k] != null ? o.mbTeile[k] : (q[3] || 0); };
  /** Nummer des Teils je Rechteck (Gen-Kennung → 0 Hauptteil, 1, 2 … in der Reihenfolge der Kennungen; Restflächen ohne) */
  function teilNummern(R) {
    const je = {}, out = new Map();
    for (const q of R) if (!q.zusatz) (je[q.r == null ? q.id : q.r] = je[q.r == null ? q.id : q.r] || []).push(q.id);
    for (const r in je) je[r].sort((a, b) => a - b).forEach((id, k) => out.set(id, k));
    return out;
  }
  function lMoeglich(programm, i) { const q = programm && PROGRAMME[programm].raeume[i]; return !!q && q[3] > 0 && q[2] >= 2.2 * q[3] * q[3]; }
  function lRaeume(programm, maske) {
    if (!programm || !maske) return [];
    return PROGRAMME[programm].raeume.map((_, i) => i).filter(i => Math.floor(maske / 2 ** i) % 2 === 1 && lMoeglich(programm, i));
  }
  /** Fläche zwischen Hauptteil und Schenkel verschieben (Mutation, Summe bleibt), jeder Teil behält mindestens 1,05 · Mindestbreite² */
  function variiereAnteil(ind, rate, zufall, gesperrt) {
    for (const S of ind.g) {
      if (S.r === S.id || !(zufall() < rate)) continue;
      const H = ind.g.find(g => g.id === S.r); if (!H || H.id === gesperrt || S.id === gesperrt) continue;
      const summe = H.a + S.a, min = 1.05 * S.mb * S.mb;
      H.a = Math.min(summe - min, Math.max(min, H.a + normal(zufall, 0.08 * summe))); S.a = summe - H.a;
      setzeBreite(H, H.w); setzeBreite(S, S.w);
    }
  }
  /** Innere Federn der L-Räume: [Hauptteil, Schenkel, Mindestbreite px] */
  const innere = ind => ind.g.filter(g => g.r !== g.id).map(g => [g.an == null ? g.r : g.an, g.id, g.mb]);   // Teil hängt an seinem Anker (sonst am Hauptteil)

  /** Teile je Raum: [Anteile …], erster = Hauptteil; vorgegeben im Programm (Vorbilder: Kreuz, T, I) oder L per lform (60/40, bündig) */
  function teileVon(programm, i, L) {
    const o = programm && PROGRAMME[programm].raeume[i][4];
    if (o && o.teile && o.teile.length > 1) return { anteile: o.teile, bd: !!o.buendig, anker: o.anker || null };
    if ((L || []).includes(i)) return { anteile: [L_ANTEIL, 1 - L_ANTEIL], bd: true };
    return { anteile: [1], bd: false };
  }
  /** Gene der Räume: [Gen, Raum, Fläche, bündig]; Hauptteile tragen die Raumnummer, weitere Teile fortlaufend ab n */
  function geneListe(n, A, programm, L) {
    // [Gen, Raum, Fläche, bündig, Anker-Gen, Teil]; Anker: Teil, an dem ein Teil hängt (Kette wie beim Flur bei Siza), sonst der Hauptteil;
    // Teil: Nummer des Teils im Raum (0 = Hauptteil; neu 16.12.2026 für opt.mbTeile)
    const T = [], weitere = [], je = [];
    for (let i = 0; i < n; i++) {
      const t = teileVon(programm, i, L);
      T.push([i, i, A[i] * t.anteile[0], false, null, 0]);
      je[i] = { ids: [i], anker: t.anker };
      t.anteile.slice(1).forEach((a, k) => { const w = [0, i, A[i] * a, t.bd, null, k + 1]; weitere.push(w); je[i].ids.push(w); });
    }
    weitere.forEach((w, k) => { w[0] = n + k; T.push(w); });
    for (const e of je) {
      const ids = e.ids.map(x => typeof x === "number" ? x : x[0]);
      e.ids.forEach((x, k) => { if (k && typeof x !== "number") x[4] = e.anker && e.anker[k] != null && e.anker[k] >= 0 ? ids[e.anker[k]] : ids[0]; });
    }
    return T;
  }
  /** Spiegelsymmetrie (neu, Vorbilder Palladio): Genpaare und Achsengene aus symmetrie {achse: [Räume], paare: [[Raum, Raum]]} */
  function symmetrieGene(programm, T) {
    const S = programm && PROGRAMME[programm].symmetrie; if (!S) return null;
    const teile = raum => T.filter(t => t[1] === raum).map(t => t[0]);
    return { achse: S.achse.flatMap(teile), paare: S.paare.flatMap(([a, b]) => { const A = teile(a), B = teile(b); return A.map((g, k) => [g, B[k]]); }) };
  }
  /** Raumtausch (neu, Mutation): zwei Räume ähnlicher Fläche (höchstens Faktor 1,6) tauschen ihre Mittelpunkte samt Teilen;
      mit Symmetrie tauschen Spiegelpaare mit Spiegelpaaren (beide Seiten) und Achsenräume mit Achsenräumen. */
  function tauscheRaeume(ind, sym, rate, zufall, gesperrt) {
    if (!(zufall() < rate)) return;
    const haupt = ind.g.filter(g => g.r === g.id && g.id !== gesperrt && !FEST.has(g.id));
    if (haupt.length < 2) return;
    const A = haupt[zufall.ganz(haupt.length)], kand = haupt.filter(g => g !== A && Math.max(g.a, A.a) / Math.min(g.a, A.a) <= 1.6);
    if (!kand.length) return;
    const B = kand[zufall.ganz(kand.length)];
    const partner = g => { if (!sym) return null; const q = sym.paare.find(([a, b]) => a === g.id || b === g.id); return q ? (q[0] === g.id ? q[1] : q[0]) : null; };
    const istAchse = g => !!sym && sym.achse.includes(g.id);
    if (sym && istAchse(A) !== istAchse(B)) return;
    const verschiebe = (g, dx, dy) => { for (const t of ind.g) if (t.r === g.id && t.id !== gesperrt) { t.x += dx; t.y += dy; } };
    const tausch = (X, Y) => { const dx = Y.x - X.x, dy = Y.y - X.y; verschiebe(X, dx, dy); verschiebe(Y, -dx, -dy); };
    tausch(A, B);
    const pA = partner(A), pB = partner(B);
    if (pA != null && pB != null && pA !== B.id) tausch(ind.g.find(g => g.id === pA), ind.g.find(g => g.id === pB));
  }

  /** Raumgruppe spiegeln (neu, Mutation; nach „Spaces Cluster Mirror“ in EPSAP, Rodrigues, Gaspar und Gomes 2013, hier vereinfacht
      nachgebaut): die geforderte Nachbarschaft mit der größten Distanz suchen; von ihren beiden Räumen den mit mehr Nachbarn samt seinen
      Nachbarn (ohne den Partner) am Mittelpunkt des Partners spiegeln, waagerecht oder senkrecht. Mit Symmetrie nur senkrecht
      (vorn/hinten), Paare danach symmetrisiert. Feste Räume bleiben. Regler „cluster“ = Rate je Kind (gemessen hilfreich: 2 %). */
  function clusterSpiegeln(ind, z, P, rlap, rate, zufall) {
    if (!(zufall() < rate)) return;
    const f = id => ind.g.find(q => q.id === id), grad = id => P.filter(([a, b]) => a === id || b === id).length;
    let schlecht = null, dmax = 0;
    for (const [a, b] of P) { if (b < 0) continue; const A = f(a), B = f(b); if (!A || !B) continue; const d = paarDistanz(A, B, rlap); if (d > dmax) { dmax = d; schlecht = [a, b]; } }
    if (!schlecht) return;
    const [a, b] = grad(schlecht[0]) >= grad(schlecht[1]) ? schlecht : [schlecht[1], schlecht[0]];
    const Bp = f(b), raeume = new Set([a, ...P.filter(([u, v]) => (u === a || v === a)).map(([u, v]) => (u === a ? v : u)).filter(x => x >= 0 && x !== b)]);
    const senkrecht = z.sym ? true : zufall() < 0.5;
    for (const g of ind.g) {
      if (!raeume.has(g.r) || FEST.has(g.id)) continue;
      if (senkrecht) g.y = 2 * Bp.y - g.y; else g.x = 2 * Bp.x - g.x;
    }
  }

  /** Treppe an den Zugang (neu, 25.11.2026, Mutation): die Treppe mit ihrer Zugangskante an einen erschließenden Nachbarraum legen
      (Antritt im EG, Austritt im OG); ist die Treppe fest (OG), rückt stattdessen der Nachbarraum samt Teilen vor die Zugangskante.
      Nutzt nur die Nachbarschaften und die Angabe der Treppe – generisch für jedes Programm mit Treppe. */
  function treppeZugang(ind, P, rate, zufall) {
    if (!(zufall() < rate)) return false;
    const S = ind.g.find(g => g.tr && g.zg); if (!S) return false;
    const id = S.id, raum = S.r, kante = S.zg;
    const nb = P.filter(q => q.includes(raum)).map(q => (q[0] === raum ? q[1] : q[0])).filter(r => r >= 0); if (!nb.length) return false;
    const r = nb[zufall.ganz(nb.length)], T = ind.g.filter(g => g.r === r), A = T[zufall.ganz(T.length)]; if (!A) return false;
    const quer = kante[0] === "y", spiel = (lo, hi, l) => hi - lo <= l ? (lo + hi) / 2 : lo + l / 2 + zufall() * (hi - lo - l);
    // Ziel: Mittelpunkt der Treppe, wenn sie an A liegt (Zugangskante zeigt zu A)
    let x, y;
    if (quer) { x = spiel(links(A), rechts(A), S.w); y = kante === "y0" ? unten(A) + S.h / 2 : oben(A) - S.h / 2; }
    else { y = spiel(oben(A), unten(A), S.h); x = kante === "x0" ? rechts(A) + S.w / 2 : links(A) - S.w / 2; }
    if (!FEST.has(id)) { S.x = Math.min(BREITE - S.w / 2, Math.max(S.w / 2, x)); S.y = Math.min(HOEHE - S.h / 2, Math.max(S.h / 2, y)); return true; }
    const dx = S.x - x, dy = S.y - y;                                     // Treppe fest: Nachbarraum verschieben
    for (const g of T) if (!FEST.has(g.id)) { g.x += dx; g.y += dy; }
    return true;
  }

  /** Feste Räume (neu, Vorbilder Siza: Treppe, Luftraum im Obergeschoss): Gene mit Zielrechteck in m aus dem Vorbild */
  let FEST = new Set();
  function festGene(programm, T) {
    const P = programm && PROGRAMME[programm]; if (!P || !P.vorbild) return null;
    const F = [];
    P.raeume.forEach((q, raum) => { if (!(q[4] && q[4].fest)) return; T.filter(t => t[1] === raum).forEach((t, k) => { const v = P.vorbild[raum][k]; if (v) F.push([t[0], ...v]); }); });
    return F.length ? F : null;
  }
  /** Feste Räume zurück an ihre Stelle (nach jeder Entwicklung, wie das Symmetrisieren); Fläche = Fläche im Vorbild */
  function fixiere(ind, fest) {
    if (!fest) return;
    for (const [id, x0, y0, x1, y1] of fest) {
      const g = ind.g.find(q => q.id === id); if (!g) continue;
      g.w = (x1 - x0) * PX_M; g.h = (y1 - y0) * PX_M; g.a = g.w * g.h; g.x = (x0 + x1) / 2 * PX_M; g.y = (y0 + y1) / 2 * PX_M;
    }
  }

  /** Starre Raumformen (neu, Vorbilder): ein zusammengesetzter Raum (Kreuz, T, I, Flur aus Teilen) behält Form und Maße des Vorbilds,
      frei ist nur seine Lage. Je Teil [Gen, Hauptteil-Gen, dx, dy, w, h] in m relativ zum Mittelpunkt des Hauptteils. */
  function starreFormen(programm, T) {
    const P = programm && PROGRAMME[programm]; if (!P || !P.vorbild) return null;
    const F = [];
    P.raeume.forEach((q, raum) => {
      const ids = T.filter(t => t[1] === raum).map(t => t[0]), V = P.vorbild[raum];
      if (ids.length < 2 || (q[4] && q[4].fest)) return;
      const m = V[0], mx = (m[0] + m[2]) / 2, my = (m[1] + m[3]) / 2;
      ids.forEach((id, k) => { const v = V[k]; F.push([id, ids[0], (v[0] + v[2]) / 2 - mx, (v[1] + v[3]) / 2 - my, v[2] - v[0], v[3] - v[1]]); });
    });
    return F.length ? F : null;
  }
  function formen(ind, starr) {
    if (!starr) return;
    const f = id => ind.g.find(q => q.id === id);
    for (const [id, haupt, dx, dy, w, h] of starr) {
      const g = f(id), H = f(haupt); if (!g || !H) continue;
      g.w = w * PX_M; g.h = h * PX_M; g.a = g.w * g.h;
      if (id !== haupt) { g.x = H.x + dx * PX_M; g.y = H.y + dy * PX_M; }
      if (g.tr) { g.x = Math.min(Math.max(g.x, g.w / 2), BREITE - g.w / 2); g.y = Math.min(Math.max(g.y, g.h / 2), HOEHE - g.h / 2); }   // Treppe (neu): ganz im Feld, sie wächst nicht
    }
  }

  /** Symmetrisieren: Paare auf ihre gemittelte, gespiegelte Lage und Proportion, Achsengene mittig */
  function symmetrisiere(ind, sym, gesperrt) {
    if (!sym) return;
    const f = id => ind.g.find(g => g.id === id);
    for (const [a, b] of sym.paare) {
      const A = f(a), B = f(b); if (!A || !B) continue;
      const x = A.id === gesperrt ? A.x : B.id === gesperrt ? BREITE - B.x : (A.x + BREITE - B.x) / 2, y = A.id === gesperrt ? A.y : B.id === gesperrt ? B.y : (A.y + B.y) / 2;
      const w = A.id === gesperrt ? A.w : B.id === gesperrt ? B.w : (A.w + B.w) / 2;
      setzeBreite(A, w); setzeBreite(B, w); A.x = x; A.y = y; B.x = BREITE - x; B.y = y;
    }
    for (const id of sym.achse) { const g = f(id); if (g) g.x = BREITE / 2; }
  }

  /** Treppe eines Raums (neu, 25.11.2026, Häuser Siza): {typ, antritt, austritt, halb} aus dem Programm; kante = Zugang im Geschoss:
      im EG der Antritt, im OG (Treppe fest) der Austritt */
  function treppeVon(programm, raum) {
    const q = PROGRAMME[programm] && PROGRAMME[programm].raeume[raum], o = q && q[4];
    if (!o || !o.treppe) return null;
    // U-Treppe: im EG zählt der Antrittslauf (Hälfte halb), im OG der Austrittslauf (die andere Hälfte)
    const andere = h => h && h[0] + (h[1] === "0" ? "1" : "0"), lauf = o.treppe.typ === "U" ? (o.fest ? andere(o.treppe.halb) : o.treppe.halb) : null;
    return Object.assign({}, o.treppe, { kante: o.fest ? o.treppe.austritt : o.treppe.antritt, lauf });
  }
  /** Treppen behalten ihre Maße aus dem Vorbild (Lauf und Breite), frei ist nur die Lage – wie eine starre Form mit einem Teil */
  function treppenFormen(programm, T) {
    const P = programm && PROGRAMME[programm]; if (!P || !P.vorbild) return [];
    const F = [];
    P.raeume.forEach((q, raum) => { if (!(q[4] && q[4].treppe)) return; const v = P.vorbild[raum][0], id = T.find(t => t[1] === raum)[0]; F.push([id, id, 0, 0, v[2] - v[0], v[3] - v[1]]); });
    return F;
  }
  /** Impfung (neu, 27.11.2026, Versuch 3 der Grundrisssammlung; Fallinjektion nach Louis & McDonnell 2004, IEEE TEC 8(4)):
      Lagen eines ähnlichen Falls als Startlage eines Individuums. fall[raum] = [[x0, y0, x1, y1] …] in m (Feld des Programms,
      Ursprung links oben) oder null (Raum ohne Partner: bleibt zufällig). Je Teil Mittelpunkt und Seitenverhältnis, die Fläche
      bleibt die des Programms; streuung (m): Verschiebung N(0, streuung) für alle Kopien außer der ersten eines Falls. */
  function impfe(G, fall, zufall, streuung) {
    for (let raum = 0; raum < fall.length; raum++) {
      const R = fall[raum]; if (!R || !R.length) continue;
      const gs = G.filter(g => g.r === raum);
      for (let j = 0; j < Math.min(gs.length, R.length); j++) {
        const [x0, y0, x1, y1] = R[j], g = gs[j];
        if (!(x1 > x0 && y1 > y0)) continue;
        const dx = streuung ? normal(zufall, streuung) : 0, dy = streuung ? normal(zufall, streuung) : 0;
        g.x = Math.min(BREITE, Math.max(0, ((x0 + x1) / 2 + dx) * PX_M)); g.y = Math.min(HOEHE, Math.max(0, ((y0 + y1) / 2 + dy) * PX_M));
        setzeBreite(g, Math.sqrt(g.a * (x1 - x0) / (y1 - y0)));
      }
    }
  }
  function startPopulation(mu, n, zufall, belegung, programm, minSeite, mindest, L, sym, fest, starr, impf) {
    const A = flaechen(n, belegung == null ? 0.75 : belegung, programm), P = [];
    const T = geneListe(n, A, programm, L);
    for (let k = 0; k < mu; k++) {
      const G = [];
      for (const [id, raum, a, bd, an, teil] of T) {
        const x = zufall.ganz(BREITE), y = zufall.ganz(HOEHE);
        let w = Math.sqrt(a) + zufall.ganz(20) - 10;
        if (w > Math.trunc(BREITE / 2)) w = Math.trunc(BREITE / 2);
        const mb = programm && mindest ? mbTeil(PROGRAMME[programm].raeume, raum, teil) * PX_M + (WAND && !(PROGRAMME[programm].raeume[raum][4] || {}).fest ? WAND : 0) : 0;
        const g = gen(id, x, y, w, a / w, a, minSeite, mb, raum);
        g.bd = !!bd; if (an != null) g.an = an;
        const tp = programm && treppeVon(programm, raum); if (tp) { g.tr = true; g.zg = tp.kante; if (tp.lauf) g.zh = tp.lauf; }
        if (programm && PROGRAMME[programm].raeume[raum][1] === "Open to sky" && PROGRAMME[programm].raeume[raum][4] && PROGRAMME[programm].raeume[raum][4].fest) g.fp = true;   // Luftraum über dem Hof: im Plan unantastbar   // Treppe (neu, Haus): feste Maße, Zugang an einer Kante                                                     // Teile: bündig (L) oder nicht (Kreuz, T, I)
        if (mb) setzeBreite(g, g.w);                                     // Mindestbreite gleich am Start
        G.push(g);
      }
      const nImpf = impf && impf.faelle && impf.faelle.length ? Math.min(mu, Math.max(1, Math.round((impf.anteil == null ? 0.3 : impf.anteil) * mu))) : 0;
      if (k < nImpf) impfe(G, impf.faelle[k % impf.faelle.length], zufall, k < impf.faelle.length ? 0 : (impf.streuung == null ? 0.3 : impf.streuung));
      const I = { g: G, fo: 0, fd: 0 };
      formen(I, starr); symmetrisiere(I, sym, -1); formen(I, starr); fixiere(I, fest);
      P.push(bewerte(I));
    }
    return P;
  }

  function erzeuge(param, zufall) {
    const p = Object.assign({}, STANDARD, param), F = FASSUNGEN[p.fassung] || FASSUNGEN.einpassung;
    const prog = F.programm || null, nR = prog ? PROGRAMME[prog].raeume.length : Math.max(2, Math.round(p.raeume)), mu = Math.max(1, Math.round(p.mu));
    setzeFeld(feldVon(prog));                                            // neu: Feld je Programm (Vorbilder), sonst 500 × 430
    NAEHE = +p.naehe || 0; TASCHEN = !!p.taschen; FUNKTION = !!p.funktion; FASSADE_M = p.fassadeM != null ? +p.fassadeM : 1.1; DREH90 = !!p.dreh90; KNAPP = !!p.knapp; AUSSENLAGE = +p.aussenlage || 0; SCHMAL = !!p.schmal; N2 = !!p.n2;
    const L = prog && p.mindest ? lRaeume(prog, p.lform) : [];
    const Tg = prog ? geneListe(nR, new Array(nR).fill(0), prog, L) : [], n = prog ? Tg.length : nR;   // n = Gene (Räume + Teile)
    const sym = prog ? symmetrieGene(prog, Tg) : null, fest = prog ? festGene(prog, Tg) : null;
    const starr0 = [...(prog && p.starr ? starreFormen(prog, Tg) || [] : []), ...(prog ? treppenFormen(prog, Tg) : [])], starr = starr0.length ? starr0 : null;
    FEST = new Set((fest || []).map(f => f[0]));
    const bel = Math.min(1, Math.max(0.05, p.belegung == null ? 0.75 : p.belegung));
    const z = { t: 0, zufall, n, nRaeume: nR, lraeume: L, mu, ablauf: F.ablauf, topologie: F.topologie, programm: prog, belegung: bel,
                paare: prog ? (p.grundrissTopo === "wohnung" ? PROGRAMME[prog].paare.map(q => q.slice()) : nachbarn(nR, "stern")) : nachbarn(n, F.topologie),
                eltern: startPopulation(mu, nR, zufall, bel, prog, p.minSeite, p.mindest, L, sym, fest, starr, prog ? p.impfung : null), kinder: 0, aufteilung: null, gesperrt: -1, verlauf: [], verlaufD: [], dichte: 1, rlap: p.rlap,
                mindest: !!(prog && p.mindest), feld: feldVon(prog), sym, fest, starr };
    const stR = prog ? PROGRAMME[prog].raeume.findIndex(q => q[4] && q[4].treppe) : -1;   // Treppe (Haus): Gen, Raum, Zugangskante
    z.treppe = stR >= 0 ? { id: Tg.find(t => t[1] === stR)[0], raum: stR, kante: treppeVon(prog, stR).kante } : null;
    for (const e of z.eltern) { e.fd = distanzen(e, z.paare, p.rlap); if (z.mindest) e.f3 = planPruefung(e, z.paare, prog).f3; }
    merke(z);
    if (F.og && FASSUNGEN[F.og]) {                                        // Haus (neu): Obergeschoss als zweiter Lauf, an das EG gekoppelt
      z.og = erzeuge(ogParam(p), zufall);
      setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
      z.eltern.forEach((e, i) => { e.og = kopie(z.og.eltern[i % z.og.eltern.length]); e.og.fest = null; hausBewerten(z, e); });
      z.og.eltern = z.eltern.map(e => e.og);
    }
    return z;
  }
  /** Kopplung der Geschosse (neu, 25.11.2026, Wunsch Reinhard): Treppe und Hof des EG-Plans werden im OG zu festen Räumen –
      Treppe an derselben Stelle, Luftraum genau über dem Hof (Teil für Teil). Danach die Eltern des OG neu bewerten. */
  /** Parameter des Obergeschosses: Regler der Ansicht, aber Raumform, Federn, Belegung und Schalter aus der eigenen (abgestimmten) Fassung */
  const OG_EIGEN = ["starr", "federRunden", "belegung", "cluster", "wand"];
  function ogParam(param) { const og = FASSUNGEN[param.fassung] && FASSUNGEN[param.fassung].og; if (!og) return param; return Object.assign({}, param, pick(FASSUNGEN[og], OG_EIGEN), { fassung: og }); }
  function raumMit(programm, test) { return PROGRAMME[programm].raeume.findIndex(test); }
  function geneVon(z, raum) { return z.eltern[0].g.filter(g => g.r === raum).map(g => g.id).sort((a, b) => a - b); }
  function ogFest(z, egInd, Oz) {
    const O = Oz || z.og, R = grundriss(egInd, 300, TEILE_PX), k = PX_M;
    const stE = raumMit(z.programm, q => q[4] && q[4].treppe), hofE = raumMit(z.programm, q => q[1] === "Court");
    const stO = raumMit(O.programm, q => q[4] && q[4].treppe), luftO = raumMit(O.programm, q => q[1] === "Open to sky");
    const F = [], rechteck = id => { const r = R.find(q => q.id === id); return r ? [r.x1 / k, r.y1 / k, r.x2 / k, r.y2 / k] : null; };
    if (stE >= 0 && stO >= 0) { const r = rechteck(geneVon(z, stE)[0]); if (r) F.push([geneVon(O, stO)[0], ...r]); }
    if (hofE >= 0 && luftO >= 0) { const a = geneVon(z, hofE), b = geneVon(O, luftO); a.forEach((id, j) => { const r = rechteck(id); if (r && b[j] != null) F.push([b[j], ...r]); }); }
    return F;
  }
  function kopple(z, egInd) {
    const O = z.og; if (!O) return;
    O.fest = ogFest(z, egInd);
    setzeFeld(O.feld); FEST = new Set(O.fest.map(f => f[0]));
    for (const e of O.eltern) { fixiere(e, O.fest); bewerte(e); e.fd = distanzen(e, O.paare, O.rlap); if (O.mindest) e.f3 = planPruefung(e, O.paare, O.programm).f3; }
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
  }

  /** Beste Lösung. Ohne Topologie wie RPopulation.FindFittestOverlap: erstes Individuum mit kleinstem Sg.
      Mit Topologie (neu): zuerst Lösungen mit Sg unter 1 % der Raumfläche, darunter die mit den meisten erfüllten
      Nachbarschaften, dann kleinstes Sg – sonst zeigte die App oft eine überlappungsarme Lösung ohne die Nachbarschaften. */
  function beste(z) {
    if (z.mindest) {                                                      // neu: kleinstes f3 (Plan), bei Gleichstand kleinstes Sg
      let b = z.eltern[0];
      for (const e of z.eltern) if (e.f3 < b.f3 || (e.f3 === b.f3 && e.fo < b.fo)) b = e;
      return b;
    }
    if (z.ablauf !== "topologie") { let b = z.eltern[0]; for (const e of z.eltern) if (e.fo < b.fo) b = e; return b; }
    const rl = z.rlap == null ? 50 : z.rlap;
    const A = z.eltern[0].g.reduce((s, g) => s + g.a, 0);
    const k = e => [e.fo < 0.01 * A ? 0 : 1, -erfuellt(e, z.paare, rl), e.fo];
    let b = z.eltern[0], kb = k(b);
    for (const e of z.eltern) { const ke = k(e); if (ke[0] < kb[0] || (ke[0] === kb[0] && (ke[1] < kb[1] || (ke[1] === kb[1] && ke[2] < kb[2])))) { b = e; kb = ke; } }
    return b;
  }
  /** Verlauf der besten Werte f1 und f2 je Generation (Diagramm chart1); lange Läufe werden ausgedünnt */
  function merke(z) {
    const b = beste(z);
    if (z.t % z.dichte === 0) { z.verlauf.push(b.fo); z.verlaufD.push(b.fd); }
    if (z.verlauf.length > 4000) { z.verlauf = z.verlauf.filter((_, i) => i % 2 === 0); z.verlaufD = z.verlaufD.filter((_, i) => i % 2 === 0); z.dichte *= 2; }
  }

  /** REvo.RunAdjust + NextGeneration (Fassungen einpassung und kollision) */
  function generationEinpassung(z, p) {
    const zuf = z.zufall, n = z.n, ges = z.gesperrt, E = z.eltern;
    const moveDist = rundeBank((HOEHE + BREITE) / n);
    let nrCopy = Math.trunc(E.length * p.druck / 2);
    const K = [];
    E.forEach(bewerte); sortiere(E, "fo");
    if (p.elite) K.push(kopie(E[0]));
    if (p.plus) {
      nrCopy -= Math.trunc(E.length / 2);
      for (const e of E) { const c = kopie(e); entwickle(c, zuf, ges, p.propForce, p.propRate, p.repForce, p.repRate); K.push(c); }
    }
    for (let i = 0; i < nrCopy; i++) {
      const paar = p.kreuzung && zuf() < p.kreuzRate ? kreuzung(E, zuf) : [kopie(E[zuf.ganz(E.length)]), kopie(E[zuf.ganz(E.length)])];
      for (const c of paar) {
        verschiebe(c, n / 1000, moveDist * n, zuf, ges);                  // große Sprünge
        verschiebe(c, n / 1000, Math.trunc(moveDist / 10), zuf, ges);     // kleine Schritte
        entwickle(c, zuf, ges, p.propForce, p.propRate, p.repForce, p.repRate);
        K.push(c);
      }
    }
    K.forEach(bewerte);
    z.kinder = K.length; z.aufteilung = null;
    if (!K.length) return;                                                // (μ,λ) ohne Kinder: Eltern bleiben
    sortiere(K, "fo");
    z.eltern = nimmBeste(K, z.mu);
    for (const e of z.eltern) e.fd = distanzen(e, z.paare, p.rlap);
  }

  /** Kandidat K1: Stochastic Ranking (Runarsson & Yao 2000, doi:10.1109/4235.873238) statt Sortierung nach der Strafsumme f3:
      Blasensortierung mit höchstens λ Durchgängen; zwei Nachbarn werden nach f2 (Türabstände, fd) verglichen, wenn beide gültig
      sind (f3 = 0) oder mit Wahrscheinlichkeit pf, sonst nach f3. Regler „rang“ = pf (0 = aus, dann unverändert). */
  function stochRang(K, pf, zuf) {
    for (let d = 0; d < K.length; d++) {
      let getauscht = false;
      for (let j = 0; j < K.length - 1; j++) {
        const a = K[j], b = K[j + 1], nachF = (a.f3 <= 0 && b.f3 <= 0) || zuf() < pf;
        if (nachF ? a.fd > b.fd : a.f3 > b.f3) { K[j] = b; K[j + 1] = a; getauscht = true; }
      }
      if (!getauscht) break;
    }
  }

  /** REvo.RunTopo + NextGenerationProportionate (Fassungen topologie und gang) */
  function generationTopologie(z, p) {
    const zuf = z.zufall, n = z.n, ges = z.gesperrt, E = z.eltern, P = z.paare;
    const moveDist = rundeBank((HOEHE + BREITE) / n), schwelle = n * 1.25;
    const K = [];
    if (p.elite) K.push(kopie(E[0]));
    sortiere(E, "fo");
    if (p.elite) K.push(kopie(E[0]));
    if (p.plus) for (const e of E) {                                      // (+)-Selektion nur für Eltern mit f2 < 1,25 · Räume
      e.fd = distanzen(e, P, p.rlap);
      if (e.fd < schwelle) K.push(kopie(e));
    }
    const nrCopy = Math.trunc(E.length * Math.trunc(p.druck) / 2) - Math.trunc(E.length / 2);
    for (let i = 0; i < nrCopy; i++) {
      const paar = p.kreuzung && zuf() < p.kreuzRate ? kreuzung(E, zuf) : [kopie(E[zuf.ganz(E.length)]), kopie(E[zuf.ganz(E.length)])];
      for (const c of paar) {
        mutiere(c, z, P, p, zuf, ges);
        if (z.og) hausKind(c, z, E, p, zuf);              // Haus (neu): Obergeschoss des Kindes passend zu seinem EG
        K.push(c);
      }
    }
    z.kinder = K.length;
    if (!K.length) { z.aufteilung = null; return; }
    // NextGenerationProportionate: 1 nach f1, μ − 1 nach f2; sobald die beste Lösung nach f1 auch f2 < 1,5 · Räume erreicht: 60 % / 40 %
    for (const c of K) { bewerte(c); c.fd = distanzen(c, P, p.rlap); if (z.mindest) c.f3 = planPruefung(c, P, z.programm).f3; if (z.og && c.og) hausBewerten(z, c); }
    const mu = z.mu;
    sortiere(K, "fo");
    let nachD = mu - 1;
    if (K[0].fd < n * 1.5) nachD = rundeBank(mu * 0.4);
    const nachO = mu - nachD, neu = nimmBeste(K, nachO);
    if (z.mindest && +p.rang > 0) stochRang(K, +p.rang, zuf);             // Kandidat K1 (Grundrissstudie D2): Stochastic Ranking
    else if (z.mindest) K.sort((a, b) => a.f3 - b.f3);                   // neu: Plan-Bewertung f3 statt f2 (ohne Untergrenze 1)
    else sortiere(K, "fd");
    neu.push(...nimmBeste(K, nachD));
    sortiere(neu, "fo");
    z.eltern = neu; z.aufteilung = [nachO, nachD];
  }

  /** Mutation und Entwicklung eines Kindes (Federn, Kollision, Formen) – für das EG und, beim Haus, für das OG mit dessen eigenem Zustand */
  function mutiere(c, z, P, p, zuf, ges) {
    const n = z.n, moveDist = rundeBank((HOEHE + BREITE) / n);
    verschiebe(c, n / 1000, moveDist * 3, zuf, ges);
    variiereGroesse(c, 0.25, zuf, ges);
    variiereGroesseVoll(c, n / 1000, moveDist, zuf, ges);
    verschiebe(c, n / 1000, moveDist * 0.01, zuf, ges);
    inversion(c, 0.05, zuf);
    entwickle(c, zuf, ges, 0.7, 0.1, 0, 0);
    // Federn und Kollisionserkennung im Wechsel (Original: Federn, Kollision, Federn; neu: jede Federrunde endet mit Kollision,
    // sonst bleiben die Überlappungen der Federn stehen; mit federRunden = 2 genau der bisherige Ablauf)
    const runden = Math.max(1, Math.round(p.federRunden == null ? 2 : p.federRunden));
    const mitTeilen = z.n > (z.nRaeume || z.n);
    if (z.mindest) tauscheRaeume(c, z.sym, 0.15, zuf, ges);
    if (z.mindest && +p.cluster > 0) clusterSpiegeln(c, z, P, p.rlap, +p.cluster, zuf);
    if (z.mindest && GRAMMATIK && +p.grammatik > 0) GRAMMATIK.mutiere(c, z, P, +p.grammatik, zuf, M);   // neu (Versuch 4): Regeln als Mutation
    if (z.mindest && z.treppe) treppeZugang(c, P, 0.1, zuf);
    if (mitTeilen && !z.sym) variiereAnteil(c, 0.2, zuf, ges);
    formen(c, z.starr); symmetrisiere(c, z.sym, ges); formen(c, z.starr); fixiere(c, z.fest);
    for (let r = 0; r < runden; r++) {
      federn(c, P, p.daempfung, p.rlap, ges);
      if (mitTeilen) for (const [a, b, rl] of innere(c)) federn(c, [[a, b]], p.daempfung, rl, ges);   // Teile eines Raums zusammenhalten
      entwickle(c, zuf, ges, p.propForce, p.propRate, p.repForce, p.repRate);
      formen(c, z.starr); symmetrisiere(c, z.sym, ges); formen(c, z.starr); fixiere(c, z.fest);
    }
  }
  /** Haus als ein Individuum (neu, 25.11.2026, Wunsch Reinhard): das Kind trägt ein OG (vom selben bzw. einem zufälligen Elter). Treppe und
      Hof aus dem Plan genau dieses EG werden im OG fest, dann wird das OG mit seinen eigenen Reglern verändert. Bewertet wird die Summe. */
  function hausKind(c, z, E, p, zuf) {
    const O = z.og;
    if (!c.og) c.og = kopie(E[zuf.ganz(E.length)].og);
    c.og.fest = ogFest(z, c, O);
    setzeFeld(O.feld); FEST = new Set(c.og.fest.map(f => f[0]));
    mutiere(c.og, Object.assign({}, O, { fest: c.og.fest }), O.paare, ogParam(p), zuf, -1);
    fixiere(c.og, c.og.fest);
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
  }
  /** Haus bewerten: f3 = f3(EG) + f3(OG), Sg und f2 ebenso als Summe */
  function hausBewerten(z, c) {
    const O = z.og; if (!c.og.fest) c.og.fest = ogFest(z, c, O);
    setzeFeld(O.feld); FEST = new Set(c.og.fest.map(f => f[0]));
    fixiere(c.og, c.og.fest); bewerte(c.og); c.og.fd = distanzen(c.og, O.paare, O.rlap == null ? 50 : O.rlap); c.og.f3 = planPruefung(c.og, O.paare, O.programm).f3;
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    c.f3e = c.f3; c.f3 = c.f3e + c.og.f3; c.fo += c.og.fo; c.fd += c.og.fd;
  }

  /** Ein Schritt = eine Generation (REvo.Run) */
  function schritt(z, param) {
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    const p = Object.assign({}, STANDARD, param);
    NAEHE = +p.naehe || 0; TASCHEN = !!p.taschen; FUNKTION = !!p.funktion; FASSADE_M = p.fassadeM != null ? +p.fassadeM : 1.1; DREH90 = !!p.dreh90; KNAPP = !!p.knapp; AUSSENLAGE = +p.aussenlage || 0; SCHMAL = !!p.schmal; N2 = !!p.n2;
    z.rlap = p.rlap;
    if (z.ablauf === "topologie") generationTopologie(z, p); else generationEinpassung(z, p);
    z.t++;
    merke(z);
    if (z.og) { z.og.eltern = z.eltern.map(e => e.og); z.og.t = z.t; }    // Haus: das OG entwickelt sich in den Individuen mit
    return z;
  }

  /** Durchgangsbreite ohne Neustart: f2 der Eltern neu berechnen (alle anderen Regler wirken ab der nächsten Generation) */
  function aendere(z, param, id) {
    if (id === "rlap") { z.rlap = param.rlap; for (const e of z.eltern) e.fd = distanzen(e, z.paare, param.rlap); }
  }

  /* ---------------------------------------------------------------- Grundriss ableiten (neu, nicht im Original) */
  /** Aus der dichten Packung wird ein Grundriss: Jeder Raum wächst mit seinen Kanten in die freie Fläche, bis er an einen
      anderen Raum oder an das Umgebungsrechteck stößt. Stehen sich zwei Räume gegenüber, wachsen beide in kleinen Schritten
      (höchstens 4 px je Durchgang, Reihenfolge wechselnd), bis sie sich etwa in der Mitte treffen. Überlappungen bleiben, wie sie sind. Ergebnis: Rechtecke {id, x1, y1, x2, y2}. */
  function grundriss(ind, durchgaenge, teile) {
    const R = ind.g.map(g => ({ id: g.id, r: g.r == null ? g.id : g.r, x1: links(g), y1: oben(g), x2: rechts(g), y2: unten(g), tr: !!g.tr, zg: g.zg, zh: g.zh, fp: !!(g.tr || g.fp) }));
    if (N2) for (const r of R) if (FEST.has(r.id) && !r.fp) { r.fp = true; r.schacht = true; }   // Regeln n2 (19.12.2026): feste Räume (Schacht) behalten ihre Größe, statt Restflächen zu schlucken
    for (const r of R) {
      if (r.fp) {                                                        // Treppe, Luftraum (neu, 25.11.2026): ins Feld schieben statt beschneiden – sie wachsen nicht und verlören sonst Fläche
        const dx = r.x1 < 0 ? -r.x1 : r.x2 > BREITE ? BREITE - r.x2 : 0, dy = r.y1 < 0 ? -r.y1 : r.y2 > HOEHE ? HOEHE - r.y2 : 0;
        r.x1 += dx; r.x2 += dx; r.y1 += dy; r.y2 += dy;
      }
      r.x1 = Math.max(0, r.x1); r.y1 = Math.max(0, r.y1); r.x2 = Math.min(BREITE, r.x2); r.y2 = Math.min(HOEHE, r.y2);
    }
    // neu (Umriss): flache Überlappungen mit den Flächen außerhalb des Umrisses abschneiden (wie beim festen Raum: der Raum weicht aus)
    if (HINDERNIS.length) for (const r of R) for (const o of HINDERNIS_R) {
      const ox = Math.min(r.x2, o.x2) - Math.max(r.x1, o.x1), oy = Math.min(r.y2, o.y2) - Math.max(r.y1, o.y1);
      if (ox <= 0 || oy <= 0 || Math.min(ox, oy) > (teile || TEILE_PX)) continue;
      if (ox <= oy) { if (r.x1 + r.x2 < o.x1 + o.x2) r.x2 = Math.min(r.x2, o.x1); else r.x1 = Math.max(r.x1, o.x2); }
      else { if (r.y1 + r.y2 < o.y1 + o.y2) r.y2 = Math.min(r.y2, o.y1); else r.y1 = Math.max(r.y1, o.y2); }
    }
    const quer = (a1, a2, b1, b2) => Math.min(a2, b2) - Math.max(a1, b1) > 0.5;   // Projektionen überdecken sich echt
    // neu (Mindestmaße): Überlappungen bis „teile“ px Tiefe werden geteilt – die Wand rückt in die Mitte der Überlappung
    if (teile) for (let runde = 0; runde < 3; runde++) for (let i = 0; i < R.length; i++) for (let k = i + 1; k < R.length; k++) {
      const A = R[i], C = R[k], ox = Math.min(A.x2, C.x2) - Math.max(A.x1, C.x1), oy = Math.min(A.y2, C.y2) - Math.max(A.y1, C.y1);
      // feste Räume (Treppe, Luftraum) werden im Plan wie andere behandelt: gemessen besser als ganz ausweichen (24.11.2026)
      if (ox <= 0 || oy <= 0) continue;
      if (A.fp && C.fp) continue;
      if (A.fp !== C.fp) {                                                // Treppe, Luftraum (neu): behalten ihre Maße, der andere Raum weicht ganz aus
        const T_ = A.fp ? A : C, O = A.fp ? C : A;
        if (ox <= oy) { if (O.x1 + O.x2 < T_.x1 + T_.x2) O.x2 = Math.min(O.x2, T_.x1); else O.x1 = Math.max(O.x1, T_.x2); }
        else { if (O.y1 + O.y2 < T_.y1 + T_.y2) O.y2 = Math.min(O.y2, T_.y1); else O.y1 = Math.max(O.y1, T_.y2); }
        continue;
      }
      if (Math.min(ox, oy) > teile) continue;
      if (ox <= oy) { const m = (Math.max(A.x1, C.x1) + Math.min(A.x2, C.x2)) / 2; if (A.x1 + A.x2 < C.x1 + C.x2) { A.x2 = m; C.x1 = m; } else { C.x2 = m; A.x1 = m; } }
      else { const m = (Math.max(A.y1, C.y1) + Math.min(A.y2, C.y2)) / 2; if (A.y1 + A.y2 < C.y1 + C.y2) { A.y2 = m; C.y1 = m; } else { C.y2 = m; A.y1 = m; } }
    }
    for (let d = 0; d < (durchgaenge || 300); d++) {
      let bewegt = false;
      // nacheinander (sonst wachsen zwei Räume zugleich in dieselbe Ecke), die Reihenfolge wechselt je Durchgang
      for (const r of d % 2 ? R.slice().reverse() : R) {
        if (r.fp) continue;                                                // Treppe und Luftraum wachsen nicht
        // Freiraum je Seite: [Abstand, stößt an einen Raum?]
        let L = [r.x1, false], Rt = [BREITE - r.x2, false], O = [r.y1, false], U = [HOEHE - r.y2, false];
        for (const q of R) {
          if (q === r) continue;
          // Räume, die schon überlappen, blockieren die Seite ganz (Abstand 0), damit niemand durch sie hindurchwächst
          if (quer(r.y1, r.y2, q.y1, q.y2)) {
            if (q.x1 < r.x1 - 0.01) { const a = Math.max(0, r.x1 - q.x2); if (a < L[0]) L = [a, true]; }
            if (q.x2 > r.x2 + 0.01) { const a = Math.max(0, q.x1 - r.x2); if (a < Rt[0]) Rt = [a, true]; }
          }
          if (quer(r.x1, r.x2, q.x1, q.x2)) {
            if (q.y1 < r.y1 - 0.01) { const a = Math.max(0, r.y1 - q.y2); if (a < O[0]) O = [a, true]; }
            if (q.y2 > r.y2 + 0.01) { const a = Math.max(0, q.y1 - r.y2); if (a < U[0]) U = [a, true]; }
          }
        }
        for (const q of HINDERNIS_R) {                                     // neu (Umriss): Flächen außerhalb wirken wie die Feldkante
          if (quer(r.y1, r.y2, q.y1, q.y2)) {
            if (q.x1 < r.x1 - 0.01) { const a = Math.max(0, r.x1 - q.x2); if (a < L[0]) L = [a, false]; }
            if (q.x2 > r.x2 + 0.01) { const a = Math.max(0, q.x1 - r.x2); if (a < Rt[0]) Rt = [a, false]; }
          }
          if (quer(r.x1, r.x2, q.x1, q.x2)) {
            if (q.y1 < r.y1 - 0.01) { const a = Math.max(0, r.y1 - q.y2); if (a < O[0]) O = [a, false]; }
            if (q.y2 > r.y2 + 0.01) { const a = Math.max(0, q.y1 - r.y2); if (a < U[0]) U = [a, false]; }
          }
        }
        const s = ([a, raum]) => Math.max(0, raum ? Math.min(a / 2, 4) : a);   // zur Wand ganz, zum Nachbarn in kleinen Schritten (beide gleich schnell)
        const dl = s(L), dr = s(Rt), dob = s(O), du = s(U);
        if (dl > 0.01 || dr > 0.01 || dob > 0.01 || du > 0.01) bewegt = true;
        r.x1 -= dl; r.x2 += dr; r.y1 -= dob; r.y2 += du;
      }
      if (!bewegt) break;
    }
    if (TASCHEN && R.some(r => r.fp)) taschenFuellen(R, ind);
    if (N2 && R.some(r => r.schacht)) nischenFuellen(R);
    if (UMRISS) schraegWachsen(R);
    if (UMRISS) for (const r of R) {                                      // neu (Umriss): an schrägen Kanten beschneiden → Vieleck poly
      const P = klippe(UMRISS, r.x1, r.y1, r.x2, r.y2), a = vielFlaeche(P);
      if (Math.abs(a - (r.x2 - r.x1) * (r.y2 - r.y1)) > 1) r.poly = P;
    }
    return R;
  }
  /** An schräge Kanten heranwachsen (neu, 27.11.2026, Umriss): Die Hindernisse sind nur Zellen ganz außerhalb, vor einer schrägen Kante
      bleibt deshalb ein Keil frei. Liegt jenseits einer Seite eines Raums (über seine Breite, bis zum Feldrand) nur Umriss mit schrägen
      Kanten, wächst die Seite bis an deren äußersten Punkt – höchstens bis zum nächsten Raum; der Plan schneidet den Raum dann an der
      Kante ab (poly). An rechtwinkligen Kanten ändert sich nichts. */
  function schraegWachsen(R) {
    if (!SCHRAEG_U.length) return;                                       // Umriss ohne schräge Kanten: nichts zu tun
    const kanten = KANTEN_U, schraeg = e => SCHRAEG_U.includes(e);
    for (const r of R) {
      if (r.fp) continue;
      for (let seite = 0; seite < 4; seite++) {
        const st = [{ x1: r.x1, x2: r.x2, y1: 0, y2: r.y1 }, { x1: r.x2, x2: BREITE, y1: r.y1, y2: r.y2 }, { x1: r.x1, x2: r.x2, y1: r.y2, y2: HOEHE }, { x1: 0, x2: r.x1, y1: r.y1, y2: r.y2 }][seite];
        if (st.x2 - st.x1 < 1 || st.y2 - st.y1 < 1) continue;
        if (!SCHRAEG_U.some(e => streckeIn(e, st.x1 + 0.5, st.y1 + 0.5, st.x2 - 0.5, st.y2 - 0.5) > 1)) continue;   // keine schräge Kante jenseits dieser Seite
        const innen = kanten.filter(e => streckeIn(e, st.x1 + 0.5, st.y1 + 0.5, st.x2 - 0.5, st.y2 - 0.5) > 1);
        if (!innen.every(schraeg)) continue;
        const P = klippe(UMRISS, st.x1, st.y1, st.x2, st.y2); if (vielFlaeche(P) < 1) continue;
        const xs = P.map(q => q[0]), ys = P.map(q => q[1]);
        let ziel = [Math.min(...ys), Math.max(...xs), Math.max(...ys), Math.min(...xs)][seite];
        for (const q of R) {                                              // nicht in einen anderen Raum hinein
          if (q === r) continue;
          const quer = seite % 2 === 0 ? Math.min(q.x2, r.x2) - Math.max(q.x1, r.x1) : Math.min(q.y2, r.y2) - Math.max(q.y1, r.y1);
          if (quer <= 0.5) continue;
          if (seite === 0 && q.y2 <= r.y1 + 0.5) ziel = Math.max(ziel, q.y2); else if (seite === 1 && q.x1 >= r.x2 - 0.5) ziel = Math.min(ziel, q.x1);
          else if (seite === 2 && q.y1 >= r.y2 - 0.5) ziel = Math.min(ziel, q.y1); else if (seite === 3 && q.x2 <= r.x1 + 0.5) ziel = Math.max(ziel, q.x2);
        }
        if (seite === 0) r.y1 = Math.min(r.y1, ziel); else if (seite === 1) r.x2 = Math.max(r.x2, ziel); else if (seite === 2) r.y2 = Math.max(r.y2, ziel); else r.x1 = Math.min(r.x1, ziel);
      }
    }
  }
  /** Restflächen neben festen Räumen (neu, 25.11.2026, Häuser Siza): Treppe und Luftraum wachsen nicht, und ein Rechteck kann nicht
      halb an ihnen vorbei wachsen – so blieb z. B. rechts neben der zweiläufigen Treppe ein Streifen von 1,1 × 2,85 m leer, den im Vorbild
      ein Flurteil füllt. Ist der Raum zwischen einer Seite eines festen Raums und dem nächsten Raum oder dem Feldrand ganz leer, wird er
      als zusätzliches Rechteck (zusatz) dem angrenzenden Raum zugeschlagen, dem am meisten Fläche fehlt (er muss auf seiner Mindestbreite
      anliegen, und der Streifen muss so breit sein). Die Gene bleiben unverändert; der Streifen entsteht bei jeder Planableitung neu.
      Schalter „taschen“ je Fassung: gemessen hilft er Typ Ab und dem Haus mit fünf Zimmern, Typ Bb schadet er (Doku Kap. 7). */
  /** Grammatik (neu, 27.11.2026, Versuch 4): optionales Modul mit Regeln über Raumeigenschaften (grammatik.js); modell.js bleibt ohne
      Abhängigkeit – das Modul wird über setzeGrammatik eingehängt und wirkt nur mit dem Parameter grammatik > 0 (Wahrscheinlichkeit je Kind). */
  let GRAMMATIK = null;
  let TASCHEN = false;                                                   // Schalter „taschen“ der Fassung, je Lauf gesetzt
  function taschenFuellen(R, ind) {
    const raum = q => q.r == null ? q.id : q.r, mindest = 0.3 * PX_M;
    const soll = {}; for (const g of ind.g) { const r = g.r == null ? g.id : g.r; soll[r] = (soll[r] || 0) + g.a; }
    const mb = r => { let m = 0; for (const g of ind.g) if ((g.r == null ? g.id : g.r) === r) m = Math.max(m, g.mb || 0); return m; };
    let neu = 1000;
    for (let runde = 0; runde < 4; runde++) {
      let gefunden = false;
      for (const F of R.filter(r => r.fp)) for (let seite = 0; seite < 4; seite++) {
        const waag = seite % 2 === 1, lo = waag ? F.y1 : F.x1, hi = waag ? F.y2 : F.x2;   // Spanne der Seite
        const kante = [F.y1, F.x2, F.y2, F.x1][seite], nach = seite === 0 || seite === 3 ? -1 : 1;
        let d = nach > 0 ? (waag ? BREITE : HOEHE) - kante : kante;      // freie Tiefe bis zum nächsten Raum vor der ganzen Seite oder zum Rand
        for (const q of R) {
          if (q === F) continue;
          const qlo = waag ? q.y1 : q.x1, qhi = waag ? q.y2 : q.x2;
          if (Math.min(hi, qhi) - Math.max(lo, qlo) <= 0.5) continue;
          const a1 = waag ? q.x1 : q.y1, a2 = waag ? q.x2 : q.y2;
          if (nach > 0) { if (a2 <= kante + 0.5) continue; d = Math.min(d, Math.max(0, a1 - kante)); }
          else { if (a1 >= kante - 0.5) continue; d = Math.min(d, Math.max(0, kante - a2)); }
        }
        if (d < mindest || hi - lo < mindest) continue;
        const T = waag ? { x1: nach > 0 ? kante : kante - d, x2: nach > 0 ? kante + d : kante, y1: lo, y2: hi }
                       : { x1: lo, x2: hi, y1: nach > 0 ? kante : kante - d, y2: nach > 0 ? kante + d : kante };
        const kurz = Math.min(T.x2 - T.x1, T.y2 - T.y1);
        let best = null;
        for (const q of R) {
          if (q.fp) continue;
          const ox = Math.min(T.x2, q.x2) - Math.max(T.x1, q.x1), oy = Math.min(T.y2, q.y2) - Math.max(T.y1, q.y1);
          const l = (Math.abs(q.x1 - T.x2) <= 1 || Math.abs(q.x2 - T.x1) <= 1) ? oy : (Math.abs(q.y1 - T.y2) <= 1 || Math.abs(q.y2 - T.y1) <= 1) ? ox : 0;
          const r = raum(q), m = mb(r);
          if (l < Math.max(m, mindest) || kurz < m - 0.5) continue;
          let ist = 0; for (const u of R) if (raum(u) === r) ist += (u.x2 - u.x1) * (u.y2 - u.y1);
          const fehlt = (soll[r] || 0) - ist;
          if (!best || fehlt > best.fehlt + 1 || (Math.abs(fehlt - best.fehlt) <= 1 && l > best.l)) best = { q, r, fehlt, l };
        }
        if (!best) continue;
        while (R.some(u => u.id === neu)) neu++;
        R.push(Object.assign(T, { id: neu++, r: best.r, an: best.q.id, zusatz: true, tr: false, fp: false }));
        gefunden = true;
      }
      if (!gefunden) break;
    }
  }

  /** Nischen neben festen Räumen (Regeln n2, 19.12.2026, Reinhard König: Schächte sind selten größer als 1 m²): Ein Schacht wächst nicht, der
      leere Streifen zwischen ihm und dem nächsten Raum oder dem Rand geht an den Raum, der die Seite des Streifens (fast) ganz berührt. Der
      Raum wird dort nur tiefer oder länger, es entsteht kein Arm; deshalb gilt für den Streifen keine eigene Mindestbreite (nische). Bei
      mehreren gewinnt die längste Berührung. Streifen unter 5 cm bleiben (Wandstärke). */
  function nischenFuellen(R) {
    const mindest = 0.05 * PX_M, frei = [...R, ...HINDERNIS_R]; let neu = 1 + Math.max(1000, ...R.map(q => q.id));
    for (let runde = 0; runde < 4; runde++) {
      let gefunden = false;
      for (const F of R.filter(r => r.schacht)) for (let seite = 0; seite < 4; seite++) {
        const waag = seite % 2 === 1, lo0 = waag ? F.y1 : F.x1, hi0 = waag ? F.y2 : F.x2, kante = [F.y1, F.x2, F.y2, F.x1][seite], nach = seite === 0 || seite === 3 ? -1 : 1;
        const tiefe = (lo, hi) => { let d = nach > 0 ? (waag ? BREITE : HOEHE) - kante : kante;
          for (const q of frei) { if (q === F) continue;
            if (Math.min(hi, waag ? q.y2 : q.x2) - Math.max(lo, waag ? q.y1 : q.x1) <= 0.5) continue;
            const a1 = waag ? q.x1 : q.y1, a2 = waag ? q.x2 : q.y2;
            if (nach > 0) { if (a2 > kante + 0.5) d = Math.min(d, Math.max(0, a1 - kante)); } else if (a1 < kante - 0.5) d = Math.min(d, Math.max(0, kante - a2)); }
          return d; };
        // die Seite an den Ecken der Räume teilen: jeder Abschnitt hat seine eigene Tiefe
        const S = [...new Set([lo0, hi0, ...frei.flatMap(q => (waag ? [q.y1, q.y2] : [q.x1, q.x2])).filter(v => v > lo0 + 0.5 && v < hi0 - 0.5)])].sort((a, b) => a - b);
        for (let i = 0; i + 1 < S.length; i++) {
          const lo = S[i], hi = S[i + 1], d = tiefe(lo, hi); if (d < mindest || hi - lo < mindest) continue;
          const a = nach > 0 ? kante : kante - d, T = waag ? { x1: a, x2: a + d, y1: lo, y2: hi } : { x1: lo, x2: hi, y1: a, y2: a + d };
          let best = null;
          for (const q of R) {
            if (q.fp) continue;
            const ox = Math.min(T.x2, q.x2) - Math.max(T.x1, q.x1), oy = Math.min(T.y2, q.y2) - Math.max(T.y1, q.y1);
            const senk = Math.abs(q.x1 - T.x2) <= 1 || Math.abs(q.x2 - T.x1) <= 1, waa = Math.abs(q.y1 - T.y2) <= 1 || Math.abs(q.y2 - T.y1) <= 1;
            const l = senk && oy > 0 ? oy : waa && ox > 0 ? ox : 0, ganz = senk && oy > 0 ? T.y2 - T.y1 : T.x2 - T.x1;
            if (l >= 0.9 * ganz && (!best || l > best.l + 0.5)) best = { q, l };
          }
          if (!best) continue;
          const t = Object.assign(T, { id: neu++, r: best.q.r, an: best.q.id, zusatz: true, nische: true, tr: false, fp: false });
          R.push(t); frei.push(t); gefunden = true;
        }
      }
      if (!gefunden) break;
    }
  }

  /** Türen an den gemeinsamen Kanten der geforderten Nachbarn im Grundriss (vgl. RSpring.FindDoors, im Original nie aufgerufen):
      Kante gilt als gemeinsam, wenn die Rechtecke höchstens 2 px auseinander liegen und sich auf mindestens breite + 10 px
      überdecken; die Tür (Breite breite) sitzt in der Mitte der gemeinsamen Kante. Nachbar −1: Eingang in der Außenwand.
      Ergebnis: [{a, b, senkrecht, x, y, l}] – Mittelpunkt, Länge, senkrecht = Tür in einer senkrechten Wand. */
  /** Treppe: Spanne des Zugangs entlang der Zugangskante – ganze Treppenbreite, bei der U-Treppe nur der Lauf (Hälfte zh) */
  function zugSpanne(S) { const senk = S.zg[0] === "x", lo = senk ? S.y1 : S.x1, hi = senk ? S.y2 : S.x2, m = (lo + hi) / 2;
    return !S.zh ? [lo, hi] : S.zh[1] === "0" ? [lo, m] : [m, hi]; }
  const eingangR = () => ({ x1: links(EINGANG), y1: oben(EINGANG), x2: rechts(EINGANG), y2: unten(EINGANG) });
  const anschlussR = N => ({ x1: links(N), y1: oben(N), x2: rechts(N), y2: unten(N) });
  function tueren(R, paare, breite) {
    const T = [], teile = id => R.filter(q => (q.r == null ? q.id : q.r) === id), tol = 2, min = breite + RAND_PX;
    // je Paar von Rechtecken die Tür an der gemeinsamen Kante; bei L-Räumen (mehrere Rechtecke) die längste Kante
    const zwischen = (A, B, a, b) => {
      if (A.tr || B.tr) return zurTreppe(A.tr ? A : B, A.tr ? B : A, a, b);
      const oy = Math.min(A.y2, B.y2) - Math.max(A.y1, B.y1), ox = Math.min(A.x2, B.x2) - Math.max(A.x1, B.x1);
      const my = (Math.max(A.y1, B.y1) + Math.min(A.y2, B.y2)) / 2, mx = (Math.max(A.x1, B.x1) + Math.min(A.x2, B.x2)) / 2;
      if (oy >= min && Math.abs(A.x2 - B.x1) <= tol) return [oy, { a, b, senkrecht: true, x: (A.x2 + B.x1) / 2, y: my, l: breite }];
      if (oy >= min && Math.abs(B.x2 - A.x1) <= tol) return [oy, { a, b, senkrecht: true, x: (B.x2 + A.x1) / 2, y: my, l: breite }];
      if (ox >= min && Math.abs(A.y2 - B.y1) <= tol) return [ox, { a, b, senkrecht: false, x: mx, y: (A.y2 + B.y1) / 2, l: breite }];
      if (ox >= min && Math.abs(B.y2 - A.y1) <= tol) return [ox, { a, b, senkrecht: false, x: mx, y: (B.y2 + A.y1) / 2, l: breite }];
      return null;
    };
    // Treppe (neu): Öffnung nur an der Zugangskante (Antritt im EG, Austritt im OG), so breit wie die gemeinsame Kante, höchstens die Treppe
    const zurTreppe = (S, O, a, b) => {
      const k = S.zg; if (!k) return null;
      const senk = k[0] === "x", c = { x0: S.x1, x1: S.x2, y0: S.y1, y1: S.y2 }[k], oc = { x0: O.x2, x1: O.x1, y0: O.y2, y1: O.y1 }[k];
      if (Math.abs(c - oc) > tol) return null;
      const [s1, s2] = zugSpanne(S), lo = Math.max(s1, senk ? O.y1 : O.x1), hi = Math.min(s2, senk ? O.y2 : O.x2), l = hi - lo;
      if (l < Math.min(breite, s2 - s1 - 1)) return null;
      return [l + 1e6, senk ? { a, b, senkrecht: true, x: c, y: (lo + hi) / 2, l, treppe: true } : { a, b, senkrecht: false, x: (lo + hi) / 2, y: c, l, treppe: true }];
    };
    const eingang = (A, a, b) => {
      const kanten = [[A.x1 <= tol, true, 0, A.y1, A.y2], [A.x2 >= BREITE - tol, true, BREITE, A.y1, A.y2],
                      [A.y1 <= tol, false, 0, A.x1, A.x2], [A.y2 >= HOEHE - tol, false, HOEHE, A.x1, A.x2]];
      const k = kanten.filter(q => q[0] && q[4] - q[3] >= min).sort((p, q) => (q[4] - q[3]) - (p[4] - p[3]))[0];
      if (!k) return null;
      return [k[4] - k[3], k[1] ? { a, b, senkrecht: true, x: k[2], y: (k[3] + k[4]) / 2, l: breite } : { a, b, senkrecht: false, x: (k[3] + k[4]) / 2, y: k[2], l: breite }];
    };
    for (const [a, b] of paare) {
      const AA = teile(a); if (!AA.length) continue;
      let best = null;
      if (b === -1) for (const A of AA) { const t = EINGANG ? zwischen(A, eingangR(), a, b) : eingang(A, a, b); if (t && (!best || t[0] > best[0])) best = t; }   // neu: Vorraum vor der Wohnungstür
      else if (b <= -2) { const N = ANSCHLUSS[-2 - b]; if (N) for (const A of AA) { const t = zwischen(A, anschlussR(N), a, b); if (t && (!best || t[0] > best[0])) best = t; } }   // neu: Anschluss (Versuch 6)
      else for (const A of AA) for (const B of teile(b)) { const t = zwischen(A, B, a, b); if (t && (!best || t[0] > best[0])) best = t; }
      if (best) T.push(best[1]);
    }
    return T;
  }


  /* ---------------------------------------------------------------- Plan prüfen und Lösungen suchen (neu, 23.11.2026) */
  let TUER_PX = 45;                                                      // Türbreite 0,9 m
  let TEILE_PX = 25;                                                     // Überlappungen bis 0,5 m Tiefe teilt der Plan
  let RAND_PX = 10;                                                      // Zugabe zur Türbreite für die gemeinsame Wand (0,2 m)
  /** Feld und Maßstab setzen (neu): ohne Angabe wie im Original 500 × 430 px, 50 px = 1 m; mit Programm-Feld {b, h} in m
      wird die längere Seite auf 500 px gebracht. Türbreite 0,9 m und Teilungstiefe 0,5 m folgen dem Maßstab. */
  function setzeFeld(f) {
    if (!f) { BREITE = 500; HOEHE = 430; PX_M = 50; }
    else { PX_M = 500 / Math.max(f.b, f.h); BREITE = f.b * PX_M; HOEHE = f.h * PX_M; }
    TUER_PX = (f && f.tuer || 0.9) * PX_M; TEILE_PX = 0.5 * PX_M;          // Türbreite je Programm (Siza 0,8 m), sonst 0,9 m
    RAND_PX = (f && f.tuerRand != null ? f.tuerRand : 0.2) * PX_M;
    if (typeof FELD !== "undefined") { FELD.x = BREITE / 2; FELD.y = HOEHE / 2; FELD.w = BREITE; FELD.h = HOEHE; }
    if (f && f.umriss) { const c = feldVieleck(f); UMRISS = c.U; HINDERNIS = c.H; FASSADE = c.F; KANTEN_U = c.kanten; SCHRAEG_U = c.schraeg; }
    else { UMRISS = null; HINDERNIS = []; FASSADE = []; KANTEN_U = []; SCHRAEG_U = []; }
    EINGANG = f && f.eingang ? gen(-1, (f.eingang[0] + f.eingang[2]) / 2 * PX_M, (f.eingang[1] + f.eingang[3]) / 2 * PX_M, (f.eingang[2] - f.eingang[0]) * PX_M, (f.eingang[3] - f.eingang[1]) * PX_M) : null;
    WAND = (f && f.wand || 0) * PX_M;
    if (UMRISS && EINGANG) HINDERNIS = HINDERNIS.concat([EINGANG]);       // der Vorraum begrenzt das Wachsen genau an seiner Kante (nicht im Zellraster)
    ANSCHLUSS = f && f.anschluesse ? f.anschluesse.map((q, j) => gen(-2 - j, (q[0] + q[2]) / 2 * PX_M, (q[1] + q[3]) / 2 * PX_M, (q[2] - q[0]) * PX_M, (q[3] - q[1]) * PX_M)) : [];
    if (UMRISS && ANSCHLUSS.length) HINDERNIS = HINDERNIS.concat(ANSCHLUSS);
    HINDERNIS_R = HINDERNIS.map(g => ({ x1: links(g), y1: oben(g), x2: rechts(g), y2: unten(g) }));
  }
  const feldVon = programm => programm && PROGRAMME[programm] && PROGRAMME[programm].feld || null;
  const PLAN_DURCHGAENGE = 120;                                          // Wachsen in der Bewertung (Ansicht: 300)
  /** Prüft den abgeleiteten Plan eines Individuums: Türen aller geforderten Nachbarschaften, Mindestbreite und Fläche
      (≥ 95 % der Programmfläche) je Raum, Überlappung. f3 = gewichtete Summe der Fehlbeträge; Türen gleitend gemessen
      (Abstand der Räume + fehlende Länge der gemeinsamen Wand, in m), damit die Selektion auch kleine Fortschritte sieht.
      gueltig: alle Türen, Breiten und Flächen auf 1 cm bzw. 0,01 m² genau, Überlappung unter 0,05 m². */
  let NAEHE = 0;                                                         // Gewicht der Nähe zum Vorbild in f3 (Regler „naehe“, je Lauf gesetzt)
  function planPruefung(ind, paare, programm, durchgaenge) {
    const R = grundriss(ind, durchgaenge || PLAN_DURCHGAENGE, TEILE_PX), T = tueren(R, paare, TUER_PX), P = PROGRAMME[programm].raeume;
    const raeume = [], schnitt = (a, c) => Math.max(0, Math.min(a.x2, c.x2) - Math.max(a.x1, c.x1)) * Math.max(0, Math.min(a.y2, c.y2) - Math.max(a.y1, c.y1));
    let breite = 0, flaeche = 0, ue = 0, tuer = 0, lform = 0;
    const teile = id => R.filter(q => q.r === id), raumIds = [...new Set(R.map(q => q.r))];
    const istFlaeche = {};
    // neu (Wand): Innenfläche = Rechteck ohne die halbe Wand an jeder Seite, die nicht an einen Teil desselben Raums grenzt;
    // neu (Umriss): an schrägen Kanten beschnittene Teile im selben Verhältnis
    const innen = (t, T2) => {
      const fl = t.poly ? vielFlaeche(t.poly) : (t.x2 - t.x1) * (t.y2 - t.y1);
      if (!WAND) return fl;
      const h = WAND / 2, an = (k, u) => u !== t && (k === 0 ? Math.abs(u.y2 - t.y1) <= 1 && Math.min(u.x2, t.x2) - Math.max(u.x1, t.x1) > 1 : k === 1 ? Math.abs(u.x1 - t.x2) <= 1 && Math.min(u.y2, t.y2) - Math.max(u.y1, t.y1) > 1
        : k === 2 ? Math.abs(u.y1 - t.y2) <= 1 && Math.min(u.x2, t.x2) - Math.max(u.x1, t.x1) > 1 : Math.abs(u.x2 - t.x1) <= 1 && Math.min(u.y2, t.y2) - Math.max(u.y1, t.y1) > 1);
      const d = [0, 1, 2, 3].map(k => T2.some(u => an(k, u)) ? 0 : h);
      const w = t.x2 - t.x1, hh = t.y2 - t.y1, wi = Math.max(0, w - d[1] - d[3]), hi = Math.max(0, hh - d[0] - d[2]);
      return w * hh > 0 ? fl * wi * hi / (w * hh) : 0;
    };
    for (const id of raumIds) {                                           // Fläche je Raum: alle Teile, ohne ihre gegenseitige Überlappung
      const T2 = teile(id); let a = (WAND || UMRISS) ? T2.reduce((q, t) => q + innen(t, T2), 0) : T2.reduce((q, t) => q + (t.x2 - t.x1) * (t.y2 - t.y1), 0);
      for (let i = 0; i < T2.length; i++) for (let k = i + 1; k < T2.length; k++) a -= schnitt(T2[i], T2[k]);
      istFlaeche[id] = a / (PX_M * PX_M);
      flaeche += Math.max(0, P[id][2] * 0.95 - istFlaeche[id]);
    }
    const TN = teilNummern(R), mbR = q => mbTeil(P, q.r, q.zusatz ? null : TN.get(q.id)), schmalGezaehlt = new Set();   // neu (16.12.2026): Mindestbreite je Teil
    for (const r of R) {
      const w = (Math.min(r.x2 - r.x1, r.y2 - r.y1) - (WAND && !(P[r.r][4] || {}).fest ? WAND : 0)) / PX_M, mb = mbR(r);   // neu (Wand): lichte Breite
      let db = r.nische ? 0 : Math.max(0, mb - w);
      if (SCHMAL && r.poly && mb > 0 && !schmalGezaehlt.has(r.r)) {       // neu (16.12.2026): Raum mit beschnittenem Teil, einmal je Raum
        schmalGezaehlt.add(r.r);
        const ue = schmalUeber(programm, P, r.r, R.filter(q => q.r === r.r));
        if (ue >= 0.5) db = Math.max(db, 0.2 * ue);                       // 1 m² zu viel schmale Fläche zählt wie 0,2 m fehlende Breite
      }
      breite += db;
      raeume.push({ id: r.id, raum: r.r, breite: w, mb, flaeche: istFlaeche[r.r], zuSchmal: db > 0.01, zuKlein: P[r.r][2] * 0.95 - istFlaeche[r.r] > 0.01 });
    }
    for (let i = 0; i < R.length; i++) for (let k = i + 1; k < R.length; k++) ue += schnitt(R[i], R[k]) / (PX_M * PX_M);
    // Fehlbetrag einer Kontaktkante in px: Abstand + fehlende Länge der gemeinsamen Kante (gleitend)
    const kontakt = (A, B, noetig) => {
      const gx = Math.max(A.x1, B.x1) - Math.min(A.x2, B.x2), gy = Math.max(A.y1, B.y1) - Math.min(A.y2, B.y2);   // > 0 Lücke, < 0 Überdeckung
      return Math.min(Math.max(0, gx) + Math.max(0, noetig + gy), Math.max(0, gy) + Math.max(0, noetig + gx));
    };
    const noetig = TUER_PX + RAND_PX;
    for (const [a, b] of paare) {
      const AA = teile(a); if (!AA.length) continue;
      let d = Infinity;
      if (b === -1 && EINGANG) { const E = eingangR(); for (const A of AA) d = Math.min(d, kontakt(A, E, noetig)); }   // neu: an den Vorraum vor der Wohnungstür
      else if (b <= -2) { const N = ANSCHLUSS[-2 - b]; if (N) { const E = anschlussR(N); for (const A of AA) d = Math.min(d, kontakt(A, E, noetig)); } }   // neu: Anschluss (Versuch 6)
      else if (b === -1) for (const A of AA) {                            // Eingang: Abstand zur Außenwand + fehlende Wandlänge
        const ab = Math.min(A.x1, BREITE - A.x2, A.y1, HOEHE - A.y2), l = Math.max(A.x2 - A.x1, A.y2 - A.y1);
        d = Math.min(d, Math.max(0, ab) + Math.max(0, noetig - l));
      }
      else for (const A of AA) for (const B of teile(b)) d = Math.min(d, kontakt(A, B, noetig));
      if (d < Infinity) tuer += d / PX_M;
    }
    // L-Räume: Hauptteil und Schenkel berühren sich auf mindestens der Mindestbreite und liegen an einem Ende bündig
    for (const S of R) {
      if (S.r === S.id || S.nische) continue;
      const gS = ind.g.find(g => g.id === S.id), anker = S.zusatz ? S.an : gS && gS.an != null ? gS.an : S.r;   // Restfläche (zusatz): hängt am Nachbarteil
      const H = R.find(q => q.id === anker); if (!H) continue;
      const mb = mbR(S) * PX_M;
      lform += kontakt(H, S, mb) / PX_M;
      if (S.zusatz || (gS && gS.bd === false)) continue;                              // vorgegebene Teile (Kreuz, T, I): nur Kontakt, nicht bündig
      const gx = Math.max(H.x1, S.x1) - Math.min(H.x2, S.x2), gy = Math.max(H.y1, S.y1) - Math.min(H.y2, S.y2);
      if (Math.abs(gx) <= 2 && gy < 0) lform += Math.min(Math.abs(H.y1 - S.y1), Math.abs(H.y2 - S.y2)) / PX_M;       // senkrechte Kontaktkante
      else if (Math.abs(gy) <= 2 && gx < 0) lform += Math.min(Math.abs(H.x1 - S.x1), Math.abs(H.x2 - S.x2)) / PX_M;  // waagerechte
    }
    // Treppe (neu, 25.11.2026): vor der Zugangskante ein Podest über die Breite des Laufs (gerade Treppe: ganze Breite; U-Treppe: im EG
    // der Antritts-, im OG der Austrittslauf), so tief wie der Lauf breit ist, mindestens 0,8 m (DIN 18065: Podesttiefe ≥ nutzbare
    // Laufbreite); es muss in den erschließenden Räumen (Nachbarn der Treppe) und im Feld liegen.
    // Fehlbetrag = nicht gedeckter Anteil + fehlende Länge der Öffnung (m)
    let treppe = 0;
    for (const S of R) {
      if (!S.tr || !S.zg) continue;
      const k = S.zg, senk = k[0] === "x", [s1, s2] = zugSpanne(S), d = Math.max(0.8 * PX_M, s2 - s1);
      const Lr = { x0: { x1: S.x1 - d, x2: S.x1, y1: s1, y2: s2 }, x1: { x1: S.x2, x2: S.x2 + d, y1: s1, y2: s2 }, y0: { x1: s1, x2: s2, y1: S.y1 - d, y2: S.y1 }, y1: { x1: s1, x2: s2, y1: S.y2, y2: S.y2 + d } }[k];
      const nb = new Set(paare.filter(q => q.includes(S.r)).map(q => (q[0] === S.r ? q[1] : q[0])));
      const A0 = (Lr.x2 - Lr.x1) * (Lr.y2 - Lr.y1);
      let gedeckt = 0; for (const q of R) if (nb.has(q.r)) gedeckt += schnitt(Lr, q);
      treppe += Math.max(0, 1 - Math.min(gedeckt, A0) / A0) * 3;
      const tt = T.find(t => t.treppe && (t.a === S.r || t.b === S.r)), soll = s2 - s1;
      treppe += Math.max(0, soll - (tt ? tt.l : 0)) / PX_M;
    }
    const fehlt = paare.length - T.length;
    const nah = NAEHE > 0 && PROGRAMME[programm].vorbild ? aehnlichkeit(ind, programm, R).mittel : null;   // Rekonstruktion: Abweichung vom Vorbild zählt mit
    const fz = funktionsmass(R, P), funk = fz ? fz.fehl : 0, mitF = FUNKTION && !!fz;
    const az = aussenmass(R, P), aus = az ? az.fehl : 0;                 // neu (16.12.2026): nur mit Parameter aussenlage
    return { f3: fehlt * 2 + tuer * 3 + breite * 10 + flaeche + ue * 5 + lform * 3 + treppe * 5 + (nah == null ? 0 : NAEHE * 20 * (1 - nah)) + (mitF ? funk * 3 : 0) + aus * 3, fehlt, tuer, breite, flaeche, ue, lform, treppe, raeume, aehnlich: nah,
             funktion: fz, funk, aussenlage: az, aus,
             gueltig: fehlt === 0 && breite < 0.01 && flaeche < 0.01 && ue < 0.05 && lform < 0.02 && treppe < 0.05 && (!mitF || funk < 0.01) && !(aus >= 0.01) };
  }

  /** Funktionsmaß (neu, 27.11.2026, Wunsch Reinhard): Jeder Raum mit der Eigenschaft opt.fassade (braucht Fassade bzw. Tageslicht) braucht
      ein Stück Fassade von mindestens 1,1 m für ein Fenster – Kanten des Umrisses mit der Art "fassade" oder eine gemeinsame Wand mit einem
      Raum mit opt.aussen (Außenraum). Allgemein für jede Bauaufgabe: welche Räume Fassade brauchen, legt das Programm fest, nicht das Modell
      (bei Wohnungen z. B. Wohnen, Zimmer, Essen; Bad, Küche, Abstellraum, Flur ohne). null, wenn das Programm keine Fassade kennt.
      fehl: gleitender Fehlbetrag in m (fehlende Länge; ohne Berührung Länge + Abstand zur nächsten Fassade). */
  function funktionsmass(R, P) {
    if (!FASSADE.length || !P.some(q => q[4] && q[4].fassade)) return null;
    const soll = FASSADE_M * PX_M, aussenR = R.filter(q => (P[q.r][4] || {}).aussen);
    const gemeinsam = (A, B) => (Math.abs(A.x2 - B.x1) <= 2 || Math.abs(B.x2 - A.x1) <= 2) ? Math.max(0, Math.min(A.y2, B.y2) - Math.max(A.y1, B.y1))
      : (Math.abs(A.y2 - B.y1) <= 2 || Math.abs(B.y2 - A.y1) <= 2) ? Math.max(0, Math.min(A.x2, B.x2) - Math.max(A.x1, B.x1)) : 0;
    const out = { n: 0, ok: 0, fehlt: [], je: {}, fehl: 0 };
    for (const id of [...new Set(R.map(q => q.r))]) {
      if (!((P[id][4] || {}).fassade)) continue;
      out.n++;
      let best = 0, ab = Infinity;
      for (const A of R.filter(q => q.r === id)) {
        for (const s of FASSADE) { const l = streckeIn(s, A.x1 - 2, A.y1 - 2, A.x2 + 2, A.y2 + 2); if (l > best) best = l; if (!l) ab = Math.min(ab, streckeAbstand(s, A)); }
        for (const B of aussenR) { const l = gemeinsam(A, B); if (l > best) best = l; }
      }
      out.je[id] = +(best / PX_M).toFixed(2);
      if (best >= soll - 0.5) out.ok++;
      else { out.fehlt.push(id); out.fehl += (best > 0 ? soll - best : soll + (ab < Infinity ? ab : 0)) / PX_M; }
    }
    return out;
  }

  /** Außenlage (neu, 16.12.2026, Wunsch Reinhard König: „ein Balkon macht keinen Sinn, wenn er mit der schmalen Seite an der Außenwand
      liegt, das muss in der Regel immer die längere Seite sein“): Jeder Raum mit opt.aussen berührt die Fassade (Kanten der Art "fassade",
      ±2 px) auf mindestens AUSSENLAGE · längere Seite des umschließenden Rechtecks seiner Teile. Allgemein über die Raumeigenschaft, nicht
      über Namen. null ohne Parameter, ohne Fassade oder ohne Außenraum. fehl: fehlende Berührung in m. */
  function aussenmass(R, P) {
    if (!(AUSSENLAGE > 0) || !FASSADE.length) return null;
    const ids = [...new Set(R.filter(q => (P[q.r][4] || {}).aussen).map(q => q.r))];
    if (!ids.length) return null;
    const out = { n: 0, ok: 0, fehlt: [], je: {}, fehl: 0 };
    for (const id of ids) {
      const T = R.filter(q => q.r === id); out.n++;
      const lang = Math.max(Math.max(...T.map(q => q.x2)) - Math.min(...T.map(q => q.x1)), Math.max(...T.map(q => q.y2)) - Math.min(...T.map(q => q.y1)));
      let kontakt = 0;
      for (const s of FASSADE) {                                          // Abschnitte je Kante über alle Teile vereinigt
        const L = Math.hypot(s[2] - s[0], s[3] - s[1]); if (L < 1e-9) continue;
        const iv = T.map(A => streckeT(s, A.x1 - 2, A.y1 - 2, A.x2 + 2, A.y2 + 2)).filter(Boolean).sort((a, b) => a[0] - b[0]);
        let e = -1; for (const [t0, t1] of iv) { const a = Math.max(t0, e); if (t1 > a) kontakt += (t1 - a) * L; e = Math.max(e, t1); }
      }
      const soll = AUSSENLAGE * lang;
      out.je[id] = [+(kontakt / PX_M).toFixed(2), +(lang / PX_M).toFixed(2)];
      if (kontakt >= soll - 0.5) out.ok++; else { out.fehlt.push(id); out.fehl += (soll - kontakt) / PX_M; }
    }
    return out;
  }
  /** Schmale Fläche (px²) eines Vielecks oder einer Liste von Vielecken (Vereinigung): Raster von 0,05 m, Öffnung mit einem achsparallelen
      Quadrat der Seite s (px); was wegfällt, ist schmaler als s; davon zählt nur, was selbst mindestens 0,3 m tief ist (zweite Öffnung),
      damit flache Nischen und Versprünge des Umrisses keine Mängel werden (neu, 16.12.2026, Parameter schmal; auf etwa eine Rasterweite
      genau, zugunsten des Plans) */
  const SCHMAL_CACHE = new Map();
  function schmalFlaeche(Pv0, s) {
    if (!N2) return schmalFlaecheRechnen(Pv0, s);
    const L0 = typeof Pv0[0][0] === "number" ? [Pv0] : Pv0;
    const key = PX_M + "|" + s + "|" + L0.map(Pv => Pv.map(p => p[0].toFixed(3) + "," + p[1].toFixed(3)).join(";")).join("/");
    let v = SCHMAL_CACHE.get(key);
    if (v === undefined) { if (SCHMAL_CACHE.size > 50000) SCHMAL_CACHE.clear(); v = schmalFlaecheRechnen(Pv0, s); SCHMAL_CACHE.set(key, v); }
    return v;
  }
  function schmalFlaecheRechnen(Pv0, s) {
    const L0 = typeof Pv0[0][0] === "number" ? [Pv0] : Pv0, alle = L0.flat();
    const h = 0.05 * PX_M, xs = alle.map(p => p[0]), ys = alle.map(p => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys);
    const nx = Math.max(1, Math.ceil((Math.max(...xs) - x0) / h)), ny = Math.max(1, Math.ceil((Math.max(...ys) - y0) / h)), A = new Uint8Array(nx * ny);
    const innen1 = (Pv, x, y) => { let c = false; for (let i = 0, n = Pv.length; i < n; i++) { const a = Pv[i], b = Pv[(i + 1) % n];
      if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
    const innen = (x, y) => L0.some(Pv => innen1(Pv, x, y));
    for (let i = 0; i < ny; i++) for (let j = 0; j < nx; j++) if (innen(x0 + (j + 0.5) * h, y0 + (i + 0.5) * h)) A[i * nx + j] = 1;
    const fenster = (B, achse, alle, vor, k) => {
      const C = new Uint8Array(nx * ny), L = achse ? ny : nx, M2 = achse ? nx : ny, at = (u, v) => (achse ? v * nx + u : u * nx + v);
      for (let u = 0; u < M2; u++) {
        const S = new Int32Array(L + 1); for (let v = 0; v < L; v++) S[v + 1] = S[v] + B[at(u, v)];
        for (let v = 0; v < L; v++) { const a = vor ? v : v - k + 1, b = vor ? v + k - 1 : v, lo = Math.max(0, a), hi = Math.min(L - 1, b), z = hi >= lo ? S[hi + 1] - S[lo] : 0;
          C[at(u, v)] = alle ? (a >= 0 && b < L && z === k ? 1 : 0) : (z > 0 ? 1 : 0); }
      }
      return C;
    };
    const oeffne = (B, k) => fenster(fenster(fenster(fenster(B, 0, true, true, k), 1, true, true, k), 0, false, false, k), 1, false, false, k);
    const O = oeffne(A, Math.max(1, Math.floor(s / h + 1e-9) - 1)), W = new Uint8Array(A.length);
    for (let q = 0; q < A.length; q++) W[q] = A[q] && !O[q] ? 1 : 0;
    // nur schmale Bereiche, die selbst ≥ 0,3 m tief sind (Arme); flache Nischen und Versprünge des Umrisses zählen nicht
    const T = oeffne(W, Math.round(0.3 / 0.05)); let weg = 0; for (let q = 0; q < T.length; q++) weg += T[q];
    return weg * h * h;
  }

  /** Schmale Fläche eines Raums (m²) über das hinaus, was sein Vorbild hat (höchstens Original; neu, 16.12.2026, Parameter schmal).
      Gemessen mit der Mindestbreite des Hauptteils samt Wand; ohne Vorbild ist nichts erlaubt. Das Vorbild je Programm, Raum und Feld
      wird einmal gerechnet. */
  const SCHMAL_VORBILD = new WeakMap();                                 // je Vorbild eines Raums (Feld der Rechtecke): {s|PX_M: m²}
  function schmalUeber(programm, P, r, T) {
    const s = mbTeil(P, r, 0) * PX_M + (WAND && !(P[r][4] || {}).fest ? WAND : 0), vieleck = q => q.poly || [[q.x1, q.y1], [q.x2, q.y1], [q.x2, q.y2], [q.x1, q.y2]];
    const ist = schmalFlaeche(T.map(vieleck), s) / (PX_M * PX_M);
    if (ist < 0.5) return 0;
    const V = programm && PROGRAMME[programm] && PROGRAMME[programm].vorbild && PROGRAMME[programm].vorbild[r];
    if (!V || !V.length) return ist;
    const key = PX_M + "|" + s; let C = SCHMAL_VORBILD.get(V); if (!C) SCHMAL_VORBILD.set(V, C = new Map());
    if (!C.has(key)) C.set(key, schmalFlaeche(V.map(q => [[q[0] * PX_M, q[1] * PX_M], [q[2] * PX_M, q[1] * PX_M], [q[2] * PX_M, q[3] * PX_M], [q[0] * PX_M, q[3] * PX_M]]), s) / (PX_M * PX_M));
    return Math.max(0, ist - C.get(key));
  }

  /** Wände verschieben (neu, Nachbesserung am fertigen Plan; Zug nach Merrell, Schkufza und Koltun 2010, hier vereinfacht nachgebaut):
      am abgeleiteten, überlappungsfreien Plan eine Kante eines Raums samt aller Kanten, die auf derselben Linie an sie grenzen, um d
      verschieben – der Plan bleibt lückenlos. Feste Räume bleiben. Angenommen wird, was f3 nicht verschlechtert (bei weiter nur
      Schritte, die gültig bleiben). Ergebnis: Individuum aus den Planrechtecken. Schalter „wand“. */
  /** Planrechtecke als Individuum (je Rechteck ein Gen, Treppe und feste Räume behalten ihre Merkmale) */
  const planAlsInd = (R, ind) => { const G = new Map((ind ? ind.g : []).map(g => [g.id, g]));   // Anker und Bündigkeit der Raumteile bleiben (sonst gälten vorgegebene Teile als L-Schenkel)
    return { g: R.filter(q => !q.zusatz).map(q => { const g0 = G.get(q.id); return Object.assign(gen(q.id, (q.x1 + q.x2) / 2, (q.y1 + q.y2) / 2, q.x2 - q.x1, q.y2 - q.y1, null, 0.4, 0, q.r), q.tr ? { tr: true, zg: q.zg, zh: q.zh } : q.fp ? { fp: true } : {}, g0 ? { bd: g0.bd, an: g0.an, ms: g0.ms, mb: g0.mb } : {}); }), fo: 0, fd: 0 }; };
  /** Kante „seite“ (0 oben, 1 rechts, 2 unten, 3 links) des Rechtecks q samt aller Kanten, die auf derselben Linie an dieser Stelle
      anliegen, um d px verschieben – der Plan bleibt lückenlos. null, wenn ein fester Raum betroffen wäre oder ein Rechteck entartet. */
  function kanteSchieben(R, q, seite, d) {
    const tol = 1, waag = seite % 2 === 1, kante = [q.y1, q.x2, q.y2, q.x1][seite];
    const lo = waag ? q.y1 : q.x1, hi = waag ? q.y2 : q.x2;
    const C = R.map(u => Object.assign({}, u));
    for (const u of C) {
      for (const k of (waag ? ["x1", "x2"] : ["y1", "y2"])) {
        if (Math.abs(u[k] - kante) > tol) continue;
        const ulo = waag ? u.y1 : u.x1, uhi = waag ? u.y2 : u.x2;
        if (Math.min(hi, uhi) - Math.max(lo, ulo) <= 0 && u.id !== q.id) continue;   // nur Kanten, die an dieser Stelle anliegen
        if (FEST.has(u.id) || u.fp) return null;
        u[k] += d;
      }
      if (u.x2 - u.x1 < 2 || u.y2 - u.y1 < 2 || u.x1 < -0.5 || u.y1 < -0.5 || u.x2 > BREITE + 0.5 || u.y2 > HOEHE + 0.5) return null;
    }
    return C;
  }
  function wandSchieben(ind, paare, programm, zufall, versuche, weiter) {
    let R = grundriss(ind, 300, TEILE_PX).map(q => Object.assign({}, q)), w = planPruefung(planAlsInd(R, ind), paare, programm);
    for (let v = 0; v < versuche && (weiter || !w.gueltig) && !fristUm(); v++) {
      const q = R[zufall.ganz(R.length)], seite = zufall.ganz(4), d = (zufall() * 2 - 1) * PX_M * (0.6 * (1 - v / versuche) + 0.05);
      if (FEST.has(q.id) || q.fp) continue;
      const C = kanteSchieben(R, q, seite, d);
      if (!C) continue;
      const wc = planPruefung(planAlsInd(C, ind), paare, programm);
      if (wc.f3 <= w.f3 && (!weiter || !w.gueltig || wc.gueltig)) { R = C; w = wc; }
    }
    const I = planAlsInd(R, ind); I.fo = ueberlappung(I); I.f3 = w.f3;
    return { ind: I, wert: w };
  }

  /** Flächenausgleich (neu, 25.11.2026): Die Programme der Siza-Häuser füllen das Feld genau (Summe der Raumflächen = Feld), und jeder
      Raum braucht 95 % seiner Fläche – wächst ein Raum über sein Maß, fehlt es dem Nachbarn. Hier wird gezielt nachgeholfen: für jeden zu
      kleinen Raum jede seiner Wände (mit allen Wänden auf derselben Linie) um genau so viel nach außen geschoben, wie ihm bis 97 % fehlt
      (auch 60 % und 140 % davon), bei zu schmalen Räumen die Wände quer zur kurzen Seite um die fehlende Breite; übernommen wird je
      Runde der Zug, der f3 am meisten senkt. Ergebnis: Individuum aus den Planrechtecken. */
  function flaecheAusgleichen(ind, paare, programm, runden) {
    const P = PROGRAMME[programm].raeume;
    let R = grundriss(ind, 300, TEILE_PX).map(q => Object.assign({}, q)), w = planPruefung(planAlsInd(R, ind), paare, programm);
    const wert = wv => wv.f3 - (wv.aehnlich == null ? 0 : NAEHE * 20 * (1 - wv.aehnlich));   // Gültigkeit zuerst: ohne den Nähe-Anteil (neu, 25.11.2026)
    for (let n = 0; n < (runden || 10) && !w.gueltig && !fristUm(); n++) {
      const klein = [...new Set(w.raeume.filter(x => x.zuKlein).map(x => x.raum))];
      if (!klein.length) break;
      let best = null;
      const besser = wc => wert(wc) < (best ? wert(best.w) : wert(w)) - 1e-6;
      for (const raum of klein) {
        const fehl = (P[raum][2] * 0.97 - w.raeume.find(x => x.raum === raum).flaeche) * PX_M * PX_M;   // px² bis 97 %
        for (const q of R.filter(u => u.r === raum && !u.fp && !u.zusatz)) for (let seite = 0; seite < 4; seite++) {
          const len = seite % 2 ? q.y2 - q.y1 : q.x2 - q.x1, nach = seite === 0 || seite === 3 ? -1 : 1;
          if (len < 1) continue;
          for (const f of [1, 0.6, 1.4]) {
            const C = kanteSchieben(R, q, seite, nach * f * fehl / len); if (!C) continue;
            const wc = planPruefung(planAlsInd(C, ind), paare, programm);
            if (besser(wc)) best = { R: C, w: wc };
          }
        }
      }
      for (const x of w.raeume.filter(x => x.zuSchmal)) {                // zu schmale Rechtecke: die Wände quer zur kurzen Seite um die fehlende Breite
        const q = R.find(u => u.id === x.id); if (!q || q.fp || q.zusatz) continue;
        const fehlB = ((x.mb != null ? x.mb : (P[x.raum][3] || 0)) - x.breite) * PX_M + 0.5, quer = q.x2 - q.x1 <= q.y2 - q.y1;
        for (const seite of quer ? [1, 3] : [0, 2]) for (const f of [1, 0.5]) {
          const C = kanteSchieben(R, q, seite, (seite === 0 || seite === 3 ? -1 : 1) * f * fehlB); if (!C) continue;
          const wc = planPruefung(planAlsInd(C, ind), paare, programm);
          if (besser(wc)) best = { R: C, w: wc };
        }
      }
      if (!best) break;
      R = grundriss(planAlsInd(best.R, ind), 300, TEILE_PX).map(q => Object.assign({}, q)); w = best.w;   // Restflächen neu ableiten
    }
    const I = planAlsInd(R, ind); I.fo = ueberlappung(I); I.f3 = w.f3;
    return { ind: I, wert: w };
  }

  /** Örtliche Nachbesserung (memetisch): einzelne Räume ein wenig verschieben oder ihre Proportion ändern, behalten, was f3 nicht
      verschlechtert; Schrittweite nimmt ab. Bricht ab, sobald der Plan gültig ist. */
  function nachbessern(ind, paare, programm, zufall, versuche, sym, fest, starr, weiter) {
    // weiter (Rekonstruktion): auch einen gültigen Plan weiter verbessern; angenommen wird nur, was gültig bleibt und f3 (mit Nähe) senkt
    let best = kopie(ind), w = planPruefung(best, paare, programm);
    const mitTreppe = ind.g.some(g => g.tr && g.zg);
    for (let v = 0; v < versuche && (weiter || !w.gueltig) && !fristUm(); v++) {
      const c = kopie(best), g = c.g[zufall.ganz(c.g.length)], s = 20 * (1 - v / versuche) + 2, art = zufall.ganz(mitTreppe ? 4 : 3);
      if (art === 0) g.x += (zufall() * 2 - 1) * s; else if (art === 1) g.y += (zufall() * 2 - 1) * s; else if (art === 2) setzeBreite(g, g.w + (zufall() * 2 - 1) * s); else treppeZugang(c, paare, 1, zufall);   // Treppe (neu): an den Zugang legen
      formen(c, starr);
      if (sym) symmetrisiere(c, sym, g.id);
      formen(c, starr); fixiere(c, fest);
      const wc = planPruefung(c, paare, programm);
      if (wc.f3 <= w.f3 && (!weiter || !w.gueltig || wc.gueltig)) { best = c; w = wc; }
    }
    best.fo = ueberlappung(best); best.f3 = w.f3;
    return { ind: best, wert: w };
  }

  /** Ähnlichkeit zum Vorbild (neu): je Raum Überdeckung (Schnitt / Vereinigung) seiner Planfläche mit der Fläche im Vorbild
      (PROGRAMME[…].vorbild: je Raum Rechtecke in m), gemittelt über die Räume; Raster 0,25 m. 1 = deckungsgleich. */
  function aehnlichkeit(ind, programm, R) {
    const V = programm && PROGRAMME[programm].vorbild; if (!V) return null;
    R = R || grundriss(ind, 300, TEILE_PX);
    const m = 1 / PX_M, je = [];
    const schnitt = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
    const fl = a => (a[2] - a[0]) * (a[3] - a[1]);
    // Gespiegelte Grundrisse gelten als gleich (Reinhard 23.11.2026): Vergleich mit dem Plan selbst und seinen Spiegelungen
    // links/rechts, vorn/hinten und beiden; es zählt die beste Lage
    const B = BREITE * m, H = HOEHE * m;
    const lagen = [[false, false], [true, false], [false, true], [true, true]];
    // neu (27.11.2026, Schalter dreh90): bei annähernd quadratischem Feld (Seiten höchstens 15 % verschieden) auch um 90° gedreht
    // (Plan an der Diagonale gespiegelt und auf das Feld gestreckt, dazu seine Spiegelungen) – es zählt die beste der acht Lagen
    const quadrat = DREH90 && Math.abs(B - H) <= 0.15 * Math.max(B, H);
    if (quadrat) lagen.push([false, false, true], [true, false, true], [false, true, true], [true, true, true]);
    let best = null;
    for (const [sx, sy, tr] of lagen) {
      const je = [];
      for (let raum = 0; raum < V.length; raum++) {
        const P = R.filter(q => q.r === raum).map(q => { let x1 = q.x1 * m, x2 = q.x2 * m, y1 = q.y1 * m, y2 = q.y2 * m;   // Teile eines Raums überlappen sich nach dem Teilen nicht
          if (tr) [x1, y1, x2, y2] = [y1 * B / H, x1 * H / B, y2 * B / H, x2 * H / B];
          return [sx ? B - x2 : x1, sy ? H - y2 : y1, sx ? B - x1 : x2, sy ? H - y1 : y2]; });
        let s_ = 0; for (const a of P) for (const b of V[raum]) s_ += schnitt(a, b);
        const u = P.reduce((q, a) => q + fl(a), 0) + V[raum].reduce((q, b) => q + fl(b), 0) - s_;
        je.push(u > 0 ? s_ / u : 0);
      }
      const mittel = je.reduce((q, v) => q + v, 0) / je.length;
      if (!best || mittel > best.mittel) best = { mittel, je, gespiegelt: { x: sx, y: sy }, gedreht: !!tr };
    }
    return best;
  }


  /** Mittlerer Abstand der Raummittelpunkte zweier Pläne in m (Maß der Verschiedenheit) */
  function planAbstand(A, B) {
    // gespiegelte Pläne gelten als gleich (wie bei der Ähnlichkeit): kleinster Abstand über Plan, links/rechts, vorn/hinten, beides
    let best = Infinity;
    for (const [sx, sy] of [[false, false], [true, false], [false, true], [true, true]]) {
      let s = 0, n = 0;
      for (const a of A) {
        const b = B.find(q => q.id === a.id); if (a.zusatz || !b) continue;   // Restflächen (zusatz) zählen nicht
        n++;
        const bx = (b.x1 + b.x2) / 2, by = (b.y1 + b.y2) / 2;
        s += Math.hypot((a.x1 + a.x2) / 2 - (sx ? BREITE - bx : bx), (a.y1 + a.y2) / 2 - (sy ? HOEHE - by : by));
      }
      best = Math.min(best, s / Math.max(1, n) / PX_M);
    }
    return best;
  }
  /** Maximin: erst der früheste Treffer, dann jeweils der, dessen kleinster Abstand zu den gewählten am größten ist */
  function waehleVerschiedene(treffer, n) {
    if (treffer.length <= n) return treffer.slice();
    const W = [treffer[0]], rest = treffer.slice(1);
    while (W.length < n) {
      let bi = 0, bd = -1;
      rest.forEach((t, i) => { const d = Math.min(...W.map(w => planAbstand(t.plan, w.plan))); if (d > bd) { bd = d; bi = i; } });
      W.push(rest.splice(bi, 1)[0]);
    }
    return W;
  }

  /** Suche nach gültigen Grundrissen: viele kurze Läufe mit neuen Saaten (Neustart statt Stillstand), jeder Lauf endet beim
      ersten gültigen Elter oder nach „generationen“; dann werden die drei besten Eltern nachgebessert. Gesammelt wird bis
      „ziel“ Treffer (Voreinstellung doppelt so viele wie gewünscht, damit Maximin wählen kann) oder „laeufe“ Läufe.
      Zufallsquelle: neueZufall(saat). sucheWeiter rechnet höchstens „budget“ Generationen und kehrt dann zurück (Zeitscheiben). */
  function sucheNeu(param, neueZufall, o) {
    o = Object.assign({ anzahl: 3, saat: 1, generationen: 200, pruefen: 10, versuche: 800, laeufe: 400 }, o);
    return { param: Object.assign({}, STANDARD, param), neueZufall, o, ziel: o.ziel || o.anzahl * 2, saat: o.saat, laeufe: 0,
             generationen: 0, lauf: null, treffer: [], doppelt: 0, fertig: false };
  }
  /** Haus (neu): passendes Obergeschoss zu einem EG-Plan – Treppe und Hof aus diesem Plan fest, die Eltern des OG (bzw. die
      gegebenen Kandidaten) daraufhin prüfen, bei nachbessern örtlich verbessern. Ergebnis {ind, wert, fest, eltern} oder null. */
  function ogPassend(z, egInd, o) {
    const O = z.og, fest = ogFest(z, egInd), K = (o && o.kandidaten) || O.eltern.slice().sort((a, b) => a.f3 - b.f3);
    setzeFeld(O.feld); FEST = new Set(fest.map(f => f[0]));
    let best = null;
    for (const e of K) {
      let c = kopie(e); fixiere(c, fest); let w = planPruefung(c, O.paare, O.programm);
      if (!w.gueltig && o && o.nachbessern) { const r = nachbessern(c, O.paare, O.programm, o.zuf, o.versuche, O.sym, fest, O.starr, false); c = r.ind; w = r.wert; }
      if (!w.gueltig && AUSGLEICH && knapp(w)) { const r = flaecheAusgleichen(c, O.paare, O.programm); if (r.wert.gueltig) { c = r.ind; w = r.wert; } }
      if (w.gueltig && (!best || (w.aehnlich != null && w.aehnlich > best.wert.aehnlich))) { best = { ind: c, wert: w, fest, eltern: O.eltern.map(kopie) }; if (!(o && o.alle)) break; }
    }
    if (best && o && o.weiter) { const r = nachbessern(best.ind, O.paare, O.programm, o.zuf, o.versuche, O.sym, fest, O.starr, true); if (r.wert.gueltig && r.wert.f3 <= best.wert.f3) Object.assign(best, { ind: r.ind, wert: r.wert }); }
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    return best;
  }
  const hausAehnlich = (w, og) => og ? (w.aehnlich + og.wert.aehnlich) / 2 : w.aehnlich;
  /** Kandidat K4 der Grundrissstudie (Runde D1, 5.12.2026): Ruin & Recreate (Schrimpf et al. 2000) statt Neustart. Regler ruin =
      Zahl der Zyklen je Lauf (0 = aus, wie bisher). Endet ein Lauf ohne Treffer, werden aus dem besten Elter die Räume mit verletzten
      Regeln (fehlende Tür, zu klein, zu schmal) und je ein Nachbar genommen – höchstens die Hälfte der Räume – und neu eingesetzt:
      jeder Raum als Ganzes (alle Teile um denselben Versatz) nahe der Mitte seiner übrigen Partner, mit Streuung. Die Eltern sind der
      beste Elter selbst und μ − 1 verschieden neu eingesetzte Kopien; dann läuft derselbe Lauf die halbe Generationenzahl weiter. */
  function ruinieren(z, zuf) {
    const b = z.eltern.reduce((a, e) => (e.f3 < a.f3 ? e : a), z.eltern[0]);
    const R = grundriss(b, PLAN_DURCHGAENGE, TEILE_PX), w = planPruefung(b, z.paare, z.programm), T = tueren(R, z.paare, TUER_PX);
    const hat = new Set(T.map(t => t.a + "," + t.b)), V = new Set(), fest = new Set((z.fest || []).map(f => f[0]));
    for (const [a, c] of z.paare) if (!hat.has(a + "," + c)) { V.add(a); if (c >= 0) V.add(c); }
    for (const x of w.raeume) if (x.zuKlein || x.zuSchmal) V.add(x.raum);
    const nb = r => z.paare.filter(q => q.includes(r)).map(q => (q[0] === r ? q[1] : q[0])).filter(x => x >= 0);
    for (const r of [...V]) { const N = nb(r); if (N.length) V.add(N[zuf.ganz(N.length)]); }
    const beweglich = r => b.g.some(g => g.r === r && !fest.has(g.id) && !FEST.has(g.id));
    let L = [...V].filter(beweglich);
    for (let i = L.length - 1; i > 0; i--) { const j = zuf.ganz(i + 1); [L[i], L[j]] = [L[j], L[i]]; }
    L = L.slice(0, Math.max(2, Math.ceil(z.nRaeume / 2)));
    const raus = new Set(L), streu = (BREITE + HOEHE) / 8;
    const mitte = (c, r) => { const Q = c.g.filter(g => g.r !== r && !raus.has(g.r) && nb(r).includes(g.r)); if (!Q.length) return null;
      return { x: Q.reduce((s, g) => s + g.x, 0) / Q.length, y: Q.reduce((s, g) => s + g.y, 0) / Q.length }; };
    const neu = [kopie(b)];
    while (neu.length < z.mu) {
      const c = kopie(b);
      for (const r of L) {
        const G = c.g.filter(g => g.r === r), haupt = G.find(g => g.id === r) || G[0], m = mitte(c, r) || { x: zuf() * BREITE, y: zuf() * HOEHE };
        const dx = m.x + (zuf() * 2 - 1) * streu - haupt.x, dy = m.y + (zuf() * 2 - 1) * streu - haupt.y;
        for (const g of G) { g.x = Math.min(BREITE - g.w / 2, Math.max(g.w / 2, g.x + dx)); g.y = Math.min(HOEHE - g.h / 2, Math.max(g.h / 2, g.y + dy)); g.vx = 0; g.vy = 0; }
      }
      formen(c, z.starr); symmetrisiere(c, z.sym, -1); formen(c, z.starr); fixiere(c, z.fest);
      neu.push(c);
    }
    for (const c of neu) { bewerte(c); c.fd = distanzen(c, z.paare, z.rlap); c.f3 = planPruefung(c, z.paare, z.programm).f3; }
    z.eltern = neu;
  }
  /** Ein Geschoss eine Generation weiter in der Suche: prüfen, bei Rekonstruktion den ähnlichsten gültigen Plan merken, am Ende
      nachbessern. Ergebnis {fertig, treffer} (treffer null: Lauf ohne gültigen Plan). P hält den Stand der Phase (bester). */
  function etageSchritt(S, P, zz, zuf) {
    schritt(zz, S.param); S.generationen++;                              // schritt setzt das Feld des Laufs
    const rek = +S.param.naehe > 0 && zz.programm && PROGRAMME[zz.programm].vorbild;
    let treffer = null;
    const haus = !!zz.og;
    // neu (Schalter knapp): auch bei Wohnungen den Flächenausgleich versuchen, je Prüfung nur beim Elter mit dem kleinsten f3, länger (25 Runden)
    const eKnapp = KNAPP && !haus ? zz.eltern.reduce((a, b) => (b.f3 < a.f3 ? b : a), zz.eltern[0]) : null;
    if (zz.t % S.o.pruefen === 0) for (const e of zz.eltern) {
      let w = planPruefung(e, zz.paare, zz.programm), eg = e;
      if (!w.gueltig && AUSGLEICH && (haus || e === eKnapp) && knapp(w)) { const r = flaecheAusgleichen(e, zz.paare, zz.programm, haus ? undefined : 25); if (r.wert.gueltig) { eg = r.ind; w = r.wert; } }
      if (!w.gueltig) continue;
      let og = null;
      if (haus) { og = ogPassend(zz, eg, { kandidaten: [e.og] }); if (!og) { if (!P.egGueltig) P.egGueltig = { ind: kopie(eg), wert: w, nachgebessert: false }; continue; } }   // Haus: nur mit gültigem OG
      if (!rek) { treffer = { ind: kopie(eg), wert: w, og, nachgebessert: false }; break; }
      if (!P.bester || hausAehnlich(w, og) > hausAehnlich(P.bester.wert, P.bester.og)) P.bester = { ind: kopie(eg), wert: w, og, nachgebessert: false, t: zz.t };   // Rekonstruktion: bis zum Ende laufen, ähnlichsten gültigen merken
    }
    if (rek && zz.t >= S.o.generationen && P.bester) {                    // ähnlichsten gültigen Plan zum Schluss noch nachbessern
      const nb = nachbessern(P.bester.ind, zz.paare, zz.programm, zuf, S.o.versuche, zz.sym, zz.fest, zz.starr, true);
      treffer = nb.wert.gueltig && nb.wert.f3 <= P.bester.wert.f3 ? { ind: nb.ind, wert: nb.wert, og: P.bester.og, nachgebessert: true } : P.bester;
      if (haus) {                                                         // Haus: OG zum (nachgebesserten) EG einpassen und selbst nachbessern
        const og = ogPassend(zz, treffer.ind, { kandidaten: [P.bester.og.ind], nachbessern: true, weiter: true, zuf, versuche: S.o.versuche });
        treffer = og ? Object.assign({}, treffer, { og }) : P.bester;
      }
      if (S.param.wand) { const w2 = wandSchieben(treffer.ind, zz.paare, zz.programm, zuf, S.o.versuche, true); if (w2.wert.gueltig && w2.wert.f3 <= treffer.wert.f3) treffer = { ind: w2.ind, wert: w2.wert, nachgebessert: true }; }
    }
    if (!treffer && zz.t >= S.o.generationen) {
      for (const e of zz.eltern.slice().sort((a, b) => a.f3 - b.f3).slice(0, 3)) {
        const r = nachbessern(e, zz.paare, zz.programm, zuf, S.o.versuche, zz.sym, zz.fest, zz.starr);
        if (!r.wert.gueltig && AUSGLEICH && (haus || KNAPP) && knapp(r.wert)) { const a = flaecheAusgleichen(r.ind, zz.paare, zz.programm, haus ? undefined : 25); if (a.wert.gueltig) { r.ind = a.ind; r.wert = a.wert; } }
        if (r.wert.gueltig && haus) {                                     // Haus: erst das eigene OG des Individuums nachbessern
          const og = ogPassend(zz, r.ind, { kandidaten: [e.og], nachbessern: true, zuf, versuche: S.o.versuche });
          if (og) { treffer = { ind: r.ind, wert: r.wert, og, nachgebessert: true }; break; }
          if (!P.egGueltig) P.egGueltig = { ind: r.ind, wert: r.wert, nachgebessert: true };
          continue;
        }
        if (r.wert.gueltig) { treffer = { ind: r.ind, wert: r.wert, nachgebessert: true }; break; }
        if (S.param.wand) { const r2 = wandSchieben(r.ind, zz.paare, zz.programm, zuf, S.o.versuche); if (r2.wert.gueltig) { treffer = { ind: r2.ind, wert: r2.wert, nachgebessert: true }; break; } }
      }
      if (!treffer && haus && P.egGueltig) treffer = P.egGueltig;          // Haus: gültiges EG ohne passendes OG → eigene OG-Läufe
      if (!treffer && !haus && +S.param.ruin > 0 && (zz.rr || 0) < +S.param.ruin) {   // Kandidat K4: Ruin & Recreate statt Neustart
        ruinieren(zz, zuf); zz.rr = (zz.rr || 0) + 1; zz.t = Math.round(S.o.generationen / 2);
        return { fertig: false, treffer: null };
      }
      return { fertig: true, treffer };
    }
    return { fertig: !!treffer, treffer };
  }
  /** Obergeschoss zu einem EG-Plan (Haus): neuer Lauf, Treppe und Luftraum fest aus dem EG-Plan */
  function ogZustand(z, egInd, param, zuf) {
    const O = erzeuge(ogParam(param), zuf);
    O.fest = ogFest(z, egInd, O); FEST = new Set(O.fest.map(f => f[0]));
    for (const e of O.eltern) { fixiere(e, O.fest); bewerte(e); e.fd = distanzen(e, O.paare, O.rlap); e.f3 = planPruefung(e, O.paare, O.programm).f3; }
    return O;
  }
  /** Suche (Haus, neu 25.11.2026): erst das EG (eigener Lauf ohne OG), dann zu jedem gültigen EG ein eigener OG-Lauf mit Treppe und Hof
      dieses EG; ein Treffer ist nur ein Haus mit beiden gültigen Geschossen */
  let AUSGLEICH = true;                                                  // Flächenausgleich in der Haussuche (neu, 25.11.2026; nur Häuser, Palladio und dichte Packung bleiben wie abgestimmt)
  const knapp = w => w.fehlt === 0 && w.treppe < 0.05 && w.ue < 0.05 && w.lform < 0.02 && (!FUNKTION || !(w.funk >= 0.01)) && !(w.aus >= 0.01);   // nur Fläche oder Breite fehlen
  const OG_VERSUCHE = 3;                                                 // Läufe für das OG je gültigem EG
  /** Kandidat E1 (Grundrissstudie D2): Wettlauf paralleler Läufe (Successive Halving, Jamieson & Talwalkar 2016). Statt Läufe nacheinander
      zu rechnen, startet ein Durchgang K Läufe; sie rechnen reihum bis zur Marke G/K Generationen, dann wird die schlechtere Hälfte
      (kleinstes f3 der Eltern) verworfen und die Marke verdoppelt, bis einer die volle Generationenzahl mit Nachbessern erreicht.
      Nur Wohnungen (ohne OG) mit Raumprogramm; Regler „wettlauf“ = K (0/1 = aus, dann unverändert). */
  function wettlaufSchritt(S) {
    const K = Math.max(2, Math.round(+S.param.wettlauf)), G = S.o.generationen;
    let W = S.wl;
    if (!W || !W.laeufe.length) {
      if (S.laeufe >= S.o.laeufe) { S.fertig = true; return; }
      W = S.wl = { laeufe: [], marke: Math.max(1, Math.round(G / K)), i: 0 };
      for (let k = 0; k < K && S.laeufe < S.o.laeufe; k++) {
        const zuf = S.neueZufall(S.saat), L = { saat: S.saat, zuf, z: erzeuge(S.param, zuf), eg: {} };
        S.saat++; S.laeufe++;
        if (!L.z.mindest || L.z.og) { S.fertig = true; S.wl = null; return; }
        W.laeufe.push(L);
      }
    }
    let L = null;
    for (let n = 0; n < W.laeufe.length; n++) {
      const c = W.laeufe[(W.i + n) % W.laeufe.length];
      if (c.z.t < W.marke || W.laeufe.length === 1) { L = c; W.i = (W.i + n + 1) % W.laeufe.length; break; }
    }
    if (!L) {                                                             // alle an der Marke: schlechtere Hälfte verwerfen
      const f = c => Math.min(...c.z.eltern.map(e => e.f3));
      W.laeufe.sort((a, b) => f(a) - f(b)); W.laeufe = W.laeufe.slice(0, Math.ceil(W.laeufe.length / 2));
      W.marke = Math.min(G, W.marke * 2); W.i = 0; return;
    }
    S.lauf = L;                                                           // für Aufrufer, die die Eltern des laufenden Laufs lesen
    const r = etageSchritt(S, L.eg, L.z, L.zuf);
    if (!r.fertig) return;
    W.laeufe = W.laeufe.filter(c => c !== L); W.i = 0;
    if (!r.treffer) return;
    const treffer = r.treffer, z = L.z, plan = grundriss(treffer.ind, 300, TEILE_PX);
    if (S.treffer.some(t => planAbstand(t.plan, plan) < 0.3)) S.doppelt++;
    else S.treffer.push({ saat: L.saat, t: z.t, ind: treffer.ind, eltern: z.eltern.map(kopie), wert: treffer.wert, plan, nachgebessert: treffer.nachgebessert,
                          programm: z.programm, paare: z.paare.map(q => q.slice()), og: null });
    if (S.treffer.length >= S.ziel || (S.treffer.length && S.doppelt >= 2 * (S.o.anzahl || 1))) S.fertig = true;
  }
  function sucheWeiter(S, budget) {
    FRIST = S.param.n2 && S.o.bis ? +S.o.bis : Infinity;                 // Regeln n2: Frist auch innerhalb eines Schritts
    try { return sucheWeiterIn(S, budget); } finally { FRIST = Infinity; }
  }
  function sucheWeiterIn(S, budget) {
    let rest = budget;
    while (!S.fertig && rest > 0) {
      if (fristUm()) { S.zeitAus = true; break; }
      if (+S.param.wettlauf > 1) { rest--; wettlaufSchritt(S); continue; }   // Kandidat E1
      if (!S.lauf) {
        if (S.laeufe >= S.o.laeufe) { S.fertig = true; break; }
        const zuf = S.neueZufall(S.saat);
        S.lauf = { saat: S.saat, zuf, z: erzeuge(S.param, zuf), eg: {}, og: null };
        S.saat++; S.laeufe++;
        if (!S.lauf.z.mindest) { S.fertig = true; S.lauf = null; break; }   // nur mit Raumprogramm und Mindestmaßen
      }
      const L = S.lauf, z = L.z;
      rest--;
      if (!L.og) {
        const r = etageSchritt(S, L.eg, z, L.zuf);
        if (!r.fertig) continue;
        if (!r.treffer) { S.lauf = null; continue; }
        L.egTreffer = r.treffer;
        if (r.treffer.og) L.ogTreffer = r.treffer.og;                    // Haus als Individuum: OG schon gefunden
        else if (z.og) { L.og = { P: {}, z: ogZustand(z, r.treffer.ind, S.param, L.zuf), versuch: 1 }; setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0])); continue; }
      } else {
        const r = etageSchritt(Object.assign({}, S, { param: ogParam(S.param) }), L.og.P, L.og.z, L.zuf); S.generationen++;
        setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
        if (!r.fertig) continue;
        if (!r.treffer && L.og.versuch < OG_VERSUCHE) {                    // OG knapp verfehlt: neuer OG-Lauf zum selben EG
          L.og = { P: {}, z: ogZustand(z, L.egTreffer.ind, S.param, L.zuf), versuch: L.og.versuch + 1 }; setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0])); continue;
        }
        if (!r.treffer) { S.lauf = null; continue; }
        L.ogTreffer = r.treffer;
      }
      const treffer = L.egTreffer, plan = grundriss(treffer.ind, 300, TEILE_PX);
      if (S.treffer.some(t => planAbstand(t.plan, plan) < 0.3)) S.doppelt++;   // fast gleiche (auch gespiegelte) Pläne nur einmal
      else {
        let og = null;
        if (L.ogTreffer) {
          const O = L.og ? L.og.z : z.og, fest = L.ogTreffer.fest || O.fest; setzeFeld(O.feld); FEST = new Set(fest.map(f => f[0]));
          og = { ind: L.ogTreffer.ind, wert: L.ogTreffer.wert, fest, eltern: (L.ogTreffer.eltern || O.eltern).map(kopie), plan: grundriss(L.ogTreffer.ind, 300, TEILE_PX), programm: O.programm, paare: O.paare.map(q => q.slice()), t: z.t };
          setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
        }
        S.treffer.push({ saat: L.saat, t: z.t, ind: treffer.ind, eltern: z.eltern.map(kopie), wert: treffer.wert, plan, nachgebessert: treffer.nachgebessert,
                         programm: z.programm, paare: z.paare.map(q => q.slice()), og });
      }
      S.lauf = null;
      // fertig, wenn genug verschiedene Treffer da sind oder nur noch Gleiche kommen (Rekonstruktion: oft ein einziger Plan)
      if (S.treffer.length >= S.ziel || (S.treffer.length && S.doppelt >= 2 * (S.o.anzahl || 1))) S.fertig = true;
    }
    return S;
  }
  /** Zustand für die Einzelansicht aus einem Treffer: neuer Lauf derselben Saat, Eltern und Generation des Treffers,
      der gefundene Grundriss als erster Elter (so lässt er sich weiterentwickeln und mit der Maus bearbeiten) */
  function zustandAusTreffer(param, T, zufall) {
    const z = erzeuge(Object.assign({}, STANDARD, param), zufall);        // setzt auch das Feld
    z.eltern = [kopie(T.ind), ...T.eltern.slice(0, z.mu - 1).map(kopie)];
    for (const e of z.eltern) { e.fo = ueberlappung(e); e.fd = distanzen(e, z.paare, z.rlap); if (z.mindest) e.f3 = planPruefung(e, z.paare, z.programm).f3; }
    z.t = T.t; z.verlauf = []; z.verlaufD = []; z.dichte = 1; merke(z);
    if (z.og && T.og) {                                                   // Haus: jedes Elter mit OG, der Treffer mit seinem OG und dessen fester Treppe/Hof
      z.eltern.forEach((e, i) => { const q = i === 0 ? T.og.ind : (T.eltern[i - 1] && T.eltern[i - 1].og) || T.og.eltern[i % T.og.eltern.length]; e.og = kopie(q); e.og.fest = i === 0 ? T.og.fest : null; hausBewerten(z, e); });
      z.og.eltern = z.eltern.map(e => e.og); z.og.t = T.t;
    }
    return z;
  }

  /* ---------------------------------------------------------------- Vorbilder (neu): Programme und Fassungen aus Daten-Dateien */
  /** Vorbilder aufnehmen: {programme: {id: {titel, feld, raeume, paare, symmetrie, vorbild}}, fassungen: {id: {programm}}};
      jede Fassung läuft wie ein Grundriss mit Mindestmaßen und den Nachbarschaften des Vorbilds. */
  function registriere(D) {
    if (!D) return;
    Object.assign(PROGRAMME, D.programme || {});
    for (const f of Object.values(D.fassungen || {}))                     // Haus: das Obergeschoss läuft als eigene, versteckte Fassung mit
      if (f.og && !(D.fassungen || {})[f.og]) D.fassungen[f.og] = Object.assign({}, f, { programm: f.og, og: undefined, versteckt: true });
    for (const [id, f] of Object.entries(D.fassungen || {}))
      FASSUNGEN[id] = Object.assign({}, FASSUNGEN.grundriss8, { versteckt: false, programm: f.programm, raeume: PROGRAMME[f.programm].raeume.length, grundrissTopo: "wohnung", mindest: true, lform: 0, naehe: 1, starr: true, cluster: 0, wand: !f.og, taschen: false }, f);   // Vorbilder: rekonstruieren voreingestellt; Wände verschieben bei Wohnungen an (Grundrissstudie 6.12.2026: +7,5 Pp. gültig auf dem Prüfteil; Häuser ungeprüft, daher aus)
  }

  /* ---------------------------------------------------------------- Exakter Löser auf dem Server (neu, 6.12.2026, Grundrissstudie) */
  /** Aufgabe für den CP-SAT-Dienst (dienst/cpsat/api.php, Format von cpsat.py, wie k3a_bruecke.cjs der Grundrissstudie): Feld,
      Raumprogramm, Nachbarschaften und die Genstruktur eines Individuums des Laufs z (Räume, Teile, Anker); der Plan dient nur für
      feste Räume. Nur Wohnungen mit Raumprogramm und Mindestmaßen. Maße in px des Laufs. */
  function aufgabeVon(z, ind) {
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    const prog = PROGRAMME[z.programm], fe = prog.feld || {}, R = grundriss(ind, 300, TEILE_PX), TNg = teilNummern(ind.g);
    const re = g => ({ x1: links(g), y1: oben(g), x2: rechts(g), y2: unten(g) });
    return { px_m: PX_M, breite: BREITE, hoehe: HOEHE, wand: WAND, tuer: TUER_PX + (fe.tuerRand != null ? fe.tuerRand : 0.2) * PX_M,
      eingang: EINGANG ? re(EINGANG) : null, hindernis: HINDERNIS.map(re), schraeg: R.some(q => q.poly), fest: [...FEST],
      raeume: prog.raeume.map(q => ({ a: q[2], mb: q[3] || 0, fest: !!(q[4] && q[4].fest), fassade: !!(q[4] && q[4].fassade), aussen: !!(q[4] && q[4].aussen) })), paare: z.paare.map(q => q.slice()),
      umriss: UMRISS ? UMRISS.map(p => [p[0], p[1]]) : null, fassade: FASSADE.map(k => k.slice()),   // B3c (10.12.2026): für die Fassadenbedingung des Dienstes
      gene: ind.g.map(g => { const r = g.r == null ? g.id : g.r, o = prog.raeume[r][4] || {};
        return Object.assign({ id: g.id, r, tr: !!g.tr }, g.bd != null ? { bd: !!g.bd } : {}, g.an != null ? { an: g.an } : {},
          o.mbTeile ? { mb: mbTeil(prog.raeume, r, TNg.get(g.id)) } : {}); }),   // neu (16.12.2026): Mindestbreite je Teil (cpsat.py: Gen vor Raum)
      plan: R.map(q => Object.assign({ id: q.id, r: q.r, x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2 }, q.zusatz ? { zusatz: true } : {})),
      // Haus (15.12.2026): Treppe mit Zugangskante, Laufhälfte (U-Treppe) und Maßen des Vorbilds in m – der Dienst legt das Podest davor
      treppen: ind.g.filter(g => g.tr && g.zg).map(g => { const v = prog.vorbild && prog.vorbild[g.r] && prog.vorbild[g.r][0];
        return { id: g.id, kante: g.zg, halb: g.zh || null, b: v ? +(v[2] - v[0]).toFixed(4) : null, h: v ? +(v[3] - v[1]).toFixed(4) : null }; }) };
  }
  /** Lösung des Dienstes (Rechtecke je Gen, px) zurück ins Individuum, feste Räume fixieren, prüfen; ungültig und mit wand noch Wände
      verschieben (wie in der Grundrissstudie: CP-SAT 80,8 % gültig auf dem Entwicklungsteil). Ergebnis ein Treffer wie aus der Suche
      (quelle "cpsat") oder null. regler (B3c, 10.12.2026): {funktion, fassadeM} nur für diese Prüfung – mit {funktion: true, fassadeM: 0.9}
      zählt die Fassade in Gültigkeit und Wandverschiebung wie in der Brücke der Grundrissstudie (Lösungen mit Fassadenbedingung).
      Schmale Arme (Parameter schmal) lehnen hier keine Lösung ab (Reinhard König, 16.12.2026): erst wird mit ihnen geprüft und Wände
      verschoben (das repariert manche Arme); bleibt die Lösung nur deshalb ungültig, wird sie ohne sie übernommen, und die Prüfung ohne
      Original (bewohnbar.js, Regeln n) zeigt den Arm als Mangel „zu schmal“. Der Dienst kennt diese Bedingung nicht; im Vergleich auf
      100 Wohnungen des Prüfteils verwarf sie sonst 30 seiner Lösungen. */
  function trefferAusLoesung(z, ind, rechtecke, zufall, wand, versuche, regler) {
    const alt = [FUNKTION, FASSADE_M, AUSSENLAGE, SCHMAL, N2];
    if (regler) { FUNKTION = !!regler.funktion; FASSADE_M = regler.fassadeM != null ? +regler.fassadeM : 1.1;
      AUSSENLAGE = +regler.aussenlage || 0; SCHMAL = !!regler.schmal; N2 = !!regler.n2; }   // Regeln n auch für Lösungen des Dienstes
    try {
      const T = ausLoesung(z, ind, rechtecke, zufall, wand, versuche);
      if (T || !SCHMAL) return T;
      SCHMAL = false; return ausLoesung(z, ind, rechtecke, zufall, wand, versuche);
    } finally { [FUNKTION, FASSADE_M, AUSSENLAGE, SCHMAL, N2] = alt; }
  }
  function ausLoesung(z, ind, rechtecke, zufall, wand, versuche) {
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    const neu = new Map((rechtecke || []).map(q => [q.id, q]));
    const g = ind.g.map(g0 => { const c = Object.assign({}, g0), q = neu.get(g0.id); if (!q) return c;
      const w = q.x2 - q.x1, h = q.y2 - q.y1; return Object.assign(c, { x: (q.x1 + q.x2) / 2, y: (q.y1 + q.y2) / 2, w, h, a: w * h, vx: 0, vy: 0 }); });
    let e = Object.assign(kopie(ind), { g }); fixiere(e, z.fest);
    let w = planPruefung(e, z.paare, z.programm, 300);
    const w0 = w;
    if (!w.gueltig && wand) { const r = wandSchieben(e, z.paare, z.programm, zufall, versuche || 800); if (r.wert.gueltig) { e = r.ind; w = r.wert; } }
    if (!w.gueltig) {                                                     // Diagnose (neu, 18.12.2026): woran die Lösung scheiterte
      const kurz = x => ({ fehlt: x.fehlt, tuer: +x.tuer.toFixed(3), breite: +x.breite.toFixed(3), flaeche: +x.flaeche.toFixed(3), ue: +x.ue.toFixed(3), lform: +x.lform.toFixed(3),
        treppe: +x.treppe.toFixed(3), funk: +(x.funk || 0).toFixed(3), aus: +(x.aus || 0).toFixed(3), schmal: SCHMAL,
        zuSchmal: x.raeume.filter(q => q.zuSchmal).map(q => [q.raum, +q.breite.toFixed(3), q.mb]), zuKlein: [...new Set(x.raeume.filter(q => q.zuKlein).map(q => q.raum))] });
      LETZTE_ABLEHNUNG = { vorher: kurz(w0), nachher: kurz(w) };
      return null;
    }
    bewerte(e); e.fd = distanzen(e, z.paare, z.rlap); e.f3 = w.f3;
    return { saat: 0, t: z.t, ind: e, eltern: z.eltern.map(kopie), wert: w, plan: grundriss(e, 300, TEILE_PX), nachgebessert: false,
             programm: z.programm, paare: z.paare.map(q => q.slice()), og: null, quelle: "cpsat" };
  }
  /** Haus (neu, 15.12.2026): beide Geschosse als eine Aufgabe – das OG reist in „og“ mit, „kopplung“ [EG-Gen, OG-Gen] hält Treppe und
      Luftraum über dem Hof deckungsgleich (wie ogFest); der Dienst löst beide in einem Modell, mit Podest vor jeder Treppe. z ist der
      Zustand des EG mit z.og und z.eltern, ind ein Individuum mit seinem OG (ind.og). */
  function hausAufgabe(z, ind) {
    const a = aufgabeVon(z, ind), O = z.og, fest = ogFest(z, ind);
    const stE = raumMit(z.programm, q => q[4] && q[4].treppe), hofE = raumMit(z.programm, q => q[1] === "Court");
    const stO = raumMit(O.programm, q => q[4] && q[4].treppe), luftO = raumMit(O.programm, q => q[1] === "Open to sky");
    const kopplung = [];
    if (stE >= 0 && stO >= 0) kopplung.push([geneVon(z, stE)[0], geneVon(O, stO)[0]]);
    if (hofE >= 0 && luftO >= 0) { const b = geneVon(O, luftO); geneVon(z, hofE).forEach((id, j) => { if (b[j] != null) kopplung.push([id, b[j]]); }); }
    setzeFeld(O.feld); FEST = new Set(fest.map(f => f[0]));
    const io = kopie(ind.og); fixiere(io, fest);
    a.og = aufgabeVon({ feld: O.feld, fest, programm: O.programm, paare: O.paare }, io);
    a.kopplung = kopplung;
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    return a;
  }
  /** Lösung einer Hausaufgabe zurück: EG wie trefferAusLoesung (erst ohne, dann mit Wände verschieben), dann das OG mit Treppe und
      Luftraum aus dem Plan dieses EG. Ergebnis ein Treffer mit og wie aus der Suche (quelle "cpsat") oder null. */
  function hausAusLoesung(z, ind, rechtecke, ogRechtecke, zufall, versuche, regler) {   // regler (23.12.2026): wie bei trefferAusLoesung, für beide Geschosse
    const T = trefferAusLoesung(z, ind, rechtecke, zufall, false, versuche, regler) || trefferAusLoesung(z, ind, rechtecke, zufall, true, versuche, regler);
    if (!T || !ogRechtecke) return null;
    const O = z.og, fest = ogFest(z, T.ind);
    setzeFeld(O.feld); FEST = new Set(fest.map(f => f[0]));
    const io = kopie(ind.og); fixiere(io, fest);
    const zO = { feld: O.feld, fest, programm: O.programm, paare: O.paare, eltern: O.eltern, t: z.t, rlap: O.rlap };
    const TO = trefferAusLoesung(zO, io, ogRechtecke, zufall, false, versuche, regler) || trefferAusLoesung(zO, io, ogRechtecke, zufall, true, versuche, regler);
    setzeFeld(z.feld); FEST = new Set((z.fest || []).map(f => f[0]));
    if (!TO) return null;
    T.og = { ind: TO.ind, wert: TO.wert, fest, eltern: O.eltern.map(kopie), plan: TO.plan, programm: O.programm, paare: O.paare.map(q => q.slice()), t: z.t };
    return T;
  }

  /* ---------------------------------------------------------------- Maus (Form1.pictureBox1_Mouse*) */
  /** Linke Maustaste über einem Raum der besten Lösung: Raum sperren und in allen Eltern an die Mausposition setzen */
  function ziehe(z, x, y, phase) {
    if (phase === "unten") {
      z.gesperrt = -1;
      const g = beste(z).g.find(q => x >= links(q) && x <= rechts(q) && y >= oben(q) && y <= unten(q));
      if (!g) return false;
      z.gesperrt = g.id;
    }
    if (z.gesperrt < 0) return false;
    setzeFeld(z.feld);
    for (const e of z.eltern) { const g = finde(e, z.gesperrt); if (g) { g.x = x; g.y = y; } formen(e, z.starr); symmetrisiere(e, z.sym, z.gesperrt); formen(e, z.starr); fixiere(e, z.fest); bewerte(e); if (z.mindest) e.f3 = planPruefung(e, z.paare, z.programm).f3; }
    return true;
  }
  /** Maustaste los: Sperre aufheben */
  function loslassen(z) { z.gesperrt = -1; }

  const M = { get BREITE() { return BREITE; }, get HOEHE() { return HOEHE; }, get PX_M() { return PX_M; }, get TUER_PX() { return TUER_PX; }, get TEILE_PX() { return TEILE_PX; },
           setzeFeld, registriere, aehnlichkeit, impfe, klippe, vielFlaeche, streckeIn, streckeT, funktionsmass, aussenmass, mbTeil, teilNummern, schmalFlaeche, get AUSSENLAGE() { return AUSSENLAGE; }, get LETZTE_ABLEHNUNG() { return LETZTE_ABLEHNUNG; }, get SCHMAL() { return SCHMAL; }, get UMRISS() { return UMRISS; }, get HINDERNIS() { return HINDERNIS; }, get FASSADE() { return FASSADE; }, get EINGANG() { return EINGANG; }, get ANSCHLUSS() { return ANSCHLUSS; }, get WAND() { return WAND; }, symmetrisiere, fixiere, PROGRAMME, flaechen, FASSUNGEN, REGLER, STANDARD, rundeBank, normal, gen, kopie, kollision, schnittRechteck, ueberlappung,
           setzeBreite, setzeBreite50, pruefeRand, proportion, abstossen, entwickle, verschiebe, variiereGroesse, variiereGroesseVoll,
           inversion, kreuzung, nachbarn, ringAbstand, zusatzAbstand, zusatzUeberlappung, paarDistanz, distanzen, erfuellt,
           federVektor, federn, aussen, grundriss, tueren, planPruefung, nachbessern, planAbstand, waehleVerschiedene,
           sucheNeu, sucheWeiter, zustandAusTreffer, ogPassend, setzeGrammatik: g => { GRAMMATIK = g || null; }, kanteSchieben, planAlsInd, wandSchieben, rechteck: g => ({ x1: links(g), y1: oben(g), x2: rechts(g), y2: unten(g) }), get FEST() { return FEST; }, kopple, treppeVon, flaecheAusgleichen, setzeAusgleich: v => { AUSGLEICH = !!v; }, setzeTaschen: v => { TASCHEN = !!v; }, setzeFest: f => { FEST = new Set((f || []).map(q => q[0])); }, lMoeglich, lRaeume, variiereAnteil, startPopulation, erzeuge, schritt, aendere, beste, ziehe, loslassen, aufgabeVon, trefferAusLoesung, hausAufgabe, ogFest, hausAusLoesung };
  if (typeof globalThis !== "undefined" && globalThis.KREMLAS_VORBILDER) for (const D of Object.values(globalThis.KREMLAS_VORBILDER)) registriere(D);
  return M;
});
