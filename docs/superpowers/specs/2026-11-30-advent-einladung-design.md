# Persönlicher Adventskalender zum Verschicken – Entwurf

Stand 30.11.2026 · Wunsch Reinhard König · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic

## Absicht

Reinhard möchte die fünf Adventskalender des Design Explorers
(`lab/design-explorer/#/p/gartenatelier-konzeptstudie/advent`) als Gruß an Menschen verschicken. Jede Person sieht
**nur einen** Kalender und öffnet dort Tag für Tag die Türen. Ein Willkommensgruß im Dada-/Unsinnsstil fragt freiwillig
nach Vorname und E-Mail. Wer die E-Mail angibt, wird bis zum 24.12.2026 täglich an sein Türchen erinnert. Über dem
Kalender steht jeden Tag ein neuer Unsinnsspruch, mit dem Vornamen, wenn er bekannt ist, sonst mit anonymer Anrede.
Darunter stehen Follow-Links zu den fünf Kanälen der automatischen Posts. Nebenbei soll der Gruß also auch zu den
Kanälen führen.

## Ziele

- Ein gemeinsamer Link für alle: `https://entwurfsforschung.de/advent/` (Entscheidung Reinhard: Weg A).
- Kalender beim ersten Besuch zufällig (einer von 5: instagram, bluesky, mastodon, facebook, linkedin) und danach immer
  derselbe. Im Browser gemerkt; bei Angemeldeten trägt der Link aus der Mail den Kalender mit, auch auf andere Geräte.
- Türen wie im Design Explorer: Hintergrund, Türlagen, Türbild, englischer Spruch, Weg zur Variante. Öffnen ab dem
  eigenen Tag (Berliner Datum). Geöffnete Türen merkt sich der Browser.
- Willkommensgruß (Dada), Vorname und E-Mail beide freiwillig, es geht auch ganz ohne Angaben.
- Tagesspruch über dem Kalender aus einem **großen Vorrat**, damit nicht alle dasselbe bekommen:
  ≥ 300 Sprüche mit Vornamen, ≥ 150 anonym, je Sprache (DE und EN getrennt geschrieben, keine Übersetzung Wort für Wort,
  denn Dada lebt vom Klang).
- Tägliche Erinnerungsmail 1.–24.12.2026 an Bestätigte, mit dem Tagesspruch der Person und ihrem Link.
- Follow-Links unter dem Kalender: Instagram (https://www.instagram.com/koenigreinhard/), Bluesky
  (https://bsky.app/profile/rkoenig.bsky.social), Mastodon (https://fediscience.org/@koenig), Facebook (Seite der Posts,
  https://www.facebook.com/profile.php?id=122093716653554824 – vor dem Einbau prüfen), LinkedIn
  (https://www.linkedin.com/in/reinhardkoenig/).
- Logos der Bauhaus-Universität Weimar und der Professur InfAU (wie im Kopf der Website, `kopf.py`) mit Links zur Uni
  (https://www.uni-weimar.de/) und zur Professur (wie auf der Startseite verlinkt).
- Zweisprachig DE/EN wie die ganze Website (Umschalter, Schlüssel `entwurfsforschung-sprache`).

## Nicht-Ziele

- Keine personalisierten Links, die Reinhard vorher anlegt (Weg B verworfen).
- Keine Übersicht für Reinhard, wer sich angemeldet hat, über das Nötige hinaus (siehe Werkzeug unten).
- Keine Laufzeit-KI: alle Sprüche entstehen vorab und liegen als Datei vor.
- Keine Werbe-Newsletter: die Mails erinnern nur an die Tür, nach dem 24.12. kommt nichts mehr.

## Anti-Ziele (wäre ein Fehlschlag, selbst wenn es technisch läuft)

- Mails landen im Spam oder wirken wie Massenwerbung.
- Jemand bekommt Mails, der sich nicht selbst eingetragen hat (darum Bestätigungsmail).
- Adressen bleiben nach der Aktion liegen oder werden öffentlich lesbar.
- Ein Spruch verletzt jemanden. Unsinn ja, Spott über den Namen nein. Namen werden nie verballhornt.

## Randbedingungen

- Webspace Host Europe/GoDaddy (cPanel, PHP 8.3, Cron, Exim lokal, `LIMITS MAILMAX=10` je Verbindung). Keine
  fremden Server und keine CDNs (AGENTS.md Punkt 5).
- Mails der Domain liegen bei Microsoft 365 (MX Outlook, SPF `include:spf.protection.outlook.com -all`, kein DMARC).
  Im cPanel-Paket ist DKIM („emailauth“) abgeschaltet.
- Weg 1 (Entscheidung Reinhard): Versand vom Webspace. Dafür kommt der Webspace in den SPF-Eintrag (Cloudflare-DNS).
  Erst prüfen, über welchen Weg Exim wirklich zustellt (direkt von 92.205.169.52 oder über ein GoDaddy-Relay), dann den
  passenden Eintrag setzen (`ip4:92.205.169.52` bzw. `include:spf-0.secureserver.net`). DKIM: bei Host Europe
  freischalten lassen, falls möglich; sonst SPF allein (reicht bei kleiner Menge für Gmail und Co.). DMARC `p=none`
  ergänzen, ändert an der Zustellung der Microsoft-Mails nichts.
- cPanel hält entwurfsforschung.de für eine lokale Mail-Domain („detected local“). Auf „remote“ stellen, damit Mails vom
  Server an @entwurfsforschung.de-Adressen bei Microsoft ankommen.
- Datenschutz (DSGVO): Einwilligung mit Hinweis auf der Seite, Bestätigungsmail (Double-Opt-In), Abmeldelink in jeder
  Mail, Löschung aller Adressen am 27.12.2026 (Cron), Datenschutzhinweis-Seite `advent/datenschutz.html` mit
  Verantwortlichem wie im Impressum. Name ohne E-Mail bleibt nur im Browser.
- Start: Tür 1 öffnet am 1.12.2026. Seite und Anmeldung sollen am 30.11. abends live sein, die erste Erinnerung geht am
  1.12. um 7:00 raus.

## Wege (Approaches)

Mailversand (Reinhard hat Weg 1 gewählt):

1. **Versand vom Webspace, DNS ergänzen** – gewählt. Daten bleiben auf dem eigenen Webspace, kein weiterer Dienst.
   Kosten: SPF-Änderung, DKIM eventuell nicht möglich.
2. Versand über das Microsoft-365-Postfach (SMTP AUTH) – verworfen: SMTP AUTH ist dort oft abgeschaltet, Passwort auf
   dem Server nötig.
3. Versanddienst (Brevo o. ä.) – verworfen: neues Konto, Auftragsverarbeitung, Adressen bei Dritten.

Kalender-Zuteilung: A) ein Link, Zufall im Browser (gewählt) vs. B) Link je Person (verworfen, zu viel Handarbeit).

## Aufbau

Neuer Ordner `advent/` im Repo entwurfsforschung, von `bauen.py` nach `site/advent/` kopiert (oder eigener
Hochladeweg wie `intern/`, Entscheidung des Bauenden), online unter `/advent/`.

- `index.html`, `advent.css`, `seite.js`: Seite im Stil der Website (Kopf aus `kopf.py`, Geist, dunkel als Voreinstellung,
  Akzent #9ea0f3/#4649e1, Hell/Dunkel, DE/EN, Fußzeile mit Impressum).
- Kalenderdaten und Bilder werden **nicht kopiert**, sondern vom Design Explorer geladen:
  `/lab/design-explorer/daten/advent.json` und die dort genannten Bildpfade (gleiche Herkunft). Die Logik
  (`berlinTag`, `oeffnetSich`, `simulationsTag`, `tagName`) kommt aus `viewer/advent.js` (Kopie oder Verweis auf
  `/lab/design-explorer/advent.js`). `?advent=2026-12-13` simuliert ein Datum wie im Explorer.
- `sprueche.json`: `{"de": {"name": [...], "anonym": [...]}, "en": {...}}`, Platzhalter `{name}`. Wahl für Person und Tag:
  Permutation des Vorrats, fest aus der Personenkennung (Zufallssamen), Index = Tag − 1. So wiederholt sich bei einer
  Person in 24 Tagen nichts, verschiedene Personen bekommen verschiedene Sprüche, und Neuladen zeigt denselben Spruch.
  Vor dem 1.12. Tag 1, nach dem 24.12. Tag 24. Seite und Mail nutzen dieselbe Funktion (JS und PHP, gegenseitig geprüft
  mit einem gemeinsamen Testfall).
- Browser-Speicher (`localStorage`, Schlüssel `advent-2026`): `{id, kalender, name?, token?, offen: [...]}`. `id` ist eine
  zufällige Kennung, beim ersten Besuch erzeugt.
- Willkommen: beim ersten Besuch über dem Kalender (kein Sperrbildschirm): Dada-Gruß, Felder Vorname und E-Mail,
  Einwilligungshaken (nur nötig mit E-Mail), Knöpfe „Erinnert mich“ und „Ohne Angaben weiter“. Später über einen
  kleinen Link „Name/Erinnerung ändern“ wieder erreichbar. Honigtopf-Feld gegen Bots.
- `api.php` (Muster `notizen/api.php`), Daten außerhalb des Web in `~/ki_advent/` (0700, Dateien 0600):
  - `POST anmelden {name?, email, kalender, id}` → legt Eintrag mit `token` (zufällig, 32 Zeichen) an, Status
    „offen“, schickt Bestätigungsmail. Gleiche E-Mail erneut: keine zweite Anmeldung, höchstens neue Bestätigungsmail,
    höchstens 3 pro Tag. Begrenzung je IP (z. B. 10 Anmeldungen pro Stunde).
  - `GET bestaetigen?t=<token>` → Status „bestätigt“, leitet auf `/advent/?k=<token>` weiter.
  - `GET abmelden?t=<token>` → löscht den Eintrag sofort, zeigt eine kurze Bestätigung.
  - `GET ich?t=<token>` → `{name, kalender}`, damit der Mail-Link auf jedem Gerät Kalender und Namen wiederherstellt.
- `erinnern.php` (Cron, PHP-CLI, täglich 7:00 Berlin, nur 1.–24.12.): je Bestätigtem eine Mail, Text und HTML, Betreff
  z. B. „Türchen 7 klopft“ / „Door 7 is knocking“ in der Sprache der Anmeldung, Tagesspruch der Person, Knopf zum
  Kalender (`?k=<token>`), Abmeldelink, Kopf `List-Unsubscribe`. Höchstens 10 Mails je SMTP-Verbindung, kleine Pause
  dazwischen, Protokoll ohne Adressen. Merkt sich je Tag, wer schon bekommen hat (kein Doppelversand bei Neustart).
- `aufraeumen`: am 27.12.2026 löscht der Cron `~/ki_advent/` (Teilnehmerdaten) und sich selbst.
- Werkzeug lokal `advent/werkzeug.py` (per SSH): `zahl` (Anmeldungen offen/bestätigt, ohne Adressen), `probe <tag>`
  (Probemail an eine angegebene Adresse), `trocken` (zeigt, was heute verschickt würde, ohne Adressen).
- Absender `Adventskalender · entwurfsforschung.de <advent@entwurfsforschung.de>`. Antworten an advent@ werden an
  koenig@entwurfsforschung.de weitergeleitet (Entscheidung Reinhard 30.11.): Alias oder Weiterleitung im
  Microsoft-365-Postfach, denn die MX der Domain zeigen auf Microsoft.

## Texte

- Willkommensgruß, Spruchvorrat, Mailtexte: Stilfamilie `dada` aus `AutoPublish/stile/LEITFADEN.md` (Scheerbart,
  Morgenstern, Schwitters, Ball, Ringelnatz, Lear, Limerick), Themen Advent, Türen, Gartenatelier, Schnee, Bauteile.
  Warm, nie spöttisch über den Namen. KI-Hinweis und Autorenzeile auf der Seite.
- Vorname wird beim Einsetzen bereinigt (Länge ≤ 40, nur Buchstaben, Leerzeichen, Bindestrich, Apostroph; HTML immer
  escaped).

## Tests

- `node --test`: Spruchwahl (keine Wiederholung in 24 Tagen, fest je id, verschieden über ids), Zuteilung, Tageslogik.
- `php test_api.php` im Muster von `notizen/test_api.php`: Anmelden, Bestätigen, Abmelden, Begrenzungen, gleiche
  Spruchwahl wie JS (gemeinsame Testwerte).
- Live: Probemail an mail-tester.com (Ziel ≥ 9/10) und an eine echte Adresse, Seite mit `?advent=2026-12-24`.

## DNS (Befund 30.11.)

Nameserver der Domain: Cloudflare (aron/rodney.ns.cloudflare.com), nicht Host Europe AutoDNS. cPanel hat schon einen
DKIM-Schlüssel `default._domainkey` erzeugt (lokale Zone, nicht öffentlich) und gibt als SPF für den Webspace
`+ip4:92.205.169.52 include:prod.sxb1.secureserver.net include:secureserver.net` an. In Cloudflare eintragen:
SPF `v=spf1 include:spf.protection.outlook.com ip4:92.205.169.52 include:secureserver.net -all` (≤ 10 DNS-Abfragen
prüfen), TXT `default._domainkey` mit dem Schlüssel aus cPanel, `_dmarc` `v=DMARC1; p=none;`. Zwei Testmails ohne
diese Einträge kamen bei mail-tester.com nicht an.

Entwurf freigegeben von Reinhard am 30.11.2026.

## Dem Bauenden überlassen

Dateinamen, genaues Layout des Willkommensblocks, Mail-Gestaltung, ob `advent/` über `bauen.py` oder einen eigenen
Hochladeweg geht (nichts anderes auf dem Server überschreiben; andere Sitzungen laden parallel hoch).
