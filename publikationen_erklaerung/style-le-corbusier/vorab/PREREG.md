# Pre-registration: do a rule chain and a language model reach withheld houses by Le Corbusier and Pierre Jeanneret (1922–1931)?

Reinhard König in collaboration with Claude (Anthropic) · frozen on 24 December 2026 · CC BY 4.0

## 1. Purpose and commitment

**What is tested.** Whether a generator that is frozen before the test produces at least one admissible design that lies
as close to a withheld house, in 26 prespecified key figures, as the nearest of the architects' 17 redrawn houses does.
The question is put in the same way to a procedural rule chain calibrated on those 17 houses and to a language model that
writes house geometry directly. This is *coverage of these targets under this representation and this budget of
designs*. It is not a statement about how good the designs of a generator are on average, about habitability, quality,
spatial organisation, or whether people would recognise the architects' hand.

**Commitment.** Exactly the three benchmarks of section 8 are computed and all three are reported, whatever they show.
There is no overall "success" across the three. Everything else is labelled "counter-check" (section 9) or "exploratory,
not pre-registered". No weighting, variant, threshold, seed, prompt or house is chosen after a distance to a withheld
house has been seen.

**Level of the statements.** The benchmarks are case benchmarks for seven selected houses. They are no test of
significance and say nothing about the oeuvre, about other architects, about all houses a generator produces or about
future versions of the language model. "Style" stands in the title's question only.

**What is compared.** B2 compares two complete workflows at the same number of submitted designs: a rule system with its
own repair loop, written with much effort, and direct generation by a language model that is asked by name for houses
"in the style of the purist houses of Le Corbusier". B3 compares two prompt packages. Neither isolates a cause. Both
generators come from the same model: the language model wrote the rules. How much the model knows of the 24 houses from
its training is unknown and may favour either side.

**Binding version.** This English text. Deviations after the freeze are kept in `analysis/DEVIATIONS.md`.

## 2. What was known before

**How measure and rule chain came about (21–23 December 2026).** One author built both on the same 17 houses; the rule
chain was calibrated against the measure in three rounds (houses reached on the calibration seeds: 7, then 15 of 17). One
rule of the measure, that a structural key figure which applies to only one of two houses counts as a full difference,
was introduced after an earlier counter-test with the masonry house had come out too close. The control C-M is therefore
not an independent check of the measure. The knowledge table was calibrated on version 1 of the reference table; version
2 corrected one house (Maison Guiette) to the reading rules, and the chain was not calibrated again.

**Seen on the corpus.** Every distance among the corpus houses. The rule chain on the calibration seeds 1 to 3 (14 or 15
of 17 corpus houses at a margin of at least 0, each house against the reference without itself). Twelve designs of the
language model written in one session on 22 December (all admissible; 1 of 17 corpus houses). The protocol audit
(`AUDIT.md`): turning or mirroring a house changes a distance by less than 0.02; two key figures depend on how detailed
the inner walls are drawn; two fresh redrawings of the same source lie 0.05 to 0.14 apart with the reading rules, against
0.180 between the two closest different houses. The controls on seeds 1 to 3 (`AUDIT.md`, section 11): C-M 0 of 17,
C-N 11, rule chain 14 or 15; per house the rule chain's nearest design is closer than that of C-N for 11 houses and
farther for 6 (median difference 0.019). Three pilot sessions of the language model (`AUDIT.md`, section 12): all
answers readable; 24 of 24 designs admissible at effort `high`, 11 of 12 at `medium`; the 24 designs reach 2 of 17
corpus houses. Two further sessions (24 designs, effort `low`) were run on 24 December on the computer that runs the
cohorts, only to test the runner there (`data/lm/pilot-h2`); their answers were stored and neither read nor measured.
All 72 designs of the language model made so far are excluded from the test.

**How the set of withheld houses came about.** 23 December: five houses were fixed (Jacquin, Goldenberg, Polignac,
Mongermon, Ternisien), before the corpus was complete and before the first calibration. Before that the list had changed
once: Maison Canneel was withheld first and moved into the corpus after an agent's report had named its house type;
Ternisien was added. 24 December: the set was changed to the houses whose plans are available without the library;
Polignac was removed (sketches only); every project of a list drawn up without looking at plans entered if two fresh
agents found its images complete. Result: seven houses.

**Text known about the seven houses to the author of the rules and of the measure** (notes of the inventory of 21–22
December from the Fondation's project pages and from web searches; German originals in the private project,
`bestandsaufnahme/roh/A1`, `A2`, `A4`, `A5`, `A7`; translated here in full):

- *Villa Jacquin, Bois-Colombes, 1929:* client Albert Jacquin, actor; commission of 28 June 1929; a house of the Citrohan
  type after *Vers une architecture*, p. 201; roof terrace; studio with a darkroom; small plot; about 30 drawings in the
  office; not built, probably for lack of money; five images; no dimensions. It is one of seven unbuilt designs modelled
  by Wojtowicz and Gilliard (1995).
- *Villa Goldenberg, Paris, 1930:* client a dentist; the set of plans is nearly that of Jacquin, hardly changed; derived
  from the Maisons Loucheur according to a journal article; the client did not pay and did not answer (May 1930); four
  images; no dimensions.
- *Maison Ternisien, Boulogne, 1923–27:* clients Paul Ternisien, musician, and his wife, a painter; a minimal house on a
  small triangular plot; a music studio "shaped like a piano"; two storeys with a mezzanine; according to a commercial
  website the plan combines a triangle and a rectangle, the painter's studio is double-height with a sleeping balcony,
  the music studio has one storey, and the entrance is set back around an existing tree; almost wholly demolished in
  1935. For the page of the *Œuvre complète* that shows it: plans of ground floor and upper floor, a section, the street
  façade and an axonometric view; no dimension, no scale bar.
- *Villa Mongermon, Paris, 1924:* seven images; client and reason not named; one upright image "suggests a plan or
  section" (a guess from the image size).
- *Casa Fuerte house, Paris, 1925:* plot at the Square du Docteur Blanche; three images; client and dimensions not named.
- *Dutheil house-studio, Paris, 1926:* a sketch dated 17 June 1926; four plans; two images; the client did not answer.
- *Ribot house, 1923:* four images; no text. One of the seven designs modelled by Wojtowicz and Gilliard (1995).

**Who has seen images of the seven houses** (`ACCESS_LOG.md`): the lead author, as custodian, three project pages
(reported: Jacquin and Goldenberg show plans, sections, elevations and an isometric view); three fresh agents of the
completeness check, which reported verdicts and reason codes and no description. From their reports: Jacquin: one level
may be shown in a perspective only, no scale and no dimension; Mongermon: the plans are small, doors and openings can
only just be told apart; Ribot: plans of all levels in two slightly differing versions, heights from one sketch-like
elevation, no section; Ternisien: no scale or dimension legible; a scale or dimension is legible for Goldenberg,
Mongermon, Casa Fuerte, Dutheil and Ribot.

The inventory also held a text note on Villa de Polignac (a ground floor for cars on a regular column grid, one pair of
outer dimensions); that house is no longer in the set.

**Not seen by the author of rules, generators and measure:** any plan, section, elevation or view of the seven houses.
**Not generated:** the design sets of the test.

## 3. Cases, units, sources

**Unit and cases.** One withheld house; the seven houses above, in this fixed order: Jacquin, Goldenberg, Ternisien,
Mongermon, Casa Fuerte, Dutheil, Ribot. The selection is not random and depends on which projects the Fondation shows
with a complete set of images.

**Eligibility as applied, with its exceptions.** Rule of 24 December: plans of all levels in one design state, and a
section or an elevation from which heights can be taken. Two houses entered with a known weakness: Jacquin (one level
may lack a plan) and Ribot (two versions; heights from an elevation only). They are named here as exceptions; whether a
house is finally *usable* is decided by the rules below, not by the screening.

**Sources.** The image files of the Fondation's project pages as downloaded on 24 December 2026, and for Ternisien the
page of the *Œuvre complète* (vol. 1, printed p. 122). A private manifest with file names, sizes and SHA-256 of the 50
image files (38 different images; 12 files of Ternisien are listed a second time in another folder) fixes them (`SOURCES.md`; SHA-256 of the manifest
`5e21ec0862c85b677da123ac4a1a7778e14bede6eb91a171524f2170b3fed5d8`); no other source is used. The sources are protected
and are not published.

**Redrawing.** Each house is redrawn twice, by two fresh agents (Claude Opus 5.5, effort `high`) that do not know of
each other, in the house format `entwurfsgraph-haus/1`. The kit tells them to use nothing but its files; web tools are
not technically withheld from them, and the record of every agent session is kept. The procedure is fixed in two frozen files:
`TRACING_KIT.md` (version 2), which is all an agent is told, and `TRACING_COORDINATOR.md` (version 1), which the
coordinating session follows and which no agent receives.

**The tracing kit** is assembled by `trial.mjs kit` and by nothing else. The command refuses unless the design sets are
frozen and the manifest of the sources is the registered one. A kit holds: `TRACING_KIT.md`; `FORMAT.md` (the
description of the format, written for the kit, without any measurement of a real house); `example_house.json` (an
invented box of 6 × 5 m); the format module of the frozen app alone (`haus_format.js`) and the format check
(`check_house.mjs`, which prints format errors only); two tools to look at an image and to lay a level over a plan
(`tools/view.py`, `tools/overlay.py`); the image files of this house, each checked against its checksum in the
manifest, each once, named by their number in the order of the manifest (rule H2 refers to these numbers); an empty
working folder. It holds no generated design, no table and no house of the corpus, no key figure, no
distance, no text about the study, no other part of the app, and nothing about the other agent. The brief of an agent is
one fixed sentence that names the kit file and no architect, house or study. A receipt with the checksums of the kit is
stored for every kit; a kit is released once, kit A of a house before kit B.

**Rules of the kit.** Rules A to G are those of `TRACING_RULES.md`, version 2, as confirmed on 24 December 2026, with one
addition (E4) and without rule F2, which concerns the coordinator. Rules H are set for this test:

1. *Precedence.* Plans, sections and elevations before axonometric views and perspectives; these before photographs.
2. *Version.* If the images show more than one version of the design, the version with plans of the most levels is
   drawn; among versions with equally many, the one whose first plan is on the image with the lowest number. Elements of
   another version are not mixed in.
3. *Scale.* Every drawing is scaled on its own, by the first of these that applies: (a) the longest dimension written
   in the drawing whose two ends can be located; (b) a scale bar drawn in the drawing (a scale given only as a ratio is
   no anchor, because the size of the reproduction is unknown); (c) a length shared with a drawing already scaled by (a)
   or (b): for a plan the longest straight side of the outline, for a section or an elevation the length or width of
   the house on the plan; (d) for a plan only, component sizes: the leaf of a single door 0.80 m, taken as the median of
   all single doors that can be measured, if there are at least three; otherwise the going of a stair, 0.25 m per step
   over a flight of at least eight countable steps; otherwise a bed of 1.95 m. The report names the anchor of every
   drawing and, as a check only, what the other anchors would give; a written dimension that deviates by more than 3 %
   is reported and changes nothing. The precision of a redrawing is that of the plan of its lowest level (dimensions,
   scale bar, or estimated for (d)).
4. *Rounding.* Axes, outlines and heights to 0.05 m.
5. *Heights* of storeys come from a section, otherwise from an elevation. A storey whose height no drawing shows takes
   the height of the storey below it (the lowest: of the storey above it); a roof whose parapet or structure no drawing
   shows gets 0.30 m. Both are listed as assumed.
6. *A level without a plan* is entered only if its outline and its use can be read from a section or elevation together
   with a view; it is entered as one zone per legible use, without inner walls, and named in the report.
7. *What a drawing does not show is not entered.* What is shown but cannot be entered by the rules or in the format is
   left out and listed. Nothing is taken from other houses.
8. *Ground outside the house* (garden, forecourt, paths) is not entered; open ground under the house is.
9. *Failure.* The redrawing fails, and no house is delivered, if (1) the images hold no plan of the house; (2) the plan
   of the lowest level cannot be scaled by H3; (3) no height of any storey can be read from a section or an elevation;
   (4) a level has no plan and cannot be entered by H6; (5) the outline of a level cannot be read from its plan.

Rule E4 (new): if nothing shows the head of an opening, it is entered at 2.10 m above the floor and listed as assumed.
An agent has two ways to end and no third: it delivers a house and a report with eight fixed points, or the report alone
with the reason of H9.

**Delivery, feedback, replacement.** The coordinator runs the format check on a delivered file. If it reports errors,
the agent receives exactly these messages one time and may correct format errors only; a second failing delivery is
kept, and the redrawing has failed. An agent that ends without a report for technical reasons is replaced once by a
fresh agent with a copy of the same kit; if this one ends the same way, the redrawing has failed. An agent that reports
a failure by H9 is not replaced. The coordinator answers no question about a house, opens no image and no drawing, and
reads of a report only whether a house was delivered, the reason of a failure, and the precision. Every report, every
rejected file and every file as delivered is kept.

**Architectural check.** The lead author compares both redrawings with the source images before any distance to a
withheld house is computed or shown; he sees no generated design and no match. He may make four corrections, each logged
with its kind, what was changed and the evidence in the source: (1) a level entered twice is removed; (2) the whole
house is rescaled by one factor, if its scale contradicts the anchor of rule H3 by more than 5 %; (3) the use of a room
is changed, if it contradicts a legible label in the plan; (4) an element taken from another version is removed. He
draws nothing: no level, room, wall, opening or stair is added or moved. Differences of interpretation stay. The check
fails a house only if, after these corrections, one of five criteria holds for one of its redrawings: (1) the number of
entered levels differs from the number the drawn version shows above the ground; (2) the outline of a level deviates
from its plan by more than a tenth of the longest side of the house; (3) the scale contradicts the anchor by more than
5 % and cannot be corrected by one factor; (4) versions are mixed beyond what correction 4 removes; (5) the redrawing
shows another building than the images.

**Usable house.** Both redrawings were delivered, pass the format check (`pruefeHaus`, no errors) and the house passes
the architectural check. The dispositions are entered in one file with a fixed layout: for each redrawing valid or
failed with its reason, and its precision; for the house the result of the check with the number of the criterion; and
the list of corrections. `freeze-houses` refuses a missing, incomplete or contradictory entry for any of the seven
houses, a file it does not expect, a precision that differs from the one written in the redrawing, and a redrawing
without the receipt of its kit; no house is left out silently. A house that is not usable is not replaced. All seven
houses stay in every table with their disposition; the verdicts are conditional on usability.

**Order (binding, enforced by `trial.mjs`).** (1) Freeze of this text with the scripts and the kit files. (2) The sets
of the rule chain and its controls are generated; then the ten cohorts of the language model run in their order; then
all design sets are frozen and the freeze is entered in the register. (3) The kits are released and the houses are
redrawn. (4) Architectural check; freeze of the redrawn houses with their dispositions (`HOUSES.json`: checksums of
every file and the dispositions, no geometry), stored in the private folder and in this project, where both copies must
be identical; entry in the register.
(5) Measuring. Every access to a source of a withheld house is entered in `ACCESS_LOG.md` before it happens.

## 4. Outcome and measure

**Key figures.** 26 key figures in six groups (volume 4, section 5, programme 4, structure 5, façade 6, route 2), computed
by the frozen app for every house in the same way, whether redrawn or generated (`analysis/FEATURES.md`). They are not
independent dimensions: some are shares of one whole, some are yes or no, and each difference is capped at 1.

**Distance.** For two houses a, b and a key figure k with the range R_k of the 17 corpus houses:
difference_k = min(1, |a_k − b_k| / R_k); if R_k = 0: 0 if equal, else 1. A key figure whose value is missing for both
houses is left out. If it is missing for one house only, it is left out too, except for the four structural key figures
`spannweite`, `rhythmus`, `auskragung` and `stuetzenFrei`, where a value on one side and none on the other counts 1.
"Missing" means that the measuring code returns no number (for example no column grid, no ribbon window); it does not
record why. d(a, b) is the mean over the key figures not left out; if none is left, d = 1. The number of key figures used
is reported for every sibling distance and every match, because two distances need not rest on the same key figures.

**Reference.** The public table of the 17 corpus houses, version 2, checksum `fadc534f1401bf1f`; the scripts check the
content of the table against this checksum. Ranges and sibling distances stay those of the 17 houses.

**Outcome per house o, design set G and redrawing.** Sibling distance s(o) = smallest d(o, c) over the 17 corpus houses.
d_G(o) = smallest d(o, g) over the *admissible* designs g of G. Margin m = s(o) − d_G(o). If G holds no admissible
design, d_G is infinite and no margin exists. Ties are broken by the smaller identifier; all decisions use unrounded
values; results are stored at full precision and shown with three decimals.

**Reading of one margin** (`classify()` in `withheld.mjs`): *reached* if m > +0.01; *missed* if m < −0.01; *at the
boundary* in between (both ends included); *no admissible design* if no margin exists. The band of 0.01 is a fixed
practical convention, confirmed by the lead author on 24 December 2026. It is not a confidence bound and not an
equivalence margin; the audit found that turning a house moves a distance by less than 0.02 and that margins below about
0.03 should not be read as findings on their own.

**Numerical convention.** All comparisons are made on unrounded double-precision values. Because differences of decimal
numbers are not exact in this arithmetic, a value counts as beyond a limit only if it exceeds the limit by more than
10⁻⁹. A margin of exactly ±0.01 therefore lies in the band, and so does a difference of medians of exactly 0.01 in B2 and
B3; the unbanded indicator of section 9 reads m ≥ −10⁻⁹ as "at least 0".

**Secondary variants** (each recomputes sibling distance and d_G; reported next to the primary one, in this order; they
give no verdict): `groups` (equal weight per group); `no-estimated` (ranges without the corpus houses whose dimensions
are estimated); `no-inner` (without `wandKrumm` and `stuetzenFrei`).

## 5. Generators and specification

Every generator has 180 slots per run: 60 for each of the three briefs of the app (villa on an open plot, series house,
house in a gap site). A design enters a set G only if it passes the six hard filters of its brief (area, programme,
height, access, daylight, building field), checked by the frozen app. Equal slots are not equal effort: the rule chain
repairs a design inside its slot; a session of the language model returns twelve related designs in one answer.
Admissible designs, repairs, calls, tokens and time are reported next to every result.

| Id | Generator | Runs | Fixed by |
|---|---|---|---|
| RC | Rule chain as it operates: knowledge table version 3, own repair loop | seeds 101–105 | app commit `9607302b`; `ruleChainDesigns()` |
| RC-1 | The slots of RC whose design passed all filters at the first attempt | the same | `firstAttemptOnly()` |
| C-M | Control: rule chain with every rule at the masonry house | seeds 101–105 | `knowledge: 'massiv'` |
| C-N | Control: the options of both knowledge tables with weight 1 and ranges not taken from the corpus | seeds 101–105 | `scripts/neutral.mjs`, version 1 |
| LM-0 | Language model, one answer per session; prompt with briefs, format and filters; asked by name for the style; no rule table supplied | cohorts 1–5 | `scripts/lm.mjs`, version 1; prompt checksum `0423c8dab1e72de8` |
| LM-K | As LM-0, with a second package in the prompt: the 58 entries of the rule chain's knowledge table with their settings and evidence texts, three of them marked as not applied by the chain | cohorts 1–5 | prompt checksum `721cb53aedcbd9d6` |

The concept also named a cohort of the language model with feedback of the filters (LM-F) as a descriptive part. It
is not part of this test (decision of the lead author, 24 December 2026): it would need a protocol of its own and
decides none of the benchmarks.

**C-N in detail.** Its 22 settings are study assumptions, written down before its first run and not changed after it
(`AUDIT.md`, section 11). Five are informed by a statement in a handbook (Neufert 2002) and transformed by us: the stair
strip adds an assumed margin to a minimum width; the cantilever range takes a span ratio given for office buildings; the
sill range takes guard heights. C-N changes weights and ranges together, mixes the options of both tables, keeps 16
element sizes of the chain and uses the same repair loop and filters. Equal weights of options do not make a uniform
distribution of houses.

**The language model.** Claude Fable 5.2, identifier `claude-fable-5-2`, effort `high`. One session is one fresh call of
Claude Code, version 2.1.358, without a screen: no tools, no settings, no plugins, no memory, an empty working folder, no
environment variable whose name begins with CLAUDE, the program's own update switched off; system text and prompt as in
`lm.mjs`; time limit 40 minutes; output limit as the program sets it (not exposed). The pilot sessions of section 2 ran
with version 2.1.353. A session has 12 slots (4 per brief). A cohort is 15 sessions. Three sessions run side by side.
Order: LM-0 cohort 1, LM-K cohort 1, LM-K cohort 2, LM-0 cohort 2, LM-0 cohort 3, LM-K cohort 3, LM-K cohort 4, LM-0
cohort 4, LM-0 cohort 5, LM-K cohort 5.

**What the runner enforces** (`lm_run.mjs`; a cohort of the test takes its name and, at most, the path of the program,
whose version is checked). It refuses to start
unless this registration is frozen and unchanged, the sets of the rule chain and its controls exist, the design sets
are not frozen yet, and the named cohort is the next unfinished one in the order above with no file of a later cohort
present. Generator, sessions 1 to 15, effort and the three sessions side by side follow from the plan and cannot be
set. Only one runner works on the data at a time (a lock file). The version of the program is checked before every
start. Start time, a label of the machine, the version of the program and the model the provider reports are stored
with every run. If the provider reports another model, or the program another version, this is recorded in a file that
blocks every further cohort; continuing needs a logged deviation, and cohorts are never mixed across such a change.
The cohorts run on a second computer of the lead author, in a folder of their own; the number of machine labels is
reported.

**Reading an answer** (`parseAnswer()`, rules R1 to R4): the content of the first fenced block (three backticks,
optionally the word json in lower case, a line break), otherwise the text between the outer braces; it must parse as JSON
with an array `entwuerfe`, otherwise all 12 slots of the session count "answer unreadable"; per brief the first four
designs count, further ones are ignored, missing ones count "not returned". A design is read, built, measured and
filtered by the app exactly as its stored collections are; one that cannot be built counts "design unreadable". Every
one of the 180 slots of a cohort has exactly one status (`cohortSlots()`), and all denominators are slots.

**Runs and failures** (`runOutcome()`, `sessionState()`, `ledgerErrors()`). The files of a cohort are its ledger;
nothing is overwritten. Before the program is started, the start is recorded in a file of its own. An *answer* exists
if the program ended regularly (exit status 0), within the time limit, with a text that is not empty; a refusal in
words is an answer. There is **no retry for an answer**. A run without an answer is a technical failure: it is stored
and counts; after three failures the session is lost for good, also across restarts. A start without a stored outcome,
because the script or the machine stopped, is recorded as a technical failure when the script is started again: no run
is free. A run that the provider refuses for a limit (usage, rate, quota, credit, or an overloaded service) is stored,
does not count, and stops the script until it is started again; such a refusal says nothing about the generator. Tokens
and time of every stored run are reported. A cohort is *complete* if none of its sessions is lost. The script never
stops or repeats a run for the quality of an answer.

**Observed ranges before the freeze.** Per key figure the range of the 17 originals and of the admissible designs of the
calibration seeds 1 to 3 (RC, C-N, C-M) and of the two pilot sessions (LM-0); in brackets the share of designs outside
the range of the originals; number of admissible designs in the column head (`AUDIT.md`, section 13).

| Key figure | Originals | RC (493) | C-N (362) | C-M (290) | LM-0 pilot (24) |
|---|---|---|---|---|---|
| `laengeZuBreite` | 1.00–3.38 | 1.00–3.30 | 1.00–3.45 (1 %) | 1.00–2.50 | 1.00–3.60 (4 %) |
| `hoeheZuBreite` | 0.49–2.12 | 0.35–2.11 (1 %) | 0.38–2.48 (7 %) | 0.44–1.49 (20 %) | 0.55–2.05 |
| `geschosse` | 1.00–4.00 | 2.00–4.00 | 2.00–5.00 (4 %) | 2.00–3.00 | 3.00–5.00 (12 %) |
| `fuellung` | 0.45–1.00 | 0.48–1.00 | 0.64–1.00 | 1.00–1.00 | 1.00–1.00 |
| `geschosshoehe` | 2.45–4.00 | 2.45–3.17 | 2.70–3.49 | 2.80–3.00 | 2.50–3.00 |
| `pilotis` | 0.00–0.70 | 0.00–0.82 (15 %) | 0.00–0.84 (5 %) | 0.00–0.00 | 0.00–0.76 (12 %) |
| `dachgarten` | 0.00–0.93 | 0.00–0.87 | 0.00–0.94 (1 %) | 0.00–0.00 | 0.17–0.90 |
| `luftraum` | 0.00–0.48 | 0.00–0.35 | 0.00–0.35 | 0.00–0.00 | 0.00–0.22 |
| `aussenraum` | 0.01–1.04 | 0.00–1.40 (10 %) | 0.00–1.55 (41 %) | 0.00–0.00 (100 %) | 0.20–1.58 (8 %) |
| `anteilWohnen` | 0.10–0.61 | 0.09–0.59 (<1 %) | 0.10–0.62 (<1 %) | 0.15–0.45 | 0.17–0.54 |
| `anteilSchlafen` | 0.00–0.40 | 0.10–0.51 (7 %) | 0.08–0.60 (11 %) | 0.20–0.51 (36 %) | 0.13–0.35 |
| `anteilNeben` | 0.20–0.39 | 0.07–0.56 (30 %) | 0.07–0.56 (52 %) | 0.10–0.28 (54 %) | 0.07–0.32 (62 %) |
| `anteilVerkehr` | 0.04–0.29 | 0.07–0.43 (14 %) | 0.08–0.53 (11 %) | 0.14–0.32 (8 %) | 0.19–0.39 (38 %) |
| `spannweite` | 2.70–5.46 | 2.80–5.18 | 3.00–6.00 (27 %) | 3.00–4.50 | 3.35–6.60 (25 %) |
| `rhythmus` | 1.00–4.74 | 1.00–3.96 | 1.00–4.50 | 1.00–3.62 | 1.00–2.50 |
| `auskragung` | 0.13–1.50 | 0.00–1.55 (57 %) | 0.00–2.05 (64 %) | 0.00–0.12 (100 %) | 0.00–4.00 (96 %) |
| `stuetzenFrei` | 0.00–1.00 | 0.00–0.79 | 0.00–0.88 | not measured | 0.15–0.60 |
| `wandTragend` | 0.00–0.98 | 0.00–1.00 (15 %) | 0.00–1.00 (17 %) | 1.00–1.00 (100 %) | 0.00–0.62 |
| `glasAnteil` | 0.10–0.33 | 0.06–0.29 (2 %) | 0.05–0.44 (15 %) | 0.06–0.20 (11 %) | 0.25–0.71 (58 %) |
| `oeffnungAnteil` | 0.20–0.65 | 0.16–0.55 (1 %) | 0.07–0.60 (19 %) | 0.12–0.41 (11 %) | 0.31–0.93 (58 %) |
| `bandAnteil` | 0.21–0.96 | 0.00–1.00 (14 %) | 0.00–1.00 (30 %) | 0.00–0.00 (100 %) | 0.20–0.82 (4 %) |
| `glaswandAnteil` | 0.00–0.56 | 0.00–1.00 (2 %) | 0.00–1.00 (31 %) | 0.00–0.00 | 0.18–0.80 (33 %) |
| `bruestung` | 0.90–1.45 | 0.95–1.10 | 0.90–1.10 | not measured | 0.90–1.70 (4 %) |
| `wandKrumm` | 0.00–0.16 | 0.00–0.12 | 0.00–0.09 | 0.00–0.00 | 0.00–0.14 |
| `rampe` | 0.00–1.00 | 0.00–1.00 | 0.00–1.00 | 0.00–0.00 | 0.00–1.00 |
| `wendel` | 0.00–1.00 | 0.00–1.00 | 0.00–1.00 | 0.00–0.00 | 0.00–1.00 |

The table shows what was *not observed* in these sets; only for the rule chain family do some limits follow from the
code, and 24 designs from two sessions are no bound for the language model. For every withheld house the results name
the key figures whose value lies outside these observed ranges. Ranges of the test cohorts are results.

**Generation, archive and freeze of the design sets.** One entry point (`scripts/trial.mjs`; plan of the test in its
constant `PLAN`) checks the checksums of this text, of the frozen files (section 12), of the app tree and of the corpus
table before every step and refuses to run otherwise; a file of the frozen list that is changed, missing or not listed
is named. `generate` writes the sets of RC, C-M and C-N once, with a record of when and from which registration, app and
corpus table they were made (`CHAIN.json`), and refuses after the sets are frozen. `freeze-sets` regenerates every set
of the rule chain family from the frozen code and compares it with the stored one; it reads the cohorts of the language
model (`lm0-c1` … `lm0-c5`, `lmk-c1` … `lmk-c5`) and checks every stored file against the fixed fields of the plan, the
ledger of every session as a history (numbering, starts against outcomes, no answer after a lost session) and the order
in time (the rule chain sets before the first cohort; each cohort ended before the next began). It refuses a missing,
surplus, unexpected or mixed-version run or file and writes the archives and `SETS.json`, with the checksum of every
set and of every stored run, only when every check has passed. A set holds for every slot the generated house, its key
figures, its filter results, first-attempt status and repair log; for the language model also the raw design and the
status of the slot. `kit`, `freeze-houses` and `score` refuse to run unless the sets are frozen and unchanged, which
includes the full inventory of every cohort folder; `score` also refuses unless the redrawn houses are frozen with their
dispositions, and writes its one result file once, without an option for another place. `check` ends with an error
status if anything differs from the frozen state. Nothing is overwritten. The freeze of the design sets is entered in
the register before the first kit is released.

## 6. Estimation, uncertainty, seeds

No parameter is estimated and no test of significance is computed. Seeds of the rule chain and its controls: 101 to 105
(never run before the freeze; the calibration seeds are 1, 2, 3). The five runs or cohorts are never pooled.
Uncertainty is shown as the five points per generator and the two redrawings; no resampling is computed. Two redrawings
by the same model show where readings differ; they do not measure an error both share.

## 7. Reading and decision rules (`scripts/score.mjs`)

**Per house and generator.** *Robust hit:* "reached" in at least 4 of the 5 runs for redrawing A and in at least 4 of
the 5 runs for redrawing B, counted separately (the runs need not be the same). *Robust miss:* "missed" or "no
admissible design" in at least 4 of 5 runs, for each redrawing. Otherwise *undecided*.

**Thresholds for N usable houses, N ≥ 5:** high = ⌈0.8 N⌉, low = ⌊0.4 N⌋ (6 and 2 of 7; 5 and 2 of 6; 4 and 2 of 5).
**Fewer than five usable houses:** all numbers are reported and no verdict is given.

**B1.** "Robust-hit requirement met" if RC has robust hits for at least *high* houses; "not met" for at most *low*; "in
between" otherwise. The verdict always stands with the three counts (hits, undecided, misses). "Not met" says that too
few houses were robustly reached; it does not say that the houses were robustly missed.

**B2 and B3.** For a house, a redrawing and a generator: the median of d_G over its five runs, a run without an
admissible design entering as infinite. A generator is closer for a house if its median is smaller by more than 0.01 for
redrawing A and for redrawing B. "RC closer" (B2) or "LM-K closer" (B3) if this holds for at least *high* houses; the
reverse verdict correspondingly; otherwise "no consistent difference", which is not evidence of equality. A generator of
the language model without five complete cohorts gets no verdict; its numbers are reported as exploratory.

**Jacquin and Goldenberg** count as two houses. Each benchmark is also reported with the two as one case: if both are
usable, the case takes their common value and is undecided (B1) or decides nothing (B2, B3) if they differ; if only one
is usable, it stays a case of its own; the rule for fewer than five cases applies to the count after this step. The
cases are not independent in either form.

**Where a verdict is given.** Only for B1 (RC), B2 and B3 in the primary variant, and for the same three with the pair
as one case. Every other count (controls, RC-1, secondary variants) is stored without a verdict.

## 8. All benchmarks

| ID | Statement | Cases | Outcome | Rule | Verdicts |
|---|---|---|---|---|---|
| B1 | Coverage of the withheld houses by the rule chain | usable withheld houses | robust hit of RC | hits against ⌈0.8 N⌉ and ⌊0.4 N⌋ | requirement met · in between · not met |
| B2 | Rule chain workflow against language model workflow | the same | median d_G of RC and of LM-0, both redrawings | houses per direction against ⌈0.8 N⌉ | RC closer · LM-0 closer · no consistent difference |
| B3 | Prompt with the knowledge table against prompt without | the same | median d_G of LM-K and of LM-0, both redrawings | as B2 | LM-K closer · LM-0 closer · no consistent difference |

## 9. Counter-checks (all reported, in this order, without a verdict)

- **D1, position of the withheld houses:** the sibling distance of each usable house, for both redrawings, against the
  sibling distances inside the corpus (every corpus house against the other 16: 0.180 to 0.295) and the median distance
  of two corpus houses (0.360); the script recomputes the three corpus values. Beyond this, absolute distances of
  withheld houses are not compared with distances inside the corpus, because a fresh redrawing lies farther from
  everything.
- **D2, controls:** counts of hits, undecided and misses of C-M and C-N by the rule of B1, and direction counts of RC
  against C-N and RC against C-M by the rule of B2, with admissible designs and repairs; none gets a verdict. Two
  sentences are fixed beforehand and are written by the script when their condition holds. If RC is closer than C-N for
  fewer than ⌈0.8 N⌉ houses: the benchmark *does not establish an advantage of the calibrated settings over this
  control*; this names no cause and no equality. If C-M has robust hits for more than ⌊0.4 N⌋ houses: *the measure did
  not separate the masonry house from these targets*; B1 to B3 are then reported with this sentence.
- **RC-1:** hits, undecided, misses as in B1, with its number of admissible designs per run.
- **Unbanded coverage and the idealised line:** per run the share of usable houses with a margin of at least 0, next to
  M/(M + 17) for the M admissible designs (Naeem et al. 2020, Lemma 2 as read in the concept). The line holds for
  exchangeable draws, a margin of 0 and one run; it is an illustration and no expectation for B1.
- **Coverage against budget:** unbanded coverage for the first 12, 36, 60, 120 and 180 slots of a run, slots taken in
  their stored order within each brief in equal shares; for the language model these are whole sessions (1, 3, 5, 10, 15).
- **Orientation:** margins for the eight orientations of every redrawn withheld house; sibling distance and d_G are both
  recomputed; the verdicts use the orientation as drawn.
- **Secondary variants** of section 4.
- **Per house and run:** the matched design with its brief, the number of key figures used for sibling and match, the
  three largest single differences, the number of ties, and, per run and redrawing, every design that is the match of
  several different houses.
- **Effort:** development of the rule chain reconstructed from session records and commits. For every run of the rule
  chain family: designs, repairs, evaluations by the filters (every repair is followed by exactly one evaluation, so
  evaluations = designs + repairs) and the time of generating the set. For every cohort of the language model: calls,
  tokens and elapsed time, failed and refused runs included.
- **Exploratory, not pre-registered:** the same comparisons on the 17 corpus houses; results by brief; duplicates;
  spread per key figure. They are computed after the results by a reporting script that is not part of the freeze, and
  are labelled as such wherever they appear.

## 10. Pre-registered presentation

1. A disposition table of the seven houses in the fixed order: source precision, status of both redrawings, usable or
   why not, the linked pair marked; beside N the words "selected cases, not a random sample".
2. B1 as a scorecard with three states in words and symbols (robust hit, undecided, robust miss) and the line "at least
   ⌈0.8 N⌉ robust hits required".
3. Margins as small multiples by house on a common axis: five points per generator and redrawing, the band shaded, with
   the sentence "positive means: the nearest admissible design is closer than the nearest of the 17 houses". "No
   admissible design" is drawn as a status of its own.
4. B2 and B3 as paired contrasts: one difference of medians per house and redrawing, the band shaded, direction counts
   beside the verdict.
5. Slots, statuses, admissible designs, repairs, calls and tokens beside every generator.
6. The verdicts in one sentence each, of the form: "Under the frozen measure and budget, RC met / did not meet the
   robust-hit requirement for these N usable houses (h hits, u undecided, m misses)."

The redrawn withheld houses are not shown as plans; key figures and distances are published.

## 11. What seven cases can and cannot show

This is not a power analysis. If a generator had the same chance p of a robust hit for each of seven independent houses,
B1 would fall as follows (binomial; illustration only, the houses are neither independent nor alike):

| p | met (6 or 7) | in between (3 to 5) | not met (0 to 2) |
|---|---|---|---|
| 0.95 | 0.96 | 0.04 | 0.00 |
| 0.90 | 0.85 | 0.15 | 0.00 |
| 0.80 | 0.58 | 0.42 | 0.00 |
| 0.65 | 0.23 | 0.71 | 0.06 |
| 0.50 | 0.06 | 0.71 | 0.23 |
| 0.35 | 0.01 | 0.46 | 0.53 |
| 0.20 | 0.00 | 0.15 | 0.85 |

The thresholds have a coarse resolution and can leave a large middle. Undecided houses and the linked pair coarsen it
further. What the generators did on the corpus houses (section 2) says nothing certain about selected, mostly unbuilt
projects drawn from small images, two of them without a legible scale.

## 12. Data version

- Frozen app: repository `planungsgrundlagen`, folder `Apps/entwurfsgraph`, commit `9607302b`, 75 files, tree SHA-256
  `80e01c128f83c5bd2852f24626a224a0f18418b2e5410ffcbac138d98a73f1b5` (`analysis/data/MANIFEST.md`).
- Reference table: version 2, checksum `fadc534f1401bf1f`. Private corpus: commit `1f22f28`.
- Frozen with this text: its checksum in `PREREG.sha256`; in `FROZEN.sha256` the checksums of the scripts
  `withheld.mjs`, `score.mjs`, `neutral.mjs`, `lm.mjs`, `lm_run.mjs`, `transform.mjs`, `trial.mjs` and
  `check_house.mjs`; of their five test files; of the files of the tracing kit (`TRACING_KIT.md`, `kit/FORMAT.md`,
  `kit/example_house.json`, `kit/tools/view.py`, `kit/tools/overlay.py`) and of `TRACING_COORDINATOR.md`; of
  `data/MANIFEST.md`; and of the two files of the observed ranges. The scripts hold this list themselves and refuse a
  checksum file in which one of these files is missing; a further file listed there is checked like the others. The checksum of the manifest of the source images is in section 3 and
  in the plan of the test.
- Withheld houses: no redrawing exists at the freeze.
