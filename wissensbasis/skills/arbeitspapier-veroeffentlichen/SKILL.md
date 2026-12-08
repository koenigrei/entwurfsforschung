---
name: arbeitspapier-veroeffentlichen
description: Verwenden, wenn ein begutachtetes Arbeitspapier auf Zenodo erscheinen soll – DOI reservieren, Nummer der Reihe vergeben, PDF und HTML bauen, Code und Daten archivieren –, wenn eine neue Version eines veröffentlichten Papiers entsteht, oder wenn nach Nummer, Version oder Zitiervorschlag gefragt wird.
---

# Arbeitspapier: Veröffentlichen auf Zenodo

**Voraussetzung:** Der Autor hat das begutachtete Manuskript freigegeben (Skill `arbeitspapier-schreiben`). Regeln über alle Phasen: `arbeitspapier/README.md`.

Bei uns erscheinen alle Arbeitspapiere in **einer** Reihe mit fortlaufender Nummer `JJJJ-NN` (Jahr der Vergabe + laufende Nummer). Die Nummer gehört dem Papier, nicht der Version, und wird nie neu vergeben. Maßgeblich ist allein das Register: **ein** `register.json` je Reihe (Vorlage `arbeitspapier/werkzeuge/register.json`, Namen der Reihe eintragen; arbeiten mehrere Projekte an derselben Reihe, zeigen alle mit `--register` oder `NUMMER_REGISTER` auf dieselbe Datei), geändert nur über `nummer.py`. **Ohne eigene Reihe** (Entscheidung des Autors) entfallen Register und Nummer: Schritte 2 und 6 überspringen, im Kopf nur `version`, `doi`, `zitiervorschlag` ohne Reihe und Nummer. **Zenodo ist die Referenz:** Website und Erklärseite geben den veröffentlichten Stand wieder.

## Was eine Nummer bekommt

| Nummer | keine Nummer |
|---|---|
| Arbeitspapier / Preprint (Zenodo-Typ *Publication → Preprint*), auch wenn später eine Zeitschrift folgt | Code- und Datenarchive (*Software*, *Dataset*), Dokumentationen (*Report*), Konferenzbeiträge, Zeitschriftenartikel, Anträge |

## Ablauf

1. **Zenodo-Entwürfe anlegen und DOIs reservieren:** einer für das Papier (*Preprint*), einer für Code und Ergebnisse (*Software* oder *Dataset*, Lizenz passend zu den Daten, z. B. ODbL bei OpenStreetMap). Beide über *related identifiers* verknüpfen. Die Entwürfe legt der Agent über die Zenodo-API an (Rezept unten); veröffentlicht wird noch nichts. Ohne API-Schlüssel legt der Autor die Entwürfe in der Web-Oberfläche selbst an („Reserve DOI“) und gibt dem Agenten die Nummern.
2. **Nummer vergeben,** sobald die DOI reserviert ist, nie früher und nie von Hand gezählt:
   `python arbeitspapier/werkzeuge/nummer.py vergib --titel "<Titel. Untertitel>" --ort <papierordner> --doi 10.5281/zenodo.<N> --zenodo-id <N>`
   Jahr = Kalenderjahr am Tag der Vergabe.
3. **YAML-Kopf ergänzen:** in `artikel.vorlage.md` die auskommentierten Felder `reihe`, `nummer`, `doi`, `zitiervorschlag` einkommentieren und füllen, dazu `version: "1.0"` und `date`; nach dem Muster „Nachname, I. (Jahr). Titel. Untertitel (Reihe No. JJJJ-NN, Version 1.0). Zenodo. https://doi.org/…“.
4. **PDF und HTML in einem Lauf bauen:** erst `fuelle.py` (wie im Skill `arbeitspapier-schreiben`), dann `python arbeitspapier/werkzeuge/zenodo-vorlage/baue.py <papier>/artikel/artikel.md`. Das PDF ansehen (Titelblatt, Tabellen, Abbildungen, Literatur). Das HTML aus diesem Lauf wird später die Webfassung; wird es nachträglich neu gebaut, alle Zahlen gegen das veröffentlichte PDF abgleichen.
5. **Zenodo-Einträge füllen:** erster Satz der Beschreibung „<Reihe> No. JJJJ-NN.“, dann Abstract; Autor mit ORCID und Institution, Schlagwörter, Lizenz CC BY 4.0, Version. Code-Eintrag: Skripte mit Tests, Ergebnisdatei, Vorab-Festlegung mit Prüfsummendatei, `BERICHT.md`, `ABWEICHUNGEN.md`, README mit Lizenzen und Anleitung zum Nachrechnen. Rohdaten ohne Weitergabeerlaubnis nicht hochladen; die Skripte laden sie von der Quelle und prüfen die Prüfsummen. Lizenzierte Befragungsdaten nie. Vor dem Hochladen: aus dem Code-Paket in einem leeren Ordner nachrechnen.
   *Fertig, wenn* das Nachrechnen dieselben Ergebnisse liefert und die md5 der hochgeladenen Dateien zu den lokalen passt (Entwurf: `GET /api/deposit/depositions/<id>` → `files[].checksum`; nach dem Veröffentlichen öffentlich `https://zenodo.org/api/records/<id>`).
6. **Der Autor klickt „Publish“.** Danach das Register nachführen; die Sammel-DOI (*concept DOI*) aus dem veröffentlichten Eintrag lesen (API-Feld `conceptdoi`), nie ableiten:
   `python arbeitspapier/werkzeuge/nummer.py setze JJJJ-NN --status veröffentlicht --version 1.0 --concept-doi <Sammel-DOI> --datum <JJJJ-MM-TT>`
   *Fertig, wenn* `nummer.py liste` das Papier als veröffentlicht mit beiden DOIs zeigt.
7. **Community:** Hat die Reihe eine Zenodo-Community (bei uns https://zenodo.org/communities/infau), kommt jedes Papier der Reihe hinein, Code- und Datenarchive nicht. Im Entwurf oben die Community wählen oder nach dem Veröffentlichen „Submit to community“ (API siehe Rezept); die Aufnahme gilt für alle Versionen des Eintrags.
   *Fertig, wenn* `GET /api/records/<id>/communities` die Community zeigt. Weiter mit Skill `arbeitspapier-erklaeren`.

## Rezept: Zenodo-API

Legacy-Deposit-API von Zenodo, so von uns benutzt. Persönlicher Schlüssel (Zenodo → Applications → Personal access token, Rechte `deposit:write` und `deposit:actions`) in der Umgebungsvariable `ZENODO_TOKEN`, nie in Dateien oder Ausgaben; Kopfzeile `Authorization: Bearer $ZENODO_TOKEN`. Zum Üben dieselben Aufrufe gegen `https://sandbox.zenodo.org/api` (eigenes Konto und eigener Schlüssel).

| Schritt | Aufruf | Wichtig |
|---|---|---|
| Entwurf mit reservierter DOI | `POST /api/deposit/depositions` mit `{"metadata": {"upload_type": "publication", "publication_type": "preprint", "title": …, "creators": [{"name": "Nachname, Vorname", "affiliation": …, "orcid": …}], "description": …, "access_right": "open", "license": "cc-by-4.0", "prereserve_doi": true}}` | Antwort: `id` und `metadata.prereserve_doi.doi`; für Code `upload_type: "software"` |
| Metadaten ändern | `PUT /api/deposit/depositions/<id>` mit `{"metadata": {…}}` | immer alle Metadaten schicken; Verknüpfung: `"related_identifiers": [{"identifier": "10.5281/zenodo.<M>", "relation": "isSupplementedBy", "scheme": "doi"}]` (umgekehrt `isSupplementTo`) |
| Datei hochladen | `PUT <links.bucket>/<dateiname>` mit dem Dateiinhalt (`Content-Type: application/octet-stream`) | `links.bucket` aus `GET /api/deposit/depositions/<id>` |
| Datei ersetzen | `DELETE /api/deposit/depositions/<id>/files/<file_id>`, dann neu hochladen | – |
| Prüfen | `GET /api/deposit/depositions/<id>` | `files[].checksum` ist die md5 |
| Neue Version | `POST /api/deposit/depositions/<id>/actions/newversion` | Antwort `links.latest_draft` → neuer Entwurf; alte Dateien dort löschen, neue hochladen, Version und Datum setzen |
| In Community aufnehmen (veröffentlicht) | `POST /api/records/<id>/communities` mit `{"communities": [{"id": "<UUID der Community>"}]}`, dann `POST /api/requests/<request.id>/actions/accept` mit `{"payload": {"content": "…", "format": "html"}}` | UUID aus `GET /api/communities/<kürzel>`; annehmen darf nur ein Eigentümer oder Kurator der Community (sonst nimmt sie die Kuration an) |

„Publish“ (`actions/publish`) ruft der Agent nie auf; das klickt der Autor in der Web-Oberfläche, nachdem er den Entwurf angesehen hat.

## Versionen

| Fassung | Version |
|---|---|
| erste veröffentlichte Fassung | `1.0` |
| Korrektur ohne Änderung der Aussagen (Tippfehler, Literatur, Abbildung, Formulierung) | `1.1`, `1.2` … |
| inhaltliche Überarbeitung (neue Daten, anderes Ergebnis, Umbau nach Gutachten) | `2.0`, `3.0` … |

Jede neue Version auf Zenodo als *New version* desselben Eintrags (gleiche Sammel-DOI), nie als neuer Eintrag. Eine veröffentlichte Fassung wird nie geändert, nur durch eine neue Version ersetzt. Andere Papiere der Reihe mit Nummer und DOI zitieren: „(<Reihe> No. JJJJ-NN, https://doi.org/…)“.

## Häufige Fehler

- **Nummer aus dem Gedächtnis oder einem anderen Artikel übernommen** → doppelte Nummer; immer `nummer.py naechste` bzw. `vergib`.
- **Neue Version bekommt neue Nummer** → nur `version` ändert sich.
- **Nummer für das Code-Archiv** → es wird über *related identifiers* verknüpft.
- **Sammel-DOI aus der Versions-DOI geschätzt** → erst nach dem Veröffentlichen aus der API lesen.
