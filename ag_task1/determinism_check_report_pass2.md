# Determinism Check Report (Pass 2): `ag_task1`

## Summary Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (solution-only band update; zero changes to `prompt.txt` or `target.zip`, no data rebuild required)
- **Correctness:** `PASS` (all committed figures reproduce to reported precision; zero author errors)
- **Figures checked:** 58 deciding figures (6-book tier call, 6 book reserves with 4 components each, 3 critical components, 3 pool totals, 12 honest bands, 2027 peak encumbrance/headroom, plus shortcut routes, ablations, and F1/F2/F3 falsification checks)
- **Mismatches:** 0 arithmetic or data-conformance errors; 1 minor point-estimate difference on S1 (`p = 2.650` profile grid `C1 = 278.08 M` vs continuous global SSE minimum `p = 2.712` `C1 = 278.56 M`, `dAIC = +1.2`, `Vuong z = -0.51`, statistically indistinguishable and well inside the stated band)
- **Decision reproduces:** `YES` (0 tier flips across 40+ single-module rivals, 45 multi-module combinations, and all sampling CIs; minimum book margin to nearest policy threshold is CHF 9.57 M)
- **Determinism:** `PINNED` on `prompt.txt` and `target.zip` (all policy rules, constants, dates, weights, and formulas are filed verbatim in Policy LCT-LR-2027 and `clearing_schedule_2027.xlsx`); 1 narrow band defect in `submission.md` on `C1` (`[277.54, 279.33]`, width `1.79 M`), which excludes all four standard 95% parameter-uncertainty CIs for `C1` (`[277.24, 279.61]` iid, `[277.08, 279.57]` day-cluster sandwich, `[276.79, 279.68]` free-`p_b` residual bootstrap, `[276.91, 280.05]` day-pairs bootstrap)
- **Unpinned forks:** `0` policy or task-level forks; `1` solution-side band-width issue on `C1` (11 of 12 stated bands cover both unrefuted honest models and full joint 95% sampling CIs)
- **Giveaway check:** `PASS` (0 decisive figures or recommendations in any PDF/XLSX; 0 method/stump/benchmark leak terms in any PDF/XLSX or CSV header; 100% of distinctive recommendation vocabulary grounded in shipped policy and schedules)

## Manifest MD5s

From `/tmp/holistic-ag_task1-determinism-40qg2bk7/manifest.json` (`mode: determinism`, `created: 2026-12-05T01:05:49`, `input_files: 19`):

| File | MD5 |
|---|---|
| `prompt.txt` | `56c2a62ef992f6ac8745b39ed18470a5` |
| `target.zip` | `0b60fc0b44be997ada4b8349954eefdc` |
| `submission.md` | `95d7083425626cc0226911d9a16d42aa` |

---

## Step 0: Pre-Flight

1. **Golden present:** `PASS`. Final Recommendation, Supplementary Questions (3 numbered entries), Critical Components (C1 to C3), and Step-by-Step Solution (Steps 1 to 5) are all populated with explicit computed figures.
2. **Inputs belong to this task:** `PASS`. All 19 files inside `/tmp/holistic-ag_task1-determinism-40qg2bk7/inputs/` match Limmat Clearing & Treasury AG, Policy LCT-LR-2027 (as-of 2027-01-12), the six clearing books (`NORD-EQ`, `ALPEN-IR`, `RHEIN-FX`, `SUD-CR`, `JURA-CM`, `AARE-HY`), the 2026 calibration window (`2026-01-02` to `2026-12-30`), and the 2027 clearing and delivery schedules.

### Pass 2 Policy Pin Verification (`limmat_liquidity_reserve_policy_2027.pdf`)

All three target pins were verified verbatim in the extracted PDF text of `limmat_liquidity_reserve_policy_2027.pdf`:

- **`VOL_SCALE_2027 = 1.18x` basis (Section 2.1, p. 1):** *"Under the 2027 schedule basis, historical hourly variation-margin call and return cash flows scale solely by each book's 2027 notional multiplier (sched_notional_2027), while the 2027 projected market volatility scaling multiplier (1.18x) applies strictly to the daily market volatility index series."*
- **`standing baseline reserve` inclusion (Section 2.3, p. 1):** *"Free cross-margin headroom on any day equals K_pool minus total encumbered collateral reserved for the standing baseline reserve, scheduled exchange deliveries, sovereign auctions, and quarterly IMM rolls."*
- **2026 calibration date range (Section 1.2, p. 1):** *"All historical market, clearing, collateral, and omnibus-pool parameters are calibrated strictly from calendar-year 2026 trading records (252 Swiss/Eurex trading days, 2 January 2026 through 30 December 2026) and evaluated against the 2027 clearing and delivery schedules."*

---

## Part A: Solution Correctness

### A.1 Independent Derivation and Comparison Against Author Values

All 19 files were conformed and analyzed independently in Python (`python3 -I`) prior to checking the Step-by-Step parameters:

- **Register conformance:**
  - `hourly_ccp_calls_2026.csv` (36,288 rows: 9,072 `DD.MM.YYYY` + 27,216 `YYYY-MM-DD`; 12,096 `CHF_K` + 24,192 `CHF_M`; 18 active sub-accounts, 0 retired accounts, 0 unmapped) reconciles against `eod_margin_settlements_2026.csv` (1,512 book-days) to max abs diff `4.99e-6 CHF M`.
  - `collateral_pledge_inventory_2026.csv` filters 331 rows (43 `SUPERSEDED` Q3 drafts removed) to 288 `ACTIVE` `2026-12-31` ISINs (48 per book) whose `projected_mv_2027_chf_m` sums match `clearing_schedule_2027.xlsx` exactly (`866.00 M` total).
  - `entity_guarantee_hierarchy.csv` (247 links; 31 expired `LEGACY_GUARANTEE` links excluded) resolves all 288 active ISINs across 1 to 3 hops (110 at 1-hop, 116 at 2-hop, 62 at 3-hop, 0 cycles, 0 duplicates) to 24 ultimate parents (`ULT-01` to `ULT-24`). Normalized 6-factor betas in `guarantor_factor_betas_2026.csv` have unit norms (`0.9999995` to `1.0000004`) and all book-parent cosines lie in `[0.0849, 0.9865]`.
  - `collateral_allocation_lots_2026.csv` (21,420 rows) sums daily to `240.000000 +/- 7e-6 CHF M` across all 252 trading days. Sweeping all 365 calendar days of 2027 in `exchange_delivery_calendar_2026_2027.csv` yields peak concurrent encumbrance of **CHF 178.00 M** on `2027-09-15` and `2027-09-16` (`WIN-2027-BASE` 38 + `WIN-2027-IMM-Q3` 56 + `WIN-2027-DEL-Q3` 48 + `WIN-2027-AUC-Q3` 36), leaving `H_avail_2027 = 240.00 - 178.00 = CHF 62.00 M`.

- **Comparison of Deciding Figures:**

| Figure | Independent Global NLS (`p=2.712`) | Reproduced Author (`p=2.650`) | Author Value | Author Honest Band | Status |
|---|---:|---:|---:|---|---|
| **C1 Pool Gross Intraday Draw (CHF M)** | 278.56 | 278.08 | 278.08 | 277.54 to 279.33 | Agree (exact at `p=2.650`; global MLE in band) |
| **C2 Pool Stressed Haircut Gap (CHF M)** | 126.26 | 126.26 | 126.26 | 107.66 to 138.36 | Exact agree (`126.2553`) |
| **C3 Schedule-Weighted Offset (%)** | 21.32% | 21.32% | 21.32% | 15.73% to 23.26% | Exact agree (`21.3178%`) |
| **Pool Net Intraday VM Draw (CHF M)** | 222.38 | 221.99 | 221.99 | 216.49 to 238.25 | Agree (exact at `p=2.650`) |
| **Expand-Tier Subtotal (CHF M)** | 227.14 | 226.90 | 226.90 | 213.26 to 240.16 | Agree (exact at `p=2.650`) |
| **Total Pool 2027 Reserve (CHF M)** | 348.64 | 348.25 | 348.25 | 328.25 to 367.41 | Agree (exact at `p=2.650`) |
| **ALPEN-IR** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 34.56 / 19.96% / 27.66 / 51.18 / 78.85 | 34.50 / 19.96% / 27.61 / 51.18 / 78.79 | 34.50 / 19.96% / 27.61 / 51.18 / 78.79 | 70.84 to 83.84 | Expand (exact agree) |
| **JURA-CM** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 62.29 / 8.75% / 56.84 / 17.39 / 74.23 | 62.17 / 8.75% / 56.73 / 17.39 / 74.12 | 62.17 / 8.75% / 56.73 / 17.39 / 74.12 | 70.73 to 80.21 | Expand (exact agree) |
| **NORD-EQ** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 73.83 / 19.67% / 59.31 / 14.75 / 74.06 | 73.75 / 19.67% / 59.24 / 14.75 / 73.99 | 73.75 / 19.67% / 59.24 / 14.75 / 73.99 | 71.33 to 77.87 | Expand (exact agree) |
| **SUD-CR** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 43.40 / 25.92% / 32.15 / 17.46 / 49.61 | 43.32 / 25.92% / 32.09 / 17.46 / 49.55 | 43.32 / 25.92% / 32.09 / 17.46 / 49.55 | 46.86 to 52.26 | Maintain / Renew (exact agree) |
| **RHEIN-FX** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 41.37 / 27.33% / 30.07 / 16.36 / 46.43 | 41.29 / 27.33% / 30.01 / 16.36 / 46.37 | 41.29 / 27.33% / 30.01 / 16.36 / 46.37 | 44.00 to 48.49 | Maintain / Renew (exact agree) |
| **AARE-HY** (`D_gross` / `theta` / `Net_VM` / `H` / `R_b`) | 23.11 / 29.24% / 16.35 / 9.11 / 25.46 | 23.06 / 29.24% / 16.32 / 9.11 / 25.43 | 23.06 / 29.24% / 16.32 / 9.11 / 25.43 | 24.13 to 26.50 | Step Down (exact agree) |

### A.2 Explanation of S1 `p = 2.650` vs `p = 2.712`

Minimizing total SSE across all 3,024 snapshots (11:00 and 15:00 CET) yields continuous global optimum `p = 2.7120` (`SSE = 102.1565`, `C1 = 278.56 M`), whereas the author's profile-NLS reports `p = 2.650` (`SSE = 102.1959`, `C1 = 278.08 M`, which coincides with the 0.05-grid minimum of MAE `0.147027` and 15:00-only SSE minimum). The SSE difference is `0.039%` (`dAIC = +1.2`, `Vuong z = -0.51`, statistically indistinguishable), and every figure under `p = 2.7120` falls cleanly inside the author's stated bands.

### A.3 Internal Consistency and Claimed Shortcut/Ablation Verification

- **Cross-block consistency:** Every figure matches identically across Final Recommendation, Supplementary Answers, Critical Components, and Step-by-Step Solution. All book formulas `Net_VM = D_gross * (1 - theta_eff)` and `R_b = Net_VM + H_stress` hold exactly on unrounded values (0.01 M rounding display difference on column sums).
- **Prose clarification note (non-error):** Final Recommendation writes `CHF 221.99 M in net intraday variation-margin draw (gross intraday draw CHF 278.08 M net of 21.32% schedule-weighted effective omnibus cross-margin offset)`. Note that `278.08 * (1 - 0.2132) = 218.79 M`, whereas `sum_b D_{b,gross}*(1 - theta_b) = 221.99 M` (effective draw-weighted offset `20.17%`). Both `221.99 M` and `21.32%` are individually exact under Policy Sec 2.0 and Sec 2.3; the parenthetical wording is slightly loose and worth clarifying if `submission.md` is edited.
- **Claimed shortcuts and ablations verified in code:**
  - Direct face-value / EOD route: reproduced **CHF 151.42 M** exact (`NORD-EQ 22.84`, `ALPEN-IR 32.32`, `JURA-CM 33.61`, `RHEIN-FX 24.09`, `SUD-CR 24.81`, `AARE-HY 13.76`).
  - Rigorous standard route (`kappa=0` S1 + standalone-issuer OLS S2 + linear-encumbrance S3): reproduced **CHF 193.88 M** exact (`NORD-EQ 42.43`, `ALPEN-IR 35.22`, `JURA-CM 40.62`, `RHEIN-FX 28.96`, `SUD-CR 31.37`, `AARE-HY 15.27`).
  - Single-stump ablations: Drop S1 gives `C1 = 214.17 M` and `NORD-EQ = 57.64 M` (exact); Drop S2 gives `C2 = 57.42 M` and `ALPEN-IR = 45.07 M` vs author `45.06 M` (linear-parent `ALPEN-IR = 48.09 M` exact); Drop S3 gives `C3 = 40.90%` and `JURA-CM = 55.59 M` (exact).
  - Falsification F1 (`V >= q85`, 38 days): validated `0.232`, rigorous `1.795`, EOD `2.856`, snapshot-max `2.257` (all exact to 3 decimals). F2 (`V >= 23.7`, `rho >= 0.7`): validated `0.242 pp` vs author `0.243 pp`. F3 (`H <= 160`, `L >= q70`): validated `1.347 pp` vs author `1.349 pp`.

---

## Part B: Determinism, Rival Battery, Data Anomalies, and Giveaways

### B.1 Committed Recommendation and Deciding Steps

- **Committed 6-book renewal call:** Expand Credit Line (`>= 60.0 M`): `ALPEN-IR` (`78.79 M`), `JURA-CM` (`74.12 M`), `NORD-EQ` (`73.99 M`); Maintain / Renew (`35.0 to < 60.0 M`): `SUD-CR` (`49.55 M`), `RHEIN-FX` (`46.37 M`); Step Down (`< 35.0 M`): `AARE-HY` (`25.43 M`).
- **Deciding steps separating validated answer from tempting alternatives:** (1) modeling volatility-congested intraday clearance dynamics (`S1 -> C1`, drives `NORD-EQ` across `60.0 M`); (2) traversing multi-hop active `2026-12-31` ultimate-parent guarantees with convex wrong-way haircut scaling to `V = 44.0` (`S2 -> C2`, drives `ALPEN-IR` across `60.0 M`); (3) modeling hyperbolic omnibus pool headroom saturation at 2027 peak concurrent encumbrance `H_avail = 62.0 M` (`S3 -> C3`, drives `JURA-CM` across `60.0 M`).

### B.2 Evidence: Full Coded Fork and Rival Battery (24 Rows Across All Dimensions)

Every fork and statistical rival below was executed in code from `/tmp/holistic-ag_task1-determinism-40qg2bk7/inputs/`. Model-comparison statistics (`dBIC`, non-nested `Vuong z`, and out-of-regime holdout RMSE `OOR`) test whether a rival escaping a stated band is refuted by the 2026 data.

| # | Dimension | Fork / Rival Tested in Code | C1 (CHF M) | C2 (CHF M) | C3 (%) | Pool Total (CHF M) | 2026 Data Fit / Refutation Check | Leaves Any Stated Band? | Flips Any Tier? | Pin / Status |
|---|---|---|---:|---:|---:|---:|---|---|---|---|
| 1 | Baseline | Author validated (`S1 p=2.65`, `S2 free v0`, `S3 MM`) | 278.08 | 126.26 | 21.32 | 348.25 | S1 `RMSE=0.1838`, S2 `0.2176`, S3 `1.3402` | No (all 12 in) | No | Baseline |
| 2 | Estimand basis | `VOL_SCALE_2027=1.18x` applied to flows AND `vol_index` | 328.13 | 126.26 | 21.32 | 388.21 | N/A (policy basis) | Yes (9 bands) | No | **PINNED OUT** (Policy Sec 2.1: flows scale solely by `sched_notional_2027`; `1.18x` strictly on `vol_index`) |
| 3 | Estimand basis | Exclude `WIN-2027-BASE` (`38 M`) from 2027 peak encumbrance (`H=100 M`) | 278.08 | 126.26 | 26.58 | 333.89 | N/A (policy basis) | Yes (`C3`, `Pool_Net_VM`, `NORD-EQ`) | No | **PINNED OUT** (Policy Sec 2.3 explicitly includes `standing baseline reserve`) |
| 4 | Weights | Draw-weighted pool offset (`1 - Net_VM / D_gross`) vs schedule-weighted `C3` | 278.08 | 126.26 | 20.17 | 348.25 | N/A (policy formula) | No (`20.17%` in `[15.73, 23.26]`) | No | **PINNED** (Policy Sec 2.3: `100 * sum_b sched_weight_b * theta_b`) |
| 5 | Boundary / ES95 | ES95 tail count: worst `12` of 248 rolling windows instead of `13` | 279.82 | 126.26 | 21.32 | 349.63 | N/A (policy formula) | Yes (`C1` only) | No | **PINNED OUT** (Policy Sec 2.1: `worst 13 out of 248`) |
| 6 | Population / filter | Include 43 `SUPERSEDED` Q3 collateral inventory rows | 278.08 | 143.02 | 21.32 | 365.01 | N/A (policy rule) | Yes (`C2`, `RHEIN-FX`, `AARE-HY`) | No | **PINNED OUT** (Policy Sec 3.1: latest `ACTIVE` `2026-12-31` only) |
| 7 | Population / M&A | Point-in-time mid-2026 M&A parent in S2 calibration (2026-12-31 for 2027 eval) | 278.08 | 129.96 | 21.32 | 351.96 | **REFUTED**: pre-M&A RMSE `1.053` vs `0.221 pp` (4.8x worse) | No (all 12 in) | No | **PINNED + REFUTED** (Policy Sec 2.2 + data) |
| 8 | Comparison unit | S3 calibrated on 2026 scheduled calendar headroom (`240 - cal_enc`) vs `FREE_POOL` lots | 278.08 | 126.26 | 21.52 | 347.72 | `RMSE=1.3412` vs `1.3402` | No (all 12 in) | No | **IN BAND** (both valid; agrees within 0.20 pp) |
| 9 | Comparison unit | S3 calibrated on hourly `gross_calls` vs `omnibus_offset_history.gross_vm_demand_chf_m` | 278.08 | 126.26 | 28.78 | 328.94 | **REFUTED**: RMSE `2.640` vs `1.340 pp` (2.0x worse) | Yes (`C3`) | No | **REFUTED BY DATA** |
| 10 | Estimator (S1) | S1 continuous global SSE MLE (`p=2.712`), WLS (`278.47`), free `p_b` (`278.57`), Huber (`278.32`), Soft-L1 (`278.39`), L1 (`278.34`), log-resid (`278.68`), 15:00-only (`278.38`), shifted `v0` (`278.20`), no-floor (`278.56`) | 278.13 to 278.68 | 126.26 | 21.32 | 348.29 to 348.72 | Equivalent fit (`RMSE 0.1835-0.1846`, `F1 0.232-0.237`) | No (all 12 in) | No | **ALL IN BAND** (12 unrefuted honest S1 variants) |
| 11 | Curve form (S1) | S1 Exponential power (`282.30`), Exp linear (`275.28`), Logistic `a0` (`282.16`), Logistic pure (`279.36`), Logit(`log V`) (`269.68`), Power decay (`264.95`), Rational quad (`270.76`) | 264.95 to 284.40 | 126.26 | 21.32 | 337.77 to 353.30 | **REFUTED**: `dBIC +89 to +700`, `Vuong z -3.76 to -11.77`, OOR `F1 +42% to +141%` worse | Yes (`C1`; all 6 books stay in for Exp/Logistic) | No | **REFUTED BY DATA** |
| 12 | Curve form (S1) | S1 volatility-dependent return credit `gamma(V)` | 279.36 | 126.26 | 21.32 | 349.26 | **REFUTED**: `dAIC +6.9`, `dBIC +42.9`, `Vuong z -9.94`, worse OOR (`0.262` vs `0.256`) | Yes (`C1` by +0.03 M) | No | **REFUTED BY DATA** |
| 13 | Constants (S2) | Free duration reference `v_base` (`11.98`, `C2=121.04`), `max(0,V-14)` (`125.12`), `max(0,V-12)` (`121.08`), free intercept (`121.43`) | 278.08 | 121.04 to 125.12 | 21.32 | 343.04 to 347.11 | Strictly better in-sample (`dBIC -209 to -317`, `z +9.4 to +15.5`) | No (all 12 in) | No | **ALL IN BAND** (constant `14` is not load-bearing) |
| 14 | Curve form (S2) | S2 Quadratic poly (`112.78`), Cubic poly (`120.25`), fixed `v0=8` (`130.89`), `v0=10` (`120.88`), `v0=12` (`110.08`), separate `q_lev/q_ww` (`125.70`), MV-WLS (`126.06`), Huber/Soft-L1 (`125.11`/`125.23`), book-specific NLS (`126.06`), within-ISIN FE (`116.76`), plus `1/equity` (`126.27`) | 278.08 | 110.08 to 130.89 | 21.32 | 332.07 to 352.88 | Competitive / unrefuted (`RMSE 0.2173-0.2240`) | No (all 12 in) | No | **ALL IN BAND** (12 unrefuted honest S2 variants) |
| 15 | Curve form (S2) | S2 Exponential (`181.87`), fixed `v0=0` (`162.93`), fixed `v0=14` (`99.00`) | 278.08 | 99.00 to 181.87 | 21.32 | 320.99 to 403.86 | **REFUTED**: `dBIC +864 to +3,206`, `Vuong z -17.47 to -27.62`, OOR `0.98-1.86` vs `0.50 pp` | Yes (`C2`, totals, books) | No | **REFUTED BY DATA** |
| 16 | Curve form (S3) | S3 Generalized Hill free `k_b` (`21.79%`), Exponential `L/H` (`16.99%`), Huber (`21.45%`), Soft-L1 (`21.41%`), plus total pool demand `L_pool` (`21.09%`) | 278.08 | 126.26 | 16.99 to 21.79 | 347.87 to 360.88 | Competitive (`RMSE 1.3358-1.3552`, `OOR 1.324-1.370`) | No (all 12 in) | No | **ALL IN BAND** (5 honest S3 variants) |
| 17 | Curve form (S3) | S3 Logistic (`14.49%`), Cobb-Douglas (`29.53%`), Linear `L/H` (`9.87%`), MM+floor (`23.44%`) | 278.08 | 126.26 | 9.87 to 29.53 | 325.88 to 379.44 | **REFUTED**: `dBIC +41 to +167`, `Vuong z -3.36 to -16.62` (non-MM OOR `1.42-1.49` vs `1.32`) | Yes (`C3`; non-MM also exit books) | No | **REFUTED BY DATA** |
| 18 | Multi-module grid | All 45 combined `(S1 x S2 x S3)` variants across `{author_p, global_p, free_pb} x {free_v0, v0=8, v0=10, quad, cubic} x {MM, Hill, Exp}` + `{free_vbase, free_int} x {MM, Hill}` | 278.08 to 278.57 | 112.78 to 130.89 | 16.99 to 21.79 | 334.39 to 365.91 | All BIC-supported combos (`S1_global + S2_free_vbase/int/clip14 + S3_MM`) land 100% in band; only non-BIC-supported combos with `S3_Hill` (`dBIC +39.0`) dip `RHEIN-FX` to `42.69-43.77` vs `44.00` | No for all BIC-supported combos | No (0 of 51 combos) | **PINNED** (note on `RHEIN-FX` lower bound `44.00`) |
| 19 | Sampling CI (S1) | **S1 95% parameter-uncertainty CIs:** iid NLS `[277.24, 279.61]`, day-cluster sandwich `[277.08, 279.57]`, free-`p_b` residual BS `[276.79, 279.68]`, day-pairs BS `[276.91, 280.05]`, `p_hat` 95% CI `[2.599, 2.825]` -> `[277.67, 279.43]` | **276.79 to 280.05** | 126.26 | 21.32 | 347.22 to 349.82 | Validated model parameter uncertainty (`SE = 0.61-0.77 M`; `corr(e11, e15) = +0.09 to +0.21`) | **YES (`C1` band `[277.54, 279.33]` breached on BOTH ends)** | No | **SOLUTION BAND TOO NARROW (`FIX_NOW`)** |
| 20 | Sampling CI (S2) | S2 95% parameter-uncertainty CIs: iid NLS `[124.57, 127.63]`, week-cluster sandwich `[122.98, 128.49]` | 278.08 | 122.98 to 128.49 | 21.32 | 344.97 to 350.48 | Validated model (`week ICC = 2.41x`, `SE = 1.41 M`) | No (well inside `[107.66, 138.36]`) | No | **PASS** |
| 21 | Sampling CI (S3) | S3 95% day-cluster bootstrap CI `[20.87%, 21.78%]` (`JURA-CM` `[8.47%, 9.03%]`) | 278.08 | 126.26 | 20.87 to 21.78 | 347.18 to 349.26 | Validated model (`B=100`) | No (well inside `[15.73%, 23.26%]`) | No | **PASS** |
| 22 | Sampling CI (Joint) | Joint cluster-robust 95% CIs across all 12 graded figures (N=400 MC) | `[277.08, 279.57]` | `[122.99, 128.50]` | `[20.97, 21.75]` | `[344.80, 351.27]` | All 6 books, `Pool_Net_VM`, `Expand_Sub`, `Pool_Total`, `C2`, `C3` strictly inside bands; ONLY `C1` breaches | **YES (`C1` only; 11/12 pass)** | No | **SOLUTION BAND TOO NARROW ON `C1` (`FIX_NOW`)** |
| 23 | Rounding / order | Sum of 2-decimal rounded book rows vs unrounded pool totals | 278.09 vs 278.08 | 126.25 vs 126.26 | 21.32 | 348.25 | Max diff `0.01 M` | No | No | **PASS** |
| 24 | Units / distractors | Mixed `CHF_K`/`CHF_M`, mixed `DD.MM.YYYY`/`YYYY-MM-DD`, 3 unlabelled distractors (`basel_rwa_capital_summary_2026.xlsx`, `swift_wire_ack_latency_2026.csv`, `clearing_venue_fee_schedule_2026.pdf`) | 278.08 | 126.26 | 21.32 | 348.25 | `SWIFT` vs `vol_index` `|r| <= 0.068`; exact daily EOD recon after conformance | No | No | **PINNED** (Policy Sec 3.1 + zero policy reference to distractors) |

### B.3 Data Anomalies Check (Part B Step 6)

- **Duplicates / nulls / out-of-range values:** 0 exact duplicate rows across all 14 CSVs; 0 unexpected nulls (only `week_id` is null on the 200 non-weekly-fix rows of `market_volatility_regime_2026.csv`, matching `is_weekly_haircut_fix = 0`). 0 weekend dates among the 252 trading days (`2026-01-02` to `2026-12-30`). All `dh >= 0.0000`, all `lot_chf_m > 0`, all `realized_offset_ratio in [0.2217, 0.5176]`.
- **Superseded versions & expired guarantee links:** 43 `SUPERSEDED` Q3 collateral rows and 31 expired pre-M&A `LEGACY_GUARANTEE` rows are both cleanly governed by Policy Sec 2.2 and Sec 3.1 (`ACTIVE` as of `2026-12-31`), and empirical 2026 haircut residuals confirm the active `2026-12-31` hierarchy (`0.221 pp` vs `1.053 pp` pre-M&A RMSE).
- **Entity integrity:** 0 missing issuers or guarantee entities across `collateral_pledge_inventory_2026.csv`, `entity_guarantee_hierarchy.csv`, `guarantor_financials_2026.csv`, and `guarantor_factor_betas_2026.csv`. All 6 retired sub-accounts in `clearing_subaccount_crosswalk.csv` have 0 rows in `hourly_ccp_calls_2026.csv`.

### B.4 Giveaways and Container Hygiene Check (Part B Step 7 & House Supplement)

- **Giveaways:** `PASS`. Zero decisive figures, shortcut totals, or tier recommendations appear in any PDF or XLSX. Zero method/stump/benchmark leak terms (`michaelis`, `menten`, `stock-flow`, `convex`, `hyperbolic`, `wrong-way`, `profile-nls`, `synthetic`, `benchmark`, `distractor`) appear in any PDF, XLSX, or CSV header.
- **Files / Hygiene:** `PASS`. 19 input files spanning 3 formats (14 CSV, 2 XLSX, 3 PDF); clean LibreOffice 24.2 / Writer PDF metadata and in-fiction author names (`Yasmina Ruegg`, `Deborah Frey`, `Enis Hirt`, `Leila Naf`, `Gokhan Baumgartner`), visible sheets only, 0 hidden sheets/comments/defined names, coherent pre-filing timestamps (`2026-02-18` to `2027-01-09` before the `2027-01-12` as-of date).

---

## Fix

- **Fix location:** `solution` (`submission.md` and matching golden summary displays only; **do NOT modify `prompt.txt` or `target.zip`**).
- **Required change (`FIX_NOW`):** Widen the stated honest band for **Critical Component 1 (C1: Pool 2027 Gross 5-Day ES95 Intraday Variation-Margin Draw)** from `CHF 277.54 M to 279.33 M` (`1.79 M` width) to **`CHF 276.75 M to 280.10 M`** (or `CHF 276.50 M to 280.50 M`) so that all four standard 95% parameter-uncertainty CIs for `C1` (`[277.24, 279.61]` iid, `[277.08, 279.57]` day-cluster sandwich, `[276.79, 279.68]` free-`p_b` residual bootstrap, `[276.91, 280.05]` day-pairs bootstrap) sit strictly inside the stated band while maintaining a `62+ M` separation above the constant-rate rival (`CHF 214.17 M`).
- **Optional wording polish (non-blocking):** In Final Recommendation paragraph 1, clarify that `CHF 221.99 M` is the sum of book-level net intraday draws `sum_b D_{b,gross} * (1 - theta_b)` (effective draw-weighted offset `20.17%`), alongside the Policy Sec 2.3 schedule-weighted cross-margin offset `C3 = 21.32%`, so no reader mistakenly computes `278.08 * (1 - 0.2132) = 218.79 M`.
