"""Erklärseite „Formgrammatiken einfach erklärt“ für lab/doku/#formgrammatik (Studie Formgrammatik).

Was eine Formgrammatik ist (Regeln „ersetze Form A durch Form B“), wie aus Regeln Schritt für Schritt Grundrisse entstehen
(Filmstreifen Ice-ray, Palladio/Villa Malcontenta, Duarte/Siza) und wie wir prüfen, ob die Generatoren die Originale treffen.
Quellen der Inhalte: Dokumentation lab/doku/#formgrammatik (Stand 30.11.2026), Apps/formgrammatik/METHODE.md,
Apps/malagueira/METHODE.md, Apps/palladio/METHODE.md. Die Geometrie der Filmstreifen stammt aus den Generatoren selbst:
Palladio `erzeuge({raster: "5x3", villa: "malcontenta"}, 7)` (Maße nach Wittkower, Regeln 13, 12, 18, 35, 46–48, 56, 58–72),
Duarte/Siza `generate({t: 3, fam: "vorn", ctx: "a"}, 1)` (Haus Typ A der Abbildung fg_duarte, gespiegelt wie dort gezeichnet).

Aufruf: py -3 erklaert/formgrammatik/bauen.py  →  erklaert/formgrammatik/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
APP = "/lab/formgrammatik/formgrammatik.html"
IMG = "/lab/doku/img/formgrammatik/"


# ------------------------------------------------------------------ kleine Helfer
def R(x, y, w, h, cls, extra=""):
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" {extra}/>'


def LN(x1, y1, x2, y2, cls, extra=""):
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {extra}/>'


def PG(pts, cls):
    return f'<polygon class="{cls}" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>'


def zde(v, n=1):
    """Zahl deutsch mit Komma."""
    return f"{v:.{n}f}".replace(".", ",")


MASSE = {"fg_duarte": ((1240, 1356), (1240, 1393)), "fg_duarte_vorrat": ((1178, 1600),) * 2, "fg_palladio": ((1240, 1339), (1240, 1285)),
         "fg_palladio_katalog": ((1178, 1253),) * 2, "fg_iceray": ((1240, 1306),) * 2, "fg_mughal": ((1240, 897),) * 2, "fg_dirksen": ((1240, 1355),) * 2}


def bild2(name, alt_de, alt_en, titel_de, titel_en, text_de, text_en, cls=""):
    """Bildschirmfoto der App, deutsch und englisch (Datei *_en.webp), wie in der Dokumentation (Pfade aus den Daten)."""
    (wd, hd), (we, he) = MASSE[name]
    cap = f'<figcaption>{L(f"<b>{titel_de}</b>{text_de}", f"<b>{titel_en}</b>{text_en}")}</figcaption>'
    return (f'<figure class="tafel foto{" " + cls if cls else ""}"><img src="{IMG}{name}.webp" alt="{alt_de}" width="{wd}" height="{hd}" loading="lazy" lang="de">'
            f'<img src="{IMG}{name}_en.webp" alt="{alt_en}" width="{we}" height="{he}" loading="lazy" lang="en">{cap}</figure>')


def film_tafel(inhalt, vb, n, t_de, t_en, x_de, x_en):
    return (f'<figure class="tafel">{svg(inhalt, vb, t_de)}<figcaption><span class="n">{n}</span>'
            f'{L(f"<b>{t_de}</b>{x_de}", f"<b>{t_en}</b>{x_en}")}</figcaption></figure>')


# ------------------------------------------------------------------ 1  Was wir untersucht haben (Ablauf)
def bild_ablauf():
    s = ""
    kaesten = [(10, "Veröffentlichte", "Published", "Grammatik", "grammar", "Regeln aus dem Aufsatz", "rules from the paper"),
               (170, "Generator", "Generator", "im Browser", "in the browser", "Regeln als Gene, mit Saat", "rules as genes, with a seed"),
               (330, "Entwürfe", "Designs", "mit Ableitung", "with derivation", "jeder Schritt sichtbar", "every step visible"),
               (490, "Prüfung gegen", "Test against", "die Originale", "the originals", "Zahlen oder Pläne", "counts or plans")]
    for i, (x, a, b, c, d, e, f) in enumerate(kaesten):
        s += f'<rect class="{"kastb" if i == 3 else "kast"}" x="{x}" y="26" width="140" height="118" rx="10"/>'
        s += T(a, b, x + 70, 48, "kt") + T(c, d, x + 70, 64, "kt") + T(e, f, x + 70, 132, "kl")
    # Piktogramme
    s += R(40, 76, 80, 40, "kast") + "".join(LN(46, 84 + k * 8, 112 - (k % 2) * 18, 84 + k * 8, "lg") for k in range(4))
    s += R(206, 78, 30, 26, "kast") + LN(240, 91, 262, 91, "ar", 'marker-end="url(#spitze)"') + R(266, 78, 30, 26, "kast") + LN(281, 78, 281, 104, "lb")
    for k in range(3):
        x0 = 352 + k * 34
        s += R(x0, 80, 26, 30, "pr") + R(x0, 80, 26, 30, "wi")
        if k >= 1:
            s += LN(x0, 95, x0 + 26, 95, "wi")
        if k >= 2:
            s += LN(x0 + 13, 95, x0 + 13, 110, "wi")
    s += R(504, 80, 38, 30, "pr") + R(504, 80, 38, 30, "wi") + R(568, 80, 38, 30, "r") + T("?", "?", 555, 101, "kt")
    for x in (150, 310, 470):
        s += LN(x + 2, 85, x + 18, 85, "ar", 'marker-end="url(#spitze)"')
    s += '<path class="ar" d="M560 146 C560 182 240 182 240 150" marker-end="url(#spitze)"/>'
    s += T("Befunde der Prüfung werden zu neuen oder geänderten Regeln", "Findings of the test become new or changed rules", 400, 190, "kl")
    return s


# ------------------------------------------------------------------ 2  Eine Regel: ersetze A durch B (Ice-ray)
def bild_regel():
    s = T("Form A: links", "Shape A: left side", 75, 18, "kt") + T("Form B: rechts", "Shape B: right side", 285, 18, "kt")
    s += PG([(20, 34), (130, 34), (130, 124), (20, 124)], "r")
    s += LN(160, 79, 200, 79, "ar", 'marker-end="url(#spitze)"')
    s += PG([(230, 34), (340, 34), (340, 124), (230, 124)], "pr") + PG([(230, 34), (340, 34), (340, 124), (230, 124)], "wi")
    s += LN(275, 34, 300, 124, "lb", 'style="stroke-width:2.4"')
    s += T("Wo ein Viereck ist …", "Find a quadrilateral …", 75, 146, "kl")
    s += T("… teile es mit einem Stab", "… divide it with a bar", 285, 146, "kl")
    s += T("in zwei Vierecke.", "into two quadrilaterals.", 285, 161, "kl")
    return s


IR = [  # Ice-ray: Felder nach jedem Schritt (Rahmen 0..120 × 0..100)
    [[(0, 0), (120, 0), (120, 100), (0, 100)]],
]
_q1 = [(0, 0), (50, 0), (70, 100), (0, 100)]
_q2 = [(50, 0), (120, 0), (120, 100), (70, 100)]
_t1 = [(0, 0), (25, 0), (0, 40)]
_q3 = [(25, 0), (50, 0), (70, 100), (0, 100), (0, 40)]
_q4 = [(50, 0), (120, 0), (120, 55), (60, 50)]
_q5 = [(60, 50), (120, 55), (120, 100), (70, 100)]
IR_STUFEN = [  # (Felder, hervorgehoben = eben ersetztes Feld, neue Stäbe)
    ([IR[0][0]], [], []),
    ([_q1, _q2], [], [((50, 0), (70, 100))]),
    ([_t1, _q3, _q2], [_t1, _q3], [((0, 40), (25, 0))]),
    ([_t1, _q3, _q4, _q5], [_q4, _q5], [((60, 50), (120, 55))]),
    ([_t1, _q3, _q4, _q5], [], [((0, 75), (64, 70)), ((90, 0), (120, 30)), ((120, 80), (66, 80))]),
]


def bild_iceray(k):
    felder, hl, neu = IR_STUFEN[k]
    ox, oy = 8, 8
    f = lambda p: (ox + p[0], oy + p[1])
    s = ""
    for poly in felder:
        s += PG([f(p) for p in poly], "r" if poly in hl else "pr")
    for poly in felder:
        s += PG([f(p) for p in poly], "wi")
    if k == 4:   # Endstand: alle Stäbe in Tinte
        for a, b in neu:
            s += LN(*f(a), *f(b), "wi")
    for a, b in neu if k < 4 else []:
        s += LN(*f(a), *f(b), "lb", 'style="stroke-width:2.4"')
    return s


# ------------------------------------------------------------------ 3  Palladio: Raumregeln auf dem Raster (schematisch, gleich große Felder)
def raster_plan(ox, oy, raeume, hl=(), cw=22, ch=18, C=5, Rz=3):
    """raeume: Liste von Zellmengen {(i, j)}; j = 0 vorn (unten gezeichnet). hl: Indizes hervorgehoben."""
    zelle_raum = {}
    for k, z in enumerate(raeume):
        for c in z:
            zelle_raum[c] = k
    X = lambda i: ox + i * cw
    Y = lambda j: oy + (Rz - 1 - j) * ch
    s = ""
    for (i, j), k in zelle_raum.items():
        s += R(X(i), Y(j), cw, ch, "b2" if k in hl else "pr")
    for (i, j), k in zelle_raum.items():
        if zelle_raum.get((i + 1, j)) != k:
            s += LN(X(i + 1), Y(j), X(i + 1), Y(j) + ch, "wi")
        if i == 0:
            s += LN(X(0), Y(j), X(0), Y(j) + ch, "wi")
        if zelle_raum.get((i, j + 1)) != k:
            s += LN(X(i), Y(j), X(i + 1), Y(j), "wi")
        if j == 0:
            s += LN(X(i), Y(0) + ch, X(i + 1), Y(0) + ch, "wi")
    s += LN(X(2.5), oy - 5, X(2.5), oy + Rz * ch + 5, "ld")
    return s


ZELLEN = [{(i, j)} for j in range(3) for i in range(5)]


def _ohne(raeume, weg, neu):
    return [r for r in raeume if r not in weg] + neu


S0 = ZELLEN
S13 = _ohne(S0, [{(0, 0)}, {(1, 0)}, {(3, 0)}, {(4, 0)}], [{(0, 0), (1, 0)}, {(3, 0), (4, 0)}])
S12 = _ohne(S13, [{(1, 1)}, {(2, 1)}, {(3, 1)}], [{(1, 1), (2, 1), (3, 1)}])
S18 = _ohne(S12, [{(1, 1), (2, 1), (3, 1)}, {(2, 0)}, {(2, 2)}], [{(1, 1), (2, 1), (3, 1), (2, 0), (2, 2)}])


def idx(raeume, mengen):
    return [raeume.index(m) for m in mengen]


def bild_regelpaar(vor, hl_vor, nach, hl_nach):
    s = raster_plan(8, 12, vor, idx(vor, hl_vor))
    s += LN(126, 39, 146, 39, "ar", 'marker-end="url(#spitze)"')
    s += raster_plan(156, 12, nach, idx(nach, hl_nach))
    s += T("vorher", "before", 63, 90, "kl") + T("nachher", "after", 211, 90, "kl")
    return s


# ------------------------------------------------------------------ 4  Villa Malcontenta Schritt für Schritt (Maße in Fuß, aus dem Generator)
PX, PY0, PS = 62, 90, 1.5
pX = lambda x: PX + x * PS
pY = lambda y: PY0 - y * PS
WAND_X = [-35, -17, -9, 9, 17, 35]          # Wandachsen: Spalten 16 · 6 · 16 · 6 · 16 Fuß, Wände 2 Fuß
WAND_Y = [1, 19, 37, 51]                    # Zeilen 16 · 16 · 12 Fuß (vorn nach hinten)
RAEUME = [(-34, -18, 20, 36), (18, 34, 20, 36), (-34, -18, 38, 50), (-16, -10, 38, 50), (10, 16, 38, 50), (18, 34, 38, 50),
          (-34, -10, 2, 18), (10, 34, 2, 18)]
SAAL = [(-8, 8, 2, 50), (-16, 16, 20, 36)]  # Kreuzsaal (vereinfacht als zwei Rechtecke)
SAEULEN = [(-17, -10.5), (-10.2, -10.5), (-3.4, -10.5), (3.4, -10.5), (10.2, -10.5), (17, -10.5), (-17, -3.7), (17, -3.7)]


def pr_rect(x0, x1, y0, y1, cls, extra=""):
    return R(pX(x0), pY(y1), (x1 - x0) * PS, (y1 - y0) * PS, cls, extra)


def villa_raster(hl_achse=True):
    s = "".join(LN(pX(x), pY(52), pX(x), pY(0), "ld") for x in WAND_X)
    s += "".join(LN(pX(-36), pY(y), pX(36), pY(y), "ld") for y in WAND_Y)
    return s


def villa_raeume(saal_cls="b2"):
    s = "".join(pr_rect(x0, x1, y0, y1, "pr") for x0, x1, y0, y1 in RAEUME)
    s += "".join(pr_rect(x0, x1, y0, y1, saal_cls, 'style="stroke:none"') for x0, x1, y0, y1 in SAAL)
    return s


def villa_mauern(vorsprung=False):
    """Wände als Tintenfläche: Bau 72 × 52 Fuß, Räume ausgespart."""
    s = pr_rect(-36, 36, 0, 52, "fi")
    if vorsprung:
        s += pr_rect(-18, 18, 52, 53, "fi")
    s += "".join(pr_rect(x0, x1, y0, y1, "pr") for x0, x1, y0, y1 in RAEUME + SAAL)
    return s


def villa_portikus(cls="ln"):
    s = pr_rect(-18, 18, -12, 0, cls)
    s += pr_rect(-18, -16, -2.2, 0, "fi") + pr_rect(16, 18, -2.2, 0, "fi")
    return s


def villa_fenster_tueren(hilfslinien=True):
    s = ""
    fen = [(-26, 0), (-13, 0), (13, 0), (26, 0), (-26, 52), (-13, 52), (13, 52), (26, 52)]
    for x, y in fen:   # Fenster vorn und hinten
        s += pr_rect(x - 2, x + 2, y - (0 if y == 0 else 2), y + (2 if y == 0 else 1 if abs(x) < 18 else 0), "fen")
    for y in (10, 28, 44):   # Fenster an den Seiten
        s += pr_rect(-36, -34, y - 2, y + 2, "fen") + pr_rect(34, 36, y - 2, y + 2, "fen")
    if hilfslinien:   # Verbindungslinien gegenüberliegender Fenster: Enfilade
        for y in (10, 28, 44):
            s += LN(pX(-35), pY(y), pX(35), pY(y), "enf")
        for x in (-26, -13, 13, 26):
            s += LN(pX(x), pY(1), pX(x), pY(51), "enf")
    tueren = [(-9, 10, "v"), (9, 10, "v"), (-17, 28, "v"), (17, 28, "v"), (-17, 44, "v"), (-9, 44, "v"), (9, 44, "v"), (17, 44, "v")]
    tueren += [(x, y, "h") for x in (-26, -13, 13, 26) for y in (19, 37)]
    for x, y, o in tueren:   # 16 Türen, wo die Linien Innenwände schneiden
        s += pr_rect(x - 1, x + 1, y - 1.6, y + 1.6, "pr") if o == "v" else pr_rect(x - 1.6, x + 1.6, y - 1, y + 1, "pr")
    s += pr_rect(-2, 2, 0, 2, "pr") + pr_rect(-2, 2, 50, 53, "pr")   # 2 Außentüren auf der Achse
    return s


def villa_saeulen(cls="kn"):
    return "".join(f'<circle class="{cls}" cx="{pX(x):.1f}" cy="{pY(y):.1f}" r="{1.4 * PS:.1f}"/>' for x, y in SAEULEN)


def bild_villa(k):
    if k == 1:
        s = villa_raster()
        s += pr_rect(-9, 9, 1, 19, "r")
        s += LN(pX(0), pY(55), pX(0), pY(-3), "lb", 'stroke-dasharray="4 3"')
        return s
    if k == 2:
        return villa_raster() + pr_rect(-35, 35, 1, 51, "wa", 'style="stroke-width:3"')
    if k == 3:
        return villa_raeume() + "".join(pr_rect(*r, "wi", 'style="stroke-width:.8"') for r in RAEUME) + pr_rect(-36, 36, 0, 52, "wi")
    if k == 4:
        return villa_mauern()
    if k == 5:
        return villa_mauern(True) + villa_portikus("lb") + pr_rect(-18, 18, 52, 53, "lb")
    if k == 6:
        return villa_mauern(True) + villa_portikus() + villa_saeulen("knf")
    if k == 7:
        return villa_mauern(True) + villa_portikus() + villa_saeulen() + villa_fenster_tueren(True)
    return villa_mauern(True) + villa_portikus() + villa_saeulen() + villa_fenster_tueren(False)


VB_VILLA = "0 0 124 112"


# ------------------------------------------------------------------ 5  Alles zählen: 210 → 57 → 7
def bild_zaehlen():
    s = T("Raster 3 × 3", "Grid 3 × 3", 60, 18, "kt")
    for n in range(20):
        x, y = 14 + (n % 5) * 18, 32 + (n // 5) * 18
        s += R(x, y, 13, 13, "bsoft kq" if n < 3 else "kq0", 'rx="2"')
    s += T("20 Pläne", "20 plans", 60, 122, "kl") + T("3 mit Provisos", "3 with provisos", 60, 137, "kl")
    s += T("Raster 5 × 3", "Grid 5 × 3", 276, 18, "kt")
    for n in range(210):
        x, y = 150 + (n % 15) * 17, 32 + (n // 15) * 17
        cls = "fb" if n < 7 else ("bsoft kq" if n < 57 else "kq0")
        s += R(x, y, 12.5, 12.5, cls, 'rx="2"')
    yl = 32 + 14 * 17 + 18
    s += R(150, yl - 10, 12, 12, "kq0", 'rx="2"') + T("210 mögliche Raumaufteilungen", "210 possible room layouts", 168, yl, "kl", "start")
    s += R(150, yl + 8, 12, 12, "bsoft kq", 'rx="2"') + T("57 erfüllen die Provisos", "57 meet the provisos", 168, yl + 18, "kl", "start")
    s += R(150, yl + 26, 12, 12, "fb", 'rx="2"') + T("7 hat Palladio verwendet", "7 were used by Palladio", 168, yl + 36, "kl", "start")
    return s


LESARTEN = [  # (Text de, Text en, Wert, gewählt)
    ("Säle oben, unten gleich breit", "halls equally wide", 210, True),
    ("andere Lesart", "other reading", 215, False),
    ("gegen jeden anderen Raum", "against every other room", 57, True),
    ("andere Lesart 1", "other reading 1", 34, False),
    ("andere Lesart 2", "other reading 2", 108, False),
    ("andere Lesart 3", "other reading 3", 59, False),
]


def bild_lesarten():
    x0, sk, zh, oben = 190, 0.85, 26, 40
    s = T("Regeln 16 und 18: Wie breit ist der Saal?", "Rules 16 and 18: how wide is the hall?", 10, 22, "kt", "start")
    for k, (de, en, w, ok) in enumerate(LESARTEN):
        y = oben + k * zh + (34 if k >= 2 else 0)
        if k == 2:
            s += T("Proviso 2: Mit welchen Räumen wird verglichen?", "Proviso 2: compared with which rooms?", 10, y - 14, "kt", "start")
        s += T(de, en, x0 - 10, y + 12, "kl", "end")
        s += R(x0, y + 2, w * sk, 14, "fb" if ok else "kq0", 'rx="3"')
        ziel = 210 if k < 2 else 57
        s += f'<text class="wz" x="{x0 + max(w, ziel) * sk + 6:.1f}" y="{y + 13}">{w}{" ✓" if ok else ""}</text>'
    for wert, k0, k1 in ((210, 0, 1), (57, 2, 5)):
        xs = x0 + wert * sk
        y0, y1 = oben + k0 * zh + (34 if k0 >= 2 else 0) - 2, oben + k1 * zh + (34 if k1 >= 2 else 0) + 20
        s += LN(xs, y0, xs, y1, "schw")
    s += T("gestrichelt: veröffentlichte Zahl", "dashed: published count", x0, oben + 6 * zh + 46, "kl", "start")
    return s


# ------------------------------------------------------------------ 6  Duarte/Siza: Haus Typ A, Saat 1 (Meter, gespiegelt wie in der Abbildung)
DX, DY0, DS = 16, 144, 11
dX = lambda x: DX + x * DS
dY = lambda y: DY0 - y * DS


def d_rect(x0, y0, x1, y1, cls, extra=""):
    return R(dX(x0), dY(y1), (x1 - x0) * DS, (y1 - y0) * DS, cls, extra)


def d_text(de, en, x, y, rot=False):
    cx, cy = dX(x), dY(y) + 3
    return T(de, en, cx, cy, "nm", extra=f'transform="rotate(-90 {cx:.1f} {cy - 3:.1f})"' if rot else "")


D_LOT = (0, 0, 8, 12)
D_RAEUME = {"li": (0, 6, 4.25, 12), "be": (4.25, 6, 8, 10.35), "ba": (4.25, 10.35, 8, 12), "ki": (0, 0, 2.6, 3.75),
            "ts": (0, 3.75, 1.65, 6)}
D_HOF = [(2.6, 0, 8, 6), (1.65, 3.75, 2.6, 6)]
D_TREPPE = (3.3, 8, 4.25, 11)
# Türen (Mitte, Breite) aus generate(): senkrechte Wand x, waagrechte Wand y
D_TUEREN = [("v", 4.25, 6.5, .8), ("v", 4.25, 11.55, .7), ("h", 3.75, .5, .8), ("h", 6, 3.7, .9), ("v", 2.6, 3.25, .8),
            ("v", 1.65, 4.25, .8), ("h", 10.35, 4.7, .7), ("h", 6, .825, 1.45)]   # Schritt R13–R14, R94–R97: 8 Türen im EG


def d_strasse():
    return LN(dX(-0.6), dY(0) + 5, dX(8.6), dY(0) + 5, "lg") + T("Straße", "Street", dX(4), dY(0) + 15, "kl")


def d_treppe():
    x0, y0, x1, y1 = D_TREPPE
    s = d_rect(x0, y0, x1, y1, "bsoft") + d_rect(x0, y0, x1, y1, "lb", 'style="stroke-width:1"')
    s += "".join(LN(dX(x0), dY(y0 + k * 0.25), dX(x1), dY(y0 + k * 0.25), "lb", 'style="stroke-width:.5"') for k in range(1, 12))
    return s


def bild_duarte(k):
    s = ""
    if k == 1:
        s += d_rect(*D_LOT, "feld") + T("8 × 12 m", "8 × 12 m", dX(4), dY(6.4), "kt")
        s += T("Grundstück", "Plot", dX(4), dY(5.2), "kl")
        return s + d_strasse()
    if k == 2:
        s += d_rect(0, 0, 8, 6, "soft") + d_rect(0, 6, 8, 12, "pr")
        s += LN(dX(0), dY(6), dX(8), dY(6), "lb", 'style="stroke-width:2.2"')
        s += d_text("Innenzone", "Inner zone", 4, 9) + d_text("Außenzone", "Outer zone", 4, 3)
        return s + d_rect(*D_LOT, "wa", 'style="stroke-width:2.6"') + d_strasse()
    if k == 3:
        s += d_rect(0, 6, 4.25, 12, "pr") + d_rect(4.25, 6, 8, 12, "pr") + d_rect(0, 0, 2.6, 6, "pr")
        s += LN(dX(4.25), dY(6), dX(4.25), dY(12), "lb", 'style="stroke-width:2.2"')
        s += LN(dX(2.6), dY(0), dX(2.6), dY(6), "lb", 'style="stroke-width:2.2"') + LN(dX(0), dY(6), dX(8), dY(6), "wi")
        s += d_text("Wohnen", "Living", 2.1, 9) + d_text("Schlafen", "Sleeping", 6.1, 9)
        s += d_text("Service", "Service", 1.3, 3, rot=True) + d_text("Hof", "Yard", 5.3, 3)
        return s + d_rect(*D_LOT, "wa", 'style="stroke-width:2.6"') + d_strasse()
    # k = 4, 5: Räume, Treppe, (Türen, Fenster)
    for f, (x0, y0, x1, y1) in D_RAEUME.items():
        s += d_rect(x0, y0, x1, y1, "pr")
    for f, (x0, y0, x1, y1) in D_RAEUME.items():
        s += d_rect(x0, y0, x1, y1, "wi" if k == 5 else "lbd")
    s += LN(dX(1.65), dY(3.75), dX(2.6), dY(3.75), "wi")
    s += d_treppe()
    s += d_text("Wohnen", "Living", 1.7, 9.2) + d_text("Zimmer", "Bedroom", 6.1, 8.2) + d_text("Bad", "Bath", 6.1, 11.2)
    s += d_text("Küche", "Kitchen", 1.3, 1.9, rot=True) + d_text("Hof", "Yard", 5.3, 3)
    s += d_rect(*D_LOT, "wa", 'style="stroke-width:2.6"')
    if k == 5:
        for o, c, p, w in D_TUEREN:
            if o == "v":
                s += LN(dX(c), dY(p - w / 2), dX(c), dY(p + w / 2), "tu")
            else:
                s += LN(dX(p - w / 2), dY(c), dX(p + w / 2), dY(c), "tu")
    return s + d_strasse()


VB_DUARTE = "0 0 120 162"


# ------------------------------------------------------------------ 7  Gene: jede Regelentscheidung
GENE = [("Hof", "Yard", [("vorn", "front"), ("hinten", "back")], 0),
        ("Teilung", "Division", [("6 m", "6 m"), ("7 m", "7 m")], 0),
        ("Muster", "Pattern", [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D"), ("E", "E"), ("AD2", "AD2")], 0),
        ("Zimmer", "Rooms", [("2", "2"), ("3", "3"), ("4", "4"), ("5", "5")], 1),
        ("Spiegeln", "Mirror", [("ja", "yes"), ("nein", "no")], 0),
        ("Lage", "Position", [("Reihe", "terrace"), ("Ecke", "corner")], 0)]


def bild_gene():
    s = '<rect class="kastb" x="8" y="96" width="70" height="34" rx="8"/>' + T("Saat 1", "Seed 1", 43, 118, "kt")
    knoepfe = ""
    pfad = [(78, 113)]
    for k, (de, en, opts, wahl) in enumerate(GENE):
        x = 108 + k * 92
        knoepfe += T(de, en, x + 36, 20, "kt")
        h = 22
        y0 = 120 - len(opts) * (h + 6) / 2
        for n, (a, b) in enumerate(opts):
            y = y0 + n * (h + 6)
            gew = n == wahl
            knoepfe += f'<rect class="{"chipb" if gew else "chipg"}" x="{x}" y="{y:.1f}" width="72" height="{h}" rx="11"/>'
            knoepfe += T(a, b, x + 36, y + 15, "tx" if gew else "kl")
            if gew:
                pfad.append((x, y + h / 2))
                pfad.append((x + 72, y + h / 2))
    s += '<polyline class="ar" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pfad) + '"/>' + knoepfe
    s += LN(pfad[-1][0], pfad[-1][1], pfad[-1][0] + 18, pfad[-1][1], "ar", 'marker-end="url(#spitze)"')
    s += T("Haus", "House", 676, pfad[-1][1] + 4, "kt", "start")
    s += T("Gleiche Saat, gleiches Haus. Eine andere Saat wählt einen anderen Weg.",
           "Same seed, same house. Another seed picks another path.", 360, 226, "kl")
    return s


def bild_og():
    s = T("viele Vorschläge", "many proposals", 10, 20, "kt", "start")
    teilungen = [[(0.55, "v"), (0.5, "h")], [(0.3, "v"), (0.7, "v")], [(0.45, "v"), (0.5, "hR")], [(0.65, "v"), (0.35, "hL")]]
    bw, bh = 58, 42
    for n, t in enumerate(teilungen):
        x, y = 10 + (n % 2) * (bw + 10), 36 + (n // 2) * (bh + 12)
        s += R(x, y, bw, bh, "pr") + R(x, y, bw, bh, "wi", 'style="fill:none"')
        for a, o in t:
            if o == "v":
                s += LN(x + bw * a, y, x + bw * a, y + bh, "wi")
            elif o == "h":
                s += LN(x, y + bh * a, x + bw, y + bh * a, "wi")
            elif o == "hR":
                s += LN(x + bw * 0.45, y + bh * a, x + bw, y + bh * a, "wi")
            else:
                s += LN(x, y + bh * a, x + bw * 0.65, y + bh * a, "wi")
    s += LN(140, 84, 160, 84, "ar", 'marker-end="url(#spitze)"')
    s += '<rect class="kast" x="164" y="28" width="162" height="116" rx="10"/>'
    s += T("Güte: was ist besser?", "Quality: what is better?", 245, 48, "kt")
    for n, (de, en) in enumerate([("wenig Flur", "little corridor"), ("nicht zu gestreckt", "not too elongated"),
                                  ("Doppelzimmer", "double bedroom"), ("Bad über Bad", "stacked bathrooms")]):
        y = 70 + n * 20
        s += f'<circle class="knf" cx="178" cy="{y - 4}" r="3"/>' + T(de, en, 187, y, "kl", "start")
    s += LN(330, 84, 348, 84, "ar", 'marker-end="url(#spitze)"')
    x, y = 354, 63
    s += R(x, y, bw, bh, "pr") + R(x, y, bw, bh, "kastb") + LN(x + bw * 0.45, y, x + bw * 0.45, y + bh, "wi") + LN(x + bw * 0.45, y + bh / 2, x + bw, y + bh / 2, "wi")
    s += T("der beste", "the best", x + bw / 2, y + bh + 18, "kl") + T("bleibt", "is kept", x + bw / 2, y + bh + 32, "kl")
    return s


GUELTIG = [("2", 80, 79), ("3", 69, 94), ("4", 21, 77), ("5", 1, 64)]


def bild_gueltig():
    x0, sk, oben = 90, 3.0, 40
    s = R(x0, 10, 14, 12, "fb", 'rx="2"') + T("Hof vorn", "front yard", x0 + 20, 20, "kl", "start")
    s += R(x0 + 120, 10, 14, 12, "b2 kqb", 'rx="2"') + T("Hof hinten", "back yard", x0 + 140, 20, "kl", "start")
    for k, (z, v, h) in enumerate(GUELTIG):
        y = oben + k * 44
        s += T(f"{z} Zimmer", f"{z} rooms", x0 - 12, y + 18, "kl", "end")
        s += R(x0, y, max(v * sk, 1.5), 15, "fb", 'rx="3"') + R(x0, y + 18, h * sk, 15, "b2 kqb", 'rx="3"')
        s += f'<text class="wz" x="{x0 + max(v * sk, 1.5) + 6:.1f}" y="{y + 12}">{v} %</text>'
        s += f'<text class="wz" x="{x0 + h * sk + 6:.1f}" y="{y + 30}">{h} %</text>'
    s += LN(x0, oben - 6, x0, oben + 4 * 44 - 4, "null")
    return s


# ------------------------------------------------------------------ 8  Prüfen: Wer erkennt das Programm?
def bild_skala():
    x0, x1, y = 60, 600, 112
    sk = (x1 - x0) / 50
    xv = lambda v: x0 + (v - 50) * sk
    s = LN(x0, y, x1, y, "null")
    for v in range(50, 101, 10):
        s += LN(xv(v), y - 4, xv(v), y + 4, "null") + f'<text class="ax" x="{xv(v):.1f}" y="{y + 20}" text-anchor="middle">{v} %</text>'
    s += f'<circle class="rg" cx="{x0}" cy="{y}" r="9" style="fill-opacity:.4"/>'
    s += T("50 % = reines Raten", "50% = pure guessing", x0 - 4, y + 42, "kl", "start")
    s += T("(halb Originale, halb erzeugt)", "(half originals, half generated)", x0 - 4, y + 57, "kl", "start")
    s += T("100 % = immer erkannt", "100% = always spotted", x1, y + 42, "kl", "end")
    for v, de1, en1, de2, en2, hoch in ((88, "Bild-Prüfer: 88 %", "image tester: 88%", "42 von 48 Tafeln", "42 of 48 sheets", 48),
                                         (98.9, "Merkmals-Prüfer: 98,9 %", "feature tester: 98.9%", "19 Merkmale", "19 features", 92)):
        s += LN(xv(v), y - 6, xv(v), y - hoch, "lb")
        s += f'<circle class="knf" cx="{xv(v):.1f}" cy="{y}" r="5"/>'
        s += T(de1, en1, xv(v) - 8, y - hoch + 8, "kt", "end") + T(de2, en2, xv(v) - 8, y - hoch + 23, "kl", "end")
    return s


def bild_unterschiede():
    s = T("Siza", "Siza", 84, 64, "kt", "end") + T("Generator", "Generator", 84, 140, "kt", "end")
    spalten = [("Bad", "Bathroom"), ("Raumform", "Room shape"), ("Übergang", "Passage"), ("Flur oben", "Upper corridor")]
    for k, (de, en) in enumerate(spalten):
        x = 100 + k * 132
        s += T(de, en, x + 56, 18, "kt")
        for zeile, y in ((0, 30), (1, 106)):
            if k == 0:     # Bad klein gegen groß, in gleichem Raum
                s += R(x, y, 112, 60, "pr") + R(x, y, 112, 60, "wi")
                bw = 28 if zeile == 0 else 52
                s += R(x + 112 - bw, y, bw, 34 if zeile == 0 else 44, "r")
            elif k == 1:   # gestreckt gegen gedrungen, gleiche Fläche
                if zeile == 0:
                    s += R(x, y + 14, 112, 30, "pr") + R(x, y + 14, 112, 30, "wi")
                else:
                    s += R(x + 26, y + 1, 58, 58, "pr") + R(x + 26, y + 1, 58, 58, "wi")
            elif k == 2:   # offener Durchgang gegen Tür
                s += R(x, y, 112, 60, "pr") + R(x, y, 112, 60, "wi")
                if zeile == 0:
                    s += LN(x + 56, y, x + 56, y + 14, "wi") + LN(x + 56, y + 46, x + 56, y + 60, "wi")
                else:
                    s += LN(x + 56, y, x + 56, y + 24, "wi") + LN(x + 56, y + 36, x + 56, y + 60, "wi") + LN(x + 56, y + 24, x + 56, y + 36, "tu")
            else:          # wenig gegen viel Flur
                s += R(x, y, 112, 60, "pr") + R(x, y, 112, 60, "wi")
                if zeile == 0:
                    s += R(x + 48, y + 38, 18, 22, "r")
                else:
                    s += R(x + 48, y, 18, 60, "r") + R(x + 66, y + 22, 46, 14, "r")
    s += T("schematisch: woran sich Siza und Generator am deutlichsten unterscheiden", "schematic: where Siza and the generator differ most clearly", 360, 186, "kl")
    return s


# ------------------------------------------------------------------ 9  Weitere Grammatiken: Symbole und Belegstand
ICO = {
    "iceray": '<svg viewBox="0 0 44 44"><rect class="pr" x="4" y="4" width="36" height="36"/><path class="wi" d="M4 4 H40 V40 H4 Z M18 4 L24 40 M4 18 L18 4 M21 22 L40 24 M30 4 L40 14" style="stroke-width:1.3"/></svg>',
    "mughal": '<svg viewBox="0 0 44 44"><rect class="pr" x="4" y="4" width="36" height="36"/><rect class="wi" x="4" y="4" width="36" height="36" style="stroke-width:1.3"/><path class="lb" d="M22 4 V40 M4 22 H40 M13 4 V22 M4 13 H22"/></svg>',
    "dirksen": '<svg viewBox="0 0 44 44"><rect class="wi" x="12" y="3" width="20" height="38" style="stroke-width:1.3"/>' + "".join(f'<circle class="kng" cx="{16 + i * 6}" cy="{7 + j * 6}" r="1.1"/>' for i in range(3) for j in range(6)) + '</svg>',
    "portman": '<svg viewBox="0 0 44 44">' + "".join(f'<rect class="{"bsoft" if (i in (0, 3) or j in (0, 3)) else "pr"}" x="{7 + i * 8}" y="{7 + j * 8}" width="7" height="7" style="stroke:var(--blue);stroke-width:.8"/>' for i in range(4) for j in range(4) if i in (0, 3) or j in (0, 3)) + '</svg>',
    "atrium": '<svg viewBox="0 0 44 44"><polygon class="r" points="22,12 31,17 31,27 22,32 13,27 13,17"/><path class="wi" d="M22 12 V3 M31 17 L39 12 M31 27 L39 32 M22 32 V41 M13 27 L5 32 M13 17 L5 12" style="stroke-width:2.4"/></svg>',
    "terragni": '<svg viewBox="0 0 44 44"><rect class="wi" x="4" y="9" width="36" height="26" style="stroke-width:1.3"/>' + "".join(f'<circle class="kng" cx="{7 + i * 3.3}" cy="{13 + j * 3.3}" r=".9"/>' for i in range(10) for j in range(6)) + '</svg>',
}

BELEG = [("Ice-ray", 0), ("Mogulgärten|Mughal gardens", 0), ("Dirksen", 1), ("Portm-Ino", 2), ("Atrium-Hotel|Atrium hotel", 2), ("Terragni", 3)]
STUFEN_BELEG = [("aus dem Original", "from the original"), ("offener Volltext", "open full text"),
                ("Regeltexte und Abbildungen", "rule texts and figures"), ("nur Abbildungen", "figures only")]


def bild_beleg():
    oben, zh = 30, 30
    s = ""
    for n, (name, stufe) in enumerate(BELEG):
        y = oben + n * zh
        de, en = (name.split("|") + [name])[:2]
        s += T(de, en, 10, y + 4, "tx", "start")
        for k in range(4):
            voll = k < 4 - stufe
            cls = ("fr" if stufe == 3 else "fb") if voll else "kq0"
            s += R(130 + k * 16, y - 7, 12, 12, cls, 'rx="2"')
        s += T(*STUFEN_BELEG[stufe], 206, y + 4, "kl", "start")
    s += T("vier Kästchen = sicherster Beleg; rot: als Skizze gekennzeichnet", "four boxes = firmest evidence; red: marked as a sketch", 10, oben + len(BELEG) * zh + 10, "kl", "start")
    return s


# ------------------------------------------------------------------ 10  Planung: Mensch, Generator, Prüfer
def bild_rollen():
    s = ""
    kaesten = [(20, 40, "Mensch", "Person", ["Programm, Regelwahl,", "Auswahl, letztes Urteil"], ["programme, choice of rules,", "selection, final judgement"], "kastb"),
               (240, 40, "Generator", "Generator", ["Regeln mit Saat:", "Varianten mit Ableitung"], ["rules with a seed:", "variants with derivation"], "kast"),
               (460, 40, "Prüfer", "Tester", ["Vergleich mit Originalen:", "Zahlen, Korpus"], ["comparison with originals:", "counts, corpus"], "kast")]
    for x, y, a, b, zd, ze, cls in kaesten:
        s += f'<rect class="{cls}" x="{x}" y="{y}" width="190" height="92" rx="10"/>'
        s += T(a, b, x + 95, y + 28, "kt") + T(zd[0], ze[0], x + 95, y + 52, "kl") + T(zd[1], ze[1], x + 95, y + 70, "kl")
    s += LN(212, 86, 236, 86, "ar", 'marker-end="url(#spitze)"') + LN(432, 86, 456, 86, "ar", 'marker-end="url(#spitze)"')
    s += '<path class="ar" d="M555 134 C555 186 115 186 115 138" marker-end="url(#spitze)"/>'
    s += T("Befunde werden von Hand zu Regeln", "findings are turned into rules by hand", 335, 194, "kl")
    return s


# ------------------------------------------------------------------ Seite
CSS_EXTRA = """
.fen{fill:var(--bg);stroke:var(--blue);stroke-width:.9}
.enf{stroke:var(--blue);stroke-width:.6;stroke-dasharray:2 2;fill:none}
.lbd{fill:none;stroke:var(--blue);stroke-width:1.4}
.kq0{fill:none;stroke:var(--grey);stroke-width:1}
.kq{stroke:var(--blue);stroke-width:1}
.kqb{stroke:var(--blue);stroke-width:1}
.schw{stroke:var(--ink);stroke-width:1.3;stroke-dasharray:4 3}
.chipb{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.6}
.chipg{fill:none;stroke:var(--grey);stroke-width:1}
.film4 + .film4{margin-top:10px}
.tafel.foto img{max-height:400px;object-fit:cover;object-position:top}
.foto3 .tafel.foto img{max-height:300px}
:is(.film,.film4,.paar3,.paar2,.grid,.wrap > figure) + p,:is(.film,.film4,.paar3,.paar2,.grid,.wrap > figure) + p + p{margin-top:16px}
.foto3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}
@media(max-width:900px){.foto3{grid-template-columns:minmax(0,1fr)}}
"""

ICE_TEXT = [("Ein Feld", "One field", "Ein Rahmen, noch ungeteilt.", "A frame, not yet divided."),
            ("Erster Stab", "First bar", "Das Viereck wird zu zwei Vierecken.", "The quadrilateral becomes two quadrilaterals."),
            ("Links geteilt", "Divided on the left", "Ein Viereck wird zu Dreieck und Fünfeck.", "A quadrilateral becomes a triangle and a pentagon."),
            ("Rechts geteilt", "Divided on the right", "Der Stab endet auf einem anderen Stab.", "The bar ends on another bar."),
            ("Gitter", "Lattice", "Und so weiter, bis die Felder zu klein werden.", "And so on, until the fields become too small.")]

VILLA_TEXT = [
    ("Raster", "Grid", "Erst ein Rechteck auf der Achse, dann Spalten links und rechts (gespiegelt), dann Zeilen.",
     "First a rectangle on the axis, then columns left and right (mirrored), then rows."),
    ("Außenwand", "Exterior wall", "Die Wand umschließt das Raster: 72 × 52 Fuß, 2 Fuß stark.",
     "The wall encloses the grid: 72 × 52 feet, 2 feet thick."),
    ("Raumaufteilung", "Room layout", "Die Regeln 13, 12 und 18 (oben) ergeben den kreuzförmigen Saal.",
     "Rules 13, 12 and 18 (above) produce the cross-shaped hall."),
    ("Innenwände", "Interior walls", "Wände trennen die Räume. Sie dürfen sich für bessere Proportionen verschieben; hier ist das nicht nötig.",
     "Walls separate the rooms. They may shift for better proportions; here that is not needed."),
    ("Haupteingänge", "Main entrances", "Vorn ein Portikus (eine Vorhalle mit Säulen), 36 Fuß breit; hinten springt die Wand ein Stück vor.",
     "A portico (a porch carried by columns) at the front, 36 feet wide; at the back the wall projects a little."),
    ("Säulen", "Columns", "Acht Säulen tragen den Portikus.", "Eight columns carry the portico."),
    ("Fenster und Türen", "Windows and doors", "14 Fenster; wo die Linien zwischen gegenüberliegenden Fenstern Wände kreuzen, kommen 16 Türen hin, dazu zwei Außentüren auf der Achse.",
     "14 windows; where the lines between opposite windows cross walls, 16 doors are placed, plus two outer doors on the axis."),
    ("Abschluss", "Completion", "Hilfslinien weg, jede Rasterlinie hat ein Stück Wand behalten: fertig.",
     "Guide lines removed, every grid line has kept a piece of wall: done."),
]

DUARTE_TEXT = [
    ("Grundstück (R0)", "Plot (R0)", "Eine Parzelle von 8 × 12 m, die Straße unten.", "A plot of 8 × 12 m, the street at the bottom."),
    ("Zwei Zonen (R1–R5)", "Two zones (R1–R5)", "Wände ringsum; eine Teilung 6 m hinter der Straße.", "Walls all round; a division 6 m behind the street."),
    ("Vier Zonen (R9, R10)", "Four zones (R9, R10)", "Hinten Wohnen und Schlafen, vorn Service und Hof.", "At the back living and sleeping, at the front service and yard."),
    ("Räume (R16–R57)", "Rooms (R16–R57)", "Treppe an die Trennwand, Zonen in Räume geteilt.", "Stair against the dividing wall, zones split into rooms."),
    ("Türen (R94–R97)", "Doors (R94–R97)", "Eingang vom Hof, Türen und ein offener Durchgang (blau).", "Entrance from the yard, doors and an open passage (blue)."),
]

ice_film = "".join(film_tafel(bild_iceray(k), "0 0 136 116", k + 1, *ICE_TEXT[k][:2], *ICE_TEXT[k][2:]) for k in range(5))
villa_film = ('<div class="film4">' + "".join(film_tafel(bild_villa(k), VB_VILLA, k, *VILLA_TEXT[k - 1][:2], *VILLA_TEXT[k - 1][2:]) for k in range(1, 5)) + "</div>"
              + '<div class="film4">' + "".join(film_tafel(bild_villa(k), VB_VILLA, k, *VILLA_TEXT[k - 1][:2], *VILLA_TEXT[k - 1][2:]) for k in range(5, 9)) + "</div>")
duarte_film = "".join(film_tafel(bild_duarte(k), VB_DUARTE, k, *DUARTE_TEXT[k - 1][:2], *DUARTE_TEXT[k - 1][2:]) for k in range(1, 6))

regelpaare = "".join([
    tafel(svg(bild_regelpaar(S0, [{(0, 0)}, {(1, 0)}, {(3, 0)}, {(4, 0)}], S13, [{(0, 0), (1, 0)}, {(3, 0), (4, 0)}]), "0 0 274 96", "Regel 13"),
          "Regel 13", "Rule 13", "Zwei Räume nebeneinander werden einer, gespiegelt auf beiden Seiten der Achse.",
          "Two rooms side by side become one, mirrored on both sides of the axis."),
    tafel(svg(bild_regelpaar(S13, [{(1, 1)}, {(2, 1)}, {(3, 1)}], S12, [{(1, 1), (2, 1), (3, 1)}]), "0 0 274 96", "Regel 12"),
          "Regel 12", "Rule 12", "Drei Räume einer Reihe werden über die Achse hinweg zu einem.",
          "Three rooms in a row become one across the axis."),
    tafel(svg(bild_regelpaar(S12, [{(1, 1), (2, 1), (3, 1)}, {(2, 0)}, {(2, 2)}], S18, [{(1, 1), (2, 1), (3, 1), (2, 0), (2, 2)}]), "0 0 274 96", "Regel 18"),
          "Regel 18", "Rule 18", "Der breite Raum und die schmaleren Räume vor und hinter ihm werden zum kreuzförmigen Saal. Danach ist Schluss.",
          "The wide room and the narrower rooms in front of and behind it become a cross-shaped hall. After that, no more room rules."),
])

GRAMMATIKEN = [
    ("iceray", "Ice-ray", "Ice-ray", "Chinesische Fenstergitter (Stiny 1977): Felder werden in Drei-, Vier- und Fünfecke geteilt.",
     "Chinese window lattices (Stiny 1977): fields are divided into triangles, quadrilaterals and pentagons.",
     [("300 Gitter geprüft", "300 lattices tested")]),
    ("mughal", "Mogulgärten", "Mughal gardens", "Gärten der Mogulzeit (Stiny &amp; Mitchell 1980): immer wieder geteilt, mit Kanälen und Rabatten (Beetstreifen).",
     "Gardens of the Mughal era (Stiny &amp; Mitchell 1980): divided again and again, with channels and flower borders.",
     [("400 Gärten geprüft", "400 gardens tested")]),
    ("dirksen", "Dirksen", "Dirksen", "Mies van der Rohes Gerichtsgebäude in Chicago (Park &amp; Economou 2019).",
     "Mies van der Rohe's courthouse in Chicago (Park &amp; Economou 2019).",
     [("„wie gebaut“: Raster 24 × 78", "“as built”: grid 24 × 78"), ("560 Varianten", "560 variants")]),
    ("portman", "Portm-Ino", "Portm-Ino", "John Portmans Haus Entelechy I (Ligler 2020): Hohlsäulen aus Paneelen.",
     "John Portman's house Entelechy I (Ligler 2020): hollow columns made of panels.",
     [("30 Klassen nachgerechnet", "30 classes recomputed")]),
    ("atrium", "Atrium-Hotel", "Atrium hotel", "Portmans Atrium-Hotels (Ligler &amp; Economou 2019): ein Flügel an jeder Kante des Atriums.",
     "Portman's atrium hotels (Ligler &amp; Economou 2019): one wing on each edge of the atrium.", []),
    ("terragni", "Terragni", "Terragni", "Danteum und weitere Entwürfe (Dortdivanlioglu &amp; Economou 2017), nur nach den Abbildungen.",
     "The Danteum and other designs (Dortdivanlioglu &amp; Economou 2017), from the figures only.",
     [("Skizze", "sketch")]),
]


def karte_g(key, t_de, t_en, p_de, p_en, chips):
    ch = "".join(f'<span class="chip">{L(a, b)}</span>' for a, b in chips)
    return karte(t_de, t_en, p_de, p_en, ICO[key], f'<div class="chips">{ch}</div>' if ch else "")


karten = "".join(karte_g(*g) for g in GRAMMATIKEN)

# ------------------------------------------------------------------ Abschnitte
A = []
A.append(abschnitt("idee", "Ein Baustil als Regelwerk", "An architectural style as a set of rules", f"""
  {P("Eine <b>Formgrammatik</b> (englisch shape grammar) beschreibt einen Entwurfsstil als Satz von Regeln. Jede Regel sagt: Wo diese Form vorkommt, darf sie durch jene Form ersetzt werden. Man beginnt mit einer Anfangsform und wendet Regel um Regel an, bis ein Entwurf fertig ist.",
         "A <b>shape grammar</b> describes a design style as a set of rules. Each rule says: wherever this shape occurs, it may be replaced by that shape. You begin with an initial shape and apply rule after rule until a design is finished.")}
      {P("George Stiny und James Gips haben das Verfahren 1972 eingeführt. Seitdem sind Grammatiken für Villen, Gärten, Fenstergitter, Wohnhäuser und Hotels veröffentlicht worden. Das Schöne daran: Jeder erzeugte Entwurf trägt seine <b>Ableitung</b> mit sich, also die Liste der Regeln, die ihn hervorgebracht haben. Man sieht, welche Regel was gemacht hat.",
         "George Stiny and James Gips introduced the method in 1972. Since then, grammars have been published for villas, gardens, window lattices, houses and hotels. The nice thing is that every generated design carries its <b>derivation</b> with it, that is, the list of rules that produced it. You can see which rule did what.")}
      {P("Wir haben veröffentlichte Grammatiken als Generatoren im Browser nachgebaut, also als Programme, die nach den Regeln neue Entwürfe erzeugen, und gefragt: Lässt sich die Handschrift eines Architekten so fassen? Und halten die erzeugten Entwürfe einen Vergleich mit den Originalen aus?",
         "We rebuilt published grammars as generators in the browser, that is, programs that create new designs by following the rules, and asked: can an architect's signature be captured this way? And do the generated designs stand up to a comparison with the originals?")}
  <figure class="tafel diag" style="margin-top:18px">{svg(bild_ablauf(), "0 0 640 200", "Ablauf", 640)}</figure>
  {P("Zwei Grammatiken stehen im Mittelpunkt, weil ihre Regeln vollständig vorliegen und es etwas zum Vergleichen gibt: die <b>Palladio-Grammatik</b> von Stiny und Mitchell (1978), zu der alle möglichen Raumaufteilungen gezählt wurden, und <b>José Duartes Grammatik für Álvaro Sizas Hofhäuser</b> in Malagueira, zu der es gebaute Varianten gibt. Sechs weitere Grammatiken laufen im selben Gerüst.",
     "Two grammars are at the centre because their rules are fully available and there is something to compare with: the <b>Palladian grammar</b> by Stiny and Mitchell (1978), for which all possible room layouts were counted, and <b>José Duarte's grammar for Álvaro Siza's courtyard houses</b> in Malagueira, for which built variants exist. Six further grammars run in the same framework.")}
"""))

A.append(abschnitt("regel", "Eine Regel: ersetze Form A durch Form B", "A rule: replace shape A by shape B", f"""
  <div class="zwei">
    <div>
      {P("Eine Regel hat zwei Seiten. Links steht eine Form, die gesucht wird. Rechts steht, was an ihre Stelle tritt. Findet der Generator die linke Form irgendwo in der Zeichnung, darf er sie durch die rechte ersetzen.",
         "A rule has two sides. On the left is a shape that is searched for. On the right is what takes its place. If the generator finds the left shape anywhere in the drawing, it may replace it with the right one.")}
      {P("Das einfachste Beispiel in der Studie sind <b>chinesische Fenstergitter</b>, die George Stiny 1977 als Grammatik beschrieben hat („Ice-ray“, Eisgitter). Ihre Regeln teilen ein Feld mit einem geraden Stab in zwei Felder: ein Dreieck in Dreieck und Viereck, ein Viereck in zwei Vierecke oder in Dreieck und Fünfeck, ein Fünfeck in Viereck und Fünfeck.",
         "The simplest example in the study is <b>Chinese window lattices</b>, which George Stiny described as a grammar in 1977 (“ice-ray”). Its rules divide a field into two fields with a straight bar: a triangle into a triangle and a quadrilateral, a quadrilateral into two quadrilaterals or into a triangle and a pentagon, a pentagon into a quadrilateral and a pentagon.")}
      {P("Dazu kommen Bedingungen: Ein Stab endet immer auf einer Kante, nie in einer Ecke, kein Stab kreuzt einen anderen, und zu kleine Felder werden nicht mehr geteilt.",
         "On top of this come constraints: a bar always ends on an edge, never at a corner, no bar crosses another, and fields that are too small are not divided any further.")}
    </div>
    {tafel(svg(bild_regel(), "0 0 360 170", "Regel"), "Links suchen, rechts einsetzen", "Search left, insert right",
           "Die blaue Fläche ist die gesuchte Form, der blaue Stab das Neue. Diese Regel verbindet zwei gegenüberliegende Kanten.", "The blue area is the shape searched for, the blue bar is what is new. This rule connects two opposite edges.")}
  </div>
  <div class="film">{ice_film}</div>
  {P("Der Zufall entscheidet, welches Feld als nächstes geteilt wird und wo der Stab liegt. Der Generator rechnet aber mit einer <b>Saat</b>, einem Startwert für den Zufallsgenerator: Gleiche Saat, gleiches Gitter. So lässt sich jeder Entwurf wiederholen. Wir haben 300 erzeugte Gitter geprüft: nur erlaubte Vielecke, kein Stab kreuzt, die Felder schließen lückenlos aneinander und sind nirgends nach innen geknickt.",
     "Chance decides which field is divided next and where the bar lies. But the generator computes with a <b>seed</b>, a starting value for the random number generator: same seed, same lattice. So every design can be repeated. We tested 300 generated lattices: only allowed polygons, no bar crosses, the fields fit together without gaps and nowhere bend inwards.", "klein")}
"""))

A.append(abschnitt("palladio-regeln", "Palladio: aus Rasterfeldern werden Räume", "Palladio: grid cells become rooms", f"""
  {P("Andrea Palladio hat 1570 seine Villen in den „Vier Büchern zur Architektur“ veröffentlicht. George Stiny und William J. Mitchell haben deren Grundrisse 1978 als Grammatik mit 72 Regeln in acht Stufen beschrieben. Das Herzstück ist die <b>Raumaufteilung</b>: Am Anfang ist jedes Feld eines symmetrischen Rasters ein eigener Raum. Regeln legen dann benachbarte Räume zusammen, immer spiegelbildlich zur Mittelachse.",
     "Andrea Palladio published his villas in 1570 in the “Four Books of Architecture”. In 1978 George Stiny and William J. Mitchell described their plans as a grammar with 72 rules in eight stages. Its core is the <b>room layout</b>: at the start, every cell of a symmetrical grid is a room of its own. Rules then merge neighbouring rooms, always mirror-symmetrically about the central axis.")}
  {P("Drei Regeln genügen für die Raumaufteilung der Villa Foscari, genannt Malcontenta. Blau ist jeweils, was die Regel sucht und was sie daraus macht:",
     "Three rules are enough to produce the room layout of the Villa Foscari, known as La Malcontenta. Blue marks what each rule looks for and what it turns it into:")}
  <div class="paar3">{regelpaare}</div>
  {P("Schematisch gezeichnet, alle Felder gleich groß; vorn ist unten, die gestrichelte Linie ist die Achse. Sobald ein I-, T- oder kreuzförmiger Saal entstanden ist (Regeln 16 bis 18), ist die Raumaufteilung fertig.",
     "Drawn schematically with all cells the same size; the front is at the bottom, the dashed line is the axis. As soon as an I-, T- or cross-shaped hall has been created (rules 16 to 18), the room layout is finished.", "klein")}
"""))

A.append(abschnitt("villa", "Eine Villa entsteht, Schritt für Schritt", "A villa takes shape, step by step", f"""
  {P("Die acht Stufen der Grammatik, wie sie unser Generator für die Malcontenta durchläuft. Die Maße in Vicentiner Fuß (ein altes Längenmaß aus Vicenza, rund 36 cm) hat die Grammatik offen gelassen; für die Malcontenta haben wir sie nach Wittkower angenähert, für andere Villen sucht der Generator sie selbst (Abschnitt „Grenzen“).",
     "The eight stages of the grammar as our generator runs through them for La Malcontenta. The grammar leaves the dimensions in Vicentine feet (an old unit of length from Vicenza, about 36 cm) open; for La Malcontenta we approximated them after Wittkower, for other villas the generator searches for them itself (section “Limits”).")}
  {villa_film}
  {P("In der App lässt sich die Ableitung mit einem Schieber vor- und zurückspulen; zu jedem Schritt steht die Regelnummer aus dem Aufsatz dabei, etwa „Regel 35: Portikus vor der Fassade“. So kann jeder nachprüfen, ob der Generator die Grammatik richtig liest. Vorderansicht und 3D-Modell in der App sind Ergänzungen von uns, nicht Teil der Grammatik.",
     "In the app the derivation can be wound forwards and backwards with a slider; each step shows the rule number from the paper, for example “rule 35: portico in front of the façade”. This way anyone can check whether the generator reads the grammar correctly. The front elevation and 3D model in the app are our additions, not part of the grammar.", "klein")}
"""))

A.append(abschnitt("zaehlen", "Prüfung 1: Stimmen die Zahlen?", "Test 1: do the numbers match?", f"""
  <div class="zwei">
    <div>
      {P("Wie prüft man, ob eine nachgebaute Grammatik richtig arbeitet? Bei Palladio gibt es einen strengen Prüfstein. Stiny und Mitchell haben 1978 <b>alle</b> Raumaufteilungen gezählt, die ihre Regeln zulassen: 20 auf einem Raster von 3 × 3 Feldern, 210 auf 5 × 3. Stiny und Gips haben zwei Zusatzbedingungen (Provisos) formuliert, die 3 bzw. 57 davon übrig lassen.",
     "How do you check whether a rebuilt grammar works correctly? For Palladio there is a strict touchstone. In 1978 Stiny and Mitchell counted <b>all</b> room layouts their rules allow: 20 on a grid of 3 × 3 cells, 210 on 5 × 3. Stiny and Gips formulated two additional conditions (provisos) that leave 3 and 57 of them.")}
      {P("Unser Generator zählt ebenfalls alle Möglichkeiten auf, Regel für Regel, und kommt auf genau dieselben Zahlen. Er stimmt also bei diesen geprüften Anzahlen mit der Veröffentlichung überein. Das spricht für unsere Lesart der Regeln, beweist aber nicht, dass jede Einzelheit übereinstimmt.",
     "Our generator also enumerates every possibility, rule by rule, and arrives at exactly the same numbers. So it matches the published counts in these tests. This supports our reading of the rules, but it does not prove that every detail matches.")}
      {lehre("Was sind die Provisos?", "What are the provisos?",
             "Erstens: Kein Raum reicht von einer Seitenwand zur anderen, und nur der Raum auf der Achse reicht von vorn nach hinten. Zweitens: Die äußeren Räume auf der Achse sind mindestens so groß wie jeder andere Raum (gezählt in Rasterfeldern).",
             "First: no room reaches from one side wall to the other, and only the room on the axis reaches from front to back. Second: the outer rooms on the axis are at least as large as any other room (counted in grid cells).")}
    </div>
    {tafel(svg(bild_zaehlen(), "0 0 420 338", "Zählung"), "Erlaubte Raumaufteilungen, alle gezählt", "Permitted room layouts, all counted",
           "Jedes Kästchen ist eine Raumaufteilung, die die Regeln zulassen. Nach den Provisos bleiben auf 3 × 3 Feldern 3 von 20 übrig, auf 5 × 3 Feldern 57 von 210.", "Each box is a room layout the rules allow. The provisos leave 3 of 20 on the 3 × 3 grid and 57 of 210 on the 5 × 3 grid.")}
  </div>
  <h3 style="margin-top:28px">{L("Mehrdeutige Regeln: die Zahlen entscheiden", "Ambiguous rules: the numbers decide")}</h3>
  {P("Die Regeln sind an vier Stellen mehrdeutig. Statt nach Gefühl zu entscheiden, haben wir jede Lesart durchgerechnet und die genommen, die die veröffentlichten Zahlen trifft. Ein Beispiel: Sind die Säle der Regeln 16 und 18 oben und unten verschieden breit, entstehen 215 statt 210 Pläne. Andere Lesarten der zweiten Zusatzbedingung ergeben 34, 108 oder 59 statt 57 Pläne.",
     "The rules are ambiguous in four places. Instead of deciding by feel, we computed every reading and took the one that matches the published numbers. One example: if the halls of rules 16 and 18 have different widths above and below, 215 instead of 210 plans result. Other readings of the second proviso give 34, 108 or 59 instead of 57 plans.")}
  <div class="paar2">
    {tafel(svg(bild_lesarten(), "0 0 430 252", "Lesarten"), "Die Lesart, die trifft", "The reading that matches",
           "Blau die gewählte Lesart, grau die anderen. Nur die blauen treffen die veröffentlichte Zahl.",
           "Blue is the chosen reading, grey the others. Only the blue ones match the published count.")}
    {bild2("fg_palladio_katalog", "Katalog der Raumaufteilungen", "Catalogue of room layouts",
           "Katalog in der App", "Catalogue in the app", "Die 57 Raumaufteilungen auf 5 × 3, die die Provisos erfüllen, geordnet nach einem Maß von Stiny &amp; Gips; ★ = von Palladio verwendet.",
           "The 57 room layouts on 5 × 3 that meet the provisos, ordered by a measure from Stiny &amp; Gips; ★ = used by Palladio.")}
  </div>
  <div class="zahlen">
    {zahl("0", "Abweichungen von den veröffentlichten Zahlen 20, 3, 210 und 57 (nachgerechnet am 8.12.2026)", "deviations from the published counts 20, 3, 210 and 57 (recomputed on 8 Dec 2026)")}
    {zahl(L("3.000", "3,000"), "erzeugte Villen geprüft; keine verletzt eine der sechs Prüfregeln, etwa Symmetrie, alle Räume erreichbar, keine Säule in einer Wand", "generated villas tested; none breaks any of the six test rules, such as symmetry, all rooms reachable, no column inside a wall")}
    {zahl("82 %", "der rechteckigen Räume in Palladios Proportionen, etwa 1:1, 2:3 oder 1:2", "of rectangular rooms in Palladio's proportions, such as 1:1, 2:3 or 1:2")}
    {zahl(L("7 von 210", "7 of 210"), "Raumaufteilungen auf 5 × 3 hat Palladio selbst verwendet", "room layouts on 5 × 3 were used by Palladio himself")}
  </div>
"""))

A.append(abschnitt("siza", "Siza: Hofhäuser in Malagueira", "Siza: courtyard houses in Malagueira", f"""
  <div class="zwei">
    <div>
      {P("Álvaro Siza plant seit 1977 die Siedlung Malagueira in Évora (Portugal) mit rund 1.200 Wohnungen, als Hofhäuser auf Parzellen von 8 × 12 m. Von 1977 bis 1996 entstanden 35 Hausentwürfe mit einem bis fünf Zimmern.",
         "Since 1977 Álvaro Siza has been planning the Malagueira estate in Évora (Portugal) with around 1,200 dwellings, as courtyard houses on plots of 8 × 12 m. Between 1977 and 1996, 35 house designs with one to five rooms were created.")}
      {P("José P. Duarte hat daraus in seiner Doktorarbeit (MIT, 2001) eine Grammatik mit 164 Regeln gemacht. Sein Ziel: Häuser nach dem Wunsch einer Familie anpassen, aber in Sizas Sprache. Sein Test war bemerkenswert: Siza erkannte ein mit der Grammatik erzeugtes Haus zwischen seinen eigenen Entwürfen nicht als fremd.",
         "José P. Duarte turned this into a grammar with 164 rules in his doctoral thesis (MIT, 2001). His aim: to adapt houses to a family's wishes, but in Siza's language. His test was remarkable: Siza did not recognise a house generated with the grammar as foreign among his own designs.")}
      {lehre("Anders als bei Palladio", "Unlike Palladio",
           "Hier geht es nicht um Rasterfelder, sondern um Rechtecke in Metern. Regeln teilen das Grundstück in Zonen und die Zonen in Räume. Die Regelnummern R0 bis R164 folgen Duarte; R0 legt das Grundstück an.",
           "Here it is not about grid cells but about rectangles in metres. Rules divide the plot into zones and the zones into rooms. The rule numbers R0 to R164 follow Duarte; R0 sets out the plot.")}
    </div>
    {bild2("fg_duarte", "Bildschirmfoto der App, Tab Duarte/Siza", "Screenshot of the app, Duarte/Siza tab",
           "Tab Duarte/Siza", "Duarte/Siza tab",
           "Ein erzeugtes Hofhaus: Erdgeschoss, Obergeschoss, Straßenansicht, 3D-Modell, darunter die Ableitung Regel für Regel.",
           "A generated courtyard house: ground floor, upper floor, street view, 3D model, below it the derivation rule by rule.")}
  </div>
  <div class="film">{duarte_film}</div>
  {P("Das Erdgeschoss des Hauses aus der Abbildung, wie unser Generator es ableitet (drei Zimmer, Hof vorn, Saat 1). Danach folgen Obergeschoss, Öffnungen zur Straße, Kamine und Dach, insgesamt 18 Schritte.",
     "The ground floor of the house in the picture, as our generator derives it (three rooms, front yard, seed 1). Then follow the upper floor, openings to the street, chimneys and roof, 18 steps in all.", "klein")}
"""))

A.append(abschnitt("gene", "Regeln als Gene, Lücken durch Ausprobieren", "Rules as genes, gaps filled by trying", f"""
  {P("Fast jede Regel lässt eine Wahl: Hof vorn oder hinten? Teilung bei 6 oder 7 m? Welches von Sizas Mustern? Jede solche Entscheidung ist bei uns ein <b>Gen</b>. Die Saat legt alle Gene fest und damit das ganze Haus.",
     "Almost every rule leaves a choice: yard at the front or the back? Division at 6 or 7 m? Which of Siza's patterns? In our generator each such decision is a <b>gene</b>. The seed fixes all genes and thus the whole house.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_gene(), "0 0 720 236", "Gene", 720)}
    <figcaption>{L("<b>Ein Weg durch die Entscheidungen</b>Der blaue Weg ergibt das Haus aus dem Filmstreifen. Es gibt weitere Gene, etwa Zonenbreiten.", "<b>One path through the decisions</b>The blue path gives the house from the film strip. There are further genes, such as zone widths.")}</figcaption></figure>
  <div class="paar2">
    <div>
      {P("<b>Bedingungen</b> verwerfen Häuser, die nicht taugen: zu kleine Räume, kein Zugang, kein Licht, falsche Zimmerzahl. Wie viele Häuser durchkommen, hängt stark vom Typ ab. Häuser mit fünf Zimmern und Hof vorn gelingen fast nie (4 von 400).",
         "<b>Constraints</b> reject houses that are not fit for use: rooms too small, no access, no light, wrong number of rooms. How many houses get through depends strongly on the type. Houses with five rooms and a front yard almost never succeed (4 in 400).")}
      {tafel(svg(bild_gueltig(), "0 0 420 216", "Gültige Häuser"), "Gültige Häuser je 400 Saaten", "Valid houses per 400 seeds",
             "Strenges Regelwerk, nachgerechnet am 8.12.2026 mit dem aktuellen Generator.", "Strict rule set, recomputed on 8 Dec 2026 with the current generator.")}
    </div>
    <div>
      {P("Duartes Regeln für das <b>Obergeschoss</b> ließen sich für uns schwer in ein Programm fassen. Dort verwenden wir deshalb ein anderes Verfahren: Der Generator erzeugt bis zu zwölf gültige Vorschläge und gibt jedem Punkte, die <b>Güte</b>. Abzüge gibt es für Flurfläche und für Zimmer oder Bäder, die mehr als doppelt so lang wie breit sind; Pluspunkte für ein Doppelzimmer (ab 10,5 m²) und ein Bad über dem Bad. Er behält den Vorschlag mit der höchsten Güte. Erzeugen und Prüfen statt Einzelregeln.",
         "We found Duarte's rules for the <b>upper floor</b> hard to turn into a program, so we use a different method there: the generator produces up to twelve valid proposals and gives each one points, the <b>quality score</b>. Points are deducted for corridor area and for bedrooms or bathrooms more than twice as long as they are wide; points are added for a double bedroom (from 10.5 m²) and for a bathroom above the one below. It keeps the proposal with the highest score. Generate and test instead of single rules.")}
      {tafel(svg(bild_og(), "0 0 420 152", "Obergeschoss"), "Obergeschoss durch Erzeugen und Prüfen", "Upper floor by generate and test",
             "Schematisch: Die Güte bevorzugt wenig Flur, nicht zu gestreckte Zimmer und Bäder, ein Doppelzimmer und ein Bad über dem Bad.",
             "Schematic: the quality score prefers little corridor, bedrooms and bathrooms that are not too elongated, a double bedroom and stacked bathrooms.")}
    </div>
  </div>
  {P("Die App legt einen <b>Vorrat</b> an: 70 gültige Häuser, geordnet nach Stilnähe, davon 24 möglichst verschiedene. Wie viele verschiedene Häuser die Grammatik insgesamt kann, haben wir geschätzt:",
     "The app builds a <b>pool</b>: 70 valid houses, ordered by closeness to the style, of which 24 are as different as possible. We estimated how many different houses the grammar can produce in total:", )}
  <div class="zahlen">
    {zahl("164", "Regeln in Duartes Grammatik", "rules in Duarte's grammar")}
    {zahl("70", "gültige Häuser im Vorrat der App, 24 davon möglichst verschieden", "valid houses in the app's pool, 24 of them as different as possible")}
    {zahl(L("16.000", "16,000"), "sichtbar verschiedene Grundrisse, hochgerechnet: 20.000 Saaten ergaben 10.324 gültige Häuser mit 4.861 verschiedenen Grundrissen (Spiegelungen nicht gezählt); das Schätzverfahren Chao1 rechnet daraus rund 15.980 insgesamt (8.12.2026)", "visibly different floor plans, extrapolated: 20,000 seeds gave 10,324 valid houses with 4,861 different floor plans (mirror images not counted); the Chao1 estimator projects about 15,980 in total (8 Dec 2026)")}
  </div>
"""))

A.append(abschnitt("pruefen", "Prüfung 2: Sieht man den Unterschied?", "Test 2: can you tell the difference?", f"""
  {P("Bei Siza gibt es keine Zählung, aber gebaute Häuser. Als Maßstab haben wir <b>72 Grundrisse</b> (38 Erdgeschosse, 34 Obergeschosse) von 38 Varianten aus Duartes Doktorarbeit digitalisiert (12 Grundtypen in Fassungen mit verschiedener Zimmerzahl; zwei Grundtypen stammen von Sizas Mitarbeiter Nuno Lopes), im selben Format wie der Generator. Diese Daten stammen aus Sizas Plänen und bleiben deshalb bei uns. Zwei Prüfer sollen dann Originale und erzeugte Häuser auseinanderhalten.",
     "For Siza there is no count, but there are built houses. As a yardstick we digitised <b>72 floor plans</b> (38 ground floors, 34 upper floors) of 38 variants from Duarte's thesis (12 basic types in versions with different numbers of rooms; two of the basic types are by Siza's collaborator Nuno Lopes), in the same format as the generator. These data come from Siza's plans and therefore stay with us. Two testers then try to tell originals and generated houses apart.")}
  <div class="grid">
    {karte("Merkmals-Prüfer", "Feature tester", "Misst 19 Merkmale, etwa Größe des Bades, Form der Räume, Anteil des Flurs im Obergeschoss, und lernt daraus, Siza vom Generator zu trennen. Verglichen werden je 38 Originale und erzeugte Häuser gleicher Zimmerzahl und Hoflage; geprüft wird immer an Häusern, die beim Lernen nicht dabei waren (fünffache Kreuzvalidierung).",
           "Measures 19 features, such as bathroom size, room shape and the share of corridor on the upper floor, and learns from them to separate Siza from the generator. It compares 38 originals with 38 generated houses of the same room count and yard position, and is always tested on houses it did not see while learning (five-fold cross-validation).")}
    {karte("Bild-Prüfer", "Image tester", "Ein KI-Sprachmodell, das Bilder auswerten kann, erhält 10 Originale als Beispiele. Danach ordnet es 48 einheitlich gezeichnete Tafeln, je 24 Originale und erzeugte Häuser, als Original oder erzeugt ein. Die richtige Zuordnung und den Generator kennt es nicht.",
           "An AI language model that can analyse images is given 10 originals as examples. It then classifies 48 uniformly drawn sheets, 24 originals and 24 generated houses, as original or generated. It knows neither the correct labels nor the generator.")}
    {karte("Harte Regeln", "Hard rules", "Treppen und Türen, Öffnungen, Kamine: als Tests, die „0 Fehler“ melden müssen. Nachgerechnet am 8.12.2026: Keiner der Tests meldet einen Fehler. Das heißt nur, dass diese Regeln eingehalten sind, nicht dass jedes Haus gelungen ist.",
           "Stairs and doors, openings, chimneys: as tests that must report “0 errors”. Recomputed on 8 Dec 2026: none of the tests reports an error. That only means these rules are kept, not that every house is good.")}
  </div>
  <figure class="tafel diag" style="margin-top:18px">{svg(bild_skala(), "0 0 640 180", "Trefferquote", 640)}
    <figcaption>{L("<b>Runde 1 (20.11.2026): Der Generator ist noch klar erkennbar</b>Beide Prüfer bekommen gleich viele Originale wie erzeugte Häuser. Wer nur rät, liegt deshalb bei 50 %. Unsere Prüfer liegen weit darüber: Der Bild-Prüfer erkannte alle 24 erzeugten Häuser und hielt 6 der 24 Originale für erzeugt. 50 % wären das Ziel, allein aber noch kein Beweis, dass die Entwürfe gleich gestaltet sind.", "<b>Round 1 (20 Nov 2026): the generator is still clearly recognisable</b>Both testers are given as many originals as generated houses, so pure guessing scores 50%. Our testers score far above that: the image tester spotted all 24 generated houses and took 6 of the 24 originals for generated ones. 50% would be the goal, but on its own it would not prove that the designs share the same character.")}</figcaption></figure>
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_unterschiede(), "0 0 640 196", "Unterschiede", 640)}</figure>
  <div class="zwei" style="margin-top:18px">
    <div>
      {P("In den untersuchten Plänen sind Sizas Häuser kleinteiliger gegliedert, offener verbunden und stärker in die Länge gezogen, und Flure nehmen weniger Fläche ein. Seine Mehrdeutigkeit liegt in offenen Übergängen zwischen Räumen, nicht in zusätzlichen Türen. Interessant: Für „Programm“ hielt der Bild-Prüfer unter anderem Sizas eigenes Haus und die beiden Häuser seines Mitarbeiters Nuno Lopes.",
         "In the plans we studied, Siza's houses are more finely divided, more openly connected and more elongated, and corridors take up less floor area. His ambiguity lies in open passages between rooms, not in additional doors. Interestingly, the image tester took Siza's own house and the two houses by his collaborator Nuno Lopes, among others, for “program”.")}
    </div>
    <div>
      {lehre("Befunde werden Regeln", "Findings become rules",
             "Was die Prüfer finden, ändern wir von Hand im Regelwerk. Beispiel: Typ B legt die Treppe jetzt so wie Siza. Mit dem heutigen Regelwerk gelingen bei drei Zimmern und Hof hinten 374 von 400 Häusern (94 %).",
             "What the testers find, we change by hand in the rule set. Example: type B now places the stair the way Siza does. With today's rule set, 374 of 400 houses with three rooms and a back yard succeed (94%).")}
      {lehre("Eine einfache Stilprüfung reicht nicht", "A simple style check is not enough",
             "Die Stilprüfung in der App fragt notwendige Merkmale ab. Fast alle gültigen Häuser erreichen dort 90–100 %. Erst Prüfer, die an Sizas Plänen geeicht sind, zeigen den Abstand.",
             "The style check in the app asks for necessary features. Almost all valid houses reach 90–100% there. Only testers calibrated on Siza's plans reveal the gap.")}
    </div>
  </div>
"""))

A.append(abschnitt("weitere", "Sechs weitere Grammatiken", "Six further grammars", f"""
  {P("Im selben Gerüst laufen sechs kürzere Umsetzungen nach der Projektliste des Shape Computation Lab am Georgia Institute of Technology. Sie zeigen, wie weit das Verfahren reicht: vom Fenstergitter bis zum Hotel. Jeder Tab zeigt seine Ableitung, nennt seine Quellen und sagt, wo wir vom Original abweichen.",
     "Six shorter implementations, based on the project list of the Shape Computation Lab at the Georgia Institute of Technology, run in the same framework. They show how far the method reaches: from window lattice to hotel. Each tab shows its derivation, names its sources and says where we deviate from the original.")}
  <div class="grid">{karten}</div>
"""))

A.append(abschnitt("grenzen", "Grenzen", "Limits", f"""
  <div class="zwei">
    <div>
      {P("Alle Grammatiken sind <b>Nachbauten</b>: aus den Veröffentlichungen neu geschrieben, nicht die Programme der Autoren. Wo wir abweichen oder ergänzen, steht es im Tab und in der Dokumentation. Wie sicher ein Nachbau ist, hängt davon ab, was wir lesen konnten.",
         "All grammars are <b>rebuilds</b>: rewritten from the publications, not the authors' programs. Where we deviate or add something, it says so in the tab and in the documentation. How reliable a rebuild is depends on what we were able to read.")}
      {tafel(svg(bild_beleg(), "0 0 400 222", "Belegstand"), "Ungleicher Belegstand", "Uneven evidence",
             "Bei Terragni lagen nur Abbildungen vor; der Tab ist als eigene Deutung gekennzeichnet.",
             "For Terragni only figures were available; the tab is marked as our own interpretation.")}
    </div>
    <div>
      {lehre("Wo das Original schweigt, wird ausprobiert", "Where the original is silent, we try things out",
             "Palladios Grammatik lässt die Maße offen, Duartes Obergeschoss-Regeln haben wir nicht übernommen. Beides füllt Erzeugen und Prüfen. Das ist unsere Ergänzung, nicht die Handschrift des Architekten.",
             "Palladio's grammar leaves the dimensions open, and we did not adopt Duarte's upper-floor rules. Both gaps are filled by generate and test. That is our addition, not the architect's signature.")}
      {lehre("Die Grammatik erlaubt mehr, als Palladio verwendet hat", "The grammar allows more than Palladio used",
             "Von 210 Raumaufteilungen auf 5 × 3 hat Palladio in seinen Vier Büchern 7 verwendet. Treppen, Villen mit zwei Achsen wie die Rotonda und Fassaden nach Palladios Regeln kennt unser Nachbau noch nicht.",
             "Of 210 room layouts on 5 × 3, Palladio used 7 in his Four Books. Our rebuild does not yet know stairs, villas with two axes such as the Rotonda, or façades following Palladio's rules.")}
      {lehre("Siza ist noch nicht erreicht", "Siza has not been reached yet",
             "Beide Prüfer erkennen den Generator. Von Häusern mit fünf Zimmern und Hof vorn erfüllen nur 4 von 400 (1 %) die Bedingungen. Einzelheiten wie Sizas schräge Speisekammer kann der Generator nicht.",
             "Both testers recognise the generator. Of houses with five rooms and a front yard, only 4 in 400 (1%) meet the constraints. Details such as Siza's slanted pantry are beyond the generator.")}
      {lehre("Kein Urteil von Menschen", "No judgement by people",
             "Geprüft haben bisher Zahlen, Statistik und ein KI-Modell. Ein Blindtest mit Menschen, die die Herkunft der Pläne nicht kennen, wie ihn Duarte mit Siza gemacht hat, steht noch aus.",
             "So far the tests have been counts, statistics and an AI model. A blind test with people who do not know where the plans come from, like the one Duarte did with Siza, is still to come.")}
    </div>
  </div>
"""))

A.append(abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?", f"""
  <figure class="tafel diag">{svg(bild_rollen(), "0 0 670 206", "Rollen", 670)}
    <figcaption>{L("<b>Wer was tut</b>Der Generator erzeugt, der Prüfer vergleicht, der Mensch entscheidet und verbessert die Regeln.", "<b>Who does what</b>The generator produces, the tester compares, the person decides and improves the rules.")}</figcaption></figure>
  <ul class="plain" style="margin-top:16px">
    <li>{L("<b>Regeln machen Entscheidungen nachvollziehbar.</b> Jede Variante zeigt Schritt für Schritt, welche Regel was gemacht hat. Man kann über einzelne Regeln sprechen statt nur über das fertige Bild.",
           "<b>Rules make decisions traceable.</b> Every variant shows step by step which rule did what. One can discuss individual rules instead of only the finished picture.")}</li>
    <li>{L("<b>Viele verschiedene Varianten innerhalb eines Regelwerks.</b> Duartes Ziel war, Häuser einer Siedlung an die Wünsche einzelner Familien anzupassen, ohne Sizas Sprache zu verlassen. Unser Nachbau schätzt rund 16.000 sichtbar verschiedene Grundrisse.",
           "<b>Many different variants within one set of rules.</b> Duarte's aim was to adapt the houses of an estate to the wishes of individual families without leaving Siza's language. Our rebuild estimates about 16,000 visibly different floor plans.")}</li>
    <li>{L("<b>Prüfen statt glauben.</b> Ob ein Generator einen Stil trifft, zeigt erst der Vergleich mit den Originalen: mit veröffentlichten Zahlen oder mit gebauten Plänen. Der Augenschein und einfache Checklisten täuschen.",
           "<b>Test instead of believe.</b> Whether a generator matches a style is only shown by comparison with the originals: with published counts or with built plans. Appearance and simple checklists deceive.")}</li>
    <li>{L("<b>Das Urteil bleibt beim Menschen.</b> Programm, Auswahl unter den Varianten und das letzte Wort liegen bei Planerinnen und Planern. Was die Regeln nicht fassen, etwa Sizas offene Übergänge, bleibt ihre Aufgabe.",
           "<b>Judgement stays with people.</b> The programme, the choice among variants and the final word lie with planners. What the rules do not capture, such as Siza's open passages, remains their task.")}</li>
  </ul>
"""))

NAV = [("idee", "Idee", "Idea"), ("regel", "Eine Regel", "One rule"), ("palladio-regeln", "Palladios Räume", "Palladio's rooms"),
       ("villa", "Schritt für Schritt", "Step by step"), ("zaehlen", "Zahlen prüfen", "Checking counts"), ("siza", "Siza", "Siza"),
       ("gene", "Gene", "Genes"), ("pruefen", "Unterschied?", "Difference?"), ("weitere", "Weitere", "More"),
       ("grenzen", "Grenzen", "Limits"), ("planung", "Planung", "Planning")]

QUELLEN = [
    ("Stiny, G. &amp; Gips, J. (1972): Shape grammars and the generative specification of painting and sculpture. In: C. V. Freiman (Hg./ed.): <i>Information Processing 71</i>. North-Holland, 1460–1465.", None),
    ("Stiny, G. &amp; Mitchell, W. J. (1978): The Palladian grammar. <i>Environment and Planning B</i> 5, 5–18.", "https://doi.org/10.1068/b050005"),
    ("Stiny, G. &amp; Mitchell, W. J. (1978): Counting Palladian plans. <i>Environment and Planning B</i> 5, 189–198.", "https://doi.org/10.1068/b050189"),
    ("Stiny, G. &amp; Gips, J. (1978): An evaluation of Palladian plans. <i>Environment and Planning B</i> 5, 199–206.", "https://doi.org/10.1068/b050199"),
    ("Palladio, A. (1570): <i>I quattro libri dell'architettura</i>, Buch II / Book II. Venedig / Venice.", None),
    ("Wittkower, R. (1949): <i>Architectural Principles in the Age of Humanism</i>. London: Warburg Institute.", None),
    ("Duarte, J. P. (2005): Towards the mass customization of housing: the grammar of Siza's houses at Malagueira. <i>Environment and Planning B</i> 32(3), 347–380.", "https://doi.org/10.1068/b31124"),
    ("Duarte, J. P. (2001): <i>Customizing mass housing: a discursive grammar for Siza's Malagueira houses.</i> Dissertation, MIT.", "https://hdl.handle.net/1721.1/8189"),
    ("Duarte, J. P.: Malagueira-Grammatik, Projektseite / project page.", "https://home.fa.ulisboa.pt/~jduarte/malag/"),
    ("Stiny, G. (1977): Ice-ray: a note on the generation of Chinese lattice designs. <i>Environment and Planning B</i> 4(1), 89–98.", "https://doi.org/10.1068/b040089"),
    ("Stiny, G. &amp; Mitchell, W. J. (1980): The grammar of paradise: on the generation of Mughul gardens. <i>Environment and Planning B</i> 7(2), 209–226.", "https://doi.org/10.1068/b070209"),
    ("Park, J. &amp; Economou, A. (2019): The Dirksen Grammar: a generative description of Mies van der Rohe's courthouse design language. <i>Nexus Network Journal</i> 21(3), 591–622.", "https://doi.org/10.1007/s00004-019-00441-8"),
    ("Ligler, H. M. (2020): <i>The Portman Variations: a critical approach to Entelechy I mediated by Shape Machine.</i> Dissertation, Georgia Tech.", "http://hdl.handle.net/1853/64116"),
    ("Ligler, H. &amp; Economou, A. (2019): On John Portman's atria: two exercises in hotel composition. In: J. S. Gero (Hg./ed.): <i>Design Computing and Cognition '18</i>. Springer, 401–420.", "https://doi.org/10.1007/978-3-030-05363-5_22"),
    ("Dortdivanlioglu, H. &amp; Economou, A. (2017): Outlining Terragni: a riddle reworked. In: <i>CAAD Futures 2017</i>, CCIS 724. Springer, 381–394.", "https://doi.org/10.1007/978-981-10-5197-5_21"),
    ("Shape Computation Lab, Georgia Institute of Technology: Shape grammars, applications.", "https://shape.gatech.edu/research/shape-grammars-applications/"),
]

html = seite(
    doku_id="formgrammatik",
    titel=("So funktionieren Formgrammatiken", "How shape grammars work"),
    kicker=("Studie Formgrammatik · einfach erklärt", "Shape Grammar Study · explained simply"),
    lead=("Eine Formgrammatik beschreibt einen Baustil als Regeln der Art „ersetze diese Form durch jene“. Wir haben veröffentlichte Grammatiken für Palladios Villen, Sizas Hofhäuser und sechs weitere Beispiele als Generatoren nachgebaut und geprüft, ob die erzeugten Entwürfe den Originalen gleichen.",
          "A shape grammar describes an architectural style as rules of the kind “replace this shape by that one”. We rebuilt published grammars for Palladio's villas, Siza's courtyard houses and six further examples as generators and tested whether the generated designs resemble the originals."),
    beschreibung=("Einfach erklärt, mit Schaubildern: was eine Formgrammatik ist, wie aus Regeln Schritt für Schritt Grundrisse entstehen und wie wir prüfen, ob der Generator die Originale trifft.",
                  "Explained simply, with diagrams: what a shape grammar is, how floor plans arise from rules step by step, and how we test whether the generator matches the originals."),
    knoepfe=[(APP, "Studie Formgrammatik ausprobieren", "Try the Shape Grammar Study")],
    nav=NAV,
    inhalt="".join(A),
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

meta = {
    "titel": {"de": "So funktionieren Formgrammatiken", "en": "How shape grammars work"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: Regeln „ersetze A durch B“, Palladios Villa Schritt für Schritt, Sizas Hofhäuser, Prüfung gegen die Originale.",
             "en": "Explained simply, with diagrams: rules “replace A by B”, Palladio's villa step by step, Siza's courtyard houses, testing against the originals."},
    "cover": "img/formgrammatik/fg_palladio.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, meta)
