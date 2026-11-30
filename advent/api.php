<?php
// Persönlicher Adventskalender · Schnittstelle (online /advent/api.php), Logik in kern.php
//   POST ?aktion=anmelden   JSON {email, name?, kalender, sprache, website}   → {ok:true} (Bestätigungsmail)
//   GET  ?aktion=bestaetigen&t=<token>                                         → 302 /advent/?k=<token>&bestaetigt=1
//   GET|POST ?aktion=abmelden&t=<token>                                        → löscht den Eintrag
//   GET  ?aktion=ich&t=<token>                                                 → {name, kalender, sprache}
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026 · CC BY 4.0
require __DIR__ . '/kern.php';

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');
try {
    $ip = isset($_SERVER['HTTP_CF_CONNECTING_IP']) ? $_SERVER['HTTP_CF_CONNECTING_IP'] : (isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '');
    list($code, $kopf, $koerper) = advent_api($_SERVER['REQUEST_METHOD'], $_GET, file_get_contents('php://input', false, null, 0, 8192), $ip);
} catch (Throwable $e) {
    $code = 500; $kopf = []; $koerper = ['fehler' => 'server'];
}
http_response_code($code);
foreach ($kopf as $k) header($k);
if ($koerper !== null) {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($koerper, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
}
