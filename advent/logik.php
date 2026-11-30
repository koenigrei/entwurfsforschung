<?php
// Persönlicher Adventskalender · reine Logik, gleich wie logik.js (tests/faelle.json hält beide gleich).
// Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026 · CC BY 4.0

const ADVENT_KALENDER = ['instagram', 'bluesky', 'mastodon', 'facebook', 'linkedin'];

function advent_u32($x) { return $x & 0xFFFFFFFF; }
function advent_s32($x) { $x = $x & 0xFFFFFFFF; return $x >= 0x80000000 ? $x - 0x100000000 : $x; }
// Math.imul: unteres 32-Bit-Produkt, in 16-Bit-Hälften gerechnet (kein Überlauf in PHP-Integern)
function advent_imul($a, $b) {
    $a = advent_u32($a); $b = advent_u32($b);
    $lo = ($a & 0xFFFF) * $b;
    $hi = ((($a >> 16) & 0xFFFF) * $b) & 0xFFFF;
    return advent_s32($lo + ($hi << 16));
}
function advent_ushr($x, $n) { return advent_u32($x) >> $n; }

function advent_zuteilen($zufall01) {
    $n = count(ADVENT_KALENDER);
    $i = (int)floor((float)$zufall01 * $n);
    return ADVENT_KALENDER[max(0, min($n - 1, $i))];
}

function advent_tag($datum) {
    if (!preg_match('/^(\d{4})-(\d{2})-(\d{2})$/', (string)$datum, $m)) return 1;
    $j = (int)$m[1]; $mo = (int)$m[2]; $t = (int)$m[3];
    if ($j < 2026 || ($j === 2026 && $mo < 12)) return 1;
    if ($j > 2026) return 24;
    return min(24, max(1, $t));
}

// Zufallsfolge wie zufall() in logik.js; liefert eine Closure mit Werten in [0, 1)
function advent_zufall($schluessel) {
    $h = 2166136261;
    $codes = preg_split('//u', (string)$schluessel, -1, PREG_SPLIT_NO_EMPTY);
    foreach ($codes as $z) { $h = advent_imul($h ^ mb_ord($z, 'UTF-8'), 16777619); }
    $h = advent_s32($h);
    return function () use (&$h) {
        $h = advent_s32($h + 0x6D2B79F5);
        $t = $h;
        $t = advent_imul($t ^ advent_ushr($t, 15), $t | 1);
        $t = advent_s32($t ^ advent_s32($t + advent_imul($t ^ advent_ushr($t, 7), $t | 61)));
        return advent_u32($t ^ advent_ushr($t, 14)) / 4294967296;
    };
}

function advent_spruch_index($id, $tag, $anzahl) {
    $n = max(1, (int)$anzahl);
    $r = advent_zufall('advent-2026|' . $id);
    $perm = range(0, $n - 1);
    for ($i = $n - 1; $i > 0; $i--) { $j = (int)floor($r() * ($i + 1)); $x = $perm[$i]; $perm[$i] = $perm[$j]; $perm[$j] = $x; }
    return $perm[(max(1, (int)$tag) - 1) % $n];
}

function advent_name_sauber($roh) {
    if (!is_string($roh)) return null;
    if (class_exists('Normalizer')) $roh = Normalizer::normalize($roh, Normalizer::FORM_C);
    $s = trim(preg_replace('/\s+/u', ' ', $roh));
    if ($s === '' || mb_strlen($s, 'UTF-8') > 40) return null;
    return preg_match("/^[\\p{L}\\p{M}](?:[\\p{L}\\p{M} '’-]*[\\p{L}\\p{M}])?$/u", $s) ? $s : null;
}

function advent_spruch($vorrat, $sprache, $id, $tag, $name) {
    $sp = isset($vorrat[$sprache]) ? $vorrat[$sprache] : (isset($vorrat['de']) ? $vorrat['de'] : []);
    $n = advent_name_sauber($name);
    $liste = $n !== null ? (isset($sp['name']) ? $sp['name'] : []) : (isset($sp['anonym']) ? $sp['anonym'] : []);
    if (!$liste) return '';
    return str_replace('{name}', $n !== null ? $n : '', $liste[advent_spruch_index($id, $tag, count($liste))]);
}
