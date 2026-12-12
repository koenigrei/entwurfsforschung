# Zustand des Rechengeräts anzeigen (ohne Administratorrechte):  powershell -ExecutionPolicy Bypass -File C:\Rechendienst\status.ps1
# Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 12.12.2026 · CC BY 4.0
param([int]$Zeilen = 25)
$Ziel = 'C:\Rechendienst'
$AufgabeName = 'Rechendienst entwurfsforschung'
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
$a = Get-ScheduledTask -TaskName $AufgabeName -ErrorAction SilentlyContinue
if ($a) {
    $i = Get-ScheduledTaskInfo -TaskName $AufgabeName
    Write-Host "Aufgabe: $($a.State), letzter Start $($i.LastRunTime), Ergebnis $($i.LastTaskResult) (267009 = läuft gerade)"
} elseif ($admin) { Write-Host 'Aufgabe fehlt: einrichten_admin.ps1 ausführen.' }
else { Write-Host 'Aufgabe: nur mit Administratorrechten sichtbar (sie gehört dem Nutzer rechner). Zustand siehe Alter der letzten Protokollzeile.' }
$p = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'")
if ($admin) {
    Write-Host "Python-Prozesse des Dienstes: $(@($p | Where-Object { $_.CommandLine -match 'geraet\.py' }).Count) Abholer, $(@($p | Where-Object { $_.CommandLine -match 'cpsat\.py' }).Count) Rechnungen"
} else {
    # ohne Erhöhung ist CommandLine fremder Prozesse leer; Python-Prozesse ohne Befehlszeile gehören meist dem Dienst
    $fremd = @($p | Where-Object { -not $_.CommandLine }).Count
    Write-Host "Python-Prozesse anderer Nutzer: $fremd (1 = wartet, mehr = rechnet; genau nur mit Administratorrechten)"
}
if (Test-Path "$Ziel\einstellungen.json") { Write-Host "Einstellungen: $((Get-Content "$Ziel\einstellungen.json" -Raw | ConvertFrom-Json | Select-Object name, auftraege_zugleich, worker_je_auftrag, param | ConvertTo-Json -Compress))" }
if (Test-Path "$Ziel\protokoll\geraete_zeile.txt") { Write-Host "Zeile für den Server: $(Get-Content "$Ziel\protokoll\geraete_zeile.txt")" }
$log = "$Ziel\protokoll\geraet.log"
if (Test-Path $log) {
    $t = Get-Content $log -Tail 2000 -Encoding UTF8
    $letzte = (Get-Item $log).LastWriteTime
    $alter = [int]((Get-Date) - $letzte).TotalMinutes
    Write-Host "Letzte Protokollzeile vor $alter min ($letzte)"
    $heute = Get-Date -Format 'yyyy-MM-dd'
    $n = @($t | Where-Object { $_ -like "$heute*abgegeben HTTP 200*" }).Count
    Write-Host "Heute abgegeben: $n"
    Write-Host "--- letzte $Zeilen Zeilen von $log ---"
    $t | Select-Object -Last $Zeilen
} else { Write-Host 'Noch kein Protokoll.' }
