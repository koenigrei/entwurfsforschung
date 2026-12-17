<?php
// Test für web/api.php (Web-Schnittstelle): php wissen/tests/test_api.php
// Startet php -S mit Temp-Docroot intern/wissen/ und Temp-Datenordner (WISSEN_ORDNER); zweiter Server mit Nutzer "gast".
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
require __DIR__ . '/hilfe.php';

function tmp_ordner($name) {
    $d = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_api_' . $name . '_' . bin2hex(random_bytes(4));
    mkdir($d, 0700, true);
    return $d;
}
function loeschen($d) {
    if (!is_dir($d)) return;
    foreach (scandir($d) as $f) {
        if ($f === '.' || $f === '..') continue;
        $p = $d . DIRECTORY_SEPARATOR . $f;
        is_dir($p) ? loeschen($p) : @unlink($p);
    }
    @rmdir($d);
}
function kopfzeile($antwort, $name) {
    foreach ($antwort as $z) if (stripos($z, $name . ':') === 0) return trim(substr($z, strlen($name) + 1));
    return null;
}

$wurzel = tmp_ordner('doc');
$daten = tmp_ordner('daten');
$ziel = $wurzel . '/intern/wissen';
mkdir($ziel, 0700, true);
copy(__DIR__ . '/../web/api.php', $ziel . '/api.php');
copy(__DIR__ . '/../gemeinsam/wissen_lib.php', $ziel . '/wissen_lib.php');

$server = server_starten($wurzel, ['WISSEN_ORDNER' => $daten, 'WISSEN_TEST_NUTZER' => 'reinhard']);
$gast = server_starten($wurzel, ['WISSEN_ORDNER' => $daten, 'WISSEN_TEST_NUTZER' => 'gast']);
$basis = $server['url'] . '/intern/wissen/api.php';

function get($query, $url = null) {
    global $basis;
    return frage('GET', ($url === null ? $basis : $url) . '?' . $query);
}
function post($d, $kopf = ['X-Wissen: 1'], $url = null) {
    global $basis;
    return frage('POST', $url === null ? $basis : $url, array_merge(['Content-Type: application/json'], $kopf), is_string($d) ? $d : json_encode($d));
}
function hochladen($id, $name, $inhalt, $kopf = ['X-Wissen: 1']) {
    global $basis;
    $g = 'grenze' . bin2hex(random_bytes(6));
    $k = "--$g\r\nContent-Disposition: form-data; name=\"id\"\r\n\r\n$id\r\n"
        . "--$g\r\nContent-Disposition: form-data; name=\"datei\"; filename=\"$name\"\r\nContent-Type: application/octet-stream\r\n\r\n$inhalt\r\n--$g--\r\n";
    return frage('POST', $basis . '?aktion=medium', array_merge(["Content-Type: multipart/form-data; boundary=$g"], $kopf), $k);
}

try {
    // (a) leere Sammlung
    $r = get('aktion=uebersicht');
    pruefe($r[0] === 200 && $r[1]['knoten'] === [] && $r[2] !== '' && strpos($r[2], '"ansichten":{}') !== false, 'a: uebersicht leer, ansichten {}');

    // (b) gast
    $r = get('aktion=uebersicht', $gast['url'] . '/intern/wissen/api.php');
    pruefe($r[0] === 403, 'b: gast lesen 403');
    $r = post(['aktion' => 'anlegen', 'titel' => 'X'], ['X-Wissen: 1'], $gast['url'] . '/intern/wissen/api.php');
    pruefe($r[0] === 403 && !glob($daten . '/knoten/*.md'), 'b: gast schreiben 403, nichts angelegt');

    // (c) ohne X-Wissen
    $r = post(['aktion' => 'anlegen', 'titel' => 'X'], []);
    pruefe($r[0] === 403 && !glob($daten . '/knoten/*.md'), 'c: POST ohne X-Wissen 403');
    $r = hochladen('x', 'a.png', 'abc', []);
    pruefe($r[0] === 403, 'c: Upload ohne X-Wissen 403');
    $r = frage('PUT', $basis, ['X-Wissen: 1'], '{}');
    pruefe($r[0] === 405, 'c: PUT 405');
    $r = post('{kaputt');
    pruefe($r[0] === 400 && isset($r[1]['fehler']), 'c: kaputtes JSON 400');
    $r = post(['aktion' => 'gibtsnicht']);
    pruefe($r[0] === 400, 'c: unbekannte Aktion 400');
    $r = get('aktion=gibtsnicht');
    pruefe($r[0] === 400, 'c: unbekannte GET-Aktion 400');
    $r = post(str_repeat('a', 1048577));
    pruefe($r[0] === 413, 'c: Körper über 1 MB 413');

    // (d) anlegen mit Gespräch
    $r = post(['aktion' => 'anlegen', 'titel' => 'Ökologie & Stadt', 'typ' => 'konzept', 'tags' => ['a'], 'rumpf' => "Erste Zeile\n", 'herkunft' => 'diktat', 'gespraech' => 'Mitschrift des Diktats']);
    $id = isset($r[1]['id']) ? $r[1]['id'] : '';
    pruefe($r[0] === 200 && $id === 'oekologie_stadt' && strlen($r[1]['stand']) === 16, 'd: anlegen liefert id und stand');
    $r = get('aktion=knoten&id=' . $id);
    pruefe($r[0] === 200 && count($r[1]['gespraech']) === 1 && $r[1]['gespraech'][0]['text'] === 'Mitschrift des Diktats'
        && $r[1]['kopf']['herkunft'] === 'diktat' && $r[1]['claude'] === [] && $r[1]['eingehend'] === [], 'd: knoten mit gespraech, herkunft diktat');
    $r = post(['aktion' => 'anlegen', 'titel' => 'Y', 'herkunft' => 'claude']);
    pruefe($r[0] === 400, 'd: herkunft claude abgelehnt');
    $r = post(['aktion' => 'anlegen', 'titel' => 'Y', 'typ' => 'unsinn']);
    pruefe($r[0] === 400, 'd: ungültiger Typ 400');
    $r = get('aktion=knoten&id=gibtsnicht');
    pruefe($r[0] === 404, 'd: fehlender Knoten 404');
    $r = get('aktion=knoten&id=..%2Fx');
    pruefe($r[0] === 400, 'd: ungültige ID 400');

    // (e) Konflikt
    $k = get('aktion=knoten&id=' . $id)[1];
    $r1 = post(['aktion' => 'speichern', 'id' => $id, 'kopf' => ['titel' => 'Ökologie und Stadt', 'status' => 'in_arbeit', 'unbekannt' => 'x'], 'rumpf' => 'Neu', 'stand' => $k['stand']]);
    pruefe($r1[0] === 200 && $r1[1]['stand'] !== $k['stand'], 'e: speichern liefert neuen stand');
    $r = post(['aktion' => 'speichern', 'id' => $id, 'kopf' => [], 'rumpf' => 'Alt', 'stand' => $k['stand']]);
    pruefe($r[0] === 409 && $r[1]['aktuell']['stand'] === $r1[1]['stand'] && $r[1]['aktuell']['rumpf'] === 'Neu' && isset($r[1]['aktuell']['kopf']['titel']), 'e: alter stand 409 mit aktuell');
    $n = get('aktion=knoten&id=' . $id)[1];
    pruefe($n['kopf']['titel'] === 'Ökologie und Stadt' && $n['kopf']['status'] === 'in_arbeit' && !isset($n['kopf']['unbekannt']), 'e: Kopf übernommen, Unbekanntes ignoriert');

    // (f) 150.000 Zeichen
    $lang = str_repeat("Zeile mit Ümläut und --- \n", 6000);
    $lang = mb_substr($lang, 0, 150000);
    $r = post(['aktion' => 'speichern', 'id' => $id, 'kopf' => [], 'rumpf' => $lang, 'stand' => $n['stand']]);
    $l = get('aktion=knoten&id=' . $id);
    pruefe($r[0] === 200 && $l[1]['rumpf'] === $lang, 'f: Notiz mit 150000 Zeichen gespeichert und gelesen');

    // (g) eingehend, Verbindung lösen
    $r = post(['aktion' => 'anlegen', 'titel' => 'Zweiter', 'rumpf' => 'Siehe [[' . $id . ']] und [[fehlt_noch]]']);
    $zweiter = $r[1]['id'];
    $e = get('aktion=knoten&id=' . $id)[1];
    pruefe($e['eingehend'] === [$zweiter], 'g: eingehend enthält verweisenden Knoten');
    $u = get('aktion=uebersicht')[1];
    pruefe(count($u['knoten']) === 2 && isset($u['knoten'][0]['kurz']), 'g: uebersicht mit kurz');
    $sz = get('aktion=knoten&id=' . $zweiter)[1];
    $r = post(['aktion' => 'verbindung_loesen', 'id' => $zweiter, 'ziel' => $id, 'stand' => $sz['stand']]);
    pruefe($r[0] === 200 && isset($r[1]['stand']), 'g: verbindung_loesen liefert stand');
    $s = get('aktion=suche&q=' . rawurlencode('zweiter') . '&typ=idee');
    pruefe($s[0] === 200 && count($s[1]['treffer']) === 1 && $s[1]['treffer'][0]['id'] === $zweiter, 'g: suche mit q und typ');
    $s = get('aktion=suche&typ=unsinn');
    pruefe($s[0] === 400, 'g: suche ungültiger Typ 400');

    // (h) Bild
    $png = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==');
    $r = hochladen($id, 'Mein Foto.JPG', $png);
    pruefe($r[0] === 200 && $r[1]['pfad'] === 'medien/' . $id . '/mein_foto.png', 'h: PNG hochgeladen, Endung nach Inhalt');
    $r2 = hochladen($id, 'Mein Foto.png', $png);
    pruefe($r2[1]['pfad'] === 'medien/' . $id . '/mein_foto_2.png', 'h: gleicher Name bekommt _2');
    $m = get('aktion=medium&id=' . $id . '&datei=mein_foto.png');
    pruefe($m[0] === 200 && $m[2] === $png && kopfzeile($m[3], 'Content-Type') === 'image/png', 'h: medium liefert image/png');
    pruefe(kopfzeile($m[3], 'Cache-Control') === 'private, max-age=86400' && kopfzeile($m[3], 'X-Content-Type-Options') === 'nosniff'
        && stripos((string)kopfzeile($m[3], 'Content-Disposition'), 'inline') === 0, 'h: medium Kopfzeilen');
    $r = hochladen($id, 'shell.php', '<?php echo "x"; ?>');
    pruefe($r[0] === 400 && !glob($daten . '/medien/' . $id . '/*.php'), 'h: .php-Datei als datei 400');
    $r = hochladen($id, 'tarnung.png', '<?php echo "x"; ?>');
    pruefe($r[0] === 400, 'h: PHP mit Bild-Endung 400 (Inhalt zählt)');
    $r = hochladen('gibtsnicht', 'a.png', $png);
    pruefe($r[0] === 404, 'h: Upload zu fehlendem Knoten 404');
    $r = hochladen('../x', 'a.png', $png);
    pruefe($r[0] === 400, 'h: Upload mit ungültiger ID 400');
    foreach (['..%2F..%2Fknoten%2F' . $id . '.md', 'mein_foto.php', 'nix.png'] as $bad) {
        $m = get('aktion=medium&id=' . $id . '&datei=' . $bad);
        pruefe($m[0] === 400 || $m[0] === 404, 'h: medium lehnt ' . $bad . ' ab');
    }

    // (i) Ansicht
    $r = post(['aktion' => 'ansicht', 'name' => 'frei', 'positionen' => [$id => [1, 2]]]);
    pruefe($r[0] === 200 && $r[1]['ok'] === true, 'i: ansicht frei 1');
    $r = post(['aktion' => 'ansicht', 'name' => 'frei', 'positionen' => [$zweiter => [3.5, 4]]]);
    $u = get('aktion=uebersicht')[1];
    pruefe(isset($u['ansichten']['frei']['positionen'][$id], $u['ansichten']['frei']['positionen'][$zweiter]), 'i: beide Positionen erhalten');
    $r = post(['aktion' => 'ansicht', 'name' => 'thematisch', 'positionen' => [$id => [1, 2]]]);
    pruefe($r[0] === 400, 'i: thematisch 400');
    $r = post(['aktion' => 'ansicht', 'name' => 'frei', 'positionen' => ['A!' => [1, 2]]]);
    pruefe($r[0] === 400, 'i: ungültige ID in positionen 400');

    // Ziffern-ID: Knoten "2026", Verweis, Position als Objekt
    $z = post(['aktion' => 'anlegen', 'titel' => '2026', 'rumpf' => 'Bezug [[' . $id . ']]']);
    pruefe($z[0] === 200 && $z[1]['id'] === '2026', 'z: Knoten 2026 angelegt');
    $r = post('{"aktion":"ansicht","name":"frei","positionen":{"0":[1,1],"1":[2,2]}}');
    $r = post('{"aktion":"ansicht","name":"frei","positionen":{"2026":[4,5]}}');
    $u = get('aktion=uebersicht');
    pruefe(strpos($u[2], '"2026":[4,5]') !== false && strpos($u[2], '"0":[1,1]') !== false && strpos($u[2], '"positionen":{') !== false, 'z: positionen als Objekt in uebersicht');
    pruefe(in_array('2026', array_column($u[1]['knoten'], 'id'), true), 'z: Knoten 2026 in uebersicht');
    $e = get('aktion=knoten&id=' . $id)[1];
    pruefe(in_array('2026', $e['eingehend'], true), 'z: 2026 in eingehend');
    post(['aktion' => 'papierkorb', 'id' => '2026']);

    // (j) Papierkorb
    $r = post(['aktion' => 'papierkorb', 'id' => $zweiter]);
    $u = get('aktion=uebersicht')[1];
    pruefe($r[0] === 200 && count($u['knoten']) === 1 && $u['knoten'][0]['id'] === $id, 'j: papierkorb entfernt aus uebersicht');
    $r = post(['aktion' => 'papierkorb', 'id' => $zweiter]);
    pruefe($r[0] === 404, 'j: zweimal 404');

    // (l) Von Hand bearbeiteter Kopf mit unverstandener Zeile: lesen geht (unklar), speichern 422 mit Meldung, Datei bleibt
    $hand = "---\ntitel: Von Hand\nnotiz: |\n  Blocktext\n---\nRumpf\n";
    file_put_contents($daten . '/knoten/von_hand.md', $hand);
    $r = get('aktion=knoten&id=von_hand');
    pruefe($r[0] === 200 && $r[1]['kopf']['titel'] === 'Von Hand' && count($r[1]['unklar']) === 2, 'l: knoten mit unklaren zeilen lesbar, unklar gemeldet');
    $s = post(['aktion' => 'speichern', 'id' => 'von_hand', 'stand' => $r[1]['stand'], 'kopf' => ['status' => 'ruht'], 'rumpf' => 'Neu']);
    pruefe($s[0] === 422 && strpos($s[1]['fehler'], 'von Hand bearbeitet') !== false && file_get_contents($daten . '/knoten/von_hand.md') === $hand, 'l: speichern 422 mit deutscher meldung, datei unverändert');
    $r = get('aktion=knoten&id=' . $id);
    pruefe($r[1]['unklar'] === [], 'l: app-eigener knoten ohne unklare zeilen');
    unlink($daten . '/knoten/von_hand.md');

    // (k) Kopfzeilen, keine Lecks
    foreach ([get('aktion=uebersicht'), get('aktion=gibtsnicht'), post(['aktion' => 'papierkorb', 'id' => 'nix']), post(['aktion' => 'anlegen', 'titel' => 'Z']), post(['aktion' => 'anlegen'], []),
        get('aktion=uebersicht', $gast['url'] . '/intern/wissen/api.php')] as $i => $r) {
        pruefe(kopfzeile($r[3], 'Cache-Control') === 'no-store' && kopfzeile($r[3], 'X-Content-Type-Options') === 'nosniff'
            && stripos((string)kopfzeile($r[3], 'X-Robots-Tag'), 'noindex') === 0, 'k: Schutzkopfzeilen Antwort ' . $i);
    }

    // (v) Verbindung zeichnen: von reinhard, Grund optional, erneut mit Grund ersetzt sie; Ziel muss existieren
    $va = post(['aktion' => 'anlegen', 'titel' => 'Verbinden A'])[1]['id'];
    $vb = post(['aktion' => 'anlegen', 'titel' => 'Verbinden B'])[1]['id'];
    $r = post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $vb]);
    pruefe($r[0] === 200 && isset($r[1]['stand']), 'v: verbinden liefert stand ' . $r[0] . ' ' . $r[2]);
    $u = get('aktion=uebersicht');
    $e = array_values(array_filter($u[1]['knoten'], function ($k) use ($va) { return $k['id'] === $va; }))[0];
    pruefe(in_array($vb, $e['verbindungen'], true) && $e['kanten'] === [['ziel' => $vb, 'von' => 'reinhard', 'begruendung' => '']], 'v: Kante im Index, von reinhard');
    $r = post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $vb, 'begruendung' => 'gleiche Frage']);
    $u = get('aktion=uebersicht');
    $e = array_values(array_filter($u[1]['knoten'], function ($k) use ($va) { return $k['id'] === $va; }))[0];
    pruefe($r[0] === 200 && $e['kanten'] === [['ziel' => $vb, 'von' => 'reinhard', 'begruendung' => 'gleiche Frage']], 'v: Grund nachgetragen, keine zweite Kante');
    pruefe(strpos(file_get_contents($daten . '/knoten/' . $va . '.md'), 'gleiche Frage') !== false, 'v: Grund im Kopf der Datei');
    pruefe(post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => 'gibt_es_nicht'])[0] === 404, 'v: fehlendes Ziel 404');
    pruefe(post(['aktion' => 'verbinden', 'id' => 'gibt_es_nicht', 'ziel' => $va])[0] === 404, 'v: fehlende Quelle 404');
    pruefe(post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $va])[0] === 400, 'v: mit sich selbst 400');
    pruefe(post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $vb, 'begruendung' => ['x']])[0] === 400, 'v: Grund kein Text 400');
    pruefe(post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $vb], [])[0] === 403, 'v: ohne X-Wissen 403');
    pruefe(post(['aktion' => 'verbinden', 'id' => $va, 'ziel' => $vb], ['X-Wissen: 1'], $gast['url'] . '/intern/wissen/api.php')[0] === 403, 'v: gast 403');

    // (w) alter Index ohne „kanten“ wird neu aufgebaut
    $alt = json_decode(file_get_contents($daten . '/index.json'), true);
    foreach ($alt as &$x) unset($x['kanten']);
    unset($x);
    file_put_contents($daten . '/index.json', json_encode($alt));
    touch($daten . '/index.json', time() + 5);
    $u = get('aktion=uebersicht');
    pruefe($u[0] === 200 && isset($u[1]['knoten'][0]['kanten']), 'w: alter Index ohne kanten neu aufgebaut');

    // (x) Vorschläge: Liste nur offen (staerke absteigend, null zuletzt), Entscheiden, 409/404/403, Übersicht zählt
    putenv('WISSEN_ORDNER=' . $daten);
    require_once __DIR__ . '/../gemeinsam/wissen_lib.php';
    $xa = post(['aktion' => 'anlegen', 'titel' => 'Vorschlag A'])[1]['id'];
    $xb = post(['aktion' => 'anlegen', 'titel' => 'Vorschlag B'])[1]['id'];
    $xc = post(['aktion' => 'anlegen', 'titel' => 'Vorschlag C'])[1]['id'];
    $vor0 = get('aktion=vorschlaege');
    pruefe($vor0[0] === 200 && $vor0[1] === ['vorschlaege' => []], 'x: ohne Vorschläge leere Liste');
    $ein = wissen_vorschlaege_einreichen([
        ['art' => 'verbindung', 'knoten' => [$xa, $xb], 'begruendung' => 'mittel', 'staerke' => 0.5],
        ['art' => 'tag', 'knoten' => [$xa], 'wert' => 'Stadt', 'begruendung' => 'ohne Stärke'],
        ['art' => 'verbindung', 'knoten' => [$xb, $xc], 'begruendung' => 'stark', 'staerke' => 0.9],
        ['art' => 'typ', 'knoten' => [$xc], 'wert' => 'konzept', 'begruendung' => 'wird abgelehnt', 'staerke' => 0.2],
    ], 'claude');
    pruefe($ein['neu'] === 4, 'x: vier Vorschläge eingereicht');
    $alle = array_column(wissen_vorschlaege(), null, 'begruendung');
    wissen_vorschlag_entscheiden($alle['wird abgelehnt']['id'], 'ablehnen', 'test');
    $l = get('aktion=vorschlaege');
    pruefe($l[0] === 200 && array_column($l[1]['vorschlaege'], 'begruendung') === ['stark', 'mittel', 'ohne Stärke'], 'x: nur offen, staerke absteigend, null zuletzt');
    $u = get('aktion=uebersicht');
    pruefe($u[1]['vorschlaege_offen'] === 3, 'x: uebersicht.vorschlaege_offen = 3');
    $vs = $alle['stark']['id'];
    $vm = $alle['mittel']['id'];
    $r = post(['aktion' => 'vorschlag_entscheiden', 'id' => $vs, 'entscheidung' => 'annehmen']);
    pruefe($r[0] === 200 && $r[1]['vorschlag']['status'] === 'angenommen' && $r[1]['vorschlag']['id'] === $vs, 'x: annehmen -> angenommen');
    $kantenXb = array_values(array_filter(get('aktion=uebersicht')[1]['knoten'], function ($k) use ($xb) { return $k['id'] === $xb; }))[0]['verbindungen'];
    pruefe(in_array($xc, $kantenXb, true), 'x: angenommene Verbindung steht im Index');
    $r = post(['aktion' => 'vorschlag_entscheiden', 'id' => $vm, 'entscheidung' => 'ablehnen']);
    pruefe($r[0] === 200 && $r[1]['vorschlag']['status'] === 'abgelehnt', 'x: ablehnen -> abgelehnt');
    $r409 = post(['aktion' => 'vorschlag_entscheiden', 'id' => $vs, 'entscheidung' => 'ablehnen']);
    pruefe($r409[0] === 409 && !isset($r409[1]['aktuell']), 'x: zweimal entscheiden 409 ohne erfundenes aktuell');
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => 'v_000000000000', 'entscheidung' => 'annehmen'])[0] === 404, 'x: unbekannte ID 404');
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => 'quatsch', 'entscheidung' => 'annehmen'])[0] === 404, 'x: ungültige ID 404');
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => 'v_000000000000'])[0] === 400, 'x: ohne entscheidung 400');
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => 'v_000000000000', 'entscheidung' => 'vielleicht'])[0] === 400, 'x: ungültige entscheidung 400');
    $vt = $alle['ohne Stärke']['id'];
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => $vt, 'entscheidung' => 'annehmen'], [])[0] === 403, 'x: ohne X-Wissen 403');
    pruefe(post(['aktion' => 'vorschlag_entscheiden', 'id' => $vt, 'entscheidung' => 'annehmen'], ['X-Wissen: 1'], $gast['url'] . '/intern/wissen/api.php')[0] === 403, 'x: gast schreiben 403');
    pruefe(get('aktion=vorschlaege', $gast['url'] . '/intern/wissen/api.php')[0] === 403, 'x: gast lesen 403');
    $still = array_column(wissen_vorschlaege(), null, 'id');
    pruefe($still[$vt]['status'] === 'offen', 'x: abgewiesene Aufrufe ändern nichts');
    pruefe(get('aktion=uebersicht')[1]['vorschlaege_offen'] === 1, 'x: uebersicht.vorschlaege_offen = 1 nach Entscheiden');

    // Robustheit: Ausnahme der Bibliothek leakt keinen Pfad
    rename($daten . '/index.json', $daten . '/index.json.weg');
    mkdir($daten . '/index.json');   // Verzeichnis statt Datei: Schreiben scheitert mit RuntimeException
    touch($daten . '/knoten/' . $id . '.md');   // macht den Index veraltet
    $r = get('aktion=uebersicht');
    pruefe($r[0] === 500 && $r[1] === ['fehler' => 'Interner Fehler'] && strpos($r[2], $daten) === false && strpos($r[2], 'wissen_lib') === false, 'RuntimeException: 500 ohne Pfad');
    rmdir($daten . '/index.json');
} catch (Throwable $e) {
    pruefe(false, 'Testlauf abgebrochen: ' . get_class($e) . ' ' . $e->getMessage() . ' Zeile ' . $e->getLine());
}

foreach ([$server, $gast] as $s) { proc_terminate($s['proc']); proc_close($s['proc']); @unlink($s['log']); }
loeschen($wurzel);
loeschen($daten);
ende();
