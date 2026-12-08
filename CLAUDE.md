# Project Sulfur task builds

Every `taskNN/` folder is one deterministic analytical task for Project Sulfur: `prompt.txt`, the input pack under
`target/` (shipped as `target.zip`), the golden deliverables under `golden/` (shipped as one golden ZIP), the answer
blocks in `submission.md`, and after the platform runs, `runs/`. The goal is one thing: tasks that clear the Sulfur
bar on the first submission and survive the project lead's review, because the difficulty runs through the whole
analysis and the runs lose two or more independent steps, and the call they feed, for analytical reasons. Everything
below serves that.

This harness is Project Mark's, refreshed for Sulfur, rebuilt on 2026-11-09 for the client's new bar and again on
2026-12-07 for Batch 5 (three or more independent steps, the bar at 50). Mark's measured record (what models execute,
what landed and what held) is kept in the skills as cautions on each result. Where the client's current text and a
Mark law disagree, the client text decides what is allowed and the Mark law decides how a result is built.

## STOP: no solver, no scored reader, no probe

No in-house solver runs on any build under any name: no scored readers, no call-only or draw probes, no "cold" reader
that solves the prompt and hands back figures. Difficulty is argued on paper (`precut.py`, the design note's `##
Results chain` and `## Effort test`) and computed by `effort.py` from the generator's own implementations of the
golden and the hurried methods on the cut pack, which is arithmetic, not a solver: nothing reads the prompt. It is
measured by the platform's two runs alone, which `/triage-runs` reads. The leak reader reads the pack for leaks and
never solves it. The determinism judge runs the platform's own quality check, the Holistic Audit v6
(`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`, the in-task check of 2026-12-07), in two modes.
Before the platform's runs (determinism mode) it runs the audit's Step 0, Part A and Part B only: it lists the
deciding figures from the answer blocks, derives each from the shipped files before it compares, runs the alternatives
the prompt or the files leave open, and never prices difficulty or reports on the stump. Once both platform responses
are saved (holistic mode) it runs the whole audit: its own rubric grades those two runs and it maps the independent
steps and reads depth the way the platform's QC does. That is the client's check replayed on the platform's own runs,
not a solver: nothing in-house produces a response, and nothing is priced on a run before the platform's exist.

## The client's bar comes first

The client's own text is in `guidelines/client/`, and the Batch 5 set of 2026-12-07 is the bar:
`guidelines-2026-12-07.md` (the guidelines page of 12/07, which supersedes the page of 11/20),
`batch-5-announcement-2026-12-07.md` (the announcement: the bar at 50, the six new domains, the starter kits, every
earlier task sent back), `deep-reasoning-2026-12-07.md` (the new Deep reasoning page),
`quality-checks/holistic-audit-v6-2026-12-07.md` (the in-task check, Holistic audit v6) and
`quality-checks/input-files-2026-12-07.md` (the Input files check). Beside them stand the project lead's review of
2026-11-09 verbatim in `project-lead-review-2026-11-09.md`, the closed strategies, 45 as read on 2026-11-21, in
`learning-modules/overused-strategies-2026-11-21.md`, `learning-modules/stumping-strategies.md` (2026-11-09), and
`latest_update.txt`, `overview.txt`, the learning modules, the examples (17; `1.txt`, `16.txt` and `17.txt` are the
hardest three, as shared on 2026-11-21) and the earlier pages and quality checks, each superseded one marked at its
head. Read the page of 12/07, the review and the closed page before every draw.

**Why the bar moved.** The project lead reviewed about 500 tasks and returned the pattern this harness used to
build: "most tasks hinge on one thing. Usually it's a hidden factor built into the data: a subgroup, an event that
hits the control group, a confounder that only shows up in the units that decide the call. Sometimes it's one clever
method choice. Either way, once someone's told that one thing, the rest is routine." And: "a factor you planted in
the data is really just a planted defect in a stats costume, so we will send those back." Tasks that passed every
check here (two runs under 60, analytical first wrong steps, a clean judge) were returned on this. **Going forward
the client rejects tasks that rely on just one thing, and so do we: no build ships that does.**

**Batch 5 (2026-12-07).** The client raised the floor again: one main recommendation fed by three or more independent
steps, at least two of them hard enough to stump the runs on their own; the bar drops from 60 to 50; the Critical
Components block is gone and the Step-by-Step block carries the steps; a new Alternative Answers / Paths box lists the
valid routes and the tempting wrong ones; the rubric spreads about 75 points over the steps; the in-task check is the
Holistic audit v6; six Business Operations and Finance domains are added; and every earlier task, already reviewed, is
sent back by the end of 2026-12-08, because only tasks in this spec are approved. So every build that is not APPROVED
or RETIRED is re-rooted to the spec of 12/07 before any upload or re-ship, and the gates refuse it until it is
(`corelib.py`, `effort.py`, `precut.py`, `steps_block_check.py`, `stump_block_check.py`; a SUBMITTED build meets them
as WARN until it comes back as RETURNED).

**The bar.** Two model runs are generated from the prompt and the pack and graded against a rubric the platform builds
from the prompt and the answer blocks. The task passes when the **average of the two runs is below 50 per cent**
(exactly 50 fails, and there is no borderline band) **and the runs lose for analytical reasons**, and the reviewers
read the design as well as the runs. **Build to 35 on paper**: `effort.py`'s pair estimate is a model and the platform
is the measurement; the gates refuse a reflex route over 35 and a pair estimate over 45. The two runs are two rollouts
of one submission; re-runs are cheap and allowed in moderation, never spammed. Every random step (a bootstrap, a
simulation, a random split) has its seed fixed and stated, and a rerun reaches the same call.

**The platform's QC** (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`, the Holistic audit v6, the
in-task check). It reproduces every deciding figure from the pack (Part A); runs the rival readings in code and reads
the Alternative Answers / Paths box (Part B: an alternative that changes the call with no quoted pin, a defensible
variant across the line, a prompt instruction the golden departs from, or a call that changes across seeds is
not_pinned); maps the independent steps (C0: each step's figures, hard or not, what it depends on, the pair test, the
one-insight sentence); builds its own rubric on the shape below and grades both runs on it, instruction following
assumed passed (C1, C2); gates on the mean (C3: below 0.50, exactly 0.50 fails, no tolerance); and tests the steps
(Part D: the obvious shortcut run in code on every hard step, so a step whose shortcut lands its band and the call is
not hard; a fact that once named gives every method the same answer is a catch; two catches side by side are not two
hard steps; a constructed factor is one hard step at most). It fails a figure that does not reproduce, a decision that
is not robust, fewer than three independent steps or fewer than two hard ones, one insight (a step above 30, an item
at 20 or more, or one sentence that makes the rest routine), or a mean of 0.50 or more; it scores 5 for four or more
independent steps (or three, all hard), 4 for three, 3 for OPEN (no usable run), 2 and 1 for failed checks; it labels
where each run first broke (`missed_one_fact`, `misread_or_declined_on_reading`, `method_shortcut`,
`unfinished_or_dismissed`, `defensible_alternative`, `formatting_or_no_output`); and it ends on a table of every
criterion and whether each run passed it. The house replays it before the paste goes in (`holistic.py` fills the
client's own prompt; `/triage-runs` runs it beside the triage, `/holistic-check` alone); the verdict is recorded and
flagged, and fixes wait for the platform's audit or the author's word. The Input files check
(`quality-checks/input-files-2026-12-07.md`) runs on the pack: `leak.py` and `audit_containers.py` replay it.

**Three or more independent steps, two or more hard** (the page of 12/07). One main recommendation rests on three or
more independent steps (chains of analysis), and at least two of them are hard enough to stump the runs on their own.
Independent is the pair test: for each pair of steps, a realistic solver gets one wrong and the other right; a step
whose result needs another step's result is part of that step, and two steps that follow from one insight, one reading
or one method choice are one step. A hard step takes real, non-trivial analysis that a careful analyst can get wrong
by a reasonable but insufficient method even once told where to look; a count, dedup, join, format, a rule the
documents spell out or a figure restated from another step is never a hard step, and a planted or hidden fact counts
once however many figures depend on it. The other steps are demanding, fully specified work. Only one hard step is
level 3 and goes back. What that fixes in every build:
- **The Step-by-Step block carries the steps.** Sections labelled "Independent step 1", "Independent step 2",
  "Independent step 3" (and more), each with numbered sub-steps giving the method and the figures and ending in its
  result line; an optional "Combine" section on how the results come together; no Recommendation section. No step uses
  another step's result. The platform's format check fails fewer than three labelled steps that each end in a result,
  or a step that uses another's result; the house gate is `steps_block_check.py` (gates.py's `steps` gate).
- **The Critical Components block is gone.** The rubric is built from the prompt, the Final Recommendation, the
  Supplementary Questions and the Step-by-Step, so each step's result is stated plainly in its section and the prompt
  asks for it, so each step is graded on its own.
- **The Alternative Answers / Paths box.** Up to six valid routes a competent analyst could take on the hard steps and
  still reach the answer (a different denominator, window, outlier rule, model or reading of a prompt sentence), each
  with the figure it gives, which sets the rubric's ranges; or one line on why the method is forced. Then one or two
  tempting wrong approaches, each with the figure and the decision it produces and what rules it out (a quoted line
  from the prompt or files, a data check only the golden's reading passes, or the field's standard practice; "it fits
  better" rules nothing out unless a shipped document says that is how the method is chosen). A valid-looking route
  that reaches another answer with nothing ruling it out is pinned in the prompt or a document, or both answers are
  accepted; one across the threshold is a knife edge and the task is reworked. It is drafted in the design note's `##
  Alternative paths` from core.py's family and shortcuts.
- **One to four hard, multi-faceted supplementary asks**, never a long list of easy ones, in one to three
  deliverables.
- **No single insight carries the task**: if one sentence of hint makes the rest routine, the task is one insight and
  goes back; a sentence that flips the call while other hard steps still have to be done is fine. The clean-data test
  ("a solver that cleans the data perfectly and reads every instruction correctly should still be able to reach the
  wrong answer through a reasonable but insufficient analysis") and the effort test (ten minutes, an afternoon and two
  days each score clearly higher than the last) still stand on every hard step.
- **Every hard step is reachable** from the prompt, the data and the documents ("no rule nobody wrote down and no
  source nothing points to"); **no unstated conventions** (the business definition is pinned in the prompt or a
  document, never the method); **the prompt must not point the other way** (a run that follows the prompt's own words
  is never marked wrong); **reproducible** (every random step seeded, the call the same across seeds).
- **The form's Valid Stump? question** (`guidelines-2026-12-07.md` section 8), answered for each hard step the runs
  missed, under that step's label, in three parts: **Where it fails** (which step the run got wrong and what it did
  instead), **Why it's fair** (where the evidence sits in the data or documents, and why a careful analyst would find
  it), **Why it takes reasoning** (the analysis needed, and why it stays hard once you know what to look for). It is
  written from the runs' own text and kept in `submission.md` as `## How is each model stumped?` directly after the
  Final Recommendation. **It is mandatory and is written the moment both responses are saved**, before the scores and
  whatever the route; `stump_block_check.py` (gates.py's `stump` gate) fails a build at `RUNS` that lacks it, lacks a
  part or a step label, or puts it anywhere else (`run-triage` drafts it; `/triage-runs` step 5 writes it;
  `submission-writeup`; `build-pipeline` stage 6).

**What the client's hardest examples show** (`guidelines/client/examples/1.txt`, `16.txt` and `17.txt`, runs averaging
0.26 to 0.31; a difficulty profile and never a template, and by the announcement "likely already overused stumps"): each hard step needs its own fitted model or estimator; the runs saw the signal and kept it as a sensitivity check,
cut at a threshold instead of fitting, picked one arm instead of fitting both, or computed the counter-evidence and
set it aside; one effect stayed hidden behind a tangled neighbour until both were fitted together; today's level was
taken as normal where the option changes what produced it; a stream was extrapolated from its own history where its
generating cohorts had to be followed; and the independence is shown as a table (each step left out alone, then in
pairs, with the figure and the call each time).

**The review reads its strongest run, not the average** (`guidelines/client/approved-reviews-2026-11-14.md`, three
review sheets of other fellows' approved tasks). The Stumped gate rested on a single GPT-6 Astra run on each (rewards
22, 17 and 35; our builds that cleared the platform's average came back at 71 to 83), determinism on a blind fork
audit with the golden replayed across variants and every rival ruled on by a figure computed from the shipped files.
So the opponent every core is designed against is that run, a pair is submitted only when its higher-scoring run is itself under 50, and the judge audits forks the way that review does (`stumping` Part 1d, `run-triage`,
`determinism-judge`).

**The rubric is priced on the v6 shape** (`supplemental-stumping` Parts 0 and 1; the audit's C1). The final
recommendation is one item at exactly 15, the call only, never stacked with its figures; the independent steps share
about 75, each step with everything that fails with it 20 to 30 and never above 30 (a step that is not hard sits at
the low end); instruction following (1 point each) and small supporting asks come to about 10, assumed passed by both
runs; no item reaches 20; there are no penalty items, and no method items unless the prompt asks how the work was
done. A modelled figure's band is at least 3 per cent of its value each side or the spread of the defensible variants,
whichever is wider; sets and rankings pass on "at least N of M" or the robust part of the order. Each thing is graded
once: a cascade inside a step is graded against the correct value and sits in that step's share, nothing is graded
across steps (a Combine figure that needs two steps right gets no criterion, only the call is graded), and there is no
own-basis or follow-through credit. So a run that misses one step keeps 60 to 75, and it has to miss two steps and the
call to land under 50 (35 on the 25 / 25 / 25 shape). Every figure the blocks state belongs to exactly one step and
moves only with that step's stumps, each step owns two or more asked figures, reflex work (counts, rebuilt totals,
bases) is done and never stated as a graded figure, and `corelib.py` at design and `effort.py` on the cut pack refuse
a build where any two hard steps lost still earn over 45, the reflex route over 35, or the rigorous standard route or
a run route over 45; the design aims at 35 and under.

**Difficulty throughout.** The client's standard in one line: "A deep task asks for several pieces of genuine
analysis spread across the work, each ending in a result that can be checked, and more careful work keeps earning
more. It is never won or lost on one hidden or planted thing that, once caught, flips the whole answer." So every
build is a **results chain**:
- **four or more checkable results** (the worked illustration has six), drawn from **three or more of the fourteen
  areas** (framing; data discovery; assembly and reconciliation; missingness and measurement; exploration and triage
  at breadth; investigation loops; modeling; validation; causal reasoning; forecasting; decomposition and
  attribution; uncertainty; synthesis; self-verification), each pinned by the data or a stated convention, with a
  band where reasonable methods differ, each graded in an answer block;
- each result with the **hurried analyst's failure** a careful run actually makes there, one of the six deep
  classes: method shortcut, unfinished chain, stopped at the first story, narrow look at broad data, dismissed own
  evidence, self-confirming check;
- the **effort test** passed: a ten-minute pass earns a third of the results or fewer, a careful but hurried
  afternoon earns more, two days of self-checking work earns all of them, and no single sentence of help rescues
  more than a third (`stumping`, `effort.py`).

The careful but hurried column is calibrated to the run record, not to the design: frontier runs clean every file,
read every document, run the field's textbook method, model any pattern one plot shows, hold out, back-test and
bootstrap unprompted. A result whose only difficulty is one of those moves is earned by the runs.

**Banned, alone or several side by side** (one family: one hidden or planted thing that, once caught, flips the
answer):
1. **Rule application**: a procedure, precedence or tie-break the files spell out produces the answer.
2. **Data semantics**: the answer flips on reading one field, definition, clause, population or window one way.
3. **Planted defect or decoy**: a copied block, test rows, a shifted clock, a hidden extract, a mislabeled column,
   a wrong denominator, a memo written to carry the wrong answer.
4. **Shallow hidden factor**: a confounder, subgroup, contaminating event, timing break or measurement change built
   into the data that no document mentions, when it was constructed, one sentence about it leaves one routine step
   (a stratification, an extra term, a filter, a reweight), and it sits only in the deciding units or shows in one
   cross-tab or plot. The house rule is stricter: a constructed factor that sits only in the units that decide the
   answer is refused whatever its fix, because a real process would put it across the data.
5. **Replay**: re-deriving a published figure, or a stated number that is simply wrong.
6. **Single-fact surface stump**: one sentence of help makes the task routine.
7. **Unpinned ambiguity**: two defensible readings or methods give different answers on any result.
8. **Only one hard step** (level 3, sent back since 2026-12-07): the deciding step is real analysis but it is the only
   hard part, so the answer is all or nothing on it. Three or more independent steps, two or more of them hard, each
   with its own checkable figures; two catches side by side are not two hard steps, and a constructed factor is one
   hard step at most.

**The closed strategies** (`guidelines/client/learning-modules/overused-strategies-2026-11-21.md`): 45 analytical
lessons that already decide two or more accepted tasks are closed, in six families. The 34 of the first read
(2026-11-12): regression to the mean, survivorship, outcomes hidden by the intervention, self-selection, occurrence
sampling, shrinkage, clustered intervals, overdispersion, attenuation, placebo baselines, censoring, competing risks,
late entry, the settled level, reporting lag, repeated exposure, limits as bounds, young cohorts, payback, used-up
easy cases, transport to a new mix, spillover, displacement, assignment odds, composition, closure diversion,
fixed-count rescaling, instrument change, survey change, fieldwork seasons, billing location, dependent capture, a
co-occurring change, hindsight. The 11 added by the read of 2026-11-21: adverse selection into an option, the
treatment changing who is left to measure, the outcome running on a different clock, a source that reads high or
low calibrated on checked cases, groups recorded less completely than others (gross up by completeness), old
figures restated to the target basis, a projection that holds fixed what the change will move, a straight line or
an average mispricing the margin, credit only for what would not have happened anyway, extrapolation past the
observed range, and scoring on the data used to choose. **None may be the step that flips a new build's answer**,
whatever the domain, data or detection ("same mechanism and the same kind of fix counts as the same lesson"); each
may be a supporting step whose omission alone leaves the call standing; two of them stacked with nothing new is a
repeat. `skeleton.py closed` lists them as the guard holds them, the guard blocks a card that turns on one or stacks
them (a card registered before a lesson closed meets it as WARN, a return risk at review), and the note's Frontier
check carries a `Closed strategies:` line (`stumping` Part 1c; the open ground is
`stumping/references/open-ground.md`).

**The depth scale** (`guidelines/client/depth-scale-2026-11-09.md`, the client's reading of 17 real submitted tasks,
and the page of 12/07): levels 1 and 2 are sent back, level 3 (one real method step) now goes back too, and levels 4
and 5 need three or more independent steps with two or more hard (the v6 audit scores 4 for three independent steps
and 5 for four or more, or three all hard). Every build names its level in the note and aims at 5. Learn from the
examples, never template them. Each level 4 and 5 task's prompt, inputs, reference solution and review notes are in
`guidelines/client/depth-scale-2026-11-09-detail.md`: the bar to beat, never a skeleton to copy.

**Thinner, not banned.** A legitimate method choice that carries most of the score, with nothing planted, is a
valid task but a thin one; the client asks for the results around that step. We build the results around it.

**The stump factorial** (`stumping` Part 3.3), on paper at design and computed on the cut pack: every judgment the
call can turn on is a reflex (runs make it unprompted, or a file spells it out) or a stump (a run has been seen to
lose it); the careful pass is the reflex route, never a route that also gets a reflex wrong; every stump sits in
exactly one independent step and moves only that step's figures; two or more stumps must each move the call when
dropped alone, and none may reach the call when fixed alone on the reflex route. The level follows the steps: three
independent steps with two hard is level 4, four or more (or three all hard) is level 5, and one hard step is a
one-trick build that dies on paper. `precut.py`, `corelib.py` and `effort.py` refuse it.

**The one-fact test**, answered in writing for every build: name the single most useful sentence a reviewer could give
a run and count the results it rescues (the audit's one-insight sentence: once it is told, the other hard steps are
still to do). It rescues a third of them or fewer, or the build is redesigned.

**Mess is texture and can be one result.** Real files carry duplicates, inconsistent codes, gaps and layout drift,
and the solver must clean and reconcile them; assembly can be a checkable result of its own, but cleaning never
decides the task. **The domain is used, not borrowed**: the results are quantities the assigned field estimates,
models or tests; swap the nouns for another field's and the task must stop making sense (`guide-to-prompt`).

**Vary where the hardness sits.** "Difficulty throughout is not a template." Each build names its analysis type (the
client assigns one of nine), its answer shape (one of fourteen) and where the weight of the work sits (assembly,
measurement, triage, investigation, modeling, validation, attribution, synthesis, allocation, a hard-to-measure
quantity, metric or rule design), and picks a weight not leaned on in the last builds. "A lesson can come back in a
new task. A structure cannot": the same chain of steps in the same order, the same question template or the same
answer shape is a template even on new data, and `guard.py` blocks it.

## What Mark measured, kept as cautions on every result

Each was paid for by a landed or returned build. They now price results, not a single stump:

- **The field's named method is the runs' first move.** A result whose golden is the textbook method is earned by
  the runs; it can sit in the chain, but it counts as Right in the careful column, and the results that price the
  task need a move beyond it.
- **Anything written down is executed.** A filed sentence, helper document, release note or pin that names a
  result's step, clock, window, grouping or population hands that result over. Documents describe fields, never
  process.
- **The WHAT is filed, the HOW stays open.** Each result's population, outcome, window, unit and comparison are
  filed so their literal execution is the golden; a step that settles one of them is a fork or a rule, never a
  difficulty.
- **A mechanism the rows visibly carry is modelled on sight** (the Sulfur run record, five rounds): one plot or one
  group-by of one file shows it, so the careful column earns it.
- **Devices whose discovery is their remedy are work orders**: the hygiene battery (duplicates, clocks, re-keyed
  records, latest-version rules) is run by reflex and prices nothing.

## What Sulfur measured, binding on every draw

Thirty platform rounds to 2026-11-11 (`stumping/references/sulfur-record.md` as it stood at 7fdfeb3; the record now
keeps the approved builds' rounds only):

- **Most rounds came back landed, and the paper pair estimates were 40 to 60 points high** (38.4 measured about 97;
  46.5 about 95). So a careful-column loss counts only where a frontier run has been seen to lose that kind of move
  (`stumping/references/precedents.json`, from our runs and the client's pages); `effort.py` grades every uncited cell
  Right and holds the cited pair estimate to 50. The exceptions are the approved builds: task2 v6 (26.0 on paper) and
  task14 v3 (49.5) passed, though the cited rule would have priced both at 100, because they lost where no run had
  yet been recorded losing (which partial source answers which part of the estimand); their runs' own lines are added
  to `precedents.json` once pasted.
- **The runs lose in six places** (`stumping` Part 1b): the split they see and then drop before the decision; the
  assumption they name and wave through, made false by the world's process and testable from another file; units
  selected by the outcome's own history; a response they assume instead of measuring, and the marginal unit; the
  system's net against the unit's own; a shallow path that passes its own checks. The first, third and fifth were
  closed as deciding lessons by the client's page of 2026-11-12 and the fourth by its read of 2026-11-21 (a straight
  line or an average mispricing the margin), which also narrows the second (proportional scaling, a form carried
  past its range and a projection that holds an intermediate fixed are now cards) and the sixth (a check run on the
  data used to choose is a card). So the deciding lesson comes from an assumption no card names, from a check of
  another kind, and from the open dimensions (conservation, changing structure, non-additive quantities, position on
  a network, hidden state, a recording algorithm whose inversion is not a gross-up; `stumping` Part 1c).
- **Seven approvals on file decide on the observation process, and our send-backs for difficulty decided on
  mechanisms of the world** (`stumping` Part 1d): our four below and the three approved sheets of 2026-11-14 all turn
  on how the record came to hold what it holds, while task1 v5, task13 v5, task22 v2 and task25's first cut turned on
  a response, a signature, a loss term or a penalty that the rows either carried (modelled on sight) or did not
  (unforced at audit, then filed into a rule). An open member is opened by an observation-process judgment; the
  problem may sit in plain sight, because the work is the estimator (one approved run named the selection and filed
  nothing); the most rigorous standard design the pack affords lands across the line; a referee slice the target
  does not reach rules between estimators, which is what forces the call while the method stays open; each stump is
  worth three times the honest family's spread; the estimated quantities carry the rubric's weight. The three sheets
  are on file as skeletons (`review:*`) and are never reskinned. The read of 2026-11-21 closes the commonest
  observation-process corrections as deciding lessons (a completeness gross-up from an independent source, a bias
  calibrated on checked cases, a basis restated, the treatment changing who is recorded), so an observation-process
  stump is open only where its estimator is more than one of those: several recording effects tangled with each
  other and with who the units are, a recording algorithm to invert, a state the record never held, sources assigned
  part by part with no checked sample that hands over the factor.
- **The four approved builds** (task6 v7; task457, shipped as task14 architecture 1; task2 v6; task14 v3) share an
  anatomy, never a skeleton: the answer is a quantity the primary record does not hold; several partial instruments
  see it, each with its own blind spot, and the work is assigning each part of the estimand to the one that sees it
  (the runs took the closest-looking or most complete one); the target reaches units or periods no instrument covers;
  every factor across the data, the shortcuts on different wrong answers, the margin held against every variant;
  task457 was approved once its prompt opened on why the answer has to be an estimate. No chain of theirs is copied.
  Two of the four decide on lessons the page has since closed (task2 v6's transport; task14 v3's rises a register
  sees only by choice, which the read of 2026-11-21 lists among its accepted examples): approved before the cards,
  refused as a draw today.
- **A landed scaffold is never re-pointed** (task4 architectures 6 to 10, task10 architectures 4 to 7, all landed): a
  re-root changes the deciding lessons and the decision form, and the skeleton guard checks the slot's lineage.
- **The field's whole textbook chain is one reflex when the pack ships its ingredients** (task22 arch 1, task7 arch 12):
  a step priced as a stump on another build's loss is earned once the pack carries the inputs of the field's standard
  method (a survey, a published draw per unit, a trial, a GIS), however many steps the method has; and a golden that
  uses a constant only the generator knows (task7's 58 F) is a fork the platform's auditor finds
  (`stumping/references/stump-screen.md` tests 2, 10 and 11, its measured-dead table, `determinism-check` §1).
- **Forcing has two sides** (six returns on determinism or forcing): every defensible rival on the golden's side, the
  shortcuts across the line, and the call holding when each fitted input moves by its spread (`effort.json` forcing).
- **The opponent is the runs' recorded routes, never our hurried one.** The runs fit any correction a shipped file lets them check, apply every correction at full strength with the uncertainty integrated, and
  calibrate end to end on any slice that observes the target; they lose where nothing checks the correction and they
  keep the signal as a sensitivity, cut at a threshold or decline (the approved sheets, examples 16 and 17). So
  `core.py` implements four run routes (generous, calibrated, hedge, cut-off), each filing a wrong call and priced at
  50 or under; the misses fall on both sides of a line; no stump has a validation handle; a referee is a calibration
  set first, so the call is forced by a falsification check on the members' own records unless the calibrated route
  on the referee files wrong; and the estimand is a forward window, never the record's own mean (`corelib.py`
  `run_routes`, `precut.py` `Run routes:`, `Validation handles:` and `Forward window:`, `stump-screen.md` tests 16
  and 18 to 20). The stump the runs lose is a parameter they must set, whose default (a pooled value, today's level,
  a literature constant, the same as another group, independence, a pro-rata split, the face value) the world makes
  false across every unit, identified only through a covariate built from another file or an internal check.

## Skill routing (binding)

Invoke the skill before the work, whatever the request's wording; if two apply, both, in pipeline order.

| Doing this | Invoke first |
|---|---|
| Starting or re-rooting a build, or asking whether a build repeats an earlier one | `fingerprint` |
| The domain fit, the answer's shape, the main recommendation, `prompt.txt` | `guide-to-prompt` |
| The results chain, the one-thing screen, the effort test, the hidden factor record, re-rooting | `stumping` |
| The asks, the rubric arithmetic, how results become graded criteria | `supplemental-stumping` |
| Pinning each result (bands, rivals, forks), or checking a build against the judge's gates | `determinism-check` |
| Building or repairing the pack under `target/` | `dataset-generation` |
| Writing or editing `submission.md` or any golden deliverable | `submission-writeup` |
| Making a golden read as a real work product (after its figures are asserted) | `golden-realism` |
| Declaring a pack ready, or recording a fix that came back from review | `reduce-house-fixes` |
| Checking a cut pack and prompt for anything that hands over a result or a method | `leak-check` |
| Taking a task to the platform, resuming a build, reading the runs, repairing a returned one | `build-pipeline` |

**One copy of the skills and agents, shared with Antigravity.** `.claude/skills/` (the skills, and the commands
below as skills of their own, `.claude/skills/<command>/SKILL.md`, each with its `model` and `effort` in its
frontmatter) and `.claude/agents/` are the only copy; `.agents/skills` and `.agents/agents` are links to them, which
Antigravity reads through `AGENTS.md`. A skill or agent change is made once, here, and never mirrored; the
frontmatter keys Claude Code does not read (`enable_write_tools`, `workspace`) are Antigravity's and stay.

## Commands and effort

| Command | What it does | Effort |
|---|---|---|
| `/draw taskNN <domain> <analysis type>` | the brain alone, in the main thread: the core proved in `generator/core.py`, the card, the note to `precut.py` exit 0 with its Build brief; also re-draws a returned build's core | Fable 5.2, xhigh |
| `/build taskNN <domain> <analysis type>` | spawns the `stump-architect` for the core unless `/draw` did it, then executes the brief: build, leak reader and judge, ready for the platform; resumes from `pipeline.json` | Opus 5.5, high |
| `/triage-runs taskNN` | records both run scores, maps each run's losses result by result, replays the platform's Holistic Audit v6 on the pair beside it, routes the build, drafts the answer to the form's Valid Stump? question per hard step | medium |
| `/holistic-check taskNN [determinism]` | the platform's Holistic Audit v6 replayed in-house through the `determinism-judge` (holistic mode on the saved pair; `determinism` for the pre-platform pass): the predicted verdict, score and must_fix, recorded and flagged, nothing fixed | medium (the judge on Opus 5.5, high) |
| `/fix-determinism taskNN <finding>` | closes a fork on a result (a run's defensible alternative or a judge finding) | Opus 5.5, high |
| `/fix-rubric taskNN` | the losses were analytical but the average is 50 or more: reworks the steps and asks so two hard steps carry the points | Opus 5.5, high |
| `/approve taskNN` | the mechanical sign-off before upload (heart, surface, precut, effort, leak verdict) | medium |
| `/leak-check taskNN` | `leak.py` plus one isolated reader | the reader on Sonnet 5.5 at medium (its agent definition); the skill sets no effort, because `/build` reads it mid-turn |

**The brain and the body are different models** (`build-pipeline`, Effort per role). The `stump-architect` (Fable
5.2 at xhigh) designs the core: three or more independent steps, two or more of them hard,
whose stumps the review's strongest run loses,
proved in `generator/core.py` and handed over as the note's `## Stump core` and `## Build brief`. It works by
`stumping/references/core-method.md` (level 5 as an exposure matrix of members against judgments, five questions
asked of every factor of each member's figure, three stumps kept on different axes) and its core.py ends on
`stumping/corelib.py`, which grades the core level 5, level 4 or fail, prices every route on the v6 rubric, and which
`precut.py` runs. The build (Opus
5.5 at high) executes that brief and moves nothing in it; whatever touches the core goes back to the architect. The
`determinism-judge` runs on Opus 5.5 at high (it replays the platform's holistic audit: determinism mode before the
runs, holistic mode on them), the leak reader on Sonnet at
medium, the run triage on Opus at medium, each set in `.claude/agents/` or on the `Agent` call. Fable 5.2 is the
design's model and no other role's: no judge, reader or triage thread is spawned on it. No isolated thread runs on
the model's own initiative; the commands above license the ones they name.

## The workflow

```
0 INTAKE   the assigned domain (one of the 27: the 21 subdomains and the six of Batch 5, or a starter
           kit's) and analysis type (one of the nine); status.py new for the number
                                                                              pipeline.json DRAWING, doctrine throughout
1 DRAW     guard.py recent, coverage and mechanisms; the strategy atlas; the weight and answer shape not leaned on
           recently; the stump screen on paper (five or more candidate traps through its twenty-two tests, the three
           strongest that open different members kept, stumping/references/stump-screen.md) and the core proved
           in generator/core.py (stumping Part 1d); the card (answer_shape, weight,
           chain_signature) through guard.py check, then register             COMMIT "DRAWN (taskNN)"
2 DESIGN   the Stump core and the Build brief, the independent steps and the alternative paths, the
           results chain, the hidden factor record, the effort test on
           paper, the data provenance, the template check, fork and closure tables, the asks, prompt.txt
           gate: precut.py exit 0 and core.py exit 0         (stages 0 to 2: the stump-architect, Fable 5.2 xhigh)
3 BUILD    generator around core.py (simulating the real process), pack, goldens, effort.json, submission.md
           (stages 3 to 5: the build thread, Opus 5.5 high, executing the Build brief)
           gate: generator checks, verify, two byte-identical builds, effort.py, figures_check.py, the realism
           sweep, golden-realism, reduce-house-fixes, leak.py, guard.py surface and heart (or python3 gates.py taskNN)
4 CHECK    the leak reader and the determinism judge (determinism mode: the holistic audit's Step 0, Parts A
           and B) spawned together in the background;
           every finding fixed in the generator in one pass; re-judged once only when a fix moved a graded figure,
           the prompt or the pack
5 READY    every gate re-run on the final cut; target.zip and the golden ZIP from the final rebuild; the author
           rewrites the prompt for voice, uploads it and target.zip           COMMIT "READY (taskNN): <call>"
6 RUNS     /triage-runs saves both responses (status RUNS), maps the losses result by result, replays the
           platform's Holistic Audit v6 on the pair beside the triage (recorded and flagged, nothing fixed on
           it), writes the Valid Stump? answer per hard step into submission.md directly after the Final
           Recommendation (mandatory, before the scores, the stump gate), records both scores and routes
           (submit, /fix-determinism, /fix-rubric, a surface trigger rebuilt as analysis, or redesign
           from 2)
7 SUBMIT   triage SUBMIT, the Reward block filled, the paste in order (Final Recommendation, How is each model
           stumped? from stage 6, Supplementary Questions, Step-by-Step, Alternative Answers / Paths), submitted
                                                                      COMMIT "SUBMITTED (taskNN): ..."
           the review result later: APPROVED or RETURNED                      COMMIT "APPROVED" / "RETURNED"
```

A build has two hands. The architect designs the core and proves it in numbers before any pack exists; the build
thread executes the brief, and a repair of the pack is done where the context already is, while a repair of the
core goes back to the architect. `python3 .claude/skills/build-pipeline/gates.py taskNN` runs every free
gate in one pass and prints one summary; run it instead of the scripts one by one.

**Speed comes from killing weak ideas on paper** (`build-pipeline`, Speed): the stump screen before the card, the
core proved in `generator/core.py` before the generator is written, one review pass by the reader and the judge
together, and no gate or agent re-run that a fix did not touch.

**The fingerprint guard is mandatory and free.** The card is registered the moment the draw is fixed. The approved
Sulfur builds in `stumping/references/shipped-ledger.md` (task457, task2, task14, task20, task9 and task26, one row
each) are the already-submitted baseline: a build that repeats an approved build's driver, shell or data structure is
a duplicate.
Personas come from `guard.py names`, never typed. **Every card carries the client's skeleton** (decision form,
deciding lessons, detection, resolving moves, file roles, answer pattern): `fingerprint/skeleton.py`, run inside
`guard.py check`, refuses a near copy, a templated build or a variant of anything on file, of the slot's own lineage
or of any task the client has shown us (`fingerprint/corpus/client_skeletons.json`: the templating page's pairs, the
17 depth-scale tasks, the 17 examples, the three approved review sheets of 2026-11-14), and a deciding lesson the
dataset already teaches twice; the client swaps the nouns and counts, so a new setting never clears it.

**Determinism is a construction, not an inspection**: invoke `determinism-check` while the results chain and the
generator are written. Its judge is spawned at stage 4, by `/fix-determinism`, or when the author asks (determinism
mode), and by `/triage-runs` and `/holistic-check` once both runs are saved (holistic mode).

## Git: one branch, and everything a session did is pushed

The repository is `https://github.com/sathyaNEU/sulphur.git`, branch `main`. No other branch, no pull request.

- **Every status commit lands on `main`, whatever branch a session starts on.** A session that was handed a working
  branch (by its harness, a setup step or a default) still commits and pushes `DRAWN`, `READY`, `RESHIPPED`,
  `SUBMITTED`, `APPROVED`, `RETURNED`, `PAUSED`, `RETIRED` and `SKILLS:` commits to `main`: check out `main`, `git pull
  --rebase origin main`, commit there (or bring the work over with a rebase or cherry-pick), then `git push origin
  main`. Work left only on another branch is not shipped, and no pull request is opened for it.
- **Whatever a session did is committed and pushed before it hands back** (the author's rule, 2026-11-21: "if you
  did something always push to git"): nothing a session changed is left only in the working tree, whether or not a
  status moved. The author looks for the work on GitHub, not in a session's tree.
- **A status change takes its status commit**: `DRAWN (taskNN)`, `READY (taskNN): <call>`, `SUBMITTED (taskNN):
  <call>, runs <x> and <y>`, `APPROVED (taskNN)`, `RETURNED (taskNN): <why>`, `RESHIPPED (taskNN): <what moved>`,
  `PAUSED (taskNN)` with the resume step in `pipeline.json` (when a session ends mid-stage), `RETIRED (taskNN)`.
  **Work between two statuses is committed under the status the build's `pipeline.json` holds, with what moved**
  (`RUNS (taskNN): both responses on file, the stump question answered`, `DESIGN (taskNN): ...`, `BUILD (taskNN):
  ...`). A skill change is its own commit, `SKILLS: <the rule>`. No commit is cut while an agent or a background
  job is still writing, and another session's uncommitted files in the same tree are never staged.
- **Each commit carries every artifact that status touches**: the task folder, its card, and from READY on
  `target.zip`, the golden ZIP and `golden/` added with `git add -f`. Stage paths by name; never `git add -A`.
- **Before every push**: `git pull --rebase origin main`, then push. Never force-push or rewrite history; never
  commit `.cache/` or anything `.gitignore` names.
- Status lives in each build's `pipeline.json` (`DRAWING`, `DESIGN`, `BUILD`, `READY`, `RUNS`, `SUBMITTED`,
  `APPROVED`, `RETURNED`, `PAUSED`, `RETIRED`); `python3 .claude/skills/build-pipeline/status.py` prints the board.

## Task numbers

Sulfur builds are numbered from `task1` up (`status.py new`). The platform's tier sets how many run at once (one at
Tier 1, three at Tier 2, six at Tier 3).

## How a build is worked

1. **Deliver before bookkeeping.** Finish and hand over what was asked; only then skill lessons, house fixes or
   memory.
2. **One design note per build, with an append-only `## Tried and rejected` section** (that exact heading). When an
   approach dies, add one line: what was tried and why it died, written when it is abandoned. The note's shape is
   `stumping/references/design-note-template.md`.
3. **No backups, snapshots or versioned design docs** in a task folder. Allowed beside the note: `pipeline.json`,
   `metadata.json` (outside `target/`), `generator/figures.json`, `generator/effort.json`, the leak, determinism and
   triage reports, `runs/`. A build that cannot be rebuilt from its generator has a broken generator.
4. **Builds cut under the retired single-deep-step design** (task1 to task14) are not re-shipped as they stand:
   `precut.py` marks them, and each is re-rooted to a results chain before any upload or re-ship.

## Standing rules

- No em dashes anywhere in the repo. Use a comma, or parentheses for an aside.
- **Containers are scrubbed by construction, and checked before every ship.** Every shipped PDF is exported by a word
  processor (`reduce-house-fixes/scripts/writers/officepdf.py`), never FPDF, ReportLab or matplotlib and never
  relabelled; every workbook, document and deck passes through `writers/postprocess.py` (shared strings, the
  application's dialect, no library template, its own creator and stamps); no two files share a stamp and both zips
  carry each file's own save time. `audit_containers.py taskNN` exits 0 on the final cut before any READY,
  RESHIPPED or upload (`reduce-house-fixes` H1).
- **No dollar sign before a digit in a skill body.** The skill loader reads `$0` to `$9` as argument placeholders.
  Write the unit in words (`USD 38M`).
- Every figure in `submission.md` recomputes from `target/`, and a figure shared by two deliverables agrees in both
  to the same rounding.
- Skills state the current spec only: rules rewritten in place, no changelogs, no dated blocks. Build IDs and
  measured numbers stay where a rule stands on them. A Mark build ID cited in a skill is Mark's measured record.
- `guidelines/client/` is the client's export. Where it is newer than a skill, the client text wins and the skill
  is brought up to it in a `SKILLS:` commit.
- **The prompt: write it correctly, the author rewrites it for voice.** The project lead returns prompts that spell
  out the method, name the attached files, carry context the files already hold, or say who is asking, and runs a
  three-strike policy on LLM-sounding prompts (warning, then one task a week, then offboarding). So the draft is
  short and direct (one plain paragraph under 1,000 characters, question first, no rounding instruction), and it is
  correct and leak-free: it pins the question, what each result is (population, outcome, window, unit), the
  deliverables by type ("a spreadsheet and a few slides"), never dictates rounding (each graded figure's precision
  and band are stated in the answer blocks), and never names the method, the
  comparison, the adjustment or a step, never warns, never names an attached file ("see the attached ZIP" or
  nothing) and never says who is asking. The author always rewrites it in their own words; the rewrite comes back
  through `voice-check.py --rewrite` (leaks fail, voice only warns) and `leak.py` (`guide-to-prompt`, `leak-check`).

## Current spec

**Determinism is literal and per result.** The judge executes the shipped text word for word. Every constant the
golden shares with the world is filed or measured (the note's `## Pinning list`), and every modelled transport is
rebuilt across a variant battery of twelve or more that files one answer, before anything is priced. Each result's
estimand (population, including members not yet observed, outcome, window, unit, comparison) is filed so its literal
execution is the golden; the method stays open. Every result is pinned by the data or a stated convention, with a band
where reasonable methods differ: the rivals are run, not argued, and every defensible rival lands inside the band or
is ruled out by named data. Every term and convention has a row in the design note's fork table, closed by a sentence
or `same call`, asserted in `checks.py`; `precut.py` refuses an open one. The grader compares every figure to the
correct value with no follow-through credit: a cascade inside a step costs the whole step, nothing is graded across
steps, and a Combine figure is not graded; the chain is designed so a hygiene slip costs nothing and a lost stump
costs every figure of its own step (`supplemental-stumping` Part 1).

**The next-level contract** (every card registered from `skeleton.RULE_FROM`, 2026-11-11; a WARN for builds filed
before it): the card's skeleton clears `skeleton.py check`; the design note carries `## Frontier check` (`Precedents:`,
`Shallow path checks:`, `Assumption made false:`, `Forcing:`, `Noun swap:`); `effort.json` cites a precedent for every
careful-column loss and records `forcing` on both sides; `precut.py` and `effort.py` refuse any of them missing.

**Every chain is bespoke.** The results come from the dataset's own structure, and the design note says why in one
data-native sentence. The client's examples, strategies and worked illustration are direction, never templates:
copying their steps onto a new topic is a reskin.

**Data** (`dataset-generation`): generated data is the house route and is fine when it is business-realistic and
behaves like the real thing throughout: the generator simulates the real process (the organisation's systems, the
physics, the people), so the files carry many genuine patterns and noise, several genuine problems of different kinds
produced by the process, and benign oddities that decide nothing; no effect is added only where it decides a result.
Public data used as is is welcome where it fits, with its source and license. Either way: 10 or more real, usable
files (system files do not count), in 2 or more file categories (spreadsheet, database, text, image, code; archives do
not count but their contents do); real breadth where it is natural (many units, series, runs or files, so deciding
what to look at is work); at least 2 large, messy files, both CSV: one of 20,000 rows or more, and one that runs 10 to
20 printed pages or more; at least 2 distractors that look relevant and are unused, never labelled in a file name or
anywhere inside the ZIP; cross-file reasoning required; source, pull date and license recorded in `metadata.json`
(outside the ZIP); nothing LLM generated or padded, and no file that reveals how the task was built or exists only to
carry a trap (the client's Input files check: no junk or build residue, no stray working copies, no library, AI or
codename in any file's metadata, no "synthetic", "golden", seed, placeholder or example-domain text in any file).

**Deliverables**: a structured set of results in one of the fourteen answer shapes, with a recommendation on top
where the decision needs one; one to three files in formats a real analyst would produce for the reader who will use
them (not `analysis_report.pdf` by default); a visual where it makes the results read at a glance. **The house set
is a CSV, a workbook and at most a deck.** A written document (a memo, a note or a report, as Word, PDF or
Markdown) is the rare exception, asked for only where the decision's reader could not use a workbook or a deck,
with the reason in the note; the call sits on the workbook's first sheet or the deck's first slide
(`guide-to-prompt` section 2; `voice-check.py` and `guard.py check` warn on one).

**Asks**: the results, asked for, as **one to four hard, multi-faceted supplementary asks** (the page of 12/07:
"rather than a long list of easy ones"); each resolves to several gradable answers (many rows, periods, segments or
calculations), its unit inside the asking sentence and no rounding instruction (the answer blocks state each figure's
precision, with its band where reasonable methods differ). The prompt asks for each independent step's result in the
decision's words ("ask for the result of each step so each can be graded on its own"), and for what the estimates are
used for (the figure for every member, the rejected option on the same footing); it never asks for a count, a total or
a table every run rebuilds, and never for a figure that needs two steps right (that is Combine work, not graded), so a
run that lost a step's stump gets that step's asks wrong and keeps the others (`supplemental-stumping`).

**Answer blocks** (`submission-writeup`, the page of 12/07), in the paste's order: Final Recommendation (one or two
sentences, first, the call and what it rejects, no figure stacked into it); once the runs are back, and mandatory from
then, How is each model stumped? directly after it (the form's Valid Stump? question, per hard step the runs missed:
Where it fails, Why it's fair, Why it takes reasoning, from the responses' own text); Supplementary Questions (one
numbered entry per ask, one to four, each entry carrying its figures, and each requested file's look in one line);
Step-by-Step ("Independent step 1" to "Independent step N", each with numbered sub-steps giving the method and the
figures and ending in its result, no step using another's result, then an optional Combine; the only block that
carries the counts and bases every route reaches, closing on why no other conclusion survives); Alternative Answers /
Paths (up to six valid routes with the figure each gives, or why the method is forced; one or two tempting wrong
approaches with the figure, the decision and what rules each out). There is no Critical Components block. **The golden
ZIP holds exactly the files the prompt requests**, every asked answer as text in one of them and nothing decisive only
in an image, one set of numbers everywhere, nothing LLM-looking (`golden-realism`).

**Rubric**: built by the platform from the prompt, the Final Recommendation, the Supplementary Questions and the
Step-by-Step, on the v6 shape (the recommendation 15, the steps about 75 at 20 to 30 each, instruction following and
small asks about 10). Edit a criterion only when it is clearly wrong or missing, then re-run the evaluation.

**Domains and analysis types**: the client's seven major domains and 21 subdomains
(`guide-to-prompt/references/domains/`, client text in `guidelines/client/domains.txt`), and since 2026-12-07 six
Business Operations and Finance domains (Supply Chain & Logistics; Accounting, Audit & Compliance; Property & Real
Estate Management; Purchasing & Procurement; Project & Administrative Operations; Retail Store Operations), 27 in all;
the six are filed by name in `vocab.json` (`client_domains_batch5`) until the client's page for them is filed. Tasks
are claimed on the client's Tasking Hub, and every starter kit there is used once only. One domain, one analysis type,
one decision. **The nine analysis types**, assigned by the client: Descriptive & Distribution Analysis; Comparative
Analysis & Explanation; Anomaly Detection & Diagnostics; Root-Cause Analysis; Experiment & Causal Analysis
(over-represented across the program, so give the others a turn); Forecasting & Predictive Modeling; Opportunity
Sizing & Decision Support; Data Extraction & Conformation (ETL / Pipeline Build); Data Quality, Monitoring & Alerting.
The client's most wanted: root cause and debugging of complex systems (training runs, services, pipelines, fleets),
forecasting and prediction, and comparing things and explaining the difference. Which task types serve Comparative
Analysis & Explanation is a house mapping in `vocab.json`, not client taxonomy.

**Gate G**: no shipped artifact ranks the candidates on the decision question and gets it wrong. The difficulty
survives deleting every wrong number from the pack. **The call is forward facing by default**: a quantity about a
window not yet closed; a retrospective call is legal with its reason in the design note.
