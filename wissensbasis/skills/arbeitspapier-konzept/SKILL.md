---
name: arbeitspapier-konzept
description: Verwenden, wenn die Arbeit an einem neuen Arbeitspapier, Preprint oder Working Paper beginnt – eine Recherche, ein Bericht, eine Vorstudie oder eine Idee soll Grundlage eines Papiers werden –, bevor gerechnet, Daten geladen oder Text geschrieben wird; auch wenn ein Konzept unabhängig kritisiert werden soll.
---

# Arbeitspapier: Konzept und Konzeptkritik

**Erst lesen:** `arbeitspapier/README.md` (Phasen, Regeln über alle Phasen, Ordner eines Papiers). Die Fragen unter „Vor dem Start mit dem Autor klären“ stellen, bevor das Konzept entsteht.

Kein Arbeitspapier beginnt ohne ein Konzept, das ein unabhängiger Kritiker geprüft und der Autor freigegeben hat. Konzept und Kritik messen das Papier an der Kernfrage: **Welchen Mehrwert erzeugt es für Stadtplanung, Städtebau oder Architektur?**

## Ablauf

1. **Konzept schreiben.** Ordner des Papiers neben der Recherche anlegen, aus der es entsteht (sonst `papiere/<kurzname>/`). Darin `KONZEPT.md` nach `arbeitspapier/VORLAGE_KONZEPT.md`, alle Abschnitte 0–8. Liegt ein Recherchebericht vor, wird er zu diesem Konzept umgebaut, nicht nur verlinkt; Abschnitt 2 „Mehrwert“ neu schreiben, falls der Bericht ihn nicht hat. Literatur nach „Literatur beschaffen“ in `arbeitspapier/README.md`.
   *Fertig, wenn* jeder Abschnitt Inhalt oder ein begründetes „noch offen“ hat und die Hauptbotschaft ein einziger Satz ist.
2. **Kritik beauftragen.** `arbeitspapier/auftrag_konzeptkritik.md` neben das Konzept kopieren (gleicher Name), Platzhalter füllen, Maßstab ganz lassen. Kritiker ist ein zweites, unabhängiges KI-System (bei uns Codex von OpenAI, mit Websuche); steht keines zur Verfügung, ein frischer Teilagent ohne Gesprächswissen. Aufruf: `arbeitspapier/README.md`, Abschnitt „Unabhängige Prüfer aufrufen“. Der Auftrag enthält Konzept, Material und Maßstab, nie das eigene Urteil. Das Gutachten landet in `review_konzept/gutachten.md`. Während die Kritik läuft, wird am Papier nichts gerechnet.
   *Fertig, wenn* das Gutachten alle acht Teile der Ausgabeform enthält.
3. **Befunde nachprüfen und einarbeiten.** Jeden Befund selbst nachprüfen: Quelle öffnen, Datenangebot ansehen, Rechnung nachvollziehen. `KONZEPT.md` als `KONZEPT_v1.md` sichern, dann `KONZEPT.md` als v2 überarbeiten und am Ende die Tabelle „Änderungen nach Gutachten“ füllen: Befund | übernommen / teilweise / verworfen | Begründung.
   *Fertig, wenn* jeder Muss- und Soll-Befund eine Zeile in der Tabelle hat.
4. **Dem Autor vorlegen.** Kurzbericht: Gesamturteil des Kritikers; Urteil zum Planungsnutzen (stark / mittel / schwach) und was daran geändert wurde; Muss-Änderungen und ihre Umsetzung; verworfene Befunde mit Grund; offene Fragen, die nur der Autor beantworten kann.
   *Fertig, wenn* der Autor das Konzept freigegeben hat (Datum im Abschnitt 0). Erst dann beginnen Datenarbeit, Rechnung und Text (Skill `arbeitspapier-auswerten`).

## Häufige Fehler

| Fehler | Richtig |
|---|---|
| Planungsnutzen nur als Schlusssatz | eigener Pflichtabschnitt 2, einschließlich Nullbefund und dessen, was man nicht folgern darf |
| Kritik nach den ersten Rechnungen | Kritik vor jeder Rechnung; Vorbefunde im Konzept als solche kennzeichnen |
| eigene Bewertung im Auftrag („das Design ist stark, prüf nur die Literatur“) | nur Konzept, Material und Maßstab; das Urteil bildet der Kritiker |
| Maßstab gekürzt, weil das Thema „nicht statistisch“ ist | Maßstab ganz lassen; nicht Zutreffendes beantwortet der Kritiker mit „entfällt“ |
| Befunde ungeprüft übernommen oder pauschal verworfen | jeden Befund nachprüfen, Entscheidung mit Grund in der Tabelle |
| Nummer der Reihe schon beim Konzept vergeben | erst bei reservierter DOI (Skill `arbeitspapier-veroeffentlichen`) |
| Zielgröße aus modellierten Daten, die aus denselben Lagemerkmalen geschätzt sind wie die Erklärgröße | Unabhängigkeit in Abschnitt 4 belegen oder andere Zielgröße wählen |
