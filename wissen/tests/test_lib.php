<?php
// Test für gemeinsam/wissen_lib.php: php wissen/tests/test_lib.php
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
require __DIR__ . '/hilfe.php';
require __DIR__ . '/../gemeinsam/wissen_lib.php';

pruefe(wissen_slug('Isovist-Felder als Entwurfssignal', []) === 'isovist_felder_als_entwurfssignal', 'slug einfach');
pruefe(wissen_slug('Ökologie & Stadt', []) === 'oekologie_stadt', 'slug umlaute');
pruefe(wissen_slug('Straße', []) === 'strasse', 'slug ß');
pruefe(wissen_slug('ÄÖÜ Test', []) === 'aeoeue_test', 'slug grossbuchstaben');
pruefe(wissen_slug('Café Éclair', []) === 'cafe_eclair', 'slug akzente');
pruefe(wissen_slug('!!!', []) === 'knoten', 'slug leer');
pruefe(wissen_slug('Idee', ['idee', 'idee_2']) === 'idee_3', 'slug eindeutig');
pruefe(strlen(wissen_slug(str_repeat('lang ', 40), [])) <= 80, 'slug max 80');
pruefe(wissen_wikilinks("a [[x_1]] b [[y|Y]] [[x_1]] [[Ungültig!]]") === ['x_1', 'y'], 'wikilinks');
$kopf = ['id' => 'a', 'titel' => 'Ä: "zitiert"', 'typ' => 'idee', 'status' => 'keim', 'tags' => ['t1'],
         'erstellt' => '2026-12-13T09:12', 'geaendert' => '2026-12-13T09:12', 'herkunft' => 'web', 'bearbeitet' => false,
         'verweise' => [], 'verbindungen' => [['ziel' => 'b', 'von' => 'claude', 'begruendung' => 'weil', 'datum' => '2026-12-13']],
         'eigenes' => 'bleibt'];
$text = wissen_fm_schreiben($kopf, "Text\n---\nnoch Text\n");
$l = wissen_fm_lesen($text);
pruefe($l['kopf'] == $kopf, 'frontmatter rundreise inkl. unbekannter schluessel');
pruefe($l['rumpf'] === "Text\n---\nnoch Text\n", '--- im rumpf bleibt rumpf');
pruefe(strpos($text, "---\nid: a\ntitel: \"Ä: \\\"zitiert\\\"\"\n") === 0, 'schreibformat');
$o = wissen_fm_lesen("---\ntitel: Frei\ntags:\n  - a\n  - b\n---\nR");
pruefe($o['kopf']['tags'] === ['a', 'b'] && $o['kopf']['titel'] === 'Frei', 'obsidian-blockliste');
pruefe(wissen_fm_lesen("ohne kopf")['kopf'] === [], 'ohne frontmatter');
$warf = false;
try { wissen_fm_schreiben(['id' => 'a', 'titel' => "\xC3\x28"], ''); } catch (Exception $e) { $warf = true; }
pruefe($warf, 'ungültiges UTF-8 beim Schreiben wirft');
// ---- Task 2: Ablage ----
$ordner = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_test_' . bin2hex(random_bytes(4));
putenv('WISSEN_ORDNER=' . $ordner);   // Ordner existiert noch nicht: erster Aufruf legt ihn an
function aufraeumen($d) {
    if (!is_dir($d)) return;
    foreach (scandir($d) as $n) { if ($n === '.' || $n === '..') continue; $p = $d . '/' . $n; is_dir($p) ? aufraeumen($p) : @unlink($p); }
    @rmdir($d);
}
pruefe(wissen_index() === [], 'leere sammlung: index leer');
pruefe(is_dir($ordner . '/knoten') && is_dir($ordner . '/medien') && is_dir($ordner . '/papierkorb'), 'ordner angelegt');
$a = wissen_knoten_anlegen(['titel' => 'Erste Idee', 'rumpf' => 'Siehe [[zweite]]', 'gespraech' => 'Diktat …'], 'web');
pruefe($a['id'] === 'erste_idee' && strlen($a['stand']) === 16, 'anlegen');
$k = wissen_knoten_lesen('erste_idee');
pruefe($k['kopf']['typ'] === 'idee' && $k['kopf']['status'] === 'keim' && $k['kopf']['herkunft'] === 'web', 'standardwerte');
pruefe($k['stand'] === $a['stand'], 'stand aus anlegen = stand beim lesen');
pruefe(count(wissen_tabs('erste_idee', 'gespraech')) === 1, 'gespraech als tab abgelegt');
$neu = wissen_knoten_speichern('erste_idee', ['status' => 'in_arbeit', 'id' => 'boese'], 'Neuer Text', $a['stand'], 'web');
pruefe(wissen_knoten_lesen('erste_idee')['kopf']['id'] === 'erste_idee', 'id unveraenderlich');
pruefe(wissen_knoten_lesen('erste_idee')['kopf']['status'] === 'in_arbeit' && wissen_knoten_lesen('erste_idee')['rumpf'] === 'Neuer Text', 'speichern wirkt (rename ueber vorhandene datei)');
try { wissen_knoten_speichern('erste_idee', [], 'x', $a['stand'], 'web'); pruefe(false, 'konflikt'); }
catch (WissenFehler $e) { pruefe($e->http === 409 && $e->daten['stand'] === $neu, 'konflikt 409 mit aktuellem stand'); }
wissen_verbindung_setzen('erste_idee', 'zweite', 'claude', 'weil', 'konnektor');
$i = wissen_index();
pruefe($i[0]['verbindungen'] === ['zweite'], 'index: verbindungen aus liste und wikilinks eindeutig');
$f = $ordner . '/knoten/erste_idee.md';
file_put_contents($f, str_replace('Neuer Text', 'Hand', file_get_contents($f)));
touch($f, time() + 5); clearstatcache();   // erst schreiben, dann Zeitstempel in die Zukunft, sonst gleiche Sekunde wie index.json
pruefe(strpos(wissen_index()[0]['kurz'], 'Hand') !== false, 'index nach bearbeitung von hand neu gebaut');
$lang = str_repeat('ä', 150000);
$b = wissen_knoten_anlegen(['titel' => 'Lang', 'rumpf' => $lang], 'web');
pruefe(wissen_knoten_lesen('lang')['rumpf'] === $lang, '150000 zeichen gespeichert');
pruefe(count(wissen_suche('hand', null, null)) === 1, 'suche');
wissen_papierkorb('lang', 'web');
pruefe(count(wissen_index()) === 1 && count(glob($ordner . '/papierkorb/*')) >= 1, 'papierkorb');
try { wissen_knoten_lesen('../x'); pruefe(false, 'id-pruefung'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'ungueltige id 400'); }
pruefe(count(file($ordner . '/protokoll.jsonl')) >= 4, 'protokoll');

// Zusätzliche Fälle
try { wissen_knoten_lesen('gibt_es_nicht'); pruefe(false, '404'); } catch (WissenFehler $e) { pruefe($e->http === 404, 'fehlender knoten 404'); }
try { wissen_knoten_anlegen(['titel' => ''], 'web'); pruefe(false, 'titel pflicht'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'leerer titel 400'); }
try { wissen_knoten_anlegen(['titel' => 'X', 'typ' => 'unsinn'], 'web'); pruefe(false, 'typ'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'ungueltiger typ 400'); }
try { wissen_knoten_anlegen(['titel' => 'X', 'rumpf' => str_repeat('a', 200001)], 'web'); pruefe(false, 'zu lang'); } catch (WissenFehler $e) { pruefe($e->http === 413, 'rumpf zu lang 413'); }
$d = wissen_knoten_anlegen(['titel' => 'Erste Idee', 'herkunft' => 'diktat', 'bearbeitet' => false], 'konnektor');
pruefe($d['id'] === 'erste_idee_2' && wissen_knoten_lesen('erste_idee_2')['kopf']['herkunft'] === 'diktat' && wissen_knoten_lesen('erste_idee_2')['kopf']['bearbeitet'] === false, 'doppelter titel _2, herkunft, bearbeitet');
$e2 = wissen_knoten_anlegen(['titel' => 'Quelle X'], 'claude');
pruefe(wissen_knoten_lesen($e2['id'])['kopf']['herkunft'] === 'claude', 'herkunft standard = quelle');
$e3 = wissen_knoten_anlegen(['titel' => 'Quelle Y'], 'konnektor');
pruefe(wissen_knoten_lesen($e3['id'])['kopf']['herkunft'] === 'web', 'herkunft unbekannte quelle -> web');
wissen_verbindung_setzen('erste_idee', 'zweite', 'claude', 'weil', 'konnektor');   // der Papierkorb von „lang“ hat die Verbindung zum nicht vorhandenen Ziel als Altlast gelöst
$st = wissen_knoten_lesen('erste_idee')['stand'];
$st2 = wissen_verbindung_loesen('erste_idee', 'zweite', $st, 'web');
pruefe(wissen_knoten_lesen('erste_idee')['kopf']['verbindungen'] === [] && $st2 !== $st, 'verbindung geloest');
try { wissen_verbindung_loesen('erste_idee', 'zweite', $st, 'web'); pruefe(false, 'loesen konflikt'); } catch (WissenFehler $e) { pruefe($e->http === 409, 'loesen mit altem stand 409'); }
try { wissen_verbindung_setzen('erste_idee', '../x', 'claude', 'w', 'web'); pruefe(false, 'ziel id'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'verbindung: ungueltiges ziel 400'); }
// Null und falsche Typen beim Speichern
$vor = file_get_contents($ordner . '/knoten/erste_idee_2.md');
$stv = wissen_knoten_lesen('erste_idee_2')['stand'];
foreach ([['titel' => null], ['typ' => null], ['status' => null], ['tags' => 'kein array'], ['bearbeitet' => 'ja']] as $bad) {
    try { wissen_knoten_speichern('erste_idee_2', $bad, null, $stv, 'web'); pruefe(false, 'ungueltig ' . key($bad)); }
    catch (WissenFehler $e) { pruefe($e->http === 400 && file_get_contents($ordner . '/knoten/erste_idee_2.md') === $vor, 'speichern ' . key($bad) . ' ungueltig: 400, Datei unveraendert'); }
}
try { wissen_knoten_anlegen(['titel' => 'N', 'tags' => 'x'], 'web'); pruefe(false, 'anlegen tags'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'anlegen: tags kein array 400'); }
// Tabs
wissen_tab_ablegen('erste_idee', 'claude', 'Überblick Stand', 'Text 1', 'claude');
$t2 = wissen_tab_ablegen('erste_idee', 'claude', 'Überblick Stand', 'Text 2', 'claude');
$tabs = wissen_tabs('erste_idee', 'claude');
pruefe(count($tabs) === 2 && $tabs[0]['titel'] === 'Überblick Stand' && preg_match('/^\d{4}-\d\d-\d\d_ueberblick_stand(_2)?\.md$/', $tabs[0]['datei']) && $t2 !== '', 'claude-tabs, kollision _2');
pruefe(in_array('Text 1', array_column($tabs, 'text')) && in_array('Text 2', array_column($tabs, 'text')), 'tab-text');
pruefe(wissen_tabs('erste_idee', 'gespraech') !== [] && wissen_tabs('zweite_ohne', 'claude') === [], 'tabs leer fuer fehlenden knoten');
// Suche
$s = wissen_suche('erste', 'idee', null);
pruefe(count($s) >= 2 && isset($s[0]['treffer']), 'suche titel, treffer vorhanden');
wissen_knoten_speichern($e2['id'], ['tags' => ['alpha']], 'Hand ist hier ein langer Satz', wissen_knoten_lesen($e2['id'])['stand'], 'web');
pruefe(count(wissen_suche('', null, 'alpha')) === 1 && count(wissen_suche('', 'konzept', null)) === 0, 'suche filter tag/typ');
$s = wissen_suche('HAND', null, null);
pruefe(count($s) === 2 && strpos(implode('|', array_column($s, 'treffer')), 'ist hier') !== false, 'suche ohne grossschreibung, ausschnitt');
// Ansichten
pruefe(wissen_ansichten() === [], 'ansichten leer');
wissen_ansicht_frei_mergen(['a' => [1, 2.5]]);
wissen_ansicht_frei_mergen(['b' => [3, 4], 'a' => [9, 9]]);
$an = wissen_ansichten();
pruefe($an['frei']['positionen'] == ['a' => [9, 9], 'b' => [3, 4]], 'ansicht frei: merge, neue Werte gewinnen');
foreach ([['X!' => [1, 2]], ['a' => [1]], ['a' => ['x', 2]], ['a' => [1, 2, 3]], ['a' => 'xy']] as $bad) {
    try { wissen_ansicht_frei_mergen($bad); pruefe(false, 'ansicht ungueltig'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'ansicht ungueltig: 400'); }
}
$viele = []; for ($i = 0; $i < 5001; $i++) $viele['k' . $i] = [0, 0];
try { wissen_ansicht_frei_mergen($viele); pruefe(false, 'ansicht zu viele'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'ansicht: mehr als 5000 abgelehnt'); }
// Ziffern-IDs
wissen_ansicht_frei_mergen(['2026' => [1, 2]]);
wissen_ansicht_frei_mergen(['andere' => [3, 4]]);
wissen_ansicht_frei_mergen(['2026' => [7, 8]]);
$pos = wissen_ansichten()['frei']['positionen'];
pruefe(count($pos) === 4 && $pos[2026] === [7, 8] && $pos['andere'] === [3, 4] && $pos['a'] === [9, 9] && $pos['b'] === [3, 4], 'ansicht: Ziffern-ID bleibt unter richtigem Schluessel, neuer Wert gewinnt');
$roh = file_get_contents($ordner . '/ansichten.json');
$dj = json_decode($roh, false);
pruefe(is_object($dj->frei->positionen) && $dj->frei->positionen->{'2026'} === [7, 8] && strpos($roh, '"2026":[7,8]') !== false, 'ansichten.json: positionen Objekt mit Schluessel "2026"');
$z1 = wissen_knoten_anlegen(['titel' => '2026'], 'web');
$z2 = wissen_knoten_anlegen(['titel' => '2026'], 'web');
pruefe($z1['id'] === '2026' && $z2['id'] === '2026_2', 'slug: Ziffern-Titel 2026 und 2026_2');
// Medien
$png = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==');
$tmpb = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_bild_' . bin2hex(random_bytes(4));
file_put_contents($tmpb, $png);
$m1 = wissen_medium_ablegen('erste_idee', 'Mein Bild.JPEG', $tmpb);
$m2 = wissen_medium_ablegen('erste_idee', 'Mein Bild.png', $tmpb);
pruefe($m1 === 'medien/erste_idee/mein_bild.png' && $m2 === 'medien/erste_idee/mein_bild_2.png', 'medium: Endung nach Inhalt, Slug, _2');
pruefe(is_file(wissen_medium_pfad('erste_idee', 'mein_bild.png')), 'medium_pfad findet Datei');
file_put_contents($tmpb, "<?php echo 1;");
try { wissen_medium_ablegen('erste_idee', 'x.png', $tmpb); pruefe(false, 'medium php'); } catch (WissenFehler $e) { pruefe($e->http === 400, 'medium: kein Bild 400'); }
file_put_contents($tmpb, $png . str_repeat("\0", WISSEN_MEDIUM_MAX));
try { wissen_medium_ablegen('erste_idee', 'x.png', $tmpb); pruefe(false, 'medium gross'); } catch (WissenFehler $e) { pruefe($e->http === 413, 'medium: über 5 MB 413'); }
unlink($tmpb);
try { wissen_medium_ablegen('gibt_es_nicht', 'x.png', $tmpb); pruefe(false, 'medium'); } catch (WissenFehler $e) { pruefe(true, 'medium: fehlende Datei/Knoten abgelehnt'); }
foreach (['../x.png', 'a.php', 'A.png', 'a/b.png', 'a.png/'] as $bad) {
    try { wissen_medium_pfad('erste_idee', $bad); pruefe(false, 'pfad ' . $bad); } catch (WissenFehler $e) { pruefe($e->http === 400, 'medium_pfad lehnt ' . $bad . ' ab'); }
}
try { wissen_medium_pfad('erste_idee', 'nix.png'); pruefe(false, 'pfad 404'); } catch (WissenFehler $e) { pruefe($e->http === 404, 'medium_pfad fehlend 404'); }
// Papierkorb
try { wissen_papierkorb('lang', 'web'); pruefe(false, 'papierkorb 404'); } catch (WissenFehler $e) { pruefe($e->http === 404, 'papierkorb fehlender knoten 404'); }
wissen_papierkorb('erste_idee', 'web');
pruefe(!is_dir($ordner . '/knoten/erste_idee') && !file_exists($ordner . '/knoten/erste_idee.md') && count(glob($ordner . '/papierkorb/*erste_idee')) === 1, 'papierkorb nimmt ordner mit');
$korb = glob($ordner . '/papierkorb/*erste_idee')[0];
pruefe(!is_dir($ordner . '/medien/erste_idee') && is_file($korb . '/medien/mein_bild.png') && is_file($korb . '/medien/mein_bild_2.png'), 'papierkorb nimmt bilder mit (medien/<id>/)');
$r = wissen_knoten_anlegen(['titel' => 'Erste Idee'], 'web');
pruefe($r['id'] === 'erste_idee_3', 'id im papierkorb wird nicht neu vergeben (erste_idee, erste_idee_2 belegt)');
$r = wissen_knoten_anlegen(['titel' => 'Lang'], 'web');
pruefe($r['id'] === 'lang_2', 'papierkorb ohne ordner: id bleibt vergeben');
wissen_papierkorb('lang_2', 'web');
pruefe(wissen_slug('Lang', wissen_ids_vergeben()) === 'lang_3' && in_array('lang', wissen_ids_vergeben(), true), 'papierkorb-name mit _2: beide lesarten vergeben');

// ---- Von Hand geschriebene Kopfdaten (KONZEPT §6.1, wie in Obsidian oder im Editor) ----
$hand = "---\n"
    . "id: isovist_felder_entwurfssignal\n"
    . "titel: Isovist-Felder als Entwurfssignal\n"
    . "typ: idee            # idee | konzept | quelle | technik | algorithmus | arbeitspapier | antrag\n"
    . "status: keim         # keim | in_arbeit | umgesetzt | ruht\n"
    . "tags: [isovist, space-syntax]\n"
    . "erstellt: 2026-12-13T09:12\n"
    . "geaendert: 2026-12-13T09:12\n"
    . "herkunft: diktat     # diktat | web | claude\n"
    . "bearbeitet: true     # false = Schnellnotiz, die Claude noch zusammenfassen und verbinden soll\n"
    . "verweise:            # Bezüge zu vorhandener Arbeit: DOI, wp-ID, Repo-Pfad, URL\n"
    . "  - wp-graph-weimar\n"
    . "verbindungen:        # gesetzte Verbindungen mit Begründung\n"
    . "  - ziel: space_syntax_grundlagen\n"
    . "    von: claude      # claude | reinhard\n"
    . "    begruendung: Beide nutzen Sichtfelder als Maß für Raumwahrnehmung.\n"
    . "    datum: 2026-12-13\n"
    . "---\n"
    . "Text …  [[kremlas]] im Text ist ebenfalls eine Verbindung (von Reinhard).\n";
$handKopf = ['id' => 'isovist_felder_entwurfssignal', 'titel' => 'Isovist-Felder als Entwurfssignal', 'typ' => 'idee', 'status' => 'keim',
    'tags' => ['isovist', 'space-syntax'], 'erstellt' => '2026-12-13T09:12', 'geaendert' => '2026-12-13T09:12', 'herkunft' => 'diktat',
    'bearbeitet' => true, 'verweise' => ['wp-graph-weimar'],
    'verbindungen' => [['ziel' => 'space_syntax_grundlagen', 'von' => 'claude', 'begruendung' => 'Beide nutzen Sichtfelder als Maß für Raumwahrnehmung.', 'datum' => '2026-12-13']]];
$l = wissen_fm_lesen($hand);
pruefe($l['kopf'] === $handKopf && $l['unklar'] === [], 'hand §6.1: alle felder gelesen (kommentare, flussliste, blockliste, abbildungen)');
pruefe($l['rumpf'] === "Text …  [[kremlas]] im Text ist ebenfalls eine Verbindung (von Reinhard).\n", 'hand §6.1: rumpf');
$l2 = wissen_fm_lesen(wissen_fm_schreiben($l['kopf'], $l['rumpf']));
pruefe($l2['kopf'] === $handKopf && $l2['rumpf'] === $l['rumpf'] && $l2['unklar'] === [], 'hand §6.1: schreiben und wieder lesen');
// durch die Bibliothek speichern (nur Rumpf, dann nur Status) und wieder lesen
$hp = $ordner . '/knoten/isovist_felder_entwurfssignal.md';
file_put_contents($hp, $hand);
$hk = wissen_knoten_lesen('isovist_felder_entwurfssignal');
pruefe($hk['kopf'] === $handKopf && $hk['unklar'] === [], 'hand §6.1: knoten lesen');
$st = wissen_knoten_speichern('isovist_felder_entwurfssignal', [], null, $hk['stand'], 'web');
$st = wissen_knoten_speichern('isovist_felder_entwurfssignal', ['status' => 'in_arbeit'], $hk['rumpf'] . "Mehr.\n", $st, 'web');
$hk2 = wissen_knoten_lesen('isovist_felder_entwurfssignal');
$soll = $handKopf;
$soll['status'] = 'in_arbeit';
$soll['geaendert'] = $hk2['kopf']['geaendert'];
pruefe($hk2['kopf'] === $soll && $hk2['unklar'] === [], 'hand §6.1: nach dem speichern alles erhalten (tags, verweise, von, begruendung, datum)');
pruefe($hk2['rumpf'] === $hk['rumpf'] . "Mehr.\n", 'hand §6.1: rumpf nach dem speichern');
$ie = array_values(array_filter(wissen_index(), function ($e) { return $e['id'] === 'isovist_felder_entwurfssignal'; }))[0];
pruefe($ie['verbindungen'] === ['space_syntax_grundlagen'] && $ie['tags'] === ['isovist', 'space-syntax'], 'hand §6.1: index zählt die verbindung aus der abbildung (Wikilink auf nicht vorhandenen Knoten nicht)');
wissen_verbindung_setzen('isovist_felder_entwurfssignal', 'kremlas', 'reinhard', 'neu', 'web');
$v = wissen_knoten_lesen('isovist_felder_entwurfssignal')['kopf']['verbindungen'];
pruefe(count($v) === 2 && $v[0] === $handKopf['verbindungen'][0] && $v[1]['ziel'] === 'kremlas', 'hand §6.1: verbindung_setzen behält die handgeschriebene');
// Einzelfälle
$b = wissen_fm_lesen("\xEF\xBB\xBF---\ntitel: Mit BOM\ntags: [a]\n---\nRumpf");
pruefe($b['kopf'] === ['titel' => 'Mit BOM', 'tags' => ['a']] && $b['rumpf'] === 'Rumpf', 'BOM vor dem kopf');
$b = wissen_fm_lesen("--- \ntitel: Leer danach\n---  \t\r\nRumpf");
pruefe($b['kopf'] === ['titel' => 'Leer danach'] && $b['rumpf'] === 'Rumpf', 'leerzeichen nach --- (oben und unten)');
$b = wissen_fm_lesen("---\ntyp: konzept # Typ\nbearbeitet: false # noch offen\n# ganze Zeile\nnotiz: \"a # b\" # c\nwort: x#y\nleer: # nur Kommentar\n---\n");
pruefe($b['kopf'] === ['typ' => 'konzept', 'bearbeitet' => false, 'notiz' => 'a # b', 'wort' => 'x#y', 'leer' => ''] && $b['unklar'] === [], 'kommentare nach werten');
$b = wissen_fm_lesen("---\ntags: [a, b]\nverweise: [ \"x, y\", 'z''s' ]\nleer: []\nzahl: 3\nversion: 1.10\nja: True\nnichts: ~\n---\n");
pruefe($b['kopf'] === ['tags' => ['a', 'b'], 'verweise' => ['x, y', "z's"], 'leer' => [], 'zahl' => 3, 'version' => '1.10', 'ja' => true, 'nichts' => null], 'flussliste [a, b], quoting, zahlen, 1.10 bleibt text');
$b = wissen_fm_lesen("---\ntags:\n- ohne\n- einzug\nverweise:\n  - 'Siehe: Hillier'\n  - Hillier: 1984\n---\n");
pruefe($b['kopf'] === ['tags' => ['ohne', 'einzug'], 'verweise' => ['Siehe: Hillier', 'Hillier: 1984']] && $b['unklar'] === [], 'blocklisten ohne einzug; verweise bleiben text');
$roh = ['eigenes' => 'a #b', 'k' => 'a: b', 'n' => '1.10', 'w' => 'True', 'z' => '~', 'q' => "'x'", 'id' => '2026', 'd' => '2026-12-13T09:12'];
$b = wissen_fm_lesen(wissen_fm_schreiben($roh, ''));
pruefe($b['kopf'] === ['id' => '2026'] + $roh, 'schreiben: heikle texte kommen unverändert zurück');
pruefe(strpos(wissen_fm_schreiben(['typ' => 'idee', 'd' => '2026-12-13'], ''), "typ: idee\nd: 2026-12-13\n") !== false, 'schreiben: einfache texte ohne anführungszeichen');
// Unverstandene Zeilen: lesen geht, schreiben wird verweigert, datei bleibt unverändert
$b = wissen_fm_lesen("---\ntitel: T\nbeschreibung: |\n  mehrzeilig\nmeta:\n  tief: 1\n---\nR");
pruefe($b['kopf']['titel'] === 'T' && count($b['unklar']) === 3, 'unverstandene zeilen werden gemeldet');
pruefe(wissen_fm_lesen("---\ntitel: offen\nR")['unklar'] !== [], 'kopf ohne schließendes ---: gemeldet');
$up = $ordner . '/knoten/unklar.md';
$unklarText = "---\ntitel: Unklar\nbeschreibung: >\n  gefaltet\n---\nRumpf\n";
file_put_contents($up, $unklarText);
$uk = wissen_knoten_lesen('unklar');
pruefe($uk['unklar'] !== [], 'knoten lesen meldet unklare zeilen');
foreach ([
    'speichern' => function () use ($uk) { wissen_knoten_speichern('unklar', ['status' => 'ruht'], 'Neu', $uk['stand'], 'web'); },
    'verbindung_setzen' => function () { wissen_verbindung_setzen('unklar', 'x', 'claude', 'w', 'web'); },
    'verbindung_loesen' => function () use ($uk) { wissen_verbindung_loesen('unklar', 'x', $uk['stand'], 'web'); },
] as $was => $f) {
    try { $f(); pruefe(false, 'unklar: ' . $was); }
    catch (WissenFehler $e) { pruefe($e->http === 422 && strpos($e->getMessage(), 'von Hand bearbeitet') !== false && strpos($e->getMessage(), 'beschreibung: >') !== false && file_get_contents($up) === $unklarText, 'unklar: ' . $was . ' verweigert (422), datei unverändert'); }
}
// Index nach Änderungen außerhalb der App (Löschen, Umbenennen)
$n = count(wissen_index());
unlink($up);
pruefe(count(wissen_index()) === $n - 1, 'index: draußen gelöschte datei verschwindet (anzahl)');
$alt = $ordner . '/knoten/isovist_felder_entwurfssignal.md';
$t0 = filemtime($alt);
rename($alt, $ordner . '/knoten/isovist_umbenannt.md');
touch($ordner . '/knoten/isovist_umbenannt.md', $t0);
@touch($ordner . '/knoten', time() + 5); clearstatcache();
if (filemtime($ordner . '/knoten') <= filemtime($ordner . '/index.json')) { sleep(2); touch($ordner . '/knoten/x.tmp'); unlink($ordner . '/knoten/x.tmp'); clearstatcache(); }
$ids = array_column(wissen_index(), 'id');
pruefe(in_array('isovist_umbenannt', $ids, true) && !in_array('isovist_felder_entwurfssignal', $ids, true), 'index: draußen umbenannte datei (alter zeitstempel) über ordner-mtime erkannt');
$zeile = json_decode(file($ordner . '/protokoll.jsonl')[0], true);
pruefe(isset($zeile['zeit'], $zeile['quelle'], $zeile['aktion'], $zeile['id']), 'protokollzeile felder');
aufraeumen($ordner);
pruefe(!is_dir($ordner), 'testordner entfernt');
// ---- Stufe 2, Task 1: ergänzen, Eingang abschließen, Nachbarn, Doppelschutz ----
function neuer_ordner() {
    $o = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_test_' . bin2hex(random_bytes(4));
    putenv('WISSEN_ORDNER=' . $o);
    return $o;
}
function wirft($f, $code) {
    try { $f(); } catch (WissenFehler $e) { return $e->http === $code; }
    return false;
}
// ergaenzen_haengt_an
$o2 = neuer_ordner();
$a = wissen_knoten_anlegen(['titel' => 'Basis', 'rumpf' => 'Alt', 'tags' => ['x']], 'web');
$vor = wissen_knoten_lesen('basis');
$st = wissen_knoten_ergaenzen('basis', "  Neu \n", 'konnektor');
$nach = wissen_knoten_lesen('basis');
pruefe($nach['rumpf'] === "Alt\n\n## Ergänzung aus dem Chat (" . wissen_jetzt('Y-m-d') . ")\n\nNeu\n", 'ergaenzen_haengt_an: rumpf');
pruefe($st === $nach['stand'] && $st !== $vor['stand'], 'ergaenzen_haengt_an: stand neu');
$kn = $nach['kopf']; $kv = $vor['kopf'];
unset($kn['geaendert'], $kv['geaendert']);
pruefe($kn == $kv, 'ergaenzen_haengt_an: kopf sonst unverändert');
pruefe(strpos(file_get_contents($o2 . '/protokoll.jsonl'), '"ergaenzen"') !== false, 'ergaenzen_haengt_an: protokoll');
pruefe(strpos(wissen_index()[0]['kurz'], 'Neu') !== false, 'ergaenzen_haengt_an: index fortgeschrieben');
// ergaenzen_kopie_im_claude_tab: der angehängte Text liegt zusätzlich als Claude-Dokument vor
$tabs = wissen_tabs('basis', 'claude');
pruefe(count($tabs) === 1 && $tabs[0]['titel'] === 'Ergänzung aus dem Chat' && trim($tabs[0]['text']) === 'Neu', 'ergaenzen_kopie_im_claude_tab: Dokument „Ergänzung aus dem Chat“ mit dem Text');
// leerer Rumpf: ohne führende Leerzeilen
wissen_knoten_anlegen(['titel' => 'Leer', 'rumpf' => ''], 'web');
wissen_knoten_ergaenzen('leer', 'Erstes', 'konnektor');
pruefe(wissen_knoten_lesen('leer')['rumpf'] === "## Ergänzung aus dem Chat (" . wissen_jetzt('Y-m-d') . ")\n\nErstes\n", 'ergaenzen: leerer rumpf ohne leerzeilen');
// 400 / 422 / 413
pruefe(wirft(function () { wissen_knoten_ergaenzen('basis', "  \n ", 'konnektor'); }, 400), 'ergaenzen_leer_400');
file_put_contents($o2 . '/knoten/unk.md', "---\ntitel: U\nbeschreibung: >\n  x\n---\nR\n");
$unkText = file_get_contents($o2 . '/knoten/unk.md');
pruefe(wirft(function () { wissen_knoten_ergaenzen('unk', 'Neu', 'konnektor'); }, 422) && file_get_contents($o2 . '/knoten/unk.md') === $unkText && wissen_tabs('unk', 'claude') === [], 'ergaenzen_unklar_422 (auch kein Claude-Dokument)');
wissen_knoten_anlegen(['titel' => 'Gross', 'rumpf' => str_repeat('a', 199990)], 'web');
$grossText = file_get_contents($o2 . '/knoten/gross.md');
pruefe(wirft(function () { wissen_knoten_ergaenzen('gross', str_repeat('b', 20), 'konnektor'); }, 413) && file_get_contents($o2 . '/knoten/gross.md') === $grossText && wissen_tabs('gross', 'claude') === [], 'ergaenzen_zu_lang_413 (auch kein Claude-Dokument)');
// ergaenzen_aendert_stand
$alt = wissen_knoten_lesen('basis')['stand'];
wissen_knoten_ergaenzen('basis', 'Noch mehr', 'konnektor');
try { wissen_knoten_speichern('basis', [], 'x', $alt, 'web'); pruefe(false, 'ergaenzen_aendert_stand'); }
catch (WissenFehler $e) { pruefe($e->http === 409 && strpos($e->daten['rumpf'], 'Noch mehr') !== false, 'ergaenzen_aendert_stand: 409 mit aktueller fassung'); }
aufraeumen($o2);

// eingang_abschliessen
$o3 = neuer_ordner();
wissen_knoten_anlegen(['titel' => 'Roh', 'rumpf' => 'roh diktiert', 'bearbeitet' => false, 'tags' => ['a'], 'verweise' => ['v1'], 'herkunft' => 'diktat',
    'verbindungen' => [['ziel' => 'alt', 'von' => 'web', 'begruendung' => 'alt'], ['ziel' => 'bleibt', 'von' => 'web', 'begruendung' => 'b']]], 'web');
$vor = wissen_knoten_lesen('roh');
$st = wissen_eingang_abschliessen('roh', ['titel' => ' Sauber ', 'typ' => 'konzept', 'zusammenfassung' => " Kurzfassung \n", 'tags' => ['a', 'b'], 'verweise' => ['v1', 'v2'],
    'verbindungen' => [['ziel' => 'alt', 'begruendung' => 'neu', 'von' => 'web'], ['ziel' => 'frisch', 'begruendung' => 'neu']]], $vor['stand'], 'konnektor');
$k = wissen_knoten_lesen('roh');
pruefe($st === $k['stand'] && $k['kopf']['bearbeitet'] === true, 'eingang_abschliessen_ok: bearbeitet');
pruefe(strpos($k['rumpf'], "Kurzfassung\n\n") === 0 && substr($k['rumpf'], -strlen("## Ursprüngliche Notiz\n\nroh diktiert")) === "## Ursprüngliche Notiz\n\nroh diktiert", 'eingang_abschliessen_ok: rumpf');
pruefe($k['kopf']['titel'] === 'Sauber' && $k['kopf']['typ'] === 'konzept' && $k['kopf']['id'] === 'roh', 'eingang_abschliessen_ok: titel typ id');
pruefe($k['kopf']['tags'] === ['a', 'b'] && $k['kopf']['verweise'] === ['v1', 'v2'], 'eingang_abschliessen_ok: tags vereinigt');
pruefe($k['kopf']['erstellt'] === $vor['kopf']['erstellt'] && $k['kopf']['herkunft'] === 'diktat', 'eingang_abschliessen_ok: erstellt/herkunft');
$vb = $k['kopf']['verbindungen'];
pruefe(count($vb) === 3 && $vb[0]['ziel'] === 'alt' && $vb[0]['von'] === 'web' && $vb[0]['begruendung'] === 'alt' && $vb[1]['ziel'] === 'bleibt'
    && $vb[2]['ziel'] === 'frisch' && $vb[2]['von'] === 'claude' && $vb[2]['begruendung'] === 'neu', 'eingang_abschliessen_ok: fremde Verbindung bleibt, neue von claude');
pruefe(wirft(function () use ($st) { wissen_eingang_abschliessen('roh', ['titel' => 'x', 'typ' => 'idee', 'zusammenfassung' => 'z'], $st, 'konnektor'); }, 409), 'eingang_abschliessen: zweites mal 409');
// 409 byte-gleich bei bearbeitet:true
$bt = file_get_contents($o3 . '/knoten/roh.md');
pruefe(wirft(function () use ($st) { wissen_eingang_abschliessen('roh', ['titel' => 'x', 'typ' => 'idee', 'zusammenfassung' => 'z'], $st, 'konnektor'); }, 409) && file_get_contents($o3 . '/knoten/roh.md') === $bt, 'eingang_abschliessen_409: byte-gleich');
$r2 = wissen_knoten_anlegen(['titel' => 'Roh2', 'rumpf' => 'r', 'bearbeitet' => false], 'web');
foreach ([['typ' => 'idee', 'zusammenfassung' => 'z'], ['titel' => 'x', 'zusammenfassung' => 'z'], ['titel' => 'x', 'typ' => 'idee', 'zusammenfassung' => ' '], ['titel' => 'x', 'typ' => 'unsinn', 'zusammenfassung' => 'z']] as $i => $f) {
    pruefe(wirft(function () use ($f, $r2) { wissen_eingang_abschliessen('roh2', $f, $r2['stand'], 'konnektor'); }, 400), 'eingang_abschliessen: pflichtfeld ' . $i);
}
foreach (['', '  ', null, 5] as $i => $falsch) {
    pruefe(wirft(function () use ($falsch) { wissen_eingang_abschliessen('roh2', ['titel' => 'x', 'typ' => 'idee', 'zusammenfassung' => 'z'], $falsch, 'konnektor'); }, 400), 'eingang_abschliessen: stand fehlt ' . $i . ' -> 400');
}
// eingang_umgeschrieben_409: Reinhard ändert die Notiz in der Oberfläche (bearbeitet bleibt false), Claude hat den alten Stand
$gelesen = wissen_knoten_lesen('roh2');
$st2 = wissen_knoten_speichern('roh2', [], 'Reinhard schreibt alles neu', $gelesen['stand'], 'web');
pruefe(wissen_knoten_lesen('roh2')['kopf']['bearbeitet'] === false, 'eingang_umgeschrieben: bearbeitet bleibt false');
$bt2 = file_get_contents($o3 . '/knoten/roh2.md');
try {
    wissen_eingang_abschliessen('roh2', ['titel' => 'x', 'typ' => 'idee', 'zusammenfassung' => 'Zusammenfassung von alt'], $gelesen['stand'], 'konnektor');
    pruefe(false, 'eingang_umgeschrieben_409');
} catch (WissenFehler $e) {
    pruefe($e->http === 409 && strpos($e->getMessage(), 'knoten_lesen') !== false && file_get_contents($o3 . '/knoten/roh2.md') === $bt2, 'eingang_umgeschrieben_409: Meldung nennt knoten_lesen, Datei byte-gleich');
}
wissen_eingang_abschliessen('roh2', ['titel' => 'Roh2 neu', 'typ' => 'idee', 'zusammenfassung' => 'Neu gefasst'], $st2, 'konnektor');
pruefe(strpos(wissen_knoten_lesen('roh2')['rumpf'], "## Ursprüngliche Notiz\n\nReinhard schreibt alles neu") !== false, 'eingang_umgeschrieben: mit neuem stand abgeschlossen');
// eingang_behaelt_fremde_verbindung
$r3 = wissen_knoten_anlegen(['titel' => 'Roh3', 'rumpf' => 'r3', 'bearbeitet' => false, 'verbindungen' => [['ziel' => 'x', 'von' => 'reinhard', 'begruendung' => 'meine Meinung'], ['ziel' => 'y', 'von' => 'claude', 'begruendung' => 'alt']]], 'web');
wissen_eingang_abschliessen('roh3', ['titel' => 'Roh3', 'typ' => 'idee', 'zusammenfassung' => 'z', 'verbindungen' => [['ziel' => 'x', 'begruendung' => 'claude sagt'], ['ziel' => 'y', 'begruendung' => 'neu']]], $r3['stand'], 'konnektor');
$vb = wissen_knoten_lesen('roh3')['kopf']['verbindungen'];
$byz = []; foreach ($vb as $e) $byz[$e['ziel']] = $e;
pruefe(count($vb) === 2 && $byz['x']['von'] === 'reinhard' && $byz['x']['begruendung'] === 'meine Meinung' && $byz['y']['von'] === 'claude' && $byz['y']['begruendung'] === 'neu', 'eingang_behaelt_fremde_verbindung: Reinhards bleibt, claudes ersetzt');
aufraeumen($o3);

// nachbarn
$o4 = neuer_ordner();
wissen_knoten_anlegen(['titel' => 'A', 'rumpf' => 'siehe [[fehlt]]', 'verbindungen' => [['ziel' => 'b', 'von' => 'claude', 'begruendung' => 'x']]], 'web');
wissen_knoten_anlegen(['titel' => 'B', 'rumpf' => ''], 'web');
wissen_knoten_anlegen(['titel' => 'C', 'rumpf' => 'zu [[a]]'], 'web');
$n = wissen_nachbarn('a');
pruefe(count($n) === 2, 'nachbarn_beide_richtungen: anzahl (Wikilink auf fehlenden Knoten steht nicht mehr da)');
pruefe($n[0]['id'] === 'b' && $n[0]['richtung'] === 'aus' && $n[0]['von'] === 'claude' && $n[0]['begruendung'] === 'x' && $n[0]['titel'] === 'B' && $n[0]['fehlt'] === false, 'nachbarn: b aus claude');
pruefe($n[1]['id'] === 'c' && $n[1]['richtung'] === 'ein' && $n[1]['von'] === 'reinhard' && $n[1]['fehlt'] === false, 'nachbarn: c ein reinhard');
pruefe(!in_array('fehlt', array_column($n, 'id'), true) && !in_array('fehlt', wissen_index()[array_search('a', array_column(wissen_index(), 'id'))]['verbindungen'], true), 'nachbarn und index: fehlendes wikilink-ziel erscheint nicht');
$nb = wissen_nachbarn('b');
pruefe(count($nb) === 1 && $nb[0]['id'] === 'a' && $nb[0]['richtung'] === 'ein' && $nb[0]['von'] === 'claude' && $nb[0]['begruendung'] === 'x', 'nachbarn: eingehend liest von/begründung aus dem kopf des anderen');
// fehlende
pruefe(wissen_fehlende(['a', 'zz', 'a', 'yy', 'zz']) === ['zz', 'yy'], 'fehlende_ids');
// juengst_angelegt: gleicher Titel, diktiert, höchstens 10 Minuten alt; ganzer Rumpf entscheidet über gleich
$neu = wissen_knoten_anlegen(['titel' => 'Frisch Angelegt', 'rumpf' => 'Der Inhalt', 'herkunft' => 'diktat'], 'konnektor');
pruefe(wissen_juengst_angelegt('  frisch ANGELEGT ', " Der Inhalt\n") === ['id' => $neu['id'], 'gleich' => true], 'juengst_angelegt: gleiche idee -> gleich');
pruefe(wissen_juengst_angelegt('Frisch Angelegt', 'Anderer Inhalt') === ['id' => $neu['id'], 'gleich' => false], 'juengst_angelegt: anderer rumpf -> nicht gleich, mit id');
pruefe(wissen_juengst_angelegt('Anderer Titel', 'Der Inhalt') === null, 'juengst_angelegt: anderer titel null');
$lang = str_repeat('Satz mit Inhalt. ', 25);   // über 300 Zeichen: der Unterschied liegt hinter dem alten kurz-Vergleich
$neuL = wissen_knoten_anlegen(['titel' => 'Lange Idee', 'rumpf' => $lang . 'Ende A', 'herkunft' => 'diktat'], 'konnektor');
pruefe(wissen_juengst_angelegt('Lange Idee', $lang . 'Ende B') === ['id' => $neuL['id'], 'gleich' => false], 'juengst_angelegt: anderes ende hinter 300 zeichen -> nicht gleich');
pruefe(wissen_juengst_angelegt('Lange Idee', $lang . '*Ende A*') === ['id' => $neuL['id'], 'gleich' => false], 'juengst_angelegt: nur markdown-zeichen anders -> nicht gleich');
wissen_knoten_anlegen(['titel' => 'Schnell Notiert', 'rumpf' => 'Gleicher Text', 'herkunft' => 'web'], 'web');
pruefe(wissen_juengst_angelegt('Schnell Notiert', 'Gleicher Text') === null, 'juengst_angelegt: schnellnotiz (herkunft web) zählt nicht');
$p = $o4 . '/knoten/' . $neu['id'] . '.md';
$d = new DateTime('now', new DateTimeZone('Europe/Berlin'));
$d->modify('-11 minutes');
file_put_contents($p, preg_replace('/^erstellt: .*$/m', 'erstellt: ' . $d->format('Y-m-d\TH:i'), file_get_contents($p)));
touch($p, time() + 5); clearstatcache();
pruefe(wissen_juengst_angelegt('Frisch Angelegt', 'Der Inhalt') === null, 'juengst_angelegt: 11 minuten alt null');
pruefe(wissen_juengst_angelegt('Frisch Angelegt', 'Der Inhalt', 15) === ['id' => $neu['id'], 'gleich' => true], 'juengst_angelegt: minuten-parameter');
// index_von_claude
$ie = wissen_index_eintrag('x', ['verbindungen' => [['ziel' => 'p', 'von' => 'claude'], ['ziel' => 'q', 'von' => 'web'], ['ziel' => 'p', 'von' => 'claude'], ['ziel' => 'r', 'von' => 'claude']]], 'siehe [[s]]');
pruefe($ie['von_claude'] === ['p', 'r'], 'index_von_claude');
pruefe(wissen_index_eintrag('y', [], '')['von_claude'] === [], 'index_von_claude: leer');

// index_kanten: Verbindungen aus dem Kopf mit Herkunft und Grund (Text-Links nicht), je Ziel einmal
$ie = wissen_index_eintrag('x', ['verbindungen' => [['ziel' => 'p', 'von' => 'claude', 'begruendung' => 'gleiche Methode'], ['ziel' => 'q', 'von' => 'reinhard'], ['ziel' => 'p', 'von' => 'web'], 'kaputt']], 'siehe [[s]]');
pruefe($ie['kanten'] === [['ziel' => 'p', 'von' => 'claude', 'begruendung' => 'gleiche Methode'], ['ziel' => 'q', 'von' => 'reinhard', 'begruendung' => '']], 'index_kanten');
pruefe(wissen_index_eintrag('y', [], '')['kanten'] === [], 'index_kanten: leer');
// fm_flussliste_raute_unklar
$fr = wissen_fm_lesen("---\ntitel: T\ntags: [a #b]\n---\nR");
pruefe($fr['unklar'] === ['tags: [a #b]'], 'fm_flussliste_raute_unklar: gemeldet');
$fq = wissen_fm_lesen("---\ntitel: T\ntags: [a, \"b #c\"]  # Kommentar\n---\nR");
pruefe($fq['unklar'] === [] && $fq['kopf']['tags'] === ['a', 'b #c'], 'fluss: raute in anführungszeichen und kommentar nach ] bleiben erlaubt');
file_put_contents($o4 . '/knoten/fr.md', "---\ntitel: T\ntags: [a #b]\n---\nR\n");
pruefe(wirft(function () { wissen_knoten_speichern('fr', ['status' => 'ruht'], null, wissen_knoten_lesen('fr')['stand'], 'web'); }, 422), 'fm_flussliste_raute_unklar: speichern 422');
// ---- Stufe 3, Task 1: Vorschläge und Ansicht „thematisch“ (erfundene Daten) ----
function vs_sammlung() {
    $o = neuer_ordner();
    wissen_knoten_anlegen(['titel' => 'Alpha', 'rumpf' => 'Text von Alpha mit [[beta]] im Text'], 'web');
    wissen_knoten_anlegen(['titel' => 'Beta', 'rumpf' => 'Text von Beta'], 'web');
    wissen_knoten_anlegen(['titel' => 'Gamma', 'rumpf' => 'Text von Gamma'], 'web');
    wissen_knoten_anlegen(['titel' => 'Delta', 'rumpf' => 'Text von Delta', 'tags' => ['alt']], 'web');
    return $o;
}
function vs_v($art, $knoten, $wert = '', $b = 'weil es passt') {
    return ['art' => $art, 'knoten' => $knoten, 'wert' => $wert, 'begruendung' => $b, 'staerke' => 0.5];
}
$o5 = vs_sammlung();
pruefe(wissen_vorschlaege() === [], 'vorschlaege: ohne datei leer');
$r = wissen_vorschlaege_einreichen([vs_v('verbindung', ['alpha', 'gamma']), vs_v('tag', ['gamma'], 'Neu')], 'analyse');
$vs = wissen_vorschlaege();
pruefe($r['neu'] === 2 && $r['uebersprungen'] === [] && count($vs) === 2 && $vs[0]['status'] === 'offen' && $vs[1]['status'] === 'offen'
    && preg_match('/^v_[0-9a-f]{12}$/', $vs[0]['id']) === 1 && $vs[0]['quelle'] === 'analyse' && $vs[0]['entschieden'] === ''
    && preg_match('/^\d{4}-\d\d-\d\dT\d\d:\d\d$/', $vs[0]['erstellt']) === 1, 'vorschlaege: einreichen und lesen');
pruefe(substr(sprintf('%o', fileperms($o5 . '/vorschlaege.json')), -3) === '600' || DIRECTORY_SEPARATOR === '\\', 'vorschlaege: datei 0600');
// abgelehnt kommt nicht wieder (auch umgekehrte Richtung, andere Begründung)
$r = wissen_vorschlaege_einreichen([vs_v('verbindung', ['beta', 'delta'])], 'claude');
$bd = array_values(array_filter(wissen_vorschlaege(), function ($x) { return $x['art'] === 'verbindung' && $x['knoten'] === ['beta', 'delta']; }));
wissen_vorschlag_entscheiden($bd[0]['id'], 'ablehnen', 'web');
$r = wissen_vorschlaege_einreichen([vs_v('verbindung', ['delta', 'beta'], '', 'andere Begründung')], 'claude');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 1 && $r['uebersprungen'][0]['index'] === 0, 'vorschlaege: abgelehnt kommt nicht wieder');
// bestehende Verbindung (Kopf und Text)
wissen_verbindung_setzen('gamma', 'delta', 'reinhard', '', 'web');
$r = wissen_vorschlaege_einreichen([vs_v('verbindung', ['delta', 'gamma']), vs_v('verbindung', ['beta', 'alpha'])], 'analyse');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 2, 'vorschlaege: bestehende Verbindung übersprungen (Kopf und [[b]] im Text)');
// ungültig: nichts geschrieben
$vor = file_get_contents($o5 . '/vorschlaege.json');
$r = wissen_vorschlaege_einreichen([vs_v('verbindung', ['alpha', 'gibtesnicht']), vs_v('tag', ['alpha'], 'x', ''), vs_v('unsinn', ['alpha']),
    vs_v('typ', ['alpha'], 'quatsch'), vs_v('verbindung', ['alpha', 'alpha']), vs_v('tag', ['delta'], 'alt')], 'analyse');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 6 && $vor === file_get_contents($o5 . '/vorschlaege.json'), 'vorschlaege: unbekannter Knoten, leere Begründung, falsche art, ungültiger Typ: übersprungen, nichts geschrieben');
// Quelle je Eintrag
$r = wissen_vorschlaege_einreichen([['quelle' => 'claude'] + vs_v('tag', ['alpha'], 'quelle1'), ['quelle' => 'web'] + vs_v('tag', ['alpha'], 'quelle2')], 'analyse');
$al = wissen_vorschlaege();
pruefe($r['neu'] === 1 && count($r['uebersprungen']) === 1 && $al[count($al) - 1]['quelle'] === 'claude', 'vorschlaege: quelle je eintrag überschreibt, fremde quelle übersprungen');
pruefe(wirft(function () { wissen_vorschlaege_einreichen([], 'web'); }, 400), 'vorschlaege: ungültige standardquelle 400');
// grund ersetzt offenen grund desselben Paars
wissen_vorschlaege_einreichen([vs_v('grund', ['gamma', 'delta'], 'Erster Grund')], 'analyse');
$r = wissen_vorschlaege_einreichen([vs_v('grund', ['delta', 'gamma'], 'Zweiter Grund')], 'claude');
$gr = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'grund'; }));
pruefe($r['neu'] === 1 && count($gr) === 1 && $gr[0]['wert'] === 'Zweiter Grund' && $gr[0]['status'] === 'offen', 'vorschlaege: grund ersetzt offenen grund desselben Paars');
// annehmen verbindung
$vid = wissen_vorschlaege()[0]['id'];
$v = wissen_vorschlag_entscheiden($vid, 'annehmen', 'web');
$kv = wissen_knoten_lesen('alpha')['kopf']['verbindungen'];
pruefe($v['status'] === 'angenommen' && $v['entschieden'] !== '' && count($kv) === 1 && $kv[0]['ziel'] === 'gamma' && $kv[0]['von'] === 'claude' && $kv[0]['begruendung'] === 'weil es passt', 'annehmen verbindung');
pruefe(wirft(function () use ($vid) { wissen_vorschlag_entscheiden($vid, 'annehmen', 'web'); }, 409), 'annehmen verbindung: zweites Mal 409');
pruefe(wirft(function () { wissen_vorschlag_entscheiden('v_000000000000', 'annehmen', 'web'); }, 404), 'annehmen: unbekannt 404');
// annehmen verbindung, die inzwischen besteht: keine zweite
wissen_vorschlaege_einreichen([vs_v('verbindung', ['beta', 'gamma'])], 'analyse');
$bg = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'verbindung' && $v['status'] === 'offen'; }))[0];
wissen_verbindung_setzen('gamma', 'beta', 'reinhard', '', 'web');
$v = wissen_vorschlag_entscheiden($bg['id'], 'annehmen', 'web');
$kb = wissen_knoten_lesen('beta')['kopf']; $kg2 = array_filter(wissen_knoten_lesen('gamma')['kopf']['verbindungen'], function ($x) { return $x['ziel'] === 'beta'; });
pruefe($v['status'] === 'angenommen' && empty($kb['verbindungen']) && count($kg2) === 1, 'annehmen verbindung die inzwischen besteht: keine Doppelung');
// annehmen grund nur im Text
$rumpfVor = wissen_knoten_lesen('alpha')['rumpf'];
wissen_vorschlaege_einreichen([vs_v('grund', ['alpha', 'beta'], 'Gleiche Methode')], 'claude');
$gv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'grund' && $v['wert'] === 'Gleiche Methode'; }))[0];
wissen_vorschlag_entscheiden($gv['id'], 'annehmen', 'web');
$ka = wissen_knoten_lesen('alpha');
$e = null; foreach ($ka['kopf']['verbindungen'] as $x) if ($x['ziel'] === 'beta') $e = $x;
pruefe($ka['rumpf'] === $rumpfVor && $e !== null && $e['von'] === 'reinhard' && $e['begruendung'] === 'Gleiche Methode', 'annehmen grund nur im Text: rumpf gleich, kopf von reinhard');
pruefe(count(array_filter(wissen_index(), function ($x) { return $x['id'] === 'alpha'; })[0]['verbindungen']) === 2, 'annehmen grund nur im Text: weiter eine Verbindung je Ziel');
// annehmen grund bei gezeichneter Verbindung: von bleibt reinhard (Verbindung gamma-delta, im Kopf von gamma)
$gd = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'grund' && $v['wert'] === 'Zweiter Grund'; }))[0];
wissen_vorschlag_entscheiden($gd['id'], 'annehmen', 'web');
$e = wissen_knoten_lesen('gamma')['kopf']['verbindungen'];
$e = array_values(array_filter($e, function ($x) { return $x['ziel'] === 'delta'; }))[0];
pruefe($e['von'] === 'reinhard' && $e['begruendung'] === 'Zweiter Grund', 'annehmen grund bei gezeichneter Verbindung: von bleibt reinhard');
// Grund im Kopf des Gegenübers (b→a)
wissen_verbindung_setzen('delta', 'alpha', 'claude', '', 'web');
wissen_vorschlaege_einreichen([vs_v('grund', ['alpha', 'delta'], 'Rückrichtung')], 'claude');
$rv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['wert'] === 'Rückrichtung'; }))[0];
wissen_vorschlag_entscheiden($rv['id'], 'annehmen', 'web');
$e = wissen_knoten_lesen('delta')['kopf']['verbindungen'];
$e = array_values(array_filter($e, function ($x) { return $x['ziel'] === 'alpha'; }))[0];
pruefe($e['von'] === 'claude' && $e['begruendung'] === 'Rückrichtung', 'annehmen grund: Kopf b→a trägt den Grund, von bleibt');
// tag
wissen_vorschlaege_einreichen([vs_v('tag', ['beta'], 'Thema')], 'analyse');
$tv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'tag' && $v['wert'] === 'Thema'; }))[0];
wissen_vorschlag_entscheiden($tv['id'], 'annehmen', 'web');
pruefe(wissen_knoten_lesen('beta')['kopf']['tags'] === ['Thema'], 'annehmen tag');
pruefe(wissen_vorschlaege_einreichen([vs_v('tag', ['beta'], 'thema')], 'analyse')['neu'] === 0, 'annehmen tag: gesetzter Tag wird nicht erneut vorgeschlagen (auch klein geschrieben)');
// typ
wissen_vorschlaege_einreichen([vs_v('typ', ['beta'], 'konzept')], 'analyse');
$yv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['art'] === 'typ' && $v['wert'] === 'konzept'; }))[0];
wissen_vorschlag_entscheiden($yv['id'], 'annehmen', 'web');
pruefe(wissen_knoten_lesen('beta')['kopf']['typ'] === 'konzept', 'annehmen typ');
pruefe(wissen_vorschlaege_einreichen([vs_v('typ', ['beta'], 'konzept')], 'analyse')['neu'] === 0, 'annehmen typ: geltender Typ wird übersprungen');
// Papierkorb -> veraltet
wissen_vorschlaege_einreichen([vs_v('tag', ['delta'], 'weg')], 'analyse');
$pv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['wert'] === 'weg'; }))[0];
wissen_papierkorb('delta', 'web');
$v = array_values(array_filter(wissen_vorschlaege(), function ($x) use ($pv) { return $x['id'] === $pv['id']; }))[0];
pruefe($v['status'] === 'veraltet' && $v['entschieden'] !== '', 'Knoten im Papierkorb: offener Vorschlag wird veraltet');
pruefe(wirft(function () use ($pv) { wissen_vorschlag_entscheiden($pv['id'], 'annehmen', 'web'); }, 409), 'veralteter Vorschlag lässt sich nicht mehr annehmen');
// Tag schon gesetzt zwischen Einreichen und Annehmen: kein doppelter Tag
wissen_vorschlaege_einreichen([vs_v('tag', ['gamma'], 'doppelt')], 'analyse');
$dv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['wert'] === 'doppelt'; }))[0];
$kg = wissen_knoten_lesen('gamma');
wissen_knoten_speichern('gamma', ['tags' => ['doppelt']], null, $kg['stand'], 'web');
wissen_vorschlag_entscheiden($dv['id'], 'annehmen', 'web');
pruefe(wissen_knoten_lesen('gamma')['kopf']['tags'] === ['doppelt'], 'annehmen tag, der schon gesetzt ist: keine Doppelung');
// ablehnen
$lv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['status'] === 'offen'; }))[0];
$v = wissen_vorschlag_entscheiden($lv['id'], 'ablehnen', 'web');
pruefe($v['status'] === 'abgelehnt' && preg_match('/^\d{4}-\d\d-\d\dT\d\d:\d\d$/', $v['entschieden']) === 1, 'ablehnen setzt entschieden');
pruefe(wirft(function () use ($lv) { wissen_vorschlag_entscheiden($lv['id'], 'ablehnen', 'web'); }, 409), 'ablehnen: schon entschieden 409');
pruefe(wirft(function () use ($lv) { wissen_vorschlag_entscheiden($lv['id'], 'vielleicht', 'web'); }, 400), 'entscheiden: ungültige Entscheidung 400');
$pz = file_get_contents($o5 . '/protokoll.jsonl');
pruefe(strpos($pz, '"aktion":"vorschlag_annehmen"') !== false && strpos($pz, '"aktion":"vorschlag_ablehnen"') !== false, 'protokoll: vorschlag_annehmen/-ablehnen');
// grund_setzen direkt
wissen_knoten_anlegen(['titel' => 'Epsilon', 'rumpf' => 'x'], 'web');
$st = wissen_grund_setzen('epsilon', 'alpha', 'Direkt', 'web');
$ke = wissen_knoten_lesen('epsilon');
pruefe($st === $ke['stand'] && $ke['kopf']['verbindungen'][0]['von'] === 'reinhard' && $ke['kopf']['verbindungen'][0]['begruendung'] === 'Direkt' && $ke['rumpf'] === 'x', 'grund_setzen: legt Eintrag von reinhard an, gibt stand zurück');
// Entscheidungen zu Gründen: fremder Grund bleibt, gleicher Grund schreibt nichts, verschwundene Verbindung -> veraltet
foreach (['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n9', 'n10'] as $nid) wissen_knoten_anlegen(['titel' => $nid, 'rumpf' => 'Text ' . $nid], 'web');
function vs_finde($wert) { return array_values(array_filter(wissen_vorschlaege(), function ($x) use ($wert) { return $x['wert'] === $wert; }))[0]; }
wissen_verbindung_setzen('n1', 'n2', 'reinhard', '', 'web');
wissen_vorschlaege_einreichen([vs_v('grund', ['n1', 'n2'], 'Anderer Grund')], 'claude');
wissen_grund_setzen('n1', 'n2', 'Eigener Grund', 'web');   // Reinhard schreibt inzwischen selbst einen Grund
$vor = file_get_contents($o5 . '/knoten/n1.md');
$v = wissen_vorschlag_entscheiden(vs_finde('Anderer Grund')['id'], 'annehmen', 'web');
pruefe($v['status'] === 'veraltet' && $vor === file_get_contents($o5 . '/knoten/n1.md'), 'annehmen grund bei fremdem Grund: veraltet, Datei unverändert');
wissen_verbindung_setzen('n3', 'n4', 'reinhard', '', 'web');
wissen_vorschlaege_einreichen([vs_v('grund', ['n3', 'n4'], 'Gleich')], 'claude');
wissen_grund_setzen('n3', 'n4', 'Gleich', 'web');
$vor = file_get_contents($o5 . '/knoten/n3.md');
$v = wissen_vorschlag_entscheiden(vs_finde('Gleich')['id'], 'annehmen', 'web');
pruefe($v['status'] === 'angenommen' && $vor === file_get_contents($o5 . '/knoten/n3.md') && !file_exists($o5 . '/knoten/n4.md.tmp'), 'annehmen grund mit gleichem Grund: angenommen, Datei unverändert');
wissen_verbindung_setzen('n5', 'n6', 'reinhard', '', 'web');
wissen_vorschlaege_einreichen([vs_v('grund', ['n5', 'n6'], 'Verschwindet')], 'claude');
wissen_verbindung_loesen('n5', 'n6', wissen_knoten_lesen('n5')['stand'], 'web');
$v = wissen_vorschlag_entscheiden(vs_finde('Verschwindet')['id'], 'annehmen', 'web');
pruefe($v['status'] === 'veraltet' && empty(wissen_knoten_lesen('n5')['kopf']['verbindungen']) && empty(wissen_knoten_lesen('n6')['kopf']['verbindungen']), 'annehmen grund, Verbindung verschwunden: veraltet, nichts geschrieben');
$r = wissen_vorschlaege_einreichen([vs_v('grund', ['n9', 'n10'], 'Ohne Verbindung')], 'claude');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 1 && $r['uebersprungen'][0]['grund'] !== '', 'einreichen grund ohne Verbindung: übersprungen mit Grund');
// B3: grund für ein Paar, dessen Verbindung schon einen Grund hat (Kopf, beide Richtungen): beim Einreichen übersprungen
wissen_verbindung_setzen('n9', 'n10', 'reinhard', 'Schon begründet', 'web');
$r = wissen_vorschlaege_einreichen([vs_v('grund', ['n10', 'n9'], 'Neuer Wortlaut')], 'claude');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 1 && stripos($r['uebersprungen'][0]['grund'], 'schon einen Grund') !== false, 'B3: grund bei Verbindung mit Grund wird beim Einreichen übersprungen');
// A1: abgelehnter grund sperrt das Paar, auch umgekehrt und mit anderem Wortlaut; offener grund mit anderem Wert ersetzt weiter
wissen_knoten_anlegen(['titel' => 'Zeta', 'rumpf' => 'z [[eta]]'], 'web');
wissen_knoten_anlegen(['titel' => 'Eta', 'rumpf' => 'e'], 'web');
wissen_vorschlaege_einreichen([vs_v('grund', ['zeta', 'eta'], 'Erste Fassung')], 'claude');
wissen_vorschlag_entscheiden(vs_finde('Erste Fassung')['id'], 'ablehnen', 'web');
$r = wissen_vorschlaege_einreichen([vs_v('grund', ['eta', 'zeta'], 'Ganz anderer Wortlaut')], 'claude');
pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 1 && stripos($r['uebersprungen'][0]['grund'], 'abgelehnt') !== false, 'A1: abgelehnter grund kommt für das Paar nicht wieder (b–a, anderer Wortlaut)');
$r = wissen_vorschlaege_einreichen([vs_v('grund', ['zeta', 'eta'], 'Dritter Wortlaut')], 'analyse');
pruefe($r['neu'] === 0, 'A1: auch a–b mit neuem Wortlaut');
// A2: abgelehnter tag kommt in anderer Schreibweise nicht wieder; gespeichert wird die eigene Schreibweise
wissen_vorschlaege_einreichen([vs_v('tag', ['zeta'], 'Space-Syntax')], 'analyse');
$tv = vs_finde('Space-Syntax');
pruefe($tv['wert'] === 'Space-Syntax', 'A2: wert behält die eigene Schreibweise');
wissen_vorschlag_entscheiden($tv['id'], 'ablehnen', 'web');
foreach (['space syntax', 'Space  Syntax', 'space_syntax', ' SPACE-syntax '] as $schr) {
    $r = wissen_vorschlaege_einreichen([vs_v('tag', ['zeta'], $schr)], 'analyse');
    pruefe($r['neu'] === 0 && count($r['uebersprungen']) === 1, 'A2: abgelehnter tag kommt nicht wieder als „' . $schr . '“');
}
// B4: Komma im tag wird beim Einreichen übersprungen
$r = wissen_vorschlaege_einreichen([vs_v('tag', ['zeta'], 'a, b')], 'analyse');
pruefe($r['neu'] === 0 && stripos($r['uebersprungen'][0]['grund'], 'Komma') !== false, 'B4: tag mit Komma übersprungen');
// B1: beschädigte vorschlaege.json wird nicht überschrieben
$vpfad = $o5 . '/vorschlaege.json';
$gut = file_get_contents($vpfad);
file_put_contents($vpfad, '{kaputt');
pruefe(wirft(function () { wissen_vorschlaege_einreichen([vs_v('tag', ['zeta'], 'frisch')], 'analyse'); }, 500) && file_get_contents($vpfad) === '{kaputt', 'B1: beschädigte Datei: Einreichen verweigert, nichts geschrieben');
pruefe(wirft(function () { wissen_vorschlag_entscheiden('v_000000000000', 'ablehnen', 'web'); }, 500) && file_get_contents($vpfad) === '{kaputt', 'B1: beschädigte Datei: Entscheiden verweigert');
pruefe(wissen_vorschlaege() === [], 'B1: Lesen bleibt tolerant');
file_put_contents($vpfad, $gut);
// thematisch setzen
$frei = ['alpha' => [1, 2]];
wissen_ansicht_frei_mergen($frei);
$r = wissen_ansicht_thematisch_setzen(['alpha' => [0.5, -1], 'beta' => [3, 4], 'unbekannt' => [1, 1], 'delta' => [9, 9]],
    [['name' => 'Gruppe A', 'knoten' => ['alpha', 'beta', 'unbekannt']], ['name' => 'Leer', 'knoten' => ['unbekannt']], ['name' => 'Gruppe B', 'knoten' => ['gamma', 'gamma']]]);
$an = wissen_ansichten();
pruefe($r === ['knoten' => 2, 'gruppen' => 2] && array_keys($an['thematisch']['positionen']) === ['alpha', 'beta'] && !isset($an['thematisch']['positionen']['delta'])
    && $an['thematisch']['gruppen'] === [['name' => 'Gruppe A', 'knoten' => ['alpha', 'beta']], ['name' => 'Gruppe B', 'knoten' => ['gamma']]]
    && $an['frei']['positionen'] === ['alpha' => [1, 2]] && isset($an['thematisch']['erstellt']), 'thematisch setzen: frei unverändert, unbekannte IDs und leere Gruppen entfallen');
wissen_papierkorb('epsilon', 'web');
$r = wissen_ansicht_thematisch_setzen(['epsilon' => [1, 1], 'alpha' => [2, 2]], [['name' => 'G', 'knoten' => ['epsilon', 'alpha']]]);
$an = wissen_ansichten();
pruefe($r === ['knoten' => 1, 'gruppen' => 1] && array_keys($an['thematisch']['positionen']) === ['alpha'] && $an['thematisch']['gruppen'][0]['knoten'] === ['alpha'], 'thematisch setzen: Knoten im Papierkorb entfällt');
pruefe(wirft(function () { wissen_ansicht_thematisch_setzen(['alpha' => [1, 'x']], []); }, 400), 'thematisch setzen: ungültige Koordinate 400');
pruefe(wirft(function () { wissen_ansicht_thematisch_setzen(['alpha' => [1e9, 1]], []); }, 400), 'thematisch setzen: Koordinate außerhalb 400');
// B6: nur unbekannte IDs oder eine Liste: abgelehnt, alte Ansicht bleibt
$vorAn = file_get_contents($o5 . '/ansichten.json');
pruefe(wirft(function () { wissen_ansicht_thematisch_setzen(['unbekannt' => [1, 1]], [['name' => 'X', 'knoten' => ['alpha']]]); }, 400) && $vorAn === file_get_contents($o5 . '/ansichten.json'), 'B6: nur unbekannte IDs: 400, Ansicht unverändert');
pruefe(wirft(function () { wissen_ansicht_thematisch_setzen([[1, 2], [3, 4]], []); }, 400) && $vorAn === file_get_contents($o5 . '/ansichten.json'), 'B6: Liste als positionen: 400, Ansicht unverändert');
// B2: unbenannte Gruppe bleibt ohne Namen
wissen_ansicht_thematisch_setzen(['alpha' => [1, 1]], [['name' => '', 'knoten' => ['alpha']]]);
pruefe(wissen_ansichten()['thematisch']['gruppen'] === [['name' => '', 'knoten' => ['alpha']]], 'B2: unbenannte Gruppe wird ohne Namen gespeichert');
// Grenzen
$viele = []; for ($i = 0; $i < 201; $i++) $viele[] = vs_v('tag', ['alpha'], 't' . $i);
pruefe(wirft(function () use ($viele) { wissen_vorschlaege_einreichen($viele, 'analyse'); }, 400), 'grenzen: 201 auf einmal 400');
$offen0 = count(array_filter(wissen_vorschlaege(), function ($v) { return $v['status'] === 'offen'; }));
for ($blk = 0; $blk < 3; $blk++) {
    $l = []; for ($i = 0; $i < 200; $i++) $l[] = vs_v('tag', ['alpha'], 'b' . $blk . '_' . $i);
    if ($offen0 + ($blk + 1) * 200 > 500) break;
    wissen_vorschlaege_einreichen($l, 'analyse');
}
$offen1 = count(array_filter(wissen_vorschlaege(), function ($v) { return $v['status'] === 'offen'; }));
$l = []; for ($i = 0; $i < 200; $i++) $l[] = vs_v('tag', ['alpha'], 'c_' . $i);
$vorJson = file_get_contents($o5 . '/vorschlaege.json');
pruefe(wirft(function () use ($l) { wissen_vorschlaege_einreichen($l, 'analyse'); }, 400) && $vorJson === file_get_contents($o5 . '/vorschlaege.json'), 'grenzen: mehr als 500 offene 400');
aufraeumen($o5);
aufraeumen($o4);

// ---- Task 9: Papierkorb löst Verbindungen ----
function pk_kopf($id) { return wissen_knoten_lesen($id)['kopf']; }
function pk_ziele($id) { return array_column(isset(pk_kopf($id)['verbindungen']) ? pk_kopf($id)['verbindungen'] : [], 'ziel'); }
function pk_sicherung($id) {
    $g = glob(wissen_ordner() . '/papierkorb/*_' . $id . '/geloeste_verbindungen.json');
    return $g ? json_decode(file_get_contents($g[0]), true) : null;
}
function pk_index($id) { foreach (wissen_index() as $e) if ($e['id'] === $id) return $e; return null; }
$o9 = neuer_ordner();
$tA = "Reinhards Text A\n\nmit [[b]] im Text.\n";
wissen_knoten_anlegen(['titel' => 'A', 'rumpf' => $tA, 'verbindungen' => [['ziel' => 'b', 'von' => 'reinhard', 'begruendung' => 'Grund eins']]], 'web');
wissen_knoten_anlegen(['titel' => 'B', 'rumpf' => 'Text B', 'verbindungen' => [['ziel' => 'a', 'von' => 'claude', 'begruendung' => 'Gegenrichtung'], ['ziel' => 'c', 'von' => 'reinhard', 'begruendung' => '']]], 'web');
wissen_knoten_anlegen(['titel' => 'C', 'rumpf' => 'Text C'], 'web');
wissen_knoten_anlegen(['titel' => 'D', 'rumpf' => 'Text D', 'verbindungen' => [['ziel' => 'x_weg', 'von' => 'reinhard', 'begruendung' => 'Altlast']]], 'web');
wissen_knoten_anlegen(['titel' => 'E', 'rumpf' => 'Text E'], 'web');
$vor = wissen_knoten_lesen('a');
$vorschlag = function ($art, array $kn, $wert) { return ['art' => $art, 'knoten' => $kn, 'wert' => $wert, 'begruendung' => 'weil', 'quelle' => 'analyse', 'staerke' => 0.5]; };
wissen_vorschlaege_einreichen([$vorschlag('tag', ['b'], 'xyz'), $vorschlag('tag', ['c'], 'abc')], 'analyse');
// unklarer Kopf: E verweist auf b, Zeile unverständlich
$eRoh = "---\nid: e\ntitel: E\ntyp: idee\nstatus: keim\nverbindungen:\n  - ziel: b\n    von: reinhard\n  seltsam: [: )\n---\nText E\n";
file_put_contents($o9 . '/knoten/e.md', $eRoh);
wissen_papierkorb('b', 'web');
$ka = wissen_knoten_lesen('a');
pruefe(pk_ziele('a') === [] && $ka['rumpf'] === $vor['rumpf'] && $ka['rumpf'] === $tA, 'papierkorb löst: A hat keinen Eintrag zu B mehr, Rumpf von A ist ===');
pruefe(wissen_knoten_lesen('a')['stand'] !== $vor['stand'] && pk_kopf('a')['geaendert'] >= $vor['kopf']['geaendert'] && !isset(pk_kopf('a')['verbindungen'][0]), 'papierkorb löst: Kopf von A neu geschrieben (stand geändert, geaendert gesetzt)');
$si = pk_sicherung('b');
$sa = array_values(array_filter((array)$si, function ($x) { return $x['knoten'] === 'a'; }));
pruefe(count($sa) === 1 && $sa[0]['eintrag'] === ['ziel' => 'b', 'von' => 'reinhard', 'begruendung' => 'Grund eins', 'datum' => $vor['kopf']['verbindungen'][0]['datum']], 'papierkorb löst: Sicherung enthält den Eintrag von A');
pruefe(!in_array('b', pk_index('a')['verbindungen'], true) && !in_array('b', array_column(pk_index('a')['kanten'], 'ziel'), true), 'wikilink [[b]]: Index von A nennt B nicht mehr unter verbindungen, Text unverändert');
pruefe(!in_array('b', array_column(wissen_nachbarn('a'), 'id'), true), 'papierkorb: B nicht mehr in den Nachbarn von A');
pruefe(strpos(file_get_contents($o9 . '/protokoll.jsonl'), 'verbindung_geloest_papierkorb') !== false, 'papierkorb löst: Protokollzeile');
// beide Richtungen: B hatte a->b und b->a; B ist weg, aber auch die Kopfverbindung von B bleibt in seiner Datei im Papierkorb
$bd = glob($o9 . '/papierkorb/*_b.md')[0];
pruefe(strpos(file_get_contents($bd), 'Gegenrichtung') !== false, 'papierkorb: eigene Kopf-Verbindungen des gelöschten Knotens bleiben in seiner Datei');
// Altlast D -> x_weg: bei Papierkorb von C weg und gesichert
pruefe(count(array_filter((array)$si, function ($x) { return $x['knoten'] === 'd' && $x['eintrag']['ziel'] === 'x_weg'; })) === 1, 'altlast: schon beim Papierkorb von B aufgeräumt und dort gesichert');
wissen_verbindung_setzen('d', 'x_weg', 'reinhard', 'Altlast', 'web');
wissen_papierkorb('c', 'web');
$sc = pk_sicherung('c');
pruefe(pk_ziele('d') === [] && $sc !== null && count(array_filter($sc, function ($x) { return $x['knoten'] === 'd' && $x['eintrag']['ziel'] === 'x_weg'; })) === 1, 'altlast: D->x_weg beim nächsten Papierkorb entfernt und in der Sicherung von C');
// offene Vorschläge zu B und zu C sind veraltet
$vs = wissen_vorschlaege();
$st = []; foreach ($vs as $v) $st[$v['wert']] = $v;
pruefe($st['xyz']['status'] === 'veraltet' && $st['xyz']['entschieden'] !== '' && $st['abc']['status'] === 'veraltet', 'offene vorschläge zum gelöschten knoten: veraltet mit entschieden');
// unklarer Kopf blieb unberührt
pruefe(file_get_contents($o9 . '/knoten/e.md') === $eRoh, 'unklarer kopf: E Byte für Byte unberührt');
pruefe(strpos(file_get_contents($o9 . '/protokoll.jsonl'), 'verbindung_nicht_geloest_unklar') !== false, 'unklarer kopf: im Protokoll vermerkt');
// beschädigte vorschlaege.json: Papierkorb gelingt trotzdem
wissen_knoten_anlegen(['titel' => 'F', 'rumpf' => 'Text F'], 'web');
file_put_contents($o9 . '/vorschlaege.json', '{kaputt');
wissen_papierkorb('f', 'web');
pruefe(!is_file($o9 . '/knoten/f.md') && file_get_contents($o9 . '/vorschlaege.json') === '{kaputt' && strpos(file_get_contents($o9 . '/protokoll.jsonl'), 'vorschlaege_nicht_bereinigt') !== false, 'kaputte vorschlaege.json: Papierkorb gelingt, Datei unverändert, Protokoll');
// ohne gelöste Verbindungen keine Sicherungsdatei
pruefe(glob($o9 . '/papierkorb/*_f/geloeste_verbindungen.json') === [], 'ohne gelöste verbindungen keine Sicherungsdatei');
// Sicherung scheitert (an der Stelle der Datei steht ein Ordner): nichts wird gelöst, Papierkorb gelingt, Vorschläge werden trotzdem veraltet
wissen_knoten_anlegen(['titel' => 'G', 'rumpf' => 'Text G'], 'web');
wissen_knoten_anlegen(['titel' => 'H', 'rumpf' => 'Text H', 'verbindungen' => [['ziel' => 'g', 'von' => 'reinhard', 'begruendung' => 'x']]], 'web');
file_put_contents($o9 . '/vorschlaege.json', '[]');
wissen_vorschlaege_einreichen([$vorschlag('tag', ['g'], 'gtag')], 'analyse');
$hVor = file_get_contents($o9 . '/knoten/h.md');
for ($t = 0; $t < 4; $t++) @mkdir($o9 . '/papierkorb/' . (new DateTime('+' . $t . ' seconds', new DateTimeZone('Europe/Berlin')))->format('Ymd_His') . '_g/geloeste_verbindungen.json', 0700, true);
wissen_papierkorb('g', 'web');
pruefe(!is_file($o9 . '/knoten/g.md') && file_get_contents($o9 . '/knoten/h.md') === $hVor && strpos(file_get_contents($o9 . '/protokoll.jsonl'), 'verbindung_nicht_geloest_sicherung') !== false, 'sicherung scheitert: Papierkorb gelingt, H unverändert, Protokoll');
$gv = array_values(array_filter(wissen_vorschlaege(), function ($v) { return $v['wert'] === 'gtag'; }))[0];
pruefe($gv['status'] === 'veraltet', 'sicherung scheitert: Vorschläge werden trotzdem veraltet');
aufraeumen($o9);
ende();
