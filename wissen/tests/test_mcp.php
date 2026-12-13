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
    pruefe($r[1]['result']['serverInfo'] === ['name' => 'wissen', 'version' => '0.1'] && strpos($r[1]['result']['instructions'], 'Wissensmanagement von Reinhard König') === 0, 'e: serverInfo und instructions');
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
    file_put_contents($daten . '/index.json', json_encode([['id' => 'ohne_titel'], 'quatsch', ['id' => 'x', 'tags' => 'kein_array']]));
    touch($daten . '/index.json', time() + 5);
    $r = rpc('tools/call', ['name' => 'wissen_ueberblick', 'arguments' => new stdClass]);
    pruefe($r[0] === 200 && is_array($r[1]) && $r[1]['result']['structuredContent']['anzahl'] === 2
        && !preg_match('/Warning|Notice|Fatal|Deprecated|\.php/i', $r[2]), 'index kaputt: saubere JSON-Antwort ohne PHP-Meldung');
    @unlink($daten . '/index.json');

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
