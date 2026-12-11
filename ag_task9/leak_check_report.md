# leak check, ag_task9

**Verdict: REVIEW.** 15 files read, 77 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: bypass, storage, thom-kam, skee-ter, colu-rev, catchment, overbank, floodplain, woody-debris, backwater, debris, rating, basins, historical, standard, shortcut, required, missed, routine, dropped, naturalized, recorded-stage, method, relief, bankfull

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `BCRBFA_Freshet_Levee_Standard_2027.pdf`: golden figure 1.1 appears: ...ope, Eligible Sub-Basins, and Statutory Threshold 1.1 Eligible Sub-Basins and Classification Rule: As o...
- **REVIEW** `bcrbfa_vehicle_fleet_review_2026.pdf`: golden figure 100 appears: ...Trucks Jan-Oct Distance (km) Shop Services Avg L/100km Mission District Yard 6 184,200 23 13.8 Kamloop...
- **REVIEW** `depot_fuel_invoices_2026.csv`: golden figure 161.95 appears: ...4,2026-05-02,Kamloops,REGULAR_UNLEADED,96.0,1.687,161.95 FLT-2026-0085,2026-05-09,Prince George,PREMIUM_UN...
- **REVIEW** `BCRBFA_Freshet_Levee_Standard_2027.pdf`: carries 3 of 3 distinctive words of the committed call: 'Levee Crest Reinforcement'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `BCRBFA_Freshet_Levee_Standard_2027.pdf`: 16 of 25 stump-paragraph terms appear (bypass, storage, thom-kam, skee-ter, colu-rev, catchment); read whether the document names the move
- **REVIEW** `BCRBFA_Hydrometric_Operations_Manual_2026.pdf`: 9 of 25 stump-paragraph terms appear (bypass, storage, thom-kam, skee-ter, colu-rev, catchment); read whether the document names the move

## 6 ranking artifacts (REVIEW 3, INFO 1)
- **REVIEW** `BCRBFA_Hydrometric_Operations_Manual_2026.pdf`: names 6 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `annual_hydrometric_bulletin_2024_2026.xlsx`: names 6 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `basin_levee_roster_2027.xlsx`: names 6 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `basin_code_crosswalk.csv`: names 6 of 10 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)
## Solver's-eye read (v3 isolated leak-reader c67f2dc1)

- **Verdict:** `CLEAR`
- **Summary:** All 15 files inspected (3 single-page LibreOffice PDFs visually verified crisp with dates <= 2026-12-31, 6 workbooks with distinct authors and zero hidden sheets, 6 CSVs with positive stages/flows and uniform 2025-01-01 BC-B1..BC-B6 cutover). Zero answer leaks, zero Gate G ranking artifacts, zero helper-only files, zero method or trap announcements, exact arithmetic across all 3 non-hydrometric distractors. All 9 mechanical `REVIEW` lines and 1 `INFO` line confirmed `harmless`.
