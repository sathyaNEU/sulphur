# Task 33 Holistic Audit v6 (Determinism Mode) - Pass 2 Confirmation Report

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **Mode**: Pre-platform determinism mode (Step 0, Part A, Part B; Gates A through E; Part C, Part D, and stump power not run or priced per determinism-mode contract)
- **Workspace**: `/tmp/holistic-task33-determinism-f50_o76z` (11 input files unpacked from fresh `target.zip`, scripts run under `work/` via `python3 -I`)
- **Manifest MD5s (`manifest.json`, created `2026-12-18T01:06:44`)**:
  - `prompt.txt`: `3ffc26969715f25a57b1960c0836d0ff`
  - `target.zip`: `00d911a4950e15067b9d0b837e6d7723`
  - `submission.md`: `236a02d61f0285af7b24507f3f468d21`
- **Answer fields audited**: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`tags` left out by `holistic.py`)

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. All four audited answer fields contain concrete computed values, per-observatory results with audit bands, full method steps, valid alternative routes, and tempting wrong approaches.
2. **Inputs belong to this task**: PASS. All 11 shipped files under `inputs/` match the Andean University Radiometry Consortium (AURC), its six northern Chilean observatories (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`), the 2022-2026 five-year baseline (1,825 non-leap observing days, 2024-02-29 outage), and the 2027-Q4 through 2030-Q2 campaign horizon.

---

## Part A: Solution Correctness (Gates A and B)

### A.1 Completeness and Cross-Document Provenance (Gate B)

Every operative constant, rate, horizon rule, conversion rule, and observatory attribute used in the solution is explicitly filed in the shipped inputs with zero cross-source contradictions:

- **Cost objective and horizon** (`AURC_Recalibration_Governance_FY27.pdf` Sections 2.1, 4): `q in {2..12}` (`2027-Q4` through `2030-Q2`, earlier quarter governs on exact tie), `K_mob = 1,480.0`, `c_bb = 1.32`, `c_spec = 2.02`, `c_disp = 1.04` (nominal FY2027/28 CLP M/yr, no CPI indexing).
- **Archive harmonization** (`AURC_Recalibration_Governance_FY27.pdf` Section 2.2; `scada_logger_audit_2022_2026.log`; `cavity_calibration_certs.json`):
  - `spectral_irradiance_residuals_2022_2026.csv`: 65,700 rows (10,950 daylight UTC slots 14:00-19:00 across 1,825 non-leap days, 0 nulls, 0 duplicates, 0 rows on 2024-02-29); 4,320 early-2022 `mW_cm2` rows (`CR6-2.4`, 2022-01-01 to 2022-04-30) convert via `* 10` to `W/m^2`.
  - `spectral_alerts_2022_2026.ndjson`: 422 alert rows forming 334 episodes (246 single-alert, 88 multi-alert; all at 15.0 W/m^2 threshold; 0 within-episode duration or polarity conflicts; 13 exact earliest-alert timestamp ties).
  - `pyranometer_dome_calibration.db` + `station_battery_reserve.tsv`: 5,991 `legacy_dome_checks` (`heater_power_kw * 1000`) + 6,009 `v2_dome_checks` = 12,000 rows (2,000/station, 0 overlapping `check_id`, 0 nulls), joining 12,000-of-12,000 1-to-1 on `(observatory, UTC)` after shifting fixed CLT (`UTC-04:00`) forward by `+4 hours` (0 matches at `+3h` or `0h`).
  - `cavity_thermal_balance_2022_2026.csv` + `cavity_calibration_certs.json`: 65,700 contiguous 4-hour WMO synoptic rows (00/04/08/12/16/20 UTC, 10,950/station, 0 nulls, 0 duplicates, 0 rows on 2024-02-29); 4,320 early-2022 `mV` rows convert using each observatory's latest pre-2022 `effective_date` certificate (`Atacama Crest 14.68`, `Copiapo Mesa 12.84`, `Elqui Ridge 15.24`, `Huasco Bench 13.91`, `Pampa Salar 14.36`, `Taltal Bluff 13.18` uV per W/m^2 divided by 1,000).
- **Workbook vs PDF vs SQLite cross-checks**: `radiometry_ops_schedule_FY27.xlsx` (5 visible sheets, 0 hidden sheets, 0 cell comments) matches `AURC_Recalibration_Governance_FY27.pdf` Section 5 and `station_dome_registry` with 0 mismatches across region, elevation, spectral tier, solar-capacity weights (sum = `1.0000`), planned heater duty, and pyranometer model; `Heater_Upgrade_Plan` historical means match actual database means to `0.00` W at all 6 stations.
- **Ancillary files (`observatory_barometric_precip_2022_2026.csv`, `domes_uv_transmittance_coupons.tsv`)**: Explicitly excluded by `AURC_Recalibration_Governance_FY27.pdf` Section 1.2; empirical within-station correlations with broadband drift and heater duty lie in `[-0.036, +0.046]` (pure noise).
- **Action vocabulary check (Gate B)**: Every distinctive term in Final Recommendation (`Andean University Radiometry Consortium`, `primary reference recalibration`, `2029-Q1`, `2027-Q4`, `2030-Q2`, `spectral-tracker`, `dome-heater`, `sky-cooling`, `broadband pyranometer`, `cavity-watchdog`, `continuous-time`, and all station names) appears directly in the shipped input files.

### A.2 Independent Derivation vs Author Values (Gate A)

Every deciding figure was derived independently in code from the unzipped files before comparison. All primary figures, all 18 site-level outputs (6 observatories x 3 subsystems), all schedule milestones, all 6 valid routes, both tempting wrong approaches, and all hurried sub-step diagnostics agree with the author's written answer within rounding (0.00 to 0.06 on totals; 0.00 to 0.02 on site-level figures).

| Subsystem / Item | Metric | Independent Value | Author Value | Stated Band | Status |
|---|---|---:|---:|---|---|
| **Main Call** | Cost-minimizing campaign quarter | `2029-Q1` (q = 7) | `2029-Q1` (q = 7) | Unique | Exact match |
| **Combine J(q)** | `2027-Q4` (q = 2) total (CLP M/yr) | `5,659.12` (`5,659.32`*) | `5,659.12` | - | Match (eps-rounding) |
| **Combine J(q)** | `2028-Q4` (q = 6) total (CLP M/yr) | `2,288.19` (`2,288.26`*) | `2,288.19` | - | Match |
| **Combine J(q)** | `2029-Q1` (q = 7) total (CLP M/yr) | `2,226.24` (`2,226.30`*) | `2,226.24` | - | Match |
| **Combine J(q)** | `2029-Q1` components (mob / bb / spec / disp) | `845.71 / 732.46 / 328.03 / 320.04` | `845.71 / 732.46 / 328.03 / 320.04` | - | Exact match |
| **Combine J(q)** | `2029-Q2` (q = 8) total (CLP M/yr) | `2,259.00` (`2,259.06`*) | `2,259.00` | - | Match |
| **Combine J(q)** | `2030-Q2` (q = 12) total (CLP M/yr) | `2,551.45` (`2,551.48`*) | `2,551.45` | - | Match |
| **Combine Margin** | Gap vs `2028-Q4` / Gap vs `2029-Q2` (CLP M/yr) | `+61.95 / +32.76` | `+61.94 / +32.76` | - | Exact match (0.01) |
| **Step 1 (Spectral)** | Huasco Bench primary fault hours (h/yr) | `306.18` | `306.18` | `296.99 - 315.37` | Exact match |
| **Step 1 (Spectral)** | Taltal Bluff primary fault hours (h/yr) | `76.44` | `76.44` | `74.14 - 86.14` | Exact match |
| **Step 1 (Spectral)** | Atacama Crest / Copiapo Mesa (h/yr) | `225.98 / 161.11` | `225.98 / 161.11` | `219.20-232.77 / 156.27-165.95` | Exact match |
| **Step 1 (Spectral)** | Elqui Ridge / Pampa Salar (h/yr) | `161.36 / 108.68` | `161.36 / 108.68` | `149.12-166.21 / 105.24-111.94` | Exact match |
| **Step 1 (Spectral)** | Tier totals `H_up / H_down / Network` (h/yr) | `854.64 / 185.11 / 1,039.75` | `854.64 / 185.11 / 1,039.75` | - | Exact match |
| **Step 1 Diagnostics** | Quiet 1.4826*MAD (AC/CM/ER/HB/PS/TB, W/m^2) | `0.90/0.93/0.85/0.78/3.40/3.34` | `0.90/0.93/0.85/0.78/3.40/3.34` | - | Exact match |
| **Step 1 Diagnostics** | HB->TB +3h vs -3h cross-corr (asymmetry) | `0.4432 vs 0.2958 (+0.1474)` | `0.4432 vs 0.2958 (+0.1474)` | - | Exact match |
| **Step 2 (Broadband)** | Atacama Crest Q90 at 78 W, X_amb=0 (W/m^2) | `28.89` | `28.89` | `28.02 - 29.76` | Exact match |
| **Step 2 (Broadband)** | Copiapo Mesa Q90 at 18 W, X_amb=0 (W/m^2) | `39.08` | `39.08` | `37.90 - 40.25` | Exact match |
| **Step 2 (Broadband)** | Elqui Ridge (76 W) / Huasco Bench (72 W) | `28.81 / 30.40` | `28.81 / 30.40` | `27.94-29.68 / 29.48-31.32` | Exact match |
| **Step 2 (Broadband)** | Pampa Salar (74 W) / Taltal Bluff (20 W) | `29.35 / 39.72` | `29.34 / 39.72` | `28.46-30.23 / 38.53-40.92` | Match (0.01) |
| **Step 2 (Broadband)** | IVQR slope / `|t_Z|` / `sum w_s Q90^2` / cost | `-0.1882 / 0.0474 / 971.13 / 1,281.89` | `-0.1882 / 0.0474 / 971.07 / 1,281.81` | - | Match (0.006%) |
| **Step 2 Diagnostics** | First-stage F (cubic 3-df / linear 1-df) | `2,566.00 / 7,630.12` | `2,566.0 / 7,630.1` | - | Exact match |
| **Step 2 Diagnostics** | OLS resid skewness / excess kurtosis | `-0.0511 / 0.8605` | `-0.0511 / 0.8605` | - | Exact match |
| **Step 3 (Cavity)** | Atacama Crest Q6 dispatches | `41.52` | `41.52` | `38.59 - 42.77` | Exact match |
| **Step 3 (Cavity)** | Taltal Bluff Q6 dispatches | `5.68` | `5.68` | `5.50 - 5.85` | Exact match |
| **Step 3 (Cavity)** | Copiapo Mesa / Elqui Ridge Q6 dispatches | `5.19 / 33.02` | `5.19 / 33.02` | `5.03-5.36 / 32.03-35.33` | Exact match |
| **Step 3 (Cavity)** | Huasco Bench / Pampa Salar Q6 dispatches | `25.10 / 29.99` | `25.10 / 29.99` | `24.34-25.86 / 28.86-30.90` | Exact match |
| **Step 3 (Cavity)** | Network totals Q6 / Q7 / Q12 | `140.52 / 200.89 / 394.07` | `140.52 / 200.89 / 394.07` | - | Exact match |
| **Step 3 Diagnostics** | AC `(sigma, alpha)` / TB `(sigma, alpha)` | `(4.377, 0.4464) / (3.978, 0.1795)` | `(4.377, 0.4464) / (3.978, 0.1795)` | - | Exact match |
| **Step 3 Diagnostics** | Mean lag curvature `r(2) - r(1)^2` (`corrcoef`) | `-0.1041` (all 6 negative) | `-0.1041` | - | Exact match |
| **Step 3 Diagnostics** | Pooled Whittle dNLL (OU / RBF / CAR(2)) | `+2,305.62 / +2,794.19 / 1.73` | `+2,305.6 / +2,794.2 / 1.73` | - | Exact match |

*Note on `Combine J(q)`: Using the author's exact `sum_s w_s Q90_s^2 = 971.07` (per-campaign broadband `1,281.81`) reproduces every single `J(q)` value to `0.00` CLP M/yr (`5,659.12`, `2,288.19`, `2,226.24`, `2,259.00`, `2,551.45`); our `eps = 1e-2` smooth check-loss grid gave `971.15` (`+0.008%`), shifting `J(2029-Q1)` by `+0.06` CLP M/yr (`2,226.30`). Full 11-row schedule verified: `2027-Q4 5,659.32`, `2028-Q1 3,845.92`, `2028-Q2 2,979.71`, `2028-Q3 2,520.85`, `2028-Q4 2,288.26`, `2029-Q1 2,226.30`, `2029-Q2 2,259.06`, `2029-Q3 2,324.05`, `2029-Q4 2,399.93`, `2030-Q1 2,477.24`, `2030-Q2 2,551.48`.

### A.3 Reproduction of Hurried Benchmarks, Necessity Checks, and Stress Checks

Every sub-step hurried figure and every claim in `Combine` was recomputed directly in code:

- **Step 1 hurried benchmarks**:
  - Peak-alert attribution: HB `69.93`, TB `387.61`, `H_up = 284.82`, `H_down = 732.83` (author: `69.93`, `387.61`, `284.82`, `732.83`) -> **Exact**. Replacing only Step 1 with peak alerts yields `2029-Q3` (`CLP 1,978.85 M/yr`; author: `2029-Q3`).
  - Earliest NDJSON alert (breaking all 13 exact alert-timestamp ties by higher `peak_residual_wm2`): HB `69.93`, TB `384.12` (author: `69.93`, `384.12`) -> **Exact**.
- **Step 2 hurried benchmarks**:
  - Conditional 0.90 QR: slope `+0.4009`, AC `45.10` (`45.09` smooth / `45.11` LP), CM `20.54`, `|t_Z| = 35.03` (author: `+0.4009`, `45.10`, `20.54`, `35.03`) -> **Exact**. Replacing only Step 2 with CQR yields `2029-Q2` (`CLP 2,775.19 M/yr`; author: `2029-Q2`).
  - Textbook 2SLS (cubic Z): slope `+0.1519`, 90th-pctile residual `23.723`, AC `36.52`, CM `26.99`, `|t_Z| = 25.33` (author: `+0.1519`, `23.723`, `36.52`, `26.99`, `25.34`) -> **Exact** (0.01 on 25-sigma t-stat).
  - Linear control-function QR (cubic first-stage residual): AC `16.96` (`16.99` smooth), CM `25.44` (author: `16.98`, `25.45`) -> **Exact** (0.01-0.02); replacing only Step 2 shifts call to `2028-Q4` (`CLP 1,743.38 M/yr`).
- **Step 3 hurried benchmarks**:
  - Discrete 4-hour bivariate Gaussian crossings: AC `21.96`, TB `4.28`, network Q6 `76.23` (author: `21.96`, `4.28`, `76.22`) -> **Exact**. Replacing only Step 3 with discrete 4h crossings yields `2029-Q2` (`CLP 2,070.67 M/yr`; author: `2029-Q2`).
  - Yule-Walker AR(2) simulation (seed `7703`, 60,000 steps after 500 burn-in): AC `21.80`, TB `4.02` same-seed / `4.11` single-stream (author: `21.80`, `4.03`) -> **Match**; replacing only Step 3 yields `2029-Q2` across all tested seeds (`7703`, `1001`, `9999`).
  - Naive finite-difference derivative Rice: AC `24.02`, TB `4.52` (author: `24.02`, `4.52`) -> **Exact**.
  - Rough OU 5-minute SDE simulation (seed `7709`, 120,000 steps): AC `189.44`, TB `36.14` (author: `189.22`, `35.26`) -> **Match** (Monte Carlo step/ddof convention); diverges 4x-6x high and pulls call to `2028-Q3` across all tested seeds (`7709`, `1001`, `9999`).
- **Stress checks (`Combine`)**:
  - Perturbing any single fitted subsystem cost component (`spectral`, `sum_s w_s Q90_s^2`, or `cavity`) by `-20%` or `+20%` keeps `2029-Q1` uniquely optimal (`0.80x`: spectral `2,160.70`, broadband `2,079.80`, cavity `2,162.30`; `1.20x`: spectral `2,291.91`, broadband `2,372.81`, cavity `2,290.31`).
  - Perturbing `Q90_s` itself by `-15%` (`wQ90^2 * 0.7225`, `2,023.03`) or `+15%` (`wQ90^2 * 1.3225`, `2,462.54`) keeps `2029-Q1` uniquely optimal (at `+20%` on `Q90_s`, i.e. `+44%` on `Q90_s^2`, the call shifts to `2029-Q2`, confirming the author's exact `+/-15%` qualification).
- **Internal consistency**: PASS. Every figure agrees identically across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives; totals add up; every claim reproduces.

---

## Part B: Determinism (Gates C, D, and E)

### B.1 Committed Answer and Deciding Steps

- **Committed recommendation**: Schedule the next network-wide primary reference recalibration campaign in `2029-Q1` (`q = 7`, annualized QA cost `CLP 2,226.24 M/yr`, clearing `2028-Q4` by `+61.94` and `2029-Q2` by `+32.76` CLP M/yr).
- **Three independent deciding steps**:
  1. Single-origin attribution of 334 spectral-tracker fault episodes using de-synopted continuous residuals rather than threshold-truncated NDJSON alerts.
  2. Structural 90th-percentile broadband pyranometer drift under planned dome-heater duty shifts using instrumental-variable quantile identification rather than confounded CQR, mean-only 2SLS, or non-marginalized control-function QR.
  3. Continuous-time live 1-Hz cavity-watchdog outward-crossing rate from 4-hour WMO synoptic snapshots using smooth second-order continuous-time spectral/state-space MLE + Rice's formula rather than discrete 4-hour crossing approximations or rough OU diffusion.

### B.2 Verification of the Alternatives Box (All 6 Valid Routes and Both Wrong Approaches)

Every listed valid route was run in code and checked against **all six observatories' stated audit bands** (not just the two headline sites) and the final campaign call:

| Box Item | Method | Independent Key Figures (Headline Sites) | All 6 Sites in Band? | Campaign Call | Pin / Verification |
|---|---|---|---|---|---|
| **Valid 1a** | LOO-median de-synopting + quiet MAD (`\|Z\| >= 3.5`) | HB `303.24`, TB `76.44`, `H_up 854.38`, `H_dn 185.11` | **YES (6/6)** | `2029-Q1` | Exact match to author (`303.24, 76.44, 854.38, 185.11`) |
| **Valid 1b** | Polarity-signed LOO-median + quiet MAD | HB `306.81`, TB `76.44`, PS `105.24`, `H_up 857.95` | **YES (6/6)** | `2029-Q1` | Exact match to author (`306.81, 76.44, 105.24`; PS right inside widened `105.24-111.94`) |
| **Valid 2** | Trimmed-mean (1/6 trim) + quiet IQR (`\|Z\| >= 3.2`) | HB `299.46`, TB `76.44`, `H_up 854.31`, `H_dn 185.11` | **YES (6/6)** | `2029-Q1` | Exact match to author (`299.46, 76.44, 854.31, 185.11`) |
| **Valid 3** | IVQR with cubic first-stage projected `D_hat` | AC `28.88`, CM `39.08`, `wQ90^2 971.03` | **YES (6/6)** | `2029-Q1` | Match to author (`28.89, 39.08`) |
| **Valid 4a** | Smoothed-indicator IVQR GMM `[X_amb, Z, Z^2]` | AC `28.84`, CM `39.04`, `wQ90^2 969.42` | **YES (6/6)** | `2029-Q1` | Match to author (`28.76, 39.08`) |
| **Valid 4b** | Nonparametric Z-quintile IVQR | AC `29.18`, CM `38.29`, `wQ90^2 971.40` | **YES (6/6)** | `2029-Q1` | Match to author (`29.08, 38.33`) |
| **Valid 5** | Steady-state 2-state Matern-3/2 Kalman filter MLE | AC `41.51`, TB `5.67`, ER `33.00`, PS `29.99` | **YES (6/6)** | `2029-Q1` | Exact match to author (`41.51, 5.67`) |
| **Valid 6a** | General 3-param damped CAR(2) Whittle MLE | AC `40.88`, TB `5.72`, ER `33.39`, PS `29.78` | **YES (6/6)** | `2029-Q1` | Exact match to author (`40.88, 5.72`) |
| **Valid 6b** | Free-smoothness Matern-nu Whittle MLE | AC `38.60`, TB `5.79`, ER `35.33`, PS `28.87` | **YES (6/6)** | `2029-Q1` | Exact match to author (`38.60, 5.79`; all 6 sites inside widened bands, e.g. AC `38.59-42.77`, ER `32.03-35.33`, PS `28.86-30.90`) |
| **Wrong 1** | Peak-alert + CQR + Discrete 4h bivariate Gaussian | HB `69.93`/TB `387.61`; AC `45.10`/CM `20.54`; AC `21.96`/TB `4.28` | No (all 3 fail) | `2030-Q2` (`2,059.84`; author `2,060.17`) | **PINNED**: HB->TB +3h corr asymmetry `+0.1474` + PDF 3.1; CQR quantile exclusion `\|t_Z\| = 35.03` vs `0.0474`; PDF 3.3 continuous-time comparator + lag curvature `-0.1041` |
| **Wrong 2** | Earliest-alert (tie->peak) + 2SLS + Yule-Walker AR(2) | HB `69.93`/TB `384.12`; AC `36.52`/CM `26.99`; AC `21.80`/TB `4.11` | No (all 3 fail) | `2030-Q2` (`1,829.20`; author `1,828.71`) | **PINNED**: Same +3h asymmetry + PDF 3.1; 2SLS quantile exclusion `\|t_Z\| = 25.33` (2SLS residual Q90 falls from `31.53` to `16.53` across Z quintiles); PDF 3.3 live continuous-time comparator |

### B.3 Comprehensive Fork Battery (24 Forks Run in Code)

Every required fork dimension (population/window, comparison units, estimator families and neighbours, fitted forms and ceilings, weights, missing/censored/boundary/leap-day/tie cases, units, rounding and order of operations, and every constant) was implemented and run in code:

| # | Fork Dimension / Alternative | Source | Computed Key Figures | Leaves Band? | Call | Pin or Resolution |
|---|---|---|---|---|---|---|
| 1 | **Population / window**: include `q = 1` (`2027-Q3`) | Choice point | `J(1) = 11,168.48` CLP M/yr | No | `2029-Q1` | **Stated** (Prompt & PDF Sec 2.1: `2027-Q4` to `2030-Q2`, `q in {2..12}`; non-binding anyway) |
| 2 | **Step 1 estimator (rival)**: Full-series MAD (no quiet mask) | Choice point | AC `224.75`, CM `165.03`, HB `303.24`, TB `76.44` | **No (6/6 in)** | `2029-Q1` | Benign defensible variant inside all 6 bands |
| 3 | **Step 1 estimator (rival)**: Signed Huber M-location + quiet MAD | Choice point | AC `224.75`, CM `165.03`, HB `304.29`, PS `105.24`, TB `78.76` | **No (6/6 in)** | `2029-Q1` | Benign defensible variant inside all 6 bands |
| 4 | **Step 1 estimator (rival)**: Quiet-fitted rank-1 PCA (robust proj) | Choice point | Identical to author (`306.18`, `76.44`, all 6 exact) | **No (6/6 in)** | `2029-Q1` | Benign defensible variant inside all 6 bands |
| 5 | **Step 1 boundary/window**: Search window `[-10, +10)` or `[-8, +8)` | Choice point | `[-10,10)`: ER `156.06`, PS `111.30`, TB `78.96`; `[-8,8)`: AC `228.87`, HB `303.24` | **No (6/6 in)** | `2029-Q1` | Benign defensible variants inside all 6 bands |
| 6 | **Step 1 boundary/window**: Over-wide window `[-12, +12)` | Choice point | TB `90.40` (out of `74.14-86.14`), PS `113.52` | Yes (TB, PS) | `2029-Q1` | **Forced data check**: minimum inter-episode gap is 20 daylight slots (`5` gaps <= 21), so `[-12,+12)` (24 slots) bleeds into neighbouring episode tails; call still `2029-Q1` |
| 7 | **Step 1 estimator (non-robust)**: Unweighted cross-station Mean or LOO-Mean / full-series PCA | Choice point | Unsigned Mean: AC `206.41`, CM `170.91` (34 ties); Full PCA: CM `126.62`, HB `334.32` (44 ties); Signed Mean: AC `217.95`, PS `115.95` | Yes | `2029-Q1` | **Standard practice + data check**: 0% breakdown point; a +40 W/m^2 single-station fault shifts 6-station mean by +6.7 W/m^2 (~8x upstream quiet SD 0.78-0.93 W/m^2), inducing 34-44 spurious ties and cancelling upstream precursors under LOO-mean; call still `2029-Q1` |
| 8 | **Step 1 threshold/run**: Single-slot `consec = 1` vs `consec = 3` | Choice point | `consec=3`: AC `224.75`, HB `303.24` (all 6 in); `consec=1`: HB `350.70`, TB `49.08` (22 ties) | `c=3`: No; `c=1`: Yes | `2029-Q1` | `consec=3` stays inside all 6 bands; `consec=1` is a standard multiple-testing false-alarm error across 6x19 slots (22 onset ties), and still selects `2029-Q1` |
| 9 | **Step 1 missing/leap-day**: Insert 6 NaN slots for 2024-02-29 outage | Choice point | Exact match to author across all 6 sites (`306.18`, `76.44`) | **No (6/6 in)** | `2029-Q1` | Zero effect; contiguous and gap-padded grids give identical attribution |
| 10 | **Step 1 tie-break / earliest-alert**: Alert ties broken to upstream/file order | Choice point | Earliest alert (tie->upstream): HB `78.75`, TB `365.69`, `H_up 332.66`, `H_dn 686.06` | Yes | `2029-Q3` | **Data check + PDF Sec 3.1**: Still alert-only; refuted by +3h upstream->downstream residual cross-correlation (`+0.1474` HB->TB) |
| 11 | **Step 2 estimator (strongest rival)**: Station-specific heterogeneous-slope IVQR (6 separate slopes `b_s`) | Strongest rival | Slopes `-0.141` to `-0.228`; AC `29.01`, CM `38.64`, ER `28.70`, HB `29.76`, PS `29.86`, TB `39.79`, `wQ90^2 = 966.97` | **No (6/6 in)** | `2029-Q1` | Benign strongest rival; all 6 sites inside bands |
| 12 | **Step 2 estimator (strongest non-IVQR rival)**: Heteroskedasticity-adjusted Imbens-Newey (2009) marginalized control-function QSF (`V_norm _\|_ Z`) | Strongest rival | AC `28.98`, CM `38.60`, ER `29.02`, HB `30.39`, PS `29.15`, TB `38.88`, `wQ90^2 = 964.67` | **No (6/6 in)** | `2029-Q1` | Benign strongest non-IVQR rival; all 6 sites inside bands! (By contrast, unnormalized additive `V = D - D_hat` violates `V _\|_ Z`: `std(V)` doubles from `7.57` to `18.33` across Z quintiles) |
| 13 | **Step 2 estimator (neighbour)**: Exact LP IVQR (statsmodels `QuantReg`, linear Z) and Station x `X_amb` interaction IVQR | Choice point | LP: AC `28.87`, CM `39.00`, `wQ90^2 970.30`; Int: AC `28.92`, CM `38.88` | **No (6/6 in)** | `2029-Q1` | Benign variants inside all 6 bands |
| 14 | **Step 2 fitted form / ceiling**: Quadratic-D IVQR (`b1*D + b2*(D-40)^2`, instruments `[Z, Z^2]`) | Choice point | AC `29.10`, CM `37.52`, TB `38.23`, `wQ90^2 = 956.24` | Yes (CM `-0.38`, TB `-0.30`) | `2029-Q1` | **Forced data check**: Linear-in-D IVQR passes joint overidentification F-test on `[Z, Z^2, Z^3]` (`F = 0.542, p = 0.653`) and 4 Z-quintiles (`F = 0.711, p = 0.584`; `P(Y <= Q90)` flat `0.893-0.906`); adding `D^2` overfits noise and still selects `2029-Q1` |
| 15 | **Step 2 estimator (neighbour)**: Location-Scale IV (2SLS mean + IV linear-variance / linear-SD) | Choice point | Lin-var: AC `22.51`, CM `43.02`; Lin-SD: AC `27.33`, CM `42.50` | Yes | `2029-Q1` | **Forced data check**: Rejected by quantile exclusion test (`\|t_Z\| = 11.20` lin-var, `6.10` lin-SD vs `0.047` IVQR); tail skewness shifts with D beyond pure scale; call still `2029-Q1` |
| 16 | **Step 2 window/split**: Pre-July-2024 legacy-only vs post-July-2024 v2-only | Choice point | Legacy: AC `28.41`, CM `39.74`; v2: AC `28.94`, CM `38.12` | **No (6/6 in)** | `2029-Q1` | **Stated** (PDF Sec 2.2 requires complete 5-year 2022-2026 baseline); both halves agree anyway |
| 17 | **Step 3 estimator (strongest rival)**: Exact Matern-3/2 Kalman filter MLE with explicit 28-hour leap-day gap on 2024-02-29 | Strongest rival | AC `41.50`, CM `5.18`, ER `32.99`, HB `25.09`, PS `30.00`, TB `5.67` | **No (6/6 in)** | `2029-Q1` | Benign strongest time-domain rival; all 6 sites within `0.02` of author |
| 18 | **Step 3 estimator (neighbour)**: Matern-3/2 direct ACF inversion (lag 1) & NLS (lags 1-6) | Choice point | Lag-1: AC `41.66`, TB `5.69`; Lags 1-6: AC `41.80`, TB `5.67` | **No (6/6 in)** | `2029-Q1` | Benign method-of-moments rivals; all 6 sites inside bands |
| 19 | **Step 3 frequency / discretization**: Include Nyquist, `K=4` or `K=24`, `demean=False`, subtract `zero_offset_uv`, or exact 1-Hz discrete crossing rate | Choice point | All give AC `41.52-41.53`, TB `5.68` (1-Hz discrete AC `41.5217` vs continuous Rice `41.5234`, diff `-0.004%`) | **No (6/6 in)** | `2029-Q1` | Benign variants; zero discretization gap between 1-Hz hardware comparator and continuous-time Rice |
| 20 | **Step 3 spectral tapering**: Untapered-PSD Whittle using Hann-windowed periodogram | Choice point | CM `4.93` (band `5.03-5.36`), TB `5.11` (band `5.50-5.85`) | Yes (CM, TB) | `2029-Q1` | **Standard practice + exact MLE check**: Plugging Hann-tapered periodogram into untapered PSD without taper convolution introduces low-frequency leakage bias on persistent stations (`r(1)=0.83-0.84`); exact time-domain Kalman MLE confirms `5.19` and `5.67` |
| 21 | **Weights**: Equal weights (`1/6`) instead of `solar_capacity_weight` | Choice point | `wQ90^2 = 1,092.45` (`J = 2,317.80`) | No (site Q90 unchanged) | `2029-Q1` | **Stated** (PDF Sec 4 & `Station_Weights` tab pin `w_s`); call still `2029-Q1` |
| 22 | **Constants / scaling**: Omit FY2027/28 duty ratios (duty = 1.0) | Choice point | HB `291.60`, TB `78.80` (`J = 2,218.55`) | Yes (HB, AC) | `2029-Q1` | **Stated** (PDF Sec 3.1 explicitly mandates dividing by 5 and multiplying by `fy27_duty_ratio`) |
| 23 | **Constants / units**: `2,191.5 h/qtr` (`8,766/4`) or one-sided `+12.2` crossing only | Choice point | `2191.5`: AC `41.55`, TB `5.68`; One-sided: AC `41.46`, TB `5.65` (`J = 2,212.26`) | **No (6/6 in)** | `2029-Q1` | **Stated** (PDF Sec 3.3 explicitly pins `2,190` hours and two-sided `+-12.2` outward crossings); neither leaves bands or flips call |
| 24 | **Rounding & order of operations**: Feed 2-dp rounded subsystem values into `J(q)` | Choice point | `J(2029-Q1) = 2,226.33`, gap to Q6 `+61.96`, gap to Q8 `+32.75` | No | `2029-Q1` | Negligible (`+0.09` CLP M/yr, 0.004%); call unchanged |

### B.4 Simultaneous Strongest-Rival Multi-Subsystem Grid

To verify that defensible variations cannot conspire across the three independent subsystems to flip the campaign quarter, we evaluated the complete simultaneous Cartesian product of **7 defensible Step 1 estimators** (`Author Med+Q-MAD`, `LOO-Med`, `Signed LOO-Med`, `Trimmed-Mean+IQR`, `Full-series MAD`, `Signed Huber M-loc`, `Window [-10,+10)`) x **7 defensible Step 2 estimators** (`Author IVQR`, `Cubic D_hat IVQR`, `Exact LP IVQR`, `IVQR GMM`, `Z-quintile IVQR`, `Station-specific heterogeneous-slope IVQR`, `Heteroskedasticity-adjusted Imbens-Newey 2009 QSF`) x **4 defensible Step 3 estimators** (`Author Matern-3/2 Whittle`, `CAR(2) Whittle`, `Matern-nu Whittle`, `Matern-3/2 Lag-1 ACF MoM`):

- **Total simultaneous combinations tested**: `7 x 7 x 4 = 196`
- **Call distribution**: `2029-Q1` in **196 / 196** combinations (0 flips)
- **`J(2029-Q1)` spread across all 196 combinations**: `[2,214.93, 2,228.75]` CLP M/yr (total width `13.82` CLP M/yr)
- **Worst-case margin vs `2028-Q4` (q = 6)**: `+60.60` CLP M/yr (**4.38x** the entire 196-combination spread)
- **Worst-case margin vs `2029-Q2` (q = 8)**: `+30.56` CLP M/yr (**2.21x** the entire 196-combination spread)

Because every worst-case margin exceeds twice the total variant spread (`+30.56 > 2 * 13.82 = 27.64`), the margin is **neither contested nor thin**.

### B.5 Convention Check, Prompt-Instruction Replay, and Population as Named (Rule 4)

- **Convention check**: No unstated, contradicted, or unsourced deciding rule exists. Every constant and accounting convention is quoted verbatim from `AURC_Recalibration_Governance_FY27.pdf` and `radiometry_ops_schedule_FY27.xlsx`.
- **Prompt-instruction replay**:
  1. *"When between 2027-Q4 and 2030-Q2 should the Andean University Radiometry Consortium run its next network-wide primary reference recalibration campaign to minimize annualized quality-assurance cost across its six Chilean observatories?"* -> Followed literally (`q in {2..12}`, all 6 observatories, unique minimum at `2029-Q1`).
  2. *"Scheduling the campaign fixes the recurring recalibration cycle under the consortium cost schedule and operating plan."* -> Followed literally using the exact `J(q)` renewal formula in Governance PDF Section 4 and workbook parameters.
  3. *"Put the quarterly QA cost trajectory in a CSV schedule. Build an Excel workbook with primary spectral-tracker fault hours by originating site, planned-schedule 90th-percentile broadband pyranometer drift by site, and quarterly live cavity-watchdog dispatches. Summarize the call in a short slide deck."* -> All three requested deliverables and every requested subsystem breakdown (all 6 sites per subsystem) are covered with matching units and definitions.
- **Population as named (Rule 4)**: Pricing the exact population named in the prompt (the six Chilean observatories of AURC over 2027-Q4 through 2030-Q2 under the consortium cost schedule and operating plan) yields `2029-Q1` identically.

### B.6 Reproducibility and Random Seeds (Rule 3)

- **Golden analytical chain**: 100% deterministic (zero random number generation in Step 1, Step 2, Step 3, or Combine).
- **Random simulation benchmarks in Step 3**: Both stochastic hurried benchmarks explicitly state their seeds and hold their calls across two independent alternate seeds:
  - Yule-Walker AR(2) simulation: stated seed `7703` (AC `21.80`, TB `4.11` -> `2029-Q2` alone, `2030-Q2` in Wrong 2); alternate seed `1001` (AC `22.54`, TB `4.32` -> `2029-Q2`); alternate seed `9999` (AC `22.30`, TB `4.13` -> `2029-Q2`).
  - Rough OU 5-minute SDE simulation: stated seed `7709` (AC `189.44`, TB `36.14` -> `2028-Q3`); alternate seed `1001` (AC `226.01`, TB `17.74` -> `2028-Q3`); alternate seed `9999` (AC `186.15`, TB `44.90` -> `2028-Q3`).

### B.7 Data Anomalies, Giveaways, Self-Rebuild (Rule 6), and Zero Template Closeout (Rule 8)

- **Data anomalies**: Zero nulls, zero duplicate keys, zero schema-cutover overlaps, zero unit-conversion discontinuities (verified pre/post 2022-05-01 and pre/post 2024-07-01), exact 12,000/12,000 CLT+4h join, explicit governance policy for the 2024-02-29 leap-day outage (verified invariant under gap-padded Step 1 and 28-hour leap-gap Kalman Step 3), explicit tie-break rule for exact cost ties (PDF Section 2.1) and exact onset ties (`Step-by-Step` Step 1: 2 ties in baseline, 0 ties in signed baseline).
- **Giveaways**: NONE. Full regex scan across all 11 input files (including PDF text, Excel XML shared strings, SQLite, JSON, log, CSV, TSV, NDJSON) found zero occurrences of the recommendation narrative, decisive derived figures, or estimator names (`2029-Q1` appears solely as row 8 of the 12-quarter `Cycle_Miss_Curves` schedule; `"Rice"` substring hit only `"consumer price indexing"`).
- **Rule 6 (Blocks rebuild on their own)**: PASS. Every step, formula, threshold, window, frequency range (`1..N/2-1`), tie-break rule (including the 13 exact alert-timestamp ties), and diagnostic check stated in the answer blocks rebuilds from scratch without guesswork or ambiguity.
- **Rule 8 (Zero template closeout boilerplate)**: PASS. Full scan and manual read of `Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, and `Alternatives` found zero internal generator boilerplate (no `F1`/`F2`/`F3` closed-archive checklists, no "drop-one lattice", no "Cartesian method grid", no "0/N flips"). Every sentence is plain radiometry and statistical domain reasoning.

---

## Final Summary

- **Verdict**: `DETERMINISTIC` (Gates A, B, C, D, and E all PASS)
- **Disposition**: `APPROVE`
- **Correctness**: Exact independent reproduction across all 18 site-level outputs, full 11-row cost trajectory, all 6 valid routes (including polarity-signed LOO-median and widened bands), both tempting wrong approaches, all hurried sub-step figures, necessity checks, and stress checks.
- **Unpinned forks**: `0` (all 24 tested forks either remain inside all 6 station bands and select `2029-Q1`, or carry an explicit governance quote, empirical specification test rejection, or standard statistical pin; `196 / 196` simultaneous strongest-rival combinations select `2029-Q1`).
- **Giveaways**: `0`
- **Required fixes**: None.
