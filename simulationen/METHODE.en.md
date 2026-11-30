# Method: Early Simulations

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · As of 23 Nov 2026 · Licence CC BY 4.0

**App:** https://entwurfsforschung.de/lab/simulationen/ · **Source code:** `simulationen/` in the entwurfsforschung repository, a `quellcode.zip` per app · **Entry point for agents:** `REZEPT.md`, `BESTAND.md`, then per app `AGENTS.md` and `QUELLE.md`

File names, folder names and identifiers in the code are German; they are quoted here unchanged.

## Question

The simulation programs of the old website (Delphi, NetLogo, AutoCAD VBA, Flash, plus C#) are re-implemented one by one as web apps: faithful in substance, not pixel-identical, running in the browser and open to further development. The collection shows how spatial structures can be generated from local rules, agents and optimisation.

## Precedents and sources

The precedents are Reinhard König’s own programs: 80 programs (47 Delphi, 12 NetLogo, 11 AutoCAD VBA, 9 Flash, 1 C#), written according to `bestand.json` from 2004 at the latest (VBA, basis of Bauriedel/König 2004, “Computergenerierte Stadtstrukturen”, computer-generated urban structures) to 2011 (KREMLAS). The scholarly frame of many Delphi programs: R. König (2008), *Dynamische Simulation und Visualisierung räumlicher Prozesse* (dynamic simulation and visualisation of spatial processes), doctoral thesis. The programs in turn refer to Batty (*Cities and Complexity*, 2005), Portugali (2000), Schweitzer (2003), Resnick (1994), Alonso (1964), Krugman (1996), Christaller, Schelling, Elezkurtaj & Franck, Reiter; KREMLAS to Donath, König, Petzold (eds.) 2012. Exact references per app are in `QUELLE.md`. Deliberate deviations (fixed seed, fixed program errors, narrower slider ranges, new key figures) are listed there under “Bewusst geändert” (deliberately changed).

## Representation

Depending on the model: cell grid (typed arrays), agents with continuous coordinates, graphs of nodes and edges, axis-parallel rectangles (packing), cubes in their own axonometry (VBA). Units are mostly those of the original (cells, pixels); only the floor plan versions of KREMLAS compute in metres (50 px = 1 m, field 10 × 8.6 m). Model (`modell.js`, without DOM) and interface (`app.js` with the frame `_gemeinsam/sim.js`) are separate.

## Corpus

No corpus of real cities or plans. The yardstick is the original program: source code (`.pas`, `.dfm`, `.nlogo`, VBA text, C#), the description on the old website, the 2008 thesis, the KREMLAS book. Exception: the floor plan versions of KREMLAS use the room programmes from tables 8 and 9 of the book (scenarios after Flemming et al. 1992). Inventory (`bestand.json`, 21 Nov 2026): 50 implemented (KREMLAS since 23 Nov 2026 as a project of its own, `kremlas/`, status “verschoben”, moved), 18 included as a version within another app, 9 postponed, 2 description only, 1 images only.

## Generator

Method families, following the groups in `bestand.json`:

- **Packing and layout (evolution strategy):** `dichte-packungen-1` minimises the overlap of random rectangles (idea by Elezkurtaj and Franck); `kremlas-dichte-packung` (since 23 Nov 2026 a project of its own in the AI Lab, method in `kremlas/METHODE.md`) packs rooms of fixed area with collision detection (separating axis theorem) and virtual springs for required adjacencies, up to the derived floor plan with doors; new (23 Nov 2026) a search for valid floor plans (doors, minimum widths, areas): evaluation f3 on the derived plan during selection, many short runs instead of one long one, local repair (memetic), maximin selection; `ueberlagerungsflaechen` (overlapping areas).
- **Cellular automata and growth:** `einfaches-wachstum` (simple growth, probability p), `diffusionsfeld-wachstum` (potential field, Batty ch. 3), `schneeflocke` (snowflake, Reiter); as a large model `wachstumssimulation` (access graph, potential field, plots; thesis ch. 3.4.1 and 6).
- **Agents and self-organising path systems:** `wegesystem-selbstorganisation` (markings, hill climbing or roulette wheel; Schweitzer), `active-walker` (Batty ch. 5), `optimiertes-wegesystem` (agent parameters via a genetic algorithm); plus `facs` and swarms.
- **Path finding and graphs:** `a-stern` (A* on the grid), `wegenutzung` (frequency of use on A* routes), `gravitation` (flows after `F_ij = P_i · P_j / d_ij²`).
- **Location models and land market:** `thuenen-ringe` (highest bid rent), `alonso` (location and firm size), `krugman` (centripetal and centrifugal potentials), `zentrale-orte` (central places after Christaller).
- **Segregation:** `segregation-standort` (after Schelling), `mietpreisdynamik` (rent dynamics, with a rent landscape).
- **Forms and recursion (VBA):** `vba-rekursion` (branching storey by storey), `vba-2dwachstum-1` (random spread of cubes).

Common to all: randomness only with a seed (`_gemeinsam/zufall.js`, mulberry32), one step = one time step or one generation, parameters with the ranges and defaults of the original, versions of a program as a choice within one app.

## Checks

Fidelity to the original and expected behaviour, not authenticity against real examples:

- **`node --test` per app** (`test/*.test.mjs`): a recalculated example per rule, edge cases, same seed → same run, a behaviour from the description (for example “degree of segregation rises”, “ring order A–C–B”). As of 23 Nov 2026: 49 apps, 545 tests, all green (plus KREMLAS with 40 tests in its own folder).
- **`pruef_ausdruck`** in `app.json`: key figure within the expected range after n steps; **`pruefe_apps.py`**: browser, light/dark, 1440/390 px, screenshots for review; **`pruefe.py`**: required files, required links, no DOM in `modell.js`.
- **Measurement over many seeds** when the model changes (KREMLAS: share of fully solved runs after 100 … 2000 generations; hits of the floor plan search per run and version, `kremlas-dichte-packung/QUELLE.md`).

## Design signature

The models capture process and structure, not style. Form emerges from local rules, agent behaviour or optimisation against an objective function (overlap, adjacencies, bid rent, tolerance); the same rules yield different but similar patterns depending on the seed. No app reproduces the signature of an office or an architect. What is preserved is the signature of the original programs: rules, orderings, rounding and defaults, documented passage by passage in `QUELLE.md`. What stays with the human are settings and interventions: parameters, room programme and topology (KREMLAS), placing markets, walls, paths and targets with the mouse, pinning and moving rooms, choosing a version, selecting and assessing results.

## What works

- **Recipe with a template** (`REZEPT.md`, `_vorlage/`, `neue_app.py`): one app = one folder, the only central file is `bestand.json`; this way several agents work in parallel in packages (`_pakete.json`).
- **Model without DOM, randomness passed in, rules as separate functions** (`_vorlage/modell.js`): therefore testable with `node --test` and reproducible.
- **Shared frame** `_gemeinsam/sim.js` (control panel, seed and parameters in the address, DE/EN, light/dark, `window.SIM` for checks).
- **`QUELLE.md` with “Übernommen” (adopted) and “Bewusst geändert” (deliberately changed),** every rule with a reference to the original procedure: fidelity becomes verifiable.
- **Versions instead of near-copies** (`REZEPT.md`, “Parallel arbeiten”, working in parallel): 18 programs live as an option in another app.
- **Whoever has only the link can continue the work:** required links to `quellcode.zip` and `AGENTS.md` in every app (`_vorlage/index.html`).

## Pitfalls

- **Randomness seeded from the clock** (`Randomize`, `new Random(...)` per object): replaced by a fixed seed; the original had, for example, at most 1,000 different starting individuals (`kremlas-dichte-packung/QUELLE.md`).
- **Numbers as in the original:** Delphi’s rounding (12.5 → 12), Single instead of Double (`Math.fround`, `Float32Array`), ties that in the original were decided by the last x87 digit (`wachstumssimulation/QUELLE.md`); unstable sorting in C# (`kremlas-dichte-packung/QUELLE.md`).
- **Copying quirks literally can paralyse the model:** in KREMLAS, about half of the springs in the star pulled in the wrong direction, and between rooms that touched each other no spring acted at all; the first version had copied both literally. Fixed on 22/23 Nov 2026, together with several spring rounds per child (slider, original 2), effect measured over many seeds (`kremlas-dichte-packung/QUELLE.md`). Fix and name program errors, keep quirks (`REZEPT.md`, “Grundsätze”, principles).
- **Incomplete sources** (`bestand.json`, field `hinweis`): missing ZIPs reloaded from the old website; description only in the thesis or very brief → infer the rules from the source code; only SWF without a description, or only images → postpone instead of guessing rules.
- **Delphi sources in cp1252** (`iconv -f cp1252 -t utf-8`); never run an .exe (`REZEPT.md`).
- **`bauen.py` run in parallel** interferes with itself because it deletes `site/`: only the coordinator builds; `pruefe_apps.py` needs no build (`REZEPT.md`).

## Open

The remaining programs (postponed, description only, images only), among them the Flash sketches Fibonacci 01/02. A public repository per app (`repo: null` in `app.json`). A comparison of the results with real cities or plans (corpus) is missing; whether the models are suited to reproducing a design signature is still open.
