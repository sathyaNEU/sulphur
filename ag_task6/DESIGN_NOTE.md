# ag_task6: Straits Industrial Park Authority 2027 District Chilled-Water & Pressure Management Causal Evaluation

## Draw

Subdomain: Panel Data Estimation & Causal Evaluation
Analysis type: Experiment & Causal Evaluation
Answer shape: Scenarios with the point where the call flips (Shape 11)
Weight: Modeling: estimating true causal 2027 annual net utility savings (literal SGD millions/yr under published Singapore industrial tariffs) across seven Straits Industrial Park estates by unwinding six interlinked production utility, chiller-plant, grant-lottery, bypass-valve, staggered electric-subbill, and tariff feeds without any artificial policy constants; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure, ag_task4 allocation, ag_task5 investigation).
Data-native sentence: Voluntary valve retrofits under the randomized grant waves suffer two-sided noncompliance and positive self-selection, full loop pressure cracks central bypass valves and degrades chiller COP off tenant meters, and staggered 14-day backup-electric billing cycles obscure coincident peak kW reductions unless aligned across meters.
People: Wei-Jie Lim, Kavitha Nair, Marcus Chew, Farah Abdullah, Desmond Goh, Rachel Yeo

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Two-sided noncompliance & endogenous selection in grant-lottery valve adoption (`instrument_noncompliance`) | L22, N03, N13: as-treated DiD OLS on actual installation `D` or raw unscaled ITT on lottery wave `Z` (or pooled compliance scaling) identifies causal full-rollout chilled-water savings | `grant_lottery_enrolment_log_2026.csv` estate-varying compliance (`0.34` on `JURONG-W` vs `0.64-0.84` elsewhere) joined to `estate_chilled_water_meters_2025_2026.csv` pre-post tenant trajectories & split-half ITT validation | none | kept |
| S2 Nonlinear bypass-valve cracking & central chiller COP energy loss (`device_setting_replay`) | L46, N18, N03: tenant meter savings translate 1-for-1 to utility savings without central plant bypass losses, or a flat system distribution loss factor prices all estates equally | `loop_bypass_valve_inspections_2026.txt` nonlinear cracking threshold (`~2.15 bar`) joined to `chiller_plant_daily_dispatch_2026.csv` daily kWh/RT-hr degradation on high-pressure days (`dp >= 2.8 bar`) | none | kept |
| S3 Asynchronous staggered 14-day backup-DX subbills & thermal-electric peak coincidence (`asynchronous_measurement_covariance`) | L09, N32, L44: flat system kW/RT load factor or unaligned biweekly billing regressions measure true coincident feeder peak demand-charge savings | `tenant_electric_subbills_2026.csv` 11-day staggered 14-day cycles date-aligned to `chiller_plant_daily_dispatch_2026.csv` daily feeder peak kW & daily curtailment pulses | none | kept |
| S4 Monsoon humidity pipe-insulation condensation loss | N01: wet-season condensation degrades chilled-water lines uniformly | `chiller_plant_daily_dispatch_2026.csv` | 9, 13, 15 (no open estate) | dropped |

## Deep reasoning

Task type: panel-data-estimation (Experiment & Causal Evaluation)
Domain test: Every decisive quantity is applied econometrics and industrial district-cooling utility economics measured in literal `SGD` millions/yr under Singapore's published 2027 industrial tariff schedule (`SGD 0.245/RT-hr`, `SGD 0.215/kWh`, `SGD 28.50/kW-month`): estate-specific 2SLS Wald IV under two-sided enrollment noncompliance and endogenous growth selection, physical pressure-threshold bypass recirculation and central chiller plant COP conservation replay, and exact date-aligned cross-meter coincident-peak kW demand-charge valuation across asynchronous billing windows.
Swap: Replacing Singapore industrial estates, RT-hr chilled-water meters, differential-pressure bypass cracking, chiller plant COP curves, and EMA coincident-peak kW demand charges with consumer software churn or airline seat revenue breaks every physical and econometric equation in the pack.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: 43,680 weekly tenant chilled-water meters, 2,555 daily central chiller plant & feeder-peak dispatch rows, 840 tenant grant-lottery & installation records, 1,820 loop differential-pressure bypass inspections, 175 staggered biweekly tenant backup-DX electric subbills, and the published 2027 Singapore industrial utility tariff and EMA demand-response schedule) through exact utility bill conservation (`Net = C1 - C2 + C3`), validating each model on native-unit 2026 diagnostics (F1 split-half ITT, F2 high-pressure plant kWh/RT-hr, F3 hot-day feeder peak kW), and issuing Full Expansion / Targeted Pilot / Hold decisions without a single invented scoring constant.
Layer 1: Legacy JTC/SIPA estate codes (`SG-JW1`..`SG-SA7`) in 2025 meter archives requiring crosswalk resolution, mixed Singapore `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings, superseded draft 2027 tariff schedule sheets (`schedule_status = GAZETTED`), and `MWh` vs `kWh` unit drift in one backup-electric export; none decides any estate tier alone.
Not one thing: Even if a run executes exact estate-specific 2SLS IV (S1, worth SGD 3.18M on `JURONG-W`), it still misclassifies `TUAS-STH` (S2) and `TAMP-WAF` (S3), misses `C2` and `C3`, and scores 32/100 under v4-ECF.
One-fact test: Telling a run that `JURONG-W` had low grant-lottery compliance (S1) rescues only R2 / `C1_jurong_commodity_m` (1 of 8 results) and still leaves 4 analytical steps (differencing 43,680 pre/post tenant rows with wet-bulb control, computing estate-level first-stage compliance, scaling reduced-form ITT to LATE, and valuing full 2027 estate load); every coded one-fact shortcut (`ofs_pooled_iv`, `flat_loss`, `ofs_unaligned_estate`) fails both the rollout call and its own component band.
Not semantics: Every figure is literal `SGD` millions/yr derived by exact utility bill accounting (`commodity savings - central plant electricity penalty + EMA peak demand-charge savings`) using published Singapore utility rates. Zero artificial scoring multipliers exist anywhere in the pack.
Not rule application: The operational board note states only the published 2027 Singapore tariffs and the authority's `SGD 2.50 M` / `SGD 4.50 M` expansion hurdles while prescribing zero IV estimator, bypass curve, or time-alignment algorithm.
Estimand: Literal 2027 annual net utility savings (`SGD M/yr`) for each of the seven Singapore industrial estates defined by exact utility bill conservation (`Net_e = C1_e - C2_e + C3_e` under the gazetted 2027 tariff schedule in `sipa_2027_tariff_and_dr_schedule.xlsx`), classified against `[2.50, 4.50]` SGD M/yr.
No decoy: No filed document recommends a wrong estate, endorses a shortcut estimator, or plants an error; every meter table, plant log, valve inspection, and tariff table reflects one physically consistent Singapore district-cooling network.
No replay: No 2027 estate net saving copies a 2026 historical summary; every 2027 figure projects full-estate causal valve adoption, full-penetration (`pen=1.0`) loop differential-pressure bypass losses, and registered 2027 EMA peak-curtailment demand-charge reductions.
Pinned: Across 20 blind cross-specification variants spanning S1 (2SLS DiD with/without wet-bulb, 2%/4% trims, level IV, raw levels ratio IV), S2 (power-law linear/Huber/soft_l1, quadratic linear/Huber, fixed-crack power), S3 (daily OLS/Huber/soft_l1/trim3, weekly aligned, biweekly aligned), and joint combinations, every variant files the identical 7-estate rollout call inside tight bands while every rival fails native-unit 2026 falsification F1-F3 by 6.91x to 14.8x.
Run forecast: Runs are expected to lose R2 via method shortcut (as-treated OLS biased by positive self-selection or raw ITT / pooled-compliance IV dropping `JURONG-W` below SGD 4.50M), R3 via dismissed own evidence / method shortcut (ignoring central bypass COP losses or applying a flat distribution loss factor that drops clean `TUAS-STH` below SGD 4.50M), R4 via method shortcut (flat kW/RT factor or unaligned staggered billing regression dropping `TAMP-WAF` below SGD 4.50M), and R5-R8 via unfinished chain into all 7 estates and portfolio totals.
Strategy label: WORKS IN FORM (six-table panel-econometrics & industrial utility physics evaluation validated on split-half ITT, high-pressure plant kWh/RT-hr, and hot-day feeder peak kW)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`who`, `what`, `when`) opening three distinct industrial estates (`JURONG-W`, `TUAS-STH`, `TAMP-WAF`), with 7 distinct wrong rollout calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to recover estate-heterogeneous causal treatment effects under two-sided lottery noncompliance, replay nonlinear physical valve-threshold plant penalties omitted from customer meters, and resolve asynchronous billing cycles when valuing coincident peak demand charges; all three skeleton lessons (`instrument_noncompliance`, `device_setting_replay`, `asynchronous_measurement_covariance`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2026 SIPA six-table utility mesh: 43,680 weekly tenant chilled-water meters (`D1`), 2,555 daily chiller-plant & feeder-peak rows (`D2`), 840 grant-lottery enrollment records (`D3`), 1,820 bypass-valve inspections (`D4`), 175 staggered biweekly backup-DX subbills (`D5`), and gazetted 2027 tariff/DR schedule (`D6`) | assembly-reconciliation | Gazetted 2027 tariff workbook & estate crosswalk | exact control totals | method shortcut: leaves legacy `SG-` codes, mixed dates, `MWh` subbills, or draft tariff tabs unfiltered | - | Step-by-Step |
| R2 | Jurong West (`JURONG-W`) Causal 2027 Chilled-Water Commodity Savings (`C1 = SGD 4.46M`) via estate-specific 2SLS Wald IV under two-sided lottery noncompliance | causal-reasoning | Gazetted SGD 0.245/RT-hr tariff + 20-variant battery | 3.97 to 5.09 SGD M | method shortcut (L22, N03, N13): as-treated DiD OLS or unscaled ITT / pooled compliance IV, dropping JURONG-W below SGD 4.50M | R1 | Component 1 |
| R3 | High-Pressure Legacy (`WOODL-IND` + `CHANG-BIZ`) vs Modern Low-Pressure (`TUAS-STH`) Bypass Plant Energy Penalty Spread (`C2 = SGD 5.46M`) via nonlinear valve-cracking & chiller COP replay | modeling | Gazetted SGD 0.215/kWh tariff + 20-variant battery | 5.41 to 5.53 SGD M | dismissed own evidence (L46, N18, N03): zero bypass penalty (falsely expanding WOODL/CHANG) or flat system loss (dropping TUAS-STH below SGD 4.50M) | R1 | Component 2 |
| R4 | Tampines Wafer (`TAMP-WAF`) Coincident-Peak Electricity Demand Savings (`C3 = SGD 2.98M`) via exact date-aligned cross-meter peak covariance net of backup-DX substitution | modeling | Gazetted SGD 28.50/kW-mo tariff + 20-variant battery | 2.96 to 3.01 SGD M | method shortcut (L09, N32, L44): flat kW/RT load factor or unaligned staggered billing regression, dropping TAMP-WAF below SGD 4.50M | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 split-half ITT RMSE 2.340 pp, F2 high-pressure `dp >= 2.8 bar` plant kWh/RT-hr x 100 RMSE 1.112, F3 hot-day feeder peak RMSE 13.94 kW; composite 1.00x vs rivals 6.91x-14.8x) | validation | Split-half lottery ITT, high-pressure plant days, hot-day feeder peaks | 0.0 to 1.8x composite | self-confirming check (L28): evaluates pooled average plant efficiency or unaligned biweekly correlations | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Estate True 2027 Annual Net Utility Savings (`TAMP-WAF 6.02`, `TUAS-STH 5.17`, `JURONG-W 4.95`, `PUNG-DIG 4.23`, `CHANG-BIZ 3.98`, `WOODL-IND 3.77`, `SELET-AERO 1.90` SGD M/yr) | synthesis | Exact utility bill identity `C1 - C2 + C3` + 20-variant battery | per-estate bands in Stump core | unfinished chain (L11, L32, L63): compounds S1-S3 errors into all 7 estates | R2, R3, R4, R5 | Ask 1 |
| R7 | Cohort & Portfolio 2027 Net Utility Savings Totals (Expansion Cohort `SGD 16.15M`, Pilot Cohort `SGD 11.98M`, Full Portfolio `SGD 30.03M`) | synthesis | Gazetted tariffs + 20-variant battery | Exp 14.93-17.28; Pilot 10.38-12.93; Port 27.02-32.19 | unfinished chain (L11, L32, L63): severely understates expansion savings and portfolio total | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Estate Rollout Decisions (Full Expansion >= 4.50M: `TAMP-WAF`, `TUAS-STH`, `JURONG-W`; Targeted Pilot 2.50-4.50M: `PUNG-DIG`, `CHANG-BIZ`, `WOODL-IND`; Hold < 2.50M: `SELET-AERO`) | synthesis | Board rollout hurdles (`2.50M`, `4.50M` SGD/yr) | exact tier set | unfinished chain (L11, L32, L63): rejects JURONG-W, TUAS-STH, and TAMP-WAF | R6, R7 | Recommendation |

Carry-forward: 8 of 9 non-ECF ask figures (89%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_jurong_commodity_m` (SGD 4.46M), S2 owns `C2_highpress_bypass_m` (SGD 5.46M), and S3 owns `C3_tampines_peak_m` (SGD 2.98M).

## Hidden factor record

No hidden factor: every mechanism (randomized grant-lottery waves with two-sided noncompliance, differential-pressure bypass-valve cracking across chiller loops, and staggered 14-day backup-electric billing cycles) spans all seven Singapore industrial estates as standard production utility operations.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table SIPA utility/plant/lottery/tariff conformance | Missed | Right | Right |
| R2 Jurong West 2SLS IV commodity savings (C1, S1) | Missed | Missed | Right |
| R3 High-pressure vs Tuas bypass COP penalty spread (C2, S2) | Missed | Missed | Right |
| R4 Tampines Wafer coincident-peak demand savings (C3, S3) | Missed | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-estate true 2027 annual net utility savings | Missed | Missed | Right |
| R7 Expansion, Pilot, and Portfolio net savings totals | Missed | Missed | Right |
| R8 2027 estate rollout tier decisions | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Grant-lottery wave Z suffers low estate-specific compliance on JURONG-W; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 19.0 (careful but hurried reflex route earns 12/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 39/39/43 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task6/generator/core.py` (Seed 6067, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CHANG-BIZ | 2.5/4.5 | 3.985 | 0.489 | 2.357 | 4.629 | 2.357 | forced |
| JURONG-W | 2.5/4.5 | 4.952 | 0.459 | 0.803 | 3.929 | 0.803 | S1 |
| PUNG-DIG | 2.5/4.5 | 4.229 | 0.206 | 2.565 | 3.664 | 2.565 | forced |
| SELET-AERO | 2.5/4.5 | 1.901 | 0.146 | 0.6451 | 1.672 | 0.6451 | forced |
| TAMP-WAF | 2.5/4.5 | 6.023 | 0.228 | 1.633 | 3.174 | 1.633 | S3 |
| TUAS-STH | 2.5/4.5 | 5.171 | 0.29 | 2.413 | 4.099 | 2.413 | S2 |
| WOODL-IND | 2.5/4.5 | 3.765 | 0.477 | 1.804 | 4.69 | 1.804 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_jurong_commodity_m | components | no | 4.464 | 3.973 to 5.091 | moves | - | - | lost |
| C2_highpress_bypass_m | components | no | 5.46 | 5.408 to 5.528 | - | moves | - | lost |
| C3_tampines_peak_m | components | no | 2.982 | 2.955 to 3.01 | - | - | moves | lost |
| A_JURONG_W | asks | no | 4.952 | 4.457 to 5.602 | flips | flips | - | lost |
| A_TUAS_STH | asks | no | 5.171 | 4.756 to 5.506 | flips | flips | flips | lost |
| A_WOODL_IND | asks | no | 3.765 | 3.119 to 4.132 | flips | flips | moves | lost |
| A_CHANG_BIZ | asks | no | 3.985 | 3.297 to 4.492 | flips | flips | moves | lost |
| A_PUNG_DIG | asks | no | 4.229 | 3.955 to 4.361 | - | moves | moves | lost |
| A_TAMP_WAF | asks | no | 6.023 | 5.714 to 6.195 | moves | moves | flips | lost |
| A_SELET_AERO | asks | no | 1.901 | 1.697 to 2.05 | moves | moves | - | lost |
| A_expansion_cohort_savings_m | asks | no | 16.15 | 14.93 to 17.28 | moves | moves | moves | lost |
| A_pilot_cohort_savings_m | asks | no | 11.98 | 10.38 to 12.93 | moves | moves | moves | lost |
| A_portfolio_net_savings_m | asks | yes | 30.03 | 27.02 to 32.19 | moves | - | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 28 | 39 |
| S2 lost alone | wrong | 33 | 39 |
| S3 lost alone | wrong | 33 | 43 |
| S1 fixed alone | wrong | 26 | 32 |
| S2 fixed alone | wrong | 16 | 23 |
| S3 fixed alone | wrong | 26 | 32 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 22 | 34 |
| hedge run route | wrong | 9 | 12 |

`CORE PASS level 5  ag_task6`

Unobserved part: Three unrecorded 2027 district-cooling outcomes: (1) true causal full-estate chilled-water reductions net of endogenous tenant growth selection under two-sided lottery noncompliance, (2) full-penetration (`pen=1.0`) central chiller plant bypass recirculation kWh penalties unseen on tenant meters, and (3) true simultaneous coincident feeder peak kW reductions hidden behind staggered 14-day tenant electric subbills.
Instruments: `estate_chilled_water_meters_2025_2026.csv` and `grant_lottery_enrolment_log_2026.csv` track lottery arm `Z` vs retrofit `D` (`direct` OLS files `JURONG-W 3.93`, `itt_unscaled` files `0.80`); `loop_bypass_valve_inspections_2026.txt` and `chiller_plant_daily_dispatch_2026.csv` record loop pressure and plant kWh/RT-hr (`direct` zero-bypass files `WOODL-IND 4.69`, `CHANG-BIZ 4.63`; `flat_loss` drops `TUAS-STH` below `4.50`); `tenant_electric_subbills_2026.csv` runs on 11-day staggered 14-day cycles (`unaligned_pooled` files `TAMP-WAF 1.63`).
Referee: None (no shipped file observes 2027 full-rollout utility bills); forcing rests on three native-unit 2026 falsification checks (`observes_target: False`): F1 split-half reduced-form ITT RMSE (2.340 pp vs 3.25-20.39 pp), F2 high-pressure (`dp >= 2.8 bar`) plant specific power RMSE (1.112 vs 14.10-26.84 kWh/RT-hr x 100), and F3 hot-day feeder peak RMSE (13.94 vs 70.88-159.03 kW); composite golden 1.00x vs rigorous 6.91x, direct 7.40x, cutoff 10.2x, over_all 14.8x.
Strongest standard route: Unscaled ITT on grant wave `Z` + flat system-wide average plant loss + pooled unaligned biweekly billing regression files `JURONG-W 0.80`, `TUAS-STH 2.41`, `TAMP-WAF 1.63`, `WOODL-IND 1.80`, `CHANG-BIZ 2.36` (misclassifying 5 of 7 estates and failing F1-F3 by 6.91x).
Said out loud: (S1) Grant lottery `Z` has estate-varying two-sided noncompliance and endogenous selection into `D`, leaving 4 steps (difference tenant pre/post log RT-hr controlling for D2 wet-bulb, compute estate first-stage compliance from D3, estimate estate Wald/2SLS LATE, value full 2027 estate load at SGD 0.245/RT-hr); (S2) Full valve penetration pushes legacy loops past bypass cracking pressure and degrades central chiller COP, leaving 4 steps (fit nonlinear pressure-bypass curve on D4, regress D2 plant kWh/RT-hr on wet-bulb and bypass fraction, project estate `dp(pen=1.0)` from D2, value full-rollout plant penalty at SGD 0.215/kWh); (S3) Staggered 14-day tenant backup-DX subbills are asynchronous with Mon-Sun chilled-water weeks and daily feeder peak kW, leaving 4 steps (reconstruct exact date-aligned daily/biweekly windows across D1/D2/D5, quantify backup-DX electric offset on D5, estimate net feeder coincident peak kW/RT slope controlling for wet-bulb, value registered 2027 EMA curtailment capacity at SGD 28.50/kW-mo x 12).
Worth: S1 worth SGD 3.18M on `JURONG-W` (6.9x family spread 0.459; band 4.46-5.60); S2 worth SGD 1.11M on `TUAS-STH` (3.8x family spread 0.290; band 4.76-5.51); S3 worth SGD 2.49M on `TAMP-WAF` (10.9x family spread 0.228; band 5.71-6.20).
Regimes: S1 opens `JURONG-W` upward (`>= 4.50M`), S2 opens `TUAS-STH` upward (`>= 4.50M`) while holding `WOODL-IND` and `CHANG-BIZ` below `4.50M`, S3 opens `TAMP-WAF` upward (`>= 4.50M`); over-corrections push pilot/hold estates above `4.50M` (S1/S3) or drop `TUAS-STH`/`JURONG-W` below `4.50M` (S2).
Sharp: S1 ITT & OLS fail split-half reduced-form ITT validation (F1 5.13 vs 2.34 pp), owns `C1_jurong_commodity_m`; S2 zero/flat loss fails high-pressure plant specific power (F2 14.10 vs 1.11), owns `C2_highpress_bypass_m`; S3 unaligned biweekly correlation fails hot-day feeder peak kW (F3 81.64 vs 13.94 kW), owns `C3_tampines_peak_m`.
Earns: Single stump lost alone earns 28/33/33 house and 39/39/43 v4-ECF (all <= 50); two stumps lost earns 26/16/26 house and 32/23/32 v4-ECF (all <= 35); reflex, rigorous, cutoff, and hedge earn 9 house and 12 v4-ECF, generous earns 22 house and 34 v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 utility logs, resolves legacy `SG-` codes and `MWh` subbills, then uses unscaled ITT on lottery arm `Z` (S1), subtracts a flat system-wide distribution loss factor (S2), and runs a pooled unaligned biweekly peak regression (S3); files `JURONG-W 0.80`, `TUAS-STH 2.41`, `TAMP-WAF 1.63`, `WOODL-IND 1.80`, `CHANG-BIZ 2.36` -- misses 5 of 7 estates and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Estate-specific two-sided noncompliance 2SLS Wald IV | stump | As-treated DiD OLS or unscaled ITT / pooled IV | L22, N03, N13 | JURONG-W drops 4.95 -> 1.77 (Expansion -> Hold); 39/100 v4-ECF | JURONG-W right, TUAS-STH & TAMP-WAF wrong; rescues C1 only (32/100 v4-ECF) | no |
| S2 Nonlinear bypass-valve pressure & chiller COP conservation replay | stump | Zero bypass penalty or flat system distribution loss | L46, N18, N03 | TUAS-STH drops 5.17 -> 4.06 (Expansion -> Pilot); 39/100 v4-ECF | TUAS-STH right, JURONG-W & TAMP-WAF wrong; rescues C2 only (23/100 v4-ECF) | no |
| S3 Asynchronous cross-meter coincident-peak covariance reconstruction | stump | Flat kW/RT factor or unaligned staggered billing OLS | L09, N32, L44 | TAMP-WAF drops 6.02 -> 3.53 (Expansion -> Pilot); 43/100 v4-ECF | TAMP-WAF right, JURONG-W & TUAS-STH wrong; rescues C3 only (32/100 v4-ECF) | no |
| R1 Six-table SIPA utility/plant/lottery/tariff Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct industrial estates with 7 distinct wrong rollout calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CHANG-BIZ | +1.49 above 2.5 / -0.52 below 4.5 | 0.489 | 2.36 (wrong: Hold) | 4.63 (wrong: Expansion) | forced |
| JURONG-W | +0.45 above 4.5 Expansion | 0.459 | 0.80 (wrong: Hold) | 3.93 (wrong: Pilot) | S1 |
| PUNG-DIG | +1.73 above 2.5 / -0.27 below 4.5 | 0.206 | 2.57 (right tier, wrong value) | 3.66 (right tier, wrong value) | forced |
| SELET-AERO | -0.60 below 2.5 Hold | 0.146 | 0.65 (right tier, wrong value) | 1.67 (right tier, wrong value) | forced |
| TAMP-WAF | +1.52 above 4.5 Expansion | 0.228 | 1.63 (wrong: Hold) | 3.17 (wrong: Pilot) | S3 |
| TUAS-STH | +0.67 above 4.5 Expansion | 0.290 | 2.41 (wrong: Hold) | 4.10 (wrong: Pilot) | S2 |
| WOODL-IND | +1.27 above 2.5 / -0.74 below 4.5 | 0.477 | 1.80 (wrong: Hold) | 4.69 (wrong: Expansion) | forced |

Direct route: Runs as-treated DiD OLS on `D`, ignores central bypass COP losses (`C2=0`), and applies a flat `0.24 kW/RT` peak load factor; misclassifies 5 of 7 estates (including falsely expanding `WOODL-IND` and `CHANG-BIZ` while rejecting `JURONG-W`, `TUAS-STH`, `TAMP-WAF`).

## Data provenance

Source: Generated synthetically from a deterministic Singapore industrial district-cooling utility simulator (`ag_task6/generator/core.py` and `pack.py`, Seed 6067).
Behaves like the real thing: Simulates seven Singapore industrial estates across randomized grant-lottery valve retrofits with two-sided noncompliance, central district chiller plant dispatch with wet-bulb and differential-pressure bypass COP physics, and asynchronous staggered biweekly backup-DX electric subbilling under Singapore's industrial utility tariff structure.
Genuine patterns: (1) Positive endogenous selection into voluntary valve retrofits by expanding tenants alongside estate-heterogeneous lottery compliance; (2) Sharp physical valve-cracking pressure threshold (`~2.15 bar`) producing convex bypass recirculation and chiller COP degradation on legacy narrow-bore loops (`WOODL-IND`, `CHANG-BIZ`) vs zero penalty on wide-bore `TUAS-STH`; (3) High thermal-electric coincident peak savings on 24/7 wafer fabs (`TAMP-WAF`) vs heavy backup-DX offset elsewhere, masked by 11-day billing-cycle offsets.
Problems by process: Legacy estate codes (`SG-JW1`..`SG-SA7`) in 2025 meter archives; mixed `DD/MM/YYYY` and `YYYY-MM-DD` date formats; superseded draft 2027 tariff sheets (`schedule_status = GAZETTED`); `MWh` vs `kWh` unit drift in one backup-electric subbill batch.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 4 formats (CSV, TXT, XLSX, PDF) across 7 estates, 43,680 weekly chilled-water meter rows, 2,555 daily chiller-plant and feeder-peak rows, 1,820 loop bypass inspections, 840 grant-lottery tenant records, 175 staggered electric subbills, and gazetted 2027 tariffs.

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> validation -> synthesis
Question form: whether (asks which Singapore industrial estates clear SGD 4.50M for Full Expansion, sit in 2.50M-4.50M for Targeted Pilot, or stay under 2.50M on Hold)
Nearest build: `guard.py check` returns 0 BLOCK with nearest driver cosine 0.04 (`ag_task5`, `ag_task4`); differs completely from `task21` (Singapore district cooling econometrics, two-sided IV noncompliance + bypass-valve COP replay + asynchronous 11-day staggered billing covariance, zero artificial pins, PPTX+XLSX deliverables).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: As-treated OLS and unscaled ITT fail split-half reduced-form ITT validation (F1 5.13 vs 2.34 pp); zero/flat plant loss fails high-pressure plant specific power (F2 14.10 vs 1.11); unaligned biweekly correlation fails hot-day feeder peak kW (F3 81.64 vs 13.94 kW).
Assumption made false: Voluntary installation `D` being exogenous or lottery compliance being uniform across estates, tenant chilled-water savings passing to central plant bills with zero or flat bypass loss, and staggered biweekly electric bills aligning with Monday-Sunday chilled-water weeks are waved through by standard utility evaluations; D2/D3/D4/D5 refute all three simultaneously.
Forcing: Board rollout hurdles at `SGD 2.50M` and `SGD 4.50M` per year; every honest variant (20/20) holds the exact 7-estate call while every open estate's stump worth is 3.8x to 10.9x its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns pure `PASS` (0 BLOCK); swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`instrument_noncompliance`, `device_setting_replay`, `asynchronous_measurement_covariance`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_jurong_commodity_m` (SGD 4.46M, 4 steps left once named); (2) S2 owns `C2_highpress_bypass_m` (SGD 5.46M, 4 steps left); (3) S3 owns `C3_tampines_peak_m` (SGD 2.98M, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 39/39/43 v4-ECF; drop any pair earns 32/23/32 v4-ECF; drop all three earns 12 v4-ECF.
Run routes: `generous` pushes all 7 estates > SGD 4.86M (34 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops all three Expansion estates below 4.50M (12 v4-ECF); `cutoff` drops all 7 estates into Hold (12 v4-ECF).
Validation handles: No shipped file observes 2027 full-rollout utility bills; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Calendar-year 2027 full estate rollout evaluates 100% tenant valve adoption, full-penetration loop bypass pressure (`pen=1.0`), and registered 2027 EMA peak demand curtailment capacity.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net utility savings accounting identity | Exact bill conservation `C1 - C2 + C3` vs omitting central plant bypass `C2` or peak demand `C3` | Full bill conservation `C1 - C2 + C3` | Double-entry utility bill accounting |
| SF2 | 2027 Singapore industrial tariffs | `SGD 0.245/RT-hr`, `SGD 0.215/kWh`, `SGD 28.50/kW-mo` | Gazetted 2027 tariff schedule | `sipa_2027_tariff_and_dr_schedule.xlsx` (`GAZETTED`) |
| SF3 | IV estimation specification | 2SLS DiD with/without wet-bulb, 2%/4% trim, level IV, raw levels ratio IV | 2SLS DiD with wet-bulb (all 6 in battery) | `same call` (all inside C1 band) |
| SF4 | Bypass-valve pressure curve | Power law (linear/Huber/soft_l1/fixed-crack) vs quadratic (linear/Huber) | Free-crack power law (all 6 in battery) | `same call` (all inside 5.41-5.53 C2 band) |
| SF5 | Coincident-peak time aggregation | Exact date-aligned daily (OLS/Huber/soft_l1/trim3) vs aligned weekly vs aligned biweekly | Aligned daily OLS (all 6 in battery) | `same call` (all inside 2.96-3.01 C3 band) |
| SF6 | Full-rollout loop pressure projection | Estate linear `dp(pen=1.0)` from D2 vs observed 2026 mean `dp` | Full-rollout `dp(pen=1.0)` | Evaluating full estate expansion (`pen=1.0`) |
| SF7 | Peak curtailment scaling base | Gazetted 2027 EMA registered peak curtailment capacity (`sched_peak_curtail_rt` in D6) | Observable D6 EMA capacity | `sipa_2027_tariff_and_dr_schedule.xlsx` (independent of S1) |
| SF8 | Baseline annual chilled-water volume | Observed pre-program 26-week tenant mean x 52 x 2027 estate tenant count | Pre-program mean x 52 x `n_tenants_2027` | Standard pre-treatment baseline (`same call`) |
| SF9 | Legacy estate codes & MWh units | Resolve `SG-` codes via crosswalk; convert `MWh` subbills to `kWh` (`*1000`) | Harmonized canonical estates & kWh | Crosswalk CSV + unit field in D5 |
| SF10 | Superseded draft 2027 tariff sheet | Retain `schedule_status = GAZETTED` only | Gazetted 2027 schedule | Production status column in D6 |
| SF11 | Date format harmonization | Parse both `DD/MM/YYYY` and `YYYY-MM-DD` uniformly | Normalized ISO dates | Standard parsing |
| SF12 | Rollout tier boundary inequality | Inclusive lower bounds (`>= 4.50M` Expansion, `2.50 to < 4.50M` Pilot) | Inclusive lower bounds | Board note (`same call`: all 20 variants hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Published 2027 Singapore industrial utility tariffs | SGD 0.245/RT-hr, SGD 0.215/kWh, SGD 28.50/kW-month | `sipa_2027_tariff_and_dr_schedule.xlsx` (`GAZETTED`) |
| Estate expansion decision hurdles | SGD 2.50M / SGD 4.50M annual net utility savings | `sipa_cooling_program_board_memo_2027.pdf` |
| Estate 2027 tenant counts & registered EMA peak curtailment capacities | Per-estate gazetted schedules | `sipa_2027_tariff_and_dr_schedule.xlsx` |
| Estate two-sided noncompliance 2SLS LATE & weather elasticity | Estimated blindly from D1 + D2 + D3 | `estate_chilled_water_meters_2025_2026.csv` + `grant_lottery_enrolment_log_2026.csv` |
| Bypass cracking pressure, power exponent, & plant COP slope | Estimated blindly from D4 + D2 | `loop_bypass_valve_inspections_2026.txt` + `chiller_plant_daily_dispatch_2026.csv` |
| Estate coincident-peak kW/RT slopes & backup-DX offsets | Estimated blindly from D1 + D2 + D5 | `chiller_plant_daily_dispatch_2026.csv` + `tenant_electric_subbills_2026.csv` |

Variant battery: 20 variants run across S1 (2SLS DiD, no-wetbulb, 2%/4% trims, level IV, ratio IV), S2 (power linear/Huber/soft_l1, quadratic linear/Huber, fixed-crack), S3 (daily OLS/Huber/soft_l1/trim3, aligned weekly/biweekly), and joint combinations; every variant files the same call inside tight bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Straits Industrial Park estates in `sipa_2027_tariff_and_dr_schedule.xlsx`. |
| 2 | Outcome unit: literal 2027 annual net utility savings in SGD millions per year. |
| 3 | Time window: 2025 H2 - 2026 H2 meter, plant, lottery, valve, and electric records evaluated for 2027 as-of `2027-01-19`. |
| 4 | Utility bill conservation identity: `Net_e = C1_e - C2_e + C3_e` (commodity savings minus bypass plant electricity penalty plus EMA peak demand-charge savings). |
| 5 | Commodity savings `C1`: estate 2SLS Wald IV causal fractional reduction `(1 - exp(-LATE))` applied to pre-program baseline annual RT-hr at `SGD 0.245/RT-hr`. |
| 6 | Bypass plant energy penalty `C2`: full-penetration (`pen=1.0`) bypass recirculation fraction times chiller COP degradation slope times estate annual RT-hr at `SGD 0.215/kWh`. |
| 7 | Coincident-peak savings `C3`: exact date-aligned net feeder peak kW/RT slope times gazetted 2027 EMA registered peak curtailment capacity (`RT/hr`) at `SGD 28.50/kW-month x 12`. |
| 8 | Critical component C1: `C1_jurong_commodity_m` (`SGD 4.46M`), Jurong West causal commodity bill savings. |
| 9 | Critical component C2: `C2_highpress_bypass_m` (`SGD 5.46M`), combined legacy high-pressure (`WOODL-IND` + `CHANG-BIZ`) minus `TUAS-STH` bypass plant electricity penalty. |
| 10 | Critical component C3: `C3_tampines_peak_m` (`SGD 2.98M`), Tampines Wafer coincident-peak demand savings. |
| 11 | Rollout tiers: Full Expansion `>= SGD 4.50M`, Targeted Pilot `SGD 2.50M to < 4.50M`, Hold `< SGD 2.50M`. |
| 12 | Cohort totals: Expansion cohort (`SGD 16.15M`), Pilot cohort (`SGD 11.98M`), and full 7-estate portfolio (`SGD 30.03M`). |
| 13 | Sensitivity envelopes: cross-specification min-max ranges across the 20-variant battery (Cartesian extremes in `figures.json`). |
| 14 | Legacy crosswalk: resolve `SG-JW1`..`SG-SA7` via `estate_code_crosswalk.csv`. |
| 15 | Unit harmonization: convert `MWh` backup-electric subbill batches to `kWh` (`*1000`). |
| 16 | Superseded tariffs: retain `schedule_status = GAZETTED` only in `sipa_2027_tariff_and_dr_schedule.xlsx`. |
| 17 | Date normalization: parse both `DD/MM/YYYY` and `YYYY-MM-DD` uniformly. |
| 18 | Distractor exclusion: port container gate counts, industrial estate bus shuttle logs, and rooftop solar lease memos sit outside district-cooling utility savings. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 20-variant bands and files the exact same call. |
| 21 | Deliverables: `sipa_district_cooling_evaluation_2027.pptx` and `sipa_cooling_causal_model_2027.xlsx`. |
| 22 | Display rounding: 2-decimal SGD M figures in tables and slides (never dictated in `prompt.txt`). |

## Literal reader

A reader following Singapore industrial utility bill accounting literally computes each estate's 2027 annual net utility savings as `C1 - C2 + C3` across the six linked production datasets, classifies all seven estates against `[2.50, 4.50]` SGD M/yr, reports Jurong West commodity savings, the high-pressure vs Tuas bypass energy spread, Tampines Wafer coincident-peak savings, cohort totals, and portfolio net savings, and builds the board deck and Excel model. Because zero artificial pins or statistical prescriptions appear in any filed document, the literal reader must discover and solve S1, S2, and S3 directly from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking which Straits Industrial Park Authority estates clear SGD 4.50M for Full Estate Expansion, which sit in SGD 2.50M-4.50M for Targeted Sub-Loop Pilot, and which stay under SGD 2.50M on Hold in 2027, and (2) the board presentation deck and Excel valuation model reporting each estate's net utility savings, sensitivity range, tier call, Jurong West commodity savings, high-pressure Woodlands and Changi vs Tuas South bypass penalty spread, Tampines Wafer coincident-peak demand savings, and cohort and portfolio totals. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Straits Industrial Park Authority (Singapore, SGD, `Asia/Singapore`), 7 estates (`JURONG-W`, `TUAS-STH`, `WOODL-IND`, `CHANG-BIZ`, `PUNG-DIG`, `TAMP-WAF`, `SELET-AERO`), as-of `2027-01-19`, exact `core.py` Seed 6067 arrays (`TARIFF_RT_HR_SGD=0.245`, `TARIFF_PLANT_KWH_SGD=0.215`, `TARIFF_PEAK_KW_MO_SGD=28.50`, `TIER_LINES=[2.50, 4.50]`).
Frozen: All `core.py` generating parameters, Seed 6067 arrays, blind estimators, 20-variant battery, falsification F1-F3, and `figures.json` targets (`TAMP-WAF 6.02`, `TUAS-STH 5.17`, `JURONG-W 4.95`, `PUNG-DIG 4.23`, `CHANG-BIZ 3.98`, `WOODL-IND 3.77`, `SELET-AERO 1.90`, `C1 4.46`, `C2 5.46`, `C3 2.98`, `Expansion 16.15`, `Pilot 11.98`, `Portfolio 30.03`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, txt, xlsx, pdf}` in `target/`: `sipa_cooling_program_board_memo_2027.pdf`, `district_cooling_network_ops_note.pdf`, `estate_chilled_water_meters_2025_2026.csv` (43,680 rows -> >20k CSV #1), `chiller_plant_daily_dispatch_2026.csv` (2,555 rows -> >80 printed pages), `grant_lottery_enrolment_log_2026.csv` (840 rows), `tenant_electric_subbills_2026.csv` (175 rows), `estate_code_crosswalk.csv`, `loop_bypass_valve_inspections_2026.txt` (1,820 tab/pipe-delimited field records), `sipa_2027_tariff_and_dr_schedule.xlsx`, `estate_curtailment_events_2026.csv` (2,555 daily curtailment rows -> >80 printed pages CSV #2!), plus 3 unlabelled distractors (`tuas_port_gate_volumes_2026.csv`, `industrial_shuttle_bus_logs_2026.xlsx`, `rooftop_solar_lease_notice_2026.pdf`).
Never filed: Never mention 2SLS/LATE compliance values, valve cracking threshold `2.15 bar`, COP slope `0.78`, 11-day stagger offset, or golden estate savings anywhere in `target/` or `prompt.txt`.
Goldens: `sipa_district_cooling_evaluation_2027.pptx` (10-slide executive board deck normalized via `postprocess.normalize_pptx`) and `sipa_cooling_causal_model_2027.xlsx` (7-tab live Excel model with chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Singapore industrial park sub-zone names, Singapore business dates, Layer 1 formatting details, distractor contents, and executive styling.

## Tried and rejected

- Initial `ag_task6` cooling-load scale (`1,500 RT-hr/wk` per tenant) was 5x below Singapore industrial factory loads and left all estates below SGD 2.50M; calibrating to realistic Jurong/Tuas industrial chilled-water demand (`14k-19k RT-hr/wk`) and anchoring S3 on observable gazetted 2027 EMA curtailment capacity (strictly independent of S1's `late_pct`) yielded `CORE PASS level 5` with 89% coupled asks and 0 silent figures.
