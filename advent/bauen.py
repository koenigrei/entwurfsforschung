"""Baut den persönlichen Adventskalender nach advent/_bau/ (online /advent/). Wunsch Reinhard König 30.11.2026.

  python advent/bauen.py            → _bau/ mit Seite, Daten und PHP
Die Kalenderdaten und Bilder kommen zur Laufzeit vom Design Explorer (/lab/design-explorer/daten/advent.json).
Logos über kopf.herkunft() (Quelle Planungsgrundlagen/Tutorials/_werkzeuge/mockup).
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026
"""
import hashlib, json, os, shutil, sys

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
BAU = os.path.join(HIER, "_bau")
Q = os.environ.get("PLANUNGSGRUNDLAGEN", "C:/LocalOnlyData/GitHub/Planungsgrundlagen")
sys.path.insert(0, WURZEL)
sys.path.insert(0, HIER)

import pruefe_texte  # noqa: E402

KOPIEREN = ["logik.js", "seite.js", "advent.css", "texte.json", "logik.php", "kern.php", "api.php", "erinnern.php"]

HTACCESS = """# Persönlicher Adventskalender (advent/bauen.py)
<IfModule mod_headers.c>
  <FilesMatch "\\.(html|json)$">
    Header set Cache-Control "no-cache"
  </FilesMatch>
</IfModule>
<FilesMatch "^(kern|logik|erinnern)\\.php$">
  Require all denied
</FilesMatch>
Options -Indexes
"""


def sprueche():
    fehler, vorrat = pruefe_texte.pruefen()
    if fehler:
        sys.exit("Texte nicht in Ordnung:\n" + "\n".join(fehler))
    return vorrat


def kurz(pfad):
    return hashlib.md5(open(pfad, "rb").read()).hexdigest()[:10]


def bauen():
    vorrat = sprueche()
    if os.path.isdir(BAU):
        shutil.rmtree(BAU)
    os.makedirs(BAU)
    with open(os.path.join(BAU, "sprueche.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(vorrat, f, ensure_ascii=False, separators=(",", ":"))
    for n in KOPIEREN:
        if os.path.exists(os.path.join(HIER, n)):
            shutil.copy2(os.path.join(HIER, n), os.path.join(BAU, n))
    with open(os.path.join(BAU, ".htaccess"), "w", encoding="utf-8", newline="\n") as f:
        f.write(HTACCESS)
    for vorlage, ziel in (("vorlage.html", "index.html"), ("datenschutz.vorlage.html", "datenschutz.html")):
        p = os.path.join(HIER, vorlage)
        if not os.path.exists(p):
            continue
        html = open(p, encoding="utf-8").read()
        if "{{HERKUNFT}}" in html:
            import kopf
            html = html.replace("{{HERKUNFT}}", kopf.herkunft(Q)).replace("{{HERKUNFT_CSS}}", kopf.HERKUNFT_CSS)
        for n in ("advent.css", "logik.js", "seite.js", "texte.json", "sprueche.json"):
            if os.path.exists(os.path.join(BAU, n)):
                html = html.replace(f"{{{{V:{n}}}}}", kurz(os.path.join(BAU, n)))
        open(os.path.join(BAU, ziel), "w", encoding="utf-8", newline="\n").write(html)
    englisch()
    print("gebaut:", BAU, sorted(os.listdir(BAU)))


# Englische Einstiegsseite /advent/en/ (Wunsch Reinhard König 1.12.2026, Link für den LinkedIn-Post): gleiche Seite, startet
# englisch, englische Vorschau-Angaben; <base href="/advent/"> lässt alle relativen Adressen (Daten, api.php) auf /advent/ zeigen.
ERSETZEN_EN = [
    ('<html lang="de">', '<html lang="en">'),
    ('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/advent/">'),
    ('content="Ein Adventskalender für dich: jeden Tag ein Türchen an einem Gartenatelier im Schnee, mit einem Unsinnsspruch des Tages."',
     'content="An Advent calendar for you: one little door a day on a garden studio in the snow, with a daily piece of nonsense."'),
    ('<meta property="og:title" content="Ein Adventskalender für dich">', '<meta property="og:title" content="An Advent calendar for you">'),
    ('content="Jeden Tag ein Türchen an einem Gartenatelier im Schnee – vom 1. bis 24. Dezember 2026."',
     'content="One little door a day on a garden studio in the snow – from 1 to 24 December 2026."'),
    ('<title>Adventskalender · entwurfsforschung.de</title>', '<title>Advent calendar · entwurfsforschung.de</title>'),
    ('<script>window.ADVENT_V', '<script>window.ADVENT_SPRACHE = "en";</script>\n<script>window.ADVENT_V'),
]


def englisch():
    html = open(os.path.join(BAU, "index.html"), encoding="utf-8").read()
    for alt, neu in ERSETZEN_EN:
        if alt not in html:
            sys.exit(f"englische Seite: Stelle fehlt in index.html: {alt[:60]}")
        html = html.replace(alt, neu, 1)
    os.makedirs(os.path.join(BAU, "en"), exist_ok=True)
    open(os.path.join(BAU, "en", "index.html"), "w", encoding="utf-8", newline="\n").write(html)


if __name__ == "__main__":
    bauen()
