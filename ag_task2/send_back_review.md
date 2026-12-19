Verdict: REVISE

Mode: pack (the cut pack under target/ and target.zip as of commit 977d9eeb, generator/core.py, realism_scan.py), 2026-12-19.
Reviewer: send-back reviewer, cold. Read: the six send-backs, the 12-13 audit, the 12-17 notice, closed-recipes.md, the
shipped ledger, the portfolio digest (--skip ag_task2), prompt.txt, the note's Solving path, Independent steps and the
World and Files lines, generator/core.py, the target/ file list with row counts, the realism scan, and targeted checks on
the shipped files (dates, identifiers, document properties, residue). Not read: cards, vocab, precedents, Stump core,
submission.md, other builds' notes or cores.

Siblings: task22 (PAUSED, mid-redraw) and task23 (PAUSED). No sibling shares a step, an insufficient analysis or a data
device with this build on the steps the call turns on. Two near points and one batch condition are in section 8.

## 1. The path in my words

The Budget Directorate paid each cohesion region's 2027 housing equalization advance on 94 per cent of a provisional
count of occupied dwellings at 1 January 2026, and the Statistical Office has to settle that count. The solver builds the
settlement statement the circular lays down, region by region. First, it takes the inspection campaign's roughly 5,979 and
4,882 dwellings "found without a registered resident". For each one it pulls together the referral items, the
administrative unit's procedure and every call in the visit log, and keeps only the dwellings where every person
registered there is shown gone before 1 January. Most of what the visits found months later does not meet that test.
Second, it works through the three offices' postings made after the provisional reading. Arrivals posted to an apartment
building with no dwelling number have to be placed in a dwelling, from the household's later counter record or from the
consenting owner's single part. Only then can a dwelling be counted as gaining its first registered household or losing
its last. Third, it carries the dwelling stock from last year's settled annex through 2025, pairing each event across the
cadastre change log, the completions returns, the municipal decisions and the accommodation register so that each event
counts once. The differences from the cadastre frame then form an itemised list, and the solver reads which items had
registered residents. The three counts go into the statement. The amount due (EUR 450 times the settled count, less the
advance) falls into a EUR 250 thousand reserve class. No step fits anything. Every result is a count of dwellings reached
by reading, linking and pairing records.

## 2. The recipe test

- **C1** (generated streams, one planted identification each, named method, substituted into a line). Closest on file:
  this build's own returned version (fac646a6: prior-shift EM, leave-out correction, ICA against reserve tiers) and the
  approved task6 it was compared with. Closest approved register build: ag_task5 (dual-system capture-recapture on two
  incident registers). The topology the reviewer described is still here: three items per region added into a formula
  and binned into classes. The client kept that on purpose ("Keep the housing equalization question and the regional
  reserve tiers"). What makes C1 C1 is missing. No step has a textbook estimator that loses to a named method, no
  parameter is recovered, and no stream has one structure that a fit picks out. core.py confirms this: step1_world,
  step2_world and step3_world draw records, and the golden is a count over them under the circular's meanings
  (step2_counts, step3_counts), with no likelihood, regression or mixture anywhere. Not matched.
- **C2** (coded units on parallel additive channels, boilerplate cleaning, F1/F2/F3 close-out). Closest: ag_task1 and
  task33 (returned), and the in-flight ag_task3, ag_task6, ag_task8, ag_task9 and ag_task11 (six ACTIVE units, DRAFT rows
  dropped, replay rows, slash dates, three channels against a threshold). This pack has two regions, not a coded grid. It
  has no exact duplicate rows in any large file, no TEST, DRAFT or CANCELLED rows, one date format per file, and no
  distractor named as excluded. The three items are the lines of a statutory statement and each dwelling is booked once,
  not as parallel estimates. Not matched. One caution: core.py's internal figure ids are F1a to F3c. Keep those labels out
  of submission.md and the golden (they are absent from the golden files today).
- **C3** (planted model race). No shipped document, and nothing in core.py, sets a criterion by which a model wins. I
  grepped the circular, the note, the report and the workbooks for holdout, RMSE, MAPE, BIC, cross-validation, "best fit"
  and "model" and found none. Not matched.
- **C4** (spent lessons). Nothing models visit intensity, unmixes a signal, re-estimates a class mix per domain, or
  orders causes from non-Gaussian shocks. The inspection campaign is non-random (orders on referral or on area proposal)
  but no step extrapolates from it. Not matched.

## 3. The client's two questions

1. *Did I generate the data the answer depends on, using a formula I chose?* No, in the reviewers' sense. The pack is a
   local simulation, as every build here is. The deciding figures are counts of simulated dwellings that meet the
   circular's definitions, and no outcome column is written from a form that a step's golden then fits. core.py's
   calibration table flags every share it assumes (evidence mix, consent mix, posting lags, pairing misses). What the
   author chose with the counts in view are the circular's three policy values (0.94, EUR 450, EUR 250 thousand). They are
   round, policy-shaped, and the only designed margin. The warning goes the other way: in this pack the answer to Q1 holds
   up only as long as the records look made by offices. Section 7 lists where they do not yet, and a reviewer who sees a
   generator's calendar reads "the data is generated, with the answer built in" whatever core.py says.
2. *Does any winning model come from a contest the author set up?* No. No step selects a model, and the rival routes are
   ruled out by the records (the dated facts in each case, the household's own later record, the account that has to
   close).

## 4. Steps of different kinds

- **Step 1** (20 points, light). Counting under a filed definition on messy records, with an attribution of the campaign's
  total. It is more than a sentence and a filter. Per dwelling, the solver has to bring together three record systems and
  judge each registered person's departure date against the reference date. It is the kind the client asked for in the
  ag_task4 send-back ("applies a rule from a shipped policy ... to messy records"). Named method: none.
- **Step 2** (28, hard). Link: households placed into dwellings with no shared key (address against dwelling grain).
  Named method: none.
- **Step 3** (27, hard). Count through an account. Opening stock plus movements must equal the closing stock, with events
  paired across four registers and last year's outstanding items carried. It is link and count, not estimate. Named
  method: none.
- Named-method steps: 0. Kinds: three different ones, with no estimate step.
- A risk, not a defect: step 1's short route ("strike every finding") moves both classes alone (29 / 34 against 36 / 39),
  further than either hard step's. The call therefore does turn on the step that the circular's wording settles. Condition
  (b) of the design review stands: no missed call is credited to step 1 in the Valid Stump answer. If Response 1 misses
  only through step 1, the submission has no analytical stump to claim.

## 5. The setting

This is a public finance settlement of an intergovernmental transfer on a register count: the question the client told
the author to keep. It is not the saturated distribution-reliability benefit-cost setting. Against the digest, the setting
sits in a crowded corner of our own portfolio. task19 (READY) settles a 2027/28 grant determination on district
populations and splits each register gap into entries that should not count, residents listed elsewhere and residents on
no list. task5 (READY) sets a staffing order on estimated residents with a population account. task457 (approved) puts a
docket on register reports. The kind of question is the same in all of them: a payment or allocation settled on a register
count corrected for coverage. ag_task2 is the one the client asked for, so it is not the repeat. If task19 or task5 goes
in after it, though, the client will read the three together. The note's batch rule (not with task23, task19 or task5)
is necessary and not enough on its own. See change 9.

## 6. The lesson

The call turns on step 2 (address-grain occupancy against dwelling-grain placement) and step 3 (the cadastre frame taken
as the stock, against an account closed from the opening settled stock with each event once). Neither is on the spent
list. Kin on file:
- task457 (approved): a record that could not see part of the period, cured by grossing up. Step 3's frame does not see
  unposted events, but the cure here is finding them in other registers, not estimating them.
- task39 (approved) step 2: stock-flow conservation of deposits and facilities. That step conserves balances; this one
  pairs physical events across registers that disagree.
- task40 step 1 (READY): identity closure by redirect chains. That step merges accounts; this one places households in
  dwellings.
None repeats the deciding move. Step 1's lesson (a finding describes the day of the visit, not the reference date) is new
on file, and it is the light step.

## 7. Real data and our own resemblance (C5)

What reads right:
- Municipality codes are the real ones (001 Ajdovščina, 005 Borovnica, 044 Kanal, 095 Preddvor).
- Numeric consent keys carry valid tax-number check digits (47658959).
- Each file keeps its own date format, and the column names belong to the exporting systems (DATUM_VPISA, EidHisnaStevilka).
- No exact duplicate rows, no TEST or DRAFT rows, no residue: no "golden", "stump", "core.py", "v9" or "architecture" in
  any shipped file or document property.
- The golden DOCX carries an author, an editor and dates, all on or before 11 December 2026, and its signatories appear in
  its body.
- The governing text is a ministry circular in DOCX, beside an office note and an inspectorate report, not a charter PDF.
- The three distractors are named by no document.
- Deliverables are a Word statement and a CSV list, not the old workbook-plus-JSON pair.

The package does not wear the old layout.

What reads as generated (the realism scan passes it with two warnings, but these were found by hand):
- **Clocks with no calendar.**
  - residence_verification_procedures.csv: decisions fall evenly across all seven weekdays (Saturday 3,677, Sunday 3,746,
    Tuesday 3,392), and "opened" and "appeal_decided" are about 29 to 32 per cent weekend.
  - municipal_decisions...csv: "decided" and "effective_from" are 28 per cent weekend.
  - The inspection visit log has 1,108 calls on Easter Monday, 1,097 on 27 April, 422 on 1 May and 352 on 25 June 2026.
    The two April holidays are about twice an ordinary working day.
  - The cadastre change log posts on 1 January 2025 (18), 25 December 2025 (18), 1 January 2026 (17), 1 May (69) and
    25 June (44).
  - The civil-status weekly batches are posted on 25 December, 1 January and 25 June.
  - The brief promised "clocks have the gaps the offices' calendars and holidays leave". Only the population-register
    postings and the civil batches' weekdays honour it.
- **Records after the file's own cut and stamp.**
  - KN_change_log_parts_20250101_20261130.csv holds 7 postings dated 1 to 9 December 2026, yet its name ends 30 November
    and its stamp is 1 December 04:48.
  - accommodation_establishments_register_20261130.csv (stamped 1 December) holds 2 deregistrations after 30 November, one
    dated 11 December.
- **Identifiers that follow the format but not the scheme.** Cadastral municipality codes are dealt out in municipality-code
  order: Ajdovščina 0001 to 0018, Ljubljana 0806 to 0922, Maribor 1012 to 1069, Črnomelj 0213 to 0227. Anyone who works
  with the Surveying and Mapping Authority's files knows KO numbering runs geographically from Prekmurje, so KO 0001 in
  Ajdovščina is the ISIN AU00000000UV of this pack.
- **Numbering that disagrees with dates.** 3,066 referrals lodged in 2025 carry a /2026 number (NPP-00034/2026 lodged
  01.07.2025).
- **Round counts.** household_placement_20260112.csv has 866,900 rows (scan WARN, the second-largest file), and the
  population-register postings hold exactly 300 REVERSAL rows.
- **A shipped table that does not reproduce.** The campaign report's "By month of the last call" table matches the
  orders' month of first call in the visit log (February 3,651, October 2,222). By last call the log gives February 1,836,
  October 4,084 and November 602, where the report prints November 0. A solver who checks the report against the log
  finds a broken document.
- **An audit whose non-randomness leaves no trace.** core.py draws the campaign's findings as one binomial per region
  (0.240 / 0.205), independent of the order's basis. So visits on referral (returned mail, an owner's notice) find nobody
  less often than area sweeps (22.6 against 25.3 per cent in Zahodna, 18.9 against 22.0 in Vzhodna). Meanwhile the
  report's own section 1 says earlier referral visits found nobody "in a large part". The client asked for "audits that
  were not drawn at random". Here the order basis is a label with no effect, and the referral share sits at 32 to 43 per
  cent in every one of 59 units.
- **Staff across organisations.** Blanka Kosi is the author of the Inspectorate's campaign report and the last editor of
  the Statistical Office's completions returns. Apart from the circular and the golden, no document names its own author
  in its body (Damir Sever, Sandi Rus, Jani Erjavec, Nives Bevc appear only in properties).
- **Smaller points.** The office note is 4 pages and the campaign report 11, against the brief's 14 and 18. The 10-page
  floor is met by the report alone. civil_status_weekly_batches has no missing value in 37,599 rows (scan WARN).
- **Pace.** The return came in on 2026-12-19, and the redraw, the core, the pack and the full gate all landed the same
  day, beside two sibling redraws. The reviewer named "whole tasks produced within hours" as a tell. The platform title and
  the paste must not carry pipeline.json's "v9".

## 8. Siblings

- **Insufficient analyses.**
  - task22: a pooled trip rate over units that differ; trip history carried across a scheme fitted bay by bay; the breaker
    that operated taken for the supply cut.
  - task23: the archive flow carried across a control change; a before-and-after or a touched neighbour; capture credited
    from a plan that predates the re-cut.
  - ag_task2: every visit finding struck; occupancy at the address grain; the frame taken as the stock.
  - No two are the same on a step the call turns on.
- **Nearest pair.** ag_task2 step 2 and task22 step 3 both start from the record's own unit not being the unit counted (an
  arrival posted to a building; a breaker against the feeders it supplies). The work differs: placing households by
  evidence against rebuilding supply intervals through topology. task22 is mid-redraw, so its redraw must not turn its
  deciding step into "reassign the record to the true unit".
- **Shared device on the light step.** ag_task2 step 1 and task23 step 2 both ship an official report whose headline figure
  is the tempting wrong route (the Inspectorate's 5,979 / 4,882; the completion report's 41 per cent). Because step 1's
  short route moves both classes here, this is a step the call can turn on. The batch rule already keeps ag_task2 and
  task23 apart. Keep it.
- **Sequence of work kinds.** ag_task2 is count-under-definition, link, account; task23 is estimate, compare, link; task22
  is estimate, decide, count. These are distinct.
- **Data devices.** ag_task2 has posting lags, batch offices and late postings; task23 has a control change and a re-cut;
  task22 has a dated scheme rollout and an event-log topology. These are distinct.
- **Genres.** ag_task2 has a circular, a method note and an inspectorate report; task23 has a guideline, a completion report
  and a letter; task22 has a standard and setting sheets. These are distinct.
- **Answer shapes.** ag_task2 gives two reserve classes from a statement; task23 the top tender in a ranking; task22
  keep-or-drop a clause at two kinds of site. These are distinct.

## What the author must change

1. Put every office's clock on its calendar. Procedures opened and decided, appeals, municipal decisions and their
   effective dates, accommodation registrations, inspection calls, cadastre postings and civil-status batch postings
   happen on Slovenian working days. Only event dates (moves, births, deaths, departures, contracts) fall on any day.
   Re-run step 1's figures afterwards, since the decision dates sit on its case files.
2. Cut every file at the date in its name and before its stamp. Drop or re-date the 7 change-log postings of 1 to 9
   December and the 2 accommodation deregistrations after 30 November. Otherwise rename the files and stamp them after
   their last record and on or before 11 December.
3. Give cadastral municipalities codes in the real scheme's geographic order (low codes in Prekmurje, the Ljubljana and
   Maribor ranges where they sit), not dealt out in municipality-code order. Carry the same codes through the parts file,
   the change log, the placement, the visit log, the decisions and the golden CSV.
4. Number referrals and procedures by the year they were lodged or opened.
5. Break the two round counts. The household placement row count should come out of the simulation and not a multiple of
   100, and the 300 reversals should be whatever the process yields.
6. Make the campaign report reproduce from the visit log. Either title the monthly table by the month of the first call,
   or recompute it by last call so that November shows its 602 orders.
7. Let the order's basis matter the way the process makes it matter. Visits on returned mail and owners' notices should
   find nobody far more often than area sweeps, and the referral share should vary between units as caseloads do. The
   report's section 1 then says something true. Hold step 1's own meaning and the classes fixed, and show in core.py that
   36 / 39 and step 1's split survive.
8. Keep staff within their organisations. An Inspectorate author does not edit the Office's completions returns. Have the
   report, the note and the annex name their author or signatory in the body, consistent with the properties.
9. Portfolio condition, not a pack fix. This build is the third register-count-for-a-payment build in our portfolio,
   after task19 (READY) and task5 (READY), and the client asked for this one. Do not upload ag_task2 on the same day as
   task22 or task23, nor in a batch with task19 or task5, and route task19 and task5 to a send-back review against
   ag_task2 before either is submitted. Keep core.py's F-ids out of everything the client sees.

## What is working

- The solving path is new in the way the client asked for. It starts from register records with their own mess (late
  batch postings, blank dwelling numbers, visits long after the date that matters, events one register has and another
  lacks). It has steps of three different kinds, no estimate and no named method. The answer is a count that exists before
  any method is applied, and a falsification check (the stock account must close) rules between readings without scoring
  the target.
- The settlement statement is a real public finance artefact. The circular gives the business meanings (what "not lived
  in" requires, where a household is counted, what the stock is, booked once under the first of stock, postings,
  verification) and never the procedure. It names no file and excludes no distractor.
- The two hard steps each move both regions' classes on their own (classes 34 / 38 each), as the client's direction asked
  ("independent steps that each change a region's tier on their own"). The defensible forms stay 2.5 and 14.2 times inside
  the nearest limit.
- The package no longer looks like Template B. There is no charter PDF, no parameter file, no "per Section 1.x", no replay
  rows, no generic out-of-scope CSVs and no residue. The deliverables are a Word statement and a dwelling-level CSV.
- The identifiers that matter most to a Slovenian reader are right: municipality codes and tax-number check digits.
