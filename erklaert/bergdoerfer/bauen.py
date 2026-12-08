"""Erklärseite „So funktionieren die Bergdörfer“ (einfach erklärt) für lab/doku/#bergdoerfer.

Wie wir 332 Bergdörfer aus offenen Karten erfassen, messen, vergleichen und mit einem Wachstumsverfahren aus dem
Gelände nachbauen, und was dabei herauskommt. Einfache Sprache, viele Schaubilder (SVG im Code), DE und EN in einer Datei.
Quelle der Inhalte: die Dokumentation lab/doku/#bergdoerfer (Stand 3.12.2026) und Apps/bergdoerfer/METHODE.md.

Aufruf:  py -3 erklaert/bergdoerfer/bauen.py   →  erklaert/bergdoerfer/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F401,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/bergdoerfer/"
APP = "/lab/siedlungsanalyse/bergdoerfer.html"


def de(x, n=3):
    """Zahl deutsch mit Komma."""
    return f"{x:.{n}f}".replace(".", ",")


def zz(x, n=3):
    """Zahl in beiden Sprachen (Komma / Punkt)."""
    return L(de(x, n), f"{x:.{n}f}")


# ====================================================================== Grundgeometrie eines schematischen Hangdorfs
# Höhenlinien verlaufen leicht gewellt von links nach rechts, der Hang fällt nach unten ab.
def yc(x, c):
    return c + 5 * math.sin(x / 24 + 0.3)


def ang(x):
    return math.degrees(math.atan(5 / 24 * math.cos(x / 24 + 0.3)))


def linie(pts, cls):
    return f'<polyline class="{cls}" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'


def kontur(c, x0=0, x1=160):
    return linie([(x, yc(x, c)) for x in range(x0, x1 + 1, 4)], "hl")


def konturen(h=130, x1=160):
    return "".join(kontur(c, 0, x1) for c in range(6, h + 6, 11))


def haus(x, y, w=7, d=4.5, a=None, cls="hs"):
    a = ang(x) if a is None else a
    return f'<rect class="{cls}" x="{x - w / 2:.1f}" y="{y - d / 2:.1f}" width="{w}" height="{d}" transform="rotate({a:.1f} {x:.1f} {y:.1f})"/>'


def haus_an(x, c, seite, cls="hs", w=7):
    return haus(x, yc(x, c) + seite * 4.2, w=w, cls=cls)


M = (80, yc(80, 67))                                   # Dorfmitte
WEG_B = [(x, yc(x, 67)) for x in range(0, 81, 4)]       # Zufahrt von links längs der Höhenlinie
WEG_A = [(40, 130), (112, 117), (56, 101), (108, 86), M]  # Zufahrt von unten in Kehren
GASSE = [(x, yc(x, 50)) for x in range(44, 125, 4)]     # Gasse längs der Höhenlinie
STICH = [(44, yc(44, 67)), (44, yc(44, 50))]            # Steile Verbindung nach oben
FUSS = [(127, 101), (110, 87)]                          # Fußweg vom frei stehenden Haus
SCHLEIFE = [(124, yc(124, 50)), (131, 64), (124, 79), (108, 86)]


def leg_haeuser(p, q, ts, seite=1, cls="hs"):
    (x1, y1), (x2, y2) = p, q
    a = math.degrees(math.atan2(y2 - y1, x2 - x1))
    l = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / l, (x2 - x1) / l
    return "".join(haus(x1 + (x2 - x1) * t + seite * 4.4 * nx, y1 + (y2 - y1) * t + seite * 4.4 * ny, a=a, cls=cls) for t in ts)


def haeuser3(cls):
    s = "".join(haus_an(x, 67, -1, cls) for x in (56, 65, 74, 81, 88))
    s += "".join(haus_an(x, 67, 1, cls) for x in (50, 60, 70))
    s += leg_haeuser((108, 86), M, (0.35, 0.62), 1, cls)
    s += haus(128, 104, cls=cls)
    return s


G_OBEN = (52, 61, 70, 79, 88, 97, 106, 115)
G_UNTEN = (58, 68, 100, 110)


def haeuser4(cls):
    return "".join(haus_an(x, 50, -1, cls) for x in G_OBEN) + "".join(haus_an(x, 50, 1, cls) for x in G_UNTEN)


def parzellen(cls):
    s = ""
    gr = [47.5] + [x + 4.5 for x in G_OBEN]
    for a, b in zip(gr, gr[1:]):
        pts = [(a, yc(a, 50) - 1.3), (a, yc(a, 50) - 13), (b, yc(b, 50) - 13), (b, yc(b, 50) - 1.3)]
        s += f'<polygon class="{cls}" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'
    for x in G_UNTEN:
        a, b = x - 4.5, x + 4.5
        pts = [(a, yc(a, 50) + 1.3), (a, yc(a, 50) + 8.6), (b, yc(b, 50) + 8.6), (b, yc(b, 50) + 1.3)]
        s += f'<polygon class="{cls}" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'
    return s


def mitte(label=True):
    s = f'<circle class="knf" cx="{M[0]}" cy="{M[1]:.1f}" r="2.6"/>'
    if label:
        s += T("Mitte", "centre", M[0] + 5, M[1] + 12, "nm", "start")
    return s


def dorf(stufe, hervor=True):
    """Schematisches Dorf nach Wachstumsschritt 1..6; neu Hinzugekommenes blau."""
    n = (lambda k: "n" if hervor and k == stufe else "")
    s = konturen()
    if stufe == 1:
        a = ang(M[0])
        for rx, ry in ((16, 6), (32, 12), (48, 18), (64, 24)):
            s += f'<ellipse class="ring" cx="{M[0]}" cy="{M[1]:.1f}" rx="{rx}" ry="{ry}" transform="rotate({a:.1f} {M[0]} {M[1]:.1f})"/>'
        return s + mitte(False)
    if stufe >= 6:
        s += parzellen("pz" if hervor else "pzg")
    s += linie(WEG_A, "wg" + n(2)) + linie(WEG_B, "wg" + n(2))
    if stufe >= 4:
        s += linie(GASSE, "wg" + n(4)) + linie(STICH, "wg" + n(4)) + linie(FUSS, "wf" + n(4))
    if stufe >= 5:
        s += f'<path class="wg{n(5)}" d="M{SCHLEIFE[0][0]} {SCHLEIFE[0][1]:.1f} C 134 56, 132 74, 124 79 S 112 84, 108 86"/>'
    if stufe >= 3:
        s += haeuser3("hs" + n(3))
    if stufe >= 4:
        s += haeuser4("hs" + n(4))
    if stufe == 2:
        s += mitte(False)
    return s


def eingabe():
    s = konturen() + mitte()
    s += '<rect class="feld" x="2" y="2" width="156" height="126"/>'
    return s


# ====================================================================== Sammlung
def bild_daten():
    """Offene Daten → drei Ebenen → ein Plan."""
    s = ""
    for y, de_t, en_t, de_u, en_u in ((14, "OpenStreetMap", "OpenStreetMap", "Gebäude und Wege", "buildings and paths"),
                                      (92, "Höhenmodell", "Elevation model", "Gelände (EU-DEM, 25 m)", "terrain (EU-DEM, 25 m)")):
        s += f'<rect class="kast" x="6" y="{y}" width="150" height="58" rx="8"/>'
        s += T(de_t, en_t, 18, y + 24, "kt", "start") + T(de_u, en_u, 18, y + 42, "kl", "start")
    s += '<line class="ar" x1="162" y1="43" x2="188" y2="60" marker-end="url(#spitze)"/>'
    s += '<line class="ar" x1="162" y1="121" x2="188" y2="104" marker-end="url(#spitze)"/>'
    ebenen = [(konturen(), "Höhenlinien alle 5 m", "contours every 5 m"),
              (linie(WEG_A, "wg") + linie(WEG_B, "wg") + linie(GASSE, "wg") + linie(STICH, "wg"), "Wege", "paths"),
              (haeuser3("hs") + haeuser4("hs"), "Gebäude", "buildings")]
    for i, (inh, a, b) in enumerate(ebenen):
        x = 196 + i * 106
        s += f'<g transform="translate({x} 26) scale(0.6)"><rect class="kast" x="0" y="0" width="160" height="130"/>{inh}</g>'
        s += T(a, b, x + 48, 120, "kl")
    s += '<text class="kt" x="514" y="70" text-anchor="middle">=</text>'
    s += f'<g transform="translate(528 18) scale(0.74)"><rect class="kast" x="0" y="0" width="160" height="130"/>{dorf(5, False)}</g>'
    s += T("600 × 600 m, Norden oben", "600 × 600 m, north up", 587, 130, "kl")
    s += T("gleich für alle 332 Dörfer", "the same for all 332 villages", 587, 146, "kl")
    return s


def bild_trichter():
    stufen = [(360, "rund 69.600 Orte „village“ in OpenStreetMap, 15 Länder", "about 69,600 places tagged “village” in OpenStreetMap, 15 countries", "kast"),
              (230, "7.731 Orte genau geprüft", "7,731 places checked in detail", "kast"),
              (170, "332 Dörfer, 13 Länder", "332 villages, 13 countries", "kastb")]
    s = ""
    for i, (b, a, e, cls) in enumerate(stufen):
        y = 10 + i * 50
        x = 190 - b / 2
        s += f'<rect class="{cls}" x="{x}" y="{y}" width="{b}" height="34" rx="6"/>'
        s += T(a, e, 190, y + 21, "kl" if i < 2 else "kt")
        if i < 2:
            s += f'<line class="ar" x1="190" y1="{y + 36}" x2="190" y2="{y + 48}" marker-end="url(#spitze)"/>'
    s += T("feste Regeln", "fixed rules", 198, 56, "k9", "start")
    s += T("Durchsicht von Hand: 15 gestrichen", "review by hand: 15 removed", 198, 106, "k9", "start")
    return s


ICO = {
    "hoch": '<svg viewBox="0 0 44 44"><path class="ln" d="M3 38 L18 12 L26 24 L31 17 L41 38 Z"/><line class="ar" x1="9" y1="34" x2="9" y2="10" marker-end="url(#spitze)"/></svg>',
    "relief": '<svg viewBox="0 0 44 44"><path class="ln" d="M3 36 C 12 36, 16 10, 24 10 S 34 30, 41 30"/><line class="ar" x1="38" y1="34" x2="38" y2="12" marker-start="url(#spitze)" marker-end="url(#spitze)"/></svg>',
    "meer": '<svg viewBox="0 0 44 44"><path class="lg" d="M4 20 q5 -5 9 0 t9 0 t9 0 t9 0 M4 28 q5 -5 9 0 t9 0 t9 0 t9 0"/><line class="lb" x1="8" y1="38" x2="36" y2="8"/></svg>',
    "anzahl": '<svg viewBox="0 0 44 44">' + "".join(f'<rect class="fi" x="{4 + (i % 5) * 8}" y="{8 + (i // 5) * 8}" width="5" height="4"/>' for i in range(20)) + '</svg>',
    "kern": '<svg viewBox="0 0 44 44"><circle class="kastb" cx="22" cy="22" r="17" style="stroke-dasharray:3 2"/>' + "".join(f'<rect class="fi" x="{x}" y="{y}" width="5" height="4"/>' for x, y in ((12, 13), (19, 12), (26, 14), (11, 20), (18, 19), (25, 21), (14, 27), (21, 27), (28, 28))) + '</svg>',
    "weg": '<svg viewBox="0 0 44 44"><path class="ln" d="M3 26 C 14 20, 28 32, 41 24"/>' + "".join(f'<rect class="fi" x="{x}" y="{y}" width="6" height="4"/>' for x, y in ((6, 17), (15, 16), (24, 19), (33, 15), (10, 29), (20, 31), (31, 30))) + '</svg>',
}


def regel(ico, de_t, en_t, de_p, en_p):
    return karte(de_t, en_t, de_p, en_p, ICO[ico])


# ====================================================================== Wege, Nutzung, Zentralität
def bild_nutzung():
    kaesten = [("1 Angabe am Gebäude", "1 Tag on the building", "z. B. Laden, Kirche", "e.g. shop, church"),
               ("2 Laden in der Nähe", "2 Shop nearby", "Laden oder Einrichtung ≤ 5 m", "shop or facility ≤ 5 m"),
               ("3 Landnutzung", "3 Land use", "Fläche, in der es liegt:", "area it lies in:"),
               ("4 sonst", "4 Otherwise", "„unbekannt“", "“unknown”")]
    s = ""
    for i, (a, b, c, d) in enumerate(kaesten):
        x = 6 + i * 172
        s += f'<rect class="{"kastb" if i < 3 else "kast"}" x="{x}" y="10" width="156" height="66" rx="8"/>'
        s += T(a, b, x + 12, 32, "kt", "start") + T(c, d, x + 12, 52, "kl", "start")
        if i == 2:
            s += T("„vermutet“", "“presumed”", x + 12, 67, "kl", "start")
        if i < 3:
            s += f'<line class="arg" x1="{x + 158}" y1="43" x2="{x + 170}" y2="43" marker-end="url(#spitzeg)"/>'
    s += T("Pfeil: keine Angabe gefunden, nächste Stufe", "arrow: nothing found, next step", 6, 98, "k9", "start")
    return s


def bild_segmente():
    s = T("Wege aus der Karte", "paths from the map", 8, 16, "kl", "start")
    roh = [(10, 48), (24, 42), (33, 44), (46, 36), (58, 38), (70, 30), (84, 34), (98, 26), (112, 30), (126, 22), (140, 26), (152, 20), (166, 24), (188, 18)]
    s += linie(roh, "ln") + "".join(f'<circle class="kng" cx="{x}" cy="{y}" r="1.5"/>' for x, y in roh)
    s += linie([(98, 26), (102, 52), (110, 64)], "ln")
    s += '<line class="ar" x1="150" y1="58" x2="150" y2="86" marker-end="url(#spitze)"/>'
    s += T("gerade Stücke = Segmente", "straight pieces = segments", 8, 96, "kl", "start")
    seg = [(10, 136), (58, 126), (98, 114), (140, 112), (188, 106)]
    for (x1, y1), (x2, y2) in zip(seg, seg[1:]):
        s += f'<line class="lb" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    s += '<line class="lb" x1="98" y1="114" x2="110" y2="146"/>'
    s += "".join(f'<circle class="kn" cx="{x}" cy="{y}" r="2.6"/>' for x, y in seg + [(110, 146)])
    return s


def bild_choice():
    s = ""
    links = [(14, 50), (46, 50), (14, 85), (46, 85), (14, 120), (46, 120)]
    rechts = [(150, 50), (182, 50), (150, 85), (182, 85), (150, 120), (182, 120)]
    for grp in (links, rechts):
        for (x1, y1), (x2, y2) in ((grp[0], grp[1]), (grp[2], grp[3]), (grp[4], grp[5]), (grp[0], grp[2]), (grp[2], grp[4]), (grp[1], grp[3]), (grp[3], grp[5])):
            s += f'<line class="ln" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    for (x1, y1), (x2, y2) in (((22, 56), (176, 114)), ((22, 114), (174, 56)), ((30, 70), (166, 100))):
        s += f'<path class="ld" d="M{x1} {y1} Q 98 {85 + (y2 - y1) * 0.08} {x2} {y2}"/>'
    s += '<line class="tu" x1="46" y1="85" x2="150" y2="85"/>'
    s += T("alle Wege zwischen links und rechts", "every route between left and right", 98, 14, "kl")
    s += T("führen über dieses Stück", "crosses this piece", 98, 30, "kl")
    s += T("viel Durchgang", "much through-movement", 98, 146, "kt")
    return s


def bild_integration():
    s = ""
    c1, c2 = (80, 82), (120, 82)
    aeste = [(c1, (56, 52)), (c1, (44, 86)), (c1, (60, 116)), (c2, (146, 52)), (c2, (148, 108)), ((56, 52), (40, 40)),
             ((148, 108), (172, 124))]
    for (x1, y1), (x2, y2) in aeste:
        s += f'<line class="ln" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    s += f'<line class="tu" x1="{c1[0]}" y1="{c1[1]}" x2="{c2[0]}" y2="{c2[1]}"/>'
    s += '<line class="lg" x1="172" y1="124" x2="196" y2="138" style="stroke-width:3"/>'
    s += T("nah an allen anderen", "close to all others", 100, 22, "kt")
    s += '<line class="ar" x1="100" y1="30" x2="100" y2="74" marker-end="url(#spitze)"/>'
    s += T("weit weg", "far away", 162, 146, "kl", "end")
    return s


KORR = [("Anteil Handel", "Share of retail", 0.32, 0.07),
        ("Läden, Gastronomie", "Shops, restaurants", 0.29, 0.01),
        ("Wohnhäuser", "Dwellings", 0.30, -0.10),
        ("Kirchen", "Churches", 0.18, -0.03),
        ("Einrichtungen", "Public facilities", 0.12, -0.01),
        ("Tourismus", "Tourism", 0.10, -0.01),
        ("Ruinen, leer", "Ruins, empty", -0.01, -0.02)]


def bild_korrelation():
    x0, sk, zh, oben = 172, 470, 28, 52
    s = ""
    s += '<rect class="fb" x="10" y="8" width="12" height="10"/>' + T("Integration in Metern, Umkreis 300 m", "Integration in metres, radius 300 m", 28, 17, "kl", "start")
    s += '<rect class="fg" x="10" y="26" width="12" height="10"/>' + T("Choice nach Richtungswechseln, ohne Grenze", "Choice by changes of direction, no limit", 28, 35, "kl", "start")
    for i, (a, b, v1, v2) in enumerate(KORR):
        y = oben + i * zh
        s += T(a, b, x0 - 0.10 * sk - 12, y + 13, "kl", "end")
        for j, (v, cls) in enumerate(((v1, "fb"), (v2, "fg"))):
            yy = y + 2 + j * 10
            x, w = (x0, v * sk) if v >= 0 else (x0 + v * sk, -v * sk)
            s += f'<rect class="{cls}" x="{x:.1f}" y="{yy}" width="{max(w, 0.8):.1f}" height="9"/>'
            if j == 0:
                tx = x0 + max(v, 0) * sk + 5
                s += f'<text class="wz" x="{tx:.1f}" y="{yy + 8.5}" lang="de">{de(v, 2).replace("-", "−")}</text>'
                s += f'<text class="wz" x="{tx:.1f}" y="{yy + 8.5}" lang="en">{f"{v:.2f}".replace("-", "−")}</text>'
    unten = oben + len(KORR) * zh
    s += f'<line class="null" x1="{x0}" y1="{oben - 4}" x2="{x0}" y2="{unten}"/>'
    for v in (-0.1, 0.1, 0.2, 0.3):
        s += f'<line class="ld" x1="{x0 + v * sk}" y1="{oben - 4}" x2="{x0 + v * sk}" y2="{unten}"/>'
        t = f"{v:.1f}".replace("-", "−")
        s += f'<text class="ax" x="{x0 + v * sk}" y="{unten + 14}" text-anchor="middle" lang="de">{t.replace(".", ",")}</text><text class="ax" x="{x0 + v * sk}" y="{unten + 14}" text-anchor="middle" lang="en">{t}</text>'
    s += f'<text class="ax" x="{x0}" y="{unten + 14}" text-anchor="middle">0</text>'
    s += T("Korrelation: 0 = kein Zusammenhang, 1 = vollständiger", "Correlation: 0 = no relationship, 1 = complete", 10, unten + 34, "k9", "start")
    return s, unten + 40


def bild_gehzeit():
    s = "".join(f'<line class="hl" x1="10" y1="{y}" x2="330" y2="{y}"/>' for y in range(20, 131, 14))
    s += T("Höhenlinien", "contours", 326, 14, "k9", "end")
    s += '<line class="tu" x1="30" y1="104" x2="130" y2="104"/>'
    s += T("längs des Hangs", "along the slope", 80, 124, "kl")
    s += '<line class="tu" x1="230" y1="118" x2="230" y2="18"/>'
    s += T("den Hang", "up the", 240, 104, "kl", "start") + T("hinauf", "slope", 240, 118, "kl", "start")
    s += T("gleich lang", "same length", 165, 52, "kt")

    def uhr(cx, cy, r, z):
        a = math.radians(z * 30 - 90)
        return (f'<circle class="kn" cx="{cx}" cy="{cy}" r="{r}"/><line class="lb" x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r * 0.7}"/>'
                f'<line class="lb" x1="{cx}" y1="{cy}" x2="{cx + r * 0.7 * math.cos(a):.1f}" y2="{cy + r * 0.7 * math.sin(a):.1f}"/>')
    s += uhr(80, 76, 9, 2) + uhr(276, 50, 13, 7)
    s += T("kurz", "short", 94, 80, "kl", "start") + T("länger", "longer", 276, 80, "kl")
    return s


# ====================================================================== Nachbau: Kandidaten, Hangscheu, Kreislauf
def bild_kandidaten():
    pw = (lambda x: 88 + 6 * math.sin(x / 30))
    pa = (lambda x: math.degrees(math.atan(0.2 * math.cos(x / 30))))
    s = linie([(x, pw(x)) for x in range(0, 199, 6)], "wg")

    def h(x, y, a, cls, nr=""):
        r = haus(x, y, w=16, d=10, a=a, cls=cls)
        if nr:
            r += f'<text class="pk" x="{x}" y="{y + 3}" text-anchor="middle" style="fill:{"var(--bg)" if cls == "kandw" else "var(--ink)"}">{nr}</text>'
        return r
    s += h(34, pw(34) - 9, pa(34), "hs") + h(160, pw(160) + 9, pa(160), "hs")
    s += h(50, pw(50) - 9, pa(50), "kand", "2")
    s += h(104, pw(104) - 9, pa(104), "kandw", "1")
    s += h(128, 34, pa(128), "kand", "3")
    s += f'<rect class="lg" x="62" y="{pw(70) + 3:.1f}" width="20" height="26"/>' + h(72, pw(72) + 9, pa(72), "kand", "4")
    s += T("1 am Weg · 2 angebaut", "1 by the path · 2 attached", 4, 140, "k9", "start")
    s += T("3 frei gestreut · 4 in Reihe am Weg", "3 scattered · 4 in a row by the path", 4, 154, "k9", "start")
    s += '<line class="ar" x1="200" y1="80" x2="222" y2="80" marker-end="url(#spitze)"/>'
    teile = [("Nähe zur Mitte", "closeness to centre"), ("Hangneigung", "slope"), ("Rücken oder Mulde", "ridge or hollow"),
             ("Nachbarn", "neighbours"), ("Nähe zum Weg", "closeness to path"), ("Durchgang am Weg", "through-movement on path"), ("+ Zufall", "+ chance")]
    s += T("Interessensfeld", "Field of interest", 230, 14, "kt", "start")
    for i, (a, b) in enumerate(teile):
        y = 22 + i * 17
        s += f'<rect class="{"kast" if i < 6 else "kastb"}" x="230" y="{y}" width="150" height="14" rx="3"/>'
        s += T(a, b, 236, y + 10.5, "k9", "start")
    s += T("bester Kandidat wird gebaut", "best candidate is built", 305, 158, "kl")
    return s


def streu(rnd, n, inneres, mind=7.2, versuche=4000):
    pts = []
    for _ in range(versuche):
        if len(pts) >= n:
            break
        p = inneres(rnd)
        if p and all(math.hypot(p[0] - q[0], p[1] - q[1]) >= mind for q in pts):
            pts.append(p)
    return pts


def bild_hangscheu(hoch):
    s = konturen(120)
    cx, cy = 80, yc(80, 62)
    a = ang(80)
    rnd = random.Random(7)
    if hoch:
        for rx, ry in ((20, 6), (40, 12), (60, 18)):
            s += f'<ellipse class="ring" cx="{cx}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" transform="rotate({a:.1f} {cx} {cy:.1f})"/>'

        def inn(r):
            t, u = r.uniform(-1, 1), r.uniform(-1, 1)
            if t * t + u * u > 1:
                return None
            x = cx + t * 58
            return (x, yc(x, 62) + u * 11)
    else:
        for r in (14, 28, 42):
            s += f'<circle class="ring" cx="{cx}" cy="{cy:.1f}" r="{r}"/>'

        def inn(r):
            t, u = r.uniform(-1, 1), r.uniform(-1, 1)
            if t * t + u * u > 1:
                return None
            return (cx + t * 30, cy + u * 30)
    for x, y in streu(rnd, 30, inn):
        s += haus(x, y, w=6, d=4)
    s += f'<circle class="knf" cx="{cx}" cy="{cy:.1f}" r="2.4"/>'
    return s


def bild_kreislauf():
    k = [(6, "Parameter", "Parameters", "52 Zahlen + Zufall", "52 numbers + chance"),
         (136, "Wachstum", "Growth", "sechs Schritte", "six steps"),
         (266, "Nachbau", "Rebuild", "Wege, Häuser, Parzellen", "paths, houses, parcels"),
         (396, "Messen", "Measure", "33 Maße", "33 measures"),
         (526, "Ähnlichkeit", "Similarity", "zum Original", "to the original")]
    s = ""
    for i, (x, a, b, c, d) in enumerate(k):
        s += f'<rect class="{"kastb" if i in (0, 4) else "kast"}" x="{x}" y="14" width="114" height="54" rx="8"/>'
        s += T(a, b, x + 57, 36, "kt") + T(c, d, x + 57, 54, "k9")
        if i < 4:
            s += f'<line class="ar" x1="{x + 116}" y1="41" x2="{x + 134}" y2="41" marker-end="url(#spitze)"/>'
    s += '<rect class="kast" x="526" y="112" width="114" height="44" rx="8"/>' + T("Original", "Original", 583, 130, "kt") + T("mit denselben 33 Maßen", "same 33 measures", 583, 146, "k9")
    s += '<line class="ar" x1="583" y1="110" x2="583" y2="72" marker-end="url(#spitze)"/>'
    s += '<path class="ar" d="M545 70 C 520 200, 110 200, 63 72" marker-end="url(#spitze)"/>'
    s += T("Suche: Parameter ändern, bessere behalten", "Search: change parameters, keep better ones", 300, 112, "kl")
    s += T("jede Bewertung mit neuem Zufall", "every evaluation with fresh chance", 300, 128, "k9")
    return s


# ====================================================================== Ähnlichkeit
def plan_klein(seed, dx, dy, cls="hs"):
    rnd = random.Random(seed)

    def inn(r):
        x = r.uniform(8, 112)
        band = r.choice((34, 52, 70))
        return (x, yc(x, band) + r.uniform(-5, 5))
    s = f'<g transform="translate({dx} {dy})">'
    s += "".join(kontur(c, 0, 120) for c in range(8, 96, 11))
    s += '<rect class="kast" x="0" y="0" width="120" height="96"/>'
    for x, y in streu(rnd, 26, inn, mind=8):
        s += haus(x, y, w=6.5, d=4, cls=cls)
    return s + "</g>"


def bild_bild_struktur():
    s = plan_klein(11, 4, 22) + plan_klein(23, 148, 22)
    s += T("Original", "Original", 64, 14, "kt") + T("Nachbau", "Rebuild", 208, 14, "kt")
    s += '<g transform="translate(292 22)">' + "".join(kontur(c, 0, 120) for c in range(8, 96, 11)) + '<rect class="kast" x="0" y="0" width="120" height="96"/></g>'
    s += plan_klein(11, 292, 22, "hsg").replace('<rect class="kast" x="0" y="0" width="120" height="96"/>', "", 1)
    s += plan_klein(23, 292, 22, "hsb").replace('<rect class="kast" x="0" y="0" width="120" height="96"/>', "", 1)
    s += T("übereinandergelegt", "overlaid", 352, 14, "kt")
    s += T("Bild: kaum Deckung", "Image: little overlap", 352, 134, "kl")
    s += T("Struktur: Dichte, Hausgröße, Richtung, Hanglage ähnlich", "Structure: density, house size, direction, slope alike", 208, 152, "kl")
    return s


def bild_gruppen_ico():
    g = [("Dichte", "Density", "".join(f'<rect class="fi" x="{6 + (i % 4) * 11}" y="{6 + (i // 4) * 10}" width="7" height="5"/>' for i in range(12))),
         ("Gebäude", "Buildings", '<rect class="fi" x="10" y="12" width="30" height="16"/><line style="stroke:var(--bg);stroke-width:1.4" x1="10" y1="20" x2="40" y2="20"/>'),
         ("Lage im Gelände", "Position in terrain", '<path class="hl" d="M0 10 q25 -6 50 0 M0 20 q25 -6 50 0 M0 30 q25 -6 50 0"/>' + "".join(f'<rect class="fi" x="{x}" y="{y}" width="6" height="4"/>' for x, y in ((12, 13), (21, 12), (30, 13), (17, 23), (27, 22)))),
         ("Wege und Netz", "Paths and network", '<path class="ln" d="M2 30 L18 18 L34 22 L48 8 M18 18 L14 4 M34 22 L40 36"/>'),
         ("Zentralität", "Centrality", '<path class="ln" d="M2 30 L18 18 M34 22 L48 8 M18 18 L14 4 M34 22 L40 36"/><line class="tu" x1="18" y1="18" x2="34" y2="22"/>'),
         ("Parzellen", "Parcels", '<path class="lb" style="stroke-width:1" d="M2 36 H48 M2 36 V8 H14 V36 M14 8 H26 V36 M26 8 H38 V36 M38 8 H48 V36"/>' + "".join(f'<rect class="fi" x="{x}" y="28" width="7" height="6"/>' for x in (4, 16, 28, 40)))]
    s = ""
    for i, (a, b, ico) in enumerate(g):
        x = 8 + i * 100
        s += f'<g transform="translate({x + 22} 8)">{ico}</g>' + T(a, b, x + 47, 64, "kl")
    return s


def bild_skala():
    x0, x1 = 20, 340
    X = (lambda v: x0 + v * (x1 - x0))
    s = f'<line class="null" x1="{x0}" y1="62" x2="{x1}" y2="62"/>'
    for v in (0, 0.25, 0.5, 0.75, 1):
        s += f'<line class="null" x1="{X(v)}" y1="57" x2="{X(v)}" y2="67"/>'
        s += f'<text class="ax" x="{X(v)}" y="82" text-anchor="middle" lang="de">{de(v, 2) if v not in (0, 1) else int(v)}</text><text class="ax" x="{X(v)}" y="82" text-anchor="middle" lang="en">{f"{v:.2f}" if v not in (0, 1) else int(v)}</text>'
    s += f'<circle class="knf" cx="{X(1)}" cy="62" r="5"/>' + T("1 = gleich", "1 = identical", X(1), 44, "kt", "end")
    s += f'<circle class="kn" cx="{X(0.5)}" cy="62" r="5"/>' + T("0,5 = so verschieden wie zwei", "0.5 = as different as two", X(0.5), 26, "kl") + T("beliebige echte Bergdörfer", "arbitrary real mountain villages", X(0.5), 42, "kl")
    s += f'<circle class="kn" cx="{X(0.25)}" cy="62" r="4"/>' + T("doppelt so verschieden", "twice as different", X(0.25), 100, "k9")
    return s


def bild_rang():
    x0, x1, lo, hi = 66, 350, 0.30, 0.85
    X = (lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0))
    rnd = random.Random(4)
    s = ""
    for y, nach, extra, de_t, en_t in ((36, 0.70, [], "Rang 0", "Rank 0"), (96, 0.62, [0.645, 0.665], "Rang 2", "Rank 2")):
        s += f'<line class="lg" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>'
        werte = [min(max(rnd.gauss(0.48, 0.045), 0.33), nach - 0.03) for _ in range(50)] + extra
        for v in werte:
            s += f'<circle class="kng" cx="{X(v):.1f}" cy="{y + rnd.uniform(-6, 6):.1f}" r="2.3" fill-opacity=".7"/>'
        s += f'<circle class="knf" cx="{X(nach):.1f}" cy="{y}" r="5"/>'
        s += T("Nachbau", "Rebuild", X(nach), y - 11, "k9")
        s += T(de_t, en_t, 4, y + 4, "kt", "start")
        s += T("2 echte Dörfer ähnlicher" if extra else "kein echtes Dorf ähnlicher", "2 real villages more similar" if extra else "no real village more similar", x1, y + 22, "k9", "end")
    s += f'<line class="ar" x1="{x0}" y1="130" x2="{x1}" y2="130" marker-end="url(#spitze)"/>'
    s += T("Ähnlichkeit zum Original", "similarity to the original", x1, 146, "k9", "end")
    s += T("grau: andere echte Dörfer", "grey: other real villages", x0, 146, "k9", "start")
    return s


# ====================================================================== Ergebnisse
GRUPPEN = [("Lage im Gelände", "Position in terrain", 0.79), ("Dichte", "Density", 0.78), ("Gebäude", "Buildings", 0.69),
           ("Zentralität", "Centrality", 0.66), ("Parzellen", "Parcels", 0.66), ("Wege und Netz", "Paths and network", 0.63)]


def bild_gruppen():
    x0, sk, zh, oben = 118, 220, 26, 30
    s = ""
    for i, (a, b, v) in enumerate(GRUPPEN):
        y = oben + i * zh
        s += T(a, b, x0 - 8, y + 13, "kl", "end")
        s += f'<rect class="b2" x="{x0}" y="{y + 3}" width="{v * sk:.1f}" height="14" rx="3"/>'
        s += f'<rect class="fb" x="{x0 + v * sk - 3:.1f}" y="{y + 3}" width="3" height="14"/>'
        s += f'<text class="wz" x="{x0 + v * sk + 6:.1f}" y="{y + 14}" lang="de">{de(v, 2)}</text><text class="wz" x="{x0 + v * sk + 6:.1f}" y="{y + 14}" lang="en">{v:.2f}</text>'
    unten = oben + len(GRUPPEN) * zh
    s += f'<line class="null" x1="{x0}" y1="{oben - 6}" x2="{x0}" y2="{unten + 4}"/>'
    s += f'<line class="ld" x1="{x0 + 0.5 * sk}" y1="{oben - 12}" x2="{x0 + 0.5 * sk}" y2="{unten + 4}"/>'
    s += T("0,5 = so verschieden wie zwei echte Dörfer", "0.5 = as different as two real villages", x0 + 0.5 * sk, oben - 16, "k9")
    for v in (0, 0.5, 1):
        s += f'<text class="ax" x="{x0 + v * sk}" y="{unten + 18}" text-anchor="middle" lang="de">{de(v, 1) if v == 0.5 else int(v)}</text><text class="ax" x="{x0 + v * sk}" y="{unten + 18}" text-anchor="middle" lang="en">{v if v == 0.5 else int(v)}</text>'
    return s, unten + 26


SATZ = [("eigene Parameter, je Dorf gesucht", "own parameters, searched per village", 0.658, True),
        ("ein Satz für alle, Zahl der Häuser aus dem Original", "one set for all, number of houses from the original", 0.581, False),
        ("ein Satz für alle", "one set for all", 0.568, False),
        ("vorhergesagt aus dem Gelände", "predicted from the terrain", 0.565, False),
        ("vorhergesagt aus dem Land", "predicted from the country", 0.558, False),
        ("Vorgaben ohne Anpassung", "defaults without fitting", 0.527, False),
        ("zum Vergleich: ein typisches anderes echtes Dorf (für diese 30)", "for comparison: a typical other real village (for these 30)", 0.487, False)]


def zeilen(daten):
    return "".join(f'<div class="row{" neu" if neu else ""}"><span class="lab">{L(a, b)}</span><div class="bar"><span style="width:{v * 100:.1f}%"></span></div>'
                   f'<span class="w">{zz(v)}</span></div>' for a, b, v, neu in daten)


# ====================================================================== Versuche
VERSUCHE = [("Lückenlose Parzellen", "Gap-free parcels", [("P", 0.05), ("C", 0.05)]),
            ("Hinterlieger, Ecken", "Rear plots, corners", [("P", 0.02), ("C", -0.01)]),
            ("ruhigeres Wegenetz", "calmer path network", [("P", -0.01), ("D", 0.02)]),
            ("Parzellen in Reihe", "parcels in a row", [("P", -0.005), ("C", 0.011), ("D", 0.001)]),
            ("zwei Phasen", "two phases", [("P", -0.001), ("C", -0.013), ("D", -0.015)])]


def bild_versuche():
    x0, sk, zh, oben = 192, 2000, 40, 34
    spur = {"P": -11, "C": 0, "D": 11}
    s = ""
    unten = oben + len(VERSUCHE) * zh
    s += f'<rect class="soft" x="{x0 - 0.02 * sk}" y="{oben - 8}" width="{0.04 * sk}" height="{unten - oben + 4}"/>'
    s += T("Rauschen ±0,02", "noise ±0.02", x0, oben - 14, "k9")
    for i, (a, b, pkte) in enumerate(VERSUCHE):
        y = oben + i * zh + 16
        if i:
            s += f'<line class="trenn" x1="10" y1="{y - 20}" x2="{x0 + 0.06 * sk}" y2="{y - 20}"/>'
        s += T(a, b, x0 - 0.02 * sk - 12, y + 4, "kl" if i else "kt", "end")
        for k, v in pkte:
            x, yy = x0 + v * sk, y + spur[k]
            s += f'<circle class="{"knf" if i == 0 else "kn"}" cx="{x:.1f}" cy="{yy}" r="5.5"/>'
            s += f'<text class="pk" x="{x:.1f}" y="{yy + 2.8}" text-anchor="middle" style="fill:{"var(--bg)" if i == 0 else "var(--ink)"}">{k}</text>'
    s += f'<line class="null" x1="{x0}" y1="{oben - 8}" x2="{x0}" y2="{unten - 4}"/>'
    for v in (-0.02, 0.02, 0.04):
        t = f"{v:+.2f}".replace("-", "−")
        s += f'<text class="ax" x="{x0 + v * sk}" y="{unten + 12}" text-anchor="middle" lang="de">{t.replace(".", ",")}</text><text class="ax" x="{x0 + v * sk}" y="{unten + 12}" text-anchor="middle" lang="en">{t}</text>'
    s += f'<text class="ax" x="{x0}" y="{unten + 12}" text-anchor="middle">0</text>'
    s += T("Änderung der Ähnlichkeit", "change in similarity", x0 + 0.02 * sk, unten + 28, "k9")
    s += T("P Premana · C Capileira · D Delphi", "P Premana · C Capileira · D Delphi", 10, unten + 46, "k9", "start")
    return s, unten + 52


# Parzellen nach Emilien: drei Schritte
EH = [(26, 10), (58, 8), (92, 11), (128, 9)]   # x, Breite der Häuser oberhalb des Wegs


def weg_e(x):
    return 72 + 4 * math.sin(x / 26)


def bild_emilien(schritt):
    s = linie([(x, weg_e(x)) for x in range(0, 161, 4)], "wg")
    grenzen = [4, 42, 75, 110, 156]
    if schritt == 3:
        for i, (a, b) in enumerate(zip(grenzen, grenzen[1:])):
            pts = [(a, weg_e(a) - 2), (a + 1, 16), (b - 1, 18), (b, weg_e(b) - 2)]
            s += f'<polygon class="pz" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'
    for x, w in EH:
        y = weg_e(x) - 12
        if schritt == 1:
            s += f'<line class="tu" x1="{x - w / 2 - 3}" y1="{weg_e(x - w / 2 - 3) - 1.8:.1f}" x2="{x + w / 2 + 3}" y2="{weg_e(x + w / 2 + 3) - 1.8:.1f}"/>'
        if schritt == 2:
            for k, r in enumerate((5, 10, 15)):
                s += f'<rect class="ring" x="{x - w / 2 - r * 0.6:.1f}" y="{y - 3 - r * 1.25:.1f}" width="{w + r * 1.2:.1f}" height="{6 + r * 1.25 + 8:.1f}" rx="2"/>'
        s += haus(x, y, w=w, d=7, a=0)
    if schritt == 3:
        s += T("Grenze, wo zwei sich treffen", "boundary where two meet", 80, 90, "k9")
    return s


# ====================================================================== Grenzen
def bild_bloecke():
    s = ""
    s += T("Original (OpenStreetMap)", "Original (OpenStreetMap)", 78, 16, "kl")
    s += '<path class="fi" d="M28 50 L44 48 L44 46 L62 45 L62 47 L80 46 L80 44 L98 44 L126 43 L126 55 L98 57 L80 58 L62 59 L44 60 L28 62 Z"/>'
    s += T("eine Zeile = ein Umriss", "one row = one outline", 78, 82, "k9")
    s += T("Nachbau: Häuser einzeln", "Rebuild: separate houses", 224, 16, "kl")
    for i, x in enumerate((176, 196, 214, 234, 254)):
        s += f'<rect class="fi" x="{x}" y="{46 + (i % 2) * 2}" width="15" height="12" transform="rotate(-2 {x} 50)"/>'
    s += T("immer mit Lücken", "always with gaps", 224, 82, "k9")
    s += '<line class="ar" x1="278" y1="52" x2="300" y2="52" marker-end="url(#spitze)"/>'
    s += T("mit Blöcken", "with blocks", 356, 16, "kl")
    for i, x in enumerate((316, 332, 348, 364, 380)):
        s += f'<rect class="fi" x="{x}" y="{46 + (i % 2) * 2}" width="16" height="12"/>'
    s += '<path class="kastb" style="stroke-width:1.8" d="M314 44 H398 V62 H314 Z"/>'
    s += T("berührende Häuser verschmelzen", "touching houses merge", 356, 82, "k9")
    return s


def bild_kern(mit):
    s = konturen(120)
    cx, cy = 80, yc(80, 60)
    rnd = random.Random(12 if mit else 13)
    if mit:
        s += f'<circle class="ring" cx="{cx}" cy="{cy:.1f}" r="22"/><circle class="ld" cx="{cx}" cy="{cy:.1f}" r="27.5"/>'
        s += T("+ ein Viertel", "+ a quarter", cx + 22, cy - 26, "k9", "start")

        def inn(r):
            t, u = r.uniform(-1, 1), r.uniform(-1, 1)
            return (cx + t * 19, cy + u * 19) if t * t + u * u <= 1 else None
        pts = streu(rnd, 22, inn, mind=6.4)
    else:
        def inn(r):
            x, y = r.uniform(6, 154), r.uniform(6, 114)
            return (x, y) if r.random() < 1.3 - math.hypot(x - cx, y - cy) / 90 else None
        pts = streu(rnd, 22, inn, mind=9)
    for x, y in pts:
        s += haus(x, y, w=5.5, d=3.6)
    return s + f'<circle class="knf" cx="{cx}" cy="{cy:.1f}" r="2.2"/>'


def bild_raster():
    s = T("Delphi: geplantes Raster", "Delphi: planned grid", 70, 14, "kl")
    for i in range(4):
        s += f'<line class="ln" x1="14" y1="{28 + i * 22}" x2="126" y2="{28 + i * 22}"/><line class="ln" x1="{20 + i * 33}" y1="22" x2="{20 + i * 33}" y2="98"/>'
    for i in range(4):
        for j in range(4):
            s += f'<circle class="knf" cx="{20 + i * 33}" cy="{28 + j * 22}" r="2.6"/>'
    s += T("35 % Viererkreuzungen", "35% four-way crossings", 70, 118, "kl")
    s += T("Nachbau", "Rebuild", 230, 14, "kl")
    s += '<path class="ln" d="M170 40 C 200 34, 240 46, 290 36 M176 82 C 210 76, 250 90, 288 80 M200 37 L206 79 M252 42 C 248 60, 258 70, 262 86 M226 64 L236 100 M276 38 L282 22"/>'
    for x, y in ((206, 79), (200, 37), (252, 42), (262, 86), (276, 38)):
        s += f'<circle class="kng" cx="{x}" cy="{y}" r="2.4"/>'
    s += '<circle class="knf" cx="232" cy="84" r="2.6"/>'
    s += T("12 % Viererkreuzungen", "12% four-way crossings", 230, 118, "kl")
    return s


# ====================================================================== Seite
def film(nr, svg_inhalt, de_t, en_t, de_p, en_p, vb="0 0 160 130"):
    return (f'<figure class="tafel">{svg(svg_inhalt, vb, de_t)}<figcaption><span class="n">{nr}</span>'
            f'{L(f"<b>{de_t}</b>{de_p}", f"<b>{en_t}</b>{en_p}")}</figcaption></figure>')


def chips(liste):
    return '<div class="chips">' + "".join(f'<span class="chip{(" " + k) if k else ""}">{L(a, b)}</span>' for a, b, k in liste) + "</div>"


LAENDER = [("Italien", "Italy", 159), ("Spanien", "Spain", 37), ("Griechenland", "Greece", 30), ("Portugal", "Portugal", 30),
           ("Frankreich", "France", 26), ("Slowenien", "Slovenia", 14), ("Serbien", "Serbia", 12), ("Nordmazedonien", "North Macedonia", 10),
           ("Kosovo", "Kosovo", 5), ("Kroatien", "Croatia", 5), ("Bosnien und Herzegowina", "Bosnia and Herzegovina", 2),
           ("Andorra", "Andorra", 1), ("San Marino", "San Marino", 1)]

korr_inhalt, korr_h = bild_korrelation()
gruppen_inhalt, gruppen_h = bild_gruppen()
versuche_inhalt, versuche_h = bild_versuche()

# ---------------------------------------------------------------- 1 Die Frage
s1 = abschnitt("frage", "Die Frage: Wächst ein Dorf aus seinem Gelände?", "The question: does a village grow out of its terrain?", f"""
  <div class="zwei" style="align-items:start">
    <div>
  {P("Gewachsene Bergdörfer haben eine erkennbare Gestalt. Gassen folgen den Höhenlinien. Häuser stehen dicht, oft Wand an Wand. Treppen verbinden die Ebenen. Wir wollten wissen: Lässt sich diese Gestalt aus dem Gelände heraus erzeugen? Und reicht dafür <b>ein Verfahren für alle Dörfer</b>, das nur ein paar Zahlen ändert?",
     "Mountain villages that have grown over time have a recognisable form. Lanes follow the contour lines. Houses stand close together, often wall to wall. Stairs connect the levels. We wanted to know: can this form be generated from the terrain? And is <b>one procedure for all villages</b> enough, changing only a few numbers?")}
  {P("Dazu braucht man zuerst einen Maßstab: viele echte Dörfer, gleich gezeichnet und gleich gemessen. Das Projekt hat deshalb zwei Teile. Erst die <b>Sammlung</b>: 332 Dörfer aus offenen Karten. Dann der <b>Nachbau</b>: Ein Programm lässt jedes Dorf auf seinem Gelände neu wachsen, und wir prüfen, wie nah es dem Original kommt.",
     "For that you first need a yardstick: many real villages, drawn the same way and measured the same way. So the project has two parts. First the <b>collection</b>: 332 villages from open maps. Then the <b>rebuild</b>: a program lets each village grow anew on its terrain, and we check how close it comes to the original.")}
    </div>
  <div class="weg" style="margin-top:0">
    {tafel(svg(eingabe(), "0 0 160 130", "Eingabe"), "Eingabe", "Input", "Das Programm bekommt das Gelände (Höhenlinien, also Linien gleicher Höhe) und die Dorfmitte. Vom Original nutzt die Suche nur die Zahl der Häuser als Startwert und seine Messwerte als Ziel. Kein Haus und kein Weg wird nachgezeichnet.", "The program receives the terrain (contour lines, which join points of equal height) and the village centre. From the original, the search uses only the number of houses as a starting value and its measurements as the target. No house and no path is traced.")}
    <div class="pfeil" aria-hidden="true">→</div>
    {tafel(svg(dorf(6, False), "0 0 160 130", "Ausgabe"), "Ausgabe", "Output", "Wege, Häuser und Parzellen (Grundstücke) entstehen durch Wachstum, Schritt für Schritt.", "Paths, houses and parcels (plots of land) arise through growth, step by step.")}
  </div>
  </div>
  {P("Langfristig soll ein System neue Dörfer erfinden, Gelände und Dorf zusammen. Der Nachbau ist der Zwischenschritt: Erst wenn ein Verfahren echte Dörfer treffen kann, lohnt es sich, damit neue zu erfinden.",
     "In the long run a system is meant to invent new villages, terrain and village together. The rebuild is the intermediate step: only once a procedure can match real villages is it worth using it to invent new ones.", "klein")}
""")

# ---------------------------------------------------------------- 2 Sammlung
regeln = "".join([
    regel("hoch", "Hoch genug", "High enough", "Mindestens 300 m über dem Meer.", "At least 300 m above sea level."),
    regel("relief", "Am Hang", "On a slope", "Mindestens 80 m Höhenunterschied im Umkreis von 500 m.", "At least 80 m difference in height within 500 m."),
    regel("meer", "Kein Küstenort", "Not on the coast", "Kein Meer im Umkreis von 3 km.", "No sea within 3 km."),
    regel("anzahl", "Ein Dorf, keine Stadt", "A village, not a town", "80 bis 800 Gebäude im Ausschnitt.", "80 to 800 buildings in the window."),
    regel("kern", "Dichter Kern", "Dense core", "Mindestens 15 % des Kerns (Kreis mit 150 m Radius) sind bebaut.", "At least 15% of the core (a circle with a 150 m radius) is built over."),
    regel("weg", "Gut erfasst", "Well mapped", "An mindestens 60 % der Wege im Kern steht ein Haus in höchstens 25 m Abstand.", "At least 60% of the paths in the core have a house within 25 m."),
])
s2 = abschnitt("sammlung", "Die Sammlung: 332 Dörfer aus offenen Karten", "The collection: 332 villages from open maps", f"""
  {P("Pläne aus dem Netz zusammenzusuchen hätte Pläne in vielen Maßstäben ergeben, mit unklaren Rechten und ohne Gelände. Wir haben die Pläne deshalb <b>selbst erzeugt</b>: Häuser und Wege aus <b>OpenStreetMap</b>, der freien Weltkarte, an der alle mitzeichnen können, das Gelände aus einem offenen <b>Höhenmodell</b>.",
     "Collecting plans from the web would have produced plans at many scales, with unclear rights and without terrain. So we <b>generated the plans ourselves</b>: houses and paths from <b>OpenStreetMap</b>, the free world map that anyone can help draw, and the terrain from an open <b>elevation model</b>.")}
  <figure class="tafel diag" style="margin-top:10px">{svg(bild_daten(), "0 0 660 160", "Daten", 660)}
    <figcaption>{L("<b>Ein Plan für alle</b>Weil Maßstab und Ausschnitt überall gleich sind, lassen sich Dichte und Größe der Dörfer direkt vergleichen.", "<b>One plan for all</b>Because scale and window are the same everywhere, the density and size of the villages can be compared directly.")}</figcaption></figure>
  <h3 style="margin-top:24px">{L("Auswahl nach festen Regeln", "Selection by fixed rules")}</h3>
  {P("Welche Orte in die Sammlung kommen, entscheiden nicht wir nach Geschmack, sondern sechs feste Regeln. Danach haben wir die Kandidaten auf Blättern mit vielen Plänen von Hand durchgesehen und 15 Orte gestrichen, etwa Skiorte, Vorstädte, eine Fabrikhalle und Kartenfehler.",
     "We do not pick places by taste: six fixed rules decide which ones enter the collection. After that we reviewed the candidates by hand on sheets with many plans and removed 15 places, such as ski resorts, suburbs, a factory hall and map errors.")}
  <div class="grid6">{regeln}</div>
  <div class="zwei" style="margin-top:14px;align-items:start">
    <div>
      <figure class="tafel diag">{svg(bild_trichter(), "0 0 380 150", "Auswahl", 383)}
        <figcaption>{L("<b>Vom Kandidaten zum Dorf der Sammlung</b>Zusammen 87.882 Gebäude. Montenegro und Albanien fehlen: Dort sind zu wenige Häuser kartiert. Die Regel scheitert an den Daten, nicht an den Dörfern.", "<b>From candidate to collection village</b>87,882 buildings in total. Montenegro and Albania are missing: too few houses are mapped there. The rule fails because of the data, not the villages.")}</figcaption></figure>
      {chips([(f"{a} <b>{n}</b>", f"{b} <b>{n}</b>", "") for a, b, n in LAENDER])}
    </div>
    {bild(IMG + "bd_a_wand.webp", "Bilderwand mit allen 332 Dörfern", "Image wall with all 332 villages",
        "Die Startseite der App", "The app’s start page", "Alle 332 Dörfer als Bilderwand, geordnet nach Land und darin nach Dichte und Ähnlichkeit. Daten © OpenStreetMap-Mitwirkende.",
        "All 332 villages as an image wall, arranged by country and within each country by density and similarity. Data © OpenStreetMap contributors.")}
  </div>
""")

# ---------------------------------------------------------------- 3 Wege und Nutzung
s3 = abschnitt("wege", "Wege und Nutzung: Wo liegen die Läden?", "Paths and use: where are the shops?", f"""
  {P("Zu jedem Dorf wollen wir wissen, was in den Häusern ist und wie das Wegenetz funktioniert. Die Nutzung leiten wir aus Angaben in der Karte ab, etwa einem Laden im Haus oder daneben. Für das Wegenetz nutzen wir eine Methode der <b>Space Syntax</b>, einer Lehre, die räumliche Netze vermisst:",
     "For each village we want to know what is in the houses and how the path network works. We derive the use from information in the map, such as a shop in or next to the house. For the path network we use a method from <b>space syntax</b>, a field that measures spatial networks:")}
  <div class="paar3">
    {tafel(svg(bild_segmente(), "-20 0 240 158", "Segmente"), "Segmentkarte", "Segment map", "Wege werden an Kreuzungen und Knicken geteilt. Jedes gerade Stück ist ein Segment.", "Paths are split at crossings and bends. Each straight piece is a segment.")}
    {tafel(svg(bild_choice(), "-20 0 240 158", "Choice"), "Durchgang (Choice)", "Through-movement (choice)", "Zählt, wie viele kürzeste Wege zwischen allen Orten über ein Segment führen.", "Counts how many shortest routes between all places pass over a segment.")}
    {tafel(svg(bild_integration(), "-20 0 240 158", "Integration"), "Nähe (Integration)", "Closeness (integration)", "Misst, wie nah ein Segment allen anderen liegt. Gut integrierte Wege erreicht man leicht.", "Measures how close a segment lies to all others. Well-integrated paths are easy to reach.")}
  </div>
  {P("In Thüringer Kleinstädten liegen Läden dort, wo das Netz viel Durchgang erzeugt (Schneider, Abdulmawla und Donath 2017). Gilt das auch im Bergdorf? Wir haben 112 Dörfer mit mindestens fünf Läden untersucht und die <b>Korrelation</b> gemessen: Sie sagt, wie stark zwei Größen zusammenhängen, ob sie gemeinsam steigen (positiv) oder gegenläufig sind (negativ).",
     "In small towns in Thuringia, shops lie where the network generates much through-movement (Schneider, Abdulmawla and Donath 2017). Does this hold in mountain villages too? We studied 112 villages with at least five shops and measured the <b>correlation</b>: how strongly two quantities are related, and whether they rise together (positive) or move in opposite directions (negative).", "")}
  <div class="zwei" style="align-items:start;margin-top:6px">
    <figure class="tafel diag">{svg(korr_inhalt, f"0 0 380 {korr_h:.0f}", "Korrelation", 383)}
      <figcaption>{L("<b>Läden liegen eher an gut erreichbaren Wegen, aber nur schwach</b>Wohnhäuser tun das ähnlich stark, ein Teil ist also Dichte. Der Anteil des Handels (Läden unter allen Häusern am selben Wegstück) rechnet die Dichte heraus und hängt trotzdem am stärksten zusammen. Zählt man Richtungswechsel statt Meter, ist fast nichts zu sehen.", "<b>Shops tend to lie on easily reached paths, but only weakly</b>Dwellings do so almost as strongly, so part of it is density. The share of retail (shops among all buildings on the same path segment) removes density and still shows the strongest link. Counting changes of direction instead of metres shows almost nothing.")}</figcaption></figure>
    <div>
      {tafel(svg(bild_gehzeit(), "0 0 340 134", "Gehzeit"), "Am Hang ist ein Meter nicht gleich ein Meter", "On a slope, a metre is not just a metre", "Wir haben die Wege deshalb auch nach Gehzeit gemessen, gemittelt über bergauf und bergab (nach Tobler 1993).", "So we also measured the paths by walking time, averaged over uphill and downhill (after Tobler 1993).")}
      {lehre("Mit Gehzeit wird der Zusammenhang meist etwas stärker", "With walking time the link is mostly a little stronger", "Mit der Gehzeit steigt der Zusammenhang zwischen dem Anteil des Handels und der Nähe im Mittel von 0,32 auf 0,34 und ist in 72 % der Dörfer stärker. Für Wohnhäuser und Kirchen ändert sich kaum etwas.", "Measured in walking time, the link between the share of retail and closeness rises on average from 0.32 to 0.34 and is stronger in 72% of the villages. For dwellings and churches hardly anything changes.")}
    </div>
  </div>
""")

# ---------------------------------------------------------------- 4 Wachstum
s4 = abschnitt("wachstum", "Der Nachbau: Ein Dorf wächst Haus für Haus", "The rebuild: a village grows house by house", f"""
  {P("Der Nachbau kennt vom Original nur das <b>Gelände</b> und die <b>Dorfmitte</b>. Daraus lässt er das Dorf in sechs Schritten wachsen. Vorbild sind Verfahren aus der Computergrafik, vor allem Emilien und andere (2012) für Dörfer auf beliebigem Gelände. Den Code haben wir nach den Aufsätzen neu geschrieben.",
     "The rebuild knows only the <b>terrain</b> and the <b>village centre</b> of the original. From these it lets the village grow in six steps. The models are methods from computer graphics, above all Emilien and others (2012) for villages on arbitrary terrain. We wrote the code anew from the papers.")}
  <div class="film6">
    {film(1, dorf(1), "Anziehung der Mitte", "Pull of the centre", "Die Mitte zieht an. Steigung kostet, darum reicht die Anziehung längs der Höhenlinien weiter als den Hang hinauf.", "The centre attracts. Slope costs, so the pull reaches further along the contours than up the slope.", "4 28 152 102")}
    {film(2, dorf(2), "Zufahrten", "Access roads", "Wege vom Rand zur Mitte, so billig wie möglich und nicht zu steil. Am Steilhang entstehen so von selbst Kehren.", "Roads from the edge to the centre, as cheap as possible and not too steep. On steep slopes, hairpin bends arise by themselves.", "4 28 152 102")}
    {film(3, dorf(3), "Haus für Haus", "House by house", "Jedes neue Haus wählt den besten von zwölf Plätzen: am Weg, angebaut oder frei. Der First liegt meist längs der Höhenlinie.", "Each new house picks the best of twelve spots: by the path, attached or free. The ridge mostly runs along the contours.", "4 28 152 102")}
    {film(4, dorf(4), "Gassen", "Lanes", "Liegt ein Haus zu weit vom Netz, führt ein Fußweg zum nächsten Weg. Gassen wachsen längs der Höhenlinien weiter.", "If a house lies too far from the network, a footpath leads to the nearest path. Lanes keep growing along the contours.", "4 28 152 102")}
    {film(5, dorf(5), "Schleifen", "Loops", "Sackgassen werden weitergeführt, wenn der Umweg im Netz sonst viel zu lang wäre. Am Ende werden die Wege gerundet.", "Dead ends are extended if the detour through the network would otherwise be far too long. At the end the paths are rounded.", "4 28 152 102")}
    {film(6, dorf(6), "Parzellen", "Parcels", "Jedes Haus nimmt von seinem Wegstück aus Land, bis es an das Land des Nachbarn stößt. So entsteht eine lückenlose Teilung.", "Each house takes land from its piece of path until it meets the neighbour’s land. This gives a gap-free division.", "4 28 152 102")}
  </div>
  <div class="zwei" style="margin-top:22px">
    <div>
      <h3>{L("Wohin kommt das nächste Haus?", "Where does the next house go?")}</h3>
      {P("Für jeden Kandidaten addiert das Programm, wie attraktiv der Platz ist: nah an der Mitte, nicht zu steil, auf einem Rücken oder in einer Mulde, mit Nachbarn, nah am Weg. Dazu kommt etwas Zufall. Wie stark jeder Teil zählt, ist eine der Zahlen, die je Dorf eingestellt werden.",
         "For each candidate the program adds up how attractive the spot is: close to the centre, not too steep, on a ridge or in a hollow, with neighbours, close to a path. A little chance is added. How much each part counts is one of the numbers that are set per village.")}
      {P("Ein Teil davon ist der <b>Durchgang am Weg</b>. Alle 30 Häuser rechnet das Programm neu, welche Wege im wachsenden Netz viel benutzt würden. Neue Häuser suchen diese Wege. So folgt die Bebauung der Bewegung, wie es Hillier und andere (1993) für Städte beschrieben haben.",
         "One part of this is the <b>through-movement on the path</b>. Every 30 houses the program recalculates which paths in the growing network would be used a lot. New houses seek out these paths. So building follows movement, as Hillier and others (1993) described for cities.")}
    </div>
    {tafel(svg(bild_kandidaten(), "0 0 384 166", "Kandidaten", 423), "Zwölf mögliche Plätze, einer wird bebaut", "Twelve possible sites, one is built on", "Das Schaubild zeigt vier Arten von Plätzen. Das Programm bewertet jeden Platz nach den Teilen des Interessensfelds und baut auf dem mit dem höchsten Gesamtwert.", "The diagram shows four kinds of site. The program scores every site with the parts of the field of interest and builds on the one with the highest total.", "diag")}
  </div>
""")

# ---------------------------------------------------------------- 5 Parameter und Suche
s5 = abschnitt("suche", "Wenige Zahlen statt einer Zeichnung", "A few numbers instead of a drawing", f"""
  {P("Das Verfahren ist für alle Dörfer gleich. Was sich je Dorf ändert, sind die <b>Parameter</b>, im heutigen Programm 52: Zahlen wie Hausgröße, Anteil angebauter Häuser, Richtung der Firste (der oberen Dachkante) oder wie stark Steigung kostet. Die Zahl der Häuser ist keine Eigenart des Dorfs: Die Suche beginnt mit der Zahl aus dem Original, etwas erhöht für das größere Gebiet des Wachstums, und passt sie nur noch an.",
     "The procedure is the same for all villages. What changes per village are the <b>parameters</b>, 52 in the current program: numbers such as house size, share of attached houses, direction of the roof ridges (the top edge of the roof) or how much slope costs. The number of houses is not a trait of the village: the search starts with the number from the original, raised a little for the larger growth area, and only adjusts it.")}
  <div class="paar2" style="max-width:820px">
    {tafel(svg(bild_hangscheu(False), "0 14 160 92", "wenig Hangscheu"), "Steigung kostet wenig", "Slope costs little", "Die Anziehung der Mitte reicht in alle Richtungen gleich weit. Das Dorf wird rund.", "The pull of the centre reaches equally far in all directions. The village becomes round.")}
    {tafel(svg(bild_hangscheu(True), "0 14 160 92", "viel Hangscheu"), "Steigung kostet viel", "Slope costs a lot", "Das Dorf zieht sich längs der Höhenlinien. Ein einziger Regler ändert so die ganze Gestalt.", "The village stretches along the contours. A single dial changes the whole form.")}
  </div>
  <div style="margin-top:18px"></div>
  {P("Welche Zahlen passen zu welchem Dorf? Das findet eine <b>Suche</b> heraus. Man nennt das „inverse prozedurale Modellierung“: Nicht wir stellen die Regler ein, sondern ein Programm probiert Einstellungen aus, misst jedes Ergebnis und behält die besseren, ähnlich wie bei der Zucht. Gibt es für ein Dorf gute Zahlen, steckt seine Gestalt im Verfahren und in diesen wenigen Zahlen.",
     "Which numbers suit which village? A <b>search</b> finds out. This is called “inverse procedural modelling”: we do not set the dials; a program tries settings, measures every result and keeps the better ones, rather like breeding. If good numbers exist for a village, its form lies in the procedure and in these few numbers.", "")}
  <figure class="tafel diag" style="margin-top:12px">{svg(bild_kreislauf(), "0 0 646 186", "Kreislauf", 646)}
    <figcaption>{L("<b>Der Kreislauf der Suche</b>Je Dorf 300 Durchgänge. Jede Bewertung rechnet mit neuem Zufall, sonst würde die Suche einen glücklichen Zufall belohnen statt guter Zahlen. Das Endergebnis prüfen wir mit Zufallswerten, die die Suche nie gesehen hat.", "<b>The search cycle</b>300 passes per village. Every evaluation uses fresh chance, otherwise the search would reward a lucky accident rather than good numbers. We check the final result with random values the search has never seen.")}</figcaption></figure>
""")

# ---------------------------------------------------------------- 6 Ähnlichkeit
s6 = abschnitt("aehnlich", "Wie ähnlich ist der Nachbau? Struktur statt Bild", "How similar is the rebuild? Structure, not image", f"""
  {P("Ein Bildvergleich würde belohnen, dass Häuser an denselben Stellen stehen. Das kann ein Verfahren, das nur das Gelände kennt, gar nicht leisten, und es ist auch nicht gemeint. Wir vergleichen deshalb die <b>Struktur</b>, mit 33 Maßen in sechs Gruppen, die gleich zählen:",
     "An image comparison would reward houses standing in the same spots. A procedure that knows only the terrain cannot do that, and it is not the point. So we compare the <b>structure</b>, with 33 measures in six equally weighted groups:")}
  {chips([("<b>Dichte</b> · Überbauung, Abstand der Häuser", "<b>Density</b> · coverage, spacing of houses", ""), ("<b>Gebäude</b> · Grundfläche, Firstrichtung", "<b>Buildings</b> · footprint, ridge direction", ""),
          ("<b>Lage im Gelände</b> · Streckung, Hangneigung", "<b>Position in terrain</b> · elongation, slope", ""), ("<b>Wege und Netz</b> · Länge, Sackgassen, Maschen", "<b>Paths and network</b> · length, dead ends, loops", ""),
          ("<b>Zentralität</b> · Durchgang, Nähe", "<b>Centrality</b> · through-movement, closeness", ""), ("<b>Parzellen</b> · Größe, Lage am Weg (212 Dörfer mit Kataster, dem amtlichen Verzeichnis der Grundstücke)", "<b>Parcels</b> · size, position on path (212 villages with a cadastre, the official register of plots)", "")])}
  <figure class="tafel diag zentr" style="margin-top:14px">{svg(bild_bild_struktur(), "0 0 420 160", "Bild und Struktur", 440)}
    <figcaption>{L("<b>Zwei Dörfer mit gleichem Charakter</b>Die Häuser stehen woanders, Dichte, Größe und Richtung stimmen aber überein (schematisch).", "<b>Two villages with the same character</b>The houses stand elsewhere, but density, size and direction match (schematic).")}</figcaption></figure>
  <div class="paar2">
    {tafel(svg(bild_skala(), "0 0 360 108", "Skala", 417), "Die Skala kommt aus den echten Dörfern", "The scale comes from the real villages", "Für jedes Maß gilt der typische Abstand zwischen zwei echten Dörfern (Median aller Paare der 332) als 0,5. Jeder weitere solche Abstand halbiert die Ähnlichkeit noch einmal. Über alle Maße gemittelt landet ein typisches anderes echtes Dorf so bei rund 0,48.", "For each measure, the typical distance between two real villages (median of all pairs of the 332) counts as 0.5. Each further such distance halves the similarity again. Averaged over all measures, a typical other real village thus lands at about 0.48.", "diag")}
    {tafel(svg(bild_rang(), "0 0 360 152", "Rang", 417), "Trifft der Nachbau gerade dieses Dorf?", "Does the rebuild match this very village?", "Der Rang zählt, wie viele der 331 anderen echten Dörfer dem Original ähnlicher sind als der Nachbau. Rang 0 ist das Beste (schematisch).", "The rank counts how many of the 331 other real villages are more similar to the original than the rebuild. Rank 0 is best (schematic).", "diag")}
  </div>
  <div style="margin-top:16px"></div>
  {P("<b>Gleiche Messung, gleiche Zeichnung.</b> Original und Nachbau gehen durch genau dieselbe Messung und werden gleich gezeichnet. Ein unabhängiger Prüfagent fand anfangs zwei schwere Fehler, die diese Gleichheit verletzten. Diese Fehler hatten die Ähnlichkeit zu hoch ausgewiesen; nach ihrer Korrektur lagen die Werte unter den früheren 0,74–0,76.", "<b>Same measurement, same drawing.</b> Original and rebuild go through exactly the same measurement and are drawn the same way. Early on, an independent review agent found two serious bugs that broke this equality. The errors had inflated the similarity; once they were fixed, the scores fell below the earlier 0.74–0.76.", "klein")}
""")

# ---------------------------------------------------------------- 7 Ergebnis
s7 = abschnitt("ergebnis", "Was herauskommt: Alle 332 Dörfer nachgebaut", "What comes out: all 332 villages rebuilt", f"""
  {P("Im November 2026 lief die Suche für alle 332 Dörfer: eine Runde für alle, eine zweite für 105 schwache Dörfer, eine dritte mit Blöcken für 44 Dörfer mit großen Umrissen. Für jedes Dorf zählt sein bestes Ergebnis, bei den 30 Dörfern des Versuchs mit Blöcken und Kern auch das aus dem Versuch. Jedes Ergebnis ist der Mittelwert aus sechs Läufen mit verschiedenen Zufallszahlen. Fast alle Nachbauten liegen deutlich über einem typischen anderen echten Dorf. Und meist trifft der Nachbau gerade <b>dieses</b> Dorf, nicht nur irgendein Bergdorf.",
     "In November 2026 the search ran for all 332 villages: one round for all, a second for 105 weak villages, a third with blocks for 44 villages with large outlines. Each village counts with its best result, for the 30 villages of the blocks-and-core experiment including the one from the experiment. Every result is the mean of six runs with different random numbers. Almost all rebuilds lie clearly above a typical other real village. And mostly the rebuild matches <b>this very</b> village, not just any mountain village.")}
  <div class="zahlen">
    {zahl(zz(0.682), "Ähnlichkeit im Mittel (0,579 bis 0,804)", "mean similarity (0.579 to 0.804)")}
    {zahl(zz(0.48, 2), "typisches anderes echtes Dorf", "typical other real village")}
    {zahl("104", "Dörfer mit Rang 0: kein echtes Dorf ist ähnlicher", "villages with rank 0: no real village is more similar")}
    {zahl("319", "Dörfer mit Rang unter 10", "villages with rank below 10")}
  </div>
  <div class="zwei" style="margin-top:16px;align-items:start">
    {bild(IMG + "bd_a_vergleich_beste.webp", "Original und Nachbau von Vevčani nebeneinander", "Original and rebuild of Vevčani side by side",
        "Der beste Nachbau: Вевчани (Vevčani, Nordmazedonien)", "The best rebuild: Вевчани (Vevčani, North Macedonia)", "Links das Original, rechts der Nachbau, gleich gezeichnet. Im Mittel 0,80; kein echtes Dorf ist dem Original ähnlicher. Daten © OpenStreetMap-Mitwirkende.",
        "Left the original, right the rebuild, drawn the same way. On average 0.80; no real village is more similar to the original. Data © OpenStreetMap contributors.")}
    <figure class="tafel diag">{svg(gruppen_inhalt, f"0 0 380 {gruppen_h:.0f}", "Gruppen", 423)}
      <figcaption>{L("<b>Was gelingt, was weniger</b>Lage im Gelände und Dichte gelingen am besten, Wege und Netz am schwächsten: Das erzeugte Netz ist zu regelmäßig. Je Dorf zählt hier der beste der sechs Läufe, daher liegen die Werte etwas über dem Mittel; gemittelt über die 332 Dörfer, Parzellen über die 212 mit Kataster.", "<b>What works, what less so</b>Position in the terrain and density work best, paths and network least: the generated network is too regular. Here each village counts with the best of its six runs, so the values lie a little above the mean; averaged over the 332 villages, parcels over the 212 with a cadastre.")}</figcaption></figure>
  </div>
  <div class="zwei" style="margin-top:24px;align-items:start">
    <div>
      <h3>{L("Ein Satz Zahlen für alle Dörfer?", "One set of numbers for all villages?")}</h3>
      {P("An 30 Dörfern haben wir geprüft, wie weit ein gemeinsamer Satz kommt und ob sich die Zahlen eines Dorfs aus seinem Gelände oder seinem Land vorhersagen lassen.",
         "On 30 villages we tested how far a common set gets and whether a village’s numbers can be predicted from its terrain or its country.")}
    {lehre("Die Handschrift steckt im Dorf, nicht im Gelände", "The distinctive character lies in the village, not in the terrain", "Ein gemeinsamer Satz trägt schon weit. Mit eigenen Zahlen steigt die Ähnlichkeit im Mittel von 0,581 auf 0,658, also um rund 0,08; der gemeinsame Satz bekommt dabei die Zahl der Häuser des Originals. Mit den geprüften Verfahren ließen sich diese eigenen Zahlen weder aus dem Gelände noch aus dem Land vorhersagen. Mit neuen Zufallszahlen nachgeprüft, ist der Nachbau mit eigenen Zahlen in 29 von 30 Dörfern besser als mit dem gemeinsamen Satz. Jedes Dorf hat seine eigene Handschrift, und die muss man suchen.", "A common set already goes a long way. With village-specific settings the mean similarity rises from 0.581 to 0.658, a gain of about 0.08; here the common set is given the original’s number of houses. With the methods we tested, these specific settings could be predicted neither from the terrain nor from the country. Re-checked with new random numbers, the rebuild with its own settings beats the common set in 29 of 30 villages. Each village has a distinctive character, and it has to be searched for.")}
    </div>
    <div class="rows schmal" style="margin-top:4px">{zeilen(SATZ)}</div>
  </div>
""")

# ---------------------------------------------------------------- 8 Versuche
s8 = abschnitt("versuche", "Was geholfen hat, und was nicht", "What helped, and what did not", f"""
  {P("Jede neue Idee haben wir als <b>A/B-Versuch</b> geprüft: einmal mit, einmal ohne, sonst alles gleich, an drei Beispieldörfern: Premana (Lombardei), Capileira (Andalusien) und Delphi (Griechenland). Unterschiede unter etwa 0,02 lassen sich nicht sicher vom Zufall trennen: So weit schwankt das Ergebnis schon, wenn man nur andere Zufallszahlen nimmt.",
     "We tested every new idea as an <b>A/B experiment</b>: once with, once without, everything else the same, on three example villages: Premana (Lombardy), Capileira (Andalusia) and Delphi (Greece). Differences below about 0.02 cannot be told apart from chance: the result already shifts that much when only the random numbers change.")}
  <div class="zwei" style="align-items:start;margin-top:10px">
    <figure class="tafel diag">{svg(versuche_inhalt, f"0 0 330 {versuche_h:.0f}", "Versuche", 383)}
      <figcaption>{L("<b>Nur eine Idee trägt klar</b>Die lückenlosen Parzellen heben Premana von 0,68 auf 0,73 und Capileira von 0,67 auf 0,72. Die anderen bleiben im grauen Band des Zufalls.", "<b>Only one idea clearly pays off</b>The gap-free parcels lift Premana from 0.68 to 0.73 and Capileira from 0.67 to 0.72. The others stay within the grey band of chance.")}</figcaption></figure>
    <ul class="plain" style="margin-top:0">
      <li>{L("<b>Durchgang lenkt die Bebauung.</b> Wählen Häuser bevorzugt Wege mit viel Durchgang, steigt die Gruppe Zentralität: in Delphi von 0,55 auf 0,72, in Premana von 0,38 auf 0,44.", "<b>Through-movement steers building.</b> If houses prefer paths with much through-movement, the centrality group rises: in Delphi from 0.55 to 0.72, in Premana from 0.38 to 0.44.")}</li>
      <li>{L("<b>Ruhigeres Wegenetz:</b> Die kleinen Dreiecke sind weg, die Ähnlichkeit bleibt gleich. Behalten, weil die Pläne glaubwürdiger aussehen.", "<b>Calmer path network:</b> the small triangles are gone, similarity stays the same. Kept because the plans look more convincing.")}</li>
      <li>{L("<b>Phasen, Winkelhäuser, Treppen als eigene Wegart:</b> nicht besser als der Zufall. Steile Fußwege entstehen ohnehin.", "<b>Phases, L-shaped houses, stairs as a separate path type:</b> no better than chance. Steep footpaths arise anyway.")}</li>
      <li>{L("<b>Mehr Suche:</b> Viermal so viele Durchgänge brachten an Premana kaum mehr. Die Streuung zwischen zwei Wiederholungen war größer.", "<b>More search:</b> four times as many passes brought hardly more on Premana. The spread between two repeats was larger.")}</li>
      <li>{L("<b>Fehler finden</b> brachte so viel wie neue Ideen.", "<b>Finding bugs</b> brought as much as new ideas.")}</li>
    </ul>
  </div>
  <div class="paar3">
    {film(1, bild_emilien(1), "Jedes Haus bekommt sein Wegstück", "Each house gets its piece of path", "Am Fußpunkt des Hauses.", "At the foot of the house.", "0 10 160 84")}
    {film(2, bild_emilien(2), "Land wächst", "Land grows", "Auf einem Raster von 1 m, quer zum Weg tiefer als längs. Wege sperren, Steigung kostet.", "On a 1 m grid, deeper across the path than along it. Paths block, slope costs.", "0 10 160 84")}
    {film(3, bild_emilien(3), "Grenzen entstehen", "Boundaries form", "Fast viereckige Parzellen senkrecht zum Weg, nach Emilien und anderen (2012).", "Almost rectangular parcels at right angles to the path, after Emilien and others (2012).", "0 10 160 84")}
  </div>
""")

# ---------------------------------------------------------------- 9 Grenzen
s9 = abschnitt("grenzen", "Grenzen: Zeilendörfer und kompakte Kerne", "Limits: row villages and compact cores", f"""
  {P("Am schwächsten gelingen zwei Arten von Dörfern. In <b>dichten Zeilendörfern</b> stehen die Häuser Wand an Wand in langen Reihen längs der Höhenlinien; in OpenStreetMap ist so eine Reihe oft ein einziger Umriss. Bei <b>kompakten Kernen</b> verteilt der Nachbau die Häuser zu locker. Nach einer Literaturrecherche haben wir zwei Mechanismen eingebaut, die die Suche je Dorf ein- oder ausschalten kann.",
     "Two kinds of village work worst. In <b>dense row villages</b> the houses stand wall to wall in long rows along the contours; in OpenStreetMap such a row is often a single outline. With <b>compact cores</b> the rebuild spreads the houses too loosely. After a literature search we built in two mechanisms that the search can switch on or off per village.")}
  <figure class="tafel diag" style="margin-top:8px">{svg(bild_bloecke(), "0 0 440 92", "Blöcke", 560)}
    <figcaption>{L("<b>Blöcke</b>Häuser, die sich berühren, verschmelzen mit einer gewissen Wahrscheinlichkeit zu einem Umriss, so wie die Karte eine Zeile erfasst.", "<b>Blocks</b>Houses that touch merge with a certain probability into one outline, the way the map records a row.")}</figcaption></figure>
  <div class="paar3">
    {tafel(svg(bild_kern(False), "0 14 160 92", "ohne Kern"), "Ohne Kern", "Without core", "Gutes Gelände gleicht fehlende Nachbarn aus. Die Häuser verteilen sich über das ganze Fenster.", "Good terrain makes up for missing neighbours. The houses spread over the whole window.")}
    {tafel(svg(bild_kern(True), "0 14 160 92", "mit Kern"), "Mit Kern: erst füllen, dann erweitern", "With core: fill first, then expand", "Erst sind nur die anziehendsten Plätze erlaubt. Findet sich zehnmal kein Platz, wächst die erlaubte Fläche um ein Viertel (nach Eden 1961 und Raimbault 2018).", "At first only the most attractive spots are allowed. When no spot is found ten times, the allowed area grows by a quarter (after Eden 1961 and Raimbault 2018).")}
    {bild(IMG + "bd_a_villanova.webp", "Villanova Monteleone: Original und Nachbau", "Villanova Monteleone: original and rebuild",
          "Villanova Monteleone (Sardinien)", "Villanova Monteleone (Sardinia)", "Der Nachbau mit Blöcken trifft die Dichte besser, die langen Zeilen entstehen aber noch nicht.",
          "The rebuild with blocks matches density better, but the long rows do not yet appear.")}
  </div>
  <div style="margin-top:20px"></div>
  {P("Ein Versuch an 30 Dörfern zeigt: <b>Blöcke helfen genau dort, wo man es erwartet</b>, in Dörfern mit großen Gebäudeumrissen. Der Gewinn ist klein, aber stetig: Mit acht unabhängigen Zufallszahlen gemessen, war er in 14 von 15 Dörfern positiv. In den anderen Dörfern schaden sie. Der Kern bringt im Mittel nichts: Einzelne Dörfer gewinnen viel, andere verlieren ebenso viel.",
     "An experiment on 30 villages shows: <b>blocks help exactly where expected</b>, in villages with large building outlines. The gain is small but consistent: measured with eight independent sets of random numbers, it was positive in 14 of 15 villages. In the other villages they do harm. The core brings nothing on average: some villages gain a lot, others lose just as much.", "")}
  {chips([("Blöcke, große Umrisse: <b>+0,015</b>", "Blocks, large outlines: <b>+0.015</b>", "pos"), ("Blöcke, übrige schwache Dörfer: <b>−0,019</b>", "Blocks, other weak villages: <b>−0.019</b>", "neg"),
          ("Kern: <b>±0</b>", "Core: <b>±0</b>", ""), ("beide zusammen: <b>+0,002</b>", "both together: <b>+0.002</b>", "")])}
  <h3 style="margin-top:24px">{L("Was sonst noch fehlt", "What else is missing")}</h3>
  <ul class="plain">
    <li>{L("<b>Geplante Raster</b> erreicht das Verfahren nicht: Delphi hat 35 % Viererkreuzungen, sein Nachbau 12 %. Dafür bräuchte es ein eigenes Regelwerk.", "<b>Planned grids</b> are beyond the procedure: Delphi has 35% four-way crossings, its rebuild 12%. That would need its own set of rules.")}</li>
    <li>{L("<b>Das Wegenetz ist zu regelmäßig.</b> Kurze Versätze, private Zugänge, Treppen und Durchgänge fehlen, allerdings oft auch in OpenStreetMap.", "<b>The path network is too regular.</b> Short offsets, private accesses, stairs and passages are missing, though often in OpenStreetMap too.")}</li>
    <li>{L("<b>Gleiche Gewichte.</b> Die sechs Gruppen zählen gleich, in jeder Gruppe jedes Maß gleich. Ob Menschen die Ähnlichkeit genauso beurteilen, hat noch niemand blind geprüft.", "<b>Equal weights.</b> The six groups count equally, and within each group every measure counts equally. Nobody has yet checked blind whether people judge similarity the same way.")}</li>
    <li>{L("<b>Häuser in Parzellen wachsen lassen</b> hat ein eigener Pilotversuch an zwölf Dörfern geprüft. Einzelne Dörfer wurden besser, insgesamt blieb das bisherige Verfahren stärker; es wurde nicht übernommen.", "<b>Letting houses grow inside parcels</b> was tested in a separate pilot on twelve villages. Single villages improved, but overall the existing procedure remained stronger; it was not adopted.")}</li>
  </ul>
""")

# ---------------------------------------------------------------- 10 Planung
s10 = abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?", f"""
  {P("Die Studie ist Grundlagenforschung. Einige Folgerungen lassen sich aber schon ziehen, für alle, die in gewachsenen Dörfern planen oder Siedlungen vergleichen wollen.",
     "The study is basic research. But some conclusions can already be drawn for anyone who plans in villages that have grown over time or wants to compare settlements.")}
  <div class="grid">
    {karte("Vergleichen braucht einen gleichen Maßstab", "Comparison needs a common yardstick", "Offene Daten erlauben es, hunderte Orte gleich zu zeichnen und gleich zu messen. Erst dann sagt eine Zahl etwas: Ist dieser Ort dichter, verzweigter, gerichteter als seine Nachbarn?", "Open data make it possible to draw and measure hundreds of places the same way. Only then does a number mean something: is this place denser, more branched, more oriented than its neighbours?")}
    {karte("Am Hang zählt die Gehzeit", "On a slope, walking time counts", "Läden hängen nur schwach am Wegenetz, und in Dörfern dieser Größe eher an der Nähe in Metern als an der Zahl der Richtungswechsel. Am Hang beschreibt die Gehzeit Erreichbarkeit etwas besser als die reine Weglänge.", "Shops depend only weakly on the path network, and in villages of this size more on closeness in metres than on the number of turns. On a slope, walking time describes accessibility a little better than plain path length.")}
    {karte("Jeder Ort hat seine eigene Handschrift", "Each village has a distinctive character", "Einen allgemeinen Typ „Bergdorf“ gibt es nur grob. In unserem Versuch an 30 Dörfern reichten Gelände und Land nicht aus, um die passenden Zahlen eines Dorfs vorherzusagen. Wer weiterbauen will, sollte das einzelne Dorf genau lesen.", "A general type “mountain village” exists only roughly. In our experiment with 30 villages, terrain and country were not enough to predict the settings that fit a village. Anyone who wants to build on should read the individual village closely.")}
    {karte("Struktur als Prüfliste", "Structure as a checklist", "Die sechs Gruppen, also Dichte, Gebäude, Lage im Gelände, Wege, Zentralität und Parzellen, beschreiben den Charakter eines Orts in prüfbaren Größen. Sie können helfen zu fragen, ob eine Erweiterung zum Bestand passt.", "The six groups, namely density, buildings, position in the terrain, paths, centrality and parcels, describe the character of a place in measurable terms. They can help ask whether an extension fits what is there.")}
  </div>
  {lehre("Zeilen und Fronten entstehen aus Parzellen und Zeit", "Rows and frontages arise from parcels and time", "Gerade die dichten Zeilen, die Bergdörfer so prägen, kann das Verfahren noch nicht erzeugen. Die Literatur erklärt sie mit schmalen, tiefen Parzellen am Weg, die über lange Zeit geschlossen bebaut wurden. Zum Charakter solcher Orte gehört also die Teilung des Bodens, nicht nur die Häuser.", "It is precisely the dense rows that shape mountain villages so much that the procedure cannot yet generate. The literature explains them through narrow, deep plots along the path that were built up continuously over a long time. So the character of such places lies in how the land is divided, not just in the houses.")}
""")

QUELLEN = [
    ("König, R. (2026): <i>Bergdörfer. Dokumentation der Siedlungsanalyse und der prozeduralen Generierung</i> (Bericht). In Zusammenarbeit mit Claude von Anthropic. Zenodo.", "https://doi.org/10.5281/zenodo.24778466"),
    ("Emilien, A., Bernhardt, A., Peytavie, A., Cani, M.-P. &amp; Galin, E. (2012): Procedural Generation of Villages on Arbitrary Terrains. <i>The Visual Computer</i> 28, 809–818.", "https://doi.org/10.1007/s00371-012-0699-7"),
    ("Hillier, B., Penn, A., Hanson, J., Grajewski, T. &amp; Xu, J. (1993): Natural Movement: or, Configuration and Attraction in Urban Pedestrian Movement. <i>Environment and Planning B</i> 20, 29–66.", "https://doi.org/10.1068/b200029"),
    ("Schneider, S., Abdulmawla, A. &amp; Donath, D. (2017): The Effect of the Street Network on Movement Patterns and Land Use in Small Cities. <i>Proceedings of the 11th Space Syntax Symposium</i>, Lissabon/Lisbon, #110.", None),
    ("Tobler, W. (1993): Three Presentations on Geographical Analysis and Modeling. <i>NCGIA Technical Report</i> 93-1.", None),
    ("Eden, M. (1961): A Two-Dimensional Growth Process. <i>Proceedings of the 4th Berkeley Symposium on Mathematical Statistics and Probability</i> 4, 223–239.", None),
    ("Raimbault, J. (2018): Calibration of a Density-Based Model of Urban Morphogenesis. <i>PLoS ONE</i> 13 (9), e0203516.", "https://doi.org/10.1371/journal.pone.0203516"),
    ("Daten / data: © OpenStreetMap-Mitwirkende / contributors, ODbL 1.0.", "https://www.openstreetmap.org/copyright"),
    ("Gelände / terrain: AWS Terrain Tiles (Terrarium), in Europa vor allem / in Europe mainly EU-DEM.", "https://registry.opendata.aws/terrain-tiles/"),
    ("Methodenbeschreibung / method description: Bergdörfer.", "https://entwurfsforschung.de/lab/methode/bergdoerfer/"),
]

CSS_EXTRA = r""".zentr svg{display:block;margin-left:auto;margin-right:auto}

.hl{stroke:var(--grey);stroke-width:.6;fill:none;opacity:.85}
.wg{stroke:var(--ink);stroke-width:1.4;fill:none;stroke-linejoin:round;stroke-linecap:round}
.wgn{stroke:var(--blue);stroke-width:2;fill:none;stroke-linejoin:round;stroke-linecap:round}
.wf{stroke:var(--ink);stroke-width:.9;fill:none;stroke-dasharray:2 1.5}
.wfn{stroke:var(--blue);stroke-width:1.2;fill:none;stroke-dasharray:2 1.5}
.hs{fill:var(--ink)}
.hsn{fill:var(--blue)}
.hsg{fill:none;stroke:var(--grey);stroke-width:.9;stroke-dasharray:2 1.4}
.hsb{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1}
.ring{fill:none;stroke:var(--blue);stroke-width:.9;stroke-dasharray:3 2}
.pz{fill:var(--blueSoft);stroke:var(--blue);stroke-width:.8}
.pzg{fill:none;stroke:var(--grey);stroke-width:.6}
.kand{fill:none;stroke:var(--ink2);stroke-width:1;stroke-dasharray:2.5 1.5}
.kandw{fill:var(--blue);stroke:var(--blue);stroke-width:1}
.foto img{border:1px solid var(--line)}
.pk{font-size:8px;font-weight:600}
.film6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:18px}
.film6 .tafel{padding:8px}
.film6 figcaption{font-size:13.5px}
.film6 figcaption b{font-size:14.5px}
.grid6{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:16px}
.grid6 .card{padding:12px}
.grid6 .card h3{font-size:15px}
.grid6 .card p{font-size:14px}
.rows.schmal .row{grid-template-columns:minmax(0,13em) minmax(0,1fr) 3.6em;font-size:14.5px}
@media(max-width:900px){.film6,.grid6{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:620px){.film6,.grid6{grid-template-columns:repeat(2,minmax(0,1fr))}.rows.schmal .row{grid-template-columns:minmax(0,1fr) 3.6em}}
"""

inhalt = s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9 + s10

html = seite(
    doku_id="bergdoerfer",
    titel=("So funktionieren die Bergdörfer", "How the mountain villages work"),
    kicker=("Bergdörfer · einfach erklärt", "Mountain villages · explained simply"),
    lead=("Wir haben 332 Bergdörfer aus 13 Ländern Südeuropas aus offenen Karten erfasst, gleich gezeichnet und vermessen. Dann lässt ein Programm jedes Dorf auf seinem Gelände neu wachsen. Eine Suche stellt seine Zahlen so ein, dass der Nachbau dem Original in gemessenen Merkmalen möglichst nahe kommt.",
          "We captured 332 mountain villages from 13 countries in southern Europe from open maps, drew them the same way and measured them. Then a program grows each village anew on its terrain. A search tunes the program’s settings so that the rebuild comes as close as possible to the original in measured features."),
    beschreibung=("Einfach erklärt: wie wir 332 Bergdörfer aus offenen Karten erfassen, messen, vergleichen und mit Regeln aus dem Gelände nachbauen, und was dabei herauskommt.",
                  "Explained simply: how we capture, measure and compare 332 mountain villages from open maps and rebuild them from their terrain with rules, and what comes out of it."),
    knoepfe=[(APP, "Bergdörfer ausprobieren", "Try the mountain villages"),
             ("/lab/siedlungsanalyse/nachbau.html", "Nachbau ansehen", "See the rebuild")],
    nav=[("frage", "Die Frage", "The question"), ("sammlung", "Sammlung", "Collection"), ("wege", "Wege und Nutzung", "Paths and use"),
         ("wachstum", "Nachbau", "Rebuild"), ("suche", "Parameter", "Parameters"), ("aehnlich", "Ähnlichkeit", "Similarity"),
         ("ergebnis", "Ergebnis", "Result"), ("versuche", "Versuche", "Experiments"), ("grenzen", "Grenzen", "Limits"),
         ("planung", "Für die Planung", "For planning"), ("quellen", "Quellen", "Sources")],
    inhalt=inhalt,
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

meta = {
    "titel": {"de": "So funktionieren die Bergdörfer", "en": "How the mountain villages work"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: Sammlung aus offenen Karten, Wege und Nutzung, Wachstum aus dem Gelände, Suche der Parameter, strukturelle Ähnlichkeit, Ergebnisse und Grenzen.",
             "en": "Explained simply, with diagrams: collection from open maps, paths and use, growth from the terrain, parameter search, structural similarity, results and limits."},
    "cover": "img/bergdoerfer/bd_k_a_wand.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, meta)
