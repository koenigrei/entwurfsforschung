"""Tests für die Podcast-Rubrik (podcasts_medien.py, bauen.podcasts, nav_podcasts.py). Aufruf: py -3.14 -m pytest tests/test_podcasts.py -q"""
import json, os, subprocess, sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import podcasts_medien as pm  # noqa: E402


def ton(pfad, sekunden=2):
    """Künstliche Sinus-Datei (m4a) über das ffmpeg aus imageio-ffmpeg."""
    subprocess.run([pm.ffmpeg(), "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=440:duration={sekunden}",
                    "-c:a", "aac", pfad], check=True)


def bild(pfad, breite=2400):
    from PIL import Image
    Image.new("RGB", (breite, 1200), (200, 100, 50)).save(pfad)


def daten(**ueber):
    f = {"id": "eins", "typ": "audio", "datei": "NB/eins.m4a", "thema": "t", "sprache": "de", "datum": "2026-01-02",
         "titel": {"de": "Eins", "en": "One"}, "beschreibung": {"de": "Beschreibung", "en": "Description"},
         "quellen": [{"autor": "A", "titel": "B", "verlag": "C", "jahr": 2000}], "infografiken": []}
    f.update(ueber)
    return {"themen": [{"id": "t", "name": {"de": "Thema", "en": "Topic"}, "farbe": "#4649e1"}], "folgen": [f]}


@pytest.fixture
def quelle(tmp_path):
    q = tmp_path / "quelle"; (q / "NB").mkdir(parents=True)
    ton(str(q / "NB" / "eins.m4a"))
    bild(str(q / "NB" / "grafik.png"))
    return q


def schreibe(tmp_path, d):
    p = tmp_path / "podcasts.json"; p.write_text(json.dumps(d), encoding="utf-8"); return str(p)


def test_lade_bricht_bei_privat_ab(tmp_path, quelle):
    with pytest.raises(SystemExit, match="privat"):
        pm.lade(schreibe(tmp_path, daten(datei="privat/x.m4a")), str(quelle))


def test_lade_bricht_bei_privat_in_infografik_ab(tmp_path, quelle):
    with pytest.raises(SystemExit, match="privat"):
        pm.lade(schreibe(tmp_path, daten(infografiken=["Privat/x.png"])), str(quelle))


def test_lade_bricht_bei_fehlender_datei_ab(tmp_path, quelle):
    with pytest.raises(SystemExit, match="fehlt"):
        pm.lade(schreibe(tmp_path, daten(datei="NB/gibtsnicht.m4a")), str(quelle))


def test_lade_bricht_bei_doppelter_id_ab(tmp_path, quelle):
    d = daten(); d["folgen"].append(dict(d["folgen"][0]))
    with pytest.raises(SystemExit, match="doppelt"):
        pm.lade(schreibe(tmp_path, d), str(quelle))


def test_lade_bricht_bei_unbekanntem_thema_ab(tmp_path, quelle):
    with pytest.raises(SystemExit, match="Thema"):
        pm.lade(schreibe(tmp_path, daten(thema="gibtsnicht")), str(quelle))


def test_lade_verlangt_kennzeichnungsfelder(tmp_path, quelle):
    with pytest.raises(SystemExit, match="quellen"):
        pm.lade(schreibe(tmp_path, daten(quellen=[])), str(quelle))


def test_lade_gibt_daten_zurueck(tmp_path, quelle):
    assert pm.lade(schreibe(tmp_path, daten()), str(quelle))["folgen"][0]["id"] == "eins"


def test_wellenform(quelle):
    w = pm.wellenform(str(quelle / "NB" / "eins.m4a"))
    assert len(w) == 160 and max(w) == 1.0 and all(0 <= x <= 1 for x in w)


def test_dauer(quelle):
    assert abs(pm.dauer(str(quelle / "NB" / "eins.m4a")) - 2.0) < 0.05


def test_vorbereiten_schreibt_medien_json(tmp_path, quelle):
    d = pm.lade(schreibe(tmp_path, daten(infografiken=["NB/grafik.png"])), str(quelle))
    ziel = tmp_path / "ziel"
    m = pm.vorbereiten(d, str(quelle), str(ziel))
    e = json.loads((ziel / "medien.json").read_text(encoding="utf-8"))["eins"]
    assert e == m["eins"]
    assert e["datei"] == "eins.m4a" and (ziel / "eins.m4a").exists()
    assert abs(e["dauer"] - 2.0) < 0.05 and len(e["peaks"]) == 160
    assert e["infografiken"] == ["eins_1.webp"] and e["png"] == ["eins_1.png"]
    from PIL import Image
    assert Image.open(ziel / "eins_1.webp").width <= 1600


# ---------------------------------------------------------------- Seite (bauen.podcasts)

def baue_seite(tmp_path, quelle, d):
    import bauen
    pfad = schreibe(tmp_path, d)
    medien = tmp_path / "medien"
    pm.vorbereiten(pm.lade(pfad, str(quelle)), str(quelle), str(medien))
    site = tmp_path / "site"
    vorlage = open(os.path.join(bauen.HIER, "vorlage.html"), encoding="utf-8").read().replace("{{HERKUNFT_CSS}}", "").replace("{{HERKUNFT}}", "")
    n = bauen.podcasts(vorlage, "/", pfad=pfad, medien=str(medien), quelle=str(quelle), site=str(site))
    return n, (site / "podcasts" / "index.html").read_text(encoding="utf-8"), site


def test_podcasts_seite(tmp_path, quelle):
    d = daten(infografiken=["NB/grafik.png"])
    zwei_ = dict(d["folgen"][0], id="zwei", infografiken=[], beschreibung={"de": "Nur deutsch"})
    d["folgen"].append(zwei_)
    n, h, site = baue_seite(tmp_path, quelle, d)
    assert n == 2
    assert 'id="eins"' in h and 'id="zwei"' in h
    assert 'data-filter="*"' in h and 'data-filter="t"' in h
    assert "KI-generiertes Gespräch (Google NotebookLM) über:" in h and "AI-generated conversation (Google NotebookLM) about:" in h
    assert "Die Gespräche sind mit KI erzeugt und können Fehler enthalten." in h
    assert "The conversations are AI-generated and may contain errors." in h
    for verboten in ("privat", "z-lib", "notebook.google", "{{"):
        assert verboten not in h.lower()
    zwei_html = h.split('id="zwei"')[1].split("</article>")[0]
    assert 'class="infografik ' not in zwei_html and 'class="infografik ' in h.split('id="eins"')[1].split("</article>")[0]
    assert '<span class="nur-en">Nur deutsch</span>' in zwei_html or "Nur deutsch" in zwei_html
    assert (site / "podcasts" / "medien" / "eins.m4a").exists() and (site / "podcasts" / "spieler.js").exists()
    assert 'data-seite="podcasts"' in h


def test_podcasts_ohne_medien_ueberspringt(tmp_path, quelle):
    import bauen
    vorlage = open(os.path.join(bauen.HIER, "vorlage.html"), encoding="utf-8").read().replace("{{HERKUNFT_CSS}}", "").replace("{{HERKUNFT}}", "")
    n = bauen.podcasts(vorlage, "/", pfad=schreibe(tmp_path, daten()), medien=str(tmp_path / "fehlt"), quelle=str(quelle), site=str(tmp_path / "site"))
    assert n == 0 and not (tmp_path / "site" / "podcasts").exists()


# ---------------------------------------------------------------- Navigation der Live-Seiten (nav_podcasts.py)

def test_nav_einfuegen_vorlage():
    from nav_podcasts import nav_einfuegen
    h = ('<a href="../publikationen/" data-nav="publikationen" data-t="nav_pub">Publikationen</a>\n'
         'de: { nav_pub: "Publikationen", nav_ueber: "Über" }, en: { nav_pub: "Publications", nav_ueber: "About" }')
    n = nav_einfuegen(h)
    assert '<a href="../podcasts/" data-nav="podcasts" data-t="nav_pod">Podcasts</a>' in n
    assert 'nav_pub: "Publikationen", nav_pod: "Podcasts"' in n and 'nav_pub: "Publications", nav_pod: "Podcasts"' in n
    assert nav_einfuegen(n) is None


def test_nav_einfuegen_css():
    import kopf
    from nav_podcasts import nav_einfuegen
    v = ('<style>\n@media (min-width: 601px) and (max-width: 860px) { header { flex-wrap: wrap; } }\n</style></head>'
         '<a href="publikationen/" data-nav="publikationen" data-t="nav_pub">Publikationen</a>')
    n = nav_einfuegen(v)
    assert "{ header { flex-wrap: wrap; } }\n" + kopf.NAV5_CSS_VORLAGE + "</style>" in n
    k = nav_einfuegen('<head></head><nav class="ef-nav"><a href="publikationen/">Publikationen</a></nav>')
    assert kopf.NAV5_CSS_KOPF in k and k.index(kopf.NAV5_CSS_KOPF) < k.index("</head>")
    vorlage = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vorlage.html"), encoding="utf-8").read()
    assert vorlage.count(kopf.NAV5_CSS_VORLAGE) == 1 and kopf.NAV5_CSS_KOPF in kopf.KOPF_CSS


def test_nav_einfuegen_kopf():
    from nav_podcasts import nav_einfuegen
    n = nav_einfuegen('<nav class="ef-nav"><a href="../../publikationen/">Publications</a></nav>')
    assert '<nav class="ef-nav"><a href="../../publikationen/">Publications</a><a href="../../podcasts/">Podcasts</a></nav>' in n
    assert nav_einfuegen("<p>ohne Navigation</p>") is None


def test_reihenfolge_nach_thema(tmp_path, quelle):
    """Reinhard 12.12.2026: digitale Architektur oben, Beziehungsthemen unten – Themenreihenfolge aus podcasts.json, im Thema neueste zuerst."""
    d = daten(thema="b", datum="2026-05-01")
    d["themen"] = [{"id": "a", "name": {"de": "A", "en": "A"}, "farbe": "#111111"}, {"id": "b", "name": {"de": "B", "en": "B"}, "farbe": "#222222"}]
    d["folgen"] += [dict(d["folgen"][0], id="alt-a", thema="a", datum="2025-01-01"), dict(d["folgen"][0], id="neu-a", thema="a", datum="2025-06-01")]
    _, h, _ = baue_seite(tmp_path, quelle, d)
    assert h.index('id="neu-a"') < h.index('id="alt-a"') < h.index('id="eins"')
