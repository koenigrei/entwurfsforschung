---
name: arbeitspapier-erklaeren
description: Verwenden, wenn ein veröffentlichtes Arbeitspapier auf einer Website erscheinen oder für Planer einfach erklärt werden soll – Erklärseite „Worum es geht“, HTML-Fassung des Artikels, Kachel in einer Publikationsübersicht, Ankündigung eines Papiers in Vorbereitung –, oder wenn eine neue Version dort nachgeführt wird.
---

# Arbeitspapier: Erklären und auf der Website zeigen

**Voraussetzung:** Das Papier ist auf Zenodo veröffentlicht (Skill `arbeitspapier-veroeffentlichen`). Regeln über alle Phasen: `arbeitspapier/README.md`. Vorbild: https://entwurfsforschung.de/publikationen/ (Kachel → Erklärseite → Artikel).

Bei uns hat jedes Papier drei Stufen auf der Website: eine **Kachel** in der Publikationsübersicht (Bild = obere Hälfte der ersten PDF-Seite, Titel in der Sprache der Ansicht, 1–2 Sätze Vorschau), die **Erklärseite** „Worum es geht“ (zweisprachig, 3–5 Minuten Lesezeit) und die **HTML-Fassung** des Artikels aus dem Bau des veröffentlichten PDF. Oben auf Erklärseite und Artikel setzt unser Website-Bau ein Band ein: Rücklink, Reihe, Nummer, Version und ein gut sichtbarer Knopf „Auf Zenodo: PDF, Daten, Zitieren ↗“. Ohne solchen Bau trägt die Erklärseite die Knöpfe selbst im Kopf (Auftrag Punkt 1).

**Ohne eigene Website** genügen die Schritte 1–3: `index.html` (Erklärseite) und `artikel.html` (aus dem Bau des PDF) in einen gemeinsamen Ordner auf einen statischen Webspace legen (Hochschule, GitHub/GitLab Pages) oder die Erklärseite zusätzlich dem Zenodo-Eintrag beilegen; die Schritte 4–5 entfallen.

## Ablauf

1. **Erklärseite beauftragen.** `arbeitspapier/auftrag_erklaerseite.md` füllen und einem Teilagenten geben (Artikelpfad, Ordner der Abbildungen, Zielordner, vorhandene Seiten als Stilvorbild). Pflicht ist der Schlussabschnitt **„Was folgt daraus für die Planung?“**: 3–6 Punkte, je auf ein Ergebnis gestützt, Einordnungen als „Lesart“ oder „Hinweis für die Praxis“ gekennzeichnet, mit dem, was man nicht folgern darf; keine Parteipolitik.
2. **Zahlen prüfen.** `python arbeitspapier/werkzeuge/zahlen_pruefen.py <index.html> <artikel.md> <literatur.bib>`. Übrig bleiben dürfen nur Datumsangaben und DOI-Bruchstücke; jede andere gemeldete Zahl im Artikel nachsehen und die Seite berichtigen. Zusätzlich die Zahlenliste des Teilagenten stichprobenartig an den Fundstellen prüfen.
   *Fertig, wenn* die Ausgabe nur noch Datums- und DOI-Teile enthält.
3. **Ansehen.** Playwright-Aufnahmen bei 1400 und 390 px, Deutsch und Englisch, hell und dunkel; selbst ansehen. In der Übersicht stehen Bilder und Titel jeder Reihe auf gleicher Höhe.
   *Fertig, wenn* in allen acht Aufnahmen nichts überläuft, fehlt oder in der falschen Sprache steht.
4. **Einbinden und bauen** (eigene Website). Eintrag in der Liste der Publikationen (Titel im Original, Kacheltitel je Sprache, Vorschau, Kategorie nur „Preprint“ oder „Artikel“, Datum, Versions-DOI, Nummer, Version, Pfad der HTML-Fassung), Kachelbild erzeugen (obere Hälfte der ersten PDF-Seite, z. B. mit PyMuPDF: Seite 1 mit 150 dpi rendern, obere Hälfte ausschneiden, als WebP speichern), Website bauen.
5. **Hochladen** (eigene Website) nur mit OK des Autors: vorher den Stand auf dem Server sichern, Dateien übertragen, danach live per Prüfsumme gegen den Bau vergleichen und die Seite im Browser ansehen.
   *Fertig, wenn* die live ausgelieferten Dateien dieselben Prüfsummen haben wie der Bau.

## Sonderfälle

- **Angekündigte Papiere** (Konzept freigegeben, noch keine DOI, etwa zur Diskussion mit Kollegen): Kachel mit Kennzeichnung „Arbeitspapier in Vorbereitung“, nur Erklärseite, kein Artikel, kein Zenodo-Knopf; Kachelbild = Deckblatt aus der Zenodo-Vorlage mit Version „in preparation · concept for discussion“. Bei Veröffentlichung Kennzeichnung entfernen, DOI, Nummer, Version und HTML-Fassung setzen. Die DOI kommt also später dazu: Eine Prüfung vor dem Hochladen meldet jeden veröffentlichten Eintrag ohne DOI, angekündigte nicht.
- **Neue Version:** DOI, Version, Datum, HTML-Fassung und Kachelbild ersetzen; die alte Versions-DOI auf der übrigen Website suchen und nur in Zitaten und Datenfeldern ersetzen. Links „alle Versionen“, historische Sätze und Zitate in anderen veröffentlichten Papieren bleiben.

## Inhaltlich

- Die Erklärseite gibt den veröffentlichten Stand wieder, nichts Neues; Zahlen nur aus dem Artikel.
- So vorsichtig wie der Artikel: „nicht als abweichend erkannt“ statt „normal“, Zusammenhang statt Ursache, ein Nullbefund ist kein Beweis.
- Sichtbare Quellen (Autoren, Jahr, DOI) und die KI-Kennzeichnung; Englisch selbst übersetzen, Fachbegriffe wie im englischen Artikel.
- Lizenzierte Rohdaten nie auf die Website; unter „Daten und Methode“ steht, wo sie liegen und wer Zugang hat.
