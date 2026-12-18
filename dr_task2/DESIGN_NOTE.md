# dr_task2: Ise-Mikawa Bay FY2027 Sulfur-Equivalent Exceedance Root-Cause Bridge and Statutory Action Designation (Architecture 7)

## Stump core

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| brine_recovery | 45/125/195 | 99.39 | 3.45 | 246.6 | 162 | 246.6 | S3 |
| port_aux | 45/125/195 | 172.7 | 3.02 | 58.4 | 70.16 | 58.4 | S2 |
| stack_plumes | 45/125/195 | 61.96 | 0.427 | 216.2 | 216.2 | 167.8 | S1 |

| Run route | Call | brine_recovery | port_aux | stack_plumes |
|---|---|---|---|---|
| cutoff | wrong | 272.5 | 61.86 | 218.4 |
| generous | wrong | 43.09 | 420.6 | 23.41 |
| hedge | wrong | 272.5 | 118.5 | 153.9 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| D_stack_CHT-RF2 | Step1 | 19.83 | 19.2 to 20.47 | moves | - | - | lost |
| D_stack_KNR-CL3 | Step1 | 17.82 | 17.25 to 18.39 | moves | - | - | lost |
| D_stack_YOK-SM1 | Step1 | 24.31 | 23.36 to 25.09 | moves | - | - | lost |
| D_port_MKW-BW | Step2 | 49.39 | 47.81 to 56.11 | - | moves | - | lost |
| D_port_NGY-WP | Step2 | 65.81 | 62.32 to 67.92 | - | moves | - | lost |
| D_port_YOK-CB | Step2 | 57.48 | 54.59 to 59.66 | - | moves | - | lost |
| D_brine_CSF | Step3 | 32.62 | 31.58 to 33.77 | - | - | moves | lost |
| D_brine_NCS | Step3 | 37.42 | 36.22 to 38.74 | - | - | moves | lost |
| D_brine_SMT | Step3 | 29.35 | 28.41 to 30.34 | - | - | moves | lost |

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
Instruments: (1) Hourly stack CEMS, furnace throughput, wind vectors, corridor ambient telemetry, and weekly feedstock sulfur-grade XML assays see the closed-duct pathway A -> M -> Y plus off-plume zero-plume hours and shutdown periods, while direct Y ~ A + A/u + X reads 216.2 t S-eq/yr (+249% overstated; 216.34 on cut pack). (2) 2021-2026 commercial port vessel call logs (1,650 repeat-calling regional vessels) and the Jan 2023 progressive shore-power rebate bulletin see smooth berth-thermal-index forcing V across v0 = 80.0 with pre-2023 zero-kink baseline and post-2023 slope kink, while smooth spline/GAM and OLS regressions read 58.4 to 70.2 t S-eq/yr (-59% to -66% understated). (3) 2026 tab-separated waste manifests, NDJSON commercial secondary-reagent deliveries, and annual tank-gauge plus outfall balances see all 23 physical nodes of the regional neutralization network, while processor-only waste-manifest absorbing-chain inversion closes every hub to 0.000 t yet reads 246.6 t S-eq/yr (+148% overstated).
Referee: Combined over-identification falsification check (observes_target: false, truth: 0.0) across feedstock sulfur-grade IV agreement with front-door dispersion (Step 1: 0.01% sector gap in core.py and -0.27% on cut pack, off-plume t(M) within -0.59..+2.13 vs t(A) +21.52..+22.96, shutdown variance ratio 4.53 to 5.99 times), post-2023 reduced-form kink closure against pre-2023 zero-kink placebo (Step 2: h=46 local quadratic pre-2023 |tA|, |tY| <= 1.17, post-2023 OLS kink rejected at Z = 15.21-17.25 sigma), and global virgin-mass-balance conservation across all 23 coupled nodes (Step 3: 5.68e-14 t closure in core.py and 2e-6 t on cut pack vs 304.31 t observed bay outfall). Golden normalized error 1.88e-05 vs rivals 0.759 to 1.33 (over 40,000x separation).
Strongest standard route: Downwind-minus-Off-Plume DiD on stack plumes (167.8 t/yr core / 163.85 cut pack vs golden 61.96 core / 61.71 cut pack, refuted by shutdown variance ratio 4.53 to 5.99 times and feedstock sulfur-grade IV 61.54 t/yr), flexible spline GAM with knot at V = 80 on port auxiliary firing (58.40 t/yr vs golden 172.69, R^2 = 0.94-0.95, refuted at 15.21-17.25 sigma by post-2023 observed Y kink and pre-2023 zero-kink history), and processor-only absorbing Markov chain (I - P_waste)^(-1) d_waste on brine recovery (246.58 t/yr vs golden 99.39, closing hubs to 0.000 t yet refuted by commercial secondary-reagent deliveries returning external-origin sulfur through Sector-C plants). Scores 10/100.
Said out loud: S1: "Use the closed-duct CEMS stack emission stream as an intermediate dispersion mediator rather than regressing corridor ambient sulfur directly on plant throughput" (4 dependent steps left: harmonize JST/UTC and QA flags, link XML feedstock lots, fit wind-interacted stage 2 conditional on A and A/u, integrate 2026 causal excess; naive Y ~ M + M/u + X omitting A still reads 153.94 t/yr, 0% Step 1 credit). S2: "Identify marginal harbor emission intensity from the continuous slope change in auxiliary firing at the 2023 shore-power rebate threshold rather than smooth regression controls" (4 dependent steps left: separate pre/post 2023 vintages, verify density and covariate smoothness, fit localized quadratic RKD or DiK controlling for smooth harbor dilution curvature, scale to 2026 MWh; global linear RKD omitting V^2 overshoots to 420.58 t/yr, 0% Step 2 credit). S3: "Account for commercial regenerated secondary-reagent return deliveries from recovery hubs back to Sector-C facilities when reconciling coastal outfall origins" (4 dependent steps left: convert wet-volume manifests and NDJSON wt-fractions to S-eq tonnes, reconcile opening/closing tank gauges, recover net virgin inputs per node, solve the coupled 23x23 matrix (I - P_full)^(-1) d_pool; naive reagent subtraction without coupled inversion crashes to 43.09 t/yr, 0% Step 3 credit).
Worth: S1 worth 154.3 t/yr on stack_plumes (361.6x core family spread 0.427 t/yr; cut-pack spread 1.04 t/yr; sub-bands 3.2%-3.8% wide); S2 worth 114.3 t/yr on port_aux (37.8x core spread 3.02 t/yr; cut-pack spread 5.62 t/yr; sub-bands 3.2%-9.3% wide); S3 worth 147.2 t/yr on brine_recovery (42.7x core spread 3.45 t/yr; cut-pack spread 3.46 t/yr; sub-bands 3.2%-3.6% wide).
Regimes: Second stump structure: three independent regulated source sectors on distinct axes (against, what, who) and three distinct analytical step kinds (attribution_or_causal_analysis, model_or_estimator_choice, reconciliation_or_entity_linkage), where all 7 non-empty error subsets flip the #1 enforcement lead, full ranking, and statutory action bands.
Sharp: S1: (1) Direct OLS/HistGBT hits R^2 = 0.86-0.89 and drops M via post-activity exclusion reflex; (2) requires committing to closed-duct front-door identification conditional on A and A/u; (3) over-identification sits in weekly XML feedstock sulfur lots and off-plume wind sectors; (4) effect varies across all 3 complexes by bearing, stagnation, and wind speed; (5) owns 3 graded complex figures (25 pts). S2: (1) Spline-GAM/OLS/HistGBT hits R^2 = 0.93-0.95 while level-jump RDD finds |t| <= 1.30; (2) requires localized polynomial RKD or DiK; (3) pre-2023 zero-kink history and tariff bulletin sit at separate temporal/document grains; (4) kink and curvature vary across all 3 port basins; (5) owns 3 graded port basin figures (25 pts). S3: (1) Processor-only (I - P_waste)^(-1) d closes every hub to 0.000 t and sums to exact 304.31 t bay outfall; (2) requires full 23-node coupled facility-processor inversion on net virgin inputs; (3) return flows sit in separate NDJSON commercial reagent ledger plus XLSX tank balances; (4) return-loop distortion differs across all 3 clusters; (5) owns 3 graded cluster figures (25 pts).
Earns: Any 1 hard step lost earns 60/100; any 2 hard steps lost earn 35/100 (target <= 40, bar < 50); reflex route 10/100; rigorous standard route 10/100; generous, hedge, and cutoff run routes 10/100 each; any 1 stump fixed alone on reflex earns 35/100 (+25, under one third).

## Build brief

World: Ise-Mikawa Coastal Airshed and Bay Integrity Bureau (IMCABIB, Aichi and Mie Prefectures, Japan, currency JPY), a joint prefectural-municipal environmental monitoring authority closing its 2021-2026 regional exceedance archive on 2026-12-31 23:59:59 JST (14:59:59 UTC) ahead of the FY2027 Ministerial Board enforcement vote. One unified coupled operational engine (`generate_ise_mikawa_basin`, seed 20260725) generates shared Tokai coastal meteorology (daily temperature, barometric pressure, precipitation, and coherent regional synoptic wind `r = 0.81-0.83`) and synoptic stagnation across 2,191 real calendar days (including leap day 2024-02-29), feeding three physically linked regulated source subsystems across shared Tokai Industrial Zones (`ZONE-YOK`, `ZONE-CHT`, `ZONE-MKW`) and three shared licensed regional coastal chemical carriers (`ISE-BULK-LINE`, `CHITA-LIQ-TRANS`, `MIKAWA-ENV-HAUL`): 3 coastal industrial complexes (`YOK-SM1`, `CHT-RF2`, `KNR-CL3` receiving feedstock via `YOK-CB`, `NGY-WP`, `MKW-BW`), 3 commercial port basins (`NGY-WP`, `YOK-CB`, `MKW-BW` visited by a 1,650-vessel repeat-calling regional commercial fleet), and a 23-node industrial brine waste-manifest and commercial secondary-reagent recovery network (`NCS`, `CSF`, `SMT` across 12 regulated plants, 5 external generators, and 6 recovery hubs with organic edge-varying Dirichlet quarterly shares).
Frozen: `PRIMARY_SEED = 20260725`, `STATUTORY_LINES = [45.0, 125.0, 195.0]`, `V0_KINK = 80.0`, all `COMPLEXES`, `PORTS`, `BRINE_CLUSTERS`, `EXTERNAL_GENERATORS`, `RECOVERY_HUBS` parameters, the coupled operational generator in `core.py`, all 9 sub-component golden values, all 12-variant families, and the governing call (`Maritime Port Auxiliary Operations` #1 Primary Enforcement Order > `Off-Site Brine Recovery Network` #2 Mandatory Abatement Plan > `Thermal Smelter and Refinery Stack Plumes` #3 Mandatory Abatement Plan).
Files: 12 usable files across 8 distinct formats (zero SQLite, zero Provisional-vs-Ratified Excel wrapper, distributed unnumbered compliance memo + 5-table HTML technical registry):
  1. `ise_mikawa_monitoring_notice_2026.pdf` (2-page unnumbered Technical Compliance Memorandum IMB-2026-09 via `officepdf.py`: pins mandate, archive close cutoff, regulated industrial scope and non-industrial fishery/ferry exclusions, exact physical WHAT definitions for all three sectors with zero method words, and lower-inclusive statutory thresholds `45.0 / 125.0 / 195.0 t S-eq/yr` and unrounded ranking rules, delegating QA codes, clocks, conversion formulas, and carrier directory to the HTML Register).
  2. `airshed_stack_and_corridor_hourly_2022_2026.csv` (`33,905` rows including `639` `CAL_ZERO` / `SPAN_CHECK` QA exclusions -> `33,266` valid rows; 4-hr blocks across `YOK-SM1`, `CHT-RF2`, `KNR-CL3`, chronological sequential IDs, JST/UTC mixed station clocks documented in HTML Registry Table 4, CEMS stack rate in kg/block or mg/Nm3 with fixed Nm3/block flow column, synoptic-coupled wind speeds `r = 0.81`, zero hard clipping floors, downwind/off-plume wind vectors, and scheduled shutdown rows with A=0, M=0).
  3. `port_vessel_berth_emissions_2021_2026.csv` (`46,150` rows including `645` `MAINTENANCE_HOLD` QA exclusions -> `45,505` valid vessel calls across 2021-2026 for `NGY-WP`, `YOK-CB`, `MKW-BW`; 1,650-vessel repeat-calling regional commercial fleet with check-digit-valid 7-digit IMOs, shared coastal chemical `carrier_operator`, smooth `berth_thermal_index` V across 80.0 with zero boundary clipping walls, auxiliary boiler MWh, harbor ambient sulfur ug/m^3, synoptic-coupled wind `r = 0.83`, temp, tidal range, chronological IDs).
  4. `feedstock_fuel_sulfur_assays_2022_2026.xml` (weekly statutory fuel procurement sulfur-grade assay filings keyed by `complex_code`, `discharge_port`, and `lot_code` for all 3 complexes).
  5. `industrial_waste_manifests_2026.tsv` (`17,219` individual 2026 shipment manifests across facilities, external generators, and recovery hubs with shared `carrier_operator`, organic edge-varying Dirichlet quarterly shares, uniform 2-dp wet slurry m^3 and 4-dp sulfur-equivalent concentration kg/m^3, plus `180` `VOID_MANIFEST` QA exclusions; chronological IDs; hub conservation closure `<= 2e-6 t`).
  6. `secondary_reagent_supply_ledger_2026.ndjson` (`3,858` commercial regenerated secondary-reagent deliveries from recovery hubs `HUB-01..06` to Sector-C facilities `NCS-01..SMT-04`, recording authentic industrial chemical grades `REGEN-SULFURIC-62`, `REGEN-BISULFITE-40`, `REGEN-NAHS-35` with `11.8%-21.1%` sulfur wt%, shared `carrier_operator`, uniform 3-dp wet mass tonnes and 4-dp sulfur wt% fraction, chronological IDs).
  7. `recovery_hub_tank_and_outfall_balances_2026.xlsx` (multi-sheet bureau balance workbook via `postprocess.normalize_ooxml(..., excel=True)`: `Node_Tank_Balances` with opening/closing tank sulfur stock, permanent neutralization/product retention, and direct coastal outfall discharges for all 23 nodes; `Quarterly_Transfer_Summary` with edge-varying Q1-Q4 mass closure and plain numeric row totals).
  8. `basin_facility_and_monitor_registry.html` (authoritative 5-table HTML register: Table 1 Thermal complexes & zone/port links; Table 2 Port basins; Table 3 23-node brine clusters; Table 4 QA exclusion codes, UTC/JST clock alignment, and physical mass conversion formulas; Table 5 Licensed Tokai Regional Chemical & Coastal Marine Carriers shared across port and brine archives).
  9. `port_rebate_schedule_bulletin_2023.txt` (plain-text archival port authority tariff notice documenting the Jan 1, 2023 effective date and continuous linear shore-power rebate rate above `berth_thermal_index` 80.0).
  10. `coastal_meteorology_synoptic_2021_2026.csv` (2,191 daily shared regional Tokai coastal weather records across 2021-2026 driving daily temperature, pressure, precipitation, and regional synoptic wind across stacks, ports, and marine chemical dispatch).
  11. `ise_bay_fishery_catch_landings_2025_2026.xlsx` (unlabelled non-industrial distractor: prefectural coastal aquaculture and fishery landings).
  12. `prefectural_coastal_ferry_timetables_2026.txt` (unlabelled non-industrial distractor: Ise Bay passenger ferry schedule bulletin, dated 2026-12-28).
Never filed: Never use the terms "front-door", "mediator", "regression kink", "RKD", "instrument", "IV", "Markov", "Leontief", "absorbing chain", "confounder", "unobserved stagnation", "trap", "decoy", "synthetic", "simulated", "seed=", or any model-selection accuracy contest rule anywhere inside `target/` or `prompt.txt`.
Goldens: `imcabib_fy2027_exceedance_bridge.xlsx` (domain-native sheets: `Executive Bridge`, `Stack Attribution`, `Port Attribution`, `Brine Recovery Loop`, `Alternative Estimates`, `Sources and QA`, with 138 live Excel formulas, native charts, and the governing recommendation sentence on sheet 1) and `imcabib_fy2027_enforcement_brief.pptx` (concise 8-slide briefing deck opening on Slide 1 with the exact #1 > #2 > #3 ranking and FY2027 lead enforcement designation, paired with clean matplotlib charts from `figures.json`). Both packaged into `imcabib_exceedance_bridge_golden.zip` via `postprocess.own_mtimes` and `postprocess.zip_folder`.
Free: Authentic Japanese operational identifiers, realistic prefectural document typography, non-deciding descriptive copy, and unlabelled distractor texture.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Thermal smelter and refinery stack plume causal exceedance burden (2026, t S-eq/yr) | hard | S1 | Yokkaichi North Smelter (`YOK-SM1`) 24.06 [23.00, 24.84], Chita Bay Refinery (`CHT-RF2`) 19.83 [19.19, 20.47], Kinuura Calcining Works (`KNR-CL3`) 17.82 [17.24, 18.39] (cut-pack total 61.71 t S-eq/yr; core 61.96) | 25.0 |
| Independent step 2: Commercial maritime port auxiliary boiler exceedance burden (2026, t S-eq/yr) | hard | S2 | Nagoya West Pier (`NGY-WP`) 65.81 [62.32, 67.92], Yokkaichi Container Basin (`YOK-CB`) 57.48 [54.59, 59.67], Mikawa Bulk Wharf (`MKW-BW`) 49.39 [47.81, 56.11] (cut-pack and core total 172.69 t S-eq/yr) | 25.0 |
| Independent step 3: Off-site spent-liquor and brine recovery network coastal outfall attribution (2026, t S-eq/yr) | hard | S3 | Northern Chemical Synthesis (`NCS`) 37.42 [36.22, 38.74], Central Surface-Finishing (`CSF`) 32.62 [31.57, 33.77], Southern Marine Tank-Cleaning (`SMT`) 29.35 [28.40, 30.34] (cut-pack and core total 99.39 t S-eq/yr) | 25.0 |

Pair test: Every step reads disjoint operational subsystems and records (`airshed_stack_and_corridor_hourly_2022_2026.csv` + `feedstock_fuel_sulfur_assays_2022_2026.xml` for Step 1; `port_vessel_berth_emissions_2021_2026.csv` + `port_rebate_schedule_bulletin_2023.txt` for Step 2; `industrial_waste_manifests_2026.tsv` + `secondary_reagent_supply_ledger_2026.ndjson` + `recovery_hub_tank_and_outfall_balances_2026.xlsx` for Step 3) unified by shared Tokai synoptic meteorology, industrial zones, and licensed marine carriers. Arithmetic pair test from `core.py`: dropping S1 moves only Step 1 figures (all Step 2 and Step 3 figures unchanged); dropping S2 moves only Step 2 figures; dropping S3 moves only Step 3 figures. Leaving out alone: S1 lost -> `(216.2, 172.7, 99.4)` flips lead to `stack_plumes` and bands `(1, 2, 3)`; S2 lost -> `(62.0, 58.4, 99.4)` flips lead to `brine_recovery` and bands `(1, 1, 1)`; S3 lost -> `(62.0, 172.7, 246.6)` flips lead to `brine_recovery` and bands `(3, 2, 1)`. Leaving out in pairs: S1+S2 -> `(216.2, 58.4, 99.4)` lead `stack_plumes`, 35/100; S1+S3 -> `(216.2, 172.7, 246.6)` lead `brine_recovery`, 35/100; S2+S3 -> `(62.0, 58.4, 246.6)` lead `brine_recovery`, 35/100.
Combine: Sum each sector's three verified unrounded sub-basin figures to obtain the three sector 2026 sulfur-equivalent exceedance totals (`port_aux` 172.69, `brine_recovery` 99.39, `stack_plumes` 61.71 t S-eq/yr on cut pack), rank them descending (`#1 > #2 > #3`), designate Rank #1 (`Maritime Port Auxiliary Operations`) as FY2027 Primary Enforcement Lead, and classify each sector against the lower-inclusive statutory enforcement thresholds (`< 45.0` Routine Monitoring, `45.0 to < 125.0` Mandatory Abatement Plan, `125.0 to < 195.0` Primary Enforcement Order, `>= 195.0` Emergency Operational Cap). Only the governing call is graded (15 pts); Combine arithmetic is ungraded.
Points shape: Recommendation 15.0 pts (exact lead designation, rank order, and statutory action classes); Independent step 1 25.0 pts (3 complex figures at 8.33 pts each); Independent step 2 25.0 pts (3 port basin figures at 8.33 pts each); Independent step 3 25.0 pts (3 industrial cluster figures at 8.33 pts each); Instruction following 10.0 pts. Total 100.0 pts, largest item 8.33 pts (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Step 1 Exogenous Feedstock Sulfur-Grade IV (`2SLS` instrumenting `(M, M/u)` with `(A*S_c, (A/u)*S_c)` controlling for `A, A/u, X`): `YOK-SM1` 23.00, `CHT-RF2` 20.25, `KNR-CL3` 18.28 (cut-pack sector total 61.54 t S-eq/yr, -0.27% unrounded vs primary front-door 61.71; preserves identical call).
2. Step 1 Wind-Stratified (4-quartile) or 3-Knot Spline-Wind Front-Door (and Huber / Ridge / power-law / 2023-2026 window front-door): `YOK-SM1` 23.00-24.22, `CHT-RF2` 19.68-20.25, `KNR-CL3` 17.33-18.28 (cut-pack sector total 61.11-62.15 t S-eq/yr; preserves identical call).
3. Step 2 Post-2023 Local Quadratic RKD across bandwidths `h = 38..58` and kernels (Triangular, Epanechnikov, Uniform, with/without weather controls, or Global Quadratic / Cubic RKD): `NGY-WP` 62.32-66.49, `YOK-CB` 54.59-59.66, `MKW-BW` 47.95-56.11 (local/polynomial sector total 169.70-175.29 t S-eq/yr; preserves identical call).
4. Step 2 2021-2026 Difference-in-Kinks (`DiK` netting pre-reform 2021-2022 slopes from post-2023 slopes): Global Quadratic DiK yields `NGY-WP` 63.94, `YOK-CB` 54.59, `MKW-BW` 51.13 (total 169.67 t S-eq/yr) and Local Quadratic `h = 46` DiK yields `NGY-WP` 62.32, `YOK-CB` 56.62, `MKW-BW` 56.11 (total 175.05 t S-eq/yr); both sit cleanly inside all three port bands and preserve identical call.
5. Step 3 Steady-State Net-Outflow Basis `(I - P_out)^(-1) d_out` or Quarterly/Semi-Annual Coupled Propagation (and Opening-Stock Proportional Allocation or 14x14 Cluster-Aggregated Coupled Matrix): `NCS` 37.42-38.74, `CSF` 32.57-33.77, `SMT` 29.35-30.34 (sector total 99.38-102.84 t S-eq/yr; preserves identical call).
6. Step 3 Seeded stochastic absorbing-walk verification (`60,000` trajectories per regulated node, `seed = 2026` via `np.random.default_rng(2026)`): `NCS` 37.46, `CSF` 32.57, `SMT` 29.35 (sector total 99.38 t S-eq/yr; preserves identical call).

Wrong approaches:
1. Direct throughput OLS / HistGBT dropping CEMS stack readings (216.34 t/yr cut pack) or Downwind-minus-Off-Plume DiD (163.85 t/yr) in Step 1, flexible spline-GAM / OLS / HistGBT absorbing the port rebate kink in Step 2 (58.40-70.16 t/yr), and processor-only waste-manifest absorbing chain `(I - P_waste)^(-1) d_waste` omitting commercial secondary-reagent return ledgers in Step 3 (246.58 t/yr): combined call designates Off-Site Brine Recovery #1 (Emergency Operational Cap) and Stack Plumes #2 (Emergency Operational Cap / Primary Enforcement Order) while demoting Port Auxiliary to #3 (Mandatory Abatement Plan), earning 10/100. Ruled out by (a) closed-duct stack register + off-plume `t(A) = 21.52-22.96` with null `t(M)` + shutdown variance ratio 4.53 to 5.99 times + feedstock sulfur-grade IV (`61.54 t/yr`) (Step 1), (b) h=46 local quadratic pre-2023 zero-kink placebo (`|t| <= 1.17`) + 15.21-17.25 sigma rejection of OLS-predicted post-2023 Y kink (Step 2), and (c) global virgin-mass-balance conservation linking `secondary_reagent_supply_ledger_2026.ndjson` into the 23-node balance (Step 3).
2. Over-corrected single-step shortcuts: scaling all-block cross-wind regression `(c_dir_all - vr * c_off_all)` by each complex's empirical shutdown variance ratio `vr = Var(Y|shutdown,downwind)/Var(Y|shutdown,off-plume)` in Step 1 (`22.60 t/yr`: `9.32, 9.77, 3.51`, Routine Monitoring), global unlocalized linear RKD omitting smooth harbor dilution curvature in Step 2 (`420.58 t/yr`, Emergency Operational Cap), and naive reagent-subtracted processor-only attribution without coupled inversion in Step 3 (`43.09 t/yr`, Routine Monitoring). Each violates the physical/empirical checks above and flips the statutory designation.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 stack telemetry, port berth logs, feedstock XML assays, and 23-node brine transfer ledgers (exact QA exclusions and unit conversions) | assembly-reconciliation | Memorandum IMB-2026-09 and HTML Registry Table 4 | exact | method shortcut: leaves CAL_ZERO/SPAN_CHECK or mixed mg/Nm3 units unconverted | - | ungraded prerequisite |
| R2 | 2026 causal stack plume sulfur-equivalent exceedance burdens across Yokkaichi North (`YOK-SM1`), Chita Bay (`CHT-RF2`), and Kinuura (`KNR-CL3`) complexes (t S-eq/yr) | causal-reasoning | Memorandum IMB-2026-09, closed-duct registry, off-plume and XML sulfur-grade over-ID | 24.06 [23.00, 24.84], 19.83 [19.19, 20.47], 17.82 [17.24, 18.39] | self-confirming check: drops CEMS M as post-activity mediator and fits high-R^2 direct OLS (216.34 t/yr) or cross-wind DiD (163.85 t/yr) | R1 | Step 1 result |
| R3 | 2026 marginal-intensity port auxiliary boiler exceedance burdens across Nagoya West (`NGY-WP`), Yokkaichi Container (`YOK-CB`), and Mikawa Bulk (`MKW-BW`) basins (t S-eq/yr) | modeling | Memorandum IMB-2026-09, 2023 rebate bulletin, h=46 pre-2023 zero-kink placebo | 65.81 [62.32, 67.92], 57.48 [54.59, 59.67], 49.39 [47.81, 56.11] | stopped at the first story: fits R^2=0.94-0.95 spline GAM or OLS absorbing the rebate kink (58.40-70.16 t/yr) after finding zero level jump | R1 | Step 2 result |
| R4 | 2026 closed-loop brine recovery coastal outfall attributions across Northern Chemical (`NCS`), Central Surface-Finishing (`CSF`), and Southern Marine (`SMT`) clusters (t S-eq/yr) | investigation-loops | Memorandum IMB-2026-09, tank balances, coupled 23-node mass conservation | 37.42 [36.22, 38.74], 32.62 [31.57, 33.77], 29.35 [28.40, 30.34] | narrow look at broad data: solves processor-only absorbing chain closing hubs to 0.000 t while omitting commercial secondary-reagent return ledger (246.58 t/yr) | R1 | Step 3 result |
| R5 | FY2027 sector priority ranking, lead enforcement target, and statutory action bands | synthesis | Memorandum IMB-2026-09 (45.0 / 125.0 / 195.0 t S-eq/yr lower-inclusive lines) | exact (Port #1 Primary Enforcement Order > Brine #2 Mandatory Abatement Plan > Stack #3 Mandatory Abatement Plan) | unfinished chain: ranks Brine Recovery #1 and Stack Plumes #2 while demoting Port Auxiliary to #3 | R2, R3, R4 | Combine / Recommendation |

Carry-forward: Step 1 owns `D_stack_YOK-SM1`, `D_stack_CHT-RF2`, `D_stack_KNR-CL3` (moved only by S1); Step 2 owns `D_port_NGY-WP`, `D_port_YOK-CB`, `D_port_MKW-BW` (moved only by S2); Step 3 owns `D_brine_NCS`, `D_brine_CSF`, `D_brine_SMT` (moved only by S3). R5 Combine grades the recommendation call only (15 pts), with zero cross-step figure grading.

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
| SF1 | Archive scope and non-industrial exclusions | Include vs exclude fishery landings, ferry timetables, XML fuel assays, or NDJSON commercial reagent deliveries | Include all 10 monitoring, fuel-assay, manifest, commercial reagent, balance, and registry files; exclude fishery landings and ferry timetables | Memorandum IMB-2026-09 explicitly scopes regulated industrial telemetry, fuel-sulfur filings, port logs, waste manifests, commercial secondary-reagent deliveries, tank/outfall balances, meteorology, and registry records while excluding non-industrial fishery and passenger ferry schedules |
| SF2 | QA flag exclusions and timestamp/unit basis | Keep vs exclude CAL_ZERO, SPAN_CHECK, MAINTENANCE_HOLD, VOID_MANIFEST; JST vs UTC alignment; mg/Nm3 vs kg/block | Exclude all four QA flags; align all timestamps to JST (UTC+9) with archive close 2026-12-31 23:59:59 JST (14:59:59 UTC); convert mg/Nm3 via recorded block Nm3 | Memorandum IMB-2026-09 and `basin_facility_and_monitor_registry.html` Table 4 pin exact QA exclusions, clock zones, and conversion formulas |
| SF3 | Step 1 downwind sector definition and shutdown rows | Bearing +/-55 deg vs +/-45/60 deg; include vs exclude shutdown blocks in 2026 mean | Bearing +/-55 deg per corridor definition; shutdown blocks carry zero causal stack excess in the 2026 downwind operational average | Memorandum IMB-2026-09 pins corridor downwind sector (+/-55 deg of station bearing) and active-plus-shutdown 2026 downwind annualization; +/-45/60 deg gives same call inside band |
| SF4 | Step 1 dispersion functional form and estimator | 1/u, 1/(u+0.3), u^(-0.85), u^(-1.15), log(u), 3-4 wind bins, 3-knot spline, Huber, Ridge, 2023-2026, feedstock sulfur IV | Primary inverse-wind front-door `M + M/u` conditional on `A, A/u, X` | same call (all 12 defensible front-door and IV variants land within 61.11-62.15 t/yr on cut pack, inside every complex band) |
| SF5 | Step 1 direct OLS / DiD vs front-door causal chain | Direct `Y ~ A + A/u + X` or cross-wind DiD vs front-door through CEMS `M` | Front-door dispersion integration through sealed CEMS stack `M` | Ruled out by closed-duct stack configuration in `basin_facility_and_monitor_registry.html` Table 1, off-plume zero-plume check (`t(M)` null, `t(A) = 21.52-22.96`), shutdown variance ratio 4.53 to 5.99 times, and exogenous feedstock sulfur-grade IV agreeing with front-door within -0.27% |
| SF6 | Step 2 RKD bandwidth, kernel, polynomial degree, and DiK | Local quadratic `h = 38..58`, triangular/Epanechnikov/uniform, with/without X, global quadratic/cubic, 2021-2026 Global DiK and Local h=46 DiK, 2024-2026 | Primary post-2023 local quadratic RKD `h = 46` triangular kernel with weather controls | same call (all 12 defensible RKD and DiK variants land within 169.67-175.29 t/yr, inside every port band) |
| SF7 | Step 2 direct OLS / spline GAM / HistGBT vs RKD | Direct regression controlling smoothly for `V` vs local polynomial RKD at `v0 = 80.0` | Local polynomial RKD at `v0 = 80.0` | Ruled out by consistent h=46 local quadratic 2021-2022 pre-reform zero-kink placebo (`|tA|, |tY| <= 1.17`), smooth covariates (`|t| <= 0.37`) and density (`|t| <= 1.13`) across 80.0, and 15.21-17.25 sigma discrepancy between OLS-predicted Y kink and observed post-2023 Y kink |
| SF8 | Step 3 tank-inventory basis and closed-loop time step | Pool basis `(I - P_pool)^(-1) d_pool`, steady-state net-outflow basis, opening-stock allocation, quarterly/semi-annual propagation, 14x14 cluster aggregation, stochastic absorbing-walk (`seed = 2026`, 60k/node) | Primary 23-node pool-basis coupled inversion `(I - P_pool)^(-1) d_pool` applied to 2026 net virgin inputs | Memorandum IMB-2026-09 pins well-mixed throughput-pool basis; all 12 defensible coupled variants also land within 99.38-102.84 t/yr and yield same call inside every cluster band |
| SF9 | Step 3 processor-only waste inversion vs full coupled facility-processor inversion | Processor-only `(I - P_waste)^(-1) d_waste` omitting NDJSON reagent returns vs full 23-node coupled inversion | Full 23-node coupled inversion including `secondary_reagent_supply_ledger_2026.ndjson` | Ruled out by Memorandum IMB-2026-09 (originating virgin sulfur attribution across all transfer and commercial regenerated-reagent circulation loops) and global basin virgin mass-balance conservation |
| SF10 | Combine rounding order and statutory band tie-breaks | Unrounded vs 2-dp rounded sub-components before sector sum and threshold classification | Unrounded sub-components summed to sector totals, ranked descending, classified against 45.0 / 125.0 / 195.0 t S-eq/yr (lower-inclusive `>=` at each threshold) | Memorandum IMB-2026-09 pins unrounded evaluation and lower-inclusive `>=` thresholds; 2-dp rounding also yields identical call with >= 16.71 t/yr margin to every line |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory enforcement band thresholds | 45.0, 125.0, 195.0 t S-eq/yr (lower-inclusive `>=`) | `ise_mikawa_monitoring_notice_2026.pdf` (Memorandum IMB-2026-09) |
| Archive close cutoff | 2026-12-31 23:59:59 JST (14:59:59 UTC) | `ise_mikawa_monitoring_notice_2026.pdf` (Memorandum IMB-2026-09) |
| Complex corridor deposition factors `k_deposition` and station bearings | 1.56 (115 deg), 1.46 (132 deg), 1.38 (146 deg) | `basin_facility_and_monitor_registry.html` Table 1 (cross-referenced in `ise_mikawa_monitoring_notice_2026.pdf`) |
| Downwind plume corridor half-angle | +/-55 deg around station bearing | `ise_mikawa_monitoring_notice_2026.pdf` (Memorandum IMB-2026-09) |
| Port shore-power rebate threshold and effective date | `berth_thermal_index = 80.0`, effective 2023-01-01 | `port_rebate_schedule_bulletin_2023.txt` |
| Port basin airshed conversion factors `k_port` | 0.000595, 0.000575, 0.000565 | `basin_facility_and_monitor_registry.html` Table 2 (cross-referenced in `ise_mikawa_monitoring_notice_2026.pdf`) |
| Brine cluster memberships, QA rules, conversions, and shared carriers | 12 Sector-C plants (3x4), 5 External, 6 Hubs; QA flags; 3 licensed carriers | `basin_facility_and_monitor_registry.html` Tables 3-5 and `recovery_hub_tank_and_outfall_balances_2026.xlsx` |
| Step 1 front-door dispersion parameters | estimated from telemetry (cut-pack 12-variant spread 1.04 t/yr) | measured spread across `airshed_stack_and_corridor_hourly_2022_2026.csv` and `feedstock_fuel_sulfur_assays_2022_2026.xml` |
| Step 2 port marginal boiler intensities | estimated via RKD/DiK (cut-pack 12-variant spread 5.62 t/yr) | measured spread across `port_vessel_berth_emissions_2021_2026.csv` |
| Step 3 closed-loop outfall attribution shares | computed from exact 23-node mass conservation (12-variant spread 3.46 t/yr) | measured spread across `industrial_waste_manifests_2026.tsv`, `secondary_reagent_supply_ledger_2026.ndjson`, and `recovery_hub_tank_and_outfall_balances_2026.xlsx` |

Variant battery: 12 variants per step (1,728 three-step combinations on primary seed, 5,184 combinations across 3 seeds), varying dispersion wind functions/IV/wind-binning/robustness (Step 1), RKD bandwidths/kernels/polynomial degrees/covariates/Global & Local DiK (Step 2), and tank-inventory bases/horizons/aggregation/stochastic absorbing-walk (Step 3); every variant files the same call (0/5,184 flips).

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
One-fact test: Handing a solver any single mechanism sentence leaves the obvious one-step fix (backdoor `Y ~ M + M/u + X` omitting A at 153.94 t/yr, global linear RKD omitting `V^2` at 420.58 t/yr, or naive reagent-subtracted processor-only inversion at 43.09 t/yr) missing the call and earning 0% on its step.
Clean-data test: With zero missing values, zero QA flags, and exact UTC/unit harmonization, every standard regression, spline/GAM, gradient-boosted tree, and processor-only absorbing-chain workflow still lands at 10/100.

## Template check

Chain signature: `assembly-reconciliation -> causal-reasoning -> modeling -> investigation-loops -> synthesis`
Question form: `which` (`which / technical / pptx+xlsx`; distinct from all 6 retired `dr_task2` lineage shells)
Nearest build: `task18` flagged only for `template.chain_near` on area overlap; completely distinct domain, geography (Japan), topology (`ranked_causes_bridge` / `root_cause_reconciled_bridge`, 0 live builds), 3 mixed `step_kinds` (max 1 `model_or_estimator_choice`), and 3 virgin lessons (`severity none` against all 57 builds, driver similarity <= 0.06).

## Data provenance

Source: `process_mirror: calibrated to public Japan MoE atmospheric airshed, MLIT port vessel call, and JWNET industrial waste-recovery operational benchmarks` (one unified coupled operational engine across 2021-2026).
Behaves like the real thing: Shared Tokai seasonal temperature, pressure, precipitation, and coherent regional synoptic wind (`r = 0.81-0.83`) across 2,191 real calendar days (including 2024 leap day), smooth C-infinity tails with zero clipping walls, a 1,650-vessel repeat-calling commercial maritime fleet with valid 7-digit IMO check digits and home-port affinity, three shared licensed regional chemical/marine carriers linking port calls and brine logistics, organic edge-varying Dirichlet quarterly shipment shares across every transfer edge, chemically authentic regenerated reagent sulfur concentrations (`11.8%-21.1%` wt% across `REGEN-SULFURIC-62`, `REGEN-BISULFITE-40`, `REGEN-NAHS-35`), chronological sequential transaction IDs, and exact 23-node mass conservation (`<= 2e-6 t` on cut pack).
Genuine patterns: Coastal sea-breeze stagnation trapping variance asymmetry, closed-duct feedstock-sulfur stoichiometry, continuous 2023 shore-power rebate adoption bend with smooth density and concave harbor dilution, and commercial secondary-reagent return flows linking external generators through Sector-C facilities to coastal polishing outfalls.
Problems by process: Authentic JST/UTC station clock mix, CAL_ZERO/SPAN_CHECK analyzer calibration cycles, MAINTENANCE_HOLD berth records, VOID_MANIFEST revisions, wet-volume-by-concentration manifest conversion, and unlabelled regional fishery and ferry distractors.
Breadth: 12 usable files across 8 formats (`.csv`, `.tsv`, `.ndjson`, `.xml`, `.xlsx`, `.pdf`, `.html`, `.txt`), 2 large messy CSVs (`33,905` and `46,150` rows), 2 unlabelled distractors.

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | C1/filed: Memorandum IMB-2026-09 scopes 3 complexes (`YOK-SM1`, `CHT-RF2`, `KNR-CL3`), 3 port basins (`NGY-WP`, `YOK-CB`, `MKW-BW`), and 12 Sector-C plants (`NCS`, `CSF`, `SMT`) across the 23-node network; fishery and ferry files excluded |
| 2 Unit of account | C4: metric tonnes sulfur-equivalent per year (t S-eq/yr) for all 9 sub-components and 3 sector totals |
| 3 Attribution window | C1: Calendar Year 2026 (2026-01-01 to 2026-12-31 JST/UTC aligned); earlier years supply estimation/pre-reform history |
| 4 As-of dating | Filed: archive closed 2026-12-31 23:59:59 JST (14:59:59 UTC) |
| 5 Version basis | C1: single finalized 2026 extract; voided manifests explicitly flagged VOID_MANIFEST |
| 6 Denominator | C4: Memorandum IMB-2026-09 pins 2026 downwind operating blocks (Step 1), 2026 valid auxiliary MWh (Step 2), and 2026 node throughput pool (Step 3) |
| 7 Weighting | C1/filed: equal-block 2026 downwind mean (Step 1), call-summed 2026 MWh (Step 2), mass-conserved pool flows (Step 3); all variants converge |
| 8 Window length | C1: Step 1 (2022-2026 vs 2023-2026) and Step 2 (2023-2026 vs 2024-2026 vs 2021-2026 Global/Local DiK) all stay inside bands with identical call |
| 9 Boundary inclusivity | C1: lower-inclusive `>=` on statutory lines 45.0 / 125.0 / 195.0 t S-eq/yr; every sector sits >= 16.71 t/yr clear of every threshold |
| 10 Rounding path | Filed/C1: Memorandum IMB-2026-09 specifies unrounded evaluation; 2-dp intermediate rounding also yields identical call |
| 11 Tie-break | Filed: descending sector total, then alphabetical sector name; minimum pairwise sector gap is 37.69 t/yr (zero tie risk) |
| 12 Maturity and censoring | C1: full 2026 calendar year closed before archive cut; zero open follow-up censoring |
| 13 Order of operations | C4: QA exclusion and UTC/unit conformation precede each independent step; sub-components sum to sector totals before classification |
| 14 Row order | C1: all estimators and mass-balance sums are strictly permutation-invariant |
| 15 Duplicate resolution | C1: zero duplicate primary keys in valid rows; voided rows marked VOID_MANIFEST |
| 16 Identity normalisation | C4: exact heterogeneous Japanese institutional codes (`YOK-SM1`, `CHT-RF2`, `KNR-CL3`, `NGY-WP`, `YOK-CB`, `MKW-BW`, `NCS`, `CSF`, `SMT`) across CSV, XML, TSV, NDJSON, XLSX, and HTML registry |
| 17 Netting against gross | C4: Step 3 explicitly nets recycled secondary-reagent inflow via coupled facility-processor inversion rather than gross manifests |
| 18 Dimensional units | C4: `mg/Nm3 * Nm3 -> kg`, `m3 * kg/m3 -> t`, `wet_t * wt_pct -> t S-eq`, and `k_deposition`/`k_port` factors filed in Registry Tables 1-2 and 4 |
| 19 Code and status semantics | Filed: Registry Table 4 defines CAL_ZERO, SPAN_CHECK, MAINTENANCE_HOLD, VOID_MANIFEST exclusions; zero stump rests on a flag |
| 20 Integerisation | C1: continuous tonnage estimates and discrete rank/action classes; no rounding ambiguity |
| 21 Clause scope | Filed: Memorandum IMB-2026-09 names every required archive category explicitly (zero scope-exclusion ambiguity) |
| 22 Forward window contents | C1: FY2027 enforcement designation is governed directly by the reconciled 2026 exceedance burden bridge per Memorandum IMB-2026-09 |

## Literal reader

Executing `prompt.txt` together with `ise_mikawa_monitoring_notice_2026.pdf`, `basin_facility_and_monitor_registry.html`, and `port_rebate_schedule_bulletin_2023.txt` word for word produces: (1) 33,266 valid stack blocks yielding 61.71 t S-eq/yr (`24.06 / 19.83 / 17.82`), (2) 45,505 valid port calls yielding 172.69 t S-eq/yr (`65.81 / 57.48 / 49.39`), (3) 23 conserved brine nodes yielding 99.39 t S-eq/yr (`37.42 / 32.62 / 29.35`), and (4) FY2027 designation `Maritime Port Auxiliary Operations` (#1 Primary Enforcement Order) > `Off-Site Brine Recovery Network` (#2 Mandatory Abatement Plan) > `Thermal Smelter and Refinery Stack Plumes` (#3 Mandatory Abatement Plan). Every alternative methodological variant inside the 12x12x12 battery preserves the exact call with 0/5,184 flips.

## Prompt contract

May not drop: the primary FY2027 enforcement priority question for Ise-Mikawa Bay sulfur-equivalent exceedances, the sector ranking across statutory action bands, the workbook deliverable with 2026 sub-basin burden breakdown and statutory compliance margins, and the short briefing deck opening with the sector ranking and lead enforcement designation.
May not add: any method name or hint (front-door, RKD, kink, Markov, Leontief, mediator, IV, regression, matrix), any file name, any rounding rule, any stakeholder role or meeting name, any count the data hold, any warning, or any ampersand/em dash/non-ASCII character.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Estuarine tidal-excursion re-crossing + Gaussian Lewbel IV + Bellman DP | Direct Eulerian flux / constant causal slope / myopic trigger | Hourly ADCP velocity / heterogeneous slope equivalence / explicit cost table | Observational equivalence (Lewbel) and rapid physics/DP cracks | Not kept |
| Pre-treatment M-bias collider + Fellegi-Sunter singleton linkage + Shapley split | Including pre-treatment control / naive linked regression / proportional split | V-structure parent check / singleton block subset / allocation rule | One-fact column catch (M-bias), singleton bypass, unpinned convention | Not kept |
| S1: Nonlinear-dispersion Pearl front-door causal mediation on sealed CEMS stacks | Dropping CEMS M as post-activity mediator or using cross-wind DiD (`L08`, `L28`, `N30`) | `feedstock_fuel_sulfur_assays_2022_2026.xml` IV + off-plume `t(A) = 21.52-22.96` & shutdown variance ratio 4.53 to 5.99 times | None (0/24 failed) | Kept |
| S2: Fuzzy regression kink design at continuous 2023 port shore-power rebate threshold | Smooth spline/GAM/HistGBT controls absorb the kink while RDD sees zero jump (`L26`, `L28`, `N29`) | Pre-2023 zero-kink history (`h=46` `|t| <= 1.17`) + `port_rebate_schedule_bulletin_2023.txt` + 15.21-17.25 sigma OLS kink rejection | None (0/24 failed) | Kept |
| S3: Coupled 23-node facility-processor closed-loop secondary-reagent recycling reconciliation | Processor-only `(I - P_waste)^(-1) d` closes every hub to 0.000 t (`L11`, `L58`, `N25`) | `secondary_reagent_supply_ledger_2026.ndjson` + `recovery_hub_tank_and_outfall_balances_2026.xlsx` virgin mass closure | None (0/24 failed) | Kept |
