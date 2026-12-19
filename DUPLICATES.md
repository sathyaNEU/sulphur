# Why the December builds came back as duplicates

Written 2026-12-19 from the six send-backs of that day (`guidelines/client/send-backs-2026-12-19.md`, verbatim) and
the git history. Read it before any draw or rebuild, in either tool. Every one of the six passed Stumped,
Determinism and Solution and failed Duplicate: the runs were stumped and the tasks still came back, so the problem is
how the tasks were made, not how hard they were.

## The one recipe the reviewers keep returning

In the reviewers' own words: "generated records with one hidden structure per stream, a contest on fit that picks
it, then the streams combined against a line or into a ranking. Changing the setting or the estimators does not make
a new task." Spelled out, a build is this recipe when all of these hold:

1. A governing document (charter, schedule, resolution, AMP) files tiers, gates or a value formula.
2. Three steps each run on their own generated export (a panel, a log, a series), disjoint from each other.
3. In each step the textbook estimator is "wrong" and one named advanced method (GMM, ICA, LiNGAM, prior-shift EM,
   dynamic RE logit, g-computation, simplex unmixing, tomography, ICP, copulas) recovers a parameter the generator
   planted, often won on a likelihood ratio, a holdout score or a diagnostic.
4. The three results are substituted into the document's formula to pick a tier, pass a gate, or rank candidates.
5. The data carry generator signs: round row counts (10,000, 6,000 per arm, 48000 audits), exact baselines (380.0 t,
   420.0 thousand dwellings), parameters next to exact round values (0.4965 against 0.5), continuous hourly grids
   with no gaps.

Any build with points 2 to 4 is returned, whatever the domain, data, estimators, formula or number of streams.
A second, separate reason: a setting the dataset already holds many times (a distribution utility splitting a
reliability budget by benefit-cost is in the dataset five times; task22 was the sixth).

## What the reviewer saw across our portfolio

The reviewer's own analysis (`guidelines/client/send-backs-2026-12-19.md`, end): "The issue isn't resemblance to
other fellows' tasks. The tasks resemble each other." Template B (a charter PDF, three generated streams each solved by
a named method recovering a planted value, plugged into the charter's formula against tiers) covers f8e700dc,
2d026b3c, e10c0e38, 5f7affd1, 2b769a92, fac646a6 and 18327116; Template A (clean the data, three channels feeding a
threshold per unit) covers c6f70dbb and eb2d6d23, whose deciding step repeats 305bc17c. The giveaways the reviewer
listed: version labels and harness script names seen in a screenshot; weather as standardised indices; fake ISINs;
settlements dated 2027; date formats mixed on purpose; round row counts; invented authors; files dated after
submission (ag_task2's pack carries records to 2026-12-28 and a file modified 2026-12-22, for a task submitted
2026-12-17); blank golden metadata; and one package layout everywhere, with two to four distractors the charter
itself declares out of scope.

## Which builds carry it

| Build | Portal | Status | What it is |
|---|---|---|---|
| task4 | f8e700dc | returned 12-17 | the recipe (the reviewers' reference case) |
| ag_task13, ag_task4, ag_task15 | 2d026b3c, 5f7affd1, e10c0e38 | returned 12-19 | the recipe, each compared to f8e700dc |
| task23, ag_task2 | 2b769a92, fac646a6 | returned 12-19, formal warning | the recipe, compared to task6 and to each other |
| task22 | 18327116 | returned 12-19 | the recipe plus a saturated setting |
| ag_task1, task33 | eb2d6d23, c6f70dbb | returned 12-13 | the Gen-1 form (coded units, parallel additive channels against a line) plus a reused lesson |
| task6, task34, task38, task39, ag_task10, ag_task5 | approved | approved, now closed | the recipe; 34 and 38 were approved one time with the template retired |

The approved six stay in the ledger because they are in the dataset: they are what a new build is compared against,
and their recipe is closed to us.

## How the harness produced it

1. **The stump definition.** The rulebook said "every hard step is a method or estimator choice" and "each needing
   its own fitted estimator". Read literally, three hard steps means three estimator tricks, and the generator plants
   the parameter each trick recovers.
2. **The approved list taught the wrong lesson.** After the switch, builds of the recipe were approved (task6,
   task34, task38, task39, ag_task10, ag_task5), so the recipe looked endorsed. Three builds that were later sent back
   (task22, task23, ag_task2) were written into `shipped-ledger.md` and `approved.json` as approved, so the guard
   treated the recipe as the house standard. The client's ruling of 12-13 had already said "any task that reuses this
   structure will be returned".
3. **The gates checked words, not the solving path.** `guard.py`, `skeleton.py`, `template_check.py`,
   `portfolio_audit.py` and the duplicate-auditor compared slugs, vocabulary and self-declared enums (`step_kinds`,
   `combination_structure`). The architect that wrote the task also declared those enums, so a renamed estimator, an
   estimator step labelled "measurement judgment", or a new noun cleared every gate. Every returned build carried
   `duplicate-auditor: UNIQUE`.
4. **Rebuilds kept the path.** When a build came back, the data, setting or estimator was swapped and the three
   streams and the tier substitution stayed (ag_task13's third point says this directly).
5. **The data were drawn from formulas.** Disjoint generators, each writing an outcome column from the formula its
   step's method recovers. That is the client's 12-17 test ("Did I generate the data the answer depends on, using a
   formula I chose?") answered yes.
6. **The reflex list became a menu.** `precedents.json` grew to R308, mostly estimators a run cracked, and the
   library of moves pointed draws to the next, more exotic estimator rather than to a different kind of work.
7. **The world was set in the future.** The house convention dated every world in FY2027 to FY2029, so the
   records themselves ran past the submission date, and the governing document listed the distractors as excluded.
   Both read as a story written around the answer.
8. **No setting check.** Nothing recorded which settings the client's dataset already holds, so a sixth
   reliability-budget task was drawn.

## What changed (2026-12-19)

- `.claude/` is Claude Code's own harness again, restored to the light Claude-era skills of 2026-12-11. It is a
  separate directory, not a link. `.agents/` is Antigravity's copy, kept as it was (now a real copy with its own
  `RULEBOOK.md`, not a link).
- Antigravity's gate files are gone from `.claude/` (`portfolio_audit.py`, `template_check.py`, the
  duplicate-auditor agent and their corpora). They checked words, not recipes.
- `CLAUDE.md` defines a stump as a judgment on real-looking records: steps of different kinds, at most one
  estimation step, and that one following from how the process works.
- `stumping/references/closed-recipes.md` records the returned recipe and the saturated settings. Every draw writes
  its solving path the way a reviewer would and shows it is not that recipe.
- The new `send-back-reviewer` agent plays the client's duplicate reviewer cold. It sees the verbatim send-backs, the
  approved ledger and the candidate's steps, and none of the harness's vocabulary. It runs at the draw and before
  upload.
- `dataset-generation` carries `realism_scan.py`, which fails a pack on generator signs (round row counts, exact
  baselines, gapless clocks, uniform per-unit counts). Packs are generated locally, never downloaded, each modelled on
  a named real release (its formats, codes, flags and revisions) and calibrated to real magnitudes.
- The world's present is the build date or earlier; nothing shipped carries a version label or harness name; identifiers
  carry valid check digits; golden files carry their analyst and date; no document names a distractor as excluded.
  `realism_scan.py` checks each of these mechanically.
- `shipped-ledger.md` and `approved.json` hold the approved builds only: 457, 2, 14, 20, 9, 26, ag_task10,
  ag_task5, 39, 38, 34, 6.
