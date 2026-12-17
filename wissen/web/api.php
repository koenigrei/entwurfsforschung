<?php
// Web-Schnittstelle des Wissensmanagements (hinter Basic Auth von intern/): Übersicht, Knoten, Suche, Bilder,
// Anlegen, Speichern, Verbindung lösen, Netz-Positionen, Papierkorb, Vorschläge (lesen, annehmen/ablehnen). Lesen per GET, Schreiben nur per POST mit X-Wissen: 1.
// Läuft ab PHP 7.4. Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0

// Nie Fehlertexte (Pfade!) an Aufrufer ausgeben.
ini_set('display_errors', '0');
ini_set('log_errors', '1');
error_reporting(E_ALL);

require_once __DIR__ . '/wissen_lib.php';

const API_MAX_KOERPER = 1048576;
const API_MAX_UPLOAD = 6291456;   // 5 MB Bild plus Formularrahmen

function api_kopf($cache = 'no-store') {
    header('Cache-Control: ' . $cache);
    header('X-Robots-Tag: noindex, nofollow');
    header('X-Content-Type-Options: nosniff');
}

function api_json($wert) {
    $s = json_encode($wert, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE | JSON_PARTIAL_OUTPUT_ON_ERROR);
    return $s === false ? '{}' : $s;
}

function api_ende($status, $daten = null) {
    http_response_code($status);
    api_kopf();
    if ($daten !== null) {
        header('Content-Type: application/json; charset=utf-8');
        echo api_json($daten);
    }
    exit;
}

function api_nutzer_pruefen() {
    $werte = [];
    foreach (['REMOTE_USER', 'REDIRECT_REMOTE_USER', 'PHP_AUTH_USER'] as $k) {
        if (isset($_SERVER[$k]) && $_SERVER[$k] !== '') $werte[] = (string)$_SERVER[$k];
    }
    $t = getenv('WISSEN_TEST_NUTZER');
    if ($t !== false && $t !== '') $werte[] = $t;
    foreach ($werte as $w) if ($w !== 'reinhard') api_ende(403, ['fehler' => 'Kein Zugriff']);
}

function api_text($daten, $schluessel, $was) {
    if (!isset($daten[$schluessel]) || !is_string($daten[$schluessel])) throw new WissenFehler(400, $was . ' fehlt');
    return $daten[$schluessel];
}

function api_param($name) {
    return isset($_GET[$name]) && is_string($_GET[$name]) ? $_GET[$name] : '';
}

// ---- Lesen ----

function api_uebersicht() {
    $a = wissen_ansichten();
    $offen = 0;
    foreach (wissen_vorschlaege() as $v) if (isset($v['status']) && $v['status'] === 'offen') $offen++;
    return ['knoten' => wissen_index(), 'ansichten' => $a ? wissen_ansichten_json($a) : new stdClass, 'vorschlaege_offen' => $offen];
}

// Offene Vorschläge, stärkste zuerst, ohne Stärke zuletzt (bei Gleichstand die Reihenfolge der Datei).
function api_vorschlaege() {
    $offen = [];
    foreach (wissen_vorschlaege() as $n => $v) if (isset($v['status']) && $v['status'] === 'offen') $offen[] = [$n, $v];
    usort($offen, function ($a, $b) {
        $sa = isset($a[1]['staerke']) ? $a[1]['staerke'] : null;
        $sb = isset($b[1]['staerke']) ? $b[1]['staerke'] : null;
        if ($sa === null && $sb === null) return $a[0] - $b[0];
        if ($sa === null) return 1;
        if ($sb === null) return -1;
        if ($sa == $sb) return $a[0] - $b[0];
        return $sa < $sb ? 1 : -1;
    });
    return ['vorschlaege' => array_column($offen, 1)];
}

function api_knoten() {
    $id = wissen_id_pruefen(api_param('id'));
    $k = wissen_knoten_lesen($id);
    $eingehend = [];
    foreach (wissen_index() as $e) {
        if (is_array($e) && isset($e['id'], $e['verbindungen']) && is_array($e['verbindungen']) && in_array($id, $e['verbindungen'], true)) $eingehend[] = $e['id'];
    }
    return ['kopf' => $k['kopf'] ? $k['kopf'] : new stdClass, 'rumpf' => $k['rumpf'], 'stand' => $k['stand'],
        'claude' => wissen_tabs($id, 'claude'), 'gespraech' => wissen_tabs($id, 'gespraech'), 'eingehend' => $eingehend,
        'unklar' => $k['unklar']];   // von Hand geschriebene Kopfzeilen, die die App nicht versteht: Speichern wird verweigert (422)
}

function api_suche() {
    $typ = api_param('typ');
    if ($typ !== '' && !in_array($typ, WISSEN_TYPEN, true)) throw new WissenFehler(400, 'Ungültiger Typ');
    return ['treffer' => wissen_suche(api_param('q'), $typ, api_param('tag'))];
}

function api_medium_senden() {
    $p = wissen_medium_pfad(api_param('id'), api_param('datei'));
    $typ = wissen_medium_typ($p);
    if ($typ === null) throw new WissenFehler(404, 'Bild nicht gefunden');
    http_response_code(200);
    api_kopf('private, max-age=86400');
    header('Content-Type: ' . $typ);
    header('Content-Disposition: inline');
    header('Content-Length: ' . filesize($p));
    readfile($p);
    exit;
}

// ---- Schreiben ----

function api_koerper() {
    if (isset($_SERVER['CONTENT_LENGTH']) && (int)$_SERVER['CONTENT_LENGTH'] > API_MAX_KOERPER) throw new WissenFehler(413, 'Anfrage zu groß');
    $roh = (string)file_get_contents('php://input', false, null, 0, API_MAX_KOERPER + 1);
    if (strlen($roh) > API_MAX_KOERPER) throw new WissenFehler(413, 'Anfrage zu groß');
    $d = json_decode($roh, true);
    if (!is_array($d)) throw new WissenFehler(400, 'Kein gültiges JSON-Objekt');
    return $d;
}

function api_anlegen(array $d) {
    $felder = [];
    foreach (['titel', 'typ', 'status', 'tags', 'verweise', 'rumpf', 'bearbeitet', 'gespraech'] as $k) if (array_key_exists($k, $d)) $felder[$k] = $d[$k];
    if (array_key_exists('herkunft', $d)) {
        if (!is_string($d['herkunft']) || !in_array($d['herkunft'], ['web', 'diktat'], true)) throw new WissenFehler(400, 'Ungültige Herkunft');
        $felder['herkunft'] = $d['herkunft'];
    }
    if (isset($felder['gespraech']) && !is_string($felder['gespraech'])) throw new WissenFehler(400, 'Gespräch muss Text sein');
    return wissen_knoten_anlegen($felder, 'web');
}

function api_speichern(array $d) {
    $id = api_text($d, 'id', 'id');
    $stand = api_text($d, 'stand', 'stand');
    $kopf = isset($d['kopf']) ? $d['kopf'] : [];
    if (!is_array($kopf)) throw new WissenFehler(400, 'kopf muss ein Objekt sein');
    $kopf = array_intersect_key($kopf, array_flip(['titel', 'typ', 'status', 'tags', 'verweise', 'bearbeitet']));
    $rumpf = array_key_exists('rumpf', $d) ? $d['rumpf'] : null;
    if ($rumpf !== null && !is_string($rumpf)) throw new WissenFehler(400, 'Text muss Text sein');
    return ['stand' => wissen_knoten_speichern($id, $kopf, $rumpf, $stand, 'web')];
}

function api_upload() {
    if (isset($_SERVER['CONTENT_LENGTH']) && (int)$_SERVER['CONTENT_LENGTH'] > API_MAX_UPLOAD) throw new WissenFehler(413, 'Bild zu groß (höchstens 5 MB)');
    $f = isset($_FILES['datei']) && is_array($_FILES['datei']) ? $_FILES['datei'] : null;
    if ($f === null) throw new WissenFehler(400, 'Datei fehlt');
    $fehler = isset($f['error']) ? $f['error'] : UPLOAD_ERR_NO_FILE;
    if ($fehler === UPLOAD_ERR_INI_SIZE || $fehler === UPLOAD_ERR_FORM_SIZE) throw new WissenFehler(413, 'Bild zu groß (höchstens 5 MB)');
    if ($fehler !== UPLOAD_ERR_OK || !is_string($f['tmp_name']) || !is_uploaded_file($f['tmp_name'])) throw new WissenFehler(400, 'Datei fehlt');
    $id = isset($_POST['id']) && is_string($_POST['id']) ? $_POST['id'] : '';
    return ['pfad' => wissen_medium_ablegen($id, is_string($f['name']) ? $f['name'] : 'bild', $f['tmp_name'])];
}

function api_post($aktion) {
    if ($aktion === 'medium') return api_upload();
    $d = api_koerper();
    $aktion = isset($d['aktion']) && is_string($d['aktion']) ? $d['aktion'] : '';
    switch ($aktion) {
        case 'anlegen': return api_anlegen($d);
        case 'speichern': return api_speichern($d);
        case 'verbinden':
            $grund = array_key_exists('begruendung', $d) ? $d['begruendung'] : '';
            return ['stand' => wissen_verbindung_zeichnen(api_text($d, 'id', 'id'), api_text($d, 'ziel', 'ziel'), $grund)];
        case 'verbindung_loesen':
            return ['stand' => wissen_verbindung_loesen(api_text($d, 'id', 'id'), api_text($d, 'ziel', 'ziel'), api_text($d, 'stand', 'stand'), 'web')];
        case 'ansicht':
            if (!isset($d['name']) || $d['name'] !== 'frei') throw new WissenFehler(400, 'Nur die Ansicht „frei“ ist beschreibbar');
            if (!isset($d['positionen']) || !is_array($d['positionen'])) throw new WissenFehler(400, 'positionen fehlt');
            wissen_ansicht_frei_mergen($d['positionen']);
            return ['ok' => true];
        case 'vorschlag_entscheiden':
            return ['vorschlag' => wissen_vorschlag_entscheiden(api_text($d, 'id', 'id'), api_text($d, 'entscheidung', 'entscheidung'), 'web')];
        case 'papierkorb':
            wissen_papierkorb(api_text($d, 'id', 'id'), 'web');
            return ['ok' => true];
    }
    throw new WissenFehler(400, 'Unbekannte Aktion');
}

function api_haupt() {
    if (!isset($_SERVER['REQUEST_METHOD'])) exit;
    api_nutzer_pruefen();
    $methode = $_SERVER['REQUEST_METHOD'];
    $aktion = api_param('aktion');
    if ($methode === 'GET') {
        if ($aktion === 'medium') api_medium_senden();
        switch ($aktion) {
            case 'uebersicht': api_ende(200, api_uebersicht());
            case 'knoten': api_ende(200, api_knoten());
            case 'suche': api_ende(200, api_suche());
            case 'vorschlaege': api_ende(200, api_vorschlaege());
        }
        throw new WissenFehler(400, 'Unbekannte Aktion');
    }
    if ($methode !== 'POST') { header('Allow: GET, POST'); api_ende(405, ['fehler' => 'Methode nicht erlaubt']); }
    if (!isset($_SERVER['HTTP_X_WISSEN']) || $_SERVER['HTTP_X_WISSEN'] !== '1') api_ende(403, ['fehler' => 'Kopfzeile X-Wissen fehlt']);
    api_ende(200, api_post($aktion));
}

try {
    api_haupt();
} catch (WissenFehler $e) {
    $aus = ['fehler' => $e->getMessage()];
    if ($e->http === 409 && is_array($e->daten) && !empty($e->daten['stand'])) {
        $a = $e->daten;
        $aus['aktuell'] = ['kopf' => !empty($a['kopf']) ? $a['kopf'] : new stdClass, 'rumpf' => isset($a['rumpf']) ? $a['rumpf'] : '', 'stand' => isset($a['stand']) ? $a['stand'] : ''];
    }
    api_ende($e->http, $aus);
} catch (Throwable $e) {
    // Nur ins Server-Log, nie an den Aufrufer (Pfade).
    error_log('wissen api: ' . get_class($e) . ': ' . $e->getMessage());
    api_ende(500, ['fehler' => 'Interner Fehler']);
}
