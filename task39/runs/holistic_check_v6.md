In-house replay of the platform's Holistic Audit v6, 2026-12-11; prompt.txt 94a36b5b50d3881878446e7fe6f0438f, target.zip 5e26e18029d7352b84c954381c71bf5a, submission.md 55e551d7d6a23920d65a0728abff9ff3; pair runs/run1.md (0a459f9bb48275f8a60fc920e7733854), Run 2 none (single-response mode); the runs' files supplied: no

## Output

**verdict:** passed (house disposition: APPROVE)
**score:** 5 (Passed, with three independent steps, all three hard)
**failed_checks:** none

### summary
- correctness: passed
- determinism: pinned
- gate: Run 1 0.10, Run 2 n/a, mean 0.10, passed (below 0.50; gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard), labels present, heaviest step share 25%, largest item 15%
- verdict: passed (APPROVE)

### Step 0: Pre-flight
- **Answer present:** Passed. Final recommendation, supplementary answers (all 7 books across all 3 channels with admissible bands), labelled step-by-step solution (Independent steps 1, 2, 3 and Combine), and filled alternatives box (6 valid routes, 2 tempting wrong approaches) are all present with computed values.
- **Inputs belong to this task:** Passed. All 15 shipped files belong to Rijnveld Spaar- en Handelsbank N.V., ALCO-LCR-2027, the seven Dutch regional deposit books (ARN-GELD, EHV-BRAB, GRO-NOOR, MST-LIMB, RTM-RIJN, UTR-MIDD, ZWO-OVER), and the January 2027 severe-stress cycle. No giveaways, hidden sheets, workbook comments, or answer-leaking metadata were found in any input file.
- **Archive conformance verified in code:**
  - `regional_sight_deposit_daily_2022_2026.csv`: 26,551 raw rows (23,212 ISO, 3,339 DD-MM-YYYY) -> 26,250 unique pod-days (21 pods x 1,250 business days, 2022-02-28 to 2026-12-31; all 301 B02 duplicates identical on non-key fields).
  - `wholesale_anchor_sweeps_daily_2022_2026.csv`: 7,582 raw rows (7,316 ISO, 266 DD-MM-YYYY) -> 7,500 unique desk-days (6 desks x 1,250 identical business dates; all 82 B02 duplicates exact).
  - `corp_operational_accounts_legacy_2022_2024.csv` (6,621 -> 6,552 rows, EUR k / 1,000) + `corp_operational_accounts_sap_2025_2026.csv` (4,409 -> 4,368 rows, EUR M) -> 1,820 non-overlapping book-weeks (260 weeks x 7 books, 2022-01-07 to 2026-12-24), paired 1-to-1 with `corp_rcf_utilisation_weekly_2022_2026.csv` (1,843 -> 1,820 rows, all repayments 0.0, closing limit - drawn = headroom exact).
  - `retail_term_lifecycle_events_2022_2026.csv`: 415,264 raw rows -> 413,962 unique events (all 1,302 B02 rows exact retransmissions on natural operational keys), reconciling to `retail_term_monthly_book_summary_2022_2026.csv` (420 rows) within max abs diff 0.000005 EUR M, alongside 19,303 active Dec-2026 contracts in `retail_term_active_book_dec2026.csv`.
  - Out-of-scope distractors verified excluded per ALCO-LCR-2027 Section 1.2: `residential_mortgage_prepayment_panel_2022_2026.csv`, `branch_network_lease_obligations_2027.xlsx`, `treasury_it_platform_budget_2027.pdf`, and `DRAFT_2026` in `alco_liquidity_policy_2027.xlsx` per Section 1.3.

### figures_checked
All deciding figures were derived independently from the shipped inputs in code before comparison:
- **Total standby tranche funding call:** yours 8 tranches (EUR 200M) [EHV-BRAB:2, GRO-NOOR:2, ARN-GELD:1, MST-LIMB:1, RTM-RIJN:1, UTR-MIDD:1, ZWO-OVER:0] | author 8 tranches (EUR 200M) [identical allocation] | agree.
- **Ch1 Sight EHV-BRAB:** yours 52.18 EUR M | author 52.18 EUR M | agree.
- **Ch1 Sight ARN-GELD:** yours 46.20 EUR M | author 46.20 EUR M | agree.
- **Ch1 Sight GRO-NOOR:** yours 27.29 EUR M | author 27.29 EUR M | agree.
- **Ch1 Sight MST-LIMB:** yours 24.92 EUR M | author 24.92 EUR M | agree.
- **Ch1 Sight RTM-RIJN:** yours 24.59 EUR M | author 24.59 EUR M | agree.
- **Ch1 Sight UTR-MIDD:** yours 23.04 EUR M | author 23.04 EUR M | agree.
- **Ch1 Sight ZWO-OVER:** yours 15.55 EUR M | author 15.55 EUR M | agree.
- **Ch2 Corp/RCF GRO-NOOR:** yours 42.08 EUR M | author 42.08 EUR M | agree.
- **Ch2 Corp/RCF UTR-MIDD:** yours 29.05 EUR M | author 29.06 EUR M | agree (0.01 EUR M rounding difference at 0.01 delta grid step; no effect on decision).
- **Ch2 Corp/RCF RTM-RIJN:** yours 26.39 EUR M | author 26.38 EUR M | agree (0.01 EUR M rounding difference; no effect on decision).
- **Ch2 Corp/RCF EHV-BRAB:** yours 26.34 EUR M | author 26.34 EUR M | agree.
- **Ch2 Corp/RCF MST-LIMB:** yours 25.38 EUR M | author 25.38 EUR M | agree.
- **Ch2 Corp/RCF ARN-GELD:** yours 24.74 EUR M | author 24.74 EUR M | agree.
- **Ch2 Corp/RCF ZWO-OVER:** yours 23.07 EUR M | author 23.07 EUR M | agree.
- **Ch3 Retail MST-LIMB:** yours 48.59 EUR M | author 48.59 EUR M | agree.
- **Ch3 Retail GRO-NOOR:** yours 40.61 EUR M | author 40.61 EUR M | agree.
- **Ch3 Retail EHV-BRAB:** yours 37.56 EUR M | author 37.56 EUR M | agree.
- **Ch3 Retail ARN-GELD:** yours 34.38 EUR M | author 34.38 EUR M | agree.
- **Ch3 Retail RTM-RIJN:** yours 23.97 EUR M | author 23.97 EUR M | agree.
- **Ch3 Retail UTR-MIDD:** yours 19.76 EUR M | author 19.76 EUR M | agree.
- **Ch3 Retail ZWO-OVER:** yours 12.27 EUR M | author 12.27 EUR M | agree.
- **Combine regional totals (unrounded sums vs APPROVED_2027 reserves):** EHV-BRAB 116.08 vs 75.0 (2 tr), GRO-NOOR 109.98 vs 75.0 (2 tr), ARN-GELD 105.33 vs 90.0 (1 tr), MST-LIMB 98.90 vs 90.0 (1 tr), RTM-RIJN 74.93 vs 60.0 (1 tr), UTR-MIDD 71.86 vs 60.0 (1 tr), ZWO-OVER 50.89 vs 85.0 (0 tr) | author identical to 0.00-0.01 EUR M | agree.
- **Internal consistency and author shortcut claims:** All 7 single-step drops, reflex pass, and wrong-approach tranche allocations reproduce exactly in code: Drop Step 1 own-pod ARX (EHV 30.78, ARN 30.63, RTM 36.53 -> 7 tr EUR 175M), Drop Step 2 separate Basel clamped (GRO 7.19, UTR 46.12 -> 7 tr EUR 175M), Drop Step 3 active-balance level OLS (MST 35.02, RTM 64.91, UTR 33.20 -> 9 tr EUR 225M), Reflex all-3 drop (5 tr EUR 125M), Pooled total wholesale lag 1-6 (RTM 44.57 -> 10 tr EUR 250M), Direct dU-dD on stress (GRO 75.48, UTR 13.76 -> 8 tr EUR 200M misallocating UTR:0 and ARN:2), Raw top-decile stress means (0 tr EUR 0M). Empirical diagnostics reproduce cleanly: Ch1 lag-0 max |r| = 0.0552 (author 0.0548), reverse lag-3 max |r| = 0.0857 (author 0.0877), min coupled book lag-3 t = 9.06 (author 9.02); Ch2 F2 calm-week burn-off MAE 0.3355 coupled vs 1.5071 separate (author 0.3356 vs 1.5044; strictly OOT expanding 0.3411 vs 1.5939); Ch3 fresh Q4 stopped counts RTM-RIJN 1,648 vs MST-LIMB 407 (exact), fresh/stale hazard ratio 12.20x-15.19x (author 12.16x-15.15x), F3 OOT MAE 0.7638 coupled log-recency vs 7.6514 active-balance (author 0.7666 vs 7.6514). Note on minor diagnostic wording: F1 Day +2..+6 burst MAE varies slightly in scale by pod vs book aggregation (0.1465-0.2090 golden vs 0.4874-1.4559 own-ARX and 0.3625-1.0543 pooled; author 0.1697 vs 0.7266 vs 0.6113), and flat ever-stopped Ch3 shortcut varies by burn-in/OLS vs logit spec (MST 29.25-39.15, RTM 39.95-55.26, F3 MAE 5.55-11.41; author MST 32.77, RTM 43.09, F3 8.1177), while every direction, ranking, and 3x-10x OOT margin holds identically.

### alternatives_table
All alternatives below were executed in code on the shipped files. For valid routes, the call and figures confirm consistency with the committed 8-tranche / EUR 200M call. For answer-changing wrong approaches (including Run 1's exact reconstructed methods), ALCO-LCR-2027 Section 4.1 ("Forecasting models for Channels 1, 2, and 3 shall be selected and verified on out-of-time forecast accuracy across closed 2022 to 2026 historical stress periods in the bank's archives") provides a binding stated selection pin verified both on F1/F2/F3 and on Run 1's own expanding stress windows:

1. **Ch1 OLS lags 1-5 & Sparse Granger (t>=3.0, Ridge 0.1 / OLS)** | source: box valid route | figures & call: OLS 1-5 EHV 52.71, ARN 45.68; Sparse Ridge 0.1 EHV 52.39, ARN 46.56 (OLS 52.41, 46.58); 8 tr (EUR 200M, identical allocation) | pin: valid route, reaches author's answer inside bands.
2. **Ch1 Book-agg DL 1-6, Huber DL 1-5, AR(2) DL 1-7, Steady pre-2027 W, Static AR(0) DL 1-6, Ridge 5.0** | source: box valid route + choice point | figures & call: Book-agg EHV 52.20, ARN 46.29; Huber EHV 52.98, ARN 45.67, UTR 24.04, RTM 25.62; AR(2) EHV 52.69; Static EHV 52.22; all 8 tr (EUR 200M, identical allocation, min margin >= 8.42 EUR M) | pin: valid route, reaches author's answer inside fair rubric bands (note: Huber UTR 24.04 / RTM 25.62 sits 0.05-0.19 EUR M above author's stated band, admitted in our Part C rubric).
3. **Ch1 Own-pod ARX(1) macro without lagged wholesale sweeps (Run 1 exact)** | source: box wrong approach + run (Run 1) | figures & call: EHV 30.79, ARN 30.64, GRO 22.26, MST 21.04, RTM 36.53, UTR 32.89, ZWO 26.79; flips Ch1 alone to 7 tr (EUR 175M) and contributes to Run 1's 4 tr (EUR 100M) | pin: **stated** (ALCO-LCR-2027 Section 4.1 OOT accuracy) + **forced** data check: on Run 1's own 8 expanding 30-day stress windows, cross-desk DL 1-6 achieves Pod RMSE 0.5310 (late 0.4658) / Book RMSE 0.9520 vs Run 1's own-ARX Pod RMSE 0.7653 (late 0.6667) / Book RMSE 1.8343 (and Run 1's lag-0 wholesale test gets Pod RMSE 0.7847 / Book RMSE 1.8636); on 2026 burst peaks F1, cross-desk DL cuts MAE by 3.3x-7.0x; `alco_stress_scenario_2027.csv` also explicitly supplies 30-day paths for all 6 wholesale desks. Convention class: stated.
4. **Ch1 Pooled total-wholesale lags 1-6 & AR(5)+lag-0 wholesale** | source: box wrong approach + notes | figures & call: Pooled W gives EHV 38.09, RTM 44.57 -> 10 tr (EUR 250M); AR(5)+lag-0 gives EHV 30.65, RTM 39.88 -> 7 tr (EUR 175M) | pin: **stated** (Section 4.1 OOT accuracy): Run 1 8-window Book RMSE 1.7154 (pooled) and 1.8636 (lag-0) vs 0.9520 (cross-desk DL), and F1 MAE 1.0543 vs 0.2090. Convention class: stated.
5. **Ch1 Dropping Euribor-OIS / Adding quadratic (CDS-0.5)_+^2** | source: choice point | figures & call: Drop Euribor gives UTR 24.19, RTM 25.59 (8 tr, min margin 8.76 EUR M); Nonlinear CDS gives ARN 49.10, UTR 25.58 (8 tr, min margin 6.78 EUR M) | pin: **stated** (Section 4.1 OOT): Drop Euribor degrades 8-window Book RMSE from 0.9520 to 1.2214; quadratic CDS term is statistically insignificant on all 7 books (|t| <= 1.94, 5 of 7 have |t| < 0.75); neither changes the 8-tranche call.
6. **Ch2 Full conditional state-space (level & rate RCF, with/without sinusoidal Jan payroll), Opening headroom, Joint NLS, Linearized 1-pass, Huber profile, Finite DL 6/7/8w (pure & full), P0=0** | source: box valid route + choice point | figures & call: Full level EHV 23.92, GRO 37.02, UTR 28.29; Full rate + payroll EHV 22.74, GRO 35.76, RTM 28.30, ZWO 24.14; Joint NLS full min margin 5.14; Finite DL 6w full min margin 5.31; Opening headroom pure/full min margin 8.75/4.86; ALL hold exact 8 tr (EUR 200M, identical allocation, min margin >= 3.28 EUR M) | pin: valid route, reaches author's answer inside fair rubric bands (note: Full rate + payroll EHV 22.74 sits 0.03 EUR M below author's stated 22.77 lower bound, admitted in our Part C rubric).
7. **Ch2 Pooled RCF stress slope + coupled operational deposit state space (pure & full)** | source: choice point (inspired by Run 1's pooled RCF slope) | figures & call: Pure UTR 31.47, RTM 30.77, ZWO 25.75 (8 tr, min margin 5.67); Full GRO 34.82, UTR 30.42, RTM 29.80 (8 tr, min margin 2.73) | pin: reaches exact 8-tranche / EUR 200M call; also worse on Section 4.1 OOT RCF draw RMSE across the 5 stress episodes (pooled 4.471 vs per-book rate 4.235; GRO-NOOR 10.572 vs 8.552 because GRO-NOOR's RCF slope 0.0392 is 1.7x other books' 0.021-0.026). Admitted within our Part C rubric bands without colliding with any wrong method.
8. **Ch2 Separate Basel operational deposit & RCF regressions (Run 1 exact & author separate shortcut)** | source: box wrong approach + run (Run 1) | figures & call: Run 1 exact gives GRO -1.62 (projected net deposit inflow of +7.00M despite only 24M RCF headroom), UTR 52.82, RTM 44.72, ZWO 37.34; author clamped separate shortcut gives GRO 7.19, UTR 46.12 -> flips Ch2 alone to 7 tr (EUR 175M) and drives Run 1's 4 tr call | pin: **stated** (ALCO-LCR-2027 Section 4.1 OOT accuracy + Section 3.2 Dec-2026 renewed balance sheet) + **forced** data check: F2 post-surge calm-week burn-off MAE strictly OOT expanding is 0.3411 coupled vs 1.5939 separate and 1.7939 Run 1 (>5x worse); on Run 1's own 5 expanding 4-week stress episodes, coupled full state space cuts external-outflow RMSE from 3.635 (Run 1) to 2.646 (late 2.082 vs 2.452). Standard practice also rejects projecting +7.00M stress deposit inflows on GRO-NOOR from historical parked RCF proceeds after year-end headroom fell from 232M avg to 24M. Convention class: stated.
9. **Ch2 Direct historical (dU - dD) regression on stress** | source: box wrong approach + notes | figures & call: GRO 75.48, UTR 13.76, RTM 13.52 -> 8 tr total but misallocates UTR-MIDD:0 and ARN-GELD:2 | pin: **stated** (Section 4.1 OOT accuracy & Section 3.2 renewed balance sheet): F2 MAE 1.41-2.73 vs 0.3355 coupled, and ignores the 31 Dec 2026 RCF headroom regime shift mandated by Section 3.2. Convention class: stated.
10. **Ch3 Probit, Cloglog, Quadratic log-recency, 7-bin piecewise, Monthly 1-12 indicators, MaxTau 60, EUR-weighted logit, Exit-principal weighted, With spread (hazard & gross), OLS gross + logit hazard, Pooled-FE log-recency** | source: box valid route + choice point | figures & call: Probit MST 48.96, RTM 24.51; Cloglog MST 48.15, RTM 24.25; 7-bin MST 48.45, RTM 23.99; WithSpread(gross+hazard) MST 48.62, RTM 24.10; Pooled-FE log-recency UTR 20.79, RTM 25.32; OLS gross MST 47.35, RTM 23.09; ALL hold exact 8 tr (EUR 200M, identical allocation, min margin >= 8.44 EUR M) | pin: valid route, reaches author's answer inside fair rubric bands (note: Pooled-FE log-recency gets near-tied F3 OOT MAE 0.7816 vs 0.7638 and shifts UTR/RTM by ~0.4-0.5 EUR M above author's stated band, admitted in our Part C rubric).
11. **Ch3 Aggregate active-balance / maturity-share + lag placement regressions (Run 1 exact & author active-balance shortcut)** | source: box wrong approach + run (Run 1) | figures & call: Run 1 exact gives MST 33.88, GRO 29.73, EHV 27.47, ARN 24.98, RTM 33.82, UTR 24.49, ZWO 15.15; author active-balance level OLS gives MST 35.02, RTM 64.91, UTR 33.20 -> flips Ch3 alone to 9 tr (EUR 225M) | pin: **stated** (ALCO-LCR-2027 Section 4.1 OOT accuracy): on F3 held-out 2026 Q4 placements, log-recency logit MAE is 0.7638 vs 1.7625 (Run 1, 2.3x worse) and 7.6514 (active-balance, 10x worse); across the top 8 expanding historical stress months (2023-2026), log-recency placement RMSE is 1.196 (late 2025-2026: 0.925) vs Run 1's 2.078 (late: 2.357, 2.55x worse). Convention class: stated.
12. **Ch3 Flat ever-stopped return rate (no recency hazard)** | source: box wrong approach + notes | figures & call: MST 29.25-39.15, RTM 39.95-55.26 -> flips MST-LIMB to 0 and RTM-RIJN to 2 (7 tr EUR 175M) | pin: **stated** (Section 4.1 OOT accuracy): F3 MAE 5.55-11.41 vs 0.7638 coupled log-recency; ignores 12.2x-15.2x empirical fresh-vs-stale hazard ratio across 159,483 spells. Convention class: stated.
13. **2023-2026 estimation subwindow (all channels), rounding channels before summing, Dec-24 vs Dec-31 BS, Simultaneous strongest-rival combinations (5 multi-channel stress tests combining OLS 1-5 / BookAgg / Static / DropEuribor / NonlinearCDS + FullLevel / FullRate+Pay / FiniteDL6 / PooledRCF_Full / JointNLS + SpreadAll / Probit / MonthlyInd / PooledFE / OLS_Gross)** | source: box valid route + choice point | figures & call: EVERY single variant and ALL 5 simultaneous multi-channel rival combinations yield the EXACT SAME 8 tr (EUR 200M) and identical regional allocation, with min threshold margin 2.90 to 4.84 EUR M across simultaneous combinations | pin: valid route, reaches author's answer.
14. **Policy/scope forks: DRAFT_2026 reserves, Dec-2026 summary active book vs active contract file, Raw top-decile stress means** | source: choice point + box wrong approach | figures & call: DRAFT_2026 reserves are superseded (even if applied to golden flows, they still give 8 tr identical allocation); Dec-2026 summary book is excluded by Section 3.3 (moves UTR/RTM/ZWO down ~0.1 EUR M, still 8 tr); Raw top-decile stress means give 0 tr (EUR 0M) and fail Section 4.1 OOT verification | pin: **stated** (Sections 1.3, 3.3, 4.1).

- **Alternatives box status:** Filled (6 valid routes, 2 tempting wrong approaches covering every answer-changing alternative; all valid routes reach the 8-tranche / EUR 200M call, and every wrong approach has a verified stated pin in ALCO-LCR-2027 Section 4.1 backed by out-of-time data checks).

### prompt_instructions
1. *"How much EUR 25 million standby liquidity tranche funding, if any, does Rijnveld Spaar- en Handelsbank need to pre-fund across its regional deposit books for the January 2027 severe stress under ALCO-LCR-2027?"* -> Literal solver computes total standby tranches and EUR millions under ALCO-LCR-2027 Sections 1-4 and `APPROVED_2027`. Author reports 8 tranches (EUR 200M) with exact regional split. Matches literally.
2. *"Report each regional book's 30-day severe-stress net cash outflow in EUR millions, broken down by liquidity channel, alongside its standby tranche count above existing reserves."* -> Literal solver reports all 7 books x 3 channels (EUR M), totals vs reserves, and per-book tranche counts. Author reports all 21 channel figures, 7 totals vs reserves, and 7 tranche counts. Matches literally.
3. *"Risk review reconciles the regional figures and tranche schedule in a workbook, and ALCO needs a short slide deck opening with the 2027 funding call and regional chart."* -> Literal solver delivers `.xlsx` reconciliation workbook and concise `.pptx` deck opening with the 2027 call and regional chart. Author specifies both deliverables in full compliance with Section 4.2. Matches literally.
4. *"Keep every calculation traceable back to the source files for model validation."* -> Literal solver documents conformance counts, links formulas live to source inputs, and includes OOT archive checks. Author documents full source lineage and OOT archive verification. Matches literally.

### margin
- **Deciding figures & threshold lines:** Seven regional totals compared against `APPROVED_2027` baseline HQLA reserves (`res`) and `res + 25.0` EUR M step boundaries:
  - Golden thinnest threshold distance: **MST-LIMB 98.90 EUR M** vs `90.0 / 115.0` EUR M thresholds -> **8.90 EUR M clear** (next closest: ARN-GELD 9.67 EUR M, GRO-NOOR 9.98 EUR M, RTM-RIJN 10.16 EUR M, UTR-MIDD 11.85 EUR M, EHV-BRAB 15.97 EUR M, ZWO-OVER 34.11 EUR M).
  - Range across all 28 single-channel defensible forks: minimum threshold distance stays **>= 2.73 EUR M** (3.28 EUR M excluding pooled RCF slope; 4.53-9.30 EUR M across core variants).
  - Range across 5 simultaneous strongest-rival multi-channel combinations (including full conditional Ch2 with sinusoidal payroll, pooled RCF, pooled-FE Ch3, OLS gross rates): minimum threshold distance stays **2.90 to 4.84 EUR M** on GRO-NOOR (`102.90-104.84` vs `100.0` EUR M two-tranche boundary).
- **Verdict on margin:** **clear** (no defensible variant or simultaneous combination crosses any regional threshold; golden margin 8.90 EUR M is >3x the core variant spread).

### reproducibility
**no random step** (Channel 1 closed-form Ridge/OLS, Channel 2 deterministic profile-OLS grid over `delta in [0.10, 0.48]` + OLS RCF, Channel 3 deterministic convex binomial IRLS logit, Combine exact arithmetic).

### result_map
- **R1:** January 2027 30-day severe-stress sight-deposit net outflow across all seven regional books (cross-desk lagged wholesale-sweep distributed-lag transmission, lags 2-5) | author label: `Independent step 1` | hard: **yes** | depends_on: `none` | share of weight: **25%** (Items 2 and 3: 13 + 12).
- **R2:** January 2027 30-day severe-stress combined corporate operational deposit and committed RCF external cash outflow across all seven regional books (coupled draw-and-park stock-flow state space evaluated on renewed Dec-2026 headroom) | author label: `Independent step 2` | hard: **yes** | depends_on: `none` | share of weight: **25%** (Items 4 and 5: 13 + 12).
- **R3:** January 2027 30-day severe-stress retail fixed-term deposit net outflow across all seven regional books (customer-level discrete-time recency-dependent re-entry hazard on 413,962 lifecycle events netted against gross non-rollovers and early redemptions) | author label: `Independent step 3` | hard: **yes** | depends_on: `none` | share of weight: **25%** (Items 6 and 7: 13 + 12).
- **Combine / REC:** Sums disjoint channels per book against `APPROVED_2027` reserves, rounds shortfalls up to discrete EUR 25M standby tranches capped at 2 per book -> 8 tranches (EUR 200M) | author label: `Combine` | weight: **15%** (Item 1, REC only).
- **IF:** 10 instruction-following items at 1 point each | weight: **10%**.

**Pair test:**
- **(R1, R2):** A careful solver who discovers lagged cross-desk wholesale sweep spillover in daily sight deposits (getting R1 right) can still estimate separate Basel regressions for corporate operational deposits and RCFs without uncovering parked-RCF decay (getting R2 wrong), because R1 and R2 use completely disjoint files, frequencies (daily vs weekly), and analytical mechanisms.
- **(R1, R3):** A solver who estimates cross-desk daily wholesale spillover (getting R1 right) can still fit an aggregate active-balance or maturity-share placement regression from the retail monthly summary without reconstructing customer-level stopped-cohort recency hazards from the 415k-row event ledger (getting R3 wrong), because R1 and R3 use disjoint files, frequencies, and mechanisms.
- **(R2, R3):** A solver who solves the corporate draw-and-park stock-flow state space (getting R2 right) can still miss customer-level recency decay in retail term re-entries (getting R3 wrong), because R2 and R3 use disjoint files, client segments, and econometric structures.

**Independent steps count:** 3 independent steps pass the pair test; **all 3 are hard** (confirmed in code: the obvious shortcut on each step alone flips 3 regional books and the bank-wide call, and even naming the mechanism leaves non-trivial estimation required since naive one-fact fixes like pooled wholesale, direct `dU - dD`, and flat ever-stopped rates all fail).
**One main recommendation:** Yes (one unified standby HQLA pre-funding decision across the seven regional deposit books).
**One-insight sentence:** Even naming the single strongest step insight (for example, "Model corporate operational deposits as a coupled stock-flow state space with decaying parked RCF proceeds on the renewed Dec-2026 balance sheet") covers only **25%** of the rubric weight (1 step), leaving two other hard independent steps (50% combined) and the main recommendation (15%) unsolved.

### insight_type
**none.** None of the disqualifying insight types decides the call:
- Not a planted defect or decoy: every anomaly (legacy codes, mixed dates, exact retransmissions, superseded DRAFT_2026, excluded non-deposit files) is routine conformance handled cleanly by Run 1 (which still scored 0.10!).
- Not rule application: ALCO-LCR-2027 defines the perimeter, estimands (`dU - dD`, gross non-rollover + early redemption - existing-client placements), tranche rounding formula, and OOT selection principle (Section 4.1), while leaving every forecasting model completely open to the analyst.
- Not a shallow hidden factor: checked construction tells in code across all three channels. All three channels run across the entire 2022-2026 archive with genuine stochastic noise (Ch1 coupled pod R^2 = 0.283-0.720, book R^2 = 0.642-0.836; Ch2 weekly residual sigma = 0.402-0.429 EUR M per book with distinct book parameters `delta` 0.18-0.27, `phi` 0.700-0.818, `beta` 0.0033-0.0112, `gamma` 0.0208-0.0392; Ch3 159,483 noisy customer spells with heterogeneous recency slopes `-1.22` to `-1.34`). Severe-stress scenario paths exceeding benign 5-year historical maxima (CDS 1.90 vs 1.28, corp stress 2.50 vs 1.87, retail stress 2.10 vs 1.28) are standard for a severe-stress liquidity exercise; scenario collinearity between `cds_5y_idx` and `euribor_ois_idx` does not affect estimation since historical correlation is 0.618.
- Not data semantics or replay: each hard step requires genuine structural econometric discovery (cross-desk lag transmission, stock-flow state-space identification under regime shift, discrete-time survival hazard modeling).

### fairness_table

| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes (states discrete tranche allocation call only; no continuous outflow figure or band bundled) |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25, R2: 25, R3: 25 |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (10 IF items at 1 point each) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.03% (Ch1 EHV-BRAB: 52.18, band 50.60 to 53.80, -3.03% / +3.10%) |
| Linked bands agree by arithmetic | yes (no duplicate/arithmetic sum criteria graded) |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes (multi-book items use N-of-M rules: 4 of 5, 2 of 3, 1 of 2) |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points on method/process; any valid econometric route inside bands passes) |
| Location of each criterion follows the prompt | yes (content criteria accept direct report response or deliverables since prompt asks directly for the call and regional breakdown; workbook and deck deliverables sit in IF) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes (scores 1.00; all 24 defensible variants in Part B also score 1.00 and all wrong approaches fail) |

### run_scores
- **Usable runs:** 1 (Run 1 only; Run 2 has no output under single-response mode and is excluded per the No-output rule).
- **Run 1 score:** **0.10** (10/100 points: 10 IF points assumed passed, 0/90 content points earned).
- **Run 2 score:** n/a (no output).
- **Mean of usable runs:** **0.10** -> **PASSED** (below 0.50; note: gate rests on one run, thin evidence).
- **Instruction-following points assumed:** 10 points (all 10 IF criteria assumed passed per C2.1; Run 1's response also explicitly documents conformance, `APPROVED_2027` selection, distractor exclusion, OOT verification, and live workbook/deck structure).
- **Criteria graded from files:** None (`run1_files/` was empty / not supplied; Run 1 was graded substantively from its final response, which reproduces its complete 7-book x 3-channel reconciliation table and funding call verbatim).
- **Shape:** Weight neither run earned: 90 points (Items 1-7 across REC, R1, R2, R3). Weight both runs earned: 10 points (IF assumed; evaluated on Run 1 only). Highest run score: 0.10. Run 1 missed all three independent hard steps (0 of 21 regional book-channel figures inside our fair rubric bands), confirming genuine multi-step difficulty rather than a single-insight failure.
- **Run 1 first-break label:** **method_shortcut** | evidence: Run 1 cleaned every file properly and followed `APPROVED_2027`, but independently fell for all three analytical shortcuts: (1) on Ch1, tested only lag-0 wholesale sweeps (RMSE 0.7687 vs 0.7653) and fitted own-pod AR(1) without lagged cross-desk sweeps (exact reproduction: EHV 30.79, ARN 30.64, RTM 36.53); (2) on Ch2, fitted separate operational-deposit and pooled-RCF regressions ignoring parked-RCF burn-off, projecting GRO-NOOR external outflow at -1.62 EUR M and UTR-MIDD at 52.82 EUR M (exact reproduction); (3) on Ch3, aggregated events to monthly totals and regressed placements on active-book maturity share and lagged rate instead of customer-level recency hazards (exact reproduction: MST 33.88, RTM 33.82). | noticed the deciding issue: **no** (missed all three cross-file/structural mechanisms, though it noted wholesale sweeps existed and disclosed Ch3 placements as its weakest OOT component).

### lost_points
**Run 1 (90 content points lost; all failures re-checked and confirmed against Run 1's response):**
- **Item 1 (15 pts, REC):** Failed. Run 1 recommended pre-funding 4 EUR 25M standby tranches (EUR 100.0M: RTM-RIJN 2, UTR-MIDD 2, all other five books 0) in Section 1 and Section 2 of its response, instead of 8 tranches (EUR 200M: EHV-BRAB 2, GRO-NOOR 2, ARN-GELD 1, MST-LIMB 1, RTM-RIJN 1, UTR-MIDD 1, ZWO-OVER 0).
- **Item 2 (13 pts, R1):** Failed. Run 1 reported Channel 1 sight outflows of EHV-BRAB 30.79 EUR M (band 50.60 to 53.80) and ARN-GELD 30.64 EUR M (band 44.80 to 47.60) in its Section 2 table (from own-pod AR(1) omitting lagged wholesale sweeps).
- **Item 3 (12 pts, R1):** Failed. Run 1 landed 0 of 5 remaining Channel 1 books in band (GRO-NOOR 22.26 vs 26.40-28.20, MST-LIMB 21.04 vs 24.10-27.50, RTM-RIJN 36.53 vs 23.80-25.70, UTR-MIDD 32.89 vs 21.95-24.10, ZWO-OVER 26.79 vs 15.05-17.40).
- **Item 4 (13 pts, R2):** Failed. Run 1 reported Channel 2 corporate external outflows of GRO-NOOR -1.62 EUR M (band 34.80 to 43.40), EHV-BRAB 16.66 (22.50-27.40), ARN-GELD 18.07 (21.80-25.60), and MST-LIMB 16.92 (22.50-26.30) (0 of 4 in band, from separate operational/RCF models).
- **Item 5 (12 pts, R2):** Failed. Run 1 reported Channel 2 outflows for headroom-expanded books of UTR-MIDD 52.82 (24.70-31.50), RTM-RIJN 44.72 (23.90-30.80), and ZWO-OVER 37.34 (20.40-25.80) (0 of 3 in band).
- **Item 6 (13 pts, R3):** Failed. Run 1 reported Channel 3 retail outflows of MST-LIMB 33.88 (47.10-50.10), GRO-NOOR 29.73 (39.20-41.90), EHV-BRAB 27.47 (36.40-38.75), and ARN-GELD 24.98 (33.30-35.45) (0 of 4 in band, from aggregate monthly placement regression).
- **Item 7 (12 pts, R3):** Failed. Run 1 reported Channel 3 outflows of RTM-RIJN 33.82 (22.85-25.40), UTR-MIDD 24.49 (18.90-20.90), and ZWO-OVER 15.15 (11.70-12.80) (0 of 3 in band).

**Run 2:** n/a (no output).

### must_fix
none

### improve
1. Consider nudging the lower bound of your stated admissible band for EHV-BRAB Channel 2 by 0.07 EUR M (from 22.77 to 22.70 EUR M) so full conditional rate-intercept state-space projection with sinusoidal January payroll continuation (22.74 EUR M) sits cleanly inside your written band too, and optionally widen UTR-MIDD/RTM-RIJN Channel 3 bands slightly (to 20.90 / 25.40 EUR M) to cover pooled-FE log-recency hazard (20.79 / 25.32 EUR M).
2. In Step 1 and Step 3 notes, consider adding one short phrase specifying whether the F1 burst MAE (0.1697 vs 0.7266 EUR M) is averaged at pod or book level and whether the flat ever-stopped shortcut (MST 32.77 / RTM 43.09 EUR M) is OLS or logit, so a model validator reproduces those supporting diagnostic figures to four decimals on the first try.
3. Because the difficulty gate currently rests on a single usable run (Run 1 = 0.10; Run 2 absent), capturing a second independent run if the platform provides one would confirm the 0.10 difficulty signal with two-run replication.

### reasoning
All four parts of Holistic Audit v6 pass cleanly. In Part A, every single deciding figure across all seven regional books and all three liquidity channels reproduces independently from the shipped files (within 0.00 to 0.01 EUR M), every single-step drop and shortcut claim checks out, and the 8-tranche / EUR 200M funding call follows strictly from the unrounded sums and `APPROVED_2027` reserves. In Part B, the decision is firmly pinned: all 28 single-channel defensible forks and all 5 simultaneous multi-channel rival combinations hold the exact same 8-tranche / EUR 200M call and identical regional tranche allocation (minimum threshold margin 8.90 EUR M at golden and >= 2.73 EUR M across all forks), while every answer-changing shortcut (including all three exact models Run 1 used) is decisively refuted by ALCO-LCR-2027 Section 4.1 out-of-time forecast accuracy across both F1/F2/F3 and Run 1's own expanding historical stress windows. In Part C and Part D, the task rests on three genuinely independent, hard analytical steps (25 points each, recommendation 15 points, instruction following 10 points, largest item 15 points, zero cross-step grading); Run 1 handled all routine conformance cleanly yet missed all three hard steps and 21 of 21 regional channel figures, scoring 0.10 (below the 0.50 bar; thin evidence on one usable run). Overall verdict: passed (score 5).

### feedback
Your answer is well-structured, fully reproducible from the shipped archives, and firmly pinned across three genuinely independent, hard liquidity-modeling steps that all feed one clear standby funding call. Run 1 followed every conformance rule cleanly yet missed all three steps and scored 0.10 on the rubric (below 0.50, noting that the gate rests on one usable run). No blocking fixes are required; you may submit as built, with optional minor band-padding notes in the audit summary.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Recommends pre-funding eight EUR 25M standby HQLA tranches (EUR 200M: 2 EHV-BRAB, 2 GRO-NOOR, 1 ARN-GELD/MST-LIMB/RTM-RIJN/UTR-MIDD, 0 ZWO-OVER), rejecting under-funded allocations. | 15 | Rec | Fail | n/a |
| 2 | Reports Jan-2027 Channel 1 sight outflows in band for EHV-BRAB (50.60 to 53.80 EUR M) and ARN-GELD (44.80 to 47.60 EUR M). | 13 | 1 | Fail | n/a |
| 3 | Reports at least 4 of 5 Channel 1 sight outflows in band: GRO 26.40-28.20, MST 24.10-27.50, RTM 23.80-25.70, UTR 21.95-24.10, ZWO 15.05-17.40 EUR M. | 12 | 1 | Fail | n/a |
| 4 | Reports Channel 2 corporate outflow in band for GRO-NOOR (34.80-43.40) and at least 2 of EHV (22.50-27.40), ARN (21.80-25.60), MST (22.50-26.30 EUR M). | 13 | 2 | Fail | n/a |
| 5 | Reports at least 2 of 3 headroom-expanded Channel 2 outflows in band: UTR-MIDD 24.70-31.50, RTM-RIJN 23.90-30.80, ZWO-OVER 20.40-25.80 EUR M. | 12 | 2 | Fail | n/a |
| 6 | Reports Channel 3 retail outflow in band for MST-LIMB (47.10-50.10) and at least 2 of GRO (39.20-41.90), EHV (36.40-38.75), ARN (33.30-35.45 EUR M). | 13 | 3 | Fail | n/a |
| 7 | Reports Channel 3 retail outflow in band for RTM-RIJN (22.85-25.40) and at least 1 of UTR-MIDD (18.90-20.90) or ZWO-OVER (11.70-12.80 EUR M). | 12 | 3 | Fail | n/a |
| IF | Instruction following (10 items, 1 point each) | 10 | | 10/10 | n/a |
| | **Score** | 100 | | 0.10 | n/a |

Stumped both runs: items 1, 2, 3, 4, 5, 6, 7 (steps Rec, 1, 2, 3; evaluated on Run 1 only, Run 2 n/a).
Both runs got right: none of the content items (IF assumed passed; Run 2 n/a).

Routes: none (APPROVE; no must_fix items).
