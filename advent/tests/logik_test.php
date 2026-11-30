<?php
// php advent/tests/logik_test.php  – prüft logik.php gegen dieselben Fälle wie logik.test.mjs
require __DIR__ . '/../logik.php';
$F = json_decode(file_get_contents(__DIR__ . '/faelle.json'), true);
$fehler = 0;
function pruefe($ok, $was) { global $fehler; if (!$ok) { $fehler++; echo "FEHLER: $was\n"; } }
foreach ($F['spruchIndex'] as $f) pruefe(advent_spruch_index($f['id'], $f['tag'], $f['anzahl']) === $f['index'], json_encode($f) . ' → ' . advent_spruch_index($f['id'], $f['tag'], $f['anzahl']));
foreach ($F['namen'] as $f) pruefe(advent_name_sauber($f['roh']) === $f['soll'], json_encode($f, JSON_UNESCAPED_UNICODE));
foreach ($F['tage'] as $t) pruefe(advent_tag($t[0]) === $t[1], $t[0]);
pruefe(advent_zuteilen(0) === 'instagram' && advent_zuteilen(0.999) === 'linkedin', 'zuteilen');
$v = ['de' => ['name' => ['Hallo {name}!'], 'anonym' => ['Hallo du!']]];
pruefe(advent_spruch($v, 'de', 'x', 3, 'Anna') === 'Hallo Anna!', 'spruch name');
pruefe(advent_spruch($v, 'en', 'x', 3, '<b>') === 'Hallo du!', 'spruch anonym');
echo $fehler ? "$fehler Fehler\n" : "ok\n";
exit($fehler ? 1 : 0);
