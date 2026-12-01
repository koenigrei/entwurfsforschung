"""Lädt den persönlichen Adventskalender nach entwurfsforschung.de/advent/ und richtet den Cron ein.

  python advent/hochladen.py              → bauen, _bau/ nach <docroot>/advent/ (nur dieser Ordner), ~/ki_advent anlegen, Cron prüfen
  python advent/hochladen.py --probe ADRESSE TAG   → Probemail der Tageserinnerung an ADRESSE (ohne Eintrag in den Daten)
  python advent/hochladen.py --zahl       → Anmeldungen (offen/bestätigt), ohne Adressen
Server-Zugang aus deploy.local.json (nie ins Repo). Andere Ordner auf dem Server werden nicht angefasst.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 30.11.2026
"""
import io, json, os, subprocess, sys, tarfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
CFG = json.load(open(os.path.join(WURZEL, "deploy.local.json"), encoding="utf-8"))
SSH = ["ssh", "-i", os.path.expanduser(CFG["schluessel"]), "-o", "BatchMode=yes", CFG["host"]]
ZIEL = CFG["docroot"].rstrip("/") + "/advent"
CRON = f"5 * * * * /usr/local/bin/php $HOME/{ZIEL}/erinnern.php >> $HOME/ki_advent_cron.log 2>&1"


def ssh(befehl, eingabe=None):
    r = subprocess.run(SSH + [befehl], input=eingabe, capture_output=True)
    aus = r.stdout.decode("utf-8", "replace")
    if r.returncode:
        sys.exit(f"Fehler ({r.returncode}): {befehl}\n{aus}\n{r.stderr.decode('utf-8', 'replace')}")
    return aus


def hochladen():
    subprocess.run([sys.executable, os.path.join(HIER, "bauen.py")], check=True)
    puffer = io.BytesIO()
    with tarfile.open(fileobj=puffer, mode="w") as tar:
        for n in sorted(os.listdir(os.path.join(HIER, "_bau"))):
            tar.add(os.path.join(HIER, "_bau", n), arcname=n)
    print(ssh(f"set -e; mkdir -p ~/{ZIEL} ~/ki_advent; chmod 700 ~/ki_advent; cd ~/{ZIEL}; tar -xf -; chmod 644 *.php *.html *.js *.css *.json .htaccess; chmod 755 en; chmod 644 en/*; ls -la", puffer.getvalue()))
    php = ssh("ls /usr/local/bin/php 2>/dev/null || command -v php").strip().splitlines()[0]
    zeile = CRON.replace("/usr/local/bin/php", php)
    vorher = ssh("crontab -l 2>/dev/null || true")
    if "advent/erinnern.php" not in vorher:
        neu = vorher.rstrip("\n") + "\n" + zeile + "\n"
        ssh("crontab -l > ~/crontab_vor_advent_$(date +%Y%m%d%H%M) 2>/dev/null || true; crontab -", neu.encode())
        print("Cron ergänzt:", zeile)
    else:
        print("Cron schon da.")
    print(ssh("crontab -l"))


def probe(adresse, tag):
    php = (
        "require getenv('HOME').'/" + ZIEL + "/kern.php';"
        "$tx=advent_texte()['de'];$tok=str_repeat('0',32);"
        "$s=advent_spruch(advent_vorrat(),'de',bin2hex(random_bytes(8))," + str(int(tag)) + ",'Reinhard');"
        "$t=advent_platzhalter($tx['mail_tag']['text'],['spruch'=>$s,'tag'=>'" + str(int(tag)) + "','link'=>ADVENT_BASIS,'abmelden'=>ADVENT_BASIS]).\"\\n\\n\".$tx['mail_fuss'];"
        "var_dump(advent_mail_senden($argv[1],'[Probe] '.advent_platzhalter($tx['mail_tag']['betreff'],['tag'=>'" + str(int(tag)) + "']),$t,ADVENT_BASIS));"
    )
    print(ssh(f"php -r {sh(php)} {sh(adresse)}"))


def zahl():
    print(ssh("php -r " + sh("$d=json_decode(@file_get_contents(getenv('HOME').'/ki_advent/teilnehmer.json'),true)?:[];$z=['offen'=>0,'bestaetigt'=>0];foreach($d as $e)$z[$e['status']]++;echo json_encode($z),PHP_EOL;")))


def sh(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--probe":
        probe(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 2 and sys.argv[1] == "--zahl":
        zahl()
    else:
        hochladen()
