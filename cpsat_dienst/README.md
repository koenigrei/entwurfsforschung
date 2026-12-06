# CP-SAT-Dienst für KREMLAS (Versuch)

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 6.12.2026 · CC BY 4.0

Der Dienst rechnet zu einer Wohnungsaufgabe der Grundrissstudie eine exakte Anordnung mit OR-Tools CP-SAT. Der Browser sucht in der Zeit selbst weiter.

- **Hintergrund:** Planungsgrundlagen, `Grundrisse/testfeld/kandidaten/BERICHT_D4.md`.
- **Erwarteter Gewinn mit der App-Voreinstellung**, auf dem Entwicklungsteil: 88,9 % gültige Pläne mit 1 Kern, 94,8 % mit Dienst.
- **Freigabe Reinhard 6.12.2026:** öffentlich zum Testen. Brauchen wir den Dienst nicht mehr, wird er **gelöscht**; sonst kommt er in einen geschützten Bereich.

## Wo was liegt

| Was | Wo |
|---|---|
| Schnittstelle | `dienst/cpsat/api.php` im Docroot von entwurfsforschung.de, mit `.htaccess` aus `htaccess_dienst`. Nicht über `bauen.py`, sondern von Hand hochgeladen. |
| Löser und Python | `~/cpsat_dienst/` im Home des Kontos, außerhalb des Web: `cpsat.py`, `venv/` (Python 3.11, ortools 9.15.6755), `auftraege/`, `zaehler.json` |
| Test | `test_api.php` (auf dem Server: `/opt/alt/php85/usr/bin/php test_api.php <aufgabe.jsonl>`) |

## Schnittstelle

- `POST api.php?aktion=start` mit `Content-Type: application/json` und der Aufgabe im Format von `cpsat.py` → `202 {"id", "budget_s"}`
- `GET api.php?aktion=status&id=<id>` → `{"status": "laeuft" | "fertig" | "fehler", "ergebnis", "sekunden", "rechtecke"}`

## Grenzen

- 64 KB je Aufgabe, höchstens 24 Räume.
- 2 Rechnungen zugleich, sonst 503.
- 20 Starts je Absender und Stunde, sonst 429. Gespeichert wird nur ein Hash aus IP und Tagessalz.
- 320 s und 3 GB je Rechnung, niedrige Priorität.
- Aufträge werden nach 2 h gelöscht; höchstens 300 gespeicherte Aufträge, sonst 503.

## Abschalten und löschen

- **Sofort abschalten:** `touch ~/cpsat_dienst/AUS`. Danach antwortet der Dienst auf jeden Start mit 503.
- **Löschen:** `rm -r ~/migrated_webspace/www/domains/entwurfsforschung/dienst/cpsat ~/cpsat_dienst`, dann diesen Ordner im Repo entfernen.
- **In den geschützten Bereich verlegen:** wie `intern/`, also Basic Auth über `.htaccess`. Die App muss dann Zugangsdaten mitschicken.
