# Pre-registration addendum A2: rules n2, the revised version of rules n

Status: **frozen 2026-12-19** with the approval of the lead author. Binding language: English.
Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · CC BY 4.0

**In one sentence:** On new tasks, does the revised version of KREMLAS (rules n2, with the earlier rules as a last resort when rules n2 give no plan) deliver
more plans that pass an automated usability check than the version with the earlier rules, without the loss of plans that rules n caused in addendum A1?

## 1. Purpose and commitment

Addendum A1 (frozen and run on 18 December 2026, 450 tasks) had two results. With the stricter usability rules n, more plans passed
the check with rules n (+19.1 points, T1 confirmed). But fewer plans passed the earlier check (−15.1 points; the registered limit of
−5 was not met), and fewer plans were delivered at all (−11.1 points). An exploratory decomposition traced the losses to the tool,
not to the rules: the search overran its time budget, the conversion rejected solver layouts, and the furnisher left rooms empty.

The lead author then asked for an improved version and a comparison test. **Rules n2** are an attempt to
remove these failures, and they add two rules of thumb of the lead author (19 December 2026): a balcony is at least 1.0 m deep, and a
shaft is at most about 1 m² (appendix A). The driver test of this addendum (132 reference tasks, section 8) showed that rules n2 alone still lost
plans: in 9 tasks this version found none, in 8 of them because the solver found no layout that meets the widths and all other conditions. Before the freeze, the lead author therefore
added a **last resort**: if rules n2 give no plan, the tool runs once more with the earlier rules (section 4). The addendum asks:

> **Q:** On Swiss tasks that were used neither in A1 nor in developing the pipeline, rules n2 or the furnishing (section 3), does the web-tool
> port of chain j deliver more plans that pass the check with rules n2 when it runs with rules n2 and the last resort than when it runs with the earlier rules alone;
> and can a loss of more than five percentage points be excluded both for the check with the earlier rules and for the number of
> delivered plans?

We commit to running exactly the tests in section 6 once, reporting every one of them, and listing every departure in
`DEVIATIONS.md`. The result describes an automated check of three versions of one tool. It says nothing direct about housing quality,
building regulations, human judgement of usability, or other generators.

## 2. What was known before (exposure)

| Source | Tasks | What was seen |
|---|---|---|
| Main study, step 2 | all fresh Swiss tasks, including the frame of A2 | earlier pipeline: pass rates and defect counts (aggregate) |
| Addendum A1 (18 Dec) | 450 tasks, one per site | arms O and N: all registered results and an exploratory decomposition, which **motivated rules n2**. No A1 task is in A2 |
| Rules n2 (18–19 Dec) | 68 reference tasks for tuning and comparison (two sets of 48, 28 in both); 200 for tests of the solver | individual plans and aggregate outcomes |
| Furnishing (19 Dec) | generated plans of 160 reference tasks; the real plans of 518 reference tasks (development) and of two further sets of 500 flats (checks; the first was also used for tuning) | plans, furniture, shares of completely furnished storeys; the lead author reviewed 58 plans |
| Driver test for A2 (19 Dec) | 132 reference tasks. Three of them had been run briefly before: sd029ffb0fe7 (timing of the search) and sd0ffebff9a5 and sd112cb7ec47 (short searches for the shaft rule, 20 seconds each). The real plans of all 132 were among the 518 above, and the lead author had reviewed ten of them | all three arms; **led to the last resort of N2** (section 4); basis of the power figures (section 8) |

All reference tasks come from one pool of 518 tasks (development part of round B1), outside the frame of A2. `exposure_n2.json` lists the 1,518 tasks by
purpose, with source files and checksums. `quellen.py` stops if a task in the development folders is missing from it, or if KREMLAS ran on a task that is in no
"run" category.

**How new are the tasks of A2?** Each task is new: it was never run with rules n or n2, never looked at and never used for tuning. Its surroundings are not always new:
171 of the 477 tasks lie in the same building as a task of A1, and 254 on the same site; 223 lie on a site where another building was used in development or shown, 133 of
them on a site with flats used for rules n2 or the furnishing. A2 is therefore a test on new tasks, not on a wholly untouched set of sites. Section 7 reports these
groups separately.

From A1 we expect that arm O delivers more plans than arm N, and that arm N passes stricter rules more often than arm O. The open question is whether N2 loses
plans that pass the earlier check (T2). T3 is hardly open any more: with the last resort (section 4), N2 can deliver fewer plans than O only through failures or timing.
Whether rules n2 by themselves deliver fewer plans is shown by sensitivity 3. T1 is likely to succeed, because arm O does not aim at rules n or n2; we therefore read T1 only
together with T2 and sensitivity 3.

## 3. Cases, sampling and estimand

- **Frame:** `fresh_unseen_building` of the main study (2,701 Swiss tasks). Removed, in this order: the 450 tasks of A1; 184 tasks in a building
  with any task used before (ledger of A1 `exposure_haupt.json`, and `exposure_n2.json` with all tasks of rules n2 and the furnishing);
  490 tasks in the 576 buildings that another working paper keeps as its unopened test set (`wp-floorplan-conjectures`); 12
  near-duplicates by area profile, i.e. tasks on the same site as a used or A1 task with the same number of spaces and equal areas (within 3 % or
  0.3 m²). This compares areas, not geometry, so repeated layouts with other areas can remain. 461 used flats have no programme to compare with
  (several storeys or no right angles); none lies on a site of the sample. **1,565 tasks on 477 sites
  remain.**
- **Draw** (`stichprobe.cjs haupt`, seed 19122026): every eligible site, one task per site at random: **n = 477** (D2, D3). The sampler stops if
  a site or building is missing or a used task or building enters the sample.
- **Two groups of sites**, reported separately (section 7): *A*, 254 sites with an A1 task; *B*, 223 sites
  that A1 excluded because another building on the site was used in development or shown.
- **Order of arms:** the six possible orders, balanced and assigned at random.
- **What we estimate:** by how many percentage points the pass rate of N2 differs from that of O on the same tasks, if every eligible site counts once. We treat the pairs as independent; remaining
  dependence (same architect or competition) is not modelled and is named as a limitation. Inference to comparable Swiss flats is by analogy.

## 4. The three arms (paired, same task, same machine)

| | Arm O (earlier rules) | Arm N (rules n as shipped) | Arm N2 (rules n2, then last resort) |
|---|---|---|---|
| KREMLAS version for search and conversion | f0b7cdc, as in A1 | f0b7cdc, as in A1 | n2 (commit in section 11) |
| Programmes, chain 1 / 2 | g / h | n / nh | n2 / n2h |
| Solver script | `cpsat.py` of A1 | `cpsat.py` of A1 | `cpsat_n2.py` |
| Search deadline | checked every 25 generations, can be overrun | as O | also checked inside a step; width calculations are stored and reused |
| Solver without façade condition | no position of balconies | no position of balconies | knows the position of balconies |
| Fixed shafts | may grow into left-over space | as O | keep their size |
| Outdoor rooms | no minimum depth | no minimum depth | target clear depth 1.0 m, or as in the original if narrower |
| Rules of the check inside the pipeline | b3c | n | n2 |
| Last resort if both chains give no plan | none | none | the complete pipeline of arm O, once |
| **Furnishing inside the pipeline and at the end** | **the same in all arms** | **the same** | **the same** |

The rows on N2 describe its own chains 1 and 2; the last resort works like arm O.

- The stages, budgets, acceptance rules and the choice between the chains are those of A1, section 4 (`entscheidung.cjs` unchanged).
- **Last resort of N2.** It runs only if chains 1 and 2 of N2 give no plan. It is the pipeline of arm O with the same versions, rules, seed and budgets, so it gives
  the result of arm O unless a time limit falls differently. The plan is judged like every other plan; in the driver test, 6 of the 9 plans of arm O in these tasks failed the check with rules n2. **Consequence:** N2 can hardly deliver fewer plans
  than O, so T3 holds almost by construction and tells us only that the last resort works. T2 stays open, because N2 can still choose a plan of its own that fails the earlier
  check where O passes. But in the tasks with the last resort, N2 and O nearly always have the same result in S1, so these tasks cannot count as a loss; before the change they were 9 of
  the 14 tasks in which only O passed S1. A crash of the solver ends only its stage, so the last resort can still start. An exception or a twice stopped worker in N2, also during
  the last resort, counts as "no plan"; a restarted arm begins again with chain 1.
- **Same furnishing.** All arms use the corrected furnisher with the standard of real flats (Furnisher commit 1e288db, options `doorSwingArc`,
  `denseSearch`, `compactStandard` and `keepWays`, together called `realFlats`; appendix B). A1 used a furnisher that placed only 44 to 50 % of real Swiss storeys completely and could overlook a door. Arms O and N are
  therefore *not* the arms of A1: they choose between hits and chains with the new furnishing. The comparison is one of three versions as a
  whole (rules, search, solver call and conversion) under the same furnishing; it does not isolate single changes.
- **Machine:** lab server infau-research, one temporary container, 12 of 24 threads, 12 GB memory, low CPU weight, `nice 19`, 12 workers; each
  worker runs the three arms of a task one after the other. `start.sh` and every worker check the checksums of section 11 before the first task.
  The container is started from the image id of section 11; the programs check the Node and OR-Tools versions, not the image id itself.
- **Failures** as in A1: a stage failure ends the stage; an exception gives "no plan" and is listed. If a worker stops during an arm (crash, memory, restart of the
  machine), this arm is started once more; if it stops a second time, the arm counts as "no plan" and is listed as a failure. The analysis lists every restarted arm.
  Finished arms are never repeated.
- **Time:** all chains have the same time limits; the last resort gives N2 additional time in the tasks where it runs. Arms O and N can exceed them, so they may compute longer. We compare what each version delivers under these limits, not
  what it would deliver with equal computing time. Time limits also make the results depend on the load of the machine, most of all in arm N, whose searches are the slowest; in a repeated reference task on a loaded
  workstation, arm N found no plan where it had found one before. All arms of a task run in the same worker, and the analysis reports load and order of arms.

## 5. Outcomes (unit: task; every task counts, also without a plan)

One judge for all arms (`pruefung.cjs`), from the n2 version of `bewohnbar.js` and `moebel.js`:

| ID | Outcome | Definition |
|---|---|---|
| P1 | **passes the check with rules n2** (primary) | a plan exists, the furnisher's answer is complete, and there is no defect: façade, entrance, reachability, balcony on the façade, widths including outdoor rooms, shaft size (operational rules in appendix A), all rooms the furnisher is asked about furnished (living, dining and sleeping rooms, kitchens, bathrooms, WCs; not halls, storage rooms or bedrooms below 6 m²), bathroom |
| S1 | passes the check with the earlier rules | the same without the rules on balcony, widths, outdoor depth and shaft; same furnishing |
| D | plan delivered | the arm delivers a plan |

The task comes from the original flat: room programme, outline, exterior walls, and the limits "never stricter than the original" for widths,
outdoor depth and shafts. No similarity to the original enters selection or outcome.

## 6. Tests and decision rule

Differences are N2 minus the other arm in percentage points, paired by task. Methods as in A1 (exact two-sided McNemar test; intervals after
Newcombe 1998, method 10), same code.

| ID | Test | Rule |
|---|---|---|
| T1 | P1, N2 vs. O | **confirmed** if p < 0.05 and the difference is positive |
| T2 | S1, N2 vs. O, non-inferiority | **holds** if the lower limit of the two-sided 90 % interval lies above −5 points |
| T3 | D, N2 vs. O, non-inferiority | **holds** by the same rule |
| T4, T5, T6 | P1, S1 and D, N2 vs. N | two-sided McNemar, Holm adjustment over the three |

- **Reading**, worded exactly by `reading()` in `analyse_a2.py`, four sentences:
  - T1: "more plans pass the n2 check with rules n2 and the last resort than with the earlier rules alone", or "an advantage of rules n2 with the last resort over the
    earlier rules on the n2 check is not established". If p < 0.05 and the difference is negative, "the data show a loss" is added;
  - T2 and T3, each: "a loss of more than five points is excluded", or "non-inferiority within five points was not established". If the whole 95 % interval lies
    below zero, "the data show a loss" is added, also when the guard holds (then "smaller than five points (one-sided 95 % confidence)");
    If T3 holds, "as expected by construction (N2 uses the earlier rules when rules n2 give no plan)" is added;
  - "all three conditions are met" or "not all three conditions are met".
- Directly after these four sentences, a fifth gives the differences N2 − O in P1, S1 and D without the last resort, with 95 % intervals (sensitivity 3,
  `reading_without_fallback()`). Claims about rules n2 by themselves rest on this sentence, not on T1 to T3.
- Five points mean five tasks more or fewer in every 100.
- **What is protected:** the combined claim "T1, T2 and T3 all succeed" needs all three tests and therefore no adjustment. The three statements by themselves are
  each tested at their own level, not jointly. T4 to T6 show whether the revised version as a whole does better than rules n. Arm N has no last resort, so part of T5 and T6 comes from the last resort
  and not from the repair of rules n; sensitivity 3 gives N2 vs. N without it. Holm covers these three; they do not change the reading. All
  intervals are pointwise.
- **Margin:** 5 points as in the main study and A1, fixed before outcomes as a judgement.

## 7. Sensitivity and descriptive results (not tests)

1. **Without the two newest rules:** P1 with rules n instead of n2 (no shaft rule, no 1.0 m balcony), N2 including the last resort vs. O. Arm O was never told the two
   newest rules; this shows how much of T1 depends on them.
2. **Judged exactly as in A1:** the same final plans checked with A1's version of check and furnisher, with rules n and with the earlier
   rules, N2 (including the last resort) vs. O and N2 vs. N. This check looks only at the final plans. It cannot show which plans the tool would have chosen with the old furnishing. A technical failure of this extra check is listed and leaves the outcomes untouched.
3. **Without the last resort:** P1, S1 and D, N2 vs. O and N2 vs. N, counting every task in which the last resort ran as "no plan" for N2. This shows what rules n2 achieve
   by themselves; the report states it next to T1 to T3.
4. By site group A/B, inside and outside buildings of A1, on sites with and without material used for rules n2 or the furnishing, with and without a shaft, by number
   of rooms, by order of arms (counts and differences N2 − O).
5. Per arm (for N2, searches, solver calls, overruns and defects of the last resort are counted separately): how often the last resort ran and gave a plan, defects by kind, source of the plan, how often chain 2 ran, rejected solver layouts, searches over budget and the size of
   the overrun, quartiles of elapsed time, CPU time of the driver and server load (CPU time of the solver is not recorded), failures.

Sensitivities carry intervals but no p-values.

## 8. Power

Basis: 132 reference tasks with all three arms, 77 of them on the lab server with 12 workers (Node 22.24.0) and 55 on the lead author's workstation
with 10 processes (Node 24.21.0); the three arms of a task always ran on one machine (`power_basis.json`). After this test, the driver received the rule on restarted arms, stricter checks before the start and the last resort of N2.

What the test showed (tasks of 132): check with rules n2 passed by 43 (O), 67 (N) and 89 (N2); check with the earlier rules by 125, 107 and 118; plans delivered 127, 114
and 123. Against O, N2 lost 5.3 points in S1 and 3.0 points in D. The chance to show T2 was then only 3.5 % and T3 37 %. **This is why the last resort was added.** For the
figures below, N2 takes the recorded result of arm O in the 9 tasks where it had found no plan. The differences then are +37.1 (P1), +1.5 (S1) and +3.8 points (D).
Because the change was made after seeing these tasks, the figures may be too favourable.
We then ran the final driver once on these 9 tasks on the lab server: the last resort ran in 8 and gave a plan in all 8; S1 and D equalled those of arm O in all 8, P1 in 7 (in
sd55531a369e the plan of N2 passed and that of O did not). In the ninth, sde50f331798, rules n2 found a plan of their own this time. `power_a2.py` draws tasks from this basis with replacement (seed
19122026, 2,000 simulations per cell); every simulated task keeps its joint outcomes (P1 implies S1, S1 implies a plan). To see how sensitive the test is, we repeat the
simulation and let N2 fail in some randomly chosen tasks, until its true loss reaches a set value. At a true loss of 5 points, the figure is the error rate of the test. The
simulation error (at most 1.1 points) does not cover whether reference tasks behave like the tasks of A2.

| True difference N2 − O (n = 477) | T1 | T2 | T3 | all three |
|---|---|---|---|---|
| as in the driver test (run without the last resort) | 100 % | 3.5 % | 37 % | 3.5 % |
| as in the driver test, last resort filled in from arm O (calculated, not run) | 100 % | 99.8 % | 100 % | 99.8 % |
| S1: 0 points | 100 % | 95.2 % | 100 % | 95.2 % |
| S1: −2 points | 100 % | 58 % | 100 % | 58 % |
| S1: −5 points (T2: error rate) | 100 % | 4.9 % | 100 % | 4.9 % |
| D: 0 points (S1 falls too) | 100 % | 54 % | 98.7 % | 54 % |
| D: −2 points | 100 % | 13 % | 69 % | 13 % |
| D: −5 points (T3: error rate) | 100 % | 0.5 % | 4.7 % | 0.4 % |

The test is therefore able to show T2 if N2 loses nothing or gains, but not reliably if the true loss is 2 points or more. "Not established" would then not mean that a loss of
more than five points exists. `power_a2.json` also has the row D: +2 points and n = 254.

## 9. Presentation

Table and difference plot of T1 to T3 with the −5 point limit and, beside them, the same differences without the last resort (sensitivity 3); T4 to T6 below, then
sensitivities 1 and 2. From the sorted ids,
`random.Random(19122026)` draws two tasks where only N2 passes and one where only O passes. In the article: a short section after the one on A1.

## 10. Data, code and timeline

Code and tests in `analysis/addendum_rules_n2/`; `test_pruefung.cjs` tests the real rules of version n2 if `KREMLAS` names its folder, otherwise only the
logic of the judge. The freeze script stops on open placeholders, undecided questions, wrong software versions or a sample other than that of section 3. `analyse_a2.py` stops unless the frozen file, every file of the manifest and the provenance
of every record match. Run data stay on the lab server during the run and are then copied into the project (`data/`, Git LFS). Expected run time:
about 6.5 hours with 12 workers. The analysis runs once, after the last task.

## 11. Manifest (filled in at the freeze)

```manifest
sample_sha256 c5a01dedd9d47d235069eee3ac31616eebcd7c741942541159cb0bcbd129edb8
eingabe_sha256 dd134a51f395b6e03725c7a9dae23c0b48cb5b36dd31b08e4239784fc94d0147
stichprobe_sha256 2741b9e3a6b83ba51475b838e86a242b9b0df8b880d1a035265297645f0f8042
exposure_sha256 995c1874af1d28e1f53449d57a71961a3250079cb209e790a2843620cdc628f0
lauf_sha256 a310a089ddafed24b007ed5cf82ffb91914c6e256989033f8aa7c1acda620c9a
entscheidung_sha256 20dc7f1e211fb7b72d13e9fe545a57b9daec5cd197deda5cbdf4743b9074106e
pruefung_sha256 24d1430041402aec013834a360ae3ba2c0b22f11868b5b375eb570033c9243f7
cpsat_sha256 34488de3396a3c824bd6dcb4e822fa1a64fe9400663ab2a971184c4d33a2451f
cpsat_n2_sha256 fce029dbbfd5f8f55a80b87dcad4db52efcad4f31cb15ad56279b969dd3e249a
analyse_sha256 8f153986de05da479840afac883dd71f5ca98d85261cba93d41625044ef08880
startliste_sha256 c286b88203badd4f07cddbc47e1fc5592b8e8bb6bf1fde46cf8026d5e3f9d2e0
quellen_sha256 cc19dc7e756edb9f6523b372dff90db510cea2f1f400902e573161eb6c0d9c6a
power_sha256 39f91139364550934aae1faba534bb3ce0aee1c588224b5a7bb88be382c0b85b
power_basis_sha256 87c1dfa35c347ad02d859571a6d6f50ca4d342bbb4507ac9b41310bb23dd8580
power_result_sha256 de816b285557f117ccea94b28bb81cc58c35193b498a8a989d882818620a851a
start_sha256 b1b22bf6028480d4284477640e4904f1f4bb0fcd12154ef51d3f25ea729a588c
einfrieren_sha256 1b579f6c6baf3533eea848d5bd1e946ae372eaec0f8641b111ae96d04a1b3c18
dockerfile_sha256 a0a67c6f739461acee8cdb55e708c255bd61be53c41e5a82929e7c7c59d92365
analyse_a1_sha256 480a0cd8aedcd5667e6aa8bee785a51d029eee67dd1ed9f0c2ea2862962da77e
a1_sample_sha256 7292f871b4f5f318dc239464ccf247bc1342ec1dceeb7c1819d490b8e381384c
a1_exposure_sha256 0ebd4c6e9ed051b470d9e09f52b0972067c2bf534f147cf42055c844f967922f
populations_sha256 8201c721e5a3de26744cd4119fa337da13869c2f3969972d13bd08c85014592c
module_sha256 46fe0aadb70c961e503941279c19ec3643ada22cf8a825983aac06939a97baad
node v22.24.0
ortools 9.15.6755
kremlas_alt_commit f0b7cdc05b10e7d2e1f7824b74cecd70ca88d997
kremlas_neu_commit 25d6201f7f5e41512110de1f5be7557b70026330
image_id sha256:3dbc9546a6c4667705766816acc90f81f24a61a1f247a1285c0b6fd43b0e3005
```

## Appendix A. Rules n2 (from `kremlas/bewohnbar.js` and `modell.js`)

- **Everything in rules n** (A1, appendix A): minimum widths by kind of space, balcony with its long side on the façade.
- **Outdoor rooms: target clear depth 1.0 m**, measured between wall faces, or the depth in the original if that is less. The search uses it as the minimum width. The
  check applies the area rule of rules n (A1, appendix A): the outline is measured with the target plus one wall thickness (0.12 m) on a 5 cm grid, and a room fails if at
  least 0.5 m² more of its area than in the original is narrower than that; arms less than 0.3 m deep do not count. With this tolerance a balcony with a clear depth of 0.92 m
  over its whole length still passes, one of 0.90 m fails, and a very small narrow area passes (`test_pruefung.cjs`). In 518 real storeys 92 % of 483 balconies and loggias
  are at least 1.0 m deep (short side of the smallest enclosing rectangle).
- **Shafts:** a fixed interior space other than a stair or a space "open to sky" may have at most 1.1 × the largest of 1.0 m², its area in the original plan and its area in
  the programme. In the same storeys 97 % of all 848 shafts are at most 1 m² (median 0.22 m²). The rule judges only the 97 shafts that are fixed spaces of a task; 36 of them
  are larger than 1 m² in the original plan (as rectangles), so the original sets their limit. One of these, with 11.3 m², is hardly a real shaft; the rule accepts it
  all the same. In A2, 61 of the 477 tasks have such a shaft. The earlier versions let fixed shafts grow into left-over space: in 278 development plans 40 of 43 shafts were
  larger than 1 m². In rules n2 they keep their size, and a narrow gap beside a shaft goes to the neighbouring room.
- **Search and solver:** deadline checked inside each step; position of balconies also in the solver run without façade condition; nearly axis-parallel
  façade edges count.

## Appendix B. Furnishing in all arms (Furnisher commit 1e288db)

Smaller but existing pieces as the last resort (compact sofa, module kitchen, hand basin, single bed up to 14 m² in the main bedroom), a search over
nearly all positions, doors may move within the shared wall of two rooms, and a free way of 0.6 m (bathroom 0.5 m, WC 0.45 m) between all doors,
open sides and pieces. The standard was set so that real flats pass: completely furnished are 97.1 % of 518 development storeys and 95.9 % of 555 storeys of a
separate check (before: 47.5 % and 49.4 %). **The check is lenient:** real flats shrunk to 80 % of their size still pass in 67.4 % of cases. "Furnished"
means that a lenient automated check found places for a minimum set of furniture; it is no mark of quality.

## Decisions of the lead author

| No. | Question | Decision |
|---|---|---|
| D1 | three arms or only N2 and O | three arms; N shows, together with sensitivity 3, whether the revision repaired rules n. **Decided 19 December 2026: yes** |
| D2 | leave out the 576 reserve buildings of the paper on floor plan conjectures | yes; 477 instead of 579 sites. **Decided 19 December 2026: yes** |
| D3 | also use the 223 sites that A1 excluded (group B) | yes, with separate reporting; without them n = 254. **Decided 19 December 2026: yes** |
| D4 | primary outcome with the two newest rules | yes, with sensitivity 1. **Decided 19 December 2026: yes** |
| D5 | publish the frozen addendum like A1 | yes. **Decided 19 December 2026: yes** |
| D6 | last resort of N2 after the driver test | yes, the pipeline of arm O if N2 finds no plan. **Decided 19 December 2026: yes** |

## Changes after the review (Codex, `review_prereg/review_1.md`)

| Finding | Decision | What changed |
|---|---|---|
| B1 exposure ledger | adopted | `quellen.py` builds unions with files and checksums and stops on missing tasks; the 518 were the pool, not all tuned; section 2 rewritten; driver test without any task run for n2 |
| B2 balcony rule is tolerant | adopted | operational rule in appendix A, boundary cases in `test_pruefung.cjs` |
| B3 evidence of a loss not coded | adopted | `reading()` states it for each guard; tests |
| B4 a failed sensitivity could change outcomes | adopted | separate record, outcomes stored first; test |
| I1 power sensitivity not joint | adopted | shifted scenarios keep the joint outcomes |
| I2 old judge cannot isolate furnishing | adopted | wording of sensitivity 2 |
| I3 surroundings not new | adopted | "How new are the tasks", further groups in section 7 |
| I4 twins by areas only | adopted | renamed, limits stated, missing programmes counted (none on a site of the sample) |
| I5 timing | adopted | estimand under the schedule; overrun, time, CPU and load reported |
| I6 furnishing evidence | adopted | request, answer, doors and switches stored per record |
| I7 shaft group | adopted | same predicate as the rule, tested; formula in appendix A |
| I8 identity of the A1 version | adopted | the freeze compares commit and module checksums with A1's launch list; power and exposure scripts in the manifest |
| M1–M3 wording | adopted | sections 1, 4, 6, 7, appendix B |

Second review (independent Claude agent in place of Codex, whose budget was used up; `review_prereg/review_2.md`; verdict: ready to freeze after named changes):

| Finding | Decision | What changed |
|---|---|---|
| B1 three tasks of the driver test had been run before | adopted | section 2; run categories and a stop in `quellen.py`; the 132 tasks were not redrawn |
| I1 no wording for a loss in T1 | adopted | `reading()`, section 6, test |
| I2 clear depth of balconies | adopted | section 4, appendix A, boundary cases with walls |
| I3 shafts of the statistic and of the rule differ | adopted | appendix A |
| I4 unfinished drafts could be frozen | adopted | `einfrieren.py` checks placeholders, decisions, versions, image id, module content and sample; test |
| I5 arm that stops its worker | adopted | one restart, then failure; driver and test |
| I6 machine of the driver test | adopted | section 8; `power_basis.json` lists the provenance; the arms of a task always share one machine |
| I7 decisions still "proposal" | adopted | the freeze needs all six decisions |
| M1–M6, five sentences | adopted | sections 2 to 7, `start.sh` (12 workers fixed, logs appended) |
| Codex, aborted second review: records without outcome | adopted | the analysis stops on a record without judged plan, "no plan" or failure; test |

After the driver test, the lead author decided D6 (last resort of N2). Third review (independent Claude agent, `review_prereg/review_3.md`; verdict: ready to freeze after named changes):

| Finding | Decision | What changed |
|---|---|---|
| B1 reading credits rules n2 with plans of the earlier rules | adopted | question, `reading()`, fifth sentence without the last resort, tests |
| I1 section 2 called T3 an open question | adopted | section 2 |
| I2 T4 to T6 do not isolate the repair of rules n | adopted | section 6, D1 |
| I3 one power row was calculated, not observed | adopted | section 8; the nine tasks were then run with the final driver |
| I4 counts mixed own chains and last resort | adopted | `describe()`, section 7 |
| M1–M8 rounding, missing power row, wording, timing | adopted | sections 4, 7, 8, 9 |
