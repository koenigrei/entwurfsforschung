<!-- Anleitung für die Probe des Konnektors (Stufe 0 des Wissensmanagements).
     13.12.2026 · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 -->

# Probe Stufe 0: Konnektor in Claude testen

Ziel: Wir prüfen drei Dinge, bevor wir das Werkzeug ausbauen.

1. Bietet der Dialog in Ihrem Konto die Anmeldung mit Kopfzeile (Bearer) an?
2. Erreichen Aufrufe aus Anthropics Cloud den Konnektor durch Cloudflare, mit der Kopfzeile? (Das prüft Claude danach in der Protokolldatei `konnektor.log`.)
3. Öffnet die Projekt-Adresse auf dem Handy die App, und ruft Claude dort das Werkzeug auf?

Der Konnektor liegt unter `https://entwurfsforschung.de/dienst/wissen/mcp.php`. Er kennt ein Werkzeug, `wissen_ueberblick`, und drei erfundene Beispielknoten.

Der Schlüssel steht in der Datei `%USERPROFILE%\.entwurfsforschung\wissen.json` unter `konnektor_schluessel`. Öffnen Sie sie selbst. Den Schlüssel bitte nie in einen Chat mit Claude Code kopieren.

## Teil A: Konnektor hinzufügen (am Rechner)

1. Öffnen Sie `https://claude.ai/customize/connectors` (oder: claude.ai, Einstellungen bzw. Anpassen, dann Konnektoren).
2. Klicken Sie auf **Hinzufügen**, dann **Eigenen Konnektor hinzufügen**.
3. Tragen Sie als Adresse ein: `https://entwurfsforschung.de/dienst/wissen/mcp.php`. Klicken Sie auf **Weiter**.
4. Bei der Anmeldung: Gibt es die Auswahl **API-Schlüssel** oder **Request headers** (Kopfzeilen)? Wenn ja, wählen Sie sie. Wenn nein, machen Sie einen Screenshot des Dialogs und brechen ab. Das ist schon das Ergebnis zu Frage 1.
5. Kopfzeilenname: `Authorization`.
6. Gibt es die Option **Send as: Authorization: Bearer**? Dann wählen Sie sie und fügen nur den Schlüssel ein. Sonst tippen Sie als Wert `Bearer ` (mit Leerzeichen) und danach den Schlüssel.
7. Klicken Sie auf **Hinzufügen**. Erscheint danach **Verbinden**, klicken Sie darauf.

Hinweis: Der Schlüssel lässt sich später nicht ändern. Bei einem Tippfehler entfernen Sie den Konnektor und legen ihn neu an.

Bitte an Claude melden: Ging Schritt 4 (ja/nein)? Kam eine Fehlermeldung (Wortlaut oder Screenshot)? Steht der Konnektor in der Liste als verbunden?

## Teil B: Projekt anlegen

1. Legen Sie in claude.ai ein neues Projekt an: **Wissensmanagement**.
2. Öffnen Sie die Datei `wissen/projekt_anweisungen.md`. Kopieren Sie den Text unter der Trennlinie und fügen Sie ihn bei den Projektanweisungen ein.
3. Starten Sie einen Chat im Projekt. Klicken Sie im Eingabefeld auf das Werkzeug- bzw. Konnektor-Menü und schalten Sie den neuen Konnektor ein.

## Teil C: Test am Rechner

1. Fragen Sie im Chat: „Was ist in meiner Sammlung?“
2. Erwartet: Claude ruft `wissen_ueberblick` auf (Sie sehen den Aufruf und müssen ihn eventuell erlauben) und nennt drei Beispielknoten mit Titel, Typ und Verbindungen.
3. Kopieren Sie die Projekt-Adresse aus der Browserzeile (`https://claude.ai/project/...`) und geben Sie sie Claude Code.

Bitte an Claude melden: die Projekt-Adresse; was Claude im Chat geantwortet hat; bei Fehlern ein Screenshot.

## Teil D: Test auf dem Handy

1. Schicken Sie sich die Projekt-Adresse per Notiz oder Mail selbst und tippen Sie auf dem Handy darauf.
2. Öffnet sich die Claude-App, oder der Browser? (Frage 3, erster Teil.)
3. Taucht der Konnektor in der App auf? Gegebenenfalls dort einschalten.
4. Stellen Sie im Projekt dieselbe Frage: „Was ist in meiner Sammlung?“

Bitte an Claude melden: App oder Browser; ob Claude das Werkzeug aufgerufen hat; Screenshot, falls nicht.

## Danach

Claude liest die Protokolldatei `konnektor.log` auf dem Server (eine SSH-Verbindung). Erwartet werden Zeilen mit `status 200`, `werkzeug wissen_ueberblick` und einer Kennung (`ua`) von Anthropic, je einmal vom Rechner und vom Handy.

## Was folgt aus dem Ergebnis

- Frage 1 oder 2 scheitert (keine Kopfzeilen-Anmeldung, oder die Aufrufe kommen nicht an): Der Link-Rückfall wird der Hauptweg. Der Konnektor dient dann nur Claude Code.
- Nur der Link scheitert (öffnet die App nicht): Das Projekt wird in der App angeheftet und von dort geöffnet.
- Alles gelingt: Die Projekt-Adresse kommt als Knopf in die Oberfläche, und wir bauen den Konnektor mit allen Werkzeugen aus (Stufe 2).
