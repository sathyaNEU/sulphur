# leak check, task33

**Verdict: REVIEW.** 15 files read, 34 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: golden, chance, report, district, fitted, carran, earned, inside, record, lifetime, approach, traffic, reflex, brannock, glasson, admitted, confirmed, second, dunmore, passage, spread, missed, replaced, constant, tracking

## 4 design-note vocabulary (REVIEW 4)
- **REVIEW** `aircraft_operations_manual.pdf`: 7 of 25 stump-paragraph terms appear (report, record, approach, confirmed, second, passage); read whether the document names the move
- **REVIEW** `notice_to_mariners_2025_14.pdf`: 4 of 25 stump-paragraph terms appear (report, approach, traffic, dunmore); read whether the document names the move
- **REVIEW** `patrol_policy_2027.docx`: 6 of 25 stump-paragraph terms appear (report, record, approach, traffic, confirmed, tracking); read whether the document names the move
- **REVIEW** `radar_service_handbook.pdf`: 4 of 25 stump-paragraph terms appear (report, record, second, replaced); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `patrol_flights.csv`: names 7 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `slick_tracking_log.csv`: names 7 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `sector_register.xlsx`: names 7 of 11 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read (task33 reader, Stage 4, 2026-12-11)

Note: the block above this heading refers to an Outer Banks buoy and lantern pack and does not describe task33; it is a stale carry-over and should be removed or replaced by this one. Verdict from this read: REVIEW, no LEAK.

### Questions 1 to 6
1. Method announced: none. Closest are definitions and device rules, not analysis steps: tasking rules 3.1 "A discharge is counted when its slick stays visible on the sea surface for an hour or more." and 3.2 "A genuine discharge is oil discharged from a ship, whether or not a flight confirmed it."; manual C5.1 "back-tracks the feature along its surface drift from the scene to the first ship track it meets, with no time limit"; handbook 2.4 "These features are more frequent at low wind speeds." These describe the tools and the world and do not say how to estimate.
2. Candidates ranked: none. No file scores sectors on discharges. patrol_flights.csv has sector names beside dates only (sortie counts per sector, not discharges). slick_tracking_log.csv has raw finds per sector, uncorrected sightings, not an expected count.
3. Helper-only artifact: none. aircraft_maintenance_log.csv, fishing_licence_register.csv, wave_buoy_hourly.csv and the notice to mariners are unlabelled distractors for the organisation's own work (the notice's lane codes do bear on the transit ask). ais_matching_runs.csv is the contract's own record.
4. Answer leak: none. Stated constants are context, not results: "an observer on patrol sights 9 in 10 of the slicks" (manual C2.1) and "reported in 85 per cent of cases" (handbook 2.3). The tier thresholds are in the prompt.
5. Filed sentences read literally: (a) handbook 2.3 "A slick on the surface within a usable scene at the time of acquisition is reported in 85 per cent of cases." Read literally, the radar's pick-up share would be 85% for every sector. It is conditional on a usable scene and on the slick being on the surface at the time of the pass, so the sentence does not fix the graded share. Send to the judge's prompt-instruction replay. (b) manual C2.1 "sights 9 in 10 of the slicks on the surface", read literally, gives an observer sighting rate of 90% as a correction factor; it applies to slicks present at the pass and to no population of discharges. (c) handbook 2.2 "usable for oil when the wind speed at the scene is between 2.5 and 11 m/s" fixes usability, not any graded figure. (d) tasking rules 2.2 "calendar year 2027" and 3.1 pin window and count definition, as the prompt does. No sentence fixes a graded computation by itself.
6. One thing: none found. Nearest candidates are the manual's two-sensor description (C0.2, daylight patrol against dawn and dusk radar) and the per-alert matching runs (C5.2), both descriptions of the contract's process and neither a procedure. Each prompt part turns on analysis of event rows (finds, tracking checks, scenes, alerts, verification flights, matching runs, transits) and not on reading one field. The transit ask rests on the lane-code change (notice 4.1, sector register columns), which is a pinned mapping, so that part leans on reading the codes plus a forecast.

### Realism and dates
None of note. Issue dates (manual Feb 2023, handbook Mar 2024, notice Jun 2025, rules Dec 2026) all precede 2027. Observer notes are free text with consistent pattern (385 unique per find, blank on checks). Mixed km/nm lengths and mixed NIL / "nothing found" / "NOTHING FOUND" labels are ordinary mess.

### REVIEW verdicts
- Sweep 4, aircraft_operations_manual.pdf (report, record, approach, second, passage, tracking): harmless. Ordinary words (POLREP "report", "record", "low approach to a ship", "second pilot", "passage time", "tracking log"); the manual names no move.
- Sweep 4, notice_to_mariners_2025_14.pdf (report, approach, traffic, dunmore): harmless. Real navigation-notice vocabulary and a sector name.
- Sweep 4, patrol_policy_2027.docx (report, record, approach, traffic, tracking): harmless. Contract tasking rules and reporting lines; the "genuine discharge" and "an hour or more" definitions pin the business meaning only.
- Sweep 4, radar_service_handbook.pdf (report, record, second, replaced): harmless. "second interpreter", "ground segment replaced" and the archive re-processing (3.4) describe the vendor product and its record; they name no estimator.
- Sweep 6, patrol_flights.csv: harmless. Sector names beside sortie dates and times; sortie counts per sector are the flying effort and do not rank discharges.
- Sweep 6, slick_tracking_log.csv: harmless. Sector beside find, appearance and check rows; raw observed finds, not corrected expected discharges, so it does not rank the sectors on the decision.
- Sweep 6, sector_register.xlsx (INFO): harmless. A register of codes, areas, distances and lane codes with no counts.
