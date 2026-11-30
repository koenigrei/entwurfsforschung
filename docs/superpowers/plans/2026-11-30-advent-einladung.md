# Persönlicher Adventskalender – Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `https://entwurfsforschung.de/advent/` zeigt jeder Person einen zufällig zugeteilten, festen Adventskalender aus dem Design Explorer, mit täglichem Dada-Spruch (mit Vornamen oder anonym), freiwilliger Mail-Erinnerung 1.–24.12.2026, Follow-Links und Logos.

**Architecture:** Statische Seite plus `api.php` und `erinnern.php` auf dem Webspace (PHP 8.3, Muster `notizen/api.php`). Kalenderdaten und Bilder werden vom Design Explorer geladen (`/lab/design-explorer/daten/advent.json`). Die Spruchwahl ist eine reine Funktion, in JS und PHP gleich implementiert und über gemeinsame Testfälle verglichen. Eigener Bau- und Hochladeweg in `advent/` (wie `intern/`), nicht Teil von `bauen.py`/`deploy.py`.

**Tech Stack:** HTML/CSS/JS ohne Bibliotheken, PHP 8.3 (Code lauffähig ab 7.4), Python 3 für Bau/Upload/Prüfung, `node --test`, Exim auf dem Webspace über `/usr/sbin/sendmail`.

**Spec:** `docs/superpowers/specs/2026-11-30-advent-einladung-design.md`

## Global Constraints

- Keine fremden Server/CDNs (AGENTS.md 5); Schrift Geist vom eigenen Server (`/schrift/geist.css`), dunkel voreingestellt, Akzent #9ea0f3 (dunkel) / #4649e1 (hell), localStorage-Schlüssel `entwurfsforschung-sprache`, `entwurfsforschung-theme`.
- Daten außerhalb des Web: `~/ki_advent/` (0700, Dateien 0600). Home über `posix_getpwuid(posix_geteuid())`, Testordner über Umgebungsvariable `ADVENT_ORDNER`.
- Absender `Adventskalender · entwurfsforschung.de <advent@entwurfsforschung.de>`, Envelope `-f advent@entwurfsforschung.de`.
- Erinnerung nur 1.–24.12.2026, 7:00 Europe/Berlin (Server läuft in UTC−7: Cron stündlich, Skript prüft Berliner Stunde = 7).
- Löschung aller Teilnehmerdaten am 27.12.2026.
- Spruchvorrat je Sprache: ≥ 300 `name` (enthalten `{name}` genau einmal), ≥ 150 `anonym` (ohne `{name}`).
- Vorname: Länge ≤ 40, nur Buchstaben (Unicode), Leerzeichen, Bindestrich, Apostroph; sonst wie kein Name.
- Autorenzeile „Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic“ und KI-Hinweis auf der Seite.
- Follow-Links: instagram.com/koenigreinhard, bsky.app/profile/rkoenig.bsky.social, fediscience.org/@koenig, Facebook-Seite 122093716653554824, linkedin.com/in/reinhardkoenig. Logos über `kopf.herkunft(Q)`.
- Nie andere Ordner auf dem Server überschreiben (andere Sitzungen laden parallel hoch).

## Review Focus

1. Gleiche E-Mail zweimal angemeldet → kein zweiter Eintrag, keine Mailflut (≤ 3 Bestätigungsmails/Tag/Adresse). Test in Task 3.
2. Name mit HTML/Emoji/sehr lang → escaped bzw. verworfen, nie Code in Seite oder Mail. Tests in Task 1 und 3.
3. Cron läuft doppelt oder bricht ab → niemand bekommt zwei Mails am selben Tag. Test in Task 4.
4. localStorage gesperrt (privates Fenster) → Seite funktioniert, Kalender zufällig je Aufruf, kein Absturz. Test in Task 5.
5. Mail-Link auf neuem Gerät (`?k=<token>`) → gleicher Kalender und Name, Token danach aus der Adresszeile entfernt. Test in Task 5.

---

### Task 1: Logik – Zuteilung, Tag, Spruchwahl (JS und PHP gleich)

**Files:**
- Create: `advent/logik.js`, `advent/logik.php`, `advent/tests/faelle.json`, `advent/tests/logik.test.mjs`, `advent/tests/logik_test.php`

**Interfaces:**
- Produces (JS, UMD wie `viewer/advent.js`, global `AdventLogik`):
  `KALENDER = ["instagram","bluesky","mastodon","facebook","linkedin"]`;
  `zuteilen(zufall01: number) -> string`;
  `adventTag(berlinDatum: "JJJJ-MM-TT") -> 1..24` (vor 1.12. → 1, nach 24.12. → 24);
  `spruchIndex(id: string, tag: number, anzahl: number) -> number` (Permutation von `0..anzahl-1` mit Samen `id`, FNV-1a + mulberry wie `zufall()` in `viewer/advent.js`, Fisher-Yates, Rückgabe `perm[(tag-1) % anzahl]`);
  `nameSauber(roh: string) -> string|null`;
  `spruch(vorrat, sprache: "de"|"en", id, tag, name|null) -> string` (wählt `name`- oder `anonym`-Liste, setzt Name ein).
- Produces (PHP, gleiche Namen mit Präfix): `advent_zuteilen`, `advent_tag`, `advent_spruch_index`, `advent_name_sauber`, `advent_spruch`.

- [ ] **Step 1: Testfälle schreiben** – `faelle.json`: 20 Tripel `{id, tag, anzahl, index}` (mit JS erzeugt, dann eingefroren) und Namensfälle: `"Anna"→"Anna"`, `"  Jean-Luc "→"Jean-Luc"`, `"O'Brien"→"O'Brien"`, `"Zoë"→"Zoë"`, `"<b>x</b>"→null`, `"a".repeat(41)→null`, `""→null`, `"😀"→null`.
- [ ] **Step 2: `logik.test.mjs`** – `spruchIndex` für feste id über tag 1..24 ergibt 24 verschiedene Werte bei anzahl 300; zwei ids unterscheiden sich an Tag 1 in ≥ 1 von 10 Paaren; gleiches Ergebnis bei zweitem Aufruf; `adventTag("2026-11-30")==1`, `("2026-12-13")==13`, `("2026-12-31")==24`; alle `faelle.json` passen; `spruch` mit Name enthält den Namen, ohne Name nimmt die `anonym`-Liste.
- [ ] **Step 3: `node --test advent/tests/` → FAIL** (Modul fehlt).
- [ ] **Step 4: `logik.js` implementieren, dann `logik.php`** (32-Bit-Arithmetik in PHP mit `& 0xFFFFFFFF` und eigener `imul`-Funktion).
- [ ] **Step 5: `node --test advent/tests/` und `php advent/tests/logik_test.php` → beide PASS**, PHP prüft dieselben `faelle.json`.
- [ ] **Step 6: Commit** `Advent: Logik Zuteilung/Tag/Spruchwahl in JS und PHP mit gemeinsamen Testfällen`.

### Task 2: Texte – Spruchvorrat, Willkommen, Mails

**Files:**
- Create: `advent/sprueche.json`, `advent/texte.json`, `advent/pruefe_texte.py`

**Interfaces:**
- Produces: `sprueche.json` = `{"de": {"name": [..], "anonym": [..]}, "en": {...}}`; `texte.json` = `{"de"|"en": {"willkommen": [Absätze], "knopf_ja", "knopf_nein", "einwilligung", "danke_bestaetigen", "bestaetigt", "abgemeldet", "mail_bestaetigung": {"betreff","text"}, "mail_tag": {"betreff","text"}, "fusszeile"}}`, Platzhalter `{name}`, `{tag}`, `{link}`, `{abmelden}`, `{spruch}`.

- [ ] **Step 1: `pruefe_texte.py`** – prüft Mindestzahlen (300/150 je Sprache), `{name}` genau einmal in `name` und nie in `anonym`, keine Dubletten (normalisiert), Länge ≤ 220 Zeichen, alle Schlüssel in beiden Sprachen, Platzhalter in Mailtexten vorhanden. Ausgabe „ok“ oder Liste der Fehler, Exitcode.
- [ ] **Step 2: `python advent/pruefe_texte.py` → FAIL** (Dateien fehlen).
- [ ] **Step 3: Texte schreiben** – Stil `dada` aus `AutoPublish/stile/LEITFADEN.md`, Themen Advent/Türen/Gartenatelier/Schnee/Bauteile; Deutsch und Englisch eigenständig; warm, Namen nie verballhornt. Willkommensgruß fragt nach Vorname/E-Mail, beides freiwillig. In Paketen schreiben (z. B. 4 × 75 + 2 × 75 je Sprache), nach jedem Paket prüfen.
- [ ] **Step 4: `python advent/pruefe_texte.py` → ok.**
- [ ] **Step 5: Commit** `Advent: Spruchvorrat (DE/EN), Willkommens- und Mailtexte mit Prüfer`.

### Task 3: API – Anmelden, Bestätigen, Abmelden, Ich

**Files:**
- Create: `advent/api.php`, `advent/mail.php`, `advent/tests/test_api.php` (Muster `notizen/test_api.php`: `php -S` im Temp-Ordner, `ADVENT_ORDNER`, `ADVENT_MAIL_ORDNER` statt Versand)

**Interfaces:**
- Consumes: `logik.php` (`advent_name_sauber`, `advent_zuteilen`), `texte.json`.
- Produces: `mail.php` → `advent_mail_senden(string $an, string $betreff, string $text, string $html, string $abmelden_url): bool` (bei gesetztem `ADVENT_MAIL_ORDNER` schreibt sie eine Datei statt zu senden; sonst `mail()` mit `-f`, Kopf `List-Unsubscribe`, `Reply-To` nicht nötig, From wie Constraints); Speicher `~/ki_advent/teilnehmer.json` = `{token: {email, name|null, kalender, sprache, status: "offen"|"bestaetigt", erstellt, mails_heute: {datum, zahl}, zuletzt_erinnert: "JJJJ-MM-TT"|null}}`, Schreiben mit `flock`.
- Endpunkte (`advent/api.php`, online `/advent/api.php`):
  `POST ?aktion=anmelden` JSON `{email, name?, kalender, sprache, website}` (`website` = Honigtopf, muss leer sein) → `200 {ok:true}`; ungültig → `400`; Begrenzung → `429`.
  `GET ?aktion=bestaetigen&t=` → 302 auf `/advent/?k=<t>&bestaetigt=1`.
  `GET ?aktion=abmelden&t=` → löscht, 302 auf `/advent/?abgemeldet=1`.
  `GET ?aktion=ich&t=` → `{name, kalender, sprache}` nur bei bestätigtem Token, sonst `404`.

- [ ] **Step 1: `test_api.php`** mit Fällen: Anmelden → Mail-Datei mit Bestätigungslink; Bestätigen → Status bestaetigt; `ich` liefert Name und Kalender; gleiche E-Mail erneut → kein zweiter Token, höchstens 3 Bestätigungsmails/Tag; Honigtopf gefüllt → `200` ohne Eintrag; ungültige E-Mail → `400`; Name `<b>x</b>` → gespeichert als `null`; Kalender außerhalb `KALENDER` → `400`; > 10 Anmeldungen/Stunde je IP → `429`; Abmelden → Eintrag weg; falscher Token → `404`, nie andere Daten; Dateirechte 0600.
- [ ] **Step 2: `php advent/tests/test_api.php` → FAIL.**
- [ ] **Step 3: `mail.php` und `api.php` implementieren** (Kopfzeilen wie `notizen/api.php`: no-store, noindex, nosniff; Token `bin2hex(random_bytes(16))`; IP-Zähler in `~/ki_advent/ips.json` nur als Hash).
- [ ] **Step 4: `php advent/tests/test_api.php` → alle PASS.**
- [ ] **Step 5: Commit** `Advent: api.php (Double-Opt-In, Abmelden, Begrenzungen) und mail.php mit Tests`.

### Task 4: Erinnerung und Aufräumen (Cron)

**Files:**
- Create: `advent/erinnern.php`, `advent/tests/test_erinnern.php`

**Interfaces:**
- Consumes: `logik.php`, `mail.php`, `texte.json`, `sprueche.json`, Speicher aus Task 3.
- Produces: CLI `php erinnern.php [--jetzt=JJJJ-MM-TTTHH:MM] [--trocken]`: läuft nur, wenn Berliner Stunde 7 und Datum 2026-12-01..24; schickt je bestätigtem Eintrag mit `zuletzt_erinnert != heute` eine Mail (Spruch = `advent_spruch(vorrat, sprache, token, tag, name)`, gleiche Wahl wie die Seite, weil die Seite nach Anmeldung `id = token` setzt), setzt `zuletzt_erinnert` nach jedem Versand sofort; ab 2026-12-27 löscht es `~/ki_advent/` vollständig. `--trocken` zeigt nur Anzahl. Protokoll `~/ki_advent/lauf.log` ohne Adressen.

- [ ] **Step 1: `test_erinnern.php`**: 3 Einträge (2 bestätigt, 1 offen) → um 7:00 am 5.12. genau 2 Mails, Betreff enthält „5“; zweiter Lauf gleiche Stunde → 0 Mails; 6:00 → 0; 25.12. → 0; 27.12. → Ordner gelöscht; Mailtext enthält Abmeldelink mit Token und den Namen; anonymer Eintrag → Spruch aus `anonym`.
- [ ] **Step 2: → FAIL. Step 3: implementieren. Step 4: → PASS.**
- [ ] **Step 5: Commit** `Advent: tägliche Erinnerung 1.–24.12. und Löschung am 27.12.`.

### Task 5: Seite

**Files:**
- Create: `advent/vorlage.html`, `advent/advent.css`, `advent/seite.js`, `advent/datenschutz.vorlage.html`, `advent/bauen.py`, `advent/tests/seite.test.mjs`

**Interfaces:**
- Consumes: `AdventLogik` (Task 1), `/lab/design-explorer/advent.js` (`Advent.heute`, `oeffnetSich`, `simulationsTag`, `tagName`), `/lab/design-explorer/daten/advent.json` (`kalender[].plattform`, `.hintergrund{vorschau,gross,alt,alt_de,uid,variante}`, `.anordnung[{tag,x,y,w,h}]`, `.tueren[{tag,datum,bild,vorschau,alt,spruch,variante,uid}]` – Bildpfade relativ zu `/lab/design-explorer/`), `sprueche.json`, `texte.json`, `api.php`.
- Produces: `bauen.py` → `advent/_bau/` mit `index.html`, `datenschutz.html`, `advent.css`, `seite.js`, `logik.js`, `sprueche.json`, `texte.json`, `api.php`, `mail.php`, `logik.php`, `erinnern.php`, `.htaccess` (no-cache für html/json, `erinnern.php`/`logik.php`/`mail.php` per Web gesperrt); Logos aus `kopf.herkunft(Q)` mit `Q = C:/LocalOnlyData/GitHub/Planungsgrundlagen`; Versionskennung `?v=` an js/css.
- `seite.js` reine Funktionen (exportiert für Tests): `ladeZustand(speicher) -> {id, kalender, name, token, offen:Set}` (fehlender/kaputter Speicher → neue id, Kalender per `zuteilen(Math.random())`), `uebernimmLink(suche, zustand, ich) -> zustand` (setzt `id = token`, Kalender und Name aus `ich`).

- [ ] **Step 1: `seite.test.mjs`**: `ladeZustand` mit Speicher, der wirft → gültiger Zustand; mit gespeichertem Kalender → derselbe Kalender; `uebernimmLink("?k=abc", z, {name:"Anna", kalender:"bluesky"})` → `kalender=="bluesky"`, `name=="Anna"`, `id=="abc"`.
- [ ] **Step 2: → FAIL. Step 3: Seite bauen:** oben Logos (Uni + InfAU, verlinkt) und DE/EN, Hell/Dunkel; Tagesspruch-Zeile; Willkommensblock beim ersten Besuch (Felder, Einwilligung mit Link auf `datenschutz.html`, „Erinnert mich“ / „Ohne Angaben weiter“, Honigtopf versteckt), danach Link „Name/Erinnerung ändern“; ein Kalender mit Türen und Dialog wie `zeigeAdvent` in `AutoPublish/viewer/app.js:803-877` (Türen öffnen ab Tag, Weg zur Variante → `/lab/design-explorer/#/v/<variante>`); Follow-Leiste; Fuß mit Impressum, Datenschutz, Autorenzeile, KI-Hinweis; `?bestaetigt=1`/`?abgemeldet=1` zeigen Hinweis; `?k=` per `history.replaceState` entfernen.
- [ ] **Step 4: `node --test advent/tests/` → PASS; `python advent/bauen.py` → `_bau/` vollständig; lokal mit `php -S` aus `_bau/` und einer Kopie von `advent.json` prüfen (`?advent=2026-12-24`: alle Türen offenbar, Spruch Tag 24; privates Fenster: Seite läuft).**
- [ ] **Step 5: Commit** `Advent: Seite mit Willkommen, Tagesspruch, Kalender, Follow-Links, Logos, Datenschutz`.

### Task 6: Server, DNS, Weiterleitung, Live-Prüfung

**Files:**
- Create: `advent/hochladen.py`, `advent/README.md`

**Interfaces:**
- Consumes: `_bau/` (Task 5), `deploy.local.json`.
- Produces: `hochladen.py` lädt `_bau/` per tar über ssh nach `<docroot>/advent/` (nur dieser Ordner), legt `~/ki_advent` (0700) an, ergänzt die crontab um genau eine Zeile `5 * * * * /usr/local/bin/php $HOME/<docroot>/advent/erinnern.php >> $HOME/ki_advent/cron.log 2>&1` (bestehende Zeilen bleiben, Sicherung vorher); `--probe <adresse> <tag>` schickt eine Probemail.

- [ ] **Step 1: DNS in Cloudflare** (Reinhard meldet sich an): SPF ersetzen durch `v=spf1 include:spf.protection.outlook.com ip4:92.205.169.52 include:secureserver.net -all` (vorher ≤ 10 Lookups prüfen), TXT `default._domainkey` = Schlüssel aus cPanel-Zone, `_dmarc` = `v=DMARC1; p=none;`. cPanel: entwurfsforschung.de Mail-Routing auf „remote“.
- [ ] **Step 2: Weiterleitung** advent@ → koenig@entwurfsforschung.de im Microsoft-365-Admin (Alias am Postfach oder Weiterleitung).
- [ ] **Step 3: `python advent/hochladen.py`**, dann `curl -sI https://entwurfsforschung.de/advent/` → 200; `curl https://entwurfsforschung.de/advent/erinnern.php` → 403.
- [ ] **Step 4: Probemail an mail-tester.com** → Ergebnis ≥ 9/10, SPF pass, DKIM pass. Probemail an koenig@entwurfsforschung.de (Reinhard bestätigt Eingang). Antwort an advent@ kommt bei koenig@ an.
- [ ] **Step 5: Live-Durchlauf** mit eigener Testadresse: Anmelden, Bestätigen, `php erinnern.php --jetzt=2026-12-01T07:00` (mit Testordner), Abmelden; danach Testeintrag weg.
- [ ] **Step 6: Commit** `Advent: Hochladen, Cron, README`; Memory-Eintrag `advent-einladung` anlegen.
