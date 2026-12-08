"""Sichtbarer Text einer Erklärseite je Sprache als Markdown (für Gegenlesen, z. B. durch Codex).

Aufruf: py -3 erklaert/text_auszug.py <ausgabeordner> [<doku-id> …]   (ohne ids: alle Ordner mit meta.json)
Schreibt <id>.de.md und <id>.en.md: Überschriften, Absätze, Listen, Karten, Bildunterschriften und – als
„[Schaubild: …]“ – die Beschriftungen der SVG-Schaubilder in der Reihenfolge der Seite. Text der anderen Sprache entfällt."""
import os
import re
import sys
from html.parser import HTMLParser

HIER = os.path.dirname(os.path.abspath(__file__))
BLOCK = {"h1": "# ", "h2": "\n## ", "h3": "### ", "p": "", "li": "- ", "figcaption": "Bildunterschrift: ", "td": "", "th": ""}
LEER = {"br", "img", "meta", "link", "input", "hr", "path", "rect", "circle", "line", "polyline", "polygon", "ellipse", "use", "stop"}


class Auszug(HTMLParser):
    def __init__(self, lang):
        super().__init__(convert_charrefs=True)
        self.lang, self.stapel, self.zeilen, self.puffer, self.svg_text = lang, [], [], [], []
        self.aus = 0   # Tiefe in ausgeblendeten Elementen (andere Sprache, style, script, nav)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in LEER:
            if tag == "img" and not self.aus and a.get("alt") and a.get("lang") in (None, self.lang):
                self.zeilen.append(f"[Foto: {a['alt']}]")
            return
        weg = tag in ("style", "script", "nav", "head", "button") or (a.get("lang") and a.get("lang") != self.lang and tag != "html")
        self.stapel.append((tag, weg))
        if weg:
            self.aus += 1
        elif not self.aus and tag in BLOCK:
            self.flush()
        if tag == "svg" and not self.aus:
            self.svg_text = []

    def handle_endtag(self, tag):
        if tag in LEER:
            return
        while self.stapel:
            t, weg = self.stapel.pop()
            if weg:
                self.aus -= 1
            if t == tag:
                break
        if self.aus:
            return
        if tag == "b" and self.stapel and any(t == "figcaption" for t, _ in self.stapel):
            self.puffer.append(": ")
        if tag == "text":
            self.svg_text.append(" ".join(self.puffer).strip()); self.puffer = []
        elif tag == "svg":
            t = [x for x in self.svg_text if x]
            if t:
                self.zeilen.append("[Schaubild: " + " · ".join(t) + "]")
            self.svg_text = []
        elif tag in BLOCK:
            self.flush(BLOCK[tag])

    def handle_data(self, data):
        if not self.aus and data.strip():
            self.puffer.append(re.sub(r"\s+", " ", data))

    def flush(self, praefix=""):
        t = re.sub(r"\s+", " ", "".join(self.puffer)).strip()
        if t:
            self.zeilen.append(praefix + t)
        self.puffer = []


def auszug(pfad, lang):
    p = Auszug(lang)
    p.feed(open(pfad, encoding="utf-8").read())
    p.flush()
    return "\n".join(p.zeilen) + "\n"


if __name__ == "__main__":
    aus = sys.argv[1]
    ids = sys.argv[2:] or sorted(d for d in os.listdir(HIER) if os.path.isfile(os.path.join(HIER, d, "meta.json")))
    os.makedirs(aus, exist_ok=True)
    for did in ids:
        for lang in ("de", "en"):
            t = auszug(os.path.join(HIER, did, "index.html"), lang)
            open(os.path.join(aus, f"{did}.{lang}.md"), "w", encoding="utf-8").write(t)
            print(did, lang, len(t), "Zeichen")
