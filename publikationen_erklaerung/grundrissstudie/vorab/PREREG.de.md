# Präregistrierung: Behält eine Grundriss-Pipeline, die ihre Ergebnisse an Entwicklungsaufgaben erreicht hat, an frischen realen Wohnungen ihre Quote an Plänen, die die vorab festgelegten Benutzbarkeitsprüfungen bestehen?

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 11.12.2026 · CC BY 4.0

*Nicht verbindliche Übersetzung. Verbindlich ist die englische Fassung `analysis/PREREG.md` (eingefroren am 11.12.2026, SHA-256 e37a47c72420ad81049417795fb6ff197246afed0cc4713c9bd8a115a7546f35). Überarbeitet nach den unabhängigen Gutachten vom 10. und 11.12.2026 (`analysis/review_prereg/review_1.md`, `review_2.md`); wie jeder Befund behandelt wurde, steht in den Tabellen am Ende. Die SHA-256 der englischen Fassung steht in `analysis/PREREG.sha256`; spätere Änderungen werden in `analysis/DEVIATIONS.md` festgehalten, nie in der Fassung selbst.*

## 1. Zweck und Verpflichtung

Das Arbeitspapier bewertet eine eingefrorene Grundriss-Pipeline an realen Wohnungen, für die ein gültiger Plan bekannt ist (der **Zeuge**).
Diese Präregistrierung legt vier Schritte der Validierung fest, bevor eines ihrer Ergebnisse angesehen wird:

- **Schritt 1** (beschreibend): wie stark die historischen Quoten davon abhingen, dass unter mehreren Treffern einer Suche der dem
  Original ähnlichste Treffer behalten wurde – ein gepaarter Vergleich zweier Trefferwahlen an denselben gespeicherten Kandidatentöpfen.
- **Schritt 2** (konfirmatorisch, primär): ob die Quote der Pläne, die die vorab festgelegten Benutzbarkeitsprüfungen bestehen
  („Stufe 2A“, Abschnitt 4.2), von den während der Entwicklung verwendeten Aufgaben auf bisher nicht verwendeten Swiss-Aufgaben
  „gehalten“ wird, innerhalb einer Toleranz von 5 Prozentpunkten.
- **Schritt 3** (sekundär): derselbe Vergleich für das CubiCasa5K-Protokoll (Abschnitt 5.3).
- **Schritt 4** (beschreibend): wie weit der Prüfer mit dem verblindeten Urteil von Reinhard König (Hauptautorschaft, Architektur, zugleich
  Entwicklung des Prüfers) an einer gezielt zusammengesetzten Prüfstichprobe übereinstimmt.

Genau die Tests aus Abschnitt 8 werden berechnet, und alle werden berichtet, auch diejenigen, die sich nicht schätzen lassen. Alles
andere heißt „explorativ, nicht vorab registriert“. Die Aussagen betreffen die eingefrorene Pipeline an Aufgaben der genannten
Populationen: nicht die Qualität des Wohnungsbestands, nicht andere Generatoren, nicht die Gleichheit der beiden Quoten (P1 ist eine
Entscheidung über Nicht-Unterlegenheit, kein Äquivalenztest) und nicht eine angemessene absolute Erfolgsquote. „Minimal benutzbar“
bedeutet im Papier „besteht die vorab festgelegten Prüfungen aus Abschnitt 4.2“; nur Schritt 4 beurteilt, ob diese Prüfungen der Sicht
einer Architektin oder eines Architekten entsprechen. Verbindlich ist die englische Fassung.

## 2. Was vorher bekannt war

- **Abgeschlossene Runden** (Präregistrierungen und Berichte in `analysis/prereg_de/`, `analysis/reports_de/`), alle an den
  Entwicklungs- und Testteilen des Swiss-Testfelds: die Gültigkeit nach Stufe 1 stieg von 74,5 % auf 97,8 % (E3i); die zeugenbezogene
  Stufe 2 der B3c-Kette erreichte 81,1 % (95-%-Intervall 78,0–84,1) im Testteil (519 Aufgaben × Saaten 1 und 1001). In B3c fand die
  Dienstprüfung (Stufe 2A ohne die abschließende Auswahl) Mängel im Plan der ersten Kette bei 480 von 1.038 Aufgabe-Saat-Paaren
  (46,2 %); eine Quote der Stufe 2A für die abschließende B3c-Auswahl wurde nicht berechnet.
- **Zeugen:** alle angefragten Räume möbliert bei 64 % / 60 % der Zeugen des Entwicklungs- / Testteils; die Badbreiten von 47–49 % der
  Originale erfüllt (`concept/stage2_habitable.de.md` §8). Stufe 2A aller Zeugen der Populationen wurde vor dem Einfrieren berechnet
  (`analysis/data/witness_l2a.json`, Abschnitt 9): 546 von 1.002 Referenzzeugen (54,5 %), 3.265 von 5.071 frischen Zeugen (64,4 %) und
  509 von 998 CubiCasa-Zeugen (51,0 %) bestehen; alle Fehlschläge liegen in Phase 2 (Möblierung oder Badregel); aus den gespeicherten
  Belegen nach der Belegregel aus Abschnitt 4.2 neu abgeleitet (`witness_check.py --validate`, `analysis/data/witness_validation.json`),
  werden alle 7.071 Zeugenurteile bestätigt, ohne fehlenden Plan und ohne technischen Fall.
- **Trefferwahl:** das Ablaufskript behielt den dem Original ähnlichsten Treffer (Konzept, Abschnitt 5.2); die Größe des Effekts ist
  unbekannt.
- **Probeläufe vom 10.12.2026** mit der aktuellen Variante: 12 Swiss-Aufgaben (die ersten 12 der Nachbauliste) und 6 CubiCasa-Aufgaben;
  ihre Ergebnisse wurden gesehen. Sie sind aus allen Populationen der Schritte 2 und 3 ausgeschlossen. Ein Probelauf von Schritt 1 lief an
  8 Aufgaben des Entwicklungsteils (Ergebnisse gesehen; der Entwicklungsteil gehört zur Referenzpopulation von Schritt 2, siehe
  Abschnitt 3). Die Zeugenprüfung lief zuerst an den Aufgaben der Probeläufe (alle 6 CubiCasa-Zeugen der Probeläufe verfehlten
  Stufe 2A, 5 davon an der Möblierung oder der Badregel).
- **Nachbau der Sammlung vom 29.11.2026** (ältere KREMLAS-Version, Trefferwahl nach Ähnlichkeit, nur Gültigkeit): Gültigkeitskennzeichen
  je Plan für alle Swiss-Wohnungen sind in der Grundrisssammlung öffentlich. Für keine frische Aufgabe wurde vor dem unten beschriebenen
  Nachbau ein Ergebnis der Stufe 2A der aktuellen Variante berechnet.
- **Nachbau mit der aktuellen Variante** (gestartet am 10.12.2026 um 18:23 Uhr an allen 8.991 einstöckigen Swiss-Aufgaben, danach
  CubiCasa5K). Die Erzeugung begann, bevor diese Registrierung eingefroren wurde; die Registrierung geht jedem Zugriff auf die unter
  Verschluss gehaltenen Ergebnisse voraus. Ergebniszahlen werden in ein verschlossenes Protokoll (`verdeckt.log`) und in Ergebnisdateien
  geschrieben, die nicht geöffnet wurden. Die Überwachung nutzte die Anzahl fertiger Ergebnisdateien und die Endmarke je Teil im
  Fortschrittsprotokoll (`lauf.log`). Die Fortschrittsprotokolle enthalten auch ergebnisbezogene Zählungen (Aufgaben mit mehreren
  Treffern, an den Solver übergebene Aufgaben, geänderte Trefferwahlen); diese Zeilen wurden nicht absichtlich gelesen, die
  Protokolldateien waren aber technisch nicht verschlossen. Schritt 1 wurde zwischen Entwurf und Einfrieren berechnet (Nachbau
  pausiert); seine Ausgaben wurden in verschlossenen Dateien gehalten.
  **Erklärung** (11.12.2026, die Sitzungen, die diese Registrierung vorbereitet haben): keine verschlossene Ergebnisdatei
  (`verdeckt.log`, die Ausgaben der Warteschlange, Ergebnis- und Auswahldateien des Nachbaus, Ergebnisdateien von Schritt 1,
  Ergebniszeilen von `lauf.log`) wurde geöffnet oder zusammengefasst; die Überwachung nutzte Prozesslisten, Dateizählungen und Endmarken
  je Teil. Dies ist eine Erklärung, keine technische Quarantäne.
  **Freigabe:** nach dem Einfrieren werden die verschlossenen Dateien nur von `analysis/scripts/analyse.py` und `audit_sample.py`
  gelesen; der erste vollständige Lauf von `analyse.py` ist das Ergebnis (ein Lauf, der an einer Sperre aus Abschnitt 4.2 anhält, ist
  kein Ergebnis).
- **Raumprogramme** (kein Ergebnis des Generators): bei 5.797 von 6.073 Swiss-Aufgaben der Populationen (95,5 %) und 851 von
  998 CubiCasa-Aufgaben verbinden allein die geforderten Türen jeden Innenraum mit dem Eingang; bei den übrigen werden einige Räume über
  Öffnungen erreicht, die das Raumprogramm nicht als Türpaare aufführt (Abschnitt 4.2).
- **Kalibrierung der Außenkanten** (Abschnitt 4.5), berechnet, nachdem ihre Schwelle festgeschrieben war (Entwurfs-Commit 82220bd):
  4.836 von 5.071 frischen Swiss-Zeugen (95,4 %) erhalten mit Kanten nur aus dem Plan dasselbe Urteil in Phase 1; alle 235 Abweichungen
  betreffen die Außenwand. Je Kante (berechnet am 10.12.2026 nach dem Gutachten): die Regel nur aus dem Plan markiert nie eine Kante als
  außen, die die Geschossdaten als innen markieren; sie verfehlt 13,2 % der Länge der Außenkanten (Wände ohne Fenster).
- **Last:** andere Prozesse auf demselben Rechner schwanken während des Nachbaus und werden nicht kontrolliert (Abschnitt 4.4).

## 3. Fälle, Einheiten, Zeitpunkte

Einheit: eine **Aufgabe** = eine Wohnung eines Datensatzes, übersetzt in ein KREMLAS-Programm (Räume mit Fläche, Mindestbreite und
geforderten Nachbarschaften; Umriss mit typisierten Kanten und Eingang). Eine Aufgabe ist **fair**, wenn ihr Zeuge nach der Ableitung
durch KREMLAS gültig ist, Phase 1 erfüllt (Außenwand, Wohnungstür, Erreichbarkeit) und einen bekannten Eingang hat (Regel der Runde B1).

| Population | Definition | Aufgaben | Cluster |
|---|---|---|---|
| Swiss frisch (Schritt 2) | faire Swiss-Aufgaben, die nie in einem Entwicklungs- oder Testteil irgendeiner Runde und nicht in einem Probelauf waren, 1–5 Räume | 5.071 (455 / 1.321 / 1.992 / 1.181 / 122 für 1–5 Räume) | 1.915 Gebäude |
| – davon in Gebäuden ohne jede verwendete Aufgabe | Gegenprobe (Abschnitt 9) | 2.701 | 1.225 Gebäude |
| Swiss Referenz (Schritt 2) | Entwicklungs- + Testteil der Runden zur Stufe 2 (Aufteilung B1), 1–5 Räume | 1.002 (200 / 198 / 202 / 200 / 202; 501 Entwicklung, 501 Test) | 731 Gebäude |
| B3c-Testteil (Schritt 1) | Testteil der Runden zur Stufe 2, alle Schichten | 519 × Saaten 1 und 1001 | Aufgaben; Gebäude als Sensitivitätsanalyse |
| CubiCasa5K (Schritt 3) | einstöckige übersetzte Pläne mit fairem Zeugen (direkte Ableitung, keine Reparatursuche), nicht in einem Probelauf, Schichten mit ≥ 30 Aufgaben | 998 (135 / 429 / 289 / 97 / 48; 15 Sechs-Raum-Pläne ausgelassen) | Pläne |
| Audit-Stichprobe (Schritt 4) | Abschnitt 5.4 | 160 Pläne + 20 Wiederholungen + 3 Übungspläne | – |

- „Frisch“ bedeutet **bisher nicht verwendete Wohnungen**, keine nach Gebäuden zurückgehaltene Menge: 2.149 frische Aufgaben liegen in
  598 Gebäuden, die auch Referenzaufgaben enthalten. Der Cluster-Bootstrap hält solche Gebäude zusammen; die Gegenprobe an nicht
  gesehenen Gebäuden (Abschnitt 9) zeigt, ob sich die Quote dort unterscheidet, wo keine Wohnung des Gebäudes verwendet wurde.
- Die Referenz ist konstruktionsbedingt exponiert: P1 fragt, ob die Pipeline, so wie sie an diesen Aufgaben entwickelt wurde, an nicht
  verwendeten ebenso gut abschneidet. P1 schätzt die historischen 81,1 % nicht neu (eine andere Zielgröße) und misst kein kausales Ausmaß
  der Überanpassung.
- Swiss Dwellings v3.0.0; die Wohnungen der Sammlung sind bereits frei von Dubletten (derselbe Plan nach einer der 8 orthogonalen
  Platzierungen, flächengewichtete Überdeckung ≥ 0,90; `sammlung/werkzeuge/doppelt.py`). Das entfernt wiederholte Pläne, nicht Familien
  ähnlicher Pläne.
- Raumzahl = Zahl der Räume laut Verzeichnis von Swiss Dwellings (`sammlung/daten/sd/liste.json`, CubiCasa analog). Das Zeitbudget
  einer Suche zählt Programmräume (Abschnitt 4.1); die beiden Zählungen unterscheiden sich.
- Zeitpunkte: der Nachbau (10.12.2026 ff.) für die Schritte 2 und 3, der Lauf von Schritt 1, das Audit nach den Schritten 2–3.

## 4. Zielgröße, Varianten, Daten

### 4.1 Stufe 1 „geometrisch gültig“

Eine Tür für jede geforderte Nachbarschaft (gemeinsame Wand ≥ Türbreite, so wie KREMLAS Türen setzt), Überlappungen < 0,05 m²,
Mindestbreiten und -flächen eingehalten, innerhalb des Budgets geliefert (Regel der Runden, `b2.k_gueltig` und die Brückenprüfung für
Solver-Pläne). **Budget:** KREMLAS wertet einen Lauf als erfolgreich, wenn sein erster gültiger Treffer innerhalb des Zeitlimits des
Laufs liegt (10 s je Programmraum, mindestens 30 s, höchstens 300 s); ein späterer Treffer desselben Laufs (bis zu drei werden behalten)
kann von der Auswahl ohne eigene Zeitprüfung behalten werden. Ein Solver-Plan wird angenommen, wenn er innerhalb des Limits des Solvers
plus 7 s gefunden wird. Wiederholungen, Rückfallebenen, Möblierung und die zweite Kette fügen Arbeit außerhalb dieser Limits hinzu;
berichtet wird die gesamte verstrichene Zeit je Teil (Abschnitt 4.3), keine Garantie einer Laufzeit je Aufgabe.

### 4.2 Stufe 2A „besteht die vorab festgelegten Benutzbarkeitsprüfungen“ (primäre Zielgröße)

Eine Aufgabe besteht, wenn der gelieferte Plan gültig ist (Stufe 1) und die Dienstprüfung keinen Mangel findet. Die Prüfung
(`b3.dienst_maengel`, Prüfer `testfeld/pruefer/bewohnbar.py`, Furnisher-Commit b0c2b38) bewertet den Plan nicht an der Geometrie des
Zeugen oder an seiner Ähnlichkeit mit dem Zeugen; sie nutzt ein semantisches Raumprogramm, das aus dem Original abgeleitet ist (siehe
„Information aus dem Original“ unten). Im Einzelnen:

- **Außenwand:** jeder Raum, den das Raumprogramm als außenwandbedürftig markiert (Kennzeichen `fassade` der Übersetzung), berührt eine
  Außenkante der Aufgabe auf ≥ 0,9 m (längstes Stück; eine Wand zu einem Balkon oder einer Loggia zählt). Ausnahme: ein Essraum ohne
  eigene Außenwand besteht, wenn er eine mindestens türbreite Wand mit einem Wohnzimmer, einer Küche oder einer Wohnküche teilt, die
  eine hat; ob diese Verbindung offen ist, wird nicht geprüft.
- **Wohnungstür:** ein Raum, den das Raumprogramm mit dem Eingang verbindet, berührt die Eingangsbox auf mindestens einer Türbreite.
- **Erreichbarkeit:** jeder Innenraum (nicht fest, nicht außen, kein Treppenhaus) ist vom Eingangsraum aus über gemeinsame Wände von
  mindestens Türbreite erreichbar (Türbreite = `tuer` + `tuerRand` der Aufgabe). Das ist **potenzielle Verbundenheit über gemeinsame
  Wände von mindestens Türbreite**: der Plan hat eine Tür für jedes geforderte Paar, aber wo ein Raum nur über eine Wand ohne gefordertes
  Paar erreicht wird, ist eine tatsächliche Öffnung durch den Plan nicht belegt. Wo allein die Türpaare des Raumprogramms alle Räume
  verbinden (95,5 % der Swiss- und 85 % der CubiCasa-Aufgaben, Abschnitt 2), impliziert Stufe 1 bereits die Erreichbarkeit über Türen;
  eine Gegenprobe beschränkt P1 und C1 auf diese Aufgaben (Abschnitt 9).
- **Möblierung:** jeder angefragte Raum wird vom Furnisher mit dem festen Satz zu seinem Namen möbliert. Angefragte Räume und Namen
  (`testfeld/pruefer/moebel.py`, `anfrage`):

  | Raum des Raumprogramms | Angefragt als | Möbelsatz |
  |---|---|---|
  | Wohnzimmer, Wohnen/Essen, Wohnküche, Essen | Living room | Sofa, Esstisch |
  | Zimmer oder Schlafzimmer ≥ 6 m² (Programmfläche) | Bedroom (größtes) / Children 1–4 (die nächsten nach Fläche; ab dem 6.: Bedroom) | Bett, Kleiderschrank |
  | wenn das Raumprogramm kein Wohnzimmer hat: der größte Raum ≥ 6 m² | Living room | Sofa, Esstisch |
  | Bad (nach Programmfläche, mit den Bädern des Originals nach Flächenrang gepaart) | Bathroom, wenn das gepaarte Originalbad eine Badewanne oder Dusche hat oder die Fläche ≥ 3,5 m² beträgt, sonst WC | Bathroom: Badewanne oder Dusche (wie im Original), Toilette, Waschbecken; WC: Toilette, Waschbecken |
  | Küche | Kitchen, als offen markiert, wenn sie im Original zu einem Wohnzimmer hin offen ist | Küchenzeile |
  | Zimmer oder Schlafzimmer < 6 m², Flur, Abstellraum, Treppenhaus, feste Räume und Außenräume | nicht angefragt | – |

  Fenster werden auf den Außenkanten der Aufgabe gesetzt (≥ 0,9 m je Fenster), Türen in die Mitte der längsten gemeinsamen Wand jedes
  geforderten Paares und an den Eingang. Der Furnisher darf seine Größenvarianten eines Möbels verwenden. Ein Raum gilt als möbliert,
  wenn der Furnisher ihn ohne Fehler als möbliert meldet. Räume, deren gezeichnetes Polygon kleiner als 0,5 m² ist, werden nicht
  angefragt (ein gültiger Plan hat keine).
- **Badregel g:** die Bäder des Raumprogramms werden nach Programmfläche gereiht. Hat das größte ≥ 3,0 m² und lässt sein Rechteck die
  Breite zu (0,97·√Fläche ≥ 1,70 − 0,08 m), muss das **breiteste** Bad des Plans ≥ 1,70 m breit sein; hat das zweitgrößte ≥ 1,5 m² und
  lässt es 1,20 m zu, muss das zweitbreiteste ≥ 1,20 m breit sein. Breite = kurze Seite des kleinsten gedrehten Rechtecks um den größten
  Teil des Raums. Die Regel verlangt also „ein Bad mindestens 1,70 m breit und ein zweites mindestens 1,20 m“, nicht, dass das größte Bad
  das breiteste ist (Codex-Gutachten, B2).

Eine Aufgabe ohne gelieferten gültigen Plan besteht nicht. Nenner: alle Aufgaben der Population.

**Information aus dem Original.** Keine zeugenbezogene Pflicht und keine ähnlichkeitsbasierte Trefferwahl gehen in Stufe 2A ein. Die
Prüfung nutzt ein semantisches Raumprogramm, das vor der Suche aus dem Original abgeleitet wird: welche Bäder Vollbäder sind und welche
Sanitäreinrichtung sie bevorzugen (Lage der Einrichtungen im Original, Bäder nach Flächenrang zugeordnet), ob die Küche offen ist
(Topologie des Originals) und die Raumzuordnung der Übersetzung. Wer kein Original hat, liefert diese vier Angaben von Hand.

**Belege und technischer Ausfall.** Die Ergebnisse werden aus den gespeicherten Belegen rekonstruiert (`analysis/scripts/reconstruct.py`:
Quelldatensätze, gelieferte Pläne, Prüfdateien der Phase 1, Anfragen an den Furnisher und Antworten beider Ketten), nicht aus den
Ergebnisfeldern der Auswahldatei. Belegregel je Kette und Aufgabe:

- kein Quelldatensatz → die Aufgabe fehlt in der Kette; Quelle „none“ → kein gültiger Plan (ein algorithmischer Fehlschlag, kein
  technischer);
- ein gelieferter Plan ohne Plandatensatz oder Prüfdatensatz → technisch;
- die Möblierungsanfrage wird mit dem vorab festgelegten Anfragecode (`moebel.anfrage`, so wie `bewohnbar.main_plaene` sie aufbaut) aus
  Programm, Außenkanten, Original und Plan neu berechnet. Ist die neu berechnete Anfrage leer, hat der Plan keine Möblierungspflicht.
  Andernfalls muss die gespeicherte Anfrage existieren und dieselben Räume (Name, Fläche ± 0,01 m²) in derselben Reihenfolge aufführen,
  und die gespeicherte Antwort muss existieren, keinen Wohnungsfehler tragen und dieselben Räume in derselben Reihenfolge aufführen;
  jede Abweichung → technisch;
- mehrere Datensätze mit derselben Aufgabenkennung in einer Belegdatei: identische Kopien werden akzeptiert, abweichende Kopien →
  technisch.

Eine Aufgabe ist ein **technischer Ausfall**, wenn eine Kette, die die Auswahlregel braucht, technisch ist (Kette 1 immer; Kette 2, wenn
Kette 1 nicht mängelfrei ist), oder wenn Kette 2 gebraucht wird, aber keinen Datensatz für die Aufgabe hat. Eine technische Aufgabe
besteht Stufe 2A nicht, auch wenn die andere Kette vollständig ist und besteht; sie behält Stufe 1, wenn Kette 1 einen geprüften
gültigen Plan geliefert hat. Technische Aufgaben werden mit ihren Gründen aufgelistet, und eine Gegenprobe schließt sie aus.

**Sperren.** Kein Urteil wird berechnet, wenn eine Aufgabe einer Population in Kette 1 fehlt, wenn technische Ausfälle 1 % eines Teils
übersteigen oder wenn mehr als 0,5 % der nicht technischen Aufgaben eines Teils vom Kennzeichen oder von der Kette der Auswahldatei
abweichen. **Nachholung:** der betroffene Arbeitsgang wird mit dem eingefrorenen Code nur für die betroffenen Aufgaben neu berechnet:
ihre Belegdateien werden zuerst in einen Archivordner verschoben (damit das Ablaufskript sie nicht überspringt), Grund und Versuch werden
protokolliert, höchstens zwei Versuche werden unternommen, Ergebnisse werden nie zwischen Versuchen ausgewählt, und Aufgaben, die nach
dem zweiten Versuch noch unvollständig sind, zählen als technische Ausfälle. Die Nachholung und ihre Zahlen werden in
`analysis/DEVIATIONS.md` berichtet.

### 4.3 Sekundäre Zielgrößen

Stufe 1; verfehlte Regeln als ausschließende Hierarchie (technisch → kein gültiger Plan → Phase 1 → Möblierung → nur Badregel →
bestanden) und als nicht ausschließende Zählungen; Anteil der Aufgaben, die die zweite Kette brauchen, und Anteil, der deren Plan
übernimmt; verstrichene Zeit je Teil aus dem Fortschrittsprotokoll (Uhr: dessen Minutenzeitstempel, erste bis letzte Zeile, mit der
längsten Lücke zwischen aufeinanderfolgenden Zeilen, z. B. der Pause für Schritt 1). Die zeugenbezogene Stufe 2 der Runden wird für P1
**nicht** berechnet: der Nachbau hat keine Zeugenpflichten, und diese Zielgröße wird für keine Aussage gebraucht (vor dem Einfrieren
entfernt; sie bleibt die Zielgröße von Schritt 1).

### 4.4 Varianten (eingefroren)

| Variante | Verwendung | Bestandteile |
|---|---|---|
| B3c-Variante | Schritt 1 | KREMLAS-Versionen und -Einstellungen der Runde B3c (`b2.EF_D2`, `b3.EF_B3`, D3-Voreinstellungen, 10 s je Raum innerhalb von 30–300 s), Saaten 1 und 1001, 10 / 4 / 8 Prozesse für KREMLAS / CP-SAT / Furnisher, Ablaufskript `testfeld/bewohnbar/messung1.py` |
| aktuelle Variante | Schritte 2, 3 | KREMLAS des Webwerkzeugs (`entwurfsforschung/kremlas`, Commit c60d8f0), Ablaufskript `sammlung/kremlas_sammlung/kette_j.py` mit `nachbau.cjs` (Planungsgrundlagen-Commit c9df8e52), Saat 1, 12 Prozesse |

Beide: Kette j (Kette 1: KREMLAS-Programm g, CP-SAT-Programm h mit Außenwand 0,9 m, wo KREMLAS scheitert oder die Außenwand verfehlt,
Rückfallebenen; Kette 2 nur, wenn Kette 1 Dienstmängel hat; weniger Mängel gewinnen, Gleichstand → Kette 1), Furnisher-Commit b0c2b38,
Prüfer `testfeld/pruefer/bewohnbar.py` und `testfeld/bewohnbar/b3.py` (Planungsgrundlagen-Commit 72484698; `b3.py` seit Runde B3c
unverändert). Alle Dateien und ihre SHA-256 stehen in `analysis/data/MANIFEST.json` (Abschnitt 12).

**Ausführung.** Der Nachbau führt jeden Arbeitsgang für alle Aufgaben eines Teils aus (KREMLAS-Suche, Solver für die Fehlschläge,
Rückfallebenen, Prüfung, zweite Kette für Aufgaben mit Mängeln), in der Reihenfolge der Kennungen, mit 12 Arbeitsprozessen bei
verminderter Priorität; frische und Referenzaufgaben sind nach Kennung verschränkt, nicht randomisiert; die Arbeitsgänge Solver,
Rückfallebene und zweite Kette laufen nur für Aufgaben, die sie brauchen. CubiCasa läuft nach dem Swiss-Teil. Die Last durch andere
Prozesse wird nicht kontrolliert; Zeitlimits machen die Ergebnisse lastabhängig, sodass eine Restverzerrung durch die Last bleibt, stärker
für C1 als für P1. Unterbrochene Läufe setzen aus ihren Dateien fort; kein Arbeitsgang wird erneut ausgeführt außer nach der Regel aus
Abschnitt 4.2.

### 4.5 Außenkanten

Swiss-Aufgaben: Kanten aus den Geschossplänen (jede Außenwand zählt, `kanten_aussen_pool.json`). CubiCasa5K hat keine Geschossdaten: die
Kanten stammen aus der Übersetzung des Plans (Fenster oder Außenraum). **Kalibrierung** an den frischen Swiss-Aufgaben: Anteil der
Aufgaben, deren Zeuge mit den Kanten nur aus dem Plan (`feld.kanten` der Übersetzung) dasselbe Urteil in Phase 1 erhält wie mit den
Geschosskanten. Ist dieser Anteil ≥ 90 %, wird Schritt 3 mit Urteil berichtet; andernfalls nur beschreibend. Die Kalibrierung nutzt
Zeugen, die Phase 1 mit Geschosskanten bestehen, misst also die Übereinstimmung nur innerhalb dieser Klasse; je Kante hat die Regel nur
aus dem Plan keine falschen Außenkanten und verfehlt 13,2 % der Außenlänge (Abschnitt 2), d. h. sie macht die Außenwandregel strenger,
nicht leichter.

## 5. Festlegung je Schritt

### 5.1 Schritt 1 – Trefferwahl (B3c-Testteil)

Beide Arme stammen aus denselben KREMLAS-Läufen (alle Treffer gespeichert): Arm O behält den dem Original ähnlichsten Treffer (wie in
B3c), Arm R den Treffer mit den wenigsten Dienstmängeln (Phase 1, dann Phase 2; Gleichstand → früherer Treffer). Wo Arm R in allen vier
Läufen einer Aufgabe (Programme g und h0 × zwei Saaten) denselben Treffer wählt wie Arm O, wird das Ergebnis von Arm O für beide
verwendet; andernfalls führt Arm R die nachgelagerte Kette (Solver, Rückfallebenen, Prüfung, zweite Kette) für diese Aufgabe erneut aus.
Schätzgröße: Quote(R) − Quote(O) für Stufe 2A und für die zeugenbezogene Stufe 2, über Aufgabe-Saat-Paare. Dies ist ein gepaarter
Vergleich zweier Protokolle an gemeinsamen gespeicherten Kandidatentöpfen, bedingt auf diese Ausführung: die erneut ausgeführte
nachgelagerte Arbeit ist zeitbegrenzt und kann aus anderen Gründen als der Trefferwahl schwanken; S1 trennt das nicht. Seine Größe wird
nicht auf die aktuelle Variante übertragen. Aufgabenliste: genau die 519 Aufgaben des Testteils, beide Saaten, sonst kein Ergebnis.
Ebenfalls berichtet: Arm O gegen die gespeicherten B3c-Ergebnisse (S1b, eine Diagnose der Reproduzierbarkeit, keine Korrektur von S1;
fehlt ein gespeicherter Datensatz einer Aufgabe der Liste, wird S1b als nicht verfügbar mit den fehlenden Kennungen berichtet, nie mit
dem fehlenden Datensatz als Fehlschlag), und die Zählungen beide bestanden / nur O / nur R / keiner über Aufgabe-Saat-Paare (sie gehen in
der Quotendifferenz auf) und über Aufgaben (beide Saaten bestanden).

### 5.2 Schritt 2 – primärer Test

- Schätzgröße Δ = Quote(frisch) − Quote(Referenz) der Stufe 2A, beide aus dem Nachbau mit der aktuellen Variante, Saat 1. Quote eines
  Teils = Σ_k w_k · (Anteil bestanden in Raumschicht k), w_k = Anteil der Schicht k in der Referenzpopulation (je etwa ein Fünftel),
  einmal berechnet und in jedem Bootstrap-Replikat festgehalten. Die Quoten beantworten eine standardisierte Frage (eine Mischung von
  Raumprogrammen mit etwa gleichen Raumzahlen), nicht die natürliche Mischung der Sammlung.
- Hypothese (Nicht-Unterlegenheit): Δ > −m mit **m = 5 Prozentpunkten**. Das zweiseitige 95-%-Intervall setzt die Entscheidung auf einem
  einseitigen Niveau von 2,5 % um.
- **Toleranz.** Bei den erwarteten Quoten (60–80 %) bedeuten 5 Punkte 5 weitere von 100 vergleichbaren Raumprogrammen ohne bestehenden
  Plan. Reinhard König (Hauptautorschaft) hat die Wahl der Toleranz delegiert (10.12.2026) und sie mit der Freigabe zum Einfrieren angenommen (11.12.2026).
  Begründung: ein Verlust dieser Größe ist klein für die Verwendung, auf die das Papier zielt – die Entscheidung, ob der Generator bei
  einer Klasse von Raumprogrammen zuerst versucht werden soll –, und ein größerer Verlust wäre ein Grund, diese Empfehlung zu ändern. Die
  Toleranz ist ein vor den Ergebnissen festgelegtes Urteil, nicht aus der Saatschwankung der Runden abgeleitet (etwa ±2–3 Punkte); sie
  wird nicht zugunsten der Präzision erweitert.

### 5.3 Schritt 3 – CubiCasa5K (sekundär)

Δ_CC = Quote(CubiCasa) − Quote(Swiss-Referenz), Stufe 2A, aktuelle Variante, Saat 1, Gewichte der Swiss-Referenz in den Schichten, die in
CubiCasa mit ≥ 30 Aufgaben vorkommen (renormiert, festgehalten). Urteil wie in 7 nur, wenn die Kalibrierung aus 4.5 90 % erreicht.
**Deutung:** C1 vergleicht zwei vollständige datensatzspezifische Protokolle – Übersetzung der Pläne, direkte Ableitung des Zeugen, Kanten
nur aus dem Plan, Annotation von Sanitäreinrichtungen und Eingängen –, nicht den Generator unter messäquivalenten Bedingungen. Sein
Urteil sagt, ob die Quote der Pipeline unter dem CubiCasa-Protokoll innerhalb von 5 Punkten der Swiss-Referenz liegt. Unterschiede
zwischen den Protokollen (strengere Außenwandregel, kleinere Räume, andere Auswahl durch direkte Ableitung; Richtung des Auswahleffekts
unbekannt) werden nicht vom Generator getrennt; keine Aussage über nationalen Wohnungsbau, Typologien oder Ursachen folgt daraus. Die
fünfte Schicht hat 48 Pläne.

### 5.4 Schritt 4 – Audit

- **Zweck:** ein gezielt zusammengesetztes Prüf-Audit. Seine Zellen werden nach Urteil des Prüfers, Fehlerart und Quelle gezogen, sodass
  Sensitivität, Spezifität und κ diese Stichprobe beschreiben, nicht den Prüfer in der Population; der primäre Bericht ist die Zahl der
  Abweichungen gemeinsam nach Zelle, Topf, Art (generiert / Zeuge) und Datensatz (Swiss / CubiCasa).
- **Stichprobe** (`analysis/scripts/audit_sample.py`, Saat 20261211, nach den Schritten 2 und 3). Generierte Pläne, Urteile des Prüfers
  und Mängelkategorien stammen aus derselben Rekonstruktion der Belege wie die primäre Auswertung (Plan und Mängel der ausgewählten
  Kette); Aufgaben mit technischem Ausfall sind nicht wählbar; das Kennzeichen der Auswahldatei wird als eigene Variable geführt. Zeugen:
  `witness_l2a.json` ohne Zeugen, die nach der Belegregel technisch sind (`witness_validation.json`). Ausschließende Töpfe in dieser
  Reihenfolge: 40 generierte bestandene Pläne; 20 generierte Pläne mit genau einem Mangel – 7, bei denen nur die Badregel verfehlt wird,
  13 mit einem Mangel in Phase 1 oder einem Möblierungsmangel; 40 generierte Pläne mit zwei oder mehr Mängeln – 20, deren erste verfehlte
  Kategorie Phase 1 ist, 20 Möblierung; 30 Zeugen, die bestehen, und 30 gültige Zeugen, die Stufe 2A verfehlen. (Eine allein verfehlte
  Badregel ist ein Mangel, daher sind Pläne mit nur der Badregel durch den ersten Topf mit einem Mangel abgedeckt.) Ein zu kleiner Topf
  wird aus dem anderen Topf derselben Zelle aufgefüllt. In jedem Topf ein Viertel aus CubiCasa (halb aufgerundet: 10; 2 + 3; 5 + 5; 8;
  8), der Rest Swiss; ohne CubiCasa-Population alles aus Swiss; eine zu kleine Menge wird aus der anderen Menge aufgefüllt; ein
  verbleibender Mangel an Plänen wird berichtet. Eine Aufgabe kommt höchstens einmal in die Stichprobe (nie ihr generierter Plan und ihr
  Zeuge zusammen). 20 Pläne der Stichprobe werden ein zweites Mal gezeigt, gedreht und/oder gespiegelt (nie unverändert); die Reihenfolge
  wird gemischt, bis beide Vorlagen jedes wiederholten Plans mindestens 20 Positionen auseinanderliegen (andernfalls wird keine
  Bewertungsseite erzeugt). Drei Übungspläne aus den Aufgaben der Probeläufe kommen zuerst und werden nicht ausgewertet.
- **Darstellung:** alle Pläne in einem Stil gezeichnet (Räume mit Namen und Flächen, Türen, Außenkanten, Eingang; keine Möbel, keine
  Quelle, kein Urteil des Prüfers). Türen werden nach der Regel des Prüfers gezeichnet (Mitte der längsten gemeinsamen Wand für jedes
  geforderte Paar, die Wohnungstür am Umriss beim Eingang), sodass Zeugen und generierte Pläne gleich aussehen; sie sind rekonstruiert,
  nicht die gelieferte Türgeometrie. Räume tragen den Zweck, den der Prüfer aus dem Raumprogramm liest (Bad mit Badewanne oder Dusche, WC,
  offene Küche; andere Räume mit ihrem Programmnamen).
- **Bewertungsschema** (eingefroren, `analysis/scripts/audit_page.html`): je Raum „für seinen Zweck mit Mindestmöblierung benutzbar“ (ja /
  nein / unklar); Wohnungstür am Eingang und jeder Raum über Türen erreichbar (ja / nein); insgesamt „minimal benutzbar“ (ja / nein, auch
  wenn ein Raum unklar ist). Mindestmöblierung, Bewegungsflächen und Ausnahmen sind das fachliche Urteil der bewertenden Person; eine Tür
  darf entlang derselben Wand verschoben gedacht werden. Die bewertende Person markiert wiedererkannte Pläne. Bewertet wird nur von
  Reinhard König (Hauptautorschaft). Die Seite öffnet die Pläne in ihrer Reihenfolge: der nächste Plan öffnet sich erst, wenn Zugang und Gesamturteil des
  aktuellen Plans gesetzt sind; frühere Pläne können erneut aufgerufen werden, aber die erste vollständige Bewertung jeder Vorlage wird
  unverändert mit ihrer Zeit gespeichert und ist diejenige, die ausgewertet wird. Der Browserspeicher ist an die SHA-256 des Schlüssels
  gebunden; ein Export trägt sie, und ein Import oder eine Auswertung mit einem anderen Schlüssel wird abgewiesen. Die Bewertungen werden
  exportiert, bevor der Schlüssel geöffnet wird; die Auswertung braucht erste vollständige Gesamtbewertungen für ≥ 95 % der Pläne.
- **Maße** (`analysis/scripts/audit.py`): gemeinsam nach Zelle, Topf, Art und Datensatz: gezogen, bewertet, vom Prüfer bestanden, von der
  bewertenden Person mit ja beurteilt, Abweichungen; gepoolte Sensitivität, Spezifität und κ „in dieser gezielt zusammengesetzten
  Stichprobe“, κ mit einem nach Topf × Datensatz geschichteten Bootstrap; bei wiederholten Plänen wird die erste Vorlage (die kleinere
  Position, die die Seite als zuerst gesehene erzwingt) ausgewertet, und die zweite ergibt die Übereinstimmung innerhalb der Sitzung
  (keine verzögerte Test-Retest-Reliabilität); „unklare“ Räume, wiedererkannte Pläne und generierte Pläne, deren Kennzeichen in der
  Auswahldatei vom rekonstruierten Urteil abweicht, werden gesondert berichtet.

## 6. Schätzung, Unsicherheit, Saat

- Schritte 2 und 3: Cluster-Bootstrap mit B = 9.999, Swiss-Cluster = Gebäude (gezogen aus der Vereinigung beider Teile), CubiCasa-Cluster
  = Pläne; Gewichte festgehalten (5.2); Perzentilintervall 95 %; ein Replikat mit einer leeren Schicht wird neu gezogen; Saat 20261211.
  Skript `analysis/scripts/estimator.py`. Die Urteile verwenden die ungerundeten Grenzen.
- Schritt 1: gepaarter Bootstrap über Aufgaben (beide Saaten einer Aufgabe zusammen), B = 9.999, Saat 20261211; Sensitivitätsanalyse:
  dasselbe über Gebäude.
- Schritt 4: Bootstrap über Pläne, geschichtet nach Topf × Datensatz (Größen durch die Ziehung festgelegt), B = 9.999, Saat 20261211.
- Quoten je Schicht: Wilson-Intervalle, beschreibend und als die Clusterung nicht berücksichtigend gekennzeichnet, mit Aufgaben- und
  Gebäudezahlen.

## 7. Lesart

- **Schritt 2:** **„gehalten“**, wenn die untere Grenze des 95-%-Intervalls von Δ > −5; **„Rückstand“**, wenn die obere Grenze < −5;
  andernfalls **„unentschieden“**. Die Toleranz wird nach der Berechnung nicht geändert; geringe Präzision führt zu „unentschieden“,
  nicht zu einer breiteren Toleranz. „Gehalten“ bedeutet weder gleiche Quoten noch eine ausreichende absolute Quote.
- **Schritt 3:** dieselbe dreiteilige Lesart für Δ_CC, als sekundär und unadjustiert erklärt: keine Aussage des Papiers benötigt sie, und
  keine Aussage über einen familienweisen Fehler wird für P1 und C1 zusammen gemacht.
- **Schritte 1 und 4:** beschreibend, mit Intervallen; kein Urteil und keine qualitativen κ-Bezeichnungen.
- Nur P1 trägt die konfirmatorische Hauptaussage.

## 8. Alle Tests

| ID | Aussage | Population | Zielgröße | Vergleich | Schätzer | Lesart |
|---|---|---|---|---|---|---|
| S1 | Effekt der referenzfreien Trefferwahl | B3c-Testteil, 2 Saaten | Stufe 2A, Stufe 2 | Arm R − Arm O | gepaarter Bootstrap (Aufgaben; Gebäude als Sensitivitätsanalyse) | beschreibend |
| S1b | Wiederholung von B3c | B3c-Testteil | Stufe 2 | Arm O − gespeichertes B3c | gepaarter Bootstrap | beschreibend |
| P1 | Quote auf frischen Swiss-Aufgaben „gehalten“ | Swiss frisch gegen Referenz | Stufe 2A | Δ | 5.2, 6 | dreiteilig, m = 5 |
| P1a | Stufe 1 von P1 | wie P1 | Stufe 1 | Δ | wie P1 | beschreibend |
| P1c | Stufe 2A je Schicht | wie P1 | Stufe 2A | Quoten | Wilson | beschreibend |
| C1 | Quote unter dem CubiCasa5K-Protokoll | CubiCasa gegen Swiss-Referenz | Stufe 2A | Δ_CC | 5.3, 6 | dreiteilig, sekundär |
| A1 | Prüfer gegen verblindete Bewertung | Audit-Stichprobe | Gesamtbewertung | Übereinstimmung je Zelle; gepoolt innerhalb der Stichprobe | 5.4 | beschreibend |

## 9. Gegenproben (berichtet, nicht Teil des Urteils)

Alle eingeschränkten Gegenproben berichten Δ mit seinem Intervall und **kein Urteil**; Schichten mit weniger als 30 Aufgaben in einem Teil
werden ausgelassen, und die Gewichte sind die der eingeschränkten Referenz.

- P1 mit Clustern = Standorte statt Gebäude (nur Intervall, kein Urteil); P1 ohne Neugewichtung (ungewichtete Anteile, kein Intervall).
- P1 ohne technische Ausfälle.
- P1 und C1 beschränkt auf Aufgaben, deren Zeuge Stufe 2A besteht, in beiden Teilen („ein Zeuge besteht diese operationalen Prüfungen“,
  nicht allgemeine architektonische Machbarkeit). Stufe 2A des Zeugen ist dieselbe Prüfung, angewandt auf den Plan des Zeugen
  (`analysis/scripts/witness_check.py`; Swiss: Geschosskanten; CubiCasa: Kanten nur aus dem Plan, direkte Ableitung, D11); vor dem
  Einfrieren für jede Aufgabe der Populationen berechnet; ein fehlender Zeugendatensatz oder ein Zeuge, der nach der Belegregel technisch
  ist (`witness_validation.json`), zählt als nicht bestanden und wird aufgelistet. Findet die Validierung ein Zeugenurteil, das von
  `witness_l2a.json` abweicht, hält die Auswertung an.
- P1 und C1 beschränkt auf Raumprogramme, deren geforderte Türen alle Räume verbinden (Abschnitt 4.2).
- P1 mit dem frischen Teil beschränkt auf Aufgaben in Gebäuden ohne jede verwendete Aufgabe (2.701 Aufgaben).
- Quoten der Entwicklungs- und der Testhälfte der Referenz getrennt (Kontext für I3).
- Anteil der Zeugen, die Stufe 2A bestehen, und Anteil der durch Türen verbundenen Raumprogramme in jeder Population (Kontext).
- Vollständigkeit und Konsistenz (Abschnitt 4.2): technische Ausfälle mit Gründen und Abweichungen von der Auswahldatei je Teil, mit den
  vollständigen Listen der Kennungen.

## 10. Vorab festgelegte Darstellung

- Eine Entscheidungskarte für P1: beide standardisierten Quoten, Δ mit Intervall und der Linie bei −5, das Urteil in Worten („innerhalb
  der vorab festgelegten Toleranz gehalten“, „unentschieden“, „Rückstand größer als fünf Punkte“); Farbe nur neben den Worten.
- Forest-Plot mit Linien bei 0 und −5: P1 zuerst, C1 darunter als sekundär mit seinem Protokoll markiert; Gegenproben getrennt, ohne
  Urteile.
- Populationsfluss (Übersetzung, Gültigkeit des Zeugen, Phase 1 und Eingang, Exposition und Probeläufe, Schichten, endgültiger Nenner,
  Abschluss der Läufe) und eine Vergleichbarkeitstabelle Swiss / CubiCasa.
- Quoten je Raumschicht mit Aufgaben- und Clusterzahlen für Referenz, frisch und CubiCasa; verfehlte Regeln als ausschließende
  Hierarchie.
- S1 als gepaarte Tabelle (beide Arme, beide Stufen, beide bestanden / nur O / nur R / keiner).
- A1 als Abweichungstafel nach Zelle, Art und Menge; die gepoolte 2 × 2-Tafel mit κ nachgeordnet.
- Planblätter: nach der Auswertung eine frische Swiss-Aufgabe je ausschließender Kategorie aus 4.3 (technisch, kein gültiger Plan,
  Phase 1, Möblierung, nur Badregel, bestanden), gezogen mit Saat 20261211; jede gezeigt als Zeuge und generierter Plan mit markierten
  verfehlten Regeln, als diagnostisch gekennzeichnet; wo kein Plan geliefert wurde, steht im Feld des generierten Plans „kein Plan
  geliefert“; eine leere Kategorie wird als leer berichtet.
- Ressourcen: verstrichene Zeit je Teil, Einstellungen der Arbeitsprozesse, Anteil zweiter Ketten.

## 11. Teststärke

Simulation mit einer künstlichen Zielgröße (`analysis/scripts/power.py`, Populationen aus Abschnitt 3, Gewichte festgehalten wie in 5.2,
B = 999, 300 Wiederholungen je Zelle, Monte-Carlo-95-%-Intervalle; Gebäude- und Standorteffekte sind Anteile latenter Varianz, keine
Intraklassenkorrelationen binärer Zielgrößen; `analysis/data/power.json`):

| Szenario | p Ref. | Anteil Gebäude / Standort | wahres Δ (Prozentpunkte) | „gehalten“ | „unentschieden“ | „Rückstand“ | mittlere Halbbreite (Prozentpunkte) |
|---|---|---|---|---|---|---|---|
| P1 gleiche Schichten | 0,60 | 0,0 / 0,0 | 0,0 | 80,3 % (75,5–84,4) | 19,7 % | 0,0 % | 3,71 |
| P1 gleiche Schichten | 0,60 | 0,0 / 0,0 | −2,5 | 30,0 % (25,1–35,4) | 70,0 % | 0,0 % | 3,72 |
| P1 gleiche Schichten | 0,60 | 0,0 / 0,0 | −5,0 | 2,7 % (1,4–5,2) | 94,7 % | 2,7 % | 3,73 |
| P1 gleiche Schichten | 0,60 | 0,0 / 0,0 | −7,5 | 0,3 % (0,1–1,9) | 71,3 % | 28,3 % | 3,73 |
| P1 gleiche Schichten | 0,60 | 0,3 / 0,0 | 0,0 | 77,0 % (71,9–81,4) | 23,0 % | 0,0 % | 3,72 |
| P1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −2,5 | 25,7 % (21,1–30,9) | 74,3 % | 0,0 % | 3,73 |
| P1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −5,0 | 2,7 % (1,4–5,2) | 94,3 % | 3,0 % | 3,75 |
| P1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 79,3 % | 20,7 % | 3,75 |
| P1 gleiche Schichten | 0,75 | 0,0 / 0,0 | 0,0 | 86,0 % (81,6–89,5) | 14,0 % | 0,0 % | 3,27 |
| P1 gleiche Schichten | 0,75 | 0,0 / 0,0 | −2,5 | 29,7 % (24,8–35,1) | 70,3 % | 0,0 % | 3,30 |
| P1 gleiche Schichten | 0,75 | 0,0 / 0,0 | −5,0 | 1,0 % (0,3–2,9) | 95,7 % | 3,3 % | 3,33 |
| P1 gleiche Schichten | 0,75 | 0,0 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 72,0 % | 28,0 % | 3,38 |
| P1 gleiche Schichten | 0,75 | 0,3 / 0,0 | 0,0 | 83,7 % (79,1–87,4) | 16,3 % | 0,0 % | 3,29 |
| P1 gleiche Schichten | 0,75 | 0,3 / 0,0 | −2,5 | 29,3 % (24,5–34,7) | 70,7 % | 0,0 % | 3,32 |
| P1 gleiche Schichten | 0,75 | 0,3 / 0,0 | −5,0 | 1,0 % (0,3–2,9) | 97,0 % | 2,0 % | 3,33 |
| P1 gleiche Schichten | 0,75 | 0,3 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 69,0 % | 31,0 % | 3,38 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,1 / 0,0 | 0,0 | 84,0 % (79,4–87,7) | 16,0 % | 0,0 % | 3,43 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,1 / 0,0 | −2,5 | 36,7 % (31,4–42,3) | 63,3 % | 0,0 % | 3,44 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,1 / 0,0 | −5,0 | 2,0 % (0,9–4,3) | 96,3 % | 1,7 % | 3,41 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,1 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 63,7 % | 36,3 % | 3,39 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,3 / 0,0 | 0,0 | 82,7 % (78,0–86,5) | 17,3 % | 0,0 % | 3,42 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,3 / 0,0 | −2,5 | 34,7 % (29,5–40,2) | 65,3 % | 0,0 % | 3,44 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,3 / 0,0 | −5,0 | 3,7 % (2,1–6,4) | 91,3 % | 5,0 % | 3,42 |
| P1 heterogene Schichten | 0,85 … 0,50 | 0,3 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 71,3 % | 28,7 % | 3,41 |
| P1 Gebäude- + Standorteffekt | 0,60 | 0,2 / 0,2 | 0,0 | 78,0 % (73,0–82,3) | 22,0 % | 0,0 % | 3,72 |
| P1 Gebäude- + Standorteffekt | 0,60 | 0,2 / 0,2 | −2,5 | 23,3 % (18,9–28,4) | 76,7 % | 0,0 % | 3,74 |
| P1 Gebäude- + Standorteffekt | 0,60 | 0,2 / 0,2 | −5,0 | 2,7 % (1,4–5,2) | 94,3 % | 3,0 % | 3,73 |
| P1 Gebäude- + Standorteffekt | 0,60 | 0,2 / 0,2 | −7,5 | 0,0 % (0,0–1,3) | 75,0 % | 25,0 % | 3,75 |
| C1 gleiche Schichten | 0,60 | 0,3 / 0,0 | 0,0 | 45,7 % (40,1–51,3) | 54,3 % | 0,0 % | 5,17 |
| C1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −2,5 | 12,0 % (8,8–16,2) | 88,0 % | 0,0 % | 5,21 |
| C1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −5,0 | 3,3 % (1,8–6,0) | 92,0 % | 4,7 % | 5,23 |
| C1 gleiche Schichten | 0,60 | 0,3 / 0,0 | −7,5 | 0,0 % (0,0–1,3) | 85,0 % | 15,0 % | 5,23 |

Lesart. In den untersuchten Szenarien zeigte die Urteilsregel keine deutliche Aufblähung ihres Fehlers an der Toleranzgrenze: beträgt der
wahre Verlust genau fünf Punkte, trat „gehalten“ in 1,0–3,7 % der Wiederholungen auf (obere Monte-Carlo-Grenzen bis 6,4 %, sodass bei 300
Wiederholungen je Zelle eine genaue Kontrolle bei 2,5 % nicht nachgewiesen ist); andere Verhältnisse der Clustergrößen,
Abhängigkeitsstrukturen und extreme Schichtquoten wurden nicht simuliert. Ohne wahren
Verlust wird P1 in 77–86 % der Wiederholungen „gehalten“, je nach Referenzquote und nach den Gebäude- und Standorteffekten; bei einem
wahren Verlust von 2,5 Punkten in 23–37 %. Die Studie kann Nicht-Unterlegenheit daher nur zeigen, wenn die Pipeline auf den frischen
Aufgaben gegenüber ihren generierten Plänen auf den exponierten Referenzaufgaben wenig oder nichts verliert. Ein wahrer Verlust von
7,5 Punkten wird nur in 21–36 % der Wiederholungen als „Rückstand“ berichtet und sonst als „unentschieden“: ein „unentschiedenes“ P1 ist
kein Beleg für Äquivalenz, und ein Urteil „Rückstand“ ist nur bei großen Verlusten zu erwarten. C1 hat breitere Intervalle (mittlere
Halbbreite 5,2 Punkte gegenüber 3,3–3,8 für P1) und wird ohne wahren Verlust nur in 46 % der Wiederholungen „gehalten“; ein
„unentschiedenes“ C1 ist das erwartete Ergebnis und trägt kein Urteil über die Übertragung. Gebäude- und Standorteffekte der simulierten
Größe verändern die Ergebnisse um höchstens wenige Punkte; die latenten Anteile sind Annahmen, keine Schätzungen.

## 12. Datenstand

- `analysis/data/MANIFEST.json` SHA-256 def61ef0a77245dc53c65584947a5d8edaa7cd9d6abacb266a1a303fdf42a2b6: SHA-256 jeder Eingabe- und
  Codedatei (eingefrorene abgeleitete Daten, Auswertungscode, Ablaufskripte, Prüfer, CP-SAT-Brücke und Solver, Furnisher-Brücke,
  Aufgabeneingaben, KREMLAS des Webwerkzeugs), die Commits, die beobachtete Umgebung (Python, Node, Paketversionen, Umgebungsvariablen)
  und die angegebenen Einstellungen der Arbeitsprozesse. `analyse.py` prüft zuerst die Prüfsummen-Liste selbst gegen die SHA-256 in
  diesem Text und hält an, wenn sie oder eine aufgeführte Datei abweicht.
- Abgeleitete Daten: `analysis/data/populations.json` SHA-256 8201c721e5a3de26744cd4119fa337da13869c2f3969972d13bd08c85014592c;
  `analysis/data/cubicasa_calibration.json` SHA-256 f74e120c81cd4b53d3ce9c180c70494bb2ab690f79efe2bedfc1bc25b0fad4a3;
  `analysis/data/witness_l2a.json` SHA-256 a62284907ee804ee230dfea2f08d9dae3a6891dac18898de27037361d3a7f4a0;
  `analysis/data/power.json` SHA-256 4b4d7d17d141a00dbc41391182509eb0d7bc0ef10d83ba887bbec8fe0e314d4c;
  `analysis/data/witness_validation.json` SHA-256 98daa2af3c4a535c9607e1df9906cbdfe19c23c031752ae69778cae0ebfe5122.
- Code: Planungsgrundlagen-Commits c9df8e52 (Nachbau) und 72484698 (Schritt 1, Prüfer), `entwurfsforschung/kremlas` Commit c60d8f0,
  Furnisher b0c2b38; der Auswertungscode dieses Projekts ist durch seine SHA-256 in der Prüfsummen-Liste identifiziert (der Commit des
  Einfrierens selbst ist in `analysis/PREREG.sha256` und im Archiveintrag festgehalten, nicht in diesem Text).
- Die SHA-256 jeder Belegdatei, die die Rekonstruktion liest (Quelldatensätze, Pläne, Prüfdateien, Programme, Außenkanten, Anfragen an
  den Furnisher und Antworten beider Ketten, Auswahldateien, Dateien von Schritt 1), wird im Ergebnis festgehalten (`evidence_sha256`).

## Umgang mit den Gutachterbefunden (10.12.2026)

| Befund | Umgang | Wo |
|---|---|---|
| B1 Erreichbarkeit, Ausnahme für den Essraum | teilweise: Prüfungen beibehalten (der laufende Nachbau verwendet sie), genau beschrieben; Gegenprobe an Raumprogrammen mit Türverbindung | 4.2, 9 |
| B2 Belege der Möblierung, Wählbarkeit, Reihung der Bäder | übernommen: Regel für technische Ausfälle, Tabelle der Wählbarkeit, Badregel so angegeben, wie sie implementiert ist | 4.2 |
| B3 Gewichte im Bootstrap | übernommen: feste Gewichte, Test, Teststärke neu gerechnet | 5.2, 6, 11 |
| B4 Teilläufe, Konsistenz | übernommen: Aufgabenliste, Schwellen, Rekonstruktion aus den Belegen | 4.2 |
| B5 Einfrieren von Eingaben und Code | übernommen: Prüfsummen-Liste von `analyse.py` geprüft, Prüfsummen der Belege nach Abschluss | 12 |
| B6 Kalibrierung und Übertragung | als Einengung übernommen: C1 als Protokollvergleich gedeutet; Kalibrierung je Kante ergänzt | 4.5, 5.3 |
| B7 Deutung des Audits | übernommen: gezielt zusammengesetztes Prüf-Audit, Abweichungen je Zelle, geschichteter Bootstrap | 5.4 |
| B8 nicht implementierte Ausgaben | übernommen: zeugenbezogene Stufe 2 für P1 entfernt; Fehlschläge, zweite Kette, verstrichene Zeit, Intervalle je Schicht implementiert | 4.3, 8 |
| I1 Information aus dem Original | übernommen | 4.2 |
| I2 frisch ist nicht nach Gebäuden zurückgehalten | übernommen: Formulierung und Gegenprobe an nicht gesehenen Gebäuden | 3, 9 |
| I3 zusammengefasste Referenz | übernommen: Deutung, Quoten von Entwicklung und Test getrennt | 3, 9 |
| I4 Toleranz | übernommen: Begründung, einseitiges Niveau angegeben | 5.2 |
| I5 Teststärke | übernommen: heterogene Schichten, Standorteffekt, C1, Monte-Carlo-Intervalle | 11 |
| I6 nachgelagertes Rauschen in Schritt 1 | übernommen: Deutung, Sensitivitätsanalyse über Gebäude, gepaarte Zellen | 5.1 |
| I7 Budget | übernommen: Definition | 4.1 |
| I8 Last | übernommen: Ausführung beschrieben, Restverzerrung angegeben | 4.4 |
| I9 Expositionsspur | übernommen: Überwachung und Inhalte der Protokolle offengelegt | 2 |
| I10 Auswahl und Maßstab bei CubiCasa | teilweise: Deutung eingeengt; Plausibilität des Maßstabs (Medianflächen innerhalb von ~10 % von Swiss) im Papier, keine unabhängige Maßstabsstudie | 5.3 |
| I11 einzige bewertende Person, Bewertungsschema | übernommen: Bewertungsschema eingefroren, Kennzeichen für Wiedererkennung, Übungspläne, Export vor dem Schlüssel | 5.4 |
| I12 Implementierung des Audits | übernommen | 5.4 |
| I13 Einschränkungen auf bestehende Zeugen | übernommen: Regel zur Mindestbesetzung, keine Urteile, fehlende Datensätze aufgelistet | 9 |
| M1 Entscheidungsstatus | übernommen (`PREREG_draft.md`) | – |
| M2 Multiplizität, κ-Bezeichnungen | übernommen | 7 |
| M3 inverse Normalverteilung | übernommen (Standardbibliothek) | 11 |
| M4 Abbildungen, Lizenz | übernommen: vorab festgelegte Auswahl; Furnisher-Lizenz „MIT beabsichtigt, ausstehend“ | 10 |

## Umgang mit dem zweiten Gutachten (11.12.2026)

Das zweite Gutachten (`analysis/review_prereg/review_2.md`) beurteilte B3, I3, I7, M3 als erledigt, B6, I2 als erledigt für die
eingeengte Aussage und den Rest als teilweise oder nicht erledigt. Die drei Entscheidungen von Reinhard König vom 11.12.2026 (C1 als
Protokollvergleich, Prüfer unverändert, Einfrieren nach diesem Gutachten) wurden nicht wieder geöffnet.

| Befund | Umgang | Wo |
|---|---|---|
| F1 Belegregel (fehlende Anfrage als null Mängel gezählt, Ersatz durch die andere Kette, Dubletten, Raumzuordnung) | übernommen: Anfrage mit dem vorab festgelegten Code neu berechnet, raumweiser Abgleich von Anfrage und Antwort, abweichende Dubletten technisch, eine technische benötigte Kette lässt die Aufgabe nicht bestehen; synthetische Tests | 4.2; `reconstruct.py`, Tests |
| F2 Vollständigkeit der zweiten Kette, Nachholung | übernommen: ein fehlender Datensatz von Kette 2 bei einer Aufgabe, die sie braucht, ist technisch; Verfahren der Nachholung vorab festgelegt (Archiv, höchstens zwei Versuche, keine Auswahl zwischen Versuchen) | 4.2 |
| F3 Prüfsummen-Liste nicht beglaubigt, unvollständig | übernommen: Prüfsummen-Liste gegen den Hashwert in diesem Text geprüft; CP-SAT-Brücke, Solver, Programmmodul ergänzt; beobachtete Umgebung und Paketversionen; alle Belegdateien mit Prüfsumme; Test gegen Manipulation | 12; `analyse.py`, `make_manifest.py` |
| F4 unmöglicher Topf nur mit Badregel | übernommen: Töpfe neu gestaltet (7 Pläne mit einem Mangel nur an der Badregel, 13 andere Pläne mit einem Mangel, 20 + 20 Pläne mit zwei oder mehr Mängeln) | 5.4 |
| F5 Audit und Auswertung an unterschiedlichen Ergebnissen | übernommen: Audit zieht aus den rekonstruierten Belegen; technische Aufgaben nicht wählbar; Kennzeichen der Auswahldatei gesondert geführt | 5.4 |
| F6 erste Vorlage, Speicherung | übernommen: Seite öffnet Pläne der Reihe nach, erste vollständige Bewertung unverändert mit Zeit gespeichert und ausgewertet; Speicher an den Schlüssel gebunden; Trennung eine harte Anforderung | 5.4 |
| F7 Berichterstattung gegen Implementierung | übernommen: kein Urteil für P1a und die Standortvariante; Uhr der verstrichenen Zeit; Gebäudezahlen je Schicht; Übergangszählungen je Aufgabe-Saat-Paar; gemeinsame Audit-Tabelle; Audit-Bootstrap nach Topf × Datensatz; vollständige Listen der Kennungen; ungewichtetes P1 ohne Intervall | 4.3, 5.1, 5.4, 6, 9 |
| F8 widersprüchliche Aussagen | übernommen: „bewertet nicht am Zeugen“, „potenzielle Verbundenheit“, Formulierung zur Teststärke; Entwurf D4, D9 und D1 korrigiert | 4.2, 11; `PREREG_draft.md` |
| S1 Validierung der Zeugenbelege | übernommen: `witness_check.py --validate` nach derselben Regel; technische Zeugen bestehen nicht; abweichende Urteile halten die Auswertung an | 2, 9 |
| S2 Formulierung zur Teststärke | übernommen: abgeschwächt; keine Änderung der Toleranz | 11 |
| S3 fehlende historische Datensätze in S1b | übernommen: S1b nicht verfügbar mit den fehlenden Kennungen | 5.1 |
| S4 Hierarchie, Abbildungen | übernommen: eine Hierarchie (technisch zuerst); leere Kategorien und Feld „kein Plan geliefert“ | 4.3, 10 |
| I4 Zuordnung der Toleranz | übernommen: Delegation und Annahme angegeben | 5.2 |
| I9 Expositionsspur | übernommen: datierte Erklärung und Freigaberegel (Erklärung, keine technische Quarantäne) | 2 |
| Im Gutachten aufgeführte Einschränkungen | ins Papier übernommen (Erzeugung vor der Registrierung, exponierte Referenz, Überschneidung von Gebäuden, aus dem Original abgeleitete Semantik, C1, eine einzige Saat und Last, eine einzige bewertende Person, rekonstruierte Türen, Wilson-Intervalle, Multiplizität) | Papier |
