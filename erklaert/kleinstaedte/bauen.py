"""Erklärseite „Thüringer Kleinstädte einfach erklärt“ (DE/EN) für lab/doku/#kleinstaedte.

Einfache Sprache, viele Schaubilder: Auswahl und Daten, Wahlen seit 2013 (Gebietsreformen, Briefwahl), Wegenetz und
Zentralität, Läden und Zentralität, Erreichbarkeit und Lebensqualität, Wahl und Raum, Wandel der Gemeinden 2013–2025,
Nachbau der Stadtkerne, Grenzen, Folgen für die Planung. Alle Zahlen stammen aus der Dokumentation
(entwurfsforschung.de/lab/doku/#kleinstaedte, Stand 3.12.2026); die Schaubilder sind schematisch.

Aufruf: py -3 erklaert/kleinstaedte/bauen.py  →  erklaert/kleinstaedte/index.html und meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/kleinstaedte/"
APP = "/lab/siedlungsanalyse/kleinstaedte.html"


# ------------------------------------------------------------------ Helfer
def zf(x, nd=2, lang="de", plus=False):
    """Zahl mit echtem Minus; deutsch mit Komma."""
    s = f"{x:+.{nd}f}" if plus else f"{x:.{nd}f}"
    s = s.replace("-", "−")
    return s.replace(".", ",") if lang == "de" else s


def TZ(x, nd, X, Y, cls="wz", anchor="start", plus=False, vor=("", ""), nach=("", "")):
    """Zahl als SVG-Text in beiden Sprachen."""
    return T(vor[0] + zf(x, nd, "de", plus) + nach[0], vor[1] + zf(x, nd, "en", plus) + nach[1], X, Y, cls, anchor)


PROZ = (" %", "%")


def bild2(name_de, name_en, alt_de, alt_en, titel_de, titel_en, text_de, text_en):
    """Abbildung aus der Dokumentation, mit eigener englischer Fassung, wo es eine gibt."""
    cap = f'<figcaption>{L(f"<b>{titel_de}</b>{text_de}", f"<b>{titel_en}</b>{text_en}")}</figcaption>'
    return (f'<figure class="tafel foto"><img src="{IMG}{name_de}" alt="{alt_de}" loading="lazy" lang="de">'
            f'<img src="{IMG}{name_en or name_de}" alt="{alt_en}" loading="lazy" lang="en">{cap}</figure>')


def pfeil(x1, y1, x2, y2, cls="ar", spitze="spitze"):
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#{spitze})"/>'


def chip(de, en, cls=""):
    return f'<span class="chip{" " + cls if cls else ""}">{L(de, en)}</span>'


# ------------------------------------------------------------------ kleine Symbole (20 × 20)
def sym(art, x, y):
    g = f'<g transform="translate({x} {y})">'
    if art == "geb":
        g += '<rect class="fi" x="2" y="7" width="7" height="11"/><rect class="fi" x="11" y="3" width="7" height="15"/>'
    elif art == "gitter":
        for i in range(3):
            for j in range(3):
                g += f'<rect class="cz{1 + (i + j) % 4}" x="{1 + i * 6.3:.1f}" y="{1 + j * 6.3:.1f}" width="5.6" height="5.6"/>'
    elif art == "urne":
        g += ('<rect class="kastb" x="3" y="8" width="14" height="10" rx="1"/><line class="lb" x1="7" y1="8" x2="13" y2="8"/>'
              '<rect class="r" x="7.5" y="2" width="5" height="8"/>')
    elif art == "bus":
        g += ('<rect class="kastb" x="2" y="3" width="16" height="11" rx="2"/><line class="lb" x1="2" y1="9" x2="18" y2="9"/>'
              '<circle class="knf" cx="6" cy="16" r="2"/><circle class="knf" cx="14" cy="16" r="2"/>')
    elif art == "weg":
        g += '<polyline class="ln" points="0,18 7,11 13,13 20,2"/><polyline class="ln" points="7,11 4,2"/><circle class="knf" cx="13" cy="13" r="2.2"/>'
    elif art == "fuss":
        g += '<circle class="knf" cx="10" cy="3.5" r="2.5"/><polyline class="lb" points="10,7 10,13 6,19"/><polyline class="lb" points="10,13 14,19"/><polyline class="lb" points="5,10 10,8 15,11"/>'
    elif art == "netz":
        g += ('<polyline class="ln" points="1,17 8,10 19,12"/><polyline class="ln" points="8,10 9,1"/><polyline class="ln" points="8,10 3,4"/>'
              '<polyline class="lb" points="1,17 8,10 19,12" style="stroke-width:2.6"/>')
    elif art == "nachbau":
        g += ('<rect class="kast" x="0.5" y="2" width="8.5" height="15"/><rect class="kastb" x="11" y="2" width="8.5" height="15"/>'
              '<rect class="fi" x="2.5" y="5" width="2.5" height="2"/><rect class="fi" x="4.5" y="11" width="3" height="2"/>'
              '<rect class="fb" x="13" y="6" width="2.5" height="2"/><rect class="fb" x="15" y="12" width="3" height="2"/>')
    return g + "</g>"


# ------------------------------------------------------------------ Mini-Schwarzplan
def miniplan(x, y, s, seed, n=34):
    r = random.Random(seed)
    g = f'<g transform="translate({x} {y})"><rect class="kast" x="0" y="0" width="{s}" height="{s}"/>'
    for k in range(3):
        yy = s * (0.18 + 0.32 * k) + r.uniform(-4, 4)
        g += (f'<path class="lg" d="M0 {yy:.1f} C {s * 0.3:.1f} {yy - 7:.1f} {s * 0.6:.1f} {yy + 7:.1f} {s} '
              f'{yy + r.uniform(-5, 5):.1f}"/>')
    cx, cy = s / 2 + r.uniform(-5, 5), s / 2 + r.uniform(-5, 5)
    for a in (r.uniform(0, 1.2), r.uniform(1.8, 3.0), r.uniform(3.6, 4.6), r.uniform(5.0, 6.0)):
        ex, ey = cx + math.cos(a) * s, cy + math.sin(a) * s
        ex, ey = min(max(ex, 0), s), min(max(ey, 0), s)
        g += f'<line class="ln" style="stroke-width:.9" x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}"/>'
    for _ in range(n):
        a = r.uniform(0, 2 * math.pi)
        d = abs(r.gauss(0, s * 0.17))
        hx, hy = cx + math.cos(a) * d, cy + math.sin(a) * d
        if 2 < hx < s - 5 and 2 < hy < s - 5:
            g += f'<rect class="fi" x="{hx:.1f}" y="{hy:.1f}" width="3.2" height="2.4"/>'
    return g + "</g>"


# ------------------------------------------------------------------ 1 Worum es geht
def bild_fluss():
    s = T("Offene Daten", "Open data", 20, 26, "kt", "start")
    links = [("Kataster: Gebäude, Flurstücke", "Cadastre: buildings, parcels", "geb"),
             ("Zensus 2022: 100-m-Raster", "Census 2022: 100 m grid", "gitter"),
             ("Wahlen seit 2013", "Elections since 2013", "urne"),
             ("Fahrplan von Bus und Bahn", "Bus and train timetable", "bus"),
             ("OpenStreetMap: Wege, Einrichtungen", "OpenStreetMap: paths, amenities", "weg")]
    for k, (d, e, ic) in enumerate(links):
        y = 64 + k * 40
        s += sym(ic, 20, y - 14) + T(d, e, 50, y + 1, "kl", "start")
    s += pfeil(268, 136, 316, 136)
    s += T("57 Städte, gleich gezeichnet", "57 towns, drawn alike", 432, 26, "kt")
    for i in range(3):
        for j in range(3):
            s += miniplan(339 + i * 64, 44 + j * 64, 58, 11 + i * 3 + j, 30 + 8 * ((i + j) % 3))
    s += T("je 4 × 4 km, Norden oben", "each 4 × 4 km, north up", 432, 252, "kl")
    s += pfeil(540, 136, 584, 136)
    s += T("Messen und vergleichen", "Measure and compare", 596, 26, "kt", "start")
    rechts = [("Wege zu Fuß, mit Bus und Bahn", "Walking, bus and train", "fuss"),
              ("Zentralität des Wegenetzes", "Street-network centrality", "netz"),
              ("Wahl und Raum", "Elections and space", "urne"),
              ("Nachbau der Stadtkerne", "Rebuilding the town cores", "nachbau")]
    for k, (d, e, ic) in enumerate(rechts):
        y = 70 + k * 46
        s += sym(ic, 596, y - 14) + T(d, e, 626, y + 1, "kl", "start")
    return s


def bild_auswahl():
    s = '<rect class="kast" x="10" y="10" width="240" height="205" rx="10"/>'
    s += T("61 Gemeinden", "61 municipalities", 24, 38, "kt", "start")
    s += T("mit Stadtrecht und 5.000 bis", "with town status and 5,000 to", 24, 58, "kl", "start")
    s += T("25.000 Einwohnern (31.12.2025)", "25,000 inhabitants (31 Dec 2025)", 24, 74, "kl", "start")
    for k in range(61):
        s += f'<circle class="kng" cx="{34 + (k % 11) * 19}" cy="{98 + (k // 11) * 19}" r="6"/>'
    s += pfeil(258, 112, 294, 112)
    s += '<rect class="kast" x="302" y="10" width="200" height="205" rx="10"/>'
    s += T("4 gestrichen", "4 removed", 316, 38, "kt", "start")
    s += T("Zusammenschlüsse ohne", "mergers without a", 316, 58, "kl", "start")
    s += T("echte Kernstadt:", "genuine core town:", 316, 74, "kl", "start")
    for k, n in enumerate(("Am Ettersberg", "An der Schmücke", "Nottertal-Heilinger Höhen", "Werra-Suhl-Tal")):
        y = 104 + k * 26
        s += f'<circle class="kng" cx="324" cy="{y - 4}" r="6"/><path class="lr" d="M318 {y - 10} l12 12 M330 {y - 10} l-12 12"/>'
        s += T(n, n, 338, y, "kl", "start")
    s += pfeil(510, 112, 546, 112)
    s += '<rect class="kastb" x="554" y="10" width="240" height="205" rx="10"/>'
    s += T("57 Städte", "57 towns", 568, 38, "kt", "start")
    s += T("in vier Planungsregionen", "in four planning regions", 568, 58, "kl", "start")
    for k in range(57):
        s += f'<circle class="knf" cx="{578 + (k % 11) * 19}" cy="{98 + (k // 11) * 19}" r="6"/>'
    return s


REGIONEN = [("Ostthüringen", "East Thuringia", 18), ("Südwestthüringen", "Southwest Thuringia", 16),
            ("Mittelthüringen", "Central Thuringia", 12), ("Nordthüringen", "North Thuringia", 11)]
regionen_html = "".join(
    f'<div class="row"><span class="lab">{L(d, e)}</span><div class="bar"><span style="width:{n / 18 * 100:.0f}%"></span></div>'
    f'<span class="w">{L(f"{n} Städte", f"{n} towns")}</span></div>' for d, e, n in REGIONEN)


# ------------------------------------------------------------------ 2 Daten je Stadt
def _stadt(seed=3):
    """Schematische Stadt im Feld 0..220 (u, v) für den Ebenenstapel."""
    r = random.Random(seed)
    c = (110, 112)
    wege = []
    for a in (0.3, 1.5, 2.6, 3.5, 4.4, 5.5):
        pts, x, y = [c], c[0], c[1]
        for _ in range(6):
            a += r.uniform(-0.25, 0.25)
            x, y = x + math.cos(a) * 22, y + math.sin(a) * 22
            pts.append((max(0, min(220, x)), max(0, min(220, y))))
        wege.append(pts)
    ring = [(c[0] + math.cos(t / 9 * 2 * math.pi) * 48, c[1] + math.sin(t / 9 * 2 * math.pi) * 40) for t in range(10)]
    wege.append(ring)
    haeuser = []
    for _ in range(150):
        a, d = r.uniform(0, 2 * math.pi), abs(r.gauss(0, 42))
        x, y = c[0] + math.cos(a) * d, c[1] + math.sin(a) * d
        if 4 < x < 210 and 4 < y < 210:
            haeuser.append((x, y, r.uniform(4, 8), r.uniform(3, 6), r.random()))
    return c, wege, haeuser


def bild_ebenen():
    c, wege, haeuser = _stadt()
    r = random.Random(7)

    def ebene(i, inhalt):
        y0 = 14 + i * 72
        return (f'<g transform="translate(20 {y0}) matrix(1 0 0.75 0.36 0 0) scale(0.8636)"><rect class="lay" x="0" y="0" width="220" height="220"/>'
                f'{inhalt}</g>')
    inh = []
    # 0 Einrichtungen und Wahllokale
    e = ""
    for _ in range(14):
        a, d = r.uniform(0, 2 * math.pi), abs(r.gauss(0, 38))
        e += f'<circle class="knf" cx="{c[0] + math.cos(a) * d:.1f}" cy="{c[1] + math.sin(a) * d:.1f}" r="3.6"/>'
    for x, y in ((80, 90), (140, 80), (120, 150), (60, 150)):
        e += f'<rect class="wl" x="{x - 6}" y="{y - 6}" width="12" height="12"/>'
    inh.append(e)
    # 1 Zensus
    z = ""
    for i in range(11):
        for j in range(11):
            d = math.hypot(i * 20 + 10 - c[0], j * 20 + 10 - c[1]) + r.uniform(-12, 12)
            k = 4 if d < 32 else 3 if d < 55 else 2 if d < 78 else 1 if d < 98 else 0
            if k:
                z += f'<rect class="cz{k}" x="{i * 20 + 1}" y="{j * 20 + 1}" width="18" height="18"/>'
    inh.append(z)
    # 2 Gebäude
    g = ""
    for x, y, w, h, q in haeuser:
        cls = "fb" if q < 0.08 else "fg" if q > 0.85 else "fi"
        g += f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
    inh.append(g)
    # 3 Wege
    inh.append("".join('<polyline class="ln ns" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in p) + '"/>' for p in wege))
    # 4 Höhenlinien
    hl = ""
    for k in range(6):
        y = 18 + 38 * k
        hl += f'<path class="lg ns" d="M0 {y} C 60 {y - 22} 140 {y + 30} 220 {y + 4}"/>'
    inh.append(hl)
    s = ""
    for i in range(4, -1, -1):
        s += ebene(i, inh[i])
    texte = [("Einrichtungen und Wahllokale", "Amenities and polling stations", "OpenStreetMap, Landesamt für Statistik", "OpenStreetMap, State Office for Statistics"),
             ("Einwohner je 100-m-Zelle", "Inhabitants per 100 m cell", "Zensus 2022: Alter, Miete, Eigentum …", "Census 2022: age, rent, ownership …"),
             ("Gebäude mit Nutzung und Geschossen", "Buildings with use and storeys", "Kataster ALKIS, 9 Nutzungen", "ALKIS cadastre, 9 uses"),
             ("Wege", "Paths", "OpenStreetMap, auch für die Zentralität", "OpenStreetMap, also for centrality"),
             ("Höhenlinien alle 5 m", "Contour lines every 5 m", "Gelände wie bei den Bergdörfern", "Terrain as for the mountain villages")]
    for i, (a, b, cc, d) in enumerate(texte):
        yc = 14 + i * 72 + 34
        s += f'<line class="lg" x1="{20 + 190 + 0.75 * 95 + 4:.0f}" y1="{yc}" x2="372" y2="{yc}"/>'
        s += T(a, b, 380, yc - 2, "kt", "start") + T(cc, d, 380, yc + 16, "kl", "start")
    return s


WL = [(55, 52), (158, 42), (128, 116)]


def bild_wahllokal():
    s = ""
    r = random.Random(5)
    for p in range(3):
        x0 = p * 268
        s += f'<g transform="translate({x0} 0)">'
        titel = [("1 Grenzen unbekannt", "1 Boundaries unknown"), ("2 Wahllokal als Punkt", "2 Polling station as a point"),
                 ("3 Näherung der Bezirke", "3 Approximate districts")][p]
        s += T(*titel, 10, 22, "kt", "start")
        s += '<rect class="kast" x="10" y="36" width="220" height="150"/>'
        if p == 0:
            s += '<path class="ld" d="M100 36 C 90 80 120 110 95 186 M95 110 C 140 100 180 120 230 96"/>'
            s += '<text class="gross" x="54" y="124" text-anchor="middle">?</text><text class="gross" x="170" y="80" text-anchor="middle">?</text><text class="gross" x="168" y="160" text-anchor="middle">?</text>'
            s += T("Wahlbezirke sind nicht offen", "Polling districts are not openly", 120, 208, "kl") + T("verfügbar", "available", 120, 224, "kl")
        if p == 1:
            s += '<polyline class="lg" points="10,90 80,84 150,70 230,64"/><polyline class="lg" points="90,36 96,110 84,186"/><polyline class="lg" points="96,110 170,128 230,150"/>'
            for x, y in WL:
                s += f'<rect class="wlf" x="{10 + x - 6}" y="{36 + y - 6}" width="12" height="12"/>'
            s += T("verortet über die Adresse, sonst über", "located by address, otherwise by", 120, 208, "kl") + T("Einrichtung, Straße oder Ortsteil", "facility, street or district", 120, 224, "kl")
        if p == 2:
            nx, ny = 12, 8
            cw, ch = 220 / nx, 150 / ny
            zu = {}
            for i in range(nx):
                for j in range(ny):
                    rand = i in (0, nx - 1) or j in (0, ny - 1)
                    if rand and r.random() < 0.45:
                        continue
                    mx, my = (i + 0.5) * cw, (j + 0.5) * ch
                    k = min(range(3), key=lambda q: (WL[q][0] - mx) ** 2 + (WL[q][1] - my) ** 2)
                    zu[(i, j)] = k
                    s += f'<rect class="v{k + 1}" x="{10 + i * cw:.1f}" y="{36 + j * ch:.1f}" width="{cw:.1f}" height="{ch:.1f}"/>'
            for (i, j), k in zu.items():
                if (i + 1, j) in zu and zu[(i + 1, j)] != k:
                    s += f'<line class="lb" x1="{10 + (i + 1) * cw:.1f}" y1="{36 + j * ch:.1f}" x2="{10 + (i + 1) * cw:.1f}" y2="{36 + (j + 1) * ch:.1f}"/>'
                if (i, j + 1) in zu and zu[(i, j + 1)] != k:
                    s += f'<line class="lb" x1="{10 + i * cw:.1f}" y1="{36 + (j + 1) * ch:.1f}" x2="{10 + (i + 1) * cw:.1f}" y2="{36 + (j + 1) * ch:.1f}"/>'
            for x, y in WL:
                s += f'<rect class="wlf" x="{10 + x - 6}" y="{36 + y - 6}" width="12" height="12"/>'
            s += T("jede bewohnte Zensus-Zelle geht", "each inhabited census cell goes", 120, 208, "kl") + T("an das nächste Wahllokal", "to the nearest polling station", 120, 224, "kl")
        s += "</g>"
    return s


# ------------------------------------------------------------------ 3 Wahlen seit 2013
STADT = [(60, 60), (150, 50), (170, 120), (110, 160), (50, 130)]
GEM_A = [(150, 50), (230, 40), (240, 110), (170, 120)]
GEM_B = [(110, 160), (170, 120), (240, 110), (230, 180), (130, 190)]
AUSSEN = [(60, 60), (150, 50), (230, 40), (240, 110), (230, 180), (130, 190), (110, 160), (50, 130)]


def _poly(p, dx, dy, cls, k=1.0):
    return f'<polygon class="{cls}" points="' + " ".join(f"{x * k + dx:.1f},{y * k + dy:.1f}" for x, y in p) + '"/>'


def bild_gebiet():
    """Kompakt (500 × 236) für die Spalte neben dem Text."""
    k = 0.8
    s = T("2014: damals drei Gemeinden", "2014: then three municipalities", 10, 22, "kt", "start")
    s += _poly(STADT, 0, 34, "r", k) + _poly(GEM_A, 0, 34, "pg", k) + _poly(GEM_B, 0, 34, "pg", k)
    s += T("Stadt", "Town", 84, 116, "tx") + T("A", "A", 160, 104, "tx") + T("B", "B", 148, 154, "tx")
    s += T("je mit eigenem Ergebnis", "each with its own result", 105, 226, "kl")
    s += pfeil(208, 122, 290, 122)
    s += T("Stimmen", "add up", 249, 104, "kl") + T("addieren", "the votes", 249, 146, "kl")
    s += _poly(STADT, 290, 34, "pgb", k) + _poly(GEM_A, 290, 34, "pgb", k) + _poly(GEM_B, 290, 34, "pgb", k)
    s += ('<path class="ld" d="' + f"M{290 + 150 * k} {34 + 50 * k} L{290 + 170 * k} {34 + 120 * k} L{290 + 110 * k} {34 + 160 * k} "
          f"M{290 + 170 * k} {34 + 120 * k} L{290 + 240 * k} {34 + 110 * k}" + '"/>')
    s += _poly(AUSSEN, 290, 34, "umriss", k)
    s += T("Stadt heute", "Town today", 290 + 125 * k, 124, "kt")
    s += T("heute: ein Wert", "today: one value", 290 + 145 * k, 226, "kl")
    return s


def _umschlag(x, y):
    return f'<rect class="kast" x="{x}" y="{y}" width="20" height="13"/><polyline class="ln" style="stroke-width:.9" points="{x},{y} {x + 10},{y + 7} {x + 20},{y}"/>'


def bild_briefwahl():
    """Kompakt (480 × 262) für die Spalte neben dem Text."""
    s = '<rect class="kast" x="6" y="44" width="172" height="170" rx="10"/>'
    s += T("Gemeinde", "Municipality", 92, 72, "kt")
    s += '<rect class="kastb" x="65" y="118" width="54" height="42" rx="2"/><line class="lb" x1="79" y1="118" x2="105" y2="118" style="stroke-width:3"/>'
    s += '<rect class="r" x="84" y="98" width="16" height="24"/>'
    s += T("Urnenwahl", "in-person vote", 92, 192, "kl")
    s += '<path class="arg" d="M178 84 C 210 46 250 40 282 52" stroke-dasharray="5 4" marker-end="url(#spitzeg)"/>'
    for x, y in ((196, 54), (238, 40)):
        s += _umschlag(x, y)
    s += '<rect class="kast" x="290" y="6" width="184" height="100" rx="10"/>'
    s += T("Verband", "Association", 382, 32, "kt")
    s += T("zählt die Briefwahl", "often counts the", 382, 54, "kl")
    s += T("oft gemeinsam", "postal votes jointly", 382, 72, "kl")
    s += pfeil(178, 170, 282, 186)
    s += '<rect class="kastb" x="290" y="126" width="184" height="128" rx="10"/>'
    s += T("Ergebnis der Gemeinde", "Municipal result", 382, 152, "kt")
    s += T("nur Urnenwahl, darum", "in-person votes only,", 382, 174, "kl")
    s += T("Beteiligung zu niedrig", "so turnout is too low", 382, 192, "kl")
    s += '<circle class="hohl" cx="312" cy="226" r="5.5"/>' + T("hohl, nicht geschätzt", "hollow, not estimated", 324, 230, "kl", "start")
    return s


def bild_briefwahl_zahlen():
    s = T("741 Gemeindeergebnisse seit 2013", "741 municipal results since 2013", 10, 22, "kt", "start")
    sk = 400 / 741
    s += f'<rect class="st1" x="10" y="34" width="{450 * sk:.1f}" height="26"/>'
    s += f'<rect class="st2" x="{10 + 450 * sk:.1f}" y="34" width="{111 * sk:.1f}" height="26"/>'
    s += f'<rect class="st3" x="{10 + 561 * sk:.1f}" y="34" width="{180 * sk:.1f}" height="26"/>'
    s += T("450 mit Briefwahl", "450 with postal votes", 10, 78, "kl", "start")
    s += T("111 teilweise", "111 partial", 10 + (450 + 55) * sk, 78, "kl")
    s += T("180 ohne", "180 without", 410, 78, "kl", "end")
    s += T("Beispiel Ohrdruf, Bundestagswahl 2025:", "Example Ohrdruf, Bundestag election 2025:", 10, 116, "kt", "start")
    s += T("Wahlbeteiligung", "turnout", 10, 134, "kt", "start")
    sk2 = 3.3
    s += T("Ohrdruf, nur Urnenwahl", "Ohrdruf, in-person only", 10, 158, "kl", "start")
    s += f'<rect class="st3" x="10" y="164" width="{61.0 * sk2:.1f}" height="18"/>' + TZ(61.0, 1, 18 + 61.0 * sk2, 178, "wz", "start", nach=PROZ)
    s += T("Median der Städte mit Briefwahl", "median of towns with postal votes", 10, 204, "kl", "start")
    s += f'<rect class="st1" x="10" y="210" width="{79.2 * sk2:.1f}" height="18"/>' + TZ(79.2, 1, 18 + 79.2 * sk2, 224, "wz", "start", nach=PROZ)
    return s


# ------------------------------------------------------------------ 4 Wegenetz und Zentralität
def bild_netz_fahrbahn():
    s = '<line class="road" x1="15" y1="46" x2="105" y2="46"/><line class="road" x1="15" y1="62" x2="105" y2="62"/>'
    for x in (15, 45, 75, 105):
        s += f'<circle class="kng" cx="{x}" cy="46" r="2.4"/><circle class="kng" cx="{x + 8 if x < 105 else x}" cy="62" r="2.4"/>'
    s += pfeil(116, 54, 146, 54)
    s += '<line class="lb" x1="158" y1="54" x2="248" y2="54" style="stroke-width:2.6"/><circle class="knf" cx="158" cy="54" r="3"/><circle class="knf" cx="248" cy="54" r="3"/>'
    return s + T("vorher", "before", 60, 100, "kl") + T("nachher", "after", 203, 100, "kl")


def bild_netz_kreisel():
    s = '<circle class="road" cx="60" cy="54" r="22" style="fill:none"/>'
    for k in range(10):
        a = k / 10 * 2 * math.pi
        s += f'<circle class="kng" cx="{60 + math.cos(a) * 22:.1f}" cy="{54 + math.sin(a) * 22:.1f}" r="2.2"/>'
    s += '<path class="road" d="M60 32 V8 M60 76 V100 M38 54 H10 M82 54 H108"/>'
    s += pfeil(116, 54, 146, 54)
    s += '<path class="lb" style="stroke-width:2.6" d="M205 54 V10 M205 54 V100 M205 54 H160 M205 54 H250"/><circle class="knf" cx="205" cy="54" r="5"/>'
    return s + T("vorher", "before", 60, 116, "kl") + T("nachher", "after", 228, 116, "kl")


def bild_netz_gehsteig():
    s = '<line class="road" x1="15" y1="48" x2="105" y2="48" style="stroke-width:2.6"/><line class="ld" x1="15" y1="62" x2="105" y2="62"/>'
    s += '<line class="ld" x1="40" y1="48" x2="40" y2="62"/><line class="ld" x1="82" y1="48" x2="82" y2="62"/>'
    s += pfeil(116, 54, 146, 54)
    s += '<line class="lb" x1="158" y1="52" x2="248" y2="52" style="stroke-width:2.6"/>'
    return s + T("vorher", "before", 60, 100, "kl") + T("nachher", "after", 203, 100, "kl")


def _gitternetz():
    nx, ny = 7, 4
    pos = {(i, j): (40 + 52 * i, 84 + 58 * j) for i in range(nx) for j in range(ny)}
    h_weg = {(0, 0), (5, 0), (1, 3), (4, 3), (0, 2)}
    v_weg = {(2, 0), (4, 1), (1, 2), (5, 2), (6, 1)}
    kanten = [((i, j), (i + 1, j)) for j in range(ny) for i in range(nx - 1) if (i, j) not in h_weg]
    kanten += [((i, j), (i, j + 1)) for i in range(nx) for j in range(ny - 1) if (i, j) not in v_weg]
    nach = {p: [] for p in pos}
    for a, b in kanten:
        nach[a].append(b)
        nach[b].append(a)
    dist, sig = {}, {}
    for s0 in pos:
        d, sg, q = {s0: 0}, {s0: 1}, [s0]
        for u in q:
            for v in nach[u]:
                if v not in d:
                    d[v] = d[u] + 1
                    sg[v] = 0
                    q.append(v)
                if d[v] == d[u] + 1:
                    sg[v] += sg[u]
        assert len(d) == len(pos), "Netz zerfällt"
        dist[s0], sig[s0] = d, sg
    knoten = list(pos)
    zw = {k: 0.0 for k in kanten}
    for x, s0 in enumerate(knoten):
        for t in knoten[x + 1:]:
            for (u, v) in kanten:
                for a, b in ((u, v), (v, u)):
                    if dist[s0][a] + 1 + dist[t][b] == dist[s0][t]:
                        zw[(u, v)] += sig[s0][a] * sig[t][b] / sig[s0][t]
    nah = {p: 1 / (sum(dist[p].values()) / (len(pos) - 1)) for p in pos}
    return pos, kanten, zw, nah


def bild_choice_integration():
    pos, kanten, zw, nah = _gitternetz()
    zmax = max(zw.values())
    iw = sorted((nah[a] + nah[b]) / 2 for a, b in kanten)
    grenzen = [iw[int(len(iw) * q)] for q in (0.25, 0.5, 0.75)]
    s = ""
    for p, (dx, de_t, en_t, de_u, en_u) in enumerate([(0, "Choice: viel Durchgang", "Choice: much through-movement",
                                                        "dick: liegt auf vielen kürzesten Wegen", "thick: lies on many shortest routes"),
                                                       (410, "Integration: nah an allem", "Integration: close to everything",
                                                        "dunkel: wenige Schritte zu allen anderen", "dark: few steps to all the others")]):
        s += f'<g transform="translate({dx} 0)">' + T(de_t, en_t, 20, 24, "kt", "start") + T(de_u, en_u, 20, 44, "kl", "start")
        for a, b in kanten:
            (x1, y1), (x2, y2) = pos[a], pos[b]
            if p == 0:
                q = zw[(a, b)] / zmax
                cls = "lb" if q > 0.42 else "lg"
                s += f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" style="stroke-width:{1.2 + 6.5 * q:.1f}"/>'
            else:
                v = (nah[a] + nah[b]) / 2
                k = 1 + sum(v > g for g in grenzen)
                s += f'<line class="i{k}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
        for x, y in pos.values():
            s += f'<circle class="kng" cx="{x}" cy="{y}" r="2.2"/>'
        s += "</g>"
    return s


# ------------------------------------------------------------------ 5 Läden und Zentralität
OBEN = [(55, 42, 30, 22), (95, 56, 26, 28), (132, 32, 40, 22), (180, 60, 30, 24), (222, 36, 26, 40), (258, 62, 34, 22),
        (302, 46, 24, 30), (140, 6, 30, 16), (250, 8, 40, 16)]
UNTEN = [(50, 132, 34, 24), (95, 128, 22, 30), (126, 150, 40, 24), (176, 130, 28, 26), (216, 140, 40, 22), (270, 128, 30, 30),
         (310, 150, 26, 22), (180, 176, 40, 18), (98, 180, 30, 18)]


def _treffer(px, py, a, rects, L=95):
    dx, dy = math.cos(a), math.sin(a)
    best, wer = L, None
    for k, (x, y, w, h) in enumerate(rects):
        t0, t1 = -1e9, 1e9
        for p, d, lo, hi in ((px, dx, x, x + w), (py, dy, y, y + h)):
            if abs(d) < 1e-9:
                if p < lo or p > hi:
                    t0, t1 = 1, 0
                continue
            ta, tb = (lo - p) / d, (hi - p) / d
            t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        if t1 >= t0 and t0 > 0 and t0 < best:
            best, wer = t0, k
    return best, wer


def bild_sicht():
    rects = OBEN + UNTEN
    getroffen = set()
    s = ""
    strahlen = ""
    for px in (110, 190, 270):
        for k in range(36):
            a = k / 36 * 2 * math.pi
            t, wer = _treffer(px, 105, a, rects)
            if wer is not None:
                getroffen.add(wer)
            strahlen += f'<line class="ray" x1="{px}" y1="105" x2="{px + math.cos(a) * t:.1f}" y2="{105 + math.sin(a) * t:.1f}"/>'
    for k, (x, y, w, h) in enumerate(rects):
        s += f'<rect class="{"r" if k in getroffen else "bh"}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
    s += strahlen
    s += '<line class="lb" x1="40" y1="105" x2="345" y2="105" style="stroke-width:3.2"/>'
    for x in range(44, 346, 13):
        s += f'<circle class="kn" cx="{x}" cy="105" r="1.8"/>'
    for px in (110, 190, 270):
        s += f'<circle class="knf" cx="{px}" cy="105" r="3.6"/>'
    s += '<line class="ln" x1="250" y1="210" x2="345" y2="210"/><line class="ln" x1="250" y1="205" x2="250" y2="215"/><line class="ln" x1="345" y1="205" x2="345" y2="215"/>'
    s += T("100 m", "100 m", 297, 204, "k9")
    s += T("Segment", "segment", 40, 98, "k9", "start")
    return s


RBARS = [("Walk Score*", "Walk Score*", 0.84), ("ÖV-Güteklasse", "Public transport class", 0.51),
         ("Einwohner je Hektar", "Inhabitants per hectare", 0.48), ("Geschosse (Mittel)", "Storeys (mean)", 0.46),
         ("Bodenrichtwert", "Standard land value", 0.38), ("Wohngebäude (Anzahl)", "Residential buildings (number)", 0.35),
         ("Öffentliche Gebäude (Anzahl)", "Public buildings (number)", 0.20), ("Handelsgebäude (Anzahl)", "Retail buildings (number)", 0.11),
         ("Läden und Gastronomie (OSM)", "Shops and food outlets (OSM)", 0.08),
         ("Läden und Gastronomie (Overture)", "Shops and food outlets (Overture)", 0.07),
         ("Eigentümerquote", "Owner-occupier rate", -0.32)]


def bild_rbars():
    x0, sk, zh, oben = 430, 380, 26, 58
    s = T("Zusammenhang mit der Zentralität, je Straßensegment", "Association with centrality, per street segment", 10, 22, "kt", "start")
    s += T("r, Mittel über 55 Städte", "r, mean over 55 towns", 10, 40, "kl", "start")
    unten = oben + len(RBARS) * zh
    for v in (-0.3, 0.3):
        s += f'<line class="ld" x1="{x0 + v * sk}" y1="{oben - 8}" x2="{x0 + v * sk}" y2="{unten + 4}"/>'
    s += T("ab 0,3: mittel", "from 0.3: moderate", x0 + 0.3 * sk + 4, oben - 12, "ax", "start")
    for i, (d, e, v) in enumerate(RBARS):
        y = oben + i * zh
        s += T(d, e, 290, y + 14, "kl", "end")
        x, b = (x0, v * sk) if v >= 0 else (x0 + v * sk, -v * sk)
        cls = "st1" if abs(v) >= 0.3 else "stg"
        s += f'<rect class="{cls}" x="{x:.1f}" y="{y + 4}" width="{b:.1f}" height="14" rx="2"/>'
        s += TZ(v, 2, x0 + (v * sk if v >= 0 else 0) + 6, y + 15, "wz", "start", plus=True)
    s += f'<line class="null" x1="{x0}" y1="{oben - 8}" x2="{x0}" y2="{unten + 4}"/>'
    for v in (-0.3, 0, 0.3, 0.6):
        s += TZ(v, 1, x0 + v * sk, unten + 22, "ax", "middle", plus=v != 0)
    return s, unten + 30


H_ICO = {
    "laden": '<svg viewBox="0 0 44 44"><rect class="kastb" x="6" y="16" width="32" height="22"/><path class="lb" d="M4 16 L10 6 H34 L40 16 Z"/><rect class="r" x="11" y="22" width="10" height="16"/><rect class="r" x="25" y="22" width="9" height="8"/></svg>',
    "oeff": '<svg viewBox="0 0 44 44"><path class="lb" d="M6 16 L22 6 L38 16 Z"/><path class="lb" d="M10 18 V34 M18 18 V34 M26 18 V34 M34 18 V34"/><line class="lb" x1="6" y1="37" x2="38" y2="37"/></svg>',
    "geschoss": '<svg viewBox="0 0 44 44"><rect class="kastb" x="8" y="26" width="10" height="12"/><rect class="kastb" x="20" y="16" width="10" height="22"/><rect class="r" x="32" y="6" width="8" height="32"/></svg>',
    "massstab": '<svg viewBox="0 0 44 44"><rect class="kast" x="4" y="4" width="36" height="36"/><rect class="kastb" x="15" y="15" width="14" height="14"/><circle class="knf" cx="22" cy="22" r="2.5"/></svg>',
}


# ------------------------------------------------------------------ 6 Erreichbarkeit
def bild_walk():
    def X(m):
        return 50 + m * 0.165

    def Y(p):
        return 190 - p * 1.5
    s = f'<polygon class="bsoft" points="{X(0)},{Y(0)} {X(0)},{Y(100)} {X(400)},{Y(100)} {X(1600)},{Y(0)}"/>'
    s += f'<polyline class="lb" style="stroke-width:2.6" points="{X(0)},{Y(100)} {X(400)},{Y(100)} {X(1600)},{Y(0)} {X(2000)},{Y(0)}"/>'
    s += f'<line class="ln" x1="{X(0)}" y1="{Y(0)}" x2="{X(2000)}" y2="{Y(0)}"/><line class="ln" x1="{X(0)}" y1="{Y(0)}" x2="{X(0)}" y2="{Y(100) - 6}"/>'
    for m, d, e in ((0, "0", "0"), (400, "400", "400"), (800, "800", "800"), (1200, "1.200", "1,200"), (1600, "1.600", "1,600"), (2000, "2.000", "2,000")):
        s += f'<line class="ln" x1="{X(m)}" y1="{Y(0)}" x2="{X(m)}" y2="{Y(0) + 4}"/>' + T(d, e, X(m), Y(0) + 17, "ax")
    s += T("100", "100", X(0) - 6, Y(100) + 4, "ax", "end") + T("0", "0", X(0) - 6, Y(0) + 4, "ax", "end")
    s += T("Punkte", "points", 10, 26, "kl", "start")
    s += T("volle Punkte bis 400 m", "full points up to 400 m", X(400) + 6, Y(100) - 6, "kl", "start")
    s += T("keine Punkte", "no points", X(1600) + 6, Y(0) - 30, "kl", "start") + T("ab 1.600 m", "from 1,600 m", X(1600) + 6, Y(0) - 16, "kl", "start")
    s += T("Fußweg zur nächsten Einrichtung (m)", "walk to the nearest amenity (m)", X(1000), 228, "kl")
    return s


OEV = [("A", 0, "oe1"), ("B", 2, "oe1"), ("C", 11, "oe2"), ("D", 27, "oe3"), ("E", 26, "oe4"), ("F", 18, "oe5"), ("–", 16, "oe6")]


def bild_oev():
    s = T("Einwohner nach ÖV-Güteklasse", "Inhabitants by public transport class", 20, 24, "kt", "start")
    s += T("Mittel der 57 Städte", "mean of the 57 towns", 20, 42, "kl", "start")
    x, sk = 20, 3.6
    for buch, p, cls in OEV:
        w = p * sk
        if w:
            s += f'<rect class="{cls}" x="{x:.1f}" y="82" width="{w:.1f}" height="34"/>'
        if p >= 11:
            lab = buch if buch != "–" else ("keine", "none")
            s += T(lab if isinstance(lab, str) else lab[0], lab if isinstance(lab, str) else lab[1], x + w / 2, 104, "bu")
            s += T(f"{p} %", f"{p}%", x + w / 2, 134, "kl")
        x += w
    s += '<line class="ln" x1="24" y1="70" x2="24" y2="82"/>' + T("A 0 %, B 2 %", "A 0%, B 2%", 20, 66, "kl", "start")
    s += T("A sehr gut … F Grundangebot", "A very good … F basic service", 200, 166, "kl")
    s += T("Ein Stundentakt mit dem Zug ergibt nahe", "An hourly train gives only class D", 200, 188, "kl")
    s += T("am Bahnhof nur Klasse D.", "close to the station.", 200, 204, "kl")
    return s


def bild_wege():
    s = T("Zur nächsten Stadt ab 30.000 Einwohnern", "To the nearest town of 30,000 or more", 10, 24, "kt", "start")
    s += T("Reisezeit im Median", "median travel time", 10, 42, "kl", "start")
    sk = 4
    s += T("Bus und Bahn", "bus and train", 10, 74, "kl", "start")
    s += f'<rect class="st1" x="10" y="80" width="{73 * sk}" height="22" rx="2"/>' + T("73 min", "73 min", 18 + 73 * sk, 96, "wz", "start")
    s += f'<line class="lr" x1="{10 + 58 * sk}" y1="74" x2="{10 + 58 * sk}" y2="108" style="stroke-dasharray:3 2"/>'
    s += T("schnellste: 58", "fastest: 58", 10 + 58 * sk, 120, "k9")
    s += T("Auto (Schätzwert)", "car (estimate)", 10, 146, "kl", "start")
    s += f'<rect class="st3" x="10" y="152" width="{28 * sk}" height="22" rx="2"/>' + T("≈ 28 min", "≈ 28 min", 18 + 28 * sk, 168, "wz", "start")
    s += '<g transform="translate(430 0)">'
    s += T("Arbeitsplätze in Reichweite", "Jobs within reach", 10, 24, "kt", "start")
    s += T("Median der Städte", "median of the towns", 10, 42, "kl", "start")
    sk2 = 280 / 47760
    s += T("mit dem Auto in 30 Minuten", "by car within 30 minutes", 10, 74, "kl", "start")
    s += f'<rect class="st3" x="10" y="80" width="{47760 * sk2:.1f}" height="22" rx="2"/>' + T("47.760", "47,760", 18 + 280, 96, "wz", "start")
    s += T("mit Bus und Bahn in 60 Minuten", "by bus and train within 60 minutes", 10, 146, "kl", "start")
    s += f'<rect class="st1" x="10" y="152" width="{8535 * sk2:.1f}" height="22" rx="2"/>' + T("8.535", "8,535", 18 + 8535 * sk2, 168, "wz", "start")
    return s + "</g>"


def bild_lq():
    bs = [("Nahversorgung zu Fuß", "Local shops on foot"), ("Walkability", "Walkability"), ("ÖPNV-Anschluss", "Public transport"),
          ("Weg zur nächsten Stadt", "Trip to the nearest town"), ("erreichbare Arbeitsplätze", "Jobs within reach"),
          ("wenig Leerstand", "Low vacancy")]
    s = ""
    for k, (d, e) in enumerate(bs):
        y = 16 + k * 37
        s += f'<rect class="kast" x="10" y="{y}" width="228" height="29" rx="6"/>' + T(d, e, 22, y + 19, "kl", "start")
        s += T("Rang", "rank", 228, y + 19, "k9", "end")
        s += f'<line class="lg" x1="238" y1="{y + 14.5}" x2="330" y2="125"/>'
    s += '<rect class="kastb" x="330" y="95" width="196" height="60" rx="8"/>'
    s += T("Mittel der sechs Ränge", "mean of the six ranks", 428, 120, "kt") + T("= Lebensqualität (0–100)", "= quality of life (0–100)", 428, 140, "kl")
    s += pfeil(532, 125, 564, 125)
    s += T("vorn", "top", 576, 34, "kt", "start")
    for k, (n, w) in enumerate((("Heilbad Heiligenstadt", 80.5), ("Sömmerda", 80.2), ("Apolda", 78.6))):
        s += T(n, n, 576, 56 + k * 20, "kl", "start") + TZ(w, 1, 800, 56 + k * 20, "wz", "end")
    s += T("hinten", "bottom", 576, 136, "kt", "start")
    for k, (n, w) in enumerate((("Kaltennordheim", 23.7), ("Brotterode-Trusetal", 22.8), ("Großbreitenbach", 20.2))):
        s += T(n, n, 576, 158 + k * 20, "kl", "start") + TZ(w, 1, 800, 158 + k * 20, "wz", "end")
    s += T("ein Vergleich, kein absolutes Maß", "a comparison, not an absolute measure", 576, 232, "kl", "start")
    return s


# ------------------------------------------------------------------ 7 Wahl und Raum
KONTROLLE = [("Haushaltsgröße", "Household size", (0.66, 0.54, 0.29)), ("Eigentümerquote", "Owner-occupier rate", (0.61, 0.46, 0.17)),
             ("Fernwärme (Gebäude)", "District heating (buildings)", (-0.55, -0.44, -0.27)),
             ("Geschosse Wohnen (Kern)", "Residential storeys (core)", (-0.54, -0.33, -0.04)),
             ("Walkability-Index", "Walkability index", (-0.48, -0.22, 0.10))]


def bild_kontrolle():
    x0, sk = 540, 300
    s = ""
    for k, (cls, d, e, x) in enumerate((("st1", "einfach", "simple", 10), ("st2", "ohne Stadtgröße und Alter", "without town size and age", 120),
                                        ("st3", "zusätzlich ohne Arbeitslosigkeit und Einkommen", "also without unemployment and income", 340))):
        s += f'<rect class="{cls}" x="{x}" y="12" width="14" height="12"/>' + T(d, e, x + 20, 22, "kl", "start")
    oben = 50
    for i, (d, e, ws) in enumerate(KONTROLLE):
        y = oben + i * 50
        s += T(d, e, 300, y + 24, "kl", "end")
        for j, (v, cls) in enumerate(zip(ws, ("st1", "st2", "st3"))):
            yy = y + 6 + j * 12
            x, b = (x0, v * sk) if v >= 0 else (x0 + v * sk, -v * sk)
            s += f'<rect class="{cls}" x="{x:.1f}" y="{yy}" width="{max(b, 1):.1f}" height="9"/>'
            s += TZ(v, 2, x0 + v * sk + (5 if v >= 0 else -5), yy + 8.5, "k9", "start" if v >= 0 else "end", plus=True)
    y = oben + 5 * 50 + 10
    s += f'<line class="trenn" x1="10" y1="{y - 6}" x2="800" y2="{y - 6}"/>'
    s += T("Arbeitslosenquote (zum Vergleich)", "Unemployment rate (for comparison)", 300, y + 18, "kl", "end")
    s += f'<rect class="stg" x="{x0 - 0.74 * sk:.1f}" y="{y + 7}" width="{0.74 * sk:.1f}" height="12"/>'
    s += T("r = −0,74", "r = −0.74", x0 + 6, y + 17, "wz", "start")
    unten = y + 32
    s += f'<line class="null" x1="{x0}" y1="{oben - 4}" x2="{x0}" y2="{unten}"/>'
    for v in (-0.6, -0.3, 0, 0.3, 0.6):
        s += TZ(v, 1, x0 + v * sk, unten + 16, "ax", "middle", plus=v != 0)
    return s, unten + 24


AFD = [("Einkünfte je Steuerpflichtigem", "Income per taxpayer", -0.54, None, True),
       ("Miete", "Rent", -0.33, None, False), ("Leerstand", "Vacancy", 0.31, None, False),
       ("Weg zur nächsten Stadt", "Trip to the nearest town", 0.32, None, False),
       ("Bevölkerungsentwicklung 2013–2023", "Population change 2013–2023", -0.18, (-0.46, 0.13), False)]


def bild_afd():
    x0, sk = 560, 300
    s = T("Zusammenhang mit dem AfD-Anteil (Rangkorrelation r)", "Association with the AfD share (rank correlation r)", 10, 22, "kt", "start")
    oben = 56
    for k, (d, e, v, iv, fest) in enumerate(AFD):
        y = oben + k * 38
        s += T(d, e, 300, y + 4, "kl", "end")
        s += f'<line class="lg" x1="{x0 - 0.8 * sk}" y1="{y}" x2="{x0 + 0.8 * sk}" y2="{y}"/>'
        if iv:
            s += f'<line class="ln" x1="{x0 + iv[0] * sk:.1f}" y1="{y}" x2="{x0 + iv[1] * sk:.1f}" y2="{y}" style="stroke-width:2.2"/>'
            for w in iv:
                s += f'<line class="ln" x1="{x0 + w * sk:.1f}" y1="{y - 5}" x2="{x0 + w * sk:.1f}" y2="{y + 5}"/>'
        s += f'<circle class="{"knf" if fest else "hohl"}" cx="{x0 + v * sk:.1f}" cy="{y}" r="6.5"/>'
        s += TZ(v, 2, x0 + v * sk, y - 11, "k9", "middle", plus=True)
    unten = oben + 4 * 38 + 22
    s += f'<line class="null" x1="{x0}" y1="{oben - 18}" x2="{x0}" y2="{unten}"/>'
    for v in (-0.6, -0.3, 0, 0.3, 0.6):
        s += TZ(v, 1, x0 + v * sk, unten + 16, "ax", "middle", plus=v != 0)
    s += T("← weniger AfD, wo der Wert höher ist", "← less AfD where the value is higher", x0 - 8, unten + 36, "kl", "end")
    s += T("mehr AfD, wo der Wert höher ist →", "more AfD where the value is higher →", x0 + 8, unten + 36, "kl", "start")
    y = unten + 64
    s += f'<circle class="knf" cx="18" cy="{y - 4}" r="6"/>' + T("robust nach der Regel des Kapitels (explorativ)", "robust by the chapter's rule (exploratory)", 32, y, "kl", "start")
    s += f'<circle class="hohl" cx="438" cy="{y - 4}" r="6"/>' + T("nicht gesichert", "not established", 452, y, "kl", "start")
    return s, y + 12


def bild_ringe():
    s = ""
    for r_, cls in ((95, "cz1"), (66, "cz2"), (36, "cz3")):
        s += f'<circle class="{cls}" cx="110" cy="120" r="{r_}"/>'
    for x, y in ((110, 120), (150, 92), (70, 150), (40, 80), (176, 168), (190, 70)):
        s += f'<rect class="wlf" x="{x - 5}" y="{y - 5}" width="10" height="10"/>'
    s += T("Mitte", "centre", 110, 108, "k9") + T("Rand", "edge", 110, 214, "k9")
    s += T("Wahlbeteiligung im Wahllokal", "Turnout at the polling station", 222, 30, "kt", "start")
    s += T("Mitte: dicht, Mietwohnungen,", "Centre: dense, rented flats,", 222, 56, "kl", "start")
    s += T("viele Einrichtungen → niedriger", "many amenities → lower", 222, 72, "kl", "start")
    s += T("Rand: Eigenheime → höher", "Edge: owner homes → higher", 222, 96, "kl", "start")
    s += T("Walk Score r = −0,71", "Walk Score r = −0.71", 222, 134, "wz", "start")
    s += T("Eigentum r = +0,66", "Ownership r = +0.66", 222, 154, "wz", "start")
    s += T("Abstand zur Mitte r = +0,64", "Distance to centre r = +0.64", 222, 174, "wz", "start")
    s += T("nur Urnenwahl", "in-person votes only", 222, 200, "kl", "start")
    return s


# ------------------------------------------------------------------ 8 Wandel der Gemeinden
def bild_anstieg():
    def Y(p):
        return 210 - p * 3.4
    s = T("AfD-Anteil bei der Bundestagswahl", "AfD share in the Bundestag election", 10, 22, "kt", "start")
    for p in (10, 20, 30, 40):
        s += f'<line class="lg" x1="50" y1="{Y(p)}" x2="270" y2="{Y(p)}"/>' + T(f"{p} %", f"{p}%", 44, Y(p) + 4, "ax", "end")
    s += f'<line class="ln" x1="50" y1="{Y(0)}" x2="270" y2="{Y(0)}"/>'
    s += f'<line class="ld" x1="80" y1="{Y(6.2):.1f}" x2="250" y2="{Y(43.0):.1f}" style="stroke-width:1.8"/>'
    s += f'<line class="lb" x1="80" y1="{Y(6.2):.1f}" x2="250" y2="{Y(38.6):.1f}" style="stroke-width:2.8"/>'
    s += f'<circle class="knf" cx="80" cy="{Y(6.2):.1f}" r="4.5"/><circle class="knf" cx="250" cy="{Y(38.6):.1f}" r="4.5"/><circle class="kng" cx="250" cy="{Y(43.0):.1f}" r="4"/>'
    s += T("6,2 %", "6.2%", 72, Y(6.2) - 8, "wz", "end")
    s += T("Land 38,6 %", "State 38.6%", 260, Y(38.6) + 10, "wz", "start")
    s += T("57 Kleinstädte 43,0 %", "57 small towns 43.0%", 260, Y(43.0) - 4, "kl", "start")
    s += T("(Median, teils nur Urnenwahl)", "(median, partly in-person only)", 260, Y(43.0) + 10, "k9", "start")
    s += T("2013", "2013", 80, 228, "ax") + T("2025", "2025", 250, 228, "ax")
    return s


TEILE = [("A", 72, 12, 0), ("B", 22, 4, 0), ("C", 42, 4, 0), ("D", 20, 0, 13)]


def bild_tests():
    s = T("156 vorab festgelegte Tests", "156 pre-registered tests", 10, 22, "kt", "start")
    y = 40
    for buch, n, p05, ohne in TEILE:
        s += T(buch, buch, 14, y + 9, "kt", "start")
        for k in range(n):
            x, yy = 40 + (k % 24) * 11, y + (k // 24) * 12
            cls = "q1" if k < p05 else "q3" if k < ohne else "q0"
            s += f'<rect class="{cls}" x="{x}" y="{yy}" width="9" height="9"/>'
        y += ((n - 1) // 24 + 1) * 12 + 8
    y += 18
    s += f'<rect class="q1" x="12" y="{y - 9}" width="11" height="11"/>' + T("p < 0,05 ohne Korrektur: 20", "p < 0.05 without correction: 20", 32, y, "kl", "start")
    s += T("(rein zufällig erwartet: etwa 7)", "(expected by chance alone: about 7)", 32, y + 16, "kl", "start")
    s += f'<rect class="q3" x="12" y="{y + 26}" width="11" height="11"/>' + T("nicht schätzbar, zu wenige Ereignisse: 13", "not estimable, too few events: 13", 32, y + 35, "kl", "start")
    s += f'<rect class="q2" x="12" y="{y + 52}" width="11" height="11"/>' + T("gesichert nach Korrektur (q < 0,05): 0", "established after correction (q < 0.05): 0", 32, y + 61, "kl", "start")
    return s, y + 72


BEV = [("Teil A, drei Wahlpaare", "Part A, three election pairs", [6.13, 5.08, 3.96], None, True),
       ("Teil A ohne Ober- und Mittelzentren", "Part A without regional centres", [3.43, 4.02, 3.15], None, False),
       ("Panel B, nach Wahlberechtigten gewichtet", "Panel B, weighted by electorate", [8.78], (3.83, 11.15), True),
       ("Panel B, ungewichtet", "Panel B, unweighted", [3.97], (1.87, 6.48), False),
       ("Panel B ohne Ober- und Mittelzentren", "Panel B without regional centres", [2.96], (0.80, 4.75), False),
       ("Panel B mit eigenem Trend je Gebiet", "Panel B with each area's own trend", [0.85], (-2.47, 4.22), False)]


def bild_bev():
    def X(v):
        return 444 + v * 28
    s = T("Stärkerer AfD-Anstieg je 10 % Bevölkerungsverlust, in Prozentpunkten", "Stronger AfD rise per 10% population loss, in percentage points", 10, 22, "kt", "start")
    s += T("explorativ umgerechnet; keiner dieser Tests ist nach der Korrektur gesichert", "converted exploratively; none of these tests is established after correction", 10, 40, "kl", "start")
    oben = 76
    for k, (d, e, ws, iv, blau) in enumerate(BEV):
        y = oben + k * 34
        s += T(d, e, 340, y + 4, "kl", "end")
        s += f'<line class="lg" x1="{X(-3)}" y1="{y}" x2="{X(12)}" y2="{y}"/>'
        if iv:
            s += f'<line class="{"lb" if blau else "ln"}" x1="{X(iv[0]):.1f}" y1="{y}" x2="{X(iv[1]):.1f}" y2="{y}" style="stroke-width:2.2"/>'
        for w in ws:
            s += f'<circle class="{"knf" if blau else "kng"}" cx="{X(w):.1f}" cy="{y}" r="5.5"/>'
        if len(ws) == 1:
            s += TZ(ws[0], 2, X(ws[0]), y - 10, "k9", "middle", plus=True)
        else:
            s += T(f"{zf(min(ws), 2, 'de', True)} bis {zf(max(ws), 2, 'de', True)}", f"{zf(min(ws), 2, 'en', True)} to {zf(max(ws), 2, 'en', True)}",
                   (X(min(ws)) + X(max(ws))) / 2, y - 10, "k9", "middle")
    unten = oben + 5 * 34 + 18
    s += f'<line class="null" x1="{X(0)}" y1="{oben - 14}" x2="{X(0)}" y2="{unten}"/>'
    for v in (0, 3, 6, 9, 12):
        s += T(str(v), str(v), X(v), unten + 16, "ax")
    return s, unten + 24


# ------------------------------------------------------------------ 9 Nachbau
def _nachbau_daten(seed=21):
    r = random.Random(seed)
    c = (100, 88)
    wege = []
    for a0, (ex, ey) in ((3.9, (12, 18)), (0.2, (192, 70)), (1.7, (110, 162)), (3.3, (10, 110))):
        pts, x, y = [], ex, ey
        for t in range(9):
            f = (t + 1) / 9
            x = ex + (c[0] - ex) * f + r.uniform(-6, 6) * (1 - f)
            y = ey + (c[1] - ey) * f + r.uniform(-6, 6) * (1 - f)
            pts.append((x, y))
        wege.append([(ex, ey)] + pts)
    gassen = []
    for _ in range(7):
        w = r.choice(wege)
        i = r.randrange(3, len(w) - 1)
        x, y = w[i]
        a = r.uniform(0, 2 * math.pi)
        pts = [(x, y)]
        for _ in range(3):
            a += r.uniform(-0.6, 0.6)
            x, y = x + math.cos(a) * 11, y + math.sin(a) * 11
            pts.append((x, y))
        gassen.append(pts)
    haeuser = []
    for w in wege + gassen:
        for (x1, y1), (x2, y2) in zip(w, w[1:]):
            l = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / l, (y2 - y1) / l
            for t in range(0, int(l), 8):
                for sd in (-1, 1):
                    hx, hy = x1 + ux * t - uy * 7 * sd, y1 + uy * t + ux * 7 * sd
                    d = math.hypot(hx - c[0], hy - c[1])
                    if not (14 < hx < 186 and 14 < hy < 156) or r.random() > 1.15 - d / 75:
                        continue
                    if all(math.hypot(hx - a, hy - b) > 7.5 for a, b, _ in haeuser):
                        haeuser.append((hx, hy, math.degrees(math.atan2(uy, ux))))
    return c, wege, gassen, haeuser


def _hoehen():
    return "".join(f'<path class="lg" d="M10 {y} C 60 {y - 16} 130 {y + 20} 190 {y - 2}"/>' for y in (30, 62, 96, 130))


def bild_nb(schritt):
    c, wege, gassen, haeuser = _nachbau_daten()
    s = '<rect class="kast" x="10" y="10" width="180" height="150"/>' + _hoehen()

    def linie(p, cls="road"):
        return f'<polyline class="{cls}" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in p) + '"/>'
    if schritt == 1:
        s += f'<circle class="knf" cx="{c[0]}" cy="{c[1]}" r="5"/>' + T("Mitte", "centre", c[0], c[1] - 10, "k9")
        s += '<rect x="44" y="120" width="112" height="32" rx="3" style="fill:var(--bg)"/>'
        s += T("Gelände, Mitte und", "terrain, centre and", 100, 132, "k9") + T("Zahl der Häuser", "number of houses", 100, 146, "k9")
    if schritt >= 2:
        s += "".join(linie(w) for w in wege)
        s += "".join(linie(g, "road gasse") for g in gassen)
    if schritt >= 3:
        for x, y, a in haeuser:
            s += f'<rect class="fi" x="{x - 3:.1f}" y="{y - 2.2:.1f}" width="6" height="4.4" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>'
            s += f'<rect class="gh" x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>'
    return s


def bild_nb_vergleich():
    c, wege, gassen, haeuser = _nachbau_daten()
    s = T("Original", "original", 52, 22, "k9") + T("Nachbau", "rebuild", 148, 22, "k9")
    s += '<rect class="kast" x="8" y="30" width="88" height="88"/><rect class="kastb" x="104" y="30" width="88" height="88"/>'
    for k in range(4):
        s += f'<line class="road" x1="{8 + 18 + k * 18}" y1="30" x2="{8 + 18 + k * 18}" y2="118"/>'
        s += f'<line class="road" x1="8" y1="{30 + 18 + k * 18}" x2="96" y2="{30 + 18 + k * 18}"/>'
    for i in range(5):
        for j in range(5):
            x, y = 8 + i * 18, 30 + j * 18
            s += f'<rect class="fi" x="{x + 3}" y="{y + 3}" width="5" height="4"/><rect class="fi" x="{x + 10}" y="{y + 3}" width="5" height="4"/><rect class="fi" x="{x + 3}" y="{y + 11}" width="12" height="4"/>'
    s += '<g transform="translate(104 30) scale(0.49) translate(-10 -10)">'
    s += "".join('<polyline class="road" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in w) + '"/>' for w in wege + gassen)
    s += "".join(f'<rect class="fi" x="{x - 3:.1f}" y="{y - 2.2:.1f}" width="6" height="4.4" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>' for x, y, a in haeuser)
    s += "</g>"
    s += T("33 Maße in 6 Gruppen", "33 measures in 6 groups", 100, 140, "k9") + T("Ähnlichkeit 0 bis 1", "similarity 0 to 1", 100, 154, "k9")
    return s


AEHNL = [("Bergdörfer, 332 Dörfer", "Mountain villages, 332", 0.484, 0.682, "knf"),
         ("Kleinstädte, Kern ±300 m, 57", "Small towns, core ±300 m, 57", 0.506, 0.566, "knf"),
         ("Kleinstädte, Ring ±1 km, 10", "Small towns, ring ±1 km, 10", 0.478, 0.454, "knr")]


def bild_aehnlich():
    def X(v):
        return 330 + (v - 0.40) * 1300
    s = f'<circle class="kng" cx="16" cy="18" r="6"/>' + T("typische andere echte Siedlung", "typical other real settlement", 28, 22, "kl", "start")
    s += f'<circle class="knf" cx="330" cy="18" r="6"/>' + T("Nachbau", "rebuild", 342, 22, "kl", "start")
    s += f'<circle class="knr" cx="440" cy="18" r="6"/>' + T("Nachbau, schlechter als typisch", "rebuild, worse than typical", 452, 22, "kl", "start")
    oben = 70
    for k, (d, e, typ, nb, cls) in enumerate(AEHNL):
        y = oben + k * 46
        s += T(d, e, 310, y + 4, "kl", "end")
        s += f'<line class="lg" x1="{X(0.40)}" y1="{y}" x2="{X(0.75)}" y2="{y}"/>'
        s += f'<line class="{"lb" if nb > typ else "lr"}" x1="{X(typ):.1f}" y1="{y}" x2="{X(nb):.1f}" y2="{y}" style="stroke-width:3"/>'
        s += f'<circle class="kng" cx="{X(typ):.1f}" cy="{y}" r="6.5"/><circle class="{cls}" cx="{X(nb):.1f}" cy="{y}" r="6.5"/>'
        s += TZ(typ, 3, X(typ), y - 12, "k9", "middle") + TZ(nb, 3, X(nb), y - 12, "k9", "middle")
        s += TZ(nb - typ, 2, (X(typ) + X(nb)) / 2, y + 18, "k9", "middle", plus=True)
    unten = oben + 2 * 46 + 30
    s += f'<line class="ln" x1="{X(0.40)}" y1="{unten}" x2="{X(0.75)}" y2="{unten}"/>'
    for v in (0.4, 0.5, 0.6, 0.7):
        s += f'<line class="ln" x1="{X(v)}" y1="{unten}" x2="{X(v)}" y2="{unten + 4}"/>' + TZ(v, 1, X(v), unten + 17, "ax", "middle")
    s += T("Ähnlichkeit zum Original; 0,5 = so verschieden wie zwei beliebige echte Orte", "Similarity to the original; 0.5 = as different as two random real places", X(0.575), unten + 36, "kl")
    return s, unten + 44


GRUPPEN = [("Dichte (folgt großenteils aus der Zahl der Häuser)", "Density (follows largely from the number of houses)", 0.28, "stg2", ("+0,28", "+0.28")),
           ("Gebäude, Lage im Gelände, Zentralität", "Buildings, position in the terrain, centrality", 0.125, "st1", ("+0,12 bis +0,13", "+0.12 to +0.13")),
           ("Wege und Netz", "Paths and network", -0.03, "st3", ("−0,03", "−0.03")),
           ("Parzellen", "Parcels", -0.10, "st3", ("−0,10", "−0.10"))]


def bild_gruppen():
    x0, sk = 470, 900
    s = T("Nachbau minus typische andere Stadt, je Maßgruppe (Kern)", "Rebuild minus typical other town, per group of measures (core)", 10, 22, "kt", "start")
    oben = 50
    for k, (d, e, v, cls, (vd, ve)) in enumerate(GRUPPEN):
        y = oben + k * 34
        s += T(d, e, 360, y + 15, "kl", "end")
        x, b = (x0, v * sk) if v >= 0 else (x0 + v * sk, -v * sk)
        s += f'<rect class="{cls}" x="{x:.1f}" y="{y + 3}" width="{b:.1f}" height="16" rx="2"/>'
        s += T(vd, ve, x0 + v * sk + (6 if v >= 0 else -6), y + 16, "wz", "start" if v >= 0 else "end")
    unten = oben + 4 * 34
    s += f'<line class="null" x1="{x0}" y1="{oben - 6}" x2="{x0}" y2="{unten}"/>'
    s += T("0 = wie eine typische andere Stadt", "0 = like a typical other town", x0, unten + 18, "ax")
    return s, unten + 26


# ------------------------------------------------------------------ 10/11 Grenzen und Planung: Symbole
ICO = {
    "personen": '<svg viewBox="0 0 44 44"><rect class="kastb" x="4" y="8" width="20" height="28"/><rect class="fb" x="8" y="13" width="5" height="5"/><rect class="fb" x="15" y="13" width="5" height="5"/><rect class="fb" x="8" y="22" width="5" height="5"/><circle class="kng" cx="34" cy="14" r="4"/><path class="lg" d="M34 18 V30 M28 23 H40 M34 30 L30 38 M34 30 L38 38"/><path class="lr" d="M27 8 L41 40"/></svg>',
    "ursache": '<svg viewBox="0 0 44 44"><circle class="knf" cx="10" cy="30" r="4"/><circle class="knf" cx="34" cy="14" r="4"/><line class="lb" x1="13" y1="28" x2="31" y2="16" stroke-dasharray="3 3"/><text class="kt" x="22" y="40" text-anchor="middle">≠</text></svg>',
    "brief": '<svg viewBox="0 0 44 44"><rect class="kastb" x="6" y="12" width="32" height="22"/><polyline class="lb" points="6,12 22,25 38,12"/></svg>',
    "netz": '<svg viewBox="0 0 44 44"><path class="ln" d="M4 10 H40 M4 14 H40 M14 4 V40 M30 4 V40"/><path class="lb" d="M4 32 H40" style="stroke-width:2.4"/></svg>',
    "uhr": '<svg viewBox="0 0 44 44"><circle class="kastb" cx="22" cy="22" r="16"/><path class="lb" d="M22 12 V22 L29 27"/></svg>',
    "pin": '<svg viewBox="0 0 44 44"><path class="kastb" d="M22 40 C 12 28 9 22 9 17 A13 13 0 0 1 35 17 C 35 22 32 28 22 40 Z"/><circle class="knf" cx="22" cy="17" r="4.5"/></svg>',
    "kern": '<svg viewBox="0 0 44 44"><rect class="kast" x="3" y="3" width="38" height="38" stroke-dasharray="3 3"/><rect class="kastb" x="14" y="14" width="16" height="16"/><rect class="fi" x="18" y="18" width="3" height="3"/><rect class="fi" x="23" y="21" width="3" height="3"/></svg>',
    "fuss": '<svg viewBox="0 0 44 44"><circle class="knf" cx="22" cy="8" r="4"/><polyline class="lb" points="22,13 22,26 15,38" style="stroke-width:2.2"/><polyline class="lb" points="22,26 29,38" style="stroke-width:2.2"/><polyline class="lb" points="12,20 22,16 32,22" style="stroke-width:2.2"/></svg>',
    "laden": H_ICO["laden"],
    "wahl": '<svg viewBox="0 0 44 44"><rect class="kastb" x="8" y="18" width="28" height="20" rx="2"/><line class="lb" x1="16" y1="18" x2="28" y2="18" style="stroke-width:3"/><rect class="r" x="17" y="5" width="10" height="16"/></svg>',
    "rang": '<svg viewBox="0 0 44 44"><rect class="st1" x="6" y="10" width="30" height="6"/><rect class="st2" x="6" y="20" width="22" height="6"/><rect class="st3" x="6" y="30" width="14" height="6"/></svg>',
    "daten": '<svg viewBox="0 0 44 44"><ellipse class="kastb" cx="22" cy="10" rx="14" ry="5"/><path class="lb" d="M8 10 V34 C 8 41 36 41 36 34 V10 M8 22 C 8 29 36 29 36 22"/></svg>',
    "bausteine": '<svg viewBox="0 0 44 44"><rect class="kastb" x="4" y="24" width="16" height="16"/><rect class="kast" x="24" y="24" width="16" height="16" stroke-dasharray="3 2"/><rect class="kast" x="14" y="4" width="16" height="16" stroke-dasharray="3 2"/><path class="lb" d="M32 28 v8 M28 32 h8"/></svg>',
}

# ------------------------------------------------------------------ Seite
rbars_inhalt, rbars_h = bild_rbars()
kontrolle_inhalt, kontrolle_h = bild_kontrolle()
afd_inhalt, afd_h = bild_afd()
tests_inhalt, tests_h = bild_tests()
bev_inhalt, bev_h = bild_bev()
aehnl_inhalt, aehnl_h = bild_aehnlich()


def diag(inhalt, vb, label, breite, cls=""):
    return f'<figure class="tafel diag{" " + cls if cls else ""}">{svg(inhalt, vb, label, breite)}</figure>'


def diag_cap(inhalt, vb, label, breite, td, te, xd, xe):
    return tafel(f'<div class="diag">{svg(inhalt, vb, label, breite)}</div>', td, te, xd, xe)


CSS_EXTRA = r"""
.lay{fill:var(--bg);fill-opacity:.94;stroke:var(--ink2);stroke-width:1;vector-effect:non-scaling-stroke}
.ns{vector-effect:non-scaling-stroke}
.cz1{fill:var(--blue);fill-opacity:.12}.cz2{fill:var(--blue);fill-opacity:.28}.cz3{fill:var(--blue);fill-opacity:.48}.cz4{fill:var(--blue);fill-opacity:.75}
.wl{fill:var(--bg);stroke:var(--blue);stroke-width:1.6;vector-effect:non-scaling-stroke}
.wlf{fill:var(--bg);stroke:var(--blue);stroke-width:2}
.v1{fill:var(--blueSoft)}.v2{fill:var(--blue2)}.v3{fill:var(--soft)}
.gross{font-size:30px;font-weight:300;fill:var(--muted)}
.pg{fill:var(--soft);stroke:var(--ink2);stroke-width:1.3}
.pgb{fill:var(--blueSoft);stroke:none}
.umriss{fill:none;stroke:var(--blue);stroke-width:2.2}
.hohl{fill:var(--bg);stroke:var(--blue);stroke-width:1.8}
.st1{fill:var(--blue)}.st2{fill:var(--blue);fill-opacity:.42}.st3{fill:var(--bg);stroke:var(--blue);stroke-width:1.3}
.stg{fill:var(--grey)}.stg2{fill:var(--grey);fill-opacity:.45;stroke:var(--grey);stroke-width:1}
.road{stroke:var(--ink2);stroke-width:1.5;fill:none;stroke-linecap:round;stroke-linejoin:round}
.road.gasse{stroke-width:1}
.ray{stroke:var(--grey);stroke-width:.6;stroke-opacity:.75}
.bh{fill:var(--soft);stroke:var(--grey);stroke-width:1}
.i1{stroke:var(--blue);stroke-opacity:.18;stroke-width:3.4}.i2{stroke:var(--blue);stroke-opacity:.4;stroke-width:3.4}
.i3{stroke:var(--blue);stroke-opacity:.68;stroke-width:3.4}.i4{stroke:var(--blue);stroke-opacity:1;stroke-width:3.4}
.oe1{fill:var(--blue)}.oe2{fill:var(--blue);fill-opacity:.75}.oe3{fill:var(--blue);fill-opacity:.55}.oe4{fill:var(--blue);fill-opacity:.38}
.oe5{fill:var(--blue);fill-opacity:.22}.oe6{fill:var(--soft);stroke:var(--grey);stroke-width:1;stroke-dasharray:3 2}
.q0{fill:none;stroke:var(--grey);stroke-width:1}.q1{fill:var(--blue2);stroke:var(--blue);stroke-width:1}
.q2{fill:var(--blue)}.q3{fill:none;stroke:var(--grey);stroke-width:1;stroke-dasharray:2 1.5}
.tafel.foto figcaption{margin-top:10px}
h3.unter{margin-top:30px}
.zwei.oben{align-items:start}
.quellen a{overflow-wrap:anywhere}
"""

INHALT = "".join([
    # 1 -------------------------------------------------------------- Worum es geht
    abschnitt("frage", "Worum es geht: alle Kleinstädte eines Landes, gleich gemessen", "What it is about: all small towns of a state, measured alike",
              P("Bei den Bergdörfern haben wir gezeigt, dass man viele Siedlungen aus offenen Daten einheitlich darstellen, messen und nachbauen kann. "
                "Jetzt übertragen wir das auf die Kleinstädte in Thüringen. Für sie gibt es mehr Daten: amtliche Gebäude, Einwohner im 100-Meter-Raster und Wahlergebnisse.",
                "With the mountain villages we showed that many settlements can be drawn, measured and rebuilt in a uniform way from open data. "
                "Now we apply this to the small towns of Thuringia. There are more data for them: official buildings, inhabitants on a 100-metre grid and election results.")
              + P("Unsere Ausgangsfragen: Wie gut erreicht man dort Läden, Ärzte und die nächste größere Stadt? Hängt die Wahl mit dem Raum zusammen, also mit Bebauung, "
                  "Wegenetz und Erreichbarkeit? Und lassen sich die Stadtkerne nachbauen wie die Dörfer? "
                  "Vorbild ist eine Studie von Schneider, Abdulmawla und Donath (2017) zu drei Thüringer Städten mit etwa 10.000 Einwohnern; wir nehmen statt drei "
                  "Städten alle, die einer festen Regel genügen.",
                  "Our starting questions: How easily can people reach shops, doctors and the next larger town? Is voting related to space, that is, to buildings, "
                  "the street network and accessibility? And can the town cores be rebuilt like the villages? "
                  "Our model is a study by Schneider, Abdulmawla and Donath (2017) of three Thuringian towns with about 10,000 inhabitants; instead of three towns "
                  "we take all towns that meet a fixed rule.")
              + diag_cap(bild_fluss(), "0 0 810 262", "Daten, Städte, Messungen", 810,
                         "Von offenen Daten zu vergleichbaren Städten", "From open data to comparable towns",
                         "Alle Daten kommen in dieselbe Form; erst dann wird gemessen und verglichen.",
                         "All data are brought into the same form; only then do we measure and compare.")
              + f'<div class="zwei oben" style="margin-top:22px"><div>'
              + f'<h3 class="unter">{L("Die Auswahl: eine Regel, 57 Städte", "The selection: one rule, 57 towns")}</h3>'
              + P("Gewählt sind alle Gemeinden mit Stadtrecht und 5.000 bis 25.000 Einwohnern. Das sind 61. Vier davon sind Zusammenschlüsse ohne echte Kernstadt: "
                  "Ihr Name ist ein Kunstname, kein Ort heißt so, und ihr größter Ort ist ein Dorf. Sie sind gestrichen.",
                  "We select all municipalities with town status and 5,000 to 25,000 inhabitants. There are 61. Four of them are mergers without a genuine core town: "
                  "their name is an invented one, no place is called that, and their largest place is a village. They are removed.")
              + f'<div class="rows">{regionen_html}</div>'
              + '<div class="zahlen">' + zahl(L("613.312", "613,312"), "Einwohner der 57 Gemeinden", "inhabitants of the 57 municipalities")
              + zahl(L("403.017", "403,017"), "Gebäude in den Ausschnitten", "buildings in the frames") + "</div></div>"
              + bild2("ks_k_wand.webp?v=77ae82f5", None, "Bilderwand der 57 Kleinstädte", "Picture wall of the 57 small towns",
                      "Die Bilderwand der App", "The app's picture wall",
                      "57 Städte nach Planungsregion, innerhalb nach Dichte und Ähnlichkeit. Bildschirmfoto der App; Daten: ALKIS © GDI-Th, © OpenStreetMap-Mitwirkende.",
                      "57 towns by planning region, within each by density and similarity. Screenshot of the app; data: ALKIS © GDI-Th, © OpenStreetMap contributors.")
              + "</div>"),
    # 2 -------------------------------------------------------------- Daten
    abschnitt("daten", "Was zu jeder Stadt gehört", "What belongs to each town",
              P("Jede Stadt bekommt denselben Ausschnitt: 4 × 4 Kilometer um die Mitte, Norden oben. Darin liegen mehrere Ebenen übereinander, wie Folien auf einem "
                "Leuchttisch. Amtliche Daten haben Vorrang. OpenStreetMap, die freie Weltkarte, ergänzt Wege und Einrichtungen.",
                "Every town gets the same frame: 4 × 4 kilometres around the centre, north up. Several layers lie on top of each other, like sheets on a light table. "
                "Official data come first. OpenStreetMap, the free world map, adds paths and amenities.")
              + diag_cap(bild_ebenen(), "0 0 660 380", "Ebenen", 560, "Die Ebenen einer Stadt", "The layers of a town",
                         "Schematisch; in der App lassen sich die Ebenen einzeln zuschalten.", "Schematic; in the app each layer can be switched on separately.")
              + P("Aus 94 Gebäudefunktionen des Katasters machen wir neun Nutzungen, etwa Wohnen, Wohnen und Gewerbe, Handel oder Öffentlich. "
                  "Der Zensus 2022 liefert für jede 100-Meter-Zelle Einwohner, Alter, Leerstand, Miete, Eigentum und Haushaltsgröße.",
                  "From 94 building functions in the cadastre we make nine uses, such as residential, residential and commercial, retail or public. "
                  "The 2022 census gives inhabitants, age, vacancy, rent, ownership and household size for every 100-metre cell.")
              + f'<h3 class="unter">{L("Wahlen: das Wahllokal als Ort", "Elections: the polling station as a place")}</h3>'
              + P("Die Ergebnisse von Landtag, Europa, Bundestag und Kreistag 2024/25 gibt es je Wahlbezirk. Die Grenzen dieser Bezirke sind aber nicht offen verfügbar. "
                  "Deshalb suchen wir den Ort des Wahllokals. Bei der Landtagswahl 2024 gelingt das für 473 von 724 Bezirken mit Urnenwahl; die übrigen liegen meist "
                  "in Ortsteilen außerhalb des Ausschnitts oder tragen nur eine Nummer.",
                  "The 2024/25 results for state parliament, European, Bundestag and district council elections exist per polling district. But the boundaries of these "
                  "districts are not openly available. So we locate the polling station instead. For the 2024 state election this works for 473 of 724 districts with "
                  "in-person voting; the others mostly lie in outlying districts beyond the frame or carry only a number.")
              + diag(bild_wahllokal(), "0 0 770 232", "Wahllokale", 770)
              ),
    # 3 -------------------------------------------------------------- Wahlen seit 2013
    abschnitt("wahlen", "Wahlen seit 2013: gleiche Fläche, ehrliche Lücken", "Elections since 2013: same area, honest gaps",
              P("Um Entwicklungen zu sehen, haben wir neun ältere Wahlen seit 2013 ergänzt, je Gemeinde. Mit den vier Wahlen von 2024/25 sind das 13 Wahlen je Stadt "
                "und 741 Gemeindeergebnisse. Zwei Dinge machen den Vergleich über die Jahre schwierig.",
                "To see change over time we added nine older elections since 2013, per municipality. Together with the four elections of 2024/25 that makes 13 elections "
                "per town and 741 municipal results. Two things make comparison over the years difficult.")
              + '<div class="zwei"><div>'
              + f'<h3 class="unter">{L("1. Städte wachsen durch Eingemeindungen", "1. Towns grow by absorbing neighbours")}</h3>'
              + P("In 38 der 57 Städte hat sich das Gebiet seit 2013 geändert. Damit ein Wert von 2014 nicht nur die damalige Kernstadt zeigt, rechnen wir jede Wahl auf "
                  "das heutige Stadtgebiet um: Wir zählen die Stimmen aller damaligen Gemeinden zusammen, die heute dazugehören, und rechnen erst dann Prozent. "
                  "Kam nur ein Teil einer Gemeinde hinzu, schätzen wir nicht; diese 10 Werte sind gekennzeichnet.",
                  "In 38 of the 57 towns the area has changed since 2013. So that a 2014 value does not show only the former core town, we convert every election to "
                  "today's town area: we add up the votes of all former municipalities that belong to it today, and only then compute percentages. "
                  "Where only part of a municipality joined, we do not estimate; these 10 values are flagged.")
              + "</div>"
              + tafel(svg(bild_gebiet(), "0 0 500 236", "Gebietsreform"), "Rechnen auf heutigem Gebiet", "Computing on today's area",
                      "Schematisch: erst Stimmen addieren, dann Prozent rechnen.", "Schematic: first add up the votes, then compute percentages.")
              + "</div>"
              + '<div class="zwei"><div>'
              + f'<h3 class="unter">{L("2. Die Briefwahl wird oft woanders gezählt", "2. Postal votes are often counted elsewhere")}</h3>'
              + P("In Verbänden kleiner Gemeinden, etwa Verwaltungsgemeinschaften, zählt oft ein gemeinsamer Vorstand die Briefwahl. Das Ergebnis der Gemeinde enthält "
                  "dann nur die Stimmen aus dem Wahllokal, mit deutlich niedrigerer Beteiligung. Das gilt auch noch 2024/25. Wir schätzen die fehlenden Briefstimmen "
                  "nicht, sondern kennzeichnen jeden Wert. In der App sind solche Punkte hohl.",
                  "In associations of small municipalities, such as administrative communities, a joint board often counts the postal votes. The municipal result then "
                  "contains only the votes cast at the polling station, with clearly lower turnout. This is still the case in 2024/25. We do not estimate the missing "
                  "postal votes; we flag every value instead. In the app such points are hollow.")
              + "</div>"
              + tafel(svg(bild_briefwahl_zahlen(), "0 0 420 236", "Briefwahl in Zahlen"),
                      "Wie oft die Briefwahl fehlt", "How often postal votes are missing",
                      "Zusammen mit den abweichenden Gebieten sind 299 der 741 Werte hohl gezeichnet. Ohrdruf: Bundestagswahl 2025.",
                      "Together with the areas that differ, 299 of the 741 values are drawn hollow. Ohrdruf: Bundestag election 2025.")
              + "</div>"),
    # 4 -------------------------------------------------------------- Wegenetz
    abschnitt("netz", "Wegenetz und Läden: wo viel Durchgang ist", "Street network and shops: where through-movement gathers",
              P("Wie bei den Bergdörfern wird das Wegenetz zu einem Graphen: Jedes Stück Weg zwischen zwei Kreuzungen ist ein Segment. Darauf rechnen wir zwei Maße der "
                "Raumsyntax (Space Syntax), einer Methode, die beschreibt, wie eine Straße im ganzen Netz liegt.",
                "As with the mountain villages, the street network becomes a graph: every piece of path between two junctions is a segment. On it we compute two measures "
                "of space syntax, a method that describes how a street sits within the whole network.")
              + diag_cap(bild_choice_integration(), "0 0 800 270", "Choice und Integration", 800,
                         "Zwei Blicke auf dasselbe Netz", "Two views of the same network",
                         "Schematisch, an einem kleinen Gitter gerechnet. In den Städten rechnen wir beide Maße mit Radien von 400 bis 2.000 Metern und ohne Grenze, "
                         "nach Richtungswechseln (winkelbasiert) und nach Metern (metrisch).",
                         "Schematic, computed on a small grid. In the towns we compute both measures with radii from 400 to 2,000 metres and without a limit, "
                         "by changes of direction (angular) and by metres (metric).")
              + f'<h3 class="unter">{L("Erst aufräumen, dann rechnen", "Clean up first, then compute")}</h3>'
              + P("Die Rohdaten von OpenStreetMap bilden jede Fahrbahn, jeden Gehweg und jede Parkplatzgasse einzeln ab. Zwei Fahrbahnen einer Straße zählen dann doppelt, "
                  "ein Kreisverkehr besteht aus Dutzenden Knoten. Seit dem 28.11.2026 rechnen wir deshalb auf einem bereinigten Netz. Im Median schrumpft ein Stadtnetz "
                  "dadurch von etwa 8.300 auf 3.300 Segmente; rund 40 % bleiben übrig.",
                  "The raw OpenStreetMap data map every carriageway, every pavement and every parking aisle separately. The two carriageways of one street then count twice, "
                  "and a roundabout consists of dozens of nodes. Since 28 Nov 2026 we therefore compute on a cleaned network. In the median a town network shrinks "
                  "from about 8,300 to 3,300 segments; around 40 % remain.")
              + '<div class="paar3">'
              + tafel(svg(bild_netz_fahrbahn(), "0 0 260 112", "Fahrbahnen"), "Zwei Fahrbahnen werden eine Linie", "Two carriageways become one line",
                      "Gegenläufige Fahrbahnen derselben Straße ersetzt eine Mittellinie.", "A centre line replaces opposite carriageways of the same street.")
              + tafel(svg(bild_netz_kreisel(), "0 0 260 124", "Kreisverkehr"), "Ein Kreisverkehr wird ein Knoten", "A roundabout becomes one node",
                      "Auch dicht beieinander liegende Kreuzungen werden zusammengefasst.", "Junctions lying very close together are merged too.")
              + tafel(svg(bild_netz_gehsteig(), "0 0 260 112", "Gehsteig"), "Gehsteige entfallen", "Pavements are dropped",
                      "Fußwege, die dicht neben einer Straße herlaufen, gelten als Gehsteig.", "Footpaths that run close alongside a street count as pavements.")
              + "</div>"
              + lehre("Zentralität hängt an der Aufbereitung des Netzes.", "Centrality depends on how the network is prepared.",
                      "Ein Beispiel: Auf dem Rohnetz hing die Choice mit der Wahlbeteiligung zusammen (r = +0,48), auf dem bereinigten Netz kaum noch (+0,15). "
                      "r misst den Zusammenhang zweier Größen zwischen −1 und +1; 0 heißt kein Zusammenhang. Wer Zentralität vergleicht, muss sagen, auf welchem Netz sie gerechnet ist.",
                      "An example: on the raw network, Choice was associated with turnout (r = +0.48); on the cleaned network hardly at all (+0.15). "
                      "r measures the association of two quantities between −1 and +1; 0 means no association. Anyone comparing centrality must say which network it was computed on.")
              + '<div class="zwei oben"><div>'
              + f'<h3 class="unter">{L("Liegen Läden an zentralen Straßen?", "Are shops on central streets?")}</h3>'
              + P("Schneider und Kollegen fanden in ihren drei Städten: Je mehr Durchgang eine Straße hat, desto mehr gewerblich genutzte Gebäude stehen dort. "
                  "Wir haben das für alle 57 Städte nachgeprüft, je Straßensegment. Jedem Segment gehören die Gebäude, die man von ihm aus sieht: Von Punkten alle "
                  "5 Meter gehen 72 Strahlen bis 100 Meter weit, so weit, wie man ein Schild noch erkennt. Dazu kommen Läden und Gaststätten aus OpenStreetMap, zur Probe "
                  "auch aus einer zweiten Quelle (Overture Maps), sowie Einwohner, Miete und Bodenrichtwert.",
                  "Schneider and colleagues found in their three towns: the more through-movement a street has, the more commercially used buildings stand on it. "
                  "We checked this for all 57 towns, per street segment. Each segment owns the buildings that can be seen from it: from points every 5 metres, "
                  "72 rays go out up to 100 metres, about as far as a sign can still be read. Added to this are shops and restaurants from OpenStreetMap, as a check "
                  "also from a second source (Overture Maps), and inhabitants, rent and standard land value.")
              + "</div><div>"
              + f'<h3 class="unter">{L("Die vorab festgelegte Prüfung", "The pre-registered test")}</h3>'
              + P("„Vorab festgelegt“ heißt: Hypothesen, Maße und Schwellen standen fest und wurden veröffentlicht, bevor wir gerechnet haben. So kann man hinterher nicht "
                  "die passendste Auswertung aussuchen. Getestet wurden 54 Zusammenhänge, im Kern (1.000 Meter um die Mitte) und im ganzen Ausschnitt (±2 km).",
                  "“Pre-registered” means: hypotheses, measures and thresholds were fixed and published before we computed anything. That way one cannot pick the most "
                  "convenient analysis afterwards. We tested 54 associations, in the core (1,000 metres around the centre) and in the whole frame (±2 km).")
              + "</div></div>"
              + '<div class="grid">'
              + karte("H1 Handel", "H1 Retail",
                      "Läden: alle 4 Kerntests gestützt, 7 von 8 insgesamt, keiner in der Gegenrichtung, auch mit Overture. H1 scheitert trotzdem, an einem Test für Wohn- und Geschäftshäuser, der in die Gegenrichtung zeigt.",
                      "Shops: all 4 core tests supported, 7 of 8 overall, none in the opposite direction, also with Overture. H1 still fails, because of one test for mixed residential and commercial buildings that points the other way.",
                      H_ICO["laden"], f'<div class="chips">{chip("Läden im Kern: gestützt", "shops in the core: supported", "pos")}{chip("H1 als Ganzes: nicht gestützt", "H1 as a whole: not supported")}</div>')
              + karte("H2 Öffentliche Nutzungen", "H2 Public uses",
                      "Öffentliche Gebäude, Rathaus, Kirche und Kultur liegen eher an zentralen Segmenten. Gescheitert an 4 Tests mit der Integration im ganzen Ausschnitt.",
                      "Public buildings, town hall, church and culture lie on more central segments. Failed because of 4 tests with integration in the whole frame.",
                      H_ICO["oeff"], f'<div class="chips">{chip("nicht gestützt", "not supported")}</div>')
              + karte("H3 Dichte", "H3 Density",
                      "Die Geschosszahl steigt mit der Zentralität. Gestützt, aber mit kleinen Korrelationen.",
                      "The number of storeys rises with centrality. Supported, but with small correlations.",
                      H_ICO["geschoss"], f'<div class="chips">{chip("gestützt", "supported", "pos")}</div>')
              + karte("H4 Maßstab", "H4 Scale",
                      "Der Zusammenhang ist im Kern stärker als im ganzen Ausschnitt. In 4 Choice-Tests war er im ganzen Ausschnitt stärker.",
                      "The association is stronger in the core than in the whole frame. In 4 Choice tests it was stronger in the whole frame.",
                      H_ICO["massstab"], f'<div class="chips">{chip("nicht gestützt", "not supported")}</div>')
              + "</div>"
              + f'<h3 class="unter">{L("Was je Segment zusammenhängt (beschreibend)", "What goes together per segment (descriptive)")}</h3>'
              + P("Über den ganzen Ausschnitt zeigt eine einfache Rechnung, was zentral liegt: die dichteren, höheren und teureren Teile der Städte, mit besserem Nahverkehr "
                  "und mehr Mietwohnungen. Handel und Läden hängen in dieser Rechnung kaum mit der Zentralität zusammen. Vermutlich vor allem, weil das Kataster wenig "
                  "Handel führt und fast alle Segmente keinen haben: Im Median sieht nur etwa jedes zwölfte Segment ein Handelsgebäude. Auch mit den Orten aus Overture "
                  "bleibt der Wert schwach; an der Erfassung in OpenStreetMap liegt es also nicht vor allem.",
                  "Over the whole frame, a simple calculation shows what lies centrally: the denser, taller and more expensive parts of the towns, with better public "
                  "transport and more rented flats. Retail and shops are hardly associated with centrality in this calculation. Probably mainly because the cadastre "
                  "records little retail and almost all segments have none: in the median only about one segment in twelve sees a retail building. With the places from "
                  "Overture, too, the value stays weak; so it is not mainly due to how OpenStreetMap records shops.")
              + diag_cap(rbars_inhalt, f"0 0 800 {rbars_h:.0f}", "Zusammenhänge je Segment", 800,
                         "Zentral liegen Dichte, Höhe und Wert, kaum der Handel", "Density, height and value lie centrally, retail hardly",
                         "Je Kennwert der stärkste von 20 Maßen der Zentralität, nachträglich gewählt und darum nur beschreibend; meist ist es die metrische Integration. "
                         "* Walk Score und metrische Integration messen beide Wege im Netz; der hohe Wert ist zum Teil methodisch.",
                         "For each measure the strongest of 20 centrality measures, chosen afterwards and therefore descriptive only; mostly it is metric integration. "
                         "* Walk Score and metric integration both measure routes in the network; the high value is partly methodological.")),
    # 6 -------------------------------------------------------------- Erreichbarkeit
    abschnitt("erreichbar", "Kurze Wege im Ort, lange Wege hinaus", "Short walks in town, long trips out",
              P("Für jede bewohnte 100-Meter-Zelle messen wir den kürzesten Fußweg zur nächsten Einrichtung jeder Art: Lebensmittel, Bäcker, Schule, Kita, Arzt, Apotheke, "
                "Haltestelle und weitere. Daraus wird ein Walk Score, eine Punktzahl von 0 bis 100 für kurze Wege. Für Bus und Bahn nutzen wir den bundesweiten Fahrplan "
                "an einem Dienstag im November 2026 und vergeben nach einem Schweizer Verfahren Güteklassen von A bis F. Im Ort sind die Wege kurz: Der Walk Score der "
                "Städte liegt zwischen 64 und 88 (Median 80), und im Median wohnen 79 % der Einwohner höchstens 800 Meter vom nächsten Lebensmittelladen.",
                "For every inhabited 100-metre cell we measure the shortest walk to the nearest amenity of each kind: groceries, bakery, school, nursery, doctor, pharmacy, "
                "stop and more. From this we compute a Walk Score, a score from 0 to 100 for short walks. For bus and train we use the nationwide timetable on a Tuesday in "
                "November 2026 and assign quality classes from A to F following a Swiss method. Within town, walks are short: the towns' Walk Score lies between 64 and 88 "
                "(median 80), and in the median 79 % of inhabitants live within 800 metres of the nearest grocery shop.")
              + '<div class="paar2">'
              + tafel(svg(bild_walk(), "0 0 400 236", "Walk Score"), "So zählt der Walk Score", "How the Walk Score counts",
                      "Lebensmittel zählen dreifach, Arzt und Haltestelle anderthalbfach. Je Stadt gemittelt über die Einwohner.",
                      "Groceries count three times, doctor and stop one and a half times. Averaged over the inhabitants of each town.")
              + tafel(svg(bild_oev(), "0 0 400 214", "ÖV-Güteklassen"), "Güteklassen von Bus und Bahn", "Public transport quality classes",
                      "Je Haltestelle zählen die Abfahrten zwischen 6 und 20 Uhr; jede bewohnte Zelle erhält die beste Klasse nach dem Abstand zum Halt.",
                      "Each stop counts its departures between 6 am and 8 pm; each inhabited cell gets the best class by its distance to a stop.")
              + "</div>"
              + diag_cap(bild_wege(), "0 0 780 186", "Reisezeiten und Arbeitsplätze", 780,
                         "Der Weg hinaus ist die Schwachstelle", "The trip out is the weak spot",
                         "Schnellste Verbindungen für Abfahrten zwischen 6 und 8 Uhr, mit Umstiegen und Fußwegen. Die Autozeit ist ein Schätzwert aus der Luftlinie; gegen echte Routen für 15 Städte liegt er im Median beim 0,97-Fachen.",
                         "Fastest connections for departures between 6 and 8 am, with transfers and walks. The car time is an estimate from straight-line distance; against real routes for 15 towns it is 0.97 times as long in the median.")
),
    # 7 -------------------------------------------------------------- Wahl und Raum
    abschnitt("wahlraum", "Hängen Raum und Wahl zusammen?", "Are space and voting related?",
              P("Diese Frage haben wir im November 2026 als Ausgangslage untersucht, auf zwei Ebenen: die Stadt als Ganzes und die Gebiete um die Wahllokale innerhalb der "
                "Städte. Die Studie ist explorativ, also suchend und nicht vorab festgelegt. "
                "Wir vergleichen Rangfolgen: Liegt eine Stadt bei einem Merkmal weit oben, liegt sie dann auch bei der Wahlbeteiligung oder einem Parteianteil weit oben? "
                "Weil wir sehr viele Paare prüfen (2.985 Tests), fallen einige allein durch Zufall auf. Eine Korrektur für Mehrfachtests siebt sie aus. Ausgewertet werden "
                "die 43 bis 45 Städte, deren Ergebnis die Briefwahl enthält.",
                "We examined this question in November 2026 as a starting point, on two levels: the town as a whole, and the areas around the polling stations within "
                "the towns. The study is exploratory, that is, searching and not pre-registered. "
                "We compare rankings: if a town ranks high on a feature, does it also rank high on turnout or on a party's share? Because we check a great many pairs "
                "(2,985 tests), some stand out by chance alone. A correction for multiple testing filters them out. We analyse the 43 to 45 towns whose results include "
                "postal votes.")
              + f'<h3 class="unter">{L("Wahlbeteiligung: Wohnform – und vor allem Arbeitslosigkeit", "Turnout: type of housing – and above all unemployment")}</h3>'
              + P("Die Beteiligung ist höher in Städten mit größeren Haushalten und mehr Wohneigentum, niedriger bei dichter, höherer Bebauung und viel Fernwärme, also mehr "
                  "Geschosswohnungsbau. Am stärksten hängt sie aber mit der Arbeitslosenquote zusammen: Je höher sie ist, desto weniger Menschen wählen. Die Arbeitslosigkeit "
                  "hängt zugleich mit der Wohnform zusammen. Rechnet man sie und das Einkommen heraus, vergleicht man also Städte mit gleicher Arbeitslosigkeit und gleichem "
                  "Einkommen, schrumpfen die Zusammenhänge der Wohnform; keiner bleibt gesichert. Mit 45 Städten ist ein Zusammenhang der Wohnform darüber hinaus weder "
                  "nachzuweisen noch auszuschließen.",
                  "Turnout is higher in towns with larger households and more home ownership, and lower with dense, taller buildings and much district heating, that is, "
                  "more multi-storey housing. But it is most strongly associated with the unemployment rate: the higher it is, the fewer people vote. Unemployment in turn "
                  "goes together with the type of housing. Once it and income are taken out, that is, once towns with the same unemployment and income are compared, "
                  "the associations with housing shrink; none remains established. With 45 towns, an association of housing beyond that can be neither shown nor ruled out.")
              + diag_cap(kontrolle_inhalt, f"0 0 810 {kontrolle_h:.0f}", "Kontrolle", 810,
                         "Was übrig bleibt, wenn man Arbeitslosigkeit und Einkommen herausrechnet", "What remains once unemployment and income are taken out",
                         "Rangkorrelation mit der Wahlbeteiligung, Landtagswahl 2024, 45 Städte. In der dritten Stufe ist keiner der Werte mehr signifikant.",
                         "Rank correlation with turnout, state election 2024, 45 towns. At the third stage none of the values is significant any more.")
              + f'<h3 class="unter">{L("AfD-Anteil: kein räumlicher Zusammenhang gesichert", "AfD share: no spatial association established")}</h3>'
              + P("Für den Anteil der AfD übersteht kein räumliches Merkmal die Korrektur für Mehrfachtests. Robust nach der Regel des Kapitels ist nur der Zusammenhang mit "
                  "der Einkommenshöhe: weniger AfD, wo die Einkünfte je Steuerpflichtigem höher sind. Die stärksten räumlichen Richtungen sind über drei Wahlen stabil, aber "
                  "schwach und nicht gesichert: etwas mehr AfD bei mehr Leerstand, niedrigeren Mieten und längerem Weg zur nächsten Stadt. Die Anteile reichen bei der "
                  "Landtagswahl 2024 von 26 bis 47 %.",
                  "For the AfD share, no spatial feature survives the correction for multiple testing. Robust by the chapter's rule is only the association with income "
                  "level: less AfD where income per taxpayer is higher. The strongest spatial directions are stable across three elections, but weak and not established: "
                  "somewhat more AfD with more vacancy, lower rents and a longer trip to the nearest town. In the 2024 state election the shares range from 26 to 47%.")
              + diag_cap(afd_inhalt, f"0 0 810 {afd_h:.0f}", "AfD-Anteil", 810,
                         "Schwache Richtungen, ein robuster Zusammenhang mit dem Einkommen", "Weak directions, one robust association with income",
                         "Einkommen und Bevölkerungsentwicklung (mit 95-%-Intervall, das null einschließt): Landtagswahl 2024. „Robust“ ist eine eigene, heuristische Regel: "
                         "nach der Korrektur signifikant, in den beiden anderen Wahlen dieselbe Richtung und dieselbe Richtung auch in einer Teilgruppe der Städte.",
                         "Income and population change (with a 95% interval that includes zero): state election 2024. “Robust” is our own heuristic rule: significant "
                         "after correction, the same direction in the two other elections and the same direction in a subgroup of towns.")
              + '<div class="zwei oben" style="margin-top:12px"><div>'
              + P("Innerhalb der Städte geht jede bewohnte Zensus-Zelle an das nächste Wahllokal (44 Gebiete in 8 Städten, Landtag 2024). Das Muster wiederholt sich: "
                  "Rund um zentrale, dichte, gut versorgte Wahllokale mit Mietwohnungen gehen weniger Menschen ins Wahllokal als am Rand mit Eigenheimen; das gilt nur "
                  "für die Urnenwahl. Beim AfD-Anteil erreicht auch hier kein Wert die Schwelle.",
                  "Within the towns, every inhabited census cell is assigned to the nearest polling station (44 areas in 8 towns, state election 2024). The pattern repeats: "
                  "around central, dense, well-served polling stations with rented flats, fewer people vote at the polling station than at the edge with owner-occupied "
                  "homes; this holds only for in-person voting. For the AfD share, no value reaches the threshold here either.")
              + "</div><div>"
              + lehre("Städte, nicht Personen – und Zusammenhang, nicht Ursache.", "Towns, not people – and association, not cause.",
                      "Alle Zusammenhänge gelten für Städte und Gebiete, nicht für einzelne Menschen. Wer daraus auf das Wahlverhalten Einzelner schließt, begeht den "
                      "ökologischen Fehlschluss (Robinson 1950). 43 bis 45 Städte sind zudem eine kleine Stichprobe.",
                      "All associations hold for towns and areas, not for individual people. Drawing conclusions about how individuals vote commits the ecological "
                      "fallacy (Robinson 1950). Moreover, 43 to 45 towns are a small sample.")
              + "</div></div>"),
    # 8 -------------------------------------------------------------- Wandel
    abschnitt("wandel", "Wandel der Gemeinden 2013–2025: ein vorab festgelegter Test", "Municipal change 2013–2025: a pre-registered test",
              P("Der Anteil der AfD ist in Thüringen von 6,2 % bei der Bundestagswahl 2013 auf 38,6 % bei der Bundestagswahl 2025 gestiegen. Wir fragen: War dieser "
                "Anstieg dort stärker, wo sich die Gemeinden in derselben Zeit stärker verändert haben, bei Bevölkerung, Alter, Wirtschaft oder Einrichtungen wie "
                "Bahnhalt, Schule, Arzt und Apotheke?",
                "In Thuringia the AfD share rose from 6.2% in the 2013 Bundestag election to 38.6% in the 2025 Bundestag election. We ask: was this rise stronger where "
                "municipalities changed more over the same period, in population, age, economy or facilities such as a railway stop, school, doctor and pharmacy?")
              + '<div class="zwei oben"><div>'
              + P("Diesmal nicht nur in den 57 Städten, sondern in allen 605 Gemeinden Thüringens. Weil die Briefwahl oft beim Verband gezählt wird, fassen wir Gemeinden "
                  "zu Vergleichsgebieten zusammen, ohne etwas zu schätzen. Fragen, Maße und Schwellen standen vor der Rechnung fest: 156 Tests in vier Teilen.",
                  "This time not only in the 57 towns but in all 605 municipalities of Thuringia. Because postal votes are often counted by the association, we merge "
                  "municipalities into comparison areas, without estimating anything. Questions, measures and thresholds were fixed before the calculation: 156 tests in four parts.")
              + P("Die vier Teile: A vergleicht den Anstieg zwischen zwei Wahlen mit der Veränderung einer Größe in derselben Zeit, B vergleicht jedes Gebiet über zehn "
                  "Wahlen nur mit sich selbst, C prüft Ärzte, Apotheken, Schulen, Bahnhalte und Breitband zwischen 2017/18 und 2022/23, D fragt, was sich nach einer "
                  "Schließung oder Eröffnung ändert; dort waren 13 von 20 Tests nicht schätzbar, weil es zu wenige Ereignisse gibt.",
                  "The four parts: A compares the rise between two elections with the change in a quantity over the same time, B compares each area only with itself "
                  "across ten elections, C checks GPs, pharmacies, schools, railway stops and broadband between 2017/18 and 2022/23, D asks what changes after a closure "
                  "or opening; there, 13 of 20 tests could not be estimated because there are too few events.")
              + "</div>"
              + tafel(svg(tests_inhalt, f"0 0 400 {tests_h:.0f}", "Tests"), "Keiner der 156 Tests ist gesichert", "None of the 156 tests is established",
                      "Der kleinste korrigierte Wert liegt knapp über der Schwelle (q = 0,06). Die Tests hängen untereinander zusammen; der Überschuss bei p < 0,05 ist nur ein Hinweis.",
                      "The smallest corrected value lies just above the threshold (q = 0.06). The tests depend on each other; the excess at p < 0.05 is only a hint.")
              + "</div>"
              + P("Die einzige Richtung, die immer wiederkehrt, betrifft die Bevölkerung: Wo sie schrumpfte, stieg die AfD im Mittel stärker. Ohne die großen, wachsenden "
                  "Zentren ist dieser Unterschied aber deutlich kleiner. Explorative Rechnungen legen nahe, dass das Muster auf langfristigen Unterschieden zwischen Gebieten "
                  "beruht, nicht auf Abweichungen vom eigenen Trend eines Gebiets.",
                  "The only direction that keeps recurring concerns population: where it shrank, the AfD rose more on average. Without the large, growing centres, however, "
                  "this difference is clearly smaller. Exploratory analyses suggest that the pattern rests on long-run differences between areas, not on deviations from "
                  "an area's own trend.", "") 
              + diag_cap(bev_inhalt, f"0 0 810 {bev_h:.0f}", "Bevölkerung", 810,
                         "Eine Richtung, kein Befund", "A direction, not a finding",
                         "Punkte: Schätzwerte, Linien: 95-%-Intervalle. Die Umrechnung in Prozentpunkte je 10 % Verlust ist explorativ, nicht vorab festgelegt. "
                         "„Ober- und Mittelzentren“ sind die größeren Zentralorte.",
                         "Dots: estimates, lines: 95% intervals. The conversion to percentage points per 10% loss is exploratory, not pre-registered. "
                         "“Regional centres” are the higher-order central places.")
              + '<div class="zwei" style="margin-top:20px">'
              + "<div>" + lehre("Ein Nullbefund heißt nicht „kein Zusammenhang“.", "A null result does not mean “no association”.",
                                "Er heißt: Diese Daten zeigen keinen Zusammenhang, der groß genug wäre, um nach der Korrektur über 156 Tests aufzufallen. In Teil A bliebe ein "
                                "Zusammenhang unter etwa 2,5 Prozentpunkten je typischer Veränderung (einer Standardabweichung) oft unentdeckt, schon ohne Korrektur. "
                                "Große Zusammenhänge mit der Bevölkerung sind nicht ausgeschlossen.",
                                "It means: these data show no association large enough to stand out after correcting over 156 tests. In part A, an association below about "
                                "2.5 percentage points per typical change (one standard deviation) would often go undetected, even without correction. Large associations "
                                "with population are not ruled out.")
 + "</div>"
              + bild2("ks_w_karte.webp?v=82b2b51d", "ks_w_karte_en.webp?v=848a32ab", "Karte der Veränderung des AfD-Anteils 2013–2025",
                      "Map of the change in AfD share 2013–2025",
                      "Veränderung je Vergleichsgebiet, Bundestag 2013 → 2025", "Change per comparison area, Bundestag 2013 → 2025",
                      "Gestiegen ist der Anteil in allen 101 Gebieten mit vollständiger Briefwahl, um 13,7 bis 45,9 Prozentpunkte. Rot stärker, blau schwächer als im Land; schraffiert: kein Wert. Keine Testgröße und keine Rangfolge. Wahlen © TLS; Grenzen © BKG (2026) dl-de/by-2-0, verändert.",
                      "The share rose in all 101 areas with complete postal votes, by 13.7 to 45.9 percentage points. Red more, blue less than in the state; hatched: no value. Not a test quantity and not a ranking. Elections © TLS; boundaries © BKG (2026) dl-de/by-2-0, modified.")
              + "</div>"),
    # 9 -------------------------------------------------------------- Nachbau
    abschnitt("nachbau", "Lassen sich die Stadtkerne nachbauen?", "Can the town cores be rebuilt?",
              P("Bei den Bergdörfern baut ein Generator, ein Programm, das Siedlungen wachsen lässt, fast jedes Dorf so nach, dass es seinem Original ähnlicher ist als die "
                "allermeisten anderen Dörfer. Wir haben denselben Generator auf die 57 Stadtkerne angesetzt, im Ausschnitt 600 × 600 Meter. Er zeichnet nichts nach.",
                "For the mountain villages, a generator, a program that lets settlements grow, rebuilds almost every village so that it resembles its original more than "
                "nearly all other villages do. We applied the same generator to the 57 town cores, in a frame of 600 × 600 metres. It traces nothing.")
              + '<div class="film4">'
              + tafel(svg(bild_nb(1), "0 0 200 170", "1"), "1 Eingabe", "1 Input", "Vom Original kennt der Generator nur Gelände, Mitte und Zahl der Häuser.",
                      "From the original, the generator knows only the terrain, the centre and the number of houses.")
              + tafel(svg(bild_nb(2), "0 0 200 170", "2"), "2 Wege wachsen", "2 Paths grow", "Zufahrten vom Rand und Gassen entstehen durch Wachstum.",
                      "Access roads from the edge and lanes arise by growth.")
              + tafel(svg(bild_nb(3), "0 0 200 170", "3"), "3 Häuser und Parzellen", "3 Houses and parcels", "Häuser setzen sich an die Wege, angezogen von der Mitte, jedes mit Parzelle.",
                      "Houses settle along the paths, drawn towards the centre, each with a parcel.")
              + tafel(svg(bild_nb_vergleich(), "0 0 200 170", "4"), "4 Vergleichen", "4 Compare", "Original und Nachbau werden mit denselben Maßen gemessen.",
                      "Original and rebuild are measured with the same measures.")
              + "</div>"
              + P("Eine Suche stellt die 50 Regler des Generators für jede Stadt ein, mit 300 Versuchen. Dann vergleichen wir Original und Nachbau mit 33 Maßen in sechs "
                  "Gruppen: Dichte, Gebäude, Lage im Gelände, Wege und Netz, Zentralität, Parzellen. Die Ähnlichkeit ist so geeicht, dass 0,5 heißt: so verschieden wie zwei "
                  "beliebige echte Kleinstädte.",
                  "A search tunes the generator's 50 controls for each town, with 300 trials. Then we compare original and rebuild with 33 measures in six groups: "
                  "density, buildings, position in the terrain, paths and network, centrality, parcels. Similarity is calibrated so that 0.5 means: as different as two "
                  "random real small towns.")
              + diag_cap(aehnl_inhalt, f"0 0 810 {aehnl_h:.0f}", "Ähnlichkeit", 810,
                         "Bei den Städten trägt das Verfahren weniger weit als bei den Dörfern", "For the towns the method reaches less far than for the villages",
                         "Mittelwerte; jede Gruppe mit eigener Skala aus Paaren echter Orte. Im Ring bis ±1 km (zehn Städte) ist der Nachbau sogar etwas weniger ähnlich als eine typische andere Stadt.",
                         "Means; each group with its own scale from pairs of real places. In the ring up to ±1 km (ten towns) the rebuild is even slightly less similar than a typical other town.")
              + '<div class="zwei" style="margin-top:16px"><div>'
              + P("Die Nachbauten gleichen ihrem Original deutlich messbar mehr als eine typische andere Kleinstadt, in 55 von 57 Städten. Aber der Abstand ist klein, und im "
                  "Median sind 12 der 56 anderen echten Städte dem Original noch ähnlicher. Bei den Dörfern waren es 2. Gut gelingen Gebäude und Lage im Gelände; Wege und "
                  "Parzellen der Städte nicht.",
                  "The rebuilds resemble their original clearly and measurably more than a typical other small town does, in 55 of 57 towns. But the gap is small, and in the "
                  "median 12 of the 56 other real towns are still more similar to the original. For the villages it was 2. Buildings and position in the terrain work well; "
                  "the towns' paths and parcels do not.")
              + P("Woran es liegt: Der Generator kennt gewachsene Gassen, Einzelhäuser und Parzellen am Weg. Geplante Straßenzüge mit Viererkreuzungen, Blockränder, "
                  "Großbauten, Zeilenbauten, Gewerbe und Bahn kennt er nicht. Die Dichte stimmt vor allem, weil die Zahl der Häuser vorgegeben ist.",
                  "The reason: the generator knows grown lanes, detached houses and parcels along the path. It does not know planned streets with four-way junctions, "
                  "perimeter blocks, large buildings, row housing, industry or railways. Density matches mainly because the number of houses is given.")
              + "</div>"
              + bild2("ks_k_nachbau_16068034.webp?v=86eb9b68", None, "Kölleda: Original und Nachbau", "Kölleda: original and rebuild",
                      "Kölleda: der ähnlichste Nachbau", "Kölleda: the most similar rebuild",
                      "Ähnlichkeit 0,63 im Mittel über sechs Varianten, Rang 5. Dichte und Gebäude treffen; die gewachsenen Gassen ersetzen das Netz aus Straßenzügen und Blöcken nicht. Bildschirmfoto der App; ALKIS © GDI-Th, © OpenStreetMap-Mitwirkende, AWS Terrain Tiles.",
                      "Similarity 0.63 as the mean of six variants, rank 5. Density and buildings match; the grown lanes do not replace the original's network of streets and blocks. Screenshot of the app; ALKIS © GDI-Th, © OpenStreetMap contributors, AWS Terrain Tiles.")
              + "</div>"),
    # 10 ------------------------------------------------------------- Grenzen
    abschnitt("grenzen", "Was die Messung nicht kann", "What the measurement cannot do",
              P("Auch die Grenzen gehören zum Ergebnis. Neben den schon genannten (Städte statt Personen, Netz-Aufbereitung, Nachbau nur im Kern) sind das vor allem:", "The limits are part of the result too. Besides those already mentioned (towns instead of people, network preparation, rebuild only in the core), these are the main ones:")
              + '<div class="grid">'
              + karte("Zusammenhang ist keine Ursache", "Association is not cause",
                      "Dass die dichten und teuren Teile zentral liegen, sagt nicht, ob die Zentralität sie hervorbringt oder das Netz der Bebauung gefolgt ist.",
                      "That the dense and expensive parts lie centrally does not say whether centrality produces them or the network followed the buildings.", ICO["ursache"])
              + karte("Briefwahl und Wahlbezirke", "Postal votes and districts",
                      "Viele Gemeindeergebnisse sind nur Urnenwahl; Grenzen der Wahlbezirke gibt es nicht offen, darum bleibt das Wahllokal ein Punkt.",
                      "Many municipal results are in-person votes only; district boundaries are not openly available, so the polling station remains a point.", ICO["brief"])
              + karte("Ab der Mitte, an einem Tag", "From the centre, on one day",
                      "Reisezeiten gelten ab der Stadtmitte, Ortsteile sind schlechter angebunden. Der Fahrplan zeigt einen Dienstag im November, mit seinen Baustellen.",
                      "Travel times start at the town centre; outlying districts are less well connected. The timetable shows one Tuesday in November, with its roadworks.", ICO["uhr"])
              + karte("Offene Daten sind ungleich vollständig", "Open data vary in completeness",
                      "Einrichtungen aus OpenStreetMap sind nicht überall gleich gut erfasst; das Kataster führt viele Läden als Wohnen und Gewerbe.",
                      "Amenities in OpenStreetMap are not recorded equally well everywhere; the cadastre lists many shops as residential and commercial.", ICO["pin"])
              + "</div>"),
    # 11 ------------------------------------------------------------- Planung
    abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?",
              '<div class="grid">'
              + karte("Kurze Wege im Ort, lange Wege hinaus", "Short walks in town, long trips out",
                      "Im Median wohnen 79 % der Einwohner höchstens 800 m vom nächsten Lebensmittelladen. Zur nächsten Stadt ab 30.000 Einwohnern braucht man mit Bus und Bahn aber 73 Minuten, mit dem Auto etwa 28. Die Schwachstelle liegt in der Verbindung zwischen den Städten, weniger im Ort selbst.",
                      "In the median, 79% of the inhabitants live within 800 m of the nearest grocery shop. But reaching the nearest town of 30,000 or more takes 73 minutes by bus and train, about 28 by car. The weak spot lies in the connection between towns rather than within the town.",
                      ICO["fuss"])
              + karte("Läden im Kern folgen den zentralen Straßen", "Shops in the core follow the central streets",
                      "Die vorab festgelegte Prüfung stützt das für die Kerne. Über den ganzen Ausschnitt sagt die Zentralität wenig über den Handel; dort zeigt sie vor allem, wo es dichter, höher und teurer ist. Zentralitätskarten sind so ein Hinweis für den Kern, keine Vorhersage für die ganze Stadt.",
                      "The pre-registered test supports this for the cores. Over the whole frame, centrality says little about retail; there it mainly shows where it is denser, taller and more expensive. Centrality maps are thus a hint for the core, not a prediction for the whole town.",
                      ICO["laden"])
              + karte("Das Netz offenlegen", "Disclose the network",
                      "Zentralitätswerte hängen davon ab, wie das Wegenetz aufbereitet ist. Wer sie in der Planung nutzt, sollte das Netz offenlegen und mit einer zweiten Aufbereitung gegenprüfen.",
                      "Centrality values depend on how the street network is prepared. Anyone using them in planning should disclose the network and cross-check with a second preparation.",
                      ICO["netz"])
              + karte("Wahl und Raum: nichts gesichert", "Voting and space: nothing established",
                      "Kein räumliches Merkmal hängt nach der Korrektur gesichert mit dem AfD-Anteil zusammen, und ein Modell aus sechs vorab gewählten Größen erklärt die Unterschiede zwischen den Städten kaum. Die Beteiligung hängt am stärksten mit der Arbeitslosigkeit zusammen. Mit 43 bis 45 Städten sind schwächere Zusammenhänge aber weder nachzuweisen noch auszuschließen.",
                      "After correction, no spatial feature is reliably associated with the AfD share, and a model of six pre-chosen quantities hardly explains the differences between towns. Turnout is most strongly associated with unemployment. With 43 to 45 towns, however, weaker associations can be neither shown nor ruled out.",
                      ICO["wahl"])
              + karte("Offene Daten machen den Vergleich möglich", "Open data make the comparison possible",
                      "Kataster, Zensus und Wahlen erlauben es, 57 Städte gleich zu messen. Kleinräumig stößt das an Grenzen: Ohne offene Grenzen der Wahlbezirke bleibt das Wahllokal ein Punkt, und wo der Verband die Briefwahl zählt, fehlt sie im Ergebnis der Gemeinde.",
                      "Cadastre, census and election data make it possible to measure 57 towns alike. At a small scale this reaches its limits: without open polling-district boundaries the polling station remains a point, and where the association counts the postal votes, they are missing from the municipal result.",
                      ICO["daten"])
              + karte("Neue Bausteine für Stadtgebiete", "New building blocks for town areas",
                      "Ein Generator für Dörfer trifft Stadtkerne nur zum Teil. Für Stadterweiterungen bräuchte er eigene Bausteine: ein Straßennetz größeren Maßstabs, Zeilenbauten, Gewerbe, Bahn, mehrere Keime und große Flurstücke.",
                      "A generator built for villages captures town cores only in part. For town extensions it would need its own building blocks: a larger-scale street network, row housing, industry, railways, several seeds and large plots.",
                      ICO["bausteine"])
              + "</div>"),
])

QUELLEN = [
    (f'König, R. (2026): <i>Thüringer Kleinstädte. Dokumentation der Siedlungsanalyse</i> ({L("Bericht", "report")}). '
     f'{L("In Zusammenarbeit mit Claude von Anthropic", "In collaboration with Claude by Anthropic")}. Zenodo.', "https://doi.org/10.5281/zenodo.24787587"),
    ('König, R. (2026): <i>Did the AfD grow more in declining places? A pre-registered longitudinal study of Thuringia’s municipalities, 2013–2025</i>. '
     'InfAU Working Paper No. 2026-01. Zenodo.', "https://doi.org/10.5281/zenodo.24949764"),
    ('König, R. (2026): <i>Do shops follow centrality? Testing the movement economy in 57 small towns in Thuringia, Germany</i>. '
     'InfAU Working Paper No. 2026-02. Zenodo.', "https://doi.org/10.5281/zenodo.24949765"),
    (f'König, R. (2026): <i>Small towns of Thuringia. Source code and derived data of the settlement analysis</i> ({L("Software und Daten", "software and data")}). Zenodo.',
     "https://doi.org/10.5281/zenodo.24762656"),
    ('Schneider, S., Abdulmawla, A. &amp; Donath, D. (2017): The Effect of the Street Network on Movement Patterns and Land Use in Small Cities: '
     'A Comparative Study of Three 10k Cities in Thuringia, Germany. <i>Proceedings of the 11th International Space Syntax Symposium</i>, Lisbon, 110.1–110.15.',
     "https://web.archive.org/web/20171207150739/http://11ssslisbon.pt/docs/proceedings/papers/110.pdf"),
    ('Frank, L. D., Sallis, J. F., Saelens, B. E., Leary, L., Cain, K., Conway, T. L. &amp; Hess, P. M. (2010): The Development of a Walkability Index. '
     '<i>British Journal of Sports Medicine</i> 44 (13), 924–933.', "https://doi.org/10.1136/bjsm.2009.058701"),
    ('Walk Score (o. J. / n. d.): Walk Score Methodology.', "https://www.walkscore.com/methodology.shtml"),
    ('Bundesamt für Raumentwicklung ARE (2022): ÖV-Güteklassen – Berechnungsmethodik ARE. Bern.',
     "https://www.are.admin.ch/dam/de/sd-web/AZsFQRE7tiOY/oev-gueteklassen-berechnungsmethodikare.pdf"),
    ('Benjamini, Y. &amp; Hochberg, Y. (1995): Controlling the False Discovery Rate. <i>Journal of the Royal Statistical Society B</i> 57 (1), 289–300.',
     "https://doi.org/10.1111/j.2517-6161.1995.tb02031.x"),
    ('Robinson, W. S. (1950): Ecological Correlations and the Behavior of Individuals. <i>American Sociological Review</i> 15 (3), 351–357.',
     "https://doi.org/10.2307/2087176"),
    (L("Dokumentation der Bergdörfer (Generator, Messung, Suche)", "Documentation of the mountain villages (generator, measurement, search)"),
     "https://entwurfsforschung.de/lab/doku/#bergdoerfer"),
    (L("Daten: ALKIS © GDI-Th (CC BY 4.0); Zensus 2022 (Destatis, dl-de/by-2-0); Wahlen © Thüringer Landesamt für Statistik; © OpenStreetMap-Mitwirkende (ODbL); "
       "Fahrplan gtfs.de/DELFI (CC BY 4.0); Orte © Overture Maps Foundation; BBSR INKAR 2025 (dl-de/by-2-0); Bundesagentur für Arbeit; BORIS-TH © GDI-Th.",
       "Data: ALKIS © GDI-Th (CC BY 4.0); Census 2022 (Destatis, dl-de/by-2-0); elections © Thuringian State Office for Statistics; © OpenStreetMap contributors (ODbL); "
       "timetable gtfs.de/DELFI (CC BY 4.0); places © Overture Maps Foundation; BBSR INKAR 2025 (dl-de/by-2-0); Federal Employment Agency; BORIS-TH © GDI-Th."), None),
]

NAV = [("frage", "Worum es geht", "What it is about"), ("daten", "Daten", "Data"), ("wahlen", "Wahlen seit 2013", "Elections since 2013"),
       ("netz", "Wegenetz und Läden", "Network and shops"), ("erreichbar", "Erreichbarkeit", "Accessibility"),
       ("wahlraum", "Wahl und Raum", "Elections and space"), ("wandel", "Wandel 2013–2025", "Change 2013–2025"), ("nachbau", "Nachbau", "Rebuild"),
       ("grenzen", "Grenzen", "Limits"), ("planung", "Für die Planung", "For planning")]

html = seite(
    doku_id="kleinstaedte",
    titel=("Thüringer Kleinstädte einfach erklärt", "Small towns of Thuringia explained simply"),
    kicker=("Siedlungsanalyse · einfach erklärt", "Settlement analysis · explained simply"),
    lead=("Wir haben alle 57 Thüringer Städte mit 5.000 bis 25.000 Einwohnern nach einer Regel gesammelt und gleich gezeichnet, mit amtlichen Daten zu Gebäuden, "
          "Einwohnern und Wahlen. Dann haben wir gemessen, wie man dort zu Fuß und mit Bus und Bahn vorankommt, ob Raum und Wahl zusammenhängen und ob sich die "
          "Stadtkerne nachbauen lassen.",
          "We collected all 57 Thuringian towns with 5,000 to 25,000 inhabitants by one rule and drew them alike, with official data on buildings, inhabitants and "
          "elections. Then we measured how easily people get around on foot and by bus and train, whether space and voting are related, and whether the town cores "
          "can be rebuilt."),
    beschreibung=("Einfach erklärt, mit Schaubildern: wie die Sammlung der 57 Thüringer Kleinstädte entstand, was wir zu Erreichbarkeit, Zentralität, Wahl und Raum "
                  "und zum Nachbau der Stadtkerne gemessen haben – und was das für die Planung heißt.",
                  "Explained simply, with diagrams: how the collection of 57 Thuringian small towns came about, what we measured on accessibility, centrality, "
                  "elections and space and on rebuilding the town cores – and what this means for planning."),
    knoepfe=[(APP, "Kleinstädte ansehen", "Explore the small towns")],
    nav=NAV,
    inhalt=INHALT,
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

META = {
    "titel": {"de": "Thüringer Kleinstädte einfach erklärt", "en": "Small towns of Thuringia explained simply"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: Auswahl und Daten, Wahlen seit 2013, Wegenetz und Läden, Erreichbarkeit, Wahl und Raum, "
                   "Wandel der Gemeinden, Nachbau der Stadtkerne und was daraus für die Planung folgt.",
             "en": "Explained simply, with diagrams: selection and data, elections since 2013, street network and shops, accessibility, elections and space, "
                   "municipal change, rebuilding the town cores and what follows for planning."},
    "cover": "img/kleinstaedte/ks_k_k_wand.webp?v=4c3227cb",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, META)
