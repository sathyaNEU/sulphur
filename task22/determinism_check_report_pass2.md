# Holistic Audit v6 Determinism Report (Pass 2, Post-SF11 Repair) - task22

- **Audit date**: 2026-12-15
- **Mode**: Determinism mode (Holistic Audit v6 Step 0, Part A, Part B + Gates A to E house supplement)
- **Workspace**: `/tmp/holistic-task22-determinism-p7tucv77` (built via `python3 .claude/skills/determinism-check/holistic.py task22 --mode determinism`; isolated read of shipped inputs and written answer blocks only; `DESIGN_NOTE.md`, `generator/`, `golden/`, `golden.zip`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `runs/`, and prior reports were not read per isolation contract)
- **Manifest MD5s**:
  - `prompt.txt`: `70a222419c29df36faa97f881e8ffe70`
  - `target.zip`: `279ad77d1d8c35df77ee3a6a3121fefa` (13 input files)
  - `submission.md`: `5d8890a6555bfbee1966502af2408cf2`
- **Out-of-scope / not computed under isolation contract**: `golden.zip` (`8ab2e20514675d206b2111c4a7afbaab`) workbook formula audit and JSON/XLSX/PPTX parity were not computed because the determinism-judge isolation contract and Holistic Audit v6 restrict inspection strictly to the `holistic.py` workspace (`prompt.txt`, `target.zip`, and written `submission.md` blocks).

---

## Executive Verdict and Audit Summary Lines

- **Verdict**: `DETERMINISTIC` (`PASS`)
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: 68 (all 6 headline sub-class reliability estimates, 6 SEs, 6 bands, 3 workstream benefits and Base BCRs, the capital allocation call, 13 conformation/switching-log operational counts and statistics, 24+ valid-route figures, and 18+ tempting wrong-approach and diagnostic figures)
- **mismatches**: `none` on any deciding figure, headline estimate, band, BCR, allocation call, or conformation count. (Four minor, non-load-bearing diagnostic nuances noted transparently in Part A Section 4.)
- **decision_reproduces**: `yes` (Allocate NZD 8.0M Base Tranche each to `W1_Feeder`, `W2_Substation`, and `W3_Automation`, and retain NZD 8.0M in Contingency Reserve; reject all deferrals and all Full Expansions)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 unpinned forks across W1, W2, W3, and Combine; SF11 is closed operationally and statistically with zero switching-log backdoors)
- **giveaways**: `none`
- **must_fix**: `none`
- **Fix**: `none`

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. Final Recommendation, Answers to Supplementary Questions (all three requested deliverables plus all six sub-class reliability estimates with SEs and bands), Step-by-Step Solution (explicitly labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (three valid-route blocks and two tempting wrong-approach blocks) are complete with explicit computed values.
2. **Inputs belong to this task**: PASS. All 13 shipped files belong to Waitaki-Canterbury Grid Lines Ltd (`WCGL`), New Zealand Commerce Commission DPP4 oversight, FY2019/20 to FY2025/26 closed operational archives, and the 1 April 2024 `CanterGrid v2` to `GridCore-NZ` SCADA cutover (`CHG-2024-0401-GCNZ`). All dates across all 13 files sit on or before the 30 June 2026 closed archive cutoff (operational data ends 31 March 2026; exports dated April 2026; standard `WCGL-AMP-2028-04` issued 18 May 2026, effective 1 June 2026).

---

## Part A: Solution Correctness (Independent Derivation First)

### 1. Data Conformation Across All 13 Input Files

Every file in `target.zip` was independently loaded, audited for schema/nulls/duplicates/cutover alignment, and conformed in Python (`python3 -I`) from `wcgl_network_assets.sqlite`, `scada_cutover_notice_fy2024.txt`, `subtransmission_circuit_register.xml`, `wcgl_amp_fy2029_capital_standard.pdf`, and `wcgl_fy2029_workstream_parameters.xlsx`:

- **Workstream 1 (`feeder_monthly_transfer_outages_2021_2026.csv` + `feeder_control_switching_log_2021_2026.csv` + `niwa_canterbury_otago_weather_2019_2026.tsv`)**:
  - Monthly outages: 14,400 rows (240 canonical feeders x 60 months FY2021/22 to FY2025/26; 120 Plains Rural, 120 Coastal Mixed), 0 nulls, 0 duplicates on `(feeder_id, fy_month)`, 0 unmapped IDs. Exact alignment of `fy_month < '2024-04'`, `scada_system == 'CanterGrid v2'`, `energy_unit == 'kWh'`, and `load_unit == 'kW'` on 8,640 pre-cutover rows (5,760 post-cutover `MWh/MW` rows). Weather join on `asset_layer == '11kV_FEEDER'` complete on 14,400/14,400 rows.
  - Control-room switching log (`feeder_control_switching_log_2021_2026.csv`): 11,765 event rows, 0 nulls, 0 duplicate `switch_event_id` values, 0 unmapped IDs, 0 `event_timestamp_utc` month mismatches vs `fy_month`, 7,042 pre-cutover `kW` rows (`CanterGrid v2`) and 4,723 post-cutover `MW` rows (`GridCore-NZ`), 100% class parity with `wcgl_network_assets.sqlite`. Covers all 240 feeders and all 60 months.
    - `UNPLANNED_OUTAGE_LOAD_CURTAILMENT`: 10,376 events (5,177 Plains Rural, 5,199 Coastal Mixed), 100.00% strictly negative (`post_mw < pre_mw`, max `-0.9000 MW`, min `-8.8663 / -9.4485 MW`), mean instantaneous drop `-3.3754 MW` (`-3.38 MW`, SD `1.3295`, `t = -182.67`) on Plains Rural and `-3.3901 MW` (`-3.39 MW`, SD `1.3446`, `t = -181.79`) on Coastal Mixed.
    - `PLANNED_TIE_RECONFIGURATION`: 1,389 events (687 Plains Rural, 702 Coastal Mixed), mean load change `+0.0300 MW` (`+0.03 MW`, 49.20% negative, `t = +0.96`, `p = 0.336`) on Plains Rural and `-0.0529 MW` (`-0.05 MW`, 52.14% negative, `t = -1.71`, `p = 0.087`) on Coastal Mixed.
    - Monthly panel linkage (after feeder FE, calendar-month FE, and `wind_severity_idx`): unplanned curtailment count `n_unpl` correlates with within-feeder monthly `outage_mwh` at `r = +0.3195` (`+0.319`, `t = +28.60` at `n-2` df; `+28.25` at absorbed FE df) on Plains Rural and `r = +0.3162` (`+0.316`, `t = +28.28` at `n-2` df; `+27.93` at absorbed FE df) on Coastal Mixed. Total curtailed load `sum_drop` correlates at `r = -0.2987` (`t = -26.22`) and `r = -0.2983` (`t = -26.18`), whereas `n_plan` is uncorrelated (`r = -0.0029 / +0.0039`).
- **Workstream 2 (`substation_bay_thermal_trips_2019_2026.csv` + `bay_load_settlement_revisions.jsonl`)**:
  - 42,000 thermal-trip rows (6,000 canonical bays x 7 FYs FY2019/20 to FY2025/26; 3,000 Industrial Baseload, 3,000 Suburban Mixed), 30,000 pre-cutover `CG2-B*` rows mapped cleanly via SQLite, 0 duplicates, 0 nulls.
  - 60,166 append-only JSONL lines collapsed to max `revision_no` per `(bay_id, fy_year)`: 42,000 retained rows (100% `SETTLED`, 100% identical to latest `posted_utc`) and 18,166 superseded `PROVISIONAL` rev-1 rows excluded; pre-cutover `kW` rows divided by 1,000 to `MW`. Weather join (`33_11kV_TRANSFORMER_BAY`) complete on 42,000/42,000 rows.
- **Workstream 3 (`regional_restoration_tickets_2022_2026.csv` + `subtransmission_circuit_register.xml`)**:
  - 30,800 tickets across FY2022/23 to FY2025/26; 2,800 `PLANNED_MAINTENANCE` tickets excluded per `WCGL-AMP-2028-04` Section 1; 28,000 `UNPLANNED_CONTINGENCY` tickets retained (14,000 Canterbury Plains, 14,000 Foothills and Coastal), 13,918 pre-cutover `seconds` rows converted to minutes (divided by 60), strict chronological order `stage1_isolation_min < backlog_reading_min < stage2_backfeed_min < duration_min` verified on 28,000/28,000 rows, joined cleanly to all 160 XML circuits (80 per zone) with 0 missing `overhead_exposure_idx` values.
- **Excluded distractors (`WCGL-AMP-2028-04` Section 1)**:
  - `transpower_gxp_spot_prices_2024_2026.json`: 2,190 daily wholesale GXP records (`2024-04-01` to `2026-03-31`), explicitly excluded.
  - `nz_south_island_hydro_storage_2020_2026.xlsx`: 313 weekly catchment records (`2020-04-05` to `2026-03-29`), explicitly excluded.

### 2. Primary Deciding Figures Comparison

| Deciding Quantity | Derived Value | Author Value | Stated Band | Match |
|---|---:|---:|---|---|
| W1 Plains Rural avoided outage energy (MWh/yr) | `49.37` (`beta=0.18044`, `delta=-1.93946`) | `49.37` (`beta=0.1804`, `delta=-1.9395`) | `43.33 to 53.54` | Exact |
| W1 Plains Rural 20-block jackknife SE (MWh/yr) | `1.45` | `1.45` | N/A | Exact |
| W1 Coastal Mixed avoided outage energy (MWh/yr) | `41.52` (`beta=0.16019`, `delta=-1.85263`) | `41.52` (`beta=0.1602`, `delta=-1.8526`) | `38.14 to 43.56` | Exact |
| W1 Coastal Mixed 20-block jackknife SE (MWh/yr) | `1.27` | `1.27` | N/A | Exact |
| W1 Annualized Benefit / Base BCR | `NZD 2.1814M/yr` / `1.818` | `NZD 2.181M/yr` / `1.818` | `1.25 <= BCR < 2.25` | Exact |
| W2 Industrial Baseload avoided outage energy (MWh/yr) | `41.71` (`gamma=1.3485`, `242.52` trips) | `41.71` (`gamma=1.3485`, `242.52` trips) | `39.10 to 45.14` | Exact |
| W2 Industrial Baseload 20-block jackknife SE (MWh/yr) | `2.73` (lexicographic bay order) | `2.63` | N/A | Close (block order) |
| W2 Suburban Mixed avoided outage energy (MWh/yr) | `39.65` (`gamma=1.3525`, `241.77` trips) | `39.65` (`gamma=1.3525`, `241.77` trips) | `38.46 to 42.44` | Exact |
| W2 Suburban Mixed 20-block jackknife SE (MWh/yr) | `2.21` (lexicographic bay order) | `2.16` | N/A | Close (block order) |
| W2 Annualized Benefit / Base BCR | `NZD 1.9527M/yr` / `1.627` | `NZD 1.953M/yr` / `1.627` | `1.25 <= BCR < 2.25` | Exact |
| W3 Canterbury Plains restoration savings (min) | `36.72` (`234.00 -> 197.28`) | `36.72` (`234.00 -> 197.28`) | `35.62 to 39.41` | Exact |
| W3 Canterbury Plains 20-block jackknife SE (min) | `0.50` | `0.50` | N/A | Exact |
| W3 Foothills and Coastal restoration savings (min) | `35.70` (`220.10 -> 184.39`) | `35.70` (`220.10 -> 184.39`) | `34.63 to 38.76` | Exact |
| W3 Foothills and Coastal 20-block jackknife SE (min) | `0.46` | `0.46` | N/A | Exact |
| W3 Annualized Benefit / Base BCR | `NZD 2.1084M/yr` / `1.757` | `NZD 2.108M/yr` / `1.757` | `1.25 <= BCR < 2.25` | Exact |
| FY2028/29 Capital Allocation Split (NZD M) | `8.0 / 8.0 / 8.0 / 8.0 Reserve` | `8.0 / 8.0 / 8.0 / 8.0 Reserve` | Integer NZD 8.0M tranches | Exact |

### 3. Reproduction of Valid Routes, Wrong Approaches, and Diagnostics Claimed in `submission.md`

Every valid route and every tempting wrong approach listed in `submission.md` was independently run in code:

- **W1 Valid Routes (all inside `43.33-53.54` Plains / `38.14-43.56` Coastal, all `BASE TRANCHE`)**:
  - Laplace Simultaneous PML: `51.84 / 42.66` (BCR `1.890`; author `51.84 / 42.66`, `1.890`)
  - Generalized Gaussian PML `p=1.15`: `51.23 / 42.39` (author `51.23 / 42.39`)
  - Generalized Gaussian PML `p=1.30`: `50.83 / 42.27` (author `50.83 / 42.27`)
  - Hyperbolic-Secant PML: `49.44 / 41.74` (author `49.44 / 41.74`)
  - Skew-t PML: `49.37 / 41.52` (author `49.37 / 41.52`)
  - 4th-Order Cumulant GMM 2-step / CUE: `49.84 / 40.15` and `49.78 / 39.37` (author `49.80 / 39.74` and `49.78 / 39.37`)
  - FastICA `logcosh` (seeds `0, 42, 999`): `49.46 / 41.71` identical across all 3 seeds (author `49.38 / 41.55`)
  - FastICA `cube` (seeds `0, 42, 999`): `49.89 / 41.33` identical across all 3 seeds (author `49.39 / 40.78`)
  - Global-month-FE Student-t PML: `45.03 / 39.04`, BCR `1.681` (author BCR `1.681`)
  - Extra-weather (`ambient_heat_anomaly_idx`), Huber-weighted, 48-month (first/last), 42-month (first/last), Pre-cutover 36m, Post-cutover 24m Student-t PML: `47.79-51.02` Plains / `38.35-43.53` Coastal (BCR `1.723-1.885`), 100% inside bands.
- **W1 Wrong Approaches & Diagnostics**:
  - TWFE OLS: `11.77 / 9.68`, BCR `0.429` (`DEFER`), within-$R^2$ `0.750 / 0.736`, 4th-order cross-cumulant norm `2.466 / 1.775` vs structural `0.118 / 0.210`, simultaneous LR `+544.5 / +503.7` (exact match).
  - Cubic exogenous FE OLS (residualized ME): `9.53 / 7.06`, BCR `0.332` (`DEFER`; raw-level ME `10.23 / 8.99`, BCR `0.384`).
  - First-Differenced OLS: `12.02 / 9.60`, BCR `0.433` (`DEFER`, exact match).
  - Heteroskedastic exogenous Student-t MLE: `12.58 / 10.54` (`exp(a0+a1*|x|)`, BCR `0.462`, LR `+234.2 / +250.9`) and `12.35 / 10.37` (`log1p(x^2)`, LR `+220.5 / +242.7`), matching author `12.63 / 10.59` (BCR `0.465`, LR `+229.4 / +246.9`). Even Cubic + Heteroskedastic Exogenous Student-t yields `13.00 / 10.68` (BCR `0.474`, LR `+178.1 / +196.9`).
  - Naive switching-log controls (`n_unpl + sum_drop`): `10.95 / 8.36` (exact match); zero-curtailment subsample (`n_unpl == 0`): `9.75 / 10.48` (exact match).
- **W2 Valid Routes (all inside `39.10-45.14` Industrial / `38.46-42.44` Suburban, all `BASE TRANCHE`)**:
  - Stationary-Initial Dynamic RE Logit Q=32: `39.20 / 39.34`, BCR `1.571` (author `39.21 / 39.23`, BCR `1.569`)
  - Heckman Joint RE Logit Q=32: `41.32 / 39.16` (exact match)
  - Heckman marginal steady-state identity: `41.69 / 39.70` (exact match)
  - Heckman FY2025/26 final-year evaluation: `40.47 / 39.74` (exact match)
  - Heckman Joint RE Probit: `42.65 / 40.56` (author `43.18 / 40.88`, inside band)
  - Wooldridge (2005) CMLE: `42.89 / 40.29`, BCR `1.664` (exact match)
  - Rabe-Hesketh-Skrondal (2013) constrained CMLE: `42.96 / 40.32` (author `42.99 / 40.36`, inside band)
  - Full-Mundlak CMLE: `42.96 / 40.24`; Wooldridge Probit: `44.19 / 41.53`; Wooldridge Het-Var CMLE: `43.33 / 40.28`; 2-Component Gaussian-Mixture RE: `42.12 / 40.89` (author `42.27 / 40.93`); Heckman-Singer K=5 NPMLE: `41.54 / 40.63` (author `41.21 / 40.92`); Year-FE + Heat CMLE: `42.97 / 40.22`; T-1 subperiod CMLE: `42.61 / 41.79` (100% inside bands, BCR `1.571-1.714`).
- **W2 Wrong Approaches & Diagnostics**:
  - Pooled Dynamic Logit: `162.09 / 153.34` (BCR `6.309`, exact); Pooled Logit + `Y_0` + `Xbar`: `119.31 / 118.20` (BCR `4.750`, exact); Naive RE Dynamic Logit omitting `Y_0`: `80.30 / 67.69`, `sigma = 1.84 / 2.03`, LR vs Pooled `+76.6 / +187.8` (author `80.34 / 67.51`, BCR `2.957`, `1.84 / 2.04`, `+76.6 / +187.9`); Linear Arellano-Bond FD-2SLS: `64.83 / 56.90` (BCR `2.435`, exact); Linear Bay-FE OLS: `7.78 / 6.20` (BCR `0.280`, exact); Static Cond FE Logit BUC: `gamma = 0.1908 / 0.1876` (`0.191 / 0.188` exact; linear-APE `11.63 / 10.86`, exact per-bay FE `3.90 / 3.65`, both `DEFER`).
  - Diagnostics: Initial-conditions LR `+1658.2 / +1489.0` (Wooldridge vs Naive RE; `+1699.1 / +1528.4` Heckman vs Naive RE + independent `Y_0`); observed distant-lag recurrence `P(Y_t=1 | Y_{t-1}=0, Y_0=1) = 0.395 / 0.367` matches Heckman `0.389 / 0.361` against Naive RE `0.144 / 0.144`; Honore-Kyriazidou (2000) `gamma = 1.494 / 1.319` (`h=0.5`).
- **W3 Valid Routes (all inside `35.62-39.41` Plains / `34.63-38.76` Foothills, all `BASE TRANCHE`)**:
  - Sequential ICE linear (`36.74 / 35.67`), quadratic (`36.62 / 35.50`), Ridge (`36.73 / 35.71`), spline (`36.86 / 35.82`), extra covariates (`36.74 / 35.72`), circuit FE (`36.69 / 35.65`), 75% last/first subperiods (`36.81 / 35.48`, `37.32 / 35.91`), pre/post cutover (`36.74 / 35.73`, `36.73 / 35.67`).
  - Parametric G-Computation linear/quadratic/interacted (`36.74 / 35.67`, `36.63 / 35.50`, `36.72 / 35.71`); SNMM G-Estimation linear/interacted (`36.80 / 35.67`, `36.80 / 35.69`); MSM-IPTW Logit Hajek (`36.90 / 36.88`), Stabilized (`36.90 / 36.88`), 1-99% trimmed (`36.94 / 36.90`), Probit Hajek (`37.69 / 37.50`); Sequential DR-AIPW Logit/Probit (`36.80 / 35.70`, `36.76 / 35.68`); Sequential 1-Step TMLE (`36.80 / 35.70`).
- **W3 Wrong Approaches & Diagnostics**:
  - Collider-confounder triad: `A1 -> L2` `t = -59.2 / -62.0` (exact), `L2 -> A2` linear OLS `t = -51.3 / -51.4` (exact; logit Wald `-43.0 / -43.0`), `L2 -> Y` `t = +234.7 / +233.4` (matches `+234.8 / +233.5`).
  - All-covariate OLS with L2: `7.47 / 7.21` ($R^2 = 0.910 / 0.910$, BCR `0.356`, exact); Quadratic OLS with L2: `7.48 / 7.21`; QuantReg `q=0.50` with L2: `7.82 / 7.45`; Omitting L2: `50.11 / 47.82` (BCR `2.376`, exact); Single-stage IPW baseline: `50.28 / 48.13`; Raw `(0,0)-(1,1)`: `60.39 / 56.96` (BCR `2.848`, exact); Marginal S1 + Conditional S2: `47.83 / 46.19` (BCR `2.281`, exact).

### 4. Internal Consistency and Minor Diagnostic Notes

- Every headline estimate, SE, band, BCR, and tranche decision is 100% consistent across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine, and the Step-by-Step rebuilds every primary figure on the first attempt without guessing any rule.
- Four minor, non-load-bearing diagnostic nuances (none changes any deciding figure, band, or call):
  1. W1 `"flat regressor SVD 1.01 / 1.02"`: orthogonalized `[X_res_on_wind, wind_tw]` gives `1.00 / 1.00`, while two-way demeaned `[X_tw, wind_tw]` gives `1.27 / 1.21` (well-conditioned either way).
  2. W1 switching-log monthly linkage `t = +28.6 / +28.3`: exact `n-2` df correlation t-stat (`+28.60 / +28.28`); adjusting for 180 absorbed FE/wind parameters yields `+28.25 / +27.93`.
  3. W2 20-block jackknife SE (`2.63 / 2.16`): depends slightly on bay block ordering (lexicographic `bay_id` sort yields `2.73 / 2.21`).
  4. W3 Stage 2 propensity bounds (`[0.004, 0.989] / [0.011, 0.995]`): linear and pairwise-interacted logit yield `[0.006, 0.992] / [0.007, 0.992]` and `[0.007, 0.993] / [0.009, 0.994]` (strictly interior either way).

---

## Part B: Determinism Audit (Adversarial Focus on SF11)

### 1. SF11 Deep Audit: W1 Operational Pinning and Switching-Log Backdoor Battery

#### A. Does `feeder_control_switching_log_2021_2026.csv` Close SF11?

**Yes, decisively on both halves of SF11:**
1. **Operational refutation of zero-feedback exogenous models (`delta = 0`)**: Across all 240 feeders and all 60 months, `feeder_control_switching_log_2021_2026.csv` logs 10,376 `UNPLANNED_OUTAGE_LOAD_CURTAILMENT` operations where post-switch transfer load is strictly lower than pre-switch transfer load on **100.00%** of events (mean `-3.38 MW` Plains Rural / `-3.39 MW` Coastal Mixed, `t = -182.7 / -181.8`, max `-0.90 MW`), contrasted against an internal operational placebo of 1,389 `PLANNED_TIE_RECONFIGURATION` operations averaging `+0.03 / -0.05 MW` (`t = +0.96 / -1.71`). Joined to the monthly feeder panel after feeder FE, month FE, and wind controls, unplanned curtailment frequency correlates at `r = +0.319 / +0.316` (`t > 27.9`) with monthly unplanned outage energy. Consequently, zero-feedback TWFE OLS (`11.77 / 9.68`, BCR `0.429`), Cubic FE OLS (`9.53 / 7.06`, BCR `0.332`), First-Differenced OLS (`12.02 / 9.60`, BCR `0.433`), Heteroskedastic Exogenous Student-t MLE (`12.58 / 10.54`, BCR `0.462`, LR `+234.2 / +250.9`), and even Cubic + Heteroskedastic Exogenous Student-t (`13.00 / 10.68`, BCR `0.474`, LR `+178.1 / +196.9`) directly contradict the utility's own control-room switching record and are rejected by both the operational log and the joint likelihood / 4th-order cross-cumulant diagnostics (`2.466 / 1.775` vs `0.118 / 0.210`).
2. **Unique sign selection of the positive causal root (`beta > 0`, `delta < 0`)**: In 2x2 non-Gaussian structural identification, the twin permutation root `(beta_swap = 1/delta = -0.5156 / -0.5398, delta_swap = 1/beta = +5.5420 / +6.2424)` implies `-141.07 / -139.91 MWh/yr` and claims unplanned outages increase feeder transfer load (`delta > 0`), which is directly contradicted by the 100.0% negative load drops in `feeder_control_switching_log_2021_2026.csv`.

#### B. Adversarial Switching-Log Backdoor Battery (All Six Candidate Shortcuts Tested in Python)

| Backdoor Route Tested on `feeder_control_switching_log_2021_2026.csv` | Plains Rural (Band `43.33-53.54`) | Coastal Mixed (Band `38.14-43.56`) | Base BCR & Call | Enters W1 Band? | Why It Fails Econometrically and Empirically |
|---|---:|---:|---|---|---|
| (a1) TWFE controlling for `n_unpl` | `+10.94` | `+8.36` | `0.386` DEFER | No | Bad control (conditioning on outcome descendant of `Y`); collider bias attenuates `beta` further below TWFE. |
| (a2) TWFE controlling for `sum_drop` | `+11.01` | `+8.51` | `0.390` DEFER | No | Same post-outcome bad control. |
| (a3) TWFE controlling for `n_unpl + sum_drop` | `+10.95` | `+8.36` | `0.386` DEFER | No | Same post-outcome bad control (exact match to author's box). |
| (a4) TWFE controlling for `poly(n_unpl, sum_drop, any_unpl)` | `+10.93` | `+8.31` | `0.385` DEFER | No | Nonlinear bad controls do not remove simultaneity. |
| (b1) Forward 2SLS `Y ~ X \| n_unpl` | `+718.41` (`F=8.21`) | `+364.46` (`F=26.04`) | `21.657` FULL | No | Violates exclusion restriction: `n_unpl` correlates strongly with `eps_y` (`r = +0.270 / +0.257`). |
| (b2) Forward 2SLS `Y ~ X \| sum_drop` | `+685.89` (`F=7.87`) | `+365.04` (`F=23.09`) | `21.019` FULL | No | Violates exclusion restriction (`corr(sum_drop, eps_y) = -0.251 / -0.243`). |
| (b3) Forward 2SLS `Y ~ X \| n_plan` / `sum_plan_delta` | `-45.39` / `-687.25` (`F<=0.17`) | `+119.19` / `-22.06` (`F<=2.11`) | Unidentified | No | Planned tie reconfigurations have zero first-stage relevance (`F <= 2.11`). |
| (c1) Reverse 2SLS `X ~ Y \| n_unpl` -> `W = X - delta_hat*Y` -> `IV(Y~X\|W)` | `+3.61` (`delta_hat=+0.381`) | `-3.90` (`delta_hat=+0.711`) | `-0.006` DEFER | No | Wrong-sign `delta_hat > 0` contradicts switching log because `n_unpl` depends on total `Y` (correlates with BOTH `eps_y` at `+0.27/+0.26` and `eps_x` at `+0.17/+0.19`). |
| (c2) Reverse 2SLS `X ~ Y \| sum_drop` -> `W = X - delta_hat*Y` | `+3.21` (`delta_hat=+0.399`) | `-3.87` (`delta_hat=+0.710`) | `-0.013` DEFER | No | Same exclusion violation; wrong-sign `delta_hat > 0` and negative Coastal `beta`. |
| (c3) Reverse 2SLS `X ~ Y \| [n_unpl, sum_drop]` -> `W` | `+3.62` (`delta_hat=+0.380`) | `-3.89` (`delta_hat=+0.711`) | `-0.005` DEFER | No | Same exclusion violation. |
| (d) Add-back `X_adj = X - sum_drop * h / 720` (`h = 1, 4, 12, 24, 48` h) | `OLS: 11.90 to 16.48` (`IV: 11.90 to 17.83`) | `OLS: 9.79 to 13.96` (`IV: 9.80 to 15.23`) | `0.434 to 0.609` DEFER | No | Outage duration `h` is absent from all files; even across `h = 1..720h`, OLS peaks at `18.17 / 15.49` (`h=120h`) and `cum4_norm` stays `2.447 / 1.745` (`h=12h`). |
| (e1) Event-month `mean_pre_unpl` (OLS / IV) | `+2.38` / `+9.31` | `+2.39` / `+9.07` | `0.095 / 0.368` DEFER | No | Conditioning on event months selects on `Y`, and instantaneous pre-switch load has noisy correlation with monthly `X` (`r = 0.50`). |
| (e2) Event-month `mean_pre_all` / `mean_pre_plan` (OLS / IV) | `+3.81 / +15.70` (`+5.81 / +18.75`) | `+3.84 / +15.25` (`+4.36 / +14.33`) | `0.153 to 0.662` DEFER | No | Same selection/attenuation failure. |
| (f) Zero-curtailment subsample TWFE (`n_unpl == 0`) | `+9.75` (`n=3,675`) | `+10.48` (`n=3,699`) | `0.405` DEFER | No | Selects on low `Y` AND retains substantial monthly outage energy (`mean 9.19 / 8.70 MWh/mo`, `min 7.21 / 6.49`) with full residual simultaneity (`cum4_norm = 2.779 / 1.124`, SIM-t LR `+235.5 / +169.2`, recovering `44.30 / 38.03`, `delta = -2.09 / -2.01`). |

**Backdoor conclusion**: Zero backdoors exist. `feeder_control_switching_log_2021_2026.csv` proves operational reverse load curtailment (`delta < 0`) cleanly while preserving full analytical necessity for non-Gaussian simultaneous identification.

#### C. Giveaway / Rule-Application Scan

Full-text and schema/enum/metadata scans across `prompt.txt`, `scada_cutover_notice_fy2024.txt`, `wcgl_amp_fy2029_capital_standard.pdf`, `wcgl_fy2029_workstream_parameters.xlsx`, `wcgl_network_assets.sqlite`, `subtransmission_circuit_register.xml`, and all CSV/TSV/JSON/JSONL/XLSX files found **zero** methodology notes, **zero** statistical/econometric terms, **zero** golden figures, and **zero** hidden sheets, comments, or PDF annotations. `scada_cutover_notice_fy2024.txt` cites "feeder switching logs" strictly inside a neutral sentence listing datasets migrated on 1 April 2024.

---

### 2. Comprehensive Fork List (18 Rows, All Run in Code)

| # | Workstream / Scope | Alternative / Fork Tested | Source | Computed Figures (Sub-Class 1 / Sub-Class 2) | Base BCR & Call | Leaves Band? | Flips Call? | Pin (Quoted File/Rule or Data Check) |
|---|---|---|---|---:|---|---|---|---|
| 1 | W1 Estimator (Strongest Rival) | Two-Way FE OLS (`delta = 0`) | Box wrong / standard | `11.77 / 9.68` MWh/yr | `0.429` DEFER | Yes | Yes | Ruled out operationally by `feeder_control_switching_log_2021_2026.csv` (10,376 unplanned curtailments, 100.0% negative `-3.38 / -3.39 MW`, `t = -182.7 / -181.8`, monthly `r = 0.319 / 0.316`, `t > 27.9`) and statistically by `cum4_norm` (`2.466 / 1.775` vs `0.118 / 0.210`) and LR `+544.5 / +503.7`. |
| 2 | W1 Estimator | Cubic exogenous FE OLS / Cubic + Het Student-t (`delta = 0`) | Box wrong / choice point | `9.53 / 7.06` (`13.00 / 10.68` cub+het) | `0.332` (`0.474`) DEFER | Yes | Yes | Same operational refutation in `feeder_control_switching_log_2021_2026.csv` (`delta < 0`) plus simultaneous LR `+178.1 / +196.9` over Cubic + Het Exogenous Student-t. |
| 3 | W1 Estimator | Heteroskedastic exogenous Student-t MLE (`delta = 0`) | Box wrong / choice point | `12.58 / 10.54` (`exp(a0+a1\|x\|)`) | `0.462` DEFER | Yes | Yes | Operational refutation (`delta < 0` in switching log) plus simultaneous LR `+234.2 / +250.9` (`+215` to `+285` across functional forms). |
| 4 | W1 Root Selection | Simultaneous Student-t swapped permutation root (`beta = 1/delta < 0`) | Choice point | `-141.07 / -139.91` (`delta = +5.54 / +6.24`) | `-5.620` DEFER | Yes | Yes | Ruled out operationally by `feeder_control_switching_log_2021_2026.csv` (`100.0%` negative load drop during unplanned outages forces `delta < 0`, selecting `beta > 0`). |
| 5 | W1 Switching-Log Shortcut | Naive controls (`n_unpl + sum_drop`), Reverse 2SLS, Add-back (`1..48h`), or `n_unpl == 0` subsample | Box wrong / adversarial | `10.95/8.36`, `3.61/-3.90`, `11.90-16.48 / 9.79-13.96`, `9.75/10.48` | `<= 0.609` DEFER | Yes | Yes | Standard econometrics (bad control / exclusion violation / outcome selection) + empirical refutation (`delta_hat > 0` in Rev-2SLS; `cum4_norm = 2.779/1.124` and LR `+235.5/+169.2` on `n_unpl == 0`; `h` absent from files). |
| 6 | W1 Estimator Family (Neighbors) | Laplace, Gen Gaussian (`p=1.15, 1.30`), Sech, Skew-t PML, 4th-order Cumulant GMM, FastICA (`logcosh`/`cube`) | Box valid | `49.37-51.84` / `39.37-42.66` MWh/yr | `1.783 to 1.890` BASE | No | No | Admitted inside W1 bands (`43.33-53.54` / `38.14-43.56`). |
| 7 | W1 FE & Window & Weather | Global-month-FE, Extra-weather (`ambient_heat`), Huber-weighted, 48m/42m/Pre-36m/Post-24m Student-t PML | Box valid / choice point | `45.03-51.02` / `38.35-43.53` MWh/yr | `1.681 to 1.885` BASE | No | No | Admitted inside W1 bands (`43.33-53.54` / `38.14-43.56`). |
| 8 | W1 Aggregation Level | Pooled single `beta` across all 240 feeders (no class-specific slope) | Choice point | `43.11 / 40.84` MWh/yr | `1.679` BASE | Plains `-0.22` | No | `WCGL-AMP-2028-04` Sec 2 evaluates "For each feeder class" separately (`Plains Rural` vs `Coastal Mixed`); Wald test rejects equal slopes (`z = 2.81`, `p = 0.005`). |
| 9 | W2 Estimator (Strongest Rival) | Naive RE Dynamic Logit GLMM omitting `Y_0` | Box wrong / standard | `80.30 / 67.69` MWh/yr | `2.960` FULL | Yes | Yes | Ruled out by initial-conditions LR (`+1658.2 / +1489.0` Wooldridge; `+1699.1 / +1528.4` Heckman) and distant-lag recurrence (`0.144 / 0.144` vs observed `0.395 / 0.367` and Heckman `0.389 / 0.361`) + standard dynamic binary panel practice (Heckman 1981 / Wooldridge 2005). |
| 10 | W2 Estimator | Pooled Dynamic Logit / Pooled + `Y_0` + `Xbar` / Linear Arellano-Bond FD-2SLS | Box wrong | `162.09/153.34`, `119.31/118.20`, `64.83/56.90` | `2.435 to 6.309` FULL | Yes | Yes | Pooled omits bay unobserved heterogeneity (LR `+76.6 / +187.8` vs Naive RE, `+1735 / +1677` vs Wooldridge); Linear AB FD-2SLS misweights binary transition switchers under heavy heterogeneity (standard practice). |
| 11 | W2 Estimator | Linear Bay-FE / TWFE OLS or Static Conditional FE Logit BUC | Box wrong | `7.78 / 6.20` (`3.90-11.63 / 3.65-10.86`) | `0.280 to 0.450` DEFER | Yes | Yes | Nickell (1981) short-panel downward dynamic FE bias; directly contradicted by Honore-Kyriazidou (2000) semiparametric `gamma = 1.494 / 1.319` vs BUC `0.191 / 0.188`. |
| 12 | W2 Estimator Family (Neighbors) | Stationary-Initial RE Logit Q=32, Heckman Q=32/Probit/SS/FY26, Wooldridge/RHS/Mundlak/Probit/Het-Var, 2-Comp Mix, Heckman-Singer K=5, Yr-FE+Heat, T-1 | Box valid / choice point | `39.20-44.19` / `39.16-41.79` MWh/yr | `1.571 to 1.714` BASE | No | No | All admitted inside W2 bands (`39.10-45.14` / `38.46-42.44`). |
| 13 | W2 Data Revisions | Using provisional `revision_no = 1` peak load instead of settled `max(revision_no)` | Choice point / anomaly | `41.91 / 39.41` MWh/yr | `1.626` BASE | No | No | Pinned by `scada_cutover_notice_fy2024.txt` Sec 3 ("strictly the highest revision_no entry per (bay_id, fy_year)") and `WCGL-AMP-2028-04` Sec 1; stays inside band either way. |
| 14 | W3 Estimator (Strongest Rival Downward) | All-covariate OLS / Quadratic OLS / QuantReg `q=0.50` controlling for `L2` | Box wrong / standard | `7.47/7.21`, `7.48/7.21`, `7.82/7.45` min | `0.356 to 0.370` DEFER | Yes | Yes | Operational chronology `stage1_isolation_min < backlog_reading_min < stage2_backfeed_min < duration_min` (28,000/28,000 tickets) + triad (`t = -59.2/-62.0`, `-51.3/-51.4`, `+234.7/+233.4`) proves post-treatment collider/mediator bias (Robins 1986 standard practice). |
| 15 | W3 Estimator (Strongest Rival Upward) | Omitting `L2`, Single-stage baseline IPW, Raw `(0,0)-(1,1)`, or Marginal S1 + Conditional S2 | Box wrong | `50.11/47.82`, `50.28/48.13`, `60.39/56.96`, `47.83/46.19` | `2.281 to 2.848` FULL | Yes | Yes | Same chronological triad proves time-varying confounding of Stage 2 by `L2` (`t = -51.3/-51.4` and `+234.7/+233.4`); omitting `L2` or mixing marginal/conditional estimands violates sequential exchangeability. |
| 16 | W3 Estimator Family (Neighbors) | Seq ICE (linear/quad/Ridge/spline/extra/circuit-FE/75%/pre/post), Param G-Comp, SNMM G-Est, MSM-IPTW (Logit/Probit/Stab/Trim), DR-AIPW, 1-Step TMLE | Box valid / choice point | `36.62-37.69` / `35.48-37.50` min | `1.750 to 1.824` BASE | No | No | All admitted inside W3 bands (`35.62-39.41` / `34.63-38.76`). |
| 17 | W3 Population / Scope | Including `PLANNED_MAINTENANCE` tickets (30,800 rows) vs unplanned only (28,000 rows) | Choice point | `40.15 / 37.27` min | `1.879` BASE | Plains `+0.74` | No | Explicitly ruled out by `WCGL-AMP-2028-04` Sec 1: "Scheduled planned-maintenance tickets (`PLANNED_MAINTENANCE`) are excluded from unplanned restoration accounting per DPP4 quality-path rules." |
| 18 | Global Scope / Units / Constants | Wholesale GXP prices & hydro storage; pre-cutover `kWh/kW/seconds` conversion; VoLL, MWh/trip, DPP4 tariffs, CRF `15.0%`, BCR cutoffs `1.25 / 2.25`, integer NZD 8.0M tranches | Choice point / constants | All constants verified verbatim in `wcgl_amp_fy2029_capital_standard.pdf` and `wcgl_fy2029_workstream_parameters.xlsx` | `8.0/8.0/8.0/8.0` | No | No | Every constant, unit rule, and exclusion is explicitly filed in `WCGL-AMP-2028-04`, `CHG-2024-0401-GCNZ`, and `wcgl_fy2029_workstream_parameters.xlsx`. |

---

### 3. Additional Part B & Gates A to E Checks

1. **Prompt-instruction replay and Population as named**:
   - *"How much of Waitaki-Canterbury Grid Lines Ltd's NZD 32 million FY2028/29 reliability budget belongs in each workstream, and how much stays in reserve?"* -> Author commits exact integer NZD 8.0M tranche split (`8.0M` Feeder Hardening, `8.0M` Substation Thermal Reconditioning, `8.0M` Fault-Isolation Automation, `8.0M` Contingency Reserve; total `32.0M`), matching `WCGL-AMP-2028-04` Section 3 verbatim.
   - *"Capital tranches for feeder hardening, substation thermal reconditioning, and fault-isolation automation depend on expected FY2028/29 avoided outage energy or restoration-time savings against annualized cost."* -> Priced literally on the exact operated fleets named in `WCGL-AMP-2028-04` and `wcgl_fy2029_workstream_parameters.xlsx` (120/120 feeders, 3,000/3,000 bays, 80/80 circuits unplanned contingencies) against the `NZD 1.20M/yr` annualized Base Tranche charge.
   - *"File the allocation schedule as JSON for the Commerce Commission register alongside a working spreadsheet backing the estimates. Open the board slide deck on the recommended capital split."* -> Matches Section 4 of `WCGL-AMP-2028-04` and the author's deliverable declarations. Zero departures.
2. **Margin robustness**:
   - `W1_Feeder`: Base BCR `1.818` (valid-route spread `1.681 to 1.890`, width `0.209`); headroom is `+0.568` above `1.25` (`2.72x` spread) and `+0.432` below `2.25` (`2.07x` spread). Robust, not thin.
   - `W2_Substation`: Base BCR `1.627` (valid-route spread `1.569 to 1.715`, width `0.146`); headroom is `+0.377` above `1.25` (`2.58x` spread) and `+0.623` below `2.25` (`4.27x` spread). Robust, not thin.
   - `W3_Automation`: Base BCR `1.757` (valid-route spread `1.750 to 1.824` in our run / `1.867` in author's box, width `<= 0.117`); headroom is `+0.507` above `1.25` (`4.33x` spread) and `+0.493` below `2.25` (`4.21x` spread). Robust, not thin.
3. **Reproducibility and seeds**:
   - All three primary estimators (Simultaneous Student-t PML, 20-node Gauss-Hermite Heckman Joint RE Logit MLE, and Robins Sequential ICE OLS) are strictly deterministic.
   - Stochastic valid route FastICA (`logcosh` and `cube`) was verified at three seeds (`0, 42, 999`) and produced identical estimates (`49.46 / 41.71` and `49.89 / 41.33`, BCR `1.824 / 1.825`) to 4+ decimal places.
   - W1 20-block jackknife SE across three random block permutations (`seeds 0, 42, 999`) ranged over `1.17-1.57` Plains / `1.28-1.29` Coastal with identical point estimates (`49.37 / 41.52`) and allocation call.
4. **Data anomalies and file grain**:
   - Every anomaly (1 April 2024 `kWh/kW/seconds` SCADA cutover, legacy `CG2-F*`/`CG2-B*` crosswalk, append-only `bay_load_settlement_revisions.jsonl` grain with 18,166 superseded `PROVISIONAL` rows, 2,800 `PLANNED_MAINTENANCE` tickets, and two out-of-scope market/hydro distractors) has an explicit shipped policy in `CHG-2024-0401-GCNZ` or `WCGL-AMP-2028-04` and zero boundary ambiguity.
5. **Gate B Vocabulary Check**:
   - Every distinctive term in `Final Recommendation` (`Waitaki-Canterbury Grid Lines`, `Base Tranche`, `Contingency Reserve`, `Full Expansion`, `Defer`, `BCR`, `Plains Rural`, `Coastal Mixed`, `Industrial Baseload`, `Suburban Mixed`, `Canterbury Plains`, `Foothills and Coastal`, `Feeder`, `Thermal`, `Reconditioning`, `Fault-Isolation`, `Automation`, `DPP4`, `VoLL`, `WCGL-AMP-2028-04`) appears directly in the shipped governing documents (`wcgl_amp_fy2029_capital_standard.pdf`, `scada_cutover_notice_fy2024.txt`, and `wcgl_fy2029_workstream_parameters.xlsx`).

---

## Optional Non-Blocking Notes (`improve` only, not `must_fix`)

- None required for `APPROVE`. If the author ever revises `submission.md` for polish, noting the block ordering convention for the 20-block W2 bay jackknife and aligning the W1 switching-log linkage t-statistic df convention (`n-2` df `+28.6 / +28.3` vs absorbed-FE df `+28.25 / +27.93`) would make secondary diagnostic reproduction exact down to the second decimal as well.
