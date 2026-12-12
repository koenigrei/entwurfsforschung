"""Test der Rechengeräte-Schnittstelle von api.php auf dem Server, ohne den Live-Dienst zu berühren.

    ~/cpsat_dienst/venv/bin/python test_geraet.py <ordner mit api.php und geraet.py> <aufgabe.jsonl>

Baut im Temp-Ordner einen Docroot, startet php -S (4 Worker, weil holen bis zu 10 s wartet), ein Gerät (geraet.py) und prüft:
Anmeldung, Weg zum Gerät nur mit Testschlüssel, Lösung vom Gerät, Rückfall auf den Server (nicht abgeholt, Puls aus, Fehler),
späte Lieferung des Geräts, Abbruch über den Puls, Notschalter GERAET_AUS.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 12.12.2026 · CC BY 4.0
"""
import hashlib, json, os, random, secrets, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

quelle, aufgabe_datei = Path(sys.argv[1]), Path(sys.argv[2])
zeilen = aufgabe_datei.read_text(encoding='utf-8').splitlines()
aufgabe = json.loads(zeilen[0])
gross = json.loads(zeilen[-1])   # große Aufgabe: die Server-Rechnung läuft lange genug für die späte Lieferung
home = Path.home() / 'cpsat_dienst'
basis = Path(tempfile.mkdtemp(prefix='geraet_test_'))
(basis / 'docroot/dienst/cpsat').mkdir(parents=True); (basis / 'daten').mkdir(); (basis / 'geraet').mkdir()
shutil.copy(quelle / 'api.php', basis / 'docroot/dienst/cpsat/api.php')
(basis / 'daten/venv').symlink_to(home / 'venv'); (basis / 'daten/cpsat.py').symlink_to(home / 'cpsat.py')
test = secrets.token_hex(24); (basis / 'daten/testschluessel').write_text(test + '\n')
schl = secrets.token_hex(32)
(basis / 'daten/geraete').write_text('# name sha256\nheimtest ' + hashlib.sha256(schl.encode()).hexdigest() + '\n')
(basis / 'geraet/schluessel.txt').write_text(schl + '\n')
port = 18000 + random.randint(0, 999)
url = f'http://127.0.0.1:{port}/dienst/cpsat/api.php'
(basis / 'geraet/einstellungen.json').write_text(json.dumps({
    'url': url, 'name': 'heimtest', 'auftraege_zugleich': 1, 'worker_je_auftrag': 1, 'warte_s': 3, 'puls_s': 3,
    'cpsat': str(home / 'cpsat.py')}))
php = '/opt/alt/php85/usr/bin/php'
umgebung = dict(os.environ, CPSAT_ORDNER=str(basis / 'daten'), PHP_CLI_SERVER_WORKERS='4')
server = subprocess.Popen([php, '-S', f'127.0.0.1:{port}', '-t', str(basis / 'docroot')], env=umgebung,
                          stdout=open(basis / 'server.log', 'w'), stderr=subprocess.STDOUT)
time.sleep(1)
fehler = 0


def pruefe(ok, was):
    global fehler
    print(('ok     ' if ok else 'FEHLER ') + was, flush=True)
    fehler += not ok


def frage(aktion, koerper=None, kopf=None, methode='POST', **par):
    q = '&'.join(f'{k}={v}' for k, v in {'aktion': aktion, **par}.items())
    r = urllib.request.Request(f'{url}?{q}', method=methode, headers={'Content-Type': 'application/json', **(kopf or {})},
                               data=None if methode == 'GET' else json.dumps(koerper if koerper is not None else {}).encode())
    try:
        with urllib.request.urlopen(r, timeout=40) as a:
            return a.status, json.loads(a.read() or b'{}')
    except urllib.error.HTTPError as f:
        return f.code, json.loads(f.read() or b'{}')


G = {'X-Geraet-Schluessel': schl}
T = {'X-Test-Schluessel': test}
def start(mit_test=True, a=None, **zusatz): return frage('start', dict(a or aufgabe, **zusatz), T if mit_test else None)
def status(id_): return frage('status', methode='GET', id=id_)
def warte_fertig(id_, grenze=200):
    t0 = time.time()
    while time.time() - t0 < grenze:
        c, d = status(id_)
        if d.get('status') != 'laeuft': return c, d
        time.sleep(1)
    return c, d
def auftrag(id_): return basis / 'daten/auftraege' / id_
def lebt(): (basis / 'daten/geraet_lebt').touch()

try:
    # Anmeldung
    c, d = frage('holen'); pruefe(c == 403, f'holen ohne Schlüssel → 403 ({c})')
    c, d = frage('holen', kopf={'X-Geraet-Schluessel': 'f' * 64}); pruefe(c == 403, f'holen mit falschem Schlüssel → 403 ({c})')
    c, d = frage('holen', methode='GET', kopf=G); pruefe(c == 405, f'holen mit GET → 405 ({c})')
    c, d = frage('holen', kopf=G); pruefe(c == 200 and d.get('auftrag') is None, f'holen ohne Aufträge → kein Auftrag ({c} {d})')

    # Gerät starten
    geraet = subprocess.Popen([sys.executable, '-I', str(quelle / 'geraet.py'), '--einstellungen', str(basis / 'geraet/einstellungen.json')],
                              stdout=open(basis / 'geraet.out', 'w'), stderr=subprocess.STDOUT)
    time.sleep(2)
    pruefe((basis / 'daten/geraet_lebt').exists(), 'Gerät meldet sich (geraet_lebt)')

    # Ohne Testschlüssel und ohne GERAET_FUER_ALLE: Server
    c, d = start(mit_test=False); pruefe(c == 202 and d.get('wo') == 'server', f'Start ohne Testschlüssel → Server ({c} {d.get("wo")})')
    c, d2 = warte_fertig(d['id']); pruefe(d2.get('status') == 'fertig' and d2.get('wo') == 'server', f'… fertig auf dem Server ({d2.get("ergebnis")})')

    # Mit Testschlüssel: Gerät
    t0 = time.time()
    c, d = start(); pruefe(c == 202 and d.get('wo') == 'wartet', f'Start mit Testschlüssel → wartet auf Gerät ({c} {d.get("wo")})')
    c, d2 = warte_fertig(d['id'])
    pruefe(d2.get('status') == 'fertig' and d2.get('wo') == 'geraet' and d2.get('rechtecke'),
           f'… fertig vom Gerät in {time.time() - t0:.1f} s ({d2.get("ergebnis")}, {len(d2.get("rechtecke") or [])} Rechtecke)')
    pruefe(not (auftrag(d['id']) / 'lokal').exists(), '… Server hat nicht gerechnet')

    # Mit Fassade (B3c)
    if aufgabe.get('umriss') and aufgabe.get('fassade'):
        c, d = start(fassade_m=0.9); c, d2 = warte_fertig(d['id'])
        pruefe(d2.get('wo') == 'geraet' and d2.get('status') == 'fertig', f'Fassade 0,9 m vom Gerät ({d2.get("ergebnis")})')
        log = (basis / 'geraet/protokoll/geraet.log').read_text()
        pruefe('Fassade 0.9 m' in log, 'Gerät bekam fassade_m 0,9')

    # Gerät aus: Rückfall
    geraet.terminate(); geraet.wait(); time.sleep(1)
    lebt(); t0 = time.time()
    c, d = start(); pruefe(d.get('wo') == 'wartet', f'Gerät aus, aber noch „lebend“ → wartet ({d.get("wo")})')
    time.sleep(2); c, d2 = status(d['id']); pruefe(d2.get('wo') == 'wartet', f'nach 2 s noch wartend ({d2.get("wo")})')
    time.sleep(3); c, d2 = status(d['id']); pruefe(d2.get('wo') == 'server', f'nach 5 s übernimmt der Server ({d2.get("wo")})')
    c, d2 = warte_fertig(d['id']); pruefe(d2.get('status') == 'fertig' and d2.get('wo') == 'server', f'… fertig auf dem Server nach {time.time() - t0:.1f} s')

    # Geholt, Puls bleibt aus → Server; danach liefert das Gerät doch → seine Lösung gilt, Server-Rechnung beendet
    lebt(); c, d = start(a=gross); id_ = d['id']
    c, h = frage('holen', kopf=G); pruefe(c == 200 and h.get('auftrag', {}).get('id') == id_, 'Auftrag von Hand geholt')
    pruefe(h['auftrag']['aufgabe'].get('raeume') == gross['raeume'], '… Aufgabe vollständig')
    c, p = frage('puls', {'ids': [id_]}, G); pruefe(p.get('beenden') == [], f'Puls → weiterrechnen ({p})')
    c, d2 = status(id_); pruefe(d2.get('wo') == 'geraet', f'Status: beim Gerät ({d2.get("wo")})')
    time.sleep(31); c, d2 = status(id_); pruefe(d2.get('wo') == 'server' and (auftrag(id_) / 'lokal').exists(), f'31 s ohne Puls → Server ({d2.get("wo")})')
    time.sleep(1)
    falsch = frage('abgeben', {'ergebnis': {'status': 'optimal; rm', 's': 1}}, G, id=id_); pruefe(falsch[0] == 400, f'kaputtes Ergebnis → 400 ({falsch[0]})')
    falsch = frage('abgeben', {'ergebnis': {'status': 'optimal', 's': 1, 'rechtecke': [{'id': 'x'}]}}, G, id=id_); pruefe(falsch[0] == 400, f'kaputtes Rechteck → 400 ({falsch[0]})')
    eigen = {'status': 'feasible', 's': 1.5, 'rechtecke': [{'id': 0, 'x1': 1, 'y1': 2, 'x2': 30, 'y2': 40, 'boese': '<script>'}]}
    c, a = frage('abgeben', {'ergebnis': eigen}, G, id=id_); pruefe(c == 200, f'späte Lieferung angenommen ({c})')
    c, d2 = status(id_)
    pruefe(d2.get('wo') == 'geraet' and d2.get('ergebnis') == 'feasible' and 'boese' not in json.dumps(d2), f'Status zeigt Gerätelösung, gefiltert ({d2.get("wo")}, {d2.get("ergebnis")})')
    pg = int((auftrag(id_) / 'pgid').read_text().strip()) if (auftrag(id_) / 'pgid').exists() else 0
    time.sleep(1)
    pruefe(pg > 1 and not Path(f'/proc/{pg}').exists(), f'Server-Rechnung beendet (pgid {pg})')
    c, a = frage('abgeben', {'ergebnis': eigen}, G, id=id_); pruefe(c == 409, f'zweite Lieferung → 409 ({c})')

    # Gerät meldet Fehler → Server sofort
    lebt(); c, d = start(); id_ = d['id']; frage('holen', kopf=G)
    c, a = frage('abgeben', {'fehler': 'Test'}, G, id=id_); pruefe(c == 200 and a.get('wo') == 'server', f'Fehler vom Gerät → Server sofort ({a})')
    frage('abbrechen', id=id_, methode='GET')

    # Abbruch durch die App → Gerät erfährt es beim Puls
    lebt(); c, d = start(); id_ = d['id']; frage('holen', kopf=G)
    c, a = frage('abbrechen', id=id_, methode='GET'); pruefe(a.get('status') == 'abgebrochen', f'abbrechen ({a})')
    c, p = frage('puls', {'ids': [id_, 'f' * 20]}, G); pruefe(sorted(p.get('beenden', [])) == sorted([id_, 'f' * 20]), f'Puls meldet beenden ({p})')
    c, a = frage('abgeben', {'ergebnis': eigen}, G, id=id_); pruefe(c == 409, f'Lieferung nach Abbruch → 409 ({c})')

    # Fremdes Gerät darf nicht abgeben
    lebt(); c, d = start(); id_ = d['id']; frage('holen', kopf=G)
    zweit = secrets.token_hex(32)
    with open(basis / 'daten/geraete', 'a') as f: f.write('zweit ' + hashlib.sha256(zweit.encode()).hexdigest() + '\n')
    c, a = frage('abgeben', {'ergebnis': eigen}, {'X-Geraet-Schluessel': zweit}, id=id_); pruefe(c == 409, f'anderes Gerät → 409 ({c})')
    frage('abbrechen', id=id_, methode='GET')

    # Notschalter
    (basis / 'daten/GERAET_AUS').touch(); lebt()
    c, d = start(); pruefe(d.get('wo') == 'server', f'GERAET_AUS → Server ({d.get("wo")})')
    c, h = frage('holen', kopf=G); pruefe(h.get('pause') is True and h.get('auftrag') is None, f'GERAET_AUS → holen pausiert ({h})')
    frage('abbrechen', id=d['id'], methode='GET')
finally:
    for p in ('geraet',):
        if p in dir() and globals()[p].poll() is None: globals()[p].terminate()
    server.terminate(); server.wait()
    time.sleep(1)
    print('--- Protokoll Gerät ---'); print((basis / 'geraet/protokoll/geraet.log').read_text() if (basis / 'geraet/protokoll/geraet.log').exists() else '(keins)')
    print('--- Server-Log (Ende) ---'); print((basis / 'server.log').read_text()[-1500:])
    shutil.rmtree(basis, ignore_errors=True)
    print(f'{fehler} Fehler' if fehler else 'alle Prüfungen bestanden')
    sys.exit(1 if fehler else 0)
