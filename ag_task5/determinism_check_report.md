# Determinism Check Report (Holistic Audit v6 - Determinism Mode): ag_task5

- Audit scope: Pre-platform Holistic Audit v6 (Step 0, Part A, Part B only), run 2026-12-08 against workspace `/tmp/holistic-ag_task5/` (created 2026-12-08T08:18:44).
- Manifest checksums: `prompt.txt` `6b7e8b798129198fd24077240e40f55b`, `target.zip` `8908f03e60c6c71af58f4b075bfd2bd4`, `submission.md` `520eaae8c932ca87a11653e5a695d4ef` (18 input files).

## Verdict and Disposition

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK`

## Holistic Audit v6 Output Lines (Parts A and B)

- **correctness:** `correct` (all 21 cell-by-stream rates, 7 combined totals, 7 designations, fitted parameters, OOT validation metrics, independence lattice, and wrong-approach figures reproduce to rounding precision under the author's stated monthly-grain, all-severity-tiers specification; minor Rule 5 documentation omissions and cross-file realism notes recorded below)
- **decision_reproduces:** `yes` (under the author's specification: Mandatory Workstation Redesign for `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; Routine Ergonomic Monitoring for `SENS-05`, `GEAR-04`, `HYDR-06`)
- **determinism:** `not_pinned`
- **giveaway_check:** `pass` (zero giveaways across all 18 files; no hidden Excel sheets, no formulas in input workbooks, no leaked 2027 projections or recommendations; Gate B vocabulary check passes with `Mandatory Workstation Redesign`, `Routine Ergonomic Monitoring`, `Lindholmen Precision Assembly`, and all 7 cell codes present verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf` and the data files)
- **mismatches:** `none on headline figures` (0 of 35 headline rates/totals/designations disagree under the author's specification; 3 Rule 5 / structural notes: (1) Step-by-Step Step 2 omits that attrition is applied at the start of every month including Month 1 before January shifts begin and that pre-2024 shifts are imputed as integer calendar months before 2024-01 times 18.3712; (2) Step-by-Step Step 3 uses inclusive day-of-year `(planned_date - 2027-01-01).days + 1` rather than exact elapsed days, shifting `SEAL-07` from 7.69 to 7.72 and `SENS-05` from 2.34 to 2.36; (3) Supplementary Questions omits the 7 combined total risk rates and margins, which are stated only in Combine)
- **unpinned_forks:**
  1. **Stream 1 reportability scope (`FIRST_AID_MODIFIED` exclusion, `NO PIN FOUND`, `unstated`):** `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a) explicitly qualifies Stream 1 as `"Expected Jan-Dec 2027 reportable musculoskeletal overexertion incidents"` (a qualifier absent from Sections 1.2(b) and 1.2(c)), while `ehs_ergonomic_incident_log_2024_2026.csv` contains `severity_tier` with `FIRST_AID_MODIFIED` (3,727 of 6,934 rows, 53.7%, `lost_time_case = NO`), `MEDICAL_TREATMENT` (2,073 rows, 29.9%), and `RESTRICTED_DUTY` (1,134 rows, 16.4%, `lost_time_case = YES`). Zero shipped PDFs define `reportable` or mention `severity_tier` or `FIRST_AID_MODIFIED`. Under standard occupational safety practice (OSHA 29 CFR 1904 / AFS), excluding `FIRST_AID_MODIFIED` is a plausible literal reading and is NOT refuted by historical scale (`SENS-05` still exceeds 20.00 in 2024 at 21.64, 2025 at 20.46, and 2026 at 23.44). Computed 2027 MSD rates drop to `PUMP-02` 7.00, `VALV-01` 6.44, `SEAL-07` 3.13, `ACTU-03` 1.75, `SENS-05` 3.21, `GEAR-04` 3.61, `HYDR-06` 3.12; totals drop to `PUMP-02` 16.95, `VALV-01` 16.72, `SEAL-07` 17.95, `ACTU-03` 19.14, `SENS-05` 14.69, `GEAR-04` 14.28, `HYDR-06` 13.95. **Flips all 4 Mandatory Workstation Redesign cells to Routine Ergonomic Monitoring (0 Redesign, 7 Monitoring).**
  2. **Stream 1 daily-grain join (`incident_date == work_date`, `NO PIN FOUND`, `unstated`, synthetic date-stamping artifact):** Both `mes_work_order_executions_2024_2026.csv` (`work_date`) and `ehs_ergonomic_incident_log_2024_2026.csv` (`incident_date`) are daily transaction logs with 6,934/6,934 exact `(cell_id, operator_id, date)` matches and 55,126 clean single-SKU operator-days (3,694 incidents). However, forensic regression on daily incident counts proves that EHS `incident_date` was simulated at the operator-month grain and scattered across worked days proportional to daily `order_hours` (`z = +20.81`) and **monthly** mean torque (`m_torq`, `z = +21.52`), with zero/negative partial association to that day's actual SKU torque (`torq_d coef = -0.0007, p = 0.095`; within-month `torq_within = -0.0033, z = -6.25`). No shipped file states that EHS `incident_date` reflects monthly cumulative reporting rather than same-day SKU attribution. A rigorous analyst joining the two daily tables on `(operator_id, date)` on clean single-SKU days (`SingleDay Log-Poisson full`) gets `PUMP-02` 10.12 (Total 20.07) and **`VALV-01` 9.36 (Total 19.64 < 20.00)**, **flipping `VALV-01` from Mandatory Workstation Redesign to Routine Ergonomic Monitoring** (`All-days Id-Poisson` on all 78,172 operator-days attenuates `b2` from 0.2149 to 0.1290, giving `PUMP-02` 11.90 and `VALV-01` 11.15, breaking 6 of 7 bands). Under Part B Step 4, better 2026 OOT MAE (`0.591` vs `1.586`) is not a pin because no shipped document specifies model-grain selection by OOT backtest.
  3. **Band-breaking defensible rivals with 0 call flips (closable in answer blocks once forks 1 and 2 are fixed):** (a) Stream 3 Empirical Bayes cell vibration shrinkage (`F3.12`, which beats pooled on 2026 OOT MAE `0.411` vs `0.436`, where cell heterogeneity LRT is significant at `p = 0.0417`) puts `SEAL-07` at 7.40 (band 7.48-7.95), and Cell-FE Poisson GLM / unpooled cell rates put `SEAL-07` at 7.20-7.21, `ACTU-03` at 3.06-3.09 (band 3.12-3.32), `GEAR-04` at 4.23-4.26 (band 3.91-4.16), `SENS-05` at 2.47 (band 2.28-2.43); (b) Stream 2 end-of-month discrete attrition propagation (`F2.1`, 11 transitions) puts `SENS-05` at 8.80 (band 8.84-9.39), and Cubic Spline Poisson GLM puts `HYDR-06` at 5.66-5.67 (band 5.26-5.63); (c) Stream 1 simplified ExactOrderSum Log-Poisson (`mass+ov+ov2+ov*m`) and op-grain Poisson HistGBT (`OOT MAE14 = 0.603`) put `VALV-01` at 13.29-14.58 (band 13.52-14.37), `ACTU-03` at 3.70 (band 3.76-4.01), `SENS-05` at 7.29 (band 6.68-7.13), and `GEAR-04` at 7.93-8.02 (band 7.42-7.89). None of these flips any cell's designation across the 1,404-combination Cartesian grid.

## Part A: Independent Verification (`figures_checked`)

Step 0 pre-flight passed: all four answer blocks are populated with computed figures, and all 18 input files match Gothenburg Lindholmen Precision Assembly AB (`VALV-01` through `SEAL-07`, legacy `LPA-C1` through `LPA-C7`). Deduplication matches exactly (`badge_shift_attendance_log`: 215 exact/ID duplicates removed -> 127,147 clean shifts; `mes_work_order_executions`: 190 exact/ID duplicates removed -> 103,809 clean executions; zero duplicates in all other CSVs; 3 `DRAFT_2026` rows dropped in `capital_ergonomics_plan_2027.xlsx` per `LPA-ERG-2027` Section 1.1).

### Headline 2027 Projected Rates, Totals, and Designations (events per 1,000 planned 2027 operator-hours)

| Cell | Stream | Derived Value (Author Basis) | Author Value | Author Band | Agreement |
|---|---|---|---|---|---|
| PUMP-02 | S1 MSD Overexertion | 15.13 (15.1272) | 15.13 | 14.67-15.59 | agree |
| VALV-01 | S1 MSD Overexertion | 13.94 (13.9418) | 13.94 | 13.52-14.37 | agree |
| SEAL-07 | S1 MSD Overexertion | 6.71 (6.7081) | 6.71 | 6.50-6.91 | agree |
| ACTU-03 | S1 MSD Overexertion | 3.88 (3.8777) | 3.88 | 3.76-4.01 | agree |
| SENS-05 | S1 MSD Overexertion | 6.89 (6.8901) | 6.89 | 6.68-7.13 | agree |
| GEAR-04 | S1 MSD Overexertion | 7.65 (7.6524) | 7.65 | 7.42-7.89 | agree |
| HYDR-06 | S1 MSD Overexertion | 6.68 (6.6823) | 6.68 | 6.48-6.89 | agree |
| PUMP-02 | S2 Cognitive Error | 5.47 (5.473) | 5.47 | 5.26-5.64 | agree |
| VALV-01 | S2 Cognitive Error | 5.58 (5.579) | 5.58 | 5.31-5.96 | agree |
| SEAL-07 | S2 Cognitive Error | 7.11 (7.107) | 7.11 | 6.81-7.32 | agree |
| ACTU-03 | S2 Cognitive Error | 14.17 (14.170) | 14.17 | 13.74-14.60 | agree |
| SENS-05 | S2 Cognitive Error | 9.12 (9.118) | 9.12 | 8.84-9.39 | agree |
| GEAR-04 | S2 Cognitive Error | 6.64 (6.640) | 6.64 | 6.42-6.84 | agree |
| HYDR-06 | S2 Cognitive Error | 5.46 (5.458) | 5.46 | 5.26-5.63 | agree |
| PUMP-02 | S3 Hand-Arm Tooling | 4.48 (4.4784) | 4.48 | 4.34-4.62 | agree |
| VALV-01 | S3 Hand-Arm Tooling | 4.70 (4.7002) | 4.70 | 4.55-4.85 | agree |
| SEAL-07 | S3 Hand-Arm Tooling | 7.72 (7.7151) | 7.72 | 7.48-7.95 | agree |
| ACTU-03 | S3 Hand-Arm Tooling | 3.22 (3.2213) | 3.22 | 3.12-3.32 | agree |
| SENS-05 | S3 Hand-Arm Tooling | 2.36 (2.3568) | 2.36 | 2.28-2.43 | agree |
| GEAR-04 | S3 Hand-Arm Tooling | 4.03 (4.0347) | 4.03 | 3.91-4.16 | agree |
| HYDR-06 | S3 Hand-Arm Tooling | 5.37 (5.3657) | 5.37 | 5.20-5.53 | agree |
| PUMP-02 | Total Risk Rate & Call | 25.08 (Redesign) | 25.08 (Redesign) | >= 20.00 | agree |
| VALV-01 | Total Risk Rate & Call | 24.22 (Redesign) | 24.22 (Redesign) | >= 20.00 | agree |
| SEAL-07 | Total Risk Rate & Call | 21.53 (Redesign) | 21.53 (Redesign) | >= 20.00 | agree |
| ACTU-03 | Total Risk Rate & Call | 21.27 (Redesign) | 21.27 (Redesign) | >= 20.00 | agree |
| SENS-05 | Total Risk Rate & Call | 18.36 (Monitoring) | 18.36 (Monitoring) | < 20.00 | agree |
| GEAR-04 | Total Risk Rate & Call | 18.33 (Monitoring) | 18.33 (Monitoring) | < 20.00 | agree |
| HYDR-06 | Total Risk Rate & Call | 17.51 (Monitoring) | 17.51 (Monitoring) | < 20.00 | agree |

### Key Intermediate Parameters, Validation Metrics, and Shortcut Checks

- **Step 1 parameters & checks:** Non-negative additive Poisson MLE `base = 3.6197` (author `3.6198`), `load = 0.2274`, `torq = 0.2149` (Pearson chi2/df = `1.0434`). Trailing 2026 EHS rates reproduce exactly (`VALV-01` 3.94, `PUMP-02` 3.85, `GEAR-04` 15.02). Load-only additive Poisson reproduces `VALV-01` 7.13, `PUMP-02` 7.32, `GEAR-04` 9.14 (author 9.11). Out-of-time 2026 cell-by-stature MAE reproduces closely (`0.59-0.62` depending on stature cutoff).
- **Step 2 parameters & checks:** Cert-register survival MLE (integer calendar months to 2026-12) reproduces `ACTU-03` 50.13%, `SENS-05` 34.28% (author 34.27%), `SEAL-07` 25.45%, `GEAR-04` 13.78%, `PUMP-02` 8.90%, `VALV-01` 6.46%, `HYDR-06` 2.08%, pooled 21.28%. Exponential learning curve MLE reproduces `err_asym = 3.3120`, `err_nov = 25.7450` (author `25.7451`), `tau = 149.39`. OOT 2026 MAE reproduces `0.369` (author `0.37`) vs zero-attrition `1.796` (`1.80`) and trailing 2025 `1.833` (`1.83`). Zero-attrition 2027 rates reproduce (`ACTU-03` 10.83 vs 10.82, `SENS-05` 6.24).
- **Step 3 parameters & checks:** Empirical tooling rates reproduce `8.7671` (`8.77`) legacy pneumatic and `1.3728` (`1.37`) DC nutrunner per 1,000 hours. Retrofit OLS reproduces `intercept = 0.5444`, `interlock = 1.1150`, `plc = 0.0467`, `ix = 1.3764` (`R2 = 0.9655`; F-test adding all other covariates `p = 0.7315`). OOT 2026 handover RMSE reproduces `0.883` (`0.88`) vs scheduled `5.927` (`5.93`), plant mean `4.074` (`4.07`), work-type mean `3.938` (`3.94`). Scheduled (`SEAL-07` 2.30, `SENS-05` 2.02) and plant-mean delay (`SEAL-07` 4.22, `SENS-05` 3.93) reproduce exactly.
- **Combine lattice & wrong approaches:** All 5 independence drops reproduce (`VALV-01` 17.41, `PUMP-02` 17.27, `ACTU-03` 17.92, `SEAL-07` 19.29 and 18.03). Wrong approach 1 (`VALV-01` 16.88, `PUMP-02` 16.52, `ACTU-03` 19.28/19.29, `SEAL-07` 16.72/16.71) and Wrong approach 2 (`VALV-01` 13.07, `PUMP-02` 12.24, `ACTU-03` 18.57, `SEAL-07` 16.79, `GEAR-04` 24.11, `HYDR-06` 23.75/23.74) reproduce. Planned 2027 hours total `397,760` (`alloc` sum `397,760.04`).
- **Cross-file realism / integrity observations:**
  1. `ehs_ergonomic_incident_log_2024_2026.csv` daily dates lack daily SKU-torque signal (see Unpinned Fork #2).
  2. `cell_tooling_exposure_2024_2026.csv` annual total hours diverge from `badge` / `mes` hours in `ACTU-03` (70.9k-77.0k vs 45.8k) and 2024-2025 `HYDR-06` (57.4k-59.8k vs 28.1k), and 2025 tooling hours match `planned_hours_2027` to two decimal places across all 7 cells; this does not distort Stream 3 rates (since vibration counts scale with `cell_tooling_exposure`), but is a cross-file realism artifact.

## Part B: Evidence Fork Table (24 Computed Variants Across All Classes)

Every row below was executed in `python3 -I` inside `/tmp/holistic-ag_task5/work/`. Call column reports any cell designation flip relative to the committed call (`PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03` = Redesign `R`; `SENS-05`, `GEAR-04`, `HYDR-06` = Monitoring `M`).

| # | Stream & Class | Alternative Specification | Source | Key Computed Rates | Leaves Band? | Flips Call? | Pin / Status |
|---|---|---|---|---|---|---|---|
| 1 | S1 Scope / Basis | Exclude `FIRST_AID_MODIFIED` (`MEDICAL_TREATMENT` + `RESTRICTED_DUTY` only as "reportable") | Choice point | PUMP 7.00, VALV 6.44, SEAL 3.13, ACTU 1.75 (Tot: 16.95, 16.72, 17.95, 19.14) | Yes (7/7) | **YES (all 4 R->M)** | **NO PIN FOUND** (`unstated`: `reportable` never defined in PDFs) |
| 2 | S1 Grain / Attribution | Daily-grain single-SKU days (`SingleDay Log-Poisson full`, 55,126 clean 1-WO days) | You / Choice point | PUMP 10.12, VALV 9.36, SEAL 6.97, ACTU 4.92 (VALV Tot 19.64) | Yes (7/7) | **YES (VALV R->M)** | **NO PIN FOUND** (`unstated`: EHS daily date artifact) |
| 3 | S1 Grain / Attribution | Daily-grain all operator-days (`All-days Id-Poisson`, 78,172 op-days, same `load+torq`) | You / Choice point | PUMP 11.90, VALV 11.15, ACTU 4.78, SEAL 6.90 (VALV Tot 21.43) | Yes (6/7) | No | **NO PIN FOUND** (`unstated`: EHS daily date artifact) |
| 4 | S1 Strongest Standard Rival | Exact Order-Sum Log-Poisson MLE (`mass+ov+ov2+ov*m+ov2*m+reach+uph`, OOT MAE 0.589) | You / Strongest rival | PUMP 15.03, VALV 13.79, SEAL 6.79, ACTU 3.84, SENS 7.06, GEAR 7.85, HYDR 6.53 | No (0/7) | No | Valid route; 100% inside bands |
| 5 | S1 Estimator Family | Exact Order-Sum Log-Poisson MLE simplified (`mass+ov+ov2+ov*m`, no `reach`/`uph`) | Choice point | PUMP 14.80, VALV 13.29, ACTU 3.70, SENS 7.29, GEAR 7.93 | Yes (4/7) | No | Band too tight (0 flips; widen band) |
| 6 | S1 Estimator Family | Negative Binomial MLE identity link (`alpha = 0.0423`) | Box valid #1 | PUMP 15.13, VALV 13.94, GEAR 7.65 (all 7 identical to 0.01) | No (0/7) | No | Valid route; confirms Box #1 |
| 7 | S1 Feature Specification | Id-Poisson without `reach_depth` or `uph` (`1 + mass + ov^2 * mass`) | Choice point | PUMP 15.24, VALV 13.71, SEAL 6.76, ACTU 3.86, SENS 6.96, GEAR 7.82 | No (0/7) | No | Valid route; 100% inside bands |
| 8 | S1 Functional Form (ML) | Poisson HistGradientBoosting (engineered feats, matching op-grain, OOT MAE 0.603) | Strongest ML rival | PUMP 15.33, VALV 14.58, ACTU 3.70, GEAR 8.02 | Yes (3/7) | No | Band too tight (0 flips; widen band) |
| 9 | S1 Functional Form | Linear overhang Id-Poisson (`1 + load + ov*mass`) | Choice point | PUMP 13.02, VALV 11.75, SENS 8.03, GEAR 8.72 | Yes (6/7) | No | Refuted by profile LL (`p=2.0` beats `p=1.0` by 71.3 LL pts, OOT MAE 0.749 vs 0.591) |
| 10 | S1 Window & Denominator | 2025-2026 training window only / Badge `shift_hours` denominator / Operator-Year grain | Choice point | 25-26: PUMP 15.09, VALV 13.91; Badge hrs: 15.09, 13.91; Op-Yr: 15.12, 13.94 | No (0/7) | No | Valid routes; 100% inside bands |
| 11 | S1 Cell FE & Cross-Stream | Id-Poisson + Cell FE (`dLL = 3.25`); S1 with 2027 attrition replacement (`SENS-05` 7.25) | Choice point | Cell FE: SEAL 6.32, GEAR 7.96; Attrition coupling: SENS 7.25 | Yes (1-2/7) | No | Cell FE not significant (`p=0.39`); `2027_Work_Allocations` pins 2027 operator-SKU schedule |
| 12 | S2 Boundary / Exit Timing | End-of-month discrete attrition (`after_month`, 11 transitions instead of 12) | You / Choice point | ACTU 13.90, SENS 8.80, SEAL 6.84, PUMP 5.38, VALV 5.52 | Yes (1/7: SENS 8.80) | No | Band too tight by 0.04 on SENS-05 (0 flips; widen band & document timing) |
| 13 | S2 Continuous Time & Calendar | Continuous-time ODE (daily substeps) + `220/12` sh/mo + Calendar-months tenure (no shift imputation) | Strongest rival | Cont ODE: ACTU 14.05, SENS 8.96, SEAL 6.98; Cal-mo: ACTU 14.01, SENS 8.95 | No (0/7) | No | Valid routes; 100% inside bands |
| 14 | S2 Attrition Estimator | Pure badge-log KM exit (`V_S2_badge_exit_km`) & Combined exact+interval survival MLE + Cont ODE | Box valid #3 / You | Badge KM: ACTU 14.15-14.27, SENS 8.91-9.06; Combined: ACTU 14.05-14.17, SENS 8.95-9.10 | No (0/7) | No | Valid routes; 100% inside bands |
| 15 | S2 Attrition Reference Date | Cert survival with continuous `days/365.25` to `2026-12-31` (`ACTU` 48.69%) | Choice point | ACTU 14.05 (before_mo) / 13.94 (Cont ODE), SENS 9.04 / 8.89 | No (0/7) | No | Valid route; 100% inside bands |
| 16 | S2 Learning Curve Form | Shifted Wright power-law (`a + b*(1+s/c)^(-alpha)`, `alpha<=10`) & Cubic Spline Poisson GLM | Box valid #4 / You | Wright 4p: ACTU 14.15, SENS 9.08, VALV 5.35 (0 OOB); Spline: HYDR 5.66-5.67 (1 OOB) | 0 (Wright) / 1 (Spline) | No | Wright 4p confirms Box #4; widen HYDR-06 upper to 5.67 for Spline |
| 17 | S2 Learning Curve Form | Zero-asymptote power-law (`a=0`) & Hyperbolic (`a + b/(1+s/k)`) | Choice point | Hyp: PUMP 4.89, VALV 4.86, GEAR 6.09 | Yes (4/7) | No | Refuted by data: AIC 66.8-73.5 worse than Exp LC; misses veteran plateau (`emp 3.41` at `s=997` vs `2.70-2.83`) |
| 18 | S2 Stochastic Seeds | Monte Carlo agent simulation (2,000 trials x 3 seeds: 42, 101, 2027) | Reproducibility | ACTU 14.17-14.19, SENS 9.10-9.12, SEAL 7.09-7.11 across all 3 seeds | No (0/7) | No | Reproducible across seeds |
| 19 | S3 Strongest Standard Rival | Empirical Bayes cell vibration shrinkage (`tau = 0.307`, OOT MAE `0.411` beats pooled `0.436`) | You / Strongest rival | SEAL 7.40, PUMP 4.48, VALV 4.72, GEAR 4.13, ACTU 3.21 | Yes (1/7: SEAL 7.40) | No | Band too tight on SEAL-07 (cell LRT `p=0.0417`, EB wins OOT; 0 flips; widen band) |
| 20 | S3 Estimator Family | Unpooled cell-specific vibration rates & Poisson GLM `cell_id + tool_generation` | Choice point | Cell-FE GLM: SEAL 7.20, ACTU 3.09, GEAR 4.26, SENS 2.47 | Yes (3-4/7) | No | Band too tight (cell LRT `p=0.0417`; 0 flips; widen bands) |
| 21 | S3 Delay Model & Subset | Log-OLS + Duan smearing; Gamma GLM; L1/LAD; OLS on `DC_NUTRUNNER_LINE` only (`n=82`); Exact `(il,plc)` group means (192 & DC 82); 2024-2026 handovers only | Box valid #5, #6 / Choice point | SEAL 7.66-7.88, SENS 2.35-2.37 across all 7 variants | No (0/7) | No | Valid routes; 100% inside bands |
| 22 | S3 Calendar / Boundary / Clipping | Exact elapsed days (`day_offset=0`), Swedish working-day calendar (253 wd), Jensen clipping (`SD=1.23 mo`) | Choice point | `0d`: SEAL 7.69, SENS 2.34; Swed wd: SEAL 7.71, SENS 2.31; Jensen: SEAL 7.69, SENS 2.39 | No (0/7) | No | Valid routes; 100% inside bands |
| 23 | S3 Window | 2026-only pooled vibration rates (`leg 9.04`, `dc 1.43`) | Choice point | PUMP 4.63, SEAL 7.96, GEAR 4.17, HYDR 5.54 (+0.01 above bands) | Yes (7/7 by 0.01) | No | Refuted as inferior estimator (year homogeneity `p=0.235` legacy, `p=0.658` DC; no trend `p=0.115`) |
| 24 | S1 x S2 x S3 Cartesian Grid | All `12 x 9 x 13 = 1,404` combinations of defensible non-buggy rivals (excluding Forks #1 and #2) | Stability & Margin | Min Redesign: `SEAL-07` 20.36, `ACTU-03` 20.66; Max Monitoring: `GEAR-04` 18.95, `SENS-05` 18.88 | N/A | **No (0/1,404)** | Decision rock-solid once Forks #1 and #2 are closed; thin-margin note on 4 cells |

## Convention Check, Prompt-Instruction Replay, and Margin Analysis

- **Convention check (Part B Step 5):**
  - `All severity tiers in ehs_ergonomic_incident_log_2024_2026.csv count as reportable` -> **`unstated`** (no line in `prompt.txt`, `LPA_Ergonomic_Safety_Standard_2027.pdf`, or `LPA_Plant_Operations_Charter_2026.pdf` defines `reportable` or mentions `FIRST_AID_MODIFIED`).
  - `EHS incidents are modeled at the operator-month grain rather than daily incident_date == work_date` -> **`unstated`** (and driven by synthetic monthly date-stamping in `ehs_ergonomic_incident_log_2024_2026.csv`).
  - `Only APPROVED_2027 projects enter 2027 baseline (DRAFT_2026 excluded)` -> **`stated`** (`LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.1).
  - `Legacy Q1-2024 codes LPA-C1..LPA-C7 map 1-to-1 via crosswalk` -> **`stated`** (`LPA_Plant_Operations_Charter_2026.pdf` Section 1.2).
  - `2027 fixture elevation offsets apply from 2027-01-01; 2024-2026 baseline is 0 cm` -> **`stated`** (`LPA_Plant_Operations_Charter_2026.pdf` Section 2.1 and `2027_Cell_Fixtures`).
  - `Total risk rate is unweighted sum of the three streams; >= 20.00 inclusive lower bound` -> **`stated`** (`LPA_Ergonomic_Safety_Standard_2027.pdf` Sections 1.2 and 2.1).
- **Prompt-instruction replay (Part B Step 6):** Both sentences in `prompt.txt` are followed literally by the author's solution. No prompt wording points away from the answer.
- **Margin analysis (Part B Step 7):** Excluding the two `SEND_BACK` forks above, 0 of 1,404 defensible cross-specification combinations cross the `20.00` redesign line. Under Part B Step 7's `2 * spread` check, `PUMP-02` (gap `+5.08`, spread `0.80`), `VALV-01` (`+4.22`, spread `1.63`), and `HYDR-06` (`-2.49`, spread `0.71`) clear `2 * spread`, while four cells fall under thin-margin note (`SEAL-07` gap `+1.53` vs spread `1.42`, `ACTU-03` `+1.27` vs `0.64`, `SENS-05` `-1.64` vs `1.09`, `GEAR-04` `-1.67` vs `0.90`).

## Fix

- **Where:** `input_files` (mandatory, drives `SEND_BACK`) and `solution` (answer-block band and documentation cleanup alongside the pack rebuild). No change required to `prompt.txt`.
- **Exact changes in `input_files` (business definitions and data integrity, never stating any modeling method):**
  1. **`LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a):** Clarify the WHAT of Stream 1 in business terms: *"Expected Jan-Dec 2027 reportable musculoskeletal overexertion incidents on cell c per thousand planned 2027 operator-hours, comprising all logged ergonomic overexertion cases in the plant EHS ergonomic incident register across all severity tiers (first-aid modified-duty, medical treatment, and restricted-duty cases)."*
  2. **`ehs_ergonomic_incident_log_2024_2026.csv` (generator data fix):** Generate EHS incident dates weighted by each work order's actual biomechanical hazard (`order_hours * lambda_order`) rather than scattering operator-month counts uniformly across worked days, so that daily-grain `(operator_id, work_date == incident_date)`, single-SKU-day, operator-month, and operator-year analyses all recover the same unbiased slope and designation call. (Alternatively, if monthly cumulative reporting is desired instead of regenerating daily dates, state explicitly in `LPA_Plant_Operations_Charter_2026.pdf` Section 2 that EHS intake dates reflect monthly occupational-health reporting of cumulative strain rather than single-work-order attribution; regenerating daily hazard-weighted incident dates is strongly preferred because it eliminates the artifact cleanly without adding any analytical hint.)
  3. **Optional realism cleanup in `cell_tooling_exposure_2024_2026.csv`:** Reconcile 2024-2026 annual tooling exposure totals with `badge_shift_attendance_log` / `mes_work_order_executions` hours (especially `ACTU-03` and 2024-2025 `HYDR-06`) while keeping `legacy_pneumatic_hours` and `dc_nutrunner_hours` shares and vibration hazards consistent.
- **Exact changes in `solution` (`submission.md`, after the pack fix):**
  1. Widen component bands to cover defensible non-flipping standard rivals (re-computed on the rebuilt pack; on the current cut: S1 `VALV-01` `13.29-14.58`, `ACTU-03` `3.70-4.01`, `SENS-05` `6.68-7.29`, `GEAR-04` `7.42-8.02`; S2 `SENS-05` `8.80-9.39`, `HYDR-06` `5.26-5.67`; S3 `SEAL-07` `7.20-7.95`, `ACTU-03` `3.06-3.32`, `GEAR-04` `3.91-4.26`, `SENS-05` `2.28-2.47`).
  2. Add the 7 combined total risk rates and margins explicitly to Supplementary Questions (in addition to Combine), and state the Step 2 exit-timing convention (preferring continuous-time or end-of-month propagation if rebuilt), pre-2024 shift imputation convention, and Step 3 day-of-year convention in Step-by-Step so the blocks rebuild verbatim with zero guessed boundary rules.
