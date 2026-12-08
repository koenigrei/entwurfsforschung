# Arbeitspapiere mit einem Coding-Agenten: der Ablauf im Überblick

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · Professur Informatik in der Architektur und Urbanistik (InfAU), Bauhaus-Universität Weimar · Stand 8.12.2026 · CC BY 4.0

So entstehen die InfAU Working Papers: offene Arbeitspapiere (Preprints) mit DOI auf Zenodo, dazu eine Erklärseite für Planerinnen und Planer. Ein Mensch verantwortet das Papier (im Folgenden: **Autor**); ein Coding-Agent rechnet, schreibt und prüft in seinem Auftrag; ein **unabhängiger Prüfer** begutachtet (siehe unten). Fertige Beispiele aller Schritte: <https://entwurfsforschung.de/publikationen/> (Kachel → Erklärseite → Artikel → Zenodo mit Code und Daten).

## Die Kernfrage jedes Papiers

**Welchen Mehrwert erzeugt das Papier für Stadtplanung, Städtebau oder Architektur?** Sie steht im Konzept als eigener Pflichtabschnitt, wird in jeder Kritik geprüft, erscheint im Artikel als Abschnitt „What follows for planning“ und auf der Erklärseite als Schlussabschnitt „Was folgt daraus für die Planung?“. Auch ein Nullbefund hat einen Nutzen; das Konzept sagt vorher, welchen.

## Vor dem Start mit dem Autor klären

1. **Frage und Material:** Worum geht es, woraus entsteht das Papier (Notizen, Bericht, Vorstudie)? Der Ordner des Papiers liegt daneben, sonst als `papiere/<kurzname>/` im Projekt.
2. **Bestätigend oder explorativ:** Werden Hypothesen getestet (dann mit Vorab-Festlegung, Phase 2) oder wird erkundet?
3. **Sprache** des Artikels (bei uns Englisch mit deutscher Zusammenfassung) und der Erklärseite (bei uns zweisprachig).
4. **Reihe:** Gibt es eine eigene Reihe mit Nummern (bei uns „InfAU Working Paper“), soll eine gegründet werden, oder erscheint das Papier als einfacher Preprint ohne Nummer? Ohne Reihe entfallen Register und Nummer; die Felder `reihe` und `nummer` im Kopf des Artikels bleiben leer, die Vorlage zeigt dann „Preprint“.
5. **Prüfer:** Steht ein zweites KI-System zur Verfügung (bei uns Codex von OpenAI), oder prüfen frische Teilagenten?
6. **Website:** Gibt es eine eigene Website für Erklärseiten? Sonst genügt ein statischer Webspace (Hochschule, GitHub/GitLab Pages) für `index.html` und `artikel.html`, oder die Erklärseite wird als HTML-Datei dem Zenodo-Eintrag beigelegt.
7. **Literatur:** Wo liegt das eigene PDF-Archiv des Autors, und gibt es einen Hochschulzugang, bei dem er sich selbst anmeldet?

## Phasen

| Phase | Skill | Ergebnis (Datei) | Abschluss, bevor die nächste Phase beginnt |
|---|---|---|---|
| 1 Konzept | `arbeitspapier-konzept` | `KONZEPT.md`, `review_konzept/gutachten.md`, `KONZEPT_v1.md` | Autor hat das überarbeitete Konzept freigegeben |
| 2 Vorab-Festlegung und Auswertung | `arbeitspapier-auswerten` | `VORAB.md` + Prüfsumme, `daten/MANIFEST.md`, Skripte mit Tests, `ergebnisse.json`, `BERICHT.md`, `ABWEICHUNGEN.md` | alle vorab festgelegten Tests gerechnet und berichtet |
| 3 Schreiben und Begutachten | `arbeitspapier-schreiben` | `artikel.vorlage.md` → `artikel.md`, `literatur.bib`, `review_artikel/` | keine sperrenden Befunde mehr; Autor gibt zur Veröffentlichung frei |
| 4 Veröffentlichen | `arbeitspapier-veroeffentlichen` | Nummer im Register, PDF + HTML, Zenodo-Einträge (Papier, Code und Daten) | Autor hat auf Zenodo „Publish“ geklickt; Register nachgeführt |
| 5 Erklären | `arbeitspapier-erklaeren` | Erklärseite „Worum es geht“, HTML-Fassung, gegebenenfalls Kachel | Seite geprüft (DE/EN, Handy, hell/dunkel) und, wo es eine Website gibt, live verglichen |

Explorative Papiere überspringen in Phase 2 die Vorab-Festlegung, nicht aber Konzept, Kritik und Begutachtung.

## Ordner eines Papiers

```text
<papier>/
  KONZEPT.md  KONZEPT_v1.md  auftrag_konzeptkritik.md  review_konzept/gutachten.md
  DATENINVENTAR.md  daten/MANIFEST.md  daten/roh/ (nicht öffentlich, falls lizenziert)
  VORAB_Entwurf.md  VORAB_vorschau.md  auftrag_vorab_pruefung.md  review_vorab/     # nur bei bestätigenden Studien
  VORAB.md  VORAB.en.md  VORAB.sha256
  skripte/ (mit Tests)  daten/ergebnisse/ergebnisse.json
  BERICHT.md  ABWEICHUNGEN.md
  artikel/artikel.vorlage.md  artikel/artikel.md  artikel/literatur.bib  artikel/abb/  review_artikel/
  erklaerung/index.html
  literatur_pdf/ (mit .gitignore: *.pdf – Verlags-PDFs nie ins Repo)
```

## Unabhängige Prüfer aufrufen

Der Prüfer kennt das Gespräch nicht; der Auftrag (eine der Dateien `auftrag_*.md`, ausgefüllt) ist alles, was er hat. Er enthält Material, Maßstab, Grenzen und Ausgabeform, nie das eigene Urteil des Agenten. Das Gutachten wird eine Datei im Ordner des Papiers (`review_konzept/`, `review_vorab/`, `review_artikel/`).

- **Zweites KI-System, z. B. Codex CLI** (bei uns; lesend, mit Websuche für die Literatur, Auftrag über die Standardeingabe, Gutachten als Datei):

  ```text
  codex exec -C <papier> -s read-only -c web_search="live" -o <papier>/review_konzept/gutachten.md - < <papier>/auftrag_konzeptkritik.md
  ```

  Ein großes Gutachten mit Literaturprüfung kann eine Stunde dauern; im Hintergrund laufen lassen und in der Zeit nichts am Papier rechnen.
- **Frischer Teilagent in Claude Code:** über das Werkzeug für Teilagenten (Agent bzw. Task) einen neuen Agenten vom Typ `general-purpose` starten, den Inhalt der Auftragsdatei als Prompt, dazu: „Schreib das Gutachten nach <pfad>.“ Ohne Zusammenfassung des bisherigen Gesprächs.
- **Andere Agenten** (Gemini CLI und andere) entsprechend: neue Sitzung, Auftragsdatei als erste Nachricht, nur Lesezugriff.

Danach prüft der Agent jeden Befund selbst nach und entscheidet mit Grund (Tabelle im Dokument). Prüfer irren mit derselben Sicherheit wie Autoren.

## Regeln über alle Phasen

- **Eine Hauptbotschaft** je Papier, im Titel erkennbar, als Aussage oder Frage. Zwei Themen sind zwei Papiere, oder eines wird Nebensache.
- **Leser** sind Planer und Forschende aus Nachbarfächern, keine Statistiker: Ergebnisse zuerst in Worten und Abbildungen (Karte, Ampel je Hypothese), Fachbegriffe beim ersten Auftreten in einem Satz erklärt, Formeln in Methodenteil oder Anhang, jede Kennzahl mit Lesehilfe.
- **Zahlen** kommen nur aus der Ergebnisdatei der Rechnung, nie abgetippt (Werkzeug `fuelle.py`). Ein Fehler in einer Zahl wird in der Rechnung behoben, nicht im Text.
- **Vorsichtige Sprache** wie im Ergebnis: „nicht gesichert“ heißt nicht „kein Zusammenhang“; Zusammenhang statt Ursache; Aussagen über Gebiete, nicht über Personen.
- **Literatur** prüfen Agenten und Prüfer über Websuche, Crossref (`https://api.crossref.org/works/<doi>`) oder Verlagsseiten, nie über einen Browser mit den Anmeldungen des Autors.
- **Jede Referenz einzeln geprüft:** existiert sie, stimmen Autoren mit Initialen, Jahr, Titel, Ort, Band, Seiten, DOI, trägt sie die zitierte Aussage. Anlass: ein falsches Initial stand unbemerkt in allen Fassungen eines Papiers.
- **Entscheidungen des Autors** mit Datum festhalten. Veröffentlichen (auch die Vorab-Festlegung), pushen, hochladen nur mit seinem ausdrücklichen OK; auf Zenodo klickt er „Publish“ selbst.
- **KI-Kennzeichnung:** Plankopf, Declarations und Acknowledgements nennen die Mitarbeit der KI und dass der Autor für den Inhalt verantwortlich ist; Webseiten tragen die eigene Autorenzeile in der Form „<Name> in Zusammenarbeit mit <Modell> von <Anbieter>“ (bei uns „Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic“).
- **Daten:** Offene Daten mit Lizenz und Prüfsumme dokumentieren; lizenzierte Befragungs- oder Expertendaten nie auf Zenodo oder eine Website, nur in ein privates Repositorium mit Zugang für das Team.
- **Literatur beschaffen:** zuerst das eigene PDF-Archiv des Autors (Suche nach Autor oder Titelwort im Dateinamen, Treffer kopieren, nie verschieben), dann frei zugängliche Fassungen (Preprint, Autorenfassung, Open Access), zuletzt der Hochschulzugang, bei dem sich der Autor selbst anmeldet. Jede Datei prüfen (beginnt mit `%PDF`, Titel auf Seite 1) und einheitlich benennen: `Autor_Jahr_Kurztitel_Quelle.pdf`.

## Einrichtung

Python 3.10 oder neuer; im Folgenden `python` (unter Windows auch `py`). Für die Zenodo-Vorlage einmalig:

```text
python -m pip install pypandoc_binary playwright pypdf
python -m playwright install chromium
```

Pfade in den Skills sind relativ zum Wurzelordner des Pakets (`arbeitspapier/…`).

## Dateien in diesem Ordner

| Datei | Wofür |
|---|---|
| `VORLAGE_KONZEPT.md` | Gliederung des Konzepts (Phase 1) |
| `auftrag_konzeptkritik.md` | Auftrag an den Prüfer: Konzept (Phase 1) |
| `VORLAGEN_AUSWERTUNG.md` | Gerüste für Dateninventar, Manifest, Vorab-Festlegung, Bericht, Abweichungen (Phase 2) |
| `auftrag_vorab_pruefung.md` | Auftrag an den Prüfer: Vorab-Festlegung vor dem Einfrieren (Phase 2) |
| `artikel_geruest/artikel.vorlage.md`, `literatur.bib`, `ergebnisse.beispiel.json` | Gerüst eines Arbeitspapiers mit YAML-Kopf für die Zenodo-Vorlage und Platzhaltern für Zahlen (Phase 3–4); baut sofort |
| `auftrag_gutachter.md`, `auftrag_editor.md` | interne Begutachtung des Manuskripts (Phase 3) |
| `auftrag_erklaerseite.md` | Auftrag für die Erklärseite „Worum es geht“ (Phase 5) |
| `werkzeuge/fuelle.py` | setzt Zahlen aus der Ergebnisdatei in das Manuskript (Phase 3) |
| `werkzeuge/zenodo-vorlage/` | Markdown → eigenständiges HTML + PDF (A4, Planblatt) mit Pandoc und Chromium (Phase 3–4); Schreibweisen in ihrem `README.md` |
| `werkzeuge/nummer.py`, `werkzeuge/register.json` | Nummernregister der Reihe (Phase 4) |
| `werkzeuge/zahlen_pruefen.py` | jede Zahl der Erklärseite gegen den Artikel (Phase 5) |
