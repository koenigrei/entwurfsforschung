"""Konnektor-Schlüssel des Wissensmanagements: schluessel.py neu [--ersetzen]
Erzeugt einen Schlüssel, legt seinen sha256 auf dem Server in ~/wissen/konnektor_schluessel.txt ab (Hash über stdin, nie
in der Befehlszeile) und speichert ihn danach lokal in ~/.entwurfsforschung/wissen.json. Der Schlüssel wird nie ausgegeben.
Gibt es schon einen Schlüssel, bricht "neu" ab; ersetzt wird er nur mit --ersetzen (dann muss der Konnektor in claude.ai
entfernt und neu hinzugefügt werden, weil sich sein Schlüssel dort nicht ändern lässt).
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 13.12.2026 · CC BY 4.0
"""
import hashlib, json, os, secrets, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hochladen as h  # noqa: E402

LOKAL = Path.home() / ".entwurfsforschung" / "wissen.json"

WARNUNG = ("Achtung: Ein neuer Schlüssel macht den bisherigen ungültig. Der Konnektor in claude.ai muss danach "
           "entfernt und mit dem neuen Schlüssel neu hinzugefügt werden (der Schlüssel lässt sich dort nicht ändern). "
           "Claude Code liest den neuen Schlüssel aus der lokalen Datei.")


def vorhanden():
    """True, wenn lokal schon ein Konnektor-Schlüssel liegt."""
    try:
        return bool(json.loads(LOKAL.read_text(encoding="utf-8")).get("konnektor_schluessel"))
    except (OSError, ValueError, AttributeError):
        return LOKAL.exists()


def neu(ersetzen=False):
    if vorhanden() and not ersetzen:
        print("Es gibt schon einen Konnektor-Schlüssel in " + str(LOKAL) + ". Nichts geändert.", file=sys.stderr)
        print(WARNUNG, file=sys.stderr)
        print("Wer ihn wirklich ersetzen will: python wissen/werkzeuge/schluessel.py neu --ersetzen", file=sys.stderr)
        sys.exit(2)
    if ersetzen:
        print(WARNUNG, file=sys.stderr)
    host, schluessel, _ = h._zugang()
    token = secrets.token_urlsafe(32)
    hash_ = hashlib.sha256(token.encode()).hexdigest()
    befehl = ("set -e; umask 077; mkdir -p $HOME/wissen; chmod 700 $HOME/wissen; "
              "cat > $HOME/wissen/konnektor_schluessel.txt; chmod 600 $HOME/wissen/konnektor_schluessel.txt; echo gespeichert")
    # Genau eine SSH-Verbindung, kein erneuter Versuch. Lokal gespeichert wird erst, wenn der Server bestätigt.
    r = subprocess.run(["ssh", "-i", schluessel, "-o", "BatchMode=yes", host, befehl],
                       input=(hash_ + "\n").encode(), capture_output=True)
    if r.returncode != 0:
        sys.exit("Schlüssel nicht auf dem Server gespeichert (lokal nichts geändert): " + r.stderr.decode("utf-8", "replace"))
    LOKAL.parent.mkdir(parents=True, exist_ok=True)
    LOKAL.write_text(json.dumps({"konnektor_schluessel": token}), encoding="utf-8")
    try:
        os.chmod(LOKAL, 0o600)
    except OSError:
        pass
    print("Server:", r.stdout.decode().strip())
    print("Schlüssel liegt lokal in:", LOKAL)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["neu"]:
        neu()
    elif args == ["neu", "--ersetzen"]:
        neu(ersetzen=True)
    else:
        sys.exit(__doc__)
