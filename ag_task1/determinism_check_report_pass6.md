# Holistic Audit v6 (Determinism Mode) - ag_task1 (Stage 4 Pass 6)

- **Task:** `ag_task1` (Bennelong Systematic Equities Pty Ltd - Bennelong ASX Market-Neutral Fund FY2027 Forecast)
- **Mode:** `determinism` (pre-platform pass: Step 0, Rules 8-10, Part A, Part B, Gates A-E; Part C/D and Gates F-H excluded per Rule 7)
- **Client Spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` + Gates A-E of `guidelines/determinism_judge_system_prompt.md`
- **Isolated Workspace:** `/tmp/holistic-ag_task1-determinism-_ip616lw` (18 input files; all scripts executed inside `work/` via `python3 -I`; zero access to `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `runs/`, or prior reports)
- **Manifest MD5 Hashes (verified exact against `manifest.json`):**
  - `prompt.txt`: `3ee8ce58ad750135da8c349de156fb6c`
  - `target.zip`: `b88d6c99f91629c4d09b6c309ed3f97f`
  - `submission.md`: `455ffcf555cd7a76d618b13ecac51dec`

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. All four supplied written fields (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, and `Alternatives the author considered and ruled out`) contain concrete committed decisions, computed figures, units, uncertainty bands, valid routes, and wrong-approach comparisons. No placeholders or deferred descriptions.
2. **Inputs belong to this task:** PASS. All 18 files in `inputs/` match the entities (Bennelong Systematic Equities Pty Ltd, Bennelong ASX Market-Neutral Fund, Link Fund Solutions Australia, Macquarie Prime Services, RBA, APRA), dates (2022-01-04 through 2026-12-30, FY2027 calendar quarters `Q1_2027` through `Q4_2027`), and exact filenames cited in the prompt and solution.

---

## Rules 8, 9, and 10 Audit (Anti-Template, Zero Planted Contests, Real-World Mirroring)

- **Rule 8 (Zero template closeout in answer blocks):** PASS. Inspected all four answer blocks in `audit_prompt.md`. Zero F1/F2/F3 closed-archive checklists, zero drop-one lattices, zero Cartesian method grids, and zero `0/N flips` boilerplate.
- **Rule 9 (Zero planted model-selection contests):** PASS. Full-text and XML/PDF table scans of all five narrative documents (`ic_year_end_minutes_2026_12.txt`, `fund_admin_accounting_operations_memo_2026.docx`, `ima_fee_addendum_2026.pdf`, `prime_broker_financing_agreement_2026.pdf`, `apra_superannuation_benchmark_notice_2026.pdf`) and `Step-by-step solution` return zero hits for holdout RMSE, MAPE, Brier, deviance, BIC, AIC, cross-validation, out-of-sample race, p-value, or diagnostic-test contests. Every governing rule reflects real-world contractual or statutory institutional convention (Fund Admin AUD accounting, ITAA 1997 s.207-145 / former s.160APHO 45-clear-day rule, prime-broker domicile manufactured franking schedule, and IMA full 5-year equal-weighted target-portfolio volatility).
- **Rule 10 (Real-world mirroring and mixed-step-kinds audit):** PASS.
  - **Mixed step kinds (no Gen-2 factory):** Step 1 is bottom-up institutional multi-currency/CDI/GST-RITC/takeover accounting and 60-month NAV reconciliation (accounting reconciliation); Step 2 is statutory tax-lot FIFO compliance replay with sector-ETF delta-hedge overlaps and securities-lending domicile billing (statutory/contractual tax compliance); Step 3 is forward target-portfolio active risk projection under a documented structural break from sector-neutral 2022-2026 positioning to active FY2027 sector tilts (portfolio risk estimation - at most one risk/model-choice step). Zero policy-PDF + 3-disjoint-estimator-stream + ratified-tier-table template.
  - **Unified real-world operational mirroring:** Cross-table conservation holds identically across raw operational tables: 302,060/302,060 exact holdings-to-prices alignment; `0.0` maximum daily share conservation error across all 1,263 daily transitions x 258 equities reconciling 27,775 broker fills, 7 stock splits/reverse consolidations, and 13 cash takeover exits; `0.0` cum-dividend share discrepancy against both the 1,697 ATO FIFO tranches and 1,775 prime-broker `EX_DIV_ALLOC` short allocations; `AUD 0.000000 million` franking discrepancy between independent raw-fill FIFO replay and `ato_fifo_tax_lots_2022_2026.csv`; and 60-month Fund Admin NAV closure within `AUD 0.009745` (`<= AUD 0.01`) with `AUD 0.000000` balance-sheet roll-forward error. Equities display organic listing/delisting lifecycles (236 inception listings, 22 subsequent IPOs, 18 delistings/takeovers across 8 GICS sectors), realistic daily return moments (equity std `2.35%`, excess kurtosis `+0.15`; ASX 200 ann. vol `13.76%`), an authentic 8-level RBA cash rate cycle (`0.10%` to `4.35%`), and natural sparse operational metadata nulls (`1%-3%`) in non-key audit reference strings.

---

## Part A: Solution Correctness (Derive, Then Compare)

Every deciding figure, count, conservation identity, valid route, hurried shortcut, and wrong approach was derived independently from the 18 shipped files inside `work/` before comparison against the author's written answer.

### A.1 Deciding Figures Comparison Table

| # | Deciding Item / Ask | Independent Derivation (`python3 -I`) | Author's Written Value | Author Band / Range | Agreement |
|---|---|---|---|---|---|
| 1 | Main recommendation (sole FY2027 clearing quarter >= +195.0 bps) | `Q2_2027` only | `Q2_2027` only | Single committed call | AGREE |
| 2 | Step 1a (Supp Q1a): Reconciled 5-yr 1.0x quarterly capital-trading alpha | `247.8663 bps/qtr` (20-qtr mean of daily 1.0x sums; `247.2776` via `63 * mean(daily)`) | `247.87 bps/quarter` | `240.43 to 255.30 bps/quarter` | AGREE |
| 3 | Step 1b (Supp Q1b): Reconciled 5-yr average daily deployed 1.0x equity capital | `AUD 358.7319M` (1,263 prior-close dates; `358.7421M` all 1,264 dates) | `AUD 358.73 million` | `AUD 347.97M to AUD 369.49M` | AGREE |
| 4 | Step 2a (Supp Q2a): Q1_2027 seasonal pure-AUD net div & franking carry | `AUD -1.043535M/qtr` | `AUD -1.0435 million/quarter` | `AUD -1.0748M to -1.0122M` | AGREE |
| 5 | Step 2b (Supp Q2b): Q3_2027 seasonal pure-AUD net div & franking carry | `AUD -1.741928M/qtr` | `AUD -1.7419 million/quarter` | `AUD -1.7942M to -1.6897M` | AGREE |
| 6 | Step 2 (Q2_2027 & Q4_2027 pure-AUD seasonal carry) | `AUD -0.829273M` (Q2), `AUD -0.280714M` (Q4) | `AUD -0.8293M` (Q2), `AUD -0.2807M` (Q4) | Stated in Final Rec & Step 2 | AGREE |
| 7 | Step 3a (Supp Q3a): Q1_2027 63-session target-portfolio 1.0x active vol | `478.3082 bps/qtr` (home split-adj; `478.0056` AUD split-adj) | `478.31 bps/quarter` | `463.96 to 492.66 bps/quarter` | AGREE |
| 8 | Step 3b (Supp Q3b): Q3_2027 63-session target-portfolio 1.0x active vol | `422.6015 bps/qtr` (home split-adj; `422.7397` AUD split-adj) | `422.60 bps/quarter` | `409.92 to 435.28 bps/quarter` | AGREE |
| 9 | Step 3 (Q2_2027 & Q4_2027 63-session target-portfolio 1.0x active vol) | `349.8435 bps` (Q2), `450.6950 bps` (Q4) | `349.84 bps` (Q2), `450.70 bps` (Q4) | Stated in Final Rec & Step 3 | AGREE |
| 10 | Combine: Carry in 1.0x bps (over AUD 358.7319M) | `-29.0895` (Q1), `-23.1168` (Q2), `-48.5579` (Q3), `-7.8252` (Q4) | `-29.09`, `-23.12`, `-48.56`, `-7.83 bps` | Combine step 1 | AGREE |
| 11 | Combine: Quarterly vol-target exposure multiples `min(1.25, 400/sigma_q)` | `0.836281x` (Q1), `1.143368x` (Q2), `0.946518x` (Q3), `0.887518x` (Q4) | `0.8363x`, `1.1434x`, `0.9465x`, `0.8875x` | Combine step 2 | AGREE |
| 12 | Combine: Q1_2027 projected net excess return & hurdle status | `+145.4589 bps` (`-49.54 bps`, FAIL) | `+145.46 bps` (FAIL) | `+139.28 to +149.78 bps` | AGREE |
| 13 | Combine: Q2_2027 projected net excess return & hurdle status | `+219.4715 bps` (`+24.47 bps`, CLEAR) | `+219.47 bps` (CLEAR by `+24.47 bps`) | `+212.10 to +232.62 bps` | AGREE |
| 14 | Combine: Q3_2027 projected net excess return & hurdle status | `+151.1490 bps` (`-43.85 bps`, FAIL) | `+151.15 bps` (FAIL) | `+142.25 to +157.02 bps` | AGREE |
| 15 | Combine: Q4_2027 projected net excess return & hurdle status | `+175.5409 bps` (`-19.46 bps`, FAIL) | `+175.54 bps` (FAIL) | `+168.65 to +182.61 bps` | AGREE |
| 16 | Combine: Geometrically compounded full-year FY2027 net excess return | `+709.5900 bps` (`+7.0959%`) | `+709.59 bps` (`+7.10%`) | `+683.10 to +739.95 bps` | AGREE |

### A.2 Verification of Step 1.3 Monthly NAV Closure Rounding, Counts, Valid Routes, and Shortcuts

- **Archive counts & structural identities:** All verified exactly: `1,264` regular ASX sessions (`2022-01-04` to `2026-12-30`), `258` equities (`31` dual-listed ASX CDIs with ratios 5/10/20), `27,775` broker fills, `13` settled cash takeover exits, `60` monthly NAV statements, `1,697` cum-dividend long FIFO tranches, `2,059` ASX dividend events, `92` GICS sector-ETF delta-hedge windows, `1,775` short `EX_DIV_ALLOC` borrow allocations (`71.0031%` -> `71.00%` `AU_RESIDENT_SUPER` share weight), `374` FY2027 target weights (`114` Q1, `94` Q2, `112` Q3, `54` Q4; all `195` unique tickers seasoned full-history `1,264/1,264`), and `7` stock splits/reverse consolidations (`2` splits + `5` reverse consolidations).
- **Step 1.3 corrected monthly NAV rounding prose (verified exact across all 60 months):**
  - Cent-rounded daily financing (rebate + stock-loan) and `AUD 14,880.95` fixed fee: raw max monthly residual = `AUD 0.009745` (`<= AUD 0.01` across all 60 months; worst month `2024-06`: `-2,567,897.200255` vs `-2,567,897.21`); cent-rounded max monthly residual = `AUD 0.010000`. Matches Step 1.3 verbatim.
  - Unrounded daily financing + cent-rounded `AUD 14,880.95` fixed fee: raw max monthly residual = `AUD 0.050970` (`within AUD 0.06` across all 60 months). Matches Step 1.3 verbatim.
  - All three daily accruals unrounded (`exact_fixed = AUD 14,880.952381`): raw max monthly residual = `AUD 0.092576` (`within AUD 0.10` across all 60 months). Matches Step 1.3 verbatim.
  - Monthly balance-sheet roll-forward error: `AUD 0.000000` across all 60 months; cumulative 20.0% quarterly performance fees: `AUD 23.757548 million` (`AUD 23.76 million`). Matches Step 1.3 verbatim.
- **Step 2.2 independent raw-fill FIFO replay:** Independent split-aware and takeover-aware FIFO replay directly from `2022-01-04` inception holdings and `asx_broker_fills_2022_2026.csv` yields exactly `1,697` tranches, `7.2856%` pass / `92.7144%` disqualified share rate (`7.29%` / `92.71%`), and `AUD 3.168037 million` total qualified long franking credits vs `AUD 3.168037 million` from `ato_fifo_tax_lots_2022_2026.csv` (`diff = AUD 0.000000 million`). Matches Step 2.2 verbatim.
- **Valid Routes 1 to 6 (all reproduced in code):**
  - **VR1 (Top-down monthly NAV bridge dual):** `245.1132 bps/qtr` (`245.11 bps/quarter` using quarter-mean all-date deployed capital; `245.1290 bps/qtr` using prior-close), inverted PF `AUD 23.757548M`. Inside `[240.43, 255.30]`, preserves `Q2_2027` sole clearance. AGREE.
  - **VR2 (Geometric & capital-weighted alpha):** 20-quarter geometric mean = `251.1821 bps/qtr` (`251.18`); quarter-return deployed-capital-weighted = `247.5513 bps/qtr` (`247.55`). Both inside `[240.43, 255.30]`, preserve `Q2_2027` sole clearance. AGREE.
  - **VR3 (Median & 20%-trimmed seasonal carry):** Median = `AUD -1.0531M` (Q1), `AUD -1.7520M` (Q3); 20%-trimmed = `AUD -1.0644M` (Q1), `AUD -1.7724M` (Q3). Exact match to 4 decimal places; inside both Step 2 bands. AGREE.
  - **VR4 (AUD total-return replay vol):** `477.1788 bps` (`477.18`) in Q1_2027, `419.2513 bps` (`419.25`) in Q3_2027. Exact match; inside both Step 3 bands. AGREE.
  - **VR5 (Ledoit-Wolf & 8-sector + ASX 200 factor model):** Ledoit-Wolf on seasoned universe = `477.0600 bps` (`477.06`) in Q1_2027 (exact match); 8-sector + ASX 200 factor model = `484.3577 bps` (ddof=1) / `484.17 bps` (MLE ddof=0) vs author's `484.31 bps` (0.05 bps estimation-convention tolerance; well inside `[463.96, 492.66]`, preserves `Q2_2027` sole clearance). AGREE.
  - **VR6 (Calendar-quarter mean deployed capital scaling - explicitly verified):** Prior-close calendar-quarter deployed capital (`Q1: 354.3872M`, `Q2: 361.5868M`, `Q3: 355.6122M`, `Q4: 363.4537M`) vs 5-year mean (`358.7319M`) shifts projected quarterly net excess returns by `-0.2982 bps` (Q1), `+0.2087 bps` (Q2), `-0.4032 bps` (Q3), and `+0.0902 bps` (Q4). Maximum absolute move = **`0.4032 bps/quarter` (`<= 0.41 bps/quarter`)**, confirming the author's `0.41 bps` bound exactly and preserving `Q2_2027` sole clearance. AGREE. (Note: under all-1264 dates instead of prior-close 1263 dates, max shift is `0.4683 bps`, still negligible and preserving `Q2_2027` sole clearance.)
- **Hurried shortcuts and Tempting Wrong Approaches (all reproduced in code):**
  - Step 1.4 / WA1: Levered capital P&L over AUD 250M Base Capital = `351.3238 bps/qtr` (`351.32`) -> projects `+264.34 bps` in Q4_2027 and clears all four quarters (exact match); Monthly Fund Admin NAV + fixed fee = `319.1183 bps/qtr` (`319.12`) -> clears all four quarters (exact match); Pre-cost signal archive = `361.1555 bps/qtr` (`361.16`, exact match); RBA FX without CDI ratios (and omitting takeovers over true deployed capital) = `426.9688 bps/qtr` (`426.97`, exact match; dividing by inflated no-CDI deployed capital gives `220.03 bps/qtr` and over 250M gives `621.90 bps/qtr`, all breaking NAV closure).
  - Step 2.4 / WA2: Cash-only dividend carry = `AUD -0.0031M` (Q1) and `AUD +0.0066M` (Q3) -> projects `+197.28 bps` in Q3_2027 (wrong call `Q2_2027, Q3_2027`, exact match); stock-level average holding periods (per dividend event share-weighted primary qualification window without hedge deduction) = `AUD -1.5841M` in Q3 (exact match).
  - Step 3.4 / WA2: Signal archive seasonal vol = `236.8171 bps` (Q1) and `214.4917 bps` (Q3) -> projects `+235.97 bps` in Q1_2027 (wrong call `Q1_2027, Q2_2027, Q3_2027`, exact match); AUD price-return replay = `478.0056 bps` (`478.01`) in Q1_2027 with max spread `6.3001 bps` (`6.30`) across quarters (exact match); GBR squared-return time-series model on historical fund returns = `314.80 bps` full-sample / `323-329 bps` out-of-sample (matching author's illustrative `316.56 bps` within ~1.8 bps hyperparameter variation; all cap exposure at `1.25x` and wrongly clear all four quarters).
- **Completeness & internal consistency (Part A.2 & A.6):** PASS. Every requested figure is stated consistently across Final Recommendation, Supplementary Questions, and Step-by-Step; all arithmetic, compounding (`(1.014546)(1.021947)(1.015115)(1.017554) - 1 = +7.0959%`), and range bounds reconcile without contradiction.

---

## Part B: Determinism Audit

### B.1 Committed Answer and B.2 Deciding Steps (with 3-Way Independence Check)

- **Committed decision:** `Q2_2027` is the sole FY2027 quarter clearing the contractual `+195.0 bps/quarter` (inclusive) performance-fee hurdle (`+219.47 bps` vs `+145.46`, `+151.15`, and `+175.54 bps`), with compounded FY2027 net excess return `+709.59 bps` (`+7.10%`).
- **Three genuinely independent deciding steps:**
  1. **Step 1 (Accounting Reconciliation):** Bottom-up AUD capital-trading alpha (`247.87 bps/qtr`) and deployed 1.0x equity capital (`AUD 358.73M`) require CDI ratio + RBA FX translation, 75% RITC GST brokerage, 13 cash takeover exits, and prior-close deployed capital normalization (verified via 60-month NAV closure). Does not depend on Step 2's long ATO FIFO rule or Step 3's FY2027 target weights.
  2. **Step 2 (Statutory Franking & Lender Domicile):** Pure-AUD seasonal net dividend & franking carry (`AUD -1.0435M` Q1, `-0.8293M` Q2, `-1.7419M` Q3, `-0.2807M` Q4) requires individual FIFO lot 45-clear-day qualification minus 92 sector-ETF hedge overlaps and prime-broker `AU_RESIDENT_SUPER` vs `OFFSHORE_EXEMPT` billing. Expressed in pure AUD millions, completely independent of Step 1's deployed capital and Step 3's target weights.
  3. **Step 3 (Forward Target-Portfolio Active Risk):** 63-session quarterly 1.0x active volatility (`478.31`, `349.84`, `422.60`, `450.70 bps/qtr`) requires replaying the 374 ratified FY2027 target weights across the full 5-year equal-weighted split-adjusted equity return matrix (capturing active GICS sector tilts in Q1/Q3 and 54-name concentration in Q4 vs near-sector-neutral Q2). Completely independent of Step 1's holdings/fills/NAV and Step 2's dividends/FIFO/domicile.

### B.3 and B.4 Adversarial Fork Battery (26 Rows Executed in Code)

All 26 forks below were executed in `work/fork_battery.py` and `work/check_extra_forks.py` via `python3 -I`.

| # | Alternative / Fork | Source | Key Figure(s) & Projected Net Returns (Q1 / Q2 / Q3 / Q4 bps) | Band Breach? | Call Flip? | Verbatim Pin or Status |
|---|---|---|---|---|---|---|
| 0 | Golden baseline | Author / Audit | `247.87`, `358.73M`, `-1.0435/-1.7419M`, `478.31/422.60` -> `+145.46 / +219.47 / +151.15 / +175.54` (`Q2_2027`) | None | No | Baseline |
| 1 | S1 VR1: Top-down monthly NAV bridge dual | Box valid route | `alpha=245.11` -> `+143.16 / +216.32 / +148.54 / +173.10` (`Q2_2027`) | None | No | Valid route (inside band) |
| 2 | S1 VR2a: Daily-compounded geometric 20-qtr alpha | Box valid route | `alpha=251.18` -> `+148.23 / +223.26 / +154.29 / +178.48` (`Q2_2027`) | None | No | Valid route (inside band) |
| 3 | S1 VR2b: Deployed-capital-weighted 20-qtr alpha | Box valid route | `alpha=247.55` -> `+145.20 / +219.11 / +150.85 / +175.26` (`Q2_2027`) | None | No | Valid route (inside band) |
| 4 | S1 Choice: `63 * mean(daily 1.0x alpha)` (1,263 active) | Audit choice point | `alpha=247.28` -> `+144.97 / +218.80 / +150.59 / +175.02` (`Q2_2027`) | None | No | Valid route (inside band) |
| 5 | S1 Choice: All-1,264 mean deployed cap (`358.74M`) | Audit choice point | `dep=358.74M` -> `+145.46 / +219.47 / +151.15 / +175.54` (`Q2_2027`) | None | No | Valid route (inside band) |
| 6 | S2 VR3a: Median 5-year seasonal pure-AUD carry | Box valid route | `cQ1=-1.0531M, cQ3=-1.7520M` -> `+145.24 / +218.34 / +150.88 / +175.43` (`Q2_2027`) | None | No | Valid route (inside band) |
| 7 | S2 VR3b: 20%-trimmed 5-yr seasonal carry | Box valid route | `cQ1=-1.0644M, cQ3=-1.7724M` -> `+144.97 / +220.05 / +150.35 / +176.30` (`Q2_2027`) | None | No | Valid route (inside band) |
| 8 | S2 Choice: Exclude 2026-12-30 on open lot `LOT-2026-51696` | Audit choice point | Identical (`12` vs `13` clear days, both `<45`) -> `+145.46 / +219.47 / +151.15 / +175.54` (`Q2_2027`) | None | No | Zero sensitivity |
| 9 | S3 Choice: AUD-translated split-adj price-return vol | Step 3.3 / Audit | `vQ1=478.01, vQ3=422.74` -> `+145.57 / +224.18 / +151.09 / +175.58` (`Q2_2027`) | None | No | Valid route (inside band) |
| 10 | S3 VR4: AUD split-adj total-return vol (div reinvested) | Box valid route | `vQ1=477.18, vQ3=419.25` -> `+145.89 / +226.45 / +152.66 / +177.81` (`Q2_2027`) | None | No | Valid route (inside band) |
| 11 | S3 VR5a: Ledoit-Wolf shrinkage covariance vol | Box valid route | `vQ1=477.06, vQ3=422.31` -> `+145.94 / +217.77 / +151.28 / +174.03` (`Q2_2027`) | None | No | Valid route (inside band) |
| 12 | S3 VR5b: 8-sector + ASX 200 factor risk model vol | Box valid route | `vQ1=484.36, vQ3=432.19` -> `+143.17 / +220.27 / +146.96 / +172.80` (`Q2_2027`) | None | No | Valid route (inside band) |
| 13 | S3 Choice: Log returns / `ddof=0` / RMS zero-mean vol | Audit choice point | `vQ1=478.12-478.26, vQ3=422.43-422.86` -> `+145.53 / +219.57 / +151.22 / +175.63` (`Q2_2027`) | None | No | Valid route (inside band) |
| 14 | Combine VR6: Calendar-quarter mean deployed cap scaling | Box valid route | Max shift `0.4032 bps` (`<= 0.41 bps`) -> `+145.16 / +219.68 / +150.75 / +175.63` (`Q2_2027`) | None | No | Valid route (inside band) |
| 15 | **S3 STRONGEST RIVAL:** EWMA `lambda=0.94` vol | Audit rival | `vQ1=489.64, vQ2=426.10, vQ3=364.53, vQ4=399.83` -> `+140.22 / +166.55 / +181.20 / +201.69` (`Q4_2027`) | **Yes (`vQ3`)** | **Yes (`Q4_2027`)** | **PINNED (Stated):** `ima_fee_addendum_2026.pdf` Sec 3(iv) mandates `"full five-year (2022-2026) equal-weighted historical 63-session quarterly 1.0x active return volatility"`; confirmed in `ic_year_end_minutes_2026_12.txt` Sec 2 (`"full five-year (2022-2026) equal-weighted historical equity return record"`). |
| 16 | **S3 RIVAL:** EWMA `lambda=0.97` vol | Audit rival | `vQ1=493.62, vQ3=391.52` -> `+139.78 / +184.85 / +166.12 / +189.19` (`NONE`) | **Yes (`vQ1,vQ3`)** | **Yes (`NONE`)** | **PINNED (Stated):** Same dual pin (`ima_fee_addendum_2026.pdf` Sec 3(iv) & `ic_year_end_minutes_2026_12.txt` Sec 2: `"equal-weighted"`). |
| 17 | **S3 RIVAL:** Trailing 1-yr (`252d`) / 3-yr (`756d`) window vol | Audit rival | 1-yr: `vQ1=497.12` (`Q2`); 3-yr: `vQ3=405.08` (`Q2`) (2-yr: no breach, `Q2`) | **Yes (`vQ1` or `vQ3`)** | No (`Q2_2027`) | **PINNED (Stated):** Same dual pin (`"full five-year (2022-2026)"`). |
| 18 | **S3 RIVAL:** 20-quarter empirical sample std (`df=19`) | Audit choice point | `vQ1=551.48, vQ3=379.84` -> `+121.18 / +224.53 / +172.39 / +147.98` (`Q2_2027`) | **Yes (`vQ1,vQ3`)** | No (`Q2_2027`) | **PINNED (Stated):** `ima_fee_addendum_2026.pdf` Table 1 (`"63 regular ASX sessions/quarter | Scaling basis for quarterly active volatility"`) & Sec 3(iv) (`"63-session quarterly 1.0x active return volatility"`). |
| 19 | **S3 WRONG:** Unadjusted for 7 splits/consolidations | Audit choice point | `vQ1=686.97, vQ3=478.86` -> `+89.89 / +158.81 / +128.99 / +97.00` (`NONE`) | **Yes (`vQ1,vQ3`)** | **Yes (`NONE`)** | **PINNED (Stated + Standard Practice + Data):** `fund_admin_accounting_operations_memo_2026.docx` Sec 2(b) (`"stock splits and reverse consolidations adjust share quantities on the effective date by the announced share ratio with no cash settlement"`). Unadjusted prices generate fake +300% to +400% 1-day jumps (`p_curr * sr / p_prev` = 0.94-1.00). |
| 20 | **S3 WRONG (WA2a):** Historical sector-neutral signal vol | Box wrong approach | `vQ1=236.82, vQ3=214.49` -> `+235.97 / +243.44 / +211.64 / +166.78` (`Q1,Q2,Q3`) | **Yes (`vQ1,vQ3`)** | **Yes (`Q1,Q2,Q3`)** | **PINNED (Stated):** `ima_fee_addendum_2026.pdf` Sec 3 (`"transitions from its 2022-2026 sector-neutral positioning to the ratified FY2027 quarterly target equity portfolios"`) & `ic_year_end_minutes_2026_12.txt` Sec 2 (`"evaluated on these ratified quarterly target portfolios"`). |
| 21 | **S1 WRONG (WA1):** Levered capital P&L / 250M Base Cap | Box wrong approach | `alpha=351.32, dep=250.00M` -> `+221.40 / +326.27 / +229.08 / +264.34` (`ALL 4`) | **Yes (`alpha,dep`)** | **Yes (`ALL 4`)** | **PINNED (Stated):** `fund_admin_accounting_operations_memo_2026.docx` Sec 2 (`"Daily 1.0x capital-trading return equals daily AUD capital P&L divided by prior-close deployed 1.0x equity capital"`) & `ima_fee_addendum_2026.pdf` Sec 3(iii) (`"sum of absolute AUD equity market values divided by 2"`). |
| 22 | **S1 WRONG (WA1):** Monthly Fund Admin NAV + 37.5 bps | Box wrong approach | `alpha=319.12` -> `+205.05 / +300.94 / +218.59 / +238.78` (`ALL 4`) | **Yes (`alpha`)** | **Yes (`ALL 4`)** | **PINNED (Stated):** `ima_fee_addendum_2026.pdf` Sec 3(ii) (`"excluding dividends, franking credits, prime-broker financing, and management or performance fees"`) & `fund_admin_accounting_operations_memo_2026.docx` Sec 1. |
| 23 | **S1 WRONG:** Pre-cost signal archive / No-CDI / Omit takeovers | Step 1.4 / Audit | Signal `361.16` (`ALL 4`); No-CDI `426.97/220.03`; No-takeover `228.10` (`Q2`) | **Yes (`alpha`)** | **Yes (Sig/No-CDI)** | **PINNED (Stated + Forced Identity):** `fund_admin_accounting_operations_memo_2026.docx` Sec 2 (CDI ratio + RBA FX, 4.305 bps RITC brokerage, cash takeover proceeds in capital P&L). Omitting RITC breaks 60-month NAV closure by `AUD 105,319.92`, omitting takeovers by `AUD 7,649,444.83`, omitting 0% rebate floor by `AUD 376,705.16`. |
| 24 | **S2 WRONG (WA2b):** Cash-only dividend carry (omit franking) | Box wrong approach | `cQ1=-0.0031M, cQ3=+0.0066M` -> `+169.71 / +246.00 / +197.28 / +182.92` (`Q2,Q3`) | **Yes (`cQ1,cQ3`)** | **Yes (`Q2,Q3`)** | **PINNED (Stated + Forced Identity):** `ima_fee_addendum_2026.pdf` Sec 3(iii) (`"comprising long cash dividends plus statutory eligible franking credits less short cash dividend obligations and domiciled manufactured franking debits"`), `fund_admin_accounting_operations_memo_2026.docx` Sec 3, & `prime_broker_financing_agreement_2026.pdf` Sec 2 (omitting short mfg franking breaks NAV closure by `AUD 1,311,230.49`). |
| 25 | **S2 WRONG:** Ignore 92 hedge windows / Stock-level avg hold / 100% long franking | Step 2.4 / Audit | No-hedge `cQ3=-1.5219M` (`Q2`); Stock-avg `cQ3=-1.5841M` (`Q2`); 100% pass `cQ3=+0.8680M` (`Q2,Q3`) | **Yes (`cQ1,cQ3`)** | **Yes (100% pass)** | **PINNED (Stated):** `fund_admin_accounting_operations_memo_2026.docx` Sec 3 table (`"assessed per individual FIFO lot tranche"`, `"Deduct every calendar day overlapping any documented GICS sector-ETF delta-hedge window"`, `"clear at-risk calendar days >= 45"`). |
| 26 | **S2 WRONG:** 100% short manufactured franking (ignore domicile) | Audit choice point | `cQ1=-1.5581M, cQ3=-2.6010M` -> `+133.46 / +206.73 / +128.48 / +172.74` (`Q2_2027`) | **Yes (`cQ1,cQ3`)** | No (`Q2_2027`) | **PINNED (Stated + Forced Identity):** `prime_broker_financing_agreement_2026.pdf` Sec 2 (`"Shares borrowed from tax-exempt offshore institutional lenders (classified as OFFSHORE_EXEMPT) incur zero manufactured franking credit charges"`). Breaks 60-month NAV closure by `AUD 577,343.42`. |

**Result of Fork Battery:** Across all 14 defensible/valid routes (Rows 1-14), **0/14 breach any graded band and 0/14 flip the sole clearing quarter (`Q2_2027`)**. Across all 12 answer-changing or band-breaching rival/wrong routes (Rows 15-26), **12/12 are cleanly closed by verbatim governing-document pins and/or 60-month NAV conservation identities**. Zero `NO PIN FOUND` items remain.

### B.5 Convention Check (Searching Both Ways)

1. **`sigma_q` estimation window and weighting (full 5-year equal-weighted 63-session scaling):** **STATED** (double-pinned in `ima_fee_addendum_2026.pdf` Table 1 & Sec 3(iv) and `ic_year_end_minutes_2026_12.txt` Sec 2). Searched all 5 documents for any contrary line licensing EWMA, GARCH, trailing 1-3 year windows, or historical signal volatility: **none found**.
2. **`D_bar_1x` deployed equity capital basis (overall 5-year mean daily deployed 1.0x equity capital):** **STATED** (`ima_fee_addendum_2026.pdf` Sec 3(iii) & `fund_admin_accounting_operations_memo_2026.docx` Sec 2). Furthermore, minor operationalizations (all-1,264 dates `358.74M` vs 1,263 prior-close dates `358.73M`, or calendar-quarter mean deployed capital shifting returns by `<= 0.41 bps`) all stay well inside bands and preserve `Q2_2027` sole clearance. No contrary line found.
3. **Domestic ASX equity mandate scope (without naming distractors):** **STATED** (`ic_year_end_minutes_2026_12.txt` Sec 3: `"single-mandate domestic Australian equity fund... non-equity asset classes and external industry benchmarks sit outside the Fund's mandate reporting boundary"`). Verified via automated scan that zero distractor names (`austraclear`, `apra`, `sydney_fx`, `forward_points`, `fixed_income`, `mysuper`) appear in any of the four Bennelong/Link/Macquarie governing documents. Meanwhile, `apra_superannuation_benchmark_notice_2026.pdf` is transparently an external APRA MySuper YFYS notice with zero reference to Bennelong, `asx_austraclear_fixed_income_roll_2026.csv` is fixed-income repo rolls, and `sydney_fx_hedging_forward_points_2026.csv` is non-equity FX forward quotes not present in the AUD-reconciled NAV books. No contrary line found.
4. **Split-adjusted returns in Step 3:** **STATED + FORCED** (`fund_admin_accounting_operations_memo_2026.docx` Sec 2(b) + universal financial standard practice + price-jump data verification). No contrary line found.
5. **Step 1.3 monthly NAV rounding:** **FORCED BY DATA IDENTITY** (cent-rounded daily financing + `AUD 14,880.95` daily fixed fee explicitly stated in `ima_fee_addendum_2026.pdf` Table 1 & Sec 2 closes all 60 audited monthly statements within `AUD 0.009745 <= AUD 0.01`, with unrounded variants also closing within `AUD 0.06` / `AUD 0.10` and zero impact on Step 1's bottom-up capital alpha `247.87 bps/qtr` or deployed capital `AUD 358.73M`).
6. **ATO 45-clear-day FIFO rule, 92 hedge overlaps, open-lot cutoff (`2026-12-30`), and prime-broker lender domicile:** **STATED + FORCED** (`fund_admin_accounting_operations_memo_2026.docx` Sec 3 table + `prime_broker_financing_agreement_2026.pdf` Sec 1-2 + exact `AUD 0.000000M` fill-replay and NAV closure). No contrary line found.

### B.6 Prompt-Instruction Replay

- Sentence 1 (*"What quarterly volatility-targeted net excess returns should Bennelong Systematic Equities project across FY2027 for its flagship ASX market-neutral mandate, and which quarters will clear the contractual performance-fee hurdle?"*): Literal solver applies `ima_fee_addendum_2026.pdf` Sec 3 over domestic ASX equity files (`ic_year_end_minutes_2026_12.txt` Sec 3) and compares Q1-Q4 net excess returns against `+195.0 bps/quarter (inclusive)`. Author does the exact same (`Q2_2027` sole clear). **PASS.**
- Sentence 2 (*"Put the quarterly forecast table with uncertainty ranges in a CSV for the reporting feed and ship a reproducible Python script that builds it from the archive."*): Literal solver ships CSV reporting feed with quarterly forecast + uncertainty ranges and reproducible Python script. Author specifies `fy2027_quarterly_net_return_forecast.csv` and `bennelong_fy2027_backtest_forecast.py` and commits every forecast point and uncertainty range in `Combine`. **PASS.**
- Sentence 3 (*"Back it up with a linked Excel workbook detailing the reconciled capital return baseline and average deployed equity capital, quarterly net dividend carry, forward active volatility path, and compounded annual return."*): Literal solver ships linked Excel workbook detailing all four asked blocks. Author specifies `bennelong_fy2027_strategy_forecast.xlsx` and provides every asked figure with units and bands. **PASS.**

### B.7 Margin Robustness

- **Decision threshold:** `+195.00 bps/quarter` (inclusive).
- **Clearing quarter (`Q2_2027`):** Baseline `+219.47 bps` (`+24.47 bps` above hurdle).
  - Single-fork valid routes (Rows 1-14): `[+216.32, +226.45 bps]` (spread `10.13 bps`; gap `24.47 > 2 * 10.13 = 20.26 bps`, robust).
  - 75-combination Cartesian valid-route envelope: `[+213.51, +230.94 bps]` (spread `17.43 bps`; worst-case valid route clears `+195.0` by `+18.51 bps`).
  - Author uncertainty range: `[+212.10, +232.62 bps]` (lower bound clears `+195.0` by `+17.10 bps`).
- **Nearest failing runner-up (`Q4_2027`):** Baseline `+175.54 bps` (`-19.46 bps` below hurdle).
  - Single-fork valid routes (Rows 1-14): `[+172.80, +178.48 bps]` (spread `5.68 bps`; gap `19.46 > 2 * 5.68 = 11.36 bps`, robust).
  - 75-combination Cartesian valid-route envelope: `[+170.27, +181.56 bps]` (spread `11.28 bps`; highest valid route stays `-13.44 bps` below `+195.0`).
  - Author uncertainty range: `[+168.65, +182.61 bps]` (upper bound stays `-12.39 bps` below `+195.0`).
- **Other failing quarters (`Q1_2027`, `Q3_2027`):** `Q1_2027` baseline `+145.46` (Cartesian max `+148.72`, `-46.28 bps` below); `Q3_2027` baseline `+151.15` (Cartesian max `+155.82`, `-39.18 bps` below).
- **Verdict on Margin:** PASS. **Zero** defensible variants cross `+195.0 bps` in any quarter, and every single-fork gap exceeds twice the single-fork spread. (Minor note under `improve` only: on worst-case simultaneous 3-step Cartesian combinations, Q2's `24.47 bps` gap and Q4's `19.46 bps` gap are slightly below twice the full Cartesian spreads of `17.43` and `11.28 bps`, though worst-case buffers remain `+18.51` and `-13.44 bps` respectively.)

### B.8 Computed, Then Declined & B.9 Reproducibility / Seed Stability

- **B.8:** N/A (pre-platform determinism pass; no model runs yet).
- **B.9:** PASS. The golden pipeline (Steps 1, 2, 3, and Combine) is 100% deterministic (no stochastic sampling, bootstrap, or random splits required to compute the point estimates or valid-route uncertainty ranges). Verified separately that the non-golden GBR squared-return diagnostic in Step 3.4 is identical across seeds `42`, `7`, and `123` (`314.80 bps`), and deterministic valid-route ranges stay strictly on the `Q2_2027`-only side.

### B.10 Data Anomalies and B.11 Giveaways

- **B.10 (Data anomalies):** PASS. Zero duplicate primary keys across all structured tables; zero share or dividend reconciliation breaks; single open tax lot (`LOT-2026-51696`) explicitly pinned by `fund_admin_accounting_operations_memo_2026.docx` Sec 3 (`30 December 2026`) and insensitive to inclusive/exclusive boundary (`13` vs `12` days, both `<< 45`); all 92 hedge windows pairwise disjoint within sector; only non-key operational log strings have organic `1%-3%` nulls; all 195 FY2027 target-weight tickers have complete `1,264`-session price histories.
- **B.11 (Giveaways):** PASS. Automated scan across all 5 narrative documents confirmed zero occurrences of any deciding figure (`247.87`, `358.73`, `-1.0435`, `-1.7419`, `478.31`, `422.60`, `349.84`, `450.70`, `219.47`, `709.59`) or the committed call (`Q2_2027` sole clearing quarter), and no shipped script or pre-built deliverable copy exists in `inputs/`.

### B.12 Determinism Decision

**`pinned`**. Every answer-changing or band-breaching alternative has a verbatim governing-document pin and/or forced accounting identity, the convention check found zero unstated or contradicted rules, the prompt-instruction replay matched literally, zero defensible variants cross the `+195.0 bps` threshold, the computation is fully deterministic, and zero giveaways exist.

---

## Gates A to E (House Determinism Supplement)

- **Gate A (Solution correct given shipped files):** **PASS.** Every deciding figure, band, supporting count, 60-month NAV closure rounding residual (`<= AUD 0.01`, `<= AUD 0.06`, `<= AUD 0.10`, BS error `AUD 0.000000`), independent FIFO fill replay (`AUD 0.000000M`), valid routes VR1-VR6 (including VR6 `0.4032 bps <= 0.41 bps`), and wrong-approach comparisons reproduce directly from the 18 shipped files. Grain honored throughout (daily holdings/prices, event-level fills/corporate actions, tranche-level FIFO lots, `EX_DIV_ALLOC` vs `WEEKLY_SNAPSHOT` borrow rows).
- **Gate B (Every decisive fact and value present in shipped files):** **PASS.** Every operative parameter (Base Capital AUD 250M, 8% / 400 bps vol target, 1.25x cap, 37.5 bps / AUD 14,880.95 fixed fee, +195.0 bps inclusive hurdle, 20% perf fee, 63 sessions/quarter, 4.20 bps + 10% GST with 75% RITC = 4.305 bps, CDI/FX formula, 45-clear-day primary qualification window + hedge overlaps + 30 Dec 2026 open-lot rule, 42 bps stock loan, floored RBA - 150 bps rebate, `AU_RESIDENT_SUPER` vs `OFFSHORE_EXEMPT` 30/70 manufactured franking, full 5-year equal-weighted target-portfolio volatility, domestic equity scope) verified directly in XML/PDF tables and prose of the shipped governing documents. Gate B vocabulary check confirmed every distinctive term in Final Recommendation (`Bennelong`, `ASX`, `Market-Neutral`, `Q1_2027`..`Q4_2027`, `performance-fee hurdle`, `capital-trading alpha`, `deployed`, `franking`, `active volatility`, `sector-neutral`) appears directly in shipped documents.
- **Gate C (Uniquely forced, no defensible alternative):** **PASS.** All 14 defensible alternatives stay within bands and preserve `Q2_2027` as the sole clearing quarter (`+18.51 bps` minimum Cartesian clearance in Q2, `-13.44 bps` maximum Cartesian runner-up in Q4). All 12 answer-changing or band-breaching rivals (including EWMA 0.94/0.97, 1-3 yr trailing windows, 20-qtr std, unadjusted splits, historical signal vol, Base Capital 250M, monthly NAV + fixed fee, cash-only carry, no-hedge / stock-avg / 100% franking) are cleanly ruled out by verbatim pins and data identities.
- **Gate D (Difficulty from analytical hardness, not ambiguity or semantics):** **PASS.** No planted objective conflict, no semantic lottery, and no hidden rule contradiction. All three independent steps require genuine institutional equity analytics (bottom-up multi-currency/CDI/RITC/takeover reconciliation, statutory ATO 45-clear-day FIFO + lender domicile tax accounting, and split-adjusted forward target-portfolio risk modeling under a structural break).
- **Gate E (Prompt unambiguous on decision, not method):** **PASS.** Prompt pins the entity, horizon (FY2027 quarterly + annual), decision (which quarters clear the contractual hurdle), and three deliverables (CSV with uncertainty ranges, reproducible Python script, linked Excel workbook with all four detail blocks) while leaving statistical/implementation method cleanly open.

---

## Audit Lines and Fix

- **Part A (Correctness):** `correct` (zero author errors; all deciding figures, counts, Step 1.3 rounding closure specs, VR1-VR6 including VR6 `0.4032 bps <= 0.41 bps`, and WA1/WA2 reproduced from raw inputs).
- **Part B (Determinism):** `pinned` (0 unpinned forks across 26 code-executed rows; all polished legal prose in `ima_fee_addendum_2026.pdf`, `ic_year_end_minutes_2026_12.txt`, `fund_admin_accounting_operations_memo_2026.docx`, `prime_broker_financing_agreement_2026.pdf`, and `apra_superannuation_benchmark_notice_2026.pdf` cleanly closes every answer-changing or band-breaching fork without naming distractors).
- **Rules 8-10:** `PASS` (zero template closeout, zero planted model-selection contests, genuine unified operational mirroring with mixed step kinds).
- **Gates A-E:** `A: PASS | B: PASS | C: PASS | D: PASS | E: PASS`.
- **Must-fix:** None.
- **Improve (advisory note only, non-blocking):** Under simultaneous worst-case 3-step Cartesian valid-route combinations, the `Q2_2027` margin (`+24.47 bps`) and `Q4_2027` margin (`-19.46 bps`) are slightly below twice their full Cartesian valid spreads (`17.43` and `11.28 bps`), though every single-fork gap exceeds `2x` spread and worst-case Cartesian clearance remains comfortably decisive (`+18.51 bps` in Q2, `-13.44 bps` in Q4).
- **Fix:** None required. Ready for `/approve` and platform run generation.

Verdict: DETERMINISTIC
Disposition: APPROVE
