# leak check, task6

**Verdict: REVIEW.** 14 files read, 86 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: co-insure, missed, retain, classes, golden, rigorous, cryogenic, valves, hydraulic, actuators, centrifugal, pressure, manifolds, optical, encoders, compressor, trains, switchgear, breakers, reflex, held-out, one-fact, over-correction, pooled, dropping

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `daily_load_exceedances_2024_2026.csv`: golden figure 0.4043 appears: ...1.37,0,0.1431 2024-10-10,Cryogenic Valves,56.35,0,0.4043 2024-10-10,Hydraulic Actuators,49.53,0,0.2186 202...
- **REVIEW** `unit_disruption_events_2024_2026.csv`: golden figure 0.4043 appears: ...4-03-21,04:31:35,Hydraulic Actuators,BEARING_TRIP,0.4043,POSTED EVT1491536,2024-03-21,05:07:09,Compressor...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `danube_fy2028_underwriting_basis.pdf`: 16 of 25 stump-paragraph terms appear (co-insure, retain, classes, cryogenic, valves, hydraulic); read whether the document names the move
- **REVIEW** `trustees_treaty_briefing_note_dec2026.docx`: 3 of 25 stump-paragraph terms appear (co-insure, retain, classes); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `trustees_treaty_briefing_note_dec2026.docx`: The earlier preliminary working draft dated 2026-09-18 is formally superseded and must be excluded from FY2028 treaty underwriting evaluations.

## 6 ranking artifacts (REVIEW 3, INFO 6)
- **REVIEW** `daily_load_exceedances_2024_2026.csv`: names 7 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `danube_fy2028_underwriting_basis.pdf`: names 10 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `fy2028_servicing_timetable.csv`: names 7 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `field_appraisal_brackets_2024_2026.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `field_diagnostic_inspections_2024_2026.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `installed_unit_register.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `intake_worksheet_assignments.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `service_batch_log_2024_2026.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `unit_disruption_events_2024_2026.csv`: names 7 of 10 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `service_batch_log_2024_2026.csv`: columns a generator names and an organisation does not: actual_window_hrs

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `fy2028_servicing_timetable.csv`: 236 ISO dates after 2027-01-15, e.g. 2027-07-10, 2027-07-11, 2027-07-12, 2027-07-13, 2027-07-28

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `danube_fy2028_underwriting_basis.pdf`: names 7 column(s) of the data files verbatim (actual_window_hrs, claim_id, clearance_ratio, nominal_window_hrs, record_status, revision_date): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Verdict: CLEAN** (isolated leak-reader Pass 2 on staged scratch copy of `prompt.txt` and all 14 `target/` files; `prompt.txt` `c1cb7cb8820cd4b49465bd1b130763f9`, `target.zip` `16fe379fb0edc63ff3e70d250f4623c8`).

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation, debiasing, weighting, or statistical modeling method is announced for R1, R2, or R3. Only archive-conformance steps, populations, windows, accounting weights, boundaries, and the chronological verification split are stated in `danube_fy2028_underwriting_basis.pdf` (Sections 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 3.1) and `trustees_treaty_briefing_note_dec2026.docx` (Section 2 date-format note).
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. All 14 files serve ostensible corporate roles (underwriting basis, Trustees committee briefing note, operational registers/logs, servicing timetable, printed worksheet schedule, and three corporate finance/operations schedules referenced in Section 4 of the briefing note).
4. **An answer leak.** none.
5. **A filed sentence read literally.** Sections 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, and 3.1 of `danube_fy2028_underwriting_basis.pdf` literally fix deduplication (`visit_id`, `claim_id`, `VOID_DUP`), ratified `2026-12-10` timetable scope, full active unit population including zero-visit units for R1, underlying edition-independent exceedance above EUR 85.0k for R2, steady-state annual run-rate 365-day SLA excess strictly above 2.0 h/day (excluding leap day 29 February) across servicing and non-service days for R3, unrounded `L_g = 0.55 * R1_g + 1.05 * R2_g + 0.60 * R3_g` against EUR 265.0k and EUR 365.0k retention boundaries, and the 2024 to 2025 trained / 2026 scored verification split.
6. **One thing.** none. Every component ask turns on substantive statistical distribution modeling rather than reading a single field or following a stated procedure.

### Realism and dates

All 14 file timestamps sit on realistic, distinct Austrian weekday business hours (`2024-01-03` for the worksheet schedule, `2026-12-15` to `2026-12-17` for governance documents and ratified timetable, and `2027-01-04` to `2027-01-13` skipping weekends and the 6 January Epiphany holiday for year-end 2026 exports). Historical logs end cleanly on `2026-12-31`, and forward FY2028 schedule dates (`2027-07-10` to `2028-06-22`) align cleanly with the standardized 365-day non-leap year.

### REVIEW verdicts

1. `daily_load_exceedances_2024_2026.csv` (`0.4043` on `2024-10-10`, Cryogenic Valves): **harmless** (incidental 4-decimal numeric coincidence in a 7,672-row daily time series).
2. `unit_disruption_events_2024_2026.csv` (`0.4043` on `2024-03-21`, Hydraulic Actuators): **harmless** (incidental 4-decimal numeric coincidence out of 146,997 raw event rows).
3. `danube_fy2028_underwriting_basis.pdf` (design-note vocabulary sweep): **harmless** (governing underwriting policy naming the seven equipment classes and three standard treaty tiers; names no analytical move).
4. `trustees_treaty_briefing_note_dec2026.docx` (design-note vocabulary sweep): **harmless** (committee minutes referring to the seven classes and January Trustees vote; names no analytical move).
5. `trustees_treaty_briefing_note_dec2026.docx` (announcements sweep: superseded `2026-09-18` draft): **harmless** (standard board-ratification version control confirming `2026-12-10` replaces `2026-09-18`).
6. `daily_load_exceedances_2024_2026.csv` (ranking artifacts sweep): **harmless** (raw daily operational log sorted by date and alphabetical class name; no scores or tiers).
7. `danube_fy2028_underwriting_basis.pdf` (ranking artifacts sweep): **harmless** (lists class names in prose and uniform policy thresholds/weights separately; scores no class).
8. `fy2028_servicing_timetable.csv` (ranking artifacts sweep): **harmless** (operational plant servicing schedule sorted by revision, class name, and sequence; no underwriting scores).
9. `service_batch_log_2024_2026.csv` (`actual_window_hrs`): **harmless** (standard operational duration column paired with `nominal_window_hrs`).
10. `fy2028_servicing_timetable.csv` (236 ISO dates `2027-07-10` to `2028-06-22`): **harmless** (prospective planned FY2028 schedule dates under pre-setting revision dates `2026-09-18` and `2026-12-10`).
11. `danube_fy2028_underwriting_basis.pdf` (names 7 data columns verbatim): **harmless** (organisation's formal CUO underwriting basis citing archive deduplication keys, status/revision governance fields, and ratio definitions).
