Verdict: REVISE

Mode: design, siblings (task22, task23, ag_task2), 2026-12-19
Siblings: task23 shares two deciding lessons with this candidate. Its step 2 and ag_task2's step 1 both defeat "the handy comparison when a register shows how each unit entered". Its step 3 and ag_task2's step 3 both defeat "overlapping records added up instead of each unit once". The two also share the combination shape (three results per unit through a filed identity, each step's short route moving the call alone). These are the two builds the client returned against each other on 2026-12-19, with formal warnings. task22 shares the count-once lesson on its step 3.

## 1. The path in my words

The Ministry of Finance paid 2027 housing equalization advances on the Statistical Office's provisional count of occupied dwellings. The solver has to take each of the two cohesion regions to the count the settlement pays on, and read off which reserve class the difference falls in. Step 1 works on an inspection campaign's visit log, the residence verification procedures and the programme of area checks. It counts the dwellings verification really emptied as at 1 January 2026, then sizes the dwellings nobody visited, using the share found in the few areas the Office drew by lot. Reading the campaign's hit rate as a sample of the register is wrong, because the visits came from referrals and proposed areas. Step 2 works on three offices' postings to the population register and the Office's first and revised releases. It counts the dwellings that gain a first resident or lose their last one once every posting up to 30 November is in. Taking the revised release as the corrected total is wrong. Step 3 works on the cadastre change log, construction returns, municipal decisions and the accommodation register. It closes the 2025 stock account, booking divisions, mergers, demolitions and changes of use once each. Taking the cadastre frame as the stock is wrong, and so is striking every accommodation unit. The three results are added into one bridge per region, multiplied by the circular's amount per dwelling, and placed in the circular's reserve classes.

## 2. The recipe test

- **C1** (closest: the returned ag_task2, fac646a6; approved task6; returned task23). The old path had three estimates per region, each won by a named method (prior-shift EM, a leave-out correction, ICA), multiplied against the reserve tiers. All three methods are gone, and nothing is fitted or won on fit. **Not C1 with new nouns.** Two marks remain, though: generated records with one designed trap per stream, and the streams combined by a fixed identity against tiers.
- **C2** (closest: task33, ag_task1; the 2026-12-13 ruling). The combination is literally "a per-unit sum of parallel channels compared with a threshold": provisional count, plus step 2's net, plus step 3's net, minus step 1's dwellings, then times the amount, against the classes. The ruling says never. Three things keep this from a match. There are two regions, not a grid of coded units. The checks differ in kind. And the client itself kept "the regional reserve tiers" and asked for "independent steps that each change a region's tier on their own". **Partial match on topology, not returned on it.** The bridge must read as the field's own reconciliation from provisional to final, and not as three channels summed.
- **C3.** No document or block sets a contest, and no step chooses a model. **Clear.**
- **C4.** Prior-shift re-estimation and ICA unmixing, both spent, are gone. No class mix is re-estimated. **Clear.**

## 3. The client's two questions

1. *Did I generate the data the answer depends on, using a formula I chose?* Every result is a count of simulated dwellings, persons and events, and no column is written from a form a step fits. **No**, in the client's narrow sense. Two risks remain. First, core.py sets the dials (the advance basis, the amount per dwelling, the class thresholds, the posting calendars, the campaign capacity, the control-area draw) "so that each step's short route moves a region's class on its own". Second, the client asked for "public Slovenian dwelling and census releases", and the pack simulates those releases instead (section 7).
2. *Does the winning model come from a contest I set up?* **No.**

## 4. Steps of different kinds

| Step | The work it really is | Named advanced method |
|---|---|---|
| 1 | count under a filed definition (found not living there, every registered person, as at the reference date, each dwelling once), then a ratio from the drawn areas applied to the unvisited dwellings, an estimate labelled compare | none |
| 2 | applying a filed cut-off to event postings: event date on or before 1 January, posted by 30 November, pairs and reversals removed, transitions from none to some and from some to none counted | none |
| 3 | link and reconcile: one physical event across four registers, the account closed from the opening stock, changes of use dated | none |

No step needs a named method. Step 2 collapses to rule application. The circular pins the count "as it stands with everything posted or established by 30 November 2026", and the release footnotes give "the state of each source it used". A careful run that reads both rebuilds the count from the postings. What is left is pairing, reversals and moves, which are dedup and joins, and those are never hard. That fails the clean-data test. Step 3 is the genuine reconciliation of the three. Step 1's hard part is choosing the drawn areas as the clean sample. Once that is said, the rest is a filed-definition count and a ratio.

## 5. The setting

The housing equalization reserve class per region is the question the client kept. It is not on the saturated table. Against our own portfolio it is crowded:
- task19 (READY): no census since 2021, a register-based estimate of who usually lived in each district, and "under the Commission's circular, which districts qualify" for a grant supplement. That is the same field and the same kind of question: a register count by area, through a circular, to a funding class per area.
- task5 (READY): a staffing order driven by an estimated resident count per state.
- task457 and task14 (both approved): register data-quality builds in the same subdomain.

This is not a client repeat on its face, but beside task19 the batch reads as one design applied to two registers.

## 6. The lesson

- **Step 2.** The lesson is "a total read from a record that could not see part of the period". That is the deciding lesson of approved task457 (each report sees only what had happened by its own filing day) and close to approved task14's (an extract that closes before a holder's review), both in register data quality. It repeats a deciding lesson on file in the same field.
- **Step 1.** The lesson is "a non-random audit read as random, won by the as-if-random subset", which sits beside the client's closed strategy 2. The client's own direction ("audits that were not drawn at random") invites it, but the step still has to pass on more than spotting which areas were drawn by lot.
- **Step 3.** The lesson is "an event recorded in two places counted twice". It is not spent on file, but task23 step 3 spends it in the same batch.

## 7. Real data and our own resemblance (C5)

The old tells are gone: exactly 420.0 and 440.0 thousand dwellings, 48000 audits, 100000 extracts, a "54.31 degrees" rotation of a mean-shift vector, and batch-replay dedup on every file. The governing texts are a circular in DOCX, the Office's methodological explanations and an Inspectorate report, with no charter. The three unused files are named by no document. The formats are the offices' own: PC-Axis releases, a semicolon cadastre export, an XML exchange layout. Each file keeps one date format, and the row counts are whatever the simulation yields. The tells still to watch:
- (a) The pack ships files that wear the real SiStat table ids (0861211S, 1906902S) and real release dates for 1 January 2026, with invented municipality figures. Anyone who works with those releases will find they disagree with what the Office actually published. That is the client's "dated to fit the story" tell in a new form.
- (b) The campaign report shows "hit rates by region and unit, no statement of what the rates stand for". An omission built for the trap reads as built.
- (c) The deliverables are the workbook-plus-CSV default pair.

## 8. Siblings

- **First shared lesson, with task23.** The client returned task23 and this task against each other on 2026-12-19, both with formal warnings, and this draw repeats the pairing on two deciding steps. ag_task2 step 1 and task23 step 2 defeat the same analysis: the comparison or sample the records hand you, when a register column (the programme of area checks, or the works and permits register) shows how each unit entered. Both are won by keeping the clean subset that register identifies.
- **Second shared lesson, with task23.** ag_task2 step 3 and task23 step 3 defeat the same analysis: overlapping records added up instead of each unit counted once.
- **Shared combination.** Both put three results per unit through a filed identity (a bridge against reserve classes, or a ranking per AUD million), and every step's short route moves the call alone.
- **With task22.** Step 2's pairing of e-filings with their counter confirmations, and step 3, share task22 step 3's "one event counted once".
- **Distinct.** The data devices (a late vintage and a non-random audit) are not used by the other two.

## What the author must change

1. Give step 2 analysis that the cut-off does not settle, or make it a light step. As drafted, reading the circular and the footnotes turns the step into bookkeeping, and its lesson is approved task457's. One direction comes from the records already planned: the foreigners' office posts an address id with no dwelling number. In multi-dwelling buildings, whether a dwelling gained or lost its only resident then has to be argued from moves, household codes and later counter confirmations, with no stated placement convention doing it for the solver. The circular pins what an occupied dwelling is, never how persons are placed.
2. Step 1 must pass on more than the drawn areas. A run that identifies the Office's drawn areas and applies their share must still have its own way to go wrong, with its figure: the reference-date reach of each finding, appeals, dwellings already struck before the provisional reading, and dwellings reached under two orders. Otherwise strategy 2 decides the step.
3. Remove the collisions with task23. Only one of ag_task2 step 1 and task23 step 2 keeps the "clean subset a register identifies" lesson, and only one of ag_task2 step 3 and task23 step 3 keeps "count each unit once across overlapping records". Do not submit ag_task2 on the same day or in the same batch as task23, task19 or task5.
4. Fix the real-release problem. The two releases and the 2025 stock either carry the regional totals the Statistical Office actually published, with the micro-records simulated to agree, or they do not wear real table ids and release dates. Give the campaign report the plain statement of what its rates stand for that a real report would carry.
5. Write the bridge as the Directorate's settlement reconciliation, from provisional to settled count with the items the field books. It must not be three parallel channels summed against classes. Vary the deliverables from the workbook-plus-CSV pair, for example the Directorate's settlement statement as a document, with the dwelling list as the CSV.

## What is working

The question and the reserve classes are what the client kept, and the three devices are the ones the client itself named: audits not drawn at random, late filings, and dwellings that change use during the year. Nothing is fitted, no step is won on a criterion, and the prior-shift and ICA modules the client flagged are gone. Step 3's stock account is a genuine reconciliation across four registers, closed against the cadastre frame. The governing texts are a ministry's and a statistical office's own documents, not a charter, and the generator's numerical tells from the returned pack are gone.
