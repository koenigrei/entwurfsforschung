"""Jede Zahl einer Erklärseite (HTML) muss im Artikel stehen.

Aus der Wissensbasis des KI Lab (Skill arbeitspapier-erklaeren) · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von
Anthropic · CC BY 4.0.

  python zahlen_pruefen.py <index.html> <artikel.md> [<literatur.bib> …]

Gibt die Zahlen der Seite aus, die in keiner der Artikeldateien vorkommen (mit Häufigkeit), und endet dann mit Fehlercode 1.
Übrig bleiben dürfen nur Datumsangaben und Bruchstücke von DOIs; jede andere gemeldete Zahl im Artikel nachsehen und auf der Seite
berichtigen. Gleich behandelt werden: Dezimalkomma und Dezimalpunkt, Tausendertrenner (Punkt, Komma, schmales Leerzeichen) und
typografische Minus- und Leerzeichen. Ein Minuszeichen auf der Seite muss auch im Artikel stehen; eine Zahl ohne Vorzeichen darf im
Artikel ein Minus haben („3,2 Punkte weniger“ zu „−3.2“).
"""
import html, re, sys

ZAHL = re.compile(r"(?:(?<![\w.,])-)?\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?(?![\d])|(?:(?<![\w.,])-)?\d+(?:[.,]\d+)?")


def norm(s):
    for a, b in (("−", "-"), ("–", "-"), (" ", ""), (" ", ""), (" ", " ")):
        s = s.replace(a, b)
    return s


def formen(z):
    """Alle Schreibweisen einer Zahl: 1.234,5 / 1,234.5 / 1234.5 / 1234,5 (nur Ziffernfolge mit genau einem Dezimaltrenner)."""
    v, z = ("-", z[1:]) if z.startswith("-") else ("", z)
    f = {z}
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", z):                       # nur Tausender: 40.181 / 40,181 → 40181
        f.add(re.sub(r"[.,]", "", z))
    m = re.fullmatch(r"(\d{1,3}(?:[.,]\d{3})+)([.,])(\d+)", z)           # Tausender und Dezimalstellen
    if m:
        f.add(re.sub(r"[.,]", "", m.group(1)) + "." + m.group(3))
    m = re.fullmatch(r"(\d+)[.,](\d+)", z)
    if m:
        f.add(m.group(1) + "." + m.group(2))
    return {v + x for x in f}


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    seite, *artikel = sys.argv[1:]
    t = open(seite, encoding="utf-8").read()
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    t = re.sub(r'(style|class|href|src|width|height|viewBox|d|x|y|cx|cy|r|points|transform|aria-[a-z]+|data-[a-z]+)="[^"]*"', " ", t)
    t = norm(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    a = norm(" ".join(open(f, encoding="utf-8").read() for f in artikel))
    A = set()
    for z in ZAHL.findall(a):
        f = formen(z)
        A |= f | {x.lstrip("-") for x in f}                              # Seite ohne Vorzeichen darf zu einem Minus im Artikel passen
    fehlt = {}
    for z in ZAHL.findall(t):
        if not formen(z) & A:
            fehlt[z] = fehlt.get(z, 0) + 1
    print("Zahlen nicht im Artikel:", fehlt)
    sys.exit(1 if fehlt else 0)


if __name__ == "__main__":
    main()
