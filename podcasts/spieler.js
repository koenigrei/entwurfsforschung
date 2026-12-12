/* Abspieler der Rubrik Podcasts (Wunsch Reinhard König 12.12.2026): ein gemeinsames Audio, Wellenform je Folge (klicken = springen),
   feste Leiste unten, Themenfilter und Suche ohne Abbruch der Wiedergabe, Video und Infografik im Dialog, Anker #<id>. */
(function () {
  "use strict";
  const $ = (s, w) => (w || document).querySelector(s), $$ = (s, w) => [...(w || document).querySelectorAll(s)];
  const W = { de: { spiel: "Abspielen", pause: "Pause", schliessen: "Schließen", original: "Original (PNG)", vor: "Nächste Folge", zurueck: "Vorige Folge" },
              en: { spiel: "Play", pause: "Pause", schliessen: "Close", original: "Original (PNG)", vor: "Next episode", zurueck: "Previous episode" } };
  const sp = () => (document.documentElement.lang === "en" ? "en" : "de");
  const zeit = s => { s = Math.max(0, Math.floor(s || 0)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = String(s % 60).padStart(2, "0");
    return h ? `${h}:${String(m).padStart(2, "0")}:${x}` : `${m}:${x}`; };
  const titel = f => { const t = $$("h2 > span", f).find(e => getComputedStyle(e).display !== "none") || $("h2", f); return t.textContent.trim(); };
  const farbe = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();

  const F = $$(".folge"), audio = new Audio(), L = $("#spieler"), dlg = $("#pod-dialog");
  audio.preload = "metadata";
  let akt = null;                    // aktuelle Audio-Folge
  const TEMPI = [1, 1.25, 1.5, 2];

  /* ---------- Wellenform */
  function zeichne(f) {
    const c = $(".welle", f), p = JSON.parse(f.dataset.peaks), r = window.devicePixelRatio || 1;
    const w = c.clientWidth, h = c.clientHeight; if (!w) return;
    if (c.width !== Math.round(w * r)) { c.width = Math.round(w * r); c.height = Math.round(h * r); }
    const g = c.getContext("2d"); g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h);
    const n = Math.max(20, Math.min(p.length, Math.floor(w / 4))), bw = w / n;
    const anteil = f === akt && audio.duration ? audio.currentTime / audio.duration : (f.dataset.pos ? +f.dataset.pos : 0);
    const an = farbe("--accent-text") || "#9ea0f3", aus = farbe("--line") || "#2a2a2e";
    for (let i = 0; i < n; i++) {
      const v = p[Math.floor(i * p.length / n)], bh = Math.max(2, v * (h - 4));
      g.fillStyle = (i + .5) / n <= anteil ? an : aus;
      g.fillRect(i * bw + 1, (h - bh) / 2, Math.max(1, bw - 2), bh);
    }
  }
  const alleZeichnen = () => F.forEach(zeichne);

  /* ---------- Audio */
  function lade(f) {
    if (akt === f) return;
    if (akt) { akt.classList.remove("aktiv", "spielt"); akt.dataset.pos = audio.duration ? audio.currentTime / audio.duration : 0; zeichne(akt); }
    akt = f; audio.src = f.dataset.src; audio.playbackRate = +(L.dataset.tempo || 1);
    f.classList.add("aktiv"); L.hidden = false;
    const t = $(".titel", L); t.textContent = titel(f); t.href = "#" + f.id;
    $(".gesamt", L).textContent = zeit(+f.dataset.dauer);
    if ("mediaSession" in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: titel(f), artist: "Entwurfsforschung · NotebookLM" });
  }
  function spiele(f, pos) {
    if (f.dataset.typ === "video") return video(f, pos);
    const neu = akt !== f; lade(f);
    const los = () => { if (pos != null) audio.currentTime = pos * (audio.duration || +f.dataset.dauer); audio.play(); };
    if (neu && pos != null) audio.addEventListener("loadedmetadata", los, { once: true }); else los();
  }
  function umschalten(f) { if (akt === f && !audio.paused) audio.pause(); else spiele(f); }
  audio.addEventListener("play", () => { akt.classList.add("spielt"); L.classList.add("spielt"); knopfText(); });
  audio.addEventListener("pause", () => { akt && akt.classList.remove("spielt"); L.classList.remove("spielt"); knopfText(); });
  audio.addEventListener("timeupdate", () => {
    if (!akt) return; zeichne(akt);
    $(".zeit", L).textContent = zeit(audio.currentTime);
    if (audio.duration) $(".lauf", L).value = Math.round(audio.currentTime / audio.duration * 1000);
  });
  audio.addEventListener("ended", () => { const n = nachbar(1); if (n && n.dataset.typ === "audio") spiele(n, 0); });
  function knopfText() {
    const w = W[sp()]; $(".start", L).setAttribute("aria-label", audio.paused ? w.spiel : w.pause);
    $(".zurueck", L).setAttribute("aria-label", w.zurueck); $(".vor", L).setAttribute("aria-label", w.vor);
  }
  const sichtbar = () => F.filter(f => !f.hidden);
  function nachbar(d) { const s = sichtbar(), i = s.indexOf(akt); return i < 0 ? s[0] : s[i + d]; }

  F.forEach(f => {
    $(".spiel", f).addEventListener("click", () => umschalten(f));
    $(".welle", f).addEventListener("click", e => { const r = e.currentTarget.getBoundingClientRect(); spiele(f, (e.clientX - r.left) / r.width); });
  });
  $(".start", L).addEventListener("click", () => akt && umschalten(akt));
  $(".vor", L).addEventListener("click", () => { const n = nachbar(1); if (n) spiele(n, 0); });
  $(".zurueck", L).addEventListener("click", () => {
    if (audio.currentTime > 5) { audio.currentTime = 0; return; } const n = nachbar(-1); if (n) spiele(n, 0); });
  $(".lauf", L).addEventListener("input", e => { if (audio.duration) audio.currentTime = e.target.value / 1000 * audio.duration; });
  $(".tempo", L).addEventListener("click", e => {
    const t = TEMPI[(TEMPI.indexOf(+(L.dataset.tempo || 1)) + 1) % TEMPI.length];
    L.dataset.tempo = t; audio.playbackRate = t; e.currentTarget.textContent = String(t).replace(".", sp() === "de" ? "," : ".") + "×"; });
  document.addEventListener("keydown", e => {
    if (e.code !== "Space" || !akt || dlg.open || /^(INPUT|TEXTAREA|SELECT|BUTTON|SUMMARY|A)$/.test(e.target.tagName)) return;
    e.preventDefault(); umschalten(akt);
  });

  /* ---------- Dialog: Video und Infografik */
  function oeffne(inhalt) {
    leeren(); $(".inhalt", dlg).replaceChildren(...inhalt); $(".schliessen", dlg).setAttribute("aria-label", W[sp()].schliessen); if (!dlg.open) dlg.showModal();
  }
  function video(f, pos) {
    if (!audio.paused) audio.pause();
    const v = document.createElement("video"); v.src = f.dataset.src; v.controls = true; v.autoplay = true; v.playsInline = true;
    if (pos != null) v.addEventListener("loadedmetadata", () => { v.currentTime = pos * v.duration; }, { once: true });
    oeffne([v]);
  }
  $$(".infografik").forEach(b => b.addEventListener("click", () => {
    const i = document.createElement("img"); i.src = b.dataset.bild; i.alt = "";
    const a = document.createElement("a"); a.href = b.dataset.png; a.textContent = W[sp()].original; a.target = "_blank"; a.rel = "noopener";
    oeffne([i, a]);
  }));
  // Aufräumen sofort beim Schließen: das Ereignis „close“ kommt verzögert und würde sonst ein gleich danach geöffnetes Fenster leeren
  function leeren() { $$("video", dlg).forEach(v => { v.pause(); v.removeAttribute("src"); v.load(); }); $(".inhalt", dlg).replaceChildren(); }
  function schliessen() { leeren(); if (dlg.open) dlg.close(); }
  $(".schliessen", dlg).addEventListener("click", schliessen);
  dlg.addEventListener("click", e => { if (e.target === dlg) schliessen(); });
  dlg.addEventListener("close", () => { if (!dlg.open) leeren(); });        // Esc

  /* ---------- Filter und Suche (Wiedergabe läuft weiter) */
  let thema = "*";
  function filtern() {
    const q = $("#pod-suche").value.trim().toLowerCase();
    F.forEach(f => { f.hidden = !((thema === "*" || f.dataset.thema === thema) && (!q || f.dataset.such.includes(q))); });
    $(".pod-liste .leer").hidden = sichtbar().length > 0;
    $$(".chip").forEach(c => c.setAttribute("aria-pressed", c.dataset.filter === thema));
    alleZeichnen();
  }
  $$(".chip").forEach(c => c.addEventListener("click", () => { thema = c.dataset.filter; filtern(); }));
  $("#pod-suche").addEventListener("input", filtern);

  /* ---------- Anker #<id>: Filter zurück auf „Alle“, hinscrollen, markieren */
  function zumAnker() {
    const id = decodeURIComponent(location.hash.slice(1)), f = id && document.getElementById(id);
    if (!f || !f.classList.contains("folge")) return;
    if (f.hidden) { thema = "*"; $("#pod-suche").value = ""; filtern(); }
    f.scrollIntoView({ block: "start" }); f.classList.remove("ziel"); void f.offsetWidth; f.classList.add("ziel");
  }
  window.addEventListener("hashchange", zumAnker);

  /* ---------- Filterleiste dockt unter dem klebenden Kopf der Website an (Höhe je nach Breite 81–173 px) */
  const kopf = $("header"), leiste = $(".pod-filter");
  const hoehen = () => { const s = document.documentElement.style;
    s.setProperty("--pod-oben", (kopf && getComputedStyle(kopf).position === "sticky" ? kopf.offsetHeight : 0) + "px");
    s.setProperty("--pod-filter", leiste.offsetHeight + "px"); };
  hoehen(); if (window.ResizeObserver) { const ro = new ResizeObserver(hoehen); kopf && ro.observe(kopf); ro.observe(leiste); }

  /* ---------- Sprache (vorlage.html setzt html[lang]) und Größe */
  new MutationObserver(() => { knopfText(); if (akt) $(".titel", L).textContent = titel(akt); }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang", "data-theme"] });
  new MutationObserver(alleZeichnen).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  if (window.ResizeObserver) new ResizeObserver(alleZeichnen).observe($(".pod-liste")); else window.addEventListener("resize", alleZeichnen);
  alleZeichnen(); knopfText(); zumAnker();
})();
