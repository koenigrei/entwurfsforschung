<?php
// Test für api.php auf dem Server (braucht ~/cpsat_dienst mit venv und cpsat.py sowie eine Aufgabe):
//   /opt/alt/php85/usr/bin/php test_api.php <aufgabe.jsonl>
// Baut einen Docroot im Temp-Ordner, verlinkt venv und cpsat.py, startet den eingebauten Server (php -S) und prüft die Schnittstelle.
// Ändert nichts außerhalb des Temp-Ordners.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026 · CC BY 4.0

$aufgabe = json_decode(trim(file($argv[1])[0]), true);
$home = posix_getpwuid(posix_geteuid())['dir'] . '/cpsat_dienst';
$basis = sys_get_temp_dir() . '/cpsat_test_' . bin2hex(random_bytes(4));
mkdir($basis . '/docroot/dienst/cpsat', 0777, true); mkdir($basis . '/daten');
copy(__DIR__ . '/api.php', $basis . '/docroot/dienst/cpsat/api.php');
symlink($home . '/venv', $basis . '/daten/venv'); symlink($home . '/cpsat.py', $basis . '/daten/cpsat.py');
$port = 18000 + random_int(0, 999);
$url = "http://127.0.0.1:$port/dienst/cpsat/api.php";

$fehler = 0;
function pruefe($ok, $was) { global $fehler; echo ($ok ? 'ok    ' : 'FEHLER ') . $was . "\n"; if (!$ok) $fehler++; }
function frage($methode, $url, $koerper = null, $typ = 'application/json') {
    $ctx = stream_context_create(['http' => ['method' => $methode, 'header' => "Content-Type: $typ\r\n", 'content' => $koerper === null ? '' : $koerper, 'ignore_errors' => true, 'timeout' => 10]]);
    $text = @file_get_contents($url, false, $ctx);
    $code = 0;
    foreach (isset($http_response_header) ? $http_response_header : [] as $z) if (preg_match('#^HTTP/\S+ (\d+)#', $z, $m)) $code = (int)$m[1];
    return [$code, json_decode((string)$text, true)];
}

$umgebung = getenv(); $umgebung['CPSAT_ORDNER'] = $basis . '/daten';
$server = proc_open([PHP_BINARY, '-S', "127.0.0.1:$port", '-t', $basis . '/docroot'], [1 => ['file', $basis . '/server.log', 'w'], 2 => ['file', $basis . '/server.log', 'a']], $pipes, null, $umgebung);
usleep(700000);

list($c, $d) = frage('GET', "$url?aktion=status&id=xyz"); pruefe($c === 400, "Status mit falscher id → 400 ($c)");
list($c, $d) = frage('GET', "$url?aktion=status&id=" . str_repeat('a', 20)); pruefe($c === 404, "Status unbekannt → 404 ($c)");
list($c, $d) = frage('GET', "$url?aktion=start"); pruefe($c === 405, "Start mit GET → 405 ($c)");
list($c, $d) = frage('POST', "$url?aktion=start", json_encode($aufgabe), 'text/plain'); pruefe($c === 415, "Start ohne JSON-Typ → 415 ($c)");
list($c, $d) = frage('POST', "$url?aktion=start", str_repeat(' ', 70000)); pruefe($c === 413, "Zu großer Körper → 413 ($c)");
$kaputt = $aufgabe; $kaputt['raeume'] = []; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'raeume', "Ohne Räume → 400 raeume ($c)");
$kaputt = $aufgabe; $kaputt['breite'] = 1e9; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'breite', "Riesiges Feld → 400 breite ($c)");
$kaputt = $aufgabe; $kaputt['paare'][0] = [0, 99]; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400, "Paar außerhalb → 400 ($c)");
$kaputt = $aufgabe; $kaputt['gene'][0]['id'] = 'x; rm -rf ~'; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400, "Text statt Zahl → 400 ($c)");
touch($basis . '/daten/AUS'); list($c, $d) = frage('POST', "$url?aktion=start", json_encode($aufgabe)); pruefe($c === 503, "Notschalter → 503 ($c)"); unlink($basis . '/daten/AUS');

$t0 = microtime(true);
list($c, $d) = frage('POST', "$url?aktion=start", json_encode($aufgabe)); pruefe($c === 202 && preg_match('/^[0-9a-f]{20}$/', $d['id']), "Start → 202 mit id ($c, Budget " . (isset($d['budget_s']) ? $d['budget_s'] : '?') . ' s)');
pruefe(microtime(true) - $t0 < 3, 'Antwort sofort, Rechnung im Hintergrund (' . round(microtime(true) - $t0, 2) . ' s)');
$id = isset($d['id']) ? $d['id'] : '';
do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
pruefe($c === 200 && $d['status'] === 'fertig', 'Status fertig nach ' . round(microtime(true) - $t0) . ' s (' . json_encode($d['status']) . ', ' . (isset($d['ergebnis']) ? $d['ergebnis'] : '') . ')');
pruefe(isset($d['rechtecke']) && count($d['rechtecke']) > 0, 'Rechtecke zurück (' . (isset($d['rechtecke']) ? count($d['rechtecke']) : 0) . ')');

proc_terminate($server);
foreach (glob($basis . '/daten/auftraege/*/*') as $f) unlink($f);
foreach (glob($basis . '/daten/auftraege/*') as $f) rmdir($f);
@rmdir($basis . '/daten/auftraege');
foreach (['venv', 'cpsat.py', 'zaehler.json'] as $f) @unlink($basis . '/daten/' . $f);
@rmdir($basis . '/daten'); @unlink($basis . '/docroot/dienst/cpsat/api.php'); @rmdir($basis . '/docroot/dienst/cpsat'); @rmdir($basis . '/docroot/dienst'); @rmdir($basis . '/docroot'); @unlink($basis . '/server.log'); @rmdir($basis);
echo $fehler ? "$fehler Fehler\n" : "alle Prüfungen bestanden\n";
exit($fehler ? 1 : 0);
