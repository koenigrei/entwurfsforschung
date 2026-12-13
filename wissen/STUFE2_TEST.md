<!-- Anleitung für die Abnahme von Stufe 2 des Wissensmanagements (Diktat über den Konnektor).
     13.12.2026 · Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0 -->

# Abnahme Stufe 2: Eine Idee diktieren

Ziel: Sie sprechen am Handy eine Idee ein. Claude fragt nach, zeigt einen Entwurf und legt nach Ihrem Ja einen Knoten an, verbunden mit einem vorhandenen Knoten und mit dem Gespräch im Tab „Gespräch“.

Voraussetzung: Claude Code hat Stufe 2 hochgeladen. Der Konnektor unter `https://entwurfsforschung.de/dienst/wissen/mcp.php` kennt jetzt acht Werkzeuge: `wissen_ueberblick`, `wissen_suchen`, `knoten_lesen`, `knoten_anlegen`, `knoten_ergaenzen`, `verbindung_setzen`, `claude_dokument_ablegen` und `eingang_abschliessen`. Löschen kann keines davon.

Den Schlüssel bitte nie in einen Chat mit Claude Code kopieren.

## Teil A: Projektanweisungen ersetzen (am Rechner)

1. Öffnen Sie in claude.ai das Projekt **Wissensmanagement**.
2. Öffnen Sie die Datei `wissen/projekt_anweisungen.md`. Kopieren Sie nur den Text unter der Trennlinie (ab „Du hilfst Reinhard König …“).
3. Öffnen Sie im Projekt die Projektanweisungen. Löschen Sie den alten Text vollständig und fügen Sie den neuen ein. Speichern Sie.

Bitte an Claude melden: Ging das Einfügen ohne Fehlermeldung?

## Teil B: Neue Werkzeuge prüfen (am Rechner)

1. Öffnen Sie `https://claude.ai/customize/connectors` (oder: Einstellungen bzw. Anpassen, dann Konnektoren).
2. Klicken Sie auf den Konnektor des Wissensmanagements. Sehen Sie die Liste der Werkzeuge an.
3. Erwartet: acht Werkzeuge, darunter `knoten_anlegen` und `wissen_suchen`.
4. Stehen dort nur eines oder wenige: Klicken Sie auf **Trennen** und danach wieder auf **Verbinden**. Der Schlüssel bleibt derselbe. Sehen Sie dann erneut nach.
5. Hilft das nicht, entfernen Sie den Konnektor und legen ihn wie in `STUFE0_TEST.md`, Teil A, neu an. Auch dann bleibt der Schlüssel derselbe.
6. Fragt claude.ai je Werkzeug nach einer Erlaubnis (zum Beispiel „Immer erlauben“ oder „Jedes Mal fragen“), stellen Sie die drei lesenden Werkzeuge auf „Immer erlauben“. Die fünf schreibenden (`knoten_anlegen`, `knoten_ergaenzen`, `verbindung_setzen`, `claude_dokument_ablegen`, `eingang_abschliessen`) lassen Sie in den ersten Wochen auf „Jedes Mal fragen“. Dann bestätigen Sie jedes Schreiben zusätzlich mit einem Tipp.

Bitte an Claude melden: Wie viele Werkzeuge stehen in der Liste? Mussten Sie trennen oder neu anlegen?

## Teil C: Eine Idee einsprechen (am Handy)

1. Öffnen Sie das Projekt **Wissensmanagement** in der Claude-App. Alternativ öffnen Sie `https://entwurfsforschung.de/intern/wissen/` und tippen oben auf **Idee erzählen**.
2. Starten Sie einen neuen Chat. Prüfen Sie im Werkzeugmenü des Eingabefelds, ob der Konnektor eingeschaltet ist.
3. Erwartet: Claude ruft zu Beginn `wissen_ueberblick` auf.
4. Sprechen Sie mit der Diktierfunktion eine Idee ein, die mit einem vorhandenen Knoten zu tun hat. Nennen Sie ruhig ein Stichwort aus diesem Knoten.
5. Erwartet: Claude fasst das Gesagte in zwei bis drei Sätzen zusammen und stellt höchstens zwei Rückfragen. Beantworten Sie sie. Sagen Sie „fertig“, wenn Sie nichts mehr ergänzen wollen.
6. Erwartet: Claude zeigt einen Entwurf mit Titel, Typ, Tags, Zusammenfassung und mindestens einer Verbindung zu dem vorhandenen Knoten, jeweils mit einer Begründung in einem Satz.
7. Prüfen Sie, ob die Zusammenfassung nur enthält, was Sie gesagt haben. Wünschen Sie Änderungen, sagen Sie es. Claude zeigt den Entwurf dann neu.
8. Sagen Sie „ja“.
9. Erwartet: Claude ruft `knoten_anlegen` auf und gibt danach einen Link aus, der mit `https://entwurfsforschung.de/intern/wissen/#k=` beginnt.
10. Tippen Sie auf den Link.

Bitte an Claude melden: Hat Claude zu Beginn `wissen_ueberblick` aufgerufen? Wie viele Rückfragen kamen auf einmal? Hat Claude vor dem Ja schon etwas angelegt? Kam der Link? Bei Fehlern den Wortlaut oder einen Screenshot.

## Teil D: Knoten prüfen (am Handy oder am Rechner)

1. Der Link öffnet die Knotenseite des neuen Knotens. Falls der Browser nach der Anmeldung fragt, melden Sie sich wie gewohnt an.
2. Tab **Notiz**: Steht die Zusammenfassung so da wie im Entwurf? Stimmen Titel, Typ und Tags?
3. Verbindungen: Steht der vorhandene Knoten mit der Begründung aus dem Entwurf in der Liste der Verbindungen?
4. Öffnen Sie das **Netz**. Die neue Verbindung erscheint in der Akzentfarbe, nicht grau wie Ihre eigenen Verbindungen.
5. Tab **Gespräch**: Stehen Ihre Beiträge dort wörtlich, die Rückfragen von Claude knapp?

6. Wollen Sie im selben Chat noch etwas ändern, sagen Sie es. Erwartet: Claude legt keinen zweiten Knoten an. Es bietet an, die Änderung mit `knoten_ergaenzen` anzuhängen. Versucht es doch ein zweites `knoten_anlegen` mit anderem Text, lehnt der Konnektor ab: „Ein Knoten mit diesem Titel wurde gerade angelegt …“.

Bitte an Claude melden: Was stimmt, was fehlt oder ist falsch (je Punkt 2 bis 6)? Gern mit Screenshot.

## Teil E: Melden

Schreiben Sie Claude Code kurz:

- die Antworten aus Teil A bis D,
- die ungefähre Uhrzeit des Diktats,
- den Titel des neuen Knotens.

Claude Code liest danach in einer einzigen SSH-Verbindung die letzten Zeilen von `konnektor.log` und `protokoll.jsonl` auf dem Server. Erwartet wird ein Aufruf von `knoten_anlegen` mit `status 200` aus der Claude-App und im Protokoll ein Eintrag `anlegen` mit der Quelle `konnektor`. Danach liest Claude Code den neuen Knoten über den Konnektor und prüft Verbindung und Gesprächstab.
