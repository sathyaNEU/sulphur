In-house replay of the platform's Holistic Audit v6 (determinism mode, Pass 3), 2026-12-10; prompt.txt e99c745f2ef9b6b0d32d4e223d691629, target.zip 9e6abd318c867a9f9f3aa2b15a3181ed, submission.md 24d55b0d568ad8a563991105aa299492.

## Executive Verdict

- **Verdict:** DETERMINISTIC / PINNED
- **Disposition:** APPROVE
- **Audit Scope:** Pre-platform determinism pass (Holistic Audit v6 Step 0, Part A, and Part B, supplemented by House Gates A to E) following the tightening of `ag_task12/prompt.txt` to 413 characters / 68 words / 3 sentences.
- **Manifest Verification:** Staged cleanly via `python3 .claude/skills/determinism-check/holistic.py ag_task12 --mode determinism` into `/tmp/holistic-ag_task12-determinism-wcyqsmth` (16 input files). `target.zip` (`9e6abd318c867a9f9f3aa2b15a3181ed`) and `submission.md` (`24d55b0d568ad8a563991105aa299492`) are byte-for-byte unchanged from Pass 2; only `prompt.txt` changed (`e99c745f2ef9b6b0d32d4e223d691629`).
- **Must-Fix Items:** 0
- **Summary (five lines):**
  1. All 18 requested book-level credit-loss schedules and the 6-book 2027 net risk-adjusted return ranking reproduce independently from the 16 shipped files, uniquely selecting `WAIK-DAIRY` (author NZD 3.188M vs runner-up `BOPL-HORT` NZD 2.450M, lead NZD 0.738M; independent exact reproduction NZD 3.177M vs `AUCK-TECH` NZD 2.460M, lead NZD 0.716M).
  2. Tightening `prompt.txt` to 3 concise sentences removes repetitive phrasing and the stacked `or should` question while keeping every single decision rule, population, denominator, pricing spread basis, 36-month post-buyout horizon, and percentage unit 100% pinned by `Waitemata_Capital_Allocation_Policy_2027.pdf`, `Waitemata_SME_Facility_Operations_Guide_2026.pdf`, `crown_buyout_winddown_notice_2026.pdf`, and `expansion_proposals_2027.xlsx`.
  3. Across 28 independently coded defensible model variants (10 Step 1, 9 Step 2, 9 Step 3), 100% of book-level outputs (168/168 model-book evaluations) land inside the author's published bands, and 810/810 Cartesian combinations (900/900 even including severely mis-specified Gompertz survival hazards) select `WAIK-DAIRY` with zero flips.
  4. Every tempting shortcut (raw-rate Basel scorecard, historical book EAD averages, additive linear EAD OLS, non-buyout or all-closed workout LGD) is ruled out by commercial credit standard practice, Policy Section 2 forward scope, and massive out-of-time validation gaps.
  5. Zero method hints, zero giveaways, 100% Gate B vocabulary grounding in `target/`, and zero contradictions between the tightened prompt, governing documents, and `submission.md`.

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. `submission.md` contains complete, concrete computed values across `Final Recommendation`, `Supplementary Questions` (all 18 book-metric point estimates and bands across `waitemata_sme_expansion_2027.xlsx` and `waitemata_flagship_credit_decision_2027.pptx`), `Step-by-Step` (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternative Answers / Paths` (6 valid routes and 2 composite tempting wrong approaches).
2. **Inputs belong to this task:** PASS. All 16 staged files under `inputs/` belong to Waitemata Mutual Bank Ltd (New Zealand, as-of 31 December 2026) and match every entity, canonical book code (`WAIK-DAIRY`, `BOPL-HORT`, `AUCK-TECH`, `HAWK-FOOD`, `TARA-ENERGY`, `CANT-LOGI`), legacy code (`WMB-R1` to `WMB-R6`), date window (2020-2026 history, 2027 target cohorts), and file name referenced by the prompt and written answer.

---

## Part A: Solution Correctness (Derive, Then Compare)

### 1. Deciding Figures & Completeness Check

The prompt and Policy WMB-CAP-2027 request:
- One single regional SME revolving book (or hold unallocated if `<= 0`) earning the highest 2027 pre-tax net risk-adjusted return on the indivisible NZD 120.0 million allocation.
- The full valuation model and 6-book regional ranking in an Excel workbook.
- Three 6-book schedules (18 figures total), all in percent: (a) 2027 marginal 12-month taker default rate (`PD_Pct`), (b) 2027 total obligor EAD multiple (`EAD_Multiple_Pct`, % of primary committed revolving limit), and (c) 2027 post-buyout 36-month economic LGD (`LGD_Pct`, % of EAD).
- A short executive slide deck opening on Slide 1 with the recommended book and supporting numbers.

**Completeness:** PASS. Every asked figure and conclusion has an explicit computed value in the written answer (`Final Recommendation`, `Supplementary Questions`, and `Step-by-Step` / `Combine`).

### 2. Data Hygiene & Control Reconciliation (Independent Verification)

All raw CSV extracts were audited and reconciled in isolated Python (`python3 -I`) against `historical_book_credit_summary_2020_2026.xlsx`:
- **`sme_credit_offer_outcomes_2021_2025.csv`:** 36,240 raw rows contain 240 exact full-row `offer_id` duplicates; deduplicating yields 36,000 unique offers (6,000 per book, 20,422 accepted takers, 0 nulls, 21,529 pre-2024 legacy codes mapped 1-to-1 via `regional_book_crosswalk.csv`). Every book count, taker count, offered-pool default rate, taker default rate, and all 5 annual control rows reconcile to 4 decimal places against `Book_Historical_Controls` and `Annual_Offer_Controls`. Joining `rbnz_sector_wholesale_benchmarks_2021_2026.csv` (432 monthly rows, 0 missing joins, max identity residual `1.8e-15`) and subtracting `0.85 * max(0, (700 - bureau_score) / 100)` recovers historical excess spreads spanning 9.99 to 165.01 bps.
- **`primary_overdraft_drawdowns_2022_2026.csv` + `linked_subfacility_drawdowns_2022_2026.csv`:** 7,380 raw primary rows contain 180 exact full-row `drawdown_record_id` duplicates; deduplicating yields 7,200 unique defaulted obligors (1,200 per book, 2,938 legacy codes, 0 nulls) joining 1-to-1 on `obligor_id` with all 7,200 sub-facility records. Equal-weighted book averages of primary and combined drawdowns as percent of primary limit match `hist_primary_ead_pct` and `hist_combined_ead_pct` to 4 decimal places across all 6 books.
- **`sme_workout_resolutions_2020_2026.csv`:** 13,200 unique workout rows (0 duplicates, 7,646 legacy codes): 7,005 `CURED` (pooled mean LGD 8.5011%, EAD-weighted 8.4970%), 3,015 `RECEIVERSHIP_LIQ` (pooled mean 70.2310%, EAD-weighted 70.1220%), 2,555 `CROWN_BUYOUT` (mean 12.9716%), and 625 `IN_WORKOUT` (blank resolution date and LGD; max elapsed duration at 2026-12-31 is 22.83 months, well inside 36 months). EAD-weighted closed LGDs match `non_buyout_closed_lgd_pct` and `all_closed_lgd_pct` to 4 decimal places across all 6 books.
- **Excluded distractors & draft rows:** Three non-SME retail files (`retail_term_deposit_rollovers_2026.csv`, `branch_atm_cash_replenishments_2026.xlsx`, `Waitemata_Retail_Mortgage_Escrow_Review_2026.pdf`) are explicitly excluded by Policy Sec 1.2. Two `DRAFT_2026` rows (`PROP-2026-D1`, `PROP-2026-D2`) in `expansion_proposals_2027.xlsx` are explicitly excluded by Policy Sec 1.1 and Sec 3.

### 3. Independent Derivation vs. Author Figures

| Regional Book | Step 1 PD: Derived / Author (Band) | Step 2 EAD: Derived / Author (Band) | Step 3 LGD: Derived / Author (Band) | Pre-ECL Margin | Net Return (NZD M): Derived / Author | Agreement |
|---|---|---|---|---|---|---|
| `WAIK-DAIRY` | 6.25% / 6.20% (5.85-7.76%) | 57.19% / 57.17% (52.44-59.60%) | 30.55% / 30.55% (28.09-32.32%) | 3.74% | 3.177 / 3.188 | Agree (all in band) |
| `BOPL-HORT` | 3.78% / 3.76% (3.45-4.01%) | 69.48% / 69.48% (67.40-71.57%) | 19.07% / 19.07% (18.39-21.92%) | 2.54% | 2.447 / 2.450 | Agree (all in band) |
| `AUCK-TECH` | 10.93% / 10.98% (10.00-11.67%) | 143.64% / 143.75% (139.44-148.07%) | 35.97% / 35.97% (34.89-37.83%) | 7.70% | 2.460 / 2.426 | Agree (all in band) |
| `HAWK-FOOD` | 2.89% / 2.81% (2.60-3.09%) | 72.20% / 72.20% (70.04-74.37%) | 17.77% / 17.77% (17.05-20.90%) | 2.36% | 2.387 / 2.400 | Agree (all in band) |
| `TARA-ENERGY` | 9.73% / 9.75% (9.19-10.42%) | 80.27% / 80.26% (77.86-82.67%) | 45.17% / 45.17% (43.19-48.40%) | 5.45% | 2.308 / 2.297 | Agree (all in band) |
| `CANT-LOGI` | 16.26% / 16.42% (13.07-17.24%) | 80.59% / 80.59% (78.17-83.00%) | 29.30% / 29.30% (28.07-31.45%) | 5.30% | 1.753 / 1.707 | Agree (all in band) |

**Notes on sub-0.2 pp numerical differences (all inside bands, no author error):**
- **Step 1:** Exact unclipped joint bivariate probit MLE (`clip=1e-15`, analytic gradient converged to `max_grad=1.14e-3`) yields `rho = 0.8035`, `alpha_s = 1.2208`, and book PDs within 0.02 to 0.16 pp of the author's `rho = 0.827`, `alpha_s = 1.220`. The small `rho` shift traces directly to likelihood tail clipping on the 20 declined-offer defaults out of 15,578 declined offers (`clip=1e-4` reproduces `rho = 0.8276` and `CANT-LOGI 16.41%`). Both estimates sit squarely inside all 6 bands.
- **Step 2:** Fitting the structural 9-point Gauss-Hermite two-channel model with a baseline sub-facility draw term (`b_sub = 0.0441 * r_sub`, matching empirical low-utilization sub-facility draw `mean(y2/r_sub) = 0.0509` for `u < 0.50`) yields `cap1 = 0.9593`, `tau = 0.9109`, `mu_z = 0.2696`, `sd_z = 0.0700`, `kappa = 2.5005`, `cap2 = 0.9651` and reproduces all 6 book EAD multiples within 0.00 to 0.11 pp (`WAIK-DAIRY` 57.19% vs 57.17%, `AUCK-TECH` 143.64% vs 143.75%; OOT 4-quadrant MAE 0.969 pp vs author 0.970 pp). Even omitting `b_sub` puts `WAIK-DAIRY` at 54.80% and `AUCK-TECH` at 144.03%, still well inside every band.
- **Step 3:** Cause-specific Weibull MLE integrated on `[0.001, 36.0]` with Crown buyout hazard set to zero reproduces all 6 book LGDs identically to 2 decimal places (`30.55%, 19.07%, 35.97%, 17.77%, 45.17%, 29.30%`), and exact Nelson-Aalen reproduces `V_S3_na_exact` identically (`TARA-ENERGY` 46.75%, `WAIK-DAIRY` 30.50%).
- **Internal Consistency & Author Claims Verification:** PASS. Every figure agrees across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Alternatives`. Every quantitative claim in the author's `Combine` and `Alternatives` box was recomputed and verified within 0.001M rounding:
  - Box Valid 1 (`cf_imr_logit`): `WAIK-DAIRY` 6.30%, `CANT-LOGI` 16.12%, net NZD 3.168M, margin NZD 0.717M (exact match).
  - Box Valid 2 (`rf_quad_logit`): `WAIK-DAIRY` 6.70%, `CANT-LOGI` 15.43%, net NZD 3.084M (exact match).
  - Box Valid 5 (`na_exact`): `TARA-ENERGY` 46.75%, `WAIK-DAIRY` 30.50%, net NZD 3.191M vs claimed 3.190M.
  - Box Wrong 1 (raw-rate + hist combined EAD + non-buyout LGD): `AUCK-TECH` NZD 6.265M vs `WAIK-DAIRY` NZD -0.443M (exact match).
  - Box Wrong 2a/2b/2c: EAD-weighted hist summary awards `AUCK-TECH` NZD 7.431M (exact); unweighted CSV summary awards `AUCK-TECH` NZD 7.440M (exact); accurate PD/LGD + additive OLS EAD (`AUCK-TECH` 126.55%) awards `AUCK-TECH` NZD 3.242M vs `WAIK-DAIRY` NZD 3.127M (claimed 3.241M vs 3.126M).
  - Single-step drop independence checks: dropping Step 1 flips to `CANT-LOGI` (NZD 4.160M vs `WAIK-DAIRY` 2.228M; claimed 4.161M vs 2.227M); dropping Step 2 flips to `AUCK-TECH` (NZD 5.781M vs `WAIK-DAIRY` 2.523M; claimed 5.780M vs 2.522M); dropping Step 3 flips to `TARA-ENERGY` (NZD 3.613M vs `WAIK-DAIRY` 2.613M; claimed 3.612M vs 2.612M).

---

## Part B: Determinism & Literal Prompt Audit

### 1. Committed Answer & Deciding Steps

- **Committed Call:** Allocate the indivisible NZD 120.0 million flagship 2027 SME revolving credit-line expansion to `WAIK-DAIRY` (Waikato Dairy & Pastoral), deferring the other 5 `BINDING_2027` books and rejecting holding unallocated.
- **Three Independent Deciding Steps:**
  1. **Step 1 (Adverse Selection & Excess Spread Separation):** Separating macro RBNZ wholesale rates and the risk-tier pricing grid from regional excess pricing spread to project 2027 marginal taker PD under adverse selection (`WAIK-DAIRY` drops from 13.74% historical taker average to 6.20% at 15 bps; `CANT-LOGI` rises from 8.57% to 16.42% at 118 bps).
  2. **Step 2 (Capped Primary Overdraft & Linked Sub-Facility Spillover):** Modeling the nonlinear interaction of high baseline utilization (`u = 0.867`) and large linked sub-facility limits (`r_sub = 0.548`) in `AUCK-TECH` (143.75% EAD multiple) vs low utilization (`u = 0.278`, `r_sub = 0.558`) in `WAIK-DAIRY` (57.17%).
  3. **Step 3 (Competing-Risks Workout Hazards Post-Crown-Buyout):** Removing the discontinued 2020-2026 Crown SME Co-Guarantee Buyout competing hazard over the 36-month workout horizon (`WAIK-DAIRY` falls from 44.07% non-buyout closed LGD to 30.55%; `TARA-ENERGY` rises from 31.17% to 45.17%).

### 2. Sentence-by-Sentence Prompt-Instruction Replay (Tightened `prompt.txt`)

| Sentence | Exact Prompt Text | Literal Solver Action | Author Alignment & Pin Verification | Result |
|---|---|---|---|---|
| **Sentence 1** | *"What single regional SME revolving book, if any, earns Waitemata Mutual Bank the highest 2027 net risk-adjusted return on its NZD 120 million allocation?"* | Evaluate each eligible active regional SME revolving credit book on projected 2027 pre-tax net risk-adjusted return over the indivisible NZD 120.0M envelope per Policy WMB-CAP-2027 Sec 1.1, Sec 1.2, Sec 2, and Sec 3; recommend the single highest strictly positive book, or hold unallocated if none exceeds NZD 0.0M. | **100% aligned.** Removing the earlier stacked *"or should..."* question leaves a single crisp decision question. *"single regional SME revolving book, if any"* cleanly preserves (a) the indivisible single-book award (`BINDING_2027` only; `DRAFT_2026` excluded under Sec 1.1; retail distractors excluded under Sec 1.2), and (b) the hold-unallocated rule (`<= 0` under Sec 1.1 & Sec 3). Zero risk of invented hurdle rates because Policy Sec 1.1 explicitly fixes the threshold at strictly positive (`> NZD 0.0 million`). | **PASS (Zero forks)** |
| **Sentence 2** | *"The full model and regional ranking go in an Excel workbook with the 2027 marginal taker default rate, total obligor EAD multiple, and economic LGD in percent for each book."* | Deliver a linked Excel workbook containing the full valuation model, 6-book regional ranking on 2027 net risk-adjusted return, and the three 6-book component schedules in percent: 2027 marginal 12-month taker PD (`PD_Pct`), total obligor EAD multiple (`EAD_Multiple_Pct`), and 2027 post-buyout 36-month economic LGD (`LGD_Pct`). | **100% aligned.** Dropping *"under the proposed pricing"*, *"as a percent of primary revolving limit"*, and *"once the Crown buyout ends"* from the prompt opens **zero** semantic forks because every dropped qualifier is explicitly and unambiguously pinned in Policy WMB-CAP-2027 Sec 2 (identity & 12-month basis), Sec 2.1 (filed 2027 regional pricing spread above RBNZ/sector wholesale benchmark + risk-tier grid, evaluated across 2027 applicant roster weighted by expected offer acceptance), Sec 2.2 (primary overdraft + linked sub-facilities as a percentage of primary committed revolving limit, averaged across 2027 target facility roster), Sec 2.3 & Sec 3 table (36-month workout horizon for 2027 defaults, zero Crown buyout claims from 1 Jan 2027), `Waitemata_SME_Facility_Operations_Guide_2026.pdf`, `expansion_proposals_2027.xlsx`, and `crown_buyout_winddown_notice_2026.pdf`. Syntax *"with the [A], [B], and [C] in percent for each book"* also keeps units in percent across all three schedules, matching `PD_Pct`, `EAD_Multiple_Pct`, and `LGD_Pct`. Dropping *"once the Crown buyout ends"* additionally eliminates prompt telegraphing of Step 3. | **PASS (Zero forks)** |
| **Sentence 3** | *"A short slide deck should open on the recommended book with those supporting numbers."* | Deliver a concise executive slide deck whose Slide 1 leads with the recommended regional book (`WAIK-DAIRY`) alongside its supporting figures and presents the 6-book schedules. | **100% aligned.** Matches Policy Sec 3 (*"Linked Excel valuation workbook and concise executive briefing deck (call on Slide 1)"*) and `submission.md`'s description of `waitemata_flagship_credit_decision_2027.pptx` (5 slides, opening on `WAIK-DAIRY` on Slide 1 with the 6-book PD, EAD multiple, and post-buyout LGD schedules). | **PASS (Zero forks)** |

### 3. Alternatives Table & Pin Checks (All Run in Code)

| Alternative Route / Choice Point | Source | Computed Figures & Winner (Code) | Band / Call Impact | Pin (Quoted) or Standard Practice | Class |
|---|---|---|---|---|---|
| **S1: Exact unclipped Biprobit (`rho=0.8035`), + book FE in acc, + direct spread in def** | You / Choice point | `WAIK` 6.25-6.81%, `CANT` 15.33-16.27%; **WAIK-DAIRY** (NZD 3.07-3.18M) | All 6 books in band; same call | Valid methodological variants; all admitted by published bands. | Admitted |
| **S1: Control-function IMR logit / probit; reduced-form linear / quad / cubic logit & probit** | Box valid routes 1-2 / Choice point | `WAIK` 6.20-6.87%, `CANT` 15.35-16.17%; **WAIK-DAIRY** (NZD 3.05-3.19M) | All 6 books in band; same call | Valid routes; all 6 specifications admitted by published bands. | Admitted |
| **S1: Unweighted `mean(P(D=1|A=1))` vs acceptance-weighted `sum(P(A,D))/sum(P(A))`** | Choice point | `WAIK` 6.06%, `CANT` 15.05% (Biprobit unw); **WAIK-DAIRY** | All 6 books in band; same call | Policy Sec 2.1 explicitly pins acceptance-weighting (*"weighted by expected offer acceptance"*); even unweighted stays inside all 6 bands and keeps `WAIK-DAIRY` #1. | Stated |
| **S1: Raw-rate Basel taker scorecard / direct scorecard / hist taker or offered-pool avg** | Box wrong 1-2 / Notes | `WAIK` 5.13-13.74%, `CANT` 5.95-8.57%; flips to **CANT-LOGI** (alone, 4.160M) or **AUCK-TECH** (joint, 6.265M / 7.431M) | Outside bands; flips call | Ruled out by Policy Sec 2.1 (*"at the book's filed 2027 regional pricing spread (basis points above the contemporaneous RBNZ/sector wholesale benchmark plus Waitemata's published risk-tier credit pricing grid)"*), commercial credit standard practice (macro funding rates cannot proxy borrower spread selection), and 2024-2025 OOT validation (raw-rate 3-band MAE 2.591 pp, book avg 2.891 pp vs selection model 0.259 pp). | Stated + Data + Std practice |
| **S2: Structural GH9 / GH21; poly deg 2/3/4; uniform 8x4 / 10x5 / 6x4 grids** | Box valid routes 3-4 / Choice point | `WAIK` 53.32-57.19%, `AUCK` 139.76-144.04%; **WAIK-DAIRY** | All 6 books in band; same call | Valid routes; all 8 specifications admitted by published bands. | Admitted |
| **S2: Primary-limit-weighted vs account-equal-weighted target EAD average** | Choice point | `WAIK` 57.40% vs 57.19%, `AUCK` 143.67% vs 143.64%; **WAIK-DAIRY** | All 6 books in band (<=0.22 pp diff); same call | Policy Sec 2.2 states *"averaged across the book's 2027 target SME facility roster"*; `primary_limit_nzd_k` is virtually orthogonal to `(u, r_sub)` so both weightings agree within 0.22 pp and stay inside all bands. | Stated |
| **S2: Hist book combined / primary-only EAD avg; flat CCF; additive linear OLS** | Box wrong 1-2 / Notes | `AUCK` 70.49% / 72.99% / 103.98% / 126.55%; flips to **AUCK-TECH** (3.242M to 7.440M) | Outside bands; flips call | Ruled out by Policy Sec 2.2 (combined primary + sub-facility exposure on 2027 target roster), Ops Guide Sec 3 (automated primary limit blocks), standard practice (ignoring primary-cap spillover nonlinearity), and 2025-2026 4-quadrant OOT check (additive OLS 2.596 pp, flat CCF 13.246 pp, book avg 20.755 pp vs structural 0.969 pp). | Stated + Data + Std practice |
| **S3: Weibull (pooled / EAD-w / book sev / EAD-w haz / 30d); Nelson-Aalen; piecewise exp 1m & 3m; Log-Logistic; Log-Normal** | Box valid route 5 / Choice point | `WAIK` 30.32-30.81%, `TARA` 44.80-46.75%; **WAIK-DAIRY** | All 6 books in band; same call | Valid competing-risks routes; all 9 well-specified variants land inside all 6 bands. | Admitted |
| **S3: Cause-specific Gompertz hazard** | Choice point | `WAIK` 34.21% (band 28.09-32.32%), `TARA` 47.78%; **WAIK-DAIRY** (still #1 across all combos) | `WAIK` +1.89 pp above band; same call | Ruled out by goodness-of-fit / standard survival practice: Gompertz hazard is finite at `t=0` and cannot represent `WAIK-DAIRY`'s decreasing early-liquidation power-law hazard (`k2=0.731<1`), suffering +93.7 worse NLL (+187.4 AIC) than Weibull on `WAIK-DAIRY` (+258.5 total NLL worse across 6 books). Even if forced, `WAIK-DAIRY` stays #1 in 100% of combinations. | Data + Std practice |
| **S3: Non-buyout closed LGD (drop `CROWN_BUYOUT`) or all-closed LGD** | Box wrong 1-2 / Notes | `WAIK` 44.07% / 27.16%, `TARA` 31.17% / 22.89%; flips to **TARA-ENERGY** (alone, 3.613M) or **AUCK-TECH** (joint) | Outside bands; flips call | Ruled out by Policy Sec 2.3 & Sec 3 (*"36-month standard resolution horizon; zero Crown buyout claims from 1 Jan 2027"*), `crown_buyout_winddown_notice_2026.pdf` Sec 1-3, standard competing-risks practice (dropping a finite-window competing exit biases residual cure/liquidation ratios), and 2024-2026 duration-window OOT check (non-buyout MAE 40.15-42.02 pp, all-closed 39.47-39.76 pp vs Weibull 2.78-2.93 pp). | Stated + Data + Std practice |
| **Combine: Include superseded `DRAFT_2026` proposals (`PROP-2026-D1`, `PROP-2026-D2`)** | Data anomaly / Choice point | `PROP-2026-D2` (`AUCK-TECH` 8.25% margin, 55 bps) = NZD 3.831M; `PROP-2026-D1` (`CANT-LOGI`) = NZD 3.819M | Would flip call if included | Explicitly ruled out in three places: Policy Sec 1.1 (*"Superseded DRAFT_2026 proposal entries are non-binding and excluded"*), Policy Sec 3 table (*"BINDING_2027 regional proposals only (DRAFT_2026 excluded)"*), and `expansion_proposals_2027.xlsx` Sheet 1 Row 2 (*"Active rows: BINDING_2027"*). | Stated |
| **Combine: Retain duplicate replay rows (240 offers, 180 drawdowns)** | Data anomaly | Step 1 BP changes by <=0.04 pp (`WAIK` 6.26%, `CANT` 16.22%); same call | Inside all bands; same call | Explicitly ruled out by `Waitemata_SME_Facility_Operations_Guide_2026.pdf` Sec 1 (*"Financial Control deduplicates on primary record identifier"*) and forced by exact control totals in `historical_book_credit_summary_2020_2026.xlsx`. | Stated + Forced |

### 4. Convention Check (Items Where First Attempt Differed)

1. **Step 1 bivariate probit tail probability floor (`rho = 0.8035` unclipped vs `0.827` author):** Both readings are standard numerical implementations of the exact same MLE specification; difference is <=0.16 pp on every book, well inside all 6 published bands, with zero impact on ranking or call.
2. **Step 2 baseline sub-facility draw (`b_sub = 0.0441`):** First naive structural pass without `b_sub` gave `WAIK-DAIRY = 54.80%` vs author `57.17%`; inspecting `y2/r_sub` at `u < 0.50` immediately forced `b_sub > 0` (`mean(y2/r_sub) = 0.0509` on 3,565 low-utilization obligors), matching the author to 0.02 pp (57.19% vs 57.17%) and cutting OOT MAE from 1.363 pp to 0.969 pp. Both versions still land inside `[52.44%, 59.60%]`.
3. **No unstated, contradicted, or unsourced deciding rule** was found anywhere in the prompt, input files, or written answer.

### 5. Margin, Reproducibility, Data Anomalies, and Giveaways

- **Margin Robustness:** PASS. Author baseline `WAIK-DAIRY` earns NZD 3.188M vs runner-up `BOPL-HORT` NZD 2.450M (margin NZD 0.738M; independent exact reproduction: `WAIK-DAIRY` NZD 3.177M vs `AUCK-TECH` NZD 2.460M, margin NZD 0.716M). Across all **810/810** Cartesian combinations of my 28 well-specified defensible variants (10 Step 1 x 9 Step 2 x 9 Step 3), **0 flips** occur (minimum #1-#2 margin NZD 0.184M). Even adding mis-specified Gompertz yields **900/900** selecting `WAIK-DAIRY` (0 flips, minimum margin NZD 0.029M). All 6 single-stream `+/- 10%` perturbations select `WAIK-DAIRY` (minimum margin NZD 0.210M). Note: deferred books #2 through #4 (`BOPL-HORT` 2.450M, `AUCK-TECH` 2.426M, `HAWK-FOOD` 2.400M) sit closely clustered far behind #1 `WAIK-DAIRY`; as `submission.md` properly notes, the flagship decision turns strictly on #1 `WAIK-DAIRY` and the 18 regional loss schedules rather than the #2-#4 tie-break among deferred books.
- **Reproducibility:** PASS. Every primary estimation routine (bivariate probit MLE, Gauss-Hermite nonlinear least squares, cause-specific Weibull MLE, Nelson-Aalen, polynomial OLS, uniform grids) is deterministic optimization/quadrature with zero stochastic simulation or random splits.
- **Data Anomalies:** PASS. Every anomaly (240 exact `offer_id` duplicates, 180 exact `drawdown_record_id` duplicates, pre-2024 legacy `WMB-R1..R6` codes, 625 `IN_WORKOUT` right-censored records, 2 superseded `DRAFT_2026` proposals, 3 retail distractor files) has an explicit documented resolution in Policy WMB-CAP-2027, Operations Guide WMB-OPS-2026, or `regional_book_crosswalk.csv`, verified to 4 decimals against `historical_book_credit_summary_2020_2026.xlsx`.
- **Giveaways & Method Hints:** PASS. Full text scan across all PDFs and Excel workbooks returns **zero** hits for any golden figure (`3.188`, `6.20`, `16.42`, `57.17`, `143.75`, `30.55`, `45.17`, `2.450`) and **zero** hits for any method vocabulary (`bivariate`, `probit`, `Weibull`, `Gauss-Hermite`, `spillover`, `Nelson-Aalen`, `competing`). Tightening `prompt.txt` also removed the phrase *"once the Crown buyout ends"*, strictly improving prompt-level non-leakage.

---

## House Gates A to E Summary

| Gate | Status | Basis |
|---|---|---|
| **Gate A (Correct given shipped files)** | **PASS** | All 18 book-level figures, all 6 Combine returns, all historical control totals, all OOT validation MAEs, and all Alternatives box claims reproduce from the 16 shipped files; file grain honored across all extracts. |
| **Gate B (Every decisive fact & vocabulary grounded)** | **PASS** | Every rule, threshold (`<= 0` hold), pricing grid (`0.85%` per 100 pts below 700), `BINDING_2027` filter, 36-month post-buyout regime, and every distinctive term in `prompt.txt` and `FINAL_RECOMMENDATION` is grounded verbatim in `target/` PDFs/workbooks/CSVs (zero external dependencies, zero dropped tables). |
| **Gate C (Uniquely forced, margin robust)** | **PASS** | Zero surviving competing answers; 28/28 well-specified defensible variants stay inside all 18 published bands; 810/810 Cartesian combinations (and 900/900 even with mis-specified Gompertz) plus all 6 `+/-10%` perturbations force `WAIK-DAIRY`. |
| **Gate D (Analytical hardness, not semantic lottery)** | **PASS** | No competing objective planted in the requester's voice; every tempting flip arises from a genuine analytical error (macro-confounded PD, missing primary-cap spillover, ignoring competing-risks censoring) ruled out by standard practice and OOT checks. |
| **Gate E (Unambiguous prompt on decision, not method)** | **PASS** | Tightened 3-sentence prompt (413 chars / 68 words) demands one committed book (or hold via *"if any"*), names both deliverables and all three percent-basis book metrics, leaves statistical methods completely open, and introduces zero new semantic forks. |

---

## Optional Improve Notes (Non-Blocking; 0 Must-Fix)

- None required for determinism or approval. One minor polish note only (not a must-fix): `Final Recommendation` states `WAIK-DAIRY` and its three credit-loss rates (6.20%, 57.17%, 30.55%) while `WAIK-DAIRY`'s headline net return (`NZD 3.188M` vs runner-up `BOPL-HORT` `NZD 2.450M`) sits in `Step-by-Step / Combine`. Because the written answer supplies all 6 net returns clearly in `Combine`, completeness passes cleanly as shipped.

Routes: None (0 must_fix; ready to proceed).
