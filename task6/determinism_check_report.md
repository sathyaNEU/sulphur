# Determinism Audit Report: task6 (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 (Step 0, Part A, and Part B, plus Gates A to E supplement), 2026-12-12; `prompt.txt` `c1cb7cb8820cd4b49465bd1b130763f9`, `target.zip` `fbb2f7beb525d5bc20b8c9e7c2edae1d`, `submission.md` `887fe66c96fbb466f021e80d7db07ff3`; pre-platform pass (no model runs yet).

## Summary Verdict and Disposition

- **Verdict**: `NOT_DETERMINISTIC` (with `SOLUTION_WRONG` answer-block defects in Q4a, Q4b, Q4d, and undocumented over-correction benchmarks)
- **Disposition**: `SEND_BACK` (one unpinned input-document boundary condition in `danube_fy2028_underwriting_basis.pdf` Section 2.3 that flips Centrifugal Pumps from Cede to Co-Insure under literal calendar-year trajectory evaluation and moves 5 of 7 graded R3 figures outside their bands even under fiscal-year rotation, plus `FIX_NOW` corrections to `submission.md` for verifiable arithmetic/leakage errors in Q4a/Q4b/Q4d and missing specification details)

### Audit Lines

- **correctness**: `minor_errors` (all 7 classes' R1, R2, steady-state R3, composite L_g, and FY2028 tier calls reproduce independently inside the stated bands, and all primary/partial shortcut R1/R2/R3 estimates and 2026 verification RMSEs for the fitted models match; however, Q4a, Q4b, Q4d, and Alternatives Wrong Approach 2 contain verifiable errors on two partial-repair 2026 verification benchmarks, and the "over-correction" benchmarks and Step 3 baseline initialization cannot be rebuilt from the written blocks without guessing)
- **figures_checked**: 98 deciding, valid-route, shortcut, verification, and composite figures independently recomputed in `python3 -I` from the 14 shipped input files
- **mismatches**:
  1. **Q4a & Wrong Approach 2 (Step 1 pooled national arrival-ratio MMPP 2026 RMSE)**: Author reports `15.03 pp` (identical to raw visit shares, Voronoi, LOCF, and non-informative CTMC). Exact 2024 to 2025 training yields pooled ratio `nu_1 / nu_0 = 0.7486` and 2026 90-day next-visit contrast RMSE = **`13.61 pp`** (`14.30 pp` for a single pooled national MMPP); `15.03 pp` is uniquely the zero-contrast (`nu_1 = nu_0`) RMSE.
  2. **Q4b & Wrong Approach 2 (Step 2 pooled national shared-gamma 2026 Edition-3 RMSE)**: Author states the verification is `"trained on 2024 to 2025 Editions 1 and 2"` and reports `8.35 pp`. Strict training on 2024 to 2025 Editions 1 and 2 (`WS_1, WS_2`, `gamma = 0.4043`) yields **`12.81 pp`**. The reported `8.35 pp` reproduces ONLY by fitting shared-gamma on all three editions across all three years 2024 to 2026 (`gamma = 0.4148`), leaking both Edition 3 and the held-out 2026 evaluation data into training (training on 2024 to 2025 all three editions yields `8.39 pp`, still leaking Edition 3).
  3. **Q4d (Composite normalized 2026 verification error ratio for one-fact partial repairs)**: Author reports `9.47 times`, computed directly from the misstated Q4a (`15.03/3.39`) and leaked Q4b (`8.35/1.66`) plus `5.842/0.308`. With strictly out-of-sample figures (`13.61/3.39`, `12.81/1.66`, `5.844/0.308`), the true ratio is **`10.23 times`**.
  4. **Undocumented "over-correction" benchmarks (Q4a `12.60 pp`, Q4b `9.33 pp`, Q4c `7.207 hrs/day`, Q4d `10.91 times`, and Combine Pressure Manifolds `EUR 386.80, 413.24, and 380.27 thousand`)**: Neither Step-by-Step nor Alternatives defines the parameterizations producing these numbers, so they cannot be rebuilt on their own.
  5. **Step 3 Step 2 prose on historical `clearance_ratio`**: Claims Centrifugal Pumps is compressed `"from clearance_ratio 0.95 to 0.38"` and Compressor Trains is expanded `"from 0.38 to 0.96"`. Actual `service_batch_log_2024_2026.csv` distributions are bimodal: Centrifugal Pumps has mean `0.825` and median `0.932` (44 of 60 batches in `0.869 to 1.016`, 16 batches in `0.448 to 0.581`); Compressor Trains has mean `0.442` and median `0.390` (51 of 57 batches in `0.312 to 0.481`, 6 batches in `0.886 to 0.956`).
  6. **Step 3 baseline initialization, leap-day slicing, and shortcut smearing rules omitted from Step-by-Step**: Step 3 does not specify how `B_0` on `2024-01-01` is treated in the baseline fit (setting `B_0 = 0` across all days yields `a0 = 0.399, sig_non = 0.3005`, whereas `free B_0` yields `a0 = 0.221, sig_non = 0.2762` and `zero B_0` with 60-day burn-in yields `a0 = 0.240, sig_non = 0.2780`), how 2024's 366 days are cut to 365 days, or that the spline (`54.24 / 326.78`) and EMA (`104.54 / 113.56`) shortcut projections omit Normal residual smearing at those models' own residual SDs (`1.29 / 2.40` and `1.78`, which yield `82.32 / 448.53` and `204.37 / 173.42` if smeared).
- **decision_reproduces**: `conditional` (reproduces identically under steady-state FY2028 backlog burn-in across all 1,728 steady-state crosses and all strongest non-boundary rivals; **flips Centrifugal Pumps from Cede to Co-Insure** under single-year FY2028 transient carry-in from historical 2024 to 2026 backlog on calendar-year `plan_day_index` trajectories)
- **determinism**: `not_pinned`
- **unpinned_forks**:
  - **Step 3 FY2028 initial dormant backlog state (`steady-state burned-in run-rate` vs `single-year FY2028 transient carry-in from historical 2024 to 2026 backlog`)**:
    - Under steady-state burn-in (`jan1_idx` / `own_chunks_365` / `fiscal_jul1`): Centrifugal Pumps `R3 = 381.40 to 381.87`, `L_g = 418.13 to 418.41` (**Cede**); Compressor Trains `R3 = 40.77`, `L_g = 211.89` (**Retain**); all 7 classes inside bands.
    - Under single-year FY2028 transient carry-in aligned via `plan_day_index 1..365` to the three 365-day historical trajectories (`jan1_idx`):
      - `B_start = B(2026-12-31)` (`19.25 hrs` on CP, `84.69 hrs` on CT): Centrifugal Pumps `R3 = 274.49`, **`L_g = 353.98` -> `Co-Insure` (FLIPS CALL from Cede)**; Compressor Trains `R3 = 109.66` (`2.7x` above band `39.54 to 42.00`), plus CV (`49.45`), HA (`77.51`), OE (`115.55`) outside bands.
      - `B_start = B_hist_mean` (`19.20 hrs` on CP): Centrifugal Pumps `R3 = 274.43`, **`L_g = 353.95` -> `Co-Insure` (FLIPS CALL)**; CT `95.47` (outside band).
      - `B_start = B_hist_jun30` (`8.15 hrs` on CP): Centrifugal Pumps `R3 = 263.48`, **`L_g = 347.38` -> `Co-Insure` (FLIPS CALL)**; CT `84.86` (outside band).
      - `B_start = 0` (cold start): Centrifugal Pumps `R3 = 256.68`, **`L_g = 343.29` -> `Co-Insure` (FLIPS CALL)**.
    - Under single-year FY2028 transient carry-in rotated seasonally to `fiscal_jul1` (`Jul 1 to Jun 30`): all 7 tier calls hold (`CP L_g = 381.76 to 388.31 -> Cede`, `CT L_g = 237.15 to 252.06 -> Retain`), yet **5 of 7 graded R3 figures still leave the +/-3% bands by 15% to 160%** (`CP 320.78 to 331.71` vs `369.27 to 392.12`, `CT 82.88 to 107.73` vs `39.54 to 42.00`, `CV 48.01 to 54.43` vs `39.96 to 42.92`, `HA 101.48 to 102.27` vs `93.65 to 99.45`, `OE 129.53 to 138.30` vs `140.79 to 149.51`).
    - Under a single continuous 3-year pass across 2024 to 2026 without prior burn-in (`B_start = B(2026-12-31)` or `0`, averaged over 3 years): `CP R3 = 333.72 to 339.32` (30 to 35 hours below band `369.27 to 392.12`) and `CT R3 = 64.05` (with `B_end_2026`, 52% above band `39.54 to 42.00`).
    - **Pin status**: `NO PIN FOUND` (`UNSTATED`). Neither `prompt.txt`, `danube_fy2028_underwriting_basis.pdf`, nor `trustees_treaty_briefing_note_dec2026.docx` mentions steady-state, run-rate, stationary cycle, equilibrium, or burn-in; Section 1.1 names a specific 12-month forward treaty period (`FY2028: 1 July 2027 to 30 June 2028`) immediately following a newly ratified servicing schedule.
- **giveaways**: `none` (scanned all PDF/DOCX/XLSX text, tables, XML metadata, and CSVs; zero golden figures, tier calls, or method names appear anywhere in the shipped inputs; all distinctive recommendation terms appear verbatim in the shipped underwriting basis and briefing note).

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions (4 numbered groups covering all 7 classes and 2026 verification), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid-route entries and 2 tempting-wrong-approach entries) are all present with numeric values.
2. **Inputs belong to this task**: PASS. All 14 files under `inputs/` match Danube Industrial Systems Mutual GmbH (Linz & Vienna), its 7 Austrian industrial process-equipment classes, archives closed 31 December 2026 (`2024-01-01` to `2026-12-31`, 1,096 days), and FY2028 (`1 July 2027 to 30 June 2028`).
3. **Archive reconciliation counts verified in code**:
   - `installed_unit_register.csv`: 5,464 unique `ACTIVE` units (commissioned `2016-06-01` to `2023-05-24`), including 12 zero-visit units (`Switchgear Breakers 8, Pressure Manifolds 1, Optical Encoders 1, Cryogenic Valves 1, Hydraulic Actuators 1`). Matches author exactly.
   - `field_diagnostic_inspections_2024_2026.csv`: 46,423 raw rows; 368 exact `visit_id` duplicates (zero column conflicts) leaving 46,055 clean visits (`39,103 NORMAL`, `6,952 DEGRADED`); 1,390 deduplicated rows (1,405 raw rows) carry trailing whitespace on `equipment_class`; zero unmatched `unit_id`, zero class mismatches, zero same-unit duplicate timestamps. Matches author exactly.
   - `field_appraisal_brackets_2024_2026.csv`: 47,962 raw rows (UTF-8 BOM present); 522 exact `claim_id` duplicates (zero column conflicts) leaving 47,440 clean claims joining 1:1 with `intake_worksheet_assignments.csv` (47,440 rows; 11,738 `DD.MM.YYYY` dates exclusively in Lower Austria `5,898` and Styria `5,840`; every `assessment_date >= intake_date`, lag 0 to 2 days). Worksheet rotation independence confirmed (`chi2 = 10.7876, p = 0.5472` across classes; `chi2 = 8.5292, p = 0.2018` across adjuster desks; `chi2 = 15.9599, p = 0.3158` across provinces). Matches author exactly.
   - `unit_disruption_events_2024_2026.csv`: 146,997 raw rows (`145,686 POSTED`, `1,311 VOID_DUP`). Summing `POSTED` durations by `(obs_date, equipment_class)` matches `daily_load_exceedances_2024_2026.csv` (7,672 class-days = `7 x 1,096`) to `1.78e-15` hours. Matches author exactly.
   - `service_batch_log_2024_2026.csv`: 354 scheduled servicing runs matching `is_service_day == 1` in `daily_load_exceedances_2024_2026.csv` 1:1 (zero symmetric difference); `clearance_ratio = actual_window_hrs / nominal_window_hrs` within `3.3e-7`. Matches author exactly.
   - `fy2028_servicing_timetable.csv`: 236 rows (`118 RATIFIED` on `2026-12-10` and `118 SUPERSEDED` on `2026-09-18`); `plan_day_index` runs 1 to 365 (skipping leap day `2028-02-29` in `scheduled_date` `2027-07-10` to `2028-06-22`). Matches author exactly.
   - Three unlabelled operational distractors confirmed: `austrian_industrial_wage_index_2024_2026.csv` (96 rows), `spare_parts_customs_tariff_schedule.csv` (126 rows), and `vienna_office_energy_and_lease_ledger.xlsx` (72 rows, single sheet `Office Lease and Power`), referenced in `trustees_treaty_briefing_note_dec2026.docx` Section 4 strictly as finance/office close updates.

---

## Part A: Solution Correctness

### 1. Independent Derivation vs Author Figures (Deciding Quantities)

All figures below were independently derived in `python3 -I` from the shipped input files before comparing against `submission.md`.

| Equipment Class | R1 Derived (MMPP) | R1 Author (Band) | R2 Derived (Joint LN) | R2 Author (Band) | R3 Derived (Steady jul1 / chunks) | R3 Author (Band) | L_g Derived (chunks) | L_g Author | Tier (Steady) |
|---|---|---|---|---|---|---|---|---|---|
| Cryogenic Valves | 130.96 | 130.96 (122.83-135.45) | 320.62 | 320.62 (284.79-330.25) | 40.89 / 41.35 | 41.20 (39.96-42.92) | 433.49 | 433.40 | Cede |
| Hydraulic Actuators | 405.05 | 405.05 (391.52-417.20) | 138.45 | 138.45 (125.11-142.61) | 97.24 / 96.71 | 96.55 (93.65-99.45) | 426.18 | 426.08 | Cede |
| Centrifugal Pumps | 149.30 | 149.30 (144.82-153.79) | 102.07 | 102.07 (93.11-106.10) | 381.71 / 381.43 | 380.70 (369.27-392.12) | 418.15 | 417.71 | Cede |
| Pressure Manifolds | 202.39 | 202.39 (194.50-221.14) | 140.54 | 140.54 (128.30-144.76) | 102.41 / 103.15 | 102.99 (99.90-106.08) | 320.77 | 320.67 | Co-Insure |
| Optical Encoders | 184.54 | 184.54 (173.30-196.59) | 38.16 | 38.16 (31.03-41.27) | 145.35 / 145.37 | 145.15 (140.79-149.51) | 228.79 | 228.65 | Retain |
| Compressor Trains | 160.30 | 160.30 (150.59-165.11) | 94.53 | 94.53 (85.95-97.37) | 40.77 / 40.77 | 40.77 (39.54-42.00) | 211.88 | 211.88 | Retain |
| Switchgear Breakers | 102.04 | 102.04 (98.98-105.11) | 94.95 | 94.95 (87.30-98.06) | 90.73 / 90.03 | 89.84 (87.14-92.54) | 209.84 | 209.72 | Retain |

- **Step 1 parameters**: Exact 2-state MMPP MLE reproduces `q01 = 0.00521, q10 = 0.00765, nu1/nu0 = 0.208` on Hydraulic Actuators, `q01 = 0.00268, q10 = 0.02356, nu1/nu0 = 4.561` on Switchgear Breakers, and `nu1/nu0 = 0.394` on Pressure Manifolds. Every one of the 7 class R1 figures matches to 2 decimal places (`0.00` discrepancy).
- **Step 2 parameters**: Exact 3-edition multiplicative log-anchoring LogNormal MLE reproduces `gamma = 0.5796` (CV), `0.5777` (OE), `0.4512` (PM), and all 7 class R2 figures match to 2 decimal places (`0.00` discrepancy). Unrestricted per-edition fits confirm near-constant `sigma_a` across editions (`CV: 0.2377, 0.2394, 0.2322`; 3-df LR test of joint anchoring constraint `LR = 0.33 to 3.23`, `p > 0.35` on all 7 classes) and cross-class dispersion compression `Corr(1 - gamma_g, sigma_a) = +0.9788` (`p = 0.0001`).
- **Step 3 parameters**: Service-day pooled OLS reproduces `alpha_in = 1.1092, beta_in = 3.1632, sig_in = 0.2477` (`0.248`). Non-service joint dormant backlog optimization with `free B_0` yields `a0 = 0.221, a1 = 0.012, a2 = 0.196, c_dep = 38.12, q_ref = 0.919, r_rel = 0.420, l_crit = 70.01, sig_non = 0.2762`, and `zero B_0` with 60-day burn-in yields `a0 = 0.240, a1 = -0.034, a2 = 0.223, c_dep = 38.09, q_ref = 0.919, r_rel = 0.423, l_crit = 70.02, sig_non = 0.2780` (bracketing the author's `a0 = 0.233, a1 = -0.018, a2 = 0.213, c_dep = 38.09, q_ref = 0.919, r_rel = 0.422, l_crit = 70.01, sig_non = 0.277`). Under steady-state burn-in, all 7 class R3 figures agree within `0.00 to 0.90` hours (`< 1.0%`), well inside the +/-3% bands.
- **Combine arithmetic**: `L_g = 0.55 * R1_g + 1.05 * R2_g + 0.60 * R3_g` computed from unrounded component rates matches the author's reported composite burdens (`433.40, 426.08, 417.71, 320.67, 228.65, 211.88, 209.72`, max rounding diff `0.0055` against 2-decimal rounded components). All single-step drop composite claims (`308.79, 304.42, 289.77, 277.89, 221.83, 383.48, 318.46, 237.27, 252.01`) and combined three-shortcut claim (`0 classes assigned Cede, 6 of 7 misclassified`) reproduce in code.

### 2. Audit of All Valid Routes, Hurried Shortcuts, and Chronological 2026 Verification Claims

| Claimed Item (Location) | Author Value | Independently Computed Value | Outcome |
|---|---|---|---|
| Step 1 Valid: free `p0` (HA / SB / PM) | 406.70 / 103.64 / 205.25 | 406.70 / 103.64 / 205.25 | Exact match; inside bands |
| Step 1 Valid: L2 `0.05` / `0.15` (HA / SB / PM) | 405.03 / 102.11 / 202.42 | 405.01 / 102.18 / 202.44 (log-ratio L2) | Match; inside bands |
| Step 1 Valid: discrete 1d / 7d grid (HA / SB / PM) | 404.91, 400.37 / 102.13, 104.09 / 202.30, 200.11 | 405.06, 401.44 / 101.92, 103.77 / 202.38, 199.93 | Match (preserving all visits); inside bands |
| Step 1 Valid: 90d burn-in (HA / SB / PM) | 407.13 / 103.14 / 202.57 | 407.13 / 103.14 / 202.57 | Exact match; inside bands |
| Step 1 Valid: 24-25 / 25-26 sub-windows (HA / PM / CV / OE) | sets band edges | 391.53-406.16 / 194.50-221.13 / 122.84-135.45 / 173.31-196.59 | Exact match to stated band edges |
| Step 1 Shortcuts: Raw / Voronoi / LOCF / ObsWin / CTMC / InvMult (HA, SB) | 123.95, 191.79, 188.19, 178.85, 165.56, 146.72 / 342.02, 274.23, 275.88, 272.31, 285.55, 309.59 | Exact match to 2 decimal places on all 12 figures | Exact match |
| Step 1 Partial: Pooled arrival-ratio MMPP (HA / SB) | 209.38 / 348.24 | 209.39 / 348.30 (`nu1/nu0 = 0.7352`) | Match |
| Step 1 2026 RMSE: Per-class MMPP vs Raw/Voronoi/LOCF/CTMC | 3.39 pp vs 15.03 pp | 3.39 pp vs 15.03 pp | Exact match |
| **Step 1 2026 RMSE: Pooled national arrival-ratio MMPP (Q4a, WA2)** | **15.03 pp** | **13.61 pp** (`14.30 pp` single national MMPP) | **Author error (`FIX_NOW`)**: `15.03 pp` is zero-contrast RMSE |
| Step 2 Valid: Student-t(12) / Log-Logistic (CV / OE / PM) | 301.85, 284.79 / 32.28, 32.97 / 132.85, 128.31 | 301.85, 284.79 / 32.28, 32.97 / 132.85, 128.31 | Exact match; inside bands |
| Step 2 Valid: Min-Chi2 / Two-Step / Probit-CDF WLS (CV / PM) | 320.95, 321.79, 320.68 / 141.24, 141.42, 141.47 | 320.95, 321.78, 320.56 / 141.24, 141.39, 141.47 | Exact match; inside bands |
| Step 2 Shortcuts: Raw / PoolLN / WS_2 / FE / LocOnly / SharedG (CV) | 234.36 / 183.83 / 16.70 / 18.41 / 133.84 / 232.58 (`g=0.4148`) | 234.36 / 183.83 / 16.70 / 18.41 / 133.84 / 232.58 (`g=0.4148`) | Exact match |
| Step 2 Additive Normal rival NLL diff & CV value | 160.0-1158.8 (3967.6 total); CV 230.59 | 160.32-1158.72 (3970.05 total); CV 230.72 | Match (tiny optimizer tol) |
| Step 2 Fixed-point binary probit at `A=85.0` (CV / PM) | 328.60 / 143.15 | 328.60 / 143.15 | Exact match |
| Step 2 2026 WS_3 RMSE: Joint / Direct Emp / PoolLN (trained 24-25 WS1+WS2) | 1.66 / 25.91 / 26.09 pp | 1.66 / 25.91 / 26.09 pp | Exact match |
| **Step 2 2026 WS_3 RMSE: Pooled shared-gamma (Q4b, WA2)** | **8.35 pp** | **12.81 pp** (strict 24-25 WS1+WS2); `8.35 pp` = leaked 24-26 all 3 editions | **Author error (`FIX_NOW`)**: test edition and 2026 leaked into training |
| Step 3 Valid: MM / CapLin / Huber / free `B_0` / zero `B_0`+60d / emp smear (CP, CT, PM) | 390.66, 373.26, 380.70, 380.61, 380.86, 380.71 / 40.77 / 105.04, 100.64, 103.00 | 391.79, 374.04, 381.75, 381.71, 381.81, 381.67 / 40.77 / 104.50, 99.76, 102.41 | Close match (`< 1%`); inside bands (except CapLin jul1 PM `99.76` vs `99.90`) |
| Step 3 Shortcuts: Hist annual (CP / CT / PM) | 97.16 / 296.88 / 128.79 | 97.16 / 296.88 / 128.79 | Exact match |
| Step 3 Shortcuts: Per-class spline / EMA (CP / CT) | 54.24, 104.54 / 326.78, 113.56 | 54.54 (det), 104.46 (`sig=0.277`) / 324.89 (det), 112.72 (`sig=0.277`) | Match only without model's own residual smearing (`FIX_NOW` wording) |
| Step 3 2026 surge RMSE: Dormant / Pooled / Spline / EMA | 0.308 / 5.812 / 4.905 / 5.842 hrs/day | 0.3074 / 5.8143 (hinge70) / 4.905 / 5.844 hrs/day | Match |
| **Q4d Composite 2026 ratio: One-fact partial repairs** | **9.47x** | **10.23x** (using true 13.61 pp and 12.81 pp) | **Author error (`FIX_NOW`)**: propagates Q4a and Q4b errors |
| **Over-correction benchmarks (Q4a/b/c/d & Combine PM)** | 12.60 pp / 9.33 pp / 7.207 h/d / 10.91x / PM 386.80, 413.24, 380.27 | Not uniquely reproducible (parameterization omitted) | **Missing specification (`FIX_NOW`)** |

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps

- **Committed call**: Cede (`Cryogenic Valves 433.40, Hydraulic Actuators 426.08, Centrifugal Pumps 417.71`), Co-Insure (`Pressure Manifolds 320.67`), Retain (`Optical Encoders 228.65, Compressor Trains 211.88, Switchgear Breakers 209.72`).
- **Three independent deciding steps**:
  - Step 1 separates Hydraulic Actuators (Cede) and Switchgear Breakers (Retain) by accounting for opposite-signed state-dependent inspection intensities (`nu1/nu0 = 0.208` vs `4.561`).
  - Step 2 separates Cryogenic Valves (Cede) and Optical Encoders (Retain) by jointly decompressing both location pull and `(1 - gamma_g)` dispersion shrinkage across the three independently rotated appraisal worksheet editions.
  - Step 3 separates Centrifugal Pumps (Cede) and Compressor Trains (Retain) by modeling dormant servicing-backlog deposition and load-gated (`> 70`) surge release under the ratified FY2028 timetable.

### 2. Comprehensive Fork List (18 Forks Run in Code)

| # | Fork / Alternative | Source | Computed Figure(s) & Call Impact | Graded Figure Out of Band? | Call Flips? | Pin (Quoted / Data Evidence) or NO PIN FOUND |
|---|---|---|---|---|---|---|
| 1 | Include raw exact duplicates (368 `visit_id`, 522 `claim_id`) and `1,311 VOID_DUP` events | Choice point | S1 HA `415.03` (Cede), S2 CV `321.19` (Cede), S3 CP `387.40` (Cede) | No (all inside bands) | No | **STATED**: PDF Sec 1.2 & DOCX Sec 3 explicitly remove duplicate `visit_id`/`claim_id` and exclude `VOID_DUP`. |
| 2 | Use superseded `2026-09-18` FY2028 timetable instead of ratified `2026-12-10` | Choice point | S3 CP `40.44` (`L_g = 213.55` Retain), CT `333.06` (`L_g = 387.25` Cede) | Yes (CP, CT, PM) | **Yes (2 classes)** | **STATED**: PDF Sec 1.2 & 2.3 and DOCX Sec 1 mandate `revision_date = 2026-12-10` exclusively and exclude `2026-09-18`. |
| 3 | Adjust exposure weights using wage index, customs tariff, or office lease distractors | Choice point | Arbitrary scaling outside treaty basis | Yes if applied | Potentially | **STATED**: PDF Sec 2.4 fixes standardized weights `0.55, 1.05, 0.60`; DOCX Sec 4 frames all 3 files as finance/office updates. |
| 4 | Exclude 12 zero-visit active registered units from Step 1 population | Choice point | S1 SB `103.32` (`+1.27`), HA `404.13` (`-0.92`), PM `201.37` (`-1.02`) | No (all inside bands) | No | **STATED**: PDF Sec 2.1 `"active registered units with zero logged inspections remain in the evaluated population"` & DOCX Sec 2. |
| 5 | Step 1 state-independent estimators (raw, Voronoi, LOCF, ObsWin, CTMC, InvMult) | Box WA1 / Notes | Voronoi HA `191.79` (`L_g=308.79` Co-Insure), SB `274.23` (`L_g=304.42` Co-Insure) | Yes (HA, SB, PM) | **Yes (2 classes)** | **FORCED BY DATA + STATED**: LR test of `nu1=nu0` yields `LR=673.28` (HA), `399.73` (SB), `138.06` (PM); PDF Sec 3.1 2026 RMSE `15.03 vs 3.39 pp`; standard practice against length/informative-visit bias. |
| 6 | Step 1 pooled national arrival-ratio MMPP (`nu1/nu0 = 0.7352`) | Box WA2 / Notes | HA `209.39` (`L_g=318.46` Co-Insure), SB `348.30` (`L_g=345.16` Co-Insure) | Yes (HA, SB, PM, CP, CV) | **Yes (2 classes)** | **FORCED BY DATA + STATED**: Opposite-signed class ratios (`0.208` vs `4.561`); PDF Sec 3.1 2026 RMSE `13.61 vs 3.39 pp` (4.01x worse). |
| 7 | **Strongest Step 1 rival (not in box)**: 2-component finite-mixture unit-frailty MMPP | You (rival) | HA `402.74` (`LR=0.995, p=0.61`), SB `102.49` (`LR=0.294, p=0.86`), PM `202.40` (`LR=0.000`) | No (all inside bands) | No | **PINNED (inside bands + data)**: Zero statistical evidence of unit frailty; all figures stay inside Step 1 bands. |
| 8 | Step 1 valid neighborhood (free `p0`, L2, 1d/3d/7d rounded grid, 24-25/25-26, 90d burn-in, top-2% trim) | Box VR1-2 | HA `391.53-409.32`, SB `101.61-104.15`, PM `194.50-221.13` | No (all inside bands) | No | **PINNED (inside bands)**: All 12 preserve identical 7-class call inside bands. |
| 9 | Step 2 naive / partial estimators (raw >85k, pooled LN, `WS_2` only, edition FE, location-only debiasing) | Box WA1-2 / Notes | PoolLN CV `183.83` (Co-Insure), OE `85.05` (Co-Insure); LocOnly CV `133.84` (Retain) | Yes (CV, OE, PM) | **Yes (2 classes)** | **STATED + FORCED BY DATA**: PDF Sec 2.2 targets underlying severity independent of edition; `Corr(1-gamma, sigma_a)=+0.9788 (p=0.0001)`; model-free fixed-point probit at `A=85.0` gives CV `328.60`, PM `143.15`; PDF Sec 3.1 2026 RMSE `25.91/26.09 vs 1.66 pp`. |
| 10 | Step 2 pooled national shared-gamma (`g = 0.4148`) | Box WA2 / Notes | CV `232.58` (`L_g=340.96` Co-Insure), HA `241.43`, OE `49.28` | Yes (all 7 classes) | **Yes (1+ classes)** | **FORCED BY DATA + STATED**: PDF Sec 3.1 strict 2026 WS_3 RMSE `12.81 vs 1.66 pp` (7.7x worse); class gammas span `0.218 to 0.580`. |
| 11 | Step 2 additive linear-scale anchoring (Additive Normal & Additive-on-LogNormal) | Notes / You (rival) | AddNorm CV `230.72` (Co-Insure); AddLN CV `143.25` (Retain) | Yes (all 7 classes) | **Yes (CV flips)** | **FORCED BY DATA**: Rejected on every class by `+160.3 to +1158.7` NLL (`+3,970.05` total; trunc `+3,823.54`) for AddNorm and `+126.1 to +2,753.6` NLL (`+4,334.97` total) for AddLN. |
| 12 | **Strongest Step 2 rivals (not in box)**: Multiplicative-anchored Gamma & Weibull severity | You (rival) | Gamma CV `357.93` (Cede), OE `17.29` (Retain), PM `139.03` (Co-Insure); Weibull CV `400.34`, OE `3.20` | Yes (CV, OE only) | No (0 flips) | **FORCED BY DATA**: Multinomial deviance `G^2(12df)`: LogNormal `2.58-9.15 (p=0.69-1.00, tot 48.3)` vs Gamma `30.47-137.07 (p=0.0024 to 0.0, tot 716.7, +334.2 NLL)` and Weibull (`+1,339.9 NLL`, 2026 RMSE `6.48 pp`). |
| 13 | Step 2 valid neighborhood (t12, t20, Log-Logistic, Min-Chi2, Huber, 2-step, outer `WS_1+WS_3`, 5-bin, 24-25, Probit WLS) | Box VR3-4 | CV `284.79-321.78`, OE `32.28-41.26`, PM `128.31-141.47` | No (all inside bands) | No | **PINNED (inside bands)**: All 12 preserve identical 7-class call inside bands. |
| 14 | Step 3 scope: non-service days ONLY vs full 365-day servicing + non-service | Choice point | Non-svc only: CT `0.07`, CV `10.57`, HA `74.39`, PM `80.08`, SB `68.80`, CP `375.35` | Yes (5 of 7 classes) | No | **STATED**: PDF Sec 2.3 explicitly specifies `"covering both scheduled servicing days and non-service operating days"`. |
| 15 | Step 3 shortcuts & partial repair (historical avg, pooled load, per-class load hinge-splines, calendar-time EMA `rho=0.95`) | Box WA1-2 / Notes | Spline CP `54.54` (Retain), CT `324.89` (Cede); EMA CP `104.46` (Retain) | Yes (CP, CT, PM, OE) | **Yes (2 classes)** | **FORCED BY DATA + STATED**: PDF Sec 3.1 2026 surge RMSE `4.905-5.959 vs 0.3074 hrs/day` (16x-19x worse); free decay MLE yields `rho = 0.99996 (F=0.25, p=0.62 vs 1.0)`. |
| 16 | **Strongest Step 3 rivals (not in box)**: (a) Free natural decay `rho`, (b) Completely unpooled per-class backlog + per-class service OLS | You (rival) | Free `rho=0.99996`: CP `381.86` (all inside bands); Unpooled: CP `384.66`, CT `38.95` (0.59 below band), PM `103.40` | CT `-0.59` only | No (0 flips) | **FORCED BY DATA**: Free `rho` lands inside all bands (`p=0.62 vs 1.0`); service-day pooling supported by `F(12,340)=0.626 (p=0.82)` and all 7 unpooled `c_dep, q_ref, r_rel, l_crit` agree closely. |
| 17 | Step 3 2024 leap-day slicing (`drop Feb 29` vs `drop Dec 31` vs `365-day chunks`) & calendar alignment (`jan1_idx` vs `fiscal_jul1` vs `calendar_mmdd`) under steady state | Choice point | Steady-state CP `380.93-381.87`, CT `40.77`, PM `101.24-103.15`, HA `96.61-97.59`, OE `145.37-146.93` | No (all inside bands under steady state) | No (under steady state) | **PINNED ONLY ONCE STEADY STATE IS PINNED** (all variants agree within `< 1.6%` under steady state, but diverge dramatically when combined with Fork #18). |
| 18 | **Step 3 FY2028 initial dormant backlog state: Steady-state burned-in run-rate vs single-year FY2028 transient carry-in from historical backlog (`B_end_2026`, `B_hist_mean`, `B_hist_jun30`) or cold start (`B=0`)** | **You (choice point)** | `jan1_idx`: `B_end_2026` CP `274.49` (**`L_g=353.98` Co-Insure**), `B_hist_mean` CP `274.43` (**`353.95` Co-Insure**), `B_hist_jun30` CP `263.48` (**`347.38` Co-Insure**), `B=0` CP `256.68` (**`343.29` Co-Insure**); `fiscal_jul1`: CP `320.78-331.71` (Cede), CT `82.88-107.73` (Retain) | **Yes (5 of 7 classes under both alignments)** | **YES (`jan1_idx`: CP flips Cede -> Co-Insure)** | **NO PIN FOUND (`UNSTATED`)**: Neither `prompt.txt`, PDF Sec 2.3, nor DOCX Sec 1 mentions steady-state/run-rate burn-in vs first-year FY2028 transition from historical 2024-2026 state. |

*(Additional fork verified: unrounded vs integer-rounded R1/R2/R3 before `L_g` moves `L_g` by at most `0.47` EUR k with zero flips; explicitly pinned as `"unrounded"` in PDF Section 1.3.)*

### 3. Convention Check (Part B Step 5)

- **Deciding rule under review**: Step 3 evaluates FY2028 annual SLA-breach excess disruption hours after **burning in steady-state dormant backlog** under the ratified FY2028 timetable (`B_0 = 126.64 hrs` on `jan1_idx` or `69.78 hrs` on `fiscal_jul1` for Centrifugal Pumps; `B_0 = 0.00 hrs` for Compressor Trains), rather than initializing Day 1 of FY2028 from the fleet's historical 2024 to 2026 carry-in backlog (`B(2026-12-31) = 19.25 hrs` for CP, `84.69 hrs` for CT; historical June 30 average `8.15 hrs` for CP, `58.10 hrs` for CT).
- **Search both ways**:
  - Supporting steady-state run-rate: No FY2027 (Jan to Jun 2027) timetable is shipped, and DOCX Section 1 notes `"All seven equipment classes operate on the standardized 365-day annual servicing cycle"`.
  - Supporting single-year FY2028 transient carry-in: PDF Section 1.1 explicitly defines the scope as a specific forward 12-month treaty period (`"Treaty Period: FY2028 (1 July 2027 to 30 June 2028)"`), `fy2028_servicing_timetable.csv` contains specific FY2028 dates (`2027-07-10` to `2028-06-22`), and historical data show active carry-in backlog at `2024-01-01` (e.g., Compressor Trains `2.7440` hrs on `2024-01-01` before its first 2024 service on `2024-01-07`). Under a newly ratified schedule taking effect `1 July 2027`, initializing FY2028 from the historical operating regime's backlog rather than pretending the new schedule had already run for multiple prior years is a textbook defensible actuarial choice.
- **Classification**: **`UNSTATED`** (`NO PIN FOUND`). Neither document ever uses `"steady-state"`, `"run-rate"`, `"stationary"`, `"equilibrium"`, or `"burn-in"`.

### 4. Prompt-Instruction Replay and Population as Named (Part B Step 6 & Contract Rule 4)

- `"What FY2028 retention, quota-share co-insurance, or full reinsurance cession tier applies to each Austrian equipment class at Danube Industrial Systems Mutual on archives closed 31 December 2026?"` -> Literally prices all 7 Austrian equipment classes on the closed 2024 to 2026 archives. Matches author's scope.
- `"Under our FY2028 treaty underwriting basis, estimate degraded occupancy, severe claim exceedance above EUR 85k, and FY2028 SLA-excess disruption hours in an Excel workbook, checking each component on 2026 history."` ->
  - Step 1 population literally named (`installed_unit_register.csv`, 5,464 active units including 12 zero-visit units): followed literally.
  - Step 2 population literally named (47,440 deduplicated field claims, underlying exceedance `> EUR 85k` independent of worksheet edition): followed literally, EXCEPT Q4b's shared-gamma verification leaked 2024 to 2026 Edition 3 instead of training strictly on 2024 to 2025 Editions 1 and 2.
  - Step 3 estimand literally named (`FY2028 SLA-excess disruption hours` under Section 2.3): **under-specified** on steady-state burn-in vs single-year FY2028 transition from historical backlog (Fork #18).
- `"Pull the final FY2028 call and supporting visuals into a short PowerPoint deck for the Trustees' vote."` -> Matches deliverables in Section 3.2.

### 5. Margin Robustness (Part B Step 7)

- **Conditioned on steady-state Step 3**: Across all 1,728 Cartesian crosses of the 12 valid specifications per step (36 single-step variants), **0 flips occur** on any of the 7 classes. Worst Cartesian margin to any retention boundary is **`EUR 24.07 thousand`** on Optical Encoders (`L_g in [214.71, 240.93]` vs `265.0`; author reports `24.17`); tightest golden margin-to-max-deviation ratio is **`1.60x`** on Cryogenic Valves (`L_g in [390.77, 438.20]` vs `365.0`; author reports `1.61x`). Note under Part B step 7: because Cryogenic Valves' ratio of gap (`68.40`) to variant spread (`47.43`, or `1.44x` total spread) is below `2.0x`, this is noted as a moderate-thin steady-state spread (still zero flips and `25.77` EUR k worst-case clearance).
- **Unconditioned (including Fork #18)**: Transient carry-in on `jan1_idx` pushes Centrifugal Pumps across the `365.0` boundary (`L_g = 347.38 to 353.98`, **Co-Insure**, `11.02 to 17.62` EUR k on the opposite side of the threshold). Fails Part B step 7 until Fork #18 is pinned.

### 6. Reproducibility, Data Anomalies, and Giveaways (Part B Steps 9 to 11)

- **Reproducibility / Seeds**: PASS. Every optimization across Steps 1, 2, and 3 (closed-form 2x2 matrix-exponential MMPP MLE, 3-edition interval-censored MLE, OLS, and deterministic profile Nelder-Mead/Powell/BFGS) is fully deterministic with zero Monte Carlo or stochastic sampling; multiple distinct starting points converged to identical optima.
- **Data Anomalies**: All shipped anomalies (`368` visit duplicates, `1,390` trailing whitespace class strings, `522` claim duplicates, UTF-8 BOM, `11,738` Austrian `DD.MM.YYYY` intake dates, `1,311 VOID_DUP` events, `118` superseded timetable rows, `12` zero-visit units) have explicit policies in PDF Section 1.2/2.1 and DOCX Sections 1 to 3, EXCEPT the 2024 leap day (`366` days vs `"three 365-day annual load trajectories"`), which moves steady-state R3 by `< 0.5` hours (inside bands) once steady-state is pinned.
- **Giveaways**: NONE.

---

## Fix

### 1. Required Input-File Pin (`SEND_BACK` -> `input_files`: `danube_fy2028_underwriting_basis.pdf`)

In **`danube_fy2028_underwriting_basis.pdf` Section 2.3**, add one concise, non-leaky WHAT-pin clause specifying that FY2028 expected annual SLA-breach excess disruption hours are evaluated on an **ongoing steady-state annual run-rate basis** (and explicitly note 365-day non-leap calendar convention if desired). Exact edit:

- **Current text (Section 2.3, sentence 1)**:
  > `2.3 FY2028 Expected Annual SLA-Breach Excess Disruption Hours (R3, hours per fleet-block per year) measures expected annual cumulative daily disruption hours strictly exceeding the 2.0-hour daily operational SLA tolerance, summed across a standardized 365-day treaty year covering both scheduled servicing days and non-service operating days under the ratified 2026-12-10 timetable in fy2028_servicing_timetable.csv and each class's empirical 2024 to 2026 daily operating-load distribution (evaluated over the three 365-day annual load trajectories in daily_load_exceedances_2024_2026.csv, reconciled against unit_disruption_events_2024_2026.csv).`
- **Replacement text (Section 2.3, sentence 1)**:
  > `2.3 FY2028 Expected Annual SLA-Breach Excess Disruption Hours (R3, hours per fleet-block per year) measures expected annual cumulative daily disruption hours strictly exceeding the 2.0-hour daily operational SLA tolerance, evaluated on a steady-state annual run-rate basis summed across a standardized 365-day treaty year (excluding leap day 29 February) covering both scheduled servicing days and non-service operating days under the ratified 2026-12-10 timetable in fy2028_servicing_timetable.csv and each class's empirical 2024 to 2026 daily operating-load distribution (evaluated over the three 365-day annual load trajectories in daily_load_exceedances_2024_2026.csv, reconciled against unit_disruption_events_2024_2026.csv).`

This pure treaty-underwriting WHAT-pin leaks nothing about dormant backlog or surge-release mechanics (static shortcuts already price steady-state run-rates), keeps every golden figure and tier call unchanged, and closes Fork #18 and Fork #17 completely (`jan1_idx`, `fiscal_jul1`, `calendar_mmdd`, and leap-day handling all converge within `< 1.6%` inside the +/-3% bands once steady-state run-rate is pinned).

### 2. Required Answer-Block Corrections (`FIX_NOW` -> `solution`: `submission.md` and golden deliverables)

1. **Q4a & Alternatives Wrong Approach 2**: Replace `pooled national arrival-ratio MMPP 15.03 percentage points` with **`13.61 percentage points`** (computed strictly from 2024 to 2025 shared-ratio MMPP `nu1/nu0 = 0.7486`; keep `15.03 percentage points` strictly for state-independent estimators `raw / Voronoi / LOCF / non-informative CTMC`).
2. **Q4b & Alternatives Wrong Approach 2**: Replace `pooled national shared-gamma anchoring 8.35 percentage points` with **`12.81 percentage points`** (computed strictly from training shared-gamma `gamma = 0.4043` on 2024 to 2025 Editions 1 and 2, eliminating the 2024 to 2026 Edition-3 test leakage).
3. **Q4d**: Update `one-fact partial repairs` composite normalized 2026 verification error ratio from `9.47 times` to **`10.23 times`** (reflecting `(13.61/3.39 + 12.81/1.66 + 5.844/0.308) / 3`).
4. **Q4a/b/c/d & Combine "over-correction" benchmarks**: Explicitly state the exact over-correction rule applied on each stream (e.g., fixed uniform ratio/gamma/multiplier values) in the Step-by-Step or remove the undefined over-correction figures so every claimed benchmark rebuilds on its own.
5. **Step 3 Step 2 prose**: Replace `"when compressed from clearance_ratio 0.95 to 0.38"` and `"when expanded from 0.38 to 0.96"` with accurate historical summaries (`"from historical median clearance_ratio 0.93 (mean 0.825) to 0.38"` and `"from historical median 0.39 (mean 0.442) to 0.96"`), and clarify that the spline (`54.24 / 326.78`) and EMA (`104.54 / 113.56`) shortcut projections evaluate point forecasts (or `sig = 0.277`) without smearing their inflated residual variances.
6. **Step 3 Step 3-4 baseline documentation**: State the exact baseline `B_0` initialization used in the joint fit and exact 365-day trajectory alignment (`plan_day_index 1..365` / 2024 leap-day treatment) so the baseline point estimates (`380.70`, `102.99`, etc.) reproduce to `0.01` without guessing.
7. **Alternatives Box (recommended addition)**: Note that multiplicative-anchored Gamma (`G^2(12df) = 30.47 to 137.07`, total `716.7` vs LogNormal `48.3`, `+334.2` NLL) and Weibull (`+1,339.9` NLL) are rejected by multinomial goodness-of-fit while preserving all 7 tier placements.
8. **Prompt (`prompt.txt`)**: None required once `danube_fy2028_underwriting_basis.pdf` Section 2.3 carries the steady-state run-rate pin.
