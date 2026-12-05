# ag_task6: Straits Industrial Park Authority 2027 District Chilled-Water & Pressure Management Causal Evaluation

## Draw

Subdomain: Panel Data Estimation & Causal Evaluation
Analysis type: Experiment & Causal Evaluation
Answer shape: Scenarios with the point where the call flips (Shape 11)
Weight: Modeling: estimating true causal 2027 annual net utility savings (literal SGD millions/yr under published Singapore industrial tariffs) across seven Straits Industrial Park estates by unwinding six interlinked production utility, chiller-plant, priority-queue, bypass-valve, staggered electric-subbill, and tariff feeds without any artificial policy constants; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure, ag_task4 allocation, ag_task5 investigation).
Data-native sentence: Voluntary valve retrofits under the priority grant queue suffer two-sided noncompliance and positive self-selection, full active balancing dispatch pushes narrow-bore loops past bypass-relief cracking pressure and degrades central chiller COP off tenant meters, and staggered 14-day tenant backup-DX electric subbills offset gross central chiller substation peak reductions unless aligned over the daily 4-hour EMA peak window.
People: Wei-Jie Lim, Kavitha Nair, Marcus Chew, Farah Abdullah, Desmond Goh, Rachel Yeo

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Two-sided noncompliance & endogenous selection in priority-queue valve adoption (`instrument_noncompliance`) | L22, N03, N13: as-treated DiD OLS on actual installation `D` or raw unscaled ITT on priority queue `Z` (or pooled compliance scaling) identifies causal full-rollout chilled-water savings | `grant_lottery_enrolment_log_2026.csv` estate-varying compliance (`0.52` on `JURONG-W` vs `0.62-0.84` elsewhere) joined to `estate_chilled_water_meters_2025_2026.csv` pre-post tenant trajectories & split-half ITT validation | none | kept |
| S2 Nonlinear bypass-valve cracking & central chiller COP energy loss (`device_setting_replay`) | L46, N18, N03: tenant meter savings translate 1-for-1 to utility savings without central plant bypass losses, or a flat pooled distribution loss factor prices all estates equally | `loop_bypass_valve_inspections_2026.txt` nonlinear cracking threshold (`~2.15 bar`) joined to `chiller_plant_daily_dispatch_2026.csv` daily kWh/RT-hr degradation on elevated-pressure days (`dp >= 2.8 bar`) | none | kept |
| S3 Asynchronous staggered 14-day tenant backup-DX electric subbills offsetting central chiller peak drop (`asynchronous_measurement_covariance`) | L09, N32, L44: gross chiller substation drop alone, pooled system-average backup-DX rebound, or unaligned calendar-week subbill regressions measure true net coincident peak savings | `tenant_electric_subbills_2026.csv` staggered 14-day billing cycles aligned by exact `[cycle_start_date, cycle_end_date]` to `estate_curtailment_events_2026.csv` daily 4-hour EMA peak curtailment RT and `chiller_plant_daily_dispatch_2026.csv` gross chiller peak kW | none | kept |
| S4 Monsoon humidity pipe-insulation condensation loss | N01: wet-season condensation degrades chilled-water lines uniformly | `chiller_plant_daily_dispatch_2026.csv` | 9, 13, 15 (no open estate) | dropped |

## Deep reasoning

Task type: causal-identification-did-iv-rd-synthetic-control (Experiment & Causal Evaluation)
Domain test: Every decisive quantity is applied econometrics and industrial district-cooling utility economics measured in literal `SGD` millions/yr under Singapore's published 2027 industrial tariff schedule (`SGD 0.215/RT-hr`, `SGD 0.215/kWh`, `SGD 45.00/kW-month`): estate-specific 2SLS Wald IV under two-sided enrollment noncompliance and endogenous growth selection, physical pressure-threshold bypass recirculation and central chiller plant COP conservation replay on 1:1 reconciled chilled-water output, and exact date-aligned gross-plant minus staggered-14-day tenant backup-DX electric subbill peak demand valuation over the daily 4-hour EMA peak window.
Swap: Replacing Singapore industrial estates, RT-hr chilled-water meters, differential-pressure bypass cracking, chiller plant COP curves, and EMA coincident-peak kW demand charges with consumer software churn or airline seat revenue breaks every physical and econometric equation in the pack.
Where the weight sits: Unwinding six interlinked production datasets (`D1..D6`: 47,528 weekly tenant chilled-water meters covering all 914 active tenants, 2,555 daily central chiller plant & substation feeder-peak dispatch rows reconciled 1:1 with baseline estate RT-hr output, 914 tenant priority-queue & installation records, 1,820 loop differential-pressure bypass inspections, 175 staggered biweekly tenant backup-DX electric subbills, and the published 2027 Singapore industrial utility tariff and EMA demand-response schedule) through exact utility bill conservation (`Net = C1 - C2 + C3`), validating each model on native-unit 2026 diagnostics (F1 split-half ITT, F2 elevated-pressure plant centi-kWh/RT-hr, F3 exact 14-day backup-DX subbill kWh), and issuing Full Expansion / Targeted Pilot / Hold decisions without a single invented scoring constant.
Layer 1: Pre-2026 park codes (`SG-JW1`..`SG-SA7`) in 2025 meter archives requiring crosswalk resolution, mixed Singapore `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings across all calendar tables (zero synthetic day-index helpers), superseded draft 2027 tariff rows (`schedule_status = GAZETTED`), and `MWh` vs `kWh` unit drift in early backup-electric subbills; none decides any estate tier alone.
Not one thing: Even if a run executes exact estate-specific 2SLS IV (S1, worth SGD 1.90M on `JURONG-W`), it still misclassifies `TUAS-STH` (S2) and `TAMP-WAF` (S3), misses `C2` and `C3`, and scores 23/100 under v4-ECF.
One-fact test: Telling a run that `JURONG-W` had low priority-queue compliance (S1) rescues only R2 / `C1_jurong_commodity_m` (1 of 8 results) and still leaves 4 analytical steps (differencing 47,528 pre/post tenant rows with wet-bulb control, computing estate-level first-stage compliance, scaling reduced-form ITT to LATE, and valuing full 2027 estate load); every coded one-fact shortcut (`ofs_pooled_iv`, `flat_loss`, `ofs_unaligned_estate`) fails both the rollout call and its own component band.
Not semantics: Every figure is literal `SGD` millions/yr derived by exact utility bill accounting (`commodity savings - central plant bypass electricity penalty + net EMA peak demand-charge savings`) using published Singapore utility rates. Zero artificial scoring multipliers exist anywhere in the pack.
Not rule application: Circular SIPA-2027-03 states only the published 2027 Singapore tariffs, accounting definitions, and the authority's `SGD 2.50 M` / `SGD 4.50 M` expansion hurdles while prescribing zero IV estimator, bypass curve, or date-alignment algorithm.
Estimand: Annual 2027 net utility savings (`SGD M/yr`) for each of the seven Singapore industrial estates defined by exact utility bill conservation (`Net_e = C1_e - C2_e + C3_e` under the gazetted 2027 tariff schedule in `sipa_2027_tariff_and_dr_schedule.xlsx`), classified against `[2.50, 4.50]` SGD M/yr.
No decoy: No filed document recommends a wrong estate, endorses a shortcut estimator, or plants an error; every meter table, plant log, valve inspection, subbill export, and tariff table reflects one physically consistent Singapore district-cooling network.
No replay: No 2027 estate net saving copies a 2026 historical summary; every 2027 figure projects full-estate causal valve adoption, full-dispatch (`1.0`) loop differential-pressure bypass losses, and registered 2027 EMA peak-curtailment net demand-charge reductions.
Pinned: Across 22 blind cross-specification variants spanning S1 (2SLS DiD with/without wet-bulb, 2% trim, ANCOVA level IV, ratio IV, level-DiD IV), S2 (power-law linear/Huber/soft_l1, quadratic bp, observed-inspection COP with estate FE, quadratic dp extrapolation), S3 (exact daily OLS/Huber/soft_l1/trim3, weekly aligned, biweekly aligned, Fourier-2 DX seasonality), and joint combinations, every variant files the identical 7-estate rollout call with zero straddling bands while every rival fails native-unit 2026 falsification F1-F3 by 8.14x to 13.30x.
Run forecast: Runs are expected to lose R2 via method shortcut (as-treated OLS biased by positive self-selection or raw ITT / pooled-compliance IV dropping `JURONG-W` below SGD 4.50M), R3 via dismissed own evidence / method shortcut (ignoring central bypass COP losses or applying a flat pooled plant loss factor that drops clean `TUAS-STH` below SGD 4.50M), R4 via method shortcut (ignoring backup-DX subbills, applying pooled average DX rebound, or regressing staggered subbills against unaligned calendar weeks), and R5-R8 via unfinished chain into all 7 estates and portfolio totals.
Strategy label: WORKS IN FORM (six-table panel-econometrics & industrial utility physics evaluation validated on split-half ITT, elevated-pressure plant centi-kWh/RT-hr, and staggered 14-day backup-DX subbill kWh)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`who`, `what`, `when`) opening three distinct industrial estates (`JURONG-W`, `TUAS-STH`, `TAMP-WAF`), with 7 distinct wrong rollout calls across the lattice and 3 distinct wrong calls across single-stump drops.
Lesson: A model learns to recover estate-heterogeneous causal treatment effects under two-sided queue noncompliance, replay nonlinear physical valve-threshold plant penalties omitted from customer meters, and resolve asynchronous 14-day tenant backup-DX billing cycles when valuing net coincident peak demand charges; all three skeleton lessons (`instrument_noncompliance`, `device_setting_replay`, `asynchronous_measurement_covariance`) are 100% open off the client's 45 closed cards.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2026 SIPA six-table utility mesh: 47,528 weekly tenant chilled-water meters (`D1`), 2,555 daily chiller-plant & substation-peak rows (`D2`, reconciled 1:1 with tenant baseline RT-hr), 914 priority-queue enrollment records (`D3`), 1,820 bypass-valve inspections (`D4`), 175 staggered 14-day backup-DX subbills (`D5`), and gazetted 2027 tariff/DR schedule (`D6`) | assembly-reconciliation | Gazetted 2027 tariff workbook & estate crosswalk | exact control totals | method shortcut: leaves pre-2026 `SG-` codes, mixed dates, `MWh` subbills, or draft tariff rows unfiltered | - | Step-by-Step |
| R2 | Jurong West (`JURONG-W`) Causal 2027 Chilled-Water Commodity Savings (`C1 = SGD 4.16M`) via estate-specific 2SLS Wald IV under two-sided priority-queue noncompliance (`F_first = 60.8`) | causal-reasoning | Gazetted SGD 0.215/RT-hr tariff + 25-variant battery | 3.78 to 4.49 SGD M | method shortcut (L22, N03, N13): as-treated DiD OLS or unscaled ITT / pooled compliance IV, dropping JURONG-W below SGD 4.50M | R1 | Component 1 |
| R3 | Woodlands plus Changi minus Tuas South Bypass Plant Energy Penalty Spread (`C2 = SGD 6.02M`) via nonlinear valve-cracking & chiller COP replay | modeling | Gazetted SGD 0.215/kWh tariff + 25-variant battery | 5.78 to 6.29 SGD M | dismissed own evidence (L46, N18, N03): zero bypass penalty (falsely expanding WOODL/CHANG) or flat pooled loss (dropping TUAS-STH below SGD 4.50M) | R1 | Component 2 |
| R4 | Tampines Wafer (`TAMP-WAF`) Net Coincident-Peak Electricity Demand Savings (`C3 = SGD 2.80M`) via exact date-aligned chiller substation drop minus 14-day backup-DX rebound over 4-hour EMA peak window | modeling | Gazetted SGD 45.00/kW-mo tariff + 25-variant battery | 2.78 to 2.83 SGD M | dismissed own evidence (L09, N32, L44): omits DX subbills (expanding PUNG-DIG) or uses pooled/unaligned DX rebound (dropping TAMP-WAF below SGD 4.50M) | R1 | Component 3 |
| R5 | Native-Unit 2026 Falsification Diagnostics (F1 split-half ITT RMSE 2.852 pp, F2 elevated-pressure `dp >= 2.8 bar` plant centi-kWh/RT-hr RMSE 0.797, F3 exact 14-day backup-DX subbill RMSE 322.2 kWh/cycle; composite 1.00x vs rivals 8.14x-13.30x) | validation | Split-half queue ITT, elevated-pressure plant days, 14-day backup-DX cycles | 0.0 to 1.8x composite | self-confirming check (L28): evaluates pooled average plant efficiency or unaligned calendar-week subbill correlations | R2, R3, R4 | Step-by-Step |
| R6 | Seven-Estate True 2027 Annual Net Utility Savings (`TAMP-WAF 5.22`, `JURONG-W 5.20`, `TUAS-STH 5.11`, `CHANG-BIZ 3.86`, `PUNG-DIG 3.51`, `WOODL-IND 3.35`, `SELET-AERO 1.74` SGD M/yr) | synthesis | Exact utility bill identity `C1 - C2 + C3` + 25-variant battery | per-estate bands in Stump core (0 straddling) | unfinished chain (L11, L32, L63): compounds S1-S3 errors into all 7 estates | R2, R3, R4, R5 | Ask 1 |
| R7 | Cohort & Portfolio 2027 Net Utility Savings Totals (Expansion Cohort `SGD 15.53M`, Pilot Cohort `SGD 10.72M`, Full Portfolio `SGD 28.00M`) | synthesis | Gazetted tariffs + 25-variant battery | Exp 14.65-16.34; Pilot 9.88-11.22; Port 26.14-29.37 | unfinished chain (L11, L32, L63): severely understates expansion savings and portfolio total | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Estate Rollout Decisions (Full Expansion >= 4.50M: `TAMP-WAF`, `JURONG-W`, `TUAS-STH`; Targeted Pilot 2.50-4.50M: `CHANG-BIZ`, `PUNG-DIG`, `WOODL-IND`; Hold < 2.50M: `SELET-AERO`) | synthesis | Board rollout hurdles (`2.50M`, `4.50M` SGD/yr) | exact tier set | unfinished chain (L11, L32, L63): misclassifies JURONG-W, TUAS-STH, TAMP-WAF, and PUNG-DIG | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_jurong_commodity_m` (SGD 4.16M), S2 owns `C2_highpress_bypass_m` (SGD 6.02M), and S3 owns `C3_tampines_peak_m` (SGD 2.80M).

## Hidden factor record

No hidden factor: every mechanism (priority grant queue with two-sided noncompliance, differential-pressure bypass-valve cracking across chiller loops, and staggered 14-day tenant backup-DX subbills over the 4-hour EMA peak window) spans all seven Singapore industrial estates as standard production utility operations.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Six-table SIPA utility/plant/queue/subbill/tariff conformance | Missed | Right | Right |
| R2 Jurong West 2SLS IV commodity savings (C1, S1) | Missed | Missed | Right |
| R3 Woodlands + Changi vs Tuas bypass COP penalty spread (C2, S2) | Missed | Missed | Right |
| R4 Tampines Wafer net coincident-peak demand savings (C3, S3) | Partly | Missed | Right |
| R5 Native-unit 2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Seven-estate true 2027 annual net utility savings | Missed | Missed | Right |
| R7 Expansion, Pilot, and Portfolio net savings totals | Missed | Missed | Right |
| R8 2027 estate rollout tier decisions | Missed | Missed | Right |
| Roughly | 0.5 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Priority grant queue Z suffers lower estate-specific compliance on JURONG-W; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.2 (careful but hurried reflex route earns 12/100 on corelib's v4-ECF rubric with 0 silent figures; losing any single stump alone earns 34/34/39 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task6/generator/core.py` (Seed 6067, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CHANG-BIZ | 2.5/4.5 | 3.864 | 0.238 | 2.85 | 6.901 | 2.85 | forced |
| JURONG-W | 2.5/4.5 | 5.202 | 0.264 | 1.555 | 3.833 | 1.555 | S1 |
| PUNG-DIG | 2.5/4.5 | 3.509 | 0.125 | 2.468 | 4.688 | 2.468 | forced |
| SELET-AERO | 2.5/4.5 | 1.744 | 0.101 | 0.6692 | 2.279 | 0.6692 | forced |
| TAMP-WAF | 2.5/4.5 | 5.221 | 0.236 | 2.49 | 4.231 | 2.49 | S3 |
| TUAS-STH | 2.5/4.5 | 5.11 | 0.157 | 2.525 | 4.24 | 2.525 | S2 |
| WOODL-IND | 2.5/4.5 | 3.35 | 0.247 | 2.657 | 6.866 | 2.657 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_jurong_commodity_m | components | no | 4.159 | 3.785 to 4.489 | moves | - | - | lost |
| C2_highpress_bypass_m | components | no | 6.023 | 5.778 to 6.287 | - | moves | - | lost |
| C3_tampines_peak_m | components | no | 2.801 | 2.783 to 2.825 | - | - | moves | lost |
| A_JURONG_W | asks | no | 5.202 | 4.817 to 5.546 | flips | flips | - | lost |
| A_TUAS_STH | asks | no | 5.11 | 4.953 to 5.33 | flips | flips | moves | lost |
| A_WOODL_IND | asks | no | 3.35 | 3.021 to 3.513 | flips | flips | moves | lost |
| A_CHANG_BIZ | asks | no | 3.864 | 3.531 to 4.103 | flips | flips | moves | lost |
| A_PUNG_DIG | asks | no | 3.509 | 3.346 to 3.572 | moves | flips | moves | lost |
| A_TAMP_WAF | asks | no | 5.221 | 4.887 to 5.476 | moves | flips | flips | lost |
| A_SELET_AERO | asks | no | 1.744 | 1.611 to 1.799 | moves | moves | moves | lost |
| A_expansion_cohort_savings_m | asks | no | 15.53 | 14.66 to 16.33 | moves | moves | moves | lost |
| A_pilot_cohort_savings_m | asks | no | 10.72 | 9.918 to 11.1 | moves | moves | moves | lost |
| A_portfolio_net_savings_m | asks | yes | 28 | 26.21 to 29.17 | moves | moves | - | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 34 |
| S2 lost alone | wrong | 22 | 34 |
| S3 lost alone | wrong | 33 | 39 |
| S1 fixed alone | wrong | 16 | 23 |
| S2 fixed alone | wrong | 21 | 27 |
| S3 fixed alone | wrong | 16 | 23 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 16 | 23 |
| hedge run route | wrong | 14 | 16 |

`CORE PASS level 5  ag_task6`

Unobserved part: Three unrecorded 2027 district-cooling outcomes: (1) true causal full-estate chilled-water reductions net of endogenous tenant growth selection under two-sided queue noncompliance, (2) full-dispatch (`1.0`) central chiller plant bypass recirculation kWh penalties unseen on tenant meters, and (3) true net coincident feeder peak kW reductions after subtracting tenant rooftop backup-DX rebound hidden inside staggered 14-day billing cycles.
Instruments: `estate_chilled_water_meters_2025_2026.csv` and `grant_lottery_enrolment_log_2026.csv` track priority queue `Z` vs retrofit `D` (`direct` OLS files `JURONG-W 3.83`, `itt_unscaled` files `1.56`); `loop_bypass_valve_inspections_2026.txt` and `chiller_plant_daily_dispatch_2026.csv` record loop pressure and plant kWh/RT-hr (`direct` zero-bypass files `WOODL-IND 6.87`, `CHANG-BIZ 6.90`; `flat_loss` drops `TUAS-STH` below `4.50`); `tenant_electric_subbills_2026.csv` runs on staggered 14-day cycles (`direct` gross-only pushes `PUNG-DIG` to `4.69`, `pooled_dx` drops `TAMP-WAF` below `4.50`).
Referee: None (no shipped file observes 2027 full-rollout utility bills); forcing rests on three native-unit 2026 falsification checks (`observes_target: False`): F1 split-half reduced-form ITT RMSE (2.852 pp vs 4.19-5.04 pp), F2 elevated-pressure (`dp >= 2.8 bar`) plant specific power RMSE (0.797 vs 6.36-10.19 centi-kWh/RT-hr), and F3 exact 14-day backup-DX subbill RMSE (322.2 vs 4,747-8,174 kWh/cycle); composite golden 1.00x vs rigorous 8.14x, direct 11.74x, cutoff 13.21x, over_all 13.30x.
Strongest standard route: Unscaled ITT on priority queue `Z` + flat pooled plant loss + pooled backup-DX rebound files `JURONG-W 1.56`, `TUAS-STH 2.53`, `TAMP-WAF 2.49`, `PUNG-DIG 2.47` (misclassifying 4 of 7 estates and failing F1-F3 by 8.14x).
Said out loud: (S1) Priority queue `Z` has estate-varying two-sided noncompliance and endogenous selection into `D`, leaving 4 steps (difference tenant pre/post log RT-hr controlling for D2 wet-bulb, compute estate first-stage compliance from D3, estimate estate Wald/2SLS LATE, value reconciled annual estate load at SGD 0.215/RT-hr); (S2) Full active valve dispatch pushes narrow-bore loops past bypass cracking pressure and degrades central chiller COP, leaving 4 steps (fit nonlinear pressure-bypass curve on D4, regress D2 plant kWh/RT-hr on wet-bulb and bypass fraction, project estate `dp(dispatch=1.0)` from D2, value full-dispatch plant penalty at SGD 0.215/kWh); (S3) Staggered 14-day tenant backup-DX subbills are asynchronous with daily EMA 4-hour peak curtailment and gross central chiller substation peaks, leaving 4 steps (regress daily chiller substation peak kW on wet-bulb and curtailment RT, sum daily 4-hour RT-hr curtailment strictly over exact subbill dates `[cycle_start_date, cycle_end_date]`, recover estate backup-DX rebound kW/RT controlling for seasonality, subtract DX rebound from gross chiller drop and value registered 2027 EMA curtailment RT at SGD 45.00/kW-mo x 12).
Worth: S1 worth SGD 1.90M on `JURONG-W` (7.2x family spread 0.264; band 4.81-5.55); S2 worth SGD 1.33M on `TUAS-STH` (8.4x family spread 0.157; band 4.94-5.34); S3 worth SGD 1.05M on `TAMP-WAF` (4.4x family spread 0.236; band 4.87-5.48).
Regimes: S1 opens `JURONG-W` upward (`>= 4.50M`), S2 opens `TUAS-STH` upward (`>= 4.50M`) while holding `WOODL-IND` and `CHANG-BIZ` below `4.50M`, S3 opens `TAMP-WAF` upward (`>= 4.50M`) while holding `PUNG-DIG` below `4.50M`; over-corrections push pilot/hold estates above `4.50M` (S1/S3 gross) or drop all Expansion estates below `4.50M` (S2/S3 worst-case).
Sharp: S1 ITT & OLS fail split-half reduced-form ITT validation (F1 4.86 vs 2.85 pp), owns `C1_jurong_commodity_m`; S2 zero/flat loss fails elevated-pressure plant specific power (F2 6.36 vs 0.80), owns `C2_highpress_bypass_m`; S3 zero/pooled/unaligned DX fails exact 14-day backup-DX subbills (F3 4,747 vs 322 kWh/cycle), owns `C3_tampines_peak_m`.
Earns: Single stump lost alone earns 22/22/33 house and 34/34/39 v4-ECF (all <= 50); two stumps lost earns 16/21/16 house and 23/27/23 v4-ECF (all <= 35); reflex, rigorous, and cutoff earn 9 house and 12 v4-ECF, hedge earns 14 house and 16 v4-ECF, generous earns 16 house and 23 v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 utility logs, resolves pre-2026 `SG-` codes and `MWh` subbills, then uses unscaled ITT on priority queue `Z` (S1), subtracts a flat pooled linear plant loss factor (S2), and applies a pooled average backup-DX rebound across all estates (S3); files `JURONG-W 1.56`, `TUAS-STH 2.53`, `TAMP-WAF 2.49`, `PUNG-DIG 2.47` -- misses 4 of 7 estates and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Estate-specific two-sided noncompliance 2SLS Wald IV | stump | As-treated DiD OLS or unscaled ITT / pooled IV | L22, N03, N13 | JURONG-W drops 5.20 -> 3.30 (Expansion -> Pilot); 34/100 v4-ECF | JURONG-W right, TUAS-STH & TAMP-WAF wrong; rescues C1 only (23/100 v4-ECF) | no |
| S2 Nonlinear bypass-valve pressure & chiller COP conservation replay | stump | Zero bypass penalty or flat pooled distribution loss | L46, N18, N03 | TUAS-STH drops 5.11 -> 3.78 (Expansion -> Pilot); 34/100 v4-ECF | TUAS-STH right, JURONG-W & TAMP-WAF wrong; rescues C2 only (27/100 v4-ECF) | no |
| S3 Exact date-aligned chiller peak minus 14-day backup-DX subbill rebound | stump | Gross chiller peak only, pooled DX rebound, or unaligned calendar-week subbill OLS | L09, N32, L44 | TAMP-WAF drops 5.22 -> 4.17 (Expansion -> Pilot); 39/100 v4-ECF | TAMP-WAF right, JURONG-W & TUAS-STH wrong; rescues C3 only (23/100 v4-ECF) | no |
| R1 Six-table SIPA utility/plant/queue/subbill/tariff Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct industrial estates with 7 distinct wrong rollout calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CHANG-BIZ | +1.36 above 2.5 / -0.64 below 4.5 | 0.238 | 2.85 (Pilot, outside band) | 6.90 (wrong: Expansion) | forced |
| JURONG-W | +0.70 above 4.5 Expansion | 0.264 | 1.56 (wrong: Hold) | 3.83 (wrong: Pilot) | S1 |
| PUNG-DIG | +1.01 above 2.5 / -0.99 below 4.5 | 0.125 | 2.47 (wrong: Hold) | 4.69 (wrong: Expansion) | forced |
| SELET-AERO | -0.76 below 2.5 Hold | 0.101 | 0.67 (Hold, outside band) | 2.28 (Hold, outside band) | forced |
| TAMP-WAF | +0.72 above 4.5 Expansion | 0.236 | 2.49 (wrong: Hold) | 4.23 (wrong: Pilot) | S3 |
| TUAS-STH | +0.61 above 4.5 Expansion | 0.157 | 2.53 (wrong: Pilot) | 4.24 (wrong: Pilot) | S2 |
| WOODL-IND | +0.85 above 2.5 / -1.15 below 4.5 | 0.247 | 2.66 (Pilot, outside band) | 6.87 (wrong: Expansion) | forced |

Direct route: Runs as-treated DiD OLS on `D`, ignores central bypass COP losses (`C2=0`), and prices gross central chiller peak drop without subtracting tenant backup-DX subbills; misclassifies 6 of 7 estates (`WOODL-IND 6.87`, `CHANG-BIZ 6.90`, and `PUNG-DIG 4.69` falsely pushed to Expansion while `JURONG-W 3.83`, `TUAS-STH 4.24`, and `TAMP-WAF 4.23` drop to Pilot).

## Data provenance

Source: Generated synthetically from a deterministic Singapore industrial district-cooling utility simulator (`ag_task6/generator/core.py` and `pack.py`, Seed 6067).
Behaves like the real thing: Simulates seven Singapore industrial estates across randomized priority grant-queue valve retrofits with two-sided noncompliance, central district chiller plant dispatch reconciled 1:1 with tenant baseline RT-hr output under wet-bulb and differential-pressure bypass COP physics, and asynchronous staggered 14-day tenant backup-DX electric subbilling over Singapore's 4-hour EMA peak curtailment window (`14:00-18:00 SGT`).
Genuine patterns: (1) Positive endogenous selection into voluntary valve retrofits by expanding tenants alongside estate-heterogeneous queue compliance (`F_first = 60.8` on `JURONG-W`); (2) Sharp physical valve-cracking pressure threshold (`~2.15 bar`) producing convex bypass recirculation and chiller COP degradation on narrow-bore loops (`WOODL-IND`, `CHANG-BIZ`) vs zero penalty on wide-bore `TUAS-STH`; (3) High thermal-electric coincident peak savings on 24/7 wafer fabs (`TAMP-WAF`) vs heavy tenant rooftop backup-DX offset elsewhere, hidden inside staggered 14-day billing cycles.
Problems by process: Pre-2026 estate codes (`SG-JW1`..`SG-SA7`) in 2025 meter archives; mixed `DD/MM/YYYY` and `YYYY-MM-DD` date strings (zero synthetic day-index helpers); superseded draft 2027 tariff sheets (`schedule_status = GAZETTED`); `MWh` vs `kWh` unit drift in early backup-electric subbill batches.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 10 usable files + 3 unlabelled distractors spanning 4 formats (CSV, TXT, XLSX, PDF) across 7 estates, 47,528 weekly chilled-water meter rows covering all 914 active tenants, 2,555 daily chiller-plant and feeder-peak rows, 2,555 daily EMA curtailment event rows, 1,820 loop bypass inspections, 914 priority-queue tenant records, 175 staggered 14-day backup-DX subbills, and gazetted 2027 tariffs.

## Template check

Chain signature: assembly-reconciliation -> causal-reasoning -> modeling -> validation -> synthesis
Question form: whether (asks which Singapore industrial estates clear SGD 4.50M for Full Expansion, sit in 2.50M-4.50M for Targeted Pilot, or stay under 2.50M on Hold)
Nearest build: `guard.py check` returns 0 BLOCK with nearest driver cosine 0.04 (`ag_task5`, `ag_task4`); differs completely from `task21` (Singapore district cooling econometrics, two-sided IV noncompliance + bypass-valve COP replay + asynchronous 14-day staggered backup-DX billing covariance, zero artificial pins, PPTX+XLSX deliverables).

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N18, N03; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: As-treated OLS and unscaled ITT fail split-half reduced-form ITT validation (F1 4.86 vs 2.852 pp); zero/flat plant loss fails elevated-pressure plant specific power (F2 6.36 vs 0.797 centi-kWh/RT-hr); gross-only, pooled, or unaligned DX subbill regressions fail exact 14-day backup-DX subbills (F3 4,747-8,174 vs 322.2 kWh/cycle).
Assumption made false: Voluntary installation `D` being exogenous or priority-queue compliance being uniform across estates, tenant chilled-water savings passing to central plant bills with zero or flat bypass loss, and gross chiller peaks or unaligned calendar-week subbill regressions measuring net coincident peak savings are waved through by standard utility evaluations; D2/D3/D4/D5 refute all three simultaneously.
Forcing: Board rollout hurdles at `SGD 2.50M` and `SGD 4.50M` per year; every honest variant (22/22) holds the exact 7-estate call with zero straddling bands while every open estate's stump worth is 4.4x to 8.4x its family spread. Shortcuts miss cleanly on both sides of the hurdles.
Noun swap: `guard.py check` returns 0 BLOCK; swapping nouns carries zero lessons or mechanisms from any prior build.
Closed strategies: All three deciding lessons (`instrument_noncompliance`, `device_setting_replay`, `asynchronous_measurement_covariance`) are 100% open off the 45 closed strategies in `overused-strategies-2026-11-21.md`.
Decisive steps: (1) S1 owns `C1_jurong_commodity_m` (SGD 4.16M, prompt asks for Jurong West causal commodity bill savings, D1+D2+D3, 4 steps left once named); (2) S2 owns `C2_highpress_bypass_m` (SGD 6.02M, prompt asks for Woodlands plus Changi minus Tuas South bypass plant energy penalty spread, D4+D2, 4 steps left); (3) S3 owns `C3_tampines_peak_m` (SGD 2.80M, prompt asks for Tampines Wafer net coincident-peak demand savings, D1-curtail+D2+D5, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 34/34/39 v4-ECF; drop any pair earns 23/27/23 v4-ECF; drop all three earns 12 v4-ECF.
Run routes: `generous` pushes 6 of 7 estates above SGD 4.50M (23 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops all three Expansion estates below 4.50M (16 v4-ECF); `cutoff` drops all 7 estates into Hold (12 v4-ECF).
Validation handles: No shipped file observes 2027 full-rollout utility bills; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Calendar-year 2027 full estate rollout evaluates 100% tenant valve adoption, full active balancing valve dispatch (`1.0`), and registered 2027 EMA peak demand curtailment capacity (`RT`).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Net utility savings accounting identity | Exact bill conservation `C1 - C2 + C3` vs omitting central plant bypass `C2` or backup-DX rebound in `C3` | Full bill conservation `C1 - C2 + C3` | Double-entry utility accounting & SIPA-2027-03 |
| SF2 | 2027 Singapore industrial tariffs | `SGD 0.215/RT-hr`, `SGD 0.215/kWh`, `SGD 45.00/kW-mo` | Gazetted 2027 tariff schedule | `sipa_2027_tariff_and_dr_schedule.xlsx` (`GAZETTED`) |
| SF3 | IV estimation specification | 2SLS DiD with/without wet-bulb, 2% trim, ANCOVA level IV, ratio IV, level-DiD IV | 2SLS DiD with wet-bulb (all 6 in battery) | `same call` (all inside 3.78-4.49 C1 band) |
| SF4 | Bypass-valve pressure & COP curve | Power law (linear/Huber/soft_l1), quadratic bp, observed-inspection COP + FE, quadratic dp | Free-crack power law (all 6 in battery) | `same call` (all inside 5.81-6.10 C2 band) |
| SF5 | Coincident-peak & DX subbill spec | Exact date-aligned daily/weekly/biweekly OLS/Huber/soft_l1/trim3 + Fourier-2 DX seasonality | Exact date-aligned daily + 14-day DX (all 7 in battery) | `same call` (all inside 2.79-2.80 C3 band) |
| SF6 | Full-dispatch loop pressure & volume basis | Total full-dispatch bypass above zero-bypass baseline on 1:1 reconciled annual plant output | Baseline annual plant output x total `bp(dp(1.0))` | SIPA-2027-03 Sec 1.1 (`ratio = 1.00` D1 vs D2) |
| SF7 | Peak curtailment units & EMA window | `peak_window_curtail_rt` & `registered_ema_curtail_rt` both in `RT`; explicit 4-hour daily peak window (`14:00-18:00 SGT`) | Exact `kW/RT = gross - dx_kwh/(4*RT)` | `district_cooling_network_ops_note.pdf` & D6 (`RT`) |
| SF8 | Active tenant population | All 914 active metered tenants in D1 == `tenants_2027` in D6 | Exact 914 active tenants | `sipa_2027_tariff_and_dr_schedule.xlsx` & D1 |
| SF9 | Pre-2026 park codes & MWh units | Resolve `SG-` codes via crosswalk; convert `MWh` subbills to `kWh` (`*1000`) | Harmonized canonical estates & kWh | Crosswalk CSV + unit field in D5 |
| SF10 | Superseded draft 2027 tariff rows | Retain `schedule_status = GAZETTED` only | Gazetted 2027 schedule | Production status column in D6 |
| SF11 | Date format harmonization | Parse real `DD/MM/YYYY` and `YYYY-MM-DD` strings across all files (zero `day_idx` helpers) | Normalized calendar dates | Standard parsing |
| SF12 | Rollout tier boundary inequality | Inclusive lower bounds (`>= 4.50M` Expansion, `2.50 to < 4.50M` Pilot) | Inclusive lower bounds | Board circular (`same call`: 0 straddling bands, 22/22 variants hold) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Published 2027 Singapore industrial utility tariffs | SGD 0.215/RT-hr, SGD 0.215/kWh, SGD 45.00/kW-month | `sipa_2027_tariff_and_dr_schedule.xlsx` (`GAZETTED`) |
| Daily EMA peak curtailment window | 4 hours (`14:00 to 18:00 SGT`) | `district_cooling_network_ops_note.pdf` |
| Estate expansion decision hurdles | SGD 2.50M / SGD 4.50M annual net utility savings | `sipa_cooling_program_board_memo_2027.pdf` |
| Estate 2027 active tenant counts & registered EMA curtailment capacities (`RT`) | Per-estate gazetted schedules | `sipa_2027_tariff_and_dr_schedule.xlsx` |
| Estate two-sided noncompliance 2SLS LATE & weather elasticity | Estimated blindly from D1 + D2 + D3 | `estate_chilled_water_meters_2025_2026.csv` + `grant_lottery_enrolment_log_2026.csv` |
| Bypass cracking pressure, power exponent, & plant COP slope | Estimated blindly from D4 + D2 | `loop_bypass_valve_inspections_2026.txt` + `chiller_plant_daily_dispatch_2026.csv` |
| Gross chiller peak drop & staggered 14-day backup-DX rebound (`kW/RT`) | Estimated blindly from D1-curtail + D2 + D5 | `estate_curtailment_events_2026.csv` + `chiller_plant_daily_dispatch_2026.csv` + `tenant_electric_subbills_2026.csv` |

Variant battery: 22 variants run across S1 (2SLS DiD, no-wetbulb, 2% trim, ANCOVA level IV, ratio IV, level-DiD IV), S2 (power linear/Huber/soft_l1, quadratic bp, observed-inspection COP + FE, quadratic dp), S3 (daily OLS/Huber/soft_l1/trim3, aligned weekly/biweekly, Fourier-2 DX), and joint combinations; every variant files the same call with zero straddling bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Straits Industrial Park estates and all 914 active tenants in `sipa_2027_tariff_and_dr_schedule.xlsx`. |
| 2 | Outcome unit: 2027 annual net utility savings in SGD millions per year. |
| 3 | Time window: 2025 H2 - 2026 H2 meter, plant, queue, valve, curtailment, and subbill records evaluated for 2027 as-of `2027-01-19`. |
| 4 | Utility bill conservation identity: `Net_e = C1_e - C2_e + C3_e` (commodity savings minus bypass plant electricity penalty plus net EMA peak demand-charge savings). |
| 5 | Commodity savings `C1`: estate 2SLS Wald IV causal fractional reduction `(1 - exp(-LATE))` applied to pre-grant baseline annual RT-hr at `SGD 0.215/RT-hr`. |
| 6 | Bypass plant energy penalty `C2`: total full-dispatch (`1.0`) bypass recirculation fraction above zero-bypass baseline times chiller COP degradation slope times reconciled baseline annual plant RT-hr at `SGD 0.215/kWh`. |
| 7 | Coincident-peak savings `C3`: `(gross chiller substation kW/RT - exact date-aligned 14-day backup-DX kW/RT over 4-hr EMA window)` times gazetted 2027 `registered_ema_curtail_rt` (`RT`) at `SGD 45.00/kW-month x 12`. |
| 8 | Critical component C1: `C1_jurong_commodity_m` (`SGD 4.16M`), Jurong West causal commodity bill savings. |
| 9 | Critical component C2: `C2_highpress_bypass_m` (`SGD 6.02M`), combined Woodlands plus Changi minus Tuas South bypass plant electricity penalty. |
| 10 | Critical component C3: `C3_tampines_peak_m` (`SGD 2.80M`), Tampines Wafer net coincident-peak demand savings. |
| 11 | Rollout tiers: Full Expansion `>= SGD 4.50M`, Targeted Pilot `SGD 2.50M to < 4.50M`, Hold `< SGD 2.50M`. |
| 12 | Cohort totals: Expansion cohort (`SGD 15.53M`), Pilot cohort (`SGD 10.72M`), and full 7-estate portfolio (`SGD 28.00M`). |
| 13 | Sensitivity envelopes: cross-specification min-max ranges across the 22-variant battery (Cartesian extremes in `figures.json`; zero straddling bands). |
| 14 | Pre-2026 crosswalk: resolve `SG-JW1`..`SG-SA7` via `estate_code_crosswalk.csv`. |
| 15 | Unit harmonization: convert `MWh` backup-electric subbill batches to `kWh` (`*1000`). |
| 16 | Superseded tariffs: retain `schedule_status = GAZETTED` only in `sipa_2027_tariff_and_dr_schedule.xlsx`. |
| 17 | Date normalization: parse real `DD/MM/YYYY` and `YYYY-MM-DD` strings uniformly across all files. |
| 18 | Distractor exclusion: port container gate counts, industrial estate bus shuttle logs, and rooftop solar lease memos sit outside district-cooling utility savings. |
| 19 | Component independence: C1, C2, C3 each fall with exactly one stump alone. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 22-variant bands and files the exact same call. |
| 21 | Deliverables: `sipa_district_cooling_evaluation_2027.pptx` and `sipa_cooling_valuation_model_2027.xlsx`. |
| 22 | Display rounding: 2-decimal SGD M figures in tables and slides (never dictated in `prompt.txt`). |

## Literal reader

A reader following Singapore industrial utility bill accounting computes each estate's 2027 annual net utility savings as `C1 - C2 + C3` across the six linked production datasets, classifies all seven estates against `[2.50, 4.50]` SGD M/yr, reports Jurong West commodity savings, the Woodlands plus Changi versus Tuas South bypass energy spread, Tampines Wafer net coincident-peak savings, cohort totals, and portfolio net savings, and builds the board deck and Excel valuation model. Because zero artificial pins or statistical prescriptions appear in any filed document, the literal reader must discover and solve S1, S2, and S3 directly from production cross-table evidence validated on F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking which Straits Industrial Park Authority estates clear SGD 4.50M for Full Estate Expansion, which sit in SGD 2.50M-4.50M for Targeted Sub-Loop Pilot, and which stay under SGD 2.50M on Hold in 2027, and (2) the board presentation deck and Excel valuation model reporting each estate's net utility savings, uncertainty range, tier call, Jurong West commodity savings, Woodlands and Changi vs Tuas South bypass penalty spread, Tampines Wafer coincident-peak demand savings, and cohort and portfolio totals. Never add rounding rules, attached filenames, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Straits Industrial Park Authority (Singapore, SGD, `Asia/Singapore`), 7 estates (`JURONG-W`, `TUAS-STH`, `WOODL-IND`, `CHANG-BIZ`, `PUNG-DIG`, `TAMP-WAF`, `SELET-AERO`), as-of `2027-01-19`, exact `core.py` Seed 6067 arrays (`TARIFF_RT_HR_SGD=0.215`, `TARIFF_PLANT_KWH_SGD=0.215`, `TARIFF_PEAK_KW_MO_SGD=45.00`, `EMA_PEAK_WINDOW_HR=4.0`, `TIER_LINES=[2.50, 4.50]`).
Frozen: All `core.py` generating parameters, Seed 6067 arrays, blind estimators, 22-variant battery, falsification F1-F3, and `figures.json` targets (`TAMP-WAF 5.22`, `JURONG-W 5.20`, `TUAS-STH 5.11`, `CHANG-BIZ 3.86`, `PUNG-DIG 3.51`, `WOODL-IND 3.35`, `SELET-AERO 1.74`, `C1 4.16`, `C2 6.02`, `C3 2.80`, `Expansion 15.53`, `Pilot 10.72`, `Portfolio 28.00`).
Files: 10 usable files + 3 unlabelled distractors spanning `{csv, txt, xlsx, pdf}` in `target/`: `sipa_cooling_program_board_memo_2027.pdf`, `district_cooling_network_ops_note.pdf`, `estate_chilled_water_meters_2025_2026.csv` (47,528 rows -> >20k CSV #1), `chiller_plant_daily_dispatch_2026.csv` (2,555 rows), `grant_lottery_enrolment_log_2026.csv` (914 rows), `tenant_electric_subbills_2026.csv` (175 rows), `estate_code_crosswalk.csv`, `loop_bypass_valve_inspections_2026.txt` (1,820 pipe-delimited field records), `sipa_2027_tariff_and_dr_schedule.xlsx`, `estate_curtailment_events_2026.csv` (2,555 daily curtailment rows -> >80 printed pages CSV #2!), plus 3 unlabelled distractors (`tuas_port_gate_volumes_2026.csv`, `industrial_shuttle_bus_logs_2026.xlsx`, `rooftop_solar_lease_notice_2026.pdf`).
Never filed: Never mention 2SLS/LATE compliance values, valve cracking threshold `2.15 bar`, COP slope `0.78`, 11-day stagger offset, or golden estate savings anywhere in `target/` or `prompt.txt`.
Goldens: `sipa_district_cooling_evaluation_2027.pptx` (5-slide widescreen executive board deck normalized via `postprocess.normalize_pptx`) and `sipa_cooling_valuation_model_2027.xlsx` (7-tab live Excel model with chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Singapore industrial park sub-zone names, Singapore business dates, Layer 1 formatting details, distractor contents, and executive styling.

## Tried and rejected

- Initial `ag_task6` cooling-load scale (`1,500 RT-hr/wk` per tenant) was 5x below Singapore industrial factory loads; Pass 1 determinism audit further caught an unfiled 24x C3 RT-hr/RT unit mismatch, a 2x D1-vs-D2 volume discrepancy, an unused D5 subbill table, and narrow `JURONG-W` IV precision (`F=10.3`). Pass 2 reconciled tenant counts and chilled-water volumes 1:1, unified C3 curtailment in exact `RT` with explicit 4-hour EMA peak window (`14:00-18:00 SGT`), made `tenant_electric_subbills_2026.csv` strictly required to net tenant backup-DX rebound from gross central chiller peaks, strengthened `JURONG-W` first stage to `F=60.8`, eliminated all synthetic `day_idx` helpers, and achieved `CORE PASS level 5` with 0 straddling bands and 100% coupled asks.
