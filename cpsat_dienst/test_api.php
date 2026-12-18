<?php
// Test für api.php auf dem Server (braucht ~/cpsat_dienst mit venv und cpsat.py sowie eine Aufgabe):
//   /opt/alt/php85/usr/bin/php test_api.php <aufgabe.jsonl> [<hausaufgabe.jsonl>]
// Baut einen Docroot im Temp-Ordner, verlinkt venv und cpsat.py, startet den eingebauten Server (php -S) und prüft die Schnittstelle.
// Ändert nichts außerhalb des Temp-Ordners.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026 · CC BY 4.0

$aufgabe = json_decode(trim(file($argv[1])[0]), true);
$home = posix_getpwuid(posix_geteuid())['dir'] . '/cpsat_dienst';
$basis = sys_get_temp_dir() . '/cpsat_test_' . bin2hex(random_bytes(4));
mkdir($basis . '/docroot/dienst/cpsat', 0777, true); mkdir($basis . '/daten');
copy(__DIR__ . '/api.php', $basis . '/docroot/dienst/cpsat/api.php');
symlink($home . '/venv', $basis . '/daten/venv'); symlink(getenv('CPSAT_PY') ?: $home . '/cpsat.py', $basis . '/daten/cpsat.py');   // CPSAT_PY: neue Fassung vor dem Tausch prüfen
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
$kaputt = $aufgabe; $kaputt['umriss'] = [[0, 0], [1]]; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'umriss', "Umriss mit kaputtem Punkt → 400 umriss ($c)");
$kaputt = $aufgabe; $kaputt['fassade_m'] = 9; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'fassade_m', "Fassade 9 m → 400 fassade_m ($c)");
$kaputt = $aufgabe; $kaputt['aussenlage'] = 2; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'aussenlage', "Außenlage 2 → 400 aussenlage ($c)");
$kaputt = $aufgabe; $kaputt['gene'][0]['mb'] = 'x'; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($kaputt)); pruefe($c === 400 && $d['feld'] === 'gen', "Gen mit mb als Text → 400 gen ($c)");
touch($basis . '/daten/AUS'); list($c, $d) = frage('POST', "$url?aktion=start", json_encode($aufgabe)); pruefe($c === 503, "Notschalter → 503 ($c)"); unlink($basis . '/daten/AUS');

$t0 = microtime(true);
list($c, $d) = frage('POST', "$url?aktion=start", json_encode($aufgabe)); pruefe($c === 202 && preg_match('/^[0-9a-f]{20}$/', $d['id']), "Start → 202 mit id ($c, Budget " . (isset($d['budget_s']) ? $d['budget_s'] : '?') . ' s)');
pruefe(microtime(true) - $t0 < 3, 'Antwort sofort, Rechnung im Hintergrund (' . round(microtime(true) - $t0, 2) . ' s)');
$id = isset($d['id']) ? $d['id'] : '';
do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
pruefe($c === 200 && $d['status'] === 'fertig', 'Status fertig nach ' . round(microtime(true) - $t0) . ' s (' . json_encode($d['status']) . ', ' . (isset($d['ergebnis']) ? $d['ergebnis'] : '') . ')');
pruefe(isset($d['rechtecke']) && count($d['rechtecke']) > 0, 'Rechtecke zurück (' . (isset($d['rechtecke']) ? count($d['rechtecke']) : 0) . ')');
// B3c (10.12.2026): mit fassade_m rechnet der Dienst mit --fassade, wenn die Aufgabe Umriss und Fassade hat
if (!empty($aufgabe['umriss']) && !empty($aufgabe['fassade'])) {
    $mitF = $aufgabe; $mitF['fassade_m'] = 0.9; $t0 = microtime(true);
    list($c, $d) = frage('POST', "$url?aktion=start", json_encode($mitF)); $id = isset($d['id']) ? $d['id'] : '';
    pruefe($c === 202, "Start mit Fassade → 202 ($c)");
    pruefe(trim((string)@file_get_contents($basis . "/daten/auftraege/$id/optionen")) === '--fassade 0.90', 'Option --fassade 0.90 gesetzt');
    pruefe(strpos((string)@file_get_contents($basis . "/daten/auftraege/$id/aufgabe.jsonl"), 'fassade_m') === false, 'fassade_m nicht in der Aufgabe');
    do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
    pruefe($c === 200 && $d['status'] === 'fertig', 'mit Fassade fertig nach ' . round(microtime(true) - $t0) . ' s (' . (isset($d['ergebnis']) ? $d['ergebnis'] : '') . ')');
    // Regeln n (17.12.2026): aussenlage → --aussenlage hinter --fassade, mb je Gen bleibt in der Aufgabe
    $mitA = $mitF; $mitA['aussenlage'] = 0.8; $mitA['gene'][0]['mb'] = 1.0; $t0 = microtime(true);
    list($c, $d) = frage('POST', "$url?aktion=start", json_encode($mitA)); $id = isset($d['id']) ? $d['id'] : '';
    pruefe($c === 202, "Start mit Außenlage → 202 ($c)");
    pruefe(trim((string)@file_get_contents($basis . "/daten/auftraege/$id/optionen")) === '--fassade 0.90 --aussenlage 0.80', 'Optionen --fassade 0.90 --aussenlage 0.80 gesetzt');
    $ag = json_decode(trim((string)@file_get_contents($basis . "/daten/auftraege/$id/aufgabe.jsonl")), true);
    pruefe(is_array($ag) && !isset($ag['aussenlage']) && isset($ag['gene'][0]['mb']) && $ag['gene'][0]['mb'] == 1.0, 'aussenlage nicht in der Aufgabe, mb am Gen');
    do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
    pruefe($c === 200 && $d['status'] === 'fertig', 'mit Außenlage fertig nach ' . round(microtime(true) - $t0) . ' s (' . (isset($d['ergebnis']) ? $d['ergebnis'] : '') . ')');
    // Regeln n2 (18.12.2026): ohne Fassade, Außenlage und n2 bleiben in der Aufgabe (cpsat.py liest sie dort), keine Optionen
    $n2 = $aufgabe; $n2['aussenlage'] = 0.8; $n2['n2'] = true; $t0 = microtime(true);
    list($c, $d) = frage('POST', "$url?aktion=start", json_encode($n2)); $id = isset($d['id']) ? $d['id'] : '';
    pruefe($c === 202, "Start n2 ohne Fassade → 202 ($c)");
    pruefe(!is_file($basis . "/daten/auftraege/$id/optionen"), 'n2 ohne Fassade: keine Optionen');
    $ag = json_decode(trim((string)@file_get_contents($basis . "/daten/auftraege/$id/aufgabe.jsonl")), true);
    pruefe(is_array($ag) && !empty($ag['n2']) && isset($ag['aussenlage']) && $ag['aussenlage'] == 0.8, 'n2 und aussenlage in der Aufgabe');
    do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
    pruefe($c === 200 && $d['status'] === 'fertig', 'n2 fertig nach ' . round(microtime(true) - $t0) . ' s');
}
// Haus (15.12.2026): zweites Argument eine Hausaufgabe (KREMLAS hausAufgabe) mit treppen, og und kopplung
if (isset($argv[2])) {
    $haus = json_decode(trim(file($argv[2])[0]), true);
    $k = $haus; $k['kopplung'] = [[999, 0]]; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($k)); pruefe($c === 400 && $d['feld'] === 'kopplung', "Kopplung mit fremdem Gen → 400 kopplung ($c)");
    $k = $haus; $k['treppen'][0]['kante'] = 'z9'; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($k)); pruefe($c === 400 && $d['feld'] === 'treppe', "Treppe mit falscher Kante → 400 treppe ($c)");
    $k = $haus; $k['og']['raeume'] = []; list($c, $d) = frage('POST', "$url?aktion=start", json_encode($k)); pruefe($c === 400 && $d['feld'] === 'og.raeume', "OG ohne Räume → 400 og.raeume ($c)");
    $t0 = microtime(true);
    list($c, $d) = frage('POST', "$url?aktion=start", json_encode($haus)); $id = isset($d['id']) ? $d['id'] : '';
    pruefe($c === 202, "Haus → 202 ($c, Budget " . (isset($d['budget_s']) ? $d['budget_s'] : '?') . ' s)');
    $gespeichert = json_decode((string)@file_get_contents($basis . "/daten/auftraege/$id/aufgabe.jsonl"), true);
    pruefe(isset($gespeichert['og'], $gespeichert['kopplung'], $gespeichert['treppen']), 'OG, Kopplung und Treppen in der gespeicherten Aufgabe');
    do { sleep(2); list($c, $d) = frage('GET', "$url?aktion=status&id=$id"); } while ($c === 200 && $d['status'] === 'laeuft' && microtime(true) - $t0 < 340);
    pruefe($c === 200 && $d['status'] === 'fertig', 'Haus fertig nach ' . round(microtime(true) - $t0) . ' s (' . (isset($d['ergebnis']) ? $d['ergebnis'] : '') . ')');
    pruefe(isset($d['og_rechtecke']) && count($d['og_rechtecke']) === count($haus['og']['gene']), 'OG-Rechtecke zurück (' . (isset($d['og_rechtecke']) ? count($d['og_rechtecke']) : 0) . ')');
}

proc_terminate($server);
foreach (glob($basis . '/daten/auftraege/*/*') as $f) unlink($f);
foreach (glob($basis . '/daten/auftraege/*') as $f) rmdir($f);
@rmdir($basis . '/daten/auftraege');
foreach (['venv', 'cpsat.py', 'zaehler.json'] as $f) @unlink($basis . '/daten/' . $f);
@rmdir($basis . '/daten'); @unlink($basis . '/docroot/dienst/cpsat/api.php'); @rmdir($basis . '/docroot/dienst/cpsat'); @rmdir($basis . '/docroot/dienst'); @rmdir($basis . '/docroot'); @unlink($basis . '/server.log'); @rmdir($basis);
echo $fehler ? "$fehler Fehler\n" : "alle Prüfungen bestanden\n";
exit($fehler ? 1 : 0);
