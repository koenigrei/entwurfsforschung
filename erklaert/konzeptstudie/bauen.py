"""Erklärseite „So funktioniert die Konzeptstudie“ (Gartenatelier · Konzeptstudie) – einfach erklärt, mit Schaubildern.

Erste Seite der Dokumentation lab/doku/#konzeptstudie: Rezept und Bedingungen, drei Ebenen, Katalog der Formen,
die verschiedensten Varianten zuerst, Weiterzüchten, Grundrisse, KI-Bilder, die Kette bis Archicad, Schleusen,
Grenzen und was daraus für die Planung folgt. Quelle aller Zahlen: die Dokumentation (Kapitel 01–07) und
Apps/gartenatelier/METHODE.md im Repository Planungsgrundlagen. Keine BKI-Kostenkennwerte auf dieser Seite.

Aufruf:  py -3 erklaert/konzeptstudie/bauen.py   →  erklaert/konzeptstudie/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F401,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/konzeptstudie/konzeptstudie_"


# ------------------------------------------------------------------ kleine Helfer
def pf(x1, y1, x2, y2, cls="ar", sp="spitze"):
    """Pfeil mit Spitze am Ende."""
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#{sp})"/>'


def kasten(x, y, w, h, titel, zeilen=(), cls="kast", tcls="kt", ty=22, z0=42, lh=15):
    """Umrandeter Kasten mit Titel und Zeilen, mittig."""
    s = f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>'
    cx = x + w / 2
    s += T(titel[0], titel[1], cx, y + ty, tcls)
    for i, (de, en) in enumerate(zeilen):
        s += T(de, en, cx, y + z0 + i * lh, "kl")
    return s


def stern(cx, cy, r=9, cls="r"):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon class="{cls}" points="{" ".join(pts)}"/>'


def poly(pts, cls="r"):
    return f'<polygon class="{cls}" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>'


def kreuz(x, y, r=5, cls="lr"):
    return f'<path class="{cls}" d="M{x - r} {y - r} L{x + r} {y + r} M{x + r} {y - r} L{x - r} {y + r}"/>'


def zahl_de(x, nk=0):
    s = f"{x:,.{nk}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


# ------------------------------------------------------------------ 1  Überblick: der Kreislauf der Studie
def ico_rezept(cx, cy):
    return "".join(f'<rect class="r" x="{cx - 22}" y="{cy - 12 + i * 9}" width="{w}" height="5" rx="2"/>' for i, w in enumerate((30, 44, 18)))


def ico_kandidaten(cx, cy):
    return (f'<rect class="lg" x="{cx - 24}" y="{cy - 10}" width="16" height="10"/>'
            f'<circle class="lg" cx="{cx + 2}" cy="{cy - 6}" r="6"/>'
            f'<path class="lg" d="M{cx + 12} {cy + 2} l8 -14 l8 14 z"/>'
            f'<path class="lg" d="M{cx - 16} {cy + 4} h14 v6 h-8 v6 h-6 z"/>'
            f'<rect class="lg" x="{cx + 4}" y="{cy + 6}" width="12" height="8"/>')


def ico_pruefen(cx, cy):
    return (f'<rect class="r" x="{cx - 22}" y="{cy - 14}" width="12" height="9"/>'
            f'<rect class="rr" x="{cx + 8}" y="{cy - 14}" width="14" height="9"/>'
            f'<line class="sieb" x1="{cx - 28}" y1="{cy}" x2="{cx + 28}" y2="{cy}"/>'
            f'<rect class="r" x="{cx - 20}" y="{cy + 6}" width="12" height="9"/>' + kreuz(cx + 15, cy - 9.5, 7))


def ico_vorrat(cx, cy):
    rnd = random.Random(3)
    return "".join(f'<circle class="kng" cx="{cx - 28 + rnd.random() * 56:.1f}" cy="{cy - 13 + rnd.random() * 26:.1f}" r="1.8"/>' for _ in range(40))


def ico_auswahl(cx, cy):
    pts = [(-24, -10), (22, -12), (-4, 12), (26, 10), (-26, 12), (4, -12)]
    s = "".join(f'<circle class="knf" cx="{cx + x}" cy="{cy + y}" r="3.2"/>' for x, y in pts)
    return s + f'<circle class="kn" cx="{cx - 4}" cy="{cy + 12}" r="6.5" style="fill:none"/>'


def bild_ueberblick():
    s = ""
    schritte = [
        (("Rahmen + Rezept", "Frame + recipe"), [("fest: Bedingungen", "fixed: constraints"), ("wie oft: Rezept", "how often: recipe")], ico_rezept),
        (("Kandidaten", "Candidates"), [("zufällig gezogen", "drawn at random"), ("aus dem Katalog", "from the catalogue")], ico_kandidaten),
        (("Prüfen", "Check"), [("Bedingung verfehlt:", "constraint missed:"), ("fällt heraus", "drops out")], ico_pruefen),
        (("Vorrat", "Pool"), [("bis zu 3.000", "up to 3,000"), ("gültige Varianten", "valid variants")], ico_vorrat),
        (("Auswahl", "Selection"), [("zuerst die 100", "first the 100"), ("verschiedensten", "most different")], ico_auswahl),
        (("Du merkst dir ★", "You star ★"), [("gute Varianten", "good variants"), ("werden Eltern", "become parents")], lambda cx, cy: stern(cx, cy, 13)),
    ]
    for i, (t, z, ico) in enumerate(schritte):
        x = 10 + i * 142
        s += kasten(x, 10, 122, 116, t, z, "kastb" if i in (2, 5) else "kast")
        s += ico(x + 61, 98)
        if i < 5:
            s += pf(x + 124, 68, x + 140, 68)
    s += '<path class="ar" d="M781 128 V146 H213 V132" marker-end="url(#spitze)"/>'
    s += T("nächste Generation: Nachkommen der Eltern, durch kleine Änderungen und Kreuzung",
           "next generation: offspring of the parents, through small changes and crossover", 497, 164, "kl")
    return s


# ------------------------------------------------------------------ 2  Ort: bewusst abstrakt
def bild_ort():
    s = '<rect class="ld" x="6" y="6" width="408" height="228" rx="4"/>'
    s += '<rect class="soft" x="28" y="26" width="52" height="52"/><rect class="lg" x="28" y="26" width="52" height="52"/>'
    s += T("Werkstattkubus", "workshop cube", 54, 94, "kl")
    for cx, cy, r in ((340, 44, 15), (386, 84, 11), (52, 170, 16), (108, 202, 12), (330, 206, 13)):
        s += f'<circle class="gh" cx="{cx}" cy="{cy}" r="{r}"/><circle class="kng" cx="{cx}" cy="{cy}" r="1.6"/>'
    s += '<rect class="feld" x="171.7" y="101.6" width="96.6" height="58.8"/>'
    s += ('<g transform="rotate(-12 220 131)"><path class="r" d="M176 100 H286 V136 H212 V184 H176 Z"/></g>')
    s += '<path class="ln" d="M214 131 h12 M220 125 v12"/>'
    s += T("heutiger Pavillon,", "today’s pavilion,", 300, 112, "kl", "start") + T("6,90 × 4,20 m", "6.90 × 4.20 m", 300, 127, "kl", "start")
    s += T("(gestrichelt)", "(dashed)", 300, 141, "k9", "start")
    s += T("eine Variante", "one variant", 300, 166, "kl", "start") + T("(blau), gleiche Mitte", "(blue), same centre", 300, 180, "k9", "start")
    s += T("Bäume und Grenzen zählen nicht", "trees and boundaries do not count", 150, 227, "k9")
    return s


# ------------------------------------------------------------------ 3  Genotyp → Phänotyp
GENE = [("Formprinzip", "Form principle", "Winkel", "L-shape"), ("Länge", "Length", "0,62", "0.62"), ("Breite", "Width", "0,35", "0.35"),
        ("Dachform", "Roof form", "Sattel", "gable"), ("Drehung", "Rotation", "0,15", "0.15"), ("Zusatz", "Addition", "Veranda", "veranda")]


def bild_genotyp():
    s = T("Genotyp: das Rezept", "Genotype: the recipe", 10, 20, "kt", "start")
    for i, (nde, nen, vde, ven) in enumerate(GENE):
        y = 34 + i * 27
        s += T(nde, nen, 10, y + 15, "kl", "start")
        s += f'<rect class="kastb" x="102" y="{y}" width="84" height="21" rx="4"/>' + T(vde, ven, 144, y + 15, "tx")
    s += pf(196, 112, 236, 112) + T("die App", "the app", 216, 132, "k9") + T("rechnet", "computes", 216, 144, "k9")
    s += T("Phänotyp: die Form", "Phenotype: the form", 330, 20, "kt")
    g = ('<path class="r" d="M252 70 H404 V108 H296 V166 H252 Z"/>'
         '<path class="ld" d="M271 89 H404 M274 89 V166"/>'
         '<rect class="gh" x="334" y="108" width="54" height="24"/>')
    s += f'<g transform="rotate(-9 328 118)">{g}</g>'
    s += T("Veranda", "veranda", 376, 154, "k9") + T("First (Satteldach)", "ridge (gable roof)", 344, 58, "k9")
    s += '<path class="ln" d="M420 166 V136"/><path class="spf" d="M420 130 l-5 10 h10 z"/>' + T("N", "N", 420, 180, "k9")
    s += T("Gespeichert wird nur das Rezept, nicht das Bild.", "Only the recipe is stored, not the image.", 215, 206, "kl")
    return s


# ------------------------------------------------------------------ 4  Sieb und Mischpult
def bild_sieb():
    s = T("Zufällig gezogene Kandidaten", "Candidates drawn at random", 200, 18, "kl")
    formen = ['<rect class="{c}" x="{x}" y="34" width="30" height="14"/>', '<circle class="{c}" cx="{x2}" cy="41" r="10"/>',
              '<path class="{c}" d="M{x} 50 h28 v-10 h-14 v-10 h-14 z"/>', '<rect class="{c}" x="{x}" y="30" width="22" height="22"/>',
              '<path class="{c}" d="M{x} 50 l10 -20 h18 l-4 20 z"/>', '<rect class="{c}" x="{x}" y="36" width="34" height="12"/>']
    xs = [30, 92, 150, 214, 270, 336]
    for f, x in zip(formen, xs):
        s += f.format(c="lg", x=x, x2=x + 12)
        s += pf(x + 14, 58, x + 14, 80, "arg", "spitzeg")
    s += '<line class="sieb" x1="14" y1="90" x2="386" y2="90"/>'
    s += T("Bedingungen", "Constraints", 200, 110, "kt")
    for x in (30, 92, 150, 270):
        s += pf(x + 14, 116, x + 14, 134)
    s += '<rect class="r" x="30" y="144" width="30" height="14"/><circle class="r" cx="104" cy="151" r="10"/>'
    s += '<path class="r" d="M150 160 h28 v-10 h-14 v-10 h-14 z"/><path class="r" d="M270 160 l10 -20 h18 l-4 20 z"/>'
    s += T("gültig: in den Vorrat", "valid: into the pool", 104, 186, "kl")
    s += '<rect class="rr" x="214" y="120" width="22" height="22"/>' + kreuz(225, 131, 9)
    s += '<rect class="rr" x="336" y="124" width="34" height="12"/>' + kreuz(353, 130, 9)
    s += T("zu dunkel", "too dark", 225, 160, "k9") + T("zu groß", "too large", 353, 156, "k9")
    s += T("fällt heraus", "drops out", 300, 186, "kl")
    return s


def bild_mischpult():
    s = "".join(T(de, en, 154 + j * 52, 24, "k9") for j, (de, en) in enumerate((("wenig", "low"), ("normal", "normal"), ("mehr", "more"), ("viel", "lots"))))
    reihen = [("Riegel", "Linear block", 2), ("Winkel", "L-shape", 3), ("Rund", "Round", 1), ("Turm", "Tower", 0), ("Zwei Häuser", "Two houses", 4)]
    for i, (de, en, n) in enumerate(reihen):
        y = 34 + i * 24
        s += T(de, en, 14, y + 12, "kl", "start")
        for j in range(4):
            s += f'<rect class="{"r" if j < n else "kast"}" x="{130 + j * 52}" y="{y}" width="48" height="16" rx="3"/>'
        if n == 0:
            s += T("aus", "off", 344, y + 12, "kl", "start")
    s += T("Anteile in der nächsten Generation (schematisch)", "Shares in the next generation (schematic)", 200, 168, "k9")
    x, ges = 14.0, 10
    for k, (_, _, n) in enumerate(reihen):
        if n == 0:
            continue
        b = 372 * n / ges
        s += f'<rect class="{"b2" if k % 2 else "bsoft"}" x="{x:.1f}" y="176" width="{b - 2:.1f}" height="14" rx="2"/><rect class="kastb" x="{x:.1f}" y="176" width="{b - 2:.1f}" height="14" rx="2"/>'
        x += b
    return s


ICO = {
    "rahmen": ('<svg viewBox="0 0 44 44"><rect class="r" x="8" y="14" width="28" height="22"/><path class="ln" d="M8 40 H36 M8 38 v4 M36 38 v4 M4 14 V36 M2 14 h4 M2 36 h4"/>'
               '<path class="ld" d="M4 6 H40"/><path class="ln" d="M40 6 V36 M38 6 h4 M38 36 h4"/></svg>'),
    "moebel": ('<svg viewBox="0 0 44 44"><rect class="gh" x="5" y="5" width="34" height="34"/><rect class="r" x="13" y="15" width="18" height="12"/>'
               '<rect class="lg" x="15" y="9" width="5" height="4"/><rect class="lg" x="24" y="9" width="5" height="4"/><rect class="lg" x="15" y="29" width="5" height="4"/><rect class="lg" x="24" y="29" width="5" height="4"/></svg>'),
    "weg": ('<svg viewBox="0 0 44 44"><rect class="pr" x="4" y="4" width="36" height="36"/><path class="wi" d="M4 4 H40 V40 H28 M18 40 H4 Z M22 4 V20"/>'
            '<line class="tu" x1="18" y1="40" x2="28" y2="40"/><path class="lb" d="M23 37 V26 H10 M23 26 H34 V12" style="stroke-dasharray:3 2"/></svg>'),
    "licht": ('<svg viewBox="0 0 44 44"><rect class="pr" x="4" y="10" width="36" height="30"/><path class="wi" d="M4 10 H40 V40 H4 Z"/>'
              '<rect class="bsoft" x="12" y="18" width="20" height="14"/><rect class="lb" x="12" y="18" width="20" height="14"/><path class="lb" d="M22 18 V32"/>'
              '<path class="ln" d="M36 2 l-6 6 M42 6 l-6 4"/></svg>'),
}


# ------------------------------------------------------------------ 5  Drei Ebenen
def bild_gebaeude():
    A, B, C = (36, 122), (126, 122), (166, 100)
    h = 46
    A2, B2, C2 = (A[0], A[1] - h), (B[0], B[1] - h), (C[0], C[1] - h)
    mid = ((B2[0] + C2[0]) / 2, (B2[1] + C2[1]) / 2)
    pk = (mid[0], mid[1] - 30)
    pk2 = (pk[0] - (B[0] - A[0]), pk[1])
    s = poly([A, B, B2, A2], "pr") + poly([B, C, C2, pk, B2], "soft") + poly([A2, B2, pk, pk2], "bsoft")
    s += f'<path class="wi" d="M{A[0]} {A[1]} L{B[0]} {B[1]} L{C[0]} {C[1]} L{C2[0]} {C2[1]} L{pk[0]} {pk[1]} L{pk2[0]} {pk2[1]} L{A2[0]} {A2[1]} Z M{B[0]} {B[1]} V{B2[1]} L{pk[0]} {pk[1]} M{A2[0]} {A2[1]} H{B2[0]}" style="stroke-width:1.2"/>'
    s += '<rect class="lb" x="52" y="92" width="22" height="18"/><rect class="lb" x="88" y="92" width="14" height="30"/>'
    s += '<path class="ln" d="M180 130 V108"/><path class="spf" d="M180 102 l-4 8 h8 z"/>'
    return s


def bild_grundriss_mini():
    s = '<rect class="pr" x="22" y="28" width="156" height="94"/>'
    s += '<rect class="bsoft" x="80" y="28" width="98" height="94"/>'
    s += '<path class="wi" d="M80 28 V44 M80 60 V92 M80 108 V122 M22 70 H80"/><rect class="wa" x="22" y="28" width="156" height="94" style="stroke-width:2.4"/>'
    s += '<rect class="lg" x="112" y="30" width="56" height="12"/>'
    s += '<rect class="r" x="114" y="74" width="34" height="20"/>'
    s += '<line class="tu" x1="80" y1="44" x2="80" y2="60"/><line class="tu" x1="80" y1="92" x2="80" y2="108"/><line class="tu" x1="140" y1="122" x2="160" y2="122"/>'
    s += T("Bad", "Bath", 51, 54, "k9") + T("Schlafen", "Sleep", 51, 100, "k9") + T("Atelier", "Studio", 130, 112, "k9") + T("Kochen", "Kitchen", 140, 56, "k9")
    return s


def bild_fassade_mini():
    s = '<path class="pr" d="M30 128 V64 L100 26 L170 64 V128 Z"/><path class="wi" d="M30 128 V64 L100 26 L170 64 V128" style="stroke-width:1.4"/>'
    s += '<line class="ln" x1="14" y1="128" x2="186" y2="128"/>'
    s += '<rect class="bsoft" x="44" y="76" width="50" height="40"/><rect class="lb" x="44" y="76" width="50" height="40"/><path class="lb" d="M69 76 V116"/>'
    s += '<rect class="lb" x="112" y="84" width="20" height="44"/>'
    s += '<rect class="bsoft" x="144" y="80" width="14" height="22"/><rect class="lb" x="144" y="80" width="14" height="22"/>'
    s += '<rect class="bsoft" x="92" y="44" width="16" height="12"/><rect class="lb" x="92" y="44" width="16" height="12"/>'
    return s


def bild_grundriss_an_fassade():
    s = '<rect class="pr" x="30" y="14" width="140" height="44"/><path class="wi" d="M30 58 V14 H170 V58" style="stroke-width:1.2"/><line class="ln" x1="20" y1="58" x2="180" y2="58"/>'
    for x, w in ((42, 30), (112, 14)):
        s += f'<rect class="bsoft" x="{x}" y="24" width="{w}" height="22"/><rect class="lb" x="{x}" y="24" width="{w}" height="22"/>'
    s += '<rect class="lb" x="140" y="30" width="14" height="28"/>'
    s += '<path class="ld" d="M42 58 V88 M72 58 V88 M112 58 V88 M126 58 V88 M140 58 V88 M154 58 V88"/>'
    s += '<rect class="pr" x="30" y="88" width="140" height="48"/><rect class="wa" x="30" y="88" width="140" height="48" style="stroke-width:2.2"/>'
    s += '<path class="tu" d="M42 88 H72 M112 88 H126" style="stroke-width:3.4"/><line class="tu" x1="140" y1="88" x2="154" y2="88" style="stroke:var(--ink)"/>'
    s += '<path class="wi" d="M96 88 V136"/>' + T("passt zu Fenstern und Tür", "fits windows and door", 100, 150, "k9")
    return s


# ------------------------------------------------------------------ 6  Katalog: Formprinzipien und Dachformen
def form(n, cx, cy):
    """Draufsicht eines Formprinzips, Mitte (cx, cy)."""
    x, y = cx, cy
    F = {
        "riegel": f'<rect class="r" x="{x - 46}" y="{y - 14}" width="92" height="28"/>',
        "winkel": f'<path class="r" d="M{x - 40} {y - 24} H{x + 40} V{y - 2} H{x - 16} V{y + 26} H{x - 40} Z"/>',
        "versatz": f'<path class="r" d="M{x - 44} {y - 22} H{x + 4} V{y - 6} H{x + 44} V{y + 20} H{x - 4} V{y + 4} H{x - 44} Z"/>',
        "hof": f'<path class="r" d="M{x - 36} {y - 26} H{x + 36} V{y + 26} H{x + 14} V{y - 6} H{x - 14} V{y + 26} H{x - 36} Z"/>',
        "t": f'<path class="r" d="M{x - 42} {y - 24} H{x + 42} V{y - 4} H{x + 12} V{y + 28} H{x - 12} V{y - 4} H{x - 42} Z"/>',
        "zwei": f'<rect class="r" x="{x - 44}" y="{y - 20}" width="44" height="26"/><rect class="r" x="{x + 10}" y="{y - 6}" width="32" height="28"/>',
        "turm": f'<rect class="r" x="{x - 18}" y="{y - 18}" width="36" height="36"/><rect class="gh" x="{x - 11}" y="{y - 11}" width="22" height="22"/><rect class="gh" x="{x - 5}" y="{y - 5}" width="10" height="10"/>',
        "vieleck": poly([(x + 28 * math.cos(math.pi / 8 + k * math.pi / 4), y + 28 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]),
        "rund": f'<circle class="r" cx="{x}" cy="{y}" r="28"/>',
        "keil": poly([(x - 42, y - 10), (x + 40, y - 26), (x + 40, y + 26), (x - 42, y + 10)]),
        "mitte": f'<rect class="r" x="{x - 36}" y="{y - 28}" width="72" height="56"/><rect class="b2" x="{x - 15}" y="{y - 13}" width="30" height="26"/><rect class="kastb" x="{x - 15}" y="{y - 13}" width="30" height="26"/>',
        "frei": f'<path class="r" d="M{x - 42} {y - 6} C{x - 40} {y - 30} {x - 6} {y - 30} {x + 8} {y - 18} C{x + 22} {y - 6} {x + 46} {y - 18} {x + 42} {y + 8} C{x + 38} {y + 30} {x} {y + 24} {x - 16} {y + 22} C{x - 34} {y + 20} {x - 44} {y + 12} {x - 42} {y - 6} Z"/>',
    }
    return F[n]


FORMEN = [("riegel", "Riegel", "Linear block"), ("winkel", "Winkel", "L-shape"), ("versatz", "Versatz", "Offset"), ("hof", "Hof", "Courtyard"),
          ("t", "T-Form", "T-shape"), ("zwei", "Zwei Häuser", "Two houses"), ("turm", "Turm", "Tower"), ("vieleck", "Vieleck", "Polygon"),
          ("rund", "Rund", "Round"), ("keil", "Keil", "Wedge"), ("mitte", "Überhöhte Mitte", "Raised centre"), ("frei", "Freiform", "Free form")]


def bild_formen():
    s = ""
    for i, (k, de, en) in enumerate(FORMEN):
        cx, cy = 66 + (i % 6) * 130, 44 + (i // 6) * 106
        s += form(k, cx, cy) + T(de, en, cx, cy + 50, "kl")
    return s


def dach(n, cx, by):
    """Ansicht einer Dachform über einer Wand 76 breit, Unterkante by."""
    l, r = cx - 38, cx + 38
    w = by - 30          # Traufhöhe
    D = {
        "flach": f"M{l} {by} V{w - 6} H{r} V{by} Z",
        "pult": f"M{l} {by} V{w} L{r} {w - 22} V{by} Z",
        "sattel": f"M{l} {by} V{w} L{cx} {w - 22} L{r} {w} V{by} Z",
        "schmetterling": f"M{l} {by} V{w - 16} L{cx} {w} L{r} {w - 16} V{by} Z",
        "shed": f"M{l} {by} V{w} L{l + 25} {w - 14} V{w} L{l + 50} {w - 14} V{w} L{r} {w - 14} V{by} Z",
        "tonne": f"M{l} {by} V{w} A38 20 0 0 1 {r} {w} V{by} Z",
        "zelt": f"M{l} {by} V{w + 8} L{cx} {w - 34} L{r} {w + 8} V{by} Z",
        "aframe": f"M{l - 4} {by} L{cx} {w - 34} L{r + 4} {by} Z",
        "faltwerk": f"M{l} {by} V{w - 10} L{l + 13} {w} L{l + 25} {w - 10} L{l + 38} {w} L{l + 51} {w - 10} L{l + 63} {w} L{r} {w - 10} V{by} Z",
        "hypar": f"M{l} {by} V{w - 18} Q{cx} {w - 6} {r} {w + 4} V{by} Z",
        "geschwungen": f"M{l} {by} V{w - 4} C{cx - 18} {w - 34} {cx + 6} {w + 14} {r} {w - 18} V{by} Z",
    }
    s = f'<path class="r" d="{D[n]}"/>'
    if n == "hypar":
        s += f'<path class="ld" d="M{l} {w + 4} Q{cx} {w - 6} {r} {w - 18}"/>'
    return s + f'<line class="ln" x1="{l - 10}" y1="{by}" x2="{r + 10}" y2="{by}"/>'


DAECHER = [("flach", "Flach", "Flat"), ("pult", "Pult", "Mono-pitch"), ("sattel", "Sattel", "Gable"), ("schmetterling", "Schmetterling", "Butterfly"),
           ("shed", "Shed", "Sawtooth"), ("tonne", "Tonne", "Barrel"), ("zelt", "Zelt · Kegel", "Tent · cone"), ("aframe", "A-Frame", "A-frame"),
           ("faltwerk", "Faltwerk", "Folded plate"), ("hypar", "Hyparschale", "Hypar shell"), ("geschwungen", "Geschwungen", "Curved")]


def bild_daecher():
    s = ""
    for i, (k, de, en) in enumerate(DAECHER):
        cx, by = 66 + (i % 6) * 130, 72 + (i // 6) * 104
        s += dach(k, cx, by) + T(de, en, cx, by + 20, "kl")
    return s


# ------------------------------------------------------------------ 7  Maximin: die verschiedensten zuerst
_r = random.Random(11)
PUNKTE = [(14 + _r.random() * 172, 14 + _r.random() * 112) for _ in range(34)]


def maximin(k):
    wahl = [min(range(len(PUNKTE)), key=lambda i: (PUNKTE[i][0] - 100) ** 2 + (PUNKTE[i][1] - 70) ** 2)]
    while len(wahl) < k:
        rest = [i for i in range(len(PUNKTE)) if i not in wahl]
        wahl.append(max(rest, key=lambda i: min(math.dist(PUNKTE[i], PUNKTE[j]) for j in wahl)))
    return wahl


def bild_maximin(k):
    wahl = maximin(k)
    s = '<rect class="kast" x="4" y="4" width="192" height="132" rx="6"/>'
    s += "".join(f'<circle class="kng" cx="{x:.1f}" cy="{y:.1f}" r="2.6"/>' for x, y in PUNKTE)
    neu = wahl[-1]
    if k > 1:
        nah = min(wahl[:-1], key=lambda j: math.dist(PUNKTE[neu], PUNKTE[j]))
        (x1, y1), (x2, y2) = PUNKTE[neu], PUNKTE[nah]
        s += f'<line class="lb" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" style="stroke-dasharray:4 3"/>'
    for j in wahl:
        x, y = PUNKTE[j]
        s += f'<circle class="knf" cx="{x:.1f}" cy="{y:.1f}" r="4.6"/>'
    x, y = PUNKTE[neu]
    s += f'<circle class="kn" cx="{x:.1f}" cy="{y:.1f}" r="8.5" style="fill:none"/>'
    return s


# ------------------------------------------------------------------ 8  Parallele Koordinaten
def bild_parallel():
    achsen = [("Grundfläche", "Floor area"), ("Höhe", "Height"), ("Hülle je Volumen", "Envelope per volume"), ("Südfassade", "South facade"), ("Wege", "Routes")]
    xs = [40 + i * 86 for i in range(5)]
    oben, unten = 50, 196
    s = ""
    for i, ((de, en), x) in enumerate(zip(achsen, xs)):
        s += T(de, en, x, 20 if i % 2 == 0 else 36, "k9")
    rnd = random.Random(5)
    linien = [[rnd.random() for _ in range(5)] for _ in range(18)]
    lo, hi = 0.55, 0.92
    grau, blau = "", ""
    for v in linien:
        pts = " ".join(f"{x},{unten - (unten - oben) * w:.1f}" for x, w in zip(xs, v))
        if lo <= v[1] <= hi:
            blau += f'<polyline class="lb" points="{pts}" style="stroke-width:1.4"/>'
        else:
            grau += f'<polyline class="lg" points="{pts}" style="stroke-width:.8"/>'
    s += grau + blau
    for x in xs:
        s += f'<line class="ln" x1="{x}" y1="{oben}" x2="{x}" y2="{unten}"/>'
    y1, y2 = unten - (unten - oben) * hi, unten - (unten - oben) * lo
    s += f'<rect class="kastb" x="{xs[1] - 6}" y="{y1:.1f}" width="12" height="{y2 - y1:.1f}" rx="3" style="stroke-width:2"/>'
    s += T("Bereich gezogen", "range dragged", xs[1] + 10, y1 - 6, "k9", "start")
    s += T("jede Achse eine Kennzahl, jede Linie eine Variante", "each axis a metric, each line a variant", 212, 216, "kl")
    return s


# ------------------------------------------------------------------ 9  Kreislauf der Generationen und Kreuzung
def bild_kreislauf():
    s = ""
    k = [(20, 18, ("Zeigen", "Show"), ("die verschiedensten", "the most different"), ico_auswahl),
         (252, 18, ("Merken ★", "Star ★"), ("was dir gefällt", "what you like"), lambda cx, cy: stern(cx, cy, 13)),
         (252, 168, ("Nachkommen", "Offspring"), ("ändern und kreuzen", "vary and cross"), None),
         (20, 168, ("Prüfen", "Check"), ("jede Bedingung", "every constraint"), ico_pruefen)]
    for x, y, t, z, ico in k:
        s += f'<rect class="kast" x="{x}" y="{y}" width="188" height="92" rx="10"/>'
        s += T(*t, x + 14, y + 26, "kt", "start") + T(*z, x + 14, y + 44, "kl", "start")
        if ico:
            s += ico(x + 140, y + 66)
    # Nachkommen: zwei Elternstreifen → Kind
    for i in range(6):
        s += f'<rect class="kast" x="{264 + i * 13}" y="{232}" width="11" height="9"/>'
        s += f'<rect class="{"r" if i in (2, 3) else "kast"}" x="{360 + i * 13}" y="{232}" width="11" height="9"/>'
    s += pf(214, 64, 246, 64) + pf(346, 114, 346, 162) + pf(248, 214, 212, 214) + pf(114, 164, 114, 116)
    s += T("Generation für Generation", "generation after generation", 230, 145, "kl")
    return s


GEN_A = [("Winkel", "L-shape"), ("0,62", "0.62"), ("0,35", "0.35"), ("Sattel", "gable"), ("0,15", "0.15"), ("Veranda", "veranda")]
GEN_B = [("Keil", "wedge"), ("0,40", "0.40"), ("0,50", "0.50"), ("Pult", "mono"), ("0,70", "0.70"), ("–", "–")]


def bild_kreuzung():
    kopf = [("Form", "Form"), ("Länge", "Length"), ("Breite", "Width"), ("Dach", "Roof"), ("Drehung", "Rotation"), ("Zusatz", "Addition")]
    x0, bw = 92, 50
    s = "".join(T(de, en, x0 + i * (bw + 4) + bw / 2, 14, "ax") for i, (de, en) in enumerate(kopf))

    def reihe(y, werte, herkunft=None, mut=None):
        out = ""
        for i, (de, en) in enumerate(werte):
            cls = "r" if herkunft and herkunft[i] == "B" else "kast"
            if mut == i:
                cls = "kastb"
            out += f'<rect class="{cls}" x="{x0 + i * (bw + 4)}" y="{y}" width="{bw}" height="22" rx="4"' + (' style="stroke-width:2.4"' if mut == i else "") + "/>"
            out += T(de, en, x0 + i * (bw + 4) + bw / 2, y + 15, "k9")
        return out
    s += T("Elter A", "Parent A", 82, 37, "kl", "end") + reihe(22, GEN_A)
    s += T("Elter B", "Parent B", 82, 67, "kl", "end") + reihe(52, GEN_B, "BBBBBB")
    her = "AABBAA"
    kind = [GEN_A[i] if h == "A" else GEN_B[i] for i, h in enumerate(her)]
    s += T("Kind", "Child", 82, 109, "kl", "end") + reihe(94, kind, her)
    kind2 = list(kind)
    kind2[1] = ("0,58", "0.58")
    s += T("verändert", "varied", 82, 139, "kl", "end") + reihe(124, kind2, her, mut=1)
    s += T("Breite und Dach von B, der Rest von A; dann eine kleine Änderung", "width and roof from B, the rest from A; then one small change", 252, 166, "kl")
    return s


# ------------------------------------------------------------------ 10  Grundriss mit Möbeln, Bewegungsflächen und Wegen
M, OX, OY = 32, 22, 22   # Pixel je Meter, Ursprung


def m(x, y):
    return OX + x * M, OY + y * M


def rect_m(x, y, w, h, cls, extra=""):
    X, Y = m(x, y)
    return f'<rect class="{cls}" x="{X:.1f}" y="{Y:.1f}" width="{w * M:.1f}" height="{h * M:.1f}"{extra}/>'


def bild_grundriss():
    s = rect_m(0, 0, 6.9, 4.2, "pr")
    s += rect_m(2.6, 0, 4.3, 4.2, "bsoft")
    # Bewegungsflächen (gestrichelt)
    s += rect_m(4.2, 0.6, 2.7, 1.0, "gh") + rect_m(4.2, 2.1, 2.4, 2.0, "gh") + rect_m(0.0, 2.2, 2.0, 0.6, "gh") + rect_m(0.95, 0.5, 0.8, 0.8, "gh")
    # Möbel
    s += rect_m(4.2, 0.0, 2.7, 0.6, "r")                         # Küchenzeile
    s += rect_m(4.6, 2.7, 1.6, 0.8, "r")                         # Tisch
    for cx in (4.95, 5.55):
        s += rect_m(cx, 2.25, 0.4, 0.4, "kast") + rect_m(cx, 3.55, 0.4, 0.4, "kast")
    s += rect_m(0.0, 2.8, 2.0, 1.4, "r")                         # Bett
    s += rect_m(0.0, 0.0, 0.9, 0.9, "r") + rect_m(1.15, 0.05, 0.4, 0.45, "r") + rect_m(1.8, 0.0, 0.6, 0.45, "r")   # Dusche, WC, Waschtisch
    # Wände mit Türöffnungen
    X0, Y0 = m(0, 0)
    X1, Y1 = m(6.9, 4.2)
    xw = m(2.6, 0)[0]
    s += (f'<path class="wi" d="M{xw} {Y0} V{m(0, 0.35)[1]} M{xw} {m(0, 1.15)[1]} V{m(0, 2.6)[1]} M{xw} {m(0, 3.4)[1]} V{Y1}'
          f' M{X0} {m(0, 1.4)[1]} H{xw}"/>')
    s += f'<path class="wa" d="M{m(4.0, 4.2)[0]} {Y1} H{X1} V{Y0} H{X0} V{Y1} H{m(3.0, 4.2)[0]}"/>'
    s += f'<line class="tu" x1="{xw}" y1="{m(0, 0.35)[1]}" x2="{xw}" y2="{m(0, 1.15)[1]}"/><line class="tu" x1="{xw}" y1="{m(0, 2.6)[1]}" x2="{xw}" y2="{m(0, 3.4)[1]}"/>'
    s += f'<line class="tu" x1="{m(3.0, 0)[0]}" y1="{Y1}" x2="{m(4.0, 0)[0]}" y2="{Y1}" style="stroke-width:4"/>'
    # Wege vom Eingang (blau gestrichelt)
    def weg(*pkte):
        return '<polyline class="lb" points="' + " ".join("%.1f,%.1f" % m(x, y) for x, y in pkte) + '" style="stroke-dasharray:4 3"/>'
    s += weg((3.5, 4.1), (3.5, 0.75), (2.7, 0.75)) + weg((3.5, 3.0), (2.7, 3.0)) + weg((3.5, 1.2), (4.7, 1.2))
    # Beschriftung
    s += T("Bad", "Bath", *m(0.45, 1.28), "kl") + T("Schlafen", "Sleeping", *m(1.3, 2.05), "kl")
    s += T("Atelier · Essen", "Studio · dining", *m(5.4, 1.98), "kl") + T("Kochen", "Kitchen", *m(5.55, 0.42), "k9")
    s += T("Eingang", "Entrance", *m(3.5, 4.2 + 0.62), "k9")
    lx = OX + 6.9 * M + 16
    s += f'<rect class="gh" x="{lx}" y="40" width="22" height="12"/>' + T("Bewegungs-", "clearance", lx + 28, 50, "kl", "start") + T("fläche", "", lx + 28, 64, "kl", "start")
    s += f'<line class="lb" x1="{lx}" y1="90" x2="{lx + 22}" y2="90" style="stroke-dasharray:4 3"/>' + T("Weg, 0,80 m", "route, 0.80 m", lx + 28, 94, "kl", "start")
    s += T("breit, nie", "wide, never", lx + 28, 108, "kl", "start") + T("durchs Bad", "through bathroom", lx + 28, 122, "kl", "start")
    s += f'<line class="tu" x1="{lx}" y1="146" x2="{lx + 22}" y2="146"/>' + T("Türen", "doors", lx + 28, 150, "kl", "start")
    return s


# ------------------------------------------------------------------ 11  KI-Bilder
def bild_ki():
    s = ""
    # 1 Modell
    s += kasten(10, 16, 128, 150, ("3D-Modell", "3D model"), [("der Variante", "of the variant")])
    s += ('<g transform="translate(14 60) scale(0.62)">' + bild_gebaeude() + "</g>")
    s += pf(140, 90, 162, 90)
    # 2 Farbvorlage
    s += kasten(166, 16, 150, 150, ("Farbvorlage", "Colour template"), [("jede Objektart", "each kind of object"), ("eine eigene Farbe", "its own colour")])
    s += '<rect class="soft" x="196" y="96" width="90" height="56"/><rect class="lg" x="196" y="96" width="90" height="56"/>'
    s += '<rect class="bsoft" x="206" y="108" width="30" height="24"/><rect class="lb" x="206" y="108" width="30" height="24"/>'
    s += '<rect class="rg" x="250" y="114" width="16" height="38"/><path class="b2" d="M190 96 L241 78 L292 96 Z"/>'
    s += kasten(166, 176, 150, 48, ("Prompt", "Prompt"), [("Farbe, Objekt, Lage, Anzahl", "colour, object, position, count")], ty=20, z0=37)
    s += pf(318, 90, 340, 90) + '<path class="ar" d="M318 200 H330 V96" style="fill:none"/>'
    # 3 Bilddienst
    s += kasten(344, 16, 128, 150, ("Bilddienst", "Image service"), [("Gemini oder", "Gemini or"), ("OpenAI,", "OpenAI,"), ("eigener Schlüssel", "your own key")])
    s += pf(474, 90, 496, 90)
    # 4 KI-Bild
    s += kasten(500, 16, 128, 150, ("KI-Bild", "AI image"), [("Farben werden", "colours become"), ("Materialien", "materials")])
    s += '<rect class="bsoft" x="512" y="82" width="104" height="70" rx="3"/><rect class="soft" x="512" y="132" width="104" height="20"/>'
    s += '<path class="pr" d="M538 136 V108 L565 94 L592 108 V136 Z"/><path class="wi" d="M538 136 V108 L565 94 L592 108 V136" style="stroke-width:1"/>'
    s += '<rect class="lb" x="546" y="114" width="14" height="12"/><circle class="gh" cx="527" cy="118" r="10"/><circle class="gh" cx="604" cy="114" r="9"/>'
    s += pf(630, 90, 652, 90)
    # 5 Prüfung
    s += kasten(656, 16, 196, 150, ("Bildprüfung", "Image check"), [("ein Sprachmodell vergleicht", "a language model compares"), ("Objekt für Objekt", "object by object")])
    s += f'<circle class="kn" cx="676" cy="96" r="6"/><path class="lb" d="M673 96 l2.5 3 l4.5 -6"/>' + T("passt: ins Archiv", "fits: into the archive", 688, 100, "kl", "start")
    s += kreuz(676, 122, 5) + T("fällt durch: einmal neu", "fails: render once more", 688, 126, "kl", "start")
    s += kreuz(676, 148, 5) + T("wieder nicht: aussortiert", "fails again: set aside", 688, 152, "kl", "start")
    return s


# ------------------------------------------------------------------ 12  Die Kette
def schleuse(x, nr):
    s = f'<rect class="kastb" x="{x - 7}" y="24" width="14" height="128" rx="3" style="stroke-width:2"/>'
    s += "".join(f'<line class="lb" x1="{x - 7}" y1="{y}" x2="{x + 7}" y2="{y}"/>' for y in range(40, 150, 16))
    s += T(f"Schleuse {nr}", f"Gate {nr}", x, 16, "bu")
    s += pf(x, 156, x, 186, "arr", "spitzer")
    return s


def bild_kette():
    s = ""
    s += kasten(8, 40, 92, 96, ("Export", "Export"), [("Geometrie", "geometry"), ("aus der App", "from the app")])
    s += pf(102, 88, 116, 88)
    s += kasten(120, 40, 118, 96, ("Möbel", "Furniture"), [("nachräumen,", "tidy up,"), ("Fassade bleibt", "facade stays"), ("gesperrt", "locked")])
    s += pf(240, 88, 254, 88)
    s += kasten(258, 40, 150, 96, ("Schnelle Schritte", "Fast steps"), [("Konstruktion, Detail,", "structure, detail,"), ("Kosten, Blätter", "costs, sheets"), ("unter 1 Minute", "under 1 minute")])
    s += pf(410, 88, 422, 88) + schleuse(434, 2) + pf(446, 88, 458, 88)
    s += kasten(462, 40, 132, 96, ("Archicad", "Archicad"), [("Modell und", "model and"), ("Eingabeplan,", "planning drawing,"), ("einmal je Haus", "once per house")], "kastb")
    s += pf(596, 88, 608, 88)
    s += kasten(612, 40, 104, 96, ("Abschluss", "Finish"), [("alle Blätter", "all sheets"), ("mit Eingabeplan", "with drawing")])
    s += pf(718, 88, 730, 88) + schleuse(742, 3) + pf(754, 88, 766, 88)
    s += kasten(770, 40, 84, 96, ("Archiv", "Archive"), [("Design", "Design"), ("Explorer", "Explorer")])
    s += T("sichtbarer Widerspruch: Haus wird zurückgehalten", "visible contradiction: the house is held back", 588, 212, "kl")
    s += '<path class="lr" d="M434 194 H742" style="stroke-dasharray:4 3"/>'
    s += T("etwa 10 Minuten je Haus (Median), mehrere Häuser parallel", "about 10 minutes per house (median), several houses in parallel", 220, 172, "kl")
    return s


# ------------------------------------------------------------------ 13  Schleuse: Bild gegen Plan
def bild_widerspruch():
    def haus(x0, fehlt=False):
        s = f'<path class="pr" d="M{x0} 140 V70 L{x0 + 75} 40 L{x0 + 150} 70 V140 Z"/><path class="wi" d="M{x0} 140 V70 L{x0 + 75} 40 L{x0 + 150} 70 V140" style="stroke-width:1.3"/>'
        s += f'<line class="ln" x1="{x0 - 10}" y1="140" x2="{x0 + 160}" y2="140"/>'
        s += f'<rect class="bsoft" x="{x0 + 16}" y="82" width="34" height="30"/><rect class="lb" x="{x0 + 16}" y="82" width="34" height="30"/>'
        s += f'<rect class="lb" x="{x0 + 66}" y="94" width="18" height="46"/>'
        if fehlt:
            s += f'<rect class="lr" x="{x0 + 102}" y="82" width="30" height="30" style="stroke-dasharray:4 3"/>' + kreuz(x0 + 117, 97, 8)
        else:
            s += f'<rect class="bsoft" x="{x0 + 102}" y="82" width="30" height="30"/><rect class="lb" x="{x0 + 102}" y="82" width="30" height="30"/>'
        return s
    s = T("KI-Bild", "AI image", 95, 22, "kt") + haus(20)
    s += T("Plan", "Drawing", 325, 22, "kt") + haus(250, True)
    s += T("Fenster fehlt im Plan: sichtbarer Widerspruch", "window missing in the drawing: visible contradiction", 210, 166, "kl")
    return s


# ------------------------------------------------------------------ 14  Waffeln: was schiefging
def waffel(rot, n=132, titel=("", ""), zeile=("", "")):
    s = T(*titel, 2, 26, "gz", "start") + T(*zeile, 2, 48, "wl", "start")
    for i in range(n):
        x, y = 2 + (i % 33) * 15, 62 + (i // 33) * 15
        s += f'<rect class="{"rr" if i < rot else "kast"}" x="{x}" y="{y}" width="12" height="12" rx="2"/>'
    return s


# ------------------------------------------------------------------ Inhalt
def figur(svg_html, td, te, sd, se, cls=""):
    return tafel(svg_html, td, te, sd, se, cls)


def nr(n, de, en, tde, ten):
    return f'<span class="n">{n}</span>' + L(f"<b>{de}</b>{tde}", f"<b>{en}</b>{ten}")


def film_tafel(svg_html, n, de, en, tde, ten):
    return f'<figure class="tafel">{svg_html}<figcaption>{nr(n, de, en, tde, ten)}</figcaption></figure>'


INHALT = []

# 1 Worum es geht
INHALT.append(abschnitt("aufgabe", "Worum es geht: erst die Form, dann der Entwurf", "What it is about: first the form, then the design",
    '<div class="zwei"><div>'
    + P("Auf einer Obstbaumwiese in Weimar soll ein kleines Gartenatelier stehen, etwa so groß wie der Pavillon, der heute dort steht: "
      "rund 29 Quadratmeter. Bevor jemand Räume und Möbel plant, fragt die Konzeptstudie: <b>Welche Formen kann dieses Haus überhaupt haben?</b>",
      "A small garden studio is to stand on an orchard meadow in Weimar, about as large as the pavilion that stands there today: "
      "around 29 square metres. Before anyone plans rooms and furniture, the Concept Study asks: <b>what forms can this house take at all?</b>")
    + P("Dafür entwirft nicht ein Mensch eine Lösung. Ein Programm im Browser erzeugt Tausende Varianten, prüft jede gegen dieselben Bedingungen "
        "und zeigt die verschiedensten. Du merkst dir gute Varianten, und aus ihnen entsteht die nächste Generation, bis zu Grundriss, Fassade, "
        "Innenansicht und Bild.",
        "So no single person designs one solution. A program in the browser generates thousands of variants, checks each against the same "
        "constraints and shows the most different ones. You keep the good ones, and the next generation grows from them, all the way to "
        "floor plan, facade, interior view and image.")
    + "</div>"
    + figur(svg(bild_ort(), "0 0 420 240", "Ort"), "Der Ort, bewusst abstrakt", "The site, deliberately abstract",
            "Jede Variante steht mit ihrer Mitte dort, wo heute der Pavillon steht. Bäume und Grenzabstände spielen keine Rolle.",
            "Every variant stands with its centre where the pavilion stands today. Trees and boundary distances play no part.")
    + "</div>"
    + f'<figure class="tafel diag" style="margin-top:22px">{svg(bild_ueberblick(), "0 0 860 172", "Ablauf der Studie", 860)}'
    + f'<figcaption>{L("<b>Der Kreislauf der Studie</b>Aus Rahmen und Rezept entstehen Kandidaten. Nur gültige kommen in den Vorrat, die verschiedensten werden gezeigt, und deine Favoriten werden Eltern.", "<b>The cycle of the study</b>Frame and recipe produce candidates. Only valid ones enter the pool, the most different are shown, and your favourites become parents.")}</figcaption></figure>'))

# 2 Rezept
INHALT.append(abschnitt("rezept", "Ein Rezept statt eines Hauses", "A recipe instead of a house",
    '<div class="zwei"><div>'
    + P("Jede Variante ist zuerst eine kurze Liste aus Zahlen und Namen, wie ein Rezept. Einen Eintrag nennt man <b>Gen</b>: etwa die Länge "
        "eines Riegels (eines länglichen Baukörpers) als Zahl zwischen 0 und 1 oder die Dachform als Name. Die App übersetzt die Zahl in ein Maß "
        "im erlaubten Bereich: 0 ist das kleinste, 1 das größte erlaubte Maß. Alle Gene einer Variante zusammen heißen <b>Genotyp</b>.",
        "At first every variant is a short list of numbers and names, like a recipe. One entry is called a <b>gene</b>: for example the "
        "length of a linear block as a number between 0 and 1, or the roof form as a name. The app translates the number into a dimension within "
        "the permitted range: 0 is the smallest, 1 the largest permitted value. All the genes of a variant together are its <b>genotype</b>.")
    + P("Aus dem Genotyp rechnet die App die sichtbare Form, den <b>Phänotyp</b>. Gespeichert wird nur das Rezept. Darum sind Studien klein, und "
        "dieselbe Saat (die Startzahl des Zufalls) ergibt mit demselben Rezept immer dieselben Varianten. Als kurzer Text-Code lässt sich jede "
        "Variante teilen, etwa als Haftnotiz auf einem Miro-Board.",
        "From the genotype the app computes the visible form, the <b>phenotype</b>. Only the recipe is stored. That is why studies are small, and "
        "the same seed (the starting number of the random generator) with the same recipe always gives the same variants. Every variant can be "
        "shared as a short text code, for example as a sticky note on a Miro board.")
    + P("Das Prinzip stammt aus der evolutionären Architektur (John Frazer, 1995) und ist aus Werkzeugen wie Galapagos in Grasshopper bekannt.",
        "The principle comes from evolutionary architecture (John Frazer, 1995) and is familiar from tools such as Galapagos in Grasshopper.")
    + "</div>"
    + figur(svg(bild_genotyp(), "0 0 432 214", "Genotyp und Phänotyp"), "Vom Rezept zur Form", "From recipe to form",
            "Ein Beispiel: Sechs Gene beschreiben einen Winkel mit Satteldach und Veranda, leicht gegen Norden gedreht.",
            "An example: six genes describe an L-shape with a gable roof and a veranda, turned slightly away from north.")
    + "</div>"))

# 3 Zwei Arten von Regeln
KARTEN_REGELN = "".join([
    karte("Rahmen", "Frame",
          "Grundfläche, innen gemessen, wie der heutige Pavillon: 29 m² ± 1,5 m². Nutzfläche samt Galerie höchstens 45 m², höchstens 6,50 m hoch, "
          "jeder Teil mindestens 2,60 m breit.",
          "Floor area, measured inside, like today’s pavilion: 29 m² ± 1.5 m². Usable area including any gallery at most 45 m², at most 6.50 m high, "
          "every part at least 2.60 m wide.", ICO["rahmen"]),
    karte("Möbel passen", "Furniture fits",
          "Jeder Bereich hat Platz für seine Mindestmöblierung, etwa Atelier · Essen 2,40 × 2,80 m oder Schlafen 2,00 × 2,60 m.",
          "Every zone has room for its minimum furniture, such as studio · dining 2.40 × 2.80 m or sleeping 2.00 × 2.60 m.", ICO["moebel"]),
    karte("Wege", "Routes",
          "Von der Eingangstür führt ein mindestens 0,80 m breiter Weg in jeden Bereich, nie durchs Bad. Das Bad hat genau eine Tür.",
          "A route at least 0.80 m wide connects the entrance to every zone without passing through the bathroom. The bathroom has exactly one door.", ICO["weg"]),
    karte("Licht und Ausblick", "Light and view",
          "Fensterfläche mindestens ein Achtel der Raumfläche (Thüringer Bauordnung). Das Atelier hat mindestens 1 m² Klarglas auf Augenhöhe.",
          "Window area at least one eighth of the room area (Thuringian building code). The studio has at least 1 m² of clear glass at eye level.", ICO["licht"]),
])

INHALT.append(abschnitt("regeln", "Zwei Arten von Regeln", "Two kinds of rules",
    P("Die wichtigste Entscheidung der Studie ist eine Trennung. <b>Bedingungen</b> gelten für jede Variante, ohne Ausnahme; in der App stehen sie "
      "unter „Annahmen“. <b>Generative Regeln</b> legen im „Rezept“ fest, woraus Varianten entstehen und wie oft. Beides lässt sich ändern. "
      "Etwa jede zwanzigste Variante darf als <b>Joker ↯</b> eine generative Regel brechen, als Provokation, nie aber eine Bedingung.",
      "The most important decision in the study is a separation. <b>Constraints</b> apply to every variant, without exception; in the app they sit "
      "under “assumptions”. <b>Generative rules</b> in the “recipe” decide what variants are made from and how often. Both can be changed. "
      "Roughly one variant in twenty may break a generative rule as a <b>wildcard ↯</b>, as a provocation, but never a constraint.")
    + '<div class="paar2">'
    + figur(svg(bild_sieb(), "0 0 400 196", "Sieb"), "Bedingungen wirken wie ein Sieb", "Constraints work like a sieve",
            "Jeder zufällig gezogene Kandidat wird geprüft. Wer auch nur eine Bedingung verfehlt, fällt heraus.",
            "Every candidate drawn at random is checked. Any candidate that fails even one constraint is rejected.")
    + figur(svg(bild_mischpult(), "0 0 400 196", "Rezept"), "Das Rezept wirkt wie ein Mischpult", "The recipe works like a mixing desk",
            "Für jedes Formprinzip, jede Dachform, jeden Grundriss- und Fassadentyp stellst du ein, wie oft es vorkommt, oder schaltest es aus.",
            "For every form principle, roof form, floor plan type and facade type you set how often it appears, or switch it off.")
    + "</div>"
    + f'<div class="grid">{KARTEN_REGELN}</div>'))

# 4 Drei Ebenen
INHALT.append(abschnitt("ebenen", "Drei Ebenen: Gebäude, Grundriss, Fassade", "Three levels: building, floor plan, facade",
    P("Die Studie arbeitet in der Reihenfolge, in der man auch entwirft: erst die Form, dann die Räume, dann die Hülle. Jede Ebene hat eigene Gene, "
      "Kennzahlen und Bedingungen. Je Gebäude-Generation hält die App bis zu 3.000 gültige Kandidaten vorrätig, je Volumen bis zu 300 Grundrisse "
      "und je Grundriss bis zu 250 Fassaden.",
      "The study works in the order in which one also designs: first the form, then the rooms, then the envelope (the outer surfaces). Each level has its own genes, "
      "metrics and constraints. For each building generation the app keeps up to 3,000 valid candidates in its pool, up to 300 floor plans per "
      "volume and up to 250 facades per floor plan.")
    + '<div class="film4">'
    + film_tafel(svg(bild_gebaeude(), "0 0 200 140", "Gebäude"), 1, "Gebäude", "Building",
                 "Formprinzip, Maße, Dach, Drehung gegen Norden, Veranda oder Wintergarten.",
                 "Form principle, dimensions, roof, rotation against north, veranda or conservatory.")
    + film_tafel(svg(bild_grundriss_mini(), "0 0 200 140", "Grundriss"), 2, "Grundriss", "Floor plan",
                 "Atelier mit Essen, Kochen, Bad und Schlafen, mit Möbeln, Türen und Wegen.",
                 "Studio with dining, kitchen, bathroom and sleeping, with furniture, doors and routes.")
    + film_tafel(svg(bild_fassade_mini(), "0 0 200 140", "Fassade"), 3, "Fassade", "Facade",
                 "Fenster, Bekleidung und Ausdruck. Jede Fassade erfüllt die Bedingungen für Tageslicht und Ausblick.",
                 "Windows, cladding and expression. Every facade meets the requirements for daylight and views.")
    + film_tafel(svg(bild_grundriss_an_fassade(), "0 0 200 158", "Grundriss an Fassade"), 4, "Und zurück", "And back",
                 "Zu einer festen Fassade entstehen neue Grundrisse, die zu Fenstern und Tür passen.",
                 "For a fixed facade, new floor plans are made that fit its windows and door.")
    + "</div>"))

# 5 Vielfalt
INHALT.append(abschnitt("vielfalt", "Woher die Vielfalt kommt: ein Katalog", "Where the diversity comes from: a catalogue",
    P("Vielfalt entsteht nicht aus Zufall allein, sondern aus einem <b>Katalog</b> von Möglichkeiten, die sich kombinieren lassen. Viele stammen aus "
      "Vorbildern der Architektur, etwa die überhöhte Mitte aus Georg Muches Haus am Horn (Weimar 1923) oder der Kern mit Bad und Küche aus dem "
      "Farnsworth House. Andere kommen aus eigenen Recherchen, etwa zur Verglasung runder Häuser.",
      "Diversity does not come from chance alone but from a <b>catalogue</b> of possibilities that can be combined. Many come from architectural "
      "precedents, such as the raised centre from Georg Muche’s Haus am Horn (Weimar 1923) or the core with bathroom and kitchen from the Farnsworth "
      "House. Others come from our own research, for example on glazing round houses.")
    + f'<figure class="tafel diag" style="margin-top:14px">{svg(bild_formen(), "0 0 790 204", "Formprinzipien", 790)}'
    + svg(bild_daecher(), "0 0 790 200", "Dachformen", 790)
    + f'<figcaption>{L("<b>12 Formprinzipien und 11 Dachformen</b>schematisch: oben die Gebäudeformen von oben gesehen, unten die Dächer von der Seite. „Zelt · Kegel“ ist eine Dachform: über dem Kreis wird das Zeltdach zum Kegel. Dazu kommen Einschnitte, Abtreppungen, Erker, Veranda oder Wintergarten. Auf Wunsch heben Stützen das Haus über den Garten.", "<b>12 form principles and 11 roof forms</b>schematic: the upper rows show the building shapes from above, the lower rows the roofs from the side. “Tent · cone” is a single roof form: over a circle the tent roof becomes a cone. Further options are cut-outs, stepped forms, bay windows, a veranda or a conservatory. Optional columns raise the house above the garden.")}</figcaption></figure>'
    + '<div class="zahlen">'
    + zahl("12", "Formprinzipien", "form principles") + zahl("11", "Dachformen", "roof forms")
    + zahl("22", "Fassadentypen in fünf Gruppen", "facade types in five groups") + zahl("8", "Bekleidungen", "claddings")
    + zahl("7", "Bauweisen, vom Holzrahmen bis zum Lehmstein", "construction systems, from timber frame to clay block")
    + L('<div class="zahl"><span class="zw">≈ 1.550</span><span class="zl">erkennbar verschiedene Häuser</span></div>',
        '<div class="zahl"><span class="zw">≈ 1,550</span><span class="zl">recognisably different houses</span></div>', "div")
    + "</div>"
    + P("Erkennbar verschieden heißt: anders in mindestens zwei von vier sichtbaren Merkmalen, nämlich Form, Dach, Zusatz (etwa Erker oder Veranda) "
        "und Fassade (Stand 18.11.2026). Der Katalog der Bauweisen kennt neun Aufbauten; zwei davon, Porenbeton als Alternative zum Ziegel und "
        "Stampflehm als Option, zieht die App nicht. Von den 222 Häusern im Archiv stammen 78 aus der Fassung mit Bauweise; sie verteilen sich auf alle sieben.",
        "Recognisably different means: different in at least two of four visible features, namely form, roof, addition (such as a bay window or "
        "veranda) and facade (as of 18 Nov 2026). The catalogue of construction systems holds nine build-ups; the app does not draw two of them, "
        "aerated concrete as an alternative to brick and rammed earth as an option. Of the 222 houses in the archive, 78 come from the version with "
        "construction systems; they are spread over all seven.", "klein")))

# 6 Die verschiedensten zuerst
INHALT.append(abschnitt("auswahl", "Die verschiedensten zuerst", "The most different first",
    P("Viele Programme suchen die eine beste Lösung. Die Konzeptstudie nicht: Sie sucht die Varianten, die sich am stärksten voneinander "
      "unterscheiden. <b>Was gut ist, entscheidest du.</b> Das Verfahren heißt <b>Maximin</b>: Für jede noch nicht gezeigte Variante bestimmt die "
      "App den Abstand zur ähnlichsten schon gezeigten. Dann nimmt sie die Variante, bei der dieser Abstand am größten ist. So zeigt sie zuerst die 100 verschiedensten aus dem Vorrat; ein Regler holt mehr oder weniger. "
      "Die Idee ähnelt der Suche nach Neuem (Novelty Search, Lehman und Stanley 2011).",
      "Many programs look for the one best solution. The Concept Study does not: it looks for the variants that differ most from each other. "
      "<b>What is good is up to you.</b> The method is called <b>maximin</b>: for each variant not yet shown, the app measures the distance to the "
      "most similar variant already shown. It then takes the variant for which this distance is largest. So it first shows the 100 most different ones from the pool; a slider brings more or fewer. The idea resembles the "
      "search for novelty (novelty search, Lehman and Stanley 2011).")
    + '<div class="film4">'
    + film_tafel(svg(bild_maximin(1), "0 0 200 140", "1"), 1, "Anfangen", "Start", "Eine Variante aus dem Vorrat (graue Punkte).", "One variant from the pool (grey dots).")
    + film_tafel(svg(bild_maximin(2), "0 0 200 140", "2"), 2, "Weit weg", "Far away", "Als Nächstes die Variante, die am weitesten entfernt liegt.", "Next, the variant that lies furthest away.")
    + film_tafel(svg(bild_maximin(3), "0 0 200 140", "3"), 3, "Von allen weit weg", "Far from all", "Es zählt der Abstand zum nächsten schon gewählten Punkt.", "What counts is the distance to the nearest point already chosen.")
    + film_tafel(svg(bild_maximin(9), "0 0 200 140", "4"), 4, "Gut verteilt", "Well spread", "Nach wenigen Schritten deckt die Auswahl das ganze Feld ab.", "After a few steps the selection covers the whole field.")
    + "</div>"
    + P("Schematisch: Jeder Punkt ist eine Variante, nahe Punkte sind ähnliche Varianten.", "Schematic: each dot is a variant, nearby dots are similar variants.", "klein")
    + '<div class="zwei" style="margin-top:18px"><div>'
    + f'<h3>{L("Kennzahlen machen Unterschiede sichtbar", "Metrics make differences visible")}</h3>'
    + P("Jede Variante hat Kennzahlen, etwa Grundfläche, Höhe, Hülle je Volumen, Anteil der Südfassade, Wege und Fensterfläche. Die App zeigt sie "
        "in einem Diagramm mit <b>parallelen Achsen</b> (parallele Koordinaten nach Alfred Inselberg). Jede Achse steht für eine Kennzahl, jede Linie "
        "für eine Variante. Zieht man an einer Achse einen Bereich auf, bleiben nur die Varianten darin. "
        "Eine <b>selbstorganisierende Karte</b> (nach Teuvo Kohonen) legt ähnliche Varianten nebeneinander.",
        "Every variant has metrics, such as floor area, height, envelope per volume, share of south facade, routes and window area. The app shows "
        "them in a <b>parallel coordinates</b> chart (after Alfred Inselberg): each axis stands for a metric, each line for a variant. Drag a range "
        "on one axis and only the variants inside it remain. "
        "A <b>self-organising map</b> (after Teuvo Kohonen) places similar variants next to each other.")
    + "</div>"
    + figur(svg(bild_parallel(), "0 0 420 226", "Parallele Koordinaten"), "Filtern an den Achsen", "Filtering on the axes",
            "Blau: die Varianten im gezogenen Bereich der Höhe. Grau: alle anderen.",
            "Blue: the variants inside the dragged height range. Grey: all the others.")
    + "</div>"))

# 7 Weiterzüchten
INHALT.append(abschnitt("zuechten", "Du wählst, die App züchtet weiter", "You choose, the app keeps breeding",
    '<div class="zwei" style="align-items:start"><div>'
    + P("Gute Varianten merkst du dir mit einem Stern. Sie werden <b>Eltern</b>. Aus ihnen erzeugt die App Nachkommen: durch kleine Änderungen "
        "und durch <b>Kreuzung</b>, bei der ein Kind Gene von zwei Eltern übernimmt. Jeder Nachkomme muss wieder alle Bedingungen erfüllen. "
        "Du bestimmst, wie weit sich die Kinder von den Eltern entfernen dürfen. Außerdem kannst du Eigenschaften <b>sperren</b> (etwa „immer "
        "Satteldach“), Varianten <b>verwerfen</b>, sodass neue Generationen ähnliche meiden, und jede Variante von Hand <b>bearbeiten</b>; "
        "auch dann wird jede Änderung geprüft.",
        "You mark good variants with a star. They become <b>parents</b>. From them the app creates offspring: through small changes and through "
        "<b>crossover</b>, where a child takes genes from two parents. Every offspring must again meet all constraints. You decide how far the "
        "children may move away from their parents. You can also <b>lock</b> properties (such as “always a gable roof”), <b>discard</b> variants "
        "so that new generations avoid similar ones, and <b>edit</b> any variant by hand; even then every change is checked.")
    + f'<figure class="tafel" style="margin-top:14px">{svg(bild_kreuzung(), "0 0 420 176", "Kreuzung")}'
    + f'<figcaption>{L("<b>Kreuzung und Änderung</b>Ein Kind übernimmt einige Gene von Elter B (blau), den Rest von Elter A. Eine kleine Änderung verschiebt dann einen Wert.", "<b>Crossover and change</b>A child takes some genes from parent B (blue), the rest from parent A. A small change then shifts one value.")}</figcaption></figure>'
    + "</div>"
    + figur(svg(bild_kreislauf(), "0 0 460 268", "Kreislauf"), "Der Kreislauf einer Generation", "The cycle of one generation",
            "Zeigen, merken, Nachkommen bilden, prüfen, und wieder von vorn. Ein Stammbaum hält fest, welche Generation woraus entstanden ist.",
            "Show, star, create offspring, check, and round again. A family tree records which generation came from which.")
    + "</div>"))

# 8 Grundrisse
HEUR = [("Bad am Schlafen – nur geprüft", "Bathroom next to sleeping – only checked", 30, False), ("Bad am Schlafen – bevorzugt", "Bathroom next to sleeping – favoured", 70, True),
        ("mehr als 1 m² Gang – nur geprüft", "more than 1 m² of corridor – only checked", 28, False), ("mehr als 1 m² Gang – bevorzugt", "more than 1 m² of corridor – favoured", 8, True)]
heur_html = "".join(f'<div class="row{" neu" if neu else ""}"><span class="lab">{L(de, en)}</span><div class="bar"><span style="width:{w}%"></span></div>'
                    f'<span class="w">{L(f"{w} %", f"{w}%")}</span></div>' for de, en, w, neu in HEUR)

INHALT.append(abschnitt("grundriss", "Grundrisse: Möbel, Wege und gute Gewohnheiten", "Floor plans: furniture, routes and good habits",
    P("Für ein gewähltes Volumen teilt die App den Raum in Bereiche: Atelier mit Essen, Kochen, Bad und Schlafen. In jeden Bereich stellt sie "
      "Möbel mit ihrer <b>Bewegungsfläche</b>, also dem Platz, den man zum Benutzen braucht: 1,00 m vor der Küchenzeile, 0,80 m hinter jedem "
      "Stuhl, 0,60 m neben dem Bett. Nichts darf sich überschneiden, kein Türflügel in eine Bewegungsfläche schlagen.",
      "For a chosen volume the app divides the space into zones: studio with dining, kitchen, bathroom and sleeping. Into every zone it places "
      "furniture with its <b>clearance</b>, the space you need to use it: 1.00 m in front of the kitchen run, 0.80 m behind every chair, "
      "0.60 m beside the bed. Nothing may overlap, and no door leaf may swing into a clearance.")
    + '<div class="zwei" style="align-items:start;margin-top:8px">'
    + figur(svg(bild_grundriss(), "0 0 380 190", "Grundriss"), "Ein Grundriss, schematisch", "A floor plan, schematic",
            "Die Küche liegt offen am Atelier, das Bad hat genau eine Tür, und blaue Wege führen vom Eingang in jeden Bereich.",
            "The kitchen opens onto the studio, the bathroom has exactly one door, and blue routes lead from the entrance into every zone.")
    + "<div>"
    + f'<h3>{L("Gute Gewohnheiten wirken erst, wenn die App sie beim Erzeugen bevorzugt", "Good habits only work when the app favours them during generation")}</h3>'
    + P("Manche Regeln sind keine Pflicht, sondern gute Gewohnheiten: Bad nah am Schlafen, Küche nicht am Schlafen, ein großes Atelier, wenig Gang. "
        "Zuerst hat die App sie nur geprüft. Sie wirkten kaum, weil die Auswahl allein nach Verschiedenheit ging. Erst als die App solche Grundrisse "
        "schon beim Erzeugen bevorzugte, mit einem <b>Gewicht</b> (einem Wert, der festlegt, wie stark eine Eigenschaft zählt), änderten sich die "
        "Ergebnisse deutlich. Das haben wir an 200 Baukörpern gemessen:",
        "Some rules are not obligations but good habits: bathroom near sleeping, kitchen not next to sleeping, a large studio, little corridor. "
        "At first the app only checked them. They had hardly any effect, because selection went by diversity alone. Only when the app favoured such "
        "layouts during generation, with a <b>weight</b> (a value that sets how strongly a feature counts), did the results change clearly. We "
        "measured this on 200 building volumes:")
    + f'<div class="rows heur">{heur_html}</div>'
    + "</div></div>"))

# 9 KI-Bilder
INHALT.append(abschnitt("bilder", "Bilder mit KI, auf Wunsch", "Images with AI, if you want them",
    P("Die ganze App ist im Gespräch mit der KI Claude entstanden. Sie selbst rechnet aber <b>ohne KI</b>: Jede Variante folgt nachvollziehbar aus "
      "ihrem Rezept. KI kommt in der App nur bei den Bildern dazu, und nur auf Wunsch: Sie erzeugt Bilder einer Variante, und ein Sprachmodell prüft "
      "sie. Dafür macht die App aus dem 3D-Modell eine Vorlage, "
      "außen und innen. Im <b>Farbcode</b> hat jede Objektart eine eigene Farbe; die App misst, was wo im Bild liegt, und schreibt es in den <b>Prompt</b>, die schriftliche Anweisung an die KI. "
      "Ein Bilddienst ersetzt die Farben durch Materialien. Übertragen werden nur Vorlage und Prompt, mit deinem eigenen Schlüssel (dem persönlichen Zugangscode für den Bilddienst).",
      "The whole app was built in conversation with the AI Claude. But the app itself computes <b>without AI</b>: every variant follows traceably "
      "from its recipe. In the app, AI is only used for images, and only if you want it: it creates images of a variant, and a language model "
      "checks them. For this the app turns the 3D model into "
      "a template, outside and inside. In the <b>colour code</b> each kind of object has its own colour; the app measures what lies where in the "
      "image and writes it into the <b>prompt</b>, the written instruction to the AI. An image service replaces the colours with materials. Only the template and the prompt are sent, with "
      "your own key (your personal access code for the image service).")
    + f'<figure class="tafel diag" style="margin-top:14px">{svg(bild_ki(), "0 0 860 230", "KI-Bild", 860)}</figure>'
    + '<div class="zwei" style="margin-top:14px">'
    + bild(IMG + "ks_ki_aussen.webp", "Vorlage aus der App und KI-Bild nebeneinander", "Template from the app and AI image side by side",
           "Vorlage und Bild", "Template and image",
           "Links die Vorlage aus der App, rechts das KI-Bild. Form, Dach, Oberlicht und Fensterlagen sind übernommen.",
           "Left the template from the app, right the AI image. Form, roof, skylight and window positions are carried over.")
    + lehre("Ein KI-Bild ist kein Entwurf", "An AI image is not a design",
            "Der Prompt verlangt, die Geometrie genau zu übernehmen. Trotzdem weicht das Bild manchmal ab: In einem Innenbild hat die KI ein Bett und "
            "eine Küchenzeile ergänzt, wo die Vorlage nur Platz zeigt. Darum vergleicht ein Sprachmodell jedes Bild Objekt für Objekt mit der Vorlage. "
            "Diese Prüfung findet nicht jeden Fehler: Man muss die Bilder selbst ansehen. (Nur die Hauskatze mit Leopardenfell, die in einem der "
            "beiden Bilder sitzt, zählt nicht als Fehler.)",
            "The prompt asks for the geometry to be carried over exactly. Even so, the image sometimes deviates: in one interior image the AI added a bed "
            "and a kitchen run where the template only shows space. That is why a language model compares every image object by object with the template. "
            "This check does not find every error: you have to look at the images yourself. (Only the leopard-coated house cat sitting in one of the two "
            "images does not count as an error.)")
    + "</div>"))

# 10 Die Kette (mit Schleusen)
ARCHICAD = [("vorher, im Mittel", "before, on average", 3.6, False), ("seit 19.11.2026", "since 19 Nov 2026", 1.0, True)]
archicad_html = "".join(f'<div class="row{" neu" if neu else ""}"><span class="lab">{L(de, en)}</span><div class="bar"><span style="width:{w / 3.6 * 100:.0f}%"></span></div>'
                        f'<span class="w">{L(zahl_de(w, 1 if w % 1 else 0), f"{w:g}")} ×</span></div>' for de, en, w, neu in ARCHICAD)

INHALT.append(abschnitt("kette", "Die Kette: von der Variante zum Haus mit Plänen", "The chain: from a variant to a house with drawings",
    P("Die Konzeptstudie endet bei Volumen, Grundriss, Fassade, Bauweise und Bildern. Danach übernimmt eine <b>Kette</b> von Skripten, also kleinen "
      "Programmen, die nacheinander laufen. Sie arbeitet ausgewählte Häuser aus: mit Archicad-Modell, <b>Eingabeplan</b> (der Zeichnung für den "
      "Bauantrag), Präsentationsplan, Fassadendetail, Konstruktion, Kosten und Treibhauspotenzial, also dem CO₂, das Herstellung, Austausch und "
      "Entsorgung der Baustoffe in 50 Jahren verursachen. Ein einziger Befehl erledigt alle Schritte und überspringt, was schon aktuell ist.",
      "The Concept Study ends with volume, floor plan, facade, construction system and images. After that a <b>chain</b> of scripts takes over: small "
      "programs that run one after another. It develops selected houses: with an Archicad model, a <b>planning application drawing</b>, a presentation "
      "board, a facade detail, structure, costs and global warming potential, that is the CO₂ caused by producing, replacing and disposing of the "
      "building materials over 50 years. A single command does all the steps and skips whatever is already up to date.")
    + f'<figure class="tafel diag" style="margin-top:14px">{svg(bild_kette(), "0 0 860 222", "Kette", 860)}'
    + f'<figcaption>{L("<b>Der Weg eines Hauses durch die Kette</b>Die Möblierung darf noch nachgeräumt werden, die Fassade nicht mehr: kein Fenster weg oder neu, höchstens 5 cm verschoben. Neue Häuser bekommen ihre KI-Bilder erst nach Schleuse 2, aus der eingefrorenen Geometrie.", "<b>A house’s path through the chain</b>The furniture may still be tidied up, the facade no longer: no window removed or added, none moved by more than 5 cm. New houses get their AI images only after gate 2, from the frozen geometry.")}</figcaption></figure>'
    + '<div class="paar3">'
    + bild(IMG + "ks_kette_praesentation.webp", "Präsentationsplan einer Variante", "Presentation board of a variant",
           "Präsentationsplan", "Presentation board",
           "KI-Bilder, Explosionszeichnung, Grundriss, Schnitte, Ansichten und Lageplan auf einem Blatt (Ausschnitt).",
           "AI images, exploded drawing, floor plan, sections, elevations and site plan on one sheet (detail).")
    + bild(IMG + "ks_kette_explosion.webp", "Explosionszeichnung einer Variante", "Exploded drawing of a variant",
           "Explosionszeichnung", "Exploded drawing",
           "Dach, Wände mit Öffnungen, Möbel, Boden und Stützen auseinandergezogen (Ausschnitt).",
           "Roof, walls with openings, furniture, floor and columns pulled apart (detail).")
    + bild(IMG + "ks_kette_eingabeplan.webp", "Eingabeplan einer Variante aus dem Archicad-Modell", "Planning application drawing of a variant from the Archicad model",
           "Eingabeplan aus Archicad", "Planning drawing from Archicad",
           "Lageplan, Grundriss, Perspektive, Ansichten und Schnitte mit Maßketten und Höhenangaben (Ausschnitt).",
           "Site plan, floor plan, perspective, elevations and sections with dimension chains and levels (detail).")
    + "</div>"
    + '<div class="zwei" style="margin-top:24px;align-items:start"><div>'
    + f'<h3>{L("Archicad ohne Maus", "Archicad without a mouse")}</h3>'
    + P("Die Kette klickt nicht in Archicad. Sie schickt Befehle an das Zusatzprogramm Tapir und liest das Ergebnis zurück. So entstehen Modell und "
        "Eingabeplan im Hintergrund; mehrere Archicad-Instanzen zeichnen parallel. Früher wurde jedes Haus im Mittel 3,6-mal in Archicad gebaut, "
        "das kostete 39 % der Rechenzeit. Heute kommen die schnellen Schritte zuerst, und Archicad läuft nur einmal je Haus, am Ende.",
        "The chain does not click in Archicad. It sends commands to the Tapir add-on and reads the result back. Model and planning drawing are thus "
        "created in the background; several Archicad instances draw in parallel. Previously each house was built in Archicad 3.6 times on average, "
        "which took 39% of the computing time. Now the fast steps come first, and Archicad runs only once per house, at the end.")
    + f'<div class="rows heur">{archicad_html}</div>'
    + "</div>"
    + '<div><div class="zahlen" style="grid-template-columns:repeat(2,minmax(0,1fr));margin-top:0">'
    + L('<div class="zahl"><span class="zw">219 von 222</span><span class="zl">Häusern im Archiv ausgearbeitet (Stand 8.12.2026)</span></div>',
        '<div class="zahl"><span class="zw">219 of 222</span><span class="zl">houses in the archive developed (as of 8 Dec 2026)</span></div>', "div")
    + zahl("≈ 10 min", "Rechenzeit je neues Haus als Median: Die Hälfte der Häuser brauchte weniger (Läufe vom 24./25.11.2026)", "computing time per new house as a median: half of the houses needed less (runs on 24/25 Nov 2026)")
    + zahl("&lt; 1 min", "für Konstruktion, Detail, Kosten und Blätter", "for structure, detail, costs and sheets")
    + zahl("18", "Begleittexte je Haus, sechs Stile in drei Längen", "accompanying texts per house, six styles in three lengths")
    + "</div>"
    + P("Die Begleittexte schreibt Claude, nach dem Vorbild von Raymond Queneaus „Stilübungen“: dieselbe Variante in vielen Stilen. Kosten und "
        "Treibhauspotenzial sind Schätzungen mit einer Unsicherheit von etwa ± 20 %. Sie ersetzen weder eine Kostenberechnung noch eine Ökobilanz nach Norm. Die Vorbemessung der Konstruktion "
        "ersetzt keine prüffähige Statik.",
        "The accompanying texts are written by Claude, after Raymond Queneau’s “Exercises in Style”: the same variant in many styles. Costs and "
        "global warming potential are estimates with an uncertainty of about ± 20%. They do not replace a formal cost calculation or a life cycle assessment to a recognised standard. The preliminary "
        "structural sizing does not replace a verifiable structural analysis.", "klein")
    + "</div></div>"
    + '<div class="zwei" style="margin-top:28px"><div>'
    + f'<h3>{L("Schleusen fangen sichtbare Widersprüche ab", "Gates catch visible contradictions")}</h3>'
    + P("Die fertigen Häuser erscheinen ohne weitere Freigabe im Design Explorer, und täglich wird eine Variante gepostet. Eine erste Schleuse steht "
        "schon in der Konzeptstudie: Ins Archiv kommt nur ein Haus ohne Fehler an Fassade, Öffnungen, Programm, Türen und Wegen, mit höchstens drei "
        "kleinen Resten in der Möblierung, etwa einer zu knappen Bewegungsfläche vor einem Möbel. Danach prüft die Kette "
        "jedes Haus noch zweimal, wie eine <b>Schleuse</b> am Kanal: Weiter geht es erst, wenn kein sichtbarer Widerspruch mehr gemeldet wird; andere gemeldete Widersprüche dürfen bleiben. Ein <b>sichtbarer</b> Widerspruch hält das "
        "Haus zurück, etwa wenn das KI-Bild eine andere Fassade zeigt als der Plan, eine Ansicht die falsche Himmelsrichtung trägt oder "
        "Beschriftungen überlappen. Widersprüche, die man nicht sieht, etwa verschiedene Querschnitte in Detail und Bemessung, werden nur gemeldet.",
        "The finished houses appear in the Design Explorer without further approval, and one variant is posted every day. A first gate already sits "
        "in the Concept Study: a house only goes into the archive with no errors in facade, openings, programme (the required rooms), doors and routes, and at most three "
        "small leftovers in the furniture, such as too little clear space in front of a piece of furniture. After that the chain checks "
        "every house twice more, like a <b>lock</b> on a canal – we call it a gate: the house moves on only when no visible contradiction is reported any more; other reported contradictions may remain. A <b>visible</b> "
        "contradiction holds the house back, for example when the AI image shows a different facade from the drawing, an elevation has the wrong "
        "compass direction or labels overlap. Contradictions you cannot see, such as different cross-sections in detail and sizing, are only reported.")
    + "</div>"
    + figur(svg(bild_widerspruch(), "0 0 420 178", "Widerspruch"), "Ein sichtbarer Widerspruch", "A visible contradiction",
            "Das KI-Bild zeigt ein Fenster, das im Plan fehlt. Die nächste Schleuse hält das Haus deshalb zurück: Es geht nicht weiter und kommt nicht ins Archiv.",
            "The AI image shows a window that is missing from the drawing. The next gate therefore holds the house back: it goes no further and does not enter the archive.")
    + "</div>"))

# 11 Grenzen
INHALT.append(abschnitt("grenzen", "Was schiefging, und was offen ist", "What went wrong, and what is still open",
    P("Zwei Fehler haben uns viel gelehrt. Beide zeigten sich erst, als eine zweite, unabhängige Prüfung die Häuser nachrechnete (Stand 19.11.2026).",
      "Two mistakes taught us a lot. Both only showed up when a second, independent check recalculated the houses (as of 19 Nov 2026).")
    + '<div class="paar2">'
    + figur(svg(waffel(132, titel=("0 von 132", "0 of 132"), zeile=("Häusern bestanden die zweite Prüfung", "houses passed the second check")), "0 0 500 122", "Zwei Regelwerke"),
            "Zwei Regelwerke", "Two rulebooks",
            "Die Konzeptstudie rechnete Wände als Linien, die Ausarbeitung mit echten Wanddicken: im Mittel 13,6 Fehler je Haus. "
            "Heute gilt: Der Umriss ist die Innenkante, jede Außenwand wächst nach außen.",
            "The Concept Study treated walls as lines, the design development used real wall thicknesses: 13.6 errors per house on average. "
            "Now the rule is: the outline is the inner edge, every outer wall grows outwards.")
    + figur(svg(waffel(124, titel=("124 von 132", "124 of 132"), zeile=("Häusern: KI-Bild und Plan wichen ab", "houses: AI image and drawing differed")), "0 0 500 122", "Bild und Plan"),
            "Bild und Plan", "Image and drawing",
            "Ein Optimierer verbesserte nach den KI-Bildern noch die Fassade. Heute ist sie gesperrt: kein Fenster mehr oder weniger, jede Öffnung "
            "höchstens 5 cm verschoben, die Eingangstür bleibt.",
            "An optimiser was still improving the facade after the AI images were made. Now the facade is locked: no window more or less, every opening "
            "moved by at most 5 cm, the entrance door stays.")
    + "</div>"
    + f'<h3 style="margin-top:24px">{L("Was noch offen ist", "What is still open")}</h3>'
    + L('<ul class="plain">'
        '<li><b>Gemeldete Widersprüche:</b> Im Lauf vom 20.11.2026 über 141 Häuser hielt keine Schleuse ein Haus zurück. Bei 111 meldete die Prüfung '
        'aber Widersprüche zwischen zwei Schritten, bei 124 Restfehler. Bei den neuen Häusern vom 24. und 25.11.2026 hielten die Schleusen dagegen viele '
        'zurück, meist weil KI-Bilder fehlten: Bildprüfung nicht bestanden, Fehler beim Bilddienst oder die Obergrenze bezahlter Bilder erreicht.</li>'
        '<li><b>Strenge KI-Prüfer:</b> Im Vergleich vom 10.11.2026 lehnten beide Bildprüfer etwa jedes dritte brauchbare Bild ab.</li>'
        '<li><b>Geometrie in drei Programmen:</b> App, Blätter und Archicad rechnen die Form noch je für sich; ein gemeinsames Geometriemodul fehlt. '
        'Rundfenster waren deshalb in Archicad zuerst Rechtecke. Seit dem 16.11.2026 zeichnet ein eigenes Fensterobjekt Kreis, Raute, Achteck, Dreieck '
        'und Rundbogen, und die Schleuse prüft die Fensterform. Jede neue Form muss aber in allen drei Programmen nachgezogen werden.</li>'
        '<li><b>Handschrift:</b> Die Haltung des Entwerfers steckt in Katalogen, Bedingungen und Gewichten. Messen lässt sie sich noch nicht: Es fehlen ein '
        'Vergleichskorpus und ein Blindurteil durch Fachleute.</li></ul>',
        '<ul class="plain">'
        '<li><b>Reported contradictions:</b> in the run of 20 Nov 2026 over 141 houses no gate held a house back. But for 111 the check reported '
        'contradictions between two steps, and for 124 residual errors. With the new houses of 24 and 25 Nov 2026, by contrast, the gates held many '
        'back, mostly because AI images were missing: image check failed, an error at the image service, or the limit of paid images reached.</li>'
        '<li><b>Strict AI checkers:</b> in the comparison of 10 Nov 2026 both image checkers rejected about one usable image in three.</li>'
        '<li><b>Geometry in three programs:</b> app, sheets and Archicad still each compute the form on their own; a shared geometry module is missing. '
        'That is why round windows first came out as rectangles in Archicad. Since 16 Nov 2026 a dedicated window object draws circle, rhombus, octagon, '
        'triangle and round arch, and the gate checks the window shape. But every new shape has to be added in all three programs.</li>'
        '<li><b>Distinctive style:</b> the designer’s attitude lies in catalogues, constraints and weights. It cannot yet be measured: a reference corpus and a '
        'blind judgement by experts are missing.</li></ul>', "div")
    + lehre("Was wir daraus lernen", "What we learn from this",
            "Eine zweite, unabhängige Prüfung findet Fehler der ersten. Und ein Widerspruch zeigt meist eine Regel, die zwei Schritte verschieden rechnen: "
            "Wir beheben ihn im Programm, nicht im einzelnen Plan.",
            "A second, independent check finds the errors of the first. And a contradiction usually points to a rule that two steps calculate differently: "
            "we fix it in the program, not in the individual drawing.")))

# 12 Planung
KARTEN_PLANUNG = "".join([
    karte("Erst den Möglichkeitsraum zeigen", "Show the space of possibilities first",
          "Statt weniger Skizzen liegen früh Tausende geprüfte Varianten auf dem Tisch. Entscheidungen fallen vor einem breiten Feld.",
          "Instead of a few sketches, thousands of checked variants are on the table early on. Decisions are made in front of a wide field."),
    karte("Regeln offenlegen", "Make rules explicit",
          "Bedingungen und Rezept sind sichtbar und änderbar. Man spricht über Regeln statt über einzelne Bilder: Ändere eine Annahme und sieh, was sie bewirkt.",
          "Constraints and recipe are visible and can be changed. People discuss rules instead of single images: change one assumption and see what it does."),
    karte("Gemeinsam auswählen", "Choose together",
          "Kurze Codes machen aus den Favoriten mehrerer Personen eine gemeinsame Galerie, etwa auf einem Miro-Board in einem Workshop.",
          "Short codes turn the favourites of several people into one shared gallery, for example on a Miro board in a workshop."),
    karte("Bilder gegen Pläne prüfen", "Check images against drawings",
          "KI-Bilder überzeugen schnell, auch wenn sie vom Plan abweichen. Wer sie zeigt, braucht einen Abgleich mit der Geometrie.",
          "AI images convince quickly, even when they deviate from the drawing. Anyone who shows them needs a comparison with the geometry."),
    karte("Früh Zahlen, aber als Schätzung", "Early figures, but as estimates",
          "Pläne, Detail, Konstruktion, Kosten und CO₂ entstehen in Minuten. Sie helfen beim Vergleichen, ersetzen aber keine Planung und keine Statik.",
          "Drawings, detail, structure, costs and CO₂ appear in minutes. They help with comparing, but replace neither planning nor structural analysis."),
    karte("Übertragbar", "Transferable",
          "Das Muster passt überall, wo es viele mögliche Lösungen, klare Bedingungen und vergleichbare Kennzahlen gibt.",
          "The pattern fits wherever there are many possible solutions, clear constraints and comparable metrics."),
])

INHALT.append(abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?",
    P("Die Konzeptstudie ist kein fertiges Programm für Gartenateliers, sondern ein Muster: ein Katalog von Möglichkeiten, Bedingungen für jede Variante, "
      "Regeln, nach denen Varianten entstehen, und Kennzahlen, mit denen man sie vergleicht.",
      "The Concept Study is not a finished program for garden studios but a pattern: a catalogue of possibilities, constraints for every variant, "
      "rules by which variants arise, and metrics by which they are compared.")
    + f'<div class="grid drei">{KARTEN_PLANUNG}</div>'
    + lehre("Was beim Menschen bleibt", "What stays with people",
            "Jede Regel formulieren, Gewichte setzen, Varianten auswählen, eine Darstellung wählen und Fehler erkennen. Wenn Varianten, Pläne und Bilder "
            "schneller entstehen, wird umso wichtiger, wer die Fragen stellt, die Kriterien festlegt und die Verantwortung trägt.",
            "Formulating every rule, setting weights, choosing variants, choosing a style of presentation and recognising errors. When variants, drawings "
            "and images can be produced faster, it matters all the more who asks the questions, sets the criteria and takes responsibility.")))

QUELLEN = [
    ("Frazer, J. (1995): <i>An Evolutionary Architecture.</i>", None),
    ("Lehman, J. &amp; Stanley, K. O. (2011): Suche nach Neuem / novelty search.", None),
    ("Inselberg, A.: parallele Koordinaten / parallel coordinates.", None),
    ("Kohonen, T.: selbstorganisierende Karte (SOM) / self-organising map (SOM).", None),
    ("Rittel, H. &amp; Webber, M. (1973): Dilemmas in a General Theory of Planning. <i>Policy Sciences</i>.", None),
    ("Queneau, R.: <i>Exercices de style</i>.", None),
    ("Thüringer Bauordnung § 50 (Belichtung) · VDI 6000 (Bewegungsflächen im Bad) · DIN 276 (Kosten) · DIN EN 1995-1-1 (Holzbau) · DIN EN 15804+A2 (Treibhauspotenzial).", None),
    ("ÖKOBAUDAT, Datenbestand OBD_2024_II.", "https://www.oekobaudat.de/"),
    ("Tapir – Archicad-Automatisierung / Archicad automation (ENZYME-APD).", "https://github.com/ENZYME-APD/tapir-archicad-automation"),
    ("Methode Gartenatelier – Konzeptstudie und Ausarbeitung / method page.", "https://entwurfsforschung.de/lab/methode/gartenatelier/"),
]

NAV = [("aufgabe", "Worum es geht", "What it is about"), ("rezept", "Rezept", "Recipe"), ("regeln", "Regeln", "Rules"),
       ("ebenen", "Drei Ebenen", "Three levels"), ("vielfalt", "Vielfalt", "Diversity"), ("auswahl", "Auswahl", "Selection"),
       ("zuechten", "Weiterzüchten", "Breeding"), ("grundriss", "Grundrisse", "Floor plans"), ("bilder", "KI-Bilder", "AI images"),
       ("kette", "Kette", "Chain"), ("grenzen", "Grenzen", "Limits"), ("planung", "Planung", "Planning")]

CSS_EXTRA = r"""
.sieb{stroke:var(--ink2);stroke-width:2.4;stroke-dasharray:7 4}
.wl{font-size:14px;fill:var(--ink2)}
.gz{font-size:26px;font-weight:300;fill:var(--ink);font-variant-numeric:tabular-nums}
.film4 .tafel svg{max-height:none}
.heur .row{grid-template-columns:minmax(0,13em) minmax(0,1fr) 3.5em}
.grid.drei{grid-template-columns:repeat(3,minmax(0,1fr))}
@media(max-width:900px){.grid.drei{grid-template-columns:minmax(0,1fr)}}
.paar3 .tafel.foto img{aspect-ratio:4/3;object-fit:cover;object-position:top}
"""

html = seite(
    doku_id="konzeptstudie",
    titel=("So funktioniert die Konzeptstudie", "How the Concept Study works"),
    kicker=("Gartenatelier · Konzeptstudie · einfach erklärt", "Garden Studio · Concept Study · explained simply"),
    lead=("Die Konzeptstudie erzeugt Tausende Varianten für ein kleines Gartenatelier, prüft jede gegen feste Bedingungen und zeigt dir die "
          "verschiedensten. Du wählst aus, sie züchtet weiter, und eine Kette von Skripten arbeitet ausgewählte Häuser bis zum Plan in Archicad aus.",
          "The Concept Study generates thousands of variants for a small garden studio, checks each one against fixed constraints and shows you the "
          "most different. You choose, it keeps breeding, and a chain of scripts develops selected houses as far as drawings in Archicad."),
    beschreibung=("Einfach erklärt: wie die Konzeptstudie Gartenatelier Varianten aus einem Rezept erzeugt, prüft, auswählt und bis Archicad ausarbeitet.",
                  "Explained simply: how the Garden Studio Concept Study generates, checks, selects and develops variants as far as Archicad."),
    knoepfe=[("/lab/gartenatelier/konzeptstudie.html", "Konzeptstudie ausprobieren", "Try the Concept Study"),
             ("/lab/design-explorer/", "Ausgearbeitete Häuser", "Developed houses")],
    nav=NAV,
    inhalt="".join(INHALT),
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

META = {
    "titel": {"de": "So funktioniert die Konzeptstudie", "en": "How the Concept Study works"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: Rezept und Bedingungen, drei Ebenen, die verschiedensten Varianten zuerst, Weiterzüchten, KI-Bilder und die Kette bis Archicad.",
             "en": "Explained simply, with diagrams: recipe and constraints, three levels, the most different variants first, breeding, AI images and the chain to Archicad."},
    "cover": "img/konzeptstudie/konzeptstudie_ks_cover_ki.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, META)
