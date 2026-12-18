# Project Sulfur task builds

Every `taskNN/` folder is one deterministic analytical task: `prompt.txt`, the input pack under `target/` (shipped as
`target.zip`), the golden deliverables under `golden/` (one golden ZIP), the answer blocks in `submission.md`, and
after the platform runs, `runs/`. The goal is one thing: tasks that clear the bar on the first submission and survive
the project lead's review, because the runs lose two or more independent hard steps, and the call they feed, for
analytical reasons. Keep this harness light: the rules below, the skills for procedure, nothing else.

## STOP: no solver

No in-house solver runs on any build under any name (no scored reader, no probe, no "cold" reader that solves the
prompt). Difficulty is argued on paper (`generator/core.py` on `corelib.py`, `precut.py`) and computed by `effort.py`
from the generator's own golden and hurried methods (arithmetic, nothing reads the prompt); it is measured only by the
platform's response (single-response default: Response 1 only; no Run 2). The leak reader reads the pack for leaks and
never solves it. The determinism judge replays the client's Holistic Audit v6: determinism mode (Step 0, Parts A and B)
before the platform run, holistic mode once Response 1 is saved (grading Run 1 alone under the v6 No-output rule when
no Run 2 exists).

## RED FLAG (HARD BAN, 2026-12-17): NO PLANTED MODEL RACES OR GENERATED DECIDING FORMULAS

**STOP AND READ BEFORE EVERY DRAW, BUILD, OR SUBMISSION (`guidelines/client/planted-model-races-2026-12-17.md`).**
The client now immediately sends back ANY task where the deciding step is finding a formula the author planted in data
the author generated (27 returned examples across utilities, banking, transit, SaaS, healthcare, public finance, cloud,
and survey operations). **Before starting or submitting ANY task, answer two mandatory disqualification questions:**

1. **Did I write code that generates the columns the answer depends on, using a formula I chose?**
2. **Does the winning model come from a contest (holdout error, BIC, cross-validation, or diagnostic tests) that I set up so my formula wins?**

**If EITHER answer is YES: STOP IMMEDIATELY AND REBUILD.** Do NOT edit, patch, or submit. Explicitly closed loopholes
that are STILL sent back:
- Replacing holdout RMSE with BIC, cross-validation, or in-sample diagnostic tests (`ARCH-LM`, `RESET`, `Hansen`, `LRT`) -> **SENT BACK** (Examples 5, 17, 19).
- Removing the contest entirely so each generated stream hides one planted identification step (IV, lag confounding, composite blocking key, structural equation) -> **SENT BACK** (Example 27).
- Mixing real public data as a side gate while generated streams decide the answer -> **SENT BACK** (Example 27).
- Using advanced/graduate planted formulas (SAR, Markov switching, ARFIMA, INGARCH, GARCH-X, GMM, Heckman, Bai IFE, LSTAR, Hawkes, LOO-JIVE, Ising, control functions) -> **SENT BACK**.
- Adding more streams, ledger tie-outs, or Monte Carlo uncertainty ranges -> **DOES NOT FIX IT**.

**What to build instead (binding for every draw/build from 2026-12-17 onward):**
- **Real data from credible public sources (mess included)** where the **REAL PUBLIC DATA ITSELF DECIDES THE ANSWER**.
- **Steps of genuinely different kinds** that each matter: a definition the real data forces, a reconciliation across real records that uncovers a real gap, and an estimate whose method follows from how the real process works.
- **At most ONE model-choice step**, decided by reasoning about the real process (never the deciding formula-hunt step, never won by an author-planted formula, never repeated across streams, and NEVER governed by a rule-file holdout/BIC/CV contest).
- Enforced mechanically as a hard `BLOCK` by `python3 .claude/skills/fingerprint/template_check.py taskNN` (`template.planted_model_race_generated` and `template.planted_model_race_contest`).

## The client's bar (the spec of 2026-12-07 + 2026-12-17)

Client text, which wins over any skill: `guidelines/client/planted-model-races-2026-12-17.md` (**HIGHEST-PRIORITY BAN**),
`guidelines/client/guidelines-2026-12-07.md`,
`batch-5-announcement-2026-12-07.md`, `deep-reasoning-2026-12-07.md`, `quality-checks/holistic-audit-v6-2026-12-07.md`,
`quality-checks/input-files-2026-12-07.md`, `project-lead-review-2026-11-09.md`, `review-guide-2026-12-08.md` (how
the review reads a task, the pre-submit checklist, why tasks come back),
`overused-stumping-strategies-2026-12-11.md` (all 55 closed strategies, closed settings, and James's 2026-12-11 ruling
that no independent step may rely on an overused strategy to decide whether that step passes or fails), and
`anti-templating-audit-2026-12-13.md`. **The example
sources** are the handbook export `guidelines/client/examples-and-prompts-2026-12-08.md` (17 end-to-end examples,
example prompts by domain group) and the review guide's two accepted examples (FX hedges, retail media), summarized in
`.claude/skills/stumping/references/client-examples-2026-12-08.md` (**depth calibration only**, never a menu of moves
or templates to copy).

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
- **Every definition the call depends on is pinned** in a shipped governing document (and stated concisely in the prompt
  only for the core decision and threshold), the business meaning and never the method: the decision rule and its test,
  the population the golden prices (never a group it recounts), the basis and window, what each quantity means, how the
  results combine, cost and price conventions, and exclusions. NEVER write a model-selection contest rule (lowest
  holdout RMSE/MAPE/Brier, BIC, CV, or diagnostic-test winner) into any shipped governing document (`planted-model-races-2026-12-17.md`).
  A second defensible recommendation means a pin is missing. Every figure the blocks claim, a shortcut's included,
  reproduces from the shipped files.
- **Mathematical identifiability (zero observational equivalence):** every hard step must be uniquely identified by the
  observable archives plus the governing specification. Never leave a latent-variable, SEM, cross-sensor error
  covariance vs target-error, or historical-collinearity equivalence where a rival model achieves equal or better
  observed-data likelihood while flipping the call.
- **Only tasks in this spec are approved:** every build not APPROVED or RETIRED is re-rooted to it before any upload
  or re-ship (the gates refuse it until it is).
- **The Holistic Audit v6** fails a figure that does not reproduce, a decision that is not robust (an alternative
  that changes the call with no quoted pin, a defensible variant across the line, a prompt instruction the golden
  departs from), fewer than three independent steps or two hard ones, one insight (a step above 30, an item at 20 or
  more, one sentence that makes the rest routine), or a mean of 0.50 or more. Part D runs each hard step's obvious
  shortcut in code: a step whose shortcut lands its band is not hard.

## What a stump is: multi-layered analytical or methodological judgment on real data

- **Every hard step is a genuine analytical, methodological, or empirical-judgment step, never a generator-recovery puzzle.**
  Real analysis gets it right; a hurried or textbook methodology gets it wrong even on real records: an unadjusted
  headline definition or population boundary, a flawed cross-source entity linkage or denominator, a pooled/naive
  attribution or causal comparison that ignores real confounding or mix shifts, a static cut-off where an empirical
  trade-off belongs, or (at most once per task) a model/estimator choice that follows from how the real process works.
  Multi-layered stumps where a frontier model slips into a plausible-looking wrong methodology or analytical path and
  defends it (while real empirical evidence in the pack refutes it) are the gold standard.
- **Steps of genuinely different kinds (2026-12-17 binding rule):** every new draw or rebuild from 2026-12-17 onward
  must declare `skeleton.step_kinds` (one per independent step from `skeleton_vocab.json`:
  `definition_or_measurement_judgment`, `reconciliation_or_entity_linkage`, `attribution_or_causal_analysis`,
  `model_or_estimator_choice`, `decision_or_tradeoff_analysis`), mix at least **two distinct step kinds** (three
  distinct kinds preferred), and contain **AT MOST ONE `model_or_estimator_choice` step** (enforced as a hard BLOCK by
  `skeleton.py` and `template_check.py`). Never build three parallel streams that each hide one estimator trick.
- **Never a planted thing:** no decoy, hidden subgroup, constructed confounder, copied block, shifted clock, mislabeled
  column, rule or field to read one way, or textbook synthetic formula planted to be reverse-engineered.
- **The domain is used, not borrowed:** the results are quantities the field estimates, reconciles, or tests; swap the
  nouns for another field's and the task must stop making sense. Vary where the hardness sits (analysis type, answer
  shape, weight) against the last builds: **neither a stumping lesson nor a combination structure may be copied or
  recycled from another build in our corpus.**
- **Go beyond the box (strict zero cross-task borrowing).** Invent every hard step from first principles in this
  assigned domain's own real-world records and processes, on different axes, so no sentence names two hard steps.
  Treat `client-examples-2026-12-08.md` strictly as a quality/depth benchmark, never as a menu of moves to copy.
  **NEVER inspect, read, adapt, or draw inspiration from any other task's `DESIGN_NOTE.md`, `core.py`, `submission.md`,
  `runs/`, `triage.md`, or winning `L###` stumps** (even when another task passes `SUBMIT` in `git log`). Use
  `guard.py`, `skeleton.py`, `template_check.py`, and `precedents.json` `R###` reflexes strictly as a **negative
  blocklist** of what NOT to build.
- **The opponent is the runs' recorded routes.** They clean obvious formatting, read every document, run the field's
  named method, model any pattern one plot shows, hold out, back-test and bootstrap; they fit any correction a shipped
  file lets them check, at full strength. They lose when real empirical records require defending non-obvious
  definition, linkage, attribution, or process-grounded trade-off judgments where a hurried methodology looks locally
  clean yet fails an empirical closure, cross-source reconciliation, or falsification check. `core.py` implements four
  run routes (generous, calibrated, hedge, cut-off), each filing a wrong call; the misses fall on both sides of a line;
  no stump has a validation handle (no file scores the target); a referee slice is a falsification check. Ship the data
  that identifies each estimate and makes each wrong route checkable, never a file that scores the answer.
- **Forcing on both sides, margin designed in:** every defensible rival on the golden's side, the shortcuts across the
  line, the call's nearest approach beyond twice the spread of every fitted step's defensible forms. A figure read at
  a condition no row observes is an extrapolation: run its alternative forms in `core.py` before hand-over. The call
  rests on the hard steps in one of two profiles (`corelib.py` `profile`): `each`, every hard step's shortcut alone
  moves it; or `pairs`, no single shortcut moves it, with room, and any two hard steps lost do.
- **The results chain** (the note's `## Results chain`, checked by `precut.py` and priced by `effort.py`): four or
  more checkable results from three or more of the fourteen areas, each with the hurried failure a careful run makes
  there, one of six deep classes (method shortcut, unfinished chain, stopped at the first story, narrow look at broad
  data, dismissed own evidence, self-confirming check).
- **How to use `stumping/references/precedents.json` (asymmetric rule):**
  - **`R###` (reflexes, now through `R201`+):** read strictly as a **BLACKLIST** of moves frontier runs crack
    unprompted (never build a hard step around any of them).
  - **`L###` / `N###` (losses / named assumptions):** cite in `effort.json` strictly by **abstract cognitive failure
    class** (`method shortcut`, `self-confirming check`, `dismissed own evidence`, `named_assumption`) so `effort.py`
    prices the hurried class realistically; **NEVER copy, clone, or port another build's specific `L###` stump
    mechanism into a new task.**
  The field's named method is the runs' first move; anything written down is executed, so documents describe business
  definitions and scope, never analytical process; the WHAT (population, outcome, window, unit, comparison) is filed and
  the HOW stays open; no golden constant only a generator knows; a landed scaffold is never re-pointed.

## Banned: planted model races, generated deciding formulas, closed strategies, cross-task borrowing, or reused frames

**Planted model races and author-generated deciding formulas (HARD BAN, 2026-12-17, `guidelines/client/planted-model-races-2026-12-17.md`):**
NEVER write code that generates deciding outcome columns using author-chosen formulas, NEVER set up a model-selection
contest (holdout RMSE/MAPE/Brier/deviance, BIC, cross-validation, or in-sample diagnostic tests) in a governing doc or
reference answer, NEVER hide one planted identification step per generated stream (Example 27), and NEVER use real
public data merely as a side check while generated streams decide the call (`template.planted_model_race_generated`,
`template.planted_model_race_contest`); rule application; data semantics (one field, clause, population or window read
one way without analytical judgment); a planted defect or decoy; a shallow hidden factor (a constructed confounder,
subgroup or timing break one sentence makes routine, or one that sits only in the deciding units); a replay of a
published figure; a single-fact surface stump; an unpinned ambiguity (two defensible readings with different answers or
observationally equivalent latent/SEM models); only one hard step; **cross-task borrowing** (reading, copying, or
adapting any other build's `runs/`, `DESIGN_NOTE.md`, `core.py`, or winning `L###` mechanism, the direct cause of
Fellow-ID duplicate returns); **any of the client's 55 closed Overused Stumping Strategies**
(`guidelines/client/overused-stumping-strategies-2026-12-11.md`, `skeleton.py closed`) deciding whether any independent
step passes or fails (per James, Handshake AI, 2026-12-11, a closed strategy may appear only as non-deciding texture
inside a step decided by a genuinely open lesson); closed settings (wind farm direction-sector stops); reusing any
method family from our own approved, submitted, in-flight `RUNS`, or Fellow-ID retired builds (including renamed slugs
for `state_dependent_observation_intensity` / preferential polling, blocked by `skeleton.own_approved_lesson`,
`skeleton.banned_lesson_alias`, `skeleton.lesson_slug_near_clone`, and `skeleton.inflight_collision`); reusing the
**retired Gen-1 house template** (`guidelines/client/anti-templating-audit-2026-12-13.md`: coded unit grids +
boilerplate opening + 3-4 parallel additive channels summed per unit + uniform `F1`/`F2`/`F3` + drop-one/Cartesian
closeout); OR reusing the **retired Gen-2 synthetic 3-stream factory recipe**
(`guidelines/client/anti-templating-audit-2026-12-17.md`, `template.gen2_three_stream_recipe`,
`template.synthetic_pack_retired`, `surface.gen2_house_template`: a policy PDF with numbered required forecasts + three
disjoint simulated archives each hiding one built-in estimator trick + unit-cutover, SQLite, and Provisional-vs-Ratified
Excel wrapper + combine formula checked against a ratified tier table + JSON/CSV and XLSX deliverables). Every new draw
from 2026-12-17 onward must start from **real public/empirical data**, declare honest non-gamed
`skeleton.combination_structure` and mixed `skeleton.step_kinds` (at most one `model_or_estimator_choice` step), and
pass `python3 .claude/skills/fingerprint/template_check.py taskNN` with 0 BLOCK before committing `DRAWN` or entering
Stage 3 (past approved synthetic builds remain grandfathered). **Quality over padded step count:** prioritize at least
**two maximum-craft, genuinely novel, non-templated hard steps** (carrying >= 50-55 pts + 15 REC so missing both lands
<= 35/100); never bolt on a recycled or templated 3rd/4th channel just to pad step count.

## Data, deliverables, asks and answer blocks

- **Data** (`dataset-generation`, 2026-12-17 real-data standard): **REAL PUBLIC DATA from credible agencies/publishers
  (mess included) MUST decide the answer** (`guidelines/client/planted-model-races-2026-12-17.md`,
  `guidelines/client/anti-templating-audit-2026-12-17.md`), where cleaning, entity linkage, coverage, and definition
  choices are genuine analytical judgments the solver must defend. 100% synthetic generator-only packs producing
  deciding columns from author-chosen formulas or textbook simulator arrays (`simulate_world1/2/3`, exact round grids,
  `N(0,1)` latent indices) are permanently retired for new draws from 2026-12-17 onward (past approved synthetic builds
  remain grandfathered). Pack gates still hold: 10 or more real, usable files in 2 or more categories; 2 large messy
  CSVs (one of 20,000 rows or more, one of 10 to 20 printed pages or more); 2 or more unlabelled distractors; cross-file
  reasoning; exact real agency source, dataset ID/URL, pull date and license in `metadata.json` (outside the ZIP);
  nothing LLM-generated, fabricated, padded or carrying build residue.
- **Deliverables:** vary deliverable sets authentically to the decision (do not default every task to JSON/CSV + XLSX);
  a CSV, a workbook, a deck, a script, or a written brief where the reader would actually use it; the call on the
  workbook's first sheet or the deck's first slide. The golden ZIP holds exactly the files the prompt requests, one set
  of numbers everywhere.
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
- **The prompt** (`guide-to-prompt`): one short plain paragraph (aim 300 to 600 characters, hard ceiling 1,000), question
  first; states the decision, threshold, high-level breakdown, and deliverables by type tied to why the reader needs
  them, leaving exact calendar spans, unit rates, fallback clauses, prescribed sub-stream lists, CSV column inventories,
  and accuracy criteria inside the governing PDF in `target/`. Never names the method, a step, an attached file or who is
  asking, never warns, no working instruction (`showing how you got from the records to every figure`), no trailing list
  of documents, no AI-hedging tells (`tightest figures`, `honestly support`), no rounding instruction, and no ampersands,
  HTML entities (`&`, `&amp;`) or special/non-ASCII characters (always write "and" and currency codes in plain ASCII
  words). The author rewrites it for voice (the project lead runs a three-strike policy on LLM-sounding prompts), gated
  by `voice-check.py --rewrite` and `leak.py`.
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
| Taking a task to the platform, resuming, reading runs, repairing | `build-pipeline` |

Skills and agents live once in `.claude/skills/` and `.claude/agents/`; `.agents/skills` and `.agents/agents` are links
for Antigravity (`AGENTS.md`). Change them there, once.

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

The architect (`stump-architect`, Fable 5.2 at xhigh) designs the core and hands over `## Stump core` and `## Build
brief`; the build (Opus 5.5 at high) executes the brief and moves nothing in it, and anything that touches the core
goes back to the architect. The judge runs on Opus 5.5 at high, the leak reader on Sonnet at medium, the run triage
on Opus at medium. No isolated thread runs on the model's own initiative.

## The workflow, fast

```
0 INTAKE  the assigned domain and analysis type; status.py new                          pipeline.json DRAWING
1 DRAW    the stump library; three candidates screened on paper; the core proved in generator/core.py;
          the card through guard.py check, then register                                COMMIT "DRAWN (taskNN)"
2 DESIGN  the note's required sections, prompt.txt; gate: core.py and precut.py exit 0
3 BUILD   generator around core.py, pack, goldens, effort.json, submission.md; gate: gates.py taskNN --full
          (generator checks, verify, two byte-identical builds, effort.py, figures_check.py, leak.py, guard.py
          surface and heart, audit_containers.py)
4 CHECK   the leak reader and the judge (determinism mode) together, in the background; every finding fixed in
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
- **The fingerprint guard is mandatory and free:** the card is registered the moment the draw is fixed (`guard.py
  check`, `register`; personas from `guard.py names`), and `skeleton.py check` refuses a near copy, a templated build or
  a variant of anything on file or anything the client has shown. The approved builds in
  `stumping/references/shipped-ledger.md` (approved only) are the baseline.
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
  loader reads `$0` to `$9`): write the unit in words. Never put `&`, `&amp;`, HTML entities, or special/non-ASCII
  characters in `prompt.txt` (write "and" and plain ASCII words; gated by `voice-check.py`).
- Containers are scrubbed by construction: PDFs only through `reduce-house-fixes/scripts/writers/officepdf.py`, every
  workbook, document and deck through `writers/postprocess.py`, no two files sharing a stamp;
  `audit_containers.py taskNN` exits 0 before any READY, RESHIPPED or upload.
- Every figure in `submission.md` recomputes from `target/`, and a figure shared by two deliverables agrees to the
  same rounding.
- No biosecurity, pathogen, infectious-agent, or biological-hazard worlds or narratives on any new draw or build.
- Skills state the current spec only: rules rewritten in place, no changelogs, no history. Keep them short.
- Deliver before bookkeeping: finish what was asked, then skill lessons or house fixes.
