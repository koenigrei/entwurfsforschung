/* Persönlicher Adventskalender · Seite (Wunsch Reinhard König 30.11.2026)
   Ein zufällig zugeteilter, fester Kalender aus dem Design Explorer, Tagesspruch mit Vornamen oder anonym,
   freiwillige Anmeldung zur Mail-Erinnerung (api.php), Türen öffnen ab ihrem Tag (Berliner Datum, Advent aus advent.js).
   Reine Funktionen (ladeZustand, uebernimmIch) sind für node --test exportiert.
   Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic */
(function (wurzel) {
  "use strict";
  const SPEICHER = "advent-2026";
  const L = wurzel.AdventLogik || (typeof require === "function" ? require("./logik.js") : null);

  function neueId() {
    try { const a = new Uint8Array(16); wurzel.crypto.getRandomValues(a); return Array.from(a, b => b.toString(16).padStart(2, "0")).join(""); }
    catch (e) { return Math.random().toString(16).slice(2) + Date.now().toString(16); }
  }

  /* Zustand aus dem Browser-Speicher; fehlt er, ist er kaputt oder gesperrt → neuer Zustand mit zufälligem Kalender */
  function ladeZustand(speicher, zufall) {
    let z = null;
    try { z = JSON.parse(speicher.getItem(SPEICHER) || "null"); } catch (e) { z = null; }
    if (!z || typeof z !== "object") z = {};
    if (typeof z.id !== "string" || !z.id) z.id = neueId();
    if (!L.KALENDER.includes(z.kalender)) z.kalender = L.zuteilen((zufall || Math.random)());
    z.name = L.nameSauber(z.name) || null;
    if (typeof z.token !== "string" || !/^[0-9a-f]{32}$/.test(z.token)) z.token = null;
    z.offen = Array.isArray(z.offen) ? z.offen.filter(t => Number.isInteger(t) && t >= 1 && t <= 24) : [];
    z.gesehen = z.gesehen === true;
    return z;
  }

  function speichere(speicher, z) { try { speicher.setItem(SPEICHER, JSON.stringify(z)); } catch (e) { /* ohne Speicher: nur für diesen Besuch */ } }

  /* Antwort von api.php?aktion=ich auf einen Mail-Link: gleicher Kalender und Name auf jedem Gerät */
  function uebernimmIch(z, token, ich) {
    if (!ich || !L.KALENDER.includes(ich.kalender)) return z;
    return Object.assign({}, z, { id: token, token, kalender: ich.kalender, name: L.nameSauber(ich.name) || null, gesehen: true,
      sprache: ich.sprache === "en" || ich.sprache === "de" ? ich.sprache : z.sprache });
  }

  const Seite = { ladeZustand, uebernimmIch, SPEICHER };
  if (typeof module === "object" && module.exports) { module.exports = Seite; return; }
  wurzel.AdventSeite = Seite;

  /* ── ab hier nur im Browser ── */
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  let speicher; try { speicher = wurzel.localStorage; speicher.getItem("x"); } catch (e) { speicher = { getItem: () => null, setItem: () => {} }; }
  /* Sprache: englische Seite /advent/en/ (ADVENT_SPRACHE) oder ?lang=en|de geht vor, sonst gespeichert, sonst Browser */
  let sprache = "de";
  try { const s = speicher.getItem("entwurfsforschung-sprache"); sprache = s === "en" || s === "de" ? s : ((navigator.language || "de").toLowerCase().startsWith("de") ? "de" : "en"); } catch (e) { /* de */ }
  const vorgabe = (/[?&]lang=(de|en)(?:&|$)/.exec(location.search) || [])[1] || wurzel.ADVENT_SPRACHE;
  if (vorgabe === "de" || vorgabe === "en") sprache = vorgabe;
  let z = ladeZustand(speicher);
  let T = null, V = null, D = null;
  const t = k => (T && T[sprache] && T[sprache][k]) || "";
  /* Datumslogik aus dem Design Explorer (advent.js); fehlt sie, ein kleiner Ersatz, damit die Seite trotzdem läuft */
  const A = wurzel.Advent || (() => {
    const berlin = d => new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Berlin", year: "numeric", month: "2-digit", day: "2-digit" }).format(d);
    const simulationsTag = s => { const m = /[?&]advent=(\d{4}-\d{2}-\d{2})(?:&|$)/.exec(s || ""); return m ? m[1] : null; };
    const MO = { de: ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
      en: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"] };
    return { simulationsTag, heute: s => simulationsTag(s) || berlin(new Date()),
      oeffnetSich: (d, h) => typeof d === "string" && /^\d{4}-\d{2}-\d{2}$/.test(d) && d <= h,
      tagName: (d, de) => { const [, m, t] = String(d).split("-").map(Number); return de ? `${t}. ${MO.de[m - 1]}` : `${t} ${MO.en[m - 1]}`; } };
  })();
  const suche = location.search;
  const heute = A.heute(suche), sim = A.simulationsTag(suche);
  const tag = L.adventTag(heute);
  const PLATTFORM = { instagram: "Instagram", bluesky: "Bluesky", mastodon: "Mastodon", facebook: "Facebook", linkedin: "LinkedIn" };

  async function json(url) { const r = await fetch(url, { cache: "no-cache" }); if (!r.ok) throw new Error(url + " " + r.status); return r.json(); }

  function texteSetzen() {
    document.documentElement.lang = sprache;
    document.querySelectorAll("[data-t]").forEach(el => { const w = t(el.dataset.t); if (w) el.textContent = w; });
    document.querySelectorAll(".sprache").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.sprache === sprache)));
    $("#willkommen-text").innerHTML = (T[sprache].willkommen || []).map(p => `<p>${esc(p)}</p>`).join("");
    $("#dialog .zu button").setAttribute("aria-label", t("schliessen"));
    document.title = `${t("titel")} · entwurfsforschung.de`;
    spruchZeigen();
  }

  function spruchZeigen() {
    if (!V) return;
    const s = L.spruch(V, sprache, z.id, tag, z.name);
    $("#spruch").textContent = s + (sim ? `  ·  ${t("simuliert")}: ${A.tagName(sim, sprache === "de")}` : "");
  }

  function melde(text) { const m = $("#meldung"); m.textContent = text; m.hidden = !text; }
  let uhr = null;
  function hinweis(text) { const h = $("#hinweis"); h.textContent = text; h.classList.add("zeigen"); clearTimeout(uhr); uhr = setTimeout(() => h.classList.remove("zeigen"), 2600); }

  function willkommenZeigen(zeigen) {
    $("#willkommen").hidden = !zeigen;
    $("#aendern").hidden = zeigen;
    if (zeigen) {
      const f = $("#anmelden");
      f.name.value = z.name || "";
      $("#fehler").hidden = true;
    }
  }

  function kalenderZeichnen() {
    const k = D && D.kalender.find(x => x.plattform === z.kalender);
    const flaeche = $("#flaeche");
    if (!k) { flaeche.innerHTML = `<p class="laden">${esc(t("laden_fehler"))}</p>`; return; }
    const offen = new Set(z.offen);
    const nach = new Map(k.tueren.map(x => [x.tag, x]));
    const hg = k.hintergrund;
    const tuer = l => {
      const tr = nach.get(l.tag) || { tag: l.tag };
      const frei = A.oeffnetSich(tr.datum, heute), auf = frei && offen.has(l.tag) && tr.bild;
      const name = tr.datum ? A.tagName(tr.datum, sprache === "de") : "";
      const label = frei ? (auf ? `${l.tag}: ${tr.alt || ""}` : (sprache === "de" ? `Türchen ${l.tag} öffnen` : `Open door ${l.tag}`))
        : t("tuer_oeffnet").replace("{datum}", name);
      return `<button type="button" class="advent-tuer${l.tag === 24 ? " gross" : ""}${auf ? " offen" : ""}${frei ? "" : " zu"}${frei && !auf && tr.datum === heute ? " heute" : ""}" data-tag="${Number(l.tag)}" aria-label="${esc(label)}" style="left:${Number(l.x)}%;top:${Number(l.y)}%;width:${Number(l.w)}%;height:${Number(l.h)}%">${auf ? `<img src="${esc(tr.vorschau)}" alt="" loading="lazy">` : ""}<span class="fluegel links" aria-hidden="true"></span><span class="fluegel rechts" aria-hidden="true"></span><span class="zahl" aria-hidden="true">${Number(l.tag)}</span></button>`;
    };
    flaeche.innerHTML = (hg ? `<img class="advent-hg" src="${esc(hg.vorschau)}" srcset="${esc(hg.vorschau)} 800w, ${esc(hg.gross)} 1440w" sizes="(max-width: 1200px) 100vw, 1180px" alt="${esc(sprache === "de" ? hg.alt_de : hg.alt)}">` : "")
      + `<div class="advent-tueren">${(k.anordnung || []).map(tuer).join("")}</div>`;
    $("#bildhinweis").innerHTML = hg ? `${esc(t("hintergrund_hinweis").replace("{uid}", hg.uid || ""))} · <a href="/lab/design-explorer/#/v/${encodeURIComponent(hg.variante || "")}">Design Explorer</a>` : "";
    flaeche.querySelectorAll(".advent-tuer").forEach(b => b.addEventListener("click", () => tuerKlick(k, b)));
  }

  function tuerKlick(k, knopf) {
    const nr = +knopf.dataset.tag, tr = k.tueren.find(x => x.tag === nr);
    if (!tr || !A.oeffnetSich(tr.datum, heute)) { hinweis(t("tuer_oeffnet").replace("{datum}", tr ? A.tagName(tr.datum, sprache === "de") : String(nr))); return; }
    if (!tr.bild) { hinweis(t("tuer_vorbereitet")); return; }
    if (!knopf.classList.contains("offen")) {
      knopf.classList.add("offen"); knopf.classList.remove("heute");
      knopf.insertAdjacentHTML("afterbegin", `<img src="${esc(tr.vorschau)}" alt="">`);
      if (!z.offen.includes(nr)) { z.offen.push(nr); speichere(speicher, z); }
    }
    const d = $("#dialog");
    $("#dialog-inhalt").innerHTML = `
      <h2 id="dialog-titel">${esc(A.tagName(tr.datum, sprache === "de"))}</h2>
      <img src="${esc(tr.bild)}" alt="${esc(tr.alt || "")}">
      <p class="tuer-spruch" lang="en">${esc(tr.spruch)}</p>
      <p class="klein">${esc(t("tuer_ki"))} · ${esc(PLATTFORM[k.plattform] || "")}</p>
      <p><a class="knopf" href="/lab/design-explorer/#/v/${encodeURIComponent(tr.variante)}">${esc(t("tuer_variante").replace("{uid}", tr.uid || ""))}</a></p>`;
    d.addEventListener("close", () => knopf.focus(), { once: true });
    if (typeof d.showModal === "function") d.showModal(); else d.setAttribute("open", "");
  }

  async function absenden(e) {
    e.preventDefault();
    const f = e.target, fehler = $("#fehler");
    const zeige = k => { fehler.textContent = t(k); fehler.hidden = false; };
    fehler.hidden = true;
    const rohName = f.name.value.trim(), email = f.email.value.trim();
    const name = rohName ? L.nameSauber(rohName) : null;
    if (rohName && !name) return zeige("fehler_name");
    if (email) {
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return zeige("fehler_email");
      if (!f.einwilligung.checked) return zeige("fehler_einwilligung");
      const knopf = f.querySelector("button[type=submit]"); knopf.disabled = true;
      try {
        const r = await fetch("api.php?aktion=anmelden", { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, name, kalender: z.kalender, sprache, website: f.website.value }) });
        if (r.status === 429) return zeige("fehler_zu_oft");
        if (r.status === 400) return zeige("fehler_email");
        if (!r.ok) return zeige("fehler_server");
      } catch (err) { return zeige("fehler_server"); }
      finally { knopf.disabled = false; }
      melde(t("danke_bestaetigen"));
    } else {
      melde(name ? t("danke_name") : "");
    }
    z.name = name; z.gesehen = true; speichere(speicher, z);
    f.email.value = ""; f.einwilligung.checked = false; $("#haken").hidden = true;
    willkommenZeigen(false); spruchZeigen();
  }

  function bedienung() {
    document.querySelectorAll(".sprache").forEach(b => b.addEventListener("click", () => {
      sprache = b.dataset.sprache; try { speicher.setItem("entwurfsforschung-sprache", sprache); } catch (e) { /* egal */ }
      texteSetzen(); kalenderZeichnen();
    }));
    $("#theme").addEventListener("click", () => {
      const hell = document.documentElement.dataset.theme !== "light";
      document.documentElement.dataset.theme = hell ? "light" : "dark";
      try { speicher.setItem("entwurfsforschung-theme", hell ? "light" : "dark"); } catch (e) { /* egal */ }
    });
    const f = $("#anmelden");
    f.addEventListener("submit", absenden);
    f.email.addEventListener("input", () => { $("#haken").hidden = !f.email.value.trim(); });
    $("#ohne").addEventListener("click", () => { z.gesehen = true; speichere(speicher, z); willkommenZeigen(false); melde(""); });
    $("#aendern").addEventListener("click", () => { willkommenZeigen(true); $("#anmelden").name.focus(); });
    $("#dialog").addEventListener("click", e => { if (e.target.id === "dialog") e.target.close(); });
  }

  async function start() {
    bedienung();
    const v = wurzel.ADVENT_V || {};
    try {
      [T, V, D] = await Promise.all([json(`texte.json?v=${v.texte || ""}`), json(`sprueche.json?v=${v.sprueche || ""}`), json("/lab/design-explorer/daten/advent.json")]);
    } catch (e) {
      $("#flaeche").innerHTML = `<p class="laden">Der Kalender hängt noch im Schornstein fest. Bitte neu laden. · Please reload.</p>`;
      return;
    }
    const p = new URLSearchParams(suche);
    const k = p.get("k");
    if (k && /^[0-9a-f]{32}$/.test(k)) {
      try { const r = await fetch(`api.php?aktion=ich&t=${k}`, { cache: "no-store" }); if (r.ok) z = uebernimmIch(z, k, await r.json()); } catch (e) { /* Link ohne Wirkung */ }
      speichere(speicher, z);
    }
    if (p.get("abgemeldet")) { z.token = null; speichere(speicher, z); }
    if (z.sprache === "de" || z.sprache === "en") { if (k) { sprache = z.sprache; try { speicher.setItem("entwurfsforschung-sprache", sprache); } catch (e) { /* egal */ } } delete z.sprache; }
    speichere(speicher, z);
    texteSetzen();
    if (p.get("bestaetigt")) melde(t("bestaetigt"));
    else if (p.get("abgemeldet")) melde(t("abgemeldet"));
    else if (p.get("unbekannt")) melde(t("unbekannt"));
    if (k || p.get("bestaetigt") || p.get("abgemeldet") || p.get("unbekannt") || p.get("lang")) {
      const rest = new URLSearchParams(suche); ["k", "bestaetigt", "abgemeldet", "unbekannt", "lang"].forEach(x => rest.delete(x));
      history.replaceState(null, "", location.pathname + (rest.toString() ? "?" + rest : ""));
    }
    willkommenZeigen(!z.gesehen);
    kalenderZeichnen();
  }
  start();
})(typeof window !== "undefined" ? window : globalThis);
