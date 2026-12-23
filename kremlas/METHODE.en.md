# Method: KREMLAS · Dense packing

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · As of 28 Nov 2026 · Licence CC BY 4.0

**App:** https://entwurfsforschung.de/lab/grundrissstudie/kremlas/ (tabs of the Floor plan study since 29 Nov 2026; previously lab/kremlas/, which redirects) · **Source code:** `kremlas/` in the entwurfsforschung repository, `quellcode.zip` next to the app · **Entry point for agents:** `AGENTS.md`, deviations from the original: `QUELLE.md`

## Question

How does a computer find a floor plan when only the rooms, their areas and their adjacencies are known – and when is the result a floor plan that works (doors, minimum dimensions)? The starting point is the layout solver "Dense packing" from the DFG project KREMLAS (2009–2011); here it is re-implemented faithfully in substance and extended.

## Model and sources

- Starting point of the whole development: T. Elezkurtaj, G. Franck (2002): *Algorithmic Support of Creative Architectural Design.* Umbau 19, pp. 129–137, https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design.
- Original program: C# solution `Einpassung_21.sln` (Reinhard König, Computational Planning Group), repository cpg_all, `Source/Kremlas/` (https://bitbucket.org/koenigr/cpg_all).
- D. Donath, R. König, F. Petzold (eds.): *KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau.* Weimar: Verlag der Bauhaus-Universität 2012, urn:nbn:de:gbv:wim2-20120509-16504 (ch. 5, 9, 12).
- Room programmes with 8 and 10 rooms: book, tables 8 and 9 (scenarios after Flemming et al. 1992); 6 rooms assumed.
- Collision detection after the separating axis theorem (method after Cozic), formulated independently for axis-parallel rectangles.
- Minimum width of the hall: DIN 18040-2:2011-09, *Barrierefreies Bauen – Planungsgrundlagen – Teil 2: Wohnungen* (barrier-free building, part 2: dwellings); the other minimum widths are assumptions (DIN 18011 has been withdrawn).

## Representation

An individual is a list of axis-parallel rectangles ("genes") with fixed area in a bounding rectangle (500 × 430 px; in the floor plan versions 50 px = 1 m, field 10 × 8.6 m). Position and aspect ratio are free. L-shaped rooms consist of two genes (main part and leg, reference `r` to the room). Required adjacencies are pairs of room numbers; the outside has the number −1. A plan is derived from the packing: rooms grow into the leftover space, small overlaps are split, doors sit in the middle of shared walls.

## Corpus

No corpus of real floor plans. The benchmark is the original program (source code, default settings, book). The room programmes come from the book or are declared assumptions.

## Generator

Hybrid evolution strategy (μ+λ) or (μ,λ): recombination (partially mapped crossover over the room numbers), mutation (displacement N(0, σ), change of proportion, inversion), then "development" of each child through collision detection (boundary, change of proportion, repulsion). With a topology, virtual springs pull required neighbours together; springs and collision detection alternate several times per child (spring rounds). Selection separately by f1 (overlap Sg) and f2 (distances), as in the original; with minimum dimensions, f3 (evaluation of the derived plan: doors measured gradually, widths, areas, overlap, L shape) replaces the criterion f2. The search for solutions starts many short runs with new seeds, refines near-solutions locally (memetic) and picks hits among them that differ as much as possible (maximin).

## Regenerating models (Palladio)

Tab `palladio/`: room programme, doors and mirror axis of eight villas from the Palladian grammar (G. Stiny, W. J. Mitchell 1978, doi:10.1068/b050005; G. Stiny, J. Gips 1978, doi:10.1068/b050199); rooms with half walls, halls made of parts, field in metres. The packing receives no positions, only the programme. New: mirror symmetry, room swap, similarity (intersection over union per room, mirrored plans equal), control closeness to the model (reconstruction to variants). Result: six of eight villas reconstructed with 92–98% similarity, Malcontenta 82%, Pisani (I-shaped hall) 48%.

## Regenerating models (Siza/Duarte)

Tab `siza/`: six houses of the Malagueira grammar (J. P. Duarte 2005, doi:10.1068/b31124; our own reconstruction, no corpus data), ground and upper floor separately; in the UF, stair and void are fixed; doors 0.80 m as in the grammar. Settings tuned per model (`werkzeuge/abstimmen.cjs`). Ground floors mostly 96–100% similar, upper floors with halls made of parts 54–99%.

## Regenerating real floor plans (floor plan collection, test)

No tab, an external test (`Grundrisse/sammlung/kremlas_test/` in the Planungsgrundlagen repository, report `BERICHT.md`): 100 flats from Swiss Dwellings, as different as possible (Standfest et al., doi:10.5281/zenodo.7788422, CC BY 4.0), rotated straight and handed over as a programme in the format of the models. First run (27 Nov 2026, modell.js unchanged): 60 valid, similarity 0.54 among the valid ones. New as a result (27 Nov 2026, all only effective if the programme specifies it): field as a polygon with façade and interior edges, also with slanted outer walls (`feld.umriss`, `feld.kanten`), landing in front of the flat door as neighbour −1 (`feld.eingang`), wall thickness (`feld.wand`), function measure "rooms with `opt.fassade` on the façade" (measured; with the parameter `funktion` also a criterion; the programme determines which rooms – in flats living, bedroom, dining), similarity also rotated by 90° (`dreh90`), area balance for narrow misses (`knapp`), chains of any number of parts via `opt.anker` (in the collection: halls of up to eight parts), controls tuned per group of room counts (`abstimmen.py` in the test folder). Results of the second run in the report. Experiment 3 (27 Nov 2026): gene pool from all distinct flats of the collection; the most similar cases (in general terms, by programme, room properties, graph and field, without room names) seed the starting population (`impfung`, case injection after S. J. Louis, J. McDonnell 2004, IEEE Transactions on Evolutionary Computation 8(4), 316–328); result in the report. Experiment 4 (27 Nov 2026): shape grammar and dense packing in three approaches (module `grammatik.js`, rules only on room properties): hierarchical (zoning with a circulation spine, KREMLAS per zone, assembly), rules on the finished plan, rules as mutation. For the flats of the collection, no improvement over KREMLAS alone (differences within the noise of two seeds); for programmes outside housing (office, school), the hierarchical approach finds valid plans in under 1 s, where KREMLAS alone finds none or rarely one in 150 s. Result in the report. Experiment 5 (28 Nov 2026): hierarchical approach on all 20 models of the app, plus general options `sym` (symmetrical zoning with an axis column), `festMeiden`, `festEingang` (band starts at the stair) in `grammatik.js`; improves neither Palladio (0.94 → 0.92, 3–6× slower) nor Duarte/Siza (more valid ground floors, but without similarity) – stays out of the app (`werkzeuge/hierarchisch_vorbilder.cjs`). Experiment 6 (28 Nov 2026): nested dense packing (module `verschachtelt.js`): groups from graph, properties or symmetry; KREMLAS first packs the groups in the field, then the rooms per group area (neighbours across the group boundary as connections `feld.anschluesse`), feedback and refinement of the overall plan; helps with the small-scale Siza ground floors (26 instead of 6 of 30 runs valid, upper floors 14 instead of 21), otherwise not (flats 52 instead of 60, Palladio equally valid but slower) – stays off (`werkzeuge/verschachtelt_vorbilder.cjs`). All figures and the answers to obvious ideas are in the section "Already tried" below and in chapter 10 of the documentation.

Tab `sammlung/` (28 Nov 2026): every regenerated flat of the collection can be opened in the app with "Open in KREMLAS" (outline with façade and landing, plan of the batch run as the start) and computed further there. Whole collection (28/29 Nov 2026, reconstruction, 60 s, seed 1): 8,991 of 12,980 flats translatable, 4,956 valid (55%), 5,984 with a functioning layout (67%: all doors, overlap ≤ 0.5 m²); only these are shown on the map of the collection in the mode "Plans: KREMLAS", drawn like the originals. Two-storey flats as a house, as for Duarte/Siza (stair as a room with fixed dimensions, fixed in the UF, landings in adjacent rooms; 180 s, because a house needs about three times the computing time): 309 translatable, 77 valid in both floors (25%), 109 functioning (35%, in addition stair reachable); rejected: more than two floors, no stair or a slanted stair, floors offset.

## Checkers

- `node --test` in the folder `kremlas/` (79 tests, 28 Nov 2026; of which 7 for `grammatik.js` on general test programmes: office, symmetrical programme, floor with stair, and 6 for `verschachtelt.js`): rules of the original recomputed (rounding as in C#, collision, springs, selection), behaviour over several seeds (star solved, floor plan with doors), plan check on hand-made examples, search repeatable.
- `py -3.14 simulationen/pruefe_apps.py kremlas`: browser, light/dark, 1440/390 px, `pruef_ausdruck` (valid plan after 400 generations).
- A plan is valid if every required adjacency has a door (shared wall ≥ 1.1 m), overlap < 0.05 m², every room has its minimum width and ≥ 95% of its area, and L parts touch along the minimum width and are flush.

## Signature

The model captures arrangement and topology, not style. The same rules give different, equivalent floor plans depending on the seed. The human keeps the room programme, the adjacencies, the minimum dimensions, the L shape per room, dragging single rooms and the choice among the solutions found.

## What works

- Fix and name bugs, keep peculiarities: the spring direction and dead springs on contact were bugs of the original; only after fixing them did the rooms visibly pull together.
- Evaluate what is checked at the end: only f3 on the derived plan made valid floor plans frequent (before that, no valid run).
- Gradual instead of stepped error measures (doors as distance + missing wall length), so that selection and refinement see small progress.
- Many short runs instead of one long one: hits come almost always early or not at all.
- Circulation first (experiment 4): where many rooms depend on a hall (office, school), the grammar fixes the band with enough connection length and KREMLAS only packs the zones – valid in under 1 s instead of never. For flats with few, interlocking rooms, the zoning brings nothing.
- Zoning only fits if it matches the order of the model (experiment 5, 28 Nov 2026): for Palladio (grid with composite halls on the axis) and the Siza upper floors (chains of halls around stair and void), the hierarchical approach does not improve the reconstruction; KREMLAS alone reconstructs six villas almost completely in about 3 s. A grid would need its own, general zoning rule.
- Prior decisions only where they match the order (experiments 3–6, 28 Nov 2026): starting position from similar cases, zones from rules, room groups from the graph – everything that fixes the position of rooms before the packing negotiates it costs room to manoeuvre at the boundaries. It pays off only with a dominant circulation space (zoning) or with small-scale programmes that KREMLAS alone hardly solves (nested). Almost all valid plans of the hierarchical and the nested approach only emerge in the final dense packing of the whole programme.
- Measure on programmes that were not used for development: the grammar was strong on office and school; on day-care centre and two-flat storey (not used), KREMLAS alone was best.

## Pitfalls

- Sorting with lower bound 1 (`FitOverl` of the original) makes all almost valid plans equally good – sort f3 without this bound.
- Fixed minimum widths at 100% coverage make the packing jam; 96% coverage and splitting small overlaps solve this.
- Some programmes are geometrically almost unsolvable (10 rooms in a star: the minimum widths of the neighbours add up to more than the wall length of the hall); report this honestly instead of letting the search run endlessly.
- Rules on the finished plan that accept only steps lowering f3 get stuck in local minima immediately (experiment 4: 1 of 47 plans made valid, the random local search 8 in the same time); a zoning that only balances areas overlooks the connection length along the hall (hall too short for the doors) – add both to the grammar or report them.
- A state from the search cannot be recomputed from seed and generation alone if it was refined; it is therefore passed on directly (`SIM.lade`).
- Models that do not pass the own check limit every reconstruction; check first (`vorbild_pruefen.cjs`); for real flats, only 35 of 100 passed at first (doors on room remnants, thick walls), 49 after closing the walls.
- Similar programmes do not mean similar arrangements: the positions of the most similar case out of 7,890 flats overlapped with the target only by 0.08 (experiment 3); duplicate detection is not enough for a strict leave-one-out, exclude almost identical cases (≥ 0.5) explicitly.
- One run per variant is misleading: baseline 60 and 57 valid flats with two seed groups; do not interpret differences below about 4 of 100.

## Already tried: answers to obvious ideas

Anyone who wants to improve KREMLAS often comes up with the same ideas. This table says which of them were measured and with what result, so that nobody starts from scratch. Measured on the 20 models of the app (Palladio, Duarte/Siza) and on 100 real flats from Swiss Dwellings (150 s each), plus office, school, practice, workshop, day-care centre and two-flat storey. Details: chapters 9 and 10 of the documentation (https://entwurfsforschung.de/lab/doku/#kremlas), report `Grundrisse/sammlung/kremlas_test/BERICHT.md` in the Planungsgrundlagen repository.

| Idea | Result | Status |
|---|---|---|
| Room shapes as genes (rectangle, L, T, cross, U) instead of the adopted shape | valid plans, but composite halls much worse (Malcontenta 76 instead of 93–99%) | discarded |
| Island model, populations with exchange, also with mixed strategies | no gain, loss with the same strategy (islands converge on the same plans) | discarded, independent runs |
| Late acceptance, topology first (force-based), fresh random plans per generation | harmful | discarded |
| Align walls, fixed rooms untouchable | neutral or mixed | off |
| Mirror room cluster, shift walls | individual models gain, others lose; tuned per model over two seed groups | controls in the app |
| Split rooms into parts step by step | harmful (58 and 55 instead of 62.5%) | discarded |
| Subdivision instead of packing | useful in steps (packing → wall network → shift walls); a joint chromosome doubles the search space | first building block "Shift walls" |
| Field as a polygon, slanted outer walls, wall thickness, chains of halls, area balance for narrow misses | flats valid as often (58 instead of 60), more similar (0.58 instead of 0.54), slanted ones can be regenerated for the first time (10 of 17) | options in the model |
| Function measure "rooms needing a façade on the façade" as a criterion | 81 instead of 62% functioning plans, about 7 fewer valid ones | option `funktion` |
| Gene pool: similar floor plans from a collection seed the starting population (case injection) | no measurable effect (54–63 against 59); even the original as the case only 65; the starting position is not the bottleneck | option `impfung`, off |
| Hierarchical shape grammar: circulation as a band, zones, KREMLAS per zone | office and school in under 1 s (alone 0–2 of 3); flats 57 instead of 60; on programmes not used for development (day-care centre, two-flat storey) KREMLAS alone better | `grammatik.js`, off |
| Rules on the finished plan (create a door, align, piece of hall) | makes 1 of 47 invalid plans valid, random local search 8 | off |
| Rules as mutation operators | no effect (56/57 against 60/57) | off |
| Symmetrical zoning (Palladio), band from the stair (Siza UF) | no better reconstruction (0.94 → 0.92), 3–6× slower | options `sym`, `festMeiden`, `festEingang`, off |
| Nested packing: first room groups in the field, then rooms per group | Siza ground floors 26 instead of 6 of 30 valid, upper floors 14 instead of 21, Palladio equally valid, 0.91 instead of 0.94 and slower, flats 52 instead of 60 (35 without refinement), other building types worse | `verschachtelt.js`, off |
| **Floor plan study 5/6 Dec 2026** (1,050 flats with a proven solution, development and test split, pre-registered, paired, Holm; Planungsgrundlagen `Grundrisse/testfeld/`): shifting walls at the end of each run (`wand`) | test split 74.5 → 82.0 % valid, ≥ 11 rooms 38 → 52 % | **default for flats** (houses not tested, off) |
| Shorter runs (200 or 100 instead of 400 generations) and a more thorough repair at the end of each run (2,400 instead of 800 attempts) | with `wand`: 84.7 and **88.8 %** on the test split, ≥ 11 rooms 67 % | **default of the free search** in the app |
| Ruin & recreate (re-insert rooms that break rules, `ruin`), race of parallel runs (`wettlauf`), stochastic ranking (`rang`) | +1.5 / −1.0 / +1.8 points, within the noise; diagnosis: the bottleneck is the arrangement as a whole, local changes rarely rescue it | controls, off |
| More work per run: repair 5 or 10 instead of 3 parents, 4,800 repair attempts, automatically drag a room into the largest leftover area (rounds D4b, D5, 6/7 Dec 2026) | −4.2 / −6.6 / −3.4 / −2.1 points; every longer run costs restarts within a fixed budget (hard tasks 5–8 instead of 15 runs) | control `reparieren`, off; dragging not adopted |
| Less work per run: repair 1 or 2 parents, 50 generations (round D6) | −0.4 / −1.5 / −3.1 points; the default is ahead in every direction, the end-of-run controls are exhausted | – |
| Exact solver CP-SAT (OR-Tools) with the same budget | 80.8 % valid, better than the old baseline on large programmes; solves different tasks than KREMLAS, with KREMLAS in turn on one core 94.8 % (computed) | since 6 Dec 2026 switch “Server solver” (service on entwurfsforschung.de, after 3 s without a hit), model Planungsgrundlagen `cpsat.py` |
| Furniture in the search (floor plan study B3c, 9/10 Dec 2026): programme g (bathroom wide enough for a bathtub or shower), alongside programme h (also wider living rooms); choice between the two chains by a check without the original (façade, access, furnishing with the SpatialTimber Furnisher, bathroom rule), fewer defects wins | habitable (furnishable, façade, reachable) on the test split 70.3 → **81.1 %** (+10.8 points, 95 % CI +8.2…+13.5); wider rooms alone bring no gain (−0.2 and −7.8 points); a second chain runs for 46 % of the pairs | since 10 Dec 2026 switch “Habitable” in the Collection tab (on), modules `bewohnbar.js`, `moebel.js`; report Planungsgrundlagen `Grundrisse/testfeld/bewohnbar/BERICHT_B3c.md` |
| Rules n (floor plan study, 16 Dec 2026, requested by Reinhard König): minimum clear width by room type (rooms 2.0 m, kitchen 1.5 m, hall, bathroom, ancillary rooms 1.0 m; per part at most as in the original), balcony with its long side on the façade (`aussenlage` 0.8), no narrow arms on clipped parts (`schmal`) | 100 flats of the test split, passed (stage 1 and furnishing): evolution alone 26 → 21 (valid 80 → 27, the raised widths are rarely reached); with CP-SAT (chain 2) **15 → 37**, balcony end-on 21 → 0, too narrow 42 → 29 | since 16 Dec 2026 default of “Habitable” (programme n/nh), `?regeln=b3c` as before; `cpsat.py --aussenlage`; measurement in `QUELLE.md` |

Not yet tried, and suggested by the findings: a "grid" zoning (columns and rows, rooms across several cells) for Palladio and office buildings; a band made of several parts following the chain of the circulation space; halls with their own access (the workshop remains unsolved); automatic choice of when zoning or nesting applies; statistics from a collection about structure (which properties on the façade, which rooms around a hall) instead of coordinates; a graph pre-check for geometrically impossible programmes.

Candidates for a version after n2 (23 December 2026, ideas from the SpatialTimber hub, github.com/Bauhaus-InfAU/SpatialTimber, Apache-2.0, `stc/floorplan-designer/toolbox.md`; checked against this table, not yet measured; requested by Reinhard König):

| Idea | Why it suggests itself | First step |
|---|---|---|
| Width repair at the end of a run: keep the room topology, choose the wall positions along each axis by dynamic programming so that every clear minimum width holds (after the hub's strip cutting, used there for apartments within a storey) | with rules n2, 81 % of the failing Swiss tasks fail at a space that is too narrow; in the second follow-up test, 97 of the 116 unsolved tasks were only too narrow. Zoning as a whole did not help (trial 4), hence a repair, not a construction | on development tasks with the defect "too narrow": share the repair rescues without breaking other rules |
| Shortfall per rule when choosing between the chains (`bewohnbar.js`, `besser`): with the same number of defects, the smaller shortfall wins (missing area / minimum area, narrow area / room area, every other violation 1; after "requirement-shortfall" in the hub) | in the search, missing width and narrow area already count gradually (`modell.js`, 1 m² of narrow area = 0.2 m of missing width); the choice between the chains counts only defects so far and takes the first on a tie | count ties in the runs, then a paired comparison on development tasks |
| Pre-check of the outline: narrow outline parts (grid cells in no square of the minimum width inside the outline; "outline-narrow-parts" in the hub) and façade capacity (a minimum length of straight façade per room that needs one) | in the floor plan study the rules are per part at most as strict as the original, so the original itself is a solution: there a diagnosis, not an exclusion. For free programmes in the app, the "graph pre-check" above | exploratory, on the 9,989 runs of the released version: do narrow outline parts predict the defect "too narrow"? Adopt the hub's values (0.625 m grid, 2.5 m façade per room) only after deriving them ourselves |
