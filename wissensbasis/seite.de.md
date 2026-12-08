## Worum es geht

Jedes Projekt im KI Lab hinterlässt mehr als eine App: den Quellcode mit Tests, eine Beschreibung der Methode, Erfahrungen, was trägt und was nicht, und die Abläufe, nach denen gearbeitet wurde. Zusammen ist das eine Wissensbasis. Ein Coding-Agent wie Claude Code liest sie in wenigen Minuten und knüpft dort an, statt bei null anzufangen: Er kennt die Vorbilder, die Prüfer, die Stolperfallen und die Regeln, die sich bewährt haben.

Diese Seite zeigt, wie man die Wissensbasis für ein neues Projekt verwendet. Das Paket oben enthält alle übergeordneten Dateien; die Quellcode-Pakete der einzelnen Projekte kommen bei Bedarf dazu.

## Was es gibt

| Baustein | Wo | Wofür |
|---|---|---|
| Apps | Kacheln im [KI Lab](../../) | ansehen, ausprobieren, Varianten erzeugen |
| Quellcode-Paket je App | in der App unter „Quellcode · Weiterentwickeln“, Übersicht unten | Code, Tests, `README.md`, `AGENTS.md`, meist auch `QUELLE.md` und `METHODE.md` |
| `METHODE.md` je Projekt | [Methoden](../methode/), im Paket unter `methoden/projekte/` | Frage, Vorbild und Quellen, Darstellung, Korpus, Generator, Prüfer, Handschrift, was trägt, Stolperfallen, Offenes |
| Methodenkatalog | im Paket `methoden/README.md` | Index aller Projekte, Vergleich, wie die Methoden Stil fassen, Wissen über alle Studien |
| Vorlage | im Paket `methoden/VORLAGE_METHODE.md` | Raster für die METHODE.md eines neuen Projekts |
| Skills | im Paket `.claude/skills/<name>/SKILL.md` | Abläufe, die der Agent lädt, bevor er eine Aufgabenart bearbeitet |
| Rezepte | im Paket `rezepte/` | wie aus alten Programmen und Grasshopper-Modulen Serien von Web-Apps wurden |
| Startdatei | im Paket `AGENTS.md` und `CLAUDE.md` | sagt dem Agenten, was er zuerst liest und welche Regeln gelten |
| Arbeitspapiere | im Paket `working-paper/` (englisch) und Skills `working-paper-*` | Ablauf vom Konzept bis zur Erklärseite, Vorlage eines Papier-Projekts, Aufträge für unabhängige Prüfer, Zenodo-Vorlage für PDF und HTML, Werkzeuge |

Ein **Skill** ist eine kurze Anleitung in einer Datei `SKILL.md`: oben Name und Beschreibung, wann sie gilt, darunter der Ablauf. Claude Code findet Skills im Ordner `.claude/skills/` des Projekts und lädt einen, sobald eine Aufgabe zu seiner Beschreibung passt. Andere Coding-Agenten wie Codex oder Gemini CLI lesen `AGENTS.md` und von dort aus die passende `SKILL.md` als Anleitung.

## Projekte und ihre Pakete

{{PROJEKTE}}

## Ein neues Projekt starten

1. **Paket laden:** [KI-Lab_Wissensbasis.zip](KI-Lab_Wissensbasis.zip) herunterladen und entpacken.
2. **Projektordner anlegen** und den Inhalt des Ordners `KI-Lab_Wissensbasis/` hineinlegen. Der Ordner `.claude/` ist versteckt und muss mit (im Windows-Explorer: Ansicht › Einblenden › Ausgeblendete Elemente).
3. **Vorbilder dazulegen** (nach Bedarf): das Quellcode-Paket der ein bis zwei nächstverwandten Projekte in einen Unterordner `vorbilder/<projekt>/` entpacken.
4. **Git einrichten** (`git init`), damit jeder Schritt nachvollziehbar und umkehrbar bleibt.
5. **Agent starten:** den Ordner in VS Code oder im Terminal öffnen und den Agenten dort starten, z. B. `claude` für Claude Code. Claude Code liest `CLAUDE.md`, die `AGENTS.md` einbindet; Codex und andere lesen `AGENTS.md` direkt.
6. **Mit einer Frage beginnen,** nicht mit einem Auftrag: Der Agent liest zuerst und berichtet, was er übernehmen würde.

## Beispiel: eine neue generative Studie

Angenommen, eine Studie soll Reihenhäuser im Stil einer Siedlung der 1920er-Jahre erzeugen. Die nächsten Projekte im Lab sind die Formgrammatiken Duarte/Siza und Palladio in der [Studie Formgrammatik](../formgrammatik/). So kann der Ablauf aussehen; jeder Prompt ist eine Etappe, danach wird das Ergebnis angesehen.

### 1 · Orientieren, nichts ändern

```
Lies AGENTS.md, methoden/README.md und PROJEKTE.md. Meine Frage: Lässt sich der Stil der Reihenhäuser der Siedlung <Name> als Generator fassen? Welche zwei bis drei Projekte des KI Lab sind am nächsten? Lies deren METHODE.md und fasse zusammen, was ich übernehmen kann und welche Stolperfallen ich vermeiden sollte. Ändere noch nichts.
```

### 2 · Plan nach dem Skill

```
Nutze den Skill generative-studie. Schreib einen Plan in PLAN.md: Frage, Vorbild und Quellen mit DOI, Korpus mit Auswahlregeln, Darstellung, Prüfer, Generator, App. Kennzeichne, was belegt und was Annahme ist. Warte auf mein OK.
```

### 3 · Korpus und Prüfer zuerst

```
Lade das Quellcode-Paket der Studie Formgrammatik (Link in PROJEKTE.md) nach vorbilder/formgrammatik/; Duarte/Siza liegt darin unter konzepte/2026-11-20_Experiment_Siza_Malagueira/. Leg unseren Korpus im selben Format an, das auch der Generator benutzen wird (Vorbild: korpus/katalog.json und prototyp/korpus.js im Paket). Schreib den Prüfer mit Tests: Kennzahlen der Originale und harte Regeln. Zeig mir die Kennzahlen der Originale als Tabelle.
```

### 4 · Generator mit Saat

```
Schreib den Generator nach dem Muster „Grammatik als Gene mit Saat und sichtbarer Ableitung“ aus der METHODE.md von Duarte/Siza: gleiche Saat, gleiches Haus. Schick 200 Saaten durch den Prüfer, berichte die Trefferquote und die drei größten Unterschiede zu den Originalen und behebe sie im Generator, nicht im Prüfer.
```

### 5 · App zum Ansehen

```
Baue eine App als eine HTML-Datei: Bilderwand vieler Varianten, Einzelansicht mit Ableitung, Deutsch und Englisch, dunkel und hell, Autorenzeile und Lizenz, keine Inhalte fremder Server. Prüfe sie im Browser bei 1440 und 390 px Breite und zeig mir Bildschirmfotos.
```

### 6 · Zurückführen

```
Nutze den Skill methode-dokumentieren: Schreib METHODE.md nach methoden/VORLAGE_METHODE.md, nur mit Fakten aus unseren Dateien und Zahlen mit Datum, und schlag eine Zeile für die Tabelle „Projekte“ in methoden/README.md vor.
```

Nach jeder Etappe: Ergebnisse selbst ansehen, Tests laufen lassen, Entscheidungen mit Datum festhalten (der Agent schreibt sie in `STAND.md`).

## An einer vorhandenen App weiterarbeiten

Für kleinere Vorhaben genügt das Quellcode-Paket einer App, etwa um den Generator der Palladio-Tabs der [Studie Formgrammatik](../formgrammatik/formgrammatik.html#tab:palladio) um eine Regel zu erweitern oder [Procedural Cities](../procedural-cities/) auf ein anderes Gelände anzuwenden. Paket entpacken, den Skill `lab-projekt-weiterentwickeln` aus der Wissensbasis nach `.claude/skills/` legen und so beginnen:

```
Lies README.md, AGENTS.md und METHODE.md. Erkläre mir den Aufbau, lass die Tests laufen und sag mir, welche Regeln nicht brechen dürfen. Ändere nichts.
```

## Arbeitspapiere: vom Konzept bis zur Erklärseite

Im KI Lab entstehen nicht nur Apps, sondern auch wissenschaftliche Arbeitspapiere, die InfAU Working Papers (siehe [Publikationen](../../publikationen/)). Jedes Papier ist bei uns ein eigenes GitLab-Projekt in der Untergruppe Lab Projects der Professur; wie es dort entsteht, beschreibt ein **Handbuch**. Es liegt als Kopie im Paket, im Ordner `working-paper/`, damit ein Coding-Agent den Weg mit einem anderen Thema nachgehen kann: Ablauf, Vorlage eines Papier-Projekts, fünf Skills für die Phasen, Aufträge für unabhängige Prüfer, die Vorlage, aus der PDF und Webfassung entstehen, und Werkzeuge. **Die Dateien sind englisch**, damit Kolleginnen und Kollegen aus anderen Ländern mitarbeiten können; Coding-Agenten lesen sie ohne Mühe, und Erklärseiten entstehen weiter zweisprachig.

**Einfach gesagt:** Zuerst wird aufgeschrieben, was das Papier zeigen will und wem es in der Planung nützt. Ein zweites KI-System prüft diesen Plan, bevor gerechnet wird. Wer eine Hypothese testet, legt vorher fest, was als Bestätigung gilt, und friert das nachprüfbar ein. Dann wird gerechnet und geschrieben. Zwei unabhängige Leser prüfen das Manuskript wie Gutachter und Editor einer Zeitschrift, jede Quelle einzeln. Erst danach erscheint das Papier mit DOI auf Zenodo. Auf der Website erklärt eine Seite in fünf Minuten, was herauskam und was daraus für die Planung folgt; sie wächst schon während der Arbeit mit (Stufe 1 „in Vorbereitung“, ohne Ergebnisse).

| Phase | Was passiert | Was der Hauptautor entscheidet |
|---|---|---|
| 1 Konzept | Plan mit Hauptbotschaft und Mehrwert für die Planung; Kritik durch ein zweites KI-System | gibt das überarbeitete Konzept frei |
| 2 Vorab-Festlegung und Auswertung | Hypothesen und Entscheidungsregeln festlegen, prüfen lassen, mit Prüfsumme einfrieren; dann genau das rechnen; Abweichungen protokollieren | trifft die offenen Entscheidungen vor dem Einfrieren |
| 3 Schreiben und Begutachten | Manuskript im Gerüst, für Planer verständlich; Gutachter und Editor prüfen, jede Referenz einzeln; Zusammenfassungen in einfacher Sprache | gibt zur Veröffentlichung frei |
| 4 Veröffentlichen | DOI reservieren, Nummer der Reihe, PDF und HTML aus einer Quelle, Code und Daten in eigenem Eintrag, Nachrechnen im leeren Ordner | klickt auf Zenodo „Publish“ |
| 5 Erklären | Erklärseite „Worum es geht“ mit dem Schluss „Was folgt daraus für die Planung?“, Zahlenprüfung | gibt den Upload frei |

Zu jeder Phase gibt es einen Skill, in dieser Reihenfolge: `working-paper-concept`, `working-paper-analysis`, `working-paper-writing`, `working-paper-publishing` und `working-paper-explaining`; dazu `lab-project-create` und `lab-project-continue` für das Anlegen eines Papier-Projekts und das Weiterarbeiten darin.

Was sich bewährt hat:

- **Eine Kernfrage durch alle Phasen:** Welchen Mehrwert erzeugt das Papier für Stadtplanung, Städtebau oder Architektur, auch bei einem Nullbefund?
- **Ein Mensch hat die Kontrolle:** Änderungen an Konzept, Artikel und Erklärseite übernimmt nur der Hauptautor; Mitwirkende und ihre Agenten schlagen sie als Merge Request vor.
- **Eine Hauptbotschaft,** im Titel erkennbar. Zwei Themen sind zwei Papiere.
- **Zahlen nur aus der Ergebnisdatei** der Rechnung, nie abgetippt; ein Fehler wird in der Rechnung behoben.
- **Unabhängige Prüfer** bekommen Material und Maßstab, nie das eigene Urteil des Agenten. Jeder Befund wird nachgeprüft und mit Grund übernommen oder verworfen.
- **Für Planer geschrieben:** Ergebnisse zuerst in Worten und Bildern (Ampel, Karte), Fachbegriffe sofort erklärt, so vorsichtig wie das Ergebnis.

Zum Einstieg liest der Agent `working-paper/README.md` und `working-paper/process/README.md`. Die Seiten `working-paper/process/SETTINGS.md`, `COLLABORATION.md`, `WEBSITE.md` und `ZENODO.md` beschreiben die Festlegungen der Professur (Reihe, GitLab, Zenodo-Community, Website); wer das Handbuch für die eigene Gruppe nutzt, passt sie an. Ein Chat-Assistent ohne Zugriff auf Dateien kann dem Ablauf ebenfalls folgen, wenn man ihm diesen Überblick und den Skill der aktuellen Phase als Text gibt; Rechnen, Bauen und Hochladen übernimmt dann der Mensch. So können die Prompts für die fünf Phasen lauten:

### Konzept

```
Lies working-paper/process/README.md und stell mir die Fragen aus „Clarify with the lead author before you start“. Leg ein Papier-Projekt nach working-paper/template/ an und nutze den Skill working-paper-concept. Aus meinen Notizen in recherche/ soll ein Arbeitspapier zur Frage <Frage> werden. Schreib concept/CONCEPT.md nach der Vorlage, mit Abschnitt 2 „Value for planning“, und bereite den Auftrag an den Kritiker vor. Rechne noch nichts.
```

### Vorab-Festlegung

```
Das Konzept ist freigegeben. Nutze den Skill working-paper-analysis: Lade die Daten per Skript mit Manifest und Prüfsummen, entwirf die Vorab-Festlegung (analysis/PREREG_draft.md) mit nummerierten offenen Entscheidungen und schreib die Skripte mit Tests. Werte noch nichts aus.
```

### Auswerten

```
Meine Entscheidungen stehen in analysis/PREREG_draft.md. Friere die Vorab-Festlegung ein, lass das Skript die Prüfsumme prüfen, rechne genau die festgelegten Tests und schreib analysis/REPORT.md und analysis/DEVIATIONS.md.
```

### Schreiben und prüfen

```
Nutze den Skill working-paper-writing: Schreib das Manuskript in article/article.template.md, verständlich für Planer, Zahlen nur aus analysis/data/results/results.json. Dann zwei unabhängige Begutachtungen (Gutachter und Editor); arbeite die Befunde ein und zeig mir, was du verworfen hast und warum.
```

### Veröffentlichen und erklären

```
Ich gebe das Manuskript frei. Nutze den Skill working-paper-publishing: Leg die Zenodo-Entwürfe an, vergib die Nummer, bau PDF, HTML und das Code-Paket und rechne es in einem leeren Ordner nach. Publish klicke ich selbst. Danach mit dem Skill working-paper-explaining die Erklärseite.
```

### Neu im Team: so liest sich ein Chatbot ein

Wer neu an der Professur ist, beginnt mit `working-paper/ONBOARDING.md` (im Paket; Mitglieder klonen das Handbuch aus GitLab): Zugänge (GitLab mit der Rolle Maintainer, Zugangsschlüssel, ORCID, Zenodo), Handbuch holen, Chatbot einlesen lassen, einmal probeweise ein Papier-Projekt anlegen, ohne dass etwas entsteht. Den Coding-Agenten im Ordner des Handbuchs (oder im Ordner `working-paper/` des entpackten Pakets) starten und ihm sagen:

```
Ich bin neu an der Professur und werde mit Lab Projects Arbeitspapiere schreiben. Lies in dieser Reihenfolge: README.md, ONBOARDING.md, AGENTS.md, process/README.md, process/COLLABORATION.md, process/SETTINGS.md, dann von jeder skills/*/SKILL.md Kopf und Ablauf. Ändere keine Datei. Erklär mir dann auf Deutsch auf höchstens einer Seite: 1. was ein Papier-Projekt ist und wer was entscheidet (Hauptautor, Mitwirkende, Reinhard König), 2. die fünf Phasen mit dem, was ich jeweils liefere und was der Hauptautor freigibt, 3. die Stufen 1–3 der Erklärseite und was wann online darf, 4. die drei Dinge, die ich nie tun darf, und warum, 5. welchen Befehl ich für ein neues Papier zuerst aufrufe und welchen Skill mein Agent in jeder Phase lädt. Stell mir danach drei Fragen, ob ich es verstanden habe, und korrigiere meine Antworten.
```

Ein Chat-Assistent ohne Zugriff auf Dateien bekommt denselben Text und dazu den Inhalt dieser Dateien aus dem Paket.

## Ergebnisse zurückführen

Eine Wissensbasis wächst nur, wenn neue Projekte ihr Wissen zurückgeben:

- **METHODE.md** im neuen Projekt nach der Vorlage, mit allen Abschnitten; „noch offen“ ist eine erlaubte Antwort.
- **Katalogzeile** für die Tabelle „Projekte“ in `methoden/README.md`; neue Erkenntnisse über alle Studien unter „Was über alle Studien trägt“.
- **Paket** des neuen Projekts mit `README.md`, `AGENTS.md`, `METHODE.md`, Tests und Lizenz, damit andere dort weiterarbeiten können.

Wer ein Projekt in das KI Lab einbringen möchte, schickt METHODE.md und Katalogzeile an die Professur InfAU der Bauhaus-Universität Weimar (Kontakt im [Impressum](../../impressum/)).

## Grenzen

- **Qualität prüfen:** Agenten irren mit derselben Sicherheit, mit der sie richtig liegen. Ergebnisse ansehen, Tests laufen lassen, Änderungen lesen. Ein Prüfer misst nur, was er misst; ein Blindurteil durch Menschen fehlt bisher in allen Studien.
- **Interne Prüfung ersetzt keine Begutachtung durch Fachleute:** Gutachten von KI-Systemen finden viele Fehler, aber nicht alle; Arbeitspapiere sind Preprints, keine begutachteten Artikel.
- **Zahlen veralten:** Die METHODE.md nennen Messwerte mit Datum. Vor dem Zitieren neu messen.
- **Quellen:** Fakten nur aus Dateien und belegten Quellen mit Autor, Jahr und DOI. Was der Agent ohne Beleg „weiß“, gehört nicht in eine METHODE.md.
- **Lizenzen:** Inhalte des KI Lab stehen unter CC BY 4.0 mit der Namensnennung „Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic“. Originale anderer haben eigene Lizenzen (in den Paketen unter `QUELLE.md` und `LICENSE.md`). Fremde Pläne bleiben lokal; lizenzierte Kennwerte wie die des BKI sind in keinem Paket.
- **Keine Zugangsdaten:** API-Schlüssel nur in Umgebungsvariablen, nie in Dateien, Prompts, Commits oder Paketen.
- **Keine personenbezogenen Daten:** keine Daten von Studierenden oder Dritten in Prompts und Repos.
- **Sprache:** Die Dateien des Pakets sind deutsch; Coding-Agenten lesen sie ohne Weiteres.
- **Rezepte:** Sie beschreiben die Arbeit im Repository der Website, dessen Werkzeuge nicht im Paket liegen; als Vorlage für eine neue App dient das `quellcode.zip` einer vorhandenen.

## Inhalt des Pakets

Stand {{STAND}}. Das Paket wird bei jedem Bau der Website aus den aktuellen Quellen zusammengestellt und auf private Angaben geprüft (Pfade mit Benutzernamen, E-Mail-Adressen, Zugangsschlüssel, Gedächtnisdateien). Die Dateien lassen sich auch einzeln ansehen; die Skills liegen dafür unter `skills/`, im Paket unter `.claude/skills/`.

{{DATEIEN}}

{{ANPASSUNGEN}}
