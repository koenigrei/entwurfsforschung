// Netzansicht mit Cytoscape: Ansicht „frei“ (gespeicherte Positionen, fcose für neue Knoten), „zeitlich“, „thematisch“ (falls vorhanden).
// Klick hebt Nachbarn hervor, Doppelklick oder zweites Tippen öffnet die Knotenseite. Farben kommen zur Laufzeit aus den CSS-Variablen.
// „+ verbinden“: erst den einen, dann den anderen Knoten antippen; die Verbindung kommt in den Kopf des ersten Knotens
// (von: reinhard), ein Grund ist freiwillig. Antippen einer Linie zeigt Herkunft und Grund, gezeichnete und Claudes lassen sich lösen.
// Chip „Vorschläge“: offene Verbindungsvorschläge als gestrichelte Linien (Klasse nur im Netz, nie gespeichert, keine Verbindung);
// Antippen zeigt die Begründung mit annehmen/ablehnen. Ansicht „thematisch“: Positionen und Gruppennamen aus der Auswertung,
// Knoten ohne Position liegen bei ihren Nachbarn (wie neue Knoten in „frei“), nichts davon wird gespeichert.
// aktualisieren() gleicht das Netz mit einer neuen Übersicht ab, ohne es neu aufzubauen: neue Knoten kommen zu ihren Nachbarn.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import { elementeAusIndex, zeitlichePositionen, filtern, TYP_STIL, kanteFinden, wikilinkIds, vorschlagKanten, vorschlagText } from './modell.js';
import { ansichtSpeichern, verbinden, verbindungLoesen, knoten as knotenLesen } from './api.js';
import { el } from './dom.js';
import { titelFunktion } from './vorschlaege.js';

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
    // Verbindungen gelten in beide Richtungen: Linien ohne Pfeil.
    { selector: 'edge', style: { width: 1, 'line-color': c.muted, 'curve-style': 'bezier' } },
    { selector: 'edge[von = "claude"]', style: { 'line-color': c.accent } },
    { selector: 'edge[von = "hand"]', style: { width: 1.5, 'line-color': c.ink } },
    { selector: '.blass', style: { opacity: 0.12 } },
    { selector: 'node.gewaehlt', style: { 'border-width': 4, 'border-color': c.accent } },
    { selector: 'edge.nah', style: { width: 2, 'line-color': c.ink } },
    { selector: 'edge.nah[von = "claude"]', style: { 'line-color': c.accent } },
    { selector: 'node.quelle', style: { 'border-width': 4, 'border-color': c.accent, 'border-style': 'double' } },
    { selector: 'edge.gezeigt', style: { width: 3, 'line-color': c.accent } },
    // Vorschläge: gestrichelt in Akzentfarbe (stehen nach den Regeln für nah/gezeigt, damit sie gestrichelt bleiben)
    { selector: 'edge[vorschlag]', style: { width: 2, 'line-color': c.accent, 'line-style': 'dashed', 'line-dash-pattern': [6, 4], opacity: 0.85 } },
    { selector: 'edge[vorschlag].gezeigt', style: { width: 3, opacity: 1 } },
    // Gruppennamen der Ansicht „thematisch“: nur Beschriftung, nicht anklickbar
    { selector: 'node.gruppe', style: {
      events: 'no', label: 'data(label)', width: 1, height: 1, 'border-width': 0, 'background-opacity': 0, shape: 'ellipse',
      'text-valign': 'center', 'text-halign': 'center', 'text-margin-y': 0, 'font-size': 16, 'font-weight': 500, color: c.muted,
      'text-wrap': 'wrap', 'text-max-width': 220, 'text-opacity': 0.8, 'z-index': 0, 'min-zoomed-font-size': 0,
    } },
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

export function netzZeigen(container, zustand, { beiOeffnen, beiAenderung, beiEntscheidung }) {
  const cytoscape = window.cytoscape;
  if (!fcoseRegistriert && window.cytoscapeFcose) { cytoscape.use(window.cytoscapeFcose); fcoseRegistriert = true; }
  container.replaceChildren();

  const thematischDa = () => !!(zustand.ansichten && zustand.ansichten.thematisch && zustand.ansichten.thematisch.positionen);
  const knopfDaten = [['frei', 'frei'], ['zeitlich', 'zeitlich'], ['thematisch', 'thematisch']];
  const knoepfe = {};
  const leiste = el('div', { class: 'chips netzleiste', role: 'group', 'aria-label': 'Netzansicht' },
    knopfDaten.map(([name, text]) => (knoepfe[name] = el('button', { type: 'button', class: 'chip', 'aria-pressed': 'false', onclick: () => ansichtSetzen(name) }, text))));
  knoepfe.thematisch.hidden = !thematischDa();   // die Auswertung kann später kommen: aktualisieren() zeigt den Chip dann
  let vorschlaegeAn = false;
  const vorschlagKnopf = el('button', { type: 'button', class: 'chip', 'aria-pressed': 'false', hidden: true, onclick: () => vorschlaegeSetzen(!vorschlaegeAn) }, 'Vorschläge');
  const zeichnenKnopf = el('button', { type: 'button', class: 'chip zeichnen', 'aria-pressed': 'false', onclick: () => zeichnenSetzen(!zeichnenAn) }, '+ verbinden');
  const hinweis = el('span', { class: 'netzhinweis', 'aria-live': 'polite' });
  const kopfzeile = el('div', { class: 'netzkopf' }, leiste, el('div', { class: 'chips netzleiste' }, vorschlagKnopf, zeichnenKnopf), hinweis);
  const flaeche = el('div', { class: 'netzflaeche' });
  const feld = el('div', { class: 'kantenfeld', hidden: true, role: 'group', 'aria-label': 'Verbindung' });
  container.append(kopfzeile, el('div', { class: 'netzrahmen' }, flaeche, feld));
  const aenderung = () => (beiAenderung ? Promise.resolve(beiAenderung()) : Promise.resolve());

  const cy = cytoscape({
    container: flaeche, elements: elementeAusIndex(zustand.knoten), style: stil(farben()),
    minZoom: 0.1, maxZoom: 3, wheelSensitivity: 0.25, boxSelectionEnabled: false, autoungrabify: false,
  });
  window.__wissen.cy = cy;
  vorschlagKnopf.hidden = !vorschlagKanten(zustand.vorschlaege, zustand.knoten).length;

  let aktuell = '';
  let timer = null;
  let themaStand = JSON.stringify(zustand.ansichten && zustand.ansichten.thematisch);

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

  const echte = () => cy.nodes().not('.gruppe');

  function preset(positionen) {
    echte().forEach((n) => { const p = positionen[n.id()]; if (p) n.position({ x: p[0], y: p[1] }); });
    cy.fit(undefined, 40);
  }

  // Ansicht „thematisch“: Knoten mit Position dorthin, Gruppennamen als Beschriftung über dem Schwerpunkt der Gruppe (waagerecht dessen Mitte, senkrecht oberhalb des obersten Knotens, damit sie nichts verdeckt). Knoten ohne
  // Position kommen in die Nähe ihrer Nachbarn (die schon liegen; Nachbarn, die selbst noch keine Lage haben, folgen in
  // weiteren Runden), zuletzt in die Mitte aller. Gespeichert wird nichts.
  function nachbarnOhneVorschlag(n) {
    return n.connectedEdges().filter((e) => !e.data('vorschlag')).connectedNodes().not(n).not('.gruppe');
  }
  function thematischLegen() {
    cy.nodes('.gruppe').remove();
    const t = zustand.ansichten && zustand.ansichten.thematisch;
    const pos = t && t.positionen && typeof t.positionen === 'object' ? t.positionen : {};
    let offen = echte().filter((n) => !Array.isArray(pos[n.id()]));
    echte().forEach((n) => { const p = pos[n.id()]; if (Array.isArray(p)) n.position({ x: p[0], y: p[1] }); });
    const liegt = new Set(echte().filter((n) => Array.isArray(pos[n.id()])).map((n) => n.id()));
    const mitte = () => {
      const l = echte().filter((n) => liegt.has(n.id()));
      if (!l.length) return { x: 0, y: 0 };
      const bb = l.boundingBox();
      return { x: (bb.x1 + bb.x2) / 2, y: (bb.y1 + bb.y2) / 2 };
    };
    const setzen = (n, c) => { n.position({ x: c.x + (Math.random() - 0.5) * 80, y: c.y + (Math.random() - 0.5) * 80 }); liegt.add(n.id()); };
    while (offen.length) {
      const bereit = offen.filter((n) => nachbarnOhneVorschlag(n).some((m) => liegt.has(m.id())));
      if (!bereit.length) { offen.forEach((n) => setzen(n, mitte())); break; }
      bereit.forEach((n) => {
        const nb = nachbarnOhneVorschlag(n).filter((m) => liegt.has(m.id()));
        const bb = nb.boundingBox();
        setzen(n, { x: (bb.x1 + bb.x2) / 2, y: (bb.y1 + bb.y2) / 2 });
      });
      offen = offen.filter((n) => !liegt.has(n.id()));
    }
    (Array.isArray(t && t.gruppen) ? t.gruppen : []).forEach((g, i) => {
      const mit = echte().filter((n) => Array.isArray(g.knoten) && g.knoten.includes(n.id()));
      if (!mit.length || typeof g.name !== 'string' || !g.name) return;   // unbenannte Gruppe: keine Beschriftung
      const bb = mit.boundingBox();
      cy.add({ data: { id: 'g:' + i, label: g.name, gruppe: true }, classes: 'gruppe', position: { x: (bb.x1 + bb.x2) / 2, y: bb.y1 - 50 }, grabbable: false, selectable: false });
    });
    cy.fit(undefined, 40);
  }

  function freiLegen() {
    const pos = gespeichertePositionen(zustand, 'frei');
    const mit = echte().filter((n) => Array.isArray(pos[n.id()]));
    const ohne = echte().filter((n) => !Array.isArray(pos[n.id()]));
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
    const alt = echte().not(neue);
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
    knoepfe.thematisch.hidden = !thematischDa();
    if (aktuell === 'thematisch' && !thematischDa()) ansichtSetzen('frei');
    const soll = elementeAusIndex(zustand.knoten).concat(vorschlaegeAn ? vorschlagKanten(zustand.vorschlaege, zustand.knoten) : []);
    vorschlagKnopf.hidden = !vorschlagKanten(zustand.vorschlaege, zustand.knoten).length;
    const sollIds = new Set(soll.map((e) => e.data.id));
    let neue = cy.collection();
    cy.batch(() => {
      cy.elements().filter((e) => !e.hasClass('gruppe') && !sollIds.has(e.id())).remove();
      for (const e of soll) {
        const da = cy.getElementById(e.data.id);
        if (da.empty()) { const n = cy.add(e); if (n.isNode()) neue = neue.union(n); continue; }
        if (da.isEdge() && !e.data.von && da.data('von')) da.removeData('von');
        da.data(e.data);
      }
    });
    if (aktuell === 'thematisch' && JSON.stringify(zustand.ansichten.thematisch) !== themaStand) { themaStand = JSON.stringify(zustand.ansichten.thematisch); thematischLegen(); return; }
    if (!neue.length) return;
    neueLegen(neue);
    const markiert = neue.filter((n) => !neuIds || neuIds.has(n.id()));
    markiert.addClass('neu');
    setTimeout(() => { if (!cy.destroyed()) markiert.removeClass('neu'); }, NEU_MS);
  }

  function ansichtSetzen(name) {
    if (!knoepfe[name] || (name === 'thematisch' && !thematischDa())) name = 'frei';
    if (name === aktuell) return;
    speichernJetzt();
    cy.nodes('.gruppe').remove();
    aktuell = name;
    if (name === 'thematisch') themaStand = JSON.stringify(zustand.ansichten.thematisch);
    for (const [n, k] of Object.entries(knoepfe)) k.setAttribute('aria-pressed', String(n === name));
    if (name === 'frei') freiLegen();
    else if (name === 'zeitlich') preset(zeitlichePositionen(zustand.knoten));
    else thematischLegen();
  }

  function filterSetzen(f) {
    const treffer = new Set(filtern(zustand.knoten, f || {}).map((k) => k.id));
    const aktiv = !!(f && (f.typ || f.tag || f.status || (f.text || '').trim()));
    echte().forEach((n) => n.toggleClass('blass', aktiv && !treffer.has(n.id())));
    cy.edges().forEach((e) => e.toggleClass('blass', aktiv && !(treffer.has(e.source().id()) && treffer.has(e.target().id()))));
  }

  function hervorheben(n) {
    cy.elements().removeClass('blass gewaehlt nah');
    n.addClass('gewaehlt');
    const nachbarn = n.closedNeighborhood();
    cy.elements().not('.gruppe').not(nachbarn).addClass('blass');
    n.connectedEdges().addClass('nah');
  }

  // ---- Verbindungen zeichnen und ansehen ----
  let zeichnenAn = false;
  let quelle = null;
  const titel = (id) => { const n = cy.$id(id); return n.nonempty() ? n.data('label') : id; };

  function zeichnenSetzen(an) {
    zeichnenAn = an;
    zeichnenKnopf.setAttribute('aria-pressed', String(an));
    quelleSetzen(null);
    if (!an) hinweis.textContent = '';
  }
  function quelleSetzen(n) {
    if (quelle) quelle.removeClass('quelle');
    quelle = n;
    if (n) n.addClass('quelle');
    if (zeichnenAn) hinweis.textContent = n ? 'Zweiten Knoten wählen (zu „' + n.data('label') + '“)' : 'Ersten Knoten wählen';
  }
  function beiTaste(ev) {
    if (ev.key !== 'Escape') return;
    if (!feld.hidden) { feldSchliessen(); return; }
    if (zeichnenAn) zeichnenSetzen(false);
  }
  document.addEventListener('keydown', beiTaste);

  async function zeichnenAuf(n) {
    if (!quelle) { quelleSetzen(n); return; }
    if (quelle.id() === n.id()) { quelleSetzen(null); return; }
    const a = quelle.id();
    const b = n.id();
    quelleSetzen(null);
    const da = kanteFinden(zustand.knoten, a, b);
    if (da) { kanteZeigen(da.von, da.ziel, 'Diese Verbindung gibt es schon.'); return; }
    try {
      await verbinden(a, b, '');
    } catch (e) {
      hinweis.textContent = 'Verbinden fehlgeschlagen: ' + (e.message || 'Fehler');
      return;
    }
    if (cy.$id('e:' + a + '>' + b).empty()) cy.add({ data: { id: 'e:' + a + '>' + b, source: a, target: b, von: 'hand', grund: '' } });
    kanteZeigen(a, b, 'Verbunden.', true);
    aenderung();
  }

  function feldSchliessen() {
    delete feld.dataset.vorschlag;
    feld.hidden = true;
    feld.replaceChildren();
    cy.edges().removeClass('gezeigt');
  }

  // Herkunft: hand (gezeichnet oder im Kopf), claude (Vorschlag), sonst nur im Text der Quelle verlinkt.
  function kanteZeigen(a, b, meldung, fokus) {
    const kante = cy.$id('e:' + a + '>' + b);
    cy.edges().removeClass('gezeigt');
    kante.addClass('gezeigt');
    const von = kante.data('von');
    const grund = kante.data('grund') || '';
    const status = el('p', { class: 'hinweis', 'aria-live': 'polite', text: meldung || '' });
    const teile = [
      el('p', { class: 'kantentitel' }, el('b', { text: titel(a) }), ' – ', el('b', { text: titel(b) })),
    ];
    if (von === 'hand') {
      teile.push(el('p', { class: 'hinweis', text: 'von dir gezeichnet' }));
      const eingabe = el('input', { type: 'text', class: 'grundfeld', maxlength: '1000', value: grund, 'aria-label': 'Warum? (optional)', placeholder: 'Warum? (optional)' });
      const sichern = async () => {
        try {
          await verbinden(a, b, eingabe.value);
          kante.data('grund', eingabe.value.trim());
          feldSchliessen();
          hinweis.textContent = 'Grund gespeichert.';
          aenderung();
        } catch (e) { status.textContent = 'Speichern fehlgeschlagen: ' + (e.message || 'Fehler'); }
      };
      eingabe.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { ev.preventDefault(); sichern(); } });
      teile.push(el('div', { class: 'kantenzeile' }, eingabe, el('button', { type: 'button', class: 'knopf klein', onclick: sichern }, 'Grund speichern')));
    } else if (von === 'claude') {
      teile.push(el('p', { class: 'hinweis', text: 'Verbindung von Claude' }));
      if (grund) teile.push(el('p', { class: 'grund', text: grund }));
    } else {
      teile.push(el('p', { class: 'hinweis', text: 'steht im Text von ' + titel(a) }));
    }
    const knoepfe = el('div', { class: 'kantenzeile' });
    if (von === 'hand' || von === 'claude') {
      knoepfe.append(el('button', { type: 'button', class: 'knopf klein gefahr', onclick: async () => {
        try {
          const k = await knotenLesen(a);
          await verbindungLoesen(a, b, k.stand);
          if (wikilinkIds(k.rumpf || '').includes(b)) {
            kante.removeData('von'); kante.removeData('grund');
            kanteZeigen(a, b, 'Gelöst. Die Verbindung steht aber auch im Text und bleibt deshalb.');
          } else {
            kante.remove();
            feldSchliessen();
            hinweis.textContent = 'Verbindung gelöst.';
          }
          aenderung();
        } catch (e) { status.textContent = 'Lösen fehlgeschlagen: ' + (e.message || (e.konflikt ? 'der Knoten wurde gerade geändert' : 'Fehler')); }
      } }, 'Verbindung lösen'));
    } else {
      knoepfe.append(el('a', { class: 'knopf klein', href: '#k=' + a }, 'Zum Text von ' + titel(a)));
    }
    knoepfe.append(el('button', { type: 'button', class: 'knopf klein', onclick: feldSchliessen }, 'Schließen'));
    teile.push(knoepfe, status);
    feldZeigen(teile, kante);
    const eingabe = feld.querySelector('input');
    if (fokus && eingabe) eingabe.focus({ preventScroll: true });
  }

  function feldZeigen(teile, kante) {
    delete feld.dataset.vorschlag;
    feld.replaceChildren(...teile);
    feld.hidden = false;
    if (feld.scrollIntoView) feld.scrollIntoView({ block: 'nearest' });
    // Liegt die Verbindung (samt Knoten) unter dem Feld, das Netz so weit nach unten schieben, dass sie frei wird.
    const bb = kante.union(kante.connectedNodes()).renderedBoundingBox();
    const unten = feld.offsetTop + feld.offsetHeight + 16;
    const rechts = feld.offsetLeft + feld.offsetWidth;
    if (bb.y1 < unten && bb.x1 < rechts) cy.animate({ panBy: { x: 0, y: unten - bb.y1 } }, { duration: 200 });
  }

  // ---- Vorschläge im Netz ----
  function vorschlaegeSetzen(an) {
    vorschlaegeAn = an;
    vorschlagKnopf.setAttribute('aria-pressed', String(an));
    if (!an) { cy.edges('[vorschlag]').remove(); if (!feld.hidden && feld.dataset.vorschlag) feldSchliessen(); return; }
    cy.add(vorschlagKanten(zustand.vorschlaege, zustand.knoten).filter((e) => cy.$id(e.data.id).empty()));
    filterSetzen(zustand.filter);
  }

  function vorschlagFeld(kante) {
    const v = (zustand.vorschlaege || []).find((x) => x && x.id === kante.data('vorschlag'));
    if (!v) return;
    cy.edges().removeClass('gezeigt');
    kante.addClass('gezeigt');
    const status = el('p', { class: 'hinweis', 'aria-live': 'polite' });
    const entscheiden = async (entscheidung) => {
      for (const b of feld.querySelectorAll('button')) b.disabled = true;
      const r = beiEntscheidung ? await beiEntscheidung(v, entscheidung) : { fehler: 'Nicht möglich.' };
      if (r.fehler) { status.textContent = r.fehler; for (const b of feld.querySelectorAll('button')) b.disabled = false; return; }
      const [a, b] = v.knoten;
      // Angenommen: die echte Verbindung steht jetzt im Netz (laden() hat abgeglichen); sonst nur die Meldung.
      if (r.status === 'angenommen' && cy.$id('e:' + a + '>' + b).nonempty()) kanteZeigen(a, b, r.text);
      else if (r.status === 'angenommen' && cy.$id('e:' + b + '>' + a).nonempty()) kanteZeigen(b, a, r.text);
      else { feldSchliessen(); hinweis.textContent = r.text; }
    };
    const titelVon = titelFunktion(zustand.knoten);
    const teile = [
      el('p', { class: 'kantentitel' }, el('b', { text: vorschlagText(v, titelVon) })),
      el('p', { class: 'grund', text: v.begruendung }),
      el('p', { class: 'hinweis', text: (v.quelle === 'claude' ? 'Vorschlag von Claude' : 'Vorschlag der Analyse') + (typeof v.staerke === 'number' ? ' · Stärke ' + Math.round(v.staerke * 100) + ' %' : '') }),
      el('div', { class: 'kantenzeile' },
        el('button', { type: 'button', class: 'knopf klein haupt', onclick: () => entscheiden('annehmen') }, 'annehmen'),
        el('button', { type: 'button', class: 'knopf klein', onclick: () => entscheiden('ablehnen') }, 'ablehnen'),
        el('button', { type: 'button', class: 'knopf klein', onclick: feldSchliessen }, 'Schließen')),
      status,
    ];
    feldZeigen(teile, kante);
    feld.dataset.vorschlag = v.id;
  }

  cy.on('tap', 'node', (ev) => {
    const n = ev.target;
    if (zeichnenAn) { zeichnenAuf(n); return; }
    if (n.hasClass('gewaehlt')) beiOeffnen(n.id());
    else hervorheben(n);
  });
  cy.on('dbltap', 'node', (ev) => { if (!zeichnenAn) beiOeffnen(ev.target.id()); });
  cy.on('tap', 'edge', (ev) => {
    if (ev.target.data('vorschlag')) { if (!zeichnenAn) vorschlagFeld(ev.target); return; }
    kanteZeigen(ev.target.source().id(), ev.target.target().id());
  });
  cy.on('tap', (ev) => {
    if (ev.target !== cy) return;
    if (zeichnenAn) { quelleSetzen(null); return; }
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
    zerstoeren() { speichernJetzt(); document.removeEventListener('keydown', beiTaste); if (dunkel.removeEventListener) dunkel.removeEventListener('change', beiSchema); cy.destroy(); },
  };
}
