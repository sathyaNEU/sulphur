# Determinism Check Report: ag_task6 (Holistic Audit v6, Determinism Mode, v2 Pass 2)

Audit date: 2026-12-11
Workspace: `/tmp/det-ag_task6-v2/` (strict isolation: only `prompt.txt`, `submission.md`, and the 15 files under `inputs/` were read)
Checksums:
- `prompt.txt`: `c100c35d25884e2cb4d263d1520d2d98` (verified in workspace)
- `submission.md`: `61cb2a98e0d049b2fcebff7437cbf314` (verified in workspace)
- `target.zip`: `554ef74c6cfc054fe93a115e52962f3b` (expected; isolated workspace mounts the 15 extracted files under `inputs/` directly, so the archive file outside `/tmp/det-ag_task6-v2/` was not touched)

**Verdict: DETERMINISTIC**
**Disposition: FIX_NOW**

---

## Audit Summary (Step 0, Part A, Part B)

- `step_0_preflight`: passed (all required answer blocks are populated with computed figures: Final Recommendation, Supplementary Questions, Step-by-Step with `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` labels, plus Alternative Answers / Paths; all 15 input files belong to the Trondelag Regional Enterprise Board 2027 cluster renewal task with exact cluster codes, file names, dates, and entity identifiers matching).
- `correctness`: passed
- `decision_reproduces`: yes (`ORDA-MET`, `TROND-MAR`, `STEI-AGR` = `FULL_RENEWAL`; `VERD-FAB` = `TRANSITION`; `STJO-LOG`, `NAMS-FOR` = `SUNSET`)
- `determinism`: pinned (0 classification flips across 20,026 simultaneous Cartesian `S1 x S2 x S3` combinations; answer-block-only `FIX_NOW` band widening required in `submission.md` for Step 3 direct cluster-by-cluster catchment-sum estimators and Step 2 `post_m - pre01` difference-in-discontinuities)
- `unpinned_forks`: none that change any cluster renewal call. Two defensible estimator families step outside the author's currently stated bands in `submission.md` while keeping all 6 renewal calls unchanged and remaining far separated from all wrong approaches: (1) Step 3 direct cluster-by-cluster catchment-sum estimators (joint linear-trend DiD, joint 360-unit panel FE + month FE + unit linear trends, pre-detrended catchment-sum DiD, direct quadratic-trend DiD, and pre-detrended Callaway-Sant'Anna 2021) place `VERD-FAB` at NOK 11.22M to 11.50M (vs stated band 11.74 to 14.39), `TROND-MAR` down to NOK 20.27M (vs 20.42 to 22.83), `STEI-AGR` down to NOK 10.76M (vs 11.34 to 14.21), and `ORDA-MET` up to NOK 14.65M (vs 11.11 to 13.93); (2) Step 2 difference-in-discontinuities (`post_m - pre01`, `h = 0.10` to `0.14`) places `NAMS-FOR` at NOK 7.36M to 7.56M (vs stated band 3.69 to 7.32). Both are settled cleanly by widening five stated band endpoints in `submission.md` without touching `prompt.txt` or `inputs/`.
- `mismatches`: none affecting any committed cluster figure, total, or renewal call. Two minor non-blocking precision/specification notes: (a) Step 1 Lin (2013) `MID_DOMESTIC` tier CATE recomputes to `137.79519` kNOK (rounds to `137.80`, printed as `137.79`; all six cluster projections in NOK M still match to 0.01); (b) Step 2 golden local-linear RD includes `pre34` alongside `pre01` and `r`, creating near-exact collinearity (`cond_num = 3.58e+08`) driven solely by 5-decimal rounding of `baseline_dip_score` (`<= 1e-5`); dropping redundant `pre34` shifts cluster totals by `<= 0.02` NOK M (`TOTAL` 91.27 vs 91.16, well inside every band).
- `giveaway_check`: clean (all 15 files scanned across CSV, XLSX formulas/values/comments/hidden sheets, and PDF text/tables; zero decisive figures, zero calls, zero solver scripts; `historical_cluster_program_summary_2024_2026.xlsx` contains only raw unadjusted monitoring summaries; the three administrative files are explicitly excluded by `TREB_Regional_Renewal_Policy_2027.pdf` Section 1.2).
- `reproducibility`: no random step (all golden, rival, and falsification estimators are closed-form OLS/WLS/IRLS algebraic computations).
- `alternatives_box`: filled (6 valid routes across Steps 1 to 3 and 2 tempting wrong approaches; every listed figure and pin reproduces in code, and we recommend adding direct cluster-by-cluster catchment-sum DiD to the valid routes under `FIX_NOW`).

---

## Part A: Independent Derivation and `figures_checked`

All figures were independently derived from `/tmp/det-ag_task6-v2/inputs/` in `python3 -I` before comparing against `submission.md`.

### A.1 Data Hygiene and Boundary Check (Around `-0.07`)

| Dataset / Check | Independent Value | Author Value | Status |
|---|---|---|---|
| `cluster_renewal_proposals_2027.xlsx` (`PROPOSED_2027` / `DRAFT_2026`) | 6 retained / 2 dropped | 6 retained / 2 dropped | Agree |
| `cluster_firm_register_2027.xlsx` (`PROPOSED_2027` / `DRAFT_2026`) | 6 retained / 2 dropped (584 firms) | 6 retained / 2 dropped | Agree |
| `stabilization_eligibility_2027.xlsx` (`Eligible_Firms_2027`) | 584 unique applicants (matches proposals) | 584 applicants across 6 clusters | Agree |
| Step 1 grant panel raw / exact `grant_obs_id` dupes / clean / unique SMEs | 24,150 / 150 / 24,000 / 6,000 | 24,150 / 150 / 24,000 / 6,000 | Agree |
| Step 1 slash dates (deduped) / pre-2025 legacy codes | 6,504 / 12,000 | 6,504 / 12,000 | Agree |
| Step 2 stabilization panel raw / exact `panel_obs_id` dupes / clean / firms | 100,180 / 180 / 100,000 / 10,000 | 100,180 / 180 / 100,000 / 10,000 | Agree |
| Step 2 slash dates (deduped) / pre-2025 legacy codes / enrolled firms | 24,991 / 40,000 / 1,244 | 24,991 / 40,000 / 1,244 | Agree |
| Step 2 `-0.07` boundary check (`reported` vs `recomputed dip`, `<=` vs `<`) | Max diff `1.0e-5`; closest enrolled `-0.07054`, closest ineligible `-0.06948`; 0 firms in `[-0.0705, -0.0695]`; 100% sharp compliance (`1,244` vs `8,756`) | Strict threshold at `<= -0.07` (1,244 enrolled) | Agree (zero boundary anomaly) |
| Step 3 voucher panel raw / exact `sales_obs_id` dupes / clean / estabs | 17,390 / 110 / 17,280 / 360 | 17,390 / 110 / 17,280 / 360 | Agree |
| Step 3 slash dates (deduped) / pre-2025 legacy codes | 4,489 / 6,912 | 4,489 / 6,912 | Agree |
| Administrative exclusions (`trondheim_office_facilities_report_2026.pdf`, `nordic_trade_fair_travel_expenses_2026.csv`, `regional_broadband_tower_uptime_2026.xlsx`) | Excluded by Policy Section 1.2 | Excluded by Policy Section 1.2 | Agree |

### A.2 Committed Cluster Figures, Totals, and Calls (`figures_checked`)

| Cluster | Step 1 (Auth / Mine, NOK M) | Step 2 (Auth / Mine, NOK M) | Step 3 (Auth / Mine, NOK M) | Combined Total (Auth / Mine, NOK M) | Call (Auth / Mine) | Status |
|---|---|---|---|---|---|---|
| `ORDA-MET` | 15.39 / 15.3905 | 26.27 / 26.2746 | 11.97 / 11.9684 | 53.63 / 53.6335 | `FULL_RENEWAL` / `FULL_RENEWAL` | Agree |
| `TROND-MAR` | 15.95 / 15.9452 | 15.78 / 15.7821 | 21.56 / 21.5584 | 53.29 / 53.2857 | `FULL_RENEWAL` / `FULL_RENEWAL` | Agree |
| `STEI-AGR` | 26.01 / 26.0078 | 14.71 / 14.7068 | 12.22 / 12.2177 | 52.93 / 52.9323 | `FULL_RENEWAL` / `FULL_RENEWAL` | Agree |
| `VERD-FAB` | 3.67 / 3.6742 | 23.59 / 23.5861 | 12.60 / 12.6017 | 39.86 / 39.8620 | `TRANSITION` / `TRANSITION` | Agree |
| `STJO-LOG` | 9.92 / 9.9170 | 4.76 / 4.7585 | 6.62 / 6.6189 | 21.29 / 21.2944 | `SUNSET` / `SUNSET` | Agree |
| `NAMS-FOR` | 10.11 / 10.1131 | 6.05 / 6.0529 | 2.72 / 2.7197 | 18.89 / 18.8857 | `SUNSET` / `SUNSET` | Agree |
| **Portfolio Total** | **81.05 / 81.0477** | **91.16 / 91.1610** | **67.68 / 67.6848** | **239.89 / 239.8936** | 3 Full / 1 Trans / 2 Sunset | **Agree** |

Internal consistency: all figures match identically across Final Recommendation, Supplementary Questions, Step-by-Step Result lines, and Combine. Combine sums unrounded floating-point schedules (`53.6335 -> 53.63`, `53.2857 -> 53.29`, `52.9323 -> 52.93`, `39.8620 -> 39.86`, `21.2944 -> 21.29`, `18.8857 -> 18.89`, `239.8936 -> 239.89`; minimum golden threshold margin `44.00 - 39.86 = 4.14` NOK M).

### A.3 Intermediate Parameters, Hurried Shortcuts, Alternatives Box, and F1-F3 Falsification Verification

| Claim in `submission.md` | Author Value | Independent Value | Status |
|---|---|---|---|
| Step 1 lottery award rates (`MICRO`, `MID`, `LARGE`) | 20.1%, 50.1%, 79.3% | 20.07%, 50.15%, 79.31% | Agree |
| Step 1 Lin (2013) tier CATEs (`MICRO`, `MID`, `LARGE`, kNOK) | 264.22, 137.79, 19.09 | 264.221, 137.795, 19.086 | Agree (0.005 kNOK rounding note on MID) |
| Step 1 shortcuts: unadjusted / tier-FE OLS (+cov+yr) / pooled Hajek IPW (kNOK) | 514.13 / 138.57 / 138.76 | 514.127 / 138.575 / 138.761 | Agree |
| Step 1 shortcut cluster values: `VERD-FAB` tier-FE / `STEI-AGR` pooled IPW (NOK M) | 13.58 / 14.71 | 13.580 / 14.709 | Agree |
| Step 1 F1 held-out 2026 MAE: golden / tier-FE / IPW / unadjusted (kNOK) | 8.23 / 79.32 / 79.27 / 379.44 | 8.232 / 79.317 / 79.267 / 379.440 | Agree |
| Step 2 golden RD parameters (`b0`, `b1`, kNOK/qtr) | 7.061, 62.287 | 7.0606, 62.2875 | Agree |
| Step 2 shortcuts: before-after / `q2..q4` TWFE `b0_did` / pooled RD (kNOK/qtr) | 82.16 / 30.27 / 38.43 | 82.159 / 30.275 / 38.434 | Agree |
| Step 2 shortcut cluster values: `STJO-LOG` TWFE / `ORDA-MET` pooled RD / flat 5.0 (NOK M) | 13.76 / 15.99 / 2.08 | 13.760 / 15.989 / 2.080 | Agree |
| Step 2 F2 2026-H1 MAE: golden / TWFE / before-after / pooled RD / flat 5.0 | 4.55 / 23.19 / 41.87 / 15.82 / 29.18 | 4.546 (no-cap resid; 4.705 with cap) / 23.191 / 41.865 / 15.823 / 29.178 | Agree |
| Step 3 golden parameters: `gross_m`, `cannib_slope`, share | 17.370, 16.621, 0.957 | 17.3701, 16.6212, 0.9569 | Agree |
| Step 3 shortcuts: `NAMS-FOR` rec-only trend / rec-only TWFE / `TROND-MAR` flat 78% | 19.59 / 32.88 / 5.14 | 19.594 / 32.876 / 5.136 | Agree |
| Step 3 F3 2026 non-recipient MAE: golden / rec-only / flat 48% / flat 78% | 0.471 / 8.211 / 3.344 / 5.941 | 0.4711 / 8.2109 / 3.3437 / 5.9412 | Agree |
| Box valid route `V_S1_aipw` (`VERD-FAB`, `STEI-AGR`) | 3.68, 25.99 | 3.68, 25.99 | Agree |
| Box valid route `V_S1_hajek_ipw` & `V_S1_huber` (`VERD-FAB`, `STEI-AGR`) | 3.51 to 3.63, 25.90 to 25.85 | 3.51 / 3.61 to 3.67, 25.90 / 25.81 to 25.97 | Agree |
| Box valid route `V_S2_unadj_rd_14` & `V_S2_bin3_unadj` (`STJO-LOG`, `ORDA-MET`) | 4.33 to 6.08, 26.57 to 23.29 | 4.33 / 6.08, 26.57 / 23.30 | Agree |
| Box valid route `V_S2_ancova_p3` & `V_S2_dyn_cf_ar` (`STJO-LOG`, `ORDA-MET`) | 3.80 to 2.77, 27.45 to 26.31 | 3.76 / 2.77, 27.48 / 26.31 | Agree |
| Box valid route `V_S3_trend2_joint` (`NAMS-FOR`, `TROND-MAR`) | 3.99, 22.11 | 3.99, 22.11 | Agree |
| Box valid route `V_S3_catchment_agg` (`NAMS-FOR`, `TROND-MAR`) | 2.67, 20.82 | 2.67, 20.82 | Agree |
| Box wrong approach 1 (`VERD-FAB`, `STJO-LOG`, `NAMS-FOR`; composite F1-F3) | 67.69, 44.57, 46.07; 10.72x | 67.69, 44.57, 46.07; 10.72x | Agree |
| Box wrong approach 2 (`STEI-AGR`, `ORDA-MET`, `TROND-MAR`; composite F1-F3) | 35.24, 29.44, 36.86; 10.20x | 35.24, 29.44, 36.86; 10.21x | Agree |

---

## Part B: Determinism, Prompt-Instruction Replay, and Evidence Fork Table

### B.1 Prompt-Instruction Literal Replay

| Prompt / Policy Sentence | Literal Solver Action | Author Answer Matches? | Result |
|---|---|---|---|
| "Should the Trondelag Regional Enterprise Board renew, scale back, or sunset its 2027 industrial programs in each regional cluster?" | Classifies all 6 `PROPOSED_2027` clusters (dropping 2 `DRAFT_2026` rows per Policy Section 1.1) into renew, scale back (`Transition Support`), or sunset. | Yes | Pass |
| "Full renewal requires at least NOK 44 million in annual regional value-added, while transition support requires at least NOK 28 million." | Applies inclusive thresholds `>= 44.00` Full Renewal, `[28.00, 44.00)` Transition Support, `< 28.00` Sunset per Policy Section 1.1. | Yes | Pass |
| "An Excel workbook carries each cluster's projected 2027 modernization grant lift, stabilization credit lift, and net export voucher value-added in NOK millions alongside its renewal call." | Reports all three annual component schedules (NOK M/yr), combined totals, margins, and renewal calls across all 6 clusters in a linked workbook per Policy Section 3. | Yes | Pass |
| Policy Section 1.2 exclusions (headquarters, trade-delegation travel, broadband maintenance) | Excludes `trondheim_office_facilities_report_2026.pdf`, `nordic_trade_fair_travel_expenses_2026.csv`, and `regional_broadband_tower_uptime_2026.xlsx`. | Yes | Pass |
| Policy Section 2.1, 2.2, 2.3 population & annualization definitions | Uses scheduled 2027 firm-size mix (`/ 1000`), `4 * quarterly lift / 1000` across `Eligible_Firms_2027`, and `12 * monthly net catchment lift * planned_2027_voucher_estabs / 1000`. | Yes | Pass |

### B.2 Evidence Fork Table (98 Single-Step Estimators Executed in Code + 20,026-Combination Simultaneous Cartesian Grid)

All 98 defensible estimators across Steps 1 (17), 2 (62), and 3 (19), plus all wrong approaches, were executed in `python3 -I` (`work/part_b_forks.py` and `work/deep_checks.py`). Key rows across every choice point are summarized below.

| # | Step | Alternative / Fork (Source) | Key Figures (NOK M/yr) | Leaves Stated Band? | Call Flips? | Pin / Convention Class |
|---|---|---|---|---|---|---|
| 1 | S1 | Pure stratified diff-in-means (`S1_04`, choice point) | ORDA 15.31, STEI 25.90, VERD 3.51, TOT 80.42 | No | No | Valid route (inside band) |
| 2 | S1 | Stratified Doubly Robust AIPW (`S1_07`, box valid / strongest rival) | ORDA 15.39, STEI 25.99, VERD 3.68, TOT 81.03 | No | No | Valid route (inside band) |
| 3 | S1 | Stratified Hajek IPW logit (`S1_06`, box valid) | ORDA 15.38, STEI 25.99, VERD 3.67, TOT 81.01 | No | No | Valid route (inside band) |
| 4 | S1 | Huber-robust M-estimator (`S1_08`, box valid) | ORDA 15.37, STEI 25.97, VERD 3.67, TOT 80.94 | No | No | Valid route (inside band) |
| 5 | S1 | Within-firm FE panel (`S1_09`, strongest rival) | ORDA 15.44, STEI 26.12, VERD 3.72, TOT 81.39 | No | No | Valid route (inside band) |
| 6 | S1 | 18-cell cluster-by-tier CATE (`S1_10` dim / `S1_11` Lin, choice point) | STEI 25.38 / 25.47, VERD 3.39 / 3.50, TOT 79.45 / 80.19 | No | No | Valid route (inside band) |
| 7 | S1 | Sub-windows: 2024-2026 / 2025-2026 / 2023-2025 / 2026-only (`S1_12..15`) | STEI 24.75..26.40, VERD 3.61..3.89, TOT 78.34..81.91 | No | No | Valid route (inside band) |
| 8 | S1 | Winsorized 1% (`S1_16`) & un-deduped raw panel (`S1_17`) | TOT 80.20 / 81.06 | No | No | Valid route (inside band; dedup stated in Ops Guide 1.2) |
| 9 | S1 | Wrong: Unadjusted diff-in-means / Angrist tier-FE OLS / pooled IPW (box wrong) | VERD 50.38 / 13.58 / 13.60; STEI 54.50 / 14.69 / 14.71 | Yes | Yes (VERD flips to FULL) | Ruled out by standard practice (tier confounding / Angrist variance weights) + Ops Guide Sec 2 + F1 MAE (79.3 to 379.4 vs 8.23) |
| 10 | S2 | Canonical UNADJUSTED sharp LLRD, `h = 0.06..0.30` (triangular, 9 bw, choice point / strongest rival) | ORDA 25.83..27.15, STJO 3.71..4.66, NAMS 5.22..5.93, TOT 89.56..90.79 | No (0/9) | No | Valid route (all 9 inside band) |
| 11 | S2 | Canonical UNADJUSTED sharp LLRD at Imbens-Kalyanaraman `h_IK = 0.0646` (strongest rival) | ORDA 25.93, VERD 23.27, STJO 4.66, NAMS 5.94, TOT 89.87 | No | No | Valid route (inside band) |
| 12 | S2 | Unadjusted sharp LLRD rectangular (`h=0.10, 0.14`) & Epanechnikov (`h=0.14`) & no `r:cap` | ORDA 26.65..27.38, STJO 3.55..4.44, TOT 90.93..91.36 | No | No | Valid route (inside band) |
| 13 | S2 | Unadjusted local quadratic RD `p=2` (`h = 0.14..0.30`, 5 bw) & cov-adj `p=2` (3 bw) | ORDA 25.44..25.76, STJO 4.51..5.61, TOT 88.88..91.21 | No | No | Valid route (inside band) |
| 14 | S2 | Covariate-adjusted LLRD across `h = 0.06..0.30`, rect/epan kernels, `pre01`-only, recomputed dip | ORDA 25.79..27.24, STJO 3.83..5.02, TOT 90.41..91.35 | No | No | Valid route (inside band) |
| 15 | S2 | Non-parametric 3-bin & 4-bin sharp RD, WITHOUT & WITH covariates (8 specs, box valid / rival) | ORDA 23.31..25.86, STJO 4.42..6.77, NAMS 4.34..6.35, TOT 88.11..89.72 | No (0/8) | No | Valid route (all 8 inside band) |
| 16 | S2 | Difference-in-discontinuities `post_m - pre01` (`h = 0.10, 0.14, 0.20`) & `post_m - pre_all` (`h=0.14`) | `pre01 h=0.14`: NAMS 7.36 (`h=0.10`: 7.56, `h=0.20`: 6.76); `pre_all`: NAMS 6.76, TOT 90.45 | **Yes (NAMS-FOR only: 7.36 / 7.56 vs 7.32)** | No | Defensible panel-RD rival (F2 MAE 5.36); settle via `FIX_NOW` widening NAMS-FOR Step 2 upper bound from 7.32 to 7.56 |
| 17 | S2 | Single-quarter difference-in-discontinuities `post_m - pre2` (`h=0.14`, sensitivity) | TROND 14.16, STEI 13.14, VERD 21.92, TOT 81.17 | Yes (single-quarter `Q2` noise blip `+4.15` kNOK, `SE=2.76`) | No | High-variance single-quarter differencing; noted under `improve` |
| 18 | S2 | Pre-dip dynamic ANCOVA `p1, p2, p3` (with & without `r:cap`, 6 specs, box valid) | ORDA 26.05..27.48, STJO 2.80..4.40, TOT 85.98..91.82 | No | No | Valid route (inside band) |
| 19 | S2 | Untreated-panel AR(1) dynamic counterfactual (`q0..q4` linear & quadratic, box valid) | ORDA 25.77..26.31, STJO 2.77..3.06, TOT 84.74..85.51 | No | No | Valid route (inside band) |
| 20 | S2 | Post-window splits (`Q5-Q8` 1-yr, `Q5-Q7`, `Q8-Q9`, `Q6-Q9`, unadj & cov) & nonlinear `cap^2` | ORDA 25.81..26.80, STJO 4.19..5.29, TOT 88.98..93.27 | No | No | Valid route (inside band) |
| 21 | S2 | Cluster-specific RD (`h=0.14`, separate 8-param RD per cluster; sensitivity) | ORDA 17.56 (SE 2.90 vs 1.12 pooled, only 50 enrolled in `[0.77, 0.98]`), VERD 26.47, STJO 5.27 | Yes (massive variance inflation) | No (ORDA total 44.92 >= 44) | Refuted by homogeneity F-test (`F=1.56, p=0.113`) and sparse within-cluster support at extreme `cap` |
| 22 | S2 | Wrong: Before-after bounce / `q2..q4` TWFE DiD / pooled RD / flat 5.0 (box wrong) | STJO 13.76 (TWFE), ORDA 15.99 (pooled RD) / 2.08 (flat 5.0) | Yes | Yes (STJO flips to FULL under W1; ORDA flips to TRANS under flat 5.0) | Ruled out by standard practice (Ashenfelter dip / AR(1) RTM & omitted heterogeneity) + F2 MAE (15.82 to 41.87 vs 4.55) |
| 23 | S3 | Unit linear-trend DiD: unconstrained intercept (`S3_02`), empirical `lms` (`S3_03`), proper strict post dropping `rel=0` | ORDA 11.95..12.09, TROND 21.29..21.64, VERD 12.57..12.63, NAMS 2.56..2.68, TOT 67.13..67.82 | No | No | Valid route (all inside band) |
| 24 | S3 | Unit quadratic-trend joint DiD (`S3_05`, box valid) & pre-detrended linear (`S3_06..09`) | ORDA 11.57..12.78, TROND 21.04..22.11, VERD 12.23..13.36, NAMS 2.01..3.99, TOT 64.88..72.81 | No | No | Valid route (all inside band) |
| 25 | S3 | Paired catchment-sum DiD (joint `S3_13` & pre-detrended `S3_14`, parametric in `lms`, box valid) | TROND 20.82..21.13, VERD 12.18..12.53, NAMS 2.67..3.13, TOT 65.48..67.68 | No | No | Valid route (all inside band) |
| 26 | S3 | Joint 360-unit panel FE + month FE + unit linear trends (parametric `S3_16`) & CS 2021 pre-detrended (parametric `S3_18`) | ORDA 11.42..12.02, TROND 21.14..21.61, VERD 12.08..12.65, NAMS 1.93..2.78, TOT 64.27..68.01 | No | No | Valid route (all inside band) |
| 27 | S3 | **Direct cluster-by-cluster catchment-sum DiD**: joint linear (`S3_10`), 360-unit panel FE + month FE + unit trends (`S3_17`), `cluster*role` trends (strongest rival) | ORDA 12.95..13.07, TROND 20.83..21.13, STEI 12.67..12.96, **VERD 11.22..11.45**, STJO 6.48..6.55, NAMS 2.88..2.92, TOT 67.19..67.92 | **Yes (VERD-FAB: 11.22 to 11.45 vs 11.74..14.39)** | No | Defensible non-parametric cluster rival (F3 MAE 0.603 vs 0.471 golden); settle via `FIX_NOW` widening VERD-FAB Step 3 lower bound to 11.22 |
| 28 | S3 | **Direct cluster-by-cluster** pre-detrended catchment-sum (`S3_11`/`S3_15`), pre-detrended CS 2021 (`S3_19`), and direct quadratic (`S3_12`) (strongest rivals) | ORDA 11.86..**14.65**, TROND **20.27**..22.03, STEI **10.76**..13.83, **VERD 11.32..11.50**, NAMS 1.76..3.92, TOT 63.23..72.76 | **Yes (VERD 11.32..11.50; TROND 20.27; STEI 10.76; ORDA 14.65)** | No | Defensible non-parametric cluster rivals; settle via `FIX_NOW` widening four Step 3 band endpoints (still far from all wrong approaches) |
| 29 | S3 | Wrong: Plain TWFE catchment-sum WITHOUT unit trends (choice point) | NAMS-FOR = 21.82 (total 37.98 -> flips to TRANSITION) | Yes | Yes (NAMS-FOR flips) | Ruled out by decisive parallel-trends violation in pre-rollout months 0-23 (`NAMS-FOR` rec pre-slope `+0.5227 kNOK/mo`, `t=19.73, p=1.24e-86`; non-recip `+0.3209`, `t=12.39, p=2.98e-35`) + F3 MAE (1.840 vs 0.471) |
| 30 | S3 | Wrong: Recipient-only trend DiD / rec-only TWFE / flat 48% & 78% haircuts (box wrong) | NAMS 19.59 / 32.88; TROND 5.14 (flat 78%) | Yes | Yes (NAMS flips under rec-only; TROND flips under flat 78%) | Ruled out by Policy Section 2.3 ("accounting for ... any indirect value-added changes at competing establishments within the same local catchment") + F3 MAE (3.344 to 8.211 vs 0.471) |
| 31 | Joint | **Simultaneous Cartesian Grid `17 S1 x 62 S2 x 19 S3 = 20,026 combinations`** | ORDA `[48.20, 57.71]`, TROND `[47.82, 54.35]`, STEI `[48.20, 55.31]`, VERD `[35.95, 41.72]`, STJO `[17.81, 24.29]`, NAMS `[15.94, 21.77]` | n/a | **0 / 20,026 flips** | **Clear margin across every cluster** (minimum worst-case Cartesian margin `+2.28` NOK M at `VERD-FAB = 41.72` vs `44.00`) |

### B.3 Margin Assessment

- `margin`: **clear** on every cluster across the entire 20,026-combination simultaneous Cartesian product (`0` flips):
  - `ORDA-MET` (`FULL_RENEWAL`, `>= 44.00`): golden `53.63`, Cartesian range `[48.20, 57.71]`, min margin `+4.20` NOK M.
  - `TROND-MAR` (`FULL_RENEWAL`, `>= 44.00`): golden `53.29`, Cartesian range `[47.82, 54.35]`, min margin `+3.82` NOK M.
  - `STEI-AGR` (`FULL_RENEWAL`, `>= 44.00`): golden `52.93`, Cartesian range `[48.20, 55.31]`, min margin `+4.20` NOK M.
  - `VERD-FAB` (`TRANSITION`, `[28.00, 44.00)`): golden `39.86`, Cartesian range `[35.95, 41.72]`, min margin `+2.28` NOK M below 44.00 (`+7.95` NOK M above 28.00).
  - `STJO-LOG` (`SUNSET`, `< 28.00`): golden `21.29`, Cartesian range `[17.81, 24.29]`, min margin `+3.71` NOK M below 28.00.
  - `NAMS-FOR` (`SUNSET`, `< 28.00`): golden `18.89`, Cartesian range `[15.94, 21.77]`, min margin `+6.23` NOK M below 28.00.

---

## Fix (`FIX_NOW` - Answer-Block Edits Only)

- **prompt (`prompt.txt`)**: `none` (no changes needed; every instruction replays literally and pins the thresholds, entities, and deliverables cleanly).
- **input_files (`target.zip`)**: `none` (no changes needed; zero giveaways, zero boundary anomalies around `-0.07`, clean data pins against every wrong approach).
- **solution (`submission.md`)**: apply the following answer-block-only band and Alternatives Box updates (all updated bands remain widely separated from every wrong approach):
  1. **Step 3 bands (Supplementary Questions item 3 & Step 3 Result line):** widen four cluster endpoints to admit direct cluster-by-cluster catchment-sum DiD, joint 360-unit panel FE + month FE + unit linear trends, direct quadratic-trend DiD, and pre-detrended Callaway-Sant'Anna (2021):
     - `ORDA-MET`: change band from `11.11 to 13.93` to `11.11 to 14.65` (wrong recipient-only is `20.01`, flat 78% is `4.40`).
     - `TROND-MAR`: change band from `20.42 to 22.83` to `20.27 to 22.83` (wrong flat 78% is `5.14`, flat 48% is `12.14`).
     - `STEI-AGR`: change band from `11.34 to 14.21` to `10.76 to 14.21` (wrong recipient-only is `20.43`, flat 78% is `4.49`).
     - `VERD-FAB`: change band from `11.74 to 14.39` to `11.22 to 14.39` (wrong recipient-only is `19.80`, flat 78% is `4.36`).
     (`STJO-LOG` `5.63 to 9.13`, `NAMS-FOR` `1.23 to 6.53`, and six-cluster total `62.46 to 80.37` already cover all direct cluster-by-cluster estimators.)
  2. **Step 2 band (Supplementary Questions item 2f & Step 2 Result line):** widen `NAMS-FOR` upper bound from `7.32` to `7.56` (new band `3.69 to 7.56`) to admit canonical difference-in-discontinuities (`post_m - pre01` at `h = 0.10` to `0.14`: `7.36` to `7.56`; wrong `q2..q4` TWFE DiD is `14.56`, pooled RD is `13.84`).
  3. **Alternative Answers / Paths (Valid routes):** add direct cluster-by-cluster catchment-sum DiD / joint 360-unit panel FE + month FE + unit linear trends (`VERD-FAB` NOK 11.22 million to 11.25 million, `NAMS-FOR` NOK 2.88 million to 2.92 million, `TROND-MAR` NOK 20.83 million to 21.03 million, identical calls across all six clusters).
  4. **Optional minor text polish (non-blocking):** round `MID_DOMESTIC` tier CATE in Step 1 prose from `137.79` to `137.80` (`137.79519` kNOK; zero effect on any NOK M cluster figure), and note in Step 2 that `pre34` is collinear with `(pre01, baseline_dip_score)` up to 5-decimal rounding so dropping it gives nearly identical projections (`<= 0.02` NOK M per cluster).
