"""Tests für Bau und Hochladen des Wissensmanagements (wissen/werkzeuge/hochladen.py). Aufruf: python -m pytest tests/test_wissen_bau.py -q"""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen", "werkzeuge"))
import hochladen as h  # noqa: E402
import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _ohne_echte_projekt_adresse(monkeypatch, tmp_path):
    """Tests lesen nie die echte Projekt-Adresse des Rechners."""
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", str(tmp_path / "keine_projekt_datei.json"))


def test_bauen_legt_beide_ordner_an(tmp_path):
    r = h.bauen(tmp_path)
    assert set(r) == {"intern/wissen", "dienst/wissen"}
    for n in ("mcp.php", ".htaccess", "wissen_lib.php"):
        assert (r["dienst/wissen"] / n).is_file(), n
    assert (r["intern/wissen"] / "wissen_lib.php").is_file()
    assert (r["intern/wissen"] / "index.html").is_file()


def test_bauen_keine_daten(tmp_path):
    r = h.bauen(tmp_path)
    for p in tmp_path.rglob("*"):
        assert p.suffix != ".md" and p.name != "wissen.json", p
    assert not (r["dienst/wissen"] / "beispiele").exists()


def test_versionieren(tmp_path):
    (tmp_path / "js").mkdir()
    (tmp_path / "js" / "haupt.js").write_text("x", encoding="utf-8")
    html = ('<script type="module" src="js/haupt.js"></script>'
            '<script src="https://cdn.example/x.js"></script>')
    aus = h.versionieren(html, tmp_path)
    assert 'src="js/haupt.js?v=' in aus
    import re
    assert re.search(r'src="js/haupt\.js\?v=[0-9a-f]{8}"', aus)
    assert 'src="https://cdn.example/x.js"' in aus


def test_bauen_web_allowlist(tmp_path):
    web = tmp_path / "web"
    for rel in ("index.html", "js/a.js", "js/a.test.mjs", "vendor/VERSIONEN.md", "notes.md", "conf.json", "htaccess"):
        (web / rel).parent.mkdir(parents=True, exist_ok=True)
        (web / rel).write_text("x", encoding="utf-8")
    r = h.bauen(tmp_path / "bau", web=web)
    dateien = {p.relative_to(r["intern/wissen"]).as_posix() for p in r["intern/wissen"].rglob("*") if p.is_file()}
    assert dateien == {"index.html", "js/a.js", ".htaccess", "wissen_lib.php"}


def test_module_importe_versioniert(tmp_path):
    import re
    web = tmp_path / "web"
    (web / "js").mkdir(parents=True)
    (web / "index.html").write_text('<script type="module" src="js/haupt.js"></script>', encoding="utf-8")
    (web / "js" / "haupt.js").write_text("import * as api from './api.js';\nimport { a } from './modell.js';\n", encoding="utf-8")
    (web / "js" / "api.js").write_text("import { a } from './modell.js';\nexport const x = 1;\n", encoding="utf-8")
    (web / "js" / "modell.js").write_text("export const a = 1;\n", encoding="utf-8")
    r = h.bauen(tmp_path / "bau", web=web)
    js = r["intern/wissen"] / "js"
    for n in ("haupt.js", "api.js"):
        t = (js / n).read_text(encoding="utf-8")
        assert not re.search(r"from '\./[a-z]+\.js'", t), t
        assert re.search(r"from '\./modell\.js\?v=[0-9a-f]{8}'", t), t
    v1 = re.search(r"modell\.js\?v=([0-9a-f]{8})", (js / "haupt.js").read_text(encoding="utf-8")).group(1)
    v2 = re.search(r"modell\.js\?v=([0-9a-f]{8})", (js / "api.js").read_text(encoding="utf-8")).group(1)
    assert v1 == v2  # ein Modul, eine Adresse
    # Änderung an einem Modul ändert die Kennung von haupt.js im HTML
    html1 = (r["intern/wissen"] / "index.html").read_text(encoding="utf-8")
    (web / "js" / "modell.js").write_text("export const a = 2;\n", encoding="utf-8")
    r = h.bauen(tmp_path / "bau", web=web)
    assert (r["intern/wissen"] / "index.html").read_text(encoding="utf-8") != html1
    assert "modell.js" in (js / "haupt.js").read_text(encoding="utf-8")


def test_user_ini_wird_ausgeliefert(tmp_path):
    web = tmp_path / "web"
    web.mkdir()
    for rel in ("index.html", "user.ini", "andere.ini"):
        (web / rel).write_text("upload_max_filesize=6M\n", encoding="utf-8")
    r = h.bauen(tmp_path / "bau", web=web)
    assert (r["intern/wissen"] / ".user.ini").is_file()
    assert not (r["intern/wissen"] / "user.ini").exists()
    assert not (r["intern/wissen"] / "andere.ini").exists()
    echt = h.bauen(tmp_path / "echt")["intern/wissen"] / ".user.ini"
    t = echt.read_text(encoding="utf-8")
    assert "upload_max_filesize=6M" in t and "post_max_size=8M" in t


def test_index_hat_csp(tmp_path):
    t = (h.bauen(tmp_path)["intern/wissen"] / "index.html").read_text(encoding="utf-8")
    assert 'http-equiv="Content-Security-Policy"' in t and "img-src 'self' data: blob:" in t


def _mock_ssh(monkeypatch, tmp_path, rc, out=b""):
    import json, subprocess
    zugang = tmp_path / "deploy.json"
    zugang.write_text(json.dumps({"host": "u@example.invalid", "schluessel": "k", "docroot": "/srv/doc"}), encoding="utf-8")
    monkeypatch.setenv("WISSEN_DEPLOY", str(zugang))
    monkeypatch.setattr(h, "BAU", tmp_path / "bau")
    aufrufe, echt = [], h.subprocess.run

    def falsch(cmd, **kw):
        if cmd[0] != "ssh":
            return echt(cmd, **kw)   # git show läuft echt
        aufrufe.append((cmd, kw))
        return subprocess.CompletedProcess(cmd, rc, stdout=out, stderr=b"")
    monkeypatch.setattr(h.subprocess, "run", falsch)
    return aufrufe


def test_intern_start_bricht_bei_abweichung_ab(monkeypatch, tmp_path):
    import pytest
    aufrufe = _mock_ssh(monkeypatch, tmp_path, 3, "ABBRUCH intern/index.html weicht ab".encode())
    with pytest.raises(SystemExit) as e:
        h.hochladen(intern_start=True)
    assert "fehlgeschlagen" in str(e.value) and "3" in str(e.value)
    assert len(aufrufe) == 1   # genau eine SSH-Verbindung, kein Wiederholen
    befehl = aufrufe[0][0][-1]
    md5, _ = h._intern_start_vorbereiten()
    assert befehl.index(md5) < befehl.index("tar -xzf")   # Wächter läuft vor dem Entpacken und Ersetzen
    assert "/srv/doc/intern/index.html" in befehl and "vor_wissen" in befehl


def test_intern_start_nur_mit_flag(monkeypatch, tmp_path):
    import pytest
    aufrufe = _mock_ssh(monkeypatch, tmp_path, 1)
    with pytest.raises(SystemExit):
        h.hochladen()
    assert "index.html.vor_wissen" not in aufrufe[0][0][-1]


def test_intern_start_waechter_in_der_shell(tmp_path):
    import shutil, subprocess, pytest
    sh = shutil.which("bash") or shutil.which("sh")
    if not sh:
        pytest.skip("keine Shell")
    d = tmp_path / "doc" / "intern"
    d.mkdir(parents=True)
    (d / "index.html").write_text("live", encoding="utf-8")
    stage = tmp_path / "stage"
    (stage / "intern_start").mkdir(parents=True)
    (stage / "intern_start" / "index.html").write_text("neu", encoding="utf-8")
    docroot = (tmp_path / "doc").as_posix()
    import hashlib
    gut = hashlib.md5(b"live").hexdigest()
    schlecht = h.intern_start_befehl(docroot, stage.as_posix(), "0" * 32)
    r = subprocess.run([sh, "-c", schlecht + "; " + h.intern_start_ersetzen(docroot, stage.as_posix())], capture_output=True, text=True)
    assert r.returncode == 3 and "ABBRUCH" in r.stdout
    assert (d / "index.html").read_text(encoding="utf-8") == "live" and not (d / "index.html.vor_wissen").exists()
    gut_befehl = h.intern_start_befehl(docroot, stage.as_posix(), gut) + "; " + h.intern_start_ersetzen(docroot, stage.as_posix())
    r = subprocess.run([sh, "-c", gut_befehl], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (d / "index.html").read_text(encoding="utf-8") == "neu"
    assert (d / "index.html.vor_wissen").read_text(encoding="utf-8") == "live"


# ---- schluessel.py neu: nie stillschweigend ersetzen (ohne Netz: SSH und Zugang sind gefälscht) ----

def _schluessel_mock(monkeypatch, tmp_path, rc=0):
    import json, subprocess
    import schluessel as s
    monkeypatch.setattr(s, "LOKAL", tmp_path / "lokal" / "wissen.json")
    monkeypatch.setattr(s.h, "_zugang", lambda: ("u@example.invalid", "k", "/srv/doc"))
    aufrufe = []

    def falsch(cmd, **kw):
        assert cmd[0] == "ssh", cmd   # nichts anderes darf laufen
        aufrufe.append((cmd, kw))
        return subprocess.CompletedProcess(cmd, rc, stdout=b"gespeichert\n", stderr=b"kaputt")
    monkeypatch.setattr(s.subprocess, "run", falsch)
    return s, aufrufe, json


def test_schluessel_neu_ohne_vorhandenen(monkeypatch, tmp_path, capsys):
    import hashlib
    s, aufrufe, json = _schluessel_mock(monkeypatch, tmp_path)
    s.neu()
    token = json.loads(s.LOKAL.read_text(encoding="utf-8"))["konnektor_schluessel"]
    assert len(aufrufe) == 1
    assert aufrufe[0][1]["input"] == (hashlib.sha256(token.encode()).hexdigest() + "\n").encode()   # nur der Hash, über stdin
    aus = capsys.readouterr()
    assert token not in aus.out + aus.err and token not in " ".join(aufrufe[0][0])


def test_schluessel_neu_verweigert_ersetzen(monkeypatch, tmp_path, capsys):
    import pytest
    s, aufrufe, json = _schluessel_mock(monkeypatch, tmp_path)
    s.LOKAL.parent.mkdir(parents=True)
    s.LOKAL.write_text(json.dumps({"konnektor_schluessel": "alt"}), encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        s.neu()
    assert e.value.code == 2
    assert aufrufe == []   # keine SSH-Verbindung
    assert json.loads(s.LOKAL.read_text(encoding="utf-8"))["konnektor_schluessel"] == "alt"
    err = capsys.readouterr().err
    assert "--ersetzen" in err and "entfernt" in err and "neu hinzugefügt" in err


def test_schluessel_neu_ersetzen_mit_warnung(monkeypatch, tmp_path, capsys):
    s, aufrufe, json = _schluessel_mock(monkeypatch, tmp_path)
    s.LOKAL.parent.mkdir(parents=True)
    s.LOKAL.write_text(json.dumps({"konnektor_schluessel": "alt"}), encoding="utf-8")
    s.neu(ersetzen=True)
    assert len(aufrufe) == 1
    assert json.loads(s.LOKAL.read_text(encoding="utf-8"))["konnektor_schluessel"] != "alt"
    assert "neu hinzugefügt" in capsys.readouterr().err


def test_schluessel_lokal_erst_nach_bestaetigung(monkeypatch, tmp_path):
    import pytest
    s, aufrufe, json = _schluessel_mock(monkeypatch, tmp_path, rc=255)
    with pytest.raises(SystemExit):
        s.neu()
    assert len(aufrufe) == 1 and not s.LOKAL.exists()   # Server lehnte ab: lokal nichts geschrieben


def test_web_htaccess_schuetzt_sich_selbst(tmp_path):
    t = (h.bauen(tmp_path)["intern/wissen"] / ".htaccess").read_text(encoding="utf-8")
    assert "Require user reinhard" in t
    assert "Header always set X-Frame-Options DENY" in t and "Header always set Referrer-Policy no-referrer" in t
    assert "<IfModule mod_headers.c>" in t and "\\.user\\.ini" in t


# ---- Projekt-Adresse (Stufe 2, Task 3) ----
EINSTELLUNGEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen", "web", "js", "einstellungen.js")


def _projekt_datei(tmp_path, wert):
    import json
    d = tmp_path / "projekt.json"
    d.write_text(json.dumps({"projekt_link": wert}), encoding="utf-8")
    return d


def test_projekt_link_eingebaut(tmp_path, monkeypatch):
    link = "https://claude.ai/project/abc-123_X"
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", str(_projekt_datei(tmp_path, link)))
    assert h.projekt_link() == link
    js = (h.bauen(tmp_path / "bau")["intern/wissen"] / "js" / "einstellungen.js").read_text(encoding="utf-8")
    assert f"export const PROJEKT_LINK = '{link}';" in js
    assert js.startswith("//")   # Kommentarzeile bleibt
    assert "PROJEKT_LINK = '';" in open(EINSTELLUNGEN, encoding="utf-8").read()


def test_projekt_link_ungueltig(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", str(_projekt_datei(tmp_path, "javascript:alert(1)")))
    assert h.projekt_link() == ""
    err = capsys.readouterr().err
    assert err.strip() and "javascript" not in err and "alert" not in err
    js = (h.bauen(tmp_path / "bau")["intern/wissen"] / "js" / "einstellungen.js").read_text(encoding="utf-8")
    assert "PROJEKT_LINK = '';" in js


def test_projekt_link_fehlt(tmp_path, monkeypatch):
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", str(tmp_path / "gibt_es_nicht.json"))
    assert h.projekt_link() == ""


def test_projekt_link_variable_leer(tmp_path, monkeypatch, capsys):
    # Gesetzt, aber leer: keine Datei, kein Rückfall auf den Benutzerordner (dort liegt hier eine gültige Datei).
    heim = tmp_path / "heim"
    (heim / ".entwurfsforschung").mkdir(parents=True)
    (heim / ".entwurfsforschung" / "wissen_projekt.json").write_text('{"projekt_link": "https://claude.ai/project/aus_dem_heim"}', encoding="utf-8")
    monkeypatch.setattr(os.path, "expanduser", lambda p: str(heim) if p == "~" else p)   # nie der echte Benutzerordner
    monkeypatch.setenv("WISSEN_PROJEKT_DATEI", "")
    assert h.projekt_link() == ""
    err = capsys.readouterr().err
    assert "WISSEN_PROJEKT_DATEI" in err and "aus_dem_heim" not in err
    monkeypatch.delenv("WISSEN_PROJEKT_DATEI")   # Gegenprobe: ohne Variable gilt der (hier umgeleitete) Benutzerordner
    assert h.projekt_link() == "https://claude.ai/project/aus_dem_heim"


def test_repo_einstellungen_leer():
    zeilen = open(EINSTELLUNGEN, encoding="utf-8").read().splitlines()
    assert "export const PROJEKT_LINK = '';" in zeilen


WISSEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "wissen")


def _werkzeuge_aus_mcp():
    import re
    quelle = open(os.path.join(WISSEN, "konnektor", "mcp.php"), encoding="utf-8").read()
    block = re.search(r"^\$WERKZEUGE = \[\n(.*?)^\];", quelle, re.S | re.M).group(1)
    return re.findall(r"^    '([a-z_]+)' => \[", block, re.M)


def _anweisungen_unter_trennlinie():
    text = open(os.path.join(WISSEN, "projekt_anweisungen.md"), encoding="utf-8").read()
    teile = text.split("\n---\n", 1)
    assert len(teile) == 2, "Trennlinie fehlt"
    return teile[1]


def test_projekt_anweisungen():
    # Stufe 3 fügt drei Werkzeuge hinzu (Vorschläge, thematische Ansicht); die Projektanweisung nennt die acht der Stufe 2.
    alle = _werkzeuge_aus_mcp()
    assert len(alle) == 11, alle
    namen = [n for n in alle if n not in ("vorschlaege_einreichen", "vorschlaege_lesen", "thematische_ansicht_setzen")]
    assert len(namen) == 8, namen
    unten = _anweisungen_unter_trennlinie()
    for n in namen:
        assert f"`{n}`" in unten, n
    assert "#neu=" in unten
    assert " – " not in unten and " — " not in unten, "Gedankenstrich als Satzzeichen"
    assert len(unten.split()) <= 950, len(unten.split())
