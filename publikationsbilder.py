"""Kachelbilder der Sammelseite Publikationen (publikationen/, Wunsch Reinhard König 5.12.2026): je Eintrag aus publikationen.json mit
„pdf“ der obere Teil der ersten Seite (Kopf, Titel, Autor, Titelbild; ohne die Angabentabelle darunter), mit „bild_quelle“ ein Ausschnitt
eines Bildes aus Planungsgrundlagen. Ergebnis bilder/pub_<id>.png (im Repo, wie die übrigen Kachelbilder); bauen.py nimmt es als Kachelbild.

Aufruf: py -3.14 publikationsbilder.py   (braucht PyMuPDF; die PDFs liegen lokal unter Planungsgrundlagen/Publikationen/, nicht im Repo)
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 5.12.2026
"""
import json, os, sys
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))


def main():
    cfg = json.load(open(os.path.join(HIER, "projekte.json"), encoding="utf-8"))
    Q = cfg["quelle_basis"]
    P = json.load(open(os.path.join(HIER, "publikationen.json"), encoding="utf-8"))["publikationen"]
    for p in P:
        ziel = os.path.join(HIER, "bilder", f"pub_{p['id']}.png")
        if p.get("pdf"):
            import fitz                                                # PyMuPDF
            d = fitz.open(os.path.join(Q, p["pdf"]))
            s = d[0]
            r = s.rect
            clip = fitz.Rect(r.x0, r.y0, r.x1, r.y0 + r.height * p.get("pdf_hoehe", 0.76))   # bis unter das Titelbild
            s.get_pixmap(dpi=160, clip=clip).save(ziel)
        elif p.get("bild_quelle"):
            im = Image.open(os.path.join(Q, p["bild_quelle"])).convert("RGB")
            if p.get("ausschnitt"):
                im = im.crop(tuple(p["ausschnitt"]))
            im.save(ziel)
        else:
            continue
        print(ziel, Image.open(ziel).size)


if __name__ == "__main__":
    sys.exit(main())
