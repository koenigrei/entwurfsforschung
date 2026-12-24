/* KREMLAS · Tab „Sammlung“: einen Grundriss der Grundrisssammlung (Swiss Dwellings, lab/grundrissstudie/sammlung.html) in die App holen
   (Wunsch Reinhard 28.11.2026: Knopf „Übernehmen zu KREMLAS“ in der Sammlung → Grundriss in der App öffnen und weiter experimentieren).
   Adresse: sammlung/#sd00075003b8 (oder sammlung/?id=sd00075003b8). Daten: Pakete <basis><id[2:5]>.json.gz = {id: Eintrag},
   Eintrag = {titel, titel_en, programm, fassung, ergebnis}; programm im Format von Modell.registriere (Feld als Vieleck mit Fassade/Innen,
   Vorraum, Wand), ergebnis = Plan des Stapellaufs der ganzen Sammlung (Rechtecke in m, Türen), erzeugt in Planungsgrundlagen
   Grundrisse/sammlung/kremlas_sammlung/. Reine Funktionen für Node (Tests) und den Browser; im Browser startet laden() die App erst,
   wenn der Eintrag geladen und registriert ist (app.js wartet auf window.KREMLAS_SAMMLUNG_LADEN).
   UMD: window.KremlasSammlung im Browser, module.exports in Node.
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 28.11.2026 · CC BY 4.0 */
(function (wurzel, fabrik) {
  if (typeof module === "object" && module.exports) module.exports = fabrik();
  else wurzel.KremlasSammlung = fabrik();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  const BASIS = "../../sammlung/daten/kremlas/";                     // von lab/grundrissstudie/kremlas/sammlung/ aus: lab/grundrissstudie/sammlung/daten/kremlas/ (Grundrissstudie, 29.11.2026)
  // laden() nimmt auch mehrere Adressen (erste, die antwortet); getestet 29.11.2026 mit GitLab Pages, Reinhard 30.11.: Daten auf dem eigenen Webspace
  const ID = /^sd[0-9a-f]{10}$/;

  /** Kennung aus der Adresse: ?id=… oder das erste Stück des Hash (#sd…; die Simulation schreibt danach #saat=…&… dahinter) */
  function idAusAdresse(suche, hash) {
    const q = new URLSearchParams((suche || "").replace(/^\?/, "")).get("id");
    if (q && ID.test(q)) return q;
    const h = (hash || "").replace(/^#/, "").split("&")[0];
    if (ID.test(h)) return h;
    const p = new URLSearchParams((hash || "").replace(/^#/, "")).get("id");
    return p && ID.test(p) ? p : null;
  }
  const paketUrl = (basis, id, version) => `${basis}${id.slice(2, 5)}.json.gz` + (version ? "?v=" + encodeURIComponent(version) : "");
  const fassungVon = id => "ks_" + id;

  /** Eintrag als Fassung „ks_<id>“ aufnehmen; Regler (federRunden, starr, cluster …) aus der Fassung des Stapellaufs.
      Haus (zwei Geschosse, seit 28.11.2026): programm_og als „ks_<id>_og“, die Fassung bekommt og (das OG läuft versteckt mit, wie bei Siza).
      Bewohnbarkeit (B3c, 10.12.2026): mit bw (bewohnbar.js) zusätzlich versteckt „ks_<id>_g“ und „ks_<id>_h“ = dasselbe Programm mit den
      Mindestbreiten der Regeln g und h (nur Wohnungen); Regeln n (16.12.2026): dazu „ks_<id>_n“ (Programm n) und „ks_<id>_nh“ (n, darüber h);
      Regeln n2 (19.12.2026): „ks_<id>_n2“ und „ks_<id>_n2h“ (dazu Außenräume mindestens 1,0 m tief).
      Haus mit Regeln n2 (23.12.2026): dieselben Fassungen, jede mit dem passenden Obergeschoss „ks_<id>_og_<r>“ (wie haus_n2.cjs der Sammlung) */
  function registriere(M, id, e, bw) {
    const f = fassungVon(id), prog = Object.assign({}, e.programm);
    if (!prog.titel) prog.titel = e.titel || id;
    if (!prog.titel_en) prog.titel_en = e.titel_en || prog.titel;
    // naehe 0: freie Suche voreingestellt wie in der Grundrissstudie (Reinhard König 7.12.2026); rekonstruieren über den Regler „Nähe zum Vorbild“
    const programme = { [f]: prog }, fassung = Object.assign({}, e.fassung || {}, { programm: f, naehe: 0 });
    if (e.programm_og) { programme[f + "_og"] = Object.assign({ titel: prog.titel + " · OG", titel_en: prog.titel_en + " · UF" }, e.programm_og); fassung.og = f + "_og"; }
    else delete fassung.og;
    const fassungen = { [f]: fassung };
    if (bw) for (const r of ["g", "h", "n", "nh", "n2", "n2h"]) {
      const mit = P => r === "nh" || r === "n2h" ? bw.programmMit(bw.programmMit(P, r.slice(0, -1)), "h") : bw.programmMit(P, r);
      programme[f + "_" + r] = mit(prog);
      fassungen[f + "_" + r] = Object.assign({}, fassung, { programm: f + "_" + r, versteckt: true });
      if (e.programm_og) { programme[f + "_og_" + r] = mit(programme[f + "_og"]); fassungen[f + "_" + r].og = f + "_og_" + r; }
    }
    M.registriere({ programme, fassungen });
    return f;
  }

  /** Plan des Stapellaufs (Rechtecke in m, je Raum r; z = Restfläche) als Individuum: je Rechteck ein Gen, weitere Teile eines Raums
      hängen am ersten (wie kremlas_test/versuch4.cjs, Modus regeln). Das Feld muss gesetzt sein (M.setzeFeld). */
  function indAusPlan(M, plan, programm) {
    const k = M.PX_M, R = programm && M.PROGRAMME[programm] ? M.PROGRAMME[programm].raeume : null;
    const n = R ? R.length : Math.max(...plan.map(q => q.r)) + 1, je = [];
    for (const q of plan.filter(q => !q.z)) (je[q.r] = je[q.r] || []).push(q);   // Reihenfolge wie die Gene: Hauptteil, dann die Teile
    // Kennungen wie Modell.geneListe: Hauptteil = Raumnummer, weitere Teile fortlaufend ab n in der Reihenfolge der Räume;
    // Anker nach opt.anker (Kette, z. B. Flure), sonst am Hauptteil; bündig nach opt.buendig
    const G = []; let weiter = n;
    for (let i = 0; i < je.length; i++) {
      const T = je[i]; if (!T) continue;
      const o = R && R[i] && R[i][4] || {}, ids = [i];
      T.forEach((q, j) => {
        const gid = j ? weiter++ : i; if (j) ids.push(gid);
        const g = M.gen(gid, (q.x1 + q.x2) / 2 * k, (q.y1 + q.y2) / 2 * k, (q.x2 - q.x1) * k, (q.y2 - q.y1) * k, null, 0.4, 0, i);
        if (j) { const a = o.anker && o.anker[j] != null && o.anker[j] >= 0 ? o.anker[j] : 0; g.an = ids[a] != null ? ids[a] : i; g.bd = !!o.buendig; }
        G.push(g);
      });
    }
    return { g: G, fo: 0, fd: 0 };
  }

  /** Startzustand der App mit dem Plan des Stapellaufs als bestem Elter (übrige Eltern zufällig wie bei einem neuen Lauf).
      og (Haus): ergebnis.og = {gene, fest} – das zweite Geschoss genau wie im Stapellauf, die Treppe fest an der Stelle aus dem ersten;
      ohne Gene (Häuser mit Regeln n2, 23.12.2026: nur der Plan) aus den Rechtecken des Plans wie das erste Geschoss.
      regler (ergebnis.regler, Häuser seit 24.12.2026): Regler, mit denen der Plan im Stapellauf aus den Genen entstand (Regeln n2: aussenlage,
      schmal, n2); grundriss() bildet je nach ihnen andere Restflächen, mit ihnen gibt der Start genau den Plan der Einzelansicht */
  function startZustand(M, param, plan, zufall, saat, gueltigImLauf, gene, og, regler) {
    if (regler) param = Object.assign({}, param, regler);
    const z0 = M.erzeuge(Object.assign({}, M.STANDARD, param), zufall(saat));   // setzt Feld, feste Räume und die Regler im Modell
    // Mit den Genen des Stapellaufs (ergebnis.gene, seit 28.11.2026) genau das Individuum des Laufs, sonst aus den Rechtecken des Plans
    let ind = gene && gene.length ? M.kopie({ g: gene, fo: 0, fd: 0 }) : indAusPlan(M, plan, z0.programm); M.fixiere(ind, z0.fest);
    // Der Plan ist das Ergebnis des Wachsens, nicht die Gene: als Gene neu abgeleitet fehlen manchmal einige Hundertstel m² oder die
    // Teile eines Raums liegen nicht mehr bündig. War er im Stapellauf gültig, bessern Flächenausgleich und kurze Nachbesserung das nach.
    let w = M.planPruefung(ind, z0.paare, z0.programm);
    if (gueltigImLauf && !w.gueltig) { const r = M.flaecheAusgleichen(ind, z0.paare, z0.programm, 25); if (r.wert.f3 < w.f3) { ind = r.ind; w = r.wert; } }
    if (gueltigImLauf && !w.gueltig) { const r = M.nachbessern(ind, z0.paare, z0.programm, zufall(saat + 1), 150, z0.sym, z0.fest, z0.starr); if (r.wert.f3 < w.f3) { ind = r.ind; w = r.wert; } }
    const T = { ind, t: 0, eltern: z0.eltern.slice(1) };
    if (z0.og && og && og.gene && og.gene.length) T.og = { ind: M.kopie({ g: og.gene, fo: 0, fd: 0 }), fest: og.fest || null, eltern: z0.og.eltern };
    else if (z0.og && og && og.plan && og.plan.length) T.og = { ind: indAusPlan(M, og.plan, z0.og.programm), fest: og.fest || null, eltern: z0.og.eltern };
    return M.zustandAusTreffer(param, T, zufall(saat));
  }

  /** Haus (23.12.2026, wie planVon in haus_n2.cjs der Sammlung): beide Geschosse eines Haus-Individuums als Pläne in m ({r, x1, y1, x2, y2,
      z, poly?}); og = {ind, fest}; mit n2 bleiben die festen Räume je Geschoss fest wie im Lauf. Danach Feld des EG, keine festen Räume. */
  function hausPlan(M, ind, og, fassung, n2) {
    const r3 = v => +(+v).toFixed(3), F = M.FASSUNGEN[fassung], pE = M.PROGRAMME[F.programm], pO = M.PROGRAMME[M.FASSUNGEN[F.og].programm];
    const festG = (i, p) => i.g.filter(g => ((p.raeume[g.r == null ? g.id : g.r] || [])[4] || {}).fest).map(g => [g.id]);
    const inM = R => R.map(q => Object.assign({ r: q.r, x1: r3(q.x1 / M.PX_M), y1: r3(q.y1 / M.PX_M), x2: r3(q.x2 / M.PX_M), y2: r3(q.y2 / M.PX_M), z: !!q.zusatz },
      q.poly ? { poly: q.poly.map(([x, y]) => [r3(x / M.PX_M), r3(y / M.PX_M)]) } : {}));
    M.setzeFeld(pE.feld); M.setzeFest(n2 ? festG(ind, pE) : null);
    const eg = inM(M.grundriss(ind, 300, M.TEILE_PX));
    M.setzeFeld(pO.feld); M.setzeFest([...(og.fest || []).map(f => [f[0]]), ...(n2 ? festG(og.ind, pO) : [])]);
    const o = inM(M.grundriss(og.ind, 300, M.TEILE_PX));
    M.setzeFeld(pE.feld); M.setzeFest(null);
    return { eg, og: o };
  }

  /** Browser: Eintrag holen und registrieren; Ergebnis {id, fassung, eintrag} oder null (ohne Kennung, nicht gefunden) */
  // Abruf mit Frist (8 s): antwortet der ausgelagerte Server nicht, nimmt laden() die nächste Adresse
  const holen = url => { const a = new AbortController(), t = setTimeout(() => a.abort(), 8000); return fetch(url, { signal: a.signal }).finally(() => clearTimeout(t)); };
  async function ladeJson(url) {                                        // wie Grundrisse/sammlung/site/sammlung.js (Pakete gzip, auch ohne Content-Encoding)
    const r = await holen(url); if (!r.ok) throw new Error(url + ": " + r.status);
    const b = new Uint8Array(await r.arrayBuffer());
    if (b[0] === 0x1f && b[1] === 0x8b) return JSON.parse(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).text());
    return JSON.parse(new TextDecoder().decode(b));
  }
  async function laden(M, basis) {
    const id = idAusAdresse(location.search, location.hash);
    if (!id) return { fehler: "ohne" };
    try { history.replaceState(null, "", location.pathname + "?id=" + id + (/^#sd[0-9a-f]{10}/.test(location.hash) ? location.hash.replace(/^#sd[0-9a-f]{10}&?/, "#") : location.hash)); } catch (e) {}
    const liste = Array.isArray(basis) ? basis : [basis];             // mehrere Adressen: die erste, die antwortet (ausgelagert, dann eigener Server)
    let e, fehler = "keine Adresse", basisOk = null;
    for (const b of liste) {
      let version = "";
      try { version = (await (await holen(b + "version.json?t=" + Date.now())).json()).version || ""; }   // Datenversion gegen den Cache
      catch (x) { if (liste.length > 1) { fehler = String(x); continue; } }
      try { e = (await ladeJson(paketUrl(b, id, version)))[id]; fehler = null; basisOk = b; break; } catch (x) { fehler = String(x); }
    }
    if (fehler) return { id, fehler: "laden", text: fehler };
    if (!e) return { id, fehler: "fehlt" };
    // Bewohnbarkeit (B3c, 10.12.2026): Angaben aus dem Original für die Dienstprüfung (Außenwände, Bäder, offene Küche),
    // Pakete pruefung/<id[2:4]>.json.gz (Grundrisse/sammlung/kremlas_sammlung/pruefung_daten.py); fehlen sie, prüft die App mit feld.kanten
    let pruefung = null;
    const bw = typeof self !== "undefined" && self.KremlasBewohnbar ? self.KremlasBewohnbar : null;
    if (bw) {                                                           // Häuser (23.12.2026): {eg: {k, b, o}, og: {k, b, o}} (haus_pruefdaten.py --web)
      try { const b = basisOk, v = (await (await holen(b + "pruefung/version.json?t=" + Date.now())).json()).version || "";
        pruefung = (await ladeJson(`${b}pruefung/${id.slice(2, 4)}.json.gz` + (v ? "?v=" + encodeURIComponent(v) : "")))[id] || null; } catch (x) { pruefung = null; }
    }
    return { id, fassung: registriere(M, id, e, bw), eintrag: e, pruefung };
  }

  return { BASIS, idAusAdresse, paketUrl, fassungVon, registriere, indAusPlan, startZustand, hausPlan, ladeJson, laden };
});
