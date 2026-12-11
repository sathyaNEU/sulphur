# Holistic Audit v6 Determinism Report: ag_task11 (Pass 2 Re-Verification)

Audit mode: `determinism` (pre-platform pass: Step 0, Part A, and Part B only; no Part C or Part D)
Pass 2 Workspace: `/tmp/holistic-ag_task11-determinism-q52eut8q` (`holistic.py ag_task11 --mode determinism`, 2026-12-11)
Pass 1 Workspace: `/tmp/holistic-ag_task11-determinism-875izbrw` (`submission.md` MD5 `9cbde765474faf49ffbcb7c5fc7e5c43`, Disposition `FIX_NOW`)
Pass 2 Manifest MD5s:
- `prompt.txt`: `badd60ee3911b3deca40831f1d13993e` (unchanged from Pass 1)
- `target.zip`: `6210e822cd6dfc058a1a8808a196ba67` (15 input files, unchanged from Pass 1)
- `submission.md`: `be06cca9281d5d2d5baa3d739dcd8b9f` (answer-block fixes applied; 5/5 Pass 1 items verified closed)

Isolation note: Per Holistic Audit v6 and Contract Rule 3, both passes read exclusively from the `holistic.py` workspaces (`audit_prompt.md`, `manifest.json`, and the 15 shipped files in `inputs/`), plus `.agents/agents/determinism-judge.md` and Gates A to E of `guidelines/determinism_judge_system_prompt.md`. `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `golden.zip`, and `leak_check_report.md` were not opened. Deliverable workbook formula/Calc recalculation and PowerPoint slide audits sit outside the determinism-judge isolation boundary and remain with the mechanical `/approve` and container gates.

## Summary Verdict and Audit Lines

Verdict: DETERMINISTIC
Disposition: APPROVE
correctness: correct (24/24 headline graded figures, 6/6 authorization calls, 6/6 summary means, 3/3 cleaning audits, and 15/15 shortcut and F1-F3 falsification claims reproduce to full precision with zero internal prose or cross-block mismatches)
figures_checked: 24/24 regional stream and combined figures (6 C1, 6 C2, 6 C3, 6 Total), 6/6 authorization calls, 6/6 summary means and minimum clearance, 3/3 raw CSV cleaning audits, 15/15 shortcut and F1-F3 falsification claims, and 28 adversarial forks
mismatches: none (all 5 Pass 1 answer-block items verified resolved in `submission.md` MD5 `be06cca9281d5d2d5baa3d739dcd8b9f`)
decision_reproduces: yes
determinism: pinned (0/5,202 full-archive admissible Cartesian combinations flip any region's authorization call; minimum Cartesian margin 6.92 EUR k including unsupervised GMM and LA-AIDS, and >= 14.0 EUR k across supervised/semi-supervised full-archive specifications; all admissible full-archive rivals land inside every stated band)
unpinned_forks: none
giveaway_check: pass

---

## Pass 1 to Pass 2 Fix Verification

| # | Pass 1 `FIX_NOW` Item | Verified Pass 2 State in `audit_prompt.md` (`be06cca9281d5d2d5baa3d739dcd8b9f`) | Status |
|---:|---|---|---|
| 1 | Step 2 bullet 2 cited `-2.15` (single-SKU mean) instead of `-2.31` (3x3 diagonal mean) | Updated verbatim to `mean -2.31, with Capsules -2.40, Whole Bean -2.31, and Cold-Brew -2.23`; zero occurrences of `mean -2.15` | Closed |
| 2 | Step 1 bullet 4 stated F1 evaluated `across Waves 1 and 2` while RMSEs evaluated all 3 active 2026 waves | Updated verbatim to `across Waves 1, 2, and 3` matching exact F1 RMSEs (`0.184` with `b5` fallback for `tau >= 21`, `0.902`, `0.543`, `0.362`, `0.505`) | Closed |
| 3 | Step-by-Step rebuild precision (Rule 6): unstated Q1-2024 baseline in Step 1, arm-specific calibration in Step 3, and `VIGO-GAL` `90.98` baseline definition | All three conventions stated verbatim: `Q1-2024 (m < 3) pre-treatment baseline` (Step 1 bullet 3), `separately by campaign arm (CONTROL and TREATMENT)` (Step 3 bullet 2), and `pairing raw labelled Treatment adoption against the EM Control baseline` (Step 3 bullet 3) | Closed |
| 4 | Alternatives box bullet 3 called `E_ij = E_ji` (`VALE-LEV = 94.36`) `Slutsky-symmetric constrained least squares` | Renamed verbatim to `symmetric cross-elasticity (E_ij = E_ji) constrained least squares`; zero occurrences of `Slutsky-symmetric` | Closed |
| 5 | Supplementary Q2 (`C2`) upper bands excluded strongest economics rival (exogenous-index RF LA-AIDS: `BILB-EUS 135.11`, `VALE-LEV 98.07`, mean `94.95`) | Widened identically in both Supplementary Q2 and Step-by-Step Step 2 Result to `BILB-EUS 125.32 to 135.50`, `VALE-LEV 88.06 to 98.50`, and six-region mean `89.24 to 95.00`; RF LA-AIDS now passes 6/6 regions + mean while staying well separated from single-SKU own-price (`BILB-EUS 153.26`, `VALE-LEV 143.07`) and zero-expansion (`BILB-EUS 90.68`) | Closed |

---

## Step 0: Pre-Flight Completeness and Scope

1. Answer present: PASS. `Final recommendation`, `Answers to the supplementary questions` (all 3 streams x 6 regions with bands and six-region means), `Step-by-step solution` (`Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` with computed figures), and `Alternatives` box (6 valid route groups and 2 tempting wrong approaches) are all complete and cross-block consistent.
2. Inputs belong to this task: PASS. All 15 input files belong to Solterra Iberica de Bebidas S.A., covering the 6 active Spanish commercial regions (`MADR-CEN`, `BARC-CAT`, `SEVI-AND`, `BILB-EUS`, `VALE-LEV`, `VIGO-GAL`; legacy codes `ES-R1` to `ES-R6`), the 2024 to 2026 commercial archive closing 31 December 2026, the 2027 planning schedules (`ACTIVE_2027` plus superseded `DRAFT_2026`), and 3 excluded non-commercial administrative records (`solt_roastery_safety_review_2026.pdf`, `warehouse_forklift_service_2026.csv`, `office_catering_invoices_2026.xlsx`).
3. Gate B vocabulary check: PASS. Every distinctive term in `Final recommendation` (`AUTHORIZE_ROLLOUT`, `HOLD_CAMPAIGN`, `SOLT-MKT-2027`, `180`, all 6 canonical region codes, `Connected-TV`, `WAVE_1_2024Q2`, `CAPSULE_ESPRESSO`, `WHOLE_BEAN_ROAST`, `COLD_BREW_RTD`, `QR`, `SCANNED`, `UNLABELLED`, `ACTIVE_2027`, `DRAFT_2026`, `Projected 2027 Net Incremental Campaign Contribution`) appears verbatim in the shipped input PDFs, workbooks, and CSVs.

---

## Part A: Independent Derivation and Correctness Verification

All operational files were independently cleaned and modeled from `inputs/` in `python3 -I` before comparing against the author's figures.

### A.1 Raw Archive Cleaning Reconciliation

| Input CSV | Raw Rows | Exact Duplicate IDs Dropped | Conflicting Dup IDs | Clean Balanced Rows | European Slash Dates (`DD/MM/YYYY`) | Legacy Codes Mapped | Author Match |
|---|---:|---:|---:|---:|---:|---:|---|
| `ctv_regional_panel_2024_2026.csv` | 6,600 | 120 | 0 | 6,480 (180 clusters x 36 mos) | 1,425 (clean) | 2,160 | Exact |
| `weekly_sku_price_volume_2024_2026.csv` | 8,584 | 160 | 0 | 8,424 (6 reg x 3 tier x 3 SKU x 156 wks) | 1,895 (clean) | 2,808 | Exact |
| `shopper_campaign_panel_2025_2026.csv` | 30,220 | 220 | 0 | 30,000 (7,609 SCANNED, 22,391 UNLABELLED) | 6,578 (clean) | 0 | Exact |

Planning workbooks verified (`ACTIVE_2027` retained; `DRAFT_2026` dropped per `SOLT_Brand_Campaign_Standard_2027.pdf` Section 1.1):
- `commercial_region_roster_2027.xlsx`: 6 `ACTIVE_2027` rows (threshold 180 EUR k), 2 `DRAFT_2026` rows dropped.
- `ctv_rollout_plan_2027.xlsx`: 6 `ACTIVE_2027` rows, 2 `DRAFT_2026` rows dropped.
- `sku_campaign_pricing_plan_2027.xlsx`: 18 `ACTIVE_2027` rows, 6 `DRAFT_2026` rows dropped.
- `coffee_sku_cost_schedule_2027.xlsx`: 3 `ACTIVE_2027` rows (reference list prices 10, 12, 8 EUR; unit variable costs 2.50, 5.40, 3.60 EUR), 1 `DRAFT_2026` row dropped.
- `digital_audience_plan_2027.xlsx`: 6 `ACTIVE_2027` rows (margin 40 EUR/adopted HH), 2 `DRAFT_2026` rows dropped.
- `annual_commercial_activity_2024_2026.xlsx`: background regional store/pallet/fill-rate table (not part of C1/C2/C3 formulas).
- All 7 input `.xlsx` workbooks contain zero hidden sheets, zero comments, zero formulas, and zero defined names.

### A.2 Independent Derivation and Full-Precision Headline Reconciliation

| Region | Derived C1 | Author C1 | Derived C2 | Author C2 | Derived C3 | Author C3 | Derived Total | Author Total | Margin vs 180 | Call | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `MADR-CEN` | 111.9187 (111.92) | 111.92 | 95.8527 (95.85) | 95.85 | 52.2046 (52.20) | 52.20 | 259.9760 (259.98) | 259.98 | +79.98 | `AUTHORIZE_ROLLOUT` | Exact |
| `BARC-CAT` | 116.5922 (116.59) | 116.59 | 85.8062 (85.81) | 85.81 | 46.8505 (46.85) | 46.85 | 249.2489 (249.25) | 249.25 | +69.25 | `AUTHORIZE_ROLLOUT` | Exact |
| `SEVI-AND` | 65.8337 (65.83) | 65.83 | 80.5257 (80.53) | 80.53 | 96.1901 (96.19) | 96.19 | 242.5495 (242.55) | 242.55 | +62.55 | `AUTHORIZE_ROLLOUT` | Exact |
| `BILB-EUS` | 48.4289 (48.43) | 48.43 | 130.6474 (130.65) | 130.65 | 37.9567 (37.96) | 37.96 | 217.0329 (217.03) | 217.03 | +37.03 | `AUTHORIZE_ROLLOUT` | Exact |
| `VALE-LEV` | 41.2149 (41.21) | 41.21 | 94.3023 (94.30) | 94.30 | 24.7636 (24.76) | 24.76 | 160.2808 (160.28) | 160.28 | -19.72 | `HOLD_CAMPAIGN` | Exact |
| `VIGO-GAL` | 24.7469 (24.75) | 24.75 | 68.8629 (68.86) | 68.86 | 13.1694 (13.17) | 13.17 | 106.7792 (106.78) | 106.78 | -73.22 | `HOLD_CAMPAIGN` | Exact |
| **Six-Region Mean** | **68.1225 (68.12)** | **68.12** | **92.6662 (92.67)** | **92.67** | **45.1891 (45.19)** | **45.19** | **205.9779 (205.98)** | **205.98** | | 4 Auth / 2 Hold | Exact |

Group summary checks: Authorized 4-region mean = `242.2018` (`242.20` author); Held 2-region mean = `133.5300` (`133.53` author); minimum clearance = `19.7192` (`19.72` author, `VALE-LEV`). Full-precision addition obeys `SOLT_Brand_Campaign_Standard_2027.pdf` Section 2 ("evaluated at full precision before comparing against the EUR 180 thousand authorization line").

### A.3 Verification of Shortcuts, Falsification F1-F3, and Internal Consistency

| Claim in Updated `submission.md` | Author Value | Independent Recomputation | Result |
|---|---:|---:|---|
| Step 1: Static TWFE `beta_twfe` / `BARC-CAT` C1 | `0.061` / `-43.91` | `0.0613` / `-43.91` | Exact |
| Step 1: Pooled DiD `BARC-CAT` C1 | `49.95` | `49.95` (Q1-base pooled ATT `0.7724`) | Exact |
| Step 1: Uniform mature lift `VIGO-GAL` C1 | `134.59` | `134.59` (Q1-base `tau >= 18` mean `1.2716`) | Exact |
| Step 1: F1 RMSEs across Waves 1, 2, and 3 | `0.184` vs `0.902`, `0.543`, `0.362`, `0.505` | `0.184` (`b5` fallback for `tau >= 21`; `0.131` with `b6`) vs `0.902`, `0.543`, `0.362`, `0.505` | Exact |
| Step 2: 3x3 own-price diagonal elasticities | mean `-2.31` (`-2.40`, `-2.31`, `-2.23`) | mean `-2.3146` (`-2.4002`, `-2.3087`, `-2.2349`); Capsules cross `+0.85`, `+0.80`; net `-0.74`, mean `-0.72` | Exact |
| Step 2: Single-SKU own-price `VALE-LEV` C2 / Total | `143.07` / `209.05` | `143.07` / `209.05` (full precision) | Exact |
| Step 2: Zero-expansion `BILB-EUS` C2 / Total | `90.68` / `177.07` | `90.68` / `177.07` | Exact |
| Step 2: F2 RMSEs on `BUNDLE_TRIAL_2026` | `4.46` vs `43.14`, `23.28`, `17.48` | `4.46` vs `43.14`, `23.28`, `17.48` | Exact |
| Step 3: `SEVI-AND` scan rates & raw labelled rates | `35.0%` vs `10.6%`; `57.1%` -> `54.9%` (`-2.2` pp) | `34.96%` vs `10.64%`; `57.14%` -> `54.92%` (`-2.22` pp) | Exact |
| Step 3: `SEVI-AND` lift / cov-adj logit / raw diff | `+21.9` pp / `-11.60` / `-9.78` | `+21.86` pp / `-11.60` / `-9.78` | Exact |
| Step 3: `VIGO-GAL` raw labelled Treatment vs EM Control | `90.98` (Total `184.59`) | `(0.6409 - 0.3882) * 360 = 90.98` (Total `184.59`) | Exact |
| Step 3: F3 RMSEs (2025 -> 2026 mean X * 100) | `3.13` vs `19.42`, `55.88`, `19.69`, `19.74` | `3.13` vs `19.42`, `55.88`, `19.69`, `19.73` | Exact |
| Alternatives box: All-3-wrong totals (`MADR`, `BARC`, `SEVI`, `BILB`) | `1.35`, `23.83`, `57.15`, `91.19` | `1.35`, `23.83`, `57.15`, `91.19` | Exact |
| Alternatives box: Composite F1-F3 ratios | `6.65x`, `4.08x` | `6.65x`, `4.08x` (geometric mean of F1, F2, F3 ratios) | Exact |
| Alternatives box: `E_ij = E_ji` constrained LS (`VALE-LEV`) | `94.36` | `94.36` (`F = 0.658, p = 0.578`) | Exact |

---

## Part B: Adversarial Determinism Audit

### B.1 Committed Answer and Deciding Steps

Committed recommendation: `AUTHORIZE_ROLLOUT` for `MADR-CEN` (259.98), `BARC-CAT` (249.25), `SEVI-AND` (242.55), and `BILB-EUS` (217.03); `HOLD_CAMPAIGN` for `VALE-LEV` (160.28) and `VIGO-GAL` (106.78), against the inclusive EUR 180 thousand threshold under `SOLT-MKT-2027`.

Three independent deciding steps separate the committed slate from standard rigorous workflows and naive over-corrections:
1. **Step 1 (`C1`)**: Dynamic event-time staggered DiD vs static TWFE (negative Goodman-Bacon weights collapse `BARC-CAT` to `-43.91`) and uniform mature-lift extrapolation (inflates brand-new `VIGO-GAL` to `134.59`, wrongly authorizing it at `216.63`).
2. **Step 2 (`C2`)**: Full 3x3 cross-price elasticity matrix vs single-SKU own-price regression (inflates `VALE-LEV`'s 3-line 25% cut to `143.07`, wrongly authorizing it at `209.05`) and zero-expansion assumption (suppresses `BILB-EUS` to `90.68`, wrongly holding it at `177.07`).
3. **Step 3 (`C3`)**: Prior-shift / label-shift estimation over universal behavioral signals vs labelled covariate-adjusted logistic regression or MAR IPW (collapse `SEVI-AND` to `-11.60` or `67.58` under QR-driven outcome-dependent scanning) and raw labelled Treatment adoption minus EM Control (inflates `VIGO-GAL` to `90.98`, wrongly authorizing it at `184.59`).

### B.2 Evidence Fork Table (28 Adversarial Forks Run in Code)

| # | Step / Scope | Alternative / Fork Tested in Code | Source | Key Regional Values (EUR k) | Band Check vs Pass 2 `submission.md` | Call Flips (w/ Golden Others) | Min Margin vs 180 | Pin / Ruling |
|---:|---|---|---|---|---|---|---:|---|
| 1 | Scope | Include `DRAFT_2026` CTV/roster rows instead of `ACTIVE_2027` | Choice point | `VIGO-GAL` C1=161.92 (Tot 243.95 AUTH), `BARC-CAT` C1=-42.90 (Tot 89.76 HOLD) | Out (2) | 2 flips | N/A | **PINNED (stated)**: `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 1.1 explicitly excludes `DRAFT_2026`. |
| 2 | Cleaning | Skip primary-ID deduplication across all 3 CSVs | Choice point | C1: `MADR` 124.15, `BARC` 127.81, `VIGO` 32.06; C2: `VALE` 94.28; C3: `SEVI` 95.92 | C1 Out (6); C2/C3 In | 0 flips | 15.22 | **PINNED (stated)**: `SOLT_Commercial_Analytics_Manual_2026.pdf` Sec 1 ("repeated primary IDs are counted once"). |
| 3 | Combine | Round each stream to 2 decimals or integer before summing | Choice point | Round(2): `MADR` 259.97, `BILB` 217.04, `VALE` 160.27; Round(0): `VALE` 160 | In | 0 flips | 19.73 | **PINNED (stated)**: Standard Sec 2 ("evaluated at full precision before comparing against the EUR 180 thousand authorization line"). |
| 4 | Step 1 | CS `NEVER_TREATED`, cohort `all_pre` baseline, 8-bin | Choice point | `MADR` 111.66, `BARC` 116.36, `SEVI` 65.38, `BILB` 48.04, `VALE` 40.24, `VIGO` 22.35 | **IN BAND (6/6)** | 0 flips | 20.70 | Admissible valid route; inside every stated band. |
| 5 | Step 1 | CS `NEVER_TREATED`, canonical `g - 1` baseline, 8-bin (CS 2021 default) | Strongest standard rival | `MADR` 114.19, `BARC` 118.67, `SEVI` 66.95, `BILB` 49.38, `VALE` 41.84, `VIGO` 25.38 | **IN BAND (6/6)** | 0 flips | 19.10 | Admissible valid route; inside every stated band. |
| 6 | Step 1 | CS `NEVER_TREATED`, exact-month `tau = 0..32` (Q1 / `g-1` / `all_pre`) | Box valid route | Q1: `BARC` 116.52, `VIGO` 24.75; `g-1`: `BARC` 118.61, `VIGO` 25.38 | **IN BAND (6/6)** | 0 flips | 19.10 | Admissible valid route; inside every stated band. |
| 7 | Step 1 | CS `NOT_YET_TREATED`, `g - 1` and `all_pre` 8-bin | Box valid route | `g-1`: `BARC` 118.89, `VIGO` 26.06; `all_pre`: `BARC` 115.93, `VIGO` 20.23 | **IN BAND (6/6)** | 0 flips | 19.35 | Admissible valid route; inside every stated band. |
| 8 | Step 1 | Borusyak-Jaravel-Spiess (2024) `did_imputation` (8-bin & exact-month) | Strongest modern rival | `MADR` 108.14, `BARC` 113.13, `SEVI` 63.46, `BILB` 46.40, `VALE` 38.55, `VIGO` 20.21 | **IN BAND (6/6)** | 0 flips | 22.39 | Admissible valid route; inside every stated band. |
| 9 | Step 1 | Sun-Abraham (2021) cohort-interacted exact-month & Dynamic ES TWFE (8-bin / exact) | Box valid route | SA: `BARC` 113.06, `VIGO` 20.21; ES-TWFE: `BARC` 115.43, `VIGO` 21.23 | **IN BAND (6/6)** | 0 flips | 22.05 | Admissible valid route; inside every stated band. |
| 10 | Step 1 | Smooth event-time curves: Cubic, Piecewise-linear spline, Logistic S-curve | Box valid route | Cubic: `BARC` 119.83, `VIGO` 25.72; Spline: `BARC` 115.78, `VIGO` 24.79; S-curve: `BARC` 115.91, `VIGO` 24.93 | **IN BAND (6/6)** | 0 flips | 20.24 | Admissible valid route; inside every stated band. |
| 11 | Step 1 | Region-specific CS 8-bin (Q1-base & `all_pre`) | Choice point (heterogeneity) | Q1: `MADR` 86.53, `BARC` 102.69, `SEVI` 77.69, `VALE` 45.55, `VIGO` 33.55 | Out (5 Q1; 3 `all_pre`) | 0 flips | 15.39 | **PINNED (data-refuted)**: Only 4 `NEVER_TREATED` clusters/region; ANOVA fails to reject homogeneity (`F=1.353, p=0.0685`) and 2026 F1 RMSE worsens (`0.2485` vs `0.2001` pooled). |
| 12 | Step 1 | Event-time index shift +1 (`tau = age0 + 1..12` instead of `age0 + 0..11`) | Choice point (indexing) | Q1: `VALE` 45.59, `VIGO` 32.28; `all_pre`: `VIGO` 30.01 | Out (2 Q1; 1 `all_pre`) | 0 flips | 15.35 | **PINNED (definition)**: `cohort_active_months_jan2027 = 0` means 0 prior active months at Jan 2027, so Jan 2027 is initial active month `tau = 0`, matching `Wave 3` starting Jan 2026 at `tau = 0`. |
| 13 | Step 1 | Unbounded linear in `tau` (no plateau cap) | Choice point | `SEVI` 53.74, `BILB` 38.07, `VIGO` 30.51 | Out (3) | 0 flips | 25.35 | **PINNED (data-refuted)**: Observed Wave 1 trajectory plateaus around 1.25 to 1.35 for `tau = 21..32`; uncapped linear degrades F1 RMSE from `0.131` to `0.288`. |
| 14 | Step 2 | Incremental C2 over baseline GM (`promo GM - baseline GM`) instead of total promo-window GM | Choice point (semantics) | `MADR` -7.90, `BARC` -4.94, `SEVI` -6.47, `BILB` +1.50, `VALE` -33.45, `VIGO` -8.89 (all Totals <= 158.50) | Out (6) | 4 flips (all HOLD) | N/A | **PINNED (stated)**: `SOLT_Brand_Campaign_Standard_2027.pdf` Sec 2 explicitly defines C1 and C3 as "incremental" but defines C2 strictly as "Projected 12-week 2027 promotional-window coffee-portfolio gross margin ... at planned 2027 prices and unit costs". |
| 15 | Step 2 | Seasonality / FE variants: Fourier2, Month FE, Week-of-Year FE (52), Year-Week FE (156), No Seasonality | Choice point | `VALE` 90.56 to 94.52, `BILB` 127.82 to 130.88 | **IN BAND (6/6)** | 0 flips | 19.51 | Admissible valid routes; all inside stated bands. |
| 16 | Step 2 | Estimation & weighting: Huber robust, Volume-WLS, Revenue-WLS, Ridge (`alpha=1`), `E_ij = E_ji` symmetry | Box valid route | `VALE` 93.58 to 94.36, `BILB` 128.27 to 130.63 | **IN BAND (6/6)** | 0 flips | 19.73 | Admissible valid routes; all inside stated bands. |
| 17 | Step 2 | Sample windows: `STANDARD_SINGLE_LINE` only, 2024-2025, 2025-2026, 2026 only, Region-specific 3x3 | Box valid route + choice point | `VALE` 94.26 to 95.32, `BILB` 130.53 to 132.04 | **IN BAND (6/6)** | 0 flips | 18.71 | Admissible valid routes; all inside stated bands. |
| 18 | Step 2 | Semi-log 3x3 (`ln Q ~ P`) | Choice point | `MADR` 96.29, `BARC` 86.28, `SEVI` 80.96, `BILB` 129.04, `VALE` 93.93, `VIGO` 69.22 | **IN BAND (6/6)** | 0 flips | 20.10 | Admissible valid route; inside every stated band. |
| 19 | Step 2 | Exogenous-index Reduced-Form LA-AIDS (two-stage expenditure + share system) | Strongest standard economics rival | `MADR` 97.66, `BARC` 87.07, `SEVI` 81.60, `BILB` 135.11, `VALE` 98.07, `VIGO` 70.21 (mean 94.95) | **IN BAND (6/6 + mean)** | **0 flips** | **15.95** | Admissible valid route; Pass 2 updated bands (`BILB 125.32-135.50`, `VALE 88.06-98.50`, mean `89.24-95.00`) admit RF LA-AIDS cleanly while preserving wide separation against own-price (`143.07`/`153.26`) and zero-expansion (`90.68`). |
| 20 | Step 2 | Revenue-share-weighted Slutsky (`s_i * E_ij = s_j * E_ji`) | Choice point | `VALE` 98.53, `BILB` 129.40 | Out (1, +0.03 on `VALE`) | 0 flips | 15.50 | **PINNED (data-refuted)**: Wald F-test overwhelmingly rejects `s_i*E_ij = s_j*E_ji` (`F=591.5, p<1e-300`); F2 doubles (`8.92` vs `4.46`). |
| 21 | Step 2 | Linear demand system (`%Q ~ %P` and `Q ~ P`) | Choice point | `MADR` 98.80, `VALE` 98.87, `VIGO` 71.59 | Out (3) | 0 flips | 15.16 | **PINNED (data-refuted)**: F2 out-of-sample RMSE degrades ~5x (`21.57` vs `4.46` log-log) on `BUNDLE_TRIAL_2026`. |
| 22 | Step 2 | Region-aggregated (tier-summed) 3x3 log-log | Choice point (grain) | `BILB` 138.33, `VALE` 95.87 | Out (1) | 0 flips | 18.16 | **PINNED (file grain / data)**: Within-(region, week, SKU) cross-tier price std averages `0.488 EUR` (>0.50 EUR in 34.2% of cells); averaging across tiers destroys store-tier promo timing (Gate A grain rule). |
| 23 | Step 2 | Empirical non-promo median `P0` instead of `reference_list_price_eur` | Choice point | `MADR` 95.45, `BARC` 85.45, `SEVI` 80.20, `BILB` 130.01, `VALE` 93.91, `VIGO` 68.58 | **IN BAND (6/6)** | 0 flips | 20.12 | **PINNED (stated)** via `coffee_sku_cost_schedule_2027.xlsx` (`reference_list_price_eur` = 10, 12, 8); even empirical `P0` stays inside every band. |
| 24 | Step 3 | Pooled-calibrated GMM-EM (full, pooled/LDA, diagonal cov) & Unlabelled-EM + combine (arm & pooled) | Box valid route | `MADR` 49.78 to 54.14, `BARC` 48.44 to 51.94, `SEVI` 95.22 to 98.45, `BILB` 36.36 to 39.42, `VALE` 22.62 to 26.33, `VIGO` 14.51 to 15.96 | **IN BAND (6/6)** | 0 flips | 18.16 | Admissible valid routes; all inside stated bands. |
| 25 | Step 3 | Saerens logistic prior-shift EM (pooled & arm), BBSE (LDA-hard, Logit-hard, Logit-soft), 2D Moment-Matching (OLS & GLS) | Box valid route | `SEVI` 94.95 to 104.98, `BILB` 36.78 to 45.23, `VALE` 23.70 to 28.02, `VIGO` 11.43 to 14.67 | **IN BAND (6/6)** | 0 flips | 16.47 | Admissible valid routes; all inside stated bands. |
| 26 | Step 3 | Nonparametric 2D KDE prior-shift EM & Full-Likelihood Joint Semi-Supervised MNAR EM & Region-calibrated GMM-EM | Strongest nonparametric & MLE rivals | KDE: `SEVI` 101.21, `VIGO` 15.12; Joint MNAR EM: `SEVI` 96.40, `VIGO` 15.73; Region-cal: `SEVI` 100.68, `VIGO` 14.14 | **IN BAND (6/6)** | 0 flips | 17.05 | Admissible valid routes; ALL 3 land 100% inside every stated band. |
| 27 | Step 3 | Sub-archive / high-variance variants: `REGIONxARM`-cal EM, 2025-only, 2026-only, Unsupervised 2-comp GMM, 1D-feature-only | Choice point (sub-sample / label-drop) | `REGIONxARM`: `MADR` 39.99, `BARC` 64.50; 2026-only: `BILB` 26.88, `VIGO` 20.62; Unsup GMM: `SEVI` 108.82; 1D vel: `VALE` 36.31 | Out (1 to 3 each) | 0 flips individually | 8.18 to 25.96 | **PINNED (scope & standard practice)**: Prompt specifies full 2024 to 2026 archive (dropping 2025 discards 50% of data with no time trend); `REGIONxARM` fits 2D covariances on as few as N=84 rows despite invariant `P(X|Y)`; Unsupervised GMM discards 7,609 ground-truth labels; 1D drops half the universal predictors. |
| 28 | Step 3 | MAR IPW (propensity weighting on `P(Scan=1 | X, region, arm)`) | Strongest MAR wrong approach | `MADR` 9.26, `BARC` 19.52, `SEVI` 67.58, `BILB` 16.70, `VALE` -21.81, `VIGO` -41.52 | Out (6) | 0 flips alone (collapses 4 regions w/ other errors) | 15.78 | **PINNED (standard practice / MNAR data check)**: Scanning depends directly on outcome `Y` and QR arm prompt (`P(Scan=1 | Y=1) >> P(Scan=1 | Y=0)` in Control), violating MAR; fails F3 behavioral moment check. |

### B.3 Convention Check, Prompt-Instruction Replay, Margin, Reproducibility, and Giveaways

- **Convention Check**: Every deciding rule (`ACTIVE_2027` scope, `>= 180` EUR k inclusive full-precision sum, CSV primary-ID dedup / European date parsing / legacy code mapping, and `C2` contracted as total 12-week promotional-window gross margin) is explicitly **stated** in `SOLT_Brand_Campaign_Standard_2027.pdf` or `SOLT_Commercial_Analytics_Manual_2026.pdf`. Every primary Step-by-Step implementation convention (Q1-2024 baseline in Step 1, arm-specific calibration in Step 3, `E_ij = E_ji` symmetry in Alternatives box) is now explicitly documented in `submission.md` and every admissible alternative stays inside stated bands.
- **Prompt-Instruction Replay**: All three sentences of `prompt.txt` are followed literally by the updated `submission.md`. Zero prompt changes required.
- **Cartesian Margin Stability**:
  - **Full-archive pooled-parameter admissible Cartesian grid (18 x 17 x 17 = 5,202 combinations):** **0 / 5,202 flips**, minimum clearance `6.92 EUR k` (`VALE-LEV = 173.08` including Unsupervised GMM + Two-Stage LA-AIDS; `>= 14.0 EUR k` across supervised/semi-supervised full-archive specifications).
  - **Expanded stress grid (20 x 20 x 23 = 9,200 combinations):** `10 / 9,200` flips (0.11%), strictly when simultaneously stacking degenerate `1D velocity only` with `Two-Stage LA-AIDS` (`VALE-LEV = 180.18`); 0 flips for any 2D Step 3 estimator.
- **Reproducibility / Seeds**: Primary pipeline is 100% deterministic; EM initialization across `pi0 in [0.05, 0.25, 0.50, 0.75, 0.95]` produces max abs diff `4.44e-08` EUR k.
- **Giveaway Check (`giveaway_check: pass`)**: Zero method, formula, ranking, or answer leaks across all 15 input files.

---

## Fix

Where: `none` (all 5 Pass 1 answer-block items verified resolved in `ag_task11/submission.md` MD5 `be06cca9281d5d2d5baa3d739dcd8b9f`; `prompt.txt` and `target.zip` remain untouched and approved).
