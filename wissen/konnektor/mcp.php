<?php
// MCP-Endpunkt (Streamable HTTP, zustandslos, JSON-Antworten) für das Wissensmanagement, Fassung Stufe 0.
// Bearer-Schlüssel gegen SHA-256 in ~/wissen/konnektor_schluessel.txt, Origin-Prüfung, Ratenbegrenzung, Protokoll.
// Weitere Werkzeuge: Eintrag in $WERKZEUGE plus Funktion mcp_<name>(array $args): array. Läuft ab PHP 7.4.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0

// Nie Fehlertexte (Pfade!) an Aufrufer ausgeben.
ini_set('display_errors', '0');
ini_set('log_errors', '1');
error_reporting(E_ALL);

require_once __DIR__ . '/wissen_lib.php';

const MCP_MAX_KOERPER = 1048576;
const MCP_VERSIONEN = ['2025-11-25', '2025-06-18', '2025-03-26'];
const MCP_ORIGINS = ['https://claude.ai', 'https://claude.com'];

$WERKZEUGE = [
    'wissen_ueberblick' => [
        'beschreibung' => 'Überblick über alle Knoten der Wissenssammlung von Reinhard König (Ideen, Konzepte, Quellen, Techniken, Algorithmen, Arbeitspapiere, Anträge): '
            . 'je Knoten ID, Titel, Typ, Status, Tags und die IDs der verbundenen Knoten. Zu Beginn eines Gesprächs aufrufen, um bestehende Knoten zu kennen und '
            . 'mögliche Verbindungen zu einer neuen Idee zu finden. Optional nach Typ oder Tag filtern.',
        'schema' => [
            'type' => 'object',
            'properties' => [
                'typ' => ['type' => 'string', 'enum' => WISSEN_TYPEN],
                'tag' => ['type' => 'string'],
            ],
            'additionalProperties' => false,
        ],
        'aufruf' => 'mcp_wissen_ueberblick',
    ],
];

function mcp_wissen_ueberblick(array $args): array {
    foreach ($args as $k => $v) {
        if ($k !== 'typ' && $k !== 'tag') throw new WissenFehler(400, 'Unbekanntes Argument: ' . mb_substr((string)$k, 0, 40));
    }
    $typ = isset($args['typ']) ? $args['typ'] : null;
    $tag = isset($args['tag']) ? $args['tag'] : null;
    if ($typ !== null && (!is_string($typ) || !in_array($typ, WISSEN_TYPEN, true))) throw new WissenFehler(400, 'Ungültiger Typ');
    if ($tag !== null && !is_string($tag)) throw new WissenFehler(400, 'tag muss Text sein');
    $aus = [];
    foreach (wissen_index() as $e) {
        if (!is_array($e) || !isset($e['id'])) continue;   // handbearbeiteter Index: fehlende Felder abfangen
        $f = function ($k, $std) use ($e) { return isset($e[$k]) ? $e[$k] : $std; };
        $eintrag = ['id' => $e['id'], 'titel' => $f('titel', $e['id']), 'typ' => $f('typ', 'idee'), 'status' => $f('status', 'keim'),
            'tags' => is_array($f('tags', [])) ? array_values($f('tags', [])) : [],
            'verbindungen' => is_array($f('verbindungen', [])) ? array_values($f('verbindungen', [])) : []];
        if ($typ !== null && $eintrag['typ'] !== $typ) continue;
        if ($tag !== null && !in_array($tag, $eintrag['tags'], true)) continue;
        $aus[] = $eintrag;
    }
    return ['anzahl' => count($aus), 'knoten' => $aus];
}

// ---------------------------------------------------------------------------

function mcp_json($wert) {
    $s = json_encode($wert, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE | JSON_PARTIAL_OUTPUT_ON_ERROR);
    return $s === false ? '{}' : $s;
}

$MCP_LOG = ['werkzeug' => '', 'stumm' => false];

function mcp_zahl_env($name, $std) {
    $w = getenv($name);
    return ($w !== false && ctype_digit($w) && (int)$w > 0) ? (int)$w : $std;
}

function mcp_protokoll($status) {
    global $MCP_LOG;
    if ($MCP_LOG['stumm']) return;   // höchstens eine 429-Zeile je Minute
    try {
        $ip = isset($_SERVER['HTTP_CF_CONNECTING_IP']) ? $_SERVER['HTTP_CF_CONNECTING_IP'] : (isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '');
        $zeile = mcp_json([
            'zeit' => wissen_jetzt('Y-m-d\TH:i:s'), 'status' => $status,
            'methode' => isset($_SERVER['REQUEST_METHOD']) ? mb_substr((string)$_SERVER['REQUEST_METHOD'], 0, 10) : '',
            'werkzeug' => mb_substr((string)$MCP_LOG['werkzeug'], 0, 80),
            'ip' => mb_substr((string)$ip, 0, 64),
            'ua' => mb_substr(isset($_SERVER['HTTP_USER_AGENT']) ? (string)$_SERVER['HTTP_USER_AGENT'] : '', 0, 200),
        ]) . "\n";
        $p = wissen_ordner() . '/konnektor.log';
        // Rotation: über der Grenze wird das Protokoll zu konnektor.log.1 (das alte .1 entfällt).
        clearstatcache();
        if (is_file($p) && (int)@filesize($p) > mcp_zahl_env('WISSEN_LOG_MAX', 5242880)) {
            @unlink($p . '.1');
            @rename($p, $p . '.1');
        }
        $neu = !file_exists($p);
        @file_put_contents($p, $zeile, FILE_APPEND | LOCK_EX);
        if ($neu) @chmod($p, 0600);
    } catch (Throwable $e) {
        // Protokollfehler dürfen die Antwort nicht verhindern.
    }
}

// Sendet die Antwort und beendet. $koerper: Array (JSON) oder null (leer).
function mcp_ende($status, $koerper = null, array $kopf = []) {
    http_response_code($status);
    header('Cache-Control: no-store');
    header('X-Robots-Tag: noindex, nofollow');
    header('X-Content-Type-Options: nosniff');
    foreach ($kopf as $z) header($z);
    mcp_protokoll($status);
    if ($koerper !== null) {
        header('Content-Type: application/json; charset=utf-8');
        echo mcp_json($koerper);
    }
    exit;
}

function mcp_fehler($status, $code, $text, $id = null) {
    mcp_ende($status, ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => $code, 'message' => $text]]);
}

// Zählt eine Anfrage in der laufenden Minute. $art: 'auth' (Grenze WISSEN_RATE, 120) oder 'anon' (WISSEN_RATE_ANON, 60).
// Anfragen über der Grenze zählen nicht weiter. Die erste 429-Zeile je Minute wird protokolliert, weitere nicht.
function mcp_rate_ok($art) {
    global $MCP_LOG;
    $grenze = $art === 'auth' ? mcp_zahl_env('WISSEN_RATE', 120) : mcp_zahl_env('WISSEN_RATE_ANON', 60);
    $p = wissen_ordner() . '/.rate';
    $h = @fopen($p, 'c+');
    if (!$h) throw new RuntimeException('Zähler nicht lesbar');
    try {
        if (!flock($h, LOCK_EX)) throw new RuntimeException('Zähler gesperrt');
        $minute = wissen_jetzt('Y-m-d\TH:i');
        $z = json_decode((string)stream_get_contents($h), true);
        if (!is_array($z) || !isset($z['m']) || $z['m'] !== $minute) $z = ['m' => $minute, 'auth' => 0, 'anon' => 0, 'l429' => false];
        $n = isset($z[$art]) && is_int($z[$art]) ? $z[$art] : 0;
        $ok = $n < $grenze;
        if ($ok) $z[$art] = $n + 1;
        elseif (!empty($z['l429'])) $MCP_LOG['stumm'] = true;
        else $z['l429'] = true;
        ftruncate($h, 0);
        rewind($h);
        fwrite($h, json_encode($z));
        fflush($h);
        flock($h, LOCK_UN);
    } finally {
        fclose($h);
    }
    @chmod($p, 0600);
    return $ok;
}

function mcp_schluessel_ok() {
    $h = '';
    if (!empty($_SERVER['HTTP_AUTHORIZATION'])) $h = (string)$_SERVER['HTTP_AUTHORIZATION'];
    elseif (!empty($_SERVER['REDIRECT_HTTP_AUTHORIZATION'])) $h = (string)$_SERVER['REDIRECT_HTTP_AUTHORIZATION'];
    if (!preg_match('/^Bearer[ \t]+(\S+)[ \t]*$/i', $h, $m)) return false;
    $p = wissen_ordner() . '/konnektor_schluessel.txt';
    $gespeichert = is_file($p) ? strtolower(trim((string)@file_get_contents($p))) : '';
    if (!preg_match('/^[0-9a-f]{64}$/', $gespeichert)) return false;
    return hash_equals($gespeichert, hash('sha256', $m[1]));
}

function mcp_antwort($id, $ergebnis) {
    return ['jsonrpc' => '2.0', 'id' => $id, 'result' => $ergebnis];
}

function mcp_methode(array $nachricht) {
    global $WERKZEUGE, $MCP_LOG;
    $id = $nachricht['id'];
    $methode = $nachricht['method'];
    $params = isset($nachricht['params']) && is_array($nachricht['params']) ? $nachricht['params'] : [];
    if ($methode === 'initialize') {
        $v = isset($params['protocolVersion']) && is_string($params['protocolVersion']) ? $params['protocolVersion'] : '';
        return mcp_antwort($id, [
            'protocolVersion' => in_array($v, MCP_VERSIONEN, true) ? $v : '2025-06-18',
            'capabilities' => ['tools' => new stdClass],
            'serverInfo' => ['name' => 'wissen', 'version' => '0.1'],
            'instructions' => 'Wissensmanagement von Reinhard König. Die Sammlung besteht aus Knoten (Ideen, Konzepte, Quellen, Techniken, '
                . 'Algorithmen, Arbeitspapiere, Anträge), die miteinander verbunden sind. Rufe zuerst wissen_ueberblick auf, '
                . 'um die vorhandenen Knoten zu kennen.',
        ]);
    }
    if ($methode === 'ping') return mcp_antwort($id, new stdClass);
    if ($methode === 'tools/list') {
        $liste = [];
        foreach ($WERKZEUGE as $name => $w) $liste[] = ['name' => $name, 'description' => $w['beschreibung'], 'inputSchema' => $w['schema']];
        return mcp_antwort($id, ['tools' => $liste]);
    }
    if ($methode === 'tools/call') {
        $name = isset($params['name']) && is_string($params['name']) ? $params['name'] : '';
        $MCP_LOG['werkzeug'] = $name;
        if ($name === '' || !isset($WERKZEUGE[$name])) return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32602, 'message' => 'Unbekanntes Werkzeug']];
        $args = isset($params['arguments']) ? $params['arguments'] : [];
        if (!is_array($args)) return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32602, 'message' => 'arguments muss ein Objekt sein']];
        try {
            $ergebnis = call_user_func($WERKZEUGE[$name]['aufruf'], $args);
            return mcp_antwort($id, ['content' => [['type' => 'text', 'text' => mcp_json($ergebnis)]], 'structuredContent' => $ergebnis]);
        } catch (WissenFehler $e) {
            $text = $e->getMessage();
        } catch (Throwable $e) {
            $text = 'Interner Fehler im Werkzeug';
        }
        return mcp_antwort($id, ['content' => [['type' => 'text', 'text' => $text]], 'isError' => true]);
    }
    return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32601, 'message' => 'Methode nicht gefunden']];
}

function mcp_haupt() {
    if (!isset($_SERVER['REQUEST_METHOD'])) exit;
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') mcp_ende(405, null, ['Allow: POST']);
    if (isset($_SERVER['HTTP_ORIGIN']) && !in_array($_SERVER['HTTP_ORIGIN'], MCP_ORIGINS, true)) mcp_ende(403);
    if (!mcp_schluessel_ok()) {
        if (!mcp_rate_ok('anon')) mcp_ende(429, null, ['Retry-After: 60']);
        mcp_ende(401, null, ['WWW-Authenticate: Bearer']);
    }
    if (!mcp_rate_ok('auth')) mcp_ende(429, null, ['Retry-After: 60']);
    if (isset($_SERVER['CONTENT_LENGTH']) && (int)$_SERVER['CONTENT_LENGTH'] > MCP_MAX_KOERPER) mcp_fehler(413, -32600, 'Anfrage zu groß');
    $roh = (string)file_get_contents('php://input', false, null, 0, MCP_MAX_KOERPER + 1);
    if (strlen($roh) > MCP_MAX_KOERPER) mcp_fehler(413, -32600, 'Anfrage zu groß');
    $obj = json_decode($roh, false);
    if ($obj === null && json_last_error() !== JSON_ERROR_NONE) mcp_fehler(400, -32700, 'Kein gültiges JSON');
    if (!is_object($obj)) mcp_fehler(400, -32600, 'Erwartet wird ein einzelnes JSON-RPC-Objekt');
    $n = json_decode($roh, true);
    if (!is_array($n) || !isset($n['method']) || !is_string($n['method'])) mcp_fehler(400, -32600, 'Ungültige Anfrage');
    if (isset($n['params']) && !is_array($n['params'])) mcp_fehler(400, -32600, 'params muss ein Objekt sein');
    if (!array_key_exists('id', $n)) mcp_ende(202);   // Benachrichtigung
    if (!is_int($n['id']) && !is_string($n['id'])) mcp_fehler(400, -32600, 'Ungültige id');
    mcp_ende(200, mcp_methode($n));
}

try {
    mcp_haupt();
} catch (Throwable $e) {
    // Nie Ausnahmetexte oder Pfade ausgeben.
    mcp_fehler(500, -32603, 'Interner Fehler');
}
