// Listenansicht: Filter nach Typ, Status und Tag, Suche (Titel, Tags, Kurztext sofort, Volltext vom Server),
// Zeilen mit Titel, Typ, Status, Kurztext oder Fundstelle und Datum.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import { TYPEN, STATUS, TYP_STIL, suchFiltern, zuletzt, alleTags } from './modell.js';
import { el } from './dom.js';

export const STATUS_NAME = { keim: 'Keim', in_arbeit: 'in Arbeit', umgesetzt: 'umgesetzt', ruht: 'ruht' };

function datum(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s || '');
  return m ? m[3] + '.' + m[2] + '.' + m[1] : '';
}

export function typMarke(typ) {
  return el('span', { class: 'typ', style: '--typ:' + (TYP_STIL[typ] ? TYP_STIL[typ].farbe : 'var(--muted)') }, el('i', { 'aria-hidden': 'true' }), typ);
}

function chips(name, werte, aktuell, beschriftung, waehlen) {
  return el('div', { class: 'chips', role: 'group', 'aria-label': name },
    werte.map((w) => el('button', {
      type: 'button', class: 'chip', 'aria-pressed': String(aktuell === w),
      onclick: () => waehlen(aktuell === w ? '' : w),
    }, beschriftung(w))));
}

export function listeRendern(box, zustand, beiFilter) {
  box.replaceChildren();
  const f = zustand.filter;
  const tags = alleTags(zustand.knoten);
  if (f.tag && !tags.includes(f.tag)) tags.unshift(f.tag);
  const tagWahl = el('select', { class: 'tagwahl', 'aria-label': 'Nach Tag filtern', onchange: (e) => { f.tag = e.target.value; beiFilter(); } },
    el('option', { value: '' }, 'alle Tags'), tags.map((t) => el('option', { value: t, selected: t === f.tag }, t)));
  box.append(chips('Nach Typ filtern', TYPEN, f.typ, (t) => t, (w) => { f.typ = w; beiFilter(); }),
    el('div', { class: 'filterzeile' },
      chips('Nach Status filtern', STATUS, f.status, (s) => STATUS_NAME[s], (w) => { f.status = w; beiFilter(); }),
      tags.length ? tagWahl : null));

  if (!zustand.knoten.length) {
    if (zustand.fehler) {
      box.append(el('p', { class: 'leer' }, el('b', { text: 'Die Knoten konnten nicht geladen werden.' }), ' Bitte die Seite neu laden. (' + zustand.fehler + ')'));
    } else {
      box.append(el('p', { class: 'leer' }, el('b', { text: 'Noch keine Knoten' }), ' Mit „Schnell notieren“ entsteht der erste.'));
    }
    return;
  }
  const treffer = zuletzt(suchFiltern(zustand.knoten, f, zustand.suche), Infinity);
  if (!treffer.length) {
    box.append(el('p', { class: 'leer', text: 'Keine Treffer für diesen Filter.' }));
    return;
  }
  const q = (f.text || '').trim();
  const fund = zustand.suche && zustand.suche.q === q ? zustand.suche.treffer : null;
  box.append(el('div', { class: 'zeilen' }, treffer.map((k) => {
    const text = (fund && fund.get(k.id)) || k.kurz;
    return el('a', { class: zustand.neu && zustand.neu.has(k.id) ? 'zeile neu' : 'zeile', href: '#k=' + k.id },
      el('span', { class: 'titel', text: k.titel || k.id }),
      el('span', { class: 'meta' }, typMarke(k.typ), el('span', { class: 'status', text: STATUS_NAME[k.status] || k.status }),
        k.bearbeitet === false ? el('span', { class: 'status', text: 'unbearbeitet' }) : null,
        el('time', { text: datum(k.geaendert) })),
      text ? el('span', { class: 'kurz', text }) : null);
  })));
}
