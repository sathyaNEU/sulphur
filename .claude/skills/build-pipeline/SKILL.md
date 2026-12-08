---
name: build-pipeline
description: "The stage machine from an assigned Sulfur domain and analysis type to a submitted task: intake, draw, design (precut.py on the results chain), build (effort.py on the generator's passes), the leak reader and judge together, ready for the platform, the two runs triaged result by result with the platform's Holistic Audit v6 replayed beside them, submit. Owns pipeline.json, the stage gates, gates.py (every free gate in one pass), effort per role, the commit points, the run triage and its routes (/fix-determinism, /fix-rubric, a surface trigger rebuilt as analysis, redesign), freeze.py, status.py and re-rooting. Invoked by /build, /triage-runs, /holistic-check, the two fix commands, and when resuming a build in flight."
---

# Build pipeline

Every gate is a script's exit status or a thread's verdict; no thread runs before the free gates pass. A build has two
hands: the **stump architect** designs the core on the strongest model at its highest effort (stages 0 to 2,
`stumping` Part 1d), and the **build** executes the architect's brief in the session's main thread on Opus 5.5 at high
(stages 3 to 5). The other spawned agents exist where isolation is the point (the leak reader and the judge must not
have seen the design; the run triage must not be the designer arguing for its own design). There is no solver round:
difficulty is screened on paper before any code (the stump screen), argued in the note (`precut.py`), computed from
the generator's own passes (`effort.py`) and measured by the platform's two runs; the judge replays the platform's
Holistic Audit v6 (determinism only before the runs, the whole audit on them) and the leak reader checks leaks only.
**`python3 .claude/skills/build-pipeline/gates.py taskNN`** runs every free gate in one pass (precut, effort, tells,
voice-check, leak, figures, stump, containers, guard heart and surface) and prints one summary.

## The stages

| # | Stage | Skills | Gate to leave the stage |
|---|---|---|---|
| 0 | intake | `fingerprint` (`recent`, `coverage`) | the assigned subdomain and analysis type named; the data route chosen (a simulated process or a public source, `dataset-generation` §2); `taskNN` from `status.py new`; `pipeline.json` with `status` `DRAWING` and `"doctrine": "throughout"` |
| 1 | draw (the architect) | `guide-to-prompt`, `stumping`, `fingerprint` (`mechanisms`, `slots`, `check`, `register`, `names`); the stump library `stumping/references/client-examples-2026-12-08.md` | the observation process written and the unobserved part of the decision's quantity named (`stumping` Part 1d); the client's page of 12/07, its Holistic Audit v6 and its closed strategies read (`guidelines/client/guidelines-2026-12-07.md`; `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`; `guidelines/client/learning-modules/overused-strategies-2026-11-21.md`, 45 cards, `stumping` Part 1c) and the three or more independent steps chosen off them, two or more hard, no hard step a closed card's fix; **the stump screen passed on paper** (`stumping/references/stump-screen.md`: five or more candidate traps written, each through the twenty-two tests (zero construction tells and a coded one-fact shortcut among them), the three strongest that open different members kept, the four run routes implemented and landing wrong on both sides of a line) and **proved in `generator/core.py`** (the truth, the golden, the hurried, direct and most rigorous standard routes, the lattice of shortcuts, the referee's scores and the variant battery, ending on `stumping/corelib.py`'s `CORE PASS level 4` or `5` on the v6 rubric with `spec["steps"]` declared, every figure on its step and every stump's `one_fact_shortcut` coded; found by `stumping/references/core-method.md`) before the card is registered; the client's strategies for the domain group read (`stumping/references/sulfur-strategies.md`); the weight and answer shape not leaned on recently; card at PASS or answered WARN against every card and every approved build in the ledger, carrying `answer_shape`, `weight` and `chain_signature`; the results chain sketched (four or more results, three or more areas) with the one-fact test answered; people drawn; commit `DRAWN (taskNN)` |
| 2 | design (the architect) | `stumping` (the results chain, the hidden factor record, the effort test, **the stump factorial, Part 3.3**, **the core, Part 1d**), `determinism-check` (bands, closure), `supplemental-stumping`, `guide-to-prompt` | **`precut.py taskNN` exit 0** (runs `voice-check.py`) with `## Stump core` and `## Build brief` written and `python3 taskNN/generator/core.py` exit 0; its `## Stump factorial` read off core.py: two or more stumps each necessary, none sufficient alone on the reflex route, or the draw dies on paper; **the rubric priced by core.py on the v6 shape** (`supplemental-stumping` Parts 0 and 0b: three or more independent steps, two or more hard, each owning two or more criteria that move with its own stumps only; any two hard steps lost 45 or under, aimed at 35; the reflex route 35 or under; the rigorous standard route and every run route 45 or under; every stump's coded one-fact shortcut failing), the note's `## Independent steps` and `## Alternative paths` written, with the prompt asking for each step's result in the decision's words; every defensible rival on every result run on the clean truth and landing inside its band or ruled out by named data |
| 3 | build (this thread, executing `## Build brief`) | `dataset-generation`, `determinism-check`, `submission-writeup`, `golden-realism`, `reduce-house-fixes`, `leak-check`, `fingerprint` | generator green, every fork asserted, the bar block (`dataset-generation` §7.1, R1 to R7) green; **`effort.py taskNN` exit 0** with the note agreeing; `verify`; two byte-identical builds; the input gates; `metadata.json`; `figures_check.py` exit 0; **`construction_tells.py taskNN` exit 0** (gates.py's `tells` gate: no dead band around a threshold, no zero-variance lag, no deterministic count inequality, no near-noiseless fit, no step cliff); realism sweep; house-fix register; **`audit_containers.py taskNN` exit 0** (`reduce-house-fixes` H1: every container from the house writers, distinct stamps); `leak.py` not LEAK; `guard.py surface` clean and `heart` not BLOCK |
| 4 | check | `leak-check` (reader), `determinism-check` (judge) | both spawned in one message, in the background. Reader: no sentence that hands over a result's step, no helping file, quoted sentences execute to the golden, no fork on any result. Judge (determinism mode: the platform's Holistic Audit v6, Step 0, Part A and Part B, through `determinism-check/holistic.py`; the Alternative Answers / Paths box's valid routes run in code and its wrong approaches' pins checked; every random step's seed stated and the call the same across seeds; each deciding figure derived from the pack before it is compared with the blocks, a fork list of twelve or more run in code, the strongest standard rival computed and refuted by a shipped figure or reported, a pin quoted from the prompt or the data for every decision point that could move the call or NO PIN FOUND, the blocks rebuilt from the Step-by-Step alone; it never prices difficulty): DETERMINISTIC. Every finding fixed in the generator in one pass, stage 3 gates re-run; a FIX_NOW whose fixes only edit the answer blocks (a band, a stated convention, a wording) is not re-judged; re-judge once only when a fix moved a graded figure, the prompt or the pack; the reader re-runs only if a document or the prompt changed. SEND_BACK: the fork closed in the prompt or the pack (`/fix-determinism`) |
| 5 | ready | `fingerprint`, `reduce-house-fixes`, `submission-writeup` | the pre-ship check in the design note, the bar re-read against the built pack (the hidden factor record against the cut data, the effort test against `effort.py`); **every gate re-run on the final cut** (`gates.py taskNN`: `precut.py`, `effort.py`, `construction_tells.py`, `voice-check.py`, `leak.py`, `figures_check.py`, `stump_block_check.py`, `guard.py heart` and `surface`); `target.zip` and the golden ZIP (exactly the requested files) from the final rebuild, cut with each file's own save time; **`audit_containers.py taskNN` exit 0 on those zips**, the last command before the commit; card current; `status` `READY`; commit `READY (taskNN): <the call>` with both zips and `golden/` force-added; the author handed the prompt, the pack, the golden ZIP and the four answer blocks |
| 6 | runs | the author, `/triage-runs` (the `run-triage` agent) | both runs' full text (the two rollouts of the submission) and the generated rubric saved under `runs/`, and `status` `RUNS` the moment both responses are saved; each run's losses mapped result by result and classed, the first wrong step named; each independent step marked made or missed in each run and each run's first break given its v6 label; **the platform's Holistic Audit v6 replayed on the pair beside the triage** (the `determinism-judge` in holistic mode, `runs/holistic_check_v6.md`), its verdict, score and must_fix recorded in `pipeline.json` `holistic` and flagged to the author, nothing fixed on it unless the author says so; **the form's Valid Stump? answer (How is each model stumped?, per hard step the runs missed under its step label: Where it fails, Why it's fair, Why it takes reasoning) written into `submission.md` directly after the Final Recommendation, mandatory, before the scores and whatever the route**, emitted by the generator and checked against the saved runs (`stump_block_check.py taskNN` exit 0, gates.py's `stump` gate); both scores and the average recorded when the platform gives them; the route taken (below) |
| 7 | submit | the author | triage `SUBMIT`; the Reward block filled from `pipeline.json`; the paste in order (Final Recommendation, How is each model stumped? as stage 6 wrote it, Supplementary Questions, Step-by-Step, Alternative Answers / Paths), the `stump` and `steps` gates green; `status` `SUBMITTED`; commit `SUBMITTED (taskNN): <call>, runs <x> and <y>, average <z>`; later `APPROVED` or `RETURNED` from the review |

Back to design: a reader finding a sentence that hands over a result or a fork on one; a FIX_NOW that moves a result's
path; a reader or triage finding one thing carrying most of the results; a `construction_tells.py` FAIL; a coded
one-fact shortcut that lands the call (a catch); a v6 row over its bar (two hard steps lost over 45, the reflex route
over 35, a step without two criteria of its own) on a build it binds; a triage `REDESIGN`; a review return that says
the task hinges on one thing, a factor was planted, or the domain is a backdrop.

## Effort per role

| Role | Where | Model and effort | Why |
|---|---|---|---|
| `stump-architect` (the brain: the core, the card, the note, the brief) | stages 0 to 2 of `/build`; `/draw` in the main thread; design judgments in `/fix-rubric` and `/fix-determinism` | Fable 5.2, xhigh (agent definition; `/draw` frontmatter) | the three or four judgments that stump the review's strongest run decide whether a build is approved; everything after them is execution |
| The build (the body: generator around `core.py`, pack, goldens, blocks, pack repairs) | `/build` from stage 3, `/fix-determinism`, `/fix-rubric` | Opus 5.5, high (skill frontmatter) | it executes an exact brief; it never moves a frozen dial |
| `determinism-judge` (one thread; the platform's Holistic Audit v6: determinism mode about 60 tool calls, holistic mode about 90) | determinism mode at stage 4 and in `/fix-determinism`; holistic mode in `/triage-runs` and `/holistic-check` | Opus 5.5, high (agent definition) | it replays the platform's own QC, whose forks cost a return each (task1, task7, task9, task13, task20, task24, task25); a thread of its own in a workspace that holds only what the audit gets, never the generator, the note, the figures file or the golden; one or two passes a build before the runs, one per saved pair |
| `leak-reader` | stage 4, `/leak-check` | Sonnet 5.5, medium (agent definition) | it reads and answers, it does not reason about method; no leak return on record since it was set |
| `run-triage` | stage 6, `/triage-runs` | Opus 5.5, medium (agent definition) | reading two runs against a rubric |
| `/approve` | author sign-off before upload | medium | mechanical |

**Fable 5.2 is the design's model and no other role's.** Only the `stump-architect` and `/draw` run on it; the
judge, the leak reader and the triage are never spawned on it, by their definition or by a `model` on the `Agent`
call, and a judge resumed for a second pass is resumed on the model its definition names.

A workflow skill's `model` and `effort` (its frontmatter: `/draw`, `/build`, the fix skills) hold for the turn it
runs in; the session's own model answers the next message. An agent's definition holds wherever it is spawned. So
the brain's model is pinned by its agent definition, and a build is continued with `/build resume taskNN`.

## Speed: where a build's time goes, and the rules that keep it short

The platform's two runs are the only measure of difficulty; nothing in-house solves the task. A build's time goes on
the idea, the generator and the gates, in that order of value, so:

- **Start from the decision and the library.** Write the decision as a threshold and its estimate as two to four
  layers (a product or a sum), each owned by a different file, and take the hard steps from the menu of moves in
  `stumping/references/client-examples-2026-12-08.md` (the client's 17 examples) where this world's process produces
  them. The closed strategies page is reference only (the author's ruling of 2026-12-08), so no candidate dies for
  being on it, and `ban.strategy` is a WARN.
- **Kill weak ideas on paper, three candidates, not more.** The stump screen (`stumping/references/stump-screen.md`)
  takes fifteen minutes and runs before the card is registered; an idea that fails a test is dropped there, not after
  a generator, a pack and a review. The first core that clears level 4 (three independent steps, two hard) with its
  margin designed in is the one built: level 5 is a bonus, never a reason to keep drawing.
- **Design the margin in, so the judge has nothing to send back.** The call's nearest approach stays beyond twice the
  spread of the defensible forms of every fitted step. A figure read at a condition no row observes (an extrapolation:
  an hour-0 intercept, a tail, a size the data never reached) is run across its alternative forms in core.py (by
  group, curved, logged, interacted with the other conditions) before hand-over, and every admitted form lands inside
  the band with the call held; task3's step 2 came back from the judge on 2026-12-08 for exactly this. Each step's
  population, outcome, window, unit and comparison are filed the first time, and the fork table is closed before
  hand-over.
- **Time boxes.** The draw and design two hours to `precut.py` exit 0; the build one and a half hours to `gates.py`
  clean; the reader and the judge together under one hour; a repair the judge sends back one hour. A design that
  misses its box hands back its best candidate with figures and what still fails, never another open-ended round.
- **Prove the core before the generator.** `generator/core.py` on the world's arrays (the truth, the golden route,
  each trap's worth, the hurried, direct and most rigorous standard routes against the line, the referee's scores)
  settles the parameters in minutes and is kept: the generator imports it, so the pack and the goldens are written
  once, after the margins hold, and the build cannot drift from them. The same script prices the rubric before any
  ask is written (what a run that loses two hard steps still earns on the v6 shape), so a build that would come back
  from review over the bar dies there and not after two platform rounds.
- **One review pass.** The leak reader and the determinism judge run together, once. The judge in determinism mode
  checks determinism only and never prices difficulty; difficulty is the build's (`precut.py`, `effort.py`, the
  skeleton guard) and the platform's, whose holistic QC the judge replays on the platform's own runs once they are
  saved. A fix that only edits the answer blocks is made and shipped without a second judge.
- **No commit while agents or background jobs are still writing, and nothing left unpushed at hand-back.** A status
  change takes its status commit; work between two statuses is committed under the status `pipeline.json` holds and
  pushed before the session reports to the author (`CLAUDE.md`, Git); `PAUSED` only when the session itself ends
  mid-stage.

## Running the stages

- **Two hands.** The architect returns the note at `precut.py` exit 0 with `## Stump core`, `## Build brief` and
  `generator/core.py`; the build thread re-runs `precut.py` and `core.py` itself before it starts, executes the
  brief and repairs the pack where its context is. Anything that touches the core (a broken assertion on the cut
  pack, a member turned forced, a fork whose closure would name a result's work, a finding that the task is not
  difficult enough) goes back to the architect: resumed while it is alive, spawned again with the note and the
  finding otherwise. The build never widens a margin, files a method or adds an effect to pass a gate. Spawn a fresh
  build agent only when the session is near its context limit, briefed with `pipeline.json`, the design note and the
  finding.
- **Stage 4 spawns `leak-reader` and `determinism-judge` together** (same pack, neither changes it). While they run,
  update the card and write the pre-ship check. Collect both reports, fix everything in one generator pass, rebuild,
  and relay nothing structural until both are in. Where they disagree on what a shipped sentence licenses, the judge
  recomputed and the reader did not, so the judge settles it. In determinism mode the judge's report never reprices
  the effort test and never sends a build back for difficulty.
- **The free gates come first, always:** nothing with a token cost runs on a pack the scripts have not passed.
- **No author checkpoints before READY.** The draw is shown in ten lines and the build carries on; the author can
  stop or redraw at any point, and `/approve` remains for a manual sign-off before upload.

## Stage 6: reading the runs

The platform generates two runs from the prompt and `target.zip` (two rollouts of one submission; it can take more
than twenty minutes), generates the rubric from the prompt and the answer blocks, and grades both. The bar is the
average of the two below 50 (exactly 50 fails, with no borderline band), with the losses analytical. Rollouts are
cheap and the client has loosened its limit on them (the announcement of 2026-11-21: "you should still NOT be
spamming"), so a pair is re-run on an unchanged submission only for a reason written into `pipeline.json`
`runs.history` (a rollout that failed, stopped before the analysis or was cut short), never to draw a lower average;
after any change to the prompt, the pack or the blocks the new pair is the measurement and the old one is history.
`/triage-runs` saves the runs and the rubric under `runs/`, records the scores, and spawns `run-triage`, which maps
where each run lost its points result by result and names the **first** place each run went wrong, classed on the
client's table (`guidelines/client/deep-reasoning.md`, "Reading the runs"). Beside it, the `determinism-judge` replays
the platform's Holistic Audit v6 on the same saved pair (holistic mode; `/holistic-check` runs it alone). That audit
is the QC the platform runs once the two responses are back, and its fail blocks a submission: it maps the independent
steps (C0: each step's figures, hard or not, the pair test, the one-insight sentence), builds its own rubric from its
reproduction on the v6 shape (the recommendation 15, the steps about 75 at 20 to 30 each, instruction following about
10, nothing graded across steps), grades both runs on it against 0.50 with no tolerance, runs the obvious shortcut on
every hard step (Part D), and fails fewer than three independent steps or two hard, one insight, or a mean of 0.50 or
more; it scores 5 for four or more independent steps (or three all hard) and 4 for three, and labels each run's first
break. Its verdict is recorded and flagged, and never changes the route below on its own: fixes wait for the
platform's audit or the author's word. The routes:

| Triage verdict | When | Route |
|---|---|---|
| `SUBMIT` | average under 50, the counterfactual average (surface and formatting losses given back) under 50, the higher-scoring run itself under 50 (the review's gate rests on its single strongest run), no run's first wrong step a surface class, and **each run missed two or more hard steps and the call** for analytical reasons (the client's "only one hard step" is read off the runs: a step both runs made is a reflex by their own evidence) | fill the Reward block, submit, `SUBMITTED` |
| `FIX_DETERMINISM` | a run took a sound method the prompt allows to another answer | `/fix-determinism`; then new runs |
| `SURFACE_RISK` | a run's first wrong step is a missed planted detail, a misread field or clause, a misapplied written procedure, or a formatting slip | the trigger is made texture in the generator (unmissable, or off every graded path); the deep step is untouched; then new runs |
| `FIX_ASKS` | the losses were analytical, and the average or the higher-scoring run is 50 or more because the triage's earned map shows points on figures no stump touches, on figures a lost stump moved inside their bands, or on a step that carries too little of the 75 | `/fix-rubric` (those figures leave the prompt and the blocks, or are replaced by consequences of the lost stumps); then new runs |
| `REDESIGN` | the average 50 or more with the losses on one step, or the only losses were surface, or both runs made every hard step but the same one whatever the average (one hard step left, level 3: the landed steps go to `precedents.json` as reflexes and the architect redraws them) | `## Tried and rejected` line, `status` `DESIGN`, `/build taskNN from 2` |
| `RUBRIC_EDIT` | a generated criterion is clearly wrong or missing and fixing it moves the verdict | the author edits that criterion on the platform and re-runs the evaluation |

**Reading the loss map** (back to stage 2 with this session as designer). Read where each run lost its points, result
by result, against the design note's results chain and effort test:
- losses spread across several results, the two runs losing in different places: the design held; submit;
- each independent step, made or missed in each run (the triage's table): two or more hard steps missed in each run
  is the client's "three or more independent steps, at least two of them hard enough to stump" shown on the runs,
  and the stump answer has an entry under each missed hard step's label; one missed by both and the rest made is one
  hard step (level 3), whatever the average; a step is read on its own
  figure on the run's own inputs (the run's route rebuilt in `core.py` to its filed figures, the run's other lost
  steps then completed on it), never on a band, because two lost steps offset into a right band (task1 arch 7,
  where both responses lost two steps each and the review read one);
- both runs earned a result the note priced as lost: its difficulty was a reflex the careful column should have
  scored Right; rebuild that result around a move beyond it, or replace it with a result from another area;
- most of both runs' lost weight on one result: thinner; add results that need their own work rather than hardening
  that one;
- a result lost to a missed plant, a built-in factor, a misread field or a written procedure: a surface stump on
  that result; rebuild it on real analysis or make its trigger texture off every graded path.

Every run triaged is recorded in the build's `pipeline.json` `runs.history` and `runs/triage.md`. The Sulfur run
record (`stumping/references/sulfur-record.md`) holds the approved builds alone and takes a build's row at its
`APPROVED` commit; it is the evidence the next draw reads first, beside Mark's measured record.

## Commits

Every status change takes its commit: `DRAWN`, `READY`, `SUBMITTED`, `APPROVED`, `RETURNED`, `RESHIPPED`, `PAUSED`,
`RETIRED` (`CLAUDE.md`, Git). Whatever a session did between two statuses is committed as well, under the status
`pipeline.json` holds with what moved (`RUNS (taskNN): <what moved>`), and pushed before the session hands back: the
author reads the work on GitHub, so nothing is left only in the working tree. Each commit stages its paths by name
(never another session's uncommitted files): the task folder,
`.claude/skills/fingerprint/cards/taskNN.json`, the run record row, and from READY on `git add -f taskNN/target.zip
taskNN/golden/ taskNN/golden.zip`. Then `git pull --rebase origin main` and push. The `APPROVED` commit also
writes the build's row in `stumping/references/shipped-ledger.md`, its approved round's row in
`stumping/references/sulfur-record.md` and its entry in `fingerprint/corpus/approved.json`; no other status writes
those three files. A session that stops mid-stage
writes `pipeline.json` with a `resume` line and commits `PAUSED`. A blocker is
never a reason to stop: the session that meets it removes it (a redraw, a re-root into another task type and dataset,
a generator fix) and carries the build on.

## Returned tasks

**Every return re-ships on the regular checks only** (`CLAUDE.md`, the STOP block): the fix in the generator, the
free gates, the determinism judge, the leak check (`leak.py` and the one leak reader) and the duplicate check
(`guard.py heart` and `surface`), then new platform runs and `/triage-runs`. No solver, scored reader or probe is run.

Every repair keeps every free gate (generator checks, `verify`, byte-identical rebuilds, `leak.py`, `guard.py
validate` and `heart`, `voice-check.py` at `.claude/skills/guide-to-prompt/references/voice-check.py`,
`figures_check.py`, `precut.py`) and proves its scope with `freeze.py`. Each attempt gets a `## Tried and rejected`
line, re-cuts both zips, appends to `returned`, sets `status` `READY`, commits `RESHIPPED (taskNN)`, and counts as a
loop against the architecture.

**Before any determinism repair, the fork-is-the-result test** (`/fix-determinism` step 3; `stumping` Part 5): if
the sentence that would close the fork names what a result's work recognises, the fork is that result's difficulty,
and the result is redesigned at stage 2, never pinned. In Mark, pins that fixed population, window, unit or schedule
and named no method turned returns into approvals; pins naming the clock, window or test the
difficulty rode on landed the call on the next round. No approved build was ever
repaired by hardening the asks alone, and a rung stacked above a solved step never held.

**The bar on every rework, before any resume.** The card carries `stump_class: analytical`, `answer_shape`, `weight`
and `chain_signature`, with no official or validated decoy flag; the note passes `precut.py` on the results-chain
contract. A design whose answer turns on one thing (a plant, a field reading, an executed procedure, a replay, a single
fact, a shallow hidden factor or an open reading) is re-rooted at stage 1, never resumed. **A build cut under the
retired single-deep-step design is re-rooted to a results chain before any re-ship**, whatever its runs scored.

## `freeze.py` and `status.py`

- **Pick the mode whose contract matches the repair's scope, and if none matches, say so rather than manufacturing a
  pass.** `--mode determinism` appends any changed Supplementary Questions block to its findings unconditionally, on
  the premise that a determinism repair moves no graded figure, and `--allow` reaches only `figures.json` keys. So a
  determinism finding whose fix changes an asking sentence's unit or an ask's figures cannot be proved by that mode;
  the control there is `--mode rubric` plus a fresh `snapshot` at the repair's end. Editing `freeze.py` or retaking
  the snapshot to clear a mode the repair was always going to fail manufactures a pass on the author's own control:
  record both commands and both outputs instead, and let the author pick.
- `freeze.py snapshot taskNN` before the first edit of a fix; `freeze.py check taskNN --mode determinism` or `--mode
  rubric` after the rebuild. It freezes the Final Recommendation numbers, each Independent step's result line (and the
  Critical Components numbers on a build filed before 2026-12-07), the figures.json keys carrying them, the card's
  stump and driver, the design note's results chain and hidden factor record (the ladder and default path on retired
  builds), and the prompt's call sentence; in determinism mode also every Supplementary Questions number.
- `status.py` prints every Sulfur build with its status and runs; `status.py next` the build to work next (returned,
  paused and in-runs builds first); `status.py new` the next free number (task1 up); `status.py taskNN` one build.

## `pipeline.json`

The one state file in a task folder: where the build is, never why.

```json
{"task": "task1", "status": "BUILD",
 "domain": "<vocab domain key>", "subdomain": "<the assigned Sulfur subdomain>", "objective": "forecasting",
 "stage": 3, "stage_name": "build", "updated": "2026-11-07",
 "doctrine": "throughout",
 "call": "the committed recommendation in one line",
 "chain": "the results in one line: R1 ..., R2 ..., each a checkable result",
 "architecture": 1, "loops": 0,
 "precut": {"exit": 0, "date": ""},
 "leak": {"leak_py": "", "reader": ""},
 "duplicate_check": {"heart": "", "nearest": ""},
 "judge": {"verdict": "", "disposition": "", "report": ""},
 "holistic": [{"date": "", "mode": "holistic", "report": "runs/holistic_check_v6.md", "verdict": "", "score": null,
               "failed_checks": [], "rubric": {"run1": null, "run2": null, "mean": null, "stumped": ""},
               "correctness": "", "determinism": "", "steps": {"independent": null, "hard": null, "labels": "",
               "heaviest_share": null, "largest_item": null}, "first_break": {"run1": "", "run2": ""},
               "must_fix": [], "md5": {}}],
 "paper_pair": null, "effort": {"quick": null, "careful": null, "thorough": null, "largest_hint": ""},
 "runs": {"run1": null, "run2": null, "average": null, "counterfactual_average": null,
          "first_wrong_step": {"run1": "", "run2": ""}, "triage": "", "recorded": "", "history": []},
 "returned": [{"date": "", "source": "triage | review", "repair": "determinism | rubric | surface | design", "commit": ""}],
 "resume": "", "approved": null, "submitted": null,
 "portal": {"status": "", "date": "", "note": ""}}
```

`status` is one of `DRAWING`, `DESIGN`, `BUILD`, `READY`, `RUNS`, `SUBMITTED`, `APPROVED`, `RETURNED`, `PAUSED` (the
session ended mid-stage; never a waiting state), `RETIRED`. `/approve` sets `approved`.

## Resuming

Read `pipeline.json` (`status`, `stage`, `resume`), then the design note's `## Tried and rejected`, then `runs/` if
it exists; re-check that stage's gate before new work. A `RETURNED`, `PAUSED` or `RUNS` build is taken before any new
number, and `status.py next` names it first.

## Re-root and retirement

An architecture is **spent** when a determinism fork can only be closed by naming what a result's work recognises
(the fork-is-the-result test), two triage rounds return `REDESIGN`, or `precut.py` fails twice on the results chain
or the effort test (re-root before any data is cut). A hardening deepens
Layer 2 and never plants; if only a plant would hold, the architecture is spent.

**Re-root:** a new draw at stage 1 in the same client domain and number (the card's `subdomain` is a house task type
under that domain, not its boundary: a re-root may take any of the domain's task types, organisations, instruments and
data, adding files or withholding them), `architecture` incremented, `loops` reset, the old card's lineage saying
spent and why, one line in `## Tried and rejected`, committed `DRAWN`. **One architecture per world:** once a world's
chain is spent the next draw moves to another world, another dataset and another shell (Mark: 251, 249 and 269 each
spent two architectures in one world where one would have; 118, 305 and 273 kept one prompt shell across every re-root
and `guard.py check` now blocks it). **A landed scaffold is never re-pointed:** a re-root, or a level-up a reviewer
asks for in the same world, changes the deciding lessons and the decision form, never one more correction in the same
chain. task4 ran ten architectures and task10 seven, most adding one correction to the same order or commit chain, and
both runs landed every one that ran; the client's templating page sends that pattern back at severity 2. The new
card's `skeleton` is screened against the slot's own lineage (`fingerprint` Part 1b), and a severity 1 or 2 match
there BLOCKs. **No same-day serial re-roots without new evidence**: a re-root needs the runs, the judge or the leak
reader to have killed the version it replaces. A build is **retired** only on the author's word: a `## Retired`
section in the design note, `status` `RETIRED`, every card kept, committed `RETIRED`. A session never proposes
retirement because a design space ran dry: it widens the draw (another task type in the client domain, another
organisation and decision, other instruments, files added or withheld, public data) and keeps drawing, and no screen
brief carries a stop short of a passing core.

## Throughput

The platform's tier sets how many tasks may be open at once (Tier 1 one, Tier 2 three, Tier 3 six, Tier 4 no
limit). While a build waits on its runs (stage 6), the next build may be drawn if the tier allows it. The moment a
build is submitted, the next draw starts on the author's word.
