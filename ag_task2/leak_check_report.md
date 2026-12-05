# leak check, ag_task2

**Verdict: REVIEW.** 15 files read, 89 golden figures and 31 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: canvass, visibility, missed, standard, payroll, pooled, conflict, reactivation, graz-st, leob-mt, liez-en, dormant, stmk-reg-, shortcut, independent, industrial-park, spells, linkage, enterprise, method, golden, weibull, survival, age-cohort, fellegi-sunter

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `steiermark_register_standard_2027.pdf`: golden figure 4.1 appears: ...rds apply. 4. 2027 Municipal Economic Grant Tiers 4.1 Each district is assigned independently to one of...
- **REVIEW** `steiermark_register_standard_2027.pdf`: carries 4 of 4 distinctive words of the committed call: 'Total Official Active Enterprises of 64,847'

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `commercial_vehicle_fleet_report_2026.pdf`: 3 of 25 stump-paragraph terms appear (graz-st, leob-mt, liez-en); read whether the document names the move
- **REVIEW** `steiermark_register_standard_2027.pdf`: 13 of 25 stump-paragraph terms appear (canvass, standard, payroll, reactivation, graz-st, leob-mt); read whether the document names the move
- **REVIEW** `styria_enterprise_register_brief_2026.pdf`: 9 of 25 stump-paragraph terms appear (canvass, standard, payroll, graz-st, leob-mt, liez-en); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 1)
- **REVIEW** `steiermark_register_standard_2027.pdf`: names 13 of 31 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `styria_enterprise_register_brief_2026.pdf`: names 5 of 31 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 4)
- **REVIEW** `area_frame_canvass_2026.csv`: columns a generator names and an organisation does not: physically_located_flag
- **REVIEW** `linkage_candidate_pairs_2026.csv`: columns a generator names and an organisation does not: bic_birth_conflict_flag
- **REVIEW** `unlinked_distinct_pairs_2026.csv`: columns a generator names and an organisation does not: bic_birth_conflict_flag
- **REVIEW** `verified_fbnr_pairs_2026.csv`: columns a generator names and an organisation does not: bic_birth_conflict_flag

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 2)
- **REVIEW** `metadata.json`: decision shares the design note's stump vocabulary (standard, stmk-reg-, enterprise): say what the task decides, not how
- **REVIEW** `metadata.json`: files.dormant_payroll_pool_2026.csv.covers shares the design note's stump vocabulary (payroll, dormant, spells, enterprise): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, isolated `leak-reader` 86423628b8b33233ed609580df8deca3)

- **Verdict:** `CLEAR`
- **Scope:** Read-only audit of `/tmp/leak-ag_task2/` (`prompt.txt`, all 15 input files including extracted PDFs and `office_text/*.xlsx.txt`). Never solved the task.
- **Pass 1 resolutions verified:** Clean 1-page `steiermark_register_standard_2027.pdf` with zero raw LaTeX/ASCII math and zero estimator hints; accurate Styria NUTS-3 references (`AT221..AT226`); chronological `FB-` IDs & shuffled CSVs; realistic linkage admin IDs & `linkage_score`/`reactivated_in_target_year` naming; distinct transport author (`Kerstin Hofbauer`); urban-largest non-round counts.
- **Adjudication of `leak.py` REVIEW lines:**
  - Sweep 3 (`steiermark_register_standard_2027.pdf`): `harmless` (section number `4.1` and KPI name only; zero count values).
  - Sweep 4 (`steiermark_register_standard_2027.pdf`, `styria_enterprise_register_brief_2026.pdf`, `commercial_vehicle_fleet_report_2026.pdf`): `harmless` (standard official-statistics domain terminology and district codes; zero methodological hints).
  - Sweep 6 (`steiermark_register_standard_2027.pdf`): `harmless` (lists all 7 districts neutrally without ranking or classification).
  - Sweep 8 (`area_frame_canvass_2026.csv`, linkage CSVs): `harmless` (authentic statistical-office binary indicator columns).
  - Sweep 13 (`metadata.json`): `harmless` (internal build metadata not shipped in `target.zip`).
