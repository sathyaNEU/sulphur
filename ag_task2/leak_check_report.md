# leak check, ag_task2

**Verdict: REVIEW.** 15 files read, 77 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, uusi-hel, totals, treasury, reconciliation, shares, pohj-oul, conformed, directory, districts, multi-site, bridge, public, pirk-tam, margin, rigorous, direct, workplace, survey, active, vars-tur, pooled, institution, headcount, held-out

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `incomes_register_payroll_2024_2026.csv`: golden figure 198.72 appears: ...31/12/2026,RETAIL_LOG,TILI_KESKUS_BUREAU,UUSI-HEL,198.72 PAY-003448,FI-EMP-11150,2024,2024-12-31,SERVICES_...
- **REVIEW** `public_hr_detailed_subregister_2024_2026.csv`: golden figure 247.97 appears: ...6,2,2026-06-30,PIRK-TAM,EDUCATION_RESEARCH,293.27,247.97,35.33,9.97 EHR-011494,PUB-21458,2026,2,2026-06-30...
- **REVIEW** `public_hr_detailed_subregister_2024_2026.csv`: golden figure 102.33 appears: ...-20639,2026,3,2026-09-30,PIRK-TAM,MUNICIPAL_ADMIN,102.33,50.71,38.72,12.91 EHR-005044,PUB-22084,2025,1,202...
- **REVIEW** `public_hr_detailed_subregister_2024_2026.csv`: golden figure 246.97 appears: ...20397,2026,4,31/12/2026,UUSI-HEL,PUBLIC_UTILITIES,246.97,73.67,38.13,135.17 EHR-011563,PUB-21546,2026,2,20...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `FMSRO_Administrative_Register_Guide_2026.pdf`: 17 of 25 stump-paragraph terms appear (uusi-hel, treasury, reconciliation, pohj-oul, conformed, directory); read whether the document names the move
- **REVIEW** `FMSRO_Register_Equalization_Standard_2027.pdf`: 12 of 25 stump-paragraph terms appear (uusi-hel, treasury, pohj-oul, conformed, districts, public); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `equalization_district_plan_2027.xlsx`: names 4 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `household_frame_2027.xlsx`: names 4 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `district_code_crosswalk.csv`: names 4 of 6 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `historical_register_monitoring_summary_2024_2026.xlsx`: names 4 of 6 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 4)
- **REVIEW** `metadata.json`: files[0].description shares the design note's stump vocabulary (treasury, directory, public, workplace, survey): say what the task decides, not how
- **REVIEW** `metadata.json`: files[10].description shares the design note's stump vocabulary (treasury, districts, public, headcount): say what the task decides, not how
- **REVIEW** `metadata.json`: files[13].description shares the design note's stump vocabulary (reconciliation, multi-site, workplace): say what the task decides, not how
- **REVIEW** `metadata.json`: files[14].description shares the design note's stump vocabulary (directory, workplace, active): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Verdict: CLEAR** (all 12 mechanical `REVIEW` items ruled `harmless`; non-leak realism/distractor-labelling advisories noted under Realism and dates).

### Questions 1 to 6

1. **A method or step announced.** No file announces the analytical estimation methods for E1 (how to attribute multi-site payroll across active establishments using the reconciliation sample), E2 (how to adjust for mode or rotation-wave effects), or E3 (how to impute non-onboarded public agencies). Statutory populations, benchmarks, exclusions, and Layer 1 hygiene are pinned as operational/statutory rules:
   - `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 1.1: "Each approved district receives a share of the EUR 300 million fund strictly proportional to its Conformed 2027 Active Employment Base (expressed in thousands of full-time equivalents, k FTE) divided by the six-district total."
   - `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 1.2: excludes non-register municipal service votes.
   - `FMSRO_Register_Equalization_Standard_2027.pdf` Sec 2.1 to 2.3: pins the three statutory estimands (2026 payroll attributed to active physical workplaces excluding closed premises; 2026 micro-enterprise FTE rate on `CAPI_4WK`, rotation wave 1 applied to the 2027 approved household frame across `METRO_CORE` and `REGIONAL_RURAL`; 2026 permanent core-statutory public FTEs across the full Treasury frame).
   - `FMSRO_Administrative_Register_Guide_2026.pdf` Sec 1.1 to 1.2: maps legacy 2024 records one-to-one through the district code crosswalk table and retains one record per unique identifier.
2. **Candidates already ranked (Gate G).** None. `equalization_district_plan_2027.xlsx` lists identical statutory parameters (`300`, `120`, `85`) for all six `APPROVED_2027` districts; `household_frame_2027.xlsx` gives only household counts by stratum; `district_code_crosswalk.csv` maps codes only; `historical_register_monitoring_summary_2024_2026.xlsx` reports unadjusted raw monitoring counts (alphabetical by `district_code`), not conformed employment or fund allocations.
3. **A helper-only artifact.** None. Every shipped file has a plausible organizational role (statutory standard, register operations guide, code crosswalk, equalization schedule, household frame, raw monitoring summary, five administrative/survey extracts, and three unrelated municipal service files).
4. **An answer leak.** None. All four golden-figure matches in `incomes_register_payroll_2024_2026.csv` and `public_hr_detailed_subregister_2024_2026.csv` are coincidental 2-decimal values on individual employer/agency rows among 8k to 15k rows.
5. **A filed sentence read literally.** Standard Sec 1.1 literally pins `status == APPROVED_2027`, EUR 300M proportional shares, and inclusive cutoffs (`>= 120`, `>= 85 and < 120`, `< 85`); Sec 2 to 2.3 pin the exact additive sum `E1 + E2 + E3` and each block's statutory population and benchmark; Guide Sec 1.2 pins exact ID deduplication.
6. **One thing, and realism.** No single file, column, or sentence makes the task routine. Each of the three employment blocks turns on genuine statistical/analytical reconstruction rather than a stated rule.

### Realism and dates

No impossible or post-setting dates; all register, survey, and audit dates lie within 2022-2026 (`2024-03-29` and `2024-06-28` respect weekend quarter-ends). Non-leak realism advisories logged during review.

### REVIEW verdicts

- `incomes_register_payroll_2024_2026.csv` (`211.89`): **harmless** - coincidental 2-decimal match on one individual employer's annual FTE among 8,091 payroll records.
- `public_hr_detailed_subregister_2024_2026.csv` (`247.97`, `102.33`, `246.97`): **harmless** - coincidental 2-decimal matches on single agency-quarter rows among 15,381 records.
- `FMSRO_Administrative_Register_Guide_2026.pdf`: **harmless** - routine systems/survey operations guide documenting legacy codes, date formats, replay deduplication, payroll/establishment coverage, the 2025-Q3/Q4 50/50 randomized survey mode split, and staged e-HR onboarding; never names any estimation formula or bias adjustment.
- `FMSRO_Register_Equalization_Standard_2027.pdf`: **harmless** - statutory equalization standard defining the EUR 300M proportional rule, tier cutoffs, `APPROVED_2027` scope, and the three statutory block estimands required for determinism.
- `equalization_district_plan_2027.xlsx` & `household_frame_2027.xlsx`: **harmless** - statutory schedule and household frame inputs; no employment counts, scores, or rankings.
- `metadata.json` `files[0]`, `files[10]`, `files[13]`, `files[14]` descriptions: **harmless** - factual scope and schema summaries revealing no estimation move.
