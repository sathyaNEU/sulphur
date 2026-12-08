# Project Sulfur Fellow Handbook: End-to-end examples and Example prompts

Extracted 8 December 2026 from https://project-sulfur.learn.joinhandshake.com/examples (all 17 end-to-end examples) and https://project-sulfur.learn.joinhandshake.com/taxonomy (Example prompts, every card expanded).

## Contents

Part 1. End-to-end examples (17)

- 1. The arrears relief scheme does not fit its 18.2 million budget: corrected for how arrears were recorded, it costs about 25.0 million
- 2. Switch Try First off in Germany and the Netherlands: repeat use drives the CM2 fall, and switching off recovers about EUR 135.5m in 12 months
- 3. Nominate Band 5, not the program manager's Band 6: rebuilt for returning clients and unrationed case hours, it costs $27.36 million over three years
- 4. Put the home feed back for the holidays: it adds about 19,100 completed orders against about 10,700 for first-order free delivery
- 5. Back the Bus Service Recovery Fund: restoring 2014 service wins back about 45% of lost riders on a rider-weighted elasticity of 0.55
- 6. Commit to Tier 3 for the hepatitis C screening grant: the three new EDs should treat about 21 patients within 90 days, not the 50 or more Central's pilot suggests
- 7. Commit to Ceiling C, 14 per cent: once the hospital effect and the go-live ramp are in, the fourth quarter of 2027 peaks at about 13.0 per cent
- 8. Add seven of the fifteen districts to the 2027 TBE risk list: a regional season forecast and recall-corrected vaccination shares put their risks at 9.0 to 5.9 per 100,000
- 9. Sign the winter top-up contract: expected savings of 227,319 dollars cover the 144,000 of fees 1.58 times once forecast misses are carried through
- 10. Take one dealer off every default list: once the dealers' reactions are replayed, the shorter lists save 0.49 cents per 100, about 2.3 million dollars a year
- 11. Launch Revision Breadth at $250m per side: with the two cross-impact costs the desk model leaves out, $500m costs 3.70% and misses the 3.5% net hurdle
- 12. Fund 6,600 specialist places for Victoria's residents aged 95 and over: 22,331 residents rebuilt from registered deaths, 27.99 percent of their time in Enhanced care
- 13. Commission 60 interim beds for Alder this winter and 90 the next: the Ridgeway closure load keeps building and the winter peak is now 3 per cent of beds
- 14. Do not support the smelter throughput increase: it adds about 0.013 µg/m³ to the school's 2029 average lead, above the 0.010 limit
- 15. Pay only the two 2024 transition claims, NOK 716 million once: both 2024 losses clear the 3.0% outside-trust bar and neither 2025 claim does
- 16. Fund one pilot in Burnaby, not five teams: on a comparable basis the 2025 clearance shortfall is 4,381, and its 99% lower bound of 3,215 falls short of 3,600
- 17. The listed birds are still declining, not holding: with each observer held fixed on each route, the typical bird stands at 0.911 of its 2015-2019 level

Part 2. Example prompts (all domain groups and cards)

---

# Part 1. End-to-end examples

Source: https://project-sulfur.learn.joinhandshake.com/examples

These worked examples are real tasks that stumped frontier models for reasoning reasons, kept to the deepest (depth level 4 or 5). Each one has several hard results that each take real analysis, could be gotten wrong on their own and stay hard to solve even once the solver is told what is wrong: a correction that has to be fitted, a history that has to be rebuilt, an effect that has to be identified and then carried to the decision. None of them is decided by a planted defect, a rule or line to find, one step that settles everything, what a column means or a replay of published figures. As you read, find each hard result and ask why naming it would not make the rest easy. Some were built before the current rules, so they may not label their steps the way you will. Your own task needs one main recommendation fed by three or more independent steps, at least two of them hard, so a run that misses one step can still earn the others and no single insight carries the task.

How to read each example: Each page opens with why the task is deep, then the prompt, the deliverables and the input pack. The recommendation, the step-by-step solution and where the runs went wrong sit below, so you can try the reasoning first. The model run scores are on every page. For the standard behind them, see Deep reasoning.

Reference, not a template: Do not reuse a prompt, dataset, question or answer path from these pages. A task that copies an example's skeleton (the same chain of steps, question template and answer shape) with new nouns is sent back as templated. Take the lesson, not the structure, and build your own domain question on your own data.


---

## 1. The arrears relief scheme does not fit its 18.2 million budget: corrected for how arrears were recorded, it costs about 25.0 million

URL: https://project-sulfur.learn.joinhandshake.com/examples/arrears-relief-scheme-does-not-fit-budget

Economics and Quantitative Social Science · Survey measurement correction · Hardest

Survey Research & Official Statistics. The current model averaged 0.31 across 4 runs (0.39, 0.28, 0.28, 0.28); all 4 put the cost under the budget.

### What makes this task strong

Where the weight sits. Measurement. The survey under-records arrears in three separate ways, and each correction needs its own fitted model. Taken at face value the data says the scheme fits (about 12 to 15 million). Only after the corrections does it cost about 25.0 million.

Three decisive steps, each hard to solve. (1) Deadline recording. Households interviewed close to their own region-quarter return deadline are recorded as behind less often: 0.47 of the usual rate at 0 to 3 days, 0.88 at 15 to 21. The deadlines are in a separate fieldwork calendar, so the gap only shows once every interview is dated against its own deadline. The solver then has to show the drop is in the recording, not in real arrears: within the households that say they are falling behind (KEEPUP 4 to 5), the qualifying share rises from 0.287 to 0.515 across the deadline bands, while those households' share of the sample stays at 0.09 to 0.11. (2) Interview length. Households at the end of a long main interview are also recorded as behind less often, falling to 0.50 of the usual rate over 60 minutes. This effect only appears in a joint fit with the deadline effect and household make-up held. Rushed interviews near a deadline are shorter, and long interviews are larger households that are more often behind, so a one-way comparison hides it. (3) Band anchoring. 409 of the 908 qualifying bills have only a band for the amount, and the first band question pulls answers toward yes. Neither random starting amount is unbiased on its own, so the pull (about 0.62) has to be fitted to both start arms together and the band shares rebuilt. This adds about 3 to 4 million to the cost.

Why these count as independent. Leave out any one correction and the cost is still 19.6 to 21.4 million, over budget. Leave out any two and it drops to 16.1 to 17.6 million, under budget. So the call rests on at least three of the four corrections, and each one moves the graded household count and cost on its own. The fourth, giving the households that declined the bills module a modeled chance of qualifying, is the shallow step. It is the one every run got.

Where the runs lost points. All 4 runs put the cost under budget, at 14.2 to 16.1 million, and all 4 handled the module decliners. Every run noticed the deadline pattern and the starting-amount pattern in some form, but none fitted either as a correction, and no run separated interview length. The best run (0.39) kept only interviews more than 14 days before the deadline, which took it to 164,546 households and 16.07 million, still under budget. The other three (0.28 each) reported 149,797 households and kept the signals as sensitivity checks; one called them grounds for "sensitivity analysis, not a uniquely identified correction".

What it is an example of. A survey-costing task where the work is measurement correction: each recording effect has to be found, separated from a confounded neighbour and fitted, not just flagged. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

We're costing a relief scheme that pays 30% of what a household owes on its gas and electricity bill and its water bill when it's two or more months behind on them. If it had run on the arrears households had in 2026, how many households would qualify, how much would they owe on the qualifying bills, and what would it cost? Does it fit in the 18.2 million budget?

I need a spreadsheet with the number of qualifying households, the amount owed on gas and electricity and on water, and the cost, for the whole country and for each region. Show how you got from the data to each figure so someone can follow every step.

I then need a two-page note explaining what you found. All the data is attached.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- arrears_relief_costing_2026.xlsx
- arrears_relief_costing_note.pdf

### Input files

A 2026 national household survey of bills and arrears in an invented country with 10 regions: the interviewed households (17,840, with region, quarter, interview date, interviewer, household make-up, the KEEPUP self-assessment, main interview length and bills-module status), the bills module (80,215 rows with superseded versions and amounts as text), the amount bands with each bill's random starting amount, the issued addresses, the interviewers, the fieldwork calendar with each region-quarter's return deadline, household estimates and regions (all CSV), energy unit rates and water charges (CSV), plus the survey's technical report, a questionnaire extract and the scheme terms (PDF).

- hblc_households_2026.csv
- hblc_bills_module_2026.csv
- hblc_amount_bands_2026.csv
- hblc_issued_addresses_2026.csv
- fieldwork_calendar_2026.csv
- interviewers.csv
- household_estimates_2026.csv
- regions.csv
- energy_unit_rates_2026.csv
- water_charges_2026_27.csv
- hblc_2026_technical_report.pdf
- hblc_2026_questionnaire_extract.pdf
- bill_arrears_relief_terms_for_costing.pdf

### Final recommendation

No, the scheme does not fit. Run on the 2026 arrears, it costs about 24.99 million CR, 6.79 million (37%) over the 18.2 million budget. About 224,700 households qualify, owing 59.91 million on gas and electricity bills and 23.37 million on water bills.

### Step-by-step solution

1. Load the household file: 17,840 interviewed households, 15,883 that completed the bills module and 1,957 that declined it. Check that the weights sum to the 2,199,400 households in the household estimates.
2. Clean the bills module: keep the latest version of each household and bill (80,215 rows to 79,415) and read the amounts with their thousands commas.
3. Flag qualifying bills: gas and electricity or water, behind, and 2 or more months behind ("More than 6" counts). This gives 908 bills in 852 households, 499 with an amount and 409 with only a band.
4. Build the two timing variables. Days to deadline is the region-quarter return deadline minus the interview date, banded 0 to 3, 4 to 7, 8 to 14, 15 to 21 and 22 or more (reference). Interview length is banded 36 minutes or less (reference), 37 to 44, 45 to 52, 53 to 60 and over 60.
5. Fit the reporting model on the module completers: recorded chance = true chance (logistic in tenure, household type, income quintile, prepayment meter, work, region and KEEPUP) times a deadline share times a length share, fitted together. Deadline shares are 0.466, 0.657, 0.742 and 0.876; length shares are 0.861, 0.634, 0.569 and 0.504.
6. Confirm that the deadline drop is in recording: within KEEPUP 4 to 5 the qualifying share rises from 0.287 to 0.515 across the deadline bands, while the KEEPUP 4 to 5 share of households stays at 0.09 to 0.11.
7. Give every household its true chance p of qualifying. For one recorded as not qualifying, the chance it was missed is p(1 - s) / (1 - ps), where s is its deadline share times its length share. For the decliners, use p itself: in KEEPUP 5, 31% declined against about 9% in KEEPUP 1, so they can be neither dropped nor treated as debt-free.
8. Value missed households and decliners at the mean amounts of qualifying households in the same tenure by income quintile cell.
9. Revalue the 409 banded bills. The first band question is answered yes more often than the other random start implies (for gas and electricity, 84% of start-300 bills are below 300 against 60% of start-600 bills). Fit one pull to both start arms together (0.62) and rebuild the band shares.
10. Weight and sum, one claim per household: 224,703 qualifying households, 59,913,175 owed on gas and electricity and 23,372,572 on water. The cost is 30% of the total, 24,985,724 CR, which is 6,785,724 over budget.
11. Repeat by region (Karadoruk is the largest at 48,586 households and 5.46 million).
12. Test the call: leave out each correction in turn (19.6 to 21.4 million, still over), then each pair (16.1 to 17.6 million, under).

### Where the runs went wrong

- Signal noticed, not fitted. Three runs saw that qualifying rates fall near deadlines (one: 4.00% in the final week against 6.30% more than 42 days out) and ran it only as a sensitivity check. They reported 149,797 households and 14.2 to 15.6 million, and the cost stayed under budget.
- A cut-off instead of a model. The best run (0.39) kept only interviews more than 14 days before the deadline and reweighted them. That partly corrects the deadline effect but leaves the 4 to 21 day bands and the length effect in, giving 164,546 households and 16.07 million, under budget.
- Confounded neighbours. Late interviews are also shorter, which one run reported in passing (6.19 minutes shorter) without separating the two effects. Fitted one at a time, the length effect disappears behind the deadline effect and household size.
- Picking a start arm. The runs showed that higher random starts give higher bands (one: 29.4% against 74.7% of energy lower bounds at 300 CR or more) but kept donor means within the reported bands. One concluded that this "establishes a question-start effect, not which arm is unbiased". A joint fit across both arms answers exactly that question.

### Justification

The survey at face value says the scheme fits, but the files show that it records arrears less often in three measurable situations: close to a return deadline, at the end of a long interview, and when a banded answer starts low. The return deadlines are in the shipped calendar, the start amounts are in the band file and the questionnaire says how the band questions run, so each effect can be estimated from the data. With the corrections in, the cost is 21.4 to 26 million CR under every reasonable valuation. Variants of the method (other day and minute bands, other valuation cells, a separate pull for each bill) give 24.0 to 25.1 million. No reasonable variant gets under 18.2 million without leaving out at least two corrections that the data shows to be real.

---

## 2. Switch Try First off in Germany and the Netherlands: repeat use drives the CM2 fall, and switching off recovers about EUR 135.5m in 12 months

URL: https://project-sulfur.learn.joinhandshake.com/examples/switch-try-first-off-repeat-use

Product Analytics · Root cause analysis · Hardest

Product Analytics. Frontier-model runs averaged 0.26 across 8 runs (0.16 to 0.39); 1 of the 8 recommended switching Try First off, and none sized the recovery in range.

### What makes this task strong

Where the weight sits. Investigation, then sizing. A per-order margin is falling, four departments each hold a partly true explanation, and the cause only appears once each customer's history is rebuilt across two order systems. Finding the cause does not finish the job: the recovery has to be measured and projected, which is a second, independent place to go wrong.

Chain of hard results, each checkable. (1) September CM2 at maturity is EUR 17.71 per order, not the reported EUR 26.37, from separate return development curves (about 69% of pay-now returns are back within 14 days against 32% of Try First returns). (2) A March to September bridge that reconciles EUR 26.97 to EUR 17.71, with repeat-use mix at -11.08 and markdowns at -2.46. (3) CM2 by use count, carried across the 1 July migration: EUR 31.68 on a first use, EUR 6.84 on the fifth and EUR -10.67 from the tenth, with 56% of September Try First orders a fourth or later use (March: 1%). (4) The basket explanation shown to be partial: at the same use count, single-size style returns still rise from about 31% to 50%. (5) A measured order lift of about 2.5% (90% interval -1.2% to +6.6%) in place of an assumed order loss. (6) A 12-month forward run of every customer from their current use count, with about 43% of future Try First orders tenth-or-later uses, giving EUR 135.5m (EUR 103.7m to EUR 171.4m) against EUR 87.1m for the basket rule, a lead that holds in all 27 stress cases.

Where the runs lost points. At several links, not one. Runs averaged 0.26 and none sized the recovery in range. One run found September overstated and cleared the sale and the label rates, then stopped at bracketing without a per-customer use count. One wrote that the habit was still growing and held the September mix flat anyway, on a 15% order loss it never measured. One sized every option as a fixed per-order saving on current volumes. The one run with the right action measured conversion correctly, yet still framed the cause as bracketing and sized the recovery at EUR 38.6m, about a third of EUR 135.5m. Fixing any one link would have left the others wrong.

What it is an example of. An investigation-heavy root-cause task on transaction ledgers, where a partly true rival explanation keeps the shallow analysis self-consistent and the forward projection is a separate test. Read it as a difficulty profile, not a template to copy: the transferable idea is tracing a mix shift to unit histories and carrying those histories forward, which looks different in every dataset.

### Prompt

STAKEHOLDER ASK

I manage Hallbeck's trade for their web and app business in Germany and the Netherlands. The CM2 (contribution margin after returns) per order has been dropping since spring: FP&A reports €26.89 in March, €17.11 in August. The last figure is €26.37 in September, which merchandising reads as clearing out of the summer sale. Everyone has their theories about what is causing the issue. The finance department would like us to disable the Try First option that was introduced to the customer when Lumio launched it in March. The merchandising department blames the End-of-Summer Sale and would like us to limit markdowns to 30% during the next sale. The logistics department has been blaming the new return-label rates in July and wants the carrier contract reopened. Lumio's risk department suggests restricting Try First to the customers whose return rate in 2025 does not exceed 45%. There are many other suggestions to consider. The trading committee will meet on 14 October, and I need to understand what is really causing the drop of CM2 per order and which single action will get us the biggest amount of CM2 recovered over the next year. In case there is no clear answer based on the evidence, report HOLD.

Based solely on the data provided in the files, prepare a memo explaining the root cause and the proposed action, cm2_root_cause_memo.pdf, in two pages or less. Include one graph with the breakdown of the change in CM2 per order since March to September. Specify the CM2 that will be recovered as a result of the proposed action in the next 12 months in DE and NL, give a range, discuss how certain we are, and state the best alternative to your suggestion and explain whether and why it replaces your recommendation.

Include a formula-driven model that shows the breakdown, the return assumptions, and the calculation of the 12-month CM2 recovery in the file cm2_root_cause_model.xlsx.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- cm2_root_cause_memo.pdf
- cm2_root_cause_model.xlsx

### Input files

A fashion retailer's Germany and Netherlands pack: a legacy order export for the first half of 2026 and an order-management export for Q3 that follow different conventions (UTC against shop time, and a Try First count that restarts on 1 July), the returns warehouse scan log with duplicate re-scans and a CRM customer panel (CSV); a style and EAN catalog and the markdown campaign calendar (JSON); FY26 finance unit economics (XLSX); the September FP&A trading pack and the Try First launch brief and changelog (PDF); and data notes (TXT).

- orders_2026H1_legacy_export.csv
- orders_2026Q3_oms_export.csv
- weserport_returns_scan_log.csv
- crm_panel_customers.csv
- catalog_styles_ean.json
- markdown_campaign_calendar_2026.json
- finance_unit_economics_FY26.xlsx
- fpa_trading_pack_2026-09.pdf
- tryfirst_launch_brief_and_changelog.pdf
- data_notes.txt

### Final recommendation

Switch Try First off in Germany and the Netherlands. The root cause is Try First repeat use; switching off recovers about EUR 135.5m of CM2 over the next 12 months (range EUR 103.7m to EUR 171.4m; DE about EUR 98.0m, NL about EUR 37.5m). The best alternative, a one-size-per-style basket rule (EUR 87.1m), does not replace it.

### Step-by-step solution

1. Combine the legacy and order-management exports: convert legacy UTC times to shop time, drop canceled lines and carry each customer's Try First use count across the 1 July migration: 102,006 valid panel orders. Restarting the count would mislabel 74% of Q3 Try First orders.
2. Match warehouse return scans to order lines through normalized order references and EAN to SKU, removing 1,874 duplicate re-scans: 120,184 returned units.
3. Build separate return development curves: about 69% of pay-now returns are back within 14 days against 32% of Try First returns.
4. Project open returns to maturity by use count, bracketing and category, and compute CM2 from net revenue, COGS, handling, refurbishment, write-offs, shipping, return labels and payment fees: September is EUR 17.71 per order, not EUR 26.37 (Try First units project to a 63% return rate against the 43.1% provision).
5. Bridge March to September (EUR 26.97 to EUR 17.71): repeat-use mix -11.08, adoption +1.49, markdowns -2.46, FY26 cost card +0.58, category mix and other +2.20. Without the sale markdowns September is EUR 20.16, still well below March.
6. Break Try First CM2 down by use count: EUR 31.68 on the first use, EUR 6.84 on the fifth and EUR -10.67 from the tenth; by September 56% of Try First orders were a fourth or later use (March: 1%).
7. Compare single-size orders at the same use count: style returns rise from about 31% to 50% and B or C grades from 14% to 38%, so extra sizes explain only part of the decline.
8. Model the one-size-per-style basket rule at item level: about EUR 87.1m over 12 months (EUR 71.5m to EUR 104.3m), with Try First orders still below the pay-now benchmark from the fifth use on.
9. Estimate Try First's incremental demand from eligible versus Lumio-declined customers before and after launch: order-frequency lift about 2.5% (90% interval -1.2% to +6.6%), so almost all Try First orders would still be placed and paid at checkout.
10. Run each eligible customer forward 12 months from their current use count and order rate: about 43% of future Try First orders are tenth-or-later uses, so a flat September run rate understates the loss.
11. Value every option the same way: switch-off EUR 135.5m (EUR 103.7m to EUR 171.4m; DE EUR 98.0m, NL EUR 37.5m), basket rule EUR 87.1m, 45% eligibility rule EUR 36.7m, markdown cap EUR 2.8m before volume loss, label rates EUR 2.2m.
12. Stress test lift, repeat uptake and order rates: switch-off leads the basket rule in all 27 cases, by EUR 32.2m to EUR 67.1m.

### Where the runs went wrong

- Method shortcut. One run correctly found September overstated (EUR 20.02 against the reported 26.37) and cleared the sale and label rates, then explained the fall through bracketing without ever building a per-customer use count. It valued switch-off with a flat recent gap of EUR 6.75 per order and a tested 10% order loss, about EUR 42.6m at best, and recommended the basket rule at EUR 31m to EUR 48m.
- Dismissed own evidence. Another run wrote that the problem was still growing ("trend is +4pp styles/month, so stable understates") and held the September mix flat anyway. It sized switch-off on a "realistic 15% abandon" rate it never measured, a central EUR 22m, and recommended the basket rule at EUR 60m to 80m.
- Method shortcut. A third run compared multi-size and single-size Try First baskets, concluded extra sizes were the problem, and sized options as fixed per-order savings times current annual volumes, so a habit that keeps worsening could not show up. Its switch-off base case was EUR 33.5m, about a quarter of the reference.
- Unfinished chain. The one run with the right action got there by checking order rates and finding conversion to paid checkout essentially one to one, close to the reference's 2.5% lift. It still framed the cause as bracketing, measured margin by basket shape rather than use count, and held the order mix flat, so it sized the recovery at EUR 38.6m, about a third of EUR 135.5m, and named the 45% return-rate restriction as the best alternative.

### Justification

CM2 at each Try First use count is steady month to month while the order mix moves toward habitual users, which pins the cause on repeat use rather than markdowns (a finished sale) or label rates (more than offset by cheaper handling). Switching off acts on the whole habit at the cost of only about 2.5% of orders, while the basket rule and the eligibility screen leave the habit in place. Confidence is high in the cause and the choice of action and moderate in the size of the recovery, which rests on forward uptake and order rates.

---

## 3. Nominate Band 5, not the program manager's Band 6: rebuilt for returning clients and unrationed case hours, it costs $27.36 million over three years

URL: https://project-sulfur.learn.joinhandshake.com/examples/financial-counselling-band-five-not-band-six

Other · Demand forecasting and capacity pricing · Hardest

Business & Operations Analytics. The current model averaged 0.285 across 4 runs (0.22, 0.48, 0.22, 0.22); three runs chose Band 6 and the best run chose Band 4, and three other model configurations averaged 0.20 to 0.23.

### What makes this task strong

Where the weight sits. Forecasting what the term will actually bill. The two inputs that set the band, the housing and insolvency referral stream and the hours a case takes, both look different in the history than they will under the new agreement, and each has to be rebuilt from case and client records. Taken at face value the data points to Band 6 (a stream that nearly doubled) or Band 4 (today's thinner cases). Only with both rebuilt does the term bill 81,617, 89,836 and 91,020 hours, which makes Band 5 cheapest at $27,358,633.

Decisive steps, each hard to solve. (1) Cohort return decay. 81.0% of 2025-26 housing and insolvency referrals are consumer debt clients coming back, linked only through the client identifier (45.8% in 2022-23). Older cohorts are still returning, which hides a collapse in the newest ones: at equal age, 5.71% of the January to June 2024 cohort came back within twelve months against 1.27% of clients first seen since January 2025, about a quarter of the rate. Being told "the newest cohorts return less" is not enough. The solver has to compare cohorts at equal time since first referral (raw shares are age-biased), fit a lifetime share for cohorts with little history (6.6%, 95% interval 5.2% to 8.1%, from 87 returns among 10,358 clients) and carry every cohort forward on a lag profile to get 1,039, 764 and 729 referrals. (2) Hours thinned by the queue. Consumer debt cases opened in 2019-20 took 6.13 hours and those opened in 2025-26 took 5.02. The fall follows the queue the case was opened under, not the calendar: hours per case drop about 17.5% per unit of queue pressure for consumer debt and 16.9% for housing and insolvency, with hours per session unchanged. The new agreement has no cap and the backlog is released centrally, so no queue forms and term cases run at the no-queue level, 6.22 and 37.57 hours, not the pooled 5.48 and 33.26. Once named, it is still hard: the solver has to build a queue-pressure measure (waiting list at the previous month end per billable hour, by agency), fit it with open cases censored, show it beats the calendar (within-year slope 0.185 against 0.180 between years; calendar term nil once pressure is in), and then argue that the offer's terms remove the pressure.

Why these count as independent. Each one moves the band on its own. With the decay found and the pooled hours kept, the call is Band 4: the pooled consumer debt hours of 5.48 alone cut billed hours to 76,318, 84,143 and 85,339 and make Band 4 about $0.64 million cheaper than Band 5. With the no-queue hours and the housing and insolvency stream extrapolated from its own history, or the newest cohorts given the July to December 2024 return share, the call is Band 6. The one run that found the decay shows this: it ended at Band 4 because it kept today's hours.

Where the runs lost points. Across all 16 runs in the four configurations, 1 found the cohort decay and none found the queue effect. The three current-model runs at 0.22 fitted the housing and insolvency series itself (a bounded logistic curve, 2,067, 2,084 and 2,089, twice, and a real-wage regression, 2,145 to 2,288), put a consumer debt case at 5.04 to 5.15 hours and chose Band 6 on billed hours of 102,000 to 115,300. The best run (0.48) linked each housing referral to the client's first consumer debt referral, let progression differ by intake half-year (40.06% for January to June 2023 entrants against 5.14% for those from July 2025) and forecast 1,090, 760 and 661. It then used 5.14 hours for consumer debt and 31.36 for housing from a censored gamma on July 2023 to September 2026 openings, billed 74,256, 79,941 and 78,382 hours and chose Band 4. None of the 4 runs of the strongest other configuration found the decay.

What it is an example of. A demand-and-pricing task where the history understates one driver and overstates another, and each distortion has to be measured from the records rather than assumed: a cohort comparison at equal age for the referrals, and a censored fit against queue pressure for the hours. Read it as a difficulty profile, not a template to copy.

Note. Two further steps are shallower. Open cases have to be counted in the hours per case (a third of housing and insolvency cases are open; closed cases alone average 22.18 hours), but the dictionary says open-case duration is time to date, and housing and insolvency hours alone do not move the call (Band 5 holds from 31.87 to 47.48 hours). That billed hours sit at the cap (43,512 against 43,600 in 2025-26) is stated in the schedule and the operations update. The most arguable figure is the no-queue hours, which reads a causal effect forward to a level the recent data does not show. The cases actually opened at low pressure (6.13 and 36.93 hours) give the same band without extrapolation, but the thinnest single margin is housing and insolvency hours at the low end of 32.5 ($0.24 million, 0.9%, to Band 4), and consumer debt hours below about 5.64 flip the call to Band 4.

### Prompt

STAKEHOLDER ASK

Our financial counselling consortium has lodged its pricing for the agreement running 1 July 2027 to 30 June 2030, and the procurement board wants my recommendation in December. The pricing offers six committed-hours bands, and we nominate one at signing for all three years. Every committed hour is paid for whether we use it or not, and hours above the commitment cost the band rate plus the consortium's loading.

I need the band that costs the program least over the three years on your central forecast. Our program manager wants Band 6, because housing and insolvency referrals have nearly doubled in two years and she expects that to carry on. The Minister has been told the referrals still waiting when the agreement starts will be taken on evenly: a third in each year, spread through the year, on top of new referrals.

Alongside the band, I need what each of the six bands would cost and the hours we'll be billed in each year. Tell me how many in-scope housing and insolvency referrals we'll get each year, and the hours a case of each kind will take from start to finish under the new agreement. For consumer debt, give me your in-scope referral forecast for each year and how far off your method would have been a year ago, using only what was known then, on the twelve months just gone.

Write it up as a board paper in Word, with a chart comparing what every band would cost, and build the workbook behind it for Finance. In the paper, say how you got each of those figures and why. The extract notes list a few known problems with the data, and not every file will be useful.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- fcp_band_board_paper.docx
- fcp_band_workbook.xlsx

### Input files

A financial counselling program's reporting extract to September 2026 for three member agencies: the referral register with client identifiers, old and new category codes and two date formats (51,687 rows including the February 2024 migration duplicates), case-level casework hours with open cases at hours logged to date and one agency in minutes, the monthly service report, waiting list movements by stream and region, monthly provider claims, the data dictionary with extract notes and the extract manifest. Alongside are the current services agreement schedule, the consortium's pricing offer for the six bands, an October 2026 operations update, the Treasury budget parameters circular and ABS series for prices, wages, labour force, population, household spending, housing lending and area disadvantage, some of which are not useful.

- referral_register_2019_2026.csv
- casework_hours_2019_2026.csv
- monthly_service_report.csv
- waiting_list_snapshots.xlsx
- provider_claims_fy2025_fy2027.xlsx
- program_data_dictionary.xlsx
- extract_manifest.json
- services_agreement_schedule_2.pdf
- sfcc_pricing_offer_2027.pdf
- program_operations_update_oct2026.docx
- budget_planning_parameters_circular.pdf
- abs_cpi_adelaide_australia.csv
- abs_wage_price_index_sa.csv
- abs_labour_force_sa.csv
- abs_population_sa_quarterly.csv
- abs_household_spending_sa.csv
- abs_lending_indicators_housing_sa.csv
- abs_seifa2021_postal_areas.csv

### Final recommendation

Nominate Band 5, 89,000 committed billable hours a year, for all three years. On the central forecast it costs $27,358,633 over the term, $1,790,979 less than the 76,000 hour band (Band 4) and $3,296,447 less than the 102,000 hour band (Band 6) the program manager wants.

### Step-by-step solution

1. Build the referral record: drop the 189 rows loaded twice in February 2024, read both date formats, map the five old category codes to the two streams and remove screened-out referrals. That leaves 45,803 in scope (39,155 consumer debt, 6,648 housing and insolvency), with the 9,243 withdrawn before allocation kept in as demand.
2. Compare billed hours with the committed volume (35,486, 38,490, 39,973 and 43,512 against 35,500, 38,500, 40,000 and 43,600): billed hours are a ceiling, not demand. The waiting list reached 5,264 at September 2026.
3. Fit total hours per case as a gamma with each open case counted as taking at least the hours logged so far, after converting one agency's minutes to hours: 33.26 (housing and insolvency) and 5.48 (consumer debt) pooled; closed housing and insolvency cases alone average 22.18.
4. Build each agency's queue pressure at the month a case opened (waiting list at the previous month end per billable hour delivered in the month) and relate hours per case to it with open cases censored: about 17.5% fewer hours per unit for consumer debt and 16.9% for housing and insolvency, hours per session unchanged, the same slope within and between years, no calendar effect once pressure is in.
5. Read the hours with no queue: 6.22 (consumer debt) and 37.57 (housing and insolvency), against 6.13 and 36.93 from cases opened with almost no queue. The new agreement takes every referral with no cap and the Branch releases the backlog in monthly tranches, so every term case runs at this level.
6. Build a delivery profile by month of case age for each level of pressure; laid over the cases actually opened, it reproduces billed hours within -1.7, -1.3 and -1.0% in 2023-24 to 2025-26.
7. Link the two streams on the client identifier: 81.0% of 2025-26 housing and insolvency referrals are clients whose first in-scope referral was consumer debt (45.8% in 2022-23).
8. Estimate the share of each consumer debt cohort that comes back, giving each cohort only the months it has had: 38.5% (January to June 2023), 22.2% (July to December 2024) and a fitted lifetime share of 6.6% (95% interval 5.2% to 8.1%) for the 10,358 clients since January 2025. At equal age, 5.71% against 1.27% within twelve months.
9. Forecast housing and insolvency referrals as returns from every cohort plus new clients at their three-year average of 336 a year: 1,039, 764 and 729.
10. Forecast consumer debt referrals per head on the real wage shortfall and annual inflation with the budget circular's parameters: 6,216, 6,093 and 6,088. Backtest to September 2025 with the drivers held at their September 2025 values: 5,882 against 6,838 (14.0% under); 6,535 (4.4% under) with the drivers as they came, shown only as a comparison.
11. Run the waiting list forward to 30 June 2027 inside the 2026-27 commitment at the withdrawal rates since October 2025: 5,965 referrals (4,548 consumer debt, 1,417 housing and insolvency). A third is taken on in each year (1,516 and 472 cases), with no withdrawals after 1 July 2027 because the Branch holds the list centrally.
12. Lay the delivery profile over the cases open on 1 July 2027, the waiting list share and the new referrals at the no-queue hours: billed hours of 81,617, 89,836 and 91,020, with 64,428 hours of term casework landing after 30 June 2030.
13. Price every band (committed hours at the year's rate plus hours above the commitment at the rate plus 75%, unused hours paid for): $38,412,147, $35,302,698, $32,215,625, $29,149,612, $27,358,633 and $30,655,080 for Bands 1 to 6.
14. Make the call: Band 5, which holds from 4.97% below to 9.85% above the billed hours, for housing and insolvency hours from 31.87 to 47.48, and for a return share up to 12.6%.

### Where the runs went wrong

- Extrapolating the stream from its own history. Thirteen of the 16 runs forecast housing and insolvency referrals from the series itself, by trend, curve or flat level. Two current-model runs fitted a bounded logistic curve (2,067, 2,084 and 2,089) and one regressed the series on a 48-month real-wage gap (2,145 to 2,288). Trend fits in other runs reached 2,256 to 3,355, and one log-linear trend 3,284 to 6,063, against the golden 1,039, 764 and 729.
- Linking without separating cohorts. One run linked housing referrals to earlier consumer debt clients but applied one conversion hazard by months since first referral to every cohort. Because the older cohorts dominate, it still forecast 1,616, 1,762 and 1,825.
- Today's hours taken as normal. Every run put a consumer debt case at 4.7 to 5.5 hours against the no-queue 6.22. Runs saw closed means fall from 6.13 to about 5.0 and read it as fewer sessions, a mix change or a settled level, never as the waiting list rationing time. The best run's censored gamma on recent openings gave 5.14.
- Counter-evidence seen and set aside. Two current-model runs computed older, near-mature housing cohorts at 36.40 and 36.27 hours, close to the no-queue 37.57, but kept 31.36 and 29.55 as central and treated the older figure as a sensitivity.
- One step right is not enough. The best run found the cohort decay (1,090, 760 and 661 referrals) but kept 5.14 and 31.36 hours, billed 74,256, 79,941 and 78,382 hours and chose Band 4, which costs $1.79 million more than Band 5 on the golden forecast.

### Justification

The call turns on facts that each come from a different file. The housing and insolvency stream is falling because new consumer debt clients are not coming back at the old rate, and a term case takes the hours it takes with no queue behind it, not the rationed hours of recent years. Billed hours under the current agreement are a ceiling and not demand. With these in, the term bills 81,617, 89,836 and 91,020 hours and Band 5 is cheapest, holding from 4.97% below to 9.85% above that path. Pooled or closed-case hours move the call to Band 4, and housing and insolvency referrals extrapolated from their own history move it to Band 6.

---

## 4. Put the home feed back for the holidays: it adds about 19,100 completed orders against about 10,700 for first-order free delivery

URL: https://project-sulfur.learn.joinhandshake.com/examples/restore-home-feed-beats-holiday-free-delivery

Product Analytics · Counterfactual option sizing · Hard

Product Analytics. The current model averaged 0.20 across 4 runs (0.17, 0.35, 0.17, 0.11); 3 of the 4 chose free delivery, and the one that chose the feed overshot it at 26,132 orders.

### What makes this task strong

Where the weight sits. Sizing what a slower home screen really costs. The easy reading of the new feed is the launches it loses before the home screen renders, valued at the rendered-launch order rate. That puts the feed at about 9,000 to 10,000 orders and hands the call to free delivery at about 13,900. The feed only wins once two hidden costs are counted: users who hit an exit come back less, and new accounts are lost at their very first launch. A third step, last December's slowdown, makes the feed's extra exits about one and a half times today's at peak.

Two decisive steps, each hard to solve. (1) Carry-over from exits. Each recent exit before render cuts that install's later launches by about 13% (kappa about 0.14), fading with a time constant of about 18 days. This is about a third of the feed figure, about 6,450 orders. It has to be fitted as a Poisson model of launches on the install-by-day panel, with install and day effects and a decaying stock of each install's recent exits, then profiled for the effect size and the fade, and checked in both years. Once named it is still a panel model to build and project install by install to 10 January, and nothing in the pack says that exits change later behaviour. (2) First-launch loss for new accounts. On the new feed 38.6% of new accounts' first launches end before the home screen, against 19.5% on the old feed, and an account whose first launch exits is only 0.30 (offer on) to 0.36 (offer off) times as likely to order within 28 days. This adds about 3,000 new-account orders to the feed and cuts the offer from about 13,800 to about 10,700, because the 2025 free-delivery holdout ran on the old feed and so does not carry the new feed's first-launch loss. The solver has to see that the experiment's effect does not transport as it stands and turn both rates into a keep rate for each layout and each offer arm.

Why these count as independent. Each one moves a graded figure on its own. Without carry-over the feed falls to about 12,600 and its weekly cost now to about 1,450, outside the accepted 2,100 to 2,900. Without the first-launch loss the feed stays near 16,060 but the offer rises to about 13,800, outside the accepted 10,000 to 12,500. Without the December slowdown the feed falls to about 13,400. Any one missed still leaves the feed ahead; any two missed put free delivery ahead. The runs bear this out: the two that modelled the holiday slowdown but missed both other steps landed at 9,211 and 10,195 for the feed against 13,959 for the offer.

Where the runs lost points. No run had either total in band, and only one made the right call. Three runs worked the December slowdown into the feed in some form, so that step did not separate them. None counted the first-launch loss: all 4 transported the 2025 holdout as it stood and put the offer at 13,931 to 13,981, with the end of free delivery costing 2,211 to 2,221 a week against about 1,870. Only the 0.35 run counted return visits at all, and it borrowed the effect from last December's CDN outage, which put 14,489 of its 26,132 feed orders on return visits. The other three valued only the rescued launches and put the feed at 8,487 to 10,195, with its weekly cost at 964 to 1,316 against about 2,490. The card acquirer cost (about 380 a week) was the one figure two runs got in band.

What it is an example of. A product-analytics option comparison where the work is behavioural modelling. A friction change has a direct cost everyone measures and two delayed costs that have to be found and fitted, and one of them also decides whether an old experiment can be reused. Read it as a difficulty profile, not a template to copy.

Note. The first-launch step is shallower than carry-over once named: the two exit rates come from one flag in the telemetry, and the order ratio is a 28-day comparison. Its effect on the offer also rests on a modelling choice. Scaling the 2025 holdout by the new feed's keep rates (0.297 with the offer on against 0.364 with it off) is defensible because the holdout ran on the old layout, but a solver could argue the experiment transports as it is. That choice does not change the call (with the holdout unadjusted the feed still leads, about 16,060 against 13,800), but it does decide the graded offer total and the offer's weekly cost.

### Prompt

STAKEHOLDER ASK

We can do one of two things for the six weeks from Monday, November 30 through Sunday, January 10. We can put the app's home feed back to what it was before September 22, or bring back free delivery on the first order for anyone who signs up from November 30 on. Which one gets us more completed orders over those six weeks, and about how many does each add? I'd also like to know how many completed orders a week each of the three changes from late September and early October is costing us now, over the four weeks to November 15. That's the new home feed, the end of first-order free delivery, and the move to the new card acquirer.

Put it in a spreadsheet with the extra orders from each option week by week, and each change's weekly cost from the week it went in up to now.

Then write a short note with the call up top and what it rests on. All the data is attached.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- holiday_fix_workbook.xlsx
- holiday_fix_note.docx

### Input files

A grocery delivery app's data share: app launch telemetry in the new format for August to November 2026 and two launch-event exports in the old format covering 27 October 2025 to 11 January 2026 (with different field names, time zones and network codes), a device catalog, daily operating KPIs for 2024 to 2026 in two layouts, samples of accounts, orders and payment attempts drawn on different keys, the 2025 first-order free-delivery holdout results by account and week since sign-up, weekly marketing spend, rider shift coverage and weekly app store reviews (CSV and XLSX), plus the analytics handbook (PDF) and the platform change log (DOCX), which dates the feed switch, the offer closure, the acquirer move and last December's CDN incident in two cities.

- pinamili_data_share_2026-11-16/analytics_handbook_issue3.pdf
- pinamili_data_share_2026-11-16/platform_change_log_2026.docx
- pinamili_data_share_2026-11-16/app_launch_telemetry_2026_aug.csv
- pinamili_data_share_2026-11-16/app_launch_telemetry_2026_sep.csv
- pinamili_data_share_2026-11-16/app_launch_telemetry_2026_oct.csv
- pinamili_data_share_2026-11-16/app_launch_telemetry_2026_nov.csv
- pinamili_data_share_2026-11-16/launch_events_export_2025-10-27_2025-11-30.csv
- pinamili_data_share_2026-11-16/launch_events_export_2025-12-01_2026-01-11.csv
- pinamili_data_share_2026-11-16/device_catalog.csv
- pinamili_data_share_2026-11-16/daily_operating_kpis_2024_2026.xlsx
- pinamili_data_share_2026-11-16/accounts_sample.csv
- pinamili_data_share_2026-11-16/orders_sample_2026-03-02_2026-06-30.csv
- pinamili_data_share_2026-11-16/orders_sample_2026-07-01_2026-11-15.csv
- pinamili_data_share_2026-11-16/payment_attempts_sample_2026-08-03_2026-11-15.csv
- pinamili_data_share_2026-11-16/welcome_offer_holdout_2025.csv
- pinamili_data_share_2026-11-16/marketing_spend_weekly_2024_2026.xlsx
- pinamili_data_share_2026-11-16/rider_shift_coverage_2026.csv
- pinamili_data_share_2026-11-16/app_store_reviews_weekly.csv

### Final recommendation

Put the home feed back to the layout used before 22 September. Over 30 November to 10 January it adds about 19,100 extra completed orders (19,093), against about 10,700 (10,702) for bringing back first-order free delivery, about 1.8 times as many. Current weekly costs: new home feed about 2,490, end of free delivery about 1,870 (still rising), new card acquirer about 380.

### Step-by-step solution

1. Clean the telemetry and operating data: drop exactly resent launch rows, map the old export's network codes onto the new connection types, take each phone's performance class from the device catalog, put both exports on local time, read the KPI workbook's two layouts into one daily table, and join the orders, payments and accounts samples into account-level history.
2. Build the waiting curve: a Kaplan-Meier curve on warm launches, with an exit before render as the event and a render censored at its render time. Repeat for first launches.
3. Fit load-time distributions with exits as censored waits, by device class, connection and evening, for the old feed (3 August to 21 September) and the new feed (19 October to 15 November). Take each peak week's slowdown from the same cells in December 2025 against 27 October to 16 November 2025, leaving out Cebu City and Mandaue during the 5 to 13 December CDN fault.
4. Push both feeds through the waiting curve. The new feed's extra exits grow by about half at peak; carrying today's rise unchanged would give the feed about 13,400.
5. Fit carry-over on the install-by-day panel: a Poisson model of launches with install and day effects plus a decaying stock of each install's recent exits. Profiling gives kappa about 0.14 and a fade time constant of about 18 days, in both years.
6. Project every existing install day by day to 10 January, once with the old layout and once with the new. Existing users gain about 16,100 orders under the old layout.
7. Measure first-launch loss: 38.6% of first launches end before the home screen on the new feed against 19.5% on the old. The 28-day order chance after an exit is 0.30 times that after a render with the offer on, 0.36 with it off. Turn these into each layout's keep rate for new app accounts.
8. Build the 2025 holdout's completed orders by week since sign-up, by arm and channel. Set the 2026 level from KPI first orders per new account and forecast 30 November to 10 January sign-ups from last year's aligned weeks.
9. Size the options, counting only orders placed by 10 January. Feed: sign-ups times the holdout-arm kernel times the old-feed minus new-feed keep gap (about 3,000), plus step 6, gives 19,093 (2,130, 3,011, 3,735, 3,747, 3,446, 3,024 by week). Offer: the offer-arm kernel at the offer-on keep rate minus the holdout-arm kernel at the offer-off keep rate, both under the new feed, gives 10,702 (576 rising to 2,459).
10. Work out each change's weekly cost over the four weeks to 15 November. Feed: the panel model rerun with the old layout from 22 September plus lost new accounts, about 2,490. Offer: accounts created from 24 September times the offer kernel at today's keep rates, about 1,870. Card: unrecovered declines (no approved attempt by the same account within 30 minutes), 1.25% on the old acquirer against 2.45% on the new, scaled to all completed orders, about 380.
11. Make the call and check it: the feed band is about 16,000 to 21,000 and the offer band about 10,000 to 12,500 across defensible variants.

### Where the runs went wrong

- Only the rescued launches. Two runs (0.17 each) valued the feed as launches saved before render at the rendered-launch order rate, one assuming "no separate browsing effect" and one leaving out "speculative retention gains". Both modelled the holiday slowdown and still put the feed at 9,211 and 10,195, with its weekly cost now at 994 and 964, and chose free delivery at 13,959.
- Carry-over borrowed from an outage. The best run (0.35) took its return effect from last December's Cebu and Mandaue CDN fault, 1.98 fewer later launches per extra exit over four weeks. That put 14,489 of its 26,132 feed orders on return visits and its weekly feed cost at 3,369, both out of band. It noted that with no return effect the call reverses (11,642 against 13,931), so the right call rested on an overshoot.
- First-launch loss measured and shelved. One run (0.11) counted raw first-launch exits, 52 of 130 against 83 of 421, then set them aside as "sparse" and not a causal interaction. Like every run, it applied the 2025 holdout as it stood and put the offer at 13,981.
- Holiday slowdown left as a stress test. The same run's central model assumed no holiday change in the feed's extra exits. Its nonlinear duration version (9,645) was dropped, and the feed came in at 8,487, the lowest of the four.

### Justification

The feed's lead rests on three effects, each checked on its own. Without the December growth in exits the feed falls to about 13,400; without carry-over, to about 12,600; without the first-launch loss it stays near 16,060 but the offer rises to about 13,800. Any one missed still leaves the feed ahead, and any two missed put free delivery ahead. Reading the offer as six times today's weekly cost overstates it, because the offer works only for accounts opened from 30 November and its orders build over the weeks, starting at 576. The card change is a separate, smaller cost, about 380 a week, from declines no retry recovers.

---

## 5. Back the Bus Service Recovery Fund: restoring 2014 service wins back about 45% of lost riders on a rider-weighted elasticity of 0.55

URL: https://project-sulfur.learn.joinhandshake.com/examples/back-bus-service-recovery-fund

Economics and Quantitative Social Science · Causal identification · Hard

Economics & Econometrics. Frontier-model runs averaged 0.55 across 8 runs (0.34 to 0.90); 2 of the 8 concluded that the fund clears the bar.

### What makes this task strong

Where the weight sits. Modeling, then carrying the model to the decision's unit. Identifying the service effect is necessary, but the call turns on what comes after it: the lag, heterogeneity by system size, rider weighting, and a decline bridge that needs its own modeling choice.

Chain of hard results, each checkable. (1) Service is endogenous, so it is identified from the FY2016-17 general-fund cuts to state operating aid in 11 states. (2) The response builds over about 30 months, so same-month estimates understate it. (3) Elasticities by system size: about 0.85 at the 50 largest systems (47% of 2014 trips), 0.38 at the next 120 and 0.15 at the remaining 250. (4) Rider weighting: about 0.55 against an unweighted 0.30, applied to each agency's gap to 2014 service, gives about 340 million of the 750 million lost trips, about 45%. (5) Ride-hailing by event time: the effect builds to about -15% after five years, where a static two-way fixed-effects coefficient is near zero. (6) A bridge of the -19.3 points: ride-hailing -9.9, service -8.7, fares -2.0, gas -2.0, jobs +1.9, other +1.4. (7) The flip point: the call reverses below about 0.42.

Where the runs lost points. 6 of the 8 runs failed the fund (mean 0.55, 0.34 to 0.90). Aggregation is the largest single loss: two runs reached the size-band picture (one at a rider-weighted 0.49, one with the large systems recovering 36.5% on their own) and then wrote the memo on the pooled figure. Other points went elsewhere: one run used a same-month elasticity of 0.29 and a straight-line ride-hailing term that left service at 3.7 points, and another built a sensitivity grid around one pooled number that never reached the 0.42 flip point. The lag, the event-time estimate and the bridge carry credit of their own.

What it is an example of. A modeling-heavy panel task (420 agencies by 96 months) with an attribution bridge on top. Read it as a difficulty profile, not a template to copy: the lesson is carrying estimated heterogeneity through to the unit the decision counts.

### Prompt

STAKEHOLDER ASK

Bus ridership at the agencies we fund fell about 19% between 2014 and 2019, and the Secretary wants a three-year fund that pays agencies to restore their service to 2014 levels. Her bar is that by the time it ends, the restored service has won back at least a third of the riders lost since 2014. Tell me whether it clears. The data's in the shared folder.

I need a two-page decision memo, PDF, that leads with the call and the share of lost riders that restoring 2014 service would win back. Give the elasticity of ridership with respect to service that you relied on, decompose the 2014-2019 decline into its drivers with the points each one explains, and close with what would have to be true for the call to go the other way.

Also a chart, PNG, that walks ridership from 2014 to 2019 by driver, with the main one highlighted and its points in the title.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- Bus_Service_Recovery_Fund_Decision_Memo.pdf
- bus_ridership_bridge_2014_2019.png

### Input files

A transit funding office's agency panel: monthly bus ridership and monthly service for 420 agencies over 96 months, an agency table, fare changes, monthly gasoline prices, annual metro economy and operating funding tables, and ride-hailing launch months by metro (all CSV), plus the state transit assistance report for FY2015 to FY2018 and a 2016 transit association brief (PDF) and the draft fund paper (DOCX).

- bus_ridership_monthly.csv
- bus_service_monthly.csv
- agencies.csv
- fare_changes.csv
- gasoline_prices_monthly.csv
- metro_economy_annual.csv
- operating_funding_annual.csv
- ride_hailing_launch.csv
- State_Transit_Assistance_FY2015-FY2018.pdf
- Transit_Association_Brief_2016.pdf
- Bus_Service_Recovery_Fund_Draft.docx

### Final recommendation

Back the fund: restoring each agency's bus service to its 2014 level wins back about 45% of the riders lost since 2014, roughly 340 million of the 750 million annual trips, clearing the one-third bar. The estimate relies on a rider-weighted long-run service elasticity of about 0.55. Ride-hailing, not service cuts, is the largest driver of the decline (-9.9 of -19.3 points).

### Step-by-step solution

1. Join monthly ridership and service with agencies, fare changes, fiscal-year funding, metro employment, gasoline prices and ride-hailing launch months: a 420-agency by 96-month panel.
2. Measure the decline: annual trips fell from 3,890m in 2014 to 3,140m in 2019 (-19.3%); revenue miles fell at 329 agencies.
3. Treat service as endogenous and use state operating assistance as the instrument, because the FY2016-17 cuts in 11 states were general-fund reductions. Local dedicated tax revenue moves with the local economy and is not used.
4. Instrument service with state aid, with agency and month effects and controls for fares, gas, employment and time since ride-hailing launch. The response builds over about 30 months and is much larger at large systems: about 0.85, 0.38 and 0.15 by size band, about 0.55 weighted by 2014 ridership, about 0.30 unweighted.
5. Apply the size-specific long-run elasticities to each agency's gap to 2014 service: about 340m trips, 45% of the 750m lost, which clears the bar.
6. Estimate the ride-hailing effect by event time relative to each metro's launch against not-yet and never-launched metros: it builds to about -15% after five years, while a static two-way fixed-effects coefficient is near zero.
7. Decompose the decline: ride-hailing -9.9, service -8.7, fares -2.0, gas -2.0, jobs +1.9, other +1.4 points.
8. State the flip condition: the call reverses if the rider-weighted response is below about 0.42.

### Where the runs went wrong

- Unfinished chain. One run kept the plain service and ridership correlation out of the estimate, then took the simplest version of every later step: a same-month elasticity of 0.29, pooled across agencies, and a straight-line ride-hailing term that left service at 3.7 points. Dropping the 21 largest agencies cut its elasticity from 0.295 to 0.257, which is what larger response at big systems looks like; it filed that as robustness and called 19% won back.
- Dismissed own evidence. The run that came closest computed the instrumented, rider-weighted elasticity at 0.49, already above the 0.42 flip point, and correctly diagnosed that the gap from 0.28 came from heterogeneity across systems, not bias. It then wrote the memo on the unweighted figure, about 0.3, and reported 24%: do not establish the fund.
- Dismissed own evidence. Another run let the response build (0.31 rising to 0.38) and estimated by system size, then anchored on the pooled 0.38 and landed at 32%, one point under the bar. Its own numbers said otherwise: the large systems held 593 million of the 750 million lost trips and recovered 36.5% on their own, its interval for the share ran to 37.5%, and its breakeven of 0.44 sat inside its own elasticity interval.
- Self-confirming check. A run with a pooled elasticity of 0.33 (24% won back, close to the reference's wrong answer of 22%) built a sensitivity grid that moved only that single pooled number, so it never reached the 0.42 where the call flips.

### Justification

The fund is judged on riders, so the relevant elasticity is the exogenously identified, long-run response weighted by where riders are, and that response is strong at the large networks that carried nearly half of 2014 trips. On that basis restored service recovers about 45% of lost riders. Service cuts are the second-largest cause of the decline, but they are the one the fund can reverse, and the call changes only if the rider-weighted response is about a quarter smaller than estimated.

---

## 6. Commit to Tier 3 for the hepatitis C screening grant: the three new EDs should treat about 21 patients within 90 days, not the 50 or more Central's pilot suggests

URL: https://project-sulfur.learn.joinhandshake.com/examples/hepatitis-c-screening-grant-tier-three

Biomedical and Health Sciences · Program expansion forecast · Hard

Biomedical & Clinical Research. The current model averaged 0.24 across 4 runs (0.27, 0.22, 0.26, 0.19); all 4 committed to Tier 1, at 52.8 to 94.2 expected patients.

### What makes this task strong

Where the weight sits. Transfer. Central's pilot is the only hepatitis C evidence, and carried straight over to the new EDs it points to Tier 1. Each way the new sites differ from Central has to be measured from a different part of the pack, and the count only reaches Tier 3 when all of them are in.

Decisive steps, each hard to solve. (1) Staff uptake, compared within home area. The only evidence on how staff at the new EDs use an opt-out advisory is the HIV program, and its raw ratios (0.79 Eastgate, 0.81 Millbrook, 1.09 Carver Lake of Central) look close to Central. They mix the sites with their patients: Central-area residents accept HIV testing at 0.20 against 0.56 to 0.61 for other residents, and they receive about 80% of Central's offers. Compared within home area, acuity, housing and season, the new EDs order at 0.40, 0.35 and 0.45 of Central's rate. The step stays hard once named. The monthly HIV file cannot show the confound, so the solver has to rebuild offers and orders from the encounter-level advisory actions and the legacy triage question, join every patient to a service area through the ZIP file, and then check that hepatitis C acceptance at Central is flat by home area (0.51 to 0.53) before carrying only the site factor over. A resulted test per eligible visit then becomes 0.16 to 0.22 at the new sites against 0.45 at Central. (2) A shrinking never-tested pool. Central has already screened its frequent visitors: its first-screen yield runs from about 0.5% at one ED visit to over 20% at 21 or more, and its overall rate fell from 4.0% in 2025 to 2.4% in 2026. The never-tested patients left at the new sites visit rarely and mostly live outside the Central area, so yield is about 0.66% per test against Central's 3.3%. Naming the effect does not produce the number. It takes a patient-level projection of about 83,100 never-tested adults, with each patient's visit rate carried forward, Central still screening, outside testing of about 4% a year, about 8,500 first-time patients a year, and a yield model by home area and visit count. The result is about 11,000 tests and 73 new diagnoses.

Why these count as independent. The card's flip test: lower uptake on its own with Central's treatment rate gives about 45, and with uptake and result timing both corrected but no home area in the yield the count is about 31. Both are Tier 2. Each correction moves the tier on its own, and neither follows from the other: uptake comes from the HIV program and home ZIPs, yield from Central's first screens and each patient's visit history.

Where the runs lost points. All 4 runs committed to Tier 1 (52.8, 94.2, 75.2 and 65.96 expected patients) and none compared uptake within home area. Two carried the HIV ratio straight over (one at 0.802, 0.812 and 1.095), one stage by stage, and one adjusted it for acuity, age, sex, substance use and housing but not home area. The two runs that report a resulted-test chance per eligible visit put the new sites at 32% to 44%, against the golden's 16% to 22%, so all four projected 16,526 to 18,777 tests against 11,009. All four depleted the pool, but every run's yield sits above the golden's 0.5% to 1.0% range: 1.01%, 1.05%, 1.29% and 1.65% per test against 0.66%. The run with the highest yield fitted it on 2026 Central screens with no visit frequency or home area and reached 297.1 new diagnoses. Result timing was the step the runs did get: three of the four kept the treated share of new diagnoses between 20% and 36%.

What it is an example of. A program-expansion forecast where a pilot looks like the answer and each difference between the pilot site and the new sites has to be estimated, not assumed away. The hardest of them hides behind a reassuring raw comparison. Read it as a difficulty profile, not a template to copy.

Note. There is a third correction, result timing: courier turnaround of about 17 and 30 hours against 5.7 hours at Central leaves only 11%, 4.5% and 3% of new diagnoses with a result before they leave, and treatment within 90 days is 88% before leaving against 26% after. It moves the count on its own (Central's uptake with the timing correction still gives about 43), but it is signposted: the data dictionary says off-campus specimens "arrive by courier" and the rule file has a specimen_transport key. Read it as a shallower third step. The yield step also has two caveats. The two closest runs built the right structure (home area, prior ED visits and depletion) and still landed at 1.01% and 1.05%. And no criterion grades yield on its own, only the new-diagnosis total, so a run with the right yield can still fail that criterion on test counts inflated by the uptake miss.

### Prompt

STAKEHOLDER ASK

Our opt-out hepatitis C screening advisory has been running in the Central ED since April 1, 2025, and will keep running there. On January 1, 2027 the same advisory goes live in our other three EDs, Eastgate, Millbrook and Carver Lake, with the same reflex RNA testing at the core lab and the same navigator team.

The state's HCV elimination grant funds only the three new sites. It pays by tier on a single number: patients newly diagnosed through ED screening at those three EDs during 2027 and 2028 who start treatment within 90 days of diagnosis. Tier 1 is 50 or more, Tier 2 is 30 to 49, Tier 3 is 10 to 29, and Tier 4 is fewer than 10. If we commit to a tier and come in under it we repay the difference, so we want to commit to the tier our expected count falls in.

Which tier should we commit to? The grant committee needs a short memo with the tier, the expected count, and how likely we are to come in under that tier and have to pay money back. Finance also wants a CSV they can load, with one row per new site per quarter for 2027-2028 showing antibody tests resulted, new diagnoses, and patients treated within 90 days.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- hcv_grant_tier_memo.md
- hcv_new_site_projection_2027_2028.csv

### Input files

A health system's extract for its four emergency departments, one of them on a legacy community EHR until conversion: ED encounters from the enterprise and legacy systems, both patient rosters and the MPI crosswalk that links them, substance use diagnoses, hepatitis C history items, all HCV antibody results from the core and community labs since 2015, reflex RNA results as HL7 messages with collection, receipt and report times, the triage advisory actions for the HIV and hepatitis C advisories, the hepatitis C navigator case list, Central's monthly program dashboard, the HIV opt-out program's monthly figures by facility, ED operations metrics, service area by ZIP, state case reports by county and drug pricing (CSV), plus the advisory's rule build (JSON) and a data dictionary (.md).

- ED_Encounters_LHN_2022-01_to_2026-09.csv
- CommunityED_Visits_MLB_CVL_2022-2026.csv
- Patients_LHN_Enterprise.csv
- Patients_Community_Legacy.csv
- MPI_Community_to_Enterprise_Crosswalk.csv
- ProblemList_SubstanceUse_Dx.csv
- HCV_History_Flags.csv
- LIS_HCV_Antibody_2015-2026.csv
- HCV_RNA_Reflex_Results_2021-2026.hl7
- ED_Screening_BPA_Actions_2023-2026.csv
- HCV_Navigator_Cases.csv
- HCV_Program_Dashboard_Central_Monthly.csv
- ED_HIV_OptOut_Screening_Monthly_2023-2026.csv
- ED_Operations_Monthly_2024-2026.csv
- LHN_Service_Area_ZIPs.csv
- State_HCV_Case_Reports_by_County_2019-2025.csv
- DAA_Regimen_Pricing_FY2026.csv
- HCV_ED_Screening_Rule.json
- Data_Dictionary.md

### Final recommendation

Commit to Tier 3 (10 to 29). The expected number of patients diagnosed through ED screening at the three new EDs in 2027-2028 who start treatment within 90 days is about 21 (90% range 16 to 28), with about a 1% chance of falling under 10.

### Step-by-step solution

1. Merge the two ED systems into one patient list through the MPI crosswalk, so patients with two legacy MRNs collapse to one person: 144,022 distinct patients with an ED visit from January 2022 to September 2026.
2. Apply the advisory's eligibility rule at each visit: 18 or over at arrival, triage completed, no resulted HCV antibody in either lab (cancelled "Specimen not received" orders do not count) and no hepatitis C history item. This leaves about 83,100 never-tested adults.
3. Rebuild Central's pilot funnel from April 2025 to September 2026, leaving out the outage week of 2025-11-03 to 11-09. The advisory displayed at 28,442 of 30,747 eligible visits (92.5%). Orders followed 59% of displays for ESI 3-5 (49% if unstably housed) and 30% for ESI 1-2, 13,910 of 14,904 orders were collected, and first screens found 463 new diagnoses (3.3%).
4. Estimate staff uptake at each new ED from the HIV advisory, comparing orders per offer with Central within home area, acuity, housing and season rather than using the raw 0.79, 0.81 and 1.09. This gives 0.40 (Eastgate), 0.35 (Millbrook) and 0.45 (Carver Lake). Carry over the site factor only, since hepatitis C acceptance at Central is flat by home area. A resulted test per eligible visit becomes 0.16 to 0.22 against 0.45 at Central.
5. Measure result timing from the RNA messages and the ED departure and discharge times. Central reports in a median 5.7 hours and 60% of its new diagnoses had the result before leaving. Courier specimens take about 17 hours (Eastgate) and 30 hours (Millbrook, Carver Lake), so only 11%, 4.5% and 3% of new diagnoses get a result before leaving.
6. Measure treatment within 90 days from the navigator cases, split by result timing and substance use diagnosis. Of the 424 cases with full follow-up, 219 (52%) were treated: 88% before leaving (58% with a substance use diagnosis) against 26% (18%) after.
7. Model yield at first screen from Central's 13,910 first screens by home area, substance use, housing, birth cohort and total ED visits. It rises from about 0.5% at one visit to over 20% at 21 or more, and Central's overall rate fell from 4.0% in 2025 to 2.4% in 2026 as frequent visitors were screened first.
8. Project the never-tested pool through 2027-2028, carrying each patient's visit rate forward with Central still screening, outside testing of about 4% a year and about 8,500 first-time patients a year. Applying the step 4 uptake and step 7 yield gives 11,009 antibody tests and 72.9 new diagnoses at the new sites (0.66% per test), falling every quarter at every site.
9. Convert new diagnoses to treated patients with steps 5 and 6, counting each patient in the quarter of diagnosis: 20.9 treated (28.7% of new diagnoses), 12.3 in 2027 and 8.6 in 2028. By site: Eastgate 4,902 tests, 33.9 new diagnoses, 10.5 treated; Millbrook 3,983, 22.5, 6.1; Carver Lake 2,124, 16.5, 4.3.
10. Resample Central's first screens and the navigator cases 140 times for a 90% range of 16 to 28, then add chance variation in the count itself: about a 1% chance of fewer than 10.
11. Commit to Tier 3, since 20.9 falls in 10 to 29, and build the memo and the 24-row CSV whose treated column sums to 20.9.

### Where the runs went wrong

- A reassuring raw ratio. Every run took the HIV program's site comparison at face value. One used orders per offer of 0.802, 0.812 and 1.095 of Central, and two put the chance of a resulted test per eligible visit at 32% to 44% at the new sites, close to Central's 45%. The golden's within-area comparison gives 16% to 22%. Projected tests ran 16,526 to 18,777 against 11,009.
- Adjusting for the wrong things. One run adjusted the HIV ratios for acuity, age, sex, substance use and housing, which covers part of the golden's adjustment but not home area, and still reported 94.2 patients. Without home area the adjustment cannot remove the confound.
- Pilot yield carried forward. The same run fitted yield on 2026 Central screens with age, sex, substance use, housing and payer, but no visit frequency or home area. It got 297.1 new diagnoses from 18,060 tests (1.65%) and called the tier safe at a 0.15% chance of falling under 50.
- Right structure, yield still high. The two runs that modeled home area and prior ED visits with a depleting pool landed at 1.05% (173.0 new diagnoses, 52.8 treated) and 1.01% (168.2, 65.96), against the golden's 0.66%. Both still committed to Tier 1.
- Stress tests around the wrong anchor. The runs tested their uptake rather than replacing it. One reported 84.9 with equal site uptake and 72.2 keeping the full historical HIV cascade, another 45.2 with screening intensity 20% lower. No scenario got near a within-area ratio, so the stress cases stayed in Tier 1 or Tier 2.

### Justification

Each difference between Central and the new sites is forced by the data. The HIV program's raw site ratios mix the sites with their patients: Central's own residents decline HIV testing far more often and make up most of Central's offers, while hepatitis C acceptance at Central has no such home-area gap, so only the within-area site difference (0.35 to 0.45) carries over. The rule file and lab messages show new-site specimens go by courier to a lab that runs three times a day, so nearly all patients have left before the result, and treatment within 90 days drops from 88% to about a quarter once the patient has gone. Central has already screened its frequent visitors, so the never-tested patients left at the new sites yield well under 1% per test. Every reasonable variant (uptake by home area only, non-Central residents only, one factor for all sites, linkage without the substance use split) keeps the expected count between about 19 and 23, all in Tier 3. Dropping any one correction pushes it to about 31 or more, Tier 2, and dropping all of them gives Tier 1.

---

## 7. Commit to Ceiling C, 14 per cent: once the hospital effect and the go-live ramp are in, the fourth quarter of 2027 peaks at about 13.0 per cent

URL: https://project-sulfur.learn.joinhandshake.com/examples/dictation-quality-ceiling-hospital-effect-go-live-ramp

Other · Contract ceiling forecast for an unobserved workforce · Hard

General Statistics & Data Science. The current model averaged 0.43 across 4 runs (0.54, 0.38, 0.38, 0.42); one run committed to Ceiling D (16 per cent) and three to Ceiling B (12 per cent).

### What makes this task strong

Where the weight sits. Forecasting a quality share for a workforce that has never been observed. The ceiling turns on the fourth quarter of 2027, when both university hospitals are in the service. Two separate estimates decide that quarter: how much worse a clinician does at each university hospital, and how fast the newly compelled clinicians actually start dictating. Get both right and the fourth quarter lands at about 13.0 per cent, about 1 point under Ceiling C.

Decisive steps, each hard to solve. (1) Hospital effect from movers. The clinicians dictating at the two university hospitals today carry only about 4.1 and 4.4 per cent heavy correction, but they chose to dictate, so their low share says nothing about the place. The place effect has to come from the same clinician seen at two hospitals: link staff numbers through previous_staff_no (248 moves) and fit the log word error rate with a clinician fixed effect, the release and the hospital. That gives about +5.0 per cent at Shannonside University and +8.6 per cent at Ballykeel against the six smaller hospitals, identified from only 36 and 64 clinicians. It stays hard once named, because the obvious site comparison uses the volunteers and points the wrong way. With the effect, the starters' heavy share is about 18.2 and 21.7 per cent, and the university hospitals' fourth-quarter shares are 14.9 and 12.9 per cent. (2) Go-live volume ramp. A compulsory date does not switch a whole hospital on at once. At the six earlier go-lives, the compelled clinicians dictated about 15, 36 and 64 per cent of a settled month in the first three months, measured per clinician in post as departments switched over. So Ballykeel's October go-live adds about 43,000 fourth-quarter dictations, for about 88,000 in total, not a full-volume quarter. It stays hard once named: the natural measure, each new user's own first months against their own settled volume, gives a fast ramp of about 50 and 80 per cent, and 2,839 duplicate rows in March and April 2025 inflate the earlier hospitals' ramp if left in.

Why these count as independent. The hospital effect comes from the audit file and the ramp from the volume file, and neither estimate feeds the other. Each moves the call on its own. Without the hospital effect the fourth quarter is about 11.4 per cent and the answer becomes Ceiling B. With the go-lives at full volume it is about 14.6 per cent and the answer becomes Ceiling D. The two errors push in opposite directions, so a run that misses both can land close to the right number for the wrong reasons, and still on the wrong ceiling.

Where the runs lost points. No run recommended Ceiling C, gave a fourth-quarter share in range, or put Ballykeel's fourth quarter near 88,000 dictations. The best run (0.54) found the hospital effect: it measured 119 paired transfers (a mean log change of 0.070) and put Shannonside University at 14.67 per cent, and its own sensitivity without the transfer offsets dropped the fourth quarter to 12.1 per cent. But it used a 0.5, 0.8, 1.0 onboarding ramp, gave Ballykeel 134,337 fourth-quarter dictations and a 16.82 per cent share, reached 14.36 per cent for the group and chose Ceiling D. The other three (0.38, 0.38, 0.42) carried the smaller hospitals' grade and specialty levels across with no hospital effect (university fourth-quarter shares of 11.4 to 12.3 per cent) and also used a fitted ramp of about 50 and 80 per cent (Ballykeel at 132,402 to 133,768 dictations). They landed at 11.55 to 11.84 per cent and chose Ceiling B. One of them noted that full throughput from day one would take the fourth quarter to 12.10 per cent and move the ceiling to 14.

What it is an example of. A contract-sizing forecast where the hard work is transporting quality and volume to a population that has never been measured: a within-person effect to separate place from selection, and a rollout curve measured on the right denominator. Read it as a difficulty profile, not a template to copy.

Note. The starter population is not a third step. Draft Schedule 4.5 says to plan the starters as the whole staff in post less those already dictating, not scaled up from the volunteers, and all four runs did that. The ramp also carries a determinism caveat. The files do not pin how to measure it: the reference takes the compelled clinicians' dictations per clinician in post against their own months six to eleven, while one run read Schedule 2 as every clinician dictating from the compulsory date and chose not to import the historical rollout delays. The fourth quarter sits about 1 point under 14 per cent (an independent rebuild gives 12.8 to 12.9), so the call is not fragile to small changes in the ramp, but a reviewer should confirm the ramp measure is the one the data forces.

### Prompt

STAKEHOLDER ASK

What is the lowest heavy-correction ceiling Larkmoor Speech can commit to under Shannonside Hospital Group's draft 2027 schedule without the share of audited dictations with a word error rate above 15% exceeding that ceiling in any quarter of 2027?

Open a short memo with that ceiling. For each lower ceiling in the schedule, state the first quarter that would exceed it. Include a chart of each quarter's expected share against those ceilings.

Provide a workbook with each quarter's lowest ceiling and each university hospital's expected fourth-quarter share. Also show how many dictations Ballykeel University Hospital will produce in that quarter; the word error rate that nine in ten fourth-quarter dictations stay below; and how much of the change in the group's audited share between Q2 2023 and Q4 2026 came from recognition releases versus everything else.

The files are in the ZIP.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- quality_schedule_2027_ceiling.pdf
- heavy_correction_2027.xlsx

### Input files

A medical dictation vendor's records for an eight-hospital group: the audited dictations from 2023 to 2026 with first-pass and adjudicated scores, error counts and release strings, monthly dictation volumes by clinician from 2022 to 2026, and support tickets (CSV); the clinician register with previous staff numbers, the published quarterly quality reports, the 2027 rollout plan for the two university hospitals, a headset inventory and EHR integration uptime (XLSX); the audit procedure, the release notes, the service notice that freezes the release for 2027 and the deployment schedule with each hospital's compulsory date (PDF); and the draft 2027 quality schedule with the four ceilings and fees (DOCX).

- dictation_audits_2023_2026.csv
- dictation_volumes_2022_2026.csv
- support_tickets_2024_2026.csv
- clinician_register_2026.xlsx
- quality_reports_2023_2026.xlsx
- shannonside_dictation_rollout_2027.xlsx
- headset_inventory_2026.xlsx
- ehr_integration_uptime_2026.xlsx
- QA-07_recognition_quality_audit.pdf
- recognition_releases_2023_2026.pdf
- service_notice_SN-2026-14.pdf
- services_agreement_schedule2_deployment.pdf
- draft_schedule4_quality_2027.docx

### Final recommendation

Commit to Ceiling C, 14 per cent. The expected 2027 shares are about 9.6, 11.2, 11.6 and 13.0 per cent for the first to fourth quarters, so even the fourth quarter stays about 1 point under 14. A 10 per cent ceiling is first exceeded in the second quarter and a 12 per cent ceiling in the fourth.

### Step-by-step solution

1. Clean the audits: let the 3,646 adjudicated rows replace their first-pass rows by audit_id, drop the 474 unscorable rows, recompute the word error rate from the error counts (the wer column switches to percentages part way through) and read the three release string formats as one release each. The cleaned shares tie to the published reports in all 16 quarters: 10.1 per cent (393 of 3,907) in Q2 2023 and 7.8 per cent (378 of 4,836) in Q4 2026.
2. Remove the 2,839 exact duplicate rows of March and April 2025 from the volume file.
3. Link clinicians across staff numbers through previous_staff_no (248 moves). Count those in post on 31 December 2026 (818 at Shannonside University, 1,250 at Ballykeel), those dictating from October to December 2026 (187 and 332), and the starters (631 and 918).
4. Fit the log word error rate on a clinician fixed effect, the release and the hospital. Release 6.0 against 4.0 is about -10.6 per cent. The hospital effects, identified from the 36 and 64 clinicians seen at a university hospital and elsewhere, are about +5.0 per cent at Shannonside University and +8.6 per cent at Ballykeel.
5. Split the Q2 2023 to Q4 2026 change of -2.2 points: the release effect on the 2023 mix (-3.5) and the 2026 mix (-4.7), averaged, gives -4.1 points for releases and +1.8 points for everything else.
6. At the six smaller hospitals, classify clinicians against their compulsory dates. Their release 6.0 heavy shares are 5.7 per cent (chose), 27.7 per cent (compelled) and 10.0 per cent (hired after), so neither the volunteers nor the compelled hold-outs are a guide to the starters.
7. Estimate the starters' share: the whole staff at the smaller hospitals' release 6.0 levels by grade and specialty, plus the hospital effect, weighted by settled volume (14.9 and 16.9 per cent), less the current dictators (4.1 and 4.4 per cent). Starters: 18.2 per cent at Shannonside University and 21.7 at Ballykeel.
8. Build the go-live ramp from the six earlier go-lives: the compelled clinicians' monthly dictations per clinician in post, over a calendar index, against their own months six to eleven. That gives 15, 36, 64, 78, 93 and 96 per cent in months one to six.
9. Project each 2027 month on release 6.0, staff held at 31 December 2026, with starters joining on the ramp from 1 February (Shannonside University) and 1 October (Ballykeel). Quarterly group shares are 9.6, 11.2, 11.6 and 13.0 per cent. The university hospitals' Q4 shares are 14.9 and 12.9 per cent, and Ballykeel's Q4 volume is about 88,000 dictations (about 43,000 from starters).
10. Mix the groups' error distributions by Q4 volume: nine in ten Q4 dictations stay below about 16.1 per cent.
11. Against the 10, 12, 14 and 16 per cent ceilings, each quarter's lowest ceiling is 10, 12, 12 and 14. The first quarter above 10 per cent is Q2 and the first above 12 per cent is Q4. No quarter exceeds 14, so commit to Ceiling C.

### Where the runs went wrong

- Selection read as place. Three runs (0.38, 0.38, 0.42) carried the smaller hospitals' grade and specialty levels to the university hospitals with no place effect, giving them fourth-quarter shares of 11.4 to 12.3 per cent against 14.9 and 12.9. The group's fourth quarter came out at 11.55 to 11.84 per cent and all three chose Ceiling B.
- Per-user ramp instead of per-clinician ramp. All four runs ramped new users at about 50 and 80 per cent of a settled month in their first two months, as if every compelled clinician started on the compulsory date. One said outright that historical rollout delays were not imported. Ballykeel's fourth quarter came out at 132,402 to 134,337 dictations against about 88,000.
- One step right, the other wrong. The best run (0.54) found the hospital effect from 119 paired transfers and got Shannonside University right at 14.67 per cent, then put Ballykeel at 16.82 per cent on full-speed volume. Its fourth quarter reached 14.36 per cent and it chose Ceiling D.
- Own sensitivity, not followed. One Ceiling B run showed that full throughput from day one would take the fourth quarter to 12.10 per cent and the ceiling to 14, with only 0.16 points of headroom in its base case. It flagged the ramp as material but kept no place effect at the university hospitals, the step that would have moved its answer up.

### Justification

The fourth quarter, with both university hospitals in the service, reaches about 13.0 per cent, so 14 per cent is the lowest ceiling that holds. Each shortcut moves the answer to a different ceiling. Reading the starters at the volunteers' levels, or carrying 2026's 9.0 per cent forward, points to 10. Ignoring the hospital effect puts the fourth quarter at about 11.4 per cent and points to 12. Putting the starters at the compelled clinicians' 27.7 per cent, or starting the go-lives at full volume (14.6 per cent in Q4), pushes the fourth quarter above 14. The compelled clinicians were the few who held out where most had already chosen, so their rate overstates the starters, while the volunteers' rate understates them. With no recognition release in 2027, nothing offsets the new starters.

---

## 8. Add seven of the fifteen districts to the 2027 TBE risk list: a regional season forecast and recall-corrected vaccination shares put their risks at 9.0 to 5.9 per 100,000

URL: https://project-sulfur.learn.joinhandshake.com/examples/tbe-risk-list-regional-season-recall-correction

Biomedical and Health Sciences · Disease surveillance risk forecasting · Hard

Epidemiology & Public Health. The current model averaged 0.50 across 4 runs (0.60, 0.60, 0.40, 0.40), and the other strong configurations averaged 0.48 to 0.51; two runs added nine districts and two added eleven, and no run in any configuration named the seven.

### What makes this task strong

Where the weight sits. Building each layer of a risk from the right source. The list is each district's 2022 to 2026 rate among never-vaccinated residents, completed for missed cases, times its region's 2027 season level. Two of those layers look finished in the files and are not: the season has to be forecast region by region, and the survey's vaccination answers have to be corrected for recall. Get either wrong and the list changes.

Decisive steps, each hard to solve. (1) Regional season level. Each planning region's cases follow the previous autumn's larvae per square metre on its own tick drags. The South's autumn 2026 count is the highest on record and the North's is ordinary, so 2027 is 2.02 times the 2022 to 2026 average in the South and 1.05 in the North. Nothing in the files says the regions move apart. Once told, the solver still has to put the drags on one scale (transects went from 100 to 150 m2 in 2017, one site moved in 2019), assign sites to regions from the district reference, fit next-season cases on previous-autumn larvae for each region, and show that this forecasts better. In a backtest of 2017 to 2026 the regional fit misses by about 18% to 19%, against 25% to 26% for one statewide count and 34% to 41% for a five-year average. A pooled fit looks fine on its own, and one run concluded that both regions "respond identically". (2) Recall correction of the survey. The survey's final vaccination variable uses the card where it was seen and the answer as given otherwise, and only 31% of respondents showed a card. Among card-checked people with no dose on the card, 21% of adults and 6% of children had said they were vaccinated, while about 96% of vaccinated people said yes. Those rates correct the no-card answers by district and age group, which gives never-vaccinated shares from 41% (Lichteneck) to 89% (Tiefenfeld), with Fichtgau and Kranzdorf at about 80%. It stays hard once named: the obvious rate, the share of recalled yeses that the card overturned, depends on how common vaccination is locally and leaves Fichtgau at about 68% to 70% instead of about 81%.

Why these count as independent. Each one moves the list on its own. With everything else right, a five-year average season keeps only Fichtgau, and one statewide level of 1.65 wrongly adds Lauterfeld, Haselbronn and Hainbrück; Dürrenfeld drops below 5 once the South level falls under 1.53. A shortfall of about 10% or more in the survey shares adds Sennbühl, and one run's own check found that dropping the recall correction raised every district by 13% to 18% and added a district. The runs got the two steps in different combinations: three runs had the regional season with uncorrected shares, two had corrected shares with a single or average season, and only one had both.

Where the runs lost points. No run of the current model corrected the survey: all four used the final variable as given, with Fichtgau at 68.5% to 68.8%, Kranzdorf at 69.8% to 70.1% and Haselbronn at 67.6% to 67.9% against about 80%. The two 0.60 runs built separate regional seasons (South 1.786 and 2.130, North 1.053 and 1.039) and got the completeness shares right, but their low shares lifted Lauterfeld and Haselbronn over the line, giving nine districts. The two 0.40 runs also used one statewide season (1.638 and 1.66) and added eleven districts, with Sennbühl left off at 3.6 and 3.7.

What it is an example of. A surveillance-to-decision task where two layers of a multiplied risk each need their own piece of reasoning from a different file: a forecast that must be split where the data diverge, and a measurement correction whose obvious estimator is biased. Read it as a difficulty profile, not a template to copy.

Note. A third step, completing case counts with capture-recapture, needs the physician forms that health offices chase (17 or more days after the first lab report, 202 forms for 196 people) left out of the overlap. It is signposted by the case-definition note, which says offices ask for the form after two weeks, and 11 of the 12 strong runs did it (about 71% outpatient). A plain overlap gives about 94%, which lowers every risk but keeps the seven on the list. Two determinism caveats: the recall correction assumes the error rates measured on card-checked people transfer to those without a card (one run kept the correction out of its central estimate because card availability is selective), and one run with all three layers inside the graded bands still put Lauterfeld at 5.1 and Haselbronn at 5.4 through a season-weighted base rate, so the northern edge of the list is sensitive to how the base rate is built.

### Prompt

STAKEHOLDER ASK

The Board decides in January which of the fifteen districts not yet on the TBE risk list are added to it for 2027, and I need a recommendation for each. A district is added to the list if a never-vaccinated resident's chance of catching TBE there during the 2027 season is 5 per 100,000 or more on the best estimate, counting every diagnosed case whether or not it is reported to us. Members read a short memo, formatted as a doc. Every member goes straight to the chart, so give me one chart of the fifteen 2027 risks that shows how sure each one is against the 5 per 100,000 line. Put the district workings in a workbook so each health office can check its own numbers. Everything we have is attached.

For each of the fifteen I need the 2027 risk to one decimal and the chance it is really over 5, along with the pieces that go into it. The chair has asked for the share of diagnosed cases that reach us, hospital and outpatient separately, since we've never had a clean figure for it. The health offices dispute the survey's vaccination numbers every year, so give the never-vaccinated share for each of the fifteen from the 2024 survey. For the season, say how 2027 is likely to compare with the last five. For the closest district left off, say how near it came.

For each district added to the list, give the number of never-vaccinated residents on the 2026 population and the cases we should expect among them in 2027 before the free vaccine has any effect, with a range. Members will question every figure, so for each one say how you got it and why you chose that method.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- TBE risk districts for 2027.docx
- tbe_district_rates.xlsx

### Input files

A state health office's TBE files for an invented state with 27 districts, fifteen of them candidates: laboratory notifications (3,600 rows, with immunity checks, post-vaccination titers and travel checks mixed in among real cases), physician notification forms (1,112), the case investigation log and the lab sender directory, notified cases by month and planning region for 2012 to 2026, population estimates by district, age and sex in two vintages, tick drag sampling at twelve forest sites for 2011 to 2026 with the network's field notes, monthly district weather, the 2024 health survey microdata (26,604 interviews, with both the recalled and the card-checked vaccination answer) and its technical report, plus Lyme notifications and vaccine adverse event reports that do not bear on the question (CSV, TXT), a district reference workbook with planning regions (XLSX), the case definition and reporting note (PDF) and the Board's paper on the 2027 review (DOCX).

- lab_notifications_tbe_2022-2026.csv
- physician_notifications_tbe_2022-2026.csv
- case_investigation_log_2022-2026.csv
- sender_directory.csv
- tbe_notified_cases_by_month_2012-2026.csv
- population_estimates_district_age_sex.csv
- tick_drag_sampling_2011-2026.csv
- tick_monitoring_notes.txt
- weather_monthly_district_2011-2026.csv
- fhls_2024_microdata.csv
- fhls_2024_technical_report.pdf
- lyme_notifications_monthly_2022-2026.csv
- vaccine_adverse_event_reports_2022-2026.csv
- district_reference_2026.xlsx
- tbe_case_definition_and_reporting_2024.pdf
- board_note_tbe_risk_districts_2027.docx

### Final recommendation

Add Erlenwang, Kranzdorf, Gelbach, Dürrenfeld, Weidach, Lichteneck and Fichtgau to the TBE risk list for 2027 (2027 risks 9.0, 8.4, 7.2, 6.6, 6.4, 6.1 and 5.9 per 100,000 never-vaccinated residents). The other eight stay off; the nearest are Sennbühl at 4.6 (0.4 below the line, 32% chance of being over 5), Lauterfeld at 4.1 and Haselbronn at 3.9. About 99% of diagnosed hospital cases (98.8%) and about 72% of outpatient cases (71.5%) reach the office. The South's 2027 season is about 2.02 times its 2022 to 2026 average and the North's about 1.05. The seven hold about 1,177,000 never-vaccinated residents and about 83.5 expected cases in 2027 (90% range 56 to 125).

### Step-by-step solution

1. Clean the lab reports: drop the immunity checks, post-vaccination titers and travel checks and keep a person only if the results meet the case definition (1,048 lab-confirmed people).
2. Match the physician forms by person key, then by birth month, sex, home district and dates where a spelling difference broke the key: 928 key matches plus 26 fallback matches give 1,167 diagnosed people (191, 172, 386, 280 and 138 in 2022 to 2026).
3. Assign where each case was caught and whether the person was admitted (physician form, then interview, then the type of sender). Drop cases caught abroad or in another state and count cases with no known place in the home district.
4. Find the physician forms the health offices asked for (17 or more days after the first lab report, 202 forms for 196 people; none at 14 to 16 days) and leave them out when measuring how often the two routes catch the same case.
5. Estimate cases missed by both routes with a two-source Chapman estimate, separately for hospital and outpatient cases: 98.8% and 71.5% reach the office.
6. Correct the survey: among card-checked people with no dose on the card, 21% of adults and 6% of children said yes, and about 96% of vaccinated people said yes. Use those rates to correct the no-card answers by district and age group, and use the weights and the year of first dose to put the never-vaccinated share on each season's population.
7. Divide each district's completed never-vaccinated cases over 2022 to 2026 by its never-vaccinated person-years (Fichtgau 5.59, Erlenwang 4.44, Kranzdorf 4.15 per 100,000, down to Tiefenfeld 0.98).
8. Build each region's season level from its own previous-autumn larvae per square metre, and check it by forecasting each of 2017 to 2026 from the earlier years: 2.02 times the 2022 to 2026 average in the South (about 216 cases against about 107) and 1.05 in the North.
9. Multiply each district's rate by its region's level: seven districts at or above 5 (9.0 to 5.9), eight below.
10. Rerun the chain 10,000 times with a fixed seed, redrawing case counts, the two completeness shares, the survey shares and each region's level, to get a 90% interval and the chance of being over 5 (Lichteneck 66%, Dürrenfeld 67%, Sennbühl 32%).
11. For the seven added districts, multiply the never-vaccinated residents on the 2026 population by each risk: 1,177,447 people and 83.5 expected cases (90% range 56 to 125 for the actual count).

### Where the runs went wrong

- One season for the whole state. Two runs of the current model forecast one statewide factor (1.638 and 1.66) and applied it to every district. That added Rotwasser, Haselbronn, Lauterfeld and Hainbrück (eleven districts) with Sennbühl left off at 3.6 and 3.7. Another run fitted 1.78 statewide and called a region split inferior; another used 1.62 after finding the same slope in both regions.
- The final survey variable taken as given. All four runs of the current model used the card-or-recall answer with calibrated weights, leaving Fichtgau at about 68.7% and Haselbronn at about 67.8% against about 80%. One listed "non-card recall accuracy" as a structural assumption; another ran a card-based adjustment but kept it out of the central estimate.
- The wrong correction rate. One run did correct the no-card answers, but with the share of recalled vaccinations the card contradicted (10%), which put Fichtgau at 67.6% against about 81%. The rate that transfers is the false-yes rate among people with no dose on the card.
- Right regions, wrong shares. The two 0.60 runs had the South at 1.786 and 2.130 and the right completeness shares (70.9% and 71.1% outpatient), yet added Lauterfeld and Haselbronn: one at 5.1 each with chances of 48.7% and 49.5% of being over 5. Their closest district left off was Rotwasser at 4.4 in one and Sennbühl at 4.6 in the other.
- Average or overshot season. One run used the plain 2022 to 2026 average and kept only Fichtgau. Another split by region but put the South at 2.57 and added Sennbühl at 5.6.

### Justification

The rule asks for a never-vaccinated resident's chance of catching TBE in 2027, counting cases the office never hears of. That needs the cases found, the cases missed by both reporting routes, the true never-vaccinated population and the 2027 season, each from a different file. The list turns on facts that each come from their own file. The South's season is about twice its recent average because the autumn before had the highest larva counts on record, and a five-year average or a statewide level throws that away. The never-vaccinated share is higher than the survey says because people answer from memory, and the correction has to use the false-yes rates measured on card-checked people, not the share of recalled yeses a card overturned. Outpatient completeness is 72% rather than 94% because the forms the health offices request are not an independent second report. With those in place the seven follow, and the nearest left off, Sennbühl at 4.6, stays below the line.

---

## 9. Sign the winter top-up contract: expected savings of 227,319 dollars cover the 144,000 of fees 1.58 times once forecast misses are carried through

URL: https://project-sulfur.learn.joinhandshake.com/examples/sign-the-winter-top-up-contract

Engineering and Physical Sciences · Tail valuation under correlated uncertainty · Hardest

Energy Systems & Utilities. The current model averaged 0.215 across 4 runs (0.26, 0.20, 0.20, 0.20); all 4 said do not sign, with savings of 47,000 to 67,000 dollars and break-even fees of 5,200 to 7,500 dollars a month.

### What makes this task strong

Where the weight sits: Uncertainty and its link to price. The service only delivers when load is above the 280 MW of listed resources, against forecast average loads of 211 to 220 MW, so its whole value sits in the tails. The planning notes say "expected" means the probability-weighted average, not the central case, and the work is carrying every measured source of spread through that one-sided threshold. Taken as certain, the load forecast leaves about 3,600 MWh of top-up and a saving near 69,000 dollars, well below the fees.

Three decisive steps, each hard to solve: (1) The forecast's own misses, through the threshold. Past load reports missed weather-adjusted winter energy by a standard deviation of 5.7%, 6.7% and 7.6% at three, four and five winters ahead. Because top-up is zero below the resource line, load above forecast adds more than load below takes away, so the spread has to be carried through the daily calculation, not added as a first-order adjustment. (2) Load misses and price misses move together. Matched winter by winter over 23 winters, the load report misses and the November forward strip misses correlate at 0.83, 0.81 and 0.80 at three to five winters ahead. The winters that need the most top-up are the ones in which the hub is dearest, so the replaced energy is worth 86.15 dollars per MWh rather than the 67.47 it would be if the misses were unrelated. (3) Load per degree day keeps rising. Fitting each winter's daily load on heating degree days shows the slope rising from 1.29 MW per degree day in 2012-13 to 2.16 in 2025-26; regressed on heat pumps in service, it reaches 2.44, 2.54 and 2.64 in the delivery winters, against 2.02 averaged over the last three winters.

Why these count as independent: Each leave-one-out pushes the saving below the 144,000 dollars of fees: no link between the misses gives 109,880, load per degree day held at 2.02 gives 133,978, and the forecast spread carried only to first order gives 140,423. The link is built on the spread, so step 2 needs step 1 first, but each is its own piece of work and leaving out step 2 alone flips the call. Cold-day price shape and cold-day outage rates also matter but do not flip it (170,086 and 200,356 without them).

Where the runs lost points: All 4 runs said do not sign. They found 2,644 to 3,509 MWh of top-up and savings of 47,028 to 67,436 dollars, at or below the central-case figure, with break-even fees of 5,225 to 7,493 dollars a month. All 4 fitted the heat pump growth in load per degree day (one at 58.4 to 63.1 MWh per degree day, about 2.43 to 2.63 MW) and all 4 priced cold days higher and gave cold days more outages. None carried the forecast spread through the threshold or linked it to price misses. One run measured the load report misses (standard deviations of 5.5 to 7.5 points) and used them only to ask what would have to be true: "A one-standard-deviation upside surprise at horizon four is large but not the expected case". Another found price and load residuals "essentially uncorrelated (about 0.03)", but that was day-to-day noise, not the multi-year forecast misses that matter.

What it is an example of: A contract valuation where the value is an option on the tail, so the expected value depends on the joint spread of load and price, measured from the forecasts' own track record. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

Restigouche has proposed a winter top-up service for Coburn Mills Light and Power for the three winters starting December 2028. I need to advise the Board in December on whether the fixed fees are justified by the expected savings on market purchases.

Using the attached planning notes, assess the financial case for the contract and recommend whether we should sign. The Board needs enough supporting detail to understand the expected savings after energy costs, how they vary across the three winters, months and Wilcox Street unit availability, and the monthly reservation fee at which the contract would break even.

The Board memo should make the recommendation and its reasoning clear, with a supporting table of the figures so the decision can be reviewed.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- board_memo_topup_offer.md

### Input files

A small municipal utility's supply planning pack: hourly system load since 2012 (about 130,000 rows with repeated hours), daily weather from the local airport station back to 1953, daily Eastern Hub day-ahead prices since 2003, November forward strips from 1999 to 2025, past load forecast reports and weather-adjusted winter energy actuals, forecast drivers including heat pumps in service, Wilcox Street unit events with forced outages, customer counts, transmission bills and summer thermostat events (CSV), the supply resources and the current forward strip (JSON), the planning notes (MD) and the Restigouche offer (TXT).

- system_load_hourly.csv
- USW00014606_daily.csv
- eastern_hub_day_ahead_daily.csv
- november_forward_strips_1999_2025.csv
- load_forecast_reports.csv
- winter_energy_actuals.csv
- forecast_drivers.csv
- wilcox_street_unit_events.csv
- customer_counts_by_class.csv
- transmission_service_bills.csv
- summer_thermostat_events.csv
- supply_resources.json
- forward_strip_2026-11-06.json
- power_supply_planning_notes.md
- topup_offer_restigouche.txt

### Final recommendation

Sign the contract. Over the three winters the service is expected to save about 227,319 dollars of Eastern Hub purchases after its 50.00 dollar per MWh energy price, 1.58 times the 144,000 dollars of reservation fees. It breaks even at a fee of about 25,258 dollars a month against the 16,000 offered.

### Step-by-step solution

1. Read the offer, the planning notes and the resources: three winters of 1 December to 28 February, 16,000 dollars a month (144,000 in total), 50.00 dollars per MWh, 280 MW of listed resources at winter rating.
2. Build heating degree days on 65 F from the station file (mean of TMAX and TMIN, gaps interpolated); the 36 winters 1990-91 to 2025-26 average 43.0 degree days a day and form the weather basis.
3. Drop the 167 repeated load rows, fit each winter's daily load on degree days and day of week, and regress the slope on heat pumps in service: 2.44, 2.54 and 2.64 MW per degree day.
4. Compute the log of weather-adjusted winter energy over the report forecast: standard deviations of 5.7%, 6.7% and 7.6% at three, four and five winters ahead, with a mean lean of -0.5% to -0.6% treated as zero.
5. Compute the log of the realised winter hub price over the strip (standard deviations 28.0% to 31.9%) and match it to the load misses by winter: correlations of 0.83, 0.81 and 0.80 over 23 winters.
6. Fit the cold-day price shape (a 65 degree day prices about 16% above the average day) around the current strip's monthly prices.
7. Model Wilcox Street forced outage days by cold: 5.7% of winter days for each unit, rising to 10.7% and 7.7% at 65 degree days.
8. Run each delivery winter through all 36 basis winters with jointly lognormal load and price misses: 6,288 MWh of top-up and 227,319 dollars of saving (40,934, 71,247 and 115,139 by winter).
9. Split by month (December 20,919, January 147,231, February 59,169) and by availability (both units available 114,661, 50% of the total), and divide by nine months for the break-even fee of 25,258.

### Where the runs went wrong

- The central case as the expected case: With load at forecast, the top-up is about 3,600 MWh and the saving near 69,000 dollars. All 4 runs ended at or below this figure, so their weather and outage modelling never brought in the forecast's own misses.
- Spread as a sensitivity: Measuring the forecast misses and asking how large a uniform uplift would be needed treats the spread as a scenario. Through a one-sided threshold the spread itself raises the expected volume.
- The wrong correlation: Daily load and price residuals are close to uncorrelated. The link that matters is between multi-year forecast misses, matched winter by winter across the report and strip histories.
- An average slope: Holding load per degree day at the last three winters' 2.02 MW gives 3,546 MWh and 133,978 dollars, under the fees. The slope is still rising with heat pumps.

### Justification

The planning notes ask for an expected value, and the expected value of a one-sided top-up has to carry every source of spread the files measure. The saving equals the fees only at a load-price link of about 0.25, well below the 0.80 to 0.83 measured; allowing for overlap between longer-horizon misses, the link is still at least about 0.4 to 0.5, which gives about 166,000 to 180,000. Reasonable choices of standard deviation divisor, the small lean in the load misses and how outage lengths are sampled keep the saving within about 195,000 to 232,000, all above the fees.

---

## 10. Take one dealer off every default list: once the dealers' reactions are replayed, the shorter lists save 0.49 cents per 100, about 2.3 million dollars a year

URL: https://project-sulfur.learn.joinhandshake.com/examples/take-one-dealer-off-default-lists

Quantitative Finance and Trading · Policy replay with behavioural feedbacks · Hardest

Quantitative Finance. The current model averaged 0.16 across 4 runs (0.16, 0.24, 0.17, 0.08); all 4 said no, putting the shorter lists at 0.74 to 1.47 cents per 100 more expensive.

### What makes this task strong

Where the weight sits: Modeling how dealers react to the list itself. The prompt pins the measure (cost against the 4pm composite on the day before the order reached the desk, a plain average over tickets) and the rule (yes if the central estimate is lower at all), so the call turns only on what a shorter list does. Looked at one ticket at a time, one quote fewer means a worse best price, +1.38 cents per 100, and the desk's own at-send cost analysis agrees (+1.54 per dealer fewer). The saving only appears once three separate reactions, each measured from the desk's files, are replayed over the same tickets.

Three decisive steps, each hard to solve: (1) Answer rates follow win share. A dealer answers more often when it has won more of the desk's recent RFQs. Fitted within dealer on a trailing 60-day win share, the slope is 1.77; with one dealer fewer each remaining dealer wins more and answers more, which takes back 0.57 cents. (2) Shading after a loss. A dealer that was shown and lost an RFQ in an issuer and side quotes the next one there about 12.7 cents worse (0.98 times the bond's typical unaffected quote), and the shade lasts about 8 trading days. Fewer dealers shown means fewer losers and less shading, taking back 0.64. (3) Sector drift before the order. Each loss pushes the composite of the other issuers in the sector against the desk's later same-side tickets, faded over about 4 trading days. Because the PM benchmark is the close before the order, that drift lands in the measure, and fewer losses take back 0.66. The running total goes +1.38, +0.81, +0.17, then -0.49.

Why these count as independent: Each reaction is fitted on its own data (answers against win share, quotes against recent losses in the same issuer and side, the composite move against sector pressure from other issuers) and each leave-one-out keeps the answer at no: without drift +0.17, without shading +0.15, with answers held at today's rate +0.02. Every sound setting of all three stays below zero (-0.63 to -0.37).

Where the runs lost points: All 4 runs put the direct cost of the lost quote at +1.47 to +1.51 cents before any offset, and all 4 said no. Three found a version of the drift step: two measured a pre-send leak of 0.74 and 0.75 cents and landed at +0.74 and +0.76 net (2.13 and 1.80 million dollars a year more), one measured only 0.26 and landed at +1.22 (3.72 million). The fourth ignored drift and fitted a list-size effect against the send benchmark, +1.47 cents and 4.45 million. No run modeled answer rates or shading after a loss. One tested whether quotes change with list length and found "about +0.04 cents", conditioning on the wrong thing.

What it is an example of: A policy evaluation in trading where the direct effect is easy and wrong, and the answer comes from several behavioural feedbacks that each have to be identified, fitted and carried through a replay. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

The PM cost review proposes removing one dealer from every default list on both platforms: lists of 3, 6 and 7 instead of 4, 7 and 8, with traders' additions and removals continuing as they do now. Before I take it to the CIO I want our own number from the last two years of desk data, all in this folder.

Measure cost the way the PMs see it, per 100 face against the 4pm composite on the day before the PM's order reached the desk (OMS created time), averaged over all tickets. Would one dealer fewer on every RFQ raise or lower that cost against what the desk does today, by how many cents per 100, and what is that in US dollars a year, ticket by ticket at the last 12 months of volume? I'll go on your central number, not a significance test. If the central estimate shows the shorter lists lower that cost at all, the answer is yes; if they raise it, the answer is no.

The CIO reads it as a one page memo, dealer_list_memo.md, with the call up top and the figures you relied on. Put any scripts you write in this folder.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- dealer_list_memo.md
- Any analysis scripts, saved in the same folder

### Input files

Two years of an investment-grade credit desk's RFQ data from two platforms with different conventions (A in UTC and face, B in New York time and thousands of face, with repeated response rows and a dealer code change in February 2026): the RFQ logs and every dealer response on each platform, the PMs' OMS orders, the vendor 4pm composite (232,871 bond-days), the IG index daily and every 30 minutes, the Treasury curve, bond reference data with issuer, sector and duration, the dealer list, Platform A's monthly cost report by list size, and the desk's setup notes (default list sizes, the April 2025 change and an 8-week 10-dealer trial in three sectors).

- rfq_log_platform_a.csv
- rfq_log_platform_b.csv
- responses_platform_a.csv
- responses_platform_b.csv
- oms_orders.csv
- composite_eod.csv
- ig_index_daily.csv
- ig_index_30min.csv
- treasury_curve_daily.csv
- bond_reference.csv
- dealers.csv
- platform_a_monthly_tca.csv
- desk_notes.txt

### Final recommendation

Yes, take one dealer off every default list (3, 6 and 7 instead of 4, 7 and 8). Against what the desk does today it lowers the PMs' cost by about 0.49 cents per 100 face per ticket, about 2.3 million US dollars a year on the last 12 months of volume (35.4 billion of face on 10,375 tickets).

### Step-by-step solution

1. Load both platforms: keep done tickets only (drop CXL on A and Cancelled on B), put A's UTC times in New York time, read B sizes as thousands of face, drop B's repeated response rows and map D21 to D07 from 5 February 2026: 20,380 tickets.
2. Link each ticket to its OMS order (A by client_ref; B on bond, side and face to the latest unused order created before the send) and compute the PM measure against the 4pm composite of the last trading day before the OMS created date: 20,340 tickets, mean 6.60 dealers, mean cost 5.55 cents.
3. Price the best price alone: drop one recorded dealer per ticket with answers and quotes unchanged: +1.38 cents per 100.
4. Fit each dealer's answer rate on its trailing 60-day win share, within dealer: slope 1.77.
5. Flag quotes whose dealer lost one of the desk's RFQs in the same issuer and side within 8 trading days. Against the bond's typical unaffected quote the shade is 0.98 times, about 12.7 cents, peaking at 8 days.
6. Regress the composite move from benchmark close to send, signed against the desk and net of the IG index move times duration, on the change in sector pressure from same-side losses in other issuers, faded over about 4 trading days.
7. Replay every ticket under today's lists and under one dealer fewer (never below 3) with common random numbers over 5 seeds; average proposal minus today: -0.49 cents per 100 (bridge +1.38, +0.81, +0.17, -0.49).
8. Test sound settings (-0.63 to -0.37) and the replay's validation error (-0.94 to -0.03), and confirm the replay reproduces the trial (-4.44 against -4.75 observed).
9. Sum each ticket's change times its face over the 10,375 tickets of the 12 months to 20 October 2026: about 2.3 million dollars a year. Weighted by face the change is -0.65 cents, because larger tickets carry longer lists.

### Where the runs went wrong

- Scoring each ticket on its own: The desk's at-send cost analysis says one dealer fewer costs +1.54 cents, and best price alone says +1.38. Both hold every dealer's behaviour fixed, which is the one thing a list change does not do.
- Finding one feedback and stopping: Three runs measured a leak to later tickets, two of them at the right size (0.74 and 0.75 cents), and concluded the leak "is not enough to pay for losing a dealer in the auction". With shading and the answer response left out, it is not: the remaining gap is exactly what those two steps close.
- Testing the wrong conditioning: One run checked whether dealers quote differently on longer lists and found nothing (+0.04 cents). The shade depends on whether the dealer recently lost in that issuer and side, not on how many names are on the current ticket.
- Reading the trial as evidence: The 10-dealer trial looks like a saving from more dealers. One run excluded it, another used the April 2025 list change instead (+1.31 per dealer fewer against the send benchmark). Neither checked whether the method reproduces the trial, which it does.

### Justification

The measure, the averaging and the decision rule are set by the prompt, so the call turns on what a shorter list does, and the desk's files measure each reaction. Every sound way of setting them up keeps the change below zero: drift at minus 2 standard errors -0.59, a 10-day fade -0.63, shading at minus 2 standard errors -0.58, and linear, logistic, ramp or quadratic answer curves -0.58 to -0.61. Every route that leaves a reaction out lands above zero, from +1.54 for the at-send slope down to +0.02 with answers held fixed. The trial does not contradict the answer: the same replay reproduces it, and eight weeks in three sectors was too short to move win shares.

---

## 11. Launch Revision Breadth at $250m per side: with the two cross-impact costs the desk model leaves out, $500m costs 3.70% and misses the 3.5% net hurdle

URL: https://project-sulfur.learn.joinhandshake.com/examples/launch-revision-breadth-at-250m-per-side

Quantitative Finance and Trading · Transaction cost model completeness · Hardest

Quantitative Finance. The current model averaged 0.215 across 4 runs (0.23, 0.23, 0.17, 0.23); three launched at $500m per side and one at $1,000m, none at $250m.

### What makes this task strong

Where the weight sits: Model completeness for a new book. The capital policy fixes the test: a tier qualifies when the 6.9% gross return less expected annual trading cost is at least 3.5% of per side capital, so $500m needs cost at or below 3.40%. Research's table (1.9 / 2.6 / 3.2 / 3.6%) is the desk's cost model applied correctly at its pooled eta of 0.39, and it clears every tier to $750m. The answer depends on whether that model, fitted on the core book, is complete for a sleeve that trades differently.

Two decisive steps, each hard to solve: (1) Industry cross-impact. A stock costs more to buy when the book is also net buying other names in its industry that day. The term is built from other names' same-day net signed dollar flow over the industry's dollar volume, scaled by industry volatility and a signed square root. (2) Factor cross-impact. A stock also costs more when the book's net flow on a common return factor points the same way as the stock's own exposure. The factor is not in any file: it is the first principal component of daily returns demeaned by date and industry (16% of variance, the second only 3%), and the flow on it is the loading-weighted signed dollar flow over the loading-weighted dollar volume. The core book's flows mostly net out by industry and on the factor, so the desk's checks by participation and volatility never see either cost, and the pooled eta of 0.39 quietly absorbs part of them. The sleeve's names cluster by industry and its tilt switches put heavy one-way flow on the factor. Fitted jointly, own-participation eta falls to about 0.23, and replaying the twelve 2025 rebalances gives 2.67%, 3.70%, 4.49% and 5.15%.

Why these count as independent: Each term has its own construction and its own coefficient, and each alone leaves $500m qualifying: the industry term alone gives 3.21% at $500m (eta 0.34), the factor term alone about 2.9% (eta 0.30). Only with both does $500m rise above 3.40%. An eta that rises with liquidity, the runs' route, gives about 3.1% at $500m, and its slope loses all significance once both terms are fitted.

Where the runs lost points: All 4 runs reproduced research's table from the desk model (one: "1.90 / 2.61 / 3.16 / 3.62%"). Three then let eta rise with dollar volume, because the sleeve screens out the least liquid 30% of names: effective eta about 0.46, costs of 2.21 to 2.22%, 3.04 to 3.06% and 3.69 to 3.71% at the first three tiers, and a launch at $500m. The other run (0.17) split the desk's cost into impact and the stock's own price path, fitted an impact eta of 0.134, put every tier at 0.78 to 1.37% and recommended $1,000m. Two runs tried industry terms and dropped them: "Industry terms did not improve out-of-time fit and are not used", and they move "$750m by only about 0.00-0.10 points". No run built a cross-industry factor or measured the sleeve's own net flow by industry.

What it is an example of: A capacity estimate where a cost model validated on one book is carried to another whose flows do not net out the same way, so the omitted terms have to be found, constructed and fitted before the replay. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

The investment committee sets the 2026 launch capital for the Revision Breadth sleeve on 8 January, and I have to bring it a number I can defend. Research says the desk's cost model clears every tier up to $750m per side against our 3.5% net hurdle and asks for $750m; the PM backs that and trading has signed off on the inputs. Before I put my name to it, I want our own execution record to tell me which tier qualifies.

Using the capital policy's definitions, give me the largest tier that qualifies, the expected 2026 annual trading cost at each of the four tiers with an 80% range, and a short account of what in the cost evidence drives the answer, including whether research's cost figures hold up and, if they don't, why. Send it as a memo the committee can read in five minutes (markdown) and a CSV with one row per tier: expected cost, the range, net return and whether it qualifies.

The folder has the desk's 2023-2025 executions for the core book, daily bars and the benchmark, the security master and corporate actions, quoted spreads, research's backtest weights, the policy, the desk's TCA note, research's memo, the email thread, and the borrow and commission files

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- rb_launch_tier_memo.md
- rb_tier_costs.csv

### Input files

Three years of an equity desk's records: the core book's executions (41,081 fills with arrival and average prices, some busted and corrected), daily bars for about 500 names a year, the benchmark index, the security master with industries, ticker history and three splits, quarterly quoted spreads, research's monthly backtest weights for the new sleeve, prime broker borrow and the algo commission schedule (CSV), plus the capital policy, the desk's TCA methodology, research's memo and a data dictionary (Markdown) and the launch email thread (TXT).

- core_book_executions_2023_2025.csv
- daily_bars_2023.csv
- daily_bars_2024.csv
- daily_bars_2025.csv
- benchmark_index_daily.csv
- security_master.csv
- ticker_history.csv
- corporate_actions.csv
- quoted_spreads_quarterly.csv
- rb_sleeve_backtest_weights.csv
- prime_broker_borrow_2025.csv
- algo_commission_schedule.csv
- ic_capital_policy_new_sleeves.md
- tca_methodology_2025.md
- rb_sleeve_research_memo.md
- data_dictionary.md
- email_thread_rb_launch.txt

### Final recommendation

Launch Revision Breadth at $250m per side, not research's $750m. Once the desk's cost model is completed with the two omitted cross-impact costs, expected 2026 trading cost is 2.67% at $250m (net 4.23%) and 3.70% at $500m (net 3.20%), so every tier above $250m misses the 3.5% net hurdle.

### Step-by-step solution

1. Join executions and daily bars to sec_id through the ticker history; drop BUSTED lines and keep CORRECTED ones (40,918 child-days); split-adjust prices and volumes with the corporate actions.
2. Compute child-day cost the desk's way (side times the log of average fill over arrival, less half the index's open-to-close move), participation from same-day volume, 60-day volatility and half the quarter's quoted spread.
3. Fit the desk model (cost less half spread = eta x sigma x square root of participation): pooled eta 0.39. Replay the twelve rebalances (31 December 2024 to 28 November 2025, two sessions, half each, 2025 volumes) to reproduce research's 1.9 / 2.6 / 3.2 / 3.6%.
4. Build the industry term: other names' net signed dollar flow in the industry that day over industry dollar volume; regressor = own side x industry volatility x signed square root of that share.
5. Build the factor term: demean daily returns by date and industry, standardise, take the first principal component (16% of variance). Factor flow = sum of loading x signed dollar flow over sum of |loading| x dollar volume; regressor = own side x own loading x signed square root.
6. Fit both terms with own participation on the pooled record: both positive and significant, eta about 0.23.
7. Replay the sleeve's twelve rebalances at each tier with its own industry and factor flows in each session: 2.67%, 3.70%, 4.49%, 5.15%. Bootstrap by trading date for 80% ranges (2.42 to 2.92% at $250m, 3.35 to 4.06% at $500m).
8. Net of 6.9%: 4.23%, 3.20%, 2.41%, 1.75%. The largest tier at or above 3.5% is $250m.
9. Check the alternatives: industry term alone (2.33 / 3.21 / 3.89 / 4.47%), factor term alone (about 2.1 / 2.9 / 3.5 / 4.0%), an eta split by liquidity, the factor term by year.

### Where the runs went wrong

- Trusting the validation: The desk's checks by participation decile and volatility quintile pass. They cannot see a cost that the core book's balanced flows cancel, so a clean calibration says nothing about a sleeve whose flows are one-way.
- A liquidity gradient as the fix: Three runs found eta rising with dollar volume and charged the sleeve about 0.46. That moves the cut from $750m to $500m and stops there; the gradient is a stand-in for the cross-impact the liquid, clustered names carry.
- Testing industry terms on the wrong book: Two runs added industry effects to the core book's fit and saw little change. The question is what the sleeve's own net flow in each industry and on the factor costs, which only a replay with those flows shows.
- Redefining cost to remove the path: One run treated the desk's own measure as part price path, cut eta to 0.134 and cleared every tier. The policy says cost is measured the desk's way.

### Justification

Research's table is the desk model applied correctly, so the answer turns on whether that model is complete for this sleeve. The core book's fills show it is not: both cross-impact terms are positive and significant on the pooled 2023 to 2025 record the policy requires. Every reasonable construction of the two terms (factor loading scaled by stock volatility, residual volatility or left raw; industry volatility from the industry return, the industry's average or the stock's own) leaves $500m at 3.64 to 3.68%, above 3.40%, and $250m below it. Adding the core book's own 2025 flows on the same sessions lowers the costs (about 2.4 / 3.55 / 4.35 / 5.0%) and leaves the same answer. The factor term is weaker in 2025 alone (t about 1.7), but the policy fits on the pooled record, where it is clear.

---

## 12. Fund 6,600 specialist places for Victoria's residents aged 95 and over: 22,331 residents rebuilt from registered deaths, 27.99 percent of their time in Enhanced care

URL: https://project-sulfur.learn.joinhandshake.com/examples/fund-6600-specialist-places-for-oldest-residents

Biomedical and Health Sciences · Population and care-mix reconstruction · Hardest

Epidemiology & Public Health. The current model averaged 0.165 across 4 runs (0.36, 0.03, 0.24, 0.03); all 4 recommended a far larger agreement, from 15,120 to 26,928 places.

### What makes this task strong

Where the weight sits: Measurement on both sides of a product. The commissioning schedule funds one place per resident aged 95 and over in the Enhanced class at 31 December 2030, so the need is population times care share, compared unrounded with a ladder of agreements (5,760, 6,600, 7,656 and up). The obvious source for each factor is biased upward, and the true need, 6,250.65 places, sits in a narrow gap between two rungs.

Two decisive steps, each hard to solve: (1) Rebuild the oldest population from deaths. The official resident returns at ages 95 and over climb between censuses and fall back at each one: 29,335 in December 2025 against 16,551 at the 2021 census, and the March 2025 planning series carries the drift to 50,612 for 2030. Registered deaths settle the true size of every cohort that has died out (11,674 aged 95 and over at 1991, 13,795 at 2003), so the living cohorts are reconstructed with survivor ratios from neighbouring extinct cohorts and carried forward with recent death rates: 22,330.78 in 2030. Backtested from five past starting points, the method misses by 0.84 percent on average. (2) Measure the share of time, not forms or files. 72.90 percent of assessment forms and about 47 percent of files open at the ledger close are Enhanced, but Enhanced residents are seen far more often (0.0341 to 0.0419 visits a day against 0.0051 to 0.0061) and a resident's class can change between visits. A two-state class process with class-specific visit rates, fitted to the linked assessment dates and grades in each district, gives 22.10, 35.69 and 27.92 percent, and 27.99 percent statewide on footprint weights.

Why these count as independent: The two steps use different files (registrar deaths and returns for one, three contact ledgers and case transfers for the other) and each alone flips the agreement. The right share on the 2025 returns gives about 8,200 places (8,904 agreement). The right population with the latest class on open files gives 10,556 places (11,040), and with form counts 16,278 (20,160). Every sound variant of both steps (21,718 to 22,331 residents, 27.99 to 28.65 percent) stays between 6,079 and 6,398 places, inside the 6,600 rung.

Where the runs lost points: The best run (0.36) did rebuild the population, anchoring on the 2021 census with a coverage correction read from extinct-cohort ratios: 22,313 residents. It then took the latest class on open files, dropped the desk U contacts, got 61.50 percent and recommended 15,120 places. Two runs (0.24 and 0.03) aged the 2021 census forward without that correction (30,790 and 30,614 residents) and took the class at each open file's first assessment (62.93 percent), recommending 20,160. One of them tried the latest-class reading (47.27 percent) and rejected it. The last run (0.03) projected the December returns forward by matched intercensal phase, 39,239 residents at 68.56 percent, and recommended 26,928. No run modeled visit frequency or time in class.

What it is an example of: A capacity forecast where both factors need their own reconstruction from records that over-count in different ways: a population drifting between censuses and a care mix seen through visits whose frequency depends on the state being measured. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

How many specialist places should Victoria fund for residents aged 95 and over at 31 December 2030 under the commissioning schedule? I'm taking this to the funding committee, so please send a workbook with the projected population, the enhanced-care share and the unrounded place requirement, plus a short memo with the recommendation.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- Victoria 95+ specialist places - December 2030.xlsx
- Funding committee memo - 95+ specialist places.docx

### Input files

Records for an invented care authority: registered deaths by year of death, year of birth and attained age in two volumes (1944 to 1980 and 1981 to 2025), resident returns by state, sex and single age (historical and December series, with superseded submissions), census reference years, the March 2025 planning series, three successive care contact ledgers (198,920 contacts with class, office and desk codes), continuing case transfers and an office transfer index, district footprint shares, the commissioning schedule (XLSX), a page of return particulars (TXT), and two operational files that do not bear on the question.

- Bound returns 1944-1980.csv
- District returns 1981-2025.csv
- Historical resident returns.csv
- December resident returns.csv
- Census reference years.csv
- Planning series issued March 2025.csv
- Intake ledger to June 2019.csv
- Contacts to June 2022.csv
- Current contacts.csv
- Continuing case transfers.csv
- Office transfer index.csv
- Service footprint shares.csv
- Commissioning authority.xlsx
- Return particulars.txt
- Lifting equipment checks.csv
- Vehicle log.csv

### Final recommendation

Fund 6,600 places under the standing contracts and reserve wings agreement. The projected population aged 95 and over at 31 December 2030 is 22,331, 27.99 percent of resident time is in the Enhanced class, and the unrounded requirement is 6,250.65 places; the 5,760-place first provider reserve would fall short.

### Step-by-step solution

1. Join the two registrar volumes by year of birth and year of death, keeping the last submission per return reference, to get registered deaths by cohort and sex.
2. Confirm that residents aged 95 and over at past Decembers equal later registered deaths of those cohorts (11,674 at 1991, 12,321 at 1994, 13,201 at 1997, 13,763 at 2000, 13,795 at 2003), and that the returns sit above these.
3. Reconstruct living cohorts at December 2025 with survivor ratios from 14 neighbouring older cohorts over a 10-year death window, working down from the empty upper ages, by sex.
4. Carry each cohort five years forward with recent four-year death rates, smoothed across adjacent ages: 22,330.78 residents in 2030. Backtest from five origins: mean absolute error 0.838 percent.
5. Combine the three contact ledgers, restore continuing case references from the 3,474 transfers, assign offices to the Geelong, Ballarat and Bendigo districts by date, end follow-up at discharge and censor open files at 00:00 on 31 December 2025. Keep desk U contacts: U describes the receiving desk, and their class and discharge mix matches the other desks.
6. Fit a two-state class process with class-specific visit rates per district. The Enhanced time share is u / (u + v), with u the Standard to Enhanced rate and v the reverse: 22.10, 35.69 and 27.92 percent.
7. Weight by footprint shares (40.44, 31.21, 28.35 percent): 27.99 percent statewide.
8. Multiply: 22,330.78 x 0.27991 = 6,250.65 places unrounded.
9. Compare with the schedule: 5,760 does not cover it, 6,600 does. Recommend 6,600 places, 349 above expected need.

### Where the runs went wrong

- Trusting the returns or the planning series: The 2025 returns (29,335) and the planning series (50,612 for 2030) carry the intercensal drift. One run projected the returns forward and reached 39,239 residents.
- Aging the census without checking it: Two runs started from the 2021 census and subtracted deaths, reaching about 30,700 residents in 2030. Only the run that read a coverage correction from extinct cohorts landed near 22,300.
- Counting files instead of time: Every run took the class on open files, at the first or the latest assessment, for 61.50 to 68.56 percent Enhanced. Enhanced residents are seen more and their files close faster, so a count of files or forms overweights them.
- Dropping the U contacts: Two runs removed contacts at an unavailable desk. In the time-share model, omitting them gives 16.85 percent and about 3,760 places, a 4,608-place agreement, the error in the other direction.

### Justification

Later registered deaths show why the returns and the planning series overstate the population at these ages, and the death-based reconstruction is the one that forecasts past counts best. The visit gaps show which class sets the visit rate: in Geelong the median gap after an Enhanced assessment was 14.8 days when the next one was also Enhanced and 122.1 days when it was Standard. Tying the visit rate to the last recorded class instead of the current one lowers the log likelihood by 2,395 to 3,814 per district. Files close about 6.5 times as fast for Enhanced residents because they are seen more, so open files at the close are a biased sample of living residents. Across methods and windows the share stays at 27.99 to 28.65 percent and the need at 6,079 to 6,398 places, all inside 6,600 and all above 5,760.

---

## 13. Commission 60 interim beds for Alder this winter and 90 the next: the Ridgeway closure load keeps building and the winter peak is now 3 per cent of beds

URL: https://project-sulfur.learn.joinhandshake.com/examples/commission-60-then-90-interim-beds

Biomedical and Health Sciences · Capacity forecast with closure build-up · Hardest

Healthcare Delivery & Health Economics. The current model averaged 0.19 across 4 runs (0.20, 0.20, 0.16, 0.20); all 4 held the post-closure level flat and asked for 0 to 20 beds a winter, the same number in both winters.

### What makes this task strong

Where the weight sits: Forecasting. The commissioning standard fixes the count, the certified base (2,484 beds in the 11 remaining homes), the trigger (95%, 2,359.8) and the rounding to blocks of 10, and every run got that arithmetic. What decides the answer is the forecast of the peak four-week average, and two separate readings of the history move it.

Two decisive steps, each hard to solve: (1) The closure load keeps growing. Ridgeway Manor's closure looks like a one-off step, because only 37 of its 263 residents moved to other Alder homes. But its referral stream stayed: admissions to the remaining homes from hospital and the community ran at about 204 a month from March to September 2026 against about 181 a year earlier, close to the 21 a month Ridgeway took itself. Each long-stay placement adds to the count for years. To size the build-up, the solver has to estimate profiles from the three earlier closures in the area (Alder 2012 with Briar House's certificate cut set aside, Corlis 2016, Brennock 2018) against the two counties with no closure. Same-county homes held about 0.25 to 0.40 of the closed home's residents in the first months, rising to about 0.55 to 0.75 two to three years on. Applied to Ridgeway's roughly 255 residents, the added load is about 108 beds in autumn 2026, 125 by February 2027 and 150 by February 2028. (2) The winter peak is the recent one. Before 2022 the February peak sat about half a per cent of beds above the surrounding months, and the all-years average is about 0.85 per cent (21 beds in Alder). Since 2023/24 winter hospital admissions to homes have peaked at about 670, 840 and 840 a month against about 530 before, and the peak has been about 3 per cent of beds, 70 to 75 in Alder. The surge did not grow in 2025/26, so the latest winter's pattern is the one to carry forward.

Why these count as independent: One is a level that changes over time, read from admissions and earlier closures; the other is a seasonal shape, read from hospital admissions and occupancy in the counties without a closure. Treating the closure as a fixed step at the March to October level puts the peaks near 2,379 and 2,381, about 20 interim beds in 2026/27 instead of 60. Using the all-years seasonal pattern puts them near 2,370 and 2,400, again about 20 beds in 2026/27. With both shortcuts, both peaks fall below the trigger and no beds are needed.

Where the runs lost points: All 4 runs used the right base and trigger, and three of the 4 carried a winter pulse in the right range, so the season was not where they failed. All 4 held the post-closure level flat: "Ridgeway and Morland are one-off level changes", one wrote; another took a "starting plateau ≈2,299–2,301, flat". Two runs put both peaks at 2,364 and asked for 10 beds a winter (384,780 and 387,960 dollars), one put them at 2,349 and 2,342 and asked for none, and one put both at 2,375 and asked for 20 (769,560 and 775,920 dollars). None used the earlier closures, and every run gave the same or a lower peak in the second winter.

What it is an example of: A capacity forecast where the rule settles the arithmetic and the work is reading two different kinds of history: how a shock builds over years, and which seasonal regime is current. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

The Board signs its interim bed block contracts for Alder at the end of November, and the commissioning standard needs a planning team estimate for each of the next two winters. Ridgeway Manor closed in February and the Alder homes that remain have been under pressure since, so members want numbers they can defend.

For winter 2026/27 and winter 2027/28, give the expected peak four-week average of occupied nursing home beds in Alder with an 80 per cent range, the number of interim beds the standard requires, and what the contracts would cost each winter at the quoted rates. Alongside that, give the expected average occupied beds in Alder for each month from November 2026 to March 2028.

Write it up as a short note for the Board, no more than two pages, with the monthly path as a table. Set out the assumptions that drive the numbers and what in the material backs each one. The extract and the papers the commissioning team pulled together are attached.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- Alder_interim_beds_board_note_2026-11.pdf

### Input files

A health board's nursing home planning extract across five counties: weekly bed census returns from April 2009 to October 2026 (about 42,000 rows, with missed returns and some certified-bed entry errors), monthly admissions and discharges by home, route and flow, inspection ratings and a workforce vacancy survey (CSV), the home register, interim bed quotations and specialist bed referrals (XLSX), the interim bed commissioning standard (DOCX), the Ridgeway Manor closure report and the census return guidance (PDF), and a data dictionary (MD).

- weekly_bed_census_2009_2026.csv
- home_admissions_discharges_monthly.csv
- inspection_ratings_2023-2025.csv
- workforce_vacancy_survey_2026Q2.csv
- carrow_nursing_home_register.xlsx
- interim_bed_quotations_2026-27.xlsx
- specialist_bed_referrals_2025-26.xlsx
- CS-07_interim_community_bed_commissioning_standard_v3.docx
- ridgeway_manor_closure_report_2026-03.pdf
- bed_census_return_guidance_2021.pdf
- README_data_dictionary.md

### Final recommendation

Commission 60 interim beds in Alder for winter 2026/27 and, provisionally, 90 for winter 2027/28. The expected peak four-week averages are 2,419 (80% range 2,385 to 2,455) and 2,446 (2,400 to 2,495) against a trigger of 2,360. At the quoted rates the blocks cost USD 2,308,680 (60 beds at USD 318 a night for 121 nights) and USD 3,552,030 (60 beds at USD 318 and 30 at USD 334.50 for 122 nights).

### Step-by-step solution

1. From the weekly returns, compute occupied beds as nursing home beds minus beds available, drop returns whose certified count is far from the home's usual figure (31 entry errors) and fill each home's series between its own returns.
2. Define Alder as the 11 homes open after Ridgeway closed on 11 February 2026 and take each home's last return on or before 1 November: certified base 2,484, trigger 2,359.8.
3. Measure the Ridgeway effect: hospital and community admissions to the remaining homes (about 204 a month, March to September 2026, against about 181) and Ridgeway's own 2025 intake (about 21 a month).
4. Estimate closure profiles for Alder 2012, Corlis 2016 and Brennock 2018 against Dunlough and Ennistown and fit a curve rising from the transferred share toward the retained referral share.
5. Apply it to Ridgeway's roughly 255 residents: about 108 extra beds in autumn 2026, 125 by February 2027 and 150 by February 2028.
6. Compare winter hospital admissions to homes (about 530 a month before 2023/24 against 670, 840 and 840) and take the 2025/26 winter in Dunlough and Ennistown as the seasonal shape: a February peak about 3 per cent of beds.
7. Hold background demand flat at about 2,230 and combine it with the closure load and the season into a weekly path. Take the highest mean of four consecutive census dates inside each winter: 2,419 and 2,446.
8. Interim beds: 2,419 - 2,359.8 = 59.2, so 60; 2,446 - 2,359.8 = 86.2, so 90.
9. Cost the blocks cheapest provider first (Harrowgate up to its 60 beds, then Larchmont): USD 2,308,680 and USD 3,552,030.
10. Combine closure-profile spread, winter-peak variation and weekly noise into 80 per cent ranges and tabulate the monthly path (November 2026 2,327, February 2027 2,418, November 2027 2,361, February 2028 2,446).

### Where the runs went wrong

- The closure as a step: All 4 runs read the post-closure plateau as the new level. It understates the 2026/27 peak by about 40 beds and the 2027/28 peak by about 65, because the plateau holds only the first months of a load that is still building.
- Counting only transfers: "Ridgeway: 37 placements, not 264", one run wrote. The 37 residents who moved are the smallest part of the effect; the referral stream that kept arriving is the larger part.
- The long-run season: An all-years seasonal pattern puts the February rise at about 21 beds instead of 70 to 75, because it averages the recent surge with a decade of mild winters.
- The same answer twice: Every run gave the second winter the same or a lower peak than the first. A load that is still building should show up as a higher second winter.

### Justification

The standard fixes everything except the forecast. The closure load has to keep building: the earlier closures show the same-county share rising for two to three years, the referral stream stayed in Alder, and Ridgeway's own homes stayed flat from March to October 2026 when the season alone would have taken them down by about 75 beds. The winter peak has to be the recent one, because the hospital surge has held at about 840 a month for two winters. A base or trigger that keeps Ridgeway, or drops homes that missed a return, breaks the standard's count, and pricing every bed at USD 318 ignores that Harrowgate offers only 60.

---

## 14. Do not support the smelter throughput increase: it adds about 0.013 µg/m³ to the school's 2029 average lead, above the 0.010 limit

URL: https://project-sulfur.learn.joinhandshake.com/examples/do-not-support-the-smelter-throughput-increase

Engineering and Physical Sciences · Source apportionment with sampling bias and dust stock · Hardest

Physical & Environmental Sciences. The current model averaged 0.23 across 4 runs (0.23, 0.23, 0.23, 0.23); all 4 recommended support, with increases of 0.0020 to 0.0029 µg/m³.

### What makes this task strong

Where the weight sits: Source apportionment with two hidden dynamics. The Department's test is fixed: the 2029 increase at Hollins Elementary from a 35 percent throughput rise, against leaving the plant as it is, over the 2012 to 2025 weather years. Taken at face value the school monitor reads 0.024 to 0.032 µg/m³ since 2018, most of the lead left on furnace outage days looks like fixed background, and scaling the plant's share gives an increase of about 0.002 to 0.003, a quarter of the limit. The answer moves above the limit only once two separate dynamics are fitted.

Two decisive steps, each hard to solve: (1) The sampling calendar. Scheduled samples run on a published one-in-six-day calendar, and the plant's yard and handling dust is lower on those days. Raw make-up averages look erratic because make-ups follow storm-voided days and often fall on wet days or Sundays, so the gap only shows in a daily receptor model with wind, rain and production held: off-calendar samples read +0.20 and +0.27 on the log scale at the two fence monitors and +0.15 at the school, with no gap at the background site. Fitted as a calendar-day reduction on fugitive dust (about 62 percent), it puts the school's all-day average at 0.040 to 0.042 µg/m³ against a calendar-sample mean of about 0.027. (2) Outage-day lead is a stock, not background. The lead left at the school when the furnaces are off fell gradually after the October 2016 baghouse upgrade (outage-day means 0.029, then 0.024, then 0.023), which a fixed background cannot do. Modelled as deposited plant dust re-entrained by wind, it has a memory of about 1.2 years and grows again under higher throughput, reaching about 90 percent of its new level by 2029, which is why the third year is the test year.

Why these count as independent: The calendar effect is identified from make-up against calendar residuals at the plant sites, the stock from the shape of the outage-day series after the stack cut. Leave out the calendar term and the increase is about 0.009; hold the stock fixed and it is about 0.005 to 0.010; leave out both and it is 0.002 to 0.003, where the runs landed. Both shortcuts fit clearly worse (log error 0.173 against 0.161 without the calendar term, about 0.25 with the stock fixed). Every careful specification gives 0.0105 to 0.013.

Where the runs lost points: All 4 runs said support, with 2029 increases of +0.00258, +0.00287, +0.0020 and +0.00232 and school levels of 0.022 to 0.032 µg/m³. Three dropped the make-up samples; one noted that "make-ups are off-calendar and can be unrepresentative (e.g. 2014 school make-ups average 0.11400 vs scheduled 0.04419)" and set them aside rather than testing them. Two read the outage-day level as legacy dust that throughput does not touch ("Only the former scales"). One run got closest on the stock: it fitted a dust term that "re-equilibrates" after the baghouse with an e-folding time of about 1.31 years, then held it independent of production, so the increase only scaled the stack and a small throughput-linked share. All 4 answered the soil question well (yards within 0.5 km fell about 37 percent).

What it is an example of: An environmental impact estimate where the monitoring record understates the source on the days it is measured and the source's past emissions keep coming back, so both a sampling bias and a dynamic reservoir must be fitted before the forecast. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

Hollins Metals wants to raise its Marlow lead smelter's throughput by about 35 percent from January. The county Health Department will support the change only if it adds no more than 0.010 µg/m³ to the annual average airborne lead at Hollins Elementary in 2029, the third full year at the higher rate, compared with leaving the plant as it is. Because weather varies from year to year, the Department wants this assessed using the weather from 2012 through 2025.

Should the Department support the request, and by how much would it raise the school's annual average? Residents also want to know why yard soil lead near the plant fell by only about a fifth between 2015 and 2022 when stack emissions fell 60 percent. Please write a one-page PDF memo for the Department, with one chart of the school's annual average lead from 2012 to 2026 and your 2029 estimate with and without the increase.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- hollins_throughput_lead_memo.pdf

### Input files

Fifteen years of air and plant records around a lead smelter: 24-hour lead samples from four monitors (two fence sites, the school and a background site, with invalid samples and off-calendar make-ups), the plant's daily production and furnace status, semiannual stack tests, the nearest airport's daily weather as downloaded, paired yard soil surveys from 2015 and 2022 with distance and bearing, county child blood lead screening (CSV), a data dictionary (TXT), and PDFs of the Department's review criteria, the permit modification application, the monitoring network description and the soil survey note.

- aqs_lead_tsp_marlow_2012_2026.csv
- hollins_daily_production_2012_2026.csv
- stack_test_results_2012_2026.csv
- ghcnd_USW00014821_columbus.csv
- residential_soil_lead_surveys_2015_2022.csv
- county_child_blood_lead_screening_2014_2025.csv
- data_dictionary.txt
- county_health_review_criteria_hollins_2026.pdf
- hollins_metals_permit_modification_application_2026.pdf
- marlow_lead_monitoring_network_description.pdf
- residential_soil_lead_survey_note_2022.pdf

### Final recommendation

The Department should not support the throughput request. A 35 percent increase is expected to raise Hollins Elementary's 2029 annual average airborne lead by about 0.013 µg/m³ (0.012 to 0.014 across the 2012 to 2025 weather sequences), from about 0.041 to 0.054 µg/m³, above the 0.010 µg/m³ the Department allows.

### Step-by-step solution

1. Clean the monitor data: 3,769 rows, drop 182 invalid scheduled samples, rebuild the one-in-six-day calendar from 3 January 2012 (903 scheduled dates) and mark the 157 make-ups.
2. Prepare daily drivers for 2012 to 2026: production relative to 360 tons a day, stack rate (about 0.104 lb/hr before 15 October 2016, 0.042 after) times production, wind speed and direction, dry days, and each site's bearing and distance.
3. Fit a daily receptor model on log concentration at the three plant-oriented sites: stack, fugitive dust (production with a dry-day factor), re-entrained dust from a deposited stock with fitted memory and stack weight, and a regional constant.
4. Test the calendar: without a calendar term, make-up residuals exceed calendar residuals at every plant site but not at background. Add a calendar-day reduction on fugitive dust: about 62 percent, and the fit improves (log error 0.173 to 0.161).
5. Apportion the school for 2024 to 2026: fugitive 0.021, re-entrained 0.018, regional 0.002 µg/m³, about 0.041 all-day against a calendar-sample mean of about 0.027.
6. Confirm the stock: outage-day school means 0.029 (2012 to 2016), 0.024 (2017 to 2018), 0.023 (since 2019); memory about 1.2 years; holding it fixed fits much worse.
7. Replay 2027 to 2029 over the 12 consecutive three-year weather sequences from 2012 to 2025, with production as is and times 1.35, starting the stock at its end-2026 level.
8. Read 2029: about 0.041 without and 0.054 with the increase, an increase of 0.013 (0.012 to 0.014 by sequence). Compare with 0.010: do not support.
9. From the 45 paired yards, compute the 2015 to 2022 soil fall: median 20 percent; 37, 17 and 7 percent within 0.5 km, at 0.5 to 2 km and beyond 2 km.
10. Draw one chart of the school's annual means 2012 to 2026 with both 2029 estimates and write the one-page memo.

### Where the runs went wrong

- Discarding the make-ups: Off-calendar samples look like noise in raw averages because they follow storms and fall on wet days or Sundays. Three runs dropped them; only a model that holds weather and production shows the plant runs cleaner on the published days.
- Outage days as background: The lead left when the furnaces are off looks like a floor the permit cannot change. Two runs scaled only the operating share and got +0.0020 and +0.00258.
- Finding the decay but not the feed: One run fitted the stock's 1.3-year adjustment after the baghouse but treated it as legacy dust, so higher throughput never refilled it.
- Scaling the monitor mean: Thirty-five percent of the school's scheduled-sample mean, or of its operating share, lands under the limit for both reasons at once.

### Justification

The data force both modelling choices. The make-up gap appears at every plant-oriented site and not at background, so it is an emissions effect on calendar days, not a sampler artefact. The outage-day level fell gradually after the stack cut rather than in a step, which only a stock can produce. Every careful specification (shared or separate wind patterns for stack and fugitive dust, graded wetness, unweighted deposition, a somewhat longer stock memory, a school-only fit) gives 0.0105 to 0.013, all above 0.010. The soil answer follows from the same picture: the baghouse treats only the stack, yard and handling dust kept depositing, and soil holds decades of older lead, so yards fell about a fifth, most near the plant.

---

## 15. Pay only the two 2024 transition claims, NOK 716 million once: both 2024 losses clear the 3.0% outside-trust bar and neither 2025 claim does

URL: https://project-sulfur.learn.joinhandshake.com/examples/pay-only-the-two-2024-transition-claims

Biomedical and Health Sciences · Difference-in-differences costing against untreated trusts with a placebo bar · Hardest

Healthcare Delivery & Health Economics. The current model averaged 0.57 across 4 runs (0.47, 0.79, 0.47, 0.54) and a second model averaged 0.53 across 4 (0.49, 0.65, 0.65, 0.34); the 8 runs proposed one-off settlements from NOK 0 to 809 million, and only one recognized both 2024 claims in full and neither 2025 claim.

### What makes this task strong

Where the weight sits: Measurement. Two hospital trusts claim four deficits (NOK 1,470 million) as the cost of switching to a new patient record system. A deficit is the wrong measure: it carries pensions, grants, capital costs and the system's license fees, and 2025 moved every trust's accounts (pensions at the 16 outside trusts rose 94%, grants 23%). The solver has to build what each trust would have earned and spent without the switch, from trusts that did not switch, and then decide which gaps stand out from the normal drift between trusts.

Three independent hard results: (1) The 2024 cost of the switch. Activity income below its expected path (lines I01 to I04), wages excluding pensions above it (K05) and bought-in care above it (K02, K03), each path being the trust's own 2022-2023 average grown at the geometric-mean rate of the outside trusts. Møre og Romsdal comes to NOK 500 million (5.8% of revenue) and Nord-Trøndelag to NOK 216 million (4.9%). Running the same calculation on each outside trust against the other 15 gives a 2024 high of 2.7% (Sørlandet) and a 2024-2025 high of 3.0% (Akershus, 2025), so both claimants rank 1 of 17. (2) The seven-week objection. Nord-Trøndelag went live on November 9, yet its wage bill rose 13.3% in 2024 against 6.4% at the outside trusts. A 6.9-point annual excess cannot come from 53 days (14.5% of the year): wages in those weeks would have to run about 48% above normal. The cost was carried before go-live, in training and double staffing, so the claim is not prorated. (3) The 2025 claims. Møre og Romsdal's cost of the switch falls to NOK 8 million (0.1%, rank 10): income is still NOK 183 million short, but wages are NOK 169 million under the path. Its NOK 539 million deficit is mostly capital: depreciation plus financial expenses rose from NOK 277 to 658 million (+381, 71% of the deficit) as land and buildings went from NOK 2.6 billion (2019) to 9.9 billion. Nord-Trøndelag's NOK 90 million (1.8%) ranks 4 of 17, behind three outside trusts that changed nothing (3.0%, 2.3%, 1.9%), so it cannot be told apart from ordinary drift.

Why these count as independent: One run valued Møre og Romsdal's 2024 loss on a counterfactual and paid nothing for 2025, but cut Nord-Trøndelag's 2024 claim to 53/366 of its residual (NOK 18.6 million): results 1 and 3 without result 2. A second-model run refused to prorate and recognized both 2024 claims, then paid NOK 35 million for Nord-Trøndelag 2025 while calling it "inside ordinary donor-placebo variation": result 2 without result 3. Another second-model run argued against calendar proration as having "no causal basis" yet paid nothing at all, because it judged the counterfactual "not stable enough": result 2 without result 1. The three use different evidence: a line-by-line counterfactual, the timing of a wage rise, and a deficit bridge with a placebo comparison.

Why other methods do not change the call: Paying the deficits is excluded by the prompt, which limits the arrangement to lost productivity and puts license and running costs in the ordinary budget. Other bases and averages keep the call: a 2023-only base gives 6.0% and 5.1% in 2024 against a 2.4% bar, a 2021-2023 base 6.3% and 4.9% against 3.3%, and the median of the outside trusts 6.0% and 5.1% against 2.6%. Across 108 versions of the calculation the 2024 amounts run NOK 340-625 million and 162-240 million, always above the bar. A wage-bill-only measure drops Møre og Romsdal 2024 to NOK 143 million (1.7%), under the bar, but it ignores lost output, which is most of that trust's loss (NOK 274 of 500 million). A 2018-2019 base flips both 2024 claims to rank 3, but it reaches five years back across COVID, against the usual practice of measuring from the years just before the change. A second route, wage cost per unit of activity (bed-days plus 0.2 outpatient consultations) against each trust's 2015-2019 position, puts both claimants first in 2024 (+9.9 and +9.5 log points) and 6th of 17 in 2025. The thinnest step is Nord-Trøndelag 2025. Its rejection rests on standard placebo inference (an estimate that untreated trusts exceed in the same year is not attributed to the switch), the figure is positive in every version (NOK 39-113 million), and on a 2023-only base it sits only 0.2 to 0.3 points under the outside trusts (2.1% against a 2.3% high in 2025 and a 2.4% bar). The data and the second route support rejecting it, but it is a judgment, not a certainty.

Where the runs lost points: The best run (0.79) paid NOK 538 million: 366 and 172 million for 2024 and nothing for 2025, where it called Nord-Trøndelag's residual "innenfor modellstøy" (within model noise). It priced wages only, so its Nord-Trøndelag 2025 figure (NOK 21 million) fell below the accepted range, and it did not show where the claimants' shares sat against the outside trusts' range. One run (0.54) prorated Nord-Trøndelag to NOK 18.6 million for a NOK 282 million total. One (0.47) paid NOK 443.7 million, prorating 2024 by live days and paying both 2025 claims (57.2 and 30.2 million) as a planning allowance, reasoning that "seven weeks cannot carry a whole year". One (0.47) paid NOK 559 million, capping Nord-Trøndelag 2024 at a St. Olavs partial-year benchmark (98.7 million) and adding 31.8 million for 2025. The second model's runs paid NOK 0, 332, 796 and 809 million; the two highest paid all four claim-years as capped provisions.

What it is an example of: A difference-in-differences costing where the comparison group sets both the expected path and the bar for what counts, a timing objection has to be answered from annual data, and a deficit has to be taken apart rather than paid. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

Helse Møre og Romsdal and Helse Nord-Trøndelag have put in their final claims under the Helseplattformen transition arrangement, which Helse Midt-Norge is closing with the 2027 budget. Both went live in 2024, Møre og Romsdal on April 27 and Nord-Trøndelag on November 9, and both have run a deficit in each year since: NOK 554 million and then 539 million at Møre og Romsdal, 219 million and then 158 million at Nord-Trøndelag. They want all four deficits covered as transition losses, and a transition line kept in 2027 on the grounds that the losses are still running. They also point to St. Olavs, which went live in November 2022, took two years to get back into the black and isn't claiming anything.

The arrangement was only ever meant to cover the productivity a trust lost while its staff learned the system and worked more slowly. The system's own license and running costs go through the ordinary budget and aren't part of it.

There is a split in our own controllers. Some would pay it all and close the book, because two straight years of deficits that began the year the system arrived are hard to argue with. Others would doubt Nord-Trøndelag's 2024 claim in particular, since the trust was only live for the last seven weeks of that year.

What I need is a figure for each of the two trusts in each year that we can defend as the cost of the switch itself, and from that what goes into the 2027 budget, as a one-off settlement and as any continuing line. SSB's 2025 figures are out, and the extracts attached run through last year.

The board gets a short note with the recommendation and the reasoning behind it. Our analysts will want the trust-by-year workings in a file they can rerun, and a chart would help when the two finance directors come back at us, which they will. Whatever we tell them has to survive that.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- HMN_board_note_HP_transition_claims.docx
- HP_transition_claims_workings.xlsx
- HP_transition_claims_chart.png

### Input files

Statistics Norway extracts for the specialist health trusts as a star schema: revenue and expenses by trust, service and accounting line in current and constant prices (table 14022), balance sheets (07433), activity, capacity and occupancy (13942), contracted man-years by occupation (13953) and ambulance services (09556), all running to 2025, with dimension tables for the trusts and regions, accounting lines, balance groups, occupations, service types, measures and ambulance activities (all CSV), plus a Statistics Norway report on labour input in health and care (PDF).

- fact_14022_expenses_revenues.csv
- fact_07433_balance_sheet.csv
- fact_13942_activity_capacity_occupancy.csv
- fact_13953_man_years_by_occupation.csv
- fact_09556_ambulance_service.csv
- dim_health_region_trust.csv
- dim_revenue_expense_item.csv
- dim_balance_account_group.csv
- dim_contents_measure.csv
- dim_occupation.csv
- dim_type_of_service.csv
- dim_ambulance_activity.csv
- ssb_rapporter_2023_03_arbeidsinnsats_helse_omsorg.pdf

### Final recommendation

Recognize Møre og Romsdal's 2024 claim at NOK 500 million and Nord-Trøndelag's at NOK 216 million, a one-off settlement of NOK 716 million in the 2027 budget. Recognize neither 2025 claim (NOK 539 million and 158 million) and keep no continuing transition line (NOK 0). Møre og Romsdal's higher capital costs belong in the ordinary budget.

### Step-by-step solution

1. From table 14022 (all services, current prices), build a panel of the 19 general hospital trusts for 2015 to 2025: the 16 outside Helse Midt-Norge, the two claimants and St. Olavs. Reproduce the claims from the net result (R01): Møre og Romsdal -554 and -539 million, Nord-Trøndelag -219 and -158 million.
2. Define the cost of the switch as activity income below the path (I01 to I04), wages excluding pensions above the path (K05) and bought-in care above the path (K02, K03). Leave out grants (I05), pensions (K06), depreciation (K07), financial expenses (R03), other operating costs (K99, where the license and running costs sit) and medicines (K01).
3. For each line, take the trust's 2022-2023 average and grow it each year at the geometric mean of the outside trusts' ratio of that line to their own 2022-2023 average. Measure each outside trust against the other 15 and leave St. Olavs out of the comparison group. Sum the line gaps and divide by total revenue (I00).
4. Set the bar at the highest outside share in 2024 or 2025: 3.0% (Akershus, 2025). The 2024 high is 2.7% (Sørlandet).
5. Test 2024. Møre og Romsdal: NOK 500 million, 5.8%, rank 1 of 17 (274 income, 143 wages, 83 bought-in care). Nord-Trøndelag: NOK 216 million, 4.9%, rank 1 (50 income, 131 wages, 36 care).
6. Answer the seven-week objection: Nord-Trøndelag's K05 went from 2,303 to 2,610 million (+13.3%) against +6.4% for the outside trusts summed. That excess cannot fit in 53 days, so the cost was carried before go-live and the full-year figure stands.
7. Test 2025. Møre og Romsdal: NOK 8 million, 0.1%, rank 10. Nord-Trøndelag: NOK 90 million, 1.8%, rank 4, with Akershus (3.0%), Sørlandet (2.3%) and Telemark (1.9%) above it. Neither clears the bar.
8. Bridge Møre og Romsdal's 2025 deficit: depreciation 237 to 385 million and financial expenses 40 to 273 million, together +381 million, 71% of the 539 million deficit. Land and buildings stood at 2,608 million in 2019 and 9,854 million in 2025. Nord-Trøndelag's capital costs rose 5 million. Pensions doubled at both (779 to 1,564 million and 389 to 743 million), as at the outside trusts.
9. Test the St. Olavs precedent on the same measure from a 2021 base, income and wages only: 3.1% in 2022 and 2.1% in 2023 against outside highs of 1.2% and 1.4%, then 0.5% in 2024. Its second year stood out, and neither claimant's does.
10. Check robustness: other base windows, averaging methods and line definitions (108 versions) keep both 2024 claims above the bar and both 2025 claims below it. Cross-check by wage cost per unit of activity: both claimants first in 2024, 6th of 17 in 2025.
11. Decide: a NOK 716 million one-off, nothing for 2025, no continuing line. Deliver the note, a live-formula workbook and a chart of each claimant's share against the outside range and the bar.

### Where the runs went wrong

- Paying every claim-year: Two runs set capped provisions that paid all four claim-years (NOK 796 and 809 million), and the claimants ask for the full NOK 1,470 million of deficits. A deficit reading pays pensions and capital costs that the arrangement excludes, and a residual paid in every year ignores whether it stands out from trusts that did not switch.
- Prorating to live days: Three runs cut or capped Nord-Trøndelag 2024 (to NOK 18.6, 36.2 and 98.7 million). The annual wage excess shows the cost came before November, and the prompt covers the time staff spent learning the system.
- Paying the point estimate: Five of the 8 runs paid some 2025 amount. A positive estimate that three untreated trusts exceed the same year is not evidence of a switch cost.
- Wages only: Pricing labour without lost activity income understates Møre og Romsdal, whose main channel was income not earned (NOK 274 of 500 million), and can push it under the bar.
- Taking St. Olavs' red ink at face value: Two years of deficits is a deficit reading. On the cost measure, its second year stood out above every outside trust, which is exactly what the claimants' 2025 figures do not do.

### Justification

Only a comparison with trusts that did not switch separates the switch from what happened to everyone. Against that comparison, both 2024 claims stand well clear of any outside trust in any version of the calculation, and the activity-based second route agrees. Nord-Trøndelag's 2024 loss is a full-year cost because its wages rose before go-live. In 2025 Møre og Romsdal's deficit is unchanged but its cost of the switch is gone, because the deficit is now depreciation and interest on new buildings. Nord-Trøndelag's 2025 figure sits inside the range of trusts that changed nothing. That last call is a judgment on standard placebo inference, with a narrow margin on a one-year base, and the note should say so.

---

## 16. Fund one pilot in Burnaby, not five teams: on a comparable basis the 2025 clearance shortfall is 4,381, and its 99% lower bound of 3,215 falls short of 3,600

URL: https://project-sulfur.learn.joinhandshake.com/examples/fund-a-burnaby-pilot-not-five-teams

Economics and Quantitative Social Science · Threshold test on administrative counts with a reporting change and overdispersion · Hardest

Criminology & Justice. The current model averaged 0.49 across 4 runs (0.30, 0.49, 0.40, 0.77) and a second model averaged 0.455 across 4 (0.34, 0.42, 0.52, 0.54); 6 of the 8 runs funded five teams on the published clearance rate, and no run paired Burnaby with Richmond as its nearest alternative.

### What makes this task strong

Where the weight sits: Measurement and uncertainty behind a funding bar. The board needs 99% confidence that 2025 clearances fell at least 3,600 short of 2019 performance. The point estimate clears 3,600 on every reading. The call turns on what the shortfall is measured against and how far it could move by chance, and then on which jurisdiction shows a fall that is real in two separate periods.

Three independent hard results: (1) Comparable basis. The published clearance rate divides clearances by founded incidents only. The unfounded share of violent reports fell every year, from 12.4% in 2019 to 8.3% in 2025, and the publisher's note 59 says the founded and unfounded classification changes are "phased in over time starting with the reporting of 2019 data". Reports once closed as unfounded now enter as founded and uncleared, which lowers the published rate with no change in police work. Across the 63 jurisdictions with 200 or more incidents, each point of fall in the unfounded share went with about half a point of fall in the published rate and none once every report is counted. Re-basing on founded plus unfounded reports takes the shortfall from 6,152 to 4,381. (2) Uncertainty beyond counting noise. Counting noise alone gives a standard error of 280 and a lower bound of 3,729, which clears the bar. Replaying the same calculation between adjacent years since 2019 shows small jurisdictions moving as counting noise predicts and the largest about twice as far, an extra spread of about 6.7% of a jurisdiction's expected clearances. With it the standard error is 501 and the bound 3,215. (3) The pilot. Among the 20 jurisdictions with 1,000 or more violent incidents in 2025 (Surrey's two operators combined), each gets an evidence score, its shortfall over its standard error on the comparable basis, for 2025 and separately for 2023-2024, ranked by the weaker of the two. Burnaby scores 3.79 and 3.78. Richmond scores 3.94 but only 2.77 in 2023-2024. Surrey has the largest loss (439 and 902) but scores 1.96.

Why these count as independent: Each of the first two flips the funding call by itself: the comparable basis with counting noise passes (3,729), and the extra spread on the published measure passes (4,995). One run computed the all-reports shortfall (4,349), kept counting noise and funded five teams. Another fitted a dispersion factor of 2.0 on the published measure, got 5,046 and also funded five. The pilot is separate work. Two runs that missed both provincial results still picked Burnaby with a weaker-period rule, and a solver with both provincial results can rank by raw shortfall and pick Surrey. The uncertainty model also moves the runner-up: with counting noise only, Surrey is second, not Richmond.

Why other methods do not change the call: "Comparable basis" is not defined in a sentence. The pin is that phrase, which adds something beyond the offence and jurisdiction standardisation already spelled out in the same sentence, together with notes 59 and 65 and the unfounded-share check above. Note 65 is about 2019 against earlier years and note 59 does not name 2025, so the published measure is ruled out by reading plus data, not by a definition. Counting noise only is ruled out by the adjacent-year record. Every reasonable estimate of the extra spread keeps the bound at about 3,077 to 3,584; the call needs the shortfall's standard error above 336, and the golden's extra variance is about five times what that takes. Offence families (3,442), no province-wide fallback (3,127) and binomial counting (3,356) all stay below 3,600. For the pilot, Burnaby is first in all 16 set-up and uncertainty combinations (narrowest margin 0.35). With its 2023 unfounded assault spike reset to its usual level it stays ahead, about 3.1 against Richmond's 2.8, but on a pooled 2023-2025 view with the spike reset the lead is only about 0.13. Passing both windows and then ranking on 2025 alone picks Richmond (3.94 against 3.79); the prompt's "strongest defensible evidence of sustained deterioration" points to the weaker period.

Where the runs lost points: Six runs funded five teams on bounds of 5,046 to 5,709 from the published measure. Three second-model runs used counting noise (standard errors 289 to 294). The fourth fitted a dispersion of 2.0 and still passed on the published measure. One of them computed the all-reports figure and set it aside: "Including unfounded allegations ... gives a shortfall of 4,348.75 and a 99% lower bound of 3,689.27: it also passes, but narrowly." Another found that a jurisdiction-level bound fails (3,557.8) and called it "not the primary interval". Two current-model runs reached "not met" with jurisdiction-cluster standard errors of about 1,060 to 1,090 on the published measure (one also dropping child luring), landing at 3,573 and 3,597, a few clearances under the bar. The best run (0.77) also reported the all-reports shortfall (4,371) with the unfounded share falling 12.42% to 8.25%, but chose Richmond with Burnaby as runner-up. Three runs named Burnaby as pilot or contingency; their nearest alternatives were Surrey or Kelowna.

What it is an example of: A threshold decision on administrative counts where a reporting-standard change and the jurisdiction-level spread each flip the answer, followed by a ranking that has to hold in two separate periods. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

I'm preparing British Columbia's first 2027 investment in violent-crime investigations. The board must decide whether to fund five jurisdictional teams now or begin with one pilot. Funding all five requires at least 99% confidence that the 2025 caseload had 3,600 or more fewer recorded clearances across all British Columbia police jurisdictions than expected if each had maintained its 2019 clearance performance across all reported violent offences, measured on a comparable basis. where a jurisdiction has no 2019 record for an offence, its expected performance is the province's 2019 performance for that offence.

Using the attached records, determine whether that threshold is met. If not, recommend the single police jurisdiction with the strongest defensible evidence of sustained deterioration, rather than simply the largest numerical shortfall. The recommendation must hold for 2025 and independently for 2023-2024. When choosing the pilot, consider only jurisdictions handling at least 1,000 violent incidents annually, and treat areas that changed police operators as continuing jurisdictions. Identify the nearest alternative, explain the difference, and assess what could change the decision.

Please provide a sign-off briefing note of no more than two pages, supported by an Excel workbook finance staff can audit. Cover the scale and uncertainty of the provincial shortfall in 2025 and any limitations material to funding. Use only the supplied records.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- clearance_briefing_note.docx
- clearance_workbook.xlsx

### Input files

Real Statistics Canada police-reported crime data for British Columbia. Six files give every police service's violent-crime counts by detailed violation from 2015 to 2025: actual (founded) incidents, unfounded incidents, clearances by charge and otherwise, and persons charged. Alongside them are metropolitan-area violent series, the crime severity index, homicide victims by metropolitan area and adult court elapsed times, none of which measures police clearance performance. Five table metadata files carry the violation hierarchy and the publisher's footnotes, including the founded and unfounded definition change and a classification note on Burnaby's unfounded level 1 assaults. Two release PDFs cover police-reported crime in 2025 and the court survey for 2024/2025.

- bc_police_services_violent_2015_2016.csv
- bc_police_services_violent_2017_2018.csv
- bc_police_services_violent_2019_2020.csv
- bc_police_services_violent_2021_2022.csv
- bc_police_services_violent_2023_2024.csv
- bc_police_services_violent_2025.csv
- bc_metropolitan_areas_violent_2015_2025.csv
- crime_severity_index_2015_2025.csv
- homicide_victims_metropolitan_areas.csv
- bc_adult_court_case_elapsed_time.csv
- 35100026_MetaData.csv
- 35100029_MetaData.csv
- 35100071_MetaData.csv
- 35100177_MetaData.csv
- 35100184_MetaData.csv
- dq260722a-eng.pdf
- dq261001d-eng.pdf

### Final recommendation

Do not fund five teams now. On a comparable basis, with every report counted whether founded or unfounded, the 2025 provincial shortfall is 4,381 clearances, but its one-sided 99% lower bound is 3,215, below the 3,600 bar (standard error 501). Fund one pilot team in Burnaby (weaker score 3.78) and hold the other four positions. Richmond (2.77) is the nearest alternative: its 2025 evidence is slightly stronger, but its 2023-2024 evidence is much weaker.

### Step-by-step solution

1. Read the six police-service files, treating .. and x as missing. Keep the 70 lowest-level violent violations so subtotals are not counted twice: 87,180 incidents and 32,047 clearances in 2025, 35 and 27 short of the published totals (disclose the gap).
2. Treat operator changes as continuing jurisdictions: combine the Surrey RCMP detachment, the Surrey Police Service and the child-exploitation unit files reported under Surrey; add Esquimalt Division to Victoria; merge the split Duncan and Oliver codes.
3. For each jurisdiction and violation, expected clearances are 2025 incidents times the jurisdiction's own 2019 rate, or the province's 2019 rate where it has no 2019 record. Summed with improvements netting off, the published measure gives 6,152, against 6,788 from one provincial rate (an offence-mix effect of 636).
4. Check comparability. The unfounded share of violent reports falls every year, from 12.4% in 2019 to 8.3% in 2025. Across jurisdictions, the fall predicts the change in the published rate (slope about 0.5) but not the change with every report counted (about 0).
5. Re-base: rate = cleared / (founded + unfounded), applied to 2025 founded plus unfounded reports. Shortfall 4,381, so reclassification accounts for 1,771.
6. Counting-noise variance per cell (2025 clearances plus the uncertainty in the 2019 rate) gives a standard error of 280 and a lower bound of 3,729.
7. Repeat the calculation between each pair of adjacent years from 2019 to 2025 for jurisdictions with 200 or more incidents. Large jurisdictions move about twice as far as counting noise predicts. Add an extra variance of 0.004457 times each jurisdiction's expected clearances squared: standard error 501.
8. One-sided 99% bound: 4,381 less 2.326 times 501 is 3,215. Not met. Counting noise alone (3,729) and the published measure with the extra spread (4,995) would both wrongly pass.
9. Test set-ups: offence families 3,442, no province-wide fallback 3,127, binomial counting 3,356, all below 3,600.
10. Score the 20 territorial jurisdictions with 1,000 or more incidents in 2025: shortfall over its standard error on the comparable basis, with the same extra variance, for 2025 and for 2023-2024. Rank by the weaker: Burnaby 3.78, Richmond 2.77, Surrey 1.96, Mission 1.86, Kelowna 1.04.
11. Check the pick: first in all 16 combinations; with Burnaby's 2023 unfounded level 1 assault count (533) reset to its usual level (121), about 3.1 against Richmond's 2.8.
12. Write the two-page note and a workbook whose cells trace expected clearances, shortfalls, standard error and bound to the input counts.

### Where the runs went wrong

- Published rate taken as comparable: Six runs read "comparable basis" as standardising offence mix and continuing jurisdictions only. Those are already spelled out in the same sentence, and the unfounded share fell by a third over the period.
- Counting noise as the whole uncertainty: On the comparable basis this gives 3,729 and funds five teams. A cell-level dispersion check, dominated by tiny cells, looks fine; the excess only shows when whole jurisdictions are compared year to year.
- Right call, borrowed reason: Two runs reached "not met" with a jurisdiction-cluster interval that treats the province's police services as a random sample. Its standard error of about 1,060 to 1,090 is about twice what the adjacent-year record supports, and on the published measure it misses the bar by only a few clearances.
- One window carrying the pick: Ranking on 2025 alone favours Richmond or Mission, and the largest raw loss favours Surrey. Only the weaker of the two periods separates sustained from recent deterioration.
- Thin second-place margin: Burnaby's 2022-2023 unfounded assault spike matters. The pick survives resetting it, but on a pooled 2023-2025 view the lead over Richmond drops to about 0.13, so the note should say a revised return triggers a re-run.

### Justification

The published rate is falling partly because fewer violent reports are closed as unfounded. That shows in every year of the provincial record and across jurisdictions, and the publisher says the classification change is still being phased in. Counting every report removes it and takes the shortfall from 6,152 to 4,381. The bar then turns on uncertainty. Counting noise treats every jurisdiction-violation cell as independent, but whole jurisdictions move together from year to year about twice as far as that predicts, which the adjacent-year replays show directly. Allowing for that puts the bound at 3,215, and no reasonable estimate of the spread lifts it above 3,600. For the pilot, the prompt asks for sustained deterioration that holds in 2025 and independently in 2023-2024, so the weaker period decides. Mission's fall is recent (4.27 in 2025, 1.86 before). Kelowna's published loss of 501 shrinks to 229 once every report is counted, because its unfounded share fell from 28.8% to 12.5%. Surrey's loss is the largest, but about two standard errors for its size. The records hold no staffing or cost data, so the case is about recorded clearance performance, not how many clearances a team would recover.

---

## 17. The listed birds are still declining, not holding: with each observer held fixed on each route, the typical bird stands at 0.911 of its 2015-2019 level

URL: https://project-sulfur.learn.joinhandshake.com/examples/listed-birds-still-declining-observers-held-fixed

Other · Survey trend with observer and route turnover · Hardest

General Statistics & Data Science. The current model averaged 0.53 across 4 runs (0.44, 0.38, 0.68, 0.61) and a second model averaged 0.54 across 4 (0.59, 0.55, 0.48, 0.54); 7 of the 8 runs called the birds holding and one called a rebound, all from comparisons that held the route fixed but not the observer.

### What makes this task strong

Where the weight sits: Modeling a monitoring survey. The question is whether bird counts changed, so the comparison has to hold fixed both where and by whom the birds were counted. Pooling every run says rebound (1.160). Comparing each route with itself says holding (0.995). Only comparing each observer with their own runs on a route gives the true call, still declining at 0.911.

Three independent hard results: (1) The trend call. Eight routes that ran before the 2020 gap have no standard run since, and they carried 19.3% of the 2015-2019 runs. On the 30 routes run in both periods, 24 ran a different number of times in each period, and 29 of the 115 later runs were by an observer new to the route. A conditional Poisson fit within the 24 route and observer pairs seen in both periods, combined over the 14 tracked birds by geometric mean, gives 0.911 (90% range from resampling whole routes 0.822 to 1.009). That is below the 0.97 line, and the range rules out a 5% rebound. Holding the observer fixed lowers 10 of the 14 birds: Kentucky Warbler goes from 1.160 to 0.903 and Prairie Warbler from 1.156 to 0.903. (2) The ITIS crosswalk. Five of the plan's 80 bird names now belong to a different bird. Following ITIS synonym links literally sends Vermivora pinus (the plan's Blue-winged Warbler) to Pine Warbler, and leaves Tyto alba, Circus cyaneus and Charadrius alexandrinus on Old World species. The plan's common name has to settle each one: Vermivora cyanoptera, Tyto furcata, Circus hudsonius, Charadrius nivosus, and Troglodytes hiemalis for Winter Wren through the survey's own species list. (3) The clearly-declining set. The test has to be one-sided on the post-gap change, carry the dependence between birds counted on the same route, and hold the family-wise error at 10% across 14 birds. Holm's step-down on route-resampled p-values gives cuts of 0.0071 and then 0.0077. Chimney Swift passes (0.676, p 0.0006). Northern Bobwhite (0.557, p about 0.011) sits at the edge, so naming it alongside Chimney Swift, with the test stated, is also accepted.

Why these count as independent: Every run from the second model keyed all five changed names correctly and still missed the observer step. Following the synonym chain to Pine Warbler is a separate mistake: in the one run that made it, that bird entered as a 15th tracked species and tipped the call to rebound. Three of the current model's runs named Chimney Swift with Bobwhite under a family-wise rule while missing the observer step. The second model's runs show the test can also go wrong by itself: none named a bird on the post-gap change, and three moved the question to 2010-2025 trends. The crosswalk and the test use different files and different methods. The 2026 forecast (0.802) depends on the same observer adjustment, so it supports result 1 rather than counting on its own: an index that ignores observers gives 0.904, with a range up to 1.086.

Why other methods do not change the call: Comparing a route with itself whoever ran it (0.995, or 1.026 as plain route means) ignores observer change. Breeding Bird Survey trend analysis treats observer change as a known bias that has to be modeled (Sauer, Peterjohn & Link 1994; Link & Sauer 2002). It is also not the smaller route set that moves the figure: on the 24 routes that have an observer in both periods, the route-only comparison still gives 0.985. Pooling every run (1.160) mixes in route turnover. Other readings that keep the observer fixed also stay below the line: 0.947 as a plain average of observer-pair means and 0.860 on an observer-adjusted annual index. So do the hierarchical forms with random observer-route effects and a first-year observer term that the survey's own trend models use. One variant lands just above the line: routes fixed, observer levels treated as random, and no first-year term. It is not the standard form, and it assumes observer levels are unrelated to the period, which a check on these data rejects. Leaving out any one route keeps the figure at 0.883 to 0.933, leaving out any one bird keeps it at 0.882 to 0.946, and route cut-offs of 8, 12 and 15 give 0.911, 0.905 and 0.881.

Where the runs lost points: No run computed an observer-adjusted figure. The current model's runs reported 0.972, 0.975 and 0.995, all holding. The fourth (0.38) reported 1.053, a rebound, because it had keyed the plan's Blue-winged Warbler to Pine Warbler. One run listed "observer turnover (16 of 30 shared routes changed observer sets)" among its caveats and adjusted nothing. All four second-model runs reported 1.026 from equal-weight route means, and one gave "year mix, observer turnover and roadside detectability" as limitations. Several runs set aside the 16% pooled rise as an effect of route mix, which was right. For 2026, only one run landed in the 0.78 to 0.87 band (0.855). The rest projected from route-only indices (0.88 to 0.96 against 2015-2019) or quoted against 2010. All four current-model runs left Barn Owl on Tyto alba.

What it is an example of: A survey trend task where getting the call right means separating real change from changes in who counted and where, with a taxonomic crosswalk and a family-wise test that can each go wrong on their own. Read it as a difficulty profile, not a template to copy.

### Prompt

STAKEHOLDER ASK

We're moving the bird chapter of Tennessee's wildlife action plan onto ITIS. Every bird on the 2015 plan's list, as named in the plan, needs to be matched to one ITIS species.

The chapter must say whether the birds have rebounded since the Breeding Bird Survey's 2020 gap, are holding steady, or are still declining. For listed birds seen on ten or more survey routes in both 2015-2019 and 2021-2025, combine their changes using a geometric mean. Classify the typical bird as rebounding if it is up at least 5% relative to 2015-2019, still declining if it is down at least 3%, or holding if it falls between those thresholds.

Identify the tracked birds that are clearly declining, keeping the chance of wrongly naming any of them at 10%. Also estimate where the typical bird would be in 2026 if its trend since 2010 continues, with a 90% range, and show how that approach would have performed for 2010-2014.

The data team needs the ITIS-keyed list as a CSV and a Python script to rebuild it next year. The committee needs a one-page memo with the conclusion, how sure we are, and the evidence behind it.

### Deliverables

Every file is prescribed by name. Nothing is optional, and no single file carries the whole answer.

- tn_swap_birds_itis.csv
- tn_swap_bird_table.py
- bird_chapter_rebound_memo.docx

### Input files

Three real public sources. The first is Tennessee's wildlife action plan species lists across all taxa, with 1,483 rows from the 2015 plan and 664 from 2005, each with the plan's scientific name, an edited copy and the common name. The second is an ITIS extract for birds: taxonomic units, synonym links, English names, US jurisdiction, hierarchy, authors, references and rank types. The third is the Breeding Bird Survey release for 1966-2025: Tennessee counts (130,763 rows), the run table with observer, protocol and run type (2,271 Tennessee runs, none in 2020), routes, the species list, the dataset metadata and the run-type definitions.

- swap/source_data_Tennessee.csv
- itis/itis_aves_taxonomic_units.csv
- itis/itis_aves_synonym_links.csv
- itis/itis_aves_vernaculars.csv
- itis/itis_aves_jurisdiction.csv
- itis/itis_aves_hierarchy.csv
- itis/itis_aves_taxon_authors.csv
- itis/itis_aves_reference_links.csv
- itis/itis_animalia_rank_types.csv
- bbs/Tenness.csv
- bbs/Weather.csv
- bbs/Routes.csv
- bbs/SpeciesList.csv
- bbs/North American Breeding Bird Survey Dataset (1966-2025).xml
- bbs/RunType.pdf

### Final recommendation

Still declining. With each observer compared only with their own runs on each route, the typical tracked listed bird stands at 0.911 of its 2015-2019 level in 2021-2025 (90% range 0.822 to 1.009). That rules out a 5% rebound but not a flat result. Chimney Swift (0.676, range 0.584 to 0.802) is the only bird clearly down, and Northern Bobwhite (0.557) sits at the edge of the test. If the trend since 2010 continues, 2026 lands at 0.802 of 2015-2019 (0.706 to 0.910).

### Step-by-step solution

1. Take the 1,483 rows of the 2015 plan. Resolve each bird to one ITIS species: first the exact valid name, then an older combination through the synonym links, then a spelling slip within the genus, checking the plan's common name against ITIS English names each time.
2. Where the scientific and common names point at different birds, let the plan's common name decide. This keys Vermivora pinus to Vermivora cyanoptera (950011), Tyto alba to Tyto furcata (1063228), Circus cyaneus to Circus hudsonius (1253654), Charadrius alexandrinus to Charadrius nivosus (824030), and Winter Wren to Troglodytes hiemalis. Fold the Piping Plover and Interior Least Tern subspecies into their species. The result is 80 species: 58 by valid name, 17 by older name or spelling, 5 whose name now means another bird.
3. Resolve every survey species code to ITIS the same way, leaving out unidentified groups and hybrids. Keep Tennessee standard runs only (protocol 101, run type 1): 140 in 2015-2019 and 116 in 2021-2025.
4. Track the listed birds seen on at least 10 routes in each period: 14 birds.
5. Check what changed between the periods. Eight routes have no standard run since the gap (19.3% of the earlier runs, five in the Highland Rim stratum). On the 30 shared routes, 24 ran a different number of times, 6 have no observer in both periods, and 29 of the 115 later runs were by an observer new to the route.
6. For each bird, fit a conditional Poisson change within each of the 24 route and observer pairs seen in both periods. Take the geometric mean over the 14 birds: 0.911.
7. Resample whole routes 10,000 times, carrying every observer pair on each route: 90% range 0.822 to 1.009. Classify: 0.911 is at or below 0.97, so still declining.
8. Run the comparisons: pooled 1.160 (1.055 on the 30 shared routes, 1.049 within pairs), route only 0.995 (0.985 on the 24 routes with a common observer), plain pair means 0.947. Leave out each route and each bird in turn, and vary the route cut-off.
9. Name the clearly declining birds with Holm's step-down on one-sided route-resampled p-values at a 10% family rate: Chimney Swift (p 0.0006) passes the 0.0071 cut, and Northern Bobwhite (p about 0.011) misses the 0.0077 cut.
10. Build an annual index for each bird, with season effects and a level for each route and observer pair, and average over the 14 birds. Fit a log-linear trend on the 15 seasons from 2010 to 2025, about 2.4% down a season, and project 2026: 0.802 of 2015-2019 (0.706 to 0.910).
11. Backtest: fit the 15 seasons up to 2009 only and project the 2010-2014 mean against 2005-2009. The forecast is 0.963 against an actual 0.968, a 0.5% error, while carrying the last level forward misses by 3.4%.

### Where the runs went wrong

- Route held, observer not: Every run compared routes with themselves and got 0.972 to 1.026, all holding, even though one listed observer turnover as a caveat.
- Pooled rise: Pooling every run gives a 16% rise, mostly because eight routes dropped out and run counts changed. The runs that noticed this were right to set it aside, but they stopped one step short.
- Synonym chain: Following ITIS links from Vermivora pinus gives Pine Warbler. In one run, that bird was tracked and tipped the call to rebound.
- Wrong question for the test: Three runs named declines only on 2010-2025 trends, over families of 28 to 160 tests, and found nothing on the post-gap change the prompt asked about.

### Justification

The figures each shortcut gives are not in dispute. What matters is what each comparison holds fixed. Pooled run averages compare different route sets with unequal run counts. A route compared with itself across a change of observer measures the observers as much as the birds. Holding route and observer fixed gives 0.911, and every other observer-fixed reading stays below 0.97. No single route or bird carries the call. The crosswalk and the family-wise test are separate pieces of work, and a solver can get either one wrong with the call right. The forecast and its backtest use the same observer-adjusted index, which is why they put 2026 near 0.80 rather than the 0.90 an observer-blind index gives.


---

# Part 2. Example prompts

Source: https://project-sulfur.learn.joinhandshake.com/taxonomy

Natural prompts for all 27 domains, each with the shape of its answer, where the work is and the real data to build on.

Each domain group below contains individually expandable worked prompts. Each card shows a prompt in the stakeholder's own voice, then the shape of the answer, where the work is (the several pieces of genuine analysis the prompt demands, which it never names) and the real public data to build on. Read them for how one request can call for several connected results while pinning only the question, the outputs and the baseline. They differ on purpose: a forwarded complaint, a board question, a one-line ask from a lab lead, a request for a monitoring rule, across all nine analysis types, many answer shapes and very different data, with the hardness in different places. Build your own question on your own data rather than adapting one.

Prompts by domain

---

## Product Analytics

Use these to study how a prompt asks for several results that the data pins one by one, so that careful work keeps earning credit. Each card gives the prompt in the stakeholder's voice, then the shape of the answer, where the work is, and public data where the phenomenon really exists. The cards are deliberately unlike each other: a forecast that lives or dies on its backtest, a funnel that is mostly triage, a table that is mostly assembly, a calendar that is mostly search under a cap. Build your own data and your own question in your assigned domain. Never copy a prompt, a scenario or a number from this page, and never copy a card's structure either.

### What a prompt pins, and what it leaves out

A prompt states who is asking, the decision or output they need, the outcome measure and its baseline, the deliverables, and what is in the folder. It never names the method, the trap, the comparison group or the adjustment, and it never warns the solver to be careful about something. Asking for several results is not the same as listing the steps: ask for what the stakeholder needs (a path, a share, a date, a list, a band), never for how to get it. If a close reading of the prompt would make the task routine, the depth is in the prompt and not in the data.

Notice how few of these end in a yes or no, and how differently they ask. Some are a long planning memo, some a two-line message, some a request for a script or a monitoring spec. A forecast path, a reconciled table, a flagged set with its false-alarm rate or a schedule under a cap is just as deterministic when the data forces one defensible answer.

#### Domain: Product Analytics

### Weekly questions on our six biggest sites through June

I run community planning for a network of question-and-answer sites. Moderator hiring for next year depends on how many new questions our six largest sites will get each week from now through the end of June. For each site I need a week-by-week forecast with an 80% range, the first week, if any, in which the forecast drops under the staffing floor listed for that site in the rota, and the chance that crossing comes earlier. The committee was burned by last year's deck, so show me how your method would have done if we had run it a year ago, against what actually happened. They will also ask why volume changed since 2022: for each site, how much of the change came from fewer people asking for the first time and how much from fewer questions by people who had asked before. Please send forecast.csv, backtest.csv, drivers.csv and a one-page note. The folder has the full post history for all six sites since 2012, the current moderator rota and last year's planning deck.

**Answer shape**

A forecast path with a band for each site, a dated threshold crossing with its probability, a backtest, and a two-way driver split.

**Where the work is**

Mostly validation.

Dating the late-2022 break site by site, since it hit each site at a different size and has not settled.
Choosing a model by forecasting held-out post-break weeks rather than fitting the whole history, while keeping the academic-calendar cycle and holidays.
Running the year-ago backtest honestly, with only the data that existed then, and reporting point error and band coverage.
Building the range from autocorrelated residuals so its coverage matches 80%, and turning it into a crossing week and a probability.
Splitting volume into first-time and returning askers from user histories, including posts whose owner account no longer exists.
**Real data to build on**

The Stack Exchange data dump (full post history and users for every site in the network).

### Which spikes on the most-read list were not readers

I edit the weekly most-read articles list for a large reference site. People treat it as a picture of what the world looked up, and last month our volunteers thought several entries looked wrong. I want something we can run every Monday: a script that takes the week's daily views and returns the article-days that were not human reading. Run it over the last 13 weeks and send me what it flags, the human views it estimates for each flagged day, and the corrected top-500 lists. I also need two numbers for the volunteer channel: how often it would wrongly flag a genuine news spike, measured on a stretch you can check, and how many of the entries volunteers removed by hand in 2023 it would have caught. Deliver flag_spikes.py, flagged_days.csv, the corrected lists and a short note. The folder has daily views for each article by access method and agent type, monthly referral counts, our past lists and the 2023 removals.

**Answer shape**

A runnable rule, the flagged set with estimated human views, corrected ranked lists, a false-alarm rate and a recall figure.

**Where the work is**

Mostly rule design.

Modeling each article's normal split across access methods and its relation to the articles that link to it.
Learning from the 2023 removals while treating them as incomplete labels, and keeping them out of tuning so recall is measured honestly.
Setting the threshold to a false-alarm rate measured on news events known to be real.
Estimating the human part of each flagged day, which decides who re-enters the list.
Packaging all of it as a script that runs on next week's data without hand edits.
**Real data to build on**

Wikimedia pageview dumps and the Pageviews API (by article, access method and agent type), the Wikipedia Clickstream monthly dumps, and the history of Wikipedia's weekly Top 25 Report, which notes the entries it excluded.

### Why fewer first-time askers come back

I lead growth for a programming Q&A site. Of people who asked their first question in spring 2021, 38% asked or answered again within 90 days. For spring 2023 first-timers it was 29%. The leadership team has four explanations on the table: slower first answers, more first questions closed as duplicates, a shift toward newcomers who never meant to stay, and people moving to other tools for help. Rank them by how much of the 9-point fall each one explains, with the evidence for and against each, and tell me how much no explanation covers. Send a two-page memo and the table behind it. The folder has the site's posts, votes, comments, edit history and user accounts from 2019 on, and the site's meta, where we announce policy and feature changes.

**Answer shape**

Hypotheses ranked against evidence, each sized as a share of the fall, with the sizes adding to the observed change and a bounded remainder.

**Where the work is**

Mostly synthesis.

Rebuilding the two cohorts and their 90-day outcomes from posts, answers and comments, with deleted and merged accounts.
Measuring how the newcomer mix shifted, by topic, arrival route and accounts held elsewhere in the network.
Fitting return as a function of first-question outcomes within comparable newcomers, and keeping first-answer outcomes as a channel rather than a control.
Allocating the fall across mix and channels without depending on order.
Lining up the timing against the meta announcements.
Bounding the explanation the folder cannot measure by what is left, with a band, and saying so in the memo rather than sizing it as if it were measured.
**Real data to build on**

The Stack Exchange data dump (posts, post history with closures, votes, comments and users, plus the meta site).

### Which recommendation policy to make the default

I own the recommendation widget on our fashion retail app. Engineering can build one policy for spring. Options: the original one that shows items at random, the learning policy we ran on part of the traffic, or merchandising's proposal to rank by recent popularity, which never ran. I need each one's expected click rate in the women's section with an interval, how confident I can be that the winner really is best, and evidence that your estimate for a policy we never ran can be trusted. One-page decision note plus estimates.csv. The folder has the logged impressions with everything the logging system recorded, item features and the merchandising proposal.

**Answer shape**

A pick among three candidates, each with its estimate and interval, a probability that the pick is best, and a validation check.

**Where the work is**

Mostly estimation of something never observed.

Reconstructing what the logging system recorded about how each item came to be shown, by slot.
Building the popularity policy from item features and the logged history without peeking at the outcomes it is judged on.
Estimating click rates for policies other than the one that logged the data, handling slot effects and the high variance of reweighting.
Proving the estimator works by predicting the learning policy's own logged click rate from the random logs.
Turning the intervals into a probability that the pick is best.
**Real data to build on**

The Open Bandit Dataset from ZOZOTOWN (random and Thompson-sampling logs for the All, Men and Women campaigns, with logged action probabilities and slot positions).

### When to send a technician to a quiet station

Monitoring spec request. Crews can take about 40 extra station visits a month. I want a daily rule that flags bike-share stations whose trip starts have dropped enough to send a technician, written up so the on-call analyst can run it. The spec should say what the rule computes, how many alerts it sends in a typical month and in our busiest month, which station-days it would have flagged over the past year, and how many of last year's recorded outages it would have caught, and how many hours after each one began. Send rule.md, backtest.csv and a short note for the crew leads. The folder has every trip from the last two years, hourly weather, the station list with dock counts, and a year of station status snapshots taken every few minutes, showing disabled docks and whether each station was renting.

**Answer shape**

A monitoring rule with its expected alert counts by month, a backtested set of flagged station-days, and a catch rate with time to detection.

**Where the work is**

Mostly rule design with a capacity constraint.

A baseline for every station from weather, season, day type and neighboring stations' traffic.
A count model that allows variation beyond Poisson and runs of zeros at small stations.
Turning noisy status snapshots into outage episodes with start and end times, knowing the feed marks only some failures, so the status log is a partial check rather than a full answer key.
Setting the threshold on the backtest so alerts fit the crews in the busiest month, not only the average one.
Measuring the catch rate, time to detection and the share of alerts with no recorded outage behind them.
**Real data to build on**

Citi Bike System Data monthly trip files, the system's public GBFS feeds (station information for dock counts, station status for disabled docks and renting state), and NOAA hourly weather for Central Park. The operator publishes only the live status feed, so you have to archive it yourself or source a public archive that covers every station for the whole backtest year.

### One trip table from six years of files

I'm the analytics engineer on a bike-share program's annual report. The board wants trips per station per month from 2018 through 2023 in one table, with every station under the name it has today, and each month's total has to match the ridership figure we published that month. Build trips_conformed.csv and a README that shows how each older station was matched to a current one, how confident you are in each match, which months needed records removed or allocated to match the published totals and why, and what share of all trips sit on a match you are less than sure of. The folder has every monthly trip file, our published monthly totals and the current station list with coordinates.

**Answer shape**

A conformed table whose monthly totals reconcile to the published figures, a station crosswalk with a confidence per match, and a per-month reconciliation log.

**Where the work is**

Mostly assembly.

Reading six years of files across a format change in which no station key survives.
Linking old stations to current ones by weighing names, coordinates and usage patterns together, with an estimated error rate.
Allocating the history of stations that were later split, from post-split traffic shares.
Finding system, test and duplicate records by pattern so each month reconciles.
Summarizing match uncertainty as a share of trips rather than a share of stations.
**Real data to build on**

Divvy trip data for Chicago (the file format and station identifiers changed in 2020) and the Divvy station list on the Chicago Data Portal.

### Where the December purchase path leaked

December orders came in under plan even though traffic was up. Which step of the purchase path cost us orders against November, for which visitors, and from when? Commerce wants a fix list by Friday. funnel.csv and a one-page brief, please. The folder has the store's event export from November 2020 to January 2021 and our merchandising calendar.

**Answer shape**

A stage-by-segment bridge for two periods whose rows add to the change in orders, with the few leaking cells named, sized and dated.

**Where the work is**

Mostly triage.

Following users across sessions so a buyer who returns to pay is not an abandoner.
Splitting each stage's change into mix and within-segment parts that sum exactly, with gift buyers, first-time visitors and mobile all rising in December.
Cutting by device, source, country and category into hundreds of cells and separating the few real leaks from week-to-week noise, with small cells pooled.
Dating each real leak and checking it against the merchandising calendar.
Reconciling the bridge to the reported totals.
**Real data to build on**

The Google Analytics 4 obfuscated sample ecommerce dataset in BigQuery (Google Merchandise Store, November 2020 to January 2021).

### Why more of our orders end in a bad review

I head customer experience for an online marketplace that connects small sellers with shoppers across the country. The share of delivered orders that get a one- or two-star review has climbed by several points over two quarters, and the executive team wants to know what happened before it funds a fix. Walk me through when it started and where, what is driving it, and how much of the rise each driver accounts for, with a range. Some of it may have no explanation in our data; tell me how much. Send drivers.csv, timeline.csv and a memo short enough to read before the meeting. The folder has every order since the marketplace opened, with its status timestamps, items, sellers, freight, payments and reviews, plus customer and seller locations and the product category list.

**Answer shape**

A dated timeline by region plus drivers ranked by their share of the rise, adding to it with a stated remainder.

**Where the work is**

Mostly investigation.

Rebuilding each order's path from purchase through approval, hand-off to the carrier and delivery, and tying reviews to orders, including reviews written before delivery and the occasional order with more than one review.
Testing candidate drivers (new sellers, a shift in category mix, slower approval, slower hand-off, slower transit on particular routes, freight cost) against when and where the rise appears, and dropping the ones the timing contradicts.
Separating more orders arriving late from late orders being rated more harshly, by checking whether the link between lateness and rating held steady.
Dating the start of the rise route by route, with small routes pooled toward their region.
Splitting the rise across the surviving drivers without depending on order, with bands, and reconciling the parts to the total.
**Real data to build on**

The Olist Brazilian e-commerce dataset (about 100,000 orders from 2016 to 2018, with purchase, approval, carrier and delivery timestamps, promised delivery dates, sellers, categories, freight, customer and seller locations, and review scores).

#### Domain: Marketing & Consumer Research

### How many of our households are deal-driven

I lead loyalty strategy at a grocery chain. We are rebuilding the program around three tiers of deal reliance, and finance wants to know how many households would sit in each before it approves the budget. Reliance means the share of a household's spend that came with a coupon or a markdown: low is under 10%, middle is 10% to 30%, high is over 30%. The tiers will be priced on the reliance we should expect from each household next year, so place them on that. Give me the household count in each tier, with a range, how many households sit close enough to a cut that they could land either side, and a short profile of each tier. Deliverables: tiers.csv and a short deck. The folder has two years of loyalty transactions, the coupon and campaign files, and household demographics.

**Answer shape**

Cuts of a distribution: the household count in each fixed tier with a range, a count of borderline households, and tier profiles.

**Where the work is**

Mostly measurement.

Computing reliance from transaction discounts and coupon redemptions, which sit in different files and fields.
Estimating each household's underlying share with a pooled prior that respects how much and how often it shops, since thin households pile up at the extremes.
Cutting the estimated distribution rather than the raw one.
Checking the tier counts by predicting the second year from the first.
Turning each household's uncertainty into the borderline count, and profiling tiers with intervals.
**Real data to build on**

Dunnhumby's The Complete Journey (about 2,500 households over two years, with coupons and campaigns).

### How far our store-brand soup can close the price gap

I manage the soup category for a supermarket chain. Merchandising wants to raise our store-brand canned soup to narrow the gap with the national brands, and it asked what happens to category gross margin if the gap is 25%, 15% or 5% below the leading brand instead of today's 30%. For each scenario give me the margin over a year, how much of the change comes from store-brand buyers paying more, from buyers switching to national brands and from buyers leaving the category, and the gap at which the move stops paying compared with today. A one-page summary and scenarios.csv, please. The folder has eight years of weekly store-level units, prices, deal flags and margins for the category, plus the store list.

**Answer shape**

Scenarios with a three-part split of each and the flip point.

**Where the work is**

Mostly modeling.

Separating lasting price response, from regular-price differences across stores and over time, from the deal response that dominates the history.
Estimating how shoppers switch between the store brand and each national brand, and how many leave the category.
Pooling stores with similar pricing.
Checking the model against a regular-price change held out of fitting.
Splitting each scenario's margin change three ways and carrying the uncertainty through to the flip point.
**Real data to build on**

Dominick's Finer Foods data from the Kilts Center at Chicago Booth (canned soup category, with store price zones and the chain's own label).

### The most we should pay per thousand retargeting impressions

Our retargeting partner ran a test last quarter: it held back a random 15% of our audience and showed ads to the rest. It reports a 0.11% conversion rate for people who saw an ad against 0.05% for the held-back group, and says that proves a 120% lift. We pay per thousand impressions and earn $38 of margin per order. What is the highest price per thousand we can pay and still break even, with a range? Show me the incremental orders per thousand impressions behind it, and a reconciliation from the partner's 120% to the lift you believe. Short note for the media plan, calculation as a CSV. The folder has the user-level test file with assignment, whether an ad was served, visits, conversions and the partner's audience features, plus the invoice with impression counts.

**Answer shape**

A dial setting with a range, the incremental orders behind it, and a bridge from the claimed lift to the estimated one.

**Where the work is**

Mostly estimation from an imperfect experiment.

Checking that assignment is balanced on the audience features.
Recognizing that only part of the targeted group was ever served, and estimating the effect for the served with random assignment as the lever.
Converting from people to impressions with the invoiced count for the served group.
Bridging from the partner's comparison to the estimated lift, piece by piece.
Carrying the wide interval from a rare outcome through to the price.
**Real data to build on**

The Criteo Uplift Prediction Dataset (randomized treatment with exposure, visit and conversion flags and anonymized features, about 14 million rows).

### How many cereals really cut their sugar

I'm a consumer researcher at a nutrition nonprofit, preparing testimony for a state legislative committee. The committee's question is simple: how many breakfast cereals on US shelves cut their sugar by at least 10%, in grams per 100 g, between 2019 and 2024, and what share of the cereals on sale in 2019 is that? I'll be asked about the products that disappeared instead of changing, so count those separately, and tell me how much the cuts were. Deliverables: cereal_panel.csv following each cereal across the years with a confidence for each match, reformulated.csv, and method_note.md with a range on the count. The folder has the USDA branded foods releases from 2019 to 2024 and an Open Food Facts export for US cereals.

**Answer shape**

A conformed product panel, the count with a range and its list, a discontinued count, and the distribution of cut sizes.

**Where the work is**

Mostly assembly.

Following the same cereal across releases when codes, package sizes and names change, while different products share near-identical names.
Weighing codes, brand, name and nutrient profile together, with an estimated error rate.
Telling a product that was discontinued from one that was relaunched under a new code.
Putting sugar on one basis across releases and sources.
Turning uncertain matches into a range on the count.
**Real data to build on**

USDA FoodData Central Branded Foods (full releases about twice a year, each record with a GTIN or UPC) and Open Food Facts.

### Which buying-conditions readings really moved

Each spring and autumn I tell sales leadership how consumers' views of buying conditions for large household goods have changed, by income third and age group. For March to September this year: which of the 12 income-by-age cells genuinely changed and by how much, which only look like they did, and how much each cell contributed to the move in the national reading. I need a grid we can print in the deck and a short note on how to read it. The folder has three years of the monthly survey microdata with weights and respondent IDs, and last year's deck.

**Answer shape**

A grid of cells, each with its change, an interval, a real-or-noise call and its contribution to the national change.

**Where the work is**

Mostly measurement.

Linking September respondents who were first interviewed in March, so the change is more precise for the overlap than for the fresh part.
Carrying the weights' design effect into each interval.
Handling 12 comparisons together without flagging noise or dismissing real moves.
Splitting the national change into each cell's within-cell move and shifts in the cells' weighted shares, so the parts add up.
**Real data to build on**

University of Michigan Surveys of Consumers microdata (a rotating panel with six-month reinterviews, including the durables buying-conditions question).

### The deal calendar for next half

I plan promotions for a breakfast-cereal brand at a regional grocery chain. Next half we get eight temporary price cuts, and the chain allows at most two in any four-week stretch. I need the eight weeks that give us the most incremental units over the 26 weeks, the expected incremental units for that calendar with a range, and how it compares with this year's calendar: how much of the difference comes from timing around holidays, from spacing between cuts and from avoiding weeks when competitors promote. Send calendar.csv and a short note for the account team. The folder has three years of weekly store-level sales with price, feature, display and price-cut flags for our brand and its competitors, plus the chain's holiday schedule.

**Answer shape**

A sequenced schedule under capacity: eight dated weeks with expected incremental units and a range, plus a three-part comparison with this year.

**Where the work is**

Mostly optimization under a constraint.

Estimating the dip after each price cut and how its size depends on the time since the last cut.
Separating that from competitors' deals and holiday demand.
Searching calendars under the spacing cap instead of picking the eight best-looking weeks.
Carrying parameter uncertainty into the calendar's range.
Splitting the gap with this year's calendar three ways.
**Real data to build on**

Dunnhumby's Breakfast at the Frat (156 weeks of store-level sales with feature, display and temporary price-cut flags).

### Which traffic sources to cut off

I run user acquisition for a mobile game. We buy traffic through publisher channels and pay per click, and our fraud vendor's report is too blunt to act on. I can block up to 40 channels this month. Give me the 40, ranked by how much we pay for clicks that never had a real chance of turning into an install, the channel just below the line and how close it came, and what blocking the 40 costs us in real installs. Deliver blocklist.csv and a one-page note for the ad network. The folder has four days of click logs with IP, device, OS, app, channel and click time, and which clicks led to an install.

**Answer shape**

A ranked list under a cap, the first channel left out with its margin, and the install cost of the block.

**Where the work is**

Mostly triage at scale.

Building click-pattern features at the channel level from hundreds of millions of rows: bursts of repeated IP and device combinations, time between clicks, spread across apps.
Pooling small channels' install rates toward the network so honest small channels are not ranked as fraud by chance.
Ranking by expected wasted clicks, so the plain lowest-install-rate list reorders near the cut.
Checking the ranking on the last day held out of fitting.
Estimating the real installs lost from the 40.
**Real data to build on**

The TalkingData AdTracking Fraud Detection dataset (about 185 million mobile ad clicks in its training file, each with an install flag).

### Four weeks of food demand with ranges we can stock to

I plan inventory for the food departments of a ten-store grocery group across three states. For the 28 days after the history ends, I need daily unit sales for each store's food department with 50% and 90% ranges we can set safety stock on. Before I trust the ranges, show me how the same method did over the last four comparable 28-day stretches, including how often the actuals fell outside each range. Then tell me which stores carry the most uncertainty and why, and how much of the expected volume comes from events on the calendar rather than a normal four weeks. forecast.csv, backtest.csv and a one-page note for store managers. The folder has five years of daily item sales by store, weekly shelf prices and the event calendar.

**Answer shape**

Forecast paths with two bands per store, a backtest with band coverage, a ranking of stores by uncertainty and an event uplift.

**Where the work is**

Mostly validation.

Building department series from item sales full of zeros, with items entering and leaving.
Modeling weekly and monthly cycles, including benefit-payment days that fall on different dates by state.
Bringing in price changes and calendar events whose effects differ by store.
Choosing the model on a rolling backtest over comparable stretches.
Calibrating both bands to their backtest coverage rather than taking them from model residuals.
Splitting expected volume into baseline and event uplift.
**Real data to build on**

The M5 forecasting data (daily sales of 3,049 items in ten stores in California, Texas and Wisconsin, with weekly prices, an event calendar and benefit-payment flags by state).

---

## Quantitative Finance and Trading

Each item shows a full prompt in a stakeholder's own voice, then three short notes: the shape of the answer, where the work is, and the public data you can build it on. Every prompt asks for several results that a real stakeholder would need together, and each result takes its own piece of work, so a quick pass earns some credit and only thorough work earns all of it. The requests differ on purpose: a memo, a monitoring spec, a ranked list, a schedule, an allocation, a bridge, a grid. Read them for range, then build your own task on your own data.

### What a prompt pins, and what it leaves to the solver

Pin the business question, every result you want back, the outcome each will be judged on, and the baseline or bar. Leave out the method, the comparison group, the adjustment and anything the solver has to discover. A prompt that says "watch for the settlement change" or "remember that payoffs remove loans" has already done one piece of the work for the solver. Ask for the set of results the decision needs rather than one number, so careful work has more to earn.

#### Domain: Quantitative Finance

### What hedge ratio for next year's jet fuel?

Fuel is our second-biggest cost, and the board approved hedging up to 70% of next year's jet fuel purchases with ULSD futures, since there is no jet contract liquid enough for our size. Treasury needs three things. First, the hedge ratio: gallons of futures per gallon of expected jet purchases. Second, how much of our monthly fuel cost variance that ratio should take out next year, as a range rather than a single figure. Third, how the same approach would have done in each of the last five years, so the board sees the bad years and not only the average. We buy at Gulf Coast spot, roughly evenly through the year, and settle the hedges monthly. The folder has the spot price histories we pull from the EIA, the futures settlements we pull from CME, our monthly purchase volumes since 2012, and last year's hedge memo. One-page recommendation and the workbook behind it by the 20th.

**Answer shape**

A dial with a band and a track record: one hedge ratio, the range of variance reduction it should deliver, and a year-by-year record.

**Where the work is**
Building a continuous futures series across monthly rolls and across the 2013 change of the heating oil contract to ULSD.
Estimating the ratio from price changes over the hedge horizon, since price levels are non-stationary.
Choosing the estimation window by how each candidate would have hedged in held-out years, with the 2022 blowout of the jet-diesel spread as the hard case.
Turning sampling error and the chance of another spread blowout into an honest range.
Replaying the chosen approach year by year using only data available at each point.
**Real data to build on**

EIA daily spot prices for U.S. Gulf Coast kerosene-type jet fuel and New York Harbor ULSD; EIA's NYMEX futures price series (contracts 1 to 4, which EIA stopped updating after April 5, 2024, so later settlements have to come from CME Group or another licensed source); Bureau of Transportation Statistics airline fuel cost and consumption data for realistic monthly volumes.

### House margin for three energy contract groups

I run risk for a mid-sized futures clearing member. Our house margin on customer energy positions sits above the exchange minimum, and the credit committee wants it reset for crude oil, refined products and natural gas. The standard is ours, not the exchange's: margin per contract should cover the two-day loss on 99% of days. Attached are daily settlements for the first four contract months of each group since 2010, the exchange's margin change notices over the same years, and our current house rates. For each group, give me margin per contract, how often it would have been breached over the last five years, and the dates of the breaches with what drove each one. The committee also hates margin that lurches: tell me how much the level would have moved from one quarter to the next. Committee meets Tuesday.

**Answer shape**

Cuts of a distribution with a backtest: one margin level per group at the 99th percentile of two-day loss, each group's breach rate and dated breaches, and the quarter-to-quarter swing in the level.

**Where the work is**
Building a continuous loss series across contract rolls without counting the roll gap as a loss, and handling the negative crude settlement of April 2020, which breaks percentage returns.
Modeling volatility that clusters and, for natural gas, follows the season, since an unconditional quantile or square-root-of-time scaling misses.
Backtesting the breach rate by year and checking that breaches do not bunch.
Explaining each breach episode from the price history.
Trading off responsiveness against stability, measured as the quarter-to-quarter swing.
**Real data to build on**

EIA's NYMEX futures price series for crude oil, RBOB gasoline, New York Harbor heating oil (the ULSD contract since May 2013) and Henry Hub natural gas, which end on April 5, 2024, so later settlements have to come from CME Group or another licensed source; CME Group's public performance bond change notices.

### How to sell down a small-cap sleeve in eight days

We are closing the fund's small-cap sleeve and the board wants us out in eight trading days, starting June 20. Our trading policy caps us at 15% of each name's daily volume. The sleeve holds 25 names, and positions run from under one day's volume to more than six days'. I need a day-by-day plan: how many shares of each name we sell each day, the day each name is finished, the chance we finish everything on time if we follow it, and the three names most likely to make us late. Holdings, two years of daily volume and prices for each name, and the trading policy are in the folder. The PM wants a single table; the desk wants the logic in a script.

**Answer shape**

A sequenced schedule under capacity: shares per name per day, each name's finish day, the probability of finishing on time and the names that put it at risk.

**Where the work is**
Forecasting each name's daily volume and choosing the forecast by out-of-sample accuracy.
Noticing that the Russell reconstitution, effective after the close on the fourth Friday of June, falls inside any eight-trading-day window starting June 20, and that its closing auction can carry several times a normal day's volume.
Modeling forecast error that grows with the level of volume and moves together across names on busy days.
Building the schedule under the cap.
Simulating the schedule against that error to get the on-time probability and each name's contribution to the risk of finishing late.
**Real data to build on**

Daily consolidated volume histories for real Russell 2000 members, which exchanges and free market data sites publish; FTSE Russell's published reconstitution calendars for past years; earnings release dates from SEC EDGAR 8-K item 2.02 filings.

### Write the venue exclusion rule for a crypto reference rate

We publish a BTC/USD reference rate built from five exchanges, and twice last year one venue went off-market for a few minutes and dragged our rate with it. Compliance wants a written rule that drops a venue while its prices are unreliable and puts it back once they recover. Clients will not accept a rate that jumps around because we keep excluding venues, so the rule should fire rarely when nothing is wrong: no more than about four exclusions a month across all five. I am sending a year of trade-level data from each venue, our methodology document and the two incident write-ups. Deliver the rule as a spec our engineers can implement, the exclusions it would have produced each month, and for each incident how many minutes after it began the rule would have fired and how many basis points of damage to the rate that would have saved.

**Answer shape**

A monitoring rule with its expected alert count: the spec, monthly exclusions on history, and detection delay and damage avoided for each incident.

**Where the work is**
Building a common one-minute view of five venues' trades, including venues quoted in stablecoins.
Separating persistent price differences (stablecoin quoting, fee levels) from errors.
Scaling the threshold with market volatility and each venue's trade frequency, since thin venues look stale between prints.
Calibrating on held-out months to the exclusion budget.
Replaying both incidents to measure delay and the damage avoided, which also tests the rule's re-entry condition.
**Real data to build on**

Public trade histories from USD crypto venues' APIs (Coinbase Exchange, Kraken, Bitstamp); the October 2021 single-venue flash crash on Binance.US and similar dislocations as real incidents; published reference-rate methodologies for structure.

### Which bet doubled our tracking error?

Our international equity program has three managers, and its tracking error against the benchmark went from about 2% to just over 4% in the last twelve months. Nobody changed a mandate. Before the investment committee decides whether to cut anyone's allocation, it wants to know which manager and which position is responsible, how much of the increase that one thing explains, and whether the manager actually changed what they were doing, because that decides whether we hold them to account. The folder has quarterly holdings for each manager for three years, monthly returns for each sleeve and the benchmark, the benchmark constituent file, and the managers' guidelines.

**Answer shape**

A drill-down to one leaf: the manager and position (or country or sector bet) behind the increase, its share, and the split between bigger bets and riskier markets.

**Where the work is**
Mapping three managers' holdings and the benchmark to common securities and countries.
Decomposing the change in tracking error with covariances, since it does not add across sleeves or positions.
At each level of the drill-down, separating a larger active weight from higher volatility and correlation on the same weight.
Checking that a holdings-based risk view agrees with the realized figure, because twelve months of returns pin tracking error down loosely.
Saying how confident the committee can be in the named leaf.
**Real data to build on**

SEC Form N-PORT holdings of real international equity mutual funds as the three sleeves; a broad international index ETF's published holdings as the benchmark; Kenneth French's developed-market factor returns for a risk model.

### Why does the desk keep failing its P&L explain?

Since March the rates and FX desk's risk-based P&L has not lined up with the official P&L, and over the trailing 250 days we fail our own explain standard: the two daily series need a rank correlation of at least 0.80 and a Kolmogorov-Smirnov distance below 0.09. The regulator visit is in six weeks. I want to know which days and which positions the gap comes from, what is causing it and how much of the gap each cause accounts for, and whether we would have passed with the top two causes fixed. The folder has daily position files for about 300 positions, the risk system's daily sensitivities, official P&L by position, the curve and FX snapshots each system used, and the risk system's factor list. Product control has its own theory; I want the evidence, not a theory.

**Answer shape**

Hypotheses ranked against evidence: causes with shares that add to the unexplained P&L, the dated break days, the positions behind them, and the explain metrics before and after.

**Where the work is**
Recomputing both P&L series by position and day and reconciling them to the reported totals, so booking differences are not mistaken for model error.
Locating the gap across 300 positions and 250 days, separating market-wide break days from steady drift in particular products.
Testing candidate causes against the signature each leaves (large-move days, curve twists, one product's drift, next-day reversals).
Attributing the gap with shares that add up and do not depend on the order the fixes are applied.
Re-running the explain test with the fixes in place.
**Real data to build on**

The Treasury's daily par yield curve rates; the Federal Reserve's daily zero-coupon Treasury curve estimates; the New York Fed's SOFR series; the Federal Reserve's H.10 currency rates and the ECB's euro reference rates, which are set at different times of day; the P&L attribution test in the Basel market risk standard as a model for the explain metrics.

### Copy the take-fee cut or not?

In early 2015 a large exchange cut its fee for taking liquidity, and its rebate for posting it, on fourteen stocks for about four months, then ended the experiment. Our board wants to try the same thing on our own top names and asks: how much market share did the cut win or cost that exchange in those stocks, did quoted spreads in those stocks widen and by how much, and was the answer different for the stocks listed on that exchange and the ones listed elsewhere, since our top names are a mix of both? If share rose and spreads did not widen, we go ahead; otherwise we do not. The folder has daily market quality and venue share data for every listed stock for 2014 and 2015, the exchange's notice listing the stocks and dates, and our own fee schedule.

**Answer shape**

Before and after with a control: share and spread effects with their intervals, overall and by listing venue, and the go or no-go that follows.

**Where the work is**
Building a comparison from untreated stocks that tracked each treated stock before the pilot.
Absorbing market-wide events inside the window, which move every stock.
Getting the uncertainty from placebo assignments across untreated stocks, since with fourteen treated stocks ordinary or clustered standard errors are unreliable.
Splitting by listing venue with only seven stocks in each half, and saying how much that split can support. Brokers' commentary at the time already reported the exchange's share in the pilot stocks, so grade the size of each effect and its interval, not only the go or no-go.
**Real data to build on**

Nasdaq's 2015 access fee pilot (February 2 to May 29, 2015; seven Nasdaq-listed and seven NYSE-listed stocks) and its rule filings; SEC MIDAS daily metrics by security and exchange for venue volume and share; consolidated quote data or market centers' Rule 605 reports for spreads.

#### Domain: Banking, Credit & Financial Risk

### Which five servicers go on the watch list?

I manage servicer oversight at a mid-sized mortgage investor. We can put five servicers on enhanced oversight next year, and the call should rest on one thing: how well each one gets seriously delinquent borrowers back to current. The folder has monthly loan-level performance for the loans we own with servicer names, borrower and loan attributes at origination, property state, and a list of the portfolio transfers between servicers since 2019. Rank every servicer with at least 200 seriously delinquent loans, tell me the five you would watch and how close the sixth came, and give me something I can show a servicer that asks why it is on the list: how far its raw cure rate sits from the median, and how much of that distance is down to the borrowers it was handed.

**Answer shape**

A ranked list under a cap: five servicers, the first one left off and the margin, plus a gap split for each listed servicer.

**Where the work is**
Assigning each delinquency episode to the servicer that handled it, through the transfers.
Adjusting for who each servicer serves: credit scores, current equity after house price moves, and whether the property sits in a judicial foreclosure state.
Partially pooling so servicers with few delinquencies are not ranked on noise.
Treating cures during the 2020 and 2021 forbearance period as the different regime they were.
Splitting each listed servicer's raw gap into borrower mix and handling.
**Real data to build on**

Fannie Mae Single-Family Loan Performance Data (servicer names for larger servicers); Freddie Mac Single-Family Loan-Level Dataset; FHFA state house price indexes for current loan-to-value.

### Build the SBA lending record for an acquisition target

We are in due diligence on a bank that has absorbed four smaller lenders since 2005, and its SBA lending is a big part of why we want it. I need its full 7(a) record, including every loan the absorbed banks made, built from the SBA's public loan files: one clean table, one row per loan, keyed to the surviving institution, with annual totals that tie to the SBA's own published figures. Tell me how many loans you could not attribute with confidence. Then tell me what share of original balance on its 2010 to 2019 loans will end up charged off, next to the same figure for other 7(a) lenders of similar size, and whether the loans you could not attribute could change that comparison. The folder has the SBA files as downloaded, the FDIC institution history for the target and its predecessors, and the SBA's published lending statistics by fiscal year.

**Answer shape**

A conformed table with reconciled totals, an unmatched count, and one lifetime loss figure for the target beside one for its peers.

**Where the work is**
Linking lender names spelled many ways to institutions and tracing absorbed banks' loans through merger chains to the survivor.
Reconciling annual totals to the published figures and explaining the remainder.
Projecting the later loans to completion with payoffs as a competing exit.
Choosing peers of similar size and measuring them the same way.
Carrying the match uncertainty into the comparison.
**Real data to build on**

SBA 7(a) and 504 FOIA loan-level files; FDIC BankFind Suite institution and merger history; SBA lending statistics by fiscal year; FFIEC National Information Center structure data.

### Split the capital injection across five subsidiaries

The holding company is putting $150 million into its five subsidiary banks before year end. The board's principle is that after a severe downturn every subsidiary should be left with the same Tier 1 leverage ratio, as high as the $150 million allows. I need the amount for each bank, adding to exactly $150 million, and the ratio they all end up at. For the downturn, use the Federal Reserve's latest severely adverse scenario over its full horizon. The board will also ask which bank's number we are least sure of, so give me a range for each amount. The folder has each subsidiary's call reports since 2008, the scenario tables and our internal loan segment definitions.

**Answer shape**

An allocation to a fixed total: five amounts that sum to $150 million, the common post-stress ratio, and a range for each amount.

**Where the work is**
Mapping each bank's loans to categories the scenario can drive.
Tying loss rates by category to the scenario's unemployment and house price paths from history.
Pooling across banks, because the smaller subsidiaries have too little history to fit alone.
Projecting pre-provision earnings, which also fall in the scenario.
Solving for the one ratio that uses exactly $150 million, then carrying the loss-model uncertainty through to a range for each amount.
**Real data to build on**

FFIEC Call Reports for the subsidiaries of a real multi-bank holding company (structure from the FFIEC National Information Center); the Federal Reserve's published stress test scenarios; Federal Reserve charge-off and delinquency rates by loan type on FRED.

### How fast will our mortgage pools pay down next year?

ALCO hedges the duration of our agency MBS every quarter, and last year our prepayment assumptions were off by enough to matter. We hold two groups of 30-year pools: 2020 and 2021 production with coupons around 2% to 2.5%, and 2023 production at 6% to 6.5%. For each group I need the monthly prepayment speed for the next twelve months, with a range we should plan around, assuming mortgage rates stay where they are today. I also want to know how much of last year's miss came from each group, so we know whether to trust the new numbers. The folder has loan-level performance for comparable loans since 2000, weekly mortgage rate history and our pool list.

**Answer shape**

A forecast path with a band: monthly prepayment speed for twelve months for each group with an 80% range, plus a split of last year's error by group.

**Where the work is**
Separating housing turnover from refinancing, since the two groups sit at opposite ends.
Modeling the seasonal turnover that dominates the locked-in low coupons.
Borrowing a refinancing response for the 2023 loans from past high-coupon cohorts and adjusting it for burnout, because they have almost no history of their own.
Beating a last-year-speed forecast out of sample.
Widening the band where errors grow with the level of speeds.
Attributing last year's miss to the two groups.
**Real data to build on**

Fannie Mae Single-Family Loan Performance Data; Freddie Mac Single-Family Loan-Level Dataset; Freddie Mac Primary Mortgage Market Survey rates on FRED.

### Which call reports should examiners look at first?

I run off-site monitoring for a state banking department. About 140 state-chartered banks file call reports each quarter, and our examiners can follow up on roughly 15. I want a screen that picks the 15 reports most likely to be wrong or to show a bank heading into trouble. For each one, name the line items that put it on the list. And I want to know, from past quarters, what share of what the screen flags turned out to be nothing. The folder has the full call report history for our banks since 2010 with the date each report was filed and amended, enforcement actions and failures, and the peer groups we use.

**Answer shape**

A flagged set with a stated rule and false-alarm rate: 15 banks for the latest quarter with the items behind each flag, and the historical share of flags that led nowhere.

**Where the work is**
Building a panel of ratios that survives mergers, which produce legitimate jumps.
Comparing each bank with its own history and its peers while allowing for seasonal swings at agricultural banks.
Shrinking ratios at small banks, whose small denominators make raw outliers mostly noise.
Combining correlated signals into one score and tracing each flag back to its items.
Calibrating on held-out quarters against later amendments and supervisory events.
**Real data to build on**

FFIEC Central Data Repository call reports, whose public bulk files are regenerated as banks amend, so earlier versions of an amended report have to come from saved snapshots (check how much filing history you can recover); FDIC BankFind Suite failures and institution history; FDIC and Federal Reserve enforcement action searches; FFIEC National Information Center merger data.

#### Domain: Actuarial Science & Insurance

### Why did physical damage severity jump?

Our personal auto physical damage severity is up 34% since 2021, and the CFO's draft letter to the board gives five reasons: parts and labor prices, used car values pushing more cars to total loss, a newer fleet full of expensive sensors, more theft claims, and our growth in two higher-cost states. Before the letter goes out, I want those five ranked by how much of the 34% each actually explains, with the evidence. Then give me the severity trend to plan on for next year, as a range, and say which of the five will keep pushing it. The folder has our claim-level physical damage data since 2018 with vehicle year and make, policy counts by state and coverage, and the price indexes the CFO used.

**Answer shape**

Hypotheses ranked against evidence: five causes with their shares of the 34%, then a forward trend with a range.

**Where the work is**
Splitting severity into total-loss frequency, total-loss cost and repairable cost.
Separating mix from rate in each, since the state growth shifts mix inside every other factor.
Lining the price indexes up with when claims were actually paid.
Isolating the theft wave, which hit specific makes and model years.
Allocating the overlap between a newer fleet's repair cost and its total-loss rate so the shares add to 34%.
Projecting each driver forward with its own uncertainty.
**Real data to build on**

BLS CPI series for motor vehicle parts and equipment, motor vehicle repair, and used cars and trucks; NHTSA Crash Report Sampling System and Fatality Analysis Reporting System; FBI and NICB vehicle theft reports for 2022 and 2023; FHWA vehicle miles traveled.

### Which catastrophe layer to buy at renewal?

Our property catastrophe program renews June 1, and the board has two quotes for the same $100 million of cover: $100 million excess of $50 million, or $100 million excess of $75 million at a lower premium. The board wants the option with the lower expected net cost, premium minus expected recoveries, and wants to know how far off our hurricane assumptions would have to be before the other option wins. Exposure by county and construction type, our claims from every storm since 2004, and both quotes are in the folder. One page and one chart.

**Answer shape**

Scenarios and the flip point: the chosen layer with each option's expected recoveries, plus the hurricane frequency and severity levels at which the choice flips.

**Where the work is**
Estimating landfall frequency on one coastline from few events that vary more than a simple count model allows, with an honest range.
Restating past storm losses to today's exposure and costs.
Modeling the restatement error, which grows with storm size exactly where the layers attach.
Simulating recoveries under each layer.
Locating the flip point and showing the base case sits on one side of it across the defensible range.
**Real data to build on**

NOAA HURDAT2 Atlantic hurricane tracks; OpenFEMA NFIP redacted claims for storm-level loss patterns; Census housing unit estimates by county; NOAA Storm Events Database.

### Do the flood rate relativities match the claims?

I'm the pricing actuary at a private residential flood insurer. Our rating plan still prices by flood zone group and foundation type, and our own book is too young and too small to test it, so before our next rate filing I want to check the plan against the federal flood program's public experience. Across zone groups and foundation types, do our relativities match what those claims say? Give me the experience-indicated relativity for each zone group and foundation type, flag the cells where our plan is off by more than 10%, and tell me which of those flags you would defend in front of the regulator and which are too thin to act on. The folder has the program's public policy and claim records since 2009, our current relativity table and our zone group definitions.

**Answer shape**

A grid of cells: an indicated relativity for each zone group by foundation type, cells more than 10% from the plan flagged, and each flag rated firm or thin.

**Where the work is**
Building exposure as policy-years from tens of millions of policy records.
Separating the few hurricane years that dominate the losses and reloading them at a long-run frequency.
Controlling for territory, because elevated foundations cluster where storms hit.
Credibility-weighting the thin coastal cells.
Rating each flag by whether it survives the uncertainty in the cell.
**Real data to build on**

OpenFEMA NFIP Redacted Policies and NFIP Redacted Claims datasets (version 3 since July 2026, with policies from 2009); FEMA's NFIP flood insurance manuals from before Risk Rating 2.0 (October 2021), which rated by flood zone and building characteristics, as a model for a realistic zone-based relativity table; NOAA HURDAT2 for storm years.

### Where did our reserve development break?

I joined as chief actuary in the spring, and the first thing the audit committee told me is that our reserves have come in short at three year-ends running. The previous team called it bad luck. Before I sign this year's opinion, I want to know where development broke from its own past: in which of our six lines, for which accident years, starting in which calendar year, and what changed underneath. Then, for each line, the reserve I should carry now with a range, and how far the booked figure sits from it. The audit committee will read the answer, so each finding needs evidence a non-actuary can follow. The folder has our Schedule P history for every line, earned premium by line, and the industry's triangles for the same lines and years.

**Answer shape**

A dated diagnosis per line (the accident years and calendar year where development broke, and the mechanism behind each break), then a reserve indication with a range set against the booked figure.

**Where the work is**
Building paid, reported and bulk reserve triangles net of reinsurance for each line, with reported losses separated from the company's own bulk and IBNR.
Testing each line for calendar-year shifts in the ratio of paid to reported losses and in how much is held on open claims, against the industry's same years so a market-wide change is not blamed on the company.
Dating each break and telling stronger or weaker case reserving apart from faster or slower payment, by which triangle moves first and how the two diverge.
Re-estimating each line with methods that hold up across the break, leaning on premium-based expectations where recent years are too thin.
Putting a range on each line and adding lines without assuming they move independently.
**Real data to build on**

The Casualty Actuarial Society's loss reserving databases built from NAIC Schedule P (accident years 1988 to 1997 and 1998 to 2007, six lines, ten development years each with the later diagonals included, losses net of reinsurance, with direct, ceded and net earned premium); check which insurers appear in several line files, take one as the book and hold back its later diagonals.

---

## Machine Learning Research

Each item shows a full prompt in the stakeholder's own voice, then three short notes: the shape of the answer, where the work is, and the public data to start from. Every prompt asks for several results, so the difficulty runs through the whole analysis rather than one step, but they ask in different ways: a monitoring spec, a rollback call, a shortlist, a bridge, a table, a budget split. They cover all nine analysis types, and no two end in the same kind of answer. Read them for range, then build your own task on your own data. Do not copy a scenario or reuse a prompt's wording.

### What a prompt pins, and what it leaves out

A prompt pins the business question, the outcomes that count, the deliverables and the baseline they are measured against. It can ask for several results, because a real stakeholder needs several. It never names the method, the trap, the comparison group or the adjustment, and it never tells the solver to be careful about something. If the prompt hints at how to find the answer, the solver no longer has to find it, and the task stops measuring judgment.

ML training and evaluation diagnostics

These come from teams that train and evaluate models, one of several data settings in this domain. The folders hold what such teams really keep: scalar logs from many runs, configs, change logs and per-item eval results. The five below differ in where the work sits: a health check built from thousands of curves, a regression split across changes, a forecast, a designed sweep and a fair comparison.

### A health check for every training job on the cluster

I run the shared training cluster. About 300 jobs a week, and right now the on-call engineer finds out a run has gone bad when its owner complains, sometimes two days and a lot of GPU-hours later. I want a health check that runs every 15 minutes on every job's live metrics and pages when a run has gone or is going bad. On-call will tolerate about three pages a week; past that they'll mute it. Before you design it, tell me how our runs actually fail: the main kinds of failure, roughly how often each happens, and how each one shows up in the logs. Then give me the check itself, written so the platform team can implement it, how many pages a week it would send, how much warning it would have given on the failures from the last six months, and which jobs from last month it would have paged on. The folder cluster_runs/ has the logged scalars for the 2,900 jobs from the past six months, their configs and end states, and the incident tickets.

**Answer shape**

A failure catalog with frequencies and first signals, then a monitoring specification with its page rate, lead time and the jobs it flags.

**Where the work is**
Triage at breadth: sorting 2,900 runs whose logged metrics, cadences and lengths differ by team and framework into healthy, failed and ambiguous, using end states and tickets that are incomplete.
Grouping the failures by their signature across many scalars and finding, for each kind, which signal moves first rather than which looks worst.
Designing the check so it is normalized per run and per phase, since a healthy warmup and a divergence can look alike in raw values.
Calibrating the threshold to three pages a week on runs not used to design it.
Measuring lead time and missed failures on the held-out months, and listing last month's flagged jobs.
**Real data to build on**

the Open RL Benchmark on Weights & Biases, which grew out of CleanRL (about 25,000 tracked runs across libraries and seeds; CleanRL's PPO runs log losses, approximate KL, entropy, learning rate and steps per second), public Weights & Biases projects, and the OLMo and BLOOM training logs. A run history you build yourself has to come from real runs across real config variety, so failures arise from what was actually run and many runs are simply noisy and fine.

### Why did the coding eval drop four and a half points?

Our weekly eval of the coding model dropped from 71.3% to 66.8% pass@1 on the function-completion suite between the 3 March and 10 March runs, and three people have three theories. Priya thinks the new checkpoint regressed. Tomás thinks the harness upgrade we shipped the same week changed something. Ana says the number always moves around and we're reading noise. I have to decide by Friday whether to roll back the checkpoint, the harness, both or neither. Tell me how much of the 4.5 points belongs to each of them and to anything else that changed, and which problems flipped and why, so I can defend the call. Everything is in eval_drop_march/: per-sample generations and test results for both runs and the last ten weekly runs, the harness changelog and the run configs.

**Answer shape**

A rollback decision resting on a ranked set of explanations, each with its share of the 4.5 points, and the problem groups that flipped.

**Where the work is**
Estimating normal week-to-week movement from per-problem results across the ten earlier runs, not from a binomial on the problem count.
Diffing configs and the changelog to list every change between the two runs, including any the three theories leave out.
Reconciling the two harness versions problem by problem, separating changes in scoring from changes in what the model was asked.
Sorting the flipped problems by failure kind from the test logs and separating kinds that either the checkpoint or the harness could produce, with evidence such as generation length, stop sequences and timing.
Shares that reconcile to 4.5 points with bands, and the rollback that follows.
**Real data to build on**

HumanEval and MBPP with the EvalPlus extended tests, the BigCode evaluation harness, and per-sample generations from open models run several times at the same temperature. Make the harness change real (two actual harness versions or settings such as stop sequences and timeouts), not an edit to the results.

### Which eight runs should we finish?

We have 30 hyperparameter runs of the new model family at about a quarter of their token budget, and the cluster can only finish eight before the paper deadline. Picking on today's validation loss has burned us before. For each run, give me your best estimate of where it ends up, both final validation loss and the downstream average we report, with a range you'd bet on four times out of five. Then tell me which eight to finish and how likely it is that the best of the 30 is among them. The live logs and configs are in sweep_live/, and the 60 finished runs from our last two sweeps of the same family are in sweep_history/ with full logs.

**Answer shape**

Thirty forecasts with 80% bands, an eight-run shortlist and one probability.

**Where the work is**
Putting live and finished runs on a common axis and placing each run in its schedule, since runs that decay sooner look better early.
Choosing how to extrapolate by testing on finished runs cut at the same point, not on in-sample fit.
Pooling the live runs with the history, since each has few points past warmup.
Bands from the back-test's own errors, checked for coverage on held-out runs.
A second stage from loss to the downstream average, which is noisier and bends.
A shortlist and probability that carry the overlap among the bands.
**Real data to build on**

The Learning Curve Database (LCDB) and LCBench for curves with known endings; the intermediate checkpoints of Pythia and OLMo. For a sweep of your own, train small models on a public corpus and finish every run privately, so the true endings are known.

### Did our RL runs improve, or learn to please the reward model?

Post-training ran 36 reinforcement learning runs on our small assistant model last month: three reward-model versions, three KL penalty settings and four seeds of each. Reward went up in every run. Our held-out eval, scored by a stronger grader the policy never sees, says a lot of runs got worse after some point. Before we lock the recipe I need three things. First, for each run, the point where the held-out score peaked and how much it lost by the end. Second, how much the reward-model version and the KL setting each matter for that peak and that loss, and whether they matter together. Third, a rule for picking the checkpoint to ship from what we can see during training, with evidence that it works on runs it wasn't built on. Training logs, held-out scores for every saved checkpoint and the configs are in rl_sweep/.

**Answer shape**

Per-run peak and loss table, an effects table for the two settings with intervals, and a checkpoint rule with its out-of-sample performance.

**Where the work is**
Aligning checkpoint evals with the training logs, where evals were saved at uneven intervals and some are missing, and estimating each peak with the eval's own noise.
Reading reward, KL, entropy and response length together to see when each run turned from improving to exploiting.
Estimating the two settings' effects and their interaction from the designed sweep, with seed variation as the error.
Building a checkpoint rule from training-time signals and validating it on held-out runs.
A recipe recommendation and how sure.
**Real data to build on**

Gao, Schulman and Hilton's 2022 study of reward model over-optimization gives a setup you can reproduce at small scale with open models: a larger reward model as the stand-in grader, smaller proxy reward models trained on its labels, and policies optimized against the proxies. Open RL fine-tuning libraries such as TRL log the reward score, the KL to the reference model and completion statistics (such as length or whether a completion ended) at each logging step; check which ones your trainer and version report.

### Is the new optimizer really better?

Two teams have argued for a month about whether the new optimizer beats AdamW on our 350M-parameter setup. Between them they ran 22 runs with both optimizers, different seeds, some on the newer GPU nodes and some on the older ones, every run with the same 36-hour budget. The optimizer team's slide says it ends 0.04 nats lower in validation loss. What I care about is the run we'll actually do next: 36 hours on the newer nodes. How much lower or higher would the new optimizer's final loss be there, with a range? How much of the slide's 0.04 is the optimizer and how much is something else? And if the range still straddles zero, how many more runs would settle it? All logs and configs are in optimizer_bakeoff/.

**Answer shape**

One effect with a band at a stated setting, a decomposition of the headline gap, and a run count.

**Where the work is**
Assembling the 22 runs: node type, tokens reached in 36 hours, and each optimizer's step time on each node type.
Putting runs from the older nodes on the newer nodes' footing by modeling their loss at the token count a newer-node run would reach.
Estimating seed variation and any node effect at matched tokens.
The optimizer effect at the stated setting with its interval.
Splitting the slide's 0.04 into optimizer, tokens and node mix, and seed luck.
A run count from the estimated variance.
**Real data to build on**

The modded-nanogpt speedrun records, whose logs include training time and average step time; MLPerf Training per-run logs across many hardware systems for throughput and run-to-run spread; MultiBERTs for pure seed variation. Running a small model on a public corpus with two optimizers on two GPU types produces the rest.

General Statistics & Data Science

The rest of the domain: forecasting, contamination, sensors, experiments, budgets, distributions, data conformance and model economics. Each asks for several results, in the form its stakeholder would use.

### How many GPUs should the lab reserve next quarter?

I run research computing for a lab group of about 60 people, and I have to commit to a reserved GPU count with our cloud provider by the 15th. Reserved capacity is about 40% cheaper than on-demand, but we pay for it whether we use it or not. Finance agreed we should reserve the count that our average concurrent GPU use for the day meets or beats on at least 80% of days next quarter, and buy anything above that on demand. They will also ask why the number is higher than last quarter's. The scheduler exports for the last 26 months are in gpu_reservation/, with the project roster, the grant calendar and the price sheet. Send back a short note with a weekly forecast of GPU demand for next quarter, the band around it, the number we should reserve, and which projects account for the change.

**Answer shape**

A weekly forecast path with a band, one committed reserved count, and a project-level bridge for the change.

**Where the work is**
Completing recent weeks, where jobs still running at export are cut off, from the durations of finished jobs.
Finding the level shift when a large project started and attributing growth to projects and grants so the bridge reconciles.
Earning the forecast model's place against a seasonal naive baseline in a rolling back-test.
Carrying the weekly forecast down to daily average concurrent use with its own spread, since the reserve is a low quantile of daily use.
Mapping the 80%-of-days rule to the count.
**Real data to build on**

The Parallel Workloads Archive, whose production cluster logs run from months to several years with submit time, wait time, run time and allocated processors per job, for the long seasonal history. Alibaba's PAI GPU trace (cluster-trace-gpu-v2020) and the Microsoft Philly deep-learning traces cover only weeks to months, so use them for GPU job detail, not for the quarter-to-quarter pattern.

### Which benchmark items were already in our pretraining corpus?

We're about to publish results on a benchmark of 1,319 grade-school math word problems, and a reviewer of our last paper asked how much of the test set our pretraining corpus already contained. I don't want to hand-wave this time. The folder contamination_check/ has the benchmark, the overlap score our dedup tool gave every test item against the corpus index, and 300 items two of us checked by hand last week, mostly from the top of the overlap list. I'd rather list too many than too few, but no more than one in ten of the items we list should turn out to be clean. I need the list of items we should report as contaminated, how many of those you expect are false alarms, how many contaminated items you think we missed, and our accuracy on the rest, stated so it can sit next to the full-benchmark number in the paper.

**Answer shape**

A flagged set with its stated rule, expected false alarms and misses, and an adjusted accuracy with an interval.

**Where the work is**
Modeling precision as a function of overlap score from a hand-checked sample that was not drawn at random.
Setting the threshold to the one-in-ten bar and counting expected false alarms.
Estimating how many contaminated items sit below the threshold, where few were checked.
Reweighting accuracy on the clean items to the full benchmark's difficulty mix, since contaminated problems differ in difficulty.
An interval that carries both the sampling error and the uncertainty in which items are flagged.
**Real data to build on**

The GSM8K test set, and the infini-gram API or the What's In My Big Data indexes over public corpora such as Dolma, RedPajama, The Pile and C4.

### Which headline rules belong in the style guide?

Our editors want a headline style guide and have proposed eight rules: use a number, ask a question, address the reader as you, keep it under 70 characters, name a person, split it with a colon, avoid the word this, and end on a quote. They want to know which ones really earn clicks. We ran a lot of headline tests on the old site between 2013 and 2015, and the archive is in headline_tests/. I'd like back the rules worth keeping, how big each effect is, and what a headline that follows all the kept rules would gain over a typical one. Our bar is that the guide should contain no more than one rule, in expectation, that does nothing.

**Answer shape**

A kept list of rules, each with its effect and interval, and a combined gain with its own interval.

**Where the work is**
Coding the eight features from raw headline text and checking the coding on a sample (numbers written as words, questions without a question mark).
Keeping contrasts inside tests whose arms share an image, since arms often change both.
Estimating the features' effects jointly, since they travel together.
A random-effects model across tests rather than pooled click counts.
Error control matched to the one-dud bar, then the combined gain, which is not the sum of the separate effects.
**Real data to build on**

The Upworthy Research Archive, about 32,000 randomized headline tests with impressions and clicks for every arm. The authors' 2024 correction reports likely randomization problems in about 7,000 tests run between June 2013 and January 2014, so check that window before relying on it.

### Where should the next 3,000 labels go?

We have $12,000 this quarter for human ratings to measure how often our toxicity filter wrongly removes comments, and I need that estimate as tight as possible for the platform overall, not per area. Comments come from six community areas with very different volumes, and two of them need bilingual raters, which cost more. We also have to decide how many raters see each comment. Last quarter's pilot ratings, traffic by area, the rater price sheet and the filter's decisions are in labels_q3/. Tell me how many comments to rate in each area and how many ratings each comment gets, without going over the budget, and what margin of error the platform-wide number will have when we're done.

**Answer shape**

An allocation across six areas plus a ratings-per-comment setting that spends the budget, and the expected margin of the final estimate.

**Where the work is**
Estimating within-area spread from a small pilot, with small areas pulled toward the overall.
Splitting the variance into comment and rater components from pilot comments rated more than once, which decides whether a second rating beats a new comment.
Allocating by traffic share, spread and cost per rating together, with whole-number counts inside the budget.
The expected margin of the resulting estimate, checked by simulating the design.
**Real data to build on**

Jigsaw's Civil Comments data with per-comment annotator counts, and Jigsaw's specialized rater pools dataset with several ratings per comment.

### Where should the three context tiers be cut?

We're pricing three context-length tiers for our assistant product, and tiers are sold per account. Product wants each account's longest typical conversation, meaning its 95th-percentile conversation, to fit in the small tier for half of accounts, the medium tier for 90% and the large tier for 99%. We don't have enough of our own traffic yet, so tiers_2026/ has a public chat log as a stand-in, with conversation text, timestamps and a hashed user field, plus the tokenizer we use. A conversation's length is all its tokens, prompts and replies together, counted with that tokenizer. Send back the three cut points in tokens, each with a range, and the share of all conversations that would run past each tier's limit.

**Answer shape**

Three cut points of a distribution across accounts, each with an interval, and three overflow shares.

**Where the work is**
Counting tokens per conversation across all turns with the stated tokenizer.
Deciding what an account is when the user field is a hashed address that some people share and others change.
Modeling each account's length distribution with partial pooling before reading off its 95th percentile, since most accounts have a handful of conversations.
Cutting the distribution across accounts, with ranges from resampling accounts, not conversations.
Carrying the cuts back to conversation-level overflow shares.
**Real data to build on**

WildChat-1M (conversations with hashed IP addresses and timestamps) and an open tokenizer. LMSYS-Chat-1M has no user field, so it can stand in only for conversation lengths.

### One table of seven years of conference reviews

I'm studying how review scores relate to acceptance at a large machine learning conference over seven years, and step one is a single clean table: one row per submission with its reviews, a score on one common scale where the same value means the same standing among that year's reviews, and the final decision. The raw pulls from the review platform are in openreview_pulls/, one export per year, and they don't agree with each other on much. Please give me the conformed table, a year-by-year reconciliation of submission and acceptance counts against the conference's published statistics with any gap explained, and a short note on how scores from different years were put on one scale and how much that choice matters.

**Answer shape**

A conformed table with year-by-year counts reconciled to the published totals.

**Where the work is**
Mapping each year's export, whose fields and nesting change between platform versions, onto one schema.
Tracing withdrawn, desk-rejected and duplicated records, which sit differently in each export and in the published counts, until each year's gap is explained item by item.
Equating each year's score distribution onto one scale, with the heavy ties on coarse scales handled explicitly; anchoring on decisions instead would build the study's own question into the scale.
Checking how much the equated values move under a second reasonable equating.
**Real data to build on**

The OpenReview API for ICLR submissions, reviews and decisions, and the conference's published acceptance statistics for each year.

### What is behind the nine-point gap on the Spanish exam?

Our multilingual model scores 84.0 on the English version of a general-knowledge exam benchmark and 75.1 on the Spanish version. The regional team is using that gap to argue for a separate Spanish fine-tune, which would take a quarter of their roadmap. I want to understand the 8.9 points before I agree. The folder spanish_gap/ has per-question results in both languages for our model and four others, the translated question files, and the subset of translations that native speakers checked. Give me a bridge from 84.0 to 75.1 with the size of each piece, a range on the part that is really our model, and the subjects where that part is concentrated.

**Answer shape**

A bridge between two totals, with each reconciling item, an interval on the residual model gap and its subject breakdown.

**Where the work is**
Pairing questions across languages and handling the ones present in only one.
Estimating translation defects from the checked subset and carrying them to the rest with their uncertainty.
An item-level model across the five models that separates questions everyone finds harder in Spanish from this model's own gap.
Locating the residual gap by subject without reading noise as signal.
An interval from resampling questions, and a bridge that closes.
**Real data to build on**

Global-MMLU (42 languages, with culturally sensitive and culturally agnostic tags, and professional, post-edited or community-verified translations for 25 of the languages and machine translations for the rest; check which), plus per-question results from open models you run yourself.

### How often should the default model be retrained?

Our loan default model was last retrained eighteen months ago, and its AUC on recent loans has slipped. Retraining costs about six weeks of a modeler's time plus validation, so I want the least frequent schedule, among annual, semiannual, quarterly and monthly, that keeps the model's AUC on new loans above 0.70 in at least 9 months out of 10, with default meaning 90 or more days past due within two years of origination. The historical loan book from 2007 onward, with monthly payment status, is in loan_book/ with our feature code. Tell me the schedule, show me why the next less frequent one fails, and tell me how much AUC we should expect to give up between retrains under the one you pick.

**Answer shape**

One dial setting, with the next less frequent setting shown failing the bar, and an expected decay curve between retrains.

**Where the work is**
Applying the default definition to monthly status, where recent loans have not had time to default.
Projecting immature cohorts' AUC from how older vintages matured.
Replaying retraining over history out of time to estimate decay with model age.
Separating sampling noise in monthly AUC from real decay before the nine-in-ten coverage is computed.
Coverage for each schedule and the decay between retrains.
**Real data to build on**

Freddie Mac's Single-Family Loan-Level Dataset, with monthly performance records for each loan. Lending Club's public loan data for 2007 to 2018 gives issue and last-payment dates rather than monthly status, so time to default has to be derived.

### When is it worth asking the small model first?

Our support assistant answers every customer question with our large model, at about $9.00 per thousand questions, and a small model would cost $0.60. Engineering wants to send every question to the small model first and pass it on to the large one only when the small model isn't sure of its answer. The router sees only the small model's output, not what kind of question it is. Product will sign off only if we can be 90% sure that accuracy on our real question mix stays within one point of large-only. The folder cascade_eval/ has both models' answers, whether each was right, and the small model's output probabilities on 12,000 public benchmark questions from six task families, plus our production traffic share for each family and the vendor price quotes. I need the share of questions we'd pass on, the saving per thousand questions at today's prices, the price ratio between the two models at which the cascade stops saving anything, and which kinds of question carry most of the accuracy risk.

**Answer shape**

Scenarios across the price ratio, with the pass-on share and saving at today's prices, the flip ratio and a per-family risk breakdown.

**Where the work is**
Measuring the small model's calibration in each task family.
Carrying accuracy and pass-on share from the benchmark's family mix to the production mix.
Choosing the threshold on one part of the questions and checking it on another.
Setting it against the upper end of a paired interval on the accuracy loss, which is what being 90% sure requires.
The saving, the flip ratio and the family breakdown that follow once the share is fixed.
**Real data to build on**

RouterBench (per-prompt quality scores and cost for 11 language models on seven public benchmarks) for the accuracy and cost side; for the confidence signal, run a small and a large open model on public benchmarks such as MMLU, GSM8K, ARC and HellaSwag and keep the small model's token probabilities.

---

## Biomedical and Health Sciences

Each item below shows a prompt in the stakeholder's own voice, then three short notes: the shape the answer takes, where the work is (the several hard pieces the data force, which the prompt never names) and real public data to build on. Read them for how a real request asks for several connected results while pinning the question, the outcome and the baseline, and leaving the method, the comparisons and the adjustments to the solver. The requests differ in form on purpose: some list what they need, some ask one question with follow-ups, some describe a failure. Then build your own task on your own data, and do not copy a scenario or its numbers.

#### Domain: Biomedical & Clinical Research

### When will the lung cancer trial reach its 420th death?

I run clinical operations for our phase 3 lung cancer study, and the steering committee has to book the final analysis: database lock, the independent statistician and the regulatory submission slot. The protocol triggers the analysis at 420 deaths. We are at 291, and enrollment closed in March. The committee wants three things. The date we will most likely reach 420, with a window it can plan around at 80% confidence. The expected count at each month-end until then, so it can see early if we are falling behind. And an account of why the vendor's last three projections all came in early, because the monitoring committee's statistician will ask how ours is different. The enrollment log, the blinded survival extract through last month's cut, every earlier data cut, the site activation history and the vendor's projections with their stated assumptions are in the folder. A one-page note and the spreadsheet behind it, please.

**Answer shape**

A date with an 80% window, the expected death count at each month-end, and a diagnosis of the earlier projections.

**Where the work is**

Deaths reach the database late, and how late has to be measured by comparing what each earlier cut showed with what later cuts filled in. The hazard changes over follow-up, so a constant rate has to be tested rather than assumed. Withdrawal and loss to follow-up compete with death. The projection method has to be chosen by re-running it at earlier cuts and scoring it against what arrived. Each vendor miss then has to be traced to a specific stated assumption, which the earlier cuts confirm or rule out.

**Real data to build on**

Patient-level oncology trial arms from Project Data Sphere, enrollment and completion dates from ClinicalTrials.gov through the AACT database, and SEER survival by stage for hazard shapes.

### How fast do people with ALS actually lose function?

We are designing an ALS trial that will enroll only faster progressors, and our statisticians and clinicians disagree about what a typical year looks like. I need the distribution of 12-month change in the functional rating score for two groups: patients in the pooled database who would pass our screening criteria, and everyone else. For each group, the median, the quartiles and the share who lose 12 points or more, describing everyone as if each were followed for the full twelve months. The two natural history papers people keep citing give different numbers; say which of your figures each one is closer to and why they differ. The pooled trial database extract, our screening criteria and both papers are in the folder. A short methods note for the protocol team and one table.

**Answer shape**

Cuts of a distribution for two groups: the median, the quartiles and the share past one cut point, each with an interval, plus a reconciliation with two published figures.

**Where the work is**

The screening criteria have to be applied to records pooled from many trials, which may not all record the same fields. Two versions of the rating scale have to be put on one footing. The patients who decline fastest die or drop out first, so completers understate decline, and slopes from irregular visits with rater noise call for a joint model of decline and dropout. The two papers then have to be reconciled with the new figures by population and by method, one difference at a time.

**Real data to build on**

PRO-ACT (the Pooled Resource Open-Access ALS Clinical Trials database, free after registration), which mixes ALSFRS and ALSFRS-R records and includes death and dropout, and ClinicalTrials.gov eligibility criteria from past ALS trials.

### Which 25 genes go on the validation panel?

Our lab can validate 25 genes by qPCR next round. We want the 25 most strongly changed between tumor and adjacent normal tissue in the cancer we study, by a fold change that would hold up in our own patients. My postdoc pulled tumor and normal expression from the public consortia; her list and the sample sheets are in the folder. Send the 25 in order with the effect you expect for each, the next five in line, and one line for every gene on her list that you leave off, saying why. A spreadsheet is enough.

**Answer shape**

A ranked list under a cap of 25, with expected effects, the next five and a reason for each disagreement with an earlier list.

**Where the work is**

Most normal samples come from a different consortium and processing pipeline than the tumors, so source is entangled with tissue status, and the few adjacent normals sequenced alongside the tumors are what let the analyst estimate and remove the source effect. Tumor samples differ in how much normal tissue they contain, which dilutes some fold changes more than others. Low-count genes post extreme raw ratios, so the ranking needs shrunken fold changes. Each dropped gene then needs its own reason, traceable to one of those steps.

**Real data to build on**

recount3 (TCGA and GTEx processed one way), the GDC portal for TCGA and GTEx for normal tissue.

### What nodule size should trigger a short-interval scan?

Our lung screening program brings people back for a three-month scan when the largest nodule on their baseline CT reaches a size cutoff. Radiology wants a higher cutoff to cut call-backs; oncology worries about missed cancers. The board has agreed what it wants: the largest cutoff, in whole millimetres as our own radiologists measure, at which we would still call back at least 90% of the people diagnosed with lung cancer within a year of their baseline scan. Give the board that cutoff, the call-back rate it brings, how confident we can be that it really clears 90%, and what the cancers it would miss looked like at baseline. The screening extract with the cancer follow-up file is in the folder, along with our radiologists' re-reads of a sample of those baseline scans from last spring. One page for the board.

**Answer shape**

One dial setting in whole millimetres, with its sensitivity, its probability of clearing the floor, the call-back rate and a profile of the missed cancers.

**Where the work is**

The outcomes are tied to the original readers' diameters, but the rule will run on the program's radiologists' measurements, which differ by reader and grow noisier with nodule size and for part-solid nodules, so the cutoff has to be set through a measurement-error model fit on the scans both groups read. The person, not the nodule, is the unit. Only cancers whose follow-up window is complete count. At whole-millimetre steps, a one-millimetre systematic difference moves the answer, so the sensitivity needs an interval before anyone can say the floor is cleared.

**Real data to build on**

NLST (NCI Cancer Data Access System, by project application) with nodule diameters and cancer follow-up, and LIDC-IDRI on The Cancer Imaging Archive, where four radiologists annotated each scan, for real between-reader differences. Anything you construct on top must follow those reader patterns across all nodules, not only near the cutoff. The American College of Radiology's Lung-RADS categories give context.

### One table from every trial that posted results

We are writing a systematic review of a drug class for chronic kidney disease, and the guideline panel wants every completed trial that posted results to the registry, not only the published ones. It needs one table with a row per trial arm: change in eGFR from baseline to 12 months, the number analysed and the source of each figure. Every count has to tie to the trial's posted participant flow, so the panel can audit any row. Then a pooled difference against placebo with its interval, a list of every registered trial you left out with the reason, and whether the trials that never reached a journal look different from those that did. The registry download, our search log and the publications we found are in the folder.

**Answer shape**

A conformed arm-level table whose counts reconcile to each trial's posted participant flow, an exclusion log, one pooled estimate with an interval and a published versus unpublished comparison.

**Where the work is**

Registry outcomes arrive as adjusted means with standard errors, medians with ranges, different time frames and different analysis populations, so conforming them needs estimation choices checked against trials that report both forms. Analysis populations differ from enrolled counts, and each row has to reconcile to the flow anyway. Multi-arm trials share a control that must not be counted twice. The pooled estimate has to allow for between-trial heterogeneity, and the published versus unpublished comparison rests on few trials, so its interval decides what can be said.

**Real data to build on**

AACT (the Clinical Trials Transformation Initiative's copy of ClinicalTrials.gov results), PubMed for matching publications and the EU Clinical Trials Register.

#### Domain: Epidemiology & Public Health

### Which hospitals' respiratory reports should be held before release?

I manage the state's weekly hospital respiratory dashboard. Before each Friday release my team holds the submissions that are probably wrong and calls the hospital, and we can make about 15 calls a week. Over the past year we held reports that were fine and published some that plainly were not, two of which ended up in the newspaper. Build me a check we can run every week. I want to see which of last year's submissions it would have held, how many holds a typical week produces, how often a hold turns out to be a false alarm, and which of last year's bad reports it would still have let through. Two years of weekly submissions, our hold log with the outcome of each call and the hospital bed file are in the folder. A short memo and the code.

**Answer shape**

A flagged set with a stated rule, its expected weekly hold count, its false-alarm rate and a list of misses.

**Where the work is**

Hospitals differ in size and in how noisy their counts are, and counts are seasonal and autocorrelated, so each hospital needs its own expected value and spread. Reporting requirements changed during the period, so the baseline has to survive a definition change. A real surge has to be told from a reporting artifact by comparison with neighbouring hospitals. The hold log only records outcomes for reports that were held, so estimating the false-alarm rate needs care about which reports were ever checked. The rule has to be calibrated on weeks it was not tuned on.

**Real data to build on**

HHS facility-level hospital capacity and respiratory reports on healthdata.gov, NHSN Weekly Hospital Respiratory Data on data.cdc.gov (reporting was voluntary from May to October 2024) and CMS hospital bed counts.

### Why do people in our county die younger than across the river?

Life expectancy at birth in our county is 5.8 years below the county across the river, and the county commission has asked the health department to explain the gap before it sets next year's prevention budget. Commissioners want to see how many of those years come from deaths at which ages and from which causes, in a chart they can read in a minute, with the table behind it. Two of them have already asked follow-ups: has the gap widened over the last five years, and which causes can we be confident about rather than ones that just had a bad year? Five years of death records for both counties and the population estimates are in the folder.

**Answer shape**

A bridge from one life expectancy to the other, split into age-by-cause contributions that sum to the gap, with intervals and a five-year trend in the gap.

**Where the work is**

Small counts make the oldest age groups unstable, and how the open-ended last interval is closed moves the total. The gap has to be split with a decomposition whose pieces add up exactly, first by age and then by cause within age. Each piece needs an interval, which the small counts make wide enough to change which causes can be called the main ones. The trend question repeats the whole machinery year by year, where single-year noise can manufacture a widening that is not there.

**Real data to build on**

CDC WONDER underlying and multiple cause of death files (county cells under 10 deaths are suppressed, so choose large counties or broad cause groups), NCHS life tables, the United States Mortality Database and Census population estimates.

### How many respiratory admissions should the region staff for?

The regional hospital coordinating group sets surge staffing four weeks at a time and contracts agency nurses on that basis. Last winter we over-hired in December and ran short in February. For the coming season we want a weekly forecast of respiratory admissions across our 22 hospitals, eight weeks ahead, with a range we can staff to at the 80% level, updated each Monday. Five seasons of weekly admissions, the state's testing data and last year's forecasts from our consultant are in the folder. Before we switch, show us how your forecast would have done last winter against the consultant's, judged by how often actual admissions fell inside the range and how wide the range was, and tell us what went wrong in December and in February.

**Answer shape**

An eight-week forecast path with an 80% band, its out-of-sample score against a stated alternative, and an explanation of two specific misses.

**Where the work is**

Seasons differ in timing and size, so the model has to be chosen by scoring held-out seasons for coverage and interval width against simple baselines. Admissions lag test positivity by a varying amount. Reporting rules changed between seasons, and some hospitals have gaps, so the regional series has to be rebuilt consistently before anything is fit. The comparison with the consultant only counts if each Monday's forecast uses only what was known that Monday. The two misses then have to be traced to their causes in the data.

**Real data to build on**

The CDC FluSight forecast hub (target data, baseline and ensemble forecasts), NHSN hospital respiratory data and NREVSS test positivity.

### How many kindergartners are in schools below 95% on measles shots?

After last month's measles case, a board member asked me how many of the county's kindergartners attend schools where fewer than 95% of their classmates have both measles doses, and whether that number has grown. I could not answer. Our epidemiologists have only ever used the county summary, because the state's school-by-school kindergarten files change shape almost every year. So I need two things. First, one table with every school in the county for every fall the state has school-level files, giving enrollment and the children up to date, admitted conditionally, overdue and exempt, on one set of definitions, with county totals that match the state's published summaries or come with the reason they don't. Second, from that table: how many kindergartners were in schools below 95% each fall, which schools have been below it in most years, and whether it is the same schools year after year or a changing set. The folder has the state's school-level files as downloaded, its annual summary reports, and the school directories for public and private schools.

**Answer shape**

A linked school-by-year table on one set of definitions, reconciled to published totals, then the number of kindergartners in schools below 95% each fall, the persistent schools and a measure of turnover.

**Where the work is**

The state publishes the years in separate files whose columns, category names and spellings, school code lengths and exemption categories differ, and the 2016 law ending personal-belief exemptions changed which categories exist at all, so building one set of definitions means mapping every category, not renaming columns. Schools open, close, merge and change codes, so linking them across years needs the directories as well as names. Small schools are suppressed and some schools never report, and both have to be bounded rather than dropped, since nothing says they look like the schools that do report. The county totals then have to reconcile to the summaries, with each gap traced. Whether a school sits below 95% depends on its count of children with both doses over its enrollment, which for small schools moves with one or two children, so the count of kindergartners below the line needs a range, and the persistence question has to separate real repeat offenders from schools that hover at the edge.

**Real data to build on**

The California Department of Public Health's School Immunizations in Kindergarten by Academic Year on the CHHS Open Data Portal (school-level from 2013 to 2014, in three files with different layouts and category names, schools under 10 kindergartners left out and extra suppression from 2016 to 2017; earlier years on the Shots for School site), CDPH annual kindergarten assessment summary reports, the California Department of Education public and private school directories for school codes, and CDC SchoolVaxView for state totals.

The prompts above leave every modelling choice to the solver. Here is one request written both ways, so the difference is easy to see.

### Natural versus over-specified prompt
Natural prompt

I run clinical operations for our phase 3 lung cancer study. The protocol triggers the final analysis at 420 deaths, we are at 291 and enrollment closed in March. The steering committee wants the date we will most likely reach 420 with an 80% window, the expected count at each month-end and why the vendor's last three projections came in early. Everything we have is in the folder. A one-page note and the spreadsheet behind it.

Over-specified prompt

I run clinical operations for our phase 3 lung cancer study. The protocol triggers the final analysis at 420 deaths and we are at 291. Fit a piecewise exponential model, treat withdrawals as a competing risk, allow for deaths reaching the database about two months late and back-test against the last three cuts before you give us a date and an 80% window.

Why it matters

Same decision, same threshold. The second version names the model, the competing risk, the reporting lag and the validation, so the runs follow the instructions and pass. The first asks for several results and leaves all of that to the solver, which is where a careful but hurried projection falls short at more than one point.

#### Domain: Pharmacology, Pharmacoepidemiology & Safety

### Which generic injectables should we stock up on before they go short?

I run purchasing for a 900-bed hospital. We have the shelf space and cash to build safety stock for 15 generic injectables this quarter, and I want the 15 most likely to go into shortage in the next six months. Last year we guessed from news and supplier calls and caught only a third of the shortages that hit us. Quarterly public sales prices for these products, the product and manufacturer files, our order history and five years of shortage lists are in the folder. I need the 15 in order, the signal behind each one, and the hit rate this approach would have had in each past year.

**Answer shape**

A ranked list under a cap of 15, with the evidence for each and a back-tested hit rate by year.

**Where the work is**

The public price series is lagged, published by billing code and has to be mapped to products and manufacturers through a crosswalk that changes over time. Billing units differ across products of the same molecule. A price move only means something against that product's own volatility on a log scale, and manufacturer exits have to be counted from the product files. The ranking rule has to be chosen by back-testing on held-out years against the official shortage listings, using only what was published before each test date.

**Real data to build on**

CMS Medicare Part B Average Sales Price files and the ASP NDC-HCPCS crosswalk (quarterly, covering most physician-administered injectables), NADAC on data.medicaid.gov for the few injectables also sold at retail, the FDA Drug Shortages Database, the ASHP drug shortage list and the FDA NDC Directory for manufacturer counts.

### Below what net price can Medicaid cover the new obesity drugs?

Our state Medicaid program is deciding whether to cover GLP-1 drugs for obesity, not only for diabetes. The legislature has capped new pharmacy spending at $60 million a year. The manufacturers will negotiate supplemental rebates, so the real question is price: below what net monthly price does obesity coverage stay under the cap in each of the next three years? I need that price, how it moves if uptake runs as slow or as fast as in the slowest and fastest states that already cover it, and which of our assumptions moves it most, in a one-page brief for the budget committee with the workbook behind it. Our pharmacy claims, enrollment counts and the uptake figures other states have published are in the folder.

**Answer shape**

Scenarios with the flip point: the net monthly price at which spending meets the cap, by year, under base, low and high uptake, plus the assumptions ranked by influence.

**Where the work is**

The eligible population comes from survey prevalence of obesity and related conditions applied to enrollment, with the survey design carried through. Uptake curves come from states that already cover, where supply shortages held down observed use. People stopping treatment shapes cost per enrollee. The flip point has to be solved through all of it for each year, and each assumption swung over a defensible range to rank its influence.

**Real data to build on**

Medicaid State Drug Utilization Data, NHANES body measures, conditions and health insurance (including Medicaid coverage) with design weights, the FDA Drug Shortages Database for shortage periods and Medicaid enrollment reports.

### Which of the reports about our drugs point to something new?

I run drug safety for a company with 12 marketed products. Every quarter the public adverse event files give our safety committee a long printout of drug-event pairs reported more often than expected, and most of them turn out to be nothing. Last year we spent months on two of them and still learned of a real problem from the regulator's request to change a label. I want a better account. For each product, the drug-event pairs that stood out at any point in the last eight quarters, the quarter each first stood out, and a call on each: still standing after everything you can rule out, explained away (and by what), or too thin to call. Then, for each safety label change on our products since 2016, how many quarters ahead of it a review done your way would have raised the issue, if at all. The folder has the quarterly files since 2012, our product list with every brand and generic name, and the label change history.

**Answer shape**

A dated set of flagged drug-event pairs per product, each called standing, explained or too thin with the reason, plus a lead time against each past label change.

**Where the work is**

The quarterly files carry every version of every case, so cases have to be collapsed to their latest version and duplicates sent by different reporters linked before anything is counted. Drug names arrive as free text, in brand, generic and misspelled forms, and have to be mapped to ingredients. One clinical problem is often reported under several related event terms, which have to be grouped. Pairs with few reports post extreme ratios, so disproportionality needs shrinkage, and the expected count has to come from drugs used for the same disease, or events caused by the disease itself will stand out. Each surge has to be dated and traced to where its reports came from, which the reporter field alone does not reliably show. The back-test only counts if each quarter's review uses the files as they stood that quarter.

**Real data to build on**

FDA Adverse Event Reporting System quarterly data extract files (published quarterly since 2004, with structure revisions in late 2012 and 2014; every case version carries its version number and the reporter's occupation code), the openFDA drug event API, NLM RxNorm for drug names, and FDA's Drug Safety-related Labeling Changes database, which covers approved safety labeling changes from January 2016 for NDAs and CDER-regulated BLAs, not generic drug labels.

#### Domain: Healthcare Delivery & Health Economics

### Where in the donation process did we lose ground?

Our organ procurement organization fell from the top performance tier to the middle one this year, and the board wants to know where in the process we lost donors: hospital referrals, timely evaluation, family approach, authorization, recovery or placement. Each department has its own theory. I need the stage that accounts for most of the drop, how many donors each stage cost us against last year, and whether the change came from our own process or from a shift in which hospitals and patients we were referred. A short deck for the board with the tables behind it. Three years of our referral and case records, the public performance reports and our hospital list are in the folder.

**Answer shape**

A funnel, with donors lost at each stage, the stage that accounts for most of the fall, and a split between referral mix and process.

**Where the work is**

Referral records have to be followed through each stage, with cases that skip or repeat stages handled consistently. Each stage rate has a moving denominator, so a fall at one stage can come from a change in who entered an earlier one. The referring hospitals and patients changed, which has to be separated from the organization's own performance. The performance measure's denominator comes from death certificate counts that arrive late. The drop has to be attributed across stages with a decomposition that sums to the total and does not depend on order.

**Real data to build on**

ORCHID on PhysioNet (credentialed; referral-level records that follow each referral through the donation stages at several organ procurement organizations), SRTR OPO-specific reports, CMS OPO performance data (donation and transplant rates by organization, with denominators from CDC death certificate data) and OPTN deceased donor data.

### How many observation beds should we staff on each weekday?

We are opening a 24-bed observation unit next to the emergency department and need a staffed-bed schedule by weekday and shift for its first year, because nurses are scheduled in six-week blocks. The CFO's condition is that no more than 5% of observation patients wait over two hours for a bed, at the lowest staffed bed-hours that meets it. Three years of emergency visits with arrival and disposition times, the stays of patients placed in observation on the floors and the nursing cost table are in the folder. The schedule, the expected share waiting under it, what it saves against staffing all 24 beds around the clock, and any months when the schedule should change. A one-page note for the nursing director.

**Answer shape**

A schedule under capacity: staffed beds by weekday and shift, with the expected share waiting over two hours, the saving against a flat baseline and the months that need a different schedule.

**Where the work is**

The visits that would have gone to the new unit have to be identified from historical dispositions. Arrivals vary by hour, weekday and season, and stays are long-tailed and depend on arrival time, so averages understate peak occupancy. Occupancy has to come from a simulation or time-varying queueing model validated on held-out months. Staffing has to be set on the tail of waits, not the mean, and the seasonal check repeats that for each block of months.

**Real data to build on**

MIMIC-IV-ED and the MIMIC-IV admission and transfer tables, which mark observation stays (credentialed through PhysioNet; read how the de-identification shifts dates before you rely on weekday and season), CMS Care Compare emergency department timing measures and HCUP State Emergency Department Databases.

### Why did our Medicare payment per inpatient stay jump?

Medicare inpatient payment per discharge rose 7.5% last year at our two hospitals, against a 3% rate update. Finance is pleased; compliance is nervous, because an unexplained jump like this is what outside auditors look at. Before the audit committee meets I need a bridge from the rate update to the actual rise, the diagnosis group family that accounts for most of the gap, and a straight answer on whether the coding within families has moved further than at comparable hospitals. Four years of payments by diagnosis group, the payment rate files and our coding audit notes are in the folder. A short memo with a bridge chart.

**Answer shape**

A drill-down to one leaf, the diagnosis group family that explains most of the rise, with a bridge from the rate update to the actual change and a peer comparison.

**Where the work is**

Group weights and wage index change every year, so each year's payments have to be put on one basis. Payment per discharge mixes the rate update, shifts between condition families and shifts within a family between severity levels, and these have to be separated with an order-independent decomposition. Small groups move by chance from year to year, and groups below the reporting floor are missing. The within-family severity shift has to be compared with a defensible peer group's trend to tell coding practice from a sicker case mix.

**Real data to build on**

CMS Medicare Inpatient Hospitals by Provider and Service (payments and discharges by diagnosis group, hospital and year; groups with fewer than 11 discharges at a hospital are left out), the IPPS final rule tables for group weights and wage index, and HCRIS cost reports.

### What do the hospitals our members use actually charge our plan?

I manage benefits for a coalition of public employers with 140,000 members, and our health plan contract comes up for renewal next year. Our consultant says hospital prices in the region vary threefold for the same service; the plan calls that an exaggeration. The hospitals now post their negotiated rates, so I'd like our own answer. For the 25 services on the attached list (imaging, deliveries, joint replacements and outpatient procedures) at the 30 hospitals our members use, I need the price each hospital has agreed with our plan, in dollars, built from what the hospitals posted. Then how each price compares with what Medicare pays that same hospital, the spread across hospitals for each service, where the posted prices disagree with what our claims show we paid, and a list of everything you could not price and why. The folder has each hospital's posted file as we downloaded it in October, our plan's product names, our claims summary by hospital and service, and the Medicare payment files.

**Answer shape**

A price grid of hospitals by services in dollars for one plan, each price as a multiple of Medicare's payment, the spread for each service, a check against paid claims and an unpriced list with reasons.

**Where the work is**

The files arrive in several layouts (tall and wide CSV, JSON, some still in formats from before the required template), and the plan appears under many product names that have to be matched to the one our members hold. Rates come as dollar amounts, percentages of charges or algorithms, per case, per day or per service, so turning each into a dollar price for a defined service needs the hospital's own charges, a typical length of stay or the posted allowed amounts, and each choice has to be documented. Services are coded differently, inpatient by diagnosis group and outpatient by procedure code with packaged items, so each service needs one bundle definition before prices compare. Medicare's payment has to be computed for each hospital with its own wage index and adjustments, not taken from a national rate. The claims check then shows which posted figures can be trusted and which the plan is not actually paying.

**Real data to build on**

Hospital machine-readable files posted under the CMS Hospital Price Transparency rule (the CMS template was required from July 2024, an estimated allowed amount for percentage and algorithm rates from January 2025, and allowed-amount percentiles in its place from January 2026, so check which version each file follows), the CMS hospital price transparency data dictionary on GitHub, and Medicare IPPS and OPPS payment files for diagnosis group weights, wage indexes and outpatient payment rates.

#### Coverage at a glance

### Every prompt on this page, by analysis type and answer shape
Prompt Type Shape
420th death Forecasting A date with a window, monthly path, miss diagnosis
ALS decline Descriptive Cuts of a distribution for two groups
Validation panel Comparative Ranked list under a cap
Nodule cutoff Decision Support One dial setting with its confidence
Registry results Conformation (ETL) Conformed, reconciled table
Report holds Data Quality & Monitoring Flagged set, false-alarm rate, misses
Life expectancy gap Comparative Bridge between two totals
Respiratory staffing Forecasting Forecast path with a band, scored
Kindergarten coverage Conformation (ETL) Linked school-by-year table, then a count below a line
Shortage stock Anomaly Detection Ranked list under a cap, back-tested
Obesity drug price Decision Support Scenarios and the flip point
Controlled-drug change Causal Estimate vs a bar (yes/no)
Signal review Anomaly Detection Dated flagged set, a call on each, lead times
Donation funnel Root-Cause Funnel of stages
Observation beds Decision Support Schedule under capacity
Payment jump Root-Cause Drill-down to one leaf
Negotiated prices Conformation (ETL) Price grid against a per-hospital baseline

---

## Economics and Quantitative Social Science

Each card shows a prompt in the stakeholder's own voice, then three short notes: the shape of the answer, where the work is, and real public data where the difficulty already exists. Every prompt asks for several results, but not the same ones in the same order: a nowcast and its track record, a bridge and a back-test, a rule and what it removes, a schedule and the hours it still misses. The hard work sits in different places too, from building one clean table out of many filings to tracing breaks in an administrative series. Read them for how the prompt pins the question and hides the method, then build your own on your own data. Do not copy a topic, a voice or a structure.

### What a prompt pins, and what it leaves out

A prompt fixes the business question, the outcome and the baseline or bar: who is asking, what they will decide or publish, what they need back, and what is in the folder. It asks for the set of results the stakeholder really needs, so the work spreads across the analysis instead of hanging on one step. It never names the method, the comparison group, the adjustment or the thing that goes wrong, and it never says "be careful about" anything. The solver discovers all of that from the data. If the answer depends on a phenomenon, the phenomenon is in real data, across the whole folder, not planted in the units that decide it.

#### Domain: Economics & Econometrics

### Which contribution schedule are we on for the next two years?

I run the actuarial unit in the state's unemployment insurance division. Employer tax rates come off one of six contribution schedules, and the schedule is set each year by the trust fund balance against covered wages on the computation date. The governor's office is about to put out a business tax message. I need a quarter-by-quarter path of the fund balance for the next three years with a range I would stand behind, the schedule employers will face at each of the next two computation dates with how likely each is, and the first quarter, if any, in which the fund would cross into a higher schedule. The policy director will ask which of our assumptions that quarter depends on most, and how our forecasts in past years held up, so answer both. A workbook and a one-page memo. The folder has weekly initial and continued claims since 2005, our monthly and quarterly benefit, contribution and trust fund reports to the Labor Department, covered wages, the schedule table from statute and our forecasts from the last ten years.

**Answer shape**

A forecast path of the balance with a band, the schedule at each computation date with its likelihood, the trigger quarter, its most sensitive input, and a track record of past forecasts.

**Where the work is**
Reconciling the fund's flows from the federal reports, separating federally funded pandemic benefits that never touched the fund from regular benefits, along with loans and their repayment.
Choosing a claims model out of sample against simpler alternatives across the 2020 break, rather than on fit.
Carrying claims error through duration and weekly benefit amounts into the balance, where the error grows with the level of claims, so the band has honest coverage.
Turning the balance path into schedule probabilities, including the feedback when a higher schedule raises contributions.
Scoring the office's past forecasts and ranking the inputs by how far each moves the trigger quarter.
**Real data to build on**

Labor Department weekly claims (ETA 539), the monthly ETA 2112 UI financial transaction summaries and the UI data summary; Treasury trust fund balance reports; QCEW covered wages; state statutes with published schedule tables.

### Why do our two measures of county income disagree?

Commissioners keep asking me which number is right. Federal personal income for the county grew 21 percent from 2019 to 2022, and the adjusted gross income on tax returns filed from the county grew 34 percent over the same years. Our revenue forecast leans on the first, and the treasurer's office quotes the second. I don't want a lecture on definitions. I want a bridge, line by line in dollars, from one total to the other for 2019 and for 2022, and which lines opened up the gap between those years. Whatever you can't place, show as a residual and tell me how big it is. Then settle the practical question: over the last ten years, which measure would have forecast our local income tax receipts better? Everything I could pull is in the shared folder: the county income tables, the IRS county, ZIP code and migration files, population estimates, the survey tables we usually use and our receipts since 2012.

**Answer shape**

Two bridges between totals, a table of which lines widened the gap, the residual stated, and a forecast comparison of the two measures against receipts.

**Where the work is**
Estimating each bridge line (transfers, employer contributions, capital gains, residence versus workplace, people who do not file) from a different source.
Checking how each year's files treat returns filed only to claim stimulus payments, which drew people who do not usually file onto the rolls.
Ordering and allocating interacting lines so the residual stays small across reasonable choices.
Attributing the change in the gap between the two years to lines.
Aligning tax years with the county's fiscal years and lags before the forecast comparison means anything.
**Real data to build on**

BEA local area personal income (CAINC tables) and the national comparisons of personal income with adjusted gross income that BEA has published in the Survey of Current Business; IRS Statistics of Income county, ZIP and migration data; Census population estimates; ACS.

### What fee should the state retirement savings program charge?

The state's automatic retirement savings program opens to employers next July, in three waves by employer size. The board has to set the annual asset fee before launch, and it has said it wants the lowest fee at which fee income covers the program's full annual costs in year five, so no further appropriation is needed after that. Board members keep citing the states that launched before us, and their numbers are not comparable as quoted, so I also need those states put on one footing. The record-keeper's cost bid, our employer counts by size and industry, the monthly program reports from every state that has launched one of these, and the coverage data from our feasibility study are attached. Give me the fee in basis points, accounts and assets by year behind it with a range, a comparison table of the other states, and a short note the board chair can present.

**Answer shape**

One dial (the fee) with the five-year path of accounts and assets and its band, plus a comparison table of earlier programs on a common basis.

**Where the work is**
Putting other states' reports on one footing, since registered employers, funded accounts and participation are defined differently and change over time.
Projecting later waves of small employers, which have not finished registering, from waves that have.
Separating wave effects (employer size) from state effects, so pooling the early large-employer waves does not inflate assets.
Modeling dormant accounts and contribution levels, with uncertainty that grows with assets.
Solving for the break-even fee in year five and showing which assumption moves it most.
**Real data to build on**

OregonSaves, CalSavers and Illinois Secure Choice program reports and dashboards; Census Statistics of U.S. Businesses; BLS National Compensation Survey retirement access tables; CPS ASEC pension coverage.

### How much of our job growth survives the rewrite?

Quick one before the economic council meets. Our monthly payroll count has said all year that we are adding jobs faster than the nation, and every March the count gets rewritten against the unemployment insurance records. Last year's rewrite took away a large share of what we had announced. I want to walk in with our own estimate: the revised level for last March and for the latest month, for the state, each major industry and our five largest metro areas, with ranges. Then over-the-year growth once the rewrite is applied, next to the nation's, and which industries account for most of the change. One table and one slide, plus a paragraph on how good estimates like this have been in past years. The folder has every monthly vintage of the state and metro job counts since 2010, the quarterly unemployment insurance employment counts as they were released, our claims and new-business filings, and the published rewrites for every past year.

**Answer shape**

A nowcast of a revision with bands by industry and metro, restated growth against the nation, a contribution table, and a track record.

**Where the work is**
Lining up the payroll vintages with the quarterly insurance counts as they were known at each past date, with their seasonal and coverage differences.
Estimating the revision for the quarters already in hand, then extending it to the months the insurance records do not cover yet.
Making the industry and metro estimates add to the state total.
Back-testing the whole procedure against past years' published rewrites, so the ranges have measured coverage.
Attributing the revision to industries and restating growth.
**Real data to build on**

BLS Current Employment Statistics state and metro data and its annual benchmark notes; the Quarterly Census of Employment and Wages; the St. Louis Fed's ALFRED vintages; the Philadelphia Fed's early benchmark estimates as an outside check on the statewide total (they cover all 50 states and DC, not metro areas; check what industry detail they publish).

#### Domain: Political Science & Public Policy

### How many different people gave to each House candidate?

We want to publish, for every U.S. House candidate in the state last cycle, how many different individuals gave them money and what share of those people gave $200 or less in total, next to the same figures from the cycle before. Readers will check us against the committee reports, so every candidate's donor table has to add back to the individual receipts the committee reported, with any money that can't be tied to a person shown as its own line, and where we can't be sure two records are the same person, the count should say so with a range. Flag the candidates whose numbers we should be least confident in, and say why. The folder has the FEC bulk files for both cycles (individual contributions, committee summaries and candidate-committee links), plus the state's own campaign finance export for candidates who also ran for state office. Send a clean donor-level table and a candidate summary we can put in a graphic.

**Answer shape**

A conformed donor table with totals reconciled to each committee, a candidate summary with ranges for two cycles, and a short list of low-confidence candidates with reasons.

**Where the work is**
Removing double counts, since a gift passed through a conduit appears in both the conduit's filings and the candidate's.
Linking one person across name, address and employer spellings, with an error rate measured on a hand-checked sample.
Reconciling each candidate's table to reported receipts, with money that was never itemized as its own line.
Turning linkage uncertainty into ranges on counts and small-donor shares.
Linking donors across the two cycles for the comparison, and ranking candidates by how much their counts depend on uncertain links.
**Real data to build on**

FEC bulk data (individual contributions, committee summaries, candidate-committee linkage); state campaign finance portals.

### Who lost the vote when the county closed polling places?

In 2022 the county closed 38 of its 212 election-day polling places. Before the board votes on a second round for 2026, it wants to know who that cost. I need how much turnout the closures cost, counting every way of voting, broken out by how much farther each voter's assigned location moved (no change, under a mile, one to three miles, more than three) and by age (18 to 29, 30 to 64, 65 and over). A grid the board can read in one look, with a range in each cell. The board will also ask which of the 38 closures did the most harm, so rank them. And a page on how much to trust all of it. The voter file with vote history and method, both years' precinct-to-location lists, geocoded addresses and the road network are in the folder.

**Answer shape**

A grid of cells (distance band by age group) with a band in each, a total, and a ranking of the 38 closures by turnout cost.

**Where the work is**
Measuring each voter's change in road distance from both years' assignments, with movers handled so the change is defined at baseline.
Building comparisons from nearby voters whose location did not change, matched on their own turnout history, since distance changes follow geography.
Netting out voters who switched to mail or early voting, so the drop at the polls is not read as lost votes.
Pooling thin cells with bands that show it.
Rolling voter-level losses up to closures and ranking them with intervals.
**Real data to build on**

Statewide voter files with vote history by method (North Carolina, Florida); North Carolina's published polling place files; the EAC Election Administration and Voting Survey; Census TIGER road files.

### Which agencies are splitting purchases to stay under the quote limit?

Any purchase over $5,000 needs three written quotes; under that, an agency can buy on a card. My office can open eight purchasing reviews this year, and I want them where purchases pile up under the limit more than ordinary buying would explain. Give me the eight agencies in order, roughly how many dollars each one pushed under the limit and since when, how you decided, and how many of the eight you would expect to turn out to be nothing. The folder has five years of card and voucher transactions for all 140 agencies, the vendor file and each agency's annual spending.

**Answer shape**

A flagged set of eight with the stated rule, the excess dollars and start date for each, and an expected number of false alarms.

**Where the work is**
Cleaning the transactions: reversals, refunds and one vendor under several names.
Estimating for each agency what its amounts would look like near the limit without the rule, separating bunching from round-number pricing and catalog prices.
Linking purchases from the same vendor within a few days whose amounts together pass the limit, as a second line of evidence.
Controlling false discoveries across 140 agencies, where small agencies have noisy amount distributions.
Dating when each flagged agency's excess began.
**Real data to build on**

State open checkbook portals (Ohio Checkbook, Texas Comptroller expenditure data, PennWATCH); Oklahoma's purchase card transactions on its open data portal; USAspending.gov contract award data around the federal simplified acquisition threshold.

### How much of our Medicaid drop is real?

Since renewals restarted in spring 2023, our monthly Medicaid enrollment count has fallen by about a fifth, but the line has jumps that don't match our renewal calendar, and the legislature is writing next year's budget off it. Before the fiscal note goes out I need a clean series: every break in the count with its month, its size and what caused it, and the series rebuilt without them. On the rebuilt series, split the real decline by county between people found ineligible and people closed for paperwork. Then give me where enrollment settles over the next 18 months, with a range, and list the counties whose numbers still don't make sense. The folder has our monthly enrollment extracts since 2019, the renewal outcome reports we filed with the federal government, the eligibility system's release notes, county caseload reports with closures and reopenings by reason, the federal monthly enrollment data and our population estimates.

**Answer shape**

A timeline of breaks with sizes and causes, a rebuilt series, a decline split by reason and county, a forecast path with a band, and a list of unexplained counties.

**Where the work is**
Reconciling the state extracts with the federal monthly figures, which may count different groups (children's coverage, partial-benefit groups, retroactive months) on different dates.
Finding and dating each break and tying it to a release note or a definition change, while keeping renewal-driven declines in the series.
Splitting closures by reason and county from reports whose categories do not line up month to month, net of reopenings.
Forecasting the settled level with renewal cohorts still to cycle through.
Screening all counties for patterns the rebuilt series does not explain.
**Real data to build on**

CMS Medicaid and CHIP monthly enrollment data; CMS unwinding data reports with renewal outcomes by state; state Medicaid unwinding dashboards, several with county detail (check what yours reports); Census population estimates.

#### Domain: Sociology & Demography

### Why does the Census estimate say we are shrinking?

The Census Bureau's latest estimate has the city losing about 2,900 residents since 2020. Our building department says we added roughly 1,700 homes over the same years, and nobody here believes we lost people. The council will file a formal challenge only if we can show what the gap comes from and that it holds up. Rank what accounts for the difference between the Bureau's number and ours, with the share of the gap each part explains and how solid each one is; give us our own population figure with a range; and tell us what the Bureau's next vintage is likely to do to its number on its own. A memo of four pages or fewer with the supporting workbook. The folder has every Bureau estimate vintage since 2020 for the city and the county, with the county's components of change, our permit and certificate-of-occupancy records, postal vacancy counts, the ACS tables we use and the university's dormitory counts.

**Answer shape**

Hypotheses ranked against evidence, each with its share of the gap and a band, an alternative estimate with a band, and an expected next-vintage change.

**Where the work is**
Rebuilding the county's components of change, since the city figure is the county estimate carried down to places by housing units.
Rebuilding a housing-unit estimate for the city: permits to completions with a lag, occupancy from vacancy counts, persons per household with survey uncertainty.
Checking the dormitory population against the Bureau's group quarters figure.
Comparing vintages, each of which revises the whole series back to 2020.
Reconciling all of it into shares that add to the gap under each piece's uncertainty, which is the bulk of the memo.
**Real data to build on**

Census Population Estimates Program vintages and components of change; Census Building Permits Survey; HUD-USPS vacancy data; ACS; IRS county-to-county migration flows.

### Which of our 40 towns are old, and which are young?

The hospital district serves 40 small towns and is assigning its two mobile clinics for the next three years, one set up for older adults and one for young families. The board's rule is that a town goes on the older-adult route if at least a quarter of its residents are 65 or older, and on the family route if at least 7 percent are under five. For every town I need those two shares as of 2020 with how sure we can be, the shares we should expect by 2027, the route each town goes on, the towns the data can't settle, and the towns likely to cross a line before the three years are up. The folder has the 2020 census tables for every town, the survey estimates, school enrollment by district, births by town from the state and Medicare enrollment counts.

**Answer shape**

Two age shares per town with bands for 2020 and 2027, the resulting routes, an unresolved group and a list of towns likely to cross a line.

**Where the work is**
Judging how much deliberate noise the 2020 census tables carry for places of a few hundred people.
Combining independent sources, each covering only part of the population, weighted by their precision at this size.
Classifying each town by its whole interval rather than its point.
Projecting each town's age structure to 2027 from births, aging and migration, with the 2020 uncertainty carried forward.
Separating towns that cannot be settled from towns that will move across a line.
**Real data to build on**

2020 Census Demographic and Housing Characteristics files and the Bureau's noisy measurement files; IPUMS NHGIS privacy-protected demonstration products; ACS five-year estimates; NCES enrollment; state vital statistics births.

### Can we plan school places from the new census ages?

I head the planning unit at the ministry of education. We set the next decade's primary school places district by district from the census count of children aged 6 to 11, and the new census has just come out. In some districts the age pyramid looks ragged, and the minister will not sign a plan built on numbers we cannot defend. Before she does, I need three things. Which districts' age counts we can use as they stand, which we can use once corrected, and which are too poor to use at all, with the evidence for each call. For every district, the number of children aged 6 to 11 we should plan on, with a range. And whether age reporting got better or worse since the previous census, and where. The folder has the census microdata sample for this round and the two before it, the latest household survey with its birth histories, and the national population estimates by single year of age.

**Answer shape**

A quality grade for every district's age data with its evidence, a planning count of children aged 6 to 11 per district with a band, and the change in reporting quality since the previous census.

**Where the work is**
Measuring misreporting several ways in each district (preference for certain final digits, bulges and dips at particular ages, sex ratios by age), since any one index misses some kinds.
Telling misreporting apart from real irregularities, such as a birth cohort that really was small, by following each cohort from one census to the next.
Checking the youngest ages against births from the survey's birth histories, carried forward with survival, to size the omission of young children.
Correcting ages within each district so the corrected counts still add to the district total, and carrying the sample's own error into each district's range.
Comparing quality across three censuses on district boundaries that changed between them.
**Real data to build on**

IPUMS International census microdata samples, which carry single-year age and second-level geography harmonized across census rounds for many countries (small districts are merged with neighbors); Demographic and Health Surveys household member and birth recodes; UN World Population Prospects estimates by single year of age.

### Who moves into our counties, and from where?

The legislature's joint committee on population wants a record of who moves into and out of the state, county by county, going back as far as the tax data allow, and the state demographer's office has been asked to build it. One table: for each of our counties and each year since 1995, the households and the people moving in and moving out, split by whether they came from or went to another county in this state, a neighboring state or anywhere else, all on today's county lines. Committee staff will check our state totals against the tax agency's own state-to-state figures and against the Census Bureau's net domestic migration, so tell me where those differ and why. Then the question members will ask first: which counties have changed most in where their newcomers come from, and when did it start? The folder has the tax agency's migration files as downloaded, the Bureau's estimates with components of change and the Bureau's record of county boundary changes.

**Answer shape**

A conformed county-by-year table of inflows and outflows by origin group, a reconciliation to two independent totals with every gap explained, and the counties whose origin mix shifted most, each dated.

**Where the work is**
Reading three decades of files whose layouts, naming and thresholds for showing small flows change, and whose producer, filing window and matching rules changed partway, so the series has to be bridged rather than stacked.
Recovering flows hidden in catch-all rows: small county pairs are rolled into "other" lines, so origin splits have to be bounded using the state-to-state files.
Moving every year to today's county lines.
Reconciling tax-filer moves with the Bureau's components, which cover people who do not file and run on a different year, so the expected gap has to be estimated before the remaining gap can be explained.
Dating shifts in origin mix with uncertainty that includes the bridge.
**Real data to build on**

IRS Statistics of Income county-to-county and state-to-state migration data (from the 2011 to 2012 release, SOI builds the files from full calendar-year filings and matches on every filer and dependent; earlier years were prepared by the Census Bureau from returns received by late September); Census Population Estimates Program components of change; the Census Bureau's list of substantial changes to counties since 1970, which includes Connecticut's 2022 move from counties to planning regions.

### How old are young people here when they leave home?

Members of the governor's council on young adults keep trading one number, the share of 25- to 34-year-olds living with their parents, and arguing about what it means. Some say people here leave home later than they used to; others say they leave on time and more of them come back. I'd like to settle what the data can settle. For people born in each five-year span from 1975 on, give me the age by which a quarter, half and three quarters had moved out of a parent's home, for women and men separately, next to the same figures for the country, with ranges. Tell me for which of those groups we can see people moving back, and roughly how many. And tell me how much of the rise in that much-quoted share comes from later leaving and how much from returning. The folder has the survey microdata for every year since 2005 for our state and the nation, the earlier census samples and the Census Bureau's historical tables on young adults living at home.

**Answer shape**

Cuts of a distribution: the quartile ages at leaving home for each birth cohort and sex, state beside nation with bands, plus the size of returns where they are visible and a split of the rise in the quoted share.

**Where the work is**
Deciding who lives with a parent from household relationships, including adults whose parent lives in their household, consistently across years whose relationship codes were redefined.
Placing college students, who are counted in dormitories in some sources and at home in others.
Turning yearly snapshots into cohort schedules by following each birth cohort through successive surveys, rather than reading one year's age profile as a life course.
Separating returns from late leaving where a cohort's share at home rises again.
Carrying replicate-weight errors through to each quartile age, with the 2020 survey year handled as the experimental release it was.
Splitting the rise in the quoted share into its two sources.
**Real data to build on**

American Community Survey PUMS, also through IPUMS USA (the relationship variable was redefined in 2019, and the 2020 one-year file was released only with experimental weights); 1980 to 2000 census samples on IPUMS USA; the Census Bureau's historical living arrangements Table AD-1, built from the Current Population Survey, which counts unmarried college students in dormitories as living at home.

### Answer shapes, not verdicts

None of these prompts ends in a plain yes or no, and none rests on one number. The answers are a fee with its path, a grid with a ranking, a bridge with a back-test, a timeline with a forecast, a schedule with the hours it misses. Each piece is pinned by the data (a band every sound method lands in, a ranking that holds at the cut, totals that reconcile), not by a binary format.

#### Domain: Psychology & Behavioral Science

### Which three flu shot reminders do we send statewide?

Last fall our behavioral insights unit tested 18 text-message reminders for the flu shot on about 600,000 members, randomly assigned, plus a no-message group. This year the budget covers three messages sent statewide, each to a third of members. Tell me which three, and how many extra shots we should expect from them across the whole membership, with a range I can put in front of the director. She will also want to know what the winning messages have in common, so we can write better ones next year, and whether any member group responds noticeably less. The folder has the member-level assignment and vaccination records, the message texts with the features we coded for each one, and this year's member roster.

**Answer shape**

A ranked list under a cap of three, the expected extra shots with a band, the message features that account for the differences, and any groups that respond less.

**Where the work is**
Checking the randomization and handling members who left the plan mid-season.
Pooling information across the 18 messages through their shared features, since the top raw estimates out of 18 overstate what they will deliver.
Attributing differences among messages to features, with honest uncertainty given only 18 messages.
Forecasting the effect for this year's roster, whose mix differs from last year's sample.
Looking for weaker responders without the many-subgroups problem producing false ones.
**Real data to build on**

The published nudge megastudies on flu vaccination and gym attendance, and whatever replication materials their authors posted (check what is actually available before you build on them); the federal Office of Evaluation Sciences trial reports, analysis plans and posted data.

### A screening rule for our online poll

Our online panel waves have gotten stranger: answers that contradict each other, open-ended responses that read like nonsense, people finishing a 20-minute survey in four. I want a screening script we run on every wave from now on to remove careless and fake respondents, set so that no more than 2 percent of genuine respondents are removed. With it: how many it should remove in a typical wave, what it removed last wave, in which wave the problem started and which recruitment source it came from, and how much last wave's approval number moves once they're out. The last eight waves are in the folder, with timings, device, recruitment source, every item, the open-ended text and the recontact study we ran to verify who was real.

**Answer shape**

A monitoring rule with its expected flag rate, last wave's flagged set, the wave and source where the problem began, and the change in the headline estimate.

**Where the work is**
Lining up eight waves whose items, routing and device codes changed between waves.
Calibrating speed, straight-lining, inconsistency and text quality jointly against the verified respondents, since they are correlated and depend on device, to hit the stated error rate.
Writing the rule so it runs unchanged on future waves.
Tracing the flagged rate back by wave and source.
Re-weighting after removal and sizing the change in approval with its uncertainty.
**Real data to build on**

ANES web samples and the Cooperative Election Study; Pew Research Center American Trends Panel public files; published datasets from studies of fraudulent respondents on crowdsourcing platforms.

### Which clinics get the depression quality bonus?

The state pays a quality bonus to outpatient mental health clinics whose patients get better, and next year each of our 60 clinics goes into one of three tiers: bonus, standard, or improvement plan. The measure is six-month remission on the depression questionnaire, set against the state target of 15 percent: the bonus goes to clinics we can say are above the target, an improvement plan to clinics we can say are below it, and everyone else stays standard. We want to compare clinics on how their patients actually do, not on how good they are at getting a follow-up score. The tiers will be published and clinics will appeal anything that looks unfair, so for every clinic I need the tier and a scorecard row showing why, and for the appeals panel, which clinics' tiers would change under other reasonable ways of handling missing follow-ups. The folder has two years of patient-level questionnaire scores with visit dates, patient demographics and payer, clinic staffing and the clinic list.

**Answer shape**

A scorecard against thresholds, every clinic in one of three tiers, and a list of clinics whose tier is sensitive.

**Where the work is**
Building episodes from visit dates: the starting score and the six-month window, for patients with irregular visits.
Adjusting for how sick each clinic's patients are at the start.
Handling patients without a six-month score, who are not a random group.
Pooling small clinics toward the state and tiering each clinic by its whole interval.
Re-running the tiers under the alternatives an appeal would raise and listing the clinics that move.
**Real data to build on**

Minnesota Community Measurement depression remission at six months results on MN HealthScores (check whether the year you use reports clinics or only medical groups); SAMHSA Treatment Episode Data Set; NSDUH for state prevalence.

### How big a memory drop should worry us?

Our memory clinic sees older adults every two years, and the hardest conversations are with people whose word recall has dropped since their last visit. Some of those drops are the start of something; many are a bad morning. I'd like to give our neuropsychologists a reference they can look up in the room. For someone of a given age, schooling and score at the last visit, how far would recall have to fall over two years before fewer than one in ten, and fewer than one in twenty, people who stay cognitively healthy fall that far? Give me that table, how it changes at a second and third return visit, and how often a healthy person would cross the one-in-twenty line at least once over three visits. The folder has the national aging panel's cognition files from 1998 on, its cognitive status classifications and its exit interviews with family members of those who died.

**Answer shape**

Lookup norms for change: two-year decline cutoffs at the 10th and 5th percentiles by age, schooling and prior score, how they shift at later visits, and the chance of crossing the stricter line at least once in three visits.

**Where the work is**
Defining who stays healthy from later waves and exit interviews, when the people most likely to decline are also the most likely to die or leave the panel, without building a reference group healthier than the clinic's patients.
Allowing for the gain from having taken the test before, which differs by visit number.
Handling the rotating word lists and the changes in interview mode (telephone or in person, and later other modes), which shift scores on their own.
Modeling how change depends on the last score, since unusually high or low scores tend to move back toward the person's usual level.
Estimating lower percentiles of a conditional distribution, not means, with enough data at the oldest ages.
Simulating repeated visits to get the chance of at least one false alarm.
**Real data to build on**

Health and Retirement Study core cognition data and the RAND HRS Longitudinal File (free registration), with HRS documentation on its four ten-word recall lists and on interview mode effects; the researcher-contributed Langa-Weir Classification of Cognitive Function (1995 to 2022); HRS exit interviews.

### Which personality items don't travel?

We license a 50-item personality questionnaire, in English, to employers who use it in hiring, and next year several of them want to use it with applicants in six new countries. Before we sell it there, the product team needs four answers. Which items do not measure the same thing for respondents in each of those countries as for our current US norm group, and how far off is each one? How much do the five trait scores move for a typical applicant once those items are accounted for? For which countries can scores be compared with our US norms at all, and for which only with other applicants in the same country? And does hurried or careless answering explain any of it? We have the public response file from a free online version of the same items, with item timings and country, plus our current norms.

**Answer shape**

Flagged items by country with the size of each difference, the shift those items cause in a typical applicant's trait scores, and a comparability grade for each country.

**Where the work is**
Cleaning answers from a free online test: repeat takers sharing a network, implausibly fast items and long runs of the same answer, with each threshold checked for how much it changes the results.
Fitting the five-factor measurement model country by country and testing items one at a time for differences in how strongly they reflect the trait and how readily people agree at the same trait level; with hundreds of thousands of answers every difference is significant, so size has to decide.
Separating item differences from country differences in response style, such as agreeing with everything, which shows up across positively and negatively worded items.
Translating item differences into the shift in a typical applicant's scores.
Grading each country by whether its scores support comparison with the norms or only within the country.
**Real data to build on**

The Open-Source Psychometrics Project raw data file for the IPIP Big-Five Factor Markers (about one million responses collected online from 2016 to 2018, with per-item response times in milliseconds, a count of records from the same IP address and a country determined from technical information rather than asked); the item key on the International Personality Item Pool site.

#### Domain: Criminology & Justice

### Where did the felony delay come from?

Median time from felony filing to disposition in our circuit went from 212 days in 2019 to 301 days in 2024. The chief judge has two new judgeships to place and wants them where the delay came from, not spread across the board. Tell me which division, case type and courtroom explains most of the increase, how much of it each accounts for, and when each one started to slow. A workbook I can drill down in, and one chart for the judges' meeting. The case management export since 2015, courtroom assignments, judge rosters and the charge code table are in the folder.

**Answer shape**

A drill-down to the leaves that explain the increase, each with its share and the date its slowdown began.

**Where the work is**
Building one record per case from an export where cases are refiled, transferred and consolidated across defendants.
Estimating durations with time-to-event methods, since many recent cases are still open and medians of finished cases understate delay.
Splitting the rise into a shift toward slower case types and slowdowns within cells, down the hierarchy.
Measuring each leaf's share as a counterfactual (the circuit median had that cell kept its 2019 durations), because medians do not add.
Dating when each leading leaf began to slow, and checking it against courtroom and judge changes.
**Real data to build on**

Cook County State's Attorney open data (intake, initiation, disposition, sentencing); public Virginia circuit court case datasets; the National Center for State Courts Court Statistics Project.

### What does a shooting prevented cost us?

Community violence intervention teams have worked in four neighborhoods since mid-2021, and renewal costs $6.2 million a year. Council members on both sides want one number: how many shootings the program prevents a year, with a range, and what each one costs. I'll take it to the finance committee next month, so it needs to stand up to a skeptical staffer, who will ask whether it worked in all four neighborhoods and whether the shootings just moved next door. The folder has the city's shooting incident data since 2014 with locations, the program's outreach logs, neighborhood boundaries and population, and the police district map.

**Answer shape**

An effect band in shootings per year, overall and by neighborhood, an estimate of displacement to nearby areas, and the cost per shooting prevented with its range.

**Where the work is**
Dating when each neighborhood's program was really active from the outreach logs, rather than the announced start.
Building comparisons for four treated areas, with inference from placebo comparisons rather than standard errors that assume many treated units.
Estimating how effects spread with distance across the whole city, so comparison areas are not partly treated.
Netting the effect and converting it to cost with its uncertainty.
Showing how the number moves under other reasonable comparison sets.
**Real data to build on**

Chicago Data Portal shooting victims, NYC shooting incident data and Philadelphia shooting victims open data; Gun Violence Archive; Census tract boundaries.

### How should we staff the 911 floor next year?

We are funded for 64 call-taker positions next year. The state standard is 90 percent of 911 calls answered within 15 seconds, measured in every hour of the week, and we missed it in more than a hundred hours last year. Build me next year's shift plan: how many people start on each shift, using our 8-hour and 10-hour patterns, and if 64 is not enough, which hours will still miss and by how much, and how many positions it would take to meet the standard everywhere. The folder has three years of call records with ring, answer and release times, abandoned calls, our shift patterns and last year's leave and training hours.

**Answer shape**

A sequenced schedule under capacity, the hours still below standard with their shortfall, and the headcount that would close it.

**Where the work is**
Cleaning call records: transfers, repeat calls about one incident and callbacks to abandoned calls.
Forecasting next year's calls by hour of week, with growth and seasonality, including demand hidden by abandoned calls.
Modeling bursty arrivals (one crash brings a dozen calls) and long-tailed handling times that vary by hour, which textbook queueing under random arrivals understaffs.
Fitting an integer shift plan to the headcount left after leave and training.
Finding the residual misses and the headcount that removes them.
**Real data to build on**

City calls-for-service open data with timestamps (Seattle, New Orleans, Detroit, Baltimore) for arrival bursts and handling times; ring-to-answer times are rarely public, so check whether your state's 911 board publishes answer-time reports; NENA call-answering standards.

### How long do people stay in our jail?

Our criminal justice coordinating council keeps arguing about the jail. The sheriff says most people are out within a few days and the crowding comes from a small group held for months. The public defender says long pretrial stays are common, not rare. Both are quoting the same booking data. Settle it with the shape of the thing. How long do stays last for the people who are booked, and for the people who are in the jail on a typical day, at the median and at the long end, for felony and misdemeanor bookings? What share of the jail's bed-days go to stays longer than 30, 90 and 365 days? And how has all of that changed since 2019? The folder has every booking since 2014 with booking and release dates, release type, charge level and arresting agency, plus the sheriff's daily population counts.

**Answer shape**

Distribution cuts for two populations, people booked and people held on a given day: the median and upper percentiles by charge level, the share of bed-days in three duration bands, and the change since 2019.

**Where the work is**
Treating stays still open at the extract date as unfinished rather than dropping them or ending them that day, since either choice shortens the most recent years most.
Deciding what one custody episode is when a release is a hand-off to another agency's hold or a new booking follows at once.
Building the typical-day distribution from the bookings, where each stay counts in proportion to its length, and checking it against the daily counts.
Splitting the change since 2019 into who was booked and how long each kind of booking stayed, across the pandemic years when both moved.
Putting ranges on the long-end percentiles and bed-day shares, which rest on comparatively few very long stays.
**Real data to build on**

Fulton County, Georgia's public jail bookings file on its open data portal (one record per booking, with booking and release dates, release type, felony or misdemeanor and the delivering agency); King County, Washington's rolling twelve-month adult jail booking file (with charge and release reason); the Bureau of Justice Statistics Annual Survey of Jails and Census of Jails for context.

---

## Engineering and Physical Sciences

Each card shows a prompt in the stakeholder's own voice, then the shape of the answer, where the work is and real public data to build on. Every prompt asks for several results that depend on one another, and the hard work sits in a different place on each card: assembly on one, measurement on another, validation, attribution or an allocation elsewhere. The prompts also read differently on purpose, so take the lesson, not the wording or the structure. Build your own task on your own data; a close copy of any card here will be treated as a duplicate.

### What these prompts pin and what they leave out

Each prompt fixes the business question, the outputs it wants and the baseline they are compared with, and it asks for more than one result, so a run that guesses the headline without the work behind it still loses most of the credit. None names the method, the comparison group, the adjustment or the trap: the solver has to find those in the data. If a sentence in your prompt starts with "be careful" or tells the solver what to watch for, cut it. Only one card ends in a yes or no, and even that one asks for what sits behind it.

Physical & Environmental Sciences

These five ask for a posting dial, a monitoring spec, ranked explanations, a survey table and a forecast path.

### When should the lakefront beaches post a swim advisory?

I manage the beach program for the park district. Right now we post an advisory when yesterday's lab result is over the state action value, and everyone knows that means we are always a day late. The board will fund a same-morning prediction for the 2027 season if it beats what we do now. For them I need the posting line, meaning the predicted chance of an exceedance at which we post; how many correct postings, false postings and misses that line would have given each of our 20 beaches in each of the last three seasons, next to what our current practice gave on the same days; the beaches where a same-morning call still won't work, and why; and how many postings each beach should expect next season, with a range. The lifeguards stop taking postings seriously past 10 false ones per beach per season. The folder has seven years of lab results, the beach sensor and weather station feeds, rainfall and the lake buoy data.

**Answer shape**

One dial, a beach-by-season scorecard against current practice, a short list of beaches with reasons and a planning range for each beach.

**Where the work is**

Mostly validation, with a model and a count forecast on top.

Line up each lab result with what was actually known by sampling morning, working around sensor and buoy outages without letting same-day results leak in.
Build one model across beaches with beach-level terms, because beaches with few exceedances cannot carry a model of their own.
Choose the model and the line on seasons the model never saw, rolling forward a season at a time.
Score current practice on exactly the same days.
Find what the beaches the model fails on have in common.
Turn daily probabilities into a season count with a range.
**Real data to build on**

Chicago Data Portal beach lab results, beach water-quality sensors and beach weather stations; NOAA National Data Buoy Center and GLERL lake and weather observations; USGS Great Lakes beach nowcast reports; EPA BEACON.

### How tight can the landfill's groundwater alarms be?

Compliance engineer, closed county landfill. 12 downgradient wells, eight inorganic constituents, sampled twice a year, each result compared with one background number per constituent that a consultant set in 2009. We get an exceedance almost every round, each costs a resample and a letter to the regional board, and the board is asking whether any of them mean anything. What I need:

alarm limits for every well and constituent that hold false alarms across the whole site to one a year at most, allowing one confirmation resample before anything counts;
the alarms those limits would have raised over the last ten years;
for each of those, whether it looks like a real change in the groundwater, and the evidence;
a script we can rerun after every sampling round.

Everything is in monitoring_export, including the upgradient wells and the boring logs.

**Answer shape**

A monitoring spec (limits per well and constituent, with the resample step), its expected site-wide false-alarm count, the historical alarms it would have raised with a verdict on each, and a rerunnable script.

**Where the work is**

Mostly design of the rule itself, then an investigation of what it catches.

Decide from the data whether background differs naturally from well to well, using the upgradient wells and the boring logs, because that decides where each limit comes from.
Handle results below detection, seasonality and autocorrelation in the background records.
Split the site-wide budget across 96 comparisons a round together with the resample step.
Replay ten years under the new limits.
For each surviving alarm, check its trend, its neighbors and whether constituents that travel together in leachate rose together.
Confirm the false-alarm rate by simulation or on years held out.
**Real data to build on**

California GeoTracker groundwater monitoring data for land disposal sites, state solid-waste program monitoring reports, and USGS NWIS groundwater quality for background comparison.

### Why did our PM2.5 design value jump?

I run the air monitoring section for a mid-sized metro area. Our annual PM2.5 design value went from 8.6 to 9.4 µg/m³ between the 2019 to 2021 and 2021 to 2023 periods, and with the national standard now at 9.0 that puts us in line for a nonattainment designation. The commissioners are hearing four explanations from four people: wildfire smoke, the new rail yard, an equipment change at our main site, and a run of stagnant winters. I need those four, plus anything else you find, put in order by how much of the 0.8 each one explains, with its share, a range and the evidence for and against. Then tell me where the 2022 to 2024 value is likely to land, with a range, because that is the number the designation will turn on. A two-page memo and a chart. The folder has daily data from every site we run, the site logs and the weather.

**Answer shape**

Hypotheses ranked against evidence, each with its share of the rise and a band, plus a forecast of the next design value with a range.

**Where the work is**

Mostly investigation and attribution.

Assemble daily data from every site, separating filter-based and continuous monitors and pairing the collocated samplers.
Identify smoke days from independent evidence and remove them the same way in both periods.
Test the equipment change against the collocated reference sampler and nearby sites, and date it, rather than assume it.
Normalize for weather with a model of daily concentration.
Test the rail yard with wind direction and the difference between upwind and downwind sites.
Assign overlapping shares so they sum to 0.8 without double counting.
Project the next value, knowing which year drops out of the average.
**Real data to build on**

EPA AQS daily PM2.5 with method codes and collocated samplers, the EPA Chemical Speciation Network, NOAA Hazard Mapping System smoke polygons, and NOAA Integrated Surface Database weather.

### What share of the state's stream miles are in poor condition, and why?

Our water quality assessment report is due in April, and this cycle the director wants the statewide stream condition numbers to come from the probability survey rather than from our targeted monitoring sites, which everyone admits sit mostly downstream of problems. I need the percentage of the state's perennial stream miles in good, fair and poor condition for benthic macroinvertebrates, statewide and for each of our three ecoregions, each with a 90 percent interval; how those shares changed since the last survey cycle; and which stressors (phosphorus, sediment, riparian disturbance and the others we measure) are most common where streams are in poor condition and how much of the poor miles each accounts for. A table for the report and a methods paragraph our biologists can sign. The folder has both cycles' site lists, the field and lab results, the site evaluation records and the stream network layer.

**Answer shape**

Shares of stream length in three classes by region with intervals, the change between cycles, and a stressor table of extent and association.

**Where the work is**

Mostly measurement.

Weight each site by the stream length it stands for, because sites were drawn with unequal probability.
Sort sites found dry, inaccessible or with access denied into out-of-scope and missing, and adjust the weights for the missing ones.
Use a variance estimator suited to a spatially balanced design.
Estimate the change between cycles, accounting for sites visited in both.
Estimate each stressor's extent, its association with poor condition and the share of poor miles linked to it, with intervals, while stressors overlap.
**Real data to build on**

EPA National Rivers and Streams Assessment site information, design weights and condition data, including its relative-risk and attributable-risk reporting; state probabilistic monitoring programs; the NHDPlus stream network.

### How much water will reach the reservoir this spring?

I schedule deliveries for an irrigation district on a snowmelt river. The board sets the season's allotment on April 15 from our inflow forecast, and last year the forecast missed by a third and we had to cut water to growers in July. I need a forecast of monthly inflow to the reservoir for April through July, with the volume we can count on beating nine years in ten, and a look at how your forecast would have done in each of the past 20 years next to the one we have been using. The board also keeps asking how much a May 1 update usually changes the April number, so they know how much to hold back. One page and a chart for the April board meeting. The folder has the snow course and snow pillow records, the gauge records above and below the dam, our old forecast spreadsheet, and the climate indices the last consultant used.

**Answer shape**

A forecast path of four monthly volumes with a band, the volume exceeded nine years in ten, a 20-year backtest against the old forecast, and the typical April to May revision.

**Where the work is**

Mostly validation.

Build a long common record from snow sites that came online in different years before any regression.
Choose predictors and fit with leave-one-year-out testing, since a few dozen years overfit easily.
Scale the band with the level, because errors are larger in big years, and check that the nine-in-ten volume was beaten about nine years in ten in the backtest.
Split the season into months from melt timing, which shifts with spring temperature.
Rerun the backtest at both dates to measure how much forecasts typically move.
**Real data to build on**

NRCS SNOTEL and snow course data, NRCS water supply forecasts as a benchmark, USGS NWIS streamflow, Bureau of Reclamation reservoir data, and NOAA climate indices.

Energy Systems & Utilities

These eight move through record linkage, a queue funnel, a forecast miss, a grid forecast that got worse, a pricing trial, a budget split, a fleet scan and a battery test program.

### How many public fast-charging ports does the state actually have?

I'm on the state's transportation electrification team. We report the number of public fast-charging ports to the legislature every year, and this year three sources disagree by almost 30 percent: the federal station locator, the crowd-sourced charging map, and our own grant records for the stations we paid for. I need one list of every public DC fast-charging site in the state as of June 30, with the number of ports, the network, the maximum power and whether we funded it; a count someone could reconcile back to each source; how many sites opened and closed in each quarter of the past year, so next year's report can be compared; and a separate list of sites that can't be confirmed either way, with the reason. A spreadsheet and half a page explaining the count. All three exports are in the folder, with the grant files' site addresses and opening dates.

**Answer shape**

A conformed table with reconciled totals: one row per site, a bridge from each source's count to the final count, quarterly opens and closures, and a list of unresolved sites.

**Where the work is**

Mostly assembly.

Reconcile what each source counts, since ports are listed per connector in one and per charger in another.
Match the same site across different names, addresses and coordinates by weighing distance, name and network together, with a threshold whose errors are checked by hand on a sample.
Date openings and closures near the cutoff from the evidence in each source.
Reconcile the final count to all three sources.
Rebuild the quarterly history from the same matched list.
**Real data to build on**

DOE Alternative Fuels Data Center station locator, Open Charge Map, and state NEVI and settlement-fund grant award lists.

### How much of the interconnection queue will be online by 2030?

I'm a planner at the state energy office. Our clean energy target assumes about 9 GW of new solar, wind and storage online by the end of 2030, and the governor's office keeps pointing at the 41 GW in the grid operator's queue as proof we'll get there. I don't believe it, but I need a number. For each queue stage, from a new request through a signed interconnection agreement, tell me how many megawatts we should expect to reach commercial operation by the end of 2030, by technology, and the total with a range. Then show me where the gap between 41 and your number goes, stage by stage, and how much more would have to get through to reach 9. A funnel chart and a memo for the governor's energy advisor. The folder has the operator's current queue, its withdrawn and completed project lists going back to 2008, and the national queue study data.

**Answer shape**

A funnel by queue stage and technology with expected MW online by 2030 at each stage, a total with a band, and the shortfall against 9 GW.

**Where the work is**

Mostly modeling.

Estimate completion as one of two ways out of the queue, since projects leave by withdrawal as well as by finishing.
Infer outcomes for recent cohorts, which have not had time to finish, from older cohorts adjusted for today's longer study times.
Project time to operation by stage so that only projects finishing by 2030 count.
Carry the uncertainty from each of these into the total.
Lay the 41 GW out stage by stage so the losses reconcile to the expected total.
**Real data to build on**

Berkeley Lab interconnection queue data ("Queued Up"), queue files from PJM, MISO, ERCOT, CAISO and SPP, and EIA-860M planned and operating generators.

### Where did the residential sales forecast miss?

I head load forecasting at a mid-sized utility. Residential sales came in 3.8 percent under our forecast for the year that ended in June, the biggest miss in a decade, and it's going to come up in the rate case. Finance thinks it's the weather, our VP thinks it's rooftop solar, and the customer team thinks people are moving out. Build me a bridge from forecast to actual in GWh with a bar for each of those three, a bar for use per customer and a bar for whatever is left, each with a range, and show which regions and months the bars come from. Then tell me what we should change in next year's model and how much of this year's miss that change would have caught. A workbook with the bridge and a page I can hand the VP. The folder has monthly billing by region and rate, customer counts, the forecast model's inputs, weather station data and the solar interconnection list.

**Answer shape**

A bridge from forecast to actual sales with banded bars, drilled down by region and month, plus a model change scored on this year.

**Where the work is**

Mostly attribution.

Calendarize billed sales, which follow meter-read cycles that straddle months, before anything is compared with weather.
Normalize weather with the forecast model's own sensitivities, and check whether those sensitivities still hold.
Estimate rooftop solar output, which never appears in billing, from interconnection dates and a production model.
Separate customer count from use per customer, including the mix of who arrived and who left.
Fix the order of effects so overlapping bars sum to the miss.
Re-forecast the year with the proposed change to show how much it recovers.
**Real data to build on**

EIA-861M monthly sales by utility, EIA-861 net metering capacity, NOAA degree days and station data, state interconnection data such as California DG Stats or NY-Sun, and NREL PVWatts.

### Why has our day-ahead load forecast gotten worse?

Forwarding this from our market monitor: "Day-ahead demand forecast error for your area has grown each spring since 2021. Please explain in the next quarterly report." I'm on the forecasting desk and I don't have a good answer yet. I need to know in which hours and months the error grew and when it started; what is behind it, with how much of the extra error each cause accounts for and how sure you are; whether our four neighboring balancing authorities show the same thing; and what our spring error will look like next year if we change nothing. A short report with charts. The folder has hourly demand, our day-ahead forecast and generation by fuel for us and the four neighbors since 2018, hourly weather at 30 stations, monthly sales and customer counts, the state's monthly estimates of small-scale generation and our outage log.

**Answer shape**

A timeline of when and where the error grew, causes ranked by their share of the extra error with bands, a comparison across five areas and a projected error distribution for next spring.

**Where the work is**

Mostly investigation.

Clean the hourly series: time zones and daylight-saving hours, revisions, missing hours and implausible values.
Map the error by hour, month and year, and date when the growth began.
Test candidate causes against the timing: sunny afternoons, temperature, holidays, outages and large new loads.
Model the error as a function of the causes that survive and split the growth among them.
Triangulate with the neighbors, whose small-scale generation grew at different rates.
Project next spring's error with a range from the fitted causes and their expected growth.
**Real data to build on**

EIA-930 Hourly Electric Grid Monitor (demand, day-ahead demand forecast and generation by energy source for each balancing authority), EIA-861M small-scale solar estimates by state, NSRDB irradiance and NOAA Integrated Surface Database weather.

### Did dynamic pricing cut the evening peak enough to roll out?

I'm on the distribution planning team. We ran a dynamic time-of-use trial a few years back, with day-ahead notices of high-price and low-price periods, and the business case for rolling it out to every smart-meter customer only works if it cut household demand between 4 and 8 p.m. on high-price days by at least 10 percent. The trial report said 12. The board wants a yes or no it can trust before it commits, and three things behind it: what happened in the hours on either side of the window and on ordinary days, because it doesn't want load just moved somewhere worse; whether the cut held up through the year or faded; and which kinds of households delivered most of it. A short memo and a chart. The folder has the half-hourly meter data for trial and standard households from the year before and the trial year, the price event calendar, each household's demographic group code and the trial report.

**Answer shape**

A yes or no on a before-and-after estimate with a control, with a band, plus the shifted load, the trend across the year and the split by household group.

**Where the work is**

Spread across causal design, dependence and heterogeneity.

Estimate the effect from each household's change against the standard group's change over the same period, not from levels in the trial year.
Compare on the same called days in both groups, because high-price days were not called at random.
Cluster uncertainty by household, since household load is strongly autocorrelated.
Build the counterfactual hour by hour so load moved out of the window shows up next to it.
Track the effect event by event across the year.
Split by household group without mistaking noise across many groups for a finding.
**Real data to build on**

UK Power Networks Low Carbon London smart-meter data on the London Datastore, including the dynamic time-of-use households, their price-event schedule and each household's demographic group, plus local weather records.

### How should the heat pump rebate money be split across counties?

I run the state's residential heat pump rebate program. The legislature gave us $48 million for the next two years and told us to split it across our 22 counties in proportion to the energy-bill savings available from switching homes that heat with propane, fuel oil or electric resistance. Nobody has estimated that by county. I need the allocation, county by county, adding to exactly $48 million, with the households and savings behind each share; which county shares are firm and which could move by more than a million dollars; and how the split changes if heating fuel prices fall back to their five-year average. A table and a one-page explanation for the legislative fiscal office. Everything I could find is in the folder: the federal household energy survey files, census heating fuel tables, our utility rate sheets, fuel price series and climate data.

**Answer shape**

An allocation to a fixed total with the estimate behind each county's share, a firmness flag for each county and a price scenario.

**Where the work is**

Mostly estimation of a quantity no source reports.

Model household heating use from fuel, housing type and climate in the national survey with its weights, since the survey supports estimates for states and larger regions but never for counties.
Apply the model to census household counts by county, fuel and housing type.
Convert to savings per home with heat pump performance that falls in colder climates and with each county's rates and fuel prices.
Carry the survey's replicate-weight uncertainty through to each share.
Round to dollars so the total is exact, and rerun under the price scenario.
**Real data to build on**

EIA Residential Energy Consumption Survey microdata with replicate weights, Census ACS heating fuel tables, EIA heating oil and propane prices, NOAA climate normals, and NREL ResStock as a cross-check.

### Which solar systems get the technician visits?

I manage service for a commercial solar owner with about 150 monitored rooftop systems. We send a technician when a system underperforms, which today means its monthly output came in more than 15 percent under the design estimate, and last year more than half of those visits found nothing wrong. Next quarter we can afford 25 visits. I need the list of systems that should get one, ranked, with what you expect the technician to find at each; an account of the energy the whole fleet lost last year and where it went; and how many of the 25 you expect to find nothing, judged against what last year's visits found. A spreadsheet dispatch can work from, a monthly script that refreshes the list, and a short note for our operations director. The monitoring exports, system specs, site locations and last year's service log are in the folder.

**Answer shape**

A ranked flagged set capped at 25 with an expected finding at each site, a fleet loss bridge, an estimated false-visit rate checked against last year, and a refresh script.

**Where the work is**

Mostly investigation, with a bridge on top.

Model expected output from the weather each site actually had.
Set aside clipping, seasonal snow and shading, and data gaps, which lower output without a fault.
Separate slow decline and soiling from sudden failures, and date the failures.
Tell a lasting fault from one bad month.
Roll every system's losses into a fleet bridge by cause.
Score the ranking method on last year's visits.
**Real data to build on**

NREL PVDAQ public system data, NSRDB irradiance and NASA POWER weather, NREL PVWatts, and the RdTools documentation on soiling and degradation patterns.

### How long will cells on the new fast-charging protocols last?

Cell test program, fast-charge study. We put commercial cells on dozens of fast-charging protocols; about a third have reached end of life (80 percent of rated capacity) and management wants answers on the rest now, from the cycles we have. Four asks for the program review:

expected cycle life for every unfinished cell, with a range;
the five protocols most likely to give the longest life, and how confident we are in that order;
how much of the spread in life comes from the protocol and how much from cell-to-cell variation on the same protocol;
which unfinished cells are likely to fail before 500 cycles.

A table and one page. The folder has the cycler logs for every cell (voltage, current, temperature and capacity within and across cycles), the protocol definitions and the cell datasheet.

**Answer shape**

Predicted lives with intervals, a ranked shortlist of protocols with confidence, a variance split and an early-failure list.

**Where the work is**

Mostly modeling and validation.

Parse the cycler logs, align cycle numbering and screen for interrupted tests and rest periods that make capacity jump.
Find early-life signals in the within-cycle data, since capacity itself barely moves in the first hundred cycles.
Fit and validate the life model on finished cells, holding out whole protocols rather than single cells so it generalizes to protocols it has not seen.
Calibrate the intervals on the held-out cells.
Split the variance between protocol and cell.
Rank protocols by their chance of being in the top five, not by point estimates.
**Real data to build on**

The Severson et al. 2019 fast-charging dataset (124 commercial lithium iron phosphate cells cycled to failure, published on data.matr.io), the Attia et al. 2020 closed-loop optimization dataset, NASA Prognostics Center battery data and the CALCE battery data.

Human Factors & Ergonomics

These four ask for a scorecard, a ranked shortlist, an effect dated to two policy changes and a rate series rebuilt on one basis.

### Which driver age groups should renew in person?

I'm the policy analyst at the state motor vehicle department. The legislature is weighing in-person renewal with a vision test for older drivers, and the bill's sponsor wants it to start at the age where drivers are at least 50 percent more likely to be the at-fault driver in a crash, per mile driven, than drivers aged 30 to 59. I need a scorecard of five-year age groups from 60 up, each marked above or below that line, with the estimate and a range; a short note on any group where it's close; what kinds of crashes make up the excess in the groups above the line; and whether the line has moved over the decade. The folder has ten years of state crash records with driver age and the officer's fault coding, the national household travel survey files, our license counts, and an insurance industry report the sponsor likes.

**Answer shape**

A scorecard of age groups against a 1.5 times threshold, each with an estimate and an interval, with the crash types behind the excess and the decade trend.

**Where the work is**

Mostly measurement.

Estimate miles driven by age from the weighted national survey with a design-based interval.
Carry it to the state through license counts and the state's total travel.
Pool at-fault counts across years at the oldest ages, where they are small, carrying the uncertainty through.
Combine crash-count and mileage uncertainty in the ratio's interval before any group is called.
Check that the fault coding means the same thing across the decade's report forms, then break the excess down by crash type and test for change over time.
**Real data to build on**

State open crash data with driver fault fields, NHTSA FARS, the National Household Travel Survey with its weights, and FHWA Highway Statistics license counts.

### Which industries get the ergonomics consultation slots?

I run the state's free workplace safety consultation program. Next year we can do ergonomics assessments for ten industries, and the plan is to pick the ten where an assessment would prevent the most lifting and overexertion injuries that keep people off work. Last year we took the ten with the highest published injury rates and ended up visiting several tiny industries with a couple of hundred workers. I need the ten, in order, with the expected preventable cases behind each and a range; the first one that missed and by how much; and which of last year's ten would not make the list now. A ranked table and a paragraph for our annual plan. The folder has six years of the injury survey tables, employment by industry, and the consultation team's notes on what assessments typically prevent.

**Answer shape**

A ranked list under a cap of ten with preventable cases and bands, the first miss and the margin, and the overlap with last year's list.

**Where the work is**

Mostly estimation with sparse and suppressed cells.

Define the target as preventable cases, which depends on rate, employment and what an assessment prevents together.
Pool small industries' noisy rates across years and toward related industries before ranking.
Bound suppressed cells from parent-industry totals rather than drop them.
Carry the published standard errors into each industry's range.
Report how stable each place in the ten is, not only the order.
**Real data to build on**

BLS Survey of Occupational Injuries and Illnesses case-and-demographic tables (days-away cases by event and industry, with relative standard errors), BLS QCEW employment, and OSHA Injury Tracking Application data.

### What did suspending the truck-driver restart rule do to crashes?

I'm a researcher at a state highway safety office drafting comments on a federal rulemaking about truck driver rest. In mid-2013 the restart rule began requiring two overnight periods in a driver's weekly reset, and in December 2014 Congress suspended that requirement. Commenters on both sides are quoting fatal truck crash counts before and after each date. I need our own estimate of how many fatal crashes involving large trucks per year each change added or prevented nationally, with a range and how confident we can be that each isn't zero, and whether the hour-of-day pattern of those crashes shifted around each date in the way the rule's overnight requirement would predict. A short note and one chart for the comment letter. The folder has the national fatal crash files for 2008 to 2019, the federal file of truck crashes reported by state police, vehicle miles by vehicle type, and diesel prices.

**Answer shape**

Periods around two dated changes, with the effect per year and an interval for each, plus a timing check.

**Where the work is**

Spread across counterfactual building, dependence and triangulation.

Build the counterfactual from freight exposure and a comparison series the rule did not touch.
Model monthly crash series that are seasonal and autocorrelated so the uncertainty is honest.
Estimate the two changes together, because the second reversed the first on paper while carriers' schedules need not have reverted at once.
Check how complete and timely state reporting to the federal truck crash file was before relying on it.
Test the hour-of-day pattern as an independent line of evidence.
**Real data to build on**

NHTSA FARS, the FMCSA Motor Carrier Management Information System crash file, FHWA Highway Statistics and Traffic Volume Trends, and EIA diesel prices.

### Is fatigue showing up in more small-plane accidents?

Our general aviation safety foundation is planning a three-year pilot education campaign, and the board asked a plain question: do more small-plane accidents now involve a tired or impaired pilot than 25 years ago? Answer it with a yearly series from 2000, per 100,000 flight hours, of accidents in which investigators found the pilot fatigued or impaired, counted the same way in every year, with a range on each year. Show me how well your counting agrees with what investigators actually wrote in their narratives, and give me the evidence that a fatigue accident in 2002 means the same thing as one in 2022. The folder has the accident board's downloadable databases with narratives and the federal survey of general aviation flight hours.

**Answer shape**

A rate series on one basis with a band for each year, an agreement rate between the coded count and the narratives, and evidence that the definition holds across the period.

**Where the work is**

Mostly assembly, with measurement on top.

Bridging two coding eras: cause and factor codes attached to a sequence of events before 2008, and coded findings after, which need a mapping tested against a hand-read sample of narratives.
Coding the narratives for fatigue and impairment as an independent check and measuring agreement in each era.
Counting each accident once, including those with more than one aircraft, and defining general aviation operations the same way in both eras.
Allowing for recent investigations that are still open.
Carrying the flight-hour survey's sampling error, and its own method changes, into each year's range.
Checking with human performance evidence, such as time of day or hours awake where the reports record them, that fatigue-coded accidents look alike in both eras.
**Real data to build on**

NTSB aviation accident database downloads (the current file from 2008, which carries findings, and a separate file for 1982 to 2007 in the older cause and factor coding, both with narratives) and the CAROL query tool; the FAA General Aviation and Part 135 Activity Survey, which publishes a percent standard error for each estimate and a methodology appendix each year.

---

## Other

Each card shows a prompt in the stakeholder's own voice, then three short notes: the shape of the answer, where the work is, and the real public data to build on. Every prompt asks for more than one result, because real requests do, and the work behind those results is spread over several hard pieces rather than one clever move. Notice that the weight sits in different places: some prompts are mostly assembly, some mostly measurement, some a forecast or an allocation. Read them to calibrate how different prompts in one field can sound; then build your own task on your own data instead of copying one.

### What these prompts leave out

Each prompt pins the question, the outputs and the baseline, and stops there. None names the method, the comparison group, the adjustment or the thing to watch for; those are what the solver has to discover. Asking for several results is not the same as listing steps: a stakeholder asks what they need to decide, never how to get there. If your draft says "be careful about" anything, cut that sentence.

Survey Research & Official Statistics

These four prompts turn on how survey and administrative numbers are produced. Each wants a different deliverable: a distribution with its change, a fiscal note, a reconciled table and a scorecard.

### How much of the state carries a heavy energy burden?

I run the research desk at the state energy office. The legislature is drafting a bill-assistance program, and the draft says households whose home energy costs are more than 6 percent of income qualify. Before members settle on that line they want the whole picture: what share of households sit above 6, 10 and 15 percent, which income deciles and kinds of households those are, and how many households that means statewide and in each of our nine planning regions.

One member keeps asking whether this has grown since we last looked five years ago, and if so whether bills went up or incomes fell behind. The folder has the two most recent non-overlapping five-year ACS microdata files for the state, our planning-region definitions, the utilities' rate filings and our own LIHEAP participation report. A short memo for the committee and a table they can quote from would be ideal.

**Answer shape**

Cuts of a distribution with a change: shares and counts above each line, statewide and by region, income decile and household type, each with an interval, and the change between periods split into a cost part and an income part.

**Where the work is**

Mostly measurement.

Building the burden ratio from fields recorded in different ways: utilities bundled into rent, allocated and top-coded costs, and incomes near zero or negative, each needing a treatment the data support.
Fitting the planning regions to survey geography that does not nest neatly and was redrawn after the 2020 census, so the two periods stand on a common footing.
Replicate-weight intervals for every share, count and change.
Splitting the change into costs and incomes, and showing the order of the split does not flip the answer.
Checking the totals against the LIHEAP report and the federal affordability data.
**Real data to build on**

ACS Public Use Microdata Sample (with allocation flags and 80 replicate weights), the Department of Energy's Low-Income Energy Affordability Data tool, EIA Form 861 utility data, LIHEAP Performance Management data.

### At what income cap does the property tax refund cost $40 million?

We're the fiscal staff for the House tax committee. A member's bill would refund property tax above 4 percent of income to homeowners and renters, with an income cap that is still blank. The appropriation is $40 million.

For caps from $40,000 to $100,000 in $10,000 steps, what would the program cost in its first full year, split between homeowners and renters, and at what cap does it reach $40 million? Members will ask how sure we are, so give ranges and say what the ranges mostly depend on. Attached: ACS microdata for the state, county assessor summaries, six years of the neighboring state's refund program statistics, and our own income tax return counts by income band. A one-page fiscal note plus the cost table is what goes to members.

**Answer shape**

Scenarios and the flip point: cost at each cap for homeowners and renters with a range, the cap at which cost crosses $40 million, and the main sources of the range.

**Where the work is**

Estimation of a quantity nobody observes.

Eligibility built from survey reports of tax, rent and income that are top-coded and noisy.
Renters' implied property tax estimated from rent, using the assessor summaries.
Claiming modelled from the neighboring program's ramp by income and age, then carried over to this state's population.
The eligible population calibrated to the state's own return counts by income band.
Each uncertainty carried into the cost curve and the flip point, and ranked by how much of the range it explains.
**Real data to build on**

ACS PUMS (property taxes, rent, income), Minnesota's homeowner and renter property tax refund statistics (Department of Revenue figures, summarized by Minnesota House Research; renters moved to an income tax credit from tax year 2024), IRS Statistics of Income state data by income bracket, the Lincoln Institute's Significant Features of the Property Tax.

### One county-by-year table of jail populations

I'm the analyst for the state sentencing commission. Commissioners want one table: average daily jail population for every county, 2015 through 2024, so they can see where pretrial detention grew. The sources do not line up. The federal jail surveys cover some years, the state jail inspector reports by facility every month, and the counties report their own numbers to us.

Please send back the county-year table, how it ties to the statewide total each year, which counties account for most of the statewide rise in people held before trial, and a short note on anything you could not reconcile. Everything we have is in the folder.

**Answer shape**

Fields conformed to one schema: one row per county-year, a bridge to the statewide total for each year with the unresolved residual, and each county's contribution to the statewide pretrial rise.

**Where the work is**

Mostly assembly.

Facility records linked to counties across name changes and ID gaps.
Populations in jails that hold people for several counties split back to the sending counties, from booking shares that move over time.
One-day counts turned into average daily population, with seasonal gaps filled.
The federal survey years used as a check, with each disagreement explained rather than overridden.
County contributions to the pretrial rise that add up to the statewide change.
**Real data to build on**

BJS Census of Jails and Annual Survey of Jails public-use files (ICPSR), the Vera Institute's Incarceration Trends data, the Texas Commission on Jail Standards monthly population reports, the Virginia Compensation Board's jail population reports.

### Which Household Pulse indicators can we keep citing?

Our state data center republished twelve state-level indicators from the federal Household Pulse Survey on a public dashboard, from food insufficiency to being behind on rent, while response rates fell into single digits. Now that the state-level Pulse series has ended, the board is deciding which of the twelve to keep citing in our annual indicators report, against the standard it adopted last year: within 3 points of what a high-response survey would show, with a coefficient of variation under 15 percent.

For each indicator, give keep, keep with a caveat, or drop, with the reason. The board also wants to know whether any of these got worse as response fell, because if so some figures we already published may need a footnote. The folder has the Pulse public-use files, the ACS and CPS tables we usually compare against, and the board's standard. A one-page scorecard, please.

**Answer shape**

A scorecard against thresholds: twelve indicators, each with estimated bias, coefficient of variation and a keep, caveat or drop call, plus the published periods that need a footnote.

**Where the work is**

Mostly validation.

Matching each indicator to a benchmark on population, period and question wording, which only some allow.
Estimating bias where a match exists, net of the benchmark's own sampling error.
Extending the bias to the unmatched indicators through the response pattern the matched ones reveal.
Coefficients of variation from the replicate weights.
Relating bias to response rates across collection periods to find which past figures are suspect.
**Real data to build on**

Census Household Pulse Survey public-use files with replicate weights (April 2020 to September 2024, before the survey moved into the Household Trends and Outlook Pulse Survey), ACS 1-year estimates, the CPS Food Security Supplement, NHIS early release estimates, and the Census Bureau's published nonresponse bias analyses for Pulse.

Urban & Regional Science

Five prompts on places, flows and city operations: a bridge with a short projection, a pricing dial for 120 blocks, a monitoring rule, a causal estimate and a root-cause split.

### From 14,000 permits to 6,500 homes

The mayor said in the State of the City that we permitted 14,000 new homes over five years. The housing coalition's report says the city added only 6,500 occupied homes over the same period. Both numbers are being quoted at council, and both cite public data.

I'm the council's budget analyst. I need a bridge from one number to the other that a council member can follow line by line, with each line sized, and whatever is left that nobody can explain. Since the mayor's office will ask what comes next, also tell me roughly how many of the permits already issued should become occupied homes in the next two years. The folder has building permits, certificates of occupancy, demolition permits, the Census housing unit estimates, ACS tables and the USPS vacancy counts.

**Answer shape**

A bridge between two totals, permits to occupied homes, each line with a value and a range, the residual, and a two-year projection from the permits in the pipeline.

**Where the work is**

Mostly attribution.

The lag from permit to completion estimated from matched permit and completion records, with recent permits that have not finished yet handled honestly.
The share of permits that never build.
Demolitions and conversions netted out.
The survey's occupied count, with its sampling error and a change in occupancy.
A residual that means something only once every line carries its uncertainty.
The pipeline projection built from the same lag estimates.
**Real data to build on**

Census Building Permits Survey, NYC Department of City Planning Housing Database (permits, completions and demolitions by job), Census Survey of Construction completion times, Census Population Estimates housing unit series, ACS, HUD aggregated USPS vacancy data (released only to registered government agencies and nonprofit organizations).

### Meter rates for the next pricing cycle

Our transportation department adjusts parking meter rates block by block twice a year, aiming for blocks that are about 85 percent full at the weekday midday peak so a driver can usually find a space. For the downtown district's 120 blocks, what rate should each block carry next cycle?

Two council members say last spring's changes did not work, so start with how close the blocks we changed actually got to the target. Then the new rates, the number of blocks going up and down, the average change, and which blocks you are least sure about. The sensor occupancy data, every past rate change, the block list and the pricing policy are in the folder.

**Answer shape**

Setting one dial per block: an evaluation of the last cycle, a rate for each block, the counts up and down, the expected occupancy band and the least certain blocks.

**Where the work is**

Modeling, then allocation under the policy's steps and limits.

Scoring past cycles against the target block by block.
Occupancy capped at full, so on full blocks the demand above capacity is never seen and the price response has to be estimated as censored.
A response that varies by block, pooled across similar blocks where history is thin.
That response separated from the drift back toward normal that past changes, which followed occupancy, would have seen anyway.
Rates set within the policy's steps and bounds, with a band on where each block should land.
**Real data to build on**

SFpark pilot data from SFMTA (sensor occupancy and rate changes by block), Seattle's annual paid parking occupancy studies on Seattle Open Data, the LADOT parking meter occupancy archive (LA Express Park sensors, a rolling 36 months) on the Los Angeles open data portal.

### When can the Monday crash post call a week unusual?

Every Monday our road safety dashboard posts last week's injury crashes, and twice this year the press ran "crashes plunge" stories off our post that did not hold up. I manage the dashboard. Write me a rule for when the Monday post may call a week unusually high or low, and tell me how many weeks a year it would do that when nothing has really changed.

I also owe the communications director an account of those two weeks: what was actually going on. The crash extract, the weekly posts as they were published, and the daily weather log are attached.

**Answer shape**

A monitoring rule with its expected alert count, the weeks it would have flagged over the last few years, and an account of the two published weeks.

**Where the work is**

Designing a rule, plus a short investigation.

The reporting-delay distribution, which changed when electronic reporting rolled out.
A nowcast of the latest weeks from that distribution.
A baseline with season, weather and holidays.
A threshold set on held-out years, so the false-alert count is real.
The two press weeks reconstructed from the posts as published, sizing how much of each drop was reports that arrived later and how much was real.
**Real data to build on**

Chicago Traffic Crashes on the Chicago Data Portal (crash date and date police were notified), NYC Motor Vehicle Collisions, NOAA GHCN-Daily weather.

### How many shootings did the outreach teams prevent?

I direct the city's office of violence prevention. Two years ago we funded street outreach teams in six community areas. The council's public safety committee is weighing a third year at $9 million and wants to know how many shootings the teams prevented each year compared with what would have happened without them, with a range. Members from the neighboring wards will ask whether shootings simply moved next door.

Shooting victimization records, the program areas and start dates, outreach contact logs and the police district boundaries are in the folder. A two-page brief and one chart.

**Answer shape**

A before-and-after estimate with a control: shootings prevented per year and per area with a 90 percent range, and the change in neighboring areas.

**Where the work is**

Mostly modeling.

The areas were chosen at a peak, so part of any fall is reversion and has to be separated out.
A comparison built from areas whose shootings followed the same path before the program.
The effect on neighboring areas estimated, not assumed away.
Inference that suits overdispersed counts in only six treated units.
Per-area and per-year estimates that add up to the total the committee will quote.
**Real data to build on**

Chicago Data Portal victims of homicides and non-fatal shootings, Chicago community area boundaries, Philadelphia shooting victims on OpenDataPhilly, Gun Violence Archive, city announcements of program areas and start dates.

### Why did east-side bike share trips fall?

Summer bike share trips at our 40 east-side stations fell 18 percent from last year while the rest of the system grew. The operator blames the scooter pilot that launched in May, the council member for the area blames the road reconstruction, and our planning staff think it was the weather.

I need to tell the director which explanation holds up and roughly how much of the drop each accounts for, and whether we should expect the trips back next summer once the street work is finished. The trip files, station status snapshots, scooter trip data, construction permits and daily weather are attached.

**Answer shape**

Hypotheses versus evidence: the explanations ranked by trips accounted for, with ranges, the part left over, and next summer's expected trips.

**Where the work is**

Mostly investigation.

A trip only happens when a bike and a dock are available, so trips lost to empty or full stations are estimated from the status snapshots before any explanation is tested.
Weather netted out against the rest of the system.
The scooter and construction effects separated by their different timing and geography.
Shares reconciled to the 18 percent, with the residual stated.
A projection for next summer that keeps the effects that will persist and drops the ones that end.
**Real data to build on**

Divvy trip data and historical station status (Chicago Data Portal, 2013 to 2022, with no records from July to December 2019), Chicago E-Scooter Trips, CDOT street closure permits, NOAA GHCN-Daily, Citi Bike trip data and GBFS feeds.

Education & Learning Sciences

Five prompts on measurement, evaluation and planning: a flagged set, a schedule, a grid of effects, a capped list and a new score.

### Where to send 30 test-security monitors

I'm in the state assessment office. After the testing scandal in the state next door, the superintendent wants unannounced test-security monitors in schools next spring. We can fund 30 visits. Which 30 schools, what in each school's results puts it on the list, and how many of the 30 would we expect to land there by chance alone?

The folder has eight years of school results by grade, enrollment, the schools that had confirmed irregularities in the past, and the test security manual.

**Answer shape**

A flagged set with a stated rule: the 30 schools with the evidence for each, and the expected number of false flags among them.

**Where the work is**

Triage across thousands of school-grade results.

Gains measured for the same cohort from one grade to the next.
Each gain judged against how much gains move in schools of that size.
Whether the gain held the following year, since real gains last and inflated ones tend to reverse.
A combined score whose null distribution gives the false-flag count.
The score checked against the past confirmed cases, to show it would have found them.
**Real data to build on**

Texas Education Agency STAAR and Georgia GOSA school-level results by grade, California CAASPP research files, EDFacts assessment data.

### Which schools get portables, and when?

I'm the facilities planner for a district with 28 elementary schools. The board has money for 12 portable classrooms over the next five years and wants to know which schools get them and in which year, so that no school runs over capacity. They will also ask what changes if growth is faster than we expect, and which schools' dates are shaky.

The folder has ten years of enrollment by school and grade, county births, housing permits with addresses, attendance boundaries and each school's capacity.

**Answer shape**

A sequenced schedule under capacity: portables by school and year, the year each school first exceeds capacity, the schedule under faster growth, and the schools whose timing is least certain.

**Where the work is**

A forecast feeding an allocation.

Kindergarten projected from births five years earlier and from new housing geocoded to attendance zones.
Later grades from cohort survival ratios that differ by school and are noisy for small schools.
The projection method chosen by back-testing on past years.
The 12 portables scheduled against the projection's range, not its point.
The faster-growth scenario rerun through the same schedule, with the schools that change named.
**Real data to build on**

NCES Common Core of Data enrollment by school and grade, CDC WONDER natality by county (counties of 100,000 or more; smaller ones are grouped), Census Building Permits Survey and local permit portals, state facility capacity reports.

### The four-day week, grade by grade

Our state board is deciding whether to keep allowing districts to move to a four-day school week. About forty rural districts have switched over the past decade, in different years. Board members want the effect on achievement for each grade from 3 to 8, in reading and in math, so they can see whether younger students are affected differently, and whether the effect fades or deepens the longer a district stays on the schedule. Please include ranges.

The folder has the districts with their switch dates, district test results by grade and year, and district characteristics.

**Answer shape**

A grid of cells, an effect with an interval for each grade and subject, plus the effect by years since switching.

**Where the work is**

Mostly modeling.

Districts switched in different years, so each cell needs a comparison from districts not yet switched rather than one pooled regression.
Scores put on a scale that is comparable across years and grades.
Prior paths checked cell by cell.
Inference at the district level with few switchers per cell.
The effect traced by years since switching, which the late switchers can only partly inform.
**Real data to build on**

Stanford Education Data Archive district estimates by grade, subject and year; the Colorado Department of Education's four-day school week manual and Missouri's state list of four-day districts (check what other states publish); NCES Common Core of Data district characteristics.

### Three campuses for completion coaching

I lead institutional research for a state university system with 14 campuses. The chancellor will fund completion coaching at three campuses next year and wants the three where students graduate least compared with what we would expect given who enrolls there.

List the three, the next campus below the line and how close it came. For each of the three, tell us which entering students the shortfall is concentrated in, so the coaching can be aimed. The folder has six years of IPEDS outcome measures, our entering-cohort profiles and College Scorecard data.

**Answer shape**

A ranked list under a cap: three campuses, the first campus left out, the margin, and each selected campus's shortfall split by entering group.

**Where the work is**

Modeling, then attribution.

Expected graduation adjusted for entering students (Pell eligibility, part-time and transfer-in status, preparation) with a model fitted across the system and its peers and checked out of sample.
Campus residuals shrunk for cohort size and cohort-to-cohort swings before ranking.
The margin to the fourth campus stated with its uncertainty.
Each selected campus's shortfall split across entering groups, adding up to its total.
**Real data to build on**

IPEDS Graduation Rates and Outcome Measures (by Pell status, attendance and entering status), College Scorecard, state university system dashboards.

### One school climate score for the report card

Our district's school survey goes to students, parents and teachers every spring. The superintendent wants a single school climate score for each of our 95 schools, to sit on the report card next to test scores, and the list of schools in the bottom tenth for a support visit. Principals will ask why their score moved from last year, so we need to know which moves are real.

The folder has three years of item-level results by school and respondent group, the number of respondents in each, and the survey's item list. A one-page explanation of the score for principals, please, and the scores and list in a spreadsheet.

**Answer shape**

A defined metric with its properties: a climate score with an interval for each school, the bottom-tenth list, and the schools whose change from last year is larger than noise.

**Where the work is**

Designing the metric itself.

Items checked for whether they measure the same thing across respondent groups and years before they are combined.
Each group's weight set by how reliably it measures the school.
Scores shrunk for schools with few respondents.
The bottom tenth drawn with intervals, naming the schools near the line.
Year-to-year changes separated from noise, using the same uncertainty.
**Real data to build on**

NYC School Survey results by school (item-level for students, parents and teachers), Chicago 5Essentials reports, California Healthy Kids Survey district reports.

---

## Business Operations and Finance

These twenty prompts come from operating jobs: a supply chain desk, a finance office, a compliance unit, a housing provider, a purchasing team, a city service and a store chain, plus the operations side of production, corporate finance and healthcare, which sit in Physical & Environmental Sciences, Quantitative Finance and Healthcare Delivery & Health Economics. The hard part is still an estimate, a forecast or a causal judgment the data forces, never a policy checked row by row. The full page is Example prompts: Business Operations and Finance.

Supply Chain & Logistics

Both of these turn on demand the records do not show directly: a capped shipment record in one, a book of sales that keeps being revised in the other.

### How much of each item to order before the holiday freeze

I run purchasing for the state warehouse that supplies every licensed liquor store in the county. Our suppliers stop accepting orders on November 20 and the next truck after that lands in mid-January. For the 150 items that make up most of our December volume, I need the order quantity for the last pre-freeze purchase, the chance that each item still runs out before the January truck, and the cases of store orders we expect to leave unfilled across the season.

Last year we ran out of 31 of those items and still ended January with too much of others. The folder has three years of store orders and what we actually shipped against them, our special-order log with requested and filled quantities, warehouse receipts, and our service target. A spreadsheet the buyers can work from and a one-page note for the director, please.

**Answer shape**

A decision per item: an order quantity, a stockout probability and expected unfilled cases, plus a season total.

**Where the work is**

Mostly estimation of something the records hide.

Recovering demand from shipments that were capped whenever stock ran short, using the gap between orders and fills.
Separating the holiday lift from the pull-forward when stores order early because they expect shortages.
Building each item's lead-time spread from the receipts rather than the supplier's quoted lead time.
Carrying demand and lead-time uncertainty into a quantity that meets the service target, item by item.
Backtesting the method on last year's freeze.
**Real data to build on**

Montgomery County, Maryland, Alcohol Beverage Services warehouse and store sales and its special-order log (ordered and filled quantities, days to fill), Iowa Alcoholic Beverages Division liquor sales invoice lines.

### How much of the outstanding export book will ship by year end

I head logistics for a grain exporter. Our board wants to know how much of the wheat and soybeans already sold for export will actually leave the country by the end of the marketing year on August 31, by destination, and what that means for the rail cars we have booked for June through August. They also want the share of the open book likely to be cancelled or rolled into next year.

The folder has the weekly export sales reports for the last eight marketing years, export inspections by port and destination, the rail car order and fill records, and our own booking sheet. A table by commodity and destination, the expected shipments by month with a range, and a short memo.

**Answer shape**

A forecast with a band: shipments by commodity, destination and month, a cancellation and roll-over share, and the rail cars that implies against the booking.

**Where the work is**

Mostly forecasting.

Reconstructing each week's true outstanding balance, since reported sales are revised, cancelled and moved between destinations.
Measuring how the end-of-year shipping pace depends on how large the open book still is, from past years.
Modeling cancellations, which rise when prices move against buyers.
Converting tonnes to rail cars through the actual fill rates on past orders.
Scoring the method on the last three marketing years before using it.
**Real data to build on**

USDA Foreign Agricultural Service weekly Export Sales, USDA Federal Grain Inspection Service export inspections, and the USDA AgTransport rail car order and fill tables.

Accounting, Audit & Compliance

Two of these estimate an accounting quantity nobody has recorded yet; the other two measure a rate of error or violation from records that were reviewed or inspected on purpose, not at random. None checks records against a rule.

### The year-end accrual for bills that have not arrived

I'm the controller for a large city. At June 30 we have to book what we owe for goods and services received but not yet invoiced. For years we've used the same rule of thumb, and last year the auditors said it understated the liability. I need the accrual by department and fund at June 30, a range around the total, and an estimate of how wrong our rule of thumb was in each of the last three years.

The folder has five years of invoice-level payments with invoice, due and payment dates and purchase order numbers, the department and fund codes, our accrual entries and the auditors' management letter. A schedule the auditors can tie out and a one-page memo.

**Answer shape**

A measured total with a range, broken out by department and fund, plus a backtest of the old method for three year-ends.

**Where the work is**

Mostly measurement.

Building the lag from service period to invoice from the purchase order and invoice dates, since payment date alone measures the wrong thing.
Finding where the lag changed, for example after a new payments system or a vendor change, and using the recent pattern rather than the five-year average.
Treating recurring and one-off vendors separately, because their invoices arrive on different timetables.
Testing the method against what actually arrived after past year-ends.
Carrying the lag uncertainty into the range.
**Real data to build on**

City of Los Angeles Controller's checkbook (invoice lines with invoice, due and payment dates and PO numbers), the Connecticut state ledger and payments data.

### How much pass-through grant money lacks support

Our state oversight office sends federal money to about 600 local governments and nonprofits. The legislature asked how much of last year's $2.1 billion in pass-through spending would not survive an auditor's review for documentation, and whether the problem is concentrated in particular program types or kinds of recipient. They want a number they can quote with a confidence bound, not a list of bad recipients.

The folder has ten years of single audit results for our recipients (findings, questioned costs and the awards each audit covered), our award ledger, and the federal rules on cost documentation. Please send a short memo and the table behind it.

**Answer shape**

A projected total with a bound, split by program type and recipient type, and where it is concentrated.

**Where the work is**

Mostly estimation from a selected sample.

Recognising that audits test only each recipient's major programs, chosen by size and risk, so findings are not a random sample of spending.
Projecting questioned costs to unaudited spending with weights that undo that selection.
Handling the heavy skew in questioned costs, where a few findings carry most of the dollars.
Separating known questioned costs from likely ones, as auditors do.
Checking that the bound has the coverage it claims on past years.
**Real data to build on**

The Federal Audit Clearinghouse single audit data (general, federal awards, findings and questioned costs), USAspending assistance transactions, and the Uniform Guidance (2 CFR 200).

### Is the fall in improper payments real?

I lead program integrity for a large health insurer's government business. The improper payment rate for our durable medical equipment claims fell from 31 percent to 19 percent in two years, and leadership wants to announce it. Before we do, I need the rate for each of the last five years with an interval, how much of the fall comes from fewer errors and how much from changes in how claims were reviewed or which claims were sampled, and the two supply categories that still drive most of the improper dollars.

The folder has the claim-level review results for those five years, the sampling documentation, the reasons each claim was judged improper, and the review contractor's procedure changes. A short memo and the table behind it.

**Answer shape**

A rate series with intervals, a decomposition of the change into real and procedural parts, and the two drivers.

**Where the work is**

Mostly measurement.

Weighting the stratified review sample so each year's rate describes all claims, not the sample.
Separating error types (missing documentation, medical necessity, coding), because a procedure change can move one without the others.
Restating earlier years under the later review procedures to see what a like-for-like change would have been.
Intervals that respect the sample design.
Ranking supply categories on improper dollars, not counts.
**Real data to build on**

CMS Comprehensive Error Rate Testing (CERT) claim-level data and the annual improper payment reports.

### Which permits to inspect next year

I run the water enforcement section of a state environmental agency. Next year we can do 220 compliance inspections of wastewater permit holders. I want a list that finds the most facilities in serious violation, the number of serious violators we expect it to find compared with how we chose last year, and how many serious violators would still go uninspected.

The folder has eight years of discharge monitoring reports against permit limits, our inspection and enforcement history, the permit details, and the agency's definition of a serious violation. A ranked list, the expected yield and a one-page memo.

**Answer shape**

A ranked selection with its expected yield, compared with the current method, plus the expected misses.

**Where the work is**

Mostly prediction under selection.

Facilities report their own monitoring, at frequencies that differ by permit, so exceedance counts have to be put on a common footing.
Past inspections were targeted, so violation rates found on inspection overstate the rate among uninspected facilities.
A risk model validated on years it did not see.
Turning predicted risk into expected serious violators found, and the misses.
Comparing with last year's selection on the same footing.
**Real data to build on**

EPA ECHO discharge monitoring reports, ICIS-NPDES permit, inspection and enforcement data.

Physical & Environmental Sciences: production and maintenance

Both ask what equipment would have done under a different choice, from logs that were never designed to answer it.

### Should heavy trucks go to a longer service interval?

I manage the city's vehicle fleet. The shop wants to move refuse trucks and heavy dump trucks from preventive maintenance every 6,000 miles to every 9,000, to free up bay time. Before I sign off I need, for each truck class, the expected change in breakdowns per year, the downtime and repair cost that adds, and the bay hours it frees. If the longer interval only makes sense for some classes, say which.

The folder has fifteen years of work orders (preventive and repair, with labor, parts, downtime and warranty flags), the vehicle inventory with in-service and retirement dates, monthly fuel and mileage, and the shop's labor rates. A decision table and a one-page note, please.

**Answer shape**

A comparison of two settings per truck class: breakdowns, cost and freed bay hours, with ranges and a call for each class.

**Where the work is**

Mostly modeling.

Turning the work orders into time-to-failure since the last service, with trucks retired or still running at the end of the record treated as censored.
Separating the effect of the service interval from age and duty, since older and harder-worked trucks were serviced more often.
Pricing a breakdown with its downtime, not just the repair bill.
Projecting the failure curve to 9,000 miles, which the fleet has rarely reached, and saying how far the data supports it.
Netting the freed bay hours against the added repairs.
**Real data to build on**

City of Cincinnati fleet work orders, fleet inventory, fuel transactions and monthly costs, and the National Transit Database's vehicle and breakdown data for comparison.

### Which turbine faults cost the most energy

I'm the asset manager for a wind farm. The owners will fund one reliability project next year: a gearbox oil program, a pitch system retrofit, or more spares for converters. For each fault family, I need the energy we lost to it over the last three years, what each project would recover per year, and the payback at our contract price.

The folder has ten-minute operating data for every turbine, the status and fault log, the grid curtailment notices, the maintenance reports and the price schedule. A ranked table and a one-page memo for the owners.

**Answer shape**

Attribution and a choice: lost energy by fault family, recoverable energy and payback per project, and the pick.

**Where the work is**

Mostly attribution.

Building each turbine's expected output from wind speed and direction, so lost energy is measured against what it would have made.
Separating stops for faults from curtailment and scheduled maintenance, which the status codes mix.
Linking chains of related fault codes into one event, so a single failure is not counted several times.
Estimating how much of each fault family a project would actually prevent, from turbines and periods where something similar changed.
Pricing recovered energy at the hours it would have been made.
**Real data to build on**

The Kelmarsh and Penmanshiel wind farm data (SCADA, status and fault logs, CC BY 4.0, on Zenodo).

Quantitative Finance: corporate finance

A forecast against a cap, then an attribution of a performance gap. Neither is a formula filled in from given inputs.

### Can we afford the next five years of capital projects?

I'm the city's chief financial officer. Council will vote in March on a five-year capital plan funded mostly with new debt. Our policy caps debt service at 10 percent of general fund revenue. I need the debt-service ratio for each of the next seven years with a range, the year it comes closest to the cap, and the largest plan that stays under the cap with 90 percent confidence.

The folder has ten years of budget and actuals by fund and department, the project-to-date capital budgets and spending, our outstanding debt schedule, the plan's project list and the revenue forecast in the budget book. A spreadsheet finance staff can update and a two-page note for council.

**Answer shape**

A path with a band against a cap, the year of tightest headroom, and the largest plan size that clears it.

**Where the work is**

Mostly forecasting.

Spending timing: projects in the history spent far more slowly than budgeted, so borrowing dates have to come from how past projects actually drew down.
Revenue: the budget book's forecast has to be checked against how past forecasts missed, and the miss carried into the range.
Separating one-off revenues and transfers from the recurring base the cap is measured on.
Interest-rate scenarios for debt not yet issued.
Solving for the plan size at the confidence level council asked for.
**Real data to build on**

San Francisco and San Diego budget and actuals and capital project data (both ODC-PDDL), Maryland operating budget data.

### Why our default fund trails its peers

I'm on the investment committee of a superannuation fund. Our default product returned 1.1 percentage points a year less than the median of comparable products over seven years. Members are asking why. I need the gap split into fees and costs, asset allocation and returns within asset classes, a view on which parts are persistent, and the share of the gap we could close by moving fees to the median.

The folder has the regulator's quarterly product statistics for all default products, our own allocation history and the investment policy statement. A table and a two-page memo for the board.

**Answer shape**

An attribution of a gap into parts that add up, with a persistence check on each and a sized fee scenario.

**Where the work is**

Mostly attribution.

Choosing a peer group that matches the product's age-based design and risk, not all products.
Putting returns, fees and allocations on the same timing, since they are reported on different bases and periods.
Splitting the gap so the parts add up without depending on the order they are taken.
Testing persistence across subperiods rather than over the whole span.
Sizing the fee scenario with allocation held fixed.
**Real data to build on**

APRA Quarterly MySuper Statistics and the comprehensive product performance package (native workbooks, CC BY 4.0).

Property & Real Estate Management

A turnover and rent forecast from bond records, then a causal question about what hearings do.

### How many homes will come back to us next year, and at what rent?

I'm the asset manager for a community housing provider with 1,400 homes across twelve suburbs. The board is setting next year's budget and wants the number of homes that will turn over, the rent we can expect at re-letting in each suburb compared with this year's rents, and the rent lost while homes sit empty. They also asked whether turnover is rising.

The folder has the state's rental bond lodgements and refunds for four years, the government rent and sales report, our own tenancy list and our vacancy log. A table by suburb and a short budget note.

**Answer shape**

A forecast by suburb: turnovers with a range, re-letting rent against current rent, and lost rent, plus a trend call.

**Where the work is**

Mostly estimation.

Inferring tenancy lengths from lodgements and refunds, with tenancies still running treated as censored.
Adjusting re-letting rents for dwelling type and bedrooms so suburbs with different stock compare fairly.
Separating seasonality from trend in both turnover and rents.
Relating our homes to the market, since our tenants stay longer than average.
Carrying the uncertainty into the budget lines.
**Real data to build on**

NSW Fair Trading rental bond lodgements and refunds (monthly and quarterly native workbooks, CC BY 4.0) and the NSW Department of Communities and Justice Rent and Sales Report.

### Do hearings get code violations fixed faster?

I run housing code enforcement for a city. We send about a third of open cases to an administrative hearing. A councilmember wants every case over 60 days to go to hearing. I need to know how much faster hearings actually get properties into compliance, whether that differs by violation type and owner type, and how many more cases a 60-day rule would close within six months, given our hearing officers' capacity.

The folder has six years of cases, inspections, hearings, violations and permits. A short memo with the estimates and a table by violation type.

**Answer shape**

An effect with heterogeneity, then an opportunity sized under a capacity limit.

**Where the work is**

Mostly causal.

Time to compliance with cases still open treated as censored.
Cases sent to hearing differ from the rest (worse violations, absentee owners), so a raw comparison mixes selection with the hearing's effect.
Separating cases closed by repair from cases closed administratively.
Effects by violation and owner type.
Translating the effect into cases closed under the 60-day rule with hearing capacity binding.
**Real data to build on**

City of New Orleans code enforcement cases, inspections, hearings and violations (CC0), Kansas City neighborhood preservation violations.

Purchasing & Procurement

Total cost across unlike bids, then a spending rise split into the parts a procurement officer can act on.

### Which internet bid is cheapest over five years?

I'm the technology director for a school district. We have four bids for district-wide internet and wide-area network service: different speeds, contract lengths, installation charges and price steps. The board will pick one in February. I need the five-year cost of each bid at the bandwidth we will actually need, how that need grows, and how each bid's price compares with what similar districts in the state pay.

The folder has the bids, our bandwidth history, the federal program's request and commitment records for every district in the state, and the program's discount rules. A comparison table and a one-page recommendation.

**Answer shape**

A choice among four options on total cost with growth scenarios, plus a benchmark of each price against peers.

**Where the work is**

Mostly decision support.

Forecasting bandwidth need from our history and from peers that grew earlier.
Putting bids with different speeds, terms and steps on a cost-per-capacity footing over the same five years.
Benchmarking prices against peers after allowing for service type, distance and number of bidders.
Applying the discount the district will actually receive.
Showing which bid wins under each growth scenario.
**Real data to build on**

USAC E-Rate data: FCC Form 470 requests, Form 471 line items and funding commitments (public domain).

### Why supplies spending went up 11 percent

I'm the state's chief procurement officer. Spending on office, janitorial and maintenance supplies rose 11 percent this year. The governor's office wants to know how much of that is higher prices, how much is buying more, how much is a shift to costlier items, and how much is agencies buying off contract. I also need the savings if off-contract buying returned to last year's share.

The folder has three years of contract line items with quantities and units, purchase card transactions, the statewide contracts and their price lists. A decomposition table and a short memo.

**Answer shape**

A change split into price, quantity, mix and leakage, summing to the total, with a sized savings scenario.

**Where the work is**

Mostly assembly and attribution.

Matching the same item across years when descriptions, units and pack sizes change.
Finding off-contract purchases in the card data, which uses merchant names rather than contract numbers.
Building a price index on matched items that is not distorted by new items.
Splitting the change so the parts add up.
Sizing the savings at contract prices for the leaked items.
**Real data to build on**

Delaware contract line items and purchase card transactions (public domain), Canada's proactive disclosure of contracts and contract history.

Healthcare Delivery & Health Economics: hospital and pharmacy operations

Capacity against a waiting-time target, then drug spend split into price, volume, mix and missed savings.

### How many extra sessions to clear the year-long waits

I manage elective care planning for a health board. The government's target is that nobody waits more than 52 weeks for a first outpatient appointment by March 31. For each of our six largest specialties, I need the extra clinic sessions needed to hit the target, the number of patients who will still breach it if we add only what our budget covers, and when each specialty would clear.

The folder has three years of monthly waiting-list snapshots by specialty and weeks waited, additions and removals by reason, our clinic session activity and the budget. A table and a two-page memo.

**Answer shape**

Required capacity per specialty, expected breaches at the funded level, and a clearance date for each.

**Where the work is**

Mostly forecasting.

Separating removals that were seen from removals for other reasons (validation, moved away, no longer needed), which hide demand.
Forecasting additions with season and referral trend.
Following the waiting cohorts through, since who is seen depends on urgency as well as time waited.
Converting sessions into first appointments by specialty from our own activity.
Ranges on the breach counts.
**Real data to build on**

Public Health Scotland stage of treatment waiting times (open data, OGL), the Welsh Government NHS activity and performance statistics (StatsWales).

### Why our pharmacy spend rose 14 percent

I'm the pharmacy director for a state Medicaid program. Our outpatient drug spend rose 14 percent last year against 6 percent the year before. The legislature wants it split into price changes, more prescriptions, a shift to newer drugs, and generics that came to market but were not picked up, and they want next year's spend with a range under two preferred-drug-list options.

The folder has five years of our utilization by drug, the national drug price benchmarks by week, the federal upper limits, and the two list options. A memo and the table behind it.

**Answer shape**

A decomposition that sums to the change, then a two-scenario forecast with ranges.

**Where the work is**

Mostly attribution and forecasting.

Putting units on one footing across package sizes and dosage forms.
A price index on matched drugs, with new drugs handled separately.
Measuring how fast spending shifted to new generics, against how fast it could have.
Splitting the change so the parts add up.
Projecting each list option from the uptake seen in past switches.
**Real data to build on**

CMS State Drug Utilization Data, NADAC weekly prices and the Federal Upper Limits files, the Medicare Part D spending dashboard.

Project & Administrative Operations

Staffing to a service standard from a queue that hides its true demand, then a replacement choice against a naive rule.

### How many inspectors to meet a ten-day standard

I run the city's street cleaning and sanitation service requests. The mayor wants to promise that 90 percent of requests will be resolved within ten days. I need the number of field inspectors needed to meet that every month next year, what share we would reach with today's staff, and which request types and districts would miss most.

The folder has five years of service requests with opened, updated and closed times and closure notes, our staffing roster and the union shift rules. A staffing table and a one-page memo.

**Answer shape**

Required capacity by month, expected attainment at current staffing, and where misses concentrate.

**Where the work is**

Mostly forecasting and capacity modeling.

Separating real requests from duplicates and requests closed without service, which inflate demand.
Forecasting monthly demand by type and district, with season and trend.
Measuring the work time each request takes, which the timestamps do not show directly.
Modeling the queue so ten-day attainment can be read off staffing levels.
Ranges on the staffing number.
**Real data to build on**

San Francisco 311 service requests (ODC-PDDL), Kansas City 311, the DC 311 service request layers.

### Which buses to replace first

I'm the fleet planning manager for a transit agency. We are buying 40 new buses next year. I need to know which 40 of our 320 to retire to cut road calls the most, how many road calls a year that saves compared with retiring the 40 oldest, and what it does to spares needed for peak service.

The folder has our vehicle inventory, the national transit database records for our fleet over ten years, our road call log and the peak service schedule. A ranked list and a short memo.

**Answer shape**

A ranked selection against a baseline rule, with the savings and the effect on spares.

**Where the work is**

Mostly prediction.

Road call rates per mile, with exposure that differs by route and assignment.
Separating age from mileage and route severity, since older buses run easier routes.
Model and engine series effects.
Validating on years the model did not see.
Translating the selection into spare requirements at peak.
**Real data to build on**

National Transit Database vehicle, breakdown and service data (public domain), City of Cincinnati fleet records.

Retail Store Operations

One separates real lift from shifted timing; the other measures how competitors respond before any price move is sized.

### Do our monthly sale items sell more, or just sooner?

I manage merchandising for a county-run chain of 25 liquor stores. Every month we put about 200 items on sale. The county council asks whether this makes money. I need the extra units and margin the sales really add per month, net of buying that just moved earlier or later, and the item groups where we should stop discounting.

The folder has four years of monthly sales by store and item, the sale price history, store inventory snapshots and our margin schedule. A short memo and a table by item group.

**Answer shape**

An effect net of timing shifts, with margin, and a stop list.

**Where the work is**

Mostly causal.

Separating the sale-month lift from the dip in the months around it.
Sales capped by stockouts, which hide demand in sale months.
Switching between sizes and brands within a category, which is not new demand.
Items picked for sale because they were already selling well or badly, which biases a simple comparison.
Margin at the sale price against the full price.
**Real data to build on**

Montgomery County, Maryland, Alcohol Beverage Services sales and store inventory with sale prices (public domain), Iowa liquor sales by store and item.

### When to cut our fuel prices

I manage pricing for a chain of 60 service stations. Prices in our city move in a weekly cycle, and our regional manager thinks cutting on Tuesday instead of following the market on Thursday would win volume. I need to know how quickly competitors within two kilometres respond to our cuts, who leads the cycle, and how many days of advantage a Tuesday cut would give us at each station.

The folder has three years of station-level prices for every station in the state, our station list and our price change log. A table by station and a one-page memo.

**Answer shape**

Response times and leadership, then a sized advantage per station.

**Where the work is**

Mostly measurement.

Dating the cycle at each station from noisy price series with gaps.
Finding who moves first and who follows, beyond stations that simply report late.
Measuring response lags to cuts separately from restorations.
Defining each station's competitors by distance and brand.
Turning lags into days of price advantage, with ranges.
**Real data to build on**

NSW FuelCheck station prices (CC BY 4.0), the French fuel price open data (Licence Ouverte), Germany's Tankerkönig price history.

What these prompts have in common

Each one asks for several results that real public data make hard: a ranked set of causes with their contributions, a forecast with honest bands and its drivers, a reconciled table plus findings, a flagged set with its evidence. The work runs through the analysis, so a careful run keeps earning more than a hurried one. None is decided by applying a written procedure, reading a field a certain way, re-deriving a published figure, catching a planted flaw or finding one hidden factor built into the data. None names the method or warns the solver about the trap. And no two share a skeleton. See Deep reasoning.

Investigation strategies and banned look-alikes for every domain are on Stumping strategies. What domain fit means for each domain is on Domains.
