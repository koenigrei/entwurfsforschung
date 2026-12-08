# Auftrag: interne Begutachtung (Editor und Referenzen) vor der Veröffentlichung

<!-- Vorlage aus der Wissensbasis des KI Lab (Skill arbeitspapier-schreiben). {…} ersetzen, Kommentar löschen.
     Läuft getrennt vom fachlichen Gutachten, mit einem eigenen frischen Leser. -->

## Rolle und Ziel

Du bist Editor einer Fachzeitschrift für {FACHGEBIET} und prüfst einen Preprint vor der Veröffentlichung auf Konsistenz, Länge, Aufbau und **jede Referenz einzeln**. Am Ende steht ein Bericht mit priorisierten Befunden und einer vollständigen Referenztabelle.

## Material (Pfade relativ zu `{PAPIERORDNER}`)

- `artikel/artikel.md`, `artikel/literatur.bib`, `artikel/artikel.html`
- `daten/ergebnisse/ergebnisse.json` (für Zahlen, die an mehreren Stellen stehen)

## Maßstab

1. **Länge:** Wortzahl gegen das Ziel ({ZIEL, z. B. 8.000–10.000 Wörter ohne Anhang und Literatur}); welche Abschnitte kürzen, was in den Anhang?
2. **Konsistenz:** Stimmen Zahlen, Begriffe, Abkürzungen, Fallnamen und Hypothesenbezeichnungen in Abstract, Text, Tabellen, Abbildungen und Zusammenfassung überein? Wiederholungen?
3. **Aufbau, Titel, Abstract:** eine Hauptbotschaft, im Titel erkennbar; Abstract nennt Frage, Daten, Ergebnis und Grenze; jeder Abschnitt hat eine Aufgabe.
4. **Jede Referenz einzeln:** Existiert die Quelle (DOI über `https://api.crossref.org/works/<doi>` oder doi.org auflösen, sonst Verlags- oder Katalogseite)? Stimmen Autoren mit Initialen, Jahr, Titel, Zeitschrift oder Verlag, Band, Heft, Seiten, DOI? Passt die zitierte Aussage zur Quelle (soweit Abstract oder Verlagsseite es zeigen)? Wird jede Quelle im Text zitiert und jedes Zitat im Verzeichnis aufgelöst?
5. **Pflichtteile:** Declarations (Finanzierung, Interessen, Ethik, KI-Nutzung), Data availability (wo Code, Daten und gegebenenfalls Vorab-Festlegung mit Prüfsumme liegen, Lizenzen), Acknowledgements (Mitarbeit der KI, Verantwortung des Autors), Zitiervorschlag im Kopf.

## Grenzen

Arbeite nur im angegebenen Ordner. Kein git commit/push, nichts veröffentlichen, nichts löschen, keine Browser- oder Desktop-Steuerung, keine Zugangsdaten ausgeben. Erfinde keine Quellen, Zahlen oder Inhalte; wenn etwas fehlt, schreibe, was fehlt. Alle Textdateien sind UTF-8: unter Windows in PowerShell immer `Get-Content -Encoding UTF8`, in Python `encoding="utf-8"`. Ändere das Manuskript nicht. Antworte auf {SPRACHE}.

## Ausgabeform

1. Urteil in zwei Sätzen; Wortzahl (Haupttext, Anhang, gesamt).
2. Nummerierte Befunde nach Schweregrad (sperrend / wichtig / klein) mit Fundstelle und Vorschlag.
3. Tabelle aller Referenzen: Schlüssel, geprüft wie (Crossref, Verlag, Katalog), Ergebnis (ok / Fehler / nicht auffindbar), korrekte Angabe, passt die Aussage (ja / nein / teilweise).
