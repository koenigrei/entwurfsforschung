"""Medien der Rubrik podcasts/ vorbereiten (Wunsch Reinhard König 12.12.2026, Entwurf docs/superpowers/specs/2026-12-12-podcasts-design.md).

Liest podcasts.json, prüft die Einträge und legt Audio/Video, Infografiken (webp + png), Dauer und Wellenform in
podcasts_medien/ ab (gitignored, kommt nie ins öffentliche Repo). bauen.py kopiert den Ordner nach site/podcasts/medien/.
Der Unterordner privat/ des Quellordners wird nie gelesen (Reinhard 12.12.2026): Einträge, die darauf zeigen, brechen ab.

Aufruf: py -3.14 podcasts_medien.py
"""
import json, os, shutil, subprocess, sys
from array import array

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = r"C:\Users\koeni\OneDrive\Hoerbar\Notebook_Gemini"
ZIEL = os.path.join(HIER, "podcasts_medien")
RATE = 8000                     # Abtastrate für Dauer und Wellenform
BALKEN = 160
MAX_BREITE = 1600               # Infografik als webp


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _privat(rel):
    return os.path.normpath(rel).replace("\\", "/").split("/")[0].lower() == "privat"


def lade(pfad=os.path.join(HIER, "podcasts.json"), quelle=QUELLE):
    """podcasts.json lesen und prüfen; bricht mit SystemExit ab (privat, fehlende Datei, doppelte id, unbekanntes Thema,
    fehlende Pflichtfelder für Kennzeichnung und Anzeige)."""
    d = json.load(open(pfad, encoding="utf-8"))
    themen = {t["id"] for t in d["themen"]}
    ids = set()
    for f in d["folgen"]:
        i = f.get("id", "?")
        for rel in [f.get("datei", "")] + list(f.get("infografiken", [])):
            if _privat(rel):
                sys.exit(f"podcasts.json {i}: {rel} liegt in privat/ – wird nie veröffentlicht")
            if not os.path.isfile(os.path.join(quelle, rel)):
                sys.exit(f"podcasts.json {i}: Datei fehlt: {rel}")
        if i in ids:
            sys.exit(f"podcasts.json: id {i} doppelt")
        ids.add(i)
        if f.get("thema") not in themen:
            sys.exit(f"podcasts.json {i}: Thema {f.get('thema')!r} nicht in themen")
        if f.get("typ") not in ("audio", "video") or f.get("sprache") not in ("de", "en"):
            sys.exit(f"podcasts.json {i}: typ audio|video und sprache de|en nötig")
        for k in ("titel", "beschreibung"):
            if not (f.get(k) or {}).get("de"):
                sys.exit(f"podcasts.json {i}: {k}.de fehlt")
        if not f.get("quellen"):
            sys.exit(f"podcasts.json {i}: quellen fehlen (Kennzeichnung „Gespräch über …“)")
    return d


def _pcm(datei):
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", datei, "-vn", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                       capture_output=True, check=True)
    a = array("h"); a.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    return a


def dauer(datei):
    return len(_pcm(datei)) / RATE


def _peaks(a, n):
    if not a:
        return [0.0] * n
    # Mittlere Lautstärke (RMS) je Abschnitt statt Spitzenwert: NotebookLM-Sprache ist stark komprimiert, Spitzen wären überall voll;
    # normiert auf das 98. Perzentil, damit einzelne Ausreißer die Form nicht flachdrücken
    s = len(a) / n
    w = []
    for k in range(n):
        t = a[int(k * s): max(int((k + 1) * s), int(k * s) + 1)]
        w.append((sum(x * x for x in t) / len(t)) ** .5)
    o = sorted(w)
    m = o[min(n - 1, int(n * .98))] or 1
    w = [min(1.0, x / m) for x in w]
    g = .8 * o[int(n * .05)] / m                     # Grundpegel abziehen, sonst wirkt Sprache als gleichmäßiger Block
    return [round(max(.04, (x - g) / (1 - g)) if g < 1 else 1.0, 3) for x in w]


def wellenform(datei, n=BALKEN):
    return _peaks(_pcm(datei), n)


def _kopie(q, z):
    if os.path.exists(z) and os.path.getsize(z) == os.path.getsize(q) and os.path.getmtime(z) >= os.path.getmtime(q):
        return
    shutil.copy2(q, z)


def vorbereiten(daten, quelle, ziel):
    """Medien nach ziel/ kopieren, Infografiken als webp (≤ 1600 px) und png, medien.json schreiben; gibt das Verzeichnis zurück."""
    from PIL import Image
    os.makedirs(ziel, exist_ok=True)
    m = {}
    for f in daten["folgen"]:
        q = os.path.join(quelle, f["datei"])
        name = f["id"] + os.path.splitext(q)[1].lower()
        _kopie(q, os.path.join(ziel, name))
        a = _pcm(q)
        e = {"datei": name, "dauer": round(len(a) / RATE, 2), "peaks": _peaks(a, BALKEN), "infografiken": [], "png": []}
        for k, rel in enumerate(f.get("infografiken", []), 1):
            p = f"{f['id']}_{k}"
            _kopie(os.path.join(quelle, rel), os.path.join(ziel, p + ".png"))
            b = Image.open(os.path.join(quelle, rel)).convert("RGB")
            if b.width > MAX_BREITE:
                b = b.resize((MAX_BREITE, round(b.height * MAX_BREITE / b.width)), Image.LANCZOS)
            b.save(os.path.join(ziel, p + ".webp"), "WEBP", quality=82)
            e["infografiken"].append(p + ".webp"); e["png"].append(p + ".png")
        m[f["id"]] = e
    json.dump(m, open(os.path.join(ziel, "medien.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return m


if __name__ == "__main__":
    m = vorbereiten(lade(), QUELLE, ZIEL)
    print(f"{len(m)} Folgen nach {ZIEL}")
