# Protocol of round 1

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · 19 Dec 2026, third version after two independent reviews · CC BY 4.0

**Question:** Which patterns in real Swiss flats on one level with mostly rectangular outlines occur clearly more often, clearly less often or about as often as in
generated flats that have the same outline and the same list of rooms?

**State:** approved by the lead author on 19 Dec 2026. Binding from the moment its checksum is entered in `data/FROZEN.json`; the reserve is opened only afterwards. The decisions of the lead
author are in section 13; what the reviews changed is in section 15.

## 1 Purpose and commitment

The paper is exploratory. Its claims were collected from the literature and searched for in the discovery part of the data. This protocol fixes, before
the reserve is opened, how each claim is tested there once.

- Exactly the claims in `CONJECTURES_round1.md` are tested, with the predicates in `scripts/claims.py`. All of them are reported, whatever comes out.
- Everything else computed on the reserve is called "exploratory, not fixed beforehand".
- The statements are about **distinct layout types of flats** in one data set, not about buildings, architects or housing quality. An excess
  means: more frequent than outline, programme and the stated baseline rules produce. It does not say why.
- No claim that the paper calls "equally frequent" is thereby unimportant: a necessary provision can also be a quality.
- The English version is binding.

## 2 What was known before

| Known | Extent |
|---|---|
| Feasibility pilot (`PILOT.md`), 100 discovery flats | differences for eight patterns; six of them are again in the list in the same or a similar form |
| Scan of round 1, 200 discovery flats | differences for all candidates, including every claim of the list |
| Dress rehearsal, 145 further discovery flats in 70 small clusters (at most 4 tasks each) | status of 28 claims (`data/results/dress_rehearsal_status.json`); no claim was changed because of it |
| Measures checked against the source, 1,574 discovery flats | daylight per room type agrees in 97–99 %; common walls in all but 13 of 34,524 pairs of rooms (`data/results/r1_measures.json`) |
| Bielik et al. (2026), co-authored by the lead author | published shares for a pre-release of the same source, for example open-plan kitchens 47 %, and how far the outline determines depth and circulation share. 1,260 of the 1,883 reserve flats (67 %) were in that data set. The claim `kitchen_living` is therefore marked as partly known |
| Other work of the chair with the whole collection | all 12,980 Swiss plans were drawn and turned into tasks for KREMLAS where possible (8,991). This includes flats of the reserve. No frequencies of the claims were computed from them for this project |
| Furnishing program of the chair | its check sets contain 217 reserve flats in 155 buildings. It is used here only to filter *generated* flats (section 9), never to judge real ones |

In this project only identifiers (plan, building, site), duplicate groups and their counts of the reserve have been read. No geometry, no room list and no
frequency of the reserve has been looked at.

## 3 Cases

**Source.** Swiss Dwellings 3.0.0 (Standfest et al. 2022, doi:10.5281/zenodo.7788422), one representative per group of identical plans.

**Split.** `data/split.json`, drawn once (seed 20261219). The unit is a cluster: buildings on one site and buildings that share an identical plan.

| Part | Clusters | Buildings | Flats |
|---|---|---|---|
| Discovery (open) | 508 | 822 | 2,830 |
| Reserve (closed) | 345 | 576 | 1,883 |

**Flats that can be tested.** The comparison needs a flat that can be turned into a task for the generators. The flow in the discovery part
(`data/results/r1_tasks.json`) shows what to expect:

| Step | Discovery flats |
|---|---|
| all | 2,830 |
| on several levels | −465 |
| contain a stair although only one level is recorded | −67 |
| door width points to a scale error | −1 |
| second living room without window or open to the first one | −31 |
| outline or walls oblique (less than 95 % along two directions) | −600 |
| a room can only be reached over a balcony | −55 |
| in several parts | −21 |
| no complete route from the entrance | −16 |
| **tasks** | **1,574** (56 %) in 397 clusters |

If the reserve behaves alike, about 1,050 tasks in about 270 clusters can be expected. The same exclusions are applied by the same
code and reported in the same table. The results hold only for flats of this kind. For claims about doors the share among the real flats with an oblique or split
outline is reported beside the tested ones.

Flats on several levels are not part of round 1. In the reserve they are only counted and do not enter the plan file, so that a later round can still use them.

**Roles of rooms.** Rules of the lead author of 19 Dec 2026 (`scripts/roles.py`, `round1_tasks.py`):

1. If no room is named living room, it is the largest room; among rooms at most 5 m² smaller the one with an outdoor space or an open
   connection to a hall (94 % correct on flats with a known answer).
2. If no entrance is recorded, it lies in a hall at the flat's outer wall; among several doors it is the one in a hall, preferably on an inner
   wall (95 % correct room).
3. A flat has one living room; a second one counts as a bedroom.

**No circular evidence.** A claim that uses the room behind the entrance door is not tested on flats whose entrance was derived by rule 2. A claim about doors
between living room and hall or outdoor space is not tested on flats whose living room was chosen by such a door (rule 1). The list names these claims
("entrance recorded", "living room*"); code: `claims.unless`.

**Names.** The source calls most private rooms only "room" (2,056 discovery flats use this name, 699 use "bedroom"). *Bedroom* in this study therefore means every private
room that is not the living room; some of them may be studies. *Bathroom* includes separate toilets, *hall* every circulation space inside the flat.

## 4 What is compared

**Task.** For every flat the task keeps: the interior outline, the position of the entrance door, the stretches of the outline with windows or an
outdoor space, the outdoor spaces, the list of rooms with type and area, and the number of doors inside the flat and to outdoor spaces. It does not contain which rooms
touch, where doors are, or the position, shape or width of any room (`tasks.FORBIDDEN`, tested). The windows come from the real plan; they tell the
generators where rooms with daylight can lie. This is a limit for the claims about windows.

**Baselines.** Ten layouts per task each.

| | B2 | B3 |
|---|---|---|
| Method | KREMLAS, evolutionary dense packing (`entwurfsforschung` f0b7cdc, `kremlas/modell.js`, SHA-256 495f8045…) | constraint programming, OR-Tools CP-SAT 9.15.6755 (`scripts/b3.py`) |
| Rooms | one rectangle; overlaps up to 0.5 m are divided in the middle | one rectangle; halls and living rooms may have two that touch |
| Areas | at least 88 % of the share of every room | 88 % to 120 %; all rooms together cover at least 95 % of the interior |
| Smallest clear width | 5 % quantile of the discovery part per room type: living room 3.07 m, bedroom 2.45, kitchen 1.52, hall 1.08, bathroom 0.92, storeroom 0.80 | the same |
| Daylight | living room and bedrooms on at least 1.0 m of a window stretch; no rule for the other rooms | the same |
| Entrance | no rule | some room within 0.2 m of the door |
| How layouts differ | random start per layout | random target point per room and layout; the sum of the distances is minimised |
| Stop | first valid layout, at most 20 s | at most 20 s, one thread; most layouts use the full time |
| Where it runs | office computer, 11 processes | lab server, 20 processes |

Both are cut at the outline on a 10 cm grid and must keep 85 % of every area in one piece. Both stop by the clock and cannot be repeated bit by bit. The layouts are therefore
made once, on a server without other work, and their checksums are entered before any analysis. A record of every run holds settings, versions, load, start and end. A second run
is allowed only after a technical abort and is listed in `DEVIATIONS.md`. B2 and B3 are not uniform samples of all possible layouts. B1 (permuting the names of the rooms in the real flat among rooms of suitable
size and daylight) is reported as a descriptive column only.

**What the generators are not told.** No rule says that the hall should reach the rooms, that kitchens need a window, that a hall lies inside, which room the entrance
leads to, or where shafts are. An excess in such a claim therefore means: real flats show a pattern that this baseline does not produce. That is the purpose of
the list; it is not a discovery about architecture when the pattern is common knowledge. The list marks the claims about windows of the kitchen, the position of the hall and the entrance
into the living room with "no rule"; the text reports them apart from the other claims about position.

**Doors.** No task says where doors are. The room behind the entrance is the room nearest to the entrance door. For every layout ten random connected sets of doors are drawn
(seed 20261219): a random tree over common walls of at least 0.9 m between wall axes, then further random doors up to the number in the real flat (more if
the tree needs more, fewer if there are not enough walls). Each outdoor space gets one door, the remaining outdoor doors are placed at random. Two rules, both
needed for a status:

- *any:* every room may be a passage;
- *dead ends:* bathrooms and storerooms have exactly one door, to a room of another kind.

Layouts in which no connected set of doors exists are dropped. In the discovery sample a status could use 1,809 and 1,864 of 2,000 layouts under *any* (B2, B3) and 1,492
and 1,565 under *dead ends*.

**Claims.** A claim is a sentence and a predicate that is true or false for a room graph with geometry. It applies to a flat because of properties that
the task keeps (which rooms exist, how many, their areas), so it applies to the real flat and to all its variants or to none. The same functions measure both sides
(`scripts/features.py`; a test sends one plan through both ways):

- *Common wall:* the rule of the source. Two rooms at most 0.55 m apart are widened by 0.3 m each; the overlap divided by 0.6 m must be at least 0.8 m. With ordinary walls this
  corresponds to a little over half a metre of facing wall. Rooms linked by a door or an opening count as well.
- *Shafts:* a shaft between two rooms is no common wall. What fixed shafts change is a check (section 9).
- *At a window or an outdoor space:* at least 0.6 m of the room lies at such a stretch of the outline.
- *Sizes:* "largest", "smallest" and "at least 14 m²" use the net area of the real rooms on both sides. Claims about the largest bedroom leave out flats whose two largest bedrooms
  differ by less than 0.5 m²; there, chance would decide which one is meant. Before its shape is measured, a generated room is scaled to the net area
  of the real one. Widths have a tolerance of 5 cm, straight distances one of 5 cm for "no bedroom lies further".

**Why these claims.** `scripts/choose.py` contains the rule: all sourced claims that can be tested precisely enough, do not duplicate another and are not given
by the task; then at most four clear results of a systematic search. A first version of the rule was committed before the scan was seen (commit 9398355; a trial on 20 flats had been run
to test the program). It was changed twice: after seeing the scan, because its list repeated one idea eight times, and after the first review. Both reviews also changed
predicates (section 15). The choice used the discovery part only.

## 5 Measure

For claim *k* and flat *i*: d<sub>i</sub> = real value (0 or 1) − share of the variants of flat *i* for which the claim is true (mean over door sets, then over
layouts). **d** is the mean over all flats to which the claim applies, in percentage points. Every distinct flat has weight one, so large housing estates with many
different flats count more than single houses.

The numbers of the claim list come from 200 discovery flats, one per cluster. If large estates differ from small ones, the reserve can deviate from them for this reason
alone. A check with equal weight for every cluster shows it (section 9).

## 6 Uncertainty

Bootstrap with 4,999 draws of whole clusters (seed 20261219). The layouts of a flat are part of its value, so the randomness of the layouts is covered. Intervals are the 2.5 %
and 97.5 % quantiles. In the simulations of the reviews they covered the true value in 92 to 96 % of the cases for medium shares, but only in 89 to 92 % if 95 to 98 % of the real
flats show a pattern. An excess whose true difference is exactly 10 would then be declared in 4 to 10 % of the cases instead of 2.5 %. The method stays; results in this range get the
addition "close call" (section 7).

## 7 Decision rule

Four comparisons per claim: B2 and B3, each with both door rules. The margin is **±10 percentage
points** (lead author, 19 Dec 2026): one flat in ten.

| Status | Rule (`scripts/decide.py`) | Fixed sentence |
|---|---|---|
| observed excess | the whole 95 % interval lies above +10 in all comparisons, and the claim passes Benjamini–Hochberg at 5 % | "clearly more frequent than in the variants" |
| observed deficit | the same below −10 | "clearly less frequent than in the variants" |
| baseline-equivalent | in all comparisons both one-sided tests against ±10 pass at 5 % | "differs by at most ten in a hundred flats" |
| not testable | fewer than 50 clusters in one comparison; stays in the correction with p = 1 | "too few flats" |
| inconclusive | everything else, also if the baselines contradict each other | "cannot be decided with these data" |

The p-value of a claim is the largest of its p-values (for a difference: doubled, because both directions are open). Benjamini–Hochberg runs over all claims of the
list for "differs". The claims depend on each other; the result under the stricter correction of Benjamini and Yekutieli is added as a note. For "equivalent" there is no
correction over the claims: the 5 % hold per claim. A correction would make the status nearly unreachable, because most claims lie far from zero. It is noted which
equivalences would survive Benjamini–Hochberg, too. The status is decided with unrounded intervals.

**"Close call"** is added to an excess or deficit if less than 10 % or more than 90 % of the real flats show the pattern and the nearest interval bound lies less than 2 points beyond the margin.

**Reading.** The text gives two shares first: "true for x of 100 real flats and for y to z of 100 variants". It does not say that a status supports or contradicts a source: a
norm is not refuted because it is rarely met, and an excess can belong to a pattern that most real flats do not have.

## 8 The claims

`CONJECTURES_round1.md`: 29 claims. 24 come from the literature and the Swiss housing assessment system WBS, one from the design rules of the lead author, one was added by the analysts and three come
from the search. The list says for every claim what it depends on (doors, position or shape) and how far it
goes beyond its source. Nine claims describe one pattern, rooms that open from the hall and are no passages; the text counts them as one result. Two claims ask
whether the living room is the centre of the flat and also count as one.

Controls, computed with every comparison: an impossible claim must come out at 0 %, a trivial one at 100 % (a flat that breaks this counts as a program failure, section 12); and one generated layout per flat plays the
real flat, so that d must lie around zero. The first two are checked flat by flat before any result is written. On the discovery part the interval left out zero in 3 of 58 comparisons, about
as often as chance gives.

## 9 Checks that are reported but give no status

All use the door rule *dead ends* and both baselines unless stated otherwise (`round1.py checks`).

| Check | Question |
|---|---|
| Fixed shafts (B3 only) | Recorded shafts are obstacles, and as many kitchens and bathrooms as in the real flat lie at one. This condition partly fixes the answer for "the kitchen shares a wall with a bathroom"; the check therefore gives no status |
| Halls first | Every room that touches a hall gets its door there. Does the claim say more than "doors lead to the hall"? |
| Furnishable variants | Only variants in which every room can be furnished (furnishing program of the chair, commit 1e288db, standard of real flats). The first three door sets of every layout are tried; doors may move to either end of their wall |

For these three the program compares the same flats with and without the condition and gives one of these fixed readings to every excess or deficit:

| Reading | Rule |
|---|---|
| holds | the whole interval under the condition lies beyond ±10 on the same side |
| gone | it lies wholly within ±10 |
| not decidable | everything else |
| "weaker" is added | the change towards zero is secured: its paired 95 % interval excludes zero |

Only for "gone" the text may say that a difference disappears under the condition. It does not call the condition a cause.

| Check | What is reported |
|---|---|
| Flats without a usable layout | They count with a baseline share of 0 and then of 1. If the status changes, it gets the addition "depends on the flats without a layout" |
| Recorded roles | d for flats whose living room and entrance are named by the source |
| Clean clusters | d for clusters without any link to buildings used for tuning the generators (202 in the reserve) |
| Untouched clusters | d for the 75 reserve clusters that are not in the data set of Bielik et al. (`data/untouched.json`) |
| Every cluster counts one | d with equal weight for every cluster |
| Dwellings | d with every flat weighted by the number of its identical copies |
| Size | d by number of rooms: 1, 2, 3, 4, 5 and more (half rooms are rounded down), if at least 30 clusters |
| B1 | share after permuting the names in the real flat (100 random assignments) |
| Excluded flats | real share for claims about doors among flats with an oblique or split outline |

All numbers of this second group go into a table of the supplement. The text names recorded roles, clean, untouched and equally weighted clusters, dwellings and size only, and always, if d moves
by more than 10 points or if the interval lies wholly beyond +10 (or −10) in one of the two and wholly on the other side of this bound in the other (`round1.differs`). It names excluded flats if their share
differs by more than 10 points from the tested ones. B1 answers another question and stays in the table.

Furnishability is not a claim of its own: the standard of the program was set so that nearly all real flats pass. A test of real against generated
flats would be circular.

**What the checks did on the discovery part** (no finding; 200 flats, with fixed shafts 111):

- *Fixed shafts* change seven claims by 5 points or more, all of them securely: no bathroom at the living room (−9), 14 m² module (−9), living room and bedrooms 3.0 m wide (−6),
  one room 3.5 m wide (−6), largest bedroom furthest from the door (−5), bathroom at a window (+6), entrance door into the living room (+8).
- *Halls first* weakens the claims about halls, but no excess disappears.
- *Furnishable variants:* 88 % (B2) and 86 % (B3) of the tried flats with doors can be furnished. The differences hardly change (at most 3 points).
- *Flats without a layout* decide about the status of six claims that lie close to the margin (`living_integrated`, `living_at_entrance`, `largest_bedroom_far`, `living_between`, `wide_rooms`,
  `module14`).

## 10 Presentation

- One table in the order of the list, not sorted by result: real share, range of the variants, d with interval for the four comparisons, status, readings of section 9, what the claim depends on.
- One figure: four points with intervals per claim and the band of ±10, same order.
- Colours: two neutral ones for more and less frequent, grey for equivalent, white with an outline for undecided, each with a sign. No red and green, because
  the result says nothing about quality.
- Decision cards for every claim that depends on position or shape, whatever its status; the claims about doors share one card.
- One picture of a real flat with three variants of the same task, the first task in the order of the file.

## 11 Precision to expect

The column "±" of the list gives the expected half-width of the 95 % interval in the reserve; it lies between 2 and 8 points.
If the differences of the discovery part were the true ones, 17 claims would come out as excess with at least 80 % probability each; for twelve the result is open (normal approximation with the rule of section 7, the
comparisons taken as independent). The choice of claims on the same flats makes these numbers too optimistic for some claims. The dress rehearsal shows it on 145 other discovery flats: 13 of the 17 came out as excess again,
most of them within a few points. Four did not: "no bathroom shares a wall with the living room" (found by the search; +10 to +13 instead of +30 to +38), "the smallest bathroom lies nearer to the
entrance" (+11 to +16 instead of +34 to +40, too few clusters), "the largest bedroom lies furthest away" and "living room and bedrooms are 3.0 m wide". The rehearsal has fewer and only small clusters, so it
does not replace the test. No claim that was open in the list became clear.

A clear result for the claims about doors is nearly certain in advance; the open questions are the others.

## 12 Data version and order of work

Checksums of the source, the split and the discovery files: `data/MANIFEST.md`. Before the reserve is opened:

1. second review of the program for the reserve (`scripts/reserve.py`) and of this protocol: done (section 15);
2. rehearsals: `reserve.py rehearse` repeats the stored discovery files; `dress_rehearsal.py` sends discovery flats that are not among the 200 of the list through every step of the
   reserve in a copy of the project, including freezing and the lab server. Both passed on 19 Dec 2026; a cut file, a changed script and a second run were refused. To be repeated if a
   script changes before freezing;
3. freeze: `PROTOCOL.md`, claim list, split, all scripts, the programs of KREMLAS and of the furnisher, and the versions with checksums in `data/FROZEN.json`; commit, push, entry in the
   freeze register;
4. only then the program reads the reserve. Order: check that the source collection is unchanged, plan file, tasks, B2, B3, acceptance of the layouts, furnishing, comparison, status.

**What stops the program:** `FROZEN.json` missing, a frozen file, program or version changed, a file of layouts that does not hold exactly ten layouts for exactly the tasks, a run
record that does not fit the settings, more than 2 % program errors among the layouts.

**Only the claims of the list** and the controls are computed on the reserve. The other candidates of the search stay untested there.

**Flats on which a program fails** are left out, listed with the message and counted. Above 2 % of the flats in one step the run stops.

**Repairs.** Technical failures after opening may be repaired without changing a rule. `reserve.py repair` notes the script, old and new checksum, reason, time and whether results were already
known; each repair is described in `DEVIATIONS.md`. Protocol, claim list, predicates (`claims.py`), decision rule (`decide.py`), split and choice cannot be repaired.

A second validation on the buildings used for tuning or by the pilot study (1,445 buildings) is possible later. It needs the release of the pilot's vault and is labelled as
exposed.

## 13 Decisions of the lead author (19 Dec 2026)

1. **List:** the 28 claims as proposed. Afterwards the second review changed claim 3 from "wall or shaft" to "wall". The same change applies to its
   sister claim "two bathrooms share a wall"; it is now precise enough, and the rule of `choose.py` takes it as claim 4. Confirmed: 29 claims.
2. **Flats on several levels** are not part of round 1.
3. **Split by clusters** of site and identical plans: confirmed.
4. **Neufert:** the 37th edition (2002) is cited. The five pages were checked in the book. A later comparison with the 44th edition (2025) may add a remark; neither it nor a corrected page number
   changes a claim.
5. **Equivalence without correction** over the claims: confirmed.

6. **Freezing** with 29 claims, and one run on the reserve: about five hours on the lab server as soon as it is free, B2 (about 1.5 hours) and furnishing (about 5.5 hours) on the office computer.

## 14 Sources of the claims

- Bundesamt für Wohnungswesen (2015). *Wohnungs-Bewertungs-System WBS*, edition 2015 (criteria K15, K17, K19, K20).
- Byun, N., & Choi, J. (2016). See `concept/RELATED_WORK.md`; only the abstract was available.
- Downing, F., & Flemming, U. (1981). The bungalows of Buffalo. *Environment and Planning B*, 8(3), 269–293. doi:10.1068/b080269.
- Hillier, B. (2007). *Space is the machine* (electronic edition). <https://discovery.ucl.ac.uk/id/eprint/3881/>.
- Jiang, Z., Zhang, D., Liu, Q., & Liang, Y. (2026). Rethinking floorplan generation with space syntax. arXiv:2602.22507.
- Narahara, T., & Yamasaki, T. (2023). See `concept/RELATED_WORK.md`.
- Neufert, E. (2002). *Bauentwurfslehre* (37th ed.). doi:10.1007/978-3-322-96980-4.
- Seo, K. W. (2007). Space puzzle in a concrete box. *Environment and Planning B*, 34(6), 1071–1084. doi:10.1068/b32134.
- Steadman, P. (1983). *Architectural Morphology*. Pion.

## 15 Changes after the independent reviews

**First review.** `review_prereg/review_1.md` (an independent Claude agent with the standard brief; Codex had no budget left). Every finding was checked in the code first.

| Finding | Change |
|---|---|
| B1 program for the reserve missing, checks not coded | `reserve.py`, `common.open_reserve`; all checks of section 9 are coded and run on the discovery part |
| B2 module and widths measured on different areas | net area of the real room on both sides, shape compared at the same size |
| B3 common walls measured differently | one function for both sides; a fifth comparison for claims that say "shaft" (withdrawn after the second review) |
| B4 "equivalent" unreachable | no correction over the claims; outlook computed with the rule itself |
| B5 checks read imprecision as explanation | paired change and fixed readings |
| B6 wording of the status | fixed sentences, no "supports" or "contradicts"; what a claim depends on is shown |
| W1 derived roles favour more claims | `claims.unless` for all claims that use the entrance room or the doors of the living room |
| W2 two rooms at the outdoor space given by the task | claim dropped |
| W3 one flat per cluster in the list, all flats in the reserve | stated; check with equal weight per cluster |
| W4 generators incompletely described | table in section 4; setting by environment variable removed |
| W5 origin and change of `wc_near_entrance` | listed as added by the analysts. Before commit 9398355 was replaced, the claim counted steps; now it uses the straight line |
| W6 predicates differ from their sources | notes in the list |
| W7, W8 prior knowledge, effect of shafts | completed in sections 2 and 9 |
| W9 repetition, wrong duplicate rule | one family; two claims are duplicates only if their differences agree as well |
| W10 sentence and predicate | sentences or predicates adapted; tolerances in section 4 |
| W11–W14 presentation, furnishing, scope, too few cases | sections 3, 7, 9 and 10; tests for the estimator |
| G1 layout noise counted twice | removed |
| G3 weak control | a generated layout plays the real flat |

**Second review.** `review_prereg/review_2.md` (an independent Claude agent, model Fable, at the wish of the lead author; brief `brief_prereg_review_2.md`). Verdict: ready after the changes named.

| Finding | Change |
|---|---|
| II-B1 incomplete or wrong files of layouts would be analysed silently | every task needs exactly ten layouts; run record with checksums; `reserve.py accept` before any analysis |
| II-B2 the way of the reserve never ran, no way to repair | `dress_rehearsal.py`; failing flats are listed and left out up to 2 %; `reserve.py repair`; controls checked before results are written |
| II-B3 freeze incomplete | programs of KREMLAS and furnisher, versions and the state of the source are frozen and compared |
| II-W1 claim 3 could not reach any clear status, because the fifth comparison partly gave the answer | status from the four comparisons with "shares a wall" on both sides; fixed shafts only as a check |
| II-W2 all 211 candidates would be computed on the reserve | only the claims of the list |
| II-W3 intervals too narrow near 0 and 100 % | stated; "close call" |
| II-W4 generators stop by the clock | one run on an otherwise idle server, with a record |
| II-W5 flats on several levels would be opened | they stay out of the plan file |
| II-W6 six checks without a fixed reading | rule when the text names them (section 9) |
| II-W7, II-W8 wording, claims about the generators | neutral sentences; marks "no rule" and "shape" |
| II-W9 bedrooms of nearly the same size | left out for claims about the largest bedroom |
| II-G1 to II-G11 | unrounded decision; flats whose living room was chosen between two by its outdoor space count as derived; claim 13 (`kitchen_at_entrance`) joins the family of door claims; notes on sources; order of the furnisher's answers checked; program errors counted |
| Proposal to drop claim 23, now 24 (`living_hub`) | kept, as decided by the lead author; counted together with claim 22 (`living_integrated`) as one result, the reviewer's alternative |
