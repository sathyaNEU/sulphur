# Holistic Audit v6 Determinism Report (Pass 4): task33

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness (Part A):** `correct`
- **Determinism (Part B):** `pinned` (0 unpinned forks)
- **Giveaways / Method Leaks:** `none`
- **Template Closeout (Rule 8):** `clean` (0 boilerplate hits)
- **Must-Fix Remaining:** `0` (all three Pass 3 must-fix items verified resolved; revised natural-prose SCADA log entries verified clean and fully pinning)

## Workspace and Manifest Provenance

- **Staged Workspace:** `/tmp/holistic-task33-determinism-1k91w6dn` (created via `python3 .claude/skills/determinism-check/holistic.py task33 --mode determinism`)
- **Mode:** `determinism` (pre-platform pass; Step 0, Part A, Part B, and Gates A to E)
- **Client Text:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Manifest MD5s:**
  - `prompt.txt`: `cd726f47e78864dcbb7fd74745e5c863`
  - `target.zip`: `d259f6168654c72786ccd5f11b596fbd`
  - `submission.md`: `7ad98207774368a976fe86d3723a517f`
- **Staged Input Files (11):** `AURC_Recalibration_Governance_FY27.pdf`, `cavity_calibration_certs.json`, `cavity_thermal_balance_2022_2026.csv`, `domes_uv_transmittance_coupons.tsv`, `observatory_barometric_precip_2022_2026.csv`, `pyranometer_dome_calibration.db`, `radiometry_ops_schedule_FY27.xlsx`, `scada_logger_audit_2022_2026.log`, `spectral_alerts_2022_2026.ndjson`, `spectral_irradiance_residuals_2022_2026.csv`, `station_battery_reserve.tsv`
- **Answer Fields Evaluated:** Final recommendation, Supplementary questions, Step-by-step solution, Alternative answers / paths (tags excluded). All computations executed in isolated scripts under `work/` via `python3 -I`.

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final recommendation names a single committed campaign quarter (`2029-Q1`) and six headline subsystem figures; Supplementary questions list all 18 site-level subsystem point estimates and audit bands alongside the three requested deliverable summaries; Step-by-step solution is labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`; Alternatives box lists 6 valid routes and 2 tempting wrong approaches with explicit figures and pins.
2. **Inputs belong to this task:** PASS. All 11 input files match the Andean University Radiometry Consortium (AURC), the six northern Chilean observatories (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`), the five-year 2022-01-01 to 2026-12-31 archive (1,825 non-leap days; 2024-02-29 outage), and the FY2027/28-FY2029/30 11-quarter candidate horizon (`2027-Q4` through `2030-Q2`).

---

## Part A: Solution Correctness (Independent Derivation vs Author)

### A.1 Main Recommendation and Full 11-Quarter Cost Curve J(q)

Governance formula (`AURC_Recalibration_Governance_FY27.pdf` Section 4; `radiometry_ops_schedule_FY27.xlsx`):

`J(q) = (4 / q) * [ 1,820.0 + 1.32 * sum_s(w_s * Q90_s(d_s)^2) + sum_{k=1..q}( 0.25 * 2.02 * (H_up * m_up(k) + H_down * m_down(k)) + 1.16 * sum_s(N_cav_s(k)) ) ]`

| q | Calendar Quarter | Mobilization (CLP M/yr) | Broadband (CLP M/yr) | Spectral Loss (CLP M/yr) | Cavity Dispatches (CLP M/yr) | Derived J(q) (CLP M/yr) | Author J(q) (CLP M/yr) | Agreement |
|---|---|---|---|---|---|---|---|---|
| 2 | 2027-Q4 | 3,640.00 | 2,563.87 | 52.52 | 104.74 | 6,361.13 (6,360.85 at eps=0.05) | 6,360.85 | Agree |
| 3 | 2028-Q1 | 2,426.67 | 1,709.25 | 71.91 | 133.77 | 4,341.60 | (in CSV) | Derived |
| 4 | 2028-Q2 | 1,820.00 | 1,281.94 | 101.49 | 185.90 | 3,389.33 | (in CSV) | Derived |
| 5 | 2028-Q3 | 1,456.00 | 1,025.55 | 147.31 | 264.77 | 2,893.63 | (in CSV) | Derived |
| 6 | 2028-Q4 | 1,213.33 | 854.62 | 212.89 | 367.60 | 2,648.45 (2,648.34 at eps=0.05) | 2,648.34 | Agree |
| **7** | **2029-Q1** | **1,040.00** | **732.53 (732.46)** | **328.03** | **486.90** | **2,587.47 (2,587.38 at eps=0.05)** | **2,587.38** | **Agree (unique min)** |
| 8 | 2029-Q2 | 910.00 | 640.97 | 464.53 | 614.28 | 2,629.77 (2,629.71 at eps=0.05) | 2,629.71 | Agree |
| 9 | 2029-Q3 | 808.89 | 569.75 | 588.46 | 742.92 | 2,710.02 | (in CSV) | Derived |
| 10 | 2029-Q4 | 728.00 | 512.77 | 695.82 | 868.28 | 2,804.87 | (in CSV) | Derived |
| 11 | 2030-Q1 | 661.82 | 466.16 | 787.72 | 987.67 | 2,903.36 | (in CSV) | Derived |
| 12 | 2030-Q2 | 606.67 | 427.31 | 866.14 | 1,099.79 | 2,999.91 (2,999.93 at eps=0.05) | 2,999.93 | Agree |

- **Main Call:** `2029-Q1` (`q = 7`), clearing `2028-Q4` by CLP `60.96` M/yr (derived `60.98`) and `2029-Q2` by CLP `42.33` M/yr (derived `42.31`). Note: `sum_s(w_s * Q90_s^2)` is `971.07` (per-campaign cost `1,281.81`) at smooth check-loss `eps = 0.05` and `971.12` (`1,281.88`) at `eps = 1e-3`, a `0.005%` numerical tolerance difference with zero effect on any site Q90_s at 2 decimal places or on any rounded margin above CLP 0.02 M/yr.

### A.2 All 18 Site-Level Subsystem Point Estimates

| Subsystem / Observatory | Derived Value | Author Value | Author Audit Band | Status |
|---|---|---|---|---|
| **Step 1: Annual Primary Spectral-Tracker Fault Hours (h/yr)** | | | | |
| Atacama Crest (Upstream) | 225.98 | 225.98 | 219.20 to 232.77 | Exact match |
| Copiapo Mesa (Upstream) | 161.11 | 161.11 | 156.27 to 165.95 | Exact match |
| Elqui Ridge (Upstream) | 161.36 | 161.36 | 149.12 to 166.21 | Exact match |
| **Huasco Bench (Upstream, headline)** | **306.18** | **306.18** | **296.99 to 315.37** | **Exact match** |
| Pampa Salar (Downstream) | 108.68 | 108.68 | 105.24 to 111.94 | Exact match |
| **Taltal Bluff (Downstream, headline)** | **76.44** | **76.44** | **74.14 to 86.14** | **Exact match** |
| Tier totals: `H_up` / `H_down` / Network | 854.64 / 185.11 / 1,039.75 | 854.64 / 185.11 / 1,039.75 | n/a | Exact match |
| **Step 2: Planned-Schedule Structural Q90 Broadband Drift at X_amb = 0 (W/m^2)** | | | | |
| **Atacama Crest (78.0 W, headline)** | **28.89** | **28.89** | **28.02 to 29.76** | **Exact match** |
| **Copiapo Mesa (18.0 W, headline)** | **39.08** | **39.08** | **37.90 to 40.25** | **Exact match** |
| Elqui Ridge (76.0 W) | 28.81 | 28.81 | 27.94 to 29.68 | Exact match |
| Huasco Bench (72.0 W) | 30.40 | 30.40 | 29.48 to 31.32 | Exact match |
| Pampa Salar (74.0 W) | 29.34 | 29.34 | 28.46 to 30.23 | Exact match |
| Taltal Bluff (20.0 W) | 39.72 | 39.72 | 38.53 to 40.92 | Exact match |
| Weighted `sum w_s Q90_s^2` / Campaign cost (CLP M) | 971.07 / 1,281.82 | 971.07 / 1,281.81 | n/a | Agree |
| **Step 3: Expected Q6 BSRN Continuous-Duty Cavity Dispatches (dispatches)** | | | | |
| **Atacama Crest (2.55 h, headline)** | **56.74** | **56.74** | **55.03 to 58.45** | **Exact match** |
| Copiapo Mesa (0.72 h) | 5.55 | 5.55 | 5.32 to 5.72 | Exact match |
| Elqui Ridge (2.48 h) | 45.03 | 45.03 | 43.68 to 47.02 | Exact match |
| Huasco Bench (2.40 h) | 28.21 | 28.21 | 26.69 to 29.07 | Exact match |
| Pampa Salar (2.50 h) | 46.49 | 46.49 | 45.09 to 47.89 | Exact match |
| **Taltal Bluff (0.68 h, headline)** | **8.02** | **8.02** | **7.63 to 8.26** | **Exact match** |
| Network cavity totals: Q6 / Q7 / Q12 | 190.04 / 259.20 / 502.83 | 190.04 / 259.21 / 502.88 | n/a | Agree (<=0.01%) |

### A.3 Verification of Secondary Diagnostics, Hurried Routes, Valid Routes, and Counterfactuals

Every secondary claim in the Step-by-Step and Alternatives box was independently recomputed in code:

- **Step 1 diagnostics & shortcuts:**
  - Archive counts: 65,700 spectral rows (10,950 daylight slots 14:00 to 19:00 UTC across 1,825 non-leap days; 4,320 `mW_cm2` rows through 2022-04-30), 422 NDJSON alert rows forming 334 episodes (246 single-alert, 88 multi-alert; 13 exact earliest-alert timestamp ties). Exact match.
  - De-synopted Huasco Bench to Taltal Bluff `+3h` cross-correlation: `+0.4432` vs reverse `-3h` `+0.2958` (asymmetry `+0.1474`). Exact match.
  - Quiet-hour `1.4826 * MAD` scales: `[0.90, 0.93, 0.85, 0.78, 3.40, 3.34]` W/m^2. Exact match.
  - Hurried Peak Alert: Huasco Bench `69.93`, Taltal Bluff `387.61` (`H_up = 284.82`, `H_down = 732.83`). Exact match.
  - Hurried Earliest Alert (tie-break by peak): Huasco Bench `69.93`, Taltal Bluff `384.12`. Exact match.
  - Valid Route V1a (LOO-median, MAD, abs): Huasco Bench `303.24`, Taltal Bluff `76.44` (`H_up = 854.38`, `H_down = 185.11`). Exact match.
  - Valid Route V1b (LOO-median, MAD, polarity-signed): Huasco Bench `306.81`, Taltal Bluff `76.44`, Pampa Salar `105.24`. Exact match.
  - Valid Route V2 (Trimmed-mean, IQR, `|Z| >= 3.2`): Huasco Bench `299.46`, Taltal Bluff `76.44` (`H_up = 854.31`, `H_down = 185.11`). Exact match.
- **Step 2 diagnostics & shortcuts:**
  - Archive counts: `legacy_dome_checks` 5,991 rows + `v2_dome_checks` 6,009 rows = 12,000 rows; 1-to-1 join with `station_battery_reserve.tsv` under fixed UTC-04:00 (`+4h`) matches 12,000/12,000 (vs 5,114/12,000 under America/Santiago DST and 0/12,000 unshifted). Exact match.
  - First-stage excluded-instrument F: cubic 3-df `F = 2,566.00` (author `2,566.0`), linear 1-df `F = 7,630.12` (author `7,630.1`). Exact match.
  - OLS residual skewness `-0.0511`, excess kurtosis `0.8605`. Exact match.
  - Conditional 0.90 QR (hurried): slope `+0.4009`, Atacama Crest `45.11` (author `45.10`), Copiapo Mesa `20.54`, quantile exclusion `|t_Z| = 35.03`. Match.
  - Textbook 2SLS (cubic Z): mean slope `+0.1519`, `q90(u) = 23.7232`, Atacama Crest `36.52`, Copiapo Mesa `26.99`, `|t_Z| = 25.33` (author `25.34`). Match.
  - Linear control-function QR: Atacama Crest `16.96` (author `16.98`), Copiapo Mesa `25.43` (author `25.45`), `|t_Z| = 13.27` (empirical coverage collapses to `0.697`). Match.
  - Primary IVQR (smooth check loss, linear Z): slope `-0.1882`, quantile exclusion `|t_Z| = 0.0474`. Exact match.
  - Valid Route V3 (cubic FS `D_hat` IVQR): Atacama Crest `28.89`, Copiapo Mesa `39.08`. Exact match.
  - Valid Route V4a (smoothed-indicator IVQR GMM on `[obs, X_amb, Z, Z^2]`): `norm.cdf` (`h = 0.5`) gives `28.78`, `39.05` (logistic `h = 0.5`: `28.82`, `38.57`; author `28.76`, `39.08`), all strictly inside bands.
  - Valid Route V4b (nonparametric Z-quintile IVQR): `29.01`, `38.47` (author `29.08`, `38.33`), strictly inside bands.
- **Step 3 diagnostics & shortcuts:**
  - Archive counts: 43,800 cavity blocks (7,300 per site; 2,880 early-2022 `mV` rows converted via latest pre-2022 certificate sensitivities `14.680, 12.840, 15.240, 13.910, 14.360, 13.180` uV per W/m^2 divided by 1,000). Exact match.
  - Panel OLS (hurried): `b_L = -0.6336`, `R^2 = 0.5510`, `ac1 = 0.3398` (author `0.3377`), `||m||_2 = 0.5760`, Q6 Atacama Crest `1.36`, Taltal Bluff `49.87`, network Q6 `93.55`. Match.
  - Poly-3+M collider control: Stage-1 `R^2 = 0.8164`, `ac1 = -0.0041`, Q6 Atacama Crest `0.00`, Taltal Bluff `18.18`. Exact match.
  - Lagged-level 2SLS: `2-df [L_{t-1}, M_{t-1}] first-stage F = 12,981.3` and `3-df [L_{t-1}, K_t*L_{t-1}, M_{t-1}] F = 8,774.3` (both EXACT to the tenth!), Q6 Atacama Crest `0.35`, Taltal Bluff `136.40`. Exact match.
  - Linear quasi-differenced dynamic-panel GMM (pooled `rho`): Q6 Atacama Crest `22.89` (author `23.67`), Taltal Bluff `20.41` (author `20.28`), combined Wrong Route 2 selects `2029-Q4` (derived `J = 2,192.74`, author `2,203.57`). Match.
  - Two-stage additive ACF (`gamma_wL = 0`): Q6 Atacama Crest `26.94`, Taltal Bluff `20.51`, `||m||_2 = 0.2644` (author `0.2645`), `corr(w^2, L) = 0.3871`. Exact match.
  - Primary non-separable two-stage ACF: `beta_K = 0.2302`, `beta_L = 1.5523`, `beta_KL = 0.2386`, `gamma_wL = 0.5327` (author `0.5328`), `||m||_2 = 0.0089`, `corr(w^2, L) = 0.0742` (author `0.0741`), Q6 `56.74, 5.55, 45.03, 28.21, 46.49, 8.02` (`190.04`). Exact match.
  - Valid Route V5a (Stage-1 flexible hinge spline + deterministic exact independent empirical residual convolution): Atacama Crest `57.27`, Copiapo Mesa `5.42`, Elqui Ridge `45.78`, Huasco Bench `27.46`, Pampa Salar `46.03`, Taltal Bluff `7.78` (author `58.25`, `7.79`) -> all 6 inside bands, selects `2029-Q1`.
  - Valid Route V5b (Stage-1 degree-4 Ridge polynomial + Gaussian tail): Atacama Crest `56.96`, Taltal Bluff `8.02` (exact match!), all 6 inside bands, selects `2029-Q1`.
  - Valid Route V6a (2-step optimal GMM + lag-2 instruments + deterministic exact independent empirical residual convolution): Atacama Crest `56.53`, Copiapo Mesa `5.39`, Elqui Ridge `44.82`, Huasco Bench `26.83`, Pampa Salar `45.74`, Taltal Bluff `7.71` (author `56.75`, `7.72`) -> all 6 inside bands, selects `2029-Q1`.
  - Valid Route V6b (Primary Poly-3 + deterministic exact independent empirical residual convolution): Atacama Crest `57.06` (author `57.07`), Copiapo Mesa `5.41`, Elqui Ridge `45.43`, Huasco Bench `27.42`, Pampa Salar `46.29`, Taltal Bluff `7.73` (exact match!) -> all 6 inside bands, selects `2029-Q1`.
- **Combine counterfactuals & sensitivity checks:**
  - Swap ONLY Step 1 to Peak Alert -> `2029-Q2` (`J = 2,361.23`). Exact match.
  - Swap ONLY Step 2 to CQR -> `2029-Q2` (`J = 3,146.20`). Exact match.
  - Swap ONLY Step 3 to Panel OLS -> `2029-Q3` (`J = 2,346.02`). Exact match.
  - Wrong Route 1 (Peak Alert + CQR + Panel OLS) -> `2030-Q2` (`J = 2,229.20`, author `2,229.29`). Match.
  - Perturbing any single fitted subsystem cost component (`H`, `sum w Q90^2`, or `N_cav`) by `+/-20%`, or `Q90_s` by `+/-15%`, leaves `2029-Q1` uniquely optimal in all 8 cases. Exact match.
- **Internal consistency:** Every headline figure matches identically across Final Recommendation, Supplementary Questions, and Step-by-Step. Totals reconcile exactly. Zero missing asks.

---

## Part B: Determinism Audit

### B.1 Verification of the Two Updates Since Pass 3

#### (a) Revised Natural-Prose SCADA Log Entries (`scada_logger_audit_2022_2026.log`)

1. **`2021-12-28 POWER` (Step 2 operational pin):**
   - Verbatim excerpt: *"battery banks are housed in ground-level inverter shelters separate from the rooftop radiometer platforms and feed only the DC power bus; the controller throttles pyranometer dome-heater power from available battery reserve, and field technicians also raise heater power by hand on mornings with dew or frost on the quartz dome."*
   - **Pinning check:** Cleanly establishes (i) physical separation / DC-bus-only path of battery reserve (exclusion), (ii) MPPT dome-heater throttling from battery reserve (relevance, `1-df F = 7,630.1`), and (iii) manual technician heater override on dew/frost mornings (endogenous positive simultaneity explaining CQR upward bias `+0.4009`).
   - **Method-leak check:** Zero statistical/econometric terms (no "instrument", "IV", "IVQR", "exclusion", "endogenous", "quantile", "confounder"). Pure field-power engineering prose.
2. **`2021-12-29 COMMISSIONING` (Step 3 operational pin):**
   - Verbatim excerpt: *"Commissioned identical PMO6 Suprasil-300 active cavity control firmware for daytime sunlit observing blocks (12, 15, 18, and 21 UTC) across all six observatories: station controllers trim aperture-open shutter duration automatically when optical-window dust or frost builds up while otherwise following clear-sky campaign demand, and the closed-loop electrical-substitution bridge steps up guard-heater milliwatts directly with current window fouling across operating shutter durations and window ages."*
   - **Pinning check:** Cleanly establishes (i) identical PMO6 Suprasil-300 hardware/firmware across all six sites (supporting pooled physical parameters, also confirmed by joint Stage-1+2 block-bootstrap homogeneity Wald test `chi2(20) = 22.38, p = 0.3202`), (ii) automated shutter curtailment under fouling (explaining negative OLS bias `-0.6336`), and (iii) direct contemporaneous closed-loop guard-heater response to current window fouling (identifying `M` as a direct fouling response/proxy rather than an exogenous control).
   - **Method-leak check:** Zero statistical/econometric terms (no "ACF", "proxy", "invertible", "collider", "monotonic", "Markov"). Pure instrumentation-commissioning prose.
3. **`2023-06-09 AUDIT` (Step 3 dynamic & load-magnification pin):**
   - Verbatim excerpt: *"Annual PMO6 absolute cavity bench verification completed across all six observatories; existing thermopile sensitivities retained. Bench inspection confirmed optical-window dust and frost film carries over across consecutive sunlit blocks with fresh deposition governed by passing Andean weather and wind; under higher solar aperture heat load, window fouling magnifies cavity thermal error across all six Suprasil-300 units."*
   - **Pinning check:** Cleanly establishes (i) constant 2022-2026 thermopile sensitivities, (ii) cross-block fouling carryover with weather/wind-driven fresh deposition (ruling out lagged-level 2SLS while justifying predetermined lag orthogonality to innovations), and (iii) aperture heat-load magnification of fouling thermal error across all six Suprasil-300 units (ruling out additive-only `gamma_wL = 0` and linear QD-GMM, corroborated by `||m||_2 = 0.2644` vs `0.0089` and `corr(w^2, L) = 0.3871` vs `0.0742`).
   - **Method-leak check:** Zero statistical/econometric terms (no "AR(1)", "innovation", "orthogonal", "non-separable", "interaction term", "GMM"). Pure bench-audit prose.

#### (b) Resolution of All Three Pass 3 Must-Fix Items in `submission.md`

1. **Step 3 bands (`Taltal Bluff 7.63 to 8.26`, `Huasco Bench 26.69 to 29.07`) and exact deterministic convolution in V5/V6:** RESOLVED. Verified in code that all four valid deterministic exact independent empirical residual convolution variants land strictly inside every single site band: Primary Poly-3 + exact conv (`TB 7.73`, `HB 27.42`, `AC 57.06`), Stage-1 flexible hinge spline + exact conv (`TB 7.78`, `HB 27.46`, `AC 57.27`), Stage-1 Poly-4 Ridge + exact conv (`TB 7.72`, `HB 28.11`, `AC 57.55`), and 2-step optimal GMM + lag-2 + exact conv (`TB 7.71`, `HB 26.83`, `AC 56.53`). Alternatives Box V5 and V6 explicitly specify deterministic exact independent empirical residual convolution.
2. **Step 3 sub-step 3 full self-rebuilding formulas:** RESOLVED. Step 3 sub-step 3 explicitly states zero-mean station intercept `alpha_s = sum(raw / scale) / sum(1 / scale)`, the exact 7 instruments `(K_t, L_{t-1}, K_t*L_{t-1}, M_{t-1}, L_{t-1}*M_{t-1}, L_{t-1}^2, M_{t-1}^2)` formed from pooled-demeaned `(K_t, L_{t-1}, M_{t-1})`, station-demeaned, and standardized per column, and Gaussian tail `sd_tot_s = sqrt((max(1 + gamma_wL*(L_plan_s - 1.50), 0.10) * sig_w_s)^2 + sig_eps_s^2)`. Rebuilding strictly from the Step-by-Step prose reproduces all 6 Q6 site values (`56.74, 5.55, 45.03, 28.21, 46.49, 8.02`) to `0.00` discrepancy.
3. **Step 3 sub-step 2 dual lagged-level 2SLS F-statistics:** RESOLVED. Step 3 sub-step 2 states `(2-df [L_{t-1}, M_{t-1}] first-stage F = 12,981.3; 3-df F = 8,774.3)`. Independent recomputation reproduces both values identically (`12,981.3` and `8,774.3`).

### B.2 Complete Fork Battery (24 Forks Run in Code)

| # | Step / Axis | Alternative / Fork | Source | Key Figure(s) Computed | Any Band Exited? | Call & J(q*) | Pin (Quoted / Data Check) or NO PIN FOUND |
|---|---|---|---|---|---|---|---|
| 1 | Step 1 | V1a: LOO-median de-synopting, quiet MAD | Box valid | HB 303.24, TB 76.44 (H_up 854.38) | No (all 6 in) | 2029-Q1 (2,587.32) | Valid route inside all bands |
| 2 | Step 1 | V1b: LOO-median, polarity-signed | Box valid | HB 306.81, TB 76.44, PS 105.24 | No (all 6 in) | 2029-Q1 (2,588.46) | Valid route inside all bands |
| 3 | Step 1 | V2: Trimmed-mean de-synopting, IQR, `\|Z\|>=3.2` | Box valid | HB 299.46, TB 76.44 (H_up 854.31) | No (all 6 in) | 2029-Q1 (2,587.29) | Valid route inside all bands |
| 4 | Step 1 | Threshold/window/all-hours sensitivity (`\|Z\|>=3.0`, `4.0`, `c=3`, `[-6,+6)`, no quiet mask) | Choice point | HB 303.24 to 312.06, TB 76.44 | No (all 6 in) | 2029-Q1 (2,587.3 to 2,588.7) | Invariant across robust tuning choices |
| 5 | Step 1 | Single-hour onset (`c=1`) at `\|Z\|>=3.5` | Choice point | HB 350.70, TB 49.08 (H_up 909.78) | Yes (HB, TB) | 2029-Q1 (2,605.17) | Pinned by data: quiet-hour false alarm rate at `c=1` is `0.00951` (`1.084` expected false hits per 19x6 window) vs `0.000000` at `c=2` |
| 6 | Step 1 | Wide search window `[-12, +12)` | Choice point | HB 306.18, TB 90.40 (H_up 835.21) | Yes (TB) | 2029-Q1 (2,581.18) | Pinned by data: inter-episode gaps go down to 20 slots (16 gaps <=24); `-12` reaches back into prior episode tail; true earliest onsets lie in `[-9, 0]` |
| 7 | Step 1 | Peak-alert / Earliest-alert NDJSON attribution | Box wrong | Peak: HB 69.93, TB 387.61; Earliest: 69.93, 384.12 | Yes (all 6) | 2029-Q2 alone; 2030-Q2 combined | Pinned by PDF Sec 3.1 ("where the primary optical-bench fault physically originated") + de-synopted HB->TB `+3h` corr `+0.4432` vs `-3h` `+0.2958` (`+0.1474`) + 68% of single-alert downstream episodes show `\|Z\|>=5` upstream lead prior to alert |
| 8 | Step 1 | Restrict onset search to alerted stations only | Choice point | HB 167.16, TB 264.81 (H_up 526.01) | Yes (all 6) | 2029-Q2 (2,474.78) | Pinned by PDF Sec 3.1 + data: in 100/147 (68%) single-alert downstream episodes, upstream optical bench launches 2-5h earlier at `\|Z\|>=5` while remaining below the 15.0 W/m^2 alert threshold (e.g., EP0004, EP0007, EP0011) |
| 9 | Step 2 | V3: IVQR using cubic first-stage `D_hat` (smooth & exact QR) | Box valid | AC 28.89 (28.87), CM 39.08 (39.00) | No (all 6 in) | 2029-Q1 (2,587.4 / 2,586.8) | Valid route inside all bands |
| 10 | Step 2 | V4a: Smoothed-indicator IVQR GMM (`[obs, X_amb, Z, Z^2]`) | Box valid | AC 28.78 to 28.82, CM 38.57 to 39.05 | No (all 6 in) | 2029-Q1 (2,580.79) | Valid route inside all bands |
| 11 | Step 2 | V4b: Nonparametric Z-quintile IVQR | Box valid | AC 29.01, CM 38.47 | No (all 6 in) | 2029-Q1 (2,589.17) | Valid route inside all bands |
| 12 | Step 2 | Separate per-station IVQR slopes `b_s` (unpooled) | Strongest rival | AC 29.01, CM 38.63, ER 28.70, HB 29.76, PS 29.86, TB 39.78 | No (all 6 in) | 2029-Q1 (2,584.17) | All 6 sites stay inside bands and call stays 2029-Q1 |
| 13 | Step 2 | Quadratic-D IVQR GMM (`b1*D + b2*D^2`) | Choice point | AC 28.32, CM 33.65, TB 34.25 | Yes (CM, TB) | 2029-Q1 (2,548.98) | Pinned by data: linear IVQR passes `[Z, Z^2, Z^3]` quantile exclusion (`p = 0.73, 0.22, 0.73`), whereas quadratic-D has weak incremental first-stage `R^2` (`0.062 -> 0.113`) inducing overfitting at low-D endpoints |
| 14 | Step 2 | Location-Scale 2SLS (`mean IV + \|u\| IV` or `u^2 IV`) | Strongest rival | `\|u\|`: AC 27.42, CM 41.43; `u^2`: 23.15, 42.12 | Yes | 2029-Q1 (2,574.95) | Pinned by data: decisively fails quantile exclusion `1{Y<=Q90_hat} ~ Z` (`\|t_Z\| = 5.83` for `\|u\|`, `11.96` for `u^2`, vs `0.0474` under IVQR) |
| 15 | Step 2 | Conditional 0.90 QR / Textbook 2SLS / Linear CF-QR | Box wrong | CQR: 45.11, 20.54; 2SLS: 36.52, 26.99; CF-QR: 16.96, 25.43 | Yes (all 6) | CQR: 2029-Q2; CF-QR: 2028-Q4; 2SLS+WR2: 2029-Q4 | Pinned by SCADA `2021-12-28 POWER` + quantile exclusion rejection (`\|t_Z\| = 35.03` CQR, `25.33` 2SLS, `13.27` CF-QR vs `0.0474` IVQR) |
| 16 | Step 2 | DST join (`America/Santiago`) instead of fixed UTC-04:00 | Data anomaly | Matches only 5,114/12,000 rows | Yes (drops 57%) | Invalid join | Pinned by SCADA `2024-07-02 FIRMWARE` ("fixed Chilean Standard Time (UTC-04:00, no daylight saving shift)") + 12,000/12,000 exact 1-to-1 match |
| 17 | Step 3 | V5a: Stage-1 flexible hinge spline + exact indep conv | Box valid | AC 57.27, HB 27.46, TB 7.78 | No (all 6 in) | 2029-Q1 (2,574.54) | Valid route inside all bands |
| 18 | Step 3 | V5b: Stage-1 Poly-4 Ridge + Gaussian (and + exact conv) | Box valid | Gauss: AC 56.96, HB 28.42, TB 8.02; Conv: 57.55, 28.11, 7.72 | No (all 6 in) | 2029-Q1 (2,589.64 / 2,577.37) | Valid route inside all bands |
| 19 | Step 3 | V6a & V6b: 2-step GMM (+lag-2) + exact conv; Primary Poly-3 + exact conv | Box valid | V6a: AC 56.53, HB 26.83, TB 7.71; V6b: 57.06, 27.42, 7.73 | No (all 6 in) | 2029-Q1 (2,564.52 / 2,572.57) | Valid routes inside all bands |
| 20 | Step 3 | Calibration/boundary/distributional variants (`zero_offset_uv`, drop 2024-02-29 lag, same-day 3h lags, nonlinear cubic Markov, pooled `rho`, AR(1)-implied `sig_w`, Student-t tail, `L0 = 0.0`) | Choice point | AC 56.04 to 57.17, HB 27.77 to 28.54, TB 7.99 to 8.04 | No (all 6 in across all 8 variants!) | 2029-Q1 (2,583.62 to 2,592.68) | Complete invariance across all 8 variants; zero band exits |
| 21 | Step 3 | Separate per-station non-separable ACF (unpooled 24 params) | Strongest rival | AC 51.34, ER 36.22, TB 7.88 | Yes (AC, ER, PS) | 2029-Q1 (2,550.94) | Pinned by SCADA `2021-12-29`/`2023-06-09` ("identical PMO6 Suprasil-300 active cavity control firmware... across all six observatories") + `cavity_calibration_certs.json` + joint Stage-1+2 block-bootstrap Wald homogeneity test (`chi2(20) = 22.38, p = 0.3202`; single-station Q6 bootstrap SE = 3.8 to 5.5); still calls 2029-Q1 |
| 22 | Step 3 | Panel OLS / Poly-3+M / Lagged-level 2SLS / Linear QD-GMM / Additive ACF (`gamma_wL = 0`) | Box wrong | OLS: 1.36, 49.87; Poly3+M: 0.00, 18.18; 2SLS: 0.35, 136.40; QD-GMM: 22.89, 20.41; Add-ACF: 26.94, 20.51 | Yes (all 6) | OLS alone: 2029-Q3; WR1: 2030-Q2; WR2: 2029-Q4 | Pinned by SCADA `2021-12-29` & `2023-06-09` + Markov orthogonality (`\|\|m\|\|_2 = 0.5760` OLS, `0.2644` Add-ACF vs `0.0089` golden) and fouling-load variance correlation (`corr(w^2, L) = 0.3871` vs `0.0742`) |
| 23 | Step 3 | Stationary AR(1) Monte Carlo simulation rival across 3 seeds (`42`, `123`, `999`) | Reproducibility | Seed 42: AC 56.50, TB 7.54; Seed 123: 56.24, 7.85; Seed 999: 57.04, 8.09 | Seed 42 TB slightly low (-0.09) due to MC noise | 2029-Q1 at ALL 3 seeds (2,582.55; 2,590.28; 2,590.38) | Primary golden and V5/V6 are 100% deterministic (no MC); stochastic rival confirms seed-invariance of call |
| 24 | Scope | Ancillary files (`observatory_barometric_precip_2022_2026.csv`, `domes_uv_transmittance_coupons.tsv`) | Population/scope | `corr(eta_t, pressure_dm) = -0.0025`, `corr(eta_t, precip_dm) = +0.0003`; dome `\|corr\| <= 0.006` | No | 2029-Q1 | Pinned by PDF Sec 1.2 (three in-scope radiometric subsystems) + near-zero empirical correlations |

**Unpinned Forks Count:** `0`. Every fork that moves any graded figure outside its band or changes the call has an explicit shipped-file pin and/or an independent data check that rules it out.

### B.3 Step Independence Verification

- **Step 1 (Spectral Fault Origination):** uses only `spectral_irradiance_residuals_2022_2026.csv`, `spectral_alerts_2022_2026.ndjson`, and `Spectral_Duty` / `Station_Weights` -> outputs `(H_up, H_down)`.
- **Step 2 (Broadband Pyranometer Q90 Drift):** uses only `pyranometer_dome_calibration.db`, `station_battery_reserve.tsv`, `scada_logger_audit_2022_2026.log`, and `Heater_Upgrade_Plan` / `Station_Weights` -> outputs `Q90_s(d_s)`.
- **Step 3 (BSRN Continuous-Duty Cavity Dispatches):** uses only `cavity_thermal_balance_2022_2026.csv`, `cavity_calibration_certs.json`, `scada_logger_audit_2022_2026.log`, and `Cavity_Exposure_Schedule` -> outputs `N_cav_s(k)`.
- **Independence test:** Zero shared input time-series/databases and zero shared intermediate results across any pair of steps. Getting any one step wrong never breaks the other two, and every single step is individually required to anchor `2029-Q1` (swapping only Step 1 -> `2029-Q2`, only Step 2 -> `2029-Q2`, only Step 3 -> `2029-Q3`). Three genuinely independent analytical steps feed one main recommendation.

### B.4 Margin, Prompt-Instruction Replay, Population as Named, Reproducibility, Data Anomalies, Giveaways, and Rule 8

1. **Margin:** Golden `J(2029-Q1) = CLP 2,587.38 M/yr` beats `2028-Q4` (`2,648.34`) by `+60.96 M/yr` and `2029-Q2` (`2,629.71`) by `+42.33 M/yr`. Across all defensible valid routes and invariant forks, `J(2028-Q4) - J(2029-Q1)` spans `+55.48` to `+63.50 M/yr` (spread `8.02`, gap `> 6.9x` spread) and `J(2029-Q2) - J(2029-Q1)` spans `+39.43` to `+47.65 M/yr` (spread `8.22`, gap `> 4.8x` spread). Margin is wide, robust, and not thin.
2. **Prompt-instruction replay & population as named:**
   - *"When between 2027-Q4 and 2030-Q2 should the Andean University Radiometry Consortium (AURC) run its next network-wide recalibration to minimize annualized QA cost across its six Chilean sites?"* -> Author evaluates all 11 quarters `2027-Q4` (`q=2`) to `2030-Q2` (`q=12`) across all six Chilean observatories over the complete 5-year 2022-2026 baseline and selects `2029-Q1` (`q=7`) minimizing `J(q)`. Exact literal compliance.
   - *"AURC's budget system loads the quarterly cost curve as a CSV, and we also need a short slide deck on the timing trade-offs. Put the site-level subsystem figures behind that schedule in an Excel workbook before field crews get booked."* -> Author specifies `aurc_recalibration_schedule.csv`, `aurc_recalibration_brief.pptx`, and `aurc_recalibration_trajectory.xlsx`, with all deciding figures and all 18 site-level subsystem outputs present in the written answer. Exact literal compliance.
3. **Reproducibility / Seeds:** Zero stochastic steps exist in the primary golden solution or in any of the six valid routes V1 to V6 (including V5/V6, which use deterministic exact independent empirical residual convolution). An independent stochastic AR(1) stationary Monte Carlo rival run at seeds `42`, `123`, and `999` selects `2029-Q1` at all three seeds.
4. **Data anomalies & constants:** Every unit conversion (`*10` for `mW_cm2`, `*1,000` for `kW`, `uv_per_wm2 / 1,000` from latest pre-2022 certificate revision), timestamp offset (`+4h` fixed UTC-04:00), outage gap (`2024-02-29` scheduled 24-hour outage), and cost/governance constant (`K_mob = 1,820.0`, `c_bb = 1.32`, `c_spec = 2.02`, `c_disp = 1.16`, `+-12.2 W/m^2`, `365` blocks/quarter, `X_amb = 0`, `tau = 0.90`, `w_s`, `m_up(k)`, `m_down(k)`, `fy27_duty_ratio`, `planned_duty_w`, `planned_shutter_hr`, `K_s(k)`) is explicitly grounded in the shipped PDF, XLSX, JSON, or LOG files. The Step 3 numerical safeguard floor (`0.15`/`0.10`) binds on `0.0%` of observations (`min observed scale = 0.3873`, `min planned scale = 0.5631`).
5. **Giveaways & method leaks:** Automated full-text scan across `AURC_Recalibration_Governance_FY27.pdf`, `scada_logger_audit_2022_2026.log`, `cavity_calibration_certs.json`, and `radiometry_ops_schedule_FY27.xlsx` found ZERO golden figures, ZERO recommendation giveaways (`2029-Q1` appears only once neutrally as row 7 of the 12-row `Cycle_Miss_Curves` calendar table), and ZERO statistical method-leak terms.
6. **Zero template closeout (Rule 8):** Scan of all answer blocks in `submission.md` found 0 occurrences of `F1`/`F2`/`F3`, `closed-archive`, `drop-one`, `lattice`, `Cartesian`, `method grid`, `0/N flips`, or em dashes.

---

## Gates A to E Summary

- **Gate A (Solution correct given shipped files):** PASS. Main recommendation, 11-quarter `J(q)` curve, all 18 site-level subsystem point estimates, and all secondary diagnostics/shortcuts/valid routes reproduce from the shipped input files with internal consistency across all blocks.
- **Gate B (Every decisive fact and value present in shipped files):** PASS. Every conversion rule, governance rate, operational physics fact, and distinctive Final Recommendation vocabulary term is grounded in the shipped files; zero external dependencies or missing data.
- **Gate C (Uniquely forced, no defensible alternative flips call or exits bands):** PASS. All 24 tested forks either stay inside every band and select `2029-Q1` or are cleanly ruled out by explicit shipped-file pins and computed data diagnostics; margin exceeds 4.8x cross-variant spread.
- **Gate D (Analytical difficulty, not semantic ambiguity):** PASS. No planted requester-voice objective conflict; all three subsystems represent genuine analytical challenges (de-synopted onset propagation attribution, quantile-level IV under dispersion compression, and non-separable Markovian servo inversion) rather than semantic ambiguity.
- **Gate E (Prompt unambiguous on decision, open on method):** PASS. Prompt cleanly pins the horizon (`2027-Q4` to `2030-Q2`), objective (minimize annualized QA cost across the six Chilean sites), and three deliverables by type while leaving all statistical methods completely open.

---

## Final Decision

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Must-Fix:** None. Ready for platform submission / runs.
