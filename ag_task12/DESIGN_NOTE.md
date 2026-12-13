# ag_task12: Coralhaven Business Finance Corporation, bid for the Nordbrandt SME lots (Architecture 9)

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| L1 | 2.17 | 2.625 | 0.193 | 0.4432 | 0.1074 | 0.8034 | S1 |
| L2 | 1.15 | 1.02 | 0.0435 | 0.4386 | 0.1082 | 0.5712 | forced |
| L3 | 3.45 | 3.897 | 0.235 | 0.8111 | 0.5041 | 1.602 | S2, S3 |
| L4 | 2.75 | 2.201 | 0.197 | 0.5075 | 0.1156 | 0.9514 | forced |
| L5 | 2.85 | 2.384 | 0.166 | 0.6078 | 0.1865 | 1.136 | forced |
| L6 | 2.55 | 2.318 | 0.0943 | 1.051 | 0.2965 | 1.255 | forced |

| Run route | Call | L1 | L2 | L3 | L4 | L5 | L6 |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | 0.972 | 0.8508 | 2.064 | 0.9855 | 1.277 | 1.87 |
| cutoff | wrong | 0.9289 | 0.6401 | 2.003 | 0.8593 | 1.091 | 1.529 |
| generous | wrong | 1.238 | 0.6636 | 2.601 | 1.186 | 1.382 | 1.777 |
| hedge | wrong | 0.4432 | 0.4386 | 0.8111 | 0.5075 | 0.6078 | 1.051 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_L1 | Step1 | 3.705 | 3.469 to 4.079 | moves | - | - | lost |
| F1_L2 | Step1 | 1.578 | 1.532 to 1.608 | moves | - | - | lost |
| F1_L3 | Step1 | 1.73 | 1.692 to 1.863 | moves | - | - | lost |
| F1_L4 | Step1 | 3.393 | 3.197 to 3.796 | moves | - | - | lost |
| F1_L5 | Step1 | 2.724 | 2.604 to 2.976 | moves | - | - | lost |
| F1_L6 | Step1 | 1.737 | 1.645 to 1.775 | moves | - | - | lost |
| F2_L1 | Step2 | 10.79 | 10.59 to 11.38 | - | moves | - | lost |
| F2_L2 | Step2 | 9.491 | 9.313 to 10.01 | - | moves | - | lost |
| F2_L3 | Step2 | 33.37 | 33.03 to 34.36 | - | moves | - | lost |
| F2_L4 | Step2 | 10.25 | 10.05 to 10.83 | - | moves | - | lost |
| F2_L5 | Step2 | 13.62 | 13.4 to 14.27 | - | moves | - | lost |
| F2_L6 | Step2 | 19.25 | 18.96 to 20.1 | - | moves | - | lost |
| F3_L1 | Step3 | 656.5 | 648.1 to 661.5 | - | - | moves | lost |
| F3_L2 | Step3 | 681.2 | 668.9 to 693.9 | - | - | moves | lost |
| F3_L3 | Step3 | 675.1 | 657.7 to 698.4 | - | - | moves | lost |
| F3_L4 | Step3 | 633.1 | 630.2 to 637.2 | - | - | moves | lost |
| F3_L5 | Step3 | 642.5 | 636.4 to 650.1 | - | - | moves | lost |
| F3_L6 | Step3 | 693.5 | 681 to 706.2 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

PASS  shape                                    6 members, 3 stumps (two or more of each)
PASS  golden files the truth's call            golden (1, 0, 1, 0, 0, 0), truth (1, 0, 1, 0, 0, 0)
PASS  variant battery                          42 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: L1, L3
PASS  stump S1                                 dropped alone moves its member L1 (worth 1.15, 6.0 times the family's spread 0.193); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member L3 (worth 2.73, 11.7 times the family's spread 0.235); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone moves its member L3 (worth 1.05, 4.5 times the family's spread 0.235); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   4 distinct wrong calls across the lattice, 3 among the single drops
PASS  falsification check                      golden off by 0.653; rivals off by division_origination_pilot 6.33, reflex_pooled_haircut_history 4.18, unsigned_rawlatest_neverconnected 3.3
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated (0, 0, 0, 0, 0, 0); cutoff (0, 0, 0, 0, 0, 0); generous (0, 0, 0, 0, 0, 0); hedge (0, 0, 0, 0, 0, 0); with 2 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 0, 1, 1, 1, 0))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 1, 1, 1, 1))
PASS  stump S3 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 1, 1, 0, 0, 1))
PASS  stumps on different axes                 axes: against, when, who
PASS  three or more independent steps, two or more hard 3 steps, 3 hard (Step1 hard: S1; Step2 hard: S2; Step3 hard: S3)
PASS  graded figures by step                   every figure in one step; criteria per step: Step1 2, Step2 2, Step3 2
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares Step1 25.0, Step2 25.0, Step3 25.0 (20 to 30, never above 30; total 75.0, about 75); largest item 12.5 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) Step1 lost alone earns 60; Step2 lost alone earns 60; Step3 lost alone earns 60 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar Step1+Step2 lost earns 35; Step1+Step3 lost earns 35; Step2+Step3 lost earns 35 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 10 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 35; S2 fixed alone earns 35; S3 fixed alone earns 35
PASS  the rigorous standard route on the v6 rubric it earns 10 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the calibrated route on the v6 rubric    it earns 10 (45 or under; built against the strongest careful run)
PASS  the cutoff route on the v6 rubric        it earns 10 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 10 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 10 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step Step1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 0% of step Step2 (the step stays hard once named)
PASS  stump S3 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step Step3 (the step stays hard once named)
PASS  open members opened by different stumps  2: L1 by S1; L3 by S2+S3
CORE PASS level 5  ag_task12
```

Unobserved part: Each of six Nordbrandt Bank Australia SME lots' FY2028 (1 July 2027 to 30 June 2028) probability of default, loss given default and exposure at default, whose product is set against the lot's Schedule A contribution (bid iff ECL below it). No file records any of the three: the FY2028 PD depends on each borrower's FX exposure once the seller's forward book runs off (no file says which borrowers are net exporters or how much cover survives into FY2028); the FY2028 LGD depends on what the security will fetch in July 2028 to June 2029, while every valuation on file partly repeats the one before it (no file says by how much); the FY2028 EAD depends on how hard borrowers draw once no LedgerLink feed reaches any system, while the only randomized evidence (the 2024 pilot) withheld one reader of the feed.

Instruments: (1) `credit_review_panel_fy2014_fy2026.csv` (234,101 borrower-years used; default flag, revenue, forward cover ratio) with `trade_settlement_statistics_fy2014_fy2027.csv` (447,828 settled flows by borrower, year, currency and direction; FY2027 is nine months) and `forward_contract_register_20270331.csv` (16,816 outstanding contracts with maturities, none written after 30 September 2026) and the macro series (TWI 61.5 in FY2027, 67.9 in Schedule B). (2) `collateral_valuation_history.csv` (198,538 valuations) with `workout_realisations.csv` (5,031 receiver sales with gross price and sale month) and the CRE capital value index plus its projection to the June 2029 quarter. (3) `defaulted_revolving_facilities.csv` (4,714 defaults with drawn balance twelve months before and at default), `ledgerlink_consent_register.csv` (connection dates and platforms), `ledgerlink_feed_delivery_log_monthly.csv` (deliveries by platform and consuming system, showing the Tallyo outage February 2022 to March 2023 at zero for every system) and `collections_alert_pilot_2024_assignment.csv` (pilot arms; the readout memo states only the collections queue lost alerts).

Referee: No file observes an FY2028 figure. Each step carries a held-out check inside the records: S1 holds out FY2016 and FY2021 (the largest TWI moves of each sign) and predicts the exporter less importer default-rate gap (golden 0.39 pp off; no FX term 1.41, division-level TWI 1.22, unsigned turnover 1.41); S2 fits disposals sold before July 2022 and predicts sales from July 2023 in the falling market (absolute mean log error golden 0.0013; one indexed haircut 0.0258, 20x; indexed origination value 0.0430); S3 holds out the 31 connected defaults whose whole six-month window sat in the Tallyo outage (golden 0.025 off; history plus pilot 0.468, 19x; lot history 0.251; never-connected 0.163). Composite (S1 + 10 x S2 + 10 x S3): golden 0.653 against 4.18 (reflex), 6.33 (rigorous), 3.30 (unsigned).

Strongest standard route: A careful credit analyst fits the PD logit with division-specific TWI sensitivities (no borrower-level signed exposure, no run-off of cover), one indexed haircut on the latest valuation from the disposals, and the 2024 randomized pilot as the effect of losing the feed (history by connection plus the pilot's withheld less control gap). PD Lot 1 2.11, LGD Lot 3 23.2, EAD Lot 3 416.3: every lot falls inside its contribution and the route bids all six lots (Lot 1 and Lot 3 wrong), earning 10 on v6.

Said out loud: S1 ("FX risk is each borrower's signed net position less the cover still running in FY2028") still leaves building signed net shares from 447,828 settled flows, joining the panel's cover ratio, fitting the interaction, and computing FY2028 cover from register maturities against annual exposure; the one-step shortcut (signed net position with cover ignored) bids Lot 1, Lot 4 and Lot 5 and keeps 0% of Step 1. S2 ("revaluations lean on the prior valuation and the disposals measure how much") still leaves joining sales to valuation trails, indexing to the sale month, fitting the two-reading regression with an ageing term, unwinding each current valuation and indexing to twelve sale months; the one-step shortcut (index the origination valuation) keeps 0% of Step 2. S3 ("the outage, not the pilot, shows what losing the feed does") still leaves counting feed months in each default's window by platform, separating the connection uplift from the feed effect, and scoring FY2028 with no feed; the one-step shortcut (pilot effect scaled up) keeps 0% of Step 3.

Worth: S1 worth AUD 1.15M on Lot 1 (6.0x the family's spread 0.193); S2 worth AUD 2.73M on Lot 3 (11.7x the spread 0.235); S3 worth AUD 1.05M on Lot 3 (4.5x). 0 of 2,688 specification combinations flip a lot; thinnest margin Lot 2 at AUD 0.130M (1.89x its Cartesian deviation).

Regimes: S1 acts on the WA trade-services and Darling Downs lots (net exporters whose FY2026 cover of 32% to 36% runs off to 15% to 18%) and opposite on Port Botany importers (cover falls from 36% to 7%, but a stronger dollar helps them), so dropping S1 moves PD up on importers and down on exporters; S2 acts hardest on the Docklands office lot, where the falling office index and anchored revaluations stack (LGD 33.4 against 23.2 under one haircut); S3 acts on the lots with the most LedgerLink connections (Port Botany, Docklands, Moreton Bay), where the feed effect of -0.49 drawdown share disappears at completion.

Sharp: (1) Attractive wrong routes: a lot-history PD reads 2.1% to 2.4% everywhere; realised LGDs on property type sit at 3.5% to 10%; the randomized pilot gives a clean 0.042 effect. (2) Identifying commitment: borrower-level signed exposure net of surviving cover; the two-valuation regression on disposals; the outage as the natural experiment that cut every reader. (3) Second record at another grain: flows behind the panel, valuation trails behind the sales, delivery log by consuming system behind the defaults. (4) Corrections differ by lot and sign (S1 lowers importers' PD, raises exporters'). (5) Each step owns six figures; no figure moves with another step's stump.

Earns: Golden 100; one hard step lost alone 60; any two lost 35; one stump fixed alone on the reflex route 35; reflex route 10; rigorous standard route 10; calibrated, cutoff, generous and hedge run routes 10.

## Build brief

World: Coralhaven Business Finance Corporation, a Commonwealth-owned SME lender, bids on six lots of Nordbrandt Bank Australia Limited's secured revolving SME book (Lot 1 Pilbara and Goldfields Trade Services WA, Lot 2 Port Botany Import Distributors NSW, Lot 3 Southbank and Docklands Professional Firms VIC, Lot 4 Darling Downs Agribusiness Processors QLD, Lot 5 Adelaide and Hunter Manufacturers SA, Lot 6 Moreton Bay Retail Wholesalers QLD). Cut-off 31 March 2027, term sheet 16 April 2027, board 11 May 2027, completion 1 July 2027. Personas only inside documents: Steven Brooks, Rachel Miller, Angela Jensen, Jade Hayes, William Bradshaw.

Frozen: `generator/sim.py` seed 20270331 and its parameters, `generator/estimators.py` (golden, rival routes, variants, held-out checks), `core.C_LOT` (Lot 1 2.17, Lot 2 1.15, Lot 3 3.45, Lot 4 2.75, Lot 5 2.85, Lot 6 2.55 AUD M). The pack is cut from the same simulated records; `figures.py` asserts pack figures equal `core.py` figures (relative drift 1e-15). FY2027 entrants are booked by the extract and no record is dated after 31 March 2027.

Files: 18 under `target/`: term sheet PDF (bid rule, definitions of PD, hedging after completion, LGD sale timing and costs, EAD, LedgerLink lapse, record rules, Schedules A and B), pilot readout DOCX (2025), data room Q and A thread TXT, and 15 CSVs (panel, settlement statistics, forward register, valuations, realisations, CRE index, CRE projection, macro series, consent register, feed delivery log, pilot arm list, defaulted facilities, cut-off tape, deposit balances distractor, complaints register distractor). Two large messy CSVs: settlement statistics (32 MB) and the panel (17 MB), with valuations (14.6 MB) a third.

Never filed: no file names a borrower's net FX position, the surviving cover, the anchoring weight, the ageing rate, the feed effect, the outage as an experiment, a model, a held-out rule or any lot ranking. The term sheet pins WHAT each figure is, never HOW to estimate it.

Goldens: `golden/Coralhaven_Nordbrandt_SME_Bid_FY2028.xlsx` (Bid Call, PD FY2028, LGD FY2028, EAD FY2028, Held-out Checks, Specification Range, Record Reconciliation, Notes), values from `generator/figures.json`, normalized as Excel saves it; `submission.md` from `generator/writeup.py`.

Free: identifiers, row order, mess rates, document prose, workbook styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: FY2028 probability of default by lot | hard | S1 | PD (%): Lot 1 3.70, Lot 2 1.58, Lot 3 1.73, Lot 4 3.39, Lot 5 2.72, Lot 6 1.74 | 25.0 |
| Independent step 2: FY2028 loss given default by lot | hard | S2 | LGD (%): Lot 1 10.8, Lot 2 9.5, Lot 3 33.4, Lot 4 10.2, Lot 5 13.6, Lot 6 19.2 | 25.0 |
| Independent step 3: FY2028 exposure at default by lot | hard | S3 | EAD (AUD M): Lot 1 656.5, Lot 2 681.2, Lot 3 675.1, Lot 4 633.1, Lot 5 642.5, Lot 6 693.5 | 25.0 |

Pair test: Step 1 reads only the panel, settlement statistics, forward register, macro series and tape; Step 2 only valuations, realisations, the CRE index and projection and the tape; Step 3 only defaulted facilities, consents, the feed log, the pilot arm list and the tape. In `core.py` no figure moves with another step's stump (0 cross-step movements). Single drops give three different wrong calls: drop S1 bids Lot 1, Lot 4, Lot 5; drop S2 bids all six; drop S3 bids Lots 2 to 6.

Combine: ECL = PD x LGD x EAD per lot (Lot 1 2.625, Lot 2 1.020, Lot 3 3.897, Lot 4 2.201, Lot 5 2.384, Lot 6 2.318 AUD M) against Schedule A; bid Lots 2, 4, 5, 6, decline Lots 1 and 3. ECL is never graded; only the call (15 points).

Points shape: Recommendation 15 (call only); Step 1 25, Step 2 25, Step 3 25 (six lot figures each); instruction following 10; largest single item under 20.

## Alternative paths

Valid routes: PD with a later window, probit or complementary log-log link, FY2026 or FY2027 settlement shares, no cash rate term or no lot effects (14 variants, PD Lot 1 3.57 to 3.98); LGD with the ratio or log form, trimmed, post-2014 or anchored-only disposals, and sale at the window's middle month (16 variants, LGD Lot 3 33.2 to 34.1); EAD with five or seven month windows, other default samples, lot effects, no division effects, interior records, a Huber refit, the outage difference read directly or pilot-window defaults dropped (12 variants, EAD Lot 3 664.5 to 691.6). All 2,688 combinations file the golden call.

Wrong approaches: (1) Reflex route: lot default history without an FX exposure term, realised LGD by property type, each lot's own drawdown history: bids all six. (2) Rigorous standard route: division-level TWI sensitivity, one indexed haircut on the latest valuation, the 2024 pilot as the feed effect: bids all six; the held-out checks reject each (1.22 vs 0.39 pp; 0.0258 vs 0.0013; 0.468 vs 0.025).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | FY2028 PD by lot (%): 3.70, 1.58, 1.73, 3.39, 2.72, 1.74 | modeling | Term sheet 3.1 and 3.2, Schedule B | specification family, 3% floor | method shortcut: lot or division default history with the TWI term but no borrower signed exposure net of surviving cover | independent: panel, settlement statistics, forward register, macro series, tape | Step 1 result |
| R2 | FY2028 LGD by lot (%): 10.8, 9.5, 33.4, 10.2, 13.6, 19.2 | measurement | Term sheet 3.3, Schedule B projection | specification family, 3% floor | self-confirming check: one haircut fitted to disposals checks well on the same disposals, so the anchored latest valuation is taken at face value | independent: valuations, realisations, CRE index and projection, tape | Step 2 result |
| R3 | FY2028 EAD by lot (AUD M): 656.5, 681.2, 675.1, 633.1, 642.5, 693.5 | causal-inference | Term sheet 3.4 and 3.5 | specification family, 3% floor | method shortcut: lot drawdown history, or the randomized pilot read as the feed's effect | independent: defaulted facilities, consents, feed log, pilot arms, tape | Step 3 result |
| R4 | Held-out checks: 0.39 pp, 0.0013, 0.025 (composite 0.653) | validation | records inside the cut-off | composite 2x golden | self-confirming check: runs a hold-out unprompted but scores each figure against a check that shares its flaw (the pilot arms for the feed, disposals against the anchored valuation, a split of the lot's own default history), so the wrong figures pass; the move beyond is a hold-out on the period that carries the FY2028 condition (unhedged years, fresh sales, the outage months) | independent: historical records only | Step-by-Step |
| R5 | Bid Lots 2, 4, 5, 6; decline Lots 1 and 3 | synthesis | Term sheet 2.1 and 2.2, Schedule A | exact set | unfinished chain: multiplies three history-based figures and bids every lot | R1, R2, R3 | Final Recommendation |

Carry-forward: R1 to R3 are each one step's own figures; R4 is shown in the Step-by-Step; R5 is the call.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 FY2028 probability of default by lot | Missed | Missed | Right |
| R2 FY2028 loss given default by lot | Missed | Missed | Right |
| R3 FY2028 exposure at default by lot | Missed | Missed | Right |
| R4 held-out checks on the three estimates | Missed | Right | Right |
| R5 lots to bid for | Partly | Partly | Right |
| Roughly | 0.5 of 5 | 1.5 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (written by generator/figures.py from the cut pack)
Largest single hint: "The 2024 pilot touched one reader of the feed; the Tallyo outage touched all of them, and connected firms draw harder regardless" rescues 1 of 5 results (R3); the call still misses Lot 1, and PD and LGD stay wrong.
Pair estimate: 17.5 (measured careful-but-hurried pass, 1.5 of 5 results; a run losing two hard steps and the call lands at 35 on the v6 rubric, the reflex and rigorous standard routes at 10)

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | FY2028 | calendar 2028 vs 1 July 2027 to 30 June 2028 | financial year | term sheet 1.3 |
| SF2 | Lot PD and LGD aggregation | simple mean vs facility-limit-weighted mean | limit-weighted | term sheet 3.1 and 3.3 |
| SF3 | Default definition | arrears vs panel default flag | panel default flag | term sheet 3.1 |
| SF4 | Hedging over FY2028 | FY2026 cover carried vs register contracts run to maturity, nothing new | register run-off | term sheet 3.2 |
| SF5 | Sale timing | at default vs twelve months after default, defaults even over FY2028 | twelve months after, July 2028 to June 2029 | term sheet 3.3 |
| SF6 | Realisation costs | none vs 3.5% plus AUD 15,000 | 3.5% plus AUD 15,000 | term sheet 3.3 |
| SF7 | LGD base | drawn balance vs facility limit, nil floor | shortfall on limit, nil floor | term sheet 3.3 |
| SF8 | EAD | limit vs drawn plus further drawdown capped at limit | drawn plus drawdown, capped | term sheet 3.4 |
| SF9 | LedgerLink after completion | feed continues vs no data to any Coralhaven system | none | term sheet 3.5 |
| SF10 | FY2027 settlement year | full year vs nine months to the cut-off | nine months | term sheet 4.2, Q and A thread |
| SF11 | Tape revenue | FY2027 vs FY2026 review or onboarding figure | FY2026 review or onboarding | term sheet 4.2 |
| SF12 | Records | all rows vs statuses in 4.1, repeated ids once | 4.1 statuses, ids once | term sheet 4.1 |
| SF13 | Bid rule | ECL at or below vs strictly below contribution; one lot vs any number | strictly below, any number | term sheet 2.1 |
| SF14 | PD specification (link, window, exposure year) | logit, probit, cloglog; 2014 or 2016 start; FY2026, FY2027 or mean shares | same call | variant battery (14 variants) |
| SF15 | LGD specification | ratio or log form; sample; sale month spread or mid | same call | variant battery (16 variants) |
| SF16 | EAD specification | window 5 to 7 months; samples; effects; robust fit | same call | variant battery (12 variants) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Schedule A contribution | Lot 1 2.17, Lot 2 1.15, Lot 3 3.45, Lot 4 2.75, Lot 5 2.85, Lot 6 2.55 AUD M | Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf, Schedule A |
| FY2028 macro | GDP 2.3%, cash rate change -0.25 pp, TWI 67.9 (FY2027 61.5) | term sheet Schedule B and macro_financial_year_series.csv |
| Realisation costs | 3.5% of price plus AUD 15,000 | Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf, 3.3 |
| Sale lag | twelve months after default; defaults even over FY2028 | Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf, 3.3 |
| CRE path to June 2029 | projection file | cre_index_projection_2027q2_2029q2.csv |
| Forward cover in FY2028 | register maturities after 30 June 2027; nothing new | term sheet 3.2, forward_contract_register_20270331.csv |
| Feed after completion | nil to every system | Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf, 3.5 |
| FX interaction coefficient | 31.39 | logit family on credit_review_panel_fy2014_fy2026.csv and trade_settlement_statistics_fy2014_fy2027.csv; measured spread across the 14 PD variants |
| Fresh-view weight, sale ratio, ageing | 0.407, 0.845, 0.024 a year | anchoring family on workout_realisations.csv and collateral_valuation_history.csv; measured spread across the 16 LGD variants |
| Feed effect, connection uplift | -0.494, +0.143 drawdown share | event-study family on defaulted_revolving_facilities.csv and ledgerlink_feed_delivery_log_monthly.csv; measured spread across the 12 EAD variants |

Variant battery: 42 variants (PD 14, LGD 16, EAD 12), 2,688 combinations, 0 flip a lot, so every variant files the same call; six forcing perturbations (FX sensitivity, unanchoring correction, feed effect, each plus and minus 10%) keep the call; seed sweep (core.py requires a strict majority): 3 of 5 neighbouring worlds hold level 5, the same call and no Cartesian flip with lines rescaled to each world's truth (seed 20270368 fails only S3 two-sided; seed 20270382 has a PD level error from macro extrapolation).

## Tried and rejected

- Architecture v2 (2026-12-08): Spent on platform runs (`runs/arch2_run1.md`, `runs/arch2_run2.md`, Holistic Audit v6 mean 0.68); both runs solved parcel-deed waterfall NLS, employer super-priority NLS, and court stock-flow queues (R107-R109).
- Architecture v3 (2026-12-09): Spent on reship platform run (`runs/arch3_reship_run1.md`, score 0.60); Run 1 cracked shared-center GL turnover via OLS and dormant reactivation via 120-state Markov chain, missing only stale guarantee survival and recommendation.
- Architecture v4 (2026-12-10): Spent on Waitemata Mutual Bank NZ SME world (`runs/arch4_run1.md`, score 0.60); Run 1 cracked adverse-selection spread mixture MLE (R126) and logistic-ramp spillover NLS (R127), missing only Crown buyout route pre-emption (L121).
- Architecture v5 (2026-12-11): Passed Stumped (reward 36), Determinism, and Solution on platform, but returned on Duplicate because it reused the `ag_task10`/`ag_task5` regional-books-under-cap house-template frame and rested Steps 1 and 2 on closed strategies (OS-21 immortal time, OS-03 survivorship). Rebuilt from scratch as Architecture v6 with 0/6 house-template tells and three open lessons.
- Architecture v6 (2026-12-12): Passed platform Holistic Audit v6 (OPEN: no usable solver run; Step 1 `capacity_held_for_planned_use` defeated Response 1 as L134 and Step 3 `support_effect` defeated Response 1 as L135), but Step 2 `lot_size_cycle_stock` was cracked as R157 and flagged near OS-49. Hardened to Architecture v7.
- Architecture v7 (2026-12-12): Triaged `REDESIGN` after platform Response 1 (`runs/arch7_run1.md`, 43.33 raw / 60.00 fair counterfactual, `runs/arch7_triage.md`, `runs/arch7_holistic_check_v6.md`): Step 3 `support_effect` (L135) held 2-for-2 undefeated (Response 1 stitched independent historical small pools, erasing 96% of `CORE_DISC` systematic variance and flipping the call to `Pass`), but Response 1 cracked Step 2 `local_standards_linked_by_shared_raters` to 6 decimals unprompted via variable-projection nonlinear least squares (R167) and cracked Step 1 `capacity_held_for_planned_use` via a two-component Normal+Uniform binding-regime mixture MLE (R168, recovering the true DGP within `0.12%-0.27%` and exposing upward `+1.95*sigma` bias in golden QR97 bands). Re-rooted to Architecture 8 preserving ONLY 2-for-2 undefeated Step 3 (`support_effect`, L135), replacing both cracked v7 steps with two zero-overlap open lessons (`unmetered_component` and `leader_follower_spillover`), expanding to 6 competing buyout portfolios plus Pass, aligning every golden estimator strictly to the true DGP mean, and removing all `"rather than X"` pointers from the Term Sheet.
- Architecture v8 (2026-12-12): Triaged `REDESIGN` after platform Response 1 (`runs/arch8_run1.md`, `runs/arch8_triage.md`): Response 1 made the call (Approve `CORE_DISC`, CAD 10.161M) and all three steps: unmetered lockbox dilution by face-denominated residual OLS (R176), the lagged anchor screen across 18 anchors x 6 lags (R177), and Gamma-Gamma pool frailty priced at the contractual block (R178, defeating L135). Term sheet section 6.1 handed the selection rule and every true model sat inside the solver's natural candidate set. The Laurentian Canada factoring world (architectures 6 to 8) is spent; re-rooted to architecture 9 in a new world with a new decision form.
