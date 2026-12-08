"""Erklärseite „So funktionieren die Design Explorations“ (DE/EN) für lab/doku/#designexplorations.

Einfache Sprache, viele Schaubilder: woher die Varianten kommen, wie sie ausgearbeitet werden, der Weg vom Archiv zum Post,
Begleittexte in 18 Stilen, der tägliche Lauf, strenge Regeln statt Freigabe, Karte, Atlas und Bilderwand, Entstehung, Grenzen
und was daraus für die Planung folgt. Quellen: Dokumentation lab/doku/#designexplorations (Stand 1.12.2026), Methode
lab/methode/design-explorer/ (Stand 23.11.2026), Stilleitfaden lab/design-explorations/Stilleitfaden.md.

Aufruf: py -3 erklaert/designexplorations/bauen.py  →  erklaert/designexplorations/index.html + meta.json

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _gemeinsam import *  # noqa: E402,F403

ORDNER = os.path.dirname(os.path.abspath(__file__))
IMG = "/lab/doku/img/designexplorations/"


# ------------------------------------------------------------------ kleine Bausteine
def haus(x, y, b=24, h=16, dach="sattel", cls="hg"):
    """Haus-Symbol, x/y = linke untere Ecke."""
    if dach == "sattel":
        p = [(x, y), (x, y - h), (x + b / 2, y - h - b * .4), (x + b, y - h), (x + b, y)]
    elif dach == "flach":
        p = [(x, y), (x, y - h), (x + b, y - h), (x + b, y)]
    elif dach == "pult":
        p = [(x, y), (x, y - h - b * .35), (x + b, y - h), (x + b, y)]
    elif dach == "falter":
        p = [(x, y), (x, y - h - b * .3), (x + b / 2, y - h), (x + b, y - h - b * .3), (x + b, y)]
    else:  # A-Frame
        p = [(x, y), (x + b / 2, y - h - b * .5), (x + b, y)]
    return f'<polygon class="{cls}" points="{" ".join(f"{a:.1f},{c:.1f}" for a, c in p)}"/>'


DAECHER = ["sattel", "flach", "pult", "falter", "afr"]


def pfeil(x1, y1, x2, y2, cls="ar", spitze="spitze"):
    return f'<line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#{spitze})"/>'


def kasten(x, y, b, h, cls="kast"):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{b}" height="{h}" rx="9"/>'


def zeilen(liste, x, y, cls="kl", anchor="middle", dy=15):
    """Mehrere Textzeilen [(de, en), …] untereinander."""
    return "".join(T(de, en, x, y + i * dy, cls, anchor) for i, (de, en) in enumerate(liste))


def film(kacheln, cls="film"):
    """Filmstreifen: [(svg_inhalt, vb, titel_de, titel_en, text_de, text_en)]."""
    out = ""
    for i, (inh, vb, td, te, xd, xe) in enumerate(kacheln, 1):
        out += (f'<figure class="tafel">{svg(inh, vb, td)}<figcaption><span class="n">{i}</span>'
                f'{L(f"<b>{td}</b>{xd}", f"<b>{te}</b>{xe}")}</figcaption></figure>')
    return f'<div class="{cls}">{out}</div>'


def ico(inhalt):
    return f'<svg viewBox="0 0 44 44" aria-hidden="true">{inhalt}</svg>'


# ------------------------------------------------------------------ 1 Worum es geht
def bild_ueberblick():
    s = T("Archiv", "Archive", 130, 20, "kt") + T("Design Explorer", "Design Explorer", 435, 20, "kt")
    s += T("täglich ein Post je Plattform", "one post a day per platform", 735, 20, "kt")
    # Archiv
    s += kasten(10, 32, 240, 186)
    for i in range(12):
        c, r = i % 4, i // 4
        s += haus(36 + c * 50, 90 + r * 44, 28, 18, DAECHER[(i * 3 + r) % 5])
    s += T("ein Ordner je Variante", "one folder per variant", 130, 206, "kl")
    s += pfeil(258, 125, 300, 125)
    # Viewer als Browserfenster
    s += kasten(310, 32, 250, 186, "kastb") + '<line class="lg" x1="310" y1="52" x2="560" y2="52"/>'
    s += "".join(f'<circle class="kng" cx="{324 + i * 10}" cy="42" r="3"/>' for i in range(3))
    for i in range(15):
        c, r = i % 5, i // 5
        x, y = 324 + c * 46, 62 + r * 40
        s += f'<rect class="{"bsoft" if i == 7 else "soft"}" x="{x}" y="{y}" width="40" height="34" rx="3"/>'
        s += haus(x + 9, y + 28, 22, 12, DAECHER[(i * 2) % 5], "r" if i == 7 else "hg")
    s += T("öffentlich: Karte, Atlas, Vorschau", "public: map, atlas, preview", 435, 206, "kl")
    s += pfeil(568, 125, 610, 125)
    # fünf Posts, fünf verschiedene Varianten
    for i, name in enumerate(["Instagram", "Bluesky", "LinkedIn", "Facebook", "Mastodon"]):
        y = 34 + i * 37
        s += kasten(620, y, 236, 31)
        s += haus(630, y + 25, 22, 12, DAECHER[(i + 1) % 5], "r")
        s += f'<text class="tx" x="664" y="{y + 20}">{name}</text>'
        s += f'<line class="lg" x1="752" y1="{y + 12}" x2="842" y2="{y + 12}"/><line class="lg" x1="752" y1="{y + 20}" x2="822" y2="{y + 20}"/>'
    return s


# ------------------------------------------------------------------ 2 Woher die Varianten kommen
def bild_kreislauf():
    s = kasten(10, 62, 150, 92) + T("Konzeptstudie", "Concept study", 85, 94, "kt")
    s += zeilen([("erzeugt und prüft", "generates and checks"), ("Varianten", "variants")], 85, 116)
    s += kasten(280, 62, 150, 92, "kastb") + T("Archiv", "Archive", 355, 94, "kt")
    s += zeilen([("ein Ordner", "one folder"), ("je Variante", "per variant")], 355, 116)
    s += '<path class="ar" d="M85 56 C 85 14, 355 14, 355 54" marker-end="url(#spitze)"/>'
    s += '<path class="ar" d="M355 160 C 355 204, 85 204, 85 162" marker-end="url(#spitze)"/>'
    s += T("nur Neues", "only new ones", 220, 50, "kl") + T("Lücken zuerst", "gaps first", 220, 180, "kl")
    return s


def bild_neu():
    s = ""
    kopf = [(190, "abgelegt", "filed", "sattel", "hg"), (290, "Kandidat 1", "candidate 1", "sattel", "hg"),
            (390, "Kandidat 2", "candidate 2", "pult", "r")]
    for x, de, en, d, c in kopf:
        s += haus(x - 15, 44, 30, 20, d, c) + T(de, en, x, 62, "kl")
    zeil = [("Form", "Form"), ("Dach", "Roof"), ("Zusatz", "Add-on"), ("Fassade", "Façade"), ("Grundriss", "Floor plan")]
    b1 = ["=", "=", "=", "≠", "≠"]
    b2 = ["≠", "≠", "=", "=", "="]
    for i, (de, en) in enumerate(zeil):
        y = 88 + i * 22
        grau = i == 4
        s += T(de, en, 110, y + 4, "kl" if not grau else "ax", "end")
        s += f'<line class="trenn" x1="20" y1="{y + 11}" x2="430" y2="{y + 11}"/>'
        s += f'<circle class="kng" cx="190" cy="{y}" r="3"/>'
        for x, z in ((290, b1[i]), (390, b2[i])):
            cls = "zg" if (z == "=" or grau) else "zb"
            s += f'<text class="{cls}" x="{x}" y="{y + 5}" text-anchor="middle">{z}</text>'
    s += T("zählt nicht", "does not count", 110, 192, "ax", "end")
    s += T("1 Unterschied:", "1 difference:", 290, 210, "kl") + T("bleibt draußen", "stays out", 290, 225, "kl")
    s += T("2 Unterschiede:", "2 differences:", 390, 210, "kl") + T("kommt ins Archiv", "into the archive", 390, 225, "kl")
    s += '<rect class="rr" x="250" y="232" width="80" height="3" rx="1.5"/><rect class="r" x="345" y="232" width="90" height="3" rx="1.5"/>'
    return s


def aus_bauteile():
    s = '<rect class="pr" x="30" y="18" width="100" height="72"/><path class="wi" d="M30 18 H130 V90 H92 M80 90 H30 Z"/>'
    s += '<path class="wi" d="M80 18 V50"/>'
    s += '<line class="tu" x1="80" y1="90" x2="92" y2="90"/>'
    s += '<line class="lb" x1="30" y1="34" x2="30" y2="52" style="stroke-width:3"/><line class="lb" x1="100" y1="18" x2="118" y2="18" style="stroke-width:3"/>'
    s += '<rect class="hg" x="40" y="26" width="30" height="16"/><rect class="hg" x="98" y="56" width="22" height="26"/>'
    return s + T("Wände, Öffnungen, Möbel", "walls, openings, furniture", 80, 110, "k9")


def aus_verbessern():
    s = '<rect class="pr" x="30" y="18" width="100" height="72"/><path class="wi" d="M30 18 H130 V90 H92 M80 90 H30 Z"/>'
    s += '<line class="tu" x1="80" y1="90" x2="92" y2="90"/>'
    s += '<rect class="gh" x="70" y="62" width="22" height="26"/><rect class="r" x="102" y="24" width="22" height="26"/>'
    s += '<path class="ar" d="M86 60 Q 94 40 100 40" marker-end="url(#spitze)"/>'
    s += '<line class="lb" x1="130" y1="58" x2="130" y2="78" style="stroke-width:3"/>'
    return s + T("Möbel rücken, Fenster ergänzen", "move furniture, add windows", 80, 110, "k9")


def aus_detail():
    s = '<line class="ln" x1="14" y1="96" x2="146" y2="96"/>'
    s += '<rect class="hg" x="56" y="40" width="14" height="56"/><rect class="soft" x="70" y="40" width="6" height="56"/>'
    s += '<path class="wi" d="M40 44 L120 24"/><path class="ln" d="M40 50 L120 30"/><path class="ln" d="M40 55 L120 35"/>'
    s += "".join(f'<line class="lg" x1="{58 + i * 3}" y1="44" x2="{58 + i * 3}" y2="94"/>' for i in range(4))
    return s + T("Schnitt durch Wand und Dach", "section through wall and roof", 80, 112, "k9")


def aus_kosten():
    hoehen = [38, 52, 30, 61, 45, 34, 56, 41, 48, 28]
    s = '<line class="ln" x1="16" y1="92" x2="148" y2="92"/>'
    for i, h in enumerate(hoehen):
        s += f'<rect class="{"r" if i == 4 else "hg"}" x="{20 + i * 12.6:.1f}" y="{92 - h}" width="9" height="{h}"/>'
    return s + T("diese Variante unter allen", "this variant among all", 80, 110, "k9")


def aus_plan():
    s = '<rect class="kast" x="18" y="12" width="124" height="86"/><rect class="pr" x="28" y="22" width="44" height="36"/>'
    s += '<rect class="wi" x="28" y="22" width="44" height="36" style="stroke-width:1.2"/>'
    s += haus(84, 58, 44, 26, "pult", "hg") + '<line class="ln" x1="28" y1="72" x2="132" y2="72"/>'
    s += '<rect class="kastb" x="104" y="78" width="32" height="14"/><text class="nm" x="120" y="88" text-anchor="middle">PDF</text>'
    return s + T("Eingabeplan und Modell", "drawing and model", 80, 112, "k9")


# ------------------------------------------------------------------ 3 Der Weg
WEG = [("Mensch", "human", "Ablegen", "Filing", [("eine Variante", "put a variant"), ("ins Archiv legen", "into the archive")]),
       ("Programm", "program", "Eingang", "Intake", [("prüft den Ordner,", "checks the folder,"), ("bereitet Bilder auf,", "prepares images,"), ("rechnet die Karte", "computes the map")]),
       ("Claude", "Claude", "Pflegelauf", "Maintenance run", [("sieht Bilder an,", "looks at images,"), ("schreibt 18 Texte,", "writes 18 texts,"), ("prüft mit Tests", "checks with tests")]),
       ("Programm", "program", "Hochladen", "Upload", [("Viewer, Archiv und", "viewer, archive and"), ("Bilder nach", "images to"), ("entwurfsforschung.de", "entwurfsforschung.de")]),
       ("Zeitplan", "schedule", "Täglicher Lauf", "Daily run", [("04:44 Uhr: wählt,", "04:44: selects,"), ("setzt zusammen,", "composes,"), ("postet, notiert", "posts, logs")]),
       ("Plattformen", "platforms", "Posts", "Posts", [("je Plattform ein", "one post a day"), ("Post am Tag,", "per platform,"), ("nie doppelt", "never twice")])]


def bild_weg():
    s = ""
    for i, (rd, re_, td, te, zl) in enumerate(WEG):
        x = 8 + i * 145
        s += T(rd.upper(), re_.upper(), x + 64, 56, "rob" if i in (0, 2) else "ro")
        s += kasten(x, 66, 128, 104, "kastb" if i in (0, 2) else "kast")
        s += T(td, te, x + 64, 90, "kt") + zeilen(zl, x + 64, 112)
        if i < 5:
            s += pfeil(x + 130, 118, x + 143, 118)
    # GitLab und Viewer
    s += '<line class="arg" x1="217" y1="172" x2="217" y2="212" marker-end="url(#spitzeg)"/>'
    s += kasten(153, 216, 263, 62) + T("GitLab", "GitLab", 284, 240, "kt")
    s += T("Quelle und Sicherung, Tests bei jedem Push", "source and backup, tests on every push", 284, 260, "kl")
    s += pfeil(507, 172, 507, 212) + pfeil(652, 172, 652, 212)
    s += kasten(443, 216, 273, 62, "kastb") + T("Design Explorer", "Design Explorer", 580, 240, "kt")
    s += T("öffentlich, jeder Text vorher lesbar", "public, every text readable in advance", 580, 260, "kl")
    return s


# ------------------------------------------------------------------ 4 Stile
FAMILIEN = [("Klassisches Gedicht", "Classical poem", False), ("Unsinn und Dada", "Nonsense & Dada", True),
            ("Lakonische Prosa", "Laconic prose", False), ("Manifest", "Manifesto", False),
            ("Alltagsgattungen", "Everyday genres", True), ("Science", "Science", False)]


def bild_matrix():
    s = ""
    spalten = [(170, "kurz", "short", "120–200", "120–200", 1, 50), (265, "mittel", "medium", "400–700", "400–700", 2, 74),
               (375, "lang", "long", "1.200–2.000", "1,200–2,000", 3, 100)]
    for x, de, en, zd, ze, n, b in spalten:
        s += T(de, en, x, 22, "kt") + T(zd, ze, x, 38, "ax")
    s += T("Zeichen:", "characters:", 118, 38, "ax", "end")
    for r, (de, en, oft) in enumerate(FAMILIEN):
        y = 64 + r * 30
        s += T(de, en, 118, y + 2 if not oft else y - 2, "kl", "end")
        if oft:
            s += T("kommt öfter", "comes up more often", 118, y + 10, "ofb", "end")
        for x, _, _, _, _, n, b in spalten:
            grau = n == 3
            for k in range(n):
                s += f'<line class="{"lg" if grau else "lb"}" x1="{x - b / 2}" y1="{y - 6 + k * 6 + (3 - n) * 3}" x2="{x + b / 2 - (12 if k == n - 1 and n > 1 else 0)}" y2="{y - 6 + k * 6 + (3 - n) * 3}" style="stroke-width:2.4;stroke-linecap:round"/>'
    s += T("lang: nur für Posts von Hand", "long: only for posts by hand", 436, 246, "ax", "end")
    s += T("6 Stilfamilien × 3 Längen = 18 Texte je Variante", "6 style families × 3 lengths = 18 texts per variant", 210, 270, "kt")
    return s


ICO = {
    "klassik": ico('<path class="ln" d="M8 12 H32 M8 20 H28 M8 28 H32 M8 36 H26"/><path class="lb" d="M35 12 q4 4 0 8 M35 28 q4 4 0 8"/>'),
    "dada": ico('<text class="ic" x="6" y="18">ba</text><text class="ic" x="22" y="27">bu</text><text class="ic" x="9" y="38">zim</text>'),
    "lakonisch": ico('<path class="ln" d="M8 18 H22"/><circle class="knf" cx="25" cy="18" r="1.6"/><path class="ln" d="M8 28 H16"/><circle class="knf" cx="19" cy="28" r="1.6"/>'),
    "manifest": ico('<path class="lb" d="M22 6 V30" style="stroke-width:5;stroke-linecap:round"/><circle class="knf" cx="22" cy="38" r="3"/>'),
    "alltag": ico('<rect class="kast" x="6" y="6" width="32" height="32" rx="3"/>' + haus(11, 26, 14, 9, "sattel", "r") + '<path class="ln" d="M28 15 H34 M28 21 H34 M10 31 H34"/>'),
    "science": ico('<path class="ln" d="M6 12 H34 M6 19 H36 M6 26 H30"/><text class="ic" x="31" y="25" style="font-size:9px">1</text><path class="lg" d="M6 34 H20"/><text class="ic" x="22" y="37" style="font-size:8px">¹ …</text>'),
}

STILKARTEN = [
    ("klassik", "Klassisches Gedicht", "Classical poem", "Goethe, Schiller, Rilke, Shakespeare, Hölderlin. Metrum und Reim ernst, der Gegenstand absurd klein.",
     "Goethe, Schiller, Rilke, Shakespeare, Hölderlin. Metre and rhyme taken seriously, the subject absurdly small.",
     "Who rides so late through the garden plot? / It is the studio, wedge-shaped and hot."),
    ("dada", "Unsinn und Dada", "Nonsense & Dada", "Scheerbart, Morgenstern, Schwitters, Hugo Ball, Ringelnatz, Limerick. Reim vor Sinn, Klang vor Logik.",
     "Scheerbart, Morgenstern, Schwitters, Hugo Ball, Ringelnatz, limerick. Rhyme before sense, sound before logic.",
     "Without a roof of shed, / the artist stays in bed."),
    ("lakonisch", "Lakonische Prosa", "Laconic prose", "Kafka, Beckett, Thomas Bernhard, Hemingway, Borges. Kurze Sätze, das Absurde als Normalfall.",
     "Kafka, Beckett, Thomas Bernhard, Hemingway, Borges. Short sentences, the absurd as the normal case.",
     "Someone must have slandered the studio, for one morning, without having done anything wrong, it was rotated thirty degrees."),
    ("manifest", "Manifest", "Manifesto", "Bauhaus, Futurismus, Glasarchitektur, Loos, Archigram, Venturi, KI-Manifest. Großbuchstaben und Forderungen.",
     "Bauhaus, Futurism, glass architecture, Loos, Archigram, Venturi, AI manifesto. Capitals and demands.",
     "WE DECLARE the pitched roof dead. Long live the butterfly!"),
    ("alltag", "Alltagsgattungen", "Everyday genres", "Kontaktanzeige, Naturfilm, Immobilienanzeige, Wetterbericht, Horoskop, Kochrezept – wörtlich genommen.",
     "Lonely-hearts ad, nature film, estate agent’s listing, weather report, horoscope, recipe – taken literally.",
     "Compact studio, 29 m², south-facing, GSOH, seeks garden with long-term intentions.",
     ("GSOH: „good sense of humour“, ein Kürzel aus englischen Kontaktanzeigen.", "GSOH: “good sense of humour”, an abbreviation from lonely-hearts ads.")),
    ("science", "Science", "Science", "Hegel, Heidegger, Adorno, Luhmann, Derrida, Kant, Journal-Abstract. Die Sprache versteigt sich, die Zahlen stimmen.",
     "Hegel, Heidegger, Adorno, Luhmann, Derrida, Kant, journal abstract. The language soars off, the numbers are right.",
     "The dyadically constituted studio-system reproduces its constitutive difference from the garden-environment through a joint whose very emptiness operationalises the unity of the two barrel vaults."),
]


def stilkarten():
    out = ""
    erster = lambda t: t.split(". ")[0].rstrip(".") + "."
    for k, td, te, pd, pe, beispiel, *zusatz in STILKARTEN:
        out += (f'<div class="card"><span class="ico">{ICO[k]}</span><h3>{L(td, te)}</h3>{P(erster(pd), erster(pe))}'
                + L(beispiel, beispiel, "p", "zitat")
                + (P(zusatz[0][0], zusatz[0][1], "klein") if zusatz else "") + '</div>')
    return f'<div class="grid grid3">{out}</div>'


def bild_laengen():
    x0, sk = 40, 0.19
    X = lambda z: x0 + z * sk
    s = '<line class="ln" x1="40" y1="150" x2="424" y2="150"/>'
    for z, de, en in ((0, "0", "0"), (500, "500", "500"), (1000, "1.000", "1,000"), (1500, "1.500", "1,500"), (2000, "2.000", "2,000")):
        s += f'<line class="lg" x1="{X(z):.1f}" y1="150" x2="{X(z):.1f}" y2="155"/>' + T(de, en, round(X(z), 1), 168, "ax")
    s += T("Zeichen", "characters", 424, 186, "ax", "end")
    for (a, b, y, de, en, cls) in ((120, 200, 52, "kurz", "short", "r"), (400, 700, 86, "mittel", "medium", "r"),
                                   (1200, 2000, 120, "lang: nur von Hand", "long: by hand only", "hg")):
        s += f'<rect class="{cls}" x="{X(a):.1f}" y="{y - 9}" width="{(b - a) * sk:.1f}" height="18" rx="4"/>'
        if a < 300:
            s += T(de, en, round(X(a) - 6, 1), y + 4, "kl", "end")
        elif a < 1000:
            s += T(de, en, round(X(b) + 8, 1), y + 4, "kl", "start")
        else:
            s += T(de, en, round(X(a) - 8, 1), y + 4, "kl", "end")
    s += f'<line class="lb" x1="{X(300):.1f}" y1="30" x2="{X(300):.1f}" y2="150" style="stroke-dasharray:4 3"/>'
    s += T("Bluesky: höchstens 300", "Bluesky: at most 300", round(X(300) - 4, 1), 22, "kl", "start")
    s += T("Facebook: bis 5.000 →", "Facebook: up to 5,000 →", 424, 22, "kl", "end")
    return s


# ------------------------------------------------------------------ 5 Täglicher Lauf
def lauf_waehlen():
    s = ""
    for i in range(5):
        y = 18 + i * 17
        cls = "hg" if i < 2 else ("r" if i == 2 else "hg")
        s += haus(28, y + 12, 16, 9, DAECHER[i], cls)
        s += f'<line class="{"lb" if i == 2 else "lg"}" x1="52" y1="{y + 6}" x2="{112 if i == 2 else 104}" y2="{y + 6}"/>'
        if i < 2:
            s += f'<path class="ln" d="M120 {y + 6} l3 3 l6 -7"/>'
    s += T("gepostet", "posted", 132, 14, "ax", "end")
    s += T("älteste ohne Post", "oldest unposted", 80, 112, "k9")
    return s


def lauf_stil():
    namen = [("Gedicht", "Poem"), ("Dada", "Dada"), ("Prosa", "Prose"), ("Manifest", "Manifesto"), ("Alltag", "Everyday"), ("Science", "Science")]
    s = ""
    for i, (de, en) in enumerate(namen):
        c, r = i % 3, i // 3
        x, y = 4 + c * 52, 30 + r * 34
        cls = "kastb" if i == 4 else "kast"
        s += f'<rect class="{cls}" x="{x}" y="{y}" width="48" height="22" rx="11"/>' + T(de, en, x + 24, y + 15, "nm")
        if i == 1:
            s += f'<line class="lr" x1="{x + 4}" y1="{y + 18}" x2="{x + 44}" y2="{y + 4}"/>'
    s += T("zuletzt", "last time", 82, 22, "ax")
    s += T("zufällig, gewichtet", "random, weighted", 80, 108, "k9")
    return s


def lauf_post():
    s = '<rect class="kast" x="68" y="8" width="72" height="96" rx="5"/><rect class="soft" x="74" y="14" width="60" height="34" rx="2"/>'
    s += haus(92, 44, 24, 14, "falter", "r")
    s += '<path class="lb" d="M74 56 H130 M74 62 H124 M74 68 H128" style="stroke-width:2"/>'
    s += '<path class="lg" d="M74 78 H120"/><path class="lg" d="M74 86 H108"/><path class="lg" d="M74 94 H96"/>'
    s += T("Stiltext", "style text", 62, 65, "nm", "end")
    s += T("KI-Vermerk", "AI note", 62, 81, "nm", "end") + T("Link", "link", 62, 89, "nm", "end") + T("Hashtags", "hashtags", 62, 97, "nm", "end")
    return s


def lauf_posten():
    s = '<circle class="knf" cx="26" cy="58" r="7"/>'
    namen = ["Instagram", "Bluesky", "Mastodon", "Facebook", "LinkedIn"]
    for i, n in enumerate(namen):
        y = 18 + i * 20
        rot = i == 2
        s += f'<line class="{"lr" if rot else "lb"}" x1="33" y1="58" x2="{88 if rot else 94}" y2="{y}"/>'
        if rot:
            s += f'<path class="lr" d="M86 {y - 4} l8 8 M94 {y - 4} l-8 8" style="stroke-width:2"/>'
        else:
            s += f'<circle class="kn" cx="96" cy="{y}" r="3"/>'
        s += f'<text class="nm" x="104" y="{y + 3}">{n}</text>'
    s += T("andere laufen weiter", "others carry on", 80, 114, "k9")
    return s


def lauf_logbuch():
    s = '<rect class="kast" x="30" y="10" width="100" height="90" rx="5"/>'
    for i in range(5):
        y = 26 + i * 16
        if i == 3:
            s += f'<path class="lr" d="M38 {y - 4} l7 7 M45 {y - 4} l-7 7"/>'
        else:
            s += f'<path class="lb" d="M38 {y} l3 3 l6 -7"/>'
        s += f'<line class="lg" x1="52" y1="{y}" x2="{120 - (i % 2) * 14}" y2="{y}"/>'
    s += T("wann, was, Link", "when, what, link", 80, 114, "k9")
    return s


# ------------------------------------------------------------------ 6 Regeln statt Freigabe
KONTROLLE = [("MENSCH", "HUMAN", "Ablegen", "Filing", [("nur was im Archiv liegt,", "only what is in the archive"), ("kann erscheinen", "can appear")], True),
             ("CLAUDE", "CLAUDE", "Pflegelauf", "Maintenance run", [("vergleicht KI-Bilder mit", "compares AI images with"), ("Grundriss und Ansichten", "plan and elevations")], False),
             ("MENSCH", "HUMAN", "Design Explorer", "Design Explorer", [("jeder Text vorher lesbar;", "every text readable first;"), ("Fehlerhaftes entfernen", "remove faulty variants")], True),
             ("AUTOMATISCH", "AUTOMATIC", "Post um 04:44", "Post at 04:44", [("ohne Freigabe,", "without approval,"), ("nach strengen Regeln", "under strict rules")], False),
             ("DANACH", "AFTERWARDS", "Bleibt stehen", "Stays up", [("nie zurückgezogen,", "never withdrawn,"), ("Befunde sichtbar", "findings shown")], False)]


def bild_kontrolle():
    s = '<line class="ln" x1="20" y1="104" x2="850" y2="104" marker-end="url(#spitzeg)" style="stroke:var(--grey)"/>'
    for i, (rd, re_, td, te, zl, mensch) in enumerate(KONTROLLE):
        x = 95 + i * 170
        s += T(rd, re_, x, 40, "rob" if mensch else "ro") + T(td, te, x, 70, "kt")
        s += f'<circle class="{"knf" if mensch else "kn"}" cx="{x}" cy="104" r="8"/>'
        s += zeilen(zl, x, 140)
    return s


REGEL_ICO = {
    "doppelt": ico(haus(4, 34, 16, 12, "sattel", "r") + haus(24, 34, 16, 12, "sattel", "hg") + '<path class="lr" d="M23 14 L41 36 M41 14 L23 36" style="stroke-width:2"/>'),
    "zweifel": ico('<text class="iq" x="22" y="32" text-anchor="middle">?</text><circle class="lg" cx="22" cy="22" r="18" style="stroke-dasharray:3 3"/>'),
    "kuerzen": ico('<rect class="hg" x="4" y="10" width="36" height="8" rx="3"/><rect class="r" x="4" y="28" width="18" height="8" rx="3"/><path class="ar" d="M30 20 Q 32 26 26 31" marker-end="url(#spitze)"/>'),
    "probe": ico('<rect class="gh" x="9" y="5" width="26" height="34" rx="3"/>' + haus(15, 22, 14, 8, "pult", "hg") + '<path class="lg" d="M14 28 H30 M14 33 H26"/>'),
    "schluessel": ico('<circle class="lb" cx="14" cy="22" r="7"/><path class="lb" d="M21 22 H40 M33 22 V29 M38 22 V27"/>'),
}


def regelkarten():
    k = [("doppelt", "Nie doppelt", "Never twice",
          "Jede Variante erscheint höchstens einmal, auf genau einer Plattform. Auch dasselbe Haus unter anderem Namen wird erkannt.",
          "Each variant appears at most once, on exactly one platform. Even the same house under another name is recognised."),
         ("zweifel", "Im Zweifel nicht", "When in doubt, don’t",
          "Kommt von einer Plattform keine klare Antwort, gilt die Variante als gepostet. Fehlt etwas Wichtiges, wird gar nicht gepostet.",
          "If a platform gives no clear answer, the variant counts as posted. If something important is missing, nothing is posted at all."),
         ("kuerzen", "Nicht abschneiden", "Never cut off",
          "Ist ein Text zu lang für eine Plattform, nimmt der Lauf die kürzere Fassung desselben Stils.",
          "If a text is too long for a platform, the run takes the shorter version of the same style."),
         ("probe", "Erst der Probelauf", "Dry run first",
          "Ein Probelauf setzt alle Posts zusammen, ohne sie zu senden. Tests prüfen die Regeln bei jeder Änderung.",
          "A dry run composes all posts without sending them. Tests check the rules with every change."),
         ("schluessel", "Schlüssel bleiben geheim", "Keys stay secret",
          "Die Zugangsdaten der Konten liegen nur an einem geschützten Ort auf dem Server, nie in Dateien des Projekts und nie im Chat.",
          "The account credentials are kept only in a protected place on the server, never in project files and never in the chat.")]
    return '<div class="grid grid5">' + "".join(karte(td, te, pd, pe, REGEL_ICO[i]) for i, td, te, pd, pe in k) + "</div>"


# ------------------------------------------------------------------ 7 Ordnen
def bild_som():
    gruppen = {(0, 0): "sattel", (1, 0): "sattel", (0, 1): "sattel", (1, 1): "sattel", (2, 0): "sattel",
               (4, 0): "flach", (5, 0): "flach", (6, 0): "flach", (5, 1): "flach", (6, 1): "flach",
               (3, 1): "afr", (3, 2): "afr",
               (0, 3): "pult", (1, 3): "pult", (1, 2): "pult", (0, 2): "pult",
               (4, 3): "falter", (5, 3): "falter", (5, 2): "falter", (6, 3): "falter"}
    s = ""
    for c in range(7):
        for r in range(4):
            x, y = 24 + c * 56, 14 + r * 52
            s += f'<rect class="zelle" x="{x}" y="{y}" width="54" height="50" rx="3"/>'
            if (c, r) in gruppen:
                s += haus(x + 13, y + 40, 28, 16, gruppen[(c, r)], "r" if gruppen[(c, r)] == "falter" else "hg")
    s += T("leere Felder trennen die Gruppen", "empty cells separate the groups", 220, 236, "kl")
    return s


def bild_atlas():
    formen = [("Riegel", "Bar"), ("Keil", "Wedge"), ("Hof", "Courtyard"), ("Turm", "Tower"), ("Versatz", "Offset")]
    daecher = [("flach", "flat"), ("A-Frame", "A-frame"), ("Faltwerk", "folded"), ("geschwungen", "curved")]
    besetzt = {(0, 0): 3, (1, 0): 1, (0, 1): 1, (2, 2): 1, (3, 0): 2, (4, 3): 1, (1, 3): 2}
    s = '<defs><pattern id="schraffur" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line class="lg" x1="0" y1="0" x2="0" y2="6"/></pattern></defs>'
    for c, (de, en) in enumerate(formen):
        s += T(de, en, 124 + c * 66, 24, "kl")
    for r, (de, en) in enumerate(daecher):
        y = 34 + r * 44
        s += T(de, en, 84, y + 26, "kl", "end")
        for c in range(5):
            x = 92 + c * 66
            n = besetzt.get((c, r), 0)
            s += f'<rect class="{"zelle" if n else "sch"}" x="{x}" y="{y}" width="64" height="42"/>'
            for k in range(n):
                s += haus(x + 6 + k * 19, y + 34, 15, 10, DAECHER[(c + r + k) % 5], "hg")
    s += '<rect class="kastb" x="290" y="122" width="64" height="42"/>'
    s += '<path class="ar" d="M322 168 Q 322 200 300 214" marker-end="url(#spitze)"/>'
    s += T("Lücke: Hier sucht die nächste Studie", "Gap: the next study looks here", 290, 230, "kl", "end")
    return s


def bild_wand():
    import math
    s = ""
    mx, my = 220, 120
    ring = [(mx + 92 * math.cos(a), my + 74 * math.sin(a)) for a in [i * math.pi / 4 for i in range(8)]]
    aussen = [(mx + 178 * math.cos(a), my + 104 * math.sin(a)) for a in [i * math.pi / 6 + .26 for i in range(12)]]
    for x, y in ring:
        s += f'<line class="lb" x1="{mx}" y1="{my}" x2="{x:.1f}" y2="{y:.1f}" style="stroke-width:1;stroke-dasharray:3 2"/>'
    def blatt(x, y, b, cls):
        return (f'<rect class="{cls}" x="{x - b / 2:.1f}" y="{y - b * .4:.1f}" width="{b}" height="{b * .8:.1f}" rx="2"/>'
                f'<path class="lg" d="M{x - b / 3:.1f} {y:.1f} H{x + b / 3:.1f} M{x:.1f} {y - b * .25:.1f} V{y + b * .25:.1f}"/>')
    for x, y in aussen:
        s += blatt(x, y, 30, "hg")
    for x, y in ring:
        s += blatt(x, y, 34, "hg")
    s += blatt(mx, my, 46, "r")
    s += T("typischstes Bild in der Mitte", "most typical image in the centre", mx, 248, "kl")
    return s


# ------------------------------------------------------------------ 8 Entstehung
def bild_reihenfolge():
    k = [("Fragen", "Questions", [("Claude fragt nach und", "Claude asks questions"), ("schlägt Wege vor", "and suggests options")]),
         ("Spezifikation", "Specification", [("Abschnitt für Abschnitt", "section by section,"), ("besprochen, ergänzt", "discussed, extended")]),
         ("Plan mit Tests", "Plan with tests", [("12 Aufgaben, jede", "12 tasks, each"), ("mit Tests vorab", "with tests first")]),
         ("Umsetzen", "Implement", [("Probelauf, dann ein", "dry run, then a"), ("erster Post zum Test", "first test post")])]
    s = ""
    for i, (td, te, zl) in enumerate(k):
        x = 10 + i * 220
        s += kasten(x, 14, 190, 92, "kastb" if i == 1 else "kast") + f'<text class="n2" x="{x + 14}" y="38">{i + 1}</text>'
        s += T(td, te, x + 30, 38, "kt", "start") + zeilen(zl, x + 14, 64, "kl", "start")
        if i < 3:
            s += pfeil(x + 194, 60, x + 216, 60)
    return s


def bild_zeitleiste():
    X = lambda d: 70 + (d - 8) * 52
    s = f'<line class="lg" x1="{X(8) - 10}" y1="120" x2="{X(22) + 30}" y2="120"/>'
    s += f'<line class="lb" x1="{X(8)}" y1="120" x2="{X(10)}" y2="120" style="stroke-width:5;stroke-linecap:round"/>'
    for d in range(8, 23):
        s += f'<line class="lg" x1="{X(d)}" y1="116" x2="{X(d)}" y2="124"/>'
    ereignisse = [(8, True, [("Spezifikation,", "specification,"), ("Plan, Umsetzung", "plan, build")], False),
                  (9, False, [("erster Post", "first post"), ("auf Instagram", "on Instagram")], False),
                  (10, True, [("Pflegelauf auf", "maintenance run"), ("Knopfdruck; Bluesky,", "by button; Bluesky,"), ("LinkedIn", "LinkedIn")], False),
                  (11, False, [("Facebook-Seite", "Facebook page")], False),
                  (13, True, [("Ausarbeitung", "detailed design"), ("mit Archicad", "with Archicad")], False),
                  (14, False, [("„Gepostete", "“posted ones"), ("bleiben“", "stay”")], False),
                  (17, True, [("Mastodon,", "Mastodon,"), ("Stilfamilie Science", "Science style family")], False),
                  (22, True, [("Umzug auf", "move to"), ("entwurfsforschung.de", "entwurfsforschung.de")], False)]
    for d, oben, zl, rot in ereignisse:
        x = X(d)
        cls_k = "knr" if rot else "knf"
        s += f'<circle class="{cls_k}" cx="{x}" cy="120" r="4.5"/>'
        if oben:
            y0 = 100 - 15 * (len(zl) - 1)
            s += f'<line class="lg" x1="{x}" y1="97" x2="{x}" y2="114"/>'
            s += zeilen(zl, x, y0 - 8, "kl")
        else:
            s += f'<line class="lg" x1="{x}" y1="126" x2="{x}" y2="138"/>'
            s += zeilen(zl, x, 152, "klr" if rot else "kl")
        s += T(f"{d}.11.", f"{d} Nov", x, 142, "ax") if d in (8, 22) else ""
    return s


# ------------------------------------------------------------------ 9 Grenzen
def bild_quote():
    s = ""
    for i in range(100):
        c, r = i % 10, i // 10
        x, y = 20 + c * 15, 14 + r * 15
        cls = "rr" if i < 6 else ("unsicher" if i < 10 else "hg")
        s += f'<rect class="{cls}" x="{x}" y="{y}" width="12" height="12" rx="2"/>'
    s += zeilen([("6 bis 10 von 100 KI-Bildern", "6 to 10 of 100 AI images"), ("wichen schwer vom", "deviated badly from"),
                 ("3D-Modell ab", "the 3D model"), ("(Durchsicht 10.11.2026)", "(review of 10 Nov 2026)")], 190, 34, "kl", "start", 17)
    s += '<rect class="rr" x="190" y="112" width="12" height="12" rx="2"/>' + T("6 von 100", "6 of 100", 208, 122, "kl", "start")
    s += '<rect class="unsicher" x="190" y="132" width="12" height="12" rx="2"/>' + T("bis zu 4 weitere", "up to 4 more", 208, 142, "kl", "start")
    return s


# ------------------------------------------------------------------ Seite
CSS_EXTRA = r"""
.hg{fill:var(--soft);stroke:var(--grey);stroke-width:1}
.zelle{fill:none;stroke:var(--line);stroke-width:1}
.sch{fill:url(#schraffur);stroke:var(--line);stroke-width:1}
.unsicher{fill:none;stroke:var(--red);stroke-width:1.2;stroke-dasharray:2 2}
.ro{font-size:9.5px;fill:var(--muted);letter-spacing:.08em}
.rob{font-size:9.5px;fill:var(--blue);letter-spacing:.08em;font-weight:600}
.ofb{font-size:9.5px;fill:var(--blue)}
.klr{font-size:11px;fill:var(--red)}
.zb{font-size:15px;font-weight:600;fill:var(--blue)}
.zg{font-size:15px;fill:var(--grey)}
.ic{font-size:11px;fill:var(--blue);font-family:"Geist Mono",ui-monospace,monospace}
.iq{font-size:26px;font-weight:300;fill:var(--blue)}
.n2{font-family:"Geist Mono",ui-monospace,monospace;font-size:13px;fill:var(--blue)}
.zitat{font-style:italic;font-size:14.5px;color:var(--ink);border-left:2px solid var(--line);padding-left:10px;margin-top:10px!important}
.zwei .tafel+.tafel{margin-top:14px}
.oben{margin-top:18px}
.quellen a{overflow-wrap:anywhere}
.grid3{grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}
.grid5{grid-template-columns:repeat(auto-fit,minmax(min(100%,196px),1fr))}
"""

NAV = [("aufgabe", "Worum es geht", "What it is about"), ("herkunft", "Woher", "Where from"), ("weg", "Der Weg", "The path"),
       ("stile", "18 Stile", "18 styles"), ("lauf", "Täglicher Lauf", "Daily run"), ("regeln", "Regeln", "Rules"),
       ("ordnen", "Karte und Atlas", "Map and atlas"), ("entstehung", "Entstehung", "How it was built"),
       ("grenzen", "Grenzen", "Limits"), ("planung", "Für die Planung", "For planning")]

inhalt = ""

# 1 ---------------------------------------------------------------
inhalt += abschnitt("aufgabe", "Tausend Varianten – und dann?", "A thousand variants – and then what?",
    '<div class="zwei"><div>'
    + P("Unsere <b>Konzeptstudie Gartenatelier</b> erzeugt am Computer Tausende Entwürfe für ein kleines Atelier in einem Garten in Weimar. "
        "Jede Variante hat eine andere Form, ein anderes Dach, eine andere Fassade. Aber was nützen tausend Entwürfe, die niemand sieht?",
        "Our <b>Garden Studio concept study</b> generates thousands of designs for a small studio in a garden in Weimar on the computer. "
        "Each variant has a different form, a different roof, a different façade. But what use are a thousand designs that nobody sees?")
    + P("<b>Design Explorations</b> macht daraus eine öffentliche Sammlung. Jede Variante erscheint mit Bildern, Plänen und Kennzahlen im "
        "<b>Design Explorer</b>, einer Webseite zum Stöbern (im Code heißt sie Viewer). Und jeden Morgen geht auf jeder Plattform eine andere Variante online: "
        "auf Instagram, Bluesky, LinkedIn, Facebook und Mastodon.",
        "<b>Design Explorations</b> turns them into a public collection. Every variant appears with images, drawings and key figures in the "
        "<b>Design Explorer</b>, a website for browsing (called the viewer in the code). And every morning a different variant goes online on each platform: "
        "on Instagram, Bluesky, LinkedIn, Facebook and Mastodon.")
    + P("Zu jedem Post gehört ein englischer Text in einem literarischen Stil – mal als Gedicht nach Goethe, mal als Dada-Reim, "
        "mal als Immobilienanzeige. Alles läuft automatisch. Ein Mensch entscheidet vorher, was überhaupt in die Sammlung kommt.",
        "Every post comes with an English text in a literary style – sometimes a poem after Goethe, sometimes a Dada rhyme, "
        "sometimes an estate agent’s listing. Everything runs automatically. A human decides beforehand what goes into the collection in the first place.")
    + "</div>"
    + bild(IMG + "design_explorations_de_haus.webp", "KI-Bild einer Variante: Gartenatelier mit Holzfassade auf Stützen im Herbstgarten",
           "AI image of a variant: garden studio with timber façade on stilts in an autumn garden",
           "Eine Variante, wie sie gepostet wird", "One variant as it is posted",
           "KI-Bilder, also mit künstlicher Intelligenz erzeugte Bilder, stehen in jedem Post vorn. Der Vermerk unten sagt, mit welchem Bildmodell es entstand.",
           "AI images, that is images generated with artificial intelligence, come first in every post. The note at the bottom says which image model made it.")
    + "</div>"
    + f'<figure class="tafel diag oben">{svg(bild_ueberblick(), "0 0 866 226", "Vom Archiv zum Post", 866)}'
    + f'<figcaption>{L("<b>Vom Archiv zum Post</b>Viele Varianten liegen im Archiv. Der Design Explorer zeigt sie alle. Jeden Tag bekommt jede Plattform eine andere Variante (blau).", "<b>From archive to post</b>Many variants lie in the archive. The Design Explorer shows them all. Every day each platform gets a different variant (blue).")}</figcaption></figure>'
    + '<div class="zahlen">'
    + zahl("18", "Begleittexte je Variante", "captions per variant")
    + zahl("5", "Plattformen, jeden Tag", "platforms, every day")
    + zahl("04:44", "Uhr: Zeit des täglichen Posts", "the time of the daily post")
    + zahl("222", "Varianten im Archiv am 8.12.2026: 219 ausgearbeitet, 134 gepostet", "variants in the archive on 8 Dec 2026: 219 worked out, 134 posted")
    + zahl("3", "Tage vom ersten Absatz bis zum täglichen Lauf", "days from the first paragraph to the daily run")
    + "</div>")

# 2 ---------------------------------------------------------------
inhalt += abschnitt("herkunft", "Woher die Varianten kommen", "Where the variants come from",
    P("Alle Ateliers stammen aus der Konzeptstudie, einer App in unserem KI Lab. Sie erzeugt Varianten nach einem Rezept, prüft sie gegen "
      "feste Bedingungen und lässt sie mit KI als Bild darstellen. Konzeptstudie und Design Explorer sind getrennte Werkzeuge. "
      "Verbunden sind sie nur über einen Ordner, das <b>Archiv</b>, und eine Anleitung, wie man darin ablegt.",
      "All the studios come from the concept study, an app in our AI Lab. It generates variants from a recipe, checks them against "
      "fixed conditions and has them rendered as images by AI. Concept study and Design Explorer are separate tools. "
      "They are connected only by a folder, the <b>archive</b>, and a guide on how to file things in it.")
    + '<div class="paar2">'
    + tafel(svg(bild_kreislauf(), "0 0 440 222", "Kreislauf"), "Ein Kreislauf", "A cycle",
            "Die Konzeptstudie füllt das Archiv. Das Archiv meldet zurück, welche Kombinationen noch fehlen; die nächste Generation bringt sie öfter.",
            "The concept study fills the archive. The archive reports back which combinations are still missing; the next generation produces them more often.")
    + tafel(svg(bild_neu(), "0 0 440 240", "Nur Neues"), "Nur was neu ist", "Only what is new",
            "Eine Variante muss sich von jeder abgelegten in mindestens 2 sichtbaren Merkmalen unterscheiden. Den Grundriss sieht man von außen nicht, er zählt darum nicht.",
            "A variant must differ from every filed one in at least 2 visible features. You cannot see the floor plan from outside, so it does not count.")
    + "</div>"
    + '<h3 style="margin-top:30px">' + L("Erst ausgearbeitet, dann gezeigt", "First worked out, then shown") + "</h3>"
    + P("Ein schönes Bild ist noch kein Gebäude. Darum nimmt der Design Explorer seit dem 13.11.2026 eine neue Variante erst an, wenn sie <b>ausgearbeitet</b> ist: "
        "mit Grundriss, einem Gebäudemodell im Planungsprogramm Archicad, Eingabeplan, Präsentationsplan, Detail, Konstruktion und Kosten. "
        "Varianten, die schon vorher angenommen waren, bleiben in der Sammlung. Am 8.12.2026 waren 219 der 222 Varianten im Archiv ausgearbeitet.",
        "A nice picture is not yet a building. So since 13 Nov 2026 the Design Explorer accepts a new variant only once it has been <b>worked out</b>: "
        "with floor plan, a building model in the design software Archicad, planning application drawing, presentation drawing, detail, structure and costs. "
        "Variants that had been accepted before stay in the collection. On 8 Dec 2026, 219 of the 222 variants in the archive had been worked out.")
    + P("Das erledigt eine Kette von Skripten, also kleinen Programmen, die festgelegte Schritte selbsttätig ausführen. Sie laufen auf einem Rechner mit Archicad, ganz ohne Maus und Tastatur.",
        "This is done by a chain of scripts, small programs that carry out a fixed set of steps on their own. They run on a computer with Archicad, without mouse or keyboard.")
    + film([(aus_bauteile(), "0 0 160 120", "Bauteile", "Building parts", "Aus dem Code der Variante entsteht ein Modell aller Bauteile.", "The variant’s code yields a model of all building parts."),
            (aus_verbessern(), "0 0 160 120", "Verbessern", "Improve", "Ein Optimierer, ein Programm, das den Entwurf nach festen Regeln verbessert, prüft etwa Bewegungsflächen und Licht und behebt, was er kann.", "An optimiser, a program that improves the design according to fixed rules, checks for example circulation space and daylight and fixes what it can."),
            (aus_detail(), "0 0 160 120", "Detail", "Detail", "Ein Tragwerk und ein Detail als echter Schnitt, passend zur Dachform.", "A structure and a detail as a real section, matching the roof form."),
            (aus_kosten(), "0 0 160 120", "Kosten", "Costs", "Mengen, Kosten und Treibhauspotenzial (der mögliche Beitrag zur Erderwärmung), verglichen mit allen anderen Varianten.", "Quantities, costs and global warming potential (the possible contribution to global warming), compared with all other variants."),
            (aus_plan(), "0 0 160 120", "Archicad", "Archicad", "Ein Skript baut das Modell und speichert den Eingabeplan als PDF.", "A script builds the model and saves the planning application drawing as a PDF.")])
    + '<div class="zwei oben"><div>'
    + P("Keine Variante wird von Hand korrigiert. Was die Prüfungen finden und nicht beheben, steht als <b>offener Befund</b> unter den Bildern. "
        "Findet die Kette einen Widerspruch, etwa zwischen Modell und Kosten, wird das Programm verbessert – nicht die einzelne Variante.",
        "No variant is corrected by hand. What the checks find and do not fix is listed as an <b>open finding</b> under the images. "
        "If the chain finds a contradiction, say between model and costs, the program is improved – not the single variant.")
    + lehre("Archicad macht fehlende Entwurfsregeln sichtbar", "Archicad reveals missing design rules",
            "Erst beim Bauen in Archicad fiel auf, dass der Konzeptstudie Bedingungen fehlten: etwa der Zugang zum Wintergarten oder Oberlichter, die über Wänden lagen. Korrigiert wurde an der Quelle.",
            "Only when building in Archicad did it become clear that the concept study lacked conditions: for example access to the winter garden, or skylights that sat above walls. The fix was made at the source.")
    + '<div class="zahlen">' + zahl("219", "von 222 Varianten ausgearbeitet (8.12.2026)", "of 222 variants worked out (8 Dec 2026)")
    + zahl("52", "Minuten für 113 Varianten, 38 davon neu in Archicad (17.11.2026)", "minutes for 113 variants, 38 of them newly built in Archicad (17 Nov 2026)") + "</div>"
    + "</div>"
    + bild(IMG + "design_explorations_de_befunde.webp", "Liste offener Befunde einer Variante im Design Explorer",
           "List of unresolved findings for a variant in the Design Explorer",
           "Offene Befunde", "Unresolved findings",
           "Fehler und Hinweise, die die Prüfungen gefunden, aber nicht behoben haben – je Schritt, so wie die Prüfungen sie schrieben.",
           "Errors and notes that the checks found but did not fix – per step, as the checks wrote them.")
    + "</div>")

# 3 ---------------------------------------------------------------
inhalt += abschnitt("weg", "Der Weg einer Variante", "The path of a variant",
    P("Das System besteht aus wenigen, klar getrennten Teilen. Jeder Teil hat eine Aufgabe und einen Ort, an den er schreibt. "
      "So kann eine Sitzung Varianten ablegen, eine zweite Texte schreiben und der Server posten, ohne dass sie sich in die Quere kommen. "
      "Die Texte entstehen im <b>Pflegelauf</b>: einem Arbeitsdurchgang, in dem Claude, ein KI-Modell von Anthropic, neue Varianten ansieht, ihre Texte schreibt und mit Tests prüft.",
      "The system consists of a few clearly separated parts. Each part has one job and one place it writes to. "
      "So one session can file variants, a second can write texts and the server can post, without getting in each other’s way. "
      "The texts are written in the <b>maintenance run</b>: a working pass in which Claude, an AI model by Anthropic, looks at new variants, writes their texts and checks them with tests.")
    + f'<figure class="tafel diag oben">{svg(bild_weg(), "0 38 870 248", "Weg einer Variante", 870)}'
    + f'<figcaption>{L("<b>Sechs Stationen</b>Blau umrandet: wo ein Mensch entscheidet und wo Claude schreibt. Alles andere erledigen Programme. Der Design Explorer zeigt jeden Text, bevor er gepostet wird.", "<b>Six stations</b>Outlined in blue: where a human decides and where Claude writes. Programs do everything else. The Design Explorer shows every text before it is posted.")}</figcaption></figure>'
)

# 4 ---------------------------------------------------------------
inhalt += abschnitt("stile", "Ein Haus, achtzehnmal erzählt", "One house, told eighteen times",
    '<div class="zwei"><div>'
    + P("Vorbild ist Raymond Queneaus Buch „Exercices de style“ (1947): dieselbe kleine Geschichte, 99-mal anders erzählt. "
        "Die Idee kam aus der ersten Übung unserer Studierenden: einen Entwurf als Gedicht, Manifest oder albernen Reim beschreiben – "
        "„Ohne einen Glaspalast / ist das Leben eine Last“ (Paul Scheerbart).",
        "The model is Raymond Queneau’s book “Exercices de style” (1947): the same little story, told 99 different ways. "
        "The idea came from our students’ first exercise: describing a design as a poem, a manifesto or a silly rhyme – "
        "“Ohne einen Glaspalast / ist das Leben eine Last” (“Without a glass palace, life is a burden”, Paul Scheerbart).")
    + P("Für jede Variante schreibt Claude <b>18 englische Texte</b>: sechs Stilfamilien in je drei Längen. Lustig und kreativ soll es sein, Albernheit ist erwünscht.",
        "For every variant Claude writes <b>18 English texts</b>: six style families in three lengths each. They should be funny and creative; silliness is welcome.")
    + lehre("Erfunden wird die Poesie, nicht die Architektur", "The poetry is invented, not the architecture",
            "Zahlen und Merkmale kommen nur aus den Daten der Variante. Mindestens ein echtes Merkmal steht in jedem Text: Form, Dach, Drehung, Fläche oder die Stimmung des Bildes.",
            "Numbers and features come only from the variant’s data. Every text contains at least one real feature: form, roof, rotation, area or the mood of the image.")
    + P("Nachgeahmt werden Ton und Form, mit eigenen Worten, nicht zitiert. Lebende Autorinnen und Autoren dienen nur als Stil („after Venturi“), sie sprechen nie selbst.",
        "Tone and form are imitated in our own words, not quoted. Living authors serve only as a style (“after Venturi”); they never speak themselves.")
    + "</div>"
    + tafel(svg(bild_matrix(), "0 0 440 282", "18 Texte"), "18 Texte je Variante", "18 texts per variant",
            "Bluesky und Mastodon bekommen die kurze Fassung, Instagram, Facebook und LinkedIn die mittlere. Die lange ist nur für Posts von Hand. Dada und Alltag kommen öfter dran.",
            "Bluesky and Mastodon get the short version, Instagram, Facebook and LinkedIn the medium one. The long one is only for posts by hand. Dada and everyday genres come up more often.")
    + "</div>"
    + stilkarten()
    + P("Die Beispielzeilen stammen aus unserem Stilleitfaden für Claude.", "The sample lines come from our style guide for Claude.", "klein")
    + '<div class="paar2">'
    + bild(IMG + "design_explorations_de_variante.webp", "Einzelansicht einer Variante mit Bildern und Gedicht nach Schiller",
           "Detail view of a variant with images and a poem after Schiller",
           "Einzelansicht im Design Explorer", "Detail view in the Design Explorer",
           "Links die Bilder, rechts Stilfamilie und Länge zum Umschalten – hier eine Ballade nach Schiller.",
           "Images on the left, style family and length to switch on the right – here a ballad after Schiller.")
    + tafel(svg(bild_laengen(), "0 0 440 192", "Längen"), "Kürzen? Nein, kürzer wählen", "Cut it? No, choose shorter",
            "Jede Plattform hat eine Grenze. Passt ein Text nicht, nimmt der Lauf die kürzere Fassung desselben Stils, statt mitten im Satz abzuschneiden.",
            "Every platform has a limit. If a text does not fit, the run takes the shorter version of the same style instead of cutting off mid-sentence.")
    + "</div>")

# 5 ---------------------------------------------------------------
inhalt += abschnitt("lauf", "Jeden Morgen um 04:44 Uhr", "Every morning at 04:44",
    P("Der tägliche Lauf ist ein kleines Programm auf unserem Webserver. Er braucht keine KI und keinen Menschen. Für jede eingeschaltete Plattform "
      "geht er dieselben fünf Schritte:",
      "The daily run is a small program on our web server. It needs neither AI nor a human. For every platform that is switched on, "
      "it goes through the same five steps:")
    + film([(lauf_waehlen(), "0 0 160 120", "Wählen", "Select", "Die älteste Variante, die Texte hat und noch nirgends erschienen ist.", "The oldest variant that has texts and has not appeared anywhere yet."),
            (lauf_stil(), "0 0 160 120", "Stil", "Style", "Das Programm lost eine Stilfamilie aus; manche kommen öfter dran. Die Familie des letzten Posts ist ausgeschlossen.", "The program picks a style family at random; some come up more often. The family of the previous post is excluded."),
            (lauf_post(), "0 0 160 120", "Zusammensetzen", "Compose", "Stiltext, KI-Vermerk, Link zum Projekt und Hashtags.", "Style text, AI note, link to the project and hashtags."),
            (lauf_posten(), "0 0 160 120", "Posten", "Post", "Je Plattform ein Post. Scheitert eine, laufen die anderen weiter.", "One post per platform. If one fails, the others carry on."),
            (lauf_logbuch(), "0 0 160 120", "Notieren", "Log", "Das Logbuch hält jeden Versuch fest, mit Link oder dem Grund des Fehlers.", "The log records every attempt, with the link or the reason for the failure.")])
    + '<div class="zwei oben"><div>'
    + P("Jeder Post sagt drei Dinge: dass das Bild mit KI entstanden ist, dass es eine Zusammenarbeit von Reinhard König und Claude ist, "
        "und wo das Projekt erklärt wird. Die Vorschau im Design Explorer entsteht mit demselben Programm wie der echte Post. "
        "Was man dort liest, wird genau so veröffentlicht.",
        "Every post says three things: that the image was made with AI, that it is a collaboration between Reinhard König and Claude, "
        "and where the project is explained. The preview in the Design Explorer is produced by the same program as the real post. "
        "What you read there is exactly what gets published.")
    + P("Der Lauf passt auch auf sich selbst auf. Er warnt, wenn ein Post scheitert, wenn der Zugang zu einer Plattform in weniger als 14 Tagen abläuft "
        "und wenn der Vorrat an Varianten nur noch für weniger als 14 Tage reicht. Die Warnung steht als farbiges Band im Design Explorer und auf seiner Statusseite.",
        "The run also monitors itself. It warns when a post fails, when access to a platform expires in less than 14 days "
        "and when the stock of variants will last less than 14 more days. The warning appears as a coloured band in the Design Explorer and on its status page.")
    + lehre("Adventskalender und Pause", "Advent calendar and pause",
            "Vom 1. bis 24. Dezember 2026 beginnt jeder Post mit dem KI-Bild einer Kalendertür und einem kurzen Adventsspruch vor dem Text. Variante, Stil und Länge dafür sind je Tag und Plattform vorab geplant. Nach dem 24. Dezember 2026 pausieren die geplanten Posts; Posts von Hand bleiben möglich.",
            "From 1 to 24 December 2026 every post opens with an AI image of a calendar door and a short Advent saying before the text. Variant, style and length are planned in advance for each day and platform. After 24 December 2026 the scheduled posts pause; posts by hand remain possible.")
    + "</div>"
    + bild(IMG + "design_explorations_de_vorschau.webp", "Vorschau eines Instagram-Posts mit Lautgedicht nach Hugo Ball",
           "Preview of an Instagram post with a sound poem after Hugo Ball",
           "So sieht der Post aus", "How the post looks",
           "Die Vorschau zeigt den Post im Rahmen jeder Plattform. Hier der Instagram-Post vom 9.11.2026, ein Lautgedicht nach Hugo Ball.",
           "The preview shows the post in the frame of each platform. Here the Instagram post of 9 Nov 2026, a sound poem after Hugo Ball.")
    + "</div>")

# 6 ---------------------------------------------------------------
inhalt += abschnitt("regeln", "Ohne Freigabe – aber mit strengen Regeln", "Without approval – but with strict rules",
    P("Die wichtigste Entscheidung des Projekts: Die Posts werden vorher nicht von Hand kontrolliert. Das geht nur, weil die Kontrolle an anderen Stellen liegt "
      "und weil vorher genau festgelegt wurde, was nie passieren darf. Diese Regeln stehen in der Spezifikation und sind als Tests geschrieben.",
      "The most important decision of the project: the posts are not checked by hand beforehand. That only works because the control sits elsewhere "
      "and because it was laid down in advance exactly what must never happen. These rules are in the specification and are written as tests.")
    + f'<figure class="tafel diag oben">{svg(bild_kontrolle(), "0 22 870 160", "Kontrolle", 870)}'
    + f'<figcaption>{L("<b>Wo kontrolliert wird</b>Der Mensch entscheidet vorn, beim Ablegen, und im Design Explorer, solange eine Variante noch nicht gepostet ist. Der Post selbst läuft ohne Freigabe.", "<b>Where control happens</b>The human decides up front, when filing, and in the Design Explorer while a variant has not been posted yet. The post itself runs without approval.")}</figcaption></figure>'
    + regelkarten()
    + lehre("Gepostete bleiben", "Posted ones stay",
            "Posts werden nie zurückgezogen (Entscheidung vom 14.11.2026). Eine gepostete Variante mit Fehlern bleibt im Design Explorer stehen, mit ihren offenen Befunden. Die Sammlung soll zeigen, was die Werkzeuge können und wo sie scheitern.",
            "Posts are never withdrawn (decision of 14 Nov 2026). A posted variant with errors stays in the Design Explorer, together with its open findings. The collection is meant to show what the tools can do and where they fail."))

# 7 ---------------------------------------------------------------
inhalt += abschnitt("ordnen", "Viele Varianten ordnen: Karte, Atlas, Bilderwand", "Ordering many variants: map, atlas, image wall",
    P("Bei mehr als hundert Varianten hilft eine Liste allein nicht weiter. Der Design Explorer bietet darum drei weitere Ordnungen.",
      "With more than a hundred variants a list alone does not help much. So the Design Explorer offers three further ways of ordering them.")
    + '<div class="paar2">'
    + tafel(svg(bild_som(), "0 0 440 246", "Karte"), "Die Karte", "The map",
            "Eine selbstorganisierende Karte legt ähnliche Häuser nebeneinander – gerechnet aus Form, Dach, Zusatz, Grundriss, Fassade und einigen Kennzahlen.",
            "A self-organising map places similar houses next to each other – computed from form, roof, add-on, floor plan, façade and some key figures.")
    + tafel(svg(bild_atlas(), "0 0 440 240", "Typen-Atlas"), "Der Typen-Atlas", "The type atlas",
            "Eine Tabelle aus zwei Merkmalen, etwa Form mal Dach. Schraffierte Felder sind Kombinationen, die es noch nicht gibt.",
            "A table of two features, such as form by roof. Hatched cells are combinations that do not exist yet.")
    + "</div>"
    + '<div class="zwei oben">'
    + tafel(svg(bild_wand(), "0 0 440 258", "Bilderwand"), "Die Bilderwand", "The image wall",
            "Sie zeigt alle Bilder einer Art, etwa alle Grundrisse. Das typischste steht in der Mitte, ähnliche Bilder ziehen sich wie an Federn zueinander.",
            "It shows all images of one kind, for example all floor plans. The most typical one sits in the centre; similar images pull towards each other as if on springs.")
    + "<div>"
    + P("Ähnlich heißt dabei nicht für jede Bildart dasselbe. Bei Innenraumbildern zählt nur, wie sie aussehen. Bei Plänen zählen vor allem die Merkmale des Entwurfs, "
        "bei Details das Material, bei Kostenblättern die Kennwerte. Das haben wir so eingestellt, weil reines Aussehen Pläne nicht sinnvoll ordnete.",
        "Similar does not mean the same for every kind of image. For interior images only their appearance counts. For drawings it is mainly the design’s features, "
        "for details the material, for cost sheets the key figures. We set it up this way because appearance alone did not order drawings sensibly.")
    + lehre("Lücken zeigen, wo gesucht wird", "Gaps show where to search",
            "Der Atlas zeigt, welche Kombinationen noch fehlen; sie sind schraffiert. Diese Lücken gibt das Archiv an die Konzeptstudie zurück. Mit „auf Archivlücken ausrichten“ bringt sie das, was fehlt, in der nächsten Generation öfter hervor.",
            "The atlas shows which combinations are still missing; they appear as hatched cells. The archive reports these gaps back to the concept study. With “align to archive gaps” it produces what is missing more often in the next generation.")
    + P('Wie Karte, Ähnlichkeit und Bilderwand genau gerechnet werden, steht auf der <a href="/lab/methode/design-explorer/">Methodenseite</a>.',
        'Exactly how the map, similarity and image wall are computed is described on the <a href="/lab/methode/design-explorer/">method page</a>.', "klein")
    + "</div></div>")

# 8 ---------------------------------------------------------------
inhalt += abschnitt("entstehung", "In drei Tagen gebaut, im Betrieb gewachsen", "Built in three days, grown in operation",
    P("Design Explorations entstand vom 8. bis 10. November 2026 im Gespräch mit Claude Code, einem KI-Agenten, der selbst Dateien schreibt, "
      "Befehle ausführt und testet. Am Anfang stand kein Pflichtenheft, sondern ein Absatz in eigenen Worten. Dann ging es in einer festen Reihenfolge weiter:",
      "Design Explorations was created from 8 to 10 November 2026 in conversation with Claude Code, an AI agent that writes files, "
      "runs commands and tests on its own. It started not with a requirements document but with a paragraph in our own words. Then it went on in a fixed order:")
    + f'<figure class="tafel diag oben">{svg(bild_reihenfolge(), "0 0 880 120", "Reihenfolge", 880)}'
    + f'<figcaption>{L("<b>Erst fragen, dann bauen</b>Die kurzen Ergänzungen zur Spezifikation entschieden über das ganze System, etwa „es darf nie Doppelposts geben“.", "<b>Ask first, then build</b>The short additions to the specification decided the whole system, for example “there must never be duplicate posts”.")}</figcaption></figure>'
    + f'<figure class="tafel diag oben">{svg(bild_zeitleiste(), "0 30 880 150", "Zeitleiste", 880)}'
    + f'<figcaption>{L("<b>Vom ersten Post bis zum eigenen Server</b>Blau: die drei Tage des Baus. Danach kamen Plattformen, die Ausarbeitung und eine sechste Stilfamilie dazu. Weil der Rechner der Universität ausfiel, der die Abläufe startete, und ein Post ausblieb, zog der Betrieb am 22.11. auf entwurfsforschung.de um.", "<b>From the first post to our own server</b>Blue: the three days of building. After that came more platforms, the detailed design and a sixth style family. Because the university machine that started the jobs failed and a post was missed, operation moved to entwurfsforschung.de on 22 Nov.")}</figcaption></figure>'
    + '<div class="zahlen">'
    + zahl("75", "Commits (gespeicherte Stände des Codes) in den drei Tagen, 24 davon am ersten", "commits (saved sets of changes to the code) in the three days, 24 of them on the first")
    + zahl("12", "Aufgaben im Plan, jede mit Tests vorab", "tasks in the plan, each with tests first")
    + zahl("457", "Tests im Startpaket", "tests in the starter pack")
    + "</div>"
    + '<div class="oben">'
    + P("Wer selbst so etwas bauen will, findet in der Dokumentation ein <b>Startpaket</b>: den Code, den Design Explorer, alle Tests, Anleitungen und Spezifikationen "
        "und drei ausgearbeitete Beispielvarianten mit Texten. Zugangsdaten, Logbuch und Versionsgeschichte sind nicht dabei. Ohne Konten läuft alles, bis auf das Posten selbst.",
        "Anyone who wants to build something similar will find a <b>starter pack</b> in the documentation: the code, the Design Explorer, all tests, guides and specifications "
        "and three worked-out example variants with texts. Credentials, log and version history are not included. Without accounts everything runs except the posting itself.")
    + P("Laut Spezifikation braucht ein neues Projekt keine Programmänderung, nur eine Projektdatei mit drei bis fünf Merkmalen und Varianten, die nach der Anleitung abgelegt sind. Bisher gibt es nur ein Projekt, das Gartenatelier.",
        "According to the specification, a new project needs no change to the program, just a project file with three to five features and variants filed according to the guide. So far there is only one project, the Garden Studio.")
    + "</div>")

# 9 ---------------------------------------------------------------
inhalt += abschnitt("grenzen", "Was nicht klappt und was offen ist", "What does not work and what is open",
    '<div class="zwei">'
    + tafel(svg(bild_quote(), "0 0 440 170", "Fehlerhafte KI-Bilder"), "KI-Bilder irren sich", "AI images get things wrong",
            "Bei unserer Durchsicht vom 10.11.2026 waren 6 bis 10 von 100 KI-Bildern schwer fehlerhaft, je nach Bildmodell. Seit dem 12.11.2026 dient ein Materialbild des Modells als Vorlage; neu gemessen haben wir seitdem nicht.",
            "In our review of 10 Nov 2026, 6 to 10 of 100 AI images were badly flawed, depending on the image model. Since 12 Nov 2026 a material rendering of the model serves as the template; we have not measured again since.")
    + '<div><ul class="plain">'
    + "<li>" + L("<b>Fehler bleiben sichtbar.</b> KI-Dienste stellen manchmal Dächer falsch dar, lassen Türen weg oder fügen Schrift hinzu. Die Bildmerkmale erkennen das nicht; es bleibt die Durchsicht durch Claude im Pflegelauf und durch Menschen im Design Explorer. Was schon gepostet ist, bleibt stehen.",
                 "<b>Errors stay visible.</b> AI services sometimes depict roofs incorrectly, omit doors or add lettering. The image features do not detect this; what remains is the review by Claude in the maintenance run and by people in the Design Explorer. What has been posted stays up.") + "</li>"
    + "<li>" + L("<b>Ähnlich für wen?</b> Ob Karte und Bilderwand so ordnen, wie Menschen Ähnlichkeit sehen, haben wir noch nicht gemessen. Die Bilderwand misst Helligkeit, Kanten und Farbe, keinen Stil.",
                 "<b>Similar to whom?</b> We have not yet measured whether the map and image wall order things the way people see similarity. The image wall measures brightness, edges and colour, not style.") + "</li>"
    + "<li>" + L("<b>Eine Handschrift.</b> Alle Varianten stammen aus einem Generator, dem Programm der Konzeptstudie, das die Varianten erzeugt, und teilen eine Planvorlage. Die Sammlung zeigt Vielfalt innerhalb dieser Handschrift, sie vergleicht keine Handschriften. Ein zweites Projekt, eine städtebauliche Studie, ist angekündigt.",
                 "<b>One design approach.</b> All variants come from one generator, the concept study’s program that produces the variants, and share one drawing template. The collection shows variety within this one design approach; it does not compare different design approaches. A second project, an urban design study, has been announced.") + "</li>"
    + "<li>" + L("<b>Die Stile sind nicht geprüft.</b> Ob ein Text wirklich nach Rilke klingt, beurteilt bisher niemand systematisch.",
                 "<b>The styles are not checked.</b> Whether a text really sounds like Rilke is not yet judged systematically by anyone.") + "</li>"
    + "<li>" + L("<b>Betrieb braucht eigene Technik.</b> Als der Rechner der Universität ausfiel, blieb ein Post aus. Seitdem läuft alles auf unserem eigenen Webserver.",
                 "<b>Operation needs its own infrastructure.</b> When the university machine failed, a post was missed. Since then everything runs on our own web server.") + "</li>"
    + "</ul></div></div>")

# 10 --------------------------------------------------------------
inhalt += abschnitt("planung", "Was folgt daraus für die Planung?", "What does this mean for planning?",
    '<div class="grid grid5">'
    + karte("Variantenstudien brauchen ein Schaufenster", "Variant studies need to be on display",
            "Eine übersichtliche Sammlung hilft, generierte Entwürfe zu betrachten, zu vergleichen und wiederzufinden. Karte und Atlas ordnen viele Varianten zu einer Übersicht – und zeigen die Lücken, die eine nächste Studie gezielt füllen kann.",
            "A clearly organised collection helps people view, compare and find generated designs again. Map and atlas give an overview of many variants – and show the gaps a next study can fill deliberately.")
    + karte("Die Kontrolle wandert nach vorn", "Control happens earlier",
            "Wer automatisch veröffentlicht, prüft nicht mehr jedes Ergebnis. Er legt vorher fest, was nie passieren darf, und lässt Tests darüber wachen. Dieses Prinzip ließe sich auch auf automatisch erzeugte Pläne in Büros und Verwaltungen übertragen; erprobt haben wir es nur hier.",
            "Whoever publishes automatically no longer checks every result. They decide in advance what must never happen and let tests keep watch. The principle could also be applied to automatically generated drawings in offices and public administration; we have only tried it here.")
    + karte("Fehler zeigen statt verstecken", "Show errors, don’t hide them",
            "Offene Befunde neben jeder Variante zeigen ehrlich, was die Werkzeuge noch nicht können. So lässt sich beurteilen, wie weit KI-erzeugte Pläne tragen – und wo ein Mensch nacharbeiten muss.",
            "Open findings next to each variant honestly show what the tools cannot do yet. This makes it possible to judge how far AI-generated drawings go – and where a human has to step in.")
    + karte("Kennzeichnen und Verantwortung tragen", "Label and take responsibility",
            "Jeder Post nennt KI und Urheber. Ein Post ohne Freigabe ist trotzdem unser Post. Die Regeln dafür sind keine Technik, sondern Haltung; im Code stehen sie nur, damit man sie nicht vergessen kann.",
            "Every post names the AI and the authors. A post without approval is still our post. The rules for this are not technology but an attitude; they are in the code only so that nobody can forget them.")
    + karte("Schnittstellen als Anleitung", "Interfaces as a guide",
            "Ein Ordner und eine schriftliche Anleitung genügten, damit zwei getrennt gebaute Werkzeuge zusammenarbeiten. Nach dieser Anleitung lassen sich auch Varianten aus einer anderen App einspielen; erprobt ist das bisher nur mit der Konzeptstudie.",
            "A folder and a written guide were enough for two separately built tools to work together. Following the guide, variants from another app can be fed in as well; so far this has only been tried with the concept study.")
    + "</div>")

QUELLEN = [
    ("Queneau, R. (1947): <i>Exercices de style.</i>", None),
    ("König, R. in Zusammenarbeit mit Claude von Anthropic (2026): Design Explorations – Dokumentation / documentation.", "https://entwurfsforschung.de/lab/doku/#designexplorations"),
    ("König, R. in Zusammenarbeit mit Claude von Anthropic (2026): Methode Design Explorer / AutoPublish.", "https://entwurfsforschung.de/lab/methode/design-explorer/"),
    ("Stilleitfaden für die Begleittexte / style guide for the captions.", "https://entwurfsforschung.de/lab/design-explorations/Stilleitfaden.md"),
    ("Spezifikation AutoPublish (8.11.2026) und Spezifikation Sammlung (9.11.2026) / specifications.", "https://entwurfsforschung.de/lab/design-explorations/Spezifikation_AutoPublish.md"),
    ("ABLAGE.md: Anleitung zum Ablegen von Varianten / guide for filing variants.", "https://entwurfsforschung.de/lab/design-explorations/ABLAGE.md"),
    ("Konzeptstudie Gartenatelier (App) / Garden Studio concept study (app).", "https://entwurfsforschung.de/lab/gartenatelier/"),
]

html = seite(
    doku_id="designexplorations",
    titel=("So funktionieren die Design Explorations", "How Design Explorations works"),
    kicker=("Design Explorations · einfach erklärt", "Design Explorations · explained simply"),
    lead=("Design Explorations zeigt die Varianten unserer Konzeptstudie Gartenatelier öffentlich im Design Explorer. "
          "Jeden Morgen postet es auf fünf Plattformen je eine Variante, mit einem englischen Text in einem anderen literarischen Stil – ganz ohne Freigabe, aber nach strengen Regeln.",
          "Design Explorations shows the variants of our Garden Studio concept study in public in the Design Explorer. "
          "Every morning it posts one variant on each of five platforms, with an English text in a different literary style – without approval, but under strict rules."),
    beschreibung=("Einfach erklärt: wie Design Explorations Varianten der Konzeptstudie Gartenatelier sammelt, ausarbeitet, ordnet und täglich mit Begleittexten in 18 Stilen postet.",
                  "Explained simply: how Design Explorations collects, works out, orders and posts variants of the Garden Studio concept study every day with captions in 18 styles."),
    knoepfe=[("/lab/design-explorer/", "Design Explorer öffnen", "Open the Design Explorer")],
    nav=NAV,
    inhalt=inhalt,
    quellen=QUELLEN,
    css_extra=CSS_EXTRA,
)

META = {
    "titel": {"de": "So funktionieren die Design Explorations", "en": "How Design Explorations works"},
    "kurz": {"de": "Einfach erklärt", "en": "Explained simply"},
    "ziel": {"de": "Einfach erklärt, mit Schaubildern: Archiv und Ausarbeitung, der Weg zum Post, Begleittexte in 18 Stilen, der tägliche Lauf, strenge Regeln statt Freigabe, Karte und Atlas, Grenzen.",
             "en": "Explained simply, with diagrams: archive and detailed design, the path to the post, captions in 18 styles, the daily run, strict rules instead of approval, map and atlas, limits."},
    "cover": "img/designexplorations/design_explorations_de_haus.webp",
}

if __name__ == "__main__":
    schreibe(ORDNER, html, META)
