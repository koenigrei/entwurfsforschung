"""Wissensbasis des KI Lab: Paket KI-Lab_Wissensbasis.zip und Einzeldateien zum Ansehen (Nutzer 25.11.2026).

bauen.py ruft baue_paket() am Ende des Baus auf. Das Paket entsteht immer aus dem aktuellen Stand der Quellen:
- METHODE.md aller Projekte aus projekte.json („methode“), Methodenkatalog und Vorlage aus Planungsgrundlagen/Apps/_methoden/,
  dazu die englischen Fassungen METHODE.en.md und README.en.md, wo es sie gibt (30.11.2026),
- Skills: generative-studie aus Planungsgrundlagen/.claude/skills/ (angepasst) und die eigenen Skills in wissensbasis/skills/,
- Rezepte simulationen/REZEPT.md und katalog/REZEPT.md, Konzept des Coding-Agent-Kapitels (gekürzt),
- AGENTS.md, CLAUDE.md, LIESMICH.md aus wissensbasis/vorlagen/, PROJEKTE.md aus projekte.json und dem Bau in site/.
- Arbeitspapiere (seit 8.12.2026 abends): das Handbuch von Lab Projects (GitLab infau/lab-projects/handbook, englisch), geklont
  neben diesem Repo unter ../lab-projects/handbook. Ins Paket kommt der committete Stand (git archive HEAD) als working-paper/,
  die Skills zusätzlich unter .claude/skills/. Nicht ins Paket: docs/ (Probelauf), .gitlab/, Wortmarken (Platzhalter),
  tools/config.json (Vorlage statt der InfAU-Werte); Schriften binär nur ins ZIP (Entscheidung Reinhard 8.12.2026: ganzes Handbuch).

Datenschutz: Jede Datei geht vor der Aufnahme durch privat_befunde(); ein Befund bricht den Bau ab. Interne Stellen werden
in der Paketkopie angepasst (ANPASSUNGEN); jede Anpassung muss greifen, sonst bricht der Bau ab – dann hat sich die Quelle
geändert und die Liste hier ist nachzuziehen. Nicht ins Paket: Skill tutorial-erstellen (ohne interne Pfade nicht verständlich),
Gedächtnisdateien, Zugangsdaten, Daten Studierender, BKI-Kennwerte.
"""
import atexit, datetime, io, os, re, shutil, subprocess, sys, tarfile, tempfile, zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
WURZEL = "KI-Lab_Wissensbasis"
ZIP = WURZEL + ".zip"
WEB = "https://entwurfsforschung.de/"
HB = os.path.join(os.path.dirname(REPO), "lab-projects", "handbook")   # Handbuch von Lab Projects, Klon neben diesem Repo (8.12.2026)
WP = "working-paper/"                                                   # Ort des Handbuchs im Paket
ZV = WP + "tools/zenodo-template/"                                      # Zenodo-Vorlage im Paket
HB_NICHT = ("docs/", ".gitlab/", "tools/zenodo-template/template/marken/")   # Probelauf, GitLab-Oberfläche, Wortmarken
PLATZHALTER = {"template/uni.html": "<!-- Placeholder: word mark of your own university as inline SVG (shown unless the front matter says logo: false) -->\n",
               "template/infau.html": "<!-- Placeholder: logo of your own chair or group as inline SVG -->\n"}
CONFIG_VORLAGE = """{"gitlab_api": "https://<your-gitlab>/api/v4", "group": "<group>/<subgroup>", "register_project": "<group>/<subgroup>/register",
 "handbook_project": "<group>/<subgroup>/handbook", "community": "<zenodo-community-slug>", "community_id": "<zenodo-community-uuid>"}
"""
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
        ZV + "README.md": [                                             # Zenodo-Vorlage aus dem Handbuch (8.12.2026)
            (r"\| `template/marken/`, `uni\.html`, `infau\.html` \| [^\n]*\|",
             "| `template/uni.html`, `infau.html` | placeholders for your own word marks as inline SVG; the marks of Bauhaus-Universität Weimar and of the chair are not in the package |",
             "Zenodo-Vorlage: Wortmarken der Universität und der Professur durch Platzhalter ersetzt"),
        ],
        ZV + "template/apa.csl": [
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


# ------------------------------------------------------------------ Handbuch von Lab Projects (8.12.2026)
_EXPORT = []


def handbuch_export():
    """Committeter Stand des Handbuchs (git archive HEAD) in einem temporären Ordner → (ordner, kurzer commit). Nur Committetes
    geht ins Paket, nie Arbeitsstände anderer Sitzungen im Klon."""
    if _EXPORT:
        return _EXPORT[0]
    if not os.path.isdir(os.path.join(HB, ".git")):
        sys.exit(f"wissensbasis: Handbuch fehlt – git clone https://gitlab.uni-weimar.de/infau/lab-projects/handbook.git neben dieses Repo ({HB})")
    git = lambda *a: subprocess.run(["git", "-C", HB, *a], capture_output=True, check=True).stdout
    ziel = tempfile.mkdtemp(prefix="handbook_")
    atexit.register(shutil.rmtree, ziel, True)
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD"))) as t:
        t.extractall(ziel, filter="data")
    _EXPORT.append((ziel, git("rev-parse", "--short", "HEAD").decode().strip()))
    return _EXPORT[0]


def handbuch_dateien(hb):
    """Alle Dateien des Exports, relativ und mit /, sortiert."""
    out = []
    for wurzel, ordner, fs in os.walk(hb):
        ordner.sort()
        rel = os.path.relpath(wurzel, hb).replace(os.sep, "/")
        out += [("" if rel == "." else rel + "/") + f for f in sorted(fs)]
    return out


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
    # Arbeitspapiere (8.12.2026 abends): das ganze committete Handbuch von Lab Projects als working-paper/, Skills auch unter .claude/skills/
    hb, _ = handbuch_export()
    for rel in handbuch_dateien(hb):
        if rel.startswith(HB_NICHT) or rel.endswith(".woff2") or rel == "tools/config.json" or rel in {"tools/zenodo-template/" + k for k in PLATZHALTER}:
            continue
        L.append((WP + rel, os.path.join(hb, *rel.split("/"))))
        if re.fullmatch(r"skills/[^/]+/SKILL\.md", rel):
            L.append((".claude/" + rel, os.path.join(hb, *rel.split("/"))))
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
    dateien[WP + "tools/config.json"] = CONFIG_VORLAGE                       # Vorlage statt der Werte der Professur
    hb, hb_commit = handbuch_export()
    sq = os.path.join(hb, "tools", "zenodo-template", "template", "schriften")
    binaer = {ZV + "template/schriften/" + f: os.path.join(sq, f) for f in sorted(os.listdir(sq)) if f.endswith(".woff2")}   # nur ins ZIP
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
             f"Zenodo-Vorlage: Wortmarken der Bauhaus-Universität und der Professur durch Platzhalter ersetzt (`{ZV}template/uni.html`, `infau.html`); die Schriften (woff2, SIL Open Font License) liegen nur im ZIP, nicht als Einzeldateien.",
             f"Arbeitspapiere: `{WP}` ist eine Kopie des englischen Handbuchs von Lab Projects der Professur InfAU (Stand {hb_commit}), ohne den Bericht des Probelaufs (`docs/`) und die GitLab-Vorlagen (`.gitlab/`); `{WP}tools/config.json` ist eine Vorlage mit Platzhaltern. Die Seiten `{WP}process/SETTINGS.md`, `COLLABORATION.md`, `WEBSITE.md`, `ZENODO.md` beschreiben die Festlegungen der Professur – für die eigene Gruppe anpassen. Die Skills liegen zusätzlich unter `.claude/skills/`."]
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
