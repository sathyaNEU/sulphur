# task38: Limmat Merchant Clearing AG 2028 fraud-control suite selection

## Tags

**Domain:** Banking, Credit & Financial Risk (Fraud & AML Detection).
**Task type:** 2028 ten-suite fraud-control configuration selection under Board Risk Mandate LMC-BRM-2028-03. **Analysis type:** Anomaly Detection & Diagnostics.

## Final Recommendation

Adopt Suite F for Limmat Merchant Clearing AG in 2028, rejecting Suite A, Suite B, Suite C, Suite D, Suite E, Suite G, Suite H, Suite I, and Suite J. On card-not-present card testing, Suite F prevents CHF 27.45 M in 2028 losses against CHF 12.56 M for Suite B and CHF 8.03 M for Suite C. On instant-wire recall recovery, Suite F recovers CHF 26.16 M under desk shift staffing against CHF 13.39 M for Suite B and CHF 16.18 M for Suite D. On commercial merchant bust-out, Suite F prevents CHF 28.12 M under the 2028 commercial expansion plan against CHF 18.07 M for Suite B and CHF 17.52 M for Suite E.

## Supplementary Questions

### limmat_suite_ranking_2028.csv
Ten ranked rows (Suite A through Suite J) reporting rank, adoption call, projected 2028 prevented illicit losses across card-not-present card testing, instant-wire recall, merchant bust-out, total prevented losses, admissible bands, and margin versus the leading suite in CHF millions.

1. Projected 2028 card-not-present card-testing fraud prevented, CHF millions:
   a. Suite F: CHF 27.45 M (band 26.62 to 28.28).
   b. Suite A: CHF 2.98 M (band 2.44 to 3.52).
   c. Suite B: CHF 12.56 M (band 12.15 to 12.98).
   d. Suite C: CHF 8.03 M (band 7.42 to 8.64).
2. Projected 2028 instant-wire recall recovery, CHF millions:
   a. Suite F: CHF 26.16 M (band 25.37 to 26.95).
   b. Suite A: CHF 6.76 M (band 6.01 to 7.50).
   c. Suite B: CHF 13.39 M (band 12.59 to 14.20).
   d. Suite D: CHF 16.18 M (band 15.44 to 16.91).
3. Projected 2028 commercial merchant bust-out fraud prevented, CHF millions:
   a. Suite F: CHF 28.12 M (band 27.27 to 28.97).
   b. Suite A: CHF 17.21 M (band 16.67 to 17.73).
   c. Suite B: CHF 18.07 M (band 17.52 to 18.62).
   d. Suite E: CHF 17.52 M (band 16.97 to 18.05).

### limmat_suite_backup_2028.xlsx
Opens on the recommended suite and ten-suite ranking linked by formulas to the card-not-present crossing model, instant-wire queue replay, merchant bust-out churn decomposition, historical archive calibration checks, 64-variant sensitivity matrix, and mandate scope notes.

## Step-by-Step

**Independent step 1: Projected 2028 card-not-present card-testing fraud prevented by candidate suite**
1. Cleaned `cnp_merchant_monthly_2025_2027.csv` per `limmat_board_risk_mandate_2028.pdf` (deduplicating 337 duplicate record IDs and excluding 345 pre-2025 inactive, cancelled, and sandbox rows) to obtain the balanced panel of 25,920 active merchant-months (720 merchants across twelve Swiss vertical-tiers over 36 months) and joined quarterly market 3DS2 benchmarks from `swiss_scheme_quarterly_telemetry.csv`.
2. Smooth within-merchant fits on raw 3DS2 challenge rates (linear slope -6.43 bps/pp; 5-knot quadratic B-spline panel R^2 = 0.930) credit Suite F only CHF 6.25 M (linear) or CHF 6.58 M (spline) while inflating Suite B to CHF 22.34 M to CHF 24.33 M and Suite C to CHF 22.03 M to CHF 24.11 M. Pooled cross-sectional comparisons above versus below market benchmark are sign-inverted (+4.68 bps) by merchant risk selection. Matching historical monthly increases of 0.5 to 1.5 percentage points that cross the quarterly benchmark (120 moves) against equal-sized non-crossing moves (720 moves) shows an observed -36.24 bps drop versus -0.63 bps (linear) and -1.21 bps (spline).
3. Fitted balanced merchant-FE plus calendar-month TWFE with below-benchmark slope (-1.18 bps/pp), above-benchmark slope (-0.56 bps/pp), and vertical-specific crossing jumps (reproducing the historical crossing contrast at -36.13 bps), then projected all ten suites from `candidate_fraud_suites_2028.json` against 2028 gross CNP volumes in `limmat_commercial_outlook_2028.xlsx` and 2028 benchmarks in `swiss_scheme_quarterly_telemetry.csv`.
4. Result: projected 2028 CNP card-testing fraud prevented, Suite F CHF 27.45 M (band 26.62 to 28.28), Suite A CHF 2.98 M (band 2.44 to 3.52), Suite B CHF 12.56 M (band 12.15 to 12.98), Suite C CHF 8.03 M (band 7.42 to 8.64); remaining suites: Suite D CHF 23.11 M, Suite E CHF 23.13 M, Suite G CHF 38.81 M, Suite H CHF 11.53 M, Suite I CHF 16.74 M, Suite J CHF 23.06 M.

**Independent step 2: Projected 2028 instant-wire recall recovery by candidate suite**
1. Cleaned `instant_wire_alerts_2025_2027.csv` (34,626 unique alerts after removing 416 duplicate gateway retries) and `recall_settlement_log_2025_2027.csv` (24,558 unique legacy baseline cases after removing 246 retries), parsing mixed Swiss and ISO timestamps and confirming 0 arrival-order FIFO violations across the entire legacy review archive.
2. Because hourly desk utilization stays low across every suite (max hourly rho = 0.077) and individual micro-burst waves remain below single-hour capacity, zero-wait static rates, hour-of-day Erlang-C queuing, and hourly capacity caps all inflate Suite B to CHF 56.40 M, Suite D to CHF 59.20 M, and Suite F to CHF 32.45 M. Legacy archive settlement records refute those aggregations: observed baseline recall recovery is 26.31% versus 85.00% predicted by static rates, Erlang-C, and hourly capacity caps.
3. Fitted empirical corridor review handling times (means 10.06, 10.50, 6.97, and 7.19 minutes) and the three-parameter logistic delay-to-recovery curve (R_max = 0.883, D50 = 21.90 minutes, kappa = 0.270) on `recall_settlement_log_2025_2027.csv`. Replayed each suite's triggered alert stream from `candidate_fraud_suites_2028.json` second by second through the 8-slot non-preemptive FIFO shift roster in `desk_shift_roster_2028.csv` (empirical resampling seed 380401, 3 draws per suite; reproducing baseline recall at 25.77% and holding Suite F across 8 consecutive seeds in CHF 26.11 M to CHF 26.16 M), annualized by dividing three-year totals by 3 per mandate.
4. Result: projected 2028 instant-wire recall recovery, Suite F CHF 26.16 M (band 25.37 to 26.95), Suite A CHF 6.76 M (band 6.01 to 7.50), Suite B CHF 13.39 M (band 12.59 to 14.20), Suite D CHF 16.18 M (band 15.44 to 16.91); remaining suites: Suite C CHF 26.45 M, Suite E CHF 26.50 M, Suite G CHF 18.29 M, Suite H CHF 12.65 M, Suite I CHF 12.78 M, Suite J CHF 23.91 M.

**Independent step 3: Projected 2028 merchant bust-out fraud prevented by candidate suite**
1. Cleaned `portfolio_bustout_monthly_2025_2027.csv` (1,440 unique sub-portfolio-months across 40 sub-portfolios and 36 months after removing 17 duplicates) and `merchant_lifecycle_events_2025_2027.csv` (109,190 in-scope records after removing 1,201 duplicates and 1,260 pre-2025 closed, cancelled, and sandbox rows), rebuilding monthly openings, closures, and mid-month active stock (closing onto the monthly panel with maximum residual 0.0000).
2. Standing-stock loss rates and stock-plus-volume OLS fit historical totals closely (mean standing-stock R^2 = 0.801), projecting Suite F at CHF 22.08 M (stock rate) or CHF 21.95 M (stock-volume OLS) while inflating Suite E to CHF 34.24 M to CHF 33.94 M and Suite B to CHF 34.49 M to CHF 34.19 M. Comparing near-zero-net-stock months (net change at most 3% of stock) in the top versus bottom gross-churn quartiles (264 vs 264 sub-portfolio-months) exposes an observed CHF 10.22 k per 100 merchants gap versus CHF 1.76 k predicted by standing-stock models.
3. Fitted per-segment OLS on (active_stock, openings, closures) across the 1,440 panel rows (reproducing the zero-net-stock churn gap at CHF 10.14 k per 100 merchants), projected 2028 baseline segment bust-out losses using `limmat_commercial_outlook_2028.xlsx` (BustOut_Outlook_2028), and applied each suite's segment effectiveness from `candidate_fraud_suites_2028.json`.
4. Result: projected 2028 merchant bust-out fraud prevented, Suite F CHF 28.12 M (band 27.27 to 28.97), Suite A CHF 17.21 M (band 16.67 to 17.73), Suite B CHF 18.07 M (band 17.52 to 18.62), Suite E CHF 17.52 M (band 16.97 to 18.05); remaining suites: Suite C CHF 24.99 M, Suite D CHF 24.44 M, Suite G CHF 16.94 M, Suite H CHF 18.57 M, Suite I CHF 19.93 M, Suite J CHF 27.70 M.

**Combine**
1. Summing the three strictly disjoint channels per `limmat_board_risk_mandate_2028.pdf` Section 2.1 ranks all ten candidate configurations: Suite F CHF 81.74 M, Suite J CHF 74.67 M, Suite G CHF 74.04 M, Suite E CHF 67.14 M, Suite D CHF 63.72 M, Suite C CHF 59.47 M, Suite I CHF 49.45 M, Suite B CHF 44.03 M, Suite H CHF 42.75 M, Suite A CHF 26.95 M. Suite F leads runner-up Suite J by CHF 7.07 M.
2. Independence across the three hard steps: dropping Step 1 alone leaves Step 2 and Step 3 unchanged and flips the winner to Suite C (CHF 73.47 M vs Suite F CHF 60.54 M); dropping Step 2 alone flips to Suite D (CHF 106.75 M vs Suite F CHF 88.02 M); dropping Step 3 alone flips to Suite E (CHF 83.86 M vs Suite F CHF 75.70 M). Pairwise drops elect Suite B (CHF 96.82 M, Step 1 and Step 2 lost), Suite B (CHF 70.22 M, Step 1 and Step 3 lost), and Suite I (CHF 103.78 M, Step 2 and Step 3 lost).
3. Archive consistency and invariance: the composite historical archive discrepancy across F1, F2, and F3 is 0.711 for the golden specification versus 102.8 (direct reflex), 102.2 (rigorous standard), and 101.9 (single-step shortcuts). All 64 of 64 Cartesian valid-estimator combinations elect Suite F (minimum margin CHF 6.82 M; maximum spread CHF 1.252 M; clearance ratio 5.64x), and all six +/-20% single-channel perturbations keep Suite F first (thinnest perturbed margin CHF 5.42 M).

## Alternative Answers / Paths

Valid routes:
1. Step 1 estimated via first-difference within-merchant crossing regression gives Suite F CHF 27.45 M, Suite A CHF 3.41 M, Suite B CHF 12.90 M, and Suite C CHF 8.52 M; selects Suite F.
2. Step 1 estimated via first-difference local-bandwidth crossing RD (adjacent monthly transitions with |x - R| <= 2.2 pp in either month, controlling for month-demeaned Delta[(x - R)^2] while projecting with the estimated slopes and vertical crossing jumps) or 2026-2027 volume-weighted TWFE gives Suite F CHF 27.46 M or CHF 27.26 M (Suite C CHF 8.44 M or CHF 8.26 M); selects Suite F.
3. Step 2 estimated via MLE Gamma handling times with 2-minute monotone-binned recall recovery gives Suite F CHF 26.19 M, Suite B CHF 14.04 M, and Suite D CHF 16.76 M; selects Suite F.
4. Step 2 estimated via MLE Lognormal handling times with Weibull recall decay or deterministic corridor-mean handling times with logistic decay gives Suite F CHF 25.77 M or CHF 26.57 M (Suite D CHF 15.91 M or CHF 16.30 M); selects Suite F.
5. Step 3 estimated via heteroscedasticity-weighted WLS (weights 1/active_stock on active_stock, openings, and closures), robust Huber IRLS on (active_stock, openings, and closures), or 2026-2027 two-year WLS (weights 1/active_stock) on combined gross churn (active_stock, openings + closures) gives Suite F CHF 27.97 M, CHF 27.99 M, or CHF 27.80 M (Suite E CHF 17.35 M, CHF 17.73 M, or CHF 17.49 M); selects Suite F.
6. Every one of the 64 Cartesian combinations across these four valid estimators per channel (including 2-year Step 2 annualization and month-start/month-end stock timing) stays inside all graded bands and selects Suite F with minimum margin CHF 6.82 M.

Tempting wrong approaches:
1. Rigorous in-file modeling without external benchmark crossing, micro-burst FIFO replay, or lifecycle churn decomposition (merchant-FE 5-knot spline on raw 3DS2 rate, hour-of-day Erlang-C queuing, and standing-stock-plus-volume OLS) places Suite B first at CHF 114.93 M against Suite F at CHF 60.97 M (direct linear/static/stock reflex places Suite B first at CHF 113.23 M vs Suite F CHF 60.78 M). Ruled out by the historical archive data check pinned in Mandate Section 4.1: F1 predicts -1.21 bps vs -36.24 bps observed, F2 predicts 85.00% vs 26.31% observed, and F3 predicts CHF 1.76 k vs CHF 10.22 k observed (composite error 102.2 vs 0.711).
2. Single-step partial shortcuts or over-corrections: pooled cross-sectional x >= R ignoring merchant fixed effects gives Suite F CHF -3.10 M on Stream 1 (sign-inverted F1 = +4.75 bps); hourly-bin capacity caps ignoring 3-4 minute micro-bursts inflate Suite D to CHF 59.20 M on Stream 2 and elect Suite D at CHF 106.75 M (F2 = 85.00% vs 26.31%); pure gross-turnover ratios dropping standing stock distort Stream 3 (Suite A CHF 8.03 M, F3 = CHF 12.46 k); and three-channel over-correction (scaling golden Stream 1 vertical crossing jumps by 2.10x, writing off all API and Cross-Border wire recovery to zero while applying static zero-wait corridor-mean logistic recovery to domestic treasury and SME corridors on Stream 2, and dropping standing stock while scaling golden Stream 3 opening and closure coefficients by 2.50x) elects Suite G at CHF 136.52 M versus Suite F at CHF 129.18 M (the corresponding single-channel over-corrections likewise flip the call to Suite G at CHF 114.13 M on Stream 1, Suite G at CHF 73.11 M on Stream 2, and Suite J at CHF 112.76 M on Stream 3). Each is ruled out by the observable 2025-2027 archive data check (composite shortcut error 101.9 vs 0.711) and standard panel/queueing practice.
