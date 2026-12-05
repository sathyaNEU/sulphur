# Holistic Audit v4 (Determinism Mode) - ag_task3

- **Verdict:** DETERMINISTIC
- **Disposition:** FIX_NOW (solution-only; zero changes required to `prompt.txt` or `target/`)
- **Audit Scope:** Holistic Audit v4 Step 0, Part A, and Part B (with Gates A to E house supplement; pre-platform pass, no runs yet, difficulty not priced)
- **Manifest MD5s:**
  - `prompt.txt`: `f48413ea41e61e7c1e5c93d20c883767`
  - `target.zip`: `7c4fc92eb47db050b1042da83f226efb`
  - `submission.md`: `2b44b6feab182321b496db23aaea540e`
- **Summary Flags:**
  - `correctness`: PARTIAL_PASS (all core catchment rates, regional totals, tier calls, ablations, and direct/rigorous shortcut routes reproduce cleanly; one prompt-requested subtotal omitted from the written answer, one minor date-label slip, and minor rounding/EM-tolerance deltas documented below)
  - `figures_checked`: 67 (7 catchments x 5 figures, 6 regional/group aggregates, 3 ablations, 11 conformance counts, 9 model parameters, 16 shortcut/falsification figures)
  - `mismatches`: 4 minor/completeness items (omitted Alert Group weekly community case total `88.4`; Stream 1 converged MLE `C1 = 40.98` vs `40.97` and `F1 = 0.314 pp` vs `0.350 pp`; Step 1 prose calling April-May legacy rows "Q1"; over-correction F3 `88.878` vs `90.916`)
  - `decision_reproduces`: YES (7 of 7 catchment intervention tiers reproduce identically with >= 12.62 cases/100k clearance from nearest threshold)
  - `determinism`: PINNED on decision (0 tier flips across 58 individual rivals, 150 cross-stream Cartesian combinations, and 300 bootstrap draws); BAND_TOO_NARROW on `C2`, `FIOR-07`, `OAMA-04`, and upper `INVE-02` / `Alert Mean` in `submission.md`
  - `unpinned_forks`: 0 decision-flipping forks; 2 specification-band enclosure gaps in solution writeup (Stream 2 dilution-exponent/deconvolution choices breaching `C2` lower bound `26.80` and `FIOR-07` bounds `[106.42, 109.19]`; optional `scipy.stats.theilslopes` separate-median intercept note on `C3`)
  - `giveaway_check`: PASS (0 golden figures and 0 method-giveaway terms across all 13 input files; 28 of 28 Final Recommendation vocabulary terms grounded in shipped files)

---

## Step 0: Pre-Flight Checks

1. **Golden present:** PASS. Final Recommendation, Supplementary Questions (1 to 3), Critical Components (C1 to C3), and Step-by-Step Solution (Steps 1 to 5) are all populated with computed numerical values.
2. **Inputs belong to this task:** PASS. All 13 shipped input files in `inputs/` match Otago & Southland Public Health Directorate, Surveillance Standard `OSPH-SURV-2027`, catchments `DUNE-01` through `FIOR-07` (legacy `OT-01` through `SL-07`), and the 180-day 2026 season (2026-04-01 through 2026-09-27).

---

## Part A: Solution Correctness & Internal Consistency

Every raw input file was parsed independently from `/tmp/holistic-ag_task3-determinism-dv0qk0gh/inputs/` using isolated Python scripts (`python3 -I`) before comparing against the author's Step-by-Step solution.

### A1. Data Conformance & Archive Reconciliation

| Item | Independent Computation | Author Value | Status |
|---|---|---|---|
| Active catchments / total pop | 7 active (`DUNE-01`..`FIOR-07`), 2 retired (`OTAG-98`, `SOUT-99`), 311.0k pop | 7 catchments, 311.0k | EXACT |
| Clinical swabs total / FINAL / INTERIM | 30,731 total; 29,400 FINAL; 1,331 INTERIM (100% overlap with FINAL base IDs) | 29,400 FINAL; 1,331 INTERIM | EXACT |
| Clinical swabs legacy DHB count | 9,839 FINAL (10,255 total), dated 2026-04-01 to 2026-05-31 (`DD/MM/YYYY`) | "9,839 Q1 clinical swab records" | COUNT EXACT; prose label minor slip (Apr-May is Q2 calendar / early season, not Q1) |
| Reconciliation vs `clinic_testing_summary_2026.csv` | Max abs count diff = 0 across all 126 month-catchment-platform rows; max rate diff = 5e-5 (4-dp rounding) | Reconciled monthly FINAL totals | EXACT |
| Wastewater rows / `copies/L` rows | 1,260 catchment-days (7 x 180); 360 `copies/L` rows (`GORE-06`, `OAMA-04`); 427 legacy DHB codes | 1,260 rows; 360 `copies/L` rows | EXACT |
| Tripartite paired swabs | 4,500 paired swabs (1,500 per stratum across 3 strata, 12 sentinel sites) | 4,500 paired specimens | EXACT |
| Serology DBS total / FINAL / INTERIM | 13,167 total; 12,600 FINAL (1,800 per catchment); 567 INTERIM (100% overlap) | 12,600 FINAL; 567 INTERIM | EXACT |
| Inter-lab transfer aliquots | 108 rows (36 panels x 3 labs across 3 EQA batches) | 108 readings (36 panels x 3 labs) | EXACT |
| Distractors excluded by Standard Sec. 2 | `hospital_bed_occupancy_2026.xlsx`, `ambulance_response_times_2026.csv`, `immunization_clinic_schedule_2026.pdf` | Same 3 files excluded | EXACT |

### A2. Independent Derivation vs Author's Deciding Figures

Independent baseline methods chosen before comparing to the Step-by-Step:
- **Stream 1 (Clinical):** Exact converged 3-stratum Hui-Walter EM MLE (`tol = 1e-13`) + per-catchment Binomial MLE inversion.
- **Stream 2 (Wastewater):** Penalized second-difference spline joint profile OLS for `gamma_dil` (`1.4229`) + Gamma(mean=3.0d) shedding kernel with D2 Tikhonov deconvolution (`lam = 5.0`), top-14 daily average times `ww_winter_mult_2027`.
- **Stream 3 (Serology):** Per-lab forward OLS `y_lab = a_L + b_L * x_ref` inverted onto National Reference scale, share `>= 1.65 IU/mL` times `sero_scale_2027`.

| Deciding Figure | Independent Derivation | Author Value | Delta | Status |
|---|---:|---:|---:|---|
| **CLUT-05** (Clin / WW / Sero / **Total** / Wk / Tier) | 19.30 / 21.60 / 67.58 / **108.48** / 20.6 / Outbreak Alert | 19.29 / 21.65 / 67.58 / **108.52** / 20.6 / Outbreak Alert | -0.04 | AGREE (within S2 kernel/EM tol) |
| **FIOR-07** (Clin / WW / Sero / **Total** / Wk / Tier) | 23.68 / 73.17 / 11.24 / **108.09** / 11.9 / Outbreak Alert | 23.67 / 72.94 / 11.24 / **107.86** / 11.9 / Outbreak Alert | +0.23 | AGREE (within S2 kernel tol; exact `72.97` at `gamma=1.420`) |
| **QUEE-03** (Clin / WW / Sero / **Total** / Wk / Tier) | 78.86 / 19.63 / 9.08 / **107.57** / 55.9 / Outbreak Alert | 78.84 / 19.70 / 9.08 / **107.62** / 56.0 / Outbreak Alert | -0.05 | AGREE |
| **INVE-02** (Clin / WW / Sero / **Total** / Wk / Tier) | 39.21 / 27.16 / 13.44 / **79.81** / 46.3 / Elevated Watch | 39.20 / 27.18 / 13.44 / **79.82** / 46.3 / Elevated Watch | -0.01 | AGREE |
| **DUNE-01** (Clin / WW / Sero / **Total** / Wk / Tier) | 35.56 / 28.07 / 13.30 / **76.93** / 103.1 / Elevated Watch | 35.55 / 28.08 / 13.30 / **76.93** / 103.1 / Elevated Watch | 0.00 | EXACT |
| **OAMA-04** (Clin / WW / Sero / **Total** / Wk / Tier) | 32.27 / 25.38 / 18.16 / **75.81** / 18.2 / Elevated Watch | 32.26 / 25.46 / 18.16 / **75.87** / 18.2 / Elevated Watch | -0.06 | AGREE |
| **GORE-06** (Clin / WW / Sero / **Total** / Wk / Tier) | 15.65 / 15.35 / 11.08 / **42.08** / 5.5 / Baseline | 15.64 / 15.28 / 11.08 / **42.00** / 5.5 / Baseline | +0.08 | AGREE |
| **Regional Clinical C1** | 40.980 | 40.97 | +0.01 | AGREE (EM ~175 iters gives 40.97) |
| **Regional Wastewater C2** | 26.95 (26.92 at `gamma=1.420`) | 26.96 | -0.01 | AGREE |
| **Regional Serology C3** | 16.146 | 16.15 | 0.00 | EXACT |
| **Pop-Weighted Regional Mean** | 84.08 | 84.08 | 0.00 | EXACT |
| **Outbreak Alert Group Mean (unweighted)** | 108.05 (from author rows: 108.00) | 108.00 | +0.05 | AGREE |
| **Total Regional Weekly Cases** | 261.5 (exact 261.496 from author rows) | 261.5 | 0.0 | EXACT |
| **Alert Group Weekly Community Cases** | **88.4** (88.446 from unrounded totals; 88.5 from rounded wk) | **OMITTED** | MISSING | **COMPLETENESS DEFECT** (prompt explicitly requests "weekly community case totals across the alert group and the full network") |

### A3. Model Parameters, Ablations, Shortcuts, and Falsification Metrics Verification

| Claimed Figure | Independent Computation | Author Value | Status |
|---|---|---|---|
| S1 Se (`FAST_AG`, `MULTIPLEX`, `SENTINEL`) | `0.3944, 0.7846, 0.9140` | `0.394, 0.785, 0.914` | EXACT (to 3 dp) |
| S1 Sp (`FAST_AG`, `MULTIPLEX`, `SENTINEL`) | `0.9325, 0.9846, 0.9985` (`0.9982` at EM it=100) | `0.932, 0.985, 0.998` | EXACT (within EM tol) |
| S2 `gamma_dil` | `1.4194` (centered rolling-7d) / `1.4192` (D2 spline lam=5) / `1.4229` (D2 spline lam=25) | `1.420` | EXACT |
| S3 `LAB_NORTH` `(a, b)` | `(0.06883, 1.07703)` | `(0.069, 1.077)` | EXACT |
| S3 `LAB_SOUTH` `(a, b)` | `(0.11854, 0.77982)` | `(0.119, 0.780)` | EXACT |
| S3 `LAB_ALPINE` `(a, b)` | `(0.14591, 0.54313)` | `(0.146, 0.543)` | EXACT |
| Ablation Drop S1 (pooled-platform HW) | `C1 = 42.46`, `QUEE-03 = 89.88` (Elevated Watch) | `C1 = 42.46`, `QUEE-03 = 89.87` | EXACT (0.01 rounding) |
| Ablation Drop S2 (linear `gamma=1.0`, no deconv) | `C2 = 23.73`, `FIOR-07 = 86.65` (Elevated Watch) | `C2 = 23.73`, `FIOR-07 = 86.65` | EXACT |
| Ablation Drop S3 (additive lab-mean bias) | `C3 = 12.03`, `CLUT-05 = 71.39` (Elevated Watch) | `C3 = 12.03`, `CLUT-05 = 71.39` | EXACT |
| Direct face-value shortcut | Reg `59.79`, `185.9` cases; `QUEE-03 72.66`, `FIOR-07 48.77`, `CLUT-05 41.11`, `INVE-02 48.91`, `OAMA-04 43.74` | Reg `59.79`, `185.9` cases; exact same catchment rates & 5 misclassifications | EXACT |
| Rigorous standard / pooled shortcut | Reg `78.22`, `243.3` cases; `QUEE-03 90.07`, `FIOR-07 87.22`, `CLUT-05 73.91` | Reg `78.22`, `243.3` cases; `90.07`, `87.22`, `73.91` | EXACT |
| Uniform worst-case over-correction | All-FAST_AG C1 `60.61` + all-ALPINE Sero `42.65` + extreme dilution (`gamma ~ 2.75`) pushes `DUNE-01`, `INVE-02`, `OAMA-04` > 95.0 | Reg `148.51`, `461.9` cases; `DUNE-01 156.53`, `INVE-02 137.60`, `OAMA-04 111.82` | DIRECTIONALLY VERIFIED (exact `gamma_over` not specified in Step-by-Step) |
| F1 Validated / Pooled / Direct (`pp`) | Converged MLE `0.314` / Pooled `3.948` / Direct(`Se=Sp=0.99`) `9.012` | `0.350` / `3.948` / `9.012` | Pooled & Direct EXACT; Validated MLE is `0.314 pp` (better than `0.350 pp`, minor discrepancy) |
| F3 Validated / Additive / Direct / Pooled-slope (`ref >= 1.2`, n=39) | `3.747` / `17.591` / `37.534` / `39.290` (`IU/mL x 100`) | `3.747` / `17.591` / `37.534` / `39.290` | EXACT to 3 dp (Over-corr all-ALPINE gives `88.878` vs author `90.916`) |
| Composite Falsification Index (arithmetic mean of F1/F2/F3 ratios) | Rigorous `6.20x`, Cutoff `10.82x`, Direct `14.77x`, Over-corr `16.06x` (from author's F1-F3) | `6.20x`, `10.82x`, `14.77x`, `16.06x` | EXACT internal arithmetic |

### A4. Internal Consistency Check

- Row sums across streams match stated catchment totals within 0.01 rounding (`OAMA-04`: `32.26 + 25.46 + 18.16 = 75.88` vs unrounded total `75.87`; `FIOR-07`: `23.67 + 72.94 + 11.24 = 107.85` vs unrounded total `107.86`; all other 5 catchments match to 0.00).
- Catchment weekly cases (`tot * pop_k / 100`) match all 7 rows to 0.0; unrounded network sum = `261.496 -> 261.5` (sum of 1-dp rounded rows = `261.6`).
- Every figure agrees identically across Final Recommendation, Supplementary Questions, Critical Components, and Step-by-Step Solution.
- **Note on Stream 2 kernel identifiability:** Empirical testing confirms that `wastewater_daily_surveillance_2026.csv` tightly identifies `gamma_dil ~ 1.42` (`F = 0.038, p = 0.846` against log-quadratic curvature; `F = 0.945, p = 0.331` against added rainfall; `F(6, 1036) = 1.396, p = 0.213` for plant homogeneity), while the smooth two-wave epidemic curve does not uniquely separate narrow (2-3 day) vs moderate (4-6 day) biological shedding kernels (two symmetric Gaussians fit at 4.13% to 4.42% log RMSE vs 4.13% to 4.41% convolved). Because the peak is broad, all reasonable kernels land within ~0.7 cases/100k on C2, but this explains why the C2 band must be wide enough to enclose standard kernel and regularization alternatives.

---

## Part B: Determinism, Forks, and Band-Enclosure Audit

### B1. Committed Decision & Deciding Steps

- **Committed Decision:** Outbreak Alert (`>= 95.0`): `CLUT-05`, `FIOR-07`, `QUEE-03`; Elevated Watch (`60.0 to < 95.0`): `INVE-02`, `DUNE-01`, `OAMA-04`; Baseline (`< 60.0`): `GORE-06`.
- **Three Independent Deciding Steps:**
  1. Platform-stratified blind latent-class swab reconstruction (separates `QUEE-03` Outbreak Alert `107.62` from pooled-platform `89.87`).
  2. Nonlinear storm-inflow dilution exponent estimation plus shedding deconvolution (separates `FIOR-07` Outbreak Alert `107.86` from linear flow-ratio `86.65`).
  3. Per-laboratory affine transfer-aliquot calibration (separates `CLUT-05` Outbreak Alert `108.52` from additive lab-bias `71.39`).

### B2. Statistical Structure Checks (Data-Forced Specification Tests)

| Structural Assumption | Diagnostic Test Computed from Shipped Files | Result | Verdict |
|---|---|---|---|
| Tripartite conditional independence (S1) | 3-stratum HW deviance `G2 = 8.184` (df=12, `p = 0.7706`); adding PCR-Multiplex covariance LRT `= 0.419` (df=1, `p = 0.5173`), worse AIC/BIC | Conditional independence fits cleanly; Cond-Dep LCA refuted by LRT/BIC | FORCED BY DATA |
| Tripartite within-stratum site homogeneity (S1) | Chi2 across 4 sites x 8 cells per stratum: `p = 0.468, 0.130, 0.104` | Homogeneous within strata | FORCED BY DATA |
| Platform consistency of catchment `p_hat` (S1) | Chi2(df=2) per catchment across 3 platforms: all 7 `p in [0.175, 0.992]` | Consistent across all 7 catchments | FORCED BY DATA |
| Wastewater single regional `gamma_dil` vs plant-specific `gamma_c` (S2) | Homogeneity `F(6, 1036) = 1.396, p = 0.2131`; FIOR-07 own `gamma = 1.415 (SE 0.021)` | Pooled `gamma_dil` statistically supported; per-plant `gamma_c` remains a mild finite-sample rival | COMPATIBLE (check band) |
| Wastewater power-law form vs rainfall / `(logFR)^2` (S2) | Rainfall `F = 0.945 (p = 0.331)`; quadratic `(logFR)^2` `F = 0.038 (p = 0.846)` | Pure power-law dilution `(Q/Q_dry)^gamma` | FORCED BY DATA |
| Serology affine linearity vs quadratic / log-log (S3) | Quadratic `F(1,33)`: `p = 0.509, 0.672, 0.564`; Log-log high-titer RMSE +37% to +47% worse (`LAB_ALPINE` 7.075 vs 5.180, `LAB_SOUTH` 4.495 vs 3.057) due to >10-SE nonzero intercepts | Pure affine model strongly favored; log-log power law refuted | FORCED BY DATA |
| Serology EQA batch invariance (S3) | Batch F-test `F(4,30)`: `p = 0.495, 0.661, 0.829`; furthermore B01 (`0.22-0.69`), B02 (`0.72-1.30`), B03 (`1.31-1.79`) are titer-range tiers, not full-range temporal batches | Pooling all 36 aliquots per lab is required; batch-specific fitting extrapolates 3x out of range | FORCED BY DATA |

### B3. Full Fork & Rival-Estimator Evidence Table (Computed in Code)

Across all 12+ required fork categories (estimand basis, population/window, comparison units, estimator family, curve form/ceiling, weights, missing/censored/boundary handling, unit/annualisation, rounding/order, constants), **58 individual rival specifications**, **125/150 cross-stream Cartesian combinations**, and **300 bootstrap draws** were executed in code.

**Headline Finding:** **0 of 58 individual rivals, 0 of 150 Cartesian combinations, and 0 of 300 bootstrap draws flip ANY catchment's intervention tier.** Every tier call is 100% forced. However, several genuinely competitive Stream 2 rivals (and combined cross-stream rivals) breach overly tight stated bands in `submission.md`.

| # | Fork Category | Specification / Rival Run in Code | Pin / Status | C1 | C2 | C3 | Reg | Alert Mean | Wk Cases | Tier Flip? | Band Enclosure vs Author Stated Bands |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | S1 Estimator | Converged HW EM MLE (`tol=1e-13`) + Binom MLE | Unpinned rival | 40.98 | 26.97 | 16.15 | 84.09 | 108.01 | 261.5 | NO | ALL IN BAND |
| 2 | S1 Prior / MAP | HW MAP Jeffreys (`alpha=0.5`) | Unpinned rival | 40.60 | 26.97 | 16.15 | 83.71 | 107.62 | 260.3 | NO | ALL IN BAND |
| 3 | S1 Prior / MAP | HW MAP Laplace (`alpha=1.0`) | Unpinned rival | 40.40 | 26.97 | 16.15 | 83.51 | 107.41 | 259.7 | NO | ALL IN BAND |
| 4 | S1 Prior / MAP | HW MAP Beta(`alpha=2.0`) | Unpinned rival | 40.11 | 26.97 | 16.15 | 83.23 | 107.12 | 258.8 | NO | ALL IN BAND |
| 5 | S1 Stratification | 12-Sentinel-Site Stratified HW EM | Unpinned rival | 40.92 | 26.97 | 16.15 | 84.04 | 107.95 | 261.4 | NO | ALL IN BAND |
| 6 | S1 Stratification | 1-Stratum Pooled 3-Test LCA (saturated) | Unpinned rival | 40.61 | 26.97 | 16.15 | 83.72 | 107.61 | 260.4 | NO | ALL IN BAND |
| 7 | S1 Stratification | 2-Stratum (LOW + HIGH only) HW EM | Unpinned rival | 41.19 | 26.97 | 16.15 | 84.30 | 108.03 | 262.2 | NO | ALL IN BAND |
| 8 | S1 Joint Likelihood | Joint MLE (Tripartite + Clinical Register) | Unpinned rival | 40.88 | 26.97 | 16.15 | 84.00 | 107.83 | 261.2 | NO | ALL IN BAND |
| 9 | S1 Curve/Dep | Cond-Dep HW LCA (PCR-Multiplex cov) | Refuted (LRT p=0.52, worse AIC/BIC) | 42.13 | 26.97 | 16.15 | 85.24 | 109.04 | 265.1 | NO | Out (C1 +0.73, REG +0.30; refuted by LRT) |
| 10 | S1 Weights | IVW Rogan-Gladen across 3 platforms | Unpinned rival | 40.92 | 26.97 | 16.15 | 84.04 | 107.98 | 261.4 | NO | ALL IN BAND |
| 11 | S1 Weights | Sample-Size Weighted Rogan-Gladen | Unpinned rival | 41.17 | 26.97 | 16.15 | 84.28 | 108.21 | 262.1 | NO | ALL IN BAND |
| 12 | S1 Weights | Mix-Weighted `(Se_bar, Sp_bar)` RG | Unpinned rival | 41.03 | 26.97 | 16.15 | 84.15 | 108.09 | 261.7 | NO | ALL IN BAND |
| 13 | S1 Weights | Equal-Weighted 3-Platform RG | Unpinned rival | 41.02 | 26.97 | 16.15 | 84.14 | 108.16 | 261.7 | NO | ALL IN BAND |
| 14 | S1 Subset | Sentinel-PCR-Only Adjusted (drops 82-95% data) | Refuted by Sec. 2.1 | 41.63 | 26.97 | 16.15 | 84.74 | 107.08 | 263.5 | NO | Out (C1 +0.23, INVE +1.18; drops data) |
| 15 | S1 Window/Pop | Monthly-Stratified Mean Binom MLE | Unpinned rival | 40.97 | 26.97 | 16.15 | 84.08 | 108.02 | 261.5 | NO | ALL IN BAND |
| 16 | S1 Population | Age-Standardized Equal-Weight Binom MLE | Unpinned rival | 40.99 | 26.97 | 16.15 | 84.11 | 108.07 | 261.6 | NO | ALL IN BAND |
| 17 | S2 Dilution Est | D2-Spline `gamma=1.423` + Gamma(3d) D2 | Unpinned rival | 40.97 | 26.93 | 16.15 | 84.05 | 108.04 | 261.4 | NO | ALL IN BAND |
| 18 | S2 Dilution Est | First-Diff `gamma=1.409` + Gamma(3d) D2(lam=5) | Unpinned rival | 40.97 | 26.82 | 16.15 | 83.94 | 107.72 | 261.0 | NO | ALL IN BAND |
| 19 | S2 Dilution Est | First-Diff `gamma=1.409` + Gamma(3d) GCV-D2 | **Competitive rival** | 40.97 | **26.69** | 16.15 | 83.80 | 107.40 | 260.6 | NO | **BREACH: C2 26.69 < 26.80 (-0.11)** |
| 20 | S2 Dilution Est | Second-Diff `gamma=1.402` + Gamma(3d) D2(lam=5) | **Competitive rival** | 40.97 | **26.76** | 16.15 | 83.87 | 107.55 | 260.8 | NO | **BREACH: C2 26.76 < 26.80 (-0.04)** |
| 21 | S2 Dilution Est | Second-Diff `gamma=1.402` + D1 GCV(lam=2.15) | **Competitive rival** | 40.97 | **26.56** | 16.15 | 83.68 | 107.18 | 260.2 | NO | **BREACH: C2 26.56 < 26.80 (-0.24); FIOR-07 106.19 < 106.42 (-0.23)** |
| 22 | S2 Dilution Est | Centered Rolling-7d `gamma=1.419` + Gamma(3d) | Unpinned rival | 40.97 | 26.90 | 16.15 | 84.02 | 107.95 | 261.3 | NO | ALL IN BAND |
| 23 | S2 Dilution Est | Week FE + LinTrend `gamma=1.414` + Gamma(3d) | Unpinned rival | 40.97 | 26.86 | 16.15 | 83.97 | 107.83 | 261.2 | NO | ALL IN BAND |
| 24 | S2 Dilution Est | Naive Calendar-Week FE (no trend) `gamma=1.365` | Downward-biased by ramp trend | 40.97 | 26.46 | 16.15 | 83.58 | 106.73 | 259.9 | NO | Out (C2 -0.34, FIOR-07 104.51; omitted ramp trend) |
| 25 | S2 Dilution Est | Huber-Spline `gamma=1.428` + Gamma(3d) D2 | Unpinned rival | 40.97 | 26.97 | 16.15 | 84.09 | 108.15 | 261.5 | NO | ALL IN BAND |
| 26 | S2 Grouping | Per-Plant `gamma_c` (D2 spline) | **Competitive rival** | 40.97 | 26.95 | 16.15 | 84.07 | 107.73 | 261.4 | NO | **BREACH: OAMA-04 76.62 > 76.56 (+0.06)** |
| 27 | S2 Grouping | Per-Plant `gamma_c` (First-Diff) | Unpinned rival | 40.97 | 26.84 | 16.15 | 83.95 | 107.45 | 261.1 | NO | ALL IN BAND |
| 28 | S2 Curve/Kernel | Flow-Adj Only (No Deconv, Unsmoothed) | Sec. 2.2 implies deconv | 40.97 | 26.90 | 16.15 | 84.02 | 108.02 | 261.3 | NO | ALL IN BAND |
| 29 | S2 Curve/Kernel | Flow-Adj Only (No Deconv, Smoothed) | Sec. 2.2 implies deconv | 40.97 | 26.78 | 16.15 | 83.89 | 107.79 | 260.9 | NO | C2 26.78 < 26.80 (-0.02) |
| 30 | S2 Curve/Kernel | Exp(rate=0.35) GCV-D2 (`lam=68.1`) | Unpinned rival | 40.97 | 26.87 | 16.15 | 83.99 | 107.99 | 261.2 | NO | ALL IN BAND |
| 31 | S2 Curve/Kernel | Gamma(mean=3d) GCV-D2 (`lam=68.1`) | **Competitive rival** | 40.97 | **26.80** | 16.15 | 83.91 | 107.88 | 261.0 | NO | **EDGE: C2 26.799 < 26.80 (-0.001)** |
| 32 | S2 Curve/Kernel | Gamma(mean=5d) GCV-D2 (`lam=46.4`) | Unpinned rival | 40.97 | 27.01 | 16.15 | 84.13 | 108.20 | 261.6 | NO | ALL IN BAND |
| 33 | S2 Curve/Kernel | Weibull(mean=3.5d) GCV-D2 (`lam=68.1`) | **Competitive rival** | 40.97 | **26.80** | 16.15 | 83.91 | 107.87 | 261.0 | NO | **EDGE: C2 26.798 < 26.80 (-0.002)** |
| 34 | S2 Curve/Kernel | Lognorm(mean=4.2d) GCV-D2 (`lam=46.4`) | Unpinned rival | 40.97 | 26.93 | 16.15 | 84.05 | 108.08 | 261.4 | NO | ALL IN BAND |
| 35 | S2 Curve/Kernel | Lognorm(mean=5.8d) GCV-D2 (w/ Huber `gamma`) | **Competitive rival** | 40.97 | 27.22 | 16.15 | 84.33 | 108.57 | 262.3 | NO | **BREACH: FIOR-07 109.29 > 109.19 (+0.10)** |
| 36 | S2 Regularizer | 1st-Diff D1 Tikhonov GCV (`lam=2.15`) | **Competitive rival** | 40.97 | **26.74** | 16.15 | 83.85 | 107.74 | 260.8 | NO | **BREACH: C2 26.74 < 26.80 (-0.06)** |
| 37 | S2 Deconv Method | Richardson-Lucy EM (iter=10) | Unpinned rival | 40.97 | 27.17 | 16.15 | 84.28 | 108.41 | 262.1 | NO | ALL IN BAND |
| 38 | S2 Deconv Method | Richardson-Lucy EM (iter=20) | **Competitive rival** | 40.97 | **27.34** | 16.15 | 84.46 | 108.75 | 262.7 | NO | **BREACH: C2 27.34 > 27.30 (+0.04); FIOR-07 109.32 > 109.19 (+0.13)** |
| 39 | S2 Deconv Method | Log-Scale Non-Negative Deconv (D2) | Unpinned rival | 40.97 | 26.90 | 16.15 | 84.02 | 108.00 | 261.3 | NO | ALL IN BAND |
| 40 | S2 Window | Peak Contiguous 14-Day Window (vs Top-14 days) | Unpinned rival | 40.97 | **26.80** | 16.15 | 83.91 | 107.88 | 261.0 | NO | **EDGE: C2 26.798 < 26.80 (-0.002)** |
| 41 | S3 Calibration | Forward OLS (`y ~ a + b*x`, inverted) | Author baseline | 40.97 | 26.97 | 16.15 | 84.08 | 107.99 | 261.5 | NO | ALL IN BAND |
| 42 | S3 Calibration | Inverse OLS (`x ~ c + d*y`, direct) | Unpinned rival | 40.97 | 26.97 | 15.98 | 83.92 | 107.79 | 261.0 | NO | ALL IN BAND |
| 43 | S3 Calibration | Orthogonal TLS (`lambda=1`) | Unpinned rival | 40.97 | 26.97 | 16.10 | 84.04 | 107.95 | 261.4 | NO | ALL IN BAND |
| 44 | S3 Calibration | Deming Regression (`lambda=5`) | Unpinned rival | 40.97 | 26.97 | 16.11 | 84.04 | 107.96 | 261.4 | NO | ALL IN BAND |
| 45 | S3 Calibration | Passing-Bablok (CLSI EP09 clinical standard) | Unpinned rival | 40.97 | 26.97 | 16.18 | 84.11 | 108.06 | 261.6 | NO | ALL IN BAND |
| 46 | S3 Robust | Huber M-Estimator (Forward / Inverse) | Unpinned rival | 40.97 | 26.97 | 16.22 / 16.05 | 84.16 / 83.99 | 108.05 / 107.86 | 261.7 / 261.2 | NO | ALL IN BAND |
| 47 | S3 Robust | Theil-Sen Conover `median(y-b*x)` / `sklearn` | Unpinned rival | 40.97 | 26.97 | 16.20 / 16.19 | 84.14 / 84.12 | 108.02 / 108.00 | 261.7 / 261.6 | NO | ALL IN BAND |
| 48 | S3 Robust | `scipy.stats.theilslopes` (`median(y)-b*median(x)`) | Noisy finite-sample intercept (+16% RMSE on `LAB_ALPINE`) | 40.97 | 26.97 | **16.73** | 84.67 | 108.87 | 263.3 | NO | Out (C3 +0.43, CLUT +1.29, OAMA +1.22, GORE +0.45) |
| 49 | S3 Weights | WLS (`w=1/x` and `w=1/x^2`) | Unpinned rival | 40.97 | 26.97 | 16.10 / 16.13 | 84.04 / 84.07 | 107.91 / 107.74 | 261.4 / 261.5 | NO | ALL IN BAND |
| 50 | S3 Curve Form | Quadratic Calibration (`x ~ y + y^2`) | Unpinned rival | 40.97 | 26.97 | 16.15 | 84.09 | 108.01 | 261.5 | NO | ALL IN BAND |
| 51 | S3 Curve Form | Log-Log Power Calibration (`log x ~ log y`) | Refuted (+37-47% hi-titer RMSE) | 40.97 | 26.97 | 16.97 | 84.91 | 108.88 | 264.1 | NO | Out (C3 +0.67; refuted by nonzero intercept) |
| 52 | S3 Window | High-Titer Local Affine (`ref >= 0.8`) | Unpinned rival | 40.97 | 26.97 | 16.28 | 84.22 | 108.15 | 261.9 | NO | ALL IN BAND |
| 53 | S3 Grouping | Batch-Specific Affine (Nearest EQA) | Refuted (batches are titer tiers, F p>0.49) | 40.97 | 26.97 | 16.28 | 84.22 | 105.76 | 261.9 | NO | Out (CLUT -7.11; 3x out-of-range extrapolation) |
| 54 | S3 Population | Age-Standardized Serology | Unpinned rival | 40.97 | 26.97 | 16.16 | 84.10 | 107.99 | 261.5 | NO | ALL IN BAND |
| 55 | Cross-Stream | COMBO A: JointMLE + FD/Gamma5d + InvOLS | Clean rival combo | 40.88 | 26.90 | 15.98 | 83.76 | 107.51 | 260.5 | NO | ALL IN BAND |
| 56 | Cross-Stream | COMBO B: JeffreysHW + Lognorm4d + PassingBablok | Clean rival combo | 40.60 | 26.93 | 16.18 | 83.71 | 107.76 | 260.3 | NO | ALL IN BAND |
| 57 | Cross-Stream | COMBO C: IVW-RG + PerPlantGamma + HuberInv | Clean rival combo | 40.92 | 26.95 | 16.05 | 83.92 | 107.57 | 261.0 | NO | ALL IN BAND |
| 58 | Cross-Stream | COMBO D: 12SiteHW + FlowAdjNoDeconv + WLS(1/x) | Clean rival combo | 40.92 | 26.90 | 16.10 | 83.93 | 107.88 | 261.0 | NO | ALL IN BAND |
| 59 | Conformance (Pinned) | Keep `INTERIM` rows (violates Sec. 3.1) | PINNED by Sec. 3.1 | 45.93 | 26.97 | 16.15 | 89.05 | 113.71 | 277.0 | NO | Out (+4.53 on C1) |
| 60 | Conformance (Pinned) | Drop legacy DHB rows (violates Sec. 3.1) | PINNED by Sec. 3.1 | 41.04 | 26.97 | 16.15 | 84.15 | 109.02 | 261.7 | NO | Out (QUEE +2.36, OAMA -0.48) |
| 61 | Weights (Pinned) | Pop-Weighted Alert Group Mean (violates Sec. 5.1) | PINNED by Sec. 5.1 | 40.97 | 26.97 | 16.15 | 84.08 | 107.86 | 261.5 | NO | Within Alert band (107.86 vs 108.00) |
| 62 | Boundary/Ties | `>` vs `>=` at `1.65 IU/mL`; exact ties check | PINNED by Sec. 2.3 | 40.97 | 26.97 | 16.15 | 84.08 | 108.00 | 261.5 | NO | 0 exact ties at 1.65 (2 rows within 1e-4) |
| 63 | Constants | All thresholds (`95.0`, `60.0`, `1.65`, `14` days, outlook factors, conversion `1.0`) | PINNED by Standard + `winter_surveillance_outlook_2027.xlsx` | 40.97 | 26.97 | 16.15 | 84.08 | 108.00 | 261.5 | NO | 0 unpinned external constants |

### B4. Clean Core 125-Combo Cross-Specification Envelope vs Stated Bands & Bootstrap Reference

Crossing 5 clean S1 rivals (`HW_MLE`, `HW_Laplace`, `HW_Beta2`, `HW_NWeightRG`, `HW_2StratLH`) x 5 clean S2 rivals (`Spl_G3_D2`, `FD_G3_D2GCV`, `SD_G3_D1GCV`, `Hub_LN6_D2GCV`, `Hub_RL15`) x 5 clean S3 rivals (`FwdOLS`, `InvOLS`, `PassingBablok`, `HuberFwd`, `TheilSenConover`) = 125 estimand-faithful combinations (excluding data-refuted models and `scipy`'s biased separate-median Theil-Sen intercept):

| Graded Metric | Author Point | Author Stated Band | Clean Core 125-Combo Envelope | Gap Outside Stated Band | Bootstrap 95% CI (B=300, sampling ref) | Recommended Band Update (Solution-Only) |
|---|---:|---|---|---|---|---|
| **C1 (Regional Clinical)** | 40.97 | 39.45 to 41.40 | 40.11 to 41.19 | None (PASS) | 38.75 to 42.95 | Keep `39.45 to 41.40` |
| **C2 (Regional Wastewater)** | 26.96 | 26.80 to 27.30 | **26.56 to 27.30** (RL-20: 27.34) | **LOW -0.24 / HIGH +0.04** | 26.49 to 27.28 | Widen to **`26.50 to 27.40`** |
| **C3 (Regional Serology)** | 16.15 | 15.92 to 16.30 | 15.98 to 16.22 (scipy-TS: 16.73) | None on Clean Core | 15.34 to 16.90 | Keep `15.92 to 16.30` (or `15.90 to 16.40`) |
| **Regional Mean** | 84.08 | 82.48 to 84.94 | 82.66 to 84.70 | None (PASS) | 81.66 to 86.19 | Keep `82.48 to 84.94` |
| **Alert Group Mean** | 108.00 | 106.27 to 108.85 | **106.17 to 108.97** | **LOW -0.10 / HIGH +0.12** | 105.36 to 111.26 | Widen to **`106.10 to 109.10`** |
| **Total Weekly Cases** | 261.5 | 256.5 to 264.2 | 257.1 to 263.4 | None (PASS) | 254.0 to 268.1 | Keep `256.5 to 264.2` |
| **Alert Group Weekly Cases** | **OMITTED** (88.4) | **OMITTED** | **87.0 to 89.0** | **MISSING** | 85.4 to 92.2 | **ADD: `88.4` (band `87.0 to 89.0`)** |
| **CLUT-05** | 108.52 | 107.17 to 109.37 | **107.13 to 109.16** | **LOW -0.04** (marginal) | 104.90 to 111.54 | Widen lower to **`107.05 to 109.40`** |
| **FIOR-07** | 107.86 | 106.42 to 109.19 | **105.45 to 110.18** | **LOW -0.97 / HIGH +0.99** | 104.87 to 111.60 | Widen to **`105.40 to 110.25`** |
| **QUEE-03** | 107.62 | 105.02 to 108.98 | 105.93 to 108.19 | None (PASS) | 101.44 to 113.72 | Keep `105.02 to 108.98` |
| **INVE-02** | 79.82 | 78.17 to 80.84 | **78.43 to 81.00** | **HIGH +0.16** | 75.86 to 83.45 | Widen upper to **`78.17 to 81.10`** |
| **DUNE-01** | 76.93 | 75.50 to 78.01 | 75.71 to 77.69 | None (PASS) | 73.84 to 79.41 | Keep `75.50 to 78.01` |
| **OAMA-04** | 75.87 | 74.46 to 76.56 | **74.03 to 76.71** | **LOW -0.43 / HIGH +0.15** | 72.45 to 79.10 | Widen to **`74.00 to 76.80`** |
| **GORE-06** | 42.00 | 40.89 to 42.79 | 40.93 to 42.67 | None (PASS) | 39.52 to 44.07 | Keep `40.89 to 42.79` |

Note on uncertainty basis: Standard Section 5.1 explicitly pins uncertainty ranges as the **cross-specification estimation sensitivity envelope** across defensible calibration specifications (not a random-sample bootstrap confidence interval). Bootstrap 95% CIs are wider due to finite-sample variance in tripartite swabs (`n=4,500`) and aliquots (`n=36`/lab), yet still produce **0/300 tier flips** across all 7 catchments.

### B5. Giveaway Check & Gate B Vocabulary Check

- **Golden figure scan:** 0 occurrences of any deciding golden figure (`84.08`, `261.5`, `40.97`, `26.96`, `16.15`, catchment totals, model parameters, or F1/F2/F3 values) across all 13 input files.
- **Method-giveaway scan:** 0 occurrences of method vocabulary (`hui-walter`, `latent class`, `rogan-gladen`, `deconvolution`, `tikhonov`, `power-law`, `exponent`, `nonlinear`, `11-day`, `affine`, `slope compression`, `ols`, `deming`, `passing-bablok`, `falsification`, `shortcut`, `ablation`) in `prompt.txt`, `osph_surveillance_standard_2027.pdf`, `osph_winter_preparedness_brief_2027.pdf`, `immunization_clinic_schedule_2026.pdf`, `winter_surveillance_outlook_2027.xlsx`, and `hospital_bed_occupancy_2026.xlsx`.
- **Gate B action/entity vocabulary:** 28 of 28 distinctive terms used in Final Recommendation appear verbatim in the shipped input files.
- **Data anomalies check:** Zero missing values, zero unparseable dates, zero unmapped catchment codes, zero exact 1.65 boundary ties in FINAL serology, and 100% deterministic resolution of INTERIM duplicates and `copies/L` units under Standard Sections 2.2 and 3.1.

---

## Fix (Exact Required Changes - Solution-Only)

**No edits are required to `prompt.txt` or `target/` (`target.zip`).** All required repairs are solution-only (in `submission.md` and, where mirrored, golden workbook/deck display bands):

1. **[FIX_NOW - Solution-Only] Add omitted Outbreak Alert Group Weekly Community Case Total:**
   - **Where:** `submission.md` Final Recommendation and Supplementary Question 2 (plus golden workbook summary if omitted).
   - **Exact change:** Explicitly report **Outbreak Alert Group Weekly Community Cases = 88.4 cases per week** (88.5 from rounded catchment rows; cross-specification band **87.0 to 89.0 cases per week**) alongside Full Network Weekly Community Cases (`261.5`, band `256.5 to 264.2`) to fulfill the prompt's explicit request for "weekly community case totals across the alert group and the full network".
2. **[FIX_NOW - Solution-Only] Widen tight Stream 2 and downstream honest estimation bands:**
   - **Where:** `submission.md` Final Recommendation, Supplementary Questions 1 and 2, and Critical Component C2 (and corresponding golden deliverable uncertainty columns).
   - **Exact change:** Update the stated cross-specification bands to enclose all competitive estimand-faithful rivals (First-Diff/Second-Diff `gamma_dil`, GCV-D2 Gamma/Weibull/Lognormal, GCV-D1 Tikhonov, Richardson-Lucy EM, and per-plant `gamma_c`):
     - `C2`: `26.80 to 27.30` -> **`26.50 to 27.40`**
     - `FIOR-07`: `106.42 to 109.19` -> **`105.40 to 110.25`**
     - `OAMA-04`: `74.46 to 76.56` -> **`74.00 to 76.80`**
     - `INVE-02`: `78.17 to 80.84` -> **`78.17 to 81.10`**
     - `CLUT-05`: `107.17 to 109.37` -> **`107.05 to 109.40`**
     - `Outbreak Alert Group Mean`: `106.27 to 108.85` -> **`106.10 to 109.10`**
   - Even after widening, every band stays >= 10.40 cases/100k away from the 60.0 and 95.0 intervention thresholds and >= 2.77 cases/100k clear of the linear-flow failure (`C2 = 23.73`).
3. **[MINOR - Solution-Only] Step-by-Step prose and F1 precision cleanup:**
   - **Where:** `submission.md` Step 1 and Supplementary Question 3.
   - **Exact change:** Replace "9,839 Q1 clinical swab records" with "9,839 April-May (early-season) FINAL clinical swab records" (since those records span 2026-04-01 through 2026-05-31). Optionally confirm whether `F1 = 0.350 pp` used an un-converged EM iteration or prior versus exact converged MLE `0.314 pp` (and similarly verify over-correction F3 `88.878` vs `90.916`), noting neither changes any deciding figure or validation ranking.
