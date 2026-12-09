---
name: triage-runs
description: After the platform's two runs, save both responses and set RUNS, have run-triage map each run's losses result by result while the determinism-judge replays the Holistic Audit v6 on the pair, write the Valid Stump? answer (How is each model stumped?) into submission.md directly after the Final Recommendation, record both scores, and route the build (submit, fix determinism, fix the asks, rebuild a surface trigger, redesign).
argument-hint: taskNN [the two scores, or nothing if runs/rubric.md carries them]
effort: medium
---

# /triage-runs

The build in `$ARGUMENTS` is on the platform and its two runs are back. Invoke `build-pipeline` first. No solver runs
here: the platform's two runs are the only evidence.

1. **Save the evidence verbatim**: the responses as `runs/run1.md` and `runs/run2.md`, the rubric (criteria, weights,
   each run's pass or fail) as `runs/rubric.md`, each run's files where offered in `runs/run1_files/` and
   `run2_files/`; an earlier cut's pair is archived first. Missing a response: ask once and stop; scores: ask, go on.
2. **Record the pair**, then the scores when given, in `pipeline.json` `runs`, and set `status` `RUNS` the moment both
   responses are saved (the `stump` gate binds from there). The bar is an average under 50; exactly 50 fails. A pair
   is re-run only for a reason written into `runs.history`, never to draw a lower average.
3. **Spawn two agents in one message, in the background**, each with the absolute task folder: `run-triage` (writes
   `runs/triage.md`) and the `determinism-judge` in holistic mode (writes `runs/holistic_check_v6.md`). This command
   licenses both. First `python3 .claude/skills/determinism-check/holistic.py taskNN --check` must exit 0.
4. **Read both against the design note.** Losses where the `## Effort test` priced them are the design working; a
   result a run earned that was priced lost is a reflex (its line goes to `precedents.json`). The pair should average
   under 50 with both runs missing the call for analytical reasons; one run above 50 is fine when the average holds
   (the review guide's FX pair ran 52 and 34). Record the audit in `pipeline.json` `holistic` (the entry `/holistic-check` gives)
   and say in one line each where it and the triage disagree. Nothing is fixed on the in-house audit: a failed one
   goes on top of the hand-over with its must_fix list and `Routes:` line, and the author decides.
5. **Write the stump answer into `submission.md` now**, mandatory, before the scores and whatever the route:
   `## How is each model stumped?` directly after `## Final Recommendation`, from the triage's draft, per hard step
   missed under its `Independent step N` label, with **Where it fails**, **Why it's fair** and **Why it takes
   reasoning** from the responses' own text (`submission-writeup`). Emit it from the generator, every figure and quote
   asserted against the saved runs and `figures.json`, and rebuild the blocks only; then
   `python3 .claude/skills/submission-writeup/stump_block_check.py taskNN` exits 0 before anything is handed over.
6. **Route** on the verdict. `SUBMIT`: the paste in order (Final Recommendation, the stump answer, Supplementary
   Questions, Step-by-Step, Alternative Answers / Paths) with the Reward block filled; once the author confirms, set
   `SUBMITTED` and commit `SUBMITTED (taskNN): <call>, runs <x> and <y>, average <z>`. `FIX_DETERMINISM`:
   `/fix-determinism taskNN <the run's method and why it is defensible>`. `SURFACE_RISK`: the named trigger rebuilt
   as analysis or made texture in the generator, the free gates re-run, the pack re-cut, new runs. `FIX_ASKS`:
   `/fix-rubric taskNN`. `REDESIGN`: a `## Tried and rejected` line, `status` `DESIGN`, `/build taskNN from 2`.
   `RUBRIC_EDIT`: the criterion and its corrected text to the author, who re-runs the evaluation; then run this again.
7. **Record the lesson** (the spread, the classes, the scores, the route) in `runs.history`, and commit and push under
   the build's status (`CLAUDE.md`, Git).

**Report:** both scores and the average (or that they are owed), the counterfactual average, each run's losses and
first wrong step (class and v6 label), each independent step made or missed, the audit's five-line summary, score and
must_fix list (and where it disagrees), the stump answer with the `stump` gate's verdict, and the route.
