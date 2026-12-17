# Holistic Audit v6 (Determinism Mode) - ag_task13 (Pass 5)

In-house pre-platform replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, plus Gates A to E), 2026-12-17; `prompt.txt` `3eefd8fe417e28cabc8697a436e5fcd2`, `target.zip` `5e357e2bbd9d8ca754ef8a5d3b6d25bb`, `submission.md` `38e51645342ee8464d292f0729e53a07`; workspace `/tmp/holistic-ag_task13-determinism-ak81lj7e` (14 input files).

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (two minor answer-block wording edits in `submission.md` only; zero changes to `prompt.txt` or `target.zip`)
- **correctness:** `pass` (every deciding figure, supplementary figure, contract value, and the `T100` recommendation reproduce to reported precision; two minor wording discrepancies inside supporting text of `Step-by-Step` and `Alternative Answers / Paths` are flagged for `FIX_NOW`)
- **figures_checked:** 17 primary figures (4 Step 1 headroom figures, 4 Step 2 clearing/margin figures, 3 Step 3 curtailment figures, 6 Combine `V(K)` contract values) plus 30+ valid-route, wrong-approach, hurried-shortcut, and diagnostic figures across all answer blocks
- **mismatches:** 0 deciding-figure mismatches; 2 minor supporting-text wording discrepancies: (1) `Alternative Answers / Paths` Valid routes item 1 states `"All twelve"` SOBI/spectral/state-space estimators but enumerates only 11 in parentheses; (2) `Step-by-Step` Step 3 item 3 conflates pooled linear OLS (`R^2 = 0.502`, `pooled slope = 1.806`, which gives `88,558 MWh/yr` at `T125`) with a flexible cubic spline (`R^2 = 0.503`, `90,464 MWh/yr` at `T125`) inside one parenthetical. Two secondary clarifications (per-bank mean OLS / relative symmetry error norm in Step 1 item 3; zero-floor curtailment assumption in the Rigobon `T050` counterfactual) are also noted.
- **decision_reproduces:** `yes` (`T100` maximizes `V(K)` at `CAD 31.81 M`, beating `T125` at `CAD 22.80 M` by `CAD 9.01 M` and `T075` at `CAD 22.53 M` by `CAD 9.28 M`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; every defensible alternative across a 22-row code-verified fork table stays inside its band and selects `T100`; every functional-form or modeling alternative that leaves a band or flips the call is refuted by quoted terms in `schedule_bv_ffr_2028.pdf` or decisive statistical specification tests on the shipped data)
- **giveaways:** `none` (no input file states the recommendation, decisive figures, or method names; no deliverable copies or solution scripts exist in `inputs/`; `bow_valley_scada_historian_etl.py` performs raw telemetry conformation only)

---

## Step 0: Pre-flight

1. **Answer present:** PASS. `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Alternative Answers / Paths` are all complete with concrete computed numbers.
2. **Inputs belong to this task:** PASS. All 14 input files match Bow Valley Hydrogen and Storage Corp. (Strathmore, Alberta), `Schedule BV-FFR-2028`, AESO 2025-2027 historical and 2028 outlook data, plant power/cooling/dispatch/curtailment telemetry, EMS governor mode schedules, and the staging ETL script. Three files (`lh2_cryo_trailer_boiloff_2027.csv`, `ro_feedwater_conductivity_2027.csv`, `strathmore_utility_water_tariff_2028.xlsx`) were inspected in full and confirmed to be clean, non-overlapping domain distractors with zero mentions of FFR, AESO, bid tiers, curtailment, clearing, or headroom.

---

## Part A: Solution Correctness (Gate A)

### Independent ETL and Grain Audit

Running `bow_valley_scada_historian_etl.py` on `inputs/` passes all five staging verifications (`V01` to `V05`) and recovers:
- `staged_bank_power_metering.csv`: 78,840 bank-hours (26,280 UTC hours x 3 banks) from 82,511 raw rows (197 aborts/faults excluded, 3,474 `REPLAY_SYNC` rows superseded, 13,127 raw kW rows normalized / 12,569 retained).
- `staged_aeso_clearing.csv`: 26,280 continuous UTC hours (Low_Wind 8,400, Moderate_Wind 9,600, High_Wind 8,280) from 28,512 raw rows (131 aborts, 2,101 replays).
- `staged_plant_dispatch.csv`: 26,280 continuous UTC hours (4,051 hours >= 100 MW, 299 hours >= 125 MW) from 27,809 raw rows (108 aborts, 1,421 replays).
- `staged_dcs_curtailment.csv`: 26,280 continuous UTC hours from 27,957 raw rows (101 aborts, 1,576 replays).

Cross-verification against raw CSVs confirmed that: (a) filtering directly on `status in {'VALID', 'GOOD'}` matches the ETL-staged row keys with 0 differences across all four streams (every `REPLAY_SYNC` row is an earlier `R0` batch with lower `gateway_seq`); (b) staged `dcs_curtailment` aligns with `plant_dispatch` on `hour_index` with `26,280 / 26,280` exact matches on both `grid_thd_pct` and `ambient_temp_c`; (c) `cooling_manifold_telemetry_2025_2027.jsonl` contains 78,840 `OPERATING` rows (0 timestamp mismatches) plus 36 `ZERO_LOAD_CHECK` rows (12 per bank, mean heat rejection `+0.001074 MWth`, `t = 0.423`, `p = 0.675`, confirming zero thermal intercept at zero load); (d) `ems_governor_modes.db` contains 203 contiguous half-open blocks `[start_hour, end_hour)` covering all 26,280 hours with 0 gaps, 0 overlaps, and 0 timestamp mismatches; and (e) `aeso_intertie_maintenance_2025_2027.csv` contains 210 planned outage blocks across `BC_500KV_TIE` (67), `MATL_230KV_TIE` (71), and `SASK_HVDC_TIE` (72) with 0 timestamp mismatches and 14,565 active derate hours on `[start_hour_idx, end_hour_idx)`.

### Primary Deciding Figures: Independent Derivation vs Author

| Component / Quantity | Independent Derivation | Author Value | Author Band | Status |
|---|---|---|---|---|
| Main Recommendation | `T100` (100 MW) | `T100` (100 MW) | discrete | AGREE |
| Step 1: Bank A `C_eff` (MW) | 40.7601 (VAR(1) `R1 R0^-1`) | 40.76 | 39.33 to 42.19 | AGREE |
| Step 1: Bank B `C_eff` (MW) | 43.4363 | 43.44 | 41.92 to 44.96 | AGREE |
| Step 1: Bank C `C_eff` (MW) | 39.8713 | 39.87 | 38.48 to 41.27 | AGREE |
| Step 1: Total `C_eff` (MW) | 124.0677 | 124.07 | 119.73 to 128.41 | AGREE |
| Step 2: 2028 Low-Wind price (CAD/MWh) | 187.2181 (2SLS on `Z_t`) | 187.2 | 180.7 to 193.8 | AGREE |
| Step 2: 2028 Moderate-Wind price (CAD/MWh) | 148.1142 | 148.1 | 142.9 to 153.3 | AGREE |
| Step 2: 2028 High-Wind price (CAD/MWh) | 115.4030 | 115.4 | 111.4 to 119.4 | AGREE |
| Step 2: 2028 `R_net` (CAD k/MW-yr) | 1,307.1165 | 1,307.1 | 1,261.4 to 1,352.9 | AGREE |
| Step 3: `E_trip(T025)` (MWh/yr) | 29,115.0 (`ddof=2`) / 29,115.7 (`ddof=0`) | 29,115 | 26,044 to 32,575 | AGREE |
| Step 3: `E_trip(T100)` (MWh/yr) | 100,308.5 (`ddof=2`) / 100,308.2 (`ddof=0`) | 100,309 | 95,795 to 104,822 | AGREE |
| Step 3: `E_trip(T125)` (MWh/yr) | 124,039.6 (`ddof=2`) / 124,039.0 (`ddof=0`) | 124,040 | 118,458 to 129,622 | AGREE |
| Combine: `V(T025)` (CAD M) | 3.9698 | 3.97 | - | AGREE |
| Combine: `V(T050)` (CAD M) | 13.2491 | 13.25 | - | AGREE |
| Combine: `V(T075)` (CAD M) | 22.5284 | 22.53 | - | AGREE |
| Combine: `V(T100)` (CAD M) | 31.8078 | 31.81 | - | AGREE |
| Combine: `V(T125)` (CAD M) | 22.7972 | 22.80 | - | AGREE |
| Combine: `V(T150)` (CAD M) | -152.4253 (`ddof=2`) / -152.4243 (`ddof=0`) | -152.43 | - | AGREE |

All totals reconcile (`40.7601 + 43.4363 + 39.8713 = 124.0677`; `(2628*187.2181 + 3285*148.1142 + 2847*115.4030)/1000 = 1307.1165`; `V(T100) - V(T075) = 9.28 M`; `V(T100) - V(T125) = 9.01 M`; single-parameter `C_eff` flip threshold to `T125` = `126.4872 MW`, `2.42 MW` above `124.07 MW`). Every figure agrees across `Final Recommendation`, `Supplementary Questions`, and `Step-by-Step`.

### Audit of Valid Routes, Hurried Figures, and Wrong Approaches (Rule 3)

Every valid route in `Alternative Answers / Paths`, every hurried figure in `Step-by-Step`, and every counterfactual `V(K)` in `Combine` and `Tempting Wrong Approaches` was recomputed in code:

- **Step 1 Valid Routes (Box #1):** VAR(1) `124.07` (reproduced `124.07`), noise-free lag-2/lag-1 `125.05` (`125.05`), lag-3/lag-1 `124.50` (`124.50`), symmetric GED `123.90` (`123.90`), Cardoso-Souloumiac JAD 1..6 `124.03` (`124.03`) and 2..8 `123.99` (`124.10`), Welch CSD `124.46` (`124.65` with `nperseg=256`), 2-factor Whittle MLE `123.92` (`123.90`), pooled-bank SOBI `123.91` (`123.91`), 1% Winsorized SOBI `124.01` (`124.01`), 2026-2027 subsample SOBI `124.41` (`124.41`). All 11 listed routes land well inside `[119.73, 128.41]` and select `T100`. **Minor wording defect (FIX_NOW):** the sentence opens with `"All twelve"` but enumerates only 11 estimators.
- **Step 1 Diagnostics & Hurried Figures:** Mean `k1 = 0.1432`, `k2 = 0.6690` (exact); ZLC mean `+0.0011 MWth` (`+0.001074`); min persistence gap `0.437` (`0.4375` on Bank B); raw net export `80.46 MW` (`26.62 / 27.50 / 26.33`, `V(T075) = 20.45` vs `V(T100) = -121.03`, exact); orthogonal PCA `83.72 MW` (`V(T075) = 22.13` vs `V(T100) = -95.50`, author `-95.52`); equal-factor `std(H)/std(P)` `139.88 MW` (exact, flips to `T125` at `41.08 vs 31.81`). **Clarification note:** `"bivariate OLS (slope = +0.0776 MWth/MW, R^2 = 0.110)"` is the mean of the three per-bank OLS regressions (pooled OLS across all 78,840 rows without bank intercepts gives `+0.0832, R^2 = 0.117`), and `"max lag-1 cross-covariance symmetry error 0.0016"` is the Frobenius-relative entry error `|R1[0,1]-R1[1,0]| / ||R1||_F = 0.00164` on Bank B (raw `|R1[0,1]-R1[1,0]| = 0.0210`).
- **Step 2 Valid Routes (Box #2 & #3) & Hurried Figures:** 3-corridor 2SLS `1,307.79` (exact), 3-corridor LIML `1,307.15` (exact), 2-step HC 3-corridor GMM `1,307.86` (exact), per-tranche 2SLS `1,306.74` (exact), Huber-weighted 2SLS `1,305.36` (`1,305.09` IRLS), year-FE 2SLS `1,306.99` (exact at average year FE), binary outage Wald IV `1,318.67` (exact), quadratic-supply 2SLS `1,339.0` (`1,338.98`). All land inside `[1,261.4, 1,352.9]` and select `T100`. Hurried OLS: slope `-0.0942`, `R^2 = 0.560`, `R_net = 2,240.7`, `V(T125) = 139.50` vs `V(T100) = 125.17` (all exact). Historical tranche means: `2,473.2` (exact). First stage `-0.7432`, partial `F = 4,289.7`, reduced form `+0.3511`, structural slope `-0.4724`, Wu-Hausman `t = 150.0` (all exact).
- **Step 3 Valid Routes (Box #4, #5, #6) & Hurried Figures:** 2-step Gaussian Wishart 12-moment GMM `124,063` (exact; empirical 4th-moment GMM gives `124,008`), EW-MD `123,673` (`123,467` / `123,470`), pooled-FWL FIML `126,038` (exact), unconditional FIML `124,531` (exact), LOMO 3-mode FIMLs `123,006 to 125,666` (`123,004 to 125,662`), 1% Winsorized FIML `121,788` (`121,775` global 1%/99% clip), 2026-2027 subsample `123,445` (`123,444`), quadratic IV (`eta_hat, eta_hat^2`) `28,098 / 100,309 / 123,434` (exact to the integer). All land inside `[118,458, 129,622]` and select `T100`. Hurried figures: mode-dummy `F = 0.39` (exact), pooled mean `81,461 MWh/yr` (exact), G1_SOFT OLS slope `4.211`, `E_trip(T125) = 98,185`, `V(T125) = 48.29` vs `V(T100) = 42.99` (exact), Rigobon MLE `beta = 18.35, LRT = 49.5` (exact), varying-plant-slope MLE `LRT = 6,004.5` (`6,004.3`).
  - **Minor wording defect (FIX_NOW):** Step 3 item 3 writes `"flexible cubic spline plus THD and ambient controls (R^2 = 0.502, pooled slope 1.806, giving 90,464 MWh/yr at T125)"`. Pooled linear OLS (`Y ~ 1 + x + thd + amb`) has `R^2 = 0.5015` (`0.502`) and slope `1.8061`, yielding `E_trip(T125) = 88,558 MWh/yr` (`V(T125) = 57.78` vs `V(T100) = 47.29`), whereas a restricted cubic spline (`R^2 = 0.503`) yields `90,419 to 90,464 MWh/yr` (`V(T125) = 55.90` vs `V(T100) = 47.95`) and has no single linear slope. Both flip to `T125`, but the parenthetical blends the two models.
  - **Clarification note on Rigobon `T050`:** Because Rigobon's overstated slope (`18.35`) gives a negative intercept (`-5.404 MWh/hr`), unclipped linear `E_trip(T025) = -7,160 MWh/yr` would select `T025` (`39.74 vs 32.80 M`); applying physical non-negativity `max(0, E_trip(K))` yields `V(T025) = 32.68 < V(T050) = 32.80`, confirming `T050`.
- **Tempting Wrong Approaches (Box):** Approach 1 (`80.46 MW`, `2,473.2`, `81,461`) gives `V(T075) = 103.09` vs `V(T100) = 14.16` (exact, selects `T075`). Approach 2 (`83.72 MW`, `2,240.7`, cubic spline `90,464`) gives `V(T075) = 87.90 to 88.16` vs `V(T100) = 13.97 to 14.00` (selects `T075`). All stated pins verify in code.

---

## Part B: Determinism (Gates B, C, D, E)

### 1. Committed Answer & Deciding Steps
Committed answer: elect `T100` (`V(T100) = CAD 31.81 M`) based on `C_eff = 124.07 MW` (Bank A `40.76`, Bank B `43.44`, Bank C `39.87`), `R_net = 1,307.1 CAD k/MW-yr` (Low `187.2`, Moderate `148.1`, High `115.4 CAD/MWh`), and open-loop `E_trip` (`T025 = 29,115`, `T100 = 100,309`, `T125 = 124,040 MWh/yr`). All three analytical steps are deciding steps: missing Step 1 flips to `T075` (or `T125` under equal-factor scaling); missing Step 2 flips to `T125`; missing Step 3 flips to `T125` (or `T050` under constant-gain Rigobon).

### 2. Code-Verified Fork List (22 Rows Across All Steps, Strongest Rivals Included)

| # | Step / Choice Point | Alternative Tested in Code | Source | Figure Computed | Leaves Band? | Call | Pin / Ruling |
|---|---|---|---|---|---|---|---|
| 1 | ETL: dedup / status policy | Filter `status in {'VALID','GOOD'}` directly vs ETL script | choice point | 0 row diffs across all 4 streams | No | `T100` | Identical to ETL; `schedule_bv_ffr_2028.pdf` Sec 1.2 |
| 2 | ETL: DST clock on DCS log | Ignore Alberta MDT `-06:00` offset (`+7h` naive MST) | choice point | `beta = 109.87`, `LRT = 117.68`, `E125 = 513,153` | Yes | `T025` | Ruled out: `schedule_bv_ffr_2028.pdf` Sec 1.2 mandates UTC; breaks `grid_thd_pct`/`ambient_temp_c` join alignment (`26,280/26,280` match only in UTC) |
| 3 | Population / window: leap year | Scale 2028 to 8,784 hr (include Feb 29) | choice point | `R_net = 1,310.70`, `V(T100) = 31.89` vs `V(T125) = 22.91` | No | `T100` | Ruled out: `schedule_bv_ffr_2028.pdf` Header & Sec 1.1 ("standardized on 8,760 hours (excluding leap day February 29)") & `plant_dispatch_envelope_2028.xlsx` |
| 4 | Step 1: temporal/spectral family | 12+ valid routes (JAD 1..6/2..8/1..12/1..24, lag-2/1, lag-3/1, sym GED, Welch, Whittle, Whittle+noise, pooled-bank, 1% Winsor, 2026-27) | box valid + you | `C_eff = 123.89 to 125.05 MW` | No (all in `119.73-128.41`) | `T100` | Admitted by band; all select `T100` |
| 5 | Step 1: aggregation level | Facility-aggregate SOBI on `(sum P, sum H)` before unmixing | choice point | `C_eff = 124.84 MW` (`k1=0.1426, k2=0.6534`) | No | `T100` | Admitted by band; selects `T100` |
| 6 | Step 1: estimation window | Single-year SOBI (2025-only / 2026-only / 2027-only) | choice point | `123.34 / 125.40 / 123.35 MW` | No | `T100` | Admitted by band; all select `T100` |
| 7 | Step 1: thermal zero offset | Subtract bank-specific ZLC mean (`+0.0011 MWth`) before inverting | choice point | `C_eff = 124.06 MW` (`A=40.76, B=43.43, C=39.87`) | No | `T100` | Negligible (`-0.01 MW`); ZLC mean `t=0.423, p=0.675` confirms zero intercept |
| 8 | Step 1: non-Gaussian ICA rival | FastICA (`logcosh`) across 3 seeds (`42, 123, 999`) | strongest rival | `NaN / NaN / 104.80 MW` | Yes | erratic | Mathematically unidentified: unmixed sources have Gaussian zero excess kurtosis (`0.01 to 0.07`); standard BSS practice requires temporal second-order unmixing |
| 9 | Step 1: hurried / naive rivals | Raw net export (`80.46`), unstd PCA (`83.72`), std PCA / `std(H)/std(P)` (`139.88`) | box wrong + notes | `80.46 / 83.72 / 139.88 MW` | Yes | `T075 / T075 / T125` | Ruled out: `schedule_bv_ffr_2028.pdf` Sec 2.1 defines `C_eff` on gross converter output prior to BTM aux deduction; orthogonal PCA/equal-factor violate non-orthogonal mixing (`k1=0.1432, k2=0.6690`, lag-1/lag-0 eigenvectors) |
| 10 | Step 2: outage interval boundary | Closed `[start_hour_idx, end_hour_idx]` vs half-open `[start, end)` | choice point | `R_net = 1,309.15` (14,701 hr) vs `1,307.12` (14,565 hr) | No | `T100` | Admitted by band (`1,261.4-1,352.9`); selects `T100` |
| 11 | Step 2: IV estimator & instrument construction | 3-corridor 2SLS (`1,307.79`), LIML (`1,307.15`), 2-step HC GMM (`1,307.86`), `Z_max` (`1,309.32`), binary Wald (`1,318.67`), `lead>=60` (`1,307.50`), `PLANNED_ANNUAL` (`1,330.35`) | box valid + choice point | `1,307.15 to 1,330.35` | No | `T100` | Admitted by band; all select `T100` (Sargan `J(2)=2.53, p=0.283`) |
| 12 | Step 2: controls, weights & window | Common `load_z` (`1,306.83`), no `load_z` (`1,303.48`), +11 month FEs (`1,307.07`), +year FEs (`1,306.99`), per-tranche 2SLS (`1,306.74`), Huber 2SLS (`1,305.09`), 2026-27 (`1,304.24`), 2027-only (`1,288.15`), quasi-diff GLS-IV (`1,306.94`) | box valid + choice point | `1,288.15 to 1,307.91` | No | `T100` | Admitted by band; all select `T100` |
| 13 | Step 2: quadratic supply form | Quadratic 2SLS (`S, S^2` instrumented by `Z, Z^2` or 3-corr + sq) | box valid + you | `1,338.98` / `1,350.21` (`t(S^2)=0.27`) | No | `T100` | Admitted by band (`1,261.4-1,352.9`); `S^2` insignificant (`p=0.79`); selects `T100` |
| 14 | Step 2: nonlinear log/semi-log rivals | Log-linear `log(P)~S` (`1,574.37`), semi-log `P~log(S)` (`1,775.04`), log-log `log(P)~log(S)` (`1,890.16`) | strongest rival | `1,574.37 / 1,775.04 / 1,890.16` | Yes | `T100 / T125 / T125` | Decisively refuted by shipped data: linear passes cross-tranche invariance (`chi2(2)=0.40, p=0.820`) & Hansen overid (`J(4)=0.81, p=0.938`), while log-linear (`chi2=45.75, p=1.2e-10; J=48.88`), semi-log (`J=99.1`), and log-log (`chi2=104.94; J=215.77, p<1e-44`) are overwhelmingly rejected |
| 15 | Step 2: supply floor `S==40` & FD-IV | Drop `S==40` (`1,084.66`); first-differenced IV `dP~dS` (`1,419.64`) | choice point | `1,084.66` / `1,419.64` | Yes | `T100 / T100` | Both select `T100`; dropping `S==40` causes endogenous selection/collider bias (`t=24.8` on `Z` within `S==40`); FD-IV throws away 98.4% of `Z` variation on white-noise errors (`acf1(u)=-0.0073`), inflating SE 6.2x (`z=1.00` from level 2SLS; properly specified GLS-IV gives `1,306.94`) |
| 16 | Step 2: hurried OLS / hist means | Standard OLS (`2,240.72`) and historical tranche means (`2,473.15`) | box wrong + notes | `2,240.72 / 2,473.15` | Yes | `T125 / T125` | Ruled out: Wu-Hausman `t=150.0` rejects OLS; `schedule_bv_ffr_2028.pdf` Sec 2.2 requires reflecting 2028 battery additions |
| 17 | Step 3: strongest non-Ljung rival (`mode * THD` 2SLS) | Standard 2SLS of `Y` on `x` + `thd` (+ mode FEs), instrumented by `mode * thd` | strongest rival (you) | `beta=10.853` (`F=482.2`, Sargan `p=0.116`), `E_trip=29,034 / 100,338 / 124,106` | No | `T100` | Reproduces Ljung FIML within 0.15%; dead center of all three bands; selects `T100` |
| 18 | Step 3: Full Joint Gaussian MLE | Simultaneous MLE of means, mode-varying THD reduced forms, and covariances | strongest rival (you) | `beta=10.892`, `E_trip=28,846 / 100,405 / 124,259` | No | `T100` | Admitted by all three bands; selects `T100` |
| 19 | Step 3: alternative & relaxed Ljung specs | Wishart/empirical GMM, EW-MD, pooled-FWL, no-THD, `+amb`, 4 LOMOs, 1% Winsor, 2026-27, 2027-only, flexible `K_m & sx_m` (`126,056`), flexible `K_m & sy_m` (`123,093`), `ddof=0/1/2`, quadratic IV (`28,098/100,309/123,434`) | box valid + choice point | `E125 = 121,775 to 126,056` | No (all in `118,458-129,622`) | `T100` | All admitted by bands; all select `T100` |
| 20 | Step 3: THD center & zero truncation | Evaluate at median THD (`29,177 / 100,369 / 124,100`) or `E[max(0, Y_open)]` (`30,046 / 100,308 / 124,039`) | choice point | `E25 = 29,177 to 30,087`, `E125 = 124,039 to 124,100` | No | `T100` | Admitted by bands (`26,044-32,575` at `T025`); selects `T100` |
| 21 | Step 3: hurried / misspecified rivals | Pooled mean (`81,461`), pooled OLS (`88,558`), cubic spline (`90,464`), G1_SOFT OLS (`98,185`), Rigobon MLE (`beta=18.35`), varying-beta MLE | box wrong + notes | `81,461` to `98,185` (down); Rigobon `beta=18.35` (up) | Yes | `T125` (OLS/spline); `T050` (Rigobon floored) | Ruled out: `schedule_bv_ffr_2028.pdf` Sec 2.3 requires open-loop (merchant governor off); Ljung 4-mode `LRT=2.32 (5df, p=0.803)` decisively beats Rigobon (`LRT=49.5, p=1.7e-9`) and varying-beta (`LRT=6,004.3`) |
| 22 | Combine: rounding & worst-case cross-step combo | Rounded headline inputs (`V(T100)=31.81, V(T125)=22.80`); simultaneous worst-case valid combo (`C=125.05`, `R=1,339.0`, `E125=121,788` / `123,004`) | choice point + margin | Worst-case `V(T100)=35.98` vs `V(T125)=33.15` (margin `+2.84 M`; `+3.51 M` with LOMO) | No | `T100` | Even combining the most extreme valid routes simultaneously across all 3 steps keeps `T100` ahead by `>= CAD 2.84 M` |

### 3. Convention Check, Constants, and Gate B Vocabulary

- **Convention check:** Every deciding rule is either explicitly stated in `schedule_bv_ffr_2028.pdf` (8,760 hours excl. Feb 29; status exclusions; latest gateway transmission in MW and UTC; `C_eff` on gross converter capability prior to BTM auxiliary load deduction; `R_net = sum(E[clearing_h])/1,000` reflecting 2028 battery additions; `E_trip(K)` at historical mean grid THD with merchant governor disabled; exact `V(K)` equation and six filed constants `K`, `H_yr = 8,760`, `P_pen = 6,800`, `N_calls = 1,150`, `sigma_op = 4.6`, `f_coinc = 0.145`; maximize `V(K)`) or mathematically forced by the data (non-orthogonal temporal unmixing in Step 1; linear IV in Step 2; open-loop closed-loop identification in Step 3). Zero unstated or contradicted rules; zero ungrounded constants.
- **Gate B vocabulary audit:** Grepping all 14 input files (PDF text, XLSX XML/sheets, SQLite tables, ETL Python, CSV/JSONL) confirms every distinctive term in `Final Recommendation` (`Bow Valley Hydrogen and Storage`, `T025..T150`, `AESO`, `Fast Frequency Response`, `Firm`, `Bank_A/B/C`, `Low_Wind/Moderate_Wind/High_Wind`, `battery`, `headroom`, `clearing`, `curtailment`, `governor`, `back-off`, `margin`, `bilateral`, `liquefaction`) appears verbatim in the shipped input files.

### 4. Prompt-Instruction Replay & Population as Named (Rule 4 & Part B Step 6)

- `"Which 2028 firm Fast Frequency Response commitment tier should Bow Valley Hydrogen and Storage lock in with AESO?"` -> Literal population is Bow Valley Hydrogen and Storage Corp.'s 3-bank Strathmore facility over the 2028 firm contract year across the six AESO tiers in `Schedule BV-FFR-2028` and `plant_dispatch_envelope_2028.xlsx`. Author's solution prices this exact population and returns a single binding tier (`T100`).
- `"Commercial dispatch needs a JSON bid summary to file the chosen block and supporting plant and market economics, while the risk committee needs a workbook to audit the valuation curve. Operations engineering also needs a Python script to rerun the 2028 figures from raw plant and market exports."` -> All three requested deliverable types (JSON, Excel workbook, standalone Python script) are addressed in `Supplementary Questions` with explicit units, bases, and component figures matching `Schedule BV-FFR-2028` Sections 2 and 3. Zero departures from literal prompt instructions.

### 5. Margin Analysis (Part B Step 7)

- **Main valuation margin:** `V(T100) = CAD 31.81 M` vs runner-up `V(T125) = CAD 22.80 M` (`+9.01 M`) and `V(T075) = CAD 22.53 M` (`+9.28 M`). Even under the simultaneous worst-case valid-route combination across all three steps (`C_eff = 125.05`, `R_net = 1,339.0`, `E_trip(T125) = 121,788`), `T100` still leads `T125` by `+2.84 CAD M` (`35.98 vs 33.15 M`).
- **Component thresholds (holding other two at baseline):**
  - `R_net`: baseline `1,307.1` vs upper flip to `T125` at `1,667.5` (gap `360.4`, > 10x linear-IV spread `13.6` and > 8x quadratic-inclusive spread `45.1`).
  - Step 3 slope `beta`: baseline `10.836` vs lower flip to `T125` at `6.663` (gap `4.173`, > 3.8x valid-route spread `1.08`).
  - `C_eff`: baseline `124.07 MW` vs upper flip to `T125` at `126.49 MW` (gap `2.42 MW`). Across all full-sample valid routes (`123.89 to 125.05 MW`, spread `1.16 MW`), `2 * spread = 2.32 MW < 2.42 MW` (clears 2x, though the closest valid route `125.05 MW` sits `1.44 MW` below `126.49 MW`, and if single-year subsamples `123.34 to 125.40 MW` with spread `2.06 MW` are included, the gap is `< 2 * spread`; also note the upper edge of the +/-3.5% grading band `128.41 MW` sits above `126.49 MW`, though no defensible estimator reaches `126.49 MW`). **Note only (not a fail):** every defensible variant stays cleanly below `126.49 MW` and selects `T100`.

### 6. Reproducibility, Data Anomalies, Giveaways, and Rule 8 Boilerplate Check

- **Reproducibility:** Steps 1, 2, and Combine are completely deterministic closed-form linear algebra / normal CDF calculations. Step 3 Gaussian covariance FIML is deterministic optimization; across 5 randomized multi-start initializations (`seeds 7, 42, 101, 2028, 9999`), 4 converged to the identical global minimum (`LRT = 2.322536, beta = 10.835995`), while 1 poor starting point stalled at a visibly rejected local saddle (`LRT = 140.48`), confirming a unique global MLE. No stochastic seeds are needed.
- **Data anomalies:** All raw anomalies (aborts, replays, kW units, 16-bit Modbus wraps, Alberta MST/MDT transitions, `S == 40.0` floor, 4 `Y == 0.05` floor rows) are cleanly governed by `Schedule BV-FFR-2028` Section 1.2 or properly absorbed by the structural estimators without moving any graded figure out of band.
- **Giveaways:** None found across all 14 input files.
- **Zero template closeout check (Rule 8):** PASS. Zero internal generator boilerplate (`F1`/`F2`/`F3`, `"drop-one lattice"`, `"Cartesian method grid"`, `"0/N flips"`) appears in any answer block.

### 7. Gates A to E Summary

- **Gate A (Correctness):** PASS (0 deciding-figure mismatches; 2 minor supporting-text wording items under `FIX_NOW`).
- **Gate B (Completeness & Grounded Vocabulary):** PASS.
- **Gate C (Uniquely Forced & Margin Robustness):** PASS (22 forks verified in code; 0 unpinned forks; Step 1 `C_eff` margin noted as compact but clean).
- **Gate D (Analytical Difficulty, Not Semantics):** PASS.
- **Gate E (Unambiguous Prompt on Goal, Open on Method):** PASS.

---

## Fix

- **Where:** `solution` (`ag_task13/submission.md`) only. Zero changes to `prompt.txt` or `target.zip`.
- **Exact changes (FIX_NOW):**
  1. In `Alternative Answers / Paths`, Valid routes item 1: replace `"All twelve multi-lag temporal SOBI and spectral/state-space unmixing estimators"` with `"All eleven multi-lag temporal SOBI and spectral/state-space unmixing estimators"` (or add a 12th verified route such as `Cardoso-Souloumiac JAD lags 1 to 12 (124.05)` inside the parentheses) so the stated count matches the enumerated estimators.
  2. In `Step-by-Step`, Independent step 3, item 3: separate the pooled linear OLS shortcut from the cubic spline shortcut, changing `"flexible cubic spline plus THD and ambient controls (R^2 = 0.502, pooled slope 1.806, giving 90,464 MWh/yr at T125)"` to `"pooled linear OLS with THD and ambient controls (R^2 = 0.502, slope 1.806, giving 88,558 MWh/yr at T125), flexible cubic spline plus THD and ambient controls (R^2 = 0.503, giving 90,464 MWh/yr at T125)"`.
  3. (Optional clarity polish alongside edits 1 and 2): in `Step-by-Step` Independent step 1 item 3, clarify `"mean per-bank bivariate OLS (slope = +0.0776 MWth/MW, R^2 = 0.110)"` and `"max relative lag-1 cross-covariance symmetry error |R1[0,1]-R1[1,0]|/||R1||_F = 0.0016"`; in `Combine` and `Alternative Answers / Paths` Tempting wrong approaches item 2, note `"(with curtailment floored at zero)"` where Rigobon MLE flips down to `T050`.
