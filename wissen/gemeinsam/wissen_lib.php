<?php
// Gemeinsame Bibliothek des Wissensmanagements: Konstanten, Slug, Wikilinks, Frontmatter (Lesen/Schreiben).
// Dazu die Ablage unter ~/wissen/ (Knoten, Index, Tabs, Suche, Papierkorb, Protokoll). Läuft ab PHP 7.4.
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0

const WISSEN_TYPEN = ['idee', 'konzept', 'quelle', 'technik', 'algorithmus', 'arbeitspapier', 'antrag'];
const WISSEN_STATUS = ['keim', 'in_arbeit', 'umgesetzt', 'ruht'];
const WISSEN_HERKUNFT = ['diktat', 'web', 'claude'];

// Schlüsselreihenfolge beim Schreiben; unbekannte Schlüssel folgen in Lesereihenfolge.
const WISSEN_FM_SCHLUESSEL = ['id', 'titel', 'typ', 'status', 'tags', 'erstellt', 'geaendert', 'herkunft', 'bearbeitet', 'verweise', 'verbindungen'];
// Immer Text, nie als Zahl gelesen.
const WISSEN_FM_TEXT = ['id', 'titel', 'typ', 'status', 'erstellt', 'geaendert', 'herkunft'];

function wissen_json($wert) {
    // Wirft bei ungültigem UTF-8 eine Exception, statt still einen leeren Wert zu schreiben.
    return json_encode($wert, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
}

// Titel -> ID (^[a-z0-9_]{1,80}$), eindeutig gegenüber $vergeben (_2, _3, ...).
function wissen_slug($titel, array $vergeben) {
    $s = strtr($titel, ['ä' => 'ae', 'ö' => 'oe', 'ü' => 'ue', 'ß' => 'ss', 'Ä' => 'ae', 'Ö' => 'oe', 'Ü' => 'ue', 'ẞ' => 'ss']);
    // Akzente selbst entfernen, damit Windows- und Linux-iconv dasselbe liefern.
    $s = strtr($s, ['à' => 'a', 'á' => 'a', 'â' => 'a', 'ã' => 'a', 'å' => 'a', 'ç' => 'c', 'è' => 'e', 'é' => 'e', 'ê' => 'e', 'ë' => 'e',
        'ì' => 'i', 'í' => 'i', 'î' => 'i', 'ï' => 'i', 'ñ' => 'n', 'ò' => 'o', 'ó' => 'o', 'ô' => 'o', 'õ' => 'o', 'ù' => 'u', 'ú' => 'u',
        'û' => 'u', 'ý' => 'y', 'ÿ' => 'y', 'À' => 'a', 'Á' => 'a', 'Â' => 'a', 'Ã' => 'a', 'Å' => 'a', 'Ç' => 'c', 'È' => 'e', 'É' => 'e',
        'Ê' => 'e', 'Ë' => 'e', 'Ì' => 'i', 'Í' => 'i', 'Î' => 'i', 'Ï' => 'i', 'Ñ' => 'n', 'Ò' => 'o', 'Ó' => 'o', 'Ô' => 'o', 'Õ' => 'o',
        'Ù' => 'u', 'Ú' => 'u', 'Û' => 'u', 'Ý' => 'y', 'ø' => 'o', 'Ø' => 'o', 'æ' => 'ae', 'Æ' => 'ae', 'œ' => 'oe', 'Œ' => 'oe']);
    $t = @iconv('UTF-8', 'ASCII//TRANSLIT', $s);
    if ($t !== false) $s = $t;
    $s = strtolower($s);
    $s = trim(preg_replace('/[^a-z0-9]+/', '_', $s), '_');
    if ($s === '') $s = 'knoten';
    $s = rtrim(substr($s, 0, 80), '_');
    if ($s === '') $s = 'knoten';
    $id = $s;
    for ($n = 2; in_array($id, $vergeben, true); $n++) {
        $zusatz = '_' . $n;
        $id = rtrim(substr($s, 0, 80 - strlen($zusatz)), '_') . $zusatz;
    }
    return $id;
}

// Eindeutige Ziel-IDs aller [[id]] und [[id|Text]] in Reihenfolge des ersten Auftretens.
function wissen_wikilinks($rumpf) {
    $ids = [];
    if (preg_match_all('/\[\[([a-z0-9_]{1,80})(?:\|[^\]\n]*)?\]\]/', $rumpf, $m)) {
        foreach ($m[1] as $id) if (!in_array($id, $ids, true)) $ids[] = $id;
    }
    return $ids;
}

// ---- Frontmatter ----
// Der Leser versteht, was die App schreibt (JSON-Werte), und die YAML-Teilmenge, die man von Hand oder in Obsidian
// schreibt: BOM, Leerzeichen nach ---, Kommentare (# …), Text mit und ohne Anführungszeichen, true/false/null, Zahlen,
// Flusslisten [a, b], Blocklisten aus Werten und Blocklisten aus einstufigen Abbildungen (- ziel: x / von: … / datum: …).
// Zeilen, die er nicht versteht, landen in 'unklar'; dann verweigern alle Schreibwege (wissen_kopf_sicher).

// Ohne Kommentar: YAML beginnt einen Kommentar mit # am Anfang oder nach Leerraum.
function wissen_fm_ohne_kommentar($t) {
    if ($t !== '' && $t[0] === '#') return '';
    return preg_match('/^(.*?)[ \t]+#/s', $t, $m) ? rtrim($m[1]) : $t;
}

// Rest nach einem Wert: leer oder Kommentar.
function wissen_fm_rest_ok($rest) {
    $rest = trim($rest);
    return $rest === '' || $rest[0] === '#';
}

// Ungequoteter Wert -> true/false/null/Zahl/Text. Zahlen nur, wenn sie unverändert zurückgeschrieben würden (1.10 bleibt Text).
function wissen_fm_bar($t) {
    if (in_array($t, ['true', 'True', 'TRUE'], true)) return true;
    if (in_array($t, ['false', 'False', 'FALSE'], true)) return false;
    if (in_array($t, ['null', 'Null', 'NULL', '~'], true)) return null;
    if (is_numeric($t)) {
        $j = json_decode($t, true);
        if ((is_int($j) || is_float($j)) && wissen_json($j) === $t) return $j;
    }
    return $t;
}

// Flussliste [a, "b c", 'd'] aus einfachen Werten (nichts Verschachteltes). Rückgabe [ok, wert].
function wissen_fm_fluss($t) {
    $teile = [];
    $akt = '';
    $n = strlen($t);
    $ende = -1;
    for ($i = 1; $i < $n;) {
        $ch = $t[$i];
        if ($ch === '"' || $ch === "'") {
            $re = $ch === '"' ? '/\G"(?:[^"\\\\]|\\\\.)*"/s' : "/\\G'(?:[^']|'')*'/s";
            if (!preg_match($re, $t, $m, 0, $i)) return [false, null];
            $akt .= $m[0];
            $i += strlen($m[0]);
            continue;
        }
        if ($ch === '[' || $ch === '{' || $ch === '}') return [false, null];
        if ($ch === ']') { $teile[] = $akt; $ende = $i; break; }
        if ($ch === ',') { $teile[] = $akt; $akt = ''; } else { $akt .= $ch; }
        $i++;
    }
    if ($ende < 0 || !wissen_fm_rest_ok(substr($t, $ende + 1))) return [false, null];
    if (count($teile) > 1 && trim(end($teile)) === '') array_pop($teile);   // [a, b,]
    if (count($teile) === 1 && trim($teile[0]) === '') return [true, []];
    $aus = [];
    foreach ($teile as $teil) {
        if (trim($teil) === '') return [false, null];
        $tt = trim($teil);   // ungequoteter Eintrag mit " #": Kommentar oder Inhalt? Nicht raten.
        if ($tt[0] !== '"' && $tt[0] !== "'" && preg_match('/(^|[ \t])#/', $tt)) return [false, null];
        $w = wissen_fm_skalar($teil);
        if (!$w[0]) return $w;
        $aus[] = $w[1];
    }
    return [true, $aus];
}

// Ein Wert hinter "schluessel:" oder "- ". $text: immer Text (außer in Anführungszeichen). Rückgabe [ok, wert].
function wissen_fm_skalar($roh, $text = false) {
    $t = trim($roh);
    if ($t === '') return [true, ''];
    $c = $t[0];
    if ($c === '"') {
        if (!preg_match('/^"(?:[^"\\\\]|\\\\.)*"/s', $t, $m) || !wissen_fm_rest_ok(substr($t, strlen($m[0])))) return [false, null];
        $j = json_decode($m[0], true);
        return is_string($j) ? [true, $j] : [false, null];
    }
    if ($c === "'") {
        if (!preg_match("/^'((?:[^']|'')*)'/s", $t, $m) || !wissen_fm_rest_ok(substr($t, strlen($m[0])))) return [false, null];
        return [true, str_replace("''", "'", $m[1])];
    }
    if ($text) return [true, wissen_fm_ohne_kommentar($t)];
    if ($c === '[' || $c === '{') {
        // So schreibt die App (JSON); # darf dann auch in Texten stehen.
        $j = json_decode($t, true);
        if (is_array($j)) return [true, $j];
        $o = wissen_fm_ohne_kommentar($t);
        $j = json_decode($o, true);
        if (is_array($j)) return [true, $j];
        return $c === '[' ? wissen_fm_fluss($t) : [false, null];
    }
    if (in_array($c, ['|', '>', '&', '*', '!', '%', '@', '`'], true)) return [false, null];   // YAML-Mittel, die der Leser nicht kennt
    return [true, wissen_fm_bar(wissen_fm_ohne_kommentar($t))];
}

const WISSEN_FM_SCHLUESSEL_RE = '/^([A-Za-z_][A-Za-z0-9_-]*):(?:[ \t]+(.*))?$/s';
// Listen, deren Einträge stets Text sind (nie Abbildungen, auch wenn ein Doppelpunkt darin steht).
const WISSEN_FM_TEXTLISTEN = ['tags', 'verweise'];

// Text -> ['kopf' => array, 'rumpf' => string, 'unklar' => [Zeilen]]. Ohne Kopfblock: kopf leer, rumpf = ganzer Text.
function wissen_fm_lesen($text) {
    if (!preg_match('/\A(?:\xEF\xBB\xBF)?---[ \t]*\r?\n/', $text, $m)) return ['kopf' => [], 'rumpf' => $text, 'unklar' => []];
    $pos = strlen($m[0]);
    $zeilen = [];
    $rumpf = null;
    while ($pos < strlen($text)) {
        $ende = strpos($text, "\n", $pos);
        $zeile = $ende === false ? substr($text, $pos) : substr($text, $pos, $ende - $pos);
        $pos = $ende === false ? strlen($text) : $ende + 1;
        if (rtrim($zeile, "\r \t") === '---') { $rumpf = substr($text, $pos); break; }
        $zeilen[] = rtrim($zeile, "\r");
    }
    // Nie geschlossen: kein Kopf, alles ist Rumpf; Schreiben wird verweigert, damit kein zweiter Kopf entsteht.
    if ($rumpf === null) return ['kopf' => [], 'rumpf' => $text, 'unklar' => ['--- (Kopfdaten ohne schließendes ---)']];
    $kopf = [];
    $unklar = [];
    $schluessel = null;   // Schlüssel, unter dem eine Blockliste stehen darf (Wert war leer)
    $strich = -1;         // Einrückung der "-" dieser Liste (alle gleich)
    $eintrag = null;      // Index des laufenden Abbildungs-Eintrags in dieser Liste
    $spalte = -1;         // Spalte der Schlüssel in diesem Eintrag (alle gleich)
    foreach ($zeilen as $z) {
        $ohne = ltrim($z, " \t");
        if ($ohne === '' || $ohne[0] === '#') continue;   // Leerzeile, Kommentar
        $einzug = strlen($z) - strlen($ohne);
        if ($schluessel !== null && ($strich < 0 || $einzug === $strich) && preg_match('/^-(?:[ \t]+(.*))?$/s', $ohne, $m)) {
            $inhalt = isset($m[1]) ? $m[1] : '';
            if (!is_array($kopf[$schluessel])) $kopf[$schluessel] = [];
            $strich = $einzug;
            $eintrag = null;
            $textliste = in_array($schluessel, WISSEN_FM_TEXTLISTEN, true);
            if (!$textliste && preg_match(WISSEN_FM_SCHLUESSEL_RE, $inhalt, $mm)) {
                $w = wissen_fm_skalar(isset($mm[2]) ? $mm[2] : '');
                if (!$w[0]) { $unklar[] = $z; continue; }
                $kopf[$schluessel][] = [$mm[1] => $w[1]];
                $eintrag = count($kopf[$schluessel]) - 1;
                $spalte = $einzug + strlen($ohne) - strlen($inhalt);
            } else {
                $w = wissen_fm_skalar($inhalt, $textliste && $inhalt !== '' && $inhalt[0] !== '[' && $inhalt[0] !== '{');
                if (!$w[0]) { $unklar[] = $z; continue; }
                $kopf[$schluessel][] = $w[1];
            }
            continue;
        }
        if ($eintrag !== null && $einzug === $spalte && preg_match(WISSEN_FM_SCHLUESSEL_RE, $ohne, $m)) {
            $w = wissen_fm_skalar(isset($m[2]) ? $m[2] : '');
            if (!$w[0]) { $unklar[] = $z; continue; }
            $kopf[$schluessel][$eintrag][$m[1]] = $w[1];
            continue;
        }
        if ($einzug === 0 && preg_match('/^([^\s:#\-][^:]*):(?:[ \t]+(.*)|[ \t]*)$/s', $z, $m)) {
            $k = $m[1];
            $roh = isset($m[2]) ? $m[2] : '';
            $eintrag = null;
            $strich = -1;
            if (wissen_fm_ohne_kommentar(trim($roh)) === '') { $kopf[$k] = ''; $schluessel = $k; continue; }
            $schluessel = null;
            $w = wissen_fm_skalar($roh, in_array($k, WISSEN_FM_TEXT, true));
            if (!$w[0]) { $unklar[] = $z; unset($kopf[$k]); continue; }
            $kopf[$k] = $w[1];
            continue;
        }
        // Nicht verstanden (tiefere Verschachtelung, Blocktext, Fortsetzungszeile …): festhalten, nichts raten.
        $unklar[] = $z;
        $schluessel = null;
        $eintrag = null;
    }
    return ['kopf' => $kopf, 'rumpf' => $rumpf, 'unklar' => $unklar];
}

// Kopfdaten mit unverstandenen Zeilen werden nie neu geschrieben (sie gingen sonst still verloren).
function wissen_kopf_sicher(array $k) {
    if (empty($k['unklar'])) return;
    throw new WissenFehler(422, 'Die Kopfdaten dieses Knotens wurden von Hand bearbeitet und enthalten Zeilen, die die App nicht versteht: '
        . implode(' | ', array_map(function ($z) { return mb_substr(trim($z), 0, 120); }, array_slice($k['unklar'], 0, 5)))
        . '. Bitte die Datei prüfen und von Hand berichtigen; gespeichert wurde nichts.', ['unklar' => $k['unklar']]);
}

function wissen_fm_zeile($schluessel, $wert) {
    if ($schluessel === 'verbindungen' && is_array($wert) && $wert) {
        $s = "verbindungen:\n";
        foreach ($wert as $v) $s .= '  - ' . wissen_json($v) . "\n";
        return $s;
    }
    if ($schluessel === 'titel' || is_array($wert) || is_bool($wert) || is_int($wert) || is_float($wert) || $wert === null) {
        return $schluessel . ': ' . wissen_json($wert) . "\n";
    }
    $w = (string)$wert;
    // Ohne Anführungszeichen nur, wenn der Leser genau diesen Text zurückliest und YAML ihn ebenso als Text sieht;
    // sonst (mehrzeilig, Kommentarzeichen, ": ", Sonderzeichen am Anfang, true/null/Zahl …) als JSON sichern.
    $zurueck = wissen_fm_skalar($w, in_array($schluessel, WISSEN_FM_TEXT, true));
    $frei = $w !== '' && strpbrk($w, "\r\n\t") === false && $w === trim($w) && strpos("\"'[]{}#&*!|>%@`,?:-", $w[0]) === false
        && strpos($w, ': ') === false && strpos($w, ' #') === false && substr($w, -1) !== ':'
        && !is_numeric($w) && $zurueck[0] && $zurueck[1] === $w && wissen_fm_bar($w) === $w;
    return $schluessel . ': ' . ($frei ? $w : wissen_json($w)) . "\n";
}

function wissen_fm_schreiben(array $kopf, $rumpf) {
    $s = "---\n";
    foreach (WISSEN_FM_SCHLUESSEL as $k) if (array_key_exists($k, $kopf)) $s .= wissen_fm_zeile($k, $kopf[$k]);
    foreach ($kopf as $k => $w) if (!in_array($k, WISSEN_FM_SCHLUESSEL, true)) $s .= wissen_fm_zeile((string)$k, $w);
    return $s . "---\n" . $rumpf;
}

// ---------------------------------------------------------------------------
// Ablage
// ---------------------------------------------------------------------------

const WISSEN_MAX_TEXT = 200000;

class WissenFehler extends Exception {
    public $http;
    public $daten;
    public function __construct($http, $meldung, $daten = null) {
        parent::__construct($meldung);
        $this->http = $http;
        $this->daten = $daten;
    }
}

function wissen_jetzt($format = 'Y-m-d\TH:i') {
    $d = new DateTime('now', new DateTimeZone('Europe/Berlin'));
    return $d->format($format);
}

function wissen_ordner() {
    $o = getenv('WISSEN_ORDNER');
    if ($o === false || $o === '') {
        $pw = function_exists('posix_getpwuid') ? posix_getpwuid(posix_geteuid()) : false;
        $home = $pw ? $pw['dir'] : getenv('HOME');
        $o = rtrim((string)$home, '/\\') . '/wissen';
    }
    $o = rtrim($o, '/\\');
    foreach ([$o, $o . '/knoten', $o . '/medien', $o . '/papierkorb'] as $d) {
        if (!is_dir($d)) {
            if (!@mkdir($d, 0700, true) && !is_dir($d)) throw new RuntimeException('Ordner nicht anlegbar: ' . $d);
        }
    }
    return $o;
}

function wissen_id_pruefen($id) {
    if (!is_string($id) || !preg_match('/^[a-z0-9_]{1,80}$/', $id)) throw new WissenFehler(400, 'Ungültige ID');
    return $id;
}

function wissen_stand($inhalt) {
    return substr(sha1($inhalt), 0, 16);
}

// Führt $f unter exklusiver Sperre aus; verschachtelte Aufrufe teilen sich die Sperre.
function wissen_gesperrt($f) {
    static $tiefe = 0, $h = null;
    if ($tiefe === 0) {
        $h = fopen(wissen_ordner() . '/.sperre', 'c');
        if (!$h || !flock($h, LOCK_EX)) throw new RuntimeException('Sperre nicht erhältlich');
    }
    $tiefe++;
    try {
        return $f();
    } finally {
        $tiefe--;
        if ($tiefe === 0) { flock($h, LOCK_UN); fclose($h); $h = null; }
    }
}

// Temp-Datei, dann rename, dann chmod 0600.
function wissen_schreibe($pfad, $inhalt) {
    $tmp = $pfad . '.tmp' . bin2hex(random_bytes(4));
    if (file_put_contents($tmp, $inhalt) === false) throw new RuntimeException('Schreiben fehlgeschlagen: ' . basename($pfad));
    if (!@rename($tmp, $pfad)) {
        // rename ersetzt das Ziel (Linux und Windows); das Ziel wird nie vorab gelöscht.
        // Windows: rename scheitert gelegentlich kurz (Dateisperre); höchstens 5 Versuche im Abstand von 20 ms.
        $ok = false;
        for ($i = 0; $i < 5 && !$ok; $i++) {
            if ($i > 0) usleep(20000);
            $ok = @rename($tmp, $pfad);
        }
        if (!$ok) { @unlink($tmp); throw new RuntimeException('rename fehlgeschlagen: ' . basename($pfad)); }
    }
    @chmod($pfad, 0600);
}

function wissen_protokoll($quelle, $aktion, $id) {
    $zeile = wissen_json(['zeit' => wissen_jetzt('Y-m-d\TH:i:s'), 'quelle' => $quelle, 'aktion' => $aktion, 'id' => $id]) . "\n";
    $p = wissen_ordner() . '/protokoll.jsonl';
    $neu = !file_exists($p);
    file_put_contents($p, $zeile, FILE_APPEND | LOCK_EX);
    if ($neu) @chmod($p, 0600);
}

function wissen_text_pruefen($text, $was) {
    if (!is_string($text)) throw new WissenFehler(400, $was . ' muss Text sein');
    if (!mb_check_encoding($text, 'UTF-8')) throw new WissenFehler(400, $was . ': ungültiges UTF-8');
    if (mb_strlen($text) > WISSEN_MAX_TEXT) throw new WissenFehler(413, $was . ' zu lang');
    return $text;
}

function wissen_liste_pruefen($wert, $was) {
    if (!is_array($wert)) throw new WissenFehler(400, $was . ' muss eine Liste sein');
    $aus = [];
    foreach ($wert as $v) {
        if (!is_string($v) || $v === '' || mb_strlen($v) > 200) throw new WissenFehler(400, $was . ': ungültiger Eintrag');
        $aus[] = $v;
    }
    return $aus;
}

function wissen_knoten_pfad($id) {
    return wissen_ordner() . '/knoten/' . wissen_id_pruefen($id) . '.md';
}

function wissen_knoten_lesen($id) {
    $p = wissen_knoten_pfad($id);
    $inhalt = is_file($p) ? file_get_contents($p) : false;
    if ($inhalt === false) throw new WissenFehler(404, 'Knoten nicht gefunden');
    $fm = wissen_fm_lesen($inhalt);
    return ['kopf' => $fm['kopf'], 'rumpf' => $fm['rumpf'], 'stand' => wissen_stand($inhalt), 'unklar' => $fm['unklar']];
}

function wissen_ids() {
    $ids = [];
    foreach (glob(wissen_ordner() . '/knoten/*.md') ?: [] as $f) {
        $n = basename($f, '.md');
        if (preg_match('/^[a-z0-9_]{1,80}$/', $n)) $ids[] = $n;
    }
    sort($ids);
    return $ids;
}

// Alle IDs, die nicht neu vergeben werden dürfen: lebende Knoten, Knoten im Papierkorb, verwaiste Medien- und Tab-Ordner.
// Papierkorb-Namen: <JJJJMMTT_hhmmss>_<id>[_n].md; weil eine ID selbst auf _2 enden kann, gelten beide Lesarten als vergeben.
function wissen_ids_vergeben() {
    $o = wissen_ordner();
    $ids = wissen_ids();
    foreach (glob($o . '/papierkorb/*.md') ?: [] as $f) {
        if (!preg_match('/^\d{8}_\d{6}_([a-z0-9_]{1,80})\.md$/', basename($f), $m)) continue;
        $ids[] = $m[1];
        if (preg_match('/^(.+)_\d+$/', $m[1], $mm)) $ids[] = $mm[1];
    }
    foreach (array_merge(glob($o . '/medien/*', GLOB_ONLYDIR) ?: [], glob($o . '/knoten/*', GLOB_ONLYDIR) ?: []) as $d) {
        if (preg_match('/^[a-z0-9_]{1,80}$/', basename($d))) $ids[] = basename($d);
    }
    return array_values(array_unique($ids));
}

// ---- Index ----

function wissen_kurz($rumpf) {
    $t = strtr(mb_substr($rumpf, 0, 1500), ['#' => '', '*' => '', '_' => '', '>' => '', '[' => '', ']' => '', '(' => '', ')' => '', '!' => '']);
    $c = preg_replace('/\s+/u', ' ', $t);
    if ($c === null) $c = $t;
    return mb_substr(trim($c), 0, 300);
}

function wissen_ziele($kopf, $rumpf) {
    $z = [];
    if (isset($kopf['verbindungen']) && is_array($kopf['verbindungen'])) {
        foreach ($kopf['verbindungen'] as $v) if (is_array($v) && isset($v['ziel']) && is_string($v['ziel']) && !in_array($v['ziel'], $z, true)) $z[] = $v['ziel'];
    }
    foreach (wissen_wikilinks($rumpf) as $w) if (!in_array($w, $z, true)) $z[] = $w;
    return $z;
}

// Ziele der Verbindungen mit von: claude (eindeutig, in Reihenfolge).
function wissen_von_claude($kopf) {
    $z = [];
    if (isset($kopf['verbindungen']) && is_array($kopf['verbindungen'])) {
        foreach ($kopf['verbindungen'] as $v) if (is_array($v) && isset($v['von'], $v['ziel']) && $v['von'] === 'claude' && is_string($v['ziel']) && !in_array($v['ziel'], $z, true)) $z[] = $v['ziel'];
    }
    return $z;
}

// Verbindungen aus dem Kopf mit Herkunft und Grund, je Ziel die erste (für Linienfarbe und Grund im Netz).
function wissen_kanten($kopf) {
    $aus = [];
    $gesehen = [];
    foreach (isset($kopf['verbindungen']) && is_array($kopf['verbindungen']) ? $kopf['verbindungen'] : [] as $v) {
        if (!is_array($v) || !isset($v['ziel']) || !is_string($v['ziel']) || isset($gesehen[$v['ziel']])) continue;
        $gesehen[$v['ziel']] = true;
        $aus[] = ['ziel' => $v['ziel'], 'von' => isset($v['von']) && is_string($v['von']) ? $v['von'] : '',
            'begruendung' => isset($v['begruendung']) && is_string($v['begruendung']) ? $v['begruendung'] : ''];
    }
    return $aus;
}

function wissen_index_eintrag($id, $kopf, $rumpf) {
    $str = function ($k, $std) use ($kopf) { return isset($kopf[$k]) && is_string($kopf[$k]) ? $kopf[$k] : $std; };
    return [
        'id' => $id,
        'titel' => $str('titel', $id),
        'typ' => $str('typ', 'idee'),
        'status' => $str('status', 'keim'),
        'tags' => isset($kopf['tags']) && is_array($kopf['tags']) ? array_values($kopf['tags']) : [],
        'verbindungen' => wissen_ziele($kopf, $rumpf),
        'von_claude' => wissen_von_claude($kopf),
        'kanten' => wissen_kanten($kopf),
        'erstellt' => $str('erstellt', ''),
        'geaendert' => $str('geaendert', ''),
        'bearbeitet' => isset($kopf['bearbeitet']) ? (bool)$kopf['bearbeitet'] : true,
        'kurz' => wissen_kurz($rumpf),
    ];
}

// Wikilinks auf Knoten, die es nicht (mehr) gibt, zählen nicht als Verbindung: aus „verbindungen“ fallen Ziele, die weder
// existieren noch im Kopf stehen (dort stehende Ziele bleiben, bis sie gelöst werden). Zustandslos, also auch für ältere Indexdateien.
function wissen_index_bereinigen(array $liste) {
    $da = [];
    foreach ($liste as $e) if (is_array($e) && isset($e['id']) && is_string($e['id'])) $da[$e['id']] = true;
    foreach ($liste as $i => $e) {
        if (!is_array($e) || !isset($e['verbindungen']) || !is_array($e['verbindungen'])) continue;   // handbearbeiteter Index: so lassen
        $kopfziele = [];
        foreach (isset($e['kanten']) && is_array($e['kanten']) ? $e['kanten'] : [] as $k) if (is_array($k) && isset($k['ziel']) && is_string($k['ziel'])) $kopfziele[$k['ziel']] = true;
        $liste[$i]['verbindungen'] = array_values(array_filter($e['verbindungen'], function ($z) use ($da, $kopfziele) {
            return !is_string($z) || isset($da[$z]) || isset($kopfziele[$z]);
        }));
    }
    return $liste;
}

function wissen_index_sortieren(array $liste) {
    usort($liste, function ($a, $b) {
        $c = strcmp($b['geaendert'], $a['geaendert']);
        return $c !== 0 ? $c : strcmp($a['id'], $b['id']);
    });
    return array_values($liste);
}

function wissen_index_speichern(array $liste) {
    wissen_schreibe(wissen_ordner() . '/index.json', wissen_json(wissen_index_sortieren($liste)));
}

function wissen_index() {
    return wissen_gesperrt(function () {
        $o = wissen_ordner();
        $ip = $o . '/index.json';
        clearstatcache();
        $veraltet = !is_file($ip);
        $dateien = glob($o . '/knoten/*.md') ?: [];
        if (!$veraltet) {
            $it = filemtime($ip);
            // Der Ordner wird neuer, wenn draußen eine Datei gelöscht, umbenannt oder mit altem Zeitstempel kopiert wird.
            if (filemtime($o . '/knoten') > $it) $veraltet = true;
            foreach ($dateien as $f) if (!$veraltet && filemtime($f) > $it) $veraltet = true;
        }
        if (!$veraltet) {
            $liste = json_decode((string)file_get_contents($ip), true);
            // Andere Anzahl als Dateien: in derselben Sekunde außerhalb der App gelöscht oder hinzugefügt.
            // Einträge ohne „kanten“ stammen aus einer älteren Fassung: neu aufbauen.
            if (is_array($liste) && count($liste) === count(wissen_ids()) && (!$liste || (is_array($liste[0]) && array_key_exists('kanten', $liste[0])))) return wissen_index_bereinigen($liste);
        }
        $liste = [];
        foreach (wissen_ids() as $id) {
            $fm = wissen_fm_lesen((string)file_get_contents($o . '/knoten/' . $id . '.md'));
            $liste[] = wissen_index_eintrag($id, $fm['kopf'], $fm['rumpf']);
        }
        $liste = wissen_index_bereinigen(wissen_index_sortieren($liste));
        wissen_index_speichern($liste);
        return $liste;
    });
}

// Setzt oder entfernt (Kopf null) einen Eintrag. Der Index wird vorher auf Aktualität geprüft (wissen_index).
function wissen_index_fortschreiben($id, $kopf, $rumpf) {
    $liste = array_values(array_filter(wissen_index(), function ($e) use ($id) { return $e['id'] !== $id; }));
    if ($kopf !== null) $liste[] = wissen_index_eintrag($id, $kopf, $rumpf);
    wissen_index_speichern($liste);
}

// ---- Knoten schreiben ----

function wissen_kopf_pruefen(array $f) {
    if (array_key_exists('typ', $f) && (!is_string($f['typ']) || !in_array($f['typ'], WISSEN_TYPEN, true))) throw new WissenFehler(400, 'Ungültiger Typ');
    if (array_key_exists('status', $f) && (!is_string($f['status']) || !in_array($f['status'], WISSEN_STATUS, true))) throw new WissenFehler(400, 'Ungültiger Status');
    if (array_key_exists('titel', $f) && (!is_string($f['titel']) || trim($f['titel']) === '' || mb_strlen($f['titel']) > 200)) throw new WissenFehler(400, 'Titel fehlt oder ist zu lang');
    foreach (['tags', 'verweise'] as $k) if (array_key_exists($k, $f)) wissen_liste_pruefen($f[$k], $k);
    if (array_key_exists('bearbeitet', $f) && !is_bool($f['bearbeitet'])) throw new WissenFehler(400, 'bearbeitet muss wahr oder falsch sein');
}

function wissen_verbindungen_pruefen($liste) {
    if (!is_array($liste)) throw new WissenFehler(400, 'verbindungen muss eine Liste sein');
    $aus = [];
    foreach ($liste as $v) {
        if (!is_array($v) || !isset($v['ziel'])) throw new WissenFehler(400, 'Ungültige Verbindung');
        wissen_id_pruefen($v['ziel']);
        $aus[] = ['ziel' => $v['ziel'], 'von' => isset($v['von']) ? (string)$v['von'] : 'web',
            'begruendung' => isset($v['begruendung']) ? mb_substr((string)$v['begruendung'], 0, 1000) : '',
            'datum' => isset($v['datum']) ? (string)$v['datum'] : wissen_jetzt('Y-m-d')];
    }
    return $aus;
}

function wissen_knoten_anlegen(array $felder, $quelle) {
    $titel = isset($felder['titel']) ? $felder['titel'] : '';
    $typ = isset($felder['typ']) ? $felder['typ'] : 'idee';
    $status = isset($felder['status']) ? $felder['status'] : 'keim';
    wissen_kopf_pruefen(['titel' => $titel, 'typ' => $typ, 'status' => $status]
        + array_intersect_key($felder, ['tags' => 1, 'verweise' => 1, 'bearbeitet' => 1]));
    $titel = trim($titel);
    $rumpf = wissen_text_pruefen(isset($felder['rumpf']) ? $felder['rumpf'] : '', 'Text');
    $gespraech = isset($felder['gespraech']) && $felder['gespraech'] !== '' ? wissen_text_pruefen($felder['gespraech'], 'Gespräch') : null;
    $herkunft = isset($felder['herkunft']) ? $felder['herkunft'] : (in_array($quelle, WISSEN_HERKUNFT, true) ? $quelle : 'web');
    if (!in_array($herkunft, WISSEN_HERKUNFT, true)) throw new WissenFehler(400, 'Ungültige Herkunft');
    $jetzt = wissen_jetzt();
    $kopf = [
        'titel' => $titel, 'typ' => $typ, 'status' => $status,
        'tags' => wissen_liste_pruefen(isset($felder['tags']) ? $felder['tags'] : [], 'tags'),
        'erstellt' => $jetzt, 'geaendert' => $jetzt, 'herkunft' => $herkunft,
        'bearbeitet' => isset($felder['bearbeitet']) ? (bool)$felder['bearbeitet'] : true,
        'verweise' => wissen_liste_pruefen(isset($felder['verweise']) ? $felder['verweise'] : [], 'verweise'),
        'verbindungen' => wissen_verbindungen_pruefen(isset($felder['verbindungen']) ? $felder['verbindungen'] : []),
    ];
    return wissen_gesperrt(function () use ($kopf, $rumpf, $gespraech, $titel, $quelle) {
        wissen_index();
        $id = wissen_slug($titel, wissen_ids_vergeben());
        $kopf = array_merge(['id' => $id], $kopf);
        $inhalt = wissen_fm_schreiben($kopf, $rumpf);
        wissen_schreibe(wissen_knoten_pfad($id), $inhalt);
        wissen_index_fortschreiben($id, $kopf, $rumpf);
        wissen_protokoll($quelle, 'anlegen', $id);
        if ($gespraech !== null) wissen_tab_ablegen($id, 'gespraech', 'Gespräch', $gespraech, $quelle);
        return ['id' => $id, 'stand' => wissen_stand($inhalt)];
    });
}

function wissen_konflikt($id, $stand) {
    $k = wissen_knoten_lesen($id);
    if ($k['stand'] !== $stand) {
        $k['id'] = $id;
        throw new WissenFehler(409, 'Der Knoten wurde inzwischen geändert', $k);
    }
    return $k;
}

function wissen_knoten_speichern($id, array $kopf_neu, $rumpf, $stand, $quelle) {
    wissen_id_pruefen($id);
    wissen_kopf_pruefen($kopf_neu);
    if ($rumpf !== null) wissen_text_pruefen($rumpf, 'Text');
    return wissen_gesperrt(function () use ($id, $kopf_neu, $rumpf, $stand, $quelle) {
        wissen_index();
        $k = wissen_konflikt($id, $stand);
        wissen_kopf_sicher($k);
        $kopf = $k['kopf'];
        foreach (['titel', 'typ', 'status', 'bearbeitet'] as $f) if (array_key_exists($f, $kopf_neu)) $kopf[$f] = $f === 'bearbeitet' ? (bool)$kopf_neu[$f] : $kopf_neu[$f];
        if (array_key_exists('titel', $kopf_neu)) $kopf['titel'] = trim($kopf['titel']);
        foreach (['tags', 'verweise'] as $f) if (array_key_exists($f, $kopf_neu)) $kopf[$f] = wissen_liste_pruefen($kopf_neu[$f], $f);
        $kopf['id'] = $id;
        $kopf['geaendert'] = wissen_jetzt();
        $text = $rumpf === null ? $k['rumpf'] : $rumpf;
        $inhalt = wissen_fm_schreiben($kopf, $text);
        wissen_schreibe(wissen_knoten_pfad($id), $inhalt);
        wissen_index_fortschreiben($id, $kopf, $text);
        wissen_protokoll($quelle, 'speichern', $id);
        return wissen_stand($inhalt);
    });
}

function wissen_kopf_ablegen($id, $kopf, $rumpf, $quelle, $aktion) {
    $kopf['geaendert'] = wissen_jetzt();
    $inhalt = wissen_fm_schreiben($kopf, $rumpf);
    wissen_schreibe(wissen_knoten_pfad($id), $inhalt);
    wissen_index_fortschreiben($id, $kopf, $rumpf);
    wissen_protokoll($quelle, $aktion, $id);
    return wissen_stand($inhalt);
}

// Das Ziel muss nicht existieren; die Oberfläche markiert fehlende Ziele.
function wissen_verbindung_setzen($id, $ziel, $von, $begruendung, $quelle) {
    wissen_id_pruefen($id);
    wissen_id_pruefen($ziel);
    $v = wissen_verbindungen_pruefen([['ziel' => $ziel, 'von' => $von, 'begruendung' => $begruendung]])[0];
    return wissen_gesperrt(function () use ($id, $ziel, $v, $quelle) {
        wissen_index();
        $k = wissen_knoten_lesen($id);
        wissen_kopf_sicher($k);
        $kopf = $k['kopf'];
        $liste = [];
        foreach (isset($kopf['verbindungen']) && is_array($kopf['verbindungen']) ? $kopf['verbindungen'] : [] as $e) {
            if (!(is_array($e) && isset($e['ziel']) && $e['ziel'] === $ziel)) $liste[] = $e;
        }
        $liste[] = $v;
        $kopf['verbindungen'] = $liste;
        return wissen_kopf_ablegen($id, $kopf, $k['rumpf'], $quelle, 'verbinden');
    });
}

// Von Reinhard im Netz gezeichnet: Quelle und Ziel müssen existieren, keine Verbindung mit sich selbst.
// Erneut gezeichnet (etwa mit Grund) ersetzt sie die bisherige Verbindung zum selben Ziel.
function wissen_verbindung_zeichnen($id, $ziel, $begruendung) {
    wissen_id_pruefen($id);
    wissen_id_pruefen($ziel);
    if ($id === $ziel) throw new WissenFehler(400, 'Ein Knoten kann nicht mit sich selbst verbunden werden');
    if (!is_string($begruendung)) throw new WissenFehler(400, 'Grund muss Text sein');
    if (wissen_fehlende([$id, $ziel])) throw new WissenFehler(404, 'Knoten nicht gefunden');
    return wissen_verbindung_setzen($id, $ziel, 'reinhard', trim($begruendung), 'web');
}

function wissen_verbindung_loesen($id, $ziel, $stand, $quelle) {
    wissen_id_pruefen($id);
    wissen_id_pruefen($ziel);
    return wissen_gesperrt(function () use ($id, $ziel, $stand, $quelle) {
        wissen_index();
        $k = wissen_konflikt($id, $stand);
        wissen_kopf_sicher($k);
        $kopf = $k['kopf'];
        $liste = [];
        foreach (isset($kopf['verbindungen']) && is_array($kopf['verbindungen']) ? $kopf['verbindungen'] : [] as $e) {
            if (!(is_array($e) && isset($e['ziel']) && $e['ziel'] === $ziel)) $liste[] = $e;
        }
        $kopf['verbindungen'] = $liste;
        return wissen_kopf_ablegen($id, $kopf, $k['rumpf'], $quelle, 'loesen');
    });
}

// ---- Stufe 2: Ergänzen, Eingang abschließen, Nachbarn, Doppelschutz ----

// Hängt Text an den Rumpf (nie ändern, nie löschen). bearbeitet bleibt unverändert.
// Der angehängte Text kommt zusätzlich als Dokument „Ergänzung aus dem Chat“ in den Claude-Tab: Verwirft Reinhard ihn
// in der Konfliktansicht („Meine behalten“), bleibt er dort erhalten.
function wissen_knoten_ergaenzen($id, $text, $quelle) {
    wissen_id_pruefen($id);
    $text = trim(wissen_text_pruefen($text, 'Text'));
    if ($text === '') throw new WissenFehler(400, 'Der Text zum Ergänzen ist leer');
    return wissen_gesperrt(function () use ($id, $text, $quelle) {
        wissen_index();
        $k = wissen_knoten_lesen($id);
        wissen_kopf_sicher($k);
        $alt = rtrim($k['rumpf']);
        $neu = ($alt === '' ? '' : $alt . "\n\n") . '## Ergänzung aus dem Chat (' . wissen_jetzt('Y-m-d') . ")\n\n" . $text . "\n";
        wissen_text_pruefen($neu, 'Text');
        // Erst die Kopie, dann der Knoten: scheitert das Schreiben des Knotens, ist der Text trotzdem gesichert.
        wissen_tab_ablegen($id, 'claude', 'Ergänzung aus dem Chat', $text . "\n", $quelle);
        return wissen_kopf_ablegen($id, $k['kopf'], $neu, $quelle, 'ergaenzen');
    });
}

// Schließt einen offenen Eingang (bearbeitet: false) ab; die Urnotiz bleibt unter "## Ursprüngliche Notiz" erhalten.
// $stand: der Stand, aus dem die Zusammenfassung entstand. Hat Reinhard die Notiz seither geändert, 409.
function wissen_eingang_abschliessen($id, array $felder, $stand, $quelle) {
    wissen_id_pruefen($id);
    if (!is_string($stand) || trim($stand) === '') throw new WissenFehler(400, 'stand fehlt');
    foreach (['titel', 'typ', 'zusammenfassung'] as $f) {
        if (!isset($felder[$f]) || !is_string($felder[$f]) || trim($felder[$f]) === '') throw new WissenFehler(400, $f . ' fehlt');
    }
    $titel = trim($felder['titel']);
    $zus = trim(wissen_text_pruefen($felder['zusammenfassung'], 'Zusammenfassung'));
    wissen_kopf_pruefen(['titel' => $titel, 'typ' => $felder['typ']] + array_intersect_key($felder, ['tags' => 1, 'verweise' => 1]));
    $tags = wissen_liste_pruefen(isset($felder['tags']) ? $felder['tags'] : [], 'tags');
    $verweise = wissen_liste_pruefen(isset($felder['verweise']) ? $felder['verweise'] : [], 'verweise');
    $neueV = wissen_verbindungen_pruefen(isset($felder['verbindungen']) ? $felder['verbindungen'] : []);
    foreach ($neueV as $i => $v) $neueV[$i]['von'] = 'claude';
    return wissen_gesperrt(function () use ($id, $titel, $felder, $stand, $zus, $tags, $verweise, $neueV, $quelle) {
        wissen_index();
        $k = wissen_knoten_lesen($id);
        wissen_kopf_sicher($k);
        $kopf = $k['kopf'];
        if (!array_key_exists('bearbeitet', $kopf) || $kopf['bearbeitet'] !== false) throw new WissenFehler(409, 'Der Knoten ist kein offener Eingang mehr');
        // Text in der Oberfläche geändert (bearbeitet bleibt dabei false): die Zusammenfassung passt nicht mehr.
        if ($k['stand'] !== trim($stand)) throw new WissenFehler(409, 'Die Notiz wurde inzwischen geändert. Mit knoten_lesen neu lesen.');
        $rumpf = $zus . "\n\n## Ursprüngliche Notiz\n\n" . $k['rumpf'];
        wissen_text_pruefen($rumpf, 'Text');
        $kopf['titel'] = $titel;
        $kopf['typ'] = $felder['typ'];
        $kopf['bearbeitet'] = true;
        foreach (['tags' => $tags, 'verweise' => $verweise] as $f => $neu) {
            $alt = isset($kopf[$f]) && is_array($kopf[$f]) ? array_values($kopf[$f]) : [];
            $kopf[$f] = array_values(array_unique(array_merge($alt, $neu)));
        }
        // Bestehende Verbindungen von anderen als claude bleiben unverändert (Claudes Eintrag entfällt); eigene Einträge von claude werden ersetzt.
        $ziele = array_column($neueV, 'ziel');
        $liste = [];
        $fremd = [];
        foreach (isset($kopf['verbindungen']) && is_array($kopf['verbindungen']) ? $kopf['verbindungen'] : [] as $e) {
            $trifft = is_array($e) && isset($e['ziel']) && in_array($e['ziel'], $ziele, true);
            if ($trifft && !(isset($e['von']) && $e['von'] === 'claude')) $fremd[$e['ziel']] = true;
            if (!$trifft || !(isset($e['von']) && $e['von'] === 'claude')) $liste[] = $e;
        }
        $neueV = array_values(array_filter($neueV, function ($v) use ($fremd) { return !isset($fremd[$v['ziel']]); }));
        $kopf['verbindungen'] = array_merge($liste, $neueV);
        return wissen_kopf_ablegen($id, $kopf, $rumpf, $quelle, 'eingang');
    });
}

// Ausgehende (Kopf, dann Wikilinks) und eingehende Verbindungen eines Knotens.
function wissen_nachbarn($id) {
    wissen_id_pruefen($id);
    return wissen_gesperrt(function () use ($id) {
        $index = [];
        foreach (wissen_index() as $e) $index[$e['id']] = $e;
        $k = wissen_knoten_lesen($id);
        $aus = [];
        $eintrag = function ($zid, $richtung, $von, $begr) use ($index) {
            $da = isset($index[$zid]);
            return ['id' => $zid, 'titel' => $da ? $index[$zid]['titel'] : $zid, 'typ' => $da ? $index[$zid]['typ'] : '',
                'richtung' => $richtung, 'von' => $von, 'begruendung' => $begr, 'fehlt' => !$da];
        };
        $gesehen = [];
        foreach (isset($k['kopf']['verbindungen']) && is_array($k['kopf']['verbindungen']) ? $k['kopf']['verbindungen'] : [] as $v) {
            if (!is_array($v) || !isset($v['ziel']) || !is_string($v['ziel']) || isset($gesehen[$v['ziel']])) continue;
            $gesehen[$v['ziel']] = true;
            if (!isset($index[$v['ziel']])) continue;   // Ziel gelöscht oder nie angelegt: keine Verbindung mehr
            $aus[] = $eintrag($v['ziel'], 'aus', isset($v['von']) && is_string($v['von']) ? $v['von'] : '', isset($v['begruendung']) && is_string($v['begruendung']) ? $v['begruendung'] : '');
        }
        foreach (wissen_wikilinks($k['rumpf']) as $w) {
            if (isset($gesehen[$w])) continue;
            $gesehen[$w] = true;
            if (!isset($index[$w])) continue;
            $aus[] = $eintrag($w, 'aus', 'reinhard', '');
        }
        $ein = [];
        foreach ($index as $oid => $e) {
            if ($oid === $id || !in_array($id, $e['verbindungen'], true)) continue;
            $von = 'reinhard';
            $begr = '';
            $o = wissen_knoten_lesen($oid);
            foreach (isset($o['kopf']['verbindungen']) && is_array($o['kopf']['verbindungen']) ? $o['kopf']['verbindungen'] : [] as $v) {
                if (is_array($v) && isset($v['ziel']) && $v['ziel'] === $id) {
                    $von = isset($v['von']) && is_string($v['von']) ? $v['von'] : '';
                    $begr = isset($v['begruendung']) && is_string($v['begruendung']) ? $v['begruendung'] : '';
                    break;
                }
            }
            $ein[] = $eintrag($oid, 'ein', $von, $begr);
        }
        return array_merge($aus, $ein);
    });
}

// Die IDs aus $ids, zu denen es keinen Knoten gibt (Eingabereihenfolge, eindeutig).
function wissen_fehlende(array $ids) {
    $da = array_flip(wissen_ids());
    $aus = [];
    foreach ($ids as $i) if (is_string($i) && !isset($da[$i]) && !in_array($i, $aus, true)) $aus[] = $i;
    return $aus;
}

// Schutz vor doppeltem Anlegen (unter der Sperre aufrufen): sucht diktierte Knoten (herkunft: diktat) mit gleichem Titel
// (ohne Groß- und Kleinschreibung), die höchstens $minuten alt sind, und vergleicht den ganzen Rumpf (ohne Leerraum am Rand).
// Rückgabe: null (keiner), ['id' => …, 'gleich' => true] (gleicher Rumpf: derselbe Aufruf noch einmal)
// oder ['id' => …, 'gleich' => false] (gleicher Titel, anderer Rumpf: eine Änderung, kein neuer Knoten).
function wissen_juengst_angelegt($titel, $rumpf, $minuten = 10) {
    return wissen_gesperrt(function () use ($titel, $rumpf, $minuten) {
        $t = mb_strtolower(trim($titel));
        $r = trim($rumpf);
        $grenze = (new DateTime('now', new DateTimeZone('Europe/Berlin')))->modify('-' . (int)$minuten . ' minutes')->format('Y-m-d\TH:i');
        $anders = null;
        foreach (wissen_index() as $e) {
            // Handbearbeiteter Index: fehlende oder falsche Felder überspringen.
            if (!is_array($e) || !isset($e['id'], $e['titel'], $e['erstellt']) || !is_string($e['id']) || !is_string($e['titel']) || !is_string($e['erstellt'])) continue;
            if (mb_strtolower(trim($e['titel'])) !== $t || $e['erstellt'] === '' || strcmp($e['erstellt'], $grenze) < 0) continue;
            try {
                $k = wissen_knoten_lesen($e['id']);
            } catch (WissenFehler $f) {
                continue;
            }
            if (!isset($k['kopf']['herkunft']) || $k['kopf']['herkunft'] !== 'diktat') continue;
            if (trim($k['rumpf']) === $r) return ['id' => $e['id'], 'gleich' => true];
            if ($anders === null) $anders = ['id' => $e['id'], 'gleich' => false];
        }
        return $anders;
    });
}

// ---- Tabs (Claude-Stände, Gespräche) ----

function wissen_tab_ordner($id, $art) {
    if ($art !== 'claude' && $art !== 'gespraech') throw new WissenFehler(400, 'Ungültige Art');
    return wissen_ordner() . '/knoten/' . wissen_id_pruefen($id) . '/' . $art;
}

function wissen_tab_ablegen($id, $art, $titel, $text, $quelle) {
    $dir = wissen_tab_ordner($id, $art);
    if (!is_string($titel) || trim($titel) === '' || mb_strlen($titel) > 200) throw new WissenFehler(400, 'Titel fehlt oder ist zu lang');
    wissen_text_pruefen($text, 'Text');
    return wissen_gesperrt(function () use ($id, $art, $dir, $titel, $text, $quelle) {
        wissen_knoten_lesen($id);   // 404, wenn der Knoten fehlt
        if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) throw new RuntimeException('Tab-Ordner nicht anlegbar');
        $basis = wissen_jetzt('Y-m-d') . '_' . ($art === 'claude' ? wissen_slug($titel, []) : wissen_jetzt('Hi'));
        $name = $basis;
        for ($n = 2; file_exists($dir . '/' . $name . '.md'); $n++) $name = $basis . '_' . $n;
        wissen_schreibe($dir . '/' . $name . '.md', '# ' . trim($titel) . "\n\n" . wissen_jetzt() . "\n\n" . $text);
        wissen_protokoll($quelle, 'tab_' . $art, $id);
        return $name . '.md';
    });
}

function wissen_tabs($id, $art) {
    $dir = wissen_tab_ordner($id, $art);
    $aus = [];
    foreach (glob($dir . '/*.md') ?: [] as $f) {
        $roh = (string)file_get_contents($f);
        if (preg_match('/\A# ([^\r\n]*)\r?\n\r?\n(\d{4}-\d\d-\d\dT\d\d:\d\d)\r?\n\r?\n(.*)\z/s', $roh, $m)) {
            $aus[] = ['datei' => basename($f), 'titel' => $m[1], 'datum' => $m[2], 'text' => $m[3]];
        } else {
            $aus[] = ['datei' => basename($f), 'titel' => basename($f, '.md'), 'datum' => date('Y-m-d\TH:i', filemtime($f)), 'text' => $roh];
        }
    }
    usort($aus, function ($a, $b) {
        $c = strcmp($b['datum'], $a['datum']);
        return $c !== 0 ? $c : strcmp($b['datei'], $a['datei']);
    });
    return $aus;
}

// ---- Suche ----

function wissen_suche($q, $typ, $tag) {
    $o = wissen_ordner();
    $titeltreffer = [];
    $rest = [];
    foreach (wissen_index() as $e) {
        if ($typ !== null && $typ !== '' && $e['typ'] !== $typ) continue;
        if ($tag !== null && $tag !== '' && !in_array($tag, $e['tags'], true)) continue;
        $rumpf = null;
        $treffer = $e['kurz'];
        $titel = false;
        if ($q !== '') {
            $inTitel = mb_stripos($e['titel'], $q) !== false;
            $inTags = false;
            foreach ($e['tags'] as $t) if (mb_stripos((string)$t, $q) !== false) $inTags = true;
            $p = is_file($o . '/knoten/' . $e['id'] . '.md') ? wissen_fm_lesen((string)file_get_contents($o . '/knoten/' . $e['id'] . '.md')) : ['rumpf' => ''];
            $rumpf = $p['rumpf'];
            $pos = mb_stripos($rumpf, $q);
            if (!$inTitel && !$inTags && $pos === false) continue;
            $titel = $inTitel;
            if ($pos !== false) {
                $von = max(0, $pos - 80);
                $treffer = mb_substr($rumpf, $von, ($pos - $von) + mb_strlen($q) + 80);
                $treffer = trim(preg_replace('/\s+/u', ' ', $treffer) ?? $treffer);
            }
        }
        $e['treffer'] = $treffer;
        if ($titel) $titeltreffer[] = $e; else $rest[] = $e;
    }
    return array_merge($titeltreffer, $rest);
}

// ---- Papierkorb ----
// Die Datei wird zu papierkorb/<Zeit>_<id>.md, Tabs und Bilder kommen in den Ordner papierkorb/<Zeit>_<id>/
// (claude/, gespraech/, medien/). Zum Wiederherstellen von Hand zurückschieben: medien/ nach ~/wissen/medien/<id>/.
// Außerdem werden die Verbindungen gelöst: In allen anderen Knoten fallen die Kopf-Einträge, deren Ziel der gelöschte Knoten
// ist (und Altlasten mit Ziel auf einen Knoten, den es nicht gibt); der Rumpf bleibt unverändert. Die gelösten Einträge stehen als
// [{"knoten": <id>, "eintrag": {ziel, von, begruendung, datum}}] in papierkorb/<Zeit>_<id>/geloeste_verbindungen.json:
// Wer von Hand wiederherstellt, trägt sie dort wieder in den Kopf des genannten Knotens ein. Offene Vorschläge zum Knoten werden
// veraltet. Wikilinks im Text bleiben stehen, zählen aber nirgends mehr als Verbindung (wissen_index_bereinigen).

function wissen_papierkorb($id, $quelle) {
    $p = wissen_knoten_pfad($id);
    wissen_gesperrt(function () use ($id, $p, $quelle) {
        wissen_index();
        if (!is_file($p)) throw new WissenFehler(404, 'Knoten nicht gefunden');
        $o = wissen_ordner();
        $ziel = $o . '/papierkorb/' . wissen_jetzt('Ymd_His') . '_' . $id;
        for ($n = 2; file_exists($ziel . '.md'); $n++) $ziel = $o . '/papierkorb/' . wissen_jetzt('Ymd_His') . '_' . $id . '_' . $n;
        if (!rename($p, $ziel . '.md')) throw new RuntimeException('Papierkorb: Verschieben fehlgeschlagen');
        $d = $o . '/knoten/' . $id;
        if (is_dir($d) && !rename($d, $ziel)) throw new RuntimeException('Papierkorb: Ordner nicht verschiebbar');
        $medien = $o . '/medien/' . $id;
        if (is_dir($medien)) {
            if (!is_dir($ziel) && !@mkdir($ziel, 0700, true) && !is_dir($ziel)) throw new RuntimeException('Papierkorb: Ordner nicht anlegbar');
            if (!rename($medien, $ziel . '/medien')) throw new RuntimeException('Papierkorb: Bilder nicht verschiebbar');
        }
        wissen_index_fortschreiben($id, null, '');
        wissen_protokoll($quelle, 'papierkorb', $id);
        wissen_papierkorb_verbindungen_loesen($id, $ziel, $quelle);
        wissen_papierkorb_vorschlaege_veralten($id, $quelle);
    });
}

// Löst die Kopf-Verbindungen anderer Knoten auf $id und auf nicht vorhandene Knoten. Erst wird gesichert, dann geschrieben.
function wissen_papierkorb_verbindungen_loesen($id, $ziel, $quelle) {
    $da = array_flip(wissen_ids());
    $plan = [];
    $gesichert = [];
    foreach (array_keys($da) as $nid) {
        try {
            $k = wissen_knoten_lesen($nid);
            if (empty($k['kopf']['verbindungen']) || !is_array($k['kopf']['verbindungen'])) continue;
            $bleibt = [];
            $weg = [];
            foreach ($k['kopf']['verbindungen'] as $e) {
                if (is_array($e) && isset($e['ziel']) && is_string($e['ziel']) && ($e['ziel'] === $id || !isset($da[$e['ziel']]))) $weg[] = $e;
                else $bleibt[] = $e;
            }
            if (!$weg) continue;
            if (!empty($k['unklar'])) {   // unklarer Kopf: nie anfassen
                wissen_protokoll($quelle, 'verbindung_nicht_geloest_unklar', $nid);
                continue;
            }
            foreach ($weg as $e) {
                $gesichert[] = ['knoten' => $nid, 'eintrag' => ['ziel' => $e['ziel'],
                    'von' => isset($e['von']) && is_string($e['von']) ? $e['von'] : '',
                    'begruendung' => isset($e['begruendung']) && is_string($e['begruendung']) ? $e['begruendung'] : '',
                    'datum' => isset($e['datum']) && is_string($e['datum']) ? $e['datum'] : '']];
            }
            $plan[$nid] = [$k, $bleibt];
        } catch (Exception $e) {
            wissen_protokoll($quelle, 'verbindung_nicht_geloest_fehler', $nid);
        }
    }
    if (!$plan) return;
    // Scheitert die Sicherung, wird nichts entfernt (die Verbindungen werden beim nächsten Papierkorb gelöst); der Papierkorb gelingt trotzdem.
    try {
        if (!is_dir($ziel) && !@mkdir($ziel, 0700, true) && !is_dir($ziel)) throw new RuntimeException('Papierkorb: Ordner nicht anlegbar');
        wissen_schreibe($ziel . '/geloeste_verbindungen.json', wissen_json($gesichert));
    } catch (Exception $e) {
        wissen_protokoll($quelle, 'verbindung_nicht_geloest_sicherung', $id);
        return;
    }
    foreach ($plan as $nid => $x) {
        try {
            $kopf = $x[0]['kopf'];
            $kopf['verbindungen'] = $x[1];
            wissen_kopf_ablegen($nid, $kopf, $x[0]['rumpf'], $quelle, 'verbindung_geloest_papierkorb');
        } catch (Exception $e) {
            wissen_protokoll($quelle, 'verbindung_nicht_geloest', $nid);
        }
    }
}

// Offene Vorschläge, die den Knoten nennen, werden veraltet. Ist vorschlaege.json beschädigt, bleibt sie unberührt.
function wissen_papierkorb_vorschlaege_veralten($id, $quelle) {
    try {
        $alle = wissen_vorschlaege(true);
    } catch (WissenFehler $e) {
        wissen_protokoll($quelle, 'vorschlaege_nicht_bereinigt', $id);
        return;
    }
    $geaendert = false;
    foreach ($alle as $i => $v) {
        if (is_array($v) && isset($v['status'], $v['knoten']) && $v['status'] === 'offen' && is_array($v['knoten']) && in_array($id, $v['knoten'], true)) {
            $alle[$i]['status'] = 'veraltet';
            $alle[$i]['entschieden'] = wissen_jetzt();
            $geaendert = true;
            wissen_protokoll($quelle, 'vorschlag_veraltet_papierkorb', isset($v['id']) && is_string($v['id']) ? $v['id'] : $id);
        }
    }
    if ($geaendert) wissen_vorschlaege_speichern($alle);
}

// ---- Ansichten (Netz-Positionen) ----

function wissen_ansichten() {
    $p = wissen_ordner() . '/ansichten.json';
    $a = is_file($p) ? json_decode((string)file_get_contents($p), true) : null;
    return is_array($a) ? $a : [];
}

// Positionskarten immer als JSON-Objekt ausgeben (reine Ziffern-IDs wie "2026" wären sonst ein Array oder neu nummeriert).
function wissen_ansichten_json(array $a) {
    foreach ($a as $name => $ansicht) {
        if (is_array($ansicht) && isset($ansicht['positionen']) && is_array($ansicht['positionen'])) $a[$name]['positionen'] = (object)$ansicht['positionen'];
    }
    return $a;
}

function wissen_koordinate($v) {
    return (is_int($v) || is_float($v)) && is_finite((float)$v) && abs($v) < 1.0e7;
}

// Führt Positionen {id: [x, y]} mit ansichten['frei']['positionen'] zusammen (neue Werte gewinnen).
function wissen_ansicht_frei_mergen(array $positionen) {
    if (count($positionen) > 5000) throw new WissenFehler(400, 'Zu viele Positionen');
    $neu = [];
    foreach ($positionen as $id => $xy) {
        $id = (string)$id;
        if (!preg_match('/^[a-z0-9_]{1,80}$/', $id)) throw new WissenFehler(400, 'Ungültige ID in positionen');
        if (!is_array($xy) || count($xy) !== 2 || !isset($xy[0], $xy[1]) || !wissen_koordinate($xy[0]) || !wissen_koordinate($xy[1])) {
            throw new WissenFehler(400, 'Position muss [x, y] sein');
        }
        $neu[$id] = [$xy[0] + 0, $xy[1] + 0];
    }
    wissen_gesperrt(function () use ($neu) {
        $a = wissen_ansichten();
        $alt = isset($a['frei']['positionen']) && is_array($a['frei']['positionen']) ? $a['frei']['positionen'] : [];
        $alle = $neu + $alt;   // nicht array_merge: das nummeriert Ziffern-Schlüssel neu; links gewinnt
        if (count($alle) > 5000) throw new WissenFehler(400, 'Zu viele Positionen');
        $a['frei'] = ['positionen' => $alle, 'geaendert' => wissen_jetzt()];
        wissen_schreibe(wissen_ordner() . '/ansichten.json', wissen_json(wissen_ansichten_json($a)));
    });
}

// ---- Stufe 3: Vorschläge (vorschlaege.json) und Ansicht „thematisch“ ----
// Vorschläge ändern nichts von selbst; erst „annehmen“ führt aus und schreibt nur in den Kopf (nie in den Rumpf).

const WISSEN_VS_ARTEN = ['verbindung', 'grund', 'tag', 'typ'];
const WISSEN_VS_QUELLEN = ['analyse', 'claude'];
const WISSEN_VS_MAX_EINREICHEN = 200;
const WISSEN_VS_MAX_OFFEN = 500;

// $streng: schreibende Aufrufer. Eine vorhandene, aber nicht lesbare Datei (kein JSON-Array) wird dann nicht als leer gelesen,
// sondern abgelehnt, damit das Einreichen die Ablehnungen darin nicht überschreibt. Fehlende Datei = [].
function wissen_vorschlaege($streng = false) {
    $p = wissen_ordner() . '/vorschlaege.json';
    if (!is_file($p)) return [];
    $l = json_decode((string)file_get_contents($p), true);
    if (!is_array($l)) {
        if ($streng) throw new WissenFehler(500, 'vorschlaege.json ist beschädigt; es wurde nichts geschrieben');
        return [];
    }
    return array_values($l);
}

function wissen_vorschlaege_speichern(array $liste) {
    wissen_schreibe(wissen_ordner() . '/vorschlaege.json', wissen_json(array_values($liste)));
}

// Tag für den Schlüssel: klein, - und _ als Leerzeichen, Leerraum zusammengezogen und beschnitten. Nur für Vergleiche; gespeichert wird die eigene Schreibweise.
function wissen_tag_normal($t) {
    return trim((string)preg_replace('/\s+/u', ' ', str_replace(['-', '_'], ' ', mb_strtolower((string)$t))));
}

// Schlüssel gegen Wiederkehr: art|sortierte Knoten-IDs|wert (Tag und Typ klein, Tag zusätzlich normalisiert); a–b und b–a sind gleich.
function wissen_vorschlag_schluessel($art, array $knoten, $wert) {
    $k = array_values($knoten);
    sort($k, SORT_STRING);
    if ($art === 'tag') $wert = wissen_tag_normal($wert);
    elseif ($art === 'typ') $wert = mb_strtolower((string)$wert);
    return $art . '|' . implode(',', $k) . '|' . $wert;
}

// Besteht eine Verbindung a–b in einer Richtung (Kopf oder Text)? $index: id => Eintrag aus wissen_index().
function wissen_verbunden(array $index, $a, $b) {
    return (isset($index[$a]) && in_array($b, $index[$a]['verbindungen'], true))
        || (isset($index[$b]) && in_array($a, $index[$b]['verbindungen'], true));
}

// Prüft einen eingereichten Vorschlag. Rückgabe: [Eintrag, null] oder [null, Grund].
function wissen_vorschlag_pruefen($v, $quelle, array $index) {
    if (!is_array($v)) return [null, 'Eintrag ist kein Objekt'];
    $art = isset($v['art']) ? $v['art'] : null;
    if (!is_string($art) || !in_array($art, WISSEN_VS_ARTEN, true)) return [null, 'Unbekannte Art'];
    if (array_key_exists('quelle', $v)) {
        if (!is_string($v['quelle']) || !in_array($v['quelle'], WISSEN_VS_QUELLEN, true)) return [null, 'Unbekannte Quelle'];
        $quelle = $v['quelle'];
    }
    $zwei = ($art === 'verbindung' || $art === 'grund');
    $kn = isset($v['knoten']) ? $v['knoten'] : null;
    if (!is_array($kn) || count($kn) !== ($zwei ? 2 : 1)) return [null, 'knoten braucht ' . ($zwei ? 'zwei IDs' : 'eine ID')];
    $kn = array_values($kn);
    foreach ($kn as $id) if (!is_string($id) || !preg_match('/^[a-z0-9_]{1,80}$/', $id)) return [null, 'Ungültige Knoten-ID'];
    if ($zwei && $kn[0] === $kn[1]) return [null, 'Ein Knoten kann nicht mit sich selbst verbunden werden'];
    foreach ($kn as $id) if (!isset($index[$id])) return [null, 'Knoten nicht gefunden: ' . $id];
    $b = isset($v['begruendung']) && is_string($v['begruendung']) ? trim($v['begruendung']) : '';
    if ($b === '' || mb_strlen($b) > 1000) return [null, 'Begründung fehlt oder ist länger als 1000 Zeichen'];
    $wert = isset($v['wert']) && is_string($v['wert']) ? trim($v['wert']) : '';
    if (isset($v['wert']) && !is_string($v['wert'])) return [null, 'wert muss Text sein'];
    if ($art === 'verbindung') $wert = '';
    elseif ($art === 'typ' && !in_array($wert, WISSEN_TYPEN, true)) return [null, 'Ungültiger Typ'];
    elseif ($art === 'tag' && ($wert === '' || mb_strlen($wert) > 200 || preg_match('/[\r\n]/', $wert))) return [null, 'Ungültiger Tag'];
    if ($art === 'tag' && strpos($wert, ',') !== false) return [null, 'Ein Tag darf kein Komma enthalten'];
    elseif ($art === 'grund' && ($wert === '' || mb_strlen($wert) > 1000)) return [null, 'Grund fehlt oder ist länger als 1000 Zeichen'];
    $st = null;
    if (isset($v['staerke'])) {
        if (!(is_int($v['staerke']) || is_float($v['staerke'])) || !is_finite((float)$v['staerke']) || $v['staerke'] < 0 || $v['staerke'] > 1) return [null, 'staerke muss zwischen 0 und 1 liegen'];
        $st = $v['staerke'] + 0;
    }
    return [['art' => $art, 'knoten' => $kn, 'wert' => $wert, 'begruendung' => $b, 'quelle' => $quelle, 'staerke' => $st], null];
}

// Reicht Vorschläge ein. $quelle ist die Standardquelle (analyse|claude); ein Eintrag darf eine eigene 'quelle' tragen.
// Übersprungen wird (mit Grund): bekannter Schlüssel in jedem Status, bestehende Verbindung, gesetzter Tag, geltender Typ,
// ungültiges Format. Ein grund mit anderem Wert ersetzt einen offenen grund desselben Paars.
function wissen_vorschlaege_einreichen(array $liste, $quelle) {
    if (!is_string($quelle) || !in_array($quelle, WISSEN_VS_QUELLEN, true)) throw new WissenFehler(400, 'Ungültige Quelle der Vorschläge');
    if (count($liste) > WISSEN_VS_MAX_EINREICHEN) throw new WissenFehler(400, 'Höchstens ' . WISSEN_VS_MAX_EINREICHEN . ' Vorschläge auf einmal');
    return wissen_gesperrt(function () use ($liste, $quelle) {
        $index = [];
        foreach (wissen_index() as $e) $index[$e['id']] = $e;
        $alle = wissen_vorschlaege(true);
        $schluessel = [];
        foreach ($alle as $a) $schluessel[wissen_vorschlag_schluessel($a['art'], $a['knoten'], $a['wert'])] = true;
        $ids = [];
        foreach ($alle as $a) $ids[$a['id']] = true;
        $neu = 0;
        $uebersprungen = [];
        foreach (array_values($liste) as $i => $roh) {
            list($v, $grund) = wissen_vorschlag_pruefen($roh, $quelle, $index);
            if ($v === null) { $uebersprungen[] = ['index' => $i, 'grund' => $grund]; continue; }
            $a = $v['knoten'][0];
            $b = isset($v['knoten'][1]) ? $v['knoten'][1] : null;
            $key = wissen_vorschlag_schluessel($v['art'], $v['knoten'], $v['wert']);
            if ($v['art'] === 'grund') {   // Abgelehntes kommt nicht wieder: ein abgelehnter Grund sperrt das Paar, gleich mit welchem Wortlaut
                $paar0 = wissen_vorschlag_schluessel('grund', $v['knoten'], '');
                $abgel = false;
                foreach ($alle as $x) if ($x['art'] === 'grund' && $x['status'] === 'abgelehnt' && wissen_vorschlag_schluessel('grund', $x['knoten'], '') === $paar0) { $abgel = true; break; }
                if ($abgel) { $uebersprungen[] = ['index' => $i, 'grund' => 'Grund für dieses Paar wurde abgelehnt']; continue; }
            }
            if (isset($schluessel[$key])) { $uebersprungen[] = ['index' => $i, 'grund' => 'Schon vorgeschlagen (oder entschieden)']; continue; }
            if ($v['art'] === 'verbindung' && wissen_verbunden($index, $a, $b)) { $uebersprungen[] = ['index' => $i, 'grund' => 'Die Verbindung besteht schon']; continue; }
            if ($v['art'] === 'grund' && !wissen_verbunden($index, $a, $b)) { $uebersprungen[] = ['index' => $i, 'grund' => 'Zwischen den Knoten besteht keine Verbindung']; continue; }
            if ($v['art'] === 'grund') {   // hat die Verbindung schon einen Grund (in irgendeiner Richtung), bleibt er
                $hat = false;
                foreach ([[$a, $b], [$b, $a]] as $p) foreach ($index[$p[0]]['kanten'] as $kante) if ($kante['ziel'] === $p[1] && $kante['begruendung'] !== '') $hat = true;
                if ($hat) { $uebersprungen[] = ['index' => $i, 'grund' => 'Die Verbindung hat schon einen Grund']; continue; }
            }
            if ($v['art'] === 'tag') {
                $tags = array_map('wissen_tag_normal', $index[$a]['tags']);
                if (in_array(wissen_tag_normal($v['wert']), $tags, true)) { $uebersprungen[] = ['index' => $i, 'grund' => 'Der Tag ist schon gesetzt']; continue; }
            }
            if ($v['art'] === 'typ' && $index[$a]['typ'] === $v['wert']) { $uebersprungen[] = ['index' => $i, 'grund' => 'Der Typ gilt schon']; continue; }
            if ($v['art'] === 'grund') {
                $paar = wissen_vorschlag_schluessel('grund', $v['knoten'], '');
                foreach ($alle as $n => $x) {
                    if ($x['art'] === 'grund' && $x['status'] === 'offen' && wissen_vorschlag_schluessel('grund', $x['knoten'], '') === $paar) {
                        unset($schluessel[wissen_vorschlag_schluessel('grund', $x['knoten'], $x['wert'])], $ids[$x['id']]);
                        unset($alle[$n]);
                    }
                }
                $alle = array_values($alle);
            }
            do { $vid = 'v_' . bin2hex(random_bytes(6)); } while (isset($ids[$vid]));
            $ids[$vid] = true;
            $schluessel[$key] = true;
            $alle[] = ['id' => $vid, 'art' => $v['art'], 'knoten' => $v['knoten'], 'wert' => $v['wert'], 'begruendung' => $v['begruendung'],
                'quelle' => $v['quelle'], 'staerke' => $v['staerke'], 'status' => 'offen', 'erstellt' => wissen_jetzt(), 'entschieden' => ''];
            $neu++;
        }
        $offen = 0;
        foreach ($alle as $x) if ($x['status'] === 'offen') $offen++;
        if ($neu > 0 && $offen > WISSEN_VS_MAX_OFFEN) throw new WissenFehler(400, 'Zu viele offene Vorschläge (höchstens ' . WISSEN_VS_MAX_OFFEN . '). Bitte erst Vorschläge annehmen oder ablehnen.');
        if ($neu > 0) {
            wissen_vorschlaege_speichern($alle);
            wissen_protokoll($quelle, 'vorschlaege_einreichen', '');
        }
        return ['neu' => $neu, 'uebersprungen' => $uebersprungen];
    });
}

// Setzt den Grund einer Verbindung im Kopf von $id. Gibt es dort schon eine Verbindung zu $ziel, ändert nur begruendung
// (von bleibt); sonst entsteht ein Eintrag von: reinhard (die Verbindung steht dann im Text). Der Rumpf bleibt unverändert.
function wissen_grund_setzen($id, $ziel, $grund, $quelle) {
    wissen_id_pruefen($id);
    wissen_id_pruefen($ziel);
    if (!is_string($grund)) throw new WissenFehler(400, 'Grund muss Text sein');
    $grund = trim($grund);
    if (mb_strlen($grund) > 1000) throw new WissenFehler(400, 'Der Grund ist zu lang (höchstens 1000 Zeichen)');
    return wissen_gesperrt(function () use ($id, $ziel, $grund, $quelle) {
        wissen_index();
        $k = wissen_knoten_lesen($id);
        wissen_kopf_sicher($k);
        $kopf = $k['kopf'];
        $liste = isset($kopf['verbindungen']) && is_array($kopf['verbindungen']) ? array_values($kopf['verbindungen']) : [];
        $gefunden = false;
        foreach ($liste as $n => $e) {
            if (is_array($e) && isset($e['ziel']) && $e['ziel'] === $ziel) { $liste[$n]['begruendung'] = $grund; $gefunden = true; }
        }
        if (!$gefunden) $liste[] = wissen_verbindungen_pruefen([['ziel' => $ziel, 'von' => 'reinhard', 'begruendung' => $grund]])[0];
        $kopf['verbindungen'] = $liste;
        return wissen_kopf_ablegen($id, $kopf, $k['rumpf'], $quelle, 'grund');
    });
}

// Welcher Knoten trägt die Verbindung a–b? Reihenfolge: Kopf a→b, Kopf b→a, Text a, Text b. null: besteht nicht mehr.
// Rückgabe: [Träger, Gegenüber, bisheriger Grund oder null (nur im Text)].
function wissen_verbindung_traeger($a, $b) {
    $kopfEintrag = function ($id, $ziel) {
        $k = wissen_knoten_lesen($id);
        foreach (isset($k['kopf']['verbindungen']) && is_array($k['kopf']['verbindungen']) ? $k['kopf']['verbindungen'] : [] as $e) {
            if (is_array($e) && isset($e['ziel']) && $e['ziel'] === $ziel) return [true, isset($e['begruendung']) && is_string($e['begruendung']) ? $e['begruendung'] : ''];
        }
        return [false, ''];
    };
    foreach ([[$a, $b], [$b, $a]] as $p) { $r = $kopfEintrag($p[0], $p[1]); if ($r[0]) return [$p[0], $p[1], $r[1]]; }
    foreach ([[$a, $b], [$b, $a]] as $p) {
        if (in_array($p[1], wissen_wikilinks(wissen_knoten_lesen($p[0])['rumpf']), true)) return [$p[0], $p[1], null];
    }
    return null;
}

// Führt einen offenen Vorschlag aus (annehmen) oder lehnt ihn ab. Gibt den Vorschlag mit neuem Status zurück.
// Fehlt ein Knoten oder besteht die Verbindung eines Grundes nicht mehr: veraltet, nichts geschrieben.
function wissen_vorschlag_entscheiden($vid, $entscheidung, $quelle) {
    if (!is_string($vid) || !preg_match('/^v_[0-9a-f]{12}$/', $vid)) throw new WissenFehler(404, 'Vorschlag nicht gefunden');
    if ($entscheidung !== 'annehmen' && $entscheidung !== 'ablehnen') throw new WissenFehler(400, 'Entscheidung muss annehmen oder ablehnen sein');
    return wissen_gesperrt(function () use ($vid, $entscheidung, $quelle) {
        $alle = wissen_vorschlaege(true);
        $n = null;
        foreach ($alle as $i => $x) if ($x['id'] === $vid) $n = $i;
        if ($n === null) throw new WissenFehler(404, 'Vorschlag nicht gefunden');
        $v = $alle[$n];
        if ($v['status'] !== 'offen') throw new WissenFehler(409, 'Der Vorschlag ist schon entschieden', $v);
        $status = 'abgelehnt';
        if ($entscheidung === 'annehmen') {
            $status = wissen_vorschlag_ausfuehren($v, $quelle);
        }
        $v['status'] = $status;
        $v['entschieden'] = wissen_jetzt();
        $alle[$n] = $v;
        wissen_vorschlaege_speichern($alle);
        wissen_protokoll($quelle, $entscheidung === 'annehmen' ? 'vorschlag_annehmen' : 'vorschlag_ablehnen', $vid);
        return $v;
    });
}

// Schreibt in den Kopf, was der Vorschlag verlangt. Rückgabe: 'angenommen' oder 'veraltet'.
function wissen_vorschlag_ausfuehren(array $v, $quelle) {
    if (wissen_fehlende($v['knoten'])) return 'veraltet';
    $a = $v['knoten'][0];
    $b = isset($v['knoten'][1]) ? $v['knoten'][1] : null;
    if ($v['art'] === 'verbindung') {
        $index = [];
        foreach (wissen_index() as $e) $index[$e['id']] = $e;
        if (!wissen_verbunden($index, $a, $b)) wissen_verbindung_setzen($a, $b, 'claude', $v['begruendung'], $quelle);
        return 'angenommen';
    }
    if ($v['art'] === 'grund') {
        $t = wissen_verbindung_traeger($a, $b);
        if ($t === null) return 'veraltet';
        if ($t[2] !== null && $t[2] !== '' && $t[2] !== $v['wert']) return 'veraltet';   // Reinhards eigener Grund bleibt
        if ($t[2] === $v['wert']) return 'angenommen';
        wissen_grund_setzen($t[0], $t[1], $v['wert'], $quelle);
        return 'angenommen';
    }
    // tag und typ: nur der Kopf des einen Knotens
    $k = wissen_knoten_lesen($a);
    wissen_kopf_sicher($k);
    $kopf = $k['kopf'];
    if ($v['art'] === 'tag') {
        $tags = isset($kopf['tags']) && is_array($kopf['tags']) ? array_values($kopf['tags']) : [];
        if (in_array(mb_strtolower($v['wert']), array_map('mb_strtolower', array_map('strval', $tags)), true)) return 'angenommen';
        $tags[] = $v['wert'];
        $kopf['tags'] = $tags;
        wissen_kopf_ablegen($a, $kopf, $k['rumpf'], $quelle, 'tag');
    } else {
        if (!isset($kopf['typ']) || $kopf['typ'] !== $v['wert']) {
            $kopf['typ'] = $v['wert'];
            wissen_kopf_ablegen($a, $kopf, $k['rumpf'], $quelle, 'typ');
        }
    }
    return 'angenommen';
}

// Ersetzt ansichten['thematisch'] (nie 'frei'). Unbekannte IDs entfallen, leere Gruppen entfallen.
// Rückgabe: ['knoten' => Zahl der Positionen, 'gruppen' => Zahl der Gruppen].
function wissen_ansicht_thematisch_setzen(array $positionen, array $gruppen) {
    if (count($positionen) > 5000) throw new WissenFehler(400, 'Zu viele Positionen');
    if (count($gruppen) > 1000) throw new WissenFehler(400, 'Zu viele Gruppen');
    $pos = [];
    foreach ($positionen as $id => $xy) {
        $id = (string)$id;
        if (!preg_match('/^[a-z0-9_]{1,80}$/', $id)) throw new WissenFehler(400, 'Ungültige ID in positionen');
        if (!is_array($xy) || count($xy) !== 2 || !isset($xy[0], $xy[1]) || !wissen_koordinate($xy[0]) || !wissen_koordinate($xy[1])) {
            throw new WissenFehler(400, 'Position muss [x, y] sein');
        }
        $pos[$id] = [$xy[0] + 0, $xy[1] + 0];
    }
    $gr = [];
    foreach (array_values($gruppen) as $g) {
        if (!is_array($g) || !isset($g['knoten']) || !is_array($g['knoten'])) throw new WissenFehler(400, 'Gruppe braucht name und knoten');
        $name = isset($g['name']) && is_string($g['name']) ? trim($g['name']) : '';
        $gr[] = ['name' => mb_substr($name, 0, 100), 'knoten' => $g['knoten']];
    }
    return wissen_gesperrt(function () use ($pos, $gr) {
        $da = array_flip(wissen_ids());
        $pos2 = [];
        foreach ($pos as $id => $xy) if (isset($da[(string)$id])) $pos2[(string)$id] = $xy;
        if ($pos && !$pos2) throw new WissenFehler(400, 'Keine der Positionen gehört zu einem vorhandenen Knoten; die Ansicht bleibt unverändert');
        $gruppen2 = [];
        foreach ($gr as $g) {
            $ids = [];
            foreach ($g['knoten'] as $id) if (is_string($id) && isset($da[$id]) && !in_array($id, $ids, true)) $ids[] = $id;
            if ($ids) $gruppen2[] = ['name' => $g['name'], 'knoten' => $ids];
        }
        $a = wissen_ansichten();
        $a['thematisch'] = ['positionen' => $pos2, 'gruppen' => $gruppen2, 'erstellt' => wissen_jetzt()];
        wissen_schreibe(wissen_ordner() . '/ansichten.json', wissen_json(wissen_ansichten_json($a)));
        wissen_protokoll('analyse', 'ansicht_thematisch', '');
        return ['knoten' => count($pos2), 'gruppen' => count($gruppen2)];
    });
}

// ---- Medien (Bilder zu Knoten) ----

const WISSEN_MEDIUM_MAX = 5242880;
const WISSEN_MEDIUM_TYPEN = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];

function wissen_medium_typ($pfad) {
    $fi = new finfo(FILEINFO_MIME_TYPE);
    $t = $fi->file($pfad);
    return is_string($t) && isset(WISSEN_MEDIUM_TYPEN[$t]) ? $t : null;
}

// Legt das Bild unter medien/<id>/ ab; Typ nach Inhalt (finfo). Rückgabe 'medien/<id>/<name>'.
function wissen_medium_ablegen($id, $name, $tmp_pfad) {
    wissen_id_pruefen($id);
    if (!is_string($name) || !is_string($tmp_pfad) || !is_file($tmp_pfad)) throw new WissenFehler(400, 'Datei fehlt');
    if (filesize($tmp_pfad) > WISSEN_MEDIUM_MAX) throw new WissenFehler(413, 'Bild zu groß (höchstens 5 MB)');
    $typ = wissen_medium_typ($tmp_pfad);
    if ($typ === null) throw new WissenFehler(400, 'Nur JPEG, PNG oder WebP');
    $ext = WISSEN_MEDIUM_TYPEN[$typ];
    $stamm = pathinfo($name, PATHINFO_FILENAME);   // Endung stets nach erkanntem Typ, nie die des Clients
    return wissen_gesperrt(function () use ($id, $stamm, $ext, $tmp_pfad) {
        wissen_knoten_lesen($id);   // 404, wenn der Knoten fehlt
        $dir = wissen_ordner() . '/medien/' . $id;
        if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) throw new RuntimeException('Medienordner nicht anlegbar');
        $vergeben = [];
        foreach (glob($dir . '/*') ?: [] as $f) $vergeben[] = pathinfo($f, PATHINFO_FILENAME);
        $slug = wissen_slug($stamm, $vergeben);
        $ziel = $dir . '/' . $slug . '.' . $ext;
        if (!@copy($tmp_pfad, $ziel)) throw new RuntimeException('Bild nicht ablegbar');
        @chmod($ziel, 0600);
        wissen_protokoll('web', 'medium', $id);
        return 'medien/' . $id . '/' . $slug . '.' . $ext;
    });
}

// Absoluter Pfad einer abgelegten Datei oder 404/400.
function wissen_medium_pfad($id, $datei) {
    wissen_id_pruefen($id);
    if (!is_string($datei) || !preg_match('/^[a-z0-9_]{1,80}\.(jpg|png|webp)$/', $datei)) throw new WissenFehler(400, 'Ungültiger Dateiname');
    $p = wissen_ordner() . '/medien/' . $id . '/' . $datei;
    if (!is_file($p)) throw new WissenFehler(404, 'Bild nicht gefunden');
    return $p;
}
