---
name: determinism-check
description: "The determinism spec for every build, result by result: what is filed literally (each result's estimand, every convention), what may stay open (the method, only when forced), the band each result carries where reasonable methods differ and the rivals run to set it, the literal-reader test, the semantic fork table, the closure moves, the generator assertions, figures.json and figures_check.py, the judge's gates A to H, and the judge run (the platform's Holistic Audit v6 through holistic.py: determinism mode before the runs, with the Alternative Answers / Paths box's routes run and pinned and every random step's seed stated; holistic mode on them). Invoke while the results chain is designed, while the generator is written and on the finished build. The judge thread is spawned only at the pipeline's judge stage, by /fix-determinism, /triage-runs or /holistic-check, or when the author asks."
---

# Determinism

A build is deterministic when a reader who follows the shipped sentences word for word, inferring nothing
the files do not say, lands on the golden. That is how the portal's judge reads. Builds fail it one way: the
golden holds only under a reading the author supplies (the write-up, the design note, "plain sense") while
the shipped text, read literally, supports another. Findings in 25 judge reports: a write-up figure
not reproducing 19 (§5); estimand not literal 16 (§1); convention unpinned 13 (§3); method unforced 9
(§1); a filed rule reading otherwise 7 (§1). An earlier build passed our judge twice and failed the portal on a
population read literally; eight builds lost their stump when a pin removed the ambiguity it lived in.

## 0. Determinism per result

The client's bar asks for several checkable results, and the judge holds every one of them to Gates A to E on its own
(`guidelines/determinism_judge_system_prompt.md`, Gate H, per-result determinism). So everything below applies to each
row of the design note's `## Results chain`, not only to the recommendation:

- **Each result is pinned** by the data or a stated convention, and its estimand (population, outcome, window, unit,
  comparison) is filed so the literal reading is the golden.
- **Each result carries a band where reasonable methods differ.** Run every defensible rival on the clean truth (the
  rivals file in the generator), take the band they span, and state it in the answer blocks beside the figure (the
  prompt dictates no rounding, so the band is what the rubric grades against). The band is the client's own device
  ("Pin the question, the outputs and the baseline... where reasonable methods differ, use a band"). A band that
  excludes a defensible rival is a Gate C failure on that result; a band wide enough to hold the careful but hurried
  figure grades nothing, so the hurried figure sits outside every band by a margin `checks.py` asserts.
- **A band is set by the rebuilds the blocks admit, each described as its code runs it.** A setting the blocks' own
  named check refuses never widens a band; it is ruled out by its figure instead (task31: a box level read half a
  transit either side, refused by its own bend check, would have lifted a load band's top past the admitted
  family). The blocks name every choice a rebuild's code makes (the grid and its phase, how end terms are filled),
  because the judge executes the sentence: task31's step 2 put a ten-minute rebuild on the grid from 05:05 where
  the code ran it from 05:00, and the literal reading fell 4 under a floor.
- **The grader compares every figure to the golden.** A later result built on a wrong earlier figure is wrong, and
  the design uses that: most graded figures sit downstream of two stumps or more (`supplemental-stumping` Part 1),
  recorded in the `Depends on` column. So each graded figure is forced on its own account: its band is what the
  twelve or more variants span on that figure (never only on the call), and a hygiene step on its path is one every
  careful run takes the same way. Never write a band wide enough to absorb an upstream slip: that is a band that
  grades nothing.
- **`generator/effort.json`** carries each result's golden, band and figures.json key; `effort.py` refuses a golden
  that differs from the answer blocks' figure.
- **The call is forced on both sides, and the audit's perturbation is run before the platform runs it.** Six returns
  on determinism or forcing (task1 arch 2 and 3, task4 arch 7 and 10, task9 arch 8, task10 arch 7) share one shape:
  a call a few per cent from its line, or a share loosely pinned. The holistic audit's own test on task1 arch 3 moved
  the exit rates 20 per cent and watched the call go from 7 lines to 15. So `effort.json` carries `forcing`: the
  golden family (three or more defensible rivals run on the cut pack) all on the golden's side of the line; the
  shortcuts all across it; each fitted input moved by its defensible spread (20 per cent when none is known) with the
  call holding. `effort.py` checks each side and prints the nearest distance; the judge reads the same block. A margin
  the rivals cannot cross but a 20 per cent move in one fitted input can is not forced.

In the sections below, "the stump", "the decisive step" and "the hard step" read as any result's difficulty (on the
spec of 2026-12-07, the judgment a hard independent step turns on): the WHAT is still filed,
the HOW still stays open, and a result whose difficulty a filing hands over is a fork or a rule, never a result.

## 1. WHAT is filed literally, HOW may stay open

**WHAT:** the estimand, filed so that its literal execution is the golden's quantity: population (in terms
the data executes, saying whether members not yet observed at the as-of date are in it), outcome, window,
unit, comparison, inclusion and exclusion, threshold, rounding. Each fixed by the question or by one
filed sentence at authority, stated once, never worded so the literal reading is the easy answer.
A source the golden completes (a list whose capture it estimates, a link whose error it corrects) says in
its own documentation that it does not hold every member, never how many or which: left unsaid, a literal
judge reads that source as the count and the other source's excess as error (an earlier build's portal return).

**The comparison is WHAT, and a decisive step that is a comparison choice cannot be saved.** The five
parts above include the comparison, so whose rates, which pool, which peer group supplies the
expectation is part of the estimand and has to be filed so its literal execution is the golden.
An earlier build put its decisive step exactly there, on whether the expectation comes from a
published standard or from the comparison population's own current rates, and the author compounded it
by ruling that the charter must say nothing about whose rates supply it, which withheld the one part
the spec requires filed. The judge read the published rates literally, as the only rates the package
carries, and filed a different unit; and filing the comparison instead turns the step into executing
it. Every lever below it, the pool and the denominator, is also part of the estimand, so there is no
position where both gates hold. Before drawing a decisive step, name which of the five parts it is: if
it is one of them, it is WHAT, it must be filed, and the stump has to live somewhere else. The HOW is
how a fully filed estimand is computed, and the data must force that.

**Where the decisive step is an estimator choice, the assertions run over its GROUPINGS, not only over its
placements and penalisations.** One build asserted a single grouping refuted and left three untested; of those
three, two named another candidate at 1.648x and 1.676x and a third pooled the designated unit with its
neighbour, so the shipped refutation sentence was weaker there than the note claimed. A 16-member standing
family with two names rode through 233 green assertions and three judge passes. Enumerate the groupings the
records license (per unit, per parent, shrunk to the pool, collapsed to a binary) and assert each, because a
grouping the data cannot reject is the hardest member to see: the groups genuinely share the quantity, so the
rival differs from the golden only by estimation noise and the question is whether the decision's own margin
clears the noise the grouping adds.

**Two candidate denominators can be unseparable in principle, and the test is cheap.** Where the open HOW is
which exposure base a rate is built on, the record separates the candidates only if their period profiles
differ inside the unit the decision is made at. Profile both bases' period counts against the realised events
and read `2 dlogL` against the events the record actually carries. One build's two bases correlated 0.9951 to
0.9988 by unit and 0.9994 pooled, giving `2 dlogL` of 0.22 on one degree of freedom against a 3.84 threshold,
so separating them needed about 40,782 events against the record's 96, some 425 times the pack or 743 years
of that centre's traffic. A per-unit fit also absorbs exactly the cross-unit variation such a design leans
on, which is why no across-unit test touches it. Run the profile before building a pack whose forcing is
meant to come from the data.

**What the portal's judges sent back, and the closures that held** (the 10-30 record; `stumping` Part 4 carries the
pin rule). Nine of eighteen portal returns on builds later approved were determinism returns, in two shapes with
opposite remedies. **(a) A judge reading an inert convention as a fork** (a raising basis in hours against landed
weight; a report arriving in its components; class- and age-adjusted transport on 60-day bands; the season of a
catch-up row): closed by asserting in `checks.py` that the convention never moves the call, or by one WHAT sentence in
the organisation's voice (a working agreement counts a report once; a register header files the payment schedule),
with every graded figure frozen (`freeze.py` PASS). The judge's own suggested pin named the method or the clock every
time and was refused every time (four rounds on one build; a class grouping, "a dwelling counts once" and a review
sentence on others); the one build that took such a pin had both responses land the call the next round. **(b) A
genuinely open method whose deciding configuration is out of sample** (one build's first architecture: both portal
judges and then three in-house passes each found a competing model, the golden family's own spread 848 to 977 against
a 120-item band): no filing short of the HOW closes it, so the build re-roots into a world where **the deciding
configuration occurs in the record** and the construction is a replay of recorded facts (its second architecture,
approved). **Grade the decision unit or the precision the data carry, never a filed grouping**: a nearest-100 figure
33 over its rounding line while judge rebuilds spread about 115 is fixed by grading the pods alone and giving the
projection as a band; 16,365 passing groupings spanning 2.59 to 2.94 are fixed by grading whole millions; per-area
figures are dropped and the total graded to the nearest 50. WHAT pins approved; pins naming the clock, window,
grouping or test the stump rides on landed the call.

**HOW** may stay open only when something forces it (`references/forcing-the-answer.md` Part 5): the
design (the data's structure rules out every other method; preferred), a governing standard's general
method, or a filed selection criterion in general terms that never names the method (a recognisable
organ, never in consecutive builds). The data separates every reasonable candidate with margin, asserted.
**Convergence by insensitivity is not forcing either.** Before claiming the design forces the method, ask
why the agreeing estimator agrees. If it agrees because the graded quantity is insensitive to exactly what
the candidate specifications differ on, the agreement is algebra and every other candidate is still
standing: an earlier build reproduced its golden under the average of the surplus below a threshold
and the deficit above it, in 186 of 186 specifications, because averaging the two sides cancels the fitted
profile's level, while the surplus alone spanned 71 to 786 and the deficit alone 207 to 858 over the same
family. A refusal rule that lives only in the generator ("the specifications that fail to reconcile are
dropped") is not in the bundle, so a literal reader cannot apply it and the surviving set cannot be
reproduced. Three flavours of this have now been measured, and each needs its own check: the data too
smooth to separate anything, the candidates differing by less than their own sampling error, and the
agreeing estimator insensitive by construction.

**Two candidates can be collinear, and then no pack separates them.** The three flavours above are
measured on the pack; this one is settled before a file exists, because it is a property of the candidate
set rather than of the data. Where the candidates are functional forms, write each one out and compare
them over the range the record can actually occupy: forms that agree to first order there will fit within
noise of each other however much data you cut, and the margin you measure is the fit's arbitrariness
rather than a separation. An earlier build priced its counterfactual as a constant share of the
standing excess and its rival as a power on the standardised ratio; near a ratio of 1 those agree to first
order, so the two fitted at chi-square 3.30 and 3.34 on 7 degrees of freedom, a likelihood ratio of 1.02
to 1, and separating them would have needed units at ratios of three or four, which the domain does not
contain. Neither fix works on a collinear pair: filing the form files the HOW, and more placements buy
nothing, so the architecture is spent and the draw is re-rooted onto a quantity the record measures.
**Enumerate the forms before the routes.** That build enumerated eight pooling routes exhaustively and
two functional forms carelessly, which is the wrong way round: the forms are the outer loop and a wrong
one invalidates every route inside it. And **a separation measured on under-dispersed data is not a
separation**: report the dispersion of the subset carrying the comparison beside the dispersion of the
rest of the record, because the same build's placement quarters ran at 0.47 per degree of freedom against
1.65 elsewhere, so every likelihood ratio it reported was inflated about three and a half times.

**Forcing measured on smooth data is not forcing.** Where the design forces the method, the separation is
measured on a pack whose sampling noise is plausible for the process (a Poisson-like record at chi-square
per degree of freedom near 1, never far below it), because a draw taken from evenly spaced quantiles of a
fixed curve makes every estimator agree whatever the method. Measure the candidates' spread on that pack
first, then set the graded granularity from the spread, raising the record's volume where the figure needs
finer reporting than the noise supports. Coarsening the stated rounding to dodge the measurement is the
banned move; stating the figure at the precision the data carries is the honest one, and leaving the
amounts smooth to keep a fine rounding is the defect both ways round (an earlier build: 199
estimators and 180 fit specifications agreed at chi-square per degree of freedom 0.029, and the judge put
the realistic spread at plus or minus 50 on a 400 figure reported to the nearest 10).
Nothing forcing it: two methods survive (`underspecified_objective`). The method itself filed: the step
is rule application and the stump is gone.

**Never file a procedure, basis or formula whose literal application gives another answer**: an official
decoy and a fork at once. **And a pin added to close one fork can open a larger one**, so read every
new pin's literal execution against the graded quantity and not only against the fork it was written for.

**The golden may not know what the generator knows.** Every constant the golden's estimator uses that the world also
holds (a base temperature, a threshold, an exponent, a share, a draw per unit, a time constant, a profile) is either
filed, at the value the golden uses, in a shipped file a real organisation would hold, or estimated from the pack by an
estimator family whose spread is measured and carried into the band. The design note's `## Pinning list` names each
one and its home (`precut.py` refuses an in-flight build without it), and `checks.py` asserts each filed value is in
its file. task7 architecture 12 split each feeder's load into heating and cooling at the world's own 58 and 68 F and
read a load research table labelled weather-normalised that the generator had computed on 2026 weather; no file held
either, the golden sat at the edge of every variant the platform's auditor ran, and the call was 10 or 12 feeders by
the balance point a run chose.

**The variant battery, run before anything is priced.** Every result built by a modelled transport (a response carried
by a makeup, a rate carried by a share, a profile carried by a regression) is rebuilt across every convention the
golden uses, the ways the field does it: each base or threshold at the values the field uses (55, 60 and 65 F where
the world uses 58), each alternative source for the same component (a weather regression against a survey times a
published draw), each component in and out, and a pooled against a per-group scale. Twelve variants is the floor and
the full cross is the norm. Every variant files the golden call or is ruled out by named data in the fork table; the
bands are set from the battery, never from a narrower golden family; the design note's `Variant battery:` line records
the count and the result. On task7 architecture 12 the house judge approved on the rivals its brief named while the
auditor's 24 variants moved two feeders across the line; measured afterwards, 96 variants gave 11 distinct funded
sets, residential feeders moving 11 to 23 percent. **A random replay the golden shares with an analyst is swept over
seeds and converged in the golden.** A corpus the pack files only by its distribution (a benchmark harness's length
distribution, a simulator's noise) is a fresh draw for every analyst, so the golden's own seed is one draw from the
spread it should centre. The battery's "another seed" is a sweep of the whole golden over eight seeds or more, never
one alternative: on task25 one other packing seed moved the long-context runs' days 2.3 percent and eight seeds moved
them up to 5.1, because the benchmark corpus's stream at the golden's seed sat 2 percent off the centre (its
slowest-rank cost moves 1.4 percent from stream to stream at 3e8 tokens and 0.2 at 1.2e10). The golden replays such a
corpus at the length where its cost stops moving, asserted in `checks.py` across other streams of that length, and the
answer block's band carries an ordinary stream's spread (5 percent on the one run that needs it). A build added a
clause pinning the grain ("a partner's household-size band has one award level for those twelve months ... an award
level is not taken claim month by claim month") to close a month-by-month reading, and the clause also said the
scheme's awards are taken **at** those levels. Read literally that collapses the within-cell distribution the
committed method depends on, so a whole cell refers or none of it does, and the literal answer moved two candidates
away from the golden. The next isolated judge filed that literal answer. The pin was endorsed in writing as fixing the
unit a level is taken at while leaving open how the distribution is recovered; it did not leave that open, it
determined it. **The stump lives in HOW, never in WHAT.** If a literal estimand makes the call easy, the stump was a
fork; redesign the decisive step (`stumping`), never keep the estimand vague.

**Run the fork-is-the-stump test before building the repair, not after.** The test is cheap on paper and the repair
is not. Its signature: the portal's finding is an unpinned population, and the stump sentence says the easy route
omitted that same population. The pin then tells the reader the one question they were not asking, and no wording
avoids it. Measured on one build: closing three forks without filing any method left every graded figure frozen and
every free gate green, and the call then landed cell for cell. The pin does not
necessarily make the decisive step unanalytical, but it removes whatever difficulty consisted of nobody asking, so
decide before building whether anything else carries the task.

**A pin can leave the decisive step analytical and still spend its difficulty.** The two failures are different and
the repair reaches them in order. Rule 3 asks what KIND of step decides; Gate F asks whether anyone is stopped by it.
On the same build the licensed judge ran 40 variants and measured that every easy route lands materially wrong (the
unconditional reading wrong on three platforms, stopping at the snapshot wrong on four, two field misreadings at
roughly half and one and a half times the golden), so the decisive step was an estimand choice and rule 3 passed.
It still failed, because the remaining step was a reflex: a competent solver conditions a survival curve on survival
to the as-of date without deliberating, and that reflex reaches the golden while the filed record supplies every
other convention. **A reflex reaching the golden spends the stump** (`stumping` Part 6), whatever the
step's kind. When a pin closes the last thing a solver had to ask, list the reflexes for what remains and check that
each lands wrong.

**A leak reader's question-6 answer is its account of a route, not a measurement.** On the same build a reader
answered that the call followed filed rules and read dates rather than an analytical choice, while the formula it
quoted carried the survival-conditioning denominator it never named as a choice. Where a reader's account and the
judge's measurement of the alternatives disagree, the measurement decides what kind of step it is.

**What is left open after the WHAT is filed must be a method, not a knob.** Filing the five parts is
mandatory, so a design whose decisive step is one of them has no stump once it is filed, and a design
whose only remaining residue is a tolerance, a cut-off, a rounding or a nearest-k has a convention rather
than a method: close it (section 3 requires that) and the stump is gone, leave it open and Gate C fails on
a flip nobody can defend. An earlier build filed the comparison correctly, as a candidate's share
against its own earlier quarters "which carried the same offered load", and the residue was how closely
"the same" must match: three different queues win across licensed readings (a band of 0.05 to 0.2 or load
to one decimal gives one, a band of 0.22 to 0.3 or load rounded to whole units gives the plain
highest-share answer, five or more nearest quarters pooled gives a third), and its judge read Gate H as
rule application because executing the clause correctly is all the answer needs. The test at the draw:
name the residue, then ask whether a competent analyst could defend a different value of it. If the honest
answer is that any value is as good as another, it is a knob and the design has no decisive step.

## 2. The literal-reader test and the semantic fork table

On paper before data is cut, again on the finished pack; the result is the design note's
`## Literal reader` line.
1. Execute the prompt and every filed definition and rule word for word. Where the text is silent, list
   every option and compute each.
2. Pass only if every literal reading gives the golden, or each differing reading violates a quotable
   shipped sentence, or the records make the readings converge (C1, asserted on figure and counts).
3. The easy answer comes from an easy method on the same literal estimand, never from another reading.
4. Every write-up step passes the same test; a step needing an unstated inference is an open fork.

**The semantic fork table** (`## Semantic fork table`, ids `SF1`, `SF2`...) is that test written down: one
row per term in the main ask (every noun, unit, period word) and per convention the main computation needs
(as-of, inclusion, grain, rounding path, tie-break): the golden reading, each alternative, the call under
it, and the sentence that rules it out, or `same call`. The stump is never one of the readings (six builds,
119 to 134, carried a reading difference as their difficulty and were judged a fork or landed every
time). `precut.py` refuses an unresolved row; `checks.py` asserts every row.

## 3. Close every convention

- **Walk the 22 axes** (`references/forcing-the-answer.md` Part 1) into the design note's
  `## Closure table`, one row per axis number with the reading and the move; axes that cannot move the
  answer today included. A design-stage gate: `precut.py` refuses a missing or empty row.
- **Closure moves, strongest first** (Part 2): **C1 converge** (every reading selects the same rows);
  **C2 confirm** (a filed criterion shown on closed data to select one candidate, never recovering an
  unfiled rule); **C3 corridor** (the parameter unrecoverable, the answer identical across its range);
  **C4 separate** (every cell mapped to the sentence it violates, nearest wrong cell at least 6 per cent).
- **An inert convention is closed by showing it inert, never by filing a method or a clock**: an assertion that
  every licensed reading of the convention prints the same call, or one WHAT
  sentence at authority. A closure that would name the thing the decisive step recognises
  is the fork-is-the-stump case (section 1) and re-roots the build instead.
- **A convex loss on an estimated input has two expectations.** The model applied to the expected input and the
  loss averaged over the input's spread differ by the convexity gap, a whole bin on a leveraged loss (task7
  architecture 5: 2.02 against 2.48 million, the second a cell up). The WHAT sentence files which one the decision
  takes ("the model applied to the value we would expect ..."), and `checks.py` records the other's cell beside the
  sentence that rules it out. A sentence that only says "the expected value of the security" read literally as the
  register's value with prices held, which was the default path (stage 4 leak reader, question 5).
- **The deciding configuration must be in the record.** A forecast or model whose deciding configuration is out of
  sample cannot be forced by any filing short of the HOW; where the golden family's own spread exceeds the graded
  band, re-root into a world where that configuration is recorded and the construction replays it.
- **Grade the decision unit or the precision the data carry.** Where an open method's honest family spreads past a
  graded figure's bin, the figure moves to the unit the decision is made in (the set, the pods, a band, whole
  millions) rather than the method being filed or the world re-centred.
- **When the rival route is another correction of the same graded quantity, all four closure moves are
  exhausted and none of them closes it.** Worked on a build whose decisive step corrects a classifier's
  marks with its recall and false-mark rate, and whose open seventh cell is a calibration of the hand code
  on the mark plus a month index, extrapolated past the audited months: it files 504 and prints 500 against
  a golden of 450, and nothing in the bundle rules it in.
  - **C1 converge** aligns the data so the rival agrees, which here means making the month term extrapolate
    the drift correctly. The rival then becomes a second correct route, so a solver who fits any month trend
    files the golden and Gate F pays for what Gate C gained.
  - **C2 confirm** needs a filed criterion that distinguishes the two corrections. The distinguishing
    property is that one is free of how common the class was inside the audited months and the other is not,
    **which is the decisive step itself**, so filing the criterion hands over the stump (the Part 4 pin test:
    delete the clause and the answer stops being forced, which is exactly why it is load-bearing, and
    exactly why it leaks).
  - **C3 corridor** needs the answer invariant across the parameter's range, but the parameter is what the
    two corrections disagree about.
  - **C4 separate** needs a shipped sentence the rival violates, which is C2 under another name.

  So a build in this position is not repaired, it is re-rooted, and the finding is structural rather than
  particular: **two corrections of one graded quantity cannot be separated by the record without either
  naming the separating property or making them agree.** Check it at design time, not at the judge: list
  every correction of the graded quantity a competent analyst could apply, and if two survive, the decisive
  step is the wrong shape. This is the Gate C against Gate F dial stated as an enumeration over the closure
  moves rather than as a tendency.

- **A C3 corridor closes the call and forfeits the figures, so it cannot carry a figure-dense prompt shape.**
  When the decisive construction has a fitted nuisance parameter and the data do not identify it, C3 is the
  honest closure: the parameter is unrecoverable and the answer is identical across its range. But "the
  answer" that survives is the set-valued call, not the numbers. Measured on one build's corrected
  interval-censored placement, over a level corridor from 0.70 to 0.999 whose profile likelihood rises
  monotonically to the boundary, at four seeds:

  | what is graded | across the corridor |
  |---|---|
  | the set of eight slots | **identical at every level and under both grid variants, every seed** |
  | the ranking of those eight | identical at three seeds of four, **not at the fourth** |
  | each slot's own figure | spreads up to 347.6 on a figure near 3,500, about 10 per cent |
  | the covered total | spreads 6.20 to 9.08 per cent |

  So the call is determinate and nothing else is. A prompt shape that draws its criteria from figures per
  candidate cannot be served, and `../guide-to-prompt` forbids making the count up from stacked asks. **This
  closes the whole family from the other side:** identify the nuisance parameter and the aggregation bias of
  1.1f makes the correction no better than the uncorrected route; leave it unidentified and C3 buys the call
  at the price of every figure. Before drawing a correction with a fitted nuisance level, decide which
  figures the shape needs graded and check them across the corridor, not just the call.

  **The escape is a correction with no fitted parameter at all**, its rate read off a shipped record rather
  than estimated: then there is no corridor and every figure is determinate.

- **Pin at authority, once** (Part 6.1). The prompt carries the question and no convention. Sweep for
  sentences quotable against the answer and qualify or remove them.
- **Measure the edge, not the centre.** For a value `v` printed to a unit `u`, the printed cell is centred
  on `round(v/u)*u` and the distance to its nearest edge is `u/2 - abs(v - round(v/u)*u)`. The quantity
  `abs(v - round(v/u)*u)` is the distance to the centre, and the two sum to `u/2`, so computing it reports
  clearance where it measured proximity: one build read 0.0129 as its tightest share's clearance when the
  true distance was 0.0371, and the mis-ranking of which figure was tightest followed from the wrong metric
  rather than from the data. Assert the edge distance, and name the tightest figure from the same number.
- **Bins:** every graded figure mid-bin on a non-round value, flip condition stated as a number; never
  grade an iteration count, an even-set median, or a percentage near a one-decimal edge (Part 3).
- **A chained rounding has an edge at every link.** Where a filed rule rounds an intermediate before it
  feeds a graded figure (a measure to the cent, then times a trend factor, then a share of it), the
  intermediate's own edge is a graded edge: measure it under every defensible conformance of the records it
  sums (each version rule, void and reversal reading). An earlier build's 2025 measures sat 0.19 and 0.28 cents
  above a cent's edge, a judge's reversal reading landed them under it, and two graded thresholds moved a
  cent; grade such a figure at a unit the chain cannot cross, or move the intermediate mid-bin.
- **A free parameter in the decisive estimate holds at every value a reader can defend.** Where the decisive
  step carries a share, rate or weight the pack does not fix, the call holds from the naive value a literal
  reader reaches first (a clock share, an even split, the pooled figure) to the field's own; otherwise a shipped
  fact fixes the basis as an estimand. An earlier build's dengue placement held only from 0.45 of the day at work, an
  8-hour clock share filed seven barangays, and the re-judge sent it back.
- **The graded term is the governing document's own word.** Ask for a quantity in the word its policy defines
  it by; a near-synonym the policy uses elsewhere reads two ways. An earlier build's capital policy defines a cover's
  value and uses "worth" for the release alone; asked for its worth, two blocks of the write-up graded
  different figures.
- **A record-handling rule is filed or unmistakable.** A reopened, re-sent, amended or re-registered record's
  date, owner or key that the golden assigns by convention is filed as a WHAT or forced by the data; a
  convention a literal reader cannot reach moves every figure it touches. An earlier build's 379 reopened claim lines,
  dated by their original claim's instruction, moved the year's recovery by 134,000.
- **A match across two systems by amount and time has one reading over the whole window family.** The
  generator re-weighs or re-times any record that admits a second reading under every window near the filed
  one and any order of consumption, and the checks assert it over that family; a filed window alone leaves the
  order and the edges open. An earlier build's counter read 122 card sales two ways until its labels were re-weighed.
- **The bin is wider than the estimator, measured in bins before data is cut.** Where the graded figure is
  estimated rather than counted, three quantities are measured in units of its bin and written into the ladder:
  the decisive step's own worth, the spread between the defensible subgroups or samples an estimate could be
  read off, and the sampling interval of the one the golden uses. The first must exceed the other two together,
  and it is never the smallest rung gap. A build whose decisive step is worth a fraction of its bin while a
  subgroup choice is worth more is not repairable by a pin, a world parameter or a coarser bin: the estimate
  cannot be forced to that precision, the architecture is spent, and a coarser bin brings the default path into
  the golden's bucket. An earlier build shipped twice at 0.58 of a bin for the decisive step against 0.90 for the
  subgroup choice and 0.31 for the rate's own 95 per cent interval, and both portal rounds landed one bucket out.
  **Read the third quantity by whether the estimator has a free parameter.** Where the golden's estimator is a
  fitted rate, its sampling interval becomes real disagreement, because solvers fit it on different subgroups and
  file different figures: that is what sank an earlier build. Where it is an observed count over a constant the design
  fixes, with no fitted parameter, window, band width, distribution family or grouping, every solver computing it
  files the same figure to the unit, and the interval is the quantity's honest uncertainty rather than a fork. It
  is still measured and still written down, because it sets how much of the bin the ladder may not use, but a
  build is not spent for it. The distinction is tested, never asserted: compute the estimator under every
  grouping the records allow and show the total is identical.
- **A decisive step that ADDS A TERM TO A FITTED SPECIFICATION can never pass the bin test, and the proof is an
  identity rather than a measurement.** The cheap rungs file the graded figure with the term absent, and the weakest
  licensed member of the designed family files it with the term absent too, so (a) and (b) are the same quantity and
  (a) greater than (b) plus (c) is unreachable at every setting of every dial. Measured on an earlier draw at a ratio
  of 0.999 at both ends of a sixfold sweep: narrowed to the two forms the rigor pattern itself names, (b) 22.72
  against (a) 22.75 at one end and 52.28 against 52.50 at the other, with 0 of 8 dial settings passing. The one
  setting that closes the family (the term's simplest shape) is the setting where the term carries nothing, 0.0059
  against a rival's 0.0446, so the golden becomes the rival and there is no stump: buying separation and closing the
  family are the same move in opposite directions. So screen the FORM of the decisive step before any harness. Adding
  a control, a level, an interaction, a random effect or a contextual term is a specification extension and is closed
  as a class, which is most of what a multilevel or regression-shaped task type offers; what passes is a
  reconstruction whose arithmetic closes over rows the records supply exactly.
- **In a fitted family, read (b) and not (c).** (c) was expected to bind on a multilevel draw and did not: it measured
  3.59 bins and stayed flat across the whole dial, being the cluster-robust sampling error of the fitted coefficients
  carried to the graded figure by the delta method. The free parameter that kills such a build is not in the variance
  components, it is WHICH LEVEL the conditioning variable is centred at and WHAT SHAPE the contextual term takes, and
  both land in (b). One of the five licensed forms of the same construction printed the graded figure with the
  opposite sign, and the simplest of them forked the call itself, naming the golden's driver in 5 or 6 of 30 worlds
  against 30 of 30.
- **The bin test is necessary and not sufficient, and the screens run beside it rather than after.** It prices
  the decisive move against the readings and the noise, and says nothing about whether a one-divide route is
  rank-equivalent to the golden. An earlier candidate passed it at 1.26, 1.43 and 1.27 over three seeds, with the
  decisive step clear of the smallest rung gap, and died on the multiplicative-correction floor: sd(log factor)
  0.19 against a dispersion ceiling near 1.4, rho 0.10 against the 0.80 floor, and the easy route naming the
  same unit in 55 of 60 draws. Run the floor and geometric-mean screens, the deletion tests and the swap test
  alongside the three measurements, never as a second pass on whatever survives them.
- **The second quantity is the WHAT screen read as a number.** Where the defensible-subgroup spread is the
  binding term, the fork lives in the population, the window or the unit, which section 1 requires filed; and
  filing it leaves the decisive step a division over shipped columns, which is rule application. So a candidate
  whose spread is closed by filing the population has not been repaired, it has been converted into a banned
  decisive step. Measured on the same candidate: three defensible populations for a load factor (the event's own
  half hour, its own day's mean, its own month's mean) spread the figure 4.39 to 6.08 against a decisive worth
  of 6.58 to 8.03, while the sampling interval was 0.20 to 0.28.
- **The third quantity and the reflex's own precision can be one number**, and then buying the test with volume
  is not available. On a repairable-system trend test the same inter-arrival scatter sets the golden's interval
  and the uncorrected reflex's accuracy, so the setting that lifts the ratio to 1.00 is also the setting where a
  plain shape estimator reaches the truth more often than the decisive route (31 of 60 against 28). Check
  whether the dial that raises the first quantity also raises the third before reporting a cell as passing.
- **Convergence is proved against a rival's family, never the golden's own.** A convergence block that varies
  only the construction the golden already uses (which periods a ratio is read from, which window, which band
  widths) measures the golden's internal stability and says nothing about determinism. Every such block names,
  and computes, at least two families a competent solver would build instead, and the bucket each files.
  An earlier build's fourteen constructions converged 20 of 20 on the golden in every world tested, including the one
  two portal judges broke by building a cell model the block never considered.
- **The call's robustness is not the figures' determinacy, and both are checked before data is cut.** Where the method
  stays open, run every candidate the data does not close and compare two things separately: which candidate it names,
  and what each graded figure prints. An earlier build had every fit form naming the same five dwellings and the same
  sixth while the fourteen graded levels differed by 0.9 to 1.8 dB, nine to eighteen times the printed unit, so the
  call was robust and every graded figure was forked. A design can pass the ranking test and fail Gate C on the
  figures the same ranking produces. Measure each figure's spread across the surviving candidates against its own
  printed unit, at the design stage, because the cure is a different decisive step rather than a repair. **The cell
  width comes from the precision the answer blocks print the figure at (the prompt states no rounding), never from the
  quantity's natural unit.** For a value `v` printed to unit `u` the cell centres on `round(v/u)*u` and the distance
  to the nearest edge is `u/2 - abs(v - round(v/u)*u)`; the second term alone is the distance to the centre, and the
  two sum to `u/2`. Both halves of that have now been got wrong in one wave: one build measured the distance to the
  centre and called it the edge, and another measured a fee rounded to the half against the nearest whole unit, so a
  reported 0.38 of clearance was really 0.12, and the rates then chosen to widen it put four of seven fees exactly on
  the boundary. Have the verifier recompute the distance from the shipped figure rather than read it out of
  `figures.json`.
- No decision metric in the prompt's own voice that a filed policy contradicts.
- No artifact ranks the candidates on the decision and gets it wrong, except a declared wrong-basis
  distractor (`dataset-generation` §8.3) that a shipped fact rules out and that is never the stump.

## 4. Assert in the generator, verify independently

In `checks.py` and again in `verify.py`, which reads only the shipped bundle: the literal reading's answer
equals the golden, or the readings' convergence; every C1 equality (figure, row and entity counts), every
C2 candidate's error and the winner's margin, the C3 corridor, every C4 cell with its violated sentence;
every `SF` row; every graded figure's bin distance; the **clean-data test** per suspect file (repaired in
the generator, the answer and the naive answer unchanged and still apart) and the **lens-swap test** (the
naive read and the answer are not one population at one moment under two lenses); the input gates; two
consecutive builds byte-identical. Compute forward; where a rung turns on two axes disagreeing, build the
disagreement per candidate (Part 6.5).

## 5. The write-up and figures.json

Every figure in `submission.md` is a claim the judge recomputes: the answers the rubric owes and a reproducible path,
nothing more (no incidental figure, no count a filed definition does not force, no "the readings agree" without an
assertion). Blocks and wording: `submission-writeup`. The generator writes `<task>/generator/figures.json` (the call,
each independent step's result, every route in the Alternative Answers / Paths box, every deliverable answer, as the
write-up states them), and the blocks are drafted from it. Build-stage gate:

```
python3 .claude/skills/determinism-check/figures_check.py taskNN   # 0 every number in blocks 1-4 is in figures.json; 1 missing; 2 no file
```

Typed figures were the commonest judge finding (12 of 16 in one window). Each step names the file and
rule in the verifier's words.

**`figures.json` may be written more than once, so a partial rebuild fails the gate on figures
nothing is wrong with.** An earlier build's pack builder writes it and the write-up emitter then reads it,
adds the five figures only the write-up needs (the traverse spans, the obliged-pair count, the
count outside tolerance, the episode total and the standard's thresholds) and writes it back.
Running the pack builder alone left those five absent and the gate failed on four figures the
write-up had always stated correctly. Before reading a gate failure as a typed figure, check which
scripts assign the key and whether every one of them ran: the rebuild is the whole chain, not the
first script in it.

**A constant typed as a literal in the write-up emitter is still a typed figure, and the gate
cannot see it.** It compares the write-up against `figures.json`, so a threshold hard-coded in both
agrees with itself while disagreeing with the pack the moment the generator's parameter changes.
Every constant in `figures.json` is read from the generator's own parameters.

**Every graded figure is printed at one precision everywhere, with its band where methods differ.** Prompts
carry no rounding instruction, so the answer blocks set each figure's precision; a figure printed coarser than its
band supports is a wrong figure, not a rounding preference: an earlier build's prompt said to give the
air to one decimal and its write-up printed the six weekly figures whole, 689 for 689.2, so eighteen asked
figures were wrong on the face of the submission while every gate stayed green. `figures_check.py` cannot
see it, because it asks whether each number in the blocks is in `figures.json` and both carried the same
coarse value. List the graded figures, and check each one's printed precision against its band by hand or in the
verifier.

**A robustness claim is graded over the whole range it names.** "Furthest above under every number of
matched quarters" is checked at every number: one build's claim held for one to four quarters pooled and failed at
five, where a different queue leads. Compute the claim across its stated range or narrow the claim to the
range you computed.

**A clause that says what another method would give is a graded claim.** "Not a background taken from the
position's own record, which puts NSL03 and NSL12 in" names two candidates, so the judge builds that
background and checks: an earlier build's judge could not get NSL12 into the five under any background proxy it
tried, and the method it did reproduce brought in a candidate the sentence left out. Either recompute
every rejected route the write-up names, and name exactly the candidates it yields, or write the sentence
without the candidate list.

**A graded figure the prompt never asked for is an open fork by construction.** The rubric can only owe
what the question asks, so a figure that sits in Supplementary Questions without an ask behind it has no
asking sentence to fix its basis or its population, and a judge reads that as Gate E and
Gate C at once. An earlier build graded a five-part decomposition and a per-fortnight shaded series the prompt
never requested; both reproduced, and both were findings. Walk the prompt's own sentences against the
Supplementary Questions block before the judge does: every number in it answers an ask, or it leaves. A step's working is
different and stays in that step's numbered sub-steps, where it is the step's reproducible path rather than
an answer the rubric owes (the result line states only what the prompt asks for), and a deliverable may still
carry context the prompt did not ask for as long as the write-up does not grade it.

## 6. The gates, in the judge's order

| Gate | Question | Fails as |
|---|---|---|
| H | (design criterion, not the judge's) Domain's own analysis (swap test), both layers, four or more results across three or more areas with no one hidden or planted thing carrying most of them, every hidden factor through the three conditions, the effort test separating the passes, the best single hint rescuing a third or fewer? | redesign at stage 2 |
| G | (design criterion, not the judge's) Difficulty survives deleting every wrong number; not a lens swap? | redesign at stage 2 |
| A | Every figure recomputes from the shipped files at their grain? | `solution_incorrect` |
| B | Every decisive fact shipped; every distinctive term of the recommendation in some input? | `missing_input_data`, `answer_contradicts_files` |
| C | Does an answer flip under an open definition, threshold, scope, window or rounding path? Literal reading first. | `underspecified_objective` |
| D | Would rigorous solvers differ by reading a term, not by analysing? | `semantic_fork` |
| E | Decision pinned, every ask single and precise? | `prompt_ambiguity` |
| F | (design criterion, not the judge's) Does a careful but hurried strong model lose several results, in different areas, for analytical reasons, with the pair estimate at 45 or under and any two hard steps lost at 45 or under (`effort.py`, `supplemental-stumping` Part 0)? | too easy |

The judge's text: the platform's Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`),
with Gates A to E of `guidelines/determinism_judge_system_prompt.md` as its supplement in determinism mode.

## Running the judge

- **What it runs: the platform's own quality check**, the Holistic Audit v6, kept verbatim at
  `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (the in-task check of 2026-12-07; the author's
  direction of 2026-11-22 to replay the platform's own audit). `holistic.py
  taskNN [--mode determinism]` fills its placeholders from the task folder (the prompt, a fresh unzip of
  `target.zip`, the four answer fields (the Final Recommendation, the Supplementary Questions, the Step-by-Step and
  the Alternative Answers / Paths box) and never the Tags or the stump answer, and in holistic mode both saved
  responses with the files each run produced) in a workspace of its own, and the `determinism-judge` follows the
  filled copy word for word. Two modes:
  - **determinism**, before the platform's runs: Step 0, Part A and Part B (the runs' reading and the convention check
    wait for the runs), with Gates A to E of `guidelines/determinism_judge_system_prompt.md` as the house supplement.
    It lists the deciding figures from the blocks, **derives each from the shipped files and the definitions the
    prompt and the documents give before it compares**, runs a fork list of twelve or more in code and the strongest
    standard rival, runs every valid route in the Alternative Answers / Paths box (each must reach the call and sit
    inside its step's band) and checks every wrong approach's pin, checks that every random step states its seed and
    that the call holds across seeds, and quotes a pin from the prompt or the data for every decision point that could
    change the call, or writes NO PIN FOUND. It **never prices difficulty**: stump power, the stumping type and the
    Sulfur standard (Gates F, G and H in the gate table) are the build's own criteria before the runs, held by
    `precut.py`, `effort.py` and the skeleton guard.
  - **holistic**, once both platform responses are saved: the whole audit, Step 0 to Output, the step map (C0),
    its own rubric built from its reproduction on the v6 shape grading both runs (C1, C2), the gate below 0.50
    (C3), Part D's independent-steps test with the obvious shortcut run on every hard step, each run's first-break
    label, and the audit's verdict and score with the rubric table (`runs/holistic_check_v6.md`).
- **When:** determinism mode at `/build` stage 4 (in the background beside the leak reader, after the free gates
  pass), once in `/fix-determinism`, or when the author asks in their own words; holistic mode from `/triage-runs`
  (beside `run-triage`) and `/holistic-check`. `/fix-rubric` takes the free gates and no judge.
- **One thread on Opus 5.5 at high** (the `determinism-judge` agent; about 60 tool calls in determinism mode, 90 in
  holistic), no sub-agents. It reads only the workspace `holistic.py` makes, and never the design note, the
  generator, `figures.json`, `pipeline.json`, the golden files, the platform's generated rubric or an earlier
  report: it checks the shipped text, not the author's intent.
- **The pin is in the prompt or the data, never in the blocks.** The audit counts a decision point pinned only by
  a quoted prompt line or named data evidence; "the author's reading is the more natural one" is NO PIN FOUND, and
  a rival that reproduces a run's figures with nothing quoted against it is not_pinned. A sentence added to the
  Step-by-Step pins nothing for the solver. So a rival that moves the call with no pin is a SEND_BACK (a pin at
  authority in the pack, the WHAT and never the method, or a wider margin; `/fix-determinism`), and only a rival
  that moves a graded figure without moving the call is closed in the blocks, by a band that takes it or a figure
  from the files that refutes it.
- **In determinism mode the brief may name every convention in the Pinning list** (never the golden's values) and
  ask the judge to vary each one the ways the field does; a brief that names only the build's own rivals approves
  what an auditor's wider battery sends back (task7 architecture 12). The holistic brief names the task and the mode
  and nothing else, as the platform's audit gets nothing else.
- **The thread reads literally first** (§2) wherever it runs an alternative, and counts a fork closed only by
  inference or by the write-up as open.
- **A verdict is scoped to the cut the judge saw** (the md5s in `manifest.json`, quoted in the report). A later
  change that moves a graded figure, the prompt or the pack voids it and the judge runs again once. Work that moves
  nothing graded (realism in a file the call does not read, a wording fix the judge asked for, a band widened to
  take a rival it ran) does not.
- **After, determinism mode:** **APPROVE** ships. **FIX_NOW** is made in the generator (answer blocks, bands,
  stated conventions the pack already forces) and shipped without a second judge unless a graded figure, the prompt
  or the pack moved. **SEND_BACK** means the fork cannot be closed in the blocks: close it in the prompt or the pack
  (`/fix-determinism`), then one re-judge.
- **The calibration record** (`references/holistic-calibration.md`): each blind replay on a cut the platform has
  already audited, beside the platform's verdict. On the one cut so far (task9 architecture 5's first pair) the replay
  drew the platform's verdict, score, depth and deciding fork to the figure (under the v2 audit, before v6). It was
  more lenient on a definitional fork both runs read off a filed document's words: it ruled the fork forced by data
  showing that reading forecasts badly, where the platform left it open. An in-house `forced` of that kind is a review
  risk, flagged to the author, and a pin in business wording is cheap before submission.
- **After, holistic mode:** the verdict, score and must_fix list go to `pipeline.json` `holistic` and to the author,
  on top of the hand-over when the audit fails. Nothing is fixed on an in-house verdict: fixes wait for the
  platform's audit or the author's word, and the answer blocks stay byte-identical. The audit's bar and the
  platform's are the same since 2026-12-07 (a mean below 0.50, exactly 0.50 fails, no tolerance), and the house's
  SUBMIT also needs the higher-scoring run under 50.

## Checklist

- [ ] Every result's estimand filed literally, unobserved members stated; method filed (then not a result's
      difficulty) or forced, candidates separated, asserted
- [ ] Every result banded by the rivals run on the clean truth, the hurried figure outside the band by an asserted
      margin; effort.json tied to figures.json
- [ ] No filed rule, basis or formula with another literal answer; `Literal reader` line written
- [ ] `## Pinning list`: every constant the golden shares with the world filed or measured; `Variant battery:` twelve
      or more variants, one answer
- [ ] Semantic fork table complete, every row ruled out or convergent, the stump none of them, every row in `checks.py`
- [ ] 22-axis closure table (`precut.py` exit 0); pins at authority; counter-pin sweep clean
- [ ] Figures mid-bin, flip stated; checks and verifier green; rebuild byte-identical; `figures_check.py` exit 0
- [ ] Judge run in determinism mode (the Holistic Audit v6's Step 0, Part A and Part B: each figure derived from the
      pack before it is compared, the box's valid routes run and its wrong approaches' pins checked, every seed
      stated, a pin quoted for every call-moving decision point, never pricing difficulty); FIX_NOW made; re-judged
      only if a graded figure, the prompt or the pack moved
- [ ] Once both runs are saved, the holistic pass (`/triage-runs` or `/holistic-check`): verdict, score and must_fix
      recorded and flagged, nothing fixed on it
