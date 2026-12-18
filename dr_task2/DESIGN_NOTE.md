# dr_task2: Ise-Mikawa Bay FY2027 Sulfur-Equivalent Exceedance Root-Cause Bridge and Statutory Action Designation (Architecture 7)

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| brine_recovery | 45/125/195 | 94.63 | 3.29 | 231.3 | 152.4 | 231.3 | S3 |
| port_aux | 45/125/195 | 163.8 | 6.71 | 53.8 | 68.65 | 53.8 | S2 |
| stack_plumes | 45/125/195 | 61.33 | 1.12 | 185.8 | 185.8 | 144.1 | S1 |

| Run route | Call | brine_recovery | port_aux | stack_plumes |
|---|---|---|---|---|
| cutoff | wrong | 255.4 | 57.38 | 187.2 |
| generous | wrong | 41.76 | 449.9 | 20.8 |
| hedge | wrong | 255.4 | 119.1 | 131.9 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| D_stack_YM-STK-01 | Step1 | 24.64 | 23.85 to 25.43 | moves | - | - | lost |
| D_stack_YM-STK-02 | Step1 | 19.67 | 19.04 to 20.3 | moves | - | - | lost |
| D_stack_YM-STK-03 | Step1 | 17.02 | 16.48 to 17.56 | moves | - | - | lost |
| D_port_YM-PRT-01 | Step2 | 66.34 | 64.22 to 70.03 | - | moves | - | lost |
| D_port_YM-PRT-02 | Step2 | 49.98 | 48.38 to 53.21 | - | moves | - | lost |
| D_port_YM-PRT-03 | Step2 | 47.47 | 45.95 to 50.32 | - | moves | - | lost |
| D_brine_YM-BRN-01 | Step3 | 35.27 | 34.14 to 36.52 | - | - | moves | lost |
| D_brine_YM-BRN-02 | Step3 | 31.46 | 30.45 to 32.55 | - | - | moves | lost |
| D_brine_YM-BRN-03 | Step3 | 27.9 | 27.01 to 28.84 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  dr_task2 (5/5 cross-seed invariance PASS; 0/5,184 extended 3-step Cartesian flips across 3 seeds x 12 x 12 x 12 variants).

Unobserved part: The 2026 basin sulfur-equivalent exceedance burden attributable to each of three regulated coastal industrial sectors (Thermal Smelter and Refinery Stack Plumes, Maritime Port Auxiliary Operations, and Off-Site Brine Recovery Network), where no archive directly records counterfactual stack plume excess net of unmeasured coastal thermal-inversion stagnation, causal marginal port boiler intensity net of unobserved vessel-fleet tidal-flushing confounding, or molecule-level sector origins through recirculated commercial secondary-reagent loops.
Instruments: (1) Hourly stack CEMS, furnace throughput, wind vectors, corridor ambient telemetry, and weekly feedstock sulfur-grade XML assays see the closed-duct pathway A -> M -> Y plus off-plume zero-plume hours and shutdown periods, while direct Y ~ A + A/u + X reads 185.8 t S-eq/yr (+203% overstated). (2) 2021-2026 commercial port vessel call logs and the Jan 2023 progressive shore-power rebate bulletin see smooth berth-thermal-index forcing V across v0 = 80.0 with pre-2023 zero-kink baseline and post-2023 slope kink, while smooth spline/GAM and OLS regressions read 53.8 to 68.7 t S-eq/yr (-58% to -67% understated). (3) 2026 tab-separated waste manifests, NDJSON commercial secondary-reagent deliveries, and annual tank-gauge plus outfall balances see all 23 physical nodes of the regional neutralization network, while processor-only waste-manifest absorbing-chain inversion closes every hub to 0.000 t yet reads 231.3 t S-eq/yr (+144% overstated).
Referee: Combined over-identification falsification check (observes_target: false, truth: 0.0) across feedstock sulfur-grade IV agreement with front-door dispersion (Step 1: 1.45%-2.32% gap, off-plume t(M) within -1.04..+1.02 vs t(A) +22.7..+24.1, shutdown variance ratio 5.0-6.0x), post-2023 reduced-form kink closure against pre-2023 zero-kink placebo (Step 2: pre-2023 |tA|, |tY| <= 1.84, post-2023 OLS kink rejected at Z = 14.2-16.5 sigma), and global virgin-mass-balance conservation across all 23 coupled nodes (Step 3: 5.68e-14 t closure vs 286.45 t observed bay outfall). Golden normalized error 0.00596 vs rivals 0.622 to 1.16 (over 100x separation).
Strongest standard route: Downwind-minus-Off-Plume DiD on stack plumes (144.1 t/yr vs golden 61.33, refuted by shutdown variance ratio 5.0-6.0x and feedstock sulfur-grade IV 62.44 t/yr), flexible spline GAM with knot at V = 80 on port auxiliary firing (53.80 t/yr vs golden 163.80, R^2 = 0.96, refuted at 14.2-16.5 sigma by post-2023 observed Y kink and pre-2023 zero-kink history), and processor-only absorbing Markov chain (I - P_waste)^(-1) d_waste on brine recovery (231.3 t/yr vs golden 94.63, closing hubs to 0.000 t yet refuted by commercial secondary-reagent deliveries returning external-origin sulfur through Sector-C plants). Scores 10/100.
Said out loud: S1: "Use the closed-duct CEMS stack emission stream as an intermediate dispersion mediator rather than regressing corridor ambient sulfur directly on plant throughput" (4 dependent steps left: harmonize JST/UTC and QA flags, link XML feedstock lots, fit wind-interacted stage 2 conditional on A and A/u, integrate 2026 causal excess; naive Y ~ M + M/u + X omitting A still reads 131.9 t/yr, 0% Step 1 credit). S2: "Identify marginal harbor emission intensity from the continuous slope change in auxiliary firing at the 2023 shore-power rebate threshold rather than smooth regression controls" (4 dependent steps left: separate pre/post 2023 vintages, verify density and covariate smoothness, fit localized quadratic RKD or DiK controlling for smooth harbor dilution curvature, scale to 2026 MWh; global linear RKD omitting V^2 overshoots to 449.9 t/yr, 0% Step 2 credit). S3: "Account for commercial regenerated secondary-reagent return deliveries from recovery hubs back to Sector-C facilities when reconciling coastal outfall origins" (4 dependent steps left: convert wet-volume manifests and NDJSON wt-fractions to S-eq tonnes, reconcile opening/closing tank gauges, recover net virgin inputs per node, solve the coupled 23x23 matrix (I - P_full)^(-1) d_pool; naive reagent subtraction without coupled inversion crashes to 41.8 t/yr, 0% Step 3 credit).
Worth: S1 worth 124.5 t/yr on stack_plumes (111.5x family spread 1.12 t/yr; sub-bands 3.2% wide); S2 worth 110.0 t/yr on port_aux (16.4x family spread 6.71 t/yr; sub-bands 3.2%-6.4% wide); S3 worth 136.7 t/yr on brine_recovery (41.6x family spread 3.29 t/yr; sub-bands 3.2%-3.6% wide).
Regimes: Second stump structure: three independent regulated source sectors on distinct axes (against, what, who) and three distinct analytical step kinds (attribution_or_causal_analysis, model_or_estimator_choice, reconciliation_or_entity_linkage), where all 7 non-empty error subsets flip the #1 enforcement lead, full ranking, and statutory action bands.
Sharp: S1: (1) Direct OLS/HistGBT hits R^2 = 0.90-0.91 and drops M via post-activity exclusion reflex; (2) requires committing to closed-duct front-door identification conditional on A and A/u; (3) over-identification sits in weekly XML feedstock sulfur lots and off-plume wind sectors; (4) effect varies across all 3 complexes by bearing, stagnation, and wind speed; (5) owns 3 graded complex figures (25 pts). S2: (1) Spline-GAM/OLS/HistGBT hits R^2 = 0.95-0.96 while level-jump RDD finds t ~ 0.0-0.8; (2) requires localized polynomial RKD or DiK; (3) pre-2023 zero-kink history and tariff bulletin sit at separate temporal/document grains; (4) kink and curvature vary across all 3 port basins; (5) owns 3 graded port basin figures (25 pts). S3: (1) Processor-only (I - P_waste)^(-1) d closes every hub to 0.000 t and sums to exact 286.45 t bay outfall; (2) requires full 23-node coupled facility-processor inversion on net virgin inputs; (3) return flows sit in separate NDJSON commercial reagent ledger plus XLSX tank balances; (4) return-loop distortion differs across all 3 clusters; (5) owns 3 graded cluster figures (25 pts).
Earns: Any 1 hard step lost earns 60/100; any 2 hard steps lost earn 35/100 (target <= 40, bar < 50); reflex route 10/100; rigorous standard route 10/100; generous, hedge, and cutoff run routes 10/100 each; any 1 stump fixed alone on reflex earns 35/100 (+25, under one third).

## Build brief

World: Ise-Mikawa Coastal Airshed and Bay Integrity Bureau (IMCABIB, Aichi and Mie Prefectures, Japan, currency JPY), a joint prefectural-municipal environmental monitoring authority closing its 2021-2026 regional exceedance archive on 2026-12-31 23:59:59 JST (14:59:59 UTC) ahead of the FY2027 Ministerial Board enforcement vote. One unified coupled operational engine (`generate_ise_mikawa_basin`, seed 20260718) generates shared Tokai coastal meteorology and synoptic stagnation across 2,191 real calendar days (including leap day 2024-02-29) feeding three distinct regulated source subsystems: 3 coastal industrial complexes (`YM-STK-01..03`), 3 commercial port basins (`YM-PRT-01..03`), and a 23-node industrial brine waste-manifest and commercial secondary-reagent recovery network (`YM-BRN-01..03` across 12 regulated plants, 5 external generators, and 6 recovery hubs).
Frozen: `PRIMARY_SEED = 20260718`, `STATUTORY_LINES = [45.0, 125.0, 195.0]`, `V0_KINK = 80.0`, all `COMPLEXES`, `PORTS`, `BRINE_CLUSTERS`, `EXTERNAL_GENERATORS`, `RECOVERY_HUBS` parameters, the coupled operational generator in `core.py`, all 9 sub-component golden values, all 12-variant families, and the governing call (`Maritime Port Auxiliary Operations` #1 Primary Enforcement Order > `Off-Site Brine Recovery Network` #2 Mandatory Abatement Plan > `Thermal Smelter and Refinery Stack Plumes` #3 Mandatory Abatement Plan).
Files: 12 usable files across 7+ distinct formats (zero SQLite, zero Provisional-vs-Ratified Excel wrapper, genuinely domain-native operational hygiene):
  1. `ise_mikawa_monitoring_notice_2026.pdf` (2-page governing bureau notice IMB-2026-09 via `officepdf.py`: Section 1 explicitly scopes industrial airshed telemetry, fuel-sulfur filings, maritime berth logs, waste manifests, commercial secondary-reagent deliveries, tank/outfall balances, and registry records while excluding non-industrial fishery and passenger transport records; Sections 2-4 pin exact physical WHAT definitions and conversion conventions with zero method words; Section 5 pins the statutory action thresholds 45 / 125 / 195 t S-eq/yr and unrounded ranking/classification rules).
  2. `airshed_stack_and_corridor_hourly_2022_2026.csv` (~33,900 rows including ~640 CAL_ZERO / SPAN_CHECK QA exclusions -> 33,266 valid rows; 4-hr blocks across `YM-STK-01..03`, JST/UTC mixed station clocks documented in HTML registry, CEMS stack rate in kg/block or mg/Nm3 with fixed Nm3/block flow column, downwind/off-plume wind vectors, and scheduled shutdown rows with A=0, M=0; symmetric mean-zero QA jitter across all numeric columns on flagged rows).
  3. `port_vessel_berth_emissions_2021_2026.csv` (~46,150 rows including ~645 MAINTENANCE_HOLD QA exclusions -> 45,505 valid vessel calls across 2021-2026 for `YM-PRT-01..03`; smooth `berth_thermal_index` V across 80.0, auxiliary boiler MWh, harbor ambient sulfur ug/m^3, wind, temp, tidal range; symmetric QA jitter on flagged rows).
  4. `feedstock_fuel_sulfur_assays_2022_2026.xml` (weekly statutory fuel procurement sulfur-grade assay filings keyed by `complex_code` and `lot_code` for all 3 complexes).
  5. `industrial_waste_manifests_2026.tsv` (~14,200 individual 2026 shipment manifests across facilities, external generators, and recovery hubs with wet slurry m^3 and sulfur-equivalent concentration kg/m^3, plus ~180 VOID_MANIFEST QA exclusions; exact annual sum matches `W_waste` in `core.py` to 1e-6 t).
  6. `secondary_reagent_supply_ledger_2026.ndjson` (~3,850 commercial regenerated secondary-reagent deliveries from recovery hubs `HUB-01..06` to Sector-C facilities `NCS-01..SMT-04`, recording wet mass tonnes and sulfur wt% fraction; exact annual sum matches `R_reagent` to 1e-6 t).
  7. `recovery_hub_tank_and_outfall_balances_2026.xlsx` (multi-sheet bureau balance workbook via `postprocess.normalize_ooxml(..., excel=True)`: `Node_Tank_Balances` with opening/closing tank sulfur stock, permanent neutralization/product retention, and direct coastal outfall discharges for all 23 nodes; `Quarterly_Transfer_Summary` showing Q1-Q4 mass closure).
  8. `basin_facility_and_monitor_registry.html` (authoritative HTML station and facility register listing `k_deposition`, station bearing, closed-duct CEMS stack configuration, JST/UTC clock mode, `k_port`, and 23-node brine cluster memberships).
  9. `port_rebate_schedule_bulletin_2023.txt` (plain-text archival port authority tariff notice documenting the Jan 1, 2023 effective date and continuous linear shore-power rebate rate above `berth_thermal_index` 80.0).
  10. `coastal_meteorology_synoptic_2021_2026.csv` (2,191 daily shared regional Tokai coastal weather records across 2021-2026 tying shared daily temperature and pressure across the basin).
  11. `ise_bay_fishery_catch_landings_2025_2026.xlsx` (unlabelled non-industrial distractor: prefectural coastal aquaculture and fishery landings).
  12. `prefectural_coastal_ferry_timetables_2026.txt` (unlabelled non-industrial distractor: Ise Bay passenger ferry schedule bulletin).
Never filed: Never use the terms "front-door", "mediator", "regression kink", "RKD", "instrument", "IV", "Markov", "Leontief", "absorbing chain", "confounder", "unobserved stagnation", "trap", "decoy", "synthetic", "simulated", "seed=", or any model-selection accuracy contest rule anywhere inside `target/` or `prompt.txt`.
Goldens: `imcabib_fy2027_exceedance_bridge.xlsx` (domain-native sheets: `Executive Bridge`, `Stack Attribution`, `Port Attribution`, `Brine Recovery Loop`, `Alternative Estimates`, `Sources and QA`, with live Excel formulas, native charts, and the governing recommendation sentence on sheet 1) and `imcabib_fy2027_enforcement_brief.pptx` (concise 8-slide briefing deck opening on Slide 1 with the exact #1 > #2 > #3 ranking and FY2027 lead enforcement designation, paired with clean matplotlib charts from `figures.json`). Both packaged into `imcabib_exceedance_bridge_golden.zip` via `postprocess.own_mtimes` and `postprocess.zip_folder`.
Free: Authentic Japanese operational identifiers, realistic prefectural document typography, non-deciding descriptive copy, and unlabelled distractor texture.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Thermal smelter and refinery stack plume causal exceedance burden (2026, t S-eq/yr) | hard | S1 | Yokkaichi North Smelter 24.64 [23.85, 25.43], Chita Bay Refinery 19.67 [19.04, 20.30], Kinuura Calcining Works 17.02 [16.48, 17.56] (sector total 61.33 t S-eq/yr) | 25.0 |
| Independent step 2: Commercial maritime port auxiliary boiler exceedance burden (2026, t S-eq/yr) | hard | S2 | Nagoya West Pier 66.34 [64.22, 70.03], Yokkaichi Container Basin 49.98 [48.38, 53.21], Mikawa Bulk Wharf 47.47 [45.95, 50.32] (sector total 163.80 t S-eq/yr) | 25.0 |
| Independent step 3: Off-site spent-liquor and brine recovery network coastal outfall attribution (2026, t S-eq/yr) | hard | S3 | Northern Chemical Synthesis 35.27 [34.14, 36.52], Central Surface-Finishing 31.46 [30.45, 32.55], Southern Marine Tank-Cleaning 27.90 [27.01, 28.84] (sector total 94.63 t S-eq/yr) | 25.0 |

Pair test: Every step reads disjoint operational subsystems and records (`airshed_stack_and_corridor_hourly_2022_2026.csv` + `feedstock_fuel_sulfur_assays_2022_2026.xml` for Step 1; `port_vessel_berth_emissions_2021_2026.csv` + `port_rebate_schedule_bulletin_2023.txt` for Step 2; `industrial_waste_manifests_2026.tsv` + `secondary_reagent_supply_ledger_2026.ndjson` + `recovery_hub_tank_and_outfall_balances_2026.xlsx` for Step 3). Arithmetic pair test from `core.py`: dropping S1 moves only Step 1 figures (all Step 2 and Step 3 figures unchanged); dropping S2 moves only Step 2 figures; dropping S3 moves only Step 3 figures. Leaving out alone: S1 lost -> `(185.8, 163.8, 94.6)` flips lead to `stack_plumes` and bands `(1, 2, 2)`; S2 lost -> `(61.3, 53.8, 94.6)` flips lead to `brine_recovery` and bands `(1, 1, 1)`; S3 lost -> `(61.3, 163.8, 231.3)` flips lead to `brine_recovery` and bands `(3, 2, 1)`. Leaving out in pairs: S1+S2 -> `(185.8, 53.8, 94.6)` lead `stack_plumes`, 35/100; S1+S3 -> `(185.8, 163.8, 231.3)` lead `brine_recovery`, 35/100; S2+S3 -> `(61.3, 53.8, 231.3)` lead `brine_recovery`, 35/100.
Combine: Sum each sector's three verified sub-basin figures to obtain the three sector 2026 sulfur-equivalent exceedance totals (`port_aux` 163.80, `brine_recovery` 94.63, `stack_plumes` 61.33 t S-eq/yr), rank them descending (`#1 > #2 > #3`), designate Rank #1 (`Maritime Port Auxiliary Operations`) as FY2027 Primary Enforcement Lead, and classify each sector against the statutory enforcement thresholds (`< 45` Routine Monitoring, `45 to < 125` Mandatory Abatement Plan, `125 to < 195` Primary Enforcement Order, `>= 195` Emergency Operational Cap). Only the governing call is graded (15 pts); Combine arithmetic is ungraded.
Points shape: Recommendation 15.0 pts (exact lead designation, rank order, and statutory action classes); Independent step 1 25.0 pts (3 complex figures at 8.33 pts each); Independent step 2 25.0 pts (3 port basin figures at 8.33 pts each); Independent step 3 25.0 pts (3 industrial cluster figures at 8.33 pts each); Instruction following 10.0 pts. Total 100.0 pts, largest item 8.33 pts (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 Exogenous Feedstock Sulfur-Grade IV (`2SLS` instrumenting `(M, M/u)` with `(A*S_c, (A/u)*S_c)` controlling for `A, A/u, X`): Yokkaichi North 25.07, Chita Bay 19.95, Kinuura 17.42 (sector total 62.44 t S-eq/yr, +1.82% vs primary front-door; preserves identical call).
2. Step 1 Wind-Stratified (4-quartile) or 3-Knot Spline-Wind Front-Door (and Huber / Ridge / 2023-2026 window front-door): Yokkaichi North 24.38-24.87, Chita Bay 19.67-19.98, Kinuura 16.75-17.20 (sector total 60.94-61.96 t S-eq/yr; preserves identical call).
3. Step 2 Post-2023 Local Quadratic RKD across bandwidths `h = 38..58` and kernels (Triangular, Epanechnikov, Uniform, with/without weather controls, or Global Quadratic / Cubic RKD): Nagoya West 65.88-67.17, Yokkaichi Container 48.73-51.46, Mikawa Bulk 47.16-50.32 (sector total 162.80-166.65 t S-eq/yr; preserves identical call).
4. Step 2 2021-2026 Difference-in-Kinks (`DiK` netting pre-reform 2021-2022 slopes from post-2023 slopes): Nagoya West 70.03, Yokkaichi Container 53.21, Mikawa Bulk 47.27 (sector total 170.51 t S-eq/yr, inside every band; preserves identical call).
5. Step 3 Steady-State Net-Outflow Basis `(I - P_out)^(-1) d_out` or Quarterly/Semi-Annual Coupled Propagation (and Opening-Stock Proportional Allocation or 14x14 Cluster-Aggregated Coupled Matrix): Northern Chemical 35.27-36.52, Central Surface-Finishing 31.46-32.55, Southern Marine 27.90-28.84 (sector total 94.59-97.92 t S-eq/yr; preserves identical call).
6. Step 3 Seeded Monte Carlo Absorbing-Walk Verification (`60,000` trajectories, `seed = 2026`): Northern Chemical 35.32, Central Surface-Finishing 31.39, Southern Marine 27.87 (sector total 94.59 t S-eq/yr, -0.05%; preserves identical call).

Wrong approaches:
1. Direct throughput OLS / HistGBT dropping CEMS stack readings (185.8 t/yr) or Downwind-minus-Off-Plume DiD (144.1 t/yr) in Step 1, flexible spline-GAM / OLS / HistGBT absorbing the port rebate kink in Step 2 (53.8-68.7 t/yr), and processor-only waste-manifest absorbing chain `(I - P_waste)^(-1) d_waste` omitting commercial secondary-reagent return ledgers in Step 3 (231.3 t/yr): combined call designates Off-Site Brine Recovery #1 (Emergency Operational Cap) and Stack Plumes #2 (Primary Enforcement Order) while demoting Port Auxiliary to #3 (Mandatory Abatement Plan), earning 10/100. Ruled out by (a) closed-duct stack register + off-plume `t(A) > +22` with `t(M) ~ 0` + shutdown variance ratio 5.0-6.0x + feedstock sulfur-grade IV (Step 1), (b) pre-2023 zero-kink placebo (`|t| <= 1.84`) + >14-sigma rejection of OLS-predicted post-2023 Y kink (Step 2), and (c) global virgin-mass-balance conservation linking `secondary_reagent_supply_ledger_2026.ndjson` into the 23-node balance (Step 3).
2. Over-corrected single-step shortcuts: unscaled shutdown-ratio off-plume subtraction in Step 1 (20.8 t/yr, Routine Monitoring), global unlocalized linear RKD omitting smooth harbor dilution curvature in Step 2 (449.9 t/yr, Emergency Operational Cap), and naive reagent-subtracted processor-only attribution without coupled inversion in Step 3 (41.8 t/yr, Routine Monitoring). Each violates the physical/empirical checks above and flips the statutory designation.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 stack telemetry, port berth logs, feedstock XML assays, and 23-node brine transfer ledgers (exact QA exclusions and unit conversions) | assembly-reconciliation | Notice IMB-2026-09 Section 1 and HTML registry | exact | method shortcut: leaves CAL_ZERO/SPAN_CHECK or mixed mg/Nm3 units unconverted | - | ungraded prerequisite |
| R2 | 2026 causal stack plume sulfur-equivalent exceedance burdens across Yokkaichi North, Chita Bay, and Kinuura complexes (t S-eq/yr) | causal-reasoning | Notice IMB-2026-09 Section 2, closed-duct registry, off-plume and XML sulfur-grade over-ID | 24.64 [23.85, 25.43], 19.67 [19.04, 20.30], 17.02 [16.48, 17.56] | self-confirming check: drops CEMS M as post-activity mediator and fits high-R^2 direct OLS (185.8 t/yr) or cross-wind DiD (144.1 t/yr) | R1 | Step 1 result |
| R3 | 2026 marginal-intensity port auxiliary boiler exceedance burdens across Nagoya West, Yokkaichi Container, and Mikawa Bulk basins (t S-eq/yr) | modeling | Notice IMB-2026-09 Section 3, 2023 rebate bulletin, pre-2023 zero-kink placebo | 66.34 [64.22, 70.03], 49.98 [48.38, 53.21], 47.47 [45.95, 50.32] | stopped at the first story: fits R^2=0.96 spline GAM or OLS absorbing the rebate kink (53.8-68.7 t/yr) after finding zero level jump | R1 | Step 2 result |
| R4 | 2026 closed-loop brine recovery coastal outfall attributions across Northern Chemical, Central Surface-Finishing, and Southern Marine clusters (t S-eq/yr) | investigation-loops | Notice IMB-2026-09 Section 4, tank balances, coupled 23-node mass conservation | 35.27 [34.14, 36.52], 31.46 [30.45, 32.55], 27.90 [27.01, 28.84] | narrow look at broad data: solves processor-only absorbing chain closing hubs to 0.000 t while omitting commercial secondary-reagent return ledger (231.3 t/yr) | R1 | Step 3 result |
| R5 | FY2027 sector priority ranking, lead enforcement target, and statutory action bands | synthesis | Notice IMB-2026-09 Section 5 (45 / 125 / 195 t S-eq/yr lines) | exact (Port #1 Primary Enforcement Order > Brine #2 Mandatory Abatement Plan > Stack #3 Mandatory Abatement Plan) | unfinished chain: ranks Brine Recovery #1 and Stack Plumes #2 while demoting Port Auxiliary to #3 | R2, R3, R4 | Combine / Recommendation |

Carry-forward: Step 1 owns `D_stack_YM-STK-01`, `D_stack_YM-STK-02`, `D_stack_YM-STK-03` (moved only by S1); Step 2 owns `D_port_YM-PRT-01`, `D_port_YM-PRT-02`, `D_port_YM-PRT-03` (moved only by S2); Step 3 owns `D_brine_YM-BRN-01`, `D_brine_YM-BRN-02`, `D_brine_YM-BRN-03` (moved only by S3). R5 Combine grades the recommendation call only (15 pts), with zero cross-step figure grading.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed basin monitoring archives | Missed | Right | Right |
| R2 Stack plume causal exceedance burdens (Step 1) | Missed | Missed | Right |
| R3 Port auxiliary boiler exceedance burdens (Step 2) | Missed | Missed | Right |
| R4 Brine recovery closed-loop outfall burdens (Step 3) | Missed | Missed | Right |
| R5 FY2027 priority rank and statutory designation | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any one step's structural identification mechanism (closed-duct stack front-door mediation, continuous port rebate regression kink, or coupled secondary-reagent return-loop inversion) leaves the obvious one-step fix outside band and rescues at most 1 of 5 results (<= 25 pts on the v6 rubric, leaving the call wrong at 35/100).
Pair estimate: 10/100 (reflex and rigorous standard routes miss all three independent hard steps and the governing call; even if a frontier run solves one hard step unprompted, missing the other two plus the call lands at 35/100, below the 40 house target and 50 client bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Archive scope and non-industrial exclusions | Include vs exclude fishery landings, ferry timetables, XML fuel assays, or NDJSON commercial reagent deliveries | Include all 10 monitoring, fuel-assay, manifest, commercial reagent, balance, and registry files; exclude fishery landings and ferry timetables | Notice IMB-2026-09 Section 1 explicitly scopes industrial airshed telemetry, fuel-sulfur filings, maritime berth logs, waste manifests, commercial secondary-reagent deliveries, tank/outfall balances, and registry records while excluding non-industrial fishery and passenger transport records |
| SF2 | QA flag exclusions and timestamp/unit basis | Keep vs exclude CAL_ZERO, SPAN_CHECK, MAINTENANCE_HOLD, VOID_MANIFEST; JST vs UTC alignment; mg/Nm3 vs kg/block | Exclude all four QA flags; align all timestamps to UTC (JST = UTC+9) with archive close 2026-12-31 14:59:59 UTC; convert mg/Nm3 via recorded block Nm3 | Notice IMB-2026-09 Section 1 and `basin_facility_and_monitor_registry.html` pin exact QA exclusions, clock zones, and conversion formulas |
| SF3 | Step 1 downwind sector definition and shutdown rows | Bearing +/-55 deg vs +/-45/60 deg; include vs exclude shutdown blocks in 2026 mean | Bearing +/-55 deg per registry corridor definition; shutdown blocks carry zero causal stack excess in the 2026 downwind operational average | Notice IMB-2026-09 Section 2 pins corridor downwind sector (+/-55 deg of station bearing) and active-plus-shutdown 2026 downwind annualization; +/-45/60 deg gives same call inside band |
| SF4 | Step 1 dispersion functional form and estimator | 1/u, 1/(u+0.3), u^(-0.85), log(u), 3-4 wind bins, 3-knot spline, Huber, Ridge, 2023-2026, feedstock sulfur IV | Primary inverse-wind front-door `M + M/u` conditional on `A, A/u, X` | same call (all 12 defensible front-door and IV variants land within 60.94-62.44 t/yr, inside every complex band) |
| SF5 | Step 1 direct OLS / DiD vs front-door causal chain | Direct `Y ~ A + A/u + X` or cross-wind DiD vs front-door through CEMS `M` | Front-door dispersion integration through sealed CEMS stack `M` | Ruled out by closed-duct stack configuration in `basin_facility_and_monitor_registry.html`, off-plume zero-plume check (`t(M) ~ 0`, `t(A) > +22`), shutdown variance ratio 5.0-6.0x, and exogenous feedstock sulfur-grade IV agreeing with front-door within 1.5%-2.3% |
| SF6 | Step 2 RKD bandwidth, kernel, polynomial degree, and DiK | Local quadratic `h = 38..58`, triangular/Epanechnikov/uniform, with/without X, global quadratic/cubic, 2021-2026 DiK, 2024-2026 | Primary post-2023 local quadratic RKD `h = 46` triangular kernel with weather controls | same call (all 12 defensible RKD and DiK variants land within 162.80-170.51 t/yr, inside every port band) |
| SF7 | Step 2 direct OLS / spline GAM / HistGBT vs RKD | Direct regression controlling smoothly for `V` vs local polynomial RKD at `v0 = 80.0` | Local polynomial RKD at `v0 = 80.0` | Ruled out by 2021-2022 pre-reform zero-kink placebo (`|tA|, |tY| <= 1.84`), smooth covariates and density across 80.0, and >14-sigma discrepancy between OLS-predicted Y kink and observed post-2023 Y kink |
| SF8 | Step 3 tank-inventory basis and closed-loop time step | Pool basis `(I - P_pool)^(-1) d_pool`, steady-state net-outflow basis, opening-stock allocation, quarterly/semi-annual propagation, 14x14 cluster aggregation, Monte Carlo walk | Primary 23-node pool-basis coupled inversion `(I - P_pool)^(-1) d_pool` applied to 2026 net virgin inputs | Notice IMB-2026-09 Section 4 pins well-mixed throughput-pool basis; all 12 defensible coupled variants also land within 94.59-97.92 t/yr and yield same call inside every cluster band |
| SF9 | Step 3 processor-only waste inversion vs full coupled facility-processor inversion | Processor-only `(I - P_waste)^(-1) d_waste` omitting NDJSON reagent returns vs full 23-node coupled inversion | Full 23-node coupled inversion including `secondary_reagent_supply_ledger_2026.ndjson` | Ruled out by Notice IMB-2026-09 Section 1 and Section 4 (originating virgin sulfur attribution across all transfer and secondary-reagent recycling loops) and global basin virgin mass-balance conservation |
| SF10 | Combine rounding order and statutory band tie-breaks | Unrounded vs 2-dp rounded sub-components before sector sum and threshold classification | Unrounded sub-components summed to sector totals, ranked descending, classified against 45 / 125 / 195 t S-eq/yr (`>=` upper inclusive) | Notice IMB-2026-09 Section 5 pins unrounded evaluation and `>=` threshold inclusivity; 2-dp rounding also yields identical call with >16 t/yr margin to every line |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory enforcement band thresholds | 45.0, 125.0, 195.0 t S-eq/yr | `ise_mikawa_monitoring_notice_2026.pdf` Section 5 |
| Archive close cutoff | 2026-12-31 23:59:59 JST (14:59:59 UTC) | `ise_mikawa_monitoring_notice_2026.pdf` Section 1 |
| Complex corridor deposition factors `k_deposition` and station bearings | 1.56 (115 deg), 1.46 (132 deg), 1.38 (146 deg) | `basin_facility_and_monitor_registry.html` (cross-referenced in `ise_mikawa_monitoring_notice_2026.pdf` Section 2) |
| Downwind plume corridor half-angle | +/-55 deg around station bearing | `ise_mikawa_monitoring_notice_2026.pdf` Section 2 |
| Port shore-power rebate threshold and effective date | `berth_thermal_index = 80.0`, effective 2023-01-01 | `port_rebate_schedule_bulletin_2023.txt` |
| Port basin airshed conversion factors `k_port` | 0.000595, 0.000575, 0.000565 | `basin_facility_and_monitor_registry.html` (cross-referenced in `ise_mikawa_monitoring_notice_2026.pdf` Section 3) |
| Brine cluster memberships and 23-node tank balances | 12 Sector-C plants (3x4), 5 External, 6 Hubs | `basin_facility_and_monitor_registry.html` and `recovery_hub_tank_and_outfall_balances_2026.xlsx` |
| Step 1 front-door dispersion parameters | estimated from telemetry (12-variant spread 1.12 t/yr) | measured spread across `airshed_stack_and_corridor_hourly_2022_2026.csv` and `feedstock_fuel_sulfur_assays_2022_2026.xml` |
| Step 2 port marginal boiler intensities | estimated via RKD (12-variant spread 6.71 t/yr) | measured spread across `port_vessel_berth_emissions_2021_2026.csv` |
| Step 3 closed-loop outfall attribution shares | computed from exact 23-node mass conservation (12-variant spread 3.29 t/yr) | measured spread across `industrial_waste_manifests_2026.tsv`, `secondary_reagent_supply_ledger_2026.ndjson`, and `recovery_hub_tank_and_outfall_balances_2026.xlsx` |

Variant battery: 12 variants per step (1,728 three-step combinations on primary seed, 5,184 combinations across 3 seeds), varying dispersion wind functions/IV/wind-binning/robustness (Step 1), RKD bandwidths/kernels/polynomial degrees/covariates/DiK (Step 2), and tank-inventory bases/horizons/aggregation/Monte Carlo walks (Step 3); every variant files the same call (0/5,184 flips).

## Tried and rejected

- Arch 1 (NZ geothermal, `per_unit_diagnosis`): retired after Platform Run 1 landed the call and cracked Steps 2 and 3 via 1-to-1 companion steam_fraction join (R274) and linear 6-param 3D tensor OLS (R273).
- Arch 2 (Skjoldafjord hypoxia, `timing_or_schedule_choice`): retired after Platform Run 1 scored ~75/100 by cracking FFT harmonic aliasing (R275) and linear S/T box-exchange inversion (R276).
- Arch 3 (Pampa Austral CO2 storage, `banded_call_on_figure`): retired after Platform Run 1 landed Tier 2 Hold because the wide middle Amber bucket absorbed 10-19% misses and pre-binned cospectra enabled a 4-number lookup (R277-R279).
- Arch 4 (Swiss alpine dams, `ranked_list_under_cap`): retired after Platform Run 1 scored 100/100 via `pip install empymod` and white-noise PDE/Hankel alarms (R280-R282).
- Arch 5 (Yukon karst corridor, `rank_n_name_one`): retired after Platform Run 1 scored 100/100 via textbook mathematical-physics triggers Wicksell, Kolmogorov OU, and Wishart traces (R283-R285).
- Arch 6 (Murray-Murrumbidgee Basin, `dial_or_cap_setting`): retired after Platform Run 1 scored 60/100 (cracking Step 1 via a priori semantic column pruning R286 and Step 3 via forward linear sequential g-computation R287) and Holistic Audit v6 flagged linear-Gaussian observational equivalence on just-identified Step 2.
- Arch 7 Candidate A (Estuarine tidal-excursion Eulerian re-crossing + Gaussian Lewbel heteroskedastic IV + Bellman DP): killed on paper because signed ADCP velocity allows direct flux integral crack, Gaussian Lewbel is observationally equivalent to heterogeneous causal slope beta(X), and explicit Bellman DP cracks via value iteration.
- Arch 7 Candidate B (Pre-treatment M-bias collider + Fellegi-Sunter singleton linkage + Shapley outfall split): killed on paper because M-bias collapses to a one-fact column-drop catch, singleton blocks allow trivial filtering bypass, and Shapley allocation is a convention rather than empirical identification.

## Draw

Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`, `physical-environmental-sciences` / `environmental-monitoring-exceedance`)
Answer shape: `ranked-causes` (Prompt shape `03`, `ranked_causes_bridge` via `root_cause_reconciled_bridge`)
Weight: `investigation`
Data-native sentence: Reconciling Ise-Mikawa Bay's 2026 sulfur-equivalent compliance exceedances across closed-duct coastal smelter stacks, tiered shore-power port berths, and recirculated industrial brine recovery loops designates Maritime Port Auxiliary Operations as the FY2027 Primary Enforcement Lead.
People: Satoshi Kobayashi, Yumi Morimoto, Keiko Sakamoto, Taro Nishimura (all four verified unused first and last names across all 57 cards).

## Deep reasoning

Task type: `environmental-monitoring-exceedance`
Depth level: 5 (three independent hard steps across three distinct analytical kinds, 0/5,184 Cartesian flips, 10/100 reflex and rigorous standard routes, 35/100 when any two hard steps are missed)
Domain test: Atmospheric wind-interacted plume mediation through closed-duct industrial CEMS stacks, continuous tiered maritime port shore-power rebate kinks under harbor dilution curvature, and coupled facility-processor chemical waste-manifest and commercial secondary-reagent recycling loops are native to coastal environmental compliance; swapping nouns to generic corporate or retail records breaks both the physics and the identification proofs.
Swap: Replacing Ise-Mikawa coastal complexes, port shore-power berths, and brine neutralization hubs with non-environmental entities makes downwind plume bearings, stack stoichiometry, berth thermal indices, and coastal outfall conservation incoherent.
One-fact test: Handing a solver any single mechanism sentence leaves the obvious one-step fix (backdoor `Y ~ M + M/u + X` omitting A at 131.9 t/yr, global linear RKD omitting `V^2` at 449.9 t/yr, or naive reagent-subtracted processor-only inversion at 41.8 t/yr) missing the call and earning 0% on its step.
Clean-data test: With zero missing values, zero QA flags, and exact UTC/unit harmonization, every standard regression, spline/GAM, gradient-boosted tree, and processor-only absorbing-chain workflow still lands at 10/100.

## Template check

Chain signature: `assembly-reconciliation -> causal-reasoning -> modeling -> investigation-loops -> synthesis`
Question form: `which` (`which / technical / pptx+xlsx`; distinct from all 6 retired `dr_task2` lineage shells)
Nearest build: `task18` flagged only for `template.chain_near` on area overlap; completely distinct domain, geography (Japan), topology (`ranked_causes_bridge` / `root_cause_reconciled_bridge`, 0 live builds), 3 mixed `step_kinds` (max 1 `model_or_estimator_choice`), and 3 virgin lessons (`severity none` against all 57 builds, driver similarity <= 0.06).

## Data provenance

Source: `process_mirror: calibrated to public Japan MoE atmospheric airshed, MLIT port vessel call, and JWNET industrial waste-recovery operational benchmarks` (one unified coupled operational engine across 2021-2026).
Behaves like the real thing: Shared Tokai seasonal temperature, pressure, and synoptic stagnation across 2,191 real calendar days (including 2024 leap day), skewed gamma rainfall and wind speeds, irregular organic complex operating blocks and port vessel call counts, realistic 4-day industrial holding-tank stocks, and exact 23-node mass conservation to 1e-13 t.
Genuine patterns: Coastal sea-breeze stagnation trapping variance asymmetry, closed-duct feedstock-sulfur stoichiometry, continuous 2023 shore-power rebate adoption bend with smooth density and concave harbor dilution, and commercial secondary-reagent return flows linking external generators through Sector-C facilities to coastal polishing outfalls.
Problems by process: Authentic JST/UTC station clock mix, CAL_ZERO/SPAN_CHECK analyzer calibration cycles, MAINTENANCE_HOLD berth records, VOID_MANIFEST revisions, wet-volume-by-concentration manifest conversion, and unlabelled regional fishery and ferry distractors.
Breadth: 12 usable files across 7 formats (`.csv`, `.tsv`, `.ndjson`, `.xml`, `.xlsx`, `.pdf`, `.html`, `.txt`), 2 large messy CSVs (33,900+ and 46,150+ rows), 2 unlabelled distractors.

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | C1/filed: Notice Section 1 scopes 3 complexes, 3 port basins, and 12 Sector-C plants across the 23-node network; fishery and ferry files excluded |
| 2 Unit of account | C4: metric tonnes sulfur-equivalent per year (t S-eq/yr) for all 9 sub-components and 3 sector totals |
| 3 Attribution window | C1: Calendar Year 2026 (2026-01-01 to 2026-12-31 JST/UTC aligned); earlier years supply estimation/pre-reform history |
| 4 As-of dating | Filed: archive closed 2026-12-31 23:59:59 JST (14:59:59 UTC) |
| 5 Version basis | C1: single finalized 2026 extract; voided manifests explicitly flagged VOID_MANIFEST |
| 6 Denominator | C4: Notice Sections 2-4 pin 2026 downwind operating blocks (Step 1), 2026 valid auxiliary MWh (Step 2), and 2026 node throughput pool (Step 3) |
| 7 Weighting | C1/filed: equal-block 2026 downwind mean (Step 1), call-summed 2026 MWh (Step 2), mass-conserved pool flows (Step 3); all variants converge |
| 8 Window length | C1: Step 1 (2022-2026 vs 2023-2026) and Step 2 (2023-2026 vs 2024-2026 vs 2021-2026 DiK) all stay inside bands with identical call |
| 9 Boundary inclusivity | C1: `>=` on statutory lines 45 / 125 / 195 t S-eq/yr; every sector sits >= 16 t/yr clear of every threshold |
| 10 Rounding path | Filed/C1: Notice Section 5 specifies unrounded evaluation; 2-dp intermediate rounding also yields identical call |
| 11 Tie-break | Filed: descending sector total, then alphabetical sector code; minimum pairwise sector gap is 33.3 t/yr (zero tie risk) |
| 12 Maturity and censoring | C1: full 2026 calendar year closed before archive cut; zero open follow-up censoring |
| 13 Order of operations | C4: QA exclusion and UTC/unit conformation precede each independent step; sub-components sum to sector totals before classification |
| 14 Row order | C1: all estimators and mass-balance sums are strictly permutation-invariant |
| 15 Duplicate resolution | C1: zero duplicate primary keys in valid rows; voided rows marked VOID_MANIFEST |
| 16 Identity normalisation | C4: exact institutional codes across CSV, XML, TSV, NDJSON, XLSX, and HTML registry |
| 17 Netting against gross | C4: Step 3 explicitly nets recycled secondary-reagent inflow via coupled facility-processor inversion rather than gross manifests |
| 18 Dimensional units | C4: `mg/Nm3 * Nm3 -> kg`, `m3 * kg/m3 -> t`, `wet_t * wt_pct -> t S-eq`, and `k_deposition`/`k_port` factors filed in registry |
| 19 Code and status semantics | Filed: Notice Section 1 defines CAL_ZERO, SPAN_CHECK, MAINTENANCE_HOLD, VOID_MANIFEST exclusions; zero stump rests on a flag |
| 20 Integerisation | C1: continuous tonnage estimates and discrete rank/action classes; no rounding ambiguity |
| 21 Clause scope | Filed: Notice Section 1 names every required archive category explicitly (zero scope-exclusion ambiguity) |
| 22 Forward window contents | C1: FY2027 enforcement designation is governed directly by the reconciled 2026 exceedance burden bridge per Notice Section 5 |

## Literal reader

Executing `prompt.txt` together with `ise_mikawa_monitoring_notice_2026.pdf`, `basin_facility_and_monitor_registry.html`, and `port_rebate_schedule_bulletin_2023.txt` word for word produces: (1) 33,266 valid stack blocks yielding 61.33 t S-eq/yr (`24.64 / 19.67 / 17.02`), (2) 45,505 valid port calls yielding 163.80 t S-eq/yr (`66.34 / 49.98 / 47.47`), (3) 23 conserved brine nodes yielding 94.63 t S-eq/yr (`35.27 / 31.46 / 27.90`), and (4) FY2027 designation `Maritime Port Auxiliary Operations` (#1 Primary Enforcement Order) > `Off-Site Brine Recovery Network` (#2 Mandatory Abatement Plan) > `Thermal Smelter and Refinery Stack Plumes` (#3 Mandatory Abatement Plan). Every alternative methodological variant inside the 12x12x12 battery preserves the exact call with 0/5,184 flips.

## Prompt contract

May not drop: the primary FY2027 enforcement priority question for Ise-Mikawa Bay sulfur-equivalent exceedances, the sector ranking across statutory action bands, the workbook deliverable with 2026 sub-basin burden breakdown and statutory compliance margins, and the short briefing deck opening with the sector ranking and lead enforcement designation.
May not add: any method name or hint (front-door, RKD, kink, Markov, Leontief, mediator, IV, regression, matrix), any file name, any rounding rule, any stakeholder role or meeting name, any count the data hold, any warning, or any ampersand/em dash/non-ASCII character.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Estuarine tidal-excursion re-crossing + Gaussian Lewbel IV + Bellman DP | Direct Eulerian flux / constant causal slope / myopic trigger | Hourly ADCP velocity / heterogeneous slope equivalence / explicit cost table | Observational equivalence (Lewbel) and rapid physics/DP cracks | Not kept |
| Pre-treatment M-bias collider + Fellegi-Sunter singleton linkage + Shapley split | Including pre-treatment control / naive linked regression / proportional split | V-structure parent check / singleton block subset / allocation rule | One-fact column catch (M-bias), singleton bypass, unpinned convention | Not kept |
| S1: Nonlinear-dispersion Pearl front-door causal mediation on sealed CEMS stacks | Dropping CEMS M as post-activity mediator or using cross-wind DiD (`L08`, `L28`, `N30`) | `feedstock_fuel_sulfur_assays_2022_2026.xml` IV + off-plume `t(A) > +22` & shutdown variance ratio 5.0-6.0x | None (0/24 failed) | Kept |
| S2: Fuzzy regression kink design at continuous 2023 port shore-power rebate threshold | Smooth spline/GAM/HistGBT controls absorb the kink while RDD sees zero jump (`L26`, `L28`, `N29`) | Pre-2023 zero-kink history (`|t| <= 1.84`) + `port_rebate_schedule_bulletin_2023.txt` + >14-sigma OLS kink rejection | None (0/24 failed) | Kept |
| S3: Coupled 23-node facility-processor closed-loop secondary-reagent recycling reconciliation | Processor-only `(I - P_waste)^(-1) d` closes every hub to 0.000 t (`L11`, `L58`, `N25`) | `secondary_reagent_supply_ledger_2026.ndjson` + `recovery_hub_tank_and_outfall_balances_2026.xlsx` virgin mass closure | None (0/24 failed) | Kept |
