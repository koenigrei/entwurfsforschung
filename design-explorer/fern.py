"""„Post now“ und „Remove variant“ für den Design Explorer auf entwurfsforschung.de (Ersatz für die GitLab-Pipelines).

  python design-explorer/fern.py post <variante> <plattform> <familie> [--trocken]
  python design-explorer/fern.py bericht <bericht> <plattform> [--trocken]
  python design-explorer/fern.py entfernen <variante> "<Grund>"
  python design-explorer/fern.py linkedin-token

Der Viewer zeigt diese Befehle in der Einzelansicht zum Kopieren. Sie laufen per SSH auf dem Webspace
(~/autopublish/ap.sh post … bzw. vormerken …), mit derselben Prüfung wie früher in der CI: nur postbare Varianten,
höchstens ein Handpost je Variante, gepostete können nicht entfernt werden. Wer den SSH-Schlüssel nicht hat, kann nichts
auslösen. Zugang wie deploy.py: ../deploy.local.json.

„bericht“ postet einen Bericht des Disseminators von Hand auf einer Plattform, auch ohne Datum (Probepost, Nachholen):
derselbe Post wie im Lauf des Tages, mit Video, wenn der Bericht eines hat. Ist der Bericht dort schon erschienen, wird
abgelehnt. --trocken prüft alles bis zum Post, ohne Schlüssel und ohne Plattform-Aufruf.

„linkedin-token“ trägt ein neues LinkedIn-Token ein (alle 60 Tage, Anleitung AutoPublish/PLATTFORMEN.md): Es kommt aus
der Zwischenablage (sonst unsichtbare Eingabe) und geht nur per SSH an den Server. Der prüft es bei LinkedIn und speichert es samt Ablaufdatum
in ~/autopublish/geheim.env; ein ungültiges Token oder eines von einem anderen Konto ändert nichts.
"""
from __future__ import annotations

import getpass
import shlex
import subprocess
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from sync import _ssh_aufruf, _sauber  # noqa: E402

AP_SH = "~/autopublish/ap.sh"


def _zwischenablage() -> str:
    """Inhalt der Windows-Zwischenablage (PowerShell Get-Clipboard), leer, wenn das nicht geht."""
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"], capture_output=True, timeout=20)
        return r.stdout.decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _sieht_aus_wie_token(s: str) -> bool:
    return len(s) >= 40 and not any(c.isspace() for c in s)


def linkedin_token() -> int:
    """Das Token kommt aus der Zwischenablage (im Token-Generator kopieren, dann diesen Befehl starten). Steht dort keins,
    fragt der Befehl danach; die Eingabe bleibt unsichtbar. Das Token wird nie angezeigt."""
    token = _zwischenablage()
    if _sieht_aus_wie_token(token):
        print(f"Token aus der Zwischenablage gelesen ({len(token)} Zeichen). Der Server prüft es bei LinkedIn …")
    else:
        print("In der Zwischenablage steht kein Token. Bitte im Token-Generator den Kopier-Knopf drücken und den Befehl")
        print("noch einmal starten, oder das Token jetzt einfügen (bleibt unsichtbar) und Enter drücken.")
        token = getpass.getpass("Token: ").strip()
        if not token:
            print("Nichts eingegeben, nichts geändert.")
            return 2
    r = subprocess.run(_ssh_aufruf(f"{AP_SH} linkedin-token"), input=(token + "\n").encode("utf-8"), capture_output=True)
    print(_sauber(r.stdout + r.stderr).replace(token, "***"))
    if r.returncode == 0:
        subprocess.run(["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ' '"], capture_output=True)
        print("Zwischenablage geleert.")
    return r.returncode


def main(argv: list[str]) -> int:
    if argv[:1] == ["linkedin-token"]:
        return linkedin_token()
    if len(argv) >= 4 and argv[0] == "post":
        befehl = [AP_SH, "post", argv[1], argv[2], argv[3]] + (["--trocken"] if "--trocken" in argv[4:] else [])
    elif len(argv) >= 3 and argv[0] == "bericht":
        befehl = [AP_SH, "bericht", argv[1], argv[2]] + (["--trocken"] if "--trocken" in argv[3:] else [])
    elif len(argv) >= 2 and argv[0] == "entfernen":
        grund = argv[2] if len(argv) > 2 else ""
        if grund.strip() in ("", "<Grund>"):
            print("Bitte einen Grund angeben, z. B.: fern.py entfernen <variante> \"Dach falsch\"")
            return 2
        befehl = [AP_SH, "vormerken", argv[1], "entfernen", grund]
    else:
        print(__doc__)
        return 2
    zeile = " ".join([befehl[0]] + [shlex.quote(a) for a in befehl[1:]])
    r = subprocess.run(_ssh_aufruf(zeile), capture_output=True)
    print(_sauber(r.stdout + r.stderr))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
