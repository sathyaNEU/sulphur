# ag_task11: Alpenmilch & Feinkost Genossenschaft 2027 National Dairy Trade-Promotion Rollout

## Final Recommendation

Do not authorize a blanket national shelf-tag rollout across all seven Austrian retail partner banners. Under Policy AFG-2027-01 (Authorize >= 120 EUR k, Conditional Pilot 0 to < 120 EUR k, Hold < 0 EUR k), **Authorize** full 12-week rollout for exactly two banners: **POLT-NIED** (St Polten Niederosterreich, **268.92 EUR k**, band 241.89 to 283.26 EUR k) and **KLAG-KAR** (Klagenfurt Karnten Depot, **210.80 EUR k**, band 183.68 to 218.53 EUR k). Restrict two banners to a **Conditional Pilot** pending fixed-fee renegotiation: **SALZ-ALP** (Salzburg Alpenhandel, **89.99 EUR k**, band 70.61 to 98.66 EUR k) and **LINZ-DON** (Linz Donau Genuss, **77.34 EUR k**, band 54.67 to 85.32 EUR k). Place three margin-negative banners on **Hold** (rejecting blanket rollout): **GRAZ-STEI** (Graz Steiermark Markt, **-43.54 EUR k**, band -72.45 to -30.72 EUR k), **WIEN-OST** (Wien Ost Lebensmittel, **-58.67 EUR k**, band -80.91 to -47.44 EUR k), and **INNS-TIR** (Innsbruck Tirol Frische, **-186.24 EUR k**, band -222.71 to -157.88 EUR k). Budget **647.05 EUR k** in total profit across the four positive-margin banners (band 554.10 to 676.22 EUR k), with a full-chain unweighted mean net margin of **51.23 EUR k** (band 26.46 to 59.76 EUR k), an Authorize group mean of **239.86 EUR k**, a Conditional Pilot group mean of **83.67 EUR k**, and a Hold group mean of **-96.15 EUR k**.

This selective rollout rejects both the unadjusted direct scanner route (which approves all seven banners at 233.71 to 561.05 EUR k) and the standard analytical route combining endogenous OLS demand elasticity, brand-app pilot dilution, and gross physical cold-store headroom (which also approves all seven banners at 186.40 to 488.86 EUR k). Across all 18 specification variants, all 216 Cartesian combinations (0/216 tier flips, 0/216 rank swaps), and all 6 stream perturbations (0/6 flips), every banner holds its exact authorization tier and descending margin rank.

## How is each model stumped?

(Pre-platform design expectation; to be updated from saved platform runs after `/triage-runs`.)

Three independent analytical judgments across six interlinked Austrian dairy datasets defeat both direct and standard pooled routes while remaining completely pinned by production data and empirical audits F1-F3:

1. **Endogenous promotional timing unwound via commodity cost shocks (S1, opens WIEN-OST):** Retail account managers systematically deepen off-invoice discounts during positive unobserved demand spikes, inflating OLS elasticity in WIEN-OST to 3.6373 (and seasonal-FE OLS to 3.5397) vs the true 2SLS causal elasticity of 1.9673 (first-stage F = 177.0) identified from exogenous Austrian farm-gate raw-milk spot prices and packaging resin indices. Dropping S1 alone moves WIEN-OST from -58.67 EUR k (Hold) to 96.81 EUR k (Conditional Pilot), misses C1 (183.15 EUR k), and degrades F1 exogenous pass-through RMSE from 0.058 to 0.308.

2. **Multi-channel shelf-tag margin dilution across loyalty and anonymous cash checkouts (S2, opens GRAZ-STEI):** Extrapolating the brand-app cashback pilot (18.3% inframarginal in GRAZ-STEI) across store-wide shelf tags misses far heavier baseline giveaway among retailer-loyalty (78.6%) and anonymous cash/card (91.4%) shoppers (88.0% of GRAZ-STEI volume). Dropping S2 alone moves GRAZ-STEI from -43.54 EUR k (Hold) to 95.24 EUR k (Conditional Pilot), misses C2 (181.58 EUR k), and degrades F2 control-store subsidy RMSE from 0.18 to 9.92 EUR per 100 cases.

3. **Weekly chilled cold-store staging replay net of ring-fenced seasonal export bays (S3, opens INNS-TIR):** Sizing campaign headroom from gross physical pallet capacity or deducting flat annual-average export holds misses peak-week seasonal export reservations (up to 166.7 pallets in CS-AT03) that leave 372.2 unfulfilled promotional pallets across 6 binding weeks. Dropping S3 alone moves INNS-TIR from -186.24 EUR k (Hold) to 92.91 EUR k (Conditional Pilot), misses C3 (279.15 EUR k), and degrades F3 historical weekly stockout RMSE from 0.37 to 16.21 pallets.

## Supplementary Questions

### 1. Projected 2027 Net Trade-Promotion Contribution Margin and Authorization Tier by Partner Banner

| Rank | Banner | Retail Partner Name | C1 Volume Margin (EUR k) | C2 Shelf-Tag Dilution (EUR k) | C3 Staging Shortfall (EUR k) | Fixed Fee (EUR k) | Net Margin (EUR k) | Cross-Spec Band (EUR k) | Authorization Tier |
|---:|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | POLT-NIED | St Polten Niederosterreich | 417.81 | 69.49 | 29.40 | 50.00 | **268.92** | 241.89 to 283.26 | **Authorize** |
| 2 | KLAG-KAR | Klagenfurt Karnten Depot | 383.72 | 69.42 | 49.50 | 54.00 | **210.80** | 183.68 to 218.53 | **Authorize** |
| 3 | SALZ-ALP | Salzburg Alpenhandel | 282.94 | 104.52 | 52.43 | 36.00 | **89.99** | 70.61 to 98.66 | **Conditional Pilot** |
| 4 | LINZ-DON | Linz Donau Genuss | 301.37 | 113.92 | 66.11 | 44.00 | **77.34** | 54.67 to 85.32 | **Conditional Pilot** |
| 5 | GRAZ-STEI | Graz Steiermark Markt | 318.33 | 181.58 | 35.29 | 145.00 | **-43.54** | -72.45 to -30.72 | **Hold** |
| 6 | WIEN-OST | Wien Ost Lebensmittel | 183.15 | 98.67 | 25.16 | 118.00 | **-58.67** | -80.91 to -47.44 | **Hold** |
| 7 | INNS-TIR | Innsbruck Tirol Frische | 272.60 | 95.69 | 279.15 | 84.00 | **-186.24** | -222.71 to -157.88 | **Hold** |

### 2. Cohort Averages, Full-Chain Mean Margin, and Positive-Banner Total Profit

| Summary Metric | Golden Value (EUR k) | 216-Combo Cross-Spec Band (EUR k) | Definition / Scope |
|---|---:|---|---|
| Hold Group Mean Margin | **-96.15** | -123.11 to -84.32 | Unweighted mean of GRAZ-STEI, WIEN-OST, INNS-TIR |
| Conditional Pilot Group Mean Margin | **83.67** | 63.57 to 91.99 | Unweighted mean of SALZ-ALP, LINZ-DON |
| Authorize Group Mean Margin | **239.86** | 213.21 to 249.02 | Unweighted mean of POLT-NIED, KLAG-KAR |
| Full-Chain Mean Net Margin | **51.23** | 26.46 to 59.76 | Unweighted mean across all 7 active partner banners |
| Total Profit Across Positive-Margin Banners | **647.05** | 554.10 to 676.22 | Sum of max(0, Net Margin) across POLT-NIED, KLAG-KAR, SALZ-ALP, LINZ-DON |

## Critical Components

1. **Wien Ost 2027 Incremental Promotional Volume Margin (`WIEN-OST`, C1):** **183.15 EUR k** (216-combo band 166.91 to 188.28 EUR k), reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `IV_Elasticity_Audit`).
2. **Graz Steiermark 2027 Shelf-Tag Margin Dilution (`GRAZ-STEI`, C2):** **181.58 EUR k** (216-combo band 181.51 to 181.88 EUR k), reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `MultiChannel_Dilution`).
3. **Innsbruck Tirol 2027 Chilled Cold-Store Staging Shortfall Cost (`INNS-TIR`, C3):** **279.15 EUR k** (216-combo band 255.07 to 292.65 EUR k), reported in `alpenmilch_promo_rollout_2027.xlsx` (`Executive_Summary`, `Banner_Contribution_Model`, `ColdStore_Staging_Replay`).

## Step-by-Step Solution

### Step 1: Six-Table Conformance, Legacy Identifier Crosswalk, and Version Hygiene (R1)

Parse all ten operational and governance files as of 2026-10-31 while excluding the three non-commercial cooperative distractors (`milk_tanker_maintenance_2026.csv`, `alpine_trade_fair_expenses_2026.csv`, and `canteen_catering_invoices_2026.json`). Filter `retail_partner_banner_master.xlsx` (`Banner_Commercial_Register`) to `register_status = ACTIVE`, retaining 7 active 2027 banners and excluding 4 superseded `DRAFT_2026` rows. Resolve legacy pre-2025 partner banner codes (`AF-B1` to `AF-B7`) and legacy depot codes (`AT-W1` to `AT-W7`) via `Banner_Depot_Crosswalk`, and normalize mixed European `DD-MM-YYYY` and ISO `YYYY-MM-DD` date strings across all operational logs. This yields 25,712 conformed SKU-store-week POS scan rows (9,556 legacy-coded) across 63 panel stores aligned 1-to-1 to 6,428 weekly landed wholesale dairy procurement cost rows, 28 SKU pricing catalog entries, 23,365 multi-channel checkout panel batch records (2,067 legacy-coded), 364 historical 2025-2026 weekly cold-store stockout rows (70 legacy-coded), and 84 active 2027 campaign staging weeks (excluding 28 `CANCELLED` draft rows).

### Step 2: 2SLS Wholesale-Procurement-Instrumented Promotional Volume Margin (R2, S1 -> C1)

Aggregate `retail_pos_weekly_scans_2024_2026.csv` across the four branded dairy SKUs to store-week volume-weighted lift `(sum(scanned_cases) / sum(baseline_cases) - 1)` and join on `(banner_code, store_id, week_start_date)` to `wholesale_dairy_procurement_costs_2024_2026.csv` (`landed_milk_cost_eur_100kg` and `packaging_freight_index`). Because account managers deepen discounts during positive demand spikes, direct OLS and seasonal-FE OLS severely overstate causal elasticity across every banner, most sharply in `WIEN-OST` (OLS `3.6373` and seasonal-FE OLS `3.5397` vs 2SLS causal elasticity `1.9673`, first-stage joint F = `177.0`). Applying Policy AFG-2027-01 Section 1.2(a) `C1_b = promo_weeks * base_wk_cases * (beta_iv * planned_disc) * unit_margin * (1 - planned_disc) * 0.25` produces `WIEN-OST` C1 = **183.15 EUR k** (216-combo band 166.91 to 188.28 EUR k), versus `338.63 EUR k` under endogenous OLS (an upward bias of `+155.48 EUR k` that alone flips `WIEN-OST` out of Hold). All six blind IV and control-function estimators (2SLS 2-IV, single milk-cost IV, 2SLS without seasonality, split-sample LIML, reduced-form Wald ratio, and control-function Huber) converge tightly inside the C1 band.

### Step 3: Three-Channel Shelf-Tag Inframarginal Margin Dilution (R3, S2 -> C2)

Aggregate `multichannel_shelftag_baskets_2025_2026.csv` to event-by-channel inframarginal subsidy rates `sum(matched_baseline_units) / sum(promo_units_sold)` separately for `BRAND_APP`, `RETAILER_LOYALTY`, and `ANONYMOUS_CASH`. Across all seven banners, brand-app cashback baskets exhibit low baseline giveaway, whereas shelf-tag redemption among loyalty and anonymous cash shoppers is dramatically higher. In `GRAZ-STEI`, brand-app shoppers represent only 12.0% of checkout volume (inframarginal rate 18.26%), while loyalty (40.0% share, 78.56% inframarginal) and anonymous cash (48.0% share, 91.38% inframarginal) drive a blended banner-wide subsidy rate of `0.7748`. Under Policy AFG-2027-01 Section 1.2(b) `C2_b = promo_weeks * base_wk_cases * planned_disc * unit_margin * blend_rate * 0.42`, `GRAZ-STEI` C2 equals **181.58 EUR k** (216-combo band 181.51 to 181.88 EUR k), compared with `42.80 EUR k` under the brand-app pilot projection (an understatement of `138.78 EUR k` that alone flips `GRAZ-STEI` out of Hold).

### Step 4: Weekly Chilled Cold-Store Staging Replay Net of Export Bays (R4, S3 -> C3)

Join active 2027 weekly rows in `coldstore_campaign_schedule_2027.csv` to `Coldstore_Depot_Master` in `retail_partner_banner_master.xlsx`. Empirical 2025-2026 weekly stockout logs in `coldstore_historical_stockouts_2025_2026.csv` prove that net chilled staging headroom deducts both baseline chilled occupancy and ring-fenced seasonal export bay holds from gross physical capacity: `net_headroom_t = max(0, phys_cap - baseline_occ_t - ringfenced_export_t)` and `shortfall_t = max(0, planned_promo_t - net_headroom_t)`. In `INNS-TIR` (depot `CS-AT02`, physical capacity 340.0 pallets, penalty 0.75 EUR k/pallet), peak seasonal export holds reach 166.7 pallets during campaign weeks 4-9, causing 372.2 total unfulfilled promotional pallets across 6 binding weeks and C3 = **279.15 EUR k** (216-combo band 255.07 to 292.65 EUR k). Ignoring ring-fenced export bays projects `0.00 EUR k` shortfall (missing `279.15 EUR k` and flipping `INNS-TIR` from Hold to Conditional Pilot).

### Step 5: Out-of-Sample Empirical Falsification Diagnostics (R5: F1, F2, F3)

All three blind models are validated out-of-sample on native-unit operational holdouts with zero target leakage: **F1** (2024-2025 estimators evaluated against 2026 held-out procurement-cost IV lift response across all 7 banners) yields lift RMSE **0.058** vs `0.308` (endogenous OLS) and `0.286` (seasonal-FE OLS); **F2** (2025 panel models evaluated against held-out 2026 multi-channel basket subsidy rates) yields RMSE **0.18 EUR/100 cases** vs `9.92` (app-only pilot) and `5.20` (omitting anonymous cash); **F3** (`coldstore_historical_stockouts_2025_2026.csv`, 364 depot-weeks) yields stockout RMSE **0.37 pallets** vs `16.21` (gross physical headroom) and `16.21` (flat annual-average exports). Composite out-of-sample error is **1.00 times** for the golden specification versus **23.80 times** (one-fact shortcuts), **31.79 times** (reflex standard), **39.65 times** (direct raw), and **70.92 times** (over-correction).

### Step 6: Net Margin Assembly, Robustness Verification, and Exclusion of Rival Conclusions (R6-R8)

Combining `Net_Margin_b = C1_b - C2_b - C3_b - Fixed_Fee_b` ranks the seven Austrian partner banners strictly from **POLT-NIED (268.92 EUR k)** and **KLAG-KAR (210.80 EUR k)** [Authorize], through **SALZ-ALP (89.99 EUR k)** and **LINZ-DON (77.34 EUR k)** [Conditional Pilot], down to **GRAZ-STEI (-43.54 EUR k)**, **WIEN-OST (-58.67 EUR k)**, and **INNS-TIR (-186.24 EUR k)** [Hold]. The tightest margin to any governance hurdle is `30.01 EUR k` (`SALZ-ALP`). Across all 18 one-at-a-time estimators, all 216 Cartesian combinations (`0/216` tier flips, `0/216` rank swaps), and all 6 stream perturbations (`0/6` flips), no alternative tier assignment or ranking survives both the commercial accounting definitions and the empirical F1-F3 audit evidence.
