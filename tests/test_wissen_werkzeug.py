"""Test für wissen/werkzeuge/wissen.py (einrichten, holen, hochladen) mit falscher SSH-Funktion und Temp-Ordnern.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 17.12.2026 · CC BY 4.0
"""
import io, subprocess, sys, tarfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "wissen" / "werkzeuge"))
import wissen as w  # noqa: E402


def tar_bytes(dateien, extra=None):
    puffer = io.BytesIO()
    with tarfile.open(fileobj=puffer, mode="w:gz") as t:
        for name, inhalt in dateien.items():
            info = tarfile.TarInfo(name)
            info.size = len(inhalt)
            t.addfile(info, io.BytesIO(inhalt))
        if extra:
            extra(t)
    return puffer.getvalue()


def falsch(dateien, extra=None):
    aufrufe = []

    def f():
        aufrufe.append(1)
        return tar_bytes(dateien, extra)
    f.aufrufe = aufrufe
    return f


def commits(ziel):
    r = subprocess.run(["git", "-C", str(ziel), "log", "--oneline"], capture_output=True, text=True)
    return [z for z in r.stdout.splitlines() if z.strip()]


def staende(ziel):
    return [z for z in commits(ziel) if " Stand " in z]


BASIS = {"wissen/knoten/a.md": b"# A\n", "wissen/ansichten.json": b"{}"}


def test_holen_legt_daten_ab_und_committet(tmp_path):
    f = falsch(BASIS)
    w.holen(tmp_path / "w", ssh_befehl=f)
    assert (tmp_path / "w" / "daten" / "wissen" / "knoten" / "a.md").read_bytes() == b"# A\n"
    assert len(staende(tmp_path / "w")) == 1
    assert commits(tmp_path / "w")[0].split(" ", 1)[1].startswith("Stand ")
    assert len(f.aufrufe) == 1


def test_zweiter_lauf_ohne_aenderung_kein_commit(tmp_path):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    w.holen(z, ssh_befehl=falsch(BASIS))
    assert len(staende(z)) == 1


def test_geloeschte_datei_verschwindet(tmp_path):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    w.holen(z, ssh_befehl=falsch({"wissen/ansichten.json": b"{}"}))
    assert not (z / "daten" / "wissen" / "knoten" / "a.md").exists()
    assert len(staende(z)) == 2


def test_git_ordner_bleibt_bei_leeren(tmp_path):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    w.holen(z, ssh_befehl=falsch({"wissen/x.json": b"1"}))
    assert (z / ".git").is_dir()


def test_schluesseldatei_kommt_nie_an(tmp_path):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch({**BASIS, "wissen/konnektor_schluessel.txt": b"geheim"}))
    assert not list(z.rglob("konnektor_schluessel.txt"))


def test_unsichere_mitglieder_abgelehnt(tmp_path):
    z = tmp_path / "w"
    for name in ("/abs.txt", "../aus.txt", "wissen/../../aus.txt"):
        with pytest.raises(SystemExit):
            w.holen(z, ssh_befehl=falsch({name: b"x"}))
    def link(t):
        i = tarfile.TarInfo("wissen/l")
        i.type = tarfile.SYMTYPE
        i.linkname = "/etc/passwd"
        t.addfile(i)
    with pytest.raises(SystemExit):
        w.holen(z, ssh_befehl=falsch(BASIS, link))
    assert not (tmp_path / "aus.txt").exists()


def test_fehlerhaftes_tar_laesst_daten_stehen(tmp_path):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    with pytest.raises(SystemExit):
        w.holen(z, ssh_befehl=lambda: b"kein tar")
    assert (z / "daten" / "wissen" / "knoten" / "a.md").exists()


def test_einrichten_git_ohne_venv_idempotent(tmp_path):
    z = tmp_path / "w"
    w.einrichten(z, venv=False)
    w.einrichten(z, venv=False)
    gi = (z / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".venv/" in gi and "auswertung/modell/" in gi and "daten.alt/" in gi and "daten.neu/" in gi
    assert len(commits(z)) == 1
    r = subprocess.run(["git", "-C", str(z), "remote"], capture_output=True, text=True)
    assert r.stdout.strip() == ""


def test_einrichten_venv_ruft_uv_einmal_und_ueberspringt_vorhandene(tmp_path):
    z = tmp_path / "w"
    log = []
    w.einrichten(z, venv=True, laufen=lambda cmd, **k: log.append(cmd))
    assert log[0][:2] == ["uv", "venv"] and "3.12" in log[0]
    assert log[1][:3] == ["uv", "pip", "install"]
    # vorhandene Umgebung: nicht noch einmal anlegen
    (z / ".venv").mkdir(exist_ok=True)
    (z / ".venv" / "pyvenv.cfg").write_text("x")
    log.clear()
    w.einrichten(z, venv=True, laufen=lambda cmd, **k: log.append(cmd))
    assert not any(c[:2] == ["uv", "venv"] for c in log)


def _rename_scheitert(monkeypatch, wenn):
    orig = Path.rename

    def r(self, ziel):
        if wenn(self, Path(ziel)):
            raise PermissionError("gesperrt")
        return orig(self, ziel)
    monkeypatch.setattr(Path, "rename", r)


def test_swap_alt_verschieben_scheitert(tmp_path, monkeypatch, capsys):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    _rename_scheitert(monkeypatch, lambda s, t: s.name == "daten")
    with pytest.raises(SystemExit) as e:
        w.holen(z, ssh_befehl=falsch({"wissen/neu.md": b"n"}))
    assert "Nichts geändert" in str(e.value)
    assert (z / "daten" / "wissen" / "knoten" / "a.md").exists()


def test_swap_neu_setzen_scheitert_rollback(tmp_path, monkeypatch):
    z = tmp_path / "w"
    w.holen(z, ssh_befehl=falsch(BASIS))
    _rename_scheitert(monkeypatch, lambda s, t: s.name == "daten.neu")
    with pytest.raises(SystemExit) as e:
        w.holen(z, ssh_befehl=falsch({"wissen/neu.md": b"n"}))
    assert "wiederhergestellt" in str(e.value)
    assert (z / "daten" / "wissen" / "knoten" / "a.md").exists()
    assert not (z / "daten.alt").exists()


def test_ssh_befehl_exclude_vor_pfad(monkeypatch):
    import hochladen
    monkeypatch.setattr(hochladen, "_zugang", lambda: ("h", "k", "d"))
    erfasst = []

    class R:
        returncode, stdout, stderr = 0, b"", b""
    monkeypatch.setattr(w.subprocess, "run", lambda cmd, **k: (erfasst.append(cmd), R())[1])
    w._ssh_tar()
    b = erfasst[0][-1]
    assert b.index("--exclude=") < b.index(" wissen") and b.endswith("-C ~ wissen")
    assert len(erfasst) == 1 and "ConnectTimeout=20" in erfasst[0] and "BatchMode=yes" in erfasst[0]   # eine Verbindung, mit Zeitgrenze


# ---- Knoten lesen (Eingabe der Analyse); alle Beispiele erfunden ----

KNOTEN_A = '''---
id: a
titel: "Titel mit \\"Zitat\\" und ä"
typ: konzept
tags: ["x", "y z"]
bearbeitet: true
verbindungen:
  - {"ziel":"b","von":"reinhard","begruendung":"weil: ja","datum":"2026-12-01T10:00"}
  - {"ziel":"c","von":"claude","begruendung":"","datum":"2026-12-02T10:00"}
---
Text von A mit [[d]] und [[b|dem B]].
'''
KNOTEN_B = '---\nid: b\ntitel: "B"\ntyp: idee\ntags: []\nverbindungen:\n  - {"ziel":"a","von":"reinhard","begruendung":"","datum":"x"}\n---\nB-Text\n'
KNOTEN_C = '---\nid: c\ntitel: C\ntyp: idee\ntags: [eins, "zwei, drei"]\nbearbeitet: false\n---\nC-Text\n'
KNOTEN_D = '---\nid: d\ntitel: "D"\ntyp: quelle\n---\n'


def test_knoten_lesen_kopf_und_text():
    k = w.knoten_lesen(KNOTEN_A, "a.md")
    assert k["id"] == "a" and k["titel"] == 'Titel mit "Zitat" und ä' and k["typ"] == "konzept"
    assert k["tags"] == ["x", "y z"] and k["bearbeitet"] is True
    assert k["kopf_verbindungen"][0] == {"ziel": "b", "von": "reinhard", "begruendung": "weil: ja", "datum": "2026-12-01T10:00"}
    assert k["links"] == ["d", "b"]
    assert k["text"].startswith("Text von A")


def test_knoten_lesen_flussliste_bearbeitet_false_ohne_kopf():
    c = w.knoten_lesen(KNOTEN_C, "c.md")
    assert c["tags"] == ["eins", "zwei, drei"] and c["bearbeitet"] is False
    n = w.knoten_lesen("nur Text [[x]]", "roh.md")
    assert n["id"] == "roh" and n["text"] == "nur Text [[x]]" and n["bearbeitet"] is True and n["links"] == ["x"]
    assert w.knoten_lesen("\ufeff" + KNOTEN_D, "d.md")["text"] == ""


def test_knoten_lesen_blockform_verbindungen():
    t = "---\nid: q\ntitel: Q\nverbindungen:\n  - ziel: r\n    von: reinhard\n    begruendung: weil\n---\n"
    assert w.knoten_lesen(t, "q.md")["kopf_verbindungen"] == [{"ziel": "r", "von": "reinhard", "begruendung": "weil"}]


def test_analyse_eingabe_beide_richtungen_und_textlinks(tmp_path):
    roh = [w.knoten_lesen(t, n + ".md") for n, t in (("a", KNOTEN_A), ("b", KNOTEN_B), ("c", KNOTEN_C), ("d", KNOTEN_D))]
    e = {k["id"]: k for k in w.analyse_eingabe(roh)}
    assert e["a"]["verbindungen"] == ["b", "c", "d"]            # b, c aus dem Kopf, d aus dem Text
    assert e["b"]["verbindungen"] == ["a"] and e["c"]["verbindungen"] == ["a"] and e["d"]["verbindungen"] == ["a"]
    grund = lambda i, j: {x["ziel"]: x["begruendung"] for x in e[i]["kanten"]}[j]
    assert grund("a", "b") == "weil: ja" and grund("b", "a") == "weil: ja"   # Grund einer Richtung zählt für beide
    assert grund("a", "c") == "" and grund("a", "d") == ""
    assert "Titel mit" not in e["a"]["text"] and "mit D und B." in e["a"]["text"] and "[[" not in e["a"]["text"]
    assert e["c"]["bearbeitet"] is False


def test_analyse_eingabe_unbekannte_und_eigene_ziele_fallen_weg():
    k = w.knoten_lesen('---\nid: a\ntitel: A\nverbindungen:\n  - {"ziel":"a","von":"reinhard","begruendung":""}\n  - {"ziel":"zz","von":"reinhard","begruendung":""}\n---\n[[a]] [[yy]]\n', "a.md")
    assert w.analyse_eingabe([k])[0]["verbindungen"] == []


def test_knoten_laden_liest_nur_knotenordner(tmp_path):
    d = tmp_path / "daten" / "wissen" / "knoten"
    d.mkdir(parents=True)
    (d / "a.md").write_text(KNOTEN_B.replace("id: b", "id: a"), encoding="utf-8")
    (d / "notiz.txt").write_text("x", encoding="utf-8")
    (tmp_path / "daten" / "wissen" / "papierkorb").mkdir()
    assert [k["id"] for k in w.knoten_laden(tmp_path)] == ["a"]


# ---- hochladen (gegen php -S mit mcp.php, erfundene Daten, Testschlüssel aus Temp-Datei) ----

import glob, hashlib, json, os, shutil, socket, time, urllib.error, urllib.request

REPO = Path(__file__).resolve().parent.parent
TESTSCHLUESSEL = "testschluessel-nur-fuer-pytest-0815"


def _php():
    p = os.environ.get("WISSEN_PHP") or shutil.which("php")
    if p:
        return p
    lokal = os.environ.get("LOCALAPPDATA")
    if lokal:
        t = glob.glob(os.path.join(lokal, "Microsoft", "WinGet", "Packages", "PHP.PHP*", "php.exe"))
        if t:
            return t[0]
    pytest.skip("PHP nicht gefunden (WISSEN_PHP setzen)")


@pytest.fixture
def server(tmp_path, monkeypatch):
    php = _php()
    docroot, daten = tmp_path / "doc", tmp_path / "daten"
    ziel = docroot / "dienst" / "wissen"
    ziel.mkdir(parents=True)
    (daten / "knoten").mkdir(parents=True)
    shutil.copy(REPO / "wissen" / "konnektor" / "mcp.php", ziel / "mcp.php")
    shutil.copy(REPO / "wissen" / "gemeinsam" / "wissen_lib.php", ziel / "wissen_lib.php")
    (daten / "konnektor_schluessel.txt").write_text(hashlib.sha256(TESTSCHLUESSEL.encode()).hexdigest() + "\n")
    for i in "abc":
        (daten / "knoten" / f"{i}.md").write_text(f"---\nid: {i}\ntitel: Knoten {i}\ntyp: idee\nstatus: keim\n---\nErfundener Text {i}\n", encoding="utf-8")
    sch = tmp_path / "wissen.json"
    sch.write_text(json.dumps({"konnektor_schluessel": TESTSCHLUESSEL}))
    monkeypatch.setenv("WISSEN_SCHLUESSEL_DATEI", str(sch))
    proc = None
    for _ in range(5):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        proc = subprocess.Popen([php, "-S", f"127.0.0.1:{port}", "-t", str(docroot)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                env=dict(os.environ, WISSEN_ORDNER=str(daten)))
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        else:
            proc.terminate()
            continue
        break
    monkeypatch.setenv("WISSEN_MCP_URL", f"http://127.0.0.1:{port}/dienst/wissen/mcp.php")
    yield {"daten": daten, "url": f"http://127.0.0.1:{port}/dienst/wissen/mcp.php"}
    proc.terminate()
    proc.wait(timeout=10)


def _entwurf(tmp_path, entwurf, positionen=None):
    ziel = tmp_path / "ziel"
    (ziel / "auswertung").mkdir(parents=True)
    (ziel / "auswertung" / "entwurf.json").write_text(json.dumps(entwurf), encoding="utf-8")
    (ziel / "auswertung" / "analyse.json").write_text(json.dumps({"positionen": positionen or {"a": [0, 0], "b": [1, 2], "c": [-3, 4.5]}}), encoding="utf-8")
    return ziel


def _gueltig():
    return {"kandidaten": [{"art": "verbindung", "knoten": ["a", "b"], "staerke": 0.8, "begruendung": "Beide behandeln dasselbe.", "verwerfen": False},
                           {"art": "verbindung", "knoten": ["a", "c"], "staerke": 0.7, "begruendung": "Verworfen.", "verwerfen": True}],
            "gruende": [],
            "tags": [{"art": "tag", "knoten": ["c"], "wert": "Test", "begruendung": "Von Hand ergänzt.", "verwerfen": False}],
            "gruppen": [{"name": "Gruppe eins", "knoten": ["a", "b"], "begruendung": "ähnlich", "verwerfen": False},
                        {"name": "", "knoten": ["c"], "begruendung": "allein", "verwerfen": False}]}


def _vorschlaege(daten):
    p = daten / "vorschlaege.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def test_hochladen_leere_begruendung_bricht_ab(server, tmp_path, capsys):
    e = _gueltig()
    e["kandidaten"][0]["begruendung"] = ""
    e["gruende"].append({"art": "grund", "knoten": ["b", "c"], "wert": "", "begruendung": "Text", "verwerfen": False})
    z = _entwurf(tmp_path, e)
    with pytest.raises(SystemExit) as x:
        w.hochladen(z)
    assert "2 Einträge" in str(x.value)
    assert _vorschlaege(server["daten"]) == [] and not (server["daten"] / "ansichten.json").exists()


def test_hochladen_gueltig_zweiter_lauf_und_trocken(server, tmp_path, capsys):
    z = _entwurf(tmp_path, _gueltig())
    w.hochladen(z, trocken=True)
    assert _vorschlaege(server["daten"]) == []
    w.hochladen(z)
    vs = _vorschlaege(server["daten"])
    assert sorted((v["art"], v["quelle"], v["status"]) for v in vs) == [("tag", "claude", "offen"), ("verbindung", "analyse", "offen")]
    ans = json.loads((server["daten"] / "ansichten.json").read_text(encoding="utf-8"))["thematisch"]
    assert set(ans["positionen"]) == {"a", "b", "c"} and len(ans["gruppen"]) == 2
    assert "neu: 2" in capsys.readouterr().out
    w.hochladen(z)
    out = capsys.readouterr().out
    assert "neu: 0" in out and "uebersprungen: 2" in out and "Schon vorgeschlagen" in out
    assert len(_vorschlaege(server["daten"])) == 2


def test_hochladen_schluessel_nie_in_ausgabe(server, tmp_path, capsys, monkeypatch):
    z = _entwurf(tmp_path, _gueltig())
    w.hochladen(z)
    monkeypatch.setenv("WISSEN_MCP_URL", "http://127.0.0.1:1/x")   # nichts lauscht: Netzwerkfehler
    with pytest.raises(SystemExit) as x:
        w.hochladen(z)
    o = capsys.readouterr()
    assert TESTSCHLUESSEL not in o.out + o.err + str(x.value)
    assert "Netzwerkfehler" in str(x.value)


def test_hochladen_falscher_schluessel_meldet_ohne_schluessel(server, tmp_path, capsys, monkeypatch):
    f = tmp_path / "falsch.json"
    f.write_text(json.dumps({"konnektor_schluessel": "falsch-" + TESTSCHLUESSEL}))
    monkeypatch.setenv("WISSEN_SCHLUESSEL_DATEI", str(f))
    with pytest.raises(SystemExit) as x:
        w.hochladen(_entwurf(tmp_path, _gueltig()))
    o = capsys.readouterr()
    assert "401" in str(x.value) and TESTSCHLUESSEL not in o.out + o.err + str(x.value)
    assert _vorschlaege(server["daten"]) == []


def test_hochladen_teilweise_angewendet_wird_gemeldet(server, tmp_path, capsys):
    e = _gueltig()
    z = _entwurf(tmp_path, e, positionen={"a": [0, "kaputt"]})   # Vorschläge gehen durch, die Ansicht wird abgelehnt
    with pytest.raises(SystemExit) as x:
        w.hochladen(z)
    assert "Vorschläge sind angekommen" in str(x.value) and "neu 2" in str(x.value)
    assert len(_vorschlaege(server["daten"])) == 2


def test_hochladen_gruppen_ohne_name_und_begruendung_blockieren_nicht(server, tmp_path, capsys):
    e = _gueltig()
    e["gruppen"] = [{"name": "", "knoten": ["a", "b"], "begruendung": "", "verwerfen": False},
                    {"name": "", "knoten": ["c"], "begruendung": "", "verwerfen": False}]
    w.hochladen(_entwurf(tmp_path, e))
    assert len(_vorschlaege(server["daten"])) == 2
    ans = json.loads((server["daten"] / "ansichten.json").read_text(encoding="utf-8"))["thematisch"]
    assert len(ans["gruppen"]) == 2 and set(ans["positionen"]) == {"a", "b", "c"}


def test_analyse_gibt_lokale_vorschlaege_weiter(tmp_path, monkeypatch):
    monkeypatch.setattr(w, "knoten_laden", lambda ziel: [])
    py = tmp_path / "python.exe"
    py.write_text("", encoding="utf-8")
    log = []
    w.analyse(tmp_path, venv_python=py, laufen=lambda cmd, **k: log.append(cmd))
    assert "--vorschlaege" not in log[0]   # ohne lokale Kopie nichts übergeben
    vs = tmp_path / "daten" / "wissen" / "vorschlaege.json"
    vs.parent.mkdir(parents=True)
    vs.write_text("[]", encoding="utf-8")
    w.analyse(tmp_path, venv_python=py, laufen=lambda cmd, **k: log.append(cmd))
    assert log[1][log[1].index("--vorschlaege") + 1] == str(vs)


def test_aufruf_sendet_eigenen_user_agent(server, monkeypatch):
    gesehen = []
    echt = urllib.request.urlopen

    def fang(anfrage, *a, **k):
        gesehen.append(anfrage.get_header("User-agent"))   # urllib speichert als "User-agent"
        return echt(anfrage, *a, **k)

    monkeypatch.setattr(w.urllib.request, "urlopen", fang)
    w._aufruf(server["url"], TESTSCHLUESSEL, "wissen_ueberblick", {})
    assert gesehen == [w.USER_AGENT] and w.USER_AGENT == "wissen-werkzeug/1.0"


def test_aufruf_403_nennt_cloudflare_ohne_schluessel(monkeypatch):
    def sperre(anfrage, *a, **k):
        raise urllib.error.HTTPError(anfrage.full_url, 403, "Forbidden", {}, None)

    monkeypatch.setattr(w.urllib.request, "urlopen", sperre)
    with pytest.raises(RuntimeError) as x:
        w._aufruf("http://127.0.0.1:1/x", TESTSCHLUESSEL, "wissen_ueberblick", {})
    assert "403" in str(x.value) and "Cloudflare" in str(x.value) and TESTSCHLUESSEL not in str(x.value)
