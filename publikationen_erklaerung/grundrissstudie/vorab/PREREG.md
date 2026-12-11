# Pre-registration: Does a floor plan pipeline that reached its results on development tasks keep its rate of plans passing the registered usability checks on fresh real flats?

Prof. Dr. Reinhard König in collaboration with Claude by Anthropic · 2026-12-11 · CC BY 4.0

*Frozen on 2026-12-11. Revised after the independent reviews of 2026-12-10 and 2026-12-11 (`analysis/review_prereg/review_1.md`,
`review_2.md`); the disposition of every finding is in the tables at the end. The SHA-256 of this file is in `analysis/PREREG.sha256`;
any later change is recorded in `analysis/DEVIATIONS.md`, never in this file.*

## 1. Purpose and commitment

The working paper evaluates a frozen floor plan pipeline on real flats for which a valid plan is known (the **witness**). This
pre-registration fixes four steps of the validation before any of their outcomes is inspected:

- **Step 1** (descriptive): how much the historical rates depended on keeping, among several hits of a search, the hit most similar
  to the original – a paired comparison of two retention rules on the same stored candidate pools.
- **Step 2** (confirmatory, primary): whether the rate of plans passing the registered usability checks ("level 2A", section 4.2)
  on the tasks used during development is retained on previously unused Swiss tasks, within a margin of 5 percentage points.
- **Step 3** (secondary): the same comparison for the CubiCasa5K protocol (section 5.3).
- **Step 4** (descriptive): how far the checker agrees with the blinded judgement of the lead author, an architect who also
  developed the checker, on a designed challenge sample.

Exactly the tests of section 8 are computed and all of them are reported, including those that cannot be estimated. Everything else
is called "exploratory, not pre-registered". Statements concern the frozen pipeline on tasks of the stated populations: not the quality
of the housing stock, not other generators, not equality of the two rates (P1 is a non-inferiority decision, not an equivalence test)
and not an adequate absolute success rate. "Minimally usable" in the paper means "passes the registered checks of section 4.2"; only
step 4 judges whether these checks match an architect's view. The English version is binding.

## 2. What was known before

- **Completed rounds** (pre-registrations and reports in `analysis/prereg_de/`, `analysis/reports_de/`), all on the development and
  test parts of the Swiss test bed: level-1 validity rose from 74.5 % to 97.8 % (E3i); the witness-relative level 2 of the B3c chain
  reached 81.1 % (95 % interval 78.0–84.1) on the test part (519 tasks × seeds 1 and 1001). In B3c the service check (level 2A
  without the final selection) found defects in the plan of the first chain for 480 of 1,038 task-seed pairs (46.2 %); a level-2A
  rate of the final B3c selection was not computed.
- **Witnesses:** all requested rooms furnished in 64 % / 60 % of the witnesses of the development / test part; the bathroom widths
  met by 47–49 % of the originals (`concept/stage2_habitable.de.md` §8). Level 2A of all witnesses of the populations was computed
  before freezing (`analysis/data/witness_l2a.json`, section 9): 546 of 1,002 reference witnesses (54.5 %), 3,265 of 5,071 fresh
  witnesses (64.4 %) and 509 of 998 CubiCasa witnesses (51.0 %) pass; all failures are in stage 2 (furnishing or bathroom rule);
  re-derived from the stored evidence under the evidence contract of section 4.2 (`witness_check.py --validate`,
  `analysis/data/witness_validation.json`), all 7,071 witness verdicts are confirmed, with no missing plan and no technical case.
- **Retention:** the runner kept the hit most similar to the original (concept, section 5.2); the size of the effect is unknown.
- **Probe runs of 2026-12-10** with the current variant: 12 Swiss tasks (first 12 of the rebuild list) and 6 CubiCasa tasks; their
  outcomes were seen. They are excluded from all populations of steps 2 and 3. A probe of step 1 ran on 8 tasks of the development
  part (outcomes seen; the development part belongs to the reference population of step 2, see section 3). The witness check was
  first run on the probe tasks (all 6 CubiCasa probe witnesses failed level 2A, 5 of them on furnishing or the bathroom rule).
- **Collection rebuild of 2026-11-29** (older KREMLAS version, retention by similarity, validity only): per-plan validity flags of all
  Swiss flats are public in the floor plan collection. No level-2A outcome of the current variant was computed for any fresh task
  before the rebuild below.
- **Rebuild with the current variant** (started 2026-12-10 18:23 on all 8,991 single-storey Swiss tasks, then CubiCasa5K). Generation
  began before this registration was frozen; the registration precedes any access to the quarantined outcomes. Outcome numbers are
  written to a closed log (`verdeckt.log`) and to result files that were not opened. Monitoring used counts of finished result files
  and the end-of-part marker of the progress log (`lauf.log`). The progress logs also contain outcome-related counts (tasks with
  several hits, tasks sent to the solver, changed retention choices); these lines were not deliberately read, but the log files were
  not technically closed. Step 1 was computed between drafting and freezing (rebuild paused); its outputs were kept in closed files.
  **Attestation** (2026-12-11, the sessions that prepared this registration): no closed outcome file (`verdeckt.log`, the queue
  outputs, result and selection files of the rebuild, step-1 result files, outcome lines of `lauf.log`) was opened or summarised;
  monitoring used process lists, file counts and end-of-part markers. This is a declaration, not a technical quarantine.
  **Release:** after freezing, the closed files are read only by `analysis/scripts/analyse.py` and `audit_sample.py`; the first
  complete run of `analyse.py` is the result (a run that stops at a gate of section 4.2 is not a result).
- **Briefs** (no generator outcome): in 5,797 of 6,073 Swiss tasks of the populations (95.5 %) and 851 of 998 CubiCasa tasks the
  required doors alone connect every interior room to the entrance; in the others some rooms are reached through openings that the
  brief does not list as door pairs (section 4.2).
- **Exterior-edge calibration** (section 4.5), computed after its threshold had been committed (draft commit 82220bd): 4,836 of 5,071
  Swiss fresh witnesses (95.4 %) get the same stage-1 verdict with plan-only edges; all 235 disagreements concern the exterior wall.
  Per edge (computed 2026-12-10 after the review): the plan-only rule never marks an edge as exterior that the storey data mark as
  interior; it misses 13.2 % of the exterior edge length (walls without windows).
- **Load:** other processes on the same computer vary during the rebuild and are not controlled (section 4.4).

## 3. Cases, units, points in time

Unit: a **task** = one flat of a data set, translated into a KREMLAS programme (rooms with area, minimum width and required
adjacencies; outline with typed edges and entrance). A task is **fair** if its witness is valid after derivation by KREMLAS, meets
stage 1 (exterior wall, front door, reachability) and has a known entrance (rule of round B1).

| Population | Definition | Tasks | Clusters |
|---|---|---|---|
| Swiss fresh (step 2) | fair Swiss tasks never in a development or test part of any round and not in a probe run, 1–5 rooms | 5,071 (455 / 1,321 / 1,992 / 1,181 / 122 for 1–5 rooms) | 1,915 buildings |
| – of these in buildings without any used task | counter-check (section 9) | 2,701 | 1,225 buildings |
| Swiss reference (step 2) | development + test part of the level-2 rounds (B1 split), 1–5 rooms | 1,002 (200 / 198 / 202 / 200 / 202; 501 development, 501 test) | 731 buildings |
| B3c test part (step 1) | test part of the level-2 rounds, all strata | 519 × seeds 1 and 1001 | tasks; buildings as sensitivity |
| CubiCasa5K (step 3) | single-storey translated plans with a fair witness (direct derivation, no repair search), not in a probe run, strata with ≥ 30 tasks | 998 (135 / 429 / 289 / 97 / 48; 15 six-room plans dropped) | plans |
| Audit sample (step 4) | section 5.4 | 160 plans + 20 repeats + 3 practice plans | – |

- "Fresh" means **previously unused flats**, not a building-held-out set: 2,149 fresh tasks lie in 598 buildings that also contain
  reference tasks. The cluster bootstrap keeps such buildings together; the counter-check on unseen buildings (section 9) shows
  whether the rate differs where no flat of the building was used.
- The reference is exposed by construction: P1 asks whether the pipeline, as developed on these tasks, does as well on unused ones.
  It does not re-estimate the historical 81.1 % (another endpoint) and does not measure a causal amount of overfitting.
- Swiss Dwellings v3.0.0; flats in the collection are already free of duplicates (same plan after any of the 8 orthogonal placements,
  area-weighted overlap ≥ 0.90; `sammlung/werkzeuge/doppelt.py`). This removes repeated plans, not families of similar plans.
- Room count = number of rooms of the Swiss Dwellings listing (`sammlung/daten/sd/liste.json`, CubiCasa analogous). The time budget
  of a search counts programme rooms (section 4.1); the two counts differ.
- Points in time: the rebuild (2026-12-10 ff.) for steps 2 and 3, the step-1 run, the audit after steps 2–3.

## 4. Outcome, variants, data

### 4.1 Level 1 "geometrically valid"

A door for every required adjacency (shared wall ≥ door width, as KREMLAS places doors), overlaps < 0.05 m², minimum widths and areas
met, delivered within the budget (rule of the rounds, `b2.k_gueltig` and the bridge check for solver plans). **Budget:** KREMLAS
counts a run as successful if its first valid hit falls within the run's time limit (10 s per programme room, at least 30 s, at most
300 s); a later hit of the same run (up to three are kept) may be retained by the selection without its own time check. A solver plan
is accepted if it is found within the solver's limit plus 7 s. Retries, fallbacks, furnishing and the second chain add work outside
these limits; total elapsed time per part is reported (section 4.3), not a per-task latency guarantee.

### 4.2 Level 2A "passes the registered usability checks" (primary outcome)

A task passes if the delivered plan is valid (level 1) and the service check finds no defect. The check (`b3.dienst_maengel`, checker
`testfeld/pruefer/bewohnbar.py`, Furnisher commit b0c2b38) does not score the plan against the witness geometry or its similarity to
the witness; it uses a semantic brief derived from the original (see "Information from the original" below). Exactly:

- **Exterior wall:** every room that the brief marks as needing one (flag `fassade` of the translation) touches an exterior edge of
  the task over ≥ 0.9 m (longest piece, a wall to a balcony or loggia counts). Exception: a dining room without its own exterior wall
  passes if it shares a wall at least a door wide with a living room, kitchen or living-kitchen that has one; whether that connection
  is open is not checked.
- **Front door:** a room that the brief connects to the entrance touches the entrance box over at least a door width.
- **Reachability:** every interior room (not fixed, not outdoor, not a staircase) is reachable from the entrance room through shared
  walls at least a door wide (door width = `tuer` + `tuerRand` of the task). This is **potential connectivity across shared walls at
  least a door wide**: the plan has a door for every required pair, but where a room is reached only across a wall without a required
  pair, an actual opening is not established by the plan. Where the brief's door pairs alone connect all rooms (95.5 % of the Swiss
  and 85 % of the CubiCasa tasks, section 2), level 1 already implies reachability through doors; a counter-check restricts P1 and C1
  to these tasks (section 9).
- **Furnishing:** every requested room is furnished by the Furnisher with the fixed set of its name. Requested rooms and names
  (`testfeld/pruefer/moebel.py`, `anfrage`):

  | Room of the brief | Requested as | Furniture set |
  |---|---|---|
  | living room, living/dining, living-kitchen, dining | Living room | sofa, dining table |
  | room or bedroom ≥ 6 m² (programme area) | Bedroom (largest) / Children 1–4 (next by area; from the 6th: Bedroom) | bed, wardrobe |
  | if the brief has no living room: the largest room ≥ 6 m² | Living room | sofa, dining table |
  | bathroom (by programme area, paired with the bathrooms of the original by area rank) | Bathroom if the paired original bathroom has a bathtub or shower or the area is ≥ 3.5 m², else WC | Bathroom: bathtub or shower (as in the original), toilet, washbasin; WC: toilet, washbasin |
  | kitchen | Kitchen, marked open if it is open to a living room in the original | kitchen unit |
  | room or bedroom < 6 m², hall, storeroom, staircase, fixed and outdoor spaces | not requested | – |

  Windows are placed on the task's exterior edges (≥ 0.9 m per window), doors at the middle of the longest shared wall of each required
  pair and at the entrance. The Furnisher may use its size variants of a piece. A room counts as furnished if the Furnisher reports
  it furnished without error. Rooms whose drawn polygon is smaller than 0.5 m² are not requested (a valid plan has none).
- **Bathroom rule g:** the bathrooms of the brief are ranked by programme area. If the largest has ≥ 3.0 m² and its rectangle admits
  the width (0.97·√area ≥ 1.70 − 0.08 m), the **widest** bathroom of the plan must be ≥ 1.70 m wide; if the second largest has
  ≥ 1.5 m² and admits 1.20 m, the second widest must be ≥ 1.20 m. Width = short side of the smallest rotated rectangle around the
  room's largest part. So the rule asks for "one bathroom at least 1.70 m wide and a second at least 1.20 m", not that the largest
  bathroom be the widest (Codex review, B2).

A task without a delivered valid plan fails. Denominator: all tasks of the population.

**Information from the original.** No witness-relative obligation and no similarity-based retention enter level 2A. The check uses
a semantic brief derived from the original before the search: which bathrooms are full bathrooms and which fixture they prefer
(fixture positions of the original, bathrooms matched by area rank), whether the kitchen is open (topology of the original), and the
room correspondence of the translation. A user without an original supplies these four items by hand.

**Evidence and technical non-completion.** Outcomes are reconstructed from the stored evidence (`analysis/scripts/reconstruct.py`:
source records, delivered plans, stage-1 check files, Furnisher requests and responses of both chains), not from the outcome fields of
the selection file. Evidence contract per chain and task:

- no source record → the task is missing from the chain; source "none" → no valid plan (an algorithmic failure, not technical);
- a delivered plan without plan record or check record → technical;
- the furnishing request is recomputed with the registered request code (`moebel.anfrage`, as `bewohnbar.main_plaene` builds it)
  from programme, exterior edges, original and plan. If the recomputed request is empty, the plan has no furnishing duty. Otherwise
  the stored request must exist and list the same rooms (name, area ± 0.01 m²) in the same order, and the stored response must exist,
  carry no apartment error and list the same rooms in the same order; any deviation → technical;
- several records with the same task identifier in one evidence file: identical copies are accepted, differing copies → technical.

A task is a **technical non-completion** if a chain that the selection rule needs is technical (chain 1 always; chain 2 if chain 1
is not free of defects), or if chain 2 is needed but has no record for the task. A technical task does not pass level 2A, even if
the other chain is complete and passes; it keeps level 1 if chain 1 delivered a checked valid plan. Technical tasks are listed with
their reasons, and a counter-check excludes them.

**Gates.** No verdict is computed if a task of a population is missing from chain 1, if technical non-completions exceed 1 % of a
part, or if more than 0.5 % of a part's non-technical tasks disagree with the selection file's flag or chain. **Recovery:** the
affected stage is recomputed with the frozen code for the affected tasks only: their evidence files are first moved to an archive
folder (so that the runner does not skip them), the reason and the attempt are logged, at most two attempts are made, results are
never chosen among attempts, and tasks still incomplete after the second attempt count as technical non-completions. The recovery
and its counts are reported in `analysis/DEVIATIONS.md`.

### 4.3 Secondary outcomes

Level 1; failed rules as an exclusive hierarchy (technical → no valid plan → stage 1 → furnishing → bathroom rule only → pass) and as
non-exclusive counts; share of tasks needing the second chain and share taking its plan; elapsed time per part from the progress log
(clock: its minute timestamps, first to last line, with the longest gap between consecutive lines, e.g. the pause for step 1). The witness-relative level 2 of the rounds is **not** computed for P1: the rebuild has no witness duties, and this outcome is not
needed for any claim (removed before freezing; it remains the endpoint of step 1).

### 4.4 Variants (frozen)

| Variant | Use | Components |
|---|---|---|
| B3c variant | step 1 | KREMLAS versions and settings of round B3c (`b2.EF_D2`, `b3.EF_B3`, D3 defaults, 10 s per room within 30–300 s), seeds 1 and 1001, 10 / 4 / 8 processes for KREMLAS / CP-SAT / Furnisher, runner `testfeld/bewohnbar/messung1.py` |
| current variant | steps 2, 3 | KREMLAS of the web tool (`entwurfsforschung/kremlas`, commit c60d8f0), runner `sammlung/kremlas_sammlung/kette_j.py` with `nachbau.cjs` (Planungsgrundlagen commit c9df8e52), seed 1, 12 processes |

Both: chain j (chain 1: KREMLAS programme g, CP-SAT programme h with exterior wall 0.9 m where KREMLAS fails or misses the exterior
wall, fallbacks; chain 2 only if chain 1 has service defects; fewer defects wins, tie → chain 1), Furnisher commit b0c2b38,
checker `testfeld/pruefer/bewohnbar.py` and `testfeld/bewohnbar/b3.py` (Planungsgrundlagen commit 72484698; `b3.py` unchanged since
round B3c). All files and their SHA-256 are in `analysis/data/MANIFEST.json` (section 12).

**Execution.** The rebuild processes each stage for all tasks of a part (KREMLAS search, solver for the failures, fallbacks, check,
second chain for tasks with defects), in identifier order, with 12 worker processes at reduced priority; fresh and reference tasks are
interleaved by identifier, not randomised; the solver, fallback and second-chain stages run only for tasks that need them. CubiCasa
runs after the Swiss part. Load from other processes is not controlled; time limits make results load-dependent, so residual
confounding by load remains, more for C1 than for P1. Interrupted runs resume from their files; no stage is rerun except under the
rule of section 4.2.

### 4.5 Exterior edges

Swiss tasks: edges from the storey plans (every exterior wall counts, `kanten_aussen_pool.json`). CubiCasa5K has no storey data:
edges come from the translation of the plan (window or exterior space). **Calibration** on the Swiss fresh tasks: share of tasks
whose witness gets the same stage-1 verdict with the plan-only edges (`feld.kanten` of the translation) as with the storey edges.
If this share is ≥ 90 %, step 3 is reported with a verdict; otherwise only descriptively. The calibration uses witnesses that pass
stage 1 with storey edges, so it measures agreement within that class only; per edge, the plan-only rule has no false exterior edges
and misses 13.2 % of the exterior length (section 2), i.e. it makes the exterior-wall rule stricter, not easier.

## 5. Specification per step

### 5.1 Step 1 – retention (B3c test part)

Both arms come from the same KREMLAS runs (all hits stored): arm O keeps the hit most similar to the original (as in B3c), arm R the
hit with the fewest service defects (stage 1, then stage 2; tie → earlier hit). Where arm R chooses the same hit as arm O in all four
runs of a task (programmes g and h0 × two seeds), arm O's result is used for both; otherwise arm R runs the downstream chain (solver,
fallbacks, check, second chain) again for that task. Estimand: rate(R) − rate(O) for level 2A and for witness-relative level 2, over
task-seed pairs. This is a paired comparison of two protocols on common stored candidate pools, conditional on that execution: the
rerun downstream work is time-limited and may vary for reasons other than the retention rule; S1 does not separate this. Its size is
not transferred to the current variant. Roster: exactly the 519 tasks of the test part, both seeds, otherwise no result. Also
reported: arm O against the stored B3c results (S1b, a reproducibility diagnostic, not a correction of S1; if a stored record of a
roster task is missing, S1b is reported as unavailable with the missing identifiers, never with the missing record as a failure), and
both-pass / O-only / R-only / neither counts over task-seed pairs (they reconcile with the rate difference) and over tasks (both
seeds passing).

### 5.2 Step 2 – primary test

- Estimand Δ = rate(fresh) − rate(reference) of level 2A, both from the rebuild with the current variant, seed 1. Rate of a part =
  Σ_k w_k · (share passing in room stratum k), w_k = share of stratum k in the reference population (about one fifth each), computed
  once and fixed in every bootstrap replicate. The rates answer a standardised question (a brief mix with about equal room counts),
  not the natural mix of the collection.
- Hypothesis (non-inferiority): Δ > −m with **m = 5 percentage points**. The two-sided 95 % interval implements the decision at a
  one-sided level of 2.5 %.
- **Margin.** At the expected rates (60–80 %), 5 points mean 5 more of 100 comparable briefs without a passing plan. The lead author
  delegated the choice of the margin (2026-12-10) and accepted it with the approval to freeze (2026-12-11). Rationale: a loss of this
  size is small for the use the paper addresses – deciding whether to try the generator first on a class of briefs – and a larger
  loss would be a reason to change that advice. The margin is a judgement fixed before outcomes, not derived from the
  seed variation of the rounds (about ±2–3 points); it is not widened for precision.

### 5.3 Step 3 – CubiCasa5K (secondary)

Δ_CC = rate(CubiCasa) − rate(Swiss reference), level 2A, current variant, seed 1, weights of the Swiss reference in the strata present
in CubiCasa with ≥ 30 tasks (renormalised, fixed). Verdict as in 7 only if the calibration of 4.5 reaches 90 %. **Interpretation:** C1
compares two complete dataset-specific protocols – translation of the plans, direct witness derivation, plan-only exterior edges,
annotation of fixtures and entrances – not the generator under measurement-equivalent conditions. Its verdict says whether the
pipeline's rate under the CubiCasa protocol is within 5 points of the Swiss reference. Differences between the protocols (stricter
exterior-wall rule, smaller rooms, different selection by direct derivation; direction of the selection effect unknown) are not
separated from the generator; no statement about national housing, typologies or causes follows. The fifth stratum has 48 plans.

### 5.4 Step 4 – audit

- **Purpose:** a designed challenge audit. Its cells are drawn by checker verdict, failure type and source, so sensitivity,
  specificity and κ describe this sample, not the checker on the population; the primary report is the disagreement count jointly by
  cell, pool, kind (generated / witness) and data set (Swiss / CubiCasa).
- **Sample** (`analysis/scripts/audit_sample.py`, seed 20261211, after steps 2 and 3). Generated plans, checker verdicts and defect
  categories come from the same evidence reconstruction as the primary analysis (the selected chain's plan and defects); tasks with a
  technical non-completion are not eligible; the selection file's flag is kept as a separate variable. Witnesses: `witness_l2a.json`
  without witnesses that are technical under the evidence contract (`witness_validation.json`). Exclusive pools in this order:
  40 generated passes; 20 generated plans with exactly one defect – 7 with only the bathroom rule failing, 13 with one stage-1 or one
  furnishing defect; 40 generated plans with two or more defects – 20 whose first failing category is stage 1, 20 furnishing; 30
  witnesses that pass and 30 valid witnesses that fail level 2A. (A failing bathroom rule alone is one defect, so bathroom-only plans
  are covered by the first one-defect pool.) A short pool is filled from the other pool of the same cell. In every pool one quarter
  from CubiCasa (rounded half up: 10; 2 + 3; 5 + 5; 8; 8), the rest Swiss; without a CubiCasa population all from Swiss; a short set
  is filled from the other set; a remaining shortage is reported. A task enters the sample at most once (never its generated plan and
  its witness together). 20 plans of the sample are shown a second time, rotated and/or mirrored (never unchanged); the order is
  shuffled until both showings of every repeated plan are at least 20 positions apart (otherwise no rating page is produced). Three
  practice plans from the probe tasks come first and are not analysed.
- **Display:** all plans drawn in one style (rooms with names and areas, doors, exterior edges, entrance; no furniture, no source, no
  checker verdict). Doors are drawn by the checker's rule (middle of the longest shared wall for each required pair, the front door on
  the outline at the entrance), so witness and generated plans look alike; they are reconstructed, not the delivered door geometry.
  Rooms carry the purpose the checker reads from the brief (bath with bathtub or shower, WC, open kitchen; other rooms by their
  programme name).
- **Rubric** (frozen, `analysis/scripts/audit_page.html`): per room "usable for its purpose with minimum furniture" (yes / no /
  unclear); front door at the entrance and every room reachable through doors (yes / no); overall "minimally usable" (yes / no, also
  when a room is unclear). Minimum furniture, circulation and exemptions are the rater's professional judgement; a door may be
  imagined moved along the same wall. The rater marks plans recognised. Rater: the lead author only. The page opens the plans in
  their order: the next plan opens only when access and overall verdict of the current plan are set; earlier plans may be revisited,
  but the first complete rating of each showing is stored unchanged with its time and is the one analysed. Browser storage is bound to
  the key's SHA-256; an export carries it, and an import or analysis with another key is refused. Ratings are exported before the key
  is opened; the analysis needs first complete overall ratings for ≥ 95 % of the plans.
- **Measures** (`analysis/scripts/audit.py`): jointly by cell, pool, kind and data set: drawn, rated, checker pass, rater yes,
  disagreements; pooled sensitivity, specificity and κ "in this designed sample", κ with a bootstrap stratified by pool × data set;
  for repeated plans the first showing (the smaller position, which the page enforces as the first seen) is analysed and the second
  gives the within-session agreement (not delayed test–retest reliability); "unclear" rooms, recognised plans and generated plans
  whose selection-file flag differs from the reconstructed verdict reported separately.

## 6. Estimation, uncertainty, seed

- Steps 2 and 3: cluster bootstrap with B = 9,999, Swiss clusters = buildings (drawn from the union of both parts), CubiCasa clusters
  = plans; weights fixed (5.2); percentile interval 95 %; a replicate with an empty stratum is drawn again; seed 20261211. Script
  `analysis/scripts/estimator.py`. Verdicts use the unrounded bounds.
- Step 1: paired bootstrap over tasks (both seeds of a task together), B = 9,999, seed 20261211; sensitivity: the same over buildings.
- Step 4: bootstrap over plans stratified by pool × data set (sizes fixed by the draw), B = 9,999, seed 20261211.
- By-stratum rates: Wilson intervals, descriptive and labelled as ignoring clustering, with task and building counts.

## 7. Reading

- **Step 2:** **retained** if the lower bound of the 95 % interval of Δ > −5; **shortfall** if the upper bound < −5; otherwise
  **inconclusive**. The margin is not changed after the computation; low precision leads to "inconclusive", not to a wider margin.
  "Retained" does not mean equal rates or a sufficient absolute rate.
- **Step 3:** the same three-way reading for Δ_CC, declared secondary and unadjusted: no claim of the paper requires it, and no
  family-wise error statement is made for P1 and C1 together.
- **Steps 1 and 4:** descriptive, with intervals; no verdict and no qualitative κ labels.
- Only P1 supports the confirmatory headline.

## 8. All tests

| ID | Statement | Population | Outcome | Comparison | Estimator | Reading |
|---|---|---|---|---|---|---|
| S1 | effect of reference-free retention | B3c test part, 2 seeds | level 2A, level 2 | arm R − arm O | paired bootstrap (tasks; buildings as sensitivity) | descriptive |
| S1b | repeat of B3c | B3c test part | level 2 | arm O − stored B3c | paired bootstrap | descriptive |
| P1 | rate retained on fresh Swiss tasks | Swiss fresh vs reference | level 2A | Δ | 5.2, 6 | three-way, m = 5 |
| P1a | level 1 of P1 | as P1 | level 1 | Δ | as P1 | descriptive |
| P1c | level 2A by stratum | as P1 | level 2A | rates | Wilson | descriptive |
| C1 | rate under the CubiCasa5K protocol | CubiCasa vs Swiss reference | level 2A | Δ_CC | 5.3, 6 | three-way, secondary |
| A1 | checker vs blinded rating | audit sample | overall rating | agreement per cell; pooled in-sample | 5.4 | descriptive |

## 9. Counter-checks (reported, not part of the verdict)

All restricted counter-checks report Δ with its interval and **no verdict**; strata with fewer than 30 tasks in a part are dropped and
the weights are those of the restricted reference.

- P1 with clusters = sites instead of buildings (interval only, no verdict); P1 without re-weighting (unweighted shares, no interval).
- P1 without technical non-completions.
- P1 and C1 restricted to tasks whose witness passes level 2A in both parts ("a witness passes these operational checks", not general
  architectural feasibility). Witness level 2A is the same check applied to the witness plan (`analysis/scripts/witness_check.py`;
  Swiss: storey edges; CubiCasa: plan-only edges, direct derivation, D11); computed before freezing for every task of the
  populations; a missing witness record, or a witness that is technical under the evidence contract (`witness_validation.json`),
  counts as not passing and is listed. If the validation finds a witness verdict that differs from `witness_l2a.json`, the analysis
  stops.
- P1 and C1 restricted to briefs whose required doors connect all rooms (section 4.2).
- P1 with the fresh part restricted to tasks in buildings without any used task (2,701 tasks).
- Rates of the development and the test half of the reference separately (context for I3).
- Share of witnesses passing level 2A and share of door-connected briefs in each population (context).
- Completeness and consistency (section 4.2): technical non-completions with reasons and disagreements with the selection file per
  part, with the full lists of identifiers.

## 10. Pre-registered presentation

- One decision card for P1: both standardised rates, Δ with interval and the line at −5, the verdict in words ("retained within the
  registered margin", "inconclusive", "shortfall greater than five points"); colour only alongside the words.
- Forest plot with lines at 0 and −5: P1 first, C1 below marked secondary with its protocol; counter-checks separate, without verdicts.
- Population flow (translation, witness validity, stage 1 and entrance, exposure and probes, strata, final denominator, run
  completion) and a comparability table Swiss / CubiCasa.
- Rates by room stratum with task and cluster counts for reference, fresh and CubiCasa; failed rules as the exclusive hierarchy.
- S1 as a paired table (both arms, both levels, both-pass / O-only / R-only / neither).
- A1 as a disagreement panel by cell, kind and set; the pooled 2 × 2 table with κ subordinate.
- Plan sheets: after the analysis, one fresh Swiss task per exclusive category of 4.3 (technical, no valid plan, stage 1,
  furnishing, bathroom rule only, pass), drawn with seed 20261211; each shown as witness and generated plan with the failed rules
  marked, labelled diagnostic; where no plan was delivered, the generated panel says "no plan delivered"; an empty category is
  reported as empty.
- Resources: elapsed time per part, worker settings, share of second chains.

## 11. Power

Simulation with an artificial outcome (`analysis/scripts/power.py`, populations of section 3, weights fixed as in 5.2, B = 999, 300
repetitions per cell, Monte Carlo 95 % intervals; building and site effects are shares of latent variance, not binary-outcome
intraclass correlations; `analysis/data/power.json`):

| Scenario | p ref. | building / site share | true Δ (pp) | retained | inconclusive | shortfall | mean half-width (pp) |
|---|---|---|---|---|---|---|---|
| P1 equal strata | 0.60 | 0.0 / 0.0 | 0.0 | 80.3 % (75.5–84.4) | 19.7 % | 0.0 % | 3.71 |
| P1 equal strata | 0.60 | 0.0 / 0.0 | −2.5 | 30.0 % (25.1–35.4) | 70.0 % | 0.0 % | 3.72 |
| P1 equal strata | 0.60 | 0.0 / 0.0 | −5.0 | 2.7 % (1.4–5.2) | 94.7 % | 2.7 % | 3.73 |
| P1 equal strata | 0.60 | 0.0 / 0.0 | −7.5 | 0.3 % (0.1–1.9) | 71.3 % | 28.3 % | 3.73 |
| P1 equal strata | 0.60 | 0.3 / 0.0 | 0.0 | 77.0 % (71.9–81.4) | 23.0 % | 0.0 % | 3.72 |
| P1 equal strata | 0.60 | 0.3 / 0.0 | −2.5 | 25.7 % (21.1–30.9) | 74.3 % | 0.0 % | 3.73 |
| P1 equal strata | 0.60 | 0.3 / 0.0 | −5.0 | 2.7 % (1.4–5.2) | 94.3 % | 3.0 % | 3.75 |
| P1 equal strata | 0.60 | 0.3 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 79.3 % | 20.7 % | 3.75 |
| P1 equal strata | 0.75 | 0.0 / 0.0 | 0.0 | 86.0 % (81.6–89.5) | 14.0 % | 0.0 % | 3.27 |
| P1 equal strata | 0.75 | 0.0 / 0.0 | −2.5 | 29.7 % (24.8–35.1) | 70.3 % | 0.0 % | 3.30 |
| P1 equal strata | 0.75 | 0.0 / 0.0 | −5.0 | 1.0 % (0.3–2.9) | 95.7 % | 3.3 % | 3.33 |
| P1 equal strata | 0.75 | 0.0 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 72.0 % | 28.0 % | 3.38 |
| P1 equal strata | 0.75 | 0.3 / 0.0 | 0.0 | 83.7 % (79.1–87.4) | 16.3 % | 0.0 % | 3.29 |
| P1 equal strata | 0.75 | 0.3 / 0.0 | −2.5 | 29.3 % (24.5–34.7) | 70.7 % | 0.0 % | 3.32 |
| P1 equal strata | 0.75 | 0.3 / 0.0 | −5.0 | 1.0 % (0.3–2.9) | 97.0 % | 2.0 % | 3.33 |
| P1 equal strata | 0.75 | 0.3 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 69.0 % | 31.0 % | 3.38 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.1 / 0.0 | 0.0 | 84.0 % (79.4–87.7) | 16.0 % | 0.0 % | 3.43 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.1 / 0.0 | −2.5 | 36.7 % (31.4–42.3) | 63.3 % | 0.0 % | 3.44 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.1 / 0.0 | −5.0 | 2.0 % (0.9–4.3) | 96.3 % | 1.7 % | 3.41 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.1 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 63.7 % | 36.3 % | 3.39 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.3 / 0.0 | 0.0 | 82.7 % (78.0–86.5) | 17.3 % | 0.0 % | 3.42 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.3 / 0.0 | −2.5 | 34.7 % (29.5–40.2) | 65.3 % | 0.0 % | 3.44 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.3 / 0.0 | −5.0 | 3.7 % (2.1–6.4) | 91.3 % | 5.0 % | 3.42 |
| P1 heterogeneous strata | 0.85 … 0.50 | 0.3 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 71.3 % | 28.7 % | 3.41 |
| P1 building + site effect | 0.60 | 0.2 / 0.2 | 0.0 | 78.0 % (73.0–82.3) | 22.0 % | 0.0 % | 3.72 |
| P1 building + site effect | 0.60 | 0.2 / 0.2 | −2.5 | 23.3 % (18.9–28.4) | 76.7 % | 0.0 % | 3.74 |
| P1 building + site effect | 0.60 | 0.2 / 0.2 | −5.0 | 2.7 % (1.4–5.2) | 94.3 % | 3.0 % | 3.73 |
| P1 building + site effect | 0.60 | 0.2 / 0.2 | −7.5 | 0.0 % (0.0–1.3) | 75.0 % | 25.0 % | 3.75 |
| C1 equal strata | 0.60 | 0.3 / 0.0 | 0.0 | 45.7 % (40.1–51.3) | 54.3 % | 0.0 % | 5.17 |
| C1 equal strata | 0.60 | 0.3 / 0.0 | −2.5 | 12.0 % (8.8–16.2) | 88.0 % | 0.0 % | 5.21 |
| C1 equal strata | 0.60 | 0.3 / 0.0 | −5.0 | 3.3 % (1.8–6.0) | 92.0 % | 4.7 % | 5.23 |
| C1 equal strata | 0.60 | 0.3 / 0.0 | −7.5 | 0.0 % (0.0–1.3) | 85.0 % | 15.0 % | 5.23 |

Reading. In the scenarios investigated, the verdict rule showed no clear inflation of its error at the margin: when the true loss
is exactly five points, "retained" occurred in 1.0–3.7 % of repetitions (Monte Carlo upper limits up to 6.4 %, so with 300
repetitions per cell precise 2.5 % control is not established); other cluster-size relations, dependence structures and extreme
stratum rates were not simulated. With no true
loss, P1 is retained in 77–86 % of repetitions, depending on the reference rate and on the building and site effects; at a true loss
of 2.5 points in 23–37 %. The study can therefore show non-inferiority only if the pipeline loses little or nothing on the fresh
tasks against its generated plans on the exposed reference tasks. A true loss of 7.5 points is reported as a shortfall in only 21–36 % of repetitions and otherwise as inconclusive: an
inconclusive P1 is not evidence of equivalence, and a shortfall verdict is expected only for large losses. C1 has wider intervals
(mean half-width 5.2 points against 3.3–3.8 for P1) and is retained in only 46 % of repetitions with no true loss; an inconclusive C1
is the expected outcome and carries no verdict about transfer. Building and site effects of the simulated size change the results by
at most a few points; the latent shares are assumptions, not estimates.

## 12. Data version

- `analysis/data/MANIFEST.json` SHA-256 def61ef0a77245dc53c65584947a5d8edaa7cd9d6abacb266a1a303fdf42a2b6: SHA-256 of every input and code file (frozen derived data, analysis code,
  runners, checker, CP-SAT bridge and solver, Furnisher bridge, task inputs, KREMLAS of the web tool), the commits, the observed
  environment (Python, Node, package versions, environment variables) and the stated worker settings. `analyse.py` first checks the
  manifest itself against the SHA-256 in this text and stops if it or any listed file differs.
- Derived data: `analysis/data/populations.json` SHA-256 8201c721e5a3de26744cd4119fa337da13869c2f3969972d13bd08c85014592c; `analysis/data/cubicasa_calibration.json` SHA-256
  f74e120c81cd4b53d3ce9c180c70494bb2ab690f79efe2bedfc1bc25b0fad4a3; `analysis/data/witness_l2a.json` SHA-256 a62284907ee804ee230dfea2f08d9dae3a6891dac18898de27037361d3a7f4a0;
  `analysis/data/power.json` SHA-256 4b4d7d17d141a00dbc41391182509eb0d7bc0ef10d83ba887bbec8fe0e314d4c; `analysis/data/witness_validation.json`
  SHA-256 98daa2af3c4a535c9607e1df9906cbdfe19c23c031752ae69778cae0ebfe5122.
- Code: Planungsgrundlagen commits c9df8e52 (rebuild) and 72484698 (step 1, checker), `entwurfsforschung/kremlas` commit c60d8f0,
  Furnisher b0c2b38; the analysis code of this project is identified by its SHA-256 in the manifest (the freeze commit itself is
  recorded in `analysis/PREREG.sha256` and the archive entry, not in this text).
- The SHA-256 of every evidence file the reconstruction reads (source records, plans, check files, programmes, exterior edges,
  Furnisher requests and responses of both chains, selection files, step-1 files) is recorded in the result (`evidence_sha256`).

## Disposition of the review findings (2026-12-10)

| Finding | Disposition | Where |
|---|---|---|
| B1 reachability, dining exception | partly: checks kept (the running rebuild uses them), described exactly; counter-check on door-connected briefs | 4.2, 9 |
| B2 furnishing evidence, eligibility, bathroom ranking | adopted: technical non-completion rule, eligibility table, bathroom rule stated as implemented | 4.2 |
| B3 weights in the bootstrap | adopted: fixed weights, test, power rerun | 5.2, 6, 11 |
| B4 partial runs, consistency | adopted: roster, thresholds, reconstruction from evidence | 4.2 |
| B5 freeze of inputs and code | adopted: manifest checked by `analyse.py`, evidence hashes after completion | 12 |
| B6 calibration and transfer | adopted as narrowing: C1 interpreted as protocol comparison; per-edge calibration added | 4.5, 5.3 |
| B7 audit interpretation | adopted: designed challenge audit, per-cell disagreements, stratified bootstrap | 5.4 |
| B8 outputs not implemented | adopted: witness-relative level 2 for P1 removed; failures, second chain, elapsed time, stratum intervals implemented | 4.3, 8 |
| I1 information from the original | adopted | 4.2 |
| I2 fresh is not building-held-out | adopted: wording and counter-check on unseen buildings | 3, 9 |
| I3 combined reference | adopted: interpretation, development and test rates separately | 3, 9 |
| I4 margin | adopted: rationale, one-sided level stated | 5.2 |
| I5 power | adopted: heterogeneous strata, site effect, C1, Monte Carlo intervals | 11 |
| I6 step 1 downstream noise | adopted: interpretation, building sensitivity, paired cells | 5.1 |
| I7 budget | adopted: definition | 4.1 |
| I8 load | adopted: execution described, residual confounding stated | 4.4 |
| I9 exposure trail | adopted: monitoring and log contents disclosed | 2 |
| I10 CubiCasa selection and scale | partly: interpretation narrowed; scale plausibility (median areas within ~10 % of Swiss) in the paper, no independent scale study | 5.3 |
| I11 single rater, rubric | adopted: rubric frozen, recognition flag, practice plans, export before key | 5.4 |
| I12 audit implementation | adopted | 5.4 |
| I13 witness-pass restrictions | adopted: support rule, no verdicts, missing records listed | 9 |
| M1 decision status | adopted (`PREREG_draft.md`) | – |
| M2 multiplicity, κ labels | adopted | 7 |
| M3 inverse normal | adopted (standard library) | 11 |
| M4 illustrations, licence | adopted: registered selection; Furnisher licence "intended MIT, pending" | 10 |

## Disposition of the second review (2026-12-11)

The second review (`analysis/review_prereg/review_2.md`) judged B3, I3, I7, M3 resolved, B6, I2 resolved for the narrowed claim and
the rest partly or not resolved. The three decisions of the lead author of 2026-12-11 (C1 as protocol comparison, checker unchanged,
freeze after this review) were not reopened.

| Finding | Disposition | Where |
|---|---|---|
| F1 evidence contract (missing request counted as zero defects, recovery by the other chain, duplicates, room correspondence) | adopted: request recomputed with the registered code, room-by-room match of request and response, differing duplicates technical, a technical needed chain fails the task; synthetic tests | 4.2; `reconstruct.py`, tests |
| F2 second-chain completeness, recovery | adopted: missing chain-2 record of a task that needs it is technical; recovery procedure registered (archive, at most two attempts, no choice among attempts) | 4.2 |
| F3 manifest not authenticated, incomplete | adopted: manifest checked against the digest in this text; CP-SAT bridge, solver, programme module added; observed environment and package versions; all evidence files hashed; tampering test | 12; `analyse.py`, `make_manifest.py` |
| F4 impossible bathroom-only pool | adopted: pools redesigned (7 bathroom-only one-defect plans, 13 other one-defect plans, 20 + 20 two-or-more-defect plans) | 5.4 |
| F5 audit and analysis on different outcomes | adopted: audit draws from the reconstructed evidence; technical tasks not eligible; selection-file flag kept separately | 5.4 |
| F6 first showing, storage | adopted: page opens plans in order, first complete rating stored unchanged with time and analysed; storage bound to the key; separation a hard requirement | 5.4 |
| F7 reporting vs implementation | adopted: no verdict for P1a and the site variant; elapsed-time clock; building counts per stratum; task-seed transition counts; joint audit table; audit bootstrap by pool × data set; full identifier lists; unweighted P1 without interval | 4.3, 5.1, 5.4, 6, 9 |
| F8 contradicting statements | adopted: "does not score against the witness", "potential connectivity", power wording; draft D4, D9 and D1 corrected | 4.2, 11; `PREREG_draft.md` |
| S1 witness evidence validation | adopted: `witness_check.py --validate` under the same contract; technical witnesses do not pass; differing verdicts stop the analysis | 2, 9 |
| S2 power wording | adopted: softened; no change of the margin | 11 |
| S3 missing historical records in S1b | adopted: S1b unavailable with the missing identifiers | 5.1 |
| S4 hierarchy, illustrations | adopted: one hierarchy (technical first); empty categories and "no plan delivered" panel | 4.3, 10 |
| I4 margin attribution | adopted: delegation and acceptance stated | 5.2 |
| I9 exposure trail | adopted: dated attestation and release rule (declaration, not technical quarantine) | 2 |
| Limitations listed by the reviewer | carried into the paper (generation before registration, exposed reference, building overlap, original-derived semantics, C1, single seed and load, single rater, reconstructed doors, Wilson intervals, multiplicity) | paper |
