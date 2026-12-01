<?php
// Design Explorer · Mail an Reinhard bei neuen offenen Punkten (Wunsch Reinhard König 1.12.2026)
// Die offenen Punkte stehen nur noch auf der Statusseite (#/status), kein Hinweisband mehr. Dieses Skript schickt für jeden
// neuen Punkt aus ~/autopublish/daten/warnungen.json genau eine Mail. Verschwindet ein Punkt und kommt später wieder, gibt es
// wieder eine Mail. Gemerkt wird in ~/autopublish/daten/warnmail_gesendet.json ({titel: datum}).
//
// Auf dem Server: ~/autopublish/warnmail.php, Cron stündlich  50 * * * * php $HOME/autopublish/warnmail.php
//   php warnmail.php [--trocken] [--warnungen=PFAD] [--gesendet=PFAD]
// Versand per sendmail mit DKIM (Schlüssel und Selektor wie beim Adventskalender: ~/.advent_dkim/advent.pem, s=advent).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 1.12.2026 · CC BY 4.0
if (PHP_SAPI !== 'cli') { http_response_code(403); exit; }

const WM_AN = 'koenig@entwurfsforschung.de';
const WM_VON = 'design-explorer@entwurfsforschung.de';
const WM_DOMAIN = 'entwurfsforschung.de';
const WM_SELEKTOR = 'advent';
const WM_STATUS = 'https://entwurfsforschung.de/lab/design-explorer/#/status';
const WM_ARTEN = ['fehler' => 'Post gescheitert', 'token' => 'Zugangsschlüssel', 'vorrat_niedrig' => 'Nur noch wenige Varianten',
    'vorrat_leer' => 'Keine Varianten mehr', 'archiv' => 'Archiv', 'speicher' => 'Speicher der Kleinbilder'];

$home = posix_getpwuid(posix_geteuid())['dir'];
$opt = ['trocken' => false, 'warnungen' => "$home/autopublish/daten/warnungen.json", 'gesendet' => "$home/autopublish/daten/warnmail_gesendet.json"];
foreach (array_slice($argv, 1) as $a) {
    if ($a === '--trocken') $opt['trocken'] = true;
    elseif (preg_match('/^--(warnungen|gesendet)=(.+)$/', $a, $m)) $opt[$m[1]] = $m[2];
}

function wm_json($pfad) {
    if (!is_file($pfad)) return [];
    $roh = (string)file_get_contents($pfad);
    if (trim($roh) === '') return [];
    $d = json_decode($roh, true);
    if (!is_array($d)) { fwrite(STDERR, "kaputt: $pfad\n"); exit(1); }
    return $d;
}

function wm_relaxed_kopf($z) {
    list($n, $w) = explode(':', $z, 2);
    return strtolower(trim($n)) . ':' . trim(preg_replace('/[ \t]+/', ' ', preg_replace('/\r\n(?=[ \t])/', '', $w)));
}
function wm_relaxed_body($b) {
    $z = array_map(function ($l) { return rtrim(preg_replace('/[ \t]+/', ' ', $l), ' '); }, explode("\r\n", $b));
    while ($z && end($z) === '') array_pop($z);
    return $z ? implode("\r\n", $z) . "\r\n" : '';
}

function wm_nachricht($betreff, $text, $home) {
    $kopf = [
        'From: ' . mb_encode_mimeheader('Design Explorer · entwurfsforschung.de', 'UTF-8', 'Q') . ' <' . WM_VON . '>',
        'To: ' . WM_AN,
        'Subject: ' . mb_encode_mimeheader($betreff, 'UTF-8', 'Q', "\r\n", 9),
        'Date: ' . date('r'),
        'Message-ID: <' . bin2hex(random_bytes(12)) . '@' . WM_DOMAIN . '>',
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: quoted-printable',
    ];
    $body = quoted_printable_encode(str_replace("\n", "\r\n", str_replace(["\r\n", "\r"], "\n", $text)));
    $body = str_replace(["\r\n", "\r", "\n"], ["\n", "\n", "\r\n"], $body);
    $pem = "$home/.advent_dkim/advent.pem";
    if (is_readable($pem) && ($k = openssl_pkey_get_private(file_get_contents($pem)))) {
        $namen = []; $kanon = '';
        foreach ($kopf as $z) { $namen[] = strtolower(explode(':', $z, 2)[0]); $kanon .= wm_relaxed_kopf($z) . "\r\n"; }
        $wert = 'v=1; a=rsa-sha256; c=relaxed/relaxed; d=' . WM_DOMAIN . '; s=' . WM_SELEKTOR . '; t=' . time()
            . '; h=' . implode(':', $namen) . '; bh=' . base64_encode(hash('sha256', wm_relaxed_body($body), true)) . '; b=';
        $kanon .= wm_relaxed_kopf('DKIM-Signature: ' . $wert);
        if (openssl_sign($kanon, $sig, $k, OPENSSL_ALGO_SHA256)) array_unshift($kopf, 'DKIM-Signature: ' . $wert . base64_encode($sig));
    }
    return implode("\r\n", $kopf) . "\r\n\r\n" . $body;
}

function wm_senden($nachricht) {
    $p = proc_open(['/usr/sbin/sendmail', '-t', '-i', '-f', WM_VON], [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $r);
    if (!is_resource($p)) return false;
    fwrite($r[0], str_replace("\r\n", "\n", $nachricht)); fclose($r[0]);
    stream_get_contents($r[1]); stream_get_contents($r[2]); fclose($r[1]); fclose($r[2]);
    return proc_close($p) === 0;
}

$warnungen = array_values(array_filter(wm_json($opt['warnungen']), function ($w) { return is_array($w) && !empty($w['art']); }));
$gesendet = wm_json($opt['gesendet']);
$schluessel = function ($w) { return isset($w['titel']) ? (string)$w['titel'] : '[' . ($w['plattform'] ?? '') . '] ' . $w['art']; };
$offen = [];
foreach ($warnungen as $w) $offen[$schluessel($w)] = $w;
$neu = array_diff_key($offen, $gesendet);

if ($neu) {
    $erste = reset($neu);
    $art = WM_ARTEN[$erste['art']] ?? $erste['art'];
    $betreff = 'Design Explorer: ' . (count($neu) === 1 ? "neuer offener Punkt – $art" : count($neu) . ' neue offene Punkte');
    $zeilen = [];
    foreach ($neu as $w) {
        $wo = (!empty($w['plattform']) && $w['plattform'] !== 'alle') ? ' (' . $w['plattform'] . ')' : '';
        $wo .= !empty($w['projekt']) ? ' · ' . $w['projekt'] : '';
        $zeilen[] = '• ' . (WM_ARTEN[$w['art']] ?? $w['art']) . $wo . ': ' . ($w['text'] ?? '');
    }
    $text = "Hallo Reinhard,\n\nim Design Explorer gibt es " . (count($neu) === 1 ? 'einen neuen offenen Punkt' : 'neue offene Punkte') . ":\n\n"
        . implode("\n", $zeilen) . "\n\nAlle offenen Punkte stehen auf der Statusseite:\n" . WM_STATUS
        . "\n\nDiese Mail kommt einmal je neuem Punkt. Verschwindet er und taucht später wieder auf, kommt wieder eine.\n\n"
        . "– AutoPublish auf entwurfsforschung.de";
    if ($opt['trocken']) { echo "Betreff: $betreff\n\n$text\n"; exit(0); }
    if (!wm_senden(wm_nachricht($betreff, $text, $home))) { fwrite(STDERR, date('c') . " Versand gescheitert\n"); exit(1); }
    foreach ($neu as $k => $w) $gesendet[$k] = date('Y-m-d');
    echo date('c') . ' gesendet: ' . implode(', ', array_keys($neu)) . "\n";
} elseif ($opt['trocken']) {
    echo "nichts Neues\n";
}
if (!$opt['trocken']) {
    $gesendet = array_intersect_key($gesendet, $offen);   // erledigte Punkte vergessen, damit sie bei Wiederkehr neu gemeldet werden
    $tmp = $opt['gesendet'] . '.tmp';
    file_put_contents($tmp, json_encode($gesendet, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)); @chmod($tmp, 0600);
    rename($tmp, $opt['gesendet']);
}
