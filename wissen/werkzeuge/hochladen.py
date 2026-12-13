"""Bau und Hochladen des Wissensmanagements: baut intern/wissen und dienst/wissen und lädt sie in einer SSH-Verbindung hoch.
Aufruf: python wissen/werkzeuge/hochladen.py bauen | hochladen [--beispiele] [--intern-start]
Zugang: deploy.local.json (host, schluessel, docroot); Pfad über Umgebungsvariable WISSEN_DEPLOY änderbar.
Fasst auf dem Server nur <docroot>/intern/wissen und <docroot>/dienst/wissen an; ~/wissen wird nie überschrieben.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
"""
import hashlib, io, json, os, re, shutil, subprocess, sys, tarfile
from pathlib import Path

WISSEN = Path(__file__).resolve().parent.parent
BAU = WISSEN / "_bau"
DEPLOY = r"C:\LocalOnlyData\GitHub\entwurfsforschung\deploy.local.json"
PLATZHALTER = ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Wissen</title></head>'
               '<body><p>Wissen: Oberfläche folgt.</p></body></html>\n')


ERLAUBT = {".html", ".css", ".js", ".mjs", ".php", ".svg", ".png", ".jpg", ".webp", ".woff2"}


def _ausliefern(name):
    """Allowlist für wissen/web/: nur Auslieferbares, keine Tests."""
    n = name.lower()
    if ".test." in n or ".spec." in n:
        return False
    return Path(n).suffix in ERLAUBT


def projekt_link():
    """Adresse des Claude-Projekts für den Knopf "Idee erzählen".
    Datei: Umgebungsvariable WISSEN_PROJEKT_DATEI, sonst ~/.entwurfsforschung/wissen_projekt.json (Feld projekt_link).
    Ist die Variable gesetzt, aber leer, heißt das "keine Datei" (nie Rückfall auf die Datei im Benutzerordner).
    Gibt '' zurück (mit Warnung auf stderr, ohne den Wert), wenn die Datei fehlt oder der Wert nicht passt."""
    pfad = os.environ.get("WISSEN_PROJEKT_DATEI")
    if pfad is None:
        pfad = os.path.join(os.path.expanduser("~"), ".entwurfsforschung", "wissen_projekt.json")
    elif not pfad.strip():
        print("Warnung: WISSEN_PROJEKT_DATEI ist leer; der Knopf 'Idee erzählen' bleibt ausgeblendet.", file=sys.stderr)
        return ""
    try:
        with open(pfad, encoding="utf-8-sig") as f:
            wert = json.load(f).get("projekt_link", "")
    except (OSError, ValueError, AttributeError):
        print("Warnung: Projekt-Adresse nicht lesbar; der Knopf 'Idee erzählen' bleibt ausgeblendet.", file=sys.stderr)
        return ""
    if not isinstance(wert, str) or not re.fullmatch(r"https://claude\.ai/[A-Za-z0-9/_-]+", wert):
        print("Warnung: Projekt-Adresse hat nicht die Form https://claude.ai/...; der Knopf 'Idee erzählen' bleibt ausgeblendet.", file=sys.stderr)
        return ""
    return wert


def _projekt_link_einbauen(intern):
    """Setzt PROJEKT_LINK in der gebauten einstellungen.js (nur die Ausgabe, nie die Repo-Datei)."""
    datei = Path(intern) / "js" / "einstellungen.js"
    link = projekt_link()
    if not link or not datei.is_file():
        return
    t = datei.read_text(encoding="utf-8")
    neu = t.replace("export const PROJEKT_LINK = '';", f"export const PROJEKT_LINK = '{link}';", 1)
    if neu != t:
        datei.write_text(neu, encoding="utf-8", newline="")


def bauen(ziel, web=None):
    """Erzeugt ziel/intern_wissen und ziel/dienst_wissen (ohne Daten); liefert die Ordner je Zielpfad.
    web: Quellordner der Oberfläche (Standard wissen/web)."""
    ziel = Path(ziel)
    intern, dienst = ziel / "intern_wissen", ziel / "dienst_wissen"
    for d in (intern, dienst):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    web = Path(web) if web is not None else WISSEN / "web"
    if web.is_dir():
        for p in sorted(web.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(web)
            if rel.as_posix() == "htaccess":
                shutil.copyfile(p, intern / ".htaccess")
            elif rel.as_posix() == "user.ini":
                shutil.copyfile(p, intern / ".user.ini")
            elif _ausliefern(p.name):
                (intern / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, intern / rel)
    _projekt_link_einbauen(intern)
    module_versionieren(intern)
    if not (intern / "index.html").is_file():
        (intern / "index.html").write_text(PLATZHALTER, encoding="utf-8")
    else:
        index = intern / "index.html"
        index.write_text(versionieren(index.read_text(encoding="utf-8"), intern), encoding="utf-8")
    lib = WISSEN / "gemeinsam" / "wissen_lib.php"
    shutil.copyfile(lib, intern / "wissen_lib.php")
    shutil.copyfile(lib, dienst / "wissen_lib.php")
    shutil.copyfile(WISSEN / "konnektor" / "mcp.php", dienst / "mcp.php")
    shutil.copyfile(WISSEN / "konnektor" / "htaccess", dienst / ".htaccess")
    return {"intern/wissen": intern, "dienst/wissen": dienst}


def module_versionieren(intern):
    """Hängt an alle lokalen Importe in js/*.js die gemeinsame Kennung ?v=<sha256[:8] aller Module> an.
    Ein Modul hat so je Stand genau eine Adresse; ändert sich ein Modul, ändern sich alle Importe
    und damit auch haupt.js (und dessen Kennung im HTML)."""
    js = Path(intern) / "js"
    if not js.is_dir():
        return
    dateien = sorted(js.glob("*.js"))
    h = hashlib.sha256()
    for p in dateien:
        h.update(p.name.encode() + b"\0" + p.read_bytes())
    v = h.hexdigest()[:8]
    muster = re.compile(r"""((?:from|import)\s*)(['"])(\./[A-Za-z0-9_.-]+\.js)\2""")
    for p in dateien:
        t = p.read_text(encoding="utf-8")
        neu = muster.sub(lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}?v={v}{m.group(2)}", t)
        if neu != t:
            p.write_text(neu, encoding="utf-8", newline="")


def versionieren(html, basis):
    """Hängt an lokale src/href auf .js/.css die Kennung ?v=<sha256[:8]> der Datei an."""
    basis = Path(basis)

    def ersetze(m):
        adresse = m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:|^//", adresse, re.I) or "?" in adresse:
            return m.group(0)
        datei = basis / adresse
        if not datei.is_file():
            return m.group(0)
        return f'{m.group(1)}"{adresse}?v={hashlib.sha256(datei.read_bytes()).hexdigest()[:8]}"'

    return re.sub(r'((?:src|href)=)"([^"]+\.(?:js|css))"', ersetze, html)


def _md5_lokal(ordner):
    aus = {}
    for p in sorted(Path(ordner).rglob("*")):
        if p.is_file():
            aus[p.relative_to(ordner).as_posix()] = hashlib.md5(p.read_bytes()).hexdigest()
    return aus


def _zugang():
    pfad = os.environ.get("WISSEN_DEPLOY", DEPLOY)
    z = json.load(open(pfad, encoding="utf-8"))
    return z["host"], os.path.expanduser(z["schluessel"]), z["docroot"].rstrip("/")


def _tar(inhalt):
    """inhalt: {arcname-Präfix: lokaler Ordner}; liefert tar.gz als Bytes."""
    puffer = io.BytesIO()
    with tarfile.open(fileobj=puffer, mode="w:gz") as t:
        for prefix, ordner in inhalt.items():
            for p in sorted(Path(ordner).rglob("*")):
                info = t.gettarinfo(str(p), arcname=f"{prefix}/{p.relative_to(ordner).as_posix()}")
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                if p.is_file():
                    with open(p, "rb") as f:
                        t.addfile(info, f)
                else:
                    t.addfile(info)
    return puffer.getvalue()


INTERN_QUELLE = "intern_quelle/index.html"


def _git_wurzel():
    return WISSEN.parent


def _intern_start_vorbereiten():
    """Liefert (md5 der Version in git HEAD, Bytes der Arbeitskopie mit LF) für intern_quelle/index.html."""
    wurzel = _git_wurzel()
    kopf = subprocess.run(["git", "show", f"HEAD:{INTERN_QUELLE}"], cwd=wurzel, capture_output=True, check=True).stdout
    neu = (wurzel / INTERN_QUELLE).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.md5(kopf).hexdigest(), neu


def intern_start_befehl(docroot, stage, md5_erwartet):
    """Shell-Teil: ersetzt <docroot>/intern/index.html aus <stage>/intern_start/index.html, aber nur wenn die
    Livedatei die erwartete md5 hat (sonst Rückgabe 3, nichts geändert); Sicherung nach index.html.vor_wissen."""
    d = f"{docroot}/intern/index.html"
    return (f"if [ \"$(md5sum {d} | cut -d' ' -f1)\" != \"{md5_erwartet}\" ]; then "
            f"echo 'ABBRUCH intern/index.html weicht von git HEAD ab (live geändert)'; exit 3; fi")


def intern_start_ersetzen(docroot, stage):
    d = f"{docroot}/intern/index.html"
    return (f"cp -a {d} {d}.vor_wissen; cp {stage}/intern_start/index.html {d}.neu; chmod 644 {d}.neu; "
            f"mv {d}.neu {d}; echo INTERN-START ersetzt")


def hochladen(beispiele=False, intern_start=False):
    host, schluessel, docroot = _zugang()
    BAU.mkdir(exist_ok=True)
    ordner = bauen(BAU)
    inhalt = {"intern": ordner["intern/wissen"], "dienst": ordner["dienst/wissen"]}
    if beispiele:
        inhalt["beispiele"] = WISSEN / "beispiele"
    s = "$HOME/wissen_stage"
    teile = []
    if intern_start:
        md5, neu = _intern_start_vorbereiten()
        start = BAU / "intern_start"
        start.mkdir(exist_ok=True)
        (start / "index.html").write_bytes(neu)
        inhalt["intern_start"] = start
        teile.append(intern_start_befehl(docroot, s, md5))   # Wächter zuerst: bei Abweichung wird nichts geändert
    pakete = _tar(inhalt)
    teile.append(f"set -e; rm -rf {s}; mkdir -p {s}; tar -xzf - -C {s}")
    if intern_start:
        teile.append(intern_start_ersetzen(docroot, s))
    for name, rel in (("intern", "intern/wissen"), ("dienst", "dienst/wissen")):
        d = f"{docroot}/{rel}"
        teile.append(
            f"rm -rf {d}.tmp; mkdir -p {d}.tmp; cp -a {s}/{name}/. {d}.tmp/; "
            f"find {d}.tmp -type d -exec chmod 755 {{}} +; find {d}.tmp -type f -exec chmod 644 {{}} +; "
            f"rm -rf {d}.alt; if [ -e {d} ]; then mv {d} {d}.alt; fi; mv {d}.tmp {d}; rm -rf {d}.alt")
    teile.append("for x in knoten medien papierkorb; do mkdir -p $HOME/wissen/$x; done; "
                 "chmod 700 $HOME/wissen $HOME/wissen/knoten $HOME/wissen/medien $HOME/wissen/papierkorb")
    if beispiele:
        teile.append(f"if ! ls $HOME/wissen/knoten/*.md >/dev/null 2>&1; then cp {s}/beispiele/*.md $HOME/wissen/knoten/; "
                     "chmod 600 $HOME/wissen/knoten/*.md; echo BEISPIELE kopiert; else echo BEISPIELE schon Knoten vorhanden; fi")
    teile.append(f"rm -rf {s}")
    for name, rel in (("intern", "intern/wissen"), ("dienst", "dienst/wissen")):
        teile.append(f"echo ==={name}; (cd {docroot}/{rel} && find . -type f -exec md5sum {{}} +)")
    befehl = "; ".join(teile)
    r = subprocess.run(["ssh", "-i", schluessel, "-o", "BatchMode=yes", host, befehl],
                       input=pakete, capture_output=True)
    aus = r.stdout.decode("utf-8", "replace")
    if r.returncode != 0:
        print(aus)
        print(r.stderr.decode("utf-8", "replace"))
        sys.exit(f"Hochladen fehlgeschlagen (Rückgabe {r.returncode})")
    fern, kopf = {"intern": {}, "dienst": {}}, None
    for z in aus.splitlines():
        m = re.match(r"^===(\w+)$", z)
        if m:
            kopf = m.group(1)
        elif kopf and (mm := re.match(r"^([0-9a-f]{32})\s+\*?\./(.*)$", z)):
            fern[kopf][mm.group(2)] = mm.group(1)
        elif not kopf and z.strip():
            print(z)
    abweichungen = 0
    for name, lokal_ordner in (("intern", ordner["intern/wissen"]), ("dienst", ordner["dienst/wissen"])):
        lokal = _md5_lokal(lokal_ordner)
        for datei in sorted(set(lokal) | set(fern[name])):
            if lokal.get(datei) != fern[name].get(datei):
                abweichungen += 1
                print(f"ABWEICHUNG {name}/{datei}: lokal {lokal.get(datei)} fern {fern[name].get(datei)}")
        print(f"{name}: {len(lokal)} Dateien lokal, {len(fern[name])} fern")
    if abweichungen:
        sys.exit(f"{abweichungen} Abweichungen")
    print("md5-Vergleich ohne Abweichung")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["bauen"]:
        BAU.mkdir(exist_ok=True)
        for k, v in bauen(BAU).items():
            print(k, "->", v)
    elif a[:1] == ["hochladen"]:
        hochladen(beispiele="--beispiele" in a, intern_start="--intern-start" in a)
    else:
        sys.exit(__doc__)
