# Determinism Check Report (Pass 2): `ag_task2`

- **Audit Mode:** Holistic Audit v4 (`determinism` mode: Step 0, Part A, and Part B ONLY, supplemented by Gates A to E; no difficulty pricing)
- **Workspace:** `/tmp/holistic-ag_task2-determinism-i63q66i9`
- **Verdict:** `DETERMINISTIC` (`SOLUTION_WRONG`)
- **Disposition:** `FIX_NOW` (solution-only repair: widen 6 cross-specification band endpoints in `submission.md` and golden deliverables to encompass AIC/BIC-superior parsimonious survival specifications, and correct 3 minor diagnostic reporting discrepancies in Supplementary Question 3; `prompt.txt` and `target.zip` remain byte-identical, no model rerun required)

## Manifest MD5s

- `prompt.txt`: `cec46564330d5684239039a6860d82fa`
- `target.zip`: `ac6507a3bef7ab9d372e16012856e8b6`
- `submission.md`: `03ee098019b2de8cfdaa7304d9d31a24`
- `input_files`: 15

## Summary Checklist

- **correctness:** `mostly_correct_with_minor_diagnostic_errors` (all 28 district register cells, all 6 regional/subtotal figures, all 7 municipal grant tiers, all 3 drop-one ablations, all 3 rejected route counts, and all Step-by-Step counts/parameters reproduce exactly; 3 minor errors in Supplementary Question 3 diagnostics/wording)
- **figures_checked:** 82 (28 district register cells, 6 regional/subtotal totals, 7 grant tiers, 13 honest bands, 3 drop-one ablations, 3 rejected routes with 13 district figures, 14 F1/F2/F3 RMSEs, 4 composite ratios, 8 parameter perturbations, plus 19 Step-by-Step intermediate counts and model coefficients)
- **mismatches:** 4 solution-only items (3 minor diagnostic/text items in Supp Q3 + 6 band endpoints excluding AIC/BIC-superior S1 models):
  1. Direct route composite ratio reported as `37.52 times` vs computed `33.86 times` (author accidentally substituted `F1_over = 61.45 pp` instead of `F1_direct = 22.02 pp`).
  2. F2 binomial sampling-error reference floor reported as `0.85 pp` vs empirical 14-stratum `c_obs` RMS binomial SE `1.10 pp` (`1.01 pp` weighted; `0.88 pp` for `c_rand`), and F3 exact Logit MLE calibration RMSE is `0.77 pp` (`0.7739 pp`, author reports `0.80 pp`) with broad-dormancy `q <= 8` at `53.82 pp` (`53.8154 pp`, author reports `53.81 pp`).
  3. Supp Q3 cites "all 6 independent +/-20% parameter perturbations" while naming 4 parameters (`4 x 2 = 8` perturbations; all 8 preserve all 7 grant tiers).
  4. Stated cross-specification bands exclude three S1 survival models that strictly beat free-gamma Weibull on AIC and BIC and pass the LRT (`Exponential MLE`, `Exponential WNLS`, `Weibull Pooled-Gamma MLE`, plus `Per-District AIC-Optimal` over 5 families) on 5 districts and the Expansion subtotal by 15 to 298 enterprises (all 7 grant tiers still agree identically).
- **decision_reproduces:** `yes` (all 7 municipal grant tier assignments reproduce identically across every competitive specification, all 54 core cross-product combinations, and all 8 independent +/-20% parameter perturbations)
- **determinism:** `pinned_task_narrow_solution_bands` (all task estimands, filters, crosswalks, thresholds, and `count_band_low`/`count_band_high` semantics in `steiermark_register_standard_2027.pdf` Sec 5.1 are cleanly pinned; 0 unpinned structural forks; solution bands need minor widening to include AIC/BIC-superior S1 rivals)
- **unpinned_forks:** 0 task-level structural forks; 1 solution-band coverage defect (`Exponential MLE/WNLS` and `Weibull Pooled-Gamma MLE` slightly outside 6 stated band endpoints while preserving all 7 grant tiers)
- **giveaway_check:** `PASS` (zero golden figures, method names, trap labels, or benchmark metadata in any of the 15 shipped files)
- **hygiene_check:** `PASS` (15 files across 3 formats: 10 CSV, 2 XLSX, 3 PDF; clean LibreOffice 24.2 Writer PDFs and shared-string XLSX files; no hidden sheets; dates coherent with cut-off 18 January 2027)

---

## Step 0: Pre-flight

1. **Golden present:** PASS. All four answer blocks (`Final recommendation`, `Answers to the supplementary questions`, `Critical components`, `Step-by-step solution`) are populated with explicit computed figures.
2. **Inputs belong to this task:** PASS. All 15 files under `inputs/` match the Landesamt Steiermark-Nord setting, Standard `STMK-REG-2027`, reference cut-off `18 January 2027`, and the seven statistical districts (`GRAZ-ST`, `LEOB-MT`, `BRUC-MZ`, `MURT-OB`, `LIEZ-EN`, `WEIZ-OS`, `HART-FU`).

---

## Part A: Solution Correctness & Gate A

### 1. Deciding Figures & Independent Derivation (Derive Before Compare)

From `prompt.txt`, `steiermark_register_standard_2027.pdf`, and `district_macro_outlook_2027.xlsx`, the 2027 Official Active Enterprise Register identity is pinned verbatim in Section 2.0:
`E_d = N_{d,surv,2027} - Delta_{d,true_dup} + R_{d,react,2027}`, with Expansion `>= 10,000`, Maintenance `7,000 to < 10,000`, and Consolidation `< 7,000` (Section 4.1).

Before matching the author's WNLS specification, we independently derived all three components from the shipped files using exact **Binomial MLE** for district visibility-Weibull survival (S1), **stratified district x industrial-park conflict-marker inversion** with pooled clerical error `eps_hat = 97 / 2,664 = 0.036411` (S2), and **multivariate Logit MLE** on the 25,200 historical transitions scored with 2027 district macro demand growth (S3). We then replicated the author's sample-weighted NLS (WNLS) Weibull fit for S1.

#### District Register Cells & Regional Totals (28/28 Cells + 6/6 Totals + 7/7 Tiers EXACT)

| District ID | Indep. MLE `N_surv` | Author / WNLS `N_surv` | Reprod. `Delta_dup` | Reprod. `R_react` | Indep. MLE `E_d` | Author / WNLS `E_d` | Author Band | Tier | Status |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| GRAZ-ST | 13,065 | 13,076 (13,075.97) | 1,994 (1,994.47) | 592 (591.77) | 11,663 | 11,674 | 11,525 to 12,021 | Expansion | EXACT |
| LIEZ-EN | 8,867 | 8,861 (8,860.51) | 1,677 (1,677.49) | 4,312 (4,311.76) | 11,502 | 11,496 | 11,353 to 11,758 | Expansion | EXACT |
| LEOB-MT | 12,200 | 12,233 (12,232.59) | 2,127 (2,127.16) | 775 (774.85) | 10,848 | 10,881 | 10,526 to 11,197 | Expansion | EXACT |
| WEIZ-OS | 10,956 | 10,910 (10,910.49) | 2,685 (2,684.72) | 439 (439.27) | 8,710 | 8,664 | 8,511 to 9,062 | Maintenance | EXACT |
| BRUC-MZ | 10,683 | 10,701 (10,701.26) | 2,776 (2,776.00) | 545 (545.31) | 8,452 | 8,470 | 8,308 to 8,711 | Maintenance | EXACT |
| MURT-OB | 10,711 | 10,676 (10,675.58) | 2,860 (2,859.72) | 413 (412.82) | 8,264 | 8,229 | 8,018 to 8,661 | Maintenance | EXACT |
| HART-FU | 7,364 | 7,377 (7,377.13) | 2,250 (2,250.23) | 306 (305.75) | 5,420 | 5,433 | 5,255 to 5,694 | Consolidation | EXACT |
| **TOTAL** | **73,846** | **73,834** | **16,369** | **7,382** | **64,859** | **64,847** | **64,343 to 66,317** | **3 EXP / 3 MNT / 1 CON** | **EXACT** |

- **Expansion-Tier Subtotal (`GRAZ-ST + LIEZ-EN + LEOB-MT`):** `11,674 + 11,496 + 10,881 = 34,051` (MLE: `34,013`; author band `33,784 to 34,589`). EXACT.
- **Net Deduplicated Survivors (`C1 - C2`):** `73,834 - 16,369 = 57,465` (MLE: `57,477`; author band `56,985 to 58,821`). EXACT.
- **Rounding note:** District integer sums match table totals cleanly (`73,834 - 16,369 + 7,382 = 64,847`). Summing unrounded floats first gives `73,833.53 - 16,369.78 + 7,381.52 = 64,845.28` (`-2` enterprises, negligible and consistent with Standard Sec 2.1-2.3 summing district counts).

### 2. Step-by-Step Intermediate Counts, Model Parameters, Ablations & Rejected Routes

- **Step 1 administrative counts:** `commercial_court_register_2026.csv` has `107,831` raw rows (`28,895` legacy `ST-01..ST-07`, `4,281` `SUPERSEDED` V1 Q2 rows from 2026-06-08 to 2026-06-30, `103,550` `ACTIVE` V2 year-end rows from 2026-12-11 to 2026-12-30 across incorporation years 2002 to 2026, matching `municipal_trade_license_summary_2026.csv` exactly in all 7 districts). Canvass = `51,478`, candidate pairs = `29,472`, verified pairs = `2,664` (`97` conflicts, `eps_hat = 3.641%`), unlinked distinct pairs = `19,600`, payroll transitions = `25,200` (`12,600` legacy in target years 2023-2024), dormant pool = `25,662`. ALL EXACT.
- **Step 2-4 fitted parameters:**
  - S1 WNLS `GRAZ-ST`: `v = 46.18%` (`46.2%`), `lambda = 0.0336`, `gamma = 0.8693`; rural `v = 69.07%` (`LIEZ-EN`) to `83.16%` (`WEIZ-OS`). ALL EXACT.
  - S2 `LEOB-MT PARK`: `c_obs = 67.74%` (`67.7%`), `c_rand = 77.79%` (`77.8%`), `pi_hat = 13.55%` (`13.5%`). ALL EXACT.
  - S3 Logit MLE: intercept `+0.1466`, `CONSTRUCTION -0.6009`, `MANUFACTURING -1.7944`, `RETAIL_SERVICES -1.3836`, `prior_reactivation_spells +0.8772`, `log(1 + dormancy_quarters) -0.8390`, `macro +0.6475`. ALL 7 EXACT to 4 decimals.
- **Critical Component Drop-One Ablations (all 3 EXACT):**
  - C1 ablation (joint pooled visibility `v = 0.7492` + exponential hazard): `C1 = 71,354` (`71,354.37`), `GRAZ-ST = 7,313` (`7,313.19`, Maintenance; understated by `4,361`). EXACT.
  - C2 ablation (independent `linkage_score` sum): `C2 = 30,604` (`30,603.68`), `LEOB-MT = 6,024` (`6,023.64`, Consolidation; over-deducted by `4,857`). EXACT.
  - C3 ablation (pooled historical return rate `6,705 / 25,200 = 26.607%`): `C3 = 6,828` (`6,827.92`), `LIEZ-EN = 8,629` (`8,629.39`, Maintenance). EXACT.
- **Rejected Routes in Final Recommendation (all 3 EXACT):**
  - **Direct route (`N_court * h_d + new_inc`, deterministic dedup `ver + cand`, zero reactivation):** Total = `24,932` (`GRAZ-ST 3,631`, `LIEZ-EN 3,909`, `LEOB-MT 2,220`, `WEIZ-OS 4,575`, `BRUC-MZ 4,332`, `MURT-OB 4,093`, `HART-FU 2,172`; misclassifies 6/7 districts). EXACT.
  - **Rigorous standard route (joint pooled visibility + exponential, `linkage_score` sum, pooled return rate):** Total = `47,579` (`47,578.61`; `GRAZ-ST 6,389`, `LEOB-MT 5,914`, `LIEZ-EN 7,260`). EXACT.
  - **Over-correction route (`over_all`: all active court + new incorp without exits, verified-only dedup, dormant `q <= 8`):** Total = `125,961` (`WEIZ-OS 19,305`, `BRUC-MZ 18,517`, `MURT-OB 18,745`, `HART-FU 14,037`). EXACT.

### 3. F1, F2, F3 Diagnostics, Composite Ratios, & Parameter Perturbations (3 Minor Author Errors Found)

- **F1 (Young/Old Age-Cohort Canvass Match RMSE across ages `0..3` & `16..24`, 91 district x age cells, unweighted):**
  - Conformed Weibull WNLS: `3.6010 pp` -> `3.60 pp` (EXACT).
  - Pooled regional visibility (`v = 0.7492` + Exp): `7.9457 pp` -> `7.95 pp` (EXACT).
  - Raw canvass-hit (`p_pred = h_d`): `22.0161 pp` -> `22.02 pp` (EXACT).
  - Raw register without exits (`p_pred = 1.0`): `61.4499 pp` -> `61.45 pp` (EXACT).
- **F2 (District x Industrial-Park Conflict-Marker RMSE across 14 strata, unweighted):**
  - Stratified conflict-marker inversion: `0.00 pp` plug-in residual (EXACT).
  - Pooled regional conflict rate (`pi_reg = 0.4889` with stratum `c_rand`): `19.2369 pp` -> `19.24 pp` (EXACT).
  - Independent linkage scores (`pi = mean linkage_score`): `37.3447 pp` -> `37.34 pp` (EXACT).
  - Deterministic dedup (`pi = 1.0`): `41.3391 pp` -> `41.34 pp` (EXACT).
  - Zero unkeyed dedup (`pi = 0.0`): `50.2108 pp` -> `50.21 pp` (EXACT).
  - **Discrepancy A2a (F2 SE floor):** Author cites `0.85 pp` as the binomial sampling-error reference floor. Direct computation on the 14 `district x park` strata gives RMS binomial SE of `c_obs` = `1.1006 pp` (`1.10 pp`; unweighted mean `1.08 pp`; sample-weighted RMS `1.01 pp`; unlinked `c_rand` RMS SE `0.88 pp`). No standard 14-cell `c_obs` binomial SE formula yields `0.85 pp`.
- **F3 (2022-2025 Repeat-Spell Reactivation Calibration RMSE across 14 `district x (prior_reactivation_spells >= 2)` cells, unweighted):**
  - Short-spell cutoff (`q <= 2`): `14.6439 pp` -> `14.64 pp` (EXACT).
  - Pooled historical rate (`26.607%`): `20.3459 pp` -> `20.35 pp` (EXACT).
  - Zero reactivation: `37.4774 pp` -> `37.48 pp` (EXACT).
  - **Discrepancy A2b (F3 logit & `q <= 8`):** Exact Logit MLE gives `0.7739 pp` (`0.77 pp`, author states `0.80 pp`), and broad dormancy `q <= 8` gives `53.8154 pp` (`53.82 pp`, author states `53.81 pp`).
- **Composite Diagnostic `(F1/F1_ref + F2/F2_ref + F3/F3_ref) / 3`:**
  - Using author denominators `(3.6010, 0.85, 0.80)`: `cutoff = 15.68x` (EXACT), `rigorous = 23.86x` (EXACT), `over-correction = 47.80x` (EXACT).
  - **Discrepancy A1 (Author error on `direct` composite):** For `direct` (`24,932` active, which uses raw canvass hit rate `h_d` with `F1 = 22.0161 pp`, deterministic dedup `F2 = 41.3391 pp`, and zero reactivation `F3 = 37.4774 pp`), the true composite is `(22.0161/3.6010 + 41.3391/0.85 + 37.4774/0.80) / 3 = 33.86x` (`33.87x` rounded), NOT `37.52x`. The reported `37.52x` reproduces only by mistakenly substituting `F1_over = 61.4499 pp` (`p_pred = 1.0`) into `direct`. Using empirical denominators `(3.6010, 1.1006, 0.7739)` and `F1_direct = 22.0161 pp` gives `cutoff = 14.17x`, `rigorous = 20.81x`, `direct = 30.70x`, `over-correction = 44.07x`.
- **Independent +/-20% Parameter Perturbations (Discrepancy A3, minor text typo):**
  - Supp Q3 says "all 6 independent +/-20% parameter perturbations (Weibull hazard scale, Weibull shape, clerical conflict rate, and 2027 macro demand growth)", naming 4 parameters (`4 x 2 = 8` perturbations, not `6`). Running all 8 perturbations confirms **8/8 preserve all 7 grant tiers**: minimum boundary margins are `weibull_gamma x 0.80` (`LEOB-MT = 10,113`, margin `113`), `weibull_lambda x 1.20` (`LEOB-MT = 10,291`, margin `291`), `weibull_lambda x 0.80` (`WEIZ-OS = 9,570`, margin `430`), `weibull_gamma x 1.20` (`WEIZ-OS = 9,148`, margin `852`), `clerical_eps` (`866` to `896`), and `macro_2027` (`861` to `901`).

---

## Part B: Determinism & Gates B to E

### 1. Committed Recommendation, Deciding Steps, & Pin Verification

- **Committed Recommendation:** 2027 Total Official Active Enterprises = `64,847` (C1 `73,834` - C2 `16,369` + C3 `7,382`; Net Deduplicated Survivors `57,465`; Expansion-Tier Subtotal `34,051`), assigning **Expansion (`>= 10,000`)** to `GRAZ-ST`, `LIEZ-EN`, `LEOB-MT`; **Maintenance (`7,000 to < 10,000`)** to `WEIZ-OS`, `BRUC-MZ`, `MURT-OB`; and **Consolidation (`< 7,000`)** to `HART-FU`.
- **Three Deciding Steps:** (S1) separating district-specific field visibility from age-cohort silent-exit survival (`GRAZ-ST` visibility `46.2%` vs rural `69.1%-83.2%`), (S2) inverting stratified district x industrial-park conflict-marker rates rather than summing correlated `linkage_score`s (`LEOB-MT PARK` true duplicate share `13.5%`), and (S3) modeling longitudinal dormant payroll reactivation with sector, repeat spells, dormancy duration, and 2027 macro demand (`LIEZ-EN` seasonal tourism reactivation `4,312`).
- **Standard STMK-REG-2027 Section 5.1 Pin Check:** `steiermark_register_standard_2027.pdf` Sec 5.1 cleanly pins both the CSV column schema (`district_id, surviving_registered_2027, true_duplicates_removed, reactivated_enterprises_2027, official_active_enterprises_2027, count_band_low, count_band_high, grant_tier`) and the exact semantic basis of the uncertainty range: *"Under this filing standard, count_band_low and count_band_high report the cross-specification estimation sensitivity envelope across defensible survival, deduplication, and reactivation model specifications."* This eliminates any estimand fork between statistical sampling CIs and model-specification envelopes.
- **Gate B Vocabulary Check:** Every distinctive term in the Final Recommendation (`STMK-REG-2027`, `Landesamt Steiermark-Nord`, `Official Active Enterprise`, `Expansion/Maintenance/Consolidation Grant Tier`, all 7 district codes, `Surviving Registered Enterprises`, `True Cross-Register Duplicates Removed`, `Dormant Payroll Reactivations`, `Net Deduplicated Survivors`, `Expansion-Tier Subtotal`, `FB_NR`, `18 January 2027`) appears verbatim in the shipped input files.

### 2. Evidence: Full Fork Table & Rival Battery (All Run in Code)

#### A. Structural, Estimand, Population, Window, Anomaly, & Rounding Forks (18 Forks)

| # | Dimension | Fork / Rival Tested in Code | Resulting Key Figures (`C1 / C2 / C3 / TOT`) | Leaves Band? | Flips Tier? | Pin / Adjudication |
|---|---|---|---|---|---|---|
| 1 | Record filter | Include `SUPERSEDED` (V1 Q2) court rows (`+4,281`) | `76,738 / 16,369 / 7,382 / 67,751` | Yes (5 dist + TOT) | No | **PINNED OUT:** Standard Sec 3.1 ("only ACTIVE year-end records apply"); all 4,281 IDs recur in V2. |
| 2 | Crosswalk | Omit `ST-01..ST-07` legacy crosswalk on court register | `53,866 / 16,369 / 7,382 / 44,879` | Yes (`LEOB-MT -740`) | Yes (2 dist) | **PINNED OUT:** Standard Sec 3.1 explicitly mandates mapping `ST-01..ST-07` via `district_code_crosswalk.csv`. |
| 3 | Estimand basis (S1) | Omit 2027 projected new incorporations (`3,634`) | `70,200 / 16,369 / 7,382 / 61,213` | Yes (all 7 dist) | No | **PINNED OUT:** Standard Sec 2.1 ("plus the district's projected 2027 new incorporations... active by definition"). |
| 4 | Estimand basis (S1) | Conditional survival `S(a+1)/S(a)` (assume all 2026 active filings are alive) | `102,681 / 16,369 / 7,382 / 93,694` | Yes (all 7 dist) | Yes (4 dist) | **PINNED OUT:** Standard Sec 2.1 + canvass decay (`p_obs` drops from `0.46-0.81` at age 0 to `0.20-0.40` at age 20; `S=1` fails F1 at `61.45 pp`). |
| 5 | Window / Aging (S1) | Evaluate 2026 `S(a)` without aging 1 year into 2027 | `76,960 / 16,369 / 7,382 / 67,973` | Yes (all 7 dist) | No | **PINNED OUT:** Standard Sec 2.1 ("aged one full calendar year into 2027"). |
| 6 | Boundary cohort (S1) | Drop 2002 cohort (age 24 in 2026 -> age 25 in 2027) | `73,176 / 16,369 / 7,382 / 64,189` | Yes (`C1`, `TOT`, `EXP`) | No | **PINNED OUT:** Standard Sec 2.1 ("Covers all active year-end 2026 Commercial Court filings across incorporation ages 0 through 24 years aged one full calendar year into 2027"). |
| 7 | Age clock (S1) | Fractional inspection-date age (`+0.0428 yr` mean shift) | `73,837 / 16,369 / 7,382 / 64,850` | No (`+3` TOT) | No | **IN BAND:** Negligible difference (`+3` enterprises total). |
| 8 | Stratification (S1) | Fit visibility-Weibull stratified by `legal_form` or `sector_code` | `LF: 73,638 / 64,651`; `Sec: 73,702 / 64,715` | No | No | **IN BAND:** Both fully inside every district and regional band. |
| 9 | Entity vs Pair grain (S2) | Exclude 813 `cand` rows whose `court_ref_id` also appears in `ver` | `73,834 / 15,999 / 7,382 / 65,217` | Only `C2` (`-250`) | No | **PINNED OUT:** Standard Sec 2.2 counts pair-level duplicates; all 29,472 `cand` + 2,664 `ver` pairs have unique, non-overlapping `license_ref_id`, and `court_ref_id` overlap (`813`) matches independent sampling with identical conflict rate (`47.0%` vs `46.4%`). |
| 10 | Entity vs Pair grain (S2) | Deduplicate repeated `court_ref_id` inside `cand` (`29,472 -> 25,328`) | `73,834 / 14,499 / 7,382 / 66,717` | Yes (`C2`, 3 dist, `TOT`) | No | **PINNED OUT:** Discards 4,144 valid distinct `license_ref_id` candidate pairs arbitrarily, violating Standard Sec 2.2. |
| 11 | Estimand interaction (S2) | Multiply `Delta_dup` by district 2027 survival rate | `73,834 / 11,005 / 7,382 / 70,211` | Yes (all 7 dist) | No | **PINNED OUT:** Standard Sec 2.0 & 2.2 define `Delta_dup` directly as verified + unkeyed true duplicate pairs with no survival multiplier. |
| 12 | Clerical error pooling (S2) | District `eps_d`, Dist x Park `eps_{d,p}`, Shrinkage, Jeffreys, Park `eps_p`, Batch, NACE | `C2 = 16,334 to 16,370`; `TOT = 64,846 to 64,882` | No (0/8 OOB) | No | **IN BAND:** Chi-square homogeneity test of `eps` across 7 districts gives `chi2 = 5.885, p = 0.4362`; all 8 variants land well inside every band. |
| 13 | Training window (S3) | Fit Logit on recent 2025-2026 transitions only (`n = 12,600`) | `73,834 / 16,369 / 7,339 / 64,804` | Only `C3` (`-11`) | No | **PINNED OUT:** Standard Sec 1.2 specifies 2022-2026 payroll histories; LRT of `target_year` FE gives `2*dLL = 1.461 (df=3), p = 0.6912` (stationary process). |
| 14 | Censored boundary (S3) | Add indicator for top-coded `dormancy_quarters == 16` | `73,834 / 16,369 / 7,381 / 64,846` | No (`-1` on `C3`) | No | **IN BAND:** `c16` coef = `-0.1004, p = 0.577`, zero material effect. |
| 15 | Time fixed effects (S3) | Add `target_year` FE (forecast with 2026 FE) | `73,834 / 16,369 / 7,331 / 64,796` | Only `C3` (`-19`) | No | **REFUTED BY DATA:** Joint LRT `p = 0.6912` (`y2026 p = 0.2887`); pure noise overfitting. |
| 16 | Nonparametric ML (S3) | `HistGradientBoostingClassifier` (tree ensemble) | `73,834 / 16,369 / 7,222 / 64,687` | Only `C3` (`-128`) | No | **REFUTED BY DATA:** Worse 2026 OOS log-loss (`0.4372` vs Logit `0.4306`) and tree flatlining on `LIEZ-EN` where `macro_2027 = 1.25 > max hist 1.192` (`-117` under-prediction). |
| 17 | Linear probability (S3) | Clipped OLS LPM | `73,834 / 16,369 / 7,271 / 64,736` | Only `C3` (`-79`) | No | **REFUTED BY DATA:** F3 calibration RMSE degrades 3.7x (`2.89 pp` vs Logit `0.77 pp`). |
| 18 | Rounding order | Sum floats before rounding vs round district rows then sum | `64,845` vs `64,847` (`-2`) | No | No | **IN BAND:** `2` enterprise difference out of `64,847` (`0.003%`). |

#### B. S1 Survival Estimator & Curve-Form Battery (Critical Band-Coverage Finding)

| S1 Survival Model | Params `k` | Total NLL | Total AIC | Total BIC | F1 (pp) | `C1` | `TOT` | `EXP` | Tiers | Band Status (Author Bands) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Weibull WNLS (Author) | 21 | 32,678.37 | 65,398.74 | 65,584.57 | 3.60 | 73,834 | 64,847 | 34,051 | OK | IN BAND |
| Weibull Binomial MLE | 21 | 32,678.27 | 65,398.53 | 65,584.36 | 3.60 | 73,846 | 64,859 | 34,013 | OK | IN BAND |
| Weibull IVW-NLS | 21 | - | - | - | - | 73,756 | 64,769 | 33,989 | OK | IN BAND |
| Weibull Unweighted NLS | 21 | - | - | - | - | 73,740 | 64,753 | 33,929 | OK | IN BAND |
| Weibull Age-0 Anchored | 21 | - | - | - | - | 74,229 | 65,242 | 34,025 | OK | IN BAND |
| Gompertz MLE | 21 | 32,679.49 | 65,400.98 | 65,586.81 | 3.59 | 73,800 | 64,813 | 34,215 | OK | IN BAND |
| Log-Logistic MLE | 21 | 32,681.69 | 65,405.38 | 65,591.21 | 3.66 | 74,806 | 65,819 | 34,395 | OK | IN BAND |
| Piecewise-3 Hazard MLE | 28 | 32,677.08 | 65,410.17 | 65,657.94 | 3.52 | 73,815 | 64,828 | 34,202 | OK | IN BAND |
| Gamma Survival MLE | 21 | 32,677.92 | 65,397.84 | 65,583.67 | - | 73,874 | 64,887 | 33,976 | OK | IN BAND |
| PAVA Isotonic Survival | - | - | - | - | - | 74,095 | 65,108 | 33,973 | OK | IN BAND |
| Per-Dist AIC-Optimal (4 flex) | 21 | 32,675.71 | 65,393.42 | 65,579.25 | 3.53 | 74,012 | 65,025 | 34,096 | OK | IN BAND |
| **Exponential MLE** | **14** | **32,683.64** | **65,395.28** | **65,519.16** | **3.69** | **73,648** | **64,661** | **34,474** | **OK** | **OOB: GRAZ 12,038 (+17), LIEZ 11,338 (-15), HART 5,218 (-37)** |
| **Exponential WNLS** | **14** | **32,683.81** | **65,395.63** | **65,519.51** | **3.69** | **73,570** | **64,583** | **34,447** | **OK** | **OOB: LIEZ 11,333 (-20), WEIZ 8,488 (-23), HART 5,234 (-21)** |
| **Weibull Pooled-Gamma MLE** | **15** | **32,681.12** | **65,392.24** | **65,524.97** | **3.65** | **74,565** | **65,578** | **34,887** | **OK** | **OOB: GRAZ 12,211 (+190), LEOB 11,236 (+39), EXP 34,887 (+298)** |
| **Per-Dist AIC-Optimal (5 fam)** | **16** | **32,678.80** | **65,389.60** | **65,531.18** | **3.60** | **74,128** | **65,141** | **34,474** | **OK** | **OOB: GRAZ 12,038 (+17), LIEZ 11,338 (-15)** |
| Log-Normal MLE (uniform) | 21 | 32,684.62 | 65,411.24 | 65,597.07 | 3.70 | 75,406 | 66,419 | 34,672 | OK | OOB: BRUC 8,725 (+14), C1 (+315), TOT (+102), EXP (+83); globally +12.7 AIC worse than Weibull |

- **Why the three parsimonious S1 rivals MUST be covered by the honest bands:**
  - Joint LRT of constant hazard `H0: gamma_d = 1` across all 7 districts: `2 * dNLL = 10.744 (df = 7), p = 0.1502` (not rejected at `alpha = 0.05` in any single district: p-values range `0.0804` in `HART-FU` to `0.4347` in `BRUC-MZ`). `Exponential MLE` beats free-gamma `Weibull MLE` by `3.25` AIC points and `65.20` BIC points.
  - Joint LRT of shared regional Weibull shape `H0: gamma_1 = ... = gamma_7`: `2 * dNLL = 5.706 (df = 6), p = 0.4569`. `Weibull Pooled-Gamma MLE` achieves the lowest single-family AIC (`65,392.24`, beating free-gamma Weibull by `6.29` AIC points and `59.39` BIC points).
  - `Per-District AIC-Optimal` over `{Weibull, Exponential, Gompertz, LogLogistic, Piecewise3}` achieves the lowest AIC overall (`65,389.60`) and matches `F1 = 3.60 pp`.
  - None of these three standard models can be refuted from the shipped data; all three preserve all 7 grant tiers identically (`min_margin >= 1,098` enterprises).
- **S2 & S3 Parametric Batteries and Cross-Product Verification:**
  - All 8 S2 variants (`Stratified Pooled Eps`, `District Eps`, `District x Park Eps`, `Empirical-Bayes Shrinkage`, `Jeffreys`, `Park Eps`, `Dist x Park x Batch`, `Dist x Park x NACE`) land **8/8 IN BAND** (`C2 = 16,334 to 16,370`, `TOT = 64,846 to 64,882`) and preserve all 7 tiers.
  - All 11 parametric S3 variants (`Logit Base`, `Probit GLM`, `CLogLog GLM`, `Linear-Q`, `Log-Q`, `Sqrt-Q`, `Cat-Q`, `Cat-Prior`, `District FE`, `Interactions`, `Ridge C=1`) land **11/11 IN BAND** (`C3 = 7,353 to 7,471`, `TOT = 64,818 to 64,936`) and preserve all 7 tiers.
  - All **54** cross-product combinations of `{Weibull WNLS, Weibull MLE, Gompertz MLE, Log-Logistic MLE, Piecewise-3 MLE, Per-Dist AIC 4-flex} x {StratPool, DistEps, Jeffreys} x {Logit, Probit, CLogLog}` land **54/54 IN BAND** and preserve all 7 tiers.

### 3. Giveaway & Container Hygiene Checks

- **Giveaway check:** PASS. Full regex sweep across all 15 files (including PDF text/metadata and XLSX XML) found zero occurrences of any golden count (outside incidental sequential ID substrings), zero method keywords (`weibull`, `inversion`, `pi_hat`, `c_rand`, `eps_hat`, `falsification`; `logistic` appears only as `forestry logistics`), and zero authoring/benchmark terms (`synthetic`, `generated`, `sulfur`, `golden`, `stump`, `trap`).
- **Hygiene check:** PASS. 15 files across 3 formats (10 CSV, 2 XLSX, 3 PDF); all 3 PDFs report `Creator: Writer, Producer: LibreOffice 24.2`; both XLSX workbooks contain `xl/sharedStrings.xml` and only visible sheets; all file timestamps and snapshot dates precede or match the 18 January 2027 reference cut-off (only the scheduled transmission deadline `1 February 2027` in `styria_enterprise_register_brief_2026.pdf` is future-dated, matching the narrative).

---

## Fix

- **Fix Location:** `solution` only (`submission.md` and matching golden CSV/XLSX/PPTX tables; do NOT modify `prompt.txt` or `target.zip`, which are completely deterministic and cleanly pinned).
- **Exact Changes Required (`FIX_NOW`):**
  1. **Widen 6 cross-specification honest band endpoints** (leaving all point estimates and all 7 grant tiers unchanged, and keeping every widened band >= 526 enterprises clear of 7,000 / 10,000) so `Exponential MLE`, `Exponential WNLS`, `Weibull Pooled-Gamma MLE`, and `Per-District AIC-Optimal` (5-family) land cleanly inside:
     - `GRAZ-ST`: `11,525 to 12,021` -> `11,525 to 12,211`
     - `LIEZ-EN`: `11,353 to 11,758` -> `11,333 to 11,758`
     - `LEOB-MT`: `10,526 to 11,197` -> `10,526 to 11,236`
     - `WEIZ-OS`: `8,511 to 9,062` -> `8,488 to 9,062`
     - `HART-FU`: `5,255 to 5,694` -> `5,218 to 5,694`
     - `Expansion-Tier Subtotal`: `33,784 to 34,589` -> `33,784 to 34,887`
     - (`BRUC-MZ`, `MURT-OB`, `TOTAL`, `NET`, `C1`, `C2`, `C3` bands already encompass all three parsimonious S1 models.)
  2. **Correct Supplementary Question 3 diagnostic figures and text** (and Final Recommendation / workbook echo if applicable):
     - Fix `direct` route composite ratio from `37.52 times` to `33.86 times` (computed using `F1_direct = 22.02 pp` rather than `F1_over = 61.45 pp`), or recompute all four composites on the exact empirical 14-stratum binomial SE floor `F2_ref = 1.10 pp` (`sqrt(mean(c_obs*(1-c_obs)/n_c))`) and exact `F3_logit = 0.77 pp` (`q <= 8` = `53.82 pp`), yielding `cutoff = 14.17 times`, `rigorous = 20.81 times`, `direct = 30.70 times`, `over-correction = 44.07 times` (and update Final Recommendation range `15.68 times to 47.80 times` accordingly if adopting `1.10 pp` / `0.77 pp`).
     - Change `"all 6 independent +/-20% parameter perturbations"` to `"all 8 independent +/-20% parameter perturbations"` to match the 4 named parameters (`4 x 2 = 8`).
