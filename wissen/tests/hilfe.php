<?php
// Testhilfe für die PHP-Tests von wissen/: pruefe(), ende(), server_starten(), frage().
// Aufruf in Tests: require __DIR__ . '/hilfe.php';  (PHP: Umgebungsvariable WISSEN_PHP, sonst PHP_BINARY)
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0

$GLOBALS['wissen_fehler'] = 0;

function pruefe($ok, $was) {
    echo ($ok ? 'ok    ' : 'FEHLER ') . $was . "\n";
    if (!$ok) $GLOBALS['wissen_fehler']++;
}

function ende() {
    $n = $GLOBALS['wissen_fehler'];
    echo $n ? "$n FEHLER\n" : "ALLES OK\n";
    exit($n ? 1 : 0);
}

// Startet php -S auf einem freien Port. $env wird zur Umgebung hinzugefügt. Rückgabe: ['url', 'proc', 'log'].
function server_starten($docroot, $env = []) {
    $php = getenv('WISSEN_PHP') ?: PHP_BINARY;
    $log = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'wissen_server_' . bin2hex(random_bytes(4)) . '.log';
    $umgebung = array_merge(getenv(), $env);
    for ($versuch = 0; $versuch < 5; $versuch++) {
        $port = 18000 + random_int(0, 999);
        if (@fsockopen('127.0.0.1', $port)) continue;
        $proc = proc_open([$php, '-S', "127.0.0.1:$port", '-t', $docroot],
            [1 => ['file', $log, 'w'], 2 => ['file', $log, 'a']], $pipes, null, $umgebung);
        for ($i = 0; $i < 50; $i++) { if (@fsockopen('127.0.0.1', $port)) return ['url' => "http://127.0.0.1:$port", 'proc' => $proc, 'log' => $log]; usleep(100000); }
        proc_terminate($proc);
    }
    throw new RuntimeException('Server startet nicht, siehe ' . $log);
}

// HTTP-Anfrage. $kopf: Liste von Zeilen "Name: Wert". Rückgabe: [code, json, roh, kopfzeilen]
function frage($methode, $url, $kopf = [], $koerper = null) {
    $zeilen = implode("\r\n", $kopf) . ($kopf ? "\r\n" : '');
    $ctx = stream_context_create(['http' => ['method' => $methode, 'header' => $zeilen,
        'content' => $koerper === null ? '' : $koerper, 'ignore_errors' => true, 'timeout' => 10]]);
    $roh = @file_get_contents($url, false, $ctx);
    $antwort = isset($http_response_header) ? $http_response_header : [];
    $code = 0;
    foreach ($antwort as $z) if (preg_match('#^HTTP/\S+ (\d+)#', $z, $m)) $code = (int)$m[1];
    return [$code, json_decode((string)$roh, true), (string)$roh, $antwort];
}
