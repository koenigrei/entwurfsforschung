# CP-SAT-Dienst für KREMLAS (Versuch)

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026 · CC BY 4.0

Der Dienst rechnet zu einer Wohnungsaufgabe der Grundrissstudie eine exakte Anordnung mit OR-Tools CP-SAT. Der Browser sucht in der Zeit selbst weiter.

- **Hintergrund:** Planungsgrundlagen, `Grundrisse/testfeld/kandidaten/BERICHT_D4.md`.
- **Erwarteter Gewinn mit der App-Voreinstellung**, auf dem Entwicklungsteil: 88,9 % gültige Pläne mit 1 Kern, 94,8 % mit Dienst.
- **Seit 7.12.2026 rechnet der Dienst ohne LP-Relaxation** (`--param linearization_level:0`, ein Worker). Auf dem Prüfteil steigt KREMLAS mit Dienst damit von 93,6 auf 96,1 %, bei ≥ 11 Räumen von 79 auf 86 %. Auf dem Server war der Löser im Median fast doppelt so schnell (Planungsgrundlagen `Grundrisse/testfeld/kandidaten/BERICHT_E3e.md`). Mehr Worker helfen hier nicht, weil das Konto nur etwa einen Kern bekommt.
- **Seit 7.12.2026 abends rechnet er außerdem nach**, wenn das strenge Modell Unlösbarkeit beweist, mit 10 cm Überstand in die Streifen außerhalb des Umrisses (`--rueckfall ueberstand=0.1`, Runde E3f: Prüfteil 96,1 → 96,4 %). Die App bricht Rechnungen ab, deren Lösung sie nicht mehr braucht (`aktion=abbrechen`); vorher liefen sie bis zum Ende ihres Budgets weiter und belegten den Kern (Praxistest 7.12.2026).
- **Seit 8.12.2026 rechnet er im 10-cm-Raster** (`--raster 0.1 --rueckfall raster=0.05,ueberstand=0.1`: bei „unlösbar“ erst im 5-cm-Raster, dann mit Überstand nach). Runde E3h, verschränkt gemessen: Prüfteil +2,3 Prozentpunkte, Lösungszeit im Median 40 → 16 s; Stichprobe auf dem Server mit den 8 größten Prüfaufgaben: 3 → 7 gültig, Rechenzeit 14,8 → 8,0 min (Planungsgrundlagen `Grundrisse/testfeld/kandidaten/BERICHT_E3h.md`). Freigabe Reinhard 8.12.2026.
- **Seit 10.12.2026 nimmt er Umriss und Fassade an** (optionale Felder `umriss`, `fassade` und `fassade_m` 0–3 m → `cpsat.py --fassade`; je Raum `fassade`/`aussen`). Der Tab Sammlung von KREMLAS schickt mit dem Schalter „Bewohnbar“ das Programm h mit 0,9 m Fassade, bei ungelöst dieselbe Aufgabe ohne Fassade (Grundrissstudie B3c, Planungsgrundlagen `Grundrisse/testfeld/bewohnbar/BERICHT_B3c.md`). `cpsat.py` ab Commit aab59c82 rechnet nach einem `MemoryError` (große Mindestbreiten im 10-cm-Raster) im 5-cm-Raster weiter.
- **Seit 15.12.2026 auch Häuser:** Die Aufgabe trägt das OG in `og` (gleiches Format) und `kopplung` [EG-Gen, OG-Gen] für Treppe und Luftraum über dem Hof; `treppen` (Gen, Zugangskante, Laufhälfte, Maße des Vorbilds) legt ein Podest vor jede Treppe wie in KREMLAS. `cpsat.py` löst beide Geschosse in einem Modell, `status` liefert dazu `og_rechtecke`. Siza-Häuser lokal 18/18 gültig (0,5–62 s mit 8 Workern), Wohnungen unverändert (17 Messaufgaben, gleiche Ergebnisse). Quelle des Lösers ist jetzt das Repo `infau/lab-server/kremlas-cpsat` (die eingefrorene Fassung der Grundrissstudie bleibt unberührt); Host Europe hat dieselbe Datei, Sicherung `~/cpsat_dienst/*.vorher_2026-12-15`.
- **Längeres Budget beim Gerät (15.12.2026):** Holt der Lab-Server einen Auftrag, gilt eine Frist von 620 s statt 320 s; `geraet.py` rechnet 20 s je Raum, höchstens 600 s. Host Europe bleibt bei 10 s je Raum, höchstens 300 s.
- **Freigabe Reinhard 6.12.2026:** öffentlich zum Testen. Brauchen wir den Dienst nicht mehr, wird er **gelöscht**; sonst kommt er in einen geschützten Bereich.

## Rechengeräte (seit 12.12.2026, Testphase)

Ein Rechner mit mehr Kernen kann die Aufträge abholen und rechnen, zum Beispiel einer zuhause. Er nutzt nur ausgehendes HTTPS und meldet sich mit dem Kopf `X-Geraet-Schluessel` an (Aktionen `holen`, `puls`, `abgeben`). Lebt ein Gerät, wartet ein neuer Auftrag 4 s darauf, abgeholt zu werden. Holt ihn niemand, meldet das Gerät einen Fehler oder bleibt sein Puls 30 s aus, rechnet der Server ihn selbst. Bis zur Freigabe gehen nur Aufträge mit Testschlüssel an ein Gerät. `status` meldet zusätzlich `wo` (`wartet`, `geraet`, `server`).

- **Gerät:** `geraet/` (`geraet.py`, `einrichten_admin.ps1` für Windows, `ANLEITUNG.md` für die Claude-Sitzung am Gerät). Mit 4 Workern je Auftrag, wie Runde E3d.
- **Auf dem Server:** `~/cpsat_dienst/geraete` mit je Zeile `name sha256(schlüssel)`. Für alle freigeben: `touch ~/cpsat_dienst/GERAET_FUER_ALLE`. Nur Server: `touch ~/cpsat_dienst/GERAET_AUS`.
- **Test:** `geraet/test_geraet.py` (auf dem Server: `~/cpsat_dienst/venv/bin/python test_geraet.py <ordner mit api.php und geraet.py> <aufgaben.jsonl>`): 34 Prüfungen, darunter Rückfall, späte Lieferung, Abbruch und Notschalter.

## Wo was liegt

| Was | Wo |
|---|---|
| Schnittstelle | `dienst/cpsat/api.php` im Docroot von entwurfsforschung.de, mit `.htaccess` aus `htaccess_dienst`. Nicht über `bauen.py`, sondern von Hand hochgeladen. |
| Löser und Python | `~/cpsat_dienst/` im Home des Kontos, außerhalb des Web: `cpsat.py`, `venv/` (Python 3.11, ortools 9.15.6755; `cpsat.py` ab Commit 7d87b785 mit den Optionen `--param`, `--rueckfall` und `--raster`), `auftraege/`, `zaehler.json` |
| Test | `test_api.php` (auf dem Server: `/opt/alt/php85/usr/bin/php test_api.php <aufgabe.jsonl>`) |

## Schnittstelle

- `POST api.php?aktion=start` mit `Content-Type: application/json` und der Aufgabe im Format von `cpsat.py` → `202 {"id", "budget_s"}`
- `GET api.php?aktion=status&id=<id>` → `{"status": "laeuft" | "fertig" | "fehler", "ergebnis", "sekunden", "rechtecke"}`
- `GET` oder `POST api.php?aktion=abbrechen&id=<id>` → beendet die Prozessgruppe der Rechnung (Datei `pgid` im Auftragsordner) und gibt den Platz frei → `{"status": "abgebrochen"}`

## Grenzen

- 64 KB je Aufgabe, höchstens 24 Räume.
- 2 Rechnungen zugleich, sonst 503.
- 200 Starts je Absender und Stunde, sonst 429 (bis 16.12.2026: 20). Gespeichert wird nur ein Hash aus IP und Tagessalz.
- 320 s und 3 GB je Rechnung, niedrige Priorität.
- Aufträge werden nach 30 min gelöscht (bis 16.12.2026: 2 h); höchstens 300 gespeicherte Aufträge, sonst 503.

## Abschalten und löschen

- **Sofort abschalten:** `touch ~/cpsat_dienst/AUS`. Danach antwortet der Dienst auf jeden Start mit 503.
- **Löschen:** `rm -r ~/migrated_webspace/www/domains/entwurfsforschung/dienst/cpsat ~/cpsat_dienst`, dann diesen Ordner im Repo entfernen.
- **In den geschützten Bereich verlegen:** wie `intern/`, also Basic Auth über `.htaccess`. Die App muss dann Zugangsdaten mitschicken.
