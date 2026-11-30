"""Prüft Spruchvorrat und Texte des persönlichen Adventskalenders (advent/).

sprueche/<sprache>_<art>.txt: ein Spruch je Zeile, Zeilen mit # sind Kommentare.
  art = name   → mindestens 300, {name} genau einmal
  art = anonym → mindestens 150, ohne {name}
texte.json: gleiche Schlüssel in de und en, Platzhalter der Mails vorhanden.
Aufruf: python advent/pruefe_texte.py   → „ok“ oder Fehlerliste (Exitcode 1)
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026
"""
import json, os, re, sys, unicodedata

HIER = os.path.dirname(os.path.abspath(__file__))
MINDEST = {"name": 300, "anonym": 150}
MAX_LAENGE = 220
MAIL_PLATZHALTER = {"mail_bestaetigung": ["{link}"], "mail_tag": ["{tag}", "{link}", "{abmelden}", "{spruch}"]}


def lies_sprueche(sprache, art):
    pfad = os.path.join(HIER, "sprueche", f"{sprache}_{art}.txt")
    if not os.path.exists(pfad):
        return None
    with open(pfad, encoding="utf-8") as f:
        return [z.strip() for z in f if z.strip() and not z.lstrip().startswith("#")]


def normal(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("{name}", "")
    return re.sub(r"[^\w]+", " ", s).strip()


def pruefen():
    fehler = []
    vorrat = {}
    for sprache in ("de", "en"):
        vorrat[sprache] = {}
        for art, mindest in MINDEST.items():
            liste = lies_sprueche(sprache, art)
            if liste is None:
                fehler.append(f"{sprache}_{art}.txt fehlt")
                continue
            vorrat[sprache][art] = liste
            if len(liste) < mindest:
                fehler.append(f"{sprache}_{art}: {len(liste)} statt mindestens {mindest}")
            gesehen = {}
            for i, s in enumerate(liste, 1):
                n = s.count("{name}")
                if art == "name" and n != 1:
                    fehler.append(f"{sprache}_{art} Nr. {i}: {{name}} {n}-mal: {s[:60]}")
                if art == "anonym" and n:
                    fehler.append(f"{sprache}_{art} Nr. {i}: enthält {{name}}: {s[:60]}")
                if len(s) > MAX_LAENGE:
                    fehler.append(f"{sprache}_{art} Nr. {i}: {len(s)} Zeichen: {s[:60]}")
                if re.search(r"[<>]", s):
                    fehler.append(f"{sprache}_{art} Nr. {i}: spitze Klammer: {s[:60]}")
                k = normal(s)
                if k in gesehen:
                    fehler.append(f"{sprache}_{art} Nr. {i} doppelt mit Nr. {gesehen[k]}: {s[:60]}")
                gesehen[k] = i
    tpfad = os.path.join(HIER, "texte.json")
    if not os.path.exists(tpfad):
        fehler.append("texte.json fehlt")
    else:
        t = json.load(open(tpfad, encoding="utf-8"))
        if set(t.get("de", {})) != set(t.get("en", {})):
            fehler.append(f"texte.json: Schlüssel verschieden: {set(t.get('de', {})) ^ set(t.get('en', {}))}")
        for sprache in ("de", "en"):
            for schl, ph in MAIL_PLATZHALTER.items():
                m = t.get(sprache, {}).get(schl)
                if not isinstance(m, dict) or not {"betreff", "text"} <= set(m):
                    fehler.append(f"texte.json {sprache}.{schl}: betreff/text fehlt")
                    continue
                for p in ph:
                    if p not in m["text"]:
                        fehler.append(f"texte.json {sprache}.{schl}.text: {p} fehlt")
    return fehler, vorrat


if __name__ == "__main__":
    f, v = pruefen()
    if f:
        print("\n".join(f))
        sys.exit(1)
    print("ok", {s: {a: len(l) for a, l in v[s].items()} for s in v})
