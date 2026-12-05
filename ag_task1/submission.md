## Final Recommendation

For the 2027 syndicate liquidity facility renewal under Policy LCT-LR-2027 (as of 2027-01-12), Limmat Clearing & Treasury AG requires a **Total Pool 2027 5-Day ES95 Stress Liquidity Reserve of CHF 348.25 M** (honest estimation band CHF 328.25 M to 367.41 M), composed of **CHF 221.99 M** in book-summed net intraday variation-margin draw (sum of book-level `D_gross * (1 - theta_b)` across CHF 278.08 M gross intraday draw, representing a 20.17% draw-weighted effective reduction alongside the 21.32% Policy Section 2.3 schedule-weighted omnibus cross-margin offset) plus **CHF 126.26 M** in stressed wrong-way collateral haircut gap at V=44.0.

Assigned 2027 credit-line facility dispositions across the six client clearing books:

- **Expand Credit Line (>= CHF 60.0 M):** ALPEN-IR (CHF 78.79 M, band 70.84 to 83.84 M), JURA-CM (CHF 74.12 M, band 70.73 to 80.21 M), NORD-EQ (CHF 73.99 M, band 71.33 to 77.87 M) (Expand-tier subtotal: **CHF 226.90 M**, band CHF 213.26 M to 240.16 M).
- **Maintain / Renew (CHF 35.0 M to < 60.0 M):** SUD-CR (CHF 49.55 M, band 46.86 to 52.26 M), RHEIN-FX (CHF 46.37 M, band 44.00 to 48.49 M).
- **Step Down (< CHF 35.0 M):** AARE-HY (CHF 25.43 M, band 24.13 to 26.50 M).

This filing explicitly rejects three standard shortcut conclusions that fail 2026 native-unit out-of-regime falsification checks by 7.76 times to 25.57 times:

1. **Direct face-value / EOD route (pool total CHF 151.42 M):** Reading 2026 EOD net settlements, 2026 peak weekly haircuts, and 2026 mean omnibus offsets misclassifies five of six books, placing every Expand book (NORD-EQ CHF 22.84 M, ALPEN-IR CHF 32.32 M, JURA-CM CHF 33.61 M) into Step Down.
2. **Rigorous standard route (pool total CHF 193.88 M):** Fitting constant-rate intraday stock-flow (kappa=0), standalone-issuer haircut OLS, and linear-encumbrance offset OLS still drops all three Expand books below CHF 60.0 M (NORD-EQ CHF 42.43 M, ALPEN-IR CHF 35.22 M, JURA-CM CHF 40.62 M) and misplaces SUD-CR and RHEIN-FX into Step Down.
3. **Full-stress over-correction / generous route (pool total CHF 560.45 M):** Assuming zero intraday client-wire clearance, uniform worst-case wrong-way haircuts, or collapsed omnibus relief across all books erroneously pushes Renew books RHEIN-FX (CHF 92.21 M) and SUD-CR (CHF 95.25 M) above CHF 60.0 M and pushes Step-Down book AARE-HY (CHF 51.76 M) above CHF 35.0 M.

## Supplementary Questions

1. **Book-Level 2027 5-Day ES95 Stress Liquidity Reserves, Honest Estimation Bands, and Facility Renewal Tiers:** What is each clearing book's 2027 reserve breakdown (`D_gross`, `theta_eff`, `Net VM Draw`, `H_stress`, total `R_b`), honest uncertainty range, and renewal classification under Policy LCT-LR-2027?

| Book ID | Gross Intraday Draw (CHF M) | Effective Offset (%) | Net VM Draw (CHF M) | Stressed Haircut Gap (CHF M) | 2027 Stress Reserve (CHF M) | Honest Band (CHF M) | Renewal Tier |
|---|---:|---:|---:|---:|---:|---:|---|
| ALPEN-IR | 34.50 | 19.96% | 27.61 | 51.18 | 78.79 | 70.84 to 83.84 | Expand Credit Line |
| JURA-CM | 62.17 | 8.75% | 56.73 | 17.39 | 74.12 | 70.73 to 80.21 | Expand Credit Line |
| NORD-EQ | 73.75 | 19.67% | 59.24 | 14.75 | 73.99 | 71.33 to 77.87 | Expand Credit Line |
| SUD-CR | 43.32 | 25.92% | 32.09 | 17.46 | 49.55 | 46.86 to 52.26 | Maintain / Renew |
| RHEIN-FX | 41.29 | 27.33% | 30.01 | 16.36 | 46.37 | 44.00 to 48.49 | Maintain / Renew |
| AARE-HY | 23.06 | 29.24% | 16.32 | 9.11 | 25.43 | 24.13 to 26.50 | Step Down |

2. **Pool-Level 2027 Liquidity Facility Totals and Expand-Tier Sizing:** What are the combined 2027 pool totals across all six books and for the Expand-tier cohort?
   - **Total Pool 2027 Stress Liquidity Reserve:** CHF 348.25 M (honest band CHF 328.25 M to 367.41 M).
   - **Expand-Tier Reserve Subtotal (ALPEN-IR, JURA-CM, NORD-EQ):** CHF 226.90 M (honest band CHF 213.26 M to 240.16 M).
   - **Pool Net Intraday VM Draw (post cross-margin offset):** CHF 221.99 M (honest band CHF 216.49 M to 238.25 M).

3. **Out-of-Regime 2026 Model Validation and Sensitivity Across Honest Variants:** How do the three calibrated stress models perform on 2026 native-unit out-of-regime falsification checks (F1-F3) relative to rival routes, and does the 6-book renewal call hold across estimation variants and +/-20% parameter perturbations?
   - **F1 (High-volatility 15:00 snapshot RMSE):** Validated nonlinear stock-flow achieves **0.232 CHF M** vs direct EOD (2.856 CHF M), constant-rate rigorous (1.795 CHF M), snapshot-max cutoff (2.257 CHF M), and zero-clearance over-correction (7.113 CHF M).
   - **F2 (2026 mini-stress high-wrong-way bond haircut RMSE):** Validated multi-hop parent convex model achieves **0.243 pp** vs direct 2026 peak (1.952 pp), standalone-issuer rigorous (3.779 pp), linear-parent cutoff (2.695 pp), and uniform worst-case (4.293 pp).
   - **F3 (2026 tight-headroom / high-demand omnibus offset RMSE):** Validated hyperbolic headroom saturation achieves **1.349 pp** vs direct full-year mean (4.437 pp), linear-encumbrance rigorous (4.216 pp), delivery-day mean cutoff (3.328 pp), and zero-offset over-correction (38.376 pp).
   - **Composite Falsification Index & Forcing:** Validated composite = **1.00 times** vs cutoff (7.76 times), direct (7.87 times), rigorous (8.80 times), and over-correction (25.57 times). All 22 blind estimation variants and all 6 independent +/-20% perturbations preserve the exact 6-book renewal classification.

## Critical Components

1. **Pool 2027 Gross 5-Day ES95 Intraday Variation-Margin Draw (C1):** **CHF 278.08 M** (honest band CHF 275.70 M to 281.05 M), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S1_Intraday_StockFlow`) and summed from `limmat_liquidity_reserve_forecast_2027.csv`. Dropping volatility-congested stock-flow dynamics alone drops C1 to CHF 214.17 M and flips NORD-EQ from Expand (CHF 73.99 M) to Maintain/Renew (CHF 57.64 M).
2. **Pool 2027 Stressed Wrong-Way Collateral Haircut Gap at V=44.0 (C2):** **CHF 126.26 M** (honest band CHF 107.66 M to 138.36 M), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S2_WrongWay_Haircuts`) and summed from `limmat_liquidity_reserve_forecast_2027.csv`. Dropping multi-hop ultimate-parent wrong-way convexity alone drops C2 to CHF 57.42 M and flips ALPEN-IR from Expand (CHF 78.79 M) to Maintain/Renew (CHF 45.06 M).
3. **2027 Delivery-Window Schedule-Weighted Effective Omnibus Cross-Margin Offset (C3):** **21.32%** (honest band 15.73% to 23.26%), reported in `limmat_facility_renewal_model_2027.xlsx` (`Executive_Summary`, `Book_Reserves_2027`, and `S3_Omnibus_Offset`). Dropping hyperbolic delivery-encumbrance saturation alone raises C3 to 40.90% and flips JURA-CM from Expand (CHF 74.12 M) to Maintain/Renew (CHF 55.59 M).

## Step-by-Step

### Step 1: Multi-System Clearing Register Conformance (R1)
1. **Sub-Account & Currency Harmonization:** Parse all 36,288 hourly clearing rows in `hourly_ccp_calls_2026.csv` (normalizing both `DD.MM.YYYY` Q1 dates and ISO `YYYY-MM-DD` Q2-Q4 dates), map legacy `ACCT-` sub-account codes to active clearing books via `clearing_subaccount_crosswalk.csv` (18 active sub-accounts across 6 books), and divide the 12,096 `CHF_K` rows by 1,000 to express every hourly variation-margin call and mark-to-market return notice in CHF millions. Reconcile daily net totals against `eod_margin_settlements_2026.csv` across all 252 trading days.
2. **Collateral & Guarantee Hierarchy Resolution:** Filter `collateral_pledge_inventory_2026.csv` to active `2026-12-31` records (removing 43 superseded Q3 draft rows to leave 288 active ISINs). Traverse `entity_guarantee_hierarchy.csv` using records active on `2026-12-31` (excluding 31 pre-M&A expired guarantee links) across 1 to 3 hops to resolve every issuing SPV/subsidiary to its ultimate parent guarantor (`ULT-01` to `ULT-24`). Join ultimate-parent consolidated leverage from `guarantor_financials_2026.csv` and compute each bond's book-to-ultimate-parent macro risk-factor cosine alignment clipped to `[0, 1]` from `guarantor_factor_betas_2026.csv`.
3. **Omnibus Pool Headroom & 2027 Delivery Calendar:** Aggregate the 21,420 daily lot rows in `collateral_allocation_lots_2026.csv` to confirm daily `Encumbered + Free = CHF 240.0 M` across all 252 trading days. Sweep calendar-year 2027 windows in `exchange_delivery_calendar_2026_2027.csv` to identify the peak concurrent delivery/IMM/auction encumbrance of **CHF 178.00 M** on 2027-09-15 (leaving 2027 free omnibus headroom `H_avail = CHF 62.00 M`). Exclude unlabelled non-policy files (`basel_rwa_capital_summary_2026.xlsx`, `swift_wire_ack_latency_2026.csv`, `clearing_venue_fee_schedule_2026.pdf`).

### Step 2: Volatility-Congested Intraday Stock-Flow Reconstruction (R2 / S1 -> C1)
1. **Why EOD and Constant-Rate Models Fail:** Reading `eod_margin_settlements_2026.csv` nets out midday call surges that reverse by 17:00 CET (`F1 = 2.856 CHF M`). Fitting a constant-rate hourly stock-flow model (`kappa = 0`) to `treasury_pool_snapshots_2026.csv` fits calm days well but severely under-predicts 15:00 uncollected balances during high-volatility stress days (`F1 = 1.795 CHF M`, 7.7 times worse than validated).
2. **Blind Profile-NLS Estimation:** Fit the nonlinear volatility-congested hourly queue `U[d,h] = max(0, (1 - alpha[b,d]) * U[d,h-1] + C_pos[b,d,h] - gamma_b * C_neg[b,d,h])` with `alpha[b,d] = alpha0_b / (1 + kappa_b * (V_d / V_med)^p)` directly against the 11:00 and 15:00 CET snapshots across all 252 days (using coarse-to-fine profile-NLS grid over shared exponent `p`), recovering `p = 2.650` and per-book `(alpha0, kappa, gamma)` (e.g., NORD-EQ `alpha0 = 0.9155`, `kappa = 1.9949`, `gamma = 0.1644`), slashing high-volatility F1 RMSE to **0.232 CHF M**.
3. **2027 Projection & ES95:** Apply each book's 2027 notional multiplier (`clearing_schedule_2027.xlsx`) to hourly cash flows and the 2027 volatility scaling (`1.18` ratio) strictly to daily `vol_index` per Policy Section 2.1, compute daily 8-hour intraday peak balances `max_h U_2027`, and average the worst 13 of 248 rolling 5-day sums. Pool Gross Intraday Draw **C1 = CHF 278.08 M** (NORD-EQ CHF 73.75 M, JURA-CM CHF 62.17 M, SUD-CR CHF 43.32 M, RHEIN-FX CHF 41.29 M, ALPEN-IR CHF 34.50 M, AARE-HY CHF 23.06 M).

### Step 3: Ultimate-Parent Wrong-Way Collateral Haircut Convexity (R3 / S2 -> C2)
1. **Why Standalone & Linear Models Fail:** Issuing covered-bond SPVs carry benign standalone leverage and ratings, so standalone-issuer OLS fails 2026 mini-stress high-wrong-way residuals by 15.5 times (`F2 = 3.779 pp`). Even resolving ultimate parents with a linear-in-volatility regression omits both stress convexity and book-parent factor alignment (`F2 = 2.695 pp`, dropping ALPEN-IR to CHF 48.09 M).
2. **Blind Convex NLS Fit:** Fit `dh[i,w] = b_dur * dur_i * (V_w - 14)/30 + (b_lev * Lev_ult + b_ww * rho_{b,ult} * Lev_ult) * ((V_w - v0)/10)^q` across all 14,976 bond-week observations in `collateral_haircut_history_2026.csv`, recovering `b_dur = 0.2364`, `b_lev = 0.0333`, `b_ww = 0.0968`, `q = 2.5230`, `v0 = 8.9487` and cutting F2 RMSE to **0.243 pp**.
3. **2027 Stress Evaluation at V=44.0:** Evaluate `MV_2027 * dh(V=44.0) / 100` across all 288 ISINs per Policy Section 2.2. Pool Stressed Haircut Gap **C2 = CHF 126.26 M** (ALPEN-IR CHF 51.18 M, SUD-CR CHF 17.46 M, JURA-CM CHF 17.39 M, RHEIN-FX CHF 16.36 M, NORD-EQ CHF 14.75 M, AARE-HY CHF 9.11 M).

### Step 4: Omnibus Cross-Margin Delivery-Encumbrance Saturation (R4 / S3 -> C3)
1. **Why Averages & Linear Dummies Fail:** 2026 full-year means (`F3 = 4.437 pp`), 2026 delivery-day averages (`F3 = 3.328 pp`), and linear-encumbrance OLS (`F3 = 4.216 pp`) miss multiplicative contention when free pool headroom shrinks simultaneously with surging stress VM demand.
2. **Blind Michaelis-Menten Fit:** Fit `theta[b,d] = theta_max_b * H_avail_d / (H_avail_d + psi_b * L[b,d])` per book on `omnibus_offset_history_2026.csv` paired with daily lot headroom `H_avail_d` (e.g., JURA-CM `theta_max = 0.6551`, `psi = 11.8254`), reducing F3 tight-headroom RMSE to **1.349 pp**.
3. **2027 Peak Overlap Projection:** Evaluate at `H_avail_2027 = CHF 62.00 M` and each book's 2027 stress VM demand from `clearing_schedule_2027.xlsx`. JURA-CM's offset drops to **8.75%** while the remaining five books retain 19.67% to 29.24%. Fixed schedule-weighted average **C3 = 21.32%**.

### Step 5: Reserve Synthesis, Falsification, and Why No Rival Conclusion Survives (R5-R8)
Combining `R_b = D_{b,gross,2027} * (1 - theta_{b,eff,2027}) + H_{b,stress,2027}` yields **Total Pool Reserve CHF 348.25 M** and **Expand-Tier Subtotal CHF 226.90 M** across ALPEN-IR (CHF 78.79 M), JURA-CM (CHF 74.12 M), and NORD-EQ (CHF 73.99 M). Every book sits at least CHF 9.57 M away from its nearest policy boundary (35.0 M or 60.0 M), all 22 honest estimation variants and all 6 independent +/-20% perturbations file the exact same six-book tier classification, and every alternative shortcut or over-correction fails native-unit 2026 falsification residuals by 7.76 times to 25.57 times.
