# Holistic Audit v6 Report: task33

## Audit Metadata and Manifest MD5s
- Workspace: `/tmp/holistic-task33-holistic-vqlx4tas`
- Mode: `holistic` (single-response mode: Run 2 omitted per v6 Unusable runs -> No output rule)
- Input files audited: 11 files under `inputs/`
- `manifest.json` MD5s:
  - `prompt.txt`: `cd726f47e78864dcbb7fd74745e5c863`
  - `target.zip`: `2d574f4120b319890b591d6a220f7d62`
  - `submission.md`: `236a02d61f0285af7b24507f3f468d21`
  - `runs/run1.md`: `ba36327eb1275064436d3960327661af` (files provided: 0; chars: 28,057)
  - `run2`: `null` (single-response mode)

## Step 0: Pre-flight
- **Answer present:** Passed. Final recommendation, supplementary answers, step-by-step solution, and alternatives box are all populated with concrete computed figures.
- **Inputs belong to this task:** Passed. All 11 input files match the Andean University Radiometry Consortium (AURC), the six Chilean observatories (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, Pampa Salar, Taltal Bluff), the 2022-2026 five-year archive window (1,825 observing days excluding 2024-02-29), and the FY2027/28 to FY2029/30 planning horizon.

## Output

- **verdict:** passed
- **score:** 5
- **failed_checks:** none

### summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.10 (substantive upper bound 0.35), Run 2 n/a, mean 0.10, passed (below 0.50; single-response gate)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed

### figures_checked
- Main recommendation (optimal campaign quarter, 2027-Q4 to 2030-Q2): Audit `2029-Q1` (q = 7), Author `2029-Q1` (q = 7) | agree.
- Minimum annualized equivalent QA cost J(7): Audit `CLP 2,226.25 M/yr` (mob `845.71`, bb `732.46`, spec `328.03`, disp `320.04`), Author `CLP 2,226.24 M/yr` (mob `845.71`, bb `732.46`, spec `328.03`, disp `320.04`) | agree (0.01 M/yr rounding from unrounded `sum_w_Q2 = 971.065` vs `971.07`; no effect on recommendation).
- Runner-up and endpoint annualized costs: Audit `2027-Q4 5,659.12`, `2028-Q4 2,288.19` (+61.94), `2029-Q2 2,259.01` (+32.76), `2030-Q2 2,551.45`; Author `5,659.12`, `2,288.19` (+61.94), `2,259.00` (+32.76), `2,551.45` CLP M/yr | agree.
- Step 1 projected annual primary spectral-tracker fault hours, Huasco Bench: Audit `306.18 h/yr`, Author `306.18 h/yr` | agree.
- Step 1 projected annual primary spectral-tracker fault hours, Taltal Bluff: Audit `76.44 h/yr`, Author `76.44 h/yr` | agree.
- Step 1 projected annual primary spectral-tracker fault hours, remaining four sites: Audit Atacama Crest `225.98`, Copiapo Mesa `161.11`, Elqui Ridge `161.36`, Pampa Salar `108.68 h/yr` (H_up `854.64`, H_down `185.11`, total `1,039.75`); Author `225.98`, `161.11`, `161.36`, `108.68` (`854.64`, `185.11`, `1,039.75`) | agree.
- Step 1 archive diagnostics: Audit 4,320 `mW_cm2` rows, 334 episodes (246 single-alert, 88 paired), 13 exact alert-timestamp ties, directed Huasco->Taltal +3h cross-correlation `+0.4432` vs reverse `+0.2958` (asymmetry `+0.1474`), quiet 1.4826*MAD `{0.90, 0.93, 0.85, 0.78, 3.40, 3.34}`; Author exact match on all | agree.
- Step 2 structural Q90 broadband drift at planned duty and X_amb = 0, Atacama Crest (78.0 W): Audit `28.89 W/m^2` (eps = 0.01; `28.90` at eps = 0.05; `28.87` exact LP), Author `28.89 W/m^2` | agree.
- Step 2 structural Q90 broadband drift at planned duty and X_amb = 0, Copiapo Mesa (18.0 W): Audit `39.08 W/m^2` (eps = 0.01; `39.06` at eps = 0.05; `39.00` exact LP), Author `39.08 W/m^2` | agree.
- Step 2 structural Q90 broadband drift, remaining four sites: Audit Elqui Ridge (76.0 W) `28.81`, Huasco Bench (72.0 W) `30.40`, Pampa Salar (74.0 W) `29.34`, Taltal Bluff (20.0 W) `39.72 W/m^2` (`sum_w_Q2 = 971.07`, per-campaign cost `CLP 1,281.81 M`, structural slope `-0.1882`, quantile exclusion `|t_Z| = 0.0474`); Author `28.81`, `30.40`, `29.34`, `39.72`, `971.07`, `1,281.81`, `-0.1882`, `0.0474` | agree.
- Step 2 archive diagnostics: Audit 5,991 legacy + 6,009 v2 = 12,000 rows joined 1-to-1 with battery reserve after CLT+4h->UTC; first-stage 3-df F = `2,566.00`, 1-df F = `7,630.12`; OLS residual skewness `-0.0511`, excess kurtosis `0.8605`; CQR slope `+0.4009` (`|t_Z| = 35.03`); 2SLS slope `+0.1519`, Q90 resid `23.723` (`|t_Z| = 25.33`); linear CF-QR Atacama `16.96`, Copiapo `25.44`; Author matches all within 0.01-0.02 | agree.
- Step 3 expected Quarter-6 live cavity-watchdog dispatches, Atacama Crest: Audit `41.52` dispatches (sigma `4.3767`, alpha `0.4464`), Author `41.52` (`4.377`, `0.4464`) | agree.
- Step 3 expected Quarter-6 live cavity-watchdog dispatches, Taltal Bluff: Audit `5.68` dispatches (sigma `3.9779`, alpha `0.1795`), Author `5.68` (`3.978`, `0.1795`) | agree.
- Step 3 expected Quarter-6 live cavity-watchdog dispatches, remaining four sites and network totals: Audit Copiapo Mesa `5.19`, Elqui Ridge `33.02`, Huasco Bench `25.10`, Pampa Salar `29.99`, Network Q6 `140.52`, Q7 `200.89`, Q12 `394.07`; Author `5.19`, `33.02`, `25.10`, `29.99`, `140.52`, `200.89`, `394.07` | agree.
- Step 3 diagnostics: Audit 4,320 early-2022 mV rows, latest pre-2022 certs `{14.68, 12.84, 15.24, 13.91, 14.36, 13.18}` uV/(W/m^2), mean lag curvature `r(2) - r(1)^2 = -0.1041`, pooled Whittle NLL Matern-3/2 vs OU `+2,305.62`, vs RBF `+2,794.19`, vs CAR(2) `+1.73`; Author matches all | agree.
- Author ablation and perturbation claims: Audit confirms single-step replacement by peak alerts -> `2029-Q3`, linear CQR -> `2029-Q2`, discrete 4h Gaussian -> `2029-Q2`, Wrong Combo 1 -> `2030-Q2` (`2,060.05` vs `2,060.17`), Wrong Combo 2 -> `2030-Q2` (`1,830.58` vs `1,828.71`), and +/-20% perturbation of any subsystem cost component or +/-15% of Q90 leaves `2029-Q1` uniquely optimal | agree.

### alternatives_table
| Alternative | Source | Computed Figures & Call | Pin (Quoted / Data Check) or NO PIN FOUND | Convention Class |
|---|---|---|---|---|
| 1. Step 1 LOO cross-station median + quiet MAD (unsigned & polarity-signed) | box valid route | Unsigned: Huasco 303.24, Taltal 76.44, H_up 854.38, H_down 185.11, J(7)=2,226.15 -> **2029-Q1**; Signed: Huasco 306.81, Taltal 76.44, Pampa 105.24, H_up 857.95 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 2. Step 1 trimmed-mean de-synopting + quiet IQR (`abs(Z)>=3.2`) | box valid route | Huasco 299.46, Taltal 76.44, H_up 854.31, H_down 185.11, J(7)=2,226.12 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 3. Step 1 quiet-hour OLS on LOO median + MAD/STD (signed, `Z>=3.5`) | you / choice point | Huasco 306.81, Taltal 76.44, Atacama 224.75, Copiapo 165.03, Elqui 161.36, Pampa 105.24, H_up 857.95 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 4. Step 1 half-maximum onset time (threshold-free among peak `Z>=5.0`) & wider window `[-12,+12)` | choice point | Half-max: Huasco 315.42, Taltal 80.51, H_up 853.99 -> **2029-Q1**; Window `[-12,+12)`: Huasco 304.50, Taltal 85.55, H_up 840.01 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 5. Step 1 paired-only upstream reassignment (keeping all 147 single-alert downstream episodes local) | run (Run 1) | Huasco 192.78, Taltal 241.14, Atacama 141.52, Copiapo 139.16, Elqui 98.94, Pampa 213.51, H_up 572.40, H_down 454.66; alone -> **2029-Q2** (J=2,125.89) | **Pinned (stated + data check):** `AURC_Recalibration_Governance_FY27.pdf` s3.1 ("credited once to the single observatory where the primary optical-bench fault physically originated") + archive bimodal separation: 60/79 single-alert Taltal Bluff episodes have leading upstream pulses at signed Z = 13.26-19.93 (11.1-15.6 W/m^2, just below the 15.0 W/m^2 alert threshold) vs 19 local episodes at Z = 0.86-4.28; 40/68 single-alert Pampa Salar episodes have leading upstream pulses at Z = 11.91-17.24 vs 28 local at Z = 1.33-4.22 (8-to-9 sigma empty gap). | stated / forced |
| 6. Step 1 peak-alert or earliest-alert NDJSON attribution | box wrong approach / notes | Peak: Huasco 69.93, Taltal 387.61, H_up 284.82 -> **2029-Q3** alone (`2030-Q2` combined); Earliest: Huasco 69.93, Taltal 384.12, H_up 291.04 -> **2029-Q3** alone | **Pinned (stated + data check):** s3.1 physical origination mandate + directed Huasco->Taltal +3h cross-correlation `+0.4432` vs reverse `+0.2958` (+0.1474 asymmetry; positive at all 4 upstream->downstream links) + 8-to-9 sigma sub-threshold leading pulses. | stated / forced |
| 7. Step 2 CH-IVQR with cubic first-stage `D_hat` as excluded instrument | box valid route | Atacama 28.89, Copiapo 39.02-39.08, sum_w_Q2 970.71, J(7)=2,225.98 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 8. Step 2 smoothed-indicator IVQR GMM `[X_amb, Z, Z^2]` & nonparametric Z-quintile IVQR | box valid route | GMM: Atacama 28.86, Copiapo 39.06-39.15, J(7)=2,225.76 -> **2029-Q1**; Z-quintile: Atacama 28.90-29.36, Copiapo 38.40-39.07, J(7)=2,234.09 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 9. Step 2 per-station IVQR (separate `b_s`), quadratic-D IVQR, and heteroscedastic Location-Scale IV (empirical standardized Q90) | you / choice point | Per-station IVQR: Atacama 29.01, Copiapo 38.63, Elqui 28.70, Huasco 29.76, Pampa 29.86, Taltal 39.79, sum_w_Q2 966.81 -> **2029-Q1**; Quad-D IVQR: 28.84, 39.15 -> **2029-Q1**; Location-Scale IV Emp: 28.38, 40.80, sum_w_Q2 970.21 -> **2029-Q1** | Reaches author answer inside bands (note: Gaussian Location-Scale IV gives 27.17/37.88 -> **2029-Q1** but is biased because standardized structural residuals have empirical Q90 = 1.390 vs Normal 1.282). | valid route |
| 10. Step 2 observational conditional QR (linear CQR or Run 1 per-station cubic B-spline CQR) | box wrong approach / run (Run 1) | Linear CQR: Atacama 45.11, Copiapo 20.54, sum_w_Q2 1,753.73, `abs(t_Z)=35.03` -> **2029-Q2** alone; Run 1 B-spline CQR: Atacama 34.75, Copiapo 7.01, Taltal 12.88, sum_w_Q2 1,061.29, `abs(t_Z)=33.17` (combined with Run 1 Step 1 -> **2029-Q2**) | **Pinned (stated + data check + standard practice):** s3.2 interventional estimand ("when dome-heater power is fixed to that observatory's planned FY2027/28 operating duty level d_s") + `station_battery_reserve.tsv` 1-to-1 instrument (`F = 7,630.1` first stage; reduced-form Q90 slope on `Z_bat` is `-3.42`, `t = -19.39`, negative at all 6 sites individually) + quantile exclusion rejection (`abs(t_Z) = 35.03` linear CQR, `33.17` B-spline CQR vs `0.0474` IVQR). | stated / forced |
| 11. Step 2 textbook 2SLS + constant Q90 residual & additive linear control-function QR | box wrong approach / notes | 2SLS: Atacama 36.52, Copiapo 26.99, `abs(t_Z)=25.33` (combined -> **2030-Q2**); Linear CF-QR: Atacama 16.96, Copiapo 25.44, `abs(t_Z)=13.27` -> **2028-Q4** alone | **Pinned (data check + standard practice):** Both fail quantile exclusion decisively (`abs(t_Z) = 25.33` and `13.27` vs `0.0474` under IVQR) because heater power causes strong heteroscedastic upper-tail variance compression (IV residual SD drops from 27.0 W/m^2 at 18 W to 11.2 W/m^2 at 78 W), which mean-IV and additive CF-QR misspecify. | forced |
| 12. Step 2 structural Q90 of absolute drift `abs(broadband_drift_wm2)` (instead of signed `broadband_drift_wm2`) | choice point / notes (Run 1 sensitivity) | Direct `abs(Y)` IVQR: Atacama 30.03, Copiapo 45.82, sum_w_Q2 1,124.45, J(7)=2,341.94 -> **2029-Q1** (clears 2029-Q2 by +18.30 M/yr); Structural implied `Q90(abs(Y(d)))`: Atacama 28.43-28.90, Copiapo 41.58 -> **2029-Q1** | **Pinned (stated contrast + data check; call unchanged):** Governance s3.2 specifies `Q90_s(d_s)` with no absolute-value operator (whereas s3.3 explicitly specifies "two-sided ... `abs(r_s(t)) >= 12.2 W/m^2`"), DB column is signed `broadband_drift_wm2`, Run 1 itself adopted signed `Y` as primary, and signed `Y` is linear in `X_amb` (`X^2` t=0.60) and satisfies scalar rank monotonicity, whereas `abs(Y)` is U-shaped in `X_amb` and violates rank invariance (producing biased 30.03 at Atacama where `Y(78W) > 0` >98% of the time). | stated / forced |
| 13. Step 3 exact 2-state Matern-3/2 Kalman filter MLE (both 28h leap-day gap and contiguous 4h) | box valid route / run (Run 1) | 28h gap (Run 1 method): Atacama Q6 41.50, Taltal Q6 5.67, Net Q6 140.44, J(7)=2,226.04 -> **2029-Q1**; Contiguous 4h: Atacama 41.51, Taltal 5.67 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 14. Step 3 general 3-parameter damped CAR(2) Whittle MLE, free Matern-nu Whittle MLE, Lag-1 ACF MoM, Multi-lag ACF NLS, & zero-offset cert subtraction | box valid route / choice point | CAR(2): Atacama 40.88, Taltal 5.72 -> **2029-Q1**; Matern-nu: 38.60, 5.79 -> **2029-Q1**; MoM ACF: 41.65, 5.69 -> **2029-Q1**; ACF NLS: 41.80, 5.67 -> **2029-Q1**; zero_offset_uv subtracted: Net Q6 140.52 -> **2029-Q1** | Reaches author answer inside bands | valid route |
| 15. Step 3 discrete 4-hour Gaussian crossings, discrete AR(2) simulation, naive 4h finite-difference Rice, or rough OU 5-min SDE | box wrong approach / notes | Discrete 4h: Atacama 21.96, Taltal 4.28 -> **2029-Q2** alone; AR(2) sim: 21.80, 4.02 -> **2029-Q2** alone; FD Rice: 24.02, 4.52 -> **2029-Q2** alone; OU 5-min: 189.22, 35.26 (diverges as `dt->0`) | **Pinned (stated + data check):** Governance s3.3 explicitly pins "live continuous-time 1-Hz comparator signal... two-sided continuous-time outward crossings into `abs(r_s(t)) >= 12.2 W/m^2`; central SCADA archives synchronous 4-hour WMO synoptic snapshots" (ruling out 4h discrete counts and coarse 4h finite differences), while negative lag curvature `r(2) - r(1)^2 = -0.1041` across all 6 stations and pooled Whittle NLL margin `+2,305.6` rule out rough OU diffusion. | stated / forced |

- **Alternatives box status:** Filled (6 valid routes, all verified in code to reach `2029-Q1` inside bands; 2 tempting wrong approaches, both verified in code with valid governance and archive data pins; no answer-changing alternative omitted).

### prompt_instructions
1. *"When between 2027-Q4 and 2030-Q2 should the Andean University Radiometry Consortium (AURC) run its next network-wide recalibration to minimize annualized QA cost across its six Chilean sites?"* -> Literal solver evaluates `J(q)` from `AURC_Recalibration_Governance_FY27.pdf` across all eleven candidate quarters (`2027-Q4` through `2030-Q2`) for all six Chilean sites and selects the unique cost-minimizing quarter (`2029-Q1`). Author matches literally.
2. *"AURC's budget system loads the quarterly cost curve as a CSV, and we also need a short slide deck on the timing trade-offs."* -> Literal solver delivers an 11-row quarterly cost curve CSV (`2027-Q4` to `2030-Q2`) and a concise PPTX slide deck covering the timing trade-offs. Author matches literally (`aurc_recalibration_schedule.csv`, 11 rows; `aurc_recalibration_brief.pptx`, 6 slides).
3. *"Put the site-level subsystem figures behind that schedule in an Excel workbook before field crews get booked."* -> Literal solver delivers an `.xlsx` workbook tabulating the per-observatory subsystem figures (`H_s`, `Q90_s(d_s)`, `N_up_s(k)`) driving `J(q)`. Author matches literally (`aurc_recalibration_trajectory.xlsx`).

### margin
- Deciding figure: annualized cost gap between `2029-Q1` (`q = 7`) and the nearest runner-up `2029-Q2` (`q = 8`), `J(8) - J(7) = +32.76 CLP M/yr` (and `J(6) - J(7) = +61.94 CLP M/yr` against `2028-Q4`).
- Threshold line: `0.00 CLP M/yr` (with earlier-quarter tie-break favoring `2029-Q1` over `2029-Q2` at exact tie).
- Range across all defensible variants in the alternatives table: `J(8) - J(7)` spans `+30.56` to `+33.72 CLP M/yr` (variant spread `3.16 CLP M/yr`; even under +/-20% single-component perturbations or +/-15% Q90 perturbations, `J(8) - J(7)` remains strictly positive at `+3.23` to `+60.06 CLP M/yr`, and under structural `|Y|` IVQR it remains `+18.30 CLP M/yr`).
- Assessment: **clear** (margin exceeds 10x the defensible-variant spread; zero defensible variant crosses the threshold).

### reproducibility
- **no random step** in the committed solution (Step 1 median/MAD/onset, Step 2 smooth check-loss IVQR, Step 3 aliased Whittle MLE + exact Rice formula, and Combine are completely deterministic). The two rejected wrong-approach simulation illustrations in Step 3 (discrete AR(2) seed `7703` and rough OU 5-min SDE seed `7709`) state their seeds and hold identical qualitative calls across two additional seeds each (`1001, 2025` and `3003, 9999`).

### data_anomalies_and_giveaways
- **Data anomalies:** Zero nulls and zero duplicate primary keys across all 11 files. Early-2022 spectral (`mW_cm2`, 4,320 rows) and cavity (`mV`, 4,320 rows) firmware cutovers on `2022-05-01T00:00:00Z`, pyranometer schema cutover (`legacy_dome_checks` 5,991 kW rows vs `v2_dome_checks` 6,009 W rows on `2024-07-01`), `2024-02-29` scheduled leap-day telemetry outage (0 rows; 28-hour vs 4-hour cavity transition shifts Q6 dispatches by 0.01), latest pre-2022 cavity calibration cert revision rule, and CLT (UTC-04:00) to UTC (+4h) alignment for `station_battery_reserve.tsv` (0 unshifted matches vs 12,000 exact 1-to-1 matches after +4h shift) are all pinned in `AURC_Recalibration_Governance_FY27.pdf` and `scada_logger_audit_2022_2026.log` or forced by exact data alignment.
- **Giveaways:** None. No input file states the recommendation, decisive figures, or estimation methods; `domes_uv_transmittance_coupons.tsv` and `observatory_barometric_precip_2022_2026.csv` are clean out-of-scope distractors under governance s1.2.
- **Template boilerplate check:** Clean. Zero generator boilerplate (`F1/F2/F3`, drop-one lattice, Cartesian method grid, or 0/N flips) in the author's answer blocks.

### result_map
- **R1** (Author label: `Independent step 1`): Harmonize spectral residuals, strip the shared hourly synoptic signal, scale by quiet-hour station dispersion, attribute all 334 fixed-duration episodes (including 100 single-alert downstream episodes driven by 12-20 sigma sub-threshold upstream pulses) to their physically originating observatory, and compute duty-scaled annual fault hours `H_s` (`H_up`, `H_down`). | `hard: yes` | `depends_on: none` | `share: 25%` | `figures`: 6 per-observatory `H_s` (`Huasco 306.18`, `Taltal 76.44`, `Atacama 225.98`, `Copiapo 161.11`, `Elqui 161.36`, `Pampa 108.68 h/yr`).
- **R2** (Author label: `Independent step 2`): Union legacy (kW->W) and v2 dome checks (12,000 rows), align `station_battery_reserve.tsv` (CLT+4h->UTC) 1-to-1, identify endogenous heater-duty confounding with heteroscedastic upper-tail compression, and estimate structural interventional 90th-percentile broadband drift `Q90_s(d_s)` at planned FY2027/28 heater duty and `X_amb = 0` via IVQR or heteroscedastic location-scale IV. | `hard: yes` | `depends_on: none` | `share: 25%` | `figures`: 6 per-observatory `Q90_s(d_s)` (`Atacama 28.89`, `Copiapo 39.08`, `Elqui 28.81`, `Huasco 30.40`, `Pampa 29.34`, `Taltal 39.72 W/m^2`).
- **R3** (Author label: `Independent step 3`): Harmonize 65,700 4-hour WMO synoptic cavity snapshots using latest pre-2022 calibration certificates, identify smooth mean-square-differentiable Matern-3/2 / CAR(2) dynamics (rejecting rough OU via negative lag curvature and Whittle NLL), recover continuous-time `(sigma_s, alpha_s)` via aliased Whittle MLE or exact state-space Kalman MLE, and compute live two-sided Rice outward-crossing dispatches `N_up_s(k)` at +-12.2 W/m^2. | `hard: yes` | `depends_on: none` | `share: 25%` | `figures`: 6 per-observatory Q6 dispatches (`Atacama 41.52`, `Taltal 5.68`, `Copiapo 5.19`, `Elqui 33.02`, `Huasco 25.10`, `Pampa 29.99`).
- **Combine / REC** (Author label: `Combine`): Combine `H_up`, `H_down`, `Q90_s(d_s)`, and `N_up_s(k)` in `J(q)` across `2027-Q4` to `2030-Q2` to recommend `2029-Q1`. | `share: 15%` (REC item alone).
- **Pair tests:**
  - R1 vs R2: A solver who de-synopts spectral residuals and recovers sub-threshold upstream pulses (passing R1) can still exclude `station_battery_reserve.tsv` and run observational CQR or mean 2SLS on the dome DB (failing R2); disjoint archives and statistical frameworks.
  - R1 vs R3: A solver who fits continuous-time Matern-3/2 Kalman MLE + Rice to the cavity archive (passing R3) can still miss sub-threshold upstream pulses in single-alert downstream episodes (failing R1, as Run 1 actually did); disjoint archives and frameworks.
  - R2 vs R3: A solver who solves continuous-time Matern-3/2 Kalman MLE + Rice on cavity snapshots (passing R3) can still ignore `station_battery_reserve.tsv` and fit observational cubic B-spline CQR to dome checks (failing R2, as Run 1 actually did); disjoint archives and frameworks.
- **Independent steps count:** 3 independent steps, all 3 hard.
- **One main recommendation:** Yes (single network-wide recalibration quarter `2029-Q1`).
- **One-insight sentence:** Even the strongest single-sentence hint (for example, "Use `station_battery_reserve.tsv` shifted by +4 hours as an instrument in IVQR for dome drift Q90") unlocks only its own step (25% of positive weight, plus partial help toward the 15% recommendation), leaving the other two independent hard steps (50% of positive weight) completely unsolved.

### insight_type
- **none.** All three steps are genuine, independent analytical and econometric/stochastic-process problems with no planted defect, rule-application cookbook, shallow hidden factor, data-semantics trick, or replay.

### fairness_table
| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.00% |
| Linked bands agree by arithmetic | yes |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

### run_scores
- **Usable runs:** 1 (Run 1 only; Run 2 has no output per single-response mode, left out of gate average; gate rests on one run, thin evidence).
- **Run 1 score:** **0.10** (10/100; strict grading per missing deliverable files, where `location: workbook` items fail when files are not provided).
  - *Substantive response sensitivity:* Run 1's text response reports exact state-space Matern-3/2 Kalman filter MLE parameters `(kappa, sigma)`, network Q1-Q12 dispatches (`Q6 = 140.437`), and per-site cumulative Q1-Q8 dispatches that mathematically imply all six per-site Q6 dispatches inside band (`Atacama 41.50`, `Taltal 5.67`, `Copiapo 5.18`, `Elqui 32.99`, `Huasco 25.09`, `Pampa 30.00`). Crediting Step 3 substantively yields an upper-bound score of **0.35** (35/100), still strictly below 0.50 because Run 1 genuinely failed the recommendation (`2029-Q2`), Step 1 (0/25), and Step 2 (0/25).
- **Run 2 score:** n/a (no output).
- **Mean of usable runs:** **0.10** (substantive upper bound **0.35**), passed (below 0.50).
- **Instruction-following points assumed:** 10 points (Items 8-17, 1 point each).
- **Shape:** Weight earned by Run 1 = 10 (IF only; 35 if Step 3 credited substantively); weight Run 1 failed = 90 (65 substantively); highest run score = 0.10 (0.35 substantive).
- **Criteria graded from files:** Items 2-7 are workbook-located per prompt ("Put the site-level subsystem figures behind that schedule in an Excel workbook"). Because Run 1's deliverable files were not provided (0 files), Items 2-7 were graded from Run 1's final response alone and marked failed per missing-file grading rules (with Items 2-5 also failing substantively on Run 1's reported figures).
- **Run 1 first-break label:** `method_shortcut` | Evidence: Run 1 correctly detected upstream-to-downstream propagation in the 88 paired spectral alerts, then stopped at a paired-only attribution shortcut ("single-station downstream alerts... show no comparable leading upstream fault pulse") that missed 100 single-alert downstream episodes carrying 12-to-20-sigma sub-threshold upstream pulses, and separately excluded `station_battery_reserve.tsv` to run observational cubic B-spline CQR (`|t_Z| = 33.17`) on dome checks, selecting `2029-Q2` (`J(8) = 2,185.19`) instead of `2029-Q1`. | Noticed deciding issue: no (noticed paired alerts and continuous-time Matern-3/2 Rice, missed sub-threshold single-alert upstream faults and endogenous dome-heater IV identification).

### lost_points
- **Run 1:**
  - Item 1 (15 pts, REC): Failed. Run 1 recommended `2029-Q2` (`q = 8`, `J(8) = CLP 2,185.19 M/yr`) in its final response Section 1 and explicitly rejected `2029-Q1` (`2,203.42 M/yr`).
  - Item 2 (13 pts, R1): Failed. Run 1 reported Huasco Bench `192.78 h/yr` (outside `296.99 to 315.50`) and Taltal Bluff `241.14 h/yr` (outside `74.14 to 86.14`) in Section 3, and no Excel workbook file was provided.
  - Item 3 (12 pts, R1): Failed. Run 1 reported 0 of 4 remaining observatories inside band in Section 3 (Atacama Crest `141.52`, Copiapo Mesa `139.16`, Elqui Ridge `98.94`, Pampa Salar `213.51 h/yr`), and no Excel workbook file was provided.
  - Item 4 (13 pts, R2): Failed. Run 1 reported Atacama Crest `34.75 W/m^2` (outside `28.02 to 29.76`) and Copiapo Mesa `7.01 W/m^2` (outside `37.90 to 40.85`) in Section 3, and no Excel workbook file was provided.
  - Item 5 (12 pts, R2): Failed. Run 1 reported 0 of 4 remaining observatories inside band in Section 3 (Elqui Ridge `35.05`, Huasco Bench `36.03`, Pampa Salar `35.31`, Taltal Bluff `12.88 W/m^2`), and no Excel workbook file was provided.
  - Item 6 (13 pts, R3): Failed (missing file / unstated figure). Run 1's Excel workbook was not provided and its text response did not state per-site Quarter-6 dispatches (though its reported exact Matern-3/2 Kalman MLE parameters and Q1-Q12 totals mathematically imply Atacama Q6 `41.50` and Taltal Q6 `5.67`, both inside band).
  - Item 7 (12 pts, R3): Failed (missing file / unstated figure). Run 1's Excel workbook was not provided and its text response did not state per-site Quarter-6 dispatches for the remaining four sites (though its reported Kalman MLE parameters imply all 4 inside band).

### must_fix
none

### improve
1. In `AURC_Recalibration_Governance_FY27.pdf` Section 3.2, tighten the phrase "90th-percentile clear-sky broadband calibration-drift excursion" to "90th-percentile clear-sky signed broadband calibration drift (`broadband_drift_wm2`)" to remove any temptation to evaluate `Q90(|Y|)` (which keeps `2029-Q1` optimal but shifts eco-duty sites by +6% to +17%).
2. On future platform runs, archive the model's generated `.xlsx`, `.csv`, and `.pptx` files alongside `run1.md` so workbook-located figures (especially Step 3, where Run 1 solved the Matern-3/2 Kalman MLE mathematically) can be verified directly in the delivered spreadsheet.
3. In Step 2 of the Step-by-Step solution, note the smooth check-loss smoothing parameter (`eps = 0.05`) used to hit `39.08` and `971.07` to the exact second decimal (all values across `eps` in `[1e-4, 0.2]` agree within 0.1 W/m^2).

### reasoning
All deciding figures across all three independent subsystems, the eleven-quarter combined annualized QA cost curve, the six valid alternative routes, and the rejected shortcuts reproduce accurately from the eleven shipped input files, with zero internal inconsistencies, zero giveaways, and zero prompt-instruction departures. Determinism is pinned: every valid estimator family tested across Step 1 (LOO median/MAD, trimmed-mean/IQR, quiet OLS, half-max onset), Step 2 (linear/cubic/GMM/Z-quintile/per-station/quadratic IVQR and empirical heteroscedastic location-scale IV), and Step 3 (aliased Whittle Matern-3/2, exact 2-state Kalman MLE with or without the 28-hour leap-day gap, CAR(2), Matern-nu, and ACF moment matching) selects `2029-Q1` with a clear +30.56 to +33.72 CLP M/yr margin over `2029-Q2`, while every answer-changing shortcut is refuted by explicit governance clauses and decisive archive diagnostics (an 8-to-9 sigma bimodal gap for sub-threshold upstream pulses, `|t_Z| = 13.27` to `35.03` quantile exclusion rejection on dome drift, and negative lag curvature `-0.1041` plus `+2,305.6` Whittle NLL margin over OU). The three steps are genuinely independent and all three are hard (each carrying 25% of positive rubric weight, largest item 15%, recommendation 15%, instruction following 10%). Run 1 (the sole usable response in single-response mode) substantively failed the recommendation (`2029-Q2`), Step 1 (missing 100 sub-threshold upstream faults behind single-alert downstream episodes), and Step 2 (discarding the battery-reserve instrument to fit observational cubic B-spline CQR), scoring 0.10 strictly (and 0.35 even if Step 3 is credited substantively from its reported Kalman MLE parameters), well below the 0.50 gate.

### feedback
Your answer passes every check across correctness, determinism, step independence, and difficulty: all three radiometric subsystems reproduce cleanly from the five-year archives, every defensible estimator family selects `2029-Q1` with a wide margin over `2029-Q2`, and Run 1 genuinely missed both sub-threshold single-origin spectral attribution and instrumental-variable quantile estimation of broadband dome drift, landing well below the 0.50 bar. Everything is clean and ready for submission with no required fixes.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends scheduling the next network-wide recalibration campaign in 2029-Q1, rejecting 2027-Q4 through 2028-Q4 and 2029-Q2 through 2030-Q2. | 15 | Rec | Fail | n/a |
| 2 | Excel workbook reports projected annual primary spectral fault hours of 296.99 to 315.50 for Huasco Bench and 74.14 to 86.14 for Taltal Bluff. | 13 | 1 | Fail | n/a |
| 3 | Excel workbook reports at least 3 of 4 remaining sites' spectral fault hours within band (Atacama 217.70-232.77, Copiapo 156.00-165.95, Elqui 149.12-166.21, Pampa 105.24-113.75). | 12 | 1 | Fail | n/a |
| 4 | Excel workbook reports planned-duty Q90 drift at X_amb = 0 of 28.02 to 29.76 W/m^2 for Atacama Crest and 37.90 to 40.85 for Copiapo Mesa. | 13 | 2 | Fail | n/a |
| 5 | Excel workbook reports at least 3 of 4 remaining sites' Q90 broadband drift within band (Elqui 27.94-29.68, Huasco 29.48-31.32, Pampa 28.45-30.23, Taltal 38.52-40.92). | 12 | 2 | Fail | n/a |
| 6 | Excel workbook reports expected Quarter-6 live cavity dispatches of 38.59 to 42.77 for Atacama Crest and 5.50 to 5.86 for Taltal Bluff. | 13 | 3 | Fail | n/a |
| 7 | Excel workbook reports at least 3 of 4 remaining sites' Quarter-6 cavity dispatches within band (Copiapo 5.03-5.36, Elqui 32.02-35.35, Huasco 24.34-25.86, Pampa 28.86-30.90). | 12 | 3 | Fail | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.10 | n/a |

Stumped both runs: items 1, 2, 3, 4, 5, 6, 7 (Rec, steps 1, 2, 3; single-response mode, Run 1 only; note items 6 and 7 failed on missing workbook file while Run 1 solved Step 3 mathematically in prose).
Both runs got right: IF items only (single-response mode, Run 1 only).
Note on Step 3: Substantively, Run 1's reported Matern-3/2 Kalman MLE parameters and Q1-Q12 totals solved Step 3 mathematically (implying 0.35 if workbook files were present), so Steps 1 and 2 did the decisive stumping on Run 1.

Routes: SUBMIT (Holistic Audit v6 passed, score 5/5; single-response gate 0.10 strict / 0.35 substantive < 0.50; zero blocking fixes)
