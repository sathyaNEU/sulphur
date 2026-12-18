# leak check, dr_task2

**Verdict: REVIEW.** 13 files read, 83 golden figures and 27 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: coastal, vessel, commercial, sulfur, replay, annual, missed, heavy-fuel, bunker, chronological, two-tank, coupled, recovery, secondary-reagent, reserve, outfall, marine, feedstock, voyage, soundings, adequacy, harbor, pro-rata, deliveries, processor-only

## 1 file names (REVIEW 1)
- **REVIEW** `prefectural_coastal_ferry_timetables_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `airshed_stack_and_corridor_hourly_2022_2026.csv`: golden figure 244.01 appears: ...T-YOK-062,75.4733,234.5193,mg/Nm3,338847.3,6.4695,244.01,43.1284,9.677,1019.344,0.000,VALID,Coastal haze M...
- **REVIEW** `airshed_stack_and_corridor_hourly_2022_2026.csv`: golden figure 301.90 appears: ...-YOK-113,100.0767,497.0933,mg/Nm3,341730.4,9.4478,301.90,38.3263,7.648,1027.022,6.541,VALID, MKW-BW,KNR-CL...
- **REVIEW** `recovery_hub_tank_and_outfall_balances_2026.xlsx`: golden figure 0.5415 appears: ...6 42.949 0.0838 38.712 0.086 96.558 0.4344 84.893 0.5415 IMO9933743 CHUBU-FEEDER-KISEN Container Feeder TS...
- **REVIEW** `basin_facility_and_monitor_registry.html`: carries 3 of 4 distinctive words of the committed call: 'Maritime Port Auxiliary Operations'
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: carries 4 of 4 distinctive words of the committed call: 'Maritime Port Auxiliary Operations'

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `basin_facility_and_monitor_registry.html`: 11 of 25 stump-paragraph terms appear (coastal, commercial, sulfur, heavy-fuel, bunker, recovery); read whether the document names the move
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: 15 of 25 stump-paragraph terms appear (coastal, vessel, commercial, sulfur, annual, heavy-fuel); read whether the document names the move
- **REVIEW** `prefectural_coastal_ferry_timetables_2026.txt`: 3 of 25 stump-paragraph terms appear (coastal, annual, marine); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `feedstock_fuel_sulfur_assays_2022_2026.xml`: names 3 of 27 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: names 16 of 27 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `basin_facility_and_monitor_registry.html`: names 7 of 27 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (REVIEW 2, INFO 2)
- **REVIEW** `basin_facility_and_monitor_registry.html`: 'sulfur': ...cility</td><td>NCS</td><td>Mie</td><td>ZONE-YOK</td><td>Petrochemical sulfur-acid scrubbing</td></tr><tr><td>NCS-02</td><td>Yokkaichi Polymers Pla...
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: 'sulfur': ...atutory accounting boundary for the Calendar Year 2026 Ise-Mikawa Bay sulfur-equivalent exceedance review supporting the FY2027 Ministerial Enfor...
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** `ise_mikawa_monitoring_notice_2026.pdf` and `basin_facility_and_monitor_registry.html` set the statutory accounting windows, populations, groupings, QA exclusions, unit conversions, and estimand definitions, without naming any analytical estimator, simulation algorithm, or matrix method:
   - Window and scope (`ise_mikawa_monitoring_notice_2026.pdf`, p. 1): `"Calendar Year 2026 covers 2026-01-01 00:00:00 JST through 2026-12-31 23:59:59 JST (2025-12-31 15:00:00 UTC through 2026-12-31 14:59:59 UTC)"` and `"Non-industrial prefectural coastal fishery landings and public passenger ferry schedules fall outside regulated industrial sulfur-equivalent accounting."`
   - Thermal downwind grouping and estimand (`ise_mikawa_monitoring_notice_2026.pdf`, p. 1): `"An operating block is aligned with the downwind compliance corridor whenever observed wind direction falls within +/-55 degrees of the registered station bearing; remaining wind bearings represent off-plume conditions. Each complex's Calendar Year 2026 stack plume exceedance burden (t S-eq/yr) is defined as its registered k_deposition factor multiplied by the average 2026 downwind ambient sulfur-equivalent concentration excess (ug/m3) causally attributable to the complex's active furnace operations relative to zero furnace operation. Scheduled turnaround shutdown blocks (zero throughput and zero stack discharge) contribute zero plume excess within the 2026 downwind operational average."`
   - Maritime backup-fuel rule (`ise_mikawa_monitoring_notice_2026.pdf`, p. 2): `"a primary low-sulfur marine gas oil (MGO) service tank used during coastal emission-control transit and port hoteling, and a secondary heavy-fuel bunker tank used on open-sea passages that serves as automatic backup supply whenever on-board MGO inventory is exhausted. Whenever vessel auxiliary combustion at berth draws backup supply from the on-board heavy-fuel tank, emitted sulfur mass equals fuel mass combusted multiplied by the concurrent sulfur mass fraction of the fuel held in that tank at the time of combustion."`
   - Brine network conservation and attribution basis (`ise_mikawa_monitoring_notice_2026.pdf`, p. 2): `"Annual physical sulfur mass conservation holds at every node across Calendar Year 2026: opening tank stock plus 2026 net virgin sulfur generation plus all inbound sulfur transfers (completed waste manifests and commercial secondary-reagent deliveries) equals closing tank stock plus permanent neutralization or product retention plus direct coastal bay outfall plus all outbound sulfur transfers. Regional recovery hubs generate zero virgin sulfur. Each regulated cluster's Calendar Year 2026 coastal outfall attribution (t S-eq/yr) is defined on the annual well-mixed node throughput-pool basis as the share of 2026 coastal bay outfall originating from that cluster's 2026 net virgin sulfur generation across all interconnected waste-transfer and commercial regenerated-reagent circulation paths."`
   - Ranking and action bands (`ise_mikawa_monitoring_notice_2026.pdf`, p. 2): `"Unrounded sub-basin burdens within each regulated source sector sum to the three Calendar Year 2026 sector totals (t S-eq/yr). Regulated sectors are ranked in descending order of unrounded 2026 total burden (alphabetical by sector name in the event of an exact tie), and Rank 1 is designated the FY2027 Primary Enforcement Lead. Each sector is independently classified into its statutory enforcement action band under lower-inclusive threshold boundaries (>= at each threshold: below 45.0, 45.0 to below 125.0, 125.0 to below 195.0, and 195.0 and above)"`.
   - QA exclusions, clock alignment, and physical conversions (`basin_facility_and_monitor_registry.html`, Table 4): excludes `"CAL_ZERO, SPAN_CHECK"`, `"MAINTENANCE_HOLD, VOID_BDN, VOID_LEG"`, and `"VOID_MANIFEST"`; `"Align logged timestamps to JST (UTC+9) per Table 1 Clock Setting (CHT-RF2 logs in UTC)"`; and lists the mass conversion formulas for `mg/Nm3`, fuel `wt%`, slurry `kg/m3`, and secondary-reagent `wt%`.

2. **Candidates already ranked.** none

3. **A helper-only artifact.** none. Every file in the 13-file pack corresponds to a plausible organisational record.

4. **An answer leak.** none. No file states or hints at the lead enforcement sector, sector totals, sub-basin burdens, compliance margins, or band placements.

5. **A filed sentence read literally.**
   - `ise_mikawa_monitoring_notice_2026.pdf` (p. 1) + Registry Table 4: pins the CY2026 window (`2026-01-01 00:00:00 JST` through `2026-12-31 23:59:59 JST`) after shifting `CHT-RF2` `+9` hours from UTC to JST.
   - `ise_mikawa_monitoring_notice_2026.pdf` (p. 1): fixes the `+/-55` deg downwind sample and retains turnaround shutdown blocks at zero excess within the 2026 downwind operational average.
   - `ise_mikawa_monitoring_notice_2026.pdf` (p. 2): scopes maritime auxiliary exceedance to completed CY2026 berth stays and defines backup sulfur mass from physical fuel burned multiplied by concurrent heavy-fuel tank sulfur fraction during MGO exhaustion.
   - `ise_mikawa_monitoring_notice_2026.pdf` (p. 2): fixes 23-node annual sulfur mass conservation (`v_hub = 0`) and annual well-mixed node throughput-pool outfall attribution across completed waste manifests and commercial secondary-reagent deliveries.
   - `ise_mikawa_monitoring_notice_2026.pdf` (p. 2): fixes unrounded aggregation, descending sector ranking (alphabetical tie-break), and lower-inclusive thresholds (`45.0`, `125.0`, `195.0 t S-eq/yr`).
   - `basin_facility_and_monitor_registry.html` (Table 4): fixes status exclusions (`CAL_ZERO`, `SPAN_CHECK`, `MAINTENANCE_HOLD`, `VOID_BDN`, `VOID_LEG`, `VOID_MANIFEST`) and unit conversions.

6. **One thing.** No single file, sentence, column, or planted pattern makes most of the prompt routine. The three regulated sectors turn on three independent quantitative analyses: (a) thermal stacks require causal attribution of downwind ambient sulfur excess to active furnace operation amid meteorological/background variation; (b) maritime port auxiliary operations require reconstructing dual-tank MGO depletion and evolving heavy-fuel sulfur composition across 1,420 vessels, berth calls, BDNs, voyage transits, and opening/closing soundings; and (c) off-site brine recovery requires solving a 23-node cyclic mass-balance and throughput-pool attribution across waste manifests, commercial secondary-reagent deliveries, and hub outfall balances.

### Realism and dates

- All data timestamps stay on or before archive close (`2026-12-31 23:59:59 JST` / `14:59:59 UTC`), and `ise_mikawa_monitoring_notice_2026.pdf` is plausibly issued ahead of year-end (`18 December 2026`). Minor non-leaking timestamp notes logged: late-December berth departure clamp vs `berth_hours`, long coastal transit spans mid-year, daytime `"Night stem delivery"` BDN remarks, and `hourly` filename on ~3-4 h blocks; none leak any answer or method.

### REVIEW verdicts (13 of 13 harmless)

1. `prefectural_coastal_ferry_timetables_2026.txt`: **harmless** - genuine public passenger ferry timetable and CY2026 operations summary; does not describe the analytical dataset.
2. `airshed_stack_and_corridor_hourly_2022_2026.csv` (`244.01`): **harmless** - coincidental match in `wind_dir_deg` on a routine 2022 `YOK-SM1` record.
3. `airshed_stack_and_corridor_hourly_2022_2026.csv` (`301.90`): **harmless** - coincidental match in `wind_dir_deg` on a routine 2023 `YOK-SM1` record.
4. `recovery_hub_tank_and_outfall_balances_2026.xlsx` (`0.5415`): **harmless** - coincidental match in `hf_close_sulfur_wt_pct` for one individual vessel in `Vessel_Tank_Soundings`.
5. `basin_facility_and_monitor_registry.html` (3 of 4 words of call): **harmless** - routine statutory registry heading cataloging regulated terminals symmetrically beside the other two sectors.
6. `ise_mikawa_monitoring_notice_2026.pdf` (4 of 4 words of call): **harmless** - section heading defining one of the three regulated source sectors symmetrically with no priority indication.
7. `basin_facility_and_monitor_registry.html` (11 of 25 stump-paragraph terms): **harmless** - standard operational registry terminology; names zero analytical methods or algorithms.
8. `ise_mikawa_monitoring_notice_2026.pdf` (15 of 25 stump-paragraph terms): **harmless** - statutory domain definitions and accounting boundaries; names zero estimators, simulations, or matrix methods.
9. `prefectural_coastal_ferry_timetables_2026.txt` (3 of 25 stump-paragraph terms): **harmless** - ordinary public transit wording unrelated to any analytical move.
10. `feedstock_fuel_sulfur_assays_2022_2026.xml` (3 of 27 candidates beside numbers): **harmless** - chronological weekly laboratory fuel-sulfur assays; contains no burden totals or ranking.
11. `ise_mikawa_monitoring_notice_2026.pdf` (16 of 27 candidates beside numbers): **harmless** - statutory inventory of regulated entities and blank threshold cutoffs (`45.0`, `125.0`, `195.0`); contains no computed burdens or ranking.
12. `basin_facility_and_monitor_registry.html` (`'sulfur'`): **harmless** - chemical process description (`"Petrochemical sulfur-acid scrubbing"`) for `NCS-01`.
13. `ise_mikawa_monitoring_notice_2026.pdf` (`'sulfur'`): **harmless** - statutory pollutant accounting unit (`"sulfur-equivalent"`).

**Overall:** CLEAN
