"""Test für wissen/werkzeuge/kopfzeilen.py (Kopfzeilen-Helfer für Claude Code).
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
"""
import os, subprocess, sys
from pathlib import Path

SKRIPT = Path(__file__).resolve().parent.parent / "wissen" / "werkzeuge" / "kopfzeilen.py"


def lauf(tmp_path, inhalt, kodierung="utf-8"):
    datei = tmp_path / "wissen.json"
    if inhalt is not None:
        datei.write_text(inhalt, encoding=kodierung)
    env = dict(os.environ, WISSEN_SCHLUESSEL_DATEI=str(datei))
    return subprocess.run([sys.executable, str(SKRIPT)], env=env, capture_output=True, text=True)


def test_gibt_kopfzeile_aus(tmp_path):
    r = lauf(tmp_path, '{"konnektor_schluessel":"abc"}')
    assert r.returncode == 0
    assert r.stdout.strip() == '{"Authorization":"Bearer abc"}'


def test_fehlendes_feld(tmp_path):
    r = lauf(tmp_path, '{"anderes":"geheim123"}')
    assert r.returncode == 1
    assert r.stdout == ""
    assert "geheim123" not in r.stderr


def test_kaputtes_json(tmp_path):
    r = lauf(tmp_path, '{"konnektor_schluessel":"geheim456", kaputt')
    assert r.returncode == 1
    assert r.stdout == ""
    assert "geheim456" not in r.stderr


def test_datei_mit_bom(tmp_path):
    r = lauf(tmp_path, '{"konnektor_schluessel":"abc"}', kodierung="utf-8-sig")
    assert r.returncode == 0
    assert r.stdout.strip() == '{"Authorization":"Bearer abc"}'


def test_datei_fehlt(tmp_path):
    r = lauf(tmp_path, None)
    assert r.returncode == 1
    assert r.stdout == ""
    assert "kopfzeilen.py" in r.stderr


def test_schluessel_lesen_funktion(tmp_path, monkeypatch):
    sys.path.insert(0, str(SKRIPT.parent))
    import kopfzeilen
    d = tmp_path / "w.json"
    d.write_text('{"konnektor_schluessel":" abc "}', encoding="utf-8")
    monkeypatch.setenv("WISSEN_SCHLUESSEL_DATEI", str(d))
    assert kopfzeilen.schluessel_lesen() == "abc"
    d.write_text('{"konnektor_schluessel":""}', encoding="utf-8")
    import pytest
    with pytest.raises(RuntimeError) as x:
        kopfzeilen.schluessel_lesen()
    assert "abc" not in str(x.value)
