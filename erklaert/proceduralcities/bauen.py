"""Erklärseite „Procedural Cities · einfach erklärt“ (DE/EN), erstes Kapitel von lab/doku/#proceduralcities.

Zeigt in einfacher Sprache und mit Schaubildern, wie aus wenigen Regeln eine Stadt oder ein Dorf entsteht: wachsende Straßen,
Abzweige, Prüfen und Verbinden, Blöcke, Parzellen, Dorfschleife mit Hofparzellen, Baukörper und Grammatik, dazu Messungen
am Korpus der Bergdörfer und am Testsatz realer Orte. Inhalte nur aus der Dokumentation (lab/doku/#proceduralcities, Stand
30.11.2026) und aus Planungsgrundlagen/Apps/procedural_cities/METHODE.md. Die Schaubilder sind schematisch; Blockteilung und
Hofparzellen werden dafür mit derselben Regel wie in der App im Kleinen nachgerechnet (quer zur längsten Kante teilen,
Mittelsenkrechten zwischen Häusern).
Bei Widersprüchen zwischen Dokumentation und METHODE.md gilt der implementierte Stand (Regel Reinhard König, 8.12.2026):
alle Zahlen am Code (_prozess/konzepte/2026-11-22_Procedural_Cities/prototyp) und an der Live-App im Browser nachgerechnet,
z. B. 114 Testfälle, Kompaktheit 0,34, lichte Weite 10 / 4,5 m, Rückfallkette nach gebaeude.js, Stichstraßen 7.086 → 74 (Browser; Node 7.087 → 50).

Aufruf: py -3 erklaert/proceduralcities/bauen.py   →  erklaert/proceduralcities/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/proceduralcities/"
APP = "/lab/procedural-cities/procedural_cities.html"


# ------------------------------------------------------------------ kleine Helfer
def pts(p):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in p)


def poly(p, cls, extra=""):
    return f'<polygon class="{cls}" points="{pts(p)}" {extra}/>'


def pl(p, cls, extra=""):
    return f'<polyline class="{cls}" points="{pts(p)}" {extra}/>'


def ln(x1, y1, x2, y2, cls, extra=""):
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {extra}/>'


def rc(x, y, b, h, cls, extra=""):
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{b:.1f}" height="{h:.1f}" {extra}/>'


def kreis(x, y, r, cls):
    return f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'


def zde(x, n=0):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def zen(x, n=0):
    return f"{x:,.{n}f}"


def kreuz(x, y, r=5):
    return ln(x - r, y - r, x + r, y + r, "xx") + ln(x - r, y + r, x + r, y - r, "xx")


def schritt(i, inhalt, tde, ten, pde, pen):
    """Bild im Filmstreifen mit Nummer."""
    return (f'<figure class="tafel">{inhalt}<figcaption><span class="n">{i}</span>'
            f'{L(f"<b>{tde}</b>{pde}", f"<b>{ten}</b>{pen}")}</figcaption></figure>')


# ------------------------------------------------------------------ Geometrie (konvexe Polygone)
def flaeche(p):
    n = len(p)
    return 0.5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))


def halbebene(p, a, b, c):
    """Teil des Polygons mit a·x + b·y + c ≤ 0 (Sutherland-Hodgman)."""
    out, n = [], len(p)
    for i in range(n):
        P, Q = p[i], p[(i + 1) % n]
        fp, fq = a * P[0] + b * P[1] + c, a * Q[0] + b * Q[1] + c
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


def schwerpunkt(p):
    return sum(x for x, _ in p) / len(p), sum(y for _, y in p) / len(p)


def einruecken(p, d):
    """Konvexes Polygon kantenweise um d nach innen rücken."""
    cx, cy = schwerpunkt(p)
    q = list(p)
    for i in range(len(p)):
        (x1, y1), (x2, y2) = p[i], p[(i + 1) % len(p)]
        L = math.hypot(x2 - x1, y2 - y1)
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        if (cx - x1) * nx + (cy - y1) * ny < 0:
            nx, ny = -nx, -ny
        q = halbebene(q, -nx, -ny, nx * x1 + ny * y1 + d)
    return q


def abst_strecke(P, A, B):
    ax, ay = B[0] - A[0], B[1] - A[1]
    t = max(0, min(1, ((P[0] - A[0]) * ax + (P[1] - A[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(P[0] - A[0] - t * ax, P[1] - A[1] - t * ay)


def teile(p, ziel, rnd, tiefe=0):
    """Wie in der App: rekursiv quer zur längsten Kante teilen, an der Stelle 0,5 ± Streuung, bis zur Zielfläche."""
    if abs(flaeche(p)) <= ziel or tiefe > 9:
        return [p]
    n = len(p)
    i = max(range(n), key=lambda k: math.dist(p[k], p[(k + 1) % n]))
    A, B = p[i], p[(i + 1) % n]
    L = math.dist(A, B)
    ex, ey = (B[0] - A[0]) / L, (B[1] - A[1]) / L
    f = 0.5 + rnd.uniform(-0.1, 0.1)
    mx, my = A[0] + f * (B[0] - A[0]), A[1] + f * (B[1] - A[1])
    c = -(ex * mx + ey * my)
    return teile(halbebene(p, ex, ey, c), ziel, rnd, tiefe + 1) + teile(halbebene(p, -ex, -ey, -c), ziel, rnd, tiefe + 1)


def an_strasse(q, block):
    n, m = len(q), len(block)
    for i in range(n):
        U, V = q[i], q[(i + 1) % n]
        if math.dist(U, V) < 2:
            continue
        for k in range(m):
            A, B = block[k], block[(k + 1) % m]
            if abst_strecke(U, A, B) < 0.3 and abst_strecke(V, A, B) < 0.3:
                return True
    return False


# ------------------------------------------------------------------ Straßennetz zum Wachsen (schematisch, 160 × 130)
C = (80, 66)
NETZ = [  # (Zeit t, Hauptstraße?, Punkte)
    (1, True, [(80, 66), (98, 62)]), (1, True, [(80, 66), (62, 70)]),
    (2, True, [(98, 62), (116, 60)]), (2, True, [(62, 70), (44, 72)]),
    (3, True, [(116, 60), (134, 61)]), (3, True, [(44, 72), (26, 71)]),
    (4, True, [(134, 61), (152, 64)]), (4, True, [(26, 71), (8, 68)]),
    (3, False, [(98, 62), (96, 46)]), (3, False, [(98, 62), (100, 78)]),
    (3, False, [(62, 70), (60, 54)]), (3, False, [(62, 70), (64, 86)]),
    (4, False, [(96, 46), (94, 30)]), (4, False, [(100, 78), (102, 94)]),
    (4, False, [(60, 54), (58, 38)]), (4, False, [(64, 86), (66, 102)]),
    (4, False, [(116, 60), (114, 44)]), (4, False, [(116, 60), (118, 76)]),
    (4, False, [(44, 72), (42, 56)]), (4, False, [(44, 72), (46, 88)]),
    (5, False, [(60, 54), (78, 50)]), (5, False, [(78, 50), (96, 46)]),
    (5, False, [(64, 86), (82, 82)]), (5, False, [(82, 82), (100, 78)]),
    (5, False, [(96, 46), (114, 44)]), (5, False, [(100, 78), (118, 76)]),
    (5, False, [(42, 56), (60, 54)]), (5, False, [(46, 88), (64, 86)]),
    (5, False, [(58, 38), (76, 34)]), (5, False, [(76, 34), (94, 30)]),
    (5, False, [(118, 76), (120, 92)]), (5, False, [(46, 88), (48, 104)]),
    (5, False, [(102, 94), (120, 92)]), (5, False, [(66, 102), (84, 98)]), (5, False, [(84, 98), (102, 94)]),
]


def netz_bild(k=None, netz=NETZ, dichte=False):
    """k: Schritt im Film (t < k alt, t = k neu in Blau, t = k+1 Vorschlag gestrichelt); None = fertiges Netz."""
    s = ""
    if dichte:
        s += '<ellipse class="ld" cx="80" cy="66" rx="64" ry="47"/>'
    for t, haupt, p in netz:
        if k is None or t < k:
            cls = "lh" if haupt else "ls"
        elif t == k:
            cls = "lneu" if haupt else "lneus"
        elif t == k + 1:
            cls = "vor"
        else:
            continue
        s += pl(p, cls)
    if k == 1:
        s += kreis(*C, 3, "knf")
    return s


def netz_variante(saat):
    rnd = random.Random(saat)
    neu = {}
    out = []
    for t, h, p in NETZ:
        if not h and t >= 4 and rnd.random() < 0.22:
            continue
        q = []
        for P in p:
            if P not in neu:
                neu[P] = P if P == C else (P[0] + rnd.uniform(-6, 6), P[1] + rnd.uniform(-6, 6))
            q.append(neu[P])
        out.append((t, h, q))
    return out


def haeuser_entlang(netz, schritt_=8.5):
    """Kleine Häuser beidseits der Nebenstraßen (nur für die Anschauung)."""
    segs = [(p[0], p[1]) for _, _, p in netz]
    mitten, s = [], ""
    for t, h, (A, B) in netz:
        L = math.dist(A, B)
        ux, uy = (B[0] - A[0]) / L, (B[1] - A[1]) / L
        nx, ny = -uy, ux
        w = math.degrees(math.atan2(uy, ux))
        off = 7.5 if h else 5.5
        d = 6.0
        while d < L - 5:
            for sg in (1, -1):
                cx, cy = A[0] + ux * d + nx * off * sg, A[1] + uy * d + ny * off * sg
                if not (6 < cx < 154 and 6 < cy < 124):
                    continue
                if min(abst_strecke((cx, cy), a, b) for a, b in segs) < 4.2:
                    continue
                if any(math.dist((cx, cy), m) < 5.6 for m in mitten):
                    continue
                mitten.append((cx, cy))
                s += f'<rect class="r" x="{cx - 2.8:.1f}" y="{cy - 2:.1f}" width="5.6" height="4" transform="rotate({w:.0f} {cx:.1f} {cy:.1f})"/>'
            d += schritt_
    return s


# ------------------------------------------------------------------ Abschnitt 1: Eingabe und Ausgabe
def gelaende_inhalt(cx=55, cy=45, n=4, sk=1.0, phase=0.0):
    s = ""
    for i in range(n):
        r0 = (10 + 9 * i) * sk
        p = []
        for j in range(36):
            th = j / 36 * 2 * math.pi
            r = r0 * (1 + 0.13 * math.sin(3 * th + phase + i) + 0.07 * math.cos(5 * th))
            p.append((cx + r * math.cos(th), cy + 0.8 * r * math.sin(th)))
        s += poly(p, "hl", 'vector-effect="non-scaling-stroke"')
    return s


def ufer(x0=0, breite=40, hoehe=100, amp=6):
    p = [(x0, 0)]
    for j in range(0, hoehe + 1, 5):
        p.append((x0 + breite + amp * math.sin(j / 13) + 3 * math.sin(j / 5), j))
    p.append((x0, hoehe))
    return p


def dichte_inhalt(cx, cy, radien):
    return "".join(f'<ellipse class="dz" cx="{cx}" cy="{cy}" rx="{r}" ry="{r * 0.82:.1f}"/>' for r in radien)


def bild_schichten():
    """Drei Karten als gestapelte Schichten."""
    lagen = [(134, "dichte", "Dichte", "Density"), (72, "wasser", "Wasser", "Water"), (10, "hoehe", "Gelände", "Terrain")]
    s = ""
    for y, art, de, en in lagen:
        m = f"matrix(1 0.35 -1 0.35 110 {y})"
        s += f'<polygon class="lage" points="110,{y} 210,{y + 35} 110,{y + 70} 10,{y + 35}"/>'
        s += f'<g transform="{m}">'
        if art == "hoehe":
            s += gelaende_inhalt(40, 45, 4, 0.9) + gelaende_inhalt(80, 80, 2, 0.7, 1.2)
        elif art == "wasser":
            s += poly(ufer(0, 22, 100, 5), "was")
            s += '<ellipse class="was" cx="62" cy="30" rx="8" ry="6"/>'
        else:
            s += dichte_inhalt(60, 55, [40, 28, 17, 8])
        s += "</g>"
        s += T(de, en, 222, y + 40, "kt", "start")
    return s


def bild_stadt():
    return '<g class="fein">' + netz_bild(None) + haeuser_entlang(NETZ) + "</g>"


def bild_saat():
    s = ""
    for i, (saat, netz) in enumerate([(4, NETZ), (4, NETZ), (5, netz_variante(5))]):
        x = 10 + i * 180
        s += f'<g transform="translate({x} 26) scale(0.95)"><rect class="kast" x="0" y="0" width="160" height="130" rx="6"/>{netz_bild(None, netz)}</g>'
        s += T(f"Saat {saat}", f"Seed {saat}", x + 76, 16, "kt")
    s += '<text class="zeichen" x="176" y="100" text-anchor="middle">=</text>'
    s += '<text class="zeichen" x="356" y="100" text-anchor="middle">≠</text>'
    return s


# ------------------------------------------------------------------ Abschnitt 2: die Kette
def ico_felder(x, y):
    return f'<g transform="translate({x} {y}) scale(0.55)">{gelaende_inhalt(55, 40, 4, 0.9)}</g>'


def ico_strassen(x, y):
    return f'<g transform="translate({x - 12} {y - 6}) scale(0.5)">{netz_bild(None)}</g>'


def ico_bloecke(x, y):
    s = ""
    for i in range(3):
        for j in range(2):
            s += rc(x + 4 + i * 20, y + 4 + j * 22, 16, 18, "mit")
    return s


def ico_parzellen(x, y):
    s = rc(x + 6, y + 4, 56, 40, "mit")
    for xx in (20, 34, 48):
        s += ln(x + xx, y + 4, x + xx, y + 24, "ldn")
    s += ln(x + 6, y + 24, x + 62, y + 24, "ldn")
    for xx in (16, 30, 44):
        s += ln(x + xx, y + 24, x + xx, y + 44, "ldn")
    return s


def ico_bau(x, y):
    s = rc(x + 6, y + 4, 56, 40, "kast")
    return s + rc(x + 10, y + 26, 14, 14, "r") + rc(x + 24, y + 26, 14, 14, "r") + rc(x + 44, y + 22, 14, 18, "r")


def ico_grammatik(x, y):
    s = poly([(x + 14, y + 16), (x + 54, y + 16), (x + 34, y + 2)], "dach") + rc(x + 14, y + 16, 40, 30, "haus")
    for i in range(3):
        for j in range(2):
            s += rc(x + 18 + i * 12, y + 20 + j * 12, 7, 8, "fen")
    return s


def ico_ki(x, y):
    s = rc(x + 6, y + 4, 56, 40, "kast", 'rx="3"')
    s += poly([(x + 10, y + 40), (x + 26, y + 20), (x + 38, y + 32), (x + 46, y + 24), (x + 58, y + 40)], "mit")
    return s + kreis(x + 48, y + 14, 4.5, "kn")


KETTE = [
    (ico_felder, "Felder", "Fields", "Gelände, Wasser,", "terrain, water,", "Dichte", "density"),
    (ico_strassen, "Straßen", "Streets", "wachsen und", "grow and", "werden geprüft", "are checked"),
    (ico_bloecke, "Blöcke", "Blocks", "Flächen zwischen", "areas between", "den Straßen", "the streets"),
    (ico_parzellen, "Parzellen", "Plots", "Blöcke werden", "blocks are", "geteilt", "divided"),
    (ico_bau, "Baukörper", "Masses", "ein Typ je", "one type", "Parzelle", "per plot"),
    (ico_grammatik, "Ausarbeitung", "Detailing", "Regeln für", "rules for", "Fassade und Dach", "facade and roof"),
    (ico_ki, "KI-Bild", "AI image", "aus Vorlage", "from template", "und Prompt", "and prompt"),
]


def bild_kette():
    s = ""
    for i, (ico, de, en, s1d, s1e, s2d, s2e) in enumerate(KETTE):
        x = 4 + i * 124
        s += rc(x, 6, 108, 136, "kast", 'rx="10"')
        s += f'<text class="nr" x="{x + 10}" y="24">{i + 1}</text>'
        s += ico(x + 20, 22)
        s += T(de, en, x + 54, 92, "kt")
        s += T(s1d, s1e, x + 54, 110, "k9") + T(s2d, s2e, x + 54, 123, "k9")
        if i < len(KETTE) - 1:
            s += ln(x + 110, 74, x + 121, 74, "ar", 'marker-end="url(#spitze)"')
    return s


# ------------------------------------------------------------------ Abschnitt 3: Warteschlange und Regelwerke
def bild_warteschlange():
    s = T("Warteschlange: der früheste Vorschlag zuerst", "Queue: earliest proposal first", 14, 18, "kt", "start")
    karten = [(3, "Hauptstraße", "main road"), (4, "Nebenstraße", "minor road"), (4, "Hauptstraße", "main road"),
              (6, "Nebenstraße", "minor road"), (7, "Nebenstraße", "minor road")]
    for i, (t, de, en) in enumerate(karten):
        x = 14 + i * 92
        s += rc(x, 30, 84, 46, "kastb" if i == 0 else "kast", 'rx="6"')
        s += f'<text class="kt" x="{x + 42}" y="50" text-anchor="middle">t = {t}</text>' + T(de, en, x + 42, 67, "k9")
    s += ln(476, 53, 520, 53, "arg", 'marker-end="url(#spitzeg)"') + T("…", "…", 536, 57, "kl")
    # Ablauf unten
    s += ln(56, 80, 56, 108, "ar", 'marker-end="url(#spitze)"')
    boxen = [(14, "1 prüfen", "1 check", "lokale Bedingungen", "local constraints"),
             (234, "2 bauen", "2 build", "Straße kommt ins Netz", "road joins the network"),
             (454, "3 neue Vorschläge", "3 new proposals", "geradeaus: t + 1", "straight on: t + 1")]
    for x, de, en, sd, se in boxen:
        s += rc(x, 112, 200, 50, "kast", 'rx="8"')
        s += T(de, en, x + 14, 132, "kt", "start") + T(sd, se, x + 14, 150, "kl", "start")
    s += T("Nebenstraße an Hauptstraße: später", "minor road off a main road: later", 468, 177, "kl", "start")
    s += ln(216, 137, 230, 137, "ar", 'marker-end="url(#spitze)"') + ln(436, 137, 450, 137, "ar", 'marker-end="url(#spitze)"')
    s += pl([(660, 137), (676, 137), (676, 22), (500, 22), (500, 26)], "ar", 'marker-end="url(#spitze)"')
    s += T("nach ihrer Zeit einsortiert", "sorted in by their time", 668, 14, "k9", "end")
    return s


ICO_REGEL = {
    "frei": ('<svg viewBox="0 0 44 44"><polyline class="lh" points="4,26 14,24 24,22 32,23 40,25"/>'
             '<polyline class="ls" points="14,24 13,12"/><polyline class="ls" points="24,22 25,8"/><polyline class="ls" points="24,22 23,36"/>'
             '<polyline class="ls" points="32,23 33,36"/><polyline class="ls" points="13,12 25,10"/></svg>'),
    "raster": ('<svg viewBox="0 0 44 44"><path class="ls" d="M6 8 H38 M6 19 H38 M6 30 H38 M6 41 H38 M8 4 V42 M19 4 V42 M30 4 V42"/>'
               '<path class="lh" d="M6 19 H38 M19 4 V42"/></svg>'),
    "radial": ('<svg viewBox="0 0 44 44"><circle class="ls" cx="22" cy="22" r="8"/><circle class="ls" cx="22" cy="22" r="16"/>'
               '<path class="lh" d="M22 2 V42 M4 22 H40"/><path class="ls" d="M9 9 L35 35 M35 9 L9 35"/></svg>'),
    "gelaende": ('<svg viewBox="0 0 44 44"><path class="hl" d="M2 10 C14 6 26 14 42 9 M2 20 C14 16 28 24 42 19 M2 30 C16 27 28 33 42 29 M2 40 C16 37 28 42 42 39"/>'
                 '<path class="lh" d="M2 25 C14 21 28 29 42 24"/><path class="ls" d="M20 25 C22 18 18 12 21 6"/></svg>'),
}


# ------------------------------------------------------------------ Abschnitt 4: Prüfen und Verbinden
PRUEF = [("Darf er dorthin?", "May it go there?", "Gebiet, Wasser,", "area, water,", "Steigung, Winkel", "slope, angle", "sonst drehen, kürzen", "else turn, shorten"),
         ("Kreuzung", "Crossing", "kreuzt er eine", "does it cross", "andere Straße?", "another road?", "dort ein Knoten", "a node there"),
         ("Fang", "Snap", "ein Knoten", "is a node", "in der Nähe?", "close by?", "dorthin ziehen", "pull it there"),
         ("Verlängern", "Extend", "eine Straße", "is a road just", "knapp davor?", "ahead?", "bis dorthin führen", "run it there"),
         ("Lichte Weite", "Clearance", "Abstand zu fremden", "distance to other", "Straßen (Dorf 4,5 m)", "roads (village 4.5 m)", "sonst anschließen", "else connect")]


def bild_pruefkette():
    s = rc(4, 26, 84, 64, "kast", 'rx="8"') + T("Vorschlag", "Proposal", 46, 62, "kt")
    x = 108
    s += ln(88, 58, 104, 58, "ar", 'marker-end="url(#spitze)"')
    for i, (td, te, a1d, a1e, a2d, a2e, hd, he) in enumerate(PRUEF):
        s += rc(x, 26, 120, 64, "kast", 'rx="8"')
        s += f'<text class="nr" x="{x + 4}" y="18">{i + 1}</text>'
        s += T(td, te, x + 60, 44, "kt") + T(a1d, a1e, x + 60, 64, "k9") + T(a2d, a2e, x + 60, 78, "k9")
        s += T(hd, he, x + 60, 110, "hb")
        s += ln(x + 120, 58, x + 136, 58, "ar", 'marker-end="url(#spitze)"')
        x += 140
    s += rc(x, 26, 96, 64, "kastb", 'rx="8"') + T("gebaut", "built", x + 48, 62, "kt")
    return s


def bild_check(art):
    s = ""
    if art == "wasser":
        s += poly([(150, 0), (200, 0), (200, 140), (138, 140), (128, 104), (140, 74), (132, 40)], "was")
        s += pl([(10, 86), (50, 84), (90, 82)], "lh")
        s += pl([(90, 82), (150, 80)], "vorr") + kreuz(150, 80)
        s += pl([(90, 82), (118, 50)], "lneu") + kreis(90, 82, 2.6, "knf")
        s += '<path class="ar" d="M120 78 A30 30 0 0 0 112 58" marker-end="url(#spitze)"/>'
    elif art == "kreuzung":
        s += pl([(120, 8), (122, 132)], "lh")
        s += pl([(20, 100), (90, 80)], "ls")
        s += pl([(90, 80), (121, 71)], "lneu") + pl([(121, 71), (165, 58)], "vorg")
        s += kreis(121, 71, 4, "knf") + kreis(90, 80, 2.6, "knf")
    elif art == "fang":
        s += pl([(40, 20), (130, 46), (178, 30)], "lh") + kreis(130, 46, 3.2, "knf")
        s += '<circle class="ld" cx="130" cy="46" r="20"/>'
        s += pl([(30, 120), (70, 98)], "ls") + kreis(70, 98, 2.6, "knf")
        s += pl([(70, 98), (118, 62)], "vorg") + kreis(118, 62, 2.4, "kng")
        s += pl([(70, 98), (130, 46)], "lneu")
    else:  # verlaengern
        s += pl([(160, 8), (162, 132)], "lh")
        s += pl([(14, 74), (60, 72)], "ls") + kreis(60, 72, 2.6, "knf")
        s += pl([(60, 72), (130, 70)], "lneu") + pl([(130, 70), (161, 69)], "lneu", 'stroke-dasharray="4 3"')
        s += kreis(161, 69, 4, "knf") + kreis(130, 70, 2.4, "kng")
    return s


def bild_hang():
    s = ""
    for i, y in enumerate([22, 44, 66, 88, 110, 132, 154]):
        s += f'<path class="hl" d="M10 {y} C90 {y - 6} 190 {y + 6} 330 {y - 2}"/>'
    s += '<path class="lh" d="M10 112 C90 106 190 118 330 108"/>'
    s += pl([(150, 112), (150, 30)], "vorr") + kreuz(150, 40)
    s += T("zu steil: verworfen", "too steep: rejected", 142, 46, "kr", "end")
    s += pl([(190, 113), (290, 60)], "lneu")
    s += T("schräg: bleibt unter", "oblique: stays below", 196, 36, "hb", "start") + T("85 % der Höchststeigung", "85% of the maximum slope", 196, 50, "hb", "start")
    s += T("Hauptstraße entlang der Höhenlinie", "main road along the contour", 14, 127, "kl", "start")
    s += ln(318, 150, 318, 124, "arg", 'marker-end="url(#spitzeg)"') + T("bergauf", "uphill", 312, 160, "k9", "end")
    return s


# ------------------------------------------------------------------ Abschnitt 5: Blöcke und Parzellen
ROH = [(22, 24), (140, 16), (146, 112), (16, 116)]
BLOCK = einruecken(ROH, 6)
PARZ = teile(BLOCK, abs(flaeche(BLOCK)) / 15, random.Random(4))


def strassen_um_block(breit=False):
    s = ""
    n = len(ROH)
    for i in range(n):
        (x1, y1), (x2, y2) = ROH[i], ROH[(i + 1) % n]
        L = math.dist((x1, y1), (x2, y2))
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        a, b = (x1 - ux * 14, y1 - uy * 14), (x2 + ux * 14, y2 + uy * 14)
        if breit:
            s += pl([a, b], "strb")
        s += pl([a, b], "ls")
    return s


def bild_block(stufe):
    s = strassen_um_block(stufe >= 3)
    if stufe == 2:
        s += poly(ROH, "mit")
        n = len(ROH)
        for i in range(n):
            (x1, y1), (x2, y2) = ROH[i], ROH[(i + 1) % n]
            cx, cy = schwerpunkt(ROH)
            ax, ay = x1 + (cx - x1) * 0.14, y1 + (cy - y1) * 0.14
            bx, by = x2 + (cx - x2) * 0.14, y2 + (cy - y2) * 0.14
            s += ln(ax + (bx - ax) * 0.2, ay + (by - ay) * 0.2, ax + (bx - ax) * 0.8, ay + (by - ay) * 0.8, "ar", 'marker-end="url(#spitze)"')
        for P in ROH:
            s += kreis(*P, 2.6, "knf")
    elif stufe == 3:
        s += poly(BLOCK, "mit")
    elif stufe == 4:
        erste = teile(BLOCK, abs(flaeche(BLOCK)) * 0.6, random.Random(4))
        for q in erste:
            s += poly(q, "mit")
    elif stufe == 5:
        for q in PARZ:
            s += poly(q, "mit" if an_strasse(q, BLOCK) else "ohne")
    return s


# ------------------------------------------------------------------ Abschnitt 6: Dorfschleife und Hofparzellen
def bild_platz():
    s = ""
    for y in (12, 72):
        s += f'<path class="hl" d="M0 {y} C100 {y - 6} 220 {y + 6} 320 {y - 2}"/>'
    s += '<path class="pfad" d="M0 132 C90 124 200 130 320 120"/>'
    for x, y in [(80, 106), (120, 102), (160, 108)]:
        s += rc(x - 8, y - 5, 16, 10, "haus")
    s += kreis(140, 40, 6, "kandg") + T("zu weit vom Weg", "too far from the path", 140, 26, "k9")
    s += kreis(100, 104, 6, "kandr") + T("zu nah", "too close", 100, 86, "kr")
    s += kreis(200, 106, 7, "kandb") + T("bester Platz", "best spot", 206, 88, "hb", "start")
    s += kreis(282, 52, 6, "kandg") + T("allein", "alone", 282, 38, "k9")
    s += T("nah an Nachbarn, nah am Weg, flach", "near neighbours, near the path, flat", 160, 164, "kl")
    return s


def bild_anschluss():
    s = ""
    for y in (30, 55, 80, 105, 130, 155):
        s += f'<path class="hl" d="M0 {y} C110 {y - 5} 210 {y + 5} 320 {y - 2}"/>'
    s += '<path class="pfad" d="M0 152 C110 147 210 157 320 150"/>'
    s += pl([(60, 151), (100, 118), (80, 84), (112, 54)], "ls")
    s += rc(222, 58, 16, 11, "haus")
    s += pl([(230, 70), (230, 148)], "vorr") + T("steil: teuer", "steep: costly", 224, 122, "kr", "end")
    s += pl([(222, 63), (170, 59), (114, 54)], "lneu")
    s += T("zum vorhandenen Weg:", "to the existing path:", 168, 84, "hb") + T("billig", "cheap", 168, 97, "hb")
    s += pl([(238, 68), (298, 150)], "vor") + T("zweite Verbindung:", "second link:", 316, 22, "hb", "end") + T("eine Schleife", "a loop", 316, 35, "hb", "end")
    s += ln(16, 14, 16, 38, "arg", 'marker-end="url(#spitzeg)"') + T("bergab", "downhill", 24, 30, "k9", "start")
    return s


WEG_Y = 72
OBEN = [(22, 58), (46, 60), (70, 57), (92, 63), (116, 58), (140, 61), (164, 57), (186, 60)]
HINTEN = (95, 49)          # zweite Reihe: 23 m vom Weg, ohne eigenen Anschluss
UNTEN = [(30, 86), (55, 84), (80, 88), (104, 85), (128, 87), (152, 84), (176, 86)]
HAEUSER = OBEN + [HINTEN] + UNTEN


def hof_rechteck(h):
    hx, hy = h
    y1, y2 = (hy - 12, hy + 18) if hy < WEG_Y else (hy - 18, hy + 12)
    return [(hx - 13, y1), (hx + 13, y1), (hx + 13, y2), (hx - 13, y2)]


def hof_polygon(h, weg=True):
    p = hof_rechteck(h)
    for o in HAEUSER:
        if o == h:
            continue
        p = halbebene(p, 2 * (o[0] - h[0]), 2 * (o[1] - h[1]), h[0] ** 2 + h[1] ** 2 - o[0] ** 2 - o[1] ** 2)
    p = halbebene(p, -1, 0, 2)
    p = halbebene(p, 1, 0, -198)
    if weg:
        p = halbebene(p, 0, 1, -(WEG_Y - 2.5)) if h[1] < WEG_Y else halbebene(p, 0, -1, WEG_Y + 2.5)
    return p


def bild_hof(stufe):
    s = rc(0, WEG_Y - 2, 200, 4, "wegf")
    if stufe == 2:
        for h in HAEUSER:
            s += poly(hof_rechteck(h), "gh")
    elif stufe >= 3:
        for h in HAEUSER:
            s += poly(hof_polygon(h, weg=stufe >= 4), "mit")
        if stufe >= 4:
            p = hof_polygon(HINTEN)
            vorn = (92, 63)
            for i in range(len(p)):
                U, V = p[i], p[(i + 1) % len(p)]
                m = ((U[0] + V[0]) / 2, (U[1] + V[1]) / 2)
                if abs(math.dist(m, HINTEN) - math.dist(m, vorn)) < 0.6 and math.dist(U, V) > 3:
                    s += ln(U[0], U[1], V[0], V[1], "zuf")
    for h in HAEUSER:
        s += rc(h[0] - 4.5, h[1] - 3, 9, 6, "hausb" if (stufe >= 4 and h == HINTEN) else "haus")
    return s


# ------------------------------------------------------------------ Abschnitt 7: Gebäude
def bild_typen():
    s = ""
    namen = [("Blockrand", "perimeter block"), ("Straßenrandhaus", "street-edge building"), ("Reihenhaus", "terraced house"),
             ("Doppelhaus", "semi-detached house"), ("Einzelhaus", "detached house")]
    for i, (de, en) in enumerate(namen):
        cx = 66 + i * 124
        s += ln(cx - 56, 96, cx + 56, 96, "strb") + ln(cx - 56, 96, cx + 56, 96, "ls")
        if i == 0:
            s += f'<path class="r" fill-rule="evenodd" d="M{cx - 40} 22 H{cx + 40} V88 H{cx - 40} Z M{cx - 22} 38 H{cx + 22} V72 H{cx - 22} Z"/>'
        elif i == 1:
            s += rc(cx - 44, 66, 88, 20, "r")
        elif i == 2:
            for k in range(4):
                s += rc(cx - 36 + k * 18, 58, 18, 28, "r")
        elif i == 3:
            s += rc(cx - 22, 60, 22, 26, "r") + rc(cx, 60, 22, 26, "r")
        else:
            s += rc(cx - 14, 58, 28, 24, "r")
        s += T(de, en, cx, 118, "kl")
    s += ln(30, 140, 600, 140, "arg", 'marker-start="url(#spitzeg)" marker-end="url(#spitzeg)"')
    s += T("dichte Mitte", "dense centre", 40, 156, "k9", "start") + T("Rand", "edge", 590, 156, "k9", "end")
    return s


def bild_rueckfall():
    """Rückfallkette nach gebaeude.js (Katalog Stadt): Reihenhaus → Doppelhaus → Einzelhaus → schmales Stadthaus,
    Parzelle 12 m Front, 400 m², Dichte 0,3 (Mindestfront 17 / 16 / 14 / 5 m, Maßstab 3 px je m)."""
    s = ""
    stufen = [("Reihenhaus", "terraced house", 17), ("Doppelhaus", "semi-detached", 16),
              ("Einzelhaus", "detached house", 14), ("schmales Stadthaus", "narrow town house", 5)]
    for i, (de, en, front) in enumerate(stufen):
        cx = 70 + i * 140
        py, ph = 18, 80
        s += ln(cx - 56, py + ph, cx + 56, py + ph, "strb") + ln(cx - 56, py + ph, cx + 56, py + ph, "ls")
        s += rc(cx - 18, py, 36, ph, "feld")
        s += T("12 m", "12 m", cx, 12, "k9")
        if i < 3:
            w = front * 3
            s += rc(cx - w / 2, py + 40, w, 38, "ohne") + kreuz(cx, py + 59, 7)
            s += T(de, en, cx, 120, "kl") + T(f"braucht {front} m Front", f"needs {front} m frontage", cx, 136, "kr")
            s += ln(cx + 30, 38, cx + 108, 38, "ar", 'marker-end="url(#spitze)"')
        else:
            s += rc(cx - 12, py + 44, 24, 34, "hausb")
            s += T(de, en, cx, 120, "kl") + T("braucht 5 m: passt", "needs 5 m: fits", cx, 136, "hb")
    return s


def bild_waende_plan():
    s = rc(0, 160, 300, 14, "wegf") + T("Straße", "street", 150, 188, "kl")
    for k in range(5):
        s += ln(20 + k * 65, 30, 20 + k * 65, 158, "gh")
    s += rc(20, 30, 260, 62, "garten") + T("Garten", "garden", 150, 52, "kl")
    hx = [20, 85, 150, 215]
    for i in range(3):
        s += rc(hx[i], 100, hx[i + 1] - hx[i], 50, "haus", 'style="stroke:none"')
    s += rc(232, 104, 40, 42, "haus", 'style="stroke:none"')
    s += ln(20, 150, 215, 150, "ws") + ln(232, 146, 272, 146, "ws")
    s += ln(20, 100, 215, 100, "wf") + ln(20, 100, 20, 150, "wf") + ln(215, 100, 215, 150, "wf")
    s += ln(232, 104, 272, 104, "wf") + ln(232, 104, 232, 146, "wf") + ln(272, 104, 272, 146, "wf")
    s += ln(85, 100, 85, 150, "wn") + ln(150, 100, 150, 150, "wn")
    for x in list(range(32, 210, 15)) + [242, 256]:
        if abs(x - 85) > 5 and abs(x - 150) > 5:
            s += rc(x - 2.5, 147.5 if x < 220 else 143.5, 5, 5, "fen")
    s += rc(267.5, 116, 9, 5, "fen", 'transform="rotate(90 272 118.5)"') + rc(267.5, 130, 9, 5, "fen", 'transform="rotate(90 272 132.5)"')
    s += T("Nachbar", "neighbour", 117, 128, "k9") + T("Nachbar", "neighbour", 52, 128, "k9")
    s += T("frei", "free", 286, 128, "k9", "start")
    return s


def bild_waende_ansicht():
    s = ln(10, 160, 290, 160, "ln")
    s += poly([(20, 100), (215, 100), (215, 72), (20, 72)], "dach")
    xs = [20, 85, 150, 215]
    for i in range(3):
        s += rc(xs[i], 100, xs[i + 1] - xs[i], 60, "haus")
        for r in range(2):
            for c in range(3):
                s += rc(xs[i] + 11 + c * 18, 110 + r * 24, 8, 12, "fen")
    s += poly([(226, 106), (276, 106), (251, 80)], "dach") + rc(230, 106, 42, 54, "haus")
    for r in range(2):
        for c in range(2):
            s += rc(238 + c * 18, 116 + r * 22, 8, 12, "fen")
    s += T("ein durchlaufendes Dach", "one continuous roof", 117, 62, "hb")
    return s


def bild_grammatik(stufe):
    s = ln(10, 135, 190, 135, "ln")
    s += poly([(40, 50), (160, 50), (100, 16)], "dach") + rc(40, 50, 120, 85, "haus")
    if stufe >= 2:
        for y in (78.3, 106.6):
            s += ln(40, y, 160, y, "lb" if stufe == 2 else "lg")
    if stufe >= 3:
        for x in (64, 88, 112, 136):
            s += ln(x, 50, x, 135, "lb" if stufe == 3 else "lg", 'stroke-dasharray="3 2"' if stufe == 3 else "")
    if stufe >= 4:
        for r, y in enumerate((56, 84, 112)):
            for c in range(5):
                x = 40 + c * 24
                if r == 2 and c == 2:
                    s += rc(x + 6, y + 2, 12, 21, "fen")
                else:
                    s += rc(x + 7, y + 3, 10, 14, "fen")
        s += ln(36, 50, 164, 50, "wi")
    return s


# ------------------------------------------------------------------ Abschnitt 8: Messungen
def bild_strassenlaenge():
    x0, k = 250, 16.0          # px je km
    s = rc(x0 + 4.575 * k, 24, (7.716 - 4.575) * k, 156, "qband")
    s += ln(x0 + 5.685 * k, 20, x0 + 5.685 * k, 184, "medl")
    zeilen = [("Bergdörfer: mittlere Hälfte", "Mountain villages: middle half", None, None),
              ("erster Lauf (22.11.2026)", "first run (22 Nov 2026)", 22.6, "neg"),
              ("nach der Abstimmung, Saat 1", "after tuning, seed 1", 6.77, "pos"),
              ("Saat 4", "seed 4", 6.81, "pos"), ("Saat 7", "seed 7", 6.76, "pos")]
    for i, (de, en, w, cls) in enumerate(zeilen):
        y = 44 + i * 30
        s += T(de, en, x0 - 12, y + 4, "kl", "end")
        if w is None:
            s += f'<text class="wz" x="{x0 + 7.716 * k + 8:.1f}" y="{y + 4}" lang="de">Median 5,7 km, mittlere Hälfte 4,6–7,7 km</text>'
            s += f'<text class="wz" x="{x0 + 7.716 * k + 8:.1f}" y="{y + 4}" lang="en">median 5.7 km, middle half 4.6–7.7 km</text>'
            continue
        s += rc(x0, y - 7, w * k, 14, cls, 'rx="3"')
        s += f'<text class="wz" x="{x0 + w * k + 6:.1f}" y="{y + 4}" lang="de">{zde(w, 1)} km</text>'
        s += f'<text class="wz" x="{x0 + w * k + 6:.1f}" y="{y + 4}" lang="en">{zen(w, 1)} km</text>'
    for v in (0, 5, 10, 15, 20):
        s += f'<text class="ax" x="{x0 + v * k:.1f}" y="200" text-anchor="middle">{v} km</text>'
    return s


def bild_haeuserband():
    x0, b = 190, 300
    zeilen = [("Länge der Häuser", "Length of houses", 20, (8.7, 11.9, 16.2), (8.7, 9.0, 8.9), "m", 1, "11,9 m", "11.9 m", "8,7–9,0 m", "8.7–9.0 m"),
              ("Tiefe der Häuser", "Depth of houses", 14, (5.6, 7.8, 10.7), (6.4, 6.5, 6.2), "m", 1, "7,8 m", "7.8 m", "6,2–6,5 m", "6.2–6.5 m"),
              ("Anteil angebaut", "Share attached", 100, (20, 45, 80), (40, 49, 44), "%", 0, "45 %", "45%", "40–49 %", "40–49%")]
    s = T("Bergdörfer", "Villages", 552, 18, "ax", "start") + T("App", "App", 630, 18, "ax", "start")
    for i, (de, en, mx, (q1, md, q3), saaten, ein, nd, kd, ke, ad, ae) in enumerate(zeilen):
        y = 46 + i * 44
        sk = b / mx
        s += T(de, en, x0 - 14, y + 4, "kl", "end")
        s += ln(x0, y, x0 + b, y, "lg")
        s += rc(x0 + q1 * sk, y - 9, (q3 - q1) * sk, 18, "qband", 'rx="3"')
        s += ln(x0 + md * sk, y - 12, x0 + md * sk, y + 12, "medl2")
        for v in saaten:
            s += kreis(x0 + v * sk, y, 4.2, "knf")
        s += f'<text class="ax" x="{x0}" y="{y + 24}" text-anchor="middle">0</text>'
        s += f'<text class="ax" x="{x0 + b}" y="{y + 24}" text-anchor="middle">{mx} {ein}</text>'
        s += T(kd, ke, 552, y + 4, "wz", "start") + T(ad, ae, 630, y + 4, "wz", "start")
    y = 176
    s += rc(x0, y - 7, 22, 12, "qband", 'rx="2"') + T("mittlere Hälfte der Bergdörfer", "middle half of the villages", x0 + 28, y + 3, "k9", "start")
    s += ln(x0 + 214, y - 8, x0 + 214, y + 6, "medl2") + T("Median", "median", x0 + 222, y + 3, "k9", "start")
    s += kreis(x0 + 290, y - 1, 4, "knf") + T("App, Saaten 1, 4, 7", "app, seeds 1, 4, 7", x0 + 300, y + 3, "k9", "start")
    return s


TESTSATZ = [("Parish &amp; Müller", "Parish &amp; Müller", ["K"] * 5),
            ("Tensorfeld", "Tensor field", ["H", "H", "S", "H", "S"]),
            ("lokale Optimierung", "Local optimisation", ["H", "K", "K", "K", "H"]),
            ("Dorfschleife", "Village loop", ["H"] * 5)]
KLASSE = {"H": ("Haufendorf", "clustered village"), "K": ("Kleinstadt", "small town"), "S": ("Stadt", "town")}


def bild_testsatz():
    s = ""
    for j in range(5):
        s += T(f"Saat {j + 1}", f"Seed {j + 1}", 240 + j * 108, 22, "ax")
    for i, (de, en, reihe) in enumerate(TESTSATZ):
        y = 48 + i * 38
        s += T(de, en, 176, y + 4, "kl", "end")
        for j, k in enumerate(reihe):
            x = 192 + j * 108
            s += rc(x, y - 13, 96, 26, "chipb" if k == "H" else "chipr", 'rx="13"')
            s += T(*KLASSE[k], x + 48, y + 4, "k9")
    return s


# ------------------------------------------------------------------ Abschnitt 9: Grenzen
def bild_fehler():
    s = T("vorher: Berühren galt als Überlappen", "before: touching counted as overlap", 14, 20, "kt", "start")
    for k in range(6):
        x = 14 + k * 40
        weg = k % 2 == 1
        s += rc(x, 40, 40, 34, "ohne" if weg else "haus")
        if weg:
            s += kreuz(x + 20, 57, 8)
    s += T("jedes zweite Haus fiel weg", "every second house dropped", 134, 96, "kr")
    s += T("angebaut im Dorf: 35 %", "attached in the village: 35%", 134, 112, "kl")
    x1 = 330
    s += T("nachher: Prüfung mit 2 cm Abstand", "after: check with a 2 cm gap", x1, 20, "kt", "start")
    for k in range(6):
        s += rc(x1 + k * 40, 40, 40, 34, "hausb")
    s += T("alle bleiben stehen", "all of them stay", x1 + 120, 96, "hb")
    s += T("angebaut: 44 % (Bergdörfer 45 %)", "attached: 44% (villages 45%)", x1 + 120, 112, "kl")
    return s


# ------------------------------------------------------------------ Seite
CSS_EXTRA = r"""
.lh{stroke:var(--ink);stroke-width:2.6;fill:none;stroke-linecap:round;stroke-linejoin:round}
.ls{stroke:var(--ink2);stroke-width:1.3;fill:none;stroke-linecap:round;stroke-linejoin:round}
.lneu{stroke:var(--blue);stroke-width:2.6;fill:none;stroke-linecap:round}
.lneus{stroke:var(--blue);stroke-width:1.8;fill:none;stroke-linecap:round}
.vor{stroke:var(--blue);stroke-width:1.4;fill:none;stroke-dasharray:3 2.5;stroke-linecap:round}
.vorg{stroke:var(--grey);stroke-width:1.4;fill:none;stroke-dasharray:3 2.5}
.vorr{stroke:var(--red);stroke-width:1.6;fill:none;stroke-dasharray:4 3}
.ldn{stroke:var(--blue);stroke-width:1;fill:none}
.hl{stroke:var(--grey);stroke-width:.9;fill:none}
.was{fill:var(--blueSoft);stroke:none}
.dz{fill:var(--blue);fill-opacity:.1}
.lage{fill:var(--bg);stroke:var(--ink2);stroke-width:1.1}
.strb{stroke:var(--grey);stroke-opacity:.35;stroke-width:9;fill:none;stroke-linecap:butt}
.strbr{fill:none;stroke:var(--grey);stroke-opacity:.35;stroke-width:8}
.wegf{fill:var(--grey);fill-opacity:.35}
.pfad{stroke:var(--ink2);stroke-width:3;fill:none;stroke-linecap:round}
.fein .lh{stroke-width:1.8}.fein .ls{stroke-width:.9}.fein .r{stroke-width:.8}
.textfoto{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,360px);gap:clamp(20px,3vw,40px);align-items:start;margin-top:22px}
@media(max-width:760px){.textfoto{grid-template-columns:minmax(0,1fr)}}
.mit{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1;fill-opacity:.75}
.ohne{fill:var(--redSoft);stroke:var(--red);stroke-width:1.1}
.haus{fill:var(--room);stroke:var(--ink);stroke-width:1}
.hausb{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.4}
.dach{fill:var(--soft);stroke:var(--ink);stroke-width:1.2}
.fen{fill:var(--blueSoft);stroke:var(--blue);stroke-width:.8}
.garten{fill:var(--greenSoft)}
.gasse{stroke:var(--ink2);stroke-width:4.5}
.zuf{stroke:var(--blue);stroke-width:3.4;stroke-linecap:round}
.xx{stroke:var(--red);stroke-width:1.8;stroke-linecap:round}
.ws{stroke:var(--blue);stroke-width:3}
.wn{stroke:var(--grey);stroke-width:4}
.wf{stroke:var(--ink);stroke-width:1.3}
.kandg{fill:var(--bg);stroke:var(--grey);stroke-width:1.4}
.kandr{fill:var(--redSoft);stroke:var(--red);stroke-width:1.6}
.kandb{fill:var(--blue);stroke:var(--blue);stroke-width:1.4}
.chipr{fill:none;stroke:var(--grey);stroke-width:1.1}
.chipb{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.5}
.qband{fill:var(--blue2);fill-opacity:.55}
.medl{stroke:var(--ink2);stroke-width:1.3;stroke-dasharray:4 3}
.medl2{stroke:var(--ink);stroke-width:2}
.neg{fill:var(--red)}
.pos{fill:var(--blue)}
.nr{font-family:"Geist Mono",ui-monospace,monospace;font-size:11px;fill:var(--blue)}
.hb{font-size:10px;fill:var(--blue);font-weight:600}
.kr{font-size:10px;fill:var(--red);font-weight:600}
.zeichen{font-size:34px;font-weight:300;fill:var(--blue)}
.schmal{max-width:900px}
.bildpaar{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px;max-width:700px}
@media(max-width:620px){.bildpaar{grid-template-columns:minmax(0,1fr)}}
.zwei.oben{align-items:start}
.quellen a{overflow-wrap:anywhere}
"""

sp = '<div class="pfeil" aria-hidden="true">→</div>'

# 1 Worum es geht
A1 = abschnitt("aufgabe", "Worum es geht: aus drei Karten wird eine Siedlung", "What it is about: three maps become a settlement", f"""
  {P("Procedural Cities zeichnet eine Stadt nicht, sondern lässt sie nach Regeln wachsen. Hinein gehen drei Karten: das <b>Gelände</b> mit seinen Höhen, das <b>Wasser</b> und die <b>Bevölkerungsdichte</b>, also wo viele und wo wenige Menschen wohnen. Heraus kommt eine Siedlung mit Straßen, Blöcken, Grundstücken und Häusern.",
     "Procedural Cities does not draw a city; it lets it grow by rules. In go three maps: the <b>terrain</b> with its heights, the <b>water</b> and the <b>population density</b>, that is, where many and where few people live. Out comes a settlement with streets, blocks, plots and houses.")}
  <div class="weg" style="max-width:800px">
    {tafel(svg(bild_schichten(), "0 0 300 210", "Drei Karten"), "Drei Karten", "Three maps", "Gelände, Wasser und Dichte bilden die Eingabe.", "Terrain, water and density are the input.")}
    {sp}
    {tafel(svg(bild_stadt(), "0 0 160 130", "Siedlung"), "Eine Siedlung", "A settlement", "Straßen, Blöcke und Häuser entstehen daraus nach festen Regeln (schematisch).", "Streets, blocks and houses arise from them by fixed rules (schematic).")}
  </div>
  <div class="zwei" style="margin-top:22px">
    <div>
      {P("Es gibt zwei Vorlagen: die <b>Stadt an der Küste</b> (4 × 4 km, mit Meer, Hügeln und dichter Mitte) und das <b>Dorf am Hang</b> (600 × 600 m, so groß wie ein Ausschnitt unserer Sammlung von Bergdörfern). Die Stadt dient vor allem der Lehre und dem Bild, das Dorf dem Abgleich mit echten Dörfern.",
         "There are two templates: the <b>city on the coast</b> (4 × 4 km, with sea, hills and a dense centre) and the <b>village on the slope</b> (600 × 600 m, as large as one extract of our collection of mountain villages). The city mainly serves teaching and imagery, the village the comparison with real villages.")}
      {P("Zufall spielt mit, aber kontrolliert: Jeder Lauf hat eine <b>Saat</b>, eine Zahl, aus der alle Zufallszahlen folgen. Gleiche Saat und gleiche Einstellungen ergeben in derselben Rechenumgebung dasselbe Ergebnis; zwischen Browser und Testprogramm kann es kleine Unterschiede geben (siehe Grenzen).",
         "Chance plays a part, but under control: every run has a <b>seed</b>, a number from which all random numbers follow. The same seed and settings give the same result within the same computing environment; small differences can occur between the browser and the test program (see Limits).")}
      {lehre("Das Vorbild", "The model", "Die Idee stammt von Yoav Parish und Pascal Müller (2001). Wir haben ihr Verfahren nach dem Aufsatz neu geschrieben und bis zu den Häusern weitergeführt; Code haben wir nicht übernommen.",
             "The idea comes from Yoav Parish and Pascal Müller (2001). We rewrote their method from the paper and carried it on to the houses; we did not take over any code.")}
    </div>
    {tafel(svg(bild_saat(), "0 0 540 156", "Saat"), "Die Saat", "The seed", "Zweimal Saat 4 ergibt zweimal dasselbe Netz, Saat 5 ein anderes (schematisch).", "Seed 4 twice gives the same network twice, seed 5 a different one (schematic).")}
  </div>
""")

# 2 Sieben Schritte
A2 = abschnitt("kette", "Sieben Schritte, wie ein Staffellauf", "Seven steps, like a relay race", f"""
  {P("Die App arbeitet in sieben Schritten. Jeder übergibt dem nächsten seine Ergebnisse, wie in einem Staffellauf. Wichtig ist in unserer Umsetzung, dass dabei Wissen mitwandert: Eine Parzelle weiß, an welcher Straße sie liegt. Ein Haus weiß, welche Wand an einen Nachbarn grenzt, und dort setzt die Grammatik (die Regeln für Fassaden und Dächer) keine Fenster.",
     "The app works in seven steps. Each passes its results on to the next, as in a relay race. A key feature of our implementation is that knowledge travels along: a plot knows which street it lies on. A house knows which wall borders a neighbour, and there the grammar (the rules for facades and roofs) places no windows.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_kette(), "0 0 868 148", "Sieben Schritte", 868)}</figure>
  {P("Die drei Karten entstehen vorerst aus Zufallsrauschen, also aus einem zufällig erzeugten Muster von Werten. Die Höhenkarte ist so gebaut, dass später das echte Gelände eines Bergdorfs eingesetzt werden kann.",
     "For now the three maps are made from random noise, that is, a randomly generated pattern of values. The height map is built so that the real terrain of a mountain village can be inserted later.", "klein")}
""")

# 3 Straßen wachsen
FILM_WACHS = "".join([
    schritt(1, svg(netz_bild(1), label="1"), "Start in der Mitte", "Start in the centre", "Zwei Hauptstraßen laufen in entgegengesetzte Richtungen los. Gestrichelt: die nächsten Vorschläge.", "Two main roads set off in opposite directions. Dashed: the next proposals."),
    schritt(2, svg(netz_bild(2), label="2"), "Weiterwachsen", "Growing on", "Jede neue Straße schlägt ihre Fortsetzung vor. Hauptstraßen suchen die Richtung mit mehr Bewohnern.", "Each new road proposes its continuation. Main roads look for the direction with more residents."),
    schritt(3, svg(netz_bild(3), label="3"), "Abzweigen", "Branching", "Im rechten Winkel zweigen Nebenstraßen ab, etwas später als die Hauptstraße.", "Minor roads branch off at right angles, a little later than the main road."),
    schritt(4, svg(netz_bild(4), label="4"), "Verdichten", "Filling in", "Nebenstraßen wachsen weiter und zweigen selbst ab, aber nur, wo genug Menschen wohnen.", "Minor roads grow on and branch themselves, but only where enough people live."),
    schritt(5, svg(netz_bild(None, dichte=True), label="5"), "Fertig", "Done", "Unter einer Schwelle der Dichte (gestrichelt) zweigt nichts mehr ab. Neue Straßen schließen an alte an.", "Below a density threshold (dashed) nothing branches any more. New roads join old ones."),
])

A3 = abschnitt("wachsen", "Straßen wachsen wie Triebe", "Streets grow like shoots", f"""
  {P("Das Straßennetz wird nicht gezeichnet, es wächst. Jede neue Straße schlägt vor, wie es weitergeht: geradeaus oder seitlich abzweigen. Parish und Müller nennen das <b>globale Ziele</b>: wohin eine Straße will.",
     "The street network is not drawn; it grows. Each new road proposes how to go on: straight ahead or branching off to the side. Parish and Müller call these <b>global goals</b>: where a road wants to go.")}
  <div class="film">{FILM_WACHS}</div>
  <h3 style="margin-top:26px">{L("Eine Warteschlange regelt die Reihenfolge", "A queue sets the order")}</h3>
  {P("Die Vorschläge kommen in eine <b>Warteschlange</b>, wie Zettel an einer Pinnwand, sortiert nach ihrer Zeit. Der früheste wird zuerst geprüft. Wird die Straße gebaut, kommen ihre eigenen Vorschläge mit späterer Zeit dazu. Nebenstraßen, die von einer Hauptstraße abzweigen, kommen einige Schritte später an die Reihe (Stadt 5, Dorf 3); so laufen die Hauptstraßen voraus. Diese Lesart des Aufsatzes stammt aus Umsetzungen im Netz (tmwhere, phiresky).",
     "The proposals go into a <b>queue</b>, like notes on a pinboard, sorted by their time. The earliest is checked first. When the road is built, its own proposals are added with a later time. Minor roads branching off a main road get their turn a few steps later (city 5, village 3); that way the main roads run ahead. This reading of the paper comes from implementations on the web (tmwhere, phiresky).")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_warteschlange(), "0 0 690 186", "Warteschlange", 690)}</figure>
  <h3 style="margin-top:26px">{L("Vier Regelwerke, vier Charaktere", "Four rule sets, four characters")}</h3>
  {P("Welche Richtung eine Straße einschlägt, bestimmt das <b>Regelwerk</b>. Es gilt für die ganze Karte.", "Which direction a road takes is set by the <b>rule set</b>. It applies to the whole map.")}
  <div class="grid">
    {karte("Frei", "Free", "Fortsetzung mit etwas Streuung, Abzweige im rechten Winkel. Hauptstraßen suchen die höhere Dichte.", "Continuation with some scatter, branches at right angles. Main roads seek higher density.", ICO_REGEL["frei"])}
    {karte("Raster („New York“)", "Grid (“New York”)", "Straßen folgen einem rechtwinkligen Raster.", "Streets follow a right-angled grid.", ICO_REGEL["raster"])}
    {karte("Radial („Paris“)", "Radial (“Paris”)", "Straßen laufen strahlenförmig von der Mitte weg und in Ringen um sie herum.", "Streets radiate from the centre and run in rings around it.", ICO_REGEL["radial"])}
    {karte("Gelände („San Francisco“)", "Terrain (“San Francisco”)", "Straßen laufen dort weiter, wo die Steigung am geringsten ist.", "Streets continue where the slope is smallest.", ICO_REGEL["gelaende"])}
  </div>
""")

# 4 Prüfen und verbinden
FILM_CHECK = "".join([
    schritt(1, svg(bild_check("wasser"), "0 0 200 140", "Wasser"), "Wasser oder zu steil", "Water or too steep", "Der Vorschlag wird in 10°-Schritten gedreht, Hauptstraßen bis 60°, Nebenstraßen bis 30°. Hilft das nicht, wird er gekürzt.", "The proposal is turned in 10° steps, main roads up to 60°, minor roads up to 30°. If that does not help, it is shortened."),
    schritt(2, svg(bild_check("kreuzung"), "0 0 200 140", "Kreuzung"), "Kreuzung", "Crossing", "Kreuzt er eine Straße, entsteht dort ein Knoten. Die neue Straße schließt an, die gekreuzte wird geteilt.", "If it crosses a road, a node is created there. The new road joins it, the crossed one is split."),
    schritt(3, svg(bild_check("fang"), "0 0 200 140", "Fang"), "Fang", "Snap", "Liegt eine Kreuzung nahe am Ende (Kreis), wird die Straße dorthin gezogen.", "If a junction lies close to the end (circle), the road is pulled there."),
    schritt(4, svg(bild_check("verl"), "0 0 200 140", "Verlängern"), "Verlängern", "Extend", "Endet sie knapp vor einer Straße, wird sie bis dorthin verlängert.", "If it ends just short of a road, it is extended up to it."),
])

A4 = abschnitt("pruefen", "Prüfen und verbinden", "Check and connect", f"""
  {P("Nicht jeder Vorschlag darf gebaut werden. Vorher durchläuft er <b>lokale Bedingungen</b>, immer in derselben Reihenfolge. Sie sorgen dafür, dass das Netz zusammenhängt: keine Straße im Wasser, keine zu steile Rampe, keine Straße knapp neben einer anderen.",
     "Not every proposal may be built. First it passes through <b>local constraints</b>, always in the same order. They make sure the network hangs together: no road in the water, no ramp that is too steep, no road just beside another.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_pruefkette(), "0 0 912 122", "Prüfkette", 860)}</figure>
  <div class="film4">{FILM_CHECK}</div>
  <div class="zwei" style="margin-top:22px">
    <div>
      {lehre("Jede Kreuzung ist ein Knoten", "Every crossing is a node", "Keine Straße kreuzt eine andere, ohne dass dort ein Knoten liegt. Fachleute nennen so ein Netz einen <b>ebenen Graphen</b>. Nur dann sind die Flächen zwischen den Straßen sauber begrenzte Blöcke. Die letzte Regel, die <b>lichte Weite</b>, kam durch einen Test dazu: Im Raster lagen einmal zwei Straßen 0,45 mm nebeneinander, ohne Knoten; im Bild sah man nichts. Seither hält jeder Knoten so viel Abstand zu fremden Straßen, wie eine Nebenstraße breit ist (Stadt 10 m, Dorf 4,5 m); die Tests verlangen mindestens 1 m.",
             "No road crosses another without a node there. Specialists call such a network a <b>planar graph</b>. Only then are the areas between the streets cleanly bounded blocks. The last rule, the <b>clearance</b>, was added because of a test: in the grid two roads once lay 0.45 mm apart, without a node; nothing showed in the image. Since then every node keeps as much distance from other roads as a minor road is wide (city 10 m, village 4.5 m); the tests require at least 1 m.")}
      {P("<b>Am Hang:</b> Im Dorf wurden zuerst fast alle Abzweige verworfen, weil sie quer zum Hang zu steil waren; der erste Lauf hatte nur 18 Straßenstücke. Seither laufen Abzweige so schräg, dass sie unter 85 % der höchsten zulässigen Steigung bleiben.",
         "<b>On the slope:</b> in the village almost all branches were rejected at first, because they were too steep across the slope; the first run had only 18 road segments. Since then branches run so obliquely that they stay below 85% of the highest permitted slope.")}
    </div>
    {tafel(svg(bild_hang(), "0 0 340 168", "Hang"), "Abzweige am Hang", "Branches on the slope", "Im rechten Winkel liefe der Abzweig gerade bergauf und wäre zu steil. Schräg geführt bleibt er flach genug.", "At a right angle the branch would run straight uphill and be too steep. Led obliquely it stays flat enough.")}
  </div>
""")

# 5 Blöcke und Parzellen
FILM_BLOCK = "".join([
    schritt(1, svg(bild_block(1), label="1"), "Netz", "Network", "Vier Straßen umschließen eine Fläche.", "Four streets enclose an area."),
    schritt(2, svg(bild_block(2), label="2"), "Block finden", "Find the block", "An jeder Kreuzung im Uhrzeigersinn abbiegen, bis man wieder am Start ist.", "At each junction turn clockwise until you are back at the start."),
    schritt(3, svg(bild_block(3), label="3"), "Einrücken", "Inset", "Der Block rückt um die halbe Straßenbreite von der Straßenmitte ab.", "The block moves in from the street centre by half the street width."),
    schritt(4, svg(bild_block(4), label="4"), "Teilen", "Divide", "Der erste Schnitt läuft quer zur längsten Seite, ungefähr in der Mitte.", "The first cut runs across the longest side, roughly in the middle."),
    schritt(5, svg(bild_block(5), label="5"), "Weiter teilen", "Keep dividing", "Bis jedes Stück kleiner ist als die Zielfläche. Rot: Parzellen ohne Straße.", "Until each piece is smaller than the target area. Red: plots without a street."),
])

A5 = abschnitt("parzellen", "Blöcke und Parzellen", "Blocks and plots", f"""
  {P("Ist das Netz fertig, sind die Flächen dazwischen die <b>Blöcke</b>. Jeder Block wird dann in <b>Parzellen</b> geteilt, also in Grundstücke: immer quer zu seiner längsten Seite, ungefähr in der Mitte, bis jedes Stück kleiner ist als eine Zielfläche. Das ist wie ein Blatt Papier, das man immer wieder quer zur langen Seite durchschneidet.",
     "Once the network is finished, the areas in between are the <b>blocks</b>. Each block is then divided into <b>plots</b>: always across its longest side, roughly in the middle, until each piece is smaller than a target area. It is like a sheet of paper that you keep cutting across its long side.")}
  <div class="film">{FILM_BLOCK}</div>
  <p class="klein" lang="de">Bild 4 und 5 sind mit derselben Teilungsregel wie in der App nachgerechnet. Parzellen ohne Straßenkante wirft die App nicht weg, sie markiert sie rot.</p>
  <p class="klein" lang="en">Pictures 4 and 5 are recomputed with the same division rule as in the app. The app does not throw away plots without a street edge; it marks them red.</p>
  <h3 style="margin-top:26px">{L("Stichstraßen: Gassen in den Block schneiden", "Cul-de-sacs: cutting lanes into the block")}</h3>
  <div class="zwei oben">
    <div>
      {P("In großen Blöcken bleiben so viele Grundstücke im Inneren ohne Zugang. Diese Lücke haben wir selbst geschlossen; bei Parish und Müller gibt es dafür keine Regel. Der Schalter <b>Stichstraßen</b> schneidet Gassen in den Block, rechtwinklig von einer Straße oder einer früheren Gasse aus. Von vielen möglichen Gassen gewinnt die erste, die die Zahl der Grundstücke ohne Zugang wirklich senkt; kurze Gassen, die viele Grundstücke erreichen, sind am besten. Danach wird neu geteilt.",
         "In large blocks many plots in the interior are left without access. We closed this gap ourselves; Parish and Müller have no rule for it. The <b>cul-de-sacs</b> switch cuts lanes into the block, at right angles from a street or an earlier lane. Of many possible lanes, the first that really lowers the number of plots without access wins; short lanes that reach many plots are best. Then the block is divided again.")}
      <div class="zahlen">
        {zahl(L("7.086", "7,086"), "Parzellen ohne Zugang (Stadt, Saat 4, in der App)", "plots without access (city, seed 4, in the app)")}
        {zahl("74", "mit Stichstraßen, dafür 717 Gassen", "with cul-de-sacs, using 717 lanes")}
      </div>
      {P("Die meisten übrigen (56) liegen in zwei großen Randblöcken von 55 und 93 Hektar, in denen eigentlich Straßen fehlen. Der Zufall läuft je Block: Eine Gasse ändert nur ihren eigenen Block.",
         "Most of the rest (56) lie in two large edge blocks of 55 and 93 hectares, where streets are really missing. Chance works per block: a lane only changes its own block.", "klein")}
    </div>
    <div class="paar2" style="margin-top:0">
      {bild(IMG + "pc_a_stich_ohne.webp", "Block mit Parzellen ohne Zugang", "Block with plots without access", "Ohne Stichstraßen", "Without cul-de-sacs", "Rot: ein Block mit 144 Parzellen ohne Zugang (Stadt, Saat 4).", "Red: a block with 144 plots without access (city, seed 4).")}
      {bild(IMG + "pc_a_stich_mit.webp", "Derselbe Block mit Stichstraßen", "The same block with cul-de-sacs", "Mit Stichstraßen", "With cul-de-sacs", "Gassen (dunkelgrau) erschließen das Innere.", "Lanes (dark grey) open up the interior.")}
    </div>
  </div>
""")

# 6 Dorf
FILM_HOF = "".join([
    schritt(1, svg(bild_hof(1), "0 0 200 140", "1"), "Häuser am Weg", "Houses on the path", "Die Dorfschleife hat Hausplätze gesetzt.", "The village loop has placed the houses."),
    schritt(2, svg(bild_hof(2), "0 0 200 140", "2"), "Rechteck zum Weg", "Rectangle to the path", "Um jedes Haus liegt ein Rechteck, 26 m breit und 30 m tief, das zum Weg zeigt.", "Around each house lies a rectangle, 26 m wide and 30 m deep, facing the path."),
    schritt(3, svg(bild_hof(3), "0 0 200 140", "3"), "Mit Nachbarn teilen", "Share with neighbours", "Die Mitte zwischen zwei Häusern wird zur Grenze. Nichts überlappt.", "The midline between two houses becomes the boundary. Nothing overlaps."),
    schritt(4, svg(bild_hof(4), "0 0 200 140", "4"), "Weg und zweite Reihe", "Path and second row", "Der Weg schneidet ab. Das Haus in zweiter Reihe erreicht ihn über den Hof davor (blau).", "The path cuts off. The house in the second row reaches it through the yard in front (blue)."),
])

A6 = abschnitt("dorf", "Das Dorf: erst die Häuser, dann die Wege", "The village: houses first, then paths", f"""
  {P("Seit dem 25. November 2026 kennt die App weitere Verfahren. Für Dörfer am wichtigsten ist die <b>Dorfschleife</b>, vereinfacht nach Emilien und anderen (2012). Sie dreht die Reihenfolge um: Zuerst siedeln sich Häuser an, eines nach dem anderen, dann folgen die Wege.",
     "Since 25 November 2026 the app knows further methods. The most important for villages is the <b>village loop</b>, simplified after Emilien and others (2012). It turns the order around: first houses settle, one after another, then the paths follow.")}
  <div class="paar2" style="max-width:940px">
    {tafel(svg(bild_platz(), "0 0 320 172", "Platz suchen"), "1 · Ein Haus sucht seinen Platz", "1 · A house looks for its spot", "Von zufälligen Kandidaten gewinnt der beste: nah an Nachbarn, aber nicht zu nah, nicht weit vom Weg, möglichst flach.", "Of random candidates the best one wins: near neighbours but not too near, not far from the path, as flat as possible.")}
    {tafel(svg(bild_anschluss(), "0 0 320 172", "Anschluss"), "2 · Der billigste Weg", "2 · The cheapest path", "Steht das Haus nicht am Weg, wird es über den Weg mit den geringsten Kosten angeschlossen. Steigung kostet, vorhandene Wege sind billig.", "If the house does not stand on a path, it is connected by the path with the lowest cost. Slope costs, existing paths are cheap.")}
  </div>
  {P("Weil vorhandene Wege billiger sind, laufen neue Wege gern auf alten; so verästelt nicht alles. Am Hang bekommt ein Haus mit 80 % Wahrscheinlichkeit eine zweite Verbindung zur anderen Seite. Daraus entstehen Schleifen und damit Blöcke.",
     "Because existing paths are cheaper, new paths like to run on old ones; that way not everything branches out. On the slope a house gets a second link to the other side with 80% probability. That is how loops and therefore blocks arise.")}
  <h3 style="margin-top:22px">{L("Hofparzellen: Grundstücke um die Häuser", "Farmstead plots around the houses")}</h3>
  {P("In Dörfern stehen viele Höfe an offenen Wegen, nicht in geschlossenen Blöcken. Würde man nur Blöcke teilen, fehlte etwa die Hälfte der Bebauung. Darum bildet die App um die Häuser der Dorfschleife eigene Grundstücke, ohne geschlossene Blöcke zu brauchen. Im Dorf am Hang entstehen bei Saat 4 so 376 Hofstellen für 380 Häuser: Bei vier Häusern bliebe das Grundstück unter der Mindestgröße von 45 m². Alle Hofstellen haben Zugang, 79 davon über den Nachbarhof.",
     "In villages many farmsteads stand on open paths, not in closed blocks. If one only divided blocks, about half of the buildings would be missing. So the app forms plots around the houses of the village loop, without needing enclosed blocks. With seed 4 the village on the slope gets 376 farmstead plots for 380 houses: for four houses the plot would stay below the minimum size of 45 m². All farmstead plots have access, 79 of them through the neighbouring yard.")}
  <div class="film4">{FILM_HOF}</div>
  <p class="klein" lang="de">Nachgerechnet mit derselben Regel wie in der App: Rechteck zum Weg, Mittelsenkrechten zu den Nachbarn wie bei einem Voronoi-Diagramm (jeder Punkt gehört zum nächstgelegenen Haus), Schnitt am Weg.</p>
  <p class="klein" lang="en">Recomputed with the same rule as in the app: rectangle facing the path, perpendicular bisectors to the neighbours as in a Voronoi diagram (each point belongs to the nearest house), cut at the path.</p>
""")

# 7 Gebäude
FILM_GRAM = "".join([
    schritt(1, svg(bild_grammatik(1), "0 0 200 145", "1"), "Baukörper", "Mass", "Ein Kasten mit Dach, aus dem vorigen Schritt.", "A box with a roof, from the previous step."),
    schritt(2, svg(bild_grammatik(2), "0 0 200 145", "2"), "Geschosse", "Storeys", "Eine Regel teilt den Körper waagrecht.", "One rule divides the mass horizontally."),
    schritt(3, svg(bild_grammatik(3), "0 0 200 145", "3"), "Achsen", "Bays", "Eine zweite teilt jedes Geschoss in gleich breite Achsen, so oft es passt.", "A second divides each storey into bays of equal width, as often as they fit."),
    schritt(4, svg(bild_grammatik(4), "0 0 200 145", "4"), "Fenster und Gesims", "Windows and cornice", "In jede Achse kommt ein Fenster, unten eine Tür; ein Gesims schließt ab.", "Each bay gets a window, a door at the bottom; a cornice finishes it off."),
])

A7 = abschnitt("gebaeude", "Vom Grundstück zum Haus", "From plot to house", f"""
  {P("Auf Parzellen mit Zugang setzt die App einen <b>Baukörper</b> aus Rechteck-Kästen, sofern ein Haustyp hineinpasst. Die Regeln stammen aus unserer Konzeptstudie Campus: zehn Haustypen aus deren Katalog, dazu ein neuer Typ, das <b>schmale Stadthaus</b>: 5–9 m breit, 2–3 Geschosse, auf der Grenze gereiht. Die Dichte und die Parzelle selbst wählen den Typ.",
     "On plots with access the app places a <b>building mass</b> made of rectangular boxes, provided a building type fits. The rules come from our Campus concept study: ten building types from its catalogue, plus a new type, the <b>narrow town house</b>: 5–9 m wide, 2–3 storeys, built in a row on the boundary. The density and the plot itself choose the type.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_typen(), "0 0 640 164", "Typen", 640)}<figcaption>{L("<b>Typ nach Dichte</b>In der dichten Mitte stehen Straßenrandhäuser und Blockränder, am Rand Einzel-, Doppel- und Reihenhäuser.", "<b>Type by density</b>Street-edge buildings and perimeter blocks stand in the dense centre, detached, semi-detached and terraced houses at the edge.")}</figcaption></figure>
  <div style="margin-top:18px">
  {tafel(svg(bild_rueckfall(), "0 0 560 156", "Rückfallkette", 600), "Die Rückfallkette", "The fallback chain", "Beispiel aus dem Katalog der App: Parzelle mit 12 m Front und 400 m² bei mittlerer Dichte. Reihenhaus, Doppelhaus und Einzelhaus brauchen 17, 16 und 14 m Front, das schmale Stadthaus 5 m. Jede Kette der Stadt endet beim schmalen Stadthaus, im Dorf beim Gassenhaus. In der Stadt (Saat 4) fiel die Zahl der Parzellen ohne passenden Typ so von 1.035 auf 4.", "Example from the app's catalogue: a plot with 12 m frontage and 400 m² at medium density. Terraced, semi-detached and detached houses need 17, 16 and 14 m of frontage, the narrow town house 5 m. Every chain in the city ends with the narrow town house, in the village with the lane house. In the city (seed 4) the number of plots without a fitting type fell from 1,035 to 4.", "diag")}
  </div>
  <div style="max-width:var(--text, 680px);margin-top:14px">
    {P("Die längste Straßenkante der Parzelle gibt den Rahmen vor: vorn die Straße, hinten der Garten. Wie in der Campusstudie kann die App auf Wunsch (Schalter „GFZ halten“) eine Ziel-Dichte halten, die <b>Geschossflächenzahl</b> (Geschossfläche geteilt durch Grundstücksfläche): Alle Geschosszahlen werden mit einem gemeinsamen Faktor größer oder kleiner gerechnet, bis das Ziel so gut wie möglich stimmt; die Tests erlauben höchstens 10 % Abweichung nach oben oder unten.",
       "The longest street edge of the plot sets the frame: the street at the front, the garden at the back. As in the campus study, the app can, on request (switch “Hold FAR”), hold a target density, the <b>floor area ratio</b> (floor area divided by plot area): all storey counts are scaled up or down by a common factor until the target is met as closely as possible; the tests allow at most 10% deviation either way.")}
  </div>
  <h3 style="margin-top:26px">{L("Jede Wand weiß, was vor ihr liegt", "Every wall knows what lies in front of it")}</h3>
  {P("Jede Wand wird eingeordnet: <b>Straße</b>, <b>Nachbar</b> (ein anderer Kasten steht dicht davor) oder <b>frei</b>. An Nachbarwänden setzt die Grammatik keine Fenster, Türen und Gauben. Gereihte Häuser bekommen ein durchlaufendes Dach mit gleicher Neigung und Farbe.",
     "Each wall is classified: <b>street</b>, <b>neighbour</b> (another box stands close in front of it) or <b>free</b>. On neighbour walls the grammar places no windows, doors or dormers. Houses in a row get a continuous roof with the same pitch and colour.")}
  <div class="paar2" style="max-width:820px">
    {tafel(svg(bild_waende_plan(), "0 0 300 196", "Grundriss"), "Von oben", "From above", "Blau die Straßenwand, grau die Nachbarwände ohne Fenster, schwarz die freien Wände.", "Blue the street wall, grey the neighbour walls without windows, black the free walls.")}
    {tafel(svg(bild_waende_ansicht(), "0 0 300 196", "Ansicht"), "Von der Straße", "From the street", "Die drei gereihten Häuser teilen ein Dach; das freistehende hat ein eigenes.", "The three houses in a row share one roof; the free-standing one has its own.")}
  </div>
  <h3 style="margin-top:26px">{L("Eine Grammatik für Fassaden und Dächer", "A grammar for facades and roofs")}</h3>
  {P("Eine <b>Formgrammatik</b> arbeitet die Kästen zu Häusern aus. Sie funktioniert wie ein Rezept, das eine Form immer weiter zerlegt. Vorbild ist die Grammatik CGA von Müller und anderen (2006); unsere ist eine eigene, ähnliche Sprache. Ein Baukasten aus 69 Regeln kennt acht Stile, vom Putzbau über Gründerzeit und Fachwerk bis zum Bergdorf.",
     "A <b>shape grammar</b> turns the boxes into houses. It works like a recipe that keeps breaking a shape down. The model is the CGA grammar by Müller and others (2006); ours is a language of its own, similar to it. A kit of 69 rules knows eight styles, from render through Gründerzeit and half-timbering to the mountain village.")}
  <div class="film4">{FILM_GRAM}</div>
  <h3 style="margin-top:26px">{L("Zum Schluss ein Bild", "Finally, an image")}</h3>
  {P("Aus dem Blick in die 3D-Ansicht, einer Beschreibung der Szene und einem Prompt (einer Textanweisung an die KI) macht ein KI-Renderer ein Bild. Lage, Höhe und Dachform der Gebäude sollen der Vorlage entsprechen; die Fassaden erzeugt die KI neu.",
     "From the view in the 3D window, a description of the scene and a prompt (a written instruction to the AI), an AI renderer makes an image. The position, height and roof shape of the buildings are meant to follow the template; the AI generates new facades.")}
  <div style="max-width:760px">{bild(IMG + "pc_ki_paar4.webp", "Vorlage aus der App und KI-Bild", "Template from the app and AI image", "Vorlage und KI-Bild", "Template and AI image", "Links die Vorlage aus der App, rechts das KI-Bild (Google Gemini), Saat 8312.", "Left the template from the app, right the AI image (Google Gemini), seed 8312.")}</div>
""")

# 8 Ergebnisse
A8 = abschnitt("ergebnis", "Was herauskommt, und wie gut es passt", "What comes out, and how well it fits", f"""
  {P("Ein Bild kann täuschen. Deshalb messen wir. Für das Dorf haben wir 332 Bergdörfer aus OpenStreetMap vermessen: wie lang die Straßen sind, wie groß die Häuser, wie viele aneinandergebaut. Dann haben wir die Einstellungen von Hand so nachgestellt, dass das erzeugte Dorf in denselben Bereich fällt.",
     "An image can deceive. That is why we measure. For the village we measured 332 mountain villages from OpenStreetMap: how long the streets are, how large the houses, how many are built against each other. Then we adjusted the settings by hand so that the generated village falls into the same range.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_strassenlaenge(), "0 0 700 208", "Straßenlänge", 700)}<figcaption>{L("<b>Straßenlänge je Dorf (600 × 600 m)</b>Hinterlegt die mittlere Hälfte der echten Bergdörfer (alles zwischen dem unteren und dem oberen Viertel), gestrichelt der Median (der Wert in der Mitte, wenn man alle Dörfer der Größe nach ordnet). Der erste Lauf erzeugte 22,6 km, ein dichtes Fischgrätmuster. Nach neuen Werten für vier Einstellungen sind es 6,8 km.", "<b>Street length per village (600 × 600 m)</b>Shaded the middle half of the real mountain villages (everything between the lower and the upper quarter), dashed the median (the middle value when all villages are ranked by size). The first run produced 22.6 km, a dense herringbone pattern. With new values for four settings it is 6.8 km.")}</figcaption></figure>
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_haeuserband(), "0 0 700 190", "Häuser", 700)}<figcaption>{L("<b>Häuser im Dorf</b>Länge, Tiefe und Anteil angebauter Häuser liegen bei den Saaten 1, 4 und 7 in der mittleren Hälfte der 85.535 Häuser aus den Bergdörfern. Ein Test prüft das bei jedem Bau der App.", "<b>Houses in the village</b>Length, depth and share of attached houses lie, for seeds 1, 4 and 7, in the middle half of the 85,535 houses from the mountain villages. A test checks this every time the app is built.")}</figcaption></figure>
  {lehre("Eine Faustregel, die nicht stimmt", "A rule of thumb that does not hold", "„First parallel zum Hang“ gilt nur für 46 % der länglichen Häuser; ein Drittel steht quer, mit dem Giebel zur Gasse. Der Dorfkatalog stellt deshalb 35 % der Gassenhäuser mit dem Giebel zur Gasse.",
         "“Ridge parallel to the slope” holds for only 46% of the elongated houses; a third stand across, gable to the lane. The village catalogue therefore places 35% of the lane houses with the gable to the lane.")}
  <h3 style="margin-top:26px">{L("Welchem echten Ort ähnelt das Ergebnis?", "Which real place does the result resemble?")}</h3>
  {P("Zum Vergleich haben wir 40 reale Orte in acht Klassen vermessen, von der Rasterstadt über Altstädte und Vororte bis zum Haufendorf und zum Rundling. Gemessen wird die Struktur, nicht das Aussehen: wie geordnet das Netz ist (nach Boeing 2019), wie viele Kreuzungen und Sackgassen es hat, wie groß die Blöcke sind, wie dicht bebaut wird. Die App sucht für jedes erzeugte Netz die nächste Klasse. Ob das Verfahren trennt, haben wir an den realen Orten selbst geprüft: Jeder Ort wird nur mit den übrigen verglichen. Bei 60 % steht seine tatsächliche Klasse an erster Stelle, bei 85 % unter den ersten zwei. Wer zufällig eine von acht Klassen wählt, träfe nur in 12,5 % der Fälle.",
     "For comparison we measured 40 real places in eight classes, from the grid city through old towns and suburbs to the clustered village and the round village. What is measured is the structure, not the look: how ordered the network is (after Boeing 2019), how many crossings and dead ends it has, how large the blocks are, how densely it is built up. The app finds the nearest class for each generated network. Whether the method separates the classes we checked on the real places themselves: each place is compared only with the others. For 60% its actual class ranks first, for 85% among the first two. Picking one of eight classes at random would be right in only 12.5% of cases.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_testsatz(), "0 0 740 196", "Testsatz", 700)}<figcaption>{L("<b>Nächste Klasse im Dorf am Hang, Saaten 1–5</b>Die Dorfschleife landet in allen fünf Läufen beim Haufendorf, Parish und Müller immer bei der Kleinstadt (mittelalterlich, ummauert). „Stadt“ heißt Altstadt mit Erweiterung. Tensorfeld (nach Chen und anderen 2008) und lokale Optimierung (nach Barthélemy und Flammini 2008) sind zwei weitere Straßenverfahren der App; keines erreicht den Rundling mit seinem Ring um einen Anger.", "<b>Nearest class in the village on the slope, seeds 1–5</b>The village loop lands on the clustered village in all five runs, Parish and Müller always on the small town (medieval, walled). “Town” means old town with extension. Tensor field (after Chen and others 2008) and local optimisation (after Barthélemy and Flammini 2008) are two further street methods of the app; none reaches the round village with its ring around a village green.")}</figcaption></figure>
""")

# 9 Grenzen
A9 = abschnitt("grenzen", "Grenzen, und was Prüfer gefunden haben", "Limits, and what the checkers found", f"""
  {P("114 automatische Testfälle in zehn Testdateien laufen vor jedem Bau der App und prüfen Regeln statt Bilder: Netz eben und trocken, Parzellen ohne Überdeckung, gleiche Saat, gleiches Ergebnis. Drei unabhängige Prüfungen haben zusammen 30 Befunde aufgedeckt, alle behoben. Viele fielen im Bild nicht auf. Fehlerfrei ist die App damit nicht: Tests und Prüfungen finden nur, wonach sie suchen. Ein Beispiel:",
     "114 automatic test cases in ten test files run before every build of the app and check rules rather than images: network planar and dry, plots without overlap, same seed, same result. Three independent reviews uncovered 30 findings in all, every one of them fixed. Many did not show in the image. That does not make the app free of errors: tests and reviews only find what they look for. One example:")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_fehler(), "0 0 600 122", "Fehler", 600)}<figcaption>{L("<b>Jedes zweite Haus fiel weg</b>Das Programm hielt Häuser, die sich nur an einer Kante berühren, für überlappend und löschte in jeder Reihe jedes zweite. Aufgefallen ist das beim Bau der durchlaufenden Dächer.", "<b>Every second house dropped</b>The program treated houses that only touch along an edge as overlapping and deleted every second one in each row. This came to light when the continuous roofs were built.")}</figcaption></figure>
  <div class="zwei oben" style="margin-top:22px">
    <ul class="plain">
      <li>{L("<b>Der Hang macht lange Streifen.</b> Das Gelände fällt im Mittel um 25 %, also 25 m Höhe auf 100 m waagerechter Strecke; Wege dürfen höchstens 20 % steigen. Die Blöcke der Dorfschleife werden daher lange Streifen entlang der Höhenlinien: Ihre Kompaktheit, ein Maß dafür, wie gedrungen sie sind, liegt bei 0,34 (Median der Saaten 1–5), bei allen realen Klassen bei 0,70 bis 0,74. Einstellungen ändern daran nichts, flacheres Gelände schon (Relief halb so hoch: etwa 0,5).", "<b>The slope makes long strips.</b> The terrain falls by 25% on average, that is 25 m of height over 100 m horizontally; paths may rise by at most 20%. The blocks of the village loop therefore become long strips along the contours: their compactness, a measure of how squat they are, is 0.34 (median of seeds 1–5), for all real classes 0.70 to 0.74. Settings do not change this, flatter terrain does (relief halved: about 0.5).")}</li>
      <li>{L("<b>Nur Rechtecke, viele Faustwerte.</b> Alle Baukörper sind Rechtecke. Geschosszahlen und Dachneigungen fehlen in OpenStreetMap weitgehend; im Dorf gelten Faustwerte (2–4 Geschosse, Dach 18–28°).", "<b>Only rectangles, many rules of thumb.</b> All building masses are rectangles. Storey counts and roof pitches are largely missing in OpenStreetMap; in the village rules of thumb apply (2–4 storeys, roof 18–28°).")}</li>
      <li>{L("<b>Ein Durchschnittsdorf.</b> Das Dorf ist auf alle 332 Bergdörfer zusammen abgestimmt, nicht auf die Eigenart eines einzelnen Ortes. Für die Stadt gibt es gar keine Sammlung echter Vergleichsorte (Korpus); ihre Maße stammen aus der Campusstudie, von Dieter Prinz (1995) und aus Faustwerten.", "<b>An average village.</b> The village is tuned to all 332 mountain villages together, not to the distinctive layout of any one place. For the city there is no collection of real reference places (corpus) at all; its dimensions come from the campus study, from Dieter Prinz (1995) and from rules of thumb.")}</li>
    </ul>
    <ul class="plain">
      <li>{L("<b>Keine räumlichen Muster.</b> Gassenverlauf, Platzfolgen oder die Verteilung der Dichte prüft noch kein Test.", "<b>No spatial patterns.</b> No test yet checks the course of lanes, sequences of squares or the distribution of density.")}</li>
      <li>{L("<b>Kein Hoftyp.</b> Wohnhaus, Stall und Scheune, die um einen Hof aneinanderstoßen, fehlen noch.", "<b>No farmstead type.</b> Dwelling, stable and barn abutting around a yard are still missing.")}</li>
      <li>{L("<b>Gleiche Saat, gleiches Ergebnis – nur in einer Umgebung.</b> Browser und Node (die Umgebung, in der die Tests außerhalb des Browsers laufen) rechnen minimal anders, die Wahl der Gassen verstärkt das: Für die Stadt mit Stichstraßen (Saat 4) zählt die App im Browser 15.439 Parzellen, davon 74 ohne Zugang, die Tests in Node 14.661 und 50. Diese Seite nennt die Zahlen der App.", "<b>Same seed, same result – only within one environment.</b> The browser and Node (the environment that runs the tests outside the browser) compute minimally differently, and the choice of lanes amplifies this: for the city with cul-de-sacs (seed 4) the app in the browser counts 15,439 plots, 74 of them without access, the tests in Node 14,661 and 50. This page gives the app's figures.")}</li>
    </ul>
  </div>
""")

# 10 Planung
A10 = abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?", f"""
  <div class="zwei oben">
    <div>
      {lehre("Regeln werden sichtbar", "Rules become visible", "Wenige Regeln für Wachstum, Prüfung, Teilung und Bebauung erzeugen ganze Siedlungen. Wer eine Regel ändert, etwa das Regelwerk oder die Zielfläche der Parzellen, sieht gleich, was sie für Netz, Blöcke und Grundstücke bedeutet. So lassen sich Regeln besprechen, bevor jemand zeichnet.",
             "A few rules for growth, checking, division and building produce whole settlements. Anyone who changes a rule, such as the rule set or the target area of the plots, sees at once what it means for network, blocks and plots. Rules can thus be discussed before anyone draws.")}
      {lehre("Erschließung zeigt sich früh", "Access shows up early", "Schon die einfache Teilung lässt in großen Blöcken Tausende Grundstücke ohne Straße zurück. Wo auch Gassen nicht helfen, wie in Randblöcken von 55 und 93 Hektar, fehlen eigentlich Straßen. Das Modell macht solche Lücken sichtbar, bevor ein Plan im Detail steht.",
             "Even simple division leaves thousands of plots without a street in large blocks. Where lanes do not help either, as in edge blocks of 55 and 93 hectares, streets are really missing. The model makes such gaps visible before a plan is worked out in detail.")}
      {lehre("Messen statt nur anschauen", "Measure, do not just look", "Ob eine Siedlung einem Ortstyp ähnelt, zeigen gleiche Kennzahlen für erzeugte und reale Orte: Ordnung des Netzes, Kreuzungen, Blockgröße, Bebauung. Mit denselben Zahlen ließen sich auch eigene Entwürfe neben reale Orte stellen.",
             "Whether a settlement resembles a type of place is shown by the same indicators for generated and real places: order of the network, crossings, block size, buildings. The same figures could also place one's own designs beside real places.")}
    </div>
    <div>
      {lehre("Faustregeln an Daten prüfen", "Check rules of thumb against data", "Die Daten widerlegen „First parallel zum Hang“ für mehr als die Hälfte der länglichen Häuser. Regeln, die als ortstypisch gelten, lohnt es, an echten Orten nachzumessen, bevor man sie vorschreibt.",
             "The data refute “ridge parallel to the slope” for more than half of the elongated houses. Rules that are held to be typical of a place are worth measuring against real places before prescribing them.")}
      {lehre("Das Gelände prägt die Struktur", "Terrain shapes the structure", "Am steilen Hang entstehen lange Streifenblöcke entlang der Höhenlinien, gleich wie man die Dorfschleife einstellt. Wer am Hang plant, plant mit dieser Vorgabe.",
             "On the steep slope long strip blocks arise along the contours, however the village loop is set. Whoever plans on a slope plans with this given.")}
      {lehre("Werkzeug, kein Ersatz", "A tool, not a substitute", "Die App ersetzt keinen Entwurf. Sie ist ein Werkzeug für Lehre, Varianten und Vergleiche. Wahl der Vorlage und des Regelwerks, das Schreiben der Regeln, das Setzen der Werte und das Urteil bleiben beim Menschen.",
             "The app does not replace design. It is a tool for teaching, variants and comparisons. The choice of template and rule set, writing the rules, setting the values and the judgement stay with people.")}
    </div>
  </div>
""")

QUELLEN = [
    ("Parish, Y. I. H. &amp; Müller, P. (2001): Procedural Modeling of Cities. <i>Proceedings of SIGGRAPH 2001</i>, 301–308.", "https://doi.org/10.1145/383259.383292"),
    ("tmwhere: Procedural city generation.", "http://www.tmwhere.com/city_generation.html"),
    ("phiresky (Robin) (2015): Procedural Modeling of Cities. Proseminar, KIT.", "https://phiresky.github.io/procedural-cities/"),
    ("Müller, P., Wonka, P., Haegler, S., Ulmer, A. &amp; Van Gool, L. (2006): Procedural Modeling of Buildings. <i>ACM Transactions on Graphics</i> 25 (3), 614–623.", "https://doi.org/10.1145/1141911.1141931"),
    ("Chen, G., Esch, G., Wonka, P., Müller, P. &amp; Zhang, E. (2008): Interactive Procedural Street Modeling. <i>ACM Transactions on Graphics</i> 27 (3).", "https://doi.org/10.1145/1360612.1360702"),
    ("Barthélemy, M. &amp; Flammini, A. (2008): Modeling Urban Street Patterns. <i>Physical Review Letters</i> 100, 138702.", "https://doi.org/10.1103/PhysRevLett.100.138702"),
    ("Emilien, E., Bernhardt, A., Peytavie, A., Cani, M.-P. &amp; Galin, E. (2012): Procedural Generation of Villages on Arbitrary Terrains. <i>The Visual Computer</i> 28, 809–818.", "https://doi.org/10.1007/s00371-012-0699-7"),
    ("Boeing, G. (2019): Urban spatial order: street network orientation, configuration, and entropy. <i>Applied Network Science</i> 4, 67.", "https://doi.org/10.1007/s41109-019-0189-1"),
    ("Prinz, D. (1995): <i>Städtebau</i>. Stuttgart: Kohlhammer.", None),
    (L("Konzeptstudie Campus, KI Lab, 2026.", "Campus concept study, KI Lab, 2026."), "https://entwurfsforschung.de/lab/campus/"),
    (L("Bergdörfer-Sammlung, KI Lab, 2026 (Daten © OpenStreetMap-Mitwirkende, ODbL).", "Mountain village collection, KI Lab, 2026 (data © OpenStreetMap contributors, ODbL)."), "https://entwurfsforschung.de/lab/siedlungsanalyse/bergdoerfer.html"),
    (L("Testsatz realer Orte: © OpenStreetMap-Mitwirkende, ODbL, über die Overpass-API.", "Test set of real places: © OpenStreetMap contributors, ODbL, via the Overpass API."), "https://www.openstreetmap.org/copyright"),
    (L("Methodenbeschreibung Procedural Cities.", "Method description Procedural Cities."), "https://entwurfsforschung.de/lab/methode/procedural-cities/"),
]

NAV = [("aufgabe", "Worum es geht", "What it is about"), ("kette", "Sieben Schritte", "Seven steps"), ("wachsen", "Straßen wachsen", "Streets grow"),
       ("pruefen", "Prüfen", "Checking"), ("parzellen", "Parzellen", "Plots"), ("dorf", "Dorf", "Village"), ("gebaeude", "Häuser", "Houses"),
       ("ergebnis", "Ergebnisse", "Results"), ("grenzen", "Grenzen", "Limits"), ("planung", "Für die Planung", "For planning")]

html = seite(
    doku_id="proceduralcities",
    titel=("So entsteht eine Stadt aus wenigen Regeln", "How a city grows from a few rules"),
    kicker=("Procedural Cities · einfach erklärt", "Procedural Cities · explained simply"),
    lead=("Procedural Cities lässt eine Stadt an der Küste oder ein Dorf am Hang Schritt für Schritt entstehen. Straßen wachsen und werden geprüft, die Blöcke dazwischen werden in Grundstücke geteilt, und auf Grundstücke mit Zugang kommt ein Haus, wenn ein Haustyp passt – alles nach wenigen, einfachen Regeln.",
          "Procedural Cities lets a city on the coast or a village on a slope arise step by step. Streets grow and are checked, the blocks in between are divided into plots, and plots with access get a house if a building type fits – all by a few simple rules."),
    beschreibung=("Einfach erklärt, mit Schaubildern: wie Procedural Cities aus wachsenden Straßen, Prüfregeln, Parzellen und Gebäuderegeln eine Stadt oder ein Dorf erzeugt.",
                  "Explained simply, with diagrams: how Procedural Cities generates a city or a village from growing streets, checking rules, plots and building rules."),
    knoepfe=[(APP, "Procedural Cities ausprobieren", "Try Procedural Cities")],
    nav=NAV,
    inhalt=A1 + A2 + A3 + A4 + A5 + A6 + A7 + A8 + A9 + A10,
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

META = {
    "titel": {"de": "So entsteht eine Stadt aus wenigen Regeln", "en": "How a city grows from a few rules"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: wachsende Straßen, Prüfen und Verbinden, Blöcke und Parzellen, Dorfschleife, Häuser und der Abgleich mit echten Orten.",
             "en": "Explained simply, with diagrams: growing streets, checking and connecting, blocks and plots, the village loop, houses and the comparison with real places."},
    "cover": "img/proceduralcities/pc_a_modell.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, META)
