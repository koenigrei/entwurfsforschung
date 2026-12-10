"""Aufruf: python kremlas/werkzeuge/erklaert_bauen.py  →  kremlas/erklaert/index.html
Erzeugt entwurfsforschung/kremlas/erklaert/index.html: „So funktioniert KREMLAS“ (DE/EN), eigenständig und eingebettet in lab/doku/#kremlas.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import math, os, sys

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "erklaert", "index.html")


def L(de, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} lang="de">{de}</{tag}><{tag}{c} lang="en">{en}</{tag}>'


def T(de, en, x, y, cls="tx", anchor="middle", extra=""):
    """SVG-Text in beiden Sprachen."""
    return (f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" {extra} lang="de">{de}</text>'
            f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" {extra} lang="en">{en}</text>')


def feder(x1, y1, x2, y2, n=6, a=3.2):
    """Zickzack-Feder zwischen zwei Punkten."""
    dx, dy = x2 - x1, y2 - y1
    l = math.hypot(dx, dy) or 1
    ux, uy = dx / l, dy / l
    nx, ny = -uy, ux
    pts = [(x1, y1)]
    for i in range(1, 2 * n):
        t = i / (2 * n)
        s = a if i % 2 else -a
        pts.append((x1 + dx * t + nx * s, y1 + dy * t + ny * s))
    pts.append((x2, y2))
    return '<polyline class="sp" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>'


# ------------------------------------------------------------------ Räume des Beispiels (Feld 10..150 × 10..120, ~14,5 px je Meter)
NAMEN = {"W": ("Wohnen", "Living"), "E": ("Eltern", "Bedroom"), "K": ("Küche", "Kitchen"), "F": ("Flur", "Hall"),
         "B": ("Bad", "Bath"), "Z": ("Zimmer", "Room")}
PLAN = {"W": (10, 10, 85, 78), "E": (10, 78, 85, 120), "K": (85, 10, 150, 39), "F": (85, 39, 107, 120),
        "B": (107, 39, 150, 68), "Z": (107, 68, 150, 120)}
# Packung: Rechtecke fester (kleinerer) Fläche, x, y, b, h
START = {"W": (30, 30, 52, 52), "E": (22, 70, 54, 34), "F": (70, 40, 14, 52), "K": (76, 16, 46, 22), "B": (128, 30, 26, 24), "Z": (96, 90, 32, 32)}
WEG = {"W": (16, 16, 52, 52), "K": (98, 14, 46, 22), "E": (16, 82, 54, 34), "F": (78, 48, 14, 52), "Z": (112, 82, 32, 32), "B": (104, 44, 26, 24)}
FED = {"W": (14, 14, 60, 58), "K": (84, 14, 52, 24), "F": (80, 44, 16, 60), "B": (104, 44, 30, 24), "Z": (104, 76, 34, 34), "E": (14, 80, 60, 34)}
FEDERN = [((74, 26), (84, 26)), ((74, 58), (80, 58)), ((74, 94), (80, 94)), ((96, 56), (104, 56)), ((96, 92), (104, 92))]
FELD = '<rect class="feld" x="10" y="10" width="140" height="110"/>'


def rechtecke(d, cls="r"):
    return "".join(f'<rect class="{cls}" x="{x}" y="{y}" width="{b}" height="{h}"/>' for x, y, b, h in d.values())


def buchst(d):
    return "".join(f'<text class="bu" x="{x + b / 2}" y="{y + h / 2 + 3.5}" text-anchor="middle">{k}</text>' for k, (x, y, b, h) in d.items())


def schnitt(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return (x1, y1, x2 - x1, y2 - y1) if x2 > x1 and y2 > y1 else None


def bild_start():
    s = FELD + rechtecke(START)
    ks = list(START)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            c = schnitt(START[ks[i]], START[ks[j]])
            if c:
                s += f'<rect class="ov" x="{c[0]}" y="{c[1]}" width="{c[2]}" height="{c[3]}"/>'
    s += '<rect class="ov" x="150" y="30" width="4" height="24"/><rect class="ov" x="96" y="120" width="32" height="2"/>'
    return s + buchst(START)


def bild_weg():
    return FELD + rechtecke(START, "gh") + rechtecke(WEG) + buchst(WEG)   # gestrichelt: Lage vorher


def bild_federn():
    return FELD + rechtecke(FED) + "".join(feder(*a, *b, n=3, a=2.6) for a, b in FEDERN) + buchst(FED)


def plan_raeume():
    return "".join(f'<rect class="pr" x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}"/>' for x1, y1, x2, y2 in PLAN.values())


WAENDE_VOLL = ('<path class="wi" d="M85 10 V120 M85 39 H150 M10 78 H85 M107 39 V120 M107 68 H150"/>'
               '<rect class="wa" x="10" y="10" width="140" height="110"/>')
WAENDE_TUER = ('<path class="wi" d="M85 10 V19 M85 29 V52 M85 62 V94 M85 104 V120 M85 39 H150 M10 78 H85 M107 39 V48 M107 58 V88 M107 98 V120 M107 68 H150"/>'
               '<path class="wa" d="M90 120 H10 V10 H150 V120 H102"/>')
TUEREN = [(85, 19, 85, 29), (85, 52, 85, 62), (85, 94, 85, 104), (107, 48, 107, 58), (107, 88, 107, 98), (90, 120, 102, 120)]


def bild_plan():
    return plan_raeume() + WAENDE_VOLL + buchst({k: (x1, y1, x2 - x1, y2 - y1) for k, (x1, y1, x2, y2) in PLAN.items()})


def namen(gross=False):
    s = ""
    for k, (x1, y1, x2, y2) in PLAN.items():
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 + 3
        if k == "F":
            s += T(*NAMEN[k], cx + 3, cy, "nm", extra=f'transform="rotate(-90 {cx} {cy})"')
        else:
            s += T(*NAMEN[k], cx, cy, "nm")
    return s


def bild_tueren():
    s = plan_raeume() + WAENDE_TUER
    for x1, y1, x2, y2 in TUEREN:
        s += f'<line class="tu" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    return s + namen()


def svg(inhalt, vb="0 0 160 130", label="", breite=None):
    """breite: Diagramm in natürlicher Größe (Schrift wie im Text), auf schmalen Bildschirmen seitlich scrollbar."""
    breite = round(breite * 1.3) if breite else None   # Schrift im Diagramm etwa so groß wie der Text
    w = f' width="{breite}" style="width:{breite}px;max-width:none"' if breite else ""
    return f'<svg viewBox="{vb}" role="img" aria-label="{label}"{w}>{inhalt}</svg>'


SPITZE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
          '<marker id="spitze" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          '<path d="M0 0 L10 5 L0 10 z" class="spf"/></marker>'
          '<marker id="spitzer" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          '<path d="M0 0 L10 5 L0 10 z" class="spr"/></marker></defs></svg>')

# ------------------------------------------------------------------ Programm als Graph
GRAPH_POS = {"W": (60, 50), "K": (150, 36), "F": (120, 112), "E": (40, 150), "B": (205, 110), "Z": (190, 170), "eing": (120, 190)}
FLAECHE = {"W": 24, "E": 14, "Z": 11, "K": 9, "F": 8, "B": 6}
KANTEN = [("W", "K"), ("W", "F"), ("F", "E"), ("F", "B"), ("F", "Z"), ("F", "eing")]


def bild_graph():
    s = ""
    for a, b in KANTEN:
        (x1, y1), (x2, y2) = GRAPH_POS[a], GRAPH_POS[b]
        s += f'<line class="ka" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>'
    for k, (x, y) in GRAPH_POS.items():
        if k == "eing":
            s += f'<rect class="eg" x="{x - 7}" y="{y - 7}" width="14" height="14" transform="rotate(45 {x} {y})"/>'
            s += T("Eingang", "Entrance", x, y + 22, "kl")
            continue
        r = 9 + 3.4 * math.sqrt(FLAECHE[k])
        s += f'<circle class="kn" cx="{x}" cy="{y}" r="{r:.1f}"/>'
        s += T(NAMEN[k][0], NAMEN[k][1], x, y - 1, "nm")
        s += f'<text class="kl" x="{x}" y="{y + 11}" text-anchor="middle">{FLAECHE[k]} m²</text>'
    return s


# ------------------------------------------------------------------ Kollision und Feder im Detail
def bild_kollision():
    s = '<rect class="r" x="14" y="24" width="56" height="46"/><rect class="r" x="54" y="36" width="40" height="40"/>'
    s += '<rect class="ov" x="54" y="36" width="16" height="34"/>'
    s += '<line class="ar" x1="44" y1="48" x2="24" y2="48" marker-end="url(#spitze)"/><line class="ar" x1="80" y1="60" x2="100" y2="60" marker-end="url(#spitze)"/>'
    s += T("vorher: Überlappung", "before: overlap", 58, 100, "k9")
    s += '<line class="ar" x1="122" y1="52" x2="146" y2="52" marker-end="url(#spitze)"/>'
    s += '<rect class="r" x="162" y="24" width="56" height="46"/><rect class="r" x="218" y="30" width="30" height="53"/>'
    s += T("nachher: getrennt,", "after: apart,", 208, 100, "k9") + T("schmaler, gleiche Fläche", "narrower, same area", 208, 113, "k9")
    return s


def bild_feder():
    s = '<rect class="r" x="10" y="28" width="44" height="42"/><rect class="r" x="80" y="34" width="36" height="36"/>'
    s += feder(54, 52, 80, 52, n=4, a=4)
    s += T("Nachbarn sollen", "neighbours should", 63, 92, "k9") + T("sich berühren", "touch", 63, 105, "k9")
    s += '<line class="ar" x1="128" y1="52" x2="152" y2="52" marker-end="url(#spitze)"/>'
    s += '<rect class="r" x="166" y="28" width="44" height="42"/><rect class="r" x="210" y="34" width="36" height="36"/>'
    s += '<line class="tu" x1="210" y1="44" x2="210" y2="60"/>'
    s += T("gemeinsame Wand", "shared wall", 206, 92, "k9") + T("mit Tür", "with a door", 206, 105, "k9")
    return s


# ------------------------------------------------------------------ Evolution: Kreislauf
def mini(dx, dy, d, sk=0.36):
    s = f'<g transform="translate({dx} {dy}) scale({sk})">' + FELD + rechtecke(d) + "</g>"
    return s


def bild_kreislauf():
    s = ""
    kaesten = [(20, 20, "Eltern", "Parents", "die besten Pläne", "the best plans"),
               (250, 20, "Kinder", "Children", "mischen und verändern", "mix and vary"),
               (250, 160, "Entwickeln", "Develop", "wegschieben, Federn", "push apart, springs"),
               (20, 160, "Bewerten", "Score", "Regeln geprüft, Auslese", "rules checked, selection")]
    for x, y, a, b, c, d in kaesten:
        s += f'<rect class="kast" x="{x}" y="{y}" width="190" height="96" rx="10"/>'
        s += T(a, b, x + 14, y + 24, "kt", "start") + T(c, d, x + 14, y + 42, "kl", "start")
    s += mini(28, 62, FED, 0.30) + mini(80, 62, WEG, 0.30) + mini(132, 62, FED, 0.30)
    s += mini(258, 62, START, 0.30) + mini(310, 62, WEG, 0.30) + mini(362, 62, START, 0.30)
    s += mini(258, 202, WEG, 0.30) + mini(310, 202, FED, 0.30) + mini(362, 202, WEG, 0.30)
    s += mini(28, 202, FED, 0.30) + mini(80, 202, WEG, 0.30)
    s += '<g transform="translate(132 202) scale(0.30)">' + FELD + rechtecke(START) + '<line class="xx" x1="20" y1="20" x2="140" y2="110"/><line class="xx" x1="140" y1="20" x2="20" y2="110"/></g>'
    s += '<line class="ar" x1="214" y1="68" x2="244" y2="68" marker-end="url(#spitze)"/>'
    s += '<line class="ar" x1="345" y1="120" x2="345" y2="154" marker-end="url(#spitze)"/>'
    s += '<line class="ar" x1="246" y1="208" x2="216" y2="208" marker-end="url(#spitze)"/>'
    s += '<line class="ar" x1="115" y1="156" x2="115" y2="122" marker-end="url(#spitze)"/>'
    s += T("immer wieder, Generation für Generation", "again and again, generation after generation", 230, 145, "kl")
    return s


def bild_gene():
    farbe = {"W": 0, "K": 1, "F": 2, "B": 3, "Z": 4, "E": 5}
    def reihe(y, folge, hl=None):
        out = ""
        for i, k in enumerate(folge):
            c = "gn hl" if hl and hl[0] <= i < hl[1] else "gn"
            out += f'<rect class="{c}" x="{90 + i * 34}" y="{y}" width="30" height="24" rx="4"/><text class="bu" x="{105 + i * 34}" y="{y + 16}" text-anchor="middle">{k}</text>'
        return out
    s = T("Elter A", "Parent A", 80, 30, "kl", "end") + reihe(14, "WKFBZE")
    s += T("Elter B", "Parent B", 80, 64, "kl", "end") + reihe(48, "WKFBZE", (2, 4))
    s += T("Kind", "Child", 80, 112, "kl", "end") + reihe(96, "WKFBZE", (2, 4))
    s += T("Lage von F und B aus B, der Rest aus A", "position of F and B from B, the rest from A", 192, 140, "kl")
    return s


# ------------------------------------------------------------------ Viele kurze Läufe
def bild_laeufe():
    s = T("Zeitbudget: 10 s je Raum (30–300 s)", "Time budget: 10 s per room (30–300 s)", 10, 16, "kt", "start")
    x = 10
    breiten = [62, 48, 70, 55, 66, 40]
    for i, b in enumerate(breiten):
        letzte = i == len(breiten) - 1
        s += f'<rect class="{"lauf ok" if letzte else "lauf"}" x="{x}" y="30" width="{b}" height="26" rx="5"/>'
        s += f'<rect class="rep" x="{x + b - 12}" y="30" width="12" height="26" rx="3"/>'
        x += b + 4
    s += T("gültig: fertig", "valid: done", x - 22, 74, "kl")
    s += f'<rect class="rest" x="{x}" y="30" width="{580 - x}" height="26" rx="5"/>'
    s += T("übriges Budget wird nicht gebraucht", "remaining budget not needed", (x + 580) / 2, 47, "kl")
    s += f'<rect class="lauf" x="10" y="92" width="24" height="12" rx="3"/>' + T("ein Lauf: 100 Generationen, neue Saat", "one run: 100 generations, new seed", 40, 102, "kl", "start")
    s += f'<rect class="rep" x="290" y="92" width="12" height="12" rx="3"/>' + T("Reparatur am Laufende", "repair at the end of the run", 308, 102, "kl", "start")
    s += f'<rect class="lauf ok" x="470" y="92" width="24" height="12" rx="3"/>' + T("Treffer", "hit", 500, 102, "kl", "start")
    return s


def bild_server():
    s = T("Browser: KREMLAS", "Browser: KREMLAS", 10, 26, "kt", "start")
    s += T("Server: exakter Löser", "Server: exact solver", 10, 76, "kt", "start")
    x = 170
    for b in (60, 52, 66, 58):
        s += f'<rect class="lauf" x="{x}" y="12" width="{b}" height="22" rx="5"/>'
        x += b + 4
    s += '<line class="dz" x1="230" y1="40" x2="230" y2="96"/>' + T("nach 3 s ohne Treffer", "after 3 s without a hit", 230, 112, "kl")
    s += '<rect class="srv" x="230" y="62" width="150" height="22" rx="5"/>'
    s += '<rect class="lauf ok" x="380" y="62" width="22" height="22" rx="5"/>'
    s += '<line class="ar" x1="391" y1="60" x2="391" y2="40" marker-end="url(#spitze)"/>'
    s += T("KREMLAS prüft den Plan; der erste gültige zählt", "KREMLAS checks the plan; the first valid one counts", 412, 77, "kl", "start")
    return s


# ------------------------------------------------------------------ Was nicht geklappt hat: Abweichung vom Ausgangsstand
VERSUCHE = [
    ("Ruin & Recreate: verletzte Räume neu setzen", "Ruin & Recreate: re-place violating rooms", 1.5, "b"),
    ("Stochastic Ranking statt Strafsumme", "Stochastic ranking instead of penalty sum", 1.8, "b"),
    ("Wettlauf: 8 Starts, schlechtere Hälfte weg", "Race: 8 starts, drop the worse half", -1.0, "b"),
    ("weniger Eltern reparieren (2 statt 3)", "repair fewer parents (2 instead of 3)", -1.5, "b"),
    ("einen Raum in die größte Restfläche ziehen", "drag one room into the largest free space", -2.2, "b"),
    ("noch kürzere Läufe (50 Generationen)", "even shorter runs (50 generations)", -3.1, "b"),
    ("doppelt so viele Reparaturversuche", "twice as many repair attempts", -3.4, "b"),
    ("mehr Eltern reparieren (10 statt 3)", "repair more parents (10 instead of 3)", -6.6, "b"),
    ("Löser: Zeittafel-Schlussregel", "Solver: timetable reasoning", -3.2, "s"),
    ("Löser: Flächen-Schlussregel", "Solver: energetic reasoning", -4.6, "s"),
]


def bild_versuche():
    x0, sk, zh = 470, 22, 26      # Nulllinie, px je Prozentpunkt, Zeilenhöhe
    oben = 30
    s = ""
    n = len(VERSUCHE)
    unten = oben + n * zh + 8
    s += f'<rect class="rausch" x="{x0 - 3.4 * sk}" y="{oben - 8}" width="{3.4 * sk * 1.5}" height="{unten - oben + 8}"/>'
    for i, (de, en, w, art) in enumerate(VERSUCHE):
        y = oben + i * zh + (10 if art == "s" else 0)
        s += T(de, en, x0 - 6.6 * sk - 44, y + 13, "kl", "end")
        x, b = (x0, w * sk) if w >= 0 else (x0 + w * sk, -w * sk)
        cls = "pos" if w >= 0 else "neg"
        txt = f"{w:+.1f}".replace("-", "−")
        s += f'<rect class="{cls}" x="{x:.1f}" y="{y + 3}" width="{b:.1f}" height="14" rx="3"><title>{txt} Pp.</title></rect>'
        tx = x0 + w * sk + (6 if w >= 0 else -6)
        s += f'<text class="wz" x="{tx:.1f}" y="{y + 14}" text-anchor="{"start" if w >= 0 else "end"}" lang="de">{txt.replace(".", ",")}</text>'
        s += f'<text class="wz" x="{tx:.1f}" y="{y + 14}" text-anchor="{"start" if w >= 0 else "end"}" lang="en">{txt}</text>'
    yt = oben + 8 * zh + 2
    s += f'<line class="trenn" x1="10" y1="{yt}" x2="{x0 + 5 * sk}" y2="{yt}"/>'
    s += f'<line class="null" x1="{x0}" y1="{oben - 10}" x2="{x0}" y2="{unten + 10}"/>'
    xs = x0 + 3.4 * sk
    s += f'<line class="schw" x1="{xs}" y1="{oben - 14}" x2="{xs}" y2="{unten + 10}"/>'
    s += T("nötig für einen Gewinn: +3,4", "needed to count as a gain: +3.4", xs, oben - 18, "kl")
    s += T("0 = Ausgangsstand", "0 = baseline", x0 - 3, unten + 24, "kl", "start")
    for v in (-6, -4, -2):
        s += f'<text class="ax" x="{x0 + v * sk}" y="{unten + 24}" text-anchor="middle">{str(v).replace("-", "−")}</text>'
    return s, unten + 34


# ------------------------------------------------------------------ Seite
CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#000000);--ink:light-dark(#141416,#f2f2f3);--ink2:light-dark(#4a4a52,#b9b9c0);--muted:light-dark(#767680,#8a8a92);--line:light-dark(#dedee2,#2a2a2e);--soft:light-dark(#f4f4f7,#0f0f12);--blue:light-dark(#4649e1,#9ea0f3);--blueSoft:light-dark(#ececfd,#16173a);--blue2:light-dark(#d9dbfb,#23255a);--red:light-dark(#c8410b,#ff8a5c);--redSoft:light-dark(#fdeee6,#2e150b);--grey:light-dark(#9a9aa3,#6c6c74);--room:light-dark(#f1f1f5,#17171c)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
html[lang=de] [lang=en]:not(html){display:none!important}
html[lang=en] [lang=de]:not(html){display:none!important}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Geist",system-ui,sans-serif;overflow-x:clip}
a{color:var(--blue)}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px);border-bottom:1px solid var(--line)}
.wrap{max-width:1180px;margin:0 auto}
h1{font-weight:300;font-size:clamp(30px,4.4vw,50px);line-height:1.06;letter-spacing:-.02em;margin:0 0 14px;text-wrap:balance;max-width:22ch}
h2{font-weight:300;font-size:clamp(26px,3.2vw,38px);line-height:1.1;letter-spacing:-.02em;margin:0 0 12px;text-wrap:balance}
h3{font-weight:600;font-size:17px;margin:0 0 6px}
p{margin:0 0 12px;max-width:70ch}
.lead{font-size:18px;color:var(--ink2);max-width:64ch}
.meta{color:var(--muted);font-size:14px}
.klein{font-size:14px;color:var(--muted)}
.kopfzeile{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px}
.sprache{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;font-size:13px}
.sprache button{all:unset;cursor:pointer;padding:4px 12px;color:var(--muted)}
.sprache button[aria-pressed=true]{color:var(--ink);font-weight:600;background:var(--soft)}
.sprache button:focus-visible{outline:2px solid var(--blue);outline-offset:-2px}
.knoepfe{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.knopf{display:inline-block;border:1.5px solid var(--blue);color:var(--blue);background:transparent;border-radius:8px;padding:9px 16px;text-decoration:none;font-weight:600;font-size:15px}
.knopf:hover{background:var(--blueSoft)}
nav.scroll{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:2px;overflow-x:auto;padding:0 max(5vw,16px)}
nav.scroll a{flex:none;padding:13px 11px;color:var(--ink2);text-decoration:none;font-size:15px}
nav.scroll a:hover{color:var(--ink)}
.zwei{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(24px,4vw,56px);align-items:center}
.tafel{border:1px solid var(--line);border-radius:12px;padding:12px;margin:0;background:var(--bg)}
.tafel svg{display:block;width:100%;height:auto}
.tafel figcaption{font-size:14.5px;margin-top:8px;color:var(--ink2);line-height:1.4}
.tafel figcaption b{color:var(--ink);display:block;font-size:15.5px}
.weg{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:clamp(10px,2vw,24px);align-items:center;margin-top:18px}
.pfeil{font-size:30px;font-weight:300;color:var(--blue);text-align:center;line-height:1}
.film{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-top:18px}
.film .tafel{padding:8px}
.film .n{font-family:"Geist Mono",ui-monospace,monospace;font-size:13px;color:var(--blue)}
.paar2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:14px;margin-top:16px}
.card{border:1px solid var(--line);border-radius:10px;padding:16px}
.card p{font-size:15px;color:var(--ink2);margin:6px 0 0}
.card .ico{display:block;width:44px;height:44px;margin-bottom:8px}
.card .ico svg{width:100%;height:100%}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip{font-size:13.5px;padding:3px 10px;border-radius:999px;border:1px solid var(--line);color:var(--ink2)}
.chip b{font-weight:600;color:var(--ink)}
.chip.neg{border-color:var(--red)}
.rows{display:grid;gap:10px;margin-top:6px}
.schritte{margin:10px 0 0;padding-left:1.4em;display:grid;gap:6px;max-width:62em}
.schritte li::marker{color:var(--blue);font-weight:600}
.row{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;font-size:15px}
.bar{height:14px;background:var(--soft);border-radius:8px;overflow:hidden}
.bar span{display:block;height:100%;background:var(--blue);border-radius:8px}
.row .w{font-size:14px;color:var(--muted);text-align:right;font-variant-numeric:tabular-nums}
.row.neu .lab{font-weight:600}
.lehre{border-left:3px solid var(--blue);padding:2px 0 2px 14px;margin:14px 0}
.lehre p{color:var(--ink2);margin:4px 0 0}
.lehre b{color:var(--ink)}
ul.plain{padding-left:18px;margin:6px 0}
ul.plain li{margin:6px 0;color:var(--ink2);max-width:80ch}
ul.plain li b{color:var(--ink)}
.quellen li{font-size:15px}
footer{padding:28px max(5vw,16px);color:var(--muted);font-size:14px}
footer p{max-width:90ch}
/* SVG */
svg text{font-family:"Geist",system-ui,sans-serif}
.feld{fill:none;stroke:var(--grey);stroke-width:1.4;stroke-dasharray:4 3}
.r{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.3;fill-opacity:.8}
.gh{fill:none;stroke:var(--grey);stroke-width:.9;stroke-dasharray:2 2}
.ov{fill:var(--red);fill-opacity:.45;stroke:var(--red);stroke-width:1}
.bu{font-size:10px;font-weight:600;fill:var(--ink)}
.pr{fill:var(--room)}
.wi{stroke:var(--ink);stroke-width:1.6;fill:none}
.wa{stroke:var(--ink);stroke-width:3.2;fill:none}
.tu{stroke:var(--blue);stroke-width:3;stroke-linecap:round}
.nm{font-size:8.5px;fill:var(--ink)}
.kl{font-size:11px;fill:var(--ink2)}
.k9{font-size:9.5px;fill:var(--ink2)}
.kt{font-size:13px;font-weight:600;fill:var(--ink)}
.sp{fill:none;stroke:var(--blue);stroke-width:1.3}
.ar{stroke:var(--blue);stroke-width:1.6}
.spf{fill:var(--blue)}
.spr{fill:var(--red)}
.ka{stroke:var(--blue);stroke-width:1.6}
.kn{fill:var(--bg);stroke:var(--blue);stroke-width:1.6}
.eg{fill:var(--blue)}
.kast{fill:none;stroke:var(--line);stroke-width:1.2}
.xx{stroke:var(--red);stroke-width:5}
.gn{fill:var(--soft);stroke:var(--grey);stroke-width:1}
.gn.hl{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.6}
.lauf{fill:var(--soft);stroke:var(--grey);stroke-width:1}
.lauf.ok{fill:var(--blue);stroke:var(--blue)}
.rep{fill:var(--blue2)}
.rest{fill:none;stroke:var(--line);stroke-dasharray:4 3}
.srv{fill:var(--soft);stroke:var(--blue);stroke-width:1.2;stroke-dasharray:5 3}
.dz{stroke:var(--grey);stroke-dasharray:3 3}
.rausch{fill:var(--soft)}
.pos{fill:var(--blue)}
.neg{fill:var(--red)}
.wz{font-size:11.5px;fill:var(--ink);font-variant-numeric:tabular-nums}
.ax{font-size:10.5px;fill:var(--muted)}
.null{stroke:var(--ink2);stroke-width:1.2}
.schw{stroke:var(--blue);stroke-width:1.4;stroke-dasharray:5 3}
.trenn{stroke:var(--line)}
.diag{overflow-x:auto}
.diag{max-width:100%}
/* eingebettet in die Dokumentation */
.eingebettet .sprache,.eingebettet nav.scroll,.eingebettet .ef-zurueck,.eingebettet .nur-allein{display:none!important}
.eingebettet body{overflow:hidden}
@media(max-width:900px){.zwei{grid-template-columns:minmax(0,1fr)}.film{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:620px){.film{grid-template-columns:repeat(2,minmax(0,1fr))}.weg{grid-template-columns:minmax(0,1fr)}.pfeil{transform:rotate(90deg)}.paar2{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr) 4.5em}.row .lab{grid-column:1/-1}}
"""

ICO = {
    "tuer": '<svg viewBox="0 0 44 44"><rect class="pr" x="4" y="8" width="17" height="28"/><rect class="pr" x="23" y="8" width="17" height="28"/><path class="wi" d="M22 8 V17 M22 27 V36"/><line class="tu" x1="22" y1="17" x2="22" y2="27"/></svg>',
    "ueber": '<svg viewBox="0 0 44 44"><rect class="r" x="4" y="8" width="22" height="22"/><rect class="r" x="17" y="16" width="22" height="22"/><rect class="ov" x="17" y="16" width="9" height="14"/></svg>',
    "breite": '<svg viewBox="0 0 44 44"><rect class="pr" x="6" y="6" width="32" height="32"/><rect class="wa" x="6" y="6" width="32" height="32" style="stroke-width:1.6"/><line class="ar" x1="10" y1="22" x2="34" y2="22" marker-start="url(#spitze)" marker-end="url(#spitze)"/></svg>',
    "flaeche": '<svg viewBox="0 0 44 44"><rect class="r" x="6" y="6" width="32" height="32"/><rect class="pr" x="6" y="36" width="32" height="2"/><text class="bu" x="22" y="25" text-anchor="middle">95 %</text></svg>',
}

laeufe_svg = svg(bild_laeufe(), "0 0 590 112", "Zeitleiste")
versuche_inhalt, versuche_h = bild_versuche()

STUFEN = [("KREMLAS, wie es war", "KREMLAS as it was", 74.5, False), ("+ Wände verschieben am Laufende", "+ shift walls at the end of a run", 82.0, False),
          ("+ kürzere Läufe", "+ shorter runs", 84.7, False), ("+ gründlichere Reparatur", "+ more thorough repair", 88.8, True),
          ("+ Server-Löser, ein Kern", "+ server solver, one core", 93.6, False), ("+ Löser ohne LP-Relaxation", "+ solver without LP relaxation", 96.1, False),
          ("+ Nachrechnung bei „unlösbar“", "+ re-solve after “infeasible”", 96.4, False),
          ("+ 10-cm-Raster im Löser", "+ 10 cm grid in the solver", 97.8, True)]
BEWOHNBAR = [("Kette wie oben", "Chain as above", 47.4, False), ("+ Bad breit genug in der Suche", "+ bathroom wide enough in the search", 64.3, False),
             ("+ Fassade im Server-Löser", "+ façade in the server solver", 70.3, False), ("+ selbst prüfen, zweiter Anlauf", "+ self-check, second attempt", 81.1, True)]
bewohnbar_html = "".join(
    f'<div class="row{" neu" if neu else ""}"><span class="lab">{L(de, en)}</span><div class="bar"><span style="width:{w}%"></span></div>'
    f'<span class="w">{L(f"{w:.1f}".replace(".", ","), f"{w:.1f}")} %</span></div>' for de, en, w, neu in BEWOHNBAR)
stufen_html = "".join(
    f'<div class="row{" neu" if neu else ""}"><span class="lab">{L(de, en)}</span><div class="bar"><span style="width:{w}%"></span></div>'
    f'<span class="w">{L(f"{w:.1f}".replace(".", ","), f"{w:.1f}")} %</span></div>' for de, en, w, neu in STUFEN)


def karte(de_t, en_t, de_p, en_p, chips):
    ch = "".join(f'<span class="chip{" neg" if neg else ""}">{L(a, b)}</span>' for a, b, neg in chips)
    return f'<div class="card"><h3>{L(de_t, en_t)}</h3><p lang="de">{de_p}</p><p lang="en">{en_p}</p><div class="chips">{ch}</div></div>'


FRUEHER = "".join([
    karte("Andere Raumformen als Gene", "Other room shapes as genes",
          "Jeder Raum darf Rechteck, L, T, Kreuz oder U werden; die Evolution wählt. Die Form muss dann zugleich mit der Lage gefunden werden, und das gelingt schlechter.",
          "Each room may become a rectangle, L, T, cross or U; evolution chooses. The shape must then be found together with the position, and that works less well.",
          [("Villa Malcontenta: <b>76 %</b> statt 93–99 % Ähnlichkeit", "Villa Malcontenta: <b>76%</b> instead of 93–99% similarity", True)]),
    karte("Inseln, die Pläne austauschen", "Islands that exchange plans",
          "Mehrere Populationen laufen nebeneinander und reichen ab und zu ihren besten Plan weiter. Sie laufen dann auf dieselben Grundrisse zu.",
          "Several populations run side by side and now and then pass on their best plan. They then converge on the same floor plans.",
          [("19 statt 18 Häuser: im Rauschen", "19 instead of 18 houses: within noise", False), ("gleiche Strategie: 13 statt 18", "same strategy: 13 instead of 18", True)]),
    karte("Start mit ähnlichen Grundrissen", "Starting from similar floor plans",
          "30 % der Startpläne kamen aus den ähnlichsten Wohnungen einer Sammlung von 7.890. Ähnliche Programme haben aber kaum ähnliche Anordnungen.",
          "30% of the starting plans came from the most similar flats in a collection of 7,890. But similar programmes rarely have similar arrangements.",
          [("62 / 54 / 63 statt 59 von 100 gültig", "62 / 54 / 63 instead of 59 of 100 valid", False)]),
    karte("Formgrammatik und Zonen", "Shape grammar and zones",
          "Erst ein Flurband und Zonen festlegen, dann packen. Für Büros und Schulen stark, für Wohnungen nimmt die feste Teilung der Packung den Spielraum.",
          "First lay out a corridor band and zones, then pack. Strong for offices and schools; for flats the fixed division takes away the packing's room to manoeuvre.",
          [("Wohnungen: 57 statt 60 von 100", "flats: 57 instead of 60 of 100", True), ("Büro: 3 von 3 statt 0", "office: 3 of 3 instead of 0", False)]),
    karte("Regeln am fertigen Plan", "Rules on the finished plan",
          "Tür herstellen, Wände fluchten, Flurstück einziehen: Solche Regeln bleiben sofort in einem örtlichen Minimum stecken. Zufällige kleine Änderungen sind in derselben Zeit besser.",
          "Create a door, align walls, insert a piece of corridor: such rules get stuck in a local minimum at once. Random small changes do better in the same time.",
          [("61 statt 67 bei zufälliger Suche", "61 instead of 67 with random search", True)]),
    karte("Erst Raumgruppen, dann Räume", "First room groups, then rooms",
          "KREMLAS packt zuerst Gruppen, dann die Räume in jeder Gruppe. Eine feste Gruppengrenze legt zu früh fest, wo Räume enden.",
          "KREMLAS first packs groups, then the rooms within each group. A fixed group boundary decides too early where rooms end.",
          [("Wohnungen: 52 statt 60 von 100", "flats: 52 instead of 60 of 100", True), ("Siza-Erdgeschosse: 26 statt 6 von 30", "Siza ground floors: 26 instead of 6 of 30", False)]),
    karte("Vorschläge aus der Literatur", "Proposals from the literature",
          "Von zwölf Vorschlägen haben wir sieben eingebaut, etwa schlechtere Zwischenstände annehmen, erst die Topologie auslegen, frische Zufallspläne, Räume schrittweise aufspalten. Keiner brachte im Mittel einen Gewinn.",
          "Of twelve proposals we built in seven, for example accepting worse intermediate states, laying out the topology first, fresh random plans, splitting rooms step by step. None brought a gain on average.",
          [("aufspalten: 58,0 statt 62,5 %", "splitting: 58.0 instead of 62.5%", True), ("Topologie zuerst: schadet", "topology first: harmful", True)]),
    karte("Gescheiterte Anordnungen merken", "Remembering failed arrangements",
          "Liegen Räume so wie in einem früher gescheiterten Lauf, könnte man den Lauf abbrechen. Erfolgreiche Läufe zeigen solche Muster aber genauso oft.",
          "If rooms lie as in a previously failed run, the run could be stopped. But successful runs show such patterns just as often.",
          [("47 % der Treffer-Läufe betroffen", "47% of successful runs affected", True)]),
    karte("Ein Rechteck je Raum, konstruktiv", "One rectangle per room, constructive",
          "Die Anordnung direkt als Rechteckzerlegung konstruieren. 87 % der Wohnungen haben aber Räume aus mehreren Rechtecken, etwa L-förmige Flure.",
          "Construct the arrangement directly as a rectangular dissection. But 87% of the flats have rooms made of several rectangles, such as L-shaped halls.",
          [("16 von 175 gelöst", "16 of 175 solved", True)]),
])

QUELLEN = [
    ('Elezkurtaj, T. &amp; Franck, G. (2002): Algorithmic Support of Creative Architectural Design. <i>Umbau</i> 19, 129–137.', "https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design"),
    ('Donath, D., König, R. &amp; Petzold, F. (Hrsg./eds.) (2012): <i>KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau.</i> Verlag der Bauhaus-Universität Weimar.', None),
    ('Knecht, K. &amp; König, R. (2014): Comparing two evolutionary algorithm based methods for layout generation: dense packing versus subdivision. <i>AI EDAM</i> 28(3).', "https://doi.org/10.1017/S0890060414000237"),
    ('Schrimpf, G., Schneider, J., Stamm-Wilbrandt, H. &amp; Dueck, G. (2000): Record breaking optimization results using the ruin and recreate principle. <i>Journal of Computational Physics</i> 159(2).', "https://doi.org/10.1006/jcph.1999.6413"),
    ('Runarsson, T. P. &amp; Yao, X. (2000): Stochastic ranking for constrained evolutionary optimization. <i>IEEE Transactions on Evolutionary Computation</i> 4(3).', "https://doi.org/10.1109/4235.873238"),
    ('Perron, L. &amp; Didier, F.: CP-SAT. Google OR-Tools.', "https://developers.google.com/optimization/cp/cp_solver"),
]
quellen_html = "".join(f'<li>{t}{f" <a href=\"{u}\">{u.replace("https://", "")}</a>" if u else ""}</li>' for t, u in QUELLEN)

html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<script>(function(){{var d=document.documentElement,q=new URLSearchParams(location.search),e=window.self!==window.top,l="de";
try{{if(localStorage.getItem("entwurfsforschung-sprache")==="en")l="en"}}catch(x){{}}
if(q.get("lang")==="en"||q.get("lang")==="de")l=q.get("lang");d.lang=l;
if(e)d.classList.add("eingebettet");
var t=null;try{{t=e?window.parent.document.documentElement.dataset.theme:localStorage.getItem("entwurfsforschung-theme")}}catch(x){{}}
if(t==="light"||t==="dark")d.dataset.theme=t}})();</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>So funktioniert KREMLAS · Entwurfsforschung</title>
<meta name="description" content="Einfach erklärt: wie KREMLAS Grundrisse durch dichtes Packen von Räumen erzeugt, und was wir versucht haben, um es zu verbessern.">
<link rel="stylesheet" href="../../../../schrift/geist.css">
<style>{CSS}</style>
</head>
<body>
{SPITZE}
<header class="band">
  <div class="wrap">
    <div class="kopfzeile">
      <span class="meta">{L("KREMLAS · einfach erklärt", "KREMLAS · explained simply")}</span>
      <div class="sprache" role="group" aria-label="Sprache / language"><button type="button" data-l="de">DE</button><button type="button" data-l="en">EN</button></div>
    </div>
    <h1>{L("So funktioniert KREMLAS", "How KREMLAS works")}</h1>
    <p class="lead" lang="de">KREMLAS erzeugt Grundrisse, indem es Räume wie Kartons in einen Umriss packt. Es probiert das tausendfach mit kleinen Änderungen und behält, was besser passt, bis ein Plan alle Regeln erfüllt.</p>
    <p class="lead" lang="en">KREMLAS generates floor plans by packing rooms into an outline like boxes. It tries this thousands of times with small changes and keeps what fits better, until a plan meets every rule.</p>
    <p class="meta" lang="de">Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · Bauhaus-Universität Weimar · Stand 10.12.2026</p>
    <p class="meta" lang="en">Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · Bauhaus-Universität Weimar · as of 10 December 2026</p>
    <div class="knoepfe">
      <a class="knopf" href="../">{L("KREMLAS ausprobieren", "Try KREMLAS")}</a>
      <a class="knopf nur-allein" href="../../../doku/#kremlas">{L("Ganze Dokumentation", "Full documentation")}</a>
    </div>
  </div>
</header>
<nav class="scroll" aria-label="Abschnitte / sections">
  <a href="#aufgabe">{L("Die Aufgabe", "The task")}</a>
  <a href="#ablauf">{L("Schritt für Schritt", "Step by step")}</a>
  <a href="#kraefte">{L("Zwei Kräfte", "Two forces")}</a>
  <a href="#evolution">{L("Evolution", "Evolution")}</a>
  <a href="#gueltig">{L("Gültig", "Valid")}</a>
  <a href="#laeufe">{L("Viele Läufe", "Many runs")}</a>
  <a href="#server">{L("Server-Löser", "Server solver")}</a>
  <a href="#bewohnbar">{L("Bewohnbar", "Habitable")}</a>
  <a href="#versuche">{L("Was nicht geklappt hat", "What did not work")}</a>
</nav>

<section class="band" id="aufgabe"><div class="wrap">
  <h2>{L("Die Aufgabe: aus einer Raumliste wird ein Grundriss", "The task: a list of rooms becomes a floor plan")}</h2>
  <p lang="de">Hinein geht ein <b>Raumprogramm</b>: welche Räume es gibt, wie groß sie sein sollen, welche nebeneinander liegen müssen, dazu der Umriss der Wohnung. Heraus kommt ein Grundriss mit Wänden und Türen. Die Idee stammt von Tomor Elezkurtaj und Georg Franck (2002): Das Packen von Räumen ist eine klar beschreibbare Aufgabe, die man einem Computer übergeben kann. Die Entwerferin wählt dann unter den Vorschlägen und greift ein.</p>
  <p lang="en">In goes a <b>room programme</b>: which rooms there are, how large they should be, which must be next to each other, plus the outline of the flat. Out comes a floor plan with walls and doors. The idea comes from Tomor Elezkurtaj and Georg Franck (2002): packing rooms is a clearly describable task that can be handed to a computer. The designer then chooses among the proposals and intervenes.</p>
  <div class="weg">
    <figure class="tafel">{svg(bild_graph(), "0 0 250 215", "Raumprogramm")}
      <figcaption>{L("<b>Raumprogramm</b>Kreise: Räume mit Fläche. Linien: Diese Räume brauchen eine gemeinsame Tür.", "<b>Room programme</b>Circles: rooms with their area. Lines: these rooms need a shared door.")}</figcaption></figure>
    <div class="pfeil" aria-hidden="true">→</div>
    <figure class="tafel">{svg(bild_tueren(), "0 0 160 130", "Grundriss")}
      <figcaption>{L("<b>Grundriss</b>Jeder Raum hat seine Fläche, jede geforderte Nachbarschaft eine Tür (blau).", "<b>Floor plan</b>Every room has its area, every required adjacency a door (blue).")}</figcaption></figure>
  </div>
</div></section>

<section class="band" id="ablauf"><div class="wrap">
  <h2>{L("Schritt für Schritt", "Step by step")}</h2>
  <p lang="de">Jeder Raum ist zunächst ein <b>Rechteck mit fester Fläche</b>. Seine Lage und seine Proportion sind frei. KREMLAS wirft die Rechtecke zufällig in den Umriss und lässt sie dann miteinander „verhandeln“.</p>
  <p lang="en">At first every room is a <b>rectangle with a fixed area</b>. Its position and proportions are free. KREMLAS throws the rectangles into the outline at random and then lets them “negotiate” with each other.</p>
  <div class="film">
    <figure class="tafel">{svg(bild_start(), label="1")}<figcaption><span class="n">1</span>{L("<b>Zufällig hinwerfen</b>Räume überlappen sich (rot) oder ragen hinaus.", "<b>Throw in at random</b>Rooms overlap (red) or stick out.")}</figcaption></figure>
    <figure class="tafel">{svg(bild_weg(), label="2")}<figcaption><span class="n">2</span>{L("<b>Wegschieben</b>Überlappende Räume weichen einander aus (gestrichelt: vorher).", "<b>Push apart</b>Overlapping rooms move away from each other (dashed: before).")}</figcaption></figure>
    <figure class="tafel">{svg(bild_federn(), label="3")}<figcaption><span class="n">3</span>{L("<b>Federn ziehen</b>Räume, die Nachbarn sein sollen, ziehen sich an.", "<b>Springs pull</b>Rooms that should be neighbours attract each other.")}</figcaption></figure>
    <figure class="tafel">{svg(bild_plan(), label="4")}<figcaption><span class="n">4</span>{L("<b>Lücken füllen</b>Jeder Raum wächst in die freie Fläche bis zur nächsten Wand.", "<b>Fill the gaps</b>Each room grows into free space up to the next wall.")}</figcaption></figure>
    <figure class="tafel">{svg(bild_tueren(), label="5")}<figcaption><span class="n">5</span>{L("<b>Türen setzen</b>In jede gemeinsame Wand geforderter Nachbarn kommt eine Tür.", "<b>Place doors</b>Every shared wall of required neighbours gets a door.")}</figcaption></figure>
  </div>
  <p class="klein" lang="de">Die Schritte 2 und 3 wechseln sich mehrmals ab. Ein einzelner Durchgang reicht fast nie: Darum kommt die Evolution ins Spiel (unten).</p>
  <p class="klein" lang="en">Steps 2 and 3 alternate several times. A single pass is almost never enough: that is where evolution comes in (below).</p>
</div></section>

<section class="band" id="kraefte"><div class="wrap">
  <h2>{L("Zwei Kräfte: Abstoßen und Anziehen", "Two forces: repelling and attracting")}</h2>
  <div class="paar2">
    <figure class="tafel">{svg(bild_kollision(), "0 0 260 122", "Kollision")}
      <figcaption>{L("<b>Kollision</b>Überlappen sich zwei Räume, weichen beide ein Stück aus. Dabei darf sich ihre Form ändern: schmaler und länger, aber mit gleicher Fläche.", "<b>Collision</b>If two rooms overlap, both move away a little. Their shape may change while doing so: narrower and longer, but with the same area.")}</figcaption></figure>
    <figure class="tafel">{svg(bild_feder(), "0 0 260 122", "Feder")}
      <figcaption>{L("<b>Feder</b>Sollen zwei Räume eine Tür teilen, zieht eine unsichtbare Feder sie zusammen, bis ihre gemeinsame Wand lang genug für die Tür ist.", "<b>Spring</b>If two rooms should share a door, an invisible spring pulls them together until their shared wall is long enough for the door.")}</figcaption></figure>
  </div>
  <p lang="de" style="margin-top:16px">Beide Kräfte arbeiten gegeneinander: Federn drücken Räume ineinander, die Kollision trennt sie wieder. Aus diesem Hin und Her entsteht eine dichte Packung.</p>
  <p lang="en" style="margin-top:16px">The two forces work against each other: springs push rooms into each other, collision separates them again. Dense packing arises from this back and forth.</p>
</div></section>

<section class="band" id="evolution"><div class="wrap zwei">
  <div>
    <h2>{L("Evolution: viele Varianten, die besten bleiben", "Evolution: many variants, the best remain")}</h2>
    <p lang="de">KREMLAS hält nicht einen Plan, sondern eine ganze <b>Population</b> von Plänen. In jeder Generation entstehen aus den besten Plänen neue: durch <b>Mischen</b> zweier Eltern und durch kleine <b>Zufallsänderungen</b>, etwa einen verschobenen Raum oder eine andere Proportion. Jedes Kind durchläuft Wegschieben und Federn. Dann wird bewertet, und nur die besten kommen weiter.</p>
    <p lang="en">KREMLAS keeps not one plan but a whole <b>population</b> of plans. In each generation new plans arise from the best ones: by <b>mixing</b> two parents and by small <b>random changes</b>, such as a shifted room or different proportions. Each child goes through pushing apart and springs. Then it is scored, and only the best go on.</p>
    <p lang="de">Bewertet wird, wie viel sich noch überlappt, wie weit geforderte Nachbarn auseinanderliegen und ob der fertige Plan die Regeln erfüllt: Türen, Breiten, Flächen. Fehlt nur ein wenig, sieht die Bewertung auch kleine Fortschritte.</p>
    <p lang="en">The score counts how much still overlaps, how far apart required neighbours are, and whether the finished plan meets the rules: doors, widths, areas. If only a little is missing, the score still sees small progress.</p>
    <figure class="tafel" style="margin-top:16px">{svg(bild_gene(), "0 0 310 150", "Mischen")}
      <figcaption>{L("<b>Mischen</b>Ein Kind übernimmt die Lage einiger Räume von einem Elter, den Rest vom anderen.", "<b>Mixing</b>A child takes the position of some rooms from one parent, the rest from the other.")}</figcaption></figure>
  </div>
  <figure class="tafel">{svg(bild_kreislauf(), "0 0 460 270", "Kreislauf")}
    <figcaption>{L("<b>Der Kreislauf einer Generation</b>Pläne, die schlecht abschneiden (rotes Kreuz), fallen heraus.", "<b>The cycle of one generation</b>Plans that score badly (red cross) drop out.")}</figcaption></figure>
</div></section>

<section class="band" id="gueltig"><div class="wrap">
  <h2>{L("Wann ist ein Plan gültig?", "When is a plan valid?")}</h2>
  <p lang="de">Ein Plan zählt erst, wenn er vier Regeln erfüllt. Die Mindestbreiten sind Annahmen nach üblichen Möblierungen; für den Flur gilt DIN 18040-2.</p>
  <p lang="en">A plan only counts once it meets four rules. The minimum widths are assumptions based on common furnishing; for the hall, DIN 18040-2 applies.</p>
  <div class="grid">
    <div class="card"><span class="ico">{ICO["tuer"]}</span><h3>{L("Jede Nachbarschaft hat eine Tür", "Every adjacency has a door")}</h3><p lang="de">Die gemeinsame Wand ist lang genug für Tür und Rand.</p><p lang="en">The shared wall is long enough for a door and its margin.</p></div>
    <div class="card"><span class="ico">{ICO["ueber"]}</span><h3>{L("Nichts überlappt", "Nothing overlaps")}</h3><p lang="de">Kein Raum liegt in einem anderen oder außerhalb des Umrisses.</p><p lang="en">No room lies inside another or outside the outline.</p></div>
    <div class="card"><span class="ico">{ICO["breite"]}</span><h3>{L("Breit genug", "Wide enough")}</h3><p lang="de">Wohnen 3,00 m, Eltern 2,80 m, Zimmer 2,40 m, Küche 1,80 m, Bad 1,60 m, Flur 1,20 m.</p><p lang="en">Living 3.00 m, main bedroom 2.80 m, room 2.40 m, kitchen 1.80 m, bath 1.60 m, hall 1.20 m.</p></div>
    <div class="card"><span class="ico">{ICO["flaeche"]}</span><h3>{L("Groß genug", "Large enough")}</h3><p lang="de">Jeder Raum hat mindestens 95 % seiner verlangten Fläche.</p><p lang="en">Every room has at least 95% of its required area.</p></div>
  </div>
</div></section>

<section class="band" id="laeufe"><div class="wrap">
  <h2>{L("Viele kurze Läufe statt eines langen", "Many short runs instead of one long one")}</h2>
  <p lang="de">Treffer kommen fast immer früh oder gar nicht. KREMLAS startet deshalb viele kurze Läufe, jeden mit einer neuen Zufallssaat. Ein Lauf dauert 100 Generationen. Ist er bis dahin nicht gültig, wird am Ende <b>repariert</b>: Wände werden verschoben, einzelne Räume ein wenig bewegt oder in der Proportion geändert, bis zu 2.400 Versuche lang. Behalten wird nur, was den Plan nicht verschlechtert. Der erste gültige Plan beendet die Suche.</p>
  <p lang="en">Hits almost always come early or not at all. KREMLAS therefore starts many short runs, each with a new random seed. A run lasts 100 generations. If it is not valid by then, it is <b>repaired</b> at the end: walls are shifted, single rooms moved a little or changed in proportion, for up to 2,400 attempts. Only what does not make the plan worse is kept. The first valid plan ends the search.</p>
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_laeufe(), "0 0 590 112", "Zeitleiste", 590)}</figure>
</div></section>

<section class="band" id="server"><div class="wrap">
  <h2>{L("Hilfe vom Server", "Help from the server")}</h2>
  <p lang="de">Bei großen Wohnungen findet KREMLAS nicht immer rechtzeitig einen Plan. Dann hilft ein <b>exakter Löser</b> (CP-SAT aus Google OR-Tools) auf dem Server von entwurfsforschung.de. Er sucht nicht durch Ausprobieren, sondern schließt systematisch aus, was nicht passen kann. Findet KREMLAS nach 3 Sekunden keinen gültigen Plan, rechnet der Server mit. Sein Plan wird von KREMLAS nach denselben Regeln geprüft.</p>
  <p lang="en">For large flats KREMLAS does not always find a plan in time. Then an <b>exact solver</b> (CP-SAT from Google OR-Tools) on the entwurfsforschung.de server helps. It does not search by trial, but systematically rules out what cannot fit. If KREMLAS finds no valid plan after 3 seconds, the server joins in. Its plan is checked by KREMLAS against the same rules.</p>
  <figure class="tafel diag" style="margin-top:14px">{svg(bild_server(), "0 0 700 120", "Server", 700)}</figure>
  <h3 style="margin-top:26px">{L("Wie weit wir gekommen sind", "How far we have come")}</h3>
  <p lang="de">Gültige Pläne bei 525 echten Wohnungen, von denen bekannt ist, dass sie lösbar sind. Jede Stufe wurde vorab festgelegt und an Wohnungen bestätigt, die bei der Entwicklung nicht benutzt wurden.</p>
  <p lang="en">Valid plans for 525 real flats that are known to be solvable. Every step was fixed in advance and confirmed on flats that were not used during development.</p>
  <div class="rows">{stufen_html}</div>
  <p class="klein" style="margin-top:12px"><span lang="de">Der letzte Wert ist der Stand des Dienstes seit 8.12.2026, gemessen bei geringer Rechnerlast. Bei Wohnungen mit 11 und mehr Räumen sind es 91,8 %. Was dann noch fehlt, löst der Server meist mit mehr Zeit; mehr Prozessorkerne würden also helfen.</span><span lang="en">The last value is the state of the service since 8 Dec 2026, measured under low machine load. For flats with 11 or more rooms it is 91.8%. What is still missing the server mostly solves with more time, so more processor cores would help.</span></p>
  <p class="klein" style="margin-top:8px"><span lang="de">Mehr dazu auf der Seite zur <a href="../../../../publikationen/grundrissstudie/">Grundrissstudie</a>.</span><span lang="en">More on the page about the <a href="../../../../publikationen/grundrissstudie/">floor plan study</a>.</span></p>
</div></section>

<section class="band" id="bewohnbar"><div class="wrap">
  <h2>{L("Gültig ist noch nicht bewohnbar", "Valid is not yet habitable")}</h2>
  <p lang="de">Ein gültiger Plan kann trotzdem unbrauchbar sein: ein Schlafzimmer ohne Fenster, ein Bad, in das keine Wanne passt. Deshalb gibt es eine zweite, strengere Prüfung. <b>Bewohnbar</b> ist ein Plan, wenn jeder Wohn- und Schlafraum mindestens 0,9 m Außenwand hat, die Wohnungstür am Eingang liegt, jeder Raum erreichbar ist, jeder Raum möbliert werden kann und jedes Bad breit genug ist. Möbliert wird mit dem SpatialTimber-Furnisher der Professur, der Betten, Schränke, Tische und Sanitärobjekte in den Raum stellt.</p>
  <p lang="en">A valid plan can still be unusable: a bedroom without a window, a bathroom that cannot take a bathtub. That is why there is a second, stricter check. A plan is <b>habitable</b> if every living room and bedroom has at least 0.9 m of exterior wall, the front door is at the entrance, every room can be reached, every room can be furnished and every bathroom is wide enough. Furnishing uses the chair's SpatialTimber Furnisher, which places beds, wardrobes, tables and sanitary fittings in the room.</p>
  <p lang="de">Im Tab Sammlung ist dafür der Schalter <b>„Bewohnbar“</b> voreingestellt (seit 10.12.2026):</p>
  <p lang="en">In the Collection tab the switch <b>“Habitable”</b> is on by default for this (since 10 Dec 2026):</p>
  <ol class="schritte" lang="de">
    <li>KREMLAS sucht, wobei die Bäder Mindestbreiten bekommen (das größte 1,70 m, weitere 1,20 m).</li>
    <li>Findet es nach 3 Sekunden keinen Plan mit Fassade, rechnet der Server-Löser mit breiteren Wohnräumen und 0,9 m Fassade.</li>
    <li>Jede Karte wird im Browser geprüft und möbliert. Unter ihr steht „bewohnbar ✓“ oder die Mängel, die Möbel sind eingezeichnet.</li>
    <li>Hat keine Karte null Mängel, sucht KREMLAS ein zweites Mal mit breiteren Räumen.</li>
    <li>Die Karte mit den wenigsten Mängeln steht vorn und heißt „Auswahl“.</li>
  </ol>
  <ol class="schritte" lang="en">
    <li>KREMLAS searches, with minimum widths for the bathrooms (the largest 1.70 m, others 1.20 m).</li>
    <li>If it finds no plan with façade after 3 seconds, the server solver computes with wider living rooms and 0.9 m of façade.</li>
    <li>Every card is checked and furnished in the browser. Below it you read “habitable ✓” or the defects; the furniture is drawn in.</li>
    <li>If no card is free of defects, KREMLAS searches a second time with wider rooms.</li>
    <li>The card with the fewest defects comes first and is labelled “Selection”.</li>
  </ol>
  <h3 style="margin-top:26px">{L("Wie weit wir gekommen sind", "How far we have come")}</h3>
  <p lang="de">Bewohnbare Pläne bei 519 echten Wohnungen, deren Beweisplan selbst die Prüfung besteht. Auch hier wurde jede Stufe vorab festgelegt und an Wohnungen bestätigt, die bei der Entwicklung nicht benutzt wurden.</p>
  <p lang="en">Habitable plans for 519 real flats whose proof plan passes the check itself. Here too, every step was fixed in advance and confirmed on flats not used during development.</p>
  <div class="rows">{bewohnbar_html}</div>
  <p class="klein" style="margin-top:12px"><span lang="de">Der Generator selbst ist dabei nicht besser geworden: Breitere Räume allein halfen nicht, weil KREMLAS mit ihnen seltener rechtzeitig einen Plan findet. Gewonnen hat die Kette, weil sie ihre Pläne selbst prüft, ohne das Original zu kennen, und bei Mängeln neu ansetzt. Bei knapp der Hälfte der Wohnungen läuft deshalb eine zweite Suche.</span><span lang="en">The generator itself has not become better: wider rooms alone did not help, because with them KREMLAS finds a plan in time less often. The chain gained because it checks its own plans, without knowing the original, and starts again when it finds defects. For almost half of the flats a second search therefore runs.</span></p>
</div></section>

<section class="band" id="versuche"><div class="wrap">
  <h2>{L("Was wir versucht haben, und was nicht geklappt hat", "What we tried, and what did not work")}</h2>
  <p lang="de">Viele naheliegende Ideen haben KREMLAS nicht besser gemacht. Auch das ist ein Ergebnis: Es zeigt, wo die Grenzen des Verfahrens liegen, und erspart anderen dieselben Umwege.</p>
  <p lang="en">Many obvious ideas did not make KREMLAS better. That is a result too: it shows where the method's limits lie and spares others the same detours.</p>
  <h3 style="margin-top:22px">{L("In der Grundrissstudie (Dezember 2026)", "In the floor plan study (December 2026)")}</h3>
  <p lang="de">Änderung der gültigen Pläne gegenüber dem jeweiligen Ausgangsstand, in Prozentpunkten, gemessen an 525 Wohnungen mit zwei Zufallssaaten. Als Gewinn zählt erst ein Plus von 3,4 Punkten, denn so weit schwankt KREMLAS schon durch eine andere Saat (grau hinterlegt).</p>
  <p lang="en">Change in valid plans compared with the respective baseline, in percentage points, measured on 525 flats with two random seeds. Only a plus of 3.4 points counts as a gain, because KREMLAS already varies that much with a different seed (grey band).</p>
  <figure class="tafel diag" style="margin-top:14px">{svg(versuche_inhalt, f"0 0 640 {versuche_h:.0f}", "Versuche", 640)}</figure>
  <h3 style="margin-top:26px">{L("Davor, an Vorbildern und 100 Wohnungen", "Before that, on precedents and 100 flats")}</h3>
  <div class="grid">{FRUEHER}</div>
  <h3 style="margin-top:28px">{L("Was wir daraus lernen", "What we learn from this")}</h3>
  <div class="lehre"><p lang="de"><b>Die Anordnung ist der Engpass, nicht die Maße.</b> Nimmt man aus einem gescheiterten Plan nur, welcher Raum links, rechts, über oder unter welchem liegt, und sucht dazu passende Maße, gelingt das nur in 6–7 % der Fälle. Die Räume liegen falsch zueinander.</p><p lang="en"><b>The arrangement is the bottleneck, not the dimensions.</b> If one takes from a failed plan only which room lies left, right, above or below which, and searches for matching dimensions, this succeeds in only 6–7% of cases. The rooms are placed wrongly relative to each other.</p></div>
  <div class="lehre"><p lang="de"><b>Neu anfangen schlägt Nachbessern.</b> Mehr Arbeit an einem festgefahrenen Lauf kostet im festen Zeitbudget Neustarts. Ein frischer Lauf mit neuer Anordnung bringt mehr.</p><p lang="en"><b>Starting afresh beats patching up.</b> More work on a stuck run costs restarts within a fixed time budget. A fresh run with a new arrangement brings more.</p></div>
  <div class="lehre"><p lang="de"><b>Selbst prüfen schlägt strengere Regeln.</b> Strengere Vorgaben in der Suche (breitere Räume, Fassade als harte Regel in KREMLAS) machten die Pläne nicht bewohnbarer, weil die Suche dann öfter scheitert. Zwei Anläufe und eine Prüfung danach brachten +10,8 Punkte.</p><p lang="en"><b>Checking oneself beats stricter rules.</b> Stricter requirements in the search (wider rooms, façade as a hard rule in KREMLAS) did not make the plans more habitable, because the search then fails more often. Two attempts and a check afterwards added +10.8 points.</p></div>
  <div class="lehre"><p lang="de"><b>Fehler finden lohnt mehr als Tricks.</b> Die größten Sprünge kamen aus behobenen Fehlern, etwa im Originalprogramm von 2011: Dort zog rund die Hälfte der Federn in die falsche Richtung. Nach der Korrektur waren 12 statt 4 von 16 Testläufen ganz gelöst.</p><p lang="en"><b>Finding bugs pays more than tricks.</b> The biggest jumps came from fixed bugs, for example in the original program of 2011: there, about half of the springs pulled in the wrong direction. After the fix, 12 instead of 4 of 16 test runs were fully solved.</p></div>
</div></section>

<section class="band" id="quellen"><div class="wrap">
  <h2>{L("Quellen", "Sources")}</h2>
  <ul class="plain quellen">{quellen_html}</ul>
  <p class="klein" lang="de">Alle Messwerte, Vorab-Festlegungen und Skripte stehen in der Dokumentation und im Quellcode von KREMLAS.</p>
  <p class="klein" lang="en">All measurements, pre-registrations and scripts are in the KREMLAS documentation and source code.</p>
</div></section>

<footer><div class="wrap">
  <p lang="de">Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · Bauhaus-Universität Weimar, Professur für Informatik in der Architektur und Urbanistik · Stand 10.12.2026 · Text und Schaubilder CC BY 4.0</p>
  <p lang="en">Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · Bauhaus-Universität Weimar, Chair for Informatics in Architecture and Urbanism · as of 10 December 2026 · text and diagrams CC BY 4.0</p>
</div></footer>
<script>
(function(){{
  var d=document.documentElement,titel={{de:"So funktioniert KREMLAS · Entwurfsforschung",en:"How KREMLAS works · Entwurfsforschung"}};
  function setze(l){{d.lang=l;document.title=titel[l];document.querySelectorAll(".sprache button").forEach(function(b){{b.setAttribute("aria-pressed",b.dataset.l===l?"true":"false")}})}}
  document.querySelectorAll(".sprache button").forEach(function(b){{b.addEventListener("click",function(){{try{{localStorage.setItem("entwurfsforschung-sprache",b.dataset.l)}}catch(e){{}}setze(b.dataset.l)}})}});
  setze(d.lang==="en"?"en":"de");
  if(window.self===window.top)return;
  /* eingebettet: Links im ganzen Fenster öffnen, Höhe an den Rahmen geben, Hell/Dunkel der Dokumentation folgen */
  document.querySelectorAll("a[href]").forEach(function(a){{if(a.getAttribute("href").charAt(0)!=="#")a.target="_top"}});
  var fe=null;try{{fe=window.frameElement}}catch(e){{}}
  if(fe){{var hoehe=function(){{fe.style.height=Math.ceil(document.body.getBoundingClientRect().height)+"px"}};
    if(window.ResizeObserver)new ResizeObserver(hoehe).observe(document.body);addEventListener("load",hoehe);hoehe();}}
  try{{var pd=window.parent.document.documentElement;new MutationObserver(function(){{var t=pd.dataset.theme;if(t==="light"||t==="dark")d.dataset.theme=t;else delete d.dataset.theme}}).observe(pd,{{attributes:true,attributeFilter:["data-theme"]}})}}catch(e){{}}
}})();
</script>
</body>
</html>
"""
os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
open(ZIEL, "w", encoding="utf-8", newline="\n").write(html)
print(ZIEL, len(html))
