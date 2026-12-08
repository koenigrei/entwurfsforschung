# Auftrag: interne Begutachtung (fachlich) vor der Veröffentlichung

<!-- Vorlage aus der Wissensbasis des KI Lab (Skill arbeitspapier-schreiben). {…} ersetzen, Kommentar löschen.
     Geht an einen frischen, unabhängigen Leser: ein zweites KI-System oder einen neuen Teilagenten ohne Gesprächswissen.
     Keine eigene Bewertung des Manuskripts in den Auftrag schreiben. -->

## Rolle und Ziel

Du bist unabhängiger Fachgutachter für {FACHGEBIET UND METHODE} und prüfst einen Preprint vor der Veröffentlichung auf Zenodo, so streng wie ein Gutachter einer Fachzeitschrift. Am Ende steht ein Gutachten mit Gesamturteil und priorisierten Befunden.

## Material (Pfade relativ zu `{PAPIERORDNER}`)

- `artikel/artikel.md` (Manuskript), `artikel/literatur.bib`, `artikel/abb/` (Abbildungen), `artikel/artikel.html` (gebaute Ansicht)
- `VORAB.md` (eingefrorene Vorab-Festlegung, maßgeblich für Regeln und Wortwahl) – falls es eine gibt
- `BERICHT.md`, `ABWEICHUNGEN.md`, `daten/ergebnisse/ergebnisse.json` (maßgebliche Zahlen), `KONZEPT.md`

## Maßstab

1. **Design und Inferenz:** Tragen Daten und Verfahren die Schlüsse? Werden die vorab festgelegten Regeln und Lesarten genau eingehalten? Sind explorative Teile getrennt? Heißt „nicht gesichert“ nirgends „kein Zusammenhang“? Gibt es Überinterpretation, versteckte Kausalaussagen, fehlende Einschränkungen?
2. **Schlüsse aus den eigenen Zahlen:** Prüfe mindestens 30 Zahlen im Text gegen `ergebnisse.json` und `BERICHT.md` (mit Python lesen). Widerspricht eine Aussage den Zahlen?
3. **Titel und Hauptbotschaft:** eine Botschaft, fair zum Ergebnis, im Titel erkennbar?
4. **Mehrwert für die Planung:** Folgen die Aussagen im Abschnitt „What follows for planning“ aus den Ergebnissen? Ist gesagt, was man nicht folgern darf?
5. **Verständlichkeit** für Planer und Forschende anderer Fächer, ohne fachliche Ungenauigkeit: Ergebnisse zuerst in Worten, Fachbegriffe erklärt, jede Kennzahl mit Lesehilfe.
6. **Literatur:** Trägt jede zitierte Quelle die Aussage, für die sie steht? Fehlen zentrale Arbeiten (nur mit DOI/URL nennen)?
7. **Abbildungen und Titelbild:** Zahlen und Aussagen gegen die Ergebnisse; Gefahr von Fehllesungen.

{Bei einer zweiten Runde: „Frühere Gutachten liegen in `review_artikel/`. Lies sie erst nach deinem eigenen Urteil und nenne dann, welche ihrer Befunde aus deiner Sicht noch nicht behoben sind.“}

## Grenzen

Arbeite nur im angegebenen Ordner. Kein git commit/push, nichts veröffentlichen, nichts löschen, keine Browser- oder Desktop-Steuerung, keine Zugangsdaten ausgeben. Erfinde keine Quellen, Zahlen oder Inhalte; wenn etwas fehlt, schreibe, was fehlt. Alle Textdateien sind UTF-8: unter Windows in PowerShell immer `Get-Content -Encoding UTF8`, in Python `encoding="utf-8"`. Rohdaten nicht öffnen. Literatur nur über Websuche, Crossref (`https://api.crossref.org/works/<doi>`) oder Verlagsseiten prüfen. Ändere das Manuskript nicht. Antworte auf {SPRACHE}.

## Ausgabeform

1. Gesamturteil (annehmen / kleinere / größere Überarbeitung) in zwei Sätzen.
2. Nummerierte Befunde nach Schweregrad (sperrend / wichtig / klein), je Fundstelle (Abschnitt + kurzes Zitat), Begründung, Vorschlag.
3. Tabelle der geprüften Zahlen (Text, Quelle, Wert, ok/abweichend).
