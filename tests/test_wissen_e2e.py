"""Ende-zu-Ende-Tests der Wissens-Oberfläche (Playwright gegen php -S). Aufruf: python -m pytest tests/test_wissen_e2e.py -q
Bau mit hochladen.bauen() in einen Temp-Ordner, Docroot mit /intern/wissen/ und leerer /schrift/geist.css.
PHP: Umgebungsvariable WISSEN_PHP, sonst php im Pfad, sonst die WinGet-Installation.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0"""
import glob, json, os, shutil, socket, struct, subprocess, sys, time, zlib

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen", "werkzeuge"))
import hochladen as h  # noqa: E402

playwright_sync = pytest.importorskip("playwright.sync_api")


def php_binary():
    p = os.environ.get("WISSEN_PHP") or shutil.which("php")
    if p:
        return p
    lokal = os.environ.get("LOCALAPPDATA")
    if lokal:
        treffer = glob.glob(os.path.join(lokal, "Microsoft", "WinGet", "Packages", "PHP.PHP*", "php.exe"))
        if treffer:
            return treffer[0]
    pytest.skip("PHP nicht gefunden (WISSEN_PHP setzen)")


def freier_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Umgebung:
    def __init__(self, url, ordner):
        self.url = url
        self.ordner = ordner

    @property
    def seite(self):
        return self.url + "/intern/wissen/"

    def knoten_datei(self, id):
        with open(os.path.join(self.ordner, "knoten", id + ".md"), encoding="utf-8") as f:
            return f.read()

    def knoten_ids(self):
        pfad = os.path.join(self.ordner, "knoten")
        return sorted(n[:-3] for n in os.listdir(pfad) if n.endswith(".md")) if os.path.isdir(pfad) else []


@pytest.fixture(autouse=True)
def _ohne_echte_projekt_adresse(monkeypatch, tmp_path):
    """Tests lesen nie die echte Projekt-Adresse des Rechners."""
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", str(tmp_path / "keine_projekt_datei.json"))


def _umgebung_bauen(tmp_path, projekt_link=None):
    if projekt_link is not None:
        d = tmp_path / "projekt.json"
        d.write_text(json.dumps({"projekt_link": projekt_link}), encoding="utf-8")
        os.environ["WISSEN_PROJEKT_DATEI"] = str(d)
    bau = h.bauen(tmp_path / "bau")
    docroot = tmp_path / "docroot"
    shutil.copytree(bau["intern/wissen"], docroot / "intern" / "wissen")
    (docroot / "schrift").mkdir()
    (docroot / "schrift" / "geist.css").write_text("", encoding="utf-8")
    ordner = str(tmp_path / "daten")   # existiert absichtlich nicht: erster Aufruf mit leerer Sammlung
    env = dict(os.environ, WISSEN_ORDNER=ordner, WISSEN_TEST_NUTZER="reinhard")
    port = freier_port()
    proc = subprocess.Popen([php_binary(), "-S", f"127.0.0.1:{port}", "-t", str(docroot)], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("php -S startet nicht")
        yield Umgebung(f"http://127.0.0.1:{port}", ordner)
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@pytest.fixture()
def umgebung(tmp_path):
    yield from _umgebung_bauen(tmp_path)


PROJEKT = "https://claude.ai/project/test-projekt_1"


@pytest.fixture()
def umgebung_mit_link(tmp_path):
    # Die autouse-Vorrichtung hat WISSEN_PROJEKT_DATEI per monkeypatch gesetzt; monkeypatch stellt sie am Ende wieder her,
    # auch wenn _umgebung_bauen sie auf die Testdatei umstellt.
    yield from _umgebung_bauen(tmp_path, PROJEKT)


@pytest.fixture(scope="module")
def browser():
    with playwright_sync.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture()
def seite(browser):
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    s = ctx.new_page()
    s.set_default_timeout(8000)
    s.fehler = []
    s.on("pageerror", lambda e: s.fehler.append(str(e)))
    yield s
    ctx.close()


def test_leere_sammlung_hinweis(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    assert seite.fehler == []


def test_schnellnotiz(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_role("button", name="Schnell notieren").click()
    text = "Isovisten als Entwurfssignal: Sichtfelder vergleichen"
    seite.get_by_role("dialog").get_by_role("textbox").fill(text)
    seite.get_by_role("dialog").get_by_role("button", name="Speichern").click()
    zeile = seite.locator("#liste .zeile", has_text=text)
    zeile.wait_for()
    assert zeile.get_by_text("idee").count() >= 1
    ids = umgebung.knoten_ids()
    assert len(ids) == 1
    md = umgebung.knoten_datei(ids[0])
    assert "bearbeitet: false" in md and "herkunft: web" in md and "typ: idee" in md
    assert seite.fehler == []


def test_schnellnotiz_ohne_text_speichert_nicht(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_role("button", name="Schnell notieren").click()
    seite.get_by_role("dialog").get_by_role("button", name="Speichern").click()
    seite.get_by_role("dialog").get_by_text("Bitte einen Text eingeben").wait_for()
    assert umgebung.knoten_ids() == []


def test_handy_startet_mit_liste(umgebung, browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    s = ctx.new_page()
    s.goto(umgebung.seite)
    s.wait_for_function("() => location.hash === '#liste'")
    s.get_by_text("Noch keine Knoten").wait_for()
    ctx.close()


def test_desktop_startet_mit_netz(umgebung, seite):
    seite.goto(umgebung.seite)
    seite.wait_for_function("() => location.hash === '#netz'")


def test_neu_link(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    obj = {"titel": "Öko – „Test“", "typ": "konzept", "tags": ["a", "b"], "text": "Rumpftext", "gespraech": "So lief das Gespräch."}
    hash_ = seite.evaluate("(o) => import('./js/modell.js').then((m) => m.neuLinkBauen(o))", obj)
    seite.goto(umgebung.seite + hash_)
    seite.reload()
    dlg = seite.get_by_role("dialog")
    dlg.get_by_text("Öko – „Test“").wait_for()
    dlg.get_by_role("button", name="Anlegen").click()
    seite.wait_for_function("() => location.hash.startsWith('#k=') && location.hash.includes('tab=gespraech')")
    ids = umgebung.knoten_ids()
    assert len(ids) == 1
    md = umgebung.knoten_datei(ids[0])
    assert "herkunft: diktat" in md and "bearbeitet: false" in md and "typ: konzept" in md and "Rumpftext" in md
    antwort = seite.evaluate("(id) => fetch('api.php?aktion=knoten&id=' + id).then((r) => r.json())", ids[0])
    assert [t["text"] for t in antwort["gespraech"]] == ["So lief das Gespräch."]
    # die Knotenseite zeigt das Gespräch im Tab „Gespräch“
    seite.get_by_text("So lief das Gespräch.").wait_for()
    assert seite.get_by_role("tab", name="Gespräch (1)").get_attribute("aria-selected") == "true"
    seite.go_back()   # der #neu=-Eintrag wurde ersetzt: Zurück öffnet die Vorschau nicht wieder
    seite.wait_for_function("() => location.hash === '#liste'")
    seite.wait_for_timeout(300)
    assert seite.get_by_role("dialog").count() == 0
    assert len(umgebung.knoten_ids()) == 1
    assert seite.fehler == []


def test_neu_link_kaputt_zeigt_hinweis(umgebung, seite):
    seite.goto(umgebung.seite + "#neu=kaputt")
    seite.get_by_text("Der Link ist nicht lesbar").wait_for()
    assert umgebung.knoten_ids() == []


def test_filterchip_und_suche(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    for t, typ in (("Alpha Isovist", "idee"), ("Beta Graph", "quelle")):
        seite.evaluate("([t, typ]) => fetch('api.php', {method: 'POST', headers: {'X-Wissen': '1'}, body: JSON.stringify({aktion: 'anlegen', titel: t, typ})})", [t, typ])
    seite.reload()
    seite.locator("#liste .zeile").first.wait_for()
    assert seite.locator("#liste .zeile").count() == 2
    seite.get_by_role("button", name="quelle", exact=True).click()
    assert seite.locator("#liste .zeile").count() == 1
    seite.get_by_role("button", name="quelle", exact=True).click()
    seite.get_by_role("searchbox").fill("isovist")
    seite.wait_for_function("() => document.querySelectorAll('#liste .zeile').length === 1")   # Liste wird kurz verzögert neu gebaut
    assert "Alpha" in seite.locator("#liste .zeile").inner_text()


def zeilen(seite, n):
    seite.wait_for_function("(n) => document.querySelectorAll('#liste .zeile').length === n", arg=n)


def test_schnellnotiz_escape_behaelt_entwurf(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    seite.get_by_role("button", name="Schnell notieren").click()
    dlg = seite.get_by_role("dialog")
    text = "Diktierte Idee, die nicht verloren gehen darf"
    dlg.get_by_role("textbox").fill(text)
    seite.keyboard.press("Escape")
    dlg.get_by_text("Die Notiz verwerfen?").wait_for()   # Rückfrage auf der Seite statt Schließen
    assert dlg.is_visible() and dlg.get_by_role("textbox").input_value() == text
    dlg.get_by_role("button", name="Weiter schreiben").click()
    assert dlg.get_by_text("Die Notiz verwerfen?").is_hidden()
    dlg.get_by_role("button", name="Abbrechen").click()
    dlg.get_by_text("Die Notiz verwerfen?").wait_for()   # auch „Abbrechen“ fragt nach
    seite.reload()   # Seite weg (Tab verworfen, Neuladen): der Entwurf bleibt im Browser
    seite.get_by_role("button", name="Schnell notieren").click()
    assert seite.get_by_role("dialog").get_by_role("textbox").input_value() == text
    seite.get_by_role("dialog").get_by_role("button", name="Speichern").click()
    seite.locator("#liste .zeile", has_text="Diktierte Idee").wait_for()
    seite.get_by_role("button", name="Schnell notieren").click()
    dlg = seite.get_by_role("dialog")
    assert dlg.get_by_role("textbox").input_value() == ""   # nach dem Speichern ist der Entwurf gelöscht
    dlg.get_by_role("textbox").fill("Wird verworfen")
    dlg.get_by_role("button", name="Abbrechen").click()
    dlg.get_by_role("button", name="Verwerfen").click()
    dlg.wait_for(state="detached")
    seite.get_by_role("button", name="Schnell notieren").click()
    assert seite.get_by_role("dialog").get_by_role("textbox").input_value() == ""
    seite.get_by_role("dialog").get_by_role("button", name="Abbrechen").click()   # leer: schließt ohne Frage
    seite.get_by_role("dialog").wait_for(state="detached")
    assert len(umgebung.knoten_ids()) == 1
    assert seite.fehler == []


def test_schnellnotiz_doppelklick_ein_knoten(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    seite.get_by_role("button", name="Schnell notieren").click()
    seite.get_by_role("dialog").get_by_role("textbox").fill("Nur einmal")
    # zwei Klicks unmittelbar nacheinander (doppeltes Tippen bei langsamer Verbindung)
    seite.evaluate("() => { const b = [...document.querySelectorAll('dialog button')].find((x) => x.textContent === 'Speichern'); b.click(); b.click(); }")
    seite.locator("#liste .zeile", has_text="Nur einmal").wait_for()
    seite.wait_for_timeout(500)
    assert umgebung.knoten_ids() == ["nur_einmal"]


def test_suche_im_volltext(umgebung, seite):
    knoten_php(umgebung, "Lange Notiz", "Füllwort " * 700 + "Zauberwort steht ganz hinten.")
    knoten_php(umgebung, "Andere Notiz", "Nichts davon.")
    seite.goto(umgebung.seite + "#liste")
    zeilen(seite, 2)
    seite.get_by_role("searchbox").fill("zauberwort")   # steht erst nach Zeichen 6300, nicht im Kurztext
    zeile = seite.locator("#liste .zeile", has_text="Lange Notiz")
    zeile.wait_for()
    zeilen(seite, 1)
    assert "Zauberwort steht" in zeile.inner_text()   # Fundstelle statt Kurztext
    seite.get_by_role("button", name="quelle", exact=True).click()   # Typfilter gilt zusätzlich
    seite.get_by_text("Keine Treffer für diesen Filter.").wait_for()
    seite.get_by_role("button", name="quelle", exact=True).click()
    zeilen(seite, 1)
    seite.get_by_role("searchbox").fill("")
    zeilen(seite, 2)
    assert seite.fehler == []


def test_filter_tag_und_status(umgebung, seite):
    knoten_anlegen(seite, umgebung, [
        {"titel": "Eins", "tags": ["raum"], "status": "keim"},
        {"titel": "Zwei", "tags": ["graph"], "status": "in_arbeit"},
        {"titel": "Drei", "tags": ["raum", "graph"], "status": "in_arbeit"},
    ])
    seite.reload()
    zeilen(seite, 3)
    seite.get_by_role("button", name="in Arbeit", exact=True).click()
    zeilen(seite, 2)
    seite.get_by_label("Nach Tag filtern").select_option("raum")
    zeilen(seite, 1)
    assert "Drei" in seite.locator("#liste .zeile").inner_text()
    seite.get_by_role("button", name="in Arbeit", exact=True).click()
    zeilen(seite, 2)
    seite.get_by_label("Nach Tag filtern").select_option("")
    zeilen(seite, 3)


def test_ladefehler_zeigt_meldung(umgebung, seite):
    seite.route(lambda url: "aktion=uebersicht" in url,
                lambda r: r.fulfill(status=500, content_type="application/json", body='{"fehler":"Interner Fehler"}'))
    seite.goto(umgebung.seite + "#liste")
    seite.locator("#liste").get_by_text("Die Knoten konnten nicht geladen werden.").wait_for()
    assert seite.get_by_text("Noch keine Knoten").count() == 0


def knoten_anlegen(seite, umgebung, felder):
    """Legt Knoten über die API an (nach dem Laden einer Seite des Servers), Reihenfolge wie in felder."""
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    for f in felder:
        seite.evaluate("(f) => fetch('api.php', {method: 'POST', headers: {'X-Wissen': '1'}, body: JSON.stringify(Object.assign({aktion: 'anlegen'}, f))})", f)


def netz_drei_knoten(seite, umgebung):
    # beta verweist auf alpha (gültig) und auf eine fehlende ID, gamma verweist auf beta
    knoten_anlegen(seite, umgebung, [
        {"titel": "Alpha", "typ": "idee", "rumpf": "Start"},
        {"titel": "Beta", "typ": "konzept", "rumpf": "siehe [[alpha]] und [[gibt_es_nicht]]"},
        {"titel": "Gamma", "typ": "quelle", "status": "keim", "rumpf": "siehe [[beta]]"},
    ])
    seite.goto(umgebung.seite + "#netz")
    seite.reload()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.nodes().length > 0")


def test_netz_zeigt_knoten_und_kanten(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    assert seite.evaluate("window.__wissen.cy.nodes().length") == 3
    assert seite.evaluate("window.__wissen.cy.edges().length") == 2   # beta>alpha, gamma>beta; die fehlende Kante entfällt
    assert seite.fehler == []


def test_netz_position_bleibt(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.evaluate("() => { const n = window.__wissen.cy.$id('alpha'); n.position({x: 321, y: -123}); n.emit('dragfree'); }")
    seite.wait_for_timeout(1500)
    seite.reload()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.nodes().length === 3")
    pos = seite.evaluate("window.__wissen.cy.$id('alpha').position()")
    assert round(pos["x"]) == 321 and round(pos["y"]) == -123
    assert seite.fehler == []


def test_doppelklick_oeffnet_knoten(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.evaluate("window.__wissen.cy.$id('beta').emit('dbltap')")
    seite.wait_for_function("() => location.hash.startsWith('#k=beta')")


def test_netz_zeitlich_speichert_nicht(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.wait_for_timeout(1500)   # das erste freie Layout wird gespeichert
    abfrage = "fetch('api.php?aktion=uebersicht').then((r) => r.json()).then((d) => d.ansichten.frei.positionen)"
    vorher = seite.evaluate(abfrage)
    assert len(vorher) == 3
    seite.get_by_role("button", name="zeitlich").click()
    seite.wait_for_timeout(1500)
    assert seite.evaluate("window.__wissen.cy.$id('alpha').position().x") != vorher["alpha"][0] or vorher["alpha"][0] == 0
    assert seite.evaluate(abfrage) == vorher
    assert seite.get_by_role("button", name="thematisch").count() == 0


# ---- Knotenseite (Task 9) ----

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen", "gemeinsam", "wissen_lib.php")


def php_lib(umgebung, code, **env):
    """Führt PHP-Code mit geladener Bibliothek gegen den Datenordner der Umgebung aus; Werte kommen über getenv()."""
    e = dict(os.environ, WISSEN_ORDNER=umgebung.ordner, WISSEN_LIB=LIB, **env)
    r = subprocess.run([php_binary(), "-r", 'require getenv("WISSEN_LIB");' + code], env=e, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.strip()


def knoten_php(umgebung, titel, rumpf="", typ="idee"):
    return php_lib(umgebung, 'echo wissen_knoten_anlegen(["titel" => getenv("T"), "typ" => getenv("TYP"), "rumpf" => getenv("R")], "web")["id"];',
                   T=titel, R=rumpf, TYP=typ)


def png_bytes(w, h):
    raw = b"".join(b"\x00" + b"\x80\x40\x20" * w for _ in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def test_knoten_bearbeiten_und_speichern(umgebung, seite):
    id = knoten_php(umgebung, "Isovisten", "Ausgangstext")
    seite.goto(umgebung.seite + "#k=" + id)
    feld = seite.get_by_label("Text der Notiz")
    feld.wait_for()
    assert feld.input_value() == "Ausgangstext"
    feld.fill("Neuer Text mit [[andere_id]]")
    seite.get_by_label("Titel", exact=True).fill("Isovisten neu")
    seite.get_by_text("Ungespeicherte Änderungen").wait_for()
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    seite.reload()
    seite.get_by_label("Text der Notiz").wait_for()
    assert seite.get_by_label("Text der Notiz").input_value() == "Neuer Text mit [[andere_id]]"
    assert seite.get_by_label("Titel", exact=True).input_value() == "Isovisten neu"
    md = umgebung.knoten_datei(id)
    assert "Isovisten neu" in md and "Neuer Text mit [[andere_id]]" in md
    assert seite.fehler == []


def test_kopf_felder_tags_verweise(umgebung, seite):
    id = knoten_php(umgebung, "Kopf", "x")
    seite.goto(umgebung.seite + "#k=" + id)
    seite.locator("#knoten").get_by_label("Typ").select_option("quelle")
    seite.locator("#knoten").get_by_label("Status").select_option("in_arbeit")
    seite.locator("#knoten").get_by_label("Tags").fill("raum, graph ,, sicht")
    seite.locator("#knoten").get_by_label("Verweise").fill("10.1234/abc.5\nhttps://example.org/x\njavascript:alert(1)\nnur Text")
    seite.get_by_role("button", name="Speichern", exact=True).click()
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    md = umgebung.knoten_datei(id)
    assert "typ: quelle" in md and "status: in_arbeit" in md
    antwort = seite.evaluate("(id) => fetch('api.php?aktion=knoten&id=' + id).then((r) => r.json())", id)
    assert antwort["kopf"]["tags"] == ["raum", "graph", "sicht"]
    assert antwort["kopf"]["verweise"] == ["10.1234/abc.5", "https://example.org/x", "javascript:alert(1)", "nur Text"]
    links = seite.locator("#knoten .verweise a")
    assert links.count() == 2
    assert links.nth(0).get_attribute("href") == "https://doi.org/10.1234/abc.5"
    assert links.nth(1).get_attribute("href") == "https://example.org/x"
    assert seite.locator("#knoten a[href^='javascript']").count() == 0


def test_tabs_claude_und_gespraech(umgebung, seite):
    id = knoten_php(umgebung, "Mit Tabs", "Notiztext")
    php_lib(umgebung, 'wissen_tab_ablegen(getenv("ID"), "claude", getenv("T"), getenv("X"), "test");', ID=id, T="Stand der Dinge", X="Erste **Fassung**")
    php_lib(umgebung, 'wissen_tab_ablegen(getenv("ID"), "gespraech", "Gespräch", getenv("X"), "test");', ID=id, X="Wir sprachen über Sichtfelder.")
    seite.goto(umgebung.seite + "#k=" + id)
    tab = seite.get_by_role("tab", name="Claude (1)")
    tab.wait_for()
    assert seite.get_by_role("tab", name="Gespräch (1)").count() == 1
    tab.click()
    seite.get_by_text("Stand der Dinge").wait_for()
    assert seite.locator("#knoten strong", has_text="Fassung").count() == 1
    assert "tab=claude" in seite.evaluate("location.hash")
    seite.get_by_role("tab", name="Gespräch (1)").click()
    seite.get_by_text("Wir sprachen über Sichtfelder.").wait_for()
    assert seite.get_by_text("Stand der Dinge").is_hidden()
    seite.goto(umgebung.seite + "#k=" + id + "&tab=gespraech")
    seite.reload()
    seite.get_by_text("Wir sprachen über Sichtfelder.").wait_for()
    assert seite.fehler == []


def test_bild_einfuegen(umgebung, seite):
    id = knoten_php(umgebung, "Mit Bild", "Text")
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").wait_for()
    seite.locator("input[type=file]").set_input_files({"name": "Grosses Foto.png", "mimeType": "image/png", "buffer": png_bytes(2400, 300)})
    seite.wait_for_function("() => document.querySelector('textarea.editor').value.includes('medien/')")
    text = seite.get_by_label("Text der Notiz").input_value()
    assert "![" in text and "](medien/" + id + "/" in text
    seite.get_by_role("button", name="Vorschau").click()
    bild = seite.locator("#knoten .vorschau-text img")
    bild.wait_for()
    seite.wait_for_function("() => (() => { const i = document.querySelector('#knoten .vorschau-text img'); return i && i.complete && i.naturalWidth > 0; })()")
    assert seite.evaluate("document.querySelector('#knoten .vorschau-text img').naturalWidth") == 2000   # verkleinert
    seite.get_by_text("Ungespeicherte Änderungen").wait_for()
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    assert "](medien/" + id + "/" in umgebung.knoten_datei(id)
    assert seite.fehler == []


def test_konflikt(umgebung, seite):
    id = knoten_php(umgebung, "Streit", "Ursprung")
    seite.goto(umgebung.seite + "#k=" + id)
    feld = seite.get_by_label("Text der Notiz")
    feld.wait_for()
    php_lib(umgebung, '$k = wissen_knoten_lesen(getenv("ID")); wissen_knoten_speichern(getenv("ID"), [], "Fassung auf dem Server", $k["stand"], "test");', ID=id)
    feld.fill("Meine Fassung hier")
    seite.keyboard.press("Control+s")
    k = seite.locator(".konflikt")
    k.wait_for()
    assert "Meine Fassung hier" in k.locator(".spalte").nth(0).inner_text()
    assert "Fassung auf dem Server" in k.locator(".spalte").nth(1).inner_text()
    assert "Fassung auf dem Server" in umgebung.knoten_datei(id)
    k.get_by_role("button", name="Meine behalten").click()
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    assert seite.locator(".konflikt").count() == 0
    assert "Meine Fassung hier" in umgebung.knoten_datei(id)
    assert "Fassung auf dem Server" not in umgebung.knoten_datei(id)


def test_konflikt_server_uebernehmen(umgebung, seite):
    id = knoten_php(umgebung, "Streit zwei", "Ursprung")
    seite.goto(umgebung.seite + "#k=" + id)
    feld = seite.get_by_label("Text der Notiz")
    feld.wait_for()
    php_lib(umgebung, '$k = wissen_knoten_lesen(getenv("ID")); wissen_knoten_speichern(getenv("ID"), [], "Serverstand", $k["stand"], "test");', ID=id)
    feld.fill("Verworfene Fassung")
    seite.keyboard.press("Control+s")
    seite.locator(".konflikt").get_by_role("button", name="Server übernehmen").click()
    seite.wait_for_function("() => document.querySelector('textarea.editor') && document.querySelector('textarea.editor').value === 'Serverstand'")
    assert seite.locator(".konflikt").count() == 0
    assert seite.get_by_text("Ungespeicherte Änderungen").count() == 0
    assert "Verworfene" not in umgebung.knoten_datei(id)


def test_verbindung_fehlt_und_loesen(umgebung, seite):
    b = knoten_php(umgebung, "Beta Ziel", "Ziel")
    a = knoten_php(umgebung, "Alpha Quelle", "siehe [[tippfehler]] und [[" + b + "]]")
    php_lib(umgebung, 'wissen_verbindung_setzen(getenv("A"), getenv("B"), "claude", "gleiche Methode", "test"); wissen_verbindung_setzen(getenv("A"), "weg_da", "web", "", "test");', A=a, B=b)
    seite.goto(umgebung.seite + "#k=" + b)
    seite.locator(".verbindungen .eingehend").get_by_text("Alpha Quelle").wait_for()
    assert seite.locator(".verbindungen .eingehend").get_by_role("button").count() == 0   # nur Ausgehendes lässt sich lösen
    seite.locator(".verbindungen .eingehend a", has_text="Alpha Quelle").click()
    aus = seite.locator(".verbindungen .ausgehend")
    aus.get_by_text("gleiche Methode").wait_for()
    assert aus.get_by_text("Claude", exact=True).count() == 1
    assert aus.locator("li", has_text="weg_da").get_by_text("fehlt").count() == 1
    assert aus.locator("li", has_text="tippfehler").get_by_text("fehlt").count() == 1
    assert aus.get_by_role("button", name="lösen").count() == 2   # nur die zwei Listeneinträge, nicht die Verbindungen im Text
    assert aus.locator("li", has_text="tippfehler").get_by_role("button").count() == 0
    aus.locator("li", has_text="gleiche Methode").get_by_role("button", name="lösen").click()
    seite.wait_for_function("() => !document.querySelector('.ausgehend').textContent.includes('gleiche Methode')")
    antwort = seite.evaluate("(id) => fetch('api.php?aktion=knoten&id=' + id).then((r) => r.json())", a)
    assert [v["ziel"] for v in antwort["kopf"]["verbindungen"]] == ["weg_da"]
    assert "[[" + b + "]]" in antwort["rumpf"]
    assert seite.fehler == []


def test_papierkorb(umgebung, seite):
    id = knoten_php(umgebung, "Weg damit", "x")
    dialoge = []
    seite.on("dialog", lambda d: (dialoge.append(d.message), d.dismiss()))
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_role("button", name="In den Papierkorb").click()
    seite.get_by_text("Wirklich in den Papierkorb").wait_for()
    seite.get_by_role("button", name="Abbrechen").click()
    assert umgebung.knoten_ids() == [id]
    seite.get_by_role("button", name="In den Papierkorb").click()
    seite.get_by_role("button", name="Ja, in den Papierkorb").click()
    seite.wait_for_function("() => location.hash === '#liste'")
    assert umgebung.knoten_ids() == []
    assert dialoge == []


def test_warnung_vor_verlassen(umgebung, seite):
    id = knoten_php(umgebung, "Warnung", "alt")
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").fill("geändert")
    seite.get_by_role("link", name="← Liste").click()
    seite.get_by_text("Du hast ungespeicherte Änderungen").wait_for()
    assert seite.evaluate("location.hash").startswith("#k=")
    seite.get_by_role("button", name="Hier bleiben").click()
    assert seite.get_by_label("Text der Notiz").input_value() == "geändert"
    seite.get_by_role("link", name="← Liste").click()
    seite.get_by_role("button", name="Speichern und weiter").click()
    seite.wait_for_function("() => location.hash === '#liste'")
    assert "geändert" in umgebung.knoten_datei(id)
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").fill("verworfen")
    seite.get_by_role("link", name="← Liste").click()
    seite.get_by_role("button", name="Verwerfen und weiter").click()
    seite.wait_for_function("() => location.hash === '#liste'")
    assert "verworfen" not in umgebung.knoten_datei(id)


def test_vorschau_sicher(umgebung, seite):
    ziel = knoten_php(umgebung, "Ziel", "x")
    rumpf = ('<img src=x onerror="window.__xss=1"><script>window.__xss=2</script>\n\n[böse](javascript:window.__xss=3)\n\n'
             'siehe [[' + ziel + ']] und [[x"onclick="window.__xss=4]]')
    id = knoten_php(umgebung, "Sicher", rumpf)
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_role("button", name="Vorschau").click()
    seite.locator(".vorschau-text").get_by_role("link", name="Ziel").wait_for()
    assert seite.locator(".vorschau-text a[href='#k=" + ziel + "']").count() == 1
    assert seite.locator(".vorschau-text script").count() == 0
    assert seite.locator(".vorschau-text [onerror], .vorschau-text [onclick]").count() == 0
    assert seite.locator(".vorschau-text a[href^='javascript']").count() == 0
    seite.wait_for_timeout(300)
    assert seite.evaluate("window.__xss") is None


def test_knotenseite_handy(umgebung, browser):
    id = knoten_php(umgebung, "Handy", "Text " * 50)
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    s = ctx.new_page()
    s.goto(umgebung.seite + "#k=" + id)
    s.get_by_role("tab", name="Notiz").wait_for()
    assert s.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert s.get_by_label("Text der Notiz").bounding_box()["height"] >= 250
    ctx.close()


def test_bild_formate(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    r = seite.evaluate("""async () => {
      const m = await import('./js/bild.js');
      const mach = async (alpha, typ) => {
        const c = document.createElement('canvas'); c.width = 2400; c.height = 200;
        const g = c.getContext('2d');
        g.fillStyle = '#4080c0'; g.fillRect(0, alpha ? 100 : 0, 2400, alpha ? 100 : 200);
        const b = await new Promise((ok) => c.toBlob(ok, typ));
        return new File([b], 'x.' + typ.split('/')[1], { type: typ });
      };
      const aus = {};
      for (const [k, alpha, typ] of [['deckend', false, 'image/png'], ['transparent', true, 'image/png'], ['webp', false, 'image/webp']]) {
        const v = await m.verkleinern(await mach(alpha, typ));
        aus[k] = [v.blob.type, v.name];
      }
      return aus;
    }""")
    assert r["deckend"] == ["image/jpeg", "x.jpg"]
    assert r["transparent"] == ["image/png", "x.png"]
    assert r["webp"] == ["image/webp", "x.webp"]


def test_speichern_behaelt_listenverbindungen(umgebung, seite):
    b = knoten_php(umgebung, "Ziel B", "x")
    a = knoten_php(umgebung, "Quelle A", "alt")
    php_lib(umgebung, 'wissen_verbindung_setzen(getenv("A"), getenv("B"), "claude", "bleibt", "test");', A=a, B=b)
    seite.goto(umgebung.seite + "#k=" + a)
    seite.get_by_label("Text der Notiz").fill("neu bearbeitet")
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    antwort = seite.evaluate("(id) => fetch('api.php?aktion=knoten&id=' + id).then((r) => r.json())", a)
    assert [v["ziel"] for v in antwort["kopf"]["verbindungen"]] == [b]
    assert antwort["rumpf"] == "neu bearbeitet"
    seite.reload()
    seite.get_by_text("bleibt").wait_for()


def test_prototyp_ids_als_fehlende_ziele(umgebung, seite):
    id = knoten_php(umgebung, "Proto", "siehe [[constructor]] und [[__proto__]]")
    php_lib(umgebung, 'wissen_tab_ablegen(getenv("ID"), "claude", "Mit Link", "auch [[constructor]]", "test");', ID=id)
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_role("tab", name="Claude (1)").wait_for()
    aus = seite.locator(".verbindungen .ausgehend")
    assert aus.locator("li", has_text="constructor").get_by_text("fehlt").count() == 1
    assert aus.locator("li", has_text="__proto__").get_by_text("fehlt").count() == 1
    seite.get_by_role("button", name="Vorschau").click()
    seite.locator("#knoten .editor ~ .vorschau-text a[href='#k=constructor']").wait_for()
    seite.get_by_role("tab", name="Claude (1)").click()
    seite.get_by_text("Mit Link").wait_for()
    assert seite.fehler == []


def test_csp_blockt_externe_bilder(umgebung, seite):
    id = knoten_php(umgebung, "Extern", "![fremd](http://bild.example.invalid/pixel.png)")
    antworten, meldungen = [], []
    seite.on("response", lambda r: antworten.append(r.url))
    seite.on("console", lambda m: meldungen.append(m.text))
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_role("button", name="Vorschau").click()
    seite.locator(".vorschau-text img").wait_for(state="attached")
    seite.wait_for_timeout(500)
    assert not [u for u in antworten if "example.invalid" in u], antworten   # Anfrage wird blockiert, keine Antwort
    assert any("Content Security Policy" in m and "example.invalid" in m for m in meldungen), meldungen
    assert seite.evaluate("document.querySelector('.vorschau-text img').naturalWidth") == 0


HAND = """---
id: von_hand
titel: Von Hand geschrieben
typ: konzept         # idee | konzept | quelle
status: in_arbeit    # keim | in_arbeit
tags: [isovist, space-syntax]
erstellt: 2026-12-13T09:12
geaendert: 2026-12-13T09:12
herkunft: diktat
bearbeitet: true     # fertig
verweise:
  - wp-graph-weimar
verbindungen:
  - ziel: ziel_knoten
    von: claude      # claude | reinhard
    begruendung: Beide nutzen Sichtfelder.
    datum: 2026-12-13
---
Alter Text
"""


def test_hand_kopf_bleibt_beim_speichern(umgebung, seite):
    knoten_php(umgebung, "Ziel Knoten", "x")
    with open(os.path.join(umgebung.ordner, "knoten", "von_hand.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\ufeff" + HAND)   # mit BOM, wie manche Editoren speichern
    seite.goto(umgebung.seite + "#k=von_hand")
    feld = seite.get_by_label("Text der Notiz")
    feld.wait_for()
    assert seite.locator("#knoten").get_by_label("Typ").input_value() == "konzept"
    assert seite.locator("#knoten").get_by_label("Tags").input_value() == "isovist, space-syntax"
    seite.locator(".verbindungen").get_by_text("Beide nutzen Sichtfelder.").wait_for()
    feld.fill("Neuer Text")
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    k = seite.evaluate("() => fetch('api.php?aktion=knoten&id=von_hand').then((r) => r.json())")
    assert k["rumpf"] == "Neuer Text" and k["unklar"] == []
    assert k["kopf"]["tags"] == ["isovist", "space-syntax"] and k["kopf"]["typ"] == "konzept" and k["kopf"]["status"] == "in_arbeit"
    assert k["kopf"]["verweise"] == ["wp-graph-weimar"] and k["kopf"]["bearbeitet"] is True and k["kopf"]["herkunft"] == "diktat"
    assert k["kopf"]["verbindungen"] == [{"ziel": "ziel_knoten", "von": "claude", "begruendung": "Beide nutzen Sichtfelder.", "datum": "2026-12-13"}]
    assert seite.fehler == []


def test_hand_kopf_unbekannter_typ_und_unklare_zeile(umgebung, seite):
    pfad = os.path.join(umgebung.ordner, "knoten", "eigen.md")
    knoten_php(umgebung, "Platzhalter", "x")   # legt den Datenordner an
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write("---\ntitel: Eigen\ntyp: notiz\ntags: [a]\n---\nText\n")
    seite.goto(umgebung.seite + "#k=eigen")
    seite.get_by_label("Text der Notiz").wait_for()
    assert seite.locator("#knoten").get_by_label("Typ").input_value() == "notiz"   # unbekannter Typ bleibt sichtbar
    seite.get_by_label("Text der Notiz").fill("Text zwei")
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    md = umgebung.knoten_datei("eigen")
    assert "typ: notiz" in md and 'tags: ["a"]' in md and "Text zwei" in md   # nicht angefasste Felder bleiben
    # Eine Zeile, die die App nicht versteht: Hinweis beim Öffnen, Speichern verweigert mit Meldung, Datei unverändert
    unklar = "---\ntitel: Eigen\nnotiz: |\n  Blocktext\n---\nText\n"
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(unklar)
    seite.reload()
    seite.get_by_text("enthalten Zeilen, die die App nicht versteht").wait_for()
    assert seite.get_by_label("Text der Notiz").get_attribute("readonly") is not None   # Editor gesperrt
    seite.keyboard.press("Control+s")
    seite.locator("#knoten .meldung", has_text="von Hand bearbeitet").wait_for()
    with open(pfad, encoding="utf-8", newline="") as f:
        assert f.read() == unklar


# ---- Stufe 2, Task 3: Idee erzählen, Eingang abhaken, Entwurf, Konflikt ----

def test_idee_erzaehlen_sichtbar(umgebung_mit_link, seite):
    seite.goto(umgebung_mit_link.seite + "#liste")
    a = seite.locator("#idee-erzaehlen")
    a.wait_for(state="visible")
    assert a.get_attribute("href") == PROJEKT
    assert seite.fehler == []


def test_idee_erzaehlen_ohne_link_versteckt(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    assert seite.locator("#idee-erzaehlen").is_hidden()


def eingang_php(umgebung, titel="Offene Notiz", rumpf="Rohtext"):
    return php_lib(umgebung, 'echo wissen_knoten_anlegen(["titel" => getenv("T"), "typ" => "idee", "rumpf" => getenv("R"), "bearbeitet" => false], "web")["id"];',
                   T=titel, R=rumpf)


def test_eingang_abhaken(umgebung, seite):
    id = eingang_php(umgebung)
    seite.goto(umgebung.seite + "#k=" + id)
    hinweis = seite.get_by_text("Eingang: Diese Notiz wartet darauf, dass Claude sie zusammenfasst und verbindet.")
    hinweis.wait_for()
    assert "bearbeitet: false" in umgebung.knoten_datei(id)
    seite.get_by_role("button", name="Als bearbeitet markieren").click()
    hinweis.wait_for(state="detached")
    assert "bearbeitet: true" in umgebung.knoten_datei(id)
    assert "Rohtext" in umgebung.knoten_datei(id)
    assert seite.fehler == []


def test_eingang_bearbeiten_aendert_bearbeitet_nicht(umgebung, seite):
    id = eingang_php(umgebung)
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").fill("Neuer Text")
    seite.keyboard.press("Control+s")
    seite.get_by_text("Gespeichert", exact=True).wait_for()
    assert "bearbeitet: false" in umgebung.knoten_datei(id)
    assert seite.get_by_text("Eingang: Diese Notiz wartet").count() == 1


def test_bearbeiteter_knoten_ohne_eingangshinweis(umgebung, seite):
    id = knoten_php(umgebung, "Fertig", "x")
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").wait_for()
    assert seite.get_by_text("Eingang: Diese Notiz wartet").count() == 0


def test_unklar_editor_gesperrt(umgebung, seite):
    knoten_php(umgebung, "Platzhalter", "x")
    with open(os.path.join(umgebung.ordner, "knoten", "eigen.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("---\ntitel: Eigen\nnotiz: |\n  Blocktext\n---\nText\n")
    seite.goto(umgebung.seite + "#k=eigen")
    seite.get_by_text("enthalten Zeilen, die die App nicht versteht").wait_for()
    feld = seite.get_by_label("Text der Notiz")
    assert feld.get_attribute("readonly") is not None
    assert seite.get_by_role("button", name="Speichern").is_disabled()


def test_schnellnotiz_session_entwurf(umgebung, seite):
    seite.goto(umgebung.seite + "#liste")
    seite.get_by_text("Noch keine Knoten").wait_for()
    seite.evaluate("() => localStorage.setItem('wissen.schnellnotiz.entwurf', 'Alter Entwurf')")
    seite.get_by_role("button", name="Schnell notieren").click()
    feld = seite.get_by_role("dialog").get_by_role("textbox")
    assert feld.input_value() == "Alter Entwurf"
    assert seite.evaluate("() => localStorage.getItem('wissen.schnellnotiz.entwurf')") is None
    feld.fill("Neuer Entwurf")
    assert seite.evaluate("() => sessionStorage.getItem('wissen.schnellnotiz.entwurf')") == "Neuer Entwurf"
    assert seite.evaluate("() => localStorage.getItem('wissen.schnellnotiz.entwurf')") is None
    assert seite.fehler == []


def test_konflikt_nach_ergaenzung(umgebung, seite):
    id = knoten_php(umgebung, "Streit drei", "Ursprung")
    seite.goto(umgebung.seite + "#k=" + id)
    feld = seite.get_by_label("Text der Notiz")
    feld.wait_for()
    php_lib(umgebung, 'wissen_knoten_ergaenzen(getenv("ID"), "Claudes Ergänzung", "mcp");', ID=id)
    feld.fill("Meine Fassung hier")
    seite.keyboard.press("Control+s")
    k = seite.locator(".konflikt")
    k.wait_for()
    assert "Meine Fassung hier" in k.locator(".spalte").nth(0).inner_text()
    assert "Claudes Ergänzung" in k.locator(".spalte").nth(1).inner_text()
    assert "Claudes Ergänzung" in umgebung.knoten_datei(id)


# --- Aktualisierung ohne Neuladen (Knoten, die der Konnektor oder ein anderes Gerät anlegt) ---

def test_neuer_knoten_erscheint_in_liste(umgebung, seite):
    knoten_php(umgebung, "Erster", "eins")
    seite.goto(umgebung.seite + "#liste")
    seite.locator("#liste .zeile", has_text="Erster").wait_for()
    knoten_php(umgebung, "Aus dem Diktat", "zwei")
    assert seite.evaluate("window.__wissen.nachsehen()") is True
    zeile = seite.locator("#liste .zeile", has_text="Aus dem Diktat")
    zeile.wait_for()
    assert "neu" in zeile.get_attribute("class")
    assert seite.evaluate("window.__wissen.nachsehen()") is False   # nichts Neues: keine zweite Änderung
    assert seite.fehler == []


def test_neuer_knoten_erscheint_im_netz_ohne_neuaufbau(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.wait_for_timeout(1500)   # erstes Layout gespeichert
    vorher = seite.evaluate("() => { window.__altesNetz = window.__wissen.cy; const o = {};"
                            " window.__wissen.cy.nodes().forEach((n) => { o[n.id()] = n.position(); }); return o; }")
    id = knoten_php(umgebung, "Delta", "baut auf [[alpha]] auf")
    seite.evaluate("window.dispatchEvent(new Event('focus'))")   # zurück ins Fenster: sofort nachsehen
    seite.wait_for_function("(id) => window.__wissen.cy.$id(id).nonempty()", arg=id)
    assert seite.evaluate("window.__wissen.cy === window.__altesNetz")   # kein Neuaufbau, Ansicht bleibt
    assert seite.evaluate("window.__wissen.cy.nodes().length") == 4
    assert seite.evaluate("(id) => window.__wissen.cy.$id('e:' + id + '>alpha').nonempty()", id)
    assert seite.evaluate("(id) => window.__wissen.cy.$id(id).hasClass('neu')", id)
    nachher = seite.evaluate("() => { const o = {}; window.__wissen.cy.nodes().forEach((n) => { o[n.id()] = n.position(); }); return o; }")
    for k, p in vorher.items():
        assert round(nachher[k]["x"]) == round(p["x"]) and round(nachher[k]["y"]) == round(p["y"]), k
    seite.wait_for_timeout(1500)   # die Lage des neuen Knotens wird gespeichert
    pos = seite.evaluate("fetch('api.php?aktion=uebersicht').then((r) => r.json()).then((d) => d.ansichten.frei.positionen)")
    assert id in pos
    assert seite.fehler == []


def test_papierkorb_loest_linien_beim_nachbarn(umgebung, seite):
    # Delta verbindet im Kopf mit Beta, Alpha verlinkt Beta im Text; Beta in den Papierkorb: keine Linie zu Beta bleibt
    knoten_anlegen(seite, umgebung, [
        {"titel": "Beta", "typ": "konzept", "rumpf": "Mitte"},
        {"titel": "Alpha", "typ": "idee", "rumpf": "siehe [[beta]]"},
        {"titel": "Delta", "typ": "idee", "rumpf": "Rand"},
    ])
    php_lib(umgebung, 'wissen_verbindung_zeichnen("delta", "beta", "test");')
    seite.goto(umgebung.seite + "#netz")
    seite.reload()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.nodes().length === 3")
    assert seite.evaluate("window.__wissen.cy.edges().length") == 2
    php_lib(umgebung, 'wissen_papierkorb("beta", "web");')
    assert seite.evaluate("window.__wissen.nachsehen()") is True
    seite.wait_for_function("() => window.__wissen.cy.$id('beta').empty()")
    assert seite.evaluate("window.__wissen.cy.edges().length") == 0
    antwort = seite.evaluate("fetch('api.php?aktion=knoten&id=delta').then((r) => r.json())")
    assert antwort["kopf"]["verbindungen"] == []
    assert seite.fehler == []


def test_geaenderter_titel_und_entfernter_knoten_im_netz(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    php_lib(umgebung, 'wissen_papierkorb("gamma", "web");')
    assert seite.evaluate("window.__wissen.nachsehen()") is True
    seite.wait_for_function("() => window.__wissen.cy.$id('gamma').empty()")
    assert seite.evaluate("window.__wissen.cy.edges().length") == 1   # gamma>beta ist mit gamma verschwunden
    assert seite.fehler == []


def test_nachsehen_laesst_offene_bearbeitung_stehen(umgebung, seite):
    id = knoten_php(umgebung, "Offen", "alt")
    seite.goto(umgebung.seite + "#k=" + id)
    seite.get_by_label("Text der Notiz").fill("halb geschrieben")
    knoten_php(umgebung, "Anderswo angelegt", "neu")
    assert seite.evaluate("window.__wissen.nachsehen()") is True
    assert seite.evaluate("location.hash").startswith("#k=" + id)
    assert seite.get_by_label("Text der Notiz").input_value() == "halb geschrieben"
    assert seite.evaluate("window.__wissen.zustand.knoten.length") == 2
    assert seite.fehler == []


def test_nachsehen_ohne_netz_fehler_bleibt_still(umgebung, seite):
    knoten_php(umgebung, "Da", "eins")
    seite.goto(umgebung.seite + "#liste")
    seite.locator("#liste .zeile", has_text="Da").wait_for()
    seite.route("**/api.php?aktion=uebersicht*", lambda r: r.abort())
    assert seite.evaluate("window.__wissen.nachsehen()") is False
    assert seite.locator("#fehler").is_hidden()   # kurzer Ausfall: keine Fehlermeldung, die Liste bleibt
    assert seite.locator("#liste .zeile", has_text="Da").count() == 1


# --- Verbindungen im Netz zeichnen ---

def tippen(seite, id):
    seite.evaluate("(id) => window.__wissen.cy.$id(id).emit('tap')", id)


def test_verbinden_zeichnen_mit_grund(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    knopf = seite.get_by_role("button", name="+ verbinden")
    knopf.click()
    assert knopf.get_attribute("aria-pressed") == "true"
    seite.get_by_text("Ersten Knoten wählen").wait_for()
    tippen(seite, "alpha")
    seite.get_by_text("Zweiten Knoten wählen").wait_for()
    tippen(seite, "gamma")
    seite.wait_for_function("() => window.__wissen.cy.$id('e:alpha>gamma').nonempty()")
    grund = seite.get_by_label("Warum? (optional)")
    grund.wait_for()
    assert '"von":"reinhard"' in umgebung.knoten_datei("alpha")
    grund.fill("gleiche Quelle")
    grund.press("Enter")
    seite.wait_for_function("() => window.__wissen.cy.$id('e:alpha>gamma').data('grund') === 'gleiche Quelle'")
    grund.wait_for(state="hidden")   # nach dem Speichern schließt sich das Feld
    seite.get_by_text("Grund gespeichert.").wait_for()
    assert "gleiche Quelle" in umgebung.knoten_datei("alpha")
    assert seite.evaluate("window.__wissen.cy.$id('e:alpha>gamma').data('von')") == "hand"
    assert "gleiche Quelle" not in umgebung.knoten_datei("alpha").split("---")[-1]   # nicht im Text
    assert knopf.get_attribute("aria-pressed") == "true"   # weiterzeichnen möglich
    seite.keyboard.press("Escape")
    seite.keyboard.press("Escape")
    assert knopf.get_attribute("aria-pressed") == "false"
    assert seite.fehler == []


def test_verbinden_vorhandene_verbindung(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    vorher = umgebung.knoten_datei("alpha")
    seite.get_by_role("button", name="+ verbinden").click()
    tippen(seite, "alpha")
    tippen(seite, "beta")   # beta verweist im Text schon auf alpha
    seite.get_by_text("Diese Verbindung gibt es schon.").wait_for()
    seite.get_by_text("steht im Text von Beta").wait_for()
    assert umgebung.knoten_datei("alpha") == vorher
    assert seite.evaluate("window.__wissen.cy.edges().length") == 2
    assert seite.fehler == []


def test_verbinden_gleicher_knoten_hebt_auswahl_auf(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.get_by_role("button", name="+ verbinden").click()
    tippen(seite, "alpha")
    tippen(seite, "alpha")
    seite.get_by_text("Ersten Knoten wählen").wait_for()
    assert '"von":"reinhard"' not in umgebung.knoten_datei("alpha")
    assert seite.evaluate("location.hash") == "#netz"   # zweites Tippen öffnet im Zeichenmodus keine Knotenseite


def test_gezeichnete_verbindung_loesen(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.get_by_role("button", name="+ verbinden").click()
    tippen(seite, "alpha")
    tippen(seite, "gamma")
    seite.get_by_label("Warum? (optional)").wait_for()
    seite.get_by_role("button", name="Verbindung lösen").click()
    seite.wait_for_function("() => window.__wissen.cy.$id('e:alpha>gamma').empty()")
    assert '"von":"reinhard"' not in umgebung.knoten_datei("alpha")
    assert seite.fehler == []


def test_kante_aus_text_antippen(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    seite.evaluate("window.__wissen.cy.$id('e:beta>alpha').emit('tap')")
    seite.get_by_text("steht im Text von Beta").wait_for()
    assert seite.get_by_role("button", name="Verbindung lösen").count() == 0
    seite.get_by_role("link", name="Zum Text von Beta").click()
    seite.wait_for_function("() => location.hash.startsWith('#k=beta')")
    assert seite.fehler == []


def test_claude_kante_antippen_zeigt_grund(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    php_lib(umgebung, 'wissen_verbindung_setzen("gamma", "alpha", "claude", "beide über Sichtbarkeit", "mcp");')
    seite.evaluate("window.__wissen.nachsehen()")
    seite.wait_for_function("() => window.__wissen.cy.$id('e:gamma>alpha').nonempty()")
    seite.evaluate("window.__wissen.cy.$id('e:gamma>alpha').emit('tap')")
    seite.get_by_text("Verbindung von Claude").wait_for()
    seite.get_by_text("beide über Sichtbarkeit").wait_for()
    seite.get_by_role("button", name="Schließen").click()
    seite.get_by_text("Verbindung von Claude").wait_for(state="hidden")
    assert seite.fehler == []


def test_netz_ohne_pfeile_und_knotenseite_eine_liste(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    assert seite.evaluate("window.__wissen.cy.$id('e:beta>alpha').style('target-arrow-shape')") == "none"
    seite.goto(umgebung.seite + "#k=alpha")
    box = seite.locator(".verbindungen")
    box.get_by_text("Beta").wait_for()
    assert box.get_by_text("dort eingetragen").count() == 1
    assert box.locator("h2").count() == 1   # eine Liste statt ausgehend/eingehend
    assert "null" not in box.inner_text()
    assert seite.fehler == []


# ---- Vorschläge und Ansicht „thematisch“ (Stufe 3, Task 3) ----

def vorschlaege_einreichen(umgebung, liste):
    """Reicht Vorschläge über die Bibliothek ein und gibt alle gespeicherten Vorschläge zurück."""
    php_lib(umgebung, 'wissen_vorschlaege_einreichen(json_decode(getenv("L"), true), "analyse");', L=json.dumps(liste))
    return json.loads(php_lib(umgebung, 'echo json_encode(wissen_vorschlaege());'))


def vorschlag_id(alle, art):
    return next(v["id"] for v in alle if v["art"] == art)


def test_vorschlaege_liste_annehmen_ablehnen(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    vorschlaege_einreichen(umgebung, [
        {"art": "verbindung", "knoten": ["alpha", "gamma"], "begruendung": "beide über Sichtbarkeit", "staerke": 0.9},
        {"art": "tag", "knoten": ["beta"], "wert": "space syntax", "begruendung": "kommt im Text vor", "staerke": 0.4},
    ])
    seite.reload()
    nav = seite.get_by_role("link", name="Vorschläge (2)")
    nav.wait_for()
    nav.click()
    liste = seite.locator("#vorschlaege li")
    liste.first.wait_for()
    assert liste.count() == 2
    assert "Alpha und Gamma verbinden" in liste.first.inner_text()   # stärkster zuerst
    assert "beide über Sichtbarkeit" in liste.first.inner_text()
    liste.first.get_by_role("button", name="annehmen").click()
    seite.get_by_role("link", name="Vorschläge (1)").wait_for()
    assert seite.locator("#vorschlaege li").count() == 1
    seite.get_by_role("link", name="Netz").click()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.$id('e:alpha>gamma').nonempty()")
    assert seite.evaluate("window.__wissen.cy.$id('e:alpha>gamma').data('von')") == "claude"
    assert seite.evaluate("window.__wissen.cy.$id('e:alpha>gamma').style('line-style')") == "solid"
    assert '"von":"claude"' in umgebung.knoten_datei("alpha")
    seite.get_by_role("link", name="Vorschläge (1)").click()
    seite.locator("#vorschlaege li").get_by_role("button", name="ablehnen").click()
    seite.locator("#vorschlaege").get_by_text("Keine offenen Vorschläge.").wait_for()
    assert seite.locator("#vorschlaege li").count() == 0
    assert seite.get_by_role("link", name="Vorschläge").count() == 0   # ohne offene Vorschläge nicht in der Navigation
    assert "space syntax" not in umgebung.knoten_datei("beta")
    # die Ansicht #vorschlaege funktioniert auch ohne Eintrag in der Navigation
    seite.goto(umgebung.seite + "#vorschlaege")
    seite.locator("#vorschlaege").get_by_text("Keine offenen Vorschläge.").wait_for()
    assert seite.fehler == []


def test_vorschlag_gestrichelt_im_netz(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    alle = vorschlaege_einreichen(umgebung, [{"art": "verbindung", "knoten": ["alpha", "gamma"], "begruendung": "beide über Sichtbarkeit", "staerke": 0.9}])
    vid = alle[0]["id"]
    seite.reload()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.nodes().length === 3")
    kante = "window.__wissen.cy.$id('v:%s')" % vid
    assert seite.evaluate(kante + ".length") == 0   # Chip aus: keine Vorschlagskanten
    chip = seite.get_by_role("button", name="Vorschläge")
    chip.click()
    assert chip.get_attribute("aria-pressed") == "true"
    seite.wait_for_function("() => " + kante + ".nonempty()")
    assert seite.evaluate(kante + ".style('line-style')") == "dashed"
    assert seite.evaluate("window.__wissen.cy.edges('[!vorschlag]').length") == 2
    tippen(seite, "v:" + vid)
    feld = seite.locator(".kantenfeld")
    feld.get_by_text("beide über Sichtbarkeit").wait_for()
    feld.get_by_role("button", name="ablehnen").wait_for()
    feld.get_by_role("button", name="annehmen").click()
    seite.wait_for_function("() => " + kante + ".empty() && window.__wissen.cy.$id('e:alpha>gamma').nonempty()")
    assert seite.evaluate("window.__wissen.cy.$id('e:alpha>gamma').data('von')") == "claude"
    assert seite.get_by_role("link", name="Vorschläge").count() == 0
    assert seite.fehler == []


def test_vorschlagskante_zaehlt_nicht_als_verbindung(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    alle = vorschlaege_einreichen(umgebung, [{"art": "verbindung", "knoten": ["alpha", "gamma"], "begruendung": "beide über Sichtbarkeit"}])
    vid = alle[0]["id"]
    seite.reload()
    seite.wait_for_function("() => window.__wissen.cy && window.__wissen.cy.nodes().length === 3")
    seite.get_by_role("button", name="Vorschläge").click()
    seite.wait_for_function("() => window.__wissen.cy.$id('v:%s').nonempty()" % vid)
    seite.get_by_role("button", name="+ verbinden").click()
    tippen(seite, "alpha")
    tippen(seite, "gamma")
    seite.wait_for_function("() => window.__wissen.cy.$id('e:alpha>gamma').nonempty()")
    assert seite.get_by_text("Diese Verbindung gibt es schon.").count() == 0
    assert '"von":"reinhard"' in umgebung.knoten_datei("alpha")
    # Annehmen danach: kein Fehler, keine zweite Verbindung
    seite.goto(umgebung.seite + "#vorschlaege")
    seite.locator("#vorschlaege li").get_by_role("button", name="annehmen").click()
    seite.locator("#vorschlaege").get_by_text("Keine offenen Vorschläge.").wait_for()
    assert umgebung.knoten_datei("alpha").count('"ziel":"gamma"') == 1
    assert '"von":"claude"' not in umgebung.knoten_datei("alpha")
    assert seite.fehler == []


def test_knotenseite_vorschlaege(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    vorschlaege_einreichen(umgebung, [
        {"art": "tag", "knoten": ["alpha"], "wert": "space syntax", "begruendung": "kommt im Text vor", "staerke": 0.8},
        {"art": "grund", "knoten": ["alpha", "beta"], "wert": "gleiche Quelle", "begruendung": "beide zitieren dieselbe Arbeit", "staerke": 0.6},
        {"art": "tag", "knoten": ["gamma"], "wert": "fremd", "begruendung": "anderer Knoten"},
    ])
    beta_vorher = umgebung.knoten_datei("beta").split("---")[-1]
    seite.goto(umgebung.seite + "#k=alpha")
    seite.reload()
    box = seite.locator(".vorschlaege")
    box.get_by_role("heading", name="Vorschläge").wait_for()
    assert box.locator("li").count() == 2   # nur die zu Alpha
    box.get_by_text("Tag ‚space syntax‘ für Alpha").wait_for()
    box.get_by_text("Grund für Alpha – Beta: gleiche Quelle").wait_for()
    box.locator("li").filter(has_text="Tag ‚space syntax‘").get_by_role("button", name="annehmen").click()
    seite.wait_for_function("() => [...document.querySelectorAll('input')].some((i) => i.value.includes('space syntax'))")   # frisch gelesen, nicht dirty
    assert "space syntax" in umgebung.knoten_datei("alpha")
    assert box.locator("li").count() == 1
    box.locator("li").get_by_role("button", name="annehmen").click()
    seite.wait_for_function("() => document.querySelectorAll('.vorschlaege li').length === 0")
    beta = umgebung.knoten_datei("beta")
    assert "gleiche Quelle" in beta and '"von":"reinhard"' in beta
    assert beta.split("---")[-1] == beta_vorher   # der Text bleibt Byte für Byte
    assert seite.fehler == []


def test_knotenseite_vorschlag_bei_offener_bearbeitung(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    vorschlaege_einreichen(umgebung, [{"art": "tag", "knoten": ["alpha"], "wert": "space syntax", "begruendung": "kommt im Text vor"}])
    seite.goto(umgebung.seite + "#k=alpha")
    seite.reload()
    editor = seite.get_by_label("Text der Notiz")
    editor.wait_for()
    editor.fill("Start und eigene Gedanken")
    seite.locator(".vorschlaege").get_by_role("button", name="annehmen").click()
    seite.get_by_text("auf dem Server geändert").wait_for()
    assert editor.input_value() == "Start und eigene Gedanken"   # offene Bearbeitung bleibt
    assert not any("space syntax" in v for v in seite.eval_on_selector_all("input", "(a) => a.map((i) => i.value)"))
    assert "space syntax" in umgebung.knoten_datei("alpha")
    seite.get_by_role("button", name="Speichern", exact=True).click()
    seite.get_by_text("Der Knoten wurde inzwischen woanders geändert").wait_for()   # der normale Abgleich
    assert seite.fehler == []


def test_vorschlag_veraltet(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    vorschlaege_einreichen(umgebung, [{"art": "verbindung", "knoten": ["alpha", "gamma"], "begruendung": "beide über Sichtbarkeit"}])
    php_lib(umgebung, 'wissen_papierkorb("gamma", "web");')
    seite.goto(umgebung.seite + "#vorschlaege")
    seite.reload()
    # Der Papierkorb hat den Vorschlag schon veraltet gesetzt: er steht nicht mehr unter den offenen.
    seite.locator("#vorschlaege").get_by_text("Keine offenen Vorschläge.").wait_for()
    assert '"ziel":"gamma"' not in umgebung.knoten_datei("alpha")
    assert seite.fehler == []


def test_thematisch_ansicht(umgebung, seite):
    netz_drei_knoten(seite, umgebung)
    assert seite.get_by_role("button", name="thematisch").count() == 0 or not seite.get_by_role("button", name="thematisch").is_visible()
    seite.wait_for_timeout(1500)   # das erste freie Layout wird gespeichert
    abfrage = "fetch('api.php?aktion=uebersicht').then((r) => r.json()).then((d) => d.ansichten.frei.positionen)"
    frei = seite.evaluate(abfrage)
    assert len(frei) == 3
    # die Auswertung kommt erst jetzt: die Seite holt sie beim Nachsehen
    php_lib(umgebung, 'wissen_ansicht_thematisch_setzen(["alpha" => [0, 0], "beta" => [300, 0]], [["name" => "Sichtbarkeit", "knoten" => ["alpha", "beta"]], ["name" => "", "knoten" => ["gamma"]]]);')   # die zweite Gruppe ist unbenannt: keine Beschriftung
    seite.evaluate("window.__wissen.nachsehen()")
    chip = seite.get_by_role("button", name="thematisch")
    chip.wait_for()
    chip.click()
    assert chip.get_attribute("aria-pressed") == "true"
    pos = lambda i: seite.evaluate("(i) => window.__wissen.cy.$id(i).position()", i)
    assert abs(pos("alpha")["x"]) < 1 and abs(pos("alpha")["y"]) < 1
    assert abs(pos("beta")["x"] - 300) < 1
    g = pos("gamma")   # ohne thematische Position: bei seinem Nachbarn Beta
    assert abs(g["x"] - 300) < 150 and abs(g["y"]) < 150
    assert seite.evaluate("window.__wissen.cy.$id('gamma').visible()")
    assert seite.evaluate("window.__wissen.cy.nodes('.gruppe').map((n) => n.data('label'))") == ["Sichtbarkeit"]   # unbenannte Gruppe ohne Beschriftung
    assert seite.evaluate("window.__wissen.cy.nodes('.gruppe')[0].style('events')") == "no"
    seite.wait_for_timeout(1500)
    assert seite.evaluate(abfrage) == frei   # thematisch überschreibt „frei“ nicht
    seite.get_by_role("button", name="frei", exact=True).click()
    seite.wait_for_function("() => window.__wissen.cy.nodes('.gruppe').length === 0")
    assert seite.evaluate("window.__wissen.cy.nodes().length") == 3
    p = seite.evaluate("window.__wissen.cy.$id('alpha').position()")
    assert round(p["x"]) == frei["alpha"][0] and round(p["y"]) == frei["alpha"][1]
    seite.wait_for_timeout(1500)
    assert seite.evaluate(abfrage) == frei
    assert seite.fehler == []
