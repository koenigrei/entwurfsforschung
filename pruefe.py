"""Prüft den Bau in site/ (Aufruf: python pruefe.py). Exit 1 bei Befunden.

- Startseite vorhanden, Daten aller Projekte eingesetzt, keine externen Schriften (Google Fonts) und keine Platzhalter
- Dunkel ist Voreinstellung (Papier schwarz ohne data-theme), Umschalter vorhanden
- je Projekt: Kachelbild, Zielordner mit index.html und Startdatei, alle Dateien und Ordner aus projekte.json
- Frühe Simulationen (simulationen/bestand.json): je App mit Status „umgesetzt“ index.html, modell.js, README, AGENTS, QUELLE, LICENSE,
  quellcode.zip (App + _gemeinsam), Pflichtlinks und Hinweise im <head>, Archivlink gültig, modell.js ohne DOM, Tests grün (node --test)
- Parametric Planning Catalogue (katalog/bestand.json, 23.11.2026): dieselben Pflichten je App, Link zum Katalogeintrag statt Archivlink,
  quellcode.zip mit katalog/<app>/, katalog/_gemeinsam/ und simulationen/_gemeinsam/, Begründung für jedes nicht umgesetzte Modul
  (nur in bestand.json); Übersicht seit 25.11.2026: alle Apps als Kacheln oben, keine Berichte, Hinweise zur Herkunft unten
- Wissensbasis (25.11.2026): Seite DE/EN, KI-Lab_Wissensbasis.zip vollständig und ohne private Angaben, Einzeldateien, eine Kachel „anfang“
- Methodenseiten englisch (30.11.2026): mit METHODE.en.md englischer Text in der englischen Ansicht, Rohtext-Link, Kopie im Paket;
  Projekte ohne METHODE.en.md nur als Hinweis (kein Abbruch, die Dateien kommen nach und nach)
- Projektlink und geteilte Ordner (30.11.2026): Methodenseite verlinkt ziel + start; <ziel>/index.html gehört dem Projekt mit Kachel
"""
import json, os, re, subprocess, sys, zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HIER, "site")


def pruefe(site=SITE, projekte=None):
    P = projekte or json.load(open(os.path.join(HIER, "projekte.json"), encoding="utf-8"))["projekte"]
    b = []
    idx = os.path.join(site, "index.html")
    if not os.path.exists(idx):
        return ["index.html fehlt"]
    h = open(idx, encoding="utf-8").read()
    if "fonts.googleapis" in h or "fonts.gstatic" in h:
        b.append("externe Schrift (Google Fonts) in index.html")
    if "{{" in h:
        b.append("Platzhalter {{…}} in index.html")
    if not re.search(r":root\s*\{[^}]*--paper:\s*#000(000)?\b", h):
        b.append("Dunkel ist nicht Voreinstellung (:root --paper #000)")
    if 'id="theme"' not in h:
        b.append("Umschalter Hell/Dunkel fehlt")
    for f in re.findall(r"url\((?:'|\")?(schrift/[^)'\"]+)", h):
        if not os.path.exists(os.path.join(site, f)):
            b.append(f"Schrift fehlt: {f}")
    for p in P:
        if p.get("ohne_kachel"):                                       # Seite ohne Kachel im Lab (Design Explorations, 25.11.2026): darf nicht auf der Startseite stehen
            if f'"id": "{p["id"]}"' in h:
                b.append(f"{p['id']}: ohne_kachel, steht aber in den Daten der Startseite")
        elif f'"{p["id"]}"' not in h:
            b.append(f"{p['id']}: nicht in den Daten der Startseite")
        if not p.get("ohne_kachel") and not os.path.exists(os.path.join(site, "bilder", p["id"] + ".webp")):
            b.append(f"{p['id']}: Kachelbild fehlt")
        z = os.path.join(site, p["ziel"])
        b += pruefe_methode(site, p, z)
        if p.get("nur_kachel"):                                        # Inhalt pflegt ein anderes Werkzeug (Design Explorer: sync.py)
            if os.path.exists(z):
                b.append(f"{p['id']}: nur_kachel, {p['ziel']} darf nicht in site/ stehen (Deploy würde den Ordner auf dem Server ersetzen)")
            continue
        for f in ["index.html", p["start"], *p.get("dateien", {})]:
            if not os.path.exists(os.path.join(z, f)):
                b.append(f"{p['id']}: {p['ziel']}{f} fehlt")
        if p.get("lernbereich"):                                       # Lernbereich als eigene Seite: DE, EN, Bilder und mindestens eine App daneben
            for f in ("en.html",) if p.get("doku") else ("en.html", "img"):   # mit „doku“ liegen Seiten und Bilder auf lab/doku/ (27.11.2026)
                if not os.path.exists(os.path.join(z, f)):
                    b.append(f"{p['id']}: Lernbereich ohne {p['ziel']}{f}")
            if p.get("doku"):
                pid = p["doku"].split("#", 1)[1]
                for f in ("index.html", "en.html"):
                    d = os.path.join(site, "lab", "doku", f)
                    if not os.path.exists(d) or f'"id": "{pid}"' not in open(d, encoding="utf-8").read():
                        b.append(f"{p['id']}: lab/doku/{f} ohne Eintrag {pid}")
                    if "lab/doku/" not in open(os.path.join(z, f), encoding="utf-8").read():
                        b.append(f"{p['id']}: {p['ziel']}{f} leitet nicht nach lab/doku/ weiter")
            if not p.get("app_woanders") and not [f for f in os.listdir(z) if f.endswith(".html") and f not in ("index.html", "en.html")]:
                b.append(f"{p['id']}: Lernbereich ohne App-Datei neben index.html")
        for o in p.get("ordner", {}):
            if not os.path.isdir(os.path.join(z, o)) or not os.listdir(os.path.join(z, o)):
                b.append(f"{p['id']}: Ordner {p['ziel']}{o}/ fehlt oder leer")
    for e in json.load(open(os.path.join(HIER, "archiv.json"), encoding="utf-8"))["eintraege"]:   # Archiv (21.11.2026)
        d = os.path.join(site, "archiv", e["id"])
        if not os.path.exists(os.path.join(d, "index.html")):
            b.append(f"archiv/{e['id']}/index.html fehlt"); continue
        t = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        if "et_pb_" in t or "mso-" in t or re.search(r"\\?\s*<a[^>]*>Entwurfsforschung", t):
            b.append(f"archiv/{e['id']}: Reste der alten Seite (Shortcodes, Office, Brotkrumen)")
        for src in re.findall(r'(?:src|href)="(medien/[^"]+)"', t):
            if not os.path.exists(os.path.join(d, src)):
                b.append(f"archiv/{e['id']}: {src} fehlt")
        if "<iframe" in t:
            b.append(f"archiv/{e['id']}: eingebetteter fremder Inhalt (iframe)")
    b += pruefe_archivlinks(site)
    a = os.path.join(site, "archiv", "index.html")
    if not os.path.exists(a):
        b.append("archiv/index.html fehlt")
    elif open(a, encoding="utf-8").read().count('"href"') < 10:
        b.append("archiv/index.html: weniger als 10 Kacheln")
    if not os.path.exists(os.path.join(site, "impressum", "index.html")):
        b.append("impressum/index.html fehlt")
    pp = os.path.join(site, "publikationen", "index.html")             # Sammelseite Publikationen (Wunsch Reinhard 5.12.2026)
    if not os.path.exists(pp):
        b.append("publikationen/index.html fehlt")
    else:
        ph = open(pp, encoding="utf-8").read()
        for e in json.load(open(os.path.join(HIER, "publikationen.json"), encoding="utf-8"))["publikationen"]:
            if f'"{e["id"]}"' not in ph:
                b.append(f"publikationen/: Kachel {e['id']} fehlt")
            if e.get("doi"):                                             # seit 7.12.2026: Kachel → Erklärseite, DOI im Band von Erklärseite und Artikel
                orte = ([os.path.join(site, "publikationen", e["id"], f) for f in ("index.html", "artikel.html")] if e.get("html") else [pp])
                for o in orte:
                    if not os.path.exists(o) or f'"https://doi.org/{e["doi"]}"' not in open(o, encoding="utf-8").read():
                        b.append(f"publikationen/: DOI {e['doi']} fehlt in {os.path.relpath(o, site)}")
            elif not e.get("angekuendigt"):                              # angekündigte Papiere bekommen die DOI später (Reinhard 8.12.2026)
                b.append(f"publikationen/{e['id']}: veröffentlicht, aber ohne DOI (sonst \"angekuendigt\": true setzen)")
            if not os.path.exists(os.path.join(site, "bilder", f"pub_{e['id']}.webp")):
                b.append(f"publikationen/: Kachelbild {e['id']} fehlt")
    if 'href="publikationen/"' not in h and 'href="./publikationen/"' not in h:
        b.append("index.html: Navigation ohne Publikationen")
    for f in ("index.html", os.path.join("archiv", "index.html"), os.path.join("publikationen", "index.html")):
        if os.path.exists(os.path.join(site, f)) and open(os.path.join(site, f), encoding="utf-8").read().count("const DATA") != 1:
            b.append(f"{f}: DATA nicht genau einmal deklariert")
    for wurzel, _, dateien in os.walk(site):                          # keine Inhalte fremder Server (Datenschutz, 21.11.2026)
        for f in dateien:
            if f.endswith(".html"):
                t = open(os.path.join(wurzel, f), encoding="utf-8", errors="replace").read()
                # Lernbereich-Seiten (Vorlage des KI Lernlabors) enthalten Code für Videos und eingebettete Demo-Apps; er bleibt
                # stumm, solange die Daten weder Video (provider) noch eingebettete App (app_of/"app": {) enthalten (23.11.2026)
                lb = "LERNLABOR_EINZELN" in t or (('class="brand"' in t or 'class="top ef-kopf"' in t) and "const DATA" in t)   # ef-kopf: Kopf der Website (kopf.py, 27.11.2026)
                stumm = lb and '"provider":' not in t and '"app": {"src"' not in t
                for host in ("fonts.googleapis", "fonts.gstatic", "cdnjs.cloudflare", "cdn.jsdelivr", "<iframe"):
                    if host in t and not (host == "<iframe" and stumm):
                        b.append(f"{os.path.relpath(os.path.join(wurzel, f), site)}: {host}")
    b += pruefe_bki(site)
    b += pruefe_simulationen(site)
    b += pruefe_katalog(site)
    b += pruefe_wissensbasis(site, P)
    b += pruefe_doku_links(site)
    b += pruefe_geteilte_ordner(site, P)
    b += pruefe_podcasts(site)
    imp = os.path.join(site, "impressum", "index.html")
    if os.path.exists(imp):
        t = open(imp, encoding="utf-8").read()
        if "koenig@entwurfsforschung.de" in t:
            b.append("impressum: E-Mail-Adresse steht im Klartext (Spamschutz)")
        for muss in ("Windischenstr. 20", "99423 Weimar", "§ 18 Abs. 2 MStV", "Datenschutz"):
            if muss not in t:
                b.append(f"impressum: „{muss}“ fehlt")
    return b


def pruefe_doku_links(site=SITE):
    """lab/doku/: Markdown-Links nur mit voller Adresse (page.html setzt relative nicht, 28.11.2026); eigene Ziele müssen im Bau liegen."""
    b = []
    for f in ("index.html", "en.html"):
        p = os.path.join(site, "lab", "doku", f)
        if not os.path.isfile(p):
            continue
        t = open(p, encoding="utf-8").read()
        i = t.find("const DATA = ")                                      # nur die Daten, nicht das Skript der Seite (enthält selbst „](“)
        if i < 0:
            continue
        t = json.dumps(json.JSONDecoder().raw_decode(t, i + len("const DATA = "))[0], ensure_ascii=False)
        for ziel in sorted(set(re.findall(r"\]\(([^)\s]+)\)", t))):
            if not re.match(r"^(?:[a-z][a-z0-9+.-]*:|#)", ziel, re.I):
                b.append(f"lab/doku/{f}: relativer Markdown-Link {ziel} (erscheint als Text)")
            elif ziel.startswith("https://entwurfsforschung.de/lab/") and not ziel.startswith("https://entwurfsforschung.de/lab/design-explorer"):
                z = os.path.join(site, re.split(r"[?#]", ziel[len("https://entwurfsforschung.de/"):])[0])
                if not (os.path.isfile(z) or os.path.isfile(os.path.join(z, "index.html"))):
                    b.append(f"lab/doku/{f}: Link {ziel} führt ins Leere")
    return b


def pruefe_wissensbasis(site, P):
    """Wissensbasis lab/wissensbasis/ (Nutzer 25.11.2026): höchstens eine Kachel mit „anfang“ (steht in allen Sortierungen vorn); Seite
    deutsch und englisch mit Link auf Paket und Methode; KI-Lab_Wissensbasis.zip vollständig (Startdateien, Methodenkatalog, METHODE.md
    aller Projekte, Skills mit name/description, Rezepte, Lizenz und Namensnennung) und frei von privaten Angaben; alle lokalen Links da."""
    sys.path.insert(0, HIER)
    from wissensbasis.paket import privat_befunde, WURZEL, ZIP, ATTRIBUTION
    b = []
    anfang = [p["id"] for p in P if p.get("anfang")]
    if len(anfang) > 1:
        b.append(f"projekte.json: mehr als eine Kachel mit „anfang“ ({', '.join(anfang)})")
    p = next((p for p in P if p["id"] == "wissensbasis"), None)
    if not p:
        return b
    d = os.path.join(site, p["ziel"])
    idx = os.path.join(d, "index.html")
    if not os.path.isfile(idx):
        return b + ["wissensbasis: index.html fehlt"]
    h = open(idx, encoding="utf-8").read()
    for muss, was in (('class="nur-de"', "deutsche Fassung"), ('class="nur-en"', "englische Fassung"), (f'href="{ZIP}', "Link auf das Paket"),
                      ("lab/methode/wissensbasis/", "Link auf die Methode"), ('href="../methode/"', "Link auf die Methodenübersicht"), ("<pre>", "Prompts")):
        if muss not in h:
            b.append(f"wissensbasis/index.html: {was} fehlt")
    if "{{" in h:
        b.append("wissensbasis/index.html: Platzhalter {{…}}")
    for ziel in re.findall(r'href="([^"]+)"', h):                       # lokale Links: Einzeldateien, Projekte, Methoden
        if re.match(r"^(?:[a-z]+:|#|\$\{)", ziel):                         # fremde Adressen, mailto:, Anker, Vorlagen-JS
            continue
        ziel = re.split(r"[?#]", ziel)[0]
        if ziel.rstrip("/").endswith("intern"):                          # geschützter Bereich liegt nur auf dem Server (Fußzeile, 30.11.2026)
            continue
        z = os.path.normpath(os.path.join(d, ziel))
        if not (os.path.isfile(z) or os.path.isfile(os.path.join(z, "index.html"))) and not any(ziel.startswith(f"../../{q['ziel']}") for q in P if q.get("nur_kachel")):
            b.append(f"wissensbasis/index.html: Link {ziel} führt ins Leere")
    zp = os.path.join(d, ZIP)
    if not os.path.isfile(zp):
        return b + [f"wissensbasis: {ZIP} fehlt"]
    with zipfile.ZipFile(zp) as zf:
        namen = [n for n in zf.namelist() if not n.endswith("/")]
        inhalt = {n[len(WURZEL) + 1:]: zf.read(n).decode("utf-8") for n in namen if not n.endswith(".woff2")}
        schriften = [n for n in namen if n.endswith(".woff2")]                  # Schriften der Zenodo-Vorlage, nur im ZIP (8.12.2026)
    muss = ["AGENTS.md", "CLAUDE.md", "LIESMICH.md", "PROJEKTE.md", "methoden/README.md", "methoden/VORLAGE_METHODE.md",
            "rezepte/simulationen/REZEPT.md", "rezepte/katalog/REZEPT.md", ".claude/skills/generative-studie/SKILL.md"]
    muss += [f"working-paper/{n}" for n in (                                  # Arbeitspapiere: Handbuch von Lab Projects (8.12.2026 abends)
        "README.md", "ONBOARDING.md", "process/README.md", "process/TEMPLATES_ANALYSIS.md", "process/brief_concept_review.md", "process/brief_explainer.md",
        "template/concept/CONCEPT.md", "template/article/article.template.md", "tools/fill.py", "tools/check_numbers.py", "tools/number.py",
        "tools/new_project.py", "tools/config.json", "tools/zenodo-template/build.py", "tools/zenodo-template/LICENSES/OFL_Geist.txt")]
    muss += [f".claude/skills/working-paper-{s}/SKILL.md" for s in ("concept", "analysis", "writing", "publishing", "explaining")]
    muss += [".claude/skills/lab-project-create/SKILL.md", ".claude/skills/lab-project-continue/SKILL.md"]
    if any(n.startswith(("arbeitspapier/", "working-paper/docs/")) or "/marken/" in n for n in inhalt):
        b.append(f"wissensbasis: {ZIP} enthält alte Arbeitspapier-Dateien, den Probelauf oder Wortmarken")
    if len(schriften) < 10:
        b.append(f"wissensbasis: {ZIP} ohne Schriften der Zenodo-Vorlage")
    muss += [f"methoden/projekte/{q['id']}/METHODE.md" for q in P if q.get("methode")]
    muss += [f"methoden/projekte/{q['id']}/METHODE.en.md" for q in P if q.get("methode")                # englische Fassungen (30.11.2026)
             and os.path.isfile(os.path.join(site, "lab", "methode", q["id"], "METHODE.en.md"))]
    for f in muss:
        if f not in inhalt:
            b.append(f"wissensbasis: {ZIP} ohne {f}")
    for n, t in inhalt.items():
        b += [f"wissensbasis: {x}" for x in privat_befunde(n, t)]
        if n.endswith("SKILL.md") and not re.match(r"---\nname: \S+\ndescription: .+\n---\n", t):
            b.append(f"wissensbasis: {n} ohne Kopf mit name und description")
        if not os.path.isfile(os.path.join(d, "dateien", *n.replace(".claude/skills/", "skills/").split("/"))):
            b.append(f"wissensbasis: Einzeldatei zu {n} fehlt")
    L = inhalt.get("LIESMICH.md", "")
    if "CC BY 4.0" not in L or ATTRIBUTION not in L:
        b.append("wissensbasis: LIESMICH.md ohne CC BY 4.0 oder Namensnennung")
    if "@AGENTS.md" not in inhalt.get("CLAUDE.md", ""):
        b.append("wissensbasis: CLAUDE.md bindet AGENTS.md nicht ein")
    return b


ALT_LINK = re.compile(r"""(?i)^(?:(?:https?:)?//(?:www\.)?entwurfsforschung\.de)?/(?:alt(?:/|$)|indexC\.htm|Diss(?:/|$)|wp-|\?p=|\?page_id=)""")
NEU_PFAD = re.compile(r"(?i)^/(?:archiv|lab|impressum|neu|schrift|bilder|vendor)(?:/|$)|^/?$")


def pruefe_bki(site):
    """Lizenzierte BKI-Kostenkennwerte nie veröffentlichen (Reinhard 23.11.2026): kein Paket mit kosten_kennwerte.json und keine
    systeme.json, in der die BKI-abgeleiteten Bauweisen (holzrahmen, bsp) noch Kosten tragen."""
    b = []
    for wurzel, _, dateien in os.walk(os.path.join(site, "lab")):
        for f in dateien:
            if not f.lower().endswith(".zip"):
                continue
            pfad = os.path.join(wurzel, f); rel = os.path.relpath(pfad, site)
            try:
                with zipfile.ZipFile(pfad) as zf:
                    for n in zf.namelist():
                        name = n.rsplit("/", 1)[-1]
                        if name == "kosten_kennwerte.json":
                            b.append(f"{rel}: enthält {n} (BKI)")
                        elif name == "systeme.json":
                            d = json.loads(zf.read(n).decode("utf-8"))
                            S = d.get("systeme", d) if isinstance(d, dict) else d
                            for k, s in (S.items() if isinstance(S, dict) else ((x.get("id"), x) for x in S)):
                                if k in ("holzrahmen", "bsp") and isinstance(s, dict) and s.get("kosten") is not None:
                                    b.append(f"{rel}: {n} – Bauweise {k} mit BKI-abgeleiteten Kosten")
            except zipfile.BadZipFile:
                b.append(f"{rel}: kein gültiges ZIP")
    return b


def pruefe_methode(site, p, z):
    """Jedes Projekt hat eine Methodenbeschreibung (Nutzer 23.11.2026): Seite lab/methode/<id>/ mit Rohdatei METHODE.md, Link in den
    App-Seiten (Rückweg-Leiste) bzw. auf der Übersicht, METHODE.md in jedem Quellcode-Paket des Projektordners."""
    b, pid = [], p.get("methode_von") or p["id"]                      # methode_von: verlinkt die Methodenseite eines anderen Projekts (25.11.2026)
    if not p.get("methode") and not p.get("methode_von"):
        return [f"{pid}: keine Methodenbeschreibung (projekte.json „methode“)"]
    d = os.path.join(site, "lab", "methode", pid)
    for f in ("index.html", "METHODE.md"):
        if not os.path.isfile(os.path.join(d, f)):
            b.append(f"{pid}: lab/methode/{pid}/{f} fehlt")
    if os.path.isfile(os.path.join(d, "index.html")) and "<h2>" not in open(os.path.join(d, "index.html"), encoding="utf-8").read():
        b.append(f"{pid}: Methodenseite ohne Abschnitte (Markdown nicht umgesetzt?)")
    if p.get("methode") and os.path.isfile(os.path.join(d, "index.html")):
        h = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        href = "../../../" + projekt_href(p)                           # Projektlink mit Startdatei (Kleinstädte, Befund 8 vom 30.11.2026)
        if f'href="{href}"' not in h:
            b.append(f"{pid}: Methodenseite verlinkt das Projekt nicht als {href}")
        if os.path.isfile(os.path.join(d, "METHODE.en.md")):            # englische Fassung (30.11.2026)
            for muss, was in (('<div class="nur-en" lang="en">', "englischer Text"), ('href="METHODE.en.md"', "Rohtext-Link METHODE.en.md")):
                if muss not in h:
                    b.append(f"{pid}: Methodenseite mit METHODE.en.md, aber ohne {was}")
            if "(in German)" in h:
                b.append(f"{pid}: Methodenseite mit METHODE.en.md sagt noch „(in German)“")
    if p.get("nur_kachel") or not os.path.isdir(z):
        return b
    if p.get("weiterleitungen") and not p.get("dateien") and not p.get("ordner"):   # nur alte Adressen, Inhalt anderswo (Zweispänner → Grundrissstudie, 30.11.2026)
        return b
    seiten = [f for f in os.listdir(z) if f.endswith(".html")]
    if p.get("doku") and not p["doku"].split("#")[0].strip("/"):         # Dokumentation im Ordner der App auf lab/doku/ (27.11.2026): dort die Leiste
        if f'"methode": "../methode/{pid}/"' not in open(os.path.join(site, "lab", "doku", "index.html"), encoding="utf-8").read():
            b.append(f"{pid}: lab/doku/ verlinkt die Methode von {p['id']} nicht")
    elif seiten and not any(f"lab/methode/{pid}/" in open(os.path.join(z, f), encoding="utf-8").read() for f in seiten):
        b.append(f"{pid}: keine Seite in {p['ziel']} verlinkt die Methode")
    for f in os.listdir(z):
        if f.lower().endswith(".zip") and "quellcode" in f.lower():
            with zipfile.ZipFile(os.path.join(z, f)) as zf:
                if not any(n.rsplit("/", 1)[-1] == "METHODE.md" for n in zf.namelist()):
                    b.append(f"{pid}: {p['ziel']}{f} ohne METHODE.md")
    return b


def projekt_href(p):
    """Adresse eines Projekts relativ zur Wurzel wie bauen.projekt_href: ziel und die Startdatei, wenn sie nicht index.html ist."""
    return p["ziel"] + (p["start"] if p.get("start", "index.html") != "index.html" else "")


def methode_en_fehlt(site=SITE, projekte=None):
    """→ ids der Projekte mit Methodenseite, aber ohne METHODE.en.md (30.11.2026). Nur ein Hinweis, kein Befund."""
    P = projekte or json.load(open(os.path.join(HIER, "projekte.json"), encoding="utf-8"))["projekte"]
    return [p["id"] for p in P if p.get("methode") and not os.path.isfile(os.path.join(site, "lab", "methode", p["id"], "METHODE.en.md"))]


def pruefe_geteilte_ordner(site, P):
    """Teilen sich Projekte einen Ordner (Siedlungsanalyse: Bergdörfer und Kleinstädte), leitet <ziel>/index.html zur Startdatei des
    Projekts mit Kachel, nicht zu der eines Tabs ohne Kachel (30.11.2026)."""
    b, ordner = [], {}
    for p in P:
        ordner.setdefault(p["ziel"], []).append(p)
    for ziel, L in ordner.items():
        haupt = [p for p in L if not p.get("ohne_kachel")]
        if len(L) < 2 or len(haupt) != 1 or haupt[0].get("start", "index.html") == "index.html":
            continue
        idx = os.path.join(site, ziel, "index.html")
        if not os.path.isfile(idx):
            b.append(f"{ziel}index.html fehlt"); continue
        if f'url={haupt[0]["start"]}"' not in open(idx, encoding="utf-8").read():
            b.append(f"{ziel}index.html leitet nicht zu {haupt[0]['start']} ({haupt[0]['id']}) weiter")
    return b


def pruefe_archivlinks(site=SITE):
    """Archiv (21.11.2026): kein Link in site/archiv/ zeigt auf die alte Website (/alt/…, /indexC.htm, /Diss, WordPress-Adressen) –
    außer den Adressen in archiv_offen.json (NetLogo/VBA, werden als Web-Apps umgehängt). Unterseiten: verlinkte Medien vorhanden."""
    b, offen = [], set()
    pfad = os.path.join(HIER, "archiv_offen.json")
    if os.path.exists(pfad):
        offen = {l["alt"].lower().replace("://www.", "://") for l in json.load(open(pfad, encoding="utf-8")).get("links", [])}
    wurzel_a = os.path.join(site, "archiv")
    for wurzel, _, dateien in os.walk(wurzel_a):
        if "index.html" not in dateien:
            continue
        rel = os.path.relpath(os.path.join(wurzel, "index.html"), site).replace(os.sep, "/")
        t = open(os.path.join(wurzel, "index.html"), encoding="utf-8").read()
        for ziel in re.findall(r'(?:href|src)="([^"]+)"', t):
            z = ziel.replace("&amp;", "&")
            m = re.match(r"(?i)^(?:https?:)?//(?:www\.)?entwurfsforschung\.de(/[^#]*)?", z)
            if m or ALT_LINK.match(z):
                pfad_ = (m.group(1) or "/") if m else z
                if z.split("#")[0].lower().replace("://www.", "://") in offen:
                    continue
                if m and NEU_PFAD.match(pfad_) and not ALT_LINK.match(pfad_):
                    continue
                if not m and not ALT_LINK.match(z):
                    continue
                b.append(f"{rel}: Link auf die alte Website {ziel}")
            elif "medien/" in z and "://" not in z and not os.path.exists(os.path.normpath(os.path.join(wurzel, z.split("#")[0]))):
                b.append(f"{rel}: {z} fehlt")
    return b


SIM_PFLICHT =["index.html", "modell.js", "app.js", "app.json", "README.md", "AGENTS.md", "QUELLE.md", "LICENSE.md", "quellcode.zip"]
SIM_STATUS = {"umgesetzt", "in_arbeit", "geplant", "aufgenommen", "nur_beschreibung", "nur_bilder", "zurueckgestellt", "verschoben"}   # verschoben: eigenes Lab-Projekt mit Feld „neu“ (KREMLAS, 23.11.2026)


def pruefe_simulationen(site=SITE, tests=True):
    """Bereich lab/simulationen/ (21.11.2026)."""
    b, quelle = [], os.path.join(HIER, "simulationen")
    try:
        B = json.load(open(os.path.join(quelle, "bestand.json"), encoding="utf-8"))
    except Exception as e:
        return [f"simulationen/bestand.json: {e}"]
    ids = [e.get("id") for e in B["programme"]]
    if len(ids) != len(set(ids)):
        b.append("bestand.json: doppelte id")
    gruppen = {g["id"] for g in B.get("gruppen", [])}
    for e in B["programme"]:
        for k in ("id", "titel", "herkunft", "beschreibung", "umfang", "gruppe", "status", "archiv", "alt_seite"):
            if not e.get(k):
                b.append(f"bestand.json {e.get('id')}: Feld {k} fehlt")
        if e.get("status") not in SIM_STATUS:
            b.append(f"bestand.json {e.get('id')}: unbekannter Status {e.get('status')}")
        if e.get("gruppe") not in gruppen:
            b.append(f"bestand.json {e.get('id')}: unbekannte Gruppe {e.get('gruppe')}")
        if e.get("quellpfad") and not e["quellpfad"].startswith("extern:") and not os.path.exists(os.path.join(HIER, e["quellpfad"])):
            b.append(f"bestand.json {e['id']}: Quelle {e['quellpfad']} fehlt")
        if not os.path.exists(os.path.join(site, "archiv", e.get("archiv", "x"), "index.html")):
            b.append(f"bestand.json {e['id']}: Archivseite archiv/{e.get('archiv')} fehlt")
    fertig = [e for e in B["programme"] if e.get("status") == "umgesetzt"]
    uebersicht = os.path.join(site, "lab", "simulationen", "index.html")
    if not os.path.exists(uebersicht):
        return b + ["lab/simulationen/index.html fehlt"]
    u = open(uebersicht, encoding="utf-8").read()
    if u.count("const DATA") != 1 or u.count('"href"') != len(fertig):
        b.append(f"lab/simulationen/index.html: {u.count(chr(34) + 'href' + chr(34))} Kacheln statt {len(fertig)}")
    for f in ("sim.js", "sim.css", "zufall.js"):
        if not os.path.exists(os.path.join(site, "lab", "simulationen", "_gemeinsam", f)):
            b.append(f"lab/simulationen/_gemeinsam/{f} fehlt")
    for e in fertig:
        aid = e.get("app") or e["id"]; d = os.path.join(site, "lab", "simulationen", aid); q = os.path.join(quelle, aid)
        for f in SIM_PFLICHT:
            if not os.path.exists(os.path.join(d, f)):
                b.append(f"simulationen/{aid}: {f} fehlt")
        if not os.path.exists(os.path.join(site, "lab", "simulationen", "bilder", aid + ".webp")):
            b.append(f"simulationen/{aid}: Kachelbild fehlt")
        if not (os.path.isdir(os.path.join(q, "test")) and any(f.endswith(".test.mjs") for f in os.listdir(os.path.join(q, "test")))):
            b.append(f"simulationen/{aid}: keine Tests test/*.test.mjs")
        if os.path.exists(os.path.join(d, "index.html")):
            t = open(os.path.join(d, "index.html"), encoding="utf-8").read()
            for muss, was in (('rel="help" href="AGENTS.md"', "<link rel=help>"), ('name="source" content="quellcode.zip"', "<meta name=source>"),
                              ('href="quellcode.zip', "Link quellcode.zip"), ('href="AGENTS.md"', "Link AGENTS.md"), ("Weiterentwickeln", "„Quellcode · Weiterentwickeln“"),   # quellcode.zip auch mit ?v= (23.11.2026)
                              ("Prof. Dr. Reinhard König", "Namensnennung"), ("../_gemeinsam/sim.js", "gemeinsamer Rahmen")):
                if muss not in t:
                    b.append(f"simulationen/{aid}/index.html: {was} fehlt")
            for a in re.findall(r'href="\.\./\.\./\.\./(archiv/[^"#]*)"', t):
                if not os.path.exists(os.path.join(site, a, "index.html")):
                    b.append(f"simulationen/{aid}/index.html: Archivlink {a} führt ins Leere")
            if "{{" in t or "TODO" in t:
                b.append(f"simulationen/{aid}/index.html: Platzhalter oder TODO")
        if os.path.exists(os.path.join(d, "modell.js")):
            m = re.sub(r"/\*.*?\*/|//[^\n]*", "", open(os.path.join(d, "modell.js"), encoding="utf-8").read(), flags=re.S)
            for wort in ("document.", "window.", "Math.random", "getContext"):
                if wort in m:
                    b.append(f"simulationen/{aid}/modell.js: {wort} (Modell muss ohne DOM und mit fester Saat laufen)")
        for f in ("QUELLE.md", "LICENSE.md", "AGENTS.md", "README.md"):
            p = os.path.join(d, f)
            if os.path.exists(p):
                t = open(p, encoding="utf-8").read()
                if "TODO" in t or "{{" in t:
                    b.append(f"simulationen/{aid}/{f}: Platzhalter oder TODO")
                if f == "LICENSE.md" and ("CC BY 4.0" not in t or "in Zusammenarbeit mit Claude von Anthropic" not in t):
                    b.append(f"simulationen/{aid}/LICENSE.md: CC BY 4.0 oder Namensnennung fehlt")
                if f == "QUELLE.md" and "../../../archiv/" not in t:
                    b.append(f"simulationen/{aid}/QUELLE.md: Link auf die Archivseite fehlt")
        z = os.path.join(d, "quellcode.zip")
        if os.path.exists(z):
            n = set(zipfile.ZipFile(z).namelist())
            for f in [f"{aid}/{x}" for x in SIM_PFLICHT if x != "quellcode.zip"] + ["_gemeinsam/sim.js", "_gemeinsam/zufall.js", "_gemeinsam/sim.css"]:
                if f not in n:
                    b.append(f"simulationen/{aid}/quellcode.zip: {f} fehlt")
            if not any(x.startswith(f"{aid}/test/") for x in n):
                b.append(f"simulationen/{aid}/quellcode.zip: Tests fehlen")
        if tests:
            try:
                r = subprocess.run(["node", "--test"], cwd=q, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
                if r.returncode:
                    b.append(f"simulationen/{aid}: Tests rot – " + " | ".join(z for z in r.stdout.splitlines() if z.startswith("✖"))[:300])
            except FileNotFoundError:
                b.append("node fehlt – Tests der Simulationen nicht ausführbar")
            except subprocess.TimeoutExpired:
                b.append(f"simulationen/{aid}: Tests brauchen länger als 10 min")
    return b


KAT_STATUS = {"umgesetzt", "in_arbeit", "naechste_runde", "nicht_umgesetzt", "abgedeckt", "teil"}
KAT_URL = {"eintraege": "https://infar-buw.github.io/parametric-planning-catalogue/docs/", "lab": "https://toolbox.decodingspaces.net/"}


def pruefe_katalog(site=SITE, tests=True):
    """Bereich lab/parametric-planning-catalogue/ (23.11.2026)."""
    b, quelle = [], os.path.join(HIER, "katalog")
    try:
        B = json.load(open(os.path.join(quelle, "bestand.json"), encoding="utf-8"))
    except Exception as e:
        return [f"katalog/bestand.json: {e}"]
    E = B["eintraege"] + B.get("lab", [])                                  # Katalog und DeCodingSpaces Lab (23.11.2026)
    if len({e.get("id") for e in E}) != len(E) or len({e["app"] for e in E if e.get("app")}) != len([e for e in E if e.get("app")]):
        b.append("katalog/bestand.json: doppelte id oder app")
    apps_fertig = {e["app"] for e in E if e.get("status") == "umgesetzt" and e.get("app")}
    for liste_, L in (("eintraege", B["eintraege"]), ("lab", B.get("lab", []))):
        for e in L:
            if not str(e.get("url", "")).startswith(KAT_URL[liste_]):
                b.append(f"katalog/bestand.json {e.get('id')}: url zeigt nicht auf {KAT_URL[liste_]}")
            if e.get("status") == "teil" and e.get("teil_von") not in apps_fertig:
                b.append(f"katalog/bestand.json {e.get('id')}: teil_von {e.get('teil_von')} ist keine umgesetzte App")
    for e in E:
        for k in ("id", "titel", "autoren", "url", "status"):
            if not e.get(k):
                b.append(f"katalog/bestand.json {e.get('id')}: Feld {k} fehlt")
        if e.get("status") not in KAT_STATUS:
            b.append(f"katalog/bestand.json {e.get('id')}: unbekannter Status {e.get('status')}")
        if e.get("status") in ("naechste_runde", "nicht_umgesetzt", "abgedeckt", "teil") and not (e.get("grund") or {}).get("de"):
            b.append(f"katalog/bestand.json {e.get('id')}: Begründung (grund) fehlt")
    fertig = [e for e in E if e.get("status") == "umgesetzt" and e.get("app")]
    wurzel = os.path.join(site, "lab", "parametric-planning-catalogue")
    uebersicht = os.path.join(wurzel, "index.html")
    if not os.path.exists(uebersicht):
        return b + ["lab/parametric-planning-catalogue/index.html fehlt"]
    u = open(uebersicht, encoding="utf-8").read()
    # Seit 25.11.2026 (Wunsch Reinhard): alle umgesetzten Apps, Katalog und DeCodingSpaces Lab, gemeinsam als Kacheln im Raster oben;
    # die Listen mit Umsetzungsstand und Begründung stehen nur noch in katalog/bestand.json, unten nur die Hinweise zur Herkunft.
    if u.count("const DATA") != 1 or u.count('"href"') != len(fertig):
        b.append(f"lab/parametric-planning-catalogue/index.html: {u.count(chr(34) + 'href' + chr(34))} Kacheln statt {len(fertig)}")
    for e in fertig:
        if f'"href": "{e["app"]}/"' not in u:
            b.append(f"lab/parametric-planning-catalogue/index.html: Kachel {e['app']} fehlt")
    for e in E:
        if e.get("status") != "umgesetzt" and e["url"] in u:
            b.append(f"lab/parametric-planning-catalogue/index.html: Bericht zu {e['id']} (nicht umgesetzt) gehört nicht auf die Seite")
    for basis, was in (("https://infar-buw.github.io/parametric-planning-catalogue/", "Parametric Planning Catalogue"),
                       (KAT_URL["lab"], "DeCodingSpaces Lab")):
        if f'href="{basis}' not in u:
            b.append(f"lab/parametric-planning-catalogue/index.html: Hinweis zur Herkunft ({was}) fehlt")
    for f in ("katalog/_gemeinsam/geo.js", "katalog/_gemeinsam/szenen.js", "katalog/_gemeinsam/karte.js"):
        if not os.path.exists(os.path.join(wurzel, "_gemeinsam", os.path.basename(f))):
            b.append(f"lab/parametric-planning-catalogue/_gemeinsam/{os.path.basename(f)} fehlt")
    for e in fertig:
        aid = e["app"]; d = os.path.join(wurzel, aid); q = os.path.join(quelle, aid)
        for f in SIM_PFLICHT:
            if not os.path.exists(os.path.join(d, f)):
                b.append(f"katalog/{aid}: {f} fehlt")
        if not os.path.exists(os.path.join(wurzel, "bilder", aid + ".webp")):
            b.append(f"katalog/{aid}: Kachelbild fehlt")
        if not (os.path.isdir(os.path.join(q, "test")) and any(f.endswith(".test.mjs") for f in os.listdir(os.path.join(q, "test")))):
            b.append(f"katalog/{aid}: keine Tests test/*.test.mjs")
        if os.path.exists(os.path.join(d, "index.html")):
            t = open(os.path.join(d, "index.html"), encoding="utf-8").read()
            for muss, was in (('rel="help" href="AGENTS.md"', "<link rel=help>"), ('name="source" content="quellcode.zip"', "<meta name=source>"),
                              ('href="quellcode.zip', "Link quellcode.zip"), ('href="AGENTS.md"', "Link AGENTS.md"), ("Weiterentwickeln", "„Quellcode · Weiterentwickeln“"),
                              ("Prof. Dr. Reinhard König", "Namensnennung"), ("../../simulationen/_gemeinsam/sim.js", "gemeinsamer Rahmen"),
                              (f'href="{e["url"]}"', "Link zum Katalog- bzw. Lab-Eintrag"), ('class="bereich mono" href="../', "Rückweg zur Übersicht")):
                if muss not in t:
                    b.append(f"katalog/{aid}/index.html: {was} fehlt")
            for src in re.findall(r'(?:src|href)="(\.\./[^"?#]+)', t):
                if not os.path.exists(os.path.normpath(os.path.join(d, src))) and not src.endswith("/"):
                    b.append(f"katalog/{aid}/index.html: {src} fehlt im Bau")
            if "{{" in t or "TODO" in t:
                b.append(f"katalog/{aid}/index.html: Platzhalter oder TODO")
        if os.path.exists(os.path.join(d, "modell.js")):
            m = re.sub(r"/\*.*?\*/|//[^\n]*", "", open(os.path.join(d, "modell.js"), encoding="utf-8").read(), flags=re.S)
            for wort in ("document.", "window.", "Math.random", "getContext"):
                if wort in m:
                    b.append(f"katalog/{aid}/modell.js: {wort} (Modell muss ohne DOM und mit fester Saat laufen)")
        for f in ("QUELLE.md", "LICENSE.md", "AGENTS.md", "README.md", "app.json"):
            p = os.path.join(d, f)
            if os.path.exists(p):
                t = open(p, encoding="utf-8").read()
                if "TODO" in t or "{{" in t:
                    b.append(f"katalog/{aid}/{f}: Platzhalter oder TODO")
                if f == "LICENSE.md" and ("CC BY 4.0" not in t or "in Zusammenarbeit mit Claude von Anthropic" not in t or ("MIT" not in t and "GPL" not in t)):
                    b.append(f"katalog/{aid}/LICENSE.md: CC BY 4.0, Namensnennung oder Lizenzhinweis des Originals (MIT/GPL) fehlt")
                if f == "QUELLE.md" and e["url"] not in t and "infar-buw" not in t:
                    b.append(f"katalog/{aid}/QUELLE.md: Link auf das Original fehlt")
        z = os.path.join(d, "quellcode.zip")
        if os.path.exists(z):
            n = set(zipfile.ZipFile(z).namelist())
            for f in [f"katalog/{aid}/{x}" for x in SIM_PFLICHT if x != "quellcode.zip"] + ["katalog/_gemeinsam/geo.js", "katalog/_gemeinsam/szenen.js", "katalog/_gemeinsam/karte.js",
                                                                                         "simulationen/_gemeinsam/sim.js", "simulationen/_gemeinsam/zufall.js", "simulationen/_gemeinsam/sim.css"]:
                if f not in n:
                    b.append(f"katalog/{aid}/quellcode.zip: {f} fehlt")
            if not any(x.startswith(f"katalog/{aid}/test/") for x in n):
                b.append(f"katalog/{aid}/quellcode.zip: Tests fehlen")
    if tests:
        for ordner in [os.path.join(quelle, "_gemeinsam")] + [os.path.join(quelle, e["app"]) for e in fertig]:
            try:
                r = subprocess.run(["node", "--test"], cwd=ordner, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
                if r.returncode:
                    b.append(f"katalog/{os.path.basename(ordner)}: Tests rot – " + " | ".join(z for z in r.stdout.splitlines() if z.startswith("✖"))[:300])
            except FileNotFoundError:
                b.append("node fehlt – Tests des Katalogs nicht ausführbar"); break
            except subprocess.TimeoutExpired:
                b.append(f"katalog/{os.path.basename(ordner)}: Tests brauchen länger als 10 min")
    return b


def pruefe_podcasts(site=SITE):
    """Podcasts (12.12.2026): Menüpunkt auf der Startseite; falls gebaut: KI-Kennzeichnung DE/EN, jede Folge mit vorhandener Mediendatei,
    nichts aus privat/ und keine Quelldateien oder Notebook-Links."""
    b = []
    if 'href="podcasts/"' not in open(os.path.join(site, "index.html"), encoding="utf-8").read():
        b.append("index.html: Menüpunkt Podcasts fehlt")
    p = os.path.join(site, "podcasts", "index.html")
    if not os.path.exists(p):
        return b
    h = open(p, encoding="utf-8").read()
    for muss in ("KI-generiertes Gespräch (Google NotebookLM) über:", "AI-generated conversation (Google NotebookLM) about:",
                 "Die Gespräche sind mit KI erzeugt", "The conversations are AI-generated"):
        if muss not in h:
            b.append(f"podcasts: Kennzeichnung „{muss}“ fehlt")
    for verboten in ("privat/", "z-lib", "notebook.google", ".pdf"):
        if verboten in h.lower():
            b.append(f"podcasts: „{verboten}“ im HTML")
    for src in re.findall(r'(?:data-src|data-bild|data-png)="medien/([^"?]+)', h):
        if not os.path.exists(os.path.join(site, "podcasts", "medien", src)):
            b.append(f"podcasts: medien/{src} fehlt")
    if not re.search(r'<article class="folge"', h):
        b.append("podcasts: keine Folge auf der Seite")
    return b


if __name__ == "__main__":
    b = pruefe()
    print("\n".join(b) if b else "ok")
    fehlt = methode_en_fehlt()
    if fehlt:                                                          # nur Hinweis: andere Sitzungen liefern die Dateien nach (30.11.2026)
        print(f"Hinweis: noch ohne METHODE.en.md ({len(fehlt)}): {', '.join(fehlt)}")
    sys.exit(1 if b else 0)
