/* KREMLAS · Tab „Sammlung“: Seite vorbereiten, Grundriss laden (sammlung_laden.js), dann startet app.js (wartet auf das Versprechen).
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 28.11.2026 · CC BY 4.0 */
(function () {
  "use strict";
  const $ = id => document.getElementById(id);
  const en = () => document.documentElement.lang === "en";
  const proz = v => Math.round(v * 100) + " %";
  // Ohne Grundriss startet die Simulation nicht; Sprache und Hell/Dunkel trotzdem schaltbar (wie sim.js, gemeinsame Einträge im localStorage)
  function knoepfeOhneApp() {
    const merke = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
    const sprache = l => { document.documentElement.lang = l; merke("entwurfsforschung-sprache", l); document.querySelectorAll(".sprache").forEach(b => b.setAttribute("aria-pressed", b.dataset.lang === l)); };
    document.querySelectorAll(".sprache").forEach(b => b.addEventListener("click", () => sprache(b.dataset.lang)));
    const tb = $("theme"), mal = () => { if (tb) tb.textContent = document.documentElement.dataset.theme === "light" ? (en() ? "Dark" : "Dunkel") : (en() ? "Light" : "Hell"); };
    if (tb) tb.addEventListener("click", () => { const th = document.documentElement.dataset.theme === "light" ? "dark" : "light"; document.documentElement.dataset.theme = th; merke("entwurfsforschung-theme", th); mal(); });
    sprache(en() ? "en" : "de"); mal();
  }
  function lage(r) {
    const e = r.eintrag, g = e.ergebnis, P = e.programm, z = $("k-lage");
    const titel = () => (en() ? e.titel_en || P.titel_en || e.titel || P.titel : e.titel || P.titel) || r.id;
    const lauf = () => !g ? (en() ? "not yet reconstructed" : "noch nicht nachgebaut")
      : en() ? `reconstruction of the collection: ${g.gueltig ? "valid" : "not valid"}${g.iou != null ? ", similarity " + proz(g.iou) : ""}`
             : `Nachbau der Sammlung: ${g.gueltig ? "gültig" : "nicht gültig"}${g.iou != null ? ", Ähnlichkeit " + proz(g.iou) : ""}`;
    const mal = () => { $("k-titel").textContent = titel(); $("k-lauf").textContent = lauf(); };
    $("k-zurueck").href = "../../sammlung_einzel.html#" + r.id;
    z.hidden = false; mal();
    document.querySelectorAll(".sprache").forEach(b => b.addEventListener("click", () => setTimeout(mal, 0)));
  }
  window.KREMLAS_SAMMLUNG_LADEN = KremlasSammlung.laden(Modell, KremlasSammlung.BASIS).then(r => {
    window.KREMLAS_SAMMLUNG = r;
    if (!r.fassung) {
      $("k-ohne").hidden = false;
      if (r.fehler !== "ohne") {
        const t = $("k-ohne-text");
        t.innerHTML = `<span lang="de">Den Grundriss <code>${r.id}</code> gibt es im Nachbau der Sammlung nicht (mehrgeschossig, schräge Innenwände oder weniger als drei Räume) oder er ließ sich nicht laden.</span><span lang="en">The floor plan <code>${r.id}</code> is not part of the reconstructed collection (several storeys, slanted inner walls or fewer than three rooms), or it could not be loaded.</span>`;
      }
      knoepfeOhneApp();
      return false;
    }
    $("k-sim").hidden = false; $("loesungen").classList.remove("k-aus");
    lage(r);
    return true;
  });
})();
