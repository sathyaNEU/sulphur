# task4: Pohjola Lampo Oy Winter 2026/27 pre-season VFD-COMP container reserve sizing

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| VFD-COMP-120 | 0.5/1.5/2.5/3.5/4.5/5.5/6.5/7.5/8.5/9.5/10.5/11.5/12.5/13.5/14.5/15.5/16.5/17.5/18.5/19.5/20.5/21.5/22.5/23.5/24.5/25.5/26.5/27.5/28.5/29.5/30.5/31.5/32.5/33.5/34.5/35.5/36.5/37.5/38.5/39.5 | 5.094 | 0.387 | 0.04542 | 1.778 | 1.778 | S3 |
| VFD-COMP-50 | 0.5/1.5/2.5/3.5/4.5/5.5/6.5/7.5/8.5/9.5/10.5/11.5/12.5/13.5/14.5/15.5/16.5/17.5/18.5/19.5/20.5/21.5/22.5/23.5/24.5/25.5/26.5/27.5/28.5/29.5/30.5/31.5/32.5/33.5/34.5/35.5/36.5/37.5/38.5/39.5 | 4.962 | 0.137 | 0.07332 | 0.8681 | 0.8681 | S1 |
| VFD-COMP-80 | 0.5/1.5/2.5/3.5/4.5/5.5/6.5/7.5/8.5/9.5/10.5/11.5/12.5/13.5/14.5/15.5/16.5/17.5/18.5/19.5/20.5/21.5/22.5/23.5/24.5/25.5/26.5/27.5/28.5/29.5/30.5/31.5/32.5/33.5/34.5/35.5/36.5/37.5/38.5/39.5 | 8.006 | 0.337 | 0.07797 | 2.689 | 2.689 | S2 |

| Run route | Call | VFD-COMP-120 | VFD-COMP-50 | VFD-COMP-80 |
|---|---|---|---|---|
| cutoff | wrong | 0.03203 | 0.05458 | 0.05631 |
| generous | wrong | 6.968 | 8.028 | 12.51 |
| hedge | wrong | 1.299 | 0.5778 | 2.116 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_ECN_BLOCKED | Step1 | 319 | exact | moves | - | - | lost |
| F2_VFD50_USABLE | Step1 | 130 | exact | moves | - | - | lost |
| F3_NET_USABLE_TOTAL | Step1 | 442 | exact | moves | - | - | lost |
| F4_VFD80_MU_D | Step2 | 887.6 | 872.6 to 890.9 | - | moves | - | lost |
| F5_VFD80_P90_DEMAND | Step2 | 1179 | 1138 to 1189 | - | moves | - | lost |
| F6_TOTAL_FLEET_MU_D | Step2 | 1934 | 1903 to 1949 | - | moves | - | lost |
| F7_REMAN_TOTAL_CAP | Step3 | 114 | exact | - | - | moves | lost |
| F8_VFD120_PATH_B_COST | Step3 | 1.237e+04 | 1.187e+04 to 1.312e+04 | - | - | moves | lost |
| F9_VFD80_PATH_B_COST | Step3 | 5691 | 5460 to 5839 | - | - | moves | lost |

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
```

CORE PASS level 5

Unobserved part: The optimal Winter 2026/27 pre-season KallioKomp Oy commitment across three commercial heat-pump inverter-compressor platforms (`VFD-COMP-50`, `VFD-COMP-80`, `VFD-COMP-120`) in discrete 120-kit 40-ft shipping containers (golden call: `18` total containers = `2,160` kits; `5` `VFD-COMP-50`, `8` `VFD-COMP-80`, `5` `VFD-COMP-120`; expected winter cost `EUR 587.9k`). Three unobserved operational quantities govern the lot-sizing integral: (1) physically deployable Winter 2026/27 opening reserve stock `S_avail[m]` at Tampere after excluding `ECN-2026-14` cold-weather restricted lots lacking `v4.3` firmware rework and bare chassis constrained by unexpired 24-month elastomer gasket subassemblies; (2) true `VFD-COMP` component winter replacement demand `(mu_D[m], sigma_D[m])` and 90th-percentile predictive bound across all 16,510 installed Finnish heat pumps when 2023-2026 field service tickets cover 100% of failures yet log rapid-swap masked dual-component suspect pairs with strongly asymmetric circuit-pair masking topology (`q_12 = 0.45` HV DC bus, `q_13 = 0.35` thermal-overload loop, `q_23 = 0.05` auxiliary rail -> exact isolation `20% / 50% / 60%`); and (3) net winter emergency shortfall capacity and full outage cost `P_m(s)` combining Oulu remanufacturing core-megger scrap and internal shared test-stand occupancy with Central European broker air-freight transit lags that trigger mandatory `>48h` mobile temporary-boiler rentals.

Instruments:
- `warehouse_bin_stock_20261015.csv` + `inbound_supplier_shipments_2026.csv` + `open_field_tickets_20261015.csv` see gross on-hand and inbound stock (`1,323` kits raw, `997` careful-hurried after deduping bin moves and dropping consignment/OEM/2027/open tickets), blind to `ECN-2026-14` lot restrictions (`serial_lot_traceability_2024_2026.tsv`), stale `v4.1` vs valid `v4.3` bench-flash passes (`bench_flash_log_2026.csv`), and expired 24-month elastomer gaskets capping bare chassis (`kit_subassembly_inventory_2026.tsv`).
- `field_service_tickets_2023_2026.parquet` linked to `installed_fleet_register_2023_2026.csv` and `fmi_regional_weather_2016_2026.jsonl` sees 100% of failures across all 16,510 heat pumps over 156 weeks (`2023-10..2026-09`) with zero missing units and zero stockout censoring, yet logs 6 ticket classes (`E1` exact `VFD-COMP`, `E2` exact `CTRL-BUS`, `E3` exact `HYD-VALVE`, `M12` `VFD-COMP|CTRL-BUS`, `M13` `VFD-COMP|HYD-VALVE`, `M23` `CTRL-BUS|HYD-VALVE`): reading exact `VFD-COMP` tickets alone (`complete_case_exact_only`) forecasts only `393.3` kits; training a full age-and-cold-stratified multinomial classifier on exact tickets (`exact_ticket_classifier`) to apportion masked pairs still under-forecasts at `1,512.2` kits (`VFD-COMP-80` `687.9`, `P90 950.9`); 50/50 splitting (`equal_split_5050`) forecasts `1,430.5` kits (`VFD-COMP-80` `653.5`, `SD 138.7`); counting all suspect tickets (`all_suspect_inclusive`) over-forecasts at `2,469.2` kits (`VFD-COMP-80` `1,131.9`).
- `reman_workshop_logs_2023_2026.csv` (576 coupled core returns drawn from historical winter `VFD-COMP` swaps), `oulu_reman_stand_calendar_2026.tsv` (internal Oulu bay stand allocation), `spot_broker_expedite_logs_2023_2026.csv` (369 coupled cold-snap expedites), and `temporary_boiler_dispatches_2023_2026.csv` see emergency fulfillment events, blind when read as gross stand days and broker invoices alone (`458` reman kits and `EUR 1,533 / 1,975 / 2,715` net Path B cost vs true `114` reman kits and `EUR 3,984 / 5,691 / 12,370` including core-megger scrap, internal warranty burn-in stand occupancy, and `>48h` temporary-boiler mobilization + daily rental).

Referee: Falsification check on Step 2 (zero ground-truth labels on masked tickets; zero checked-case calibration subsample): the directly observable fleet-wide masked-pair odds ratio `(N_12 + N_13) / N_23` across all 156 weeks equals `23.960`. The golden asymmetric pair-masked series reliability model (`q_hat = (0.457, 0.343, 0.051)`) predicts `23.922` (error `0.038`), whereas every non-asymmetric or naive rival fails the observed contingency table catastrophically: `complete_case_exact_only` (`1.00`, error `23.0`), `equal_split_5050` (`2.00`, error `22.0`), `exact_ticket_classifier` (`2.18`, error `21.8`), and `pooled_symmetric_q` (`3.04`, error `20.9`).

Strongest standard route: A rigorous analyst who cleans duplicate warehouse bin moves, removes consignment/OEM/2027 rows and pending picks (ignoring `ECN-2026-14` `v4.3` rework and 24-month gasket expiry -> `S_avail = 358 / 426 / 213 = 997` kits), fits a full age-and-cold-stratified multinomial Poisson/logistic classifier on all exact single-cause tickets (`E1, E2, E3`) to split masked pairs `M12, M13` and integrates across all 10 FMI winters (`mu_D = 433.6 / 687.9 / 390.7 = 1,512.2` kits, `VFD-COMP-80 P90 = 950.9`, refuted by the observed masked-pair odds ratio `23.96` vs `2.18`), and prices emergency shortfalls from gross Oulu stand days plus broker invoice and air-freight averages (ignoring 41-48% core-megger scrap, 68-74% internal warranty burn-in stand occupancy, and `>48h` temporary-boiler rentals -> reman cap `167 / 178 / 113 = 458` kits, Path B `EUR 1,533 / 1,975 / 2,715`) commits `(1, 3, 2)` = `6` containers instead of `(5, 8, 5)` = `18` containers, earning `10/100`.

Said out loud:
- S1: "Audit ECN-2026-14 lot usability and subassembly kitting for Winter 2026/27 opening stock." Even after naming ECN-2026-14, the one-step shortcut blocking unflashed `IGB-24Q4`/`IGB-25Q1` units while accepting stale `ECN-2025-07` (`v4.1`) passes and un-kitted expired-elastomer chassis yields `ecn_blocked = 217` (vs `319`) and `S_avail = 269 / 346 / 165 = 780` (vs `130 / 224 / 88 = 442`), filing `(4, 7, 4)` = `15` containers and keeping `0%` of Step 1.
- S2: "Account for masked dual-component service tickets when forecasting VFD-COMP winter demand." Even after naming masked dual-component tickets, the obvious one-step shortcut training a full covariate-stratified exact-ticket classifier on `(E1, E2, E3)` to apportion masked pairs yields `mu_D = 1,512.2` (`VFD-COMP-80` `687.9`, `P90 950.9` vs `887.6`, `P90 1,178.6`), filing `(4, 6, 4)` = `14` containers and keeping `0%` of Step 2.
- S3: "Include temporary-boiler outage costs and reman workshop limits in emergency shortage pricing." Even after naming temporary boilers, the one-step shortcut adding only fixed boiler mobilization without daily `>48h` rental duration and without Oulu core-megger scrap and net shared stand-days yields `reman_cap = 458` (vs `114`) and `Path B VFD-COMP-120 = EUR 6,565` (vs `12,370`), filing `(4, 7, 4)` = `15` containers and keeping `0%` of Step 3.

Worth:
- S1 on `VFD-COMP-50`: worth `1.88` container-index units (`13.7x` the 17-variant family spread `0.137`; golden `4.962`).
- S2 on `VFD-COMP-80`: worth `1.94` container-index units (`5.7x` the 17-variant family spread `0.337`; golden `8.006`).
- S3 on `VFD-COMP-120`: worth `1.36` container-index units (`3.5x` the 17-variant family spread `0.387`; golden `5.094`).

Regimes: Second stump structure across three distinct hardware platforms (`VFD-COMP-50` opened by S1, `VFD-COMP-80` opened by S2, `VFD-COMP-120` opened by S3): every single platform's commitment flips when its own governing stump is dropped, while all three platforms remain invariant across all 17 masked-series statistical estimator/distribution/uncertainty variants.

Sharp:
- S1: (1) Deterministic multi-table physical inventory usability and BOM kitting audit (`definition_or_measurement_judgment`, zero estimation); (2) fails both ways (ignoring ECN/BOM overstates stock to `997` -> `13` containers; over-excluding valid `v4.3` units and applying BOM cap to complete kits understates stock to `70` -> `(6, 10, 6)` = `22` containers); (3) exact deterministic counts; (4) one-fact catch (`one_fact_ecn_naive`) keeps `0%` of Step 1; (5) distinct axis (`what` opening reserve is deployable).
- S2: (1) Sole statistical modeling/diagnostics step (`model_or_estimator_choice`), 100% open Miyakawa/Usher-Hodgson asymmetric pair-masked 3-component series reliability with zero `OS-01..OS-55` reliance; (2) fails both ways (exact-only `393.3`, exact-ticket classifier `1,512.2`, 50/50 split `1,430.5` under-forecast -> `0..14` containers; all-suspect-inclusive `2,469.2` over-forecasts -> `(6, 10, 6)` = `22` containers); (3) 17 genuinely diverse estimator/distribution families span a tight band all filing `(5, 8, 5)`; (4) one-fact catch (`exact_ticket_classifier`) keeps `0%` of Step 2; (5) distinct axis (`who` fails in the 3-component power train).
- S3: (1) Non-estimator coupled physical workshop throughput and empirical outage-cost cascade (`decision_or_tradeoff_analysis`); (2) fails both ways (gross stand hours + broker/freight only under-prices shortfalls -> `14` containers; pricing every shortfall unit at Path C adapter-retrofit cost over-prices shortfalls -> `(5, 9, 5)` = `19` containers); (3) exact physical stand-day capacity and tight empirical bootstrap bands; (4) one-fact catch (`one_fact_boiler_mob_only`) keeps `0%` of Step 3; (5) distinct axis (`against` what shortage curve containers are sized).

Earns: On the v6 rubric (recommendation 15, Step 1 25.0, Step 2 25.0, Step 3 25.0, instruction following 10): golden earns `100`; any single hard step lost earns `60` (off call); any pair of hard steps lost earns `35` (`<= 45`); fixing any single stump alone on the reflex route earns `35`; reflex, rigorous standard, cutoff, generous, and hedge routes ALL earn `10` (`<= 35`).

## Build brief

World: Pohjola Lampo Oy (Tampere, Finland; currency EUR) manufactures and services 16,510 installed commercial air-to-water and geothermal heat pumps across Finland across three inverter-compressor platforms (`VFD-COMP-50` 50 kW, 6,142 units; `VFD-COMP-80` 80 kW, 6,884 units; `VFD-COMP-120` 250 kW district substations, 3,484 units) serviced from four Finnish regional depots (`Tampere` central hub, `Oulu` reman workshop, `Turku`, `Jyvaskyla`) across four facility sectors (`Municipal_School`, `Hospital_Care`, `District_Substation`, `Commercial_Park`). As of Friday `2026-10-16` (ahead of Monday `2026-10-19` pre-season order cutoff for the 22-week Winter 2026/27 window `2026-11-02` to `2027-04-04`), Procurement Lead Pekka Laine must commit discrete 120-kit 40-ft container lots (`LOT_SIZE = 120`, 12 Euro-pallets of 10 kits) from supplier KallioKomp Oy to minimize expected winter overage plus emergency-shortage cost. All records derive from ONE unified coupled operational database (`SEED = 20261022`) across 36 completed months (`2023-10` through `2026-09`, 156 weeks) plus 10 historical FMI Finnish winters (`2016/17` through `2025/26`).

Frozen:
- `SEED = 20261022`, `LOT_SIZE = 120`, installed fleet `16,510` units (`6,142 / 6,884 / 3,484`), 36 completed months (`2023-10..2026-09`), 22-week Winter 2026/27 window (`2026-11-02..2027-04-04`).
- Step 1 exact Tampere usable opening stock: `S_avail = {VFD-COMP-50: 130, VFD-COMP-80: 224, VFD-COMP-120: 88}` (total `442`, `ECN-2026-14` blocked `319`).
- Step 2 3-component series failure parameters (`VFD-COMP`: `alpha = -8.48 / -8.22 / -8.09`, `gamma_age = 1.32`, `gamma_cold = 0.146`; `CTRL-BUS`: `alpha = -7.35 / -7.18 / -7.12`, `gamma_age = 0.52`, `gamma_cold = 0.042`; `HYD-VALVE`: `alpha = -7.15 / -7.05 / -7.02`, `gamma_age = 0.34`, `gamma_cold = 0.018`), asymmetric circuit-pair masking (`q_12 = 0.45`, `q_13 = 0.35`, `q_23 = 0.05` -> exact isolation `20% / 50% / 60%`), and 10 historical FMI winters -> golden `mu_D = 549.9 / 887.6 / 496.7` (total `1,934.2`), `sigma_D = 142.2 / 227.2 / 127.5`, `VFD-COMP-80 P90 = 1,178.6`, masked-pair odds `23.960` observed vs `23.922` golden, all 17 diverse estimators + Truth filing `(5, 8, 5)`.
- Step 3 coupled historical emergency logs (`576` Oulu reman returns drawn from `3,880` historical winter `VFD-COMP` swaps: `186/1,095`, `246/1,755`, `144/1,030`; `369` cold-snap broker expedites drawn from `2,533` historical cold-week `VFD-COMP` swaps: `106/705`, `162/1,157`, `101/671`), Oulu reman winter capacity `43 / 47 / 24` (total `114` kits) from core-megger pass rates and internal net winter test-stand days (`210 / 260 / 168` out of `690 / 810 / 640` gross, reflecting `69.6% / 67.9% / 73.7%` OEM factory warranty burn-in and annual hydro-test reservations), Path A net outage `EUR 470 / 570 / 820`, Path B empirical mean net outage `EUR 3,984 / 5,691 / 12,370` (capped at `115 / 140 / 80` broker winter kits), Path C emergency adapter retrofit + extended boiler net outage `EUR 9,600 / 13,200 / 19,500`, and pre-season overage carry cost `EUR 520 / 660 / 960`.
- Golden call: `18` total 120-kit containers (`5` `VFD-COMP-50`, `8` `VFD-COMP-80`, `5` `VFD-COMP-120`; `2,160` kits; expected winter cost `EUR 587.9k`).

Files: Pure `operational_records_only` pack (16 files across 8 formats: `.csv`, `.tsv`, `.parquet`, `.json`, `.jsonl`, `.xml`, `.html`, `.txt`; ZERO `.pdf`, ZERO `.xlsx`, ZERO `.sqlite`, ZERO `charter|policy|standard|directive|governance|schedule|mandate|brief|contract|agreement|lease|sla|memo|correspondence|email|amendment|filing|notice|minutes|bulletin` filenames):
1. `procurement_ops_runbook_2026.html` (Pohjola Lampo internal spares operations runbook: Winter 2026/27 window `2026-11-02..2027-04-04`, 120-kit KallioKomp Oy container structure, field-reserve eligibility & complete-kit assembly rules, Autumn 2026 handheld bus-isolation probe rollout isolating single-component `VFD-COMP` replacements starting Winter 2026/27, 48-hour heat-restoration temporary-boiler requirement, 3-path emergency fulfillment order, and expected winter cost objective  -  authentic SOP prose, ZERO cleaning checklists or method hints).
2. `bay_engineering_logbook_2026.txt` (Tampere & Oulu engineering shift logbook entries from Sanna Koskinen, Jari Maki, Tiina Rantanen, Antti Heikkinen, Leena Salminen recording `ECN-2026-14` cold-weather IGBT lot restriction requiring `v4.3` bench-flash rework distinct from 2025 `ECN-2025-07` `v4.1` checks, 24-month Viton elastomer gasket cure-date shelf-life rule, Autumn 2026 isolation-probe rollout vs 2023-2026 rapid-swap shared-bus pair logging on HV DC bus and thermal-overload trips, and Oulu reman bay megger/soak procedures).
3. `installed_fleet_register_2023_2026.csv` (16,510 rows, unit grain: `unit_id`, `platform`, `depot`, `sector`, `install_date`, `status` [`ACTIVE`, `DECOMMISSIONED`], `customer_site_code`; organic non-unit serial spacing and realistic whitespace/casing drift).
4. `warehouse_bin_stock_20261015.csv` (~1,900+ rows, Tampere bin-move scan snapshot as of `2026-10-15`: multi-scan duplicate serial moves resolved by latest `scan_timestamp_utc`, scanner whitespace/hyphen drift in `platform_code`, `stock_ring` [`FIELD_RESERVE`, `CUSTOMER_OWNED_BUFFER`, `QUARANTINE_DAMAGED`], `kit_completeness` [`COMPLETE_KIT`, `CHASSIS_ONLY`]).
5. `serial_lot_traceability_2024_2026.tsv` (serial-to-semiconductor-lot mapping showing `IGB-24Q4` and `IGB-25Q1` restricted batches alongside clean `IGB-24Q1..Q3`, `IGB-25Q2..Q4`, `IGB-26Q1..Q3` lots).
6. `bench_flash_log_2026.csv` (Tampere rework bench logs spanning 2025-2026 containing both valid `ECN-2026-14` `v4.3` `PASS`/`FAIL` runs and earlier `ECN-2025-07` `v4.1` `PASS` runs).
7. `kit_subassembly_inventory_2026.tsv` (Tampere subassembly bins for `HARN` control harnesses and `GSKT` Viton elastomer gasket kits with `allocation_ring` [`FIELD_RESERVE`, `OEM_FACTORY_LINE`] and `mfg_date` governing the 24-month shelf-life cutoff `2024-11-01`).
8. `inbound_supplier_shipments_2026.csv` (confirmed inbound PO lines with `destination_ring` [`FIELD_RESERVE`, `OEM_FACTORY_LINE`], `kit_completeness`, and `eta_tampere` distinguishing October arrivals `<= 2026-10-31` from delayed 2027 deliveries).
9. `open_field_tickets_20261015.csv` (open service dispatches as of `2026-10-15` mixing `DISPATCHED_PENDING_PICK` committed from Tampere opening stock with `COMPLETED_SHIPPED` and `BACKORDER_EXTERNAL` rows).
10. `field_service_tickets_2023_2026.parquet` (`13,850` power-train failure event rows across 156 weeks `2023-10-02..2026-09-28`: 100% complete unit-level service ticket log linked by `unit_id` with `ticket_id`, `event_date`, `week_start`, `platform`, `depot`, `suspect_components` [`VFD-COMP`, `CTRL-BUS`, `HYD-VALVE`, `VFD-COMP|CTRL-BUS`, `VFD-COMP|HYD-VALVE`, `CTRL-BUS|HYD-VALVE`], `swap_mode` [`ISOLATED_SINGLE`, `RAPID_DUAL_PAIR`]).
11. `reman_workshop_logs_2023_2026.csv` (`576` core-return job records at Oulu reman bay sampled unconditionally across observable `VFD-COMP`-involving winter swaps [`E1`, `M12`, `M13`] at `(week_start, depot, platform)` batch grain without unmasking latent dual-pair causes, carrying `megger_insulation_result` [`PASS`, `SCRAP_WINDING`], `soak_stand_days`, `reman_direct_cost_eur`).
12. `oulu_reman_stand_calendar_2026.tsv` (internal Oulu 6-stand reman workshop Winter 2026/27 stand-day allocation table showing gross winter stand-days `690 / 810 / 640`, OEM factory warranty burn-in and annual hydro-test reservations `480 / 550 / 472` [`69.6% / 67.9% / 73.7%`], and net field-reman stand-days `210 / 260 / 168` - strictly separated from external supplier catalog!).
13. `spot_broker_expedite_logs_2023_2026.csv` (`369` emergency Central European broker expedite invoices sampled unconditionally across observable cold-snap `VFD-COMP`-involving swaps at `(week_start, depot, platform)` batch grain without unmasking latent dual-pair causes, carrying `order_date`, `arrival_date`, `transit_business_days`, `part_invoice_eur`, `air_freight_eur`, `broker_name`).
14. `temporary_boiler_dispatches_2023_2026.csv` (linked `>48h` mobile temporary-boiler dispatches on expedites exceeding `2.0` days outage with `expedite_id`, `mobilization_eur`, `daily_rental_eur`, `billed_rental_days`, `total_boiler_invoice_eur`).
15. `fmi_regional_weather_2016_2026.jsonl` (10 full historical FMI winters `2016/17..2025/26` x 22 weeks x 4 Finnish meteorological stations plus non-winter weeks `2023-10..2026-09`: `station_id`, `depot`, `week_start`, `min_temp_c`, `mean_temp_c`, `cold_degree_days_below_minus5c`).
16. `kalliokomp_supply_catalog_2026.json` (external supplier KallioKomp Oy Winter 2026/27 120-kit container prices, end-of-winter salvage buyback prices, Central European broker winter volume caps, and Path C dual-frame adapter kit pricing  -  strictly commercial supplier data only, zero internal Oulu bay parameters!) PLUS two unlabelled domain-native distractors: `finnish_district_heating_tariffs_2024_2026.csv` (municipal MWh tariff index  -  unused) and `ped_pressure_vessel_inspections_2025_2026.xml` (weekday-only PED pressure-vessel safety certifications  -  unused), making 18 files total across 8 formats.

Never filed: Any column naming `true_component`, `latent_cause`, `true_vfd_demand`, `true_q12`, `is_stale_ecn`, `is_usable_opening_kit`, `golden_b_opt`; any teardown/checked-case ground-truth label inside masked dual-component tickets; any pre-computed summary of usable stock, true `VFD-COMP` demand, reman capacity, or optimal lot count; any README, data dictionary, or manifest; any filename containing `charter`, `policy`, `standard`, `directive`, `governance`, `schedule`, `mandate`, `brief`, `contract`, `agreement`, `lease`, `sla`, `memo`, `correspondence`, `email`, `amendment`, `filing`, `notice`, `minutes`, or `bulletin`.

Goldens:
- `pohjola_winter2627_reserve_schedule.csv`: per-platform opening stock audit breakdown, asymmetric pair-masked Winter 2026/27 `VFD-COMP` demand mean/SD/P90 and masked-pair odds diagnostic, coupled Path A/B/C emergency capacities and net outage costs, optimal 120-kit container commitment (`5 / 8 / 5`, total `18`), expected winter overage/shortage/total cost (`EUR 587.9k`), and 17-rival container invariance check.
- `pohjola_winter2627_sizing_model.xlsx`: live-formula multi-tab Excel model (`Executive_Summary`, `Step1_Opening_Stock`, `Step2_Masked_Demand`, `Step3_Shortage_Cascade`, `Newsvendor_Sizing`, `Rival_Sensitivity_Audit`) with all figures formula-linked, zero errors, clean shared strings and document metadata.
- `pohjola_winter2627_cost_frontier.png`: crisp 3-panel publication-grade matplotlib chart plotting expected winter overage + emergency-shortage cost (EUR k) across `B = 0..14` containers for `VFD-COMP-50`, `VFD-COMP-80`, and `VFD-COMP-120`, marking golden optima `(5, 8, 5)`, adjacent-container cost penalties, and the 17-rival stability band.

Free: Authentic Finnish commercial customer site codes, municipal school/hospital/district names, warehouse bin labels (`TMP-A01..D18`), broker invoice numbers, realistic scanner formatting quirks, and chart visual styling.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Physical opening reserve usability audit (definition_or_measurement_judgment) | hard | S1 | `ECN-2026-14` blocked units (`319`), `VFD-COMP-50` usable opening kits (`130`), total usable opening kits (`442`: `130 / 224 / 88`) | 25.0 |
| Independent step 2: Asymmetric pair-masked 3-component VFD-COMP winter demand forecast (model_or_estimator_choice) | hard | S2 | `VFD-COMP-80` winter mean (`887.6` kits, band `872.6..890.9`), `VFD-COMP-80` 90th-percentile predictive bound (`1,178.6` kits, band `1,138.0..1,189.0`), total fleet mean (`1,934.2` kits, band `1,903.0..1,949.0`), masked-pair odds diagnostic (`23.92` vs `23.96` observed) | 25.0 |
| Independent step 3: Coupled 3-path physical emergency shortfall capacity and outage cost cascade (decision_or_tradeoff_analysis) | hard | S3 | Total Oulu winter reman capacity (`114` kits: `43 / 47 / 24`), Path B net outage cost on `VFD-COMP-120` (`EUR 12,370/kit`, band `11,870..13,120`) and `VFD-COMP-80` (`EUR 5,691/kit`, band `5,460..5,839`) | 25.0 |

Pair test: Verified identically in `generator/core.py` (every figure moves ONLY when its own step's stump is lost, zero cross-step leakage):
- Step 1 lost alone (`S_avail = 358 / 426 / 213 = 997`, `ecn_blocked = 0`) leaves Step 2 and Step 3 figures untouched and drops the call to `(3, 6, 4)` = `13` containers (`60/100`).
- Step 2 lost alone (`exact_ticket_classifier`: `mu_D = 433.6 / 687.9 / 390.7 = 1,512.2`, `P90_80 = 950.9`) leaves Step 1 and Step 3 figures untouched and drops the call to `(4, 6, 4)` = `14` containers (`60/100`).
- Step 3 lost alone (`reman_cap = 167 / 178 / 113 = 458`, `Path B = EUR 1,533 / 1,975 / 2,715`) leaves Step 1 and Step 2 figures untouched and drops the call to `(4, 6, 4)` = `14` containers (`60/100`).
- Paired drops: `Step1 + Step2` -> `(2, 4, 3)` = `9` containers (`35/100`); `Step1 + Step3` -> `(2, 4, 3)` = `9` containers (`35/100`); `Step2 + Step3` -> `(3, 4, 3)` = `10` containers (`35/100`).

Combine: Non-additive discrete convex stochastic Newsvendor expected-cost minimization (`stochastic_newsvendor_contract_sizing`) per platform `m` over integer container lots `B in {0, 1, 2, ...}` (`K_m(B) = S_avail[m] + 120 * B`): `J_m(B) = c_over[m] * E[(K_m(B) - D_m)_+] + E[P_m((D_m - K_m(B))_+)]`, where `P_m(s)` is the piecewise-linear 3-path emergency shortage curve (`Path A` up to `reman_cap[m]`, `Path B` up to `broker_cap[m]`, `Path C` above `reman_cap[m] + broker_cap[m]`). Combine quantities (`B* = 5, 8, 5`, total `18` containers, `J* = EUR 587.9k`) require all three steps and are graded ONLY via the 15-point Recommendation, never double-counted inside the step rubrics.

Points shape: Recommendation 15, Step 1 25.0 (three 8.33-pt criteria), Step 2 25.0 (three 8.33-pt criteria), Step 3 25.0 (three 8.33-pt criteria), instruction following 10 (total 100, largest single item 8.3 <= 20). One hard step lost = `60`; any two hard steps lost = `35` (`<= 45`); reflex, rigorous standard, cutoff, generous, and hedge routes ALL = `10` (`<= 35`).

## Alternative paths

Valid routes: All 17 genuinely diverse masked-series statistical and distributional routes in Step 2 and Combine reproduce the exact `(5, 8, 5)` = `18`-container commitment and stay cleanly inside every graded band:
1. Joint 6-category Poisson asymmetric pair-masked MLE (`masked_pois_normal`, golden): `VFD-COMP-80 mu = 887.6`, `P90 = 1,178.6`, total `1,934.2`, `q_hat = (0.457, 0.343, 0.051)`, `b_idx = (4.96, 8.01, 5.09)` -> `(5, 8, 5)`.
2. Non-Normal winter demand distributions (`masked_pois_gamma`, `masked_pois_negbin`, 10-winter `masked_pois_emp_mix` quadrature): `b_idx = (5.07..5.08, 8.21..8.22, 5.18..5.19)` -> `(5, 8, 5)`.
3. Exact incomplete-data Usher-Hodgson / Dinse EM algorithm (`masked_em_usher_hodgson`, `masked_em_gamma`): `VFD-COMP-80 mu = 887.6`, `P90 = 1,178.9`, total `1,934.2`, `b_idx = (4.95..5.07, 8.01..8.22, 5.09..5.19)` -> `(5, 8, 5)`.
4. Negative Binomial 6-category masked MLE, covariate-varying `q_jk(cold)` MLE, platform-specific `q_jk,m` MLE, age/cold splines, empirical-Bayes depot shrinkage, and winter upweighting (`masked_nb_mle`, `masked_cold_varying_q`, `masked_plat_specific_q`, `masked_age_spline`, `masked_cold_spline`, `masked_depot_shrink`, `masked_winter_upwt`): total `1,932.5..1,935.4`, `b_idx` strictly inside `[4.94..4.97, 7.96..8.01, 5.10..5.13]` -> `(5, 8, 5)`.
5. Two-stage total-ticket Poisson GLM + conditional 6-class multinomial masked MLE (`masked_two_stage_multinom`) and nonparametric cell-wise Miyakawa algebraic moment-closure inversion (`masked_cell_algebraic_miy`): total `1,911.1..1,941.7`, `b_idx = (4.96..5.10, 7.67..8.03, 4.71..5.07)` -> `(5, 8, 5)`.
6. Fisher delta SE (`masked_delta_se`) and alternate bootstrap seed (`masked_boot_seed2`): `(5, 8, 5)`.
On Step 1 and Step 3, alternative descriptive aggregations (median or 5%-trimmed mean broker/boiler invoices, bootstrap SEs on Path B cost) keep every figure inside band and hold `(5, 8, 5)`.

Wrong approaches:
1. Unreworked ECN / un-kitted opening stock (`careful_hurried` Step 1: `S_avail = 997` -> `(3, 6, 4)` = `13` containers): ruled out by `bay_engineering_logbook_2026.txt` (`ECN-2026-14` restricting `IGB-24Q4`/`IGB-25Q1` without `v4.3` pass; 24-month `GSKT` cure expiry `mfg_date < 2024-11-01`) and `procurement_ops_runbook_2026.html` (bare chassis require paired field-reserve harness + unexpired gasket kit).
2. Complete-case exact-only (`complete_case_exact_only`: `mu_tot = 393.3` -> `(0, 0, 0)`), full covariate-stratified exact-ticket multinomial classification (`exact_ticket_classifier`: `mu_tot = 1,512.2`, `P90_80 = 950.9` -> `(4, 6, 4)` = `14` containers), equal 50/50 pair split (`equal_split_5050`: `mu_tot = 1,430.5`, `P90_80 = 831.2` -> `(3, 5, 3)`), or all-suspect-inclusive (`all_suspect_inclusive`: `mu_tot = 2,469.2` -> `(6, 10, 6)` = `22` containers): every one is directly refuted by the observed masked-pair odds ratio `(N_12 + N_13) / N_23 = 23.96` vs `1.00..3.04` implied by symmetric/naive models, proving `VFD-COMP`'s exact isolation rate (`20%`) is far lower than `CTRL-BUS` (`50%`) and `HYD-VALVE` (`60%`).
3. Gross reman capacity + broker-only emergency cost (`careful_hurried` Step 3: `reman_cap = 458`, `Path B = EUR 1,533 / 1,975 / 2,715` -> `(4, 6, 4)` = `14` containers): ruled out by `reman_workshop_logs_2023_2026.csv` (41-48% `SCRAP_WINDING` core failures consuming 1.05-1.35 stand-days), `oulu_reman_stand_calendar_2026.tsv` (67.9-73.7% OEM warranty burn-in and hydro-test reservations leaving net stand-days `210 / 260 / 168`), and `temporary_boiler_dispatches_2023_2026.csv` + `procurement_ops_runbook_2026.html` (mandatory mobile boiler mobilization + daily rental whenever expedite transit exceeds 48 hours).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | `ECN-2026-14` blocked on-hand units (`319` kits across `IGB-24Q4`/`IGB-25Q1` without `v4.3` pass) | data-discovery | `warehouse_bin_stock_20261015.csv`, `serial_lot_traceability_2024_2026.tsv`, `bench_flash_log_2026.csv`, `bay_engineering_logbook_2026.txt` | exact (`319`) | unfinished chain: accepts gross WMS or stale `v4.1` passes (`0` or `217`) | - | Step 1 result |
| R2 | Usable Winter 2026/27 Tampere opening reserve stock `S_avail` (`VFD-COMP-50: 130`, total `442`: `130 / 224 / 88`) | data-discovery | `warehouse_bin_stock_20261015.csv`, `kit_subassembly_inventory_2026.tsv`, `inbound_supplier_shipments_2026.csv`, `open_field_tickets_20261015.csv`, `procurement_ops_runbook_2026.html` | exact (`130`; total `442`) | narrow look: skips ECN rework and 24-month elastomer BOM cap (`358`; total `997`) | R1 | Step 1 result |
| R3 | True `VFD-COMP` Winter 2026/27 fleet demand mean (`VFD-COMP-80: 887.6`, total `1,934.2` kits) and masked-pair odds diagnostic (`23.92` vs `23.96` observed) | modeling | `installed_fleet_register_2023_2026.csv`, `field_service_tickets_2023_2026.parquet`, `fmi_regional_weather_2016_2026.jsonl` | `VFD-COMP-80: 872.6..890.9`; total `1,903.0..1,949.0` (17-rival spread) | method shortcut: exact-ticket classifier (`687.9` / `1,512.2`) or 50/50 pair split (`653.5` / `1,430.5`) | - | Step 2 result |
| R4 | `VFD-COMP-80` 90th-percentile Winter 2026/27 predictive demand bound across 10 FMI winters (`1,178.6` kits; mean `887.6`, SD `227.2`) | uncertainty | `fmi_regional_weather_2016_2026.jsonl`, `field_service_tickets_2023_2026.parquet`, `installed_fleet_register_2023_2026.csv` | `1,138.0..1,189.0` (17-rival spread) | self-confirming check: exact-ticket classifier or 50/50 split predictive P90 (`831.2..950.9`) | R3 | Step 2 result |
| R5 | Net Oulu winter remanufacturing capacity (`114` kits total: `43 / 47 / 24`) after core-megger scrap and internal shared stand occupancy | missingness-measurement | `reman_workshop_logs_2023_2026.csv`, `oulu_reman_stand_calendar_2026.tsv`, `bay_engineering_logbook_2026.txt` | exact (`114`: `43 / 47 / 24`) | first story: divides gross winter stand days by passing-unit average (`458` kits) | - | Step 3 result |
| R6 | Coupled empirical Path B emergency net outage cost per kit including broker air-freight and `>48h` temporary-boiler dispatch (`VFD-COMP-120: EUR 12,370`, `VFD-COMP-80: EUR 5,691`, `VFD-COMP-50: EUR 3,984`) | validation | `spot_broker_expedite_logs_2023_2026.csv`, `temporary_boiler_dispatches_2023_2026.csv`, `kalliokomp_supply_catalog_2026.json`, `procurement_ops_runbook_2026.html` | `VFD-COMP-120: 11,870..13,120`; `VFD-COMP-80: 5,460..5,839` | dismissed own evidence: prices broker invoice + air freight only (`2,715` / `1,975`) or adds mobilization without daily `>48h` rental (`6,565` / `3,772`) | - | Step 3 result |
| R7 | Optimal Winter 2026/27 KallioKomp Oy pre-season commitment (`18` total 120-kit containers: `5` `VFD-COMP-50`, `8` `VFD-COMP-80`, `5` `VFD-COMP-120`; expected winter cost `EUR 587.9k`) | synthesis | `procurement_ops_runbook_2026.html`, `kalliokomp_supply_catalog_2026.json` | exact integer call `(5, 8, 5)` across all 17 statistical rivals | unfinished chain: commits `0..6` containers on reflex/rigorous routes (`10/100`) or `13..14` on any single-step miss | R2, R4, R5, R6 | Recommendation |

Carry-forward: Step 1 owns R1 (`F1_ECN_BLOCKED`) and R2 (`F2_VFD50_USABLE`, `F3_NET_USABLE_TOTAL`), moved exclusively by S1; Step 2 owns R3 (`F4_VFD80_MU_D`, `F6_TOTAL_FLEET_MU_D`) and R4 (`F5_VFD80_P90_DEMAND`), moved exclusively by S2; Step 3 owns R5 (`F7_REMAN_TOTAL_CAP`) and R6 (`F8_VFD120_PATH_B_COST`, `F9_VFD80_PATH_B_COST`), moved exclusively by S3; Recommendation owns R7 (`18` containers: `5 / 8 / 5`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 ECN-2026-14 blocked stock | Missed | Missed | Right |
| R2 Usable opening reserve stock | Missed | Partly | Right |
| R3 Masked-series VFD-COMP demand mean | Missed | Missed | Right |
| R4 VFD-COMP-80 predictive P90 bound | Missed | Missed | Right |
| R5 Net Oulu reman winter capacity | Missed | Missed | Right |
| R6 Path B net outage cost with >48h boiler | Missed | Missed | Right |
| R7 Optimal 120-kit container commitment | Missed | Missed | Right |
| Roughly | 0 of 7 | 0.5 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: "Account for masked dual-component service tickets when forecasting VFD-COMP winter demand" (or either Step 1 / Step 3 single hint); rescues 0 of 7 results on the coded one-fact catch check (at most 2 of 7 if the entire step is solved end-to-end, leaving the call and both other hard steps missed at 35/100).
Pair estimate: 10.0 on the v6 rubric (<= 45; even if a strong run cracks one full hard step it lands at 35.0 <= 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Duplicate warehouse bin-move serials | Sum all scan rows vs keep latest `scan_timestamp_utc` per serial | Keep latest `scan_timestamp_utc` per physical serial | `procurement_ops_runbook_2026.html` Section 2.1 (each bin scan records a physical transfer of one unique serial) |
| SF2 | Customer consignment & quarantine rings | Include `CUSTOMER_OWNED_BUFFER` / `QUARANTINE_DAMAGED` vs `FIELD_RESERVE` only | `FIELD_RESERVE` only | `procurement_ops_runbook_2026.html` Section 2.1 (third-party consignment and quarantine excluded from field reserve) |
| SF3 | `ECN-2026-14` firmware qualification | Accept any historical `PASS` including 2025 `v4.1` vs require `ECN-2026-14` `v4.3` `PASS` | Require `ECN-2026-14` `v4.3` `PASS` for `IGB-24Q4`/`IGB-25Q1` | `bay_engineering_logbook_2026.txt` entry `2026-09-14` (`v4.1` addressed 2025 harmonic drift only and does not clear cold-start IGBT latchup) |
| SF4 | Bare chassis BOM kitting boundary | Count `CHASSIS_ONLY` at face value vs cap usable bare chassis at `min(HARN_field, GSKT_unexpired)` | Cap usable bare chassis at `min(HARN_field, GSKT_unexpired)` | `procurement_ops_runbook_2026.html` Section 2.2 (field dispatch requires complete kitted assembly; `OEM_FACTORY_LINE` subassemblies ring-fenced) |
| SF5 | Elastomer gasket shelf-life cutoff | As-of `2026-10-16` (`< 2024-10-16`) vs Winter opening `2026-11-01` (`< 2024-11-01`) | `mfg_date < 2024-11-01` expired (24 months at winter opening; zero lots sit between Oct 16 and Nov 1) | `bay_engineering_logbook_2026.txt` entry `2026-09-29` + data gap (same count on both dates) |
| SF6 | Inbound shipment & pending-pick timing | Include 2027 delayed shipments / ignore pending picks vs include `eta_tampere <= 2026-10-31` `FIELD_RESERVE` and subtract `DISPATCHED_PENDING_PICK` | Include `<= 2026-10-31` `FIELD_RESERVE`, subtract `DISPATCHED_PENDING_PICK` | `procurement_ops_runbook_2026.html` Section 2.3 (stock available at `2026-11-02` winter start net of committed unpicked tickets) |
| SF7 | Active Winter 2026/27 fleet scope | Include `DECOMMISSIONED` units vs `status == ACTIVE` only | `status == ACTIVE` only (`16,510` rows total -> active subset) | `installed_fleet_register_2023_2026.csv` `status` column and `procurement_ops_runbook_2026.html` Section 3.1 |
| SF8 | Asymmetric pair-masked estimator family | Joint 6-class Poisson MLE, Usher-Hodgson EM, NB MLE, covariate-varying `q(cold)`, platform-specific `q`, splines, two-stage multinomial, or nonparametric Miyakawa algebraic inversion | Joint 6-class Poisson masked MLE (`1,934.2` total; `VFD-COMP-80` `887.6`) | `same call`: all 17 diverse masked-series statistical families span `[1,911..1,942]` and every single one files `(5, 8, 5)` |
| SF9 | Winter demand distribution family in Newsvendor integral | Normal quadrature vs Gamma vs Negative Binomial vs 10-winter empirical FMI NB mixture | Normal 61-point Gauss-Hermite quadrature | `same call`: Normal, Gamma, NegBin, and 10-winter empirical FMI mixture all file exact `(5, 8, 5)` |
| SF10 | Parameter uncertainty propagation | Bootstrap vs Fisher delta method vs alternative bootstrap seed | Bootstrap (17-variant band includes Fisher delta & alt seeds) | `same call`: bootstrap, Fisher delta SE, and alternate seeds all file `(5, 8, 5)` |
| SF11 | Weather reference distribution | Last 3 operating winters (`2023/24..2025/26`) vs full 10-winter FMI archive (`2016/17..2025/26`) | Full 10-winter FMI archive (`2016/17..2025/26`) | `procurement_ops_runbook_2026.html` Section 3.2 (winter weather distribution evaluated over the 10-winter FMI historical archive) |
| SF12 | Oulu reman test-stand denominator | Gross bay stand days / passing-unit soak time vs net available winter stand days / total stand days per certified pass (including scrapped-core test time) | `floor(net_winter_stand_days / (total_stand_days / n_passed))` (`43 / 47 / 24` = `114`) | `oulu_reman_stand_calendar_2026.tsv` (internal warranty burn-in reservations `67.9-73.7%`) + `reman_workshop_logs_2023_2026.csv` (scrapped cores consume 1.05-1.35 stand-days before failing megger) |
| SF13 | Path B broker + temporary-boiler outage cost | Broker catalog/freight only vs empirical mean total expedite + freight + `>48h` boiler cost minus pre-season unit price | `mean(part_invoice + air_freight + boiler_invoice) - pre_price` (`EUR 3,984 / 5,691 / 12,370`) | `procurement_ops_runbook_2026.html` Section 4.2 + `temporary_boiler_dispatches_2023_2026.csv` (all expedites `>48h` incur mandatory temporary heating) |
| SF14 | Path B summary statistic | Sample mean vs median vs 5%-trimmed mean | Sample mean (`EUR 3,984 / 5,691 / 12,370`) | `same call`: mean, median, and trimmed mean all sit within the empirical band and file `(5, 8, 5)` |
| SF15 | Expected total procurement cost vs overage + net-shortage cost | Minimize `p_pre * 120*B - salvage * E[(K-D)_+] + gross_shortage * E[(D-K)_+]` vs `c_over * E[(K-D)_+] + net_shortage * E[(D-K)_+]` | Identical minimizer `(5, 8, 5)` (objectives differ only by constant `p_pre * (E[D] - S_avail)`) | Algebraic identity verified in `procurement_ops_runbook_2026.html` Section 5.1 |
| SF16 | Container lot rounding / divisibility | Fractional containers vs discrete integer 120-kit 40-ft containers | Discrete integer 120-kit containers (`B in Z>=0`) | `kalliokomp_supply_catalog_2026.json` + `prompt.txt` (`120-kit lots`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Winter 2026/27 operating window | `2026-11-02` to `2027-04-04` (22 weeks), as-of `2026-10-16` | `procurement_ops_runbook_2026.html` Section 1 & `prompt.txt` |
| Pre-season KallioKomp container lot size | `120` kits (12 Euro-pallets of 10 kits) | `kalliokomp_supply_catalog_2026.json` & `prompt.txt` |
| Pre-season contract prices `PRE_PRICE` | `EUR 2,240 / 2,850 / 4,120` | `kalliokomp_supply_catalog_2026.json` |
| End-of-winter carry/salvage values `SALVAGE_VAL` | `EUR 1,720 / 2,190 / 3,160` (`c_over = 520 / 660 / 960`) | `kalliokomp_supply_catalog_2026.json` |
| `ECN-2026-14` affected lots & required firmware | `IGB-24Q4`, `IGB-25Q1` requiring `v4.3` `PASS` | `bay_engineering_logbook_2026.txt` & `serial_lot_traceability_2024_2026.tsv` |
| Elastomer gasket shelf life | `24` months (`mfg_date < 2024-11-01` expired) | `bay_engineering_logbook_2026.txt` & `kit_subassembly_inventory_2026.tsv` |
| Net winter Oulu test-stand days | `210 / 260 / 168` stand-days (out of `690 / 810 / 640` gross; `67.9-73.7%` OEM burn-in/hydro-test reservations) | `oulu_reman_stand_calendar_2026.tsv` & `bay_engineering_logbook_2026.txt` |
| Path A reman direct unit cost | `EUR 2,710 / 3,420 / 4,940` (`net 470 / 570 / 820`) | `reman_workshop_logs_2023_2026.csv` & `procurement_ops_runbook_2026.html` |
| Path B winter broker allocation ceilings | `115 / 140 / 80` kits | `kalliokomp_supply_catalog_2026.json` |
| Mandatory temporary-boiler trigger threshold | `> 48` hours (`2.0` business days) outage | `procurement_ops_runbook_2026.html` Section 4.2 & `temporary_boiler_dispatches_2023_2026.csv` |
| Path C emergency dual-frame adapter retrofit net outage cost | `EUR 9,600 / 13,200 / 19,500` | `kalliokomp_supply_catalog_2026.json` & `procurement_ops_runbook_2026.html` |
| Step 2 masked-series demand family spread | `VFD-COMP-80 mu 872.6..890.9`, `P90 1,138.0..1,189.0`, total `1,903.0..1,949.0` | Measured spread across 17 statistical variants in `generator/core.py` |
| Step 3 Path B empirical cost spread | `VFD-COMP-120 11,870..13,120`, `VFD-COMP-80 5,460..5,839` | Measured bootstrap/robust spread on `spot_broker_expedite_logs_2023_2026.csv` + `temporary_boiler_dispatches_2023_2026.csv` |

Variant battery: 17 variants of every modelled transport and distribution family (joint 6-class Poisson masked MLE under Normal/Gamma/NegBin/10-winter empirical FMI mixture, incomplete-data Usher-Hodgson EM under Normal and Gamma, Fisher delta SE, alternate bootstrap seed, Negative Binomial masked MLE, cold-varying `q_jk(cold)` MLE, platform-specific `q_jk,m` MLE, age spline, cold-DD spline, empirical-Bayes depot shrinkage, two-stage total-count + conditional 6-class multinomial MLE, nonparametric Miyakawa cell-algebraic inversion, and winter-upweighted masked MLE), every variant filing the same call `(5, 8, 5)`.

## Tried and rejected

- Architecture 19 (Yarra Predictive Systems, `f8e700dc`): returned by Review 1 (`Duplicate: failed`) for repeating the Gen-2 policy-PDF + 3-disjoint-estimator-stream + ratified-tier-table recipe of `task6`/`task22`/`task23`.
- Architecture 20 (Kansai Molecular Diagnostics): platform Response 1 scored `100.0/100` (`not stumped`); archived to `runs/arch20/`.
- Architecture 21 (Alouette Geospatial AI): held pre-upload on upgraded `portfolio_audit.py` because all 3 steps were parametric statistical inference models feeding a DEPLOY/HOLD ML release gate resembling `task6`.
- Architecture 22 (CIRM SAS): held locally and reset before push after rebase revealed parallel 2026-12-18 builds `task40 v2` and `dr_task3 v4` occupying the exact `multi_period_forecast` + `reconciliation_linkage` + `written_brief_pack` neighborhood.
- Architecture 23a (Nordvarme Industri AB, BMS PPV + age-stratification Step 2): blocked by cold Stage 2 `duplicate-auditor` under Test 4 because `bms_cov_logit_ppv` could pass Step 2 by stacking closed strategies (`OS-36` + `OS-29/37` + `OS-12`), plus uncoupled Step 3 counts and Gothenburg/Lindholm world echo; replaced cleanly in Architecture 23b (`Pohjola Lampo Oy`, Finland, EUR) by 100% open asymmetric pair-masked 3-component series reliability (Miyakawa/Usher-Hodgson), coupled Step 3 logs drawn directly from the 156-week failure ledger, and internal `oulu_reman_stand_calendar_2026.tsv`.
- Path C outage cost `EUR 7,200 / 9,850 / 14,600` in early Arch 23b prototyping: failed the S3 two-sided over-correction check; upgraded to realistic dual-frame adapter + 10-day winter boiler outage cost `EUR 9,600 / 13,200 / 19,500`, passing 36/36 `CORE PASS level 5`.

## Draw

Analysis type: forecasting
Answer shape: A distribution and where it is cut (`distribution-cut`)
Weight: modeling
Data-native sentence: Pohjola Lampo Oy sizes its Winter 2026/27 pre-season 120-kit VFD-COMP container order from KallioKomp Oy by auditing ECN-2026-14 firmware rework and elastomer kitting usability on Tampere stock, forecasting true VFD-COMP winter demand and predictive P90 bounds from asymmetrically pair-masked 3-component service tickets across 16,510 units and 10 FMI winters, and pricing a coupled 3-path physical emergency fulfillment cascade with Oulu reman bottlenecks and `>48h` temporary-boiler dispatches.
People: Pekka Laine, Sanna Koskinen, Jari Maki, Tiina Rantanen, Antti Heikkinen, Leena Salminen.

## Deep reasoning

Depth level: 5 (three independent hard steps across 3 all-distinct step kinds, max 1 modeling step, zero closed strategies; reflex, rigorous, cutoff, generous, and hedge routes all earn 10/100; any two hard steps lost earn 35/100; every coded one-fact shortcut earns 0% of its step).
Task type: regression-classification-model-diagnostics / forecasting in General Statistics & Data Science.
Domain test: Replacing commercial heat-pump spare-parts, ECN/elastomer kitting, asymmetric pair-masked 3-component series-system reliability diagnostics, and reman/temporary-boiler outage economics with another field breaks every governing mechanism (physical `v4.3` vs `v4.1` rework, 24-month elastomer cure cap, shared HV DC bus / thermal-overload circuit-pair masking topology `q_12=0.45, q_13=0.35, q_23=0.05` verified by masked-pair odds `23.96`, core-megger scrap/soak limits, and `>48h` temporary heating).
Swap: Completely fresh Finnish manufacturing world (`Pohjola Lampo Oy`, EUR), `stochastic_newsvendor_contract_sizing` + `discrete_lot_sizing_under_uncertainty` combine archetype (0 uses in portfolio), `operational_records_only` doc frame (0 recent uses), `csv+png+xlsx` deliverables (0 uses in portfolio), and mixed step kinds `[definition_or_measurement_judgment, model_or_estimator_choice, decision_or_tradeoff_analysis]` (0 `reconciliation_or_entity_linkage`, max 1 modeling step).
One-fact test: Naming any single step's topic leaves the other two hard steps wrong and even the obvious single-step fix on the named step (`one_fact_ecn_naive`, `exact_ticket_classifier`, `one_fact_boiler_mob_only`) scores `0%` on its step and misses `(5, 8, 5)`.

## Data provenance

Source: Generated unified process-mirroring operational database of Pohjola Lampo Oy (`SEED = 20261022`), calibrated to FMI Finnish winter temperature archives and industrial VFD spare-parts, remanufacturing, and mobile-boiler field operations.
Behaves like the real thing: Single coupled 16,510-unit fleet register across 4 Finnish depots and 4 facility sectors drives 100%-complete 3-component masked service tickets (`VFD-COMP`, `CTRL-BUS`, `HYD-VALVE`) across 156 weeks, coupled Oulu core-return workshop logs (`576` returns strictly linked to historical winter `VFD-COMP` swaps), coupled cold-snap European broker expedite invoices (`369` expedites strictly linked to historical cold-week `VFD-COMP` swaps), and `>48h` temporary-boiler dispatches.
Genuine patterns: Steep `VFD-COMP` failure growth with unit age (`log1p(age)`) and sub-zero cold stress (`max(0, -5C - min_temp)`) contrasting with mild-slope `CTRL-BUS` and cold-flat `HYD-VALVE` components; physical shared-circuit pair masking (`q_12=0.45` HV DC bus, `q_13=0.35` thermal-overload loop, `q_23=0.05` auxiliary rail); core-megger winding scrap (`41-48%`); and winter customs/freight transit lags (`4.9-6.4` business days) triggering mandatory temporary heating.
Problems by process: Multi-scan warehouse bin transfers, scanner platform-code whitespace/hyphen drift, consignment/OEM ring-fencing, stale `v4.1` rework logs predating `ECN-2026-14`, shelf-life-expired elastomer gaskets, rapid-swap masked dual-component winter field tickets, and internal shared-stand warranty occupancy.
Breadth: 18 files across 8 formats (`.csv`, `.tsv`, `.parquet`, `.json`, `.jsonl`, `.xml`, `.html`, `.txt`), 2 large messy CSV/Parquet operational tables, and 2 realistic unlabelled distractors.

## Template check

Chain signature: data-discovery -> missingness-measurement -> modeling -> validation -> forecasting -> uncertainty -> synthesis.
Question form: how-many (`csv+png+xlsx`).
Nearest build: Zero structural twin across all approved, ready, and active Fellow-ID tasks (`stochastic_newsvendor_contract_sizing`, `discrete_lot_sizing_under_uncertainty`, `operational_records_only`, `csv+png+xlsx`, and `[definition, model, decision]` are all unoccupied; zero overlap with `OS-01..OS-55` or `BP-01..BP-20`).

## Prompt contract

Keep exact question (`how many 120-kit lots` of `VFD-COMP-50`, `VFD-COMP-80`, `VFD-COMP-120` from `KallioKomp Oy` for `Winter 2026/27` minimizing expected overage and outage cost), window `2026-11-02 to 2027-04-04`, as-of date `2026-10-16`, explicit statistical forecasting from partially masked service history with predictive uncertainty bounds and empirical model-fit diagnostics, opening stock usability, emergency shortfall capacity and outage cost, and all three deliverable types (`CSV reserve schedule`, `Excel sizing workbook`, `PNG chart`). Never add method hints, file lists, or threshold numbers.

## Frontier check

Precedents: Step 1 addresses `N11`, `N22` (operational scope/usability boundary); Step 2 addresses `N10`, `N19` (asymmetric pair-masked series reliability with zero `OS-01..OS-55` overlap); Step 3 addresses `N38`, `N46` (bottleneck capacity + nonlinear outage trade-off). Zero reuse of any retired `R###` or approved `L###` Fellow-ID mechanism.
Shallow path checks: Reflex (`0` containers, `10/100`), rigorous standard (`6` containers, `10/100`), cutoff (`0` containers, `10/100`), generous (`28` containers, `10/100`), hedge (`4` containers, `10/100`), and all 3 coded one-fact catches (`0%` of step, off call) all fail cleanly.
Assumption made false: (1) That gross/deduped warehouse stock equals deployable winter reserve; (2) that exact single-cause tickets reflect component proportions when circuit-pair masking is strongly asymmetric (`20%` vs `50%` vs `60%` exact isolation); (3) that broker catalog/freight invoices and gross workshop hours price winter emergency shortfalls.
Forcing: Every physical rule and cost term is pinned in `procurement_ops_runbook_2026.html`, `bay_engineering_logbook_2026.txt`, `oulu_reman_stand_calendar_2026.tsv`, and `kalliokomp_supply_catalog_2026.json` while leaving Step 2 estimation completely open across 17 converging masked-series statistical families.
Noun swap: Verified immune  -  mechanisms sit in physical ECN/elastomer kitting, asymmetric pair-masked 3-component series reliability, and coupled reman/temporary-boiler Newsvendor economics.
Run routes: `cutoff`, `generous`, `hedge`, `rigorous`, `reflex` all coded in `generator/core.py` and verified at `10/100`.
Validation handles: Directly observable masked-pair odds ratio `(N_12 + N_13) / N_23 = 23.960` (golden `23.922`, error `0.038` vs `20.9-23.0` for all wrong routes).
Forward window: Winter 2026/27 (`2026-11-02` to `2027-04-04`, 22 weeks) integrated over 10 historical FMI winters (`2016/17..2025/26`).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 ECN-2026-14 `v4.3` rework & 24m elastomer BOM cap | Deduped `FIELD_RESERVE` + October inbound minus pending picks is deployable (`N11`, `N22`) | `serial_lot_traceability_2024_2026.tsv` + `bench_flash_log_2026.csv` (`v4.1` vs `v4.3`) + `kit_subassembly_inventory_2026.tsv` (`mfg_date < 2024-11-01`) | none | keep |
| S2 Asymmetric pair-masked 3-component series reliability | Exact single-cause tickets or 50/50 splits recover `VFD-COMP` winter failure demand (`N10`, `N19`) | Observed masked-pair odds ratio `(N_12+N_13)/N_23 = 23.96` vs `1.00..3.04` implied by symmetric/exact-ticket routes across `field_service_tickets_2023_2026.parquet` | none | keep |
| S3 Coupled Oulu reman core-scrap/shared-stand cap + `>48h` temporary boiler | Gross reman stand hours + broker/freight invoice average price winter shortages (`N38`, `N46`) | `reman_workshop_logs_2023_2026.csv` (`41-48%` scrap) + `oulu_reman_stand_calendar_2026.tsv` (`67.9-73.7%` OEM occupancy) + `temporary_boiler_dispatches_2023_2026.csv` (`>48h` rentals) | none | keep |

## Stump factorial

Reflex route: Raw WMS stock (`1,323`) + complete-case exact-only `VFD-COMP` demand (`393.3`, `P90_80 236.8`) + broker catalog-only shortage (`EUR 1,240/1,600/2,160`, `0` reman) -> `(0, 0, 0)` = `0` containers (`10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | definition_or_measurement_judgment | Counts unreworked `v4.1`/unflashed lots and un-kitted expired-elastomer chassis (`997` kits) | `serial_lot_traceability_2024_2026.tsv`, `bench_flash_log_2026.csv`, `kit_subassembly_inventory_2026.tsv` | moves call to `(3, 6, 4)` = 13 containers (60/100) | wrong call `(2, 4, 3)` = 9 containers (35/100) | no (`one_fact_ecn_naive` -> `(4, 7, 4)` = 15, 0% of Step 1) |
| S2 | model_or_estimator_choice | Full covariate-stratified exact-ticket classifier (`1,512.2`) or 50/50 pair split (`1,430.5`) | `field_service_tickets_2023_2026.parquet`, observed masked-pair odds `23.96` vs `2.18` | moves call to `(4, 6, 4)` = 14 containers (60/100) | wrong call `(2, 4, 3)` = 9 containers (35/100) | no (`exact_ticket_classifier` -> `(4, 6, 4)` = 14, 0% of Step 2) |
| S3 | decision_or_tradeoff_analysis | Gross reman stand hours (`458`) and broker/freight-only cost (`EUR 1,533-2,715`) | `reman_workshop_logs_2023_2026.csv`, `oulu_reman_stand_calendar_2026.tsv`, `temporary_boiler_dispatches_2023_2026.csv` | moves call to `(4, 6, 4)` = 14 containers (60/100) | wrong call `(3, 4, 3)` = 10 containers (35/100) | no (`one_fact_boiler_mob_only` -> `(4, 7, 4)` = 15, 0% of Step 3) |

## Open members

Direct route: Careful hurried standard route (`997` stock, `1,512.2` exact-ticket-classifier demand, `458` reman / freight-only Path B) -> `(1, 3, 2)` = `6` containers.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| VFD-COMP-50 | `4.962` (target `5`) | `0.137` | `0.073` (`0`) | `0.868` (`1`) | S1 |
| VFD-COMP-80 | `8.006` (target `8`) | `0.337` | `0.078` (`0`) | `2.689` (`3`) | S2 |
| VFD-COMP-120 | `5.094` (target `5`) | `0.387` | `0.045` (`0`) | `1.778` (`2`) | S3 |
