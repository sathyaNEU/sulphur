# leak check, ag_task13

**Verdict: REVIEW.** 14 files read, 54 golden figures and 3 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: calibration, imbalance, minute, protocol, missed, aurland, gloppen, sunnylven, hourly, support, norddal, losses, iso-week, schedule, historical, quadratic, variance, reflex, rigorous, harmonic, calendar, routes, register, discrepancy, ledger

## 1 file names (REVIEW 1)
- **REVIEW** `nordfjord_elhub_staging_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `nordfjord_tariff_protocol_nk2028.pdf`: 16 of 25 stump-paragraph terms appear (calibration, imbalance, minute, protocol, aurland, gloppen); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `nordfjord_tariff_protocol_nk2028.pdf`: All cancelled test or void commissioning records must be excluded.

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `fjord_maritime_contracts_2028.csv`: 2196 ISO dates after 2027-06-18, e.g. 2028-01-01, 2028-01-02, 2028-01-03, 2028-01-04, 2028-01-05

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `nordfjord_tariff_protocol_nk2028.pdf`: names 10 column(s) of the data files verbatim (Aurland, District, Gloppen, Norddal, Primary Substation, Stryn): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 4 file categories: code, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated `leak-reader` inspected a clean scratch copy of `prompt.txt` and `target/` (14 files) without viewing `DESIGN_NOTE.md`, `generator/`, `submission.md`, or `golden/`.

### Questions 1 to 6
1. **Method or step announced:** `nordfjord_tariff_protocol_nk2028.pdf` Sections 2.3 and 3.0-4.1 define the three statutory exposure streams, target calendar (2028 leap year, 366 days / 35,136 quarter-hours), 2027 calibration freeze, cancelled-test exclusions, revision precedence (`R2 > R1 > R0`), and Schedule A ceilings (`C`) and tolerance bands (`B`). No estimation model, regression form, fixed-effects design, or sub-hourly variance ratio is named anywhere in the pack.
2. **Candidates already ranked:** `none` (`nordfjord_2026_capacity_review.xlsx` reports 2026 winter transformer MVA thermal utilization only and never computes or ranks 2028 Elhub exposures).
3. **Helper-only artifact:** `none` (all 14 files represent realistic Nordfjord Kraftsamvirke BA operational exports, governing protocol, SCADA staging ETL module, zone registry, capacity review, and two unlabelled operational distractors).
4. **Answer leak:** `none` (0 golden figures or certification verdicts appear in any input file; `## 3 answer figures in the pack` is clean).
5. **Filed sentence read literally:** Protocol NK-2028-B4 Section 4.1 (`Total Exposure <= Ceiling` certifies as Compliant; strictly exceeding ceiling triggers Statutory Reserve Hold) and Section 3.0 (`Total = Technical Line Losses + Unbilled Revenue-Meter Harmonic Drift + 15-Minute Settlement Imbalance Overshoot`) pin the compliance rule and estimand literally without revealing any analytical method.
6. **One thing:** No single sentence, column, or artifact settles the analysis; each of the three exposure streams turns on independent cross-archive physical modeling across disjoint historical feeds.

### Realism and dates
All six realism items flagged during the Stage 4 isolated read were repaired in `ag_task13/generator/pack.py` and `etl_template.py` and visually re-verified:
- `nordfjord_tariff_protocol_nk2028.pdf`: added Page 2 heading ("Schedule A: Statutory 2028 Exposure Ceilings and 15-Minute Tolerance Bands"), switched header styling to dark navy text (`#1B365D`) on light shading (`#DCE6EE`) verified via `pdftoppm` render, and removed the `18 June 2027` as-of line from the `12 May 2027` PDF header.
- `elhub_zone_registry.json`: replaced `as_of: 2027-06-18` with `registry_snapshot_date: 2027-04-09` matching its mtime.
- `nordfjord_elhub_staging_etl.py`: bumped release date and file stamp to `2027-06-04` (after May 2027 inputs, before `2027-06-18`) and removed the Protocol code reference from its docstring.
- `ct_calibration_field_register_2023_2026.csv`: assigned four dedicated field technicians (`Solveig Haug`, `Mathias Martinsen`, `Arne Mikkelsen`, `Trine Knutsen`), restricted visits to Norwegian business days (excluding weekends and public holidays), and issued `seal_code` chronologically by visit date.
- `calibration_schedule_2028.csv`: replaced the uniform tail block of six retired meters with varied IDs/classes/buses/pre-2023 dates and shuffled all 426 rows.
- `substation_snow_clearing_invoices_2024_2026.csv`: matched contractors to Vestland vs More og Romsdal counties, included April storms and full month days, and numbered invoices chronologically by `service_date`.

### REVIEW verdicts
- `nordfjord_elhub_staging_etl.py` (Section 1): **harmless**: in-fiction pure-stdlib SCADA staging ETL performing raw ingestion, unit/date normalization, watermark deduplication, and neutral historical staging summaries only (zero 2028 forecasting or ceiling evaluation).
- `nordfjord_tariff_protocol_nk2028.pdf` (Sections 4, 5, 12): **harmless**: official cooperative governing protocol defining statutory streams, Schedule A ceilings/bands, and standard test-record exclusion hygiene without naming any statistical estimator or analytical move.
- `fjord_maritime_contracts_2028.csv` (Section 9): **harmless**: contracted 2028 forward maritime berth schedule filed on `2027-05-29` ahead of the `2027-06-18` as-of date.
