---
name: holistic-check
description: Replay the platform's Holistic Audit v6 in-house through the determinism-judge, in holistic mode on a build whose two platform responses are saved (correctness, determinism, the step map, its own rubric grading both runs against 0.50, the independent-steps test) or, with "determinism", the pre-platform pass (Step 0, Part A and Part B). Records the predicted verdict, score and must_fix list in pipeline.json and flags them to the author; fixes nothing.
argument-hint: taskNN [determinism]
effort: medium
---

# /holistic-check

The platform runs its Holistic Audit v6 once the two responses are back, and a fail blocks the submission. This
command runs the same audit here first, on the same inputs, through one `determinism-judge` that follows the client's
text word for word. It licenses that one pass. No solver runs here.

1. **Inputs.** The build in `$ARGUMENTS` has `prompt.txt`, `target.zip` and the four answer blocks in `submission.md`.
   Holistic mode also needs both responses (`runs/run1.md` and `runs/run2.md`, or the pair `pipeline.json`
   `runs.files` names) and, where the author has them, each run's files under `runs/run1_files/` and
   `runs/run2_files/` (named after the response file); without them each run is graded from its response alone. A
   missing response: ask once and stop. With `determinism`, no runs are needed.
2. **Check before spending the pass**: `python3 .claude/skills/determinism-check/holistic.py taskNN --check` (add
   `--mode determinism` for the pre-platform pass). A non-zero exit stops here with its line. A WARN that
   `pipeline.json` does not record the prompt's rewrite goes into the report: the audit reads `prompt.txt`, so if the
   uploaded prompt differs, the author says so and the pass runs again on it.
3. **Spawn one `determinism-judge`** (its definition sets the model and effort) with the absolute task folder and the
   mode, and nothing else.
4. **Record it.** Read the report (`runs/holistic_check_v6.md` or `determinism_check_report.md`, each `_pass<n>`
   beside an earlier one) and append one entry to `pipeline.json` `holistic`: `date`, `mode`, `report`, `verdict`,
   `score`, `failed_checks`, `rubric` (`run1`, `run2`, `mean`, `stumped`), `correctness`, `determinism`, `steps`
   (`independent`, `hard`, `labels`, `heaviest_share`, `largest_item`), `first_break` (`run1`, `run2`), `must_fix`
   and the md5s of `prompt.txt`, `target.zip` and `submission.md` from the report's opening line. Where
   `runs/triage.md` exists, say in one line each where the two disagree.
5. **Nothing is fixed on it.** Fixes wait for the platform's audit or the author's word, and the answer blocks stay
   byte-identical. Flag to the author, on top of the hand-over: a failed audit with its must_fix list and `Routes:`
   line; a mean from 0.45 up (one rollout from failing); fewer than three independent steps or two hard; a step share
   over 30 or an item at 20 or more; a one-insight sentence with half the points behind it; two runs failing only one
   step's items; a hard step read as a catch or a construction tell.
6. **Commit and push** the report and `pipeline.json`, staged by name, under the build's status:
   `RUNS (taskNN): in-house Holistic Audit v6 <passed | failed>, score <n>` (`CLAUDE.md`, Git).

**Report:** the audit's five-line summary, the score and failed checks, the must_fix list, the feedback with its
rubric table, the `Routes:` line, and where the audit and the triage disagree.
