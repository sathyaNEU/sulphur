---
name: guide-to-prompt
description: Decide what to ask and write prompt.txt. Fit the assigned Sulfur domain (one of 27), a task type in it, the assigned analysis type (one of nine) and one of the fourteen answer shapes, then write a short, leak-free prompt that pins the question, each result and the deliverables by type, gated by voice-check.py on the draft and again on the author's own voice rewrite.
---

# Choosing what to ask, and writing it

This skill makes `prompt.txt` correct and leak-free; the voice is the author's, who rewrites every prompt in their own
words before upload (the project lead runs a three-strike policy on LLM-sounding prompts). A prompt is reviewed against
`guidelines/client/guidelines-2026-12-07.md`, and the Holistic Audit v6 reads every instruction sentence literally.

**The client's examples.** Its example prompts are Part 2 of `guidelines/client/examples-and-prompts-2026-12-08.md`,
by domain group (read your group's cards and "Natural versus over-specified prompt"); the 17 end-to-end examples of
Part 1 are read move by move in `stumping/references/client-examples-2026-12-08.md`. They ask for each hard step's
result as a quantity the decision uses and never name a method. Learn the move, never the template.

## 1. The fit

- **One of 27 domains**: the 21 subdomains (`guidelines/client/domains.txt`, indexed with their vocab keys in
  `references/domains/README.md`) or the six Business Operations and Finance domains of 2026-12-07 (Supply Chain &
  Logistics; Accounting, Audit & Compliance; Property & Real Estate Management; Purchasing & Procurement; Project &
  Administrative Operations; Retail Store Operations), or a Tasking Hub starter kit's, each kit used once.
- **One task type** in it that serves the assigned analysis type (the card's `subdomain`; `guard.py check` refuses one
  that does not). The client's two lines per domain decide fit: what makes it deep (where the results come from) and
  domain fit (what the deciding step must be).
- **The swap test**: put another field's nouns in the call sentence; if it still reads, the domain is a backdrop. The
  card's `domain_test` holds the field's own deciding analysis and why the swap breaks it. A stated score, an
  eligibility check, a sort or a filter deciding the call is a backdrop at any depth.
- **The call faces forward** by default (a figure booked, ordered or staffed for a window not yet over); a
  retrospective call needs its reason in the design note.

**The nine analysis types**, assigned by the client like the domain (`vocab.json` `objectives` holds each in the
client's words): Descriptive & Distribution Analysis; Comparative Analysis & Explanation; Anomaly Detection &
Diagnostics; Root-Cause Analysis; Experiment & Causal Analysis (over-represented, so give the others a turn);
Forecasting & Predictive Modeling; Opportunity Sizing & Decision Support; Data Extraction & Conformation (ETL /
Pipeline Build); Data Quality, Monitoring & Alerting. Any answer shape can serve any type. Conforming never decides a
task on its own: an ETL draw names the results after the conformation (the matching rule with its estimated error
rate, the gap to a published total, the analysis on top) before any world is drawn.

## 2. The answer shape and the deliverables

- **One of the fourteen answer shapes** (`vocab.json` `answer_shapes`): ranked causes with their contributions; a
  timeline; a forecast path with bands and drivers; a bridge that reconciles two totals; a flagged set with the
  evidence and the false-alarm rate; a reconciled table plus findings; an allocation with its sensitivity; a ranked list
  under a cap; a schedule under capacity; a monitoring rule with its expected alert count; scenarios with the flip
  point; a distribution and where it is cut; a composite score; a defined metric with its properties. Not the last
  build's (`guard.py` blocks it). The results sit in its cells, and the results the runs lose sit in different cells.
- **The prompt shape**, `01` to `18`, goes on the card (`references/shapes/README.md`); a replay (08), a scorecard
  (10) or a conformation (15) never decides a task on its own.
- **The deliverables**: one to three files; the house set is a CSV (a table another system loads), a workbook and at
  most a deck (for a meeting), the call on the workbook's first sheet or the deck's first slide. A written document is
  the rare exception, only where the reader could not use a workbook or a deck (a filing, a signed determination, a
  notice that leaves the organisation), reason in the note. A call needing a recommendation never ships as a CSV alone.

## 3. The prompt contract

Write it last, against the golden: one plain paragraph under 1,000 characters (aim for 55 to 120 words), a direct
question in the first two sentences, then the asks and the files wanted back.

**It pins** three things in plain words, and with the governing document every definition the call depends on (an
unpinned definition or a figure that does not reproduce is 49 per cent of the review guide's returns):
- **the question**: the decision, its threshold where there is one, and the hold option on the same footing ("or none
  this cycle"); the forcing fact once (a date, cut-over or stop rule that bounds the answer). The opening carries the
  domain fit in one bare sentence: the answer has to be an estimate, and why in calendar terms where the calendar is
  the reason (the register publishes after the decision; the quarter has not ended), never how;
- **what each result is**: its population, outcome, window and unit. One main recommendation, resting on three or more
  independent steps. One to four asks, each hard and multi-faceted (a figure per member, period or option), its unit
  beside it. **Each independent step's result is asked for in the decision's words**, so each is graded on its own: a
  hurried analyst reads the sentence and answers with the hurried figure, learning nothing about what needs
  correcting. A quantity that exists only on the golden's route (a recording share, an adjustment factor, a restated
  base) is never asked for by name; no ask needs two steps' results together; "none" stays a grammatical answer
  ("whether any and, if so, how many"). A person may ask once to see the working ("show how you got from the data to
  each figure");
- **the decision's terms**, as both of the review guide's accepted prompts pin them: the decision rule and its test
  ("only if its current hedge falls outside a 95% two-sided confidence range"); the population the golden prices,
  never a group it recounts; the basis and window ("treat 2027 like the 52 weeks to 28 November 2026"); how the
  results combine where the call needs a rule ("the package's extra units move with the price rise by the same
  percentage"); cost and price conventions and exclusions; and how a method is chosen where several are valid, in
  business words naming no method ("as tight as the record can honestly support"). Each sits in the prompt or the
  governing document; the decision rule, the population and the selection criterion stay in the prompt, each in a
  short sentence of its own (`voice-check.py` fails a sentence over 45 words or one carrying three or more asks). A
  pin outranks the length: what does not fit moves to the governing document, never out of the pack (the guide's two
  prompts run to about 1,900 characters to carry theirs);
- **the deliverables by type**, as a person asks for them ("a spreadsheet with a before-and-after chart"), each in its
  own sentence with the reason its reader uses it, never a closing list of documents.

**It never says**:
- **a method, comparison, adjustment or step**: no difference-in-differences, control group, shrinkage, back-test, out
  of sample, stratify, reweight, standardise, deduplicate, adjust or control for, censoring, regression to the mean,
  mix effects, "compare A against B"; no methodology chain ("so we can see how A, B and C drive D"), no formula
  walkthrough ("That burden combines A, B, and C") or middle-sentence restatement of how the deciding metric ranks
  candidates (fold the threshold directly into the opening question and let the governing PDF define the formula),
  and no parallel three-factor inventory;
- **a warning** (be careful, note that, make sure to account for, at face value, misleading);
- **who is asking**: no name, title, role, sign-off, meeting or reader;
- **an attached file**: no file name, no "in the ZIP" or "see the attached ZIP", no sentence explaining what a file is
  or how a field is coded, and no explanation of why the data need estimating (a metering gap, "nobody counts");
- **a rounding instruction**: each graded figure's precision and band live in the answer blocks (`submission-writeup`);
- **a count the data hold** ("which four of the eight", "our twelve zones"), a column-by-column spec, or stacked cuts
  of one quantity: the schema and the formulas that define each reported figure (the WHAT, never a step of the
  estimate) are filed in the organisation's governing document in `target/` and named by its practitioner name;
- **a claim made only to be rejected**. An incumbent figure that is the right computation of a shallower quantity may
  stay as the stakeholder's position when an ask prices it on the same footing as the golden.
- **closing imperative inventories or stacked AI coinages**: never end with back-to-back imperative deliverable
  sentences ("Build a ... CSV. Deliver a workbook..."); separate the system-loaded CSV from the closing decision
  spreadsheet and write plain declarative sentences tied to operational use, and never stack formulaic coinages
  ("conformed", "efficiency screen", "burden schedule", "modernization slate") in place of desk-spoken English.

**Read it against the answer.** Follow each sentence literally to a figure (a window, a population, a unit, an "as
of", a "for each"); if it lands anywhere but the golden, rewrite it or file the convention. Every hard step is
reachable from the prompt, the data and the documents, and every business definition a graded figure needs (what
"active" means, which denominator, which window) is pinned in an input document or the prompt, never the method. The
population the prompt names is the one the golden prices: on it, the golden's own steps must give the golden's call
(the guide's Fix and resubmit example priced a group the author recounted, and the call flipped between the two).

**Vary the shell with the world**: the question's form from the decision (how many, which, whether, how much, when),
the second sentence led by the deliverable, the rule, the date or the use. The platform's templating checker counts
nine signals (files listed up front; "First... Then... Finally"; three or more stacked questions; a closing list of
documents or back-to-back imperative deliverables; a dictated method or formula walkthrough; lists or sequenced
requests inside the prompt; excessively wordy/over-contextualized restatement; UK spelling); `voice-check.py` fails
at two templating signals or any formula walkthrough/coinage cluster. Its AI-writing scan also flags a run-on
sentence (task6's report asks in one sentence of about a hundred words), asks stacked in one sentence as noun
clauses, and technical-sounding vocabulary clusters; `voice-check.py` fails a sentence over 45 words or carrying
three or more asks, so each ask gets a short sentence of its own in plain desk-spoken English.

## 4. The rewrite and the gate

Hand the author the draft with what a rewrite may not drop (the question, the threshold and hold option, every result
with its unit, each independent step's result marked as such, every deliverable by type, the as-of date) and what it
may never add (a rounding instruction, a method, a warning, a file name, a role, a count the data hold). The rewrite
replaces `prompt.txt`, `pipeline.json` gets `"prompt_rewritten": true`, and the gate runs in rewrite mode; then
`leak.py` again and the answer blocks re-read against the new wording.

```
python3 .claude/skills/guide-to-prompt/references/voice-check.py taskNN             # the draft: exit 1 on any FAIL
python3 .claude/skills/guide-to-prompt/references/voice-check.py taskNN --rewrite   # the author's rewrite
python3 .claude/skills/guide-to-prompt/references/voice-check.py --file <draft> --task taskNN
```

**Draft mode fails** on any rule. **Rewrite mode** keeps the leak rules as FAILs (markdown, an em dash, a method or
methodology chain named, a warning, a count the data hold, an attached file named, a stated role, the deliverables,
the templating signals) and turns the voice rules into WARNs (one paragraph, question first, length, persona,
sequencing, LLM tells, roll call, a rounding instruction, a data-gap explanation, ZIP filler, the shell quota). Both
warn on a method hint word, a parallel triplet and a written document. `precut.py` and `leak.py` run the same gate.
