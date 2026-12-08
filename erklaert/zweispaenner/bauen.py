"""Erklärseite „Konzeptstudie Zweispänner einfach erklärt“ (DE/EN) für lab/doku/#zweispaenner.

Eine 4-Zimmer-Familienwohnung im Zweispänner in sechs Varianten, Kennzahl Wohnen : Neben, Grundrisse als Datensatz,
3D-Gebäude und Eingabeplan, Forschungsatlas, Grundrisssammlung (Swiss Dwellings) und KREMLAS-Nachbau – in einfacher Sprache
mit Schaubildern. Quelle der Wahrheit: die Dokumentation lab/doku/#zweispaenner, Grundrisse/METHODE.md und Grundrisse/STAND.md
in Planungsgrundlagen. Das Packverfahren von KREMLAS erklärt die KREMLAS-Seite; hier wird nur darauf verwiesen.

Aufruf: py -3 erklaert/zweispaenner/bauen.py  →  erklaert/zweispaenner/index.html und meta.json
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F401,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/zweispaenner/"

# ------------------------------------------------------------------ eigene Klassen
CSS_EXTRA = r"""
.pl{font-size:13px;fill:var(--ink)}
.plx{font-size:8.5px;fill:var(--ink2)}.plk{font-size:10.5px;fill:var(--ink2)}
.za{fill:var(--blueSoft)}
.zn{fill:url(#zs-schraff)}
.kern{fill:var(--soft)}
.sch{stroke:var(--grey);stroke-width:.8}
.wand{stroke:var(--ink);stroke-width:1.3;fill:none}
.offen{stroke:var(--ink2);stroke-width:1;stroke-dasharray:3 2.5;fill:none}
.aus{stroke:var(--ink);stroke-width:5;fill:none;stroke-linejoin:miter}
.trw{stroke:var(--ink);stroke-width:2.6;fill:none}
.vh{stroke:var(--blue);stroke-width:1.6;fill:none}
.tz{stroke:var(--blue);stroke-width:3.2;stroke-linecap:round}
.mono{font-family:"Geist Mono",ui-monospace,monospace}
.leg{display:flex;flex-wrap:wrap;gap:8px 18px;margin:14px 0 4px;font-size:14.5px;color:var(--ink2);align-items:center}
.leg span{display:inline-flex;align-items:center;gap:7px}
.leg svg{width:26px;height:16px;flex:none}
.vplan svg{max-width:250px;margin:0 auto}
.tafel + p,.tafel + p + p,.diag + p,.diag + p + p{margin-top:16px}
.grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}
.row{grid-template-columns:minmax(0,15em) minmax(0,1fr) 7.5em}
ul.zl{list-style:none;padding:0;margin:14px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 28px}
ul.zl li{border-top:1px solid var(--line);padding:8px 0 0;font-size:15px;color:var(--ink2)}
ul.zl li b{color:var(--ink)}
ul.zl li i{font-style:normal;color:var(--muted);font-size:14px}
@media(max-width:900px){.grid3{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.grid3,ul.zl{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr) 7.5em}}
"""

DEFS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
        '<pattern id="zs-schraff" patternUnits="userSpaceOnUse" width="5" height="5">'
        '<path class="sch" d="M-1 1 L1 -1 M0 5 L5 0 M4 6 L6 4"/></pattern></defs></svg>')


def n(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------ Wohnung A als Schema (Meter; x ab Gebäudeachse, y ab Nordfassade)
# Vereinfacht nach den Plänen der App (zs_plan_v0 … v5): Innenlinien Nord 0,2, Ost 9,4, Süd 12,4; Treppenhaus bis x 2,55 / y 6,15.
def R(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def raum(de, en, k, p, offen=False, lp=None, klein=False):
    return dict(n=(de, en), k=k, p=p, o=offen, lp=lp, sm=klein)


VAR = {
    0: dict(rooms=[
        raum("Kind 1", "Child 1", "A", R(2.55, .2, 5.9, 4.15)),
        raum("Kind 2", "Child 2", "A", R(5.9, .2, 9.4, 4.15)),
        raum("Diele", "Hall", "N", [(2.55, 4.15), (7.3, 4.15), (7.3, 5.3), (4.45, 5.3), (4.45, 8.7), (3.08, 8.7), (3.08, 6.15), (2.55, 6.15)], lp=(3.75, 5.0)),
        raum("Bad", "Bathroom", "N", R(0, 6.15, 3.08, 8.7)),
        raum("WC", "WC", "N", R(4.45, 5.3, 5.9, 7.1), klein=True),
        raum("Abst.", "Store", "N", R(4.45, 7.1, 5.9, 8.7), klein=True),
        raum("Wohnküche", "Living-|kitchen", "A", [(7.3, 4.15), (9.4, 4.15), (9.4, 12.4), (4.45, 12.4), (4.45, 8.7), (5.9, 8.7), (5.9, 5.3), (7.3, 5.3)], lp=(7.1, 10.3)),
        raum("Eltern", "Parents", "A", R(0, 8.7, 4.45, 12.4)),
    ], balkon=R(4.8, 12.6, 8.8, 14.4), extra=[]),
    1: dict(rooms=[
        raum("Küche", "Kitchen", "A", R(7.1, .2, 9.4, 4.15), offen=True),
        raum("Zentralraum", "Central room", "A", [(2.55, 4.15), (9.4, 4.15), (9.4, 7.95), (4.6, 7.95), (4.6, 6.15), (2.55, 6.15)], offen=True, lp=(6.4, 6.0)),
        raum("Eingang", "Entry", "N", R(2.45, 6.15, 4.6, 7.95), offen=True, klein=True),
        raum("Eltern", "Parents", "A", R(2.55, .2, 5.9, 4.15)),
        raum("Vorrat", "Pantry", "N", R(5.9, .2, 7.1, 2.1), klein=True),
        raum("WC", "WC", "N", R(5.9, 2.1, 7.1, 4.15), klein=True),
        raum("Bad", "Bathroom", "N", R(0, 6.15, 2.45, 7.95), klein=True),
        raum("Kind 1", "Child 1", "A", R(0, 7.95, 3.45, 12.4)),
        raum("Kind 2", "Child 2", "A", R(3.45, 7.95, 6.3, 12.4)),
        raum("Wohnen", "Living", "A", R(6.3, 7.95, 9.4, 12.4)),
    ], balkon=R(6.0, 12.6, 9.0, 14.4), extra=[]),
    2: dict(rooms=[
        raum("Kind 1", "Child 1", "A", R(2.55, .2, 5.9, 4.15)),
        raum("Kind 2", "Child 2", "A", R(5.9, .2, 9.4, 4.15)),
        raum("Schlafflur", "Bed hall", "N", R(3.8, 4.15, 7.3, 5.3), klein=True),
        raum("Eltern", "Parents", "A", [(7.3, 4.15), (9.4, 4.15), (9.4, 8.3), (5.9, 8.3), (5.9, 5.3), (7.3, 5.3)], lp=(7.65, 7.0)),
        raum("Bad", "Bathroom", "N", R(3.8, 5.3, 5.9, 8.3)),
        raum("Diele", "Hall", "N", [(2.55, 4.15), (3.8, 4.15), (3.8, 8.3), (2.45, 8.3), (2.45, 6.15), (2.55, 6.15)], klein=True, lp=(3.15, 7.3)),
        raum("HWR", "Utility", "N", R(0, 6.15, 2.45, 7.4), klein=True),
        raum("WC", "WC", "N", R(0, 7.4, 2.45, 8.3), klein=True),
        raum("Wohnband", "Living band", "A", R(0, 8.3, 9.4, 12.4)),
    ], balkon=R(5.2, 12.6, 9.0, 14.4), extra=[("tz", 3.8, 4.35, 3.8, 5.1)]),
    3: dict(rooms=[
        raum("Bad", "Bathroom", "N", R(2.55, .2, 4.5, 3.4)),
        raum("Vorrat", "Pantry", "N", R(4.5, .2, 5.9, 3.4), klein=True),
        raum("Wohnküche", "Living-|kitchen", "A", [(5.9, .2), (9.4, .2), (9.4, 8.0), (7.65, 8.0), (7.65, 6.7), (4.5, 6.7), (4.5, 3.4), (5.9, 3.4)], lp=(7.3, 4.2)),
        raum("Diele", "Hall", "N", [(2.55, 3.4), (4.5, 3.4), (4.5, 6.7), (7.65, 6.7), (7.65, 8.0), (2.45, 8.0), (2.45, 6.15), (2.55, 6.15)], lp=(3.5, 5.0)),
        raum("WC/|HWR", "WC/|utility", "N", R(0, 6.15, 2.45, 8.0), klein=True),
        raum("Eltern", "Parents", "A", R(0, 8.0, 3.5, 12.4)),
        raum("Kind 1", "Child 1", "A", R(3.5, 8.0, 6.45, 12.4)),
        raum("Kind 2", "Child 2", "A", R(6.45, 8.0, 9.4, 12.4)),
    ], balkon=R(9.6, 3.65, 11.4, 7.55), extra=[]),
    4: dict(rooms=[
        raum("Rundlauf", "Loop", "N", [(2.55, 4.15), (7.0, 4.15), (7.0, 5.27), (4.33, 5.27), (4.33, 8.3), (3.15, 8.3), (3.15, 6.15), (2.55, 6.15)], offen=True, lp=(3.7, 4.85), klein=True),
        raum("Wohnküche", "Living-|kitchen", "A", [(7.0, 4.15), (9.4, 4.15), (9.4, 12.4), (4.2, 12.4), (4.2, 8.3), (4.33, 8.3), (4.33, 7.57), (6.7, 7.57), (6.7, 5.27), (7.0, 5.27)], offen=True, lp=(6.8, 10.3)),
        raum("Kind 1", "Child 1", "A", R(2.55, .2, 5.9, 4.15)),
        raum("Kind 2", "Child 2", "A", R(5.9, .2, 9.4, 4.15)),
        raum("WC", "WC", "N", R(4.33, 5.27, 6.7, 6.38), klein=True),
        raum("Abst.", "Store", "N", R(4.33, 6.38, 6.7, 7.57), klein=True),
        raum("Bad", "Bathroom", "N", R(0, 6.15, 3.15, 8.3)),
        raum("Eltern", "Parents", "A", R(0, 8.3, 4.2, 12.4)),
    ], balkon=R(4.8, 12.6, 8.8, 14.4), extra=[("tz", 5.9, 1.2, 5.9, 3.0), ("tz", 4.2, 9.0, 4.2, 10.8)]),
    5: dict(rooms=[
        raum("Kind 1", "Child 1", "A", R(2.55, .2, 5.9, 3.86), offen=True),
        raum("Kind 2", "Child 2", "A", R(5.9, .2, 9.4, 3.86), offen=True),
        raum("Kochen", "Cooking", "A", R(6.44, 3.86, 9.4, 8.46), offen=True, lp=(7.95, 6.3)),
        raum("Diele", "Hall", "N", [(2.55, 3.86), (6.44, 3.86), (6.44, 5.49), (3.66, 5.49), (3.66, 8.46), (0, 8.46), (0, 6.15), (2.55, 6.15)], offen=True, lp=(1.9, 7.4)),
        raum("Eltern", "Parents", "A", [(0, 8.46), (3.66, 8.46), (3.66, 8.9), (5.15, 8.9), (5.15, 12.4), (0, 12.4)], offen=True, lp=(2.5, 10.7)),
        raum("Wohnen", "Living", "A", [(6.44, 8.46), (9.4, 8.46), (9.4, 12.4), (5.15, 12.4), (5.15, 8.9), (6.44, 8.9)], offen=True, lp=(7.3, 10.7)),
        raum("Bad", "Bathroom", "N", R(3.66, 5.49, 6.44, 7.4), klein=True),
        raum("WC", "WC", "N", R(3.66, 7.4, 5.1, 8.9), klein=True),
        raum("HWR", "Util.", "N", R(5.1, 7.4, 6.44, 8.9), klein=True),
    ], balkon=R(4.8, 12.6, 8.8, 14.4), extra=[("vh", 2.7, 3.86, 9.3, 3.86), ("vh", 0.1, 8.46, 3.6, 8.46)]),
}

S = 20  # Einheiten je Meter im Schema


def pts(p, s=S):
    return " ".join(f"{n(x * s)},{n(y * s)}" for x, y in p)


def welle(x1, y1, x2, y2, s=S):
    """Vorhang als Wellenlinie."""
    l = math.hypot(x2 - x1, y2 - y1) * s
    k = max(2, int(l / 7))
    out = []
    for i in range(k * 2 + 1):
        t = i / (k * 2)
        x, y = (x1 + (x2 - x1) * t) * s, (y1 + (y2 - y1) * t) * s
        d = 0 if i in (0, k * 2) else (2.2 if i % 2 else -2.2)
        out.append(f"{x:.1f},{y + d:.1f}" if y1 == y2 else f"{x + d:.1f},{y:.1f}")
    return f'<polyline class="vh" points="{" ".join(out)}"/>'



def tb(txt, fs):
    """Geschätzte Textbreite in Planeinheiten (Geist): Großbuchstaben und Ziffern breiter, i, l, Punkt, Strich schmal."""
    return sum(.66 * fs if c.isupper() or c.isdigit() else .3 * fs if c in " .-/il" else .58 * fs for c in txt)


def beschriftung(namen, x, y, w, h, klein):
    """Raumname je Sprache so setzen, dass er die Wände nicht berührt: einzeilig, sonst zweizeilig an „-“ oder „/“,
    sonst hochkant (schmale, hohe Kammer), sonst kleiner."""
    aus = ""
    xs_ = n(x)
    for txt, lang in zip(namen, ("de", "en")):
        cls = "plk" if klein else "pl"
        fs = 10.5 if klein else 13                       # Schriftgröße in Planeinheiten (CSS .plk / .pl)
        frei = w - 10
        def t(inhalt, c=cls, extra=""):
            return f'<text class="{c}" x="{xs_}" y="{n(y + 3.5)}" text-anchor="middle" {extra} lang="{lang}">{inhalt}</text>'
        if "|" in txt:                                   # Umbruch von Hand: immer zweizeilig
            a_, b_ = txt.split("|", 1)
            aus += (f'<text class="{cls}" x="{xs_}" y="{n(y - 2.5)}" text-anchor="middle" lang="{lang}">{a_}'
                    f'<tspan x="{xs_}" dy="{12 if not klein else 10}">{b_}</tspan></text>')
            continue
        if tb(txt, fs) <= frei:
            aus += t(txt); continue
        teil = next((ch for ch in "-/" if ch in txt), None)
        if teil and h >= 34:
            a_, b_ = txt.split(teil, 1)
            a_ += teil
            if max(tb(a_, fs), tb(b_, fs)) <= frei:
                aus += (f'<text class="{cls}" x="{xs_}" y="{n(y - 2.5)}" text-anchor="middle" lang="{lang}">{a_}'
                        f'<tspan x="{xs_}" dy="{12 if not klein else 10}">{b_}</tspan></text>')
                continue
        if not klein and tb(txt, 10.5) <= frei:          # großer Raum: erst kleiner, dann hochkant
            aus += t(txt, "plk"); continue
        if h > w and tb(txt, 10.5) <= h - 4:
            x0 = n(x + 3.5); y0 = n(y)
            aus += f'<text class="plk" x="{x0}" y="{y0}" text-anchor="middle" transform="rotate(-90 {x0} {y0})" lang="{lang}">{txt}</text>'
            continue
        aus += t(txt, "plk" if tb(txt, 10.5) <= frei else "plx")
    return aus

def plan(v, labels=True):
    d = VAR[v]
    s = '<rect class="kern" x="0" y="4" width="51" height="119"/>'
    # Treppe und Aufzug angedeutet
    s += "".join(f'<line class="lg" x1="6" y1="{y}" x2="24" y2="{y}"/>' for y in range(30, 82, 5))
    s += '<rect class="lg" x="30" y="28" width="16" height="22"/><path class="lg" d="M30 28 L46 50 M46 28 L30 50"/>'
    for r in d["rooms"]:
        s += f'<polygon class="{"za" if r["k"] == "A" else "zn"}" points="{pts(r["p"])}"/>'
    for r in d["rooms"]:
        if r["o"]:
            s += f'<polygon class="offen" points="{pts(r["p"])}"/>'
    for r in d["rooms"]:
        if not r["o"]:
            s += f'<polygon class="wand" points="{pts(r["p"])}"/>'
    bx1, by1 = d["balkon"][0]
    bx2, by2 = d["balkon"][2]
    s += f'<rect class="ld" x="{n(bx1 * S)}" y="{n(by1 * S)}" width="{n((bx2 - bx1) * S)}" height="{n((by2 - by1) * S)}"/>'
    s += f'<path class="trw" d="M0 123 V248 M0 123 H51 V4"/><path class="aus" d="M51 4 H188 V248 H0"/>'
    for e in d["extra"]:
        if e[0] == "tz":
            s += f'<line class="tz" x1="{n(e[1] * S)}" y1="{n(e[2] * S)}" x2="{n(e[3] * S)}" y2="{n(e[4] * S)}"/>'
        else:
            s += welle(*e[1:])
    if labels:
        s += T("Treppe", "Stairs", 25.5, 100, "plk")
        for r in d["rooms"]:
            if r["lp"]:
                cx, cy = r["lp"]
            else:
                xs, ys = [p[0] for p in r["p"]], [p[1] for p in r["p"]]
                cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            xs, ys = [p[0] for p in r["p"]], [p[1] for p in r["p"]]
            w, h = (max(xs) - min(xs)) * S, (max(ys) - min(ys)) * S
            s += beschriftung(r["n"], cx * S, cy * S, w, h, r["sm"])
        bxm, bym = (bx1 + bx2) / 2 * S, (by1 + by2) / 2 * S + 3
        s += T("Balkon", "Balcony", n(bxm), n(bym), "plk")
    return s


def plan_svg(v, labels=True, label=""):
    """Alle Varianten im selben Maßstab; die Nordzone braucht rechts Platz für den Balkon am Giebel."""
    inhalt = plan(v, labels) if v == 3 else f'<g transform="translate(20 0)">{plan(v, labels)}</g>'
    return svg(inhalt, "-8 -6 246 302", label)


VNAME = {0: ("Grundvariante", "Basic variant"), 1: ("1 · Zentralraum", "1 · Central room"), 2: ("2 · Wohnen | Schlafen", "2 · Living | sleeping"),
         3: ("3 · Nordzone", "3 · North zone"), 4: ("4 · Rundlauf", "4 · Loop"), 5: ("5 · Raumzonen", "5 · Spatial zones")}
# Flächenvergleich der Dokumentation (k3 · Flächenvergleich): Aufenthalt, Neben, Wohnen : Neben, Anteil, Wohnfläche
FL = {0: (67.07, 21.67, "3,1", 76, "90,54"), 1: (77.74, 11.33, "6,9", 87, "90,42"), 2: (69.31, 19.47, "3,6", 78, "90,49"),
      3: (62.90, 25.67, "2,5", 71, "90,37"), 4: (70.97, 18.11, "3,9", 80, "90,88"), 5: (67.36, 23.59, "2,9", 74, "92,75")}


def de_zahl(x, nk=2):
    s = f"{x:,.{nk}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def en_zahl(x, nk=2):
    return f"{x:,.{nk}f}"


# ------------------------------------------------------------------ 1 Aufgabe: der Zweispänner
def bild_zweispaenner():
    k = 14
    ox, oy = 46, 40
    W, H = 19.2 * k, 12.6 * k
    s = ""
    # Wohnung B (gespiegelt, grau gestrichelt) und A (blau)
    s += f'<path class="lg" d="M{ox} {oy} H{ox + W / 2 - 2.55 * k:.1f} V{oy + 6.15 * k:.1f} H{ox + W / 2:.1f} V{oy + H:.1f} H{ox} Z" style="stroke-dasharray:4 3"/>'
    s += f'<path class="r" d="M{ox + W / 2 + 2.55 * k:.1f} {oy} H{ox + W} V{oy + H} H{ox + W / 2:.1f} V{oy + 6.15 * k:.1f} H{ox + W / 2 + 2.55 * k:.1f} Z"/>'
    s += f'<rect class="kern" x="{ox + W / 2 - 2.55 * k:.1f}" y="{oy}" width="{5.1 * k:.1f}" height="{6.15 * k:.1f}"/>'
    s += f'<rect class="wa" x="{ox}" y="{oy}" width="{W:.1f}" height="{H:.1f}" style="stroke-width:2.4"/>'
    cx = ox + W / 2
    s += f'<line class="ln" x1="{cx:.1f}" y1="{oy - 14}" x2="{cx:.1f}" y2="{oy + 18}" style="stroke-dasharray:8 3 2 3"/>'
    s += f'<line class="ln" x1="{cx:.1f}" y1="{oy + 62}" x2="{cx:.1f}" y2="{oy + H + 14}" style="stroke-dasharray:8 3 2 3"/>'
    s += T("Treppenhaus", "Staircase", cx, oy + 36, "k9") + T("mit Aufzug", "with lift", cx, oy + 48, "k9")
    s += T("Wohnung A", "Flat A", cx + 4.9 * k, oy + 8.6 * k, "kt") + T("wird entworfen", "is designed", cx + 4.9 * k, oy + 8.6 * k + 15, "kl")
    s += T("Wohnung B", "Flat B", cx - 4.9 * k, oy + 8.6 * k, "kt") + T("gespiegelt", "mirrored", cx - 4.9 * k, oy + 8.6 * k + 15, "kl")
    s += f'<path class="ar" d="M{cx + 50} {oy + H - 18} Q{cx} {oy + H + 8} {cx - 50} {oy + H - 18}" marker-end="url(#spitze)"/>'
    # Maße
    s += f'<line class="lg" x1="{ox}" y1="{oy - 22}" x2="{ox + W}" y2="{oy - 22}"/>' + T("19,20 m", "19.20 m", cx + 70, oy - 27, "kl")
    s += f'<line class="lg" x1="{ox + W + 18}" y1="{oy}" x2="{ox + W + 18}" y2="{oy + H}"/>'
    s += T("12,60 m", "12.60 m", ox + W + 24, oy + H / 2 + 4, "kl", "start")
    s += T("Achse", "Axis", cx, oy + H + 28, "k9")
    # Nordpfeil
    s += f'<path class="fi" d="M{ox - 28} {oy + 26} l6 -18 l6 18 l-6 -5 z"/>' + f'<text class="kt" x="{ox - 22}" y="{oy + 42}" text-anchor="middle">N</text>'
    return s






# ------------------------------------------------------------------ 3 Kennzahl Wohnen : Neben
def bild_verhaeltnis():
    x0, sk, zh = 196, 4.6, 34
    s = T("Aufenthaltsräume", "Habitable rooms", x0, 16, "kl", "start")
    s += f'<rect class="za" x="{x0 + 112}" y="7" width="16" height="11"/>'
    s += T("Nebenräume", "Ancillary rooms", x0 + 150, 16, "kl", "start")
    s += f'<rect class="zn" x="{x0 + 232}" y="7" width="16" height="11"/><rect class="lg" x="{x0 + 232}" y="7" width="16" height="11"/>'
    s += T("Wohnen : Neben", "Living : ancillary", 690, 16, "kl", "end")
    for i in range(6):
        a, b, r, ant, wf = FL[i]
        y = 34 + i * zh
        hl = i in (1, 3)
        s += T(VNAME[i][0], VNAME[i][1], x0 - 12, y + 15, "kt" if hl else "kl", "end")
        s += f'<rect class="za" x="{x0}" y="{y}" width="{a * sk:.1f}" height="20"/>'
        s += f'<rect class="zn" x="{x0 + a * sk:.1f}" y="{y}" width="{b * sk:.1f}" height="20"/><rect class="lg" x="{x0 + a * sk:.1f}" y="{y}" width="{b * sk:.1f}" height="20"/>'
        s += f'<text class="wz" x="{x0 + 6}" y="{y + 14.5}" lang="de">{de_zahl(a)} m²</text><text class="wz" x="{x0 + 6}" y="{y + 14.5}" lang="en">{en_zahl(a)} m²</text>'
        s += T(f"{r} : 1", f"{r.replace(',', '.')} : 1", 690, y + 15, "kt" if hl else "wz", "end")
    s += T("Fläche in m², ohne Balkon", "Area in m², without balcony", x0, 34 + 6 * zh + 10, "ax", "start")
    return s




# ------------------------------------------------------------------ 4 Offenheit hat einen Preis
def bild_skala():
    s = '<line class="ln" x1="40" y1="70" x2="660" y2="70"/>'
    s += '<line class="ar" x1="560" y1="70" x2="656" y2="70" marker-end="url(#spitze)"/><line class="ar" x1="140" y1="70" x2="44" y2="70" marker-end="url(#spitze)"/>'
    s += T("baulich festgelegt", "fixed by construction", 40, 98, "kt", "start") + T("offen, wenig festgelegt", "open, little fixed", 660, 98, "kt", "end")
    for x, v, de1, en1, de2, en2 in [
        (130, 0, "abgeschlossene Zimmer:", "closed rooms:", "starr, doch vielseitig nutzbar", "rigid, yet usable in many ways"),
        (350, 4, "Zimmer bleiben,", "rooms remain,", "Schiebetüren öffnen sie", "sliding doors open them up"),
        (570, 5, "ein Raum ohne Zimmer:", "one space, no rooms:", "kein Schallschutz, wenig Rückzug", "no sound insulation, little privacy")]:
        s += f'<g transform="translate({x - 26} {-2}) scale(0.26)">{plan(v, False)}</g>'
        s += f'<circle class="knf" cx="{x}" cy="70" r="5"/>'
        s += T(VNAME[v][0], VNAME[v][1], x, 124, "kt") + T(de1, en1, x, 141, "kl") + T(de2, en2, x, 156, "kl")
    return s


# ------------------------------------------------------------------ 5 Grundrisse als Programm
def bild_datensatz():
    s = '<rect class="kastb" x="6" y="20" width="210" height="232" rx="10"/>'
    s += T("Ein Datensatz je Variante", "One data set per variant", 20, 44, "kt", "start")
    s += T("Koordinaten in Zentimetern", "coordinates in centimetres", 20, 61, "kl", "start")
    for i, (a, b) in enumerate([("Wände", "walls"), ("Fenster", "windows"), ("Türen", "doors"), ("Räume mit Namen", "rooms with names"),
                                ("Möbel aus Bausteinen", "furniture from building blocks"), ("Balkon", "balcony"), ("Texte: Qualitäten, Hinweise", "texts: qualities, notes")]):
        y = 88 + i * 22
        s += f'<rect class="b2" x="20" y="{y - 9}" width="8" height="8" rx="2"/>' + T(a, b, 36, y, "kl", "start")
    aus = [("Möblierter Grundriss", "Furnished floor plan", "mit Maßketten", "with dimension chains"),
           ("Flächen nach WoFlV", "Areas (WoFlV)", "und Wohnen : Neben", "and living : ancillary"),
           ("Wohnung B", "Flat B", "gespiegelt, nicht gezeichnet", "mirrored, not drawn"),
           ("3D-Gebäude", "3D building", "sechs Geschosse", "six storeys"),
           ("Ansichten und Schnitte", "Elevations and sections", "aus denselben Öffnungen", "from the same openings"),
           ("Eingabeplan 1:100", "Submission drawing 1:100", "ein Blatt 1680 × 841 mm", "one sheet 1680 × 841 mm")]
    for i, (a, b, c, d) in enumerate(aus):
        y = 14 + i * 42
        s += f'<path class="ar" d="M220 136 C260 136 262 {y + 20} 300 {y + 20}" marker-end="url(#spitze)"/>'
        s += f'<rect class="kast" x="304" y="{y}" width="230" height="38" rx="8"/>'
        s += T(a, b, 316, y + 16, "kt", "start") + T(c, d, 316, y + 31, "kl", "start")
    return s




# ------------------------------------------------------------------ 6 Im Dialog
def bild_kreis():
    kaesten = [(10, "1", "Kommentar setzen", "Place a comment", "an die Stelle im Plan", "at the spot in the plan"),
               (240, "2", "Claude setzt um", "Claude implements", "ändert die Koordinaten", "changes the coordinates"),
               (470, "3", "Erledigt", "Done", "mit kurzer Antwort", "with a short reply")]
    s = ""
    for x, nr, a, b, c, d in kaesten:
        s += f'<rect class="kast" x="{x}" y="14" width="200" height="66" rx="10"/>'
        s += f'<text class="kt mono" x="{x + 14}" y="40" style="fill:var(--blue)">{nr}</text>'
        s += T(a, b, x + 34, 40, "kt", "start") + T(c, d, x + 34, 60, "kl", "start")
    s += '<line class="ar" x1="212" y1="47" x2="236" y2="47" marker-end="url(#spitze)"/><line class="ar" x1="442" y1="47" x2="466" y2="47" marker-end="url(#spitze)"/>'
    s += '<path class="ar" d="M570 82 C570 112 110 112 110 86" marker-end="url(#spitze)"/>'
    s += T("nächster Kommentar – 25 Versionen in einer Woche", "next comment – 25 versions in one week", 340, 124, "kl")
    return s


# ------------------------------------------------------------------ 7 Vom Grundriss zum Haus
def bild_stapel():
    k = 9
    y0 = 196
    bx, bw = 270, 200
    def Y(h):
        return y0 - h * k
    s = f'<rect class="soft" x="{bx}" y="{Y(-1.5):.1f}" width="{bw}" height="{(3.2) * k:.1f}"/>'
    s += T("Kellergeschoss (Grundriss folgt)", "basement (plan to follow)", bx + bw / 2 + 30, Y(-1.5) + 18, "k9")
    s += f'<line class="ln" x1="{bx - 120}" y1="{Y(-1.5):.1f}" x2="{bx + bw + 30}" y2="{Y(-1.5):.1f}" style="stroke-width:1.6"/>'
    for i in range(6):
        h = i * 2.95
        cls = "r" if i == 0 else "kast"
        s += f'<rect class="{cls}" x="{bx + 64}" y="{Y(h + 2.95):.1f}" width="{bw - 64}" height="{2.95 * k:.1f}"/>'
        nm_de = ["EG", "1. OG", "2. OG", "3. OG", "4. OG", "5. OG"][i]
        nm_en = ["GF", "1st fl.", "2nd fl.", "3rd fl.", "4th fl.", "5th fl."][i]
        s += T(f"{nm_de} · {VNAME[i][0].split(' · ')[-1]}", f"{nm_en} · {VNAME[i][1].split(' · ')[-1]}", bx + bw + 12, Y(h + 1.2) + 4, "kl", "start")
    # Treppe (Zickzack über halbe Geschosse) und Aufzug
    p = []
    for j in range(0, 13):
        h = -1.475 + j * 1.475
        p.append(f"{bx + (6 if j % 2 == 0 else 34)},{Y(h):.1f}")
    s += f'<rect class="kast" x="{bx}" y="{Y(17.7):.1f}" width="40" height="{(17.7 + 1.5) * k:.1f}"/>'
    s += f'<polyline class="ln" points="{" ".join(p)}"/>'
    s += f'<rect class="kastb" x="{bx + 44}" y="{Y(17.7):.1f}" width="18" height="{(17.7 + 1.475) * k:.1f}"/>'
    for i in range(6):
        s += f'<rect class="fb" x="{bx + 48}" y="{Y(i * 2.95) - 3:.1f}" width="10" height="4"/>'
    s += f'<rect class="fb" x="{bx + 48}" y="{Y(-1.475) - 3:.1f}" width="10" height="4"/>'
    s += f'<rect class="wa" x="{bx}" y="{Y(17.7):.1f}" width="{bw}" height="{17.7 * k:.1f}" style="stroke-width:1.8"/>'
    # Eingang
    s += f'<line class="ar" x1="{bx - 60}" y1="{Y(-1.475) - 6:.1f}" x2="{bx - 4}" y2="{Y(-1.475) - 6:.1f}" marker-end="url(#spitze)"/>'
    s += T("Eingang auf Podestebene −1,475 m", "entrance at landing level −1.475 m", bx - 64, Y(-1.475) - 2, "kl", "end")
    s += T("Gelände −1,50 m", "ground −1.50 m", bx - 64, Y(-1.5) + 16, "kl", "end")
    s += T("Hochparterre ±0,00", "raised ground floor ±0.00", bx - 14, Y(0) + 4 - 18, "kl", "end")
    s += T("Aufzug hält auch am Eingang", "lift also stops at the entrance", bx + 53, Y(17.7) - 8, "k9")
    s += f'<line class="lg" x1="{bx - 10}" y1="{Y(5.9):.1f}" x2="{bx - 10}" y2="{Y(8.85):.1f}"/>'
    s += T("2,95 m", "2.95 m", bx - 16, Y(7.4) + 4, "kl", "end")
    return s


# ------------------------------------------------------------------ 8 Forschungsatlas
def bild_begriff(i):
    s = '<rect class="ln" x="10" y="10" width="140" height="84"/>'
    if i == 0:   # Offenheit: Blick und Weg gehen durch
        s += '<line class="ln" x1="80" y1="10" x2="80" y2="36"/><line class="ln" x1="80" y1="70" x2="80" y2="94"/>'
        s += '<line class="ar" x1="22" y1="52" x2="136" y2="52" marker-end="url(#spitze)"/>'
    elif i == 1:  # Polyvalenz: ein Raum, mehrere Nutzungen
        s += '<rect class="bsoft" x="50" y="26" width="60" height="52"/><rect class="lb" x="50" y="26" width="60" height="52"/>'
        s += T("schlafen", "sleep", 80, 44, "k9") + T("arbeiten", "work", 80, 58, "k9") + T("spielen", "play", 80, 72, "k9")
    elif i == 2:  # Transformierbarkeit: Schiebewand
        s += '<line class="tz" x1="80" y1="12" x2="80" y2="46"/><line class="ld" x1="80" y1="46" x2="80" y2="92"/>'
        s += '<line class="ar" x1="92" y1="70" x2="92" y2="40" marker-end="url(#spitze)"/>'
        s += T("heute", "today", 45, 56, "k9") + T("morgen", "tomorrow", 118, 56, "k9")
    else:        # Anpassbarkeit: Tragwerk bleibt, Ausbau wechselt
        for x in (10, 80, 150):
            s += f'<rect class="fi" x="{x - 3}" y="10" width="6" height="84"/>'
        s += '<line class="ln" x1="80" y1="44" x2="150" y2="44"/><line class="ln" x1="115" y1="44" x2="115" y2="94"/>'
        s += '<line class="ld" x1="10" y1="60" x2="80" y2="60"/>'
        s += T("vorher", "before", 45, 40, "k9") + T("später", "later", 115, 32, "k9")
    return s


EPOCHEN = [(1850, 1900, "Bürgerliche Wohnung, Mietshaus", "Bourgeois flat, tenement"),
           (1900, 1930, "Fließender Raum, Raumplan", "Flowing space, Raumplan"),
           (1920, 1935, "Veränderbarkeit, Kollektiv", "Changeability, collective"),
           (1945, 1970, "Nachkriegsstandard", "Post-war standard"),
           (1960, 2000, "Polyvalenz, Open Building", "Polyvalence, open building"),
           (2000, 2021, "Raumlandschaften", "Spatial landscapes")]
REFS = [(1, 1859), (2, 1890), (3, 1910), (4, 1924), (5, 1927), (6, 1927), (7, 1930), (8, 1930), (9, 1952), (10, 1961),
        (11, 1971), (12, 1977), (13, 2000), (14, 2003), (15, 2004), (16, 2005), (17, 2011), (18, 2015), (19, 2017), (20, 2021)]


def bild_epochen():
    x0, sk = 30, 3.7
    def X(j):
        return x0 + (j - 1850) * sk
    s = ""
    for i, (a, b, de, en) in enumerate(EPOCHEN):
        y = 10 + i * 26
        s += f'<rect class="bsoft" x="{X(a):.1f}" y="{y}" width="{(b - a) * sk:.1f}" height="20" rx="4"/>'
        s += f'<rect class="lb" x="{X(a):.1f}" y="{y}" width="{(b - a) * sk:.1f}" height="20" rx="4" style="stroke-width:1"/>'
        breit = max(len(de), len(en)) * 5.8 + 12
        if (b - a) * sk >= breit:
            anker, tx = "start", X(a) + 6
        elif X(b) + breit < 680:
            anker, tx = "start", X(b) + 6
        else:
            anker, tx = "end", X(a) - 6
        s += T(de, en, f"{tx:.1f}", y + 14.5, "kl", anker)
    ya = 10 + 6 * 26 + 18
    s += f'<line class="ln" x1="{X(1850)}" y1="{ya}" x2="{X(2025):.1f}" y2="{ya}"/>'
    for j in range(1850, 2030, 25):
        s += f'<line class="lg" x1="{X(j):.1f}" y1="{ya}" x2="{X(j):.1f}" y2="{ya + 5}"/><text class="ax" x="{X(j):.1f}" y="{ya + 17}" text-anchor="middle">{j}</text>'
    # Referenzen, die näher als 4 Jahre beieinanderliegen, werden untereinander beschriftet
    stapel = []
    for nr, j in REFS:
        st = 0
        while any(abs(j - jj) < 4 and s2 == st for jj, s2 in stapel):
            st += 1
        stapel.append((j, st))
        yy = ya + 30 + st * 15
        s += f'<circle class="knf" cx="{X(j):.1f}" cy="{ya}" r="3"/>'
        s += f'<text class="ax mono" x="{X(j):.1f}" y="{yy}" text-anchor="middle">{nr:02d}</text>'
    return s


# ------------------------------------------------------------------ 9 Sammlung
def bild_trichter():
    sk = 600 / 44735
    stufen = [(44735, "44.735", "44,735", "Wohnungen mit 1–6 Zimmern aus Swiss Dwellings", "flats with 1–6 rooms from Swiss Dwellings", "kast"),
              (12980, "12.980", "12,980", "unterschiedliche Grundrisse (Doppel heraus)", "distinct floor plans (duplicates removed)", "r"),
              (8991, "8.991", "8,991", "in ein Raumprogramm für KREMLAS übersetzbar", "translatable into a room programme for KREMLAS", "r")]
    s = ""
    for i, (w, de_n, en_n, de, en, cls) in enumerate(stufen):
        y = 8 + i * 34
        s += f'<rect class="{cls}" x="10" y="{y}" width="{w * sk:.1f}" height="24" rx="3"/>'
        tx = 10 + w * sk + 10 if w * sk < 420 else 20
        s += f'<text class="kt" x="{tx:.1f}" y="{y + 17}" lang="de">{de_n}</text><text class="kt" x="{tx:.1f}" y="{y + 17}" lang="en">{en_n}</text>'
        s += T(de, en, f"{tx + 52:.1f}", y + 17, "kl", "start")
    return s


def mini_l(dx, dy, rot, spiegel, sk=1.0):
    """Kleiner asymmetrischer Grundriss in einer von acht Lagen."""
    g = '<path class="r" d="M0 0 H28 V14 H18 V30 H0 Z"/><rect class="zn" x="0" y="18" width="10" height="12"/><path class="wand" d="M0 0 H28 V14 H18 V30 H0 Z M0 18 H10 V30"/>'
    t = f"translate({dx} {dy}) scale({sk}) rotate({rot}) " + ("scale(-1 1)" if spiegel else "") + " translate(-14 -15)"
    return f'<g transform="{t}">{g}</g>'


def bild_acht():
    s = ""
    for i in range(8):
        rot, sp = (i % 4) * 90, i >= 4
        x = 34 + i * 58
        s += mini_l(x, 40, rot, sp)
    s += T("vier Drehungen", "four rotations", 34 + 1.5 * 58, 86, "kl") + T("… und gespiegelt", "… and mirrored", 34 + 5.5 * 58, 86, "kl")
    s += '<line class="lg" x1="10" y1="96" x2="482" y2="96"/>'
    s += '<rect class="r" x="40" y="112" width="60" height="40" style="fill-opacity:.55"/><rect class="r" x="46" y="116" width="60" height="40" style="fill-opacity:.55"/>'
    s += T("gleich, wenn die Räume", "identical if the rooms", 120, 128, "kl", "start")
    s += T("zu mindestens 90 % übereinanderliegen", "overlap by at least 90%", 120, 144, "kl", "start")
    s += T("und kein Raum ohne Partner bleibt", "and no room is left without a partner", 120, 160, "kl", "start")
    return s


ZIMMER = [(1, 1148), (2, 2822), (3, 4377), (4, 3340), (5, 1099), (6, 194)]


def bild_zimmer():
    s = ""
    sk = 110 / 4377
    for i, (z, nz) in enumerate(ZIMMER):
        x = 30 + i * 52
        h = nz * sk
        s += f'<rect class="fb" x="{x}" y="{134 - h:.1f}" width="34" height="{h:.1f}" rx="2"/>'
        s += f'<text class="wz" x="{x + 17}" y="{128 - h:.1f}" text-anchor="middle" lang="de">{de_zahl(nz, 0)}</text>'
        s += f'<text class="wz" x="{x + 17}" y="{128 - h:.1f}" text-anchor="middle" lang="en">{en_zahl(nz, 0)}</text>'
        s += f'<text class="kl" x="{x + 17}" y="150" text-anchor="middle">{z}</text>'
    s += '<line class="ln" x1="22" y1="134" x2="336" y2="134"/>'
    s += T("Zimmer je Wohnung", "rooms per flat", 180, 168, "kl")
    return s


def bild_graph():
    # Plan links (schematisch)
    s = '<rect class="za" x="10" y="20" width="80" height="70"/><rect class="za" x="90" y="20" width="60" height="70"/>'
    s += '<rect class="zn" x="10" y="90" width="80" height="34"/><rect class="za" x="90" y="90" width="60" height="70"/>'
    s += '<rect class="zn" x="10" y="124" width="50" height="36"/><rect class="za" x="60" y="124" width="30" height="36"/>'
    s += ('<path class="wand" d="M10 20 H150 V160 H10 Z M90 20 V90 M10 90 H150 M10 124 H90 M60 124 V160"/>'
          '<path class="offen" d="M90 90 V160"/>')
    for x1, y1, x2, y2 in [(40, 90, 56, 90), (110, 90, 126, 90), (25, 124, 41, 124), (10, 100, 10, 114)]:
        s += f'<line class="tz" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    s += T("Zimmer", "Room", 50, 58, "pl") + T("Zimmer", "Room", 120, 58, "pl") + T("Flur", "Hall", 50, 111, "pl")
    s += T("Wohnen", "Living", 120, 128, "pl") + T("Bad", "Bathroom", 35, 146, "plk") + T("Küche", "Kitchen", 75, 146, "plk")
    s += '<line class="ar" x1="170" y1="90" x2="206" y2="90" marker-end="url(#spitze)"/>'
    # Graph rechts
    P = {"z1": (250, 40), "z2": (350, 40), "fl": (290, 100), "wo": (370, 120), "bad": (240, 150), "ku": (330, 165), "e": (220, 100)}
    kanten = [("e", "fl", "t"), ("fl", "z1", "t"), ("wo", "z2", "t"), ("fl", "bad", "t"), ("fl", "wo", "o"), ("wo", "ku", "o"), ("z1", "z2", "w"), ("bad", "ku", "w")]
    for a, b, art in kanten:
        (x1, y1), (x2, y2) = P[a], P[b]
        cls = {"t": "lb", "o": "lb", "w": "lg"}[art]
        st = ' style="stroke-dasharray:4 3"' if art == "o" else ""
        s += f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{st}/>'
    namen = {"z1": ("Zimmer", "Room"), "z2": ("Zimmer", "Room"), "fl": ("Flur", "Hall"), "wo": ("Wohnen", "Living"), "bad": ("Bad", "Bathroom"), "ku": ("Küche", "Kitchen")}
    for k_, (x, y) in P.items():
        if k_ == "e":
            s += f'<rect class="fb" x="{x - 6}" y="{y - 6}" width="12" height="12" transform="rotate(45 {x} {y})"/>'
            s += T("Eingang −1", "entrance −1", x, y + 24, "k9")
            continue
        s += f'<circle class="kn" cx="{x}" cy="{y}" r="17"/>' + T(*namen[k_], x, y + 3.5, "plk")
    s += '<line class="lb" x1="410" y1="40" x2="436" y2="40"/>' + T("Tür", "door", 442, 44, "kl", "start")
    s += '<line class="lb" x1="410" y1="64" x2="436" y2="64" style="stroke-dasharray:4 3"/>' + T("offen", "open", 442, 68, "kl", "start")
    s += '<line class="lg" x1="410" y1="88" x2="436" y2="88"/>' + T("nur Wand", "wall only", 442, 92, "kl", "start")
    return s


# ------------------------------------------------------------------ 10 Nachbau
def bild_nachbau():
    s = ""
    # Original
    s += '<rect class="za" x="10" y="30" width="110" height="90"/><path class="wand" d="M10 30 H120 V120 H10 Z M60 30 V80 M10 80 H120 M85 80 V120"/>'
    s += T("Original", "Original", 65, 140, "kt") + T("aus der Sammlung", "from the collection", 65, 156, "kl")
    s += '<line class="ar" x1="132" y1="75" x2="166" y2="75" marker-end="url(#spitze)"/>'
    # Raumprogramm
    s += '<rect class="feld" x="180" y="30" width="110" height="90"/>'
    for (x, y, r) in [(208, 54, 13), (262, 54, 12), (220, 100, 10), (266, 102, 9)]:
        s += f'<circle class="kn" cx="{x}" cy="{y}" r="{r}"/>'
    s += '<path class="lb" d="M208 54 L220 100 M262 54 L220 100 M220 100 L266 102"/>'
    s += '<rect class="tz" x="226" y="118" width="14" height="2"/>'
    s += T("Raumprogramm", "Room programme", 235, 140, "kt") + T("Flächen, Breiten, Türen, Umriss", "areas, widths, doors, outline", 235, 156, "kl")
    s += '<line class="ar" x1="302" y1="75" x2="336" y2="75" marker-end="url(#spitze)"/>'
    s += '<rect class="kastb" x="346" y="44" width="96" height="62" rx="10"/>'
    s += T("KREMLAS", "KREMLAS", 394, 70, "kt") + T("packt 60 s", "packs 60 s", 394, 88, "kl")
    s += '<line class="ar" x1="452" y1="75" x2="486" y2="75" marker-end="url(#spitze)"/>'
    s += '<rect class="za" x="500" y="30" width="110" height="90"/><path class="wand" d="M500 30 H610 V120 H500 Z M556 30 V76 M500 76 H610 M580 76 V120"/>'
    s += T("Nachbau", "Rebuild", 555, 140, "kt") + T("neben dem Original", "next to the original", 555, 156, "kl")
    return s


def bild_haus():
    s = ""
    for gx, de, en in [(10, "Eingangsgeschoss", "Entrance floor"), (210, "Obergeschoss", "Upper floor")]:
        s += f'<rect class="za" x="{gx}" y="20" width="170" height="110"/><rect class="wand" x="{gx}" y="20" width="170" height="110"/>'
        s += f'<rect class="bsoft" x="{gx + 70}" y="54" width="22" height="50"/><rect class="lb" x="{gx + 70}" y="54" width="22" height="50"/>'
        s += "".join(f'<line class="lb" x1="{gx + 70}" y1="{y}" x2="{gx + 92}" y2="{y}" style="stroke-width:.8"/>' for y in range(60, 104, 6))
        s += f'<path class="wand" d="M{gx + 40} 20 V130 M{gx + 120} 20 V130 M{gx} 75 H{gx + 40} M{gx + 120} 75 H{gx + 170}"/>'
        s += T(de, en, gx + 85, 150, "kt")
    s += '<path class="ar" d="M81 50 C81 6 291 6 291 46" style="stroke-dasharray:4 3" marker-end="url(#spitze)"/>'
    s += T("Treppe an derselben Stelle", "stairs in the same place", 186, 12, "kl")
    return s


# ------------------------------------------------------------------ Seite
def legende():
    q = lambda cls: f'<svg viewBox="0 0 26 16"><rect class="{cls}" x="1" y="1" width="24" height="14"/><rect class="lg" x="1" y="1" width="24" height="14"/></svg>'
    li = lambda c, st="": f'<svg viewBox="0 0 26 16"><line class="{c}" x1="1" y1="8" x2="25" y2="8"{st}/></svg>'
    return ('<div class="leg">'
            f'<span>{q("za")}{L("Aufenthaltsraum", "habitable room")}</span>'
            f'<span>{q("zn")}{L("Nebenraum", "ancillary room")}</span>'
            f'<span>{q("kern")}{L("Treppenhaus", "staircase")}</span>'
            f'<span>{li("offen")}{L("offen, ohne Wand", "open, no wall")}</span>'
            f'<span>{li("tz")}{L("Schiebe- oder Zonentür", "sliding or zone door")}</span>'
            f'<span><svg viewBox="0 0 26 16">{welle(0.05, 0.4, 1.25, 0.4)}</svg>{L("Vorhang", "curtain")}</span>'
            '</div>')


VTEXT = {
    0: ("klassisch mit Diele", "conventional, with an entrance hall",
        "Kinderzimmer im Norden, Wohnküche und Eltern im Süden am Balkon, dazwischen die Diele mit Bad, WC und Abstellraum.",
        "The children’s rooms face north; the kitchen-living room and the parents’ room face south onto the balcony. In between lies the hall with bathroom, WC and storeroom."),
    1: ("Wohnen in der Mitte", "living at the centre",
        "Ein Raum zum Essen und Spielen ist die Mitte, es gibt keinen Flur. Alle Zimmer gehen direkt davon ab.",
        "A room for eating and playing forms the centre, and there is no corridor: every room opens directly off it."),
    2: ("Tag und Nacht getrennt", "day and night kept apart",
        "Schlafräume und Familienbad liegen hinter einer eigenen Zonentür, Wohnen, Essen und Kochen in einem Band an der Südseite.",
        "Bedrooms and family bathroom lie behind their own zone door; living, dining and cooking form a band along the south side."),
    3: ("Küche und Nebenräume im Norden", "kitchen and ancillary rooms on the north side",
        "An der Nordfassade liegen nur Küche, Bad und Vorrat. Die drei Schlafzimmer reihen sich an der Südfassade, Wohnen und Essen öffnen sich nach Osten zum Balkon am Giebel.",
        "Only the kitchen, bathroom and pantry sit on the north facade. The three bedrooms line the south facade; living and dining open east onto a balcony on the gable."),
    4: ("im Kreis gehen", "walking in a loop",
        "Diele, Küche und Wohnen bilden einen Rundlauf um einen kleinen Kern. Schiebetüren verbinden die Kinderzimmer und öffnen das Elternzimmer zum Wohnen.",
        "Hall, kitchen and living area form a loop around a small core. Sliding doors join the children’s rooms and open the parents’ room to the living area."),
    5: ("ein Raum statt Zimmer", "one space instead of rooms",
        "Geschlossen ist nur eine Sanitärbox mit Bad, WC und Hauswirtschaftsraum. Schränke, Sofa und Vorhänge teilen den Raum in Zonen für Kinder, Eltern, Kochen und Wohnen.",
        "Only a sanitary core with bathroom, WC and utility room is enclosed. Cupboards, sofa and curtains divide the space into zones for children, parents, cooking and living."),
}


def varianten_html():
    out = ""
    for v in range(6):
        a, b, r, ant, wf = FL[v]
        t_de, t_en, p_de, p_en = VTEXT[v]
        cap_de = f"{p_de} <span class=\"klein\">Wohnfläche {wf} m² · Wohnen : Neben {r} : 1</span>"
        cap_en = f"{p_en} <span class=\"klein\">Living area {wf.replace(',', '.')} m² · living : ancillary {r.replace(',', '.')} : 1</span>"
        out += tafel(plan_svg(v, True, VNAME[v][0]), f"{VNAME[v][0]} – {t_de}", f"{VNAME[v][1]} – {t_en}", cap_de, cap_en, "vplan")
    return out


def zuordnung_html():
    z = [(0, "Korridor- und Zellenplan", "Corridor and cell plan", "unabhängige Zimmer über die Diele: Privatheit, klare Zonen", "independent rooms off the hall: privacy, clear zones", "05 Neues Frankfurt, 10 P2-Serie", "05 New Frankfurt, 10 P2 series"),
         (1, "Bewohnbare Erschließung", "Habitable circulation", "der Durchgangsraum ist zugleich Aufenthaltsraum", "the through room is also a living space", "02 Berliner Zimmer, 03 Robie House", "02 Berlin room, 03 Robie House"),
         (2, "Tag- und Nachtzone", "Day and night zone", "getrennt hinter einer Zonentür", "separated behind a zone door", "04 Schröder-Haus", "04 Schröder House"),
         (3, "Funktionale Spezialisierung", "Functional specialisation", "Nebenräume im Norden, alle Aufenthaltsräume zur Sonne", "ancillary rooms to the north, all habitable rooms to the sun", "05 Neues Frankfurt", "05 New Frankfurt"),
         (4, "Transformation im Alltag", "Everyday transformation", "Schiebetüren schalten Zimmer zusammen, keine Sackgassen", "sliding doors join rooms, no dead ends", "04 Schröder-Haus, 13 Naked House", "04 Schröder House, 13 Naked House"),
         (5, "Aneignbare Halle", "Appropriable hall", "ein Raum, Möbel und Vorhänge gliedern, nur die Sanitärbox ist fest", "one space, furniture and curtains divide it, only the sanitary box is fixed", "13 Naked House, 20 Zollhaus", "13 Naked House, 20 Zollhaus")]
    out = '<ul class="zl">'
    for v, pde, pen, ede, een, rde, ren in z:
        out += (f'<li><b>{L(VNAME[v][0], VNAME[v][1])}</b> → {L(pde, pen)}<br>'
                f'<i>{L("verwandt: " + rde, "related: " + ren)}</i></li>')
    return out + "</ul>"


def rows(daten):
    return '<div class="rows">' + "".join(
        f'<div class="row"><span class="lab">{L(a, b)}</span><div class="bar"><span style="width:{w}%"></span></div>'
        f'<span class="w">{L(wd, we)}</span></div>' for a, b, w, wd, we in daten) + "</div>"


def baue():
    inhalt = ""
    # 1 ---------------------------------------------------------------- Aufgabe
    inhalt += abschnitt("aufgabe", "Die Aufgabe: eine Wohnung, sechs Antworten", "The task: one flat, six answers", f"""
  <div class="zwei">
    <div>
      {P("Ein <b>Zweispänner</b> ist ein Mehrfamilienhaus, in dem an jedem Treppenpodest zwei Wohnungen liegen. Die beiden Wohnungen sind spiegelgleich: Was rechts der Achse durch das Treppenhaus liegt, wiederholt sich links.",
         "A <b>two-flats-per-landing block</b> (in German: Zweispänner) is a block of flats with two flats on each stair landing. The two flats are mirror images: what lies to the right of the axis through the staircase repeats on the left.")}
      {P("Die Aufgabe war alltäglich: eine 4-Zimmer-Wohnung für eine Familie mit zwei Kindern, rund 90 m² groß. Wir haben gefragt, wie verschieden man diese Wohnung organisieren kann, wenn Umriss, Treppenhaus und Fläche gleich bleiben. Entworfen wird die östliche Wohnung A, die westliche Wohnung B entsteht durch Spiegelung.",
         "The task was an everyday one: a four-room flat for a family with two children, about 90 m² in size. We asked how differently this flat can be organised if the outline, staircase and area stay the same. The eastern flat A is designed; the western flat B is created by mirroring.")}
      {P("<b>In allen Varianten gleich:</b>", "<b>The same in every variant:</b>")}
      <div class="chips">
        <span class="chip">{L("Umriss <b>19,20 × 12,60 m</b>", "outline <b>19.20 × 12.60 m</b>")}</span>
        <span class="chip">{L("Fenster nach <b>Norden, Osten, Süden</b>", "windows to the <b>north, east, south</b>")}</span>
        <span class="chip">{L("zweiläufige Treppe und <b>Aufzug</b>", "two-flight stair and <b>lift</b>")}</span>
        <span class="chip">{L("Wände <b>40 / 25 / 12 cm</b>", "walls <b>40 / 25 / 12 cm</b>")}</span>
        <span class="chip">{L("Wohnfläche nach Wohnflächenverordnung (<b>WoFlV</b>), Balkon zu einem Viertel", "living area by the German floor area regulation (<b>WoFlV</b>), balcony counted at one quarter")}</span>
      </div>
    </div>
    {tafel(svg(bild_zweispaenner(), "0 0 400 270", "Zweispänner"), "Der Zweispänner", "The two-flats-per-landing block",
           "Zwei Wohnungen je Geschoss, gespiegelt an der Achse durch das Treppenhaus.", "Two flats per storey, mirrored about the axis through the staircase.")}
  </div>
""")

    # 2 ---------------------------------------------------------------- Varianten
    inhalt += abschnitt("varianten", "Sechs Varianten derselben Wohnung", "Six variants of the same flat", f"""
  {P("Alle sechs Grundrisse haben dieselbe Hülle und fast dieselbe Fläche: zwischen 90,37 und 92,75 m². Trotzdem bieten sie dem Familienalltag ganz unterschiedliche Möglichkeiten. Die Schaubilder sind vereinfacht nach den Plänen der App; blau getönt sind Räume zum Wohnen, schraffiert die Nebenräume.",
     "All six floor plans have the same envelope and almost the same area: between 90.37 and 92.75 m². Yet they offer everyday family life very different possibilities. The diagrams are simplified from the plans in the app; tinted blue are rooms for living, hatched are the ancillary rooms.")}
  {legende()}
  <div class="paar3" style="margin-bottom:18px">{varianten_html()}</div>
  {P("In der App erscheint jede Variante als möblierter Plan mit Maßketten und Flächentabelle; dazu nennt sie die Stärken und Einschränkungen jeder Variante. Auch die Details folgen Regeln: Das Bad der Grundvariante ist barrierefrei nutzbar nach DIN 18040-2, und Abstände in Bad und WC folgen den Planungswerten der zurückgezogenen DIN 18022, etwa 20 cm zwischen den Objekten und mindestens 75 cm Bewegungsfläche davor.",
     "The app shows each variant as a furnished plan with dimension chains and an area table, and lists its strengths and limitations. The details follow rules too: the bathroom of the basic variant is accessible to DIN 18040-2, and distances in bathroom and WC follow the planning values of the withdrawn DIN 18022, for example 20 cm between fixtures and at least 75 cm of movement space in front of them.")}""")

    # 3 ---------------------------------------------------------------- Kennzahl
    inhalt += abschnitt("kennzahl", "Wie viel Fläche dient dem Wohnen? Die Kennzahl Wohnen : Neben", "How much area is for living? The ratio living : ancillary", f"""
  {P("Wie viel der Fläche dient wirklich zum Wohnen? Dafür teilen wir die Fläche der <b>Aufenthaltsräume</b> (Wohnen, Essen, Kochen, Zimmer) durch die Fläche der <b>Nebenräume</b> (Diele, Flur, Bad, WC, Abstellräume). Je höher die Zahl, desto weniger Fläche geht an Wege und Nebenräume. Eine Regel ist wichtig: Offene Eingangs- und Laufzonen, die im Plan als eigene Zone eingetragen sind, zählen als Nebenfläche, auch wenn keine Wand sie abtrennt. Der Balkon zählt zu keiner der beiden Gruppen. Der <b>Anteil Aufenthalt</b> ist deshalb die Fläche der Aufenthaltsräume geteilt durch die Wohnfläche ohne Balkon.",
     "How much of the area is really used for living? To find out, we divide the area of the <b>habitable rooms</b> (living, dining, cooking, bedrooms) by the area of the <b>ancillary rooms</b> (hall, corridor, bathroom, WC, storage). The higher the number, the less area goes to circulation and ancillary rooms. One rule matters: open entrance and circulation zones that are drawn as zones of their own in the plan count as ancillary area, even if no wall separates them. The balcony belongs to neither group. The <b>habitable share</b> is therefore the area of the habitable rooms divided by the living area without the balcony.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_verhaeltnis(), "0 0 700 250", "Wohnen zu Neben", 700)}
    <figcaption>{L("<b>Gleiche Wohnung, sehr verschiedene Anteile</b>Beim Zentralraum (6,9 : 1, 87 % Aufenthalt) gibt es keinen Flur: Nur die kleine offene Eingangszone zählt als Nebenfläche, der Weg zu den Zimmern führt durch den Raum zum Essen und Spielen, und der ist ein Aufenthaltsraum. Bei der Nordzone (2,5 : 1, 71 %) kommen Diele mit Schlafflur, Bad, WC und Vorrat zusammen auf 25,67 m². Die Grundvariante liegt mit 3,1 : 1 dazwischen.", "<b>Same flat, very different shares</b>The central room variant (6.9 : 1, 87% habitable) has no corridor: only the small open entrance zone counts as ancillary, and the way to the rooms leads through the room for eating and playing, which is a habitable room. In the north zone variant (2.5 : 1, 71%) the hall with bedroom corridor, bathroom, WC and pantry add up to 25.67 m². The basic variant lies in between at 3.1 : 1.")}</figcaption></figure>
  <h3 style="margin-top:30px">{L("Offenheit hat einen Preis", "Openness has a price")}</h3>
  {P("Offene Grundrisse sparen Flurfläche und wirken großzügiger. Je nach Anordnung fehlen dann aber Ruhe, Rückzug oder Tageslicht. Die App nennt bei jeder Variante ihre Stärken und Einschränkungen. Der Zentralraum gewinnt Fläche, bekommt in der Mitte aber Licht nur über das Ostfenster und die offene Küche. Bei den Raumzonen sind die Zonen nicht schallgeschützt; für ältere Kinder oder Arbeit zu Hause eignet sich die Variante nur bedingt.",
     "Open layouts save corridor space and feel more generous. Depending on the arrangement, though, they can lack quiet, privacy or daylight. The app names the strengths and limitations of each variant. The central room gains area, but its middle gets light only through the east window and the open kitchen. In the spatial zones variant the zones are not protected against noise; it is only partly suitable for older children or working from home.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_skala(), "0 0 700 168", "Skala", 700)}
    <figcaption>{L("<b>Von festgelegt bis offen</b>Die Grundvariante ist baulich am starrsten und lässt doch viele Nutzungen zu; der Rundlauf bleibt ein Zimmergrundriss, öffnet ihn aber mit wenigen Schiebetüren dort, wo Räume gut zusammengehen.", "<b>From fixed to open</b>The basic variant is the most rigid in construction and still allows many uses; the loop remains a plan with rooms but opens it with a few sliding doors where spaces go well together.")}</figcaption></figure>""")

    # 4 ---------------------------------------------------------------- Preis der Offenheit

    # 5 ---------------------------------------------------------------- Programm + Dialog
    inhalt += abschnitt("programm", "Grundrisse als Daten, entworfen im Dialog", "Floor plans as data, designed in dialogue", f"""
  {P("Die Pläne sind nicht von Hand gezeichnet. Jede Variante ist ein <b>Datensatz</b>: Wände, Fenster, Türen, Räume und Möbel stehen als Zahlen in Zentimetern in einer einzigen Webseite. Aus diesen Zahlen berechnet die Seite alles Weitere. Ändert sich eine Wand, stimmen Plan, Flächen, 3D-Gebäude und Eingabeplan weiter überein.",
     "The plans are not drawn by hand. Each variant is a <b>data set</b>: walls, windows, doors, rooms and furniture are stored as numbers in centimetres in a single web page. From these numbers the page computes everything else. If a wall changes, plan, areas, 3D building and submission drawing still agree.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_datensatz(), "0 0 540 262", "Datensatz", 540)}
    <figcaption>{L("<b>Ein Datensatz, viele Darstellungen</b>Nichts wird doppelt gezeichnet; selbst Wohnung B ist nur die gespiegelte Wohnung A. Alle Maße zählen von der Gebäudeachse und von der Nordwand aus.", "<b>One data set, many representations</b>Nothing is drawn twice; even flat B is just flat A mirrored. All dimensions are measured from the building axis and from the north wall.")}</figcaption></figure>
  {P("Entworfen hat die Varianten das KI-Modell Claude Opus 5.5 von Anthropic, im Dialog und nach festen Vorgaben: gleicher Umriss, gleiches Treppenhaus mit Aufzug, vier Zimmer auf rund 90 m², DIN 18040-2, DIN 18022 und WoFlV. Es hat Wände, Türen, Fenster und Möbel als Koordinaten in die Seite geschrieben; die Seite selbst enthält kein KI-Modell. Das wichtigste Werkzeug waren <b>Kommentare im Plan</b>. So entstand die Studie vom 15. bis 21. Oktober 2026 in 25 Versionen.",
     "The variants were designed by the AI model Claude Opus 5.5 by Anthropic, in dialogue and following fixed requirements: same outline, same staircase with lift, four rooms on about 90 m², DIN 18040-2, DIN 18022 and WoFlV. It wrote walls, doors, windows and furniture into the page as coordinates; the page itself contains no AI model. The most important tool was <b>comments in the plan</b>. This is how the study came about from 15 to 21 October 2026, in 25 versions.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_kreis(), "0 0 680 134", "Kommentar-Kreislauf", 680)}
    <figcaption>{L("<b>Kommentare im Plan</b>In der App kann man selbst Kommentare und Achsen setzen; auf entwurfsforschung.de bleiben sie nur im eigenen Browser.", "<b>Comments in the plan</b>In the app you can place your own comments and axes; on entwurfsforschung.de they are stored only in your own browser.")}</figcaption></figure>
""")

    # 6 ---------------------------------------------------------------- Haus und Eingabeplan
    inhalt += abschnitt("haus", "Vom Grundriss zum Haus und zum Eingabeplan", "From floor plan to building and submission drawing", f"""
  {P("Übereinander gestapelt ergeben die sechs Varianten ein sechsgeschossiges Haus: unten die Grundvariante, darüber Zentralraum, Wohnen | Schlafen, Nordzone, Rundlauf und Raumzonen. Weil jede Variante eigene Fenster und Balkone hat, wird die Fassade unregelmäßig und zeigt die Unterschiede nach außen.",
     "Stacked on top of each other, the six variants make a six-storey building: the basic variant at the bottom, above it central room, living | sleeping, north zone, loop and spatial zones. Because each variant has its own windows and balconies, the facade becomes irregular and shows the differences on the outside.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_stapel(), "0 0 640 236", "Schnitt", 640)}
    <figcaption>{L("<b>Ein Fehler, im Modell gefunden</b>Zuerst lag der Hauseingang unter dem Zwischenpodest, dort war es zu niedrig. Seit dem 21.10.2026 liegt er auf Podestebene, das Erdgeschoss wird Hochparterre, der Aufzug hält als Durchlader auch am Eingang. So sind alle Geschosse stufenlos erreichbar.",
                   "<b>A mistake found in the model</b>At first the building entrance lay under the half-landing, where headroom was too low. Since 21 Oct 2026 it has been at landing level; the ground floor becomes a raised ground floor, and the lift, with doors on two sides, also stops at the entrance. So every storey can be reached without steps.")}</figcaption></figure>
  {P("Unten im Hochparterre liegt die Grundvariante mit dem barrierefrei nutzbaren Bad. Vom Eingang auf Podestebene ist sie stufenlos über den Aufzug erreichbar, einen Durchlader mit Türen auf beiden Seiten. So soll sie die barrierefreien Wohnungen abdecken, die § 50 der Musterbauordnung verlangt (nutzbar, nicht rollstuhlgerecht). Geprüft haben wir das Bad nach DIN 18040-2 und den stufenlosen Weg; ein vollständiger Nachweis für Wohnung und Erschließung gehört nicht zu diesem Vorentwurf. Aus denselben Daten entsteht auch der <b>Eingabeplan</b>, wie man ihn für einen Bauantrag zeichnet.",
     "On the raised ground floor lies the basic variant with the accessible bathroom. It can be reached step-free from the entrance landing by the lift, a through-loading lift with doors on both sides. In this way it is meant to provide the accessible flats required by § 50 of the German model building code (usable, not wheelchair-accessible). We checked the bathroom against DIN 18040-2 and the step-free route; a full compliance check for the flat and the circulation is beyond this preliminary design. The same data also produce the <b>submission drawing</b>, as one would draw it for a building permit application.")}
  <div class="paar2">
    {bild(IMG + "zs_app_3d.webp", "Das 3D-Gebäude als Weißmodell", "The 3D building as a white model", "Das 3D-Gebäude", "The 3D building",
          "Weißmodell der sechs gestapelten Varianten. Ein Regler schneidet das Haus von oben auf.", "White model of the six stacked variants. A slider cuts the building open from above.")}
    {bild(IMG + "zs_eingabeplan.webp", "Der ganze Eingabeplan auf einem Blatt", "The whole submission drawing on one sheet",
          "Der Eingabeplan, 1680 × 841 mm", "The submission drawing, 1680 × 841 mm",
          "Sechs Grundrisse 1:100, zwei Schnitte, vier Ansichten, Lageplan 1:500 mit Abstandsflächen, Flächentabelle und Plankopf.",
          "Six floor plans at 1:100, two sections, four elevations, site plan at 1:500 with setback areas, area table and title block.")}
  </div>""")

    # 7 ---------------------------------------------------------------- Forschungsatlas
    begriffe = [("Räumliche Offenheit", "Spatial openness", "Wie weit Blick und Weg durch die Wohnung gehen.", "How far view and movement pass through the flat."),
                ("Polyvalenz", "Polyvalence", "Ein Raum taugt für verschiedene Nutzungen, ohne dass man etwas umbaut.", "One room suits different uses without changing anything."),
                ("Transformierbarkeit", "Transformability", "Zeitweise verändern, mit Schiebewänden, Möbeln oder Modulen.", "Changed for a while, with sliding walls, furniture or modules."),
                ("Anpassbarkeit", "Adaptability", "Auf lange Sicht umbauen und Räume neu zuordnen.", "Rebuilt in the long run, with rooms reassigned.")]
    film = "".join(f'<figure class="tafel">{svg(bild_begriff(i), "0 0 160 104", b[0])}<figcaption>{L(f"<b>{b[0]}</b>{b[2]}", f"<b>{b[1]}</b>{b[3]}")}</figcaption></figure>' for i, b in enumerate(begriffe))
    inhalt += abschnitt("atlas", "Einordnung: 170 Jahre Wohnungsgrundriss", "Context: 170 years of the flat floor plan", f"""
  {P("Neben den Grundrissen entstand ein <b>Forschungsatlas</b> zur Geschichte des Wohnungsgrundrisses seit dem 19. Jahrhundert, mit 20 Referenzen von der Familistère in Guise (ab 1859) bis zum Zollhaus in Zürich (2021). Seine wichtigste Einsicht: Der Grundriss hat sich nicht einfach vom geschlossenen Zimmer zur offenen Halle entwickelt. Verschiedene Ideen bestehen nebeneinander.",
     "Alongside the floor plans, a <b>research atlas</b> on the history of the flat floor plan since the 19th century was written, with 20 references from the Familistère in Guise (from 1859) to the Zollhaus in Zurich (2021). Its main insight: the floor plan did not simply develop from the closed room to the open hall. Different ideas exist side by side.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_epochen(), "0 0 690 250", "Epochen", 690)}
    <figcaption>{L("<b>Epochen und Referenzen</b>Die Abschnitte des Atlas überlappen sich; die Nummern sind die 20 Referenzen, eingetragen nach ihrem Baujahr.", "<b>Periods and references</b>The atlas’s periods overlap; the numbers are the 20 references, placed by year of construction.")}</figcaption></figure>
  <h3 style="margin-top:26px">{L("Vier Begriffe statt „Flexibilität“", "Four terms instead of “flexibility”")}</h3>
  {P("Der Atlas trennt vier Eigenschaften, die oft unter dem Wort „Flexibilität“ zusammenfallen. Man darf sie nicht zu einer einzigen Note zusammenziehen.",
     "The atlas separates four properties that are often lumped together under the word “flexibility”. They must not be merged into a single grade.")}
  <div class="film4">{film}</div>
  <h3 style="margin-top:26px">{L("Die sechs Varianten im Licht des Atlas", "The six variants in the light of the atlas")}</h3>
  {P("Die Varianten sind keine Nachbildungen der Referenzen. Sie zeigen aber im Maßstab einer einzigen Wohnung, was die Referenzen im Großen verhandeln. Die Zuordnung ist unsere Lesart.",
     "The variants are not copies of the references. At the scale of a single flat, they explore ideas that the references work out at a larger scale. The assignment is our own reading.")}
  {zuordnung_html()}
  {lehre("Die Kernthese: nicht maximal offen, sondern klug gegliedert.", "The core thesis: not maximally open, but cleverly structured.",
         "Ein zukunftsoffener Grundriss muss nicht maximal unbestimmt sein. Ein großes, abgeschlossenes Zimmer kann auf lange Sicht vielseitiger sein als eine ganz offene Landschaft, in der es laut wird. Die Varianten veranschaulichen diesen Gedanken; eine Bewertung nach den Kriterien des Atlas steht noch aus.",
         "A floor plan open to the future need not be maximally undetermined. A large, closed room can be more versatile in the long run than a completely open landscape that gets noisy. The variants illustrate this idea; an assessment by the atlas criteria is still to come.")}""")

    # 8 ---------------------------------------------------------------- Sammlung
    inhalt += abschnitt("sammlung", "Die Sammlung: 25.458 echte Grundrisse", "The collection: 25,458 real floor plans", f"""
  {P("Neben unseren sechs Entwürfen steht eine Sammlung echter Wohnungen. Sie stammt aus dem offenen Datensatz <b>Swiss Dwellings</b> (Version 3.0.0) mit Wohnungen aus rund 3.100 Gebäuden in der Schweiz. Wir haben alle Wohnungen mit 1 bis 6 Zimmern übernommen, ohne Auswahl, und als Ausgangslage für spätere Vergleiche gesammelt. Aufbereitet ist sie schon: gleich gezeichnet, gezählt, möbliert und nachgebaut. Inhaltlich ausgewertet, etwa im Vergleich mit unseren Varianten, ist sie bewusst noch nicht.",
     "Next to our six designs stands a collection of real flats. It comes from the open data set <b>Swiss Dwellings</b> (version 3.0.0) with flats from about 3,100 buildings in Switzerland. We took all flats with 1 to 6 rooms, without selection, and collected them as a starting point for later comparisons. The collection is already prepared: drawn the same way, counted, furnished and rebuilt. Its content has deliberately not yet been analysed, for example in comparison with our variants.")}
  {P("Seit dem 9.12.2026 gehören drei weitere Sammlungen dazu, gleich aufbereitet und in derselben Karte: <b>ModRes</b> (7.996 Wohnungen, laut Quelle aus Südasien), <b>CubiCasa5K</b> (4.447 Wohnungen und Häuser aus Finnland) und 35 Reihenhäuser von <b>Álvaro Siza</b> in der Malagueira, nachgezeichnet nach José Duarte. Zusammen sind es 25.458 Grundrisse; jeder zeigt Quelle, Herkunft und Lizenz. Die Zahlen unten gelten für die Schweizer Wohnungen.",
     "Since 9 Dec 2026 three further collections belong to it, prepared the same way and placed in the same map: <b>ModRes</b> (7,996 flats, from South Asia according to the source), <b>CubiCasa5K</b> (4,447 flats and houses from Finland) and 35 row houses by <b>Álvaro Siza</b> in the Malagueira, redrawn after José Duarte. Together they make 25,458 floor plans; each one shows its source, origin and licence. The figures below refer to the Swiss flats.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_trichter(), "0 0 700 108", "Trichter", 700)}
    <figcaption>{L("<b>Von 44.735 Wohnungen zu 12.980 Grundrissen</b>Viele Wohnungen sind derselbe Plan: dieselbe Wohnung auf mehreren Geschossen, gespiegelte Haushälften, gedrehte Wiederholungen in einer Siedlung.", "<b>From 44,735 flats to 12,980 floor plans</b>Many flats are the same plan: the same flat on several storeys, mirrored halves of a building, rotated repeats within an estate.")}</figcaption></figure>
  <div class="zwei" style="margin-top:18px;align-items:start">
    {tafel(svg(bild_acht(), "0 0 492 172", "Acht Lagen"), "Doppel finden", "Finding duplicates",
           "Jeder Plan wird in acht Lagen mit allen Plänen gleicher Zimmerzahl verglichen. So fielen 31.755 Pläne weg: 21.484 deckungsgleich, 8.373 gespiegelt, 1.898 gedreht.",
           "Each plan is compared in eight positions with all plans that have the same number of rooms. In this way 31,755 plans dropped out: 21,484 congruent, 8,373 mirrored, 1,898 rotated.")}
    {tafel(svg(bild_zimmer(), "0 0 360 176", "Zimmerzahl"), "Was übrig bleibt", "What remains",
           "Die meisten Grundrisse haben drei Zimmer. Gezählt sind Wohn- und Schlafräume ab 6 m², ohne Küche, Bad und Flur.",
           "Most floor plans have three rooms. Living rooms and bedrooms from 6 m² are counted, not kitchens, bathrooms or halls.")}
  </div>
  <h3 style="margin-top:26px">{L("Alle gleich gezeichnet, mit Möbeln und Raumgraph", "All drawn the same way, with furniture and room graph")}</h3>
  {P("Jeder Grundriss ist auf dieselbe Weise gespeichert und gezeichnet, in Metern und so gedreht, dass seine Wände rechtwinklig liegen. Dazu kommt sein <b>Raumgraph</b>: eine Liste der Räume mit Fläche und eine Liste von Paaren mit der Art der Verbindung – Tür, offen oder nur Wand. Der Eingang trägt die Nummer −1. Das ist dieselbe Form, mit der auch KREMLAS arbeitet.",
     "Every floor plan is stored and drawn in the same way, in metres and rotated so that its walls lie at right angles. On top comes its <b>room graph</b>: a list of rooms with their area and a list of pairs with the type of connection – door, open or wall only. The entrance has the number −1. This is the same form KREMLAS works with.")}
  <div class="zwei" style="margin-top:18px;align-items:start">
    <div>
    {tafel(svg(bild_graph(), "0 0 500 190", "Raumgraph"), "Vom Plan zum Raumgraph", "From plan to room graph",
           "Schematisches Beispiel: Kreise sind Räume, Linien ihre Verbindungen.", "Schematic example: circles are rooms, lines their connections.")}
      {P("Möbel stellt der <b>SpatialTimber-Furnisher</b> unserer Professur, ein Programm, das Möbel automatisch in einen Grundriss stellt, auf einer eigenen Ebene getrennt von den Einbauten der Quelle. Damit er auch in die oft knappen Schweizer Bäder passt, haben wir ihn am 27.11.2026 angepasst; seit dem 30.11.2026 stellt er in jedes Bad Wanne oder Dusche wie in der Quelle. In den 12.980 Grundrissen sind jetzt so viele Räume vollständig möbliert, also mit allen für den Raum vorgesehenen Möbeln:",
         "Furniture is placed by our chair’s <b>SpatialTimber Furnisher</b>, a program that arranges furniture in a floor plan automatically, on its own layer, kept apart from the fixtures in the source. So that it also fits the often tight Swiss bathrooms, we adapted it on 27 Nov 2026; since 30 Nov 2026 it puts a bathtub or a shower into each bathroom, as in the source. In the 12,980 floor plans, these shares of rooms are now fully furnished, that is, with all the furniture intended for the room:")}
      <div class="chips"><span class="chip">{L("Elternschlafzimmer und weitere Zimmer <b>97 %</b>", "main bedrooms and other rooms <b>97%</b>")}</span><span class="chip">{L("Wohnräume <b>87 %</b>", "living rooms <b>87%</b>")}</span><span class="chip">{L("Küchen <b>88 %</b>", "kitchens <b>88%</b>")}</span><span class="chip pos">{L("Bäder <b>82 %</b> (vor der Anpassung 44 %)", "bathrooms <b>82%</b> (before the adaptation: 44%)")}</span><span class="chip pos">{L("WCs <b>37 %</b> (vorher 19 %)", "WCs <b>37%</b> (before: 19%)")}</span></div>
    </div>
    {bild(IMG + "zs_sammlung_karte.webp", "Die Karte der Sammlung, Farbe nach Zimmerzahl", "The collection map, coloured by number of rooms",
          "Die Karte", "The map", "Eine selbstorganisierende Karte (Kohonen 1982) legt ähnliche Wohnungen nebeneinander, nur nach Merkmalen aus den Daten: Zimmer, Fläche, Anteile der Räume, Türen, Tiefe ab dem Eingang, Umriss.",
          "A self-organising map (Kohonen 1982) places similar flats next to each other, using only features from the data: rooms, area, room shares, doors, depth from the entrance, outline.")}
  </div>""")

    # 9 ---------------------------------------------------------------- Nachbau
    inhalt += abschnitt("nachbau", "Mit KREMLAS nachgebaut", "Rebuilt with KREMLAS", f"""
  {P("Jeden Grundriss, der sich in ein Raumprogramm übersetzen lässt (eine Liste der benötigten Räume und ihrer Anforderungen), hat der Grundrissgenerator <b>KREMLAS</b> neu erzeugt. KREMLAS bekommt nur die Räume mit Fläche und Mindestbreite, die Türen als geforderte Nachbarschaften und den Umriss mit Fassade und Wohnungstür. Daraus ordnet es die Räume im vorgegebenen Umriss neu an; die Suche läuft 60 Sekunden und bevorzugt leicht Anordnungen, die dem Original ähneln. Wie dieses Packen funktioniert, erklärt die <a href=\"/lab/grundrissstudie/kremlas/erklaert/\">Seite „So funktioniert KREMLAS“</a>.",
     "Every floor plan that can be translated into a room programme (a list of the required rooms and their requirements) has been regenerated by the floor plan generator <b>KREMLAS</b>. KREMLAS gets only the rooms with area and minimum width, the doors as required adjacencies, and the outline with facade and entrance door. From this it rearranges the rooms within the given outline; the search runs for 60 seconds with a slight preference for layouts that resemble the original. How this packing works is explained on the <a href=\"/lab/grundrissstudie/kremlas/erklaert/\">page “How KREMLAS works”</a>.")}
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_nachbau(), "0 0 620 166", "Nachbau", 620)}</figure>
  <div class="zwei" style="margin-top:18px;align-items:start">
    <div>
  {P("Übersetzbar sind 9.300 der 12.980 Grundrisse: 8.991 eingeschossige Wohnungen und 309 zweigeschossige, die KREMLAS als Haus mit Treppe nachbaut. Wohnungen mit schrägen Innenwänden und solche mit weniger als drei Räumen bleiben außen vor. Ein Nachbau ist <b>gültig</b>, wenn er alle Flächen, Breiten und Türen erfüllt und nichts überlappt. Als <b>funktionierend</b> zählen wir einen Nachbau, wenn alle geforderten Türen da sind und sich Räume höchstens um 0,5 m² überlappen. Diese Stufe lässt also kleine geometrische Fehler zu und sagt noch nichts darüber, ob man in dem Plan gut wohnen könnte.",
     "9,300 of the 12,980 floor plans can be translated: 8,991 single-storey flats and 309 two-storey ones, which KREMLAS rebuilds as a house with a stair. Flats with oblique internal walls and those with fewer than three rooms are left out. A rebuild is <b>valid</b> if it meets every area, width and door requirement and nothing overlaps. We count a rebuild as <b>working</b> if all required doors are present and rooms overlap by no more than 0.5 m². This level still allows small geometric errors and says nothing yet about whether the plan would be good to live in.")}
  {rows([("Geschosswohnungen: Nachbau funktioniert", "single-storey flats: rebuild works", 67, "5.984 · 67 %", "5,984 · 67%"),
         ("Geschosswohnungen: Nachbau gültig", "single-storey flats: rebuild valid", 55, "4.956 · 55 %", "4,956 · 55%"),
         ("zweigeschossige Häuser: funktioniert", "two-storey houses: rebuild works", 35, "109 · 35 %", "109 · 35%"),
         ("zweigeschossige Häuser: gültig", "two-storey houses: valid", 25, "77 · 25 %", "77 · 25%")])}
    </div>
    {tafel(svg(bild_haus(), "0 0 390 160", "Haus"), "Zwei Geschosse, eine Treppe", "Two storeys, one stair",
           "309 zweigeschossige Wohnungen baut KREMLAS als Haus nach, wie die Häuser von Álvaro Siza in der Malagueira: Die Treppe ist ein Raum mit festen Maßen und steht oben genau dort, wo sie unten liegt. Das ist deutlich schwerer als ein Geschoss; KREMLAS sucht hier 180 Sekunden.",
           "KREMLAS rebuilds 309 two-storey flats as houses, like Álvaro Siza’s houses in the Malagueira: the stair is a room with fixed dimensions and stands upstairs exactly where it lies downstairs. This is much harder than a single floor; KREMLAS searches for 180 seconds here.")}
  </div>
  {P("Im Ganzen hat KREMLAS so 9.300 Grundrisse der Sammlung nachgebaut (8.991 Wohnungen und 309 Häuser); 5.033 davon sind gültig, 6.093 funktionieren. In der Einzelansicht stehen Original und Nachbau nebeneinander, beide gleich gezeichnet; ein Knopf übernimmt den Plan in die KREMLAS-App, damit man die Suche fortsetzen oder einen Raum verschieben kann.",
     "In total, KREMLAS has rebuilt 9,300 floor plans of the collection in this way (8,991 flats and 309 houses); 5,033 of them are valid and 6,093 work. In the single view, original and rebuild stand side by side, both drawn the same way; a button transfers the plan into the KREMLAS app so that the search can be continued or a room moved.")}
""")

    # 10 --------------------------------------------------------------- Grenzen
    inhalt += abschnitt("grenzen", "Grenzen und was noch offen ist", "Limitations and what is still open", f"""
  {P("Die Konzeptstudie ist eine Entwurfsskizze im Vorentwurfsstand. Das heißt:", "The concept study is a design sketch at preliminary design stage. This means:")}
  <ul class="plain"><li>{L("<b>Nicht nachgewiesen.</b> Statik, Brandschutz, Schallschutz und Haustechnik sind nicht nachgewiesen.", "<b>Not verified.</b> Structure, fire protection, sound insulation and building services are not verified.")}</li><li>{L("<b>Von Hand geprüft.</b> Bad- und WC-Maße wurden von Hand geprüft. Einen automatischen Test der Pläne gibt es nicht; geprüft werden die Flächen.", "<b>Checked by hand.</b> Bathroom and WC dimensions were checked by hand. There is no automatic test of the plans; the areas are checked.")}</li><li>{L("<b>Kein Generator.</b> Die sechs Varianten sind beschrieben, nicht aus Regeln erzeugt. Ein echter Generator ist noch zu entwickeln; die Datensätze und der Flächennachweis wären Vorlage und Prüfer.", "<b>No generator.</b> The six variants are described, not generated from rules. Developing a real generator remains an open task; the data sets and the area check would serve as templates and checker.")}</li><li>{L("<b>Keller fehlt.</b> Der Grundriss des Kellergeschosses fehlt noch; der Eingabeplan verweist auf ihn als „gesondert“.", "<b>Basement missing.</b> The basement floor plan is still missing; the submission drawing refers to it as “separate”.")}</li><li>{L("<b>Atlas ohne Originalpläne.</b> Die Diagramme der 20 Referenzen sind abstrahiert und nicht maßstäblich. Für eine Veröffentlichung müssten die Pläne aus den Primärquellen neu gezeichnet werden.", "<b>Atlas without original plans.</b> The diagrams of the 20 references are abstracted and not to scale. For publication the plans would have to be redrawn from primary sources.")}</li><li>{L("<b>Sammlung noch nicht ausgewertet.</b> Die Sammlung ist aufbereitet, aber noch nicht inhaltlich analysiert. In WCs findet der Furnisher nur in 37 % der Fälle Platz; die Fenster des Nachbaus setzt eine einfache Regel, nicht die Quelle.", "<b>Collection not yet analysed.</b> The collection is prepared, but its content has not yet been analysed. In WCs the furnisher finds space in only 37% of cases; the windows of the rebuild are set by a simple rule, not taken from the source.")}</li></ul>
  {P("Offen sind außerdem eine Bewertung der Varianten nach den Kriterien des Atlas – je Szenario statt einer pauschalen Note – und weitere offene Sammlungen wie ModRes und CubiCasa5K.",
     "Also still open are an assessment of the variants by the atlas criteria – per scenario instead of a blanket grade – and further open collections such as ModRes and CubiCasa5K.", "klein")}""")

    # 11 --------------------------------------------------------------- Planung
    inhalt += abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?", f"""
  {lehre("Die Organisation entscheidet, nicht die Hülle.", "Organisation decides, not the envelope.",
         "Bei gleichem Umriss, gleichem Treppenhaus und fast gleicher Fläche entfallen 71 bis 87 % der Wohnfläche ohne Balkon auf Aufenthaltsräume. Das Verhältnis Wohnen : Neben ist eine einfache Zahl, mit der man frühe Varianten schnell vergleichen kann.",
         "With the same outline, the same staircase and almost the same area, habitable rooms take up between 71 and 87% of the living area excluding the balcony. The ratio living : ancillary is a simple number for comparing early variants quickly.")}
  {lehre("Offen heißt nicht flexibel.", "Open does not mean flexible.",
         "Offenheit, Polyvalenz, Transformierbarkeit und Anpassbarkeit sind verschiedene Dinge. Ob ein Grundriss passt, sollte man für konkrete Szenarien prüfen, etwa ältere Kinder oder Arbeit zu Hause, statt ihm eine einzige Flexibilitätsnote zu geben.",
         "Openness, polyvalence, transformability and adaptability are different things. Whether a floor plan fits should be tested for concrete scenarios, such as older children or working from home, instead of giving it a single flexibility grade.")}
  {lehre("Ein Datensatz hält alle Pläne zusammen.", "One data set keeps all drawings together.",
         "Wenn Grundriss, Flächentabelle, 3D-Modell, Schnitte und Eingabeplan aus denselben Zahlen entstehen, können sie nicht auseinanderlaufen: Eine Änderung an einer Wand erscheint in allen Darstellungen. Ob die Wand richtig sitzt, muss man trotzdem prüfen.",
         "If floor plan, area table, 3D model, sections and submission drawing are all generated from the same numbers, they cannot drift apart: a change to a wall shows up in every drawing. Whether the wall is in the right place still has to be checked.")}
  {lehre("Mit KI entwerfen heißt: an der Stelle im Plan sagen, was besser werden soll.", "Designing with AI means saying, at the spot in the plan, what should improve.",
         "Kommentare im Grundriss waren das wichtigste Werkzeug im Dialog mit dem Sprachmodell. Prüfen bleibt Aufgabe der Planenden: Normmaße, Barrierefreiheit und Höhen müssen nachgesehen werden – der zu niedrige Hauseingang fiel erst im 3D-Modell auf.",
         "Comments in the floor plan were the most important tool in the dialogue with the language model. Checking remains the planners’ job: standard dimensions, accessibility and heights have to be verified – the too-low building entrance only became apparent in the 3D model.")}
  {lehre("Echte Grundrisse als Maßstab.", "Real floor plans as a benchmark.",
         "12.980 einheitlich gezeichnete Wohnungen mit Raumgraph sind eine Grundlage, um eigene Entwürfe mit gebauten zu vergleichen und Generatoren an echten Aufgaben zu messen.",
         "12,980 uniformly drawn flats with room graphs are a basis for comparing one’s own designs with built ones and for measuring generators on real tasks.")}""")

    quellen = [
        (L("DIN 18040-2:2011-09, Barrierefreies Bauen – Planungsgrundlagen – Teil 2: Wohnungen. Berlin: DIN.",
           "DIN 18040-2:2011-09, Barrierefreies Bauen – Planungsgrundlagen – Teil 2: Wohnungen (accessible building, part 2: dwellings). Berlin: DIN."), None),
        (L("DIN 18022:2007-02, Küche, Bad und WC im Wohnungsbau – Planungsgrundlagen (zurückgezogen).",
           "DIN 18022:2007-02, Küche, Bad und WC im Wohnungsbau – Planungsgrundlagen (kitchen, bathroom and WC in housing; withdrawn)."), None),
        (L("Verordnung zur Berechnung der Wohnfläche (Wohnflächenverordnung – WoFlV) vom 25. November 2003, BGBl. I S. 2346.",
           "Verordnung zur Berechnung der Wohnfläche (Wohnflächenverordnung – WoFlV, floor area ordinance) of 25 November 2003, BGBl. I p. 2346."), "https://www.gesetze-im-internet.de/woflv/"),
        (L("Musterbauordnung (MBO), Fassung November 2002 mit späteren Änderungen, § 6 Abstandsflächen und § 50 Barrierefreies Bauen.",
           "Musterbauordnung (MBO, model building code), version of November 2002 with later amendments, § 6 setback areas and § 50 accessible building."), "https://www.bauministerkonferenz.de/"),
        ("Standfest, M., Franzen, M., Schröder, Y., Gonzalez Medina, L., Villanueva Hernandez, Y., Buck, J. H., Tan, Y.-L., Niedzwiecka, M. &amp; Colmegna, R. (2022): "
         "Swiss Dwellings: A large dataset of apartment models including aggregated geolocation-based simulation results covering viewshed, natural light, traffic noise, centrality and geometric analysis. Version 3.0.0. Zenodo, CC BY 4.0.",
         "https://doi.org/10.5281/zenodo.7788422"),
        (L("SpatialTimber-Furnisher, Bauhaus-Universität Weimar, Professur Informatik in der Architektur und Urbanistik.",
           "SpatialTimber Furnisher, Bauhaus-Universität Weimar, Chair for Informatics in Architecture and Urbanism."), "https://github.com/Bauhaus-InfAU/SpatialTimber-Furnisher"),
        ("Kohonen, T. (1982): Self-organized formation of topologically correct feature maps. <i>Biological Cybernetics</i> 43, 59–69.", "https://doi.org/10.1007/BF00337288"),
        ("Donath, D., König, R. &amp; Petzold, F. (Hrsg./eds.) (2012): <i>KREMLAS.</i> Weimar: Verlag der Bauhaus-Universität, urn:nbn:de:gbv:wim2-20120509-16504.", None),
    ]

    nav = [("aufgabe", "Aufgabe", "Task"), ("varianten", "Sechs Varianten", "Six variants"), ("kennzahl", "Wohnen : Neben", "Living : ancillary"),
           ("programm", "Daten und Dialog", "Data and dialogue"), ("haus", "Haus und Eingabeplan", "Building and drawing"),
           ("atlas", "Forschungsatlas", "Research atlas"), ("sammlung", "Sammlung", "Collection"), ("nachbau", "KREMLAS-Nachbau", "KREMLAS rebuild"),
           ("grenzen", "Grenzen", "Limitations"), ("planung", "Planung", "Planning"), ("quellen", "Quellen", "Sources")]

    html = seite(
        doku_id="zweispaenner",
        titel=("Konzeptstudie Zweispänner einfach erklärt", "The two-flats-per-landing concept study explained simply"),
        kicker=("Konzeptstudie Zweispänner · einfach erklärt", "Two-flats-per-landing concept study · explained simply"),
        lead=("Wie verschieden lässt sich dieselbe Familienwohnung von rund 90 m² organisieren, wenn Hülle, Treppenhaus und Fläche gleich bleiben? Die Konzeptstudie zeigt sechs Antworten, macht daraus ein ganzes Haus mit Eingabeplan und stellt ihnen eine Sammlung von 12.980 echten Grundrissen gegenüber.",
              "How differently can the same family flat of about 90 m² be organised if envelope, staircase and area stay the same? The concept study shows six answers, turns them into a whole building with a submission drawing, and sets them against a collection of 12,980 real floor plans."),
        beschreibung=("Einfach erklärt: sechs Grundrisse derselben Wohnung im Zweispänner, die Kennzahl Wohnen : Neben, vom Datensatz zum Eingabeplan, Forschungsatlas, Grundrisssammlung und KREMLAS-Nachbau.",
                      "Explained simply: six floor plans of the same flat, the living : ancillary ratio, from data set to submission drawing, research atlas, floor plan collection and KREMLAS rebuild."),
        knoepfe=[("/lab/grundrissstudie/", "Konzeptstudie ausprobieren", "Try the concept study"),
                 ("/lab/grundrissstudie/sammlung.html", "Sammlung öffnen", "Open the collection")],
        nav=nav,
        inhalt=DEFS + inhalt,
        quellen=quellen,
        css_extra=CSS_EXTRA,
    )
    meta = {
        "titel": {"de": "Konzeptstudie Zweispänner einfach erklärt", "en": "The two-flats-per-landing concept study explained simply"},
        "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
        "ziel": {"de": "Einfach erklärt, mit Schaubildern: sechs Varianten derselben Wohnung, Wohnen : Neben, Daten statt Zeichnung, Haus und Eingabeplan, Forschungsatlas, Grundrisssammlung und KREMLAS-Nachbau.",
                 "en": "Explained simply, with diagrams: six variants of the same flat, living : ancillary, data instead of drawing, building and submission drawing, research atlas, floor plan collection and KREMLAS rebuild."},
        "cover": "img/zweispaenner/zs_plan_v0.webp",
    }
    schreibe(ORDNER, html, meta)


if __name__ == "__main__":
    baue()
