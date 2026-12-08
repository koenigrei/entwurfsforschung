# Auftrag: Erklärseite „Worum es geht“ zu einem veröffentlichten Arbeitspapier

<!-- Vorlage aus der Wissensbasis des KI Lab (Skill arbeitspapier-erklaeren). {…} ersetzen, Kommentar löschen.
     Beispiele fertiger Seiten: https://entwurfsforschung.de/publikationen/ (Kachel anklicken). -->

## Ziel

Zum veröffentlichten Arbeitspapier `{PFAD}/artikel.md` entsteht eine Erklärseite, die man **vor** dem Artikel liest. Sie führt mit zwei Knöpfen zum vollständigen Artikel und zur Veröffentlichung auf Zenodo. Zielordner: `{ZIELORDNER}/index.html`.

## Leser

Planer, Architektinnen, Kommunalpolitik und interessierte Forschende aus Nachbarfächern, keine Statistiker. Ruhig, genau, verständlich. Fachwörter nur, wenn sie sofort erklärt werden. Ergebnisse so vorsichtig wie im Artikel („nicht als abweichend erkennbar“ statt „normal“, „kein Zusammenhang erkennbar“ statt „kein Zusammenhang“). Lesbar in 3–5 Minuten; kürzer ist besser als vollständig.

## Aufbau

1. **Kopf:** Titel als Frage in klarem Deutsch, ein Satz Einordnung, Zeile „{REIHE} Nr. {NUMMER} · Version {VERSION} · {DATUM}“ und die Autorenzeile mit KI-Kennzeichnung ({z. B. „Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic“}). Zwei Knöpfe, umrandet und nicht gefüllt: „Artikel lesen“ (`artikel.html`) und „Auf Zenodo: PDF, Daten, Zitieren ↗“ (`https://doi.org/{DOI}`).
2. **Warum die Frage zählt** (kurz, auch für die Planung).
3. **Das Bild der Studie:** ein Schaubild aus HTML/CSS oder Inline-SVG, das den Aufbau zeigt (Vierfeldertafel, Wirkungskette, Fälle auf einer Karte).
4. **Was geprüft wurde:** die vorab festgelegten Fragen bzw. Hypothesen in einfachen Worten.
5. **Was herauskam:** die tatsächlichen Ergebnisse mit den wichtigsten Zahlen. Jede Zahl steht wörtlich im Artikel. Wenn es hilft, ein einfaches Schaubild (Balken, Punkte, Ampel) aus genau diesen Zahlen.
6. **Wie man das liest:** was das Ergebnis heißt und was nicht.
7. **Grenzen** der Studie.
8. **Daten und Methode:** ein Satz je Quelle; wo Code und Daten liegen (bei lizenzierten Daten: privates Repositorium, Zugang auf Anfrage).
9. **Was folgt daraus für die Planung?** (Pflicht, immer am Ende, direkt vor dem Fuß, mit Eintrag in der Sprungleiste): 3–6 konkrete Erkenntnisse für Stadtplaner und Architektinnen. Jede stützt sich auf ein genanntes Ergebnis des Artikels. Einordnungen sind als „Lesart“ oder „Hinweis für die Praxis“ gekennzeichnet. Dazu gehört, was man daraus **nicht** schließen sollte. Keine parteipolitischen Empfehlungen.
10. **Fuß:** Zitiervorschlag (wörtlich aus dem YAML-Feld `zitiervorschlag` des Artikels) und Lizenz CC BY 4.0.

## Technik

- Eine einzige Datei `index.html`, UTF-8, ohne Abrufe von fremden Servern (Schriften lokal).
- Zweisprachig: jeder Text zweimal als Elemente mit `lang="de"` und `lang="en"`; ein kleines Skript blendet die andere Sprache aus; Umschalter „DE | EN“ im Kopf, Wahl in `localStorage` gespeichert. Die englische Fassung selbst und natürlich übersetzen, Fachbegriffe wie im englischen Artikel.
- Hell und dunkel, Wahl in `localStorage`, vor dem ersten Zeichnen gesetzt (Skript ganz oben im `<head>`).
- {Falls die Website ein festes Band oben einfügt: kein eigenes Element mit `position: fixed`/`sticky` bei `top: 0`; eine Sprungleiste nutzt `top: var(--band-hoehe, 52px)`.}
- Ein bis zwei Abbildungen aus dem Artikel dürfen in den Zielordner kopiert werden, mit Alternativtext und Bildunterschrift „aus dem Artikel“.
- Auf dem Handy (390 px) einspaltig, nichts läuft über.
- Quellen sichtbar: wichtigste Datenquellen und Literatur mit Autor, Jahr und DOI/Link, wie im Artikel.

## Grenzen

Schreibe nur in den Zielordner. Kein git, nichts hochladen, nichts außerhalb des Zielordners löschen. Erfinde keine Zahlen, Quellen oder Ergebnisse; steht etwas nicht im Artikel, lass es weg. Die Inhalte kommen aus dem Artikel; das Konzept dient nur dem Verständnis.

## Rückmeldung

1. Pfad der Datei.
2. Liste **jeder Zahl** auf der Seite mit Fundstelle im Artikel (Zeilennummer oder kurzer wörtlicher Ausschnitt).
3. Was bewusst weggelassen wurde.
4. Aufnahmen mit Playwright bei 1400 und 390 px, DE und EN, hell und dunkel (vor dem Laden `localStorage` setzen); ansehen und melden, ob etwas überläuft oder fehlt.
