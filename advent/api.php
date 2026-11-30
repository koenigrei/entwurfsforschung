<?php
// Persönlicher Adventskalender · Schnittstelle (online /advent/api.php), Logik in kern.php
//   POST ?aktion=anmelden   JSON {email, name?, kalender, sprache, website}   → {ok:true} (Bestätigungsmail)
//   GET  ?aktion=bestaetigen|abmelden&t=<token>  → Seite mit Knopf (Link-Scanner lösen nichts aus)
//   POST ?aktion=bestaetigen&t=<token>           → 303 /advent/?k=<token>&bestaetigt=1
//   POST ?aktion=abmelden&t=<token>              → löscht (Formular: 303, List-Unsubscribe=One-Click: 200)
//   GET  ?aktion=ich&t=<token>                                                 → {name, kalender, sprache}
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026 · CC BY 4.0
require __DIR__ . '/kern.php';

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');
try {
    list($code, $kopf, $koerper) = advent_api($_SERVER['REQUEST_METHOD'], $_GET, file_get_contents('php://input', false, null, 0, 8192), advent_client_ip($_SERVER));
} catch (Throwable $e) {
    $code = 500; $kopf = []; $koerper = ['fehler' => 'server'];
}
http_response_code($code);
foreach ($kopf as $k) header($k);
if (is_string($koerper)) {
    echo $koerper;
} elseif ($koerper !== null) {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($koerper, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
}
