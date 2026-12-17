"""Kopfzeilen-Helfer für Claude Code (headersHelper): gibt {"Authorization":"Bearer <schlüssel>"} auf stdout aus.
Der Schlüssel kommt aus der Datei in WISSEN_SCHLUESSEL_DATEI, sonst aus ~/.entwurfsforschung/wissen.json (Feld konnektor_schluessel).
Fehlt er oder ist die Datei unlesbar, endet das Skript mit Code 1 und gibt nie Dateiinhalt aus. Nur Standardbibliothek.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
"""
import json, os, sys
from pathlib import Path


def schluessel_lesen():
    """Gibt den Konnektor-Schlüssel zurück. Wirft RuntimeError ohne Schlüssel oder Dateiinhalt im Text, wenn er fehlt oder die Datei unlesbar ist."""
    pfad = os.environ.get("WISSEN_SCHLUESSEL_DATEI") or str(Path.home() / ".entwurfsforschung" / "wissen.json")
    try:
        with open(pfad, encoding="utf-8-sig") as f:   # auch mit BOM (Editor, PowerShell 5.1)
            schluessel = json.load(f)["konnektor_schluessel"]
        if not isinstance(schluessel, str) or not schluessel.strip():
            raise ValueError
    except Exception:
        raise RuntimeError("Schlüssel konnte nicht gelesen werden.") from None
    return schluessel.strip()


def main():
    try:
        schluessel = schluessel_lesen()
    except RuntimeError:
        sys.stderr.write("kopfzeilen.py: Schlüssel konnte nicht gelesen werden.\n")
        return 1
    sys.stdout.write(json.dumps({"Authorization": "Bearer " + schluessel}, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
