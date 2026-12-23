# Pre-registration addendum A1: KREMLAS before and after "rules n"

Status: **frozen 2026-12-18** with the approval of the lead author. Binding language English; a German translation follows.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0

This addendum does not change the frozen pre-registration of the working paper (`analysis/PREREG.md`, SHA-256 `e37a47c7…`).
Its verdicts stand as they are. The addendum registers one further, separate comparison, registered and run after the main
analysis.

## 1. Purpose and commitment

After the validation, the lead author asked for stricter usability rules (16 December 2026, "rules n"):

- minimum clear widths by kind of space: hall, WC and ancillary rooms 1.0 m, kitchen 1.5 m, habitable rooms 2.0 m, never wider than
  in the original plan (operational definition in appendix A);
- the long side of a balcony, loggia or terrace lies on the façade (at least 80 % of the long side touches the open air).

Since 17 December 2026 the KREMLAS web tool uses rules n by default; `?regeln=b3c` restores the behaviour before. The addendum asks:

> **Q:** On Swiss tasks from sites that were neither inspected individually nor used in developing the pipeline or rules n
> (section 2), does the web-tool port of the main study's step-2 pipeline
> (chain j) deliver more plans that pass the web tool's strict check with rules n when it runs with rules n than when it runs with
> the earlier rules; and can a loss of more than five percentage points on the web tool's strict check under the earlier rules be
> excluded?

We commit to running exactly the tests in section 6 once, reporting every one of them, and listing every departure in
`analysis/addendum_rules_n/DEVIATIONS.md`. The result describes the automated check of two configurations of the web-tool port of
chain j on the registered population under the stated computing conditions. It is not a re-run of step 2: search, conversion and
check are the web tool's (section 4), so differences to step 2 are expected and are reported (7.1), not corrected. It says nothing direct about housing quality, building regulations,
human judgement of usability, or other generators.

## 2. What was known before (exposure)

The sampling frame consists of tasks that **were analysed before**, by the old pipeline in the main study. What separates them from
the development material: no frame task has ever been run with rules n, and no sampled task shares its site with any task that was
looked at individually or used to develop the pipeline or rules n (section 3).

| Source | Tasks | What was seen |
|---|---|---|
| Main study, step 2 (10–13 Dec) | all fresh Swiss tasks, including the frame | old pipeline: pass rates (aggregate) |
| Audit, article figures (11–15 Dec) | 132 tasks, listed in `exposure_haupt.json` | individual plans; their **sites are removed** from the frame (section 3) |
| Development of pipeline and rules n | 1,261 reference and probe tasks (baseline rounds, B1 rounds, probe runs of 10 Dec), listed in `exposure_haupt.json` | individual and aggregate outcomes; their buildings were already outside the frame, their **sites are removed** too (section 3) |
| Later check D2 (15–16 Dec) | 1,169 frame tasks among others | aggregate counts of narrow halls/rooms, misplaced balconies and split rooms among passing plans of step 2 (`extra_checks.json`). **These counts motivated rules n.** |
| Comparison 100 (16 Dec) | 100 reference tasks (B1 test part) | old vs. new, solver chain: passed 15 vs. 37 |
| Corridor test (17 Dec) | 200 reference tasks (B1 development part) | common evolutionary start, solver chain only: passed 38 (old) vs. 59 (rules n), discordant 13 vs. 34, McNemar p = 0.003; earlier strict check 86 vs. 89 |
| Run times (16 Dec) | reference tasks | the search with rules n took 162 s on average against 55 s (maximum 537 s), mostly over its budget (section 4) |
| Driver tests (18 Dec) | 12 reference tasks (B1 development part), twice | the driver of section 4 on the lab server, used to check the code and the run time. Outcomes seen with the final driver: P1 passed 2 (O) vs. 3 (N), S1 passed 10 (O) vs. 7 (N), one task of N without a plan; median time per task 20 s (O) vs. 258 s (N), 22 of 23 rules-n searches over budget |

Rules n were designed after seeing aggregate defect counts that include frame tasks. The addendum therefore does **not** test a
rule set on untouched data. It tests whether rules n, designed from aggregate defects of this population, deliver more passing
plans on tasks of it from sites that were never run with rules n, never inspected individually and never used in development. The
ledger `exposure_haupt.json` records every used task by source, the removed sites per source, and how many sampled tasks were part
of the D2 counts. The driver test on 12 reference tasks hints that N may do worse on S1; this is one reason the guard T2 is
registered, and its power is shown in section 8.

## 3. Cases, sampling and estimand

- **Frame:** `fresh_unseen_building` in `analysis/data/populations.json`: 2,701 fresh Swiss tasks whose building contains no task of
  any earlier exposure of the main study; 1,225 buildings on 744 sites (site and building from the Swiss Dwellings metadata in `populations.json`).
- **Removed before drawing:** every frame site that holds a task used before (`exposure_haupt.json`): shown individually (audit sample
  `analysis/audit/key.json` with its practice items, article figures `passing_examples.json` and `plan_sheets.json`, the task
  excluded by the lead author in `good_examples.py`) or used in development (baseline and B1 rounds, `teilung.json`,
  `teilung_b1.json`; probe runs of 10 Dec). The site of a used task comes from `populations.json` or else from its Swiss Dwellings
  flat file; if neither exists, the sampler stops. 294 of 744 sites are removed; **450 sites with 1,422 tasks remain.**
- **Draw** (`stichprobe.cjs haupt`, seed 18122026, generator `simulationen/_gemeinsam/zufall.js`): all 450 eligible sites (D4), one
  task per site at random. The sampler asserts metadata for every frame task, at
  least 450 eligible sites, unique ids, sites and buildings, and that no sampled task or site was used before.
- **Order of arms:** balanced, 225 tasks "O then N" and 225 "N then O", assigned at random by the same generator.
- **Estimand:** the site-weighted paired difference N − O (each site counts once, with one of its tasks at random) over the 450
  eligible sites. Every eligible site is included, with one of its tasks drawn at random; the exact tests treat the tasks as
  independent draws, which is conservative for this frame. Inference to the wider population of comparable Swiss flats is by analogy, not by
  design.
- **Independence:** one task per site removes clustering within buildings and sites. Sites differ by architect, year and
  programme; we treat the 450 pairs as independent, which the exact McNemar test assumes. Remaining dependence (same architect or
  competition) is not modelled and is named as a limitation.
- **Strata:** results are reported by number of rooms (1–5); no stratified drawing, no weights.
- Committed with the frozen file and listed in the manifest (section 11): `sample_haupt.json` (ids, order, frame counts),
  `eingabe_haupt.json` (run input), `exposure_haupt.json` (ledger).

## 4. The two arms (paired, same task, same machine)

Both arms run a port of the pipeline of the main study's step 2 (chain j: `kette_j.py` with `b3.py`, the staged batch form of the
web tool's tab "Collection" with "Habitable" on). The driver `lauf.cjs` follows its stages and acceptance rules, using the functions
of the KREMLAS web tool (`kremlas/modell.js`, `bewohnbar.js`, `moebel.js`; KREMLAS unchanged since the rules-n commit f0b7cdc), the decision
logic in `entscheidung.cjs` (tested with synthetic cases in `test_entscheidung.cjs`), and the CP-SAT service solver (`cpsat.py`,
OR-Tools 9.15.6755).

| | Arm O (earlier rules, `?regeln=b3c`) | Arm N (rules n, web-tool default since 17 Dec) |
|---|---|---|
| Search, chain 1 | programme g | programme n |
| Search, chain 2 | programme h | programme nh |
| Solver (both chains) | programme h, `--fassade 0.90` | programme nh, `--fassade 0.90 --aussenlage 0.80` |
| Parameters of search and solver conversion | – | `aussenlage 0.8`, `schmal` (app.js `BW_REGLER`) |
| Service check (ranks hits, decides on chain 2, chooses the plan) | rules b3c | rules n |

Stages of one chain (identical in both arms; source rule in brackets):

1. **Search.** KREMLAS, wall on, 100 generations per run, 2,400 repair attempts, proximity 0, seed 1, up to three hits; budget
   10 s per space without fixed spaces, at least 30 s, at most 300 s. The time is checked after every step of 25 generations
   (`nachbau.cjs`), so a step that starts before the deadline runs to its end, and a hit found within a step counts at the end of
   that step. The first hit is "on time" if it came within the budget (`b2.k_gueltig`). Overruns are logged per search.
2. **Choice of hit.** Among all hits, also late ones, the one with the fewest defects of the service check (stage 1, then stage 2;
   ties: earlier hit) (`kette_j.treffer_waehlen`).
3. **Acceptance.** The chosen hit is taken if the first hit was on time and its façades are met. Otherwise the solver with façade
   runs on the genes of the chosen hit, or, without any hit, of the individual with the smallest f3 (`nachbau.cjs`). The solver
   result is accepted if it converts into a plan and the solver finished at least 7 s inside the budget (`b3.cp_ok`; the 7 s are a
   reserve for the conversion, not a limit on it). Otherwise the hit without façade if it was on time; otherwise the solver without
   façade, with the same acceptance rule.
4. **Solver.** As in step 2: 1 worker, seed 1, 10 s per space (30–300 s), `linearization_level:0`, grid 0.1 m, fallback grid
   0.05 m with overhang 0.1 m; one retry after a crash; a crash after the retry counts as "not solved" and the chain continues with
   its next stage, as in step 2.

Chain 2 runs only if the plan of chain 1 has defects or there is none; chain 2 wins only with fewer defects (stage 1 first), ties
to chain 1 (`kette_j.waehlen`).

**Port, not a copy.** The driver converts solver results with the web tool's `trefferAusLoesung` (800 repair attempts; for requests
with façade with `funktion` and `fassadeM` as `app.js` does), not with the study's bridge `k3a_bruecke.cjs`. In arm N, when the
conversion fails with `schmal`, `trefferAusLoesung` retries once without `schmal`, continuing the same random stream (`modell.js`);
the outcome check stays strict, so a plan from that retry is judged with rules n like every other. The retry happens inside
`trefferAusLoesung` and cannot be observed without changing the web tool, so its use is not recorded. A narrow space in the
delivered plan is logged per record; it can also arise without the retry and is not an indicator of it. This is how the web tool behaves; we test the shipped behaviour. Counter-check 7.1 compares arm O with step
2 on the same tasks; it cannot separate search variation from checker differences and is descriptive only.

**Machine** (lead author 18 Dec: the lab server must stay usable as a web server): lab server infau-research, one temporary
container from image `a1-regeln-n:2` (digest in section 11), limited to 12 of 24 threads and 12 GB memory, low CPU weight
(`--cpu-shares 256`), processes at `nice 19`; 12 worker processes, each handling every 12th task and running both arms of a task one
after the other in the drawn order. Before any worker starts, `start.sh` checks that `PREREG_A1.md` in the run folder has the
published checksum (passed at launch as `A1_PREREG_SHA256`), that the launch list `a1_haupt.sha256` has the checksum of the manifest
entry `startliste_sha256`, and that every listed file (input, driver, decision module, solver, KREMLAS modules) has its checksum;
otherwise it stops. Each worker then compares its own provenance (below) with the manifest before its first task and stops on any
difference (`test_herkunft.cjs`). The container is started from the image id of the manifest, not from a tag. Launch command:

```
docker run -d --rm --name a1-haupt --user $(id -u):$(id -g) --cpus 12 --memory 12g --cpu-shares 256 \
  -e TEIL=haupt -e P=12 -e HOME=/tmp -e A1_PREREG_SHA256=<published checksum of PREREG_A1.md> \
  -v ~/a1:/a1 <image_id of the manifest> sh /a1/start.sh
```

This is performance under a shared-server scheduling policy. Running both arms of a task back to back and balancing the order
reduce, but cannot remove, differences in load; arm N is slower and also changes the load other workers see. Time limits make
search and solver non-deterministic; we report this and do not rerun. Every arm record logs start and end time, CPU seconds of the
Node worker (the solver's CPU time is not included; its wall time is logged per call), the server load average at start and end,
search overruns and solver crashes. Every record also carries its provenance: checksums of input, driver, decision module and
solver, a checksum over the KREMLAS modules actually loaded (`module_sha256`), the Node and OR-Tools versions and the KREMLAS
commit label; the analysis accepts a record only if all of them equal the manifest.

**Failures.** A *stage failure* (solver crash after retry, conversion without plan) ends that stage; the chain continues. A
*terminal arm failure* (an exception in the driver) gives the arm "no plan" and is listed. A worker that stops leaves the missing
files; it is restarted on the same container image and resumes only if every existing record carries the provenance of the
manifest (otherwise it stops). `start.sh` writes "fertig" only when every worker exits with 0.

## 5. Outcomes (unit: task; every task counts, also without a plan)

The final plan of an arm is judged with `pruefeGanz(…, "n")` and `pruefeGanz(…)` (earlier rules b3c) from `kremlas/bewohnbar.js`,
exterior-wall edges from `testfeld/pruefer/ergebnisse/kanten_aussen_b1_sammlung.json` (all frame tasks covered), furnishing with the
web tool's furnisher (`moebel.js`). The furnisher builds its answer by mapping over the requested rooms, so answer entry k belongs
to requested room k, also for rooms with the same name (two bathrooms); `test_moebel.cjs` shows this by swapping two bathrooms of
different size in a reference request. The answer is complete if it reports no overall error and its room names equal the
request's in the same order; otherwise the plan counts as not passed in both outcomes and is listed. Every record stores, per
position, the requested room (name, area) and the answer (name, score, furnished).

No similarity score against the original plan enters selection or outcome. The task itself comes from the original: the room
programme, bathroom and open-kitchen data, the plot outline with exterior walls, and the cap "never wider than in the original" of
the width rule.

| ID | Outcome | Definition |
|---|---|---|
| P1 | **passed, web check with rules n** (primary) | a plan exists, the furnisher answer is complete, and the plan has no defect at stage 1 (façade, entrance, reachability, balcony, widths) and stage 2 (furnishing, bathroom) under rules n |
| S1 | passed, web check with the earlier rules | the same with the earlier rules (b3c); a port of the study's strict check, not shown to be equivalent to it (7.1) |
| S2 | later-check defect | among tasks with a plan in **both** arms: `extra_checks.check` (main study, D2) reports at least one defect |
| S3 | plan delivered | the arm delivers a plan (KREMLAS hits and converted solver results are geometrically valid by construction) |

## 6. Tests and decision rule

Difference = arm N − arm O in percentage points, paired by task (`analyse_a1.py`). Intervals: method 10 of Newcombe, R. G. (1998).
Improved confidence intervals for the difference between binomial proportions based on paired data. *Statistics in Medicine*
17(22), 2635–2650 (Wilson score limits of the two marginal proportions combined with the phi correlation, with the continuity
correction of phi as in the original). Checked in `test_a1.py` against two worked examples: StatsDirect, paired proportions
(https://statsdirect.co.uk/help/proportions/paired.htm; 0.056156 to 0.329207), and the vignette "paired contrasts" of the R package
ratesci (https://cran.r-project.org/web/packages/ratesci/vignettes/paired_contrasts.html; MOVER-NW, equal to method 10: −0.5069 to
−0.0256). Exact McNemar test: two-sided binomial test of the discordant pairs (twice the smaller tail, at most 1).

| ID | Test | Rule |
|---|---|---|
| T1 | P1 | exact McNemar, two-sided, α = 0.05; difference with 95 % interval. **Confirmed** if p < 0.05 and the difference is positive. |
| T2 | S1, non-inferiority | **holds** if the lower limit of the two-sided 90 % interval (one-sided 95 %) of N − O lies above −5 points |
| T3 | S2 | exact McNemar, two-sided, only tasks with a plan in both arms (own denominator); fewer defects favour N |
| T4 | S3 | exact McNemar, two-sided; more delivered plans favour N |

- **Overall reading**, three states, worded exactly:
  - T1 confirmed and T2 holds: "more plans pass rules n, and a loss of more than five points on the earlier check is excluded";
  - T1 confirmed, T2 does not hold: "more plans pass rules n; non-inferiority within five points on the earlier check was not
    established" (this is not evidence of a loss);
  - T1 not confirmed: "an advantage on rules n is not established" (with interval), never "no difference".
- **Margin.** The 5 points are the margin of the main study (`PREREG.md` section 5), there fixed as a judgement before outcomes:
  a loss of this size is small for deciding whether to try the generator first. Passing T2 excludes losses above 5 points at the
  registered confidence; it does not show that the earlier outcome never gets worse.
- **Multiple testing.** T1 is the single primary test; T2 is a guard decided by its interval; the overall reading needs both.
  T3 and T4 are secondary: Holm adjustment over the two, a secondary result counts as established if the Holm-adjusted p < 0.05;
  its direction is read as in the table. All 95 % intervals are pointwise, not simultaneous.
- **Empty subset.** If no task has a plan in both arms, T3 is reported as "not estimable" with no interval; it keeps its place in
  the Holm family with p = 1, so T4 is still adjusted over two tests.

## 7. Counter-checks and descriptive results (not tests)

1. **Arm O against step 2:** on the tasks of the sample, agreement between S1 of arm O and the task's level-2A verdict in step 2
   (`reconstruct.evidence("sammlung")`). The driver is a port and the checks differ in detail (web-tool check vs. the study's
   checker), so a gap is reported, not corrected. This counter-check is descriptive and only partly authenticated: the manifest
   binds `reconstruct.py`, not the step-2 evidence files and helper modules it reads from Planungsgrundlagen (`b3.py`, run
   folders); its result never enters T1–T4.
2. **Descriptive**, per arm: defects by kind (narrow space, narrow hall, misplaced balcony, missing façade, entrance, unreachable,
   unfurnished, bathroom) and by number of rooms; which chain and stage delivered the plan; how often chain 2 ran (all tasks);
   median run time (missing times counted, not set to zero); search overruns; solver crashes; incomplete furnisher answers; results
   by order of arms.
3. The four-cell table of P1 (both pass, only O, only N, neither) and of S1.

## 8. Power

Deposited code: `power_a1.py` (seed 18122026, 2,000 simulations per cell; Monte Carlo standard error at most 1.1 points), basis
`power_basis.json` from the corridor test (`power_basis.cjs`).

**Part A, T1 alone, synthetic.** Exact McNemar, α = 0.05; per task "only N passes" with probability (d + p_d)/2, "only O" with
(p_d − d)/2, where d is the true difference and p_d the share of discordant tasks:

| n | share discordant | 5 points | 7.5 points | 10 points |
|---|---|---|---|---|
| 200 | 0.20 | 0.29 | 0.61 | 0.88 |
| 200 | 0.30 | 0.21 | 0.46 | 0.70 |
| 300 | 0.20 | 0.42 | 0.80 | 0.97 |
| 300 | 0.30 | 0.31 | 0.62 | 0.89 |
| 400 | 0.20 | 0.58 | 0.92 | 0.99 |
| 400 | 0.30 | 0.41 | 0.76 | 0.96 |
| 450 | 0.20 | **0.63** | **0.95** | **1.00** |
| 450 | 0.30 | **0.47** | **0.81** | **0.97** |
| 500 | 0.20 | 0.67 | 0.95 | 1.00 |
| 500 | 0.30 | 0.50 | 0.85 | 0.99 |

**Part B, joint decision.** 450 tasks drawn with replacement from the 200 corridor-test tasks (joint outcomes P1 and S1 of both
variants, with the furnishing contract of section 5). The effect on P1 is diluted by turning a random share of "only N passes" into
"neither passes"; S1 is kept as observed (+1.5 points) or lowered by turning a random share of tasks where N passes S1 but fails P1
into failures. Passing P1 implies passing S1 in every basis task; the simulation keeps this nesting.

| Scenario (n = 450) | difference P1 | difference S1 | power T1 | power T2 | power T1 and T2 |
|---|---|---|---|---|---|
| P1 as in the corridor test | +10.5 | +1.5 | 1.00 | 0.89 | **0.89** |
| P1 diluted to 7.5 points | +7.5 | +1.5 | 0.94 | 0.90 | **0.86** |
| P1 diluted to 5 points | +5.0 | +1.5 | 0.67 | 0.90 | **0.64** |
| P1 diluted to 7.5 points, S1 at +0 points | +7.5 | +0.0 | 0.94 | 0.73 | **0.70** |
| P1 diluted to 7.5 points, S1 at -2 points | +7.5 | -2.0 | 0.93 | 0.39 | **0.38** |
| P1 diluted to 7.5 points, S1 at -4 points | +7.5 | -4.0 | 0.92 | 0.12 | **0.12** |
| P1 diluted to 7.5 points, S1 at -5 points | +7.5 | -5.0 | 0.95 | 0.05 | **0.05** |

Basis: 200 tasks; P1 only N 34, only O 13; S1 passed: old 86, rules n 89 (`power_basis.json`, same counts as the corridor test).

Reading: with 450 tasks, T1 is reached almost always if the corridor effect holds, in about 94 % of runs at 7.5 points and two
thirds at 5 points; an advantage of 5 points would often remain "not established". The guard T2 is the weak part: it holds in about
90 % of runs if the earlier check improves slightly as in the basis, in about 73 % if it does not change, in 39 % at −2 points, in
about one of ten at −4 points and in about 5 % at −5 points (the registered error rate at the margin). The chance of establishing
non-inferiority therefore falls quickly once the earlier check loses ground, although success remains possible with small losses; a
failed T2 is worded "not established", never "a loss". The frame does not allow more tasks (450 sites, all used). Caveat: the corridor test
compared the solver chain from a common evolutionary start, not two full pipelines; whether its effect and discordance carry over
is an assumption. The lead author first chose n = 400 (D4), then, after these figures, all 450 eligible sites.

## 9. Presentation

- Four-cell table of P1 with denominator, difference and interval; S1 as a difference plot with the −5 point margin, separating
  "non-inferiority established" from "not established"; T3 in its own panel labelled "only tasks where both arms delivered a plan",
  lower is better; T4; delivery and failure counts; run times including overruns.
- **Plan examples:** from the sorted ids, `random.Random(18122026)` draws two tasks where only N passes ("gain examples") and one
  where only O passes ("loss example"); if a pool has fewer tasks, all of them are shown and the text says so. Each pair is
  annotated with the rule that failed. These illustrate, they are not typical.
- In the article: a section "Addendum: rules n", marked as registered after the main analysis, with the exposure of section 2 next
  to the main result.

## 10. Data, code and timeline

- `analysis/addendum_rules_n/`: `stichprobe.cjs`, `lauf.cjs`, `entscheidung.cjs`, `cpsat.py`, `Dockerfile`, `start.sh`,
  `analyse_a1.py`, `power_basis.cjs`, `power_a1.py`, `einfrieren.py`; tests `test_a1.py` (17), `test_entscheidung.cjs` (9),
  `test_herkunft.cjs` (4), `test_moebel.cjs` (2) with `fixture_moebel_anfrage.json` (one reference request).
- `analyse_a1.py` stops unless: PREREG_A1.md matches `PREREG_A1.sha256`; every file in the manifest (section 11) matches its
  checksum, including the analysis's own dependencies (`populations.json`, `extra_checks.py` with `audit_sample.py`,
  `reconstruct.py`); input and sample list the same tasks with the same order of arms; the result folder holds exactly one record
  per task and arm of the sample, no other; every record carries its own id and arm and the provenance of the manifest (input,
  driver, decision module, solver, KREMLAS modules, Node and OR-Tools versions, KREMLAS commit). In the official run the paths of
  sample and input are fixed; other paths are accepted only in probe mode (reference tasks).
- Run data stay in the home folder of the lab-server account during the run, then are copied into the project; container and
  image are removed afterwards.
- Expected: run about 3.5–5.5 h for 450 tasks (the final driver test took 9.5 min for 12 tasks with 12 processes; median per task 20 s in arm O and
  258 s in arm N), analysis 0.5 h. The analysis runs once, after the last task.

## 11. Manifest (filled in at the freeze)

```manifest
sample_sha256 7292f871b4f5f318dc239464ccf247bc1342ec1dceeb7c1819d490b8e381384c
eingabe_sha256 09ee907d5d8df4a599a6c44dc4056e59e69935232b1f0e0d7b80fcb5b8f979b0
stichprobe_sha256 3dfee8a1052ed0780943bb9cd97d67b9ca8cbfa33969761e14ec9de5cc87d230
exposure_sha256 0ebd4c6e9ed051b470d9e09f52b0972067c2bf534f147cf42055c844f967922f
lauf_sha256 a3c6696c63afdd1132a5e0aab242e5dde4f9baee39cbd5288196b5654fcb44ec
entscheidung_sha256 20dc7f1e211fb7b72d13e9fe545a57b9daec5cd197deda5cbdf4743b9074106e
cpsat_sha256 34488de3396a3c824bd6dcb4e822fa1a64fe9400663ab2a971184c4d33a2451f
analyse_sha256 480a0cd8aedcd5667e6aa8bee785a51d029eee67dd1ed9f0c2ea2862962da77e
startliste_sha256 051e548afa45c749ddcb787f850c509ad64d1eadb39774341cae4adab7a31154
populations_sha256 8201c721e5a3de26744cd4119fa337da13869c2f3969972d13bd08c85014592c
extra_checks_sha256 9e0471d624d66bd6c953db1bd52e62f7c1d40af744d28b3ce3336b50e99ab6cf
audit_sample_sha256 c72af51f7b16006d864b1fcc2ca210705b8a38207af0eea507c716064dfd4c79
reconstruct_sha256 498b708e0f27e94d7afa7aef918380ba797e44bd087842ebe5a0581e5fe014d1
module_sha256 5634d46ce2a82dc9c9964c0e8d20b718c9dd7a572d21562825462df760b5bb77
node v22.24.0
ortools 9.15.6755
kremlas_commit f0b7cdc05b10e7d2e1f7824b74cecd70ca88d997
image_id sha256:205bd2697a20bc1f73ff0250bf7482b682e019a15a194e0e77b7d9537b9cf697
```

`module_sha256`, `node` and `ortools` are taken from `node lauf.cjs … --herkunft` inside the container on the lab server at the
freeze; `module_sha256` is the SHA-256 of the sorted lines "relative path SHA-256" of the KREMLAS modules loaded (`kremlas/modell.js`,
`bewohnbar.js`, `moebel.js`, `simulationen/_gemeinsam/zufall.js`, as in KREMLAS commit f0b7cdc with LF line endings); the same files
are listed in `a1_haupt.sha256`, whose checksum is `startliste_sha256`. `image_id` selects the container at launch; the analysis
enforces the versions inside it through `node` and `ortools`.

## Appendix A. Operational definitions of rules n (from `kremlas/bewohnbar.js`)

- **Minimum width** of a space (`breitenN`): the rule width (habitable rooms 2.0 m, kitchens 1.5 m, hall, WC and ancillary rooms
  1.0 m), capped at the clear width of the space in the original (shorter side of its widest rectangle minus the wall thickness);
  for rooms made of several parts, per part. The check measures the room outline with minimum width plus one wall thickness, which
  corresponds to the clear width between wall faces.
- **Narrow space** (`breitenPruefen`): on a 5 cm grid, the area of the space that an axis-parallel square of side (minimum width +
  wall) cannot reach (morphological opening); of that, only arms at least 0.3 m deep count. A space is narrow if this area is at
  least 0.5 m² larger than in the original. Multipart rooms are measured with the width of their main part.
- **Balcony on the façade** (`aussenlagePruefen`): every outdoor space touches the façade segments (exterior-wall edges of the task)
  along at least 80 % of the long side of its bounding rectangle.
- In arm N these rules act in search and solver as parameters (`aussenlage`, `schmal`); the outcome P1 checks them on the final plan.

## Decisions of the lead author (18 December 2026)

| No. | Question | Decision |
|---|---|---|
| D1 | whole pipeline or solver chain only | whole pipeline (section 4) |
| D2 | independence of tasks | one task per building (first answer), then one task per **site** (after the review, B5); sites of all tasks used before are removed (review 2, R6) |
| D3 | publish the frozen addendum like the main pre-registration (entwurfsforschung.de, `vorab/`, Internet Archive) | yes |
| D4 | sample size | first 400; after the power figures of section 8, all 450 eligible sites (approval to freeze, 18 December 2026) |
| – | use of the lab server | only so that it stays usable as a web server; up to 12 of 24 threads (section 4) |

## Changes after the review (Codex, `review_prereg/review_1.md`)

| Finding | Decision | What changed |
|---|---|---|
| B1 arm O not a proven reproduction of chain j | adopted | late hits kept for the choice and as solver input (`entscheidung.cjs`, 9 tests); port named in section 4; counter-check 7.1 |
| B2 fresh is not untouched | adopted | section 2 rewritten; ledger `exposure_haupt.json`; sites of individually seen tasks removed |
| B3 non-inferiority reading | adopted | three exact readings, section 6 |
| B4 guards do not bind evidence | adopted | manifest block, roster, id/arm and provenance checks in `analyse_a1.py`; tests in `test_a1.py` |
| B5 independence and estimand | adopted | one task per site; site-weighted estimand, finite frame, section 3 |
| I1 T3 denominator, empty set | adopted | own denominator; "not estimable" without interval |
| I2 power not reproducible, joint decision | adopted | `power_a1.py`, `power_basis.cjs`, part B with joint power, Monte Carlo error |
| I3 schmal retry in the conversion | adopted | documented in section 4 |
| I4 failure accounting | adopted | stage vs. terminal failure; solver crashes counted; `start.sh` checks every worker |
| I5 timing fairness | adopted | balanced order; times, CPU and load logged; wording "scheduling policy"; polling and 7 s reserve described |
| I6 earlier check is a port | partly | furnisher completeness checked and incomplete answers counted as not passed; full measurement equivalence with the study's checker is not established and is stated (7.1) |
| I7 "no original plan is used" | adopted | section 5 wording; appendix A |
| I8 secondary decisions | adopted | Holm threshold, directions, pointwise intervals, section 6 |
| I9 numerical validation | adopted | phi continuity correction added; fixtures from two published examples |
| M1 descriptive output | adopted | chain 2 over all tasks, conventional median, missing times, strata with defects |
| M2 one-sided figure selection | adopted | two gain and one loss example, small pools, section 9 |
| M3 environment and sampler audit | adopted | image digest in the manifest; sampler asserts; ledger |

## Changes after the second review (Codex, `review_prereg/review_2.md`)

| Finding | Decision | What changed |
|---|---|---|
| R1 official analysis accepts other sample/input files | adopted | `paths()` refuses `--sample`/`--input` without `--probe`; input and sample must list the same tasks and order; official-mode tests in `test_a1.py` |
| R2 provenance does not establish the executed software | adopted | records carry a checksum of the KREMLAS modules actually loaded, Node and OR-Tools versions; `start.sh` checks all run files against `a1_haupt.sha256` before any worker; the analysis's own dependencies are in the manifest; tests for a changed dependency and a different module checksum |
| R3 claim exceeds the comparison | adopted | question, arms and outcomes now speak of the web-tool port of chain j and of the web check (sections 1, 4, 5) |
| R4 furnishing completeness only by count | adopted | room names of answer and request must agree in order; request and answer stored per record (`lauf.cjs`, `power_basis.cjs`) |
| R5 power narrowly conditional | adopted | basis recomputed with the furnishing contract and its checksum; T2 sensitivity with S1 at 0, −2, −4 and −5 points; n = 400 to be confirmed at the freeze |
| R6 sampling exclusions not fail-closed | adopted, extended | sites of seen tasks without metadata read from the flat files, otherwise stop; building uniqueness asserted; sites of all development tasks removed as well (744 → 450 sites) |
| R7 empty T3 drops the Holm family | adopted | p = 1 in the family (section 6, `analyse_a1.py`, test) |
| R8 reporting and citations | partly | strata with all defect kinds; full Newcombe reference and fixture URLs; the schmal retry cannot be logged without changing the web tool, its consequence is logged (section 4) |
| B1, I2, I3, I6, I9, M1, M3 (partly in review 2) | see R2–R8 | covered by the rows above |

## Changes after the third review (Codex, `review_prereg/review_3.md`)

| Finding | Decision | What changed |
|---|---|---|
| F1 pre-run check not linked to the registration | adopted | `start.sh` checks PREREG_A1.md against the published checksum and the launch list against `startliste_sha256`; every worker compares its provenance with the manifest before its first task (`lauf.cjs`, 4 tests in `test_herkunft.cjs`); launch by image id |
| F2 same-named furnishing answers | adopted | the answer is position-aligned by construction (mapping over the request); `test_moebel.cjs` swaps two bathrooms of different size and the answers swap with them; evidence stores name and area per requested room |
| F3 missing site ids | adopted | empty or missing site id stops the sampler; ids compared as strings; the trial draw is unchanged |
| F4 simulation can break P1 ⊂ S1 | adopted | S1 lowered only where N fails P1; nesting asserted; scenarios recomputed (section 8) |
| F5 counter-check dependencies | adopted as limitation | 7.1 states that only `reconstruct.py` is bound, not the step-2 evidence it reads; it never enters T1–T4 |
| F6 three overstatements | adopted | question names the exclusion criterion; narrow space is not an indicator of the retry; T2 reading reworded (sections 1, 4, 8) |
| R5 / D4 confirmation of the sample size | decided | the lead author chose all 450 eligible sites and approved the freeze |
