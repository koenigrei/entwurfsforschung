"""Lokales Werkzeug des Wissensmanagements: richtet das lokale Repo samt Analyse-Umgebung ein und holt die Sammlung vom Server.
Aufruf: python wissen/werkzeuge/wissen.py einrichten | holen | analyse | hochladen [--ziel PFAD] [--trocken]
holen: genau eine SSH-Verbindung (Zugang wie hochladen.py), tar der Daten nach <ziel>/daten/, Commit "Stand JJJJ-MM-TT hh:mm" bei Änderung.
konnektor_schluessel.txt wird nie geholt. Das lokale Repo bekommt nie ein Remote.
analyse: liest <ziel>/daten/wissen/knoten/*.md (knoten_lesen: Kopf wie die PHP-Bibliothek ihn schreibt, einfache Lesefunktion),
führt Verbindungen aus Kopf und [[Wikilinks]] beider Richtungen zusammen (analyse_eingabe) und schreibt sie als <ziel>/auswertung/knoten_eingabe.json
(Übergabe an wissen_analyse.py; die Datei wird nach dem Lauf gelöscht). wissen_analyse.py läuft mit dem Python 3.12 der .venv bei niedriger Priorität
(BELOW_NORMAL_PRIORITY_CLASS), lädt das Sprachmodell lokal und schreibt <ziel>/auswertung/analyse.json und entwurf.json. Ausgabe: nur Zahlen.
hochladen: liest <ziel>/auswertung/entwurf.json (von Claude ausgefüllt), lässt Einträge mit verwerfen:true weg und bricht bei leerer begruendung
(Vorschläge; bei Gründen auch leerem wert; Gruppen nie) mit der Zahl der Fälle ab, ohne etwas zu senden. Schickt die Vorschläge (je 200) und die Ansicht "thematisch"
(Positionen aus entwurf.json oder analyse.json, Gruppen) als JSON-RPC an den Konnektor (WISSEN_MCP_URL, sonst entwurfsforschung.de/dienst/wissen/mcp.php),
Schlüssel aus kopfzeilen.schluessel_lesen(), nie ausgegeben. Kein Wiederholen bei Fehlern; --trocken prüft nur.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 17.12.2026 · CC BY 4.0
"""
import argparse, datetime, io, json, os, re, shutil, subprocess, sys, tarfile, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kopfzeilen  # noqa: E402

ZIEL = r"C:\LocalOnlyData\GitHub\wissen"
MCP_URL = "https://entwurfsforschung.de/dienst/wissen/mcp.php"
MAX_JE_AUFRUF = 200
USER_AGENT = "wissen-werkzeug/1.0"   # Cloudflare vor entwurfsforschung.de antwortet auf Python-urllib/x mit 403
ANFORDERUNGEN = Path(__file__).resolve().parent / "analyse_anforderungen.txt"
ANALYSE_SKRIPT = Path(__file__).resolve().parent / "wissen_analyse.py"
SCHLUESSEL = "wissen/konnektor_schluessel.txt"
GITIGNORE = ".venv/\nauswertung/modell/\ndaten.alt/\ndaten.neu/\n"
FLAGS = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def _git(ziel, *args):
    r = subprocess.run(["git", "-C", str(ziel), *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {args[0]} fehlgeschlagen: {r.stderr.strip()}")
    return r.stdout


def _lauf(cmd, **k):
    r = subprocess.run(cmd, creationflags=FLAGS, **k)
    if r.returncode != 0:
        sys.exit(f"{' '.join(cmd[:3])} fehlgeschlagen (Rückgabe {r.returncode})")


def _repo(ziel):
    """Legt Ordner, git init, .gitignore und ggf. den Erst-Commit an; ändert Vorhandenes nicht."""
    ziel.mkdir(parents=True, exist_ok=True)
    if not (ziel / ".git").exists():
        _git(ziel, "init")
    gi = ziel / ".gitignore"
    if not gi.exists():
        gi.write_text(GITIGNORE, encoding="utf-8")
    if subprocess.run(["git", "-C", str(ziel), "rev-parse", "--verify", "HEAD"], capture_output=True).returncode != 0:
        _git(ziel, "add", ".gitignore")
        _git(ziel, "commit", "-m", "Erster Stand: Repo eingerichtet")


def einrichten(ziel, venv=True, laufen=None):
    """Lokales Repo und (venv=True) Python-3.12-Umgebung mit uv. Idempotent."""
    ziel = Path(ziel)
    laufen = laufen or _lauf
    _repo(ziel)
    if venv:
        if not (ziel / ".venv" / "pyvenv.cfg").exists():
            laufen(["uv", "venv", "--python", "3.12", ".venv"], cwd=str(ziel))
        laufen(["uv", "pip", "install", "--python", str(ziel / ".venv"), "-r", str(ANFORDERUNGEN)], cwd=str(ziel))


def _ssh_tar():
    """Eine SSH-Verbindung: tar.gz von ~/wissen (ohne Schlüsseldatei) als Bytes."""
    import hochladen
    host, schluessel, _ = hochladen._zugang()
    befehl = f"tar -czf - --exclude={SCHLUESSEL} -C ~ wissen"
    r = subprocess.run(["ssh", "-i", schluessel, "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", host, befehl],
                       capture_output=True, creationflags=FLAGS)
    if r.returncode != 0:
        sys.exit(f"Holen fehlgeschlagen (Rückgabe {r.returncode}): {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def _entpacken(daten, ziel):
    """Entpackt in ein leeres Verzeichnis; lehnt unsichere Mitglieder ab, lässt die Schlüsseldatei weg."""
    try:
        t = tarfile.open(fileobj=io.BytesIO(daten), mode="r:gz")
    except (tarfile.TarError, EOFError, OSError) as e:
        sys.exit(f"Holen: Archiv unlesbar ({e})")
    with t:
        wurzel = ziel.resolve()
        for m in t.getmembers():
            n = m.name.replace("\\", "/")
            teile = n.split("/")
            if n.startswith("/") or ".." in teile or (len(n) > 1 and n[1] == ":") or m.issym() or m.islnk() or not (m.isfile() or m.isdir()):
                sys.exit(f"Holen: unsicheres Archivmitglied abgelehnt: {n!r}")
            if n.rstrip("/") == SCHLUESSEL:
                continue
            ziel_pfad = (wurzel / n).resolve()
            if wurzel != ziel_pfad and wurzel not in ziel_pfad.parents:
                sys.exit(f"Holen: Pfad außerhalb des Ziels abgelehnt: {n!r}")
            if m.isdir():
                ziel_pfad.mkdir(parents=True, exist_ok=True)
            else:
                ziel_pfad.parent.mkdir(parents=True, exist_ok=True)
                with t.extractfile(m) as q, open(ziel_pfad, "wb") as z:
                    shutil.copyfileobj(q, z)


def holen(ziel, ssh_befehl=None):
    """ssh_befehl: Funktion ohne Argumente, die die tar.gz-Bytes liefert (Tests); Standard: eine echte SSH-Verbindung."""
    ziel = Path(ziel)
    _repo(ziel)
    daten = (ssh_befehl or _ssh_tar)()
    neu, alt, alt_alt = ziel / "daten.neu", ziel / "daten", ziel / "daten.alt"
    shutil.rmtree(neu, ignore_errors=True)
    shutil.rmtree(alt_alt, ignore_errors=True)   # Rest eines früheren Laufs
    neu.mkdir()
    try:
        _entpacken(daten, neu)
        if alt.exists():
            try:
                alt.rename(alt_alt)
            except OSError as e:
                sys.exit(f"Holen: Der alte Ordner daten/ lässt sich nicht verschieben (geöffnet?): {e}. Nichts geändert.")
        try:
            neu.rename(alt)
        except OSError as e:
            if alt_alt.exists():
                try:
                    alt_alt.rename(alt)
                except OSError as e2:
                    sys.exit(f"Holen: Austausch fehlgeschlagen ({e}) und Rückgabe misslungen ({e2}); alter Stand liegt in daten.alt.")
            sys.exit(f"Holen: Der neue Stand lässt sich nicht an die Stelle von daten/ setzen: {e}. Alter Stand wiederhergestellt.")
    finally:
        shutil.rmtree(neu, ignore_errors=True)
    if alt_alt.exists():
        shutil.rmtree(alt_alt, ignore_errors=True)
        if alt_alt.exists():
            print("Warnung: daten.alt konnte nicht gelöscht werden; wird beim nächsten Lauf entfernt.", file=sys.stderr)
    _git(ziel, "add", "-A")
    if _git(ziel, "status", "--porcelain").strip():
        _git(ziel, "commit", "-m", "Stand " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
        print("Neuer Stand committet.")
    else:
        print("Keine Änderung.")


# ---- Knoten lesen ----

_KV = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:[ \t]+(.*))?$")
_WIKI = re.compile(r"\[\[([a-z0-9_]{1,80})(?:\|([^\]\n]*))?\]\]")


def _wert(roh):
    """Ein Kopfwert: JSON-Text, 'einfacher' Text, JSON-Liste/Abbildung, Flussliste [a, "b"], sonst Text ohne Kommentar; true/false/null."""
    t = roh.strip()
    if not t:
        return ""
    if t[0] == '"':
        m = re.match(r'"(?:[^"\\]|\\.)*"', t)
        try:
            return json.loads(m.group(0)) if m else t
        except ValueError:
            return t
    if t[0] == "'":
        m = re.match(r"'((?:[^']|'')*)'", t)
        return m.group(1).replace("''", "'") if m else t
    if t[0] in "[{":
        try:
            return json.loads(t)
        except ValueError:
            pass
        if t[0] == "[" and "]" in t:
            teile = re.findall(r'[ \t]*(?:"(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\'|[^,\]]+)', t[1:t.rindex("]")])
            return [_wert(x) for x in (p.strip() for p in teile) if x]
        return t
    t = re.split(r"[ \t]+#", t, maxsplit=1)[0].rstrip()
    return {"true": True, "false": False, "null": None, "~": None}.get(t.lower(), t)


def _kopf_lesen(zeilen):
    kopf, schluessel, eintrag = {}, None, None
    for z in zeilen:
        ohne = z.lstrip(" \t")
        if not ohne or ohne[0] == "#":
            continue
        einzug = len(z) - len(ohne)
        if einzug == 0 and not ohne.startswith("-"):
            m = _KV.match(ohne)
            if m:
                schluessel, eintrag = None, None
                if (m.group(2) or "").strip() == "":
                    kopf[m.group(1)] = []
                    schluessel = m.group(1)
                else:
                    kopf[m.group(1)] = _wert(m.group(2))
            continue
        if schluessel is None:
            continue
        if ohne.startswith("-"):
            inhalt = ohne[1:].strip()
            m = _KV.match(inhalt)
            if inhalt[:1] in "{[\"'" and inhalt:
                eintrag = None
                kopf[schluessel].append(_wert(inhalt))
            elif m:
                eintrag = {m.group(1): _wert(m.group(2) or "")}
                kopf[schluessel].append(eintrag)
            else:
                eintrag = None
                kopf[schluessel].append(_wert(inhalt))
        elif eintrag is not None:
            m = _KV.match(ohne)
            if m:
                eintrag[m.group(1)] = _wert(m.group(2) or "")
    return kopf


def knoten_lesen(text, dateiname):
    """Liest eine Knotendatei: {id, titel, typ, tags, bearbeitet, kopf_verbindungen, links, text}. Ohne Kopf ist alles Text."""
    text = text[1:] if text.startswith("\ufeff") else text
    kopf, rumpf = {}, text
    m = re.match(r"---[ \t]*\r?\n", text)
    if m:
        zeilen = text[m.end():].split("\n")
        for i, z in enumerate(zeilen):
            if z.rstrip("\r \t") == "---":
                kopf = _kopf_lesen([x.rstrip("\r") for x in zeilen[:i]])
                rumpf = "\n".join(zeilen[i + 1:])
                break
    tags = kopf.get("tags", [])
    tags = [str(t) for t in tags] if isinstance(tags, list) else ([str(tags)] if tags else [])
    ver = [v for v in (kopf.get("verbindungen") or []) if isinstance(v, dict) and isinstance(v.get("ziel"), str)] if isinstance(kopf.get("verbindungen"), list) else []
    links = []
    for i in _WIKI.findall(rumpf):
        if i[0] not in links:
            links.append(i[0])
    nid = kopf.get("id") if isinstance(kopf.get("id"), str) and kopf.get("id") else Path(dateiname).stem
    return {"id": nid, "titel": str(kopf.get("titel") or nid), "typ": str(kopf.get("typ") or ""), "tags": tags,
            "bearbeitet": kopf.get("bearbeitet") is not False, "kopf_verbindungen": ver, "links": links, "text": rumpf}


def knoten_laden(ziel):
    ordner = Path(ziel) / "daten" / "wissen" / "knoten"
    return [knoten_lesen(p.read_text(encoding="utf-8", errors="replace"), p.name) for p in sorted(ordner.glob("*.md"))]


def analyse_eingabe(roh):
    """Führt Kopf-Verbindungen und Wikilinks beider Richtungen je Paar zusammen (ein Grund in irgendeiner Richtung zählt für beide);
    Wikilinks im Text werden durch den Titel des Ziels ersetzt. Unbekannte und eigene Ziele fallen weg."""
    titel = {k["id"]: k["titel"] for k in roh}
    paare = {}
    for k in roh:
        a = k["id"]
        eintraege = [(v["ziel"], str(v.get("begruendung") or "").strip()) for v in k["kopf_verbindungen"]] + [(z, "") for z in k["links"]]
        for z, g in eintraege:
            if z == a or z not in titel:
                continue
            p = tuple(sorted((a, z)))
            if g and not paare.get(p):
                paare[p] = g
            else:
                paare.setdefault(p, "")
    aus = []
    for k in roh:
        a = k["id"]
        kanten = sorted(({"ziel": (q[1] if q[0] == a else q[0]), "begruendung": g} for q, g in paare.items() if a in q), key=lambda x: x["ziel"])
        text = _WIKI.sub(lambda m: titel.get(m.group(1)) or m.group(2) or m.group(1), k["text"])
        aus.append({"id": a, "titel": k["titel"], "typ": k["typ"], "tags": k["tags"], "text": text,
                    "verbindungen": [x["ziel"] for x in kanten], "kanten": kanten, "bearbeitet": k["bearbeitet"]})
    return aus


def analyse(ziel, venv_python=None, laufen=None):
    """Liest die Knoten, übergibt sie per JSON-Datei an wissen_analyse.py (.venv, niedrige Priorität), druckt nur Zahlen."""
    ziel = Path(ziel)
    py = Path(venv_python) if venv_python else ziel / ".venv" / "Scripts" / "python.exe"
    if not py.exists():
        py = ziel / ".venv" / "bin" / "python"
    if not py.exists():
        sys.exit("Analyse-Umgebung fehlt: erst 'wissen.py einrichten' ausführen.")
    knoten = analyse_eingabe(knoten_laden(ziel))
    aus = ziel / "auswertung"
    aus.mkdir(parents=True, exist_ok=True)
    eingabe = aus / "knoten_eingabe.json"
    vs = ziel / "daten" / "wissen" / "vorschlaege.json"   # lokale Kopie; daraus ignoriert die Analyse abgelehnte Gründe
    eingabe.write_text(json.dumps(knoten, ensure_ascii=False), encoding="utf-8")
    try:
        (laufen or _lauf)([str(py), str(ANALYSE_SKRIPT), "--eingabe", str(eingabe), "--analyse", str(aus / "analyse.json"),
                           "--entwurf", str(aus / "entwurf.json"), "--modell", str(aus / "modell")]
                          + (["--vorschlaege", str(vs)] if vs.is_file() else []))
    finally:
        eingabe.unlink(missing_ok=True)


# ---- Hochladen ----

def _ist_zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def entwurf_pruefen(entwurf):
    """Gibt (vorschlaege, gruppen, unvollstaendig) zurück. Alle Listen des Entwurfs außer gruppen enthalten Vorschläge (art, knoten, ...);
    verwerfen:true fällt weg. Unvollständig: leere begruendung, bei grund auch leerer wert. Ohne numerische staerke gilt quelle claude."""
    vs, gr, offen = [], [], 0
    for name, liste in entwurf.items():
        if not isinstance(liste, list):
            continue
        for e in liste:
            if not isinstance(e, dict) or e.get("verwerfen") is True:
                continue
            if name == "gruppen":   # Gruppen sind keine Vorschläge: Name und Begründung dürfen leer sein
                gr.append({"name": e.get("name") if isinstance(e.get("name"), str) else "", "knoten": e.get("knoten") or []})
                continue
            begr = e.get("begruendung")
            leer = not (isinstance(begr, str) and begr.strip())
            wert = e.get("wert")
            if leer or (e.get("art") == "grund" and not (isinstance(wert, str) and wert.strip())):
                offen += 1
                continue
            v = {"art": e.get("art"), "knoten": e.get("knoten"), "begruendung": begr.strip(),
                 "quelle": "analyse" if _ist_zahl(e.get("staerke")) else "claude"}
            if isinstance(wert, str) and wert.strip():
                v["wert"] = wert.strip()
            if _ist_zahl(e.get("staerke")):
                v["staerke"] = e["staerke"]
            vs.append(v)
    return vs, gr, offen


def _aufruf(url, schluessel, werkzeug, argumente):
    """Ein JSON-RPC-Aufruf tools/call. Gibt das Ergebnis (structuredContent) zurück; bei Fehlern RuntimeError ohne Kopfzeilen oder Schlüssel."""
    koerper = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": werkzeug, "arguments": argumente}}).encode("utf-8")
    anfrage = urllib.request.Request(url, data=koerper, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + schluessel,
                                              "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(anfrage, timeout=30) as r:
            antwort = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        hinweis = " (Cloudflare blockiert die Anfrage möglicherweise)" if e.code == 403 else ""
        raise RuntimeError(f"Server antwortet mit HTTP {e.code}{hinweis}") from None
    except (urllib.error.URLError, OSError, ValueError):
        raise RuntimeError("Keine brauchbare Antwort vom Server (Netzwerkfehler)") from None
    if not isinstance(antwort, dict) or "error" in antwort:
        raise RuntimeError("Der Server lehnt den Aufruf ab")
    erg = antwort.get("result") or {}
    if erg.get("isError"):
        text = " ".join(c.get("text", "") for c in erg.get("content", []) if isinstance(c, dict))
        raise RuntimeError("Der Server meldet: " + text[:300])
    return erg.get("structuredContent") or {}


def hochladen(ziel, trocken=False, url=None):
    """Prüft den Entwurf und sendet Vorschläge sowie die Ansicht 'thematisch'. Druckt nur Zahlen und Gründe, nie den Schlüssel."""
    ziel = Path(ziel)
    pfad = ziel / "auswertung" / "entwurf.json"
    try:
        entwurf = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        sys.exit("Entwurf fehlt oder ist unlesbar: erst 'wissen.py analyse' ausführen und den Entwurf ausfüllen.")
    if not isinstance(entwurf, dict):
        sys.exit("Entwurf hat ein unerwartetes Format.")
    vs, gr, unvollstaendig = entwurf_pruefen(entwurf)
    if unvollstaendig:
        sys.exit(f"Abbruch: {unvollstaendig} Einträge ohne Begründung (bei Gründen: ohne Grund). Nichts gesendet.")
    positionen = entwurf.get("positionen")
    if not isinstance(positionen, dict):
        try:
            positionen = json.loads((ziel / "auswertung" / "analyse.json").read_text(encoding="utf-8")).get("positionen")
        except (OSError, ValueError):
            positionen = None
    positionen = positionen if isinstance(positionen, dict) else {}
    print(f"Geprüft: {len(vs)} Vorschläge, {len(positionen)} Positionen, {len(gr)} Gruppen.")
    if trocken:
        print("Trocken: nichts gesendet.")
        return
    if not vs and not positionen:
        print("Nichts zu senden.")
        return
    try:
        schluessel = kopfzeilen.schluessel_lesen()
    except RuntimeError as e:
        sys.exit(str(e))
    url = url or os.environ.get("WISSEN_MCP_URL") or MCP_URL
    neu, uebersprungen, gesendet = 0, [], 0
    try:
        for i in range(0, len(vs), MAX_JE_AUFRUF):
            erg = _aufruf(url, schluessel, "vorschlaege_einreichen", {"vorschlaege": vs[i:i + MAX_JE_AUFRUF]})
            neu += int(erg.get("neu") or 0)
            uebersprungen += [{"index": i + int(u.get("index", 0)), "grund": str(u.get("grund", ""))} for u in erg.get("uebersprungen") or [] if isinstance(u, dict)]
            gesendet = min(i + MAX_JE_AUFRUF, len(vs))
    except RuntimeError as e:
        print(f"neu: {neu}, uebersprungen: {len(uebersprungen)}")
        sys.exit(f"Fehler beim Senden der Vorschläge: {e}. Davon angekommen: {gesendet} von {len(vs)} gesendeten, {neu} neu. Ansicht nicht gesendet. Kein Wiederholen.")
    print(f"neu: {neu}")
    print(f"uebersprungen: {len(uebersprungen)}")
    for gruende, n in sorted({g: sum(1 for u in uebersprungen if u["grund"] == g) for g in {u["grund"] for u in uebersprungen}}.items()):
        print(f"  {n} x {gruende}")
    if positionen:
        try:
            _aufruf(url, schluessel, "thematische_ansicht_setzen", {"positionen": positionen, "gruppen": gr})
        except RuntimeError as e:
            sys.exit(f"Fehler beim Setzen der Ansicht: {e}. Die Vorschläge sind angekommen (neu {neu}). Kein Wiederholen.")
    print(f"positionen: {len(positionen)}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("befehl", choices=["einrichten", "holen", "analyse", "hochladen"])
    p.add_argument("--ziel", default=ZIEL)
    p.add_argument("--trocken", action="store_true", help="hochladen: nur prüfen")
    a = p.parse_args(argv)
    if a.befehl == "hochladen":
        hochladen(a.ziel, trocken=a.trocken)
    else:
        {"einrichten": einrichten, "holen": holen, "analyse": analyse}[a.befehl](a.ziel)


if __name__ == "__main__":
    main()
