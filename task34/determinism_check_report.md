# Holistic Audit v6 Determinism Report (Pass 2): task34

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B, plus Gates A to E, construction-tells, and independent-steps verification), 2026-12-12.
Workspace: `/tmp/holistic-task34-determinism-0srvleqj` (16 input files).
Manifest MD5s: `prompt.txt` `45f7507e370565260092e220c2b42c61`, `target.zip` `4edf5b6d3461d23e58364cf7432ab5db`, `submission.md` `a948096f8079f537832f14377d3a1f3d`.

## Summary Verdict and Audit Fields

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `78` (21 book-level 2027 PDs, 7 NetSpreads, 7 screen flags/decisions/sleeves, Top-3 clearance, 3 closed-archive falsification checks F1/F2/F3 and 5 composite MAEs, 6 +/-10% perturbations, 10 independence/ablation/over-correction slates, all 16+ valid-route and shortcut figures in Step-by-Step and Alternatives box, plus 2,535 Cartesian combinations)
- **mismatches:** `0` material mismatches across all 21 book PDs, 7 NetSpreads, funding decisions, sleeves, runner-up, shortcuts, over-corrections, and diagnostics (minor benign tolerance notes documented under Part A.5)
- **decision_reproduces:** `yes` (FUND `UPP, LNK, MLM` at SEK 300.0M each; RUNNER_UP `UME`; DECLINE `ORB, KRL, JNK`; SEK 0.0M unallocated)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 of 19 adversarial forks/rivals and 0 of 2,535 Cartesian combinations flip the funded slate or runner-up without being refuted by explicit prompt/brief pins and massive closed-archive/OOS likelihood deficits)
- **giveaways:** `none` (zero golden PDs, NetSpreads, recommendations, method names, or seed tokens appear in any PDF, XLSX XML, or TXT correspondence; CSV regex substrings verified as coincidental random numeric decimals)
- **Fix:** `none`

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (all 21 book PDs with bands, 7 NetSpreads, screen statuses, decisions, sleeves, and three deliverable descriptions), Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes, 2 tempting wrong approaches) are complete with explicit computed figures.
2. **Inputs belong to this task:** PASS. All 16 shipped files belong to Svealand Kredit- och Handelsbank AB (SKH) across its seven Swedish regional commercial desks (`JNK, KRL, LNK, MLM, ORB, UME, UPP`) for the 2027 SEK 900.0M SME credit-expansion capital allocation (`SKH-2027-CAF`, books close `2026-12-31`, archive freeze `2027-01-12`). All 2026 active facility counts (`7,510` WC, `28,775` TL, `8,672` CRE) and all 42 historical realized default rates in `portfolio_review_2026.pdf` Tables 1 and 2 reconcile exactly to the deduplicated raw CSVs.

---

## Part A: Solution Correctness and Independent Reproducibility

All figures were derived from scratch in isolated Python scripts (`python3 -I`) directly from `/tmp/holistic-task34-determinism-0srvleqj/inputs/` before comparison.

### A.1 Core 21 Book-Level 2027 PDs and 7 Net Credit Spreads

Using `SKH-2027-CAF Section 2.2` (`NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b)`, evaluated at full numerical precision) and `book_parameters_2027.xlsx` (`DESK_MARGINS`, `SLEEVE_WEIGHTS_LGD`, `MACRO_BASELINE_2027`):

| Desk | Margin (bps) | Derived WC PD (%) | Author WC PD (%) | Derived TL PD (%) | Author TL PD (%) | Derived CRE PD (%) | Author CRE PD (%) | Derived NetSpread (bps) | Author NetSpread (bps) | Decision / Sleeve | Match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| UPP | 448.7 | 2.183 | 2.183 | 2.859 | 2.859 | 4.228 | 4.228 | 267.97 | 267.97 | FUND / SEK 300.0M | Exact |
| LNK | 491.1 | 4.488 | 4.488 | 1.952 | 1.952 | 5.002 | 5.002 | 263.98 | 263.98 | FUND / SEK 300.0M | Exact |
| MLM | 505.0 | 5.350 | 5.350 | 3.238 | 3.238 | 3.289 | 3.289 | 260.04 | 260.04 | FUND / SEK 300.0M | Exact |
| UME | 391.2 | 2.642 | 2.642 | 3.751 | 3.751 | 2.159 | 2.159 | 216.04 | 216.04 | RUNNER_UP / SEK 0.0M | Exact |
| ORB | 623.2 | 10.053 | 10.053 | 4.297 | 4.297 | 7.161 | 7.161 | 183.96 | 183.96 | DECLINE / SEK 0.0M | Exact |
| KRL | 603.9 | 6.467 | 6.467 | 4.628 | 4.628 | 10.569 | 10.569 | 182.03 | 182.03 | DECLINE / SEK 0.0M | Exact |
| JNK | 753.7 | 8.536 | 8.536 | 12.378 | 12.378 | 7.356 | 7.356 | 176.00 | 176.00 | DECLINE / SEK 0.0M | Exact |

- Full-precision Top-3 clearance over fourth-ranked runner-up `UME`: `260.0421 - 216.0420 = 44.0000 bps` (author: `44.00 bps`, exact).
- Every desk in the Top-3 slate clears the `200.0 bps` minimum screen (`SKH-2027-CAF Section 2.1`), absorbing `3 x SEK 300.0M = SEK 900.0M` (`SEK 0.0M` unallocated). Evaluating `NetSpread_b` on 3-dp rounded PDs shifts spreads by at most `0.0158 bps` and keeps identical ranking and rounded calls.

### A.2 Confirmation of Pass 1 `FIX_NOW` Repairs

Every Pass 1 prose and indexing repair item was independently re-derived and verified:

1. **Step 3 log-likelihood gain and LR statistic (`978.78` / `1,957.57`):**
   - Standalone SPV controls logit (`ltv_z, dscr_z, own_spv_maturing_12m`): `NLL = 7205.6204`.
   - Joint Gaussian lead-time kernel logistic MLE (pooled liquidity, peak `mu = 5.3648` rounding to `5.36` quarters, `sigma = 1.8115`): `NLL = 6226.8371` (`6226.84`) vs per-quarter shortfall weighting `NLL = 6248.50`.
   - Log-likelihood gain: `7205.6204 - 6226.8371 = 978.7833` (`978.78`); likelihood-ratio statistic `2 * 978.7833 = 1957.5666` (`1,957.57`). **Confirmed exact.**
2. **Step 3 F3 closed-archive cross-default gap (`10.44 pp` vs observed `10.60 pp`):**
   - Observed closed 2022 to 2025 bucket gap: next-year Q1-Q3 (`dq=5..7 >= 12%`, `dq=1..2 < 5%`, `n=10,000`) default rate `12.2700%` (`12.27%`) minus same-year Q1-Q2 (`dq=1..2 >= 12%`, `dq=5..7 < 5%`, `n=6,784`) default rate `1.6657%` (`1.67%`) = `10.6043 pp` (`10.60 pp`).
   - Fitted Gaussian kernel MLE predicted gap: `10.4446 pp` (rounds to `10.44 pp`; error `0.160 pp`). Active 2026Q4 concentration: MLM `61.0%` in Q1-Q2 walls vs KRL `82.1%` in 2028 Q1-Q3 walls. **Confirmed exact.**
3. **Step 2 unweighted 4-grade diagonal means and row-normalized geometric distance-decay formula:**
   - Unweighted diagonal 1-step retention `mean(diag(P1))`: 2022 to 2025 overall `83.444%` (`83.4%`); 2026 ORB `82.301%` (`82.3%`), KRL `80.815%` (`80.8%`), LNK `27.405%` (`27.4%`), JNK `30.008%` (`30.0%`).
   - Unweighted Chapman-Kolmogorov 2-step excess `mean(diag(P2) - diag(P1^2))`: UPP `12.654 pp`, MLM `12.728 pp`, LNK `0.976 pp`, JNK `3.428 pp`, LNK/JNK mean `2.2017 pp` (`2.20 pp`); model-predicted LNK/JNK mean `2.7989 pp` (`2.80 pp`).
   - Row-normalized geometric distance-decay formula `P(obs=j | true=i) = eps_b * decay_b^(|i-j|-1) / sum_(k!=i) decay_b^(|i-k|-1)`: 2022 to 2025 historical HMM gives `decay = 0.4992` (`0.499`, rounding to `0.50`) and latent default rates `(0.349%, 1.2935%, 5.954%, 24.806%)`; 2026 per-desk MLE gives `eps_hat` `0.600` LNK, `0.566` JNK, `0.437` UME, `0.042` ORB, `0.051` KRL, beating Gaussian-binned boundary emission by `271.35` LL points on LNK/JNK/UME (exact) and `3,807.65` across all 7 desks (author `3,807.50`, 0.004% optimizer tolerance on low-sigma desks). **Confirmed exact.**
4. **Step 3 bucket partitions (Alternatives box item 5):**
   - 4-bucket `(Q1-Q2, Q3-Q4, Q5-Q7, Q8)` logit: MLM `2.947%`, KRL `11.278%` (exact).
   - 8-quarter individual `dq = 1..8` logit: MLM `3.337%`, KRL `10.950%` (exact).
   - Q3-Q7 window `(Q1-Q2, Q3-Q7, Q8)` logit: MLM `3.244%`, KRL `9.409%` (exact).
   - Q4-Q7 window `(Q1-Q2, Q3, Q4-Q7, Q8)` logit: MLM `3.416%`, KRL `10.723%` (exact). **Confirmed exact.**
5. **Combine scoring-time vs refit over-correction wording (Combine item 2):**
   - Adding full clearing batch sizes (`full_last_batch` or `full_mean_batch`) onto WC `u_snap` at **scoring time** gives funded slate `UME` (`206.43 bps`, all others `< 71 bps`).
   - **Refitting** on full batch sizes flips the funded slate to `LNK, MLM, ORB` (`ORB 297.86, MLM 271.47, LNK 246.62`).
   - Uniform TL `eps = 0.66` matrix inversion gives funded slate `JNK` (`209.59 bps`).
   - Scaling CRE shortfall `2.2x` at scoring time yields zero desks clearing `200.0 bps` (highest MLM `190.30 bps`). **Confirmed exact.**
6. **Alphabetical ID and distractor re-indexing:**
   - Verified across all 9 operational CSVs, both distractors (`branch_staffing_and_premises_2026.csv`, `retail_mortgage_arrears_benchmark_2026.xlsx`), `book_parameters_2027.xlsx`, and both PDFs: all desk lists and sequential ID ranges (`FAC`, `LN`, `SPV`, `GRP`, `BR`) run strictly alphabetically (`JNK, KRL, LNK, MLM, ORB, UME, UPP`), thoroughly interleaving funded desks (`LNK, MLM, UPP`), runner-up (`UME`), and declined traps (`JNK, KRL, ORB`), while operational CSV row orders are shuffled. **Confirmed clean.**

### A.3 Verification of All Shortcuts, Diagnostics, Independence Ablations, and Composite MAEs

| Check / Claim | Derived Value | Author Claim | Status |
|---|---|---|---|
| WC conservation slope (`u_snap ~ a_tot`) | `-1.0009` | `-1.001` (theory `-1.000`) | Exact |
| WC F1 matched band `[0.20, 0.80]` obs (`a_tot >= 0.50` vs `<= 0.15`) | `7.97%` vs `2.32%` (`5.652 pp`) | `7.97%` vs `2.32%` (`5.65 pp`) | Exact |
| WC F1 adopted probit pred / err | `5.468 pp` / `0.184 pp` | `5.47 pp` / `0.184 pp` | Exact |
| WC active 2026Q4 means UPP / ORB (`u_snap, a_tot, u_rebuilt`) | UPP `0.665, 0.058, 0.723`; ORB `0.386, 0.699, 1.085` | Exact same | Exact |
| WC hurried: face-value `u_snap` logit | UPP `5.188%`, ORB `2.836%`, F1 `-2.531 pp` | UPP `5.188%`, ORB `2.836%`, `-2.53 pp` | Exact |
| WC hurried: region-FE multi-feature logit | UPP `3.445%`, ORB `5.458%`, F1 `2.812 pp` | UPP `3.445%`, ORB `5.458%`, `2.81 pp` | Exact |
| WC hurried: raw elapsed days probit | UPP `2.632%`, ORB `4.605%`, UME `8.099%`, F1 `0.139 pp`; call `MLM, ORB, UPP` | Exact same | Exact |
| WC hurried: supplier-only rebuild probit | UPP `3.745%`, ORB `4.696%`; call `LNK, MLM, ORB` | UPP `3.745%`, ORB `4.696%` | Exact |
| TL hurried: empirical Q4 grade PDs | LNK `4.692%`, JNK `8.806%`, CK `0.00 pp` | Exact same | Exact |
| TL hurried: 4-quarter lagged logit | LNK `3.513%`, JNK `7.853%`, CK `0.00 pp` | Exact same | Exact |
| TL hurried: 4-quarter rounded median grade | LNK `2.700%`, JNK `6.603%`, CK `0.00 pp`; call `JNK, MLM, UPP` | Exact same | Exact |
| CRE hurried (with region FE): standalone SPV | MLM `6.950%`, KRL `4.484%`, F3 `0.253 pp` | MLM `6.950%`, KRL `4.484%`, `0.25 pp` | Exact |
| CRE hurried (with region FE): same-year 2027 shortfall | MLM `6.010%`, KRL `5.045%`, F3 `2.285 pp` | MLM `6.010%`, KRL `5.045%`, `2.29 pp` | Exact |
| CRE hurried (with region FE): raw 24m parent debt/assets | MLM `6.064%`, KRL `5.971%`, F3 `1.309 pp`; call `KRL, LNK, UPP` | Exact same | Exact |
| Combine baseline single-book / multi-feature / raw 2-yr / recalibrated | All call `JNK, KRL, ORB` | All call `JNK, KRL, ORB` | Exact |
| Combine drop WC / drop TL / drop CRE | `JNK, MLM, ORB` (`ORB 348.15`); `JNK, MLM, UPP` (`LNK 206.44, JNK 251.00`); `KRL, LNK, UPP` (`KRL 284.26`) | Exact same slates & spreads | Exact |
| Combine drop WC+TL / WC+CRE / TL+CRE | `JNK, MLM, ORB`; `JNK, KRL, ORB`; `JNK, KRL, UPP` | Exact same slates | Exact |
| Composite closed-archive MAE (adopted / multi / partial / raw / baseline) | `0.314` / `4.45` / `5.67` / `6.15` / `6.91` pp | `0.314` / `4.45` / `5.67` / `6.15` / `6.91` pp | Exact |
| All 6 +/-10% channel PD stress perturbations | All 6 preserve `LNK, MLM, UPP` & `UME` (min clearance `37.84 bps`) | All 6 preserve `LNK, MLM, UPP` | Exact |

### A.4 Internal Consistency and Minor Non-Blocking Notes

- Every figure agrees identically across Final Recommendation, Supplementary Questions, Step-by-Step Solution, and Alternatives Box.
- **Minor transparency notes (non-blocking):**
  1. In Step 2, Gaussian-binned total LL gain across all 7 desks converges to `3,807.65` at `gtol=1e-10` vs author's `3,807.50` (`0.004%` difference on narrow-sigma desks KRL/ORB; the LNK/JNK/UME subtotal matches `271.35` to `0.00`).
  2. In Alternatives Box item 4, the parenthetical `direct Q2-start 3-quarter HMM with free decay` reproduces `LNK 1.866%, JNK 12.289%` to 3 decimal places, while `Q1-marginalized 3-quarter path likelihood` (`LNK 1.877%, JNK 12.220%`) shifts by ~0.01 to 0.07 pp depending on simplex boundary constraints (`LNK 1.817% to 1.876%`, `JNK 12.289% to 12.293%`), with all variants strictly inside Step 2 bands (`LNK [1.739%, 2.266%]`, `JNK [11.679%, 12.761%]`).
  3. In Step 3.2, the three hurried CRE scorecards (`MLM 6.950%/6.010%/6.064%`, `KRL 4.484%/5.045%/5.971%`) include region fixed effects; without region FE they give `MLM 6.722%/5.893%/5.975%` and `KRL 4.987%/5.585%/6.488%` and still fail F3 (`0.23/2.28/1.27 pp`) and flip the call.
  4. In Step 3.3, the Gaussian kernel weights `w_q = exp(-0.5 * ((q - mu)/sigma)^2)` are unnormalized (peak = 1) so pooled maturities compare on the same SEK scale as `refinancing_liquidity_sekm`; normalizing `w_q` to sum to 1 degrades NLL by `393.57` points (`6620.41` vs `6226.84`) and fails F3 (`5.77 pp` vs `10.60 pp`).

---

## Part B: Determinism Audit

### B.1 Committed Answer and Deciding Steps

- **Committed call:** Fund `UPP` (`267.97 bps`), `LNK` (`263.98 bps`), and `MLM` (`260.04 bps`) with SEK 300.0M each (`SEK 900.0M` total, `SEK 0.0M` unallocated); closest runner-up `UME` (`216.04 bps`); decline `ORB` (`183.96 bps`), `KRL` (`182.03 bps`), and `JNK` (`176.00 bps`).
- **Deciding steps:** Three fully independent latent credit-risk reconstructions: (1) WC off-ledger supplier/VAT accrual reconstruction (`UPP` vs `ORB`), (2) TL 4-state latent Markov emission deconvolution (`LNK` vs `JNK`), and (3) CRE corporate-group forward-quarter maturity wall lead-time modeling (`MLM` vs `KRL`).

### B.2 Verification of Alternatives Box (All 6 Valid Routes & 2 Wrong Approaches)

- **Valid Route 1 (Step 1 links, free 2/3-term, quadratic, hinge spline):** Logit `UPP 2.291%, ORB 10.130%`; free 3-term probit `UPP 2.186%, ORB 10.034%`; quadratic `UPP 2.206%, ORB 10.179%`; hinge spline (knots `0.80, 1.05`) `UPP 2.205%, ORB 10.224%`. All 100% reproduced, all inside Step 1 bands, all hold `LNK, MLM, UPP` and `UME`.
- **Valid Route 2 (Step 1 rate estimators, region FE, 2023-2025 window):** Annual exact-year-days rate `UPP 2.232%, ORB 9.854%`; last-gap `UPP 2.196%, ORB 10.076%`; median-gap `UPP 2.189%, ORB 10.030%`; region FE `UPP 2.248%, ORB 10.549%`; 2023-2025 window `UPP 2.262%, ORB 10.004%`. All 100% reproduced, all inside Step 1 bands, all hold the call.
- **Valid Route 3 (Step 2 free 3-param row-equal diagonal symmetric, fixed decay 0.40/0.60, regional marginal deconvolution):** Free 3-param row-normalized symmetric `LNK 1.985%, JNK 12.392%`; regional marginal `pi_Q4 @ d` `LNK 1.959%, JNK 12.344%`; fixed decay `0.40` (`LNK 2.178%, JNK 12.376%`) and `0.60` (`LNK 1.827%, JNK 11.891%`). All 100% reproduced, all inside Step 2 bands, all hold the call.
- **Valid Route 4 (Step 2 3-quarter Q2-Q4 likelihood, 2023-2025 / 2024-2025 windows):** Direct Q2-start 3Q HMM `LNK 1.866%, JNK 12.289%`; 2023-2025 history `LNK 1.938%, JNK 12.270%`; 2024-2025 history `LNK 1.941%, JNK 12.157%`. All inside Step 2 bands and hold the call.
- **Valid Route 5 (Step 3 non-parametric horizon-bucket GLMs):** 4-bucket `MLM 2.947%, KRL 11.278%`; 8-quarter individual `MLM 3.337%, KRL 10.950%`; Q3-Q7 window `MLM 3.244%, KRL 9.409%`; Q4-Q7 window `MLM 3.416%, KRL 10.723%`. All 100% reproduced, all inside Step 3 bands, all hold the call.
- **Valid Route 6 (Step 3 kernel probit, region FE, 2023-2025 window, 2,535 Cartesian grid):** Kernel probit `MLM 3.297%, KRL 10.598%`; region FE `MLM 3.387%, KRL 10.032%`; 2023-2025 `MLM 3.402%, KRL 10.594%`. All inside Step 3 bands; all 2,535 Cartesian combinations hold the call with `>= 37.43 bps` clearance.
- **Wrong Approach 1 (Baseline & multi-feature single-book scorecards):** Both call `JNK, KRL, ORB`. **Pin verified:** `SKH-2027-CAF Section 4.1` ("selected and verified on out-of-sample predictive accuracy and cross-archive empirical consistency across closed 2022 to 2026 historical periods") plus closed-archive checks (composite MAE `6.91 pp` baseline and `4.45 pp` multi-feature vs `0.314 pp` adopted) and out-of-sample 2025 holdout validation (WC log-loss `0.17702` baseline vs `0.16774` adopted, AUC `0.7398` vs `0.7897`; TL log-loss `0.13731` EmpQ4 vs `0.13565` HMM; CRE log-loss `0.20616` standalone / `0.20578` same-year vs `0.17841` adopted, AUC `0.6735/0.6787` vs `0.8102`).
- **Wrong Approach 2 (Raw historical averages, recalibration, partial one-fact fixes):** All invert the call (`JNK, KRL, ORB`; `MLM, ORB, UPP`; `LNK, MLM, ORB`; `JNK, MLM, UPP`; `KRL, LNK, UPP`). **Pin verified:** `SKH-2027-CAF Section 4.2` ("Backward-looking portfolio review memoranda circulated by Regional Corporate Banking summarize historical realized averages as operational context only and are not approved 2027 forecasts") and `Section 4.1` plus closed-archive checks (composite MAE `5.67 pp` partial fixes, `6.15 pp` raw averages vs `0.314 pp` adopted) and OOS validation (WC elapsed-only AUC `0.7601`, supplier-only AUC `0.7581` vs `0.7897`; CRE raw-24m AUC `0.7433` vs `0.8102`).

### B.3 Adversarial Fork and Strongest-Rivals Table (19 Rows Run in Code)

| # | Fork / Rival Tested in Code | Source | Key Derived Figures & Call | Leaves Band? | Flips Call? | Pin / Resolution |
|---|---|---|---|---|---|---|
| F01 | Exact all-column dedup (retaining `extract_pull_date` batch re-runs across WC, TL, CRE) | Data anomaly / Choice point | WC UPP `2.156%`, ORB `10.131%`; TL LNK `1.951%`, JNK `12.382%`; CRE MLM `3.295%`, KRL `10.575%`; Call `LNK, MLM, UPP` (`UME`, `44.31 bps`) | No (0/21 OOB) | No | Stated pin: `SKH-2027-CAF Sec 1.2` ("reconcile on unique facility, loan, SPV, parent holding-group, and transaction identifiers") + `archive_cutover_notes_2026q4.txt` |
| F02 | WC clamp `u_snap` to `[0, 1]` before accrual rebuild | Choice point | UPP `2.139%`, ORB `11.107%`, JNK `8.882%`; Call `LNK, MLM, UPP` (`UME`, `41.44 bps`) | Yes (JNK, ORB) | No | Stated pin: `SKH-2027-CAF Sec 3.1` ("evaluated directly as `net_drawn_sek / committed_limit_sek` without clamping") |
| F03 | WC exposure-weighted (`committed_limit_sek`) PD | Population / Weighting | UPP `2.141%`, ORB `10.098%`; Call `LNK, MLM, UPP` (`UME`, `45.34 bps`) | No (0/7 OOB) | No | Stated pin: `SKH-2027-CAF Sec 3.1` ("weighted equally by facility count") |
| F04a | WC macro linked on `snapshot_year` instead of `performance_year`, scored at `M=0.00` | Choice point | UPP `2.328%`, ORB `10.477%`; Call `LNK, MLM, UPP` (`UME`, `41.45 bps`) | Yes (5 desks) | No | Stated pin: `SKH-2027-CAF Sec 3.1` ("linked by `performance_year = calendar_year`") |
| F04b | WC macro linked on `snapshot_year`, scored at `2026 = -0.18` | Choice point | UPP `2.135%`, ORB `9.835%`; Call `LNK, MLM, UPP` (`UME`, `45.36 bps`) | No (0/7 OOB) | No | Stated pin: `SKH-2027-CAF Sec 3.1` ("evaluated at the neutral 2027 macro credit-stress baseline `M_2027 = 0.00`") |
| F05a | WC netting `OPERATING_RECEIPT` accrued inflows from `u_rebuilt` | Strong rival | UPP `4.961%`, ORB `4.720%`; Call `JNK, MLM, ORB` (`LNK`, `2.96 bps`) | Yes (all) | Yes | Forced pin (`SKH-2027-CAF Sec 4.1`): destroys conservation slope (`+0.031` vs `-1.000`) and collapses OOS AUC from `0.7897` to `0.6747` (log-loss `0.18594` vs `0.16774`, worse than baseline `u_snap`) |
| F05b | WC adding `a_rec_ann` as a free covariate alongside `u_rebuilt` | Strong rival | Coef `-0.0039` (null); UPP `2.184%`, ORB `10.016%`; Call `LNK, MLM, UPP` (`UME`, `44.32 bps`) | No (0/7 OOB) | No | Benign valid rival: agrees to 0.001-0.037 pp across all desks |
| F06a | WC non-linear 1-hidden-layer MLP (`tanh`, `h=12`) on `u_rebuilt` + controls | Strongest ML rival | UPP `2.090%`, ORB `9.978%`; Call `LNK, MLM, UPP` (`UME`, `46.34 bps`) | Slight (4 desks by 0.03-0.16 pp) | No | Non-parametric ML rival preserves exact call & runner-up with `46.34 bps` clearance |
| F06b | WC non-linear MLP (`h=16`) on raw `(u_snap, s_sup, s_tax, r_sup, r_tax)` without formula | Strongest ML rival | UPP `1.930%`, ORB `9.372%`, UME `3.868%`; Call `LNK, MLM, UPP` (`ORB`, `68.83 bps`) | Yes (6 desks) | No (funded) | Raw MLP without accrual identity still calls `LNK, MLM, UPP`, misprices low-turnover UME without conservation constraint |
| F07 | TL multi-start optimizer seed stability (`seeds = 7, 101, 2027`) | Reproducibility | LNK `1.9521% to 1.9522%`, JNK `12.3776%`; max diff `0.000012 pp`; Call `LNK, MLM, UPP` (`UME`, `43.98 bps`) | No | No | Deterministic global MLE across all seeds |
| F08 | TL principal-weighted (`principal_sekm`) active PD | Population / Weighting | LNK `1.946%`, JNK `12.364%`; Call `LNK, MLM, UPP` (`UME`, `45.46 bps`) | No (0/7 OOB) | No | Stated pin: `SKH-2027-CAF Sec 3.2` ("weighted equally by active loan count") |
| F09 | TL unconstrained 4x4 row-stochastic emission matrix (12 free params/desk = 70 extra df) | Strongest rival | LNK `1.319%`, JNK `11.748%`; `2*dLL = 94.54` on `70 df` (AIC `+45.5` worse, BIC `>500` worse); Call `LNK, MLM, UPP` (`UME`, `45.00 bps`) | Yes (LNK only) | No | Over-parameterized by AIC/BIC and still preserves exact call & runner-up with `45.00 bps` clearance |
| F10a | TL Gaussian-binned ordinal emission (`sigma_b` per desk) | Box / Step 2 rival | LNK `2.430%`, JNK `7.152%` (`JNK NS 285.73`); Call `JNK, MLM, UPP` | Yes | Yes | Forced pin (`SKH-2027-CAF Sec 4.1`): rejected by `-3,807.65` LL points (`LR = 7,615.3`) across 7 desks and `-271.35` LL points on LNK/JNK/UME |
| F10b | TL unequal-diagonal row-equal off-diagonal symmetric emission (`q1, q2, q3`) | Choice point | LNK `2.154%`, JNK `9.353%` (`JNK NS 239.51`); Call `LNK, MLM, UPP` (runner-up `JNK`) | Yes (JNK) | No (funded) | Forced pin (`SKH-2027-CAF Sec 4.1`): `-121.53` LL points (`LR = 243.1`) worse than geometric distance-decay despite 7 MORE parameters |
| F11 | TL adding `sector_code` + `log(principal_sekm)` covariates | Choice point | `2*dLL = 4.108` on `8 df` (`p = 0.85`, pure noise) | No | No | Empirically null covariate test |
| F12 | CRE per-quarter shortfall kernel weighting (`sum_q w_q * max(0, m_q - L)/A`) | Step 3 rival | MLM `3.537%`, KRL `10.858%`; `NLL = 6248.50` (`-21.66` LL vs pooled `6226.84`, `LR = 43.3`); Call `LNK, MLM, UPP` (`UME`, `44.49 bps`) | Marginal (MLM `+0.001`, UME `+0.074`) | No | Pooled liquidity beats per-quarter by `LR = 43.3` and both yield identical call & runner-up |
| F13 | CRE parent-group inverse-cluster-size weighted kernel MLE | Strongest rival | `mu = 5.36`, MLM `3.274%`, KRL `10.523%`; Call `LNK, MLM, UPP` (`UME`, `43.95 bps`) | No (0/7 OOB) | No | Zero OOB across all 7 desks; identical call & runner-up |
| F14 | CRE kernel + `property_type` FE (without macro / with `macro_snap`) | Choice point | Without macro: MLM `3.274%`, KRL `10.569%` (0/7 OOB); with `macro_snap`: MLM `2.922%`, KRL `9.527%`; Call `LNK, MLM, UPP` (`UME`, `46.00 bps`) | No without macro | No | `property_type` is benign (0/7 OOB); macro is not assigned to CRE in `SKH-2027-CAF Sec 3.3` |
| F15 | CRE maturity schedule restricted to `NORDIC_CORPORATE_BOND` + `SYNDICATED_BANK_FACILITY` | Choice point | MLM `3.679%`, KRL `10.956%`, `NLL = 6243.26` (`-16.42` LL worse); Call `LNK, MLM, UPP` (`UME`, `42.11 bps`) | Slight (LNK, MLM, UME) | No | Stated pin (`SKH-2027-CAF Sec 3.3`: "quarterly bank syndicate and Nordic corporate bond debt obligations" in full schedule) + `-16.42` LL deficit; still preserves exact call |
| F16 | CRE asset-weighted (`consolidated_assets_sekm`) active PD | Population / Weighting | MLM `3.395%`, KRL `10.560%`; Call `LNK, MLM, UPP` (`UME`, `41.85 bps`) | No (0/7 OOB) | No | Stated pin: `SKH-2027-CAF Sec 3.3` ("weighted equally by SPV count") |
| F17 | CRE non-linear MLP (`h=14`) on all 8 raw quarterly maturity ratios + liquidity | Strongest ML rival | MLM `3.111%`, KRL `11.122%`; Call `LNK, MLM, UPP` (`UME`, `45.96 bps`) | No (0/7 OOB) | No | Zero OOB across all 7 desks; identical call & runner-up |
| F18 | **Simultaneous Strongest Rivals** (WC-MLP + TL-Unconstrained 4x4 E + CRE-MLP) | Simultaneous stress | `LNK 283.40, MLM 268.65, UPP 268.13, UME 219.32, JNK 189.87, ORB 189.14, KRL 180.46`; Call `LNK, MLM, UPP` (`UME`, `48.80 bps`) | N/A | No | Even abandoning all three parametric families simultaneously keeps identical funded slate & runner-up with `48.80 bps` clearance |
| F19 | **Simultaneous Exposure-Weighted** (Limit WC + Principal TL + Asset CRE) | Simultaneous stress | Call `LNK, MLM, UPP` (`UME`, `44.68 bps`) | No (0/21 OOB) | No | Even exposure-weighting all three books simultaneously keeps 0/21 OOB and identical call |

### B.4 Convention Check, Prompt-Instruction Replay, and Literal Population Check

- **Convention check:** Every operational convention (equal facility/loan/SPV weighting, unclipped `u_snap`, `performance_year = calendar_year` macro link at `M_2027 = 0.00`, `PERFORMING` filter, unique ID reconciliation, NetSpread weights/LGDs/margins, SEK 900.0M / 3 x SEK 300.0M equal-sleeve placement, 200.0 bps screen, closest runner-up definition, out-of-sample and cross-archive verification clause, exclusion of backward-looking review averages and distractor books) is **stated** explicitly in `SKH_2027_SME_Credit_Allocation_Brief.pdf` and `book_parameters_2027.xlsx`, and every statistical model choice is **forced** by massive closed-archive and OOS likelihood separations. Zero unstated, contradicted, or unsourced rules exist.
- **Prompt-instruction replay:**
  1. *"Where should Svealand Kredit- och Handelsbank place its SEK 900 million 2027 SME expansion budget across its regional desks for the annual capital allocation, or should part of it stay unallocated?"* -> Author literally applies `SKH-2027-CAF Section 2.1`, placing SEK 300.0M each in `UPP, LNK, MLM` (`SEK 900.0M` total, `SEK 0.0M` unallocated). Exact literal match.
  2. *"Credit reporting needs a CSV with each desk's 2027 book-level forecasts and funding call, while risk validation takes an Excel workbook to check the underlying calculations."* -> Author provides all 21 book-level 2027 PDs, 7 NetSpreads, screen flags, calls, and sleeves (`regional_pd_and_spread_2027.csv`) and full linked workbook structure (`svealand_sme_allocation_2027.xlsx`). Exact literal match.
  3. *"A short PowerPoint deck for the board should lay out the risk case for the recommended desks and name the closest runner-up."* -> Author lays out all three book risk cases and explicitly names `UME` (`216.04 bps`) as closest runner-up (`svealand_credit_committee_2027.pptx`). Exact literal match.
- **Literal population check:** Pricing the exact populations named in `SKH-2027-CAF Sections 3.1-3.3` (`7,510` performing WC facilities, `28,775` active 2026 TL loans, `8,672` performing CRE SPVs, equal-weighted by count) reproduces all 21 PDs and 7 NetSpreads verbatim.

### B.5 Margin Robustness and Full 2,535 Cartesian Variant Sweep

We evaluated a full `15 x 13 x 13 = 2,535` Cartesian specification grid across defensible WC, TL, and CRE variants (links, free multi-term slopes, splines, clearing-rate estimators, region/sector FEs, estimation windows, emission parameterizations, fixed decays `0.40..0.60`, marginal vs posterior deconvolution, 3-quarter path likelihood, kernel probit, and 4/8-bucket non-parametric CRE GLMs):

- **Total Cartesian combinations evaluated:** `2,535`
- **Funded slate flips:** `0 / 2,535` (100% fund `LNK, MLM, UPP`)
- **Runner-up flips:** `0 / 2,535` (100% name `UME`)
- **Minimum Top-3 clearance over UME:** `37.4253 bps` (`37.43 bps` at `WC01_adopted_probit + TL09_decay_060 + CRE11_q47_logit`), matching the author's stated `37.43 bps` to 2 decimal places.
- **Uncoupled worst-case NetSpread ranges across all 2,535 combinations:**
  - Funded desks: `UPP [256.44, 271.39]`, `LNK [254.19, 275.44]`, `MLM [256.50, 274.50]` (global floor `254.19 bps`).
  - Runner-up: `UME [208.99, 223.18]` (global ceiling `223.18 bps`, still `31.01 bps` below global funded floor!).
  - Declined traps: `ORB [170.41, 206.96]`, `KRL [169.17, 207.27]`, `JNK [161.43, 196.47]`.
- **Band compliance:** Across all Alternatives Box valid routes, 100% of Step 1, Step 2, and Step 3 cells land inside the stated admissible bands. (Out of 287 extended grid cells including unmentioned combinations like 2-year 2024-2025 WC window and 8-quarter + region-FE CRE, only 2 extreme edge cells miss by `0.003 pp` and `0.032 pp` while still keeping identical calls.)

### B.6 Reproducibility, Data Anomalies, Giveaways, Construction Tells, and Independent-Steps Check

- **Reproducibility and seeds:** Steps 1 and 3 use deterministic BFGS/Nelder-Mead optimization; Step 2 uses multi-start MLE. Across three independent random multi-start seeds (`7, 101, 2027`), maximum PD deviation across all 7 desks is `0.000012 pp`, confirming exact global convergence. Data archive seed `3404` is stated in all three steps.
- **Data anomalies:** Mixed date formats (`ISO` and `DD/MM/YYYY`), whitespace/case variations in desk codes (`42` non-standard strings), and overnight batch re-run rows with distinct `extract_pull_date` values (`266` WC closed, `82` WC active, `1,953` WC flows, `843` TL hist, `208` TL 2026, `267` CRE hist) have zero nulls, zero conflicting values for identical IDs, and 100% join coverage (`22,280/22,280` WC closed, `7,510/7,510` WC active, `4,670/4,670` CRE hist parent-years, `1,189/1,189` CRE active parent-years), all resolved cleanly by `SKH-2027-CAF Section 1.2` and `archive_cutover_notes_2026q4.txt`.
- **Giveaways and Gate B vocabulary:** Zero giveaways across all 16 files. Every key action and entity term in Final Recommendation (`Uppsala, Linkoping, Malmo, Umea, Orebro, Karlstad, Jonkoping, SKH-2027-CAF, equal sleeves, runner-up, working-capital overdraft, term-loan, commercial real estate SPV`) is directly grounded in the shipped PDFs and XLSX.
- **Construction tells:** Both unlabelled distractors (`branch_staffing_and_premises_2026.csv`, `retail_mortgage_arrears_benchmark_2026.xlsx`) are explicitly excluded by `SKH-2027-CAF Section 1.3`, ordered strictly alphabetically (`JNK..UPP`), and uncorrelated with funding status. All ID series (`FAC`, `LN`, `SPV`, `GRP`, `BR`) follow strict alphabetical desk indexing with zero funded-vs-trap clustering.
- **Independent-steps verification:** Steps 1, 2, and 3 operate on completely disjoint input tables, disjoint borrower populations, and disjoint statistical mechanisms (off-ledger accrual reconstruction, latent Markov emission deconvolution, corporate-group maturity-wall lead-time kernel). Missing any single step leaves the other two steps 100% derivable to full precision, while dropping any single step in `Combine` flips the funded slate.

---

## Gates A to E Summary

- **Gate A (Solution correct given shipped files):** **PASS.** All 21 book PDs, 7 NetSpreads, funding decisions, sleeves, runner-up, clearance (`44.00 bps`), shortcuts, over-corrections, ablations, diagnostics (`F1, F2, F3`, composite MAEs), and Cartesian minimum clearance (`37.43 bps`) reproduce independently from the shipped files.
- **Gate B (Every decisive fact present, no external dependency or missing vocabulary):** **PASS.** All margins, weights, LGDs, screen threshold (`200.0 bps`), budget (`SEK 900.0M` / `3 x SEK 300.0M`), macro baseline (`M_2027 = 0.00`), definitions, and empirical verification clauses reside in the shipped PDFs, XLSX, and CSVs.
- **Gate C (Uniquely forced, no defensible alternative or thin contested margin):** **PASS.** Zero flips across all 2,535 Cartesian combinations (`min clearance 37.43 bps`), zero flips across all 6 `+/-10%` perturbations, and zero flips across simultaneous non-parametric ML and unconstrained HMM rivals (`48.80 bps` clearance).
- **Gate D (Analytical hardness, no semantic lottery or planted conflicting objective):** **PASS.** No stakeholder-vs-policy conflict; `portfolio_review_2026.pdf` is explicitly scoped as backward-looking operational context only (`SKH-2027-CAF Section 4.2`).
- **Gate E (Prompt unambiguous on decision, open on method):** **PASS.** The prompt cleanly asks for the capital placement decision, closest runner-up, and three deliverables without prescribing statistical methods, while `SKH-2027-CAF` pins all financial definitions and evaluation rules.

## Fix

`none` (task34 passes Holistic Audit v6 determinism mode cleanly and is ready to proceed).
