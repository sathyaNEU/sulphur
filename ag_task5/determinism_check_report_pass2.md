# Holistic Audit v6 (Determinism Mode, Pass 2): ag_task5

- **Audit date:** 2026-12-08
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, and Part B only; no runs supplied)
- **Workspace scope (`manifest.json`):** `ag_task5`, 18 input files
  - `prompt.txt` md5: `6b7e8b798129198fd24077240e40f55b`
  - `target.zip` md5: `3a6454aaba9f7c1cdd3a3b20911c58b7`
  - `submission.md` md5: `7a200becc58d508c5b877a7166b6d458`
  - Answer fields supplied: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW`
- **correctness:** `correct` (all 28 headline figures, fitted parameters, OOT validation metrics, Combine lattice checks, and Alternatives box routes reproduce from `inputs/`; one minor text count error in Step 1 bullet 1 and three minor standalone-rebuild wording omissions in `Step-by-Step`)
- **decision_reproduces:** `yes` (`Mandatory Workstation Redesign`: `PUMP-02`, `VALV-01`, `SEAL-07`, `ACTU-03`; `Routine Ergonomic Monitoring`: `GEAR-04`, `SENS-05`, `HYDR-06`)
- **determinism:** `pinned` (7-cell call is invariant with 0/2,940 designation flips across the cleaned Cartesian grid and 0/6 +/-5% perturbation flips; three defensible, unpinned figure-level forks keep the exact same 7-cell call but fall outside the author's currently typed narrow bands in `submission.md`, requiring `FIX_NOW` band widening in the answer blocks only; thin-margin note on `ACTU-03`, `SEAL-07`, and `SENS-05`)
- **giveaway_check:** `clean` (no input file states the recommendation, total risk rates, or projected cell rates; no hidden Excel sheets, comments, or macros; incidental string hits for `12.31` in SKU specs and `8.04` in shift/order hours are unrelated data values)
- **mismatches:**
  1. **Step 1 bullet 1 operator count wording (minor author text slip):** Author states "140,975 clean executions across 42 SKUs and 458 operators". Clean `mes_work_order_executions_2024_2026.csv` contains **340** unique active 2024-2026 operators (matching `badge_shift_attendance_log_2024_2026.csv`); **458** is the total row count of `operator_anthropometry_roster_2026.csv` (340 active in 2024-2026 + 97 pre-2024 certified exits + 21 newly scheduled 2027 expansion seats). Does not affect any computed figure.
  2. **Step-by-Step standalone-rebuild omissions (Rule 5):** (a) Step 1 bullet 2 writes `units_per_hour` without specifying observed `units_assembled / order_hours` (and `planned_units / planned_hours`) vs `nominal_units_per_hour` (both yield identical 2-decimal cell rates; observed cadence matches all 4 decimals of the fitted slopes `2.4756, 1.0972, 0.1822`); (b) Step 1 bullet 3 cites 2026 OOT cell-by-stature-group MAE `0.65` without naming the `175 cm` stature cutoff; (c) Step 2 bullet 3 omits stating that learning-curve tenure is evaluated at mid-month cumulative shifts (`cum_shifts_end - 0.5 * month_shifts`) in both fitting and projection.
  3. **Valid Route 6 (`V_J3_lad_lad_lad`) binning detail:** Author reports joint LAD totals `VALV-01 22.58, PUMP-02 23.62, ACTU-03 21.16, SEAL-07 21.69`. Quantile-binned weighted LAD reproduces the same 7-cell call and lands inside all bands (`22.29, 23.27, 21.06, 21.49`), differing by `0.10 to 0.35` depending on bin structure because unbinned operator-month counts are zero-inflated.
- **unpinned_forks:** (Zero call-flipping unpinned forks; three non-call-flipping figure-level forks exceed the author's currently typed bands and require `FIX_NOW` band widening in `submission.md`):
  1. **Step 3 tooling-exposure-hours vs planned-operator-hours denominator reconciliation (`0.9590` duty ratio, `NO PIN FOUND`):** Across all 252 cell-months in 2024-2026, `cell_tooling_exposure_2024_2026.csv` total hours (`975,451.62`) equal `95.898%` of `badge_shift_attendance_log_2024_2026.csv` shift-hours (`1,017,176.00`; monthly ratio range `0.9351 to 0.9847`, cell means `0.9576 to 0.9616`, within-cell correlation `+0.40 to +0.65`). `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(c) defines Step 3 per thousand planned 2027 **operator-hours**, and no document fixes 2027 active tooling time at 100% of shift-hours. Over 2024-2026, unscaled tooling rates (`8.9572 / 1.3564`) applied to operator shift-hours predict `6,328.2` events vs `6,070` actual (`+258.2`, `+4.25%`), whereas `0.9590`-scaled rates (`8.5898 / 1.3008` per 1k operator-hours) predict `6,068.6` (`0.02%` error). Scaled pooled Step 3 figures are `SEAL-07 7.71, HYDR-06 5.24, VALV-01 4.58, PUMP-02 4.36, GEAR-04 3.92, ACTU-03 3.12, SENS-05 2.26` (5/7 outside current bands; combined with LRT-supported `p = 0.000084` Cell-FE Poisson gives `VALV-01 4.04, GEAR-04 3.59, ACTU-03 3.04, SEAL-07 7.77`, 7/7 outside current lower bounds). **Call:** identical 7-cell Redesign/Monitoring call (`SEAL-07` total `21.29 >= 20.00`, `ACTU-03` `21.02 >= 20.00`).
  2. **Step 2 joint combination of author-endorsed `badge_km` attrition + `end_of_month` exit timing (`NO PIN FOUND`):** Author endorses Valid Route 3 (`badge_exit_km`) and Valid Route 4 (`end_of_month_exit`) individually, but an analyst applying both simultaneously gets `GEAR-04 6.34 to 6.37` (band `6.42 to 6.84`), `SENS-05 8.69 to 8.75` (band `8.79 to 9.39`), and `SEAL-07 6.68 to 6.73` (band `6.81 to 7.32`). **Call:** identical 7-cell Redesign/Monitoring call (`SEAL-07` total `21.24 >= 20.00`, `ACTU-03` `20.97 >= 20.00`).
  3. **Step 1 proportional order-level Log-Poisson (`S1_prop_log_generic`) and minimal single-SKU Log-Poisson (`S1_1sku_log_minimal`) (`NO PIN FOUND`):** Standard order-level proportional-attribution Log-Poisson GLM on generic biomechanical predictors gives `PUMP-02 13.14` (band `13.28 to 14.11`; all other 6 cells inside), and minimal single-SKU Log-Poisson `[1, mass, overhang, overhang^2]` gives `SENS-05 7.15` (band `6.55 to 7.12`; all other 6 cells inside). Also unshrunk raw cell tooling rates (`S3_raw_cell`) nudge `PUMP-02 4.72` (vs `4.71`), `ACTU-03 3.13` (vs `3.15`), and `GEAR-04 3.73` (vs `3.74`). **Call:** identical 7-cell Redesign/Monitoring call.

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, all three numbered supplementary asks (7 cells each with bands), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternative Answers / Paths` (6 valid routes and 2 tempting wrong approaches) all carry explicit computed figures.
2. **Inputs belong to this task:** PASS. All 18 files belong to Lindholmen Precision Assembly AB (Gothenburg, Sweden), covering 2024-2026 shop-floor operating records (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`; legacy Q1-2024 codes `LPA-C1` through `LPA-C7`), 2022-2026 retrofit commissioning logs, 2027 staffing/allocations/fixture plans, and three out-of-scope distractors explicitly excluded by `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.1 (`LPA_Facility_Energy_Audit_2026.pdf`, `plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`).

---

## Part A: Solution Correctness

### Independent Derivation & Completeness

All asked items in `prompt.txt` (7 designations, 3 component rates per cell, total risk rate against the `20.00` redesign threshold) appear in the written answer (`Supplementary Questions` lists all 21 component rates with bands and references `Combine` for the 7 combined total risk rates and margins).

Blind independent derivation from `inputs/` before reproducing the author's exact specifications confirmed the core physical mechanisms across all three independent streams:
- **Step 1 (MSD overexertion):** Single-SKU days (`113,325 / 140,975 = 80.4%` of clean MES rows, where incident-to-SKU attribution is exact) show MSD hazard flat near `3.9 to 4.0` per 1,000 hrs when `mount_height <= shoulder_height`, rising convexly to `37.04` per 1,000 hrs for overhang `> 35 cm`. Both a model-free single-SKU generic Log-Poisson GLM (`PUMP-02 13.51, VALV-01 12.25, GEAR-04 7.60, SENS-05 7.08, HYDR-06 6.46, SEAL-07 6.56, ACTU-03 3.79`) and a 4-df natural cubic spline GAM (`PUMP-02 13.90, VALV-01 12.31, GEAR-04 7.59, SENS-05 6.98, HYDR-06 6.60, SEAL-07 6.41, ACTU-03 3.83`) independently land inside every single author band (`0/7` out) without using the author's custom torque formula.
- **Step 2 (Cognitive assembly error):** Direct badge-log exit hazard (`2024-01` to `2026-11` person-months) independently confirms sharp cell attrition divergence (`ACTU-03 51.33%, SENS-05 33.70%, SEAL-07 24.05%, GEAR-04 11.87%, PUMP-02 8.77%, VALV-01 7.10%, HYDR-06 1.63%`), closely matching certification-vintage MLE; `HYDR-06` expanded from 16 to 34 seats in Jan-Apr 2026 (18 novices causing its transient `11.02` 2026 defect rate that decays as the cohort matures in 2027), while `ACTU-03` expands from 26 to 42 seats in 2027 under ~50% annual turnover. Continuous-time ODE propagation with direct badge-KM attrition independently reproduces all 7 cells inside the author's bands (`ACTU-03 14.16, SENS-05 8.92, SEAL-07 6.86, GEAR-04 6.43, VALV-01 5.60, PUMP-02 5.42, HYDR-06 5.42`).
- **Step 3 (Hand-arm tooling vibration):** Nonparametric exact subgroup means on `past_tooling_retrofit_log_2022_2026.csv` (`(NO, 0)`: `n = 81`, mean `0.520` mo; `(YES, 5)`: `n = 10`, mean `9.337` mo) confirm the massive interlock-by-PLC slippage interaction (`SEAL-07 8.23, SENS-05 2.35` on tooling hours, both inside the author's bands). However, reconciling `cell_tooling_exposure_2024_2026.csv` hours (`975,451.62`) against `badge_shift_attendance_log_2024_2026.csv` operator-hours (`1,017,176.00`) surfaced the systematic `0.9590` tooling-to-shift-hour ratio documented in Part B.

### figures_checked

| Item / Cell | Derived Value (Author Method) | Author Value | Status |
|---|---|---|---|
| **S1 MSD: PUMP-02** | 13.70 (`13.6986`) | 13.70 (13.28 to 14.11) | agree |
| **S1 MSD: VALV-01** | 12.31 (`12.3144`) | 12.31 (11.78 to 12.69) | agree |
| **S1 MSD: GEAR-04** | 7.53 (`7.5270`) | 7.53 (7.30 to 7.80) | agree |
| **S1 MSD: SENS-05** | 6.76 (`6.7569`) | 6.76 (6.55 to 7.12) | agree |
| **S1 MSD: HYDR-06** | 6.60 (`6.5980`) | 6.60 (6.40 to 6.80) | agree |
| **S1 MSD: SEAL-07** | 6.48 (`6.4803`) | 6.48 (6.28 to 6.68) | agree |
| **S1 MSD: ACTU-03** | 3.72 (`3.7241`) | 3.72 (3.47 to 3.87) | agree |
| **S2 Cog: ACTU-03** | 14.17 (`14.1703`) | 14.17 (13.74 to 14.60) | agree |
| **S2 Cog: SENS-05** | 9.12 (`9.1153`) | 9.12 (8.79 to 9.39) | agree |
| **S2 Cog: SEAL-07** | 7.11 (`7.1055`) | 7.11 (6.81 to 7.32) | agree |
| **S2 Cog: GEAR-04** | 6.64 (`6.6398`) | 6.64 (6.42 to 6.84) | agree |
| **S2 Cog: VALV-01** | 5.58 (`5.5796`) | 5.58 (5.31 to 5.96) | agree |
| **S2 Cog: PUMP-02** | 5.47 (`5.4747`) | 5.47 (5.26 to 5.64) | agree |
| **S2 Cog: HYDR-06** | 5.46 (`5.4597`) | 5.46 (5.26 to 5.68) | agree |
| **S3 Tool: SEAL-07** | 8.04 (`8.0358`) | 8.04 (7.79 to 8.28) | agree |
| **S3 Tool: HYDR-06** | 5.46 (`5.4608`) | 5.46 (5.29 to 5.76) | agree |
| **S3 Tool: VALV-01** | 4.78 (`4.7768`) | 4.78 (4.21 to 4.93) | agree |
| **S3 Tool: PUMP-02** | 4.55 (`4.5487`) | 4.55 (4.41 to 4.71) | agree |
| **S3 Tool: GEAR-04** | 4.09 (`4.0927`) | 4.09 (3.74 to 4.22) | agree |
| **S3 Tool: ACTU-03** | 3.26 (`3.2566`) | 3.26 (3.15 to 3.36) | agree |
| **S3 Tool: SENS-05** | 2.35 (`2.3543`) | 2.35 (2.28 to 2.60) | agree |
| **Total: PUMP-02** | 23.72 (`23.7220`, Redesign) | 23.72 (Redesign) | agree |
| **Total: VALV-01** | 22.67 (`22.6708`, Redesign) | 22.67 (Redesign) | agree |
| **Total: SEAL-07** | 21.62 (`21.6216`, Redesign) | 21.62 (Redesign) | agree |
| **Total: ACTU-03** | 21.15 (`21.1510`, Redesign) | 21.15 (Redesign) | agree |
| **Total: GEAR-04** | 18.26 (`18.2595`, Monitoring) | 18.26 (Monitoring) | agree |
| **Total: SENS-05** | 18.23 (`18.2265`, Monitoring) | 18.23 (Monitoring) | agree |
| **Total: HYDR-06** | 17.52 (`17.5185`, Monitoring) | 17.52 (Monitoring) | agree |
| **Planned 2027 Hours** | 397,760 (alloc sum 397,760.00) | 397,760 | agree |
| **S1 Fitted Params** | `[2.4756, 1.0972, 0.1822]` | `2.4756, 1.0972, 0.1822` | agree |
| **S1 Clean Counts** | 190 dupes, 140,975 rows, 42 SKUs, **340** MES ops (458 roster), 6,615 EHS | 190 dupes, 140,975 rows, 42 SKUs, **458** ops, 6,615 EHS | minor text mismatch (340 vs 458) |
| **S2 Clean Counts** | 215 dupes, 127,147 shifts, 18.37 sh/mo, 437 certs, 7,349 QA | 215 dupes, 127,147 shifts, 18.37 sh/mo, 437 certs, 7,349 QA | agree |
| **S2 Annual Attrition** | `50.13, 34.27, 25.45, 13.78, 8.90, 6.46, 2.08%`; pool `21.28%` | `50.13, 34.27, 25.45, 13.78, 8.90, 6.46, 2.08%`; pool `21.28%` | agree |
| **S2 Learning Curve** | `err_asym 3.3120, err_nov 25.7451, tau 149.39` | `3.3120, 25.7451, 149.39` | agree |
| **S3 Pooled Rates & OLS** | `8.96, 1.36`; OLS `[0.5231, 1.0885, 0.0919, 1.3912]`, `SEAL-07 9.03 mo (87.88%)`, `SENS-05 0.52 mo (13.13%)` | `8.96, 1.36`; OLS `[0.5231, 1.0885, 0.0919, 1.3912]`, `9.03 mo (87.88%)`, `0.52 mo (13.13%)` | agree |
| **OOT Validation (F1, F2, F3)** | F1 `0.651` (175 cm split), F2 `0.369` vs `1.796` / `1.833`, F3 `0.818` vs `5.325` / `3.740` / `4.013` | F1 `0.65`, F2 `0.37` vs `1.80` / `1.83`, F3 `0.82` vs `5.33` / `3.74` / `4.01` | agree |
| **Combine Lattice** | Omit S1 (`id_ll` mass): `VALV 17.11, PUMP 17.00`; Omit S2 (zero attr): `ACTU 17.80, SEAL 19.39`; Omit S3 (plant mean): `SEAL 17.71` | `17.11, 17.00`; `17.80, 19.39`; `17.71` | agree |
| **Alternatives Box (6 Valid + 2 Wrong)** | V1 `12.34, 13.72, 7.45`; V2 `11.78, 13.47, 7.51`; V3 `14.19, 8.99`; V4 `13.90, 8.80`; V5 `8.08, 2.43`; V6 binned LAD `22.29, 23.27, 21.06, 21.49`; WA1 `16.59, 16.25, 19.23, 16.24`; WA2 `13.08, 12.37, 18.31, 16.84, 23.88, 22.34` | V1 `12.34, 13.73, 7.44`; V2 `11.78, 13.47, 7.51`; V3 `14.18, 9.02`; V4 `13.90, 8.80`; V5 `8.08, 2.43`; V6 `22.58, 23.62, 21.16, 21.69`; WA1 `16.58, 16.25, 19.25, 16.23`; WA2 `13.08, 12.37, 18.31, 16.84, 23.88, 22.34` | agree (V6 bin-sensitive by 0.10 to 0.35; same call) |

### Internal Consistency & Gate A/B Checks

- All figures agree across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, `Combine`, and `Alternatives`. Unrounded component sums equal every reported total (`SEAL-07`: `6.4803 + 7.1055 + 8.0358 = 21.6216 -> 21.62`).
- Gate A grain check: `mes_work_order_executions_2024_2026.csv` and `badge_shift_attendance_log_2024_2026.csv` match 1:1 on `(date, cell_id, operator_id)` across all 127,147 operator-days (`max hours diff = 1.78e-15`), `6,615/6,615` EHS incidents match MES operator-days, and `7,349/7,349` QA defects match badge operator-days.
- Gate B vocabulary check: Every distinctive term in `Final Recommendation` (`Mandatory Workstation Redesign`, `Routine Ergonomic Monitoring`, all 7 cell codes) appears verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf`.

---

## Part B: Determinism

### 1. Committed Answer & Deciding Steps

Committed recommendation: `Mandatory Workstation Redesign` (`>= 20.00` events per 1,000 planned 2027 operator-hours) for `PUMP-02` (`23.72`), `VALV-01` (`22.67`), `SEAL-07` (`21.62`), and `ACTU-03` (`21.15`); `Routine Ergonomic Monitoring` (`< 20.00`) for `GEAR-04` (`18.26`), `SENS-05` (`18.23`), and `HYDR-06` (`17.52`).

Three independent deciding steps separate the committed call from tempting shortcuts:
- **Step 1:** Individual operator-to-SKU overhead clearance plus 2027 fixture elevation offsets (`VALV-01 +8 cm`, `GEAR-04 -11 cm`) vs trailing 2026 EHS rates or part-mass-only models (`VALV-01` and `PUMP-02` flip below 20.00; `GEAR-04` flips above 20.00).
- **Step 2:** Cell-specific operator attrition combined with tenure learning curve and 2027 seat expansion (`ACTU-03` 26 -> 42 seats) vs zero/pooled attrition or trailing 2026 QA rates (`ACTU-03` and `SEAL-07` flip below 20.00; `HYDR-06` flips above 20.00).
- **Step 3:** Safety-interlock by PLC-revalidation slippage interaction on approved 2027 retrofits vs scheduled dates or uniform mean delay (`SEAL-07` flips below 20.00).

### 2. Evidence: Exhaustive Fork Table (32 Computed Forks + 2,940-Combo Cartesian Grid)

All forks were executed in `work/` with `python3 -I` directly on `inputs/`. Every fork is checked against both the 7-cell Redesign/Monitoring call and the author's stated bands.

| # | Class / Step | Alternative Method / Reading | Source | Key Computed Figures | Call Flips? | Outside Current Band? | Pin / Data Refutation |
|---|---|---|---|---|---|---|---|
| 1 | S1 Scope | Lost-time EHS only (`lost_time_case == YES`) | Choice point | PUMP `2.01`, VALV `1.82`, ACTU `0.65` | Yes | 7/7 | **Stated pin:** `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2(a) ("all severity tiers: first-aid modified duty, medical treatment, and restricted duty") |
| 2 | S1 Scope | Medical + Restricted EHS only (drop first-aid) | Choice point | PUMP `6.16`, VALV `5.54`, GEAR `3.31` | Yes | 7/7 | **Stated pin:** `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.2(a) |
| 3 | S1 Grain | Daily operator-day additive Poisson (`V_S1_daily_id_poisson`) | Box valid | PUMP `13.72`, VALV `12.34`, GEAR `7.45` | No | 0/7 | Valid route; inside all bands |
| 4 | S1 Grain | Single-SKU-day only additive Poisson (`80.4%` exact-attribution days) | Choice point | PUMP `13.79`, VALV `12.40`, GEAR `7.48` | No | 0/7 | Valid route; inside all bands |
| 5 | S1 Grain / Link | Single-SKU-day generic Log-Poisson `[1, m, oh, oh^2, oh*m, oh^2*m, r, u]` | You (indep) | PUMP `13.51`, VALV `12.25`, SENS `7.08` | No | 0/7 | Strongest standard rival (no custom torque formula); inside all bands |
| 6 | S1 Grain / Link | Daily exact-order-sum Log-Poisson full generic features | Choice point | PUMP `13.39`, VALV `12.15`, SENS `7.08` | No | 0/7 | Valid route; inside all bands |
| 7 | S1 Grain / Link | Daily exact-order-sum Log-Poisson no reach/cadence (`V_S1_daily_log_poisson`) | Box valid | PUMP `13.47`, VALV `11.78`, GEAR `7.51`, SENS `7.12` | No | 0/7 | Valid route; inside all bands |
| 8 | S1 Attribution | Order-level proportional-hours additive Poisson | Choice point | PUMP `13.44`, VALV `12.11`, GEAR `7.44` | No | 0/7 | Valid route; inside all bands |
| 9 | S1 Attribution | Order-level proportional-hours generic Log-Poisson | Choice point | PUMP `13.14`, VALV `11.90`, SENS `7.07` | No | **1/7** (`PUMP 13.14 < 13.28`) | **NO PIN FOUND** (non-call-flipping; close via `FIX_NOW` band `13.10 to 14.11`) |
| 10 | S1 Minimal GLM | Single-SKU-day minimal Log-Poisson `[1, mass, oh, oh^2]` | Choice point | PUMP `13.47`, VALV `11.88`, SENS `7.15` | No | **1/7** (`SENS 7.15 > 7.12`) | **NO PIN FOUND** (non-call-flipping; close via `FIX_NOW` band `6.55 to 7.16`) |
| 11 | S1 Nonparametric | Single-SKU 4-df natural cubic spline GAM (Log-Poisson) | You (indep) | PUMP `13.90`, VALV `12.31`, SENS `6.98`, ACTU `3.83` | No | 0/7 | Strongest nonparametric smooth rival; inside all bands |
| 12 | S1 ML Trees | Tuned / monotone Poisson GBM (`HistGradientBoostingRegressor`) & RF | You (indep) | GBM: PUMP `12.60`, VALV `11.88`, ACTU `4.06`; RF: PUMP `13.08` | No | 2/7 to 4/7 | **Data diagnostic:** tree leaves attenuate Top-5% overhang tail by `-11.4%` (`pred 23.87` vs `act 26.94`) and worsen 2026 OOT MAE (`0.836` vs `0.651` / `0.689`); still 0 call flips |
| 13 | S1 Link / Grain | Operator-month Log-Poisson / NegBin (consistent operator grain) | Choice point | PUMP `16.07`, VALV `12.49`, HYDR `5.91`, SEAL `6.05` | No | 4/7 | **Data diagnostic:** worse 2024-2026 Poisson deviance by `+64.4` despite +5 df (`7808.4` vs `7744.0`) and super-exponentially extrapolates past operator-month `oh^2` support (`1560.7` vs `1409.3`); SKU-grain log-link has no blowup |
| 14 | S1 Estimator | Exposure-weighted OLS (WLS) / Cell-FE additive Poisson | Choice point | WLS: PUMP `13.67`, VALV `12.29`; Cell-FE: PUMP `13.17`, GEAR `8.22` | No | WLS 0/7; FE 4/7 | WLS inside all bands; Step 1 Cell-FE LRT is non-significant (`2*dLL = 10.65, df = 6, p = 0.0997`) |
| 15 | S1 Inputs / Window | Nominal UPH; post-cutover (`>= 2024-04`); `2025-2026`; uncleaned MES dupes | Choice point | PUMP `13.63 to 13.79`, VALV `12.25 to 12.42` | No | 0/7 | All 4 stay inside all bands |
| 16 | S1 Wrong Approaches | Part-mass-only (`id_ll` / log-mass); trailing 2026 EHS; ignore 2027 fixtures | Box wrong / Notes | Mass: VALV `6.76`, PUMP `6.98`; Trail26: VALV `3.88`, PUMP `3.91`, GEAR `14.73`; NoFix: VALV `8.35`, GEAR `13.67` | Yes | 2/7 to 7/7 | **Data + Stated pin:** `LPA_Plant_Operations_Charter_2026.pdf` Sec 2.1 + `2027_Cell_Fixtures` mandate 2027 offsets; ignoring individual overhead pairing violates standard biomechanical confounding adjustment and fails 2026 OOT F1 (`1.94 / 1.72` vs `0.65`) |
| 17 | S2 Attrition | Direct badge-log KM attrition (`35-mo` & `36-mo`, `V_S2_badge_exit_km`) | Box valid / You | 35-mo: ACTU `14.27`, SENS `9.06`, SEAL `6.97`; 36-mo: `14.19, 8.99, 6.92` | No | 0/7 | Strongest standard rival; inside all bands |
| 18 | S2 Timing | End-of-month exit propagation (`V_S2_end_of_month_exit`) | Box valid | ACTU `13.90`, SENS `8.80`, SEAL `6.84` | No | 0/7 | Valid route; inside all bands |
| 19 | S2 Timing | Continuous-time ODE (`365` daily steps/yr, cert MLE & badge KM) | Choice point | Cert ODE: ACTU `14.06`, SENS `8.97`; KM ODE: `14.16, 8.92` | No | 0/7 | Strongest continuous-time rival; inside all bands |
| 20 | S2 Joint Valid | **Badge-log KM (`35-mo` / `36-mo`) + End-of-month exit propagation** | Choice point | GEAR `6.34 to 6.37`, SENS `8.69 to 8.75`, SEAL `6.68 to 6.73` | No | **3/7** (`GEAR, SENS, SEAL` below lower bound) | **NO PIN FOUND** (combines two author-endorsed valid routes; non-call-flipping; close via `FIX_NOW` lower-bound widening) |
| 21 | S2 Survival / Window | Exact-days cert MLE; `2025-2026` badge KM; EB-shrunk attrition; Weibull hazard | Choice point | ACTU `14.05 to 14.28`, SENS `9.01 to 9.10` | No | 0/7 | All inside bands; Weibull vs constant hazard LRT `k = 1.056, p = 0.6931` confirms constant hazard |
| 22 | S2 Curve & Tenure | Power-law LC; Weibull LC; 5-df cubic spline LC; `2024+` certs only (no pre-2024 imputation); calendar-month tenure; start/end consistent tenure; `18.333` sh/mo | Choice point | ACTU `14.08 to 14.18`, SENS `8.99 to 9.15`, SEAL `6.94 to 7.14` | No | 0/7 | All 7 curve/tenure variants stay inside every band; Step 2 Cell-FE LRT `p = 0.4026` (noise) |
| 23 | S2 Stochastic MC | Daily/monthly discrete-event Monte Carlo across seeds `11, 42, 99` (2,000 paths) | Reproducibility | ACTU `14.15 to 14.17`, SENS `9.06 to 9.12`, SEAL `7.08 to 7.11` | No | 0/7 | Seed-invariant; identical to deterministic expectation |
| 24 | S2 Roster Boundary | Treating 5 uncertified 2027 expansion ops (`hire_year` 2025/2026) as experienced | Choice point | ACTU `13.38`, VALV `5.17` | No | 2/7 | **Stated pin:** `LPA_Plant_Operations_Charter_2026.pdf` Sec 2.2 ("initial cell certification date before first shift entry"); all 21 expansion ops have 0 certs and 0 prior assembly shifts |
| 25 | S2 Wrong Approaches | Zero attrition; uniform plant pooled attrition (`21.28%`); trailing 2026 QA | Box wrong / Notes | Zero: ACTU `10.82`, SENS `6.24`; Pool: ACTU `12.10`, HYDR `7.10`; Trail26: ACTU `11.63`, HYDR `11.02` | Yes | 6/7 to 7/7 | **Standard practice + Data check:** ignoring 2% to 50% observed cell turnover heterogeneity or transient 2026 `HYDR-06` expansion violates survival/cohort accounting and fails 2026 OOT F2 (`1.80 / 1.83` vs `0.37`) |
| 26 | S3 Denominator | **Operator-hour duty-cycle scaling (`0.9590` pooled / cell-specific `texp/badge`)** | You (indep) | SEAL `7.71`, HYDR `5.24`, VALV `4.58`, PUMP `4.36`, GEAR `3.92`, ACTU `3.12`, SENS `2.26` | No | **5/7** (`SEAL, HYDR, PUMP, ACTU, SENS` below lower bound) | **NO PIN FOUND** (reconciles 2024-2026 events to `6,068.6` vs `6,070` actual vs `+258.2` bias unscaled; non-call-flipping; close via `FIX_NOW` lower-bound widening) |
| 27 | S3 Cell Rates | EB shrinkage (`V_S3_eb_cell_shrinkage`), Cell-FE Poisson (`LRT p = 0.000084`), **Cell-FE + `0.959` duty**, Raw cell rates | Box valid / Choice point | EB: `8.08, 2.43`; FE: `8.10, 4.22, 2.60`; FE+duty: `VALV 4.04, GEAR 3.59, ACTU 3.04, SEAL 7.77`; Raw: `PUMP 4.72, GEAR 3.73, ACTU 3.13` | No | EB/FE 0/7; FE+duty 7/7; Raw 3/7 | **NO PIN FOUND** against Cell-FE+duty or raw cell rates (LRT `2*dLL = 28.25, p = 0.000084` confirms real cell heterogeneity; non-call-flipping; close via `FIX_NOW` band widening) |
| 28 | S3 Slippage Model | Subgroup exact means / medians; DC-only OLS; full-covariate OLS; LAD; Huber; Gamma log-GLM; RF; direct days OLS; `2024-2026` retrofits only | Choice point | SEAL `7.94 to 8.26`, SENS `2.28 to 2.36` | No | 0/7 | All 10 slippage estimators land inside every band (OOT F3 RMSE `0.818 to 0.868` mo) |
| 29 | S3 Calendar | `0`-indexed DOY; `30.0` days/month; Swedish working days (`253` wkdays in 2027) | Choice point | 0-idx: `8.01, 2.33`; 30d: `7.95, 2.35`; SE wkdays: `8.03, 2.29` | No | 0/7 | All 3 calendar conventions stay inside every band |
| 30 | S3 Scope | Include superseded `DRAFT_2026` capital plan rows | Choice point | SEAL `7.29`, HYDR `4.61`, SENS `1.99` | No | 3/7 | **Stated pin:** `LPA_Ergonomic_Safety_Standard_2027.pdf` Sec 1.1 ("Only approved 2027 capital ergonomics projects (`plan_status = APPROVED_2027`) enter the 2027 baseline; preliminary earlier capital drafts (`DRAFT_2026`) ... lie outside the scope") |
| 31 | S3 Wrong Approaches | Scheduled dates (0 delay); plant mean (`2.85` mo); DC mean (`3.51` mo); additive OLS no interaction | Box wrong / Notes | Sched: SEAL `2.31`, SENS `2.02`; Plant: `4.12, 3.83`; DC: `4.54, 4.25`; NoInt: `7.71, 2.07` | Yes (except NoInt) | 2/7 | **Standard practice + Data check:** ignoring the `interlock * plc_steps` delay structure (`0.52` vs `9.34` mo empirical means; `R^2 = 0.9705`) fails 2026 OOT F3 (`5.33 / 3.74 / 4.01 / 1.07` vs `0.82` mo) |
| 32 | Full Cartesian Grid | `15` Step 1 x `14` Step 2 x `14` Step 3 (`2,940` combos, incl. GBM, duty-scaling, Cell-FE+duty, badge-KM+endExit) + `6` +/-5% perturbations | Stability check | **0 / 2,940 flips**; **0 / 6 +/-5% flips**; Redesign min `20.06` (`20.58` core), Monitoring max `18.96` (`18.86` core) | **No (0 flips)** | Band gaps listed above | Call is completely invariant across all defensible cross-step combinations |

### 3. Convention Check (Part B Step 5)

- **Scope, threshold, entities, window, cutover, fixtures, qualification semantics, severity tiers, approved capital filter:** All **stated** verbatim in `LPA_Ergonomic_Safety_Standard_2027.pdf` and `LPA_Plant_Operations_Charter_2026.pdf`. No contradictions between documents or between documents and data.
- **Tooling exposure hours (`cell_tooling_exposure_2024_2026.csv`) vs operator shift-hours (`badge_shift_attendance_log_2024_2026.csv`) (`0.9590` ratio):** **Unstated** (no PDF addresses whether 2027 active tooling hours equal 100% or 95.9% of planned operator-hours). Because it does **not** flip any Redesign/Monitoring call and a modest lower-bound widening cleanly covers it while still excluding every wrong shortcut, it is closed in `submission.md` (`FIX_NOW`).
- **Discrete monthly attrition timing (`start_of_month` vs `end_of_month` vs `continuous ODE`) and attrition estimator (`cert_mle` vs `badge_km`):** **Unstated** modeling choices; none flips any call, and widening three Step 2 lower bounds by `0.09 to 0.14` absorbs their joint combination (`FIX_NOW`).

### 4. Prompt-Instruction Replay (Part B Step 6)

1. `"What 2027 workstation designation does each Lindholmen Precision Assembly Gothenburg cell earn, mandatory workstation redesign or routine ergonomic monitoring?"`: Literal solver evaluates all 7 cells listed in `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.1 over 1 Jan to 31 Dec 2027 against the `>= 20.00` threshold in Section 2.1. Author follows literally. PASS.
2. `"Back the designations in a linked Excel workbook for the 2027 workplace ergonomics inspection showing each cell's projected 2027 musculoskeletal overexertion rate, cognitive assembly error rate, and hand-arm tooling incident rate alongside its total risk rate against the redesign line."`: Literal solver delivers a linked Excel workbook containing all three projected component rates, total risk rate, threshold margin, and designation per cell in units of expected 2027 events per 1,000 planned 2027 operator-hours (Section 1.2 & 2.2). Author follows literally. PASS.

### 5. Margin Analysis (Part B Step 7)

Across the core well-specified Cartesian grid (excluding the refuted `S2_5hired_vet` speculation, `13` Step 1 x `13` Step 2 x `14` Step 3 = `2,366` combinations, including `0.9590` duty-cycle scaling, Cell-FE+duty, and `badge_km + endExit`):
- **No defensible variant crosses the `20.00` threshold or changes any cell's designation** (`0 / 2,940` flips even including stress-test variants).
- **Thin-margin note (improve only, not a fail):** Three boundary cells have `base_gap < 2 * spread` across the full defensible Cartesian grid:
  - `ACTU-03` (Redesign): base `21.15` (`+1.15`), core Cartesian range `[20.58, 21.39]` (spread `0.81`, worst clearance `+0.58`, `gap/spread = 1.42`).
  - `SEAL-07` (Redesign): base `21.62` (`+1.62`), core Cartesian range `[20.80, 21.94]` (spread `1.15`, worst clearance `+0.80`, `gap/spread = 1.41`).
  - `SENS-05` (Monitoring): base `18.23` (`-1.77`), core Cartesian range `[17.65, 18.86]` (spread `1.20`, worst clearance `+1.14`, `gap/spread = 1.47`).

### 6. Reproducibility & Data Anomalies (Part B Steps 9-10)

- **Reproducibility:** The author's primary solution is 100% deterministic (zero random draws). Independent stochastic Monte Carlo verification of Step 2 across three random seeds (`11, 42, 99`; 2,000 paths each) reproduced identical 2-decimal cell rates and 0 designation flips.
- **Data anomalies:**
  - `190` exact duplicate rows in `mes_work_order_executions_2024_2026.csv` and `215` exact duplicate rows in `badge_shift_attendance_log_2024_2026.csv`: forced by exact row/ID duplication (and keeping MES duplicates moves Step 1 by `<= 0.03`, staying inside all bands).
  - Q1-2024 legacy cell codes (`LPA-C1..C7`): pinned by `LPA_Plant_Operations_Charter_2026.pdf` Section 1.2 and `cell_code_crosswalk.csv`.
  - `3` superseded `DRAFT_2026` rows in `capital_ergonomics_plan_2027.xlsx`: pinned out of scope by `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.1.
  - `21` newly scheduled 2027 operators in `2027_Work_Allocations` (0 certs, 0 badge shifts, 5 with `hire_year` 2025/2026): pinned to novice cell tenure `0` by `LPA_Plant_Operations_Charter_2026.pdf` Section 2.2 (initial cell certification before first shift entry).
  - `cell_tooling_exposure_2024_2026.csv` hours at `95.90%` of `badge_shift_attendance_log_2024_2026.csv` shift-hours: unpinned, non-call-flipping; closed by `FIX_NOW` Step 3 band widening below.

---

## Fix

- **Where:** `solution` (`submission.md` answer blocks only; **no changes** to `prompt.txt` or `target.zip`).
- **Exact changes required (`FIX_NOW`):**
  1. **Widen stated supplementary bands in `Supplementary Questions` and `Step-by-Step` (verified to admit 100% of clean defensible routes while still excluding all wrong approaches on key deciding cells):**
     - **Step 1 (Ask 1):**
       - `PUMP-02`: `13.28 to 14.11` -> `13.10 to 14.11` (admits proportional order-level Log-Poisson `13.14`; still excludes mass-only `6.98 / 9.57` and trailing `3.91`).
       - `SENS-05`: `6.55 to 7.12` -> `6.55 to 7.16` (admits minimal single-SKU Log-Poisson `7.15`).
     - **Step 2 (Ask 2):**
       - `GEAR-04`: `6.42 to 6.84` -> `6.33 to 6.84` (admits joint `badge_km + end_of_month` `6.34 to 6.37`; still excludes zero attrition `5.51`, pooled attrition `7.29`, trailing `5.06`).
       - `SENS-05`: `8.79 to 9.39` -> `8.68 to 9.39` (admits joint `badge_km + end_of_month` `8.69 to 8.75`; still excludes zero attrition `6.24`, pooled `7.95`, trailing `9.52`).
       - `SEAL-07`: `6.81 to 7.32` -> `6.67 to 7.32` (admits joint `badge_km + end_of_month` `6.68 to 6.73`; still excludes zero attrition `4.87`, trailing `8.49`).
     - **Step 3 (Ask 3):**
       - `VALV-01`: `4.21 to 4.93` -> `4.04 to 4.93` (admits Cell-FE + `0.959` operator-hour duty scaling `4.04`).
       - `PUMP-02`: `4.41 to 4.71` -> `4.35 to 4.72` (admits `0.959` duty scaling `4.36` and raw cell rate `4.72`).
       - `SEAL-07`: `7.79 to 8.28` -> `7.70 to 8.28` (admits `0.959` duty scaling `7.71`; still excludes scheduled `2.31`, plant mean `4.12`, DC mean `4.54`).
       - `ACTU-03`: `3.15 to 3.36` -> `3.04 to 3.36` (admits `0.959` duty scaling `3.12`, raw cell `3.13`, and Cell-FE + duty `3.04`).
       - `GEAR-04`: `3.74 to 4.22` -> `3.59 to 4.22` (admits Cell-FE + duty `3.59` and raw cell `3.73`).
       - `SENS-05`: `2.28 to 2.60` -> `2.25 to 2.60` (admits `0.959` duty scaling `2.26`; still excludes scheduled `2.02`, plant mean `3.83`, DC mean `4.25`, additive no-interaction `2.07`).
       - `HYDR-06`: `5.29 to 5.76` -> `5.23 to 5.76` (admits `0.959` duty scaling `5.24`).
  2. **Add operator-hour duty-cycle scaling note in `Alternative Answers / Paths`:** Note under Valid Routes (or alongside Route 5) that reconciling historical tooling-exposure hours (`975,451.62`) to badge operator shift-hours (`1,017,176.00`, factor `0.9590`) yields `SEAL-07 7.71`, `HYDR-06 5.24`, `VALV-01 4.58`, `PUMP-02 4.36`, `GEAR-04 3.92`, `ACTU-03 3.12`, `SENS-05 2.26` with the exact same 7-cell Redesign/Monitoring call (`SEAL-07` total `21.29`, `ACTU-03` `21.02`).
  3. **Fix Step-by-Step standalone-rebuild precision (Rule 5):**
     - Step 1 bullet 1: change "across 42 SKUs and 458 operators" to "across 42 SKUs and 340 active 2024-2026 operators, linked to the 458-operator `operator_anthropometry_roster_2026.csv`".
     - Step 1 bullet 2-3: state that `units_per_hour` uses observed `units_assembled / order_hours` (`planned_units / planned_hours` in 2027) and that the 2026 OOT stature-group split uses the `175 cm` threshold.
     - Step 2 bullet 3: state that the learning curve is evaluated at mid-month cumulative shifts (`cum_shifts_end - 0.5 * month_shifts`) in both fitting and 2027 monthly propagation.
