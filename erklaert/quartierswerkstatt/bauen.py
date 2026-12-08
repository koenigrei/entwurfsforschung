"""Erklärseite „So funktioniert die Quartierswerkstatt“ (DE/EN) für lab/doku/#quartierswerkstatt.

Einfache Sprache, viele Schaubilder (SVG im Code), dazu Bildschirmfotos aus der Dokumentation. Inhalt nach der
Dokumentation (Stand 1.12.2026) und Apps/quartierswerkstatt/METHODE.md im Repository Planungsgrundlagen.
Aufruf: py -3 erklaert/quartierswerkstatt/bauen.py  →  erklaert/quartierswerkstatt/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F401,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/quartierswerkstatt/"


def pfeil(x1, y1, x2, y2, cls="ar", spitze="spitze"):
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#{spitze})"/>'


def rect(x, y, w, h, cls, extra=""):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'


def linie(x1, y1, x2, y2, cls):
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'


def poly(pts, cls):
    return f'<polygon class="{cls}" points="{" ".join(f"{x},{y}" for x, y in pts)}"/>'


def pline(pts, cls):
    return f'<polyline class="{cls}" points="{" ".join(f"{x},{y}" for x, y in pts)}"/>'


# ================================================================== 1 Aufgabe
def bild_ablauf():
    """Vier Aufgaben einer Machbarkeitsstudie im Bestand."""
    s = ""
    kaesten = [
        ("Bestand laden", "Load what exists", "Häuser, Flurstücke,", "buildings, plots,", "Gelände, Luftbild", "terrain, aerial image"),
        ("Planen", "Plan", "bauen, abreißen,", "build, demolish,", "aufstocken", "add storeys"),
        ("Prüfen", "Check", "Dichte und Abstände", "density and setbacks", "nach jeder Änderung", "after every change"),
        ("Vergleichen", "Compare", "Varianten neben-", "variants side", "einander", "by side"),
    ]
    for i, (a, b, c, d, e, f) in enumerate(kaesten):
        x = 10 + i * 215
        s += f'<rect class="kast" x="{x}" y="10" width="170" height="150" rx="10"/>'
        cx = x + 85
        if i == 0:   # drei Häuser mit Dach
            for k, (dx, h) in enumerate([(-42, 26), (-12, 34), (18, 22)]):
                hx = cx + dx
                s += rect(hx, 70 - h, 26, h, "pr") + rect(hx, 70 - h, 26, h, "wi")
                s += poly([(hx - 2, 70 - h), (hx + 13, 58 - h), (hx + 28, 70 - h)], "ln")
            s += linie(cx - 52, 70, cx + 52, 70, "ln")
        elif i == 1:  # neuer Baukörper
            s += rect(cx - 36, 34, 34, 36, "pr") + rect(cx - 36, 34, 34, 36, "wi")
            s += rect(cx + 2, 26, 36, 44, "r")
            s += linie(cx - 46, 70, cx + 48, 70, "ln")
        elif i == 2:  # Wand mit freiem Streifen und Haken
            s += rect(cx - 40, 30, 30, 40, "pr") + rect(cx - 40, 30, 30, 40, "wi")
            s += rect(cx - 10, 64, 24, 6, "r")
            s += linie(cx - 50, 70, cx + 26, 70, "ln")
            s += pline([(cx + 24, 46), (cx + 32, 55), (cx + 48, 34)], "ok")
        else:         # Balken
            for k, (h, cls) in enumerate([(30, "kng"), (40, "knf"), (34, "knf")]):
                s += rect(cx - 36 + k * 26, 70 - h, 18, h, cls, 'rx="2"')
            s += linie(cx - 46, 70, cx + 46, 70, "ln")
        s += T(a, b, cx, 100, "kt") + T(c, d, cx, 122, "kl") + T(e, f, cx, 139, "kl")
        if i < 3:
            s += pfeil(x + 176, 85, x + 209, 85)
    return s


def haus(x, y, w, h, first="h", cls="pr", rand="wi", fcls="ln"):
    """Haus im Plan mit Firstlinie (h = parallel zur langen Seite x, v = senkrecht)."""
    s = rect(x, y, w, h, cls) + rect(x, y, w, h, rand)
    if first == "h":
        s += linie(x + 3, y + h / 2, x + w - 3, y + h / 2, fcls)
    elif first == "v":
        s += linie(x + w / 2, y + 3, x + w / 2, y + h - 3, fcls)
    return s


def bild_vergleich():
    """Links leeres Baufeld mit Zeilen (DigiWo), rechts Block im Bestand mit Brandwänden; Geometrie halb so groß."""
    li = poly([(40, 30), (330, 22), (360, 190), (30, 200)], "feld")
    for x, y, w, h in [(60, 45, 250, 34), (60, 110, 250, 34), (60, 160, 120, 26), (200, 160, 110, 26)]:
        li += rect(x, y, w, h, "r")
    re = poly([(30, 22), (370, 22), (370, 200), (30, 200)], "feld")
    oben = [(30, 92), (92, 140), (140, 205), (205, 250), (250, 315), (315, 370)]
    unten = [(30, 85), (85, 150), (150, 192), (192, 262), (262, 320), (320, 370)]
    for x1, x2 in oben:
        re += haus(x1, 22, x2 - x1, 40, "h")
    for x1, x2 in unten:
        re += haus(x1, 160, x2 - x1, 40, "h")
    for y1, y2 in [(62, 110), (110, 160)]:
        re += haus(30, y1, 40, y2 - y1, "v") + haus(330, y1, 40, y2 - y1, "v")
    re += haus(160, 90, 60, 30, "")
    for x1, _ in oben[1:]:
        re += linie(x1, 22, x1, 62, "bw")
    for x1, _ in unten[1:]:
        re += linie(x1, 160, x1, 200, "bw")
    s = f'<g transform="translate(0 0) scale(0.5)">{li}</g><g transform="translate(200 0) scale(0.5)">{re}</g>'
    s += T("Bisher: leeres Baufeld,", "Before: empty site,", 100, 128, "kl") + T("Flachdächer", "flat roofs", 100, 144, "kl")
    s += T("Jetzt: Bestand,", "Now: existing block,", 300, 128, "kl") + T("Brandwände (blau)", "party walls (blue)", 300, 144, "kl")
    return s


# ================================================================== 2 Block
DACHFORMEN = [("Satteldach", "gabled", 38, "sattel"), ("Flachdach", "flat", 34, "flach"), ("Pultdach", "mono-pitch", 8, "pult"),
              ("Walmdach", "hipped", 3, "walm"), ("Mansarddach", "mansard", 1, "mansard")]


def glyph(art, x, y):
    """Kleine Dachansicht von vorn, 30 breit, unten bei y."""
    w = rect(x, y - 12, 30, 12, "wi")
    if art == "sattel":
        return w + pline([(x, y - 12), (x + 15, y - 26), (x + 30, y - 12)], "wi")
    if art == "flach":
        return w + linie(x, y - 14, x + 30, y - 14, "wi")
    if art == "pult":
        return w + pline([(x, y - 12), (x, y - 24), (x + 30, y - 12)], "wi")
    if art == "walm":
        return w + pline([(x, y - 12), (x + 9, y - 24), (x + 21, y - 24), (x + 30, y - 12)], "wi")
    return w + pline([(x, y - 12), (x + 4, y - 22), (x + 15, y - 27), (x + 26, y - 22), (x + 30, y - 12)], "wi")


def bild_dachformen():
    s = ""
    for i, (de, en, n, art) in enumerate(DACHFORMEN):
        y = 6 + i * 31
        s += glyph(art, 10, y + 22)
        s += T(de, en, 150, y + 18, "tx", "end")
        s += rect(160, y + 6, n * 5.6, 16, "knf" if i == 0 else "b2", 'rx="3"')
        s += f'<text class="wz" x="{166 + n * 5.6}" y="{y + 19}">{n}</text>'
    return s


# ================================================================== 3 Daten
def bild_schichten():
    s = ""
    lagen = [("Gebäude", "Buildings", "3D-Modell LoD2, 448 Häuser", "3D model LoD2, 448 buildings"),
             ("Blockumriss", "Block outline", "aus OpenStreetMap", "from OpenStreetMap"),
             ("Flurstücke", "Plots", "265, aus der Katasterkarte", "265, from the cadastral map"),
             ("Luftbild", "Aerial image", "Orthofoto", "orthophoto"),
             ("Gelände", "Terrain", "Höhen im 2-m-Raster", "heights on a 2 m grid")]
    for i, (a, b, c, d) in enumerate(lagen):
        y = 14 + i * 54
        p = [(30, y), (180, y), (210, y + 34), (60, y + 34)]
        s += poly(p, "bsoft" if i == 0 else "soft") + poly(p, "lb" if i == 0 else "ln")
        if i == 0:      # kleine Häuser
            for dx, dy in [(52, 8), (80, 8), (108, 8), (136, 8), (70, 20), (124, 20)]:
                s += poly([(dx, y + dy), (dx + 18, y + dy), (dx + 21, y + dy + 7), (dx + 3, y + dy + 7)], "r")
        elif i == 1:
            s += poly([(62, y + 6), (164, y + 6), (182, y + 28), (78, y + 28)], "ld")
        elif i == 2:
            for k in range(5):
                s += linie(56 + k * 30, y + 2, 72 + k * 30, y + 32, "lg")
            s += linie(38, y + 17, 196, y + 17, "lg")
        elif i == 3:
            for dx, dy in [(70, 10), (95, 22), (120, 9), (150, 20), (175, 12), (100, 6), (60, 24)]:
                s += f'<circle class="kng" cx="{dx}" cy="{y + dy}" r="3"/>'
        else:
            s += f'<path class="lg" d="M45 {y + 24} Q 110 {y + 6} 196 {y + 22}"/>'
            s += f'<path class="lg" d="M40 {y + 14} Q 110 {y - 2} 186 {y + 10}"/>'
        s += T(a, b, 226, y + 15, "kt", "start") + T(c, d, 226, y + 32, "kl", "start")
    return s


# ================================================================== 4 Kennzahlen
def bild_grz():
    s = rect(30, 20, 220, 170, "feld")
    s += rect(50, 40, 100, 50, "r") + rect(170, 50, 60, 120, "r")
    s += T("Gebiet", "area", 90, 160, "kl")
    s += T("überbaut", "built over", 100, 70, "k9")
    # Anteil als Balken
    s += rect(270, 30, 26, 160, "soft") + rect(270, 30, 26, 160, "kast")
    h = 160 * 12200 / 37400
    s += rect(270, 190 - h, 26, h, "knf")
    s += T("etwa", "about", 340, 130, "kl") + T("ein Drittel", "one third", 340, 146, "kl")
    s += T("überbaut", "built over", 340, 162, "kl")
    return s


def bild_gfz():
    s = ""
    for k in range(4):
        y = 150 - (k + 1) * 26
        s += rect(40, y, 85, 26, "r")
    s += linie(20, 150, 380, 150, "ln")
    s += T("4 Geschosse", "4 storeys", 175, 100, "kl", "start")
    s += pfeil(82, 158, 82, 176)
    for k in range(4):
        s += rect(40 + k * 85, 182, 85, 12, "r")
        s += f'<text class="k9" x="{82.5 + k * 85}" y="{191.5}" text-anchor="middle">{k + 1}</text>'
    s += linie(40, 202, 295, 202, "lb")
    s += linie(40, 197, 40, 207, "lb") + linie(295, 197, 295, 207, "lb")
    s += T("Gebiet", "area", 167, 218, "kl")
    return s


def bild_dachgeschoss():
    m = 26                       # 1 m = 26 Einheiten
    x0, x1, y0 = 70, 330, 190    # 10 m breit, Fußboden bei y0
    ya = y0 - 5 * m              # First bei 5 m (45°)
    s = poly([(x0, y0), ((x0 + x1) / 2, ya), (x1, y0)], "pr") + pline([(x0, y0), ((x0 + x1) / 2, ya), (x1, y0)], "wi")
    s += linie(40, y0, 360, y0, "ln")
    y15, y23 = y0 - 1.5 * m, y0 - 2.3 * m
    s += linie(x0 + 1.5 * m, y15, x1 - 1.5 * m, y15, "bw")
    s += linie(x0 + 2.3 * m, y23, x1 - 2.3 * m, y23, "ld")
    s += linie(52, y0, 52, y15, "lg") + T("1,50 m", "1.50 m", 47, y15 + 22, "k9", "end")
    s += T("Fläche zählt ab 1,50 m Höhe", "area counts from 1.50 m height", 200, y15 + 20, "kl")
    s += T("2,30 m", "2.30 m", (x0 + x1) / 2, y23 - 6, "k9")
    s += T("Vollgeschoss nur, wenn 2,30 m Höhe", "a full storey only if 2.30 m height", 200, 28, "kl")
    s += T("über zwei Drittel der Fläche erreicht sind", "is reached over two thirds of the area", 200, 44, "kl")
    s += T("Schnitt durch ein Dachgeschoss", "section through a roof storey", 200, 214, "k9")
    return s


def bild_nova():
    s = ""
    boxen = [(10, "10.450 m²", "10,450 m²", "Geschossfläche Wohnen", "housing floor area"),
             (290, "6.583,5 m²", "6,583.5 m²", "nutzbare Fläche", "usable area"),
             (570, "132", "132", "Wohnungen", "dwellings")]
    for x, a, b, c, d in boxen:
        s += f'<rect class="kast" x="{x}" y="20" width="180" height="76" rx="10"/>'
        s += T(a, b, x + 90, 52, "kt") + T(c, d, x + 90, 76, "kl")
    s += pfeil(196, 58, 284, 58) + T("davon 63 %", "63 % of it", 240, 46, "kl")
    s += pfeil(476, 58, 564, 58) + T("je 50 m²", "50 m² each", 520, 46, "kl")
    return s


# ================================================================== 5 Dächer
def bild_skelett(schritt):
    x0, y0, x1, y1 = 15, 25, 175, 115
    s = rect(x0, y0, x1 - x0, y1 - y0, "pr")
    if schritt == 1:
        s += rect(x0, y0, x1 - x0, y1 - y0, "wi")
        s += T("Traufe", "eaves", 95, 18, "k9")
    elif schritt == 2:
        s += rect(x0, y0, x1 - x0, y1 - y0, "wi")
        for d in (14, 28, 40):
            s += rect(x0 + d, y0 + d, x1 - x0 - 2 * d, y1 - y0 - 2 * d, "ld")
        for (ax, ay, bx, by) in [(x0, y0, x0 + 14, y0 + 14), (x1, y1, x1 - 14, y1 - 14)]:
            s += pfeil(ax + 2, ay + 2, bx, by, "ar")
    elif schritt == 3:
        s += rect(x0, y0, x1 - x0, y1 - y0, "wi")
        s += linie(60, 70, 130, 70, "lb")
        for cx, cy, ex in [(x0, y0, 60), (x0, y1, 60), (x1, y0, 130), (x1, y1, 130)]:
            s += linie(cx, cy, ex, 70, "lb")
        s += T("First", "ridge", 95, 64, "k9")
    else:
        s += linie(x0, y0, x1, y0, "wi") + linie(x0, y1, x1, y1, "wi")
        s += linie(x0, y0, x0, y1, "bw") + linie(x1, y0, x1, y1, "bw")
        s += linie(x0, 70, x1, 70, "lb")
        s += T("First", "ridge", 95, 64, "k9")
        s += T("Brandwand", "party wall", 24, 132, "k9", "start") + T("Brandwand", "party wall", 166, 132, "k9", "end")
    return s


HAEUSER = [(20, 95, 60), (95, 140, 88), (140, 215, 60), (215, 255, 80), (255, 330, 64), (330, 380, 92)]
VORN = 160


def bild_blockrand(nachher):
    s = rect(10, VORN + 8, 380, 30, "soft") + T("Straße", "street", 200, VORN + 28, "k9")
    for x1, x2, d in HAEUSER:
        w = x2 - x1
        yb = VORN - d
        s += rect(x1, yb, w, d, "pr") + rect(x1, yb, w, d, "wi")
        if not nachher:                        # Skelett allein: First entlang der langen Achse
            if w >= d:
                ym = VORN - d / 2
                a, b = x1 + d / 2, x2 - d / 2
                s += linie(a, ym, b, ym, "lb")
                for cx, cy, ex in [(x1, yb, a), (x1, VORN, a), (x2, yb, b), (x2, VORN, b)]:
                    s += linie(cx, cy, ex, ym, "lg")
            else:
                xm = (x1 + x2) / 2
                a, b = yb + w / 2, VORN - w / 2
                s += linie(xm, a, xm, b, "lr")
                for cx, cy, ey in [(x1, yb, a), (x2, yb, a), (x1, VORN, b), (x2, VORN, b)]:
                    s += linie(cx, cy, xm, ey, "lg")
        else:                                  # Blockrand-Regel: Hauptbaukörper an der Straße
            tief = 60
            ym = VORN - tief / 2
            s += linie(x1, ym, x2, ym, "lb")
            if d > tief:                       # Hinterflügel mit eigenem First
                xm = (x1 + x2) / 2
                s += linie(x1, VORN - tief, x2, VORN - tief, "lg")
                s += linie(xm, yb + 4, xm, VORN - tief, "lg")
    if nachher:
        for x1, _, _ in HAEUSER[1:]:
            s += linie(x1, VORN - 60, x1, VORN, "bw")
    return s


DACH_VERGLEICH = [("Firstrichtung wie amtliches Modell", "Ridge direction as in the official model", 39, 41, 41, 41),
                  ("Firstrichtung wie RoofVIP (von Hand)", "Ridge direction as in RoofVIP (by hand)", 34, 37, 36, 37),
                  ("Giebel, wo das amtliche Modell einen hat", "Gable where the official model has one", 127, 166, 146, 166)]


def bild_dachbalken():
    """Schmal: Beschriftung über den Balken, grau vorher, blau mit Blockrand-Regel."""
    s = ""
    b = 290
    for i, (de, en, v1, n1, v2, n2) in enumerate(DACH_VERGLEICH):
        y = 8 + i * 74
        s += T(de, en, 10, y + 14, "tx", "start")
        for k, (v, n, cls) in enumerate([(v1, n1, "kng"), (v2, n2, "knf")]):
            yy = y + 22 + k * 20
            s += rect(10, yy, b * v / n, 15, cls, 'rx="3"')
            s += f'<text class="wz" x="{16 + b * v / n}" y="{yy + 12}" lang="de">{v} von {n}</text>'
            s += f'<text class="wz" x="{16 + b * v / n}" y="{yy + 12}" lang="en">{v} of {n}</text>'
    y = 8 + 3 * 74
    s += rect(10, y, 14, 12, "kng", 'rx="2"') + T("vorher: First aus dem Skelett", "before: ridge from the skeleton", 30, y + 11, "kl", "start")
    s += rect(10, y + 20, 14, 12, "knf", 'rx="2"') + T("mit Blockrand-Regel", "with the perimeter rule", 30, y + 31, "kl", "start")
    return s


# ================================================================== 6 Abstandsflächen
def bild_abstand():
    """Schnitt: Wandhöhe H und freier Streifen T = 0,4 H."""
    m = 11                                      # 1 m = 11 Einheiten
    yg, xw = 190, 160
    hh = 13 * m
    s = rect(40, yg - hh, xw - 40, hh, "pr") + pline([(40, yg), (40, yg - hh), (xw, yg - hh), (xw, yg)], "wi")
    s += linie(20, yg, 390, yg, "ln")
    t = 5.2 * m
    s += rect(xw, yg - 7, t, 7, "r")
    s += f'<line class="ar" x1="{xw + 14}" y1="{yg - 4}" x2="{xw + 14}" y2="{yg - hh + 2}" marker-start="url(#spitze)" marker-end="url(#spitze)"/>'
    s += T("Wandhöhe H = 13 m", "wall height H = 13 m", xw + 24, yg - hh / 2, "tx", "start")
    s += f'<line class="ar" x1="{xw + 2}" y1="{yg + 14}" x2="{xw + t - 2}" y2="{yg + 14}" marker-start="url(#spitze)" marker-end="url(#spitze)"/>'
    s += T("frei: 40 % von 13 m = 5,2 m", "kept free: 40 % of 13 m = 5.2 m", xw + 2, yg + 34, "tx", "start")
    s += T("Haus", "building", 100, yg - hh / 2, "kl")
    return s


def bild_regime():
    s = T("Freier Streifen bei 13 m Wandhöhe", "Free strip for a 13 m high wall", 10, 20, "kt", "start")
    reihen = [("0,2 H", "0.2 H", 3.0, "3,0 m (Mindestmaß)", "3.0 m (minimum)", False),
              ("0,4 H", "0.4 H", 5.2, "5,2 m (Voreinstellung)", "5.2 m (default)", True),
              ("1 H", "1 H", 13.0, "13 m", "13 m", False)]
    for i, (a, b, t, c, d, aktiv) in enumerate(reihen):
        y = 40 + i * 44
        s += T(a, b, 60, y + 16, "kt", "end")
        s += rect(72, y + 3, t * 16, 18, "knf" if aktiv else "b2", 'rx="3"')
        s += T(c, d, 80 + t * 16, y + 17, "kl", "start")
    s += T("Welches Maß gilt, hängt von der Umgebung ab.", "Which depth applies depends on the surroundings.", 10, 186, "kl", "start")
    return s


def bild_regeln():
    s = rect(10, 196, 380, 52, "soft") + linie(10, 222, 390, 222, "ld")
    s += T("Straßenmitte", "middle of the street", 300, 216, "k9")
    s += rect(30, 30, 175, 166, "ld") + T("eigenes Grundstück", "own plot", 60, 46, "k9", "start")
    # Haus A mit Streifen
    s += rect(70, 120, 120, 76, "pr") + rect(70, 120, 120, 76, "wi")
    s += rect(70, 92, 120, 28, "r") + rect(42, 120, 28, 76, "r") + rect(70, 196, 120, 22, "r")
    s += T("A", "A", 130, 163, "bu")
    # Nachbar B, angebaut
    s += rect(190, 120, 110, 76, "pr") + rect(190, 120, 110, 76, "wi")
    s += linie(190, 120, 190, 196, "bw")
    s += rect(190, 92, 110, 28, "r")
    s += T("B", "B", 262, 184, "bu")
    # Hofgebäude C, dessen Streifen den von B überdeckt
    s += rect(250, 40, 90, 34, "pr") + rect(250, 40, 90, 34, "wi") + rect(250, 74, 90, 26, "r")
    s += rect(250, 92, 50, 8, "ov")
    s += T("C", "C", 295, 62, "bu")
    s += pfeil(352, 100, 304, 97, "arr", "spitzer")
    s += T("Überdeckung:", "overlap:", 360, 120, "k9") + T("nicht erlaubt", "not allowed", 360, 133, "k9")
    s += pfeil(130, 238, 130, 216, "ar")
    s += T("darf bis zur Straßenmitte reichen", "may reach the middle of the street", 140, 242, "k9", "start")
    s += T("Brandwand:", "party wall:", 196, 140, "k9", "start") + T("kein Streifen", "no strip", 196, 153, "k9", "start")
    return s


# ================================================================== 7 Generator
HAUS_E = [(6, 44, 52), (44, 80, 60), (80, 116, 56), (116, 154, 48)]   # x1, x2, Traufe (y)
GRUND = 112


def fassade(x1, x2, tr, cls="pr", rand="wi"):
    s = rect(x1, tr, x2 - x1, GRUND - tr, cls) + rect(x1, tr, x2 - x1, GRUND - tr, rand)
    s += rect(x1, tr - 14, x2 - x1, 14, "dk")
    return s


def bild_gen(schritt):
    s = linie(2, GRUND, 158, GRUND, "ln")
    for i, (x1, x2, tr) in enumerate(HAUS_E):
        if i == 2:
            if schritt == 1:
                s += fassade(x1, x2, tr)
            elif schritt == 2:
                s += rect(x1, tr - 14, x2 - x1, GRUND - tr + 14, "gh")
            elif schritt == 3:
                pass
            else:
                s += rect(x1, tr, x2 - x1, GRUND - tr, "r") + rect(x1, tr - 14, x2 - x1, 14, "r")
        else:
            s += fassade(x1, x2, tr)
    if schritt == 3:
        s += linie(80, GRUND, 80, 46, "bw") + linie(116, GRUND, 116, 34, "bw")
        s += f'<line class="ar" x1="84" y1="86" x2="112" y2="86" marker-start="url(#spitze)" marker-end="url(#spitze)"/>'
    if schritt == 4:
        s += linie(44, 56, 154, 56, "ld")
    return s


def bild_tiefe():
    """Tiefensuche des Lückenschlusses im Grundriss (verdichtung.js tiefeFuer): Regeltiefe, gleich tief, größte Tiefe bis 5 m."""
    s = rect(0, 196, 246, 30, "soft") + T("Straße", "street", 130, 215, "k9")
    s += rect(10, 100, 60, 96, "pr") + rect(10, 100, 60, 96, "wi") + T("Nachbar", "neighbour", 40, 152, "k9")
    s += rect(190, 116, 50, 80, "pr") + rect(190, 116, 50, 80, "wi") + T("Nachbar", "neighbour", 215, 182, "k9")
    s += rect(95, 26, 70, 28, "pr") + rect(95, 26, 70, 28, "wi") + rect(95, 54, 70, 22, "r")
    s += T("Hofgebäude", "courtyard building", 130, 44, "k9")
    s += poly([(70, 196), (70, 100), (190, 116), (190, 196)], "ld")
    s += rect(70, 116, 120, 80, "ld")
    s += rect(70, 144, 120, 52, "r")
    s += '<line class="lr" x1="64" y1="156" x2="196" y2="156" style="stroke-dasharray:4 3"/>'
    s += linie(70, 100, 70, 196, "bw") + linie(190, 116, 190, 196, "bw")
    s += T("1", "1", 82, 114, "kt") + T("2", "2", 82, 134, "kt") + T("3", "3", 82, 182, "kt")
    zeilen = [(96, "1 Regeltiefe:", "1 regular depth:"), (108, "so tief wie die Nachbarn", "as deep as the neighbours"),
              (128, "2 beide Seiten so tief", "2 both sides as deep"), (140, "wie der kürzere Nachbar", "as the shorter neighbour"),
              (160, "3 größte Tiefe, die geht", "3 largest depth that works"), (172, "(4 Halbierungen)", "(4 halvings)")]
    for y, de, en in zeilen:
        s += T(de, en, 252, y, "k9", "start")
    s += '<line class="lr" x1="252" y1="190" x2="270" y2="190" style="stroke-dasharray:4 3"/>'
    s += T("5 m: Untergrenze", "5 m: lower limit", 276, 193, "k9", "start")
    return s


def bild_gen5():
    """Zwölf Varianten, nach Geschossfläche gereiht; eine mit hartem Befund fällt weg."""
    s = ""
    werte = [1.0, .97, .95, .94, .92, .9, .88, .86, .85, .83, .8, .78]
    for k, v in enumerate(werte):
        cx, cy = 8 + (k % 4) * 37, 10 + (k // 4) * 36
        s += rect(cx, cy, 32, 30, "kast", 'rx="3"')
        s += rect(cx + 4, cy + 22 - 16 * v, 8, 16 * v, "pr") + rect(cx + 12, cy + 22 - 18 * v, 8, 18 * v, "r") + rect(cx + 20, cy + 22 - 14 * v, 8, 14 * v, "pr")
        s += linie(cx + 3, cy + 22, cx + 29, cy + 22, "lg")
    s += T("nach Geschossfläche gereiht", "ranked by floor area", 80, 124, "k9")
    return s


# ================================================================== 8 Ergebnisse
ERGEBNIS = [("Geschossfläche des abgerissenen Hauses", "Floor area of the demolished house", 834, "kng", "834"),
            ("bester Lückenschluss ohne Ersatzbau-Regel", "best gap closure without the replacement rule", 768, "kng", "768"),
            ("Lückenschluss als Ersatzbau", "gap closure as a replacement building", 930, "knf", "930"),
            ("mit Aufstockung und Dachausbau, bis", "with added storeys and roof conversion, up to", 983, "knf", "983")]


def bild_ergebnis():
    s = ""
    x0, sk = 350, 0.39
    for i, (de, en, v, cls, txt) in enumerate(ERGEBNIS):
        y = 14 + i * 40
        s += T(de, en, x0 - 12, y + 17, "tx", "end")
        s += rect(x0, y + 4, v * sk, 18, cls, 'rx="3"')
        s += f'<text class="wz" x="{x0 + v * sk + 6}" y="{y + 18}">{txt} m²</text>'
    yt = 14 + 2 * 40 - 8
    s += linie(20, yt, 790, yt, "trenn")
    xl = x0 + 834 * sk                                                         # Bezugslinie 834 m², unterbrochen an der Beschriftung 768 m²
    s += f'<line class="ld" x1="{xl}" y1="8" x2="{xl}" y2="52"/><line class="ld" x1="{xl}" y1="78" x2="{xl}" y2="{14 + 4 * 40}"/>'
    return s


def bild_matrix():
    s = T("Funktion", "Function", 14, 18, "kt", "start") + T("Test", "Test", 230, 18, "kt", "start")
    reihen = [("Abstandsflächen", "Setback areas", "vorhanden", "present", True),
              ("GRZ, GFZ, Baumasse", "GRZ, GFZ, building mass", "vorhanden", "present", True),
              ("Sonnenstand, Schatten", "Sun position, shadows", "vorhanden", "present", True),
              ("Export IFC", "IFC export", "nicht umgesetzt", "not implemented", False)]
    for i, (a, b, c, d, ok) in enumerate(reihen):
        y = 28 + i * 32
        s += rect(8, y, 384, 26, "kast", 'rx="4"') + T(a, b, 16, y + 17, "tx", "start")
        s += pline([(230, y + 13), (236, y + 19), (248, y + 6)], "ok") if ok else linie(230, y + 13, 248, y + 13, "lg")
        s += T(c, d, 256, y + 17, "kl", "start")
    s += pfeil(200, 160, 200, 180)
    s += '<rect class="kastb" x="8" y="186" width="384" height="54" rx="10"/>'
    s += T("Ein Prüfprogramm liest die Tabelle:", "A check program reads the table:", 200, 208, "kl")
    s += T("Fehlt ein genannter Test, schlägt es Alarm.", "If a named test is missing, it raises the alarm.", 200, 226, "kl")
    return s


# ================================================================== Kartensymbole
ICO = {
    "wohnen": '<svg viewBox="0 0 44 44"><rect class="pr" x="8" y="18" width="28" height="20"/><path class="wi" d="M6 20 L22 6 L38 20 M8 18 V38 H36 V18"/><rect class="r" x="18" y="26" width="8" height="12"/></svg>',
    "raster": '<svg viewBox="0 0 44 44"><path class="lg" d="M6 12 H38 M6 22 H38 M6 32 H38 M12 6 V38 M22 6 V38 M32 6 V38"/><path class="lb" d="M7 30 L15 20 L26 25 L37 10"/></svg>',
    "recht": '<svg viewBox="0 0 44 44"><rect class="pr" x="8" y="10" width="16" height="28"/><rect class="wi" x="8" y="10" width="16" height="28"/><rect class="r" x="24" y="32" width="12" height="6"/><text class="bu" x="33" y="22" text-anchor="middle">?</text></svg>',
    "zeit": '<svg viewBox="0 0 44 44"><circle class="kn" cx="22" cy="22" r="15"/><path class="lb" d="M22 13 V22 L29 26"/></svg>',
    "knopf": '<svg viewBox="0 0 44 44"><rect class="kastb" x="6" y="14" width="32" height="16" rx="5" style="stroke-dasharray:3 2"/><path class="lg" d="M14 22 H30"/></svg>',
    "dach": '<svg viewBox="0 0 44 44"><path class="wi" d="M6 34 V22 L22 10 L38 22 V34 Z"/><path class="lr" d="M22 10 V34"/></svg>',
    "abriss": '<svg viewBox="0 0 44 44"><rect class="gh" x="10" y="12" width="24" height="26"/><path class="lr" d="M12 14 L32 36 M32 14 L12 36"/></svg>',
    "ort": '<svg viewBox="0 0 44 44"><path class="kn" d="M22 40 C 22 40 10 26 10 18 A 12 12 0 0 1 34 18 C 34 26 22 40 22 40 Z"/><circle class="knf" cx="22" cy="18" r="4"/></svg>',
}

# ================================================================== Seite
CSS_EXTRA = """
.bw{stroke:var(--blue);stroke-width:3;stroke-linecap:round}
.dk{fill:var(--soft);stroke:var(--ink2);stroke-width:1}
.ok{fill:none;stroke:var(--green);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.paar2+p,.paar2+p+p,.film+p,.film+p+p,.film4+p,.film4+p+p,.zahlen+p,.zahlen+p+p,.tafel+p,.tafel+p+p{margin-top:18px}
.grid.drei{grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.quellen li{overflow-wrap:anywhere}
"""

sec = []

# ---------------------------------------------------------------- 1 Aufgabe
sec.append(abschnitt("aufgabe", "Die Aufgabe: Wie viel passt noch in einen Block?", "The task: how much more fits into a block?",
    P("Viele Städte wollen mehr Wohnungen, ohne neue Flächen zu bebauen. Dann geht es um die Frage: <b>Wie viel lässt sich in einem "
      "bestehenden Stadtblock noch bauen?</b> Eine Lücke schließen, ein Haus aufstocken, im Hof ein Rückgebäude setzen. Eine solche "
      "erste Abschätzung heißt <b>Machbarkeitsstudie</b>. Die Quartierswerkstatt macht sie im Browser, in vier Aufgaben:",
      "Many cities want more housing without building on new land. That raises the question: <b>how much more can be built in an "
      "existing city block?</b> Closing a gap, adding storeys to a house, placing a rear building in the courtyard. Such a first "
      "estimate is called a <b>feasibility study</b>. The Urban Quarter Workshop does it in the browser, in four tasks:")
    + f'<figure class="tafel diag" style="margin-top:14px">{svg(bild_ablauf(), "0 0 830 170", "Ablauf", 830)}'
      f'<figcaption>{L("<b>Vier Aufgaben</b>Nach jeder Änderung rechnet die App Kennzahlen und Abstände sofort neu.", "<b>Four tasks</b>After every change the app recomputes key figures and setbacks at once.")}</figcaption></figure>'
    + '<div class="zwei" style="margin-top:22px"><div>'
    + P("Unser eigener Ansatz <b>DigiWo</b> erzeugt schon Blockrand- und Zeilenbebauungen, aber nur auf einem leeren, konvexen Baufeld "
        "(ohne Einbuchtungen) und nur mit Flachdächern. Mitten im Bestand reicht das nicht. Darum haben wir eine neue App gebaut.",
        "Our own approach <b>DigiWo</b> already generates perimeter blocks and rows, but only on an empty, convex site (without "
        "indentations) and only with flat roofs. In the middle of an existing block that is not enough. So we built a new app.")
    + P("Als Maßstab für den Umfang haben wir eine vergleichbare bestehende Software gesichtet (Urbanistic). Übernommen haben wir nur "
        "die Liste der Funktionen, nicht Name, Logo oder Oberfläche.",
        "As a yardstick for the scope we reviewed comparable existing software (Urbanistic). We took over only the list of functions, "
        "not the name, logo or interface.")
    + "</div>"
    + tafel(svg(bild_vergleich(), "0 0 400 156", "Vergleich"), "Bisher und jetzt", "Before and now",
            "Links ein leeres Baufeld mit Zeilen. Rechts ein Block im Bestand: Häuser stehen Wand an Wand. Die gemeinsamen Wände sind Brandwände: Sie sollen verhindern, dass ein Feuer auf das Nachbarhaus übergreift.",
            "Left: an empty site with rows. Right: an existing block where houses stand wall to wall. The shared walls are fire walls (German: Brandwände), meant to stop a fire spreading to the next house; this page calls them party walls.")
    + "</div>"))

# ---------------------------------------------------------------- 2 Block und Daten
sec.append(abschnitt("block", "Der Block und seine Daten", "The block and its data",
    '<div class="zwei"><div>'
    + P("Unser Beispiel ist ein Block in der Münchner Maxvorstadt, zwischen Dachauer Straße, Sandstraße, Kreittmayrstraße und "
        "Erzgießereistraße. Wir haben ihn unter acht Kandidaten ausgewählt, weil er schwierig ist: ein Trapez mit einer spitzen Ecke, "
        "Häuser verschieden hoch, niedrige Hofgebäude und viele Dachformen.",
        "Our example is a block in Munich's Maxvorstadt, between Dachauer Straße, Sandstraße, Kreittmayrstraße and Erzgießereistraße. "
        "We chose it from eight candidates because it is difficult: a trapezoid with one acute corner, houses of different heights, low "
        "courtyard buildings and many roof shapes.")
    + P("Der Block liegt im Gebiet einer <b>Erhaltungssatzung</b> (St.-Benno-Viertel) und hat zwei Denkmäler. Abreißen ist in der App "
        "deshalb nur ein <b>Planspiel</b>: Im echten Verfahren braucht ein Abriss dort eine Genehmigung. Für Wohnraum ist sie nach dem "
        "Hinweis der App in der Regel nicht zu bekommen. Denkmäler lassen sich in der App gar nicht abreißen.",
        "The block lies within the area of a <b>conservation bylaw</b> (Erhaltungssatzung St.-Benno-Viertel) and has two listed buildings. "
        "Demolition in the app is therefore only a <b>planning game</b>: in a real procedure, demolition there needs a permit. According to "
        "the app's note, such a permit is as a rule not obtainable where housing is concerned. Listed buildings cannot be demolished in the app at all.")
    + tafel(svg(bild_dachformen(), "0 0 400 166", "Dachformen"), "Dachformen im Block", "Roof shapes in the block",
            "So viele der 85 Gebäudeteile haben laut amtlichem 3D-Modell welches Dach. Ein weiterer Gebäudeteil ist dort als „Sonstiges“ eingetragen.",
            "How many of the 85 building parts have which roof, according to the official 3D model. One more building part is listed there as “other”.")
    + "</div>"
    + bild(IMG + "qw_3d.webp", "3D-Ansicht des Münchner Blocks", "3D view of the Munich block",
           "Der Block in 3D", "The block in 3D",
           "21. Juni, 15 Uhr: Bestand aus dem amtlichen 3D-Modell auf Gelände und Luftbild, Gebäude im Block blau, die beiden Denkmäler orange. Sonnenstand und Schatten stellt man nach Datum und Uhrzeit ein.",
           "21 June, 3 pm: existing buildings from the official 3D model on terrain and aerial image, buildings in the block blue, the two listed buildings orange. Sun position and shadows are set by date and time.")
    + "</div>"
    + '<div class="zwei" style="margin-top:22px">'
    + tafel(svg(bild_schichten(), "0 0 400 290", "Ebenen"), "Fünf Ebenen übereinander", "Five layers stacked",
            "Aus ihnen baut die App das Modell des Blocks. Jede Ebene zeigt in der App ihre Quelle und Lizenz.",
            "From them the app builds the model of the block. Every layer shows its source and licence in the app.")
    + "<div>"
    + P("Die App beginnt nicht mit einem leeren Blatt, sondern mit dem, was schon steht. Alle Daten sind frei verfügbar, fast alle von der "
        "Bayerischen Vermessungsverwaltung (Lizenz CC BY 4.0: frei nutzbar mit Quellenangabe).",
        "The app does not start with a blank sheet but with what is already there. All data are freely available, almost all from the "
        "Bavarian surveying administration (licence CC BY 4.0: free to use with attribution).")
    + '<ul class="plain">'
    + L("<b>Gebäude</b> kommen aus dem amtlichen 3D-Modell in der Stufe LoD2: Grundriss, Höhe und Dachform, aber ohne Fenster.",
        "<b>Buildings</b> come from the official 3D model at level LoD2: footprint, height and roof shape, but no windows.", "li")
    + L("<b>Flurstücke</b>, die im Kataster abgegrenzten Grundstücksflächen, gibt es offen nur als Bild mit 10 cm je Bildpunkt. Wir haben die Grenzlinien daraus nachgezeichnet. "
        "Gegenüber dem Bild liegen sie im Mittel 6 cm daneben; die Lage selbst gibt das Bauskript nur auf etwa ±0,3 m genau an.",
        "<b>Plots</b>, the land parcels recorded in the cadastre, are openly available only as an image with 10 cm per pixel. We traced the boundary lines from it. "
        "Compared with the image they are off by 6 cm on average; the build script states their position as accurate to only about ±0.3 m.", "li")
    + "</ul>"
    + lehre("Ein genaueres Modell gibt es frei nicht.", "No more detailed model is freely available.",
            "Für diesen Block gibt es kein frei verfügbares Modell mit Fenstern, Dachüberständen oder Gauben. Ein solches Modell (LoD3) gibt es offen nur für das Stammgelände der TU München, rund 580 m östlich.",
            "For this block there is no freely available model with windows, roof overhangs or dormers. Such a model (LoD3) is openly available only for the main campus of TU Munich, about 580 m to the east.")
    + "</div></div>"))

# ---------------------------------------------------------------- 4 Kennzahlen
sec.append(abschnitt("kennzahlen", "Kennzahlen: Wie dicht ist es?", "Key figures: how dense is it?",
    P("Nach jeder Änderung rechnet die App ihre Kennzahlen neu. Die wichtigsten beschreiben die <b>Dichte</b>: wie viel Boden überbaut ist "
      "und wie viel Geschossfläche auf dem Gebiet steht. Das Gebiet ist die Fläche, die man untersucht, etwa der ganze Block.",
      "After every change the app recomputes its key figures. The most important ones describe <b>density</b>: how much ground is built "
      "over and how much floor area stands on the area. The area is the land being studied, for example the whole block.")
    + '<div class="paar2">'
    + tafel(svg(bild_grz(), "0 0 400 204", "GRZ"), "Grundflächenzahl (GRZ)", "Site coverage ratio (GRZ)",
            "Welcher Anteil des Bodens ist überbaut? Im Schaubild etwa ein Drittel.", "What share of the ground is built over? In the diagram about one third.")
    + tafel(svg(bild_gfz(), "0 32 400 196", "GFZ"), "Geschossflächenzahl (GFZ)", "Floor area ratio (GFZ)",
            "Legt man alle Vollgeschosse nebeneinander, wie oft passen sie auf das Gebiet? Hier mehr als einmal.",
            "If you lay all full storeys side by side, how many times do they fit onto the area? Here more than once.")
    + "</div>"
    + '<div class="zwei" style="margin-top:14px">'
    + tafel(svg(bild_dachgeschoss(), "0 0 400 222", "Dachgeschoss"), "Dachgeschosse ehrlich messen", "Measuring roof storeys honestly",
            "Unter der Schräge zählt nur, wo man fast stehen kann. Ob es ein Vollgeschoss ist, regelt die Bayerische Bauordnung.",
            "Under the slope, only the part where you can almost stand counts. Whether it is a full storey is set by the Bavarian building code.")
    + "<div>"
    + P("Das Messen unter dem Dach war eine Stolperfalle: Zuerst zählte die App unter einem Satteldach 200 m² Geschossfläche, obwohl man nur auf 11,8 m² davon aufrecht stehen konnte. "
        "Jetzt schneidet die App den Dachkörper 1,50 m über dem Fußboden.",
        "Measuring under the roof was a pitfall: at first the app counted 200 m² of floor area under a gabled roof, although one could stand "
        "upright on only 11.8 m² of it. Now the app cuts the roof volume 1.50 m above the floor.")
    + P("Ragt ein Haus zur Hälfte aus dem Gebiet, zählt es in allen Kennzahlen zur Hälfte.",
        "If a building sticks halfway out of the area, it counts half in every key figure.")
    + P("Aus der Geschossfläche schätzt die App, wie viele Wohnungen und Stellplätze das wären. Nicht die ganze Fläche ist nutzbar: Wände, "
        "Treppen und Flure gehen ab. Die Rechnung haben wir mit einem öffentlichen Lernvideo von Urbanistic gegengeprüft (unten).",
        "From the floor area the app estimates how many dwellings and parking spaces that would be. Not all of the area is usable: walls, "
        "stairs and corridors are deducted. We cross-checked the calculation against a public tutorial video by Urbanistic (below).")
    + "</div></div>"
    + f'<figure class="tafel diag" style="margin-top:10px">{svg(bild_nova(), "0 0 760 110", "Gegenprobe", 760)}'
      f'<figcaption>{L("<b>Gegenprobe</b>Von 10.450 m² Geschossfläche gelten 63 % als nutzbar, also 6.583,5 m². Bei 50 m² je Wohnung sind das gerundet 132 Wohnungen, wie im Lernvideo.", "<b>Cross-check</b>Of 10,450 m² of floor area, 63% counts as usable, that is 6,583.5 m². At 50 m² per dwelling this gives, rounded, 132 dwellings, as in the tutorial.")}</figcaption></figure>'
))

# ---------------------------------------------------------------- 5 Dächer
sec.append(abschnitt("daecher", "Dächer, die in den Blockrand passen", "Roofs that fit the perimeter block",
    P("Ein Dach auf einem beliebigen Grundriss zu bauen, ist schwieriger, als es aussieht. Die App nutzt dafür ein bekanntes Verfahren, "
      "das <b>Straight Skeleton</b> (gerades Skelett). Man stellt sich vor, alle Dachflächen steigen von der Traufe (der unteren Dachkante) gleich steil an. Wo zwei "
      "Flächen sich treffen, entsteht ein Grat (eine schräge Kante) oder der First (die oberste Kante).",
      "Building a roof on an arbitrary footprint is harder than it looks. For this the app uses a well-known method, the <b>straight "
      "skeleton</b>. Imagine that all roof surfaces rise from the eaves (the lower edge of the roof) at the same pitch. Where two surfaces meet, a hip (a sloping edge) or the ridge (the top edge) forms.")
    + '<div class="film4">'
    + "".join(f'<figure class="tafel">{svg(bild_skelett(k), "0 0 190 140", str(k))}<figcaption><span class="n">{k}</span>{L(a, b)}</figcaption></figure>'
              for k, a, b in [(1, "<b>Umriss</b>An jeder Außenkante liegt die Traufe.", "<b>Outline</b>The eaves lie along every outer edge."),
                              (2, "<b>Nach innen wandern</b>Alle Kanten rücken gleich schnell nach innen, wie beim Steigen der Dachflächen.", "<b>Moving inwards</b>All edges move inwards at the same speed, as the roof surfaces rise."),
                              (3, "<b>Walmdach</b>Wo die Kanten zusammenstoßen, entstehen Grate und der First.", "<b>Hipped roof</b>Where the edges collide, hips and the ridge form."),
                              (4, "<b>Giebel an Brandwänden</b>An einer Brandwand steigt keine Dachfläche an. Dort entsteht ein Giebel.", "<b>Gables at party walls</b>No roof surface rises from a party wall. A gable forms there.")])
    + "</div>"
    + P("Das Skelett allein folgt aber der langen Seite des Hauses. Bei schmalen, tiefen Häusern steht der First dann quer zur Straße. "
        "Im Blockrand liegt er fast immer <b>parallel zur Straße</b>, mit Giebeln an den Brandwänden. Diese <b>Blockrand-Regel</b> haben wir "
        "der App beigebracht: Ein Hauptbaukörper liegt entlang der Straße, ein tiefer Hinterflügel bekommt einen eigenen First.",
        "On its own, though, the skeleton follows the long side of the house. For narrow, deep houses the ridge then runs across the street. "
        "In a perimeter block it almost always runs <b>parallel to the street</b>, with gables at the party walls. We taught the app this "
        "<b>perimeter rule</b>: a main volume lies along the street, and a deep rear wing gets a ridge of its own.")
    + '<div class="paar2">'
    + tafel(svg(bild_blockrand(False), "0 56 400 150", "vorher"), "Nur das Skelett", "Skeleton only",
            "Bei schmalen, tiefen Häusern steht der First quer zur Straße (rot).", "For narrow, deep houses the ridge runs across the street (red).")
    + tafel(svg(bild_blockrand(True), "0 56 400 150", "nachher"), "Mit der Blockrand-Regel", "With the perimeter rule",
            "Firste parallel zur Straße, Giebel an den Brandwänden (blau), Hinterflügel mit eigenem First (grau).",
            "Ridges parallel to the street, gables at the party walls (blue), rear wings with their own ridge (grey).")
    + "</div>"
    + '<div class="zwei" style="margin-top:22px"><div>'
    + P("Stimmen die Dächer? Wir haben sie an den 42 Häusern am Blockrand nachgemessen, gegen das amtliche 3D-Modell und gegen "
        "RoofVIP, einen Datensatz mit von Hand gezeichneten Dachflächen. Als richtig gilt ein First, der höchstens 15° abweicht.",
        "Are the roofs right? We measured them at the 42 houses on the block edge, against the official 3D model and against RoofVIP, "
        "a dataset of hand-drawn roof surfaces. A ridge counts as right if it deviates by at most 15°.")
    + P("Ganz am Anfang, nur mit dem Skelett, bekamen 13 von 145 amtlichen Satteldächern zwei richtige Giebel. Heute stehen an 152 von 176 "
        "Brandwänden Giebel, also an 86 %. Die beiden Zahlen haben verschiedene Bezugsgrößen: Die erste zählt Satteldächer mit zwei richtigen "
        "Giebeln, die zweite Brandwände mit Giebel.",
        "At the very beginning, with the skeleton alone, 13 of 145 official gabled roofs got two correct gables. Today 152 of 176 party "
        "walls have a gable, or 86%. The two figures refer to different things: the first counts gabled roofs with two correct gables, the "
        "second counts party walls with a gable.")
    + "</div>"
    + tafel(svg(bild_dachbalken(), "0 0 400 262", "Dächer"), "Vorher und mit der Blockrand-Regel", "Before and with the perimeter rule",
            "Grau: der frühere Stand, First aus dem Skelett, Giebel nur von den Nachbarn. Blau: heute mit der Blockrand-Regel. Die Bezugsgrößen "
            "sind verschieden: 41 Sattel-, Walm- und Mansarddächer im amtlichen Modell, 37 Dächer in RoofVIP, 166 Brandwände mit amtlichem Giebel.",
            "Grey: the earlier state, ridge from the skeleton, gables only from the neighbours. Blue: today, with the perimeter rule. The bases "
            "differ: 41 gabled, hipped and mansard roofs in the official model, 37 roofs in RoofVIP, 166 party walls with an official gable.")
    + "</div>"))

# ---------------------------------------------------------------- 6 Abstandsflächen
sec.append(abschnitt("abstand", "Abstandsflächen: Luft und Licht zwischen den Häusern", "Setback areas: air and light between buildings",
    '<div class="zwei"><div>'
    + P("Vor jeder Außenwand muss ein Streifen frei bleiben, damit Licht und Luft zwischen die Häuser kommen. Das heißt "
        "<b>Abstandsfläche</b>. Wie tief der Streifen ist, hängt von der Höhe der Wand ab: Je höher die Wand, desto breiter der Streifen. "
        "Ein steiles Dach zählt zum Teil mit.",
        "In front of every outer wall a strip must stay free so that light and air reach between the buildings. This is called the "
        "<b>setback area</b>. How deep the strip is depends on the height of the wall: the higher the wall, the wider the strip. A steep "
        "roof partly counts as well.")
    + P("Die App bildet die Regeln der Bayerischen Bauordnung in einem vereinfachten Modell nach und prüft damit jede Wand einzeln, nach jeder Änderung. Die Voreinstellung ist 40 % der "
        "Wandhöhe, mindestens 3 m.",
        "The app models the rules of the Bavarian building code in simplified form and uses this model to check each wall separately, after every change. The default is 40% of "
        "the wall height, at least 3 m.")
    + P("München hat keine eigene Satzung für Abstandsflächen. Welches Maß gilt, hängt seit 2025 davon ab, wie die Umgebung geprägt ist. "
        "Die App bietet deshalb drei Maße zur Wahl, dazu einen Regler für ein Maß aus einem Bebauungsplan.",
        "Munich has no bylaw of its own for setback areas. Since 2025, which depth applies depends on the character of the surroundings. "
        "The app therefore offers three depths to choose from, plus a slider for a depth set by a development plan.")
    + "</div>"
    + tafel(svg(bild_abstand(), "0 0 400 236", "Abstandsfläche"), "Die Regel im Schnitt", "The rule in section",
            "Bei einer 13 m hohen Wand bleiben davor 5,2 m frei.", "A 13 m high wall needs 5.2 m kept free in front of it.")
    + "</div>"
    + '<div class="paar2">'
    + tafel(svg(bild_regime(), "0 0 400 196", "Maße"), "Drei Maße zur Wahl", "Three depths to choose from",
            "H ist die Wandhöhe. 0,4 H ist für diesen Block eine Prognose aus der Prägung der Umgebung, keine amtliche Festlegung.", "H is the wall height. For this block, 0.4 H is a forecast based on the character of the surroundings, not an official determination.")
    + tafel(svg(bild_regeln(), "0 0 400 252", "Regeln"), "Wo der Streifen liegen darf", "Where the strip may lie",
            "So prüft es die App: auf dem eigenen Grundstück oder bis zur Straßenmitte. Zwei Streifen dürfen sich nicht überdecken. Eine Wand am Nachbarhaus braucht keinen.",
            "This is how the app checks it: on the building's own plot or up to the middle of the street. Two strips must not overlap. A wall against the neighbouring house needs none.")
    + "</div>"
    + lehre("Jede Annahme steht im Befund.", "Every assumption is stated in the finding.",
            "Wo die App vereinfacht, etwa weil die Flurstücke nur aus einem Bild stammen, sagt sie das im Text des Befunds, auf Deutsch und Englisch. Die Angaben sind ohne Gewähr und keine Rechtsauskunft.",
            "Where the app simplifies, for example because the plots come only from an image, it says so in the text of the finding, in German and English. The information comes without warranty and is not legal advice.")
    + P("Ob für den Block ein Bebauungsplan gilt oder die Regel für Bauen im Zusammenhang bebauter Ortsteile (§ 34 BauGB), prüft die App nicht.",
        "Whether a development plan applies to the block or the rule for building within built-up areas (§ 34 BauGB), the app does not check.")))

# ---------------------------------------------------------------- 7 Generator
sec.append(abschnitt("generator", "Der Generator: Lücken schließen, Schritt für Schritt", "The generator: closing gaps, step by step",
    P("Statt jede Variante von Hand zu zeichnen, kann man sie vorschlagen lassen. Der Generator <b>Verdichtung</b> sucht im Block nach "
      "Möglichkeiten: Lücken schließen (auch nach einem Abriss), Eckhäuser, Aufstockungen, Rückgebäude im Hof und ausgebaute Dächer. "
      "Dabei übernimmt er Bautiefe, Traufhöhe und Dachform von den Nachbarn.",
      "Instead of drawing every variant by hand, you can have them proposed. The <b>densification</b> generator looks for opportunities "
      "in the block: closing gaps (also after a demolition), corner buildings, added storeys, rear buildings in the courtyard and "
      "converted roofs. In doing so it takes building depth, eaves height and roof shape from the neighbours.")
    + '<div class="film">'
    + "".join(f'<figure class="tafel">{svg(bild_gen(k) if k < 5 else bild_gen5(), "0 0 160 130", str(k))}<figcaption><span class="n">{k}</span>{L(a, b)}</figcaption></figure>'
              for k, a, b in [(1, "<b>Bestand</b>Häuser an der Straße, von vorn gesehen.", "<b>Existing</b>Houses on the street, seen from the front."),
                              (2, "<b>Abriss als Planspiel</b>Ein Haus wird probehalber entfernt.", "<b>Demolition as a game</b>One house is removed on trial."),
                              (3, "<b>Lücke messen</b>Sie reicht von Brandwand zu Brandwand.", "<b>Measure the gap</b>It reaches from party wall to party wall."),
                              (4, "<b>Neubau einsetzen</b>Traufe (gestrichelt) und Dach wie bei den Nachbarn.", "<b>Insert a new building</b>Eaves (dashed) and roof as at the neighbours."),
                              (5, "<b>Prüfen und reihen</b>Zwölf Varianten, nach Geschossfläche geordnet.", "<b>Check and rank</b>Twelve variants, ordered by floor area.")])
    + "</div>"
    + '<div class="zwei" style="margin-top:6px"><div>'
    + P("Jede Variante durchläuft dieselbe Prüfung wie in der Oberfläche. Ein <b>harter Befund</b> ist ein Verstoß, den die App nicht "
        "hinnimmt: eine Abstandsfläche, die eine andere überdeckt oder auf einem Gebäude liegt, ein Bau außerhalb des Bauraums (der Fläche, "
        "auf der gebaut werden darf) oder über einem bestehenden Haus. Ausgenommen sind Fälle, die die App als Abweichung (nächster Absatz), "
        "als geringfügig (unter 0,5 m²) oder als Nebengebäude einstuft. Übrig bleiben nur Varianten ohne harte Befunde. Mit denselben Daten, "
        "Optionen und derselben Zufallszahl (Saat) kommen immer dieselben Varianten heraus.",
        "Every variant goes through the same check as in the interface. A <b>hard finding</b> is a violation the app does not accept: a "
        "setback area that overlaps another one or lies on a building, a building outside the building area (the land where building is "
        "allowed) or on top of an existing house. Cases the app classifies as a deviation (next paragraph), as minor (under 0.5 m²) or as "
        "involving an ancillary building are exempt. Only variants without hard findings remain. With the same data, the same options and "
        "the same random number (seed), the same variants always come out.")
    + P("Eine Abweichung, etwa ein Streifen, der über die Straße hinweg den des Hauses gegenüber überdeckt, behandelt die App nicht als harten "
        "Befund, sondern als Fall, für den man eine Abweichung nach der Bauordnung beantragen müsste. Ob sie erteilt würde, prüft die App nicht. Die App fasst die Abweichungen zu einem Antrag je Wand zusammen und zählt diese Anträge.",
        "The app does not treat a deviation, such as a strip that reaches across the street and overlaps the one of the house opposite, as a hard "
        "finding, but as a case for which a deviation under the building code would have to be applied for. Whether it would be granted, the app does not check. The app groups the deviations into one application per wall and counts these applications.")
    + "</div>"
    + bild(IMG + "qw_verdichtung.webp", "Bereich Planung mit dem Generator Verdichtung", "Planning panel with the densification generator",
           "Der Generator in der App", "The generator in the app",
           "Optionen für Bautiefe, Traufe, Dach, Aufstockung, Rückgebäude und Hof; darunter die Vorschaubilder.",
           "Options for building depth, eaves, roof, added storeys, rear buildings and courtyard; below them the previews.")
    + "</div>"
    + '<h3 style="margin-top:26px">' + L("Wenn ein Neubau die Abstandsflächen verletzt", "When a new building violates the setback areas") + "</h3>"
    + '<div class="zwei"><div>'
    + P("In der Voreinstellung würfelt die Saat die Geschosszahl des Neubaus unter den erlaubten: Seine Traufe darf höchstens ein Geschoss "
        "über oder unter der jedes Nachbarn liegen. Bevor der Neubau in eine Variante kommt, prüft die App ihn allein. Sie probiert der Reihe "
        "nach, bis die Prüfung keinen harten Befund mehr meldet:",
        "In the default settings the seed picks the number of storeys from the allowed ones: the eaves may lie at most one storey above or "
        "below those of each neighbour. Before the new building goes into a variant, the app checks it on its own. It tries one step after "
        "another until the check no longer reports a hard finding:")
    + '<ul class="plain">'
    + L("<b>1 Regeltiefe.</b> Zuerst ist der Neubau so tief wie die Nachbarn.",
        "<b>1 Regular depth.</b> First the new building is as deep as the neighbours.", "li")
    + L("<b>2 Gleich tief.</b> Sind die Nachbarn verschieden tief, folgt ein Versuch, bei dem beide Seiten so tief sind wie der kürzere Nachbar.",
        "<b>2 Equal depth.</b> If the neighbours differ in depth, the next try makes both sides as deep as the shorter neighbour.", "li")
    + L("<b>3 Flacher.</b> Sonst sucht die App in vier Halbierungsschritten die größte Tiefe, die noch ohne harten Befund geht, aber nie unter "
        "5 m (ein Raum tief, eine Annahme der App). Die Variante meldet dann „Bautiefe auf … m begrenzt“.",
        "<b>3 Shallower.</b> Otherwise the app searches, in four halving steps, for the largest depth that still works without a hard finding, "
        "but never below 5 m (one room deep, an assumption of the app). The variant then reports “building depth limited to … m”.", "li")
    + L("<b>4 Andere Geschosszahl.</b> Geht es auch mit 5 m nicht, versucht sie die übrigen erlaubten Geschosszahlen, die nächste zur gewürfelten "
        "zuerst und bei Gleichstand die höhere. Das kann also auch ein Geschoss mehr sein; für jede beginnt die Suche wieder bei Schritt 1.",
        "<b>4 Another number of storeys.</b> If even 5 m does not work, it tries the other allowed storey counts, the one nearest to the "
        "picked one first and, on a tie, the higher one. So this can also mean one storey more; for each the search starts again at step 1.", "li")
    + L("<b>5 Ersatzbau oder nichts.</b> Hilft keine Geschosszahl, setzt die App bei einer Lücke nach Abriss den Ersatzbau ein (unten). "
        "Gibt es keinen, entfällt der Lückenschluss mit einem Hinweis.",
        "<b>5 Replacement building or nothing.</b> If no storey count helps, the app uses the replacement building for a gap left by a "
        "demolition (below). If there is none, the gap closure is left out with a note.", "li")
    + "</ul></div>"
    + tafel(svg(bild_tiefe(), "0 0 400 230", "Tiefensuche"), "Erst flacher, dann anders hoch", "First shallower, then a different height",
            "Hinter der Lücke steht ein Hofgebäude; sein Streifen (hellblau) begrenzt, wie tief der Neubau werden darf.",
            "Behind the gap stands a courtyard building; its strip (light blue) limits how deep the new building may be.")
    + "</div>"
    + lehre("Der Kniff: der Ersatzbau.", "The key: the replacement building.",
            "Die App nimmt an, dass für einen Neubau, der nach einem Abriss im Umriss und in der Höhe des Abgerissenen bleibt, eine Abweichung nach Art. 63 der Bayerischen Bauordnung beantragt werden kann; ob sie erteilt würde, entscheidet die Bauaufsicht. "
            "Die App baut ihn so: Grundfläche wie die abgerissenen Häuser, so viele der erlaubten Geschosse, dass die Traufe nicht höher liegt als die niedrigste "
            "abgerissene, und ein Dach, dessen Neigung in Schritten von 2,5° sinkt (bis 25°, sonst Flachdach), bis der First nicht über dem "
            "niedrigsten alten First liegt. Er gilt nur ohne harten Befund. Die App nimmt ihn nicht nur, wenn die Schritte 1 bis 4 scheitern, "
            "sondern auch, wenn er mehr Geschossfläche bringt als der Lückenschluss aus der Tiefensuche.",
            "The app assumes that, for a new building that stays within the footprint and height of what was demolished, a deviation under "
            "Art. 63 of the Bavarian building code can be applied for; whether it would be granted is for the building authority to decide. The app builds it like this: the footprint of the demolished houses, as many of the allowed storeys as keep the eaves no higher "
            "than the lowest demolished one, and a roof whose pitch drops in steps of 2.5° (down to 25°, otherwise a flat roof) until the ridge is "
            "no higher than the lowest old ridge. It only counts without a hard finding. The app uses it not only when steps 1 to 4 fail, but "
            "also when it yields more floor area than the gap closure from the depth search.")
    + P("Eine Variante besteht oft aus mehreren Maßnahmen, etwa Lückenschluss, Aufstockung und Dachausbau. Zusammen geprüft, können sie sich "
        "stören. Dann wird die zuletzt hinzugekommene Maßnahme, die am harten Befund beteiligt ist, um 15 % weniger tief (Lückenschluss und "
        "Eckhaus, nie unter 5 m) oder sie entfällt. Das geht höchstens sechs Runden; bleibt danach ein harter Befund, entfällt die ganze Variante.",
        "A variant often consists of several measures, such as a gap closure, added storeys and a roof conversion. Checked together, they can "
        "interfere. Then the most recently added measure involved in the hard finding becomes 15% less deep (gap closure and corner building, "
        "never below 5 m) or is left out. This goes on for at most six rounds; if a hard finding remains after that, the whole variant is left out.")
    + P("Ein zweiter Generator ist unser Ansatz <b>DigiWo</b>. Er füllt einen freien Bauraum mit Blockrand oder Zeilen. Beide Generatoren "
        "zeigen zwölf Vorschaubilder; ein Klick übernimmt eine Variante. Was übernommen wird, entscheidet der Mensch: welches Haus "
        "probehalber fällt, welche Optionen gelten und welche Variante am Ende gefällt.",
        "A second generator is our <b>DigiWo</b> approach. It fills a free building area with a perimeter block or rows. Both generators "
        "show twelve previews; one click adopts a variant. People decide what is adopted: which house falls on trial, which options "
        "apply and which variant is liked in the end.")
))

# ---------------------------------------------------------------- 8 Ergebnisse
sec.append(abschnitt("ergebnis", "Was dabei herauskommt", "What comes out",
    P("Der wichtigste Test spielt an einer echten Stelle: Wir reißen probehalber die Häuser Erzgießereistraße 42/44 ab und lassen den "
      "Generator die Lücke schließen.",
      "The most important test plays out at a real spot: we demolish the houses at Erzgießereistraße 42/44 on trial and let the "
      "generator close the gap.")
    + f'<figure class="tafel diag" style="margin-top:12px">{svg(bild_ergebnis(), "0 0 800 180", "Lücke", 800)}'
      f'<figcaption>{L("<b>Geschossfläche an der Lücke</b>Ohne die Ersatzbau-Regel bliebe der beste Lückenschluss unter dem, was vorher dort stand (nachgerechnet mit dem aktuellen Code, Regel abgeschaltet). Mit ihr bringen alle zwölf Varianten mehr.", "<b>Floor area at the gap</b>Without the replacement rule, the best gap closure would stay below what stood there before (recomputed with the current code, rule switched off). With it, all twelve variants bring more.")}</figcaption></figure>'
    + '<div class="zahlen">'
    + zahl(L("12 von 12", "12 of 12"), "Varianten schließen die Lücke, drei Geschosse auf dem alten Umriss", "variants close the gap, three storeys on the old footprint")
    + zahl("0", "harte Befunde in diesen Varianten", "hard findings in these variants")
    + zahl("9", "Anträge auf Abweichung je Variante", "applications for deviation per variant")
    + zahl(L("&lt;&nbsp;5 s", "&lt;&nbsp;5 s"), "für alle zwölf Varianten zusammen, so prüft es der Test; gemessen 2,7 bis 3,9 s (ohne Oberfläche, unbelasteter Rechner)", "for all twelve variants together, as the test checks; measured 2.7 to 3.9 s (without the interface, idle machine)")
    + "</div>"
    + P("DigiWo baut auf derselben Lücke nichts: Sie ist schmaler als zwei Bautiefen. Für Lücken im Bestand braucht es den eigenen Generator.",
        "DigiWo builds nothing in the same gap: it is narrower than two building depths. For gaps in existing blocks we need a purpose-built generator.")
    + '<div class="zwei" style="margin-top:22px"><div>'
    + '<h3>' + L("Geprüft, und zwar offen", "Checked, and openly") + "</h3>"
    + P("Der Rechenkern hat 502 automatische Tests. Jede Funktion, die wir bei Urbanistic gesehen haben, steht mit unseren eigenen in "
        "einer Tabelle, und jede Zeile nennt die Tests dazu oder sagt ausdrücklich „nicht getestet“ oder „nicht umgesetzt“. Ein Prüfprogramm liest die "
        "Tabelle mit: Verspricht die Dokumentation einen Test, den es nicht gibt, schlägt es fehl. Messwerte am echten Block sind "
        "festgeschrieben; ändert sich einer, fällt das sofort auf. Die Tests zeigen, dass die App so rechnet, wie wir es festgelegt haben. "
        "Ob die Annahmen und unsere Lesart der Bauordnung stimmen, beweisen sie nicht.",
        "The computing core has 502 automatic tests. Every function we saw at Urbanistic stands in a table together with our own, and "
        "each row names its tests or says explicitly “not tested” or “not implemented”. A check program reads the table: if the documentation "
        "promises a test that does not exist, it fails. Measurements on the real block are pinned; if one changes, it shows at once. The tests "
        "show that the app computes the way we specified. They do not prove that the assumptions or our reading of the building code are right.")
    + "</div>"
    + tafel(svg(bild_matrix(), "0 0 400 246", "Matrix"), "Funktionstest-Matrix (Auszug)", "Function test matrix (excerpt)",
            "Was nicht umgesetzt ist, steht auch so in der Tabelle.", "What is not implemented is listed as such in the table.")
    + "</div>"))

# ---------------------------------------------------------------- 9 Grenzen
sec.append(abschnitt("grenzen", "Grenzen: was die App (noch) nicht kann", "Limits: what the app cannot do (yet)",
    P("Eine Machbarkeitsstudie ist nur so gut wie ihre Annahmen. Diese Grenzen kennen wir:",
      "A feasibility study is only as good as its assumptions. We know these limits:")
    + '<div class="grid drei">'
    + karte("Bestand zählt als Wohnen", "Existing counts as housing",
            "Das 3D-Modell kennt keine Nutzung. Darum rechnet die App jedes bestehende Geschoss als Wohnen. Wohnungen und Stellplätze des Blocks fallen zu hoch aus.",
            "The 3D model knows no uses. So the app counts every existing storey as housing. Dwellings and parking for the block come out too high.", ICO["wohnen"])
    + karte("Flurstücke aus einem Bild", "Plots from an image",
            "Die Grenzen sind aus einer Rasterkarte nachgezeichnet. Zum Abgreifen genauer Maße taugen sie nur bedingt.",
            "The boundaries are traced from a raster map. They are only partly suitable for taking exact measurements.", ICO["raster"])
    + karte("Rechnen braucht Zeit", "Computing takes time",
            "Solange die App prüft oder Varianten erzeugt, reagiert die Seite nicht auf Eingaben, denn beides läuft im selben Programmfaden wie die Oberfläche. Ohne Oberfläche gemessen braucht die Prüfung des Blocks 0,4 bis 2,3&nbsp;s, ein Lauf des Generators 2,7 bis 3,9&nbsp;s; so lange steht die Seite still. Das Rechnen im Hintergrund (Web Worker) steht noch aus.",
            "While the app checks or generates variants, the page does not respond to input, because both run in the same thread as the interface. Measured without the interface, checking the block takes 0.4 to 2.3&nbsp;s and one run of the generator 2.7 to 3.9&nbsp;s; the page stands still for that long. Computing in the background (web worker) is still to come.", ICO["zeit"])
    + karte("Nicht alles hat einen Knopf", "Not everything has a button",
            "Speichern, Laden und der Export als 3D- oder CAD-Datei sind fertig und getestet, haben in der Oberfläche aber noch keinen Knopf.",
            "Saving, loading and export as a 3D or CAD file are done and tested, but have no button in the interface yet.", ICO["knopf"])
    + karte("Dächer nicht überall richtig", "Roofs not right everywhere",
            "Giebel an Brandwänden: 86 % statt der angestrebten 90 %. Hofgebäude folgen der Blockrand-Regel nicht, einzelne Häuser weichen ab.",
            "Gables at party walls: 86% instead of the targeted 90%. Courtyard buildings do not follow the perimeter rule, and some houses deviate.", ICO["dach"])
    + karte("Erst ein Beispiel", "Only one example so far",
            "Ein zweites Beispiel in Weimar, das Baufeld Belvederer Allee 1b, fehlt noch. Dort gibt es bisher den Tab Konzeptstudie Campus.",
            "A second example in Weimar, the Belvederer Allee 1b site, is still missing. So far there is the Campus Concept Study tab for it.", ICO["ort"])
    + "</div>"))

# ---------------------------------------------------------------- 10 Planung
sec.append(abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?",
    lehre("Schnell sehen, was eine Lücke trägt.", "See quickly what a gap can carry.",
          "Für eine Lücke zeigt die App in Sekunden, wie viel Geschossfläche ein Neubau tragen könnte und wie viele Anträge auf Abweichung er nach dem Modell der App bräuchte. Im Beispiel sind es 930 bis 983 m² statt der abgerissenen 834 m², mit neun Anträgen.",
          "For a gap the app shows within seconds how much floor area a new building could carry and how many applications for deviation it would need according to the app's model. In the example it is 930 to 983 m² instead of the demolished 834 m², with nine applications.")
    + lehre("Im dichten Block entscheiden die Abstandsflächen.", "In a dense block, setback areas decide.",
            "Schaltet man die Regel zum Ersatzbau ab, bleibt der beste Lückenschluss bei 768 m²: drei Geschosse, aber wegen der Gebäude dahinter nur knapp 10 m tief, also unter dem, was vorher dort stand. Wer nachverdichten will, sollte die Abstandsflächen früh prüfen, nicht erst im Bauantrag.",
            "With the replacement rule switched off, the best gap closure stays at 768 m²: three storeys, but because of the buildings behind only just under 10 m deep, below what stood there before. Anyone who wants to densify should check setback areas early, not only in the building application.")
    + lehre("Mit den Nachbarn bauen.", "Build with the neighbours.",
            "Höhe, Tiefe und Dach kommen von den Häusern nebenan, und die Brandwände sagen, wo angebaut werden kann. Varianten ohne Abriss, also Aufstockung, Dachausbau und Rückgebäude, rechnet derselbe Generator.",
            "Height, depth and roof come from the houses next door, and the party walls say where one can build on. Variants without demolition, that is added storeys, roof conversions and rear buildings, are computed by the same generator.")
    + lehre("Annahmen auf den Tisch.", "Put assumptions on the table.",
            "Jede Kennzahl hat eine Formel, jede Rechtsregel eine Quelle, jede Vereinfachung steht im Befund. Das macht Zahlen im Gespräch mit Bauamt, Eigentümern oder Nachbarschaft überprüfbar. Eine Bauvoranfrage oder Rechtsauskunft ersetzt die App nicht.",
            "Every key figure has a formula, every legal rule a source, every simplification is stated in the finding. That makes figures checkable in talks with the building authority, owners or neighbours. The app does not replace a preliminary building enquiry or legal advice.")))

QUELLEN = [
    ("Osintseva, I., Koenig, R., Berst, A., Bielik, M. &amp; Schneider, S. (2020): Automated Parametric Building Volume Generation: A Case Study for Urban Blocks. <i>SimAUD 2020</i>, 211–218.", "http://simaud.org/2020/proceedings/70.pdf"),
    ("DigiWo-Baublock-Generator, Neuumsetzung als Web-App im KI Lab / DigiWo block generator, web app in the AI Lab.", "https://entwurfsforschung.de/lab/parametric-planning-catalogue/baublock-generator/"),
    ("Urbanistic, vergleichbare bestehende Software, gesichtet über Website und öffentliche Videos am 29.11.2026 / comparable existing software, reviewed via website and public videos on 29 Nov 2026.", "https://www.urbanistic.de/"),
    ("Felkel, P. &amp; Obdržálek, Š. (1998): Straight Skeleton Implementation. <i>Proceedings of the Spring Conference on Computer Graphics</i>, Budmerice, 210–218.", None),
    ("Aichholzer, O., Aurenhammer, F., Alberts, D. &amp; Gärtner, B. (1995): A novel type of skeleton for polygons. <i>Journal of Universal Computer Science</i> 1(12), 752–761.", "https://doi.org/10.3217/jucs-001-12-0752"),
    ("Bayerische Bauordnung, Art. 63 (Abweichungen / deviations): <a href=\"https://www.gesetze-bayern.de/Content/Document/BayBO-63?view=Print\">gesetze-bayern.de/Content/Document/BayBO-63</a>; Art. 6 (Abstandsflächen / setback areas):", "https://www.gesetze-bayern.de/Content/Document/BayBO-6"),
    ("Landeshauptstadt München: Erhaltungssatzung „St.-Benno-Viertel“ vom 8.12.2023.", "https://info.muenchen.de/plan/erhaltungssatzungen/t_St_Benno_Viertel.pdf"),
    ("Bayerische Vermessungsverwaltung, OpenData (LoD2, DGM1, DOP40, Parzellarkarte), CC BY 4.0.", "https://geodaten.bayern.de/opengeodata/"),
    ("Amrullah, C. et al. (2026): RoofVIP. <i>ISPRS Annals</i> XI-2-2026, 207.", "https://doi.org/10.5194/isprs-annals-XI-2-2026-207-2026"),
    ("Wysocki, O. et al. (2026): TUM2TWIN. <i>ISPRS Journal of Photogrammetry and Remote Sensing</i>.", "https://doi.org/10.1016/j.isprsjprs.2025.12.013"),
    ("OpenStreetMap-Mitwirkende / contributors, ODbL 1.0.", "https://www.openstreetmap.org/copyright"),
    ("Methodenbeschreibung der Quartierswerkstatt / method description.", "https://entwurfsforschung.de/lab/methode/quartierswerkstatt/"),
    ("Quellcode mit Tests und Projektdaten, CC BY 4.0 / source code with tests and project data.", "https://entwurfsforschung.de/lab/quartierswerkstatt/Quartierswerkstatt_Quellcode.zip"),
]

html = seite(
    doku_id="quartierswerkstatt",
    titel=("So funktioniert die Quartierswerkstatt", "How the Urban Quarter Workshop works"),
    kicker=("Quartierswerkstatt · einfach erklärt", "Urban Quarter Workshop · explained simply"),
    lead=("Die Quartierswerkstatt ist eine Web-App für städtebauliche Studien mitten in einem bestehenden Stadtblock. Sie lädt die "
          "vorhandenen Häuser aus offenen Daten, lässt neue Baukörper planen und prüft dabei laufend Dichte und Abstände nach der "
          "Bayerischen Bauordnung.",
          "The Urban Quarter Workshop is a web app for urban design studies in the middle of an existing city block. It loads the "
          "existing buildings from open data, lets you plan new volumes and keeps checking density and setbacks under the Bavarian "
          "building code as you go."),
    beschreibung=("Einfach erklärt: wie die Quartierswerkstatt einen Münchner Block aus offenen Daten lädt, Dächer im Blockrand baut, "
                  "Abstandsflächen prüft und Lücken schließt.",
                  "Explained simply: how the Urban Quarter Workshop loads a Munich block from open data, builds perimeter-block roofs, "
                  "checks setback areas and closes gaps."),
    knoepfe=[("/lab/quartierswerkstatt/quartierswerkstatt.html", "Quartierswerkstatt ausprobieren", "Try the Urban Quarter Workshop")],
    nav=[("aufgabe", "Die Aufgabe", "The task"), ("block", "Block und Daten", "Block and data"),
         ("kennzahlen", "Kennzahlen", "Key figures"), ("daecher", "Dächer", "Roofs"), ("abstand", "Abstandsflächen", "Setbacks"),
         ("generator", "Generator", "Generator"), ("ergebnis", "Ergebnisse", "Results"), ("grenzen", "Grenzen", "Limits"),
         ("planung", "Für die Planung", "For planning")],
    inhalt="".join(sec),
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

META = {
    "titel": {"de": "So funktioniert die Quartierswerkstatt", "en": "How the Urban Quarter Workshop works"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: offene Daten, Kennzahlen, Dächer im Blockrand, Abstandsflächen, Lückenschluss und Grenzen.",
             "en": "Explained simply, with diagrams: open data, key figures, perimeter-block roofs, setback areas, closing gaps and limits."},
    "cover": "img/quartierswerkstatt/qw_3d.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, META)
