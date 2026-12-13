<!-- Wiedereinstieg Wissensmanagement (Stufe 0 und 1).
     13.12.2026 · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 -->

# Stand Wissensmanagement

Stand: 13.12.2026 (Stufe 1 live, Abnahme durch Reinhard offen)

## Was es gibt

- Bibliothek `gemeinsam/wissen_lib.php` mit Tests in `tests/`.
- Konnektor `konnektor/mcp.php`, live unter `https://entwurfsforschung.de/dienst/wissen/mcp.php`. Ein Werkzeug: `wissen_ueberblick`. Drei erfundene Beispielknoten in `beispiele/`.
- Oberfläche `web/` (Liste, Netz, Knotenseite, Schnellnotiz, Bilder) und `web/api.php`, live unter `https://entwurfsforschung.de/intern/wissen/` (Basic Auth). Kachel „Wissensmanagement“ auf `intern/`. Sicherung der alten Startseite: `intern/index.html.vor_wissen` auf dem Server.
- Hochladeskript `werkzeuge/hochladen.py` (eine SSH-Verbindung pro Lauf) und `werkzeuge/schluessel.py`.
- Der Konnektor-Schlüssel liegt in `%USERPROFILE%\.entwurfsforschung\wissen.json` (Feld `konnektor_schluessel`). Er steht nie im Repo.

## Stand der Arbeit

- Branch `wissen-stufe0-1` im Worktree `entwurfsforschung_wissen`, noch nicht gemergt, nicht gepusht.
- 13.12.2026, Nachbesserung nach der Abschlussprüfung, live: Kopfdaten von Hand (KONZEPT §6.1, Obsidian) bleiben beim Speichern erhalten, unverstandene Kopfzeilen sperren das Schreiben (422); Schnellnotiz mit Entwurf im Browser und Rückfrage vor dem Verwerfen; Suche im Volltext; Filter nach Tag und Status; Papierkorb nimmt Bilder mit und gibt IDs nicht neu aus; `intern/wissen/.htaccess` mit `Require user reinhard`, `X-Frame-Options`, `Referrer-Policy`; `schluessel.py neu` ersetzt nur mit `--ersetzen`. Bericht: `.superpowers/sdd/PLAN_stufe0_1/final-fix-report.md` (nur im Worktree).
- Live seit 13.12.2026 (Task 10). Offen: Abnahme im Browser und auf dem Handy (Kachel, Schnellnotiz, Knoten bearbeiten, Bild, Netz; Beispielknoten ggf. über den Papierkorb löschen).
- Offen: die Probe von Reinhard nach `STUFE0_TEST.md` (Projektanweisungen: `projekt_anweisungen.md`).
- Plan (Tasks 1–10 umgesetzt):  `_prozess/konzepte/2026-12-13_Wissensmanagement/PLAN_stufe0_1.md` im Repo Planungsgrundlagen.

## Ergebnis der Probe

Noch offen. Hier eintragen (und im Konzept, Abschnitt 7, Stufe 0):

1. Kopfzeilen-Anmeldung (Bearer) im Dialog angeboten: ?
2. Aufrufe aus der Cloud kommen an (`konnektor.log`, `status 200`, `ua` von Anthropic): ?
3. Projekt-Adresse öffnet die App auf dem Handy, Claude ruft das Werkzeug dort auf: ?
4. Projekt-Adresse: (nicht ins öffentliche Repo, wenn sie nicht bewusst freigegeben wird)

Entscheidung nach Konzept: Scheitert 1 oder 2, wird der Link-Rückfall der Hauptweg und der Konnektor dient nur Claude Code. Scheitert nur der Link, wird das Projekt in der App angeheftet. Ist der Link brauchbar, trägt Task 7 ihn in `einstellungen.js` ein.
