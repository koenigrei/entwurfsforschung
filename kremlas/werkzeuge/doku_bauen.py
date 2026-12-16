"""Baut die Dokumentation des KREMLAS-Projekts nach kremlas/doku/ (index.html, img/).
Gestaltung wie Konzeptsammlung (Selbstlernraum) und KI Lernlabor (Gartenatelier): Seitenvorlage Tutorials/_werkzeuge/mockup/page.html
aus Planungsgrundlagen im Modus „apps“; Kapitel mit "bericht": True als breite Lesespalte, der Rundgang im Tutorial-Format.
Quellen: kremlas/doku_quelle/doku.md (Text), ergebnisse.jsonl (Messwerte), bilder/ (Abbildungen und Bildschirmfotos aus doku_bilder.py).
Aufruf (im Repo entwurfsforschung):  python kremlas/werkzeuge/doku_bauen.py
Englische Fassung (30.11.2026, selbst übersetzt): doku_quelle/doku.en.md mit derselben Gliederung; der Lauf ruft sich am Ende mit DOKU_SPRACHE=en
noch einmal auf und schreibt doku/en.html (gleiche Kapitel-ids, gleiche Bilder), die Sammelseite lab/doku/ liest sie (doku_sammlung.py).
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 24.11.2026 · CC BY 4.0
"""
import json, os, re, shutil, statistics, sys
from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(HIER); REPO = os.path.dirname(K)
QUELLE = os.path.join(K, "doku_quelle"); OUT = os.path.join(K, "doku")
Q = json.load(open(os.path.join(REPO, "projekte.json"), encoding="utf-8"))["quelle_basis"]
MOCKUP = os.path.join(Q, "Tutorials", "_werkzeuge", "mockup")
sys.path.insert(0, os.path.join(Q, "Konzeptsammlung", "_werkzeuge"))
from bericht import zerlege  # noqa: E402  (Markdown → Blöcke, wie in der Konzeptsammlung)

EN = os.environ.get("DOKU_SPRACHE") == "en"                          # zweiter Lauf: englische Fassung en.html
T = lambda de, en: en if EN else de
if not EN:
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "img"))

# ------------------------------------------------------------------ Messwerte → Tabellen und Abbildungen
E = {e["f"]: e for e in (json.loads(l) for l in open(os.path.join(QUELLE, "ergebnisse.jsonl"), encoding="utf-8") if l.strip())}
REIHE = ["pal_malcontenta", "pal_saraceno", "pal_ragona", "pal_zeno", "pal_badoer", "pal_emo", "pal_pisani", "pal_angarano",
         "sz_ab_eg", "sz_ab_og", "sz_bb_eg", "sz_bb_og", "sz_dn_eg", "sz_dn_og", "sz_t2_eg", "sz_t2_og", "sz_t4_eg", "sz_t4_og", "sz_t5_eg", "sz_t5_og"]
pz = lambda v: f"{round(v * 100)} %" if not EN else f"{round(v * 100)}%"


def tabelle(praefix):
    z = [T("| Vorbild | Rekonstruktion: beste | Mittel | Reihen | Variante: beste | Mittel | Reihen |", "| Model | Reconstruction: best | Mean | Runs | Variant: best | Mean | Runs |"), "|---|---|---|---|---|---|---|"]
    for f in REIHE:
        if not f.startswith(praefix):
            continue
        e, zeile = E[f], [E[f]["titel"]]
        for m in ("1", "0"):
            R, b = e["modi"][m]["reihen"], e["modi"][m]["bester"]
            zeile += [pz(b["aehnlichkeit"]) if b else "–", pz(statistics.mean(r["best"] for r in R)), f"{sum(1 for r in R if r['treffer'])}/4"]
        z.append("| " + " | ".join(zeile) + " |")
    return "\n".join(z)


def bilder(praefix):
    out = []
    for f in REIHE:
        if f.startswith(praefix):
            e = E[f]; r = e["modi"]["1"]["bester"]; v = e["modi"]["0"]["bester"]
            kein = T("kein gültiger Plan", "no valid plan")
            cap = T(f"{e['titel']}: links das Vorbild, Mitte die Rekonstruktion ({pz(r['aehnlichkeit']) if r else kein}), "
                    f"rechts die freie Variante ({pz(v['aehnlichkeit']) if v else kein}). Grün: Räume mit mindestens 90 % Überdeckung.",
                    f"{e['titel']}: left the model, centre the reconstruction ({pz(r['aehnlichkeit']) if r else kein}), "
                    f"right the free variant ({pz(v['aehnlichkeit']) if v else kein}). Green: rooms with at least 90% overlap.")
            out.append(f"@@FIG fig_{f}|{cap}")
    return "\n\n".join(out)


text = open(os.path.join(QUELLE, "doku.en.md" if EN else "doku.md"), encoding="utf-8").read()
for a, b in (("{{TAB_PALLADIO}}", tabelle("pal_")), ("{{TAB_SIZA}}", tabelle("sz_")), ("{{BILDER_PALLADIO}}", bilder("pal_")), ("{{BILDER_SIZA}}", bilder("sz_")),
             ("{{ABB_VERFAHREN}}", "@@FIG fig_verfahren|" + T("Ablauf des Verfahrens. Schwarz umrandet die Schritte des Originals, blau die Ergänzungen der Neuumsetzung 2026.",
                                                                "Flow of the method. Outlined in black the steps of the original, in blue the additions of the 2026 re-implementation."))):
    assert a in text, a
    text = text.replace(a, b)
# Balkendiagramm hinter die Siza-Tabelle
K8 = T("## 8 Fehler und Korrekturen", "## 8 Errors and corrections")
assert K8 in text, K8
text = text.replace(K8, "@@FIG fig_balken|" + T("Ähnlichkeit zum Vorbild für alle 20 Vorbilder, Mittel über vier Suchreihen: dunkel die Rekonstruktion, hell die freie Variante.",
                                                 "Similarity to the model for all 20 models, mean over four search runs: dark the reconstruction, light the free variant.") + "\n\n" + K8, 1)

# ------------------------------------------------------------------ Bilder
def webp(ref, maxw=1700):
    src = next(os.path.join(QUELLE, "bilder", ref + e) for e in (".png", ".webp", ".jpg") if os.path.exists(os.path.join(QUELLE, "bilder", ref + e)))
    name = f"kremlas_{ref}.webp"; dst = os.path.join(OUT, "img", name)
    if not os.path.exists(dst):
        im = Image.open(src).convert("RGB")
        if im.width > maxw:
            im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
        im.save(dst, "WEBP", quality=88, method=6)
    w, h = Image.open(dst).size
    return "img/" + name, w, h


ABB = [0]


def bloecke_aus(md):
    out = []
    for b in zerlege(md):
        if b["t"] == "p" and b["md"].startswith("@@FIG "):
            ref, cap = b["md"][6:].split("|", 1)
            src, w, h = webp(ref.strip()); ABB[0] += 1
            out.append({"t": "fig", "src": src, "w": w, "h": h, "nr": ABB[0], "cap": cap.strip(), "quelle": T("eigene Darstellung", "own illustration")})
        else:
            out.append(b)
    return out


# ------------------------------------------------------------------ Kapitel aus dem Text (Bericht)
teile = re.split(r"^## ", text, flags=re.M)
vorn = re.sub(r"^# .*\n", "", teile[0])
kapitel = [("ueberblick", T("Auf einen Blick", "At a glance"), [(T("Auf einen Blick", "At a glance"), vorn)])]
for t in teile[1:]:
    kopf, _, rest = t.partition("\n")
    stuecke = re.split(r"^### ", rest, flags=re.M)
    absch = []
    for s in stuecke[1:]:
        st, _, inhalt = s.partition("\n"); absch.append((st.strip(), inhalt))
    if stuecke[0].strip():
        absch = [(kopf.split(" ", 1)[1], stuecke[0])] + absch if not absch else [(absch[0][0], stuecke[0] + "\n" + absch[0][1])] + absch[1:]
    nr, titel = kopf.split(" ", 1)
    kapitel.append((f"k{nr}", titel.strip(), absch))

COVER = {"ueberblick": "fig_pal_malcontenta", "k1": "fig_verfahren", "k2": "fig_verfahren", "k3": "a_packung", "k4": "a_loesungen", "k5": "a_palladio",
         "k6": "fig_pal_pisani", "k7": "fig_sz_ab_eg", "k8": "fig_sz_ab_og", "k9": "fig_balken", "k10": "a_loesungen", "k11": "fig_verfahren"}
ZIEL = {"ueberblick": "Kernaussagen der Dokumentation.", "k1": "Elezkurtaj und Franck, das DFG-Projekt KREMLAS und das Originalprogramm.",
        "k2": "Räume als Rechtecke, hybride Evolutionsstrategie, Federn.", "k3": "Treue Neuumsetzung, zwei Programmfehler, Grundriss-Generator.",
        "k4": "Mindestmaße, Bewertung des Plans, Suche, L-Räume.", "k5": "Vom Vorbild zum Raumprogramm, neue Bausteine, Ähnlichkeit, Abstimmung.",
        "k6": "Acht Villen mit Messwerten und Vergleichsbildern.", "k7": "Sechs Häuser, Erd- und Obergeschoss, mit Messwerten und Vergleichsbildern.",
        "k8": "Was am meisten gebracht hat: gefundene Fehler.", "k9": "Formgene, Inseln, Recherche und getestete Vorschläge.",
        "k10": "100 reale Wohnungen, Umriss und Funktionsmaß, Genpool, Formgrammatik, andere Bauaufgaben, verschachtelte Packung.", "k11": "Literatur, Code und Daten."}
if EN:
    ZIEL = {"ueberblick": "Key findings of the documentation.", "k1": "Elezkurtaj and Franck, the DFG project KREMLAS and the original program.",
            "k2": "Rooms as rectangles, hybrid evolution strategy, springs.", "k3": "Faithful re-implementation, two program errors, floor plan generator.",
            "k4": "Minimum dimensions, assessing the plan, search, L-shaped rooms.", "k5": "From the model to the room programme, new building blocks, similarity, tuning.",
            "k6": "Eight villas with measurements and comparison images.", "k7": "Six houses, ground and upper floor, with measurements and comparison images.",
            "k8": "What helped most: errors found.", "k9": "Shape genes, islands, research and tested proposals.",
            "k10": "100 real flats, outline and function measure, gene pool, shape grammar, other building types, nested packing.", "k11": "Literature, code and data."}


def bericht_kapitel(kid, titel, absch):
    units = []
    for j, (st, inhalt) in enumerate(absch):
        units.append({"slide": j + 1, "title": st, "short": st.rstrip("?"), "subtitle": "", "notes": "", "orient": [], "orientLabel": "", "labels": [],
                      "images": [], "captions": [], "hints": [], "downloads": [], "actions": [], "prompts": [], "promptsFirst": False, "steps": [], "boxes": [],
                      "kontrolle": "", "fehler": [], "bloecke": bloecke_aus(inhalt)})
    return {"id": kid, "title": titel, "goal": ZIEL.get(kid, ""), "result": "", "commands": [], "cmdLabel": "Neu", "cover": webp(COVER.get(kid, "fig_verfahren"))[0],
            "units": units, "bericht": True}


# ------------------------------------------------------------------ Rundgang durch die App (Tutorial-Format wie Gartenatelier)
def schritte(items):
    out, n = [], 0
    for s in items:
        if s.startswith("· "):
            out.append({"n": None, "md": s[2:]})
        else:
            n += 1; out.append({"n": n, "md": s})
    return out


RUNDGANG = [
    {"short": "KREMLAS", "sub": "Ein Grundriss aus sechs Räumen",
     "notes": "Die App startet mit dem Grundriss aus sechs Räumen: Flur, Wohnen, Küche, Elternschlafzimmer, Zimmer und Bad, angenommene Wohnung mit Eingang am Flur. "
              "Links die beste Lösung der aktuellen Generation als Plan mit Wänden und Türen, rechts daneben der Verlauf von Sg und f2, ganz rechts das Bedienfeld.",
     "img": [("a_packung", "Grundriss mit sechs Räumen nach 400 Generationen (Saat 2), helle Darstellung.")],
     "act": [("App öffnen", "../")],
     "steps": ["Öffne die App und drücke **Start**. Die Räume ordnen sich, ein Schritt ist eine Generation.",
               "Drücke **Pause** und ziehe einen Raum mit der Maus an eine andere Stelle. Die übrigen weichen aus.",
               "Wähle unter **Fassung** die Topologie Stern oder Gang, um das Verfahren des Originals ohne Raumprogramm zu sehen."],
     "kontrolle": "Du kannst erklären, warum die Räume in der Fassung „Einpassung“ keine Nachbarschaften bilden: Dort gibt es keine Federn."},
    {"short": "Regler", "sub": "Fassung, Mindestmaße, L-Räume, Evolutionsstrategie",
     "notes": "Das Bedienfeld folgt dem Original: Evolutionsstrategie (μ, Druck, (μ+λ), Rekombination), Kollisionserkennung (Kräfte und Raten für Abstoßen und Proportion) und Topologie "
              "(Federdämpfung, Durchgangsbreite, Federrunden). Neu sind unter **Fassung** die Nachbarschaften im Grundriss, der Schalter **Mindestmaße** und der Kasten **L-förmige Räume**.",
     "img": [("a_regler", "Bedienfeld mit Fassung, Mindestmaßen, L-förmigen Räumen und den Reglern der Evolutionsstrategie.")],
     "steps": ["Schalte **Mindestmaße** aus: Es gilt der Stand des Buchs mit 100 % Belegung, und die Räume dürfen schmal werden.",
               "Erhöhe die **Federrunden** von 2 auf 10 und beobachte, wie viel schneller sich die Nachbarn finden.",
               "· Regler mit ↺ setzen den Lauf zurück, die übrigen wirken ab der nächsten Generation."],
     "kontrolle": "Du weißt, welche Regler aus dem Original stammen und welche neu sind."},
    {"short": "Lösungen suchen", "sub": "Grundrisse mit Türen und Mindestmaßen",
     "notes": "Unter der Grafik sucht **Grundrisse suchen** die eingestellte Zahl gültiger Grundrisse: alle Türen, keine Überlappung, Mindestbreiten und Flächen. "
              "Die Suche startet viele kurze Läufe mit neuen Saaten, bessert Beinahe-Lösungen nach und wählt möglichst verschiedene Treffer. Ein Klick auf eine Karte lädt den Grundriss in die Ansicht.",
     "img": [("a_loesungen", "Drei gefundene Grundrisse als Karten, mit Saat, Generation und Türen.")],
     "steps": ["Stelle die **Anzahl** ein und drücke **Grundrisse suchen**.",
               "Klicke eine Karte an. Der Grundriss erscheint oben und lässt sich weiterrechnen oder mit der Maus bearbeiten.",
               "Wähle den Grundriss mit 8 oder 10 Räumen und vergleiche die Suchzeiten."],
     "kontrolle": "Du hast drei verschiedene gültige Grundrisse gefunden und einen davon weiterbearbeitet."},
    {"short": "L-förmige Räume", "sub": "Ein Raum aus zwei Rechtecken",
     "notes": "Im Kasten **L-förmige Räume** wählst du, welche Räume L-förmig werden dürfen. Ausgegraut sind Räume, deren Fläche für zwei Schenkel mit Mindestbreite nicht reicht. "
              "Ein L besteht aus Hauptteil und Schenkel, die bündig an einer Ecke liegen müssen.",
     "img": [("a_lwahl", "Kasten L-förmige Räume: Flur und Wohnen dürfen L-förmig werden."),
             ("a_lform", "Gefundener Grundriss mit L-förmigem Flur und Wohnen.")],
     "steps": ["Kreuze **Flur** und **Wohnen** an.", "Suche drei Grundrisse und lade einen davon.", "· L-Räume machen die Suche mit acht Räumen deutlich langsamer."],
     "kontrolle": "Du siehst im Plan, dass zwischen Hauptteil und Schenkel keine Wand steht."},
    {"short": "Palladio-Villen", "sub": "Rekonstruieren und Varianten",
     "notes": "Im Tab **Palladio-Villen** wählst du eine der acht Villen. Die Einstellungen sind je Villa abgestimmt. Mit **Nähe zum Vorbild** 1 rekonstruiert KREMLAS die Villa, mit 0 entstehen freie Varianten. "
              "Unter dem erzeugten Grundriss steht das Vorbild im gleichen Maßstab, so gespiegelt, wie es am besten passt, mit der Ähnlichkeit in der Bildunterschrift.",
     "img": [("a_palladio", "Villa Emo nach 400 Generationen, darunter das Vorbild im gleichen Maßstab."),
             ("a_palladio_varianten", "Drei freie Varianten der Villa Emo (Nähe zum Vorbild 0) mit ihrer Ähnlichkeit.")],
     "act": [("Palladio-Villen öffnen", "../palladio/")],
     "steps": ["Wähle unter **Villa (Vorbild)** die Villa Pisani und suche einen Grundriss.",
               "Schalte **Starre Raumform** aus und suche erneut. Was passiert mit dem I-förmigen Saal?",
               "Stelle **Nähe zum Vorbild** auf 0 und suche Varianten."],
     "kontrolle": "Du kannst erklären, warum die Varianten bei Palladio dem Vorbild trotzdem stark ähneln: Das symmetrische Raster lässt nur wenige Anordnungen zu."},
    {"short": "Siza/Duarte", "sub": "Haus aus Erd- und Obergeschoss",
     "notes": "Im Tab **Siza/Duarte** wählst du eines von sechs Häusern. Erd- und Obergeschoss entstehen zusammen und stehen nebeneinander: "
              "Die Treppe liegt in beiden Geschossen an derselben Stelle, der Luftraum im Obergeschoss genau über dem Hof. "
              "Die Treppe ist mit Stufen und Lauflinie gezeichnet, Punkt am Antritt, Pfeil am Austritt; davor muss ein Podest frei bleiben.",
     "img": [("a_siza", "Typ Bb nach 300 Generationen: links das Erdgeschoss, rechts das Obergeschoss mit derselben Treppe und dem Luftraum über dem Hof.")],
     "act": [("Siza/Duarte öffnen", "../siza/")],
     "steps": ["Wähle **Typ Bb (Hof hinten)**, starte die Evolution und beobachte, wie das Obergeschoss Treppe und Hof aus dem Erdgeschoss übernimmt.",
               "Suche Häuser. Die Statuszeile zeigt, ob gerade das Erdgeschoss oder ein Obergeschoss gesucht wird.",
               "Schau dir in der Kennzahl **Treppe: Antritt · Austritt** an, ob die Podeste frei sind."],
     "kontrolle": "Du kannst erklären, warum ein Haus aus zwei Geschossen schwerer zu finden ist als jedes Geschoss für sich."},
    # Haus mit Treppe und Möblierung (neu, 16.12.2026, Wunsch Reinhard: Doku um Möblierung und Haus-Fassung ergänzen)
    {"short": "Haus und Möbel", "sub": "Haus mit Treppe, Möblierung, Server-Löser",
     "notes": "Im Tab **KREMLAS** steht unter **Fassung** auch **Haus: 2 Geschosse mit Treppe**, das Siza-Haus mit vier Zimmern als freie Variante. "
              "Erd- und Obergeschoss stehen nebeneinander, die Treppe liegt in beiden an derselben Stelle. Findet KREMLAS in den ersten 3 s kein Haus, "
              "rechnet der Server-Löser beide Geschosse in einem Modell mit; die Statuszeile zeigt, ob der Lab-Server oder entwurfsforschung.de (Host Europe) rechnet. "
              "Der Schalter **Möblierung** unter Darstellung möbliert den angezeigten Grundriss mit dem Furnisher, bei Häusern beide Geschosse.",
     "img": [("a_haus", "Haus aus zwei Geschossen, vom Server-Löser gefunden, mit eingeschalteter Möblierung.")],
     "steps": ["Wähle unter **Fassung** das **Haus: 2 Geschosse mit Treppe** und drücke **Grundrisse suchen**.",
               "Lies in der Statuszeile, ob der Server mitrechnet und wo; die Karte des Servers heißt **Server (CP-SAT, …)**.",
               "Lade eine Karte und schalte **Möblierung** ein. Die Kennzahl **Möbliert (Furnisher)** nennt die möblierten Räume je Geschoss."],
     "kontrolle": "Du kannst sagen, welcher Grundriss vom Server kam und in welchem Raum keine Möbel Platz fanden."},
]
RUNDGANG_EN = [
    {"short": "KREMLAS", "sub": "A floor plan of six rooms",
     "notes": "The app starts with the floor plan of six rooms: hall, living room, kitchen, parents' bedroom, room and bathroom, an assumed flat with its entrance at the hall. "
              "On the left the best solution of the current generation as a plan with walls and doors, next to it the course of Sg and f2, on the far right the control panel.",
     "img": ["Floor plan of six rooms after 400 generations (seed 2), light mode."],
     "act": ["Open app"],
     "steps": ["Open the app and press **Start**. The rooms arrange themselves; one step is one generation.",
               "Press **Pause** and drag a room with the mouse to another place. The other rooms give way.",
               "Under **Version**, choose the topology star or corridor to see the method of the original without a room programme."],
     "kontrolle": "You can explain why the rooms in the version “Fitting” form no adjacencies: there are no springs."},
    {"short": "Controls", "sub": "Version, minimum dimensions, L-shaped rooms, evolution strategy",
     "notes": "The control panel follows the original: evolution strategy (μ, pressure, (μ+λ), recombination), collision detection (forces and rates for repulsion and proportion) and topology "
              "(spring damping, passage width, spring rounds). New are the adjacencies in the floor plan under **Version**, the switch **Minimum dimensions** and the box **L-shaped rooms**.",
     "img": ["Control panel with version, minimum dimensions, L-shaped rooms and the controls of the evolution strategy."],
     "steps": ["Switch off **Minimum dimensions**: the state of the book applies, with 100% coverage, and rooms may become narrow.",
               "Raise the **spring rounds** from 2 to 10 and watch how much faster the neighbours find each other.",
               "· Controls marked ↺ reset the run; the others take effect from the next generation."],
     "kontrolle": "You know which controls come from the original and which are new."},
    {"short": "Searching solutions", "sub": "Floor plans with doors and minimum dimensions",
     "notes": "Below the graphic, **Search floor plans** looks for the set number of valid floor plans: all doors, no overlap, minimum widths and areas. "
              "The search starts many short runs with new seeds, refines near-solutions and picks hits that differ as much as possible. Clicking a card loads the floor plan into the view.",
     "img": ["Three floor plans found, as cards with seed, generation and doors."],
     "steps": ["Set the **Number** and press **Search floor plans**.",
               "Click a card. The floor plan appears at the top and can be computed further or edited with the mouse.",
               "Choose the floor plan with 8 or 10 rooms and compare the search times."],
     "kontrolle": "You have found three different valid floor plans and edited one of them further."},
    {"short": "L-shaped rooms", "sub": "One room from two rectangles",
     "notes": "In the box **L-shaped rooms** you choose which rooms may become L-shaped. Greyed out are rooms whose area is not enough for two legs with minimum width. "
              "An L consists of a main part and a leg that must meet flush at a corner.",
     "img": ["Box L-shaped rooms: hall and living room may become L-shaped.", "Floor plan found with an L-shaped hall and living room."],
     "steps": ["Tick **Hall** and **Living**.", "Search three floor plans and load one of them.", "· L-shaped rooms make the search with eight rooms much slower."],
     "kontrolle": "You can see in the plan that there is no wall between main part and leg."},
    {"short": "Palladian villas", "sub": "Reconstruct and vary",
     "notes": "In the tab **Palladian villas** you choose one of eight villas. The settings are tuned for each villa. With **Closeness to the model** 1 KREMLAS reconstructs the villa, with 0 free variants appear. "
              "Below the generated floor plan the model stands at the same scale, mirrored the way it fits best, with the similarity in the caption.",
     "img": ["Villa Emo after 400 generations, below it the model at the same scale.", "Three free variants of Villa Emo (closeness to the model 0) with their similarity."],
     "act": ["Open Palladian villas"],
     "steps": ["Under **Villa (model)** choose Villa Pisani and search a floor plan.",
               "Switch off **Rigid room shape** and search again. What happens to the I-shaped hall?",
               "Set **Closeness to the model** to 0 and search variants."],
     "kontrolle": "You can explain why the variants still resemble the model strongly in Palladio: the symmetrical grid allows only few arrangements."},
    {"short": "Siza/Duarte", "sub": "A house of ground and upper floor",
     "notes": "In the tab **Siza/Duarte** you choose one of six houses. Ground and upper floor are generated together and stand side by side: "
              "the stair lies in the same place in both storeys, the void on the upper floor exactly above the courtyard. "
              "The stair is drawn with treads and walking line, a dot at the bottom step, an arrow at the top step; a landing must stay free in front of each.",
     "img": ["Type Bb after 300 generations: left the ground floor, right the upper floor with the same stair and the void above the courtyard."],
     "act": ["Open Siza/Duarte"],
     "steps": ["Choose **Type Bb (rear courtyard)**, start the evolution and watch how the upper floor takes over stair and courtyard from the ground floor.",
               "Search houses. The status line shows whether the ground floor or an upper floor is being searched.",
               "Check in the figure **Stair: start · arrival** whether the landings are free."],
     "kontrolle": "You can explain why a house of two storeys is harder to find than each storey on its own."},
    {"short": "House and furniture", "sub": "House with stair, furniture, server solver",
     "notes": "In the **KREMLAS** tab, **Version** also offers **House: 2 storeys with stair**, Siza's house with four bedrooms as a free variant. "
              "Ground and upper floor stand side by side, the stair lies in the same place in both. If KREMLAS finds no house within the first 3 s, "
              "the server solver computes both storeys in one model; the status line shows whether the lab server or entwurfsforschung.de (Host Europe) is computing. "
              "The switch **Furniture** under Display furnishes the floor plan shown with the Furnisher, in houses both storeys.",
     "img": ["House of two storeys, found by the server solver, with furniture switched on."],
     "steps": ["Under **Version** choose **House: 2 storeys with stair** and press **Search floor plans**.",
               "Read in the status line whether the server takes part and where; the server's card is called **Server (CP-SAT, …)**.",
               "Load a card and switch on **Furniture**. The figure **Furnished (Furnisher)** gives the furnished rooms per storey."],
     "kontrolle": "You can tell which floor plan came from the server and in which room no furniture fitted."},
]
if EN:                                                                  # gleiche Bilder und Ziele, englische Texte
    for u, e in zip(RUNDGANG, RUNDGANG_EN):
        assert len(u["img"]) == len(e["img"]) and len(u.get("act", [])) == len(e.get("act", [])), e["short"]
        u.update({k: e[k] for k in ("short", "sub", "notes", "steps", "kontrolle")})
        u["img"] = [(ref, cap) for (ref, _), cap in zip(u["img"], e["img"])]
        u["act"] = [(lab, href) for (_, href), lab in zip(u.get("act", []), e.get("act", []))]
rundgang = {"id": "rundgang", "title": T("Rundgang durch die App", "Tour of the app"), "goal": T("Die drei Tabs der App bedienen: KREMLAS, Palladio-Villen, Siza/Duarte.", "Using the three tabs of the app: KREMLAS, Palladian villas, Siza/Duarte."), "result": "",
            "commands": [], "cmdLabel": "Neu", "cover": webp("a_palladio")[0], "bericht": False, "units": []}
for k, u in enumerate(RUNDGANG):
    imgs, caps = [], []
    for ref, cap in u["img"]:
        src, w, h = webp(ref); imgs.append({"src": src, "w": w, "h": h, "strip": False}); caps.append(cap)
    rundgang["units"].append({"slide": k + 1, "title": u["short"], "short": u["short"], "subtitle": u["sub"], "notes": u["notes"], "orient": [], "orientLabel": "",
                              "labels": [], "images": imgs, "captions": caps, "hints": [], "downloads": [], "actions": [{"label": l, "href": h} for l, h in u.get("act", [])],
                              "prompts": [], "promptsFirst": False, "steps": schritte(u["steps"]), "boxes": [], "kontrolle": u.get("kontrolle", ""), "fehler": [], "bloecke": []})

topics = [bericht_kapitel(*k) for k in kapitel]
topics.insert(5, rundgang)                                              # nach Kapitel 4 (Grundrisse, die funktionieren)
# Erklärseite vorn (Wunsch Reinhard 8.12.2026): kremlas/erklaert/ einfach erklärt, mit Schaubildern, eingebettet; die Seite passt ihre Höhe
# selbst an den Rahmen an (gleiche Herkunft) und folgt Sprache (?lang=) und Hell/Dunkel der Dokumentation. Absolute Adresse, damit sie in
# lab/doku/#kremlas und in lab/grundrissstudie/kremlas/doku/ gleich funktioniert.
ERKL = "/lab/grundrissstudie/kremlas/erklaert/"
topics.insert(0, {"id": "erklaert", "title": T("So funktioniert KREMLAS", "How KREMLAS works"),
                  "goal": T("Einfach erklärt, mit Schaubildern: Packen, Federn, Evolution, viele kurze Läufe, Server-Löser, und was nicht geklappt hat.",
                          "Explained simply, with diagrams: packing, springs, evolution, many short runs, server solver, and what did not work."),
                  "result": "", "commands": [], "cmdLabel": "Neu", "cover": webp("fig_verfahren")[0], "bericht": False,
                  "units": [{"slide": 1, "title": T("So funktioniert KREMLAS", "How KREMLAS works"), "short": T("Einfach erklärt", "Explained simply"),
                             "subtitle": "", "notes": "", "orient": [], "orientLabel": "", "labels": [], "images": [], "captions": [], "hints": [],
                             "downloads": [], "actions": [{"label": T("Als eigene Seite öffnen", "Open as a separate page"), "href": ERKL + ("?lang=en" if EN else "")}],
                             "prompts": [], "promptsFirst": False, "steps": [], "boxes": [], "kontrolle": "", "fehler": [], "bloecke": [],
                             "app": {"src": ERKL + "?lang=" + ("en" if EN else "de"), "title": T("So funktioniert KREMLAS", "How KREMLAS works"), "h": 5200, "voll": True}}]})
prog = {"id": "kremlas", "name": T("KREMLAS · Dichte Packung", "KREMLAS · Dense packing"), "kind": T("Dokumentation", "Documentation"),
        "lead": T("Woher das evolutionäre Verfahren kommt, wie wir es als Web-App weiterentwickelt haben, wie es Palladios Villen und Sizas Häuser nachgeneriert, "
                  "und welche Verbesserungen wir getestet haben, mit allen Messwerten und Vergleichsbildern.",
                  "Where the evolutionary method comes from, how we developed it further as a web app, how it regenerates Palladio's villas and Siza's houses, "
                  "and which improvements we tested, with all measurements and comparison images."),
        "autor": T("Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic", "Prof. Dr. Reinhard König in collaboration with Claude by Anthropic"), "app": True, "open": "../",
        "covers": [webp("fig_pal_malcontenta")[0], webp("a_palladio")[0]], "topics": topics, "bericht": False,
        "start": "erklaert-1"}   # #kremlas öffnet direkt die Erklärseite (Wunsch Reinhard 8.12.2026)
data = {"mode": "apps", "programs": [], "soon": [], "apps": [prog], "tutorialsUrl": None, "card": {"lines": 5, "topics": 6},
        "labels": {"open": T("App öffnen", "Open app"), "bereich": T("Kapitel", "Chapter")},
        "hero": {"label": T("KREMLAS · Dokumentation", "KREMLAS · Documentation"), "h1": T("Grundrisse durch <em>dichte Packung</em>.", "Floor plans by <em>dense packing</em>."),
                 "p": T("Dokumentation des KREMLAS-Projekts im KI Lab von entwurfsforschung.de: Herkunft, Neuumsetzung, Nachgenerieren von Palladio und Siza/Duarte, Versuche zur Verbesserung.",
                        "Documentation of the KREMLAS project in the AI Lab of entwurfsforschung.de: origin, re-implementation, regenerating Palladio and Siza/Duarte, experiments for improvement."),
                 "progLabel": T("Dokumentation", "Documentation"), "zaehl": T(["Dokumentation", "Dokumentationen"], ["documentation", "documentations"]), "soon": T(["Dokumentation", "Weitere"], ["Documentation", "More"])}}

# ------------------------------------------------------------------ Seite aus der Vorlage
vorlage = open(os.path.join(MOCKUP, "page.html"), encoding="utf-8").read()
logo = open(os.path.join(MOCKUP, "logo.svg"), encoding="utf-8").read()
uni = open(os.path.join(MOCKUP, "uni_logo.svg"), encoding="utf-8").read().split("-->\n", 1)[1]
page = vorlage
for a_, b_ in (("<!--__LOGO__-->", logo), ("<!--__UNI__-->", uni),
               ("/*__ISSUES__*/null", "null"), ('<meta name="claude:viewport-fit-sides" content="cover">\n', ""),
               ("<title>InfAU Tutorials</title>", "<title>KREMLAS · Dokumentation · Entwurfsforschung</title>"),
               ('aria-label="Tutorials Übersicht"><span', 'aria-label="KREMLAS Dokumentation"><span'),
               ('<span class="label">Tutorials</span></a>', '<span class="label">KREMLAS · ' + T("Dokumentation", "Documentation") + '</span></a>')):
    assert a_ in page, a_
    page = page.replace(a_, b_)
if EN:                                                                  # Beschriftungen der Vorlage englisch (wie die Tutorials und das KI Lernlabor)
    sys.path.insert(0, os.path.join(Q, "Tutorials", "_werkzeuge", "uebersetzung")); sys.path.insert(0, os.path.join(Q, "Apps", "_werkzeuge"))
    import vorlage_en, en_apps  # noqa: E402
    for a_, b_ in list(vorlage_en.EN) + en_apps.APPS_EN:
        page = page.replace(a_, b_)
    page = page.replace("<title>KREMLAS · Dokumentation · Entwurfsforschung</title>", "<title>KREMLAS · Documentation · Entwurfsforschung</title>")
assert "/*__DATA__*/" in page
page = page.replace("/*__DATA__*/", "const DATA = " + json.dumps(data, ensure_ascii=False) + ";")
# keine Inhalte fremder Server: Schriften vom eigenen Webspace (wie bauen.lokal)
page = re.sub(r'<link[^>]+href="https://fonts\.(?:googleapis|gstatic)\.com"[^>]*>\s*', "", page)
page = re.sub(r'<link[^>]+href="https://fonts\.googleapis\.com/css2[^"]*"[^>]*>', '<link rel="stylesheet" href="../../../schrift/geist.css">', page)
assert "fonts.googleapis" not in page and "fonts.gstatic" not in page
head, rest = page.split("<header", 1)
zurueck = ('<nav class="ef-zurueck" style="position:sticky;top:0;z-index:50;background:#000;padding:8px 16px;font:500 12px/1 Geist Mono,ui-monospace,monospace;'
           'letter-spacing:.06em;text-transform:uppercase"><a href="../" style="color:#fff;text-decoration:none">← KREMLAS · App</a>'
           '<a href="../../../" style="color:#9ea0f3;text-decoration:none;margin-left:1.5em">KI Lab</a>'
           '<a href="../../../lab/methode/kremlas/" style="color:#9ea0f3;text-decoration:none;margin-left:1.5em">Methode · Method</a></nav>')
html = ('<!doctype html>\n<html lang="' + T("de", "en") + '">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<meta name="description" content="' + T("Dokumentation des KREMLAS-Projekts: Herkunft, Neuumsetzung als Web-App, Nachgenerieren der Palladio-Villen und der Siza-Häuser, Versuche zur Verbesserung.",
                                                 "Documentation of the KREMLAS project: origin, re-implementation as a web app, regenerating the Palladian villas and the Siza houses, experiments for improvement.") + '">\n'
        + head + "</head>\n<body>\n" + zurueck + "\n<header" + rest + "\n</body>\n</html>\n")
# Zeitstempel wie auf den App-Seiten (bauen.py fuss_stempel, 25.11.2026): Stand der Dokumentation = jüngste Textquelle, Stand der App = modell.js/app.js
import datetime  # noqa: E402
_tag = lambda fs: datetime.date.fromtimestamp(max(os.path.getmtime(f) for f in fs if os.path.exists(f))).strftime("%d.%m.%Y")
stand_doku = _tag([os.path.join(QUELLE, "doku.md"), os.path.join(QUELLE, "doku.en.md"), os.path.join(QUELLE, "ergebnisse.jsonl")]); stand_app = _tag([os.path.join(K, "modell.js"), os.path.join(K, "app.js")])
html = html.replace('"kind": "%s"' % prog["kind"], '"kind": "%s", "standDoku": "%s", "standApp": "%s"' % (prog["kind"], stand_doku, stand_app), 1) if '"standDoku"' not in html else html
html = re.sub(r'(<footer class="site-foot"><div class="wrap"><span>(?:Autor|Author): [^<]*</span>)', lambda m: m.group(1) + T(f'<span class="ef-stand">Stand Dokumentation {stand_doku} · Stand App {stand_app}</span>', f'<span class="ef-stand">Documentation as of {stand_doku} · app as of {stand_app}</span>'), html, count=1)
open(os.path.join(OUT, "en.html" if EN else "index.html"), "w", encoding="utf-8").write(html)
mb = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs) / 1e6
print(T("Kapitel", "Kapitel (EN)"), [(t["id"], len(t["units"])) for t in topics], "Abbildungen", ABB[0], "MB", round(mb, 1))
if not EN and os.path.exists(os.path.join(QUELLE, "doku.en.md")):       # englische Fassung im zweiten Lauf, gleiche Kapitel-ids
    import subprocess  # noqa: E402
    subprocess.run([sys.executable, __file__], env=dict(os.environ, DOKU_SPRACHE="en", PYTHONIOENCODING="utf-8"), check=True)
