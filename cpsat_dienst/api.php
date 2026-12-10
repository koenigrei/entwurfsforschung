<?php
// CP-SAT-Dienst für KREMLAS (Grundrissstudie, Versuch): rechnet zu einer Wohnungsaufgabe eine exakte Anordnung mit OR-Tools CP-SAT,
// während der Browser selbst weitersucht. Freigabe Reinhard 6.12.2026: öffentlich erreichbar zum Testen; wird gelöscht, wenn wir ihn
// nicht mehr brauchen, sonst in einen geschützten Bereich verlegt.
//
// Online: dienst/cpsat/api.php. Alles andere außerhalb des Web im Home des Kontos, ~/cpsat_dienst/:
//   cpsat.py              Löser (Planungsgrundlagen Grundrisse/testfeld/kandidaten/cpsat.py)
//   venv/                 Python 3.11 mit ortools 9.15
//   auftraege/<id>/       aufgabe.jsonl, loesung.jsonl, start (Zeitstempel); nach 2 h gelöscht
//   zaehler.json          Starts je Absender (nur SHA-256 aus IP und Tagessalz), letzte Stunde
//   AUS                   gibt es diese Datei, nimmt der Dienst nichts an (Notschalter)
//   testschluessel        Schlüssel für Messungen (Kopf X-Test-Schluessel): ohne Grenze je Stunde, Grenze „zugleich“ bleibt (7.12.2026)
//
// POST api.php?aktion=start   Körper JSON = Aufgabe (Format von cpsat.py)  → 202 {"id": "…", "budget_s": n}
// GET  api.php?aktion=status&id=<id>                                         → {"status": "laeuft"|"fertig"|"fehler"|"abgebrochen", …}
// GET/POST api.php?aktion=abbrechen&id=<id>                                  → {"status": "abgebrochen"|"fertig"|…} (7.12.2026: die App
//      bricht ab, wenn sie die Lösung nicht mehr braucht, damit verwaiste Rechnungen den Kern nicht belegen)
// Grenzen: höchstens 64 KB je Aufgabe, 24 Räume, 2 Rechnungen zugleich, 20 Starts je Absender und Stunde, 320 s je Rechnung,
// 300 gespeicherte Aufträge insgesamt.
//
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026, B3c 10.12.2026 · CC BY 4.0
// Bewusst ohne neuere Sprachmittel, damit es ab PHP 7.4 läuft.

const MAX_KOERPER = 65536;
const MAX_RAEUME = 24;
const MAX_ZUGLEICH = 2;
const MAX_JE_STUNDE = 20;
const LAUFZEIT = 320;          // Sekunden, danach wird die Rechnung beendet (Budget von cpsat.py höchstens 300 s)
const AUFBEWAHREN = 7200;      // Sekunden
const MAX_AUFTRAEGE = 300;     // gespeicherte Aufträge insgesamt (Dateien auf dem Webspace begrenzt), sonst 503

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');

function antwort($code, $daten) {
    http_response_code($code);
    echo json_encode($daten, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

// CPSAT_ORDNER nur für test_api.php (php -S im Temp-Ordner), auf dem Server nicht gesetzt
function ordner() {
    $test = getenv('CPSAT_ORDNER');
    if ($test) return $test;
    if (!function_exists('posix_getpwuid')) antwort(500, ['fehler' => 'posix fehlt']);
    $pw = posix_getpwuid(posix_geteuid());
    if (!$pw || empty($pw['dir'])) antwort(500, ['fehler' => 'home']);
    return $pw['dir'] . '/cpsat_dienst';
}

function zahl_ok($v, $min, $max) { return (is_int($v) || is_float($v)) && is_finite((float)$v) && $v >= $min && $v <= $max; }
function rechteck_ok($q, $max) {
    if (!is_array($q)) return false;
    foreach (['x1', 'y1', 'x2', 'y2'] as $k) if (!isset($q[$k]) || !zahl_ok($q[$k], -$max, 2 * $max)) return false;
    return true;
}
function liste_ok($l, $n) { if (!is_array($l) || count($l) > $n) return false; return $l === [] || array_keys($l) === range(0, count($l) - 1); }

// Nur die Felder, die cpsat.py liest, jedes geprüft; alles andere fällt weg
function aufgabe_pruefen($a) {
    if (!is_array($a)) return 'kein Objekt';
    if (!isset($a['px_m']) || !zahl_ok($a['px_m'], 1, 2000)) return 'px_m';
    foreach (['breite', 'hoehe'] as $k) if (!isset($a[$k]) || !zahl_ok($a[$k], 10, 600)) return $k;
    $m = 600.0;
    foreach (['wand', 'tuer'] as $k) if (!isset($a[$k]) || !zahl_ok($a[$k], 0, $m)) return $k;
    if (!isset($a['raeume']) || !liste_ok($a['raeume'], MAX_RAEUME) || count($a['raeume']) < 1) return 'raeume';
    $nr = count($a['raeume']); $raeume = [];
    foreach ($a['raeume'] as $r) {
        if (!is_array($r) || !isset($r['a'], $r['mb']) || !zahl_ok($r['a'], 0, 500) || !zahl_ok($r['mb'], 0, 50)) return 'raum';
        $raeume[] = ['a' => $r['a'], 'mb' => $r['mb'], 'fest' => !empty($r['fest']), 'fassade' => !empty($r['fassade']), 'aussen' => !empty($r['aussen'])];
    }
    $paare = [];
    if (!isset($a['paare']) || !liste_ok($a['paare'], 4 * MAX_RAEUME)) return 'paare';
    foreach ($a['paare'] as $p) {
        if (!liste_ok($p, 2) || count($p) !== 2 || !is_int($p[0]) || !is_int($p[1]) || $p[0] < -1 || $p[1] < -1 || $p[0] >= $nr || $p[1] >= $nr) return 'paar';
        $paare[] = [$p[0], $p[1]];
    }
    $gene = [];
    if (!isset($a['gene']) || !liste_ok($a['gene'], 4 * MAX_RAEUME)) return 'gene';
    foreach ($a['gene'] as $g) {
        if (!is_array($g) || !isset($g['id'], $g['r']) || !is_int($g['id']) || !is_int($g['r']) || $g['id'] < 0 || $g['id'] > 999 || $g['r'] < 0 || $g['r'] >= $nr) return 'gen';
        $e = ['id' => $g['id'], 'r' => $g['r'], 'bd' => isset($g['bd']) ? (bool)$g['bd'] : true, 'tr' => !empty($g['tr'])];   // bd fehlt = wahr wie in cpsat.py
        if (isset($g['an'])) { if (!is_int($g['an']) || $g['an'] < 0 || $g['an'] > 999) return 'gen'; $e['an'] = $g['an']; }
        $gene[] = $e;
    }
    $plan = [];
    if (!isset($a['plan']) || !liste_ok($a['plan'], 4 * MAX_RAEUME)) return 'plan';
    foreach ($a['plan'] as $q) {
        if (!rechteck_ok($q, $m) || !isset($q['id']) || !is_int($q['id'])) return 'plan';
        $e = ['id' => $q['id'], 'x1' => $q['x1'], 'y1' => $q['y1'], 'x2' => $q['x2'], 'y2' => $q['y2']];
        if (!empty($q['zusatz'])) $e['zusatz'] = true;
        if (isset($q['r']) && is_int($q['r'])) $e['r'] = $q['r'];
        $plan[] = $e;
    }
    $hindernis = [];
    if (!isset($a['hindernis']) || !liste_ok($a['hindernis'], 400)) return 'hindernis';
    foreach ($a['hindernis'] as $q) { if (!rechteck_ok($q, $m)) return 'hindernis'; $hindernis[] = ['x1' => $q['x1'], 'y1' => $q['y1'], 'x2' => $q['x2'], 'y2' => $q['y2']]; }
    $eingang = null;
    if (isset($a['eingang']) && $a['eingang'] !== null) { if (!rechteck_ok($a['eingang'], $m)) return 'eingang'; $eingang = ['x1' => $a['eingang']['x1'], 'y1' => $a['eingang']['y1'], 'x2' => $a['eingang']['x2'], 'y2' => $a['eingang']['y2']]; }
    $fest = [];
    if (!isset($a['fest']) || !liste_ok($a['fest'], 4 * MAX_RAEUME)) return 'fest';
    foreach ($a['fest'] as $f) { if (!is_int($f) || $f < 0 || $f > 999) return 'fest'; $fest[] = $f; }
    // B3c (10.12.2026, Grundrissstudie): Umriss (px) und Fassadenkanten [ax, ay, bx, by] für die Fassadenbedingung (cpsat.py --fassade);
    // fassade_m > 0 schaltet sie ein (0,9 m: jeder Aufenthaltsraum an die Fassade)
    $umriss = [];
    if (isset($a['umriss']) && $a['umriss'] !== null) {
        if (!liste_ok($a['umriss'], 400)) return 'umriss';
        foreach ($a['umriss'] as $p) { if (!liste_ok($p, 2) || count($p) !== 2 || !zahl_ok($p[0], -$m, 2 * $m) || !zahl_ok($p[1], -$m, 2 * $m)) return 'umriss'; $umriss[] = [$p[0], $p[1]]; }
    }
    $fassade = [];
    if (isset($a['fassade']) && $a['fassade'] !== null) {
        if (!liste_ok($a['fassade'], 400)) return 'fassade';
        foreach ($a['fassade'] as $k) { if (!liste_ok($k, 4) || count($k) !== 4) return 'fassade'; foreach ($k as $v) if (!zahl_ok($v, -$m, 2 * $m)) return 'fassade'; $fassade[] = [$k[0], $k[1], $k[2], $k[3]]; }
    }
    $fassade_m = 0.0;
    if (isset($a['fassade_m']) && $a['fassade_m'] !== null) { if (!zahl_ok($a['fassade_m'], 0, 3)) return 'fassade_m'; $fassade_m = (float)$a['fassade_m']; }
    return ['px_m' => $a['px_m'], 'breite' => $a['breite'], 'hoehe' => $a['hoehe'], 'wand' => $a['wand'], 'tuer' => $a['tuer'],
            'eingang' => $eingang, 'hindernis' => $hindernis, 'schraeg' => !empty($a['schraeg']), 'fest' => $fest,
            'raeume' => $raeume, 'paare' => $paare, 'gene' => $gene, 'plan' => $plan, 'umriss' => $umriss, 'fassade' => $fassade, 'fassade_m' => $fassade_m];
}

function budget($a) {
    $n = 0; foreach ($a['raeume'] as $r) if (!$r['fest']) $n++;
    return min(300, max(30, 10 * $n));
}

function aufraeumen($basis) {
    foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
        $start = @filemtime($d . '/start');
        if ($start && time() - $start < AUFBEWAHREN) continue;
        foreach (glob($d . '/*') ?: [] as $f) @unlink($f);   // alle Dateien (auch loesung.jsonl.fertig, pgid), sonst bleibt der Ordner stehen
        @rmdir($d);
    }
}

function laufend($basis) {
    $n = 0;
    foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
        $start = @filemtime($d . '/start');
        if ($start && time() - $start < LAUFZEIT + 10 && !is_file($d . '/loesung.jsonl.fertig')) $n++;
    }
    return $n;
}

// Starts je Absender in der letzten Stunde; gespeichert wird nur ein Hash aus IP und Tagessalz
function zaehlen($basis) {
    $datei = $basis . '/zaehler.json';
    $h = fopen($datei, 'c+'); if (!$h) antwort(500, ['fehler' => 'zaehler']);
    flock($h, LOCK_EX);
    $z = json_decode(stream_get_contents($h), true); if (!is_array($z)) $z = [];
    $salz = isset($z['_salz'], $z['_tag']) && $z['_tag'] === gmdate('Y-m-d') ? $z['_salz'] : bin2hex(random_bytes(16));
    if (!isset($z['_tag']) || $z['_tag'] !== gmdate('Y-m-d')) $z = [];
    $z['_tag'] = gmdate('Y-m-d'); $z['_salz'] = $salz;
    // hinter Cloudflare ist REMOTE_ADDR die Adresse von Cloudflare; CF-Connecting-IP ist fälschbar, wer am Proxy vorbei kommt –
    // dann hält immer noch die Grenze MAX_ZUGLEICH
    $ip = isset($_SERVER['HTTP_CF_CONNECTING_IP']) ? (string)$_SERVER['HTTP_CF_CONNECTING_IP'] : (isset($_SERVER['REMOTE_ADDR']) ? (string)$_SERVER['REMOTE_ADDR'] : '');
    $wer = hash('sha256', $salz . substr($ip, 0, 64));
    $jetzt = time(); $l = [];
    foreach (isset($z[$wer]) && is_array($z[$wer]) ? $z[$wer] : [] as $t) if (is_int($t) && $jetzt - $t < 3600) $l[] = $t;
    $ok = count($l) < MAX_JE_STUNDE;
    if ($ok) $l[] = $jetzt;
    $z[$wer] = $l;
    ftruncate($h, 0); rewind($h); fwrite($h, json_encode($z)); fflush($h); flock($h, LOCK_UN); fclose($h);
    return $ok;
}

// Messungen der Grundrissstudie (Praxistest): mit gültigem Testschlüssel entfällt die Grenze je Stunde
function testzugang($basis) {
    $h = isset($_SERVER['HTTP_X_TEST_SCHLUESSEL']) ? (string)$_SERVER['HTTP_X_TEST_SCHLUESSEL'] : '';
    if ($h === '') return false;
    $s = trim((string)@file_get_contents($basis . '/testschluessel'));
    return strlen($s) >= 32 && hash_equals($s, $h);
}

// ------------------------------------------------------------------ Anfrage
$basis = ordner();
$aktion = isset($_GET['aktion']) ? (string)$_GET['aktion'] : '';

if ($aktion === 'abbrechen') {
    $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
    if (!preg_match('/^[0-9a-f]{20}$/', $id)) antwort(400, ['fehler' => 'id']);
    $d = $basis . '/auftraege/' . $id;
    $start = @filemtime($d . '/start');
    if (!$start) antwort(404, ['status' => 'unbekannt']);
    if (is_file($d . '/loesung.jsonl.fertig')) antwort(200, ['status' => is_file($d . '/abgebrochen') ? 'abgebrochen' : 'fertig']);
    if (time() - $start >= LAUFZEIT + 10) antwort(200, ['status' => 'fehler']);
    // Prozessgruppe der Rechnung (timeout, sh, python); nur solange sie läuft (fertig fehlt) und nur, wenn sie wirklich timeout ist
    $pg = (int)trim((string)@file_get_contents($d . '/pgid'));
    if ($pg > 1 && strpos((string)@file_get_contents('/proc/' . $pg . '/cmdline'), 'timeout') === 0 && function_exists('posix_kill')) posix_kill(-$pg, 15);
    touch($d . '/abgebrochen'); touch($d . '/loesung.jsonl.fertig');   // Platz sofort frei (laufend zählt ihn nicht mehr)
    antwort(200, ['status' => 'abgebrochen']);
}

if ($aktion === 'status') {
    $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
    if (!preg_match('/^[0-9a-f]{20}$/', $id)) antwort(400, ['fehler' => 'id']);
    $d = $basis . '/auftraege/' . $id;
    $start = @filemtime($d . '/start');
    if (!$start) antwort(404, ['status' => 'unbekannt']);
    if (is_file($d . '/abgebrochen')) antwort(200, ['status' => 'abgebrochen']);
    if (is_file($d . '/loesung.jsonl.fertig')) {
        $zeile = json_decode((string)@file_get_contents($d . '/loesung.jsonl'), true);
        if (!is_array($zeile)) antwort(200, ['status' => 'fehler']);
        $aus = ['status' => 'fertig', 'ergebnis' => isset($zeile['status']) ? (string)$zeile['status'] : '', 'sekunden' => isset($zeile['s']) ? $zeile['s'] : null];
        if (isset($zeile['rechtecke']) && is_array($zeile['rechtecke'])) $aus['rechtecke'] = $zeile['rechtecke'];
        antwort(200, $aus);
    }
    if (time() - $start < LAUFZEIT + 10) antwort(200, ['status' => 'laeuft', 'sekunden' => time() - $start]);
    antwort(200, ['status' => 'fehler']);
}

if ($aktion !== 'start') antwort(400, ['fehler' => 'aktion']);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') antwort(405, ['fehler' => 'POST']);
$typ = isset($_SERVER['CONTENT_TYPE']) ? strtolower((string)$_SERVER['CONTENT_TYPE']) : '';
if (strpos($typ, 'application/json') !== 0) antwort(415, ['fehler' => 'application/json']);   // keine einfachen Formular-Anfragen von fremden Seiten
if (is_file($basis . '/AUS')) antwort(503, ['fehler' => 'abgeschaltet']);
$roh = file_get_contents('php://input', false, null, 0, MAX_KOERPER + 1);
if ($roh === false || strlen($roh) > MAX_KOERPER) antwort(413, ['fehler' => 'zu gross']);
$a = json_decode($roh, true, 6);
$a = aufgabe_pruefen($a);
if (!is_array($a)) antwort(400, ['fehler' => 'aufgabe', 'feld' => $a]);

@mkdir($basis . '/auftraege', 0700, true);
aufraeumen($basis);
if (laufend($basis) >= MAX_ZUGLEICH || count(glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: []) >= MAX_AUFTRAEGE) antwort(503, ['fehler' => 'besetzt']);
if (!testzugang($basis) && !zaehlen($basis)) antwort(429, ['fehler' => 'zu viele']);

$id = bin2hex(random_bytes(10));
$d = $basis . '/auftraege/' . $id;
if (!mkdir($d, 0700)) antwort(500, ['fehler' => 'ordner']);
$a['id'] = $id;
$fassade_opt = ($a['fassade_m'] > 0 && $a['umriss'] && $a['fassade']) ? ' --fassade ' . sprintf('%.2F', $a['fassade_m']) : '';   // B3c: nur mit Umriss und Fassade
unset($a['fassade_m']);
file_put_contents($d . '/aufgabe.jsonl', json_encode($a) . "\n");
if ($fassade_opt !== '') file_put_contents($d . '/optionen', trim($fassade_opt));   // zur Nachsicht: zusätzliche Optionen des Laufs
touch($d . '/start');
// Hintergrundprozess, losgelöst von der Anfrage (setsid), niedrige Priorität, Speicher 3 GB, harte Laufzeitgrenze
// Ein Worker ohne LP-Relaxation (linearization_level:0): Grundrissstudie Runde E3e, 7.12.2026 (Prüfteil 93,6 → 96,1 % mit KREMLAS)
// Bei bewiesener Unlösbarkeit Nachrechnung mit 10 cm Überstand (--rueckfall ueberstand=0.1): Runde E3f, 7.12.2026 (Prüfteil 96,1 → 96,4 %)
// Koordinaten im 10-cm-Raster (--raster 0.1), bei „unlösbar“ erst im 5-cm-Raster, dann mit Überstand nachrechnen: Runde E3h, 8.12.2026
//   (Prüfteil verschränkt +2,3 Pp., Lösungszeit im Median 40 → 16 s; Server-Stichprobe 8 große Aufgaben: 3 → 7 gültig)
// Mit fassade_m (B3c, 10.12.2026): jeder Aufenthaltsraum mit ≥ fassade_m Fassade (--fassade); die App fragt ohne nach, wenn das scheitert.
// Stürzt OR-Tools im 10-cm-Raster ab (bad allocation bei großen Mindestbreiten), rechnet cpsat.py im 5-cm-Raster nach.
// pgid: Prozessgruppe (timeout ist ihr Kopf) für aktion=abbrechen
$py = escapeshellarg($basis . '/venv/bin/python'); $cp = escapeshellarg($basis . '/cpsat.py'); $dd = escapeshellarg($d);
$innen = "ulimit -v 3000000; cd $dd && cut -d' ' -f5 /proc/\$\$/stat > pgid && $py -I $cp aufgabe.jsonl loesung.jsonl --worker 1 --param linearization_level:0 --raster 0.1 --rueckfall raster=0.05,ueberstand=0.1$fassade_opt > log.txt 2>&1; touch loesung.jsonl.fertig";
$befehl = 'setsid nohup timeout -k 10 ' . LAUFZEIT . ' nice -n 15 /bin/sh -c ' . escapeshellarg($innen) . ' > /dev/null 2>&1 < /dev/null &';
exec($befehl);
antwort(202, ['id' => $id, 'budget_s' => budget($a)]);
