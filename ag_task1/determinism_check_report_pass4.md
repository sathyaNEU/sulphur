# Holistic Audit v6 (Determinism Mode, Pass 4): ag_task1

## Audit Provenance and Isolation

- Workspace: `/tmp/holistic-ag_task1-determinism-cmo2g0hq` (created via `python3 .claude/skills/determinism-check/holistic.py ag_task1 --mode determinism`)
- Client audit specification: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` plus house supplement Gates A to E of `guidelines/determinism_judge_system_prompt.md` and Determinism Rules 1 to 10.
- Isolation: Audited strictly from the staged workspace (`audit_prompt.md`, `manifest.json`, and the 18 input files under `inputs/`). No internal build files (`DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `golden.zip`, earlier reports, or any other task) were read. All computations ran under `python3 -I` in `work/`.
- Manifest MD5 hashes (`manifest.json`):
  - `prompt.txt`: `2e3f56696ea9cb71236db488ebda64b6`
  - `target.zip`: `7394c3b6330dcaf1dcf81ab8754c3ca4`
  - `submission.md`: `0a48065627d694bd0b77d0ef13388be1`

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (3 numbered items, 6 sub-items), Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes, 2 tempting wrong approaches) all supply explicit computed figures.
2. **Inputs belong to this task:** PASS. All 18 files match Bennelong Systematic Equities Pty Ltd / Bennelong ASX Market-Neutral Fund (Sydney NSW, AUD 250.0 million Base Capital, 2022 to 2026 track record of 1,264 regular ASX sessions and 60 monthly audited NAV statements, 258 equities, 27,775 broker fills, 374 FY2027 target weights, and 3 out-of-scope market files named in `ic_year_end_minutes_2026_12.txt`).
3. **Giveaways (Part B.11):** PASS. Full-text search across all 18 files (including PDF text, DOCX XML, CSV, JSONL) returned zero hits for any deciding answer value (`247.87`, `123.93`, `1.0435`, `1.7419`, `478.31`, `422.60`, `349.84`, `450.70`, `219.47`, `709.59`, `sole FY2027`).
4. **Gate B action vocabulary check:** PASS. Every distinctive term in Final Recommendation (`Q1_2027` through `Q4_2027`, `Bennelong ASX Market-Neutral Fund`, `performance-fee hurdle`, `Base Capital`, `franking`, `active volatility`, and `sector-neutral` [wrapped across lines in `ima_fee_addendum_2026.pdf`]) appears verbatim in the shipped governing documents.

---

## Rules 8, 9, and 10 Audit (2026-12-17 Guardrails)

- **Rule 8 (Zero template closeout in answer blocks):** PASS. Zero hits for F1/F2/F3 closed-archive checklists, drop-one lattices, Cartesian method grids, or `0/N` flip boilerplate in any answer field.
- **Rule 9 (Zero planted model-selection contests):** PASS. Full sweep across all 5 governing documents (`ic_year_end_minutes_2026_12.txt`, `fund_admin_accounting_operations_memo_2026.docx`, `ima_fee_addendum_2026.pdf`, `prime_broker_financing_agreement_2026.pdf`, `apra_superannuation_benchmark_notice_2026.pdf`) and all answer blocks returned zero hits for `RMSE`, `MAPE`, `Brier`, `deviance`, `BIC`, `AIC`, `cross-validation`, `holdout`, `out-of-sample`, `diagnostic test`, or `winning model`.
- **Rule 10 (Real-world mirroring and mixed step kinds):** PASS.
  - **Unified real-world operational ledger (not Gen-2 disjoint streams or random toy grids):**
    - Exact share conservation across all 302,060 stock-days (`0` mismatches reconciling `asx_daily_holdings_2022_2026.parquet` against `asx_broker_fills_2022_2026.csv`, 7 `STOCK_SPLIT` / `REVERSE_CONSOLIDATION` events, and 13 `CASH_TAKEOVER_EXIT` events).
    - Exact `AUD 0.000000 million` agreement across all 4 quarters between independent split-aware FIFO replay of `asx_broker_fills_2022_2026.csv` (1,697 tranches) and `ato_fifo_tax_lots_2022_2026.csv` (1,697 rows).
    - Exact `0`-share discrepancy across all 902 short ex-dividend events between cum-dividend close short holdings and `prime_broker_stock_loan_2022_2026.csv` (`borrow_event_type = EX_DIV_ALLOC`, 1,775 rows).
    - Exact `AUD 0.000000` balance-sheet roll-forward identity and `AUD 0.050970` max monthly comprehensive P&L tie-out (~0.0000008% of monthly P&L) across all 60 audited monthly statements in `fund_admin_monthly_nav_2022_2026.csv`.
    - Realistic empirical market structure: RBA cash rate tracks the 2022 to 2026 cycle (`0.10% -> 4.35% -> 3.60%`); FX rates sit in realistic bands (`AUD/USD 1.34-1.66`, `AUD/GBP 1.72-2.08`, `AUD/NZD 0.88-0.97`); 258 equities have annualized volatility `30.3% to 45.2%` (median `37.3%`), within-sector pairwise correlation `0.378` vs across-sector `0.136`, realistic Australian franking tiers (`100%`, `90%`, `80%`, `75%`, `50%`, `0%`), and zero round-grid arrays (`225,190 / 302,060` unique prices, `27,682 / 27,775` unique fill prices, `358 / 374` unique target weights).
  - **Mixed step kinds and strict cross-step independence:**
    - `Independent step 1`: Cross-currency / CDI / GST RITC / corporate-action accounting reconciliation (`alpha_cap`, `D_bar_1x`). Zero pure model-choice step.
    - `Independent step 2`: Statutory ITAA 1997 s.207-145 / former s.160APHO 45-clear-day FIFO compliance and prime-broker lender domicile aggregation (`F_q_aud` in pure AUD millions/quarter). Strictly independent of Step 1's `D_bar_1x` and `alpha_cap`, and of Step 3's target weights.
    - `Independent step 3`: Forward regime-shift target-portfolio active risk pricing under newly approved FY2027 sector tilts (`sigma_q`). Strictly independent of Step 1's holdings/fills/NAV reconciliation and Step 2's tax-lot/domicile carry.
    - `Combine`: Contractual algebraic volatility-targeting formula in `ima_fee_addendum_2026.pdf` Section 3.

---

## Part A: Solution Correctness (Derived Independently Before Comparison)

### 1. Deciding Figures Reconciliation

| Item | Prompt / Answer Field | Independently Derived Value | Author Value | Status |
|---|---|---|---|---|
| Main recommendation | Sole FY2027 quarter clearing `+195.0 bps/q` hurdle | `Q2_2027` only | `Q2_2027` only | AGREE |
| Step 1 / Supp Q1a | 5-year 1.0x quarterly AUD capital-trading alpha (`alpha_cap`, `sum(r_t)/20`) | `247.8663 bps/q` | `247.87 bps/q` (band `240.43 to 255.30`) | AGREE |
| Step 1 / Supp Q1b | 5-year 1.0x-equivalent capital P&L on Base Capital (`sum(r_t)*250M`, additive) | `AUD 123.9332M` | `AUD 123.93M` (band `120.22 to 127.65`) | AGREE (pin gap in Part B) |
| Step 1 support | 5-year mean daily deployed 1.0x equity capital (`D_bar_1x`, 1,263 prior closes) | `AUD 358.7319M` (1,264 closes: `358.7421M`) | `AUD 358.73M` | AGREE |
| Step 1 support | Total historical quarterly 20% performance fees | `AUD 23.7575M` | `AUD 23.76M` | AGREE |
| Step 1 support | 60-month NAV balance-sheet roll-forward max error | `AUD 0.000000` (`5.96e-8`) | `AUD 0.000000` | AGREE |
| Step 1 support | 60-month NAV monthly comprehensive P&L max tie-out error | `AUD 0.050970` (`14880.95/day`; 37/60 months > `0.01`; `0.092576` with `250e6*0.00375/63`) | `AUD 0.010000` | MINOR AUTHOR PROSE ERROR (non-deciding) |
| Step 2 / Supp Q2a | Q1_2027 seasonal pure-AUD net dividend and franking carry | `AUD -1.043535M/q` | `AUD -1.0435M/q` (band `-1.0748 to -1.0122`) | AGREE |
| Step 2 | Q2_2027 seasonal pure-AUD net dividend and franking carry | `AUD -0.829273M/q` | `AUD -0.8293M/q` | AGREE |
| Step 2 / Supp Q2b | Q3_2027 seasonal pure-AUD net dividend and franking carry | `AUD -1.741928M/q` | `AUD -1.7419M/q` (band `-1.7942 to -1.6897`) | AGREE |
| Step 2 | Q4_2027 seasonal pure-AUD net dividend and franking carry | `AUD -0.280714M/q` | `AUD -0.2807M/q` | AGREE |
| Step 2 support | Long share disqualification / pass rate; AU_RESIDENT_SUPER short share | `92.7144%` / `7.2856%`; `71.0031%` | `92.71%` / `7.29%`; `71.00%` | AGREE |
| Step 2 support | Split-aware broker-fill FIFO replay vs `ato_fifo_tax_lots_2022_2026.csv` | `1,697` tranches, max diff `AUD 0.000000M` | `AUD 0.000000M` | AGREE |
| Step 3 / Supp Q3a | Q1_2027 target-portfolio 63-session 1.0x active volatility (5y home price ret) | `478.3086 bps/q` (AUD price ret `478.01`) | `478.31 bps/q` (band `463.96 to 492.66`) | AGREE (lookback pin gap in Part B) |
| Step 3 | Q2_2027 target-portfolio 63-session 1.0x active volatility (5y home price ret) | `349.8407 bps/q` (AUD price ret `343.54`, diff `6.30 bps`) | `349.84 bps/q` | AGREE (AUD note in Part B) |
| Step 3 / Supp Q3b | Q3_2027 target-portfolio 63-session 1.0x active volatility (5y home price ret) | `422.6000 bps/q` (AUD price ret `422.74`) | `422.60 bps/q` (band `409.92 to 435.28`) | AGREE (lookback pin gap in Part B) |
| Step 3 | Q4_2027 target-portfolio 63-session 1.0x active volatility (5y home price ret) | `450.7000 bps/q` (AUD price ret `450.61`) | `450.70 bps/q` | AGREE |
| Combine | Quarterly exposure multiples (`min(1.25, 400 / sigma_q)`) | `0.8363x, 1.1434x, 0.9465x, 0.8875x` | `0.8363x, 1.1434x, 0.9465x, 0.8875x` | AGREE |
| Combine | Carry in 1.0x bps over `D_bar_1x = 358.73M` | `-29.09, -23.12, -48.56, -7.83 bps` | `-29.09, -23.12, -48.56, -7.83 bps` | AGREE |
| Combine | Projected `R_net_q` (Q1, Q2, Q3, Q4) | `+145.46, +219.47, +151.15, +175.54 bps` | `+145.46, +219.47, +151.15, +175.54 bps` | AGREE |
| Combine | Compounded full-year FY2027 net excess return | `+709.59 bps (+7.10%)` | `+709.59 bps (+7.10%)` | AGREE |

### 2. Verification of Author's Claimed Valid Routes and Hurried Shortcuts (Part A.6)

Every single valid-route and shortcut figure in Step-by-Step and Alternatives was recomputed in code:
- Top-down monthly NAV bridge accounting dual: `245.1132 bps/q` (`AUD 122.56M` vs author's `245.11 bps/q`, `AUD 122.55M` [0.01M rounding diff]). AGREE.
- Geometric 20-quarter mean (`251.1821 bps/q`) and quarterly capital-weighted (`247.5513 bps/q`). AGREE (`251.18` and `247.55`).
- Step 1 hurried shortcuts: levered capital P&L over 250M Base Capital (`351.3238 bps/q`, Q4 `+264.34 bps` when carry is also divided by 250M, all 4 quarters clear), monthly NAV return + 37.5 bps (`319.1183 bps/q`), pre-cost signal archive (`361.1555 bps/q`), RBA FX without CDI ratios and omitting takeovers divided by AUD deployed capital (`426.9688 bps/q`). ALL AGREE.
- Step 2 valid routes and shortcuts: median (`-1.0531M` Q1, `-1.7520M` Q3), 20%-trimmed mean (`-1.0644M` Q1, `-1.7724M` Q3), cash-only dividends (`-0.0031M` Q1, `+0.0066M` Q3, yielding `+197.28 bps` in Q3 and wrong call `Q2_2027, Q3_2027`), per-dividend share-weighted average holding period without hedge deductions (`-1.5841M` Q3). ALL AGREE.
- Step 3 valid routes and shortcuts: AUD price-return replay (`478.01` Q1, max spread `6.30 bps` at Q2 `343.54`), AUD total-return replay (`477.18` Q1, `419.25` Q3), Ledoit-Wolf shrinkage (`477.06` Q1), 8-sector + ASX200 factor model (`485.47` on 195 stocks / `485.28` on 258 stocks vs author `484.31`, all well inside band), historical signal archive seasonal vol (`236.82` Q1, `214.49` Q3, yielding `+235.97 bps` in Q1 and wrong call `Q1_2027, Q2_2027, Q3_2027`), GBDT squared-return model on historical fund returns (`317.62 bps` vs author `316.56 bps`, same ~317 bps ballpark). ALL AGREE.
- Combine calendar-quarter deployed-capital scaling: max shift `0.4032 bps` (author: `within 0.40 bps`). AGREE.
- **Part A.6 defect noted:** Step 1.3 and Alternatives Wrong Approach #1 state `max monthly comprehensive P&L tie-out error AUD 0.010000`. Recomputing from the shipped archive gives **`AUD 0.050970`** (`2022-08`) with the IMA's `AUD 14,880.95/session` fixed fee (37 of 60 months exceed `AUD 0.01`, cumulative 5-year residual `AUD +0.0521`), and `AUD 0.092576` with unrounded `250e6 * 0.00375 / 63`. This does not affect any graded figure or call, but the stated tie-out tolerance in prose should be corrected to `AUD 0.06` (or `AUD 0.051`).

---

## Part B: Determinism Audit

### 1. Committed Answer and Deciding Steps

- **Committed recommendation:** `Q2_2027` is the sole FY2027 quarter clearing the `+195.0 bps/quarter` inclusive contractual performance-fee hurdle (`+219.47 bps`, margin `+24.47 bps`; Q1 `+145.46`, Q3 `+151.15`, Q4 `+175.54`, compounded FY2027 `+709.59 bps`).
- **Deciding steps:**
  1. Step 1: 5-year 1.0x capital-trading alpha (`247.87 bps/q`), 5-year 1.0x-equivalent Base Capital P&L (`AUD 123.93M`), and `D_bar_1x` (`AUD 358.73M`).
  2. Step 2: Seasonal pure-AUD net dividend and franking carry (`Q1 -1.0435M`, `Q2 -0.8293M`, `Q3 -1.7419M`, `Q4 -0.2807M`).
  3. Step 3: Approved FY2027 target-portfolio 63-session quarterly 1.0x active volatility (`Q1 478.31`, `Q2 349.84`, `Q3 422.60`, `Q4 450.70 bps/q`).
  4. Combine: Contractual vol-targeted formula `R_net_q = min(1.25, 400.0 / sigma_q) * (alpha_cap + (F_q_aud / D_bar_1x) * 10,000) - 37.5`.

### 2. Semantic Fork Table (20 Coded Alternatives Across Steps 1, 2, 3, and Combine)

| # | Step | Alternative Reading / Method | Source | Coded Figure (vs Author Band) | Call (`R_net_Q2`, `R_net_Q4`) | Leaves Band? | Flips Call? | Pin Status (Quoted Pin or NO PIN FOUND) | Class |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Step 1 | Mean daily `ret_1x * 63` (instead of `sum/20`, 63.15/q) | Choice point | `247.28 bps/q`; `AUD 123.64M` (bands `240.43-255.30`, `120.22-127.65`) | `Q2_2027` (`+218.80`, `+175.02`) | No | No | Valid route inside band | Valid |
| 2 | Step 1 | Top-down monthly NAV bridge accounting dual | Box valid #1 | `245.11 bps/q`; `AUD 122.56M` | `Q2_2027` (`+216.32`, `+173.10`) | No | No | Valid route inside band | Valid |
| 3 | Step 1 | Geometric 20-quarter mean / quarterly capital-weighted / same-day `dep_1x` | Box valid #2 / Choice point | `251.18` / `247.55` / `246.04 bps/q` | `Q2_2027` (`+223.26` / `+219.11` / `+217.38`) | No | No | Valid routes inside band | Valid |
| 4 | Step 1 | Levered cap P&L over 250M Base Capital / Monthly NAV + 37.5 / Pre-cost signal archive | Box wrong #1 / Notes | `351.32` / `319.12` / `361.16 bps/q` | All 4 clear (`Q1-Q4`) | Yes | Yes | PINNED: `fund_admin_accounting_operations_memo_2026.docx` Sec. 2 ("Daily 1.0x capital-trading return equals daily AUD capital P&L divided by prior-close deployed 1.0x equity capital") and 60-month NAV closure (`AUD 0.051` error) | Stated + Forced |
| 5 | Step 1 | Omit 13 cash takeover exits or omit GST 75% RITC / brokerage | Choice point | `228.10 bps/q` (no takeovers); `242.34` (no RITC, in band); `323.35` (no brok) | `Q2_2027` (`+196.87`) / All 4 (no brok) | Yes (no tk / no brok) | Yes (no brok) | PINNED: `fund_admin_accounting_operations_memo_2026.docx` Sec. 2 ("total cash proceeds recognized directly inside equity capital-trading P&L"; "effective net brokerage cost of 4.305 bps") + 60-month NAV closure | Stated + Forced |
| 6 | Step 1b | **5-year compounded Base Capital P&L `(prod(1+r_t)-1)*250M` instead of simple additive `sum(r_t)*250M`** | **You / Choice point** | **`AUD 156.39M`** (author band `120.22 to 127.65M`, **+26.2% outside**) | `Q2_2027` (unchanged) | **YES (Supp Q1b)** | No | **NO PIN FOUND**: `prompt.txt` does not ask for 5-year Base Capital dollar P&L at all, and `ima_fee_addendum_2026.pdf` Table 1 only states "Fixed fee base and 5-year 1.0x P&L reference" without pinning simple additive vs 5-year compounded basis | **Unstated** |
| 7 | Step 2 | Median or 20%-trimmed 5-year seasonal pure-AUD carry | Box valid #3 | Median `Q1 -1.0531M, Q3 -1.7520M`; Trim `Q1 -1.0644M, Q3 -1.7724M` | `Q2_2027` (`+218.34` / `+220.05`) | No | No | Valid routes inside bands (`-1.0748 to -1.0122`, `-1.7942 to -1.6897`) | Valid |
| 8 | Step 2 | Cash-only dividends (ignore 45-day franking and AU_RESIDENT_SUPER debits) | Box wrong #2 / Notes | `Q1 -0.0031M, Q3 +0.0066M` | **`Q2_2027, Q3_2027`** (`Q3 +197.28`) | Yes | Yes | PINNED: `ima_fee_addendum_2026.pdf` Sec. 3 ("comprising long cash dividends plus statutory eligible franking credits less short cash dividend obligations and domiciled manufactured franking debits"), Memo Sec. 3 table, PB Agreement Sec. 2 | Stated |
| 9 | Step 2 | Omit 92 GICS sector-ETF hedge windows from 45-day rule | Choice point | `Q1 -0.9203M, Q3 -1.5219M` | `Q2_2027` (`+220.57`, `+177.15`) | Yes | No | PINNED: `fund_admin_accounting_operations_memo_2026.docx` Sec. 3 table ("Deduct every calendar day overlapping any documented GICS sector-ETF delta-hedge window") | Stated |
| 10 | Step 2 | 45-day boundary tweaks (`>45`, `excl_end_always`, `incl_both_bounds`, `no_ex45_cap`, `ex-45` lower cap) | Choice point | `Q1 -1.0505M to -1.0273M`; `Q3 -1.7545M to -1.7300M` | `Q2_2027` (all) | No | No | All 5 boundary perturbations remain inside Step 2 bands AND literal rules are stated explicitly in Memo Sec. 3 table | Stated |
| 11 | Step 2 | Pay-date quarter assignment (355 long / 400 short cross-quarter events) or LIFO replay | Choice point | Pay-date `Q1 -0.3865M, Q3 -1.7374M`; LIFO `Q1 -0.9661M, Q3 -1.5306M` | `Q2_2027` (both) | Yes | No | PINNED: Memo Sec. 3 ("Cash dividends accrue into Fund NAV on the ex-dividend date"; "First-In, First-Out (FIFO) tax-lot compliance sub-ledger") + PB Agreement Sec. 2 ("on ex-date") + 60-month NAV closure | Stated + Forced |
| 12 | Step 2 | Exclude 86 `is_special = True` dividends | Choice point | `Q1 -0.8589M, Q3 -1.6832M` | `Q2_2027` (`+216.84`, `+176.00`) | Yes | No | PINNED: Memo Sec. 3 ("declared ASX dividends"), PB Agreement Sec. 1 ("100.0% of declared AUD cash dividend per share"); all 86 special dividends are included in `ato_fifo_tax_lots`, `prime_broker_stock_loan`, and 60-month NAV closure | Stated + Forced |
| 13 | Step 3 | 5y AUD split-adj price ret / 5y AUD total ret / 5y log ret / 5y Ledoit-Wolf / 5y 8-sector+ASX200 factor / 5y GARCH(1,1) / 5y cal-qtr seasonal / 5y EWMA HL 63d-252d / MAD vol | Box valid #4, #5 / Choice point | `Q1 476.74 to 491.71`; `Q3 410.22 to 432.25` (bands `463.96-492.66`, `409.92-435.28`) | `Q2_2027` (`R_Q2 +204.65 to +226.45`, `R_Q4 +173.16 to +180.26`) | No | No | Valid routes inside Step 3 bands (note: AUD price ret shifts `sigma_Q2` from `349.84` to `343.54`, `R_Q2` from `+219.47` to `+224.19`, still inside uncertainty range `+212.10 to +232.62`) | Valid |
| 14 | Step 3 | **Trailing 1-year (2026, n=253) target-portfolio volatility (Home / AUD)** | **You / Choice point** | **`Q1 502.85 / 501.48 bps`** (band `463.96-492.66`, **+10.2 bps outside**); `Q3 425.70 / 425.89` | `Q2_2027` (`+218.65`, `+172.34`) | **YES (Supp Q3a)** | No | **NO PIN FOUND**: `ima_fee_addendum_2026.pdf` Sec. 1 and Sec. 3 anchor `alpha_cap`, `F_q_aud`, and `D_bar_1x` explicitly to "5-year", but omit "5-year" from `sigma_q`; trailing 252-day covariance is standard institutional equity risk practice and is unbiased under homoskedastic returns | **Unstated** |
| 15 | Step 3 | **Trailing 3-year (2024-2026, n=760) target-portfolio volatility (Home / AUD)** | **You / Choice point** | `Q1 475.98 / 475.26`; **`Q3 405.21 / 405.57 bps`** (band `409.92-435.28`, **-4.7 bps outside**) | `Q2_2027` (`+217.75`, `+172.54`) | **YES (Supp Q3b)** | No | **NO PIN FOUND**: Same omission in `ima_fee_addendum_2026.pdf` Sec. 1 and Sec. 3; trailing 3-year lookback is standard institutional practice and unbiased under homoskedasticity | **Unstated** |
| 16 | Step 3 | **RiskMetrics EWMA (`lambda = 0.94`, HL=11d) on full 5y target-portfolio returns (zero-mean / demeaned)** | **You / Choice point** | Zero-mean `Q1 492.41, Q2 440.57, Q3 364.53, Q4 401.43`; Demeaned `Q1 477.03, Q2 378.73, Q3 351.90, Q4 369.11` | **FLIPS CALL:** **`Q4_2027`** (`Q2 +166.55, Q4 +201.69`) or **`Q2+Q4`** (`Q2 +199.87, Q4 +222.63`) | **YES (Q3)** | **YES** | **WEAK / PARTIAL PIN (needs explicit IMA pin):** Engle ARCH(5) LM `p = 0.10 to 0.85` and GARCH(1,1) `alpha = 0.000` show zero vol clustering (Dec 2026 Q2 5-day +90 bps streak + calm Q4 last 21d `333.90 bps` is noise), and 11d IGARCH is non-mean-reverting for 1-to-4-quarter horizons; yet IMA Sec. 3 does not specify equal-weighted unconditional 5-year vol | **Unstated** |
| 17 | Step 3 | **RiskMetrics monthly EWMA (`lambda = 0.97`, HL=23d) on full 5y target-portfolio returns (zero-mean / demeaned)** | **You / Choice point** | Zero-mean `Q1 493.62, Q2 404.32, Q3 391.52, Q4 423.56`; Demeaned `Q1 484.94, Q2 384.86, Q3 385.90, Q4 409.32` | **FLIPS CALL:** **`NONE`** (`Q2 +184.85, Q4 +189.19`) or **`Q2+Q4`** (`Q2 +196.09, Q4 +197.08`) | **YES (Q1, Q3)** | **YES** | **WEAK / PARTIAL PIN (needs explicit IMA pin):** Same homoskedasticity / IGARCH argument as #16, while IMA Sec. 3 omits equal-weighted 5-year specification | **Unstated** |
| 18 | Step 3 | Non-overlapping 20-quarter realized return std (`sum` / `comp`) | Choice point | `Q1 551.48 / 561.01`, `Q3 379.84 / 383.36` | `Q2_2027` (`+224.53`, `+147.98`) | Yes | No | PINNED: `ima_fee_addendum_2026.pdf` Table 1 ("Quarterly Session Convention: 63 regular ASX sessions/quarter | Scaling basis for quarterly active volatility") plus n=20 small-sample SE (~16%) when daily `ac1` is `-0.029 to +0.007` | Stated + Standard practice |
| 19 | Step 3 | Historical 2022-2026 signal archive seasonal vol or unadjusted prices (forgetting 7 splits) | Box wrong #2 / Choice point | Signal `Q1 236.82, Q3 214.49`; No-splits `Q1 686.97, Q3 478.86` | **`Q1, Q2, Q3`** (`Q1 +235.97`) / **`NONE`** (no-splits) | Yes | Yes | PINNED: `ic_year_end_minutes_2026_12.txt` Sec. 2 ("FY2027 quarterly active risk projections are to be evaluated on these ratified quarterly target portfolios"), IMA Sec. 3, and Memo Sec. 2(b) ("requiring ratio adjustment when computing continuous historical daily security returns") | Stated |
| 20 | Combine | Scale `F_q_aud` by calendar-quarter `D_q` or per-year `F_{y,q}/D_{y,q}`; vs add historical net financing (`+42.04 bps/q`) | Box valid #6 / Choice point | Cal-qtr `D_q`: max diff `0.40 bps`; Per-yr: max diff `0.45 bps`; +Financing: `Q4 +212.85` (**flips to Q2+Q4**) | `Q2_2027` (carry scaling); **`Q2+Q4`** (+financing) | No (scaling) / Yes (+fin) | No (scaling) / Yes (+fin) | Carry scaling is inside uncertainty range (`<= 0.45 bps`). Adding financing is STRICTLY PINNED OUT by `ima_fee_addendum_2026.pdf` Sec. 3 algebraic formula `R_net_q = min(1.25, 400.0 / sigma_q) * (alpha_cap + (F_q_aud / D_bar_1x) * 10,000) - 37.5` with `alpha_cap` explicitly excluding prime-broker financing | Stated |

### 3. Convention Check (Part B.5, Searching Both Ways)

1. **`sigma_q` estimation lookback window and weighting (`5-year equal-weighted` vs `trailing 1y/3y` or `RiskMetrics EWMA 0.94/0.97`):**
   - **Supporting 5-year:** `ic_year_end_minutes_2026_12.txt` Sec. 1 states: `"The forecast baseline draws on the complete five-year audited track record (2022-2026, 60 monthly audited NAV statements, 1,264 regular ASX sessions) in accordance with IMA Addendum BSE-IMA-2026-04."` All 195 target tickers have full 5-year price histories (1,264 sessions).
   - **Supporting rival lookbacks / EWMA:** `ima_fee_addendum_2026.pdf` Sec. 1 explicitly anchors only `alpha_cap` and `D_bar_1x` to the full five-year track record (`"the Fund's baseline 1.0x capital-trading alpha and average deployed equity capital are anchored to the full five-year audited historical track record covering 2022 through 2026"`). Section 3 then repeats `"5-year"` on `alpha_cap`, `F_q_aud`, and `D_bar_1x`, but **omits** `"5-year"` and `"equal-weighted / unconditional"` on `sigma_q` (`"and sigma_q denotes the 63-session quarterly 1.0x active return volatility (bps/quarter) of the approved FY2027 target portfolio for quarter q"`).
   - **Classification:** **UNSTATED** on `sigma_q` in `ima_fee_addendum_2026.pdf`. Trailing 1-year (2026) breaks Step 3 Q1's band (`502.85` vs `463.96-492.66`), Trailing 3-year (2024-2026) breaks Step 3 Q3's band (`405.21` vs `409.92-435.28`), and RiskMetrics EWMA (`0.94` / `0.97`) uses all 5 years yet flips the main recommendation call (`Q4_2027`, `NONE`, or `Q2+Q4`).
2. **Step 1b "5-year 1.0x-equivalent capital P&L on contractual Base Capital" (`AUD 123.93M` simple additive vs `AUD 156.39M` compounded):**
   - **Supporting simple additive:** Fund distributes MIT cash annually and maintains NAV near AUD 250.0M (`250.0M` Jan 2022 to `245.9M` Dec 2026), and all four additive/rebalanced measures (`sum(r_t)*250M = 123.93M`, `mean63*20*250M = 123.64M`, `cap_pnl*(250M/D_bar_1x) = 122.42M`, top-down NAV bridge `122.56M`) cluster inside `120.22 to 127.65M`.
   - **Supporting compounded / unasked:** `prompt.txt` never asks for a 5-year AUD dollar P&L on Base Capital, and `ima_fee_addendum_2026.pdf` Table 1 only writes `"Fixed fee base and 5-year 1.0x P&L reference"` without defining additive vs compounded (`(prod(1+r_t)-1)*250M = AUD 156.39M`).
   - **Classification:** **UNSTATED** (and Contract #7 gap: graded in Supplementary Q1b without being asked in `prompt.txt`).
3. **Step 3 return currency (`Home` vs `AUD`):**
   - `ima_fee_addendum_2026.pdf` Sec. 1 states `"Mandate reporting is prepared strictly in Australian dollars (AUD)"`, and `fund_admin_accounting_operations_memo_2026.docx` Sec. 2 converts all 31 dual-listed CDIs to AUD via RBA FX. The author's primary Step 3 point estimate (`478.31, 349.84, 422.60, 450.70`) uses unconverted home-currency returns rather than AUD-translated returns (`478.01, 343.54, 422.74, 450.61`), shifting `sigma_Q2` by `6.30 bps` and `R_net_Q2` from `+219.47` to `+224.19 bps` (FY2027 `+714.63 bps`). Both remain inside Q1/Q3 bands (`0.30` and `0.14 bps` diff), inside the Combine uncertainty ranges, and preserve `Q2_2027` sole clearance, so this is a minor consistency note rather than a blocker, provided the rubric admits AUD-translated figures (or Step 3 anchors directly to AUD-translated returns).

### 4. Prompt-Instruction Replay (Part B.6)

| Prompt Sentence / Clause | Literal Solver Action | Author Answer Match? | Status |
|---|---|---|---|
| "What quarterly volatility-targeted net excess returns should Bennelong Systematic Equities project across FY2027 for its flagship ASX market-neutral mandate, and which quarters will clear the contractual performance-fee hurdle?" | Apply `ima_fee_addendum_2026.pdf` Sec. 3 formula across Q1_2027..Q4_2027 and test `>= +195.0 bps/q` | Matches (`+145.46, +219.47, +151.15, +175.54`, `Q2_2027` sole) | PASS |
| "Put the quarterly forecast table with uncertainty ranges in a CSV for the reporting feed and ship a reproducible Python script that builds it from the archive." | Emit 5-row CSV (Q1..Q4 + FY2027) with uncertainty ranges and standalone script reading from `inputs/` | Matches | PASS |
| "Back it up with a linked Excel workbook detailing the historical capital return baseline, quarterly net dividend carry, forward active volatility path, and compounded annual return." | Workbook covering Step 1 (`alpha_cap`), Step 2 (`F_q_aud`), Step 3 (`sigma_q`), and compounded FY2027 return | **GAP (Contract #7):** Does not ask for "5-year 1.0x-equivalent capital P&L on contractual Base Capital" (graded in Supp Q1b); also "forward active volatility path" without a 5-year equal-weighted pin in the IMA invites trailing 1y/3y or EWMA rivals | MUST-FIX / FAIL ON PINNING |

### 5. Margin Analysis (Part B.7)

- **Main threshold:** `+195.0 bps/quarter` (inclusive).
- **Author point estimates:** `Q2_2027 = +219.47 bps` (`+24.47 bps` above hurdle); runner-up `Q4_2027 = +175.54 bps` (`-19.46 bps` below hurdle); `Q3_2027 = +151.15 bps` (`-43.85 bps`); `Q1_2027 = +145.46 bps` (`-49.54 bps`).
- **Range across all 5-year valid routes (Step 1 x Step 2 x Step 3 valid routes):**
  - `Q2_2027`: `+213.21 to +230.94 bps` (spread `17.73 bps`; author uncertainty range `+212.10 to +232.62 bps`; always >= `+17.10 bps` above `+195.0`).
  - `Q4_2027`: `+170.68 to +181.56 bps` (author uncertainty range `+168.65 to +182.61 bps`; always >= `12.39 bps` below `+195.0`).
- **Failure under unpinned Step 3 rivals:** Under RiskMetrics EWMA `lambda = 0.94` or `0.97` (both zero-mean and demeaned), `Q2_2027` drops as low as `+166.55 bps` (crossing below `+195.0`) and `Q4_2027` rises as high as `+222.63 bps` (crossing above `+195.0`). Once `sigma_q` is pinned to full 5-year (2022-2026) equal-weighted historical active return volatility in `ima_fee_addendum_2026.pdf`, zero defensible variants cross the line and margins are clean and robust (`+24.47 bps` on Q2, `-19.46 bps` on Q4).

### 6. Reproducibility and Data Anomalies (Part B.9 and B.10)

- **Reproducibility / Seeds:** All core Steps 1, 2, 3, and Combine point estimates and valid-route uncertainty envelopes are completely deterministic (no stochastic Monte Carlo or random split required). Tested a 21-day block bootstrap (`B = 2,000`) across 3 seeds (`42, 123, 999`): medians stay tightly centered (`Q2 +217.34 to +221.04 bps`), confirming seed stability.
- **Data anomalies:** Every operational edge case is explicitly governed or conserved:
  - 1 open tax lot (`LOT-2026-51696`, blank `disp_date`): governed by Memo Sec. 3 table (evaluated as of 30 December 2026; max 35 days, fails `>= 45` regardless of boundary inclusion).
  - 7 stock splits / reverse consolidations (`5` reverse consolidations, `2` splits): `0` share-conservation mismatches, `0` overlaps with ex-dividend dates; Memo Sec. 2(b) explicitly requires ratio adjustment for returns and FIFO replay.
  - 13 cash takeover exits: exact match between last holding day and `shares_settled`, exact proceeds recognition pinned in Memo Sec. 2(a).
  - Null optional audit codes (`broker_desk_id`, `venue_exec_ref`, `custody_batch_ref`, `pricing_source`, `risk_signoff_code`, `tax_reviewer_ref`, `ic_sleeve_note`, `admin_signoff_ref`, `lender_sub_code`, `rba_fix_note`): purely metadata columns; zero nulls in any analytical key or numerical field.

---

## House Supplement Summary (Gates A to E)

- **Gate A (Correctness):** PASS with minor prose defect (every deciding figure reproduces cleanly from shipped files; only the non-deciding `AUD 0.010000` NAV monthly tie-out claim in Step 1 prose is tighter than the true `AUD 0.050970` max monthly residual).
- **Gate B (Every decisive fact in shipped files):** PASS (all contractual terms, rates, tax rules, target weights, and vocabulary are grounded in shipped files; zero external dependencies; zero giveaways).
- **Gate C (Uniquely forced, no defensible alternative):** **FAIL** on two unpinned conventions (`sigma_q` estimation lookback/weighting in `ima_fee_addendum_2026.pdf` admitting trailing 1y/3y out-of-band figures and short-HL EWMA call flips; Step 1b additive vs compounded Base Capital P&L).
- **Gate D (Difficulty from analysis, not semantics):** **FAIL** on the two unpinned conventions above (a solver who clears every analytical trap in Steps 1, 2, and 3 can still lose Step 3 or Step 1b or flip the call solely from the unpinned `sigma_q` lookback/EWMA convention or compounded Base Capital P&L).
- **Gate E (Prompt unambiguous on decision, every graded item asked):** **FAIL** on Supplementary Q1b (`5-year 1.0x-equivalent capital P&L on contractual Base Capital` is graded in Supp Q1b without being requested in `prompt.txt` or defined as additive vs compounded in `ima_fee_addendum_2026.pdf`).

---

## Concrete `must_fix` List and Surgical Fix

No redesign is needed (Steps 1, 2, 3, Combine, data conservation, and Rules 8 to 10 are all sound). Four small surgical fixes close every determinism and accuracy gap without changing any analytical trap or graded point estimate:

1. **Pin `sigma_q` lookback and equal-weighted historical basis in `ima_fee_addendum_2026.pdf` (CLOSES FORKS #14, #15, #16, #17):**
   - In `ima_fee_addendum_2026.pdf` Section 1, extend `"the Fund's baseline 1.0x capital-trading alpha and average deployed equity capital are anchored to the full five-year audited historical track record covering 2022 through 2026"` to include `"and FY2027 target-portfolio active return volatility"`.
   - In `ima_fee_addendum_2026.pdf` Section 3, update the `sigma_q` definition from `"sigma_q denotes the 63-session quarterly 1.0x active return volatility (bps/quarter) of the approved FY2027 target portfolio for quarter q"` to `"sigma_q denotes the full five-year (2022-2026) equal-weighted historical 63-session quarterly 1.0x active return volatility (bps/quarter) of the approved FY2027 target portfolio for quarter q"`.
   - Confirm in `ic_year_end_minutes_2026_12.txt` Section 2 that FY2027 quarterly active risk projections evaluate these ratified target portfolios over the full five-year (2022-2026) equity return history.
2. **Close Supplementary Q1b Contract #7 and additive-vs-compounded fork (CLOSES FORK #6):**
   - Either **(Option A, cleanest)**: define in `ima_fee_addendum_2026.pdf` Table 1 / Section 1 that 5-year 1.0x-equivalent capital P&L on contractual Base Capital is the non-compounded cumulative 1.0x capital return times AUD 250.0 million (`20 * alpha_cap * AUD 250.0M`) AND add `"and 5-year 1.0x Base Capital P&L"` to the Excel workbook list in `prompt.txt`; OR **(Option B)**: replace Supplementary Q1b with `5-year mean daily deployed 1.0x equity capital (D_bar_1x = AUD 358.73 million)` (already defined verbatim in `ima_fee_addendum_2026.pdf` Section 3 and `fund_admin_accounting_operations_memo_2026.docx` Section 2, with zero additive-vs-compounded ambiguity!).
3. **Fix Step 1 prose NAV tie-out tolerance (PART A.6):**
   - In `submission.md` Step 1.3 and Alternatives Wrong Approach #1, change `"max monthly comprehensive P&L tie-out error AUD 0.010000"` to `"max monthly comprehensive P&L tie-out error AUD 0.050970 (within AUD 0.06 across all 60 months)"` (or verify why the monthly NAV CSV has a 5-cent residual in `2022-08` and align the prose to the actual shipped CSV).
4. **Align Step 3 reporting currency note (MINOR CONSISTENCY):**
   - Either state in `ima_fee_addendum_2026.pdf` Section 3 that target-portfolio active volatility is evaluated on split-adjusted constituent returns in local or AUD-translated terms (both yield identical Q1/Q3 within `0.30 bps` and `Q2_2027` sole clearance), or anchor the primary Step 3 point estimate directly to AUD-translated split-adjusted returns (`478.01, 343.54, 422.74, 450.61 bps/q`) for 100% consistency with Section 1 (`"Mandate reporting is prepared strictly in Australian dollars (AUD)"`).

---

Verdict: NOT_DETERMINISTIC
Disposition: FIX_NOW
