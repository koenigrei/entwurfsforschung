"""Einzelne Einträge der Doku-Sammelseite lab/doku/ (index.html, en.html) auf dem Server ersetzen oder einfügen,
ohne die Einträge anderer Sitzungen anzufassen (Absprache der Sitzungen 30.11.2026, nach einem Überschreiben durch zwei
fast gleichzeitige Uploads). Lesen, ersetzen und schreiben geschieht auf dem Server in einem einzigen Python-Lauf.

  py -3.14 doku_patch.py <site-Ordner eines Baus> <id> [<id> …]

Aus dem Bau werden für jede id der Eintrag in DATA.apps, die Leiste L[id] und die Angabe, ob die id in DATA.lang.en steht,
genommen. Auf dem Server: Eintrag ersetzen (oder hinter seinem Vorgänger aus dem Bau einfügen), Leiste setzen, lang.en
ergänzen. Das Skript bricht ab, wenn das JSON auf dem Server anders formatiert ist als json.dumps(..., ensure_ascii=False).
Vorher den anderen Sitzungen Bescheid geben; Sicherung legt das Skript auf dem Server neben die Dateien (*.vor_patch).
"""
import base64, json, os, subprocess, sys

SERVER = r'''
import json, os, shutil, sys
P = json.load(sys.stdin); D = os.path.expanduser("~/%s/lab/doku/")
dump = lambda o: json.dumps(o, ensure_ascii=False)
def teil(s, m):
    i = s.index(m) + len(m); o, n = json.JSONDecoder().raw_decode(s[i:]); return o, s[i:i + n]
for f, eintraege in P.items():
    s = open(D + f, encoding="utf-8").read(); shutil.copy2(D + f, D + f + ".vor_patch")
    d, td = teil(s, "const DATA = "); l, tl = teil(s, "const L = ")
    assert dump(d) == td and dump(l) == tl, "Format weicht ab: " + f
    for p in eintraege:
        ids = [e["id"] for e in d["apps"]]
        if p["id"] in ids: d["apps"][ids.index(p["id"])] = p["eintrag"]
        else: d["apps"].insert(ids.index(p["nach"]) + 1 if p["nach"] in ids else len(ids), p["eintrag"])
        if p["leiste"] is not None: l[p["id"]] = p["leiste"]
        if p["en"] and p["id"] not in d["lang"]["en"]: d["lang"]["en"].append(p["id"])
    neu = s.replace(td, dump(d)).replace(tl, dump(l))
    open(D + f + ".neu", "w", encoding="utf-8").write(neu); os.replace(D + f + ".neu", D + f)
    print(f, "ok:", [p["id"] for p in eintraege], "| lang.en:", d["lang"]["en"])
'''


def teil(s, m):
    i = s.index(m) + len(m)
    return json.JSONDecoder().raw_decode(s[i:])[0]


def main():
    site, ids = sys.argv[1], sys.argv[2:]
    if not ids:
        sys.exit(__doc__)
    nutz = {}
    for f in ("index.html", "en.html"):
        s = open(os.path.join(site, "lab", "doku", f), encoding="utf-8").read()
        d, l = teil(s, "const DATA = "), teil(s, "const L = ")
        reihe = [e["id"] for e in d["apps"]]
        nutz[f] = [{"id": i, "eintrag": d["apps"][reihe.index(i)], "nach": reihe[reihe.index(i) - 1] if reihe.index(i) else None,
                    "leiste": l.get(i), "en": i in d["lang"]["en"]} for i in ids]
    zug = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "deploy.local.json"), encoding="utf-8"))
    code = base64.b64encode((SERVER % zug["docroot"].rstrip("/")).encode("utf-8")).decode()
    befehl = f"/opt/alt/python311/bin/python3 -c \"import base64; exec(base64.b64decode('{code}'))\""
    r = subprocess.run(["ssh", "-i", os.path.expanduser(zug["schluessel"]), "-o", "BatchMode=yes", zug["host"], befehl],
                       input=json.dumps(nutz, ensure_ascii=False).encode("utf-8"), capture_output=True)
    print(r.stdout.decode("utf-8", "replace"))
    fehler = [z for z in r.stderr.decode("utf-8", "replace").splitlines() if "quantum" not in z and "store now" not in z and "openssh.com/pq" not in z and "tput" not in z]
    if r.returncode or fehler:
        sys.exit("\n".join(fehler) or f"Fehler {r.returncode}")


if __name__ == "__main__":
    main()
