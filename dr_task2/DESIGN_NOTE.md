# dr_task2 Architecture 9 (v9) - Design Note

## Stump core

World: Vlaamse Industriele Emissie- en Saneringsraad (`VIESR`), the regional industrial environmental compliance and enforcement authority overseeing **one unified coupled operational universe of 14 permitted industrial chemical, metallurgical, and hazardous-waste facilities (`FAC-01` through `FAC-14`)** along both banks of the **Antwerp-Beveren-Gent-Zelzate Industrial Corridor (Flanders, Belgium; currency EUR; vertical datum m TAW)**. All 14 facilities share exact facility identifiers, Lambert-72 spatial coordinates, industrial clusters, scheduled annual maintenance turnaround calendars (9-15 days per facility), shift schedules, venting regimes, operating steam loads (bounded <= 99% nameplate capacity), and regional 2026 Flemish meteorology (4 regional 10-minute met masts measuring wind vectors, ambient temperature, and storm rainfall). Under Flemish VLAREM-II and EU IED enforcement rules filed in VIESR operational compliance correspondence (`viesr_permit_compliance_memos_2026.txt` and `viesr_enforcement_counsel_thread_2026.eml`) and `viesr_facility_permit_register.html`, a facility enters **2027 Mandatory Continuous Containment Orders (MCCO)** if and only if it breaches one or more of **three physically incommensurable statutory compliance gates** (logical OR, zero cross-pathway additive summing, zero option/tier cost table):

- **Gate 1 (Ambient Perimeter Acute Vapor Attribution, `reconciliation_or_entity_linkage`, ZERO regression/MLE):** Reconciled 2026 count of acute perimeter `H2S`/`VOC` exceedance episodes attributed to each facility (`events/yr >= Cap1_i`, where `Cap1_i = 24` on `FAC-11` and `26` on the remaining 13 facilities).
- **Gate 2 (Active Chemical-Handling Yard Stormwater Containment, `definition_or_measurement_judgment`, ZERO regression/MLE):** Hydrologically routed percentage of each facility's regulated active chemical-handling yard draining to uncontrolled canal culverts rather than lined retention inlets (`uncontained_chem_yard_pct >= 15.0%`).
- **Gate 3 (Continuous Multi-Analyte Process Compliance, `model_or_estimator_choice`, SOLE statistical model step, MAX 1):** Percentage of 2026 operating shifts exceeding the `99%` chi-square boundary (`chi2_{5, 0.99} = 15.086`) of the facility's normal load-and-temperature-conditioned chemical operating manifold (`off_regime_shift_pct >= 10.0%`).

Unobserved part: (S1) true curved 2D atmospheric advection origin of each unattributed acute perimeter vapor exceedance logged across 18 public VMM monitoring stations during smooth lateral (`68-124 deg`, 20-26 min veering) nocturnal Scheldt estuarine sea-breeze fronts; (S2) true overland-flow topographic catchment boundary across each facility's irregular geodetic RTK/LiDAR yard elevation survey under gently curved polder differential subsidence divides across 6 distinct yard orientations and shallow asphalt rutting micro-depressions; (S3) true load-and-temperature-conditioned normal stoichiometric operating manifold and residual covariance across EU IED physical-scale CEMS analytes masked by high-leverage off-stoichiometric scrubber-bypass shifts overlapping smoothly with normal high-load runs.

Instruments: (S1) `ambient_perimeter_exceedances_2026.csv` (18 VMM monitoring stations, including sequential two-station plume crossings) reconciled with `flanders_met_10min_2026.csv` (4 regional 10-minute wind/temperature/rainfall masts with continuous inter-mast noise, bg/ev SD ratio `1.23x`) and `facility_operations_daily_2026.tsv` (turnaround shutdown calendar and daily mean load) plus `viesr_facility_permit_register.html`; (S2) `facility_site_lidar_dem_2026.tsv` (8,844 irregular geodetic RTK/LiDAR elevation points across all 14 facilities in `m TAW`) paired with `site_stormwater_culverts_2026.ndjson` (drain inlet coordinates, 14 distinct active chemical-handling footprints, and 6 yard orientations) and verified against `facility_storm_sump_logs_2026.csv` + `flanders_met_10min_2026.csv` regional rainstorms with facility-specific paving runoff coefficients (`0.78-0.91`); (S3) `facility_multiparameter_cems_2026.csv` (10,915 operating shifts carrying shift-level `steam_load_pct <= 98.0%` and 5 co-emitted EU IED physical-scale analytes `so2_mg_nm3`, `nox_mg_nm3`, `co_mg_nm3`, `hcl_mg_nm3`, `toc_mg_nm3`) paired with regional ambient temperature (`flanders_met_10min_2026.csv`) and daily turnaround/load summaries (`facility_operations_daily_2026.tsv`).

Referee: Non-target physical consistency composite error (computed directly from the data arrays with zero target observation and zero model-selection contest): (1) Step 1 sequential two-station plume-pair disagreement rate plus documented turnaround violation rate (`golden = 8.5% + 0.0%` vs `lag-0 = 95.8% + 4.04%`, `fixed -30m = 83.1%`); (2) Step 2 storm-event total retention-sump catchment relative RMSE across 34 Flemish rainstorms (`golden = 3.5%` vs `Voronoi = 15.7%`, `Planar = 15.5%`, `Raw D8 = 14.6%`); (3) Step 3 clean low-load (`<76%` load) stoichiometric core log-determinant and covariance discrepancy (`golden = 0.149` vs `OLS+Mah = 0.412`, `OLS+MCD = 0.419`, `IRLS+MCD = 0.358`, `Raw MCD = 0.798`). Composite falsification error: golden `0.0893` vs rivals `0.465-0.647` (`5.2x-7.2x` separation).

Strongest standard route: Cleans all QA flags, interpolates single-mast met dropouts, harmonizes CET/UTC, excludes dredging/lock distractors, then runs EPA/VMM lag-0 straight-line upwind-cone attribution (`14, 11, 35` on `FAC-02, FAC-09, FAC-11`), global planar yard slope (`11.85%, 11.85%, 38.07%` on `FAC-04, FAC-10, FAC-06`), and coordinate-wise robust Tukey-Biweight IRLS + Fast-MCD (`2.19%, 9.88%, 4.98%` on `FAC-01, FAC-07, FAC-13`), certifying the wrong MCCO roster and earning `18/100`.

Said out loud:
- S1 (`who`): Ambient acute perimeter exceedances advect along curved rotating Scheldt estuarine sea-breeze trajectories rather than arrival-time straight-line wind vectors; one-step fix (fixed `-30 min` lag wind) still lands inside the post-frontal breeze (`13, 14, 35`, `0%` Step 1, wrong call).
- S2 (`unit`): Subsided industrial yard paving crowns and shallow micro-depressions reroute active chemical-handling stormwater runoff away from the nearest drainage inlet; one-step fix (raw unconditioned D8 without Priority-Flood) traps cells in shallow rutting puddles (`12.59%, 16.15%, 29.04%`, `0%` Step 2, wrong call).
- S3 (`what`): High-load off-stoichiometric chemical bypass shifts exert joint multivariate leverage and covariance masking that defeat classical, OLS-residual, and coordinate-wise robust anomaly screens; one-step fix (OLS residuals + Fast-MCD) stays masked (`1.6%, 3.9%`, `33%` Step 3, wrong call).

Worth: S1 dropped alone moves `FAC-02` by `25` events (`8.3x` family spread `3.0`); S2 dropped alone moves `FAC-04` by `17.2%` (`10.1x` family spread `1.70%`); S3 dropped alone moves `FAC-01` by `21.8%` (`179x` family spread `0.122%`).

Regimes: All 14 facilities share one unified coupled operational universe; 6 breaching facilities (`FAC-01`, `FAC-02`, `FAC-04`, `FAC-07`, `FAC-09`, `FAC-10`) breach 1 independent statutory gate each (2 per gate), 3 compliant false-positive guards (`FAC-11`, `FAC-06`, `FAC-13`) flip into False Positive breaches under over-corrections or shortcuts, and 5 additional compliant facilities carry realistic varying margins across all three pathways.

Earns: Golden `100/100`; Step 1, 2, or 3 lost alone `60/100`; any two hard steps lost (`S1+S2`, `S1+S3`, `S2+S3`) `35/100`; any single stump fixed alone on reflex `35/100`; reflex `10/100`; rigorous standard `18/100`; cutoff `10/100`; generous `18/100`; hedge `10/100`.

Sharp:
- **S1 (`who`, `reconciliation_or_entity_linkage`):** Nearest-facility and standard EPA/VMM arrival-time lag-0 straight-line upwind-cone attribution achieve a `99.6%` real-facility hit rate across the two-bank Antwerp-Ghent industrial corridor (zero empty-water alarm), yet misattribute rotating nocturnal Scheldt sea-breeze plumes (`mean = 104.1 deg`, `max = 123.8 deg`, `0` boomerangs, smooth 20-26 min veering) onto opposite-bank facilities (`FAC-02` Kallo `14` vs golden `39`, `FAC-09` Rieme `11` vs golden `39`, compliant `FAC-11` Hemiksem falsely flagged at `35` vs golden `15`). Even once told wind shifts during transit, fixed `-30 min` lag straight-line wind still lands inside the post-frontal breeze (`FAC-02 = 13`, `FAC-09 = 14`, `FAC-11 = 35`, `0%` Step 1); only full 2D Lagrangian backward advection integration across the 4-mast wind field closes sequential two-station crossings (`8.5%` vs `95.8%`) and turnaround outages (`0.0%` vs `4.04%`), with `0` flips across 12 numerical integrators and spatial interpolators.
- **S2 (`unit`, `definition_or_measurement_judgment`):** Euclidean nearest-drain Voronoi and global planar-slope yard grading look clean across all 14 diverse industrial parcels (6 orientations, 14 distinct active chemical-handling polygons, paving-class `c_runoff` in `0.78-0.91`) while missing gently curved `28-30 cm` polder differential subsidence divides (`FAC-04` Doel `11.85%` vs golden `29.04%`, `FAC-10` Sint-Kruis-Winkel `11.85%` vs golden `25.33%`, compliant `FAC-06` Langerbrugge falsely flagged at `38.07-38.81%` vs golden `5.04%`). Storm-sump volume ratios fail as a shortcut (`FAC-04 34.3%`, `FAC-10 31.7%`, `FAC-06 15.2%` false positive) because retention sumps mix admin roofs and access roads with chemical pads. Even once told to route surface topography, naive raw D8 without Priority-Flood/Planchon-Darboux depression-overflow gets trapped in `6-9 cm` asphalt wheel-rut puddles (`FAC-04 12.59%`, `FAC-10 16.15%`, `FAC-06 29.04%`, `0%` Step 2); all 12 conditioned hydrological variants (`TIN/Cubic/RBF/IDW` x `Priority-Flood/Planchon-Darboux/Breaching` x `D8/D4/MFD`) agree within `1.19-2.69%` and produce `0` flips.
- **S3 (`what`, `model_or_estimator_choice`):** Shift steam loads stay strictly bounded (`<= 98.00%`) with smooth unimodal normal/anomalous high-load overlap (`FAC-01` purity `62.9%/67.8%/70.4%` and `FAC-07` purity `59.4%/62.3%/55.6%` above `85%/90%/95%` load, zero load cliff) and authentic EU IED CEMS physical ranges (`SO2 71.2`, `NOx 155.9`, `CO 38.5`, `HCl 6.5`, `TOC 9.0 mg/Nm3`). Univariate Z-scores (`1.1-2.0%`), raw Classical Mahalanobis (`0.9-1.9%`), OLS + Classical Mahalanobis (`1.2-1.4%`), standardized PCA reconstruction error (`2.6%`), OLS residuals + Fast-MCD (`1.6-3.9%`, one-fact shortcut), and coordinate-wise robust Tukey-Biweight IRLS + Fast-MCD (`2.2-9.9%`, rigorous standard) are all masked by high-leverage multi-pollutant off-stoichiometric bypasses (`FAC-01` golden `23.02%`, `FAC-07` golden `19.00%`), while unconditional Fast-MCD (`22.6%`) and Joint GMM2 (`23.7%`) falsely flag compliant `FAC-13` Kieldrecht's bounded lawful winter peak-production campaign (`85-98%` load, golden `4.85% < 10.0%`), and OLS-residual GMM2 splits normal day/night shift modes (`FAC-01 45.2%`, `FAC-07 23.0%`). All 12 high-breakdown joint multivariate regression variants (`MLTS`, `Joint-MCD`, `Multivariate S`, `Multivariate MM`, finite-sample Hotelling `F`, quadratic load check) agree within `0.12-0.50%` and produce `0` flips.

Primary seed (`20260919`, verified `CORE PASS level 5` across 5/5 consecutive seeds `20260919..20260923`, identical 6-facility MCCO roster `FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10` on all 5 seeds, `max_turn = 122.5-127.4 deg`, `sd_ratio = 1.23x-1.29x`, `boomerangs = 0` on all 5 seeds):

```text
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| FAC-01_beveren_anom | 10 | 23.02 | 0.122 | 1.218 | 1.096 | 2.192 | S3 |
| FAC-02_kallo_plume | 26 | 39 | 3 | 14 | 14 | 14 | S1 |
| FAC-04_doel_uncontained | 15 | 29.04 | 1.7 | 11.85 | 11.85 | 11.85 | S2 |
| FAC-06_langer_uncontained | 15 | 5.037 | 2.69 | 38.81 | 38.81 | 38.07 | forced |
| FAC-07_evergem_anom | 10 | 19 | 0.5 | 1.375 | 2 | 9.875 | forced |
| FAC-09_rieme_plume | 26 | 39 | 2 | 11 | 20 | 11 | forced |
| FAC-10_skw_uncontained | 15 | 25.33 | 1.19 | 11.85 | 11.85 | 11.85 | forced |
| FAC-11_hemiksem_plume | 24 | 15 | 1 | 35 | 40 | 35 | forced |
| FAC-13_kieldrecht_anom | 10 | 4.854 | 0.364 | 2.913 | 0.1214 | 4.976 | forced |

| Run route | Call | FAC-01_beveren_anom | FAC-02_kallo_plume | FAC-04_doel_uncontained | FAC-06_langer_uncontained | FAC-07_evergem_anom | FAC-09_rieme_plume | FAC-10_skw_uncontained | FAC-11_hemiksem_plume | FAC-13_kieldrecht_anom |
|---|---|---|---|---|---|---|---|---|---|---|
| cutoff | wrong | 0.8526 | 2 | 12.59 | 29.04 | 1.875 | 3 | 16.15 | 2 | 2.184 |
| generous | wrong | 19.85 | 26 | 39.85 | 58.81 | 18.5 | 21 | 39.56 | 43 | 22.57 |
| hedge | wrong | 1.035 | 14 | 11.85 | 38.44 | 1.625 | 15.5 | 11.85 | 37.5 | 2.549 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_FAC02 | step1 | 39 | 35 to 41 | flips | - | - | lost |
| F2_FAC09 | step1 | 39 | 36.25 to 40.75 | flips | - | - | lost |
| F3_FAC11 | step1 | 15 | 14.75 to 16.25 | flips | - | - | lost |
| F4_FAC04 | step2 | 29.04 | 28.24 to 31.23 | - | flips | - | lost |
| F5_FAC10 | step2 | 25.33 | 24.3 to 26.97 | - | flips | - | lost |
| F6_FAC06 | step2 | 5.037 | 4.318 to 8.409 | - | flips | - | lost |
| F7_FAC01 | step3 | 23.02 | 22.87 to 23.05 | - | - | flips | lost |
| F8_FAC07 | step3 | 19 | 18.88 to 19.62 | - | - | flips | lost |
| F9_FAC13 | step3 | 4.854 | 4.612 to 5.34 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 60 |
| step2 lost alone | wrong | 60 |
| step3 lost alone | wrong | 60 |
| step1 and step2 lost | wrong | 35 |
| step1 and step3 lost | wrong | 35 |
| step2 and step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 18 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 18 |
| hedge run route | wrong | 10 |

CORE PASS level 5  dr_task2 v9 (Antwerp-Ghent VIESR 2027 MCCO Certification)
```

## Build brief

World: Vlaamse Industriele Emissie- en Saneringsraad (`VIESR`), the regional industrial environmental compliance and enforcement authority for the **Antwerp-Beveren-Gent-Zelzate Industrial Corridor (Flanders, Belgium; currency EUR; vertical datum m TAW)**. Chief Environmental Compliance Auditor **Bram Vermeulen**, Enforcement Counsel **Lotte Peeters**, Hydrometry & Geomatics Lead **Koenraad Bogaert**, and Process Telemetry Inspector **Katrien Goossens** oversee 14 permitted industrial chemical, metallurgical, and hazardous-waste facilities (`FAC-01` Beveren Chlor-Alkali Works, `FAC-02` Kallo Fluoropolymer Park, `FAC-03` Zwijndrecht Solvent Terminal, `FAC-04` Doel Sulfuric Acid Works, `FAC-05` Zelzate Tar & Carbon Works, `FAC-06` Langerbrugge Waste Incinerator, `FAC-07` Evergem Metal-Finishing Works, `FAC-08` Desteldonk Resin Complex, `FAC-09` Rieme Petrochemical Basin, `FAC-10` Sint-Kruis-Winkel Gypsum Depot, `FAC-11` Hemiksem Specialty Amines, `FAC-12` Puurs-Sint-Amands Chemical Hub, `FAC-13` Kieldrecht Tank-Cleaning Depot, `FAC-14` Wachtebeke Slag & Ash Cell).

Files (`12` usable files across `7` distinct formats: `csv`, `eml`, `html`, `ndjson`, `tsv`, `txt`, `xlsx`; zero Policy PDF, zero JSON ceiling tier table, zero SQLite wrapper):
1. `viesr_permit_compliance_memos_2026.txt`: VIESR operational compliance correspondence memo (`Ref. VIESR-2026-M19`) pinning archive close (`2026-12-31 23:59:59 CET` / `22:59:59 UTC`), statutory definitions of the three physically incommensurable VLAREM-II / EU IED compliance pathways (annual attributed acute perimeter vapor episodes, uncontained active chemical-handling yard fraction, and off-regime multivariate CEMS shift share exceeding the `99%` chi-square normal-regime boundary), inclusive breach test (`>=`), exclusion of port dredging and navigation-lock records, and logical-OR MCCO certification rule (zero method hints and zero model-selection contest rules).
2. `viesr_enforcement_counsel_thread_2026.eml`: RFC-822 operational email thread between Bram Vermeulen, Lotte Peeters, Koenraad Bogaert, and Katrien Goossens clarifying secondary-station sequential plume deduplication (1 episode per multi-station plume traversal), active chemical-handling vs non-chemical admin/parking zone scoping under VLAREM-II containment law, turnaround-window shift exclusions, and archive cut-off conventions.
3. `viesr_facility_permit_register.html`: Authoritative VIESR HTML Facility & Asset Register: Table 1 (14 permitted facilities, Lambert-72 coordinates in km, industrial cluster, permit class `VLAREM_CLASS_1A` / `VLAREM_CLASS_1B`, statutory ceilings `Cap1 = 24-26`, `Cap2 = 15.0%`, `Cap3 = 10.0%`), Table 2 (18 public VMM ambient perimeter stations and 4 regional meteorological masts with coordinates), Table 3 (each facility's distinct parcel dimensions `Lx`, `Ly`, yard orientation, distinct active chemical-handling polygon bounds, and paving-class runoff coefficient `c_runoff` in `0.78-0.91`), Table 4 (QA flag legend `MAINT_TURNAROUND`, `CAL_SPAN`, `TELEM_DROP`, `AUDIT_HOLD`).
4. `flanders_met_10min_2026.csv`: Large messy primary meteorological archive (`210,240` rows across 4 regional met masts x 365 days at 10-minute resolution: `mast_id`, `ts_cet`, `wind_speed_m_s`, `wind_dir_from_deg`, `ambient_temp_c`, `rain_mm_10m`, `qa_flag`), including ~0.9% single-mast telemetry dropouts (`TELEM_DROP`), continuous realistic inter-mast noise (`bg/ev SD ratio 1.23x`), CET/CEST wall-clock formatting, and realistic ~2% optional-remark missingness.
5. `ambient_perimeter_exceedances_2026.csv`: Acute perimeter `H2S`/`VOC` exceedance log across 18 public VMM stations (`294` valid station arrivals covering `223` primary corridor episodes plus `71` corroborating sequential two-station crossings, plus `16` `CAL_SPAN` calibration checks = `310` rows total).
6. `facility_site_lidar_dem_2026.tsv`: Irregular geodetic RTK/LiDAR site yard elevation survey across all 14 facilities (`8,844` non-round survey points, 560-700 points per facility: `facility_id`, `survey_pt_id`, `x_m`, `y_m`, `elev_m_taw`, `zone_class`, `survey_date`, `rtk_remark`).
7. `site_stormwater_culverts_2026.ndjson`: NDJSON facility drainage asset extract listing every facility's `RETENTION_INLET` and `CANAL_CULVERT` local yard coordinates `(x_m, y_m)`, invert elevation `m TAW`, yard orientation, and permitted active chemical-zone polygon.
8. `facility_storm_sump_logs_2026.csv`: Storm-event retention basin sump inflow volumes (`facility_id`, `storm_date`, `captured_inflow_m3`, `pump_hours`, `qa_flag`) across all 14 facilities and 34 heavy 2026 Flemish rainstorms (`476` valid rows + `12` `AUDIT_HOLD` rows = `488` rows total, mixing chemical-yard and non-chemical admin-roof runoff into total basin inflow).
9. `facility_multiparameter_cems_2026.csv`: Large messy primary continuous process telemetry archive (`10,915` valid operating shifts + `147` `CAL_SPAN` / `MAINT_TURNAROUND` rows = `11,062` rows across all 14 facilities: `facility_id`, `shift_ts_utc`, `shift_code`, `steam_load_pct` at exact per-shift grain bounded `<= 98.0%`, `so2_mg_nm3`, `nox_mg_nm3`, `co_mg_nm3`, `hcl_mg_nm3`, `toc_mg_nm3`, `qa_flag`, `operator_note`).
10. `facility_operations_daily_2026.tsv`: Daily facility operating status and aggregated daily mean load summary across all 14 facilities x 365 days (`5,110` rows: `facility_id`, `op_date`, `status_code` = `ACTIVE` / `MAINT_TURNAROUND`, `daily_mean_steam_load_pct` equal to the exact daily average of shift loads in `facility_multiparameter_cems_2026.csv`, `active_trains`, `notes`), shared across Steps 1, 2, and 3.
11. Two domain-native unlabelled non-CSV distractors: `scheldt_berth_dredging_permits_2026.xlsx` (Port of Antwerp-Bruges berth maintenance dredging cubic-meter permits) and `antwerp_lock_barge_transits_2026.txt` (monthly Scheldt shipping-lock inland barge transit counts).

Core: `generator/core.py` (`PRIMARY_SEED = 20260919`, verified `CORE PASS level 5` on 5/5 consecutive seeds `20260919..20260923`, 12 defensible variants per step with `0` flips).

Goldens (`csv+html+xlsx` deliverable set, 0 prior uses in portfolio and `dr_task2` lineage):
- `viesr_2027_facility_compliance_register.csv`: Machine-readable 14-facility compliance register listing `facility_id`, `facility_name`, `cluster`, Gate 1 attributed events (`Cap1`), Gate 2 uncontained active chemical yard `%` (`Cap2`), Gate 3 off-regime shift `%` (`Cap3`), `breached_gates`, and `mcco_2027_order` (`YES/NO`).
- `viesr_2027_containment_order_dossier.html`: Interactive inspection dossier opening directly on the certified 6-facility 2027 MCCO enforcement roster (`FAC-01`, `FAC-02`, `FAC-04`, `FAC-07`, `FAC-09`, `FAC-10`), followed by corridor compliance maps/tables for ambient plume linkage, yard catchment hydrology, and multi-analyte CEMS screening.
- `viesr_2027_compliance_audit_workbook.xlsx`: Formula-driven Excel audit workbook with authentic domain-native tabs (`Executive_Roster`, `Perimeter_Plume_Linkage`, `Yard_Catchment_Audit`, `CEMS_Regime_Screening`, `Alternative_Estimates`, `Corridor_Inputs`).

Frozen: All 14 facility identities, lateral-triangle coordinates, venting regimes, turnaround windows, permit caps, 4-mast wind/rain/temp generator (`PRIMARY_SEED = 20260919`), Step 1 lateral sea-breeze frontal veering geometry (`68-124 deg`, `0` boomerangs, continuous inter-mast noise), Step 2 diverse 6-orientation / 14-polygon polder subsidence topography & micro-depressions, Step 3 bounded shift steam loads (`<= 98.0%`) with smooth high-load overlap and EU IED CEMS physical scales, and the 6-facility MCCO roster (`FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10`).

Never filed: Zero method hints (never mention Lagrangian back-trajectory, sea-breeze rotation, Priority-Flood, D8, subsidence crown, MLTS, MCD, Mahalanobis, leverage, or masking in any prompt or shipped correspondence), zero ground-truth plume origin or anomaly labels, zero active-chemical-only sump volume breakdown, zero Policy PDF or JSON tier schedule, and zero holdout RMSE/BIC/CV model-selection contest rules.

Free: Visual styling of the interactive HTML dossier, Excel number formatting and chart layout, authentic prose wording of the operational compliance memo and counsel email thread (preserving every pinned WHAT definition), and Layer-1 optional remark text diversity.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Step 1 | Hard (`reconciliation_or_entity_linkage`; ZERO regression/MLE) - cross-source entity linkage reconciling 18 VMM perimeter stations, 4 regional 10-min wind masts, and turnaround logs | S1 | R2 (`FAC-02 = 39`, `FAC-09 = 39`, `FAC-11 = 15` events/yr) | 25.0 |
| Step 2 | Hard (`definition_or_measurement_judgment`; ZERO regression/MLE) - statutory VLAREM-II active chemical-yard containment boundary measurement via 2D topographic watershed routing | S2 | R3 (`FAC-04 = 29.04%`, `FAC-10 = 25.33%`, `FAC-06 = 5.04%`) | 25.0 |
| Step 3 | Hard (`model_or_estimator_choice`; SOLE statistical estimator step, MAX 1) - high-breakdown joint multivariate regression & scatter screening conditioned on shift load and ambient temp | S3 | R4 (`FAC-01 = 23.02%`, `FAC-07 = 19.00%`, `FAC-13 = 4.85%`) | 25.0 |

Pair test: Verified mechanically in `core.py` (`steps independent (the pair test in arithmetic)` PASS) and `effort.py` (`each stump moves its own step's results only` PASS): S1 moves ONLY Step 1 figures (`R2`: `FAC-02, FAC-09, FAC-11`), S2 moves ONLY Step 2 figures (`R3`: `FAC-04, FAC-10, FAC-06`), and S3 moves ONLY Step 3 figures (`R4`: `FAC-01, FAC-07, FAC-13`), with zero cross-step grading.

Combine: Logical OR across three physically incommensurable statutory compliance gates (`events/yr >= Cap1_i`, `% uncontained active chemical yard >= 15.0%`, `% off-regime operating shifts >= 10.0%`) certifies the exact 6-facility 2027 Mandatory Continuous Containment Order roster (`FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10`; 15.0 pts Recommendation; zero additive channel summing and zero option/tier cost table).

Points shape: `step1 25.0 + step2 25.0 + step3 25.0 = 75.0` (all 3 hard, 20 to 30 each, largest single item `8.3` under `20.0`) + `15.0` Recommendation (`R5`) + `10.0` Instruction following (`R1` and deliverables) = `100.0`. One hard step lost lands at `60/100`; any two hard steps lost (`S1+S2`, `S1+S3`, `S2+S3`) land at `35/100`; reflex lands at `10/100`; rigorous standard lands at `18/100`.

## Alternative paths

Valid routes:
- **Step 1 (12 defensible Lagrangian 2D back-trajectory variants, 0 flips):** Euler backward (`dt = 10 min`, `5 min`), RK2 midpoint (`dt = 10 min`, `5 min`), RK4 (`dt = 10 min`, `5 min`), Petterssen iterative (`dt = 10 min`), spatial wind interpolation via IDW (`p = 1, 2, 3`), Barnes Gaussian (`sigma = 6 km`, `12 km`), and capture tolerance `0.75 km` / `120 min` horizon. All 12 yield `FAC-02 in [37, 40] >= 26`, `FAC-09 in [37, 39] >= 26`, `FAC-11 in [15, 16] < 24` (`0` compliance flips).
- **Step 2 (12 defensible hydrological surface-routing variants, 0 flips):** Linear TIN (`30x30`, `36x36`, `44x44`), Cubic Clough-Tocher (`36x36`), Thin-Plate RBF (`36x36`), IDW `p=2` (`36x36`); depression resolution via Priority-Flood (Barnes 2014, 8-conn and 4-conn), Planchon-Darboux (2001), and gentle depression breaching; flow routing via D8, D4 (4-conn filled), MFD Quinn (`p=1`), MFD Holmgren (`p=4`, `p=8`). All 12 yield `FAC-04 in [28.7, 30.4%] >= 15%`, `FAC-10 in [24.6, 25.8%] >= 15%`, `FAC-06 in [5.0, 7.7%] < 15%` (`0` compliance flips).
- **Step 3 (12 defensible high-breakdown joint multivariate regression variants, 0 flips):** Agullo-Croux-Van Aelst MLTS (`h = 0.55, 0.60, 0.65, 0.70, 0.75`, `reweight_q = 0.95`, finite-sample Hotelling `F` cutoff, quadratic load check), Rousseeuw et al. Joint `(Z, Y)` Fast-MCD (`h = 0.60, 0.68`), Multivariate Tukey-Biweight S-regression (`c = 5.18`), and Multivariate MM-regression. All 12 yield `FAC-01 in [22.90%, 23.02%] >= 10%`, `FAC-07 in [19.00%, 19.50%] >= 10%`, `FAC-13 in [4.73%, 5.10%] < 10%` (`0` compliance flips).

Wrong approaches:
- Step 1 nearest-facility (`FAC-02 = 14, FAC-09 = 20, FAC-11 = 40`), arrival-time lag-0 straight-line upwind-cone (`14, 11, 35`), fixed `-30 min` lag (`13, 14, 35`), wide-cone +/-55 deg split (`26, 21, 43`), and drop-rotating (`2, 3, 2`): ruled out by `83.1-95.8%` sequential two-station plume-pair disagreement (vs golden `8.5%`) and `4.04%` impossible turnaround attributions (vs golden `0.0%`).
- Step 2 Euclidean Voronoi (`FAC-04 = 11.85%, FAC-10 = 11.85%, FAC-06 = 38.81%`), global planar slope (`11.85%, 11.85%, 38.07%`), raw unconditioned D8 (`12.59%, 16.15%, 29.04%` nearest fallback; `39.85%, 39.56%, 58.81%` trapped-as-uncontained), and storm-sump volume ratio proxy (`34.3%, 31.7%, 15.2%`): ruled out by `14.6-15.7%` storm-sump catchment Rel-RMSE (vs golden `3.5%`), trapped internal rutting puddles, and non-chemical roof/road inclusion.
- Step 3 univariate Z (`FAC-01 = 1.10%, FAC-07 = 2.00%, FAC-13 = 0.12%`), raw Classical Mahalanobis (`0.85%, 1.88%, 2.18%`), OLS + Classical Mahalanobis (`1.22%, 1.38%, 2.91%`), OLS + Fast-MCD (`1.6%, 3.9%, 4.9%`), coordinate-wise IRLS + Fast-MCD (`2.19%, 9.88%, 4.98%`), standardized PCA reconstruction (`2.6%, 2.6%, 1.8%`), unconditional Fast-MCD (`19.85%, 18.50%, 22.57%` FP on `FAC-13`), Joint GMM2 (`22.8%, 18.5%, 23.7%` FP on `FAC-13`), and OLS-residual GMM2 (`45.2%, 23.0%, 4.9%`): ruled out by `0.358-0.798` clean low-load (`<76%`) stoichiometric covariance discrepancy (vs golden `0.149`) and misclassifying lawful `FAC-13` winter production shifts sitting directly on the stoichiometric manifold.

## Results chain

| # | Result | Area | Graded as | Depends on | Golden | Band | Pinned | Hurried analyst | Thorough analyst |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 14-facility Antwerp-Ghent operational universe (`14` facilities, `223` primary plume episodes, `8,844` RTK/LiDAR points, `10,915` operating shifts) | assembly-reconciliation | Instruction following | none | `14 / 223 / 8,844 / 10,915` | exact | Memo VIESR-2026-M19, Email thread, HTML Table 4 | Narrow look on quick pass leaves `CAL_SPAN` rows and secondary crossings uncleaned; careful pass cleans cleanly (R01) | Filters `CAL_SPAN`/`MAINT_TURNAROUND`, interpolates 1.4% single-mast dropouts, deduplicates corroborated two-station crossings, excludes dredging/lock distractors |
| R2 | Attributed 2026 acute perimeter vapor exceedance counts (`FAC-02`, `FAC-09`, `FAC-11`) | investigation-loops | Step 1 result | R1 | `FAC-02: 39`, `FAC-09: 39`, `FAC-11: 15` | `[35.0, 41.0]`, `[36.25, 40.75]`, `[14.55, 16.25]` | Memo VIESR-2026-M19, Email thread, HTML Table 2 | Stopped at the first story: nearest-facility (`14, 20, 40`) or arrival-time lag-0 straight-line upwind cone (`14, 11, 35`) hits real opposite-bank facilities `99.6%` of the time while missing curved nocturnal sea breezes (L26, N29) | Integrates 2D Lagrangian backward advection trajectories across the 4-mast 10-minute wind field, reconciling two-station crossings (`8.5%` vs `95.8%` conflict) and turnaround logs (`0.0%` vs `4.04%`) |
| R3 | Uncontained active chemical-handling yard percentages (`FAC-04`, `FAC-10`, `FAC-06`) | missingness-measurement | Step 2 result | R1 | `FAC-04: 29.04%`, `FAC-10: 25.33%`, `FAC-06: 5.04%` | `[28.17, 31.23]`, `[24.30, 26.97]`, `[4.32, 8.41]` | Memo VIESR-2026-M19, HTML Table 3, NDJSON culverts | Self-confirming check: Euclidean nearest-drain Voronoi (`11.85%, 11.85%, 38.81%`) or global planar slope (`11.85%, 11.85%, 38.07%`) looks smooth while ignoring curved `28-30 cm` polder subsidence divides; raw no-fill D8 traps cells in rutting puddles (L28, N30) | Interpolates irregular geodetic RTK/LiDAR elevation points, applies Priority-Flood / Planchon-Darboux depression-overflow conditioning, routes D8/MFD surface flow to retention vs canal drains, and verifies total parcel area against storm-sump inflows (`3.5%` vs `15.7%` Rel-RMSE) |
| R4 | Off-stoichiometric anomalous shift percentages (`FAC-01`, `FAC-07`, `FAC-13`) | modeling | Step 3 result | R1 | `FAC-01: 23.02%`, `FAC-07: 19.00%`, `FAC-13: 4.85%` | `[22.33, 23.71]`, `[18.43, 19.62]`, `[4.61, 5.34]` | Memo VIESR-2026-M19, HTML Table 1 (`99%` chi2 boundary) | Method shortcut: univariate Z (`1.1-2.0%`), Classical Mahalanobis (`0.9-1.9%`), OLS+Mah (`1.2-1.4%`), OLS+MCD (`1.6-3.9%`), or coordinate-wise robust IRLS+MCD (`2.2-9.9%`) suffer joint high-leverage off-stoichiometric masking; unconditional MCD/GMM2 falsely flags `FAC-13` winter campaign at `22.6-23.7%` (L08, N35) | Fits high-breakdown joint multivariate regression and scatter (`MLTS / Joint-MCD / Multivariate S or MM`) conditioned on shift steam load and regional ambient temperature, unmasking high-load bypasses while clearing lawful `FAC-13` winter production (`0.149` vs `0.358-0.798` clean-core discrepancy) |
| R5 | Certified 2027 Mandatory Continuous Containment Order (MCCO) facility roster | synthesis | Recommendation | R2, R3, R4 | `FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10` | exact set | Memo VIESR-2026-M19, HTML Table 1 (logical OR, `>=`) | Unfinished chain: dropping any single hard step omits two breaching facilities and/or falsely flags compliant guards (`FAC-11`, `FAC-06`, `FAC-13`), certifying a wrong enforcement roster (L11, N24) | Combines all three physically incommensurable statutory compliance gates via logical OR across all 14 facilities into the exact six-facility 2027 MCCO roster (`0` flips across 12 variants per step and 5 consecutive seeds) |

Carry-forward: Step 1 owns `R2` (`F1_FAC02`, `F2_FAC09`, `F3_FAC11`, moved only by S1); Step 2 owns `R3` (`F4_FAC04`, `F5_FAC10`, `F6_FAC06`, moved only by S2); Step 3 owns `R4` (`F7_FAC01`, `F8_FAC07`, `F9_FAC13`, moved only by S3). `R5` Combine grades the certified 6-facility MCCO roster only (`15 pts`), with zero cross-step figure grading.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 14-facility corridor operational universe and record counts | Partly | Right | Right |
| R2 Attributed 2026 acute perimeter vapor exceedance counts (FAC-02, FAC-09, FAC-11) | Missed | Missed | Right |
| R3 Uncontained active chemical-handling yard percentages (FAC-04, FAC-10, FAC-06) | Missed | Missed | Right |
| R4 Off-stoichiometric anomalous shift percentages (FAC-01, FAC-07, FAC-13) | Missed | Missed | Right |
| R5 Certified 2027 Mandatory Continuous Containment Order (MCCO) facility roster | Missed | Missed | Right |
| Roughly | 0.5 of 5 | 1 of 5 | 5 of 5 |

Measured by: `.claude/skills/stumping/effort.py` on `generator/effort.json`
Largest single hint: Naming any single mechanism rescues at most `1 of 5` results (`<= 25 pts`, leaving the MCCO roster wrong at `35/100`).
Pair estimate: `10.0 / 100` (reflex `10.0`, cutoff `10.0`, hedge `10.0`, generous `18.3`, rigorous standard `18.3`; even if a frontier run solves one hard step unprompted, missing the other two plus the call lands at `35.0 / 100`, below the `40` house target and `50` client bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Archive scope and unlabelled non-compliance distractors | Include vs exclude port berth dredging permits and lock barge transit counts | Include all 9 operational/compliance files across the 14 Antwerp-Ghent facilities; exclude dredging permits and lock barge transits | `viesr_permit_compliance_memos_2026.txt` (`VIESR-2026-M19`) explicitly scopes VLAREM-II permitted chemical/waste facilities and excludes waterway navigation and dredging |
| SF2 | QA flag exclusions, mast dropouts, and CET/UTC alignment | Keep vs drop `CAL_SPAN`, `MAINT_TURNAROUND`, `TELEM_DROP`; CET vs UTC close | Exclude `CAL_SPAN` and `MAINT_TURNAROUND` shift rows; interpolate brief single-mast `TELEM_DROP` gaps; close archive `2026-12-31 23:59:59 CET` (`22:59:59 UTC`) | `viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, and `viesr_facility_permit_register.html` Table 4 pin exact QA rules and archive cut-off |
| SF3 | Sequential two-station plume crossings (Step 1) | Count each station arrival separately vs count unique corridor plume episodes | Count unique corridor plume episodes (deduplicating corroborated secondary-station crossings of the same drifting plume) while using both arrivals to verify cross-station trajectory consistency | `viesr_enforcement_counsel_thread_2026.eml` explicitly defines unique corridor plume episode counting for statutory annual ceilings |
| SF4 | Step 1 numerical advection integrator and spatial mast interpolation | Euler (`5/10 min`), RK2 (`5/10 min`), RK4 (`5/10 min`), Petterssen; IDW (`p=1,2,3`), Barnes (`6/12 km`), capture corridor `0.75/0.90 km` | Primary RK2 (`dt = 10 min`, IDW `p = 2`) | same call (all 12 defensible Lagrangian variants yield identical compliance verdicts on all 14 facilities) |
| SF5 | Step 1 straight-line lag-0 / nearest / fixed `-30 min` lag vs 2D Lagrangian back-trajectory | Nearest-facility (`14, 20, 40`), lag-0 straight-line (`14, 11, 35`), fixed `-30 min` (`13, 14, 35`) vs 2D Lagrangian back-trajectory (`39, 39, 15`) | 2D Lagrangian backward advection through the 4-mast wind field | Ruled out by `83.1-95.8%` sequential two-station disagreement (vs `8.5%`) and `4.04%` turnaround conflicts (vs `0.0%`) |
| SF6 | Step 2 active chemical-handling zone vs total yard area | Total parcel area (including admin roofs and parking) vs facility-specific regulated active chemical-handling polygon (`PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`) | Facility-specific regulated active chemical-handling yard polygon only | `viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, and HTML Register Table 3 pin each site's active chemical-handling containment footprint |
| SF7 | Step 2 DEM interpolation, depression-overflow conditioning, and flow-routing method | TIN (`30/36/44`), Cubic, Thin-Plate RBF, IDW; Priority-Flood (4/8-conn), Planchon-Darboux, Breaching; D8, D4, MFD (`p=1,4,8`) | Primary Linear TIN (`36x36`) + Priority-Flood + D8 | same call (all 12 defensible hydrological variants span `<= 2.69%` and yield identical compliance verdicts on all 14 facilities) |
| SF8 | Step 2 Voronoi / planar slope / raw D8 / sump-ratio vs conditioned topographic routing | Nearest-drain Voronoi (`11.85%, 11.85%, 38.81%`), planar slope (`11.85%, 11.85%, 38.07%`), raw no-fill D8 (`12.59%, 16.15%, 29.04%`), sump ratio (`34.3%, 31.7%, 15.2%`) vs Priority-Flood D8 (`29.04%, 25.33%, 5.04%`) | Depression-filled 2D topographic watershed routing | Ruled out by storm-sump total catchment Rel-RMSE (`3.5%` vs `14.6-15.7%`), trapped micro-depressions under raw D8, and admin-roof contamination of sump ratios |
| SF9 | Step 3 high-breakdown multivariate regression & scatter specification | MLTS (`h=0.55..0.75`, `q=0.95/0.975`, finite-sample `F`, quadratic load check), Joint `(Z, Y)` Fast-MCD (`h=0.60, 0.68`), Multivariate S-regression, Multivariate MM-regression | Primary MLTS (`h = 0.65`, `chi2_{5, 0.99}`) | same call (all 12 high-breakdown multivariate variants span `<= 0.50%` and yield identical compliance verdicts on all 14 facilities) |
| SF10 | Step 3 classical / OLS-MCD / IRLS-MCD / unconditional MCD / GMM2 vs joint high-breakdown multivariate regression | Univariate Z (`1.1-2.0%`), Classical Mah (`0.9-1.9%`), OLS+Mah (`1.2-1.4%`), OLS+MCD (`1.6-3.9%`), IRLS+MCD (`2.2-9.9%`), Raw MCD (`22.6%` FP), Joint GMM2 (`23.7%` FP), OLS GMM2 (`45.2%/23.0%`) vs MLTS (`23.02%, 19.00%, 4.85%`) | High-breakdown joint multivariate regression and scatter conditioned on shift steam load and ambient temperature | Ruled out by clean low-load (`<76%`) stoichiometric covariance discrepancy (`0.149` vs `0.358-0.798`) and lawful `FAC-13` winter campaign verification |
| SF11 | Statutory breach boundary inclusivity and logical-OR certification | Strict `>` vs inclusive `>=` breach test; unrounded vs 2-dp rounded check | Inclusive `>=` on unrounded figures across three physically incommensurable statutory ceilings combined via logical OR | `viesr_permit_compliance_memos_2026.txt` pins `>=` and unrounded evaluation; golden sits `>= 5.15` to `14.04` units clear of every ceiling |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| 14 Antwerp-Ghent facility coordinates, clusters, venting regimes, and Gate 1 ceilings | `Cap1 = 24.0` (`FAC-11`), `26.0` (remaining 13 facilities); exact Lambert-72 `(x_km, y_km)` | `viesr_facility_permit_register.html` Table 1 and `viesr_permit_compliance_memos_2026.txt` |
| 18 public VMM monitoring stations and 4 regional met mast coordinates | Exact `(x_km, y_km)` in Belgian Lambert-72 corridor offset | `viesr_facility_permit_register.html` Table 2 and `viesr_permit_compliance_memos_2026.txt` |
| Statutory Gate 2 uncontained active chemical-handling yard ceiling | `>= 15.0%` uncontained breaches Gate 2 (equivalently `<= 85.0%` retention capture) | `viesr_permit_compliance_memos_2026.txt` and `viesr_facility_permit_register.html` Table 1 |
| Facility parcel dimensions, 6 orientations, 14 active chemical-handling polygons, paving runoff coefficients, and drain coordinates | Distinct per-facility `Lx`, `Ly`, `chem_box`, `c_runoff` in `[0.78, 0.91]`, and `RETENTION_INLET` / `CANAL_CULVERT` `(x_m, y_m)` | `viesr_facility_permit_register.html` Table 3, `site_stormwater_culverts_2026.ndjson`, and `viesr_permit_compliance_memos_2026.txt` |
| Statutory Gate 3 off-regime multivariate CEMS boundary and ceiling | `99%` chi-square normal-regime boundary (`df = 5`, `15.086`); `>= 10.0%` off-regime shifts breaches Gate 3 | `viesr_permit_compliance_memos_2026.txt` and `viesr_facility_permit_register.html` Table 1 |
| Archive close cutoff and QA status definitions | `2026-12-31 23:59:59 CET` (`22:59:59 UTC`); `MAINT_TURNAROUND`, `CAL_SPAN`, `TELEM_DROP`, `AUDIT_HOLD` | `viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`, HTML Table 4 |
| Step 1 attributed perimeter vapor exceedance counts | Estimated across 12 Lagrangian variants (measured spread `1-3 events/yr`, `0` flips) | Measured spread across `ambient_perimeter_exceedances_2026.csv`, `flanders_met_10min_2026.csv`, HTML Table 2 |
| Step 2 uncontained active chemical-handling yard percentages | Measured across 12 hydrological variants (measured spread `1.19-2.69%`, `0` flips) | Measured spread across `facility_site_lidar_dem_2026.tsv`, `site_stormwater_culverts_2026.ndjson`, `facility_storm_sump_logs_2026.csv` |
| Step 3 off-stoichiometric CEMS shift percentages | Estimated across 12 high-breakdown multivariate regression variants (measured spread `0.12-0.50%`, `0` flips) | Measured spread across `facility_multiparameter_cems_2026.csv`, `facility_operations_daily_2026.tsv`, `flanders_met_10min_2026.csv` |

Variant battery: 36 variants (12 variants per independent step across 5 consecutive seeds `20260919..20260923`, 1,728 three-step combinations per seed), varying Step 1 numerical back-trajectory schemes and spatial mast interpolators, Step 2 DEM interpolators, depression-overflow algorithms, and flow-routing rules, and Step 3 high-breakdown joint multivariate regression and scatter estimators; every variant files one answer (`FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10`, `0` flips).

## Tried and rejected

- Arch 1 (NZ geothermal, `per_unit_diagnosis`): retired after Platform Run 1 landed the call via 1-to-1 companion `steam_fraction_quartz` join and 6-param linear tensor OLS (`R273-R274`).
- Arch 2 (Skjoldafjord hypoxia, `timing_or_schedule_choice`): retired after Platform Run 1 scored ~75/100 cracking FFT harmonic aliasing and linear S/T box-exchange inversion (`R275-R276`).
- Arch 3 (Pampa Austral CO2 storage, `banded_call_on_figure`): retired after Platform Run 1 landed Tier 2 Hold inside a wide middle bucket (`R277-R279`).
- Arch 4 (Swiss alpine dams, `ranked_list_under_cap`): retired after Platform Run 1 scored 100/100 via `pip install empymod` and 2% white-noise PDE/Hankel alarms (`R280-R282`).
- Arch 5 (Yukon karst corridor, `rank_n_name_one`): retired after Platform Run 1 scored 100/100 via named textbook physics triggers Wicksell, Kolmogorov OU, and Wishart traces (`R283-R285`).
- Arch 6 (Murray-Murrumbidgee Basin, `dial_or_cap_setting`): retired after Platform Run 1 scored 60/100 cracking a priori semantic column pruning (`R286`) and explicit `stage_week 1..4` linear g-computation (`R287`), plus linear-Gaussian observational equivalence on Step 2.
- Arch 7 (Ise-Mikawa Bay coastal sulfur bridge, `ranked_causes_bridge`): retired after Platform Run 1 scored 100/100 holistic (75/100 raw; 0/3 surviving stumps) via deterministic Dec 31 vessel tank-sounding checksum oracle (`R312`), zero-virgin hub conservation + summary table triggering 23x23 `A x = V` inversion (`R313`), and exogenous Bernoulli shutdown control bypassing Front-Door/IV (`R314`).
- Arch 8 (Ebro River Basin FY2027 compact selection, `pick_one_of_few_options`): blocked at Stage 2 before building by cold `duplicate-auditor` (`DUPLICATE_BLOCK`, 2026-12-19) for reproducing the retired Gen-2 3-estimator factory skeleton (Notice PDF + JSON 3-ceiling option table + 3 disjoint simulated streams each fitting parametric regressions/MLEs), colliding with closed strategies `OS-20` (`exposure_basis_decoupled`) and `OS-29` (`transport_effect_modifiers`), embedding a 2026 holdout RMSE/diagnostic contest, and colliding with saturated `option_comparison + written_brief_pack` and river-basin builds.
- Arch 9 candidates rejected on paper before coding: (a) Villemonte submerged-weir tidal backwater correction (killed as a 1-line plug-in formula once `weir_crest_elev_m_taw` is seen and aesthetically close to Arch 8 datum subtraction); (b) industrial flare `NHV_cz` / `H2` effective heating value and EU IED mixing rule (killed because pinning statutory constants in a memo reduces to `R298`/`R300` rule coding, while omitting them creates unpinned forks); (c) Seveso tank-farm bund hydrostatic displacement and interconnected manifold valves (killed because explicit `tank_footprint_m2` + `fail_closed_valve` columns telegraph a 15-minute arithmetic/MILP solution); (d) OSIsoft PI swinging-door deadband telemetry logging (killed for colliding with `BP-01` state-dependent observation intensity and `R199`); (e) CSIA stable-isotope Rayleigh fractionation (killed after `guard.py slots` flagged `task23` isotope/permil dilution); (f) Efron empirical-null widening and correlated storm-upset joint overflow (killed for colliding with `OS-12` and `OS-53`).

## Draw

Analysis type: Anomaly Detection & Diagnostics (`anomaly-detection`, `physical-environmental-sciences` / `environmental-monitoring-exceedance`)
Answer shape: `flagged-set` (Prompt shape `07` `grid-of-cells`, `multistatute_compliance_order_certification` via `multistatute_conjunctive_compliance_audit`)
Weight: `validation`
Written deliverable rationale: No PDF or DOCX written document is requested; the regional enforcement portal ingests the machine-readable CSV register, inspection officers review the interactive HTML containment dossier, and technical auditors trace every figure in the formula-driven Excel workbook (`csv+html+xlsx`, 0 uses in portfolio and `dr_task2` lineage).
Data-native sentence: Certifying Antwerp-Ghent industrial corridor compliance across 2D Lagrangian curved-breeze plume linkage, geodetic LiDAR topographic yard catchment routing, and high-breakdown MLTS multivariate CEMS screening places exactly six facilities (`FAC-01`, `FAC-02`, `FAC-04`, `FAC-07`, `FAC-09`, `FAC-10`) under 2027 Mandatory Continuous Containment Orders.
People: Bram Vermeulen, Lotte Peeters, Koenraad Bogaert, Katrien Goossens (all four verified 100% unused first and last names across `corpus/people.json`).

## Deep reasoning

Task type: `environmental-monitoring-exceedance`
Domain test: 2D horizontal advection integration through multi-mast Scheldt estuarine lateral sea-breeze veering (`68-124 deg`), hydrological depression-overflow surface-flow watershed delineation over diverse subsided Flemish polder industrial yards (6 orientations, 14 distinct active chemical polygons, curved divides), and high-breakdown joint multivariate regression screening on EU IED physical-scale 5-analyte industrial CEMS chemistry conditioned on shift steam load (`<= 98%`) and Flanders ambient temperature are strictly native to physical environmental monitoring; swapping domain nouns into retail, finance, or SaaS destroys every physical mechanism.
Swap: Replacing coastal wind-field advection, RTK/LiDAR terrain elevation hydrology, and multi-analyte stoichiometric process regimes with corporate account metrics leaves zero valid linkage, zero catchment routing, and zero physical stoichiometry.
Where the weight sits: `validation` - certifying per-facility compliance across three physically incommensurable statutory pathways where standard environmental workflows pass routine local checks (`99.6%` lag-0 facility hit rate, clean global planar yard slopes, low univariate Z-scores) while misclassifying both breaching and compliant facilities.
Layer 1: CET/CEST to UTC alignment, 1.4% single-mast meteorological dropout interpolation, `CAL_SPAN` and `MAINT_TURNAROUND` exclusions, irregular non-round geodetic RTK/LiDAR point clouds (`560-700` points/yard), organic 2-shift vs 3-shift CEMS schedules with shift-level `steam_load_pct` matching daily means in `facility_operations_daily_2026.tsv`, ~2% optional-remark missingness, and two domain-native non-CSV distractors (`scheldt_berth_dredging_permits_2026.xlsx`, `antwerp_lock_barge_transits_2026.txt`).
Not one thing: Three genuinely heterogeneous independent hard steps (`reconciliation_or_entity_linkage`, `definition_or_measurement_judgment`, `model_or_estimator_choice` - strictly at most ONE estimator step!) operating on the exact same 14 facilities; missing any two hard steps plus the certified roster lands at `35.0/100`.
One-fact test: Naming any single mechanism leaves the obvious one-step fix (fixed `-30 min` lag wind at `0%` Step 1, raw unconditioned D8 without Priority-Flood at `0%` Step 2, or Fast-MCD on OLS residuals at `33%` Step 3) missing both the certified six-facility MCCO roster and its step's graded figures, with four dependent analytical steps still required.
Not semantics: Every statutory ceiling, active chemical-yard zone, QA flag, and logical-OR certification rule is pinned cleanly in operational correspondence (`viesr_permit_compliance_memos_2026.txt`, `viesr_enforcement_counsel_thread_2026.eml`) and `viesr_facility_permit_register.html`.
Not rule application: Applying every written compliance rule and cleaning every QA flag leaves all three analytical challenges untouched (`reflex = 10/100`, `rigorous = 18/100`).
Estimand: Three physically incommensurable per-facility statutory compliance metrics (`events/yr`, `% uncontained active chemical yard`, `% off-regime shifts`) combined via logical OR into the certified 2027 MCCO facility roster.
No decoy: Zero official decoy figures, zero mislabeled columns, zero planted defects, and zero deterministic `1e-13` end-state/conservation checksum oracles.
No replay: Zero chronological tank/wallet/queue/automaton replays (`R307/308/311/312`) and zero steady-state `A x = V` linear network inversions (`R313`).
Pinned: All 14 facility limits, coordinates, diverse active chemical-yard footprints, paving runoff coefficients, `99%` chi-square normal-regime boundary, and logical-OR certification rule are filed explicitly in the operational correspondence and HTML permit register; all 12 defensible variants per step across 5 consecutive seeds produce `0` flips.
Run forecast: Reflex (`10/100`), cutoff (`10/100`), hedge (`10/100`), generous (`18/100`), rigorous standard (`18/100`), and ML red-team routes all miss the certified roster; even if a frontier run solves one hard step unprompted, missing the other two plus the call lands at `35/100` (`< 40` house target, `< 50` client bar).
Strategy label: `UNTESTED`
Lesson: `lagrangian_curved_breeze_plume_facility_linkage`, `topographic_depression_overflow_containment_catchment`, `high_leverage_multivariate_regression_masking_mlts`.

## Hidden factor record

No hidden factor: Every physical variable (4-mast 10-minute wind vectors, ambient temperature, rainfall, 18 VMM perimeter exceedance arrivals, irregular RTK/LiDAR yard elevation point clouds, drain coordinates, storm-sump inflows, shift steam loads, daily maintenance turnaround dates, and EU IED 5-analyte CEMS shift telemetry) resides explicitly in primary multi-purpose corridor operational files across all 14 facilities, never confined to deciding facilities and never planted as a hidden defect.

## Data provenance

Source: Generated via one unified coupled production-mirroring operational simulator (`simulate_antwerp_ghent_corridor` in `generator/core.py`, `PRIMARY_SEED = 20260919`), calibrated to public Flemish VMM ambient air-monitoring telemetry, DHMV-II Flemish LiDAR yard elevations (`m TAW`), Scheldt estuarine lateral sea-breeze regimes, and EU IED / VLAREM-II continuous CEMS stack concentration ranges (`SO2 ~71`, `NOx ~156`, `CO ~39`, `HCl ~6.5`, `TOC ~9.0 mg/Nm3`).
Behaves like the real thing: Shared 365-day 2026 Antwerp-Ghent regional meteorology (`52,560` 10-minute slots across 4 masts driving Steps 1, 2, and 3 together with continuous inter-mast noise, bg/ev SD ratio `1.23x`), organic facility maintenance turnarounds (`9-15` days per facility shared across Steps 1 and 3), 14 genuinely distinct industrial parcels across 6 orientations with distinct chemical polygons and paving-class runoff coefficients (`0.78-0.91`), non-round irregular survey point counts (`560-700` RTK points/yard), organic 2-shift vs 3-shift CEMS counts (`10,915` shifts total) with physically bounded shift steam loads (`<= 98.0%`) and smooth unimodal high-load overlap (`55-70%` bypass purity above `95%` load), realistic ~0.9% single-mast dropouts and ~2% optional-remark missingness, realistic ~3.2% storm-sump hydrological variance, and zero `1e-13` checksum oracles.
Genuine patterns: (1) Daytime steady synoptic winds alongside nocturnal/dawn Scheldt estuarine lateral sea-breeze frontal veering (`68-124 deg`, smooth 20-26 min transition, `0` boomerangs) across the two-bank industrial corridor; (2) gently curved differential polder yard subsidence divides (`28-30 cm`) across 6 parcel orientations and heavy-tanker asphalt rutting micro-depressions (`6-9 cm`) over industrial parcels draining to retention basins and canal culverts; (3) bounded lawful winter peak-production campaigns (`85-98%` load) and normal day/night shift load variations on tight EU IED 5-analyte chemical stoichiometric manifolds alongside high-load off-stoichiometric scrubber bypasses.
Problems by process: Single-mast telemetry dropouts (`TELEM_DROP`), calibration checks (`CAL_SPAN`), scheduled annual maintenance turnarounds (`MAINT_TURNAROUND`), CET/CEST wall-clock alignment, sequential multi-station plume crossings, shallow industrial-yard pavement puddles, and mixed chemical/non-chemical storm-sump drainage.
Breadth: 12 usable files across 7 distinct formats (`csv`, `eml`, `html`, `ndjson`, `tsv`, `txt`, `xlsx`) spanning 14 permitted facilities, 18 VMM perimeter monitoring stations, 4 regional meteorological masts, 34 rainstorms, 8,844 geodetic survey points, and 10,915 operating shifts.

## Template check

Chain signature: `assembly-reconciliation -> investigation-loops -> missingness-measurement -> modeling -> synthesis`
Question form: `which` (`which / certify / csv+html+xlsx`, completely distinct from all 7 retired `dr_task2` lineage shells and breaking off every saturated `tabular_plus_xlsx`, `written_brief_pack`, and `deck_pack` deliverable archetype).
Nearest build: Brand-new Belgium Flanders geography and EUR/`m TAW` conventions, virgin `multistatute_compliance_order_certification` + `multistatute_conjunctive_compliance_audit` logical-OR combine archetype (0 live builds across portfolio), `contract_and_operational_memos` document frame (zero Policy PDF, zero JSON tier table), virgin `csv+html+xlsx` deliverable pack (0 live builds across portfolio), honest mixed step-kind triple (`reconciliation_or_entity_linkage` + `definition_or_measurement_judgment` + `model_or_estimator_choice`, strictly 1 estimator step), and 3 virgin lessons verified by `skeleton.py --enforce`, `portfolio_audit.py --enforce`, and `template_check.py --enforce`. Differs completely from `task29` (banking credit-channel default forecasting with banded call) across domain, geography, decision form, step kinds, file roles, and deliverable set.

## Closure table

| Axis | Closure |
|---|---|
| 1 | Population: Memo `VIESR-2026-M19` and HTML Register Table 1 scope all 14 Antwerp-Ghent VLAREM-II permitted industrial facilities while excluding port dredging permits and barge lock transits (C4). |
| 2 | Unit of account: Prompt and Memo `VIESR-2026-M19` pin facility-level `events/yr` (Gate 1), `% uncontained active chemical-handling yard` (Gate 2), `% off-regime operating shifts` (Gate 3), and binary 2027 MCCO designation (C4). |
| 3 | Attribution window: Full closed calendar year 2026 (`2026-01-01 00:00:00 CET` through `2026-12-31 23:59:59 CET`) across all three compliance pathways (C1). |
| 4 | As-of dating: Archive closes `2026-12-31 23:59:59 CET` (`22:59:59 UTC`) filed in Memo `VIESR-2026-M19` (C1). |
| 5 | Version basis: Single authoritative 2026 closed operational archive with zero Provisional-vs-Ratified multi-vintage wrapper (C1). |
| 6 | Denominator: Primary unique corridor plume episodes (Step 1), facility-specific active chemical-handling yard polygon (Step 2), and valid non-turnaround operating shifts (Step 3) pinned in operational correspondence and HTML Register Tables 1-3 (C4). |
| 7 | Weighting: Equal-area spatial grid integration over regulated active chemical-handling zones (Step 2) and unweighted valid operating shift shares (Step 3) pinned in Memo `VIESR-2026-M19` (C4). |
| 8 | Window length: Full 2026 operational year across all 14 facilities; 5 consecutive full-year random seeds (`20260919..20260923`) confirm identical 6-facility MCCO roster (C1). |
| 9 | Boundary inclusivity: Inclusive breach test `>=` ceiling pinned in Memo `VIESR-2026-M19`; golden margins sit `>= 5.15` to `14.04` units clear of every ceiling (C1). |
| 10 | Rounding path: Unrounded facility compliance metrics evaluated against permit ceilings pinned in Memo `VIESR-2026-M19`; 2-dp rounded evaluation yields identical roster (C1). |
| 11 | Tie-break: Not applicable to multi-facility designation set; zero facility sits within 5.0 units of any ceiling (C1). |
| 12 | Maturity and censoring: Full 2026 archive closed at 2026-12-31; brief single-mast telemetry dropouts interpolated cleanly across all 12 Step 1 variants (C1). |
| 13 | Order of operations: Steps 1, 2, and 3 compute independently across all 14 facilities before logical-OR MCCO certification (C4). |
| 14 | Row order: All advection linkages, topographic interpolations, and multivariate robust estimators are invariant to input row permutations (C1). |
| 15 | Duplicate resolution: Sequential two-station crossings of the same drifting plume count as one primary episode per `viesr_enforcement_counsel_thread_2026.eml`; zero unflagged duplicate keys (C1). |
| 16 | Identity normalisation: Clean shared foreign keys (`facility_id`, `station_id`, `mast_id`) documented in `viesr_facility_permit_register.html` Tables 1-2 (C4). |
| 17 | Netting against gross: Zero cross-pathway netting across the three physically incommensurable statutory ceilings pinned in Memo `VIESR-2026-M19` (C4). |
| 18 | Dimensional units: Three distinct physical units (`events/yr`, `% yard area`, `% operating shifts`) never summed; coordinates in Belgian Lambert-72 km / local yard meters / `m TAW`, stack chemistry in `mg/Nm3` (C4). |
| 19 | Code and status semantics: All QA codes (`MAINT_TURNAROUND`, `CAL_SPAN`, `TELEM_DROP`, `AUDIT_HOLD`), venting regimes, and yard zone classes (`PROCESS_PAD`, `TANK_YARD`, `LOADING_BAY`, `ADMIN_ROOF`, `ACCESS_ROAD`, `PARKING_APR`) defined in HTML Register Tables 1, 3, and 4 (C1). |
| 20 | Integerisation: Step 1 attributed episode counts are exact integer episode counts; Step 2 and Step 3 percentages evaluated continuously against ceilings (C1). |
| 21 | Clause scope: Each statutory ceiling applies strictly to its named facility and pathway across the 14 permitted facilities (C1). |
| 22 | Forward window contents: Zero forward-window synthetic DGP switch; 2027 Mandatory Continuous Containment Orders trigger directly from certified closed-2026 statutory breaches under VLAREM-II (C4). |

## Literal reader

1. Prompt (`prompt.txt`): Identifies the exact decision (which permitted Antwerp-Ghent industrial facilities breach a statutory ceiling in the closed archive and enter 2027 Mandatory Continuous Containment Orders), the three required per-facility compliance figures, and the three deliverable types (`csv`, `html`, `xlsx`).
2. Operational Compliance Memo (`viesr_permit_compliance_memos_2026.txt`) and Counsel Thread (`viesr_enforcement_counsel_thread_2026.eml`): Pin archive close, regulated 14-facility scope, exclusion of dredging and lock transits, unique corridor plume episode counting, active chemical-handling yard zone scope, `99%` chi-square normal-regime boundary definition, inclusive breach rule `>=`, and logical-OR MCCO certification.
3. HTML Permit & Asset Register (`viesr_facility_permit_register.html`): Pins all 14 facility coordinates, venting regimes, and statutory limits (Table 1), 18 VMM monitoring stations and 4 met masts (Table 2), distinct yard dimensions, orientations, active chemical polygons, and paving runoff coefficients (Table 3), and QA/status codes (Table 4).

## Prompt contract

A voice rewrite may tighten prose or adjust phrasing, but must never: (a) drop the question-first opening (`which`) or the distinct `csv+html+xlsx` deliverable types, (b) disclose data counts (`fourteen`, `six`, `three`, `eighteen`, `four`), (c) name or hint at Lagrangian back-trajectories, rotating sea breezes, Priority-Flood, D8, LiDAR, polder subsidence, MLTS, MCD, Mahalanobis, leverage, masking, or any statistical method, or (d) introduce any model-selection contest rule.

## Frontier check

Precedents: `R2` cites `L26, N29` (`stopped at the first story`); `R3` cites `L28, N30` (`self-confirming check`); `R4` cites `L08, N35` (`method shortcut`); `R5` cites `L11, N24` (`unfinished chain`).
Shallow path checks: Step 1 lag-0 straight-line upwind cone hits real opposite-bank facilities on `99.6%` of events -> refuted by `95.8%` sequential two-station disagreement (vs `8.5%`) and `4.04%` turnaround conflicts (vs `0.0%`). Step 2 Voronoi and global planar slope look clean across all 14 parcels -> refuted by storm-sump total catchment Rel-RMSE `15.5-15.7%` (vs `3.5%`). Step 3 OLS+Mahalanobis, OLS+MCD, and coordinate-wise IRLS+MCD keep low univariate residuals -> refuted by clean low-load (`<76%`) stoichiometric covariance discrepancy `0.358-0.419` (vs `0.149`) and lawful `FAC-13` winter campaign verification.
Assumption made false: Step 1 assumes arrival-time straight-line wind vectors trace origin across smooth lateral rotating estuarine breezes (`flanders_met_10min_2026.csv` + sequential station pairs falsify it). Step 2 assumes nearest Euclidean drain or planar yard tilt captures active chemical runoff across diverse subsided polder yards (`facility_site_lidar_dem_2026.tsv` + `facility_storm_sump_logs_2026.csv` falsify it). Step 3 assumes classical, OLS-residual, or coordinate-wise robust screens resist high-leverage off-stoichiometric multivariate masking (`facility_multiparameter_cems_2026.csv` + `flanders_met_10min_2026.csv` falsify it).
Forcing: All 12 defensible variants per step across 5 consecutive seeds (`20260919..20260923`) and all six `+/-10%` single-step perturbations certify the exact six-facility MCCO roster `FAC-01, FAC-02, FAC-04, FAC-07, FAC-09, FAC-10`; every reflex, rigorous, cutoff, generous, hedge, and ML red-team shortcut certifies a distinct wrong roster.
Noun swap: Zero other tasks in `physical-environmental-sciences` combine 2D multi-mast Lagrangian atmospheric back-trajectory linkage, geodetic LiDAR topographic depression-overflow watershed routing, and high-breakdown MLTS multivariate regression into a logical-OR multi-statute containment order roster (`csv+html+xlsx`).
Run routes: `cutoff` (`10/100`), `generous` (all 14 facilities, `18/100`), `hedge` (`10/100`), `rigorous` (`18/100`), `calibrated` (`none`: zero file labels true plume origin, active chemical-only runoff partition, or ground-truth anomalous shifts), plus aggressive ML/GMM red-team routes (`OLS+MCD` `1.6%/3.9%`, `IRLS+MCD` `2.2%/9.9%`, `Raw MCD` `22.6%` FP on `FAC-13`, `GMM2 Joint` `23.7%` FP on `FAC-13`, `GMM2 OLS` `45.2%/23.0%`, `sump_proxy` `15.2%` FP on `FAC-06`, all failing cleanly).
Validation handles: Zero deterministic `1e-13` end-state checksums (`R312`), zero hub zero-virgin `A x = V` conservation oracles (`R313`), zero exogenous zero-treatment control loopholes (`R314`), and zero labeled training sets.
Forward window: Zero abrupt 2027 synthetic DGP break: 2027 Mandatory Continuous Containment Orders trigger directly from certified closed-2026 statutory compliance breaches.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Lagrangian 2D multi-mast back-trajectory plume-to-facility linkage (`S1`) | Arrival-time lag-0 straight-line upwind vector hitting real facilities `99.6%` of the time traces true origin (`L26`, `N29`) | `flanders_met_10min_2026.csv` + sequential two-station arrivals + `facility_operations_daily_2026.tsv` turnarounds | none | yes |
| Geodetic LiDAR topographic depression-overflow yard catchment routing (`S2`) | Euclidean nearest-drain Voronoi or global planar yard slope captures active chemical runoff (`L28`, `N30`) | `facility_site_lidar_dem_2026.tsv` + `site_stormwater_culverts_2026.ndjson` + `facility_storm_sump_logs_2026.csv` | none | yes |
| High-breakdown joint multivariate regression & scatter masking resistance (`S3`) | Classical Mahalanobis, OLS+MCD, or coordinate-wise IRLS+MCD unmasks off-regime process shifts (`L08`, `N35`) | `facility_multiparameter_cems_2026.csv` low-load stoichiometric core check + `flanders_met_10min_2026.csv` | none | yes |
| Villemonte submerged-weir backwater rating | Free-flow weir equation holds during high tide | Tidal reach gauge + weir crest elevation | 1-line plug-in formula once named; close to Arch 8 datum subtraction | no |
| Seveso tank-farm bund hydrostatic displacement | Gross bund volume equals net spill containment | `tank_footprint_m2` + `fail_closed_valve` table | telegraphed column arithmetic / MILP (`R299`/`R300`) | no |

## Stump factorial

Reflex route: Cleans all QA flags, interpolates single-mast met dropouts, harmonizes CET/UTC, excludes dredging/barge distractors, then runs lag-0 straight-line upwind attribution (`14, 11, 35`), Euclidean nearest-drain Voronoi (`11.85%, 11.85%, 38.81%`), and OLS + Classical Mahalanobis (`1.22%, 1.38%, 2.91%`), certifying the wrong MCCO roster (`FAC-01, FAC-05, FAC-06, FAC-08, FAC-09, FAC-11, FAC-12, FAC-13, FAC-14`, `10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Lagrangian 2D multi-mast curved-trajectory plume-to-facility linkage | stump | lag-0 straight-line upwind (`14, 11, 35`) | L26, N29 | drops `FAC-02, FAC-09`; flags `FAC-11, FAC-06` | still wrong roster (`35/100`) | no (fixed `-30 min` lag gives `13, 14, 35`, `0%` Step 1) |
| S2 Topographic depression-overflow watershed routing of active chemical yards | stump | nearest-drain Voronoi / planar (`11.85%, 11.85%, 38.81%`) | L28, N30 | drops `FAC-04, FAC-10`; flags `FAC-06` and others | still wrong roster (`35/100`) | no (raw no-fill D8 gives `12.59%, 16.15%, 29.04%`, `0%` Step 2) |
| S3 High-breakdown joint multivariate regression and scatter anomaly screening | stump | OLS + Classical Mah / IRLS+MCD (`1.22%, 1.38%, 2.91%`) | L08, N35 | drops `FAC-01, FAC-07` | still wrong roster (`35/100`) | no (`OLS + Fast-MCD` stays masked at `1.6%, 3.9%`, misses call) |
| J4 QA flag filtering, CET/UTC alignment, mast dropout interpolation, distractor scoping | reflex | raw uncleaned archive | R01 | same roster | same roster | yes (Layer-1 hygiene) |

## Open members

Direct route: `nearest` (`14, 20, 40`), `Voronoi` (`11.85%, 11.85%, 38.81%`), `univariate |Z|>3` (`1.10%, 2.00%, 0.12%`) -> certifies wrong MCCO roster (`10/100`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| FAC-02_kallo_plume | +13.0 above 26.0 | 3.0 | 14.0 | 14.0 | S1 |
| FAC-09_rieme_plume | +13.0 above 26.0 | 2.0 | 11.0 | 20.0 | S1 |
| FAC-11_hemiksem_plume | -9.0 below 24.0 | 1.0 | 35.0 | 40.0 | S1 |
| FAC-04_doel_uncontained | +14.04 above 15.0 | 1.70 | 11.85 | 11.85 | S2 |
| FAC-10_skw_uncontained | +10.33 above 15.0 | 1.19 | 11.85 | 11.85 | S2 |
| FAC-06_langer_uncontained | -9.96 below 15.0 | 2.69 | 38.81 | 38.81 | S2 |
| FAC-01_beveren_anom | +13.02 above 10.0 | 0.122 | 1.22 | 1.10 | S3 |
| FAC-07_evergem_anom | +9.00 above 10.0 | 0.500 | 1.38 | 2.00 | S3 |
| FAC-13_kieldrecht_anom | -5.15 below 10.0 | 0.364 | 2.91 | 0.12 | S3 |
