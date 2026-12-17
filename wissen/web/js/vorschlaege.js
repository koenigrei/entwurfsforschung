// Vorschläge (von Claude oder der Analyse): die Liste aller offenen Vorschläge und die einzelne Zeile, die auch auf der Knotenseite steht.
// Nichts wird von selbst ausgeführt: erst „annehmen“ schreibt in den Kopf des Knotens (der Notiz-Text bleibt, siehe Bibliothek).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 17.12.2026 · CC BY 4.0
import { el } from './dom.js';
import { vorschlagText } from './modell.js';

const liste = (x) => (Array.isArray(x) ? x : []);

export function titelFunktion(knoten) {
  const m = new Map(liste(knoten).filter((k) => k && typeof k.id === 'string').map((k) => [k.id, k.titel || k.id]));
  return (id) => m.get(id) || id;
}

const QUELLE = { analyse: 'Analyse', claude: 'Claude' };
const prozent = (x) => Math.round(x * 100) + ' %';

// Eine Zeile (li): Satz, Begründung, Herkunft, Knöpfe. beiEntscheidung(v, 'annehmen'|'ablehnen') -> {status, text} oder {fehler};
// nachher(ergebnis) läuft danach (Knotenseite: neu lesen). Die Zeile zeigt das Ergebnis, die Knöpfe verschwinden.
export function vorschlagZeile(v, titel, beiEntscheidung, nachher) {
  const meldung = el('p', { class: 'hinweis', role: 'status' });
  const knoepfe = el('div', { class: 'kantenzeile' });
  const entscheiden = async (entscheidung) => {
    for (const b of knoepfe.querySelectorAll('button')) b.disabled = true;
    const r = await beiEntscheidung(v, entscheidung);
    if (r && r.fehler) {
      meldung.textContent = r.fehler;
      for (const b of knoepfe.querySelectorAll('button')) b.disabled = false;
      return;
    }
    meldung.textContent = r.text;
    knoepfe.remove();
    if (nachher) nachher(r);
  };
  knoepfe.append(
    el('button', { type: 'button', class: 'knopf klein haupt', onclick: () => entscheiden('annehmen') }, 'annehmen'),
    el('button', { type: 'button', class: 'knopf klein', onclick: () => entscheiden('ablehnen') }, 'ablehnen'));
  const herkunft = [QUELLE[v.quelle] || v.quelle, typeof v.staerke === 'number' ? 'Stärke ' + prozent(v.staerke) : ''].filter(Boolean).join(' · ');
  return el('li', { class: 'vorschlag' },
    el('p', { class: 'vorschlagtext', text: vorschlagText(v, titel) }),
    el('p', { class: 'grund', text: v.begruendung }),
    el('p', { class: 'hinweis', text: herkunft }),
    knoepfe, meldung);
}

// Die Liste im Abschnitt #vorschlaege: offene Vorschläge, stärkste zuerst (so liefert sie der Server). zustand.vorschlagMeldung:
// Ergebnis der letzten Entscheidung (bleibt stehen, auch wenn die Zeile mit dem Neuladen verschwindet).
export function vorschlaegeRendern(box, zustand, { beiEntscheidung }) {
  const titel = titelFunktion(zustand.knoten);
  const offen = liste(zustand.vorschlaege).filter((v) => v && v.status === 'offen');
  const teile = [];
  if (zustand.vorschlagMeldung) teile.push(el('p', { class: 'meldung', role: 'status', text: zustand.vorschlagMeldung }));
  if (!offen.length) {
    teile.push(el('p', { class: 'leer', text: zustand.geladen && zustand.fehler ? 'Die Vorschläge konnten nicht geladen werden.' : 'Keine offenen Vorschläge.' }));
  } else {
    teile.push(el('ul', { class: 'vorschlagliste' }, offen.map((v) => {
      const zeile = vorschlagZeile(v, titel, beiEntscheidung);
      const links = liste(v.knoten).flatMap((id, i) => [i ? ', ' : '', el('a', { href: '#k=' + id, text: titel(id) })]);
      zeile.append(el('p', { class: 'hinweis' }, 'Öffnen: ', links));
      return zeile;
    })));
  }
  box.replaceChildren(...teile);
}
