# leak check, task22

**Verdict: REVIEW.** 12 files read, 28 golden figures and 19 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: plains, expansion, standard, dynamic, golden, pooled, restoration, chronological, simultaneous, linear, initial-conditions, missed, coastal, strictly, stage-, collider-confounder, sequential, backlog, positive, tickets, exogenous, wooldridge, unobserved, two-stage, circuits

## 1 file names (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: golden figure 8.0 appears: ...lized DPP4 capital charge = NZD 1.20M/yr per NZD 8.0M Base Tranche, representing a 15.0% capital recov...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: 3 of 25 stump-paragraph terms appear (restoration, strictly, tickets); read whether the document names the move
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: 9 of 25 stump-paragraph terms appear (plains, expansion, standard, restoration, coastal, strictly); read whether the document names the move

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `wcgl_amp_fy2029_capital_standard.pdf`: names 8 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_fy2029_workstream_parameters.xlsx`: names 6 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `wcgl_network_assets.sqlite`: names 5 of 19 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `regional_restoration_tickets_2022_2026.csv`: columns a generator names and an organisation does not: ambient_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `scada_cutover_notice_fy2024.txt`: names 7 column(s) of the data files verbatim (asset_code, bay_code, duration_unit, energy_unit, fy_year, load_unit): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No statistical estimation method, model family, bias adjustment, or analytical procedure is announced anywhere in the prompt or target pack. Only ETL conformation rules, regulatory scope/windows, counterfactual estimand definitions, and statutory tariff/tranche arithmetic are stated:
   - `scada_cutover_notice_fy2024.txt` (lines 16-37): `"Divide kWh values by 1,000 to express megawatt-hours (MWh) on the GridCore-NZ scale."`, `"Divide kW values by 1,000 to express megawatts (MW) on the GridCore-NZ scale."`, `"Divide seconds by 60 to express minutes on the GridCore-NZ scale. Stage operational milestone columns ending in _min are archived uniformly in minutes across all years."`, `"Map every pre-cutover asset_code or bay_code to its canonical GridCore-NZ feeder_id or bay_id using wcgl_network_assets.sqlite before combining records across the 1 April 2024 boundary."`, and `"Closed operational accounting uses strictly the highest revision_no entry per (bay_id, fy_year)."`
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 1): `"Scope covers WCGL's 240 operated 11 kV distribution feeders (120 Plains Rural, 120 Coastal Mixed; closed archive FY2021/22 to FY2025/26, 60 months), 6,000 operated 33/11 kV zone-substation transformer bays (3,000 Industrial Baseload, 3,000 Suburban Mixed; closed archive FY2019/20 to FY2025/26, 7 financial years), and unplanned contingency restoration across WCGL's 160 regional 66 kV/11 kV circuits (80 Canterbury Plains, 80 Foothills and Coastal; closed archive FY2022/23 to FY2025/26). Scheduled planned-maintenance tickets (PLANNED_MAINTENANCE) are excluded from unplanned restoration accounting per DPP4 quality-path rules. Bulk wholesale Grid Exit Point (GXP) electricity market spot prices and upstream South Island hydro-catchment storage sit outside WCGL's 66/33/11 kV distribution reliability accounting and are excluded."`
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 2): defines each workstream's physical target quantity and DPP4 valuation formula (`W1_Feeder`: `"holding feeder baseline conditions, calendar period, and regional wind severity fixed"`; `W2_Substation`: `"restores that bay's next-year forced thermal-trip probability to its own non-tripped baseline at settled annual peak bay load (MW)"` relative to `FY2020/21-FY2025/26` historical trip incidence; `W3_Automation`: `"from full two-stage automation (stage1_auto_isolation_active = 1 and stage2_auto_backfeed_active = 1) relative to manual switching (0 and 0), evaluated across each zone's baseline distribution of circuit overhead exposure and storm gust severity"`), plus Section 3 integer NZD 8.0M tranche funding in descending order of marginal BCR. None of these clauses names any statistical estimator or warns about estimation bias.
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. All 12 files serve authentic WCGL regulatory governance, OT migration, asset-register, operational telemetry, meteorological, or external NZ power-market roles.
4. **An answer leak.** none. Every figure in `wcgl_amp_fy2029_capital_standard.pdf` and `wcgl_fy2029_workstream_parameters.xlsx` is a uniform governance parameter, asset count, operating lever, or statutory DPP4 tariff; no estimated reliability gains, BCRs, tranche awards, or reserve balances appear anywhere.
5. **A filed sentence read literally.**
   - `scada_cutover_notice_fy2024.txt` (lines 36-37): `"Closed operational accounting uses strictly the highest revision_no entry per (bay_id, fy_year)."` Literal result: retains a single peak-load record per canonical `(bay_id, fy_year)` (taking `revision_no = 2` where present, else `revision_no = 1`) after legacy-ID mapping and pre-cutover `kW` to `MW` conversion.
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 1): `"Scheduled planned-maintenance tickets (PLANNED_MAINTENANCE) are excluded from unplanned restoration accounting per DPP4 quality-path rules. Bulk wholesale Grid Exit Point (GXP) electricity market spot prices and upstream South Island hydro-catchment storage sit outside WCGL's 66/33/11 kV distribution reliability accounting and are excluded."` Literal result: restricts W3 to `UNPLANNED_CONTINGENCY` rows and excludes `transpower_gxp_spot_prices_2024_2026.json` and `nz_south_island_hydro_storage_2020_2026.xlsx` from reliability valuation.
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 2): fixes the exact annualization and valuation formulas (`Benefit_1 = (Avoided_MWh_Plains + Avoided_MWh_Coastal) x 0.024`, `Benefit_2 = (Avoided_MWh_Industrial + Avoided_MWh_Suburban) x 0.024`, `Benefit_3 = (Saved_Min_Plains x 0.0298 + Saved_Min_Foothills x 0.0284)`, each `BCR_k = Benefit_k / 1.20`), the W1 transfer-relief levers (`0.19` and `0.18` MW across 120 feeders x 12 months), the W2 evaluation window (`FY2020/21-FY2025/26` with `0.172` and `0.164` MWh/trip), and the W3 `(1,1)` vs `(0,0)` contrast over baseline `overhead_exposure_idx` and `storm_gust_idx`.
   - `wcgl_amp_fy2029_capital_standard.pdf` (Section 3): `"WCGL's FY2028/29 reliability capital budget is capped at NZD 32.0M, deployed strictly in integer NZD 8.0M tranches (maximum four tranches total). Each workstream qualifies for tranches based on its Base Tranche BCR_k as defined below; eligible tranches are funded in descending order of marginal BCR until the NZD 32.0M cap is reached, and any unallocated balance remains in Contingency Reserve"` (with hurdles `< 1.25` DEFER / 0 tranches, `1.25 <= BCR_k < 2.25` BASE / 1 tranche, `>= 2.25` FULL EXPANSION / 2 tranches at marginal BCR `BCR_k x 1.25/2.25`). Literal result: deterministically maps the three estimated Base BCRs into integer NZD 8.0M allocations and exact Contingency Reserve.
6. **One thing.** none. There is no single file, sentence, column, or planted data pattern that makes the core decision routine. While ETL conformation (units, legacy IDs, latest settlement revisions, `PLANNED_MAINTENANCE` exclusion) and downstream DPP4 tariff/tranche arithmetic follow stated definitions, all six sub-class reliability estimates driving `BCR_1`, `BCR_2`, and `BCR_3` turn strictly on independent empirical modeling across three distinct operational datasets (panel transfer-load modeling for 240 feeders, dynamic binary thermal-trip modeling for 6,000 transformer bays, and sequential two-stage automation-effect estimation with intermediate post-isolation dispatch backlog across 30,800 restoration tickets).

### Realism and dates

- **Dates and chronology (clean):** All timestamps and windows are internally consistent with zero dates after the `30 June 2026` closed archive cutoff. `scada_cutover_notice_fy2024.txt` is dated `14 March 2024` for the `1 April 2024` (`00:00 NZDT`, calendrically accurate before NZ DST ended on 7 April 2024) cutover and names no future-dated files; all operational extracts cover through `2026-03-31` (`FY2025/26`) with April 2026 export dates (`2026-04-12` to `2026-04-22`); `WCGL-AMP-2028-04` is issued `18 May 2026` and effective `1 June 2026` for `FY2028/29` under NZ DPP4 (2025-2030). `ambient_temp_c` in `regional_restoration_tickets_2022_2026.csv` reflects accurate Southern Hemisphere seasonality (July ~2 to 14 C, January ~14 to 24 C, April ~13 to 22 C). No artificial sorting or template leftovers were found.
- **Minor non-leak realism tells (informational only):**
  - Fleet/capacity scale in `wcgl_network_assets.sqlite` and `substation_bay_thermal_trips_2019_2026.csv`: `6,000` zone-substation transformer bays rated `25` to `50` MVA each serving `140,360` ICPs implies ~210 GVA of capacity (far above NZ's ~7 GW national peak), with an elevated ~40% annual forced thermal-trip incidence in sampled rows; similarly, `feeder_monthly_transfer_outages_2021_2026.csv` shows ~16 to 22 MW monthly transfer load per 11 kV feeder.
  - Same-station/same-day weather dispersion: in `niwa_canterbury_otago_weather_2019_2026.tsv`, `wind_severity_idx` and `ambient_heat_anomaly_idx` (6 decimal places) differ by up to ~4 index units across assets assigned to the same `niwa_station` in the same `period_key` (e.g., `NIWA-Rangiora` in `2021-04`: `-1.698037` to `+2.318217`), and `storm_gust_idx` in `regional_restoration_tickets_2022_2026.csv` varies widely across same-day tickets in the same zone.
  - Minor naming/prose details: `wcgl_fy2029_workstream_parameters.xlsx` (`DPP4 Valuation Rates`) uses `S2_MWH_TRIP_IND` and `S2_MWH_TRIP_SUB` while the workstream code elsewhere is `W2_Substation`; `wcgl_amp_fy2029_capital_standard.pdf` Section 4 includes board-deck opening-slide instructions inside an AMP governance standard; `export_date` in the two panel CSVs varies row-by-row across 5 consecutive April 2026 dates within a single file. None of these leaks any method, ranking, or answer.

### REVIEW verdicts

- `scada_cutover_notice_fy2024.txt`: **harmless** - Authentic pre-cutover OT engineering notice (`CHG-2024-0401-GCNZ`) governing unit scaling, legacy asset-ID crosswalk, and latest settlement revision selection across the 1 April 2024 SCADA migration; contains no analytical or statistical model hints.
- `wcgl_amp_fy2029_capital_standard.pdf`: **harmless** - Authentic internal DPP4 governance standard (`WCGL-AMP-2028-04`). `8.0` is strictly the filed integer tranche size; `plains`, `expansion`, `standard`, `restoration`, `coastal`, and `strictly` are ordinary NZ utility/capital-budgeting terms; workstreams are unranked; Section 2 defines WHAT is measured and valued without naming HOW to estimate it.
- `wcgl_fy2029_workstream_parameters.xlsx`: **harmless** - Statutory DPP4 valuation tariff and uniform parameter workbook matching `WCGL-AMP-2028-04`; no candidate rankings, no modeled outputs, no method leaks.
- `wcgl_network_assets.sqlite`: **harmless** - Enterprise asset register, legacy-ID crosswalk, zone summary, and SCADA cutover metadata tables; unsorted and free of rankings or method leaks.
- `regional_restoration_tickets_2022_2026.csv`: **harmless** - Authentic control-room restoration log; `ambient_temp_c` is seasonal Southern Hemisphere air temperature in degrees Celsius (not a temporary/template token), all 16 headers are domain-standard, and pre/post-cutover units match the OT bulletin.
- `feeder_monthly_transfer_outages_2021_2026.csv`, `substation_bay_thermal_trips_2019_2026.csv`, `bay_load_settlement_revisions.jsonl`, `niwa_canterbury_otago_weather_2019_2026.tsv`, `subtransmission_circuit_register.xml`, `transpower_gxp_spot_prices_2024_2026.json`, `nz_south_island_hydro_storage_2020_2026.xlsx`: **harmless** - All seven operational, GIS, weather, and external NZ market/hydro files are domain-consistent, pre-cutoff dated, and free of rankings, author vocabulary, or method leaks.
- `prompt.txt`: **harmless** - Neutral decision prompt with no methodology hints, bias cues, or construction tells.

