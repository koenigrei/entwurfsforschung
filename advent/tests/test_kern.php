<?php
// php advent/tests/test_kern.php  (braucht advent/sprueche.json aus bauen.py)
// Prüft Anmelden, Bestätigen, Abmelden, Begrenzungen und die Erinnerung ohne Webserver und ohne echten Versand.
$tmp = sys_get_temp_dir() . '/advent_test_' . bin2hex(random_bytes(4));
mkdir($tmp . '/daten', 0700, true); mkdir($tmp . '/mails', 0700, true);
putenv("ADVENT_ORDNER=$tmp/daten"); putenv("ADVENT_MAIL_ORDNER=$tmp/mails");
$schl = openssl_pkey_new(['private_key_bits' => 2048, 'private_key_type' => OPENSSL_KEYTYPE_RSA]);
openssl_pkey_export($schl, $pem); file_put_contents("$tmp/dkim.pem", $pem); putenv("ADVENT_DKIM_SCHLUESSEL=$tmp/dkim.pem");
$oeffentlich = openssl_pkey_get_details($schl)['key'];
require __DIR__ . '/../kern.php';

$fehler = 0;
function pruefe($ok, $was) { global $fehler; if (!$ok) { $fehler++; echo "FEHLER: $was\n"; } else echo "ok  $was\n"; }
// Rohnachrichten (.eml) und lesbare Fassung: Betreff dekodiert, Text aus quoted-printable
function rohmails() { global $tmp; $m = glob("$tmp/mails/*.eml"); sort($m); return array_map('file_get_contents', $m); }
function lesbar($roh) {
    list($kopf, $body) = explode("

", $roh, 2);
    $kopf = preg_replace('/
[ 	]+/', ' ', $kopf);
    $kopf = preg_replace_callback('/^Subject: (.*)$/m', function ($m) { return 'Subject: ' . mb_decode_mimeheader($m[1]); }, $kopf);
    return $kopf . "

" . quoted_printable_decode($body);
}
function mails() { return array_map('lesbar', rohmails()); }
function leere_mails() { global $tmp; array_map('unlink', glob("$tmp/mails/*.eml")); }
function anmelden($daten, $ip = '1.2.3.4', $jetzt = '2026-11-30T20:00') { return advent_api('POST', ['aktion' => 'anmelden'], json_encode($daten), $ip, $jetzt); }
function teilnehmer() { return advent_lies('teilnehmer.json'); }

// Anmelden → Bestätigungsmail
$r = anmelden(['email' => 'anna@example.org', 'name' => 'Anna', 'kalender' => 'bluesky', 'sprache' => 'de', 'website' => '']);
pruefe($r[0] === 200, 'Anmelden 200');
$m = mails();
pruefe(count($m) === 1 && strpos($m[0], 'aktion=bestaetigen&t=') !== false, 'Bestätigungsmail mit Link');
pruefe(strpos($m[0], 'Hallo Anna') !== false, 'Bestätigungsmail mit Namen');
preg_match('/t=([0-9a-f]{32})/', $m[0], $mm); $tok = $mm[1];
pruefe(teilnehmer()[$tok]['status'] === 'offen', 'Status offen');
pruefe(advent_api('GET', ['aktion' => 'ich', 't' => $tok], '', 'x')[0] === 404, 'ich vor Bestätigung 404');

// Bestätigen: GET zeigt nur einen Knopf (Link-Scanner), POST bestätigt
$r = advent_api('GET', ['aktion' => 'bestaetigen', 't' => $tok], '', 'x');
pruefe($r[0] === 200 && is_string($r[2]) && strpos($r[2], 'method="post"') !== false && teilnehmer()[$tok]['status'] === 'offen', 'GET bestätigen: nur Knopfseite, noch offen');
$r = advent_api('POST', ['aktion' => 'bestaetigen', 't' => $tok], '', 'x');
pruefe($r[0] === 303 && strpos($r[1][0], "?k=$tok&bestaetigt=1") !== false, 'POST bestätigen leitet um');
$r = advent_api('GET', ['aktion' => 'ich', 't' => $tok], '', 'x');
pruefe($r[0] === 200 && $r[2]['name'] === 'Anna' && $r[2]['kalender'] === 'bluesky', 'ich liefert Name und Kalender');

// gleiche Adresse erneut: kein zweiter Eintrag, höchstens 3 Bestätigungsmails am Tag
leere_mails();
for ($i = 0; $i < 4; $i++) anmelden(['email' => 'ANNA@example.org', 'kalender' => 'linkedin', 'sprache' => 'en'], '9.9.9.' . $i);
pruefe(count(teilnehmer()) === 1, 'gleiche Adresse: ein Eintrag');
pruefe(count(mails()) === 2, 'höchstens 3 Bestätigungsmails/Tag (1 + 2)');
pruefe(teilnehmer()[$tok]['kalender'] === 'bluesky' && teilnehmer()[$tok]['name'] === 'Anna', 'bestehender Eintrag bis zur Bestätigung unverändert');
pruefe(anmelden(['email' => 'anna@example.org', 'kalender' => 'linkedin'], '9.9.9.9', '2026-12-01T09:00')[0] === 200 && count(mails()) === 3, 'neuer Tag: wieder Bestätigung möglich');

// neuer Name/Sprache gelten erst nach erneuter Bestätigung
anmelden(['email' => 'anna@example.org', 'name' => 'Annika', 'kalender' => 'linkedin', 'sprache' => 'en'], '9.9.9.8', '2026-12-01T10:00');
pruefe(teilnehmer()[$tok]['name'] === 'Anna', 'neuer Name noch nicht übernommen');
advent_api('POST', ['aktion' => 'bestaetigen', 't' => $tok], '', 'x');
pruefe(teilnehmer()[$tok]['name'] === 'Annika' && teilnehmer()[$tok]['sprache'] === 'en' && teilnehmer()[$tok]['kalender'] === 'bluesky', 'nach Bestätigung: Name und Sprache neu, Kalender bleibt');
advent_mit_datei('teilnehmer.json', function (&$d) use ($tok) { $d[$tok]['name'] = 'Anna'; $d[$tok]['sprache'] = 'de'; });

// Honigtopf, ungültige Angaben, Name mit HTML
leere_mails();
pruefe(anmelden(['email' => 'bot@example.org', 'kalender' => 'bluesky', 'website' => 'http://spam'])[0] === 200 && count(teilnehmer()) === 1 && !mails(), 'Honigtopf: still ignoriert');
pruefe(anmelden(['email' => 'kein-at', 'kalender' => 'bluesky'], '5.5.5.5')[0] === 400, 'ungültige E-Mail 400');
pruefe(anmelden(['email' => 'a@example.org', 'kalender' => 'myspace'], '5.5.5.5')[0] === 400, 'unbekannter Kalender 400');
pruefe(advent_api('POST', ['aktion' => 'anmelden'], 'kein json', '5.5.5.5')[0] === 400, 'kaputtes JSON 400');
anmelden(['email' => 'html@example.org', 'name' => '<b>x</b>', 'kalender' => 'mastodon'], '5.5.5.5');
$h = null; foreach (teilnehmer() as $k => $e) if ($e['email'] === 'html@example.org') $h = $e;
pruefe($h && $h['name'] === null, 'Name mit HTML wird null');
pruefe(strpos(implode('', mails()), '<b>') === false, 'kein HTML in der Mail');

// Begrenzung je IP
$codes = []; for ($i = 0; $i < 12; $i++) $codes[] = anmelden(['email' => "flut$i@example.org", 'kalender' => 'facebook'], '7.7.7.7')[0];
pruefe(count(array_filter($codes, function ($c) { return $c === 429; })) === 2, 'mehr als 10 je Stunde und IP: 429');

// Gesamtgrenze neuer Anmeldungen je Stunde (60), unabhängig von der IP
$codes = []; for ($i = 0; $i < 62; $i++) $codes[] = anmelden(['email' => "viele$i@example.org", 'kalender' => 'facebook'], "10.0.0.$i", '2026-12-02T15:00')[0];
pruefe(count(array_filter($codes, function ($c) { return $c === 429; })) === 2, 'mehr als 60 neue je Stunde insgesamt: 429');

// unbestätigte nach 48 h weg
advent_aufraeumen(strtotime('2026-12-05T06:00 Europe/Berlin'));
$offen = 0; foreach (teilnehmer() as $e) if ($e['status'] === 'offen') $offen++;
pruefe($offen === 0 && isset(teilnehmer()[$tok]), 'nach 48 h: unbestätigte gelöscht, bestätigte bleiben');

// IP-Erkennung
pruefe(advent_client_ip(['REMOTE_ADDR' => '203.0.113.5', 'HTTP_CF_CONNECTING_IP' => '1.1.1.1']) === '203.0.113.5', 'CF-Kopf ohne Cloudflare-Absender wird ignoriert');
pruefe(advent_client_ip(['REMOTE_ADDR' => '172.70.1.2', 'HTTP_CF_CONNECTING_IP' => '198.51.100.7']) === '198.51.100.7', 'CF-Kopf von Cloudflare wird genutzt');
pruefe(advent_client_ip(['REMOTE_ADDR' => '2001:db8:1:2:3:4:5:6']) === '2001:db8:1:2::/64', 'IPv6 auf /64 gekürzt');

// Erinnerung
leere_mails();
$alle = teilnehmer();
$offen = 0; foreach ($alle as $e) if ($e['status'] === 'offen') $offen++;
pruefe(advent_erinnern('2026-12-05T06:30') === 0 && !mails(), '6 Uhr: nichts');
$n = advent_erinnern('2026-12-05T07:10');
pruefe($n === 1, 'um 7 Uhr: nur Bestätigte (1)');
$m = mails();
pruefe(count($m) === 1 && strpos($m[0], 'Subject: Türchen 5 klopft') !== false, 'Betreff mit Tag 5');
pruefe(strpos($m[0], "aktion=abmelden&t=$tok") !== false && strpos($m[0], 'List-Unsubscribe:') !== false, 'Abmeldelink und List-Unsubscribe');
pruefe(strpos($m[0], "?k=$tok") !== false, 'Link zum eigenen Kalender');
$spruch = advent_spruch(advent_vorrat(), 'de', $tok, 5, 'Anna');
pruefe($spruch !== '' && strpos($m[0], $spruch) !== false && strpos($spruch, 'Anna') !== false, 'Tagesspruch mit Namen wie auf der Seite');
pruefe(advent_erinnern('2026-12-05T07:40') === 0 && count(mails()) === 1, 'zweiter Lauf am selben Tag: keine zweite Mail');
pruefe(advent_erinnern('2026-12-25T07:10') === 0, '25.12.: nichts');
advent_mit_datei('teilnehmer.json', function (&$d) use ($tok) { $d[$tok]['erinnert'] = null; });
pruefe(advent_erinnern('2026-12-07T09:05') === 1, 'Nachholen um 9 Uhr, wenn 7 Uhr ausfiel');
pruefe(advent_erinnern('2026-12-08T11:05') === 0, '11 Uhr: nichts mehr');
advent_mit_datei('teilnehmer.json', function (&$d) use ($tok) { $d[$tok]['erinnert'] = '2026-12-05'; });
leere_mails();
pruefe(advent_erinnern('2026-12-05T07:10', true) === 0, 'trocken nach Versand: 0');

// anonymer Eintrag bekommt einen anonymen Spruch
advent_mit_datei('teilnehmer.json', function (&$d) { $d[str_repeat('a', 32)] = ['email' => 'anon@example.org', 'name' => null, 'kalender' => 'instagram', 'sprache' => 'en', 'status' => 'bestaetigt', 'erstellt' => '', 'erinnert' => null]; });
leere_mails();
advent_erinnern('2026-12-06T07:05');
$anon = ''; foreach (mails() as $mm2) if (strpos($mm2, 'anon@example.org') !== false) $anon = $mm2;
$sp = advent_spruch(advent_vorrat(), 'en', str_repeat('a', 32), 6, null);
pruefe($anon !== '' && strpos($anon, $sp) !== false && in_array($sp, advent_vorrat()['en']['anonym'], true), 'anonym: Spruch aus der anonymen Liste, englisch');
pruefe(strpos($anon, 'Subject: Door 6 is knocking') !== false, 'englischer Betreff');

// DKIM: Signatur mit dem Testschlüssel prüfbar (Körper-Hash und RSA-Signatur über die kanonischen Kopfzeilen)
$roh = rohmails()[0];
list($k, $b) = explode("

", $roh, 2);
$zeilen = preg_split('/
(?![ 	])/', $k);
$sigzeile = $zeilen[0];
pruefe(strpos($sigzeile, 'DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed; d=entwurfsforschung.de; s=advent;') === 0, 'DKIM-Signatur steht oben');
preg_match('/ h=([^;]+);/', $sigzeile, $h); preg_match('/ bh=([^;]+);/', $sigzeile, $bh); preg_match('/ b=([A-Za-z0-9+\/=]+)$/', $sigzeile, $bb);
pruefe($bh[1] === base64_encode(hash('sha256', advent_dkim_body_relaxed($b), true)), 'DKIM bh passt zum Text');
$kanon = '';
foreach (explode(':', $h[1]) as $name) foreach ($zeilen as $z) if (strtolower(explode(':', $z, 2)[0]) === $name) { $kanon .= advent_dkim_kopf_relaxed($z) . "
"; break; }
$kanon .= advent_dkim_kopf_relaxed(substr($sigzeile, 0, strpos($sigzeile, ' b=') + 3));
pruefe(openssl_verify($kanon, base64_decode($bb[1]), $oeffentlich, OPENSSL_ALGO_SHA256) === 1, 'DKIM-Signatur gültig');
pruefe(strpos($h[1], 'from:to:subject:date:message-id') === 0 && strpos($h[1], 'list-unsubscribe') !== false, 'DKIM signiert From, To, Subject, Date, Message-ID, List-Unsubscribe');
pruefe(!preg_match('/[^	
 -~]/', $roh), 'Nachricht ist reines 7-Bit-ASCII');

// Abmelden: GET nur Knopfseite, POST-Formular löscht und leitet um, One-Click per POST antwortet 200
$r = advent_api('GET', ['aktion' => 'abmelden', 't' => $tok], '', 'x');
pruefe($r[0] === 200 && isset(teilnehmer()[$tok]), 'GET abmelden: nur Knopfseite, Eintrag bleibt');
$r = advent_api('POST', ['aktion' => 'abmelden', 't' => $tok], '', 'x');
pruefe($r[0] === 303 && !isset(teilnehmer()[$tok]), 'POST abmelden löscht');
pruefe(advent_api('POST', ['aktion' => 'abmelden', 't' => str_repeat('a', 32)], 'List-Unsubscribe=One-Click', 'x')[0] === 200 && !isset(teilnehmer()[str_repeat('a', 32)]), 'One-Click-Abmelden per POST');
file_put_contents("$tmp/daten/kaputt.json", '{"halb');
$wurf = false; try { advent_mit_datei('kaputt.json', function (&$d) { $d = []; }); } catch (RuntimeException $e) { $wurf = true; }
pruefe($wurf && file_get_contents("$tmp/daten/kaputt.json") === '{"halb', 'kaputtes JSON: Abbruch statt Leeren');
@unlink("$tmp/daten/kaputt.json");
pruefe(advent_api('GET', ['aktion' => 'ich', 't' => '../../etc/passwd'], '', 'x')[0] === 404, 'falscher Token 404');
pruefe(advent_api('GET', ['aktion' => 'bestaetigen', 't' => str_repeat('b', 32)], '', 'x')[1][0] === 'Location: ' . ADVENT_BASIS . '?unbekannt=1', 'unbekannter Token beim Bestätigen');

// Rechte und Löschen
pruefe((fileperms("$tmp/daten/teilnehmer.json") & 0777) === 0600, 'teilnehmer.json 0600');
pruefe((fileperms("$tmp/daten") & 0777) === 0700, 'Datenordner 0700');
pruefe(advent_erinnern('2026-12-27T07:00') === -1 && !is_dir("$tmp/daten"), '27.12.: alles gelöscht');

array_map('unlink', glob("$tmp/mails/*")); @rmdir("$tmp/mails"); @unlink("$tmp/dkim.pem"); @rmdir($tmp);
echo $fehler ? "$fehler Fehler\n" : "alle ok\n";
exit($fehler ? 1 : 0);
