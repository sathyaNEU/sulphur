# Holistic Audit v6 — Determinism Mode Report (Pass 2 Verification)

**Task:** `ag_task14` (Torrens Valley Energy Co-operative Ltd — FY2028–FY2031 Statutory ULR Reopener)  
**Mode:** Determinism (`holistic.py ag_task14 --mode determinism`, pre-platform pass: Step 0, Part A, Part B + Gates A–E)  
**Date:** 2026-12-14  
**Workspace:** `/tmp/holistic-ag_task14-determinism-2xqxfjw_`  
**Manifest MD5s (`manifest.json`):**
- `prompt.txt`: `3b355abc53741927ebf2bef327ab1caf`
- `target.zip`: `02eac1a2d6403048060e46a0f41027eb` (11 input files)
- `submission.md`: `b0f54e60b740fe276bc7728184be1229` (answer fields: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`; left out: `tags`)

> **Isolation compliance:** Audited strictly from the `holistic.py` isolated workspace (`audit_prompt.md`, `manifest.json`, and the 11 files unpacked from `target.zip` under `inputs/`) plus Gates A–E of `guidelines/determinism_judge_system_prompt.md`. Never read `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `golden.zip`, `determinism_check_report_v4.md`, or any other task. All verification scripts were written under the workspace `work/` directory and executed via `python3 -I`. Consequently, Pass 1 resolution checks cover all input-pack files (`schedule_tvec_ulr_2028.pdf`, `tvec_fy2028_2031_network_outlook.xlsx`, etc.) and all written answer blocks in `submission.md`; golden deliverable files inside `golden.zip` are outside the determinism-judge isolation boundary.

---

## Executive Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE` (pipeline status: `READY`)
- **correctness:** `PASS` (0 mismatches)
- **figures_checked:** `48` (main call, 9 supplementary graded figures, 16 annual loss/ULR components, 9 diagnostic metrics, 6 valid-route figures, and 8 wrong-approach/counterfactual claims)
- **mismatches:** `0`
- **decision_reproduces:** `YES` (`FY2029`, FY2029 ULR = `9.02%`, +0.52 pp above the 8.50% statutory ceiling; FY2028 ULR = `7.46%`, -1.04 pp below)
- **determinism:** `pinned`
- **unpinned_forks:** `0` (all 16 forks tested in code either remain inside every graded band and preserve `FY2029`, or are cleanly ruled out by quoted clauses of `schedule_tvec_ulr_2028.pdf` and internal archive diagnostics)
- **giveaways:** `NONE` (0 hits across all 11 input files, XML sheets, SQLite tables, PDF text/metadata, and ETL script)
- **must_fix:** `NONE`

### Pass 1 Resolution Verification (Workspace Scope)
1. **Dimensional unit consistency of `c_eddy` & cached numeric `Neutral_Return_Parameters!D4:D7`:** **RESOLVED.**
   - `schedule_tvec_ulr_2028.pdf` Sec 2.2 states `c_eddy = 0.0074 kW / (A^2/hr^2)` and `E_eddy(y) = 12 * c_eddy * (gamma_y^2) * E[(dI/dt)^2] * 8,760 / 1,000,000` (`kW / (A^2/hr^2) * A^2/hr^2 * hr/yr / 1e6 = kWh/yr / 1e6 = GWh/yr`, dimensionally exact).
   - `tvec_fy2028_2031_network_outlook.xlsx` cell `Harmonic_Eddy_Parameters!C3` is `'Eddy_Loss_Coeff_kW_per_A2hr2'` with `C4:C7 = 0.0074`.
   - `submission.md` Step 2.4 states `c_eddy = 0.0074 kW/(A^2/hr^2)`.
   - `Neutral_Return_Parameters!D4:D7` returns literal numeric `198` (`int`, equal to `198.0`) under both `openpyxl(..., data_only=False)` and `openpyxl(..., data_only=True)` with zero uncached formula diffs across all four visible sheets.
2. **Two-sided Whittle likelihood ratio statistics (`2*DeltaLL = 642.3` vs AR(1) and `162.9` vs Matern-3/2):** **RESOLVED.**
   - Independently reproduced from the 12 pooled unit-variance-standardized feeder residual series via two-sided interior-frequency (`j = 1..2999`, excluding DC and Nyquist) unit-variance Whittle log-likelihood: `2*DeltaLL(OU vs AR(1)) = 642.26` (`642.3`) and `2*DeltaLL(OU vs block-Matern-3/2) = 162.95` (`162.9` / `163.0`).
   - Verified fully consistent with exact Gaussian Kalman / Durbin-Levinson likelihood ratios on the same series: `2*DeltaLL(OU vs AR(1)) = 642.96` (`p < 1e-140`) and `2*DeltaLL(OU vs block-Matern-3/2) = 161.31` (`p < 1e-36`). Both values appear identically in `submission.md` Step 1.2 and Alternatives Box Wrong Approach 1.
3. **Rule 5 / transparency items in `submission.md`:** **RESOLVED.**
   - Step 3.2 explicitly states `fixed NumPy random seed 144101 across three random restarts (verified seed-invariant across independent initializations)`.
   - Step 1.3 explicitly states `pooled unit-variance-standardized residuals across the 12 feeders`.
   - Supplementary Question 1a explicitly states unit equivalence `9.98 min (0.1664 hr or 599 s; band 9.48 to 10.49 min)`.

---

## Step 0: Pre-flight & File Inventory

- **`holistic.py --check`:** Exit 0 (`11 files in target.zip; answer fields final recommendation, supplementary questions, step-by-step, alternative answers / paths`).
- **Answer present:** PASS. Final recommendation, all 9 supplementary figures (with bands and units), 3 independent steps + Combine, and 6 valid routes + 2 tempting wrong approach groups are complete with computed values.
- **Inputs belong to this task:** PASS. All 11 shipped files match Torrens Valley Energy Co-operative Ltd (South Australia: Adelaide Hills, Barossa, Fleurieu, Eyre; 12 rural MV feeders; 48 distribution laterals; 2025–2027 archives closed 31 Dec 2027 UTC prior to 14 Feb 2028 cutoff; FY2028–FY2031 regulatory window).
- **ETL integrity (`torrens_energy_balance_etl.py` v4.0.0):** Ran with `python3 -I` -> exit 0, 6/6 validation checks PASS:
  - `mv_feeder_15min_current_2025_2027.csv`: 74,451 raw -> 72,000 staged (12 feeders × 6,000 exact 900s UTC intervals across SA autumn DST fold; 2,152 diagnostic quarantined, 299 stale R1 backfills rejected, 14,222 kA->A conversions, 4 16-bit rollovers unwrapped).
  - `inverter_harmonic_current_polls_2025_2027.ndjson`: 9,044 raw -> 8,400 staged (245 diagnostic quarantined, 399 stale R1-BF rejected, 1,538 kA->A conversions; mean gap `0.9995 hr`).
  - `lateral_hourly_current_2025_2027.csv`: 24,451 raw -> 23,040 staged (48 laterals × 480 campaign hours; 869 diagnostic quarantined, 542 R1 superseded by R2, 5,004 mA->A conversions).
  - `substation_neutral_ct_2025_2027.sqlite`: 614 raw -> 480 staged (36 diagnostic quarantined, 98 R1 superseded/rejected by all 98 R2 rows verified independently, 113 unit conversions). Also contains `lateral_registry` (48 rows) and `substation_patrol_notes` (routine clear patrol notes, 6 distinct templates, no contradictory rules).
  - `lateral_fy2028_2031_profiles.csv`: 19,471 raw -> 18,432 staged (4 FYs × 96 representative hours — 24 per quarter/season — × 48 laterals; 1,039 diagnostic quarantined, 3,650 mA->A conversions, 1 16-bit rollover unwrapped).
  - Three unlabelled distractor registers (`co_op_battery_inverter_warranty_2027.csv`, `sa_relay_protection_calibration_2027.csv`, `sa_streetlighting_luminaire_schedule_2028.xlsx`) verified to contain no governing ULR clauses or loss parameters.
- **Giveaway check (Part B.11):** PASS. Full sweep across PDF text/metadata, Excel XML (`sharedStrings` and sheets), SQLite tables, and `torrens_energy_balance_etl.py` returned **0 hits** for the recommendation, decisive figures, or analytical methods. `torrens_energy_balance_etl.py` performs telemetry staging only and computes no ULR or loss-model quantities.
- **Gate B vocabulary grep:** Every distinctive term in Final Recommendation (`torrens valley energy co-operative`, `reopener`, `fy2029`, `fy2030`, `fy2031`, `no_reopener`, `schedule tvec-ulr-2028`, `medium-voltage feeder`, `joule heating`, `eddy-current`, `slew rate`, `neutral-return`, `lateral`, `8.50`) appears verbatim in the shipped input documents.

---

## Part A: Independent Derivation & Solution Correctness

Every deciding figure was independently derived from the 11 shipped files via `python3 -I` scripts before comparison with the author's written answer.

### A.1 Main Recommendation & Statutory ULR Table (Combine)

| Fiscal Year | `E_cond` (GWh) | `E_eddy` (GWh) | `E_neutral` (GWh) | `E_core_fixed` (GWh) | `E_loss` (GWh) | `E_billed_sales` (GWh) | Derived ULR (%) | Author ULR (%) | Match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **FY2028** | 45.9179 | 34.2889 | 10.5623 | 18.00 | 108.7691 | 1,350.0 | **7.4562%** (-1.04 pp) | **7.46%** (-1.04 pp) | Exact |
| **FY2029** | 73.8678 | 43.3969 | 34.2718 | 18.00 | 169.5365 | 1,710.0 | **9.0201%** (+0.52 pp) | **9.02%** (+0.52 pp) | Exact |
| **FY2030** | 87.3327 | 64.8274 | 70.1188 | 18.00 | 240.2789 | 2,150.0 | **10.0523%** (+1.55 pp) | **10.05%** | Exact |
| **FY2031** | 106.8799 | 66.8068 | 145.7824 | 18.00 | 337.4690 | 2,800.0 | **10.7561%** (+2.26 pp) | **10.76%** | Exact |
| **Main Call** | — | — | — | — | — | — | **FY2029** | **FY2029** | Exact |

### A.2 Graded Supplementary Figures & Step-by-Step Diagnostics

| Item | Metric | Derived Value | Author Value | Author Band | Match |
|---|---|---:|---:|---|---|
| **Supp 1a** | Continuous-time correlation time `tau` | `9.9837 min` (`0.1664 hr`, `599.0 s`; `e_0=0`: `9.9841 min`) | `9.98 min (0.1664 hr or 599 s)` | 9.48 to 10.49 min | Exact |
| **Supp 1b** | FY2029 `E_cond` | `73.8678 GWh/yr` | `73.87 GWh/yr` | 71.28 to 76.45 GWh/yr | Exact |
| **Supp 1c** | FY2031 `E_cond` | `106.8799 GWh/yr` | `106.88 GWh/yr` | 103.14 to 110.62 GWh/yr | Exact |
| Step 1 diag | `u = 15/tau`, `gamma(u)`, lag-1 ACF, `rho_2/rho_1` | `1.5024` (`e_0=0`), `0.6424`, `0.4184`, `0.2354` | `1.5024`, `0.6424`, `0.4184`, `0.2354` | — | Exact |
| Step 1 LRT | `2*DeltaLL` vs AR(1) / vs block-Matern-3/2 | Whittle `642.26` / `162.95`; Exact Kalman `642.96` / `161.31` | `642.3` / `162.9` | — | Exact |
| Step 1 annual | FY2028 / FY2030 `E_cond` | `45.9179` / `87.3327 GWh` | `45.92` / `87.33 GWh` | — | Exact |
| **Supp 2a** | Continuous-time slew rate `E[(dI/dt)^2]` | `47,829.28 A^2/hr^2` | `47,829.3 A^2/hr^2` | 46,155 to 49,503 A^2/hr^2 | Exact |
| **Supp 2b** | FY2030 `E_eddy` | `64.8274 GWh/yr` | `64.83 GWh/yr` | 62.56 to 67.10 GWh/yr | Exact |
| **Supp 2c** | FY2031 `E_eddy` | `66.8068 GWh/yr` | `66.81 GWh/yr` | 64.47 to 69.15 GWh/yr | Exact |
| Step 2 diag | 4 refined modes (cyc/hr); 4-mode vs `<0.50` `R^2` | `0.0416668, 0.0833332, 1.4149998, 2.6849998`; `0.9810` vs `0.7052` | Same 4 modes to 7 dec; `0.9810` vs `0.7052` | — | Exact |
| Step 2 annual | FY2028 / FY2029 `E_eddy` | `34.2889` / `43.3969 GWh` | `34.29` / `43.40 GWh` | — | Exact |
| **Supp 3a** | FY2031 `E[I_N^2]` | `84,049.62 A^2` | `84,050 A^2` | 81,108 to 86,991 A^2 | Exact |
| **Supp 3b** | FY2029 `E_neutral` | `34.2718 GWh/yr` | `34.27 GWh/yr` | 33.07 to 35.47 GWh/yr | Exact |
| **Supp 3c** | FY2031 `E_neutral` | `145.7824 GWh/yr` | `145.78 GWh/yr` | 140.68 to 150.88 GWh/yr | Exact |
| Step 3 diag | Partition; historical fit `R^2(I_N^2)` & `RMSE(I_N)` | `16/16/16`; `R^2(I_N^2)=0.9958` (`R^2(I_N)=0.9954`), `RMSE=1.90 A` | `16/16/16`; `R^2=0.9958 (RMSE=1.90 A)` | — | Exact |
| Step 3 annual | FY2028–FY2030 `E[I_N^2]`; FY2028 / FY2030 `E_neutral` | `6,090 / 19,759 / 40,426 A^2`; `10.56` / `70.12 GWh` | `6,090 / 19,759 / 40,426 A^2`; `10.56` / `70.12 GWh` | — | Exact |

### A.3 Verification of Alternatives Box Valid Routes & Tempting Wrong Approaches

| Source | Method / Shortcut | Derived Figure(s) & Call | Author Claim | Verified? |
|---|---|---|---|---|
| Box Valid 1 | Whittle spectral MLE (Step 1) | `tau=9.99 min`, FY29 `73.86`, FY31 `106.87 GWh`, call `FY2029` | `9.99 min`, `73.86`, `106.87`, `FY2029` | Exact (in band) |
| Box Valid 2 | Multi-scale Vanmarcke NLS 15m–120m (`m=1,2,3,4,6,8`) | `tau=10.13 min`, FY29 `73.50`, FY31 `106.33 GWh`, call `FY2029` | `10.13 min`, `73.50`, `FY2029` | Exact (in band) |
| Box Valid 3 | Huber-robust simultaneous harmonic fit (Step 2) | `47,812.3 A^2/hr^2`, FY30 `64.80 GWh`, call `FY2029` | `47,812.5`, `64.80`, `FY2029` | Exact (in band) |
| Box Valid 4 | Hann-tapered weighted harmonic fit (Step 2) | `47,742.1 A^2/hr^2`, FY30 `64.71 GWh`, call `FY2029` | `47,742.1`, `64.71`, `FY2029` | Exact (in band) |
| Box Valid 5 | Amplitude Wirtinger Flow L-BFGS + 120° snap (Step 3) | Identical 16/16/16 partition, FY31 `84,050 A^2`, `145.78 GWh`, `FY2029` | Identical, `84,050`, `145.78`, `FY2029` | Exact (in band) |
| Box Valid 6 | Continuous unsnapped rank-2 BM (Step 3) | FY31 `83,861 A^2`, FY31 `145.45 GWh`, call `FY2029` | `83,861`, `145.45`, `FY2029` | Exact (in band) |
| Box Wrong 1a | Direct 15-min feeder squaring (`gamma=1`) | FY29 `50.51`, FY31 `72.19 GWh`; FY29 ULR `7.88%` -> `FY2030` | `50.51`, `72.19`, `7.88%`, `FY2030` | Exact |
| Box Wrong 1b | Linear 15m/30m variance extrapolation | FY29 `62.68`, FY31 `90.26 GWh` | `62.68`, `90.26` | Exact |
| Box Wrong 1c | Uniform 1-hr resampling + FFT (Step 2) | `519.2 A^2/hr^2`, FY30 `0.70 GWh` -> `FY2031` | `0.70 GWh` | Exact |
| Box Wrong 1d | 30-min cubic spline analytic derivative (Step 2) | `1,113.0 A^2/hr^2`, FY30 `1.51 GWh`, FY29 ULR `6.92%` -> `FY2031` | `1.51 GWh`, `6.92%`, `FY2031` | Exact |
| Step 2.4 Wrong | Shortest-gap finite differences (`dt <= 0.50 hr`) | `4,281.7 A^2/hr^2`, FY30 `5.80 GWh` | `5.80 GWh` | Exact |
| Box Wrong 2a | Diagonal `1 + I_m + I_m^2` OLS (Step 3) | `R^2=0.2620`, FY29 `9.45`, FY31 `12.71 GWh`, FY29 ULR `7.80%` -> `NO_REOPENER` | `0.2620`, `9.45`, `12.71`, `7.80%`, `NO_REOPENER` | Exact |
| Box Wrong 2b | 1,176-feature degree-2 CV Ridge (Step 3) | 5-fold CV `R^2=0.32–0.35`, FY29 `24.27`, FY31 `96.37 GWh` | `val R^2=0.3406`, `24.27`, `96.37` | Exact |
| Step 3.4 Wrong | Random-start discrete coordinate descent (10 starts) | `R^2(I_N^2)` min `-0.82`, median `-0.71`, max `-0.59` (9/10 `<= -0.60`) | `R^2 <= -0.60` | Verified |
| Combine 3 | All 3 standard shortcuts combined | FY28–FY31 ULR: `4.16%, 4.41%, 4.01%, 3.60%` -> `NO_REOPENER` | `3.60% to 4.41%`, `NO_REOPENER` | Exact |

**Internal consistency (Part A.6):** PASS. Every figure is stated identically across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives Box; all sums and percentages reconcile at full floating-point precision; Step-by-Step labels (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`) are present and structurally independent (no step depends on another step's output).

---

## Part B: Determinism Audit, Fork Battery (16 Forks), and Seed Stability

### B.1 Committed Answer & Deciding Steps
- **Committed Call:** File statutory tariff reopener effective **FY2029** (`ULR(FY2028)=7.46% < 8.50%`, `ULR(FY2029)=9.02% >= 8.50%`).
- **Deciding Steps:** Three independent physical loss derivations governed by `schedule_tvec_ulr_2028.pdf` Sections 2.1–2.3 and 3.1–3.2: (1) continuous-time sub-hourly Joule variance deconvolution from 15-min integrating feeder meters; (2) unaliased multi-sinusoid harmonic slew-rate recovery above the 0.50 cyc/hr mean Nyquist limit from irregular SCADA polls; and (3) three-phase 120° phasor connectivity recovery for 48 unlabelled laterals from 480 synchronized neutral-CT hours.

### B.2 Comprehensive Fork List (16 Rows, All Executed in Code)

| # | Axis & Fork Description | Source | Computed Figure(s) & Call | Band / Call Impact | Pin (Quoted Schedule / Data Refutation) | Class |
|---|---|---|---|---|---|---|
| 1 | **Who counts / Scope:** Include 3 distractor registers (`warranty`, `relay`, `streetlighting`) or patrol notes | Choice point | No ULR loss parameters present; FY29 ULR `9.02%`, **FY2029** | In band / Same call | Schedule Sec 3.1 defines `E_loss(y) = E_cond(y) + E_eddy(y) + E_neutral(y) + 18.00`; distractor files sit outside Sec 2–3 | Stated |
| 2 | **Data anomalies / ETL:** Skip diagnostic quarantine, unit conversion (`kA`/`mA`), R2 supersession, or SA DST fold realignment | Choice point (Part B.10) | Raw `mv_feeder` mean `I^2` drops from `14,646.7` to `11,988.8 A^2` (-18.1%); keeping diag+R1 after unit conv shifts to `14,782.5 A^2` | Leaves band | Schedule Sec 1.2 explicitly mandates UTC/DST realignment, canonical units (A, Ohm, GWh/yr), excluding all 6 named diagnostic codes, and latest batch revision + unwrapped 16-bit sequence; operationalized identically by shipped `torrens_energy_balance_etl.py` | Stated |
| 3 | **Step 1 Diurnal detrending:** 24h-only (`h1`), 24h+12h+8h+6h (`h4`), or nonparametric 96-bin TOD mean vs 24h+12h (`h2`) | Choice point | `h1`: `tau=10.44`, FY29 `73.81`, FY31 `107.09`; `h4`: `tau=9.96`, FY29 `73.87`, FY31 `106.87`; `96bin`: `tau=9.99`, FY29 `73.34`, FY31 `105.95`; all **FY2029** | All **in band** / Same call | FFT of feeder current shows dominant spectral lines strictly at 24h and 12h; all reasonable diurnal detrenders stay well inside Step 1 bands and preserve `FY2029` | Valid variant (in band) |
| 4 | **Step 1 Valid estimator family neighbours:** Exact Kalman/Durbin-Levinson MLE, Whittle spectral MLE, Multi-scale Vanmarcke NLS (`m=1..8`), MoM from `rho_1`, MoM from `rho_2/rho_1` | Box valid 1–2 / Strongest rival | Kalman: `tau=9.98`, FY29 `73.87`, FY31 `106.88`; Whittle: `9.99`, `73.86`, `106.87`; NLS: `10.13`, `73.50`, `106.33`; MoM `rho_1`: `10.04`, `73.74`, `106.69`; MoM `rho_2/rho_1`: `10.37`, `72.92`, `105.47`; all **FY2029** | All **in band** / Same call | Every valid block-averaged OU estimator lands comfortably inside `tau` `[9.48, 10.49]`, FY29 `[71.28, 76.45]`, FY31 `[103.14, 110.62]` and yields `FY2029` | Valid variant (in band) |
| 5 | **Step 1 Aggregation / Weighting:** Fit heterogeneous per-feeder `tau_f` (12 independent MLEs) vs single pooled `tau` | Strongest rival / Choice point | Per-feeder `tau_f` range `9.50–10.37 min` (mean `9.99 min`), FY29 `73.84 GWh` (-0.04%), FY31 `106.83 GWh`, FY29 ULR `9.02%`, **FY2029** | All **in band** / Same call | Feeder homogeneity LRT yields `2*DeltaLL = 9.79` on 11 dof (`p = 0.55`, supporting common `tau`), and heterogeneous estimation stays within 0.04% of golden | Valid variant (in band) |
| 6 | **Step 1 Standardization & `ddof`:** Raw unstandardized variance-weighted pooling & `ddof=1` vs unit-variance standardized `ddof=0` | Choice point | Raw pool: `tau=10.00`, FY29 `73.83`, FY31 `106.83`; `ddof=1`: `tau=9.98`, FY29 `73.88`, FY31 `106.90`; both **FY2029** | All **in band** / Same call | Variation is `< 0.05%`; fully absorbed inside Step 1 bands | Valid variant (in band) |
| 7 | **Step 1 Alternative process families & shortcuts:** Block-averaged Matern-3/2, Block-averaged OU + white measurement noise, Discrete AR(1), Direct 15m squaring, Linear 15m/30m extrapolation | Strongest rival / Box wrong 1 | Block-Matern-3/2: `gamma=0.7572`, FY29 `63.97`, FY31 `92.17`, FY29 ULR `8.54%` (**FY2029**); OU+noise: `w_noise=0.028`, `tau=10.44`, FY29 `70.97`, FY29 ULR `8.88%` (**FY2029**); Direct 15m: FY29 `50.51`, FY29 ULR `7.88%` (**FY2030**); Lin 15m/30m: FY29 `62.68` | Leaves Step 1 band (Direct 15m flips call to `FY2030`) | **Pinned by Schedule Sec 2.1 & Sec 3.2 + archive diagnostics:** Direct 15m squaring violates Sec 2.1 (`integrates instantaneous squared current I_f(t)^2 continuously`); AR(1) rejected by `2*DeltaLL = 642.3` Whittle (`643.0` exact Kalman, `p < 1e-140`); Block-Matern-3/2 rejected by `2*DeltaLL = 162.9` Whittle (`161.3` exact Kalman, `p < 1e-36`); OU+white noise fails LRT (`2*DeltaLL = 3.74`, `p = 0.053`, `Delta BIC = +7.44` favoring pure OU) and Sec 2.1 omits meter white-noise term (contrasting Sec 2.2) | Forced / Stated |
| 8 | **Step 2 Valid estimator neighbours & grain:** Huber IRLS, Hann-tapered WLS, L1/LAD regression, exact UTC vs 6-dec `poll_hour_since_2025`, per-monitor separate fits across 4 `monitor_id`s, nominal freqs `[1/24, 1/12, 1.415, 2.685]` | Box valid 3–4 / Strongest rival | Huber: `47,812.3`, FY30 `64.80`; Hann: `47,742.1`, `64.71`; L1/LAD: `47,692.9`, `64.64`; `poll_hour` col: `47,829.3`, `64.83`; per-monitor mean: `47,829.5`, `64.83`; nominal freqs: `47,818.4`, `64.81`; all **FY2029** | All **in band** / Same call | All robust/weighted/per-monitor unaliased harmonic estimators land within `0.3%` of golden, deep inside Step 2 bands `[46,155, 49,503]` & `[62.56, 67.10]` | Valid variant (in band) |
| 9 | **Step 2 Frequency ceiling & white-noise exclusion:** Search up to 10 cyc/hr and/or add a 5th noise peak | Choice point | Max residual LS power in `[0.005, 10.0]` cyc/hr is `0.0148` (white noise, lag-1 corr `0.0058`); adding 5th peak at `3.2145 cyc/hr` shifts slew rate by `+0.52` (`47,829.8 A^2/hr^2`), **FY2029** | In band / Same call | Schedule Sec 2.2 explicitly pins `(excluding white instrument measurement noise)`; only 4 periodic modes exist above the white noise floor (`R^2 = 0.9810`) | Stated / Forced |
| 10 | **Step 2 Aliased / naive differentiation rivals:** Uniform 1-hr interp + FFT, 30-min cubic spline derivative, shortest-gap finite differences (`dt <= 0.50 hr`), low-freq `<0.50 cyc/hr` modes only | Box wrong 1 / Notes | 1h FFT: `519.2`, FY30 `0.70 GWh` (`FY2031`); 30m spline: `1,113.0`, FY30 `1.51 GWh`, FY29 ULR `6.92%` (`FY2031`); FD `<=0.50 hr`: `4,281.7`, FY30 `5.80 GWh` | Leaves band & flips call to `FY2031` | **Pinned by Schedule Sec 2.2 & Sec 3.2 + archive diagnostics:** Raw non-uniform Lomb-Scargle reveals two strong narrowband modes at `1.415` and `2.685 cyc/hr` raising `R^2` from `0.7052` to `0.9810`; uniform resampling/interpolation aliases or sinc-attenuates both modes | Forced / Stated |
| 11 | **Step 3 Valid solver neighbours & seed invariance:** Amplitude Wirtinger Flow, deterministic Rank-2 Gram PGD (seed-free), continuous unsnapped BM, 5 independent BM seeds (`144101, 42, 2028, 999999, 777`) | Box valid 5–6 / Strongest rival / Reproducibility | Wirtinger Flow & Gram PGD & all 5 BM seeds recover **identical** 16/16/16 partition: FY31 `84,050 A^2`, FY29 `34.27`, FY31 `145.78 GWh`; unsnapped BM: `83,861 A^2`, `145.45 GWh`; all **FY2029** | All **in band** / Same call | Exact discrete phase partition is globally unique and seed-invariant; even unsnapped continuous rank-2 sensing sits `-0.22%` from golden, inside `[81,108, 86,991]` | Valid variant (in band) |
| 12 | **Step 3 Discrete optimality uniqueness:** Any single-lateral phase swap from the recovered 16/16/16 partition | Choice point | Best of all 96 single-lateral swaps jumps RMSE from `1.90 A` to `21.24 A` (`R^2(I_N^2)` collapses from `0.9958` to `0.5020`) | Fails reconciliation | Uniqueness forced by `T=480` neutral-CT physical conservation identity (Schedule Sec 2.3 & Sec 3.2) | Forced |
| 13 | **Step 3 Regression / heuristic wrong rivals:** Diagonal `1 + I_m + I_m^2` OLS, 1,176-feature degree-2 CV Ridge, round-robin balanced 1/3 split, random-start discrete coordinate descent | Box wrong 2 / Notes | Diag OLS: `R^2=0.2620`, FY29 `9.45`, FY31 `12.71 GWh`, FY29 ULR `7.80%` (**NO_REOPENER**); CV Ridge: `val R^2=0.32–0.35`, FY29 `24.27`, FY31 `96.37 GWh`; Round-robin: `R^2=-0.72`, FY29 `10.51`, FY31 `33.46`; Random CD: `R^2 <= -0.59` | Leaves band & flips call | **Pinned by Schedule Sec 2.3 & Sec 3.2:** All fail historical neutral-CT reconciliation (`R^2 <= 0.35` vs `0.9958`, RMSE `1.90 A`) and violate 120° three-phase AC vector-sum conservation | Forced / Stated |
| 14 | **Step 3 Forecast seasonal weighting:** Arithmetic mean across 96 hours vs seasonal-weighted mean | Choice point | Each FY has exactly 24 hours in each of 4 seasonal months (Jan, Apr, Jul, Oct) -> seasonal-weighted and arithmetic means are identically equal (`84,050 A^2`, **FY2029**) | Identical / Same call | Schedule Sec 2.3 explicitly defines `arithmetic mean of squared neutral-return current I_N(h)^2 across the 96 filed representative seasonal hours` | Stated |
| 15 | **Combine — Denominator, core loss, leap-year hours, rounding:** (a) Sales-only denominator `E_loss / E_sales`; (b) Exclude 18.00 GWh core loss; (c) Leap-year 8,784 hr in FY2028; (d) Sum 2-dec rounded GWh components | Choice point | (a) Sales-only denom: FY28 `8.06%`, FY29 `9.91%` (**FY2029**); (b) Excl. core: FY29 `8.14%` (**FY2030**); (c) Leap 8,784h FY28: FY28 ULR `7.472%` (**FY2029**); (d) 2-dec rounded sum: FY29 `9.0203%` (**FY2029**) | (a,c,d) preserve **FY2029**; (b) flips call | All 4 constants/formulas are explicitly stated in Schedule Sec 2.1–2.3, Sec 3.1 (`E_loss / [E_billed_sales + E_loss]`, `E_core_fixed = 18.00 GWh/yr`, `8,760`), Sec 3.2 (`full internal floating-point precision`), and `tvec_fy2028_2031_network_outlook.xlsx` (`Hours_Per_Year = 8760` for all 4 FYs) | Stated |
| 16 | **Threshold boundary & combined valid-route margin:** `ULR >= 8.50%` vs `> 8.50%`, and simultaneous worst-case low/high valid-route combinations | Margin test (Part B.7) | Worst-case LOW valid combo (`per-feeder tau_f` + `Hann` + `unsnapped BM`): FY28 `7.450%`, FY29 `9.012%` (+0.512 pp); Worst-case HIGH valid combo (`MoM rho_1` + `OLS` + `snapped BM`): FY28 `7.451%`, FY29 `9.014%` -> total valid spread across FY29 ULR is `< 0.01 pp` vs `+0.52 pp` margin above `8.50%` and `-1.04 pp` below in FY28 | Well away from boundary / Same call | Gap to the 8.50% threshold (`+0.52 pp` in FY2029, `-1.04 pp` in FY2028) is `> 50×` the spread across all defensible valid methods (`< 0.01 pp`). Strict vs non-strict inequality irrelevant | Clean margin |

### B.3 Prompt-Instruction Replay & Population-as-Named (Part B.6 & Rule 4)
1. *"When will Torrens Valley Energy Co-operative Ltd first cross its 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, and what drives the annual loss profile?"*
   - Literal solver reads Schedule TVEC-ULR-2028 and `tvec_fy2028_2031_network_outlook.xlsx`, computes the annual loss breakdown across FY2028–FY2031 (`E_cond`, `E_eddy`, `E_neutral`, `18.00` core), and identifies the first year `>= 8.50%`: **FY2029** (`9.02%`, with FY2028 at `7.46%`). Author matches literally.
2. *"The statutory filing needs a short slide deck covering the trigger year and annual loss breakdown. Network finance will trace the FY2028 to FY2031 projections in a workbook, while engineering needs a Python script that rebuilds the figures from the operating records."*
   - Author's written supplementary blocks map directly to the three named deliverable types (`torrens_fy2028_ulr_regulatory_brief.pptx`, `torrens_fy2028_ulr_reopener_model.xlsx`, `torrens_fy2028_ulr_pipeline.py`) and rebuild all figures from the shipped operating records. Zero departure.

### B.4 Reproducibility & Seed Stability (Part B.9)
- Step 1 (conditional ARMA(1,1) MLE) and Step 2 (Lomb-Scargle + continuous VarPro + OLS) are purely deterministic.
- Step 3 (continuous rank-2 Burer-Monteiro L-BFGS factorization) uses random initialization with fixed NumPy seed `144101` (explicitly stated in `submission.md` Step 3.2) across 3 restarts.
- **Seed test:** Re-run across 4 independent seeds (`42`, `2028`, `999999`, `777`) plus deterministic seed-free Rank-2 Gram Projected Gradient Descent -> **100% identical 48-lateral 16/16/16 phase partition**, identical snapped FY2031 `E[I_N^2] = 84,049.62 A^2`, identical unsnapped FY2031 `E[I_N^2] = 83,860.58 A^2`, and identical call **FY2029**.

### B.5 Gates A–E Summary
- **Gate A (Correctness):** PASS — 0 mismatches across 48 checked figures, diagnostics, valid routes, and shortcuts; every file's grain and ETL conformance honored.
- **Gate B (Presence & Grounding):** PASS — every decisive constant, formula, parameter, and vocabulary term is grounded in `schedule_tvec_ulr_2028.pdf`, `tvec_fy2028_2031_network_outlook.xlsx`, and the 5 operational telemetry streams; zero external dependencies or contradictions.
- **Gate C (Uniquely Forced & Margin):** PASS — all 6 valid box routes and all defensible non-box rivals land deep inside every graded band and yield `FY2029` (`+0.52 pp` above ceiling vs `< 0.01 pp` valid-route spread); all answer-changing rivals are ruled out by quoted Schedule clauses and `p < 1e-35` / `R^2` archive diagnostics.
- **Gate D (Analytical Hardness, Not Semantics):** PASS — zero semantic ambiguity or planted-objective conflict; every divergence stems from genuine continuous-time/spectral/phase-retrieval estimation errors.
- **Gate E (Unambiguous Prompt & Deliverable Contract):** PASS — prompt pins entity, threshold (`8.50%`), window (`FY2028–FY2031`), and deliverable types without leaking methods; every supplementary ask has a single forced value, explicit units, and fair `+/- 3.5%` to `+/- 5%` bands.

---

## Fix

- **Where:** `none`
- **Exact change:** None required. All Pass 1 input-pack and `submission.md` defects are verified resolved, every deciding figure and diagnostic reproduces cleanly from the shipped archive, zero unpinned forks remain, and the build is ready to proceed (`APPROVE` / `READY`).
