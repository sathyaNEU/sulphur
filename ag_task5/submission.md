# ag_task5: Tasman Rail Operations Control 2027 Desk Overrun Classification

## Tags

**Domain:** Engineering and Physical Sciences, Human Factors & Ergonomics (workload, fatigue, and shift analysis).
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

**Assign BEND-LIN, BALL-COR, and GIPP-REG to Console Split & Roster Redesign, MEL-EAST, GEEL-COR, and MEL-WEST to Targeted Roster Stagger, and ALBU-FRT to Routine Monitoring under the 2027 Victorian timetable.** This rejects both the face-value SCADA / home-desk / static-handover reading and the flat mean-ping / equal-split / shift-length standard reading, which place metropolitan desks into Console Split while dropping all three genuinely overloaded regional desks below the split hurdle.

## Supplementary Questions

### tasman_control_fatigue_summary_2027.csv

Seven rows, one per Victorian train-control desk sorted descending by 2027 human overrun rate, reporting each desk's operating-window rates (C1, C2, C3), combined 2027 overrun rate with honest band, annual overrun volume, and VRSN-14 intervention tier.

1. Assigned 2027 intervention tier, combined human overrun rate past 15.0 s per 1,000 active dispatch hours (honest band in parentheses), and annual overrun volume by control desk:
   a. BEND-LIN (Bendigo Regional & Echuca Line Control): 24.84 per 1,000 hrs (band 23.25 to 25.60), 188.8 annual overruns, Console Split & Roster Redesign.
   b. BALL-COR (Ballarat Corridor & Ararat Freight Control): 23.51 per 1,000 hrs (band 20.28 to 24.23), 169.3 annual overruns, Console Split & Roster Redesign.
   c. GIPP-REG (Gippsland Regional & Bairnsdale Line Control): 21.27 per 1,000 hrs (band 19.98 to 22.99), 157.4 annual overruns, Console Split & Roster Redesign.
   d. MEL-EAST (Melbourne Eastern Suburban & Box Hill Control): 15.06 per 1,000 hrs (band 14.07 to 16.07), 156.6 annual overruns, Targeted Roster Stagger.
   e. GEEL-COR (Geelong Interurban & Warrnambool Control): 13.56 per 1,000 hrs (band 12.78 to 14.38), 111.2 annual overruns, Targeted Roster Stagger.
   f. MEL-WEST (Melbourne Western Suburban & Sunshine Control): 12.06 per 1,000 hrs (band 11.37 to 14.80), 118.2 annual overruns, Targeted Roster Stagger.
   g. ALBU-FRT (Albury-Wodonga Interstate Freight Control): 4.59 per 1,000 hrs (band 4.33 to 5.02), 36.7 annual overruns, Routine Monitoring.

### tasman_control_fatigue_reconciliation_2027.xlsx

Opening sheet `Executive_Summary` states the seven-desk tiering call and portfolio totals with live formulas linked to `Desk_Attribution_2027`, `S1_SCADA_Deconvolution`, `S2_Night_Amalgamation`, `S3_Handover_Rotation`, `Validation_Falsification`, and `Sensitivity_Variants`.

2. Corridor breakout across the three independent operating windows (per 1,000 active dispatch hours; primary-step bands BEND-LIN C1 16.27 to 17.61, BALL-COR C2 13.02 to 15.40, GIPP-REG C3 16.08 to 18.02):
   a. BEND-LIN: C1 steady single-desk 17.09, C2 night amalgamation 1.61, C3 post-handover rotation 6.14 per 1,000 hrs.
   b. BALL-COR: C1 steady single-desk 3.04, C2 night amalgamation 15.01, C3 post-handover rotation 5.46 per 1,000 hrs.
   c. GIPP-REG: C1 steady single-desk 3.64, C2 night amalgamation 1.08, C3 post-handover rotation 16.55 per 1,000 hrs.
   d. MEL-EAST: C1 steady single-desk 10.76, C2 night amalgamation 1.05, C3 post-handover rotation 3.25 per 1,000 hrs.
   e. GEEL-COR: C1 steady single-desk 7.92, C2 night amalgamation 1.65, C3 post-handover rotation 3.99 per 1,000 hrs.
   f. MEL-WEST: C1 steady single-desk 9.26, C2 night amalgamation 0.14, C3 post-handover rotation 2.66 per 1,000 hrs.
   g. ALBU-FRT: C1 steady single-desk 1.44, C2 night amalgamation 1.43, C3 post-handover rotation 1.71 per 1,000 hrs.
3. Console Split group and full-network 2027 totals (honest band in parentheses):
   a. Console Split group unweighted mean rate: 23.20 per 1,000 hrs (21.75 to 23.72), 515.4 annual overruns (483.4 to 526.9).
   b. Full-network hours-weighted rate: 16.01 per 1,000 hrs (15.30 to 16.40), 938.1 total annual overruns (896.7 to 961.0) across 58.60 thousand active hours.

## Step-by-Step

Independent step 1: Steady single-desk 2027 human overrun rate (C1)

1. Conform `scada_alarm_acknowledgements_2026.csv` (28,000 rows, mapping 7,055 Q1 legacy `VL-` codes via `desk_code_crosswalk.csv`), convert 130 Q1 `ms` pings in `scada_gateway_diagnostics_2026.json` (`1,560` pings), apply the Week 28 Geelong gateway cutover in `console_topology_amalgamations_2026.xlsx`, and drop 3 `DRAFT_REV1` rows in `timetable_2027_roster_plan.xlsx` plus the three non-signalling distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
2. Fit each gateway's convex M/M/1 queueing latency curve on `scada_gateway_diagnostics_2026.json` (`GW-METRO-1`: `a = 0.464 s`, `b = 2.879 s`, `c = 0.830`; `GW-REG-WEST`: `a = 0.284 s`, `b = 0.555 s`, `c = 0.591`) and subtract burst-load latency from recorded timestamps.
3. Reject raw SCADA times (`F1 = 4.249 s`) and flat mean-ping subtraction (`F1 = 2.761 s`, which inflates MEL-EAST to 41.83 and MEL-WEST to 37.91); fit right-censored log-normal MLE on `GW-REG-WEST` where `AUTO_SUPPRESS` clips at `12.0 s` (BEND-LIN `mu = 2.137`, `sigma = 0.444`, `P(> 15 s) = 9.94%`), matching 770 onboard triggers in `locomotive_atp_triggers_2026.csv` to `F1 = 0.983 s`.
4. Result: Steady single-desk 2027 human overrun rates (C1) are **BEND-LIN 17.09** (band 16.27 to 17.61), MEL-EAST 10.76, MEL-WEST 9.26, GEEL-COR 7.92, GIPP-REG 3.64, BALL-COR 3.04, and ALBU-FRT 1.44 per 1,000 active hours.

Independent step 2: Amalgamated night-console 2027 human overrun rate (C2)

1. Join all 960 combined wing-console overnight shift blocks in `night_console_amalgamation_log_2026.csv` to the varying 2-desk and 3-desk pairing templates in `console_topology_amalgamations_2026.xlsx`, and read the 52 approved 2027 paired night blocks from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit the joint cognitive-load Poisson MLE `mu_pool = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10`, recovering super-additive overload `kappa = 0.0619` and BALL-COR marginal intensity `lambda = 0.540`.
3. Reject home-desk attribution (`F2 = 1.918 overruns/block`) and equal `1 / k` splitting (`F2 = 1.261`, which lowers BALL-COR C2 to 8.25); the joint-load inversion matches 3-desk and Ballarat templates to `F2 = 0.075 overruns/block`.
4. Result: Amalgamated night-console 2027 human overrun rates (C2) are **BALL-COR 15.01** (band 13.02 to 15.40), GEEL-COR 1.65, BEND-LIN 1.61, ALBU-FRT 1.43, GIPP-REG 1.08, MEL-EAST 1.05, and MEL-WEST 0.14 per 1,000 active hours.

Independent step 3: Post-handover circadian-rotation 2027 human overrun rate (C3)

1. Conform `roster_shift_chains_2026.csv` (16,800 operator transitions, mapping 4,144 Q1 legacy `VL-` codes via `desk_code_crosswalk.csv`) and pull each desk's approved 2027 rotation and cross-desk swap shares from `timetable_2027_roster_plan.xlsx`.
2. Fit desk-specific logistic models over `is_backward`, `is_swap`, `is_backward * is_swap`, and `shift_length_hr - 8.0` (GIPP-REG intercept `-4.397`, backward `1.633`, swap `1.677`, interaction `-0.557`).
3. Reject static 2026 handover rates (`F3 = 6.701 pp`) and shift-length OLS (`F3 = 6.697 pp`, which drops GIPP-REG C3 to 6.23); the four-cell logit matches observed rotation-by-swap rates to `F3 = 0.055 pp`.
4. Result: Post-handover circadian-rotation 2027 human overrun rates (C3) are **GIPP-REG 16.55** (band 16.08 to 18.02), BEND-LIN 6.14, BALL-COR 5.46, GEEL-COR 3.99, MEL-EAST 3.25, MEL-WEST 2.66, and ALBU-FRT 1.71 per 1,000 active hours.

Combine

1. Sum the three mutually exclusive operating windows (`C1 + C2 + C3`) per desk and multiply by approved 2027 active dispatch hours (58.60 thousand total) to get Full-Network Hours-Weighted Rate 16.01 per 1,000 hrs (938.1 total annual overruns) and Console Split mean 23.20 per 1,000 hrs (515.4 overruns).
2. Under VRSN-14 thresholds (11.0 and 18.0), BEND-LIN (24.84), BALL-COR (23.51), and GIPP-REG (21.27) fall in Console Split & Roster Redesign, MEL-EAST (15.06), GEEL-COR (13.56), and MEL-WEST (12.06) in Targeted Roster Stagger, and ALBU-FRT (4.59) in Routine Monitoring (minimum boundary clearance 1.06).
3. Each step independently flips its own desk: dropping Independent step 1 alone drops BEND-LIN to 7.75 (Routine) while pushing metro desks past 18.0; dropping Independent step 2 alone drops BALL-COR to 16.75 (Targeted Roster Stagger); dropping Independent step 3 alone drops GIPP-REG to 10.95 (Routine). All 26 blind variants and all 6 +/-10% stream perturbations keep the exact seven-desk classification, with composite falsification error 1.00 times versus 46.87 times (rigorous) and 50.32 times (direct).

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Log-logistic right-censored tail on `GW-REG-WEST` (`V06_s1_loglog_tail`): BEND-LIN C1 17.39, full-network rate 16.05 (940.3 overruns), same seven-desk call.
2. ATP-anchored empirical Bayes tail blend (`V08_s1_atp_blend`): BEND-LIN C1 16.49, full-network rate 15.93 (933.5 overruns), same seven-desk call.
3. Negative-binomial overdispersed night-console MLE (`V09_s2_negbin`): BALL-COR C2 15.00, full-network rate 16.01 (938.1 overruns), same seven-desk call.
4. Cooperative Shapley night-console overload attribution (`V14_s2_shapley`): BALL-COR C2 13.42, full-network rate 15.82 (927.3 overruns), same seven-desk call.
5. Complementary log-log four-cell handover GLM (`V17_s3_cloglog`): GIPP-REG C3 16.55, full-network rate 16.00 (937.8 overruns), same seven-desk call.
6. Joint robust specification (`V24_joint_b`, power-law queue + Shapley night + additive logit): full-network rate 15.90 (931.9 overruns), Console Split mean 22.75, same seven-desk call.

Tempting wrong approaches:
1. Flat mean-ping subtraction, equal `1 / k` night splitting, and shift-length OLS (`rigorous` route): full-network rate 21.81 (1278.1 overruns), misclassifying six of seven desks (MEL-EAST 41.83, MEL-WEST 37.91, GEEL-COR 21.66 in Split; BEND-LIN 6.50, BALL-COR 13.79, GIPP-REG 12.31 below 18.0); ruled out by 2026 native-unit checks (`F1 = 2.761 s` vs `0.983 s`, `F2 = 1.261` vs `0.075`, `F3 = 6.697 pp` vs `0.055 pp`, composite `46.87 times`).
2. Face-value SCADA timestamps, home-desk night attribution, and static 2026 handover rates (`direct` route): full-network rate 38.86 (2277.2 overruns), misclassifying six of seven desks (MEL-EAST 87.29, MEL-WEST 80.75, GEEL-COR 39.56 in Split; BEND-LIN 4.74, BALL-COR 11.82, GIPP-REG 11.66 below 18.0); ruled out by onboard ATP and 2026 operational checks (`F1 = 4.249 s`, `F2 = 1.918`, `F3 = 6.701 pp`, composite `50.32 times`).
