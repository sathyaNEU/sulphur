---
name: stumping
description: Design where a Sulfur task is hard: judgments on real-looking records (linkage, counting under a filed definition, comparison, at most one estimation step, decision) that a reasonable but insufficient analysis gets wrong even on clean data in three or more independent steps, two or more hard, proved in generator/core.py through corelib.py, priced on the v6 rubric with effort.py and precedents.json, and written into the design note precut.py reads. Use when drawing, designing, hardening or re-rooting a build, screening a stump, or writing the results chain, the effort test or the stump core.
---

# Stumping

Where a task is hard, proved on paper before any pack exists. The bar, the banned family and the standing rules are
in `CLAUDE.md`; the spec is `guidelines/client/guidelines-2026-12-07.md` with its in-task check
`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`. References: the stump library
`references/client-examples-2026-12-08.md` (the client's 17 examples, move by move), `references/stump-screen.md`,
`references/core-method.md`, `references/design-note-template.md`, `references/closed-recipes.md` (what comes back as a duplicate), `references/precedents.json` (where runs lose, what
they do by reflex), `references/shipped-ledger.md` and `references/sulfur-record.md` (approvals, measured rounds). No
solver runs on any build: the platform's two runs measure, and `core.py`, `corelib.py`, `effort.py` are arithmetic.

## 1. A stump is a judgment on real-looking records

The client's test: the solver cleans every file and reads every document correctly, and a reasonable but
insufficient analysis still reaches the wrong answer. The reviewers' rule of 2026-12-19 adds how: real records with
their own mess, steps of different kinds, at most one estimation step (`references/closed-recipes.md`).

- **Steps of different kinds.** Each step is one kind of work. Three or more steps take at least two kinds (three
  preferred), and at most one is `estimate`:
  - `link`: link or reconcile records across sources that disagree (entity linkage with no shared key, a grain or
    basis mismatch, a coverage denominator, an account that must close).
  - `count`: a definition or rule in a shipped document changes how a quantity is counted, and applying it to the
    records takes analysis (a dwelling that changed use mid-year, a filing late against a statutory date, a storm the
    sampler missed). If, once the sentence is read, the count is one filter, it is data semantics, not a step.
  - `compare`: attribution or a causal comparison (a comparison site touched by its own change, a mix shift, groups
    that move in opposite directions when pooled, a non-random audit read as a random one).
  - `estimate`: the one estimation step, its method following from how the process works (a rating curve rebuilt
    after a rerate, a lag gross-up from the filing calendar). Never a named advanced method recovering a parameter
    the generator planted, and never a model chosen by a contest on fit.
  - `decide`: a projection, trade-off or schedule that turns on the records (a cost curve, a capacity, a sequence).
- **Real analysis gets it right; a reasonable but insufficient analysis gets it wrong.** The insufficient analyses
  are the ones careful analysts actually ship: the exact-key join that drops or doubles the units the decision counts;
  the face-value total from a record that could not see part of the period; a before-and-after with no comparison, or
  with one touched by its own change; the pooled figure over groups moving apart; the field's headline definition where
  the filed one differs on the deciding records; the history extrapolated across a break the records date.
- **Naming it does not solve it.** Told the issue in one sentence, the step still needs several dependent inferences
  on the records (find which units, rebuild what the record missed, check it against a second source), so one
  sentence of help leaves most of the work. A fix complete once named (one gross-up share, a filter, a join, a re-key)
  is a demanding step at most.
- **The difficulty is in the data, not in a formula.** Every pack is generated locally as one coupled simulation of
  the operation, modelled on a named real release and calibrated to real magnitudes (`dataset-generation`), whose
  records are made the way the real ones are. Each step's deciding fact is a consequence of how the records were made (who recorded what,
  when, by which route, what each could not see), visible across many units and files. No outcome column is written
  from a formula a step's method then recovers (the client's question 1 of 2026-12-17).
- **Never a planted thing**, a decoy, a hidden subgroup, a constructed confounder, or a rule or field to read
  correctly (the banned family, `CLAUDE.md`). An incumbent figure (the right computation of a shallower quantity) may
  be priced on the golden's footing; a number simply wrong never ships.
- **Never a closed recipe** (`references/closed-recipes.md`): the note's `## Solving path` writes the path in the
  reviewers' words and shows it is not one, and `precut.py` fails a note where two or more steps rest on a named
  advanced estimator. A saturated setting is closed whatever its steps.
- **Different axes.** The hard steps sit on different axes (who, what, when, against, unit: `core-method.md`) in
  different records, so no single sentence names two of them. Invent from this dataset's own process; never an
  example's chain, a library move copied, or a structure already on file.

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
  a frontier 90-minute JAX/SciPy run cracks one hard step unprompted, missing the other two plus the call still lands at
  **35 (< 40 PASS)**. Level 4 (only two hard steps) leaves zero safety margin if one hard step is cracked (`60 >= 50`
  FAIL). Every hard step must pass the 90-minute JAX/SciPy solver test (`references/stump-screen.md`): pure 1D/2D
  curve-fitting, saturation NLS, explicit-formula mixture MLE, or clean single-table survival MLE (`R113-R127`) are
  **reflexes**, not hard steps. One hard step is level 3 and goes back.

## 3. The opponent, and where it loses

The opponent is the strongest careful run, though the bar is the pair's average and both runs missing the call (the
review guide's accepted FX pair ran 52 and 34). It reads every file and document and executes any sentence that names
a step; runs the hygiene battery; runs the field's textbook method (the
whole chain when the pack ships its ingredients); models any pattern one plot or group-by of one file shows; holds
out, back-tests and bootstraps; builds the most rigorous standard design the pack affords with a placebo and an
interval; and reproduces every count. A result whose only difficulty is one of those moves is earned by the runs.

**The six places the runs lose** (ids in `references/precedents.json`):
1. The split seen and dropped before the decision: the pooled figure decides (L09 to L12, L24, L25).
2. The assumption named and waved through, made false by the world's process and testable from another file at
   another grain (N01 to N19, N49 to N51).
3. Units selected by the outcome's own history, priced at population rates (L13, L14).
4. A response assumed smooth instead of measured, and the marginal unit missed (L15, L17).
5. The unit's own gain priced where the system's net decides (L16).
6. A shallow path that passes its own checks, refuted only by a check of another kind (L26 to L31, L37).
Two more recorded losses: a constant held where the target leaves the data's support (L39 to L42), and the retreat,
deferring where a bridge has to be built (L43, L44, L53); so the prompt asks for a committed figure. On the client's
17 examples the runs lost one move short of fitting (L56 to L67, L72 to L113). On the review guide's two accepted
examples they took the short route on structure the data showed (L114 to L119): a comparison already trending used
as plain controls, a low-season trial carried flat to a year, own-price elasticities on a joint price rise, a coarser
grain defended as the honest record, a same-day clock, and a right seasonal fit set aside on a prompt sentence that
governs another quantity.

**Open dimensions**, the freshest ground (`skeleton.py open` lists lessons no accepted task teaches):
- conservation and balance: an account that must close, whose residual is the quantity wanted;
- changing structure: membership, terms or a hierarchy that moved over the history, rebuilt from the dated record;
- non-additive quantities: a coincident peak, a quantile or a ratio of sums, computed on the joint path;
- position on a network: the same load acts differently by where the unit sits;
- hidden state: a stock, queue, charge or backlog no record holds, rebuilt from its flows and rules;
- a recording algorithm to invert: the stored value is an algorithm's output, inverted with each unit's own state;
- tangled recording effects: two or more recording conditions tangled with each other and with who the units are,
  separated only in a joint fit and proved on a signal the conditions cannot move.
Warehouse structures seed them (a type 2 history, a snapshot's length bias, censored milestones, a go-live's left
truncation, late facts). A dimension prices a result only where the hurried route passes its own checks there.

**Precedents.** `effort.py` prices a careful-column loss only where `effort.json` cites a precedent of the right class
(a `loss` or `named_assumption` matching the result's hurried class); an uncited cell is graded Right, because paper
estimates came back 40 to 60 points high. A precedent comes only from a run's own text or a client page and transfers
only with its condition (no validation handle, no easier route); what a platform run does unprompted is a reflex.

## 4. The core, proved before any pack exists

The stump architect (`.claude/agents/stump-architect.md`, or `/draw`) proves the core in `generator/core.py`, ending
on `sys.exit(corelib.run(spec))`: `corelib.py` grades it `CORE PASS level 5`, `level 4` or `CORE FAIL` and prices
every route on the v6 rubric; `precut.py` runs it. Nothing in the note is typed that core.py did not print. The build
executes the note's `## Build brief` and moves nothing in it; a cut pack that breaks a core assertion goes back to the
architect. The core holds:
- **A quantity no single record holds**: each step's figure is assembled, linked, measured or compared across
  records a real process made, with different blind spots. Never a parameter one file's outcome column was written
  from.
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
- **The stump is a judgment the run must make**, whose easy default (an exact-key join, the face value, the pooled
  figure, the uncontaminated-looking comparison, the headline definition, today's level) the world's process makes
  false across many units, shown false only by evidence in another file.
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

1. **The card.** `guard.py recent`, `coverage`, `mechanisms --objective <analysis type>` and `slots`;
   `skeleton.py lessons --min 2` (a lesson already taught twice never decides the chain); the card's skeleton
   (decision form, lessons with the deciding one first, detection, moves, file roles, answer pattern) through
   `skeleton.py check` to no BLOCK; `guard.py check`, then `register`; people from `guard.py names`.
2. **The steps.** Start from the records (the real release they are modelled on, `dataset-generation`), then the
   decision. Pick three or more
   steps of different kinds (section 1), each where this world's records produce it, each on its own files. The
   decision's form comes from the decision's own unit (a schedule, a policy choice, a bridge, a flagged set, a
   forecast path), never a substitution of three results into a filed tier table (`closed-recipes.md`).
3. **Write the solving path** in the reviewers' words (`## Solving path`) and run the send-back reviewer
   (`.claude/agents/send-back-reviewer.md`) on it before any core is coded; a REVISE or RETURN redraws.
4. **Screen three candidates** through `references/stump-screen.md` (including the 90-minute JAX/SciPy solver test, item
   23), and build a **Level 5** core (three independent ALL-HARD steps, target score `< 40`, `<= 35` with two missed +
   call) with its margin designed in.
5. **Time boxes**: the draw and design two hours; the build one and a half; the leak reader and the judge together
   under one; a judge send-back repair one. Past the box, hand back the best candidate with its figures.
6. **The domain is used**: swap the call sentence's nouns for another field's; if it still reads, the domain is a
   backdrop and the draw is redone.

## 8. The design note and the gates

The note follows `references/design-note-template.md`. Required, or `precut.py` fails: Stump core, Build brief,
Independent steps (table, `Pair test:`, `Combine:`, `Points shape:`), Solving path (`Reviewer paragraph:`, the
work-kind table, `Data origin:`, the screen lines, `Send-back reviewer:` CLEAR), Alternative paths (`Valid routes:`, `Wrong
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
