"""Test für wissen/werkzeuge/wissen_analyse.py (analysieren) mit Bag-of-words-Einbetter; kein Modell, nur numpy und scikit-learn.
Aufruf in der Analyse-Umgebung: C:/LocalOnlyData/GitHub/wissen/.venv/Scripts/python.exe -m pytest tests/test_wissen_analyse.py -q
Alle Beispiele sind erfunden.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 17.12.2026 · CC BY 4.0
"""
import math, sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("sklearn")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "wissen" / "werkzeuge"))
import wissen_analyse as wa  # noqa: E402


def bow(texte):
    woerter = sorted({x for t in texte for x in t.lower().split()})
    m = np.zeros((len(texte), max(len(woerter), 1)))
    for i, t in enumerate(texte):
        for x in t.lower().split():
            m[i, woerter.index(x)] += 1
    n = np.linalg.norm(m, axis=1, keepdims=True)
    return m / np.where(n == 0, 1, n)


def kn(i, text, kanten=(), **k):
    return {"id": i, "titel": "T", "typ": "idee", "tags": [], "text": text, "verbindungen": [z for z, _ in kanten],
            "kanten": [{"ziel": z, "begruendung": g} for z, g in kanten], **k}


def endlich(r):
    return all(math.isfinite(c) for p in r["positionen"].values() for c in p)


def test_gleiche_woerter_ohne_verbindung_sind_kandidat():
    r = wa.analysieren([kn("a", "Sonne Mond Sterne"), kn("b", "Sonne Mond Sterne"), kn("c", "Tisch Stuhl")], bow)
    assert [k["knoten"] for k in r["kandidaten"]] == [["a", "b"]]
    assert r["kandidaten"][0]["art"] == "verbindung" and r["kandidaten"][0]["staerke"] > 0.99
    assert r["nachbarn"]["a"][0][0] == "b"


def test_mit_verbindung_kein_kandidat_auch_rueckwaerts():
    for kanten_b in ([], [("a", "")]):
        a = kn("a", "Sonne Mond", [("b", "")] if not kanten_b else [])
        b = kn("b", "Sonne Mond", kanten_b)
        r = wa.analysieren([a, b], bow)
        assert r["kandidaten"] == []


def test_hoechstens_drei_kandidaten_je_knoten():
    r = wa.analysieren([kn(c, "gleich gleich") for c in "abcde"], bow)
    zaehl = {}
    for k in r["kandidaten"]:
        for i in k["knoten"]:
            zaehl[i] = zaehl.get(i, 0) + 1
    assert max(zaehl.values()) <= 3 and len(r["kandidaten"]) >= 5
    assert all(len(v) <= 5 for v in r["nachbarn"].values())


@pytest.mark.parametrize("knoten", [
    [], [kn("a", "x")], [kn("a", "x"), kn("b", "y")], [kn("a", ""), kn("b", "")],
    [kn(c, "genau gleich") for c in "abcdef"], [kn("a", "x"), kn("b", ""), kn("c", "x y")],
])
def test_kleine_und_einseitige_sammlungen(knoten):
    r = wa.analysieren(knoten, bow)
    assert endlich(r) and set(r["positionen"]) == {k["id"] for k in knoten}
    assert sum(len(g["knoten"]) for g in r["gruppen"]) == len(knoten)


def test_positionen_klein():
    assert wa.analysieren([kn("a", "x")], bow)["positionen"] == {"a": [0, 0]}
    assert wa.analysieren([kn("a", "x"), kn("b", "y")], bow)["positionen"] == {"a": [-300, 0], "b": [300, 0]}
    r = wa.analysieren([kn("a", "x"), kn("b", "y"), kn("c", "z w")], bow)
    assert max(abs(c) for p in r["positionen"].values() for c in p) == pytest.approx(600)


def test_ohne_grund():
    knoten = [kn("a", "t1", [("b", "echter Grund"), ("c", ""), ("d", "")]), kn("b", "t2", [("a", "")]),
              kn("c", "t3"), kn("d", "t4", [("a", "")])]
    r = wa.analysieren(knoten, bow)
    assert sorted(map(sorted, r["ohne_grund"])) == [["a", "c"], ["a", "d"]]


def test_gruppen_ab_drei_knoten():
    r = wa.analysieren([kn("a", "Sonne Mond"), kn("b", "Sonne Mond"), kn("c", "Tisch Stuhl"), kn("d", "Tisch Stuhl")], bow)
    assert sorted(sorted(g["knoten"]) for g in r["gruppen"]) == [["a", "b"], ["c", "d"]]
    r2 = wa.analysieren([kn("a", "x"), kn("b", "y")], bow)
    assert len(r2["gruppen"]) == 1


def test_kennzahlen_bruecken_komponenten_eingang():
    knoten = [kn("a", "Sonne Mond"), kn("b", "Sonne Mond", [("a", "")]), kn("m", "Mitte", [("a", ""), ("c", ""), ("e", "")]),
              kn("c", "Tisch Stuhl", [("m", "")]), kn("d", "Tisch Stuhl", [("c", "")]),
              kn("e", "Haus Garten", [("m", "")]), kn("f", "Wolke", bearbeitet=False)]
    r = wa.analysieren(knoten, bow)
    k = r["kennzahlen"]
    assert k["ohne_verbindung"] == ["f"] and k["komponenten"] == 2 and "m" in k["bruecken"]
    assert r["eingang"] == ["f"]


def test_einbettungstext_ohne_markdown():
    t = wa.einbettungstext({"titel": "T", "tags": ["x"], "text": "# Kopf\n**fett** [Link](http://u) `code` - Punkt"})
    assert "#" not in t and "*" not in t and "`" not in t and "http" not in t and "fett" in t and "T" in t and "x" in t


def test_entwurf_einheitliche_eintraege():
    r = wa.analysieren([kn("a", "gleich"), kn("b", "gleich", [("a", "")]), kn("c", "gleich"), kn("d", "anders")], bow)
    e = wa.entwurf(r)
    eintraege = e["kandidaten"] + e["gruende"] + e["gruppen"]
    assert e["kandidaten"] and e["gruende"] and e["gruppen"]
    assert all(x["begruendung"] == "" and x["verwerfen"] is False for x in eintraege)
    assert all(x["name"] == "" for x in e["gruppen"]) and all(x["wert"] == "" for x in e["gruende"])


def test_entwurf_laesst_abgelehnte_gruende_weg(tmp_path):
    import json
    r = wa.analysieren([kn("a", "gleich"), kn("b", "gleich", [("a", "")]), kn("c", "gleich", [("b", "")]), kn("d", "anders")], bow)
    paare = [tuple(sorted(p)) for p in r["ohne_grund"]]
    assert ("a", "b") in paare and ("b", "c") in paare
    vs = tmp_path / "vorschlaege.json"
    vs.write_text(json.dumps([
        {"art": "grund", "knoten": ["b", "a"], "wert": "x", "status": "abgelehnt"},   # Rückrichtung zählt
        {"art": "grund", "knoten": ["b", "c"], "wert": "y", "status": "offen"},       # nicht abgelehnt: bleibt
        {"art": "tag", "knoten": ["c"], "wert": "z", "status": "abgelehnt"},          # anderer Art: egal
    ]), encoding="utf-8")
    ab = wa.abgelehnte_gruende(vs)
    assert ab == {("a", "b")}
    gr = [tuple(sorted(g["knoten"])) for g in wa.entwurf(r, ab)["gruende"]]
    assert ("a", "b") not in gr and ("b", "c") in gr
    assert len(wa.entwurf(r)["gruende"]) == len(paare)


def test_abgelehnte_gruende_defensiv(tmp_path):
    assert wa.abgelehnte_gruende(tmp_path / "fehlt.json") == set()
    for inhalt in ("{kaputt", "{}", "[1, null, {\"art\": \"grund\", \"status\": \"abgelehnt\", \"knoten\": [\"a\"]}]"):
        p = tmp_path / "v.json"
        p.write_text(inhalt, encoding="utf-8")
        assert wa.abgelehnte_gruende(p) == set()
