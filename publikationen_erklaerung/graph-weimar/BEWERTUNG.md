# publikationen/graph-weimar/bewertung/ (nicht aus bauen.py)

Die Vergleichs- und Bewertungsseite des Arbeitspapiers Graph (Weimar) liegt auf dem Server unter
`publikationen/graph-weimar/bewertung/` (index.html + daten/*.json, ~8,5 MB). Sie wird **nicht** von bauen.py erzeugt,
sondern direkt aus Planungsgrundlagen hochgeladen:

- Quelle: `Planungsgrundlagen/_prozess/recherche_space_syntax/arbeitspapier_graph/app/` (Daten: `skripte/app_export.py`,
  `skripte/app_teil_b_export.py`)
- Link im Band über `band_links` in publikationen.json und als Knopf in dieser Erklärseite.
- Beim Hochladen von `publikationen/` per tar bleibt der Ordner erhalten; nie mit `--delete` o. Ä. synchronisieren.

Erstmals hochgeladen 8.12.2026 (Claude, Auftrag Reinhard König).

Aktualisiert 16.12.2026 (Claude, Auftrag Reinhard König): Stufe 2 – Netze GN und GN 1 je Stück (daten/gn.json, gn_eins.json), Abschnitte „Netze und Kürzel“ und „Ergebnis Stufe 2“ (daten/stufe2.json aus artikel/results.json). Sicherung vorher: C:/LocalOnlyData/Sicherungen/entwurfsforschung/2026-12-16_bewertung_stufe2/vorher.tgz.

Aktualisiert 17.12.2026 (Claude, Auftrag Reinhard König): Abschnitt „Netzvergleich: rohes OpenStreetMap und Regelnetz GN“ zwischen Kopf und Karte, beim Öffnen sichtbar – der Bildatlas aus dem Anhang von WP 2026-05 (24 Gebiete, je Gebiet eine Zeile der Vektorgrafik), Dateien atlas/s2_atlas_<n>.svg und daten/atlas.json aus `skripte/app_atlas_export.py`. Sicherung vorher: C:/LocalOnlyData/Sicherungen/entwurfsforschung/2026-12-17_bewertung_netzvergleich/vorher.tgz.
