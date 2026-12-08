---
name: submission-writeup
description: Draft or revise submission.md, the Sulfur answer blocks the author pastes into the platform, and every golden deliverable in the golden ZIP. Invoke whenever a submission.md is being written, rewritten, extended or reviewed for a task folder, including when the request just says "write the submission", "draft the answer", "do the golden for taskNN", or when a review says a block is thin. Carries the blocks of the client's form of 2026-12-07 in order (Final Recommendation, the call and the alternative it rejects with no figure; Supplementary Questions as one numbered entry per ask, one to four, every figure belonging to one step; Step-by-Step as "Independent step 1" to "Independent step N", three or more, each with numbered sub-steps showing the method, the figures and the hurried analysis it rejects and ending on its result, no step using another's result, then an optional Combine with the independence as figures and why no other conclusion survives; Alternative Answers / Paths, up to six valid routes with their figures or why the method is forced, then one or two tempting wrong approaches with the figure, the call and what rules each out; no Critical Components), the answer to the form's Valid Stump? question, How is each model stumped (per hard step the runs missed: Where it fails, Why it's fair, Why it takes reasoning), written from the runs and kept first after the Final Recommendation, the rule that every figure is emitted by the generator and recomputes, and the golden ZIP rules (exactly the files the prompt requests, every asked answer as text, one set of numbers).
---

# Writing the answer blocks

`submission.md` holds the four blocks the author pastes into the platform's Final Recommendation, Supplementary
Questions, Updated Step-by-Step and Alternative Answers / Paths fields, and, mandatory from the moment both responses
are saved, the answer to the form's Valid Stump? question, directly after the Final Recommendation. The rubric is
**generated** from the prompt, the Final Recommendation, the Supplementary Questions and the Step-by-Step (the page
of 12/07, section 1; the Holistic Audit v6, C1) on one shape: the recommendation one item of exactly 15, the call
only; the independent steps about 75, each step with everything that fails with it 20 to 30 and never above 30;
instruction following (files present and named, sheets, sections, format, 1 point each) and small supporting asks
about 10; nothing graded across steps and no follow-through credit. The Alternative Answers / Paths box sets the
bands (its valid routes' figures) and is checked for real pins (its wrong approaches). So these blocks decide what
the runs are graded on: **each step's result is stated plainly in its own section and asked for by the prompt**
(`supplemental-stumping` Part 1), each a result a run that skipped that step's work gets wrong, and a run has to miss
two hard steps and the call to land under the bar.

## Every figure recomputes, and is emitted, never typed

A determinism grader recomputes every figure in every block from the shipped files, and in Mark typed figures and
steps that read differently when followed literally were twelve of sixteen write-up findings in one window of judge
reports. Every extra figure is one more claim that can fail.

- The generator writes `<task>/generator/figures.json` (the call, each component, each step result, each
  supplementary answer, every result of the chain, and the careful but hurried pass's answer, as the blocks state
  them); the blocks are drafted from it,
  and this fails the build on any number absent from it:

```
python3 .claude/skills/determinism-check/figures_check.py taskNN
```

- **Cut incidental figures, never owed ones.** Every figure a step's result or an ask owes stays (each is a
  criterion). A figure that only shows working (a sub-count, a denominator) goes, except where a sub-step needs it to
  show a result's hard move.
- **The Supplementary Questions and the steps' result lines state the core's graded figures and no others, and the
  Final Recommendation states none.** Each figure there becomes rubric evidence for its step, and a figure every
  route reaches (a joined count, a rebuilt total, a cleaned base, a reconciliation) is a point the run that missed the
  call still earns (`supplemental-stumping` Part 0). Those figures go in the numbered sub-steps, where the reviewer
  reproduces them and no criterion is generated. For a build with a `generator/core.py`, the stated figures are
  its `figures` list.
- **Reproducible, not low-level.** Steps name the file and the method that produce each result; they do not walk
  arithmetic, restate the files' conventions or narrate cleaning. A convention needing a paragraph belongs pinned in
  a shipped file.
- **An estimate's clock time is never graded.** A changepoint, an onset or a peak moves by tens of minutes between
  sound methods (task6: the independent verifier's rolling median dated every December onset 15 to 55 minutes earlier
  than the golden's changepoint, with the same owner and the same order), and a run that names the right cause at
  another minute is then marked a near miss, a surface loss. So the answer blocks grade what the data force (the
  owner, the order of the rises, the side of a line) and state no clock time; a golden file may give an "about" time
  as the analyst's own dating. Run a second method's dating before any time goes near a block.

**Order:** build, `determinism-check`, this skill, `golden-realism`; never before the analysis is done.

## The blocks, in order

| # | Block (platform field) | Length |
|---|---|---|
| 0 | `## Tags` (not pasted; for the card and the domain field) | 2 to 3 lines |
| 1 | `## Final Recommendation` | 1 or 2 sentences: the call and the alternative it rejects, no figure |
| 1b, mandatory once both responses are saved | `## How is each model stumped?` (the form's Valid Stump? question), the very next block after the Final Recommendation | per hard step the runs missed, under its step label: Where it fails, Why it's fair, Why it takes reasoning |
| 2 | `## Supplementary Questions` | one numbered entry per ask (one to four), each entry its figure lines, grouped by file |
| 3 | `## Step-by-Step` | "Independent step 1" to "Independent step N" (three or more), each a few numbered sub-steps ending on its `Result:` line; then an optional `Combine` |
| 4 | `## Alternative Answers / Paths` | up to six valid routes with the figure each gives (or one line on why the method is forced), then one or two tempting wrong approaches |

Nothing else goes in the file: there is no Critical Components block (the client removed it on 2026-12-07) and no
Recommendation section inside the Step-by-Step. The stump block is written from the runs, never before them, and
never left out after them: it is the first thing after the Final Recommendation, in the file and in the paste, from
the moment both responses are saved (below, "How is each model stumped?"). **Not written:** a format rationale, a
justification block, a golden listing, key assumptions, an AI disclaimer, a chat-style introduction, placeholders or
TODOs. `steps_block_check.py taskNN` (gates.py's `steps` gate) checks the order, the labels, the result lines and
the box.

### House prose and layout rules (approved style + 2026-12-07 spec)

Approved tasks (`task26/submission.md`, `task9/submission.md`, `task20/submission.md`) set the scannable house rhythm,
adapted to the 2026-12-07 headers and v6 rubric rules:

- **Zero markdown tables anywhere in `submission.md`.** Use `### <file.ext>`, a one-line description of what the file
  holds, and numbered asks (`1.`, `2.`) with concise one-line `a.`, `b.`, `c.` entries per member or metric.
- **No figures, bullet lists, or multi-paragraph essays in `## Final Recommendation`.** Keep it to one or two plain
  sentences: the call and the alternative it rejects, in words only.
- **No giant wall-of-text blocks in `## Step-by-Step`.** Each `Independent step N` uses 3 to 5 short numbered sub-steps
  (1 to 2 crisp sentences, roughly 20 to 55 words each) stating the file, method, and figure, ending on `Result: ...`.
  Never pack five file cleanings, four parameters, and three refutations into one 600-character run-on paragraph.
- **Plain scannable lines in `## Alternative Answers / Paths`.** Number each valid route and each tempting wrong
  approach on a single crisp line (route, figure, call, and refuting fact); never build a table or bold-prefix essay.
- **No pre-run stump placeholders and no `## Critical Components`.** Write `## How is each model stumped?` only after
  both platform responses are saved under `runs/`, and never include `## Critical Components`.


**0. Tags.** The Sulfur major domain and subdomain in the client's exact wording (`guidelines/client/domains.txt`,
or the Batch 5 domain's name as the Tasking Hub gives it), the task type, and the objective. No scenario recap.

> **Domain:** Biomedical and Health Sciences, Epidemiology & Public Health (disease surveillance).
> **Analytical objective:** Anomaly Detection & Diagnostics.

**1. Final Recommendation.** The call first, stated as a call, with no conditions and no "subject to"; a hold is a
call ("Fund none of the three programs this cycle"). Then **the alternative it rejects**, named, and in a clause why
it fails, in words. No figure, count or band: the audit grades this block as one item of exactly 15, "the call only,
never stacked with its own figures" (Holistic Audit v6, C1 rule 3), and a deciding figure stated here is either
graded twice or a Combine figure graded across steps. Where the answer is a set of results with no single call (a
timeline, a bridge, a flagged set), the recommendation states the action the results support. This block answers
the main recommendation only, and there is one main recommendation.

> **Send the winter outreach team to Harlow district, not Brenton.** Brenton leads only on the raw count, which its
> doubled testing inflates, while Harlow's recent onsets are still rising once the late reports are in.

**2. Supplementary Questions.** One numbered entry per ask, in the prompt's order, and the prompt makes one to
four of them (the page of 12/07: "1 to 4 hard, multi-faceted supplementary asks rather than a long list of easy
ones"). An entry opens on the ask in a few words and then gives its figures, one line per member, period or option
as `a.`, `b.`, `c.` under the number. Every figure belongs to exactly one independent step (the step whose stumps move
it), and the audit merges one step's many members into one or two criteria on "at least N of M", so the lines are the
evidence and the step's share is the price. Entries are grouped by file under `### <file.ext>` (the golden file's own
name; the prompt asks for it by type), in the exact unit asked, at one precision with its band where reasonable
methods differ (the prompt dictates no rounding; a modelled figure's band is at least 3 per cent of its value each
side). Where an ask is a requested file, the answer **describes how that file should look** in one line (its rows
and the figures in it), then gives the figures. Every described feature of a file or a chart (a column list, an
ordering, a colour, where the visual sits) becomes a one-point instruction-following criterion every run earns, so
the description is as short as the reader needs. Each answer is graded at the main call's bar: it reproduces and is
uniquely forced.

> ### district_excess.csv
> Twelve rows, one per district, sorted by excess cases a week, highest first; columns district, raw weekly
> cases, testing-adjusted excess (whole cases), 90 per cent interval (whole cases).
> 1. Excess cases a week in each district, with its 90 per cent interval:
>    a. Harlow 41 (interval 33 to 49).
>    b. Brenton 9 (interval 2 to 16).
>    c. ...

- **Concise is not summarised.** An ask owing a row-set gets every row, every column value named, in the
  deliverable's order.
- **No figure that needs two steps right.** A total across steps, the call's own margin or a member's figure two
  steps move is Combine work: the audit grades no criterion across steps, so it is never an asked figure. It sits in
  the Combine section, where nothing is graded.
- **Never a markdown table** (pipes break, wide tables wrap, odd tables are an LLM tell).
- A figure in two places has the same rounding in both; compute it once in code and carry it.

**3. Step-by-Step.** The block the format check reads (the page of 12/07, sections 1 and 6): sections labelled
`Independent step 1`, `Independent step 2`, `Independent step 3` (and more), each with numbered sub-steps giving the
method, the shipped file it reads and the figure it produces, and **each ending on its result**, stated plainly with
its unit and band: the rubric is built from this block, the prompt, the Final Recommendation and the Supplementary
Questions, so a step's result that is not stated here is not graded. Each section opens on the quantity the step
produces, in the deliverable's words ("Independent step 2: Onsets in the last three weeks once every report is in").
Four rules:

- **No step uses another step's result.** A step names no other step and reads no other step's figure; a step whose
  result needs another's is part of that step (the pair test). Only Combine brings results together.
- **Each step owns its figures.** The result line states the figures the prompt asks for from that step and that its
  own stumps move (`generator/core.py`'s `figures` with their `step`), two or more criteria a step, never a count, a
  rebuilt total or a base every route reaches (those sit in the sub-steps, where the reviewer reproduces them and no
  criterion is generated).
- **The answer, not the method, on the result line.** "Result: the restated 2023 baseline is USD 4.2M (band 4.0 to
  4.4)", never "Result: restate the baseline". The method lives in the sub-steps.
- **The hurried analysis it rejects, at each hard step.** The sub-step that makes the judgment states which
  comparison, model, adjustment or check, why the data rule out the simpler route, and the hurried method's figure
  from `figures.json` beside the golden's.

> **Independent step 1: Testing-adjusted excess cases a week by district**
> 1. Ranked districts on raw weekly cases from `case_line_list.csv`: Brenton leads at 63 a week (the hurried read).
> 2. Joined `lab_testing_volumes.xlsx`: Brenton's tests doubled while positivity stayed flat, so a share of its rise
>    is ascertainment; fitted weekly cases on tests and season in each district and took the excess over the fit.
> 3. Result: excess cases a week, Harlow **41** (90 per cent interval **33 to 49**), Brenton **9** (**2 to 16**).

Then **Combine** (optional, and in every build of ours): a few numbered lines on how the step results come together
into the call (none of them graded), **the independence as figures** from the core's lattice (the headline figure and
the call with each step left out alone, and in pairs where the call needs them together: "with the testing correction
and without the reporting completion the call is Brenton at 63; with the completion and without the testing
correction it is Carrow at 48"), which is what the client's hardest examples show and what the auditor's pair test
reads, and in two to four sentences why no other conclusion survives the prompt, the files and standard domain
knowledge, naming each rival method and the fact that rules it out. Where one margin is thin, it says which and by
how much.

- Cite where a convention is pinned ("per the surveillance protocol"), never restate it. A convention a competent
  analyst could reverse is an unpinned fork, fixed in a shipped file.
- Name only files the pack ships, by their pack names, or the grader finds missing input.
- Where a messy-data handling moves a graded figure, one sub-step names the handling and the files it joins, so the
  grader can verify it; it never reads as the reason the call holds.
- End each sub-step in a figure or finding, never an intention ("Analyzed the cohort data" is not a sub-step).
- Every random step (a bootstrap, a simulation, a random split) states its seed in the sub-step that uses it, and the
  call is the same across seeds (the audit's reproducibility line).

**4. Alternative Answers / Paths.** The box the audit reads first in Part B (the page of 12/07, section 9), drafted
from the design note's `## Alternative paths` and `generator/core.py`'s family and shortcuts, every figure from
`figures.json`:

- **Valid routes**, up to six, on the hard steps: another way a competent analyst could answer the step and still
  reach the call (a different denominator, window, outlier rule, model or reading of a prompt sentence), each with
  the figure it gives. These figures set the rubric's bands, so every one of them sits inside the band the step's
  result line states, or the band is widened. Where the method is forced, one line saying why instead.
- **Tempting wrong approaches**, one or two: the route, the figure and the call it produces, and what rules it out:
  a quoted line from the prompt or a shipped file, a data check only the golden's reading passes (with its figure),
  or the field's standard practice. "It fits better" rules nothing out unless a shipped document says that is how
  the method is chosen.

A valid-looking route that reaches another answer with nothing ruling it out is a fork: pinned in the prompt or a
document through `/fix-determinism`, or both answers accepted, before the build ships; one that lands across the line
is a knife edge and goes back to the architect. One line per route, never a table.

> Valid routes. 1. A negative binomial fit of cases on tests in place of the Poisson: Harlow 40, Brenton 10, same
> call. 2. Positivity-weighted excess on a four-week window: Harlow 43, Brenton 8, same call.
> Tempting wrong approaches. 1. Raw weekly cases: Brenton 63 against Harlow 52, the call goes to Brenton; ruled out by
> `lab_testing_volumes.xlsx`, where Brenton's tests doubled while positivity held at 4.1 per cent.

## The golden ZIP

- **Exactly the files the prompt requests, in the requested formats, and nothing else.** If the prompt asks for a
  workbook and a CSV, the ZIP holds those two files. The files are a CSV, a workbook and at most a deck; a written
  document is the rare exception the prompt asks for with a reason (`guide-to-prompt` section 2), never added by the
  build. A missing file, an extra file or a mismatched format blocks confirmation on the platform. Every asked answer
  appears as text in one of those files, and nothing decisive sits only in an image (the page of 12/07, section 3).
  Name it `golden.zip` in the task folder, built from `golden/` by the generator.
- **One set of numbers everywhere**: every answer, every step's result, every route in the box and every table and
  chart in the golden files agree exactly, same rounding. A grader diffs them against each other.
- **Business-realistic is a gate**: once figures are frozen, run every golden through `golden-realism`.
- **The recommendation is unmissable** in the files, never inferred from output: one sentence on the workbook's
  first sheet or the deck's first slide, naming what it rejects.
- **A code deliverable prints each step's result figures**, not only the answer.
- **Prefer code-produced artifacts** (a library chart, a script-written workbook, an emitted CSV); a chart in a text
  deliverable still comes from the script.
- **Nothing extra**: no answer to an ask the prompt did not make, no AI disclaimer, no placeholder.
- **Show the routes where the deliverable allows**: a short table in the golden of what each tempting shortcut gives
  beside the golden's figure (the client's reviewers praised "a routes sheet shows each shortcut's result, so the
  reasoning can be checked end to end"), so careful partial work earns visible credit; inside a requested file, never
  as an extra one.

## How is each model stumped?

The submission form asks it as the `Valid Stump?` field, and the answer is the first thing in the paste after the
final answer. The page of 12/07 (`guidelines/client/guidelines-2026-12-07.md`, section 8, verbatim):

> Answer three things for each hard step the runs missed:
> - **Where it fails:** which step the run got wrong, and what it did instead.
> - **Why it's fair:** where the evidence sits in the data or docs, and why a careful analyst would find it.
> - **Why it takes reasoning:** the analysis needed to get it right, and why it stays hard even once you know what to
>   look for.

It is written after the runs, from their own text (both responses are saved under `runs/` first; `run-triage` drafts
it in `runs/triage.md`), and **kept in `submission.md` under `## How is each model stumped?`, directly after `## Final
Recommendation` and before `## Supplementary Questions`**. Until the runs are back the file holds the tags and the
four blocks.

**It is mandatory, and it goes in the moment the pair is saved.** It does not wait for the scores, the rubric or
the verdict, and no route skips it: `/triage-runs` saves both responses, sets `status` `RUNS` and writes this block
into `submission.md` in the same pass, so every paste handed to the author carries it, in order, between the Final
Recommendation and the Supplementary Questions. A pair that cannot be defended (one hard step missed between both
responses, a surface loss) still gets its honest block, and the triage verdict says what that means. The gate:

```
python3 .claude/skills/submission-writeup/stump_block_check.py taskNN
```

It is `gates.py`'s `stump` gate. From `RUNS` on it fails a `submission.md` with both responses on file that lacks
the block, repeats it, places it anywhere but directly after the Final Recommendation, leaves out a response by
name, runs under 250 words, names no hard step by its Step-by-Step label, lacks one of the three parts, or quotes a
phrase that is in neither saved response, the prompt nor the generator (a block left over from an earlier pair). A
pair on file at an earlier status is a WARN: either the status and the block are owed now, or the pair belongs to an
earlier cut and is archived under another name or recorded in `runs.void`. `--all` lists every build.

A build whose blocks are emitted by its generator emits this one as well: the responses' figures and words are held
in the generator exactly as the responses write them, the golden's come from `figures.json`, and the generator's
checks find every quoted figure and phrase in the saved response, so a rebuild keeps the block and cannot leave it
stale. It is not a graded block: `figures_check.py`, `leak.py` and `freeze.py` read the graded blocks by name and
pass over it, and the determinism judge does not read it.

One section per hard step the runs missed, headed by the step's own label as the Step-by-Step gives it
(`**Independent step 2: Onsets in the last three weeks once every report is in**`), in step order, each with the
three parts as labelled paragraphs (`**Where it fails.**`, `**Why it's fair.**`, `**Why it takes reasoning.**`),
then one closing line on the independence. The bullets below are what goes into them:

- **Where it fails**, taking each response by the platform's label (`Response 1`, `Response 2`): what the response
  filed for the step against the golden (its figure beside the golden's and the band, the member it files wrong),
  and what it did instead, in its own words where a short quote says it. A response that made the step is said to
  have made it, with what it still missed; a response that filed nothing is said to have filed nothing, with the
  working answer it reports and how far it got. **Quote the response where it names the choice itself**: a judgment
  call it flags, the right route kept as a sensitivity, counter-evidence it computed and set aside. That is the
  client's own picture of an analytical loss, in the model's words.
- **A route a response defends is ruled on, never waved off.** Where a response argues its route from a document's
  words, the section says what the document says, what the record shows against the route (a figure), and, where
  the other response read the same files the golden's way, quotes it. Before the block calls such a route a loss,
  the route is run in the golden's own estimators: if it moves a member across a line with the other steps right,
  it is a fork, and its figure and the fact that refuses it go on file (the fork table, a check, the Combine section
  and the Alternative Answers / Paths box) through `/fix-determinism` before the build is submitted.
- **Why it's fair**, with figures from the pack, never with assurances: where the evidence sits (the two files
  whose comparison shows it, with the figure), that the definitions the step rests on are the governing document's
  own and were read as written, and why a careful analyst would find it (what a response found of the evidence
  unprompted: a step one response reached is reachable). It answers the two unfair kinds the client returns: *not a
  planted defect* (the step's problem is how the records come to be and runs through every unit, shown by its
  footprint outside the deciding members, the note's hidden factor record; where the response's own cleaning counts
  match the golden's, say so with the counts: the loss came after the cleaning) and *not one sentence buried in the
  files*.
- **Why it takes reasoning**, as numbers and not as a claim: the obvious repair once the problem is seen, the wrong
  figure that repair still files, and the fact that refutes it (the box's tempting wrong approaches and their
  refusals), then what the estimate takes instead (what has to be built, fitted or separated), and why it stays hard
  once you know where to look. The closing line states the independence from the Combine section: each hard step
  alone moves a different member or figure, and which steps each response made and lost.

Written in plain words, every sentence carrying a figure or a quote, about 150 to 250 words a step (the client's
example runs about 90 words on one step for both runs). It names no method the prompt would have had to state,
never claims a loss the responses' text does not show and never lists a step a response made as missed. Every
figure on the golden's side comes from `figures.json`, never typed: the steps' results, the box's routes, and the
footprints and counts the fairness part needs (the hidden factor record's shares, the cleaning counts). A hard step
both responses landed gets no section; if that leaves fewer than two hard steps missed in each response, the build
is not submitted on this block's strength (`build-pipeline` stage 6).

## Rejection causes

LLM tells (em dashes, odd tables, white space, extra headers, filler such as *leverage, robust, seamless,
comprehensive*, hedging near the call); a figure that does not recompute; numbers that disagree between the blocks
and the golden files (the most common defect); padding; a step another valid method skips; an unpinned convention;
a conditional call or two main recommendations; a figure in the Final Recommendation; a golden ZIP whose file count
differs from the prompt's; a Step-by-Step with fewer than three labelled steps, a step that ends without its result,
uses another step's result or states a method on its result line, or a Recommendation section in it; a Critical
Components block left in; a Supplementary Questions block that reads as a long list of small asks, or that asks for a
figure two steps move; an Alternative Answers / Paths box that is empty, lists a valid route outside its step's
band, or rules a wrong approach out with "it fits better"; a stump answer that argues the design instead of quoting
the responses, that is not organised by hard step, or that counts a step a response made as missed.

## Checklist

- [ ] The four blocks plus tags in order (Final Recommendation, Supplementary Questions, Step-by-Step, Alternative
      Answers / Paths), and once the runs are back the stump block after the Final Recommendation; no Critical
      Components, none of the banned blocks (`steps_block_check.py` exit 0)
- [ ] Final Recommendation first, one or two sentences: the call and the alternative it rejects, why in words, no
      figure
- [ ] Supplementary Questions as one numbered entry per ask (one to four), each entry's figures one per line,
      grouped by file, each file's look described in one line, every figure belonging to one step, none needing two
      steps right
- [ ] Step-by-Step: three or more `Independent step N` sections, each with numbered sub-steps (method, file, figure,
      the hurried analysis rejected with its figure, every seed stated) and ending on a `Result:` line with its unit
      and band and no method clause; no step names or reads another; each step owns two or more asked figures
- [ ] Combine states the figure and the call with each step left out alone (and in pairs where the call needs them
      together) and why no other conclusion survives, naming every rival; nothing in it is asked for
- [ ] Alternative Answers / Paths: up to six valid routes with their figures, each inside its step's band (or why the
      method is forced), then one or two tempting wrong approaches with the figure, the call and a real pin each
- [ ] Mandatory once both responses are saved, before the scores and whatever the route (`stump_block_check.py`
      exit 0): `## How is each model stumped?` directly after the Final Recommendation, one section per hard step
      the runs missed under its step label, each with Where it fails, Why it's fair and Why it takes reasoning, both
      responses by name; every quote and figure in it found in the saved responses
- [ ] No figure every route reaches is stated in the Supplementary Questions or on a result line (counts, rebuilt
      totals and bases sit in the sub-steps)
- [ ] No incidental figure; shared figures agree everywhere to the same rounding
- [ ] The golden ZIP holds exactly the requested files; code prints each step's result; `golden-realism` run after
      the figures froze
- [ ] `figures_check.py` exits 0; no em dashes
