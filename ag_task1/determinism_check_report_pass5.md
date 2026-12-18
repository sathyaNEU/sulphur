# Holistic Audit v6 (Determinism Mode, Stage 4 Pass 5) - ag_task1

## Audit Metadata and Manifest Verification
- Task: `ag_task1` (Bennelong Systematic Equities Pty Ltd - Bennelong ASX Market-Neutral Fund FY2027 forecast)
- Mode: `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A to E, Rules 1 to 10; Part C/D difficulty pricing omitted per Rule 7)
- Isolated workspace: `/tmp/holistic-ag_task1-determinism-yvn_kcw5` (18 input files, all scripts executed under `python3 -I` in `work/`)
- Client contract reference: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- Quoted `manifest.json` MD5 hashes:
  - `prompt.txt`: `3ee8ce58ad750135da8c349de156fb6c` (matches expected)
  - `target.zip`: `a5f24fe2a03b2aee12812637f4dc28a1` (matches expected)
  - `submission.md`: `71f2d563709999b626a726fc52f9eac5` (matches expected)
- Answer fields audited: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (left out: `tags`)

---

## Step 0: Pre-flight
1. **Answer present:** PASS. Final recommendation, all six supplementary sub-questions (Q1a, Q1b, Q2a, Q2b, Q3a, Q3b), Step-by-Step solution (Independent Steps 1, 2, 3, and Combine), and Alternatives box (6 valid routes and 2 tempting wrong approaches) all contain concrete computed values.
2. **Inputs belong to this task:** PASS. All 18 files under `inputs/` match Bennelong Systematic Equities Pty Ltd, Bennelong ASX Market-Neutral Fund (AUD 250.0M contractual Base Capital, Sydney NSW), reporting as-of date 31 December 2026, 2022-2026 audited track record (1,264 regular ASX sessions, 60 monthly NAV statements, 258 equities, 27,775 broker fills), and ratified FY2027 target portfolios (374 stock-quarter weights). Three non-equity market files (`asx_austraclear_fixed_income_roll_2026.csv`, `apra_superannuation_benchmark_notice_2026.pdf`, `sydney_fx_hedging_forward_points_2026.csv`) are unlabelled distractors excluded from domestic ASX equity mandate scope by `ic_year_end_minutes_2026_12.txt` Section 3 (and by `apra_superannuation_benchmark_notice_2026.pdf` Section 2 itself).

---

## Rules 8, 9, and 10 Audit Lines (2026-12-17 Guardrails)
- **Rule 8 (Zero template closeout in answer blocks):** PASS. Inspected all four answer blocks in full. Zero F1/F2/F3 closed-archive checklists, zero drop-one lattice boilerplate, zero Cartesian method-grid summaries, and zero `0/N flips` closeout templates appear anywhere in `submission.md`.
- **Rule 9 (Zero planted model-selection contests):** PASS. Full text and XML table extraction across all governing documents (`ima_fee_addendum_2026.pdf`, `ic_year_end_minutes_2026_12.txt`, `fund_admin_accounting_operations_memo_2026.docx`, `prime_broker_financing_agreement_2026.pdf`) and the Step-by-Step solution confirms zero holdout RMSE/MAPE/Brier/deviance/BIC/CV or diagnostic-test contests. Every operative rule is a domain-native contractual, accounting, or statutory tax provision.
- **Rule 10 (Real-world mirroring and mixed step kinds):** PASS.
  - **Mixed step kinds:** Independent Step 1 is bottom-up multi-ledger accounting reconciliation and 60-month audited NAV closure (CDI share conversion, RBA FX, 75% RITC brokerage GST, 13 cash takeover exits, financing accruals, quarterly 20% performance fees); Independent Step 2 is statutory ATO 45-clear-day FIFO tax-lot holding-period compliance (with GICS sector-ETF delta-hedge windows) paired with prime-broker lender-domicile manufactured franking billing; Independent Step 3 is forward target-portfolio active risk projection on newly ratified sector-tilted FY2027 equity portfolios. Zero repeated Gen-1 additive channels, zero retired Gen-2 policy-PDF + 3 disjoint simulated estimator streams + ratified tier table, and zero excess pure model-choice steps.
  - **Unified operational mirroring and cross-table conservation:**
    - Daily holdings (`asx_daily_holdings_2022_2026.parquet`, 302,060 stock-day rows) conserve exact share quantities against `asx_broker_fills_2022_2026.csv` (27,775 fills) plus all 7 stock splits/reverse consolidations in `asx_security_master_and_actions_2022_2026.jsonl`: **0 mismatches across 302,060 rows**.
    - All 13 `CASH_TAKEOVER_EXIT` records delist on `eff_date` with `shares_settled` matching prior-day `eod_shares` to the exact share (both long and short positions).
    - Cum-dividend long shares in `asx_daily_holdings` match `ato_fifo_tax_lots_2022_2026.csv` (908 events, 1,697 tranches) with **0-share max discrepancy**, and independent split-aware FIFO lot replay directly from `asx_broker_fills_2022_2026.csv` + `2022-01-04` inception holdings reproduces all 1,697 tranches and total eligible franking credits (AUD 3.168037M) to **AUD 0.000000M**.
    - Cum-dividend short shares in `asx_daily_holdings` match `prime_broker_stock_loan_2022_2026.csv` (`EX_DIV_ALLOC`, 902 events, 1,775 allocations) with **0-share max discrepancy**.
    - Return and trading microstructure mirrors realistic ASX equity markets: ASX 200 annualized return 5.29%, volatility 13.76%; 195 seasoned constituents daily return std 234.65 bps, same-sector pairwise mean correlation 0.378 vs cross-sector 0.136; broker fill execution slippage 1.43 to 3.76 bps vs close; organic daily deployed equity capital range AUD 323.03M to AUD 395.69M; non-round target weights and realistic optional reference-field nulls.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Deciding Figures Comparison Table
Every deciding figure was independently derived in Python (`work/full_derivation.py`, `work/verify_all_numbers_and_routes.py`, `work/check_4months.py`) directly from the 18 shipped files before comparing against the author's written answer blocks.

| Item | Quantity | Derived Value | Author Value (Band / Range) | Agreement |
|---|---|---|---|---|
| Main Call | FY2027 quarters clearing >= +195.0 bps/q hurdle | **Q2_2027 only** | **Q2_2027 only** | Agree (Exact) |
| Q1a | Reconciled 5-yr 1.0x AUD quarterly capital-trading alpha (`alpha_cap`) | 247.8663 bps/q (247.87) | 247.87 bps/q (240.43 to 255.30) | Agree (Exact) |
| Q1b | Reconciled 5-yr average daily deployed 1.0x equity capital (`D_bar_1x`) | AUD 358.7319M (358.73; all-1264 EOD: 358.7421M) | AUD 358.73M (347.97 to 369.49) | Agree (Exact) |
| Q2a | Q1_2027 seasonal pure-AUD net dividend & franking carry (`F_Q1_aud`) | AUD -1.043535M (-1.0435) | AUD -1.0435M (-1.0748 to -1.0122) | Agree (Exact) |
| Q2b | Q3_2027 seasonal pure-AUD net dividend & franking carry (`F_Q3_aud`) | AUD -1.741928M (-1.7419) | AUD -1.7419M (-1.7942 to -1.6897) | Agree (Exact) |
| Combine Carry | Q2_2027 and Q4_2027 seasonal pure-AUD net carry (`F_Q2`, `F_Q4`) | AUD -0.8293M, AUD -0.2807M (-29.09, -23.12, -48.56, -7.83 bps) | AUD -0.8293M, AUD -0.2807M (-29.09, -23.12, -48.56, -7.83 bps) | Agree (Exact) |
| Q3a | Q1_2027 FY2027 target-portfolio 63-session 1.0x active vol (`sigma_Q1`) | 478.3082 bps/q (478.31) | 478.31 bps/q (463.96 to 492.66) | Agree (Exact) |
| Q3b | Q3_2027 FY2027 target-portfolio 63-session 1.0x active vol (`sigma_Q3`) | 422.6015 bps/q (422.60) | 422.60 bps/q (409.92 to 435.28) | Agree (Exact) |
| Combine Vol | Q2_2027 and Q4_2027 target-portfolio 1.0x active vol (`sigma_Q2`, `sigma_Q4`) | 349.8435 bps/q (349.84), 450.6950 bps/q (450.70) | 349.84 bps/q, 450.70 bps/q | Agree (Exact) |
| Exposure Mult | Contractual scaling `min(1.25, 400.0 / sigma_q)` Q1..Q4 | 0.8363x, 1.1434x, 0.9465x, 0.8875x | 0.8363x, 1.1434x, 0.9465x, 0.8875x | Agree (Exact) |
| Q1_2027 `R_net` | Projected volatility-targeted net excess return | +145.46 bps (FAIL, -49.54 vs hurdle) | +145.46 bps (+139.28 to +149.78, FAIL) | Agree (Exact) |
| Q2_2027 `R_net` | Projected volatility-targeted net excess return | +219.47 bps (CLEAR, +24.47 vs hurdle) | +219.47 bps (+212.10 to +232.62, CLEAR) | Agree (Exact) |
| Q3_2027 `R_net` | Projected volatility-targeted net excess return | +151.15 bps (FAIL, -43.85 vs hurdle) | +151.15 bps (+142.25 to +157.02, FAIL) | Agree (Exact) |
| Q4_2027 `R_net` | Projected volatility-targeted net excess return | +175.54 bps (FAIL, -19.46 vs hurdle) | +175.54 bps (+168.65 to +182.61, FAIL) | Agree (Exact) |
| FY2027 Return | Geometrically compounded annual net excess return | +709.59 bps (+7.10%) | +709.59 bps (+7.10%; +683.10 to +739.95) | Agree (Exact) |

### A.2 Completeness, Cross-Block Consistency, and Verification of Supporting / Route Claims
- **Completeness:** Every asked figure and question has an explicit computed value in the written answer blocks, with consistent precision across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives.
- **Counts and intermediate metrics verified exactly:** 1,264 regular ASX sessions; 258 equities; 27,775 broker fills; 31 dual-listed CDIs (`cdi_ratio > 1`); 13 settled cash takeover exits; 7 splits/reverse consolidations (5 reverse consolidations + 2 splits); 60 monthly NAV statements; AUD 23.76M (`23.7575M`) quarterly 20.0% performance fees; 2,059 dividend events; 1,697 long FIFO tax-lot tranches; 92 GICS sector-ETF hedge windows; 92.71% long share disqualification rate (7.29% pass rate); AUD 0.000000M discrepancy vs independent fill-level FIFO replay; 1,775 `EX_DIV_ALLOC` short borrow rows; 71.00% (`71.0031%`) `AU_RESIDENT_SUPER` share of short dividend shares; 374 FY2027 target weights (114 Q1, 94 Q2, 112 Q3, 54 Q4).
- **All 6 valid routes and all hurried shortcuts / wrong approaches verified in code:**
  - Valid Route 1 (top-down monthly NAV bridge): derived 245.13 bps/q vs author 245.11 bps/q (0.02 bps nuance from denominator alignment; both inside 240.43 to 255.30 bps/q).
  - Valid Route 2 (daily-compounded geometric / capital-weighted): derived 251.18 bps/q and 247.55 bps/q vs author 251.18 and 247.55 (exact match).
  - Valid Route 3 (median / 20%-trimmed seasonal carry): derived AUD -1.0531M / -1.7520M (median) and AUD -1.0644M / -1.7724M (20%-trimmed) vs author exact match.
  - Valid Route 4 (AUD total-return replay): derived 477.18 bps (Q1) and 419.25 bps (Q3) vs author exact match; AUD price-return replay derived 478.01 bps (Q1), max spread 6.30 bps across quarters (Q2: 349.84 vs 343.54) vs author exact match.
  - Valid Route 5 (Ledoit-Wolf / 8-sector + ASX 200 factor model): derived 477.06 bps (Ledoit-Wolf, exact match) and 486.24 to 487.89 bps (factor specifications vs author 484.31 bps; all inside 463.96 to 492.66 bps/q).
  - Valid Route 6 (calendar-quarter deployed capital scaling): derived max absolute shift 0.4032 bps in Q3_2027 under prior-close quarterly deployed capital (0.4683 bps under all-1264 EOD quarterly deployed capital) vs author "within 0.40 bps" (minor rounding note: 0.4032 rounds to 0.40 at 2 decimals, though strictly > 0.4000; "within 0.41 bps" or "within 0.50 bps" is cleaner).
  - Step 1 hurried shortcuts: Base Capital 250M = 351.32 bps/q (Q4_2027 = +264.34 bps, all 4 quarters flip CLEAR); Monthly NAV return + 37.5 bps = 319.12 bps/q; Pre-cost signal archive = 361.16 bps/q; RBA FX without CDI ratios (ex-takeover, true deployed denom) = 426.97 bps/q. All reproduced exactly.
  - Step 2 hurried shortcuts: Cash-only dividends = AUD -0.0031M (Q1) and AUD +0.0066M (Q3), pushing Q3_2027 to +197.28 bps (wrong call Q2_2027, Q3_2027); stock-level weighted-average holding period (div-level, ex-hedge) = AUD -1.5841M (Q3). All reproduced exactly.
  - Step 3 hurried shortcuts: Historical 2022-2026 signal vol = 236.82 bps (Q1) and 214.49 bps (Q3), hitting 1.25x cap and pushing Q1_2027 to +235.97 bps (wrong call Q1_2027, Q2_2027, Q3_2027). Reproduced exactly.

### A.3 Factual Defect Found in Step 1.3 Prose (Monthly NAV Comprehensive P&L Tie-Out)
**Finding (`SOLUTION_WRONG` / prose-only `must_fix` in `submission.md`; zero impact on `prompt.txt`, `target.zip`, or any graded figure/call):**

Step 1.3 of `submission.md` states:
> "Verified bottom-up accounting closure across all 60 monthly statements in fund_admin_monthly_nav_2022_2026.csv (within AUD 0.06 across all 60 months, exact AUD 0.010000 under unrounded daily fee accrual; balance-sheet roll-forward error AUD 0.000000)"

Independent reconciliation of all 60 months in `fund_admin_monthly_nav_2022_2026.csv` (`work/test_reb_loan_r2.py`, `work/check_4months.py`, `work/solve_cent_mystery.py`) proves the rounding claim is **inverted**:

| Daily Financing & Fixed-Fee Accrual Convention | Max Raw Abs Error Across 60 Months | Mean Monthly Error | Months `|err| > 0.01` |
|---|---|---|---|
| **Cent-rounded** daily rebate, loan fee, and fixed fee (`round(reb, 2)`, `round(loan, 2)`, `AUD 14,880.95/session`) | **AUD 0.009745** (rounded: **AUD 0.010000**) | +AUD 0.000216 | 0/60 (56/60 `<= 0.005`; 4 perf-fee quarter-ends 0.0051 to 0.0097) |
| Unrounded daily rebate & loan fee + cent-rounded fixed fee (`AUD 14,880.95/session`) | **AUD 0.050970** (within AUD 0.06) | +AUD 0.000868 | 37/60 |
| Cent-rounded daily rebate & loan fee + **unrounded** fixed fee (`250M * 37.5 bps / 63 = AUD 14,880.952381/session`) | **AUD 0.059689** (within AUD 0.06) | -AUD 0.042903 | 55/60 |
| **All three daily accruals unrounded** (rebate, loan fee, and `AUD 14,880.952381/session` fixed fee) | **AUD 0.092576** (exceeds AUD 0.06; worst month `2024-05`) | -AUD 0.042251 | 54/60 |

Across all 40 non-quarter-end months, the empirical implied daily fixed management fee embedded in `fund_admin_monthly_nav_2022_2026.csv` has mean **AUD 14,880.949961/session** (median **AUD 14,880.949859/session**), confirming conclusively that the official monthly NAV ledger accrued **cent-rounded** daily financing and fixed management fees (`AUD 14,880.95/session`). Balance-sheet roll-forward error is confirmed at `AUD 0.000000` (`6e-8` float64 eps on `Closing = Opening + CompPnL + NetSubs - MITDist`, `0.00000000` on `Opening_m = Closing_{m-1}`).

Because an auditor running **unrounded** daily fee and financing accruals will obtain max residual `AUD 0.092576` (not `AUD 0.010000`, and not within `AUD 0.06`), the Step 1.3 parenthetical in `submission.md` must be corrected before upload. Because `cap_pnl_aud`, `alpha_cap`, `D_bar_1x`, `F_q_aud`, `sigma_q`, `R_net_q`, and the committed recommendation (`Q2_2027` only) are completely unaffected, and `prompt.txt` and `target.zip` require zero edits, this triggers the Gate A prose-fix carve-out (`Verdict: DETERMINISTIC`, `Disposition: FIX_NOW`).

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps
- **Committed recommendation:** Project **Q2_2027** as the sole FY2027 quarter clearing the contractual `+195.0 bps/quarter` performance-fee hurdle (`+219.47 bps`, +24.47 bps margin), while Q1_2027 (`+145.46 bps`), Q3_2027 (`+151.15 bps`), and Q4_2027 (`+175.54 bps`) fall below hurdle; geometrically compounded FY2027 return `+709.59 bps` (`+7.10%`).
- **Three independent deciding steps:**
  1. Reconciled 1.0x AUD capital-trading alpha (`247.87 bps/q`) and average daily deployed 1.0x equity capital (`AUD 358.73M`) vs unadjusted Base Capital / NAV / pre-cost signal / omitted CDI-FX-takeover reads.
  2. Contractual seasonal pure-AUD net dividend and franking carry (`Q1 -1.0435M`, `Q2 -0.8293M`, `Q3 -1.7419M`, `Q4 -0.2807M`) under ATO 45-clear-day FIFO lot compliance + sector-ETF hedge windows + `AU_RESIDENT_SUPER` lender-domicile manufactured franking vs cash-only or stock-average shortcuts.
  3. Approved FY2027 target-portfolio full 5-year equal-weighted 63-session active volatility (`Q1 478.31`, `Q2 349.84`, `Q3 422.60`, `Q4 450.70 bps/q`) vs historical sector-neutral realized/signal vol or short-window/EWMA estimators.

### B.2 Semantic Fork and Rival Table (24 Key Forks Selected from 40 Executed in Code)
All rows below were executed in `work/fork_battery.py` and `work/check_extra_forks_and_rule10.py`.

| # | Fork / Alternative | Source | Computed Graded Figures & Call (Q1 / Q2 / Q3 / Q4 bps) | Leaves Band? | Call Flips? | Pin (Quoted from Shipped Files) or Status | Conv. Class |
|---|---|---|---|---|---|---|---|
| 1 | Step 1: `mean_daily(t>=1) * 63` instead of `sum/20` | Choice point / You | `alpha=247.28`; `+144.97 / +218.80 / +150.59 / +175.02` -> **Q2_2027** | No | No | Valid route inside band `[240.43, 255.30]`; preserves call | Valid route |
| 2 | Step 1: Top-down monthly NAV bridge dual | Box valid route 1 | `alpha=245.13` (author 245.11); `+143.17 / +216.34 / +148.56 / +173.11` -> **Q2_2027** | No | No | Valid route inside band `[240.43, 255.30]`; preserves call | Valid route |
| 3 | Step 1: 20-qtr daily compounded / capital-weighted | Box valid route 2 | `alpha=251.18` / `247.55`; Q2 `+223.26` / `+219.11` -> **Q2_2027** | No | No | Valid route inside band `[240.43, 255.30]`; preserves call | Valid route |
| 4 | Step 1: 5-yr geom mean to 63d / dollar-weighted `*63` | Choice point | `alpha=245.31` / `244.26`; Q2 `+216.55` / `+215.34` -> **Q2_2027** | No | No | Valid route inside band `[240.43, 255.30]`; preserves call | Valid route |
| 5 | Step 1: `D_bar_1x` on all 1,264 EOD sessions vs 1,263 prior-close | Choice point / You | `D_bar=358.74M` (vs `358.73M`); shift `< 0.002 bps` -> **Q2_2027** | No | No | Valid route inside band `[347.97, 369.49]`; preserves call | Valid route |
| 6 | Step 1: Base Capital AUD 250.0M denominator | Box wrong approach 1 / Notes | `alpha=351.32`, `D=250.0`; `+221.40 / +326.27 / +229.08 / +264.34` -> **All 4** | Yes (`alpha`, `D_bar`) | **Yes** | Pinned out: `fund_admin_accounting_operations_memo_2026.docx` Sec 2 ("Daily 1.0x capital-trading return equals daily AUD capital P&L divided by prior-close deployed 1.0x equity capital") & `ima_fee_addendum_2026.pdf` Sec 3 (`D_bar_1x`). | Stated & Forced |
| 7 | Step 1: Monthly Fund Admin NAV return + 37.5 bps fixed fee | Box wrong approach 1 / Notes | `alpha=319.12`; `+205.05 / +300.94 / +218.59 / +238.78` -> **All 4** | Yes (`alpha`) | **Yes** | Pinned out: `ima_fee_addendum_2026.pdf` Sec 3 ("reconciled 5-year historical 1.0x quarterly AUD capital-trading alpha ... excluding dividends, franking, prime-broker financing, and management/performance fees"). Monthly NAV return mixes leverage (>1.4x NAV), financing, dividends, mfg franking, and perf fees. | Stated & Forced |
| 8 | Step 1: Pre-cost signal archive (`strategy_signal_archive`) | Notes | `alpha=361.16`; `+240.20 / +349.00 / +258.38 / +276.09` -> **All 4** | Yes (`alpha`) | **Yes** | Pinned out: `strategy_signal_archive_2022_2026.jsonl` is `paper_pre_cost_ret_1x` excluding brokerage/slippage/takeovers and fails 60-month Fund Admin NAV closure (`fund_admin_accounting_operations_memo_2026.docx` Sec 1-2). | Forced |
| 9 | Step 1: Omit 31 CDI ratios / omit 13 cash takeovers | Notes / Choice point | No-CDI (true dep, ex-tk) `alpha=426.97` (**All 4**); No-tk `alpha=228.10` (Q2 `+196.87`, OOB) | Yes (`alpha`) | Yes (no-CDI) / No (no-tk) | Pinned out: `fund_admin_accounting_operations_memo_2026.docx` Sec 2 ("dividing the primary-exchange home price by the CDI conversion ratio and multiplying by the daily RBA 16:00 AEST exchange rate"; takeover "total cash proceeds recognized directly inside equity capital-trading P&L") + breaks 60-month NAV closure by AUD 14.49M+. | Stated & Forced |
| 10 | Step 1: Omit 75% RITC GST (full 4.62 bps) or ex-GST (4.20 bps) | Choice point | Full GST `alpha=242.35`, Q2 `+213.16`; Ex-GST `alpha=249.71`, Q2 `+221.58` -> **Q2_2027** | No | No | Also ruled out by `fund_admin_accounting_operations_memo_2026.docx` Sec 2 ("effective net brokerage cost of 4.305 bps") and breaks NAV closure; even if tested, stays in band and preserves call. | Stated & Forced |
| 11 | Step 2: 5-yr median / 20%-trimmed seasonal carry | Box valid route 3 | Med: `Q1 -1.0531M`, `Q3 -1.7520M`; Trim20: `Q1 -1.0644M`, `Q3 -1.7724M` -> **Q2_2027** | No | No | Valid route inside both bands (`[-1.0748,-1.0122]`, `[-1.7942,-1.6897]`); preserves call | Valid route |
| 12 | Step 2: Trailing 3-yr (2024-2026) seasonal carry | Choice point | `Q1 -0.9717M`, `Q3 -1.7148M`; Q2 `+222.16` -> **Q2_2027** | Yes (`F_Q1`) | No | Pinned out: `ima_fee_addendum_2026.pdf` Sec 3 ("`F_q_aud` denotes the Fund's 5-year seasonal average contractual net dividend and franking carry for calendar quarter q"). | Stated |
| 13 | Step 2: Cash-only dividends (omit franking credits & mfg debits) | Box wrong approach 2 / Notes | `Q1 -0.0031M`, `Q3 +0.0066M`; `+169.71 / +246.00 / +197.28 / +182.92` -> **Q2, Q3** | Yes (`F_Q1`, `F_Q3`) | **Yes** | Pinned out: `ima_fee_addendum_2026.pdf` Sec 3 ("comprising long cash dividends plus statutory eligible franking credits less short cash dividend obligations and domiciled manufactured franking debits"), `fund_admin_accounting_operations_memo_2026.docx` Sec 3, `prime_broker_financing_agreement_2026.pdf` Sec 2. | Stated & Forced |
| 14 | Step 2: Ignore GICS sector-ETF delta-hedge windows / Stock-level avg holding period | Notes / Choice point | No-hedge: `Q1 -0.9203M`, `Q3 -1.5219M`; Stock-avg (div-wavg): `Q3 -1.5841M` -> **Q2_2027** | Yes (`F_Q1`, `F_Q3`) | No | Pinned out: `fund_admin_accounting_operations_memo_2026.docx` Sec 3 Table ("Qualification is assessed per individual FIFO lot tranche... Deduct every calendar day overlapping any documented GICS sector-ETF delta-hedge window"). | Stated |
| 15 | Step 2: 100% short mfg franking (ignore lender domicile) | Choice point | `Q1 -1.5581M`, `Q3 -2.6010M`; `+133.46 / +206.73 / +128.48 / +172.74` -> **Q2_2027** | Yes (`F_Q1`, `F_Q3`) | No | Pinned out: `prime_broker_financing_agreement_2026.pdf` Sec 2 ("AU_RESIDENT_SUPER... 30/70... Shares borrowed from tax-exempt offshore institutional lenders (classified as OFFSHORE_EXEMPT) incur zero manufactured franking credit charges") + breaks 60-month NAV closure. | Stated & Forced |
| 16 | Step 2: Strict `> 45` days vs `>= 45`; open lot on Dec 31 vs Dec 30 | Choice point | `>45`: Q1 `-1.0468M`, Q3 `-1.7419M`; Dec 31 vs Dec 30: **0 lots differ** -> **Q2_2027** | No | No | Both `>= 45` and `30 December 2026` are explicitly stated in `fund_admin_accounting_operations_memo_2026.docx` Sec 3 Table; neither moves any figure out of band or flips the call. | Stated |
| 17 | Step 3: AUD price return / AUD total return / log return | Box valid route 4 / Choice point | AUD px: `478.01 / 343.54 / 422.74 / 450.61`; AUD TR: `477.18 / 340.59 / 419.25 / 445.94`; Log: `478.13 / 349.98 / 422.86 / 450.97` -> **Q2_2027** | No | No | Valid routes explicitly licensed by `ima_fee_addendum_2026.pdf` Sec 3 ("in primary-exchange local currency or AUD-translated terms"); all inside bands and preserve call. | Stated / Valid route |
| 18 | Step 3: Ledoit-Wolf / OAS shrinkage / 8-sector+ASX200 / PCA-10 / NW lag-1 / GARCH(1,1) | Box valid route 5 / Choice point | LW/OAS: `477.06 / 352.16 / 422.31 / 453.89`; Fac: `486.24 / 349.29 / 433.06 / 457.42`; PCA10: `483.66 / 357.29 / 433.79 / 453.30`; GARCH: `477.92 / 349.72 / 419.36 / 450.81` -> **Q2_2027** | No | No | All valid covariance/volatility routes land inside Step 3 bands (`[463.96, 492.66]`, `[409.92, 435.28]`) and preserve Q2_2027 sole clearance. | Valid route |
| 19 | Step 3: Trailing 1-yr (2026), 2-yr (2025-26), 3-yr (2024-26) windows | Choice point (Pass 5 focus) | 1y: `Q1=502.85`, Q2 `+218.65`; 2y: `Q3=409.77`; 3y: `Q3=405.21`, Q2 `+217.75` -> **Q2_2027** | Yes (`sig_Q1` 1y; `sig_Q3` 2y/3y) | No | Pinned out verbatim in BOTH `ima_fee_addendum_2026.pdf` Sec 3 ("full five-year (2022-2026) equal-weighted historical 63-session quarterly 1.0x active return volatility") and `ic_year_end_minutes_2026_12.txt` Sec 2 ("across the full five-year (2022-2026) equal-weighted historical equity return record"). | Stated |
| 20 | Step 3: Short-HL EWMA (`lambda=0.94` HL~11d, `lambda=0.97` HL~23d; vs `lambda=0.99`) | Choice point (Pass 5 focus) | `lam=0.94`: `sig=(492.24, 391.17, 364.00, 381.95)`, R_net Q2 `+192.32`, Q4 `+213.89` -> **Q4_2027**; `lam=0.97`: Q2 `+192.51`, Q4 `+193.79` -> **NONE**; `lam=0.99` stays in band -> **Q2_2027** | Yes (`sig_Q3` for 0.94, 0.97) | **Yes** (`0.94`, `0.97`) | Pinned out verbatim in BOTH `ima_fee_addendum_2026.pdf` Sec 3 ("**full five-year (2022-2026) equal-weighted historical**") and `ic_year_end_minutes_2026_12.txt` Sec 2 ("**full five-year (2022-2026) equal-weighted historical equity return record**"). Exponentially decaying weights violate the explicit equal-weighted mandate rule. | Stated |
| 21 | Step 3: Non-overlapping 20-qtr realized std / Unadjusted for 7 splits | Choice point | Non-ov 20-qtr: `sig=(561.01, 342.24, 383.36, 519.27)` -> **Q2_2027**; Unadj splits: `sig=(686.97, 457.96, 478.86, 713.86)` -> **NONE** | Yes (`sig_Q1`, `sig_Q3`) | No (non-ov) / **Yes** (unadj) | Non-ov pinned out by `ima_fee_addendum_2026.pdf` Table 1 ("63 regular ASX sessions/quarter - Scaling basis for quarterly active volatility"); Unadj splits pinned out by `ima_fee_addendum_2026.pdf` Sec 3 ("split-adjusted constituent equity returns") and `fund_admin_accounting_operations_memo_2026.docx` Sec 2. | Stated |
| 22 | Step 3: Historical 2022-2026 signal vol (`strategy_signal_archive`) | Box wrong approach 2 / Notes | `sig=(236.82, 246.49, 214.49, 470.02)`; Q1 `+235.97`, Q2 `+243.44`, Q3 `+211.64` -> **Q1, Q2, Q3** | Yes (`sig_Q1`, `sig_Q3`) | **Yes** | Pinned out: `ima_fee_addendum_2026.pdf` Sec 3 & `ic_year_end_minutes_2026_12.txt` Sec 2 (transition from 2022-2026 sector-neutral positioning to ratified FY2027 target portfolios in `bennelong_fy2027_target_weights.csv`, which carry active Materials/Financials/Energy sector tilts in Q1 and Q3). | Stated |
| 23 | Combine: Include net prime-broker financing carry (+41.91 bps/q) in FY2027 return | Choice point | `+180.51 / +267.40 / +190.82 / +212.74` -> **Q2, Q4** | No (inputs same) | **Yes** | Pinned out verbatim: `ima_fee_addendum_2026.pdf` Sec 3 contractual formula `R_net_q = min(1.25, 400.0 / sigma_q) * (alpha_cap + (F_q_aud / D_bar_1x) * 10,000) - 37.5`, where `alpha_cap` explicitly excludes prime-broker financing. | Stated |
| 24 | Combine: Calendar-quarter deployed capital scaling / Own-quarter carry ratio | Box valid route 6 / Choice point | Seasonal qtr `D_bar`: max shift `-0.4032 bps` (Q3), `+145.16 / +219.68 / +150.75 / +175.63` -> **Q2_2027**; Own-qtr ratio: max carry shift `-0.51 bps` -> **Q2_2027** | No | No | Valid route; preserves Q2_2027 sole clearance with sub-0.5 bps impact. Also `ima_fee_addendum_2026.pdf` Sec 3 writes constant `D_bar_1x` in denominator. | Stated / Valid route |

**Fork Summary:** Zero unpinned answer-changing or band-breaching alternatives (`NO PIN FOUND` count = **0**). Every rival that flips the hurdle call or pushes a supplementary figure outside its band is explicitly closed by verbatim clauses in the governing documents and/or 60-month audited NAV closure.

### B.3 Convention Check (Specific Verification of Pass 5 Focus Items)
1. **Full 5-year (2022-2026) equal-weighted `sigma_q` pinning:** **STATED** (and cross-confirmed in two independent governing documents with zero contradiction).
   - `ima_fee_addendum_2026.pdf` Section 3: *"sigma_q denotes the full five-year (2022-2026) equal-weighted historical 63-session quarterly 1.0x active return volatility (bps/quarter) of the approved FY2027 target portfolio for quarter q, evaluated on split-adjusted constituent equity returns (in primary-exchange local currency or AUD-translated terms)."*
   - `ic_year_end_minutes_2026_12.txt` Section 2: *"FY2027 quarterly active risk projections are to be evaluated on these ratified quarterly target portfolios across the full five-year (2022-2026) equal-weighted historical equity return record."*
   - Together, these clauses cleanly shut down trailing 1y/2y/3y windows (which breached Step 3 bands) and short-half-life EWMA `lambda=0.94/0.97` (which flipped the hurdle call to Q4_2027 or NONE).
2. **Supplementary Q1b (`5-year average daily deployed 1.0x equity capital = AUD 358.73 million`) pinning:** **STATED** across prompt and governing documents with exact consistency:
   - `prompt.txt`: *"Back it up with a linked Excel workbook detailing the reconciled capital return baseline and average deployed equity capital, quarterly net dividend carry, forward active volatility path, and compounded annual return."*
   - `ima_fee_addendum_2026.pdf` Section 1 & Section 3: *"D_bar_1x denotes the Fund's 5-year mean daily deployed 1.0x equity capital (sum of absolute AUD equity market values divided by 2, in AUD millions)"*.
   - `fund_admin_accounting_operations_memo_2026.docx` Section 2: *"Daily deployed 1.0x equity capital is defined as half of total gross AUD equity market value at the close of each regular ASX session (sum of absolute end-of-day AUD equity market values divided by 2)."*
   - `ic_year_end_minutes_2026_12.txt` Section 4(c): *"historical 1.0x capital return baseline and average deployed equity capital"*.
   - Note: Prior-close deployed capital mean (`t=1..1263`, matching the denominator series of daily 1.0x capital returns) yields `AUD 358.7319M` (`AUD 358.73M`), while all-1,264 EOD sessions yield `AUD 358.7421M` (`AUD 358.74M`, +0.0029% diff), well within the +/-3% band (`AUD 347.97M to AUD 369.49M`) and shifting `R_net_q` by `< 0.002 bps`.
3. **No contradicting documents:** Searched both ways across all four governing documents plus the APRA distractor notice. Zero contradictions on any deciding parameter, window, denominator, tax rule, or formula.

### B.4 Prompt-Instruction Replay (Contract #7)
1. *"What quarterly volatility-targeted net excess returns should Bennelong Systematic Equities project across FY2027 for its flagship ASX market-neutral mandate, and which quarters will clear the contractual performance-fee hurdle?"* -> Literal solver applies the contractual formula in `ima_fee_addendum_2026.pdf` across Q1_2027..Q4_2027 and commits to the exact subset clearing `>= +195.0 bps/quarter` (`Q2_2027` only). Author follows literally.
2. *"Put the quarterly forecast table with uncertainty ranges in a CSV for the reporting feed and ship a reproducible Python script that builds it from the archive."* -> Literal solver builds a 5-row forecast CSV (4 quarters + compounded FY2027) with uncertainty ranges and a reproducible Python script reading from the archive. Author's deliverables match literally.
3. *"Back it up with a linked Excel workbook detailing the reconciled capital return baseline and average deployed equity capital, quarterly net dividend carry, forward active volatility path, and compounded annual return."* -> Every single graded component (Q1a capital return baseline, Q1b average deployed equity capital, Q2a/b quarterly net dividend carry, Q3a/b forward active volatility path, compounded annual return) is explicitly asked for in the prompt itself. Zero unasked graded items.

### B.5 Margin Analysis (Part B.7)
- Hurdle threshold: **`+195.0 bps/quarter` (inclusive)**.
- Baseline point margins:
  - **Q2_2027 (CLEAR):** `+219.47 bps` (**+24.47 bps** above hurdle).
  - **Q4_2027 (nearest FAIL):** `+175.54 bps` (**-19.46 bps** below hurdle).
  - **Q3_2027 (FAIL):** `+151.15 bps` (**-43.85 bps** below hurdle).
  - **Q1_2027 (FAIL):** `+145.46 bps` (**-49.54 bps** below hurdle).
- Full Cartesian grid across all 126 defensible valid-route combinations (7 Step 1 valid routes x 3 Step 2 valid routes x 6 Step 3 valid routes):
  - **Q2_2027:** `[+212.55, +230.94]` bps (spread 18.39 bps; worst-case gap above hurdle `+17.55 bps`, **0/126 flips**, gap/spread = 0.95x).
  - **Q4_2027:** `[+169.14, +181.56]` bps (spread 12.42 bps; worst-case gap below hurdle `-13.44 bps`, **0/126 flips**, gap/spread = 1.08x).
  - **Q3_2027:** `[+142.47, +155.82]` bps (spread 13.35 bps; worst-case gap `-39.18 bps`, **0/126 flips**, gap/spread = 2.94x).
  - **Q1_2027:** `[+139.03, +148.72]` bps (spread 9.69 bps; worst-case gap `-46.28 bps`, **0/126 flips**, gap/spread = 4.78x).
- Even under **simultaneous worst-case +/-3% corners across all three pillars simultaneously**, Q2_2027 remains `>= +202.96 bps` (+7.96 bps above hurdle) and Q4_2027 remains `<= +189.15 bps` (-5.85 bps below hurdle).
- **Status:** **PASS** (zero defensible variants cross `+195.0 bps`). Per Holistic Audit v6 Part B.7, because worst-case joint gap is less than 2x the worst-case joint spread on Q2_2027 (0.95x) and Q4_2027 (1.08x), this is recorded as an informational **thin-relative-to-2x-joint-spread note** under Improve (not a determinism failure, because every variant stays cleanly on the same side of the hurdle).

### B.6 Reproducibility, Data Anomalies, and Giveaways (Part B.9 to B.11)
- **Reproducibility (Part B.9):** PASS. All computations in Steps 1, 2, 3, and Combine (including the deterministic methodology-sensitivity uncertainty ranges) are closed-form algebraic, accounting, and sample-covariance operations with zero random sampling or seed sensitivity.
- **Data anomalies (Part B.10):** PASS. Checked all 18 files: zero duplicate primary keys in prices, holdings, fills, dividends, RBA FX, or target weights; zero non-positive prices or fill shares; zero NaNs in any load-bearing numeric or key column; zero overlapping GICS sector-ETF delta-hedge windows within the same sector; single open long tax lot (`LOT-2026-51696`, `INF`, ex-date `2026-12-01`, acq `2026-11-25`) has an explicit evaluation policy (`2026-12-30` in `fund_admin_accounting_operations_memo_2026.docx` Table, and yields 13 clear days < 45 whether evaluated on Dec 30 or Dec 31); zero splits coinciding with ex-dividend dates.
- **Giveaways and Gate B vocabulary sweep (Part B.11):** PASS. Full-text and XML sweep across all 18 shipped input files confirmed zero giveaways (only coincidental price/dividend digits matching `0.2807` in an unrelated fill price `30.28074` and unrelated JSONL text) and confirmed every distinctive term in Final Recommendation appears in the shipped inputs (note `sector-neutral` wraps across a PDF line break in `ima_fee_addendum_2026.pdf`).

---

## Gates A to E Summary
- **Gate A (Solution correctness given shipped files):** **PASS WITH PROSE CARVE-OUT (`SOLUTION_WRONG` prose defect in Step 1.3 only).** Every deciding figure, main recommendation, all six supplementary answers, all 16 archive counts, all 6 valid routes, and all hurried shortcuts reproduce accurately from the shipped files. One non-load-bearing prose clause in Step 1.3 (`exact AUD 0.010000 under unrounded daily fee accrual`) is factually inverted: `AUD 0.010000` (max raw `AUD 0.009745`) is achieved under **cent-rounded** daily financing and fixed management fee accruals (`round(rebate, 2)`, `round(loan_fee, 2)`, `AUD 14,880.95/session`), whereas fully unrounded daily fee and financing accruals yield max residual `AUD 0.092576` (and unrounded fixed fee with cent-rounded financing yields `AUD 0.059689`). Zero impact on `prompt.txt`, `target.zip`, or any graded figure.
- **Gate B (Every decisive fact present in shipped files):** **PASS.** All contractual parameters, accounting formulas, statutory ATO 45-clear-day rules, prime-broker lender-domicile terms, full 5-year equal-weighted `sigma_q` rule, and `D_bar_1x` definition are explicitly stated in shipped files, with zero contradictions, zero missing vocabulary, and zero giveaways.
- **Gate C (Uniquely forced, zero defensible alternatives):** **PASS.** Across 40 forks run in code, every defensible route lands inside all six bands and preserves `Q2_2027` as the sole clearing quarter; every answer-changing or band-breaching rival is explicitly ruled out by verbatim document pins and/or 60-month NAV closure.
- **Gate D (Analytical hardness, not semantics):** **PASS.** All three independent steps require genuine domain analysis (multi-ledger accounting closure, statutory FIFO tax-lot and lender-domicile replay, forward target-portfolio sector-tilt risk replay) with zero semantic traps or conflicting stakeholder objectives.
- **Gate E (Unambiguous prompt on decision and scope, open on method):** **PASS.** Prompt explicitly requests the quarterly forecast, hurdle-clearance call, CSV with uncertainty ranges, reproducible Python script, and linked Excel workbook naming every graded quantity (including `average deployed equity capital`), while leaving methodology open.

---

## Fix (Required Must-Fix and Optional Polish)
1. **MUST-FIX (`submission.md` Step 1.3 prose only; DO NOT edit `prompt.txt` or `target.zip`):**
   - Replace the inverted clause in Independent Step 1, bullet 3:
     - Current: `(within AUD 0.06 across all 60 months, exact AUD 0.010000 under unrounded daily fee accrual; balance-sheet roll-forward error AUD 0.000000)`
     - Corrected: `(within AUD 0.01 across all 60 months [max raw residual AUD 0.009745, rounded AUD 0.010000] under cent-rounded daily financing and AUD 14,880.95 fixed-fee accruals, within AUD 0.06 [AUD 0.050970] if daily financing is unrounded with AUD 14,880.95 fixed fee, and within AUD 0.10 [AUD 0.092576] if all three daily accruals are left unrounded; balance-sheet roll-forward error AUD 0.000000)`
2. **Optional minor polish (`submission.md` Combine bullet 3 and Valid Route 6 only):**
   - Change `"within 0.40 bps using quarterly deployed capital"` / `"at most 0.40 bps/quarter"` to `"within 0.41 bps/quarter"` (exact Q3_2027 shift is `-0.4032 bps` under prior-close quarterly deployed capital, or `-0.4683 bps` under all-1264 EOD quarterly deployed capital).
3. **Informational Improve Note (no edit required):**
   - Worst-case joint margin across all 126 valid-route combinations is clean with zero crossings (`+17.55 bps` above hurdle on Q2_2027, `-13.44 bps` below hurdle on Q4_2027), though gap-to-spread ratios on Q2_2027 (0.95x) and Q4_2027 (1.08x) sit below 2.0x under full joint worst-case combination.

---

Verdict: DETERMINISTIC
Disposition: FIX_NOW
