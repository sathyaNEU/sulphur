# leak check, ag_task5

**Verdict: REVIEW.** 18 files read, 62 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: commissioning, retrofit, attrition, missed, operator, shortcut, operator-hours, individual, overhead, slippage, held-out, standard, height, vibration, reflex, native-unit, rigorous, fixture, distinct, torque, method, trailing, upward, human-factors, shoulder

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: 6 of 25 stump-paragraph terms appear (missed, operator, operator-hours, standard, vibration, torque); read whether the document names the move
- **REVIEW** `LPA_Plant_Operations_Charter_2026.pdf`: 8 of 25 stump-paragraph terms appear (commissioning, operator, standard, height, vibration, fixture); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 2)
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: names 8 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `LPA_Plant_Operations_Charter_2026.pdf`: names 8 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `cell_code_crosswalk.csv`: names 8 of 11 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `capital_ergonomics_plan_2027.xlsx`: 10 ISO dates after 2026-12-31, e.g. 2027-01-01, 2027-01-10, 2027-01-15, 2027-02-01, 2027-02-15
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: 7 ISO dates after 2026-12-31, e.g. 2027-01-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 18 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 3)
- **REVIEW** `metadata.json`: files[0].description shares the design note's stump vocabulary (operator, operator-hours, standard): say what the task decides, not how
- **REVIEW** `metadata.json`: files[14].description shares the design note's stump vocabulary (operator, operator-hours, height, fixture): say what the task decides, not how
- **REVIEW** `metadata.json`: files[16].description shares the design note's stump vocabulary (operator, vibration, torque): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Isolated Leak-Reader Pass 2 (2026-12-08)

- **Verdict:** `CLEAR` (`prompt.txt` md5 `6b7e8b798129198fd24077240e40f55b`, `target.zip` md5 `3a6454aaba9f7c1cdd3a3b20911c58b7`, 18 files inspected strictly inside `/tmp/leak-ag_task5/`).
- **Mechanical REVIEW rulings (5/5 `harmless`):**
  1. `LPA_Ergonomic_Safety_Standard_2027.pdf` (6 of 25 stump terms): `harmless` (pure 2027 ergonomic accounting standard defining planned 2027 operator-hours denominator, the three additive risk streams, all three EHS severity tiers in Sec 1.2(a), and the inclusive 20.00 threshold; zero modeling or analytical hints).
  2. `LPA_Plant_Operations_Charter_2026.pdf` (8 of 25 stump terms): `harmless` (operational governance and system cutover records only; zero regression, learning-curve, or slippage hints).
  3. `production_schedule_and_staffing_2027.xlsx` (8 of 11 candidates beside numbers): `harmless` (canonical cell-order 2027 schedule, fixture offset, and operator-SKU allocation input; zero ranking on the decision question, Gate G clear).
  4. `capital_ergonomics_plan_2027.xlsx` (10 post-2026 ISO dates): `harmless` (planned 2027 commissioning schedule dates only, zero leaked 2027 actuals).
  5. `production_schedule_and_staffing_2027.xlsx` (7 post-2026 ISO dates): `harmless` (scheduled `2027-01-01` fixture effective dates only, zero leaked 2027 actuals).
- **Questions 1 to 6:** Zero method announcements, zero Gate G ranking artifacts, zero helper-only artifacts, zero answer leaks, literal policy reading clean, no single-fact collapse.
