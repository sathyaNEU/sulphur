Verdict: REVISE

Mode: design, siblings (task22, task23, ag_task2), 2026-12-19
Siblings: task23 and ag_task2, drawn in parallel, all three rebuilds of builds returned on 2026-12-19. task22 shares one deciding lesson with them: "one event counted once across records", on its step 3. It also shares the batch's three-step shape (each step on its own record family, combined by a filed identity), and it would go to the client on the same day as the other two.

## 1. The path in my words

A New Zealand lines company has one transformer crew and seven replacement units on order. The solver has to say whether the crew spends 2027/28 on the standing rule (recondition the oil after every thermal trip) or installs the seven units, and at which bays. Step 1 works on the power-transformer work orders and the station weather. It builds each bay's weeks of waiting for the oil rig from the job dates, then fits a bay-week trip model with a bay random effect and a modelled starting state (a dynamic random-effects logit with initial conditions) to split repeat tripping into what the wait causes and what the bay simply is. The pooled rate is wrong because it hands the fragile bays' tripping to the wait. Step 2 rebuilds each unit's monthly load history from a feed keyed by SCADA point names that were reissued, renumbered and recoded. The register knows only today's name plus a crosswalk frozen at the 1 April 2024 cutover, so ambiguous lines are settled from events both systems saw, and each bay's settled summer peak is then set against its nameplate. The exact-key join is wrong because it drops some bays and gives others a second unit's load. Step 3 counts the supply lost per trip and per planned shutdown under the company's filed interruption definition, rebuilt from breaker events and tickets. The headline is wrong because the outage system's own energy field counts sub-minute changeovers and counts one trip several times. The call is the lower of two expected lost-supply totals for the summer, with the seven bays ranked by the lost supply from trips the rule would not prevent.

## 2. The recipe test

- **C1** (closest: the returned task22 itself, 18327116; approved task39 and ag_task10). One of the three streams is the C1 module: a generated bay panel with one hidden structure (a permanent fragility that no record holds), recovered by a method on the C1 list (dynamic RE logit). The other two streams are a linkage and a count, with no estimator and no parameter to recover. Nothing is substituted into a filed tier, gate or value formula. The results feed an either/or and a seven-bay list. **Not C1 with new nouns.** The one C1-shaped module is the step the client named as one of the "two strongest" and asked to keep.
- **C2** (closest: task33, ag_task1). There are no coded units on additive channels, no cleaning opening and no F1 to F3 close-out. **Clear.**
- **C3.** The pooled reading is ruled out by what the records show (recurrence long after a reconditioning, trips per bay spread far wider than a common rate allows), not by a score. **Clear**, on one condition. The old pack's "initial-conditions LR of +1658.2" is a likelihood comparison of the two model forms. If it appears in a shipped file, a workbook tab or an answer block, that is a contest on fit.
- **C4.** The spent step (the simultaneous Student-t root, the old step 1) and the g-computation step are both gone. The lesson that state dependence and fragility have to be separated is not on the spent list. **Clear.**

## 3. The client's two questions

1. *Did I generate the data the answer depends on, using a formula I chose?* The data are generated, which the client accepted when it said "keep the Waitaki-Canterbury data". A trip is the threshold event of a simulated winding temperature with failed load relief, and no trip column is written from a logit. **No**, in the client's sense. One risk remains: the permanent bay differences are a latent the generator plants for the random effect to find. The golden's figure therefore has to be what the method returns on the records, checked against the re-run with oil degradation switched off, which the note says it will be.
2. *Does the winning model come from a contest I set up?* **No**, as long as condition C3 above holds.

## 4. Steps of different kinds

| Step | The work it really is | Named advanced method |
|---|---|---|
| 1 | estimate: a bay-week panel model that separates a waiting state dated by the work orders from permanent heterogeneity, with bays already waiting when the archive opens | yes, one (dynamic RE logit with initial conditions) |
| 2 | link: no shared key across renames and reissues; the link has to close against grid exit point volumes | none |
| 3 | count under a filed definition on messy records: sustained against momentary, one event per trip, energy not supplied rebuilt from breaker events | none |

There is one named-method step, which is within the limit, and no step that is only data semantics. Step 3 has one risk. If the register's bus-tie configuration sorts single-unit sites from changeover sites, and changeover sites always lose next to nothing, then once the definition is read the step becomes a lookup by site type, which is rule application. The note's own figure ("about 4 MWh at single-unit sites and next to nothing at changeover sites") reads that way.

## 5. The setting

The saturated setting is a distribution utility funding or splitting reliability programs by benefit per dollar (five in the dataset). This candidate has no budget, no dollars and no program menu. It has a fixed crew year, the units already bought, and a choice between two uses of the crew on expected MWh lost. The client proposed this exact question. The client also wrote, though, that "any version that splits or chooses reliability programs by benefit-cost repeats the setting". As drafted, the pack carries a two-page options brief "to the asset committee: the two uses of the crew, the test they are judged on". That files the decision as two reliability options scored on a benefit figure per crew year. That is the saturated question with the denominator hidden. Our own portfolio adds to the pile: task13 (READY, a 69 kV Priority 1 work program judged on member interruptions and member-minutes), task26 (approved, substation firm-capacity relief by loading against capacity), and ag_task13 and ag_task14 in power systems. **Adjacent.** It is clear only if the question is the standard's review (does the post-trip clause of MS-TX-07 stay, and where do the seven units go), not a choice between two options on a scored benefit.

## 6. The lesson

The call turns on step 1, how many trips the rule actually prevents, and steps 2 and 3 settle the bay list. Step 1's lesson is that a pooled rate over units that differ permanently is read as state dependence. The client saw it in this task, endorsed it, and no other build in the digest spends it. Step 2's lesson is the exact-key join that drops or doubles units. In our packages the legacy-code crosswalk at a 2024 cutover is a routine hygiene device (ag_task10, ag_task5, ag_task3, ag_task6, ag_task8, ag_task9, task34 and task39 all map "Q1-2024 legacy codes via a crosswalk"). Here it is a hard step, so its deciding misses have to come from somewhere other than that crosswalk. Step 3's lesson, a headline count against a filed definition, is not spent.

## 7. Real data and our own resemblance (C5)

This is a clear improvement on the returned pack. The old pack had a balanced panel of 6,000 bays and 42,000 annual trip rows, 14,400 feeder-months and an exact 2,800 planned tickets. The new one has 250 to 300 bays from a build-out, a few dozen trips a year, work orders with late and cancelled entries, a SCADA event export with dual-channel duplicates and communications gaps, operator-entered tickets, NIWA readings in degrees and metres per second, and revision cycles. There is no charter. The governing texts are a maintenance standard, a definitions extract, notices and a crew plan, and the distractors are found only by reading. The tells still to watch:
- (a) The 1 April 2024 cutover with legacy ids and a frozen crosswalk is the most repeated detail across our packages.
- (b) "Kilowatts before the cutover and megawatts after" is the unit switch our packs keep putting on a cutover date.
- (c) The options brief is the one document whose job is to state the decision and its test, which is the charter's role under a new name.
- (d) Every work order, ticket and notice must carry the company's consistent staff and roles, and no record or stamp may be later than 2026-11-27.

## 8. Siblings

- **Work kinds:** estimate, link, count. task23 is estimate, compare, link, and ag_task2 is compare, link, count, so the sequences differ.
- **Data devices:** renumbering and a cutover here, a rerating in task23, a late vintage and a non-random audit in ag_task2. These are distinct.
- **Shared lesson:** step 3's second defeat ("one trip counted several times") is the same "count each event once across records" lesson that ag_task2 step 3 (an event recorded in two places, counted twice), ag_task2 step 2 (an e-filing posted twice) and task23 step 3 (claimed catchments added together) also spend.
- **Governing texts and answer shapes:** each sibling has one document that files the test (options brief, grant guideline, ministry circular). The answer shapes vary: an either/or with a list, a top tender, a class per region.
- **Pace:** three rebuilds drawn on one day in one architecture. C5 names this ("whole tasks produced within hours, one after another, in one shape").

## What the author must change

1. Ask a maintenance-standard question, not a choice between two programs on a benefit figure. The asset committee paper should ask whether MS-TX-07's post-trip reconditioning clause stands for 2027/28 and where the seven units go. Remove the options brief that files "two uses of the crew and the test they are judged on". Pin the test (expected supply lost over the 2027/28 summer, in MWh) in the standard's own review clause. Put no dollars, no benefit per crew day and no ratio anywhere in the pack, the paper or the blocks.
2. Keep step 1 as the only named-method step and keep any fit comparison out. Do not ship the initial-conditions likelihood ratio, or any comparison of the random-effects logit with the pooled logit on fit, in a file, a tab or an answer block. The pooled route must be ruled out by the records alone. core.py must show that the method's figure on the records lands within the band of the process's own re-run with oil degradation off, at a few dozen trips a year.
3. Make step 2's deciding misses come from point names reissued after a gap and renumbered at dated rebuilds, settled from events both systems saw. The frozen 1 April 2024 crosswalk alone must not be what the short route misses. Move the unit change off the cutover date so it follows the feed's own revision history, not our usual cutover.
4. Make step 3 impossible to read off site type. Changeover sites need failed or slow changeovers and ties out for work. Single-unit sites need 11 kV backfeed of varying speed. Then supply lost per trip has to be rebuilt trip by trip from breaker events. State the defeated analysis as the sustained-against-momentary definition and the restoration stages, not "one trip counted several times", which two siblings also spend.
5. Do not submit task22 in the same batch as task13, or on the same day as task23 or ag_task2.

## What is working

The question is the one the client proposed for this data, and the state dependence against fragility step is the one the client called strongest. Two of the three steps have no estimator and do real linkage and counting work. The records now read like a lines company's own systems: work orders, a SCADA event export, outage tickets, NIWA readings, load revision cycles, counts that are not round, and distractors nobody names. The call is an either/or with a bay list, with no tier table to substitute into.
