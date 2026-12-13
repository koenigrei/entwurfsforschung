<!-- Wiedereinstieg Wissensmanagement (Stufe 0 und 1).
     13.12.2026 · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 -->

# Stand Wissensmanagement

Stand: 13.12.2026 (Stufe 0 bestanden, Stufe 1 live; als Squash-Commit in main)

## Was es gibt

- Bibliothek `gemeinsam/wissen_lib.php` mit Tests in `tests/`.
- Konnektor `konnektor/mcp.php`, live unter `https://entwurfsforschung.de/dienst/wissen/mcp.php`. Ein Werkzeug: `wissen_ueberblick`. Drei erfundene Beispielknoten in `beispiele/`.
- Oberfläche `web/` (Liste, Netz, Knotenseite, Schnellnotiz, Bilder) und `web/api.php`, live unter `https://entwurfsforschung.de/intern/wissen/` (Basic Auth). Kachel „Wissensmanagement“ auf `intern/`. Sicherung der alten Startseite: `intern/index.html.vor_wissen` auf dem Server.
- Hochladeskript `werkzeuge/hochladen.py` (eine SSH-Verbindung pro Lauf) und `werkzeuge/schluessel.py`.
- Der Konnektor-Schlüssel liegt in `%USERPROFILE%\.entwurfsforschung\wissen.json` (Feld `konnektor_schluessel`). Er steht nie im Repo.

## Stand der Arbeit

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
