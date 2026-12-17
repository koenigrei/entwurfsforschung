# Wissen (Wissensmanagement unter entwurfsforschung.de/intern/wissen)

Knoten als Markdown-Dateien mit Frontmatter in `~/wissen/` auf dem Webspace. Dieser Ordner enthält den Code
(PHP ab 7.4, Vanilla JS). Keine Inhalte der Sammlung, keine Schlüssel im Repo.

## Aufbau

**Gemeinsam (Server, PHP)**
- `gemeinsam/wissen_lib.php` – die Bibliothek, die `api.php` und `mcp.php` beide mitbringen: Konstanten (Typen, Status, Herkunft), `wissen_slug`, `wissen_wikilinks`, Frontmatter lesen und schreiben, Ablage unter `~/wissen/` (Knoten anlegen und speichern mit `stand`/409, Index `index.json`, Tabs Claude/Gespräch, Suche, Verbindungen, Papierkorb, Ansichten, Medien, Protokoll, Sperre).
  - Frontmatter: Der Leser versteht das, was die App schreibt (JSON-Werte), und die YAML-Teilmenge aus KONZEPT §6.1, die man von Hand oder in Obsidian schreibt: BOM, Leerzeichen nach `---`, Kommentare `# …`, Text mit und ohne Anführungszeichen, `true`/`false`, Zahlen, Flusslisten `[a, b]`, Blocklisten und Blocklisten aus einstufigen Abbildungen (`- ziel: …` mit `von`, `begruendung`, `datum`). Kommentare gehen beim nächsten Schreiben verloren, Werte nicht.
  - Zeilen, die der Leser nicht versteht (Blocktext `|`, tiefere Verschachtelung …), meldet er als `unklar`. Dann verweigern Speichern und Verbindungen setzen/lösen mit 422 und einer deutschen Meldung; die Datei bleibt unverändert.
  - Der Index wird neu gebaut, wenn eine Knotendatei oder der Ordner `knoten/` neuer ist als `index.json` oder die Anzahl nicht stimmt (Bearbeiten, Löschen, Umbenennen außerhalb der App).
  - Der Papierkorb nimmt Datei, Tabs und Bilder mit (`papierkorb/<Zeit>_<id>.md` und `papierkorb/<Zeit>_<id>/{claude,gespraech,medien}`); IDs im Papierkorb werden nicht neu vergeben.

**Konnektor (MCP für Claude)**
- `konnektor/mcp.php` – wird zu `dienst/wissen/mcp.php`. Zustandsloses JSON-RPC (MCP), Bearer-Schlüssel gegen den SHA-256 in `~/wissen/konnektor_schluessel.txt`, Herkunftsprüfung, Ratenbegrenzung, Protokoll `konnektor.log`. Seit Stufe 2 acht Werkzeuge (Tabelle unten), seit Stufe 3 11 (dazu `vorschlaege_einreichen`, `vorschlaege_lesen`, `thematische_ansicht_setzen`, siehe Abschnitt Stufe 3).

  | Werkzeug | Art | Argumente (Pflicht **fett**) | Zweck |
  |---|---|---|---|
  | `wissen_ueberblick` | lesend | `typ`, `tag`, `nur_eingang` | Alle Knoten mit ID, Titel, Typ, Status, Tags, Verbindungen; Eingangsknoten mit `eingang: true` |
  | `wissen_suchen` | lesend | **`q`**, `typ`, `tag`, `max` | Volltextsuche, je Treffer ein Ausschnitt (≤ 300 Zeichen) |
  | `knoten_lesen` | lesend | **`id`**, `mit_tabs`, `mit_nachbarn` | Ganzer Knoten mit `stand`, Nachbarn in beide Richtungen, auf Wunsch Claude-Dokumente und Gespräch |
  | `knoten_anlegen` | schreibend | **`titel`**, **`typ`**, **`text`**, `tags`, `verweise`, `verbindungen`, `gespraech`, `status` | Neuer Knoten mit `herkunft: diktat`, `bearbeitet: true`; `gespraech` wird Gesprächstab. Derselbe Aufruf noch einmal (gleicher Titel, ganzer Text gleich, diktiert, höchstens 10 Minuten alt) liefert `doppelt: true`; gleicher Titel mit anderem Text wird abgelehnt: „Ein Knoten mit diesem Titel wurde gerade angelegt (<id>). Änderungen mit knoten_ergaenzen nachtragen.“ |
  | `knoten_ergaenzen` | schreibend | **`id`**, **`text`** | Hängt `## Ergänzung aus dem Chat (Datum)` an, Reinhards Text bleibt; Kopie als Dokument „Ergänzung aus dem Chat“ im Tab „Claude“ |
  | `verbindung_setzen` | schreibend | **`id`**, **`ziel`**, **`begruendung`** | Verbindung mit `von: claude`; hat Reinhard sie schon gesetzt, bleibt sie und die Antwort hat `vorhanden: true` |
  | `claude_dokument_ablegen` | schreibend | **`id`**, **`titel`**, **`text`** | Dokument im Tab „Claude“ |
  | `eingang_abschliessen` | schreibend | **`id`**, **`titel`**, **`typ`**, **`zusammenfassung`**, **`stand`** (aus `knoten_lesen`), `tags`, `verweise`, `verbindungen` | Nur bei `bearbeitet: false` und unverändertem `stand`; Urnotiz bleibt unter `## Ursprüngliche Notiz`, sonst 409 („Die Notiz wurde inzwischen geändert. Mit knoten_lesen neu lesen.“) |

  `verbindungen` ist eine Liste aus `{ziel, begruendung}`. Ziele müssen vorhandene Knoten sein; fehlt eines oder hat eine ID eine ungültige Form, wird nichts geschrieben und eine Meldung nennt alle betroffenen IDs (auch `id` selbst) und verweist auf `wissen_ueberblick`. `knoten_anlegen`, `knoten_ergaenzen` und `eingang_abschliessen` liefern `unbekannte_wikilinks`: Ziele von `[[…]]` im Text, die es nicht gibt (der Text bleibt unverändert). Unbekannte Argumente lehnt jedes Werkzeug ab, ein Argument `von` gibt es nicht. Löschen kann der Konnektor nichts. Antworten schreibender Werkzeuge enthalten den Link `https://entwurfsforschung.de/intern/wissen/#k=<id>`.
- `konnektor/htaccess` – wird zu `dienst/wissen/.htaccess`: nur `mcp.php` erreichbar, `Authorization` wird an PHP weitergereicht.

**Oberfläche (intern/wissen/)**
- `web/api.php` – Web-Schnittstelle hinter der Basic Auth von `intern/`: Übersicht, Knoten (mit `unklar`), Suche im Volltext, Bild ausliefern (GET); Anlegen, Speichern, Verbindung lösen, Ansicht, Papierkorb, Bild hochladen (POST mit `X-Wissen: 1`).
- `web/htaccess` – wird zu `intern/wissen/.htaccess`: `Require user reinhard` (der Ordner schützt sich selbst, auch wenn `intern/` weiteren Nutzern offensteht), keine Verzeichnisliste, `wissen_lib.php` und `.user.ini` gesperrt, `X-Frame-Options DENY` und `Referrer-Policy no-referrer` (wenn `mod_headers` da ist).
- `web/user.ini` – wird zu `.user.ini` (`upload_max_filesize=6M`, `post_max_size=8M`).
- `web/index.html`, `web/wissen.css` – die Seite (CSP: nur eigene Skripte und Bilder) und ihre Gestaltung.
- `web/js/` – ES-Module ohne Bau-Schritt:
  - `haupt.js` – Einstieg, Hash-Navigation (`#liste`, `#netz`, `#k=<id>[&tab=…]`, `#neu=…`), Laden der Übersicht, Suche (lokal nach kurzer Pause, ab zwei Zeichen zusätzlich Volltext über `api.php?aktion=suche`).
  - `liste.js` – Liste mit Filtern nach Typ, Status und Tag; `netz.js` – Netz (Cytoscape, fcose, Ansichten frei und zeitlich).
  - `knoten.js` – Knotenseite (Kopf, Tabs Notiz/Claude/Gespräch, Editor mit Vorschau und Bildern, Verbindungen, Konfliktansicht, Papierkorb). Gesendet werden nur Kopffelder, die geändert wurden; unbekannte Werte aus der Datei bleiben sichtbar.
  - `notieren.js` – Schnellnotiz (Entwurf im Browser, Rückfrage vor dem Verwerfen, kein Doppelanlegen) und Vorschau für `#neu=`-Links.
  - `modell.js` – reine Logik ohne DOM (Filter, Suche, Netz-Elemente, Positionen, Links), geprüft mit `modell.test.mjs`.
  - `api.js`, `dom.js`, `bild.js` (Bilder verkleinern), `einstellungen.js` (`PROJEKT_LINK`, leer).
- `web/vendor/` – Cytoscape mit fcose, marked, DOMPurify, lokal (`VERSIONEN.md`).

**Werkzeuge**
- `werkzeuge/hochladen.py` – `bauen()` (Allowlist, Modulkennung `?v=`) und `hochladen` (eine SSH-Verbindung, md5-Abgleich), siehe unten.
- `werkzeuge/schluessel.py` – `neu` erzeugt den Konnektor-Schlüssel (Hash auf den Server, Schlüssel lokal nach `~/.entwurfsforschung/wissen.json`). Gibt es schon einen, bricht es ab; nur `neu --ersetzen` ersetzt ihn, und dann muss der Konnektor in claude.ai entfernt und neu hinzugefügt werden.

**Inhalte und Begleittexte**
- `beispiele/` – drei erfundene Beispielknoten (nur mit `--beispiele` und nur in ein leeres `knoten/`).
- `projekt_anweisungen.md` (Claude-Projekt, Fassung Stufe 3: Diktat, Auswertungsvorschläge lesen mit Rückfragen, Entwurf, Anlegen nach Ja, Rückfall `#neu=`), `STUFE0_TEST.md` (Probe Stufe 0), `STUFE2_TEST.md` (Abnahme Diktat am Handy), `STAND.md` (Wiedereinstieg).

**Tests**
- `tests/hilfe.php` – Testhilfe: `pruefe`, `ende`, `server_starten`, `frage`.
- `tests/test_lib.php` – Bibliothek: Slugs, Wikilinks, Frontmatter (auch von Hand geschrieben nach §6.1, BOM, Kommentare, Flusslisten, unklare Zeilen), Ablage, Index, Suche, Tabs, Medien, Papierkorb.
- `tests/test_api.php` – `web/api.php` über `php -S` (Nutzerprüfung, Lesen, Schreiben, 409, 422, Uploads, Kopfzeilen).
- `tests/test_mcp.php` – `konnektor/mcp.php` über `php -S` (Reihenfolge der Prüfungen, Schlüssel, Ratenbegrenzung, Werkzeug).
- `web/js/modell.test.mjs` – reine Modellfunktionen (`node --test`).
- `../tests/test_wissen_bau.py` – Bau, Hochladen mit gefälschter SSH-Verbindung, `.htaccess`, `schluessel.py` (ohne Netz), Projekt-Adresse im Bau, Projektanweisungen (nennen alle Werkzeuge aus `mcp.php` und den Rückfall `#neu=`).
- `../tests/test_wissen_e2e.py` – Ende-zu-Ende mit Playwright gegen `php -S` (Liste, Suche, Filter, Schnellnotiz, Netz, Knotenseite, von Hand bearbeitete Köpfe).

## Tests ausführen

PHP wird über die Umgebungsvariable `WISSEN_PHP` gefunden, sonst über `PHP_BINARY`. Tests schreiben nur in den Temp-Ordner.

    php wissen/tests/test_lib.php
    php wissen/tests/test_api.php
    php wissen/tests/test_mcp.php
    node --test "wissen/web/js/*.test.mjs"
    python -m pytest tests/test_wissen_bau.py tests/test_wissen_e2e.py -q

Jeder PHP-Test endet mit `ALLES OK`.

Lokale Installation (Windows): `winget install --id PHP.PHP.8.3 -e`. winget legt PHP unter `%LOCALAPPDATA%\Microsoft\WinGet\Packages\PHP.PHP.8.3_…` ab; ist `php` im Terminal nicht im PATH, `WISSEN_PHP` auf die `php.exe` setzen. In der `php.ini` müssen mbstring und fileinfo aktiv sein (aus `php.ini-development` kopieren).

Die PATH-Änderung gilt erst in neuen Terminals. `posix` gibt es unter Windows nicht; Tests setzen immer `WISSEN_ORDNER`.

## Hochladen und Livegang

    python wissen/werkzeuge/hochladen.py hochladen [--beispiele] [--intern-start]

Baut `intern/wissen` und `dienst/wissen` (`bauen()`), lädt beides in genau einer SSH-Verbindung hoch und vergleicht die md5-Summen. Nie in einer Schleife wiederholen: Der Server sperrt nach vielen Verbindungen etwa 15 Minuten.

- `--intern-start` ersetzt zusätzlich die Einzeldatei `intern/index.html` aus `intern_quelle/index.html`, aber nur wenn die Livedatei dieselbe md5 hat wie `git show HEAD:intern_quelle/index.html`. Sonst Abbruch (Rückgabe 3), nichts wird geändert. Vorher wird eine Sicherung `intern/index.html.vor_wissen` angelegt.
- `bauen()` hängt allen ES-Modulen eine gemeinsame Kennung `?v=<hash>` an (Importe in `js/*.js`) und `haupt.js` im HTML ebenfalls, sodass nach einem Deploy nie alte und neue Module gemischt geladen werden.
- `web/user.ini` wird als `.user.ini` ausgeliefert (`upload_max_filesize=6M`, `post_max_size=8M`), damit Bilder bis 5 MB gehen.
- `web/index.html` trägt eine Content-Security-Policy (`img-src 'self' data: blob:`): Externe Bilder in Markdown laden nicht.
- Tests: `node --test "wissen/web/js/*.test.mjs"`, `python -m pytest tests/test_wissen_bau.py tests/test_wissen_e2e.py -q` (E2E braucht Playwright und PHP; `wait_for_function` mit Pfeilfunktion schreiben, weil die CSP `eval` verbietet).

## Claude Code
Claude Code bindet den Konnektor über `headersHelper` an. Der Schlüssel steht weder in der Befehlszeile noch in `~/.claude.json`: `werkzeuge/kopfzeilen.py` liest `konnektor_schluessel` aus `~/.entwurfsforschung/wissen.json` (oder aus der Datei in `WISSEN_SCHLUESSEL_DATEI`) und gibt `{"Authorization":"Bearer …"}` aus. Bei Fehlern endet es mit Code 1, ohne Dateiinhalt auszugeben.

Registrieren (Claude Code ≥ 2.1.327, Konfiguration über stdin, nur URL und Helferbefehl):
`{"type":"http","url":"https://entwurfsforschung.de/dienst/wissen/mcp.php","headersHelper":"python <Pfad>/wissen/werkzeuge/kopfzeilen.py"}` → `claude mcp add-json wissen - --scope user`.
Prüfen: `claude mcp get wissen` (keine Kopfzeile mit Schlüssel) und in einer neuen Sitzung `/mcp` (11 Werkzeuge). Die Skill `wissensmanagement` (privates Skills-Repo) erklärt künftigen Sitzungen den Ablauf. Test: `python -m pytest -q tests/test_wissen_kopfzeilen.py`.

## Stufe 3: Auswertung (gebaut, noch nicht hochgeladen)

- Lokales Werkzeug `werkzeuge/wissen.py` mit `einrichten` (Umgebung `.venv`, Python 3.12 über uv), `holen` (eine SSH-Verbindung, ein Commit je Lauf), `analyse` (lokal, druckt nur Zahlen, schreibt `analyse.json` und `entwurf.json`) und `hochladen [--trocken]` (über den Konnektor). Aufruf aus dem Hauptordner: `python wissen/werkzeuge/wissen.py <befehl>`, alle mit `--ziel PFAD`.
- Konnektor: 11 Werkzeuge, neu `vorschlaege_einreichen`, `vorschlaege_lesen`, `thematische_ansicht_setzen`.
- Oberfläche: Liste `#vorschlaege` mit Annehmen und Ablehnen, gestrichelte Linien im Netz, Vorschläge auf der Knotenseite, Netzansicht „thematisch“ mit Themengruppen. Vorschläge ändern nichts, bis Reinhard annimmt.
- Ablauf (Claude liest und begründet): Skill `wissensmanagement`, Abschnitt „Auswertung“.
- Daten: im lokalen Git-Repo `C:\LocalOnlyData\GitHub\wissen` ohne Remote, nie im Repo `entwurfsforschung`.
