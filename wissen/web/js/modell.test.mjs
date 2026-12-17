// Tests der reinen Modellfunktionen. Aufruf: node --test wissen/web/js/
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
import test from 'node:test';
import assert from 'node:assert/strict';
import { TYPEN, TYP_STIL, elementeAusIndex, filtern, suchFiltern, alleTags, zuletzt, zeitlichePositionen, neuLinkBauen, neuLinkLesen, medienPfade, wikilinkIds, wikilinksZuMarkdown, verweisZiel, uebersichtVergleichen, kanteFinden, vorschlagKanten, vorschlagText, entscheidungText } from './modell.js';

const k = (id, extra = {}) => ({ id, titel: id, typ: 'idee', status: 'keim', tags: [], verbindungen: [], erstellt: '2026-12-01T10:00', geaendert: '2026-12-01T10:00', kurz: '', ...extra });

test('TYP_STIL hat die vorgeschriebenen Formen', () => {
  const formen = { idee: 'ellipse', konzept: 'round-rectangle', quelle: 'diamond', technik: 'hexagon', algorithmus: 'triangle', arbeitspapier: 'rectangle', antrag: 'star' };
  assert.deepEqual(TYPEN, Object.keys(formen));
  for (const t of TYPEN) assert.equal(TYP_STIL[t].form, formen[t]);
});

test('elementeAusIndex: Kante zu fehlender ID entfällt ohne Fehler', () => {
  const el = elementeAusIndex([k('a', { verbindungen: ['fehlt', 'b'] }), k('b')]);
  assert.equal(el.filter((e) => e.data.source).length, 1);
  assert.equal(el.filter((e) => !e.data.source).length, 2);
  assert.ok(el.every((e) => e.data.target !== 'fehlt'));
});

test('elementeAusIndex: doppelte Verbindung ergibt eine Kante', () => {
  const el = elementeAusIndex([k('a', { verbindungen: ['b', 'b'] }), k('b')]);
  assert.equal(el.filter((e) => e.data.source).length, 1);
});

test('elementeAusIndex: nur Kanten in von_claude tragen von claude', () => {
  const el = elementeAusIndex([k('a', { verbindungen: ['b', 'c'], von_claude: ['c'] }), k('b'), k('c'), k('d', { verbindungen: ['a'] })]);
  const kante = (q, z) => el.find((e) => e.data.source === q && e.data.target === z);
  assert.equal(kante('a', 'c').data.von, 'claude');
  assert.equal(kante('a', 'b').data.von, undefined);
  assert.equal(kante('d', 'a').data.von, undefined);
});

test('elementeAusIndex: leere und kaputte Eingabe', () => {
  assert.deepEqual(elementeAusIndex([]), []);
  assert.deepEqual(elementeAusIndex(null), []);
  assert.equal(elementeAusIndex([k('a', { verbindungen: null })]).length, 1);
});

test('neuLink: Rundreise mit Umlauten und Anführungszeichen', () => {
  const o = { titel: 'Öko – „Test“', typ: 'idee', tags: ['a'], text: 'x', gespraech: 'y' };
  const h = neuLinkBauen(o);
  assert.ok(h.startsWith('#neu='));
  assert.ok(!/[+/=]/.test(h.slice(5)));
  assert.deepEqual(neuLinkLesen(h), o);
});

test('neuLinkLesen: kaputt ergibt null', () => {
  assert.equal(neuLinkLesen('#neu=kaputt'), null);
  assert.equal(neuLinkLesen('#liste'), null);
  assert.equal(neuLinkLesen(''), null);
});

test('zeitlichePositionen: früher heißt weiter links, Typ bestimmt die Zeile', () => {
  const p = zeitlichePositionen([
    k('spaet', { erstellt: '2026-12-11T09:00' }),
    k('frueh', { erstellt: '2026-12-01T09:00' }),
    k('quelle1', { typ: 'quelle', erstellt: '2026-12-01T10:00' }),
  ]);
  assert.equal(p.frueh[0], 0);
  assert.equal(p.spaet[0], 400);
  assert.ok(p.frueh[0] < p.spaet[0]);
  assert.equal(p.frueh[1], 0);
  assert.equal(p.quelle1[1], TYPEN.indexOf('quelle') * 140);
});

test('zeitlichePositionen: gleicher Tag und Typ wird um 22 versetzt', () => {
  const p = zeitlichePositionen([k('a'), k('b'), k('c')]);
  assert.deepEqual([p.a[1], p.b[1], p.c[1]], [0, 22, 44]);
});

test('filtern: Tag und Text ohne Groß-/Kleinschreibung', () => {
  const liste = [k('a', { titel: 'Isovist Felder', tags: ['Raum'] }), k('b', { titel: 'Anderes', kurz: 'enthält isovist', tags: ['x'] }), k('c', { typ: 'quelle', titel: 'Isovist' })];
  assert.deepEqual(filtern(liste, { tag: 'raum' }).map((e) => e.id), ['a']);
  assert.deepEqual(filtern(liste, { text: 'ISOVIST' }).map((e) => e.id), ['a', 'b', 'c']);
  assert.deepEqual(filtern(liste, { text: 'isovist', typ: 'quelle' }).map((e) => e.id), ['c']);
  assert.equal(filtern(liste, {}).length, 3);
  assert.equal(filtern(liste, { status: 'ruht' }).length, 0);
});

test('medienPfade ersetzt nur medien/<id>/-Verweise', () => {
  const md = '![a](medien/mein_id/bild.png) ![b](medien/anderer/x.png) [c](https://x/medien/mein_id/y.png)';
  const aus = medienPfade(md, 'mein_id');
  assert.ok(aus.includes('![a](api.php?aktion=medium&id=mein_id&datei=bild.png)'));
  assert.ok(aus.includes('![b](medien/anderer/x.png)'));
  assert.ok(aus.includes('[c](https://x/medien/mein_id/y.png)'));
});

test('zuletzt sortiert nach geaendert absteigend', () => {
  const l = [k('a', { geaendert: '2026-12-01T10:00' }), k('b', { geaendert: '2026-12-03T10:00' }), k('c', { geaendert: '2026-12-02T10:00' })];
  assert.deepEqual(zuletzt(l, 2).map((e) => e.id), ['b', 'c']);
  assert.deepEqual(l.map((e) => e.id), ['a', 'b', 'c']);
});

test('wikilinkIds findet IDs mit und ohne Anzeigetext, eindeutig', () => {
  assert.deepEqual(wikilinkIds('a [[eins]] b [[zwei|Zwei]] c [[eins]] [[Gross]] [[a b]]'), ['eins', 'zwei']);
});

test('wikilinksZuMarkdown baut nur Links mit gültiger ID und maskiert den Text', () => {
  assert.equal(wikilinksZuMarkdown('siehe [[eins]]', { eins: 'Erster [Teil]' }), 'siehe [Erster \\[Teil\\]](#k=eins)');
  assert.equal(wikilinksZuMarkdown('[[zwei|Anzeige]] [[ba"d]]'), '[Anzeige](#k=zwei) [[ba"d]]');
  assert.equal(wikilinksZuMarkdown('[[eins]]'), '[eins](#k=eins)');
});

test('verweisZiel: DOI und http(s) werden Links, alles andere bleibt Text', () => {
  assert.equal(verweisZiel('10.1000/xyz.5').href, 'https://doi.org/10.1000/xyz.5');
  assert.equal(verweisZiel('doi: 10.1000/xyz').href, 'https://doi.org/10.1000/xyz');
  assert.equal(verweisZiel('https://doi.org/10.1000/xyz').href, 'https://doi.org/10.1000/xyz');
  assert.equal(verweisZiel('https://example.org/a b').href, 'https://example.org/a%20b');
  assert.equal(verweisZiel('http://example.org').href, 'http://example.org/');
  for (const s of ['javascript:alert(1)', 'data:text/html,x', 'ftp://x.org/a', 'Müller 2020, S. 4', 'https://', '//evil.org']) {
    assert.equal(verweisZiel(s).href, null, s);
    assert.equal(verweisZiel(s).text, s);
  }
});

test('wikilinksZuMarkdown: IDs wie constructor und __proto__ werfen nicht', () => {
  assert.equal(wikilinksZuMarkdown('[[constructor]] [[__proto__]] [[valueof]]', {}), '[constructor](#k=constructor) [__proto__](#k=__proto__) [valueof](#k=valueof)');
  assert.equal(wikilinksZuMarkdown('[[constructor]]', { constructor: 'Echter Titel' }), '[Echter Titel](#k=constructor)');
});

test('suchFiltern: Volltext-Treffer des Servers zählen nur zum passenden Suchtext, Filter bleiben', () => {
  const liste = [k('a', { titel: 'Alpha' }), k('b', { titel: 'Beta', typ: 'quelle' }), k('c', { titel: 'Gamma', status: 'ruht', tags: ['raum'] })];
  assert.deepEqual(suchFiltern(liste, { text: 'tief' }, null).map((x) => x.id), []);
  const suche = { q: 'tief', treffer: new Map([['b', '… tief im Text …'], ['c', 'x']]) };
  assert.deepEqual(suchFiltern(liste, { text: 'tief' }, suche).map((x) => x.id), ['b', 'c']);
  assert.deepEqual(suchFiltern(liste, { text: 'tief ' }, suche).map((x) => x.id), ['b', 'c']);
  assert.deepEqual(suchFiltern(liste, { text: 'tiefer' }, suche).map((x) => x.id), []);
  assert.deepEqual(suchFiltern(liste, { text: 'tief', typ: 'quelle' }, suche).map((x) => x.id), ['b']);
  assert.deepEqual(suchFiltern(liste, { text: 'tief', status: 'ruht', tag: 'raum' }, suche).map((x) => x.id), ['c']);
  assert.deepEqual(suchFiltern(liste, { text: 'alp' }, suche).map((x) => x.id), ['a']);
  assert.deepEqual(suchFiltern(liste, { status: 'ruht' }, null).map((x) => x.id), ['c']);
});

test('alleTags: eindeutig, sortiert, nur Texte', () => {
  assert.deepEqual(alleTags([k('a', { tags: ['raum', 'Graph'] }), k('b', { tags: ['raum', 3, null, ' '] }), k('c', { tags: 'kein' }), null]), ['Graph', 'raum']);
});

test('uebersichtVergleichen: gleiche Übersicht ist keine Änderung', () => {
  const a = [k('a'), k('b', { verbindungen: ['a'] })];
  const r = uebersichtVergleichen(a, JSON.parse(JSON.stringify(a)));
  assert.equal(r.geaendert, false);
  assert.deepEqual(r.neu, []);
});

test('uebersichtVergleichen: neuer Knoten wird gemeldet', () => {
  const r = uebersichtVergleichen([k('a')], [k('a'), k('b')]);
  assert.equal(r.geaendert, true);
  assert.deepEqual(r.neu, ['b']);
});

test('uebersichtVergleichen: geänderter oder entfernter Knoten ist Änderung ohne neue IDs', () => {
  assert.deepEqual(uebersichtVergleichen([k('a')], [k('a', { titel: 'anders' })]), { geaendert: true, neu: [] });
  assert.deepEqual(uebersichtVergleichen([k('a'), k('b')], [k('a')]), { geaendert: true, neu: [] });
});

test('uebersichtVergleichen: Unsinn vom Server zählt als leere Liste', () => {
  assert.deepEqual(uebersichtVergleichen([], null), { geaendert: false, neu: [] });
  assert.deepEqual(uebersichtVergleichen([k('a')], undefined), { geaendert: true, neu: [] });
});

test('elementeAusIndex: Herkunft und Grund der Kante aus kanten', () => {
  const el = elementeAusIndex([
    k('a', { verbindungen: ['b', 'c', 'd'], von_claude: ['b'], kanten: [{ ziel: 'b', von: 'claude', begruendung: 'ähnlich' }, { ziel: 'c', von: 'reinhard', begruendung: '' }] }),
    k('b'), k('c'), k('d'),
  ]);
  const kante = (z) => el.find((e) => e.data.id === 'e:a>' + z).data;
  assert.equal(kante('b').von, 'claude');
  assert.equal(kante('b').grund, 'ähnlich');
  assert.equal(kante('c').von, 'hand');
  assert.equal(kante('c').grund, '');
  assert.equal(kante('d').von, undefined);   // nur im Text
});

test('elementeAusIndex: alter Index ohne kanten nutzt von_claude', () => {
  const el = elementeAusIndex([k('a', { verbindungen: ['b'], von_claude: ['b'] }), k('b')]);
  assert.equal(el.find((e) => e.data.id === 'e:a>b').data.von, 'claude');
});

test('kanteFinden: findet die Verbindung in beiden Richtungen', () => {
  const kn = [k('a', { verbindungen: ['b'] }), k('b'), k('c')];
  assert.deepEqual(kanteFinden(kn, 'a', 'b'), { von: 'a', ziel: 'b' });
  assert.deepEqual(kanteFinden(kn, 'b', 'a'), { von: 'a', ziel: 'b' });
  assert.equal(kanteFinden(kn, 'a', 'c'), null);
});

test('elementeAusIndex: beide Richtungen ergeben eine Kante, die gezeichnete gewinnt', () => {
  const el = elementeAusIndex([
    k('a', { verbindungen: ['b'] }),
    k('b', { verbindungen: ['a'], kanten: [{ ziel: 'a', von: 'reinhard', begruendung: 'x' }] }),
  ]);
  const kanten = el.filter((e) => e.data.source);
  assert.equal(kanten.length, 1);
  assert.equal(kanten[0].data.id, 'e:b>a');
  assert.equal(kanten[0].data.von, 'hand');
});

// ---- Vorschläge ----

const vs = (id, art, knoten, extra = {}) => ({ id, art, knoten, wert: '', begruendung: 'weil', quelle: 'analyse', staerke: 0.5, status: 'offen', erstellt: '2026-12-17T10:00', entschieden: '', ...extra });

test('vorschlagKanten: nur offene Verbindungen zwischen vorhandenen, noch unverbundenen Knoten', () => {
  const knoten = [k('a'), k('b'), k('c', { verbindungen: ['a'] })];
  const liste = [
    vs('v_1', 'verbindung', ['a', 'b']),
    vs('v_2', 'verbindung', ['a', 'fehlt']),
    vs('v_3', 'tag', ['a'], { wert: 'x' }),
    vs('v_4', 'grund', ['a', 'b'], { wert: 'g' }),
    vs('v_5', 'verbindung', ['b', 'c'], { status: 'abgelehnt' }),
    vs('v_6', 'verbindung', ['a', 'c']),   // a–c besteht (c verweist auf a)
    vs('v_7', 'verbindung', ['c', 'b']),
  ];
  assert.deepEqual(vorschlagKanten(liste, knoten), [
    { data: { id: 'v:v_1', source: 'a', target: 'b', vorschlag: 'v_1' } },
    { data: { id: 'v:v_7', source: 'c', target: 'b', vorschlag: 'v_7' } },
  ]);
});

test('vorschlagKanten verträgt Unsinn', () => {
  assert.deepEqual(vorschlagKanten(null, null), []);
  assert.deepEqual(vorschlagKanten([null, { art: 'verbindung' }, vs('v_1', 'verbindung', ['a'])], [k('a')]), []);
});

test('vorschlagText für alle vier Arten', () => {
  const titel = { a: 'Alpha', b: 'Beta', c: 'Gamma' };
  assert.equal(vorschlagText(vs('v_1', 'verbindung', ['a', 'c']), titel), 'Alpha und Gamma verbinden');
  assert.equal(vorschlagText(vs('v_2', 'tag', ['a'], { wert: 'space syntax' }), titel), 'Tag ‚space syntax‘ für Alpha');
  assert.equal(vorschlagText(vs('v_3', 'grund', ['a', 'b'], { wert: 'gleiche Quelle' }), titel), 'Grund für Alpha – Beta: gleiche Quelle');
  assert.equal(vorschlagText(vs('v_4', 'typ', ['c'], { wert: 'quelle' }), titel), 'Typ ‚quelle‘ für Gamma');
});

test('vorschlagText: Titel als Funktion, fehlender Titel fällt auf die ID zurück, kein Prototyp-Treffer', () => {
  assert.equal(vorschlagText(vs('v_1', 'verbindung', ['a', 'zz']), (id) => (id === 'a' ? 'Alpha' : '')), 'Alpha und zz verbinden');
  assert.equal(vorschlagText(vs('v_2', 'typ', ['constructor'], { wert: 'idee' }), {}), 'Typ ‚idee‘ für constructor');
});

test('entscheidungText', () => {
  assert.equal(entscheidungText('angenommen'), 'Angenommen.');
  assert.equal(entscheidungText('abgelehnt'), 'Abgelehnt.');
  assert.match(entscheidungText('veraltet'), /^Der Vorschlag ist veraltet/);
});
