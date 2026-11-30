# Method: Parametric Planning Catalogue

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · As of 23 Nov 2026 · Licence CC BY 4.0

**App:** https://entwurfsforschung.de/lab/parametric-planning-catalogue/ · **Source code:** `katalog/` in the entwurfsforschung repository, a `quellcode.zip` per app (contains `katalog/<app>/`, `katalog/_gemeinsam/`, `simulationen/_gemeinsam/`) · **Entry point for agents:** `katalog/REZEPT.md`, `katalog/bestand.json`, then per app `AGENTS.md` and `QUELLE.md`

File names, folder names and identifiers in the code are German; they are quoted here unchanged.

## Question

The Grasshopper modules of the Parametric Planning Catalogue (2020) are re-implemented one by one as web apps: faithful in substance to the procedures, parameters and terms of the .gh files, running in the browser without Rhino, open to further development. In addition, the viable models from the DeCodingSpaces Lab (research projects, workshops, tools 2018–2020) form a section of their own. The collection shows the building blocks of integrated planning – visibility, parcellation, street networks, water, terrain, land use, optimisation – in such a way that every procedure can be watched step by step and explored with the sliders of the original.

## Precedents and sources

- **Catalogue:** Parametric Planning Catalogue, DecodingSpaces · ECL-AA · InfAR (Chair for Informatics in Architecture and Urbanism), Bauhaus-Universität Weimar, 2020; https://infar-buw.github.io/parametric-planning-catalogue/, sources https://github.com/infar-buw/parametric-planning-catalogue, **MIT licence** (Copyright (c) 2020 infar-buw). Authors per module (Martin Bielik, Ekaterina Fuchkina, Martin Dennemark, Ondřej Veselý, Reinhard König) in `bestand.json` and QUELLE.md.
- **Components:** DeCodingSpaces Toolbox, https://github.com/Bauhaus-InfAU/decoding-spaces-toolbox (**GPL-3.0**; rebuilt in 2026 from the 2021/2023 binaries, with documentation `docs/measures.md`, `docs/visibility.md`, `docs/migration.md`, `docs/review-2026-11.md`, `docs/research/legacy-generation.md`), Grafit, https://github.com/Bauhaus-InfAU/Grafit (**MIT**). The apps read definitions, formulas, defaults and edge cases there and implement them in their own code – **no code taken from the GPL toolbox**; every QUELLE.md names the exact files under “Abgleich mit dem Quelltext” (comparison with the source code).
- **DeCodingSpaces Lab:** https://toolbox.decodingspaces.net/#lab (Computational Planning Group, Bauhaus-Universität Weimar). The Lab pages state no licence; Grasshopper files, page texts and papers are only read. Precedents include Bielik et al. 2019 (SSS12, multiplier effect), König, Bielik, Schneider 2018 (SimAUD, urban dynamics), Miao, König et al. 2018 (IJAC, https://doi.org/10.1177/1478077118798395), Gavrilov et al. 2020 (Procedia Manufacturing 44, https://doi.org/10.1016/j.promfg.2020.02.214, Magnetizing Floor Plan Generator; source code without a licence, only read), Osintseva et al. 2020 (SimAUD, DigiWo), Morschek, König, Schneider 2019 (SimAUD, flooding), Veselý, König 2018 (public transport isochrones).
- **Further precedents** per app, for example polysplit (G. Rimša, MIT) for parcellation by area, Gismo (Dj. Spasić, GPL-3, procedure only) for rainwater runoff as vectors, SpiderWeb (R. Schaffranek) for the grid graph of the serpentine roads, EPANET (L. Rossman, US EPA, MIT) and the gradient method of Todini & Pilati (1988) for the pipe networks; isovist literature: Benedikt (1979, https://doi.org/10.1068/b060047), Batty (2001, https://doi.org/10.1068/b2725), Turner et al. (2001, https://doi.org/10.1068/b2684).
- **Deliberately different:** example scenes instead of Rhino geometry, fixed seed, a “step” as a computation step, fixed program errors of the original (per app under “Bewusst geändert”, deliberately changed); where the 2026 toolbox documents old errors (for example the standard deviation of the isovist as a sum of absolute deviations), the apps compute with the corrected definition and say so.

## Representation

Planar geometry in metres (y pointing down), seen from above: polygons (buildings, blocks, plots), street networks as segments with a dual segment graph in both directions of travel (`Geo.richtungsGraph`, costs after DeCodingSpaces 2020 `kL·d/l_max + kW·θ/180°` or toolbox v2), rays for 2D isovists, elevation grids for terrain (bilinear, hillshading and contour lines), pipe networks as a node–edge graph with hydraulics in SI units. Model (`modell.js`, without DOM) and interface (`app.js` with the frame `simulationen/_gemeinsam/sim.js`) are separate; shared building blocks in `katalog/_gemeinsam/` (`geo.js`, `szenen.js`, `karte.js`).

## Corpus

No corpus of real cities. The yardstick is the modules themselves: the .gh files (converted to XML with Rhino 8’s GH_IO.dll without Rhino; sliders with value and range, value lists, notes, wiring, clusters, C#/Python scripts), descriptions and GIFs of the catalogue, the source code of the toolbox and Grafit. Example data of the catalogue that serve as a touchstone are kept with the tests (EPANET networks `Testnet.inp`, `hydroanalysis1.inp`, MIT). The scenes (a town with a street grid, blocks, buildings, a square and a church; terrain with a mountain and valleys) are generated by `szenen.js` with a fixed seed – comparable to the Rhino files, but not identical. Inventory (`bestand.json`, 23 Nov 2026): catalogue 27 modules – 24 implemented as a web app, 1 as part of an app (Placement on Parcel in “Vom Straßennetz zum Gebäude”, from street network to building), 2 not implemented (with reasons); DeCodingSpaces Lab 23 entries – 9 implemented, 7 covered by existing apps, 7 without a model of their own (with reasons).

## Generator

Per module the procedure of the .gh file, playable as steps:

- **Visibility:** isovist from a point, as a field on an analysis grid (flood fill from the seed point), along a path with a profile chart, visibility of objects (ray hits per edge/building); 17 measures following the definitions of toolbox v2.
- **Parcellation:** slicing tree after `STreeExtended` (street edge, split ratio, back to back), Voronoi from boundary points with Network Smooth (chains, anchors), subdivision by area with the shortest cut (polysplit), edge offset by betweenness, plots from the street network (smallest cycles) with a slope filter.
- **Networks:** shortest path (simple, Dijkstra, Floyd–Warshall) in the directed segment graph, street hierarchy from weighted betweenness (Brandes, weights for town entrances and points of interest), genetic optimisation of street networks (instruction tree as chromosome, two objectives length and closeness, SPEA2-like selection).
- **Terrain and water:** serpentine roads as the shortest path with steepness costs on an 8-neighbour grid graph, ring roads from scored cells up to the target area, rainwater runoff as a D8 grid with catchments and as flow lines, exposure of streets in heavy rain, water pipeline and water network with pipe network calculation (Hazen–Williams, gradient method) and automatic pipe sizing.
- **3D and development:** 3D isovist (rays on an angular grid against prisms, categories sky/obstacle/ground), chain street network → blocks → plots → building envelopes → buildings with templates on plots, wind direction and load per plot from a wind rose, street growth following water runoff (procedure after Procedural Cities with terrain height as a grey value).
- **DeCodingSpaces Lab:** multiplier effect (feedback movement potential ↔ land use), urban dynamics (grid and network city, system dynamics), urban synthesis (workshop chain with space syntax measures), magnetizing floor plan generator (grid, corridors, quasi-evolutionary), urban block generator (setback areas, actions), flooding (rising water level, priority flood), density field (GSI per radius), visual depth (visibility graph, breadth-first search), public transport isochrones (walking and line network with headways).
- **Land use:** iterative distribution of housing, commerce and industry by profiles of centrality, accessibility, perceived distance and mutual attraction (roulette wheel, density limit).

Randomness only with a seed (`simulationen/_gemeinsam/zufall.js`); sliders and clicks compute to the end immediately, as in Grasshopper; “Zurück” (back) and “Start” show the process from step 0.

## Checks

Fidelity to the module and expected behaviour, not authenticity against real cities:

- **`node --test`** per app and for `_gemeinsam/`: recalculated examples (isovist in empty space = circle, room 20 × 20 m, occlusion behind a wall; T junction with both cost formulas; pipe, parallel pipes and loop against hand calculation or Hardy Cross), edge cases, same seed → same run, a behaviour from the catalogue description (for example every plot keeps a street edge, entrance segments become main streets, steep streets across the slope are strongly affected). As of 23 Nov 2026 (round 3): 33 apps and 81 shared tests, all green.
- **Counter-check against original data:** the pipe diameters from the sizing loop of the original (`hydroanalysis1.inp`, 708 nodes) give at most 1.49 m/s in our own solver at the limit of 1.5 m/s, and pressures from 2.5 to 15.9 bar – exactly the range the module aims for.
- **`pruef_ausdruck`** in `app.json` (a domain key figure after the preview steps) and **`katalog/pruefe_apps.py`** (browser, light/dark, 1440/390 px, start/pause/step/back, required links, no horizontal scrolling, tile images); **`pruefe.py`** checks the build (required files, link to the catalogue entry, source package, reasons for every module not implemented). Screenshots are looked at.

## Design signature

Not at all in the sense of a style: the modules are tools for analysis and planning. Whatever stance they carry lies in the defaults set by their authors (weights, thresholds, profiles) and stays visible and changeable. The decision which variant is fit for purpose stays with the human.

## What works

- **Reading .gh without Rhino:** GH_IO.dll → `GH_Archive.Serialize_Xml()`, then small extraction scripts for sliders, wiring, clusters and scripts (`katalog/REZEPT.md`).
- **Shared building blocks** in `katalog/_gemeinsam/` (tidied in round 3, 23 Nov 2026): `geo.js` (isovist, directed segment graph with radius, Voronoi, polylines), `szenen.js` (town, neighbourhood, terrain), `karte.js` (colour scales, profile, terrain with cache), `axonometrie.js`, `flaechen.js`, `generierung.js` (instruction tree, slicing tree), `hierarchie.js`, `hydraulik.js`, `raster.js` (priority flood, shadowcasting, marching squares) – 81 tests in `_gemeinsam/test/`. During the move the behaviour of every app stayed the same: a fingerprint of the state after the preview steps (fixed seed, 6 digits, SHA-1) was identical before and after for all 33 apps, and the drawings of the axonometry apps were pixel-identical.
- **Source code as referee:** assumptions from round 1 (undirected graph, own cost formula, isovist moments, slicing tree rules, Network Smooth) were checked against the toolbox source code and corrected; the apps give both definitions where the original differs from today’s.
- **One step = one computation step** makes procedures visible (search front, growing betweenness, cut by cut, iteration of the gradient method).

## Pitfalls

- **Licences:** catalogue MIT, toolbox GPL-3, Gismo GPL-3, Procedural Cities (phiresky) AGPL-3, Magnetizing Floor Plan Generator without a licence, Lab pages without a statement, some papers CC BY-NC-ND → adopt procedures only, no code; name sources with their licence.
- **Lost versions:** part of the code of the 2020 components is lost; the 2026 toolbox deliberately computes differently. Solution: compute according to the documentation of the old version (migration and review notes) and name the deviations.
- **Errors in the .gh files** (swapped sliders, division by zero, a maximum that does not run in Flow Paths) are fixed and named.
- **Shared path through buildings:** the first shared scene path ran through buildings; the apps now form paths from the street network.
- **Parallel agents in the same worktree:** change shared files only with Edit at your own place, then run all affected tests.

## Open

- Not yet unified (slightly different versions): `remap` 0…1 (serpentinen, ringstrassen, nutzungsverteilung, wasserbasiertes-wachstum), polyline smoothing open/closed (serpentinen, ringstrassen), `imGebaeude` (isovist apps).
- Lab: “Dynamic Urban Development Model” as a coupling of urban dynamics and urban synthesis; a real wind rose for Weimar from the Global Wind Atlas (CC BY 4.0, citation statement and Davis et al. 2023) – the data sit behind an internal API and have to be fetched once in the browser (“Plot data”).
- Unresolved without the old source code: meaning of “d” in the legacy cost formula, smoothing in Flow Paths, PISA selector of the network optimisation, factor 0.00005787 in the water network (now stated as a peak factor of 5, an assumption).
