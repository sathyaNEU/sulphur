# Task 38 Determinism Audit Report (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 (determinism mode), 2026-12-12; `prompt.txt` `63916666f6cc12e68c1e6f7a3a432b9b`, `target.zip` `c924a3cd7b475242f51388f5242b26cf`, `submission.md` `2215819e2ef7e1e6f9c8eb5f2a52d11b`; workspace `/tmp/holistic-task38-determinism-gyhhgjnj` (12 input files, pre-platform pass, no runs yet).

## Executive Verdict

- **Verdict:** `NOT_DETERMINISTIC` (`NEEDS_FIX`)
- **Disposition:** `SEND_BACK` (surgical input-pack and mandate WHAT-pin fix required before live runs; no core analytical redesign needed; plus minor `FIX_NOW` edits to `submission.md` Alternatives Box)
- **correctness:** `pass_with_minor_notes` (all 10 suites across all 3 channels, all 12 supplementary figures, all 3 F1/F2/F3 archive checks, and all 7 single/pair/triple shortcut drops reproduce cleanly under the author's tier-level evaluation rule; 1 unstated/unreproducible shortcut claim in Alternatives Box: "generous over-correction elects Suite G at CHF 136.52 M")
- **figures_checked:** 84 (30 channel-suite projections + 10 combined totals + 12 supplementary figures and bands + 10 shortcut/decoy totals + 9 F1/F2/F3 archive discrepancy checks + 13 cleaning, fit, and sensitivity statistics)
- **mismatches:** 1 unreproducible Alternatives Box shortcut figure (Suite G CHF 136.52 M "generous over-correction", specification unstated); 3 trivial specification/rounding deltas inside bands (Step 1 local RD h=2.2 quadratic variant gives F=27.58/C=7.90 vs claimed 27.46/8.44; Step 3 2026-2027 WLS gives F=27.98 vs claimed 27.80; Step 2 independent RNG draw streams give F=26.10-26.16 and baseline 25.96% vs claimed 26.16 and 25.77%)
- **decision_reproduces:** `yes` under author's uniform vertical-tier point-mass rule (Suite F CHF 81.70 M to 81.74 M vs Suite J CHF 74.65 M to 74.67 M, margin +7.05 M to +7.07 M); **`NO` under 3 defensible Step 1 baseline/aggregation readings** (Forks M2, M3, M5 all flip the winner from Suite F to Suite C)
- **determinism:** `not_pinned`
- **unpinned_forks:** 1 structural Step 1 fork with 4 operationalizations (contradiction between December 2027 `cnp_merchant_monthly_2025_2027.csv` and `limmat_commercial_outlook_2028.xlsx`/`candidate_fraud_suites_2028.json` by -2.64 pp to +3.84 pp across the 6 decoy tiers, combined with unpinned merchant-level dispersion std=2.32-2.92 pp when evaluating the discontinuous crossing step function):
  - **Fork M2** (apply JSON `cnp_challenge_increment_pp` to actual Dec 2027 merchant `challenge_rate_pct` in CSV, volume-weighted): Step 1 Suite F = CHF 6.05 M, Suite C = CHF 16.46 M; 3-channel total flips call to **Suite C (CHF 67.87 M vs Suite F CHF 60.30 M)**.
  - **Fork M3** (apply JSON `cnp_challenge_increment_pp` to actual Dec 2027 CSV vertical-tier mean): Step 1 Suite F = CHF 18.99 M, Suite C = CHF 31.68 M; 3-channel total flips call to **Suite C (CHF 83.10 M vs Suite F CHF 73.23 M)**.
  - **Fork M5** (accept Excel/JSON `dec_2027_deployed_3ds2_pct` as tier mean, preserve empirical Dec 2027 within-tier merchant dispersion std~2.6 pp recentered to that mean, and add `cnp_challenge_increment_pp`, respecting Jensen's inequality on `I(x >= R)`): Step 1 Suite F = CHF 6.40 M, Suite C = CHF 13.91 M; 3-channel total flips call to **Suite C (CHF 65.71 M vs Suite F CHF 60.89 M)**.
  - **Fork M4** (reset actual Dec 2027 CSV merchants to uniform JSON `cnp_target_3ds2_challenge_rate_pct`): Step 1 Suite F = CHF 19.22 M (7.40 M outside band 26.62-28.28), Suite C = CHF -0.21 M (7.63 M outside band 7.42-8.64); total stays Suite F (CHF 73.46 M vs Suite J CHF 66.41 M) but every Step 1 graded figure leaves its band.
- **giveaways:** `none` (0 method leaks and 0 recommendation/figure giveaways across all 12 input files, including raw PDF bytes and Excel XML)
- **Part C verdict:** `PASS` (3 genuinely independent hard steps; every single-step and pairwise drop flips the winner; v6 rubric 15/25/25/25/10 prices any 2 lost steps at 0.35 < 0.50 and reflex at 0.10)
- **Part D verdict (`OS-01`..`OS-55`):** `CLEAR_WITH_OS49_WATCH` (Step 1 `response_at_crossing_point` CLEAR of `OS-50`/`OS-05`; Step 3 `turnover_not_stock_driver` CLEAR of `OS-55`/`OS-24`/`OS-29`; Step 2 `queue_or_capacity_replay` analytically distinct from `OS-49` because textbook endogenous hour-of-day Erlang-C queueing ALSO fails identically to static at 84.99% vs 26.31% observed due to sub-hourly micro-burst clustering, though flagged with an explicit `OS-49` reviewer-adjacency watch note because `OS-49` explicitly cites "a queue, waiting times, network load")

---

## Step 0: Pre-Flight (Completeness, Input Parity, and Giveaways)

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (CSV ranking, 12 graded stream figures with explicit bands, backup workbook description), Step-by-Step (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes, 2 wrong approaches) all contain concrete computed values.
2. **Input parity:** PASS. All 12 files in `inputs/` match Limmat Merchant Clearing AG (Zurich/Basel, Switzerland, Mandate `LMC-BRM-2028-03`, as-of 31 December 2027, 2025-2027 operational records, 2028 evaluation, CHF M, Suite A through Suite J):
   - `limmat_board_risk_mandate_2028.pdf` (65.4 KB, 2 pages; extracted both visually/OCR and raw bytes)
   - `candidate_fraud_suites_2028.json` (17.3 KB; 10 suites, Dec 2027 baseline, CHF 8.5 M envelope)
   - `limmat_commercial_outlook_2028.xlsx` (10.6 KB; 3 sheets: `CNP_Volume_2028`, `BustOut_Outlook_2028`, `Wire_Corridor_Notes`; verified all cells and formulas)
   - `cnp_merchant_monthly_2025_2027.csv` (26,602 rows), `swiss_scheme_quarterly_telemetry.csv` (204 rows)
   - `instant_wire_alerts_2025_2027.csv` (35,042 rows), `recall_settlement_log_2025_2027.csv` (24,804 rows), `desk_shift_roster_2028.csv` (168 rows)
   - `portfolio_bustout_monthly_2025_2027.csv` (1,457 rows), `merchant_lifecycle_events_2025_2027.csv` (111,651 rows)
   - Unlabelled distractors excluded by Mandate Section 1.3: `scheme_interchange_rebates_2027.csv` (240 rows, CHF 6.50 M rebates) and `zurich_hq_office_leases_2027.csv` (180 rows, CHF 4.74 M facility rent).
3. **Giveaways and method-leak audit (`limmat_board_risk_mandate_2028.pdf` and all 12 files):** PASS. Raw-byte scan of `limmat_board_risk_mandate_2028.pdf` and XML scan of `limmat_commercial_outlook_2028.xlsx` returned zero hits for any golden figure (`81.74`, `27.45`, `26.16`, `28.12`), any suite recommendation, or any statistical/modeling hint (`TWFE`, `spline`, `Erlang`, `FIFO`, `Huber`, `WLS`, `OLS`, `churn`, `opening`, `closure`, `crossing`, `benchmark`, `micro-burst`, `logistic`, `Weibull`, `seed`, `380401`). Mandate Section 3.2 specifies the operational SOP ("analysts pick up flagged alerts strictly in arrival-time order and complete any review already in progress prior to shift handover under the published 2028 hourly staffing roster") as a clean business-rule WHAT pin without hinting at micro-burst queuing or decay functions. Mandate Section 4.1 ("remain consistent with observable historical dynamics across the closed 2025 through 2027 operational archives rather than rely solely on summary in-sample fit") states a general governance principle with zero method leak.

---

## Part A: Independent Recomputation and Correctness Audit

All figures below were independently derived in Python (`python3 -I`) directly from `inputs/` before comparing with the author's written blocks.

### A.1 Data Cleaning and Reconciliation Counts

| Dataset | Raw Rows | Dedup Dropped | Out-of-Scope Dropped | Clean In-Scope Rows | Author Claim | Match |
|---|---:|---:|---:|---:|---:|---|
| `cnp_merchant_monthly_2025_2027.csv` | 26,602 | 337 | 345 (300 INACTIVE_PRE25, 23 TEST_SANDBOX, 22 CANCELLED) | 25,920 (720 merchants x 36 mo) | 25,920 (-337 dup, -345 excl) | EXACT |
| `instant_wire_alerts_2025_2027.csv` | 35,042 | 416 | 0 | 34,626 | 34,626 (-416 retries) | EXACT |
| `recall_settlement_log_2025_2027.csv` | 24,804 | 246 | 0 | 24,558 (0 sym-diff vs legacy baseline cutoffs; 0 FIFO violations) | 24,558 (-246 retries; 0 FIFO viol) | EXACT |
| `portfolio_bustout_monthly_2025_2027.csv` | 1,457 | 17 | 0 | 1,440 (40 sub-portfolios x 36 mo) | 1,440 (-17 dup) | EXACT |
| `merchant_lifecycle_events_2025_2027.csv` | 111,651 | 1,201 | 1,260 (1,200 INACTIVE_PRE25, 30 TEST_SANDBOX, 30 CANCELLED) | 109,190 (max mid-stock residual 0.0000) | 109,190 (-1,201 dup, -1,260 excl; resid 0.0000) | EXACT |

Cross-file baseline checks:
- `swiss_scheme_quarterly_telemetry.csv` (`2028_OUTLOOK`) matches `limmat_commercial_outlook_2028.xlsx` (`CNP_Volume_2028.scheme_2028_market_3ds2_pct`) with max abs diff = `0.0000`.
- `limmat_commercial_outlook_2028.xlsx` (`CNP_Volume_2028.dec_2027_deployed_3ds2_pct`) matches `candidate_fraud_suites_2028.json` (`dec_2027_baseline.cnp_3ds2_challenge_rate_pct`) with max abs diff = `0.0000`.
- **CRITICAL CONTRADICTION FOUND (carried to Part B):** December 2027 actual `challenge_rate_pct` in `cnp_merchant_monthly_2025_2027.csv` (`month_date = 2027-12-31`, 720 active merchants) disagrees with `dec_2027_deployed_3ds2_pct` in Excel and JSON by `-2.64 pp` to `+3.84 pp` across the 6 decoy vertical-tiers (`subscriptions_saas_prime`: 19.06% CSV vs 15.22% Excel/JSON; `luxury_retail_prime`: 13.52% vs 10.06%; `luxury_retail_growth`: 15.84% vs 12.52%; `marketplace_sellers_prime`: 10.02% vs 12.66%; `marketplace_sellers_growth`: 13.46% vs 15.67%; `subscriptions_saas_growth`: 7.41% vs 9.18%).

### A.2 Ten-Suite Channel Breakdown and Combined Ranking (CHF M, 2028 Annual)

Under the author's vertical-tier point evaluation for Step 1 (balanced merchant + calendar-month TWFE: below-benchmark slope `-1.1791 bps/pp`, above-benchmark slope `-0.5575 bps/pp`, 12 vertical-specific `x >= R` crossing jumps from `-25.99` to `-42.28 bps`), Step 2 second-by-second non-preemptive 8-slot FIFO shift-roster replay (empirical corridor handling times with means `10.06`, `10.50`, `6.97`, `7.19` min; 3-param logistic recovery `R_max=0.8829`, `D50=21.89` min, `kappa=0.2700`; 3-year total / 3), and Step 3 per-segment zero-intercept OLS on `(active_merchants, openings, closures)`:

| Rank | Suite | Step 1 (Recomp / Author) | Step 2 (Recomp / Author) | Step 3 (Recomp / Author) | Total (Recomp / Author) | Step 1 / 2 / 3 Band Check |
|---:|---|---:|---:|---:|---:|---|
| 1 | **Suite F** | **27.45 / 27.45** | **26.12 / 26.16** | **28.12 / 28.12** | **81.70 / 81.74** | All inside (26.62-28.28 / 25.37-26.95 / 27.27-28.97) |
| 2 | Suite J | 23.06 / 23.06 | 23.89 / 23.91 | 27.70 / 27.70 | 74.65 / 74.67 | Exact / 0.02 MC / Exact |
| 3 | Suite G | 38.81 / 38.81 | 18.25 / 18.29 | 16.94 / 16.94 | 74.00 / 74.04 | Exact / 0.04 MC / Exact |
| 4 | Suite E | 23.13 / 23.13 | 26.53 / 26.50 | 17.52 / 17.52 | 67.17 / 67.14 | Step 3 inside (16.99-18.05) |
| 5 | Suite D | 23.11 / 23.11 | 16.15 / 16.18 | 24.44 / 24.44 | 63.69 / 63.72 | Step 2 inside (15.44-16.91) |
| 6 | Suite C | 8.03 / 8.03 | 26.42 / 26.45 | 24.99 / 24.99 | 59.44 / 59.47 | Step 1 inside (7.42-8.64) |
| 7 | Suite I | 16.74 / 16.74 | 12.77 / 12.78 | 19.93 / 19.93 | 49.44 / 49.45 | Exact / 0.01 MC / Exact |
| 8 | Suite B | 12.56 / 12.56 | 13.40 / 13.39 | 18.07 / 18.07 | 44.03 / 44.03 | All inside (12.15-12.98 / 12.59-14.20 / 17.52-18.62) |
| 9 | Suite H | 11.53 / 11.53 | 12.65 / 12.65 | 18.57 / 18.57 | 42.75 / 42.75 | Exact |
| 10 | Suite A | 2.98 / 2.98 | 6.76 / 6.76 | 17.21 / 17.21 | 26.95 / 26.95 | All inside (2.44-3.52 / 6.01-7.50 / 16.69-17.73) |

- Step 1 and Step 3 match the author to **0.00 CHF M across all 10 suites**.
- Step 2 exact replay of `recall_settlement_log_2025_2027.csv` using observed handling times achieves `max |start_sim - start_obs| = 0.0000 sec` across all 24,558 historical cases. Across 10 independent Monte Carlo seeds (380401..380408, 12345, 999999), empirical resampling gives Suite F in `26.103 to 26.159 M` (author `26.16 M`), Suite A `6.727-6.760 M` (`6.76`), Suite B `13.364-13.412 M` (`13.39`), Suite D `16.121-16.179 M` (`16.18`).
- Internal consistency: all figures match identically across Final Recommendation, Supplementary Answers, and Step-by-Step; unrounded components sum to the stated totals (Suite F vs Suite J lead = CHF 7.05 M to 7.07 M).

### A.3 F1 / F2 / F3 Historical Archive Falsification Checks

| Check | Observable Archive Metric | Observed (Recomp / Author) | Golden Pred (Recomp / Author) | Reflex / Standard Pred (Recomp / Author) | Shortcut Pred (Recomp / Author) | Match |
|---|---|---|---|---|---|---|
| **F1** (Step 1) | Crossing (n=120) minus non-crossing (n=720) monthly `dy` for `dx in [0.5, 1.5]` pp | -36.24 / -36.24 bps | -36.13 / -36.13 bps (no time-FE diff; -36.20 w/ time-FE) | Linear: -0.63 / -0.63 bps; 5-knot spline: -0.93 to -1.52 / -1.21 bps | Pooled `y ~ x + above` (no FE): +4.75 / +4.75 bps (Suite F = -3.10 / -3.10 M) | EXACT |
| **F2** (Step 2) | Legacy baseline confirmed-fraud recall recovery rate (`43.26M / 164.46M`) | 26.31% / 26.31% | 25.96% / 25.77% (seed-stream variance) | Static / Erlang-C / hourly-cap: 84.99%-85.00% / 85.00% (max 48-bin hourly rho=0.0771 / 0.077; 0 hours exceed cap) | Hourly-cap: 84.99% / 85.00% | EXACT |
| **F3** (Step 3) | Near-zero-net-stock (`|net|/stock <= 3%`, n=1,055) top vs bottom churn quartile (264 vs 264) loss per 100 merchants | 10.22 / 10.22 k | 10.14 / 10.14 k | Stock rate: 1.76 / 1.76 k (mean R2=0.801 / 0.801); Stock+Vol OLS: 1.92 / 1.76 k | Pure gross-turnover ratio: 12.46 / 12.46 k (Suite A = 8.03 / 8.03 M) | EXACT |
| **Composite** | `|F1 err| + |F2 err| + |F3 err|` | 0.00 | 0.52-0.71 / 0.711 | Direct reflex: 102.76 / 102.8; Rigorous std: 102.18 / 102.2 | Shortcuts: 101.92 / 101.9 | EXACT |

### A.4 Verification of Every Claimed Shortcut, Decoy Route, and Valid Route

| Route Claimed in Step-by-Step / Alternatives Box | Recomputed Result (CHF M) | Author Claim (CHF M) | Verdict |
|---|---|---|---|
| Drop Step 1 only (linear TWFE `-6.43 bps/pp`) | **Suite C 73.44** vs Suite F 60.50 (S1: F 6.25, B 22.34, C 22.03) | **Suite C 73.47** vs Suite F 60.54 (S1: F 6.25, B 22.34, C 22.03) | REPRODUCES |
| Drop Step 1 only (5-knot quadratic B-spline, R2=0.930) | **Suite C 75.51** vs Suite F 60.85 (S1: F 6.60, B 24.35, C 24.10) | **Suite C** (S1: F 6.58, B 24.33, C 24.11) | REPRODUCES |
| Drop Step 2 only (static / Erlang-C / hourly cap) | **Suite D 106.68** vs Suite F 87.99 (S2: F 32.44, B 56.39, D 59.19) | **Suite D 106.75** vs Suite F 88.02 (S2: F 32.45, B 56.40, D 59.20) | REPRODUCES |
| Drop Step 3 only (standing-stock rate) | **Suite E 83.89** vs Suite F 75.66 (S3: F 22.08, B 34.49, E 34.24) | **Suite E 83.86** vs Suite F 75.70 (S3: F 22.08, B 34.49, E 34.24) | REPRODUCES |
| Drop Step 3 only (stock+volume OLS) | **Suite E 83.60** vs Suite F 75.53 (S3: F 21.95, B 34.19, E 33.94) | (S3: F 21.95, B 34.19, E 33.94) | REPRODUCES |
| Drop Step 1 + Step 2 | **Suite B 96.75** vs Suite F 66.79 | **Suite B 96.82** | REPRODUCES |
| Drop Step 1 + Step 3 | **Suite B 70.22** vs Suite F 54.46 | **Suite B 70.22** | REPRODUCES |
| Drop Step 2 + Step 3 | **Suite I 103.72** vs Suite F 81.95 | **Suite I 103.78** | REPRODUCES |
| Direct reflex (all 3 dropped: lin + static + stock) | **Suite B 113.17** vs Suite F 60.75 | **Suite B 113.23** vs Suite F 60.78 | REPRODUCES |
| Rigorous standard (5-knot spline + Erlang-C + stock+vol) | **Suite B 114.88** vs Suite F 60.97 | **Suite B 114.93** vs Suite F 60.97 | REPRODUCES |
| Valid Route 1: Step 1 first-difference crossing | F 27.47, A 3.40, B 12.90, C 8.52 (Suite F wins) | F 27.45, A 3.41, B 12.90, C 8.52 | REPRODUCES |
| Valid Route 2: Step 1 local RD (`|x-R|<=2.2`, quad) + 26-27 vol-wtd TWFE | Local RD (TWFE `gap^2`): F 27.58, C 7.90 (quad eval: F 27.12, C 8.13); 26-27 vol-wtd: F 27.26, C 8.26 (Suite F wins) | Local RD: F 27.46, C 8.44; 26-27 vol-wtd: F 27.26, C 8.26 | REPRODUCES (minor quad spec note) |
| Valid Route 3: Step 2 MLE Gamma + 2-min monotone-binned | F 26.26, B 14.14, D 16.89 (all in band; Suite F wins) | F 26.19, B 14.04, D 16.76 | REPRODUCES |
| Valid Route 4: Step 2 MLE Lognormal + Weibull; Det mean + logistic | LN+Weib: F 25.97, D 15.96; Det+Log: F 26.56, D 16.30 (Suite F wins) | LN+Weib: F 25.77, D 15.91; Det+Log: F 26.57, D 16.30 | REPRODUCES |
| Valid Route 5: Step 3 WLS(1/stock), Huber IRLS, 26-27 WLS | WLS: F 27.97, E 17.35; Huber: F 27.99, E 17.73; 26-27 WLS: F 27.98, E 17.52 (Suite F wins) | WLS: F 27.97; Huber: F 27.99; 26-27 WLS: F 27.80 (E 17.35-17.73) | REPRODUCES (27.98 vs 27.80 minor delta) |
| Wrong Approach 2 claim: "generous over-correction elects Suite G at CHF 136.52 M" | **NOT REPRODUCED** (specification unstated; 100% `market_fraud_bps` elimination gives 137.20 M; 100% hist `fraud_bps` gives 142.47 M) | Suite G CHF 136.52 M | **MISMATCH (`FIX_NOW` on Alternatives Box)** |

---

## Part B: Determinism Audit

### B.1 Deciding Steps and Strongest Rivals

The decision between Suite F and the 9 competing suites turns on three independent channels: (1) Step 1 CNP benchmark-crossing valuation, (2) Step 2 sub-hourly micro-burst FIFO queue replay, and (3) Step 3 gross-turnover vs standing-stock bust-out decomposition.

### B.2 Comprehensive Semantic Fork Battery (20 Forks Run in Code)

| # | Fork / Alternative | Source | Recomputed Figures (CHF M) | Winner / Call Flip? | Band Status | Pin or `NO PIN FOUND` | Class |
|---:|---|---|---|---|---|---|---|
| **1** | **Step 1 Fork M2:** Apply JSON `cnp_challenge_increment_pp` to actual Dec 2027 merchant `challenge_rate_pct` in `cnp_merchant_monthly_2025_2027.csv` (Dec 2027 vol-wtd, scaled to 2028 tier volume) | Audit independent reading / Data contradiction | S1: F=6.05, C=16.46, B=16.98; Total: **Suite C 67.87 vs Suite F 60.30** | **FLIPS TO SUITE C** | Out of band (-21.40 M on F) | **`NO PIN FOUND`** (Dec 2027 CSV contradicts Excel/JSON `dec_2027_deployed_3ds2_pct` by up to 3.84 pp; Mandate 3.1 never resolves conflict or bans merchant-level increments) | **Contradicted / Unstated (FAIL)** |
| **2** | **Step 1 Fork M3:** Use Dec 2027 CSV vertical-tier mean `challenge_rate_pct` + JSON `cnp_challenge_increment_pp` at tier level | Prompt literal ("from closed records through December 2027") | S1: F=18.99, C=31.68, I=36.02; Total: **Suite C 83.10 vs Suite F 73.23** | **FLIPS TO SUITE C** | Out of band (-8.46 M on F) | **`NO PIN FOUND`** (Direct contradiction between Dec 2027 CSV means and Excel/JSON `dec_2027_deployed_3ds2_pct`: e.g., `subscriptions_saas_prime` 19.06% vs 15.22%, `luxury_retail_prime` 13.52% vs 10.06%) | **Contradicted (FAIL)** |
| **3** | **Step 1 Fork M5 (Strongest Step 1 Rival):** Accept Excel/JSON `dec_2027_deployed_3ds2_pct` as tier mean, preserve observed Dec 2027 within-tier merchant dispersion (`std=2.32-2.92 pp`) recentered to that mean, and add JSON `cnp_challenge_increment_pp` (respecting Jensen's inequality on step function `I(x >= R)`) | Choice point (aggregation grain / Jensen's inequality) | S1: F=6.40, C=13.91, B=14.31; Total: **Suite C 65.71 vs Suite F 60.89** | **FLIPS TO SUITE C** | Out of band (-21.05 M on F) | **`NO PIN FOUND`** (Neither Mandate 3.1, Excel, nor JSON states that 2028 suites eliminate within-tier merchant dispersion by resetting all merchants to a single uniform tier policy rate) | **Unstated (FAIL)** |
| **4** | **Step 1 Fork M4:** Reset actual Dec 2027 CSV merchants to uniform JSON `cnp_target_3ds2_challenge_rate_pct` | Choice point (uniform target from CSV baseline) | S1: F=19.22, C=-0.21, G=30.58; Total: **Suite F 73.46 vs Suite J 66.41** | Keeps Suite F | **Out of band** (-8.23 M on F, -8.24 M on C) | **`NO PIN FOUND`** (Same Dec 2027 CSV vs Excel/JSON baseline contradiction) | **Contradicted (FAIL)** |
| 5 | Step 1 Strongest In-File Smooth Rival: 5-knot quadratic B-spline TWFE on raw `x` (panel R2=0.930) | Box wrong approach / notes | S1: F=6.60, B=24.35, C=24.10; Total (alone): **Suite C 75.51**; (all 3 std): **Suite B 114.88** | Flips (refuted) | Out of band | **PINNED (Forced by data + Mandate 4.1):** F1 predicts -0.93 to -1.52 bps vs -36.24 bps observed | Forced |
| 6 | Step 1 Pooled cross-sectional `x >= R` (no merchant FE) | Box wrong approach | S1: F=-3.10 (y~x+above), F1=+4.75 bps; flips winner | Flips (refuted) | Out of band | **PINNED (Data + standard practice):** Sign-inverted by merchant risk selection (`+4.75` vs `-36.24` bps observed); omitting merchant FE violates panel practice | Forced / Standard |
| 7 | Step 1 Common crossing jump TWFE across all 12 tiers (instead of 12 vertical-specific jumps) | Choice point (model family) | S1: F=24.44, B=11.08, C=7.01, J=20.65; Total: **Suite F 78.72 vs Suite J 72.26** | Keeps Suite F | Out of band (-3.01 M on F) | **PINNED (Forced by data):** F-test overwhelmingly rejects equal jumps across tiers: `F(11, 25151) = 144.57, p < 1e-300` (jumps span -26.0 to -42.3 bps) | Forced |
| 8 | Step 1 Vertical-specific slopes + vertical-specific jumps TWFE | Choice point (more flexible form) | S1: F=27.53, A=3.36, B=12.94, C=8.41, J=23.14; Total: **Suite F 81.77** | Keeps Suite F | **All inside bands** | Admitted inside bands | Valid route |
| 9 | Step 1 Strict inequality `x > R` vs `x >= R` (36 exact boundary rows) | Choice point (boundary rule) | S1: F=27.31, A=3.20, B=12.71, C=8.22; Total: **Suite F 81.55** | Keeps Suite F | **All inside bands** | **PINNED (Forced by data):** At exact `x == R` (n=36), merchant-demeaned `fraud_bps = -21.43` vs `+14.43` in `[-0.05, 0)` and `-18.66` in `(0, +0.05]` | Forced / Valid |
| 10 | Step 1 `Log(fraud_bps)` TWFE vs additive `fraud_bps` TWFE | Choice point (functional form) | S1: F=27.52, A=6.06, B=14.83, C=10.34, J=23.15; Total: **Suite F 81.76** | Keeps Suite F | F inside; A/B/C out | **PINNED (Forced by data):** Additive bps RMSE=6.93 bps with flat quartile std (6.85-7.00) vs log-bps RMSE=9.26 bps with severe heteroscedasticity (std 7.57-11.71) | Forced |
| 11 | Step 1 MFE-only (no month FE), full vol-wtd TWFE, 2026-2027 vol-wtd TWFE, FD, Local RD `h=2.2` | Box valid routes / choice point | S1 Suite F: 27.26 to 27.60; Total: **Suite F wins all** | Keeps Suite F | **All inside bands** | Admitted inside bands | Valid routes |
| 12 | Step 1 Stale `2027Q4` benchmark `R` or 2027 actual CSV volumes instead of 2028 outlook | Choice point (window / source) | `2027Q4 R`: F=27.31 (in band); `2027 vol`: F=28.63 (0.35 over band); both **Suite F wins** | Keeps Suite F | Stale R in band; 2027 vol +0.35 over | **PINNED (Stated):** Mandate 3.1 explicitly pins "under the 2028 commercial volume outlook and 2028 Swiss acquiring market conditions" | Stated |
| 13 | Step 2 Strongest Smooth Rival: Hour-of-day Erlang-C queuing (48 weekday/weekend x 24h bins, max rho=0.0771) and Hourly Capacity Cap (0 hours exceed cap) | Box wrong approach / notes | S2: F=32.44, B=56.39, D=59.19; Total (alone): **Suite D 106.68 vs Suite F 87.99** | Flips (refuted) | Out of band | **PINNED (Forced by data + Mandate 4.1):** F2 predicts 84.99%-85.00% baseline recovery vs 26.31% observed in `recall_settlement_log_2025_2027.csv` | Forced |
| 14 | Step 2 Priority queue (highest `wire_amount_chf` first within waiting queue) | Choice point (queue discipline) | S2: F=30.79, B=43.69, D=46.49; Total: **Suite D 94.04 vs Suite F 86.36** | Flips (refuted) | Out of band | **DOUBLE-PINNED:** Mandate 3.2 states "analysts pick up flagged alerts strictly in arrival-time order" AND archive confirms `0` FIFO violations across 24,558 cases | Stated + Forced |
| 15 | Step 2 `wait_min`-only logistic curve (ignoring handling time inside recall delay) | Choice point (delay clock) | S2: F=26.26, A=6.77, B=13.41, D=16.16; Total: **Suite F 81.83** | Keeps Suite F | **All inside bands** | **PINNED (Forced by data):** `total_delay_min` RMSE=0.0345 (R2=0.9920) vs `wait_min`-only RMSE=0.0639 (R2=0.9724); also lands inside every band | Forced / Valid |
| 16 | Step 2 Valid parametric/window/seed variants: Gamma+2m-bin, Lognormal+Weibull, Det-mean+Log, 2-yr (2026-27/2), 1-yr (2027), 10 MC seeds | Box valid routes / seeds | S2 Suite F: 25.95 to 26.56; Total: **Suite F wins all** | Keeps Suite F | **All inside bands** | Admitted inside bands (1-yr/2-yr also superseded by Mandate 3.2 "three-year total divided by three") | Valid / Stated |
| 17 | Step 3 Strongest In-File Rival: Per-segment standing-stock rate (`R2=0.801`) and stock+volume OLS (`R2=0.805`) | Box wrong approach / notes | S3: F=21.95-22.08, B=34.19-34.49, E=33.94-34.24; Total (alone): **Suite E 83.60-83.89** | Flips (refuted) | Out of band | **PINNED (Forced by data + Mandate 4.1):** F3 zero-net-stock churn gap predicts CHF 1.76-1.92 k vs CHF 10.22 k observed | Forced |
| 18 | Step 3 Pure gross-turnover ratio (dropping standing stock) and Pooled all-4-segment OLS (no segment split) | Box wrong approach / choice point | Pure turnover: F=25.96, A=8.03, J=29.18 (F3=12.46k); Pooled 4-seg: F=19.78, J=18.68; both keep **Suite F** | Keeps Suite F | Out of band | **PINNED (Data + Mandate 3.3):** Pure turnover fails F3 (12.46k vs 10.22k) and ignores stock (`b_st` highly significant); pooled rejected by `F(9,1428)=300.42, p<1e-300` and Mandate 3.3 | Forced + Stated |
| 19 | Step 3 Sub-portfolio fixed effects (40 noise intercepts) + `(active_stock, openings, closures)` | Choice point (panel FE) | S3: F=28.92, A=19.75, B=20.66, E=20.11, J=27.61; Total: **Suite F 82.50 vs Suite J 74.56** | Keeps Suite F | F inside; A/B/E out | **PINNED (Forced by data):** Sub-portfolio FEs statistically insignificant in 3 of 4 segments (`p=0.112, 0.872, 0.829`) and Bonferroni-insignificant in all 4 (`min p=0.045 x 4 = 0.178`) | Forced |
| 20 | Step 3 Valid variants: OLS w/ intercept, WLS(1/stock), Huber IRLS, 26-27 WLS/OLS, start/end stock, Poisson/Gamma GLM | Box valid routes / choice point | S3 Suite F: 27.43 to 28.12; Total: **Suite F wins all** | Keeps Suite F | All inside (Gamma GLM A=16.68, E=16.98 at -0.01 M edge) | Admitted inside bands | Valid routes |

### B.3 Convention Check (Where Independent Derivation Diverged)

- **Step 1 Baseline and Projection Grain (`dec_2027_deployed_3ds2_pct` vs December 2027 CSV merchant rates):**
  - *Rule the author relies on:* Ignore the December 2027 `challenge_rate_pct` records in `cnp_merchant_monthly_2025_2027.csv` (which have different vertical-tier means by up to 3.84 pp and within-tier `std = 2.32-2.92 pp`) and evaluate the step function `I(x >= R)` as a single point mass per vertical tier from Excel/JSON `dec_2027_deployed_3ds2_pct` to `cnp_target_3ds2_challenge_rate_pct`.
  - *Classification:* **`CONTRADICTED` and `UNSTATED`**. Two shipped sources directly contradict each other on December 2027 3DS2 challenge rates (`cnp_merchant_monthly_2025_2027.csv` vs `CNP_Volume_2028` / `candidate_fraud_suites_2028.json`), and no shipped document states that 2028 suites eliminate merchant-level dispersion into a uniform vertical-tier policy rate. Because Forks M2, M3, and M5 all flip the winner from Suite F to Suite C, this fails Holistic Audit v6 Part B Step 5 and Contract Rule 9 (`not_pinned`).
- **All other conventions (Steps 2 and 3, Mandate 1.3 exclusions, Mandate 1.4 dedup, Mandate 2.1 additive sum, Mandate 3.2 FIFO + 3-year/3 annualization, Mandate 3.3 four-segment basis):** **`STATED`** or **`FORCED`**. Every single one holds cleanly.

### B.4 Prompt-Instruction Replay

1. *"Which 2028 fraud-control suite prevents the largest total projected illicit losses across our merchant-acquiring and instant-payment book?"* -> Literal solver ranks Suite A..J by combined 2028 prevented losses per Mandate 2.1-2.2. Matches author's objective.
2. *"Fraud engineering needs a CSV ranking every candidate suite with its 2028 prevented-loss breakdown from closed records through December 2027."* -> **PARTIAL CONFLICT:** Because the prompt explicitly directs solvers to compute from *"closed records through December 2027"*, a literal solver pulling December 2027 baseline 3DS2 challenge rates from the closed December 2027 operational table (`cnp_merchant_monthly_2025_2027.csv`) and applying JSON `cnp_challenge_increment_pp` (Fork M2 or M3) lands on **Suite C**, not Suite F! Fixing Mandate 3.1 + `CNP_Volume_2028` + JSON to reconcile and pin the uniform 2028 tier-level policy baseline removes this conflict without touching `prompt.txt`.
3. *"Put the supporting backup in a workbook that opens on the recommended suite."* -> Literal solver builds an Excel workbook opening on the recommended suite and 10-suite ranking. Matches author.

### B.5 Margin, 64-Variant Grid, +/-20% Forcing, Seed Stability, and Data Anomalies

Conditioned on closing the Step 1 baseline/grain pin:
- **64-Variant Cartesian Grid (4 Step 1 x 4 Step 2 x 4 Step 3 valid estimators):** Suite F wins **64 / 64** combinations; minimum margin over runner-up = **CHF 6.686 M** (author 6.82 M); Suite F total range = `[81.223, 82.239] M`; spread = **CHF 1.015 M**; clearance ratio = **6.59x** (far above the 2.0x thin-margin bar).
- **+/-20% Single-Channel Forcing Perturbations (6 perturbations):** Suite F wins **6 / 6**:
  - Channel 1 x 0.8: Suite F 76.21 vs Suite J 70.04 (margin +6.17 M); x 1.2: Suite F 87.19 vs Suite G 81.76 (margin +5.42 M).
  - Channel 2 x 0.8: Suite F 76.47 vs Suite G 70.35 (margin +6.12 M); x 1.2: Suite F 86.92 vs Suite J 79.43 (margin +7.49 M).
  - Channel 3 x 0.8: Suite F 76.07 vs Suite G 70.61 (margin +5.46 M); x 1.2: Suite F 87.32 vs Suite J 80.19 (margin +7.13 M).
- **Step 2 Reproducibility Across 10 Seeds:** Seed `380401` is stated in Step-by-Step. Tested across 8 consecutive seeds (`380401..380408`) plus 2 distant seeds (`12345`, `999999`): Suite F stays in `26.103 to 26.159 M` (max spread `0.056 M`), Suite A `6.727-6.760 M`, Suite B `13.364-13.412 M`, Suite D `16.121-16.179 M`, Suite J `23.843-23.928 M`. Call never flips; every suite remains deep inside its band.
- **Data Anomalies Audit:** All duplicates (337 CNP, 416 wire alerts, 246 recall cases, 17 bust-out monthly, 1,201 lifecycle) are exact duplicates governed by Mandate 1.4. All excluded statuses (`INACTIVE_PRE25`, `TEST_SANDBOX`, `CANCELLED`) are explicitly governed by Mandate 1.3. Failing to strip/case-normalize `ACTIVE_25_27` in CNP moves Suite F by only +0.01 M (27.46 M); forgetting to exclude out-of-scope CNP statuses drops Suite F to 26.93 M (still in band, still wins) and A/B/C out of band; forgetting wire dedup pushes Suite F to 26.85 M (still in band, still wins). Mixed date/timestamp formats (`DD.MM.YYYY`, ISO space, ISO `T`) parse unambiguously with zero NaTs.

---

## Part C: Three Independent Hard Steps and v6 Rubric Pricing

1. **Strict Pairwise Independence (Verified in Code):**
   - Step 1 (`cnp_merchant_monthly` + `swiss_scheme_quarterly_telemetry` + `CNP_Volume_2028`), Step 2 (`instant_wire_alerts` + `recall_settlement_log` + `desk_shift_roster_2028` + `Wire_Corridor_Notes`), and Step 3 (`portfolio_bustout_monthly` + `merchant_lifecycle_events` + `BustOut_Outlook_2028`) share **zero intermediate outputs**. Each pair `(1,2)`, `(1,3)`, `(2,3)` admits realistic solvers who nail one and miss the other.
   - Every single-step drop flips the final winner to a distinct decoy: Drop Step 1 -> **Suite C** (73.44-75.51 M); Drop Step 2 -> **Suite D** (106.68 M); Drop Step 3 -> **Suite E** (83.60-83.89 M); Drop 1+2 -> **Suite B** (96.75 M); Drop 1+3 -> **Suite B** (70.22 M); Drop 2+3 -> **Suite I** (103.72 M); Direct/Rigorous reflex -> **Suite B** (113.17-114.88 M).
2. **No Single-Insight Collapse:** Revealing the full mechanism of any one step leaves the other two steps (50% of positive weight) completely unsolved.
3. **v6 Rubric Pricing Check:**
   - Final Recommendation (Adopt Suite F, reject Suites A-E, G-J): **15%** (1 item, < 20% single-item cap)
   - Independent Step 1 (CNP prevented losses within bands for Suites F, A, B, C): **25%** (<= 30% step cap; split e.g. 10% + 5% + 5% + 5%, no item >= 20%)
   - Independent Step 2 (Instant-wire recall recovery within bands for Suites F, A, B, D): **25%** (<= 30% step cap)
   - Independent Step 3 (Merchant bust-out prevented losses within bands for Suites F, A, B, E): **25%** (<= 30% step cap)
   - Instruction Following & Deliverables (10-row CSV schema/ranking + Excel workbook opening on Suite F with linked tabs): **10%** (1-pt items)
   - **Expected scores:** Direct/rigorous reflex = **0.10**; misses any 2 hard steps + call = **0.35** (< 0.50 pass bar); misses 1 hard step + call = **0.60** (confirms a run must miss at least 2 independent hard steps to score under 0.50); all 3 correct = **1.00**.

---

## Part D: Closed-Strategy Audit (`OS-01` through `OS-55`)

Audited every independent hard step against all 55 closed strategies in `guidelines/client/overused-stumping-strategies-2026-12-11.md` under the client's 2026-12-11 rule (no independent step may rely on a closed strategy to decide that step; closed mechanics may appear only as supporting texture).

| Independent Step | Mechanism and Fix | Nearest Closed Strategies Tested | Verdict & Rationale |
|---|---|---|---|
| **Step 1:** `response_at_crossing_point` | Discontinuous step drop (`-26 to -42 bps`) when a merchant's 3DS2 rate `x` crosses an exogenous quarterly peer benchmark `R_{v,q}` from a separate telemetry file; linear and flexible 5-knot B-splines on raw `x` fail completely (`F1 = -0.63` to `-1.52` vs `-36.24 bps` observed). | **`OS-50`** (straight line/average misprices curved margin); **`OS-05`** (self-selection: compare unit with itself); **`OS-52`** (extrapolation past observed range). | **CLEAR.** Applying `OS-50`'s exact fix ("fit the shape and value each change at its own point on the curve" via a 5-knot B-spline on `x`) STILL fails completely (Suite F CHF 6.60 M, flips winner to Suite C) because the discontinuity moves with external benchmark `R_{v,q}`. Applying `OS-05`'s fix (merchant FE) alone also fails completely (6.25-6.60 M); merchant FE is strictly supporting texture. All 2028 targets lie inside the observed `x` range (clear of `OS-52`). |
| **Step 2:** `queue_or_capacity_replay` | Sub-hourly micro-burst clustering (22 alerts arriving within 3-4 minute off-hours waves at 1-11s inter-arrival spacing) overwhelms the 4-analyst off-hours FIFO desk and breaches the `D50 = 21.90 min` recall-settlement cliff even though max hourly utilization is only `rho = 0.077` and `0` calendar hours exceed hourly capacity. | **`OS-49`** ("The projection holds fixed something the change will move: ... a queue, waiting times, network load ... Fix: carry knock-on effects through period by period, letting the intermediate respond"); **`OS-48`** (hindsight replay). | **ANALYTICALLY DISTINCT / `OS-49` ADJACENCY WATCH.** Unlike standard `OS-49` tasks where modeling endogenous queue load fixes the problem, here **textbook hour-of-day Erlang-C endogenous queueing AND hourly capacity caps BOTH fail identically to static zero-wait (`F2 = 84.99%-85.00%` vs `26.31%` observed; flips winner to Suite D at CHF 106.68 M)**. The decisive lesson is **sub-hourly temporal aggregation bias masking arrival burst clustering** (discrete-event second-by-second replay vs hourly-rate queuing). **Candid watch item:** Because `OS-49`'s portal card explicitly lists *"a queue, waiting times, network load"* and Step 2 replays queue waiting times per alert, a strict reviewer scanning only the card title could question proximity to `OS-49`. Emphasizing that endogenous hour-of-day Erlang-C (`max rho = 0.077`, `0` cap-exceeding hours) fails identically to static `85.0%` cleanly establishes the distinction. Clear of `OS-48` (no hindsight leakage). |
| **Step 3:** `turnover_not_stock_driver` | Gross merchant flow turnover (`openings` at CHF 309-966/event + `closures` at CHF 350-591/event rebuilt from an event log with 0.0000 stock-identity reconciliation) drives bust-out losses rather than standing `active_stock` (CHF 10-36/merchant-month), exposed at near-zero net stock change (`F3 = +10.22 k/100`). | **`OS-55`** (aggregate trend hides changing segment/vintage mix); **`OS-24`** (risk depends on time since event); **`OS-29`** / **`OS-32`** (pooled mix/composition); **`OS-17`** (accumulated past exposure). | **CLEAR.** Applying `OS-55`'s and `OS-29`'s exact fix (projecting each of the 4 segments separately on its own stock/volume path) STILL fails completely (`Suite F = 21.95-22.08 M`, `Suite E = 33.94-34.24 M`, flips winner to Suite E at CHF 83.60-83.89 M). No tenure/duration-since-event hazard curve (`OS-24`) or vintage projection is used; the missing driver is gross flow (`openings + closures`) separated from net stock via the stock-flow accounting identity `S_t = S_{t-1} + O_t - C_t`. |

All other strategies in `OS-01`..`OS-55` (sampling/survivorship `OS-01..09`, noise/shrinkage `OS-10..14`, censoring/lag/clocks `OS-15..28`, spillovers/diversion `OS-30..35`, measurement/calibration `OS-36..48`, credit-only-excess/correlation/leakage `OS-51, 53, 54`) are inapplicable as deciding mechanisms.

---

## Exact Fix List

No core redesign is needed, and **zero golden figures change** once the Step 1 pin is closed cleanly:

1. **`input_files` (`limmat_board_risk_mandate_2028.pdf` Section 3.1, `limmat_commercial_outlook_2028.xlsx` sheet `CNP_Volume_2028`, and `candidate_fraud_suites_2028.json`) -- REQUIRED (`SEND_BACK` blocker):**
   - **Close the Dec 2027 CSV vs Excel/JSON baseline contradiction AND pin the uniform tier-level deployment grain (strictly WHAT, zero method leak):**
     - In `limmat_board_risk_mandate_2028.pdf` Section 3.1, add two explicit business-definition sentences:
       > "Effective 1 January 2028, Limmat replaces legacy merchant-specific 2025-2027 gateway challenge settings with a single uniform 3DS2 challenge rate applied identically to all merchants within each of the twelve vertical-tiers. Channel 1 evaluates each candidate configuration's uniform 2028 vertical-tier target (`cnp_target_3ds2_challenge_rate_pct`) relative to the standardized year-end 2027 tier-level gateway baseline (`dec_2027_deployed_3ds2_pct`) filed in `limmat_commercial_outlook_2028.xlsx` and `candidate_fraud_suites_2028.json`, rather than applying increments to legacy dispersed merchant-level rates from the 2025-2027 operational archive."
     - Mirror that one-line business definition in Row 2 of `limmat_commercial_outlook_2028.xlsx` (`CNP_Volume_2028`) and in a short top-level `"cnp_deployment_rule"` metadata field inside `candidate_fraud_suites_2028.json` (stating that `cnp_challenge_increment_pp` equals `cnp_target_3ds2_challenge_rate_pct - dec_2027_baseline.cnp_3ds2_challenge_rate_pct` under the 2028 uniform vertical-tier policy, not an additive shift on legacy dispersed merchant rates).
     - **Verification impact:** Directly pins and rules out Forks M2, M3, M4, and M5 by explicit quotation, resolves the 3.84 pp CSV-vs-Excel/JSON baseline contradiction cleanly, keeps 100% of the 2025-2027 estimation panel and all golden figures unchanged, and introduces zero method leak.
2. **`solution` (`submission.md` Alternatives Box) -- `FIX_NOW`:**
   - Replace or define the unreproducible clause `"and generous over-correction elects Suite G at CHF 136.52 M"` in Wrong Approach 2 with a concrete, code-reproducible model specification and its exact computed total (or drop that clause, since pooled cross-sectional `x >= R`, hourly-bin capacity caps, and pure gross-turnover ratios already fully document the single-step shortcuts).
   - Clarify the exact quadratic term in Valid Route 2 (`local-bandwidth crossing RD |x - R| <= 2.2 pp`) and update Step 3 Valid Route 5's `2026-2027 two-year gross-churn WLS (1/stock)` figure from `CHF 27.80 M` to `CHF 27.98 M` (or specify `1/stock^2` if that was intended).
   - Optionally widen Step 3 Suite A lower band by CHF 0.02 M (`16.67` vs `16.69`) and Suite E lower band by CHF 0.02 M (`16.97` vs `16.99`) so identity-link Gamma GLM (`16.68`, `16.98`) sits cleanly inside as well.
