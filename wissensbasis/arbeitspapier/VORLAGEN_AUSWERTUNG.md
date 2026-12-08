# Vorlagen für Phase 2: Daten, Vorab-Festlegung, Bericht, Abweichungen

<!-- Aus der Wissensbasis des KI Lab (Skill arbeitspapier-auswerten). Jeder Abschnitt unten wird eine eigene Datei im Ordner des
     Papiers; den Abschnittstitel als Dateinamen nehmen. {…} ersetzen. -->

## DATENINVENTAR.md

```markdown
# Dateninventar: {Arbeitstitel}

{Autorenzeile} · Stand {Datum}

| Nr. | Datensatz | Herausgeber | Einheit / Auflösung | Jahre | Lizenz | Zugang | Rolle (Ziel-, Erklär-, Kontrollgröße) | unabhängig erhoben von |
|---|---|---|---|---|---|---|---|---|
| D1 | {…} | {…} | {z. B. Gemeinde, 100-m-Raster} | {…} | {z. B. dl-de/by-2-0, CC BY 4.0} | {frei / Antrag / kostenpflichtig} | {…} | {welche Größen nicht aus diesem Datensatz geschätzt sind} |

Lücken und Brüche (Gebietsreformen, Zensuskorrekturen, geänderte Kategorien): {…}
Was nicht weitergegeben werden darf: {…}
```

## daten/MANIFEST.md

```markdown
# Manifest der Rohdaten

Erzeugt von `skripte/laden.py` am {Datum, Uhrzeit UTC}. Die Auswertung prüft jede Prüfsumme vor der Rechnung.

| Datei | Quelle (URL) | abgerufen (UTC) | Bytes | SHA-256 | Lizenz | im Code-Archiv weitergegeben |
|---|---|---|---|---|---|---|
| roh/{…} | {…} | {…} | {…} | {…} | {…} | ja / nein (wird vom Skript geladen) |
```

## VORAB.md (Vorab-Festlegung, wird eingefroren)

```markdown
# Vorab-Festlegung: {Frage}

{Autorenzeile} · {Datum des Einfrierens} · CC BY 4.0

## 1. Zweck und Verbindlichkeit
Was geprüft wird; dass genau die Tests in Abschnitt 8 gerechnet und alle berichtet werden; dass alles Weitere „explorativ, nicht
vorab festgelegt“ heißt; Ebene der Aussagen (z. B. Gebiete, nicht Personen; Zusammenhang, nicht Ursache); welche Sprachfassung
verbindlich ist.

## 2. Was vorher bekannt war
Eigene Vorstudien mit Ergebnis, gesehene Auszählungen und Verteilungen, Literatur. Was nicht angesehen wurde.

## 3. Fälle, Einheiten, Zeitpunkte
## 4. Zielgröße, Erklärgrößen, Kontrollen (je mit Quelle, Jahr, Formel)
## 5. Spezifikation je Hypothese (Modell, Gewichte, Mindestgrößen, Umgang mit fehlenden Werten)
## 6. Schätzung, Unsicherheit, Saat (z. B. Bootstrap mit B = 9.999, Saat {…})
## 7. Mehrfachtests und Lesart
Korrektur (z. B. Benjamini-Hochberg je Familie), Schwellen, Entscheidungsregel je Hypothese und über alle Hypothesen
(„gestützt“, „nicht gesichert“, „widerlegt“, „unbestimmt“), Äquivalenzgrenzen, falls „kein großer Zusammenhang“ behauptet werden soll.

## 8. Alle Tests
| Kennung | Hypothese | Fall | Zielgröße | Erklärgröße | Modell | Familie |
|---|---|---|---|---|---|---|

## 9. Gegenproben (berichtet, nicht in den Familien)
## 10. Vorab festgelegte Darstellung (Ampel je Hypothese, Karten, Streudiagramme, Kennzahl mit Lesehilfe)
## 11. Trennschärfe (Simulation mit künstlicher Zielgröße: welche Größe wäre mit welcher Wahrscheinlichkeit erkennbar?)
## 12. Datenstand (Manifest mit Prüfsumme)
```

Beim Einfrieren: `sha256sum VORAB.md VORAB.en.md > VORAB.sha256` (unter Windows z. B. `certutil -hashfile VORAB.md SHA256` oder Python `hashlib`).

## BERICHT.md

```markdown
# Bericht der Auswertung: {Frage}

{Autorenzeile} · {Datum} · Grundlage: VORAB.md (SHA-256 {…}), Ergebnisdatei daten/ergebnisse/ergebnisse.json

## Urteil je Hypothese
| Hypothese | Wert (Einheit) | Intervall | korrigierter p- oder q-Wert | Urteil nach Abschnitt 7 |
|---|---|---|---|---|

## Alle Tests (Tabelle aus der Ergebnisdatei)
## Gegenproben
## Explorativ, nicht vorab festgelegt
## Technische Hinweise (Laufzeit, Versionen, Saat, nicht schätzbare Tests mit Grund)
```

## ABWEICHUNGEN.md

```markdown
# Abweichungen von der Vorab-Festlegung, Auslegungen und Korrekturen nach dem Einfrieren

{Autorenzeile} · geführt seit {Datum des Einfrierens}

Die Vorab-Festlegung (VORAB.md, SHA-256 {…}) wurde am {Datum} eingefroren und nicht geändert. Das Auswertungsskript prüft die
Prüfsumme und die Rohdaten gegen das Manifest vor jeder Rechnung.

## Inhaltliche Abweichungen
{„Keine.“ oder je Abweichung: Stelle, was anders gerechnet wurde, Grund, Wirkung auf die Ergebnisse}

## Auslegungen nach dem Wortlaut (vor dem ersten Blick auf Ergebnisse festgelegt)
| Nr. | Stelle | Auslegung | Wirkung |
|---|---|---|---|
| A1 | {Abschnitt, Zitat} | {…} | {welche Tests} |

## Korrekturen nach dem Einfrieren
| Nr. | Datum | Fehler | Korrektur | Wirkung |
|---|---|---|---|---|
```
