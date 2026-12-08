# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation

## Final Recommendation

Under Vestland Kystgjensidig Forsikring Actuarial Standard VKF-2027-02 (active 2027 zones, active 2026-10-31 policies, active multi-peril aggregate treaty VKF-AGG-2027, and 1-in-200 winter scenario), Vestland Kystgjensidig should mandate **61.66 NOK M** in pre-winter mutual solvency capital injections across **three Capital Injection zones** (below 0.0 NOK M), place **two zones on Watchlist** (0.0 to under 35.0 NOK M), and confirm **two zones as Adequate** (35.0 NOK M or higher). The unweighted full-portfolio mean net catastrophe capital margin across all seven zones is **20.50 NOK M** (216-variant range `19.29` to `21.74` NOK M), with total solvency capital shortfall `61.66 NOK M` (range `55.16` to `67.56` NOK M):

- **Adequate (>= 35.0 NOK M):** `ROMS-BUKT` (`108.31 NOK M`), `HAUG-NES` (`61.15 NOK M`).
- **Watchlist (0.0 to < 35.0 NOK M):** `NORD-FJORD` (`29.09 NOK M`), `SUNN-KYST` (`6.58 NOK M`).
- **Capital Injection (< 0.0 NOK M):** `HARD-FJORD` (`-10.19 NOK M`, shortfall `10.19 NOK M`), `BERGEN-S` (`-20.35 NOK M`, shortfall `20.35 NOK M`), `SOGN-YTRE` (`-31.12 NOK M`, shortfall `31.12 NOK M`).

We reject the municipal-cadastre / localized-cost / unconditional-inland reflex allocation (which places zero zones in Capital Injection and puts `SOGN-YTRE` at `67.27`, `BERGEN-S` at `44.47`, and `HARD-FJORD` at `57.45 NOK M`), and we reject the linear-surge / single-zone-cost / linear-NAO standard route (which still places zero zones in Capital Injection, with `SOGN-YTRE` at `17.30`, `BERGEN-S` at `28.70`, and `HARD-FJORD` at `31.96 NOK M`). All `216` cross-specification variants and all `6` parameter perturbations preserve the exact seven-zone ordering and adequacy slate (`0` tier flips, `0` rank swaps, `0` perturbation flips; nearest margin to a hurdle is `NORD-FJORD` at `5.91 NOK M`).

## How is each model stumped?

*Pending platform rollouts (to be populated by `/triage-runs` once the two platform responses are saved).*

## Supplementary Questions

### 1. Zone-by-Zone Projected 2027 1-in-200 Net Catastrophe Capital Margins, Inundated Floor Areas, Contractor Unit Costs, Treaty Recoveries, and Adequacy Tiers

| Rank | Zone Code | Underwriting Zone | Allocated Cap (NOK M) | Inundated Area (ksqm) | Unit Cost (NOK k/sqm) | Gross Loss (NOK M) | Treaty Recovery (NOK M) | Net Margin (NOK M) | 216-Combo Range (NOK M) | Adequacy Tier |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | `ROMS-BUKT` | Romsdalsfjord Bay | 146.00 | 5.83 | 7.20 | 41.96 | 4.27 | **108.31** | 107.62 to 109.00 | **Adequate** |
| 2 | `HAUG-NES` | Haugalandet Headland | 106.00 | 6.67 | 7.48 | 49.94 | 5.08 | **61.15** | 60.24 to 61.74 | **Adequate** |
| 3 | `NORD-FJORD` | Nordfjord Outer Basin | 81.00 | 8.00 | 7.23 | 57.79 | 5.88 | **29.09** | 28.32 to 30.07 | **Watchlist** |
| 4 | `SUNN-KYST` | Sunnhordland Archipelago | 81.50 | 10.99 | 7.59 | 83.41 | 8.49 | **6.58** | 5.14 to 7.97 | **Watchlist** |
| 5 | `HARD-FJORD` | Hardanger Inner Fjord | 122.00 | 18.47 | 7.97 | 147.17 | 14.98 | **-10.19** | -12.52 to -7.55 | **Capital Injection** |
| 6 | `BERGEN-S` | Bergen South & Sotra | 86.00 | 13.63 | 8.69 | 118.40 | 12.06 | **-20.35** | -21.87 to -17.72 | **Capital Injection** |
| 7 | `SOGN-YTRE` | Ytre Sogn Outer Coast | 99.00 | 18.56 | 7.81 | 144.87 | 14.75 | **-31.12** | -33.72 to -29.13 | **Capital Injection** |

### 2. Remaining 2027 Coastal-Surge Aggregate Treaty Pool, Portfolio Mean Margin, and Total Solvency Capital Shortfall

- **Remaining 2027 Coastal-Surge Aggregate Treaty Pool:** **`65.53 NOK M`** (216-combo range `59.91` to `72.65` NOK M), after `264.47 NOK M` of positive-NAO conditional autumn and early-winter inland peril losses erode `109.47 NOK M` of the active `VKF-AGG-2027` aggregate treaty layer ahead of `643.56 NOK M` in total seven-zone gross 1-in-200 coastal surge loss.
- **Full-Portfolio Unweighted Mean Net Capital Margin (7 Zones):** **`20.50 NOK M`** (216-combo range `19.29` to `21.74` NOK M).
- **Total Pre-Winter Solvency Capital Shortfall (`sum max(0, -Net Margin)`):** **`61.66 NOK M`** (216-combo range `55.16` to `67.56` NOK M), comprising `SOGN-YTRE` (`31.12`), `BERGEN-S` (`20.35`), and `HARD-FJORD` (`10.19 NOK M`).

## Critical Components

1. **Ytre Sogn Outer Coast (`SOGN-YTRE`) Projected 1-in-200 Inundated Floor Area:** **`18.56 ksqm`** (216-combo band `18.53` to `18.67` ksqm; reported in `vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`).
2. **Bergen South & Sotra (`BERGEN-S`) Projected 1-in-200 Contractor Unit Repair Cost:** **`8.69 NOK k/sqm`** (216-combo band `8.67` to `8.72` NOK k/sqm; reported in `vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`).
3. **Remaining 2027 Coastal-Surge Aggregate Catastrophe Treaty Pool:** **`65.53 NOK M`** (216-combo band `59.91` to `72.65` NOK M; reported in `vestland_cat_capital_2027.xlsx` and `vestland_cat_capital_2027.pptx`).

## Step-by-Step Solution

### Step 1: Six-Table Archive Conformation and Legacy Identifier Normalization (R1)

Conform all operational extracts as of 2026-10-31 while excluding the three non-underwriting corporate administration files (`branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, and `bergen_hq_fleet_mileage_2026.json`). Filter `zone_underwriting_register.xlsx` (`Zone_Capital_Register` and `Treaty_Layer_Terms`) to the `7` active 2027 zones and active `VKF-AGG-2027` treaty, dropping `4` superseded `DRAFT_2026` rows and `1` expired 2026 treaty row. Map pre-2024 legacy zone codes (`VK-Z1` through `VK-Z7`) and European `DD-MM-YYYY` dates across `active_policy_register_2026.csv` (`23,240` total rows, `5,810` active 2026-10-31 policies, `5,810` legacy-coded rows), `historical_storm_claims_2014_2025.csv` (`40,252` closed claims across `64` winter storms, `32,948` legacy rows), `coastal_storm_surge_gauges_2014_2025.csv` (`448` storm-zone readings), `municipal_cadastre_elevation_2026.csv` (`84` municipality-band records), `north_atlantic_nao_monthly_2008_2026.tsv` (`216` monthly records across `18` underwriting years), and `inland_peril_claims_2008_2026.csv` (`5,022` settled autumn/early-winter claims).

### Step 2: Blind Per-Zone Elevation-Band Exposure Deconvolution (R2 / Component 1)

Because `active_policy_register_2026.csv` carries zero elevation field, weighting active insured floor area by the all-insurer `municipal_cadastre_elevation_2026.csv` footprint assumes Vestland's coastal mutual portfolio matches general municipal building stock. Aggregate `historical_storm_claims_2014_2025.csv` `repaired_sqm` by `(storm_id, zone_code)`, join `coastal_storm_surge_gauges_2014_2025.csv` peak surge `H`, and fit constrained simplex shares `w_z = (w_0, w_1, w_2)` (`w_b >= 0`, `sum w_b = 1`) against the Norsk Naturskadepool stage-damage matrix `D(H)` across all six robust/weighted/windowed specifications. In `SOGN-YTRE`, deconvolution recovers `52.1%` Band 0 (`0-1.5m`) and `41.6%` Band 1 (`1.5-3.0m`) versus municipal cadastre shares of `12.0%` and `22.0%`, projecting **`18.56 ksqm`** inundated floor area at `H_200 = 3.50 m` (band `18.53` to `18.67` ksqm). By contrast, municipal cadastre weighting (`9.17 ksqm`) and pooled all-zone deconvolution (`12.47 ksqm`) severely understate `SOGN-YTRE` and flip it above Capital Injection, while single-zone linear `H` OLS ignores the mandated stage-damage schedule, overstates `SOGN-YTRE` at `18.85 ksqm` (outside the `18.53` to `18.67` ksqm band), doubles high-surge F1 error (`2.64%` vs `1.32%`), and swaps the `BERGEN-S`/`HARD-FJORD` ranking. Summing across all seven zones gives total simultaneous 1-in-200 damaged area `R_200 = 82.15 ksqm`.

### Step 3: Simultaneous Cross-Zone Regional Contractor Demand-Surge Deconvolution (R3 / Component 2)

Compute realized storm-zone unit repair cost `sum(settled_claim_nok_k) / sum(repaired_sqm)` across all `64` closed historical storms and pair each storm-zone observation with simultaneous seven-zone regional damaged floor area `R_s = sum_j dmg_ksqm(s, j)`. Fitting the joint zone-baseline plus regional contractor capacity hinge `base_z * (1 + beta * max(0, R_s - K) / K)` across all six specifications recovers regional contractor capacity `K = 22.90 ksqm` and surge slope `beta = 0.2365`. At the simultaneous 1-in-200 regional load `R_200 = 82.15 ksqm`, the demand-surge multiplier reaches `1.6119x`, lifting `BERGEN-S` from its localized baseline `5.390` to **`8.69 NOK k/sqm`** (band `8.67` to `8.72` NOK k/sqm). Because historical `BERGEN-S` storms were largely localized, historical zone-mean unit cost (`5.97`) and non-negative-slope single-zone local-damage regression (`6.24` / one-fact `6.24 NOK k/sqm`) both miss the simultaneous seven-zone surge and misclassify `BERGEN-S` out of Capital Injection.

### Step 4: Positive-NAO Synoptic-Regime Pre-Winter Inland Treaty Erosion (R4 / Component 3)

Aggregate `north_atlantic_nao_monthly_2008_2026.tsv` `DJF_WINTER` indices and `inland_peril_claims_2008_2026.csv` settled autumn/early-winter payouts across all `18` underwriting years (`2008/09` through `2025/26`). While the unconditional 18-year mean autumn inland loss is `117.34 NOK M` (leaving the entire `175.00 NOK M` treaty limit intact), autumn landslide and windstorm losses accelerate sharply under strongly positive NAO winters. Fitting the central positive-NAO quadratic hinge specification (corroborated across all six nonlinear NAO specifications) projects `264.47 NOK M` of pre-winter inland peril losses at `NAO_200 = 2.40`, consuming `109.47 NOK M` above the `155.0 NOK M` attachment and leaving **`65.53 NOK M`** (band `59.91` to `72.65` NOK M) for coastal storm surge. Linear NAO OLS (`211.46 NOK M` inland -> `118.54 NOK M` remaining treaty) and unconditional averaging (`175.00 NOK M`) both overstate `HARD-FJORD`'s treaty recovery and misclassify `HARD-FJORD` above `0.0 NOK M`.

### Step 5: Indirect Stratified Falsification (R5)

With zero policy-level elevations, zero claim-level demand-surge tags, and zero pre-computed treaty tables, every rival model is decisively refuted on three held-out/extreme aggregate strata: **F1** (high-surge `H >= 2.30 m` `SOGN-YTRE` damaged-area error): golden `1.32%` vs `2.64%` (linear `H`), `38.99%` (pooled deconvolution), and `64.83%` (cadastre); **F2** (basin-wide `R_storm >= 55 ksqm` cyclone unit repair cost error): golden `1.64%` vs `12.76%` (local-damage regression) and `14.76%` (zone mean); **F3** (positive-NAO `>= 1.70` inland peril loss error): golden `1.13%` vs `13.22%` (linear NAO) and `46.50%` (unconditional mean). Composite falsification error is `4.09%` for the golden specification versus `28.62%` (linear), `64.97%` (one-fact shortcuts), `63.90%` (cutoff), `126.09%` (reflex), and `158.53%` (over-corrected).

### Step 6: Capital Margin Synthesis, Robustness, and Why No Other Conclusion Survives (R6-R8)

Evaluating `Net_Margin(z) = Allocated_Capital(z) - (Inundated_Area_ksqm(z) * Unit_Cost_k(z)) + Treaty_Recovery(z)` ranks all seven zones cleanly from `ROMS-BUKT` (`108.31 NOK M`) down to `SOGN-YTRE` (`-31.12 NOK M`), yielding unweighted portfolio mean `20.50 NOK M` and total capital shortfall `61.66 NOK M`. Every single zone clears its nearest hurdle by at least `5.91 NOK M` (`NORD-FJORD`), and all `216` Cartesian variants and all `6` parameter perturbations preserve the exact seven-zone adequacy slate (`0` flips, `0` swaps). No alternative tier assignment survives simultaneous empirical falsification across historical coastal surge heights, basin-wide contractor repair costs, and positive-NAO autumn inland losses.
