<?php
// Persönlicher Adventskalender · Kern: Speicher, Mails, Schnittstelle, Erinnerung (Wunsch Reinhard König 30.11.2026)
// api.php und erinnern.php sind dünne Hüllen um diese Funktionen; tests/test_kern.php prüft sie ohne Webserver.
//
// Daten außerhalb des Web: ~/ki_advent/ (0700, Dateien 0600)
//   teilnehmer.json  {token: {email, name, kalender, sprache, status: offen|bestaetigt, erstellt, bestaetigungen: {datum, zahl}, erinnert}}
//   ips.json         {sha256(ip): [zeitstempel, ...]}  nur die letzte Stunde
//   lauf.log         Protokoll der Erinnerungsläufe, ohne Adressen
// Umgebung nur für Tests: ADVENT_ORDNER (Datenordner), ADVENT_MAIL_ORDNER (Mails als Dateien statt Versand)
//
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026 · CC BY 4.0

require_once __DIR__ . '/logik.php';

const ADVENT_BASIS = 'https://entwurfsforschung.de/advent/';
const ADVENT_ABSENDER = 'advent@entwurfsforschung.de';
const ADVENT_ANTWORT = 'koenig@entwurfsforschung.de';
const ADVENT_ANMELDUNGEN_JE_STUNDE = 10;     // je IP
const ADVENT_BESTAETIGUNGEN_JE_TAG = 3;      // je Adresse
const ADVENT_MAX_TEILNEHMER = 5000;
const ADVENT_NEU_JE_STUNDE = 60;            // neue Anmeldungen insgesamt
const ADVENT_MAILS_JE_TAG = 300;             // Bestätigungsmails insgesamt
const ADVENT_UNBESTAETIGT_STUNDEN = 48;      // danach werden offene Anmeldungen gelöscht
const ADVENT_LOESCHEN_AB = '2026-12-27';

function advent_ordner() {
    $test = getenv('ADVENT_ORDNER');
    if ($test) $o = $test;
    else {
        $pw = function_exists('posix_getpwuid') ? posix_getpwuid(posix_geteuid()) : null;
        if (!$pw || empty($pw['dir'])) throw new RuntimeException('home');
        $o = $pw['dir'] . '/ki_advent';
    }
    if (!is_dir($o)) { @mkdir($o, 0700, true); }
    @chmod($o, 0700);
    return $o;
}

function advent_heute_berlin($jetzt = null) {
    return new DateTime($jetzt ? $jetzt : 'now', new DateTimeZone('Europe/Berlin'));
}

// Sperre über eine eigene Datei (.sperre), Schreiben über temporäre Datei + rename: ein abgebrochener Schreibvorgang
// hinterlässt nie eine halbe Datei. Kaputtes JSON in einer nicht leeren Datei bricht ab, statt alles zu leeren.
function advent_sperre($art) {
    $h = fopen(advent_ordner() . '/.sperre', 'c');
    if (!$h) throw new RuntimeException('sperre');
    @chmod(advent_ordner() . '/.sperre', 0600);
    flock($h, $art);
    return $h;
}

function advent_json_lesen($pfad) {
    if (!is_file($pfad)) return [];
    $roh = (string)file_get_contents($pfad);
    if (trim($roh) === '') return [];
    $d = json_decode($roh, true);
    if (!is_array($d)) throw new RuntimeException('json kaputt: ' . basename($pfad));
    return $d;
}

// Liest eine JSON-Datei unter Sperre, lässt $f sie ändern und schreibt sie zurück; gibt zurück, was $f zurückgibt.
function advent_mit_datei($name, $f) {
    $pfad = advent_ordner() . '/' . $name;
    $h = advent_sperre(LOCK_EX);
    try {
        $daten = advent_json_lesen($pfad);
        $ergebnis = $f($daten);
        $tmp = $pfad . '.tmp' . getmypid();
        if (file_put_contents($tmp, json_encode($daten, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)) === false) throw new RuntimeException('schreiben');
        @chmod($tmp, 0600);
        if (!rename($tmp, $pfad)) { @unlink($tmp); throw new RuntimeException('rename'); }
        return $ergebnis;
    } finally {
        flock($h, LOCK_UN); fclose($h);
    }
}

function advent_lies($name) {
    $h = advent_sperre(LOCK_SH);
    try { return advent_json_lesen(advent_ordner() . '/' . $name); }
    finally { flock($h, LOCK_UN); fclose($h); }
}

// Client-IP: CF-Connecting-IP nur, wenn die Anfrage wirklich von Cloudflare kommt (der Ursprung ist auch direkt erreichbar).
// IPv6 wird auf das /64-Netz gekürzt.
const ADVENT_CF_NETZE = ['173.245.48.0/20', '103.21.244.0/22', '103.22.200.0/22', '103.31.4.0/22', '141.101.64.0/18', '108.162.192.0/18',
    '190.93.240.0/20', '188.114.96.0/20', '197.234.240.0/22', '198.41.128.0/17', '162.158.0.0/15', '104.16.0.0/13', '104.24.0.0/14',
    '172.64.0.0/13', '131.0.72.0/22', '2400:cb00::/32', '2606:4700::/32', '2803:f800::/32', '2405:b500::/32', '2405:8100::/32',
    '2a06:98c0::/29', '2c0f:f248::/32'];

function advent_im_netz($ip, $netz) {
    list($basis, $bits) = explode('/', $netz);
    $a = @inet_pton($ip); $b = @inet_pton($basis);
    if ($a === false || $b === false || strlen($a) !== strlen($b)) return false;
    $bits = (int)$bits; $voll = intdiv($bits, 8); $rest = $bits % 8;
    if (substr($a, 0, $voll) !== substr($b, 0, $voll)) return false;
    if ($rest === 0) return true;
    $maske = chr((0xFF << (8 - $rest)) & 0xFF);
    return (($a[$voll] & $maske) === ($b[$voll] & $maske));
}

function advent_client_ip($server) {
    $remote = isset($server['REMOTE_ADDR']) ? (string)$server['REMOTE_ADDR'] : '';
    $ip = $remote;
    if (isset($server['HTTP_CF_CONNECTING_IP'])) {
        foreach (ADVENT_CF_NETZE as $n) if (advent_im_netz($remote, $n)) { $ip = (string)$server['HTTP_CF_CONNECTING_IP']; break; }
    }
    $bin = @inet_pton($ip);
    if ($bin !== false && strlen($bin) === 16) $ip = inet_ntop(substr($bin, 0, 8) . str_repeat(chr(0), 8)) . '/64';
    return $ip;
}

// Tagessalz für die IP-Kennung: jeden Tag neu, das alte wird verworfen → Kennungen sind nicht rückrechenbar.
function advent_ip_kennung($ip, $heute) {
    $pfad = advent_ordner() . '/salz.json';
    $s = is_file($pfad) ? json_decode((string)file_get_contents($pfad), true) : null;
    if (!is_array($s) || ($s['datum'] ?? '') !== $heute) {
        $s = ['datum' => $heute, 'salz' => bin2hex(random_bytes(16))];
        file_put_contents($pfad, json_encode($s)); @chmod($pfad, 0600);
    }
    return hash('sha256', $s['salz'] . '|' . $ip);
}

function advent_texte() {
    static $t = null;
    if ($t === null) $t = json_decode(file_get_contents(__DIR__ . '/texte.json'), true);
    return $t;
}

function advent_vorrat() {
    static $v = null;
    if ($v === null) $v = json_decode(file_get_contents(__DIR__ . '/sprueche.json'), true);
    return $v;
}

function advent_platzhalter($text, $werte) {
    foreach ($werte as $k => $w) $text = str_replace('{' . $k . '}', $w, $text);
    return $text;
}

// ── Mailversand mit eigener DKIM-Signatur (Selektor „advent“, öffentlicher Schlüssel in Cloudflare: advent._domainkey) ──
// Der Webspace signiert selbst nicht (cPanel-Funktion emailauth ist im Paket aus). Darum baut PHP die ganze Nachricht,
// signiert sie (rsa-sha256, relaxed/relaxed) und gibt sie an sendmail. Text als quoted-printable, damit kein Relay ihn
// umkodiert und die Signatur bricht. Ohne Schlüsseldatei geht die Mail unsigniert hinaus.
// Schlüssel: ~/.advent_dkim/advent.pem (0600); Tests: ADVENT_DKIM_SCHLUESSEL.
const ADVENT_DKIM_DOMAIN = 'entwurfsforschung.de';
const ADVENT_DKIM_SELEKTOR = 'advent';

function advent_dkim_schluessel() {
    $p = getenv('ADVENT_DKIM_SCHLUESSEL');
    if (!$p) {
        $pw = function_exists('posix_getpwuid') ? posix_getpwuid(posix_geteuid()) : null;
        $p = ($pw && !empty($pw['dir'])) ? $pw['dir'] . '/.advent_dkim/advent.pem' : '';
    }
    return ($p && is_readable($p)) ? openssl_pkey_get_private(file_get_contents($p)) : null;
}

function advent_dkim_kopf_relaxed($zeile) {
    list($name, $wert) = explode(':', $zeile, 2);
    $wert = preg_replace('/\r\n(?=[ \t])/', '', $wert);
    $wert = trim(preg_replace('/[ \t]+/', ' ', $wert));
    return strtolower(trim($name)) . ':' . $wert;
}

function advent_dkim_body_relaxed($body) {
    $zeilen = explode("\r\n", $body);
    foreach ($zeilen as &$z) $z = rtrim(preg_replace('/[ \t]+/', ' ', $z), ' ');
    unset($z);
    while ($zeilen && end($zeilen) === '') array_pop($zeilen);
    return $zeilen ? implode("\r\n", $zeilen) . "\r\n" : '';
}

// Signiert Kopfzeilen (Liste „Name: Wert“, CRLF-gefaltet erlaubt) und Text (CRLF); gibt die Zeile „DKIM-Signature: …“ zurück.
function advent_dkim_signatur($kopf, $body, $schluessel, $zeit = null) {
    $namen = []; $kanon = '';
    foreach ($kopf as $z) { $namen[] = strtolower(trim(explode(':', $z, 2)[0])); $kanon .= advent_dkim_kopf_relaxed($z) . "\r\n"; }
    $bh = base64_encode(hash('sha256', advent_dkim_body_relaxed($body), true));
    $wert = 'v=1; a=rsa-sha256; c=relaxed/relaxed; d=' . ADVENT_DKIM_DOMAIN . '; s=' . ADVENT_DKIM_SELEKTOR
        . '; t=' . ($zeit ?: time()) . '; h=' . implode(':', $namen) . '; bh=' . $bh . '; b=';
    $kanon .= advent_dkim_kopf_relaxed('DKIM-Signature: ' . $wert);
    if (!openssl_sign($kanon, $sig, $schluessel, OPENSSL_ALGO_SHA256)) return null;
    return 'DKIM-Signature: ' . $wert . base64_encode($sig);
}

// Baut die ganze Nachricht (CRLF) und gibt sie zurück.
function advent_mail_nachricht($an, $betreff, $text, $abmelden_url = null) {
    $kopf = [
        'From: ' . mb_encode_mimeheader('Adventskalender · entwurfsforschung.de', 'UTF-8', 'Q') . ' <' . ADVENT_ABSENDER . '>',
        'To: ' . $an,
        'Subject: ' . mb_encode_mimeheader($betreff, 'UTF-8', 'Q', "\r\n", 9),
        'Date: ' . date('r'),
        'Message-ID: <' . bin2hex(random_bytes(12)) . '@' . ADVENT_DKIM_DOMAIN . '>',
        'Reply-To: ' . ADVENT_ANTWORT,
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: quoted-printable',
    ];
    if ($abmelden_url) {
        $kopf[] = 'List-Unsubscribe: <' . $abmelden_url . '>';
        $kopf[] = 'List-Unsubscribe-Post: List-Unsubscribe=One-Click';
    }
    $body = quoted_printable_encode(str_replace("\n", "\r\n", str_replace(["\r\n", "\r"], "\n", $text)));
    $body = str_replace(["\r\n", "\r", "\n"], ["\n", "\n", "\r\n"], $body);   // überall CRLF
    $schluessel = advent_dkim_schluessel();
    $sig = $schluessel ? advent_dkim_signatur($kopf, $body, $schluessel) : null;
    $alle = $sig ? array_merge([$sig], $kopf) : $kopf;
    $alle[] = 'X-Auto-Response-Suppress: OOF, AutoReply';   // unsigniert, darf von Relays geändert werden
    return implode("\r\n", $alle) . "\r\n\r\n" . $body;
}

// Eine Mail als Text (UTF-8, quoted-printable, DKIM). Mit ADVENT_MAIL_ORDNER wird sie als Datei abgelegt statt verschickt.
function advent_mail_senden($an, $betreff, $text, $abmelden_url = null) {
    if (preg_match('/[\r\n]/', $an)) return false;
    $nachricht = advent_mail_nachricht($an, $betreff, $text, $abmelden_url);
    $ordner = getenv('ADVENT_MAIL_ORDNER');
    if ($ordner) {
        $datei = $ordner . '/' . sprintf('%.6f', microtime(true)) . '_' . bin2hex(random_bytes(3)) . '.eml';
        return file_put_contents($datei, $nachricht) !== false;
    }
    $p = proc_open(['/usr/sbin/sendmail', '-t', '-i', '-f', ADVENT_ABSENDER], [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $rohre);
    if (!is_resource($p)) return false;
    fwrite($rohre[0], str_replace("\r\n", "\n", $nachricht));   // sendmail erwartet LF, Exim macht beim Versand CRLF daraus
    fclose($rohre[0]); stream_get_contents($rohre[1]); stream_get_contents($rohre[2]); fclose($rohre[1]); fclose($rohre[2]);
    return proc_close($p) === 0;
}

function advent_token_ok($t) { return is_string($t) && preg_match('/^[0-9a-f]{32}$/', $t); }

function advent_bestaetigungsmail($e, $token) {
    $t = advent_texte()[$e['sprache']]['mail_bestaetigung'];
    $link = ADVENT_BASIS . 'api.php?aktion=bestaetigen&t=' . $token;
    $text = advent_platzhalter($t['text'], ['anrede' => $e['name'] ? ' ' . $e['name'] : '', 'link' => $link]);
    return advent_mail_senden($e['email'], $t['betreff'], $text . "\n\n" . advent_texte()[$e['sprache']]['mail_fuss']);
}

// Kleine HTML-Seite für Bestätigen/Abmelden: der Link aus der Mail zeigt nur einen Knopf, erst der Knopf (POST) handelt.
// So lösen Link-Scanner der Mailprogramme (Safe Links u. a.) nichts aus.
function advent_knopfseite($sprache, $art, $token) {
    $t = advent_texte()[$sprache];
    $e = function ($s) { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); };
    $ziel = 'api.php?aktion=' . $art . '&t=' . $token;
    return '<!doctype html><html lang="' . $sprache . '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        . '<meta name="robots" content="noindex"><title>' . $e($t['seite_' . $art . '_titel']) . '</title><link rel="stylesheet" href="advent.css">'
        . '<script>try{const t=localStorage.getItem("entwurfsforschung-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}</script>'
        . '</head><body><main style="max-width:40rem"><p class="mono oben"><a href="./">← ' . $e($t['titel']) . '</a></p><h1>' . $e($t['seite_' . $art . '_titel']) . '</h1>'
        . '<p>' . $e($t['seite_' . $art . '_text']) . '</p><form method="post" action="' . $e($ziel) . '"><button type="submit" class="knopf voll">'
        . $e($t['seite_' . $art . '_knopf']) . '</button></form></main></body></html>';
}

// Räumt auf: IP-Kennungen älter als eine Stunde, unbestätigte Anmeldungen älter als 48 Stunden.
function advent_aufraeumen($jetzt_ts) {
    advent_mit_datei('ips.json', function (&$ips) use ($jetzt_ts) {
        foreach ($ips as $k => $liste) {
            if ($k === '_mails') continue;
            $ips[$k] = array_values(array_filter($liste, function ($z) use ($jetzt_ts) { return $z > $jetzt_ts - 3600; }));
            if (!$ips[$k]) unset($ips[$k]);
        }
    });
    advent_mit_datei('teilnehmer.json', function (&$d) use ($jetzt_ts) {
        foreach ($d as $tok => $e) {
            if ($e['status'] === 'offen' && isset($e['erstellt_ts']) && $e['erstellt_ts'] < $jetzt_ts - ADVENT_UNBESTAETIGT_STUNDEN * 3600) unset($d[$tok]);
        }
    });
}

// ── Schnittstelle: liefert [http_code, kopfzeilen, koerper(array → JSON | string → HTML | null)] ──
function advent_api($methode, $get, $koerper_roh, $ip, $jetzt = null) {
    $aktion = isset($get['aktion']) ? (string)$get['aktion'] : '';
    $t = isset($get['t']) ? (string)$get['t'] : '';
    $heute = advent_heute_berlin($jetzt)->format('Y-m-d');
    $jetzt_ts = $jetzt ? advent_heute_berlin($jetzt)->getTimestamp() : time();

    if ($aktion === 'anmelden' && $methode === 'POST') {
        if ($heute > '2026-12-24') return [410, [], ['fehler' => 'vorbei']];
        if (strlen((string)$koerper_roh) > 4096) return [413, [], ['fehler' => 'gross']];
        $k = json_decode((string)$koerper_roh, true);
        if (!is_array($k)) return [400, [], ['fehler' => 'json']];
        if (!empty($k['website'])) return [200, [], ['ok' => true]];            // Honigtopf: still ignorieren
        $email = isset($k['email']) ? trim((string)$k['email']) : '';
        if (strlen($email) > 254 || !filter_var($email, FILTER_VALIDATE_EMAIL)) return [400, [], ['fehler' => 'email']];
        $kal = isset($k['kalender']) ? (string)$k['kalender'] : '';
        if (!in_array($kal, ADVENT_KALENDER, true)) return [400, [], ['fehler' => 'kalender']];
        $sprache = (isset($k['sprache']) && $k['sprache'] === 'en') ? 'en' : 'de';
        $name = advent_name_sauber(isset($k['name']) ? $k['name'] : null);

        $kennung = advent_ip_kennung($ip, $heute);
        $erlaubt = advent_mit_datei('ips.json', function (&$ips) use ($kennung, $jetzt_ts) {
            foreach (['_neu', $kennung] as $k) {
                $ips[$k] = array_values(array_filter(isset($ips[$k]) ? $ips[$k] : [], function ($z) use ($jetzt_ts) { return $z > $jetzt_ts - 3600; }));
            }
            if (count($ips[$kennung]) >= ADVENT_ANMELDUNGEN_JE_STUNDE || count($ips['_neu']) >= ADVENT_NEU_JE_STUNDE) return false;
            $ips[$kennung][] = $jetzt_ts; $ips['_neu'][] = $jetzt_ts;
            return true;
        });
        if (!$erlaubt) return [429, [], ['fehler' => 'zu_oft']];

        $mail = advent_mit_datei('teilnehmer.json', function (&$d) use ($email, $kal, $sprache, $name, $heute, $jetzt_ts) {
            foreach ($d as $tok => $e) {   // unbestätigte nach 48 h weg
                if ($e['status'] === 'offen' && isset($e['erstellt_ts']) && $e['erstellt_ts'] < $jetzt_ts - ADVENT_UNBESTAETIGT_STUNDEN * 3600) unset($d[$tok]);
            }
            $klein = mb_strtolower($email, 'UTF-8');
            foreach ($d as $tok => &$e) {
                if (mb_strtolower($e['email'], 'UTF-8') !== $klein) continue;
                if (!isset($e['bestaetigungen']) || $e['bestaetigungen']['datum'] !== $heute) $e['bestaetigungen'] = ['datum' => $heute, 'zahl' => 0];
                if ($e['bestaetigungen']['zahl'] >= ADVENT_BESTAETIGUNGEN_JE_TAG) return null;
                $e['bestaetigungen']['zahl']++;
                $e['neu'] = ['name' => $name, 'sprache' => $sprache];   // gilt erst nach Klick auf den Bestätigungslink
                return [array_merge($e, ['name' => $name, 'sprache' => $sprache]), $tok];
            }
            unset($e);
            if (count($d) >= ADVENT_MAX_TEILNEHMER) return null;
            $tok = bin2hex(random_bytes(16));
            $d[$tok] = ['email' => $email, 'name' => $name, 'kalender' => $kal, 'sprache' => $sprache, 'status' => 'offen',
                        'erstellt' => date('c', $jetzt_ts), 'erstellt_ts' => $jetzt_ts, 'bestaetigungen' => ['datum' => $heute, 'zahl' => 1], 'erinnert' => null];
            return [$d[$tok], $tok];
        });
        if ($mail) {
            $frei = advent_mit_datei('ips.json', function (&$ips) use ($heute) {
                if (!isset($ips['_mails']) || $ips['_mails']['datum'] !== $heute) $ips['_mails'] = ['datum' => $heute, 'zahl' => 0];
                if ($ips['_mails']['zahl'] >= ADVENT_MAILS_JE_TAG) return false;
                $ips['_mails']['zahl']++;
                return true;
            });
            if ($frei) advent_bestaetigungsmail($mail[0], $mail[1]);
        }
        return [200, [], ['ok' => true]];       // gleiche Antwort, ob neu, bekannt oder gedrosselt (keine Auskunft über Adressen)
    }

    if ($aktion === 'bestaetigen' || $aktion === 'abmelden') {
        $unbekannt = [302, ['Location: ' . ADVENT_BASIS . ($aktion === 'abmelden' ? '?abgemeldet=1' : '?unbekannt=1')], null];
        if (!advent_token_ok($t)) return $unbekannt;
        if ($methode === 'GET') {
            $d = advent_lies('teilnehmer.json');
            if (!isset($d[$t])) return $unbekannt;
            return [200, ['Content-Type: text/html; charset=utf-8'], advent_knopfseite($d[$t]['sprache'], $aktion, $t)];
        }
        if ($methode !== 'POST') return [405, [], ['fehler' => 'methode']];
        if ($aktion === 'abmelden') {
            advent_mit_datei('teilnehmer.json', function (&$d) use ($t) { unset($d[$t]); });
            if (strpos((string)$koerper_roh, 'List-Unsubscribe=One-Click') !== false) return [200, [], ['ok' => true]];
            return [303, ['Location: ' . ADVENT_BASIS . '?abgemeldet=1'], null];
        }
        $ok = advent_mit_datei('teilnehmer.json', function (&$d) use ($t) {
            if (!isset($d[$t])) return false;
            $d[$t]['status'] = 'bestaetigt';
            if (isset($d[$t]['neu'])) { $d[$t]['name'] = $d[$t]['neu']['name']; $d[$t]['sprache'] = $d[$t]['neu']['sprache']; unset($d[$t]['neu']); }
            return true;
        });
        return [303, ['Location: ' . ADVENT_BASIS . ($ok ? '?k=' . $t . '&bestaetigt=1' : '?unbekannt=1')], null];
    }

    if ($aktion === 'ich' && $methode === 'GET') {
        if (!advent_token_ok($t)) return [404, [], ['fehler' => 'unbekannt']];
        $d = advent_lies('teilnehmer.json');
        if (!isset($d[$t]) || $d[$t]['status'] !== 'bestaetigt') return [404, [], ['fehler' => 'unbekannt']];
        $e = $d[$t];
        return [200, [], ['name' => $e['name'], 'kalender' => $e['kalender'], 'sprache' => $e['sprache']]];
    }

    return [400, [], ['fehler' => 'aktion']];
}

// ── Erinnerung: ab 7 Uhr Berliner Zeit am 1.–24.12.2026, Nachholen bis 10:59 (Cron stündlich); räumt jede Stunde auf;
// löscht ab dem 27.12. alle Daten. Gibt die Zahl der verschickten Mails zurück (oder -1, wenn gelöscht wurde).
function advent_erinnern($jetzt = null, $trocken = false) {
    $d = advent_heute_berlin($jetzt);
    $heute = $d->format('Y-m-d');
    $ordner = advent_ordner();
    if ($heute >= ADVENT_LOESCHEN_AB) {
        foreach (array_merge(glob($ordner . '/*') ?: [], glob($ordner . '/.[!.]*') ?: []) as $f) @unlink($f);
        @rmdir($ordner);
        return -1;
    }
    if (!$trocken) advent_aufraeumen($d->getTimestamp());
    $stunde = (int)$d->format('G');
    if ($stunde < 7 || $stunde > 10 || $heute < '2026-12-01' || $heute > '2026-12-24') return 0;
    $tag = advent_tag($heute);
    $offen = [];
    foreach (advent_lies('teilnehmer.json') as $tok => $e) {
        if ($e['status'] === 'bestaetigt' && (isset($e['erinnert']) ? $e['erinnert'] : null) !== $heute) $offen[] = $tok;
    }
    if ($trocken) return count($offen);
    $n = 0;
    foreach ($offen as $tok) {
        // erst vermerken, dann senden: bricht der Lauf ab, bekommt niemand eine zweite Mail
        $e = advent_mit_datei('teilnehmer.json', function (&$alle) use ($tok, $heute) {
            if (!isset($alle[$tok]) || $alle[$tok]['status'] !== 'bestaetigt' || $alle[$tok]['erinnert'] === $heute) return null;
            $alle[$tok]['erinnert'] = $heute;
            return $alle[$tok];
        });
        if (!$e) continue;
        $tx = advent_texte()[$e['sprache']];
        $spruch = advent_spruch(advent_vorrat(), $e['sprache'], $tok, $tag, $e['name']);
        $abmelden = ADVENT_BASIS . 'api.php?aktion=abmelden&t=' . $tok;
        $text = advent_platzhalter($tx['mail_tag']['text'], [
            'spruch' => $spruch, 'tag' => (string)$tag, 'link' => ADVENT_BASIS . '?k=' . $tok, 'abmelden' => $abmelden,
        ]) . "\n\n" . $tx['mail_fuss'];
        if (advent_mail_senden($e['email'], advent_platzhalter($tx['mail_tag']['betreff'], ['tag' => (string)$tag]), $text, $abmelden)) $n++;
        if (!getenv('ADVENT_MAIL_ORDNER')) usleep(300000);
    }
    @file_put_contents($ordner . '/lauf.log', date('c') . " tag=$tag offen=" . count($offen) . " gesendet=$n\n", FILE_APPEND);
    return $n;
}
