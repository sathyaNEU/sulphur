# leak check, ag_task7

**Verdict: REVIEW.** 15 files read, 75 golden figures and 14 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: acuity, zuri-ksp, genv-hug, base-uni, complication, dropped, paired, unstandardized, compliant, bundled, telemetry, procedure-standardized, tici-eoc, method, shortcut, staging-hub, workups, overrun, z-score, paired-workup, cascade, misclassified, hurried, evidence, step-by-step

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `surgical_acuity_cost_panel_2024_2026.csv`: golden figure 0.8249 appears: ...001815,2025-05-17,GENV-HUG,PRIMARY_CARE_REFERRAL,-0.8249,21106.95 CAS-2026-017938,2026-12-27,VAUD-CHU,HOSP...
- **REVIEW** `surgical_acuity_cost_panel_2024_2026.csv`: golden figure 0.2041 appears: ...24-000146,2024-06-09,CH-H4,PRIMARY_CARE_REFERRAL,-0.2041,22869.07 CAS-2025-010407,2025-06-16,VAUD-CHU,PRIM...
- **REVIEW** `HMHQC_Clinical_Operations_Manual_2026.pdf`: carries 3 of 3 distinctive words of the committed call: 'ZURI-KSP, BASE-UNI, BERN-INS'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `HMHQC_Clinical_Operations_Manual_2026.pdf`: 9 of 25 stump-paragraph terms appear (acuity, zuri-ksp, genv-hug, base-uni, complication, paired); read whether the document names the move
- **REVIEW** `HMHQC_Quality_Cost_Standard_2027.pdf`: 4 of 25 stump-paragraph terms appear (acuity, complication, bundled, overrun); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `consortium_cost_bulletin_2024_2026.xlsx`: names 7 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `hospital_network_roster_2027.xlsx`: names 7 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `HMHQC_Clinical_Operations_Manual_2026.pdf`: names 6 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `hospital_code_crosswalk.csv`: names 7 of 14 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 1)
- **REVIEW** `canteen_refrigeration_checks_2026.xlsx`: columns a generator names and an organisation does not: chiller_temp_c, freezer_temp_c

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

## 11 prompt gate (clean)

## Solver's-eye read

Isolated `leak-reader` Pass 2 (`378434b1`) audited `/tmp/leak-ag_task7-v2/` (prompt MD5 `48b53b3fb41c856e831b74a382221bb0`, target.zip MD5 `85b828749e8d31611ea7d652f450d35c`):

- **Questions 1 to 6:** None (no analytical method, statistical estimator, bias correction, or telemetry tracing algorithm in either PDF; no candidate rankings or scores; no helper-only artifacts; no answer leaks; all statutory clauses read literally; three disjoint mechanisms across transfer attribution, paired-workup measurement-error correction, and multi-ward telemetry spike tracing).
- **Realism and dates:** Strictly positive costs across all sampled/full clinical panels and overrun records; non-synchronized independently jittered hospital incident schedules; uniform 2025-01-01 CH-H1..CH-H6 cutover across all feeds; crisp single-page LibreOffice PDFs matching issue dates <= 2026-12-31; realistic laundry, canteen, and telemetry distributions.
- **REVIEW verdicts (8/8 harmless):**
  - `surgical_acuity_cost_panel_2024_2026.csv` (`0.8249`, `0.2041`): harmless coincidental patient acuity floats.
  - `HMHQC_Clinical_Operations_Manual_2026.pdf`, `HMHQC_Quality_Cost_Standard_2027.pdf`: harmless operational feed documentation and statutory circular with zero estimator names or shortcut hints.
  - `consortium_cost_bulletin_2024_2026.xlsx`, `hospital_network_roster_2027.xlsx`: harmless alphabetically/registry-ordered activity and roster tables with zero cost scores or compliance verdicts.
  - `canteen_refrigeration_checks_2026.xlsx`: harmless temperature column names inside an unlabelled non-clinical facilities workbook.
- **Verdict:** CLEAR
