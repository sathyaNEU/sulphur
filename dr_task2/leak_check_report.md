# leak check, dr_task2

**Verdict: REVIEW.** 12 files read, 86 golden figures and 25 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: memorandum, missed, outfall, recovery, causal, commercial, secondary-reagent, coupled, coastal, auxiliary, feedstock, rebate, processor-only, retired, exceedance, zero-kink, inversion, spread, platform, golden, reflex, standard, closed-duct, off-plume, direct

## 1 file names (REVIEW 2)
- **REVIEW** `port_rebate_schedule_bulletin_2023.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `prefectural_coastal_ferry_timetables_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 6)
- **REVIEW** `airshed_stack_and_corridor_hourly_2022_2026.csv`: golden figure 246.58 appears: ...HT-097,120.3658,195.6835,kg/block,357185.9,5.2470,246.58,44.3563,18.251,1016.722,4.753,VALID STK-005886,KN...
- **REVIEW** `airshed_stack_and_corridor_hourly_2022_2026.csv`: golden figure 172.69 appears: ...T-KNR-189,95.8475,356.5668,mg/Nm3,345790.6,7.2007,172.69,40.3679,26.129,1011.156,6.557,VALID STK-017987,YO...
- **REVIEW** `airshed_stack_and_corridor_hourly_2022_2026.csv`: golden figure 333.79 appears: ...HT-249,121.6728,152.9107,kg/block,349710.2,5.3222,333.79,46.2398,15.028,1015.266,0.000,VALID STK-025686,YO...
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: candidate 'Primary Enforcement Lead' sits beside decision vocabulary: ...etical by sector name in the event of an exact tie), and Rank 1 is designated the FY2027 Primary Enforcement Lead. Each sector is independently classified into its statutory enforcement action band unde...
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: carries 4 of 4 distinctive words of the committed call: 'Maritime Port Auxiliary Operations'
- **REVIEW** `port_rebate_schedule_bulletin_2023.txt`: carries 3 of 4 distinctive words of the committed call: 'Maritime Port Auxiliary Operations'

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `basin_facility_and_monitor_registry.html`: 7 of 25 stump-paragraph terms appear (outfall, recovery, commercial, secondary-reagent, coastal, standard); read whether the document names the move
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: 14 of 25 stump-paragraph terms appear (memorandum, outfall, recovery, causal, commercial, secondary-reagent); read whether the document names the move
- **REVIEW** `port_rebate_schedule_bulletin_2023.txt`: 4 of 25 stump-paragraph terms appear (commercial, auxiliary, rebate, standard); read whether the document names the move

## 6 ranking artifacts (REVIEW 3, INFO 1)
- **REVIEW** `basin_facility_and_monitor_registry.html`: names 6 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `feedstock_fuel_sulfur_assays_2022_2026.xml`: names 3 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: names 17 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `port_rebate_schedule_bulletin_2023.txt`: names 4 of 25 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (REVIEW 2, INFO 2)
- **REVIEW** `basin_facility_and_monitor_registry.html`: 'sulfur': ...cility</td><td>NCS</td><td>Mie</td><td>ZONE-YOK</td><td>Petrochemical sulfur-acid scrubbing</td></tr><tr><td>NCS-02</td><td>Yokkaichi Polymers Pla...
- **REVIEW** `ise_mikawa_monitoring_notice_2026.pdf`: 'sulfur': ...ccounting boundary for the Calendar Year 2026 Ise-Mikawa Bay sulfur-equivalent exceedance review supporting the FY2027 Ministerial Enfor...
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced:** none for any analytical, statistical, econometric, or network-inversion method. Governing documents state only statutory windows, populations, QA exclusions, physical unit conversions, and estimand definitions, leaving every identification and estimation method open (`ise_mikawa_monitoring_notice_2026.pdf`, `basin_facility_and_monitor_registry.html` Table 4).
2. **Candidates already ranked:** none. No file scores, populates, or ranks the three regulated sectors (`Thermal Smelter and Refinery Stack Plumes`, `Maritime Port Auxiliary Operations`, `Off-Site Brine Recovery Network`) on 2026 exceedance burden, action bands, or FY2027 enforcement priority.
3. **A helper-only artifact:** none. Every file in `target/` has an authentic organisational custodian and operational or regulatory purpose.
4. **An answer leak:** none. Sector names and `Primary Enforcement Lead` appear only as symmetrical statutory definitions; raw telemetry numbers matching `246.58`, `172.69`, and `333.79` are coincidental compass-bearing values in a 33,905-row hourly CSV; and the workbook's `304.3058 t S` outfall is unattributed total hub outfall including off-basin external generators (`EXT-01` to `EXT-05`).
5. **A filed sentence read literally:** Calendar Year 2026 spans `2026-01-01 00:00:00 JST` through `2026-12-31 23:59:59 JST` (`CHT-RF2` aligned UTC+9); thermal corridor downwind alignment is `+/-55 deg` of Table 1 bearing retaining zero-throughput turnaround shutdowns at zero excess; maritime port burden is `(causal marginal ug/m3 per MWh) * (sum of COMPLETED CY2026 aux_boiler_mwh) * k_port`; brine outfall attribution uses 23-node annual sulfur conservation (`v_hub = 0`) across completed manifests and commercial secondary-reagent deliveries on the well-mixed node throughput-pool basis; unrounded sub-basin burdens sum to sector totals ranked descending (alphabetical tie-break) under lower-inclusive statutory thresholds (`<45.0`, `45.0 to <125.0`, `125.0 to <195.0`, `>=195.0`).
6. **One thing:** none. Each of the three regulated sectors turns on substantive, independent quantitative analysis rather than reading one field, code, definition, or calculation recipe.

### REVIEW verdicts (16 of 16 harmless)

1. **File names (2 REVIEW):** `port_rebate_schedule_bulletin_2023.txt` (**harmless**, authentic Port Authority Tariff Circular `IMPA-2023-SP`) and `prefectural_coastal_ferry_timetables_2026.txt` (**harmless**, authentic unlabelled passenger ferry distractor).
2. **Answer figures in the pack (6 REVIEW):** `airshed_stack_and_corridor_hourly_2022_2026.csv` (`246.58`, `172.69`, `333.79`: **harmless**, coincidental compass bearings in raw hourly telemetry); `ise_mikawa_monitoring_notice_2026.pdf` (`Primary Enforcement Lead` and `Maritime Port Auxiliary Operations`: **harmless**, symmetrical statutory definitions with zero scores or priority clues); `port_rebate_schedule_bulletin_2023.txt` (**harmless**, ordinary port-tariff terms).
3. **Design-note vocabulary (3 REVIEW):** `basin_facility_and_monitor_registry.html`, `ise_mikawa_monitoring_notice_2026.pdf`, and `port_rebate_schedule_bulletin_2023.txt` (**harmless**, define physical/administrative scope only with zero statistical, econometric, or graph-inversion method terms).
4. **Ranking artifacts (3 REVIEW):** `basin_facility_and_monitor_registry.html`, `feedstock_fuel_sulfur_assays_2022_2026.xml`, and `ise_mikawa_monitoring_notice_2026.pdf` (**harmless**, reference registers, raw chronological assays, and blank threshold table only; zero sector ranking).
5. **Client quality check (2 REVIEW):** `basin_facility_and_monitor_registry.html` and `ise_mikawa_monitoring_notice_2026.pdf` (`sulfur`: **harmless**, chemical substance in sulfur-equivalent emissions and sulfur-acid scrubbing, never the benchmark name).

**Overall:** CLEAN
