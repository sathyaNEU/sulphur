# Determinism Check Report: ag_task1 (Holistic Audit v4, Determinism Mode)

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `FIX_NOW`
- **correctness:** `pass` (all 29 deciding, book-level, pool-level, ablation, and shortcut figures reproduce from the shipped files; minor formatting bug in `submission.md` H1 vs H2 headings blocks `holistic.py`)
- **figures_checked:** `39` (6 book reserves + 24 book component cells, 6 pool totals/components, 3 critical component ablations, plus 3 shortcut routes and F1-F3 falsification indices)
- **mismatches:** `0` material numerical mismatches (minor note: S1 continuous profile-NLS optimum is `p = 2.7128`, `SS = 102.1307`, `C1 = 278.57M`, whereas author evaluated a discrete grid at `p = 2.650`, `SS = 102.1718`, `C1 = 278.08M`; both are inside band and yield identical tiers)
- **decision_reproduces:** `true` (all 6 facility renewal tiers reproduce and never flip across all 35 single forks and 5 simultaneous rival combinations)
- **determinism:** `not_pinned`
- **unpinned_forks:** `4` (1 unpinned Policy 2.1 estimand fork `F03` shifting all numeric reserves by +10% to +18%; 3 Gate C honest-band exclusion failures on `S2`, `S3`, and `S1` where strictly better-fitting or OOS-unrefuted honest curves and sampling CIs fall outside the author's stated bands; plus 2 minor policy-text alignment notes `F04` and `F02`)
- **giveaway check:** `pass` (zero giveaways across all 19 input files; no PDF, XLSX, or CSV states the recommendation, decisive figures, or scripts; substring matches in `hourly_ccp_calls_2026.csv` are coincidental 5-digit fragments inside 6-decimal CHF_K values; Gate B vocabulary check confirms all tier labels and policy terms exist in `limmat_liquidity_reserve_policy_2027.pdf` and `clearing_schedule_2027.xlsx`)

## Manifest MD5s

- `prompt.txt`: `56c2a62ef992f6ac8745b39ed18470a5`
- `target.zip`: `ef0511475d113909e8d2befb9ccc26ad` (19 files unpacked into isolated workspace)
- `submission.md`: `8c7e41e97164c3de3fa209ea9de1b3e3`
- Client text: `guidelines/client/quality-checks/holistic-audit-v4-2026-11-22.md`
- **Pre-flight tooling note:** Running `python3 .claude/skills/determinism-check/holistic.py ag_task1 --mode determinism` exited with code 2 (`submission.md has no '## final recommendation' block with text`) because `ag_task1/submission.md` uses H1 (`# `) rather than H2 (`## `) headings on lines 1, 17, 41, and 47. The isolated workspace was constructed verbatim from the client audit template and the four `submission.md` answer fields under identical isolation rules.

---

## Step 0: Pre-Flight

1. **Golden present:** Pass on content (Final Recommendation, Supplementary Questions, Critical Components, and Step-by-Step all present with concrete computed values), **fail on markdown heading format** (`# ` instead of `## `, blocking `holistic.py`).
2. **Inputs belong to this task:** Pass. All 6 client clearing books (`NORD-EQ`, `ALPEN-IR`, `RHEIN-FX`, `SUD-CR`, `JURA-CM`, `AARE-HY`), Policy `LCT-LR-2027` (`12 January 2027`), all 16 active data/policy files, and the 3 unlabelled non-policy distractors (`basel_rwa_capital_summary_2026.xlsx`, `swift_wire_ack_latency_2026.csv`, `clearing_venue_fee_schedule_2026.pdf`) match the prompt and answer blocks.

---

## Part A: Solution Correctness & Gate A/B Verification

### Independent Derivation vs Author Figures

Independent conformance verified:
- `hourly_ccp_calls_2026.csv` (36,288 rows): 9,072 `DD.MM.YYYY` dates + 27,216 ISO dates; 12,096 `CHF_K` rows on legacy `ACCT-101..151` accounts divided by 1,000; zero retired codes; exact reconciliation to `eod_margin_settlements_2026.csv` across all 1,512 book-days (max diff `6.2e-6`).
- `collateral_pledge_inventory_2026.csv` (336 rows): filtering `record_status == ACTIVE` removes 48 `2026-09-30` superseded V1 rows, leaving 288 active ISINs whose `projected_mv_2027_chf_m` sums match `clearing_schedule_2027.xlsx` (`90, 225, 118, 100, 165, 168`) to `4e-6`.
- `entity_guarantee_hierarchy.csv` (240 rows): filtering active as of `2026-12-31` yields 216 unique edges (0 duplicates, 100% coverage), resolving 168 issuers across 1-3 hops (`72 / 48 / 48`) to `ULT-01..ULT-24` (identical on `2027-01-12`).
- `collateral_allocation_lots_2026.csv` (21,420 rows): daily `FREE_POOL + ENCUMBERED = 240.00M` (max diff `1.1e-5`). On non-delivery days, `ENCUMBERED_AUCTION` averages `34.06M`, matching `WIN-2026-BASE = 34.00M`. Sweeping `exchange_delivery_calendar_2026_2027.csv` for 2027 yields peak concurrent encumbrance `178.00M` on `2027-09-15` and `2027-09-16` (`38 + 56 + 48 + 36`), leaving `H_avail = 62.00M`.
- `swift_wire_ack_latency_2026.csv` has `corr = -0.028` to `-0.004` with `vol_index`, and `clearing_venue_fee_schedule_2026.pdf` explicitly states tariffs do not enter haircut or reserve sizing, confirming all three distractors are cleanly excluded.

| Metric / Book | Independent Continuous NLS | Author Step-by-Step Repro (p=2.650) | Author Reported | Author Band | Agree? |
|---|---:|---:|---:|---|---|
| ALPEN-IR Reserve (CHF M) | 79.04 | 78.9908 | 78.99 (Expand) | 75.43 to 79.86 | Yes |
| JURA-CM Reserve (CHF M) | 74.29 | 74.1768 | 74.18 (Expand) | 72.90 to 74.82 | Yes |
| NORD-EQ Reserve (CHF M) | 74.10 | 74.0348 | 74.03 (Expand) | 72.43 to 77.27 | Yes |
| SUD-CR Reserve (CHF M) | 49.66 | 49.5965 | 49.60 (Renew) | 48.41 to 50.03 | Yes |
| RHEIN-FX Reserve (CHF M) | 46.47 | 46.4122 | 46.41 (Renew) | 44.53 to 46.99 | Yes |
| AARE-HY Reserve (CHF M) | 25.48 | 25.4476 | 25.45 (Step Down) | 24.69 to 25.73 | Yes |
| **C1: Pool Gross Intraday Draw** | 278.57 | 278.0783 | 278.08 | 277.54 to 279.34 | Yes (inside band) |
| **C2: Pool Stressed Haircut Gap** | 126.67 | 126.6707 | 126.67 | 118.12 to 128.38 | Exact |
| **C3: Schedule-Weighted Offset (%)** | 21.32% | 21.3198% | 21.32% | 21.25% to 21.65% | Exact |
| Pool Net VM Draw (CHF M) | 222.38 | 221.9879 | 221.99 | 221.40 to 223.02 | Yes (inside band) |
| Expand-Tier Subtotal (CHF M) | 227.44 | 227.2023 | 227.20 | 220.82 to 231.70 | Yes (inside band) |
| **Total Pool Stress Reserve (CHF M)** | 349.05 | 348.6587 | 348.66 | 339.92 to 351.32 | Yes (inside band) |

### Internal Consistency, Shortcut Routes & Ablation Verification (Part A Step 5)

- **Display rounding check:** `NORD-EQ` reported `59.24 + 14.80 = 74.03` is exact unrounded addition (`59.2387 + 14.7961 = 74.0348 -> 74.03`). Pool Net VM sum (`221.9879 -> 221.99`) and Total Reserve (`348.6587 -> 348.66`) match full-precision totals.
- **Direct EOD shortcut:** Recomputed `Pool = 150.22M` (`NORD-EQ 22.70`, `ALPEN-IR 31.82`, `JURA-CM 33.43`, `C1 = 180.94`, `C2 = 43.98`, `C3 = 40.90%`). Exact match to author's `150.22M`.
- **Rigorous standard route** (`kappa = 0` S1 + standalone-issuer OLS `1 + dur*(V-14) + iss_lev*(V-14) + (V-14)` S2 + linear-encumbrance OLS S3): Recomputed `Pool = 194.10M` (`NORD-EQ 42.43`, `ALPEN-IR 35.07`, `JURA-CM 40.66`, `RHEIN-FX 28.98`, `SUD-CR 31.60`, `AARE-HY 15.35`). Exact match to the penny.
- **Single-stump ablations (Critical Components):**
  - Drop S1 (`kappa = 0`): `C1 = 214.18M`, `NORD-EQ = 57.68M` (author: `214.18M`, `57.68M`). Exact match.
  - Drop S2 (standalone-issuer OLS): `C2 = 57.67M`, `ALPEN-IR = 44.91M` (author: `57.67M`, `44.91M`). Exact match.
  - Drop S3 (2026 mean offset): `C3 = 40.90%`, `JURA-CM = 55.64M` (author: `40.90%`, `55.64M`). Exact match.
- **F1-F3 falsification & composite index:** On `V >= p85` (`n = 38` days), F1 reproduces exactly: validated `0.232`, EOD `2.856`, rigorous `1.795`, zero-clearance (`gamma = 0.25`) `7.113` CHF M. Arithmetic mean of F1/F2/F3 ratios reproduces author's composite indices: cutoff `7.45x` (`7.44x`), direct `8.46x` (`8.46x`), rigorous `8.48x` (`8.48x`), over-correction `25.29x` (`25.27x`).

---

## Part B: Determinism & Gates C-E Analysis

### 1. Deciding Steps & Robustness of the 6-Book Renewal Call

The 6-book facility renewal call (`ALPEN-IR`, `JURA-CM`, `NORD-EQ` = Expand `>= 60.0M`; `SUD-CR`, `RHEIN-FX` = Maintain/Renew `35.0M to < 60.0M`; `AARE-HY` = Step Down `< 35.0M`) is separated from every policy boundary by at least `CHF 9.55M` and **never flips** across all 35 individual forks or 5 extreme simultaneous rival combinations (`Pool` ranging from `313.20M` to `411.13M`). Every standard/shortcut/over-correction rival that does flip a tier is decisively refuted by 2026 out-of-regime validation (`F1-F3` worse by `7.4x to 25.3x`).

### 2. Unpinned Forks That Break Committed Numeric Answers / Honest Bands (`NOT_DETERMINISTIC`)

Because the prompt explicitly requests book-level CHF reserve forecasts with uncertainty ranges, pool totals, and a book-level upload CSV, Gates C and E (and per-result determinism) require every committed numeric answer and its stated honest band to be forced or to enclose every defensible, data-unrefuted rival. Four concrete failures were found in code:

1. **UNPINNED FORK 1 (Policy 2.1 Estimand Ambiguity on `VOL_SCALE_2027 = 1.18x`, Fork F03 - NO PIN FOUND):**
   - Policy LCT-LR-2027 Section 2.1 defines `D_{b,gross,2027}` as evaluated *"under the 2027 book notional multipliers and the 2027 projected market volatility scaling multiplier (1.18x) filed in the 2027 clearing schedule."* It never states whether `1.18x` scales ONLY the daily `vol_index` series inside clearance congestion `alpha(V)` (holding hourly VM cash flows `C_pos, C_neg` scaled solely by `sched_notional_2027`), or ALSO scales hourly VM call/return magnitudes `C_pos, C_neg`.
   - In the shipped 2026 data, daily gross VM calls `C_pos` exhibit a strong, highly significant positive elasticity to `vol_index` across all 6 books (`beta = 0.685 to 0.829`, `R^2 = 0.301 to 0.405`, `p <= 3.4e-21`). In clearinghouse liquidity modeling, variation margin scales with notional times volatility.
   - Scaling `C_pos, C_neg` linearly by `1.18x` (**F03a**) moves `C1` from `278.08M` to **`328.13M`** (`+50.05M`), `Pool Net VM Draw` from `221.99M` to **`261.95M`**, and `Total Pool Reserve` from `348.66M` to **`388.62M`** (`+39.96M`). Scaling by empirical 2026 elasticity `1.18^{beta_b}` (**F03b**) yields `C1 = 315.13M`, `Pool Net = 251.50M`, `Total Pool = 378.17M`. Every single book and pool figure escapes its band by +10% to +18%.

2. **UNPINNED FORK 2 (Gate C Band Exclusion on S2 Extrapolation to `V = 44.0`, Forks F24 & F22c + Sampling CI):**
   - Policy 2.2 requires extrapolating haircuts `+12.53` vol points past max 2026 weekly volatility (`V = 31.47`) to `V = 44.0` without fixing a curve form.
   - **Softplus convexity (`F24`: `softplus((V - v0)/s)^q`)** strictly beats the author's power-law model on EVERY 2026 diagnostic: full 14,976-row RMSE (`0.2164` vs `0.2171`), AIC (`-45,828.1` vs `-45,744.2`, **-83.9 better**), BIC (`-45,782.4` vs `-45,706.2`, **-76.2 better**), F2 RMSE (`0.2432` vs `0.2437`), and out-of-sample holdout RMSE on the top-2 highest-vol weeks `V >= 30` (`0.2677` vs `0.2753`, `t = -0.77`). Yet at `V = 44.0` it predicts **`C2 = 115.85M`**, **`ALPEN-IR = 74.53M`**, **`Expand = 219.97M`**, **`Pool = 337.84M`** - outside the author's bands on `C2` (`118.12-128.38`), `Pool` (`339.92-351.32`), `Expand` (`220.82-231.70`), and 4 of 6 books.
   - **General Quadratic OLS in `(V - 14)` (`F22c`)** is statistically indistinguishable out-of-sample on `V >= 30` (`0.2843` vs `0.2753`, `t = +0.85, p = 0.395`), yet yields **`C2 = 112.78M`**, **`ALPEN-IR = 73.04M`**, **`Pool = 334.77M`** (-5.34M below `C2` band).
   - Furthermore, week-clustered bootstrap 95% CI of the author's own power-law estimator is **`C2 in [124.91M, 152.71M]`** (`std = 6.65M`), showing the upper band `128.38M` does not even span 1 standard error of its own estimator. (Note: `Pow_q2` `108.91`, `Pow_q3` `140.05`, `v0=12.2` `108.80`, `v0=14.0` `99.02`, `v0=0` `164.24`, and `Exp_convex` `187.13` ARE statistically refuted on OOS `V >= 30` at `p <= 6e-11` and do not count as unrefuted rivals.)

3. **UNPINNED FORK 3 (Gate C Band Exclusion on S3 Extrapolation to `H_avail = 62.0`, Forks F28, F29, F29b, F34 + Sampling CI):**
   - Policy 2.3 requires extrapolating omnibus offset from 2026 `H_free >= 122.3M` down to `H_avail = 62.0M` without naming Michaelis-Menten. The author's stated C3 band (`21.25% to 21.65%`, width `0.40 pp`) is too narrow even for sampling error alone: a 252-day bootstrap of the author's own Michaelis-Menten estimator gives a 95% CI of **`[20.90%, 21.70%]`** (`0.80 pp` wide).
   - **Hill generalized MM (`F28`)** beats MM on full RMSE (`1.3380` vs `1.3402 pp`) and F3 (`1.3245` vs `1.3345 pp`) and is indistinguishable on tight-headroom OOS (`H <= 150`, `1.4178` vs `1.4162 pp`, `p = 0.793`), yet yields **`C3 = 21.79%`** (outside `21.25-21.65%`) and `RHEIN-FX = 44.41M` (OOB).
   - **Delivery/IMM-only MM (`F34`)** beats MM on F3 (`1.303` vs `1.335 pp`) and yields **`C3 = 22.01%`** and `Net VM = 220.10M` (both OOB).
   - **Exponential saturation (`F29`: `tmax * exp(-psi*L/H)`)** and **Log-linear OLS (`F29b`)** have full RMSE within `0.015-0.019 pp` of MM (against `1.34 pp` daily noise) and are **not rejected at alpha=0.05 on tight-headroom OOS (`H <= 150`, `p = 0.091` and `p = 0.096`)**, yet extrapolate at `H = 62.0` to **`C3 = 16.99% / 17.08%`** (-4.3 pp below band), **`Pool Net VM = 234.62M / 234.36M`** (+11.6M above band), and **`Pool = 361.29M / 361.03M`** (+10M above band), pushing 5 of 6 books out of band.

4. **UNPINNED FORK 4 (Minor Gate C Band Exclusion on S1 Independent `p_b`, Fork F11):**
   - Fitting per-book exponents `p_b` in the exact same rational congestion family (`F11`) beats shared-`p` on full RMSE (`0.1835` vs `0.1838`), F1 (`0.2317` vs `0.2323`), and AIC (`-10,208.4` vs `-10,206.3`), and moves `AARE-HY` to `25.79M` (just outside `24.69 to 25.73M`). (By contrast, `Exp_power` `282.32M` and `Logistic` `282.17M` ARE statistically refuted on high-vol OOS `V >= 26` at `p <= 0.0002`, `0.379 / 0.395` vs `0.251`.)

### 3. Additional Data / Policy Consistency Notes (Non-Disqualifying Alone, Worth Cleaning)

- **Policy 2.3 Baseline Reserve (`F04`):** Policy 2.3 mentions deliveries, auctions, and IMM rolls without naming `BASELINE_RESERVE` (`WIN-2027-BASE = 38.00M`). Although 2026 lot history (`34.06M` encumbered on non-delivery days matching `WIN-2026-BASE = 34.00M`) provides a data pin, excluding `WIN-2027-BASE` (`H_avail = 100M`) shifts `C3` to `26.59%` and `Pool` to `334.30M`. Naming `"standing baseline reserve"` in Policy 2.3 closes this completely.
- **Policy 1.2 Calendar Date Mismatch (`F02`):** Policy 1.2 specifies `5 January 2026 through 30 December 2026` (252 trading days), while trading day 252 (and `2026-W52`) in 7 CSV files is dated `2027-01-01` (skipping `2026-12-31`). Filtering `<= 2026-12-30` (`251d / 51w`) leaves all figures inside bands (`C1 = 278.05`, `C2 = 126.53`, `C3 = 21.32%`, `Pool = 348.50M`).
- **Guarantee Hierarchy As-Of Date (`F06`):** Pinned by BOTH Policy 2.2 (`as of 31 December 2026`) and the data (for the 41 ISINs restructured on `2026-07-01`, H1 high-vol haircuts correlate `+0.837` with the `2026-12-31` ultimate parent vs `-0.287` with the pre-July legacy parent, and PIT calibration worsens F2 RMSE from `0.244` to `0.266`).

---

## Evidence: Full Fork & Rival Battery Run in Code (35 Single Forks + 5 Combinations + Refuted Rivals)

| ID | Category | Fork / Rival Specification | Key 2026 Fit / OOS Check | C1 / C2 / C3 | Total Pool (CHF M) | Tier Flip? | Leaves Band? | Pin / Status |
|---|---|---|---|---|---:|---|---|---|
| BASE | Baseline | Author baseline (`p=2.65`, Pow S2, MM S3) | F1=0.232, F2=0.244, F3=1.335 | 278.08 / 126.67 / 21.32% | 348.66 | No | No | Reference |
| F01a | Estimand | ES95 tail `k=12` (floor 5% of 248) | Same fit | C1=279.82 | 350.04 | No | C1, Net | Pinned (Policy 2.1: worst 13) |
| F01b | Estimand | ES95 tail `k=12.4` (interpolated 5%) | Same fit | C1=279.09 | 349.46 | No | No | Pinned (Policy 2.1: worst 13) |
| F01c | Estimand | ES95 tail `k=14` | Same fit | C1=276.41 | 347.33 | No | C1, Net | Pinned (Policy 2.1: worst 13) |
| F02 | Window | Filter `date <= 2026-12-30` (251d, 51w) | Same fit | 278.05 / 126.53 / 21.32% | 348.50 | No | No | Note (Policy 1.2 date mismatch) |
| **F03a** | **Estimand** | **`1.18x` vol scale also scales `C_pos/C_neg` (lin)** | **2026 `C_pos` elast 0.69-0.83 (`p<1e-20`)** | **C1=328.13** | **388.62** | **No** | **ALL figures** | **UNPINNED (NO PIN FOUND)** |
| **F03b** | **Estimand** | **`1.18x` scales `C_pos/C_neg` by emp elast** | **2026 `C_pos` elast 0.69-0.83 (`p<1e-20`)** | **C1=315.13** | **378.17** | **No** | **ALL figures** | **UNPINNED (NO PIN FOUND)** |
| F04 | Scope | Exclude `WIN-2027-BASE` (`H_avail=100M`) | 2026 lots show `34.06M` base enc | C3=26.59% | 334.30 | No | C3, Pool, Net, 5 bks | Data-pinned; clarify Policy 2.3 |
| F05 | Boundary | Strict `>` vs `>=` on 35M / 60M tiers | Min margin `CHF 9.55M` | Same | 348.66 | No | No | Pinned (Policy 4.1 + margin) |
| F06 | As-of date | PIT H1/H2 hierarchy in 2026 calib | F2=0.266 vs 0.244; H1 corr -0.29 vs +0.84 | C2=135.02 | 357.00 | No | C2, Pool, Exp, 5 bks | Pinned (Policy 2.2 + data) |
| F07 | Versions | Keep superseded V1 ISINs (336 rows) | Policy 3.1 violation | C2=147.82 | 369.81 | No | C2, Pool, books | Pinned (Policy 3.1) |
| F08 | Units | Omit `CHF_K` / 1000 conversion | Breaks EOD recon by 1000x | Diverges | N/A | Yes | All | Pinned (Policy 3.1 + EOD recon) |
| F09 | Timing | Exclusive snapshot slots (09-10 for 11:00) | NORD RMSE 0.825 vs 0.193 (4.3x worse) | Refuted | N/A | N/A | N/A | Refuted by data |
| F10 | S1 Opt | Continuous MLE shared `p=2.7128` | SS=102.13 vs 102.17 | C1=278.57 | 349.05 | No | No | Inside band |
| **F11** | **S1 Form** | **Independent per-book `p_b` rational** | **RMSE=0.1835, F1=0.2317, AIC -2.1 better** | **C1=278.57** | **349.04** | **No** | **AARE-HY=25.79** | **UNREFUTED (minor OOB)** |
| F12a | S1 Form | Exponential power `a0*exp(-k*(V/Vm)^p)` | OOS(`V>=26`)=0.379 vs 0.251 (`p=1.3e-4`) | C1=282.32 | 352.04 | No | C1, Pool, Net, AARE | Refuted by OOS(`V>=26`) |
| F12b | S1 Form | Exponential linear `a0*exp(-k*V/Vm)` | OOS(`V>=26`)=0.551 vs 0.251 (`p=1.9e-9`) | C1=270.54 | 342.63 | No | C1, Net, NORD | Refuted by OOS(`V>=26`) |
| F13 | S1 Form | Logistic `a0/(1+exp(c0+c1*V))` | OOS(`V>=26`)=0.395 vs 0.251 (`p=2.2e-4`) | C1=282.17 | 351.92 | No | C1, Pool, Net, AARE | Refuted by OOS(`V>=26`) |
| F14 | S1 Form | Shifted power `a0/(1+k*(V-v0)_+^p)` | RMSE=0.183, F1=0.232 | C1=278.17 | 348.72 | No | No | Inside band |
| F14b | S1 Form | Clipped linear `a0 - a1*V` | F1=0.370 vs 0.232 | C1=281.91 | 351.73 | No | C1, Pool, Net, 5 bks | Refuted by F1/RMSE |
| F14c | S1 Form | Quadratic rational `1/(1+k1*v+k2*v^2)` | F1=0.334 vs 0.232 | C1=270.74 | 342.80 | No | C1, Net, NORD | Refuted by F1/RMSE |
| F15a | S1 Loss | Huber robust loss (shared `p=2.65`) | F1=0.232 | C1=278.08 | 348.66 | No | No | Inside band |
| F15b | S1 Loss | `soft_l1` robust loss (indep `p_b`) | RMSE=0.183, F1=0.232 | C1=278.51 | 349.00 | No | AARE-HY=25.79 | Same as F11 |
| F16a | S1 Subset | 15:00 snapshots only (`p=2.65`) | F1=0.232 | C1=278.39 | 348.91 | No | No | Inside band |
| F16b | S1 Weights | High-vol weighted (`w=(V/Vm)^2`) | F1=0.231 | C1=278.38 | 348.89 | No | No | Inside band |
| F17a/b | S1 Noise | MC intraday peak (obs / proc noise) | Same fit | C1=278.99 / 278.43 | 349.37 / 348.93 | No | No | Inside band |
| F18a | S2 Censor | Clipped dur `(V-14)_+` (`q=2.50, v0=9.14`) | RMSE=0.2157, OOS=0.259 (beats base) | C2=125.67 | 347.66 | No | No | Inside band |
| F19 | S2 Weights | MV-weighted NLS | RMSE=0.217, F2=0.243 | C2=126.16 | 348.15 | No | No | Inside band |
| F20a/b | S2 Loss | Huber / `soft_l1` robust NLS | RMSE=0.217, F2=0.244 | C2=126.67 / 126.53 | 348.66 / 348.52 | No | No | Inside band |
| F21a | S2 Const | Fixed `v0=14.0` (`q=1.65`) | OOS(`V>=30`)=0.640 vs 0.275 (`p<1e-30`) | C2=99.02 | 321.01 | No | C2, Pool, all 6 bks | Refuted by OOS(`V>=30`) |
| F21b | S2 Const | Fixed `v0=12.2=min(V)` (`q=1.95`) | OOS(`V>=30`)=0.403 vs 0.275 (`p=2e-14`) | C2=108.80 | 330.79 | No | C2, Pool, all 6 bks | Refuted by OOS(`V>=30`) |
| F21c | S2 Const | Fixed `v0=10.0` (`q=2.34`) | RMSE=0.218, F2=0.243 | C2=120.90 | 342.89 | No | No | Inside band |
| F21d | S2 Const | Pure power `v0=0` (`q=4.10`) | OOS(`V>=30`)=0.710 vs 0.275 (`p<1e-30`) | C2=164.24 | 386.23 | No | C2, Pool, all 6 bks | Refuted by OOS(`V>=30`) |
| F22a/b | S2 Form | Fixed `q=2.0` / `q=3.0` power law | OOS(`V>=30`)=0.374 / 0.360 (`p<=6e-11`) | C2=108.91 / 140.05 | 330.89 / 362.04 | No | C2, Pool, books | Refuted by OOS(`V>=30`) |
| **F22c** | **S2 Form** | **General Quadratic OLS in `(V-14)`** | **OOS(`V>=30`)=0.284 vs 0.275 (`p=0.395`)** | **C2=112.78** | **334.77** | **No** | **C2, Pool, Exp, 5 bks** | **UNREFUTED (OOB)** |
| F23 | S2 Form | General Cubic OLS in `(V-14)` | OOS(`V>=30`)=0.254 vs 0.275 (`p=0.010`) | C2=120.97 | 342.95 | No | No | Inside band |
| **F24** | **S2 Form** | **Softplus power (`q=2.0, v0=12.9, s=3.5`)** | **Beats base: AIC -84, BIC -76, OOS 0.268** | **C2=115.85** | **337.84** | **No** | **C2, Pool, Exp, 4 bks** | **UNREFUTED / BEATS BASE (OOB)** |
| F25 | S2 Form | Exponential convexity | OOS(`V>=30`)=0.729 vs 0.275 (`p=7e-38`) | C2=187.13 | 409.12 | No | C2, Pool, all 6 bks | Refuted by OOS(`V>=30`) |
| F26a/b | S2 Form | Separate `q_lev, q_ww` / per-book NLS | RMSE=0.217, F2=0.244 / 0.240 | C2=126.05 / 126.35 | 348.04 / 348.34 | No | None / SUD, AARE | F26b minor OOB |
| **F28** | **S3 Form** | **Hill generalized MM (per-book `n`)** | **Beats MM RMSE 1.338, F3 1.325, OOS `p=0.79`** | **C3=21.79%** | **348.28** | **No** | **C3=21.79%, RHEIN** | **UNREFUTED / BEATS MM (OOB)** |
| **F29** | **S3 Form** | **Exponential saturation `tmax*exp(-psi*L/H)`** | **RMSE 1.355 vs 1.340, OOS(`H<=150`) `p=0.091`** | **C3=16.99%** | **361.29** | **No** | **C3, Pool, Net, 5 bks** | **OOS-UNREFUTED (OOB)** |
| **F29b** | **S3 Form** | **Log-linear OLS `log(th)=a+b*(L/H)`** | **RMSE 1.359, OOS(`H<=150`) `p=0.096`** | **C3=17.08%** | **361.03** | **No** | **C3, Pool, Net, 5 bks** | **OOS-UNREFUTED (OOB)** |
| F30 | S3 Form | Logit link `logit(th)=a+b*(L/H)` | All `p=2.2e-4`, AIC +92 (OOS `p=0.070`) | C3=14.53% | 367.74 | No | C3, Pool, Net, all 6 | Weakly refuted in-sample |
| F31a/b | S3 Est | Lineweaver-Burk OLS / WLS (`w=y^4`) | RMSE=1.341 / 1.347 | C3=21.31% / 21.44% | 348.73 / 348.32 | No | No | Inside band |
| F32a | S3 Form | Separate elasticities `L^a / H^b` | Beats MM RMSE 1.337, F3 1.319 (OOS `p=0.032`) | C3=21.37% | 349.56 | No | NORD, RHEIN | OOS marginally worse |
| F32b | S3 Form | Cobb-Douglas `log(th)~log(H)+log(L)` | All `p=1.2e-5`, OOS `p=0.032`, AIC +146 | C3=29.28% | 327.09 | No | C3, Pool, Net, 5 bks | Refuted by data |
| F33 | S3 Loss | Huber robust MM | RMSE=1.340, F3=1.331 | C3=21.38% | 348.50 | No | No | Inside band |
| **F34** | **S3 Subset** | **Delivery/IMM days only MM** | **Beats MM on F3 (1.303 vs 1.335 pp)** | **C3=22.01%** | **346.77** | **No** | **C3=22.01%, Net** | **UNREFUTED (OOB)** |
| F35 | S3 Spec | Pool-total demand `L_pool / H` MM | RMSE=2.149 vs 1.340, F3=2.477 vs 1.335 | C3=21.19% | 348.60 | No | C3, SUD-CR | Refuted by data |
| F36 | Rounding | Intermediate 2-dp rounding | Exact | 278.09 / 126.67 / 21.32% | 348.67 | No | No | Inside band |
| F37 | Rival | Rigorous standard (`kappa=0`, standalone OLS, lin enc) | F1=1.795, F2=3.457, F3=4.221 (8.48x) | 214.18 / 57.67 / 36.90% | 194.10 | Yes (5/6) | All | Refuted by F1-F3 (8.48x) |
| F38 | Rival | Direct EOD / 2026 peak / 2026 mean | F1=2.856, F2=2.316, F3=4.442 (8.46x) | 180.94 / 43.98 / 40.90% | 150.22 | Yes (5/6) | All | Refuted by F1-F3 (8.46x) |
| F39 | Rival | Over-correction / zero clearance + zero offset | F1=7.113, F2=3.966, F3=38.375 (25.27x) | 445.74 / 115.59 / 0.00% | 561.33 | Yes (3/6) | All | Refuted by F1-F3 (25.27x) |
| COMBO-HI | Combo | `F03a + Base S2 + Logit S3` | Worst-case high combo | 328.13 / 126.67 / 14.53% | 411.13 | No | All | SUD=59.34 < 60, AARE=29.91 < 35 |
| COMBO-LO | Combo | `Base S1 + Quad OLS S2 + Cobb S3` | Worst-case low combo | 278.08 / 112.78 / 29.28% | 313.20 | No | All | NORD=67.01, JURA=68.54 >= 60 |

**Bootstrap 95% CIs of author's own baseline estimators:**
- S2 week-cluster bootstrap (`100` resamples): `C2 in [124.91M, 152.71M]` (`std = 6.65M`) vs stated band `[118.12M, 128.38M]`.
- S3 day bootstrap (`400` resamples): `C3 in [20.90%, 21.70%]` (`std = 0.22 pp`) vs stated band `[21.25%, 21.65%]`.

---

## Fix (Exact Surgical Changes Required)

No redesign or stump weakening is required. The 6-book tier decision and all three analytical stumps hold cleanly; apply these four targeted fixes and re-run determinism mode:

1. **Pin `VOL_SCALE_2027` basis in `target/limmat_liquidity_reserve_policy_2027.pdf` (Section 2.1, plus minor clarifications in Sections 2.3 and 1.2):**
   - **Section 2.1:** Add one sentence defining the schedule projection basis (the WHAT, without naming any estimation method): `"Under the 2027 schedule basis, historical hourly variation-margin call and return cash flows scale solely by each book's 2027 notional multiplier (sched_notional_2027), while the 2027 projected market volatility scaling multiplier (1.18x) applies strictly to the daily market volatility index series."`
   - **Section 2.3:** Add `"standing baseline reserve"` alongside deliveries, auctions, and IMM rolls: `"Free cross-margin headroom on any day equals K_pool minus total encumbered collateral reserved for the standing baseline reserve, scheduled exchange deliveries, sovereign auctions, and quarterly IMM rolls."`
   - **Section 1.2 (or day-252 CSV dates):** Reconcile the date label `30 December 2026` in Section 1.2 with trading day 252 (`2027-01-01` / `2026-W52` in the 7 time-series CSVs) so the policy dates and CSV date span match literally.
2. **Widen the honest estimation bands in `submission.md` (and regenerated deliverables / generator variant battery) so all unrefuted honest models and sampling CIs land inside band:**
   - Include `Softplus_pow` (`F24`), `Quad_OLS_deg2` (`F22c`), `Clipped dur` (`F18a`), `Indep-p S1` (`F11`), `Hill_MM` (`F28`), `Exp_sat` / `LogLin` (`F29/F29b`), and `MM_deliv_only` (`F34`) in the variant battery used to set bands:
     - `C1`: at least `277.5 to 279.5M` (preserving massive separation from `214.18M` constant-rate and `180.94M` EOD).
     - `C2`: at least `112.5 to 133.5M` (or `112.5 to 135.5M`, covering `Quad OLS 112.78`, `Softplus 115.85`, `Cubic OLS 120.97`, `Base 126.67`, and +1 SE sampling uncertainty, while remaining >54M above `57.67M` standalone / `58.18M` linear-parent shortcuts).
     - `C3`: at least `16.9% to 22.1%` (covering `Exp_sat 16.99%`, `LogLin 17.08%`, bootstrap lower `20.90%`, `Base 21.32%`, `Hill 21.79%`, `Deliv-only 22.01%`, while remaining >14.8 pp below `36.90%` linear-encumbrance and `40.90%` 2026 mean shortcuts).
     - Propagate the expanded component variant battery consistently to `Pool Net VM Draw`, `Expand-Tier Subtotal`, `Total Pool Reserve`, and all six individual book uncertainty ranges (ensuring `AARE-HY` covers `25.79M` from `F11`, `ALPEN-IR` covers `73.04M` from `F22c` / `74.53M` from `F24`, and `RHEIN-FX` covers `44.41M` from `F28`).
3. **Fix `submission.md` section heading levels for `holistic.py`:**
   - Change lines 1, 17, 41, and 47 of `ag_task1/submission.md` from H1 (`# Final Recommendation`, `# Supplementary Questions`, `# Critical Components`, `# Step-by-Step`) to H2 (`## Final Recommendation`, `## Supplementary Questions`, `## Critical Components`, `## Step-by-Step`) so `.claude/skills/determinism-check/holistic.py ag_task1 --mode determinism` exits 0.
4. **Optional minor polish on S1 grid (`F10`):** Use continuous optimization (`p = 2.7128`, `C1 = 278.57M`) or document the exact profile grid used for `p = 2.650` in `Step-by-Step` (both sit well inside band).
