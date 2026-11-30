<?php
// Persönlicher Adventskalender · tägliche Erinnerung (Cron, stündlich; verschickt nur um 7 Uhr Berliner Zeit am 1.–24.12.2026,
// löscht ab dem 27.12.2026 alle Teilnehmerdaten). Nur über die Kommandozeile.
//   php erinnern.php [--jetzt=2026-12-05T07:10] [--trocken]
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026 · CC BY 4.0
if (PHP_SAPI !== 'cli') { http_response_code(403); exit; }
require __DIR__ . '/kern.php';
$jetzt = null; $trocken = false;
foreach (array_slice($argv, 1) as $a) {
    if (strpos($a, '--jetzt=') === 0) $jetzt = substr($a, 8);
    if ($a === '--trocken') $trocken = true;
}
$n = advent_erinnern($jetzt, $trocken);
echo ($n < 0 ? 'Daten gelöscht' : ($trocken ? "würde senden: $n" : "gesendet: $n")) . "\n";
