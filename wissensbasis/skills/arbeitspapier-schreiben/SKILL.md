---
name: arbeitspapier-schreiben
description: Verwenden, wenn das Manuskript eines Arbeitspapiers oder Preprints geschrieben, überarbeitet oder vor der Veröffentlichung intern begutachtet wird – Gutachter, Editor, Prüfung jeder Referenz, Verständlichkeit für Planer –, oder wenn Befunde aus einem Gutachten eingearbeitet werden.
---

# Arbeitspapier: Schreiben und interne Begutachtung

**Voraussetzung:** Ergebnisse liegen in einer Ergebnisdatei vor (Skill `arbeitspapier-auswerten`). Regeln über alle Phasen: `arbeitspapier/README.md`.

## Ablauf

1. **Manuskript anlegen.** Den Ordner `arbeitspapier/artikel_geruest/` als `<papier>/artikel/` kopieren. Geschrieben wird nur in `artikel.vorlage.md` (YAML-Kopf für die Zenodo-Vorlage, Zahlen als Platzhalter wie `{{h1.pp10:.1f}}`); `artikel.md` entsteht daraus und wird nie von Hand geändert. Bauen:

   ```text
   python arbeitspapier/werkzeuge/fuelle.py <papier>/artikel/artikel.vorlage.md <papier>/daten/ergebnisse/ergebnisse.json <papier>/artikel/artikel.md
   python arbeitspapier/werkzeuge/zenodo-vorlage/baue.py <papier>/artikel/artikel.md --nur-html
   ```

   Einrichtung: `arbeitspapier/README.md`, Abschnitt „Einrichtung“. Tabellen und Abbildungen erzeugt ein eigenes Skript aus derselben Ergebnisdatei (z. B. `skripte/abbildungen.py` → `artikel/abb/`).
2. **Schreiben.**
   - **Eine Hauptbotschaft**, im Titel als Aussage oder Frage; der Untertitel nennt Design und Reichweite.
   - **Für Planer und Nachbarfächer:** Ergebnisse zuerst in Worten und Abbildungen (Ampel je Hypothese oder Fall, Karte), Fachbegriffe beim ersten Auftreten in einem Satz erklärt, jede Kennzahl mit Lesehilfe („für gleiche Ausgangslage hatte ein Gebiet, das 10 % Einwohner verlor, …“), Formeln und Schätzer im Anhang.
   - **Zahlen** nur als Platzhalter (`fuelle.py`) und aus dem Abbildungsskript; ein Fehler wird in der Rechnung behoben, dann neu gebaut.
   - **So vorsichtig wie das Ergebnis:** Regeln und Wortwahl der Vorab-Festlegung; Exploratives getrennt; „nicht gesichert“ ist nicht „kein Zusammenhang“.
   - **Pflichtabschnitte:** „What follows for planning“ (3–6 Punkte, je auf ein Ergebnis gestützt, mit dem, was man nicht folgern darf), Limitations, Declarations (mit KI-Nutzung), Data availability (Vorab-Festlegung mit Prüfsumme und Archivkopie, Code und Daten mit DOI, Lizenzen), Acknowledgements (Mitarbeit der KI, Verantwortung des Autors), Zusammenfassung in der zweiten Sprache.
   *Fertig, wenn* `fuelle.py` und das HTML ohne Fehler und Warnung bauen, jede Ergebniszahl als Platzhalter dasteht und alle Pflichtabschnitte Inhalt haben.
3. **Intern begutachten.** Zwei getrennte, frische Leser, die das Gespräch nicht kennen: ein **Gutachter** mit `arbeitspapier/auftrag_gutachter.md` (Design, Inferenz, mindestens 30 Zahlen gegen die Ergebnisdatei, Planungsnutzen, Verständlichkeit) und ein **Editor** mit `arbeitspapier/auftrag_editor.md` (Länge, Konsistenz, Aufbau, **jede Referenz einzeln**, Pflichtteile). Wo ein zweites KI-System verfügbar ist (bei uns Codex), übernimmt es eine der Rollen oder ein Zweitgutachten. Aufruf: `arbeitspapier/README.md`, Abschnitt „Unabhängige Prüfer aufrufen“. Die Aufträge enthalten Material und Maßstab, nie das eigene Urteil. Gutachten nach `review_artikel/` (`gutachter_1.md`, `editor_1.md` …).
4. **Befunde einarbeiten.** Jeden Befund am Manuskript, an der Ergebnisdatei oder an der Quelle nachprüfen; echte Befunde beheben, Zahlen nur über die Rechnung, Literaturangaben nach Crossref oder Verlagsseite. Verworfene Befunde mit Grund notieren. Bei sperrenden oder vielen wichtigen Befunden eine weitere Runde mit frischen Lesern; der neue Gutachter liest frühere Gutachten erst nach seinem eigenen Urteil.
   *Fertig, wenn* keine sperrenden Befunde offen sind, jede Referenz als geprüft in der Tabelle des Editors steht und der Autor das Manuskript zur Veröffentlichung freigegeben hat. Weiter mit Skill `arbeitspapier-veroeffentlichen`.

## Häufige Fehler

| Fehler | Richtig |
|---|---|
| zwei Studien in einem Papier, der schwächere Teil im Titel | eine Hauptbotschaft; der zweite Teil wird ein eigenes Papier oder Nebensache |
| Aussage im Text widerspricht der eigenen Tabelle | Gutachter prüft Zahlen gegen die Ergebnisdatei; im Bauskript statt von Hand beheben |
| Referenz aus dem Gedächtnis (falsche Initialen, falsches Jahr) | jede Angabe gegen Crossref oder Verlagsseite; Editor prüft alle |
| Gutachter bekommt die eigene Einschätzung mit | nur Material und Maßstab |
| Literatur über einen Browser mit den Anmeldungen des Autors geprüft | Websuche, Crossref, Verlagsseiten |
