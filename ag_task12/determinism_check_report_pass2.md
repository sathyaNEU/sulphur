In-house replay of the platform's Holistic Audit v6 (determinism mode, Pass 2), 2026-12-10; prompt.txt 5c81243352a92695bdf38c3034372f98, target.zip 9e6abd318c867a9f9f3aa2b15a3181ed, submission.md 24d55b0d568ad8a563991105aa299492; workspace /tmp/holistic-ag_task12-determinism-cffs4wjw (16 input files; created 2026-12-10T01:03:22; client text guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md).

## Verdict and Disposition

- **Verdict:** DETERMINISTIC / PINNED (Step 0 PASS, Part A CORRECT, Part B PINNED; house Gates A, B, C, D, and E all PASS).
- **Disposition:** APPROVE (0 must_fix items; 0 regressions; all Pass 1 realism cleanups and prose/provenance items verified cleanly against the shipped files).
- **Scope note:** Determinism mode (pre-platform pass) covers Step 0, Part A, Part B, and house Gates A to E only. Part C (rubric/run grading) and Part D (difficulty pricing / Gates F to H) are intentionally excluded.

### Five-Line Summary

1. **Correctness (Part A / Gate A):** All 18 regional loss parameters, the Combine NZD 120.0 million ranking (`WAIK-DAIRY` #1 at NZD 3.188M vs runner-up `BOPL-HORT` NZD 2.450M, margin NZD 0.738M), all control reconciliations, all 6 Valid Routes, both Tempting Wrong Approaches (including exact EAD-weighted Excel vs unweighted CSV closed-LGD provenance), all ablation checks, and all out-of-time validation rankings reproduce independently from the 16 shipped files.
2. **Determinism (Part B / Gates B-E):** Every decisive rule, pricing formula, eligibility filter (`BINDING_2027` vs `DRAFT_2026`), retail exclusion (Policy Section 1.2), 36-month horizon, and 1 January 2027 Crown buyout termination is explicitly pinned in the shipped PDFs and workbooks with zero contradictions and zero giveaways.
3. **Fork Robustness (46 total runs across 16+ choice points):** Every one of 37 defensible estimation variants across Steps 1, 2, and 3 lands 100% inside all 18 stated bands (0 band misses across 222 book-level checks), and all 1,760 Cartesian cross-specification combinations select `WAIK-DAIRY` (0 flips; WAIK-DAIRY net return NZD 3.042M to 3.291M; thinnest #1-#2 margin NZD 0.468M).
4. **Realism Cleanups Verified:** Matured 2021-2025 offer cohorts (weekday-only, 12-month windows closed by 31 Dec 2026), 625 right-censored `IN_WORKOUT` spells (blank resolution dates and blank realized LGDs), weekday-only workout dates, generic retail exclusion wording in Policy Section 1.2, and exact Excel vs CSV closed-LGD provenance all verify with zero regressions.
5. **Remaining Must-Fix Items:** None (0 must_fix; 3 minor informational notes under `improve` only).

---

## Step 0: Pre-Flight Verification

1. **Answer present:** PASS. `Final recommendation`, `Answers to the supplementary questions` (all 18 regional loss parameters with bands plus workbook and slide deck specs), `Step-by-step solution` (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives` (6 Valid Routes + 2 Tempting Wrong Approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 16 files under `inputs/` match Waitemata Mutual Bank Ltd (WMB), its six canonical regional SME books (`WAIK-DAIRY`, `BOPL-HORT`, `AUCK-TECH`, `HAWK-FOOD`, `TARA-ENERGY`, `CANT-LOGI`) and legacy branch codes (`WMB-R1` through `WMB-R6`), the 31 December 2026 reporting as-of date, the indivisible NZD 120.0 million 2027 allocation envelope, and three retail operations files (`retail_term_deposit_rollovers_2026.csv`, `branch_atm_cash_replenishments_2026.xlsx`, `Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf`) cleanly excluded under Policy WMB-CAP-2027 Section 1.2.
3. **Data Hygiene, Realism Cleanups, and Control Reconciliations (computed in `work/step0_and_controls.py`):**
   - `sme_credit_offer_outcomes_2021_2025.csv`: 36,240 raw rows; 240 exact full-row duplicate `offer_id` batch-replay records (480 duplicate rows total, 100% identical across all columns); 36,000 deduplicated offers; 20,422 accepted takers (`1,693` taker defaults, `20` declined defaults, `1,713` total defaults); 21,529 pre-2024 legacy book codes (`0` pre-2024 canonical, `0` 2024+ legacy); offer dates run `2021-01-04` to `2025-12-31`, 100% Monday through Friday, so every 12-month bureau monitoring window closes on or before `2026-12-31`. Reconciles to `historical_book_credit_summary_2020_2026.xlsx` (`Book_Historical_Controls` max diff `3.96e-5` pp from 4dp display rounding; `Annual_Offer_Controls` exact cell-for-cell match).
   - `rbnz_sector_wholesale_benchmarks_2021_2026.csv`: 432 rows (72 months from `2021-01` to `2026-12` across 6 books); exact identity `wholesale_benchmark_pct == rbnz_ocr_base_pct + sector_funding_margin_pct` (max abs diff `1.78e-15`).
   - `primary_overdraft_drawdowns_2022_2026.csv` and `linked_subfacility_drawdowns_2022_2026.csv`: 7,380 raw primary rows; 180 exact full-row duplicate `drawdown_record_id` replay rows; 7,200 unique defaulted obligors joining 1-to-1 on `obligor_id`; 2,938 pre-2024 legacy book codes (`0` migration-date violations); default dates run `2022-01-03` to `2026-12-31`, 100% Monday through Friday; all 215 `NONE` sub-facility rows have `0.0` limit and `0.0` drawn. Equal-weighted obligor averages reconcile to `Book_Historical_Controls` (`hist_primary_ead_pct` max diff `3.87e-5` pp; `hist_combined_ead_pct` max diff `2.98e-5` pp).
   - `sme_workout_resolutions_2020_2026.csv`: 13,200 unique `workout_id` rows (`7,005 CURED`, `3,015 RECEIVERSHIP_LIQ`, `2,555 CROWN_BUYOUT`, `625 IN_WORKOUT`); 7,646 pre-2024 legacy codes (`0` migration-date violations); default dates `2020-01-03` to `2026-10-30` (100% Monday-Friday); closed resolution dates `2020-01-08` to `2026-12-31` (100% Monday-Friday); all 625 `IN_WORKOUT` rows have blank `resolution_date` and blank `realized_lgd_pct` (`0` closed rows have nulls); closed durations span `1` to `1,000` days (`<= 32.85` months) and open durations span `62` to `695` days (`<= 22.83` months). EAD-weighted closed LGDs reconcile to `Book_Historical_Controls` (`non_buyout_closed_lgd_pct` max diff `1.42e-4` pp and `all_closed_lgd_pct` max diff `1.26e-4` pp, attributable solely to 2dp CSV rounding of `ead_nzd_k` and `realized_lgd_pct`). Unweighted CSV all-closed LGDs are `TARA-ENERGY 22.58%` (`22.5798%`) and `WAIK-DAIRY 26.90%` (`26.8958%`), matching the author's provenance split verbatim.
   - `target_cohort_applicants_2027.csv` (9,600 rows, 1,600/book, 0 nulls) and `target_cohort_facility_profile_2027.csv` (3,000 rows, 500/book, 0 nulls; `AUCK-TECH` avg `u = 0.8673, r_sub = 0.5483`; `WAIK-DAIRY` avg `u = 0.2778, r_sub = 0.5579`) are clean and exact.
   - `expansion_proposals_2027.xlsx`: 6 `BINDING_2027` rows plus 2 superseded `DRAFT_2026` rows (`PROP-2026-D1` CANT-LOGI, `PROP-2026-D2` AUCK-TECH); `Pricing_Grid_Schedule` Row 2 states the exact continuous add-on rule `risk_tier_addon_pct = 0.85 * max(0, (700 - bureau_score) / 100)`. No hidden sheets, cell comments, or hidden formulas exist across any of the three input workbooks.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Independent Derivation vs Author Figures (All 18 Book Parameters and Combine)

Each of the three independent loss streams was derived directly from the shipped CSVs, PDFs, and workbooks using `python3 -I` scripts in `work/` before comparing against the author's written blocks.

#### Independent Step 1: Projected 2027 Marginal 12-Month Taker Default Rate (%)

- **Data checks:** All-offers probit confirms zero direct spread effect on intrinsic default (`spread_pct coef = -0.0255, z = -0.74`) and zero wholesale benchmark effect on either default (`z = -0.22`) or acceptance (`z = +0.21`), while excess spread strongly shifts acceptance (`coef = -1.2252, z = -58.36`), confirming the exclusion restriction and showing that raw-rate scorecards are severely confounded by the 2021-2025 RBNZ OCR hump (`5.53%` to `8.17%`).
- **Derived primary model:** Exact 60-point Gauss-Hermite full-information 4-way bivariate probit MLE with analytic gradients (converged `Success=True`, gradient norm `5.09e-9`, `LL = -27206.17`, `alpha_s = 1.2208` per 100 bps, `rho = 0.8035 +/- 0.0149`, 95% CI `[0.7743, 0.8327]`).

| Book | Derived Exact 4-Way Biprobit | Author Written | Diff (pp) | Author Band | Inside Band? | Outcome |
|---|---:|---:|---:|---|---|---|
| WAIK-DAIRY | 6.25% | 6.20% | -0.05 | 5.85% to 7.76% | Yes | Both defensible (in band) |
| BOPL-HORT | 3.78% | 3.76% | -0.02 | 3.45% to 4.01% | Yes | Both defensible (in band) |
| AUCK-TECH | 10.93% | 10.98% | +0.05 | 10.00% to 11.67% | Yes | Both defensible (in band) |
| HAWK-FOOD | 2.89% | 2.81% | -0.08 | 2.60% to 3.09% | Yes | Both defensible (in band) |
| TARA-ENERGY | 9.73% | 9.75% | +0.02 | 9.19% to 10.42% | Yes | Both defensible (in band) |
| CANT-LOGI | 16.26% | 16.42% | +0.16 | 13.07% to 17.24% | Yes | Both defensible (in band) |

- **Disagreement explanation (Part A step 5):** The author reports `rho = 0.827` and `alpha_s = 1.220`, whereas exact 4-way full-bureau MLE gives `rho = 0.8035` (`1.32` log-likelihood units higher, with `0.827` inside the 95% CI `[0.774, 0.833]`; method-of-moments matching `1,693` taker defaults gives `rho = 0.8252`; 3-way Heckman MLE gives `rho = 0.7444` with a flat profile LL differing by only `0.48` at `0.827`). The `0.02 to 0.16 pp` spread across the 6 books reflects minor numerical estimation/approximation variation, stays well within every stated band (and within the `+/-3%` relative band standard), and leaves the ranking and decision completely unchanged (`WAIK-DAIRY` #1 at NZD `3.177M` vs author NZD `3.188M`, diff `-0.011M`).
- **Step 1 Valid Routes, Hurried Baselines, and OOT Verification (2021-2023 train -> 2024-2025 3-band book-standardized test):**
  - `V_S1_cf_imr_logit`: derived `CANT-LOGI 16.1210%`, `WAIK-DAIRY 6.2991%` vs author `16.12%`, `6.30%` (EXACT).
  - `V_S1_rf_quad_logit`: derived `CANT-LOGI 15.4313%`, `WAIK-DAIRY 6.6985%` vs author `15.43%`, `6.70%` (EXACT).
  - Hurried raw-rate Basel taker logit (scored at Dec 2026 benchmark): derived `CANT-LOGI 7.7624%`, `WAIK-DAIRY 10.7849%` vs author `7.76%`, `10.78%` (EXACT).
  - Historical offered-pool averages: derived `CANT-LOGI 5.9500%`, `WAIK-DAIRY 5.1333%` vs author `5.95%`, `5.13%` (EXACT).
  - Step 1 OOT 3-band book-standardized MAE: raw-rate `2.5908 pp` vs author `2.591 pp` (EXACT); direct/offered-pool `4.9576 pp` vs author `4.958 pp` (EXACT); book taker average `2.8913 pp` vs author `2.891 pp` (EXACT); exact 4-way biprobit `0.3231 pp` (at `rho = 0.827`: `0.3924 pp`, IMR logit `0.3470 pp`, RF quad logit `0.3394 pp`) vs author `0.399 pp` (agrees cleanly in magnitude, 6.5x-8.0x lower than raw-rate).

#### Independent Step 2: Projected 2027 Total Obligor EAD Multiple (% of Primary Revolving Limit)

- **Data checks:** Empirical binning on `r_sub > 0.3` confirms primary draw caps tightly around `0.955-0.961` once `u > 0.75`, while sub-facility draw surges from `4.0%` of `r_sub` at `u < 0.5` (a small `~4.4%` baseline sub-facility draw) to `95.4%` of `r_sub` at `u > 0.88`. Book effects are absent once `(u, r_sub)` is controlled.
- **Derived primary model:** 9-point Gauss-Hermite two-channel capped drawdown and spillover NLS (`d1 = min(cap1, max(0, u + Z))`, `d2 = min(cap2 * r_sub, b_sub * r_sub + kappa * max(0, u + Z - tau))`) gives `mu_z = 0.2696`, `sd_z = 0.0700`, `cap1 = 0.9593`, `tau = 0.9112`, `kappa = 2.5300`, `cap2 = 0.9648`, `b_sub = 0.0437` (matching the author's reported `0.270, 0.070, 0.960, 0.911, 2.534, 0.965`).

| Book | Derived GH9+b_sub | Author Written | Diff (pp) | Author Band | Inside Band? | Outcome |
|---|---:|---:|---:|---|---|---|
| WAIK-DAIRY | 57.16% | 57.17% | +0.01 | 52.44% to 59.60% | Yes | Exact agreement |
| BOPL-HORT | 69.48% | 69.48% | 0.00 | 67.40% to 71.57% | Yes | Exact agreement |
| AUCK-TECH | 143.75% | 143.75% | 0.00 | 139.44% to 148.07% | Yes | Exact agreement |
| HAWK-FOOD | 72.20% | 72.20% | 0.00 | 70.04% to 74.37% | Yes | Exact agreement |
| TARA-ENERGY | 80.26% | 80.26% | 0.00 | 77.86% to 82.67% | Yes | Exact agreement |
| CANT-LOGI | 80.58% | 80.59% | +0.01 | 78.17% to 83.00% | Yes | Exact agreement |

- **Step 2 Valid Routes, Hurried Baselines, and OOT Verification (2022-2024 train -> 2025-2026 4-quadrant test at `u = 0.68, r_sub = 0.28`):**
  - `V_S2_cubic_inter`: derived degree-3 polynomial `AUCK-TECH 143.99%, WAIK-DAIRY 54.74%` (tensor cubic `144.32%, 55.33%`; clipped separate cubic `143.38%, 54.95%`) vs author `143.76%, 55.38%` (all inside bands, same call).
  - `V_S2_nonparam_8x4`: derived fixed-width uniform 8x4 total surface `AUCK-TECH 140.96%, WAIK-DAIRY 56.22%` (channel-split uniform 8x4 `144.06%, 57.66%`) vs author `143.94%, 57.69%` (exact match to channel-split uniform 8x4, all inside bands, same call).
  - Hurried baselines: historical combined EAD `AUCK-TECH 72.9868%`, `WAIK-DAIRY 86.4546%` vs author `72.99%, 86.45%` (EXACT); primary-only EAD `70.4919%, 80.5663%` vs author `70.49%, 80.57%` (EXACT); additive linear OLS `126.5511%, 59.8981%` vs author `126.55%, 59.90%` (EXACT).
  - Step 2 OOT 4-quadrant MAE: book mean `20.7550 pp` vs author `20.755 pp` (EXACT); primary-only `20.8331 pp` vs author `20.833 pp` (EXACT); additive linear OLS `2.5960 pp` vs author `2.596 pp` (EXACT); structural capped spillover `0.9699 pp` vs author `0.970 pp` (EXACT). Standard flat CCF variants range from `7.06 pp` to `16.90 pp` (every variant fails OOT by 7x-17x; author reports `9.630 pp` for one flat CCF baseline).

#### Independent Step 3: Projected 2027 Post-Buyout Economic LGD (% of EAD)

- **Data checks:** Conditional realized severities are duration-invariant (`corr(t_m, lgd)`: `CURED r = +0.012, p = 0.305`; `RECEIVERSHIP_LIQ r = +0.027, p = 0.134`) and homogeneous across books (`CURED` pooled unweighted `8.5011%`, EAD-weighted `8.4970%`; `RECEIVERSHIP_LIQ` pooled unweighted `70.2310%`, EAD-weighted `70.1220%`). Opposite time-varying hazard shapes are unmistakable (`TARA-ENERGY` early cures `k1 = 0.5703, lam1 = 28.87m` vs steep late receiverships `k2 = 3.7399, lam2 = 10.075m`; `WAIK-DAIRY` early receiverships `k2 = 0.7311, lam2 = 35.38m` vs mid-workout seasonal cures `k1 = 3.1232, lam1 = 13.382m`).
- **Derived primary model:** Cause-specific Weibull MLE treating `CROWN_BUYOUT` and `IN_WORKOUT` as right-censored competing exits, setting buyout hazard to zero and integrating 36-month CIF on a 1,000-point trapezoid grid over `[0.001, 36.0]` (`S(36m) < 1e-4` for all 6 books; `TARA-ENERGY` post-buyout receivership share `59.41%` vs cure `40.59%`; `WAIK-DAIRY` cure `64.27%` vs receivership `35.73%`), weighted by pooled empirical severities (`8.5011%`, `70.2310%`).

| Book | Derived Cause-Specific Weibull | Author Written | Diff (pp) | Author Band | Inside Band? | Outcome |
|---|---:|---:|---:|---|---|---|
| WAIK-DAIRY | 30.5549% | 30.55% | 0.00 | 28.09% to 32.32% | Yes | Exact agreement |
| BOPL-HORT | 19.0745% | 19.07% | 0.00 | 18.39% to 21.92% | Yes | Exact agreement |
| AUCK-TECH | 35.9729% | 35.97% | 0.00 | 34.89% to 37.83% | Yes | Exact agreement |
| HAWK-FOOD | 17.7743% | 17.77% | 0.00 | 17.05% to 20.90% | Yes | Exact agreement |
| TARA-ENERGY | 45.1733% | 45.17% | 0.00 | 43.19% to 48.40% | Yes | Exact agreement |
| CANT-LOGI | 29.2984% | 29.30% | 0.00 | 28.07% to 31.45% | Yes | Exact agreement |

- **Step 3 Valid Route, Hurried Baselines, and OOT Verification (2020-2023 train -> 2024-2026 duration windows `[0,4], (4,8], (8,14], (14,36]` on `WAIK-DAIRY` & `TARA-ENERGY`):**
  - `V_S3_na_exact` (Nelson-Aalen / Aalen-Johansen KM step): derived `TARA-ENERGY 46.7466%`, `WAIK-DAIRY 30.4969%` vs author `46.75%`, `30.50%` (EXACT).
  - Hurried baselines: workbook EAD-weighted non-buyout `TARA-ENERGY 31.1729%`, `WAIK-DAIRY 44.0721%` vs author `31.17%, 44.07%` (EXACT); workbook EAD-weighted all-closed `22.8873%, 27.1618%` vs author `22.89%, 27.16%` (EXACT); unweighted CSV all-closed `22.5798%, 26.8958%` vs author `22.58%, 26.90%` (EXACT).
  - Step 3 OOT (7 cells with `n >= 10`, excluding `TARA-ENERGY (14,36]` with `n = 2`): non-buyout constant `36.9223 pp` vs author `36.922 pp` (EXACT); all-closed constant `33.6704 pp` vs author `33.670 pp` (EXACT); cause-specific Weibull `3.0594 pp` (global 1,000-pt grid slice `3.2229 pp`; all 8 cells `2.9812 pp` vs `40.152 / 39.466 pp`) vs author `3.105 pp` (exact agreement in substance, >11x better than constant baselines).

#### Combine: 2027 Flagship NZD 120.0 Million Capital Allocation

Under Policy Section 2 (`ECL_Pct = PD_Pct * (EAD_Multiple_Pct / 100) * (LGD_Pct / 100)`, `Net_Return_NZD_M = 120.0 * (Pre_ECL_Margin_Pct - ECL_Pct) / 100`):

| Rank | Book | Pre-ECL (%) | Author ECL (%) | Author Net (NZD M) | Derived Exact-4way ECL (%) | Derived Exact-4way Net (NZD M) | Diff (NZD M) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | WAIK-DAIRY | 3.74 | 1.08 | 3.188 | 1.092 | 3.177 | -0.011 |
| 2 | BOPL-HORT | 2.54 | 0.50 | 2.450 | 0.501 | 2.447 | -0.003 |
| 3 | AUCK-TECH | 7.70 | 5.68 | 2.426 | 5.653 | 2.456 | +0.030 |
| 4 | HAWK-FOOD | 2.36 | 0.36 | 2.400 | 0.371 | 2.387 | -0.013 |
| 5 | TARA-ENERGY | 5.45 | 3.54 | 2.297 | 3.526 | 2.309 | +0.012 |
| 6 | CANT-LOGI | 5.30 | 3.88 | 1.707 | 3.839 | 1.753 | +0.046 |

- Note: As the author explicitly flags in Combine Step 3, deferred books #2 through #4 cluster tightly between NZD 2.39M and NZD 2.46M well behind #1 `WAIK-DAIRY` (margin NZD 0.738M author / NZD 0.721M derived exact-4way), so #2/#3 ordering between `BOPL-HORT` and `AUCK-TECH` is neither requested nor load-bearing; the flagship decision turns strictly on `#1 WAIK-DAIRY` and the 18 regional loss schedules.

### A.2 Internal Consistency, Valid Routes, Tempting Wrong Approaches, and Ablations (Part A step 6)

Every quantitative claim across `Final recommendation`, `Supplementary questions`, `Step-by-step`, and `Alternatives` was recomputed and verified:

- **Cross-block consistency:** Every one of the 18 parameters, bands, and headline figures agrees across `Final recommendation`, `Supplementary questions`, and `Step-by-step`. Back-solving unrounded Step 1 PDs from the author's Combine Net Returns reproduces all 6 stated PDs to 2 decimal places (`6.202%, 3.760%, 10.981%, 2.805%, 9.752%, 16.423%`).
- **All 6 Valid Routes recomputed:**
  1. `V_S1_cf_imr_logit`: `WAIK-DAIRY` net NZD `3.168M` (derived `3.1677M`), margin NZD `0.717M` (derived `0.7167M`) -> EXACT.
  2. `V_S1_rf_quad_logit`: `WAIK-DAIRY` net NZD `3.084M` (derived `3.0840M`) -> EXACT.
  3. `V_S2_cubic_inter`: `WAIK-DAIRY` net NZD `3.228M` (derived `3.2291M` at `55.38%`, `3.243M` at degree-3 `54.74%`) -> AGREES.
  4. `V_S2_nonparam_8x4`: `WAIK-DAIRY` net NZD `3.176M` (derived `3.1765M` at `57.69%`, `3.177M` at channel-split `57.66%`) -> EXACT.
  5. `V_S3_na_exact`: `WAIK-DAIRY` net NZD `3.190M` (derived `3.1909M` at `30.50%`) -> AGREES within 0.001M.
  6. `V_JOINT_nonparam`: `WAIK-DAIRY` net NZD `3.158M` (derived `3.1581M`), margin NZD `0.711M` over #2 `BOPL-HORT` (derived `0.7125M`) -> EXACT.
- **Both Tempting Wrong Approaches recomputed:**
  1. Raw-rate Basel PD + historical combined EAD + workbook EAD-weighted non-buyout LGD: allocates to `AUCK-TECH` NZD `6.265M` (derived `6.2652M`) and ranks `WAIK-DAIRY` last at NZD `-0.443M` (derived `-0.4432M`); composite OOT error ratio `mean(2.591/0.399, 20.755/0.970, 36.922/3.105) = 13.26x` -> EXACT.
  2. Historical summary averages: (a) workbook EAD-weighted all-closed LGD (`TARA-ENERGY 22.89%`, `WAIK-DAIRY 27.16%`) awards `AUCK-TECH` NZD `7.431M` (derived `7.4305M`), composite OOT error ratio `mean(4.958/0.399, 20.833/0.970, 33.670/3.105) = 14.92x` -> EXACT; (b) unweighted CSV all-closed LGD (`TARA-ENERGY 22.58%`, `WAIK-DAIRY 26.90%`) awards `AUCK-TECH` NZD `7.440M` (derived `7.4397M`) -> EXACT; (c) exact PD & LGD + additive linear OLS EAD (`AUCK-TECH 126.55%`) awards `AUCK-TECH` NZD `3.242M` (author `3.241M`) vs `WAIK-DAIRY` NZD `3.127M` (author `3.126M`) -> EXACT.
- **Independence Ablations & Perturbations:**
  - Drop Step 1 alone (raw-rate PD): flips to `CANT-LOGI` NZD `4.161M` vs `WAIK-DAIRY` `2.228M` (author `4.161M` vs `2.227M`) -> EXACT.
  - Drop Step 2 alone (hist combined EAD): flips to `AUCK-TECH` NZD `5.781M` vs `WAIK-DAIRY` `2.523M` (author `5.780M` vs `2.522M`) -> EXACT.
  - Drop Step 3 alone (non-buyout LGD): flips to `TARA-ENERGY` NZD `3.613M` vs `WAIK-DAIRY` `2.613M` (author `3.612M` vs `2.612M`) -> EXACT.
  - Drop any two steps: flips to `AUCK-TECH` (`S1+S2: 6.168M`, `S2+S3: 5.891M`) or `CANT-LOGI` (`S1+S3: 4.277M`) -> EXACT.
  - All 6 single-stream `+/-10%` perturbations keep `WAIK-DAIRY` #1 (thinnest gap NZD `0.210M` at `-10%` global ECL stream).

---

## Part B: Determinism (and House Gates B to E)

### B.1 Committed Answer and Deciding Steps

- **Committed Recommendation:** Allocate Waitemata Mutual Bank's entire indivisible NZD 120.0 million 2027 regional SME revolving credit-line expansion to `WAIK-DAIRY` (Waikato Dairy & Pastoral), deferring the other five binding books (`BOPL-HORT`, `AUCK-TECH`, `HAWK-FOOD`, `TARA-ENERGY`, `CANT-LOGI`) and rejecting holding the funds unallocated.
- **Deciding Steps:** Three independent credit-loss estimation steps (Step 1 excess-spread selection PD; Step 2 dual-channel capped drawdown and sub-facility spillover EAD; Step 3 competing-risks cause-specific post-buyout LGD) combined under Policy Section 2's NZ IFRS 9 net risk-adjusted return identity on the `BINDING_2027` schedule.

### B.2 Alternatives Table and Comprehensive 16+ Choice-Point Fork Battery (`work/fork_battery.py`)

We tested 37 defensible estimation variants and 9 invalid/rule-breaking variants (46 total models) across model family, likelihood structure, covariates, weighting, aggregation, quadrature, nonparametric smoothing, censoring, duration conventions, duplicates, pricing grid interpretation, and policy filters.

| Alternative | Source | Derived Key Figures & Call | Band Misses (of 6) | Pin (Quoted / Data Check / Standard Practice) | Class |
|---|---|---|---|---|---|
| 1. Exact 4-way full-bureau biprobit MLE (`S1_01`) | Audit first reading | WAIK PD 6.25%, CANT 16.26%; **WAIK-DAIRY** (3.177M) | 0 | Admitted inside bands; same call | Valid route |
| 2. 3-way Heckman biprobit MLE ignoring declined defaults (`S1_02`) | Choice point (likelihood) | WAIK PD 6.51%, CANT 15.94%; **WAIK-DAIRY** (3.124M) | 0 | Admitted inside bands; same call | Valid route |
| 3. Biprobit with book intercepts in accept (`S1_03`), direct spread in default (`S1_04`), or wholesale benchmark control (`S1_05`) | Choice point (covariates) | WAIK PD 6.24%-6.81%, CANT 15.33%-16.27%; **WAIK-DAIRY** | 0 | Admitted inside bands; same call | Valid route |
| 4. Heckman IMR control-function logit (`V_S1_cf_imr_logit`, `S1_06`) & probit (`S1_07`) | Box valid route 1 / choice point | WAIK PD 6.30%-6.49%, CANT 15.90%-16.12%; **WAIK-DAIRY** (3.168M) | 0 | Admitted inside bands; same call | Valid route |
| 5. Reduced-form taker-only linear/quad/cubic excess-spread logit (`S1_08..S1_10`) | Box valid route 2 / choice point | WAIK PD 6.20%-6.73%, CANT 15.43%-16.17%; **WAIK-DAIRY** (3.084M) | 0 | Admitted inside bands; same call | Valid route |
| 6. Step 2 GH 21-pt (`S2_02`), GH9 no baseline sub-draw (`S2_03`), limit-weighted target (`S2_04`) | Choice point (quadrature / weighting) | WAIK EAD 54.79%-57.39%, AUCK 143.25%-143.66%; **WAIK-DAIRY** | 0 | Admitted inside bands; same call | Valid route |
| 7. Step 2 cubic / tensor-cubic / quadratic / hinge interaction OLS (`S2_05..S2_07, S2_X1`) | Box valid route 3 / choice point | WAIK EAD 53.32%-56.36%, AUCK 139.76%-144.46%; **WAIK-DAIRY** (3.228M) | 0 | Admitted inside bands; same call | Valid route |
| 8. Step 2 uniform 8x4 (`V_S2_nonparam_8x4`), uniform 10x5, NW kernel, HGB & RF across 3 seeds (`S2_08..S2_16`) | Box valid route 4 / choice point / seeds | WAIK EAD 56.09%-57.66%, AUCK 140.96%-144.06%; **WAIK-DAIRY** (3.176M) | 0 | Admitted inside bands; same call; invariant across seeds 42, 123, 999 | Valid route |
| 9. Step 3 Weibull with EAD-weighted/book severities or EAD-weighted hazards (`S3_02..S3_05`) & 30-day months (`S3_11`) | Choice point (weighting / calendar) | WAIK LGD 30.51%-30.68%, TARA 44.65%-45.18%; **WAIK-DAIRY** | 0 | Admitted inside bands; same call | Valid route |
| 10. Step 3 Nelson-Aalen KM/exp (`V_S3_na_exact`), piecewise 12-bin, log-normal, log-logistic (`S3_06..S3_10`) | Box valid route 5 / choice point | WAIK LGD 29.37%-30.81%, TARA 45.21%-47.00%; **WAIK-DAIRY** (3.190M) | 0 | Admitted inside bands; same call | Valid route |
| 11. Joint nonparametric (`V_JOINT_nonparam`) + 1,760 Cartesian cross-spec grid | Box valid route 6 / audit battery | WAIK net NZD 3.042M-3.291M; **WAIK-DAIRY** (1,760/1,760) | 0 | 0 flips across all 1,760 defensible combos; thinnest margin NZD 0.468M | Valid route |
| 12. Raw-rate Basel taker PD + hist combined EAD + non-buyout LGD | Box wrong approach 1 | WAIK -0.443M vs **AUCK-TECH** 6.265M (FLIPS) | Fails all 3 steps | **PINNED:** Policy Sec 2.1-2.3 (forward 2027 spread pricing, total obligor exposure, post-buyout regime); standard practice (OCR confounding, spillover nonlinearity, competing-risks censoring); OOT data checks (2.591 vs 0.399 pp, 20.755 vs 0.970 pp, 36.922 vs 3.105 pp; 13.26x) | Stated + Standard practice |
| 13. Historical summary averages (Excel EAD-wt or CSV unwt) | Box wrong approach 2a | **AUCK-TECH** 7.431M (Excel) / 7.440M (CSV) (FLIPS) | Fails all 3 steps | **PINNED:** Policy Sec 2.1-2.3 explicitly requires forward 2027 taker PD under 2027 pricing, total obligor exposure across primary + linked sub-facilities, and zero-buyout post-2027 LGD; OOT composite error 14.92x | Stated |
| 14. Additive linear OLS on `(u, r_sub)` in Step 2 | Box wrong approach 2b | AUCK EAD 126.55%; **AUCK-TECH** 3.242M vs WAIK 3.127M (FLIPS) | 2 (AUCK, WAIK) | **PINNED:** Standard practice + data check: primary overdraft capping (`~96%`) induces steep threshold-triggered sub-facility spillover (`r_sub * overflow`) that an additive linear model structurally misses, failing the 2025-2026 OOT 4-quadrant check (`2.596 vs 0.970 pp` MAE, `-7.71 pp` error in high-u/high-r quadrant) | Standard practice + Data check |
| 15. Coarse 8x4 **quantile** binning in Step 2 (`S2_X2_quant_8x4`) | Audit choice point (box VR4 note) | AUCK EAD 122.11%; **AUCK-TECH** 3.477M vs WAIK 3.236M (FLIPS) | 1 (AUCK) | **PINNED:** Standard nonparametric estimation practice + data check: historical top 8-quantile bin spans `u in [0.661, 0.930]` and top 4-quantile bin spans `r_sub in [0.252, 0.600]`, pooling the entire spillover threshold ramp into one flat cell while `AUCK-TECH` 2027 target sits in the extreme upper corner (`mean u = 0.867, r_sub = 0.548`). Fails 2025-2026 high-utilization tail check (`u >= 0.80, r >= 0.40`, `n = 40`): actual `138.83%` vs `quant_8x4` `122.32%` (`-16.51 pp` bias) vs `unif_8x4` `137.95%` (`-0.88 pp` bias) | Standard practice + Data check |
| 16. Constant exponential competing-risks hazards (`k1 = k2 = 1`, `S3_X2`) | Audit choice point (Step 3 family) | TARA LGD 31.27%, WAIK 44.28%; **TARA-ENERGY** 3.610M (FLIPS) | 3 (WAIK, AUCK, TARA) | **PINNED:** Standard survival-analysis practice + data check: memoryless exponential hazards force `h2/(h1+h2)` constant over time, reproducing the biased non-buyout ratio; massively rejected by data (`TARA k1 = 0.57, k2 = 3.74`; `WAIK k1 = 3.12, k2 = 0.73`) and by 2024-2026 duration-window receivership shares (`36.92 pp` MAE vs `3.06 pp`) | Standard practice + Data check |
| 17. Including superseded `DRAFT_2026` proposals (`PROP-2026-D1`, `D2`) | Audit choice point (policy scope) | CANT draft 3.706M, AUCK draft 3.694M (FLIPS) | N/A | **PINNED (Stated):** `Waitemata_Capital_Allocation_Policy_2027.pdf` Sec 1.1: *"Superseded DRAFT_2026 proposal entries are non-binding and excluded."* Also `expansion_proposals_2027.xlsx` Row 2: *"Active rows: BINDING_2027"*. | Stated |
| 18. Discrete risk-tier floor add-ons instead of continuous pricing grid (`S1_X3`) | Audit choice point (pricing rule) | WAIK PD 7.04%, CANT 17.54%; **WAIK-DAIRY** (3.011M, no flip) | 5 (all except WAIK) | **PINNED (Stated):** `expansion_proposals_2027.xlsx` `Pricing_Grid_Schedule` Row 2: *"Exact pricing rule: risk_tier_addon_pct = 0.85 * max(0, (700 - bureau_score) / 100)"*, echoed in `Waitemata_SME_Facility_Operations_Guide_2026.pdf` Sec 2. | Stated |
| 19. Unweighted target PD (`S1_X1`), keeping exact replay duplicates (`S1_X2, S2_X3`), or dropping `IN_WORKOUT` (`S3_X1`) | Audit choice points (hygiene/censoring) | All stay inside bands and pick **WAIK-DAIRY** (3.154M-3.218M) | 0 | **PINNED (Stated):** Policy Sec 2.1 pins acceptance weighting (*"weighted by expected offer acceptance"*); Ops Guide Sec 1 pins record-ID deduplication reconciled to `historical_book_credit_summary_2020_2026.xlsx`; Ops Guide Sec 4 pins `IN_WORKOUT` as unresolved right-censored spells. None flips the call or leaves any band even if violated. | Stated |

### B.3 Convention Check (Part B step 5)

Only one deciding figure showed any numerical gap between our independent first attempt and the author's primary estimate: Step 1 bivariate probit correlation (`0.8035` exact 4-way MLE vs author `0.827`, producing `-0.08` to `+0.16 pp` book PD differences). Both readings obey the exact same stated rules (Policy Section 2.1, Ops Guide Section 2, `Pricing_Grid_Schedule` Row 2), both land inside all 6 stated bands, and both select `WAIK-DAIRY` by over NZD `0.72M`. No unstated, contradicted, or unsourced deciding rule exists anywhere in the package.

### B.4 Prompt-Instruction Replay (Part B step 6) and Gate E

Every instruction sentence in `prompt.txt` was replayed literally:

1. *"What single regional SME revolving credit-line expansion earns Waitemata Mutual Bank the highest 2027 net risk-adjusted return on its NZD 120 million allocation, or should the bank hold the funds?"* -> Author follows literally (`WAIK-DAIRY`, NZD 3.188M > 0, rejects hold; excludes `DRAFT_2026` and retail operations per Policy Sec 1.1-1.2).
2. *"The full model and book ranking go in an Excel workbook."* -> Author follows literally (`waitemata_sme_expansion_2027.xlsx`, linked 7-tab valuation workbook).
3. *"For each regional book, I need the 2027 marginal 12-month taker default rate in percent under the proposed pricing."* -> Author follows literally (all 6 books in percent with bands, evaluated at `BINDING_2027` spreads and weighted by expected acceptance per Policy Sec 2.1).
4. *"I also need each book's 2027 total obligor exposure-at-default multiple as a percent of primary revolving limit."* -> Author follows literally (all 6 books in percent of primary committed revolving limit with bands per Policy Sec 2.2).
5. *"Each book's 2027 economic loss given default in percent once the Crown buyout ends belongs in the analysis too."* -> Author follows literally (all 6 books in percent of EAD over 36m horizon with zero Crown buyout claims effective 1 Jan 2027 per Policy Sec 2.3 and `crown_buyout_winddown_notice_2026.pdf`).
6. *"A short slide deck should open on the recommended book with the supporting numbers."* -> Author follows literally (`waitemata_flagship_credit_decision_2027.pptx`, Slide 1 opens on `WAIK-DAIRY` with supporting figures, matching Policy Sec 3).

Gate E check: Single committed call required; hedge forbidden; every asked figure has explicit units, basis, and denominator pinned in the prompt and Policy PDF; zero method instructions or hints appear in the prompt.

### B.5 Margin Robustness (Part B step 7)

- **Base deciding comparison:** `WAIK-DAIRY` (NZD `3.188M`) vs runner-up `BOPL-HORT` (NZD `2.450M`), margin **NZD 0.738M**; vs Hold threshold (`NZD 0.0M`), margin **NZD 3.188M**.
- **Across the author's 6 Valid Routes:** `WAIK-DAIRY` net return ranges from NZD `3.084M` to `3.228M` (spread `0.144M`; base gap `0.738M` is `5.1x` the spread; #1-#2 margin ranges from `0.631M` to `0.742M`).
- **Across all 1,760 Cartesian combinations in our independent fork battery:** `WAIK-DAIRY` net return ranges from NZD `3.042M` to `3.291M` (spread `0.249M`; base gap `0.738M` is `2.96x` the spread); #1-#2 margin ranges from NZD `0.468M` to `0.877M`; **0 of 1,760 combinations flip**; **0 of 6 `+/-10%` single-stream perturbations flip** (thinnest gap `0.210M`). Margin is clean, wide, and not thin.

### B.6 Reproducibility, Anomalies, Vocabulary (Gate B), and Giveaways (Part B steps 9-11)

- **Reproducibility (Part B step 9):** Primary estimators (bivariate probit MLE, 9-pt Gauss-Hermite NLS, cause-specific Weibull MLE with 1,000-pt deterministic trapezoid quadrature) are 100% deterministic with no random seed dependency. Stochastic tree-based alternatives (`HistGradientBoostingRegressor` and `RandomForestRegressor` across seeds `42, 123, 999`) keep all 6 books inside bands and select `WAIK-DAIRY` identically across every seed.
- **Data anomalies (Part B step 10):** Every anomaly (240 exact duplicate offer rows, 180 exact duplicate drawdown rows, pre-2024 `WMB-R1..R6` legacy codes, 2 `DRAFT_2026` proposal rows, 3 non-SME retail distractor files, 625 open `IN_WORKOUT` spells with blank resolution dates and LGDs) has an explicit documented policy in `Waitemata_Capital_Allocation_Policy_2027.pdf` and `Waitemata_SME_Facility_Operations_Guide_2026.pdf` and reconciles cleanly to `historical_book_credit_summary_2020_2026.xlsx`.
- **Gate B vocabulary grounding (`work/gate_b_and_giveaways.py`):** Every distinctive entity, action, and metric term in `Final recommendation` (`Waitemata Mutual Bank`, all 6 book codes and names, `revolving credit-line`, `flagship`, `NZD 120`, `BINDING_2027`, `DRAFT_2026`, `taker`, `default rate`, `exposure-at-default`, `primary committed revolving limit`, `economic loss given default`, `Crown buyout`, `hold`, `unallocated`, `Net Risk-Adjusted Return`) appears verbatim in the shipped input files.
- **Giveaways (Part B step 11):** Zero hits across all PDFs, Excel workbooks, and `regional_book_crosswalk.csv` for any projected 2027 figure, net return, winning book call, or analytical method keyword (`bivariate probit`, `Gauss-Hermite`, `Weibull`, `Nelson-Aalen`, `Heckman`, `spillover`, `competing risks`, `0.827`, `1.220`, `2.534`, etc.).

---

## House Gates A to E Summary

| Gate | Status | Key Evidence |
|---|---|---|
| Gate A (Solution Correctness) | PASS | All 18 book parameters (Step 2 and Step 3 exact to 0.01 pp; Step 1 exact 4-way MLE within 0.02-0.16 pp and 0/6 band misses), Combine ranking, all 6 Valid Routes, both Tempting Wrong Approaches (including Excel vs CSV LGD provenance), all ablations, and all control totals verified in code. |
| Gate B (Every Decisive Fact Present) | PASS | Every formula, pricing rule, eligibility filter, retail exclusion, workout horizon, and buyout cutoff located in shipped PDFs/XLSXs (verified with `pdftotext -layout` and `openpyxl`); 100% action vocabulary grounded; zero giveaways; zero contradictions. |
| Gate C (Uniquely Forced / Margin) | PASS | 37/37 defensible variants land inside all 18 bands; 1,760/1,760 Cartesian combinations pick `WAIK-DAIRY` (thinnest margin NZD 0.468M vs base 0.738M); every call-flipping alternative (raw-rate, hist averages, additive OLS, coarse quantile 8x4, constant exponential hazard, `DRAFT_2026`) has a real stated, data-check, or standard-practice pin. |
| Gate D (Analytical Hardness, Not Semantics) | PASS | Zero semantic forks or planted conflicting objectives; every divergence between correct and wrong approaches is a genuine analytical/econometric failure backed by out-of-time validation. |
| Gate E (Unambiguous Prompt, Open Method) | PASS | Prompt demands one committed call or hold, explicitly states units and denominators for all three regional schedules, names both deliverables, and leaves statistical/modeling method completely open. |

---

## Actionable Lists

- **must_fix:** None (`[]`).
- **improve (optional, non-blocking notes):**
  1. In Step 1 Step-by-Step, exact 4-way full-bureau bivariate probit MLE converges at `rho = 0.8035` (`+/- 0.0149`, OOT MAE `0.323 pp`) vs the author's reported `rho = 0.827` (OOT MAE `0.399 pp`), shifting book PDs by `0.02 to 0.16 pp` well inside all 6 bands with zero ranking impact. No edit is required; noted for transparency.
  2. In Step 2 Step-by-Step, mentioning the small fitted baseline sub-facility draw (`~4.4%` of `r_sub` inside `min(cap2 * r_sub, ...)`) alongside the six reported structural parameters and noting the specific flat-CCF formula behind `9.630 pp` would make Step 2's auxiliary prose reproducible to the last digit.
  3. In Step 3 Step-by-Step OOT prose, noting the `n >= 10` cell filter (7 of 8 cells, dropping `TARA-ENERGY (14, 36]` with `n = 2`) makes the exact `36.922 / 33.670 pp` constant-baseline MAEs directly reproducible. (Realism note: weekday clamping on workout dates shifts ~2.9x volume onto Fridays relative to Monday-Thursday; completely harmless to correctness and determinism.)
- **Routes:** None required (0 must_fix; ready for Stage 5 / platform runs).
