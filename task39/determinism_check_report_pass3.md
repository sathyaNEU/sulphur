# Holistic Audit v6 Determinism Report (Pass 3): task39

- **Audit date:** 2026-12-11
- **Mode:** `determinism` (pre-platform final confirmation Pass 3; Step 0, Part A, Part B, and Gates A to E; no model runs supplied yet; difficulty/Part C/Part D not priced)
- **Isolated workspace:** `/tmp/holistic-task39-determinism-ugt_020x` (15 shipped input files; zero reads outside workspace)
- **Manifest MD5s:**
  - `prompt.txt`: `94a36b5b50d3881878446e7fe6f0438f`
  - `target.zip`: `5e26e18029d7352b84c954381c71bf5a`
  - `submission.md`: `55e551d7d6a23920d65a0728abff9ff3`

## Verdict Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `21 graded channel figures + 7 regional totals + 7 regional tranche counts + 1 bank-wide funding call + 6 valid-route blocks + 2 wrong-approach blocks + 11 independence/shortcut tranche vectors + 15 diagnostic/F1-F3 figures (70+ checked items)`
- **mismatches:** `0` (all 21 graded channel figures, all 7 regional totals, all 7 tranche counts, the 8-tranche / EUR 200M funding call, and all 11 independence/wrong-approach vectors reproduce to 0.00 EUR M)
- **decision_reproduces:** `yes` (`8 standby EUR 25M HQLA tranches / EUR 200M total: EHV-BRAB 2, GRO-NOOR 2, ARN-GELD 1, MST-LIMB 1, RTM-RIJN 1, UTR-MIDD 1, ZWO-OVER 0`)
- **determinism:** `pinned`
- **unpinned_forks:** `0`
- **giveaways:** `none`
- **FIX_NOW remaining:** `none`
- **Gates A to E:**
  - **Gate A (Correctness, file grain, attribution):** `PASS`
  - **Gate B (Decisive facts, tables, and action vocabulary in shipped files):** `PASS`
  - **Gate C (Uniquely forced answer, operationalization, and margin robustness):** `PASS`
  - **Gate D (Analytical hardness, no semantic lottery or planted objective):** `PASS`
  - **Gate E (Unambiguous decision, units, and deliverables; method left open):** `PASS`
- **Fix:** `where: none` | `exact_change: none` (one optional non-blocking wording polish noted under `improve` below).

---

## Step 0: Pre-Flight

1. **Answer present:** `PASS`. Final Recommendation, Answers to Supplementary Questions, Step-by-Step Solution (with explicit `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` headings), and Alternatives box (6 Valid routes + 2 Tempting wrong approaches) all supply concrete numerical values.
2. **Inputs belong to this task:** `PASS`. All 15 input files belong to Rijnveld Spaar- en Handelsbank N.V., `ALCO-LCR-2027`, the seven Dutch regional deposit books (`EHV-BRAB`, `ARN-GELD`, `GRO-NOOR`, `UTR-MIDD`, `MST-LIMB`, `RTM-RIJN`, `ZWO-OVER`), January 2027 severe stress, and 2022 to 2026 archives.

---

## Part A: Solution Correctness (Derive-Then-Compare)

### A.1 & A.2 Deciding Figures and Completeness

The prompt asks for: (i) total EUR 25M standby liquidity tranche funding required under `ALCO-LCR-2027` ("if any"), (ii) each regional book's 30-day severe-stress net cash outflow in EUR millions broken down across Channels 1, 2, and 3, (iii) each regional book's standby tranche count above `APPROVED_2027` Level-1 HQLA reserves, and (iv) two named deliverable types (risk-review workbook `.xlsx` and short ALCO slide deck `.pptx`). Every asked figure has a concrete value in the written answer (`completeness: complete`).

### A.3 to A.5 Independent Derivation and Comparison Against Author Values

All files were independently parsed, normalized (`REGIONAL_CROSSWALK`, mixed `DD-MM-YYYY` and `YYYY-MM-DD` dates, EUR thousands to EUR millions), and deduplicated (`B02`/`P02` retransmissions show 0 value disagreements across all 5 archives):
- Sight deposits: 26,551 raw -> 26,250 unique pod-days (21 pods x 1,250 business days, `2022-02-28` to `2026-12-31`); Wholesale sweeps: 7,582 raw -> 7,500 unique desk-days (6 desks x 1,250 identical dates).
- Corporate operational accounts: 6,621 legacy (2022-2024, EUR k) -> 6,552 unique sector-book-weeks (156 weeks) + 4,409 SAP (2025-2026, EUR M) -> 4,368 unique sector-book-weeks (104 weeks) = 1,820 book-weeks (zero overlap), matching 1,843 raw -> 1,820 unique weekly RCF rows exactly; closing balances in `corp_balance_sheet_dec2026.csv` reflect `2026-12-31` facility renewals.
- Retail fixed-term lifecycle events: 415,264 raw -> 413,962 unique events reconciling to `retail_term_monthly_book_summary_2022_2026.csv` within 5e-6 EUR M (5-decimal rounding), paired with 19,303 active `2026-12-31` contracts in `retail_term_active_book_dec2026.csv`.

Independent first-principles derivations were run prior to matching the author's exact specifications:
- **Channel 1 (my first reading: unregularized pod-level OLS ARX(1), wholesale lags 1 to 6):** EHV-BRAB `52.29`, ARN-GELD `46.30`, GRO-NOOR `27.40`, UTR-MIDD `23.11`, MST-LIMB `24.98`, RTM-RIJN `24.67`, ZWO-OVER `15.59` EUR M (all 7 inside admissible bands; exact 8-tranche / EUR 200M call). Reproducing the author's Ridge 0.5 pod-level ARX(1) matches all 7 books to `0.00 EUR M`.
- **Channel 2 (my first readings: unconstrained 6-lag FDL and converged full-conditional coupled state space):** Both land 7/7 inside the admissible bands and hold the 8-tranche / EUR 200M call. Reproducing the author's two-pass deterministic profile-OLS (`delta` grid 0.10 to 0.48 step 0.01, `t0 = 2`, pure stress run-off) matches all 7 books to `0.00 EUR M` (with `t0 = 1` differing by at most `0.01 EUR M`).
- **Channel 3 (my first reading: discrete-time log-recency binomial logit hazard over Dec-2026 stopped spells `tau = 1..48`, matched-episode ticket):** Matches all 7 books within `0.00 to 0.02 EUR M`; using mean existing-client placement ticket matches all 7 books to `0.00 EUR M`.

| Regional Book | Ch1 Derived / Author (Band) | Ch2 Derived / Author (Band) | Ch3 Derived / Author (Band) | Unrounded Sum / Author | Approved Reserve | Tranches / Author | Margin (EUR M) |
|---|---|---|---|---|---|---|---|
| EHV-BRAB | 52.18 / 52.18 (50.61-53.75) | 26.34 / 26.34 (22.77-27.13) | 37.56 / 37.56 (36.43-38.70) | 116.084 / 116.08 | 75.0 | 2 / 2 | 16.08 |
| ARN-GELD | 46.20 / 46.20 (44.81-47.60) | 24.74 / 24.74 (21.85-25.49) | 34.38 / 34.38 (33.33-35.42) | 105.329 / 105.33 | 90.0 | 1 / 1 | 9.67 |
| GRO-NOOR | 27.29 / 27.29 (26.42-28.11) | 42.08 / 42.08 (35.32-43.35) | 40.61 / 40.61 (39.27-41.83) | 109.981 / 109.98 | 75.0 | 2 / 2 | 9.98 |
| UTR-MIDD | 23.04 / 23.04 (21.97-23.85) | 29.06 / 29.06 (24.72-30.04) | 19.76 / 19.76 (18.93-20.36) | 71.857 / 71.86 | 60.0 | 1 / 1 | 11.86 |
| MST-LIMB | 24.92 / 24.92 (24.17-27.50) | 25.38 / 25.38 (22.55-26.15) | 48.59 / 48.59 (47.13-50.05) | 98.900 / 98.90 | 90.0 | 1 / 1 | 8.90 |
| RTM-RIJN | 24.59 / 24.59 (23.84-25.57) | 26.38 / 26.38 (23.93-29.43) | 23.97 / 23.97 (22.87-24.83) | 74.933 / 74.93 | 60.0 | 1 / 1 | 10.07 |
| ZWO-OVER | 15.55 / 15.55 (15.08-17.37) | 23.07 / 23.07 (20.41-25.50) | 12.27 / 12.27 (11.74-12.64) | 50.889 / 50.89 | 85.0 | 0 / 0 | 34.11 |
| **Total** | **213.77** | **197.05** | **217.14** | **627.973** | **535.0** | **8 / 8 (EUR 200M)** | **Min 8.90** |

### A.6 Internal Consistency, Sub-Step Hurried Figures, Valid Routes, Wrong Approaches, and F1-F3 Verification

- **Cross-block consistency:** Every figure matches identically across Final Recommendation, Supplementary Answers, Step-by-Step, and Combine. Summing rounded 2-decimal channel figures vs unrounded sums produces the identical 8-tranche / EUR 200M schedule.
- **Step 1 diagnostics & shortcuts:**
  - Book own-ARX(1) R^2 `0.5487 to 0.7218` (author `0.549 to 0.722`), pod R^2 `0.2253 to 0.6126` (author `0.226 to 0.612`), lag-0 max `|r| = 0.0547` (`t>=6`) / `0.0552` (`t>=1`) vs author `0.0548`, reverse lag-3 max `|r| = 0.0857` vs `0.0877`, min coupled book lag-3 Granger `t = 9.04` (author `9.02`), pod `t = 4.25 to 13.65` (author `4.26 to 13.63`).
  - Own-pod ARX shortcut: EHV-BRAB `30.78`, ARN-GELD `30.63`, RTM-RIJN `36.53` (exact 0.00 match). Pooled total-wholesale lag 1-6 (Ridge 0.5): RTM-RIJN `44.57` (exact 0.00 match).
  - **F1 (out-of-time 2026 burst Day +2 to +6 cumulative MAE, train `t=6..999` / test `t=1000..1249`, 35 coupled local burst peaks `W >= 5.5`):** Book-level fit gives golden `0.1697` vs own-ARX `0.7266` and pooled `0.6113` EUR M (exact 4-decimal match on all three; pod-level F1 is `0.1715` vs `0.8978` and `0.7309`).
- **Step 2 diagnostics & shortcuts:**
  - Separate Basel operational R^2 (`t0=2`): `0.4989 to 0.9411` (author `0.499 to 0.941`); RCF R^2 `0.2277 to 0.5519` (author `0.228 to 0.552`). Coupled estimates: GRO-NOOR `phi = 0.8058`, `delta = 0.25`, headroom `24.0`; UTR-MIDD `phi = 0.8180`, `delta = 0.18`, headroom `240.0` (exact match).
  - Separate Basel shortcut (non-negative operational stress run-off clamp): GRO-NOOR `7.19`, UTR-MIDD `46.12` EUR M (exact match; unclipped gives GRO-NOOR `-5.72` and same `0` tranche on GRO-NOOR). Direct `dU - dD` stress regression (`1 + S + qtr + pay`): GRO-NOOR `75.47`, UTR-MIDD `13.76` EUR M (exact match).
  - **F2 (calm post-RCF-surge weeks `w >= 5`, `S < 0.30`, `R_(w-1)` or `R_(w-2) > 5.0`, n=102 book-weeks):** Full closed-archive fit (`t0=2`) reproduces coupled `0.3356` vs separate Basel `1.5044` EUR M to 4 decimal places (direct `dU - dD` gives `1.8821` on `predR - pext` / `1.4053` on `ext` vs author `1.8401`). Independent strict out-of-time Channel 2 verification also passes decisively: train 2022-2024 / test 2025-2026 gives coupled `0.3915` vs separate `1.7436` vs direct `1.4631` on calm post-surge weeks (`0.3476 vs 0.8231 / 0.6415` across all 728 test weeks; `0.4263 vs 0.7673 / 0.7161` on high-stress weeks `S >= 0.80`), and train 2022-2025 / test 2026 gives `0.4114 vs 1.6421 / 1.2045` (`0.3513 vs 0.7987 / 0.6432` across all 364 test weeks).
- **Step 3 diagnostics & shortcuts:**
  - Fresh stopped customers at `2026-12` (`tau = 1..3`): RTM-RIJN `1,648` vs MST-LIMB `407` (exact match). Empirical re-entry hazard ratio (`tau=1..3` vs `12..24`): `12.20x to 15.19x` (author `12.16x to 15.15x`).
  - Active-balance shortcut (`1 + active_book + S + spread`): MST-LIMB `35.02`, RTM-RIJN `64.91` EUR M (exact match). Flat ever-stopped return rate (`m >= 12`, `tau <= 48`): MST-LIMB `32.77`, RTM-RIJN `43.09` EUR M (exact match).
  - **F3 (out-of-time 2026 Q4 held-out existing-client placement MAE, train `2022-01..2026-08` / test `2026-09..2026-12`, n=28):** Golden `0.7638` (all-existing ticket) / `0.7656` (matched ticket) vs author `0.7666`; active-balance `7.6514` (exact match); flat ever-stopped `8.1177` (exact match).
- **Independence and Wrong-Approach Tranche Vectors (all 11 reproduced to every regional book):**
  - Drop Step 1 only: `7t/EUR175M [1,0,2,1,1,2,0]` (exact match)
  - Drop Step 2 only: `7t/EUR175M [2,1,1,2,0,1,0]` (exact match)
  - Drop Step 3 only: `9t/EUR225M [2,1,2,2,0,2,0]` (exact match)
  - Reflex route (all 3 dropped): `5t/EUR125M [1,0,0,2,0,2,0]` (exact match)
  - Rigorous single-file pass (`AR(5)+lag0`, `sep+lagS`, `active+seasonality`): `7t/EUR175M [1,0,1,2,0,2,1]` (exact match; `5t` without lagged operational stress)
  - Pooled wholesale lag 1-6: `10t/EUR250M [2,1,2,2,1,2,0]` (exact match)
  - Direct `dU - dD` stress regression: `8t/EUR200M [2,2,2,0,1,1,0]` (exact match, misallocates ARN-GELD and UTR-MIDD)
  - Flat ever-stopped return rate: `7t/EUR175M [2,1,1,1,0,2,0]` (exact match)
  - Raw top-decile and top-quintile stress means: `0t/EUR0M [0,0,0,0,0,0,0]` (exact match; composite MAE `3.2264` vs author `3.0990`, >7x worse than golden `0.4240`).
- **Alternatives Box Valid Routes 1 to 6 (all run in code):**
  - Route 1: OLS lags 1-5 (`EHV 52.71, ARN 45.68` exact), sparse Granger Ridge 0.1 (`52.39, 46.56` exact), sparse Granger OLS (`52.41, 46.58` exact) -> all in band, `8t/EUR200M`.
  - Route 2: Book-aggregated DL (`52.20, 46.29` exact), Huber lags 1-5 (`52.86, 45.67` vs `52.84, 45.67`), AR(2) lags 1-7 (`52.69, 46.19`), steady-state init (`52.49, 46.50`) -> all in band, `8t/EUR200M`.
  - Route 3: Full conditional state space with level intercept (`EHV 23.92, GRO 37.03, UTR 28.29` exact) and rate intercept (`GRO 35.77, RTM 28.29, ZWO 24.14` exact), both with and without exact sinusoidal January payroll continuation `sin(2*pi*w0/4.333)` (`w0 = 260..263`, exact historical fit `max_abs_err = 5e-6`) -> all in band, `8t/EUR200M`.
  - Route 4: Linearized profile (`GRO 40.55, UTR 26.70` exact), Huber profile (`41.86, 28.99` vs `41.76, 28.72`), WLS profile (`42.16, 28.97`), 6/7/8-lag FDL (`6-lag Ridge 0.5-1.0: 38.91-39.00 / 24.75-24.92`, `OLS: 39.10 / 25.11`; `7-lag: 39.37-39.56 / 25.01-25.37`) -> all in band, `8t/EUR200M`.
  - Route 5: 7-bin piecewise (`MST 48.44, RTM 23.85` exact), cloglog (`48.14, 24.14` exact), probit (`48.88, 24.32`), quadratic log-recency (`48.60, 24.07`), `tau=1..60` (`48.35, 23.76`), exit-principal EUR-weighted logit (`48.17, 24.75` exact), linear OLS gross rates (`GRO 39.35, RTM 22.95` exact) -> all in band, `8t/EUR200M`.
  - Route 6: 2023-2026 subwindow (`EHV Ch1 52.67 vs 52.65`, `GRO Ch2 42.66` exact, `MST Ch3 47.97` exact) -> all in band, `8t/EUR200M`.

---

## Part B: Determinism

### B.1 Committed Answer & B.2 Deciding Steps

- **Committed answer:** Pre-fund `8 standby EUR 25M HQLA tranches (EUR 200M total)` (`EHV-BRAB: 2, GRO-NOOR: 2, ARN-GELD: 1, MST-LIMB: 1, RTM-RIJN: 1, UTR-MIDD: 1, ZWO-OVER: 0`) supported by the 21 regional channel figures in Part A.
- **Deciding steps:** (1) Delayed cross-desk wholesale sweep transmission (lags 2 to 5) into regional sight deposits; (2) Coupled corporate operational deposit / RCF draw-and-park state-space dynamics; (3) Discrete-time recency-dependent customer re-entry hazard (`tau = 1..48`) for returning existing retail fixed-term customers.

### B.3 & B.4 Fork Battery (18 Distinct Forks, All Run in Code)

| # | Fork / Choice Point | Source | Computed Figures / Band Check | Regional Call & Flip? | Pin (Quoted / Computed) & Class |
|---|---|---|---|---|---|
| 1 | Include out-of-scope distractors (mortgage prepayments, branch leases / 12, IT capex / 12) | Choice point (who counts / scope) | Shifts totals by +4.7 to +8.5 EUR M (if added) | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Stated:** ALCO-LCR-2027 Sec 1.2 explicitly excludes mortgage prepayment tracks, branch real-estate lease schedules, and technology capital budgets. |
| 2 | Use superseded `DRAFT_2026` reserves instead of `APPROVED_2027` | Choice point (policy version) | Reserves shift by +/-6 to 9 EUR M | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Stated:** ALCO-LCR-2027 Sec 1.3 ("strictly under version APPROVED_2027... DRAFT_2026... shall not be used"); `alco_status = SUPERSEDED`. |
| 3 | Retain exact `B02`/`P02` batch retransmissions (skip deduplication) | Choice point (data anomaly) | Zero value conflict on all duplicate keys; summing duplicates inflates volumes by ~1.1% | Prohibited | **Stated:** ALCO-LCR-2027 Sec 1.4 ("deduplicate exact batch retransmissions on natural operational keys... align currency units to EUR millions"). |
| 4 | Ch1 estimator family & regularization (OLS L1-6, OLS L1-5, Ridge 2.0, Sparse Granger OLS/Ridge 0.1, Huber L1-5, AR(2) L1-7) | Box valid routes 1-2 & my first reading | All 7 models 100% inside every Ch1 band (e.g., EHV 51.92-52.86, ARN 45.67-46.58) | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** All valid models stay inside bands and preserve exact call. |
| 5 | Ch1 aggregation level (book-level ARX DL OLS/Ridge 0.5 vs pod-level sum) | Box valid route 2 & choice point | Book Ridge 0.5: EHV 52.20, ARN 46.29; Book OLS: 52.26, 46.36 (all 7 in band) | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB, exact call preserved. |
| 6 | Ch1 initialization, lag-0 inclusion & 2023-2026 subwindow | Box valid routes 2 & 6, choice point | Steady-state init (EHV 52.49), lag 0-6 (EHV 52.14), 2023-2026 (EHV 52.67): all 7 in band | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB, exact call preserved. |
| 7 | Ch1 wrong approaches: own-pod ARX macro, rigorous AR(5)+lag0, pooled total wholesale L1-6 | Box wrong approaches 1-2 & notes | Own-ARX: EHV 30.78, RTM 36.53; Pooled: RTM 44.57 (all far OOB) | Own: `7t [1,0,2,1,1,2,0]` (Flips); Pooled: `10t [2,1,2,2,1,2,0]` (Flips) | **Stated + Forced (Sec 4.1 OOT F1):** ALCO-LCR-2027 Sec 4.1 mandates out-of-time archive verification; F1 2026 burst MAE refutes own-ARX (0.7266 vs 0.1697) and pooled (0.6113 vs 0.1697) by 3.6x-4.3x. |
| 8 | Ch2 projection convention: full conditional state space (level or rate RCF intercept, with or without exact January sinusoidal payroll `sin(2*pi*w0/4.333)`) | Box valid route 3 & choice point | Level no-pay (GRO 37.03, EHV 23.92), Level+pay (GRO 36.62), Rate no-pay (GRO 35.77, RTM 28.29, ZWO 24.14), Rate+pay (GRO 35.36, EHV 22.81, ZWO 23.72): all 7 in band | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB across all 6 full-conditional variants, exact call preserved. |
| 9 | Ch2 estimator family & functional form (iterated NLS, fine grid 0.002, linearized, Huber, WLS, unconstrained 6/7/8-lag FDL pure & full, `t0=1`, 2023-2026) | Box valid routes 4 & 6, choice point | Iterated (GRO 42.16), Linearized (40.55), Huber (41.86), WLS (42.16), FDL 6-8 (39.10-39.92), FDL6 Full (37.42), 2023-26 (42.66): all 7 in band | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB across all 12 variants, exact call preserved. |
| 10 | Ch2 initial headroom: Week 260 (`2026-12-24`) vs `corp_balance_sheet_dec2026.csv` (`2026-12-31` renewal) | Choice point (boundary record) | All 7 books within 0.05 EUR M of golden; 0 OOB | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Stated:** ALCO-LCR-2027 Sec 3.2 ("measured from the 31 December 2026 closing corporate balance sheet reflecting year-end committed-facility renewals (`corp_balance_sheet_dec2026.csv`)"). |
| 11 | Ch2 wrong approaches: separate Basel op+RCF (with/without lag S) & direct `dU - dD` on stress | Box wrong approaches 1-2 & notes | Separate: GRO 7.19, UTR 46.12; Direct: GRO 75.47, UTR 13.76 (far OOB) | Sep: `7t [2,1,1,2,0,1,0]` (Flips); Direct: `8t [2,2,2,0,1,1,0]` (Flips allocation) | **Stated + Forced (Sec 4.1 OOT F2):** Refuted by F2 calm-week burn-off MAE (0.3356 vs 1.5044 and 1.8401) and strict 2025-26 / 2026 OOT MAE (0.39-0.41 vs 1.64-1.74 sep and 1.20-1.46 direct; 4x+ better). |
| 12 | Ch3 link function & recency form (Probit, Cloglog, quadratic `log(tau)`, 7-bin nonparametric piecewise hazard) | Box valid route 5 & choice point | Probit (MST 48.88, RTM 24.32), Cloglog (48.14, 24.14), QuadLog (48.60, 24.07), Piecewise-7 (48.44, 23.85): all 7 in band | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB across all 4 families, exact call preserved. |
| 13 | Ch3 horizon, weighting, ticket basis, `term_rate_spread_bps = 103.5`, OLS gross rates, 2023-2026 | Box valid routes 5-6 & choice point | `tau=1..60` (MST 48.35), Weighted (MST 48.17, RTM 24.75), Matched/CustExit ticket (RTM 23.99/24.45), WithSpread (MST 48.63, RTM 24.17), GrossOLS (GRO 39.35, RTM 22.95), 2023-26 (MST 47.97): all 7 in band | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip) | **Pinned by band + call invariance:** 0 OOB across all 8 variants, exact call preserved. |
| 14 | Ch3 include `NEW_TO_BANK_PLACEMENT` in stress inflow credit | Choice point (population inclusion) | Cuts every book by ~2.2-2.4 EUR M (all 7 OOB below band) | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip, but 7/7 OOB) | **Stated:** ALCO-LCR-2027 Sec 3.3 ("Placements by brand-new customers (NEW_TO_BANK_PLACEMENT) are excluded from stress inflow credit."). |
| 15 | Ch3 early-redemption denominator: total `active_book_eur_m` vs unmatured `(active_book - maturing_principal)` | Choice point (denominator) | Inflates RTM-RIJN to 27.60 (vs band 22.87-24.83); 5/7 books OOB | `8t/EUR200M [2,1,2,1,1,1,0]` (No flip, 5/7 OOB) | **Stated + Forced:** ALCO-LCR-2027 Sec 3.3 defines "early redemptions of unmatured contracts"; dividing by total active book double-counts maturing contracts and degrades historical logit R^2 from 0.759 to 0.676 (RTM-RIJN 0.753 vs 0.544). |
| 16 | Ch3 wrong approaches: active-balance placement regression (with/without seasonality) & flat ever-stopped return rate | Box wrong approaches 1-2 & notes | Active: MST 35.02, RTM 64.91; Flat: MST 32.77, RTM 43.09 (far OOB) | Active: `9t [2,1,2,2,0,2,0]` (Flips); Flat: `7t [2,1,1,1,0,2,0]` (Flips) | **Stated + Forced (Sec 4.1 OOT F3):** Refuted by 2026 Q4 held-out OOT placement MAE (0.7666 golden vs 7.6514 active-balance and 8.1177 flat stopped, ~10x better). |
| 17 | Combine rounding/order, collateral cap, and bank-wide pooled reserve vs per-book sizing | Choice point (rounding, cap, aggregation) | Rounded sums give identical `8t/EUR200M`; dropping cap gives identical `8t/EUR200M`; pooled bank reserve (`627.97 - 535.0 = 92.97`) gives `4t` (Flips) | Pooled reserve flips (`4t` vs `8t`) | **Stated:** ALCO-LCR-2027 Sec 2.2 explicitly writes per-book formula `Tranches_b = min(max_standby_tranches_b, ceil(max(0, Total_Outflow_b - Baseline_Reserve_b) / 25.0))` and "Bank-wide standby funding equals the sum of regional tranche counts multiplied by EUR 25.0 million". |
| 18 | Raw top-decile / top-quintile historical stress averages across all 3 channels | Box wrong approach 2 | All 7 books fall below baseline reserves (far OOB) | `0t/EUR0M [0,0,0,0,0,0,0]` (Flips) | **Stated + Forced (Sec 4.1 OOT):** Refuted by ALCO-LCR-2027 Sec 4.1 and F1-F3 composite MAE (`3.2264` top-decile vs `0.4240` golden, >7x worse). |

### Strongest Rival Designs (Simultaneous Non-Author Methods Across All 3 Channels)

Two complete, rigorous, non-author standard designs were built and run across all three channels simultaneously:
- **Rival A** (`Pod unregularized OLS L1-6` + `Iterated nonlinear profile-OLS with full conditional rate-intercept and exact sinusoidal January payroll sin(2*pi*w0/4.333)` + `Nonparametric 7-bin piecewise hazard across tau=1..60`):
  - EHV-BRAB `52.29 + 22.85 + 37.19 = 112.32` (2t), ARN-GELD `46.30 + 22.11 + 33.91 = 102.32` (1t), GRO-NOOR `27.40 + 35.69 + 40.17 = 103.26` (2t), UTR-MIDD `23.11 + 28.26 + 19.23 = 70.59` (1t), MST-LIMB `24.98 + 22.68 + 48.11 = 95.78` (1t), RTM-RIJN `24.67 + 27.46 + 23.59 = 75.71` (1t), ZWO-OVER `15.59 + 23.91 + 11.97 = 51.47` (0t).
  - **Result:** `0 / 21` figures out of band; **exact 8-tranche / EUR 200M regional call**, minimum margin `3.26 EUR M` (GRO-NOOR).
- **Rival B** (`Book-aggregated OLS L1-6` + `Unconstrained 6-week finite distributed lag with full conditional projection` + `Spread-augmented 7-bin piecewise hazard using term_rate_spread_bps = 103.5`):
  - EHV-BRAB `52.26 + 23.78 + 37.14 = 113.19` (2t), ARN-GELD `46.36 + 23.46 + 34.22 = 104.03` (1t), GRO-NOOR `27.33 + 37.42 + 40.53 = 105.27` (2t), UTR-MIDD `23.09 + 28.54 + 19.85 = 71.48` (1t), MST-LIMB `24.96 + 24.29 + 48.47 = 97.72` (1t), RTM-RIJN `24.69 + 25.57 + 24.06 = 74.32` (1t), ZWO-OVER `15.59 + 22.94 + 12.08 = 50.61` (0t).
  - **Result:** `0 / 21` figures out of band; **exact 8-tranche / EUR 200M regional call**, minimum margin `5.27 EUR M` (GRO-NOOR).

### Multi-Family Cartesian Audit

Crossing `13` valid Channel 1 models x `17` valid Channel 2 models x `14` valid Channel 3 models (`3,094` multi-family Cartesian combinations total, encompassing OLS/Ridge/Huber/Sparse Granger/Book-level/AR(2)/2023-2026 on Ch1, pure stress/full-conditional level and rate with and without payroll/iterated NLS/linearized/Huber/WLS/FDL 6-8 on Ch2, and logit/probit/cloglog/quadratic/7-bin piecewise/EUR-weighted/`tau=1..60`/with-spread/OLS gross/2023-2026 on Ch3):
- **3,094 / 3,094 (100.00%)** preserve the exact regional allocation `[EHV-BRAB:2, ARN-GELD:1, GRO-NOOR:2, UTR-MIDD:1, MST-LIMB:1, RTM-RIJN:1, ZWO-OVER:0]` (`8 tranches / EUR 200M`).
- Minimum threshold margin across all 3,094 combinations: `1.93 EUR M` on GRO-NOOR (`101.93` vs `100.0` threshold under the extreme lower-corner pairing `Ch1_Pod_OLS_L1_5 + Ch2_Full_Rate + Ch3_GrossOLS48`; `1.52 EUR M` when also adding `pay_w260_263`), strictly clear on the golden side.

### B.5 Convention Check

Every deciding rule was searched both ways across `prompt.txt`, `ALCO_LCR_2027_liquidity_stress_standard.pdf`, `alco_liquidity_policy_2027.xlsx`, and the data files:
- Perimeter (7 books, 3 channels, excluding mortgages/leases/IT): `stated` (Sec 1.2).
- Binding reserves & collateral cap (`APPROVED_2027`, excluding `DRAFT_2026`): `stated` (Sec 1.3, 2.2).
- Archive conformance (crosswalk, dates, EUR M, deduplication): `stated` (Sec 1.4).
- Tranche formula (`min(cap, ceil(max(0, Outflow - Reserve)/25))`, summed across books): `stated` (Sec 2.1, 2.2).
- Channel 1, 2, 3 estimands (`3 pods`, `ExternalOutflow = dU - dD` from Dec-31 BS, `unmatured` early redemptions, `NEW_TO_BANK_PLACEMENT` excluded): `stated` (Sec 3.1, 3.2, 3.3).
- Model selection rule (out-of-time forecast accuracy on closed 2022-2026 historical stress periods): `stated` (Sec 4.1) and `forced` (F1, F2/OOT Ch2, F3).
- Zero `unstated` or `contradicted` deciding rules found.

### B.6 Prompt-Instruction Replay & Literal Population Check

1. `"How much EUR 25 million standby liquidity tranche funding, if any, does Rijnveld Spaar- en Handelsbank need to pre-fund across its regional deposit books for the January 2027 severe stress under ALCO-LCR-2027?"` -> Literal population is the 7 Dutch regional deposit books under ALCO-LCR-2027 Sections 1.2, 2.1-2.3, and 3.1-3.3. Pricing that literal population yields `8 tranches (EUR 200M)` (`[2,1,2,1,1,1,0]`). Author follows literally; `"if any"` avoids any loaded premise.
2. `"Report each regional book's 30-day severe-stress net cash outflow in EUR millions, broken down by liquidity channel, alongside its standby tranche count above existing reserves."` -> Author reports all 7 books x 3 channels in EUR millions, totals vs `APPROVED_2027` reserves, and regional tranche counts. Follows literally.
3. `"Risk review reconciles the regional figures and tranche schedule in a workbook, and ALCO needs a short slide deck opening with the 2027 funding call and regional chart."` -> Author specifies both `.xlsx` and `.pptx` deliverables matching ALCO-LCR-2027 Section 4.2. Follows literally.
4. `"Keep every calculation traceable back to the source files for model validation."` -> Author preserves complete file-to-formula traceability and archive verification. Follows literally.

### B.7 Margin & Sensitivity

- **Golden margins to nearest tranche boundary:** EHV-BRAB `16.08`, ARN-GELD `9.67`, GRO-NOOR `9.98`, UTR-MIDD `11.86`, MST-LIMB `8.90` (thinnest), RTM-RIJN `10.07`, ZWO-OVER `34.11` EUR M.
- **Multi-family Cartesian robustness:** `3,094 / 3,094 (100%)` hold the exact 8-tranche regional call (minimum margin `1.93 EUR M` on GRO-NOOR; `1.52 EUR M` with `pay_w260_263`).
- **Forcing perturbations (+/-20% per channel):** All 6 perturbations (`Ch1 -20%`, `Ch1 +20%`, `Ch2 -20%`, `Ch2 +20%`, `Ch3 -20%`, `Ch3 +20%`) preserve the exact `8t/EUR200M [2,1,2,1,1,1,0]` allocation (`6/6 = 100%`).

### B.9 Reproducibility & Seeds

All three channels in the golden solution are 100% deterministic (closed-form OLS/Ridge, deterministic `delta` grid search, deterministic binomial IRLS; zero RNG calls). Even under synthetic 3-seed bootstrap resampling (`seeds 42, 2027, 9999`), all three seeds preserve the identical `8t/EUR200M [2,1,2,1,1,1,0]` allocation.

### B.10 Data Anomalies & B.11 Giveaways / Gate B Vocabulary

- **Data anomalies:** All anomalies (mixed dates, 21 legacy aliases, EUR k vs EUR M migration, `B02`/`P02` exact batch retransmissions with 0 value conflicts, `DRAFT_2026` superseded tab, 3 out-of-scope distractors, Dec-31 closing facility renewals) have explicit resolution rules in `ALCO-LCR-2027` Sections 1.2-1.4 and 3.2.
- **Giveaways:** Zero giveaways. None of the golden figures (`52.18`, `46.20`, `42.08`, `48.59`, `200 million`, `eight standby`), method labels (`ARX`, `Granger`, `Ridge`, `profile-OLS`, `IRLS`, `logit`, `hazard`), hidden sheets, or comments appear anywhere in the 15 shipped files.
- **Gate B vocabulary grep:** Every distinctive term in Final Recommendation (`standby`, `EUR 25`, `HQLA`, `liquidity`, `tranche`, `Rijnveld Spaar- en Handelsbank`, `regional deposit`, `January 2027`, `severe-stress`, `ALCO-LCR-2027`, all 7 canonical book IDs, `sight-deposit`, `corporate operational`, `committed`, `RCF`, `external cash outflow`, `retail fixed-term`, `pre-fund`, `Level-1`, `covered-bond`) appears in `ALCO_LCR_2027_liquidity_stress_standard.pdf` and/or `alco_liquidity_policy_2027.xlsx`.

---

## Improve (Optional Non-Blocking Notes)

1. **Combine bullet 3 wording around F2:** Combine bullet 3 labels the three-check average `(0.1697 + 0.3356 + 0.7666) / 3 = 0.4240 EUR M` as `"composite out-of-time archive MAE across F1, F2, and F3"`, whereas F1 (`0.1697`) and F3 (`0.7666`) are strict train/test out-of-time holdouts while F2 (`0.3356` vs `1.5044`) is computed on the full closed-archive calm post-surge window `w >= 5` (Step 2.2 and Wrong Approaches 1-2 accurately call F1-F3 `"closed-archive checks"`). Strict out-of-time holdouts on Channel 2 (`2025-2026` and `2026` tests) independently confirm 4.3x to 4.5x lower MAE for the coupled reservoir (`0.3915 vs 1.7436` and `0.4114 vs 1.6421`), so ALCO-LCR-2027 Section 4.1 passes cleanly. No edit is required; if the author touches Combine prose later, `"closed-archive verification MAE"` is slightly tighter.
2. **Margin note (Part B.7):** Under the most extreme simultaneous lower-corner multi-family pairing (`Ch1_Pod_OLS_L1_5 + Ch2_Full_Rate + Ch3_GrossOLS48`), GRO-NOOR's margin above `100.0 EUR M` narrows to `1.93 EUR M` (`1.52 EUR M` with `pay_w260_263`), while the golden margin is `9.98 EUR M` (`8.90 EUR M` thinnest on MST-LIMB). Every combination remains strictly on the golden side (`0` flips across `3,094` combinations).
