// Netzansicht mit Cytoscape: Ansicht „frei“ (gespeicherte Positionen, fcose für neue Knoten), „zeitlich“, „thematisch“ (falls vorhanden).
// Klick hebt Nachbarn hervor, Doppelklick oder zweites Tippen öffnet die Knotenseite. Farben kommen zur Laufzeit aus den CSS-Variablen.
// aktualisieren() gleicht das Netz mit einer neuen Übersicht ab, ohne es neu aufzubauen: neue Knoten kommen zu ihren Nachbarn.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import { elementeAusIndex, zeitlichePositionen, filtern, TYP_STIL } from './modell.js';
import { ansichtSpeichern } from './api.js';
import { el } from './dom.js';

const SPEICHER_RUHE_MS = 1000;
const NEU_MS = 8000;   // so lange tragen neue Knoten die Markierung „neu“
let fcoseRegistriert = false;

function farben() {
  const s = getComputedStyle(document.documentElement);
  const f = (n) => s.getPropertyValue(n).trim();
  return { ink: f('--ink'), muted: f('--muted'), line: f('--line'), accent: f('--accent'), paper: f('--paper') };
}

function stil(c) {
  const regeln = [
    { selector: 'node', style: {
      label: 'data(label)', 'font-family': 'Geist, system-ui, sans-serif', 'font-size': 11, color: c.ink,
      'text-valign': 'bottom', 'text-margin-y': 5, 'text-wrap': 'ellipsis', 'text-max-width': 130,
      width: 26, height: 26, 'background-opacity': 0, 'border-width': 2, 'border-color': c.muted, 'border-style': 'solid',
      'min-zoomed-font-size': 6,
    } },
    { selector: 'node[status = "keim"]', style: { 'border-style': 'dashed' } },
    { selector: 'node[status = "ruht"]', style: { opacity: 0.45 } },
    { selector: 'edge', style: { width: 1, 'line-color': c.muted, 'curve-style': 'bezier', 'target-arrow-shape': 'triangle', 'target-arrow-color': c.muted, 'arrow-scale': 0.7 } },
    { selector: 'edge[von = "claude"]', style: { 'line-color': c.accent, 'target-arrow-color': c.accent } },
    { selector: '.blass', style: { opacity: 0.12 } },
    { selector: 'node.gewaehlt', style: { 'border-width': 4, 'border-color': c.accent } },
    { selector: 'edge.nah', style: { width: 2, 'line-color': c.ink, 'target-arrow-color': c.ink } },
    { selector: 'edge.nah[von = "claude"]', style: { 'line-color': c.accent, 'target-arrow-color': c.accent } },
    { selector: 'node.neu', style: { 'border-width': 4, 'border-color': c.accent, 'underlay-color': c.accent, 'underlay-opacity': 0.18, 'underlay-padding': 8, 'underlay-shape': 'ellipse' } },
  ];
  for (const [typ, s] of Object.entries(TYP_STIL)) {
    regeln.push({ selector: 'node[typ = "' + typ + '"]', style: { shape: s.form, 'border-color': s.farbe } });
  }
  return regeln;
}

function gespeichertePositionen(zustand, name) {
  const a = zustand.ansichten && zustand.ansichten[name];
  return a && a.positionen && typeof a.positionen === 'object' ? a.positionen : {};
}

export function netzZeigen(container, zustand, { beiOeffnen }) {
  const cytoscape = window.cytoscape;
  if (!fcoseRegistriert && window.cytoscapeFcose) { cytoscape.use(window.cytoscapeFcose); fcoseRegistriert = true; }
  container.replaceChildren();

  const hatThematisch = !!(zustand.ansichten && zustand.ansichten.thematisch);
  const knopfDaten = [['frei', 'frei'], ['zeitlich', 'zeitlich']].concat(hatThematisch ? [['thematisch', 'thematisch']] : []);
  const knoepfe = {};
  const leiste = el('div', { class: 'chips netzleiste', role: 'group', 'aria-label': 'Netzansicht' },
    knopfDaten.map(([name, text]) => (knoepfe[name] = el('button', { type: 'button', class: 'chip', 'aria-pressed': 'false', onclick: () => ansichtSetzen(name) }, text))));
  const flaeche = el('div', { class: 'netzflaeche' });
  container.append(leiste, flaeche);

  const cy = cytoscape({
    container: flaeche, elements: elementeAusIndex(zustand.knoten), style: stil(farben()),
    minZoom: 0.1, maxZoom: 3, wheelSensitivity: 0.25, boxSelectionEnabled: false, autoungrabify: false,
  });
  window.__wissen.cy = cy;

  let aktuell = '';
  let timer = null;

  function positionenSammeln() {
    const o = {};
    cy.nodes().forEach((n) => { const p = n.position(); o[n.id()] = [Math.round(p.x), Math.round(p.y)]; });
    return o;
  }
  function speichernJetzt() {
    clearTimeout(timer);
    timer = null;
    if (aktuell !== 'frei' || !cy.nodes().length) return Promise.resolve();
    const pos = positionenSammeln();
    zustand.ansichten = Object.assign({}, zustand.ansichten, { frei: { positionen: pos } });
    return ansichtSpeichern(pos).catch(() => {});
  }
  function speichernSpaeter() {
    clearTimeout(timer);
    timer = setTimeout(speichernJetzt, SPEICHER_RUHE_MS);
  }

  function preset(positionen) {
    cy.nodes().forEach((n) => { const p = positionen[n.id()]; if (p) n.position({ x: p[0], y: p[1] }); });
    cy.fit(undefined, 40);
  }

  function freiLegen() {
    const pos = gespeichertePositionen(zustand, 'frei');
    const mit = cy.nodes().filter((n) => Array.isArray(pos[n.id()]));
    const ohne = cy.nodes().filter((n) => !Array.isArray(pos[n.id()]));
    mit.forEach((n) => n.position({ x: pos[n.id()][0], y: pos[n.id()][1] }));
    if (!ohne.length) { cy.fit(undefined, 40); return; }
    const optionen = { name: 'fcose', animate: false, randomize: !mit.length, fit: !mit.length, padding: 40, quality: 'default' };
    if (mit.length) optionen.fixedNodeConstraint = mit.map((n) => ({ nodeId: n.id(), position: { x: pos[n.id()][0], y: pos[n.id()][1] } }));
    const lauf = cy.layout(optionen);
    lauf.one('layoutstop', () => { if (aktuell === 'frei') { if (mit.length) cy.fit(undefined, 40); speichernSpaeter(); } });
    lauf.run();
  }

  // Neue Knoten (ohne Lage) bei ihren schon liegenden Nachbarn absetzen; in „frei“ legt fcose sie dann zurecht,
  // die übrigen Knoten bleiben fest. Liegen sie außerhalb des Ausschnitts, zeigt die Ansicht wieder alles.
  function neueLegen(neue) {
    const alt = cy.nodes().not(neue);
    neue.forEach((n) => {
      const nachbarn = n.neighborhood('node').not(neue);
      const basis = nachbarn.length ? nachbarn : alt;
      const bb = basis.length ? basis.boundingBox() : { x1: 0, x2: 0, y1: 0, y2: 0 };
      n.position({ x: (bb.x1 + bb.x2) / 2 + (Math.random() - 0.5) * 80, y: (bb.y1 + bb.y2) / 2 + (Math.random() - 0.5) * 80 });
    });
    const zeigen = () => {
      const e = cy.extent();
      const draussen = neue.some((n) => { const p = n.position(); return p.x < e.x1 || p.x > e.x2 || p.y < e.y1 || p.y > e.y2; });
      if (draussen) cy.animate({ fit: { eles: cy.nodes(), padding: 40 } }, { duration: 300 });
    };
    if (aktuell === 'zeitlich') { preset(zeitlichePositionen(zustand.knoten)); return; }
    if (aktuell !== 'frei') { zeigen(); return; }
    const optionen = { name: 'fcose', animate: false, randomize: !alt.length, fit: !alt.length, padding: 40, quality: 'default' };
    if (alt.length) optionen.fixedNodeConstraint = alt.map((n) => ({ nodeId: n.id(), position: { x: n.position('x'), y: n.position('y') } }));
    const lauf = cy.layout(optionen);
    lauf.one('layoutstop', () => { if (alt.length) zeigen(); if (aktuell === 'frei') speichernSpaeter(); });
    lauf.run();
  }

  function aktualisieren(neuIds) {
    const soll = elementeAusIndex(zustand.knoten);
    const sollIds = new Set(soll.map((e) => e.data.id));
    let neue = cy.collection();
    cy.batch(() => {
      cy.elements().filter((e) => !sollIds.has(e.id())).remove();
      for (const e of soll) {
        const da = cy.getElementById(e.data.id);
        if (da.empty()) { const n = cy.add(e); if (n.isNode()) neue = neue.union(n); continue; }
        if (da.isEdge() && !e.data.von && da.data('von')) da.removeData('von');
        da.data(e.data);
      }
    });
    if (!neue.length) return;
    neueLegen(neue);
    const markiert = neue.filter((n) => !neuIds || neuIds.has(n.id()));
    markiert.addClass('neu');
    setTimeout(() => { if (!cy.destroyed()) markiert.removeClass('neu'); }, NEU_MS);
  }

  function ansichtSetzen(name) {
    if (!knoepfe[name]) name = 'frei';
    if (name === aktuell) return;
    speichernJetzt();
    aktuell = name;
    for (const [n, k] of Object.entries(knoepfe)) k.setAttribute('aria-pressed', String(n === name));
    if (name === 'frei') freiLegen();
    else if (name === 'zeitlich') preset(zeitlichePositionen(zustand.knoten));
    else preset(gespeichertePositionen(zustand, 'thematisch'));
  }

  function filterSetzen(f) {
    const treffer = new Set(filtern(zustand.knoten, f || {}).map((k) => k.id));
    const aktiv = !!(f && (f.typ || f.tag || f.status || (f.text || '').trim()));
    cy.nodes().forEach((n) => n.toggleClass('blass', aktiv && !treffer.has(n.id())));
    cy.edges().forEach((e) => e.toggleClass('blass', aktiv && !(treffer.has(e.source().id()) && treffer.has(e.target().id()))));
  }

  function hervorheben(n) {
    cy.elements().removeClass('blass gewaehlt nah');
    n.addClass('gewaehlt');
    const nachbarn = n.closedNeighborhood();
    cy.elements().not(nachbarn).addClass('blass');
    n.connectedEdges().addClass('nah');
  }

  cy.on('tap', 'node', (ev) => {
    const n = ev.target;
    if (n.hasClass('gewaehlt')) beiOeffnen(n.id());
    else hervorheben(n);
  });
  cy.on('dbltap', 'node', (ev) => beiOeffnen(ev.target.id()));
  cy.on('tap', (ev) => {
    if (ev.target !== cy) return;
    cy.elements().removeClass('blass gewaehlt nah');
    filterSetzen(zustand.filter);
  });
  cy.on('dragfree', 'node', () => { if (aktuell === 'frei') speichernSpaeter(); });

  const dunkel = window.matchMedia('(prefers-color-scheme: dark)');
  const beiSchema = () => cy.style(stil(farben()));
  if (dunkel.addEventListener) dunkel.addEventListener('change', beiSchema);

  ansichtSetzen('frei');
  filterSetzen(zustand.filter);
  return {
    cy, ansichtSetzen, filterSetzen, aktualisieren,
    zerstoeren() { speichernJetzt(); if (dunkel.removeEventListener) dunkel.removeEventListener('change', beiSchema); cy.destroy(); },
  };
}
