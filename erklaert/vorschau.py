"""Vorschau einer Erklärseite als Bildschirmfoto (Playwright, py -3.14).

Aufruf: py -3.14 erklaert/vorschau.py erklaert/<id>/index.html <ausgabe-ordner> [--breite 1280] [--dunkel]
Schreibt <ausgabe>/<id>_de.png und <id>_en.png (ganze Seite, Höhe gekappt bei 16000 px) und meldet Konsolenfehler,
fehlende Bilder (HTTP ≥ 400) und waagrechtes Überlaufen. Absolute Adressen (/schrift/…, /lab/…) holt die Vorschau von
https://entwurfsforschung.de, damit Schrift und Bilder der Dokumentation erscheinen."""
import os
import sys
from playwright.sync_api import sync_playwright

LIVE = "https://entwurfsforschung.de"


def main():
    a = sys.argv[1:]
    seite, aus = os.path.abspath(a[0]), a[1]
    breite = int(a[a.index("--breite") + 1]) if "--breite" in a else 1280
    dunkel = "--dunkel" in a
    did = os.path.basename(os.path.dirname(seite))
    os.makedirs(aus, exist_ok=True)
    url = "file:///" + seite.replace(os.sep, "/")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang in ("de", "en"):
            ctx = b.new_context(viewport={"width": breite, "height": 900}, color_scheme="dark" if dunkel else "light")
            pg = ctx.new_page()
            fehler = []
            pg.on("console", lambda m: m.type == "error" and fehler.append("Konsole: " + m.text))
            pg.on("pageerror", lambda e: fehler.append("Skriptfehler: " + str(e)))
            pg.on("response", lambda r: r.status >= 400 and fehler.append(f"HTTP {r.status}: {r.url}"))
            def live(r, teil):
                try:
                    r.fulfill(response=r.fetch(url=LIVE + teil + r.request.url.split(teil, 1)[1]))
                except Exception as e:
                    fehler.append(f"nicht geladen: {r.request.url} ({e})"); r.abort()
            pg.route("file:///*/schrift/**", lambda r: live(r, "/schrift/"))
            pg.route("file:///*/lab/**", lambda r: live(r, "/lab/"))
            pg.goto(url + "?lang=" + lang)
            pg.wait_for_timeout(1500)
            ueber = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
            h = min(pg.evaluate("document.body.scrollHeight"), 16000)
            pg.set_viewport_size({"width": breite, "height": h})
            pg.wait_for_timeout(300)
            ziel = os.path.join(aus, f"{did}_{lang}{'_dunkel' if dunkel else ''}{'' if breite == 1280 else '_' + str(breite)}.png")
            pg.screenshot(path=ziel, full_page=False)
            print(ziel, f"Höhe {h}px", "ÜBERLAUF waagrecht!" if ueber else "")
            for f in fehler:
                print("  ", f)
            ctx.close()
        b.close()


if __name__ == "__main__":
    main()
