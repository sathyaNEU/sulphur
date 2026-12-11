# task6: Tasman Precision Instruments Ltd. 2027 New Zealand Regional Sensor-Network Quality-Failure Loss Triage (Architecture 14)

## Stump core

CORE PASS level 5  task6 architecture 14 (seed 61401)

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| AKL-01 | 403.432 | 459.5 | 28.4 | 324.3 | 381.7 | 324.3 | S1 |
| CHC-03 | 403.432 | 298.2 | 19.3 | 432.5 | 527.3 | 432.5 | forced |
| DUD-06 | 403.432 | 304.9 | 14.9 | 389.4 | 389.2 | 389.4 | forced |
| HLZ-04 | 403.432 | 434.3 | 14.6 | 270.4 | 320.8 | 270.4 | S3 |
| NPE-07 | 403.432 | 372.6 | 17.5 | 346.5 | 365.7 | 346.5 | forced |
| TRG-05 | 403.432 | 311.6 | 29.1 | 458.3 | 477.0 | 458.3 | forced |
| WLG-02 | 403.432 | 448.4 | 19.9 | 258.0 | 285.8 | 258.0 | S2 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_AKL-01 | Step1 | 303.0 | 287.7 to 309.6 | moves | - | - | lost |
| S1_CHC-03 | Step1 | 25.08 | 8.43 to 29.32 | moves | - | - | lost |
| S1_NPE-07 | Step1 | 166.2 | 147.5 to 173.7 | moves | - | - | lost |
| S2_WLG-02 | Step2 | 301.6 | 294.8 to 313.5 | - | moves | - | lost |
| S2_TRG-05 | Step2 | 56.21 | 23.23 to 63.58 | - | moves | - | lost |
| S2_NPE-07 | Step2 | 121.2 | 112.7 to 137.8 | - | moves | - | lost |
| S3_HLZ-04 | Step3 | 345.6 | 342.6 to 360.8 | - | - | moves | lost |
| S3_DUD-06 | Step3 | 215.3 | 210.1 to 225.8 | - | - | moves | lost |
| S3_NPE-07 | Step3 | 187.1 | 185.4 to 193.4 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (AKL-01, WLG-02, HLZ-04; runner-up NPE-07) | 100 |
| Step1 lost alone | wrong (CHC-03, HLZ-04, WLG-02) | 60 |
| Step2 lost alone | wrong (AKL-01, HLZ-04, TRG-05) | 60 |
| Step3 lost alone | wrong (AKL-01, DUD-06, WLG-02) | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong (CHC-03, DUD-06, TRG-05) | 10 |
| rigorous standard route | wrong (CHC-03, DUD-06, TRG-05) | 10 |
| calibrated run route | wrong (CHC-03, DUD-06, TRG-05) | 18 |
| cutoff run route | wrong (TRG-05 only) | 10 |
| generous run route | wrong (CHC-03, NPE-07, TRG-05) | 10 |
| hedge run route | wrong (CHC-03, TRG-05) | 10 |

Unobserved part: Each of Tasman Precision Instruments Ltd.'s seven New Zealand regional sensor networks has an unobserved 2027 expected quality-failure loss per 100 active rigs (NZD thousand) summing three disjoint missing-data, censoring, and measurement-error distributions that no file directly records: (1) unanchored latent major repair-severity tail exceedance above NZD 100 thousand per 1,000 service incidents (never observed unanchored because every assessment opens with one of three randomized reference bands that pulls log severity and compresses within-arm dispersion by 1 - gamma_g); (2) true between-calibration out-of-tolerance operating-day rate above +/- 4.0 mV per 1,000 active rig-days under the approved 2027 calibration cadences (never observed in the reset log, which records only reset dates without as-found errors, while daily telemetry mixes large shared region-day load, permanent rig baselines, and zero-mean per-cycle random drift rates); and (3) true post-commissioning severe-fault prevalence per 1,000 commissioned modules (nearly half of verification audits are unobserved with opposite-signed non-ignorable outcome selection across regional networks).

Instruments: (1) `field_severity_brackets_2024_2026.csv` joined to `field_assessment_dispatch_2024_2026.csv` observes 42,000 bracketed repair assessments across three randomized opening reference bands (NZD 20k, 52k, 155k); blind spot is that neither pooled arms nor any single arm is unbiased (raw >100k exceedance files AKL-01 197 vs true 303 and CHC-03 127 vs true 25, while arm-fixed-effect interval MLE crashes AKL-01 to 32.3 by omitting 1/(1 - gamma_g) variance decompression). (2) `daily_rig_telemetry_2024_2026.csv` (231,000 rig-day rows across 308 rigs) joined to `calibration_reset_log_2024_2026.csv` observes daily millivolt readings and reset dates without as-found errors; blind spot is that raw correlation of Y with elapsed days is <= 0.016, two-way fixed effects average zero-mean per-cycle drift to ~0.00 (max |mu| = 0.011 mV/day), per-rig random slopes attenuate by sqrt(cycles) (WLG-02 47.3 vs 301.6), and unshrunk per-cycle OLS explodes noisy TRG-05 (254.0 vs 56.2). (3) `commissioning_verification_2024_2026.csv` (84,000 modules, ~48% missing) joined to `outreach_contact_attempts_2024_2026.csv` (4 exogenous contact retry tiers) observes returned outcomes only; blind spot is opposite-signed outcome selection across networks (mean national rho ~ 0, pooled corr(Y, Z | R=1) = -0.057), so MAR IPW/AIPW with covariates and outreach tiers moves HLZ-04 down to 156.0 (vs 345.6) and DUD-06 up to 387.7 (vs 215.3).

Referee: Chronological 2024-2025 -> 2026 three-part native archive falsification suite (observes zero 2027 targets): F1 held-out 2026 Arm-H (NZD 155k) 6-bracket proportion RMSE predicted from Arms L and M in 2024-2025 (golden 1.53 pp vs direct 28.25, pooled interval MLE 28.27, arm-FE 31.28, mean-only one-fact 10.50, over-correction 22.00 pp); F2 held-out 2026 peer-adjusted reset-day excess RMS jump in mV across all seven networks (golden 0.648 mV vs direct raw 1.708, TWFE mean 3.118, per-rig REML 1.911, unshrunk per-cycle 1.182, over-correction 1.830 mV); F3 held-out 2026 cross-tier observed fault-rate shift P(Y=1|R=1,Tier 4) - P(Y=1|R=1,Tier 1) in percentage points (golden 2.47 pp vs complete-case 16.58, MAR AIPW 16.58, pooled national rho 13.96, over-correction 23.50 pp). Composite error ratio (golden = 1.00): direct 9.29x, rigorous 9.29x, armFE+perRig+MAR 10.05x, pool+TWFE+MAR 10.02x, one-fact all 4.79x, over-correction all 8.92x.

Strongest standard route: On AKL-01, pooled interval-censored LogNormal MLE files 196.7 (arm-FE interval MLE files 32.3, dropping AKL-01 total to 324.3 or 188.8; refuted by F1 28.27 to 31.28 vs 1.53 pp on `field_severity_brackets_2024_2026.csv` and `field_assessment_dispatch_2024_2026.csv`). On WLG-02, raw peer-demeaned exceedance files 122.0 (per-rig REML files 47.3, TWFE mean files 0.0, dropping WLG-02 total to 258.0 or below; refuted by F2 1.708 to 3.118 vs 0.648 mV on `daily_rig_telemetry_2024_2026.csv` and `calibration_reset_log_2024_2026.csv`). On HLZ-04, doubly robust MAR AIPW(X, Z) files 156.0 (AIPW(X) 185, complete-case 225.4, dropping HLZ-04 total to 270.4; refuted by F3 16.58 vs 2.47 pp on `commissioning_verification_2024_2026.csv` and `outreach_contact_attempts_2024_2026.csv`).

Said out loud: S1: "Field repair assessments recorded in fixed dollar brackets after randomized assignment to three opening reference bands are pulled toward the opening band and have within-arm log-SD compressed by one minus the anchoring pull" (4 dependent steps still left: join dispatch protocol arms, build 3x6 contingency counts, jointly estimate network-specific mu_g, sigma_g, gamma_g decompressing both mean and SD, evaluate tail > NZD 100k; debiasing mean alone without variance decompression keeps 0% of Step 1 and drops AKL-01). S2: "Continuous daily sensor telemetry mixes shared daily load, rig baselines, and zero-mean per-cycle random drift rates that reset on calibration dates logged without as-found errors" (4 dependent steps still left: join reset dates, peer-demean within region-day, fit per-cycle slopes and sampling variances, subtract daily-noise variance via EB/REML/MoM and integrate over 2027 cadence; unshrunk per-cycle OLS explodes TRG-05 into Top 3). S3: "Nearly half of commissioning verification outcomes are missing with opposite-signed outcome-dependent selection across regional networks, identified by exogenous 4-tier outreach retries" (4 dependent steps still left: join outreach contact tiers, verify covariate balance and per-network monotonic tier slopes, fit per-network MNAR selection MLE, marginalize over full commissioned population; pooled national rho cancels to +0.085 and keeps 0% of Step 3).

Worth: S1 on AKL-01 worth 106.3 NZD k (3.7x honest family spread 28.4; Step 1 band 287.7 to 309.6); S2 on WLG-02 worth 125.7 NZD k (6.3x spread 19.9; Step 2 band 294.8 to 313.5); S3 on HLZ-04 worth 123.2 NZD k (8.4x spread 14.6; Step 3 band 342.6 to 360.8). All 1,728 Cartesian valid-family crosses yield 0 flips, worst Top-3 vs #4 gap NZD 51.11k, worst #4 vs #5 gap NZD 48.36k, nearest margin/dev 3.06x (AKL-01).

Regimes: Second stump structure across all seven networks (all three mechanisms run across all seven networks at different intensities rather than in deciding units alone; NPE-07 guards over-correction on every step while AKL-01/CHC-03, WLG-02/TRG-05, and HLZ-04/DUD-06 sit on opposite directions of each mechanism).

Sharp: S1: What=unanchored repair-severity tail exceedance > NZD 100k; Default=pooled or arm-FE interval-censored MLE; Refutation=F1 held-out Arm-H 6-bracket RMSE (28.27-31.28 vs 1.53 pp); Route=joint 3-arm anchoring mean-and-SD decompression; Margin=3.7x. S2: When=between-calibration drift exceedance > +/-4.0 mV under 2027 cadence; Default=raw peer-demeaned exceedance, TWFE mean slope, or per-rig REML; Refutation=F2 held-out 2026 reset-day excess RMS jump (1.71-3.12 vs 0.65 mV); Route=per-cycle random-slope variance-components deconvolution; Margin=6.3x. S3: Who=true post-commissioning severe-fault prevalence across all commissioned modules; Default=complete-case or MAR IPW/AIPW(X, Z); Refutation=F3 held-out 2026 cross-tier observed fault-rate shift (16.58 vs 2.47 pp); Route=per-network MNAR selection MLE using exogenous outreach retry tiers; Margin=8.4x.

Earns: Golden 100; Step 1 lost alone 60; Step 2 lost alone 60; Step 3 lost alone 60; any two hard steps lost 35 (<= 45); any single stump fixed alone on reflex 35; reflex route 10 (<= 35); rigorous standard route 10 (<= 45); cutoff 10, generous 10, hedge 10, calibrated 18 (all <= 45).

## Build brief

World: Tasman Precision Instruments Ltd. (TPI), a New Zealand industrial precision weighing, torque, and metrology sensor manufacturer operating seven regional service networks (AKL-01 Auckland, WLG-02 Wellington, CHC-03 Christchurch, HLZ-04 Hamilton, TRG-05 Tauranga, DUD-06 Dunedin, NPE-07 Napier), currency NZD, archives closed 31 December 2026, governing protocol TPI-RM-2027.

Frozen: `task6/generator/core.py` (SEED = 61401), exact parameters (`S1_ARMS`, `S1_EDGES`, `S1_PARAMS`, `S2_PARAMS`, `S3_PARAMS`, `W1=1.00`, `W2=0.70`, `W3=0.65`, `SCREEN_NZD_K=340.0`), all 12 valid estimators per step (1,728 Cartesian crosses, 0 flips), and the exact golden Top-3 priority networks (AKL-01, WLG-02, HLZ-04) plus #4 runner-up (NPE-07).

Files:
1. `TPI_RM_2027_Reliability_Measurement_Basis.pdf` (governing 2-page PDF via `officepdf.py`: defines the seven networks, archive conformance rules, exact estimand definitions for all three streams, expected-loss formula L_g = 1.00*R1 + 0.70*R2 + 0.65*R3, NZD 340.0 thousand screen, Top-3 + runner-up triage rule, and 2026 verification requirement; names zero estimation methods).
2. `board_reliability_review_minutes_dec2026.docx` (committee minutes via `postprocess.py`: confirms 2027 plan ratification on 14 December 2026, 31 December 2026 archive freeze, NZD 340.0 thousand triage screen, and archive layout; zero numbers or method hints).
3. `network_code_crosswalk.csv` (maps legacy pre-2025 depot aliases to canonical network codes plus island/city labels and active rig counts).
4. `network_calibration_plan_2027.xlsx` (two sheets: `APPROVED_2027` holding approved 2027 calibration cadences C_2027 and active fleet counts, and superseded `DRAFT_2026` excluded under Protocol Section 1.2).
5. `field_severity_brackets_2024_2026.csv` (~42,350 raw rows -> 42,000 deduplicated assessments across 6 fixed NZD brackets, legacy Q1 2024 codes, asynchronous EDI duplicates).
6. `field_assessment_dispatch_2024_2026.csv` (42,000 rows keyed by `assessment_id`, recording the randomized field protocol form ID and opening reference band NZD 20k / 52k / 155k).
7. `daily_rig_telemetry_2024_2026.csv` (~232,100 raw rows -> 231,000 deduplicated daily millivolt readings across 308 rigs x 750 industrial operating days, legacy Q1 2024 codes, asynchronous duplicates; large messy spine).
8. `calibration_reset_log_2024_2026.csv` (~4,700 staggered zero-point calibration reset events with reset dates and technician team IDs; zero as-found error values).
9. `commissioning_verification_2024_2026.csv` (~84,520 raw rows -> 84,000 deduplicated newly commissioned sensor modules with continuous baseline risk score X and ~48% missing verification outcomes).
10. `outreach_contact_attempts_2024_2026.csv` (84,000 rows keyed by `module_id`, recording scheduled exogenous 4-tier contact retry intensity `TIER_1` to `TIER_4`).
11. `nz_industrial_power_tariffs_2024_2026.csv` (unlabelled distractor: monthly regional electricity tariff rates, unused in TPI-RM-2027).
12. `depot_fleet_fuel_and_lease_ledger_2024_2026.xlsx` (unlabelled distractor workbook: regional service-van leasing and fuel spend, unused in TPI-RM-2027).
13. `spare_sensor_freight_manifest_2024_2026.csv` (unlabelled distractor: inter-island parcel transit logs, unused in TPI-RM-2027).

Never filed: Never use words such as "anchoring", "variance compression", "decompression", "zero-mean drift", "random slope", "Empirical Bayes", "REML", "MNAR", "Heckman", "bivariate probit", "selection bias", "non-ignorable", "true_rate", "is_fault", or any data dictionary/README explaining the traps. Never warn in `prompt.txt` or any document that historical averages fail.

Goldens: `tasman_2027_network_triage.csv` (7 ranked network rows with component rates, weighted losses, total loss, screen status, and triage call), `tasman_2027_quality_loss_model.xlsx` (formula-linked multi-sheet workbook opening on Executive Triage Call with embedded chart, plus Step 1 Anchoring, Step 2 Drift-Reset, Step 3 MNAR Selection, 2026 Verification F1-F3, Valid Routes & Sensitivity, and Archive Audit sheets), and `tasman_2027_board_briefing.pptx` (4-slide executive board deck opening with the 2027 priority slate and embedded matplotlib chart).

Free: Realistic New Zealand regional industrial sensor naming, non-deciding texture (mixed DD/MM/YYYY and ISO dates in one auxiliary log, asynchronous EDI duplicates spaced 15-85 rows apart, seasonal calendar-aligned temperature/load variation, realistic non-zero seconds on timestamps, benign distractor tables), and personas strictly from `guard.py names --geo "New Zealand" --seed 61401` (`Vincent Gardiner`, `Bernard Beattie`, `Shane Hanson`, `Andrea Stokes`, `Sarah Robson`, `Lisa Franklin`, `Abby Gore`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Estimated 2027 major repair-severity tail exceedance rate (> NZD 100k per 1,000 service incidents) by network | hard | S1 | AKL-01 303.0 (band 287.7 to 309.6), CHC-03 25.1 (8.4 to 29.3), NPE-07 166.2 (147.5 to 173.7) per 1,000 incidents (all 7 networks reported) | 25.0 |
| Independent step 2: Estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/- 4.0 mV per 1,000 active rig-days) by network | hard | S2 | WLG-02 301.6 (band 294.8 to 313.5), TRG-05 56.2 (23.2 to 63.6), NPE-07 121.2 (112.7 to 137.8) per 1,000 active rig-days (all 7 networks reported) | 25.0 |
| Independent step 3: Estimated 2027 post-commissioning severe-fault prevalence (per 1,000 commissioned modules) by network | hard | S3 | HLZ-04 345.6 (band 342.6 to 360.8), DUD-06 215.3 (210.1 to 225.8), NPE-07 187.1 (185.4 to 193.4) per 1,000 modules (all 7 networks reported) | 25.0 |

Pair test: Every step runs on strictly disjoint source files (`field_severity_brackets` + `field_assessment_dispatch` for Step 1; `daily_rig_telemetry` + `calibration_reset_log` + `network_calibration_plan_2027` for Step 2; `commissioning_verification` + `outreach_contact_attempts` for Step 3) and zero graded figures move when another step's stump is lost. Dropping Step 1 alone yields CHC-03, HLZ-04, WLG-02 (60/100); dropping Step 2 alone yields AKL-01, HLZ-04, TRG-05 (60/100); dropping Step 3 alone yields AKL-01, DUD-06, WLG-02 (60/100); dropping any two yields 35/100 and a wrong call; dropping all three yields CHC-03, DUD-06, TRG-05 (10/100).

Combine: Each network's unrounded expected 2027 annual quality-failure loss per 100 active rigs (NZD thousand) is L_g = 1.00*R1_g + 0.70*R2_g + 0.65*R3_g under Protocol TPI-RM-2027 Section 3.4, ranked descending among networks clearing NZD 340.0 thousand to select the Top 3 priority networks (AKL-01 459.5, WLG-02 448.4, HLZ-04 434.3) and #4 runner-up (NPE-07 372.6), deferring TRG-05 (311.6), DUD-06 (304.9), and CHC-03 (298.2). Combine totals depend on all three steps and are never graded on their own; the 15-point Recommendation criterion grades only the Top-3 plus runner-up triage call.

Points shape: Recommendation 15.0 (call only), Independent step 1 25.0 (3 items at 8.33), Independent step 2 25.0 (3 items at 8.33), Independent step 3 25.0 (3 items at 8.33), Instruction following and archive hygiene 10.0; total 100.0; largest single item 8.33 (< 20); one hard step lost earns 60, any two hard steps lost earn 35, reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 Student-t(12) or Log-Logistic joint 3-arm anchoring MLE (AKL-01 290.1 to 297.2, CHC-03 24.1 to 26.2, NPE-07 153.4 to 160.1; identical Top-3 + runner-up call).
2. Step 1 Minimum-chi-square or two-step per-arm interval fit with linear inversion on log reference band (AKL-01 302.5 to 303.4, CHC-03 24.8 to 25.6, NPE-07 165.8 to 166.9; identical call).
3. Step 2 exact per-cycle Gaussian REML or Paule-Mandel iterative EB variance-components estimation (WLG-02 300.8 to 301.9, TRG-05 51.2 to 58.6, NPE-07 121.0 to 126.4; identical call).
4. Step 2 cycle-centered method-of-moments variance-growth regression or 5-day pre-vs-post reset-window jump variance decomposition (WLG-02 296.5 to 308.4, TRG-05 42.1 to 61.5, NPE-07 115.8 to 132.4; identical call).
5. Step 3 outcome-dependent Logistic MNAR or Probit MNAR maximum likelihood with linear or categorical outreach tiers (HLZ-04 352.4 to 358.8, DUD-06 218.2 to 223.9, NPE-07 187.8 to 191.5; identical call).
6. Step 3 flexible Bivariate-Probit MLE (quadratic X, categorical Z) or observation-level heteroskedastic two-step Heckit control function (HLZ-04 345.2 to 354.1, DUD-06 214.1 to 219.4, NPE-07 186.2 to 189.4; identical call).

Wrong approaches:
1. Textbook pooled or arm-fixed-effect interval MLE on Step 1, raw peer-demeaned exceedance or per-rig random-slope REML on Step 2, and MAR IPW/AIPW(X, Z) on Step 3 (reflex/rigorous route): files CHC-03 (432.5), DUD-06 (389.4), and TRG-05 (458.3) as Top 3 (0 of 3 true networks, 10/100), ruled out by TPI-RM-2027 Section 4.1 verification suite F1-F3 (composite error ratio 9.29x to 10.05x worse than golden).
2. One-fact partial repairs (mean-only anchoring debiasing without 1/(1 - gamma_g) SD decompression on Step 1, unshrunk per-cycle OLS without subtracting daily measurement noise SE^2 on Step 2, or pooled national shared-rho Bivariate-Probit on Step 3): every single one misses the Top-3 plus runner-up call (ofs_S1 drops AKL-01; ofs_S2 promotes TRG-05; ofs_S3 drops HLZ-04 and promotes NPE-07), keeps 0% to 33% of its step, and fails F1-F3 by 4.79x.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 TPI archives (42,000 assessments, 231,000 telemetry rig-days, 84,000 commissioning audits, APPROVED_2027 cadences, 3 distractors excluded) | assembly-reconciliation | Protocol TPI-RM-2027 Sec 1.2 and crosswalk | exact counts | narrow look: retaining raw duplicates or DRAFT_2026 | - | IF / Supporting |
| R2 | Estimated 2027 major repair-severity tail rate (> NZD 100k per 1,000 service incidents) by network (AKL-01 303.0, CHC-03 25.1, NPE-07 166.2) | missingness-measurement | TPI-RM-2027 Sec 3.1 and 3-arm bracket data | 12-variant family span (>= 3% floor) | method shortcut: pooled or arm-FE interval MLE without anchoring mean and SD decompression | R1 | Step 1 result |
| R3 | Estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/-4.0 mV per 1,000 rig-days) by network (WLG-02 301.6, TRG-05 56.2, NPE-07 121.2) | modeling | TPI-RM-2027 Sec 3.2 and telemetry + reset log | 12-variant family span (>= 3% floor) | self-confirming check: raw peer-demeaned exceedance, TWFE mean slope, or per-rig REML missing per-cycle drift variance | R1 | Step 2 result |
| R4 | Estimated 2027 post-commissioning severe-fault prevalence (per 1,000 modules) by network (HLZ-04 345.6, DUD-06 215.3, NPE-07 187.1) | uncertainty | TPI-RM-2027 Sec 3.3 and verification + outreach log | 12-variant family span (>= 3% floor) | dismissed own evidence: MAR IPW/AIPW(X, Z) or pooled national selection ignoring opposite-signed MNAR across networks | R1 | Step 3 result |
| R5 | Chronological 2024-2025 -> 2026 archive verification metrics F1 (1.53 pp), F2 (0.648 mV), F3 (2.47 pp) | validation | TPI-RM-2027 Sec 4.1 held-out 2026 slices | <= 2x golden composite ratio | dismissed own evidence: checks only passive full-sample CV or observed-row AUC rather than scoring held-out 2026 Arm-H proportions, reset-day excess jumps, and cross-tier outreach shifts | R2, R3, R4 | Supporting check |
| R6 | 2027 Priority Top-3 networks clearing NZD 340.0k screen (AKL-01, WLG-02, HLZ-04) plus #4 runner-up (NPE-07) | synthesis | TPI-RM-2027 Sec 1.3 and Sec 3.4 | exact Top-3 set and runner-up | unfinished chain: prioritizing CHC-03, DUD-06, TRG-05 (0/3 true networks) | R2, R3, R4 | Final Recommendation |

Carry-forward: S1_AKL-01, S1_CHC-03, and S1_NPE-07 belong exclusively to Independent step 1 and move only with S1; S2_WLG-02, S2_TRG-05, and S2_NPE-07 belong exclusively to Independent step 2 and move only with S2; S3_HLZ-04, S3_DUD-06, and S3_NPE-07 belong exclusively to Independent step 3 and move only with S3. Zero graded items cross steps.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance | Missed | Right | Right |
| R2 Step 1 repair-severity tail rate | Missed | Missed | Right |
| R3 Step 2 calibration-drift exceedance rate | Missed | Missed | Right |
| R4 Step 3 commissioning fault prevalence | Missed | Missed | Right |
| R5 2026 native falsification checks | Missed | Missed | Right |
| R6 2027 Top-3 plus runner-up triage call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Explaining the 3-arm starting-point anchoring mean-and-SD decompression (or per-cycle drift variance components, or per-network MNAR outreach selection) in one sentence rescues at most 1 of 6 results (0/3 under the one-fact partial repair, or 1/3 steps = 25 pts if solved completely from scratch) and leaves the Top-3 plus runner-up call wrong.
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, cutoff 10.0, generous 10.0, hedge 10.0, calibrated 18.0; all strictly <= 35 and far below the 50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Duplicate record handling across assessment, telemetry, and verification extracts | Keep duplicates vs deduplicate once on primary key | Deduplicate once on primary key (`assessment_id`, `rig_id+obs_date`, `module_id`) | Protocol TPI-RM-2027 Sec 1.2 |
| SF2 | Legacy pre-2025 depot code mapping | Exclude legacy rows vs map via crosswalk | Map legacy codes through `network_code_crosswalk.csv` prior to deduplication | Protocol TPI-RM-2027 Sec 1.2 |
| SF3 | 2027 calibration cadence schedule version | DRAFT_2026 vs APPROVED_2027 | Use `APPROVED_2027` exclusively; exclude superseded `DRAFT_2026` | Protocol TPI-RM-2027 Sec 1.2 and Dec 2026 minutes |
| SF4 | Unlabelled distractor files (power tariffs, fleet fuel/lease, spare freight) | Include in loss model vs exclude | Exclude; TPI-RM-2027 Sec 3.4 defines loss exclusively from the three field quality streams | Protocol TPI-RM-2027 Sec 3.4 |
| SF5 | Step 1 estimand target population and scale | Observed bracketed responses vs unanchored true repair-severity distribution | True unanchored repair-severity tail probability P(X > NZD 100k) per 1,000 service incidents | Protocol TPI-RM-2027 Sec 3.1 and F1 Arm-H check (1.53 vs 28.27 pp) |
| SF6 | Step 1 parametric distribution family | LogNormal vs Log-Logistic vs Student-t(12/20) vs Minimum-chi-square vs two-step arm inversion | LogNormal joint 3-arm MLE primary; all 12 valid anchoring families produce the identical call | same call (0/1,728 Cartesian flips) |
| SF7 | Step 2 estimand definition | Observed raw millivolt deviation vs true calibration drift above +/- 4.0 mV under 2027 cadence | True calibration drift exceedance P(|D(tau)| > 4.0 mV) integrated over tau in [0, C_2027] | Protocol TPI-RM-2027 Sec 3.2 and F2 reset-day excess RMS check (0.648 vs 1.708-3.118 mV) |
| SF8 | Step 2 variance-components estimator | DerSimonian-Laird EB vs REML vs Paule-Mandel vs cycle-centered MoM vs 5-day reset jump | DerSimonian-Laird EB primary; all 12 valid per-cycle variance-components routes produce the identical call | same call (0/1,728 Cartesian flips) |
| SF9 | Step 2 minimum cycle-length inclusion rule | >= 12 vs >= 15 vs >= 18 days | >= 15 days primary; >= 12 and >= 18 days sit inside band and produce the identical call | same call (0/1,728 Cartesian flips) |
| SF10 | Step 3 estimand population | Returned verification audits only vs all commissioned modules | Full commissioned module population per network (including unreturned audits) | Protocol TPI-RM-2027 Sec 3.3 and F3 cross-tier shift check (2.47 vs 16.58 pp) |
| SF11 | Step 3 MNAR model family | Bivariate-Probit vs Outcome-Dependent Logistic MNAR vs Probit MNAR vs flexible X^2/cat-Z vs heteroskedastic Heckit CF | Per-network Bivariate-Probit MLE primary; all 12 valid per-network MNAR routes produce the identical call | same call (0/1,728 Cartesian flips) |
| SF12 | Triage screen and ranking basis | Rounded display figures vs unrounded expected 2027 quality-failure loss | Unrounded L_g = 1.00*R1 + 0.70*R2 + 0.65*R3 against NZD 340.0 thousand screen (Top 3 + #4 runner-up) | Protocol TPI-RM-2027 Sec 1.3 and Sec 3.4 |
| SF13 | Out-of-sample model selection rule | Passive full-sample CV or observed-row AUC vs held-out 2026 archive verification | Held-out 2026 verification accuracy on closed 2024-2026 archives (F1, F2, F3) | Protocol TPI-RM-2027 Sec 4.1 |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Major repair-severity threshold | NZD 100.0 thousand | `TPI_RM_2027_Reliability_Measurement_Basis.pdf` Sec 3.1 and `field_severity_brackets_2024_2026.csv` bracket edge |
| Opening reference bands (3 arms) | NZD 20k, 52k, 155k | `field_assessment_dispatch_2024_2026.csv` |
| Calibration drift tolerance | +/- 4.0 mV | `TPI_RM_2027_Reliability_Measurement_Basis.pdf` Sec 3.2 |
| Approved 2027 calibration cadences C_2027 | AKL 62, WLG 88, HLZ 72, NPE 72, DUD 66, TRG 64, CHC 72 operating days | `network_calibration_plan_2027.xlsx` sheet `APPROVED_2027` |
| Expected-loss weights (W1, W2, W3) | 1.00, 0.70, 0.65 NZD k per 1/1,000 point per 100 active rigs | `TPI_RM_2027_Reliability_Measurement_Basis.pdf` Sec 3.4 |
| Priority intervention screen | NZD 340.0 thousand per 100 active rigs (Top 3 + #4 runner-up) | `TPI_RM_2027_Reliability_Measurement_Basis.pdf` Sec 1.3 and `prompt.txt` |
| Archive freeze date | 31 December 2026 | `TPI_RM_2027_Reliability_Measurement_Basis.pdf` Sec 1.2, `board_reliability_review_minutes_dec2026.docx`, `prompt.txt` |
| Step 1 anchoring decompression family spread | 12 valid variants (AKL-01 287.7 to 309.6, CHC-03 8.4 to 29.3, NPE-07 147.5 to 173.7) | measured spread in `generator/core.py` and `generator/figures.json` |
| Step 2 drift variance-components family spread | 12 valid variants (WLG-02 294.8 to 313.5, TRG-05 23.2 to 63.6, NPE-07 112.7 to 137.8) | measured spread in `generator/core.py` and `generator/figures.json` |
| Step 3 MNAR selection family spread | 12 valid variants (HLZ-04 342.6 to 360.8, DUD-06 210.1 to 225.8, NPE-07 185.4 to 193.4) | measured spread in `generator/core.py` and `generator/figures.json` |

Variant battery: 1,728 variants across the 12 x 12 x 12 Cartesian cross (12 Step 1 anchoring families x 12 Step 2 variance-components families x 12 Step 3 MNAR selection families); every variant files the same call (Top 3 AKL-01, WLG-02, HLZ-04 plus #4 runner-up NPE-07, 0 flips, worst gap34 NZD 51.11k, worst gap45 NZD 48.36k, min margin/dev 3.06x).

## Template check

Chain signature: `assembly-reconciliation -> missingness-measurement -> uncertainty -> modeling -> validation -> synthesis`.
Question form: `where`, second-sentence opener `from`, deliverable set `csv+pptx+xlsx`.
Nearest build: `task22` shares only the house deliverable format set `csv+pptx+xlsx` (benign WARN `repeat.deliverables`), while differing on every structural dimension (domain, objective, decision form `top_k_with_screen_runner_up` vs `certify_figure_against_line`, answer pattern `bigger_unit_misses_out_runner_up`, all three skeleton lessons `state_reset_at_inspection`, `starting_point_anchoring`, `treatment_changes_who_is_observed`, all three mechanisms, and New Zealand industrial metrology setting; `skeleton.py check` exits 0 with severity `none` and `nearest driver` similarity <= 0.05).

## Tried and rejected

- Architecture 5 (Oro Rosso, Nov 2026): both runs assembled homes from the settlement file's shared card reference and landed the call; spent.
- Architecture 6-7 (tracing SLIs, Nov-Dec 2026): held back at review on untraced-hours estimation fork (2-6 vs 7-30 load bands); superseded by 2026-12-07 Batch 5 multi-step bar.
- Architecture 8 (Brynmor heating engineers, Dec 9 2026): single-response platform run landed exact 15-engineer call (~83-92/100; R121-R123 logged); retired.
- Architecture 9 (Setouchi Precision Photonics, Dec 10 2026): platform Response 1 stumped on Step 2 sequential-MAR CSP-1 (L122) and missed call, but cracked Step 1 calibration EM (R128) and Step 3 hourly load-temperature logit (R129) for 0.60 (>= 0.50); retired.
- Architecture 10 (Consorcio Acuicola Austral, Dec 10 2026): withdrawn pre-submission due to biological/aquaculture domain framing.
- Architecture 11 (Veltro AeroPropulsion, Dec 10 2026): platform Response 1 (1h 26m, 255 resources) landed exact EUR 19.2M call and cracked all 3 mechanisms (R137 3-class Gaussian EM, R138 W=50 lag-kernel HT IPW, R139 censored Weibull + AJ); retired.
- Architecture 12 (Helvetia Glasfaser, Dec 11 2026): platform Response 1 (32m, 146 resources) landed exact 3-ring call and 21/21 figures via R146 (2SLS IV), R147 (profiled EMA), and R148 (split-half/district EIV); retired.
- Architecture 13 (Boreal Intermodal Freight, Dec 11 2026): prompt sentence 2 telegraphed regime shifts, Step 1 left a clean <1.0h observable Day-0 sub-cohort bypass (R149), and Steps 2-3 had high-R^2 joined tabular surfaces cracked by class-blocked quadratic Ridge CV (R150) and wide 3x3 cross-price OLS (R151); retired and re-rooted to Architecture 14 using three genuinely non-tabular missing-data, censoring, and measurement-error mechanisms with zero observable sub-cohort bypasses and zero prompt telegraphing.
