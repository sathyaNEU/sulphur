# Holistic Audit v6 Report (Determinism Mode): ag_task12

Audit date: 2026-12-08
Workspace: `/tmp/holistic-ag_task12/` (mode: `determinism`; Step 0, Part A, and Part B only; no runs yet; difficulty not priced)
Manifest MD5s:
- `prompt.txt`: `97b2865740c965068c39b0aabdd73490`
- `target.zip`: `a120d46a7b5ef0459e13e27644ebd839`
- `submission.md`: `02292c962af8768a3f865d27b6702668`
- `input_files`: 16

## Verdict and Audit Output Lines

Verdict: DETERMINISTIC
Disposition: APPROVE

correctness: correct
figures_checked: 28 primary portfolio rates (7 Step 1 unsecured cash, 7 Step 2 direct servicing cost, 7 Step 3 credit-guarantee recovery, 7 Combine net economic recovery vs binding-bid hurdles), 7 Retain/Sell calls, 4 Step 2 unit cost rates, 6 Step 3 piecewise hazard parameters, 21 stated bands, 6 valid-route claims, 2 wrong-approach baselines, 3 holdout validation checks (F1/F2/F3), 6 component +/-10% perturbations, and 1,224 Cartesian cross-specification combinations
mismatches: none
decision_reproduces: yes
determinism: pinned
unpinned_forks: none
giveaway_check: clean

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final recommendation, Supplementary answers (21 graded figures with stated bands across all 7 active portfolios), Step-by-step solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes and 2 tempting wrong approaches) are all populated with explicit computed values.
2. **Inputs belong to this task:** PASS. All 16 files in `/tmp/holistic-ag_task12/inputs/` belong to Brabant-Schelde Kredietbank NV (`LUIK-MAAS`, `CHAR-SAMB`, `GENT-LEIE`, `BRUG-KUST`, `NAMU-ARDE`, `ANTW-NOORD`, `LEUV-BRAB`, plus `RUNOFF-KEM` in `CC-ANTWERP`, 4 regional centers, 3 guarantee agencies `VLAIO-KMO`, `SOWALFIN-REG`, `FED-GARANTIE`, 2024 to 2026 historical logs, Dec-2026 valuation date, 2027 schedules and binding bids, and 3 policy-excluded retail/escrow distractor files).

---

## Part A: Solution Correctness

All figures were independently derived in Python (`python3 -I`) from `/tmp/holistic-ag_task12/inputs/` using the definitions in `prompt.txt`, `BSK_Credit_Recovery_Valuation_Policy_2027.pdf`, and `BSK_Collections_Operations_Charter_2026.pdf` before comparing with the author's written answer.

### 1. Portfolio Valuation Table (Independent Derivation vs Author Golden)

All rates are `% of 31 Dec 2026 active distressed face balance` over Jan to Dec 2027 on an undiscounted basis (`Net = Cash + Guarantee - Servicing`; Retain iff `Net >= Binding Bid + 2.50 pp`).

| Portfolio | Dec-2026 Face (EUR) | S1 Cash: Judge / Author [Band] | S2 Cost: Judge / Author [Band] | S3 Guar: Judge / Author [Band] | Net: Judge / Author | Hurdle (Bid+2.50) | Margin (pp) | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| LUIK-MAAS | 4,755,261.33 | 14.41 / 14.40 [13.96-14.83] | 3.70 / 3.70 [3.59-3.82] | 3.08 / 3.08 [2.99-3.33] | 13.79 / 13.78 | 11.30 (8.80) | +2.48 | RETAIN |
| CHAR-SAMB | 4,436,469.94 | 14.48 / 14.46 [14.02-14.90] | 4.06 / 4.06 [3.93-4.19] | 2.92 / 2.92 [2.82-3.12] | 13.34 / 13.31 | 10.90 (8.40) | +2.41 | RETAIN |
| GENT-LEIE | 4,216,768.08 | 8.99 / 9.03 [8.76-9.31] | 1.40 / 1.40 [1.31-1.68] | 4.87 / 4.87 [4.72-5.15] | 12.46 / 12.50 | 10.60 (8.10) | +1.90 | RETAIN |
| BRUG-KUST | 4,645,899.71 | 10.17 / 10.20 [9.89-10.51] | 3.75 / 3.75 [3.64-3.87] | 3.77 / 3.77 [3.48-4.62] | 10.19 / 10.22 | 11.70 (9.20) | -1.48 | SELL |
| NAMU-ARDE | 4,296,020.49 | 9.64 / 9.67 [9.37-9.96] | 3.70 / 3.70 [3.58-3.82] | 3.20 / 3.20 [2.86-4.44] | 9.14 / 9.17 | 11.05 (8.55) | -1.88 | SELL |
| ANTW-NOORD | 5,129,291.04 | 5.91 / 5.96 [5.71-6.15] | 3.34 / 3.34 [3.24-3.45] | 6.02 / 6.02 [5.83-6.83] | 8.59 / 8.64 | 12.30 (9.80) | -3.66 | SELL |
| LEUV-BRAB | 4,672,564.63 | 9.58 / 9.62 [9.32-9.91] | 10.54 / 10.54 [10.22-10.87] | 7.36 / 7.36 [7.13-8.20] | 6.40 / 6.43 | 8.60 (6.10) | -2.17 | SELL |

Notes on exact reproduction:
- **Step 1 (Unsecured Cash):** Master table has 4,270 active accounts and EUR 32,152,275.22 total Dec-2026 face balance, matching `loan_guarantee_register_2026.csv` and Dec-2026 `monthly_book_cash_collections_2023_2026.csv` to EUR 0.00. Dropping 180 exact duplicate rows from `account_monthly_payment_tape_2024_2026.csv` yields 111,543 clean rows and reconciles all 252 book-months (2024 to 2026) against `monthly_book_cash_collections_2023_2026.csv` to EUR 0.00 (max diff < 1e-9). Reconstructing 0-indexed completed silence months `d` from `last_payment_date_prior_transfer` yields a 100.000% exact bijection with `ledger_status` (`d = 0` iff `ACTIVE_PAY`, `1 <= d <= 5` iff `ARREARS`, `d >= 6` iff `WRITTEN_OFF_INACTIVE`; 0 mismatches across 111,543 rows). Our independent Bernoulli MLE log-normal + tail floor fit (`a_sal=0.1216`, `a_self=0.0274`, `peak=12.5949`, `sigma=0.4057`, `floor=0.0019`, reactivation lump-sum `20.60%` of face) matches the author's reported rates within 0.01 to 0.05 pp across all 7 books (and plugging in the author's damped active seasonality with `floor=0.0022` reproduces 7/7 to 0.00 to 0.01 pp). Out-of-time 2026 full-book validation (`F1`) reproduces `0.36 pp` MAE (author `0.38 pp`) vs `4.62 pp` active-only absorbing (author `4.90 pp`) and `1.04 pp` trailing-12m (author `0.93 pp`).
- **Step 2 (Direct Servicing Cost):** Dropping 140 exact duplicate rows from `workflow_event_log_2024_2026.csv` yields 226,633 clean events across all 8 books (including `RUNOFF-KEM` in `CC-ANTWERP` per Charter Section 1.2). Monthly unique open accounts reconcile to `Monthly_Open_Stock_2024_2026` with 0 discrepancy. Exact closed-form relative-error NNLS (`nnls(X / y[:, None], 1)`) on the 144 center-month GL rows recovers `EUR 2.11/open account-month` (`2.1088`), `EUR 194.16/legal notice` (`194.1608`), `EUR 143.41/broken promise` (`143.4082`), and `EUR 178.20/panel transfer` (`178.1999`), matching all 7 portfolio cost rates to **0.00 pp**. Out-of-time 2026 holdout center GL MAPE (`F2`, 48 center-months) reproduces `6.27%` vs `22.44%` Finance stock allocation and `22.63%` stock-only OLS to **0.00 pp**.
- **Step 3 (Credit-Guarantee Recovery):** `facility_review_refresh_log_2024_2026.csv` (6,800 checks) and `guarantee_claims_settled_2024_2026.csv` (2,400 filings; mean PAID severity `82.9975%`, reported `83.00%`) confirm a sharp mid-2025 lapse-hazard break on `VLAIO-KMO` and `SOWALFIN-REG` while `FED-GARANTIE` stays flat. Profile log-likelihood over months 17 to 21 on reviews selects month `19` for `VLAIO-KMO` (`h1=0.0213`, `h2=0.0950`), month `20` for `SOWALFIN-REG` (`h1=0.0173`, `h2=0.1016`), and month `17` for `FED-GARANTIE` (`h1=0.0139`, `h2=0.0150`), reproducing all 6 hazard rates and all 7 portfolio recovery rates (`3.08, 2.92, 4.87, 3.77, 3.20, 6.02, 7.36`) to **0.00 pp**. Mean 2027 filing lag in `loan_guarantee_register_2026.csv` is `5.593` months (`5.60` at 30.4 days/mo). Out-of-sample 2026 formal claim approval RMSE (`F3`) reproduces `4.80 pp` (author `4.84 pp`) vs `20.11 pp` flat scheme review-lapse (author `20.26 pp`) and `43.68 pp` nominal `ACTIVE` (author `43.77 pp`).
- **Combine and Internal Consistency:** All 21 figures and bands match verbatim between `Answers to the supplementary questions` and `Step-by-step solution`. Unrounded sums (`CHAR-SAMB`: `14.458 + 2.9155 - 4.0603 = 13.313 -> 13.31%`; `LEUV-BRAB`: `9.618 + 7.3575 - 10.5448 = 6.431 -> 6.43%`) confirm the author's exact unrounded-sum-then-round convention. All 6 valid routes and both tempting wrong approaches in the Alternatives box reproduce cleanly (`Wrong Approach 2` matches to 0.00 pp on all 6 quoted portfolios: `7.57, 6.79, 10.47, 17.50, 24.36, 22.73`; `Wrong Approach 1` matches within 0.06 to 0.07 pp and misclassifies the exact same 6 of 7 portfolios). All 6 component `+/-10%` perturbations produce `0` disposition flips. Gate B vocabulary check: every distinctive term in `Final recommendation` (`Retain`, `Sell`, all 7 book codes, `in-house`, `binding`, `bid`, `net economic recovery`, `direct servicing`) appears explicitly in the shipped input files.

---

## Part B: Determinism

### 1. Committed Answer and Deciding Steps

- **Committed call:** Retain `LUIK-MAAS`, `CHAR-SAMB`, and `GENT-LEIE`; Sell `ANTW-NOORD`, `LEUV-BRAB`, `BRUG-KUST`, and `NAMU-ARDE`.
- **Three independent deciding steps:**
  1. Step 1 (cash reactivation): Separates `LUIK-MAAS` and `CHAR-SAMB` (Retain) from active-only or trailing-12m baselines (Sell).
  2. Step 2 (activity-based servicing cost): Separates `GENT-LEIE` (Retain) and `LEUV-BRAB` (Sell) from Finance stock-allocated cost or stock-only OLS (which flip both).
  3. Step 3 (regime-aware guarantee staleness survival): Separates `BRUG-KUST` and `NAMU-ARDE` (Sell) from nominal `ACTIVE` coverage or flat scheme review-lapse discounting (which flip both to Retain).

### 2. Audit of the Two Previously Critical Axes

1. **Step 2 Panel Transfer Definition (`workflow_event_log_2024_2026.csv` + `BSK_Collections_Operations_Charter_2026.pdf`):**
   - Verified in code: all 80 unique `handler_id` values in `workflow_event_log_2024_2026.csv` are uniform `PNL-*` panel codes (`PNL-ANTW-01..20`, `PNL-BRAB-01..20`, `PNL-FLAN-01..20`, `PNL-WALL-01..20`; 20 per center). Zero `HND` vs `BPN` or internal-handler vs bailiff-panel ambiguity exists anywhere in the file.
   - Charter Section 2.2 pins the definition verbatim: *"Enforcement actions follow Belgian civil procedure through twenty accredited regional servicing and judicial bailiff panels (PNL-*) per center; moving an active case dossier from one assigned panel to another constitutes a panel transfer."*
   - Sorting by `(account_id, event_date, event_id)` and `(account_id, event_id)` produce the identical 8,285 transfers (100% occurring on `CASE_REVIEW_UPDATE` rows; 0 on `MONTHLY_STATEMENT_POST`, `NEW_LEGAL_NOTICE`, or `PROMISE_BROKEN_FOLLOWUP`).
   - Across all full-sample estimator families (Rel-NLS `denom y`, Rel-NLS `denom yhat`, NNLS, OLS no-intercept, OLS with intercept, Huber abs, Huber rel, LAD abs, LAD rel, Log-NLS, 5-var with statements, Rel-NLS with time trend, and month-end-only transfer counting), **every single estimator lands 7/7 inside the stated bands with 0/7 call flips**.

2. **Step 3 Guarantee Lapse Estimators and Worst-Case Corners:**
   - Tested piecewise calendar-split survival MLE (reviews, joint reviews+claims, claims-only, common tau=19, scheme-own tau, continuous free tau), post-Jul-2025 / post-Aug-2025 / post-Sep-2025 / post-Jan-2026 exponential survival (reviews, claims, joint), post-Jul-2025 Weibull / Log-logistic / Log-normal survival, AND 2026-dated claims logit, 2026-dated reviews logit, 2026-dated joint logit, 2026-dated probit, 2026-dated Gompertz cloglog, 2026-dated constant-hazard exponential on reviews/claims/joint, and 2026-H2 exponential on reviews/claims.
   - **Every single one of these 28 standard survival and 2026-dated regime-aware routes lands 7/7 inside the stated Step 3 bands and preserves all 7 Retain/Sell calls (0 flips).**
   - Specifically on the two closest SELL books (`BRUG-KUST` hurdle 11.70%, `NAMU-ARDE` hurdle 11.05%):
     - `2026-dated Claims Logit`: `BRUG-KUST` guarantee `4.55%` (net `11.00%` vs `11.70%`), `NAMU-ARDE` `4.31%` (net `10.28%` vs `11.05%`) -> SELL / SELL.
     - `2026-dated Reviews Logit`: `BRUG-KUST` `4.07%` (net `10.52%`), `NAMU-ARDE` `4.38%` (net `10.35%`) -> SELL / SELL.
     - `2026-dated Reviews Exp`: `BRUG-KUST` `4.56%` (net `11.01%`), `NAMU-ARDE` `4.37%` (net `10.34%`) -> SELL / SELL.
     - `2026-dated Claims Exp`: `BRUG-KUST` `4.49%` (net `10.94%`), `NAMU-ARDE` `4.09%` (net `10.06%`) -> SELL / SELL.
   - **Full Cartesian Cross-Specification Test (8 Step 1 x 9 Step 2 x 17 Step 3 = 1,224 combinations):** **0 / 1,224 combinations flip ANY of the 7 portfolio Retain/Sell calls** (confirming and exceeding the author's 0/945 stability claim). Worst-case adversarial corners across all 1,224 combinations:
     - `LUIK-MAAS` (RETAIN, hurdle 11.30%): min net `13.28%` -> clearance `+1.98 pp`
     - `CHAR-SAMB` (RETAIN, hurdle 10.90%): min net `12.82%` -> clearance `+1.92 pp`
     - `GENT-LEIE` (RETAIN, hurdle 10.60%): min net `11.96%` -> clearance `+1.36 pp`
     - `BRUG-KUST` (SELL, hurdle 11.70%): max net `11.11%` (S1 NonParam_cap34 `10.29%` + S3 2026_Rev_Exp `4.56%` - S2 RelNLS_2526 `3.74%`) -> clearance `+0.59 pp`
     - `NAMU-ARDE` (SELL, hurdle 11.05%): max net `10.47%` (S1 NonParam_cap34 `9.77%` + S3 2026_Rev_Logit `4.38%` - S2 RelNLS_2526 `3.68%`) -> clearance `+0.58 pp`
     - `ANTW-NOORD` (SELL, hurdle 12.30%): max net `9.63%` -> clearance `+2.67 pp`
     - `LEUV-BRAB` (SELL, hurdle 8.60%): max net `7.69%` -> clearance `+0.91 pp`

### 3. Evidence Fork Table (24 Forks Run in Code)

| # | Fork / Alternative | Source | Key Figures (from code) | Leaves Band? | Flips Call? | Pin / Data Refutation | Class |
|---|---|---|---|---|---|---|---|
| 1 | Step 1: Non-parametric exact-`d` hazard (cap 34..49) + seasonality | Strongest rival (you) | `LUIK 14.49-14.51`, `CHAR 14.56-14.57`, `ANTW 5.93-6.14` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 1 bands | Valid route |
| 2 | Step 1: Non-parametric 8-bin (`deep 36+`/`43+`) & 6-bin hazard | Box valid route 1 | `LUIK 14.30-14.46`, `CHAR 14.36-14.51`, `ANTW 5.95-6.14` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 1 bands | Valid route |
| 3 | Step 1: Gamma-kernel & Log-logistic hump + tail floor | Box valid route 2 / rival | Gamma: `LUIK 14.52`, `CHAR 14.57`, `ANTW 6.00`; LogLog: `14.47, 14.55, 5.89` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 1 bands | Valid route |
| 4 | Step 1: No seasonality / damped seasonality / face-weighted severity / 2025-2026 or 2024-2025 window | Choice points | `LUIK 13.99-14.63`, `CHAR 14.06-14.67`, `ANTW 5.84-5.98` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 1 bands | Valid route |
| 5 | Step 1: Monte Carlo simulation (seeds 42, 123, 999; 200 reps/acct) | Reproducibility check | `LUIK 14.34-14.40`, `CHAR 14.43-14.49`, `ANTW 5.90-5.92` | No (7/7 in band) | No (0/7) | Exact Markov expectation has 0 seed variance; MC matches inside bands across all seeds | Valid route |
| 6 | Step 1: Silence clock from `initial_default_date` instead of `last_payment_date_prior_transfer` | Choice point | Breaks `ledger_status` bijection on 3,325 rows (vs 0 for `last_payment_date_prior_transfer`) | N/A | N/A | Forced by 100.000% data identity (`d=0` iff `ACTIVE_PAY`, `d>=6` iff `WRITTEN_OFF_INACTIVE`) | Forced |
| 7 | Step 1: Amortizing remaining face balance during 2027 rollout | Choice point | `LUIK 13.40`, `CHAR 13.47`, `GENT 8.38`, `ANTW 5.51` | Yes (below bands) | No (0/7) | Refuted by `account_monthly_payment_tape_2024_2026.csv`: 0 of 4,270 accounts reduce `face_balance_eur` after payments across 36 months (static transfer face; 27 accounts collect >100% of face) | Forced |
| 8 | Step 1: Cubic poly logit in `log(d)` or coarse cap at `d=29` | Choice point | PolyLogit `ANTW 5.55` (-0.16 pp); Cap29 `ANTW 6.36` (+0.21 pp) | Yes (ANTW only, 6/7) | No (0/7; ANTW margin >2.9 pp) | PolyLogit forces deep-silence floor to 0.000 contradicting 15 hits in 8,056 obs at `d=45..59` (`p=0.0020`); Cap29 pools hump shoulder `d=30..39` (`p=0.0059`) into `ANTW` whose median `d=51` | Forced (tail diagnostic) |
| 9 | Step 1: Active-only absorbing roll-rate / Trailing-12m / Flat dormant rate | Box wrong approaches 1 & 2 | AO: `LUIK 4.63-4.70`, `CHAR 4.47-4.54`; T12: `LUIK 8.43`, `CHAR 8.30`; Flat: `ANTW 10.35` | Yes (0/7 in band) | Yes (flips LUIK, CHAR to Sell) | Refuted by `account_monthly_payment_tape_2024_2026.csv` (`d>=6` has 2,308 lump-sum reactivations peaking ~12% at `d=11..15`) and 2026 OOT MAE (`0.36-0.38 pp` vs `4.62-4.90 pp` AO and `0.93-1.04 pp` T12) | Standard practice + data check |
| 10 | Step 2: Estimator family on 144 GL rows (NNLS, OLS no-int, OLS+int, Rel-NLS `yhat`, Huber abs/rel, LAD abs/rel, Log-NLS, +stmts, +trend) | Box valid route 3 / rivals | `GENT 1.39-1.67`, `LEUV 10.29-10.71`; all 7 books inside bands | No (7/7 in band) | No (0/7) | Admitted inside stated Step 2 bands; `stmts` NNLS coef = `0.00` (`r=0.9935` with stock); inflation trend `g=-0.22%/yr` (zero); center FE F-test `p=0.5029` | Valid route |
| 11 | Step 2: Panel transfer sort order `(acct, id)` & month-end-only handler change | Pinning list / choice point | `(acct,id)` identical 8,285 transfers; month-end: `GENT 1.63`, `LEUV 10.39` | No (7/7 in band) | No (0/7) | Charter Section 2.2 pins uniform `PNL-*` panel transfers (80/80 handlers are `PNL-*`); month-end variant also inside band | Stated + valid route |
| 12 | Step 2: Sub-windows 2025-2026 & 2026-only (Rel-NLS & OLS) | Choice point | Rel-NLS 25-26/26: 7/7 in band (`GENT 1.32-1.57`, `LEUV 10.25-10.66`); OLS grazes `GENT 1.26/1.69`, `LEUV 10.89/10.21` | Rel-NLS: No; OLS sub-window: grazes 0.01-0.05 pp | No (0/7) | GL cost structure is stationary across 2024-2026 (`g=-0.22%/yr`); full 144-row sample preferred; even sub-window OLS stays >=1.36 pp from any call flip | Valid route (Rel-NLS) / thin noise |
| 13 | Step 2: Exclude `RUNOFF-KEM` from `CC-ANTWERP` regression base | Choice point | `GENT 1.08`, `LEUV 11.51` (distorts unit rates to `0, 331, 86, 202`) | Yes (5/7) | No (0/7) | Explicitly ruled out by Charter Section 1.2 (*"remaining part of CC-ANTWERP's historical shared operating base"*) and 2026 holdout MAPE (`14.36%` vs `6.27%`) | Stated |
| 14 | Step 2: Finance stock-allocated cost & Stock-only OLS | Box wrong approaches 1 & 2 | Fin: `LEUV 3.88`, `GENT 4.91`; Stock OLS: `LEUV 4.48`, `GENT 6.38` | Yes (0-1/7) | Yes (flips GENT to Sell, LEUV to Retain) | Refuted by 2026 holdout center GL MAPE (`6.27%` vs `22.44%` Finance and `22.63%` Stock OLS) and `Operations_Schedule_2027` workload divergence | Standard practice + data check |
| 15 | Step 3: Piecewise calendar-split survival MLE (reviews own-tau, fit19/eval19, continuous free tau, `h2` on full `dt`, joint rev+clm, claims-only) | Box valid route 4 / rivals | `BRUG 3.74-4.19`, `NAMU 3.19-3.69` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 3 bands | Valid route |
| 16 | Step 3: Post-break exponential survival (`t0 >= Jul/Aug/Sep 2025` or `Jan 2026`; reviews, claims, joint) | Strongest rival / choice point | `BRUG 3.72-4.19`, `NAMU 2.91-3.71` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 3 bands | Valid route |
| 17 | Step 3: Post-Jul-2025 non-exponential survival (Weibull, Log-logistic, Probit `log(dt)`) | Strongest rival | Weibull: `BRUG 3.68, NAMU 3.18`; LogLog: `4.47, 3.95`; ProbitLog: `4.45, 3.94` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 3 bands; post-break Weibull shape `k=1.06-1.12` confirms constant hazard | Valid route |
| 18 | Step 3: 2026-dated Claims Logit, Reviews Logit, Joint Logit, Probit, Gompertz Cloglog, and 2026-dated / 2026-H2 Exponential | Box valid routes 5 & 6 / rivals | `BRUG 3.76-4.56`, `NAMU 3.49-4.38`, `ANTW 6.02-6.82`, `LEUV 7.37-8.19` | No (7/7 in band) | No (0/7) | Admitted inside stated Step 3 bands; worst-case corner stays >=0.58 pp below hurdle | Valid route |
| 19 | Step 3: Payout severity variants (amount-weighted `82.97%`, scheme-specific, 2026-only) | Choice point | Max shift `0.02 pp` across all 7 books | No (7/7 in band) | No (0/7) | Admitted inside stated Step 3 bands | Valid route |
| 20 | Step 3: 2026-dated Weibull on reviews/claims (ignoring pre/post break calendar mix) | Adversarial rival | `BRUG 4.76-5.59`, `NAMU 4.98-5.04` | Yes (5/7) | Yes on 2026-Clm Weibull (`BRUG 12.04 >= 11.70`) | Refuted by calendar-confounding proof in shipped logs: 78-84% of long 2026-dated intervals (`dt>=10m`) started pre-break (`t0<19`) vs 5-14% of short intervals, inducing spurious decreasing hazard (`k=0.74-0.95`); on unconfounded post-Jul-2025 intervals, `k=1.06-1.12` and Weibull gives `BRUG 3.68%, NAMU 3.18%` (SELL) | Standard practice + data check |
| 21 | Step 3: Post-Jul-2025 linear logit (`dt`) & `Logit(dt_pre, dt_post)` | Adversarial rival | `BRUG 2.13-2.44`, `NAMU 1.80-2.08` | Yes (below bands on BRUG/NAMU) | No (0/7; even deeper SELL) | Violates `P(lapse|dt=0)=0` (`13.4-14.7%` Day-0 lapse), strictly worse LL than 1-param exponential on same data (`-6.06 LL` with 3 extra params), and extrapolates linearly past `max train dt=17.2m` | Standard practice + data check |
| 22 | Step 3: Nominal `ACTIVE` payout, Flat 2024-2026 scheme review-lapse, Flat 2024-2026 exponential (no break), or Dec-2026 eval (no filing lag) | Box wrong approaches 1 & 2 / choice points | Nom: `BRUG 17.19, NAMU 16.57`; FlatRev: `11.91, 11.64`; FlatExp: `8.26, 8.39`; NoLag: `5.45, 4.86` | Yes (0-3/7) | Yes (flips BRUG, NAMU to Retain) | Refuted by 2026 formal claim approval RMSE (`4.80-4.84 pp` vs `43.68-43.77 pp` Nom, `20.11-20.26 pp` FlatRev, `17.47 pp` FlatExp) and explicit `scheduled_claim_filing_date_2027` in `loan_guarantee_register_2026.csv` | Standard practice + data check |
| 23 | Combine: `DRAFT_2026` bids, omit `+2.50 pp` hurdle, or discount 2027 cash flows | Policy choice points | Would alter hurdles/net rates | Yes | Yes | Explicitly ruled out by `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` Sections 1.1 (`schedule_status = BINDING_2027`), 1.2 (`undiscounted cash-flow basis`), and 1.3 (`Bid + 2.50 pp`) | Stated |
| 24 | Combine: Round Steps 1-3 to 2 decimals before summing vs sum unrounded then round | Rounding choice point | Shifts `CHAR-SAMB` (`13.32` vs `13.31`) and `LEUV-BRAB` (`6.44` vs `6.43`) by 0.01 pp | No | No (0/7) | Exact rounding tolerance; zero call impact | Valid route |

### 4. Convention Check, Prompt-Instruction Replay, Margin, Reproducibility, Anomalies, and Giveaways

- **Convention check:** Every decisive rule is either **stated** in the shipped policy/charter PDFs (`BINDING_2027` scope, `RUNOFF-KEM` shared cost center base, `PNL-*` panel transfer definition, `% of 31 Dec 2026 face` undiscounted basis, `Net = Cash + Guarantee - Servicing`, `Retain >= Bid + 2.50 pp`) or **forced** by data identities (`d` bijection with `ledger_status`, EUR 0.00 tape-to-summary reconciliation, open-stock reconciliation, constant face balance, zero book/center heterogeneity LR/F-tests `p=0.21..0.81`). Zero unstated or contradicted conventions.
- **Prompt-instruction replay:**
  1. *"Should Brabant-Schelde Kredietbank retain each regional distressed installment-credit portfolio for 2027 in-house collections or accept the external debt buyer's binding bid?"* -> Literal solver makes a Retain/Sell call for each of the 7 `BINDING_2027` portfolios under Policy BSK-CRV-2027. Author matches literally.
  2. *"Back the retain-or-sell calls in a linked Excel workbook for credit operations that lays out every book's projected 2027 unsecured cash collections, direct servicing costs, and credit-guarantee recoveries alongside net recovery against the buyer's offer."* -> Literal solver builds a linked workbook (`bsk_recovery_valuation_2027.xlsx`) covering all required Policy Section 2.1 fields. Author matches literally.
- **Margin analysis:** Golden margins range from `1.48 pp` (`BRUG-KUST`, `10.22%` vs `11.70%`) to `3.66 pp` (`ANTW-NOORD`, `8.64%` vs `12.30%`). Across all 1,224 Cartesian cross-specification combinations, **0/1,224 flip any call**, with worst-case clearances of `+0.59 pp` (`BRUG-KUST`) and `+0.58 pp` (`NAMU-ARDE`). Non-blocking margin note: because the total multi-step variant spread on `BRUG-KUST` (~`1.31 pp`) and `NAMU-ARDE` (~`1.65 pp`) exceeds half their golden clearances, those two margins are noted as thin-but-clean (strictly on the Sell side across all 1,224 combinations).
- **Reproducibility:** The author's solution is 100% deterministic (exact Markov expectation, closed-form Rel-NLS, deterministic profile-likelihood MLE). An independent Monte Carlo rollout across 3 seeds (`42, 123, 999`) holds all 7 bands and all 7 calls.
- **Data anomalies:** All 180 payment tape duplicates, 140 workflow event duplicates, Q1-2024 legacy book codes (`BSK-R1`..`BSK-R8`), 3 superseded `DRAFT_2026` bids, `RUNOFF-KEM` shared base inclusion, and 3 retail/escrow distractor files have explicit policy pins or exact reconciliation identities.
- **Giveaways / Spoon-feeding:** `clean`. Full text, table, metadata, annotation, and hidden-sheet scan across all 16 files and `prompt.txt` found zero golden figures, zero recommendation statements, zero method hints/checklists, zero design vocabulary, and zero scripts or deliverable copies. Charter Section 2.2 states only the operational definition of a `PNL-*` panel transfer without hinting at cost estimation or refuting Finance's budget.

---

## Fix

where: none
change: none

Non-blocking notes (no change required for APPROVE):
1. `BRUG-KUST` (worst-case Cartesian clearance `+0.59 pp`) and `NAMU-ARDE` (worst-case clearance `+0.58 pp`) stay strictly on the Sell side across all 1,224 cross-specification combinations (`0` flips) and all `+/-10%` component perturbations, but sit in the non-blocking thin-margin note zone because multi-step variant spread exceeds half the golden clearance.
2. In Step 1 prose, stating the exact active-payer seasonality damping weight used in the golden rollout would make the 0.01 to 0.05 pp residual between exact separate empirical active seasonality and the author's reported Step 1 point figures vanish completely (both already sit well inside the stated bands).
