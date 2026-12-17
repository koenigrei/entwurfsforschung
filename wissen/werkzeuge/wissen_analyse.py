"""Lokale Auswertung der Wissenssammlung: Nachbarn, Verbindungskandidaten, Verbindungen ohne Grund, Themengruppen, 2D-Anordnung, Kennzahlen.
Läuft in der Analyse-Umgebung (Python 3.12, .venv) und wird von `wissen.py analyse` mit niedriger Priorität gestartet.
Aufruf: python wissen_analyse.py --eingabe knoten_eingabe.json --analyse analyse.json --entwurf entwurf.json --modell MODELLORDNER [--vorschlaege vorschlaege.json]
Eingabe: JSON-Liste von Knoten {id, titel, typ, tags, text, verbindungen: [ids], kanten: [{ziel, begruendung}], bearbeitet}; Verbindungen beider
Richtungen sind schon zusammengeführt, gelten aber ungerichtet (a–b und b–a sind eine Verbindung; ein Grund in einer Richtung zählt für beide).
analysieren(knoten, einbetten) ist rein: einbetten(list[str]) liefert normierte Vektoren (ein Zeile je Text). Die Texte gehen an keinen Dienst;
nur das Modell paraphrase-multilingual-MiniLM-L12-v2 wird einmal von Hugging Face geladen und unter --modell zwischengespeichert.
Schwellen: Verbindungskandidat ab Ähnlichkeit 0,5, höchstens 3 je Knoten; Gruppen: agglomerativ (Kosinus, average) bis Abstand 0,6 (ab 3 Knoten);
Anordnung: MDS auf 1 − Ähnlichkeit, ±600. Brücken: Knoten, deren Verbindungen in mindestens zwei andere Gruppen führen.
Ausgabe: analyse.json (alles Gerechnete plus Titel/Typ/Tags je Knoten) und entwurf.json (Kandidaten, Gründe, Gruppen mit leeren Feldern für Claude).
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 17.12.2026 · CC BY 4.0
"""
import argparse, datetime, json, re, warnings
from pathlib import Path

import numpy as np

MODELL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
SCHWELLE_VERBINDUNG = 0.5
SCHWELLE_GRUPPE = 0.6
MAX_NACHBARN = 5
MAX_KANDIDATEN = 3
RADIUS = 600


def einbettungstext(k):
    """titel + tags + text ohne Markdown-Zeichen (Links nur mit Beschriftung, Überschriften-, Hervorhebungs- und Code-Zeichen weg)."""
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", k.get("text") or "")
    t = re.sub(r"[#*_`>~|]+", " ", t)
    t = re.sub(r"^\s*[-+]\s+", " ", t, flags=re.M)
    teile = [k.get("titel") or "", " ".join(k.get("tags") or []), t]
    return re.sub(r"\s+", " ", " ".join(x for x in teile if x)).strip()


def _paare(knoten, ids):
    """Ungerichtete Verbindungen {(a, b) sortiert: hat_grund} aus Kopf-Kanten und Verbindungslisten beider Knoten."""
    p = {}
    for k in knoten:
        a = k["id"]
        for z in k.get("verbindungen") or []:
            if z != a and z in ids:
                p.setdefault(tuple(sorted((a, z))), False)
        for e in k.get("kanten") or []:
            z = e.get("ziel")
            if z != a and z in ids:
                q = tuple(sorted((a, z)))
                p[q] = p.get(q, False) or bool((e.get("begruendung") or "").strip())
    return p


def _gruppen(abstand, ids):
    n = len(ids)
    if n < 3:
        return [list(ids)] if n else []
    from sklearn.cluster import AgglomerativeClustering
    try:
        m = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="average", distance_threshold=SCHWELLE_GRUPPE)
    except TypeError:   # scikit-learn < 1.2
        m = AgglomerativeClustering(n_clusters=None, affinity="precomputed", linkage="average", distance_threshold=SCHWELLE_GRUPPE)
    lab = m.fit_predict(abstand)
    g = {}
    for i, l in zip(ids, lab):
        g.setdefault(int(l), []).append(i)
    return sorted(g.values(), key=lambda x: ids.index(x[0]))


def _positionen(abstand, ids):
    n = len(ids)
    if n == 0:
        return {}
    if n == 1:
        return {ids[0]: [0, 0]}
    if n == 2:
        return {ids[0]: [-300, 0], ids[1]: [300, 0]}
    from sklearn.manifold import MDS
    try:
        m = MDS(n_components=2, metric_mds=True, init="random", n_init=1, random_state=0, **{"metric": "precomputed"})
    except TypeError:
        m = MDS(n_components=2, dissimilarity="precomputed", random_state=0)
    with warnings.catch_warnings(), np.errstate(invalid="ignore", divide="ignore"):
        warnings.simplefilter("ignore", RuntimeWarning)   # gleiche Abstände (alle Texte gleich) teilen durch 0; das Ergebnis bleibt endlich
        xy = np.nan_to_num(np.asarray(m.fit_transform(abstand), dtype=float))
    xy = xy - xy.mean(axis=0)
    gross = float(np.abs(xy).max())
    if gross > 1e-9:
        xy = xy / gross * RADIUS
    return {i: [round(float(x), 1), round(float(y), 1)] for i, (x, y) in zip(ids, xy)}


def analysieren(knoten, einbetten, schwelle_verbindung=SCHWELLE_VERBINDUNG):
    knoten = sorted(knoten, key=lambda k: k["id"])
    ids = [k["id"] for k in knoten]
    n = len(ids)
    sim = np.zeros((n, n))
    if n:
        e = np.nan_to_num(np.asarray(einbetten([einbettungstext(k) for k in knoten]), dtype=float).reshape(n, -1))
        sim = np.clip(np.nan_to_num(e @ e.T), -1.0, 1.0)
        sim = (sim + sim.T) / 2
    abstand = np.clip(1.0 - sim, 0.0, 2.0)
    np.fill_diagonal(abstand, 0.0)
    paare = _paare(knoten, set(ids))

    nachbarn = {}
    for i, a in enumerate(ids):
        ordn = sorted((j for j in range(n) if j != i), key=lambda j: (-sim[i, j], ids[j]))[:MAX_NACHBARN]
        nachbarn[a] = [[ids[j], round(float(sim[i, j]), 3)] for j in ordn]

    kand, zaehl = [], {a: 0 for a in ids}
    mog = sorted(((sim[i, j], ids[i], ids[j]) for i in range(n) for j in range(i + 1, n)
                  if sim[i, j] >= schwelle_verbindung and (ids[i], ids[j]) not in paare), key=lambda t: (-t[0], t[1], t[2]))
    for s, a, b in mog:
        if zaehl[a] < MAX_KANDIDATEN and zaehl[b] < MAX_KANDIDATEN:
            kand.append({"art": "verbindung", "knoten": [a, b], "staerke": round(float(s), 3)})
            zaehl[a] += 1
            zaehl[b] += 1

    ohne_grund = [list(p) for p, g in sorted(paare.items()) if not g]
    gruppen = _gruppen(abstand, ids)
    grp = {i: gi for gi, g in enumerate(gruppen) for i in g}

    nb = {a: set() for a in ids}
    for a, b in paare:
        nb[a].add(b)
        nb[b].add(a)
    rest, komponenten = set(ids), 0
    while rest:
        komponenten += 1
        stack = [rest.pop()]
        while stack:
            for z in nb[stack.pop()]:
                if z in rest:
                    rest.discard(z)
                    stack.append(z)
    bruecken = [a for a in ids if len({grp[z] for z in nb[a]} - {grp[a]}) >= 2]

    return {"nachbarn": nachbarn, "kandidaten": kand, "ohne_grund": ohne_grund,
            "gruppen": [{"knoten": g} for g in gruppen], "positionen": _positionen(abstand, ids),
            "kennzahlen": {"ohne_verbindung": [a for a in ids if not nb[a]], "komponenten": komponenten, "bruecken": bruecken},
            "eingang": [k["id"] for k in knoten if k.get("bearbeitet") is False]}


def abgelehnte_gruende(pfad):
    """Paare (sortierte Tupel), für die Reinhard schon einen Grund abgelehnt hat (vorschlaege.json). Fehlt die Datei oder ist sie kaputt: leer."""
    try:
        liste = json.loads(Path(pfad).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    aus = set()
    for v in liste if isinstance(liste, list) else []:
        if isinstance(v, dict) and v.get("art") == "grund" and v.get("status") == "abgelehnt":
            kn = v.get("knoten")
            if isinstance(kn, list) and len(kn) == 2 and all(isinstance(x, str) for x in kn):
                aus.add(tuple(sorted(kn)))
    return aus


def entwurf(r, abgelehnt=()):
    """Vorlage zum Ausfüllen durch Claude: begruendung (und bei Gründen wert, bei Gruppen name) leer, verwerfen false.
    Paare mit abgelehntem Grund (abgelehnt: Menge sortierter Paare) bekommen keine Grund-Vorlage; Abgelehntes kommt nicht wieder."""
    return {"kandidaten": [dict(k, begruendung="", verwerfen=False) for k in r["kandidaten"]],
            "gruende": [{"art": "grund", "knoten": p, "wert": "", "begruendung": "", "verwerfen": False} for p in r["ohne_grund"]
                        if tuple(sorted(p)) not in abgelehnt],
            "gruppen": [{"name": "", "knoten": g["knoten"], "begruendung": "", "verwerfen": False} for g in r["gruppen"]]}


def _modell_einbetter(ordner):
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(MODELL, cache_folder=str(ordner))
    # Das Modell kürzt Texte sonst nach 128 Token; 256 deckt längere Notizen ab und liegt weit unter der Positionsgrenze von 512.
    m.max_seq_length = 256
    return lambda texte: m.encode(texte, normalize_embeddings=True, show_progress_bar=False)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for a in ("eingabe", "analyse", "entwurf", "modell"):
        p.add_argument("--" + a, required=True)
    p.add_argument("--vorschlaege", default=None, help="lokale vorschlaege.json; abgelehnte Gründe erscheinen nicht erneut im Entwurf")
    a = p.parse_args(argv)
    knoten = json.loads(Path(a.eingabe).read_text(encoding="utf-8"))
    r = analysieren(knoten, _modell_einbetter(a.modell) if knoten else (lambda t: np.zeros((0, 1))))
    r["knoten"] = {k["id"]: {"titel": k["titel"], "typ": k["typ"], "tags": k["tags"]} for k in knoten}
    r["erstellt"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M")
    r["schwellen"] = {"verbindung": SCHWELLE_VERBINDUNG, "gruppe": SCHWELLE_GRUPPE}
    Path(a.analyse).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    Path(a.entwurf).write_text(json.dumps(entwurf(r, abgelehnte_gruende(a.vorschlaege) if a.vorschlaege else ()), ensure_ascii=False, indent=1), encoding="utf-8")
    k = r["kennzahlen"]
    print(f"Knoten {len(knoten)}, Kandidaten {len(r['kandidaten'])}, Verbindungen ohne Grund {len(r['ohne_grund'])}, Gruppen {len(r['gruppen'])}, "
          f"ohne Verbindung {len(k['ohne_verbindung'])}, Komponenten {k['komponenten']}, Brücken {len(k['bruecken'])}, Eingang {len(r['eingang'])}")


if __name__ == "__main__":
    main()
