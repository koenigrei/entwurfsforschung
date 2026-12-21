"""Baut entwurfsforschung.de nach site/ (Aufruf: python bauen.py [--alt URL]).

Seiten: Lab (Startseite, projekte.json), Archiv (archiv.json + archiv_inhalte/ aus konvertiere.py) mit Einzelseiten, Impressum (Platzhalter,
bis die Angaben aus dem Impressum-Generator vorliegen). Alle Seiten teilen vorlage.html ({{MAIN}}).
--alt: Adresse der alten Website; seit 22.11.2026 ohne Wirkung (WordPress gelöscht, der Link „Alte Website“ ist aus vorlage.html entfernt).
Schrift: Geist (SIL Open Font License) aus den lokal installierten Windows-Schriften, selbst ausgeliefert (keine Google Fonts).
"""
import glob, html, json, os, re, shutil, sys
import doku_sammlung
import kopf
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HIER, "site")
SCHRIFTEN = ["Geist-Light.ttf", "Geist-Regular.ttf", "Geist-Medium.ttf", "Geist-SemiBold.ttf", "Geist-Bold.ttf", "GeistMono-Regular.ttf", "GeistMono-Medium.ttf", "GeistMono-SemiBold.ttf"]
GEIST_CSS = "".join(f'@font-face{{font-family:"{f}";font-weight:{w};font-style:normal;font-display:swap;src:url("{d}.ttf") format("truetype")}}\n'
                    for f, w, d in [("Geist", 300, "Geist-Light"), ("Geist", 400, "Geist-Regular"), ("Geist", 500, "Geist-Medium"), ("Geist", 600, "Geist-SemiBold"),
                                    ("Geist", 700, "Geist-Bold"), ("Geist Mono", 400, "GeistMono-Regular"), ("Geist Mono", 500, "GeistMono-Medium"), ("Geist Mono", 600, "GeistMono-SemiBold")])
THREE = ["https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js"]
SCHRIFT_QUELLEN = [os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"),
                   os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
WEITER = '<!doctype html><meta charset="utf-8"><title>{t}</title><meta http-equiv="refresh" content="0; url={z}"><link rel="canonical" href="{z}">{q}<script>location.replace("{z}" + location.search + location.hash)</script><a href="{z}">{t}</a>\n'
KRUEMEL = re.compile(r"\\{1,2}\s*<a[^>]*>\s*(?:Entwurfsforschung|Räumliche\s+Prozesse|Zelluläre\s+Automaten)\s*</a>")

FILTER = '''<main id="{id}">
  <div class="filter">
    <label class="suche"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="8.5" cy="8.5" r="6"/><path d="m13 13 5 5"/></svg><input id="suche" type="search" data-tp="suche" placeholder="Suche" aria-label="Suche"></label>
    <div class="feld mono"><label for="kat" data-t="kategorie">Kategorie</label><select id="kat"></select></div>
    <div class="feld mono"><label for="sort" data-t="sortierung">Sortierung</label><select id="sort">{folge}<option value="neu" data-t="neueste">Neueste</option><option value="alt" data-t="aelteste">Älteste</option><option value="titel" data-t="titel">Titel</option></select></div>
    <button class="schalter mono" type="button" id="vorschau" aria-pressed="true"><span data-t="vorschautext">Vorschautext</span><span class="knopf" aria-hidden="true"></span></button>
  </div>
  <div class="raster" id="raster"></div>
</main>
<script>const DATA = {daten};</script>'''
UEBER = '''<section class="ueber" id="ueber">
  <div><h2 data-t="nav_ueber">Über</h2></div>
  <div>
    <p data-t="ueber_1">Das KI Lab sammelt Experimente mit künstlicher Intelligenz in Architektur und Städtebau.</p>
    <p data-t="ueber_2">Alle Projekte entstehen in Zusammenarbeit von Prof. Dr. Reinhard König und Claude von Anthropic.</p>
    <p><a href="https://lernwerkstatt-apps-409c53.pages.uni-weimar.de/" data-t="lernlabor">KI Lernlabor der Bauhaus-Universität Weimar</a></p>
  </div>
</section>'''


def schrift(name):
    for d in SCHRIFT_QUELLEN:
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    raise FileNotFoundError(f"Schrift {name} nicht installiert")


def vq(datei):
    """?v=<Inhaltskennung> für Bilder in den Kacheldaten (Cloudflare-Cache, 21.11.2026)."""
    import hashlib
    return "?v=" + hashlib.sha1(open(datei, "rb").read()).hexdigest()[:10]


def kachelbild(quelle, ziel):
    im = Image.open(quelle)
    if getattr(im, "is_animated", False):
        im.seek(0)
    im = im.convert("RGB")
    if im.width > 900:
        im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    im.save(ziel, "WEBP", quality=84, method=6)
    return im.width, im.height


def titelbild(titel, ziel):
    """Schwarzes Kachelbild mit Titel in Geist Light, für Einträge ohne eigenes Bild."""
    from PIL import ImageDraw, ImageFont
    im = Image.new("RGB", (900, 600), "#000000"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(schrift("Geist-Light.ttf"), 92)
    zeilen, z = [], ""
    for w in titel.upper().split():
        if d.textlength((z + " " + w).strip(), font=f) > 780 and z:
            zeilen.append(z); z = w
        else:
            z = (z + " " + w).strip()
    zeilen.append(z)
    y = 300 - len(zeilen) * 55
    for zl in zeilen:
        d.text((60, y), zl, font=f, fill="#ffffff"); y += 110
    fk = ImageFont.truetype(schrift("Geist-Light.ttf"), 34); bw = d.textlength("ARCHIV", font=fk)
    d.rounded_rectangle((60, 500, 60 + bw + 52, 548), radius=24, outline="#9ea0f3", width=2)
    d.text((86, 504), "ARCHIV", font=fk, fill="#9ea0f3")
    im.save(ziel, "WEBP", quality=88, method=6)
    return im.width, im.height


RUECKWEG = ('<nav class="ef-zurueck" aria-label="Entwurfsforschung" style="display:flex;flex-wrap:wrap;row-gap:4px;align-items:center;min-height:34px;padding:4px 16px;margin:0;'
            'background:#000;border-bottom:1px solid #2a2a2e;position:relative;z-index:2147483000;font:500 12px/1 Geist Mono,ui-monospace,monospace;'
            'letter-spacing:.06em;text-transform:uppercase"><a href="{z}" style="color:#fff;text-decoration:none" '
            'title="Zurück zum KI Lab auf entwurfsforschung.de · Back to the AI Lab">← Entwurfsforschung · KI Lab</a>{SPRACHE}</nav>')
# Leiste folgt der Sprache der App: die Apps setzen beim Umschalten <html lang="en">; das Skript tauscht dann die Wörter der Leiste
# (Doku-Prüfung 30.11.2026, Wunsch Reinhard „alles auch englisch“). Gleicher Text wird auf dem Server in vorhandene Seiten eingesetzt.
LEISTE_SPRACHE = ('<script class="ef-leiste-sprache">(function(){var n=document.currentScript.parentNode,T=[["KI Lab","AI Lab"],["Dokumentation","Documentation"],'
                  '["Methode · Method","Method"]];function s(){var en=(document.documentElement.lang||"").slice(0,2)=="en";'
                  'n.querySelectorAll("a,span").forEach(function(e){if(e.children.length)return;var t=e.getAttribute("data-de");'
                  'if(t===null){t=e.textContent;e.setAttribute("data-de",t)}var x=t;if(en)T.forEach(function(p){x=x.split(p[0]).join(p[1])});'
                  'if(e.textContent!==x)e.textContent=x})}s();new MutationObserver(s).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]})})();</script>')
RUECKWEG = RUECKWEG.replace("{SPRACHE}", LEISTE_SPRACHE.replace("{", "{{").replace("}", "}}"))


def rueckweg(z, methode=None, stand=""):
    """Rückweg-Leiste; rechts der Zeitstempel (stand_leiste) und mit methode (Adresse der Methodenseite) der Link „Methode · Method“."""
    t = RUECKWEG.format(z=z)
    rechts = stand or ""
    if methode:
        rechts += (f'<a href="{methode}" style="margin-left:{"1.5em" if stand else "auto"};color:#9ea0f3;text-decoration:none" '
                   f'title="Wie das Projekt arbeitet · How the project works">Methode · Method</a>')
    return t.replace('</a><script class="ef-leiste-sprache">', "</a>" + rechts + '<script class="ef-leiste-sprache">') if rechts else t


def versionieren(t, ordner):
    """Lokale src/href (js, css, Bilder) bekommen ?v=<Inhaltskennung>: Cloudflare vor dem Webspace cacht statische Dateien 4 h (21.11.2026)."""
    import hashlib
    def ersetze(m):
        attr, url = m.group(1), m.group(2)
        if "://" in url or url.startswith(("#", "data:", "mailto:")) or "?" in url:
            return m.group(0)
        f = os.path.normpath(os.path.join(ordner, url))
        if not os.path.isfile(f):
            return m.group(0)
        return f'{attr}="{url}?v={hashlib.sha1(open(f, "rb").read()).hexdigest()[:10]}"'
    return re.sub(r'(src|href)="([^"]+\.(?:js|css|webp|png|jpg|jpeg|gif|svg|ttf|woff2?|zip))"', ersetze, t)


def stand_datum(pfad):
    """Datum der letzten Änderung einer Datei: letzter Commit in ihrem Repo, bei uncommitteten Änderungen die Änderungszeit (Zeitstempel, Nutzer 24./25.11.2026)."""
    import datetime, subprocess
    wurzel = os.path.dirname(os.path.abspath(pfad))
    while wurzel and not os.path.exists(os.path.join(wurzel, ".git")) and os.path.dirname(wurzel) != wurzel:
        wurzel = os.path.dirname(wurzel)
    try:
        rel = os.path.relpath(pfad, wurzel)
        if not subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=wurzel, capture_output=True, text=True).stdout.strip():
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=wurzel, capture_output=True, text=True).stdout.strip()
            if d:
                return datetime.date.fromisoformat(d)
    except (OSError, ValueError):
        pass
    return datetime.date.fromtimestamp(os.path.getmtime(pfad))


def stand_text(pfade):
    """Jüngstes Datum der vorhandenen Dateien als „24.11.2026“, sonst None."""
    ds = [stand_datum(f) for f in pfade if f and os.path.isfile(f)]
    return f"{max(ds).day}.{max(ds).month}.{max(ds).year}" if ds else None


def stand_leiste(doku, app):
    """Zeitstempel für die Rückweg-Leiste: „Dokumentation 23.11.2026 · App 24.11.2026“."""
    teile = [f"Dokumentation {doku}" if doku else "", f"App {app}" if app else ""]
    t = " · ".join(x for x in teile if x)
    return (f'<span class="ef-stand" style="margin-left:auto;color:#8a8a8f" title="Stand der Dokumentation und der App · Documentation and app as of">{t}</span>'
            if t else "")


def fuss_stempel(t, doku, app):
    """Zeitstempel in der Fußzeile der Simulations-, Katalog- und KREMLAS-Seiten, gleich hinter der Namensnennung."""
    if not (doku or app) or "ef-stand" in t:
        return t
    de = " · ".join(x for x in [f"Stand Dokumentation {doku}" if doku else "", f"Stand App {app}" if app else ""] if x)
    en = " · ".join(x for x in [f"documentation as of {doku}" if doku else "", f"app as of {app}" if app else ""] if x)
    span = f'\n  <span class="ef-stand"><span lang="de">{de}</span><span lang="en">{en}</span></span>'
    return re.sub(r'(<footer class="fuss mono">\s*<span>.*?</span></span>)', lambda m: m.group(1) + span, t, count=1, flags=re.S)


def stand_zeile(basis):
    """Zeitstempel einer Übersicht (Frühe Simulationen, Katalog): jüngste Dokumentation bzw. App aller Apps unter basis (25.11.2026)."""
    doku = stand_text([f for n in ("index.html", "README.md", "QUELLE.md", "AGENTS.md") for f in glob.glob(os.path.join(basis, "*", n))])
    app = stand_text([f for n in ("modell.js", "app.js") for f in glob.glob(os.path.join(basis, "*", n))] + glob.glob(os.path.join(basis, "_gemeinsam", "*.js")))
    if not (doku or app):
        return ""
    de = " · ".join(x for x in [f"Stand Dokumentation {doku}" if doku else "", f"Stand App {app}" if app else ""] if x)
    en = " · ".join(x for x in [f"documentation as of {doku}" if doku else "", f"app as of {app}" if app else ""] if x)
    return f'<p class="ef-stand mono" style="color:var(--muted);font-size:12px"><span class="nur-de">{de}</span><span class="nur-en">{en}</span></p>'


def lokal(pfad, zur_wurzel, methode=None, stand=""):
    """Google Fonts und three.js vom CDN in einer App-Datei durch Kopien auf dem eigenen Server ersetzen (keine Inhalte Dritter);
    oben die Rückweg-Leiste, mit methode auch der Link zur Methodenbeschreibung, mit stand der Zeitstempel (stand_leiste)."""
    t = open(pfad, encoding="utf-8").read()
    t = re.sub(r'<link[^>]+href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\s*', "", t)
    t = re.sub(r'<link[^>]+href="https://fonts\.googleapis\.com/css2[^"]*"[^>]*>', f'<link rel="stylesheet" href="{zur_wurzel}schrift/geist.css">', t)
    for u in THREE:
        t = t.replace(u, f"{zur_wurzel}vendor/three.r128.min.js")
    t = versionieren(t, os.path.dirname(pfad))
    if "ef-zurueck" not in t:                                         # Rückweg ins Lab in jeder App (Nutzer 21.11.2026)
        t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + rueckweg(zur_wurzel, methode, stand), t, count=1)   # sichtbare Leiste oben (22.11.2026, vorher kleines Etikett unten links)
    elif methode and methode not in t:                                 # eigener Rückweg der App (z. B. Palladio): Methodenlink gleich dahinter
        m = re.search(r'<a\b[^>]*class="[^"]*ef-zurueck[^"]*"[^>]*>.*?</a>', t, flags=re.S)
        if m:
            t = t[:m.end()] + (f' <a class="ef-methode" href="{methode}" style="margin-left:1em;color:#9ea0f3;text-decoration:none;font:500 12px/1 Geist Mono,ui-monospace,monospace;'
                               f'letter-spacing:.06em;text-transform:uppercase" title="Wie das Projekt arbeitet · How the project works">Methode · Method</a>'
                               + (stand.replace('margin-left:auto', 'margin-left:1em;font:500 12px/1 Geist Mono,ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase') if stand else "")) + t[m.end():]
    open(pfad, "w", encoding="utf-8").write(t)


def lernbereich(p, z, Q, methode=None, methode_datei=None, stand=""):
    """Baut einen Lernbereich des KI Lernlabors (Planungsgrundlagen/Apps/<p["lernbereich"]>) mit dessen eigenem Werkzeug
    (Apps/_werkzeuge/build_apps.py, Modus LERNLABOR_EINZELN) nach z: index.html, en.html, img/ und die App-Dateien daneben.
    Die App-Dateien bekommen den Rückweg zur Beschreibung, die Beschreibung den Rückweg ins Lab (Nutzer 23.11.2026)."""
    import subprocess, tempfile
    zur_wurzel = "../" * p["ziel"].strip("/").count("/") + "../"
    tmp = tempfile.mkdtemp(prefix="lernbereich_")
    try:
        umg = dict(os.environ, LERNLABOR_EINZELN=p["lernbereich"], LERNLABOR_OUT=tmp, LERNLABOR_ZURUECK=zur_wurzel, PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, os.path.join(Q, "Apps", "_werkzeuge", "build_apps.py")], env=umg,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not os.path.isfile(os.path.join(tmp, "index.html")):
            sys.exit(f"{p['id']}: Lernbereich {p['lernbereich']} nicht gebaut\n{(r.stdout + r.stderr)[-1500:]}")
        shutil.copytree(tmp, z, dirs_exist_ok=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for f in sorted(os.listdir(z)):                                    # lizenzierte BKI-Werte nie veröffentlichen (Reinhard 23.11.2026)
        if f.lower().endswith(".zip"):
            bki_aus_zip(os.path.join(z, f))
    if methode_datei:                                                  # vor dem Versionieren (?v= hängt am Inhalt der Pakete)
        methode_in_zips(z, methode_datei)
    doku = doku_sammlung.adresse(p, "../") if p.get("doku") else None   # Dokumentation auf lab/doku/ (Gartenatelier, Wunsch Reinhard 27.11.2026)
    if doku:                                                           # Programmversionen: Rückweg zur Dokumentation; die App selbst: ins Lab + Knopf
        zur_beschreibung = (rueckweg(doku, methode, stand).replace("← Entwurfsforschung · KI Lab", f"← {html.escape(p['titel']['de'])} · Dokumentation")
                            .replace("Zurück zum KI Lab auf entwurfsforschung.de · Back to the AI Lab", "Zurück zur Dokumentation · Back to the documentation"))
    else:
        zur_beschreibung = (rueckweg("index.html", methode, stand).replace("← Entwurfsforschung · KI Lab", f"← {html.escape(p['titel']['de'])} · Beschreibung")
                            .replace("Zurück zum KI Lab auf entwurfsforschung.de · Back to the AI Lab", "Zurück zur Beschreibung · Back to the description"))
    for f in sorted(os.listdir(z)):
        if not f.endswith(".html"):
            continue
        pfad = os.path.join(z, f)
        if f in ("index.html", "en.html") and '<header class="top">' in open(pfad, encoding="utf-8").read():   # Kopf der Website (27.11.2026)
            neu = kopf.ersetze_kopf(open(pfad, encoding="utf-8").read(), Q, zur_wurzel, f == "en.html")
            open(pfad, "w", encoding="utf-8").write(neu)
        if doku and f == p["start"] and f != "index.html":                  # App im selben Ordner (Gartenatelier); Design Explorations: App woanders
            doku_knopf(pfad, p, doku)
        elif f not in ("index.html", "en.html"):                       # App und Programmversionen: Rückweg zur Beschreibung
            t = open(pfad, encoding="utf-8").read()
            if "ef-zurueck" not in t:
                open(pfad, "w", encoding="utf-8").write(re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + zur_beschreibung, t, count=1))
        lokal(pfad, zur_wurzel, methode, stand)


BUCH = ('<svg viewBox="0 0 20 20" aria-hidden="true" style="width:15px;height:15px;flex:none"><path d="M3 4.5c2.6-1 5-1 7 .6 2-1.6 4.4-1.6 7-.6v11c-2.6-1-5-1-7 .6-2-1.6-4.4-1.6-7-.6z '
        'M10 5.1v11.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>')


def doku_knopf(pfad, p, doku):
    """Knopf „Dokumentation“ in eine App setzen, die ihn nicht selbst hat (Regel Reinhard 26.11.2026: rechts, blau umrandet, Buch-Symbol;
    gefüllt beim Überfahren). projekte.json „doku_knopf“: {"in": Anfang des Elements, in dessen Ende der Knopf kommt, "ende": dessen Endmarke}.
    Englisch (entwurfsforschung-sprache = en): en.html der Sammelseite."""
    k = p.get("doku_knopf")
    if not k:
        sys.exit(f"{p['id']}: „doku“ im Ordner der App braucht „doku_knopf“ (wo der Knopf in {p['start']} steht)")
    t = open(pfad, encoding="utf-8").read()
    i = t.find(k["in"])
    j = t.find(k["ende"], i + len(k["in"])) if i >= 0 else -1
    if j < 0:
        sys.exit(f"{pfad}: Stelle für den Knopf Dokumentation nicht gefunden ({k['in']} … {k['ende']})")
    knopf = (f'<a class="ef-doku" href="{doku}" title="Wie die App entstand und arbeitet · How the app was made and works">{BUCH}<span>Dokumentation</span></a>'
             '<script>try { if (localStorage.getItem("entwurfsforschung-sprache") === "en") { const a = document.currentScript.previousElementSibling; '
             'a.href = a.getAttribute("href").replace("doku/#", "doku/en.html#"); a.lastChild.textContent = "Documentation"; } } catch (e) {}</script>')
    stil = ('<style>/* Knopf Dokumentation (bauen.py doku_knopf, 27.11.2026) */ .ef-doku-zeile{display:flex;flex-wrap:wrap;align-items:center;gap:10px}'
            '.ef-doku{display:inline-flex;align-items:center;gap:7px;margin-left:auto;padding:6px 14px;font:500 14px/1.2 Geist,system-ui,sans-serif;letter-spacing:0;'
            'text-transform:none;color:#9ea0f3;background:transparent;border:1px solid #9ea0f3;border-radius:999px;text-decoration:none;white-space:nowrap}'
            '.ef-doku:hover,.ef-doku:focus-visible{color:#000;background:#9ea0f3}'
            ':root[data-theme="light"] .ef-doku{color:#4649e1;border-color:#4649e1}:root[data-theme="light"] .ef-doku:hover{color:#fff;background:#4649e1}</style>')
    kopf = t[i:i + len(k["in"])]
    kopf_neu = re.sub(r'class="([^"]*)"', lambda m: f'class="{m.group(1)} ef-doku-zeile"', kopf, count=1) if 'class="' in kopf else kopf
    t = t[:i] + kopf_neu + t[i + len(k["in"]):j] + knopf + t[j:]
    t = t.replace("</head>", stil + "\n</head>", 1)
    open(pfad, "w", encoding="utf-8").write(t)


def zurueck_setzen(z, zur_wurzel, zurueck):
    """Rückweg-Leiste der Seiten in z auf eine andere Seite des Lab richten: zurueck = {"href": Pfad ab Wurzel, "de": …, "en": …}."""
    alt_a = f'<a href="{zur_wurzel}" style="color:#fff;text-decoration:none" title="Zurück zum KI Lab auf entwurfsforschung.de · Back to the AI Lab">← Entwurfsforschung · KI Lab</a>'
    neu_a = (f'<a href="{zur_wurzel}{zurueck["href"]}" style="color:#fff;text-decoration:none" title="Zurück zu {html.escape(zurueck["de"])} · '
             f'Back to {html.escape(zurueck["en"])}">← {html.escape(zurueck["de"])}</a>')
    for f in ("index.html", "en.html"):
        pfad = os.path.join(z, f)
        if os.path.isfile(pfad):
            t = open(pfad, encoding="utf-8").read()
            if alt_a not in t:
                sys.exit(f"{pfad}: Rückweg-Leiste nicht gefunden")
            open(pfad, "w", encoding="utf-8").write(t.replace(alt_a, neu_a, 1))


def seite(vorlage, pfad, main, base, titel, seite_, alt):
    h = (vorlage.replace("{{MAIN}}", main).replace("{{BASE}}", base).replace("{{ALT}}", alt)
         .replace("{{TITEL}}", html.escape(titel)).replace("{{SEITE}}", seite_))
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    open(pfad, "w", encoding="utf-8").write(h)


LINKS_EN = {"Video auf Vimeo ansehen": "Watch video on Vimeo", "Auf SoundCloud anhören": "Listen on SoundCloud",
            "Dokument auf Yumpu ansehen": "View document on Yumpu", "Sammlung auf issuu (eingebettetes Regal nicht mehr verfügbar)":
            "Collection on issuu (embedded shelf no longer available)", "Externen Inhalt öffnen": "Open external content"}


def englisch_links(h):
    """Beschriftungen der Link-Knöpfe aus konvertiere.py in der englischen Fassung übersetzen."""
    for de, en in LINKS_EN.items():
        h = h.replace(de, en)
    return h


def zwei(de, en, tag="span"):
    """Zweisprachiger Text: beide Fassungen, sichtbar ist die gewählte Sprache (CSS html[lang] .nur-de/.nur-en)."""
    if not en or en == de:
        return html.escape(de)
    return f'<{tag} class="nur-de">{html.escape(de)}</{tag}><{tag} class="nur-en">{html.escape(en)}</{tag}>'


def webapps(pfad, base):
    """Kasten oben auf einer Archivseite: Programme dieser Seite (simulationen/bestand.json „archiv“), die als Web-App umgesetzt sind.
    Auf einer Hauptseite (z. B. strukturexperimente/) zählen auch die Programme ihrer Unterseiten, mit Link dorthin. (Nutzer 22.11.2026)"""
    B = json.load(open(os.path.join(SIM, "bestand.json"), encoding="utf-8"))["programme"]
    U = sorted((e for e in B if e.get("status") in ("umgesetzt", "verschoben") and e.get("app") and e.get("archiv")), key=lambda e: (e.get("jahr") or 0, e.get("reihenfolge") or 0))
    hier = [e for e in U if e["archiv"] == pfad]
    unter = [e for e in U if e["archiv"] != pfad and e["archiv"].startswith(pfad)]
    if not hier and not unter:
        return ""
    sim = f"{base}lab/simulationen/"
    href = lambda e: f'{base}{e["neu"]}' if e.get("status") == "verschoben" else f'{sim}{e["app"]}/'   # verschoben: eigenes Lab-Projekt (KREMLAS, 23.11.2026)
    t = f'<aside class="webapps"><div class="mono">{zwei("Jetzt als Web-App", "Now available as web apps")}</div>'
    if hier:
        n, eigen = len(hier), all(e.get("status") == "verschoben" for e in hier)
        t += ("<p>" + (zwei("Dieses Programm läuft jetzt als Neuumsetzung direkt im Browser, als eigenes Projekt im KI Lab:",
                            "This program now runs as a re-implementation directly in the browser, as a project of its own in the AI Lab:") if n == 1 and eigen else
                       zwei("Dieses Programm läuft jetzt als Neuumsetzung direkt im Browser, im KI Lab unter „Frühe Simulationen“:",
                            "This program now runs as a re-implementation directly in the browser, in the AI Lab under “Early Simulations”:") if n == 1 else
                       zwei(f"Für {n} Programme dieser Seite gibt es jetzt Neuumsetzungen, die direkt im Browser laufen, im KI Lab:",
                            f"{n} programs on this page now run as re-implementations directly in the browser, in the AI Lab:")) + "</p>")
        t += '<ul>' + "".join(f'<li><a href="{href(e)}">{zwei(e["titel"], e.get("titel_en"))}</a></li>' for e in hier) + "</ul>"
    if unter:
        seiten = {}
        for e in unter:
            seiten.setdefault(e["archiv"], []).append(e)
        t += ("<p>" + zwei(f"Für {len(unter)} Programme aus den Unterseiten gibt es Web-Apps:", f"{len(unter)} programs from the subpages are available as web apps:") + "</p><ul>"
              + "".join(f'<li><a href="{base}archiv/{a}">{html.escape(a.rstrip("/").split("/")[-1])}</a> · {zwei(f"{len(L)} Apps", f"{len(L)} apps") if len(L) > 1 else zwei("1 App", "1 app")}</li>' for a, L in seiten.items())
              + "</ul>")
    return t + f'<a class="mono alle" href="{sim}">→ {zwei("Alle Frühen Simulationen", "All Early Simulations")}</a></aside>'


def md_html(md):
    """Kleines Markdown → HTML für die Methodenbeschreibungen (METHODE.md): Überschriften, Absätze, Listen (auch verschachtelt und
    nummeriert), Tabellen, Code, fett/kursiv, Links. Kein externes Paket (auf dem Rechner nicht installiert)."""
    def inline(s):
        codes = []
        s = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", s)
        s = html.escape(s, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
        s = re.sub(r"(?<![\"'=>])(https?://[^\s<)]+[^\s<).,;:])", r'<a href="\1">\1</a>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
        return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{html.escape(codes[int(m.group(1))])}</code>", s)
    out, absatz, i = [], [], 0
    zeilen = md.replace("\r\n", "\n").split("\n")
    def fertig():
        if absatz:
            out.append("<p>" + inline(" ".join(absatz)) + "</p>"); absatz.clear()
    while i < len(zeilen):
        z = zeilen[i]
        if z.startswith("```"):
            fertig(); j = i + 1
            while j < len(zeilen) and not zeilen[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(zeilen[i + 1:j])) + "</code></pre>"); i = j + 1; continue
        m = re.match(r"(#{1,6})\s+(.*)", z)
        if m:
            fertig(); n = max(2, len(m.group(1)))                       # # und ## → h2: das h1 ist der Titel in der Seitenleiste
            out.append(f"<h{n}>{inline(m.group(2).strip())}</h{n}>"); i += 1; continue
        if z.lstrip().startswith("|") and i + 1 < len(zeilen) and re.match(r"^\s*\|?\s*:?-{2,}", zeilen[i + 1]):
            fertig(); zellen = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            kopf = zellen(z); j = i + 2; reihen = []
            while j < len(zeilen) and zeilen[j].lstrip().startswith("|"):
                reihen.append(zellen(zeilen[j])); j += 1
            out.append('<div class="tabelle"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in kopf) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in reihen) + "</tbody></table></div>")
            i = j; continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", z):
            fertig(); stapel = []                                     # [(tiefe, tag)]
            while i < len(zeilen) and (re.match(r"^\s*([-*]|\d+\.)\s+", zeilen[i]) or (zeilen[i].startswith("  ") and zeilen[i].strip() and stapel)):
                m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)", zeilen[i])
                if not m:                                              # Fortsetzungszeile eines Listenpunkts
                    out[-1] = out[-1][:-5] + " " + inline(zeilen[i].strip()) + "</li>"; i += 1; continue
                tiefe, tag = len(m.group(1).replace("\t", "  ")) // 2, "ol" if m.group(2)[0].isdigit() else "ul"
                while stapel and stapel[-1][0] > tiefe:
                    out.append(f"</{stapel.pop()[1]}>")
                if not stapel or stapel[-1][0] < tiefe:
                    out.append(f"<{tag}>"); stapel.append((tiefe, tag))
                out.append(f"<li>{inline(m.group(3))}</li>"); i += 1
            while stapel:
                out.append(f"</{stapel.pop()[1]}>")
            continue
        if not z.strip():
            fertig()
        elif z.startswith(">"):
            fertig(); out.append(f"<blockquote><p>{inline(z.lstrip('> '))}</p></blockquote>")
        elif re.match(r"^\s*(-{3,}|\*{3,})\s*$", z):
            fertig(); out.append("<hr>")
        else:
            absatz.append(z.strip())
        i += 1
    fertig()
    return "\n".join(out)


def methode_quelle(p, Q):
    """Pfad der METHODE.md eines Projekts: „methode“ in projekte.json, relativ zu diesem Repo oder zu quelle_basis."""
    m = p.get("methode")
    if not m:
        return None
    for basis in (HIER, Q):
        if os.path.isfile(os.path.join(basis, m)):
            return os.path.join(basis, m)
    sys.exit(f"{p['id']}: METHODE.md nicht gefunden ({m})")


def methode_en(quelle):
    """Englische Fassung neben der METHODE.md (METHODE.en.md), sonst None (Nutzer 30.11.2026: Methodenseiten auch englisch)."""
    en = quelle[:-3] + ".en.md" if quelle and quelle.endswith(".md") else None
    return en if en and os.path.isfile(en) else None


def projekt_href(p):
    """Adresse eines Projekts relativ zur Wurzel: ziel und, wenn nicht index.html, die Startdatei – sonst führt der Link
    bei geteiltem Ordner auf das falsche Projekt (Kleinstädte → Bergdörfer, Befund 8 vom 30.11.2026)."""
    return p["ziel"] + (p["start"] if p.get("start", "index.html") != "index.html" else "")


BKI_SYSTEME = ("holzrahmen", "bsp")   # Bauweisen in systeme.json, deren Kosten aus BKI-Kennwerten abgeleitet sind (K17, K21, K31)


def bki_aus_zip(pfad):
    """In einem veröffentlichten Paket die BKI-abgeleiteten Kosten in jeder systeme.json leeren (kosten → null); die Quelle im
    Repo bleibt. Das Kette-Paket (make_kette_paket.py) macht es schon selbst; hier für das Quellcode-Paket der Konzeptstudie."""
    import zipfile
    with zipfile.ZipFile(pfad) as zf:
        namen = [n for n in zf.namelist() if n.rsplit("/", 1)[-1] == "systeme.json"]
        if not namen:
            return
        eintraege = [(i, zf.read(i.filename)) for i in zf.infolist()]
    neu, geaendert = [], 0
    for info, daten in eintraege:
        if info.filename in namen:
            d = json.loads(daten.decode("utf-8"))
            S = d.get("systeme", d) if isinstance(d, dict) else d
            for k, s in (S.items() if isinstance(S, dict) else ((x.get("id"), x) for x in S)):
                if k in BKI_SYSTEME and isinstance(s, dict) and s.get("kosten") is not None:
                    s["kosten"] = None; geaendert += 1
            daten = json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8")
        neu.append((info, daten))
    if not geaendert:
        return
    with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED) as zf:
        for info, daten in neu:
            zf.writestr(info, daten, compress_type=zipfile.ZIP_DEFLATED)


def methode_in_zips(ordner, quelle, namen=None):
    """METHODE.md in die Quellcode-Pakete eines Projektordners legen (Nutzer 23.11.2026: jedes Projekt bringt seine Methode mit)."""
    import zipfile
    for f in sorted(namen if namen is not None else os.listdir(ordner)):
        pfad = os.path.join(ordner, f)
        if f.lower().endswith(".zip") and ("quellcode" in f.lower() or "source" in f.lower()) and os.path.isfile(pfad):
            with zipfile.ZipFile(pfad, "a", zipfile.ZIP_DEFLATED) as zf:
                if not any(n.rsplit("/", 1)[-1] == "METHODE.md" for n in zf.namelist()):
                    zf.write(quelle, "METHODE.md")
                if methode_en(quelle) and not any(n.rsplit("/", 1)[-1] == "METHODE.en.md" for n in zf.namelist()):   # neben die METHODE.md des Pakets
                    de = next(n for n in zf.namelist() if n.rsplit("/", 1)[-1] == "METHODE.md")
                    zf.write(methode_en(quelle), de[:-len("METHODE.md")] + "METHODE.en.md")


def methode_seite(vorlage, alt, pid, titel, quelle, zurueck_href, autoren, jahr, doku=None):
    """lab/methode/<pid>/: METHODE.md als lesbare Seite (Gestaltung des Archivs) und als Rohdatei daneben (für Agenten).
    doku: Adresse der Dokumentation in der Sammelseite lab/doku/ (z. B. „../../doku/#kremlas“), dann auch ein Link dorthin (26.11.2026).
    Liegt neben der METHODE.md eine METHODE.en.md, zeigt die englische Ansicht deren Text (nur-de/nur-en) und bietet sie als zweite
    Rohdatei an; sonst bleibt der deutsche Text mit dem Hinweis „(in German)“ (Nutzer 30.11.2026)."""
    d = os.path.join(SITE, "lab", "methode", pid); os.makedirs(d, exist_ok=True)
    shutil.copy(quelle, os.path.join(d, "METHODE.md"))
    en = methode_en(quelle)
    lies = lambda q: re.sub(r"\A#\s+[^\n]*\n", "", open(q, encoding="utf-8").read())   # Titel steht in der Seitenleiste
    if en:
        shutil.copy(en, os.path.join(d, "METHODE.en.md"))
    kasten = (f'<aside class="webapps"><div class="mono">{zwei("Methode", "Method")}</div>'
              f'<p>{zwei("Wie das Projekt arbeitet: Frage, Vorbilder und Quellen, Darstellung, Korpus, Generator, Prüfer, Grenzen. Die Datei liegt auch im Quellcode-Paket.", "How the project works: question, precedents and sources, representation, corpus, generator, checks, limits" + ("" if en else " (in German)") + ". The file is also part of the source package.")}</p>'
              + (f'<ul><li><a href="METHODE.md">METHODE.md</a> · {zwei("Rohtext für Agenten", "raw text for agents, German")}</li>'
                 f'<li><a href="METHODE.en.md">METHODE.en.md</a> · {zwei("Rohtext für Agenten, englisch", "raw text for agents, English")}</li>' if en else
                 f'<ul><li><a href="METHODE.md">METHODE.md</a> · {zwei("Rohtext für Agenten", "raw text for agents")}</li>') +
              f'<li><a href="{zurueck_href}">→ {zwei(titel["de"], titel.get("en"))}</a></li>'
              + (f'<li><a href="{doku}">→ {zwei("Dokumentation", "Documentation")}</a></li>' if doku else '') +
              f'<li><a href="../">→ {zwei("Alle Methoden", "All methods")}</a></li></ul></aside>')
    e = {"titel": {"de": "Methode: " + titel["de"], "en": "Method: " + titel.get("en", titel["de"])}, "kategorie": {"de": "Methode", "en": "Method"},
         "jahr": jahr, "autoren": autoren, "stand": stand_text([quelle] + ([en] if en else []))}
    seite(vorlage, os.path.join(d, "index.html"),
          artikel(e, md_html(lies(quelle)), "../../../", eltern=(titel["de"], titel.get("en")), eltern_href=zurueck_href, kasten=kasten,
                  inhalt_en=md_html(lies(en)) if en else None),
          "../../../", f"Methode: {titel['de']} · Entwurfsforschung", "lab", alt)
    open(os.path.join(SITE, "lab", "methode", ".htaccess"), "w", encoding="utf-8").write('AddType "text/plain; charset=utf-8" .md\n')


def methoden_uebersicht(vorlage, alt, liste):
    """lab/methode/: alle Methodenbeschreibungen mit Link zur Seite, zur Rohdatei (auch METHODE.en.md, wenn es sie gibt) und zum Projekt.
    liste: [(pid, titel, adresse des Projekts, englisch vorhanden)]."""
    zeilen = "".join(f'<li><a href="{pid}/">{zwei(t["de"], t.get("en"))}</a> · <a class="mono" href="{pid}/METHODE.md">METHODE.md</a> · '
                     + (f'<a class="mono" href="{pid}/METHODE.en.md">METHODE.en.md</a> · ' if en else "")
                     + f'<a class="mono" href="{z}">{zwei("Projekt", "Project")}</a></li>' for pid, t, z, en in liste)
    alle_en = all(en for *_, en in liste)
    inhalt = (f'<p>{zwei("Jedes Projekt im KI Lab beschreibt seine Methode nach demselben Raster: Frage, Vorbild und Quellen, Darstellung, Korpus, Generator, Prüfer und was offen ist. Die Beschreibungen sind für Menschen und für Coding-Agenten geschrieben, die an einem Projekt weiterarbeiten.", "Every project in the AI Lab describes its method along the same outline: question, precedents and sources, representation, corpus, generator, checks and open points. The descriptions are written for people and for coding agents who continue a project" + ("." if alle_en else "; those without a METHODE.en.md are shown in German.") )}</p>'
              f"<ul>{zeilen}</ul>")
    e = {"titel": {"de": "Methoden", "en": "Methods"}, "kategorie": {"de": "Methode", "en": "Method"}, "jahr": "2026", "autoren": "R. König · Claude"}
    seite(vorlage, os.path.join(SITE, "lab", "methode", "index.html"),
          artikel(e, inhalt, "../../", eltern=("KI Lab", "AI Lab"), eltern_href="../../"), "../../", "Methoden · Entwurfsforschung", "lab", alt)


def artikel(e, inhalt, base, unterseiten=None, eltern=None, zu_unter="", eltern_href="../", inhalt_en=None, kasten="", menue=""):
    """unterseiten: Liste, die in der Seitenleiste steht; zu_unter: Weg von dieser Seite zu den Unterseiten-Ordnern ("" oder "../");
    eltern/eltern_href: Rückweg zur übergeordneten Seite (Eintrag oder Unterseite). inhalt_en: englische Fassung (archiv_uebersetzung/).
    menue: HTML für ein Menü in der Seitenleiste unter dem Rückweg (Wissensbasis, 8.12.2026); die Leiste bleibt dann stehen und scrollt eigen."""
    t = e["titel"]; k = e["kategorie"]
    meta = (f'<div class="meta mono"><span data-t="kategorie">Kategorie</span><b>{zwei(k["de"], k.get("en"))}</b>'
            f'<span>{zwei("Jahr", "Year")}</span><b>{e["jahr"]}</b><span>{zwei("Autor", "Author")}</span><b>{html.escape(e["autoren"])}</b>'
            + (f'<span>{zwei("Stand Dokumentation", "Documentation as of")}</span><b>{e["stand"]}</b>' if e.get("stand") else "") + '</div>')   # Zeitstempel (25.11.2026)
    liste = ""
    if unterseiten:
        liste = ('<div class="unterseiten"><span class="mono" data-t="unterseiten">Seiten</span>'
                 + "".join(f'<a href="{zu_unter}{u["id"]}/">{zwei(u["titel"], u.get("titel_en"))}</a>' for u in unterseiten) + "</div>")
    zurueck = (f'<a class="zurueck mono" href="{eltern_href}">← {zwei(eltern[0], eltern[1]) if isinstance(eltern, tuple) else html.escape(eltern)}</a>' if eltern
               else f'<a class="zurueck mono" href="{base}archiv/" data-t="zurueck">Zurück zum Archiv</a>')
    text = KRUEMEL.sub("", inhalt)
    if inhalt_en:
        text = f'<div class="nur-de" lang="de">{text}</div><div class="nur-en" lang="en">{englisch_links(KRUEMEL.sub("", inhalt_en))}</div>'
    leiste = '<aside class="mit-menue">' if menue else "<aside>"
    return f'<main class="artikel">{leiste}<h1>{zwei(t["de"], t.get("en"))}</h1>{meta}{liste}{zurueck}{menue}</aside><div class="text">{kasten}{text}</div></main>'



def bauen(alt="/"):
    cfg = json.load(open(os.path.join(HIER, "projekte.json"), encoding="utf-8"))
    Q = cfg["quelle_basis"]
    vorlage = open(os.path.join(HIER, "vorlage.html"), encoding="utf-8").read()
    vorlage = vorlage.replace("{{HERKUNFT_CSS}}", kopf.HERKUNFT_CSS.strip()).replace("{{HERKUNFT}}", kopf.herkunft(Q))   # Uni und InfAU im Kopf (27.11.2026)
    if os.path.exists(SITE):
        shutil.rmtree(SITE)
    os.makedirs(os.path.join(SITE, "schrift")); os.makedirs(os.path.join(SITE, "bilder"))
    for s in SCHRIFTEN:
        shutil.copy(schrift(s), os.path.join(SITE, "schrift", s))
    open(os.path.join(SITE, "schrift", "geist.css"), "w", encoding="utf-8").write(GEIST_CSS)
    for f in ("favicon.svg", "favicon.ico", "apple-touch-icon.png"):   # Logo/Favicon (marke/, 21.11.2026)
        shutil.copy(os.path.join(HIER, "marke", f), os.path.join(SITE, f))
    os.makedirs(os.path.join(SITE, "vendor")); shutil.copy(os.path.join(HIER, "vendor", "three.r128.min.js"), os.path.join(SITE, "vendor", "three.r128.min.js"))
    # Notizen-Speicher (Kommentare und Achsen, nur mit Schlüssel; Daten in ~/ki_notizen, nicht im Docroot), Wunsch Reinhard 27.11.2026
    os.makedirs(os.path.join(SITE, "lab", "notizen")); shutil.copy(os.path.join(HIER, "notizen", "api.php"), os.path.join(SITE, "lab", "notizen", "api.php"))
    open(os.path.join(SITE, "schrift", "LIZENZ.txt"), "w", encoding="utf-8").write(
        "Geist und Geist Mono: Copyright Vercel, SIL Open Font License 1.1 – https://openfontlicense.org\n")

    # ---------------------------------------------------------------- Lab
    lab, methoden = [], []
    index_von = {}                                                     # ziel → Projekt, das <ziel>/index.html schreibt: bei geteiltem Ordner das mit
    for p in sorted(cfg["projekte"], key=lambda p: bool(p.get("ohne_kachel"))):   # Kachel (Siedlungsanalyse → bergdoerfer.html, nicht Kleinstädte; 30.11.2026)
        index_von.setdefault(p["ziel"], p["id"])
    for p in cfg["projekte"]:
        eigen = os.path.join(HIER, "bilder", p["id"] + ".png")         # Kachelbild aus kachelbilder.py (dunkel), sonst Bild aus projekte.json
        if os.path.exists(eigen) or p.get("bild"):
            w, h = kachelbild(eigen if os.path.exists(eigen) else os.path.join(Q, p["bild"]), os.path.join(SITE, "bilder", p["id"] + ".webp"))
        else:                                                          # noch kein Kachelbild (z. B. Frühe Simulationen vor pruefe_apps.py)
            w, h = titelbild(p["titel"]["de"], os.path.join(SITE, "bilder", p["id"] + ".webp"))
        z = os.path.join(SITE, p["ziel"])
        zur_wurzel = "../" * p["ziel"].strip("/").count("/") + "../"
        mq = methode_quelle(p, Q)                                      # Methodenbeschreibung (Nutzer 23.11.2026: jedes Projekt bekommt eine)
        mhref = f"{zur_wurzel}lab/methode/{p['id']}/" if mq else None
        if mq:
            methoden.append((p, mq))
        elif p.get("methode_von"):                                     # gleiche Methode wie ein anderes Projekt: dessen Seite verlinken, keine zweite
            q = next(x for x in cfg["projekte"] if x["id"] == p["methode_von"])
            mq, mhref = methode_quelle(q, Q), f"{zur_wurzel}lab/methode/{q['id']}/"
        if p.get("nur_kachel"):                                        # nur Kachel, Inhalt pflegt ein anderes Werkzeug (Design Explorer: sync.py).
            if os.path.exists(z):                                      # Kein Ordner in site/, sonst ersetzt deploy.py den Ordner auf dem Server.
                sys.exit(f"{p['ziel']}: Projekt ist nur_kachel, darf in site/ nicht vorkommen")
            lab.append({k: p[k] for k in ("id", "titel", "autoren", "kategorie", "jahr", "datum")} | {"vorschau": p.get("vorschau"), "zuletzt": bool(p.get("zuletzt")), "vorletzt": bool(p.get("vorletzt")), "zuerst": bool(p.get("zuerst")), "zweite": bool(p.get("zweite")), "anfang": bool(p.get("anfang")), "href": p["ziel"], "bild": f"bilder/{p['id']}.webp" + vq(os.path.join(SITE, "bilder", p["id"] + ".webp")), "w": w, "h": h})
            continue
        os.makedirs(z, exist_ok=True)
        if p.get("lernbereich"):                                       # Lernbereich des KI Lernlabors als eigene Seite (Konzeptstudie, Nutzer 23.11.2026)
            lb = os.path.join(Q, "Apps", p["lernbereich"])                # Stand: Dokumentation = lernbereich.py, App = dist/*.html
            lernbereich(p, z, Q, mhref, mq, stand_leiste(stand_text([os.path.join(lb, "lernbereich.py")]),
                                                     stand_text(glob.glob(os.path.join(lb, "dist", "*.html")))))
            if p.get("zurueck"):                                       # Rückweg zur Seite, von der man kommt (Design Explorations → Design Explorer, 25.11.2026)
                zurueck_setzen(z, zur_wurzel, p["zurueck"])
        for ziel, quelle in p.get("dateien", {}).items():
            shutil.copy(os.path.join(Q, quelle), os.path.join(z, ziel))
        for ziel, quelle in p.get("ordner", {}).items():
            shutil.copytree(os.path.join(Q, quelle), os.path.join(z, ziel))
        if mq and p.get("dateien"):                                    # Methode ins Quellcode-Paket, vor dem Versionieren
            methode_in_zips(z, mq, list(p["dateien"]))
        for ziel in p.get("dateien", {}):                              # erst alles kopieren, dann versionieren (?v= braucht die Zieldateien)
            if ziel.endswith(".html"):
                lokal(os.path.join(z, ziel), zur_wurzel, mhref, stand_leiste(stand_text([mq]), stand_text([os.path.join(Q, q) for q in p["dateien"].values()])))
        if p["start"] != "index.html" and not (p.get("lernbereich") and p.get("doku")) and index_von[p["ziel"]] == p["id"]:   # sonst schreibt doku_sammlung bzw. das Projekt mit Kachel die Weiterleitung
            open(os.path.join(z, "index.html"), "w", encoding="utf-8").write(WEITER.format(t=p["titel"]["de"], z=p.get("index_ziel", p["start"]), q=(f'<link rel="code-repository" href="{p["quellcode"]}"><link rel="license" href="https://creativecommons.org/licenses/by/4.0/">' if p.get("quellcode") else "")))
        for alt_seite, ziel_seite in p.get("weiterleitungen", {}).items():   # alte Adressen als Weiterleitung, Hash und Suche gehen mit (Siedlungsanalyse, 29.11.2026)
            os.makedirs(os.path.dirname(os.path.join(SITE, alt_seite)), exist_ok=True)
            open(os.path.join(SITE, alt_seite), "w", encoding="utf-8").write(WEITER.format(t=p["titel"]["de"], z=ziel_seite, q='<meta name="robots" content="noindex">'))
        if p.get("ohne_kachel"):                                       # Seite ohne Kachel im Lab, verlinkt von anderswo (Design Explorations: Kachel im Design Explorer, 25.11.2026)
            continue
        lab.append({k: p[k] for k in ("id", "titel", "autoren", "kategorie", "jahr", "datum")} | {"vorschau": p.get("vorschau"), "zuletzt": bool(p.get("zuletzt")), "vorletzt": bool(p.get("vorletzt")), "zuerst": bool(p.get("zuerst")), "zweite": bool(p.get("zweite")), "anfang": bool(p.get("anfang")), "href": p["ziel"], "bild": f"bilder/{p['id']}.webp" + vq(os.path.join(SITE, "bilder", p["id"] + ".webp")), "w": w, "h": h})
    seite(vorlage, os.path.join(SITE, "index.html"), FILTER.format(id="lab", folge='<option value="folge" data-t="reihenfolge">Reihenfolge</option>', daten=json.dumps({"projekte": lab}, ensure_ascii=False)) + "\n" + UEBER,
          "", "Entwurfsforschung · KI Lab", "lab", alt)
    for p, mq in methoden:                                             # lab/methode/<id>/ und die Übersicht lab/methode/
        doku = doku_sammlung.adresse(p, "../../") or next((doku_sammlung.adresse(q, "../../") for q in cfg["projekte"]   # auch die Doku eines Projekts mit
                                                          if q.get("methode_von") == p["id"] and q.get("doku")), None)        # methode_von (Design Explorations, 27.11.2026)
        methode_seite(vorlage, alt, p["id"], p["titel"], mq, f"../../../{projekt_href(p)}", p["autoren"], p["jahr"], doku)
    methoden_uebersicht(vorlage, alt, [(p["id"], p["titel"], f"../../{projekt_href(p)}", bool(methode_en(mq))) for p, mq in methoden])
    METHODEN.clear(); METHODEN.update({p["id"]: mq for p, mq in methoden})   # für Simulationen und Katalog

    # ---------------------------------------------------------------- Archiv
    arch = json.load(open(os.path.join(HIER, "archiv.json"), encoding="utf-8"))
    karten = []
    for e0 in arch["eintraege"]:
        e = json.load(open(os.path.join(HIER, "archiv_inhalte", e0["id"] + ".json"), encoding="utf-8"))
        up = os.path.join(HIER, "archiv_uebersetzung", e0["id"] + ".json")   # Übersetzung (Agenten 21.11.2026): andere Sprache als das Original
        U = json.load(open(up, encoding="utf-8")) if os.path.exists(up) else {}
        def fassungen(original, ue, orig_sprache):
            """→ (deutsch, englisch) aus Original und Übersetzung; ohne Übersetzung (original, None)."""
            if not ue:
                return original, None
            return (original, ue) if orig_sprache == "de" else (ue, original)
        if U:
            e["titel"] = U.get("titel", e["titel"]); e["vorschau"] = U.get("vorschau", {}).get("de") or e["vorschau"]
            vorschau_en = U.get("vorschau", {}).get("en")
        else:
            vorschau_en = None
        d = os.path.join(SITE, "archiv", e["id"])
        q = os.path.join(HIER, "archiv_medien", e["id"])               # leere Medienordner speichert git nicht (working-papers), dann leer anlegen
        shutil.copytree(q, os.path.join(d, "medien")) if os.path.isdir(q) else os.makedirs(os.path.join(d, "medien"), exist_ok=True)
        bild = e.get("bild")
        if bild:
            w, h = kachelbild(os.path.join(d, bild), os.path.join(SITE, "bilder", f"archiv_{e['id']}.webp"))
        else:
            w, h = titelbild(e["titel"]["de"], os.path.join(SITE, "bilder", f"archiv_{e['id']}.webp"))
        inhalt_de, inhalt_en = fassungen(e["inhalt"], U.get("inhalt"), U.get("original", "de"))
        if bild and bild not in e["inhalt"]:                           # Beitragsbild oben, wenn es nicht schon im Text steht
            inhalt_de = f'<img class="titelbild" src="{bild}" alt="">' + inhalt_de
            inhalt_en = inhalt_en and f'<img class="titelbild" src="{bild}" alt="">' + inhalt_en
        alle = e.get("unterseiten", [])                                # Unterseiten liegen flach unter archiv/<id>/<sid>/, „eltern“ ordnet sie
        nach_id = {u["id"]: u for u in alle}                           # in der Seitenleiste unter einer anderen Unterseite ein (konvertiere.py)
        kinder = lambda sid: [u for u in alle if u.get("eltern") == sid]
        UU = U.get("unterseiten", {})
        for u in alle:                                                  # Titel beider Sprachen an die Unterseiten hängen
            uu = UU.get(u["id"], {})
            if uu.get("titel"):
                u["titel"], u["titel_en"] = uu["titel"].get("de", u["titel"]), uu["titel"].get("en")
        seite(vorlage, os.path.join(d, "index.html"), artikel(e, inhalt_de, "../../", kinder(None), inhalt_en=inhalt_en, kasten=webapps(f"{e['id']}/", "../../")), "../../", f"{e['titel']['de']} · Entwurfsforschung", "archiv", alt)
        for u in alle:
            uu = UU.get(u["id"], {})
            ude, uen = fassungen(u["inhalt"], uu.get("inhalt"), uu.get("original", U.get("original", "de")))
            ue = dict(e, titel={"de": u["titel"], "en": u.get("titel_en") or u["titel"]})
            el = nach_id.get(u.get("eltern"))
            seite(vorlage, os.path.join(d, u["id"], "index.html"),
                  artikel(ue, ude, "../../../", kinder(u["id"]), eltern=(el["titel"], el.get("titel_en")) if el else (e["titel"]["de"], e["titel"].get("en")), zu_unter="../",
                          eltern_href=f"../{el['id']}/" if el else "../", inhalt_en=uen, kasten=webapps(f"{e['id']}/{u['id']}/", "../../../")), "../../../",
                  f"{u['titel']} · Entwurfsforschung", "archiv", alt)
        karten.append({"id": e["id"], "titel": e["titel"], "autoren": e["autoren"], "kategorie": e["kategorie"], "jahr": e["jahr"], "datum": e["datum"],
                       "vorschau": {"de": e["vorschau"], "en": vorschau_en or e["vorschau"]}, "href": f"{e['id']}/",
                       "bild": f"../bilder/archiv_{e['id']}.webp" + vq(os.path.join(SITE, "bilder", f"archiv_{e['id']}.webp")), "w": w, "h": h})
    seite(vorlage, os.path.join(SITE, "archiv", "index.html"),
          FILTER.format(id="archiv", folge='<option value="folge" data-t="reihenfolge">Reihenfolge</option>', daten=json.dumps({"projekte": karten}, ensure_ascii=False)),
          "../", "Archiv · Entwurfsforschung", "archiv", alt)

    # ---------------------------------------------------------------- Publikationen (publikationen/, Wunsch Reinhard 5.12.2026)
    npub = publikationen(vorlage, alt, Q)
    vorab_verzeichnis(vorlage, alt)                                    # publikationen/vorab/: eingefrorene Festlegungen (18.12.2026)

    # ---------------------------------------------------------------- Podcasts (podcasts/, Wunsch Reinhard 12.12.2026)
    npod = podcasts(vorlage, alt)

    # ---------------------------------------------------------------- Frühe Simulationen (simulationen/, 21.11.2026)
    nsim = simulationen(vorlage, alt)

    # ---------------------------------------------------------------- Parametric Planning Catalogue (katalog/, 23.11.2026)
    nkat = katalog(vorlage, alt)

    # ---------------------------------------------------------------- KREMLAS als eigenes Projekt (kremlas/, 23.11.2026)
    kremlas()
    # Sammelseite der Dokumentationen lab/doku/#<id> (Wunsch Reinhard 26.11.2026): lab/<app>/doku/ wird Weiterleitung, Links der Apps zeigen dorthin
    doku_sammlung.sammle(SITE, cfg["projekte"], Q, {p["id"] for p in cfg["projekte"] if p.get("methode")})
    doku_sammlung.erklaert_kopieren(SITE)                              # Erklärseiten „einfach erklärt“ lab/doku/erklaert/<id>/ (8.12.2026)

    # ---------------------------------------------------------------- Wissensbasis (wissensbasis/, 25.11.2026): Anleitung und Paket für Coding-Agenten
    wissensbasis_seite(vorlage, alt, cfg)

    # ---------------------------------------------------------------- Impressum (Platzhalter)
    seite(vorlage, os.path.join(SITE, "impressum", "index.html"),
          open(os.path.join(HIER, "impressum.html"), encoding="utf-8").read(),
          "../", "Impressum · Entwurfsforschung", "", alt)
    # ---------------------------------------------------------------- Quellcode in lab/ lesbar statt ausgeführt (28.11.2026, Wunsch Reinhard über bergdoerfer-a2):
    # der Webspace führte .py als CGI aus (HTTP 500); Unterordner mit eigener .htaccess (kremlas, simulationen …) erben das.
    open(os.path.join(SITE, "lab", ".htaccess"), "w", encoding="utf-8", newline="\n").write(
        "# Quellcode im Browser lesbar statt als Programm ausgeführt (.py antwortete mit 500) – Wunsch Reinhard 28.11.2026\n"
        "RemoveHandler .py .pl .cgi .sh .rb\n"
        'AddType "text/plain; charset=utf-8" .py .md .cjs .sh .txt\n'
        'AddType "text/javascript; charset=utf-8" .mjs\n')
    n = sum(len(f) for _, _, f in os.walk(SITE))
    print(f"site/ gebaut: {len(lab)} Projekte, {len(karten)} Archiveinträge, {npub} Publikationen, {npod} Podcasts, {nsim} Simulationen, {nkat} Katalog-Apps, {n} Dateien")


PUB_BAND_CSS = """<style>
.efz-band{position:fixed;top:0;left:0;right:0;z-index:1000;display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:8px 18px;
 background:#fff;border-bottom:1px solid #cfcfd2;font:14px/1.3 "Geist",system-ui,"Segoe UI",sans-serif;color:#171717;box-sizing:border-box}
.efz-band a{color:inherit;text-decoration:none}
.efz-band .efz-zurueck{color:#4649e1}
.efz-band .efz-reihe{font-family:"Geist Mono",ui-monospace,Consolas,monospace;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#75757d}
.efz-band .efz-rechts{margin-left:auto;display:flex;gap:10px;flex-wrap:wrap}
.efz-band .efz-knopf{border:1.5px solid #4649e1;color:#4649e1;border-radius:6px;padding:6px 12px;font-weight:500}
.efz-band .efz-knopf:hover{background:#d0d1f7}
.efz-band .efz-knopf small{font-family:"Geist Mono",ui-monospace,Consolas,monospace;font-weight:400;font-size:11px;margin-left:6px;opacity:.8}
html{padding-top:var(--efz-hoehe,52px)!important;scroll-padding-top:calc(var(--efz-hoehe,52px) + 8px)}
@media (max-width:760px){.efz-band{gap:6px 10px;padding:6px 10px;font-size:13px}.efz-band .efz-reihe,.efz-band .efz-knopf small{display:none}.efz-band .efz-rechts{margin-left:0;gap:6px}.efz-band .efz-knopf{padding:3px 8px;border-width:1px}}
.efz-band.efz-dunkel{background:#000;color:#f2f2f3;border-bottom-color:#2a2a2e}
.efz-band.efz-dunkel .efz-zurueck,.efz-band.efz-dunkel .efz-knopf{color:#9ea0f3;border-color:#9ea0f3}
.efz-band.efz-dunkel .efz-reihe{color:#8a8a92}
.efz-band.efz-dunkel .efz-knopf:hover{background:#16173a}
@media print{.efz-band{display:none}html{padding-top:0!important}}
</style>"""

# Hell/dunkel wie die Website (vorlage.html): dunkel, außer „entwurfsforschung-theme“ ist „light“ (Reinhard 7.12.2026)
PUB_DUNKEL_JS = 'var dk=true;try{dk=localStorage.getItem("entwurfsforschung-theme")!=="light"}catch(e){}if(dk)b.classList.add("efz-dunkel");'
# Erklärseiten folgen ohne Einstellung sonst dem Betriebssystem; wie die Website gilt dunkel als Grundeinstellung
PUB_ERKL_THEMA = '<style>:root:not([data-theme=light]){color-scheme:dark}</style>'


# Hinweis unter den Kacheln auf das Verzeichnis der Vorab-Festlegungen (18.12.2026)
PUB_VORAB_LINK = ('<p class="mono" style="max-width:1400px;margin:1.5em auto 3em;padding:0 24px"><a href="vorab/">'
                  + zwei("Vorab-Festlegungen und Prüfsummen →", "Pre-registrations and checksums →") + '</a></p>')

PUB_KACHEL_CSS = ("<style>/* Publikationen (Reinhard 7.12.2026): Bilder und Text durchgehend oben bündig (DE und EN), Vorschautext immer drei Zeilen hoch */"
                  "#publikationen .karte .bild{flex:none;align-items:flex-start;height:276px;box-sizing:border-box}"
                  "#publikationen .karte .vorschau{min-height:4.35em}#publikationen .karte .unten{align-items:flex-start}</style>")


def pub_band(p, zurueck, beilagen):
    """Band oben in der HTML-Fassung einer Publikation (Reinhard 7.12.2026): gut sichtbarer Link zur Zenodo-Veröffentlichung,
    Rücklink, Reihe/Nummer/Version, Beilagen. „band_links“ aus publikationen.json ([{href, titel{de,en}}], z. B. eine Vergleichs-
    oder Bewertungsseite) stehen als Knopf direkt neben dem Rücklink (Reinhard 8.12.2026). Deutsch, englisch wenn die Seite auf Englisch gestellt ist (entwurfsforschung-sprache)."""
    esc = html.escape
    doi = p.get("doi")
    if not doi and p.get("entwurf"):      # Arbeitsfassung mit Ergebnissen, noch ohne DOI (Reinhard 10.12.2026)
        reihe = (f'InfAU Working Paper · <span data-de="{esc(p["entwurf"]["de"])}" data-en="{esc(p["entwurf"]["en"])}">'
                 f'{esc(p["entwurf"]["de"])}</span>')
    elif not doi:      # angekündigtes Arbeitspapier (Reinhard 7.12.2026): Band ohne Zenodo-Link
        reihe = 'InfAU Working Paper · <span data-de="in Vorbereitung" data-en="in preparation">in Vorbereitung</span>'
    else:
        reihe = (f'InfAU Working Paper <span data-de="Nr." data-en="No.">Nr.</span> {p["nummer"]} · Version {p["version"]}'
                 if p.get("nummer") else esc(p["kategorie"]["de"]))
    links = "".join(f'<a class="efz-knopf" href="{esc(h)}" data-de="{esc(t["de"])}" data-en="{esc(t["en"])}">{esc(t["de"])}</a>'
                    for h, t in beilagen)
    neben = "".join(f'<a class="efz-knopf efz-neben" href="{esc(l["href"])}" data-de="{esc(l["titel"]["de"])}" data-en="{esc(l["titel"]["en"])}">{esc(l["titel"]["de"])}</a>'
                    for l in p.get("band_links", []))
    zenodo = (f'<a class="efz-knopf" href="https://doi.org/{esc(doi)}" target="_blank" rel="noopener" data-de="Auf Zenodo: PDF, Daten, Zitieren ↗" '
              f'data-en="On Zenodo: PDF, data, citation ↗">Auf Zenodo: PDF, Daten, Zitieren ↗</a>') if doi else ''
    doi_klein = ('var d=b.querySelector(\'a[href^="https://doi.org/"]\');var s=document.createElement("small");s.textContent="'
                 + esc(doi.replace("10.5281/", "")) + '";d.appendChild(s);') if doi else ''
    return (PUB_BAND_CSS + '<nav class="efz-band" aria-label="Zenodo">'
            f'<a class="efz-zurueck" href="{esc(zurueck[0])}" data-de="← {esc(zurueck[1]["de"])}" data-en="← {esc(zurueck[1]["en"])}">← {esc(zurueck[1]["de"])}</a>{neben}'
            f'<span class="efz-reihe">{reihe}</span><span class="efz-rechts">{links}{zenodo}</span></nav>'
            '<script>(function(){var b=document.currentScript.previousElementSibling,en=false;'
            'try{en=localStorage.getItem("entwurfsforschung-sprache")==="en"}catch(e){}' + PUB_DUNKEL_JS +
            'b.querySelectorAll("[data-en]").forEach(function(a){var t=en?a.dataset.en:a.dataset.de,k=a.querySelector("small");'
            'a.textContent=t;if(k)a.appendChild(k)});'
            + doi_klein +
            'function h(){document.documentElement.style.setProperty("--efz-hoehe",b.offsetHeight+"px")}h();addEventListener("resize",h)})();</script>')


def pub_html(p, Q):
    """HTML-Fassung nach site/publikationen/<id>/artikel.html kopieren, Band direkt nach <body> (Beilagen daneben, eigener Band
    mit Rücklink zum Artikel). Gibt es publikationen_erklaerung/<id>/index.html (Erklärseite „Worum es geht“, Reinhard 7.12.2026),
    kommt der ganze Ordner nach publikationen/<id>/, die Kachel führt dorthin und der Artikel verweist zurück. Gibt den Kachel-Link zurück."""
    d = os.path.join(SITE, "publikationen", p["id"])
    os.makedirs(d, exist_ok=True)
    zur_liste = ("../", {"de": "Publikationen", "en": "Publications"})
    erkl = os.path.join(HIER, "publikationen_erklaerung", p["id"])
    mit_erkl = os.path.exists(os.path.join(erkl, "index.html"))
    worum = ("./", {"de": "Worum es geht", "en": "What it is about"})
    beil = [(b["datei"], b["titel"]) for b in p.get("beilagen", [])]
    seiten = [("artikel.html", os.path.join(Q, p["html"]), worum if mit_erkl else zur_liste, beil)]
    seiten += [(b["datei"], os.path.join(Q, b["html"]), ("artikel.html", {"de": "Artikel", "en": "Article"}), []) for b in p.get("beilagen", [])]
    if mit_erkl:
        for n in os.listdir(erkl):
            if n != "index.html" and os.path.isfile(os.path.join(erkl, n)) and not n.endswith(".md"):
                shutil.copy2(os.path.join(erkl, n), os.path.join(d, n))
            elif n == "vorab" and os.path.isdir(os.path.join(erkl, n)):   # eingefrorene Vorab-Festlegung bleibt nach der Veröffentlichung erreichbar (21.12.2026)
                shutil.copytree(os.path.join(erkl, n), os.path.join(d, n), dirs_exist_ok=True)
        seiten.append(("index.html", os.path.join(erkl, "index.html"), zur_liste,
                       [("artikel.html", {"de": "Artikel lesen", "en": "Read the article"})]))
    for datei, quelle, zurueck, bl in seiten:
        t = open(quelle, encoding="utf-8").read()
        if t.count("<body>") != 1 or p["doi"] not in t:
            sys.exit(f"publikationen.json {p['id']}: {quelle} hat nicht genau ein <body> oder enthält die DOI {p['doi']} nicht")
        open(os.path.join(d, datei), "w", encoding="utf-8", newline="\n").write(t.replace("<body>", "<body>\n" + (PUB_ERKL_THEMA if datei == "index.html" else "") + pub_band(p, zurueck, bl), 1))
    return p["id"] + ("/" if mit_erkl else "/artikel.html")


Q_PLANUNG = None   # Planungsgrundlagen-Ordner, gesetzt in publikationen()


def pub_angekuendigt(p):
    """Angekündigtes Arbeitspapier (Reinhard 7.12.2026): nur die Erklärseite publikationen_erklaerung/<id>/ nach publikationen/<id>/,
    Band mit Rücklink und „in Vorbereitung“, ohne Artikel und ohne DOI. Gibt den Kachel-Link zurück.
    Arbeitsfassung (Feld „entwurf“, Reinhard 10.12.2026): zusätzlich Unterordner der Erklärseite (z. B. eine Kartenseite map/)
    und, mit „html“, der Artikelentwurf als artikel.html mit Band; weiter ohne DOI und mit orangem Rahmen auf der Kachel."""
    d = os.path.join(SITE, "publikationen", p["id"])
    os.makedirs(d, exist_ok=True)
    erkl = os.path.join(HIER, "publikationen_erklaerung", p["id"])
    if not os.path.exists(os.path.join(erkl, "index.html")):
        sys.exit(f"publikationen.json {p['id']}: angekündigt, aber publikationen_erklaerung/{p['id']}/index.html fehlt")
    for n in os.listdir(erkl):
        if n != "index.html" and os.path.isfile(os.path.join(erkl, n)) and not n.endswith(".md"):
            shutil.copy2(os.path.join(erkl, n), os.path.join(d, n))
        elif (p.get("entwurf") or n == "vorab") and os.path.isdir(os.path.join(erkl, n)):   # vorab/: eingefrorene Vorab-Festlegung (11.12.2026)
            shutil.copytree(os.path.join(erkl, n), os.path.join(d, n), dirs_exist_ok=True)
    t = open(os.path.join(erkl, "index.html"), encoding="utf-8").read()
    # Zenodo-DOIs anderer veröffentlichter Einträge dürfen genannt werden (Hinweis auf ein erschienenes Teilpapier, 16.12.2026),
    # jede andere Zenodo-DOI hieße: das angekündigte Papier ist schon erschienen
    fremd = {q["doi"] for q in json.load(open(os.path.join(HIER, "publikationen.json"), encoding="utf-8"))["publikationen"] if q.get("doi") and q["id"] != p["id"]}
    fremd |= set(p.get("zitierte_dois", []))   # ausdrücklich als Quelle zitierte Zenodo-DOIs, z. B. Datensätze (18.12.2026)
    eigene = set(re.findall(r"doi\.org/(10\.5281/[\w.]+)", t)) - fremd
    if t.count("<body>") != 1 or eigene:
        sys.exit(f"publikationen.json {p['id']}: Erklärseite hat nicht genau ein <body> oder nennt schon eine eigene Zenodo-DOI {sorted(eigene)}")
    beil = []
    if p.get("entwurf") and p.get("html"):
        a = open(os.path.join(Q_PLANUNG, p["html"]), encoding="utf-8").read()
        if a.count("<body>") != 1:
            sys.exit(f"publikationen.json {p['id']}: Artikelentwurf {p['html']} hat nicht genau ein <body>")
        open(os.path.join(d, "artikel.html"), "w", encoding="utf-8", newline="\n").write(
            a.replace("<body>", "<body>\n" + pub_band(p, ("./", {"de": "Worum es geht", "en": "What it is about"}), []), 1))
        beil = [("artikel.html", {"de": "Artikel lesen (Entwurf)", "en": "Read the article (draft)"})]
    band = pub_band(p, ("../", {"de": "Publikationen", "en": "Publications"}), beil)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(t.replace("<body>", "<body>\n" + PUB_ERKL_THEMA + band, 1))
    return p["id"] + "/"


VORAB_ART = {"pre-registration": ("Vorab-Festlegung", "Pre-registration"), "addendum": ("Ergänzung der Vorab-Festlegung", "Addendum"),
             "protocol": ("Eingefrorenes Protokoll", "Frozen protocol")}


def vorab_verzeichnis(vorlage, alt):
    """publikationen/vorab/ (Wunsch Reinhard König 18.12.2026): alle öffentlichen eingefrorenen Vorab-Festlegungen und Protokolle mit
    Prüfsummen, Kopie und Internet-Archive-Aufnahme. Quelle ist das Register freezes.json im GitLab-Projekt infau/lab-projects/register;
    vorab.json hier ist dessen öffentlicher Teil aus „freeze.py export“ des Handbuchs (nie von Hand ändern)."""
    V = json.load(open(os.path.join(HIER, "vorab.json"), encoding="utf-8"))
    if "freeze.py export" not in V.get("about", ""):
        sys.exit("vorab.json: nicht aus freeze.py export – bitte mit dem Werkzeug des Handbuchs erzeugen")
    P = {p["id"]: p for p in json.load(open(os.path.join(HIER, "publikationen.json"), encoding="utf-8"))["publikationen"]}
    esc = html.escape

    def eintrag(e, en):
        art = VORAB_ART[e["kind"]][1 if en else 0]
        t = e["title"]["en"] if en or not e["title"].get("de") else e["title"]["de"]
        p = P.get(e.get("website_id", ""))
        papier = ""
        if p:
            name = p.get("anzeige", p["titel"])["en" if en else "de"]
            nr = (f'InfAU Working Paper {p["nummer"]} · ' if p.get("nummer") else "")
            papier = f'<p class="vorab-papier">{nr}<a href="../{esc(p["id"])}/">{esc(name)}</a></p>'
        kopie = {}
        for c in e["copies"]:
            kopie[c["url"].rsplit("/", 1)[-1]] = c
        zeilen = ""
        for d in e["files"]:
            n = d["path"].rsplit("/", 1)[-1]
            c = kopie.get(n)
            links = ""
            if c:
                links = f' · <a href="{esc(c["url"])}">{"file" if en else "Datei"}</a>'
                if c.get("archive"):
                    links += f' · <a href="{esc(c["archive"])}">Internet Archive</a>'
            zeilen += f'<li><code>{esc(n)}</code>{links}<br><code class="vorab-hash">{d["sha256"]}</code></li>'
        datum = e["date"]
        if not en:
            j, m, t_ = datum.split("-"); datum = f"{int(t_)}.{int(m)}.{j}"
        merk = e.get("remark", {}).get("en" if en else "de", "")       # Hinweis für Leser, z. B. „erst nach den Ergebnissen öffentlich“ (20.12.2026)
        merk = f'<p class="vorab-papier">{esc(merk)}</p>' if merk else ""
        return (f'<section class="vorab-eintrag"><p class="mono">{datum} · {esc(art)}</p><h3>{esc(t)}</h3>{papier}{merk}'
                f'<ul class="vorab-dateien">{zeilen}</ul></section>')

    css = ("<style>.vorab-eintrag{border-top:1px solid var(--line);padding:1em 0 .4em}.vorab-eintrag h3{margin:.2em 0 .3em}"
           ".vorab-papier{margin:.2em 0 .5em}.vorab-dateien{list-style:none;padding:0;margin:0}.vorab-dateien li{margin:.45em 0}"
           ".vorab-hash{font-size:.85em;overflow-wrap:anywhere;word-break:break-all;opacity:.85}</style>")
    stand = V.get("exported", "")
    j, m, t_ = stand.split("-") if stand else ("", "", "")
    de = (css + "<p>Bevor wir rechnen, legen wir fest, was geprüft wird: Hypothesen, Regeln und Schwellen. Diese <b>Vorab-Festlegung</b> "
          "wird eingefroren. Ihre <b>Prüfsumme</b> (SHA-256) ist ein Fingerabdruck der Datei: Ändert sich auch nur ein Zeichen, "
          "ergibt sich eine ganz andere Zahl. Die Aufnahme im <b>Internet Archive</b> zeigt unabhängig von uns, seit wann die Datei "
          "so vorliegt. So lässt sich nachprüfen, dass die Festlegung vor den Ergebnissen stand und danach nicht angepasst wurde. "
          "Abweichungen nach dem Einfrieren nennt jedes Arbeitspapier offen.</p>"
          "<p><b>Selbst nachprüfen:</b> Datei laden und die Prüfsumme berechnen, unter Linux <code>sha256sum VORAB.md</code>, "
          "unter macOS <code>shasum -a 256 VORAB.md</code>, unter Windows <code>certutil -hashfile VORAB.md SHA256</code>. "
          "Das Ergebnis muss mit der Zahl unten übereinstimmen. Die Prüfsummen gelten für die Dateien, wie sie auf dem Server liegen "
          "(Unix-Zeilenenden). Das Internet Archive liefert manche Kopien gepackt aus; entpackt sind sie gleich.</p>"
          "<p>Die Liste entsteht aus dem Register der Arbeitspapiere der Professur (GitLab-Projekt infau/lab-projects/register). "
          "Festgelegtes wird in einem Eintrag nie geändert; es kommen nur Kopien oder Hinweise dazu. Interne Festlegungen ohne Freigabe zur Veröffentlichung stehen nur dort."
          + (f" Stand: {int(t_)}.{int(m)}.{j}." if stand else "") + "</p>"
          + "".join(eintrag(e, False) for e in V["entries"]))
    en = (css + "<p>Before we compute anything, we fix what will be tested: hypotheses, rules and thresholds. This <b>pre-registration</b> "
          "is frozen. Its <b>checksum</b> (SHA-256) is a fingerprint of the file: if a single character changes, the number is completely "
          "different. The snapshot in the <b>Internet Archive</b> shows, independently of us, since when the file has existed in this form. "
          "Anyone can thus check that the rules were fixed before the results and not adjusted afterwards. Every working paper reports "
          "deviations after freezing openly.</p>"
          "<p><b>Check it yourself:</b> download the file and compute the checksum, on Linux <code>sha256sum VORAB.md</code>, on macOS "
          "<code>shasum -a 256 VORAB.md</code>, on Windows <code>certutil -hashfile VORAB.md SHA256</code>. The result must equal the number "
          "below. The checksums apply to the files as they are on the server (Unix line endings). The Internet Archive serves some copies "
          "packed; unpacked they are identical.</p>"
          "<p>The list is generated from the register of the chair's working papers (GitLab project infau/lab-projects/register). What an "
          "entry fixes is never changed; only copies or remarks are added. Internal freezes not approved for publication are listed only there."
          + (f" As of {stand}." if stand else "") + "</p>"
          + "".join(eintrag(e, True) for e in V["entries"]))
    k = {"titel": {"de": "Vorab-Festlegungen und Prüfsummen", "en": "Pre-registrations and checksums"},
         "kategorie": {"de": "Verzeichnis", "en": "Register"}, "jahr": "2026", "autoren": "R. König · Claude"}
    seite(vorlage, os.path.join(SITE, "publikationen", "vorab", "index.html"),
          artikel(k, de, "../../", eltern=("Publikationen", "Publications"), eltern_href="../", inhalt_en=en), "../../",
          "Vorab-Festlegungen · Entwurfsforschung", "publikationen", alt)
    return len(V["entries"])


def publikationen(vorlage, alt, Q):
    """Sammelseite publikationen/ (Wunsch Reinhard König 5.12.2026): alle Publikationen des KI Lab als Kacheln wie Startseite und Archiv,
    nur Preprints und Artikel: keine Dokumentationen (die sammelt lab/doku/), kein Quellcode, keine Datensätze (Reinhard 5.12.2026). Daten aus publikationen.json, Kachel öffnet
    die HTML-Fassung publikationen/<id>/ mit Zenodo-Band (pub_html, Reinhard 7.12.2026), ohne „html“ die DOI. Mit „kennung“ und „quelle“
    müssen Titel und DOI mit dem PUB-Eintrag der Quelldatei in Planungsgrundlagen übereinstimmen (eine Quelle, keine Abweichung).
    Kachelbild bilder/pub_<id>.png (publikationsbilder.py), sonst ein Titelbild."""
    import importlib.util
    P = json.load(open(os.path.join(HIER, "publikationen.json"), encoding="utf-8"))["publikationen"]
    # Neueste zuerst (Reinhard 7.12.2026), das ist die Sortierung „Reihenfolge“: Einträge ohne Nummer (angekündigt, in Vorbereitung)
    # vor den nummerierten, dann nach Working-Paper-Nummer absteigend, bei gleicher Nummer bzw. ohne Nummer nach Datum absteigend
    P = sorted(P, key=lambda p: (p.get("nummer") or "9999-99", p.get("datum") or ""), reverse=True)
    global Q_PLANUNG
    Q_PLANUNG = Q
    mods, karten = {}, []
    for p in P:
        if p.get("angekuendigt"):      # angekündigte Arbeitspapiere mit Erklärseite (Reinhard 7.12.2026), Arbeitsfassungen (10.12.2026)
            if p["kategorie"]["de"] not in ("Arbeitspapier in Vorbereitung", "Arbeitsfassung") or p.get("doi"):
                sys.exit(f"publikationen.json {p['id']}: angekündigt heißt Kategorie „Arbeitspapier in Vorbereitung“ und noch keine DOI")
        elif p["kategorie"]["de"] not in ("Preprint", "Artikel"):          # nur Preprints und Artikel, kein Quellcode, keine Daten (Reinhard 5.12.2026)
            sys.exit(f"publikationen.json {p['id']}: Kategorie {p['kategorie']['de']!r} – auf die Seite kommen nur Preprints und Artikel")
        if p.get("kennung"):
            if p["quelle"] not in mods:
                spec = importlib.util.spec_from_file_location("pub_" + str(len(mods)), os.path.join(Q, p["quelle"]))
                m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); mods[p["quelle"]] = m
            q = mods[p["quelle"]].PUB[p["kennung"]]
            if q["doi"] != p["doi"] or q["titel"] != p["titel"]:
                sys.exit(f"publikationen.json {p['id']}: Titel oder DOI weicht von {p['quelle']} PUB[{p['kennung']}] ab")
        eigen = os.path.join(HIER, "bilder", f"pub_{p['id']}.png")
        ziel = os.path.join(SITE, "bilder", f"pub_{p['id']}.webp")
        w, h = kachelbild(eigen, ziel) if os.path.exists(eigen) else titelbild(p["titel"]["de"], ziel)
        karten.append({k: p[k] for k in ("id", "titel", "autoren", "kategorie", "jahr", "datum", "vorschau")}
                      | {"titel": p.get("anzeige", p["titel"])}       # Kacheltitel je Sprache (Reinhard 7.12.2026); „titel“ bleibt Originaltitel
                      | {"href": pub_angekuendigt(p) if p.get("angekuendigt") else pub_html(p, Q) if p.get("html") else "https://doi.org/" + p["doi"], "bild": f"../bilder/pub_{p['id']}.webp" + vq(ziel), "w": w, "h": h})
    # Noch nicht veröffentlichte (angekündigte) Arbeitspapiere: Titelblatt orange gepunktet umrandet (Reinhard 7.12.2026);
    # Regel über den Bildnamen, damit das gemeinsame Kachel-Skript der Vorlage unverändert bleibt
    vorab = [p["id"] for p in P if p.get("angekuendigt")]
    vorab_css = ("<style>" + ",".join(f'#publikationen .karte img[src*="/pub_{i}.webp"]' for i in vorab)
                 + "{width:auto;height:auto;outline:2px dotted #f08a24;outline-offset:4px}</style>") if vorab else ""
    seite(vorlage, os.path.join(SITE, "publikationen", "index.html"),
          PUB_KACHEL_CSS + vorab_css + FILTER.format(id="publikationen", folge='<option value="folge" data-t="reihenfolge">Reihenfolge</option>', daten=json.dumps({"projekte": karten}, ensure_ascii=False))
          + PUB_VORAB_LINK,
          "../", "Publikationen · Entwurfsforschung", "publikationen", alt)
    return len(karten)


def wissensbasis_seite(vorlage, alt, cfg):
    """lab/wissensbasis/ (Nutzer 25.11.2026): wie man das KI Lab mit einem Coding-Agenten als Wissensbasis für neue Projekte nutzt.
    Texte in wissensbasis/seite.de.md und seite.en.md (Platzhalter {{PROJEKTE}}, {{DATEIEN}}, {{ANPASSUNGEN}}, {{STAND}}); Paket
    KI-Lab_Wissensbasis.zip und Einzeldateien unter dateien/ aus wissensbasis/paket.py (mit Datenschutzprüfung, bricht bei Befund ab).
    Läuft nach simulationen(), katalog() und kremlas(), weil die Projektliste die Quellcode-Pakete im Bau zählt."""
    sys.path.insert(0, HIER)
    from wissensbasis.paket import baue_paket, ZIP
    p = next((p for p in cfg["projekte"] if p["id"] == "wissensbasis"), None)
    if not p:
        return
    d = os.path.join(SITE, p["ziel"])
    info = baue_paket(d, cfg, METHODEN, SITE)
    kb = lambda n: f"{n / 1024:.0f} KB" if n >= 1024 else f"{n} B"

    def projekte(sp):
        de = sp == "de"
        z = ["| Projekt | Methode | Quellcode |" if de else "| Project | Method | Source code |", "|---|---|---|"]
        for e in info["liste"]:
            if e["pakete"]:
                q = " · ".join(f"[{os.path.basename(x)[:-4].replace('_', ' ')}](../../{x})" for x in e["pakete"])
            elif e["je_app"]:
                q = f"je App ein `quellcode.zip` ({len(e['je_app'])} Apps)" if de else f"one `quellcode.zip` per app ({len(e['je_app'])} apps)"
            elif e["offen"]:
                q = "kein Paket, App-Dateien offen im Ordner" if de else "no package, app files open in the folder"
            else:
                q = "eigenes Werkzeug, kein Paket" if de else "separate tool, no package"
            m = f"[{'Methode' if de else 'Method'}](../methode/{e['id']}/)" if e["methode"] else "–"
            z.append(f"| [{e['titel'][sp]}](../../{e['href']}) | {m} | {q} |")
        return "\n".join(z)

    def dateien(sp):
        z = ["| Datei | Größe |" if sp == "de" else "| File | Size |", "|---|---|"]
        return "\n".join(z + [f"| [`{n}`]({w}) | {kb(g)} |" for n, w, g in info["dateien"]])

    anp = {"de": "**In der Paketkopie angepasst bzw. weggelassen:**\n\n" + "\n".join(f"- `{pp}`: {was}" for pp, was in info["angepasst"])
                 + "\n" + "\n".join(f"- {x}" for x in info["nicht"]),
           "en": "The adaptations and omissions in the package copy are listed (in German) in [LIESMICH.md](dateien/LIESMICH.md)."}

    def text(sp):
        t = open(os.path.join(HIER, "wissensbasis", f"seite.{sp}.md"), encoding="utf-8").read()
        werte = {"PROJEKTE": projekte(sp), "DATEIEN": dateien(sp), "ANPASSUNGEN": anp[sp],
                 "STAND": info["stand"].strftime("%d.%m.%Y") if sp == "de" else info["stand"].isoformat()}
        for k, v in werte.items():
            t = t.replace("{{" + k + "}}", v)
        if "{{" in t:
            sys.exit(f"wissensbasis/seite.{sp}.md: Platzhalter nicht ersetzt")
        return md_html(t)

    # Menü links (Wunsch Reinhard 8.12.2026): Abschnitte der Seite als Sprungmarken und Inhalt des Pakets als Übersicht.
    # Überschriften bekommen ids mit Sprachpräfix, weil beide Fassungen im selben Dokument stehen.
    abschnitte = {}
    def mit_ids(h, sp):
        abschnitte[sp], vergeben = [], set()
        def setze(m):
            name = re.sub(r"<[^>]+>", "", m.group(2))
            s = f"{sp}-" + (re.sub(r"[^a-z0-9]+", "-", name.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))).strip("-") or "abschnitt")
            while s in vergeben:
                s += "-2"
            vergeben.add(s); abschnitte[sp].append((m.group(1), s, name))
            return f'<h{m.group(1)} id="{s}">{m.group(2)}</h{m.group(1)}>'
        return re.sub(r"<h([23])>(.*?)</h\1>", setze, h)
    text_de, text_en = mit_ids(text("de"), "de"), mit_ids(text("en"), "en")

    def menue_abschnitte(sp):
        return "".join(f'<a class="{"unter" if n == "3" else "haupt"}" href="#{s}">{name}</a>' for n, s, name in abschnitte[sp])
    dd = os.path.join(d, "dateien")
    def anzahl(o):
        return sum(len(fs) for _, _, fs in os.walk(os.path.join(dd, o)))
    ordner = [("working-paper", "README.md", "Arbeitspapiere: Handbuch von Lab Projects", "Working papers: Lab Projects handbook"),
              ("methoden", "README.md", "Methodenkatalog und alle METHODE.md", "Method catalogue and all METHODE.md files"),
              ("skills", None, "Skills für Coding-Agenten", "Skills for coding agents"),
              ("rezepte", None, "Rezepte für wiederkehrende Aufgaben", "Recipes for recurring tasks"),
              ("konzepte", None, "Konzepte", "Concepts")]
    paket = [f'<a class="haupt" href="dateien/AGENTS.md">AGENTS.md</a><span class="info">{zwei("Startdatei für Agenten", "start file for agents")}</span>']
    for o, start, de_, en_ in ordner:
        if not os.path.isdir(os.path.join(dd, o)):
            continue
        n = anzahl(o)
        if start:
            kopf_o = f'<a class="haupt" href="dateien/{o}/{start}">{o}/</a>'
        else:                                                           # ohne Startdatei: zur Dateiliste unten, je Sprache eigene Sprungmarke
            tabelle = {sp: next((s for _, s, name in abschnitte[sp] if name.startswith(("Inhalt des Pakets", "Contents of the package"))), "") for sp in ("de", "en")}
            kopf_o = "".join(f'<a class="haupt nur-{sp}" href="#{tabelle[sp]}">{o}/</a>' for sp in ("de", "en"))
        paket.append(f'{kopf_o}<span class="info">{zwei(de_, en_)} · {n} {zwei("Dateien" if n != 1 else "Datei", "files" if n != 1 else "file")}</span>')
        if o == "skills":                                               # Skills einzeln, sie sind der Einstieg für Agenten
            for s_ in sorted(os.listdir(os.path.join(dd, o))):
                if os.path.isfile(os.path.join(dd, o, s_, "SKILL.md")):
                    paket.append(f'<a class="unter" href="dateien/{o}/{s_}/SKILL.md">{s_}</a>')
    paket.append(f'<a class="haupt" href="{ZIP}">{ZIP}</a><span class="info">{zwei("alles in einer Datei", "everything in one file")} · {kb(info["zip"])}</span>')
    menue = ('<style>'
             '.artikel > aside.mit-menue { position: sticky; top: var(--kopf-h, var(--row)); align-self: start; max-height: calc(100vh - var(--kopf-h, var(--row))); overflow-y: auto; overscroll-behavior: contain; }'
             ' .menue { display: flex; flex-direction: column; gap: 14px; border-top: 1px solid var(--line); padding-top: 16px; }'
             ' .menue summary { cursor: pointer; color: var(--accent-text); text-transform: uppercase; letter-spacing: .06em; font-size: 12px; list-style-position: outside; }'
             ' .menue .m-liste { display: flex; flex-direction: column; gap: 2px; margin-top: 8px; }'
             ' .menue a { color: var(--ink-2, var(--ink)); text-decoration: none; padding: 3px 0 3px 10px; border-left: 2px solid transparent; line-height: 1.35; }'
             ' .menue a:hover { color: var(--accent-text); }'
             ' .menue a.unter { padding-left: 24px; font-size: .9em; color: var(--muted); }'
             ' .menue a.aktiv { color: var(--accent-text); border-left-color: var(--accent-text); }'
             ' .menue .info { color: var(--muted); font-size: .82em; padding: 0 0 6px 12px; line-height: 1.3; }'
             ' .text h2[id], .text h3[id] { scroll-margin-top: calc(var(--kopf-h, var(--row)) + 16px); }'
             ' @media (max-width: 900px) { .artikel > aside.mit-menue { position: static; max-height: none; overflow: visible; } }'
             '</style>'
             f'<div class="menue">'
             f'<details open class="m-inhalt"><summary class="mono">{zwei("Inhalt dieser Seite", "On this page")}</summary>'
             f'<div class="m-liste nur-de" lang="de">{menue_abschnitte("de")}</div><div class="m-liste nur-en" lang="en">{menue_abschnitte("en")}</div></details>'
             f'<details open class="m-paket"><summary class="mono">{zwei("Im Paket", "In the package")}</summary><div class="m-liste">{"".join(paket)}</div></details>'
             '</div>'
             '<script>(function () {'                                   # schmal: Menü zu; breit: aktuellen Abschnitt hervorheben
             ' var kopf = document.querySelector("header"), kh = function () { return kopf ? kopf.getBoundingClientRect().height : 64; };'   # Kopf ist höher als --row (Logozeile)
             ' var setze = function () { document.documentElement.style.setProperty("--kopf-h", kh() + "px"); }; setze(); addEventListener("resize", setze);'
             ' if (matchMedia("(max-width: 900px)").matches) document.querySelectorAll(".menue details").forEach(function (d) { d.open = false; });'
             ' var beobachten = function () { var links = [].slice.call(document.querySelectorAll(".m-inhalt a"));'
             '  var koepfe = [].slice.call(document.querySelectorAll(".text h2[id], .text h3[id]")), wartet = false;'
             '  var markiere = function () { wartet = false; var linie = kh() + 24, id = null;'   # aktiv = letzte Überschrift oberhalb der Leselinie unter dem Kopf
             '   koepfe.forEach(function (h) { if (h.offsetParent && h.getBoundingClientRect().top <= linie) id = h.id; });'
             '   links.forEach(function (a) { a.classList.toggle("aktiv", a.getAttribute("href") === "#" + id); }); };'
             '  addEventListener("scroll", function () { if (!wartet) { wartet = true; requestAnimationFrame(markiere); } }, { passive: true }); markiere(); };'
             ' if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", beobachten); else beobachten();'
             '})();</script>')

    haupt = [("AGENTS.md", "Startdatei für Agenten", "start file for agents"), ("CLAUDE.md", "für Claude Code, bindet AGENTS.md ein", "for Claude Code, includes AGENTS.md"),
             ("LIESMICH.md", "für Menschen, Lizenz", "for people, licence"), ("PROJEKTE.md", "Projekte mit Paketen", "projects with packages"),
             ("methoden/README.md", "Methodenkatalog", "method catalogue")]
    if any(n == "methoden/README.en.md" for n, _, _ in info["dateien"]):   # englische Fassung des Katalogs (30.11.2026)
        haupt.append(("methoden/README.en.md", "Methodenkatalog, englisch", "method catalogue in English"))
    kasten = ('<style>.text pre { white-space: pre-wrap; overflow-wrap: anywhere; background: var(--surface); border: 1px solid var(--line);'
              ' border-radius: 6px; padding: 12px 14px; font-size: 14px; line-height: 1.5; }'      # Prompts als Kasten, umbrechen statt seitlich scrollen
              ' @media (max-width: 600px) { .text .tabelle table, .text .tabelle tbody, .text .tabelle tr, .text .tabelle td { display: block; }'
              ' .text .tabelle thead { display: none; } .text .tabelle tr { border-bottom: 1px solid var(--line); padding: 8px 0; }'
              ' .text .tabelle td { border: 0 !important; padding: 2px 0 !important; } .text .tabelle td:first-child { font-weight: 500; } }</style>'   # Tabellen schmal untereinander
              f'<aside class="webapps"><div class="mono">{zwei("Paket für Coding-Agenten", "Package for coding agents")}</div>'
              f'<p>{zwei("Startdatei, Methodenkatalog, alle METHODE.md, Skills und Rezepte – zum Hineinlegen in einen neuen Projektordner.", "Start file, method catalogue, all METHODE.md files, skills and recipes – to put into a new project folder.")}</p>'
              f'<ul><li><a href="{ZIP}">{ZIP}</a> · {kb(info["zip"])}</li>'
              + "".join(f'<li><a href="dateien/{n}">{n}</a> · {zwei(de_, en_)}</li>' for n, de_, en_ in haupt)
              + f'<li><a href="../methode/">→ {zwei("Alle Methoden", "All methods")}</a></li>'
              f'<li><a href="../../lab/methode/wissensbasis/">→ {zwei("Methode dieser Seite", "Method of this page")}</a></li></ul></aside>')
    e = {"titel": p["titel"], "kategorie": p["kategorie"], "jahr": p["jahr"], "autoren": p["autoren"],
         "stand": stand_text(glob.glob(os.path.join(HIER, "wissensbasis", "**", "*.md"), recursive=True))}   # Zeitstempel (25.11.2026)
    ziel = os.path.join(d, "index.html")
    seite(vorlage, ziel, artikel(e, text_de, "../../", eltern=("KI Lab", "AI Lab"), eltern_href="../../", inhalt_en=text_en, kasten=kasten, menue=menue),
          "../../", f"{p['titel']['de']} · Entwurfsforschung", "lab", alt)
    h_ = versionieren(open(ziel, encoding="utf-8").read(), d)            # ?v= am ZIP gegen den Cloudflare-Cache (erst lesen, dann schreiben)
    open(ziel, "w", encoding="utf-8").write(h_)


METHODEN = {}                       # Projekt-id → Pfad der METHODE.md (bauen() füllt es für simulationen() und katalog())
SIM = os.path.join(HIER, "simulationen")
SIM_NICHT_MUSTER = ("node_modules", ".git", "__pycache__", "_pruefung", "*.local.*", "quellcode.zip")
SIM_NICHT = shutil.ignore_patterns(*SIM_NICHT_MUSTER)
SIM_TEXT = {"de": ("Frühe Simulationen", "Die Simulationsprogramme der alten Website – Delphi, NetLogo, AutoCAD-VBA, entstanden 2005 bis 2008 – neu umgesetzt als Web-Apps. Die Regeln und Parameter folgen den Originalen; jede App verweist auf ihre Archivseite und lässt sich als Quellcode herunterladen und weiterentwickeln.",
                   "Sortiert nach Entstehungsdatum, neueste zuerst; weitere Modelle kommen nach und nach hinzu."),
            "en": ("Early Simulations", "The simulation programs of the old website – Delphi, NetLogo, AutoCAD VBA, written between 2005 and 2008 – re-implemented as web apps. Rules and parameters follow the originals; every app links to its archive page and can be downloaded as source code to develop further.",
                   "Sorted by date of origin, newest first; more models will be added step by step.")}


def simulationen(vorlage, alt):
    """Bereich lab/simulationen/: Übersicht (Kachelraster) und je App mit Status „umgesetzt“ in simulationen/bestand.json
    der App-Ordner, quellcode.zip (App-Ordner + _gemeinsam/) und das Kachelbild aus <id>/vorschau.png."""
    import zipfile
    bestand = json.load(open(os.path.join(SIM, "bestand.json"), encoding="utf-8"))
    gruppen = {g["id"]: g for g in bestand.get("gruppen", [])}
    ziel = os.path.join(SITE, "lab", "simulationen")
    shutil.copytree(os.path.join(SIM, "_gemeinsam"), os.path.join(ziel, "_gemeinsam"), ignore=SIM_NICHT, dirs_exist_ok=True)
    os.makedirs(os.path.join(ziel, "bilder"), exist_ok=True)
    open(os.path.join(ziel, ".htaccess"), "w", encoding="utf-8").write(          # Markdown im Browser lesbar statt Download
        'AddType "text/plain; charset=utf-8" .md\nAddType "text/javascript; charset=utf-8" .mjs\n')
    karten = []
    for e in bestand["programme"]:
        if e.get("status") == "verschoben" and e.get("app") and e.get("neu"):   # eigenes Lab-Projekt: alte Adresse leitet weiter, Saat und Regler in # bleiben
            d = os.path.join(ziel, e["app"]); os.makedirs(d, exist_ok=True)
            neu = "../../../" + e["neu"]
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
                f'<!doctype html><meta charset="utf-8"><title>{html.escape(e["titel"])}</title><link rel="canonical" href="{neu}">'
                f'<script>location.replace("{neu}" + location.hash)</script><meta http-equiv="refresh" content="0; url={neu}">'
                f'<a href="{neu}">{html.escape(e["titel"])} · jetzt eigenes Projekt im KI Lab · now a project of its own in the AI Lab</a>\n')
            continue
        if e.get("status") != "umgesetzt":
            continue
        aid = e["app"]; q = os.path.join(SIM, aid); d = os.path.join(ziel, aid)
        meta = json.load(open(os.path.join(q, "app.json"), encoding="utf-8"))
        shutil.copytree(q, d, ignore=SIM_NICHT, dirs_exist_ok=True)
        with zipfile.ZipFile(os.path.join(d, "quellcode.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
            for basis, name in ((q, aid), (os.path.join(SIM, "_gemeinsam"), "_gemeinsam")):
                for wurzel, ordner, dateien in os.walk(basis):
                    ordner[:] = sorted(o for o in ordner if o not in ("node_modules", ".git", "__pycache__", "_pruefung"))
                    for f in sorted(dateien):
                        if f != "quellcode.zip" and ".local." not in f:
                            zf.write(os.path.join(wurzel, f), os.path.join(name, os.path.relpath(os.path.join(wurzel, f), basis)).replace(os.sep, "/"))
            if METHODEN.get("simulationen"):                           # Methode der Sammlung (23.11.2026)
                zf.write(METHODEN["simulationen"], "METHODE.md")
                if methode_en(METHODEN["simulationen"]):
                    zf.write(methode_en(METHODEN["simulationen"]), "METHODE.en.md")
        ih = os.path.join(d, "index.html")                             # ?v= an app.js, modell.js, sim.js, sim.css … gegen den Cloudflare-Cache
        if os.path.isfile(ih):                                         # (23.11.2026: geänderte app.js kam 4 h lang nicht an); erst lesen, dann schreiben
            h_ = fuss_stempel(open(ih, encoding="utf-8").read(), stand_text([os.path.join(q, f) for f in ("index.html", "README.md", "QUELLE.md", "AGENTS.md")]),
                              stand_text([os.path.join(q, f) for f in ("modell.js", "app.js")]))   # Zeitstempel (25.11.2026)
            h_ = versionieren(h_, d)
            open(ih, "w", encoding="utf-8").write(h_)
        bild = os.path.join(q, "vorschau.png")
        if os.path.exists(bild):
            w, h = kachelbild(bild, os.path.join(ziel, "bilder", aid + ".webp"))
        else:
            w, h = titelbild(meta["titel"]["de"], os.path.join(ziel, "bilder", aid + ".webp"))
        g = gruppen.get(e.get("gruppe"), {})
        karten.append({"id": aid, "titel": meta["titel"], "autoren": f"{e['herkunft']} · R. König",
                       "kategorie": g.get("titel", {"de": e["herkunft"], "en": e["herkunft"]}), "jahr": meta.get("jahr", e.get("jahr")),
                       "datum": meta.get("datum") or f"{meta.get('jahr', e.get('jahr'))}-01-01", "vorschau": meta.get("vorschau"), "href": f"{aid}/",
                       "bild": f"bilder/{aid}.webp" + vq(os.path.join(ziel, "bilder", aid + ".webp")), "w": w, "h": h})
    de, en = SIM_TEXT["de"], SIM_TEXT["en"]
    n_alle = len(bestand["programme"])
    eigene = [e for e in bestand["programme"] if e.get("status") == "verschoben" and e.get("neu")]
    eigen_de = "".join(f' {html.escape(e["titel"])} ist inzwischen ein eigenes Projekt im KI Lab: <a href="../../{e["neu"]}">{html.escape(e["titel"])}</a>.' for e in eigene)
    eigen_en = "".join(f' {html.escape(e.get("titel_en") or e["titel"])} is now a project of its own in the AI Lab: <a href="../../{e["neu"]}">{html.escape(e.get("titel_en") or e["titel"])}</a>.' for e in eigene)
    einleitung = (f'<style>html[lang="en"] .nur-de, html[lang="de"] .nur-en {{ display: none; }} .feld select {{ max-width: 62%; text-overflow: ellipsis; }}</style>'
                  f'<section class="ueber" id="ueber"><div><h2><span class="nur-de">{html.escape(de[0])}</span><span class="nur-en">{html.escape(en[0])}</span></h2></div>'
                  f'<div><p class="nur-de">{html.escape(de[1])}</p><p class="nur-en">{html.escape(en[1])}</p>'
                  f'<p class="nur-de">{len(karten)} von {n_alle} Programmen sind hier umgesetzt.{eigen_de} {html.escape(de[2])}</p>'
                  f'<p class="nur-en">{len(karten)} of {n_alle} programs are done here.{eigen_en} {html.escape(en[2])}</p>'
                  f'<p><a href="../../archiv/raumprozesse/simulationsprogramme/"><span class="nur-de">Originale im Archiv</span><span class="nur-en">Originals in the archive</span></a>'
                  + (' · <a href="../../lab/methode/simulationen/"><span class="nur-de">Methode</span><span class="nur-en">Method</span></a>' if METHODEN.get("simulationen") else "")
                  + '</p>' + stand_zeile(SIM) + '</div></section>')
    seite(vorlage, os.path.join(ziel, "index.html"),
          FILTER.format(id="simulationen", folge="", daten=json.dumps({"projekte": karten}, ensure_ascii=False)) + "\n" + einleitung,
          "../../", "Frühe Simulationen · Entwurfsforschung", "lab", alt)
    return len(karten)



KREM = os.path.join(HIER, "kremlas")


def kremlas():
    """lab/grundrissstudie/kremlas/: KREMLAS · Dichte Packung, seit 29.11.2026 Tabs der Grundrissstudie (vorher lab/kremlas/, eigenes Lab-Projekt
    seit 23.11.2026, davor unter den Frühen Simulationen; alte Adressen über projekte.json „weiterleitungen“).
    Kopiert kremlas/ (Seiten nutzen ../simulationen/_gemeinsam/ wie der Katalog), quellcode.zip mit kremlas/ und
    simulationen/_gemeinsam/ in derselben relativen Lage, METHODE.md im Paket, ?v= gegen den Cloudflare-Cache."""
    import zipfile
    d = os.path.join(SITE, *next(p for p in json.load(open(os.path.join(HIER, "projekte.json"), encoding="utf-8"))["projekte"] if p["id"] == "kremlas")["ziel"].strip("/").split("/"))
    shutil.copytree(KREM, d, ignore=SIM_NICHT, dirs_exist_ok=True)
    open(os.path.join(d, ".htaccess"), "w", encoding="utf-8").write('AddType "text/plain; charset=utf-8" .md\nAddType "text/javascript; charset=utf-8" .mjs\n')
    with zipfile.ZipFile(os.path.join(d, "quellcode.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
        for basis, name in ((KREM, "kremlas"), (os.path.join(SIM, "_gemeinsam"), "simulationen/_gemeinsam")):
            for wurzel, ordner, dateien in os.walk(basis):
                ordner[:] = sorted(o for o in ordner if o not in ("node_modules", ".git", "__pycache__", "_pruefung"))
                for f in sorted(dateien):
                    if f != "quellcode.zip" and ".local." not in f:
                        zf.write(os.path.join(wurzel, f), (name + "/" + os.path.relpath(os.path.join(wurzel, f), basis)).replace(os.sep, "/"))
    for wurzel, _, dateien in os.walk(d):                               # alle Seiten des Projekts, auch die Tabs (palladio/ …)
        for f in dateien:
            if f.endswith(".html"):
                p_ = os.path.join(wurzel, f); quelle = os.path.join(KREM, os.path.relpath(wurzel, d))   # Zeitstempel je Seite (25.11.2026)
                t_ = fuss_stempel(open(p_, encoding="utf-8").read(), stand_text([os.path.join(quelle, x) for x in ("index.html", "README.md", "QUELLE.md", "AGENTS.md", "METHODE.md")]),
                                  stand_text(glob.glob(os.path.join(KREM, "*.js")) + glob.glob(os.path.join(quelle, "*.js"))))
                if "ef-zurueck" not in t_ and os.path.relpath(wurzel, d).split(os.sep)[0] not in ("doku", "test", "werkzeuge", "doku_quelle"):   # Rückweg-Leiste wie in allen Apps (Grundrissstudie, 30.11.2026)
                    zw = os.path.relpath(SITE, wurzel).replace(os.sep, "/") + "/"
                    leiste = rueckweg(zw, zw + "lab/methode/kremlas/", stand_leiste(stand_text([os.path.join(quelle, x) for x in ("index.html", "README.md", "QUELLE.md", "AGENTS.md", "METHODE.md")]),
                                                                              stand_text(glob.glob(os.path.join(KREM, "*.js")) + glob.glob(os.path.join(quelle, "*.js")))))
                    t_ = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + leiste, t_, count=1)
                t_ = versionieren(t_, wurzel)   # erst lesen, dann schreiben
                open(p_, "w", encoding="utf-8").write(t_)


KAT = os.path.join(HIER, "katalog")
KAT_TAGS = {"Parcel": ("Parzellen", "Parcels"), "Visibility": ("Sichtbarkeit", "Visibility"), "Street": ("Straßen", "Streets"), "Water": ("Wasser", "Water"),
            "Context": ("Kontext", "Context"), "Land Use": ("Nutzung", "Land use"), "Building": ("Gebäude", "Buildings")}
KAT_STATUS = {"umgesetzt": ("Web-App", "Web app"), "in_arbeit": ("in Arbeit", "in progress"), "naechste_runde": ("nächste Runde", "next round"),
              "nicht_umgesetzt": ("nicht umgesetzt", "not implemented"), "abgedeckt": ("abgedeckt", "covered"), "teil": ("Teil einer App", "part of an app")}


def katalog(vorlage, alt):
    """Bereich lab/parametric-planning-catalogue/ (23.11.2026): Module des Parametric Planning Catalogue (InfAR, Bauhaus-Universität Weimar)
    als Web-Apps. Je Eintrag mit Status „umgesetzt“ in katalog/bestand.json: App-Ordner, quellcode.zip (katalog/<app>/, katalog/_gemeinsam/,
    simulationen/_gemeinsam/ – die Apps nutzen den Rahmen der Frühen Simulationen über ../../simulationen/_gemeinsam/), Kachelbild aus
    <app>/vorschau.png. Die Übersicht listet darunter alle Einträge des Katalogs mit Stand (umgesetzt, nächste Runde, nicht umgesetzt + Grund)."""
    import zipfile
    B = json.load(open(os.path.join(KAT, "bestand.json"), encoding="utf-8"))
    ziel = os.path.join(SITE, "lab", "parametric-planning-catalogue")
    os.makedirs(os.path.join(ziel, "bilder"), exist_ok=True)
    shutil.copytree(os.path.join(KAT, "_gemeinsam"), os.path.join(ziel, "_gemeinsam"), ignore=shutil.ignore_patterns("test", *SIM_NICHT_MUSTER), dirs_exist_ok=True)
    open(os.path.join(ziel, ".htaccess"), "w", encoding="utf-8").write('AddType "text/plain; charset=utf-8" .md\nAddType "text/javascript; charset=utf-8" .mjs\n')
    pakete = [(os.path.join(KAT, "_gemeinsam"), "katalog/_gemeinsam"), (os.path.join(SIM, "_gemeinsam"), "simulationen/_gemeinsam")]
    def app_bauen(e):
        aid = e["app"]; q = os.path.join(KAT, aid); d = os.path.join(ziel, aid)
        meta = json.load(open(os.path.join(q, "app.json"), encoding="utf-8"))
        shutil.copytree(q, d, ignore=SIM_NICHT, dirs_exist_ok=True)
        with zipfile.ZipFile(os.path.join(d, "quellcode.zip"), "w", zipfile.ZIP_DEFLATED) as zf:
            for basis, name in [(q, f"katalog/{aid}")] + pakete:
                for wurzel, ordner, dateien in os.walk(basis):
                    ordner[:] = sorted(o for o in ordner if o not in ("node_modules", ".git", "__pycache__", "_pruefung"))
                    for f in sorted(dateien):
                        if f != "quellcode.zip" and ".local." not in f:
                            zf.write(os.path.join(wurzel, f), name + "/" + os.path.relpath(os.path.join(wurzel, f), basis).replace(os.sep, "/"))
            if METHODEN.get("parametric-planning-catalogue"):            # Methode des Bereichs (23.11.2026)
                zf.write(METHODEN["parametric-planning-catalogue"], "METHODE.md")
                if methode_en(METHODEN["parametric-planning-catalogue"]):
                    zf.write(methode_en(METHODEN["parametric-planning-catalogue"]), "METHODE.en.md")
        ih = os.path.join(d, "index.html")
        h_ = fuss_stempel(open(ih, encoding="utf-8").read(), stand_text([os.path.join(q, f) for f in ("index.html", "README.md", "QUELLE.md", "AGENTS.md")]),
                          stand_text([os.path.join(q, f) for f in ("modell.js", "app.js")] + glob.glob(os.path.join(KAT, "_gemeinsam", "*.js"))))   # Zeitstempel (25.11.2026)
        h_ = versionieren(h_, d)       # ?v= gegen den Cloudflare-Cache (erst lesen, dann schreiben)
        open(ih, "w", encoding="utf-8").write(h_)
        bild = os.path.join(q, "vorschau.png")
        if os.path.exists(bild):
            w, h = kachelbild(bild, os.path.join(ziel, "bilder", aid + ".webp"))
        else:
            w, h = titelbild(meta["titel"]["de"], os.path.join(ziel, "bilder", aid + ".webp"))
        tag = KAT_TAGS.get(e["tags"][0], (e["tags"][0], e["tags"][0]))
        return {"id": aid, "titel": meta["titel"], "autoren": "Gismo · InfAR" if "Gismo" in e["autoren"] else "DeCodingSpaces · InfAR",
                "kategorie": {"de": tag[0], "en": tag[1]}, "jahr": meta.get("jahr", 2020), "datum": meta.get("datum") or "2020-01-01",
                "vorschau": meta.get("vorschau"), "href": f"{aid}/",
                "bild": f"bilder/{aid}.webp" + vq(os.path.join(ziel, "bilder", aid + ".webp")), "w": w, "h": h}

    fertig = lambda L: [e for e in sorted(L, key=lambda e: e.get("reihenfolge", 0)) if e.get("status") == "umgesetzt" and e.get("app")]
    karten = [app_bauen(e) for e in fertig(B["eintraege"])]
    lab_karten = [app_bauen(e) for e in fertig(B.get("lab", []))]          # DeCodingSpaces Lab (23.11.2026)
    # Alle Apps – Katalog und DeCodingSpaces Lab – stehen gemeinsam im Raster oben (Wunsch Nutzer 25.11.2026); die Lab-Apps tragen die
    # Kategorie „DeCodingSpaces Lab“. Die Listen aller Einträge mit Umsetzungsstand und Begründung erscheinen nicht mehr auf der Seite
    # (sie bleiben in katalog/bestand.json); unten stehen nur die Hinweise zur Herkunft.
    K = B["katalog"]
    stil = '<style>html[lang="en"] .nur-de, html[lang="de"] .nur-en { display: none; } .feld select { max-width: 62%; text-overflow: ellipsis; }</style>'
    einleitung = (f'{stil}<section class="ueber" id="ueber"><div><h2>{html.escape(K["titel"])}</h2></div><div>'
                  f'<p class="nur-de">Der Parametric Planning Catalogue (2020) sammelt Grasshopper-Module für integrierte Planungsstrategien – Parzellierung, Sichtbarkeit, Straßennetze, Wasser, Gelände –, entwickelt bei DecodingSpaces, ECL-AA und der Professur Informatik in der Architektur und Urbanistik (InfAR) der Bauhaus-Universität Weimar. Hier laufen die Module als eigenständige Web-Apps im Browser: Verfahren, Parameter und Begriffe folgen den Grasshopper-Dateien; jede App nennt ihr Original und lässt sich als Quellcode herunterladen und weiterentwickeln.</p>'
                  f'<p class="nur-en">The Parametric Planning Catalogue (2020) collects Grasshopper modules for integrated planning strategies – parcellation, visibility, street networks, water, terrain – developed at DecodingSpaces, ECL-AA and the Chair for Informatics in Architecture and Urbanism (InfAR) at Bauhaus-Universität Weimar. Here the modules run as standalone web apps in the browser: procedures, parameters and terms follow the Grasshopper files; every app names its original and can be downloaded as source code to develop further.</p>'
                  f'<p><a href="{html.escape(K["url"])}">{zwei("Original: Parametric Planning Catalogue", "Original: Parametric Planning Catalogue")}</a> · '
                  f'<a href="{html.escape(K["repo"])}">GitHub infar-buw/parametric-planning-catalogue</a> · {zwei("Lizenz des Katalogs: MIT", "Catalogue license: MIT")}'
                  + (f' · <a href="../../lab/methode/parametric-planning-catalogue/">{zwei("Methode", "Method")}</a>' if METHODEN.get("parametric-planning-catalogue") else "")
                  + '</p>' + stand_zeile(KAT) + '</div></section>'
                  + lab_abschnitt(B))
    seite(vorlage, os.path.join(ziel, "index.html"),
          FILTER.format(id="katalog", folge='<option value="folge" data-t="reihenfolge">Reihenfolge</option>', daten=json.dumps({"projekte": karten + lab_karten}, ensure_ascii=False)) + "\n" + einleitung,
          "../../", "Parametric Planning Catalogue · Entwurfsforschung", "lab", alt)
    return len(karten) + len(lab_karten)


def lab_abschnitt(B):
    """Hinweis zur Herkunft der Apps aus dem DeCodingSpaces Lab, unten auf der Katalogseite (23.11.2026; seit 25.11.2026 ohne eigene
    Kacheln und ohne Liste der Einträge – die Apps stehen im gemeinsamen Raster oben)."""
    L = B.get("lab") or []
    if not L:
        return ""
    I = B.get("lab_info", {})
    return (f'<section class="ueber" id="dcs-lab"><div><h2>DeCodingSpaces Lab</h2></div><div>'
            f'<p class="nur-de">Das DeCodingSpaces Lab der Bauhaus-Universität Weimar (Computational Planning Group, Professur Informatik in der Architektur und Urbanistik) sammelt Forschungsprojekte, Workshops und Werkzeuge, die mit der DeCodingSpaces Toolbox für Grasshopper entstanden sind. Wo ein eigenständiges Modell darin steckt, läuft es hier als Web-App – im gleichen Rahmen wie die Module des Katalogs, mit Original, Autorinnen und Autoren und Lizenzlage in jeder App.</p>'
            f'<p class="nur-en">The DeCodingSpaces Lab of Bauhaus-Universität Weimar (Computational Planning Group, Chair for Informatics in Architecture and Urbanism) collects research projects, workshops and tools built with the DeCodingSpaces Toolbox for Grasshopper. Where they contain a model of their own, it runs here as a web app – in the same frame as the catalogue modules, with original, authors and licence situation in every app.</p>'
            f'<p><a href="{html.escape(I.get("url", "https://toolbox.decodingspaces.net/#lab"))}">{zwei("Original: DeCodingSpaces Lab", "Original: DeCodingSpaces Lab")}</a> · '
            f'{zwei("Lizenz: DeCodingSpaces Toolbox GNU GPL v3; die Lab-Seiten nennen keine eigene Lizenz – die Apps sind Neuumsetzungen ohne übernommenen Code", "Licence: DeCodingSpaces Toolbox GNU GPL v3; the Lab pages state no licence of their own – the apps are re-implementations without copied code")}</p></div></section>')


# ---------------------------------------------------------------- Podcasts (podcasts/, Wunsch Reinhard König 12.12.2026)
POD_KI = ("KI-generiertes Gespräch (Google NotebookLM) über:", "AI-generated conversation (Google NotebookLM) about:")
POD_HINWEIS = ("Die Gespräche sind mit KI erzeugt und können Fehler enthalten.", "The conversations are AI-generated and may contain errors.")
POD_EINLEITUNG = ("Gespräche über Bücher und Themen, die mich beschäftigen – von digitaler Architektur bis zu Liebe und Bindung. "
                  "Erzeugt mit Google NotebookLM aus den genannten Quellen.",
                  "Conversations about books and topics that occupy me – from digital architecture to love and attachment. "
                  "Generated with Google NotebookLM from the sources listed.")


def _zeit(s):
    s = int(s); return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def _quelle_text(q):
    hg = " (Hg.)" if q.get("hg") else ""
    rest = ", ".join(str(x) for x in (q.get("verlag"), q.get("jahr")) if x)
    return f"{q['autor']}{hg}: {q['titel']}" + (f". {rest}" if rest else "")


def _cover(fid, farbe):
    """Cover als SVG aus Themenfarbe und id (kein fremdes Bildmaterial): Bögen wie Schallwellen, aus der id gestreut."""
    import hashlib
    z = hashlib.sha1(fid.encode()).digest()
    boegen = "".join(f'<circle cx="{20 + z[k] % 60}" cy="{20 + z[k + 6] % 60}" r="{14 + z[k + 12] % 46}" fill="none" stroke="#fff" '
                     f'stroke-opacity="{.18 + (z[k] % 5) / 14:.2f}" stroke-width="{1 + z[k + 3] % 3}"/>' for k in range(6))
    return (f'<svg viewBox="0 0 100 100" aria-hidden="true"><defs><linearGradient id="g-{fid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{farbe}"/><stop offset="1" stop-color="#0b0b12"/></linearGradient></defs>'
            f'<rect width="100" height="100" fill="url(#g-{fid})"/>{boegen}</svg>')


def podcasts(vorlage, alt, pfad=None, medien=None, quelle=None, site=None):
    """Rubrik podcasts/ (Wunsch Reinhard König 12.12.2026, Entwurf docs/superpowers/specs/2026-12-12-podcasts-design.md):
    Gespräche aus Google NotebookLM als Liste wie SoundCloud (Cover, Wellenform, feste Abspielleiste), Themenfilter, Video und
    Infografiken im Dialog. Daten podcasts.json, Medien aus podcasts_medien/ (podcasts_medien.py, gitignored). Fehlt der
    Medienordner (z. B. in einem frischen Worktree), wird die Seite übersprungen – deploy.py fasst podcasts/ nicht an."""
    import podcasts_medien as pm
    pfad = pfad or os.path.join(HIER, "podcasts.json")
    medien = medien or pm.ZIEL
    quelle = quelle or pm.QUELLE
    site = site or SITE
    if not os.path.exists(os.path.join(medien, "medien.json")):
        print("podcasts/ übersprungen: erst py -3.14 podcasts_medien.py (Medienordner fehlt)")
        return 0
    D = pm.lade(pfad, quelle) if os.path.isdir(quelle) else json.load(open(pfad, encoding="utf-8"))
    M = json.load(open(os.path.join(medien, "medien.json"), encoding="utf-8"))
    themen = {t["id"]: t for t in D["themen"]}
    ziel = os.path.join(site, "podcasts"); zm = os.path.join(ziel, "medien")
    os.makedirs(zm, exist_ok=True)
    for f in D["folgen"]:
        if f["id"] not in M:
            sys.exit(f"podcasts.json {f['id']}: fehlt in medien.json – erst py -3.14 podcasts_medien.py")
        e = M[f["id"]]
        for n in [e["datei"]] + e["infografiken"] + e["png"]:
            q, z = os.path.join(medien, n), os.path.join(zm, n)
            if os.path.exists(z):                          # erneuter Bau in bestehendes site/: Hardlink ist schon dieselbe Datei
                if os.path.samefile(q, z):
                    continue
                os.remove(z)
            try:
                os.link(q, z)
            except OSError:
                shutil.copy2(q, z)
    for n in ("spieler.js", "seite.css"):
        shutil.copy(os.path.join(HIER, "podcasts", n), os.path.join(ziel, n))
    # Reihenfolge (Reinhard 12.12.2026): nach Thema in der Reihenfolge von podcasts.json – digitale Architektur oben, Beziehungsthemen unten –, im Thema neueste zuerst
    rang = {t["id"]: i for i, t in enumerate(D["themen"])}
    # Vorlesungsfolgen (Thema vorlesungen, Reinhard 14.12.2026) tragen "reihe" = Vorlesung*10 (+1 lang): neueste Vorlesung oben, je Vorlesung erst kurz, dann lang (Reinhard 15.12.2026)
    folgen = sorted(sorted(D["folgen"], key=lambda f: f["datum"], reverse=True), key=lambda f: (rang[f["thema"]], -(f.get("reihe", 0) // 10), f.get("reihe", 0) % 10))
    chips = (f'<button type="button" class="chip" data-filter="*" aria-pressed="true">{zwei("Alle", "All")} <small>{len(folgen)}</small></button>'
             + "".join(f'<button type="button" class="chip" data-filter="{html.escape(t["id"])}" aria-pressed="false" style="--farbe:{t["farbe"]}">'
                       f'<i></i>{zwei(t["name"]["de"], t["name"].get("en"))} <small>{sum(f["thema"] == t["id"] for f in folgen)}</small></button>'
                       for t in D["themen"]))
    zeilen = []
    for f in folgen:
        e, t = M[f["id"]], themen[f["thema"]]
        v = lambda n: "medien/" + n + vq(os.path.join(zm, n))
        tit, bes = f["titel"], f["beschreibung"]
        quellen = "".join(f"<li>{html.escape(_quelle_text(q))}</li>" for q in f["quellen"])
        ueber = "; ".join(html.escape(f"{q['autor']}, {q['titel']}") for q in f["quellen"])
        grafik = "".join(f'<button type="button" class="infografik mono" data-bild="{v(b)}" data-png="{v(p)}">'
                         f'<img src="{v(b)}" alt="" loading="lazy">{zwei("Infografik", "Infographic")}</button>'
                         for b, p in zip(e["infografiken"], e["png"]))
        # Korrektur (Reinhard 15.12.2026): im KI-Gespräch falsch oder undeutlich gesprochene Namen, richtig geschrieben
        kl = " · ".join(f"<i>„{html.escape(h)}“</i> → {html.escape(r)}" for h, r in f.get("korrektur", []))
        korr = (f'<p class="korrektur"><span class="nur-de"><b>Namen richtig geschrieben</b>Im Gespräch zu hören (teils falsch ausgesprochen) → richtig: {kl}</span>'
                f'<span class="nur-en"><b>Names spelled correctly</b>Heard in the conversation (partly mispronounced) → correct: {kl}</span></p>') if kl else ""
        # Link zur Vorlesung im internen Bereich (Reinhard 15.12.2026): wer den Zugang hat, kommt direkt zu den Folien
        intern = (f'<a class="intern" href="../intern/vorlesungen/{html.escape(f["vorlesung"])}/">'
                  f'{zwei("Zur Vorlesung (intern, mit Zugang)", "To the lecture (internal, login required)")}</a>') if f.get("vorlesung") else ""
        such = " ".join([tit["de"], tit.get("en", ""), bes["de"], bes.get("en", ""), ueber, t["name"]["de"], t["name"].get("en", "")]).lower()
        zeilen.append(
            f'<article class="folge" id="{html.escape(f["id"])}" data-thema="{html.escape(f["thema"])}" data-typ="{f["typ"]}" '
            f'data-src="{v(e["datei"])}" data-dauer="{e["dauer"]}" data-peaks="{json.dumps(e["peaks"])}" data-such="{html.escape(such)}" style="--farbe:{t["farbe"]}">'
            f'<div class="cover">{_cover(f["id"], t["farbe"])}<button type="button" class="spiel" aria-label="Abspielen / Play"></button></div>'
            f'<div class="koerper"><div class="kopfzeile"><div class="tt"><span class="thema mono">{zwei(t["name"]["de"], t["name"].get("en"))}</span>'
            f'<h2>{zwei(tit["de"], tit.get("en") or tit["de"])}</h2></div>'
            f'<span class="meta mono">{"Video · " if f["typ"] == "video" else ""}{f["sprache"].upper()} · {_zeit(e["dauer"])}</span></div>'
            f'<canvas class="welle" height="56" aria-label="Wellenform – klicken zum Springen"></canvas>'
            f'<p class="beschreibung">{zwei(bes["de"], bes.get("en") or bes["de"])}</p>'
            f'{korr}'
            f'<p class="ki mono">{zwei(POD_KI[0], POD_KI[1])} {ueber}</p>'
            f'<div class="aktionen mono"><time datetime="{f["datum"]}">{f["datum"]}</time>'
            f'<details class="quellen"><summary>{zwei("Quellen", "Sources")}</summary><ul>{quellen}</ul></details>'
            f'{grafik}<a href="{v(e["datei"])}" download>{zwei("Herunterladen", "Download")}</a>{intern}'
            f'<a class="anker" href="#{html.escape(f["id"])}">{zwei("Link", "Link")}</a></div></div></article>')
    main = (f'<link rel="stylesheet" href="seite.css{vq(os.path.join(ziel, "seite.css"))}">'
            f'<main id="podcasts"><section class="pod-kopf"><h1>Podcasts</h1><p>{zwei(*POD_EINLEITUNG)}</p></section>'
            f'<div class="pod-filter"><div class="chips">{chips}</div><label class="suche"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6">'
            f'<circle cx="8.5" cy="8.5" r="6"/><path d="m13 13 5 5"/></svg><input id="pod-suche" type="search" data-tp="suche" placeholder="Suche" aria-label="Suche"></label></div>'
            f'<div class="pod-liste">{"".join(zeilen)}<p class="leer" hidden>{zwei("Nichts gefunden.", "Nothing found.")}</p></div>'
            f'<p class="pod-hinweis mono">{zwei(*POD_HINWEIS)}</p></main>'
            '<div id="spieler" class="spieler" hidden><button type="button" class="zurueck" aria-label="Vorige Folge"></button>'
            '<button type="button" class="start" aria-label="Abspielen"></button><button type="button" class="vor" aria-label="Nächste Folge"></button>'
            '<a class="titel" href="#"></a><span class="zeit mono">0:00</span><input class="lauf" type="range" min="0" max="1000" value="0" aria-label="Position">'
            '<span class="gesamt mono">0:00</span><button type="button" class="tempo mono" aria-label="Tempo">1×</button></div>'
            '<dialog id="pod-dialog"><button type="button" class="schliessen" aria-label="Schließen">×</button><div class="inhalt"></div></dialog>'
            f'<script src="spieler.js{vq(os.path.join(ziel, "spieler.js"))}" defer></script>')
    seite(vorlage, os.path.join(ziel, "index.html"), main, "../", "Podcasts · Entwurfsforschung", "podcasts", alt)
    return len(folgen)


if __name__ == "__main__":
    a = sys.argv
    bauen(a[a.index("--alt") + 1] if "--alt" in a else "/")
