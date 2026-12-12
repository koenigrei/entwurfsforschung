"""Menüpunkt „Podcasts“ in die Live-Seiten auf entwurfsforschung.de einsetzen (12.12.2026), wie der Patch für Publikationen am 5.12.2026.

Neu gebaute Seiten bekommen ihn aus vorlage.html/kopf.NAV; Seiten, die nicht bei jedem Deploy neu hochgeladen werden, patcht dieses Skript:
1. holt per SSH (ein Aufruf) alle *.html des Docroots, die auf publikationen/ verlinken, aber noch nicht auf podcasts/,
2. sichert sie als tgz nach C:\\LocalOnlyData\\Sicherungen\\entwurfsforschung\\<datum>_podcasts_nav\\,
3. setzt den Link (und in Vorlagen-Seiten die Übersetzung nav_pod) ein und lädt nur die geänderten Dateien hoch (ein Aufruf).
Aufruf: py -3.14 nav_podcasts.py            (Trockenlauf: zählt nur)
        py -3.14 nav_podcasts.py --ausfuehren
"""
import datetime, io, json, os, re, subprocess, sys, tarfile

import kopf

HIER = os.path.dirname(os.path.abspath(__file__))
SICHERUNG = r"C:\LocalOnlyData\Sicherungen\entwurfsforschung"

_VORLAGE = re.compile(r'(<a href="([./]*)publikationen/" data-nav="publikationen" data-t="nav_pub">Publikationen</a>)')
_KOPF = re.compile(r'(<a href="([./]*)publikationen/">(Publikationen|Publications)</a>)')


def nav_einfuegen(h):
    """Link „Podcasts“ hinter den Publikationen-Link setzen; gibt None zurück, wenn nichts zu tun ist (schon da oder keine Navigation)."""
    if re.search(r'href="[./]*podcasts/"', h):
        return None
    if _VORLAGE.search(h):
        h = _VORLAGE.sub(lambda m: m.group(1) + f'\n    <a href="{m.group(2)}podcasts/" data-nav="podcasts" data-t="nav_pod">Podcasts</a>', h, count=1)
        h = h.replace('nav_pub: "Publikationen",', 'nav_pub: "Publikationen", nav_pod: "Podcasts",', 1)
        h = h.replace('nav_pub: "Publications",', 'nav_pub: "Publications", nav_pod: "Podcasts",', 1)
        return _css(h, r"@media \(min-width: 601px\) and \(max-width: 860px\) \{ header[^\n]*\n", kopf.NAV5_CSS_VORLAGE)
    if _KOPF.search(h):
        h = _KOPF.sub(lambda m: m.group(1) + f'<a href="{m.group(2)}podcasts/">Podcasts</a>', h, count=1)
        return _css(h, r"@media \(min-width: 601px\) and \(max-width: 860px\) \{ \.ef-kopf[^\n]*\n", kopf.NAV5_CSS_KOPF)
    return None


def _css(h, nach, css):
    """Kopfregeln für fünf Menüpunkte hinter die Regel „eigene Zeile unter 860 px“ setzen, sonst als eigener <style> vor </head>."""
    if css in h:
        return h
    m = re.search(nach, h)
    if m:
        return h[:m.end()] + css + h[m.end():]
    return h.replace("</head>", f"<style>\n{css}</style>\n</head>", 1)


def _ssh(cfg, befehl, eingabe=None):
    r = subprocess.run(["ssh", "-i", os.path.expanduser(cfg.get("schluessel", "~/.ssh/entwurfsforschung_ed25519")), "-o", "BatchMode=yes", cfg["host"], befehl],
                       input=eingabe, capture_output=True)
    if r.returncode:
        sys.exit("SSH-Fehler: " + r.stderr.decode("utf-8", "replace")[-800:])
    return r.stdout


def main(ausfuehren):
    cfg = json.load(open(os.path.join(HIER, "deploy.local.json"), encoding="utf-8"))
    d = cfg["docroot"]
    roh = _ssh(cfg, f"cd {d} && grep -rl --include=*.html 'publikationen/\"' . | xargs grep -L 'podcasts/\"' | tar -czf - -T -")
    neu = io.BytesIO(); n = 0
    with tarfile.open(fileobj=io.BytesIO(roh), mode="r:gz") as alt, tarfile.open(fileobj=neu, mode="w:gz") as t:
        for m in alt.getmembers():
            if not m.isfile():
                continue
            h = alt.extractfile(m).read().decode("utf-8")
            p = nav_einfuegen(h)
            if p is None:
                print("unverändert:", m.name); continue
            b = p.encode("utf-8"); i = tarfile.TarInfo(m.name); i.size = len(b); i.mode = 0o644; i.mtime = int(datetime.datetime.now().timestamp())
            t.addfile(i, io.BytesIO(b)); n += 1
    print(f"{n} Seiten zu ändern")
    if not ausfuehren or not n:
        return
    ziel = os.path.join(SICHERUNG, datetime.date.today().isoformat() + "_podcasts_nav")
    os.makedirs(ziel, exist_ok=True)
    open(os.path.join(ziel, "vorher.tgz"), "wb").write(roh)
    print("Sicherung:", os.path.join(ziel, "vorher.tgz"))
    aus = _ssh(cfg, f"cd {d} && tar -xzf - && echo ok", neu.getvalue())
    print(aus.decode().strip())


if __name__ == "__main__":
    main("--ausfuehren" in sys.argv)
