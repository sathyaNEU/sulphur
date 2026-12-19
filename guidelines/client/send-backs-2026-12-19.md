# Send-backs of 2026-12-19 (Duplicate: failed), verbatim

Kept as the author pasted them on 2026-12-19. Client text: it wins over any skill. Every one of the six failed the
Duplicate check while passing Stumped, Determinism and Solution, so the runs were stumped and the tasks still came back.
The root-level `DUPLICATES.md` maps each to the harness cause; `.claude/skills/stumping/references/closed-recipes.md`
turns them into the screen every draw passes.

| Portal id | Build | Verdict | Compared against |
|---|---|---|---|
| 2d026b3c-65e4-403c-9a40-4bccaac5c1f0 | ag_task13 | Rebuild | f8e700dc (task4) |
| 5f7affd1-e483-4af5-b47c-1263d3a6f585 | ag_task4 | Rebuild | f8e700dc (task4) |
| e10c0e38-bbd8-4a03-92f1-6afb6ad24915 | ag_task15 | Rebuild | f8e700dc (task4) |
| 18327116-b08b-4cd9-a922-49bee882e26a | task22 | Rebuild | five dataset tasks in the distribution reliability capital budget setting |
| 2b769a92-a02b-4eb0-aa4a-34423553d9e7 | task23 | Rebuild, formal warning | 4b456953 (task6), fac646a6 (ag_task2) |
| fac646a6-d610-4695-9aa5-4263a35acb5f | ag_task2 | Rebuild, formal warning | 4b456953 (task6), 2b769a92 (task23) |

---

## 2d026b3c-65e4-403c-9a40-4bccaac5c1f0 (ag_task13)

Reward 35. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate failed; Task type
match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. It follows the same solving recipe as your earlier returned task f8e700dc-1f2c-43ed-894a-b19d77e32a04: generated data streams, each hiding one planted identification trick, fed into a schedule formula to pick a tier.

What's wrong:
1. Same recipe as f8e700dc-1f2c-43ed-894a-b19d77e32a04. schedule_bv_ffr_2028.pdf defines discrete bid tiers and a value formula. Three independent steps each work on a generated export (bank_power_metering_2025_2027.csv, aeso_intertie_maintenance_2025_2027.csv with the clearing file, dcs_curtailment_log_2025_2027.csv with ems_governor_modes.db). Each step lists the textbook estimator as wrong and one advanced identification method as right, and the three results are substituted into the schedule to pick the tier. That is the same path as the earlier task with new nouns, so a new setting or new data does not make it a new task.
2. Step 1 separates two mixed meter streams by their different persistence, which repeats the unmixing idea from your other tasks. Step 2 (price slope from scheduled intertie maintenance) and step 3 (open-loop gain from a closed governor loop) each recover one parameter the generator planted, and the answer is then the tier those parameters imply. The data are generated (continuous bank-hours and settlement hours with no real-world gaps or mess), so the winning method is the one that recovers the formula that made them.
3. When this task was returned earlier for an unclear estimator choice, the data were rebuilt but the three-step recipe stayed, so the same problem applies.

How to fix it:
1. Choose a different way of solving, not a different setting for the same steps. Start from real records with their own mess (real market, metering or operator filings) where the deciding facts have to be found, linked and judged, not recovered from a planted structure.
2. Use steps of different kinds: one step where the solver must link or reconcile records across files, one where a stated rule in the documents changes how a quantity is counted, and at most one estimation step that follows from how the process works. Do not end with the same substitution into a tier table.
3. Keep the input package at 10 or more usable files in at least 2 categories, including at least 2 large, messy files and at least 2 distractors, and fill the Alternative Answers / Paths box with each valid route and each tempting wrong route and what rules it out.
4. See the Deep reasoning and Trap examples pages in the guidelines.

What's working: The schedule and workbook make a clear, checkable decision, the committed T100 bid block is stated with its headroom, price margin and expected trip energy, and the three-part structure shows real effort at modelling a power plant's participation in a reserve market.

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## 5f7affd1-e483-4af5-b47c-1263d3a6f585 (ag_task4)

Reward 35. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate failed; Task type
match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. This task follows the same recipe as your earlier returned task f8e700dc-1f2c-43ed-894a-b19d77e32a04: generated panels, each hiding one planted identification trick, fed into a charter formula over statutory tiers.

What's wrong:
1. Template. The structure matches f8e700dc-1f2c-43ed-894a-b19d77e32a04. A charter PDF and a parameter JSON define eight statutory tiers and a welfare formula. Three independent steps each work on a generated panel (vltava_service_block_billing_panel.csv with 24,000 rows, parcel_stormwater_retrofits.csv with 22,000 parcels, and a 24-node by 240-month series). In each, the usual estimator (two-way fixed effects, a kitchen-sink regression, a pooled fit) gives the wrong answer and one named advanced GMM method recovers the planted parameter. A final step substitutes b1 1.695, b2 2.869 and b3 5.361 into the charter formula and picks the best tier, CZK 30.
2. The difficulty comes from knowing the planted trick, not from the business. The test response used two-way fixed effects on the billing panel (b1 2.29 instead of 1.695) and landed on CZK 25. Which tier wins depends on whether the solver spots each stream's planted structure, so the task teaches the same lesson three times: recognise the one hidden identification problem and apply the matching method.
3. Changing the setting, the data or the final test while keeping this path is not a new task. A new setting, tier schedule or welfare formula on the same three steps would be returned for the same reason.

How to fix it:
Rebuild with a different way of solving, not a retelling of the same recipe.
1. Drop the generated one-trick-per-stream panels. Use real or realistic records with their mess (conflicting sources, gaps, unit and definition changes) that the solver has to reconcile.
2. Use steps of different kinds, for example one that applies a rule from a shipped policy or contract document to messy records, one that reconciles two sources that disagree, and one projection or allocation step, rather than three estimation problems with named methods.
3. Keep the decision rule and the documents you wrote, but make the answer turn on at least two hard steps that each move the call by themselves and each have their own figure to check.
See the Deep reasoning and Trap examples pages in the guidelines.

What's working: The charter and the parameter file make the decision rule precise (eight tiers, a stated welfare formula, a clear stopping rule), and the two decoy registers are good distractors. The three panels are internally consistent and the golden schedule reproduces your figures, so the package is clean to evaluate.

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## e10c0e38-bbd8-4a03-92f1-6afb6ad24915 (ag_task15)

Reward 16. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate failed; Task type
match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. It follows the same recipe as your earlier returned task f8e700dc-1f2c-43ed-894a-b19d77e32a04: generated data streams, one planted identification trick in each, fed into charter gates for a verdict.

What's wrong:
1. Same recipe. A charter PDF (hearthline_fy2027_relaunch_charter.pdf) and a parameter workbook define three gates and a GO, HOLD or STOP band. Three independent steps each run on a generated export (64,000 checkout sessions, 120,000 non-member baskets, and match elasticities of 0.4965 and 0.4952 against an exact 0.5 and 0.5), each step lists the textbook estimators as wrong, and each has one named structural method that recovers the planted parameter. The Combine then substitutes the three results into the gates. That is the same recipe as f8e700dc-1f2c-43ed-894a-b19d77e32a04, with the setting changed.
2. Each stream is one planted trick. Step 1 hides a default-specific consideration effect (paid share 74.82% against about 26% to 32% from the standard models). Step 2 hides notch bunching with optimization friction at the free-shipping threshold (elasticity 0.4285, where frictionless or kink readings give 0.1259 or 2.7254). Step 3 hides a two-sided matching equilibrium (about +56.25k matched orders). Each is recovered by recognising the generator's structure, not by judging real messy records.
3. The test response ended at STOP by following the textbook routes, and the committed answer is HOLD. That shows each trick is hard, but the difficulty comes from the planted parameter, which is the same source of difficulty as in the earlier task, so it teaches the same lesson again.

How to fix it:
A new task needs a new way of solving, not new data or a new final test on the same path. Rebuild with these changes:
1. Replace generated streams that each hide one parameter with real data that has its own mess, such as an actual checkout or subscription export with missing sessions, changed plan definitions and duplicate accounts.
2. Use steps of different kinds, where the hard part is a reconciliation, a definition or a derivation that the files force on the solver, rather than three named structural estimators.
3. Do not make the answer depend on recognising which advanced method recovers a planted parameter. If a step needs a modelling choice, it should follow from how the process works.
4. Fill in the Alternative Answers / Paths box with the valid routes and the tempting wrong ones. See the Deep reasoning and Trap examples pages in the guidelines.

What's working: The charter and workbook give a precise, checkable decision frame with three gates, and the memo, authorization workbook and matched-orders file all tie to the same HOLD verdict. The row counts in the exports match what the charter states, and the Combine is clearly stated.

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## 18327116-b08b-4cd9-a922-49bee882e26a (task22)

Version 43. Reward 7. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate failed;
Task type match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. Your identification steps are new and hard, but the decision is a distribution reliability capital budget, a setting the dataset already holds five times.

What's wrong:
1. Existing tasks in the dataset already ask a distribution utility to fund reliability programs by benefit per dollar: picking one of automated switching, cutout reclosers or tree wire by customer-minutes saved per $1 million, picking one of three reliability programs by the continuity compensation each would have saved in 2025, funding storm hardening feeders by B/C under $28.5M with the rest left uncommitted, deciding which feeder automation groups to fund against a SAIDI reduction rule, and choosing which covered conductor circuits pass a cost-benefit test. Your task asks the same kind of question: how to split Waitaki-Canterbury's NZD 32 million FY2028/29 reliability budget across feeder hardening, substation thermal reconditioning and fault-isolation automation by Base BCR (1.818, 1.627 and 1.757), with NZD 8.0M per base tranche and NZD 8.0M held in reserve. A sixth task in this setting cannot be accepted even with new deciding steps.

How to fix it:
(a) Keep the Waitaki-Canterbury data and your two strongest steps: the initial-conditions dynamic random-effects logit that splits true post-trip state dependence (gamma 1.3485 Industrial, 1.3525 Suburban) from permanent bay fragility, and the sequential g-computation that treats post_isolation_backlog_idx as both a mediator of Stage 1 and a confounder of Stage 2 (234.00 to 197.28 minutes on Canterbury Plains circuits). The Step 1 simultaneous Student-t likelihood, with the documented curtailment sign picking the root, can stay as a supporting step, but a very similar identification move is the deciding step of another submission under review, so do not let the call turn on it.
(b) The core must change. Any version that splits or chooses reliability programs by benefit-cost repeats the setting, so renaming the workstreams, changing the budget or moving the reserve will not help.
(c) Directions for this data: ask a maintenance policy question for the 6,000 33/11 kV bays, for example whether to keep reconditioning every bay after a thermal trip or to replace the most fragile bays outright, where the deciding work is how much of the trip recurrence is true state dependence (which reconditioning removes) and how much is permanent fragility (which only replacement removes), with further independent steps for settled peak bay load from bay_load_settlement_revisions.jsonl and outage energy per trip. Or ask whether the control room should change the switching sequence on the 66 kV circuits so backfeed is tried before the backlog builds, decided by the two-stage g-computation and the circuits' overhead exposure. Build at least two hard independent steps into either. Check the example prompts in the guide (https://project-sulfur.learn.joinhandshake.com/examples).

What's working: The diagnostics that reject each naive estimator are concrete (initial-conditions LR of +1658.2, distant-lag recurrence of 0.395 observed against 0.389 from your model and 0.146 from the naive one), and the conforming of the 1 April 2024 CanterGrid cutover and the legacy CG2 ids is careful.

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## 2b769a92-a02b-4eb0-aa4a-34423553d9e7 (task23)

Version 45. Reward 18.0. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate
failed; Task type match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. Each of its three streams turns on recovering one structure built into generated data, won on likelihood, and the streams are multiplied into a ranking: the skeleton of your task 4b456953-2f2b-421b-96c8-ea3ec25c3a32 and a pattern we now return.

What's wrong:
1. The skeleton repeats your task 4b456953-2f2b-421b-96c8-ea3ec25c3a32 and your task fac646a6-d610-4695-9aa5-4263a35acb5f from this round. All three set up three estimates, each recovered by one specialised method from generated data, and combine them by a fixed identity against a line or into a ranking. There it is surge probability, disruption cost and escalation probability against the EUR 4.50 million ceiling, and primary-residence share, entitlement and occupancy against reserve tiers. Here it is sector loads, conduit delivery shares and arm sensitivities, multiplied by each proposal's capture fraction and divided by its cost (Gorse-South Bioreactor 2.2945 against Gorse-East Wetland 1.9493 ug/L per AUD M).
2. Each stream is won on fit by one planted identification. Step 1 is a minimum-volume simplex on a four-source mixture whose 4th singular value (0.0808) matches the lab noise (0.0803). Step 2 is power-law tomography where the exponent c = 2.0125 beats the Poisson form by LR chi^2 4,624.8. Step 3 is a likelihood race over all six causal orderings per arm that returns one textbook case per arm (North confounder with margin +650.0, East collider +586.8, South mediator +641.7). The data carry the signs of a generator: an exact 380.0 t P/yr baseline, 10,000 ROUTINE and 400 BLIND_SPLIT rows and 6,000 events per arm.
3. The causal ordering step repeats an existing task's move. An existing task identifies causal order from non-Gaussian shocks where second moments cannot, and your step 3 does the same with excess kurtosis to set each arm's adjustment set. That step matters to the call, since the top two proposals rest on the South and East sensitivities (1.212 and 1.260). Many recent submissions share this shape: generated records with one hidden structure per stream, a contest on fit that picks it, then the streams combined against a line or into a ranking. Changing the setting or the estimators does not make a new task.
Please treat this as a formal warning. Project Sulfur does not accept tasks that reuse the template or deciding lesson of another task, whether your own or someone else's. Further submissions that do so will lead to removal from the project.

How to fix it:
(a) Keep the remediation tender question and the comparison of proposals on concentration drop per AUD million.
(b) The core must change. Any version where each stream is decided by recovering a planted structure and the streams are multiplied into a ranking repeats your earlier tasks and the pattern above, so swapping one estimator for another will not help.
(c) One direction: build the task on real catchment monitoring records, where the deciding work is how loads were measured (storm events the samplers missed, flow records with gaps, a gauge moved or rerated) and what a past project actually removed against a comparison site, with independent steps that each change the ranking on their own. Check the example prompts in the guide (https://project-sulfur.learn.joinhandshake.com/examples).

What's working: The three estimators are specified precisely and cross-checked (Huber fits, split-half fits, alternative hinge forms), and the unit and datum fixes (the GEO-M1 offset, the flows logged in m3/s, the PO4 basis factor) are cleanly documented.

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## fac646a6-d610-4695-9aa5-4263a35acb5f (ag_task2)

Version 45. Reward 31.0. Stumped passed; Determinism (main, supp) passed; Solution (main, supp) passed; Duplicate
failed; Task type match passed; Stumped type match passed. Review 1: Sent back for fixes.

Verdict: Rebuild the task. It uses the generated three-stream skeleton of your task 4b456953-2f2b-421b-96c8-ea3ec25c3a32, repeats one of its modules, and each stream turns on recovering a structure built into the generated data, a pattern we now return.

What's wrong:
1. This task repeats the skeleton of your task 4b456953-2f2b-421b-96c8-ea3ec25c3a32, the Hub-Maasvlakte release modules. There three estimates per module (surge probability, disruption cost per event-block, escalation probability) are each recovered by one specialised method and combined with the ratified volumes against the EUR 4.50 million ceiling. Here three estimates per region (primary-residence share, entitlement per household, active occupancy share) are each recovered by one specialised method and multiplied by the resolution's identity against the statutory reserve tiers (EUR 133.12 million in Tier II, EUR 269.08 million in Tier III).
2. Your Independent step 1 repeats a module of that task. There, two cost regimes look alike channel by channel and their proportions are re-estimated for each plan ("Adapting those proportions to each plan gives" the cost per event-block). Here the class conditionals are fixed and the primary-residence prior is re-estimated for each treasury by prior-shift EM. Same mechanism and same kind of fix, with a filing channel split added.
3. Each stream is won on fit by one planted identification. Step 1 by a holdout contest (channel-stratified prior-shift EM MAE 0.123 percentage points against 4.483 for logit and 2.532 for pooled EM), step 3 by ICA beating a two-component mixture by 8262.7 and 8472.2 nats, step 2 by the leave-out correction on a generated earnings panel. The data carry the signs of a generator: exactly 420.0 and 440.0 thousand dwellings, 48000 audits, 100000 extracts and digital filers who "rotate the three-indicator mean-shift vector by 54.31 degrees". The ICA step also uses the same non-Gaussian identification idea as your task 2b769a92-a02b-4eb0-aa4a-34423553d9e7 and another task already in the dataset. Many recent submissions share this shape: generated records with one hidden structure per stream, a contest on fit that picks it, then the streams combined against a line or into a ranking. Changing the setting or the estimators does not make a new task.
Please treat this as a formal warning. Project Sulfur does not accept tasks that reuse the template or deciding lesson of another task, whether your own or someone else's. Further submissions that do so will lead to removal from the project.

How to fix it:
(a) Keep the housing equalization question and the regional reserve tiers, which are a real public finance problem.
(b) The core must change. Any version where each stream is decided by fitting the right estimator to generated data, and the streams are multiplied against tiers, repeats your earlier task and the pattern above, so swapping one estimator for another will not help.
(c) One direction: build the task on public Slovenian dwelling and census releases, and make the deciding work how register coverage error shows up in real records (audits that were not drawn at random, dwellings that change use during the year, late filings), with independent steps that each change a region's tier on their own. Check the example prompts in the guide (https://project-sulfur.learn.joinhandshake.com/examples).

What's working: The leave-out correction is well specified, and the six field inspection blocks give a real check on the occupancy step (reproduced with a mean absolute error of 1.37 percentage points).

Please only resubmit once these changes are in and your own test responses still miss the recommendation for an analytical reason. A resubmission without changes will be returned with the same result.

## The author's task sheet on 2026-12-19 (portal status)

| Task | Portal id | Status | Final verdict |
|---|---|---|---|
| 457 | 62a66d96-7d65-4989-b44d-a9dc403872c4 | APPROVED | YES |
| 2 | dd8ea0d0-2237-4643-aca0-b6dabd639ce5 | APPROVED | YES |
| 14 | 36219ff3-281f-455c-9707-cc4904a017f2 | APPROVED | YES |
| 20 | 6167b5a3-d2df-460c-8ac4-390915d0e510 | APPROVED | YES |
| 9 | ebf23cdd-e4b3-40f4-b59a-95ff25751aa8 | APPROVED | YES |
| 26 | d29b3638-56fe-43dd-b9d3-a26bac321028 | APPROVED | YES |
| ag_task10 | 9ce82dc8-3e71-4440-9fa6-1b32a88c6c8c | APPROVED | YES |
| ag_task5 | 75d16538-eb28-4e1a-8d93-6cdd7177e437 | APPROVED | YES |
| 39 | 775d2410-8abb-4221-adc2-bbbb22d89b89 | APPROVED | YES |
| 38 | ff19f7b8-9f67-4b79-8830-fe3f010d4379 | APPROVED | NO (approved one-time, template retired) |
| 34 | 60f7ae51-9f28-43dc-9c80-455137e810ce | APPROVED | NO (approved one-time, template retired) |
| 6 | 4b456953-2f2b-421b-96c8-ea3ec25c3a32 | APPROVED | NO |
| 16 | aab5f553-ce77-401d-81b3-ca7e7215bfcb | REJECTED | NO |
| 13 | 238b1307-701b-4f8b-b44d-c64277f77336 | IN_PROGRESS | NO |
| 1 | 955a716f-052f-42cd-bd6f-3fb23ac0fb7a | REJECTED (rubric too low) | |
| 27 | a71db2a8-f690-4546-b4c9-f8fe23480883 | REJECTED | |
| ag_task13 | 2d026b3c-65e4-403c-9a40-4bccaac5c1f0 | REJECTED | NO |
| 22 | 18327116-b08b-4cd9-a922-49bee882e26a | REJECTED | NO |
| ag_task1 | eb2d6d23-ba4a-4f03-ba7c-353377266a08 | REJECTED | NO |
| 33 | c6f70dbb-3c00-4e30-b929-7b4ebac53f24 | REJECTED | NO |
| ag_task2 | fac646a6-d610-4695-9aa5-4263a35acb5f | REJECTED | NO |
| 23 | 2b769a92-a02b-4eb0-aa4a-34423553d9e7 | REJECTED | NO |
| 4 | f8e700dc-1f2c-43ed-894a-b19d77e32a04 | REJECTED | NO |
| ag_task15 | e10c0e38-bbd8-4a03-92f1-6afb6ad24915 | REJECTED | NO |
| ag_task4 | 5f7affd1-e483-4af5-b47c-1263d3a6f585 | REJECTED | |

## The reviewer's analysis of the Fellow's duplicate returns (shared with the author, 2026-12-19), verbatim

This is a super quick analysis on your tasks that can give you some insight:

Duplicate returns for fellow d1b48eec: summary of the analysis

Bottom line: The issue isn't resemblance to other fellows' tasks. The tasks resemble each other. All of them come from an Antigravity agent pipeline with version numbers ("Architecture v5", "v6"), so each new task is the same design applied to a new setting. That makes them templates by construction, and both formal warnings (2b769a92, fac646a6) are well founded.

What the pipeline is
- Seen in the screenshot: task labels with version numbers ("ag_task1 (v6)", "ag_task4 (Architecture v5)"), and the agent running scripts called skeleton.py, template_check.py and guard.py. These point to one reusable blueprint that keeps being revised.
- Inferred from the tasks: the same structure every time, data generated to fit the answer, packages that look alike down to the details, and whole tasks produced within hours. The pipeline itself wasn't visible, only what it produces.

Two templates cover at least 16 tasks
- Template B (f8e700dc, 2d026b3c, e10c0e38, 5f7affd1, 2b769a92, fac646a6, and 18327116, which was returned for its setting):
  1. A charter PDF.
  2. Three generated data streams, each solved with a named method that recovers a planted value.
  3. Those values plugged into the charter's formula, with some files excluded "per Section 1.x", then compared against tiers.
- Template A (c6f70dbb, eb2d6d23): clean the data, then three channels feeding a threshold for each unit. The deciding step is the same one used in 305bc17c.
- The setting changes and the solve path stays the same. The guide counts that as templating: building from a skeleton or generator is templating, and "the lesson is the whole solve path".

The data is generated, with the answer built in
- Examples:
  - The weather "data" is standardised index numbers, not real readings.
  - The ASX trades use fake ISINs (AU00000000UV).
  - The MISO settlements are dated 2027.
  - Messy date formats were added on purpose, and row counts are round numbers.
  - The spreadsheets and documents name invented authors, and their dates fit the story rather than reality:
  - 2d026b3c's files are dated 2027-28.
  - Two tasks have files dated after they were submitted.
  - The answer files have blank metadata.
- Every package has the same layout: target (N).zip, golden.zip, and 2-4 distractor files that the charter itself declares out of scope.
- This breaks the guide's "avoid generated data where you wrote the answer".
