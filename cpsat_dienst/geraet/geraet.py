"""Rechengerät für den CP-SAT-Dienst von entwurfsforschung.de (KREMLAS, Grundrissstudie).

Holt Aufträge bei dienst/cpsat/api.php ab, rechnet sie mit cpsat.py (OR-Tools CP-SAT, mehrere Worker) und liefert die
Lösung zurück. Nur ausgehendes HTTPS; am Router muss nichts freigegeben werden. Fällt das Gerät aus, rechnet der Server
die Aufträge selbst (siehe api.php, Abschnitt Rechengeräte).

    python -I geraet.py --einstellungen einstellungen.json                  Dienst (läuft endlos)
    python -I geraet.py --einstellungen einstellungen.json --pruefen        Python, OR-Tools, cpsat.py, Verbindung prüfen
    python -I geraet.py --einstellungen einstellungen.json --einmal         einen Auftrag rechnen, dann Ende (Test)
    python -I geraet.py --schluessel-erzeugen <datei> --name <name>         Schlüssel anlegen; gibt die Zeile für ~/cpsat_dienst/geraete aus

Nur Standardbibliothek; cpsat.py braucht ortools. Läuft unter Windows und Linux.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 12.12.2026 · CC BY 4.0
"""
import argparse
import hashlib
import json
import logging
import logging.handlers
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

VERSION = '2026-12-15'
LOG = logging.getLogger('geraet')

VOREINSTELLUNGEN = {
    'url': 'https://entwurfsforschung.de/dienst/cpsat/api.php',
    'name': 'geraet',
    'schluessel_datei': 'schluessel.txt',
    'cpsat': 'cpsat.py',
    'arbeit': 'arbeit',
    'protokoll': 'protokoll/geraet.log',
    'auftraege_zugleich': 2,      # Aufträge, die das Gerät gleichzeitig rechnet
    'worker_je_auftrag': 4,       # CP-SAT-Worker je Auftrag (Runde E3d: 4 Worker, Prüfteil 93,6 → 97,3 %)
    'param': [],                  # weitere CP-SAT-Parameter, z. B. ["linearization_level:0"] (so rechnet der Server mit 1 Worker)
    'raster': 0.1,                # wie der Server (Runde E3h)
    'zeit_je_raum': 20,           # s je Raum ohne feste (Server 10); 15.12.2026: längeres Budget für große Aufgaben und Häuser
    'zeit_max': 600,              # s höchstens je Auftrag (Server 300), begrenzt durch die Frist des Servers
    'rueckfall': 'raster=0.05,ueberstand=0.1',
    'niedrige_prioritaet': True,
    'drosselung_aus': True,      # Windows: Energiedrosselung (EcoQoS) für Abholer und Löser abschalten
    'puls_s': 10,
    'warte_s': 10,
}


def einstellungen_laden(pfad):
    e = dict(VOREINSTELLUNGEN)
    p = Path(pfad).resolve()
    e.update(json.loads(p.read_text(encoding='utf-8-sig')))   # utf-8-sig: PowerShell 5.1 schreibt eine BOM
    for k in ('schluessel_datei', 'cpsat', 'arbeit', 'protokoll'):   # relative Pfade gelten ab dem Ordner der Einstellungen
        if not Path(e[k]).is_absolute():
            e[k] = str(p.parent / e[k])
    if not 1 <= int(e['auftraege_zugleich']) <= 16 or not 1 <= int(e['worker_je_auftrag']) <= 64:
        raise SystemExit('auftraege_zugleich (1–16) oder worker_je_auftrag (1–64) außerhalb des Bereichs')
    for p_kv in e['param']:   # nur Name:Wert aus Buchstaben, Ziffern und Punkt; landet als Argument von cpsat.py
        if not isinstance(p_kv, str) or not all(c.isalnum() or c in '_:.-' for c in p_kv) or ':' not in p_kv:
            raise SystemExit(f'param ungültig: {p_kv!r}')
    return e


def protokoll_einrichten(datei):
    Path(datei).parent.mkdir(parents=True, exist_ok=True)
    h = logging.handlers.RotatingFileHandler(datei, maxBytes=2_000_000, backupCount=5, encoding='utf-8')
    h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    LOG.addHandler(h)
    s = logging.StreamHandler(sys.stdout)
    s.setFormatter(logging.Formatter('%(asctime)s %(message)s', '%H:%M:%S'))
    LOG.addHandler(s)
    LOG.setLevel(logging.INFO)


# ---------------------------------------------------------------------- Windows: Energiedrosselung
# Windows 11 drosselt Prozesse ohne Fenster aus einer geplanten Aufgabe gern als Hintergrundprozesse
# (EcoQoS, niedriger Takt). Gemessen auf heim1 am 12.12.: derselbe Löser direkt 8–63 s, als Dienst 12–190 s.
# SetProcessInformation(ProcessPowerThrottling) mit StateMask 0 nimmt einen Prozess ausdrücklich aus.
# Der venv-Starter python.exe startet den echten Interpreter als Kindprozess, deshalb alle Nachkommen.
def _drossel_api():
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL('kernel32', use_last_error=True)

    class Zustand(ctypes.Structure):
        _fields_ = [('Version', wintypes.ULONG), ('ControlMask', wintypes.ULONG), ('StateMask', wintypes.ULONG)]

    class Eintrag(ctypes.Structure):
        _fields_ = [('dwSize', wintypes.DWORD), ('cntUsage', wintypes.DWORD), ('th32ProcessID', wintypes.DWORD),
                    ('th32DefaultHeapID', ctypes.c_size_t), ('th32ModuleID', wintypes.DWORD), ('cntThreads', wintypes.DWORD),
                    ('th32ParentProcessID', wintypes.DWORD), ('pcPriClassBase', wintypes.LONG), ('dwFlags', wintypes.DWORD),
                    ('szExeFile', wintypes.WCHAR * 260)]
    k.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.SetProcessInformation.restype = wintypes.BOOL
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.OpenProcess.restype = wintypes.HANDLE
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Eintrag)]
    return ctypes, k, Zustand, Eintrag


def drosselung_aus(pid=None):
    """Nimmt den Prozess pid (None = sich selbst) von der Energiedrosselung aus. True bei Erfolg."""
    if os.name != 'nt':
        return False
    try:
        ctypes, k, Zustand, _ = _drossel_api()
        z = Zustand(1, 0x1 | 0x4, 0)   # EXECUTION_SPEED | IGNORE_TIMER_RESOLUTION, beides aus
        h = k.GetCurrentProcess() if pid is None else k.OpenProcess(0x0200 | 0x1000, False, pid)
        if not h:
            return False
        try:
            return bool(k.SetProcessInformation(h, 4, ctypes.byref(z), ctypes.sizeof(z)))   # 4 = ProcessPowerThrottling
        finally:
            if pid is not None:
                k.CloseHandle(h)
    except Exception:
        return False


def nachkommen(pid):
    """PIDs aller Nachkommen von pid (Windows)."""
    if os.name != 'nt':
        return []
    try:
        ctypes, k, _, Eintrag = _drossel_api()
        snap = k.CreateToolhelp32Snapshot(0x2, 0)
        if not snap or snap == ctypes.c_void_p(-1).value:
            return []
        eltern = {}
        try:
            e = Eintrag(); e.dwSize = ctypes.sizeof(Eintrag)
            ok = k.Process32FirstW(snap, ctypes.byref(e))
            while ok:
                eltern[e.th32ProcessID] = e.th32ParentProcessID
                ok = k.Process32NextW(snap, ctypes.byref(e))
        finally:
            k.CloseHandle(snap)
        gefunden, neu = set(), {pid}
        while neu:
            neu = {c for c, v in eltern.items() if v in neu and c not in gefunden and c != pid}
            gefunden |= neu
        return sorted(gefunden)
    except Exception:
        return []


def baum_entdrosseln(p, ergebnis):
    """Löser-Prozess p und seine Nachkommen entdrosseln (auch den vom venv-Starter gestarteten Interpreter)."""
    erledigt = set()
    for warte in (0, 0.5, 1.5, 3):
        time.sleep(warte)
        for pid in [p.pid] + nachkommen(p.pid):
            if pid not in erledigt and drosselung_aus(pid):
                erledigt.add(pid)
        if p.poll() is not None:
            break
    ergebnis.append(len(erledigt))


class Dienst:
    def __init__(self, e):
        self.e = e
        self.schluessel = Path(e['schluessel_datei']).read_text(encoding='utf-8').strip()
        if len(self.schluessel) < 32:
            raise SystemExit('Schlüssel fehlt oder ist zu kurz: ' + e['schluessel_datei'])
        self.laufend = {}            # id → subprocess.Popen
        self.sperre = threading.Lock()
        self.ende = threading.Event()

    # ------------------------------------------------------------------ Verbindung
    def frage(self, aktion, koerper=None, timeout=30, **parameter):
        q = '&'.join(f'{k}={v}' for k, v in {'aktion': aktion, **parameter}.items())
        daten = json.dumps(koerper if koerper is not None else {}).encode('utf-8')
        r = urllib.request.Request(f"{self.e['url']}?{q}", data=daten, method='POST', headers={
            'Content-Type': 'application/json', 'X-Geraet-Schluessel': self.schluessel,
            'User-Agent': f'entwurfsforschung-rechengeraet/{VERSION}'})
        try:
            with urllib.request.urlopen(r, timeout=timeout) as a:
                return a.status, json.loads(a.read().decode('utf-8') or '{}')
        except urllib.error.HTTPError as f:
            try:
                return f.code, json.loads(f.read().decode('utf-8') or '{}')
            except ValueError:
                return f.code, {}

    # ------------------------------------------------------------------ Puls
    def puls_schleife(self):
        while not self.ende.wait(self.e['puls_s']):
            with self.sperre:
                ids = list(self.laufend)
            try:
                code, a = self.frage('puls', {'ids': ids}, timeout=20)
            except Exception as f:   # Netz weg: weiter versuchen; der Server übernimmt nach PULS_FRIST
                LOG.warning('Puls fehlgeschlagen: %s', f)
                continue
            if code != 200:
                LOG.warning('Puls: HTTP %s %s', code, a)
                continue
            for id_ in a.get('beenden', []):
                with self.sperre:
                    p = self.laufend.get(id_)
                if p and p.poll() is None:
                    LOG.info('%s: vom Server beendet (abgebrochen oder schon gelöst)', id_)
                    p.kill()

    # ------------------------------------------------------------------ Rechnen
    def befehl(self, fassade_m, frist, aussenlage=0):
        e = self.e
        # Löserzeit innerhalb der Frist des Servers: 15 s Reserve für Start von Python/OR-Tools und Abgabe (Windows braucht ~5 s)
        zeit_max = max(10, min(float(e['zeit_max']), frist - 15))
        b = [sys.executable, '-I', e['cpsat'], 'aufgabe.jsonl', 'loesung.jsonl', '--worker', str(int(e['worker_je_auftrag'])),
             '--raster', str(float(e['raster'])), '--zeit-max', str(zeit_max), '--zeit-min', str(min(30, zeit_max)),
             '--zeit-je-raum', str(float(e['zeit_je_raum']))]
        if e['rueckfall']:
            b += ['--rueckfall', e['rueckfall']]
        for p_kv in e['param']:
            b += ['--param', p_kv]
        if fassade_m and 0 < float(fassade_m) <= 3:
            b += ['--fassade', f'{float(fassade_m):.2f}']
            if aussenlage and 0 < float(aussenlage) <= 1:   # Regeln n (17.12.2026): Balkon mit der Längsseite an der Fassade, nur mit Fassade
                b += ['--aussenlage', f'{float(aussenlage):.2f}']
        return b

    def rechnen(self, auftrag):
        id_ = auftrag['id']
        ordner = Path(self.e['arbeit']) / id_
        t0 = time.monotonic()
        try:
            if not (isinstance(id_, str) and len(id_) == 20 and all(c in '0123456789abcdef' for c in id_)):
                raise ValueError('id')
            ordner.mkdir(parents=True, exist_ok=True)
            (ordner / 'aufgabe.jsonl').write_text(json.dumps(auftrag['aufgabe']) + '\n', encoding='utf-8')
            frist = max(10, min(630, int(auftrag.get('frist_s', 300))))
            flags = 0
            if os.name == 'nt':
                flags = subprocess.CREATE_NO_WINDOW | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if self.e['niedrige_prioritaet'] else 0)
            vor = (lambda: os.nice(10)) if os.name != 'nt' and self.e['niedrige_prioritaet'] else None
            with open(ordner / 'log.txt', 'w', encoding='utf-8') as log:
                p = subprocess.Popen(self.befehl(auftrag.get('fassade_m', 0), frist, auftrag.get('aussenlage', 0)), cwd=ordner, stdout=log, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL, creationflags=flags, preexec_fn=vor)
                with self.sperre:
                    self.laufend[id_] = p
                entdrosselt = []
                if os.name == 'nt' and self.e.get('drosselung_aus', True):
                    threading.Thread(target=baum_entdrosseln, args=(p, entdrosselt), daemon=True).start()
                try:
                    p.wait(timeout=frist - 5)
                except subprocess.TimeoutExpired:
                    p.kill(); p.wait()
            zeilen = (ordner / 'loesung.jsonl').read_text(encoding='utf-8').splitlines() if (ordner / 'loesung.jsonl').exists() else []
            if p.returncode != 0 or not zeilen:
                rest = (ordner / 'log.txt').read_text(encoding='utf-8', errors='replace')[-400:]
                raise RuntimeError(f'cpsat.py Rückgabe {p.returncode}, {len(zeilen)} Zeilen: {rest}')
            ergebnis = json.loads(zeilen[0])
            code, a = self.frage('abgeben', {'ergebnis': ergebnis}, id=id_)
            LOG.info('%s: %s in %.1f s (Löser %.1f s, entdrosselt %s), abgegeben HTTP %s %s', id_, ergebnis.get('status'), time.monotonic() - t0,
                     ergebnis.get('s', 0), entdrosselt[0] if entdrosselt else '-', code, '' if code == 200 else a)
        except Exception as f:
            LOG.warning('%s: Fehler nach %.1f s: %s', id_, time.monotonic() - t0, f)
            try:
                self.frage('abgeben', {'fehler': str(f)[:400]}, id=id_)
            except Exception as f2:
                LOG.warning('%s: Fehler konnte nicht gemeldet werden: %s', id_, f2)
        finally:
            with self.sperre:
                self.laufend.pop(id_, None)
            shutil.rmtree(ordner, ignore_errors=True)

    # ------------------------------------------------------------------ Schleife
    def laufen(self, einmal=False):
        if os.name == 'nt' and self.e.get('drosselung_aus', True):
            LOG.info('Energiedrosselung für den Abholer abgeschaltet: %s', drosselung_aus())
        LOG.info('Rechengerät %s (%s) startet: %s Aufträge zugleich × %s Worker, %s', self.e['name'], VERSION,
                 self.e['auftraege_zugleich'], self.e['worker_je_auftrag'], self.e['url'])
        threading.Thread(target=self.puls_schleife, daemon=True).start()
        warten = 1
        faeden = []
        while True:
            with self.sperre:
                frei = int(self.e['auftraege_zugleich']) - len(self.laufend)
            if frei <= 0:
                time.sleep(0.5)
                continue
            try:
                code, a = self.frage('holen', {'frei': frei}, timeout=self.e['warte_s'] + 20, warte=self.e['warte_s'])
            except Exception as f:
                LOG.warning('Holen fehlgeschlagen: %s (nächster Versuch in %s s)', f, warten)
                time.sleep(warten); warten = min(60, warten * 2)
                continue
            if code != 200:
                LOG.warning('Holen: HTTP %s %s (nächster Versuch in %s s)', code, a, warten)
                time.sleep(warten); warten = min(60, warten * 2)
                continue
            warten = 1
            if a.get('pause'):
                time.sleep(10)
                continue
            auftrag = a.get('auftrag')
            if not auftrag:
                continue
            LOG.info('%s: geholt (%s Räume, Fassade %s m, Außenlage %s)', auftrag.get('id'), len((auftrag.get('aufgabe') or {}).get('raeume', [])),
                     auftrag.get('fassade_m'), auftrag.get('aussenlage', 0))
            with self.sperre:
                self.laufend[auftrag['id']] = None   # Platz belegen, bevor der Faden startet
            t = threading.Thread(target=self.rechnen, args=(auftrag,), daemon=True)
            t.start(); faeden.append(t)
            if einmal:
                t.join()
                return


def pruefen(e):
    ok = True
    def zeige(gut, was):
        nonlocal ok
        print(('ok     ' if gut else 'FEHLER ') + was); ok = ok and gut
    zeige(sys.version_info >= (3, 9), f'Python {sys.version.split()[0]} ({sys.executable})')
    try:
        import ortools
        zeige(True, f'OR-Tools {ortools.__version__}')
    except ImportError:
        zeige(False, 'OR-Tools fehlt (pip install ortools)')
    cp = Path(e['cpsat'])
    zeige(cp.exists(), f'cpsat.py {cp}' + (f' md5 {hashlib.md5(cp.read_bytes()).hexdigest()}' if cp.exists() else ''))
    zeige(Path(e['schluessel_datei']).exists(), f"Schlüssel {e['schluessel_datei']}")
    for k in ('arbeit',):
        try:
            Path(e[k]).mkdir(parents=True, exist_ok=True)
            t = Path(e[k]) / '_probe'; t.write_text('x'); t.unlink()
            zeige(True, f'{k} beschreibbar: {e[k]}')
        except OSError as f:
            zeige(False, f'{k} nicht beschreibbar: {f}')
    print(f"       Kerne: {os.cpu_count()}, eingestellt {e['auftraege_zugleich']} × {e['worker_je_auftrag']} Worker")
    if Path(e['schluessel_datei']).exists():
        try:
            code, a = Dienst(e).frage('puls', {'ids': []}, timeout=20)
            zeige(code == 200, f'Verbindung zu {e["url"]}: HTTP {code} {a}' + ('' if code != 403 else ' (Schlüssel auf dem Server noch nicht eingetragen)'))
        except Exception as f:
            zeige(False, f'Verbindung zu {e["url"]}: {f}')
    return ok


def schluessel_erzeugen(datei, name):
    if not name or not all(c.isalnum() or c in '_-' for c in name) or name.lower() != name or len(name) > 32:
        raise SystemExit('Name: nur Kleinbuchstaben, Ziffern, _ und -, höchstens 32 Zeichen')
    p = Path(datei)
    if p.exists():
        s = p.read_text(encoding='utf-8').strip()
        print('Schlüssel gibt es schon, er bleibt:', p)
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        s = secrets.token_hex(32)
        p.write_text(s + '\n', encoding='utf-8')
        print('Schlüssel angelegt:', p)
    print('Zeile für ~/cpsat_dienst/geraete (nicht geheim):')
    print(f'{name} {hashlib.sha256(s.encode("utf-8")).hexdigest()}')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--einstellungen')
    ap.add_argument('--pruefen', action='store_true')
    ap.add_argument('--einmal', action='store_true')
    ap.add_argument('--schluessel-erzeugen', metavar='DATEI')
    ap.add_argument('--name')
    a = ap.parse_args()
    if a.schluessel_erzeugen:
        return schluessel_erzeugen(a.schluessel_erzeugen, a.name)
    if not a.einstellungen:
        ap.error('--einstellungen fehlt')
    e = einstellungen_laden(a.einstellungen)
    if a.pruefen:
        sys.exit(0 if pruefen(e) else 1)
    protokoll_einrichten(e['protokoll'])
    while True:   # nie ganz aufhören; die Aufgabenplanung startet zusätzlich neu, falls der Prozess stirbt
        try:
            Dienst(e).laufen(einmal=a.einmal)
            if a.einmal:
                return
        except SystemExit:
            raise
        except Exception:
            LOG.exception('Unerwarteter Fehler, Neustart in 30 s')
            time.sleep(30)


if __name__ == '__main__':
    main()
