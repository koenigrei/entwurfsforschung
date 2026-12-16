# KREMLAS · Dichte Packung

KREMLAS ist ein evolutionäres Verfahren, das Grundrisse aus einem Raumprogramm erzeugt: Räume fester Fläche, geforderte Nachbarschaften und ein Umriss gehen hinein, angeordnete Räume mit Wänden und Türen kommen heraus. Entstanden ist es im DFG-Projekt KREMLAS (2009–2011) an der Bauhaus-Universität Weimar, aufbauend auf einer Idee von Tomor Elezkurtaj und Georg Franck. Seit November 2026 läuft es als Web-App im KI Lab von entwurfsforschung.de und wurde dabei stark weiterentwickelt. Diese Dokumentation erzählt, woher das Verfahren kommt, was wir geändert haben, wie es die Grundrisse von Palladios Villen und von Álvaro Sizas Häusern in der Malagueira nachgeneriert und welche Verbesserungen wir getestet haben, mit allen Messwerten.

**Die Kernaussagen auf einen Blick:**

1. **Herkunft.** Ausgangspunkt der ganzen Entwicklung ist die Arbeit von Elezkurtaj und Franck (2002). Im DFG-Projekt KREMLAS entstand daraus der Layoutsolver „Dichte Packung“: eine hybride Evolutionsstrategie mit Kollisionserkennung und virtuellen Federn, beschrieben im Buch von Donath, König und Petzold (2012).
2. **Treue Neuumsetzung.** Die Web-App folgt dem C#-Programm Regel für Regel. Zwei Programmfehler aus dem Original haben wir gefunden und behoben: Die Hälfte der Federn zog in die falsche Richtung, und Räume, die sich berührten, bekamen gar keinen Zug.
3. **Grundrisse, die funktionieren.** Mindestbreiten je Raum, eine Bewertung des fertigen Plans (Türen, Breiten, Flächen) und eine Suche über viele kurze Läufe machen aus der Packung brauchbare Grundrisse. Vorher war bei unseren Prüfregeln kein einziger Lauf gültig.
4. **Vorbilder nachgenerieren.** KREMLAS bekommt von einem Vorbild nur das Raumprogramm, die Türen und den Umriss und sucht die Anordnung selbst. Gemessen wird die Überdeckung jedes Raums mit dem Vorbild, gespiegelte Pläne gelten als gleich.
5. **Palladio fast vollständig, Siza zum größten Teil.** Sieben der acht Villen werden mit 99–100 % Ähnlichkeit wiedergefunden, Pisani mit 88 %. Die Erdgeschosse der Siza-Häuser gelingen einzeln meist vollständig, die Obergeschosse mit langen, verketteten Fluren deutlich seltener. Seit 25.11.2026 entstehen Erd- und Obergeschoss zusammen, mit Treppe und Hof übereinander; solche Häuser findet die Suche bisher selten.
6. **Fehler finden lohnt mehr als Tricks.** Die größten Sprünge kamen aus behobenen Fehlern: falsche Federrichtung, eine zu strenge Türregel für Siza, ein falscher Feldrahmen in der Überlappungsbewertung. Von zwölf Vorschlägen aus der Literatur brachte keiner im Mittel über alle Vorbilder einen messbaren Gewinn.
7. **Die Startsaat entscheidet viel.** Dieselbe Villa wird mit einer Suchreihe vollständig, mit einer anderen gar nicht gefunden. Verlässliche Aussagen brauchen deshalb Messungen über mehrere Suchreihen; seit 25.11.2026 gelten Voreinstellungen nur, wenn sie an zwei getrennten Saatgruppen gewinnen.
8. **Reale Grundrisse und weitere Ideen.** Von 100 realen Wohnungen findet KREMLAS für rund 60 einen gültigen Plan, jetzt auch mit beliebigem Umriss, schrägen Außenwänden und einem Maß dafür, ob die Wohnräume an der Fassade liegen. Ein Genpool aus der Sammlung, drei Kombinationen mit einer Formgrammatik und eine verschachtelte Packung (erst Raumgruppen, dann Räume) machen das Verfahren im Mittel nicht besser. Eine Zonierung mit der Erschließung zuerst löst aber Büro- und Schulprogramme in unter einer Sekunde, die verschachtelte Packung die kleinteiligen Siza-Erdgeschosse (26 statt 6 von 30 Läufen gültig).

## 1 Herkunft

### Ausgangspunkt: Elezkurtaj und Franck

Die Idee, Grundrisse durch dichtes Packen von Räumen zu erzeugen, geht auf Tomor Elezkurtaj und Georg Franck zurück: [Algorithmic Support of Creative Architectural Design](https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design), erschienen in *Umbau* 19 (2002), S. 129–137. Sie unterscheiden konkret definierbare, „handfeste“ Fragen eines Entwurfs, die sich einem Algorithmus übergeben lassen, von unscharfen, kontextabhängigen Fragen, die beim Menschen bleiben. Das Packen von Räumen fester Fläche unter Nachbarschaftsbedingungen ist eine solche handfeste Frage. Der Computer schlägt Anordnungen vor, die Entwerferin wählt und greift ein.

### Das DFG-Projekt KREMLAS

Im DFG-Projekt KREMLAS (2009–2011) wurden an der Bauhaus-Universität Weimar kreative evolutionäre Entwurfsmethoden für Layoutprobleme in Architektur und Städtebau untersucht. Die Ergebnisse stehen im Buch, herausgegeben von Dirk Donath, Reinhard König und Frank Petzold: *KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau* (Verlag der Bauhaus-Universität Weimar 2012). Kapitel 5 beschreibt die dichte Packung, Kapitel 9 den Grundriss-Generator mit den Raumprogrammen nach Flemming, Kapitel 12 die Türen. Zwei Videos aus dem Projekt zeigen das Verfahren in Bewegung: [Computational Floorplan Synthesis](https://vimeo.com/42206895) und [Packing mit Sichtfeldbewertung](https://vimeo.com/24671938).

Neben der dichten Packung entstanden im Projekt Unterteilungsverfahren mit K-d- und Slicing-Bäumen. Katja Knecht und Reinhard König haben beide Ansätze später verglichen: [Comparing two evolutionary algorithm based methods for layout generation: dense packing versus subdivision](https://doi.org/10.1017/S0890060414000237) (AI EDAM 2014).

### Das Originalprogramm

Das Programm „Einpassung“ ist in C# geschrieben (Windows Forms, Reinhard König, Computational Planning Group). Es liegt im öffentlichen Repository [cpg_all](https://bitbucket.org/koenigr/cpg_all) im Ordner `Source/Kremlas/`: die Evolutionsstrategie in `REvo`, das Individuum in `RChromosome`, die Federn in `RSpring`, die Kollisionserkennung in `Collision`. Die Klassen tragen Stände von 2010 und Februar 2011. Viele Teile des Buchs sind im Code vorbereitet, aber nicht aufgerufen: die Topologie-Läufe, die Raumprogramme, die Türen. Die Neuumsetzung hat sie wieder zusammengeführt.

## 2 Das Verfahren

### Räume als Rechtecke

Ein Individuum ist ein Grundriss aus n Rechtecken in einem Umgebungsrechteck, im Original 500 × 430 Pixel. Jedes Rechteck ist ein Raum mit fester Fläche. Frei sind seine Lage und sein Seitenverhältnis, mit einer Untergrenze für die kürzeste Seite. Gesucht ist eine Anordnung, in der sich die Räume nicht überlappen. Zu minimieren ist die Überlappung **Sg**: die Summe aller Schnittflächen der Räume plus der Flächen außerhalb des Umgebungsrechtecks.

### Hybride Evolutionsstrategie

Eine Evolutionsstrategie verbindet zwei Verfahren. Kinder entstehen durch Rekombination zweier Eltern (ein Abschnitt der Genliste wird getauscht, die Raumnummern bleiben erhalten) und durch Mutation: zufällige Verschiebung einzelner Räume, selten mit großen Sprüngen, Änderung der Proportion, Inversion der Genreihenfolge. Danach „entwickelt“ sich jedes Kind durch Kollisionserkennung. Überlappen sich zwei Räume, weichen beide um einen Teil des kürzesten Trennvektors aus (Abstoßen, Kraft β) und ändern ihre Proportion so, dass die Fläche bleibt (Kraft α). Die Kollision prüft das Separating Axis Theorem, im Original nach Laurent Cozic, hier für achsparallele Rechtecke eigenständig formuliert. Bei der (μ+λ)-Selektion konkurrieren Eltern und Kinder, bei (μ,λ) nur die Kinder.

### Federn für Nachbarschaften

Sollen zwei Räume benachbart sein, zieht eine virtuelle Feder sie zusammen. Ein zweites Kriterium **f2** summiert die Abstände geforderter Nachbarn samt fehlender Durchgangsbreite. Die Selektion wählt einen Teil der Eltern nach Sg, den anderen nach f2. Sobald die beste Lösung nach Sg auch f2 unter 1,5 · Räume erreicht, verschiebt sich die Aufteilung (Regeln 20 und 21 des Buchs, Schwellen aus dem Code). Das Original kennt zwei Topologien: alle Räume an einem zentralen Raum (Stern) und ein Gang mit drei Wohnungen zu je fünf Räumen.

{{ABB_VERFAHREN}}

## 3 Neuumsetzung als Web-App

### Treu zum Original

Die Web-App entstand im November 2026 im Rahmen der Frühen Simulationen, der Neuumsetzung der Programme der alten Website. Modell und Oberfläche sind getrennt: `modell.js` enthält die reine Logik ohne Bildschirm und lässt sich in Node prüfen, `app.js` die Bedienung im gemeinsamen Rahmen der Frühen Simulationen. Gerechnet wird mit fester Saat, gleiche Saat ergibt denselben Lauf. Das Original legte den Zufall bei jedem Raum mit der Uhrzeit neu an und hatte dadurch höchstens 1000 verschiedene Startindividuen. Die Fassungen *Einpassung* (Stand des Programms), *Kollision allein*, *Topologie: Stern* und *Topologie: Gang* bilden die Abläufe des Codes nach, jede Abweichung steht in `QUELLE.md`.

### Zwei Programmfehler und die Federrunden

Beim Prüfen fiel auf, dass sich die Räume kaum der Topologie entsprechend anzogen. Die Ursache waren zwei Fehler im Original. Erstens war der Zuschlag für fehlende Durchgangsbreite in `RSpring.AdditionalVector` immer positiv. Er schob einen Raum stets nach rechts unten, gleich wo der Nachbar lag, und zog so bei rund der Hälfte der Federn in die falsche Richtung. Zweitens prüfen `CalcSpringVector` und `AdditionalVector` nur echte Abstände. Liegen zwei Räume genau aneinander oder überlappen sie hauchdünn, der Normalfall nach jeder Kollisionsrunde, fällt der Fall durch alle Abfragen: Die Feder ist tot, obwohl die gemeinsame Wand für einen Durchgang zu kurz ist. Bei Saat 1 war das bei 20 von 96 offenen Nachbarschaften so.

Nach beiden Korrekturen kam ein neuer Regler dazu: Federn und Kollisionserkennung wechseln je Kind mehrmals ab (*Federrunden*, im Original zwei). Erst dann ziehen sich die Räume sichtbar zusammen.

| Fassung (16 Saaten) | vorher ganz gelöst | nachher ganz gelöst |
|---|---|---|
| Stern, 8 Räume, nach 100 Generationen | 4 | 12 |
| Stern, 8 Räume, nach 2000 Generationen | 10 | 16 |
| Gang, 16 Räume, nach 1000 Generationen | 3 | 12 |

### Der Grundriss-Generator

Die Fassungen *Grundriss* machen aus der Packung einen Grundriss-Generator, wie ihn das Buch beschreibt. Grundlage sind die Raumprogramme mit acht und zehn Räumen nach Flemming (Flur, Hof, Wohnen, Elternschlafzimmer, Zimmer, Küche, Bad, zusammen 86 m²), im Code in `REvo.GrowPolys` vorbereitet. Dazu kam ein angenommenes Programm mit sechs Räumen, die heutige Voreinstellung. Maßstab 50 Pixel = 1 m, Feld 10 × 8,6 m. Aus der besten Packung wird ein Plan abgeleitet: Jeder Raum wächst in die Restflächen, bis er auf einen anderen oder auf die Außenwand stößt. An gemeinsamen Wänden geforderter Nachbarn sitzt mittig eine Tür, wie im Buch. Voreingestellt ist eine angenommene Wohnung mit Eingang am Flur, die Sterntopologie des Buchs ist wählbar.

## 4 Grundrisse, die funktionieren

### Was als gültig zählt

Ein Plan zählt als gültig, wenn jede geforderte Nachbarschaft eine Tür hat, sich keine Räume überlappen und jeder Raum seine Mindestbreite und mindestens 95 % seiner Fläche erreicht. Mit dem Stand des Buchs war nach diesen Regeln kein Lauf gültig: Die kürzeste Seite durfte bis auf 0,4 · √Fläche sinken, das Wohnzimmer wurde dann 1,3 m breit. Eine geltende Norm mit Mindestbreiten je Raumart gibt es nicht. Für den Flur gilt DIN 18040-2 (barrierefreie Wohnungen, 1,20 m), die übrigen Werte sind ausgewiesene Annahmen nach üblichen Möblierungen: Wohnen 3,00 m, Eltern 2,80 m, Zimmer und Essen 2,40 m, Küche 1,80 m, Bad 1,60 m.

### Bewerten, was am Ende geprüft wird

Mindestbreiten allein halfen nicht, die steifen Räume verhakten sich. Den Ausschlag gab eine dritte Bewertung **f3**, die den abgeleiteten Plan selbst bewertet: fehlende Türen, zu schmale und zu kleine Räume, Überlappung. Wichtig war, Türen gleitend zu messen, als Abstand der Räume plus fehlende Länge der gemeinsamen Wand. So sieht die Selektion auch kleine Fortschritte. In der Selektion ersetzt f3 das Kriterium f2. Kleine Überlappungen bis 0,5 m teilt der Plan, die Wand rückt in ihre Mitte, und damit dabei jeder Raum seine Fläche behält, belegen die Räume 96 % des Feldes.

### Viele kurze Läufe

Treffer kamen in den Messungen fast immer früh oder gar nicht. Die Suche startet deshalb viele kurze Läufe mit neuen Saaten statt eines langen. Ein Lauf endet beim ersten gültigen Plan. Sonst wird am Ende nachgebessert: Einzelne Räume werden ein wenig verschoben oder in der Proportion geändert, und behalten wird, was f3 nicht verschlechtert (eine örtliche Suche, memetisch). Unter den Treffern wählt die Suche möglichst verschiedene aus (Maximin). Mit sechs Räumen sind drei Grundrisse meist in ein bis zwei Sekunden gefunden, mit acht Räumen in rund 20 Sekunden.

### L-förmige Räume

Je Raum lässt sich erlauben, dass er L-förmig wird. Er besteht dann aus zwei Rechtecken, Hauptteil und Schenkel, die eine innere Feder zusammenhält. Gültig ist ein L, wenn sich beide Teile auf mindestens der Mindestbreite berühren und an einem Ende bündig liegen, sonst entstünde ein T oder ein Z. Mit sechs Räumen und L-förmigem Flur und Wohnen findet die Suche drei Grundrisse in wenigen Sekunden, mit acht Räumen werden L-Räume deutlich seltener gültig.

## 5 Vorbilder nachgenerieren: das Vorgehen

### Die Frage

Kann die evolutionäre Methode von KREMLAS bekannte Grundrisse wiederfinden? Vorbilder sind die acht Villen der Konzeptstudie Palladio (Grammatik nach Stiny und Mitchell 1978, Raumaufteilungen nach Stiny und Gips 1978) und sechs Häuser der Konzeptstudie Duarte/Siza (eigene Rekonstruktion der Malagueira-Grammatik von Duarte 2005), je Erd- und Obergeschoss. KREMLAS bekommt vom Vorbild nur, was ein Raumprogramm enthält: Umriss, Räume mit Flächen und Formen, Türen als geforderte Nachbarschaften, bei Palladio die Spiegelachse, bei Siza die Lage von Treppe und Luftraum im Obergeschoss. Wo die übrigen Räume liegen, muss die dichte Packung selbst finden.

### Vom Vorbild zum Raumprogramm

Zwei kleine Werkzeuge übersetzen die Vorbilder, `vorbilder_palladio.cjs` und `vorbilder_siza.cjs`. Bei Palladio ist ein Raum die Fläche seiner Rasterzellen samt der Wände dazwischen, nach außen um eine halbe Wandstärke erweitert. So füllen die Räume das Innere lückenlos. Maße in Meter, ein Vicentiner Fuß zu 0,357 m. Zusammengesetzte Säle (Kreuz, T, I) werden zeilenweise in Rechtecke zerlegt, Loggien sind nach außen offen und dienen als Eingang. Bei Siza füllen die Räume das Grundstück von 8 × 12 m, die Höfe zählen als Räume, und Räume gleicher Funktion, die sich berühren, bilden einen Raum aus Teilen. Die Türbreite ist bei Siza 0,80 m wie in der Grammatik. Die Mindestbreite eines Raums ist 0,8 · seine kürzeste Seite im Vorbild, als Spielraum für Varianten. Vor jeder Messung prüfen wir, ob das Vorbild selbst unsere Regeln besteht. Sonst könnte die Rekonstruktion es nie als gültig finden.

### Neue Bausteine im Verfahren

- **Feld je Programm:** Umriss und Maßstab je Vorbild statt fest 500 × 430 Pixel.
- **Spiegelsymmetrie** (Palladio): Räume auf der Achse bleiben mittig, die übrigen bilden Paare, die nach jeder Entwicklung auf ihre gemittelte, gespiegelte Lage gebracht werden.
- **Raumtausch:** Zwei Räume ähnlicher Fläche tauschen ihre Plätze, Spiegelpaare immer beidseitig. Sonst bliebe die einmal gefundene Reihenfolge der Räume fast fest.
- **Starre Raumform:** Ein zusammengesetzter Saal behält Form und Maße des Vorbilds, frei ist nur seine Lage.
- **Feste Räume** (Siza): Treppe und Luftraum stehen an der Stelle des Vorbilds.
- **Nähe zum Vorbild:** ein Regler von 0 (freie Varianten mit demselben Programm) bis 1 (Rekonstruktion). Er nimmt die Abweichung vom Vorbild in f3 auf. Bei Nähe > 0 läuft jeder Lauf bis zum Ende, und der gültige Plan, der dem Vorbild am nächsten kommt, wird zum Schluss noch nachgebessert.

### Ähnlichkeit messen

Je Raum zählt die Überdeckung seiner Fläche im Plan mit der Fläche im Vorbild, als Schnitt durch Vereinigung, gemittelt über alle Räume. 100 % heißt deckungsgleich. Gespiegelte Grundrisse gelten als gleich: Verglichen wird mit dem Plan selbst und seinen Spiegelungen links/rechts, vorn/hinten und beiden, und es zählt die beste Lage. In der App steht das Vorbild unter dem erzeugten Grundriss im gleichen Maßstab und so gespiegelt, wie es am besten passt.

### Abstimmung je Vorbild

Welche Einstellungen am besten sind, hängt vom Vorbild ab. Für jedes Vorbild wurden 18 Einstellungen gemessen: starre Raumform an oder aus, zwei, fünf oder zehn Federrunden und eine Belegung von 94, 96 oder 98 %, je höchstens acht Läufe zu 400 Generationen. Die beste ist bei der Wahl des Vorbilds voreingestellt (`werkzeuge/abstimmen.cjs`, Ergebnis `werkzeuge/abstimmung.json`). Weil die Abstimmung auf einer Suchreihe beruht, sind die dort gemessenen Werte etwas optimistisch. Die Tabellen in den nächsten beiden Kapiteln mitteln deshalb über vier Suchreihen.

Am 25.11.2026 haben wir die Voreinstellungen nachgeprüft: starre Raumform an oder aus, Raumgruppe spiegeln und Wände verschieben, je vier Suchreihen, und jede Änderung zusätzlich an vier frischen Saaten. Übernommen wurde nur, was an beiden Saatgruppen gewinnt. Dabei zeigte sich, dass die Wahl der starren Raumform je Vorbild vorher vom Zufall der einen Suchreihe abhing (Einzelheiten im Kapitel „Versuche zur Verbesserung“).

## 6 Ergebnisse: Palladios Villen

### Messwerte

Je Villa vier Suchreihen mit den Startsaaten 1, 51, 101 und 151, je höchstens sechs Läufe zu 400 Generationen, abgestimmte Voreinstellungen. **Beste** ist die beste Ähnlichkeit über alle Reihen, **Mittel** der Durchschnitt der besten Ähnlichkeit je Reihe (eine Reihe ohne gültigen Plan zählt 0), **Reihen** die Zahl der Reihen mit gültigem Plan. Bei Nähe 0 sucht KREMLAS freie Varianten mit demselben Programm, und die Ähnlichkeit zeigt nur, wie weit sie vom Vorbild abweichen.

{{TAB_PALLADIO}}

### Vergleich: Vorbild, Rekonstruktion, Variante

Je Villa links das Vorbild, in der Mitte die ähnlichste Rekonstruktion (Nähe 1), rechts die ähnlichste freie Variante (Nähe 0), alle im gleichen Maßstab und in der Lage des Vorbilds. Grün: Räume, deren Überdeckung mit dem Vorbild mindestens 90 % beträgt, sonst hell. Die Prozentzahlen sind die Ähnlichkeiten.

{{BILDER_PALLADIO}}

### Warum Saraceno und Pisani schwer sind

Beide Vorbilder bestehen die eigenen Regeln. Schwer ist der Weg dorthin. Pisanis Saal ist ein I aus drei Rechtecken, das zwei Stanzen in seinen Einbuchtungen umschließt. Hängen die Teile nur an Federn, landen die Querbalken oft auf derselben Seite, oder sie können sich nicht um die Stanzen schließen, denn Kollision und Federn wirken nur paarweise. Erst die starre Raumform hält das I zusammen, von 48 auf 88 %. Saraceno hat extrem ungleiche Räume, 14 bis 186 m², und einen T-Saal. Vor der Korrektur des Feldrahmens (siehe „Fehler und Korrekturen“) fand die Suche mit der ersten Voreinstellung keinen gültigen Plan, seither bis 100 %.

## 7 Ergebnisse: Sizas Häuser in der Malagueira

### Messwerte

Wie bei Palladio: vier Suchreihen je Geschoss, abgestimmte Voreinstellungen. Stand 24.11.2026, die Geschosse noch einzeln erzeugt; zum Haus aus zwei Geschossen siehe unten.

{{TAB_SIZA}}

### Vergleich: Vorbild, Rekonstruktion, Variante

Wie bei Palladio: Vorbild, ähnlichste Rekonstruktion, ähnlichste Variante, gleicher Maßstab, Lage des Vorbilds, grün die Räume mit mindestens 90 % Überdeckung.

{{BILDER_SIZA}}

### Was die Obergeschosse schwer macht

Die Erdgeschosse gelingen meist vollständig, die Obergeschosse deutlich seltener. Dort liegen viele kleine Räume an schmalen Gängen, und der Flur besteht aus drei bis vier verketteten Rechtecken, die sich um die feste Treppe und den Luftraum legen müssen. In den Fehlschlägen ist der Flur fast immer zu klein oder überlappt, und die Türen zum Abstellraum oder zum Bad fehlen. Für das Obergeschoss von Duartes neuem Haus fand die Suche in keiner Reihe einen gültigen Plan.

### Haus aus zwei Geschossen (seit 25.11.2026)

Einzeln erzeugte Geschosse passen nicht zusammen: Treppe und Hof können im Obergeschoss woanders liegen als im Erdgeschoss. Seit dem 25.11.2026 entstehen beide zusammen. Die Treppe ist ein eigener Raum mit festen Maßen aus dem Vorbild; die gerade Treppe der Typen Ab, zwei Zimmer und Duartes neues Haus steht im Wohnraum und wird dafür aus ihm ausgeschnitten. Das Obergeschoss übernimmt Treppe und Hof aus dem Erdgeschoss als feste Räume: die Treppe an derselben Stelle, den Luftraum genau über dem Hof, Teil für Teil. Beide wachsen im Plan nicht, andere Räume weichen ihnen aus.

Gezeichnet wird die Treppe mit Stufen und Lauflinie, Punkt am Antritt, Pfeil am Austritt; die zweiläufige Treppe mit Wendepodest. Geprüft wird, ob Antritt und Austritt zugänglich sind: Vor dem Antritt im Erdgeschoss und vor dem Austritt im Obergeschoss muss ein Podest so breit wie der Lauf und so tief, wie der Lauf breit ist, mindestens 0,8 m (nach DIN 18065), ganz in einem Raum liegen, der die Treppe erschließt, und der Zugang muss dort offen sein. Bei der zweiläufigen Treppe zählt im Erdgeschoss der Antrittslauf, im Obergeschoss der Austrittslauf. Alle sechs Vorbilder erfüllen diese Regeln.

Zuerst arbeitete die Suche in zwei Schritten: erst ein gültiges Erdgeschoss, dann bis zu drei Läufe für ein passendes Obergeschoss mit Treppe und Hof aus genau diesem Erdgeschoss. Seit dem Abend des 25.11.2026 ist das Haus ein Individuum: Jedes Individuum trägt Erd- und Obergeschoss; bei jedem Kind übernimmt das Obergeschoss Treppe und Hof aus dem Plan genau seines Erdgeschosses, dann wird auch das Obergeschoss verändert. Bewertet und ausgewählt wird die Summe der Planbewertungen beider Geschosse, so setzen sich Erdgeschosse durch, zu denen ein Obergeschoss passt. Die getrennten Läufe für das Obergeschoss bleiben als Rückfall. Eine eigene Mutation legt die Treppe an ihren Zugang (im Obergeschoss rückt der Flur vor die feste Treppe), auch beim Nachbessern. Das Obergeschoss läuft mit seinen eigenen abgestimmten Einstellungen.

| Haus | Häuser in 2 × 24 Läufen: getrennt EG, dann OG | Haus als ein Individuum | Ähnlichkeit (Mittel EG und OG) |
|---|---|---|---|
| Typ Bb (Hof hinten) | 5 | 5 | 13–66 % |
| Haus mit fünf Zimmern | 1 | 5 | 39–53 % |
| Typ Ab (Hof vorn) | 0 | 3 | 13–36 % |
| Haus mit vier Zimmern | 0 | 0 | – |
| Duartes neues Haus | 0 | 0 | – |
| Haus mit zwei Zimmern | 0 | 0 | – |
| Summe | 6 | 13 | |

Gültige Erdgeschosse findet die Suche für alle Häuser; es scheitert meist das Obergeschoss, weil es mit der Lage von Treppe und Hof leben muss, die das Erdgeschoss gewählt hat. Das Haus als ein Individuum verdoppelt die Zahl der Häuser. Dass den Obergeschossen am Ende meist Fläche fehlt, liegt nicht an einem zu großen Hof: Eine anteilige Flächenforderung (die Räume teilen sich, was Treppe und Luftraum übrig lassen) brachte weniger Häuser (8 statt 13) und wurde verworfen.

### Häuser ohne Treffer: Treppe im Feld und Flächenausgleich (25.11.2026)

Für das Haus mit vier Zimmern, Duartes neues Haus und das Haus mit zwei Zimmern fand die Suche bis dahin kaum ein Haus. Die Fehlschläge zeigten zweierlei. Erstens ragte die starre Treppe oft ein paar Zentimeter über den Rand des Grundstücks; der Plan schnitt sie ab, und weil sie nicht wächst, fehlten ihr Fläche oder Lauflänge. Bei der geraden Treppe von 0,95 × 3,00 m reichen 16 cm, um unter 95 % zu fallen. Die Treppe bleibt jetzt schon im Chromosom ganz im Feld, nicht erst im Plan. Zweitens füllen die Raumprogramme das Grundstück genau: Die Flächen aller Räume ergeben 96 m², und jeder Raum braucht 95 % seiner Fläche. Wächst ein Raum über sein Maß, fehlt es dem Nachbarn. Der neue Flächenausgleich schiebt am fertigen Plan gezielt Wände: für jeden zu kleinen Raum jede seiner Wände, samt aller Wände auf derselben Linie, um genau so viel nach außen, wie ihm bis 97 % fehlt; bei zu schmalen Räumen die Wände quer zur kurzen Seite um die fehlende Breite. Übernommen wird je Runde der Zug, der die Planbewertung am meisten senkt. Der Ausgleich rechnet in Millisekunden und greift nur bei Häusern und nur, wenn allein Fläche oder Breite fehlen; Palladio und die dichte Packung bleiben, wie sie abgestimmt sind.

| Haus | Häuser in 4 × 24 Läufen: bisher | Treppe im Feld + Flächenausgleich | Ähnlichkeit (Mittel EG und OG) |
|---|---|---|---|
| Typ Bb (Hof hinten) | 9 | 11 | 16–89 % |
| Haus mit fünf Zimmern | 7 | 4 | 30–82 % |
| Typ Ab (Hof vorn) | 6 | 8 | 12–44 % |
| Haus mit vier Zimmern | 1 | 5 | 54–64 % |
| Duartes neues Haus | 0 | 1 | 50 % |
| Haus mit zwei Zimmern | 1 | 4 | 54–78 % |
| Summe | 24 | 33 | |

Gemessen mit vier Saatgruppen zu je 24 Läufen; die neue Fassung ist in beiden Hälften besser (17 statt 13 und 16 statt 11 Häuser). Jedes der sechs Häuser wird jetzt gefunden. Nur das Haus mit fünf Zimmern verliert. Der erste Versuch schob die Treppe nur im Plan ins Feld; das kostete Häuser (18 statt 24), weil die Evolution die Treppe weiter an den Rand drückte. Dabei fiel ein Fehler beim Schalter „Wände verschieben“ auf: Wandelte er den Plan in Rechtecke, vergaß er, an welchem Teil ein Raumteil hängt und ob er bündig sein muss. Vorgegebene Teile wie der Luftraum galten dann als L-Schenkel. Das ist behoben.

### Restflächen neben Treppe und Luftraum (25.11.2026)

Für das Haus mit fünf Zimmern haben wir untersucht, woran seine Läufe scheitern. Die Erdgeschosse gelingen oft. Das Obergeschoss scheitert dagegen fast immer, und zwar auch dann, wenn es allein über dem Vorbild-Erdgeschoss gesucht wird, also mit Treppe und Luftraum genau an der Stelle des Vorbilds: in 48 Läufen kein einziges Mal, immer an der Fläche. Zusammen belegten die Räume nur etwa 92,8 der 96 m². Die Lücke lag in jedem Plan an derselben Stelle: ein Streifen von 1,1 × 2,85 m rechts neben der zweiläufigen Treppe, im Vorbild ein Teil des Flurs. Treppe und Luftraum wachsen nicht, und ein Rechteck kann nur als Ganzes wachsen, nicht halb an der Treppe vorbei. Der Flur darunter reicht über Treppe und Streifen und stößt deshalb an die Treppe. Weil das Programm das Grundstück genau füllt, fehlen diese 3 m² am Ende irgendeinem Raum.

Die neue Regel schlägt bei der Ableitung des Plans einen solchen Streifen dem angrenzenden Raum zu. Voraussetzung ist, dass der Raum zwischen einer ganzen Seite eines festen Raums und dem nächsten Raum oder dem Grundstücksrand leer ist. Der Raum muss auf seiner Mindestbreite anliegen, und der Streifen muss mindestens so breit sein. Von mehreren solchen Räumen bekommt den Streifen der, dem am meisten Fläche fehlt. Die Gene bleiben, wie sie sind; der Streifen entsteht bei jeder Planableitung neu und zählt als Teil des Raums, wie ein L-Schenkel ohne bündigen Anschluss. Damit belegen die Räume 95,5 bis 96 m².

Die Regel hilft nicht jedem Haus. Gemessen haben wir sie in mehreren Fassungen: nur ganze Seiten, auch Teilstücke einer Seite, Streifen höchstens 1,2 m tief, dazu ein Ausgleich, der zu großen Räumen erlaubt, Fläche an ihre Nachbarn abzugeben. Typ Ab und das Haus mit fünf Zimmern gewinnen in jeder Fassung. Typ Bb verliert in jeder Fassung (5 bis 8 statt 11 Häuser). Dort sind die leeren Bereiche oft groß, bis 8 m², und gehören eigentlich anders verteilt. Bei den übrigen drei Häusern lässt sich zwischen den Fassungen nichts Sicheres unterscheiden. Deshalb ist die Regel ein Schalter je Fassung, „Restflächen neben Treppe und Luftraum zuschlagen“, wie „Raumgruppe spiegeln“ und „Wände verschieben“. Eingeschaltet ist er für Typ Ab und das Haus mit fünf Zimmern, in der einfachsten Fassung (nur ganze Seiten). Der Ausgleich mit Abgabe brachte nichts (11 statt 12 Häuser) und wurde wieder entfernt. Geblieben ist eine kleine Korrektur am Flächenausgleich: Er bewertet seine Züge jetzt ohne den Anteil der Nähe zum Vorbild. Sonst verwarf er einen Zug, der die Fläche richtig verteilt, sobald die Ähnlichkeit dabei ein wenig sank.

| Haus | Häuser in 4 × 24 Läufen: bisher | mit Restflächen-Schalter | Ähnlichkeit (Mittel EG und OG) |
|---|---|---|---|
| Typ Bb (Hof hinten) | 11 | 12 | 16–89 % |
| Typ Ab (Hof vorn) | 8 | 11 | 20–71 % |
| Haus mit fünf Zimmern | 4 | 8 | 17–61 % |
| Haus mit zwei Zimmern | 4 | 5 | 53–78 % |
| Haus mit vier Zimmern | 5 | 4 | 53–64 % |
| Duartes neues Haus | 1 | 1 | 50 % |
| Summe | 33 | 41 | |

Je Saatgruppe endet eine Suche nach drei Häusern; Typ Bb und Typ Ab liegen damit an der Obergrenze von 12. Über acht Saatgruppen (8 × 24 Läufe) findet die Suche für das Haus mit fünf Zimmern 12 statt 5 Häuser, bei gleicher Rechenzeit. Für Typ Bb, das Haus mit vier Zimmern und Duartes neues Haus ist der Schalter aus; ihre Unterschiede zu vorher liegen im Rauschen der Zufallsfolgen.

Seit dem 15.12.2026 lässt sich ein solches Haus auch im Tab Dichte Packung frei erzeugen (Fassung „Haus: 2 Geschosse mit Treppe“), und der Server-Löser rechnet Häuser mit; siehe Kapitel 10, Abschnitt „In der App: Möblierung und Haus mit Treppe“.

## 8 Fehler und Korrekturen

### Was am meisten gebracht hat

Die größten Sprünge kamen nicht aus neuen Verfahren, sondern aus gefundenen Fehlern. Deshalb hier die wichtigsten, mit ihrer Wirkung.

| Fehler | Wirkung | Korrektur |
|---|---|---|
| Federzuschlag immer positiv (Original) | rund die Hälfte der Federn zog falsch herum | Zuschlag zeigt zum Nachbarn |
| Federn tot bei Berührung (Original) | gerade die fast fertigen Nachbarn bekamen keinen Zug | kleinere Überdeckung gilt als Berührrichtung |
| Sortierung mit Untergrenze 1 (Original, `FitOverl`) | alle fast gültigen Pläne galten als gleich gut | f3 ohne Untergrenze sortiert |
| Türregel 0,9 + 0,2 m auch für Siza | sieben von zwölf Siza-Vorbildern waren selbst ungültig | Türbreite je Programm, Siza 0,80 m |
| Loggia als „L-Form“ gelesen (Übersetzer Palladio) | Villa Angarano ohne Eingang | Loggien als offener Eingang |
| Außentür als Raum gelesen (Übersetzer Siza) | Häuser ohne Eingang von der Straße | Außentüren erkannt |
| Feldrahmen in Sg fest 500 × 430 px | bei Siza wurde der hintere Streifen als „außerhalb“ bestraft | Rahmen folgt dem Feld je Programm |

### Prüfen, ob das Vorbild selbst gültig ist

Eine einfache Prüfung hat zwei der Fehler aufgedeckt: Jedes Vorbild wird selbst als Lösung in die Bewertung gegeben. Besteht es nicht, kann die Rekonstruktion es nie als gültig finden, und der Fehler liegt in den Regeln oder in der Übersetzung, nicht in der Suche. Seit den Korrekturen bestehen alle 20 Vorbilder.

## 9 Versuche zur Verbesserung

### Generische Formgene

Die starre Raumform übernimmt Form und Maße aus dem Vorbild. Für ein generisches Verfahren, mit dem sich viele verschiedene Grundrisse nachgenerieren lassen, ist das zu speziell. Wir haben deshalb parametrische Raumformen als Gene erprobt: Jeder Raum mit genug Fläche kann Rechteck, L, T, Kreuz/I oder U werden, beschrieben durch Seite, Armbreite, Flächenanteil und Aufteilung der Arme. Ein seltener Formwechsel und ein Drift der Parameter mischen Formen ein, die Selektion entscheidet. Auch ein Inselmodell haben wir versucht, je eine Teilpopulation pro Formtyp mit Austausch der Besten. Ergebnis: Beide finden gültige Pläne, rekonstruieren die zusammengesetzten Säle aber deutlich schlechter als die übernommene Form, das Inselmodell zudem fünfmal langsamer. Die Form muss gleichzeitig mit der Anordnung gefunden werden, und der Raum aus Formtyp und Parametern ist groß.

| Vorbild | Formgene | Formgene mit Inseln | übernommene Form |
|---|---|---|---|
| Malcontenta | 76 % | 76 % | 93–99 % |
| Saraceno | 63 % | 63 % | 92–100 % |
| Pisani | 49 % | 31 % | 77–88 % |

### Parallele Populationen für die Häuser (25.11.2026)

Ob ein Lauf ein Haus findet, hängt stark von der Saat ab. Naheliegend ist deshalb ein Inselmodell: mehrere Populationen laufen nebeneinander und tauschen ab und zu gute Individuen aus, gern auch mit verschiedenen Strategien. Wir haben vier Inseln mit je sechs Läufen untersucht (zusammen dieselben 24 Saaten wie bisher, zwei Saatgruppen je Haus). Alle 25 Generationen wandert der beste Elter jeder Insel in die nächste und ersetzt dort den schlechtesten (Ring). Gemischte Strategien heißt: eine Insel mit der Voreinstellung, eine mit umgedrehter starrer Raumform, eine mit umgedrehtem Schalter „Wände verschieben“, eine mit beidem umgedreht. Fast gleiche Häuser zählen auch über die Inseln hinweg nur einmal. Das Messskript liegt im Quellcode unter `werkzeuge/inseln.cjs`.

| Fassung | Häuser (Saatgruppe 1 + 101) |
|---|---|
| unabhängige Inseln (wie bisher) | 9 + 9 = 18 |
| Ring, gleiche Strategie | 7 + 6 = 13 |
| Ring, gemischte Strategien | 8 + 11 = 19 |
| gemischte Strategien ohne Austausch | 9 + 10 = 19 |

Der Austausch hilft nicht. Mit gleicher Strategie kostet er Häuser: Die Inseln laufen auf dieselben Grundrisse zu (24 Treffer, davon nur 13 verschiedene). Mit gemischten Strategien liegen beide Fassungen mit 19 Häusern im Rauschen der 18 ohne Mischung; auch hier waren viele Treffer der Ringfassung Doppel (30 Treffer, 19 verschiedene). Duartes neues Haus fand keine Fassung. Wir bleiben deshalb bei unabhängigen Läufen mit neuen Saaten. Das entspricht dem früheren Befund mit Formgenen für die Palladio-Villen (oben).

### Was die Literatur vorschlägt

Eine Recherche nach Verbesserungen für evolutionäre Grundrissgeneratoren ergab zwölf umsetzbare Vorschläge, darunter: Annahme schlechterer Zwischenstände und Raumtausch nach [Merrell, Schkufza und Koltun (2010)](https://www.cs.princeton.edu/courses/archive/spring11/cos598A/pdfs/Merrell10a.pdf) und [Burke und Bykov (2017)](https://doi.org/10.1016/j.ejor.2016.07.012); Raumgruppen spiegeln, Wände ausrichten und frische Individuen aus EPSAP von [Rodrigues, Gaspar und Gomes (2013)](https://doi.org/10.1016/j.cad.2013.01.001); erst die Topologie kraftbasiert auslegen, dann packen, nach [Guo und Li (2017)](https://doi.org/10.1016/j.foar.2016.11.003) und [Fruchterman und Reingold (1991)](https://doi.org/10.1002/spe.4380211102); Räume schrittweise in Teile aufspalten nach [Wu et al. (2018)](https://doi.org/10.1111/cgf.13380); eine graphentheoretische Vorprüfung nach [Pinki, Shekhawat und Lal (2025)](https://doi.org/10.1017/S0890060424000179); und Unterteilung statt Packung nach [Knecht und König (2014)](https://doi.org/10.1017/S0890060414000237), für Palladio auch als Unterteilungsgrammatik bei [Benrós, Duarte und Hanna (2012)](https://doi.org/10.1260/1478-0771.10.4.521). Einen Überblick gibt [Weber, Mueller und Reinhart (2022)](https://doi.org/10.1016/j.autcon.2022.104385).

### Getestet

Sieben der Vorschläge haben wir eingebaut, schaltbar, und an den schweren Fällen gemessen, zuletzt an allen 20 Vorbildern mit je vier Suchreihen.

| Vorschlag | Wirkung |
|---|---|
| Spätannahme in der Nachbesserung (Late Acceptance) | schadet deutlich, die Nachbesserung findet seltener zurück zu einem gültigen Plan |
| Topologie zuerst (kraftbasierte Startlage) | schadet |
| frische Zufallspläne je Generation | schadet |
| Wände ausrichten | neutral |
| feste Räume im Plan unantastbar | gemischt |
| Raumgruppe spiegeln (2 %) | Malcontenta von 25 auf 63 % im Mittel, andere verlieren |
| Wände am fertigen Plan verschieben | Siza Erdgeschoss Ab von 83 auf 90 %, sonst neutral |
| beide letzten zusammen, alle 20 Vorbilder | Mittel 75,6 → 75,9 %, Reihen mit Treffer 69 → 71 von 80: im Rauschen |
| schrittweise aufspalten (erst ein Rechteck je Raum, nach 100 bzw. 200 Generationen in Teile zerlegt), 10 Vorbilder | 58,0 bzw. 54,7 % gegen 62,5 % ohne: schadet, nur Pisani gewinnt |

### Schalter in der App, abgestimmt über zwei Saatgruppen

Raumgruppe spiegeln (als Rate) und Wände verschieben sind seit dem 25.11.2026 Regler der App, damit sich das Prinzip weiter nutzen lässt. Abgestimmt wurden sie je Vorbild über vier Suchreihen, zusammen mit der starren Raumform, und jede Wahl wurde an vier frischen Saaten gegengeprüft. Von sieben zunächst gewählten Schaltern hielten nur drei der Gegenprobe stand; viel stärker wirkte die Raumform:

| Vorbild | neu voreingestellt | Saaten 1–151 | Saaten 201–351 |
|---|---|---|---|
| Malcontenta | frei + Raumgruppe spiegeln | 25 → 74 % | 25 → 74 % |
| Siza Ab, EG | frei + Raumgruppe spiegeln | 83 → 94 % | 62 → 92 % |
| Siza Ab, OG | starr + Raumgruppe spiegeln | 68 → 73 % | 69 → 71 % |
| Siza vier Zimmer, OG | frei | 22 → 48 % | 23 → 57 % |
| Siza Bb, OG | frei | 70 → 63 %, Reihen mit Treffer 3 → 4 | 46 → 68 %, 2 → 4 |
| Siza Duartes Haus, OG | frei | 0 → 17 % | 0 → 12 % |

Wände verschieben ist nirgends voreingestellt.

### Packung und Unterteilung kombinieren

Lässt sich die Unterteilung nach Knecht und König (2014) mit der dichten Packung verbinden, ohne das Verfahren auf einen Fall zuzuschneiden? Ja, am besten in Schritten statt in einem gemeinsamen Chromosom. Die Packung findet Nachbarschaften und grobe Lage. Der daraus abgeleitete Plan ist bereits eine Unterteilung, denn jede Wand trennt zwei Räume. Eine zweite Suche verschiebt dann nur noch Wände, so dass der Plan immer lückenlos bleibt; der Schalter „Wände verschieben“ ist genau dieser erste Baustein. Das bleibt generisch, weil der Übergang von der Packung zum Wandnetz für jedes Programm automatisch geht. Ein gemeinsames Chromosom aus Schnittbaum und Packung wäre möglich, verdoppelt aber den Suchraum, und Federn und Kollision greifen auf einem Schnittbaum nicht. Dieselbe Frage stellt sich beim Haus aus zwei Geschossen (Kapitel zu Siza): Die Kopplung in Schritten funktioniert, die gemeinsame Bewertung beider Geschosse in einem Individuum findet doppelt so viele Häuser.

### Was wir daraus schließen

Keiner der günstigen Vorschläge macht das Verfahren im Mittel besser, einzelne Vorbilder gewinnen, andere verlieren ebenso deutlich. Den größten Einfluss hat die Startsaat: Malcontenta erreicht mit der einen Suchreihe 99 %, mit der anderen keinen Treffer. Online bleibt deshalb der beste gemessene Stand mit übernommener Form und abgestimmten Voreinstellungen. Lohnende nächste Schritte sind die größeren Vorschläge: Räume schrittweise aufspalten als generischer Ersatz für die übernommene Form, Unterteilung als zweite Darstellung, die Graph-Vorprüfung, um geometrisch unmögliche Programme früh zu erkennen, und eine Abstimmung über mehrere Suchreihen, damit die Voreinstellungen robust werden. Die Abstimmung über zwei Saatgruppen ist inzwischen umgesetzt (siehe oben), das schrittweise Aufspalten getestet und verworfen.

## 10 Reale Grundrisse und weitere Ideen

### Die Frage

Palladio und Siza sind Vorbilder aus Formgrammatiken mit wenigen, regelmäßigen Räumen. Wie schlägt sich KREMLAS bei realen Wohnungen, und welche Ideen machen das Verfahren besser? Als Ausgangslage haben wir 100 möglichst verschiedene Wohnungen aus der [Grundrisssammlung](https://entwurfsforschung.de/lab/zweispaenner/sammlung.html) untersucht (Swiss Dwellings, [Standfest et al. 2022](https://doi.org/10.5281/zenodo.7788422), CC BY 4.0). Die Wohnungen sind gerade gedreht und werden wie die Vorbilder als Raumprogramm übergeben: Räume mit Flächen und Mindestbreiten, Türen als geforderte Nachbarschaften, Umriss. Daran haben wir in sechs Versuchen Erweiterungen gemessen, je 150 s pro Wohnung. Eine Vorgabe galt für alle: Das Verfahren soll allgemein bleiben und später auch Büros, Schulen, Werkstätten oder Kliniken planen können. Das Modell kennt deshalb keine Raumnamen wie „Bad“ oder „Wohnen“, nur Eigenschaften im Programm, etwa „braucht Fassade“, „Außenraum“, „Erschließung“ oder „fest“. Alle neuen Optionen sind standardmäßig aus, die Fassungen der App rechnen bei gleicher Saat genau wie vorher. Den vollständigen Bericht mit allen Tabellen enthält `Grundrisse/sammlung/kremlas_test/BERICHT.md` im Repo Planungsgrundlagen.

### Erster Lauf: unverändertes KREMLAS

KREMLAS fand ohne jede Änderung für 60 der 100 Wohnungen einen gültigen Plan und erfüllte über alle Wohnungen 93 % der geforderten Türen. 18 Nachbauten kamen dem Original sehr nah (mittlere Überdeckung der Räume ab 0,7), fast alle mit höchstens neun Räumen. Ab etwa zehn Räumen wird es schwer: Gültig sind noch 45 % (10–12 Räume) bzw. 29 % (ab 13 Räumen), und die gültigen Pläne sind eher andere Lösungen desselben Programms als Nachbauten. Die Fehlschläge hingen oft am Flur, der alle Räume erschließt, an Umrissen, die kein Rechteck sind, und an knappen Fehlbeträgen bei Fläche oder Breite.

### Zweiter Lauf: Umriss als Vieleck und Funktionsmaß

Daraus sind sechs Erweiterungen entstanden: ein Feld als beliebiges Vieleck mit Fassaden- und Innenkanten, auch mit schrägen Außenwänden (Räume werden an der schrägen Kante beschnitten); ein Vorraum vor der Wohnungstür als Eingang; eine Wandstärke im Modell; Flure als Ketten aus bis zu acht Teilen; ein Flächenausgleich bei knappen Fehlern; die Ähnlichkeit auch um 90° gedreht. Dazu kommt ein **Funktionsmaß**: Jeder Raum mit der Eigenschaft „braucht Fassade“ muss mindestens 1,1 m an einer Fassade oder an einem Außenraum liegen. Welche Räume das sind, bestimmt das Programm. Bei Wohnungen sind es die Wohn- und Schlafräume; Bad, WC, Küche, Abstellraum und Flur dürfen innen liegen. Das Maß wird immer gemessen und kann zusätzlich Kriterium der Suche sein.

| | erster Lauf | zweiter Lauf | zweiter Lauf mit Funktionskriterium |
|---|---|---|---|
| gültig (von 100) | 60 | 58 | 51 |
| Ähnlichkeit der gültigen Pläne | 0,54 | 0,58 | 0,59 |
| Pläne mit allen Wohnräumen an der Fassade | – | 62 % | 81 % |
| schräge Außenwände, gültig (von 17) | nicht möglich | 10 | 9 |

Die Wohnungen sind mit Umriss und Wänden nicht schwerer zu lösen als vorher, aber ähnlicher. Wohnungen mit schrägen Außenwänden, die der erste Lauf gar nicht aufnehmen konnte, sind jetzt nachbaubar. Mit Funktionskriterium hat jeder gültige Plan alle Wohnräume an der Fassade; das kostet sieben gültige Pläne. Zum Vergleich: Auch die Originale erfüllen das Maß nur zu 75 %, etwa wenn ein Zimmer über einen Wintergarten belichtet ist.

### Genpool: die Sammlung als Startpopulation

Die naheliegende Idee: Alle Grundrisse der Sammlung als Gene speichern und für eine neue Aufgabe die ähnlichsten als Startpopulation nehmen, gemischt mit zufälligen (Fallinjektion nach [Louis und McDonnell 2004](https://doi.org/10.1109/TEVC.2004.823466)). Wir haben 7.890 Wohnungen in KREMLAS-Programme samt Lagen übersetzt, zu jedem Testprogramm die ähnlichsten Fälle gesucht (über Raumzahl, Flächen, Eigenschaften, Graph und Feld, ohne Raumnamen und ohne die Wohnung selbst und ihre Doppel), sie auf das neue Feld eingepasst und 30 % der Startpopulation damit geimpft.

| | gültig (von 100) | erster Treffer (Median) | Ähnlichkeit |
|---|---|---|---|
| zufällig | 59 | 12 s | 0,48 |
| geimpft mit 1 / 3 / 5 Fällen | 62 / 54 / 63 | 15 / 8 / 12 s | 0,48 / 0,47 / 0,46 |
| obere Schranke: das Original selbst als Fall | 65 | 6 s | 0,50 |

Die Impfung hat keinen messbaren Effekt, alle Unterschiede liegen im Rauschen. Der Grund: Ähnliche Programme haben kaum ähnliche Anordnungen (die Lagen des ähnlichsten Falls decken sich mit dem Original nur zu 0,08), und selbst das Original als Startlage hebt die Trefferzahl nur von 60 auf 65. Die Startlage ist bei KREMLAS nicht der Engpass, Treffer kommen ohnehin früh. Übertragbar aus einer Sammlung wäre eher Struktur als Lage: welche Räume an der Fassade liegen, welche um einen Flur kreisen, welche Zonen sich bilden.

### Formgrammatik und dichte Packung

Lässt sich eine Formgrammatik so mit der Packung verbinden, dass mehr Fälle gelingen, etwa große Wohnungen mit Fluren? Vorbild ist die diskursive Grammatik von [Duarte (2005)](https://doi.org/10.1068/b31124). Wir haben drei Arten verglichen, alle mit Regeln nur über Raumeigenschaften (Modul `grammatik.js`): (1) **hierarchisch**: Die Grammatik legt das Rückgrat der Erschließung als Band, teilt das Feld in Zonen und ordnet die Räume zu (Fassadenbedarf in Zonen mit Fassade, Nachbarn des Flurs ans Band), KREMLAS packt jede Zone, dann wird zusammengesetzt; (2) **erst Packung, dann Regeln** am fertigen Plan (Tür herstellen, Wände fluchten, Flurstück einziehen); (3) **Regeln als Mutation** (an die Fassade tauschen, zum Nachbarn legen, an der Erschließung spiegeln).

| | gültig (von 100) | große Wohnungen ab 10 Räumen (von 48) | ohne Vorbild |
|---|---|---|---|
| KREMLAS allein (zwei Saaten) | 60 / 57 | 16 / 15 | 64 |
| (1) hierarchisch | 57 | 14 | 59 |
| (2) Regeln am Plan, 20 s | 61 | 17 | – |
| Kontrolle zu (2): zufällige örtliche Suche, 20 s | 67 | 23 | – |
| (3) Regeln als Mutation (zwei Saaten) | 56 / 57 | 13 / 12 | 56 |

Bei Wohnungen bringt keine der drei Arten mehr gültige Pläne. Wohnungen füllen ihr Feld fast ganz, eine feste Teilung in Zonen nimmt der Packung den Spielraum an den Zonengrenzen. Regeln am fertigen Plan bleiben sofort in örtlichen Minima stecken; eine zufällige örtliche Suche ist in derselben Zeit besser.

### Andere Bauaufgaben

Anders bei Programmen, in denen viele Räume an einem Flur oder einer Halle hängen. Wir haben Prüfprogramme mit Mindestmaßen nach Arbeitsstättenregeln und Schulbaurichtlinie angelegt, ohne Vorbild, je drei Saaten zu 150 s. Gültig von 3, in Klammern die Zeit bis zum ersten gültigen Plan:

| Programm | KREMLAS allein | hierarchisch | verschachtelt (unten) |
|---|---|---|---|
| Zweibund-Büro, 12 Räume | 0 | **3 (unter 1 s)** | 0 |
| Klassentrakt mit Halle, 12 Räume | 2 | **3 (unter 1 s)** | 1 |
| Arztpraxis, 11 Räume | 3 | 3 | 1 |
| Werkstatt mit Halle, 9 Räume | 0 | 0 | 0 |
| Kita (nicht zur Entwicklung benutzt) | **3** | 2 | 2 |
| Zweispänner-Geschoss (nicht zur Entwicklung benutzt) | **3 (7–19 s)** | 3 (30–37 s) | 3 (28–39 s) |

Für Büro und Schule findet die hierarchische Art in unter einer Sekunde gültige Pläne, wo KREMLAS allein keinen oder selten einen findet. Das gilt mit Vorsicht: Die Grammatik wurde an diesen Programmen entwickelt. An den beiden Programmen, die dabei nicht benutzt wurden, ist KREMLAS allein am besten. Die Werkstatt mit großer Halle und eigenem Tor bleibt in allen Fassungen ungelöst.

### Zonierung bei Palladio und Siza

Hilft die hierarchische Art bei den Vorbildern der App, etwa bei den Villen mit zusammengesetzten Sälen? Dafür kennt die Grammatik nun auch eine symmetrische Zonierung (Band auf der Spiegelachse, Paare auf beide Seiten, eine Seite gespiegelt) und ein Band, das an der Treppe beginnt und feste Räume meidet. Ergebnis über alle 20 Vorbilder, je fünf Saaten zu 60 s: Palladio bleibt bei 40 von 40 gültig, die Ähnlichkeit sinkt leicht (0,94 → 0,92), die Suche dauert drei- bis sechsmal so lange. Bei Siza werden einige schwierige Erdgeschosse öfter gültig, aber als andere Lösungen ohne Ähnlichkeit zum Vorbild (0,17–0,21), die Obergeschosse werden schlechter. Die Zonierung denkt in einem Rückgrat mit Seitenzonen; Palladios Villen sind dagegen Raster, Sizas Obergeschosse haben Flure aus mehreren Teilen um Treppe und Luftraum. Die hierarchische Art kommt deshalb nicht in die App.

### Erst Raumgruppen, dann Räume

Die letzte Idee verschachtelt KREMLAS mit sich selbst: Erst werden größere Raumgruppen in der umgebenden Form gepackt, dann in jeder Gruppenfläche die Räume der Gruppe. Anders als bei der Grammatik findet hier die dichte Packung auch die Lage der Gruppen. Die Gruppen bildet das Verfahren selbst, aus dem Nachbarschaftsgraphen (stark verbundene Räume zusammen, ähnlich [Newman 2004](https://doi.org/10.1103/PhysRevE.69.066133)), aus Eigenschaften (bediente, dienende, Erschließung) oder bei einer Spiegelachse paarweise. Nachbarschaften über eine Gruppengrenze werden zu Anschlüssen an der gemeinsamen Kante. Scheitert eine Gruppe, sucht die obere Ebene die nächste Lage; am Ende verfeinert eine kurze dichte Packung des ganzen Programms (Modul `verschachtelt.js`).

| | KREMLAS allein | hierarchisch | verschachtelt |
|---|---|---|---|
| Palladio, gültig (von 40) | 40 | 40 | 40 |
| Palladio, Ähnlichkeit · erster Treffer | **0,94 · 3 s** | 0,93 · 10 s | 0,91 · 14 s |
| Siza, gültig (von 60) | 27 | 31 | **40** |
| Siza, Ähnlichkeit · erster Treffer | **0,76 · 13 s** | 0,51 · 37 s | 0,69 · 42 s |
| Wohnungen, gültig (von 100) | **60** | 57 | 52 |
| große Wohnungen ab 10 Räumen (von 48) | **16** | 14 | 11 |
| schräge Außenwände (von 17) | **10** | 9 | 7 |

Die Verschachtelung hilft dort, wo KREMLAS allein kaum etwas findet: Bei den kleinteiligen Erdgeschossen der Siza-Häuser sind 26 von 30 Läufen gültig, mit KREMLAS allein 6; einige werden exakt rekonstruiert, Duartes Haus zum ersten Mal überhaupt. Dafür sinken die Obergeschosse von 21 auf 14 von 30, weil die Anschlüsse an die feste Treppe an der ganzen gemeinsamen Kante sitzen statt an ihrer Zugangskante. Bei Palladio, den Wohnungen und den anderen Bauaufgaben bringt sie nichts. Der Engpass ist die Gruppenebene selbst: Bei den Wohnungen wurden in nur 35 von 1.405 Versuchen alle Gruppen auf Anhieb gültig gepackt; die meisten gültigen Pläne entstehen erst in der Verfeinerung des ganzen Programms. Eine feste Gruppengrenze legt zu früh fest, wo die Räume einer Gruppe enden, und genau dort braucht die Packung Spielraum. Zur Kontrolle: Ohne die Verfeinerung am Ende sind von den Wohnungen nur 35 gültig (ab 10 Räumen 6, schräge 4), ohne Zug zum Vorbild 50 statt 64 bei KREMLAS allein. Den ersten gültigen Plan findet die Verschachtelung bei den Wohnungen im Median nach 18 s, KREMLAS allein nach 9–16 s. Die Verschachtelung bleibt deshalb eine abschaltbare Option für Programme, deren Gruppen eine echte Ordnung haben, wie ein schmaler Gang am Rand und zwei Blöcke bei Siza.

### Grundrissstudie: 1.050 Wohnungen mit bewiesener Lösung

Die 100 Wohnungen oben reichen, um Ideen auszuprobieren, aber nicht, um kleine Gewinne vom Zufall zu trennen. Im Dezember 2026 haben wir deshalb einen größeren Prüfstand gebaut. Aus der Grundrisssammlung wurden 7.755 Wohnungen zu Aufgaben, die nachweislich lösbar sind: Entweder besteht das Original die Prüfung von KREMLAS, oder KREMLAS fand ausgehend vom Original einen sehr ähnlichen gültigen Plan. Scheitert die Suche an einer solchen Aufgabe, liegt es an der Suche. Gemessen wird auf zwei getrennten Teilen zu je 525 Aufgaben: einem Entwicklungsteil zum Ausprobieren und einem Prüfteil, der nur Gewinner bestätigt. Das Zeitbudget beträgt 10 s je Raum (30–300 s), gesucht ist irgendein gültiger Plan.

Jede Runde wurde vorab festgelegt: Kandidaten, Fassung des Codes mit SHA-256-Prüfsumme und Entscheidungsregel. Gerechnet wird mit zwei Saaten, gepaart je Aufgabe gegen die geltende Basis, mit Holm-Korrektur ([Holm 1979](https://www.jstor.org/stable/4615733)). Ein Kandidat gewinnt nur mit mindestens +3,4 Prozentpunkten, denn so weit schwankt KREMLAS allein durch eine andere Saat.

Zuerst eine Diagnose: Bei gescheiterten Aufgaben hielten wir die Lagen der Räume im besten Fehlplan fest (links von, über) und ließen einen exakten Optimierer passende Maße suchen. Nur 6–7 % dieser Anordnungen tragen einen gültigen Plan, bei den Beweisplänen 94 %. Der Engpass ist die Anordnung der Räume, nicht ihre Maße.

| Stufe (jeweils auf dem Prüfteil bestätigt) | gültig | ab 11 Räumen |
|---|---|---|
| KREMLAS bis 5.12.2026 | 74,5 % | 38 % |
| + Wände verschieben am Ende jedes Laufs | 82,0 % | 52 % |
| + kürzere Läufe (200 statt 400 Generationen) | 84,7 % | 58 % |
| + 100 Generationen und 2.400 statt 800 Reparaturversuche | **88,8 %** | **67 %** |

Die letzte Stufe ist seit dem 6.12.2026 die Voreinstellung der App. Alle anderen Kandidaten blieben im Rauschen oder wurden schlechter (Entwicklungsteil, Gewinn gegenüber der jeweiligen Basis in Prozentpunkten):

| Idee | Gewinn |
|---|---|
| Ruin & Recreate: Räume mit verletzten Regeln herausnehmen und neben ihre Partner setzen ([Schrimpf et al. 2000](https://doi.org/10.1006/jcph.1999.6413)) | +1,5 |
| Wettlauf: 8 Starts, die schlechtere Hälfte wird verworfen | −1,0 |
| Stochastic Ranking statt Strafsumme ([Runarsson und Yao 2000](https://doi.org/10.1109/4235.873238)) | +1,8 |
| mehr Eltern am Laufende reparieren (5 oder 10 statt 3) | −4,2 / −6,6 |
| doppelt so viele Reparaturversuche (4.800) | −3,4 |
| einen Raum in die größte freie Restfläche ziehen, wie mit der Maus (1 oder 3 Züge je Lauf) | −2,1 / −2,2 |
| weniger Eltern reparieren (1 oder 2) | −0,4 / −1,5 |
| noch kürzere Läufe (50 Generationen) | −3,1 |

Alle Gewinne kamen von der Reparatur am Ende jedes Laufs, und dort liegt die Voreinstellung jetzt in jeder Richtung vorn. Mehr Arbeit an einem festgefahrenen Lauf, ob längere Reparatur oder gezieltes Umsetzen eines Raums, kostet im festen Budget Neustarts: Bei schweren Aufgaben bleiben 5–8 statt 15 Läufe. Ein frischer Lauf mit neuer Anordnung bringt mehr. Das Ziehen von Hand bleibt in der App trotzdem nützlich, denn dort wählt ein Mensch Raum und Ziel, ohne dass Rechenzeit verloren geht.

Zum Vergleich bekam ein exakter Löser dieselben Aufgaben und dasselbe Budget: CP-SAT aus OR-Tools ([Perron und Didier](https://developers.google.com/optimization/cp/cp_solver)), ein Prozessorkern, Rechtecke auf einem 5-cm-Raster, ohne Hinweis auf den Beweisplan. Er löst im Entwicklungsteil 80,8 % der Aufgaben, ab 11 Räumen 58 %, und oft andere als KREMLAS. Rechnerisch ergeben beide nacheinander auf einem Kern 94,8 % statt 88,9 %. CP-SAT läuft nicht im Browser. Seit dem 6.12.2026 kann die App deshalb einen **Server-Löser** zuschalten (Schalter in den Tabs Dichte Packung und Sammlung): Findet KREMLAS nach 3 s keinen gültigen Plan, rechnet CP-SAT auf entwurfsforschung.de mit. Sein Plan wird von KREMLAS geprüft und erscheint als eigene Karte. Der Dienst ist begrenzt (zwei Aufträge zugleich, anfangs 20, seit dem 16.12.2026 200 je Stunde und Adresse). Vorab-Festlegungen, Berichte und Skripte liegen im Ordner `Grundrisse/testfeld/` des Repos Planungsgrundlagen.

Danach wurde der Dienst schrittweise schneller und gründlicher, jede Stufe vorab festgelegt und auf dem Prüfteil gepaart bestätigt:

| Server-Löser (Prüfteil) | gültig | ab 11 Räumen |
|---|---|---|
| KREMLAS + Server-Löser, ein Kern | 93,6 % | 79,3 % |
| + Löser ohne LP-Relaxation (`linearization_level:0`) | 96,1 % | 86,1 % |
| + Nachrechnung mit 10 cm Spielraum, wenn das Modell Unlösbarkeit beweist | 96,4 % | 86,5 % |
| + 10-cm- statt 5-cm-Raster (gemessen bei geringer Rechnerlast) | **97,8 %** | **91,8 %** |

Was dann noch fehlt, löst der Server-Löser zu mehr als der Hälfte, wenn er mehr Zeit bekommt; mehr Prozessorkerne würden also helfen.

### Bewohnbar: Fassade, Erschließung, Möblierung

Ein gültiger Plan kann trotzdem unbrauchbar sein: ein Schlafzimmer ohne Fenster, ein Bad, in das keine Wanne passt. Seit dem 8.12.2026 misst die Grundrissstudie deshalb einen zweiten Maßstab. **Bewohnbar** ist ein Plan, wenn er gültig ist und dazu

- jeder Aufenthaltsraum mindestens 0,9 m Außenwand hat (jede Außenwand zählt; ein Essplatz darf sein Licht über Wohnraum oder Küche bekommen),
- die Wohnungstür am Vorraum liegt und jeder Raum vom Eingang aus erreichbar ist,
- jeder Raum möbliert werden kann ([SpatialTimber-Furnisher](https://github.com/Bauhaus-InfAU/SpatialTimber-Furnisher), Zweig `schweizer-baeder`) und das größte Bad mindestens 1,70 m, jedes weitere 1,20 m breit ist, beides dort, wo es der Beweisplan derselben Aufgabe auch schafft.

Gemessen wird auf neu gezogenen fairen Teilen (Beweisplan gültig, mit Fassade und bekanntem Eingang; Prüfteil 519 Wohnungen × 2 Saaten):

| Stufe (jeweils auf dem Prüfteil bestätigt) | bewohnbar | gültig geliefert |
|---|---|---|
| KREMLAS + Server-Löser wie oben (B2) | 47,4 % | 97,0 % |
| + Bäder mit Mindestbreite im Programm (B3a) | 64,3 % | 95,8 % |
| + Fassade 0,9 m im Server-Löser (B3b) | 70,3 % | 96,3 % |
| + Prüfung ohne Original, bei Mängeln zweiter Anlauf mit breiteren Wohnräumen (B3c) | **81,1 %** | 95,6 % |

Die letzte Stufe brachte +10,8 Prozentpunkte (95-%-Intervall +8,2 bis +13,5). Breitere Wohnräume allein halfen nicht (−0,2 Punkte nur im Server-Löser, −7,8 in der ganzen Kette), weil KREMLAS mit ihnen im Budget seltener überhaupt einen Plan findet. Gewonnen hat die Auswahl: Die Kette prüft ihre Pläne selbst, ohne das Original zu kennen, und nimmt bei Mängeln den Plan aus einem zweiten Anlauf, wenn er weniger Mängel hat. Bei 46 % der Aufgaben läuft dieser zweite Anlauf. Als Hürde bleiben vor allem die Möblierung (98 von 992 gelieferten Plänen), die Badbreite (48) und die Fassade (29).

Seit dem 10.12.2026 macht der Tab Sammlung genau das, Schalter **„Bewohnbar“** (voreingestellt): KREMLAS sucht mit Badbreiten, der Server-Löser mit breiteren Wohnräumen und 0,9 m Fassade (bei Unlösbarkeit ohne Fassade), jede Karte wird im Browser geprüft und möbliert (der Furnisher läuft gebündelt in einem Web Worker), bei Mängeln aller Karten sucht KREMLAS ein zweites Mal mit breiteren Räumen, und die Karte mit den wenigsten Mängeln steht vorn. Die Prüfung im Browser ist aus der Python-Prüfung der Studie übertragen: Sie wählt in 98,7 % der Fälle des Prüfteils denselben Plan, bewohnbar wären damit 80,6 % statt 81,1 %.

### In der App: Möblierung und Haus mit Treppe (15.12.2026)

Zwei Erweiterungen der App machen sichtbar, was die Studie misst: ob Möbel in einen Grundriss passen und ob der Server-Löser auch ein Haus aus zwei Geschossen findet.

**Möblierung.** Unter *Darstellung* hat jeder Tab den Schalter **„Möblierung“** (voreingestellt aus). Er möbliert den gerade angezeigten Grundriss mit demselben Furnisher wie der Schalter „Bewohnbar“ ([SpatialTimber-Furnisher](https://github.com/Bauhaus-InfAU/SpatialTimber-Furnisher)). Gerechnet wird im Browser in einem Web Worker, sobald der Plan eine knappe halbe Sekunde ruht; solange die Evolution läuft oder ein Raum gezogen wird, wartet die Möblierung. Die beiden Skripte dafür lädt die Seite erst beim ersten Einschalten. Bei Häusern werden Erd- und Obergeschoss möbliert. Die Kennzahl **„Möbliert (Furnisher)“** nennt, wie viele der angefragten Räume Möbel bekommen haben, bei Häusern getrennt nach EG und OG. Die Raumnamen der Programme werden dafür auf die Raumarten des Furnishers abgebildet; ohne Umriss gilt der Feldrand als Fassade, Höfe und andere Außenräume geben Licht. Der Schalter zeigt nur, ob die Möbel hineinpassen. Fassade, Eingang und Erreichbarkeit prüft er nicht; das tut der Schalter „Bewohnbar“ im Tab Sammlung.

**Haus: 2 Geschosse mit Treppe.** Im Tab Dichte Packung gibt es unter *Fassung* auch ein Haus aus zwei Geschossen: das Siza-Haus mit vier Zimmern als freie Variante (Nähe zum Vorbild 0). Erd- und Obergeschoss stehen nebeneinander, die Treppe liegt in beiden an derselben Stelle, der Luftraum genau über dem Hof. Gesucht wird wie in Kapitel 7: Jedes Individuum trägt beide Geschosse. Das Vorbild lässt sich gestrichelt in den Plan legen; ein Bild des Originalplans steht hier, anders als im Tab Siza/Duarte, nicht darunter.

**Häuser im Server-Löser.** Bis zum 15.12.2026 bekam der Server-Löser nur Wohnungen aus einem Geschoss. Jetzt löst er auch Häuser, und zwar beide Geschosse in einem Modell. Treppe und Hof des Erdgeschosses sind im Obergeschoss an dieselbe Stelle gekoppelt, als Treppe und Luftraum. Vor dem Antritt im Erdgeschoss und vor dem Austritt im Obergeschoss muss wie in KREMLAS (Kapitel 7) ein Podest ganz in einem Nachbarraum liegen, mindestens 0,8 m tief. Zuerst haben wir es in zwei Schritten versucht: erst das Erdgeschoss, dann ein Obergeschoss dazu. Das fand nur in 7 von 12 Proben ein passendes Obergeschoss. Das gemeinsame Modell löste alle 18 Probeaufgaben aus den sechs Siza-Häusern, in 0,5 bis 62 s. Wohnungen rechnet der Löser wie vorher; 17 Messaufgaben ergaben dasselbe wie vorher. Der Plan des Servers wird wie bei Wohnungen von KREMLAS geprüft und erscheint als Karte „Server (CP-SAT …)“.

**Wo der Server rechnet.** Seit dem 15.12.2026 rechnet CP-SAT in der Regel auf dem Lab-Server der Professur (ein Rechner mit 16 Kernen in der Belvederer Allee). entwurfsforschung.de nimmt die Aufträge an und rechnet nur selbst, wenn kein Rechengerät binnen 4 s übernimmt. Weil der Lab-Server mehr Kerne hat, bekommt er mehr Zeit: 20 s je frei zu legendem Raum, höchstens 600 s; entwurfsforschung.de selbst 10 s je Raum, höchstens 300 s. Die Statuszeile neben „Grundrisse suchen“ zeigt, was geschieht, zum Beispiel „Server: rechnet (Lab-Server, 12 s)“, „Server: Grundriss gefunden (Host Europe, 8 s)“ oder „wartet auf das Rechengerät“. Rechnet der Server nicht mit, steht dort der Grund: „Server: nicht nötig – KREMLAS fand in den ersten 3 s einen Grundriss“ oder „Server: aus“.

@@FIG a_haus|Haus: 2 Geschosse mit Treppe, vom Server-Löser gefunden (Lab-Server, 1 s) und mit eingeschalteter Möblierung: links das Erdgeschoss, rechts das Obergeschoss mit derselben Treppe und dem Luftraum über dem Hof.

### Was wir daraus schließen

| Idee | Ergebnis | Status |
|---|---|---|
| Umriss als Vieleck, schräge Außenwände | gleich viele gültige Pläne, ähnlicher; schräge Wohnungen erstmals nachbaubar | Option im Modell |
| Funktionsmaß „braucht Fassade“ als Kriterium | 81 statt 62 % funktionierende Pläne, etwa 7 gültige weniger | Option im Modell |
| Genpool aus der Sammlung (Fallinjektion) | kein messbarer Effekt; Startlage ist nicht der Engpass | Option im Modell, aus |
| Formgrammatik hierarchisch (Erschließung zuerst) | stark bei Büro und Schule, kein Gewinn bei Wohnungen, Palladio, Siza | Modul, aus |
| Regeln am fertigen Plan | schlechter als eine zufällige örtliche Suche | Modul, aus |
| Regeln als Mutation | kein Effekt | Modul, aus |
| Zonierung symmetrisch bzw. von der Treppe aus | keine bessere Rekonstruktion, langsamer | Modul, aus |
| verschachtelte Packung (erst Gruppen, dann Räume) | hilft bei kleinteiligen Siza-Erdgeschossen, sonst schlechter | Modul, aus |
| Wände verschieben, kürzere Läufe, gründlichere Reparatur am Laufende (Grundrissstudie) | 74,5 → 88,8 % gültige Pläne bei 525 Prüfwohnungen, ab 11 Räumen 38 → 67 % | Voreinstellung |
| Ruin & Recreate, Wettlauf, Stochastic Ranking, mehr oder weniger Reparatur, automatisches Ziehen in die Restfläche | im Rauschen oder schlechter; Neustarts tragen mehr als Arbeit an einem festgefahrenen Lauf | Regler, aus |
| exakter Löser CP-SAT auf dem Server | 80,8 %, löst andere Aufgaben; mit KREMLAS 93,6 %, nach drei Verbesserungen des Dienstes 97,8 % | Schalter „Server-Löser“ |
| breitere Räume in der Suche (bewohnbar) | allein ohne Gewinn (−0,2 / −7,8 Pp.) | nur im zweiten Anlauf |
| Bäder mit Mindestbreite, Fassade im Server-Löser, Prüfung mit Möblierung und zweiter Anlauf | bewohnbar 47,4 → 81,1 % bei 519 Prüfwohnungen | Schalter „Bewohnbar“ im Tab Sammlung |
| Haus im Server-Löser: beide Geschosse in einem Modell, Podest vor der Treppe | 18 von 18 Probeaufgaben der Siza-Häuser; nacheinander gelöst 7 von 12 | Fassung „Haus: 2 Geschosse mit Treppe“, Server-Löser |
| Möblierung des angezeigten Grundrisses | zeigt, ob Möbel hineinpassen; keine Messung | Schalter „Möblierung“ unter Darstellung |

Die dichte Packung allein ist für Wohnungen und Vorbilder schwer zu schlagen. Die Grundrissstudie bestätigt das an 1.050 Wohnungen: Gewonnen hat nur die Reparatur am Ende jedes Laufs, keiner der Eingriffe in die Suche selbst. Auch für bewohnbare Pläne half keine strengere Vorgabe in der Suche, sondern die Prüfung danach mit einem zweiten Anlauf. Jede Vorentscheidung, die die Lage von Räumen festlegt, bevor die Packung sie aushandelt (Startlage, Zone, Gruppe), hilft nur, wenn sie die Ordnung des Programms trifft: ein Flur, an dem alles hängt, oder ein kleinteiliges Haus in festen Bereichen. Sonst kostet sie Spielraum. Lohnend erscheinen eine Zonierung „Raster“ für Palladio und Bürobauten, Bänder aus mehreren Teilen für Flurketten, Hallen mit eigenem Zugang, eine Regel, die automatisch wählt, wann eine Zonierung greift, und vor allem Prüfprogramme und echte Grundrisse anderer Bauaufgaben, die nicht zur Entwicklung benutzt wurden.

## 11 Quellen

### Literatur

- T. Elezkurtaj, G. Franck (2002): Algorithmic Support of Creative Architectural Design. *Umbau* 19, 129–137. [ResearchGate](https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design) – Ausgangspunkt der gesamten Entwicklung.
- D. Donath, R. König, F. Petzold (Hrsg.) (2012): *KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau.* Weimar: Verlag der Bauhaus-Universität, urn:nbn:de:gbv:wim2-20120509-16504.
- K. Knecht, R. König (2014): Comparing two evolutionary algorithm based methods for layout generation: dense packing versus subdivision. *AI EDAM*, [doi:10.1017/S0890060414000237](https://doi.org/10.1017/S0890060414000237).
- G. Stiny, W. J. Mitchell (1978): The Palladian grammar. *Environment and Planning B* 5(1), 5–18, [doi:10.1068/b050005](https://doi.org/10.1068/b050005).
- G. Stiny, J. Gips (1978): An evaluation of Palladian plans. *Environment and Planning B* 5(2), 199–206, [doi:10.1068/b050199](https://doi.org/10.1068/b050199).
- J. P. Duarte (2005): Towards the mass customization of housing: the grammar of Siza's houses at Malagueira. *Environment and Planning B* 32(3), 347–380, [doi:10.1068/b31124](https://doi.org/10.1068/b31124).
- P. Merrell, E. Schkufza, V. Koltun (2010): Computer-generated residential building layouts. *ACM Transactions on Graphics* 29(6), Art. 181, [PDF](https://www.cs.princeton.edu/courses/archive/spring11/cos598A/pdfs/Merrell10a.pdf).
- E. Rodrigues, A. R. Gaspar, Á. Gomes (2013): An evolutionary strategy enhanced with a local search technique for the space allocation problem in architecture, Part 1: Methodology. *Computer-Aided Design* 45(5), 887–897, [doi:10.1016/j.cad.2013.01.001](https://doi.org/10.1016/j.cad.2013.01.001).
- E. K. Burke, Y. Bykov (2017): The late acceptance hill-climbing heuristic. *European Journal of Operational Research* 258(1), 70–78, [doi:10.1016/j.ejor.2016.07.012](https://doi.org/10.1016/j.ejor.2016.07.012).
- Z. Guo, B. Li (2017): Evolutionary approach for spatial architecture layout design enhanced by an agent-based topology finding system. *Frontiers of Architectural Research* 6(1), 53–62, [doi:10.1016/j.foar.2016.11.003](https://doi.org/10.1016/j.foar.2016.11.003).
- T. M. J. Fruchterman, E. M. Reingold (1991): Graph drawing by force-directed placement. *Software: Practice and Experience* 21(11), 1129–1164, [doi:10.1002/spe.4380211102](https://doi.org/10.1002/spe.4380211102).
- W. Wu, L. Fan, L. Liu, P. Wonka (2018): MIQP-based layout design for building interiors. *Computer Graphics Forum* 37(2), 511–521, [doi:10.1111/cgf.13380](https://doi.org/10.1111/cgf.13380).
- Pinki, K. Shekhawat, A. Lal (2025): Automated generation of floor plans with minimum bends. *AI EDAM* 39, e3, [doi:10.1017/S0890060424000179](https://doi.org/10.1017/S0890060424000179).
- D. Benrós, J. P. Duarte, S. Hanna (2012): A new Palladian shape grammar: a subdivision grammar as alternative to the Palladian grammar. *IJAC* 10(4), 521–540, [doi:10.1260/1478-0771.10.4.521](https://doi.org/10.1260/1478-0771.10.4.521).
- R. E. Weber, C. Mueller, C. Reinhart (2022): Automated floorplan generation in architectural design: A review of methods and applications. *Automation in Construction* 140, 104385, [doi:10.1016/j.autcon.2022.104385](https://doi.org/10.1016/j.autcon.2022.104385).
- M. Standfest, M. Franzen, Y. Schröder, L. Gonzalez Medina, Y. Villanueva Hernandez, J. H. Buck, Y.-L. Tan, M. Niedzwiecka, R. Colmegna (2022): Swiss Dwellings: A large dataset of apartment models including aggregated geolocation-based simulation results covering viewshed, natural light, traffic noise, centrality and geometric analysis. Version 3.0.0. Zenodo, [doi:10.5281/zenodo.7788422](https://doi.org/10.5281/zenodo.7788422), CC BY 4.0.
- S. J. Louis, J. McDonnell (2004): Learning with case-injected genetic algorithms. *IEEE Transactions on Evolutionary Computation* 8(4), 316–328, [doi:10.1109/TEVC.2004.823466](https://doi.org/10.1109/TEVC.2004.823466).
- M. E. J. Newman (2004): Fast algorithm for detecting community structure in networks. *Physical Review E* 69, 066133, [doi:10.1103/PhysRevE.69.066133](https://doi.org/10.1103/PhysRevE.69.066133).
- S. Holm (1979): A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6(2), 65–70, [JSTOR 4615733](https://www.jstor.org/stable/4615733).
- G. Schrimpf, J. Schneider, H. Stamm-Wilbrandt, G. Dueck (2000): Record breaking optimization results using the ruin and recreate principle. *Journal of Computational Physics* 159(2), 139–171, [doi:10.1006/jcph.1999.6413](https://doi.org/10.1006/jcph.1999.6413).
- T. P. Runarsson, X. Yao (2000): Stochastic ranking for constrained evolutionary optimization. *IEEE Transactions on Evolutionary Computation* 4(3), 284–294, [doi:10.1109/4235.873238](https://doi.org/10.1109/4235.873238).
- L. Perron, F. Didier: CP-SAT. Google OR-Tools, Version 9.15, [developers.google.com/optimization/cp/cp_solver](https://developers.google.com/optimization/cp/cp_solver).
- DIN 18040-2:2011-09: Barrierefreies Bauen – Planungsgrundlagen – Teil 2: Wohnungen.

### Code und Daten

- Originalprogramm: Repository [cpg_all](https://bitbucket.org/koenigr/cpg_all), Ordner `Source/Kremlas/`.
- Web-App mit Quellcode: [lab/grundrissstudie/kremlas/](https://entwurfsforschung.de/lab/grundrissstudie/kremlas/), Quellcode als `quellcode.zip`, Abweichungen vom Original in `QUELLE.md`, Methode in `METHODE.md`.
- Vorbilder: Tabs [Palladio](https://entwurfsforschung.de/lab/formgrammatik/formgrammatik.html#tab:palladio) und [Duarte/Siza](https://entwurfsforschung.de/lab/formgrammatik/formgrammatik.html#tab:duarte) der Studie Formgrammatik, übersetzt mit `werkzeuge/vorbilder_palladio.cjs` und `werkzeuge/vorbilder_siza.cjs`.
- Messungen dieser Dokumentation: `werkzeuge/doku_ergebnisse.cjs`, Rohdaten in `doku_quelle/ergebnisse.jsonl`.
- Erweiterungen aus Kapitel 10: Optionen in `modell.js`, Formgrammatik in `grammatik.js`, verschachtelte Packung in `verschachtelt.js` (Tests in `test/`), Messskripte an den Vorbildern `werkzeuge/hierarchisch_vorbilder.cjs` und `werkzeuge/verschachtelt_vorbilder.cjs`; Umwandlung der Wohnungen, Genpool, Läufe und Bericht im Ordner `Grundrisse/sammlung/kremlas_test/` des Repos Planungsgrundlagen (die Daten der Sammlung liegen dort nicht).
