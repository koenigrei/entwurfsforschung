# KREMLAS · Dense packing

KREMLAS is an evolutionary method that generates floor plans from a room programme. Rooms of fixed area, required adjacencies and an outline go in; arranged rooms with walls and doors come out. It was developed in the DFG project KREMLAS (2009–2011) at the Bauhaus-Universität Weimar, building on an idea by Tomor Elezkurtaj and Georg Franck. Since November 2026 it runs as a web app in the AI Lab of entwurfsforschung.de, and in the process it has been developed much further. This documentation tells where the method comes from, what we changed, how it regenerates the floor plans of Palladio's villas and of Álvaro Siza's houses in the Malagueira, and which improvements we tested, with all measurements.

**The key findings at a glance:**

1. **Origin.** The starting point of the whole development is the work of Elezkurtaj and Franck (2002). In the DFG project KREMLAS it became the layout solver "Dense packing": a hybrid evolution strategy with collision detection and virtual springs, described in the book by Donath, König and Petzold (2012).
2. **Faithful re-implementation.** The web app follows the C# program rule by rule. We found and fixed two bugs in the original: half of the springs pulled in the wrong direction, and rooms that touched each other received no pull at all.
3. **Floor plans that work.** Minimum widths per room, an evaluation of the finished plan (doors, widths, areas) and a search over many short runs turn the packing into usable floor plans. Before that, not a single run was valid under our checking rules.
4. **Regenerating models.** From a model, KREMLAS receives only the room programme, the doors and the outline, and it searches for the arrangement itself. We measure the overlap of each room with the model; mirrored plans count as equal.
5. **Palladio almost completely, Siza for the most part.** Seven of the eight villas are found again with 99–100% similarity, Pisani with 88%. The ground floors of the Siza houses mostly succeed completely when generated on their own; the upper floors with long, chained halls succeed much less often. Since 25 Nov 2026, ground and upper floor are generated together, with stair and courtyard on top of each other; the search finds such houses only rarely so far.
6. **Finding errors pays more than tricks.** The largest jumps came from fixed errors: the wrong spring direction, a door rule that was too strict for Siza, a wrong field frame in the overlap evaluation. Of twelve proposals from the literature, none brought a measurable gain on average over all models.
7. **The starting seed matters a lot.** The same villa is found completely with one search series and not at all with another. Reliable statements therefore need measurements over several search series; since 25 Nov 2026, default settings are adopted only if they win on two separate seed groups.
8. **Real floor plans and further ideas.** Of 100 real flats, KREMLAS finds a valid plan for about 60, now also with any outline, slanted outer walls and a measure of whether the living rooms lie on the façade. A gene pool from the collection, three combinations with a shape grammar and a nested packing (first room groups, then rooms) do not make the method better on average. A zoning with the circulation first, however, solves office and school programmes in under one second, and the nested packing solves the small-scale Siza ground floors (26 instead of 6 of 30 runs valid).

## 1 Origin

### Starting point: Elezkurtaj and Franck

The idea of generating floor plans by densely packing rooms goes back to Tomor Elezkurtaj and Georg Franck: [Algorithmic Support of Creative Architectural Design](https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design), published in *Umbau* 19 (2002), pp. 129–137. They distinguish concretely definable, "tangible" questions of a design, which can be handed over to an algorithm, from vague, context-dependent questions, which remain with the human. Packing rooms of fixed area under adjacency conditions is such a tangible question. The computer proposes arrangements; the designer chooses and intervenes.

### The DFG project KREMLAS

In the DFG project KREMLAS (2009–2011), creative evolutionary design methods for layout problems in architecture and urban planning were studied at the Bauhaus-Universität Weimar. The results are in the book edited by Dirk Donath, Reinhard König and Frank Petzold: *KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau* (Verlag der Bauhaus-Universität Weimar 2012). Chapter 5 describes the dense packing, chapter 9 the floor plan generator with the room programmes after Flemming, chapter 12 the doors. Two videos from the project show the method in motion: [Computational Floorplan Synthesis](https://vimeo.com/42206895) and [Packing mit Sichtfeldbewertung](https://vimeo.com/24671938) (packing with view field evaluation).

Besides the dense packing, the project developed subdivision methods with k-d trees and slicing trees. Katja Knecht and Reinhard König later compared both approaches: [Comparing two evolutionary algorithm based methods for layout generation: dense packing versus subdivision](https://doi.org/10.1017/S0890060414000237) (AI EDAM 2014).

### The original program

The program "Einpassung" (fitting) is written in C# (Windows Forms, Reinhard König, Computational Planning Group). It is in the public repository [cpg_all](https://bitbucket.org/koenigr/cpg_all) in the folder `Source/Kremlas/`: the evolution strategy in `REvo`, the individual in `RChromosome`, the springs in `RSpring`, the collision detection in `Collision`. The classes are dated 2010 and February 2011. Many parts of the book are prepared in the code but never called: the topology runs, the room programmes, the doors. The re-implementation has brought them together again.

## 2 The method

### Rooms as rectangles

An individual is a floor plan of n rectangles inside a bounding rectangle, 500 × 430 pixels in the original. Each rectangle is a room with a fixed area. Its position and its aspect ratio are free, with a lower limit for the shortest side. The goal is an arrangement in which the rooms do not overlap. The quantity to minimise is the overlap **Sg**: the sum of all intersection areas of the rooms plus the areas outside the bounding rectangle.

### Hybrid evolution strategy

An evolution strategy combines two procedures. Children are created by recombination of two parents (a section of the gene list is swapped, the room numbers are preserved) and by mutation: random displacement of single rooms, rarely with large jumps, change of proportion, inversion of the gene order. Then each child "develops" through collision detection. If two rooms overlap, both move aside by a part of the shortest separation vector (repulsion, force β) and change their proportion so that the area stays the same (force α). The collision test uses the separating axis theorem, in the original after Laurent Cozic, here formulated independently for axis-parallel rectangles. In (μ+λ) selection, parents and children compete; in (μ,λ), only the children.

### Springs for adjacencies

If two rooms are to be adjacent, a virtual spring pulls them together. A second criterion **f2** sums the distances of required neighbours plus the missing passage width. Selection picks one part of the parents by Sg and the other by f2. As soon as the best solution by Sg also reaches f2 below 1.5 · rooms, the split shifts (rules 20 and 21 of the book, thresholds from the code). The original knows two topologies: all rooms around a central room (star) and a corridor with three flats of five rooms each.

{{ABB_VERFAHREN}}

## 3 Re-implementation as a web app

### Faithful to the original

The web app was created in November 2026 as part of the Early Simulations, the re-implementation of the programs of the old website. Model and interface are separate: `modell.js` contains the pure logic without a screen and can be tested in Node, `app.js` the controls within the shared frame of the Early Simulations. Runs use a fixed seed; the same seed gives the same run. The original re-created the random generator for each room from the clock time and therefore had at most 1000 different starting individuals. The versions *Fitting* (state of the program), *Collision only*, *Topology: star* and *Topology: corridor* reproduce the procedures of the code; every deviation is listed in `QUELLE.md`.

### Two bugs and the spring rounds

During testing we noticed that the rooms hardly attracted each other according to the topology. The cause was two bugs in the original. First, the surcharge for missing passage width in `RSpring.AdditionalVector` was always positive. It always pushed a room towards the bottom right, no matter where the neighbour was, and so pulled in the wrong direction for about half of the springs. Second, `CalcSpringVector` and `AdditionalVector` only check real distances. If two rooms lie exactly against each other or overlap very slightly, which is the normal case after every collision round, the case falls through all checks: the spring is dead, even though the shared wall is too short for a passage. With seed 1, this applied to 20 of 96 open adjacencies.

After both corrections a new control was added: springs and collision detection alternate several times per child (*spring rounds*, two in the original). Only then do the rooms visibly pull together.

| Version (16 seeds) | fully solved before | fully solved after |
|---|---|---|
| Star, 8 rooms, after 100 generations | 4 | 12 |
| Star, 8 rooms, after 2000 generations | 10 | 16 |
| Corridor, 16 rooms, after 1000 generations | 3 | 12 |

### The floor plan generator

The *Floor plan* versions turn the packing into a floor plan generator, as described in the book. They are based on the room programmes with eight and ten rooms after Flemming (hall, courtyard, living, parents' bedroom, bedroom, kitchen, bathroom, 86 m² in total), prepared in the code in `REvo.GrowPolys`. We added an assumed programme with six rooms, today's default. Scale 50 pixels = 1 m, field 10 × 8.6 m. A plan is derived from the best packing: each room grows into the leftover space until it meets another room or the outer wall. On shared walls of required neighbours, a door sits in the middle, as in the book. The default is an assumed flat with the entrance at the hall; the star topology of the book can be selected.

## 4 Floor plans that work

### What counts as valid

A plan counts as valid if every required adjacency has a door, no rooms overlap, and every room reaches its minimum width and at least 95% of its area. With the state of the book, no run was valid under these rules: the shortest side could drop to 0.4 · √area, and the living room then became 1.3 m wide. There is no current standard with minimum widths per room type. For the hall, DIN 18040-2 applies (barrier-free flats, 1.20 m); the other values are declared assumptions based on usual furnishing: living 3.00 m, parents 2.80 m, bedroom and dining 2.40 m, kitchen 1.80 m, bathroom 1.60 m.

### Evaluate what is checked at the end

Minimum widths alone did not help; the stiff rooms got stuck on each other. The decisive step was a third evaluation **f3**, which evaluates the derived plan itself: missing doors, rooms that are too narrow or too small, overlap. It was important to measure doors gradually, as the distance between the rooms plus the missing length of the shared wall. This way, selection also sees small progress. In selection, f3 replaces the criterion f2. The plan splits small overlaps of up to 0.5 m, the wall moves to their middle, and so that every room keeps its area in the process, the rooms occupy 96% of the field.

### Many short runs

In the measurements, hits came almost always early or not at all. The search therefore starts many short runs with new seeds instead of one long one. A run ends at the first valid plan. Otherwise the result is refined at the end: single rooms are shifted a little or changed in proportion, and whatever does not worsen f3 is kept (a local search, memetic). Among the hits, the search selects ones that differ as much as possible (maximin). With six rooms, three floor plans are usually found in one to two seconds, with eight rooms in about 20 seconds.

### L-shaped rooms

For each room you can allow it to become L-shaped. It then consists of two rectangles, a main part and a leg, held together by an inner spring. An L is valid if both parts touch along at least the minimum width and are flush at one end; otherwise a T or a Z would result. With six rooms and an L-shaped hall and living room, the search finds three floor plans in a few seconds; with eight rooms, L-shaped rooms become valid much less often.

## 5 Regenerating models: the approach

### The question

Can the evolutionary method of KREMLAS find known floor plans again? The models are the eight villas of the Palladio Concept Study (grammar after Stiny and Mitchell 1978, room divisions after Stiny and Gips 1978) and six houses of the Duarte/Siza Concept Study (our own reconstruction of the Malagueira grammar by Duarte 2005), each with ground and upper floor. From the model, KREMLAS receives only what a room programme contains: outline, rooms with areas and shapes, doors as required adjacencies, for Palladio the mirror axis, for Siza the position of stair and void in the upper floor. Where the other rooms go, the dense packing has to find by itself.

### From the model to the room programme

Two small tools translate the models, `vorbilder_palladio.cjs` and `vorbilder_siza.cjs`. For Palladio, a room is the area of its grid cells including the walls between them, extended outwards by half a wall thickness. This way the rooms fill the interior without gaps. Dimensions are in metres, one Vicentine foot = 0.357 m. Composite halls (cross, T, I) are split row by row into rectangles; loggias are open to the outside and serve as the entrance. For Siza, the rooms fill the 8 × 12 m plot, the courtyards count as rooms, and rooms of the same function that touch each other form one room made of parts. The door width for Siza is 0.80 m, as in the grammar. The minimum width of a room is 0.8 · its shortest side in the model, leaving room for variants. Before every measurement we check whether the model itself passes our rules. Otherwise the reconstruction could never find it as valid.

### New building blocks in the method

- **Field per programme:** outline and scale per model instead of a fixed 500 × 430 pixels.
- **Mirror symmetry** (Palladio): rooms on the axis stay centred; the others form pairs, which after each development are brought to their averaged, mirrored position.
- **Room swap:** two rooms of similar area swap places, mirror pairs always on both sides. Otherwise the order of the rooms, once found, would remain almost fixed.
- **Rigid room shape:** a composite hall keeps the shape and dimensions of the model; only its position is free.
- **Fixed rooms** (Siza): stair and void stay where they are in the model.
- **Closeness to the model:** a control from 0 (free variants with the same programme) to 1 (reconstruction). It adds the deviation from the model to f3. With closeness > 0, every run goes to the end, and the valid plan that comes closest to the model is refined once more at the end.

### Measuring similarity

For each room we measure the overlap of its area in the plan with its area in the model, as intersection over union, averaged over all rooms. 100% means congruent. Mirrored floor plans count as equal: the plan is compared as it is and mirrored left/right, front/back and both, and the best position counts. In the app, the model is shown below the generated floor plan at the same scale and mirrored the way it fits best.

### Tuning per model

Which settings are best depends on the model. For each model, 18 settings were measured: rigid room shape on or off, two, five or ten spring rounds, and a coverage of 94, 96 or 98%, each with at most eight runs of 400 generations. The best one is preset when the model is selected (`werkzeuge/abstimmen.cjs`, result `werkzeuge/abstimmung.json`). Because the tuning is based on one search series, the values measured there are somewhat optimistic. The tables in the next two chapters therefore average over four search series.

On 25 Nov 2026 we re-checked the default settings: rigid room shape on or off, mirror room cluster and shift walls, each with four search series, and every change additionally on four fresh seeds. Only what wins on both seed groups was adopted. This showed that the choice of the rigid room shape per model had previously depended on the chance of the one search series (details in the chapter "Attempts at improvement").

## 6 Results: Palladio's villas

### Measurements

For each villa, four search series with the starting seeds 1, 51, 101 and 151, each with at most six runs of 400 generations, tuned default settings. **Best** is the best similarity over all series, **Mean** the average of the best similarity per series (a series without a valid plan counts as 0), **Series** the number of series with a valid plan. At closeness 0, KREMLAS searches for free variants with the same programme, and the similarity only shows how far they deviate from the model.

{{TAB_PALLADIO}}

### Comparison: model, reconstruction, variant

For each villa: on the left the model, in the middle the most similar reconstruction (closeness 1), on the right the most similar free variant (closeness 0), all at the same scale and in the position of the model. Green: rooms whose overlap with the model is at least 90%, otherwise light. The percentages are the similarities.

{{BILDER_PALLADIO}}

### Why Saraceno and Pisani are hard

Both models pass our own rules. What is hard is the path there. Pisani's hall is an I made of three rectangles that encloses two stanze in its recesses. If the parts are held only by springs, the cross bars often end up on the same side, or they cannot close around the stanze, because collision and springs act only in pairs. Only the rigid room shape holds the I together: from 48 to 88%. Saraceno has extremely unequal rooms, 14 to 186 m², and a T-shaped hall. Before the correction of the field frame (see "Errors and corrections"), the search with the first default setting found no valid plan; since then, up to 100%.

## 7 Results: Siza's houses in the Malagueira

### Measurements

As for Palladio: four search series per floor, tuned default settings. State of 24 Nov 2026, with the floors still generated separately; for the house of two floors, see below.

{{TAB_SIZA}}

### Comparison: model, reconstruction, variant

As for Palladio: model, most similar reconstruction, most similar variant, same scale, position of the model, in green the rooms with at least 90% overlap.

{{BILDER_SIZA}}

### What makes the upper floors hard

The ground floors mostly succeed completely, the upper floors much less often. There, many small rooms lie along narrow passages, and the hall consists of three to four chained rectangles that have to wrap around the fixed stair and the void. In the failures, the hall is almost always too small or overlapping, and the doors to the storage room or the bathroom are missing. For the upper floor of Duarte's new house, the search found no valid plan in any series.

### House of two floors (since 25 Nov 2026)

Floors generated separately do not fit together: stair and courtyard can lie somewhere else in the upper floor than in the ground floor. Since 25 Nov 2026, both are generated together. The stair is a room of its own with fixed dimensions from the model; the straight stair of type Ab, the house with two bedrooms and Duarte's new house stands in the living room and is cut out of it for this. The upper floor takes stair and courtyard from the ground floor as fixed rooms: the stair at the same place, the void exactly above the courtyard, part by part. Neither grows in the plan; other rooms make way for them.

The stair is drawn with treads and walking line, a dot at the start and an arrow at the arrival; the two-flight stair with a half landing. The check is whether start and arrival are accessible: in front of the start in the ground floor and in front of the arrival in the upper floor, a landing as wide as the flight and as deep as the flight is wide, at least 0.8 m (after DIN 18065), must lie entirely within a room that gives access to the stair, and the access must be open there. For the two-flight stair, the starting flight counts in the ground floor and the arriving flight in the upper floor. All six models meet these rules.

At first the search worked in two steps: first a valid ground floor, then up to three runs for a matching upper floor with stair and courtyard from exactly this ground floor. Since the evening of 25 Nov 2026, the house is one individual: each individual carries ground and upper floor; for each child, the upper floor takes stair and courtyard from the plan of exactly its ground floor, and then the upper floor is changed as well. Evaluation and selection use the sum of the plan evaluations of both floors, so ground floors to which an upper floor fits prevail. The separate runs for the upper floor remain as a fallback. A dedicated mutation places the stair at its access (in the upper floor, the hall moves in front of the fixed stair), also during refinement. The upper floor runs with its own tuned settings.

| House | Houses in 2 × 24 runs: GF first, then UF | House as one individual | Similarity (mean of GF and UF) |
|---|---|---|---|
| Type Bb (court at the back) | 5 | 5 | 13–66% |
| House with 5 bedrooms | 1 | 5 | 39–53% |
| Type Ab (court at the front) | 0 | 3 | 13–36% |
| House with 4 bedrooms | 0 | 0 | – |
| Duarte's new house | 0 | 0 | – |
| House with 2 bedrooms | 0 | 0 | – |
| Total | 6 | 13 | |

The search finds valid ground floors for all houses; what usually fails is the upper floor, because it has to live with the position of stair and courtyard that the ground floor has chosen. The house as one individual doubles the number of houses. That the upper floors usually lack area at the end is not caused by a courtyard that is too large: a proportional area requirement (the rooms share what stair and void leave) yielded fewer houses (8 instead of 13) and was discarded.

### Houses without hits: stair inside the field and area balance (25 Nov 2026)

For the house with four bedrooms, Duarte's new house and the house with two bedrooms, the search had found hardly any house until then. The failures showed two things. First, the rigid stair often protruded a few centimetres beyond the edge of the plot; the plan cut it off, and because it does not grow, it lacked area or flight length. For the straight stair of 0.95 × 3.00 m, 16 cm are enough to drop below 95%. The stair now stays entirely inside the field already in the chromosome, not only in the plan. Second, the room programmes fill the plot exactly: the areas of all rooms add up to 96 m², and every room needs 95% of its area. If one room grows beyond its size, the neighbour lacks that area. The new area balance shifts walls of the finished plan in a targeted way: for every room that is too small, each of its walls, together with all walls on the same line, is moved outwards by exactly as much as the room lacks to reach 97%; for rooms that are too narrow, the walls across the short side are moved by the missing width. In each round, the move that lowers the plan evaluation most is adopted. The balance takes milliseconds and only applies to houses and only when nothing but area or width is missing; Palladio and the dense packing stay as they are tuned.

| House | Houses in 4 × 24 runs: before | Stair inside the field + area balance | Similarity (mean of GF and UF) |
|---|---|---|---|
| Type Bb (court at the back) | 9 | 11 | 16–89% |
| House with 5 bedrooms | 7 | 4 | 30–82% |
| Type Ab (court at the front) | 6 | 8 | 12–44% |
| House with 4 bedrooms | 1 | 5 | 54–64% |
| Duarte's new house | 0 | 1 | 50% |
| House with 2 bedrooms | 1 | 4 | 54–78% |
| Total | 24 | 33 | |

Measured with four seed groups of 24 runs each; the new version is better in both halves (17 instead of 13 and 16 instead of 11 houses). Each of the six houses is now found. Only the house with five bedrooms loses. The first attempt moved the stair into the field only in the plan; that cost houses (18 instead of 24), because evolution kept pushing the stair to the edge. In the process we found a bug in the switch "Shift walls": when it converted the plan into rectangles, it forgot which part a room part is attached to and whether it has to be flush. Given parts such as the void were then treated as L legs. This is fixed.

### Leftover strips next to stair and void (25 Nov 2026)

For the house with five bedrooms, we examined why its runs fail. The ground floors often succeed. The upper floor, by contrast, almost always fails, even when it is searched on its own above the model's ground floor, that is, with stair and void exactly where they are in the model: not once in 48 runs, always because of the area. Together, the rooms occupied only about 92.8 of the 96 m². The gap was at the same place in every plan: a strip of 1.1 × 2.85 m to the right of the two-flight stair, part of the hall in the model. Stair and void do not grow, and a rectangle can only grow as a whole, not halfway past the stair. The hall below extends across stair and strip and therefore runs into the stair. Because the programme fills the plot exactly, these 3 m² are missing from some room at the end.

The new rule assigns such a strip to the adjacent room when the plan is derived. The condition is that the space between a whole side of a fixed room and the next room or the plot boundary is empty. The room must touch it along its minimum width, and the strip must be at least that wide. If several rooms qualify, the strip goes to the one that lacks the most area. The genes stay as they are; the strip is created anew with each plan derivation and counts as part of the room, like an L leg without a flush connection. With this, the rooms occupy 95.5 to 96 m².

The rule does not help every house. We measured it in several versions: only whole sides, also partial sections of a side, strips at most 1.2 m deep, plus a balance that allows rooms that are too large to give area to their neighbours. Type Ab and the house with five bedrooms win in every version. Type Bb loses in every version (5 to 8 instead of 11 houses). There the empty areas are often large, up to 8 m², and really belong distributed differently. For the other three houses, no reliable difference between the versions can be found. The rule is therefore a switch per version, "Assign leftover strips next to stair and void", like "Mirror room cluster" and "Shift walls". It is switched on for type Ab and the house with five bedrooms, in the simplest version (only whole sides). The balance with giving away area brought nothing (11 instead of 12 houses) and was removed again. What remains is a small correction to the area balance: it now evaluates its moves without the share of the closeness to the model. Otherwise it rejected a move that distributes the area correctly as soon as the similarity dropped a little.

| House | Houses in 4 × 24 runs: before | with leftover-strip switch | Similarity (mean of GF and UF) |
|---|---|---|---|
| Type Bb (court at the back) | 11 | 12 | 16–89% |
| Type Ab (court at the front) | 8 | 11 | 20–71% |
| House with 5 bedrooms | 4 | 8 | 17–61% |
| House with 2 bedrooms | 4 | 5 | 53–78% |
| House with 4 bedrooms | 5 | 4 | 53–64% |
| Duarte's new house | 1 | 1 | 50% |
| Total | 33 | 41 | |

For each seed group, a search ends after three houses; type Bb and type Ab are thus at the upper limit of 12. Over eight seed groups (8 × 24 runs), the search finds 12 instead of 5 houses for the house with five bedrooms, at the same computing time. For type Bb, the house with four bedrooms and Duarte's new house, the switch is off; their differences from before are within the noise of the random sequences.

Since 15 Dec 2026 such a house can also be generated freely in the Dense packing tab (version "House: 2 storeys with stair"), and the server solver takes part for houses too; see chapter 10, section "In the app: furniture and a house with a stair".

## 8 Errors and corrections

### What helped most

The largest jumps did not come from new methods but from errors we found. So here are the most important ones, with their effect.

| Error | Effect | Correction |
|---|---|---|
| Spring surcharge always positive (original) | about half of the springs pulled the wrong way | surcharge points towards the neighbour |
| Springs dead on contact (original) | precisely the almost finished neighbours received no pull | the smaller overlap counts as the contact direction |
| Sorting with lower bound 1 (original, `FitOverl`) | all almost valid plans counted as equally good | f3 sorted without lower bound |
| Door rule 0.9 + 0.2 m also for Siza | seven of twelve Siza models were themselves invalid | door width per programme, Siza 0.80 m |
| Loggia read as "L shape" (Palladio translator) | Villa Angarano without entrance | loggias as open entrance |
| Exterior door read as a room (Siza translator) | houses without entrance from the street | exterior doors recognised |
| Field frame in Sg fixed at 500 × 430 px | for Siza, the rear strip was penalised as "outside" | frame follows the field per programme |

### Checking whether the model itself is valid

A simple check uncovered two of the errors: each model is itself fed into the evaluation as a solution. If it does not pass, the reconstruction can never find it as valid, and the error lies in the rules or in the translation, not in the search. Since the corrections, all 20 models pass.

## 9 Attempts at improvement

### Generic shape genes

The rigid room shape takes shape and dimensions from the model. For a generic method that can regenerate many different floor plans, this is too specific. We therefore tried parametric room shapes as genes: every room with enough area can become a rectangle, L, T, cross/I or U, described by side, arm width, area share and division of the arms. A rare change of shape and a drift of the parameters mix shapes in; selection decides. We also tried an island model, with one subpopulation per shape type and exchange of the best. Result: both find valid plans but reconstruct the composite halls much worse than the adopted shape, and the island model is also five times slower. The shape has to be found at the same time as the arrangement, and the space of shape type and parameters is large.

| Model | Shape genes | Shape genes with islands | adopted shape |
|---|---|---|---|
| Malcontenta | 76% | 76% | 93–99% |
| Saraceno | 63% | 63% | 92–100% |
| Pisani | 49% | 31% | 77–88% |

### Parallel populations for the houses (25 Nov 2026)

Whether a run finds a house depends strongly on the seed. An island model is therefore an obvious idea: several populations run side by side and exchange good individuals now and then, possibly also with different strategies. We examined four islands with six runs each (together the same 24 seeds as before, two seed groups per house). Every 25 generations, the best parent of each island migrates to the next and replaces the worst one there (ring). Mixed strategies means: one island with the default setting, one with the rigid room shape reversed, one with the switch "Shift walls" reversed, one with both reversed. Almost identical houses count only once, also across islands. The measurement script is in the source code at `werkzeuge/inseln.cjs`.

| Version | Houses (seed group 1 + 101) |
|---|---|
| independent islands (as before) | 9 + 9 = 18 |
| ring, same strategy | 7 + 6 = 13 |
| ring, mixed strategies | 8 + 11 = 19 |
| mixed strategies without exchange | 9 + 10 = 19 |

The exchange does not help. With the same strategy it costs houses: the islands converge on the same floor plans (24 hits, of which only 13 different). With mixed strategies, both versions with 19 houses are within the noise of the 18 without mixing; here too, many hits of the ring version were duplicates (30 hits, 19 different). No version found Duarte's new house. We therefore stay with independent runs with new seeds. This matches the earlier finding with shape genes for the Palladio villas (above).

### What the literature proposes

A search for improvements to evolutionary floor plan generators yielded twelve feasible proposals, among them: accepting worse intermediate states and room swaps after [Merrell, Schkufza and Koltun (2010)](https://www.cs.princeton.edu/courses/archive/spring11/cos598A/pdfs/Merrell10a.pdf) and [Burke and Bykov (2017)](https://doi.org/10.1016/j.ejor.2016.07.012); mirroring room clusters, aligning walls and fresh individuals from EPSAP by [Rodrigues, Gaspar and Gomes (2013)](https://doi.org/10.1016/j.cad.2013.01.001); laying out the topology first with forces, then packing, after [Guo and Li (2017)](https://doi.org/10.1016/j.foar.2016.11.003) and [Fruchterman and Reingold (1991)](https://doi.org/10.1002/spe.4380211102); splitting rooms into parts step by step after [Wu et al. (2018)](https://doi.org/10.1111/cgf.13380); a graph-theoretical pre-check after [Pinki, Shekhawat and Lal (2025)](https://doi.org/10.1017/S0890060424000179); and subdivision instead of packing after [Knecht and König (2014)](https://doi.org/10.1017/S0890060414000237), for Palladio also as a subdivision grammar in [Benrós, Duarte and Hanna (2012)](https://doi.org/10.1260/1478-0771.10.4.521). [Weber, Mueller and Reinhart (2022)](https://doi.org/10.1016/j.autcon.2022.104385) give an overview.

### Tested

We built in seven of the proposals, as switches, and measured them on the hard cases, finally on all 20 models with four search series each.

| Proposal | Effect |
|---|---|
| Late acceptance in the refinement | clearly harmful; the refinement finds its way back to a valid plan less often |
| Topology first (force-based starting position) | harmful |
| fresh random plans per generation | harmful |
| Align walls | neutral |
| fixed rooms untouchable in the plan | mixed |
| Mirror room cluster (2%) | Malcontenta from 25 to 63% on average, others lose |
| Shift walls of the finished plan | Siza ground floor Ab from 83 to 90%, otherwise neutral |
| the last two together, all 20 models | mean 75.6 → 75.9%, series with a hit 69 → 71 of 80: within the noise |
| split step by step (first one rectangle per room, split into parts after 100 or 200 generations), 10 models | 58.0 and 54.7% against 62.5% without: harmful, only Pisani gains |

### Switches in the app, tuned over two seed groups

Since 25 Nov 2026, mirror room cluster (as a rate) and shift walls are controls of the app, so that the principle can be used further. They were tuned per model over four search series, together with the rigid room shape, and every choice was cross-checked on four fresh seeds. Of seven switches chosen at first, only three survived the cross-check; the room shape had a much stronger effect:

| Model | new default | Seeds 1–151 | Seeds 201–351 |
|---|---|---|---|
| Malcontenta | free + mirror room cluster | 25 → 74% | 25 → 74% |
| Siza Ab, GF | free + mirror room cluster | 83 → 94% | 62 → 92% |
| Siza Ab, UF | rigid + mirror room cluster | 68 → 73% | 69 → 71% |
| Siza four bedrooms, UF | free | 22 → 48% | 23 → 57% |
| Siza Bb, UF | free | 70 → 63%, series with a hit 3 → 4 | 46 → 68%, 2 → 4 |
| Siza Duarte's house, UF | free | 0 → 17% | 0 → 12% |

Shift walls is not preset anywhere.

### Combining packing and subdivision

Can the subdivision after Knecht and König (2014) be combined with the dense packing without tailoring the method to one case? Yes, best in steps rather than in a joint chromosome. The packing finds adjacencies and the rough position. The plan derived from it is already a subdivision, because every wall separates two rooms. A second search then only shifts walls, so that the plan always stays without gaps; the switch "Shift walls" is exactly this first building block. This stays generic, because the transition from the packing to the wall network works automatically for every programme. A joint chromosome of slicing tree and packing would be possible, but it doubles the search space, and springs and collision do not work on a slicing tree. The same question arises for the house of two floors (chapter on Siza): coupling in steps works, while the joint evaluation of both floors in one individual finds twice as many houses.

### What we conclude

None of the cheap proposals makes the method better on average; individual models gain, others lose just as clearly. The starting seed has the largest influence: Malcontenta reaches 99% with one search series and no hit with another. Online we therefore keep the best measured state, with adopted shape and tuned default settings. Worthwhile next steps are the larger proposals: splitting rooms step by step as a generic replacement for the adopted shape, subdivision as a second representation, the graph pre-check to detect geometrically impossible programmes early, and tuning over several search series so that the default settings become robust. The tuning over two seed groups has since been implemented (see above); splitting step by step has been tested and discarded.

## 10 Real floor plans and further ideas

### The question

Palladio and Siza are models from shape grammars with few, regular rooms. How does KREMLAS do with real flats, and which ideas make the method better? As a starting point we examined 100 flats, as different as possible, from the [floor plan collection](https://entwurfsforschung.de/lab/zweispaenner/sammlung.html) (Swiss Dwellings, [Standfest et al. 2022](https://doi.org/10.5281/zenodo.7788422), CC BY 4.0). The flats are rotated straight and handed over as a room programme like the models: rooms with areas and minimum widths, doors as required adjacencies, outline. On them we measured extensions in six experiments, 150 s per flat each. One requirement applied to all: the method should stay general and later also be able to plan offices, schools, workshops or clinics. The model therefore knows no room names such as "bathroom" or "living", only properties in the programme, for example "needs a façade", "outdoor space", "circulation" or "fixed". All new options are off by default; with the same seed, the versions in the app compute exactly as before. The full report with all tables is `Grundrisse/sammlung/kremlas_test/BERICHT.md` in the Planungsgrundlagen repository.

### First run: unchanged KREMLAS

Without any change, KREMLAS found a valid plan for 60 of the 100 flats and met 93% of the required doors over all flats. 18 regenerations came very close to the original (mean overlap of the rooms from 0.7), almost all with at most nine rooms. From about ten rooms on, it becomes hard: only 45% are valid (10–12 rooms) and 29% (13 rooms or more), and the valid plans are other solutions of the same programme rather than regenerations. The failures often depended on the hall that gives access to all rooms, on outlines that are not rectangles, and on narrow shortfalls in area or width.

### Second run: outline as a polygon and function measure

This led to six extensions: a field as any polygon with façade and interior edges, also with slanted outer walls (rooms are clipped at the slanted edge); a landing in front of the flat door as the entrance; a wall thickness in the model; halls as chains of up to eight parts; an area balance for narrow misses; similarity also rotated by 90°. In addition there is a **function measure**: every room with the property "needs a façade" must lie along at least 1.1 m of a façade or an outdoor space. Which rooms these are is determined by the programme. In flats they are the living rooms and bedrooms; bathroom, WC, kitchen, storage room and hall may lie inside. The measure is always recorded and can also be a criterion of the search.

| | first run | second run | second run with function criterion |
|---|---|---|---|
| valid (of 100) | 60 | 58 | 51 |
| similarity of the valid plans | 0.54 | 0.58 | 0.59 |
| plans with all living rooms on the façade | – | 62% | 81% |
| slanted outer walls, valid (of 17) | not possible | 10 | 9 |

With outline and walls, the flats are not harder to solve than before, but the results are more similar. Flats with slanted outer walls, which the first run could not take in at all, can now be regenerated. With the function criterion, every valid plan has all living rooms on the façade; this costs seven valid plans. For comparison: the originals also meet the measure in only 75% of cases, for example when a room gets its daylight through a winter garden.

### Gene pool: the collection as a starting population

The obvious idea: store all floor plans of the collection as genes and, for a new task, take the most similar ones as the starting population, mixed with random ones (case injection after [Louis and McDonnell 2004](https://doi.org/10.1109/TEVC.2004.823466)). We translated 7,890 flats into KREMLAS programmes including positions, searched the most similar cases for each test programme (by number of rooms, areas, properties, graph and field, without room names and without the flat itself and its duplicates), fitted them to the new field and seeded 30% of the starting population with them.

| | valid (of 100) | first hit (median) | similarity |
|---|---|---|---|
| random | 59 | 12 s | 0.48 |
| seeded with 1 / 3 / 5 cases | 62 / 54 / 63 | 15 / 8 / 12 s | 0.48 / 0.47 / 0.46 |
| upper bound: the original itself as the case | 65 | 6 s | 0.50 |

The seeding has no measurable effect; all differences are within the noise. The reason: similar programmes hardly have similar arrangements (the positions of the most similar case overlap with the original only by 0.08), and even the original as the starting position raises the number of hits only from 60 to 65. In KREMLAS, the starting position is not the bottleneck; hits come early anyway. What a collection could transfer is structure rather than position: which rooms lie on the façade, which circle around a hall, which zones form.

### Shape grammar and dense packing

Can a shape grammar be combined with the packing so that more cases succeed, for example large flats with halls? The model is the discursive grammar by [Duarte (2005)](https://doi.org/10.1068/b31124). We compared three approaches, all with rules only on room properties (module `grammatik.js`): (1) **hierarchical**: the grammar lays out the circulation spine as a band, divides the field into zones and assigns the rooms (façade need to zones with a façade, neighbours of the hall to the band), KREMLAS packs each zone, then everything is assembled; (2) **packing first, then rules** on the finished plan (create a door, align walls, insert a piece of hall); (3) **rules as mutation** (swap to the façade, move next to the neighbour, mirror at the circulation).

| | valid (of 100) | large flats with 10 rooms or more (of 48) | without model |
|---|---|---|---|
| KREMLAS alone (two seeds) | 60 / 57 | 16 / 15 | 64 |
| (1) hierarchical | 57 | 14 | 59 |
| (2) rules on the plan, 20 s | 61 | 17 | – |
| control for (2): random local search, 20 s | 67 | 23 | – |
| (3) rules as mutation (two seeds) | 56 / 57 | 13 / 12 | 56 |

For flats, none of the three approaches yields more valid plans. Flats fill their field almost completely; a fixed division into zones takes away the packing's room to manoeuvre at the zone boundaries. Rules on the finished plan get stuck in local minima immediately; a random local search does better in the same time.

### Other building types

It is different for programmes in which many rooms depend on a hall or a corridor. We set up test programmes with minimum dimensions after workplace regulations and school building guidelines, without a model, three seeds of 150 s each. Valid out of 3, in brackets the time to the first valid plan:

| Programme | KREMLAS alone | hierarchical | nested (below) |
|---|---|---|---|
| Double-loaded office, 12 rooms | 0 | **3 (under 1 s)** | 0 |
| Classroom wing with hall, 12 rooms | 2 | **3 (under 1 s)** | 1 |
| Medical practice, 11 rooms | 3 | 3 | 1 |
| Workshop with hall, 9 rooms | 0 | 0 | 0 |
| Day-care centre (not used for development) | **3** | 2 | 2 |
| Two-flat storey (Zweispänner, not used for development) | **3 (7–19 s)** | 3 (30–37 s) | 3 (28–39 s) |

For office and school, the hierarchical approach finds valid plans in under one second, where KREMLAS alone finds none or rarely one. This holds with caution: the grammar was developed on these programmes. On the two programmes that were not used for development, KREMLAS alone is best. The workshop with a large hall and its own gate remains unsolved in all versions.

### Zoning for Palladio and Siza

Does the hierarchical approach help with the models of the app, for example with the villas with composite halls? For this, the grammar now also knows a symmetrical zoning (band on the mirror axis, pairs on both sides, one side mirrored) and a band that starts at the stair and avoids fixed rooms. Result over all 20 models, five seeds of 60 s each: Palladio stays at 40 of 40 valid, the similarity drops slightly (0.94 → 0.92), and the search takes three to six times as long. For Siza, some difficult ground floors become valid more often, but as other solutions without similarity to the model (0.17–0.21); the upper floors get worse. The zoning thinks in a spine with side zones; Palladio's villas, by contrast, are grids, and Siza's upper floors have halls made of several parts around stair and void. The hierarchical approach therefore does not go into the app.

### First room groups, then rooms

The last idea nests KREMLAS within itself: first, larger room groups are packed in the surrounding shape, then the rooms of each group within its group area. Unlike with the grammar, here the dense packing also finds the position of the groups. The method forms the groups itself, from the adjacency graph (strongly connected rooms together, similar to [Newman 2004](https://doi.org/10.1103/PhysRevE.69.066133)), from properties (served, servant, circulation) or in pairs where there is a mirror axis. Adjacencies across a group boundary become connections on the shared edge. If a group fails, the upper level searches for the next position; at the end, a short dense packing of the whole programme refines the result (module `verschachtelt.js`).

| | KREMLAS alone | hierarchical | nested |
|---|---|---|---|
| Palladio, valid (of 40) | 40 | 40 | 40 |
| Palladio, similarity · first hit | **0.94 · 3 s** | 0.93 · 10 s | 0.91 · 14 s |
| Siza, valid (of 60) | 27 | 31 | **40** |
| Siza, similarity · first hit | **0.76 · 13 s** | 0.51 · 37 s | 0.69 · 42 s |
| Flats, valid (of 100) | **60** | 57 | 52 |
| large flats with 10 rooms or more (of 48) | **16** | 14 | 11 |
| slanted outer walls (of 17) | **10** | 9 | 7 |

The nesting helps where KREMLAS alone hardly finds anything: for the small-scale ground floors of the Siza houses, 26 of 30 runs are valid, with KREMLAS alone 6; some are reconstructed exactly, Duarte's house for the very first time. In return, the upper floors drop from 21 to 14 of 30, because the connections to the fixed stair sit along the whole shared edge instead of at its access edge. For Palladio, the flats and the other building types it brings nothing. The bottleneck is the group level itself: for the flats, all groups were packed validly at the first attempt in only 35 of 1,405 attempts; most valid plans only emerge in the refinement of the whole programme. A fixed group boundary determines too early where the rooms of a group end, and that is exactly where the packing needs room to manoeuvre. As a control: without the refinement at the end, only 35 of the flats are valid (6 with 10 rooms or more, 4 slanted), and without the pull towards the model 50 instead of 64 for KREMLAS alone. The nesting finds the first valid plan for the flats after a median of 18 s, KREMLAS alone after 9–16 s. The nesting therefore remains an option that can be switched off, for programmes whose groups have a real order, such as a narrow passage along the edge and two blocks in Siza's houses.

### Floor plan study: 1,050 flats with a proven solution

The 100 flats above are enough to try out ideas, but not to tell small gains from chance. In December 2026 we therefore built a larger test bench. From the floor plan collection, 7,755 flats became tasks that are provably solvable: either the original passes the KREMLAS check, or KREMLAS, starting from the original, found a very similar valid plan. If the search fails on such a task, the search is to blame. We measure on two separate splits of 525 tasks each: a development split for trying things out and a test split that only confirms winners. The time budget is 10 s per room (30–300 s); any valid plan counts.

Every round was pre-registered: candidates, code version with SHA-256 checksum and decision rule. We run two seeds, paired per task against the current base, with Holm correction ([Holm 1979](https://www.jstor.org/stable/4615733)). A candidate wins only with at least +3.4 percentage points, because that is how far KREMLAS varies with a different seed alone.

First a diagnosis: for failed tasks we fixed the relative positions of the rooms in the best failed plan (left of, above) and let an exact optimiser search for matching dimensions. Only 6–7 % of these arrangements carry a valid plan, against 94 % for the proof plans. The bottleneck is the arrangement of the rooms, not their dimensions.

| Stage (each confirmed on the test split) | valid | 11 rooms or more |
|---|---|---|
| KREMLAS until 5 Dec 2026 | 74.5 % | 38 % |
| + shifting walls at the end of each run | 82.0 % | 52 % |
| + shorter runs (200 instead of 400 generations) | 84.7 % | 58 % |
| + 100 generations and 2,400 instead of 800 repair attempts | **88.8 %** | **67 %** |

The last stage has been the app's default since 6 Dec 2026. All other candidates stayed within the noise or got worse (development split, gain over the current base in percentage points):

| Idea | Gain |
|---|---|
| Ruin & recreate: take out rooms with violated rules and place them next to their partners ([Schrimpf et al. 2000](https://doi.org/10.1006/jcph.1999.6413)) | +1.5 |
| Race: 8 starts, the worse half is discarded | −1.0 |
| Stochastic ranking instead of a penalty sum ([Runarsson and Yao 2000](https://doi.org/10.1109/4235.873238)) | +1.8 |
| repair more parents at the end of a run (5 or 10 instead of 3) | −4.2 / −6.6 |
| twice as many repair attempts (4,800) | −3.4 |
| drag a room into the largest free leftover area, as with the mouse (1 or 3 moves per run) | −2.1 / −2.2 |
| repair fewer parents (1 or 2) | −0.4 / −1.5 |
| even shorter runs (50 generations) | −3.1 |

All gains came from the repair at the end of each run, and there the default is now ahead in every direction. More work on a stuck run, whether longer repair or moving a room on purpose, costs restarts within a fixed budget: on hard tasks 5–8 runs remain instead of 15. A fresh run with a new arrangement does better. Dragging by hand in the app is still useful, because there a person chooses room and target without spending computing time.

For comparison, an exact solver got the same tasks and the same budget: CP-SAT from OR-Tools ([Perron and Didier](https://developers.google.com/optimization/cp/cp_solver)), one processor core, rectangles on a 5 cm grid, without any hint from the proof plan. It solves 80.8 % of the development tasks, 58 % with 11 rooms or more, and often different ones than KREMLAS. Computed together, both in turn on one core reach 94.8 % instead of 88.9 %. CP-SAT does not run in the browser. Since 6 Dec 2026 the app can therefore add a **server solver** (switch in the Dense packing and Collection tabs): if KREMLAS has no valid plan after 3 s, CP-SAT computes on entwurfsforschung.de as well. Its plan is checked by KREMLAS and appears as a card of its own. The service is limited (two jobs at a time, at first 20, since 16 Dec 2026 200 per hour and address). Pre-registrations, reports and scripts are in the folder `Grundrisse/testfeld/` of the Planungsgrundlagen repository.

After that the service became faster and more thorough step by step, each step pre-registered and confirmed in pairs on the test part:

| Server solver (test part) | valid | 11 rooms or more |
|---|---|---|
| KREMLAS + server solver, one core | 93.6 % | 79.3 % |
| + solver without LP relaxation (`linearization_level:0`) | 96.1 % | 86.1 % |
| + re-solve with 10 cm of slack when the model proves infeasibility | 96.4 % | 86.5 % |
| + 10 cm instead of 5 cm grid (measured under low machine load) | **97.8 %** | **91.8 %** |

More than half of what is still missing the server solver finds when given more time, so more processor cores would help.

### Habitable: façade, access, furnishing

A valid plan can still be unusable: a bedroom without a window, a bathroom that cannot take a bathtub. Since 8 Dec 2026 the floor plan study therefore measures a second standard. A plan is **habitable** if it is valid and in addition

- every habitable room has at least 0.9 m of exterior wall (every exterior wall counts; a dining area may get its light via the living room or kitchen),
- the front door is at the entrance hall and every room can be reached from the entrance,
- every room can be furnished ([SpatialTimber Furnisher](https://github.com/Bauhaus-InfAU/SpatialTimber-Furnisher), branch `schweizer-baeder`) and the largest bathroom is at least 1.70 m wide, every further one 1.20 m, both wherever the proof plan of the same task manages it too.

Measurement uses newly drawn fair parts (proof plan valid, with façade and a known entrance; test part 519 flats × 2 seeds):

| Step (each confirmed on the test part) | habitable | valid plan delivered |
|---|---|---|
| KREMLAS + server solver as above (B2) | 47.4 % | 97.0 % |
| + bathrooms with a minimum width in the programme (B3a) | 64.3 % | 95.8 % |
| + façade 0.9 m in the server solver (B3b) | 70.3 % | 96.3 % |
| + check without the original, second attempt with wider living rooms on defects (B3c) | **81.1 %** | 95.6 % |

The last step added +10.8 percentage points (95% interval +8.2 to +13.5). Wider living rooms alone did not help (−0.2 points in the server solver only, −7.8 in the whole chain), because with them KREMLAS finds a plan within the budget less often. The selection won: the chain checks its own plans without knowing the original and, if there are defects, takes the plan from a second attempt when it has fewer defects. The second attempt runs for 46% of the tasks. The main remaining hurdles are furnishing (98 of 992 delivered plans), bathroom width (48) and façade (29).

Since 10 Dec 2026 the Collection tab does exactly this, switch **"Habitable"** (on by default): KREMLAS searches with bathroom widths, the server solver with wider living rooms and 0.9 m of façade (without façade if that is infeasible), every card is checked and furnished in the browser (the Furnisher runs bundled in a web worker), if all cards have defects KREMLAS searches a second time with wider rooms, and the card with the fewest defects comes first. The check in the browser was ported from the study's Python check: it picks the same plan in 98.7% of the cases of the test part, which would make 80.6% instead of 81.1% habitable.

### In the app: furniture and a house with a stair (15 Dec 2026)

Two additions to the app make visible what the study measures: whether furniture fits into a floor plan, and whether the server solver also finds a house of two storeys.

**Furniture.** Under *Display* every tab has the switch **"Furniture"** (off by default). It furnishes the floor plan currently shown with the same Furnisher as the switch "Habitable" ([SpatialTimber Furnisher](https://github.com/Bauhaus-InfAU/SpatialTimber-Furnisher)). It computes in the browser in a web worker as soon as the plan has been at rest for almost half a second; while the evolution runs or a room is being dragged, the furniture waits. The page loads the two scripts for it only when the switch is first turned on. In houses both ground and upper floor are furnished. The figure **"Furnished (Furnisher)"** gives how many of the requested rooms received furniture, for houses separately for ground and upper floor. For this the room names of the programmes are mapped to the room types of the Furnisher; without an outline the edge of the field counts as façade, courtyards and other outdoor spaces give light. The switch only shows whether the furniture fits. It does not check façade, entrance or reachability; the switch "Habitable" in the Collection tab does that.

**House: 2 storeys with stair.** Under *Version* the Dense packing tab also offers a house of two storeys: Siza's house with four bedrooms as a free variant (closeness to the model 0). Ground and upper floor stand side by side, the stair lies in the same place in both, the void exactly above the courtyard. The search works as in chapter 7: every individual carries both storeys. The model can be laid into the plan as a dashed outline; unlike in the Siza/Duarte tab, no picture of the original plan stands below.

**Houses in the server solver.** Until 15 Dec 2026 the server solver only received single-storey flats. Now it also solves houses, both storeys in one model. Stair and courtyard of the ground floor are coupled to the same place on the upper floor, as stair and void. In front of the bottom step on the ground floor and in front of the top step on the upper floor a landing must lie entirely within one neighbouring room, at least 0.8 m deep, as in KREMLAS (chapter 7). We first tried two steps: the ground floor first, then an upper floor for it. This found a fitting upper floor in only 7 of 12 trials. The joint model solved all 18 trial tasks from the six Siza houses, in 0.5 to 62 s. Flats are solved as before; 17 measurement tasks gave the same results as before. The server's plan is checked by KREMLAS as for flats and appears as a card "Server (CP-SAT …)".

**Where the server computes.** Since 15 Dec 2026 CP-SAT usually runs on the chair's lab server (a computer with 16 cores in Belvederer Allee). entwurfsforschung.de accepts the jobs and computes itself only if no compute device takes over within 4 s. Because the lab server has more cores, it gets more time: 20 s per room to be placed, at most 600 s; entwurfsforschung.de itself 10 s per room, at most 300 s. The status line next to "Search floor plans" shows what is happening, for example "Server: solving (lab server, 12 s)", "Server: floor plan found (Host Europe, 8 s)" or "waiting for the compute device". If the server does not take part, the reason is given: "Server: not needed – KREMLAS found a floor plan within the first 3 s" or "Server: off".

@@FIG a_haus|House: 2 storeys with stair, found by the server solver (lab server, 1 s) and with furniture switched on: left the ground floor, right the upper floor with the same stair and the void above the courtyard.

### What we conclude

| Idea | Result | Status |
|---|---|---|
| Outline as a polygon, slanted outer walls | as many valid plans, more similar; slanted flats can be regenerated for the first time | option in the model |
| Function measure "needs a façade" as a criterion | 81 instead of 62% functioning plans, about 7 fewer valid ones | option in the model |
| Gene pool from the collection (case injection) | no measurable effect; the starting position is not the bottleneck | option in the model, off |
| Hierarchical shape grammar (circulation first) | strong for office and school, no gain for flats, Palladio, Siza | module, off |
| Rules on the finished plan | worse than a random local search | module, off |
| Rules as mutation | no effect | module, off |
| Symmetrical zoning or zoning from the stair | no better reconstruction, slower | module, off |
| Nested packing (first groups, then rooms) | helps with small-scale Siza ground floors, otherwise worse | module, off |
| Shifting walls, shorter runs, more thorough repair at the end of a run (floor plan study) | 74.5 → 88.8 % valid plans for 525 test flats, 11 rooms or more 38 → 67 % | default |
| Ruin & recreate, race, stochastic ranking, more or less repair, automatic dragging into the leftover area | within the noise or worse; restarts achieve more than work on a stuck run | parameters, off |
| Exact solver CP-SAT on the server | 80.8 %, solves different tasks; with KREMLAS 93.6 %, after three improvements of the service 97.8 % | switch "Server solver" |
| Wider rooms in the search (habitable) | no gain alone (−0.2 / −7.8 points) | only in the second attempt |
| Bathrooms with a minimum width, façade in the server solver, check with furnishing and second attempt | habitable 47.4 → 81.1 % for 519 test flats | switch "Habitable" in the Collection tab |
| House in the server solver: both storeys in one model, landing in front of the stair | 18 of 18 trial tasks of the Siza houses; solved one after the other 7 of 12 | version "House: 2 storeys with stair", server solver |
| Furniture for the floor plan shown | shows whether furniture fits; no measurement | switch "Furniture" under Display |

The dense packing alone is hard to beat for flats and models. The floor plan study confirms this for 1,050 flats: only the repair at the end of each run won, none of the changes to the search itself. For habitable plans, too, no stricter requirement in the search helped, but the check afterwards with a second attempt. Every prior decision that fixes the position of rooms before the packing negotiates it (starting position, zone, group) helps only if it matches the order of the programme: a hall on which everything depends, or a small-scale house in fixed areas. Otherwise it costs room to manoeuvre. Promising next steps are a "grid" zoning for Palladio and office buildings, bands made of several parts for chains of halls, halls with their own access, a rule that automatically chooses when a zoning applies, and above all test programmes and real floor plans of other building types that were not used for development.

## 11 Sources

### Literature

- T. Elezkurtaj, G. Franck (2002): Algorithmic Support of Creative Architectural Design. *Umbau* 19, 129–137. [ResearchGate](https://www.researchgate.net/publication/255606960_Algorithmic_Support_of_Creative_Architectural_Design) – starting point of the whole development.
- D. Donath, R. König, F. Petzold (eds.) (2012): *KREMLAS. Entwicklung einer kreativen evolutionären Entwurfsmethode für Layoutprobleme in Architektur und Städtebau.* Weimar: Verlag der Bauhaus-Universität, urn:nbn:de:gbv:wim2-20120509-16504.
- K. Knecht, R. König (2014): Comparing two evolutionary algorithm based methods for layout generation: dense packing versus subdivision. *AI EDAM*, [doi:10.1017/S0890060414000237](https://doi.org/10.1017/S0890060414000237).
- G. Stiny, W. J. Mitchell (1978): The Palladian grammar. *Environment and Planning B* 5(1), 5–18, [doi:10.1068/b050005](https://doi.org/10.1068/b050005).
- G. Stiny, J. Gips (1978): An evaluation of Palladian plans. *Environment and Planning B* 5(2), 199–206, [doi:10.1068/b050199](https://doi.org/10.1068/b050199).
- J. P. Duarte (2005): Towards the mass customization of housing: the grammar of Siza's houses at Malagueira. *Environment and Planning B* 32(3), 347–380, [doi:10.1068/b31124](https://doi.org/10.1068/b31124).
- P. Merrell, E. Schkufza, V. Koltun (2010): Computer-generated residential building layouts. *ACM Transactions on Graphics* 29(6), Art. 181, [PDF](https://www.cs.princeton.edu/courses/archive/spring11/cos598A/pdfs/Merrell10a.pdf).
- E. Rodrigues, A. R. Gaspar, Á. Gomes (2013): An evolutionary strategy enhanced with a local search technique for the space allocation problem in architecture, Part 1: Methodology. *Computer-Aided Design* 45(5), 887–897, [doi:10.1016/j.cad.2013.01.001](https://doi.org/10.1016/j.cad.2013.01.001).
- E. K. Burke, Y. Bykov (2017): The late acceptance hill-climbing heuristic. *European Journal of Operational Research* 258(1), 70–78, [doi:10.1016/j.ejor.2016.07.012](https://doi.org/10.1016/j.ejor.2016.07.012).
- Z. Guo, B. Li (2017): Evolutionary approach for spatial architecture layout design enhanced by an agent-based topology finding system. *Frontiers of Architectural Research* 6(1), 53–62, [doi:10.1016/j.foar.2016.11.003](https://doi.org/10.1016/j.foar.2016.11.003).
- T. M. J. Fruchterman, E. M. Reingold (1991): Graph drawing by force-directed placement. *Software: Practice and Experience* 21(11), 1129–1164, [doi:10.1002/spe.4380211102](https://doi.org/10.1002/spe.4380211102).
- W. Wu, L. Fan, L. Liu, P. Wonka (2018): MIQP-based layout design for building interiors. *Computer Graphics Forum* 37(2), 511–521, [doi:10.1111/cgf.13380](https://doi.org/10.1111/cgf.13380).
- Pinki, K. Shekhawat, A. Lal (2025): Automated generation of floor plans with minimum bends. *AI EDAM* 39, e3, [doi:10.1017/S0890060424000179](https://doi.org/10.1017/S0890060424000179).
- D. Benrós, J. P. Duarte, S. Hanna (2012): A new Palladian shape grammar: a subdivision grammar as alternative to the Palladian grammar. *IJAC* 10(4), 521–540, [doi:10.1260/1478-0771.10.4.521](https://doi.org/10.1260/1478-0771.10.4.521).
- R. E. Weber, C. Mueller, C. Reinhart (2022): Automated floorplan generation in architectural design: A review of methods and applications. *Automation in Construction* 140, 104385, [doi:10.1016/j.autcon.2022.104385](https://doi.org/10.1016/j.autcon.2022.104385).
- M. Standfest, M. Franzen, Y. Schröder, L. Gonzalez Medina, Y. Villanueva Hernandez, J. H. Buck, Y.-L. Tan, M. Niedzwiecka, R. Colmegna (2022): Swiss Dwellings: A large dataset of apartment models including aggregated geolocation-based simulation results covering viewshed, natural light, traffic noise, centrality and geometric analysis. Version 3.0.0. Zenodo, [doi:10.5281/zenodo.7788422](https://doi.org/10.5281/zenodo.7788422), CC BY 4.0.
- S. J. Louis, J. McDonnell (2004): Learning with case-injected genetic algorithms. *IEEE Transactions on Evolutionary Computation* 8(4), 316–328, [doi:10.1109/TEVC.2004.823466](https://doi.org/10.1109/TEVC.2004.823466).
- M. E. J. Newman (2004): Fast algorithm for detecting community structure in networks. *Physical Review E* 69, 066133, [doi:10.1103/PhysRevE.69.066133](https://doi.org/10.1103/PhysRevE.69.066133).
- S. Holm (1979): A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6(2), 65–70, [JSTOR 4615733](https://www.jstor.org/stable/4615733).
- G. Schrimpf, J. Schneider, H. Stamm-Wilbrandt, G. Dueck (2000): Record breaking optimization results using the ruin and recreate principle. *Journal of Computational Physics* 159(2), 139–171, [doi:10.1006/jcph.1999.6413](https://doi.org/10.1006/jcph.1999.6413).
- T. P. Runarsson, X. Yao (2000): Stochastic ranking for constrained evolutionary optimization. *IEEE Transactions on Evolutionary Computation* 4(3), 284–294, [doi:10.1109/4235.873238](https://doi.org/10.1109/4235.873238).
- L. Perron, F. Didier: CP-SAT. Google OR-Tools, version 9.15, [developers.google.com/optimization/cp/cp_solver](https://developers.google.com/optimization/cp/cp_solver).
- DIN 18040-2:2011-09: Barrierefreies Bauen – Planungsgrundlagen – Teil 2: Wohnungen (barrier-free building – design principles – part 2: dwellings).

### Code and data

- Original program: repository [cpg_all](https://bitbucket.org/koenigr/cpg_all), folder `Source/Kremlas/`.
- Web app with source code: [lab/grundrissstudie/kremlas/](https://entwurfsforschung.de/lab/grundrissstudie/kremlas/), source code as `quellcode.zip`, deviations from the original in `QUELLE.md`, method in `METHODE.md`.
- Models: tabs [Palladio](https://entwurfsforschung.de/lab/formgrammatik/formgrammatik.html#tab:palladio) and [Duarte/Siza](https://entwurfsforschung.de/lab/formgrammatik/formgrammatik.html#tab:duarte) of the Shape Grammar Study, translated with `werkzeuge/vorbilder_palladio.cjs` and `werkzeuge/vorbilder_siza.cjs`.
- Measurements in this documentation: `werkzeuge/doku_ergebnisse.cjs`, raw data in `doku_quelle/ergebnisse.jsonl`.
- Extensions from chapter 10: options in `modell.js`, shape grammar in `grammatik.js`, nested packing in `verschachtelt.js` (tests in `test/`), measurement scripts on the models `werkzeuge/hierarchisch_vorbilder.cjs` and `werkzeuge/verschachtelt_vorbilder.cjs`; conversion of the flats, gene pool, runs and report in the folder `Grundrisse/sammlung/kremlas_test/` of the Planungsgrundlagen repository (the data of the collection are not stored there).
