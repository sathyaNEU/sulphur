# leak check, ag_task8

**Verdict: REVIEW.** 15 files read, 71 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: rosk-sja, oden-syd, esbj-ves, standard, dropped, discontinuation, kobe-hov, outreach, aalb-nor, held-out, evidence, monthly, proportional, renewal-anniversary, cohorts, renewal, misclassified, hurried, refill-cycle, step-by-step, unfinished, crosswalk, modeling, cohort, method

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `DRPDN_Adherence_Intervention_Standard_2027.pdf`: 12 of 25 stump-paragraph terms appear (rosk-sja, oden-syd, esbj-ves, standard, discontinuation, kobe-hov); read whether the document names the move
- **REVIEW** `DRPDN_Dispensing_Registry_Manual_2026.pdf`: 14 of 25 stump-paragraph terms appear (rosk-sja, oden-syd, esbj-ves, standard, discontinuation, kobe-hov); read whether the document names the move

## 6 ranking artifacts (REVIEW 5, INFO 1)
- **REVIEW** `annual_persistence_bulletin_2024_2026.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `cohort_cycle_mix_plan_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `formulary_transition_schedule_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `outreach_staffing_plan_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `regional_pharmacy_roster_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `region_code_crosswalk.csv`: names 6 of 8 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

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

## 11 prompt gate (clean)

## Solver's-eye read

Isolated `leak-reader` (`7666f70b`) audited `/tmp/leak-ag_task8-v2/` (prompt MD5 `4fe73c9dea462a60c64715e67a48e297`, target.zip MD5 `7650d24667972ecdc33db4b097944ba4`, unchanged through Pass 2):

- **Questions 1 to 6:** None (no analytical method, statistical estimator, bias correction, or shortcut warning in either governing PDF; no candidate rankings or scores; no helper-only artifacts; no answer leaks; all statutory clauses read literally; no single file or column makes the task routine across three orthogonal pharmacoepidemiology mechanisms).
- **REVIEW verdicts (7/7 harmless):**
  - `DRPDN_Adherence_Intervention_Standard_2027.pdf`: harmless (statutory circular defining active scope, 160.0 threshold, and three contracted estimands with zero method coaching).
  - `DRPDN_Dispensing_Registry_Manual_2026.pdf`: harmless (IT feed documentation explaining legacy codes, date formats, duplicate retries, and operational schemas with zero analytical hints).
  - `annual_persistence_bulletin_2024_2026.xlsx`: harmless (alphabetically sorted factual volume/activity summary with zero discontinuation rates, scores, or rankings).
  - `cohort_cycle_mix_plan_2027.xlsx`, `formulary_transition_schedule_2027.xlsx`, `outreach_staffing_plan_2027.xlsx`, `regional_pharmacy_roster_2027.xlsx`: harmless (official 2027 planning inputs with ACTIVE_2027 and DRAFT_2026 records; zero scores or verdicts).
- **Verdict:** CLEAR
