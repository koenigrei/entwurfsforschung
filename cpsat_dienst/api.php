<?php
// CP-SAT-Dienst für KREMLAS (Grundrissstudie, Versuch): rechnet zu einer Wohnungsaufgabe eine exakte Anordnung mit OR-Tools CP-SAT,
// während der Browser selbst weitersucht. Freigabe Reinhard 6.12.2026: öffentlich erreichbar zum Testen; wird gelöscht, wenn wir ihn
// nicht mehr brauchen, sonst in einen geschützten Bereich verlegt.
//
// Online: dienst/cpsat/api.php. Alles andere außerhalb des Web im Home des Kontos, ~/cpsat_dienst/:
//   cpsat.py              Löser (Planungsgrundlagen Grundrisse/testfeld/kandidaten/cpsat.py)
//   venv/                 Python 3.11 mit ortools 9.15
//   auftraege/<id>/       aufgabe.jsonl, loesung.jsonl, start (Zeitstempel); nach 30 min gelöscht (bis 16.12.2026: 2 h)
//   zaehler.json          Starts je Absender (nur SHA-256 aus IP und Tagessalz), letzte Stunde
//   AUS                   gibt es diese Datei, nimmt der Dienst nichts an (Notschalter)
//   testschluessel        Schlüssel für Messungen (Kopf X-Test-Schluessel): ohne Grenze je Stunde, Grenze „zugleich“ bleibt (7.12.2026)
//   geraete               Rechengeräte, je Zeile „name sha256(schlüssel)“ (12.12.2026, siehe unten)
//   geraet_lebt           Zeitstempel der letzten Meldung eines Geräts
//   GERAET_FUER_ALLE      gibt es diese Datei, gehen alle Aufträge zuerst an ein Gerät, sonst nur die mit Testschlüssel
//   GERAET_AUS            gibt es diese Datei, rechnet nur der Server (Notschalter für die Geräte)
//
// Rechengeräte (12.12.2026): Ein Rechner mit mehr Kernen (z. B. zuhause) holt Aufträge hier ab, nur über ausgehendes HTTPS
// mit dem Kopf X-Geraet-Schluessel. Lebt ein Gerät (Meldung jünger als LEBT_FRIST), wartet ein neuer Auftrag ABHOL_FRIST Sekunden
// darauf, abgeholt zu werden. Holt ihn niemand, meldet das Gerät einen Fehler oder bleibt sein Puls länger als PULS_FRIST aus,
// rechnet der Server ihn wie bisher selbst (angestoßen von der nächsten Statusabfrage der App). Liefert das Gerät danach doch,
// gilt seine Lösung und die Rechnung auf dem Server wird beendet.
// POST api.php?aktion=holen&warte=<s>   → {"auftrag": null | {"id", "aufgabe", "fassade_m", "aussenlage", "frist_s"}} (wartet bis zu WARTE_MAX s)
// POST api.php?aktion=puls  {"ids": […]} → {"beenden": […]} (laufende Aufträge des Geräts; abgebrochene oder fremd beendete zurück)
// POST api.php?aktion=abgeben&id=<id>  {"ergebnis": {…erste Zeile von loesung.jsonl…}} oder {"fehler": "…"}
//
// POST api.php?aktion=start   Körper JSON = Aufgabe (Format von cpsat.py)  → 202 {"id": "…", "budget_s": n}
// GET  api.php?aktion=status&id=<id>                                         → {"status": "laeuft"|"fertig"|"fehler"|"abgebrochen", …}
//      mit "wo": "wartet"|"geraet"|"server" und "geraet": Name des rechnenden Geräts oder null (16.12.2026)
// GET/POST api.php?aktion=abbrechen&id=<id>                                  → {"status": "abgebrochen"|"fertig"|…} (7.12.2026: die App
//      bricht ab, wenn sie die Lösung nicht mehr braucht, damit verwaiste Rechnungen den Kern nicht belegen)
// Grenzen: höchstens 64 KB je Aufgabe, 24 Räume (je Geschoss), 2 Rechnungen zugleich, 200 Starts je Absender und Stunde (bis 16.12.2026: 20), 320 s je Rechnung
// (bei einem Gerät 620 s), 300 gespeicherte Aufträge insgesamt.
// Häuser (15.12.2026): Aufgabe mit treppen, og (zweite Aufgabe) und kopplung; status liefert dann auch og_rechtecke.
//
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026, B3c 10.12.2026, Rechengeräte 12.12.2026 · CC BY 4.0
// Bewusst ohne neuere Sprachmittel, damit es ab PHP 7.4 läuft.

const MAX_KOERPER = 65536;
const MAX_RAEUME = 24;
const MAX_ZUGLEICH = 2;
const MAX_JE_STUNDE = 200;      // 16.12.2026: 20 → 200 (Lab-Server rechnet; 20 stammte aus der Zeit mit nur einem Kern auf Host Europe)
const LAUFZEIT = 320;          // Sekunden, danach wird die Rechnung beendet (Budget von cpsat.py höchstens 300 s)
const LAUFZEIT_GERAET = 620;   // Sekunden für Aufträge bei einem Gerät (15.12.2026: Lab-Server mit 16 Kernen, Budget 20 s je Raum, höchstens 600 s)
const AUFBEWAHREN = 1800;      // Sekunden (16.12.2026: 2 h → 30 min, damit MAX_AUFTRAEGE bei mehr Starts je Stunde nicht greift; die App holt ihr Ergebnis sofort ab)
const MAX_AUFTRAEGE = 300;     // gespeicherte Aufträge insgesamt (Dateien auf dem Webspace begrenzt), sonst 503
const ABHOL_FRIST = 4;         // Sekunden, die ein Auftrag auf ein lebendes Gerät wartet, bevor der Server ihn rechnet
const LEBT_FRIST = 25;         // Sekunden seit der letzten Meldung, in denen ein Gerät als lebend gilt
const PULS_FRIST = 30;         // Sekunden ohne Puls, nach denen der Server einen geholten Auftrag selbst rechnet
const MAX_GERAET = 8;          // Aufträge, die zugleich auf Geräte warten oder dort laufen
const WARTE_MAX = 10;          // Sekunden, die aktion=holen höchstens auf einen Auftrag wartet
const MAX_LOESUNG = 262144;    // Bytes je Meldung eines Geräts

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
function aufgabe_pruefen($a, $mit_og = true) {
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
        if (isset($g['mb'])) { if (!zahl_ok($g['mb'], 0, 50)) return 'gen'; $e['mb'] = $g['mb']; }   // Regeln n (17.12.2026): Mindestbreite je Teil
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
    // Regeln n (17.12.2026): aussenlage > 0 (Anteil, App 0,8) – jeder Außenraum liegt mit der Längsseite an der Fassade (cpsat.py --aussenlage, nur mit fassade_m)
    $aussenlage = 0.0;
    if (isset($a['aussenlage']) && $a['aussenlage'] !== null) { if (!zahl_ok($a['aussenlage'], 0, 1)) return 'aussenlage'; $aussenlage = (float)$a['aussenlage']; }
    // Häuser (15.12.2026): Treppen mit Zugangskante (Podest davor), das OG als zweite Aufgabe im selben Format und die Kopplung
    // [EG-Gen, OG-Gen] von Treppe und Luftraum über dem Hof; cpsat.py löst beide Geschosse in einem Modell
    $kanten = ['x0', 'x1', 'y0', 'y1'];
    $treppen = [];
    if (isset($a['treppen']) && $a['treppen'] !== null) {
        if (!liste_ok($a['treppen'], 4)) return 'treppen';
        foreach ($a['treppen'] as $t) {
            if (!is_array($t) || !isset($t['id'], $t['kante']) || !is_int($t['id']) || !in_array($t['kante'], $kanten, true)) return 'treppe';
            $ids = array_column($gene, 'id'); if (!in_array($t['id'], $ids, true)) return 'treppe';
            $e = ['id' => $t['id'], 'kante' => $t['kante'], 'halb' => null, 'b' => null, 'h' => null];
            if (isset($t['halb']) && $t['halb'] !== null) { if (!in_array($t['halb'], $kanten, true)) return 'treppe'; $e['halb'] = $t['halb']; }
            foreach (['b', 'h'] as $k) if (isset($t[$k]) && $t[$k] !== null) { if (!zahl_ok($t[$k], 0, 50)) return 'treppe'; $e[$k] = $t[$k]; }
            $treppen[] = $e;
        }
    }
    $aus = ['px_m' => $a['px_m'], 'breite' => $a['breite'], 'hoehe' => $a['hoehe'], 'wand' => $a['wand'], 'tuer' => $a['tuer'],
            'eingang' => $eingang, 'hindernis' => $hindernis, 'schraeg' => !empty($a['schraeg']), 'fest' => $fest,
            'raeume' => $raeume, 'paare' => $paare, 'gene' => $gene, 'plan' => $plan, 'umriss' => $umriss, 'fassade' => $fassade, 'fassade_m' => $fassade_m, 'aussenlage' => $aussenlage];
    if ($treppen) $aus['treppen'] = $treppen;
    // Regeln n2 (18.12.2026): n2 = true – cpsat.py nimmt die Außenlage aus der Aufgabe (auch ohne Fassade) und zählt fast achsparallele
    // Fassadenkanten (gemessene Pläne) für Fassade und Außenlage mit; ohne n2 alles wie bisher
    if (!empty($a['n2'])) $aus['n2'] = true;
    if ($mit_og && isset($a['og']) && $a['og'] !== null) {
        $og = aufgabe_pruefen($a['og'], false);
        if (!is_array($og)) return 'og.' . $og;
        unset($og['fassade_m'], $og['aussenlage']);
        if (!isset($a['kopplung']) || !liste_ok($a['kopplung'], 8)) return 'kopplung';
        $kopplung = []; $eg_ids = array_column($gene, 'id'); $og_ids = array_column($og['gene'], 'id');
        foreach ($a['kopplung'] as $k) {
            if (!liste_ok($k, 2) || count($k) !== 2 || !is_int($k[0]) || !is_int($k[1]) || !in_array($k[0], $eg_ids, true) || !in_array($k[1], $og_ids, true)) return 'kopplung';
            $kopplung[] = [$k[0], $k[1]];
        }
        $aus['og'] = $og; $aus['kopplung'] = $kopplung;
    }
    return $aus;
}

// Budget wie cpsat.py: 10 s je Raum ohne feste (Haus: beide Geschosse), 30–300 s; beim Gerät 20 s je Raum, höchstens 600 s (15.12.2026)
function budget($a, $geraet = false) {
    $n = 0; foreach ($a['raeume'] as $r) if (!$r['fest']) $n++;
    if (isset($a['og'])) foreach ($a['og']['raeume'] as $r) if (!$r['fest']) $n++;
    return $geraet ? min(600, max(30, 20 * $n)) : min(300, max(30, 10 * $n));
}

// Laufzeitgrenze eines Auftrags: länger, solange ein Gerät ihn rechnet (geholt, nicht vom Server übernommen)
function laufzeit($d) { return (is_file($d . '/geholt') && !is_file($d . '/lokal')) ? LAUFZEIT_GERAET : LAUFZEIT; }

function aufraeumen($basis) {
    foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
        $start = @filemtime($d . '/start');
        if ($start && time() - $start < AUFBEWAHREN) continue;
        foreach (glob($d . '/*') ?: [] as $f) @unlink($f);   // alle Dateien (auch loesung.jsonl.fertig, pgid), sonst bleibt der Ordner stehen
        @rmdir($d);
    }
}

// Beginn der Rechnung: Anlage des Auftrags, bei Übernahme durch den Server deren Start
function startzeit($d) { return max((int)@filemtime($d . '/start'), (int)@filemtime($d . '/lokal')); }

// Rechnungen auf dem Server; nur sie teilen sich den einen Kern. Aufträge bei einem Gerät zählen nicht mit.
function laufend($basis) {
    $n = 0;
    foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
        $lokal = @filemtime($d . '/lokal');
        if ($lokal && time() - $lokal < LAUFZEIT + 10 && !is_file($d . '/loesung.jsonl.fertig')) $n++;
    }
    return $n;
}

// Aufträge, die auf ein Gerät warten oder dort laufen
function geraet_auftraege($basis) {
    $n = 0;
    foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
        if (!is_file($d . '/geraet') || is_file($d . '/lokal') || is_file($d . '/loesung.jsonl.fertig')) continue;
        $s = @filemtime($d . '/start');
        if ($s && time() - $s < laufzeit($d) + 10) $n++;
    }
    return $n;
}

function geraet_lebt($basis) { $t = @filemtime($basis . '/geraet_lebt'); return $t && time() - $t < LEBT_FRIST; }

// Name des Geräts zum Schlüssel im Kopf X-Geraet-Schluessel; gespeichert ist nur der SHA-256 des Schlüssels
function geraet_name($basis) {
    $h = isset($_SERVER['HTTP_X_GERAET_SCHLUESSEL']) ? (string)$_SERVER['HTTP_X_GERAET_SCHLUESSEL'] : '';
    if (strlen($h) < 32 || strlen($h) > 200) antwort(403, ['fehler' => 'geraet']);
    $p = hash('sha256', $h);
    foreach (@file($basis . '/geraete', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $z) {
        $t = preg_split('/\s+/', trim($z));
        if (count($t) === 2 && preg_match('/^[a-z0-9_-]{1,32}$/', $t[0]) && preg_match('/^[0-9a-f]{64}$/', $t[1]) && hash_equals($t[1], $p)) return $t[0];
    }
    antwort(403, ['fehler' => 'geraet']);
}

// Prozessgruppe der Server-Rechnung beenden (timeout, sh, python); nur wenn sie wirklich timeout ist
function beenden($d) {
    $pg = (int)trim((string)@file_get_contents($d . '/pgid'));
    if ($pg > 1 && strpos((string)@file_get_contents('/proc/' . $pg . '/cmdline'), 'timeout') === 0 && function_exists('posix_kill')) posix_kill(-$pg, 15);
}

// Rechnung auf dem Server starten, höchstens einmal je Auftrag (Datei lokal, atomar angelegt)
function lokal_starten($basis, $d) {
    $h = @fopen($d . '/lokal', 'x');
    if (!$h) return false;
    fclose($h);
    $opt = trim((string)@file_get_contents($d . '/optionen'));
    $fassade_opt = preg_match('/^--fassade \d+\.\d{2}( --aussenlage \d\.\d{2})?$/', $opt) ? ' ' . $opt : '';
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
    return true;
}

// Auftrag für ein Gerät: übernimmt der Server, wenn ihn niemand abholt, das Gerät einen Fehler meldet oder sein Puls ausbleibt.
// Ist der Kern besetzt, wartet der Auftrag bis zur nächsten Statusabfrage (ein Gerät darf ihn bis dahin noch holen).
function uebernehmen($basis, $d) {
    if (!is_file($d . '/geraet') || is_file($d . '/lokal') || is_file($d . '/loesung.jsonl.fertig')) return;
    $jetzt = time(); $start = (int)@filemtime($d . '/start');
    if ($jetzt - $start >= LAUFZEIT) return;
    if (!is_file($d . '/geraet_fehler')) {
        $geholt = @filemtime($d . '/geholt');
        if (!$geholt) { if ($jetzt - $start < ABHOL_FRIST) return; }
        elseif ($jetzt - max((int)$geholt, (int)@filemtime($d . '/puls')) < PULS_FRIST) return;
    }
    if (is_file($basis . '/AUS') || laufend($basis) >= MAX_ZUGLEICH) return;
    lokal_starten($basis, $d);
}

// Name des Geräts, das den Auftrag geholt hat (für die Anzeige in der App: „Lab-Server“), nur wenn es ihn auch rechnet (16.12.2026)
function geraet_von($d) { return wo($d) === 'geraet' ? substr(trim((string)@file_get_contents($d . '/geholt')), 0, 32) : null; }

function wo($d) {
    if (is_file($d . '/loesung_geraet.jsonl')) return 'geraet';
    if (is_file($d . '/lokal') || !is_file($d . '/geraet')) return 'server';
    return is_file($d . '/geholt') ? 'geraet' : 'wartet';
}

// Ergebnis eines Geräts: nur die Felder, die status ausgibt, jedes geprüft
function ergebnis_pruefen($e) {
    if (!is_array($e)) return 'kein Objekt';
    if (!isset($e['status']) || !is_string($e['status']) || !preg_match('/^[a-z_]{1,40}$/', $e['status'])) return 'status';
    if (!isset($e['s']) || !zahl_ok($e['s'], 0, 3600)) return 's';
    $aus = ['status' => $e['status'], 's' => $e['s']];
    foreach (['rechtecke', 'og_rechtecke'] as $feld) {   // og_rechtecke: Haus (15.12.2026)
        if (!isset($e[$feld])) continue;
        if (!liste_ok($e[$feld], 8 * MAX_RAEUME)) return $feld;
        $r = [];
        foreach ($e[$feld] as $q) {
            if (!rechteck_ok($q, 600.0) || !isset($q['id']) || !is_int($q['id'])) return 'rechteck';
            $x = ['id' => $q['id'], 'x1' => $q['x1'], 'y1' => $q['y1'], 'x2' => $q['x2'], 'y2' => $q['y2']];
            if (!empty($q['zusatz'])) $x['zusatz'] = true;
            if (isset($q['r']) && is_int($q['r'])) $x['r'] = $q['r'];
            $r[] = $x;
        }
        $aus[$feld] = $r;
    }
    if (isset($e['absturz']) && is_string($e['absturz'])) $aus['absturz'] = substr($e['absturz'], 0, 40);
    if (isset($e['info']) && is_string($e['info'])) $aus['info'] = substr($e['info'], 0, 200);
    if (isset($e['rueckfall']['streng_s']) && zahl_ok($e['rueckfall']['streng_s'], 0, 3600)) $aus['rueckfall'] = ['streng_s' => $e['rueckfall']['streng_s']];
    return $aus;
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

// ------------------------------------------------------------------ Rechengeräte
if ($aktion === 'holen' || $aktion === 'puls' || $aktion === 'abgeben') {
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') antwort(405, ['fehler' => 'POST']);
    $name = geraet_name($basis);
    @mkdir($basis . '/auftraege', 0700, true);
    file_put_contents($basis . '/geraet_lebt', $name);
    $roh = file_get_contents('php://input', false, null, 0, MAX_LOESUNG + 1);
    if ($roh === false || strlen($roh) > MAX_LOESUNG) antwort(413, ['fehler' => 'zu gross']);
    $k = $roh === '' ? [] : json_decode($roh, true, 8);
    if (!is_array($k)) antwort(400, ['fehler' => 'json']);

    if ($aktion === 'puls') {
        $beenden = [];
        foreach (isset($k['ids']) && liste_ok($k['ids'], 64) ? $k['ids'] : [] as $id) {
            if (!is_string($id) || !preg_match('/^[0-9a-f]{20}$/', $id)) continue;
            $d = $basis . '/auftraege/' . $id;
            if (trim((string)@file_get_contents($d . '/geholt')) !== $name || is_file($d . '/loesung.jsonl.fertig')) { $beenden[] = $id; continue; }
            touch($d . '/puls');
        }
        antwort(200, ['beenden' => $beenden]);
    }

    if ($aktion === 'abgeben') {
        $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
        if (!preg_match('/^[0-9a-f]{20}$/', $id)) antwort(400, ['fehler' => 'id']);
        $d = $basis . '/auftraege/' . $id;
        if (trim((string)@file_get_contents($d . '/geholt')) !== $name) antwort(409, ['fehler' => 'nicht geholt']);
        if (is_file($d . '/loesung.jsonl.fertig')) antwort(409, ['status' => is_file($d . '/abgebrochen') ? 'abgebrochen' : 'fertig']);
        if (isset($k['fehler'])) {
            file_put_contents($d . '/geraet_fehler', substr(is_string($k['fehler']) ? $k['fehler'] : 'fehler', 0, 500));
            uebernehmen($basis, $d);
            antwort(200, ['ok' => true, 'wo' => wo($d)]);
        }
        $e = ergebnis_pruefen(isset($k['ergebnis']) ? $k['ergebnis'] : null);
        if (!is_array($e)) antwort(400, ['fehler' => 'ergebnis', 'feld' => $e]);
        $e['id'] = $id; $e['geraet'] = $name;
        file_put_contents($d . '/loesung_geraet.jsonl.tmp', json_encode($e, JSON_UNESCAPED_UNICODE) . "\n");
        rename($d . '/loesung_geraet.jsonl.tmp', $d . '/loesung_geraet.jsonl');
        if (is_file($d . '/lokal')) beenden($d);   // der Server rechnete schon nach: das Gerät war schneller
        touch($d . '/loesung.jsonl.fertig');
        antwort(200, ['ok' => true]);
    }

    // holen: ältesten freien Auftrag für ein Gerät vergeben; sonst bis zu warte Sekunden darauf warten
    $warte = isset($_GET['warte']) ? max(0, min(WARTE_MAX, (int)$_GET['warte'])) : 0;
    $ende = microtime(true) + $warte;
    $pause = is_file($basis . '/AUS') || is_file($basis . '/GERAET_AUS');
    while (true) {
        clearstatcache();
        $kand = [];
        if (!$pause) foreach (glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: [] as $d) {
            if (!is_file($d . '/geraet') || is_file($d . '/geholt') || is_file($d . '/lokal') || is_file($d . '/loesung.jsonl.fertig')) continue;
            $s = (int)@filemtime($d . '/start');
            if (time() - $s < LAUFZEIT - 30) $kand[$d] = $s;
        }
        asort($kand);
        foreach ($kand as $d => $s) {
            $h = @fopen($d . '/geholt', 'x');
            if (!$h) continue;
            fwrite($h, $name); fclose($h);
            $a = json_decode((string)@file_get_contents($d . '/aufgabe.jsonl'), true);
            $opt = trim((string)@file_get_contents($d . '/optionen'));
            $ok = preg_match('/^--fassade (\d+\.\d{2})(?: --aussenlage (\d\.\d{2}))?$/', $opt, $m);
            $fm = $ok ? (float)$m[1] : 0.0; $al = ($ok && isset($m[2])) ? (float)$m[2] : 0.0;
            antwort(200, ['auftrag' => ['id' => basename($d), 'aufgabe' => $a, 'fassade_m' => $fm, 'aussenlage' => $al, 'frist_s' => max(10, LAUFZEIT_GERAET - 10 - (time() - $s))]]);
        }
        if ($pause || microtime(true) >= $ende) antwort(200, ['auftrag' => null, 'pause' => $pause]);
        usleep(250000);
    }
}

if ($aktion === 'abbrechen') {
    $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
    if (!preg_match('/^[0-9a-f]{20}$/', $id)) antwort(400, ['fehler' => 'id']);
    $d = $basis . '/auftraege/' . $id;
    $start = @filemtime($d . '/start');
    if (!$start) antwort(404, ['status' => 'unbekannt']);
    if (is_file($d . '/loesung.jsonl.fertig')) antwort(200, ['status' => is_file($d . '/abgebrochen') ? 'abgebrochen' : 'fertig']);
    if (time() - startzeit($d) >= laufzeit($d) + 10) antwort(200, ['status' => 'fehler']);
    beenden($d);   // nur Server-Rechnungen; ein Gerät erfährt es beim nächsten Puls
    touch($d . '/abgebrochen'); touch($d . '/loesung.jsonl.fertig');   // Platz sofort frei (laufend zählt ihn nicht mehr)
    antwort(200, ['status' => 'abgebrochen']);
}

if ($aktion === 'status') {
    $id = isset($_GET['id']) ? (string)$_GET['id'] : '';
    if (!preg_match('/^[0-9a-f]{20}$/', $id)) antwort(400, ['fehler' => 'id']);
    $d = $basis . '/auftraege/' . $id;
    $start = @filemtime($d . '/start');
    if (!$start) antwort(404, ['status' => 'unbekannt']);
    uebernehmen($basis, $d);
    if (is_file($d . '/abgebrochen')) antwort(200, ['status' => 'abgebrochen']);
    if (is_file($d . '/loesung.jsonl.fertig')) {
        $datei = is_file($d . '/loesung_geraet.jsonl') ? '/loesung_geraet.jsonl' : '/loesung.jsonl';
        $zeile = json_decode((string)@file_get_contents($d . $datei), true);
        if (!is_array($zeile)) antwort(200, ['status' => 'fehler']);
        $aus = ['status' => 'fertig', 'ergebnis' => isset($zeile['status']) ? (string)$zeile['status'] : '', 'sekunden' => isset($zeile['s']) ? $zeile['s'] : null, 'wo' => wo($d), 'geraet' => geraet_von($d)];
        if (isset($zeile['rechtecke']) && is_array($zeile['rechtecke'])) $aus['rechtecke'] = $zeile['rechtecke'];
        if (isset($zeile['og_rechtecke']) && is_array($zeile['og_rechtecke'])) $aus['og_rechtecke'] = $zeile['og_rechtecke'];   // Haus
        antwort(200, $aus);
    }
    if (time() - startzeit($d) < laufzeit($d) + 10) antwort(200, ['status' => 'laeuft', 'sekunden' => time() - $start, 'wo' => wo($d), 'geraet' => geraet_von($d)]);
    antwort(200, ['status' => 'fehler']);
}

if ($aktion !== 'start') antwort(400, ['fehler' => 'aktion']);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') antwort(405, ['fehler' => 'POST']);
$typ = isset($_SERVER['CONTENT_TYPE']) ? strtolower((string)$_SERVER['CONTENT_TYPE']) : '';
if (strpos($typ, 'application/json') !== 0) antwort(415, ['fehler' => 'application/json']);   // keine einfachen Formular-Anfragen von fremden Seiten
if (is_file($basis . '/AUS')) antwort(503, ['fehler' => 'abgeschaltet']);
$roh = file_get_contents('php://input', false, null, 0, MAX_KOERPER + 1);
if ($roh === false || strlen($roh) > MAX_KOERPER) antwort(413, ['fehler' => 'zu gross']);
$a = json_decode($roh, true, 8);   // Haus: OG eine Ebene tiefer
$a = aufgabe_pruefen($a);
if (!is_array($a)) antwort(400, ['fehler' => 'aufgabe', 'feld' => $a]);

@mkdir($basis . '/auftraege', 0700, true);
aufraeumen($basis);
$test = testzugang($basis);
// Zum Gerät, wenn eines lebt und es für diesen Auftrag freigegeben ist (bis zur Freigabe für alle nur mit Testschlüssel)
$zum_geraet = !is_file($basis . '/GERAET_AUS') && geraet_lebt($basis) && ($test || is_file($basis . '/GERAET_FUER_ALLE')) && geraet_auftraege($basis) < MAX_GERAET;
if ((!$zum_geraet && laufend($basis) >= MAX_ZUGLEICH) || count(glob($basis . '/auftraege/*', GLOB_ONLYDIR) ?: []) >= MAX_AUFTRAEGE) antwort(503, ['fehler' => 'besetzt']);
if (!$test && !zaehlen($basis)) antwort(429, ['fehler' => 'zu viele']);

$id = bin2hex(random_bytes(10));
$d = $basis . '/auftraege/' . $id;
if (!mkdir($d, 0700)) antwort(500, ['fehler' => 'ordner']);
$a['id'] = $id;
$fassade_opt = ($a['fassade_m'] > 0 && $a['umriss'] && $a['fassade']) ? '--fassade ' . sprintf('%.2F', $a['fassade_m']) : '';   // B3c: nur mit Umriss und Fassade
if ($fassade_opt !== '' && $a['aussenlage'] > 0) $fassade_opt .= ' --aussenlage ' . sprintf('%.2F', $a['aussenlage']);   // Regeln n (17.12.2026)
unset($a['fassade_m']); if (empty($a['n2'])) unset($a['aussenlage']);   // n2: Außenlage bleibt in der Aufgabe (cpsat.py liest sie dort)
file_put_contents($d . '/aufgabe.jsonl', json_encode($a) . "\n");
if ($fassade_opt !== '') file_put_contents($d . '/optionen', $fassade_opt);   // zusätzliche Optionen des Laufs (auch für das Gerät)
touch($d . '/start');
if ($zum_geraet) touch($d . '/geraet');
else lokal_starten($basis, $d);
antwort(202, ['id' => $id, 'budget_s' => budget($a, $zum_geraet), 'wo' => $zum_geraet ? 'wartet' : 'server']);
