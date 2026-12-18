---
name: stumping
description: Design where a Sulfur task is hard: analytical or methodological stumps (an estimate the field's default or a hurried method gets wrong even on clean data) in three or more independent steps, two or more hard, proved in generator/core.py through corelib.py, priced on the v6 rubric with effort.py and precedents.json, and written into the design note precut.py reads. Use when drawing, designing, hardening or re-rooting a build, screening a stump, or writing the results chain, the effort test or the stump core.
---

# Stumping

> **RED FLAG (HARD BAN, 2026-12-17): NO PLANTED MODEL RACES OR GENERATED DECIDING FORMULAS**
> (`guidelines/client/planted-model-races-2026-12-17.md`).
> STOP immediately if EITHER answer is YES:
> 1. Did I write code that generates the columns the answer depends on, using a formula I chose?
> 2. Does the winning model come from a contest (holdout error, BIC, CV, diagnostic tests) I set up so my formula wins?
>
> **NO LOOPHOLES:** Multi-stream generated formulas picked by in-sample diagnostic tests (Example 17), pure
> identification arguments (Example 27), graduate econometrics (Examples 6/8/10/15/19/26/27), or real public data used
> only as a side check alongside generated deciding streams (Example 27) are ALL sent back. Anchor every deciding step
> in **REAL PUBLIC DATA (mess included)** using **steps of genuinely different kinds** (definition forced by real data,
> real cross-record reconciliation gap, at most ONE process-grounded model choice). Enforced as a hard `BLOCK` by
> `template_check.py`.

Where a task is hard, proved on paper before any pack exists. The bar, the banned family and the standing rules are
in `CLAUDE.md`; the spec is `guidelines/client/guidelines-2026-12-07.md` with its in-task check
`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`. References: `references/client-examples-2026-12-08.md`
(depth calibration only, never a menu of moves to copy), `references/stump-screen.md`, `references/core-method.md`,
`references/design-note-template.md`, `references/precedents.json` (**`R###` reflexes strictly as a negative blacklist**;
**`L###`/`N###` strictly as abstract failure-class citations for `effort.py`, never mechanisms to copy**),
`references/shipped-ledger.md` and `references/sulfur-record.md` (approvals baseline to stay clear of). No solver runs
on any build: the platform's run measures, and `core.py`, `corelib.py`, `effort.py` are arithmetic.

## 1. A stump is multi-layered analytical or methodological judgment (not a generator puzzle)

Every hard step is a genuine analytical, methodological, or empirical-judgment step on real data, never reverse-engineering a built-in simulator formula.
- **Steps of genuinely different kinds (2026-12-17 binding rule):** declare `skeleton.step_kinds` (one per independent step: `definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `attribution_or_causal_analysis`, `model_or_estimator_choice`, `decision_or_tradeoff_analysis`). Mix at least **two distinct step kinds** (three preferred), and include **AT MOST ONE `model_or_estimator_choice` step** (only where the model choice follows from how the real process works, never a planted synthetic equation).
- **Multi-layered real-data stumping:** build tasks where a hurried or textbook workflow slips into a plausible-looking wrong methodology or analytical path and self-confirms it, while real empirical evidence in the pack refutes it: a flawed universe/boundary or vintage definition, a broken cross-source entity linkage or denominator, a naive attribution/causal comparison confounded by real mix or regime shifts, a static rule where an operational trade-off belongs, or (at most once) a process-grounded model choice.
- **Naming it does not solve it.** Said out loud, the step still requires real multi-file reconciliation, empirical attribution, or fitted estimation across real records, so one sentence of help leaves the work. A trivial one-line filter, join, or lookup is never hard.
- **Never a planted thing or synthetic simulator puzzle:** no decoy, hidden subgroup, constructed confounder, rule read one way, or disjoint `simulate_world1/2/3` math-trick archives. Start from real public/empirical datasets with their real mess where cleaning, linking, and definition choices are defensible judgments (pinned cleanly on the WHAT so zero unpinned forks survive).
- **Go beyond the box (strict cross-task isolation).** Invent every hard step freshly from this domain's own real records and operational decision. **NEVER read, inspect, borrow from, or imitate any other task's `DESIGN_NOTE.md`, `core.py`, `submission.md`, `runs/`, `triage.md`, or winning `L###` stumps** (even when another task just passed `SUBMIT`). Treat `client-examples-2026-12-08.md` as depth calibration only, never a catalog to copy: `skeleton.py check` and `template_check.py` refuse copied lessons, renamed aliases, and Gen-1/Gen-2 templates.
- **Different axes.** The hard steps sit on different axes (who, what, when, against, unit: `core-method.md`) and different analytical kinds, so no single sentence names two of them.

## 2. The shape the client grades

- **One recommendation fed by three or more independent steps, two or more of them hard.** The pair test: for every
  pair of steps a realistic solver gets one wrong and the other right. A step that needs another step's result is part
  of it; two steps that follow from one insight, reading or method choice are one step; a constructed factor is one
  hard step at most, and two catches side by side are not two hard steps. Each step is a different analysis on
  different evidence, starting from its own files: two steps that look at one pattern from two sides are one step
  (the guide's Rebuild example), and lookups, counts and stated procedures are not steps at all. Every step, the
  lighter one included, has a short route that goes wrong with its own figure (FX's cost step: realized hedge losses
  read as the cost of the cut).
- **The v6 rubric.** The recommendation 15 (the call only); the steps about 75, each 20 to 30 (a demanding step at the
  low end); instruction following and small asks about 10; no item at 20 or more; nothing graded across steps (a
  Combine figure needs two steps right and is not graded); no follow-through or own-basis credit. Each step owns two
  or more asked figures that move with its own stumps only (`supplemental-stumping` prices the asks).
- **The paper gates** (`corelib.py` at design, `effort.py` on the cut pack): **house target strictly under 40**
  (platform gate `< 50`, single-response mode gives no second run to average down). Any two hard steps lost plus the
  call must land at **35 or under** (never 45 to 48); the reflex route **35 or under** (aimed at 10 to 25); the
  rigorous standard route and every run route **35 or under**; a stump fixed alone earns at most 25 and leaves the call
  wrong. Never award standalone partial credit to low-exposure control units where naive shortcuts land inside band.
- **The level.** **Default to Level 5 (three independent ALL-HARD steps at 25 / 25 / 25 + 15 REC + 10 IF)** so even if
  a frontier 2.5-hour multi-agent JAX/SciPy run cracks one hard step unprompted, missing the other two plus the call
  still lands at **35 (< 40 PASS)**. Level 4 (only two hard steps) leaves zero safety margin if one hard step is
  cracked (`60 >= 50` FAIL). Every hard step must pass the 2.5-hour multi-agent JAX/SciPy solver test
  (`references/stump-screen.md`): clean single-stream parametric MLE/AIC curves (`R113-R201` including saturation/hinge
  NLS, mixture MLE, left-truncated renewal, MMPP, quench variance, deadband AR(1), PC1 common-mode, 2D covariance
  contraction, Weibull+Gamma shared-frailty EB cyclic renewal, and reflected-Gamma + K3 GMM numerical convolution) are
  **reflexes**, not hard steps. One hard step is level 3 and goes back.

## 3. The opponent, and where it loses

The opponent is the strongest careful run (up to 2.5 to 3 hours, 200 to 900+ resources, spawning parallel specialist
subagents per stream). It reads every file and document and executes any sentence that names a step; runs the hygiene
battery; runs the field's textbook method (the whole chain when the pack ships its ingredients); models any pattern
one plot, covariance matrix, AIC comparison, or group-by of one file shows; holds out, back-tests and bootstraps;
builds the most rigorous standard design the pack affords with a placebo and an interval; and reproduces every count.
A result whose only difficulty is one of those moves is earned by the runs.

**Abstract cognitive failure classes** (how hurried/standard models fail -- NEVER copy a specific past task's mechanism):
1. `method shortcut`: applying a field-default or textbook estimator that omits a structural feature of the real process.
2. `self-confirming check`: fitting an in-file model whose own CV/AIC/residual diagnostics pass cleanly while a false
   structural assumption is refuted only by an independent axis or cross-file check.
3. `dismissed own evidence`: noticing a conflict or structural feature in the archive and waving it away as secondary.
4. `stopped at the first story`: explaining an empirical pattern with the first plausible mechanism without testing
   whether an independent observable disproves it.
5. `narrow look at broad data`: modeling one slice, horizon, or table in isolation when the target depends on joint
   cross-record behavior.
6. `unfinished chain`: stopping short of transporting or propagating the fitted estimate onto the target decision basis.

**Precedents (asymmetric rule).** `effort.py` prices a careful-column loss only where `effort.json` cites a precedent
ID (`L###` or `N###`) matching the result's abstract cognitive failure class (`method shortcut`, `self-confirming
check`, `dismissed own evidence`, etc.); an uncited cell is graded Right because paper estimates without historical
failure-class calibration came back 40 to 60 points high. **Use `L###`/`N###` ONLY to tag the abstract cognitive
failure class in `effort.json` -- NEVER copy, port, or adapt the underlying stump mechanism from another build's
`L###` entry.** Use **`R###` (reflexes, now through `R201`) strictly as a BLACKLIST** of mechanisms frontier runs
crack unprompted.

## 4. The core, proved before any pack exists

The stump architect (`.claude/agents/stump-architect.md`, or `/draw`) proves the core in `generator/core.py`, ending
on `sys.exit(corelib.run(spec))`: `corelib.py` grades it `CORE PASS level 5`, `level 4` or `CORE FAIL` and prices
every route on the v6 rubric; `precut.py` runs it. Nothing in the note is typed that core.py did not print. The build
executes the note's `## Build brief` and moves nothing in it; a cut pack that breaks a core assertion goes back to the
architect. The core holds:
- **An observation-process estimand**, as in every approval on file: a quantity no record holds, partial instruments
  with different blind spots assigned part by part, a target none covers. A mechanism the rows carry only supports.
- **Open members, not stumps.** Two or more members of the call opened by different stumps (the reflex or direct
  route files them wrong and a stump brings them back); a member every route files right is forced. An open member's
  margin sits above the honest family's spread and below the stump's worth.
- **Routes, each implemented, each wrong**: the hurried route; the direct route (the pack's most direct evidence read
  raw); the most rigorous standard design the pack affords; and the runs' four recorded routes, in core.py's
  `run_routes` that `corelib.py` prices: **generous** (every correction the pack suggests at full strength, the
  uncertainty integrated), **calibrated** (end to end on any slice that observes the target or a stump's quantity),
  **hedge** (every signal kept as a sensitivity, the face value central) and **cut-off** (a filter where a fitted
  model is needed, at every cut a run could choose). Each files a wrong call, the misses fall on both sides of a line,
  and each stump pushed past its fitted value files a wrong call too.
- **The stump is a parameter the run must set**, whose default (a pooled value, today's level, a literature constant,
  the same as another group, independence, a pro-rata split, the face value) the world's process makes false across
  every unit, identified only through a covariate built from another file or a joint fit.
- **No validation handle**: no shipped file scores a stump's own quantity or the target (a total beside a tally, a
  collocated pair, a slice that observes the target, a confirming log, a filed recording law). That is not
  identification: ship the variation that identifies each estimate and lets a data check rule out each wrong route
  (the pre-period trend, the trial's season and its lift by buyer, prices that moved one at a time), as the guide's
  retail example does ("ship the ... that make each estimate checkable").
- **A referee or a falsification check** rules between estimators without covering the target. A referee is a
  calibration set first, shipped only where the calibrated route on it files the wrong call; otherwise a
  falsification check (a statistic of the members' own records the golden reproduces and each rival misses) forces the
  call, with the leave-one-out and leave-two-out table beside it.
- **Forcing on both sides**: every defensible rival on the golden's side, every shortcut across the line, each stump
  worth three times the honest family's spread on its member, and the call holding when each fitted input moves by its
  spread (20 per cent when none is known); `effort.json` records it as `forcing`.
- **The profile** (`spec["profile"]`): `each` (the default), every stump dropped alone moves its member's call; or
  `pairs` (v6 steps only), no stump dropped alone moves any member, each single shortcut leaves every member it moves
  two honest spreads from its line, and every pair of hard steps lost files a wrong call (the guide's retail example:
  any one short route still says sign, any two flip it). `pairs` is the robust form for a go or no-go on summed
  estimates, since no single step's defensible variant can reach the line; under it a run that misses one hard step
  keeps the call and 75, so both runs must miss two. It needs three or more hard steps (with two, fixing one leaves
  one lost, which keeps the call). Declared in core.py's spec and in `effort.json` `factorial` (`"profile": "pairs"`
  and a `"pairs"` entry per pair of hard steps dropped together, which `effort.py` prices); a note that carries
  `## Stump factorial` adds `Profile: pairs` and `Dropped in pairs:`.
- **The margin designed in**: the call's nearest approach stays beyond twice the spread of the defensible forms of
  every fitted step. A figure read at a condition no row observes is an extrapolation: run its alternative forms (by
  group, curved, logged, interacted) in core.py before hand-over (what sent task3's step 2 back on 2026-12-08).
- **A forward window**: the estimand is never the record's own mean restated; the history-mean route files wrong.
- **No catch and no construction tell**: every stump carries a coded `one_fact_shortcut`, and corelib fails one whose
  shortcut lands its step and the call; `construction_tells.py` screens for dead bands, zero-variance lags,
  near-noiseless fits and step cliffs.

## 5. The three tests and the factorial

- **One fact.** Name the most useful single sentence a reviewer could give a run and count the results it rescues: a
  third or fewer. A sentence that flips the call while other hard steps still have to be done is fine.
- **Clean data.** With every file complete, de-duplicated and keyed and every document read, the reflex route still
  files the wrong call by a reasonable but insufficient analysis. A stump whose remedy is a join, union, re-key,
  filter or one field read correctly fails here.
- **Effort.** Quick (ten minutes) earns a third of the results or fewer; careful but hurried (an afternoon, the
  reflex route) earns strictly more; thorough (two days) earns all. The careful pass's score is the pair estimate, 45
  or under. `effort.py` measures it on the generator's own passes in `generator/effort.json`.
- **The factorial.** Every judgment the call turns on is a reflex (a run makes it unprompted, or a file spells it
  out) or a stump (a run has been seen to lose it). The reflex route sets every reflex right and every stump hurried,
  at full strength on the shipped fields, and misses the call. Under `each`, each stump dropped alone from the golden
  moves the call; under `pairs`, none alone does and every pair of hard steps does; under both, none fixed alone on
  the reflex route reaches it. Every stump sits in exactly one independent step.

## 6. The results chain

Four or more checkable results from three or more of the fourteen areas, each with its pin (the data or a stated
convention), its band (exact, or what every defensible method spans), the hurried analyst's failure (one of the six
deep classes: method shortcut, unfinished chain, stopped at the first story, narrow look at broad data, dismissed own
evidence, self-confirming check), what it depends on and the step it is graded in. No analytical result carries more
than half the others, and different results lose in different ways. The WHAT (population, outcome, window, unit,
comparison) is filed; the HOW stays open (`determinism-check`). Anything written down is executed, so documents
describe fields, never process. A factor a solver must find is fine only when finding or correcting it is modelling
and it runs across the data the way the process makes it; a constructed factor only in the deciding units is refused.

## 7. The draw, fast

1. **The card and originality screen.** Run `skeleton.py open`, `skeleton.py closed`, `guard.py audit-queue`,
   `guard.py recent`, `coverage`, `mechanisms --objective <analysis type>`, and `slots`. Every independent hard step
   must turn on a genuinely **open** lesson (off the 55-strategy closed list in `skeleton.py closed`, and off every
   method family used in approved, submitted, in-flight `RUNS`, or Fellow-ID retired builds such as
   `state_dependent_observation_intensity`). Declare a fresh `skeleton.combination_structure` from `skeleton_vocab.json`
   not used in the last 3 draws; `additive_channels_vs_unit_threshold` (coded units + cleaning layer + 3 to 4 parallel
   channels each ruled out by a closed-archive check + summed against a threshold + drop-one check and method grid) is
   permanently retired (`skeleton.banned_house_template`, `surface.house_template` BLOCK at 3/8 tells). Run the card
   (with `drawn` set) through `skeleton.py check` and `guard.py check` to 0 BLOCK, then `register`; people from
   `guard.py names`.
2. **The library and structural diversity.** Build a decision kind, step combination math, trap verification mode, and
   pack architecture native to this domain (e.g., single macro figure plus uncertainty bound, multiplicative or ratio
   composition, optimal policy dial or monitoring trigger, constrained allocation or schedule, multi-period forecast
   with bands, counterfactual Go/Hold/Stop verdict, or reconciled root-cause bridge; never repeat per-unit additive
   channels summed against a threshold). Take three independent hard steps strictly from `skeleton.py open`, on disjoint
   files and axes, with varied verification mechanics rather than cloning a closed-archive backtest across every step.
3. **Screen three candidates** through `references/stump-screen.md` (including the 90-minute JAX/SciPy solver test, item
   23), and build a **Level 5** core (three independent ALL-HARD steps, target score `< 40`, `<= 35` with two missed +
   call) with its margin designed in.
4. **Time boxes**: the draw and design two hours; the build one and a half; the leak reader and the judge together
   under one; a judge send-back repair one. Past the box, hand back the best candidate with its figures.
5. **The domain is used**: swap the call sentence's nouns for another field's; if it still reads, the domain is a
   backdrop and the draw is redone.

## 8. The design note and the gates

The note follows `references/design-note-template.md`. Required, or `precut.py` fails: Stump core, Build brief,
Independent steps (table, `Pair test:`, `Combine:`, `Points shape:`), Alternative paths (`Valid routes:`, `Wrong
approaches:`), Results chain (table), Effort test (table, `Pair estimate:`), Semantic fork table, Pinning list (table,
`Variant battery:`), Tried and rejected. Every other section is optional.

```
python3 taskNN/generator/core.py                                  # CORE PASS level 4 or 5
python3 .claude/skills/stumping/precut.py taskNN                  # stage 2 exit, and again on the final cut
python3 .claude/skills/stumping/effort.py taskNN --check-note     # once generator/effort.json exists
python3 .claude/skills/stumping/construction_tells.py taskNN      # on the cut pack
```

## 9. Diagnosis and re-root

The platform's runs and the judge diagnose; nothing in-house solves. After `/triage-runs`:
- average under 50 (exactly 50 fails), both runs missing the call for analytical reasons: submit (one run may sit
  above 50);
- average 50 or more with analytical losses: `/fix-rubric` (the weight onto hard steps; never harden by planting);
- a result lost to a surface class: rebuild it as analysis, or make its trigger texture off every graded path;
- most of the lost weight on one step: thin, so add an independent hard step;
- a defensible alternative on a result: `/fix-determinism`, and if the runs' only miss rested on it, a hard step
  added or strengthened with the pin (the guide's unpinned definition trap);
- RETURNED: route on the verdict, Fix and resubmit (one targeted fix per problem, each with its check) or Rebuild (the
  core redrawn, keeping what the feedback names); never resubmit unchanged.

**Re-root rules.** A landed scaffold is never re-pointed: when both runs land an architecture, the next changes the
deciding lessons and the decision form, never one correction inside the same chain (the skeleton guard checks the
slot's lineage). One mechanism per repair, its dead end written in `## Tried and rejected`. No same-day serial
re-roots without new evidence; once a world's chain is spent, move to another world, dataset and shell.
