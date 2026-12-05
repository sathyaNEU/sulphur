# ag_task4: Kattegat Metropolitan Mobility Agency 2027 Electric Fleet & Depot Capital Allocation

## Draw

Subdomain: Municipal Service Demand & Resource Allocation
Analysis type: Opportunity Sizing & Decision
Answer shape: An allocation table with funding tiers, sensitivity bands, and validation record
Weight: Allocation: allocating a fixed SEK 420.0M metropolitan electric fleet and depot capital envelope across seven Gothenburg transit corridors using three reconstructed operational value streams validated on native-unit historical checks; differs from recent builds (ag_task1 validation, ag_task2 assembly, ag_task3 hard-to-measure).
Data-native sentence: Clock-hour battery polls catch vehicles mid-cycle before convex winter draw peaks, scheduled substation dates ignore covariate-driven commissioning slippage censored by ongoing works, and the fare pilot discounted smart-card readers only so no face-value appraisal allocates capital correctly.
People: Christoffer Jansson, Adnan Bengtsson, Charlotte Hansson, Marianne Martinsson, Valter Karlsson, Henrik Sjoberg

## Stump screen

Three independent observation-process traps screened across all twenty-two tests (1 off the closed page, 2 not a reflex, 3 nothing filed, 4 clean data, 5 two records, 6 waved-through assumption with precedent, 7 plausible shallower story, 8 across the data, 9 worth >= 3x family spread, 10 rival ruled out by named data, 11 golden measures it blindly, 12 no easier route, 13 own member, 14 said out loud leaves >= 3 steps, 15 strongest standard route lands wrong, 16 falsification check without calibration target, 17 one sentence does not rescue > 1/3, 18 no validation handle, 19 four run routes miss on both sides, 20 forward window moves past history mean, 21 zero construction tells, 22 coded one-fact shortcut fails).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Clock-hour mid-cycle battery telemetry hiding convex end-of-cycle winter draw (`uncounted_state_rebuilt_from_own_cycle`) | L22, N03, N13: observed polled SoC troughs or phase-averaged temperature OLS measure end-of-cycle `-6 C` winter discharge | `fleet_battery_telemetry_2026.csv` late-phase (`phi >= 0.72`) cold-weather SoC drop curvature vs route cycle lengths and grades | none | kept |
| S2 Right-censored covariate-driven substation commissioning slippage (`scheduled_completion_slippage`) | L46, N03, N18: planned 2027 commissioning schedules or one pooled completed-works delay price active 2027 electrification months | `municipal_substation_works_2021_2026.csv` trenching distance, heritage permits, voltage tier, queue depth, and ongoing 2026 censored works | none | kept |
| S3 Single-reader `SMART_CARD`-only transfer pilot bridged to untreated channels (`experiment_reaches_one_reader`) | L09, N32, L44: corridor-level total-ridership pilot DiD or a flat `1/share_card` gross-up prices the 2027 all-channel fare rollout | `daily_fare_channel_boardings_2026.csv` channel-specific pilot responses paired with `regional_tariff_adjustments_2024_2025.csv` non-card price elasticities | none | kept |
| S4 Seasonal snow-plow route detour surcharge | N01: snow detours add uniform winter operating cost | `corridor_ridership_summary_2026.csv` | 9, 13, 15 (minor impact, no own open corridor) | dropped |

## Deep reasoning

Task type: municipal-service-demand-resource-allocation (Opportunity Sizing & Decision)
Domain test: Every decisive quantity is a municipal transit electrification and capital-allocation calculation: reconstructing end-of-cycle electric-bus state-of-charge depletion under uphill return gradients and Scandinavian `-6 C` winter heating from clock-hour fleet polls, fitting a right-censored accelerated-failure-time substation commissioning slippage model across heritage-zone trenching and utility permit queues, and bridging a smart-card-only transfer-fare pilot to mobile-app and employer-pass commuter channels via historical regional tariff adjustments before proportionally allocating the SEK 420.0M capital envelope.
Swap: Replacing Gothenburg bus corridors, battery cycle phase, heritage substation trenching, and multi-channel transit fare cards with hedge-fund derivatives or hospital wards breaks every urban-mobility equation.
Where the weight sits: Reconstructing three independent operational benefit streams from distorted municipal logs, validating every sub-model on native-unit historical diagnostics (F1 late-phase cold SoC, F2 high-trenching slippage, F3 2025 non-card tariff shifts), and allocating the fixed SEK 420.0M capital envelope proportionally across funded corridors.
Layer 1: Mixed Swedish ISO `YYYY-MM-DD` vs European `DD.MM.YYYY` dates, legacy Gothenburg route codes (`GBG-11`..`GBG-77` crosswalk), superseded draft 2027 capital schedule revisions (`schedule_status = APPROVED`), and pre-2023 `meters` vs `kilometers` substation trenching unit drift; none decides any corridor tier alone.
Not one thing: Even if a run perfectly reconstructs S1 (cycle-phase battery discharge trajectory, worth SEK 31.6M on LIND-02), it still misclassifies PART-06 (S2) and HAGA-01 (S3), misses C2 and C3, and misallocates the SEK 420.0M budget, scoring 27/100 under v4-ECF.
One-fact test: Telling a run that clock-hour telemetry catches buses mid-cycle (S1) rescues only R2 / `C1_cycle_deficit_value` alone (1 of 8 results) and still leaves 4 dependent modeling steps (estimating convex phase curvature, projecting `-6 C` draw at `phi=1.0`, valuing relief-bus deficits, and integrating S2 and S3); every coded one-fact shortcut (`ofs_linear_phase`, `pooled_mean`, `ofs_flat_grossup`) misses both the allocation call and its own component.
Not semantics: Reading every clause of Standard KMMA-CAP-2027, every corridor code, and every capital-budget rule literally still leaves the hurried analyst using phase-averaged temperature OLS (S1), face-value commissioning dates or pooled delays (S2), and total-ridership pilot DiD or flat gross-ups (S3), misclassifying all three open corridors.
Not rule application: Standard KMMA-CAP-2027 defines the additive corridor relief identity `V_r = G_{r,cycle,2027} + E_{r,slip,2027} + M_{r,mode,2027}`, the funding tier lines (25.0M and 42.0M), and proportional allocation of SEK 420.0M across funded corridors while prescribing zero battery-phase curve, right-censored survival family, or channel elasticity estimator.
Estimand: Standard KMMA-CAP-2027 (`kmma_capital_allocation_standard_2027.pdf`, Sections 2.0-2.3 and 4.1-4.2) pins the population (all 7 Gothenburg corridors), outcome (2027 annualized electrification relief value in SEK M and proportional SEK 420.0M allocation), window (2026 telemetry/pilot, 2021-2026 works, 2024-2025 tariffs evaluated for 2027), unit (SEK millions), and tier lines (25.0M and 42.0M).
No decoy: No document states a wrong corridor valuation, endorses a shortcut estimator, or carries a planted defect; every telemetry feed, municipal permit log, and fare-clearing table reflects one coherent Gothenburg transit system.
No replay: No 2027 corridor benefit or budget allocation copies a historical 2026 statistic; every 2027 figure projects winter `-6 C` end-of-cycle battery demand, slippage-adjusted active 2027 substation months, and all-channel 2027 fare rollout lifts.
Pinned: Across 15 blind cross-specification variants spanning S1 (power NLS, Huber, soft_l1, 2-term polynomial, fixed beta, cold/late subsamples), S2 (log-normal AFT, Weibull AFT, log-logistic AFT, recent-vintage AFT), S3 (OLS, Huber, soft_l1, 2024-only tariffs), and joint combinations, every variant files the identical 7-corridor tier call inside tight bands while every rival fails native-unit historical falsification F1-F3 by 6.50x to 10.1x.
Run forecast: Runs are expected to lose R2 via method shortcut (polled SoC troughs or phase-averaged OLS mispricing steep long-cycle LIND-02), R3 via dismissed own evidence / method shortcut (face-value commissioning schedule or pooled completed delay falsely pushing PART-06 above 42.0M), R4 via method shortcut (corridor-level pilot DiD or flat `1/share_card` gross-up mispricing app-heavy HAGA-01), and R5-R8 via unfinished chain into all 7 corridors and the SEK 420.0M allocation.
Strategy label: WORKS IN FORM (multi-stream urban transit capital sizing validated on native-unit late-phase SoC, high-trenching slippage, and 2025 non-card tariff residuals)
Depth level: 5 on the client depth scale: three independent analytical judgments on distinct axes (`when`, `what`, `against`) opening three distinct corridors (LIND-02, PART-06 downward, HAGA-01) with 7 distinct wrong tier calls across the lattice (and 3 distinct wrong calls across single-stump drops).
Lesson: A model learns to size municipal infrastructure capital by rebuilding unobserved end-of-cycle asset depletion from random clock-hour snapshots, pricing right-censored covariate-driven commissioning slippage rather than optimistic schedules, and bridging a single-reader field pilot to untreated transaction channels via independent tariff adjustments; two of the three lessons (`scheduled_completion_slippage`, `experiment_reaches_one_reader`) have zero prior uses across the repository.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2026 Gothenburg fleet telemetry (25,200+ polls), 2021-2026 municipal substation works log (180 projects), 2026 daily channel fare boardings (22,900+ rows), and 2024-2025 tariff adjustment ledger | assembly-reconciliation | Standard KMMA-CAP-2027 and corridor crosswalk | exact control totals | method shortcut: leaves legacy GBG route codes, `meters` trenching units, or superseded schedule drafts unfiltered | - | Step-by-Step |
| R2 | Network End-of-Cycle Winter Battery Deficit Relief Value (C1 = SEK 95.15M) via convex cycle-phase discharge trajectory fit to `phi=1.0`, `T=-6 C` | modeling | Standard KMMA-CAP-2027 Sec 2.1 + 15-variant battery | 88.35 to 101.4 SEK M | method shortcut (L22, N03, N13): polled SoC troughs or phase-averaged OLS, dropping LIND-02 below SEK 42.0M | R1 | Component 1 |
| R3 | Network Slippage-Adjusted 2027 Depot Electrification Value (C2 = SEK 50.80M) via right-censored covariate AFT slippage model | decomposition-attribution | Standard KMMA-CAP-2027 Sec 2.2 + 15-variant battery | 50.60 to 51.31 SEK M | dismissed own evidence (L46, N03, N18): takes planned schedule or pooled completed delay, falsely pushing PART-06 above SEK 42.0M | R1 | Component 2 |
| R4 | Network All-Channel 2027 Fare-Integration Mode-Shift Value (C3 = SEK 115.7M) via SMART_CARD pilot lift bridged with historical channel elasticity multipliers | modeling | Standard KMMA-CAP-2027 Sec 2.3 + 15-variant battery | 115.5 to 116.7 SEK M | method shortcut (L09, N32, L44): corridor-level total-ridership pilot DiD or flat `1/share_card` gross-up, dropping HAGA-01 below SEK 42.0M | R1 | Component 3 |
| R5 | Native-Unit Historical Falsification Diagnostics (F1 late-phase cold SoC RMSE 1.415 pp, F2 high-trenching slippage RMSE 3.605 mo, F3 2025 non-card tariff RMSE 0.00418; composite 1.00x vs rivals 6.50x-10.1x) | validation | Late-phase cold polls, completed high-trenching works, 2025 non-card tariff moves | 0.0 to 1.8x composite | self-confirming check (L28): evaluates average midday SoC or pooled completed delays without testing cold late-phase polls or non-card tariffs | R2, R3, R4 | Step-by-Step |
| R6 | Corridor 2027 Annualized Electrification Relief Values (ANGE-05 54.35, HAGA-01 50.67, LIND-02 49.08, MOLO-03 36.00, FRID-04 31.13, PART-06 28.27, TORSL-07 12.14 SEK M) | synthesis | Standard KMMA-CAP-2027 Sec 2.0 + 15-variant battery | per-corridor bands in Stump core | unfinished chain (L11, L32, L63): compounds S1-S3 errors into all 7 corridor values | R2, R3, R4, R5 | Ask 1 |
| R7 | Proportional SEK 420.0M Capital Envelope Allocation & Full-Conversion Cohort Totals (Full-Conversion Capex SEK 259.4M, Full-Conversion Value SEK 154.1M, Total Network Value SEK 261.6M) | synthesis | Standard KMMA-CAP-2027 Sec 4.2 + 15-variant battery | Tier2 Capex 258.6-260.3; Total 254.7-268.4 | unfinished chain (L11, L32, L63): misallocates >SEK 85M away from Full Conversion corridors | R2, R3, R4, R6 | Ask 2 |
| R8 | 2027 Corridor Funding Tier Designations (Full Conversion: ANGE-05, HAGA-01, LIND-02; Standard Upgrade: MOLO-03, FRID-04, PART-06; Defer: TORSL-07) | synthesis | Standard KMMA-CAP-2027 Sec 4.1 (25.0M / 42.0M lines) | exact tier set | unfinished chain (L11, L32, L63): misclassifies LIND-02, PART-06, and HAGA-01 | R6, R7 | Recommendation |

Carry-forward: 9 of 9 non-ECF ask figures (100%) move under 2 or more independent stumps. Each stump owns exactly one independent critical component: S1 owns `C1_cycle_deficit_value` (SEK 95.15M), S2 owns `C2_slippage_adjusted_elec` (SEK 50.80M), and S3 owns `C3_all_channel_mode_value` (SEK 115.7M).

## Hidden factor record

No hidden factor: every observation mechanism (clock-hour mid-cycle telemetry sampling, covariate-driven municipal substation slippage with right-censoring, and SMART_CARD-only pilot billing combined with historical tariff revisions) spans all seven Gothenburg corridors as routine municipal operations; nothing is planted in deciding corridors only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Gothenburg transit & works registers | Missed | Right | Right |
| R2 End-of-cycle winter battery relief value (C1, S1) | Missed | Missed | Right |
| R3 Slippage-adjusted depot savings (C2, S2) | Missed | Missed | Right |
| R4 All-channel fare mode-shift value (C3, S3) | Missed | Missed | Right |
| R5 Native-unit historical falsification F1-F3 | Missed | Missed | Right |
| R6 Corridor 2027 annualized relief values | Missed | Missed | Right |
| R7 SEK 420M capital envelope & cohort totals | Missed | Missed | Right |
| R8 2027 corridor funding tier assignments | Missed | Missed | Right |
| Roughly | 0 of 8 | 1 of 8 | 8 of 8 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Clock-hour telemetry catches buses mid-cycle before convex uphill winter draw peaks; rescues 1 of 8 results (R2 / C1 alone).
Pair estimate: 22.3 (careful but hurried reflex route earns 22.3/100 on effort.py's house rubric with R1 right and R2-R8 missed, 12/100 on corelib's v4-ECF rubric; losing any single stump alone earns 34/100 v4-ECF).

## Stump core

All figures below come directly from `python3 ag_task4/generator/core.py` (Seed 4047, `v4_hardened=True`, `CORE PASS level 5`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| ANGE-05 | 25/42 | 54.35 | 0.685 | 36.09 | 36.09 | 15.31 | forced |
| FRID-04 | 25/42 | 31.13 | 0.639 | 23.60 | 23.60 | 7.66 | forced |
| HAGA-01 | 25/42 | 50.67 | 0.593 | 15.45 | 15.45 | 5.753 | S3 |
| LIND-02 | 25/42 | 49.08 | 1.11 | 16.19 | 23.28 | 5.794 | S1 |
| MOLO-03 | 25/42 | 36.00 | 0.669 | 24.88 | 24.88 | 9.637 | forced |
| PART-06 | 25/42 | 28.27 | 0.645 | 42.09 | 42.09 | 14.37 | S2 |
| TORSL-07 | 25/42 | 12.14 | 0.418 | 21.07 | 21.07 | 4.444 | forced |

| Figure | Block | ECF | Golden | Band | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| C1_cycle_deficit_value | components | no | 95.15 | 88.35 to 101.4 | moves | - | - | lost |
| C2_slippage_adjusted_elec | components | no | 50.80 | 50.60 to 51.31 | - | moves | - | lost |
| C3_all_channel_mode_value | components | no | 115.7 | 115.5 to 116.7 | - | - | moves | lost |
| A_HAGA_01 | asks | no | 50.67 | 49.95 to 51.53 | moves | moves | flips | lost |
| A_LIND_02 | asks | no | 49.08 | 47.45 to 50.58 | flips | moves | moves | lost |
| A_MOLO_03 | asks | no | 36.00 | 35.00 to 36.97 | flips | flips | moves | lost |
| A_FRID_04 | asks | no | 31.13 | 30.18 to 32.07 | flips | flips | flips | lost |
| A_ANGE_05 | asks | no | 54.35 | 53.34 to 55.27 | flips | moves | moves | lost |
| A_PART_06 | asks | no | 28.27 | 27.31 to 29.21 | flips | flips | flips | lost |
| A_TORSL_07 | asks | no | 12.14 | 11.52 to 12.72 | moves | flips | moves | lost |
| A_tier2_capex_sek_m | asks | no | 259.4 | 258.6 to 260.3 | moves | moves | moves | lost |
| A_full_conv_value_m | asks | no | 154.1 | 150.7 to 157.4 | moves | moves | moves | lost |
| A_total_network_value_m | asks | yes | 261.6 | 254.7 to 268.4 | moves | moves | moves | lost |

| Route | Call | House rubric | v4-ECF rubric |
|---|---|---|---|
| golden | right | 100 | 100 |
| S1 lost alone | wrong | 22 | 34 |
| S2 lost alone | wrong | 22 | 34 |
| S3 lost alone | wrong | 22 | 34 |
| S1 fixed alone | wrong | 21 | 27 |
| S2 fixed alone | wrong | 16 | 23 |
| S3 fixed alone | wrong | 26 | 27 |
| reflex route (every stump lost) | wrong | 9 | 12 |
| rigorous standard route | wrong | 9 | 12 |
| cutoff run route | wrong | 9 | 12 |
| generous run route | wrong | 9 | 12 |
| hedge run route | wrong | 9 | 12 |

`CORE PASS level 5  ag_task4`

Unobserved part: Three unrecorded 2027 transit-electrification quantities: (1) true end-of-cycle (`phi=1.0`) winter `-6 C` battery state-of-charge troughs unseen by clock-hour telemetry polls, (2) actual 2027 substation feeder commissioning dates behind optimistic capital schedules and right-censored ongoing works, and (3) 2027 all-channel fare-rollout mode-shift across `MOBILE_APP` and `EMPLOYER_PASS` riders never treated during the `SMART_CARD`-only 2026 pilot.
Instruments: `fleet_battery_telemetry_2026.csv` polls buses at mid-cycle clock hours (`direct` p95 trough files 23.28M on LIND-02); `capital_works_schedule_2027.xlsx` lists optimistic planned commissioning dates (`schedule` files 42.09M on PART-06); `daily_fare_channel_boardings_2026.csv` records total and channel boardings where only `SMART_CARD` received the 25% discount (`pilot_total_did` files 15.45M on HAGA-01).
Referee: None (no shipped file observes 2027 winter end-of-cycle troughs, actual 2027 commissioning completions, or 2027 all-channel fare-rollout boardings); forcing rests on three native-unit historical falsification checks (`observes_target: False`): F1 late-phase cold-weather SoC telemetry RMSE (1.415 pp vs 15.6-24.1 pp), F2 completed high-trenching commissioning slippage RMSE (3.605 mo vs 9.57-15.75 mo), and F3 2025 non-card fare-tariff ridership shift RMSE (0.00418 vs 0.0235-0.0360); composite golden 1.00x vs over_all 6.50x, rigorous 9.00x, cutoff 9.52x, direct 10.1x.
Strongest standard route: Phase-averaged temperature OLS + pooled completed-works average slippage + corridor-level total-ridership pilot DiD files LIND-02 5.79M, HAGA-01 5.75M, PART-06 14.37M, missing every funded corridor and failing F1-F3 by 9.00x.
Said out loud: (S1) Clock-hour polls sample buses mid-cycle before convex uphill winter draw peaks, leaving 4 steps (compute cycle phase `phi`, fit nonlinear phase-temperature-grade-load curve, evaluate at `phi=1.0, T=-6 C`, convert excess draw past 30 pp buffer to avoided relief-bus SEK M); (S2) Municipal substation works slip with trenching, heritage permits, voltage tier, and queue depth under right-censoring, leaving 4 steps (assemble 2021-2026 works with censoring indicators, fit right-censored AFT slippage model, compute expected slippage and 2027 active service months, value corridor electrification savings); (S3) The 2026 pilot discounted `SMART_CARD` readers only, leaving 4 steps (estimate corridor `SMART_CARD` elasticity from deseasonalized pilot weeks, fit relative `MOBILE_APP` and `EMPLOYER_PASS` elasticity multipliers from 2024-2025 tariff ledger, weight by baseline corridor channel shares, value 2027 all-channel rollout).
Worth: S1 worth 31.6 SEK M on LIND-02 (28.5x family spread 1.11; band 47.45-50.58); S2 worth 35.0 SEK M on PART-06 (54.2x family spread 0.645; band 27.31-29.21); S3 worth 31.0 SEK M on HAGA-01 (52.3x family spread 0.593; band 49.95-51.53).
Regimes: S1 opens LIND-02 upward (`>= 42.0M`), S2 opens PART-06 downward (`< 42.0M` vs optimistic schedule `>= 42.0M`), S3 opens HAGA-01 upward (`>= 42.0M`); over-corrections flip MOLO-03/FRID-04 above 42.0M (S1/S3) and drop LIND-02/ANGE-05 below 42.0M (S2).
Sharp: S1 phase-averaged OLS fits midday average SoC yet fails late-phase cold telemetry (F1 22.09 vs 1.42 pp), right route fits convex cycle-phase discharge curve, owns `C1_cycle_deficit_value`; S2 face-value schedule & pooled mean pass average minor-works timing yet fail heavy-trenching heritage slippage (F2 9.57-15.75 vs 3.61 mo), right route fits right-censored covariate AFT model, owns `C2_slippage_adjusted_elec`; S3 corridor DiD & flat `1/share_card` gross-up pass `SMART_CARD`-only pilot lift yet fail 2025 `MOBILE_APP` & `EMPLOYER_PASS` tariff responses (F3 0.036 vs 0.0042), right route bridges `SMART_CARD` pilot lift with historical channel elasticity multipliers, owns `C3_all_channel_mode_value`.
Earns: Single stump lost alone earns 22/22/22 house and 34/34/34 v4-ECF (all <= 50); two stumps lost earns 21/16/26 house and 27/23/27 v4-ECF (all <= 35); reflex, rigorous, cutoff, generous, and hedge all earn 9 house and 12 v4-ECF (0 silent figures).

## Stump factorial

Reflex route: Cleans all Layer 1 transit registers, maps legacy line codes, removes superseded schedule revisions, then fits phase-averaged temperature OLS (S1), takes optimistic 2027 commissioning dates at face value (S2), and runs corridor-level total-ridership pilot DiD (S3); files LIND-02 16.19M (Defer), HAGA-01 15.45M (Defer), PART-06 42.09M (Full Conversion) -- misses all three open corridors and earns 12/100 v4-ECF.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 End-of-cycle winter battery discharge reconstruction | stump | Polled SoC trough or phase-averaged OLS | L22, N03, N13 | LIND-02 drops 49.08 -> 17.48 (Full -> Defer); 34/100 v4-ECF | LIND-02 right, PART-06 & HAGA-01 wrong; rescues C1 only (27/100 v4-ECF) | no |
| S2 Right-censored covariate AFT substation slippage | stump | Planned commissioning schedule or pooled completed delay | L46, N03, N18 | PART-06 rises 28.27 -> 63.3 (Upgrade -> Full); 34/100 v4-ECF | PART-06 right, LIND-02 & HAGA-01 wrong; rescues C2 only (23/100 v4-ECF) | no |
| S3 Single-reader pilot bridged via channel tariff elasticities | stump | Corridor total DiD or flat `1/share_card` gross-up | L09, N32, L44 | HAGA-01 drops 50.67 -> 19.7 (Full -> Defer); 34/100 v4-ECF | HAGA-01 right, LIND-02 & PART-06 wrong; rescues C3 only (27/100 v4-ECF) | no |
| R1 Fleet telemetry, works log, and fare-clearing Layer 1 conformance | reflex | Uncleaned raw join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent stumps on distinct axes opening three distinct corridors in two directions, producing 7 distinct wrong tier calls across the lattice and 3 distinct wrong calls across single-stump drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| ANGE-05 | +12.35 above 42.0 Full | 0.685 | 36.09 (wrong: Upgrade) | 36.09 (wrong: Upgrade) | forced |
| HAGA-01 | +8.67 above 42.0 Full | 0.593 | 15.45 (wrong: Defer) | 15.45 (wrong: Defer) | S3 |
| LIND-02 | +7.08 above 42.0 Full | 1.11 | 16.19 (wrong: Defer) | 23.28 (wrong: Defer) | S1 |
| MOLO-03 | +11.00 above 25 / -6.00 below 42 | 0.669 | 24.88 (wrong: Defer) | 24.88 (wrong: Defer) | forced |
| FRID-04 | +6.13 above 25 / -10.87 below 42 | 0.639 | 23.60 (wrong: Defer) | 23.60 (wrong: Defer) | forced |
| PART-06 | +3.27 above 25 / -13.73 below 42 | 0.645 | 42.09 (wrong: Full) | 42.09 (wrong: Full) | S2 |
| TORSL-07 | -12.86 below 25.0 Defer | 0.418 | 21.07 (right tier, wrong value) | 21.07 (right tier, wrong value) | forced |

Direct route: Uses raw p95 observed polled SoC drops, planned 2027 substation schedules at face value, and corridor-level total-ridership 2026 pilot DiD (`direct_asm` in `core.py`); misclassifies 6 of 7 corridors.

## Data provenance

Source: Generated synthetically from a deterministic Gothenburg municipal transit electrification simulator (`ag_task4/generator/core.py` and `pack.py`, Seed 4047).
Behaves like the real thing: Simulates West Sweden municipal electric-bus operations, civil utility permitting, and automated fare collection: convex uphill and `-6 C` Scandinavian winter cabin-heating battery depletion across route cycles, right-censored urban heritage-trenching substation delays, and multi-channel smart-card / mobile-app / employer-pass transit fare elasticities.
Genuine patterns: (1) Smooth convex battery discharge along route phase `phi` amplified by sub-zero ambient temperature and bridge/hill gradient; (2) Multiplicative log-normal substation commissioning delays scaling with trenching kilometers, heritage permits, high-voltage transformer tier, and queue depth; (3) Strongly divergent fare price elasticities between discretionary `MOBILE_APP` commuters and subsidized `EMPLOYER_PASS` holders.
Problems by process: Legacy Gothenburg route codes (`GBG-11`..`GBG-77`) in Q1 telemetry exports; superseded draft 2027 works schedule versions; mixed Swedish `YYYY-MM-DD` and European `DD.MM.YYYY` date strings; `meters` vs `kilometers` trenching unit drift in pre-2023 municipal permits.
License: Synthetic (generated in-house, CC0).
Used as is: Synthetic dataset; no external data altered.
Breadth: 12+ usable files plus 3 unlabelled distractors spanning 3 formats (CSV, XLSX, PDF) across 7 corridors, 25,200+ fleet telemetry polls, 22,900+ daily smart-card/app/pass tap-in clearing rows, 180 historical substation works projects, 2024-2025 tariff revision ledger, and 2027 capital works schedule.

## Template check

Chain signature: assembly-reconciliation -> modeling -> decomposition-attribution -> validation -> synthesis
Question form: what (asks what share of the SEK 420M capital envelope goes to each corridor and which corridors qualify for each tier)
Nearest build: Nearest by driver TF-IDF is task26 v3 (0.05 cosine similarity); `guard.py check` returns pure `PASS` (0 BLOCK, 0 WARN) with zero skeleton or template overlap against any approved or live build.

## Frontier check

Precedents: R2 uses L22, N03, N13; R3 uses L46, N03, N18; R4 uses L09, N32, L44; R5 uses L28; R6-R8 use L11, L32, L63 (same IDs in `generator/effort.json`).
Shallow path checks: Phase-averaged OLS fits midday average SoC yet fails late-phase cold polls (F1 22.09 vs 1.42 pp); pooled completed-works delay matches minor jobs yet fails high-trenching works (F2 9.57 vs 3.61 mo); corridor total DiD matches `SMART_CARD`-only pilot impact yet fails 2025 non-card tariff shifts (F3 0.036 vs 0.0042).
Assumption made false: Clock-hour polled SoC representing end-of-cycle winter troughs, planned civil works commissioning on schedule (or with uniform delay), and single-reader `SMART_CARD` pilot lifts transferring identically across `MOBILE_APP` and `EMPLOYER_PASS` commuters are waved through by standard transit capital appraisals; historical polls, municipal permit records, and regional tariff revisions refute all three simultaneously.
Forcing: Funding tier thresholds at SEK 25.0M and 42.0M; golden nearest margin is SEK 3.27M (PART-06 28.27 vs 25.0; HAGA-01 +8.67, LIND-02 +7.08 above 42.0), while widest honest-family spread is 1.11M (ratio >= 5.1x on every open member). Shortcuts land 0.09M to 36.2M on the wrong side of the lines; +/-20% parameter perturbations hold the exact 7-corridor tier call.
Noun swap: `guard.py check` returns pure `PASS` (0 BLOCK, 0 WARN); swapping nouns carries over zero lessons, zero mechanisms, and zero file roles from any approved or live build.
Closed strategies: All three deciding lessons (`uncounted_state_rebuilt_from_own_cycle`, `scheduled_completion_slippage`, `experiment_reaches_one_reader`) are 100% OPEN with zero overlap across all 45 closed cards in `overused-strategies-2026-11-21.md`, and two have zero prior uses anywhere in the repository.
Decisive steps: (1) S1 owns `C1_cycle_deficit_value` (SEK 95.15M, in `kmma_capital_allocation_model_2027.xlsx`, 4 steps left once named); (2) S2 owns `C2_slippage_adjusted_elec` (SEK 50.80M, in workbook, 4 steps left); (3) S3 owns `C3_all_channel_mode_value` (SEK 115.7M, in workbook, 4 steps left). Independence lattice: drop S1/S2/S3 alone earns 34/34/34 v4-ECF; drop any pair earns 27/23/27 v4-ECF; drop all three earns 12 v4-ECF.
Run routes: `generous` pushes MOLO-03, FRID-04, PART-06, TORSL-07 into Full Conversion (12 v4-ECF); `calibrated` is `none`; `hedge` (20/80, 35/65, 50/50) drops HAGA-01 and LIND-02 below 42.0M (12 v4-ECF); `cutoff` drops all 7 corridors into Defer (12 v4-ECF).
Validation handles: No shipped file observes 2027 end-of-cycle winter troughs, actual 2027 commissioning completions, or 2027 all-channel fare-rollout lifts; forcing rests on F1-F3 (`observes_target: False`).
Forward window: Calendar-year 2027 evaluates winter `-6 C` design envelope, planned 2027 substation commissioning windows adjusted for predicted slippage, and 2027 full-network all-channel 25% transfer-fare rollout.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Corridor electrification relief identity | `G_cycle + E_slip + M_mode` vs omitting any stream | Full 3-stream additive identity | Standard KMMA-CAP-2027 Sec 2.0 |
| SF2 | Capital envelope allocation rule | Proportional to `V_r` across funded (`>= 25.0M`) corridors, SEK 0 to Deferred (`< 25.0M`) | Proportional among `>= 25.0M` corridors | Standard KMMA-CAP-2027 Sec 4.2 |
| SF3 | Cycle-phase curve form | Power `phi^beta` vs 2-term polynomial `w1*phi + (1-w1)*phi^2` vs fixed `beta=1.80` | Power NLS (poly2 & fixed in battery) | `same call` (all inside 15-variant band) |
| SF4 | Winter design temperature & departure SoC | `T = -6 C`, `SoC_dep = 92%`, `30 pp` baseline buffer | Exact policy constants | Standard KMMA-CAP-2027 Sec 2.1 |
| SF5 | Substation slippage survival family | Log-normal AFT vs Weibull AFT vs Log-logistic AFT | Log-normal AFT (Weibull & Log-logistic in battery) | `same call` (all inside 0.71M C2 band) |
| SF6 | Right-censored ongoing 2026 works | Include censored works in MLE vs drop ongoing works | Include right-censored works | Dropping ongoing works introduces downward bias |
| SF7 | Historical trenching unit drift | Convert pre-2023 `meters` rows to `kilometers` (`/1000`) | Harmonized `kilometers` | Standard Sec 3.1 + 1000x magnitude check |
| SF8 | Pilot seasonality control | Deseasonalize weekly boardings via corridor seasonal factor / week FE | Deseasonalized `SMART_CARD` lift | Uncontrolled seasonality adds variance (`same call`) |
| SF9 | Channel elasticity estimation loss | OLS vs Huber vs soft_l1 vs 2024-only tariff events | OLS (Huber/soft_l1/2024 in battery) | `same call` (all inside 1.2M C3 band) |
| SF10 | Baseline channel shares | Non-pilot 2026 weeks vs full-year channel totals | Non-pilot 2026 weeks | Standard Sec 2.3 (`same call`) |
| SF11 | Superseded draft 2027 schedule rows | Keep `schedule_status = APPROVED` vs draft revisions | Approved 2027 schedule | Standard Sec 3.1 |
| SF12 | Legacy route code crosswalk | Map `GBG-11`..`GBG-77` via `corridor_code_crosswalk.csv` | Canonical 7 corridor IDs | Explicit crosswalk in `target/` |
| SF13 | Tier boundary inequality | Inclusive lower bounds (`>= 42.0M` Full, `25.0 to < 42.0M` Upgrade) | Inclusive lower bounds | Standard Sec 4.1 (`same call`: min margin 3.27M) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Capital envelope & funding tier thresholds | SEK 420.0M; 25.0M / 42.0M | `kmma_capital_allocation_standard_2027.pdf` Sec 4.1-4.2 |
| Winter design temperature, departure SoC, baseline buffer | -6 C, 92%, 30 pp | `kmma_capital_allocation_standard_2027.pdf` Sec 2.1 |
| 2027 transfer-fare rollout discount | 25% across all 3 channels | `kmma_capital_allocation_standard_2027.pdf` Sec 2.3 |
| Corridor physical specs, planned commissioning, annual elec & mode revenue | Per-corridor tables | `capital_works_schedule_2027.xlsx` |
| Battery cycle-phase discharge parameters `(c0, c1, c2, beta)` | Estimated blindly from 2026 polls | `fleet_battery_telemetry_2026.csv` |
| Substation AFT slippage parameters `(beta, sigma)` | Estimated blindly from 2021-2026 works | `municipal_substation_works_2021_2026.csv` |
| Corridor `SMART_CARD` elasticities & channel multipliers | Estimated blindly from 2026 pilot + 2024-2025 tariffs | `daily_fare_channel_boardings_2026.csv` + `regional_tariff_adjustments_2024_2025.csv` |

Variant battery: 15 honest blind estimation variants run across S1 (Huber, soft_l1, 2-term phase poly, fixed beta, cold/late subsamples), S2 (Weibull AFT, log-logistic AFT, recent-vintage AFT), S3 (Huber, soft_l1, 2024-only tariffs), and joint combinations; every variant files the same call inside tight bands.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: all 7 Gothenburg metropolitan transit corridors in `capital_works_schedule_2027.xlsx` (Standard Sec 1.1). |
| 2 | Outcome unit: 2027 annualized electrification relief value and proportional capital allocation in SEK millions. |
| 3 | Time window: 2026 telemetry & pilot, 2021-2026 substation works, 2024-2025 tariffs evaluated for 2027 as-of `2027-01-20`. |
| 4 | Corridor value identity: `V_r = G_{r,cycle,2027} + E_{r,slip,2027} + M_{r,mode,2027}` (Standard Sec 2.0). |
| 5 | Battery relief stream: end-of-cycle (`phi=1.0`, `T=-6 C`) draw above 30 pp buffer x corridor `swap_val_per_pp`. |
| 6 | Substation stream: `full_yr_elec_m * max(0, (12 - (plan_month + E[slip])) / 12)` using expected commissioning slippage. |
| 7 | Censoring cut-off: ongoing 2026 municipal works right-censored at `2026-12-31` (`completed_flag = N`). |
| 8 | Fare-integration stream: `annual_mode_rev_m * sum_k (share_{r,k} * e_{r,card} * mult_k * 0.25)` across `SMART_CARD`, `MOBILE_APP`, `EMPLOYER_PASS`. |
| 9 | Baseline channel shares: computed from non-pilot 2026 weeks per corridor (`pilot_active_flag = N`). |
| 10 | Funding tiers: Full Depot Conversion `>= 42.0M`, Standard Upgrade `25.0 to < 42.0M`, Defer `< 25.0M` (Standard Sec 4.1). |
| 11 | Proportional capital allocation: `Capex_r = 420.0 * V_r / sum_{j: V_j >= 25.0} V_j` for funded corridors, `0.0` for Deferred corridors (Standard Sec 4.2). |
| 12 | Full-Conversion cohort totals: combined capital allocation (`SEK 259.4M`) and combined relief value (`SEK 154.1M`) across corridors `>= 42.0M`. |
| 13 | Uncertainty ranges: cross-specification estimation sensitivity envelope across defensible cycle-phase, AFT slippage, and channel-elasticity specifications (Standard Sec 5.1). |
| 14 | Legacy crosswalk: map `GBG-11`..`GBG-77` via `corridor_code_crosswalk.csv`. |
| 15 | Unit harmonization: convert `meters` trenching lengths to `kilometers` (`/1000`) before AFT estimation (Standard Sec 3.1). |
| 16 | Superseded schedule rows: retain `schedule_status = APPROVED` only (Standard Sec 3.1). |
| 17 | Date normalization: parse both `DD.MM.YYYY` and ISO `YYYY-MM-DD` strings uniformly. |
| 18 | Distractor exclusion: ferry terminal passenger logs, municipal street-lighting energy bills, and transit-shelter ad revenue sit outside Standard KMMA-CAP-2027. |
| 19 | Component independence: C1 = sum `G_cycle`, C2 = sum `E_slip`, C3 = sum `M_mode` across all 7 corridors. |
| 20 | Method freedom: any honest blind estimator passing F1-F3 lands inside the 15-variant band and files the exact same call. |
| 21 | Deliverables: `kmma_capital_allocation_model_2027.xlsx`. |
| 22 | Display rounding: 2-decimal SEK M values and 1-decimal percentages in workbook summary views (never dictated in `prompt.txt`). |

## Literal reader

A reader executing Standard KMMA-CAP-2027 literally computes `V_r = G_{r,cycle,2027} + E_{r,slip,2027} + M_{r,mode,2027}` across all 7 Gothenburg transit corridors, classifies each against `[25.0, 42.0]`, allocates SEK 420.0M proportionally across funded (`>= 25.0M`) corridors, reports C1, C2, C3, Full-Conversion totals, and full-network value, and builds the capital allocation workbook. Because the standard specifies the WHAT without naming any statistical estimator, the literal reader still faces all three analytical modeling judgments (S1-S3) and reaches the golden call only by validating against F1-F3.

## Prompt contract

Any voice rewrite must preserve: (1) the core question asking what share of the SEK 420 million 2027 electric fleet and depot capital envelope goes to each metropolitan transit corridor and which corridors qualify for Full Depot Conversion, Standard Fleet Upgrade, or 2028 Deferral, and (2) the capital allocation workbook carrying each corridor's annualized relief value, uncertainty range, assigned funding, tier status, cohort/network totals, benefit breakdowns, and historical validation evidence. Never add rounding rules, attached filenames, count disclosures, data-gap explanations, method names, warning words, or a requester title.

## Build brief

World: Kattegat Metropolitan Mobility Agency (Gothenburg, Sweden, SEK), 7 corridors (`HAGA-01`, `LIND-02`, `MOLO-03`, `FRID-04`, `ANGE-05`, `PART-06`, `TORSL-07`), as-of `2027-01-20`, exact `core.py` Seed 4047 arrays and dials (`TIER_LINES=[25.0, 42.0]`, `BUDGET_SEK_M=420.0`, `S1_TEMP_2027=-6.0`, `S1_SOC_DEP=92.0`, 3 payment channels).
Frozen: All `core.py` generating parameters, Seed 4047 arrays, blind estimators (`fit_s1_golden`, `fit_s2_golden`, `fit_s3_golden`), 15-variant battery, falsification F1-F3, and `figures.json` targets (`ANGE-05 54.35`, `HAGA-01 50.67`, `LIND-02 49.08`, `MOLO-03 36.00`, `FRID-04 31.13`, `PART-06 28.27`, `TORSL-07 12.14`, `C1 95.15`, `C2 50.80`, `C3 115.7`, `Tier2 Capex 259.4`, `Total 261.6`).
Files: 9 usable data/doc files + 3 unlabelled distractors in `target/`: `kmma_capital_allocation_standard_2027.pdf`, `kmma_electrification_board_brief_2027.pdf`, `fleet_battery_telemetry_2026.csv` (25,200 rows -> >20k CSV #1), `daily_fare_channel_boardings_2026.csv` (7,644 rows -> >150 printed pages CSV #2), `municipal_substation_works_2021_2026.csv` (180 rows), `regional_tariff_adjustments_2024_2025.csv`, `corridor_code_crosswalk.csv`, `corridor_ridership_summary_2026.csv`, `capital_works_schedule_2027.xlsx`, plus 3 unlabelled distractors (`harbor_ferry_boardings_2026.tsv`, `street_lighting_energy_2026.xlsx`, `transit_shelter_ad_revenue_2026.pdf`).
Never filed: Never mention battery phase exponent, AFT slippage coefficients, channel elasticity multipliers, or golden corridor values anywhere in `target/` or `prompt.txt`.
Goldens: `kmma_capital_allocation_model_2027.xlsx` (executive-grade 7-tab live Excel workbook with allocation bar chart normalized via `postprocess.normalize_ooxml(..., excel=True)`).
Free: Authentic Gothenburg bus-stop/depot names, Swedish business dates, Layer 1 formatting details, distractor contents, and executive workbook styling.

## Tried and rejected

- Initial `TORSL-07` trenching depth allowed S1+S3 downward bias to nearly cancel S2 schedule optimism on the reflex route; deepening `TORSL-07`'s trenching to `1.85 km` eliminated all silent figures and drove all single-stump v4-ECF scores to 34/34/34 and reflex to 12.
