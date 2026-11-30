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

// Liest eine JSON-Datei unter Sperre, lässt $f sie ändern und schreibt sie zurück; gibt zurück, was $f zurückgibt.
function advent_mit_datei($name, $f) {
    $pfad = advent_ordner() . '/' . $name;
    $h = fopen($pfad, 'c+');
    if (!$h) throw new RuntimeException('datei');
    @chmod($pfad, 0600);
    flock($h, LOCK_EX);
    $roh = stream_get_contents($h);
    $daten = $roh ? json_decode($roh, true) : [];
    if (!is_array($daten)) $daten = [];
    $ergebnis = $f($daten);
    ftruncate($h, 0); rewind($h);
    fwrite($h, json_encode($daten, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT));
    fflush($h); flock($h, LOCK_UN); fclose($h);
    return $ergebnis;
}

function advent_lies($name) {
    $pfad = advent_ordner() . '/' . $name;
    if (!is_file($pfad)) return [];
    $d = json_decode((string)file_get_contents($pfad), true);
    return is_array($d) ? $d : [];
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

// Eine Mail als reiner Text (UTF-8). Mit ADVENT_MAIL_ORDNER wird sie als Datei abgelegt statt verschickt.
function advent_mail_senden($an, $betreff, $text, $abmelden_url = null) {
    $kopf = [
        'From: ' . mb_encode_mimeheader('Adventskalender · entwurfsforschung.de', 'UTF-8', 'Q') . ' <' . ADVENT_ABSENDER . '>',
        'Reply-To: ' . ADVENT_ANTWORT,
        'MIME-Version: 1.0',
        'Content-Type: text/plain; charset=UTF-8',
        'Content-Transfer-Encoding: 8bit',
        'X-Auto-Response-Suppress: OOF, AutoReply',
    ];
    if ($abmelden_url) {
        $kopf[] = 'List-Unsubscribe: <' . $abmelden_url . '>';
        $kopf[] = 'List-Unsubscribe-Post: List-Unsubscribe=One-Click';
    }
    $text = str_replace(["\r\n", "\r"], "\n", $text);
    $ordner = getenv('ADVENT_MAIL_ORDNER');
    if ($ordner) {
        $datei = $ordner . '/' . sprintf('%.6f', microtime(true)) . '_' . bin2hex(random_bytes(3)) . '.txt';
        return file_put_contents($datei, "To: $an\nSubject: $betreff\n" . implode("\n", $kopf) . "\n\n" . $text) !== false;
    }
    return mail($an, mb_encode_mimeheader($betreff, 'UTF-8', 'Q'), $text, implode("\r\n", $kopf), '-f' . ADVENT_ABSENDER);
}

function advent_token_ok($t) { return is_string($t) && preg_match('/^[0-9a-f]{32}$/', $t); }

function advent_bestaetigungsmail($e, $token) {
    $t = advent_texte()[$e['sprache']]['mail_bestaetigung'];
    $link = ADVENT_BASIS . 'api.php?aktion=bestaetigen&t=' . $token;
    $text = advent_platzhalter($t['text'], ['anrede' => $e['name'] ? ' ' . $e['name'] : '', 'link' => $link]);
    return advent_mail_senden($e['email'], $t['betreff'], $text . "\n\n" . advent_texte()[$e['sprache']]['mail_fuss']);
}

// ── Schnittstelle: liefert [http_code, kopfzeilen, koerper(array|null)] ──
function advent_api($methode, $get, $koerper_roh, $ip, $jetzt = null) {
    $aktion = isset($get['aktion']) ? (string)$get['aktion'] : '';
    $t = isset($get['t']) ? (string)$get['t'] : '';
    $heute = advent_heute_berlin($jetzt)->format('Y-m-d');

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
        $jetzt_ts = $jetzt ? strtotime($jetzt) : time();

        $erlaubt = advent_mit_datei('ips.json', function (&$ips) use ($ip, $jetzt_ts) {
            $h = hash('sha256', 'advent|' . $ip);
            foreach ($ips as $k => $liste) { $ips[$k] = array_values(array_filter($liste, function ($z) use ($jetzt_ts) { return $z > $jetzt_ts - 3600; })); if (!$ips[$k]) unset($ips[$k]); }
            $n = isset($ips[$h]) ? count($ips[$h]) : 0;
            if ($n >= ADVENT_ANMELDUNGEN_JE_STUNDE) return false;
            $ips[$h][] = $jetzt_ts;
            return true;
        });
        if (!$erlaubt) return [429, [], ['fehler' => 'zu_oft']];

        $mail = advent_mit_datei('teilnehmer.json', function (&$d) use ($email, $kal, $sprache, $name, $heute) {
            $klein = mb_strtolower($email, 'UTF-8');
            foreach ($d as $tok => &$e) {
                if (mb_strtolower($e['email'], 'UTF-8') !== $klein) continue;
                if (!isset($e['bestaetigungen']) || $e['bestaetigungen']['datum'] !== $heute) $e['bestaetigungen'] = ['datum' => $heute, 'zahl' => 0];
                if ($e['bestaetigungen']['zahl'] >= ADVENT_BESTAETIGUNGEN_JE_TAG) return null;
                $e['bestaetigungen']['zahl']++;
                return [$e, $tok];          // bestehender Eintrag: Daten bleiben, nur neue Bestätigungsmail
            }
            unset($e);
            if (count($d) >= ADVENT_MAX_TEILNEHMER) return null;
            $tok = bin2hex(random_bytes(16));
            $d[$tok] = ['email' => $email, 'name' => $name, 'kalender' => $kal, 'sprache' => $sprache, 'status' => 'offen',
                        'erstellt' => date('c'), 'bestaetigungen' => ['datum' => $heute, 'zahl' => 1], 'erinnert' => null];
            return [$d[$tok], $tok];
        });
        if ($mail) advent_bestaetigungsmail($mail[0], $mail[1]);
        return [200, [], ['ok' => true]];       // gleiche Antwort, ob neu, bekannt oder gedrosselt (keine Auskunft über Adressen)
    }

    if ($aktion === 'bestaetigen' && $methode === 'GET') {
        if (!advent_token_ok($t)) return [302, ['Location: ' . ADVENT_BASIS . '?unbekannt=1'], null];
        $ok = advent_mit_datei('teilnehmer.json', function (&$d) use ($t) {
            if (!isset($d[$t])) return false;
            $d[$t]['status'] = 'bestaetigt';
            return true;
        });
        return [302, ['Location: ' . ADVENT_BASIS . ($ok ? '?k=' . $t . '&bestaetigt=1' : '?unbekannt=1')], null];
    }

    if ($aktion === 'abmelden' && ($methode === 'GET' || $methode === 'POST')) {
        if (advent_token_ok($t)) advent_mit_datei('teilnehmer.json', function (&$d) use ($t) { unset($d[$t]); });
        if ($methode === 'POST') return [200, [], ['ok' => true]];           // List-Unsubscribe=One-Click
        return [302, ['Location: ' . ADVENT_BASIS . '?abgemeldet=1'], null];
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

// ── Erinnerung: um 7 Uhr Berliner Zeit am 1.–24.12.2026; löscht ab dem 27.12. alle Daten ──
// Gibt die Zahl der verschickten Mails zurück (oder -1, wenn gelöscht wurde).
function advent_erinnern($jetzt = null, $trocken = false) {
    $d = advent_heute_berlin($jetzt);
    $heute = $d->format('Y-m-d');
    $ordner = advent_ordner();
    if ($heute >= ADVENT_LOESCHEN_AB) {
        foreach (glob($ordner . '/*') ?: [] as $f) @unlink($f);
        @rmdir($ordner);
        return -1;
    }
    if ((int)$d->format('G') !== 7 || $heute < '2026-12-01' || $heute > '2026-12-24') return 0;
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
