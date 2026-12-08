"""Nummernregister einer Reihe von Arbeitspapieren: Nummern anzeigen, die nächste vergeben, Einträge nachtragen.

Aus der Wissensbasis des KI Lab (Skill arbeitspapier-veroeffentlichen) · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von
Anthropic · CC BY 4.0. Das Register ist register.json neben diesem Skript, oder die Datei in der Umgebungsvariable
NUMMER_REGISTER bzw. nach --register. Je Reihe gibt es genau ein Register: Arbeiten mehrere Projekte an derselben Reihe, zeigen
alle auf dieselbe Datei. Den Namen der Reihe dort unter "reihe" eintragen.

Neue Version eines Papiers: python nummer.py setze JJJJ-NN --version 1.1 --doi <neue Versions-DOI> --datum <JJJJ-MM-TT>
("datum" ist nach der Veröffentlichung das Datum der aktuellen Version; die Nummer bleibt.)

  python nummer.py liste
  python nummer.py naechste                         # zeigt nur, vergibt nichts
  python nummer.py vergib --titel "…" --ort <Ordner> [--doi 10.5281/zenodo.N --zenodo-id N]
  python nummer.py setze 2026-03 --status veröffentlicht --version 1.0 [--concept-doi … --datum JJJJ-MM-TT]

Nummer = Jahr der Vergabe + laufende Nummer in diesem Jahr (JJJJ-NN). „vergib“ schreibt sofort ins Register (Sperrdatei gegen
gleichzeitige Sitzungen); eine vergebene Nummer wird nie neu vergeben, auch nicht für ein zurückgezogenes Papier.
"""
import argparse, datetime, json, os, pathlib, sys, time

HIER = pathlib.Path(__file__).resolve().parent
REG = pathlib.Path(os.environ.get("NUMMER_REGISTER") or HIER / "register.json")
SPERRE = REG.with_suffix(".lock")
STATUS = ("reserviert", "veröffentlicht", "zurückgezogen")


def laden():
    r = json.loads(REG.read_text(encoding="utf-8"))
    if "z. B." in r.get("reihe", "") or not r.get("reihe"):
        print(f"Warnung: In {REG} steht noch kein Name der Reihe (Feld \"reihe\").", file=sys.stderr)
    return r


def speichern(r):
    tmp = REG.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, REG)


class Sperre:
    def __enter__(self):
        for _ in range(100):
            try:
                self.fd = os.open(SPERRE, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                if time.time() - SPERRE.stat().st_mtime > 120:   # verwaiste Sperre
                    SPERRE.unlink(missing_ok=True)
                time.sleep(0.1)
        sys.exit("Register gesperrt (register.lock) – später erneut versuchen")

    def __exit__(self, *a):
        os.close(self.fd)
        SPERRE.unlink(missing_ok=True)


def naechste(r, jahr):
    n = [int(e["nummer"].split("-")[1]) for e in r["eintraege"] if e["nummer"].startswith(f"{jahr}-")]
    return f"{jahr}-{(max(n) + 1 if n else 1):02d}"


def main():
    global REG, SPERRE
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", help="Pfad des Registers (sonst NUMMER_REGISTER oder register.json neben dem Skript)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("liste")
    sub.add_parser("naechste")
    v = sub.add_parser("vergib")
    v.add_argument("--titel", required=True); v.add_argument("--ort", required=True)
    v.add_argument("--doi", default=""); v.add_argument("--zenodo-id", type=int, default=None)
    s = sub.add_parser("setze")
    s.add_argument("nummer")
    for f in ("status", "version", "doi", "concept-doi", "datum", "titel", "ort", "hinweis"):
        s.add_argument("--" + f)
    s.add_argument("--zenodo-id", type=int)
    a = ap.parse_args()
    if a.register:
        REG = pathlib.Path(a.register); SPERRE = REG.with_suffix(".lock")
    jahr = datetime.date.today().year

    if a.cmd == "liste":
        r = laden()
        for e in r["eintraege"]:
            print(f"{r['reihe']} No. {e['nummer']} · {e['status']:<14} · v{e['version'] or '–':<4} · {e['doi'] or 'ohne DOI'} · {e['titel'][:80]}")
        print("nächste freie Nummer:", naechste(r, jahr))
        return
    if a.cmd == "naechste":
        print(naechste(laden(), jahr))
        return
    with Sperre():
        r = laden()
        if a.cmd == "vergib":
            if any(e["titel"] == a.titel for e in r["eintraege"]):
                sys.exit("Titel ist schon im Register – keine zweite Nummer vergeben")
            nr = naechste(r, jahr)
            r["eintraege"].append({"nummer": nr, "titel": a.titel, "doi": a.doi, "concept_doi": "", "zenodo_id": a.zenodo_id,
                                   "status": "reserviert", "version": "", "datum": datetime.date.today().isoformat(),
                                   "ort": a.ort, "hinweis": ""})
            speichern(r)
            print(nr)
        else:
            e = next((e for e in r["eintraege"] if e["nummer"] == a.nummer), None)
            if e is None:
                sys.exit(f"Nummer {a.nummer} nicht im Register")
            if a.status and a.status not in STATUS:
                sys.exit(f"Status muss einer von {STATUS} sein")
            for k in ("status", "version", "doi", "concept_doi", "datum", "titel", "ort", "hinweis", "zenodo_id"):
                w = getattr(a, k)
                if w is not None:
                    e[k] = w
            speichern(r)
            print(json.dumps(e, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
