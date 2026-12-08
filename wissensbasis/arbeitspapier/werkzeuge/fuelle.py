"""Zahlen aus der Ergebnisdatei in das Manuskript setzen, damit keine Zahl abgetippt wird.

Aus der Wissensbasis des KI Lab (Skill arbeitspapier-schreiben) · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von
Anthropic · CC BY 4.0.

  python fuelle.py artikel.vorlage.md ergebnisse.json artikel.md

In artikel.vorlage.md stehen statt Zahlen Platzhalter mit dem Pfad in der Ergebnisdatei, wahlweise mit Format:
  {{n_gebiete}}            → 40181
  {{h1.pp10:.1f}}          → 4.6        (Python-Formatangabe nach dem Doppelpunkt)
  {{h1.ki_unten:.1f}}      → 3.8
  {{faelle.0.name}}        → Listen mit Index
Dezimalkomma für deutsche Texte: {{h1.pp10:.1f|de}} → 4,6 ; Tausenderpunkt: {{n_gebiete:,|de}} → 40.181

Man schreibt und überarbeitet nur artikel.vorlage.md; artikel.md entsteht immer neu und wird nicht von Hand geändert. Fehlt ein
Pfad in der Ergebnisdatei oder bleibt ein Platzhalter übrig, bricht das Skript mit Fehlercode 1 ab.
"""
import json, re, sys

MUSTER = re.compile(r"\{\{\s*([\w.\-]+)\s*(?::([^}|]*))?\s*(?:\|\s*(de))?\s*\}\}")


def wert(daten, pfad):
    x = daten
    for teil in pfad.split("."):
        if isinstance(x, list) and teil.isdigit() and int(teil) < len(x):
            x = x[int(teil)]
        elif isinstance(x, dict) and teil in x:
            x = x[teil]
        else:
            raise KeyError(pfad)
    return x


def deutsch(s):
    return s.replace(",", "\x00").replace(".", ",").replace("\x00", ".")


def fuelle(text, daten):
    fehlt = []

    def ersetze(m):
        pfad, fmt, sprache = m.group(1), m.group(2), m.group(3)
        try:
            x = wert(daten, pfad)
        except KeyError:
            fehlt.append(pfad)
            return m.group(0)
        s = format(x, fmt) if fmt else str(x)
        return deutsch(s) if sprache == "de" else s

    aus = MUSTER.sub(ersetze, text)
    return aus, fehlt


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    vorlage, ergebnisse, ziel = sys.argv[1:]
    text = open(vorlage, encoding="utf-8").read()
    daten = json.load(open(ergebnisse, encoding="utf-8"))
    aus, fehlt = fuelle(text, daten)
    if fehlt:
        sys.exit("Nicht in der Ergebnisdatei: " + ", ".join(sorted(set(fehlt))))
    rest = re.findall(r"\{\{[^}]*\}\}", aus)
    if rest:
        sys.exit("Platzhalter nicht erkannt: " + ", ".join(sorted(set(rest))))
    open(ziel, "w", encoding="utf-8", newline="\n").write(aus)
    print(f"{ziel}: {len(MUSTER.findall(text))} Zahlen eingesetzt")


if __name__ == "__main__":
    main()
