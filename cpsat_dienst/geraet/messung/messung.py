"""Vergleichsmessung CP-SAT auf dem Rechengerät: welche Einstellung ist am schnellsten?

Aufruf (als koeni, ohne Administratorrechte, Dienst darf weiterlaufen):
    C:\\Rechendienst\\venv\\Scripts\\python.exe -I -X utf8 messung.py

Rechnet dieselben 17 Grundriss-Aufgaben (aufgaben.jsonl) mit mehreren Einstellungen
nacheinander, jede Aufgabe so wie der Dienst (Raster 0,1 m, Rückfall), mit niedriger
Priorität. Ergebnis: ergebnis_<rechner>.json und eine Tabelle auf dem Bildschirm.
Dauer etwa 30-60 Minuten.

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 12.12.2026 · CC BY 4.0
"""
import json, os, platform, socket, subprocess, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
CPSAT = sys.argv[1] if len(sys.argv) > 1 else r'C:\Rechendienst\programm\cpsat.py'
GEMEINSAM = ['--raster', '0.1', '--rueckfall', 'raster=0.05,ueberstand=0.1']
EINSTELLUNGEN = {   # Name: zusätzliche Optionen
    'A_server':      ['--worker', '1', '--param', 'linearization_level:0'],   # wie Host Europe
    'B_jetzt':       ['--worker', '7'],                                        # heim1 bisher
    'C_7_lin0':      ['--worker', '7', '--param', 'linearization_level:0'],
    'D_4_lin0':      ['--worker', '4', '--param', 'linearization_level:0'],
}


def rechnen(name, optionen, aufgaben, ausgabe):
    befehl = [sys.executable, '-I', '-X', 'utf8', CPSAT, aufgaben, ausgabe] + GEMEINSAM + optionen
    t0 = time.perf_counter()
    flags = getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0)
    p = subprocess.run(befehl, capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=flags)
    wand = time.perf_counter() - t0
    if p.returncode:
        print(p.stdout[-2000:], p.stderr[-2000:])
        raise SystemExit(f'{name}: cpsat.py Rückgabe {p.returncode}')
    je = {}
    for zeile in open(ausgabe, encoding='utf-8'):
        r = json.loads(zeile)
        je[r['id']] = {'status': r.get('status'), 's': r.get('s')}
    return {'optionen': optionen, 'wand_s': round(wand, 1), 'aufgaben': je}


def main():
    aufgaben = os.path.join(HIER, 'aufgaben.jsonl')
    raeume = {}
    for z in open(aufgaben, encoding='utf-8'):
        a = json.loads(z); raeume[a['id']] = len(a['raeume'])
    rechner = socket.gethostname()
    ziel = os.path.join(HIER, f'ergebnis_{rechner}.json')
    erg = {'rechner': rechner, 'cpu': platform.processor(), 'kerne': os.cpu_count(),
           'beginn': time.strftime('%Y-%m-%d %H:%M:%S'), 'raeume': raeume, 'einstellungen': {}}
    arbeit = os.path.join(os.environ.get('TEMP', HIER), 'cpsat_messung')
    os.makedirs(arbeit, exist_ok=True)
    for name, opt in EINSTELLUNGEN.items():
        print(f'{time.strftime("%H:%M:%S")} {name} {" ".join(opt)} ...', flush=True)
        erg['einstellungen'][name] = rechnen(name, opt, aufgaben, os.path.join(arbeit, f'{name}.jsonl'))
        e = erg['einstellungen'][name]
        print(f'   fertig in {e["wand_s"]} s', flush=True)
        erg['ende'] = time.strftime('%Y-%m-%d %H:%M:%S')
        with open(ziel, 'w', encoding='utf-8') as f:   # nach jeder Einstellung sichern
            json.dump(erg, f, ensure_ascii=False, indent=1)

    namen = list(EINSTELLUNGEN)
    print('\nLöserzeit je Aufgabe in s (Status nicht optimal in Klammern)')
    print('Räume  ' + '  '.join(f'{n:>10}' for n in namen))
    for i in sorted(raeume, key=raeume.get):
        zellen = []
        for n in namen:
            r = erg['einstellungen'][n]['aufgaben'].get(i, {})
            st = '' if r.get('status') == 'optimal' else f"({(r.get('status') or '?')[:4]})"
            zellen.append(f"{(r.get('s') or 0):7.1f}{st:>3}"[:10].rjust(10))
        print(f'{raeume[i]:>5}  ' + '  '.join(zellen))
    print('Summe  ' + '  '.join(f"{sum((r.get('s') or 0) for r in erg['einstellungen'][n]['aufgaben'].values()):10.1f}" for n in namen))
    print(f'\nGespeichert: {ziel}')


if __name__ == '__main__':
    main()
