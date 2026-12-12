# Rechengerät für entwurfsforschung.de einrichten (Windows 10/11). Als Administrator ausführen:
#   powershell -ExecutionPolicy Bypass -File einrichten_admin.ps1 -Name heim1
# Darf mehrfach laufen (Aktualisierung): vorhandener Schlüssel und vorhandene einstellungen.json bleiben erhalten.
#
# Was es tut:
#   1. Energieoptionen: am Netz nie schlafen oder in den Ruhezustand gehen
#   2. Python 3.12 für alle Nutzer (winget), venv mit OR-Tools unter C:\Rechendienst\venv
#   3. Programm nach C:\Rechendienst\programm (geraet.py, cpsat.py), einstellungen.json nach Kernzahl
#   4. Eigener Standardnutzer „rechner“ ohne Administratorrechte, mit zufälligem Passwort, das niemand kennt;
#      auf dem Anmeldebildschirm ausgeblendet
#   5. Rechte: rechner darf das Programm lesen und nur in arbeit\ und protokoll\ schreiben; geheim\ lesen nur rechner und Administratoren
#   6. Geräteschlüssel in geheim\schluessel.txt; die Zeile für den Server (nur Prüfwert, nicht geheim) in protokoll\geraete_zeile.txt
#   7. Geplante Aufgabe „Rechendienst entwurfsforschung“: startet 1 min nach dem Hochfahren als rechner, auch ohne Anmeldung,
#      startet nach einem Absturz neu
# Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 12.12.2026 · CC BY 4.0

#Requires -RunAsAdministrator
param(
    [string]$Name = 'heim1',
    [int]$Auftraege = 0,   # 0 = nach Kernzahl
    [int]$Worker = 0       # 0 = nach Kernzahl
)
$ErrorActionPreference = 'Stop'
$Mappe = $PSScriptRoot
$Ziel = 'C:\Rechendienst'
$Nutzer = 'rechner'
$AufgabeName = 'Rechendienst entwurfsforschung'
$Py = 'C:\Program Files\Python312\python.exe'
$OrTools = 'ortools==9.15.6755'   # wie auf dem Server (Host Europe)

[Console]::OutputEncoding = [Text.Encoding]::UTF8   # Python schreibt mit -X utf8
Start-Transcript -Path (Join-Path $Mappe 'einrichten_protokoll.txt') -Force | Out-Null
function Schritt($t) { Write-Host ''; Write-Host "== $t" -ForegroundColor Cyan }
function Nativ($exe, [string[]]$argumente) {
    $alt = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    & $exe @argumente | Out-Host   # Ausgabe anzeigen, nicht als Rückgabewert
    $code = $LASTEXITCODE; $ErrorActionPreference = $alt
    return $code
}

try {
    if ($Name -notmatch '^[a-z0-9_-]{1,32}$') { throw "Name '$Name': nur Kleinbuchstaben, Ziffern, _ und -" }

    Schritt '1 Energieoptionen'
    powercfg /change standby-timeout-ac 0
    powercfg /change hibernate-timeout-ac 0
    # Laptop: Deckel zu am Netz = nichts tun; unbeaufsichtigtes Wiedereinschlafen am Netz aus
    $alt = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 2>$null | Out-Null
    powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP 7bc4a2f9-d8fc-4469-b07b-33eb785aaca0 0 2>$null | Out-Null
    powercfg /setactive SCHEME_CURRENT 2>$null | Out-Null
    $ErrorActionPreference = $alt
    Write-Host 'Am Netz: kein Energiesparmodus, kein Ruhezustand, Deckel zu = nichts tun (gilt für den aktiven Energiesparplan).'

    Schritt '2 Python und OR-Tools'
    if (-not (Test-Path $Py)) {
        Write-Host 'Python 3.12 fehlt, installiere für alle Nutzer (winget) ...'
        $c = Nativ 'winget' @('install', '--id', 'Python.Python.3.12', '--scope', 'machine', '--silent', '--accept-package-agreements', '--accept-source-agreements')
        if (-not (Test-Path $Py)) { throw "Python 3.12 nicht unter $Py (winget Rückgabe $c). Von python.org installieren: 'Install for all users' anhaken." }
    }
    Write-Host "Python: $Py"
    New-Item -ItemType Directory -Force "$Ziel\programm", "$Ziel\arbeit", "$Ziel\protokoll", "$Ziel\geheim" | Out-Null
    if (-not (Test-Path "$Ziel\venv\Scripts\python.exe")) {
        $c = Nativ $Py @('-m', 'venv', "$Ziel\venv"); if ($c) { throw "venv: Rückgabe $c" }
    }
    $VPy = "$Ziel\venv\Scripts\python.exe"
    Nativ $VPy @('-m', 'pip', 'install', '--upgrade', 'pip', '--quiet', '--disable-pip-version-check') | Out-Null
    $c = Nativ $VPy @('-m', 'pip', 'install', $OrTools, '--quiet', '--disable-pip-version-check')
    if ($c) {
        Write-Warning "$OrTools nicht verfügbar, nehme die neueste Fassung (Ergebnisse können minimal vom Server abweichen)"
        $c = Nativ $VPy @('-m', 'pip', 'install', 'ortools', '--quiet', '--disable-pip-version-check'); if ($c) { throw "pip ortools: Rückgabe $c" }
    }
    Nativ $VPy @('-c', 'import ortools; print(ortools.__version__)') | Out-Null
    # Windows soll den Löser als Hintergrundprozess nicht drosseln (EcoQoS); geraet.py schaltet es zusätzlich selbst ab
    foreach ($exe in @($Py, $VPy)) { Nativ 'powercfg' @('/powerthrottling', 'disable', '/path', $exe) | Out-Null }
    Write-Host 'Energiedrosselung für Python abgeschaltet.'

    Schritt '3 Programm und Einstellungen'
    Copy-Item "$Mappe\programm\geraet.py", "$Mappe\programm\cpsat.py" "$Ziel\programm\" -Force
    Copy-Item "$Mappe\status.ps1" "$Ziel\status.ps1" -Force
    $kerne = (Get-CimInstance Win32_Processor | Measure-Object -Property NumberOfLogicalProcessors -Sum).Sum
    $ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
    Write-Host "Logische Kerne: $kerne, RAM: $ram GB"
    $nutzbar = [math]::Max(1, $kerne - 2)   # zwei Kerne Reserve für Windows
    if ($Auftraege -le 0) { $Auftraege = $(if ($nutzbar -ge 8) { 2 } else { 1 }) }
    if ($Worker -le 0) { $Worker = [math]::Max(1, [math]::Min(8, [math]::Floor($nutzbar / $Auftraege))) }
    $EDatei = "$Ziel\einstellungen.json"
    if (Test-Path $EDatei) {
        Write-Host "einstellungen.json bleibt wie sie ist: $EDatei"
    } else {
        $e = [ordered]@{
            url = 'https://entwurfsforschung.de/dienst/cpsat/api.php'
            name = $Name
            schluessel_datei = "$Ziel\geheim\schluessel.txt"
            cpsat = "$Ziel\programm\cpsat.py"
            arbeit = "$Ziel\arbeit"
            protokoll = "$Ziel\protokoll\geraet.log"
            auftraege_zugleich = [int]$Auftraege
            worker_je_auftrag = [int]$Worker
            param = @('linearization_level:0')   # Messung 12.12.: mit 7 Workern am schnellsten
            raster = 0.1
            rueckfall = 'raster=0.05,ueberstand=0.1'
        }
        $e | ConvertTo-Json | Set-Content -Path $EDatei -Encoding utf8
        Write-Host "einstellungen.json angelegt: $Auftraege Aufträge zugleich × $Worker Worker"
    }

    Schritt '4 Nutzer rechner'
    $b = New-Object byte[] 24
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
    $pw = [Convert]::ToBase64String($b) + 'Aa1!'   # niemand kennt es; die Aufgabe speichert es selbst
    $sec = ConvertTo-SecureString $pw -AsPlainText -Force
    if (Get-LocalUser -Name $Nutzer -ErrorAction SilentlyContinue) {
        Set-LocalUser -Name $Nutzer -Password $sec -PasswordNeverExpires $true
        Write-Host 'Nutzer rechner gibt es schon; neues zufälliges Passwort gesetzt.'
    } else {
        New-LocalUser -Name $Nutzer -Password $sec -FullName 'Rechendienst' -Description 'Rechnet Aufträge für entwurfsforschung.de' -PasswordNeverExpires -UserMayNotChangePassword | Out-Null
        Write-Host 'Nutzer rechner angelegt.'
    }
    try { Add-LocalGroupMember -SID 'S-1-5-32-545' -Member $Nutzer -ErrorAction Stop } catch { }   # Gruppe Benutzer, keine Administratorrechte
    # Recht „Als Batchauftrag anmelden“ nur für rechner. Register-ScheduledTask vergibt es nicht
    # zuverlässig (heim1, Build 26300: Ereignis 4625, Status 0xC000015B, Aufgabe startete nie).
    Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class LsaRecht {
    [StructLayout(LayoutKind.Sequential)] public struct LSA_UNICODE_STRING { public ushort Length; public ushort MaximumLength; public IntPtr Buffer; }
    [StructLayout(LayoutKind.Sequential)] public struct LSA_OBJECT_ATTRIBUTES { public int Length; public IntPtr RootDirectory; public IntPtr ObjectName; public uint Attributes; public IntPtr SecurityDescriptor; public IntPtr SecurityQualityOfService; }
    [DllImport("advapi32.dll")] static extern uint LsaOpenPolicy(IntPtr SystemName, ref LSA_OBJECT_ATTRIBUTES ObjectAttributes, uint DesiredAccess, out IntPtr PolicyHandle);
    [DllImport("advapi32.dll")] static extern uint LsaAddAccountRights(IntPtr PolicyHandle, byte[] AccountSid, LSA_UNICODE_STRING[] UserRights, uint CountOfRights);
    [DllImport("advapi32.dll")] static extern uint LsaClose(IntPtr PolicyHandle);
    [DllImport("advapi32.dll")] static extern int LsaNtStatusToWinError(uint Status);
    public static int Hinzufuegen(byte[] sid, string recht) {
        var oa = new LSA_OBJECT_ATTRIBUTES(); oa.Length = Marshal.SizeOf(typeof(LSA_OBJECT_ATTRIBUTES)); IntPtr h;
        uint st = LsaOpenPolicy(IntPtr.Zero, ref oa, 0x00000810, out h);   // POLICY_LOOKUP_NAMES | POLICY_CREATE_ACCOUNT
        if (st != 0) return LsaNtStatusToWinError(st);
        var s = new LSA_UNICODE_STRING(); s.Buffer = Marshal.StringToHGlobalUni(recht);
        s.Length = (ushort)(recht.Length * 2); s.MaximumLength = (ushort)((recht.Length + 1) * 2);
        st = LsaAddAccountRights(h, sid, new[] { s }, 1); Marshal.FreeHGlobal(s.Buffer); LsaClose(h);
        return LsaNtStatusToWinError(st);
    }
}
'@
    $sid = (New-Object Security.Principal.NTAccount($Nutzer)).Translate([Security.Principal.SecurityIdentifier])
    $sb = New-Object byte[] $sid.BinaryLength; $sid.GetBinaryForm($sb, 0)
    $r = [LsaRecht]::Hinzufuegen($sb, 'SeBatchLogonRight')
    if ($r) { throw "Recht 'Als Batchauftrag anmelden' für ${Nutzer}: Fehler $r" }
    Write-Host 'rechner darf sich als Batchauftrag anmelden (für die geplante Aufgabe).'
    $ul = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\SpecialAccounts\UserList'
    New-Item -Path $ul -Force | Out-Null
    New-ItemProperty -Path $ul -Name $Nutzer -Value 0 -PropertyType DWord -Force | Out-Null   # nicht auf dem Anmeldebildschirm

    Schritt '5 Schlüssel'
    & $VPy -I -X utf8 "$Ziel\programm\geraet.py" --schluessel-erzeugen "$Ziel\geheim\schluessel.txt" --name $Name | Tee-Object -Variable aus | Out-Host
    $zeile = ($aus | Select-Object -Last 1)
    if ($zeile -notmatch "^$Name [0-9a-f]{64}$") { throw "Schlüsselzeile unerwartet: $zeile" }
    Set-Content -Path "$Ziel\protokoll\geraete_zeile.txt" -Value $zeile -Encoding ascii

    Schritt '6 Rechte'
    $ich = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    icacls $Ziel /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' "${Nutzer}:(OI)(CI)RX" "${ich}:(OI)(CI)RX" | Out-Null
    icacls "$Ziel\arbeit" /grant "${Nutzer}:(OI)(CI)M" | Out-Null
    icacls "$Ziel\protokoll" /grant "${Nutzer}:(OI)(CI)M" | Out-Null
    icacls "$Ziel\geheim" /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' "${Nutzer}:(OI)(CI)R" | Out-Null
    Write-Host "rechner: Programm lesen, arbeit\ und protokoll\ schreiben, geheim\ lesen. $ich darf alles lesen außer geheim\."

    Schritt '7 Prüfung'
    $c = Nativ $VPy @('-I', '-X', 'utf8', "$Ziel\programm\geraet.py", '--einstellungen', $EDatei, '--pruefen')
    Write-Host "(Ein FEHLER bei der Verbindung mit HTTP 403 ist richtig, solange der Schlüssel noch nicht auf dem Server eingetragen ist.)"

    Schritt '8 Geplante Aufgabe'
    $aktion = New-ScheduledTaskAction -Execute $VPy -Argument "-I -X utf8 `"$Ziel\programm\geraet.py`" --einstellungen `"$EDatei`"" -WorkingDirectory $Ziel
    $ausloeser = New-ScheduledTaskTrigger -AtStartup
    $ausloeser.Delay = 'PT1M'
    $einst = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
        -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew
    Stop-ScheduledTask -TaskName $AufgabeName -ErrorAction SilentlyContinue
    Register-ScheduledTask -TaskName $AufgabeName -Action $aktion -Trigger $ausloeser -Settings $einst -User "$env:COMPUTERNAME\$Nutzer" -Password $pw `
        -RunLevel Limited -Description 'Holt Rechenaufträge (CP-SAT) bei entwurfsforschung.de ab; siehe C:\Rechendienst' -Force | Out-Null
    $pw = $null; $sec = $null
    Start-ScheduledTask -TaskName $AufgabeName
    $zustand = ''
    for ($i = 0; $i -lt 15; $i++) {
        Start-Sleep -Seconds 2
        $zustand = "$((Get-ScheduledTask -TaskName $AufgabeName).State)"
        if ($zustand -eq 'Running') { break }
    }
    $info = Get-ScheduledTaskInfo -TaskName $AufgabeName
    Write-Host "Aufgabe: $zustand, letzter Start $($info.LastRunTime), Ergebnis $($info.LastTaskResult)"
    if (Test-Path "$Ziel\protokoll\geraet.log") { Get-Content "$Ziel\protokoll\geraet.log" -Tail 5 -Encoding UTF8 }
    if ($zustand -ne 'Running') {
        throw ("Die Aufgabe läuft nach 30 s nicht (Zustand $zustand, Ergebnis $($info.LastTaskResult)). " +
               "Ereignisanzeige > Windows-Protokolle > Sicherheit: Ereignis 4625 mit Status 0xC000015B heißt, rechner fehlt das Recht 'Als Batchauftrag anmelden'.")
    }

    Schritt 'Fertig'
    Write-Host 'Diese Zeile an Reinhards Claude-Sitzung geben (Prüfwert, nicht geheim):' -ForegroundColor Yellow
    Write-Host "    $zeile" -ForegroundColor Yellow
    Write-Host 'Noch von Hand: BIOS „Restore on AC Power Loss“ = Power On; Windows Update → Nutzungszeit setzen.'
} catch {
    Write-Host ''
    Write-Host "ABBRUCH: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host $_.ScriptStackTrace
} finally {
    Stop-Transcript | Out-Null
}
