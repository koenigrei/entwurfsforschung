# Erklärseiten zu den Working Papers (Auftrag 7.12.2026)

Für neue Erklärseiten gilt die Vorlage `wissensbasis/arbeitspapier/auftrag_erklaerseite.md` (Skill publikation-website); dieser Auftrag bleibt als Vorbild.

Für jedes der vier InfAU Working Papers entsteht eine Erklärseite „Worum es geht“. Sie liegt auf
entwurfsforschung.de unter `publikationen/<id>/` und wird vor dem Artikel gelesen. Die Kachel auf
entwurfsforschung.de/publikationen/ öffnet diese Seite. Die Seite führt mit zwei Knöpfen zum
vollständigen Artikel (`artikel.html` im selben Ordner) und zur Zenodo-Veröffentlichung.

## Leser

Planer, Architektinnen, Kommunalpolitik und interessierte Forschende aus Nachbarfächern, keine Statistiker.
Ruhig, genau, verständlich. Fachwörter nur, wenn sie sofort erklärt werden. Keine Übertreibung: Die
Ergebnisse werden so vorsichtig formuliert wie im Artikel (zum Beispiel „nicht als abweichend erkennbar“
statt „normal“, „kein Zusammenhang erkennbar“ statt „kein Zusammenhang“).

## Vorbild für Stil und Aufbau

`C:/LocalOnlyData/GitHub/Planungsgrundlagen/_prozess/paper_afd_europa/erklaerung/index.html`
(Stand 6.12., vor den Ergebnissen). Übernommen werden die Gestaltung (CSS-Variablen, Farben, Geist,
Bänder, Karten, Schaubilder aus HTML/CSS, hell und dunkel) und die Art zu erklären. **Nicht übernommen**
werden „Mögliche Ergebnisse“, der Zeitplan („Wo die Arbeit steht“) und das Kästchen „Noch keine Ergebnisse“:
Jetzt liegen die tatsächlichen Ergebnisse vor.

## Aufbau jeder Seite

1. Kopf: Titel als Frage in klarem Deutsch, ein Satz Einordnung, Zeile „InfAU Working Paper Nr. … ·
   Version 1.0 · 7.12.2026“ und „Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic ·
   Bauhaus-Universität Weimar, Professur Informatik in der Architektur und Urbanistik“. Zwei Knöpfe,
   blau umrandet und nicht gefüllt: „Artikel lesen“ (`artikel.html`) und „Auf Zenodo: PDF, Daten,
   Zitieren ↗“ (`https://doi.org/<DOI>`).
2. Warum die Frage zählt (kurz, auch für die Planung).
3. Das Bild der Studie: ein Schaubild aus HTML/CSS oder Inline-SVG, das den Aufbau zeigt (wie im Vorbild
   die Vierfeldertafel bzw. Wirkungskette).
4. Was geprüft wurde: die vorab festgelegten Fragen bzw. Hypothesen in einfachen Worten.
5. **Was herauskam**: die tatsächlichen Ergebnisse mit den wichtigsten Zahlen. Jede Zahl muss wörtlich im
   Artikel stehen. Wenn es hilft, ein einfaches Schaubild der Ergebnisse (Balken, Punkte) aus genau diesen
   Zahlen.
6. Wie man das liest: was das Ergebnis heißt und was nicht.
7. Grenzen der Studie.
8. Daten und Methode in einem Satz je Quelle.
9. **Was folgt daraus für die Planung?** (Pflicht, Reinhard König 7.12.2026: immer am Ende, direkt vor dem Fuß):
   3–6 konkrete Erkenntnisse für Stadtplaner und Architektinnen. Jede stützt sich auf ein genanntes Ergebnis des Artikels.
   Einordnungen sind als „Lesart“ oder „Hinweis für die Praxis“ gekennzeichnet. Dazu gehört auch, was man daraus
   **nicht** schließen sollte. Keine parteipolitischen Empfehlungen.
10. Fuß: Zitiervorschlag (wörtlich aus dem YAML-Feld `zitiervorschlag` des Artikels) und Lizenz CC BY 4.0.

Eine Seite soll in etwa 3–5 Minuten lesbar sein. Kürzer ist besser als vollständig.

## Technik

- Eine einzige Datei `index.html`, UTF-8, ohne externe Abrufe. Die Schrift kommt über
  `<link rel="stylesheet" href="../../schrift/geist.css">` (Familien „Geist“ und „Geist Mono“). Kein Google Fonts.
- Hell/dunkel wie im Vorbild. Ganz oben in `<head>`:
  `<script>try{const t=localStorage.getItem("entwurfsforschung-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}</script>`
- **Zweisprachig.** Deutsch ist voreingestellt, Englisch gilt, wenn `localStorage["entwurfsforschung-sprache"] === "en"`.
  Jeder Text steht zweimal: Elemente mit `lang="de"` und `lang="en"`. Ein kleines Skript blendet die
  andere Sprache aus (`[lang]:not(html)` passend zu `document.documentElement.lang`). Dazu kommt ein
  Umschalter „DE | EN“ im Kopf, der den Schlüssel setzt. Die englische Fassung übersetzt selbst und
  natürlich, kein Maschinenstil; Fachbegriffe wie im englischen Artikel.
- Ganz oben fügt die Website später ein festes Band ein (Rücklink, Zenodo-Link, Höhe in `--efz-hoehe`,
  etwa 52 px). Deshalb kein eigenes Element mit `position: fixed` oder `sticky` bei `top:0`. Eine
  Sprungleiste darf `top: var(--efz-hoehe, 52px)` nutzen.
- Bilder: Ein bis zwei Abbildungen aus dem Ordner `bilder` des Artikels dürfen in den Zielordner kopiert
  und relativ eingebunden werden. Sie brauchen dann einen Alternativtext und eine Bildunterschrift, die
  sagt, dass die Abbildung aus dem Artikel stammt.
- Auf Mobilgeräten (390 px) einspaltig, nichts läuft über.
- Quellen sichtbar angeben: wichtigste Datenquellen und Literatur mit Autor, Jahr und Link/DOI, so wie sie
  im Artikel stehen.

## Grenzen

Schreibe nur in deinen Zielordner `C:/LocalOnlyData/GitHub/entwurfsforschung/publikationen_erklaerung/<id>/`.
Kein git, nichts hochladen, nichts löschen außerhalb des Zielordners. Erfinde keine Zahlen, Quellen oder
Ergebnisse. Steht etwas nicht im Artikel, lass es weg. Die Inhalte kommen aus dem Artikel selbst; das
Konzept dient nur zum Verständnis.

## Rückmeldung

1. Der Pfad der Datei.
2. Eine Liste **jeder Zahl** auf der Seite mit der Fundstelle im Artikel (Zeilennummer oder wörtlicher
   kurzer Ausschnitt).
3. Was du bewusst weggelassen hast.
4. Prüfe die Seite mit Playwright (Python, `py -3.14`, Chromium ist installiert) bei 1400 px und 390 px
   Breite, in DE und in EN (vor dem Laden `localStorage` setzen). Sieh dir die Aufnahmen an. Melde, ob etwas
   überläuft oder fehlt. Die Seite über `file://` öffnen; die Schrift fehlt dabei, das ist in Ordnung.
