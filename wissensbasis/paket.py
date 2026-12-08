"""Wissensbasis des KI Lab: Paket KI-Lab_Wissensbasis.zip und Einzeldateien zum Ansehen (Nutzer 25.11.2026).

bauen.py ruft baue_paket() am Ende des Baus auf. Das Paket entsteht immer aus dem aktuellen Stand der Quellen:
- METHODE.md aller Projekte aus projekte.json („methode“), Methodenkatalog und Vorlage aus Planungsgrundlagen/Apps/_methoden/,
  dazu die englischen Fassungen METHODE.en.md und README.en.md, wo es sie gibt (30.11.2026),
- Skills: generative-studie aus Planungsgrundlagen/.claude/skills/ (angepasst) und die eigenen Skills in wissensbasis/skills/,
- Rezepte simulationen/REZEPT.md und katalog/REZEPT.md, Konzept des Coding-Agent-Kapitels (gekürzt),
- AGENTS.md, CLAUDE.md, LIESMICH.md aus wissensbasis/vorlagen/, PROJEKTE.md aus projekte.json und dem Bau in site/.
- Arbeitspapiere (8.12.2026): wissensbasis/arbeitspapier/ (Überblick, Vorlagen, Aufträge, Werkzeuge, Artikelgerüst) und die Skills
  arbeitspapier-* in wissensbasis/skills/ – allgemeine Fassungen der persönlichen Skills arbeitspapier-beginnen, infau-working-paper,
  publikation-website und codex-uebergabe; ändern sich diese, hier nachziehen. Dazu die Zenodo-Vorlage aus
  Planungsgrundlagen/_prozess/zenodo_vorlage/ (Text angepasst, Schriften binär nur ins ZIP, Wortmarken als Platzhalter).

Datenschutz: Jede Datei geht vor der Aufnahme durch privat_befunde(); ein Befund bricht den Bau ab. Interne Stellen werden
in der Paketkopie angepasst (ANPASSUNGEN); jede Anpassung muss greifen, sonst bricht der Bau ab – dann hat sich die Quelle
geändert und die Liste hier ist nachzuziehen. Nicht ins Paket: Skill tutorial-erstellen (ohne interne Pfade nicht verständlich),
Gedächtnisdateien, Zugangsdaten, Daten Studierender, BKI-Kennwerte.
"""
import datetime, os, re, sys, zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
WURZEL = "KI-Lab_Wissensbasis"
ZIP = WURZEL + ".zip"
WEB = "https://entwurfsforschung.de/"
ZV = "arbeitspapier/werkzeuge/zenodo-vorlage/"                         # Ort der Zenodo-Vorlage im Paket (8.12.2026)
ZV_TEXT = ["README.md", "baue.py", "vorlage/artikel.html", "vorlage/stil.css", "vorlage/filter.lua", "vorlage/meta.tpl",
           "vorlage/apa.csl", "vorlage/schriften/schriften.css"]
PLATZHALTER = {"vorlage/uni.html": "<!-- Platzhalter: Wortmarke der eigenen Hochschule als Inline-SVG (erscheint, wenn im YAML nicht marke: false steht) -->\n",
               "vorlage/infau.html": "<!-- Platzhalter: Logo der eigenen Professur oder Gruppe als Inline-SVG -->\n"}
ATTRIBUTION = "Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic"

# ------------------------------------------------------------------ Datenschutz und Sicherheit
PRIVAT = [
    (r"(?i)\b[a-z]:[\\/]+users[\\/]", "privater Pfad (Benutzerordner)"),
    (r"(?i)(?<![\w.])/(?:home|users)/[a-z]", "privater Pfad (Benutzerordner)"),
    (r"(?i)appdata|localonlydata|\bkoeni\b", "privater Pfad"),
    (r"(?i)[a-z0-9._%+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}", "E-Mail-Adresse"),
    (r"\b(?:sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]+|glpat-[A-Za-z0-9_-]{10,}|gh[pousr]_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{20,}|xox[abpr]-[A-Za-z0-9-]+)",
     "Zugangsschlüssel"),
    (r"(?i)\b(?:api[_-]?key|token|passwor[dt]|kennwort|secret)\b[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-./+]{8,}", "Zugangsdaten"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY", "privater Schlüssel"),
    (r"(?i)\.claude[\\/]projects|\bMEMORY\.md\b", "Gedächtnisdatei"),
    (r"(?i)planungsgrundlagen-ce|deploy\.local\.json", "interne Arbeitsabläufe"),
    (r"(?i)matrikel", "Daten Studierender"),
]
VERBOTENE_NAMEN = {"kosten_kennwerte.json", ".env", "deploy.local.json", "memory.md"}


def privat_befunde(name, text):
    """→ Liste der Befunde für eine Paketdatei (leer = in Ordnung). Auch pruefe.py benutzt diese Prüfung."""
    b = []
    if os.path.basename(name).lower() in VERBOTENE_NAMEN:
        b.append(f"{name}: Dateiname nicht erlaubt")
    for muster, was in PRIVAT:
        m = re.search(muster, text)
        if m:
            b.append(f"{name}: {was} („{m.group(0)[:40]}“)")
    return b


# ------------------------------------------------------------------ Anpassungen in der Paketkopie
def _ordner_zu_id(cfg):
    """Ordnername der METHODE.md → Projekt-id (Apps/malagueira/METHODE.md → duarte-siza), aus projekte.json."""
    return {os.path.basename(os.path.dirname(p["methode"])): p["id"] for p in cfg["projekte"] if p.get("methode")}


def anpassungen(cfg):
    """paket_pfad → [(muster, ersatz, beschreibung)]; muster ist ein regulärer Ausdruck, ersatz Text oder Funktion."""
    ids = _ordner_zu_id(cfg)
    def link(m):
        if m.group(2) not in ids:
            sys.exit(f"wissensbasis: Methodenkatalog verlinkt {m.group(0)}, kein Projekt in projekte.json – ANPASSUNGEN in wissensbasis/paket.py nachziehen")
        return f"[{ids[m.group(2)]}](projekte/{ids[m.group(2)]}/METHODE.md)"
    return {
        "methoden/README.md": [
            (r"\[([^\]]+)\]\(\.\./(?:\.\./)?([A-Za-z_]+)/METHODE\.md\)", link, "Links auf die METHODE.md der Projekte zeigen auf methoden/projekte/<id>/"),
            (r"`entwurfsforschung/simulationen/METHODE\.md` \(eigenes Repo\)", "[simulationen](projekte/simulationen/METHODE.md)", "METHODE.md der Frühen Simulationen liegt im Paket"),
            (r"\s*\(DFG-Antragskonzept[^)]*\)", "", "Hinweis auf eine interne Planung entfernt"),
            (r"(?m)^- [^\n]*planungsgrundlagen-ce[^\n]*\n", "", "offene Aufgabe zum internen Bauablauf entfernt"),
            (r"dem lokalen Skill `generative-studie` \(Ablauf\)", "dem Skill `generative-studie` (Ablauf, `.claude/skills/generative-studie/SKILL.md`)", "Ort des Skills im Paket"),
        ],
        "methoden/README.en.md": [                                      # englische Fassung des Katalogs (30.11.2026), gleiche Stellen wie oben
            (r"\[([^\]]+)\]\(\.\./(?:\.\./)?([A-Za-z_]+)/METHODE\.md\)", link, "englischer Katalog: Links auf die METHODE.md der Projekte zeigen auf methoden/projekte/<id>/"),
            (r"`entwurfsforschung/simulationen/METHODE\.md` \(separate repository\)", "[simulationen](projekte/simulationen/METHODE.md)", "englischer Katalog: METHODE.md der Frühen Simulationen liegt im Paket"),
            (r"\s*\(DFG proposal concept[^)]*\)", "", "englischer Katalog: Hinweis auf eine interne Planung entfernt"),
            (r"(?m)^- [^\n]*planungsgrundlagen-ce[^\n]*\n", "", "englischer Katalog: offene Aufgabe zum internen Bauablauf entfernt"),
            (r"the local skill `generative-studie` \(procedure\)", "the skill `generative-studie` (procedure, `.claude/skills/generative-studie/SKILL.md`)", "englischer Katalog: Ort des Skills im Paket"),
            (r"where a project has an English version, it lies next to it as `METHODE\.en\.md`", "where a project has an English version, it lies next to it as `METHODE.en.md` (`methoden/projekte/<id>/METHODE.en.md`)", "englischer Katalog: Ort der englischen METHODE.en.md im Paket"),
        ],
        ".claude/skills/generative-studie/SKILL.md": [
            (r"Stil-Nachbildung eines Büros \(DFG-Antrag\), neue App für entwurfsforschung\.de/lab",
             "Stil-Nachbildung eines Büros, neue App nach dem Muster des KI Lab (entwurfsforschung.de/lab)", "Hinweis auf eine interne Planung entfernt"),
            (r"`Apps/_methoden/README\.md`", "`methoden/README.md`", "Pfade des Methodenkatalogs auf das Paket umgestellt"),
            (r"`Apps/_methoden/VORLAGE_METHODE\.md`", "`methoden/VORLAGE_METHODE.md`", "Pfad der Vorlage auf das Paket umgestellt"),
            (r"die `METHODE\.md` der ein bis drei nächstverwandten Projekte",
             "die `METHODE.md` der ein bis drei nächstverwandten Projekte (`methoden/projekte/<id>/METHODE.md`, Übersicht in `PROJEKTE.md`)", "Ort der METHODE.md im Paket"),
            (r"\(superpowers:brainstorming\)", "(im Gespräch mit dem Menschen, der das Projekt verantwortet; ein Brainstorming-Skill hilft, falls vorhanden)",
             "Verweis auf ein Plugin, das nicht jeder hat, allgemein gefasst"),
            (r";\s*Deploy auf entwurfsforschung\.de[^.]*\.", ".", "Hinweis auf den internen Deploy-Ablauf entfernt"),
            (r"Autorenzeile „Prof\. Dr\. Reinhard König in Zusammenarbeit mit Claude von Anthropic“;",
             f"Autorenzeile des eigenen Projekts; wer Inhalte aus dem KI Lab übernimmt, nennt „{ATTRIBUTION}“ (CC BY 4.0);",
             "Autorenzeile für eigene Projekte allgemein gefasst"),
        ],
        ZV + "README.md": [                                             # Zenodo-Vorlage für Arbeitspapiere (8.12.2026)
            (r"Beispiel mit allen Elementen: `py -3\.14 baue\.py beispiel/beispiel\.md`\.[^\n]*\n[^\n]*\(`beispiel/\.gitignore`\)\.",
             "Beispiel: das Gerüst `arbeitspapier/artikel_geruest/` dieser Wissensbasis; erst in einen eigenen Ordner kopieren,\ndann wie im Skill `arbeitspapier-schreiben` bauen (`fuelle.py`, danach `baue.py`).",
             "Zenodo-Vorlage: Beispielartikel mit Archivbildern durch das Gerüst eines Arbeitspapiers ersetzt"),
            (r"(?m)^- \*\*Beispielliteratur\*\*[^\n]*\n", "", "Zenodo-Vorlage: Hinweis auf die nicht mitgelieferte Beispielliteratur entfernt"),
            (r"\| `vorlage/marken/`, `uni\.html`, `infau\.html` \| [^\n]*\|",
             "| `vorlage/uni.html`, `infau.html` | Platzhalter für eigene Wortmarken als Inline-SVG; die Marken der Bauhaus-Universität und der Professur sind nicht im Paket |",
             "Zenodo-Vorlage: Wortmarken der Universität und der Professur durch Platzhalter ersetzt"),
            (r"(?m)^\| `beispiel/` \|[^\n]*\n", "", "Zenodo-Vorlage: Zeile zum nicht mitgelieferten Beispielordner entfernt"),
            (r"(?m)^(\| `vorlage/schriften/` \| [^\n]*?)\s*\|$", r"\1; Lizenztexte `OFL_*` daneben |", "Zenodo-Vorlage: Lizenztexte der Schriften genannt"),
            (r"py -3\.14 (-m pip install) --user", r"python \1", "Zenodo-Vorlage: Installation ohne die Python-Version des Autorenrechners"),
            (r"py -3\.14", "python", "Zenodo-Vorlage: Aufrufe mit `python` statt der Python-Version des Autorenrechners"),
            (r"Die Gestaltung folgt den InfAU-Seiten der Tutorials und des KI Lernlabors:",
             "Die Gestaltung folgt den Webseiten der Professur InfAU (Bauhaus-Universität Weimar):", "Zenodo-Vorlage: interne Namen von Lernseiten neutral gefasst"),
            (r" \(seit 2\.12\.2026, vorher 40 mm Randspalte mit Unterschriften und Notizen\)", "", "Zenodo-Vorlage: Änderungsprotokoll der Randspalte entfernt"),
            (r"; Reinhard 7\.12\.2026\)", ")", "Zenodo-Vorlage: interne Datumsangabe entfernt"),
            (r"; Kleinstädte seit 2\.12\.2026\)", ")", "Zenodo-Vorlage: interner Projektbezug entfernt"),
            (r" \(seit 3\.12\.2026\)", "", "Zenodo-Vorlage: interne Datumsangabe entfernt"),
            (r" Das Beispiel-PDF ist mit einem Rendering in voller Größe\n\s*4,4 MB groß\.", "", "Zenodo-Vorlage: Hinweis auf das nicht mitgelieferte Beispiel-PDF entfernt"),
            (r"\*\*IJAC-Fassung:\*\* Sie entsteht", "**Fassung für eine Zeitschrift** (z. B. das International Journal of Architectural Computing, IJAC): Sie entsteht",
             "Zenodo-Vorlage: Abkürzung IJAC erklärt"),
        ],
        ZV + "baue.py": [
            (r"py -3\.14 baue\.py", "python baue.py", "Zenodo-Vorlage: Aufruf im Kopf von baue.py mit `python`"),
        ],
        ZV + "vorlage/apa.csl": [
            (r"\s*<email>[^<]*</email>", "", "Zitierstil APA: E-Mail-Adressen der CSL-Autoren entfernt (Namen und Lizenz bleiben)"),
        ],
        "konzepte/KONZEPT_Coding_Agent_Kapitel.md": [
            (r"\(`Apps/malagueira/lernbereich\.py`[^)]*\)",
             f"(Paket {WEB}lab/formgrammatik/Studie_Formgrammatik_Quellcode.zip mit README.md, AGENTS.md, Quellen, Tests; Duarte/Siza unter konzepte/2026-11-20_Experiment_Siza_Malagueira/)", "interner Pfad durch das öffentliche Paket ersetzt"),
            (r"(?s)## Umfang\n.*?(?=\n## )", "", "Abschnitt „Umfang“ (Arbeitsliste des KI Lernlabors) entfernt"),
            (r"(?m)^- [^\n]*(?:en_apps\.py|GROSSE_DOWNLOADS)[^\n]*\n", "", "Hinweise auf interne Bauwerkzeuge des KI Lernlabors entfernt"),
        ],
    }


def anpassen(pfad, text, regeln):
    """Wendet die Anpassungen an; eine Regel, die nicht greift, bricht den Bau ab (die Quelle hat sich geändert)."""
    for muster, ersatz, was in regeln:
        text, n = re.subn(muster, ersatz, text)
        if not n:
            sys.exit(f"wissensbasis: Anpassung „{was}“ greift in {pfad} nicht mehr – Quelle geändert? ANPASSUNGEN in wissensbasis/paket.py nachziehen")
    return re.sub(r"\n{3,}", "\n\n", text)                              # Leerzeilen entfernter Abschnitte


# ------------------------------------------------------------------ Projekte und ihre Pakete
def projekt_liste(cfg, site):
    """Je Projekt (außer der Wissensbasis): id, Titel, Ziel, METHODE.md im Paket, Pakete im Bau (Pfade relativ zu site/)."""
    L = []
    for p in cfg["projekte"]:
        if p["id"] == "wissensbasis":
            continue
        z = os.path.join(site, p["ziel"])
        pakete, je_app = [], []
        if os.path.isdir(z):
            pakete = [p["ziel"] + f for f in sorted(os.listdir(z)) if f.lower().endswith(".zip")]
            je_app = [p["ziel"] + a + "/quellcode.zip" for a in sorted(os.listdir(z)) if os.path.isfile(os.path.join(z, a, "quellcode.zip"))]
        L.append({"id": p["id"], "titel": p["titel"], "ziel": p["ziel"], "kategorie": p["kategorie"],
                  "href": p["ziel"] + (p["start"] if p.get("start", "index.html") != "index.html" else ""),   # Startdatei bei geteiltem Ordner (Kleinstädte, 30.11.2026)
                  "methode": f"methoden/projekte/{p['id']}/METHODE.md" if p.get("methode") else None,
                  "pakete": pakete, "je_app": je_app, "offen": os.path.isdir(z) and not pakete and not je_app})
    return L


def projekte_md(liste):
    z = ["# Projekte im KI Lab", "",
         f"Stand des Baus von entwurfsforschung.de. Jede App ist offen weiterentwickelbar; Lizenz CC BY 4.0, Namensnennung „{ATTRIBUTION}“.", "",
         "| Projekt | App | Methode (im Paket) | Quellcode |", "|---|---|---|---|"]
    for e in liste:
        if e["pakete"]:
            q = " · ".join(f"[{os.path.basename(x)}]({WEB}{x})" for x in e["pakete"])
        elif e["je_app"]:
            q = f"je App ein `quellcode.zip` ({len(e['je_app'])} Apps), z. B. [{e['je_app'][0].split('/')[-2]}]({WEB}{e['je_app'][0]})"
        elif e["offen"]:
            q = "kein Paket; die App-Dateien liegen offen im Ordner der App"
        else:
            q = "eigenes Werkzeug, kein Paket veröffentlicht"
        m = f"[METHODE.md]({e['methode']})" if e["methode"] else "–"
        z.append(f"| {e['titel']['de']} | {WEB}{e['href']} | {m} | {q} |")
    z += ["", f"Alle Methodenbeschreibungen als Webseiten: {WEB}lab/methode/", ""]
    return "\n".join(z)


# ------------------------------------------------------------------ Paket
def quellen(cfg, methoden):
    """→ [(paket_pfad, quelle)] in fester Reihenfolge."""
    Q = cfg["quelle_basis"]
    L = [("methoden/README.md", os.path.join(Q, "Apps", "_methoden", "README.md")),
         ("methoden/VORLAGE_METHODE.md", os.path.join(Q, "Apps", "_methoden", "VORLAGE_METHODE.md"))]
    en = os.path.join(Q, "Apps", "_methoden", "README.en.md")              # englische Fassungen, wo vorhanden (30.11.2026)
    L += [("methoden/README.en.md", en)] if os.path.isfile(en) else []
    for pid, pfad in methoden.items():
        L.append((f"methoden/projekte/{pid}/METHODE.md", pfad))
        if os.path.isfile(pfad[:-3] + ".en.md"):
            L.append((f"methoden/projekte/{pid}/METHODE.en.md", pfad[:-3] + ".en.md"))
    L += [(".claude/skills/generative-studie/SKILL.md", os.path.join(Q, ".claude", "skills", "generative-studie", "SKILL.md"))]
    eigen = os.path.join(HIER, "skills")
    L += [(f".claude/skills/{s}/SKILL.md", os.path.join(eigen, s, "SKILL.md")) for s in sorted(os.listdir(eigen))]
    L += [("rezepte/simulationen/REZEPT.md", os.path.join(REPO, "simulationen", "REZEPT.md")),
          ("rezepte/katalog/REZEPT.md", os.path.join(REPO, "katalog", "REZEPT.md")),
          ("konzepte/KONZEPT_Coding_Agent_Kapitel.md", os.path.join(Q, "Apps", "_werkzeuge", "KONZEPT_Coding_Agent_Kapitel.md"))]
    # Arbeitspapiere (8.12.2026): Überblick, Vorlagen, Aufträge, Werkzeuge aus wissensbasis/arbeitspapier/, Zenodo-Vorlage aus Planungsgrundlagen
    ap = os.path.join(HIER, "arbeitspapier")
    for wurzel, ordner, fs in os.walk(ap):
        ordner[:] = sorted(o for o in ordner if o not in ("lizenzen", "__pycache__"))
        rel = os.path.relpath(wurzel, ap).replace(os.sep, "/")
        L += [("arbeitspapier/" + ("" if rel == "." else rel + "/") + f, os.path.join(wurzel, f)) for f in sorted(fs) if not f.endswith(".pyc")]
    L += [(ZV + "vorlage/schriften/" + f, os.path.join(ap, "lizenzen", f)) for f in sorted(os.listdir(os.path.join(ap, "lizenzen")))]
    L += [(ZV + f, os.path.join(Q, "_prozess", "zenodo_vorlage", *f.split("/"))) for f in ZV_TEXT]
    for pp, q in L:
        if not os.path.isfile(q):
            sys.exit(f"wissensbasis: Quelle fehlt für {pp}: {q}")
    return L


def web_pfad(paket_pfad):
    """Pfad der Einzeldatei unter lab/wissensbasis/dateien/: .claude/skills/ → skills/ (Punktordner liefert nicht jeder Webserver aus)."""
    return "dateien/" + paket_pfad.replace(".claude/skills/", "skills/")


def baue_paket(ziel, cfg, methoden, site):
    """Schreibt <ziel>/KI-Lab_Wissensbasis.zip und <ziel>/dateien/…; → dict mit Dateiliste, Größe, Anpassungen, Stand."""
    regeln = anpassungen(cfg)
    dateien, angepasst, befunde = {}, [], []
    Lq = quellen(cfg, methoden)
    for pp, q in Lq:
        t = open(q, encoding="utf-8").read().replace("\r\n", "\n")
        if pp in regeln:
            t = anpassen(pp, t, regeln[pp])
            angepasst += [(pp, was) for _, _, was in regeln[pp]]
        dateien[pp] = t
    for pp, t in PLATZHALTER.items():                                     # Wortmarken nicht weitergeben (8.12.2026)
        dateien[ZV + pp] = t
    sq = os.path.join(cfg["quelle_basis"], "_prozess", "zenodo_vorlage", "vorlage", "schriften")
    binaer = {ZV + "vorlage/schriften/" + f: os.path.join(sq, f) for f in sorted(os.listdir(sq)) if f.endswith(".woff2")}   # nur ins ZIP
    if len(binaer) < 10 or not any(n.endswith(("OFL_Geist.txt",)) for n in dateien):
        sys.exit("wissensbasis: Schriften der Zenodo-Vorlage oder ihre Lizenztexte fehlen")
    stand = datetime.date.fromtimestamp(max(os.path.getmtime(q) for _, q in Lq))
    liste = projekt_liste(cfg, site)
    dateien["PROJEKTE.md"] = projekte_md(liste)
    V = os.path.join(HIER, "vorlagen")
    skills = sorted(pp.split("/")[2] for pp in dateien if pp.startswith(".claude/skills/"))
    def beschreibung(s):
        m = re.search(r"(?m)^description:\s*(.+)$", dateien[f".claude/skills/{s}/SKILL.md"])
        if not m:
            sys.exit(f"wissensbasis: Skill {s} ohne description im Kopf")
        return m.group(1).strip()
    nicht = ["Skill `tutorial-erstellen`: ohne die internen Pfade und Werkzeuge der Tutorial-Seite nicht verständlich, deshalb nicht im Paket.",
             "Gedächtnisdateien, Zugangsdaten, Daten von Studierenden und lizenzierte Kennwerte (BKI) gehören nie ins Paket; jede Datei wird beim Bau darauf geprüft.",
             f"Zenodo-Vorlage: Wortmarken der Bauhaus-Universität und der Professur durch Platzhalter ersetzt (`{ZV}vorlage/uni.html`, `infau.html`); die Schriften (woff2, SIL Open Font License) liegen nur im ZIP, nicht als Einzeldateien.",
             "Arbeitspapiere: Die Skills `arbeitspapier-*` sind allgemeine Fassungen der internen Abläufe der Professur, ohne private Pfade, Register und Zugänge."]
    werte = {"STAND": stand.strftime("%d.%m.%Y"), "ATTRIBUTION": ATTRIBUTION, "WEB": WEB,
             "SKILLS": "\n".join(f"- **`{s}`** (`.claude/skills/{s}/SKILL.md`): {beschreibung(s)}" for s in skills),
             "ANPASSUNGEN": "\n".join(f"- `{pp}`: {was}" for pp, was in angepasst) + "\n" + "\n".join(f"- {x}" for x in nicht)}
    for name in ("AGENTS.md", "CLAUDE.md", "LIESMICH.md"):
        t = open(os.path.join(V, name.replace(".md", ".paket.md")), encoding="utf-8").read().replace("\r\n", "\n")
        for k, v in werte.items():
            t = t.replace("{{" + k + "}}", v)
        if "{{" in t:
            sys.exit(f"wissensbasis: Platzhalter in {name} nicht ersetzt")
        dateien[name] = t
    reihenfolge = ["LIESMICH.md", "AGENTS.md", "CLAUDE.md", "PROJEKTE.md"]
    namen = reihenfolge + sorted(n for n in dateien if n not in reihenfolge)
    for n in namen:
        befunde += privat_befunde(n, dateien[n])
    if befunde:
        sys.exit("wissensbasis: Paket enthält private oder geschützte Angaben:\n  " + "\n  ".join(befunde))
    os.makedirs(ziel, exist_ok=True)
    zeit = (stand.year, stand.month, stand.day, 12, 0, 0)                     # feste Zeit: gleicher Inhalt → gleiches ZIP (?v= bleibt)
    with zipfile.ZipFile(os.path.join(ziel, ZIP), "w", zipfile.ZIP_DEFLATED) as zf:
        for n in namen:
            info = zipfile.ZipInfo(f"{WURZEL}/{n}", date_time=zeit)
            info.external_attr = 0o644 << 16; info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, dateien[n].encode("utf-8"))
        for n, q in binaer.items():
            info = zipfile.ZipInfo(f"{WURZEL}/{n}", date_time=zeit)
            info.external_attr = 0o644 << 16; info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, open(q, "rb").read())
    for n in namen:
        p = os.path.join(ziel, *web_pfad(n).split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(dateien[n])
    open(os.path.join(ziel, ".htaccess"), "w", encoding="utf-8").write('AddType "text/plain; charset=utf-8" .md\n')
    open(os.path.join(ziel, "dateien", ".htaccess"), "w", encoding="utf-8").write(   # Vorlagen und Skripte als Text zeigen (8.12.2026)
        'AddType "text/plain; charset=utf-8" .md .py .bib .csl .lua .tpl .css .json .txt\n'
        '<FilesMatch "\\.html$">\n  ForceType "text/plain; charset=utf-8"\n</FilesMatch>\n')
    return {"dateien": [(n, web_pfad(n), len(dateien[n].encode("utf-8"))) for n in namen], "zip": os.path.getsize(os.path.join(ziel, ZIP)),
            "binaer": [(n, os.path.getsize(q)) for n, q in binaer.items()],
            "angepasst": angepasst, "nicht": nicht, "stand": stand, "liste": liste}
