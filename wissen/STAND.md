<!-- Wiedereinstieg Wissensmanagement (Stufe 0 bis 3).
     13.12.2026 (zuletzt 17.12.2026) · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 -->

# Stand Wissensmanagement

Stand: 17.12.2026 (Stufe 0 bestanden, Stufe 1 live und in main; Stufe 2 live und abgenommen (17.12.2026); Stufe 3 live und in main (17.12.2026))

## Was es gibt

- Bibliothek `gemeinsam/wissen_lib.php` mit Tests in `tests/`.
- Konnektor `konnektor/mcp.php`, live unter `https://entwurfsforschung.de/dienst/wissen/mcp.php`. Live mit 11 Werkzeugen (seit Stufe 3). Drei erfundene Beispielknoten in `beispiele/`.
- Oberfläche `web/` (Liste, Netz mit Zeichnen von Verbindungen, Knotenseite, Schnellnotiz, Bilder; aktualisiert sich selbst) und `web/api.php`, live unter `https://entwurfsforschung.de/intern/wissen/` (Basic Auth). Kachel „Wissensmanagement“ auf `intern/`. Sicherung der alten Startseite: `intern/index.html.vor_wissen` auf dem Server.
- Hochladeskript `werkzeuge/hochladen.py` (eine SSH-Verbindung pro Lauf) und `werkzeuge/schluessel.py`.
- Der Konnektor-Schlüssel liegt in `%USERPROFILE%\.entwurfsforschung\wissen.json` (Feld `konnektor_schluessel`). Er steht nie im Repo.

## Stand der Arbeit

### Stufe 3 (Auswertung): live (17.12.2026)

- Was es gibt: `werkzeuge/wissen.py` (`einrichten`, `holen`, `analyse`, `hochladen`), drei neue Konnektor-Werkzeuge (jetzt 11), Vorschläge-Ebene in der Bibliothek, Oberfläche mit Liste `#vorschlaege`, gestrichelten Linien im Netz, Vorschlägen auf der Knotenseite und der Ansicht „thematisch“.
- Ablauf: Skill `wissensmanagement`, Abschnitt „Auswertung“. Aufruf aus dem Hauptordner mit `python wissen/werkzeuge/wissen.py <befehl>`.
- Daten: lokales Git-Repo `C:\LocalOnlyData\GitHub\wissen`, kein Remote, nie im Repo `entwurfsforschung`.
- Erster Lauf (17.12.2026): `holen` (eine SSH-Verbindung), `analyse` (5 Knoten, 0 fehlende Verbindungen, 0 Verbindungen ohne Grund, 3 Gruppen), Gruppen benannt, 2 Vorschläge von Hand begründet, `hochladen` über den Konnektor (neu 2). Eingangsknoten nach Reinhards Ja abgeschlossen. Bericht als Claude-Dokument am zentralen Knoten.
- Abnahme: Reinhard hat beide Vorschläge im Web angenommen (Annehmen live geprüft). Ablehnen ist automatisch getestet, live noch nicht ausprobiert.
- `wissen.py` schickt die Kennung `wissen-werkzeug/1.0` mit; Cloudflare sperrt die Python-Standardkennung (403).
- Papierkorb löst Verbindungen (Wunsch Reinhard bei der Abnahme): Beim Löschen entfernt die Bibliothek alle Kopf-Verbindungen anderer Knoten zum gelöschten Knoten und alte Verbindungen ins Leere, gesichert in `papierkorb/<Zeit>_<id>/geloeste_verbindungen.json`. `[[…]]`-Links im Text bleiben stehen, zählen aber nicht mehr als Verbindung. Offene Vorschläge zum Knoten werden „veraltet“. Die drei Beispielknoten liegen im Papierkorb.
- Offen (zurückgestellt): Liste der kleineren Punkte aus den Prüfungen im Abschnitt „Zurückgestellt“ unten.

### Nach Stufe 2 (17.12.2026)

- Selbst-Aktualisierung: Die Seite holt die Übersicht alle 20 s, solange sie sichtbar ist, und sofort bei Rückkehr in Tab oder Fenster. Gezeichnet wird nur bei Änderung; das Netz wird abgeglichen statt neu aufgebaut (neue Knoten bei ihren Nachbarn, die übrigen bleiben liegen), neue Knoten leuchten kurz auf. Fehler beim Nachsehen bleiben still, offene Bearbeitung bleibt unberührt.
- Verbindungen zeichnen: Knopf „+ verbinden“ in der Netzleiste, dann zwei Knoten antippen. Die Verbindung kommt in den Kopf des ersten Knotens (`von: reinhard`, Grund freiwillig, Aktion `verbinden` in `api.php`), nie in den Text. Antippen einer Linie zeigt Herkunft (gezeichnet, Vorschlag von Claude, im Text) und Grund; gezeichnete und Claudes Verbindungen lassen sich dort lösen, Text-Verbindungen führen zum Text. Gezeichnete Linien sind dunkel, Claudes in Akzentfarbe, reine Text-Links grau. Der Index trägt dafür je Knoten `kanten` (Ziel, Herkunft, Grund); ein älterer Index ohne dieses Feld wird neu aufgebaut.
- Verbindungen ohne Grund finden und Gründe vorschlagen: gebaut in Stufe 3 (siehe oben).

### Stufe 2 (Diktat), abgeschlossen

Plan: `_prozess/konzepte/2026-12-13_Wissensmanagement/PLAN_stufe2.md` im Repo Planungsgrundlagen. Live seit 13.12.2026, von Reinhard am 17.12.2026 mit einem diktierten Knoten abgenommen.

- Task 1, fertig: Bibliothek kann ergänzen (`## Ergänzung aus dem Chat`), Eingang abschließen (Urnotiz unter `## Ursprüngliche Notiz`, sonst 409), Nachbarn lesen, fehlende Ziele finden, Doppelanlegen erkennen; Index kennt Claude-Kanten.
- Task 2, fertig: Konnektor mit acht Werkzeugen (`wissen_ueberblick`, `wissen_suchen`, `knoten_lesen`, `knoten_anlegen`, `knoten_ergaenzen`, `verbindung_setzen`, `claude_dokument_ablegen`, `eingang_abschliessen`). Unbekannte Ziele werden abgelehnt, ein zweites `knoten_anlegen` liefert `doppelt: true`, eine Verbindung von Reinhard wird nie überschrieben (`vorhanden: true`).
- Task 3, fertig: Oberfläche mit Knopf „Idee erzählen“ (Projekt-Adresse nur beim Bau aus der lokalen Datei), Claude-Kanten in Akzentfarbe, Eingangsknoten abhaken.
- Task 4, fertig: `projekt_anweisungen.md` in der Fassung Stufe 2 (Diktat: Überblick, Spiegeln, höchstens zwei Rückfragen, Entwurf, Anlegen erst nach Ja mit Gespräch, Rückfall `#neu=` nur mit Code-Werkzeug) und `STUFE2_TEST.md` (Abnahme am Handy, Teile A bis E).
- Task 5, fertig: Claude Code über `werkzeuge/kopfzeilen.py` (headersHelper) angebunden, Skill `wissensmanagement`.
- 13.12.2026, Nachbesserung nach der Abschlussprüfung: Doppelschutz vergleicht den ganzen Text (gleicher Titel, anderer Text: Fehler mit Hinweis auf `knoten_ergaenzen`), `eingang_abschliessen` verlangt den `stand` aus `knoten_lesen`, ungültige und fehlende IDs in einer Meldung, `unbekannte_wikilinks`, Ergänzungen zusätzlich im Claude-Tab, Projektanweisungen und Skill angepasst. Bericht: `.superpowers/sdd/PLAN_stufe2/final-fix-report.md` (nur im Worktree).
- Task 6, fertig: hochgeladen und geprüft; Abnahme durch Reinhard am 17.12.2026.

### Stufe 0 und 1

- 13.12.2026 als ein Squash-Commit in `main` zusammengeführt. Der alte Branch `wissen-stufe0-1` (Worktree `entwurfsforschung_wissen`) bleibt lokal liegen und wird nie gepusht, weil sein erster Commit einen persönlichen Pfad enthält.
- 13.12.2026, Nachbesserung nach der Abschlussprüfung, live: Kopfdaten von Hand (KONZEPT §6.1, Obsidian) bleiben beim Speichern erhalten, unverstandene Kopfzeilen sperren das Schreiben (422); Schnellnotiz mit Entwurf im Browser und Rückfrage vor dem Verwerfen; Suche im Volltext; Filter nach Tag und Status; Papierkorb nimmt Bilder mit und gibt IDs nicht neu aus; `intern/wissen/.htaccess` mit `Require user reinhard`, `X-Frame-Options`, `Referrer-Policy`; `schluessel.py neu` ersetzt nur mit `--ersetzen`. Bericht: `.superpowers/sdd/PLAN_stufe0_1/final-fix-report.md` (nur im Worktree).
- Live seit 13.12.2026 (Task 10). Offen: Abnahme im Browser und auf dem Handy (Kachel, Schnellnotiz, Knoten bearbeiten, Bild, Netz; Beispielknoten ggf. über den Papierkorb löschen).
- Plan (Tasks 1–10 umgesetzt):  `_prozess/konzepte/2026-12-13_Wissensmanagement/PLAN_stufe0_1.md` im Repo Planungsgrundlagen.

## Ergebnis der Probe (13.12.2026): bestanden

1. Kopfzeilen-Anmeldung (Bearer) im Dialog: angeboten und eingerichtet.
2. Aufrufe aus der Cloud kommen durch Cloudflare an: `konnektor.log` zeigt ab 20:39 Uhr Anfragen mit `ua` `Claude-User` von Anthropic-Adressen (160.79.106.x), `status 200` mit Schlüssel und dreimal `werkzeug wissen_ueberblick` (20:44, 20:45, 20:47). Rückmeldungen (notifications) bekommen 202. Zwei 401 von `python-httpx` (ebenfalls Anthropic-Adressen) sind vermutlich die Prüfung beim Eintragen, bevor der Schlüssel mitging.
3. Handy: Nach Reinhards Angabe funktioniert das Projekt auch auf dem Handy, das Werkzeug wurde aufgerufen.
4. Projekt-Adresse: liegt nur lokal in `%USERPROFILE%\.entwurfsforschung\wissen_projekt.json` (Feld `projekt_link`), nicht im Repo.

Folge nach Konzept: Der Konnektor ist der Hauptweg für das Diktat in der Claude-App. Stufe 2 baut ihn mit allen Werkzeugen aus. Der Knopf „Idee erzählen“ bekommt die Projekt-Adresse beim Bau aus der lokalen Datei, nicht aus `einstellungen.js` im Repo.

## Zurückgestellt (kleinere Punkte aus den Prüfungen von Stufe 3)

- Vorschläge: Ein `vorschlaege.json` mit einem JSON-Objekt statt einer Liste wird überschrieben (nur kaputtes JSON wird abgewiesen). `positionen: []` schreibt eine leere thematische Ansicht. Annehmen vergleicht Tags nur klein geschrieben, nicht normalisiert (Beinahe-Doppel möglich). Vorschläge zu Knoten im Papierkorb werden beim Löschen veraltet; ältere zeigen die ID als Titel. Protokoll-Quelle `analyse`/`claude` statt `konnektor`.
- Oberfläche: Nach neuen Knoten in der Ansicht „thematisch“ fehlt das kurze Aufleuchten; ein veraltetes Vorschlagsfeld bleibt nach dem Nachsehen offen; Meldung „schon entschieden“ auch für ersetzte Vorschläge; keine Tests für 409/Netzfehler beim Annehmen.
- `wissen.py holen`: abgebrochenes gzip gibt einen Traceback (Daten bleiben heil); ein tar ohne `wissen/` leert `daten` (Git-Verlauf und Server haben die Daten); Namen mit `:` oder reservierte Windows-Namen werden nicht abgewiesen; ssh-Fehlertext wird ungefiltert gezeigt; `.gitignore` bekommt `daten.alt/`/`daten.neu/` nur bei neu angelegtem Repo (im vorhandenen Repo von Hand ergänzt).
- `wissen.py analyse/hochladen`: Aufruf der Analyse-Umgebung ohne eigenen Test; Pakete über 200 Vorschläge ungetestet; Längen- und Stärkegrenzen prüft erst der Server; Umleitungen behalten die Anmeldung (feste https-Adresse).
- Papierkorb: Ein Nachbar, der nicht geschrieben werden kann, ist unter Windows nicht testbar (Code geprüft); scheitert die Sicherung, bleiben die Verbindungen bis zum nächsten Papierkorb stehen. Verbindungen im Kopf auf noch nicht angelegte Knoten werden beim nächsten Papierkorb mit entfernt.
- torch ist als `2.16.0` gepinnt (uv lehnt `+cpu` ab), Index für CPU-Fassungen in `analyse_anforderungen.txt`.
