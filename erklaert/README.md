# Erklärseiten „einfach erklärt“ (lab/doku/erklaert/)

Regel (Reinhard König, 8.12.2026): **Jede Dokumentation auf lab/doku/ beginnt mit einer Erklärseite** in einfacher Sprache, mit vielen
Schaubildern, DE und EN. `lab/doku/#<id>` öffnet sie direkt (Kapitel `erklaert`, Einheit 1). Vorbild: „So funktioniert KREMLAS“
(`kremlas/werkzeuge/erklaert_bauen.py`; KREMLAS bringt das Kapitel in seiner eigenen Doku mit und steht deshalb nicht in diesem Ordner).

## Aufbau
- `_gemeinsam.py`: gemeinsamer Rahmen (CSS, Kopf, Fuß, Sprachumschalter, Einbettung als iframe, Helfer `L P T svg tafel bild karte lehre zahl abschnitt seite schreibe`).
- `<doku-id>/bauen.py` erzeugt `<doku-id>/index.html` und `<doku-id>/meta.json` (Titel, Kurztitel, Ziel, Titelbild des Kapitels).
- `vorschau.py`: Bildschirmfoto DE/EN (`py -3.14 erklaert/vorschau.py erklaert/<id>/index.html <ordner> [--breite 390] [--dunkel]`).

## Einbindung
- `doku_sammlung.erklaert_kapitel()` setzt beim Bau das Kapitel vorn in jede Dokumentation mit `meta.json` und `start: "erklaert-1"`;
  ohne Erklärseite meldet der Bau einen Hinweis.
- `doku_sammlung.erklaert_kopieren()` (aus `bauen.py` nach `sammle()`) kopiert die Seiten nach `site/lab/doku/erklaert/<id>/`.
- Live-Patch ohne vollen Bau: Seiten nach `lab/doku/erklaert/<id>/` hochladen, dann das Kapitel serverseitig in `lab/doku/index.html`
  und `en.html` einsetzen (nur eigene ids, dump()==Original prüfen, Sicherung, os.replace).

## Neue Dokumentation
Ordner `erklaert/<doku-id>/` anlegen, `bauen.py` nach dem Muster der vorhandenen schreiben (Fakten nur aus Dokumentation und METHODE.md,
Abschnitt „Was folgt daraus für die Planung?“, Quellen mit DOI), `py -3 bauen.py`, Vorschau prüfen.
