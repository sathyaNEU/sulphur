# leak check, ag_task4

**Verdict: REVIEW.** 16 files read, 64 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ipsw-cor, loga-hub, caba-int, feeder, dropped, culvert, linear, evidence, precinct, precincts, spillover, pooled, wrongly, hurried, cadastral, step-by-step, unfinished, crosswalk, adjacent, method, shortcut, arterial-only, covariate, wynn-prt, right-censored

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `commercial_mobility_rebate_pilot_2024_2026.csv`: golden figure 100.11 appears: ...,WYNN-PRT,LIGHT_INDUSTRIAL,3.045,51,1900,ENROLLED,100.11 MOB-000827,QLD-RE-10138,2026-H1,30/06/2026,2026,R...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `MBMTIC_Capital_Appraisal_Standard_2027.pdf`: 3 of 25 stump-paragraph terms appear (culvert, precinct, adjacent); read whether the document names the move
- **REVIEW** `MBMTIC_Engineering_Data_Operations_Manual_2026.pdf`: 10 of 25 stump-paragraph terms appear (ipsw-cor, loga-hub, caba-int, feeder, culvert, precinct); read whether the document names the move

## 6 ranking artifacts (REVIEW 3, INFO 1)
- **REVIEW** `capital_upgrade_proposals_2027.xlsx`: names 9 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `historical_corridor_appraisal_summary_2024_2026.xlsx`: names 9 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `precinct_rebate_schedule_2027.xlsx`: names 9 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `precinct_code_crosswalk.csv`: names 9 of 11 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[12].description shares the design note's stump vocabulary (feeder, precinct, adjacent): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated `leak-reader` (`7612850b0c209343dd2d69ced6ae4029`) read only `/tmp/leak-ag_task4-v2/` (`prompt.txt` md5 `29f2498bdc449a8f657963cedb5b289e`, `target.zip` md5 `8dd044f59d7658f45830762557d3ee46`, `metadata.json`, and all 16 files in `target/`).

- **Verdict:** `CLEAR` (`FIX_NOW`: none).
- **Questions 1 to 6:** No method, estimator, or analytical stump move is announced; no file ranks the six corridors on the funding decision; no helper-only artifact or golden answer figure leaks; no dates appear after `2026-12-31`; filed policy constants (`AUD 190.0M`, `AUD 17.00M/yr`, `AUD 32.00/person-hr`, `500 hrs`, `1.24 occ`, `AUD 24.00/trip`) define the literal accounting identity without naming any statistical model.
- **REVIEW verdicts (all 6 ruled `harmless`):**
  1. `commercial_mobility_rebate_pilot_2024_2026.csv` (`100.11`): `harmless` -- coincidental individual parcel annualized peak car trips value (`100.11` trips/emp/yr) matching an unrelated six-precinct aggregate figure.
  2. `MBMTIC_Capital_Appraisal_Standard_2027.pdf` (3/25 stump terms: `culvert`, `precinct`, `adjacent`): `harmless` -- standard policy domain nouns defining the three-stream appraisal scope.
  3. `MBMTIC_Engineering_Data_Operations_Manual_2026.pdf` (10/25 stump terms: precinct codes, `feeder`, `culvert`, `precinct`): `harmless` -- standard engineering archive descriptions and data-hygiene conventions without naming any econometric move.
  4. `capital_upgrade_proposals_2027.xlsx`, `historical_corridor_appraisal_summary_2024_2026.xlsx`, `precinct_rebate_schedule_2027.xlsx` (ranking artifacts): `harmless` -- input planning schedules and descriptive historical summaries listing corridors with no net economic scores, rankings, or funding calls.
  5. `metadata.json` `files[12].description` (`feeder`, `precinct`, `adjacent`): `harmless` -- factual column description of the road network adjacency table with no methodological guidance.
