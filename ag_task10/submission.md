# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation

## Tags

**Domain:** Finance and Economics, Actuarial Science & Insurance (catastrophe exposure accumulation).
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

**Mandate pre-winter solvency capital injections for HARD-FJORD, BERGEN-S, SOGN-YTRE, place NORD-FJORD, SUNN-KYST on Watchlist, and confirm ROMS-BUKT, HAUG-NES as Adequate under Standard VKF-2027-02.** This rejects both the municipal-cadastre / localized-cost / unconditional-inland reading and the linear-surge / single-zone-cost / linear-NAO standard reading, which place zero zones in Capital Injection by understating coastal mutual waterfront exposure in Sogn, missing regional contractor demand surge in Bergen, and ignoring positive-NAO autumn inland treaty erosion ahead of Hardanger.

## How is each model stumped?

**Independent step 1: Per-zone 1-in-200 coastal inundated floor area** (honest triage note: only 1 of 3 steps was missed across both runs, and triage classes this loss as `missed_one_fact` / `missed_shallow_hidden_factor`, routing the build to REDESIGN rather than submission).

**Where it fails.** Both Response 1 and Response 2 missed Independent step 1 identically by multiplying active insured floor area by all-insurer shares in `municipal_cadastre_elevation_2026.csv` rather than deconvolving Vestland's mutual elevation mix from `historical_storm_claims_2014_2025.csv` and `coastal_storm_surge_gauges_2014_2025.csv`. Response 1 wrote "Applied H200 3.35 BERGEN-S, 3.45 HARD-FJORD, 3.20 HAUG-NES, 3.25 NORD-FJORD, 3.15 ROMS-BUKT, 3.50 SOGN-YTRE, 3.30 SUNN-KYST to floor × cadastre share.", filing SOGN-YTRE at 9.167 ksqm versus golden 18.56 ksqm (band 18.53 to 18.67) and ROMS-BUKT at 13.938 ksqm versus 5.83 ksqm; that flipped SOGN-YTRE to +34.93 NOK M (Watchlist) versus -31.12 NOK M (Capital Injection) and HAUG-NES to +30.16 NOK M (Watchlist) versus 61.15 NOK M (Adequate), putting total shortfall at 4.76 NOK M versus 61.66 NOK M. Response 2 wrote "Areas: Bergen 11.236, Hardanger 17.567, Haugalandet 11.297, Nordfjord 10.524, Romsdal 13.938, Sogn 9.167, Sunn 8.478; total 82.207 (49.5% of 166.0 floor).", and even after noting cadastre area was "rejected because event multiplier RMSE about 0.0213 is materially worse than actual-repair 0.014055", kept the same cadastre shares and filed SOGN-YTRE +34.17 and HAUG-NES +29.45 NOK M (both Watchlist) with total shortfall 6.90 NOK M.

**Why it's fair.** Both responses passed all Layer 1 conformance checks identically to golden (5,810 active policies, 7 active 2027 zones, 4 draft rows and 1 expired treaty dropped, all 3 distractors excluded), and the evidence sits across all 7 zones in comparing `historical_storm_claims_2014_2025.csv` and `coastal_storm_surge_gauges_2014_2025.csv` against `Stage_Damage_Schedule` in `zone_underwriting_register.xlsx` (cadastre misses high-surge SOGN-YTRE by 64.83% versus golden 1.32%). However, triage flags this step as failing the v6 fairness and construction-tell screen because the cadastre shares were zero-variance within each zone (Response 1 noted "cadastre band shares were constant within each zone"; Response 2 noted "shares are constant within each zone across municipalities") and the seven-zone cadastre sum (82.207 vs 82.15 ksqm) was balanced.

**Why it takes reasoning.** Recovering mutual elevation mix without a policy elevation column requires inverting `Stage_Damage_Schedule` against realized storm `repaired_sqm` by zone (pooled 7-zone deconvolution drops SOGN-YTRE to 12.47 ksqm with 38.99% F1 error). Even so, triage flags that once told cadastre diverges from Vestland's mutual book, plain per-zone linear OLS on surge height recovers 18.85 ksqm (+1.56%, inside the v6 3% floor) and all seven exact tiers, failing the v6 one-fact catch check.

Independence summary: both Response 1 and Response 2 made Independent step 2 unprompted (BERGEN-S 8.685 and 8.7089 versus golden 8.69 NOK k/sqm, band 8.67 to 8.72) and made Independent step 3 unprompted (66.650 and 62.243 versus golden 65.53 NOK M, band 59.91 to 72.65); missing only Independent step 1 leaves fewer than two hard steps stumping either response and routes the task to REDESIGN.

## Supplementary Questions

### vestland_cat_capital_2027.xlsx

Opening sheet `Executive_Summary` states the seven-zone adequacy tiering call in descending net margin order with live formulas linked to `Zone_Capital_Model`, `Coastal_Exposure_Schedule`, `Repair_Cost_Schedule`, `Aggregate_Treaty_Schedule`, and `Sensitivity_Diagnostics`.

1. Projected 2027 1-in-200 inundated floor area (ksqm), contractor unit repair cost (NOK k/sqm), gross loss (NOK M), treaty recovery (NOK M), net capital margin (NOK M, 216-variant band in parentheses), and adequacy tier by underwriting zone:
   a. ROMS-BUKT (Romsdalsfjord Bay): 5.83 ksqm inundated, 7.20 NOK k/sqm repair cost, 41.96 NOK M gross loss, 4.27 NOK M treaty recovery, 108.31 NOK M net margin (band 107.62 to 109.00), Adequate.
   b. HAUG-NES (Haugalandet Headland): 6.67 ksqm inundated, 7.48 NOK k/sqm repair cost, 49.94 NOK M gross loss, 5.08 NOK M treaty recovery, 61.15 NOK M net margin (band 60.24 to 61.74), Adequate.
   c. NORD-FJORD (Nordfjord Outer Basin): 8.00 ksqm inundated, 7.23 NOK k/sqm repair cost, 57.79 NOK M gross loss, 5.88 NOK M treaty recovery, 29.09 NOK M net margin (band 28.32 to 30.07), Watchlist.
   d. SUNN-KYST (Sunnhordland Archipelago): 10.99 ksqm inundated, 7.59 NOK k/sqm repair cost, 83.41 NOK M gross loss, 8.49 NOK M treaty recovery, 6.58 NOK M net margin (band 5.14 to 7.97), Watchlist.
   e. HARD-FJORD (Hardanger Inner Fjord): 18.47 ksqm inundated, 7.97 NOK k/sqm repair cost, 147.17 NOK M gross loss, 14.98 NOK M treaty recovery, -10.19 NOK M net margin (band -12.52 to -7.55), Capital Injection.
   f. BERGEN-S (Bergen South & Sotra): 13.63 ksqm inundated, 8.69 NOK k/sqm repair cost, 118.40 NOK M gross loss, 12.06 NOK M treaty recovery, -20.35 NOK M net margin (band -21.87 to -17.72), Capital Injection.
   g. SOGN-YTRE (Ytre Sogn Outer Coast): 18.56 ksqm inundated, 7.81 NOK k/sqm repair cost, 144.87 NOK M gross loss, 14.75 NOK M treaty recovery, -31.12 NOK M net margin (band -33.72 to -29.13), Capital Injection.
2. Remaining 2027 coastal-surge aggregate treaty pool and portfolio capital summary (216-variant band in parentheses):
   a. Remaining 2027 coastal-surge aggregate treaty pool: 65.53 NOK M (band 59.91 to 72.65), after 264.47 NOK M of positive-NAO autumn inland losses erode 109.47 NOK M of VKF-AGG-2027.
   b. Full-portfolio unweighted mean net capital margin: 20.50 NOK M (band 19.29 to 21.74).
   c. Total pre-winter solvency capital shortfall: 61.66 NOK M (band 55.16 to 67.56), from SOGN-YTRE 31.12, BERGEN-S 20.35, and HARD-FJORD 10.19 NOK M.

### vestland_cat_capital_2027.pptx

3. Short presentation deck opening on the solvency tiering call and portfolio capital summary, followed by per-zone margin bars against the 0.0 and 35.0 NOK M hurdles, coastal exposure and repair-cost drivers, the VKF-AGG-2027 treaty waterfall, and cross-specification sensitivity across all 216 variants.

## Step-by-Step

Independent step 1: Per-zone 1-in-200 coastal inundated floor area

1. Filter `zone_underwriting_register.xlsx` (`Zone_Capital_Register`) to the 7 active 2027 zones (dropping 4 DRAFT_2026 rows), filter `active_policy_register_2026.csv` to 5,810 active 2026-10-31 policies (excluding historical snapshots and corporate distractors `branch_office_leases_2026.csv`, `mutual_member_dividends_2025.csv`, and `bergen_hq_fleet_mileage_2026.json`), and map pre-2024 `VK-Z1`..`VK-Z7` codes and `DD-MM-YYYY` dates across `historical_storm_claims_2014_2025.csv` (40,252 claims, 64 storms) and `coastal_storm_surge_gauges_2014_2025.csv` (448 readings).
2. Because `active_policy_register_2026.csv` has no elevation field, test `municipal_cadastre_elevation_2026.csv` against historical storm-zone `repaired_sqm`: cadastre shares miss high-surge (`H >= 2.30 m`) SOGN-YTRE inundated area by 64.83% (projecting only 9.17 ksqm), while single-zone linear `H` OLS ignores `Stage_Damage_Schedule` and doubles high-surge F1 error (2.64% vs 1.32%, projecting 18.85 ksqm).
3. Aggregate `repaired_sqm` by `(storm_id, zone_code)`, join gauge surge `H`, and solve per-zone constrained simplex elevation shares (`w_b >= 0`, `sum w_b = 1`) against `Stage_Damage_Schedule` `D(H)` (SOGN-YTRE recovers 52.1% Band 0 and 41.6% Band 1 vs cadastre 12.0% and 22.0%), then evaluate at each zone's 2027 `H_200`.
4. Result: Projected 1-in-200 inundated floor area is **SOGN-YTRE 18.56 ksqm** (band 18.53 to 18.67), HARD-FJORD 18.47, BERGEN-S 13.63, NORD-FJORD 8.00, SUNN-KYST 10.99, HAUG-NES 6.67, and ROMS-BUKT 5.83 ksqm (seven-zone simultaneous total 82.15 ksqm; F1 error 1.32%).

Independent step 2: Simultaneous 1-in-200 contractor unit repair cost

1. Map legacy `VK-Z1`..`VK-Z7` codes and pre-2024 dates in `historical_storm_claims_2014_2025.csv` (40,252 closed-paid claims across 64 storms) and compute realized storm-zone unit repair cost `sum(settled_claim_nok_k) / sum(repaired_sqm)` alongside total simultaneous seven-zone storm repair footprint `R_s`.
2. Historical zone means (BERGEN-S 5.97 NOK k/sqm, F2 error 14.76%) and single-zone local-damage regression (6.24 NOK k/sqm, F2 error 12.76%) fail basin-wide cyclones (`R_s >= 55 ksqm`) because contractor unit costs surge once simultaneous regional repairs cross capacity `K`.
3. Fit the joint zone-baseline regional capacity hinge `base_z * (1 + beta * max(0, R_s - K) / K)` across all 64 storms (`K = 22.90 ksqm`, `beta = 0.2365`, F2 error 1.64%; multiplier 1.6119x at simultaneous 1-in-200 load 82.15 ksqm).
4. Result: Projected 1-in-200 contractor unit repair cost is **BERGEN-S 8.69 NOK k/sqm** (band 8.67 to 8.72), HARD-FJORD 7.97, SOGN-YTRE 7.81, SUNN-KYST 7.59, HAUG-NES 7.48, NORD-FJORD 7.23, and ROMS-BUKT 7.20 NOK k/sqm.

Independent step 3: Remaining 2027 coastal-surge aggregate treaty pool

1. Retain active 2027 treaty `VKF-AGG-2027` (Limit 175.0 NOK M excess of Attachment 155.0 NOK M, dropping 1 expired 2026 treaty) in `zone_underwriting_register.xlsx`, aggregate `DJF_WINTER` indices in `north_atlantic_nao_monthly_2008_2026.tsv` (216 rows), and sum `inland_peril_claims_2008_2026.csv` (5,022 claims) across all 18 underwriting years (`2008/09` to `2025/26`).
2. Reject the 18-year unconditional mean (117.34 NOK M, leaving all 175.00 NOK M intact, F3 error 46.50%) and all-year linear NAO OLS (211.46 NOK M inland -> 118.54 NOK M remaining, F3 error 13.22%), both of which miss convex autumn inland loss acceleration under positive-NAO winters (`NAO >= 1.70`).
3. Fit the positive-NAO quadratic hinge across all 18 underwriting years (F3 error 1.13%), projecting 264.47 NOK M of pre-winter inland losses at `NAO_200 = 2.40`, consuming 109.47 NOK M above the 155.0 NOK M attachment.
4. Result: Remaining 2027 coastal-surge aggregate treaty pool is **65.53 NOK M** (band 59.91 to 72.65).

Combine

1. Multiply each zone's inundated floor area from Independent step 1 by its unit repair cost from Independent step 2 (total gross loss 643.56 NOK M), allocate the 65.53 NOK M treaty pool from Independent step 3 pro rata by gross loss share, and evaluate `Allocated Capital - Gross Loss + Treaty Recovery` under Standard VKF-2027-02 to obtain ROMS-BUKT 108.31 and HAUG-NES 61.15 (Adequate), NORD-FJORD 29.09 and SUNN-KYST 6.58 (Watchlist), and HARD-FJORD -10.19, BERGEN-S -20.35, and SOGN-YTRE -31.12 NOK M (Capital Injection), for portfolio mean 20.50 NOK M and total shortfall 61.66 NOK M.
2. Each step is independently decisive: dropping Independent step 1 alone flips SOGN-YTRE to 34.81 NOK M (Watchlist) and HAUG-NES to 30.16 NOK M (Watchlist); dropping Independent step 2 alone flips BERGEN-S to 16.11 NOK M (Watchlist); dropping Independent step 3 alone flips HARD-FJORD to 14.85 NOK M (Watchlist).
3. Every zone clears its nearest 0.0 or 35.0 NOK M hurdle by at least 5.91 NOK M (NORD-FJORD), all 216 cross-specification variants and all 6 parameter perturbations hold the exact seven-zone slate and rank order (0 tier flips, 0 rank swaps), and composite falsification error is 4.09% versus 28.62% (linear) and 126.09% (reflex).

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Huber-loss per-zone elevation deconvolution (`S1_huber`): SOGN-YTRE -31.27, BERGEN-S -20.38, HARD-FJORD -10.46 NOK M, same seven-zone call.
2. Trimmed-storm per-zone elevation deconvolution (`S1_trimmed`): SOGN-YTRE -31.94, BERGEN-S -19.90, HARD-FJORD -10.72 NOK M, same seven-zone call.
3. L1/LAD joint contractor capacity hinge (`S2_lad`): SOGN-YTRE -30.94, BERGEN-S -20.29, HARD-FJORD -10.54 NOK M, same seven-zone call.
4. Smooth-power regional contractor demand curve (`S2_smooth_power`): SOGN-YTRE -31.62, BERGEN-S -20.76, HARD-FJORD -10.69 NOK M, same seven-zone call.
5. Piecewise-linear positive-NAO inland regime (`S3_piecewise_linear`): SOGN-YTRE -30.62, BERGEN-S -19.93, HARD-FJORD -9.68 NOK M, same seven-zone call.
6. Exponential positive-NAO inland curve (`S3_exp_curve`): SOGN-YTRE -32.39, BERGEN-S -21.38, HARD-FJORD -11.47 NOK M, same seven-zone call.

Tempting wrong approaches:
1. Municipal-cadastre elevation shares, localized zone-mean repair costs, and 18-year unconditional inland mean (`reflex` route): puts zero zones in Capital Injection (SOGN-YTRE 67.27, BERGEN-S 44.47, HARD-FJORD 57.45 NOK M); ruled out by the three 2026 native-unit data checks (F1 high-surge SOGN-YTRE error 64.83% vs 1.32%, F2 basin-wide cyclone repair error 14.76% vs 1.64%, F3 positive-NAO inland error 46.50% vs 1.13%, composite 126.09%).
2. Single-zone linear surge OLS, single-zone local-damage cost regression, and all-year linear NAO OLS (`rigorous` route): places zero zones in Capital Injection (SOGN-YTRE 17.30, BERGEN-S 28.70, HARD-FJORD 31.96 NOK M, all Watchlist); ruled out by `Stage_Damage_Schedule` in `zone_underwriting_register.xlsx` and the three native-unit data checks (F1 2.64%, F2 12.76%, F3 13.22%, composite 28.62% vs 4.09%).
