# Podcasts auf entwurfsforschung.de – Entwurf

Stand 12.12.2026, freigegeben von Reinhard König im Gespräch (Design „ok“, Videos und Infografiken mit aufnehmen).

## Absicht

Reinhard hat mit Google NotebookLM Gespräche über Bücher erzeugt (Audio, Video, Infografik). Sie sollen als eigene
Rubrik **Podcasts** auf entwurfsforschung.de hörbar sein – thematisch bunt (digitale Architektur, Liebe und Beziehung,
Bindung und Polyamorie), deshalb mit Themenübersicht. Vorbild im Aussehen: SoundCloud.

**Ziele:** alle freigegebenen Folgen auf einer Seite hören, nach Thema filtern, jede Folge verlinkbar, Quellen sichtbar,
KI-Herkunft klar gekennzeichnet, DE/EN-Oberfläche.
**Nicht-Ziele:** RSS-Feed/Podcast-Verzeichnisse, Kommentare, Zählung von Abrufen, Transkripte auf der Seite.
**Anti-Ziele:** private Inhalte öffentlich machen; Quell-PDFs oder Notebook-Links veröffentlichen; Audiodateien ins
öffentliche Git-Repo legen.

## Rahmen

- Quellordner `C:\Users\koeni\OneDrive\Hoerbar\Notebook_Gemini\<Notebook>\` (m4a, mp4, png).
  **`privat\` wird nie veröffentlicht** – das Bauskript schließt ihn aus und bricht ab, wenn ein Eintrag darauf zeigt.
- Fromm: nur die längere Folge („Liebe ist Handwerk kein Zufall“, 29:15).
- Quellen nur bibliografisch (Autor, Titel, Verlag, Jahr), nie Dateinamen (Polysecure-PDFs stammen aus Z-Library).
- Kennzeichnung je Folge: „KI-generiertes Gespräch (Google NotebookLM) über: …“ + Hinweis, dass KI Fehler macht
  (AI Act Art. 50, Regel Autorenschaft/KI-Kennzeichnung).
- Website-Regeln: einheitlicher Kopf (kopf.py/vorlage.html), Schrift Geist, dunkel mit Hell-Umschalter, DE + EN sofort,
  Rücklink, Bild-/Medien-URLs mit `?v=` (Cloudflare-Cache 4 h), Webspace-Grenze 250.000 Inodes (unkritisch).

## Ansätze

1. **Eigener Abschnitt in bauen.py + podcasts.json (gewählt).** Wie publikationen.json: Daten im Repo, Seite wird beim
   Bauen erzeugt, gleicher Kopf und Hell/Dunkel. Medien werden von einem eigenen Skript aus OneDrive vorbereitet
   (Wellenform, Webbilder) und separat hochgeladen; sie liegen nur in `site/` (gitignored) und auf dem Server.
2. Eigenständige statische App unter lab/ (wie Simulationen). Schneller gebaut, aber eigener Kopf und eigene
   Übersetzungslogik – widerspricht „einheitlicher Kopf“.
3. Einbetten von NotebookLM-Freigabelinks. Kein eigener Player, hängt an Google, Notebooks würden öffentlich – verworfen.

## Gestaltung (freigegeben)

```
 Lab · Archiv · Doku · Publikationen · Podcasts
 [Alle] [Digitale Architektur] [Liebe & Beziehung] [Bindung & Polyamorie]   Suche
 ▣ ▶ Titel der Folge                            DE · 29:15
     ▁▃▅▇▅▃▂▅▇█▆▄▂▁▃▅▇▅▃▂▁ (Wellenform, klickbar = springen)
     Thema · Datum · Quellen ▾ · Infografik · ↓
 ...
 ▌◀◀ ▶ ▶▶  Titel ───●──── 04:12 / 29:15  1× ▌   feste Leiste unten, spielt beim Filtern weiter
```

- Cover je Folge: aus Themenfarbe + Titel erzeugt (kein fremdes Bildmaterial).
- Video: Zeile wie eine Folge (Kennzeichen „Video“), Abspielen öffnet großen Player (Overlay); Audio-Leiste pausiert.
- Infografik: Vorschaubild an der Folge desselben Notebooks, Klick öffnet groß; Original-PNG verlinkt.
- Jede Folge hat Anker `podcasts/#<id>`; Aufruf mit Anker scrollt hin und markiert die Folge.
- Tempo 1× / 1,25× / 1,5× / 2×, Tastatur: Leertaste Start/Pause.
- Titel und Kurzbeschreibung DE/EN; Audiosprache als Kennzeichen (DE/EN).

## Daten

`podcasts.json` (Repo): `themen` (id, Name de/en, Farbe) und `folgen` mit id, typ (audio/video), notebook, datei
(relativ zum Quellordner), thema, sprache, datum (Erzeugung in NotebookLM), titel{de,en}, beschreibung{de,en},
quellen[{autor, titel, verlag, jahr}], infografiken[datei]. Dauer und Wellenform berechnet das Medienskript.

## Ablauf

1. Folgen mit faster-whisper (GPU) lokal abschreiben – nur als Arbeitsgrundlage für Titel, Beschreibung, Quellen
   (Jung: Notebook hat keine Quellen mehr) und Stichprobe „nichts wörtlich vorgelesen“. Transkripte bleiben lokal.
2. `podcasts_medien.py`: liest podcasts.json, kopiert Medien nach `site/podcasts/medien/` (Audio als m4a unverändert,
   Video mp4, Infografik als webp + png), berechnet Dauer und Wellenform (Spitzenwerte, JSON), bricht bei `privat` ab.
3. bauen.py: Abschnitt podcasts → `site/podcasts/index.html` (+ EN), Menüpunkt in vorlage.html, kopf.NAV, Übersetzungen.
4. Prüfen im Browser (Abspielen, Springen, Filter, Anker, Video, schmale Breite), dann Upload und Navigation der übrigen
   Live-Seiten per nav_patch wie bei Publikationen (Sicherung vorher).

## Dem Bauenden überlassen

Farben der Themen, genaue Cover-Gestaltung, Zahl der Wellenform-Balken, Anordnung auf Mobilgeräten.
