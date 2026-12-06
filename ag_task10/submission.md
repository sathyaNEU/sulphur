# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation

## Final Recommendation

Under Vestland Kystgjensidig Forsikring Solvency-II Circular VKF-2027-02 (adequacy hurdles at 0.0 NOK M Capital Injection and 35.0 NOK M Adequate across all 7 active coastal underwriting zones evaluated as of 2026-10-31 ahead of the 2027 North Sea winter storm season), classify **three zones as Capital Injection (< 0.0 NOK M)**, **two zones as Watchlist (0.0 NOK M to < 35.0 NOK M)**, and **two zones as Adequate (>= 35.0 NOK M)**, executing pre-winter member capital injections totaling **45.71 NOK M** in strict ascending net capital margin order:

- **Priority 1 Capital Injection (< 0.0 NOK M):** (1) `SOGN-YTRE` (Ytre Sogn Fjord Coast: **-27.49 NOK M**, band -30.92 NOK M to -23.88 NOK M), (2) `BERGEN-S` (Bergen South Archipelago: **-12.44 NOK M**, band -16.44 NOK M to -8.94 NOK M), and (3) `HARD-FJORD` (Hardanger Inner Fjord: **-5.78 NOK M**, band -5.78 NOK M to -4.73 NOK M). Capital Injection group unweighted mean margin: **-15.24 NOK M** (band -16.50 NOK M to -12.88 NOK M).
- **Priority 2 Watchlist (0.0 NOK M to < 35.0 NOK M):** (4) `SUNN-KYST` (Sunnfjord Outer Coast: **12.40 NOK M**, band 9.90 NOK M to 17.11 NOK M) and (5) `NORD-FJORD` (Nordfjord Basin: **25.79 NOK M**, band 22.72 NOK M to 26.18 NOK M). Watchlist group unweighted mean margin: **19.09 NOK M** (band 17.14 NOK M to 21.37 NOK M).
- **Adequate (>= 35.0 NOK M):** (6) `HAUG-NES` (Haugaland Headland: **55.69 NOK M**, band 55.50 NOK M to 55.92 NOK M) and (7) `ROMS-BUKT` (Romsdal Bay Corridor: **89.54 NOK M**, band 89.42 NOK M to 89.86 NOK M). Adequate group unweighted mean margin: **72.62 NOK M** (band 72.46 NOK M to 72.89 NOK M).
- **Full-Portfolio Totals:** Unweighted seven-zone mean net catastrophe capital margin is **19.67 NOK M** (band 19.00 NOK M to 20.88 NOK M), with total capital shortfall below zero of **45.71 NOK M** (band 38.63 NOK M to 49.51 NOK M).

This capital allocation explicitly rejects both the naive direct route (zero pending renewal uplift, historical average per-storm severity, and standalone unexhausted per-zone treaty recoveries, which classifies all seven zones as Adequate between 52.44 NOK M and 118.77 NOK M) and the standard pooled-analytics route (flat portfolio-average renewal uplift, linear unclustered surge-damage regression, and pro-rata aggregate treaty allocation, which misclassifies all four open zones, reports `SOGN-YTRE` at 28.35 NOK M, `BERGEN-S` at 36.13 NOK M, `HARD-FJORD` at 32.02 NOK M, and wrongly flags `NORD-FJORD` for Capital Injection at -3.27 NOK M; composite native-unit falsification error 32.05 times vs 1.00 times). All 20 one-at-a-time variants, all 294 Cartesian combinations (0 tier flips, 0 rank swaps), and all 6 independent stream perturbations (0 flips) confirm the exact seven-zone adequacy classification and ascending rank order with zero straddling bands (minimum threshold margin 5.78 NOK M on `HARD-FJORD`).

Deliverables produced: `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx`.

## Supplementary Questions

### 1. Seven-Zone Projected 2027 Solvency-II Net Catastrophe Capital Margins, Uncertainty Bands, and Adequacy Tiers

| Priority | Zone | Name | Allocated Capital | Base Loss | S1 Renewal Uplift | S2 Cluster Surge Loss | S3 Treaty Recovery | Net Capital Margin | Uncertainty Band | Shortfall Below 0.0 | Adequacy Tier |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| 1 | `SOGN-YTRE` | Ytre Sogn Fjord Coast | 76.00 | 18.00 | 58.04 | 49.45 | 22.00 | **-27.49** | -30.92 NOK M to -23.88 NOK M | 27.49 | Capital Injection |
| 2 | `BERGEN-S` | Bergen South Archipelago | 126.00 | 20.00 | 10.66 | 109.78 | 2.00 | **-12.44** | -16.44 NOK M to -8.94 NOK M | 12.44 | Capital Injection |
| 3 | `HARD-FJORD` | Hardanger Inner Fjord | 64.00 | 18.00 | 17.83 | 33.94 | 0.00 | **-5.78** | -5.78 NOK M to -4.73 NOK M | 5.78 | Capital Injection |
| 4 | `SUNN-KYST` | Sunnfjord Outer Coast | 82.00 | 17.00 | 32.96 | 60.63 | 41.00 | **12.40** | 9.90 NOK M to 17.11 NOK M | 0.00 | Watchlist |
| 5 | `NORD-FJORD` | Nordfjord Basin | 49.00 | 16.50 | 12.16 | 56.55 | 62.00 | **25.79** | 22.72 NOK M to 26.18 NOK M | 0.00 | Watchlist |
| 6 | `HAUG-NES` | Haugaland Headland | 98.00 | 13.50 | 3.85 | 24.96 | 0.00 | **55.69** | 55.50 NOK M to 55.92 NOK M | 0.00 | Adequate |
| 7 | `ROMS-BUKT` | Romsdal Bay Corridor | 68.00 | 14.00 | 3.62 | 18.84 | 58.00 | **89.54** | 89.42 NOK M to 89.86 NOK M | 0.00 | Adequate |

### 2. Tier Cohort Means, Full-Portfolio Totals, and Decisive Component Reconciliation

- **Capital Injection Group Unweighted Mean (`SOGN-YTRE`, `BERGEN-S`, `HARD-FJORD`):** **-15.24 NOK M** (band -16.50 NOK M to -12.88 NOK M).
- **Watchlist Group Unweighted Mean (`SUNN-KYST`, `NORD-FJORD`):** **19.09 NOK M** (band 17.14 NOK M to 21.37 NOK M).
- **Adequate Group Unweighted Mean (`HAUG-NES`, `ROMS-BUKT`):** **72.62 NOK M** (band 72.46 NOK M to 72.89 NOK M).
- **Full-Portfolio Unweighted Mean Net Capital Margin (7 zones):** **19.67 NOK M** (band 19.00 NOK M to 20.88 NOK M).
- **Total Portfolio Capital Shortfall Below 0.0 NOK M:** **45.71 NOK M** (band 38.63 NOK M to 49.51 NOK M).
- **Ytre Sogn (`SOGN-YTRE`) Pending 2027 Renewal Uplift (C1):** **58.04 NOK M** (band 55.17 NOK M to 58.18 NOK M), driven by 375 pending 2027 policies (87.6% of book, 82.1% sited below +3.50 m NN2000, mean valuation vintage 3.61 years, fitted CPI slope 0.0891/yr and low-elevation deductible reset 0.3982).
- **Bergen South (`BERGEN-S`) 1-in-200 Winter Storm-Surge Cluster Loss (C2):** **109.78 NOK M** (band 109.30 NOK M to 111.77 NOK M), reflecting convex surge power-law exponent 2.529 and 14-day Rossby-wave storm-cluster amplification +61.6% calibrated across 87 historical storms (39 clustered) evaluated on the three 2027 scenario cyclones.
- **Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Spread (C3):** **22.00 NOK M** (band 18.92 NOK M to 22.00 NOK M), reflecting 22.00 NOK M chronological treaty recovery for early-winter `SOGN-YTRE` storms minus 0.00 NOK M for late-winter `HARD-FJORD` storms arriving after the shared 185.0 NOK M regional aggregate limit is exhausted.

## Critical Components

1. **Ytre Sogn Pending 2027 Renewal Uplift (`C1_sogn_renewal_uplift_nok_m`):** **58.04 NOK M** (acceptable cross-specification range 55.17 NOK M to 58.18 NOK M), reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S1_Renewal_Uplift`).
2. **Bergen South 1-in-200 Winter Storm-Surge Cluster Loss (`C2_bergen_cluster_tail_nok_m`):** **109.78 NOK M** (acceptable cross-specification range 109.30 NOK M to 111.77 NOK M), reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S2_Surge_Cluster`).
3. **Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Difference (`C3_sogn_minus_hard_treaty_spread_nok_m`):** **22.00 NOK M** (acceptable cross-specification range 18.92 NOK M to 22.00 NOK M), reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S3_Treaty_Replay`).

## Step-by-Step Solution

### Step 1 (R1): Six-Table Underwriting, Claims, Meteorology, and Treaty Conformance

Using `Zone_Station_Crosswalk` in `coastal_zone_underwriting_register.xlsx`, normalize pre-2024 legacy zone codes (`VK-Z1` through `VK-Z7` to `SOGN-YTRE` through `HAUG-NES`) and meteorological station IDs (`NO-K1` through `NO-K7` to `MET-V01` through `MET-V07`), harmonize mixed `DD-MM-YYYY` and `YYYY-MM-DD` date strings, filter `Zone_Capital_Register` strictly to `register_status = ACTIVE` (7 active zones, excluding 4 superseded `DRAFT_2026` snapshots), and drop 145 `SUPERSEDED` draft rows in `policy_renewal_endorsement_schedule_2024_2027.csv`. Exact reconciled control totals: 35,549 storm property claims spanning 526 historical storms (`D1`), 526 closed storm event register entries reconciling total paid indemnity 1-to-1 (`D1b`), 168 historical aggregate treaty bordereau event rows across 8 winter seasons (`D2`), 5,531 policy endorsement records (2,609 `RENEWED`, 1,344 `PENDING_2027`, 1,433 `CURRENT_2026`, `D3`), 677 2026 regional broker renewal bordereau records (`D3b`), 26,314 6-hourly North Sea synoptic barometric and coastal surge observations (`D4`), and 21 statutory 2027 winter storm-scenario events (`D5`). Pleasure-craft marina renewals, commercial aquaculture net-pen inspections, and inland forestry firewatch logs sit outside coastal storm-surge Solvency-II capital adequacy.

### Step 2 (R2, Stump S1): Staggered Pending 2027 Renewal Inflation and Low-Elevation Deductible Reset (C1)

From raw `prior_valuation_date`, `renewal_effective_date`, `parcel_elevation_m_nn2000`, and exposure columns in `D3`, compute valuation vintage `v_age = (renewal_date - prior_valuation_date) / 365.25`, low-elevation indicator `I_low = 1(elevation < 3.50 m NN2000)`, and realized fractional uplift `(renewed - expiring) / expiring` across historical `RENEWED` records. Fitting per-zone no-intercept OLS `uplift = b_age * v_age + b_ded * I_low` and summing `expiring_exposure * pred_uplift` across `PENDING_2027` policies gives `SOGN-YTRE` C1 = **58.04 NOK M** (vs `HAUG-NES` at 3.85 NOK M). Applying a flat portfolio-average uplift (`reflex`) cuts `SOGN-YTRE` C1 to 18.37 NOK M (lifting `SOGN-YTRE` to 12.18 NOK M, wrong Watchlist tier), while vintage-age CPI indexation omitting low-elevation deductible resets (`ofs_s1`) understates C1 at 28.76 NOK M and still misclassifies `SOGN-YTRE`.

### Step 3 (R3, Stump S2): Convex Power-Law Storm-Surge Severity and 14-Day Cluster Amplification (C2)

Aggregating `D1` claim payments by canonical `(zone_code, storm_id)` and joining to `D4` synoptic tracks yields each historical storm's peak coastal surge `S_pk` (cm) and peak date. Sorting storms chronologically within each zone identifies genuine 14-day Rossby-wave storm clusters (`I_cl = 1` whenever a prior storm in the same zone with peak surge >= 120 cm struck within 14 calendar days). Fitting log-linear power-law models `log(Loss) = b0 + alpha * log(S_pk/100) + gamma * I_cl` with Duan smearing correction per zone and evaluating on the three 2027 statutory winter scenario storms in `D5` yields `BERGEN-S` C2 = **109.78 NOK M** (convex exponent 2.529, cluster multiplier +61.6%) vs `ROMS-BUKT` at 18.84 NOK M. Linear unclustered surge regression (`reflex`) understates `BERGEN-S` C2 at 79.79 NOK M (lifting `BERGEN-S` to 17.56 NOK M, wrong Watchlist tier), and fitting an unclustered power law omitting 14-day saturation (`ofs_s2`) gives 93.46 NOK M, still flipping `BERGEN-S` out of Capital Injection.

### Step 4 (R4, Stump S3): Chronological Cross-Zone Aggregate Treaty Exhaustion Replay (C3)

Historical 2019-2026 treaty bordereaux (`D2`) confirm that Vestland Kystgjensidig's shared regional annual aggregate catastrophe treaty (`85.0 NOK M` deductible, `185.0 NOK M` limit, zero reinstatements) attaches strictly in chronological occurrence order across all seven zones. Sorting all 21 statutory 2027 regional storm events in `D5` by `scenario_date` and replaying cumulative regional gross losses event by event exhausts the entire 185.0 NOK M regional cap on mid-winter storms before late-winter `HARD-FJORD` cyclones arrive. Effective treaty recoveries are **22.00 NOK M** for `SOGN-YTRE` and **0.00 NOK M** for `HARD-FJORD`, giving the critical spread **22.00 NOK M**. Pro-rata annual cap allocation (`reflex`) flips the spread to -2.33 NOK M (lifting `HARD-FJORD` to 27.65 NOK M, wrong Watchlist tier), while enforcing the cap ordered by storm severity instead of chronologically (`ofs_s3`) yields -6.00 NOK M and still misclassifies `HARD-FJORD`.

### Step 5 (R5): Native-Unit 2019-2026 Renewal, Cluster, and Treaty Falsification (F1-F3)

Three independent out-of-target diagnostics verify every actuarial mechanism without observing 2027 net capital margins: (F1) predicting 2026 regional broker-placed renewal uplifts in `D3b` yields RMSE **0.15 NOK M** for Golden vs 11.68 NOK M for flat averages, 9.61 NOK M for CPI-only indexation, and 19.43 NOK M for zero uplift; (F2) out-of-sample 2024-2026 storm-level indemnity prediction (trained on 2019-2023 storms in `D1`+`D4`) yields RMSE **0.91 NOK M** for Golden vs 2.75 NOK M for linear surge regression, 2.36 NOK M for unclustered power-law severity, and 6.73 NOK M for historical average severity; (F3) replaying 2019-2026 historical winter seasons in `D2` yields seasonal zone treaty recovery RMSE **0.14 NOK M** for Golden vs 16.26 NOK M for pro-rata allocation, 22.38 NOK M for severity-ordered replay, and 21.90 NOK M for standalone unexhausted quotes. Normalized composite error is **1.00 times** for Golden versus **32.05 times** (reflex), **36.41 times** (one-fact shortcuts), **48.37 times** (direct), and **60.91 times** (over-correction).

### Step 6 (R6-R8): Synthesis, Cross-Specification Robustness, and Why No Rival Schedule Survives

Evaluating `Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z` across all seven active zones establishes the exact 2027 Solvency-II adequacy schedule (`SOGN-YTRE` -27.49 NOK M, `BERGEN-S` -12.44 NOK M, `HARD-FJORD` -5.78 NOK M in Capital Injection; `SUNN-KYST` 12.40 NOK M, `NORD-FJORD` 25.79 NOK M in Watchlist; `HAUG-NES` 55.69 NOK M, `ROMS-BUKT` 89.54 NOK M in Adequate), Capital Injection mean **-15.24 NOK M**, Adequate mean **72.62 NOK M**, full-portfolio mean **19.67 NOK M**, and total capital shortfall **45.71 NOK M**. Across all 20 one-at-a-time variants and all 294 Cartesian combinations (`7 S1 x 7 S2 x 6 S3`) plus all 6 independent stream perturbations, exactly 0 tier flips, 0 rank swaps, and 0 perturbation flips occur. Every rival adequacy schedule fails native-unit 2019-2026 falsification F1-F3 by 32.05 times to 60.91 times.
