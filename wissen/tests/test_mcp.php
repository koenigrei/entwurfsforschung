<?php
// Test für konnektor/mcp.php (MCP-Endpunkt, Stufe 0): php wissen/tests/test_mcp.php
// Startet php -S mit einem Temp-Docroot dienst/wissen/ und einem Temp-Datenordner (WISSEN_ORDNER).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
require __DIR__ . '/hilfe.php';

function tmp_ordner($name) {
    $d = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_mcp_' . $name . '_' . bin2hex(random_bytes(4));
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
function docroot_bauen($wurzel) {
    $ziel = $wurzel . '/dienst/wissen';
    mkdir($ziel, 0700, true);
    copy(__DIR__ . '/../konnektor/mcp.php', $ziel . '/mcp.php');
    copy(__DIR__ . '/../gemeinsam/wissen_lib.php', $ziel . '/wissen_lib.php');
}

$TOKEN = 'test-schluessel-' . bin2hex(random_bytes(8));
$wurzel = tmp_ordner('doc');
$daten = tmp_ordner('daten');
docroot_bauen($wurzel);
putenv('WISSEN_ORDNER=' . $daten);
require __DIR__ . '/../gemeinsam/wissen_lib.php';

$server = server_starten($wurzel, ['WISSEN_ORDNER' => $daten]);
$url = $server['url'] . '/dienst/wissen/mcp.php';
$anfragen = 0;

function mcp($rohkoerper, $kopf = [], $methode = 'POST') {
    global $url, $anfragen;
    $anfragen++;
    return frage($methode, $url, array_merge(['Content-Type: application/json'], $kopf), $rohkoerper);
}
function rpc($methode, $params = null, $id = 1, $kopf = null) {
    global $TOKEN;
    $k = $kopf === null ? ['Authorization: Bearer ' . $TOKEN] : $kopf;
    $m = ['jsonrpc' => '2.0', 'id' => $id, 'method' => $methode];
    if ($params !== null) $m['params'] = $params;
    return mcp(json_encode($m), $k);
}
function kopfzeile($antwort, $name) {
    foreach ($antwort as $z) if (stripos($z, $name . ':') === 0) return trim(substr($z, strlen($name) + 1));
    return null;
}

try {
    // (a) ohne Schlüsseldatei
    $r = rpc('ping');
    pruefe($r[0] === 401 && $r[2] === '', 'a: ohne Schlüsseldatei 401, leerer Körper');
    pruefe(kopfzeile($r[3], 'WWW-Authenticate') === 'Bearer', 'a: WWW-Authenticate Bearer');
    pruefe(kopfzeile($r[3], 'Cache-Control') === 'no-store' && kopfzeile($r[3], 'X-Content-Type-Options') === 'nosniff'
        && stripos((string)kopfzeile($r[3], 'X-Robots-Tag'), 'noindex') === 0, 'a: Schutzkopfzeilen auch bei 401');

    file_put_contents($daten . '/konnektor_schluessel.txt', hash('sha256', $TOKEN) . "\n");

    // (b) falscher Schlüssel, fehlender Kopf, falsches Schema, kaputte Schlüsseldatei
    $r = rpc('ping', null, 1, ['Authorization: Bearer falsch']);
    pruefe($r[0] === 401 && $r[2] === '', 'b: falscher Schlüssel 401');
    $r = rpc('ping', null, 1, []);
    pruefe($r[0] === 401, 'b: ohne Authorization 401');
    $r = rpc('ping', null, 1, ['Authorization: Basic ' . $TOKEN]);
    pruefe($r[0] === 401, 'b: Basic statt Bearer 401');
    $r = rpc('ping', null, 1, ['Authorization: Bearer ']);
    pruefe($r[0] === 401, 'b: leerer Bearer 401');
    file_put_contents($daten . '/konnektor_schluessel.txt', "nicht-hex\n");
    $r = rpc('ping');
    pruefe($r[0] === 401, 'b: ungültige Schlüsseldatei 401');
    file_put_contents($daten . '/konnektor_schluessel.txt', hash('sha256', 'anderer') . "\n");
    $r = rpc('ping');
    pruefe($r[0] === 401, 'b: Hash eines anderen Schlüssels 401');
    file_put_contents($daten . '/konnektor_schluessel.txt', strtoupper(hash('sha256', $TOKEN)) . "\n");
    $r = rpc('ping');
    pruefe($r[0] === 200, 'b: Hash in Großbuchstaben wird akzeptiert');
    file_put_contents($daten . '/konnektor_schluessel.txt', hash('sha256', $TOKEN) . "\n");

    // (c) GET
    $r = mcp(null, ['Authorization: Bearer ' . $TOKEN], 'GET');
    pruefe($r[0] === 405 && kopfzeile($r[3], 'Allow') === 'POST', 'c: GET 405 mit Allow: POST');

    // (d) Origin
    $r = rpc('ping', null, 1, ['Authorization: Bearer ' . $TOKEN, 'Origin: https://boese.example']);
    pruefe($r[0] === 403, 'd: fremder Origin 403');
    $r = rpc('ping', null, 1, ['Authorization: Bearer ' . $TOKEN, 'Origin: https://claude.ai']);
    pruefe($r[0] === 200, 'd: Origin claude.ai erlaubt');
    $r = rpc('ping', null, 1, ['Authorization: Bearer ' . $TOKEN, 'Origin: https://claude.com']);
    pruefe($r[0] === 200, 'd: Origin claude.com erlaubt');

    // (e) initialize
    $r = rpc('initialize', ['protocolVersion' => '2025-06-18', 'capabilities' => new stdClass, 'clientInfo' => ['name' => 't', 'version' => '1']]);
    pruefe($r[0] === 200 && $r[1]['result']['protocolVersion'] === '2025-06-18', 'e: protocolVersion gespiegelt');
    pruefe(array_key_exists('tools', $r[1]['result']['capabilities']) && strpos($r[2], '"tools":{}') !== false, 'e: capabilities.tools ist ein Objekt');
    pruefe($r[1]['result']['serverInfo'] === ['name' => 'wissen', 'version' => '0.2'] && strpos($r[1]['result']['instructions'], 'Wissensmanagement von Reinhard König') === 0
        && strpos($r[1]['result']['instructions'], 'Neue Knoten erst nach Reinhards Zustimmung anlegen. Reinhards Text wird nie verändert, nur ergänzt.') !== false, 'e: serverInfo 0.2 und instructions');
    $r = rpc('initialize', ['protocolVersion' => '2024-01-01']);
    pruefe($r[1]['result']['protocolVersion'] === '2025-06-18', 'e: unbekannte Version -> 2025-06-18');
    $r = rpc('initialize', ['protocolVersion' => '2025-11-25']);
    pruefe($r[1]['result']['protocolVersion'] === '2025-11-25', 'e: 2025-11-25 gespiegelt');
    $r = rpc('initialize');
    pruefe($r[0] === 200 && $r[1]['result']['protocolVersion'] === '2025-06-18', 'e: initialize ohne params');

    // (f) Benachrichtigung
    $r = mcp(json_encode(['jsonrpc' => '2.0', 'method' => 'notifications/initialized']), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 202 && $r[2] === '', 'f: Benachrichtigung 202 ohne Körper');

    // ping
    $r = rpc('ping');
    pruefe(strpos($r[2], '"result":{}') !== false, 'ping -> {}');

    // (g) tools/list
    $r = rpc('tools/list');
    $namen = array_map(function ($t) { return $t['name']; }, $r[1]['result']['tools']);
    pruefe(in_array('wissen_ueberblick', $namen, true), 'g: tools/list enthält wissen_ueberblick');
    $t = $r[1]['result']['tools'][0];
    pruefe(isset($t['description'], $t['inputSchema']['properties']['typ']['enum']) && $t['inputSchema']['additionalProperties'] === false
        && $t['inputSchema']['properties']['typ']['enum'] === WISSEN_TYPEN, 'g: Schema mit enum der Typen, additionalProperties false');

    // (h) wissen_ueberblick
    $aufruf = function ($args) { return rpc('tools/call', ['name' => 'wissen_ueberblick', 'arguments' => $args]); };
    $r = $aufruf(new stdClass);
    pruefe($r[1]['result']['structuredContent']['anzahl'] === 0 && $r[1]['result']['structuredContent']['knoten'] === [], 'h: leere Sammlung anzahl 0');
    pruefe(json_decode($r[1]['result']['content'][0]['text'], true) === $r[1]['result']['structuredContent'] && $r[1]['result']['content'][0]['type'] === 'text', 'h: content-Text = structuredContent');
    pruefe(!isset($r[1]['result']['isError']), 'h: kein isError bei Erfolg');
    wissen_knoten_anlegen(['titel' => 'Erste Idee', 'typ' => 'idee', 'rumpf' => 'Siehe [[zweite_quelle]]', 'tags' => ['a']], 'test');
    wissen_knoten_anlegen(['titel' => 'Zweite Quelle', 'typ' => 'quelle', 'tags' => ['b']], 'test');
    wissen_knoten_anlegen(['titel' => 'Dritte Quelle', 'typ' => 'quelle', 'tags' => ['a', 'b']], 'test');
    $r = $aufruf(new stdClass);
    $s = $r[1]['result']['structuredContent'];
    pruefe($s['anzahl'] === 3 && count($s['knoten']) === 3, 'h: anzahl 3 nach drei Knoten');
    $k = null; foreach ($s['knoten'] as $e) if ($e['id'] === 'erste_idee') $k = $e;
    pruefe($k !== null && !isset($k['kurz']) && !isset($k['erstellt']) && !isset($k['geaendert']) && !isset($k['bearbeitet']), 'h: kein kurz/erstellt/geaendert/bearbeitet');
    pruefe($k !== null && array_keys($k) === ['id', 'titel', 'typ', 'status', 'tags', 'verbindungen'] && $k['verbindungen'] === ['zweite_quelle'], 'h: Felder id,titel,typ,status,tags,verbindungen');

    // (i) Filter
    $r = $aufruf(['typ' => 'quelle']);
    $s = $r[1]['result']['structuredContent'];
    pruefe($s['anzahl'] === 2 && count(array_filter($s['knoten'], function ($e) { return $e['typ'] !== 'quelle'; })) === 0, 'i: typ=quelle nur Quellen');
    $r = $aufruf(['tag' => 'a']);
    pruefe($r[1]['result']['structuredContent']['anzahl'] === 2, 'i: tag=a');
    $r = $aufruf(['typ' => 'quelle', 'tag' => 'a']);
    pruefe($r[1]['result']['structuredContent']['anzahl'] === 1, 'i: typ und tag zusammen');
    $r = $aufruf(['typ' => 'unsinn']);
    pruefe($r[0] === 200 && $r[1]['result']['isError'] === true && !isset($r[1]['error']), 'i: ungültiger Typ -> isError');
    $r = $aufruf(['unbekannt' => 1]);
    pruefe($r[1]['result']['isError'] === true, 'i: unbekanntes Argument -> isError');
    $r = rpc('tools/call', ['name' => 'wissen_ueberblick']);
    pruefe($r[1]['result']['structuredContent']['anzahl'] === 3, 'i: ohne arguments');
    $r = rpc('tools/call', ['name' => 'gibt_es_nicht', 'arguments' => new stdClass]);
    pruefe($r[1]['error']['code'] === -32602, 'i: unbekanntes Werkzeug -32602');
    $r = rpc('tools/call', ['arguments' => new stdClass]);
    pruefe($r[1]['error']['code'] === -32602, 'i: tools/call ohne name -32602');

    // (j) unbekannte Methode
    $r = rpc('gibt/es/nicht');
    pruefe($r[1]['error']['code'] === -32601 && $r[1]['id'] === 1, 'j: unbekannte Methode -32601 mit id');

    // (k) kaputtes JSON, Liste, Skalar
    $r = mcp('{kaputt', ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[1]['error']['code'] === -32700 && $r[1]['id'] === null, 'k: kaputtes JSON -32700');
    $r = mcp('', ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[1]['error']['code'] === -32700, 'k: leerer Körper -32700');
    $r = mcp('[{"jsonrpc":"2.0","id":1,"method":"ping"}]', ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[1]['error']['code'] === -32600, 'k: Liste (Batch) -32600');
    $r = mcp('42', ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[1]['error']['code'] === -32600, 'k: Zahl -32600');
    $r = mcp('{"jsonrpc":"2.0","id":1}', ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[1]['error']['code'] === -32600, 'k: ohne method -32600');
    $r = mcp(str_repeat('x', 1048577), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 413, 'k: Körper über 1 MB -> 413');

    // Auth-Reihenfolge: ohne Schlüssel nie 202, nie Parse-Fehler, nie 405-Information über den Körper
    $r = mcp(json_encode(['jsonrpc' => '2.0', 'method' => 'notifications/initialized']), []);
    pruefe($r[0] === 401 && $r[2] === '', 'auth: Benachrichtigung ohne Schlüssel 401 (nicht 202)');
    $r = mcp('{kaputt', []);
    pruefe($r[0] === 401 && $r[2] === '', 'auth: kaputtes JSON ohne Schlüssel 401 (nicht -32700)');
    $r = mcp(null, ['Authorization: Bearer ' . $TOKEN], 'HEAD');
    pruefe($r[0] === 405, 'auth: HEAD 405');
    $r = mcp(null, ['Authorization: Bearer ' . $TOKEN], 'OPTIONS');
    pruefe($r[0] === 405, 'auth: OPTIONS 405');
    $r = rpc('ping', null, 1, ['Authorization: Bearer ' . $TOKEN, 'Accept: application/json, text/event-stream']);
    pruefe($r[0] === 200 && is_array($r[1]) && stripos((string)kopfzeile($r[3], 'Content-Type'), 'application/json') === 0, 'auth: Accept mit text/event-stream liefert JSON');

    // Handbearbeiteter, kaputter Index: saubere JSON-Antwort ohne PHP-Warnungstext
    file_put_contents($daten . '/index.json', json_encode([['id' => 'ohne_titel', 'kanten' => []], 'quatsch', ['id' => 'x', 'tags' => 'kein_array']]));
    touch($daten . '/index.json', time() + 5);
    $r = rpc('tools/call', ['name' => 'wissen_ueberblick', 'arguments' => new stdClass]);
    pruefe($r[0] === 200 && is_array($r[1]) && $r[1]['result']['structuredContent']['anzahl'] === 2
        && !preg_match('/Warning|Notice|Fatal|Deprecated|\.php/i', $r[2]), 'index kaputt: saubere JSON-Antwort ohne PHP-Meldung');
    @unlink($daten . '/index.json');

    // ---- Stufe 2: Werkzeuge ----
    $wz = function ($name, $args) { return rpc('tools/call', ['name' => $name, 'arguments' => $args === [] ? new stdClass : $args]); };
    $ok = function ($r) { return $r[0] === 200 && isset($r[1]['result']['structuredContent']) && empty($r[1]['result']['isError']); };
    $fehler = function ($r) { return $r[0] === 200 && !empty($r[1]['result']['isError']); };
    $dateien = function () use ($daten) { return array_map('basename', glob($daten . '/knoten/*.md') ?: []); };

    // tools_list
    $r = rpc('tools/list');
    $liste = $r[1]['result']['tools'];
    $namen = array_map(function ($t) { return $t['name']; }, $liste);
    sort($namen);
    pruefe($namen === ['claude_dokument_ablegen', 'eingang_abschliessen', 'knoten_anlegen', 'knoten_ergaenzen', 'knoten_lesen', 'thematische_ansicht_setzen', 'verbindung_setzen', 'vorschlaege_einreichen', 'vorschlaege_lesen', 'wissen_suchen', 'wissen_ueberblick'], 'tools_list: genau 11 Namen');
    $schemaOk = true; $annOk = true; $titelOk = true;
    foreach ($liste as $t) {
        if (!isset($t['inputSchema']['additionalProperties']) || $t['inputSchema']['additionalProperties'] !== false) $schemaOk = false;
        if (!isset($t['title']) || $t['title'] === '' || !isset($t['description'])) $titelOk = false;
        $lesend = in_array($t['name'], ['wissen_ueberblick', 'wissen_suchen', 'knoten_lesen', 'vorschlaege_lesen'], true);
        $a = isset($t['annotations']) ? $t['annotations'] : [];
        if (!isset($a['readOnlyHint']) || $a['readOnlyHint'] !== $lesend || !isset($a['openWorldHint']) || $a['openWorldHint'] !== false) $annOk = false;
        if (!$lesend && (!isset($a['destructiveHint']) || $a['destructiveHint'] !== false || !isset($a['idempotentHint']) || $a['idempotentHint'] !== false)) $annOk = false;
        foreach (isset($t['inputSchema']['properties']['typ']) ? [$t['inputSchema']['properties']['typ']] : [] as $p) if ($p['enum'] !== WISSEN_TYPEN) $schemaOk = false;
    }
    pruefe($schemaOk, 'tools_list: jedes Schema additionalProperties false, typ mit enum');
    pruefe($annOk, 'tools_list: readOnlyHint true bei lesen, false bei schreibend, openWorldHint false');
    pruefe($titelOk, 'tools_list: title und description vorhanden');
    $verb = null;
    foreach ($liste as $t) if ($t['name'] === 'knoten_anlegen') $verb = $t['inputSchema']['properties']['verbindungen']['items'];
    pruefe($verb !== null && $verb['additionalProperties'] === false && $verb['required'] === ['ziel', 'begruendung'], 'tools_list: verbindungen-Eintrag ziel+begruendung Pflicht, nichts sonst');
    $ein = null;
    foreach ($liste as $t) if ($t['name'] === 'eingang_abschliessen') $ein = $t['inputSchema'];
    pruefe($ein !== null && in_array('stand', $ein['required'], true) && $ein['properties']['stand']['type'] === 'string', 'tools_list: eingang_abschliessen verlangt stand');

    // kein_loeschen
    $alle = strtolower(implode(' ', $namen));
    pruefe(strpos($alle, 'loesch') === false && strpos($alle, 'papierkorb') === false && strpos($alle, 'entfern') === false, 'kein_loeschen: kein Werkzeug zum Löschen');

    // anlegen_ok
    $vorher = count($dateien());
    $anlegenOk = ['titel' => 'Diktierte Idee', 'typ' => 'konzept', 'text' => 'Kurze Zusammenfassung der Idee.', 'tags' => ['t1'],
        'verbindungen' => [['ziel' => 'erste_idee', 'begruendung' => 'Baut darauf auf']], 'gespraech' => 'Reinhard: Hallo\nClaude: Hallo'];
    $r = $wz('knoten_anlegen', $anlegenOk);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['id'] === 'diktierte_idee' && $s['doppelt'] === false && substr($s['link'], -strlen('#k=diktierte_idee')) === '#k=diktierte_idee'
        && strpos($s['link'], 'https://entwurfsforschung.de/intern/wissen/#k=') === 0 && $s['unbekannte_wikilinks'] === [], 'anlegen_ok: id, link, doppelt false, unbekannte_wikilinks leer');
    $d = is_file($daten . '/knoten/diktierte_idee.md') ? file_get_contents($daten . '/knoten/diktierte_idee.md') : '';
    pruefe(preg_match('/^herkunft: diktat$/m', $d) === 1 && preg_match('/^bearbeitet: true$/m', $d) === 1 && strpos($d, 'claude') !== false, 'anlegen_ok: herkunft diktat, bearbeitet true, Verbindung von claude');
    $k = wissen_knoten_lesen('diktierte_idee');
    pruefe($k['kopf']['verbindungen'][0]['ziel'] === 'erste_idee' && $k['kopf']['verbindungen'][0]['von'] === 'claude', 'anlegen_ok: Verbindung ziel erste_idee von claude');
    pruefe(count(glob($daten . '/knoten/diktierte_idee/gespraech/*.md')) === 1, 'anlegen_ok: Gesprächstab existiert');

    // anlegen_doppelt: der ganze Aufruf aus anlegen_ok noch einmal
    $r = $wz('knoten_anlegen', $anlegenOk);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['doppelt'] === true && $s['id'] === 'diktierte_idee' && count($dateien()) === $vorher + 1
        && count(glob($daten . '/knoten/diktierte_idee/gespraech/*.md')) === 1, 'anlegen_doppelt: doppelt true, gleiche ID, eine Datei, ein Gesprächstab');
    // anlegen_geaendert: gleicher Titel, anderes Ende (hinter 300 Zeichen) kurz danach -> Fehler mit ID, nichts geschrieben
    $lang = str_repeat('Lange Zusammenfassung. ', 20);
    $r = $wz('knoten_anlegen', ['titel' => 'Lange Diktat Idee', 'typ' => 'idee', 'text' => $lang . 'Ende A']);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['id'] === 'lange_diktat_idee', 'anlegen_geaendert: erster Aufruf legt an');
    $n0 = count($dateien());
    $bytes = file_get_contents($daten . '/knoten/lange_diktat_idee.md');
    $r = $wz('knoten_anlegen', ['titel' => 'lange diktat idee', 'typ' => 'idee', 'text' => $lang . 'Ende B, korrigiert']);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'gerade angelegt (lange_diktat_idee)') !== false && strpos($t, 'knoten_ergaenzen') !== false
        && count($dateien()) === $n0 && file_get_contents($daten . '/knoten/lange_diktat_idee.md') === $bytes, 'anlegen_geaendert: isError nennt ID und knoten_ergaenzen, ein Knoten, Datei byte-gleich');
    // anlegen_schnellnotiz_kein_doppel: eine Schnellnotiz (herkunft web) mit gleichem Titel und Text ist kein Doppel
    wissen_knoten_anlegen(['titel' => 'Aus dem Web', 'typ' => 'idee', 'rumpf' => 'Gleicher Text', 'herkunft' => 'web'], 'web');
    $r = $wz('knoten_anlegen', ['titel' => 'Aus dem Web', 'typ' => 'idee', 'text' => 'Gleicher Text']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['doppelt'] === false && $s['id'] === 'aus_dem_web_2', 'anlegen_schnellnotiz_kein_doppel: neuer Knoten aus_dem_web_2');
    // anlegen_unbekannte_wikilinks: [[…]] im Text bleibt stehen, fehlende Ziele werden gemeldet
    $r = $wz('knoten_anlegen', ['titel' => 'Mit Wikilinks', 'typ' => 'idee', 'text' => 'Siehe [[erste_idee]] und [[geraten_x]] und [[geraten_x|nochmal]].']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['unbekannte_wikilinks'] === ['geraten_x'] && strpos(wissen_knoten_lesen('mit_wikilinks')['rumpf'], '[[geraten_x]]') !== false, 'anlegen_unbekannte_wikilinks: geraten_x gemeldet, Text unverändert');

    // anlegen_unbekanntes_ziel
    $n0 = count($dateien());
    $r = $wz('knoten_anlegen', ['titel' => 'Mit Phantomen', 'typ' => 'idee', 'text' => 'x',
        'verbindungen' => [['ziel' => 'gibt_es_nicht', 'begruendung' => 'a'], ['ziel' => 'auch_nicht', 'begruendung' => 'b'], ['ziel' => 'erste_idee', 'begruendung' => 'c']]]);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'gibt_es_nicht') !== false && strpos($t, 'auch_nicht') !== false && strpos($t, 'erste_idee') === false && strpos($t, 'wissen_ueberblick') !== false
        && count($dateien()) === $n0 && !is_file($daten . '/knoten/mit_phantomen.md'), 'anlegen_unbekanntes_ziel: isError nennt beide IDs, keine Datei');
    // ungueltige_ids: falsche Form und fehlende IDs zusammen in einer Meldung, nichts geschrieben
    $r = $wz('knoten_anlegen', ['titel' => 'Mit Formfehlern', 'typ' => 'idee', 'text' => 'x',
        'verbindungen' => [['ziel' => 'Wp-2026-01', 'begruendung' => 'a'], ['ziel' => 'gibt_es_nicht', 'begruendung' => 'b'], ['ziel' => 'erste_idee', 'begruendung' => 'c']]]);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'Wp-2026-01') !== false && strpos($t, 'gibt_es_nicht') !== false && strpos($t, 'wissen_ueberblick') !== false
        && strpos($t, 'erste_idee') === false && count($dateien()) === $n0 && !is_file($daten . '/knoten/mit_formfehlern.md'), 'ungueltige_ids: anlegen nennt Formfehler und fehlende ID, keine Datei');
    $bytes = file_get_contents($daten . '/knoten/erste_idee.md');
    $r = $wz('verbindung_setzen', ['id' => 'erste_idee', 'ziel' => 'Dritte Quelle', 'begruendung' => 'b']);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'Dritte Quelle') !== false && strpos($t, 'wissen_ueberblick') !== false && file_get_contents($daten . '/knoten/erste_idee.md') === $bytes, 'ungueltige_ids: verbindung_setzen nennt Ziel, Datei byte-gleich');
    $r = $wz('verbindung_setzen', ['id' => 'Erste-Idee', 'ziel' => 'phantom_z', 'begruendung' => 'b']);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'Erste-Idee') !== false && strpos($t, 'phantom_z') !== false, 'ungueltige_ids: verbindung_setzen nennt ungültigen Knoten und fehlendes Ziel zusammen');
    foreach (['knoten_lesen' => ['id' => 'Erste-Idee'], 'knoten_ergaenzen' => ['id' => 'Erste-Idee', 'text' => 'x'], 'claude_dokument_ablegen' => ['id' => 'Erste-Idee', 'titel' => 't', 'text' => 'x']] as $wname => $a) {
        $r = $wz($wname, $a);
        $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
        pruefe($fehler($r) && strpos($t, 'Erste-Idee') !== false && strpos($t, 'wissen_ueberblick') !== false, 'ungueltige_ids: ' . $wname . ' nennt die ID und wissen_ueberblick');
    }
    pruefe(file_get_contents($daten . '/knoten/erste_idee.md') === $bytes, 'ungueltige_ids: erste_idee unverändert');

    // anlegen_von_abgelehnt
    $r = $wz('knoten_anlegen', ['titel' => 'Fremdes Von', 'typ' => 'idee', 'text' => 'x', 'verbindungen' => [['ziel' => 'erste_idee', 'begruendung' => 'b', 'von' => 'reinhard']]]);
    pruefe($fehler($r) && !is_file($daten . '/knoten/fremdes_von.md'), 'anlegen_von_abgelehnt: zusätzlicher Schlüssel von -> isError');
    $r = $wz('knoten_anlegen', ['titel' => 'Ohne Grund', 'typ' => 'idee', 'text' => 'x', 'verbindungen' => [['ziel' => 'erste_idee']]]);
    pruefe($fehler($r) && !is_file($daten . '/knoten/ohne_grund.md'), 'anlegen_von_abgelehnt: begruendung fehlt -> isError');
    $r = $wz('knoten_anlegen', ['titel' => 'Von oben', 'typ' => 'idee', 'text' => 'x', 'von' => 'reinhard']);
    pruefe($fehler($r), 'anlegen_von_abgelehnt: Argument von auf oberster Ebene -> isError');
    $r = $wz('knoten_anlegen', ['titel' => 'Ohne Text', 'typ' => 'idee']);
    pruefe($fehler($r), 'anlegen: fehlendes Pflichtargument text -> isError');
    $r = $wz('knoten_anlegen', ['titel' => 'Falscher Typ', 'typ' => 'unsinn', 'text' => 'x']);
    pruefe($fehler($r), 'anlegen: ungültiger typ -> isError');

    // anlegen_markdown_fallen
    $falle = "Vorspann\n---\nSiehe [[x]]\n# H\nNachspann";
    $lang = str_repeat('abcdefghi ', 15000);   // 150.000 Zeichen
    $r = $wz('knoten_anlegen', ['titel' => 'Markdown Falle', 'typ' => 'idee', 'text' => $falle, 'gespraech' => $lang]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['id'] === 'markdown_falle', 'anlegen_markdown_fallen: 150.000 Zeichen Gespräch angelegt');
    $r = $wz('knoten_lesen', ['id' => 'markdown_falle', 'mit_tabs' => true]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['text'] === $falle && count($s['gespraech']) === 1 && $s['gespraech'][0]['text'] === $lang && !isset($s['gespraech'][0]['datei']), 'anlegen_markdown_fallen: Text und Gespräch unverändert zurück');
    $n0 = count($dateien());
    $r = $wz('knoten_anlegen', ['titel' => 'Zu langes Gespraech', 'typ' => 'idee', 'text' => 'x', 'gespraech' => str_repeat('a', 200001)]);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && stripos($t, 'zu lang') !== false && count($dateien()) === $n0, 'anlegen_markdown_fallen: 200.001 Zeichen -> isError, nichts angelegt');

    // ergaenzen_ok
    $vor = wissen_knoten_lesen('erste_idee');
    $r = $wz('knoten_ergaenzen', ['id' => 'erste_idee', 'text' => 'Noch ein Gedanke.']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $nach = wissen_knoten_lesen('erste_idee');
    pruefe($ok($r) && $s['id'] === 'erste_idee' && substr($s['link'], -strlen('#k=erste_idee')) === '#k=erste_idee'
        && strpos($nach['rumpf'], $vor['rumpf']) === 0 && strpos($nach['rumpf'], 'Noch ein Gedanke.') !== false, 'ergaenzen_ok: Text angehängt, Original unverändert davor');
    $tabs = wissen_tabs('erste_idee', 'claude');
    pruefe($ok($r) && count($tabs) === 1 && $tabs[0]['titel'] === 'Ergänzung aus dem Chat' && trim($tabs[0]['text']) === 'Noch ein Gedanke.', 'ergaenzen_ok: Kopie als Claude-Dokument „Ergänzung aus dem Chat“');
    pruefe($ok($r) && $s['unbekannte_wikilinks'] === [], 'ergaenzen_ok: unbekannte_wikilinks leer');
    $r = $wz('knoten_ergaenzen', ['id' => 'erste_idee', 'text' => 'Dazu [[geraten_y]].']);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['unbekannte_wikilinks'] === ['geraten_y'], 'ergaenzen: unbekannte_wikilinks nennt geraten_y');
    $r = $wz('knoten_ergaenzen', ['id' => 'gibt_es_nicht', 'text' => 'x']);
    pruefe($fehler($r), 'ergaenzen: unbekannter Knoten -> isError');

    // verbindung_setzen
    $r = $wz('verbindung_setzen', ['id' => 'erste_idee', 'ziel' => 'dritte_quelle', 'begruendung' => 'Passt dazu']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $v = null; foreach (wissen_knoten_lesen('erste_idee')['kopf']['verbindungen'] as $e) if ($e['ziel'] === 'dritte_quelle') $v = $e;
    pruefe($ok($r) && $s['id'] === 'erste_idee' && $s['ziel'] === 'dritte_quelle' && isset($s['link']) && $v !== null && $v['von'] === 'claude', 'verbindung_setzen_ok: von claude');
    pruefe($s['vorhanden'] === false, 'verbindung_setzen_ok: vorhanden false');
    // verbindung_setzen_reinhard_bleibt
    wissen_verbindung_setzen('zweite_quelle', 'dritte_quelle', 'web', 'Reinhards Grund', 'test');
    $bytes = file_get_contents($daten . '/knoten/zweite_quelle.md');
    $r = $wz('verbindung_setzen', ['id' => 'zweite_quelle', 'ziel' => 'dritte_quelle', 'begruendung' => 'Claudes Grund']);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['vorhanden'] === true && file_get_contents($daten . '/knoten/zweite_quelle.md') === $bytes, 'verbindung_setzen_reinhard_bleibt: vorhanden true, Datei byte-gleich');
    $r = $wz('verbindung_setzen', ['id' => 'erste_idee', 'ziel' => 'erste_idee', 'begruendung' => 'selbst']);
    pruefe($fehler($r), 'verbindung_setzen_selbst_400: id gleich ziel -> isError');
    $r = $wz('verbindung_setzen', ['id' => 'erste_idee', 'ziel' => 'phantom_x', 'begruendung' => 'b']);
    pruefe($fehler($r) && strpos($r[1]['result']['content'][0]['text'], 'phantom_x') !== false, 'verbindung_setzen: unbekanntes Ziel -> isError mit ID');
    $r = $wz('verbindung_setzen', ['id' => 'erste_idee', 'ziel' => 'dritte_quelle', 'begruendung' => 'b', 'von' => 'reinhard']);
    pruefe($fehler($r), 'verbindung_setzen: Argument von abgelehnt');

    // dokument_ablegen_ok
    $r = $wz('claude_dokument_ablegen', ['id' => 'erste_idee', 'titel' => 'Recherche zur Idee', 'text' => "## Befund\n---\nText"]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && is_file($daten . '/knoten/erste_idee/claude/' . $s['datei']) && substr($s['link'], -strlen('#k=erste_idee&tab=claude')) === '#k=erste_idee&tab=claude', 'dokument_ablegen_ok: Datei unter knoten/<id>/claude/, Link mit tab=claude');
    $r = $wz('knoten_lesen', ['id' => 'erste_idee', 'mit_tabs' => true]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $doc = null; if ($ok($r)) foreach ($s['claude'] as $c) if ($c['titel'] === 'Recherche zur Idee') $doc = $c;
    pruefe($ok($r) && count($s['claude']) === 3 && $doc !== null && $doc['text'] === "## Befund\n---\nText" && isset($doc['datum']) && !isset($doc['datei']), 'knoten_lesen: claude-Tab ohne datei (Dokument und zwei Ergänzungen)');

    // lesen_nachbarn
    $r = $wz('knoten_lesen', ['id' => 'erste_idee']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $rich = []; if ($ok($r)) foreach ($s['nachbarn'] as $nb) $rich[$nb['id']] = $nb['richtung'];
    pruefe($ok($r) && !isset($s['claude']) && !isset($s['gespraech']) && $rich['zweite_quelle'] === 'aus' && $rich['dritte_quelle'] === 'aus' && $rich['diktierte_idee'] === 'ein'
        && array_keys($s['kopf']) === ['titel', 'typ', 'status', 'tags', 'verweise', 'erstellt', 'geaendert', 'herkunft', 'bearbeitet'] && $s['id'] === 'erste_idee', 'lesen_nachbarn: Nachbarn mit Richtung, kein Tab ohne mit_tabs');
    pruefe($ok($r) && $s['stand'] === wissen_knoten_lesen('erste_idee')['stand'], 'knoten_lesen: liefert stand');
    $r = $wz('knoten_lesen', ['id' => 'erste_idee', 'mit_nachbarn' => false]);
    pruefe($ok($r) && !isset($r[1]['result']['structuredContent']['nachbarn']), 'lesen: mit_nachbarn false lässt Nachbarn weg');
    $r = $wz('knoten_lesen', ['id' => 'erste_idee', 'mit_tabs' => 'ja']);
    pruefe($fehler($r), 'lesen: mit_tabs muss bool sein');

    // eingang_ok / eingang_schon_bearbeitet
    wissen_knoten_anlegen(['titel' => 'Offene Notiz', 'typ' => 'idee', 'rumpf' => 'Rohtext von Reinhard', 'bearbeitet' => false, 'herkunft' => 'web'], 'test');
    wissen_knoten_anlegen(['titel' => 'Fertige Notiz', 'typ' => 'idee', 'rumpf' => 'Schon bearbeitet'], 'test');
    $r = $wz('wissen_ueberblick', ['nur_eingang' => true]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['anzahl'] === 1 && $s['knoten'][0]['id'] === 'offene_notiz' && $s['knoten'][0]['eingang'] === true, 'ueberblick_nur_eingang: nur Eingang, mit eingang true');
    $r = $wz('wissen_ueberblick', []);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $e1 = null; $e2 = null; foreach ($s['knoten'] as $e) { if ($e['id'] === 'offene_notiz') $e1 = $e; if ($e['id'] === 'fertige_notiz') $e2 = $e; }
    pruefe($e1 !== null && $e1['eingang'] === true && $e2 !== null && !array_key_exists('eingang', $e2), 'ueberblick: eingang nur bei bearbeitet false');
    $eingangArgs = ['id' => 'offene_notiz', 'titel' => 'Geordnete Notiz', 'typ' => 'konzept', 'zusammenfassung' => 'Die Zusammenfassung, siehe [[geraten_z]].', 'tags' => ['neu'],
        'verbindungen' => [['ziel' => 'zweite_quelle', 'begruendung' => 'Quelle dazu']]];
    $r = $wz('eingang_abschliessen', $eingangArgs);
    pruefe($fehler($r) && wissen_knoten_lesen('offene_notiz')['kopf']['bearbeitet'] === false, 'eingang: ohne stand -> isError, nichts geschrieben');
    // eingang_umgeschrieben: Claude liest, Reinhard schreibt die Notiz in der Oberfläche um, dann kommt der alte stand -> isError, Datei byte-gleich
    $r = $wz('knoten_lesen', ['id' => 'offene_notiz']);
    $gelesen = $ok($r) ? $r[1]['result']['structuredContent'] : ['stand' => ''];
    $neuStand = wissen_knoten_speichern('offene_notiz', [], 'Rohtext von Reinhard, neu geschrieben', $gelesen['stand'], 'web');
    $bytes = file_get_contents($daten . '/knoten/offene_notiz.md');
    $r = $wz('eingang_abschliessen', $eingangArgs + ['stand' => $gelesen['stand']]);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'knoten_lesen') !== false && file_get_contents($daten . '/knoten/offene_notiz.md') === $bytes, 'eingang_umgeschrieben: isError mit Hinweis auf knoten_lesen, Datei byte-gleich');
    $r = $wz('eingang_abschliessen', $eingangArgs + ['stand' => $neuStand]);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    $k = wissen_knoten_lesen('offene_notiz');
    pruefe($ok($r) && $s['id'] === 'offene_notiz' && $k['kopf']['titel'] === 'Geordnete Notiz' && $k['kopf']['bearbeitet'] === true
        && strpos($k['rumpf'], "## Ursprüngliche Notiz\n\nRohtext von Reinhard, neu geschrieben") !== false && $k['kopf']['verbindungen'][0]['von'] === 'claude', 'eingang_ok: abgeschlossen, Urnotiz (neue Fassung) erhalten');
    pruefe($ok($r) && $s['unbekannte_wikilinks'] === ['geraten_z'], 'eingang_ok: unbekannte_wikilinks nennt geraten_z');
    $fertigStand = wissen_knoten_lesen('fertige_notiz')['stand'];
    $r = $wz('eingang_abschliessen', ['id' => 'fertige_notiz', 'titel' => 'Neu', 'typ' => 'idee', 'zusammenfassung' => 'z', 'stand' => $fertigStand]);
    pruefe($fehler($r) && wissen_knoten_lesen('fertige_notiz')['rumpf'] === 'Schon bearbeitet' && wissen_knoten_lesen('fertige_notiz')['kopf']['titel'] === 'Fertige Notiz', 'eingang_schon_bearbeitet: isError, Text unverändert');
    $r = $wz('eingang_abschliessen', ['id' => 'fertige_notiz', 'titel' => 'Neu', 'typ' => 'idee', 'zusammenfassung' => 'z', 'stand' => $fertigStand, 'verbindungen' => [['ziel' => 'phantom_y', 'begruendung' => 'b']]]);
    pruefe($fehler($r) && strpos($r[1]['result']['content'][0]['text'], 'phantom_y') !== false, 'eingang: unbekanntes Ziel -> isError');
    $r = $wz('eingang_abschliessen', ['id' => 'nicht_da', 'titel' => 'Neu', 'typ' => 'idee', 'zusammenfassung' => 'z', 'stand' => 'abc', 'verbindungen' => [['ziel' => 'Falsch!', 'begruendung' => 'b']]]);
    $t = $fehler($r) ? $r[1]['result']['content'][0]['text'] : '';
    pruefe($fehler($r) && strpos($t, 'nicht_da') !== false && strpos($t, 'Falsch!') !== false && strpos($t, 'wissen_ueberblick') !== false, 'eingang: fehlender Knoten und ungültiges Ziel in einer Meldung');

    // suchen_max
    $r = $wz('wissen_suchen', ['q' => 'quelle']);
    $s = $ok($r) ? $r[1]['result']['structuredContent'] : [];
    pruefe($ok($r) && $s['anzahl'] >= 2 && $s['anzahl'] === count($s['treffer']) && array_keys($s['treffer'][0]) === ['id', 'titel', 'typ', 'status', 'tags', 'treffer'], 'suchen: Felder id,titel,typ,status,tags,treffer');
    $r = $wz('wissen_suchen', ['q' => 'quelle', 'max' => 1]);
    pruefe($ok($r) && count($r[1]['result']['structuredContent']['treffer']) === 1 && $r[1]['result']['structuredContent']['anzahl'] === 1, 'suchen_max: max 1 liefert einen Treffer');
    $r = $wz('wissen_suchen', ['q' => 'quelle', 'typ' => 'algorithmus']);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['anzahl'] === 0, 'suchen: typ-Filter');
    foreach ([['q' => ''], ['q' => str_repeat('a', 201)], ['q' => 'x', 'max' => 0], ['q' => 'x', 'max' => 51], ['q' => 'x', 'max' => '5'], []] as $bad) {
        $r = $wz('wissen_suchen', $bad);
        pruefe($fehler($r), 'suchen: ungültig ' . json_encode($bad, JSON_UNESCAPED_UNICODE) . ' -> isError');
    }
    wissen_knoten_anlegen(['titel' => 'Langer Treffer', 'typ' => 'technik', 'rumpf' => 'zebra ' . str_repeat('wort ', 200)], 'test');
    $r = $wz('wissen_suchen', ['q' => 'zebra']);
    pruefe($ok($r) && mb_strlen($r[1]['result']['structuredContent']['treffer'][0]['treffer']) <= 300, 'suchen: treffer auf 300 Zeichen gekürzt');

    // jsonrpc_falsch_400, client_antwort_202
    $r = mcp(json_encode(['jsonrpc' => '1.0', 'id' => 1, 'method' => 'ping']), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 400 && $r[1]['error']['code'] === -32600, 'jsonrpc_falsch_400: jsonrpc 1.0');
    $r = mcp(json_encode(['id' => 1, 'method' => 'ping']), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 400 && $r[1]['error']['code'] === -32600, 'jsonrpc_falsch_400: jsonrpc fehlt');
    $r = mcp(json_encode(['jsonrpc' => 2.0, 'id' => 1, 'method' => 'ping']), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 400, 'jsonrpc_falsch_400: jsonrpc Zahl');
    $r = mcp(json_encode(['jsonrpc' => '2.0', 'id' => 7, 'result' => new stdClass]), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 202 && $r[2] === '', 'client_antwort_202: Antwort mit result');
    $r = mcp(json_encode(['jsonrpc' => '2.0', 'id' => 7, 'error' => ['code' => -1, 'message' => 'x']]), ['Authorization: Bearer ' . $TOKEN]);
    pruefe($r[0] === 202 && $r[2] === '', 'client_antwort_202: Antwort mit error');

    // ---- Stufe 3: Vorschläge und thematische Ansicht ----
    $sa = wissen_knoten_anlegen(['titel' => 'Stufe3 A', 'typ' => 'idee', 'rumpf' => 'a'], 'test')['id'];
    $sb = wissen_knoten_anlegen(['titel' => 'Stufe3 B', 'typ' => 'idee', 'rumpf' => 'b'], 'test')['id'];
    $sc = wissen_knoten_anlegen(['titel' => 'Stufe3 C', 'typ' => 'idee', 'rumpf' => 'c'], 'test')['id'];
    $tl = null;
    foreach ($liste as $t) $tl[$t['name']] = $t;
    pruefe(count($liste) === 11 && $tl['vorschlaege_einreichen']['annotations']['readOnlyHint'] === false
        && $tl['thematische_ansicht_setzen']['annotations']['readOnlyHint'] === false && $tl['vorschlaege_lesen']['annotations']['readOnlyHint'] === true, 'vs: 11 Werkzeuge, Annotationen');
    $vi = $tl['vorschlaege_einreichen']['inputSchema']['properties']['vorschlaege']['items'];
    pruefe($vi['additionalProperties'] === false && $vi['required'] === ['art', 'knoten', 'begruendung']
        && $vi['properties']['quelle']['enum'] === ['analyse', 'claude'], 'vs: Vorschlags-Schema geschlossen, quelle enum');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [], 'zusatz' => 1]);
    pruefe($fehler($r), 'vs: unbekanntes Argument -> Fehler');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [['art' => 'verbindung', 'knoten' => [$sa, $sb], 'begruendung' => 'x', 'unfug' => 1]]]);
    pruefe($fehler($r), 'vs: unbekanntes Feld im Vorschlag -> Fehler');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [['art' => 'verbindung', 'knoten' => [$sa, $sb], 'begruendung' => 'x', 'quelle' => 'web']]]);
    pruefe($fehler($r), 'vs: quelle web -> Fehler');
    pruefe($fehler($wz('vorschlaege_einreichen', [])) && $fehler($wz('vorschlaege_einreichen', ['vorschlaege' => 'x'])), 'vs: Pflichtargument und Typ geprüft');
    pruefe(wissen_vorschlaege() === [], 'vs: nach Fehlern nichts geschrieben');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [
        ['art' => 'verbindung', 'knoten' => [$sa, $sb], 'begruendung' => 'gleiches Thema', 'staerke' => 0.8],
        ['art' => 'tag', 'knoten' => [$sc], 'wert' => 'Stadt', 'begruendung' => 'passt'],
        ['art' => 'verbindung', 'knoten' => [$sa, 'gibt_es_nicht'], 'begruendung' => 'kaputt'],
    ]]);
    $sc1 = $ok($r) ? $r[1]['result']['structuredContent'] : null;
    pruefe($sc1 !== null && $sc1['neu'] === 2 && count($sc1['uebersprungen']) === 1 && $sc1['uebersprungen'][0]['index'] === 2, 'vs: einreichen neu 2, Index 2 übersprungen');
    $gespeichert = wissen_vorschlaege();
    pruefe(count($gespeichert) === 2 && $gespeichert[0]['quelle'] === 'claude' && $gespeichert[1]['quelle'] === 'claude', 'vs: Standardquelle claude');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [['art' => 'typ', 'knoten' => [$sa], 'wert' => 'konzept', 'begruendung' => 'Analyse', 'quelle' => 'analyse']]]);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['neu'] === 1 && wissen_vorschlaege()[2]['quelle'] === 'analyse', 'vs: quelle analyse im Eintrag überschreibt');
    $r = $wz('vorschlaege_lesen', []);
    $l = $ok($r) ? $r[1]['result']['structuredContent'] : null;
    pruefe($l !== null && count($l['vorschlaege']) === 3 && $l['vorschlaege'][0]['status'] === 'offen', 'vs: lesen Standard offen');
    pruefe(!isset($l['vorschlaege'][0]['id']) ? false : preg_match('/^v_[0-9a-f]{12}$/', $l['vorschlaege'][0]['id']) === 1, 'vs: lesen liefert IDs');
    $abg = null;
    foreach (wissen_vorschlaege() as $v) if ($v['art'] === 'tag') $abg = $v['id'];
    wissen_vorschlag_entscheiden($abg, 'ablehnen', 'web');
    $r = $wz('vorschlaege_lesen', ['status' => 'abgelehnt']);
    pruefe($ok($r) && count($r[1]['result']['structuredContent']['vorschlaege']) === 1 && $r[1]['result']['structuredContent']['vorschlaege'][0]['id'] === $abg, 'vs: lesen status abgelehnt');
    $r = $wz('vorschlaege_lesen', ['status' => 'alle']);
    pruefe($ok($r) && count($r[1]['result']['structuredContent']['vorschlaege']) === 3, 'vs: lesen status alle');
    $r = $wz('vorschlaege_lesen', ['status' => 'offen']);
    pruefe($ok($r) && count($r[1]['result']['structuredContent']['vorschlaege']) === 2, 'vs: lesen status offen nach Ablehnung');
    pruefe($fehler($wz('vorschlaege_lesen', ['status' => 'quatsch'])) && $fehler($wz('vorschlaege_lesen', ['x' => 1])), 'vs: lesen ungültiger Status / Argument -> Fehler');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [['art' => 'tag', 'knoten' => [$sc], 'wert' => 'Stadt', 'begruendung' => 'nochmal']]]);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['neu'] === 0 && count($r[1]['result']['structuredContent']['uebersprungen']) === 1, 'vs: Abgelehntes kommt nicht wieder');
    // thematische Ansicht
    $frei = ['frei' => ['positionen' => [$sa => [1, 2]]]];
    wissen_schreibe(wissen_ordner() . '/ansichten.json', wissen_json($frei));
    $r = $wz('thematische_ansicht_setzen', ['positionen' => [$sa => [0.1, 0.2], $sb => [0.5, 0.6], 'unbekannt' => [1, 1]], 'gruppen' => [['name' => 'Eins', 'knoten' => [$sa, $sb]]]]);
    pruefe($ok($r) && $r[1]['result']['structuredContent'] === ['knoten' => 2, 'gruppen' => 1], 'ta: Ansicht gesetzt, unbekannte ID verworfen');
    $an = wissen_ansichten();
    pruefe(isset($an['thematisch']['positionen'][$sa], $an['thematisch']['gruppen'][0]['name']) && $an['thematisch']['gruppen'][0]['name'] === 'Eins', 'ta: thematisch geschrieben');
    pruefe($an['frei'] == ['positionen' => [$sa => [1, 2]]], 'ta: frei unberührt');
    pruefe($fehler($wz('thematische_ansicht_setzen', ['positionen' => [$sa => [0, 0]]])) && $fehler($wz('thematische_ansicht_setzen', ['positionen' => [], 'gruppen' => [], 'frei' => 1]))
        && $fehler($wz('thematische_ansicht_setzen', ['positionen' => [$sa => 'x'], 'gruppen' => []])) && $fehler($wz('thematische_ansicht_setzen', ['positionen' => 'x', 'gruppen' => []])), 'ta: Pflicht, unbekanntes Argument, Form geprüft');
    $an = wissen_ansichten();
    pruefe(count($an['thematisch']['positionen']) === 2, 'ta: Fehler ändern nichts');
    pruefe($fehler($wz('thematische_ansicht_setzen', ['positionen' => [[0.1, 0.2], [0.5, 0.6]], 'gruppen' => []])) && $fehler($wz('thematische_ansicht_setzen', ['positionen' => ['unbekannt' => [1, 1]], 'gruppen' => []]))
        && count(wissen_ansichten()['thematisch']['positionen']) === 2, 'ta: Liste oder nur unbekannte IDs abgelehnt, Ansicht bleibt');
    $r = $wz('thematische_ansicht_setzen', ['positionen' => [$sa => [0.1, 0.2]], 'gruppen' => [['name' => '', 'knoten' => [$sa]]]]);
    pruefe($ok($r) && wissen_ansichten()['thematisch']['gruppen'][0]['name'] === '', 'ta: unbenannte Gruppe ohne Namen');
    $r = $wz('vorschlaege_einreichen', ['vorschlaege' => [['art' => 'tag', 'knoten' => [$sc], 'wert' => 'ein, zwei', 'begruendung' => 'Komma']]]);
    pruefe($ok($r) && $r[1]['result']['structuredContent']['neu'] === 0, 'vs: tag mit Komma übersprungen');

    // (l) Protokoll
    $zeilen = file($daten . '/konnektor.log', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
    pruefe(count($zeilen) === $anfragen, "l: eine Logzeile je Anfrage ($anfragen)");
    $alle = implode("\n", $zeilen);
    pruefe(strpos($alle, $TOKEN) === false && strpos($alle, hash('sha256', $TOKEN)) === false && stripos($alle, 'bearer') === false, 'l: Log ohne Schlüssel und Authorization');
    $z0 = json_decode($zeilen[0], true);
    pruefe(isset($z0['zeit'], $z0['status'], $z0['methode'], $z0['werkzeug'], $z0['ip'], $z0['ua']) && $z0['status'] === 401 && $z0['ip'] === '127.0.0.1', 'l: Felder zeit,status,methode,werkzeug,ip,ua');
    $werkzeuge = array_column(array_map(function ($z) { return json_decode($z, true); }, $zeilen), 'werkzeug');
    pruefe(in_array('wissen_ueberblick', $werkzeuge, true) && in_array('gibt_es_nicht', $werkzeuge, true), 'l: werkzeug wird protokolliert');
    pruefe(substr(sprintf('%o', fileperms($daten . '/konnektor.log')), -3) === '600' || DIRECTORY_SEPARATOR === '\\', 'l: Log 0600');
} finally {
    proc_terminate($server['proc']);
}

// (m) Rate-Limit mit Testschaltern WISSEN_RATE=5 (angemeldet) und WISSEN_RATE_ANON=3; 12 Anfragen, damit auch ein Minutenwechsel mindestens eine 429 übrig lässt
$wurzel2 = tmp_ordner('doc2');
$daten2 = tmp_ordner('daten2');
docroot_bauen($wurzel2);
file_put_contents($daten2 . '/konnektor_schluessel.txt', hash('sha256', $TOKEN) . "\n");
$server2 = server_starten($wurzel2, ['WISSEN_ORDNER' => $daten2, 'WISSEN_RATE' => '5', 'WISSEN_RATE_ANON' => '3']);
$u2 = $server2['url'] . '/dienst/wissen/mcp.php';
$ping = json_encode(['jsonrpc' => '2.0', 'id' => 1, 'method' => 'ping']);
try {
    // Fremde mit falschem Schlüssel erschöpfen nur das anonyme Kontingent
    $anon = [];
    for ($i = 0; $i < 12; $i++) $anon[] = frage('POST', $u2, ['Content-Type: application/json', 'Authorization: Bearer falsch'], $ping)[0];
    pruefe($anon[0] === 401 && in_array(429, $anon, true), 'm: anonyme Anfragen -> 401, dann 429 (' . implode(',', $anon) . ')');
    $r = frage('POST', $u2, ['Content-Type: application/json', 'Authorization: Bearer ' . $TOKEN], $ping);
    pruefe($r[0] === 200, 'm: richtiger Schlüssel trotz erschöpftem anonymem Kontingent 200');

    $codes = [$r[0]];
    for ($i = 1; $i < 12; $i++) $codes[] = frage('POST', $u2, ['Content-Type: application/json', 'Authorization: Bearer ' . $TOKEN], $ping)[0];
    pruefe(in_array(429, $codes, true) && $codes[0] === 200, 'm: angemeldetes Limit liefert 429 (' . implode(',', $codes) . ')');
    $z = array_map(function ($l) { return json_decode($l, true); }, file($daten2 . '/konnektor.log', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES));
    $n429 = count(array_filter($z, function ($e) { return $e['status'] === 429; }));
    $gesamt = count($anon) + count($codes);
    $erwartet429 = count(array_filter(array_merge($anon, $codes), function ($c) { return $c === 429; }));
    pruefe($n429 >= 1 && $n429 <= 4 && $n429 < $erwartet429 && count($z) === $gesamt - $erwartet429 + $n429, "m: höchstens eine 429-Zeile je Minute und Art ($n429 von $erwartet429)");
} finally {
    proc_terminate($server2['proc']);
}

// (n) Rotation des Protokolls (WISSEN_LOG_MAX=1500) und leere Sammlung ohne knoten/ und index.json
$wurzel3 = tmp_ordner('doc3');
$daten3 = tmp_ordner('daten3');
docroot_bauen($wurzel3);
file_put_contents($daten3 . '/konnektor_schluessel.txt', hash('sha256', $TOKEN) . "\n");
$server3 = server_starten($wurzel3, ['WISSEN_ORDNER' => $daten3, 'WISSEN_LOG_MAX' => '1500']);
$u3 = $server3['url'] . '/dienst/wissen/mcp.php';
try {
    $r = frage('POST', $u3, ['Content-Type: application/json', 'Authorization: Bearer ' . $TOKEN],
        json_encode(['jsonrpc' => '2.0', 'id' => 1, 'method' => 'tools/call', 'params' => ['name' => 'wissen_ueberblick', 'arguments' => new stdClass]]));
    pruefe($r[0] === 200 && $r[1]['result']['structuredContent'] === ['anzahl' => 0, 'knoten' => []], 'n: Datenordner nur mit Schlüsseldatei -> anzahl 0');
    for ($i = 0; $i < 30; $i++) frage('POST', $u3, ['Content-Type: application/json', 'Authorization: Bearer ' . $TOKEN], $ping);
    clearstatcache();
    pruefe(is_file($daten3 . '/konnektor.log.1') && filesize($daten3 . '/konnektor.log.1') > 1500, 'n: Protokoll rotiert zu konnektor.log.1');
    pruefe(filesize($daten3 . '/konnektor.log') < 1500 + 400, 'n: aktuelles Protokoll bleibt klein (' . filesize($daten3 . '/konnektor.log') . ' Byte)');
} finally {
    proc_terminate($server3['proc']);
}

foreach ([$server['log'], $server2['log'], $server3['log']] as $l) @unlink($l);
foreach ([$wurzel, $daten, $wurzel2, $daten2, $wurzel3, $daten3] as $d) loeschen($d);
ende();
