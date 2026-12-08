---
name: arbeitspapier-auswerten
description: Verwenden, wenn für ein freigegebenes Arbeitspapier Daten beschafft, Hypothesen vorab festgelegt (Präregistrierung), eingefroren oder ausgewertet werden, wenn Ergebnisdateien, Bericht oder Abweichungsprotokoll entstehen, oder wenn eine Rechnung von der Vorab-Festlegung abweicht.
---

# Arbeitspapier: Vorab-Festlegung und Auswertung

**Voraussetzung:** Das Konzept ist vom Autor freigegeben (Skill `arbeitspapier-konzept`). Regeln über alle Phasen: `arbeitspapier/README.md`.

Ziel: Jede Zahl im späteren Artikel lässt sich bis zu Rohdaten mit Prüfsumme, einer eingefrorenen Regel und einem getesteten Skript zurückverfolgen. Bestätigende Studien legen Hypothesen, Maße und Entscheidungsregeln fest, **bevor** Ziel- und Erklärgrößen zum ersten Mal gemeinsam gerechnet werden. Explorative Papiere überspringen die Schritte 2–3 und kennzeichnen alle Ergebnisse als explorativ.

## Ablauf

Gerüste für alle Dateien dieser Phase: `arbeitspapier/VORLAGEN_AUSWERTUNG.md`.

1. **Daten beschaffen und inventarisieren.** `DATENINVENTAR.md` (je Quelle: Herausgeber, Auflösung, Jahre, Lizenz, Zugang) und `daten/MANIFEST.md` (je Rohdatei: Abrufzeit, Größe, SHA-256, Lizenz). Rohdaten per Skript laden, nicht von Hand. Lizenzierte Befragungs- oder Expertendaten nur in ein privates Repositorium.
   *Fertig, wenn* jede Rohdatei mit Prüfsumme und Lizenz im Manifest steht.
2. **Vorab-Festlegung entwerfen.** `VORAB_Entwurf.md` mit nummerierten Entscheidungen und Gründen; daraus `VORAB_vorschau.md`, so wie sie eingefroren würde. Inhalt: Zweck und Verbindlichkeit; **was vorher bekannt war** (eigene Vorstudien, gesehene Auszählungen); Fälle, Einheiten, Zeitpunkte; Spezifikation je Test (Zielgröße, Erklärgröße, Kontrollen, Gewichte, Schätzer); Unsicherheit und Mehrfachtests; Lesart je Test und über alle Tests (Entscheidungsregel); Liste aller Tests mit Kennung; Gegenproben; vorab festgelegte Darstellung (Ampel, Karten, Kennzahl mit Lesehilfe); Trennschärfe, simuliert mit künstlicher Zielgröße; Datenstand. Skripte und Tests dazu schreiben, noch ohne echte Auswertung.
   *Fertig, wenn* nach der Rechnung kein Spielraum bliebe: jede Wahl ist getroffen oder als offene Entscheidung nummeriert.
3. **Prüfen, entscheiden, einfrieren.** Den Kritiker mit `arbeitspapier/auftrag_vorab_pruefung.md` beauftragen (Aufruf wie in `arbeitspapier/README.md`, Ausgabe `review_vorab/`); er rechnet nichts auf echten Daten. Befunde nachprüfen und einarbeiten, gegebenenfalls in mehreren Runden. Die offenen Entscheidungen trifft der Autor. Dann einfrieren: `VORAB.md` (verbindliche Sprache) und Übersetzung, SHA-256 in `VORAB.sha256`, mit OK des Autors veröffentlichen – auf der eigenen Website, bei OSF Registries (<https://osf.io/registries>), AsPredicted (<https://aspredicted.org>) oder als eigener Zenodo-Eintrag – und eine Website-Fassung zusätzlich im Internet Archive sichern (<https://web.archive.org/save>, Zeitpunkt notieren). Das Auswertungsskript prüft die Prüfsumme vor jeder Rechnung und bricht bei Abweichung ab (mit Test).
   *Fertig, wenn* die Prüfsumme veröffentlicht und archiviert ist und der Prüfsummen-Test grün ist.
4. **Auswerten.** Genau die eingefrorenen Tests rechnen, mit fester Saat; das Skript prüft auch die Rohdaten gegen das Manifest. Alle Zahlen gehen in eine Ergebnisdatei (`daten/ergebnisse/ergebnisse.json`, verschachteltes JSON mit sprechenden Schlüsseln, Form wie `arbeitspapier/artikel_geruest/ergebnisse.beispiel.json`), aus der später Artikel, Tabellen und Abbildungen gebaut werden. `BERICHT.md` fasst je Test zusammen: Wert, Unsicherheit, Urteil nach der Entscheidungsregel. Alles Weitere heißt „explorativ, nicht vorab festgelegt“.
   *Fertig, wenn* jeder Test der Liste berichtet ist, auch die ohne Zusammenhang und die nicht schätzbaren.
5. **Abweichungen protokollieren.** `ABWEICHUNGEN.md` mit drei Teilen: inhaltliche Abweichungen (mit Grund; „keine“ ist eine Antwort), Auslegungen nach dem Wortlaut, wo die Festlegung einen Schritt nicht ganz bestimmt (Nummer, Stelle, Auslegung, Wirkung; festgelegt vor dem Blick auf Ergebnisse), Korrekturen nach dem Einfrieren.
   *Fertig, wenn* jede Stelle, an der die Rechnung nicht wörtlich der Festlegung folgt, eine Zeile hat. Weiter mit Skill `arbeitspapier-schreiben`.

## Häufige Fehler

| Fehler | Richtig |
|---|---|
| Zusammenhang „nur mal kurz angesehen“, bevor eingefroren ist | vorher nur Gesamtsummen, Fallzahlen, Verteilungen einzelner Größen; alles Gesehene unter „was vorher bekannt war“ |
| Festlegung nach dem Einfrieren still angepasst | eingefroren heißt unverändert; Änderungen nur als Zeile in `ABWEICHUNGEN.md` |
| Zahlen aus der Konsole in den Text kopiert | nur aus der Ergebnisdatei, über das Bauskript |
| nicht gesicherter Befund als „kein Zusammenhang“ berichtet | „nicht gesichert“, mit Intervall; Äquivalenztest, wenn „kein großer Zusammenhang“ behauptet werden soll |
| Aussagen über Personen aus Daten über Gebiete | Aussagen über Gebiete; Zusammenhang statt Ursache |
