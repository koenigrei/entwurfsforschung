# Rechengerät einrichten: Anleitung für die Claude-Sitzung auf diesem Rechner

Stand 12.12.2026. Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0

## Worum es geht

Auf entwurfsforschung.de läuft ein Rechendienst für KREMLAS (Grundrisse mit OR-Tools CP-SAT): `dienst/cpsat/api.php` bei Host Europe. Dort steht nur etwa ein Prozessorkern zur Verfügung. Dieser Rechner soll künftig die Aufträge mit mehreren Kernen rechnen.

- **Abholen:** Ein kleines Programm (`geraet.py`) fragt den Dienst laufend nach Aufträgen, rechnet sie mit `cpsat.py` und liefert die Lösung zurück.
- **Nur ausgehend:** Es nutzt ausschließlich ausgehendes HTTPS. Am Router wird nichts freigegeben.
- **Rückfall:** Ist dieser Rechner aus oder gestört, rechnet der Server die Aufträge wie bisher selbst. Für die Nutzer ändert sich dann nur die Geschwindigkeit.
- **Testphase:** Bis Reinhard es freigibt, bekommt das Gerät nur Testaufträge, also Aufträge mit einem Testschlüssel. Danach schaltet Reinhards Sitzung es auf dem Server für alle frei (Datei `GERAET_FUER_ALLE`).

Die Server-Seite ist schon fertig und getestet: 34 Prüfungen auf dem Server, dazu ein Probelauf von `geraet.py` unter Windows. Hier geht es nur um die Einrichtung dieses Rechners.

## Regeln für diese Sitzung

1. **Den Schlüssel nie anzeigen.** Gib den Inhalt von `C:\Rechendienst\geheim\schluessel.txt` nie aus, kopiere ihn nirgendwohin und schicke ihn an niemanden. Weitergegeben wird nur die Zeile aus `C:\Rechendienst\protokoll\geraete_zeile.txt`. Sie enthält nur einen Prüfwert (SHA-256) und ist nicht geheim.
2. **Kein Zugriff auf den Webspace.** Diese Sitzung hat keinen Zugang zu Host Europe und braucht keinen. Alles, was auf dem Server zu tun ist, erledigt Reinhards Claude-Sitzung auf seinem Arbeitsrechner.
3. **Administrator-Schritte macht der Nutzer.** Nur `einrichten_admin.ps1` braucht Administratorrechte. Du startest es über ein UAC-Fenster, und Reinhard bestätigt dort selbst.
4. **Nichts sonst ändern.** Keine Sicherheitseinstellungen abschalten (Defender, Firewall, UAC) und keine weitere Software installieren, außer Python über das Skript.
5. **Bei Fehlern erst berichten.** Läuft etwas anders als hier beschrieben, beschreibe es Reinhard. Bau keine eigenen Umwege.

## Inhalt dieser Mappe

| Datei | Zweck |
|---|---|
| `einrichten_admin.ps1` | richtet alles ein (Administrator), darf mehrfach laufen |
| `status.ps1` | zeigt Zustand und Protokoll (ohne Administratorrechte) |
| `programm/geraet.py` | Abholprogramm (nur Python-Standardbibliothek) |
| `programm/cpsat.py` | Löser, dieselbe Fassung wie auf dem Server (md5 `dfb8724c99f6908306f060a9a82b9cce`) |

## Schritte

### 1. Rechner ansehen
```powershell
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
"{0:N0} GB RAM" -f ((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
(Get-CimInstance Win32_OperatingSystem).Caption
Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object Name, InterfaceDescription, LinkSpeed
```
Berichte Reinhard die Werte. WLAN geht auch, Kabel ist stabiler.

### 2. Einrichtungsskript starten (Reinhard bestätigt das UAC-Fenster)
Der Gerätename ist `heim1`, außer Reinhard wünscht einen anderen. Erlaubt sind Kleinbuchstaben, Ziffern, `-` und `_`.
```powershell
$m = (Get-Location).Path   # diese Mappe
Start-Process powershell -Verb RunAs -Wait -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$m\einrichten_admin.ps1`" -Name heim1"
Get-Content "$m\einrichten_protokoll.txt" -Tail 60
```
Das Skript schreibt alles in `einrichten_protokoll.txt` in dieser Mappe. Prüfe danach:
- Endet das Protokoll mit „Fertig“, ohne „ABBRUCH“?
- Zeigt die Prüfung bei Python, OR-Tools, cpsat.py und Schlüssel jeweils „ok“? Bei der Verbindung ist **HTTP 403 noch richtig**, weil der Schlüssel auf dem Server noch fehlt.
- Läuft die Aufgabe „Rechendienst entwurfsforschung“ („Running“)?

### 3. Zeile an Reinhard geben
```powershell
Get-Content C:\Rechendienst\protokoll\geraete_zeile.txt
```
Reinhard gibt diese Zeile (`heim1 <64 Hex-Zeichen>`) seiner Claude-Sitzung auf dem Arbeitsrechner. Die trägt sie auf dem Server in `~/cpsat_dienst/geraete` ein.

### 4. Verbindung prüfen (nach dem Eintrag auf dem Server)
Das Programm versucht es selbst weiter, höchstens eine Minute Pause zwischen den Versuchen.
```powershell
powershell -ExecutionPolicy Bypass -File C:\Rechendienst\status.ps1
```
Das Protokoll soll danach keine Zeilen mit „HTTP 403“ mehr zeigen. Kommen Testaufträge, erscheinen Zeilen wie `…: geholt (8 Räume …)` und `…: optimal in 3.1 s …, abgegeben HTTP 200`.

### 5. Test mit Reinhards Sitzung
Reinhards Sitzung schickt Testaufträge und meldet, ob sie hier gerechnet wurden. Dann zieht Reinhard das Netzkabel (oder trennt das WLAN): Der Server muss übernehmen. Danach Kabel wieder einstecken, und das Gerät meldet sich von selbst zurück. Hier musst du nur das Protokoll ansehen und berichten.

### 6. Noch von Hand (Reinhard)
- **BIOS/UEFI:** „Restore on AC Power Loss“ bzw. „AC Back“ auf *Power On*, damit der Rechner nach einem Stromausfall wieder startet.
- **Windows Update:** Unter *Einstellungen → Windows Update → Erweiterte Optionen → Nutzungszeit* tagsüber einstellen. Neustarts passieren dann nachts, und der Dienst startet von selbst wieder.

## Fehlerbilder

| Im Protokoll | Bedeutung |
|---|---|
| `HTTP 403 {'fehler': 'geraet'}` | Schlüssel auf dem Server noch nicht eingetragen oder falsch: Zeile aus Schritt 3 erneut an Reinhard. |
| `HTTP 403 {}` oder HTML | Cloudflare blockt die Anfrage: Reinhard Bescheid geben. |
| `Holen fehlgeschlagen: <urlopen error …>` | Kein Netz: Das Programm versucht es weiter, nichts tun. |
| `…: Fehler nach … s: cpsat.py Rückgabe …` | Die Rechnung ist gescheitert, der Server übernimmt: die Zeile an Reinhard weitergeben. |
| Aufgabe nicht „Running“, `LastTaskResult` ≠ 0 / 267009 | `status.ps1` zeigen; das Skript aus Schritt 2 erneut laufen lassen. |

## Wartung

- **Neue Programmfassung:** Reinhards Sitzung legt die neuen Dateien in `programm/` dieser Mappe. Dann Schritt 2 wiederholen. Schlüssel und `einstellungen.json` bleiben dabei erhalten.
- **Leistung anpassen:** In `C:\Rechendienst\einstellungen.json` stehen `auftraege_zugleich` und `worker_je_auftrag`; zum Ändern braucht es Administratorrechte. Danach die Aufgabe neu starten: `Stop-ScheduledTask` und `Start-ScheduledTask "Rechendienst entwurfsforschung"`.
- **Pausieren:** `Disable-ScheduledTask "Rechendienst entwurfsforschung"` und `Stop-ScheduledTask …` (Administrator). Der Server rechnet dann wieder allein.
- **Entfernen:** Aufgabe löschen (`Unregister-ScheduledTask`), Nutzer `rechner` löschen (`Remove-LocalUser rechner`), Ordner `C:\Rechendienst` löschen. Reinhards Sitzung streicht die Zeile auf dem Server.
