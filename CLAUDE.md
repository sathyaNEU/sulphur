# Project Sulfur task builds

Every `taskNN/` folder is one deterministic analytical task: `prompt.txt`, the input pack under `target/` (shipped as
`target.zip`), the golden deliverables under `golden/` (one golden ZIP), the answer blocks in `submission.md`, and
after the platform runs, `runs/`. The goal is one thing: tasks that clear the bar on the first submission and survive
the project lead's review, because the runs lose two or more independent hard steps, and the call they feed, for
analytical reasons, and that the client does not return as a duplicate. Keep this harness light: the rules below, the
skills for procedure, nothing else.

**Read `DUPLICATES.md` before any draw.** Six builds came back on 2026-12-19 with Stumped, Determinism and Solution
all passed and Duplicate failed: generated streams, one planted identification each, won by a named method, substituted
into a tier or a ranking. A stumped task that repeats that recipe is worth nothing.

## STOP: no solver

No in-house solver runs on any build under any name (no scored reader, no probe, no "cold" reader that solves the
prompt). Difficulty is argued on paper (`generator/core.py` on `corelib.py`, `precut.py`) and computed by `effort.py`
from the generator's own golden and hurried methods (arithmetic, nothing reads the prompt); it is measured only by the
platform's response (single-response default: Response 1 only; no Run 2). The leak reader reads the pack for leaks and
never solves it. The determinism judge replays the client's Holistic Audit v6: determinism mode (Step 0, Parts A and B)
before the platform run, holistic mode once Response 1 is saved (grading Run 1 alone under the v6 No-output rule when
no Run 2 exists).

## The client's bar (the spec of 2026-12-07, the rulings of 2026-12-13, 12-17 and 12-19)

Client text, which wins over any skill: the six send-backs of 2026-12-19 verbatim
(`guidelines/client/send-backs-2026-12-19.md`), `anti-templating-audit-2026-12-13.md`, `planted-model-races-2026-12-17.md`,
`overused-stumping-strategies-2026-12-11.md`, `guidelines/client/guidelines-2026-12-07.md`,
`batch-5-announcement-2026-12-07.md`, `deep-reasoning-2026-12-07.md`, `quality-checks/holistic-audit-v6-2026-12-07.md`,
`quality-checks/input-files-2026-12-07.md`, `project-lead-review-2026-11-09.md`, and `review-guide-2026-12-08.md` (how
the review reads a task, the pre-submit checklist, why tasks come back). **The example sources** are the handbook
export `guidelines/client/examples-and-prompts-2026-12-08.md` (17 end-to-end examples, example prompts by domain
group) and the review guide's two accepted examples (FX hedges, retail media), learned in
`.claude/skills/stumping/references/client-examples-2026-12-08.md` (depth calibration only: learn how deep a step
goes, never copy a move, a chain or a shape).

- **The bar:** Response 1 scores below 50 per cent (or the pair average below 50 when two responses exist; exactly 50
  fails) and misses the call for an analytical reason across two or more hard steps, not a misread. Build to 35 on
  paper against the strongest careful run.
- **Depth:** one main recommendation fed by three or more independent steps, two or more of them hard. Independent is
  the pair test: a realistic solver gets one wrong and the other right; a step that needs another's result is part of
  it. Each step is a different analysis on different evidence (its own files); two steps that look at one pattern
  from two sides are one step; lookups, counts and stated procedures are not steps; every step, the lighter one too,
  has its own short route that goes wrong, with its figure. Level 4 is three steps with two hard; level 5 is three all
  hard, or four or more; one hard step is level 3 and goes back. On the reviewers' even split a fourth step leaves two
  misses and the call at 47 to 48 and a fifth at 55, so add steps only where declared shares carry the hard ones.
  Level 4 built fast beats level 5 drawn slowly.
- **Why tasks come back** (the guide's first drop under 12-07): 49 per cent an unpinned definition or a figure that
  does not reproduce, 34 the runs reach the call, 9 a repeat, 6 the package, 3 a one-thing flip. Every send-back opens
  Fix and resubmit (one targeted fix per problem) or Rebuild (the core; keep what it names). A resubmission with no
  changes comes back the same. The unpinned definition trap: if the runs missed only on a reading never pinned,
  pinning it removes the miss, so the fix pins it and adds or strengthens a hard step, or it is a Rebuild.
- **A hard step** takes real analysis that a careful analyst can get wrong by a reasonable but insufficient method
  even once told where to look. A count, dedup, join, format, a rule the documents spell out or a restated figure is
  never hard; a planted or hidden fact counts once at most; two catches side by side are not two hard steps.
- **No single insight:** if one sentence of hint makes the rest routine, the task goes back. The one-fact test (the
  best sentence rescues a third of the results or fewer), the clean-data test (perfectly cleaned files and every
  instruction read still allow the wrong answer by a reasonable analysis) and the effort test (ten minutes, an
  afternoon and two days each score clearly higher) hold on every hard step.
- **The rubric (v6 shape):** the recommendation 15 (the call only); the independent steps about 75, each 20 to 30,
  never above 30; instruction following and small asks about 10, assumed passed. No item at 20 or more, no penalty
  items, nothing graded across steps, no follow-through credit; a Combine figure that needs two steps is not graded. A
  band is at least 3 per cent each side or the defensible variants' spread. So a run that misses one step keeps 60 to
  75, and it must miss two steps and the call to land under 50.
- **Paper gates** (`corelib.py` at design, `effort.py` on the cut pack): any two hard steps lost earn 45 or under (aim
  35), the reflex route 35 or under, the rigorous standard route and every run route 45 or under.
- **Every hard step reachable** from the prompt, data and documents; no unstated conventions (the business definition
  is pinned, never the method); the prompt never points the other way; every random step seeded (the seed stated in
  the blocks) and the call the same across seeds.
- **Every definition the call depends on is pinned** in the prompt or a shipped file, the business meaning and never
  the method: the decision rule and its test, the population the golden prices (never a group it recounts), the basis
  and window, what each quantity means, how the results combine, cost and price conventions and exclusions. No shipped
  document sets up a model-selection contest (holdout RMSE, MAPE or Brier, BIC, cross-validation, a diagnostic-test
  winner): that is the planted model race of 2026-12-17. A
  second defensible recommendation means a pin is missing. Every figure the blocks claim, a shortcut's included,
  reproduces from the shipped files.
- **Only tasks in this spec are approved:** every build not APPROVED or RETIRED is re-rooted to it before any upload
  or re-ship (the gates refuse it until it is).
- **The Holistic Audit v6** fails a figure that does not reproduce, a decision that is not robust (an alternative
  that changes the call with no quoted pin, a defensible variant across the line, a prompt instruction the golden
  departs from), fewer than three independent steps or two hard ones, one insight (a step above 30, an item at 20 or
  more, one sentence that makes the rest routine), or a mean of 0.50 or more. Part D runs each hard step's obvious
  shortcut in code: a step whose shortcut lands its band is not hard.

## What a stump is: a judgment on real-looking records

- **The client's test.** The solver cleans every file and reads every document correctly, and a reasonable but
  insufficient analysis still reaches the wrong answer. Real analysis gets it right on the same records.
- **Steps of different kinds** (`stumping` section 1). Each independent step is one kind of work: `link` (records
  across sources that disagree: linkage with no shared key, a basis or grain mismatch, a coverage denominator, an
  account that must close), `count` (a filed definition changes how a quantity is counted, and applying it to the
  records takes analysis), `compare` (attribution or a causal comparison: a comparison touched by its own change, a
  mix shift, groups moving apart, a non-random audit read as random), `estimate` (a model whose form follows from how
  the process works) and `decide` (a projection, schedule or trade-off on the records). Three or more steps, two or
  more kinds (three preferred), **at most one `estimate`**, and never a named advanced method recovering a parameter
  the generator planted.
- **The insufficient analyses careful runs ship**: the exact-key join that drops or doubles the units the decision
  counts; a total read from a record that could not see part of the period; a before-and-after with no comparison, or
  one touched by its own change; the pooled figure over groups moving apart; the headline definition where the filed
  one differs on the deciding records; the history extrapolated across a break the records date. Told the issue in one
  sentence, the step still needs several dependent inferences on the records.
- **The difficulty is in the data, not in a formula.** Every pack is generated locally (nothing downloaded), as one
  coupled simulation of the operation modelled on a named real release and calibrated to real magnitudes, whose
  records are made the way the real ones are. No outcome column is written
  from the form a step's golden fits ("Did I generate the data the answer depends on, using a formula I chose?").
- **Never a planted thing:** no decoy, hidden subgroup, constructed confounder, copied block, shifted clock,
  mislabeled column, rule or field to read one way. Mess is texture and never decides on its own.
- **The domain is used, not borrowed:** the results are quantities the field measures, reconciles, compares or tests;
  swap the nouns for another field's and the task must stop making sense. Vary where the hardness sits (analysis
  type, answer shape, decision form, deliverables) against every build on file.
- **Invent from first principles.** Draw from this dataset's own process. Never read another build's design note,
  core, submission or runs to draw (the portfolio digest is for the reviewer); never copy a client example's chain,
  question template or answer shape; never a structure already on file (the skeleton guard).
- **The opponent is the runs' recorded routes.** They clean every file, read every document, run the field's named
  method and any advanced estimator a file's shape suggests, hold out, back-test and bootstrap. They are strong at
  fitting and weak at judgment, so they lose where the records must be found, linked and judged. `core.py` implements
  four run routes (generous, calibrated, hedge, cut-off), each filing a wrong call; no file scores the target; a
  falsification check rules between readings; the estimand is a forward window.
- **Forcing on both sides, margin designed in:** every defensible rival on the golden's side, the shortcuts across the
  line, the call's nearest approach beyond twice the spread of every step's defensible forms. The call rests on the
  hard steps in one of two profiles (`corelib.py` `profile`): `each`, every hard step's shortcut alone moves it; or
  `pairs`, no single shortcut moves it, with room, and any two hard steps lost do.
- **The results chain** (the note's `## Results chain`, checked by `precut.py` and priced by `effort.py`): four or
  more checkable results from three or more of the fourteen areas, each with the hurried failure a careful run makes
  there, one of six deep classes (method shortcut, unfinished chain, stopped at the first story, narrow look at broad
  data, dismissed own evidence, self-confirming check).
- **What the record taught** (`stumping/references/precedents.json`, a list of what runs do unprompted, never a menu):
  the field's named method is the runs' first move; anything written down is executed, so documents describe business
  definitions and scope, never process; the WHAT is filed and the HOW stays open; hygiene devices are reflex; no golden
  constant only the generator knows; a landed scaffold is never re-pointed.

## Closed: what the client returns as a duplicate

`stumping/references/closed-recipes.md`, from the client's own words. Every draw writes its `## Solving path` the way
a reviewer would describe it and shows it is none of these; the `send-back-reviewer` reads it cold.
- **C1**, the recipe of every December return: three steps each on its own generated export, the textbook estimator
  wrong and one named method right, the results substituted into filed tiers, gates, a formula or a ranking. New
  setting, new estimators, more streams or multiplying instead of adding does not reopen it. task6, task34, task38,
  task39, ag_task10 and ag_task5 are approved builds of it: baselines, never patterns.
- **C2**, coded units on parallel additive channels against a line, with the boilerplate cleaning opening and the
  F1, F2, F3 close-out. **C3**, the planted model race. **C4**, the spent lessons.
- **C5**, our builds resembling each other: one package layout (a charter, the two zips, distractors the charter
  declares out of scope), records dated in the future or after submission, fake identifiers, standardised indices for
  readings, mess added row by row, invented authors, blank golden metadata, version labels and harness names in
  anything the reviewer sees. The reviewer's words: "The issue isn't resemblance to other fellows' tasks. The tasks
  resemble each other."
- **Saturated settings**: a setting the client named as full (a utility splitting a reliability budget by
  benefit-cost is in the dataset five times). Its question is not asked again with new steps.

## Banned: one hidden or planted thing that flips the answer

Rule application; data semantics (one field, clause, population or window read one way); a planted defect or decoy;
a shallow hidden factor (a constructed confounder, subgroup or timing break one sentence makes routine, or one that
sits only in the deciding units); a replay of a published figure; a single-fact surface stump; an unpinned ambiguity
(two defensible readings with different answers, or two models equally consistent with the records that file
different calls); only one hard step; any of the client's 55 closed strategies deciding whether a step passes
(`overused-stumping-strategies-2026-12-11.md`); a closed recipe or a saturated setting.

## Data, deliverables, asks and answer blocks

- **Data** (`dataset-generation` section 2): generated locally, never downloaded, as one coupled simulation of the
  operation modelled on a named real release (its formats, codes, flags and revision habits) and calibrated to real
  magnitudes, so the files carry genuine patterns, noise, problems made by the process (a gauge rerated, a schema cutover,
  a late filing, a revised vintage) and benign oddities; no effect is added only where it decides. 10 or more real,
  usable files in 2 or more categories, in the formats the organisation's systems actually export; 2 large messy files
  (one of 20,000 rows or more, one of 10 to 20 printed pages or more); 2 or more unlabelled distractors; cross-file
  reasoning; source, pull date and license in `metadata.json` (outside the ZIP); nothing LLM-generated, padded or
  carrying build residue. `realism_scan.py` fails the reviewers' generator signs: round row counts, round counts or
  exact baselines in documents, units with identical row counts, gapless clocks, large files with nothing missing.
- **Deliverables:** the files the reader would actually use for this decision (a schedule, a filing, a workbook, a
  deck, a memo, a script), varied across builds and never the same JSON-or-CSV-plus-workbook pair by default; the call
  on the first sheet, slide or page. The golden ZIP holds exactly the files the prompt requests, one set of numbers
  everywhere.
- **Asks:** one to four hard, multi-faceted supplementary asks; each step's result asked for in the decision's words;
  never a count or total every run rebuilds, never a figure that needs two steps right.
- **Answer blocks** (`submission-writeup`), in the paste's order: Final Recommendation (the call and what it rejects
  first, the sentence the rubric grades alone, then its deciding figures, each from one step's result line and never
  a Combine figure, as every client example does); How is each model stumped? (after the runs, mandatory: per hard step missed, Where it fails,
  Why it's fair, Why it takes reasoning, from the runs' own text); Supplementary Questions; Step-by-Step ("Independent
  step 1" to "Independent step N", numbered sub-steps ending in the result, no step using another's result, an
  optional Combine); Alternative Answers / Paths (up to six valid routes with figures, or why the method is forced;
  one or two tempting wrong approaches with the figure, the call and what rules each out). Every figure recomputes
  from `target/`.
- **The prompt** (`guide-to-prompt`): one plain paragraph under 1,000 characters (aim 300 to 600), question first;
  pins the question, what each result is and the deliverables by type; never names the method, a step, an attached
  file or who is asking, never warns, no rounding instruction, no ampersand, HTML entity or non-ASCII character. The author rewrites it for voice (the project lead runs a three-strike
  policy on LLM-sounding prompts), gated by `voice-check.py --rewrite` and `leak.py`.
- **Domains and analysis types:** the client's 27 domains (21 subdomains and the six Business Operations and Finance
  domains of 2026-12-07) and nine analysis types (Experiment & Causal Analysis is over-represented: give the others a
  turn), claimed on the client's Tasking Hub (each starter kit used once). The call is forward facing by default. Gate G: no shipped artifact ranks the candidates and gets it wrong.

## Skill routing (binding)

| Doing this | Invoke first |
|---|---|
| Starting or re-rooting a build, or asking whether it repeats an earlier one | `fingerprint` |
| The domain fit, the answer's shape, the recommendation, `prompt.txt` | `guide-to-prompt` |
| The stumps, the core, the steps, the effort test | `stumping` |
| The asks and the rubric arithmetic | `supplemental-stumping` |
| Bands, rivals, forks, pins, the judge's gates | `determinism-check` |
| Building or repairing the pack under `target/` | `dataset-generation` |
| Writing `submission.md` or any golden deliverable | `submission-writeup`, then `golden-realism` |
| Declaring a pack ready, or recording a house fix | `reduce-house-fixes` |
| Checking a cut pack and prompt for leaks | `leak-check` |
| Asking whether the client would return it as a duplicate | the `send-back-reviewer` agent (design and pack mode) |
| Taking a task to the platform, resuming, reading runs, repairing | `build-pipeline` |

Claude Code's skills and agents live in `.claude/skills/` and `.claude/agents/`, a directory of its own. `.agents/` is
Antigravity's separate copy with its own `RULEBOOK.md` (`AGENTS.md`); neither harness links to or edits the other.

## Commands and roles

| Command | What it does | Model and effort |
|---|---|---|
| `/draw taskNN <domain> <analysis type>` | the core proved in `core.py`, the card, the note to `precut.py` exit 0, the prompt | Fable 5.2, xhigh |
| `/build taskNN <domain> <analysis type>` | the architect for the core unless `/draw` did it, then the pack, goldens, blocks, leak reader and judge, to READY | Opus 5.5, high |
| `/triage-runs taskNN` | saves both runs, maps the losses, replays the v6 audit beside it, writes the Valid Stump? answer, routes | medium |
| `/holistic-check taskNN [determinism]` | the v6 audit replayed by the judge, recorded and flagged, nothing fixed | judge on Opus 5.5, high |
| `/fix-determinism taskNN <finding>` | closes a fork without moving the call or a graded figure | Opus 5.5, high |
| `/fix-rubric taskNN` | analytical losses but an average of 50 or more: two hard steps made to carry the points | Opus 5.5, high |
| `/approve taskNN` | the mechanical sign-off before upload | medium |
| `/leak-check taskNN` | `leak.py` plus one isolated reader | reader on Sonnet 5.5, medium |
| (agent) `send-back-reviewer` | the client's duplicate review, cold, at the solving path and on the cut pack | Opus 5.5, high |

The architect (`stump-architect`, Fable 5.2 at xhigh) designs the core and hands over `## Stump core` and `## Build
brief`; the build (Opus 5.5 at high) executes the brief and moves nothing in it, and anything that touches the core
goes back to the architect. The judge runs on Opus 5.5 at high, the leak reader on Sonnet at medium, the run triage
on Opus at medium, the send-back reviewer on Opus at high. No isolated thread runs on the model's own initiative.

## The workflow, fast

```
0 INTAKE  the assigned domain and analysis type; status.py new                          pipeline.json DRAWING
1 DRAW    the records first (the real release they are modelled on); three candidates of steps of different kinds; the
          ## Solving path and the send-back reviewer (design mode) to CLEAR before any code; the core proved in
          generator/core.py; the card through guard.py check, then register              COMMIT "DRAWN (taskNN)"
2 DESIGN  the note's required sections, prompt.txt; gate: core.py and precut.py exit 0
3 BUILD   generator around core.py, pack, goldens, effort.json, submission.md; gate: gates.py taskNN --full
          (generator checks, verify, two byte-identical builds, effort.py, figures_check.py, leak.py, guard.py
          surface and heart, realism_scan.py, audit_containers.py)
4 CHECK   the leak reader, the judge (determinism mode) and the send-back reviewer (pack mode) together, in the
          background; a reviewer RETURN goes back to the draw; every other finding fixed in
          one generator pass; re-judged once only when a fix moved a graded figure, the prompt or the pack
5 READY   every gate on the final cut; target.zip and the golden ZIP from the final rebuild; the author rewrites
          the prompt for voice and uploads                                              COMMIT "READY (taskNN): <call>"
6 RUNS    /triage-runs: Response 1 saved (single-response default), holistic audit + Valid Stump? answer written, routed
7 SUBMIT  the guide's eight-item checklist (/approve), the paste in order; later APPROVED or RETURNED; a RETURNED
          build is routed on its verdict (Fix and resubmit, or Rebuild), never resubmitted unchanged
                                                                                        COMMIT "SUBMITTED"/"APPROVED"/"RETURNED"
```

- **Speed.** Kill weak ideas on paper: three candidates, and the first core that clears level 4 with its margin
  designed in is built. Time boxes: draw and design two hours, build one and a half, leak reader and judge together
  under one, a judge send-back repair one; a design that misses its box hands back its best candidate with figures.
  `python3 .claude/skills/build-pipeline/gates.py taskNN` runs every free gate in one pass; no gate or agent is re-run
  that a fix did not touch.
- **The design note** (`stumping/references/design-note-template.md`) needs only: `## Stump core`, `## Build brief`,
  `## Independent steps`, `## Alternative paths`, `## Results chain`, `## Effort test`, `## Semantic fork table`,
  `## Pinning list` and `## Tried and rejected` (append-only: one line when an approach dies). Every other section is
  optional (`precut.py` prints it as OPT). No backups or versioned design docs in a task folder.
- **Parallel draws:** siblings cannot see each other, so the spawning thread allots each step its own insufficient
  analysis, data device and document genre across the batch before they start (`draw` skill); `precut.py` fails a
  lesson shared with any build in flight, and one send-back review in siblings mode reads the batch before any core.
- **The fingerprint guard is mandatory and free:** the card is registered the moment the draw is fixed (`guard.py
  check`, `register`; personas from `guard.py names`), and `skeleton.py check` refuses a near copy, a templated build or
  a variant of anything on file or anything the client has shown. The approved builds in
  `stumping/references/shipped-ledger.md` are the baseline: approved on the author's portal sheet and nothing else (a
  build an in-house audit passed but the portal returned never gets a row). The guard checks words; the send-back
  reviewer checks the solving path, which is what the client compares.
- **Determinism is a construction:** every constant the golden shares with the world is filed or measured; every
  term and convention has a row in the fork table, closed by a sentence or `same call` and asserted in `checks.py`;
  every modelled transport is rebuilt across a variant battery of twelve or more that files one answer.

## Git: `main`, and everything pushed

- The repository is `https://github.com/sathyaNEU/sulphur.git`, branch `main`; no pull request. Every status commit
  lands on `main` whatever branch a session starts on (`git pull --rebase origin main`, commit, `git push origin
  main`); a session's harness branch may be moved to `main` after.
- Whatever a session did is committed and pushed before it hands back. Status commits: `DRAWN`, `READY`, `SUBMITTED`,
  `APPROVED`, `RETURNED`, `RESHIPPED`, `PAUSED` (with the resume step in `pipeline.json`), `RETIRED`; work between
  statuses goes under the status `pipeline.json` holds (`BUILD (taskNN): ...`); a skill change is `SKILLS: <the rule>`.
- Stage paths by name, never `git add -A`; from READY on add `target.zip`, the golden ZIP and `golden/` with `git add
  -f`. Never force-push or rewrite history; never commit `.cache/`; no commit while an agent or background job is
  still writing; another session's uncommitted files are never staged.
- Status lives in each build's `pipeline.json` (`DRAWING`, `DESIGN`, `BUILD`, `READY`, `RUNS`, `SUBMITTED`, `APPROVED`,
  `RETURNED`, `PAUSED`, `RETIRED`); `python3 .claude/skills/build-pipeline/status.py` prints the board.

## Standing rules

- No em dashes anywhere in the repo; use a comma or parentheses. No dollar sign before a digit in a skill body (the
  loader reads `$0` to `$9`): write the unit in words.
- Containers are scrubbed by construction: PDFs only through `reduce-house-fixes/scripts/writers/officepdf.py`, every
  workbook, document and deck through `writers/postprocess.py`, no two files sharing a stamp;
  `audit_containers.py taskNN` exits 0 before any READY, RESHIPPED or upload.
- Every figure in `submission.md` recomputes from `target/`, and a figure shared by two deliverables agrees to the
  same rounding.
- No biosecurity, pathogen, infectious-agent, or biological-hazard worlds or narratives on any new draw or build.
- **The world's present is the build date or earlier** (`metadata.json` `as_of`): every record, file stamp, document
  date and sign-off is on or before it, and never after the day the task is submitted. The decision looks forward; the
  records do not.
- **Nothing shipped or pasted carries the harness**: no architecture or version label, no script or agent name, no
  `arch`, `v6`, `golden`, `stump`, `core.py` in a file, a document's properties, the answer blocks or the platform
  title. Identifiers follow their real scheme with valid check digits; every golden file carries its analyst and date.
- A returned build is rebuilt on its review's direction: keep what the review names as working, change the solving
  path, never only the nouns or the data. A resubmission without the change comes back the same.
- Skills state the current spec only: rules rewritten in place, no changelogs, no history. Keep them short.
- Deliver before bookkeeping: finish what was asked, then skill lessons or house fixes.
