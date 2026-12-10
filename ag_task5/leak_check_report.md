# leak check, ag_task5

**Verdict: REVIEW.** 19 files read, 60 golden figures and 14 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: clinic, vibration, attrition, capture-recapture, occupational, missed, checks, cognitive, intake, dual-system, poisson, tool-hours, shortcut, ergonomic, linear, convex, operator-hours, primary, tooling, safety, heavy-housing, independent, operator, learning, accelerometer

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: candidate 'Musculoskeletal Overexertion' sits beside decision vocabulary: ...design, the filing must identify its Primary Risk Channel, defined as the single stream (Musculoskeletal Overexertion, Cognitive Assembly Error, or Hand-Arm Tooling) contributing the highest projected 2027 r...
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: candidate 'Arm Tooling' sits beside decision vocabulary: ...ed as the single stream (Musculoskeletal Overexertion, Cognitive Assembly Error, or Hand-Arm Tooling) contributing the highest projected 2027 rate on that cell. Designation Tier Projected 2...
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: candidate 'Cognitive Assembly Error' sits beside decision vocabulary: ...fy its Primary Risk Channel, defined as the single stream (Musculoskeletal Overexertion, Cognitive Assembly Error, or Hand-Arm Tooling) contributing the highest projected 2027 rate on that cell. Designa...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: 9 of 25 stump-paragraph terms appear (vibration, missed, cognitive, ergonomic, operator-hours, primary); read whether the document names the move
- **REVIEW** `LPA_Plant_Operations_Charter_2026.pdf`: 13 of 25 stump-paragraph terms appear (clinic, vibration, occupational, checks, intake, ergonomic); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `LPA_Ergonomic_Safety_Standard_2027.pdf`: names 5 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: names 8 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `LPA_Plant_Operations_Charter_2026.pdf`: names 8 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `cell_code_crosswalk.csv`: names 8 of 14 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `capital_ergonomics_plan_2027.xlsx`: 520 ISO dates after 2026-12-31, e.g. 2027-01-01, 2027-01-08, 2027-01-15, 2027-01-22, 2027-01-29
- **REVIEW** `production_schedule_and_staffing_2027.xlsx`: 7 ISO dates after 2026-12-31, e.g. 2027-01-01

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 19 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 5)
- **REVIEW** `metadata.json`: files[0].description shares the design note's stump vocabulary (ergonomic, operator-hours, primary, safety, operator): say what the task decides, not how
- **REVIEW** `metadata.json`: files[2].description shares the design note's stump vocabulary (clinic, occupational, intake, tooling, independent): say what the task decides, not how
- **REVIEW** `metadata.json`: files[6].description shares the design note's stump vocabulary (intake, safety, operator): say what the task decides, not how
- **REVIEW** `metadata.json`: files[10].description shares the design note's stump vocabulary (clinic, occupational, operator): say what the task decides, not how
- **REVIEW** `metadata.json`: files[16].description shares the design note's stump vocabulary (vibration, tooling, operator): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read (Pass 1, isolated leak-reader on target.zip + prompt.txt)

- **Verdict:** **CLEAR** (0 leaks across Q1-Q6; all mechanical REVIEW lines ruled harmless).
- **Q1 (Prompt & Method Leak):** Clear. `prompt.txt` states only the operational WHAT (whether each Gothenburg cell needs workstation redesign rather than routine monitoring for the 2027 review, what is driving the risk in each, and a linked Excel workbook). Neither governing PDF, nor any spreadsheet tab, nor any CSV column signposts or gives away any statistical estimator (capture-recapture, officer/audit suppression, attrition survival, learning curve, post-overhaul sampling bias, bearing wear formula, or A(8) / ISO 5349 threshold).
- **Q2 (Answer / Ranking Leak):** Clear. Zero projected rates, designations, rankings, or primary risk channels appear anywhere in the 19 input files; all governance and planning tables list cells in canonical order `VALV-01` through `SEAL-07`.
- **Q3 (Distractor Callout Leak):** Clear. All three distractor files (`LPA_Facility_Energy_Audit_2026.pdf`, `plant_compressed_air_telemetry_2026.csv`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`) are unlabelled, authentic Gothenburg plant documents never named or dismissed in any ergonomic document.
- **Q4 (Setting Date & Chronology Realism):** Clear. Mid-December 2026 governance PDFs/schedules (`2026-12-14`, `2026-12-16`, `2026-12-17`, `2026-12-18`), historical 2024-2026 logs ending `<= 2026-12-30` (with late-2023 baseline overhaul `2023-12-28` and 2022-2026 certifications), and prospective 2027 operating plans (`2027-01-01` onward) are chronologically consistent with a `2026-12-31` cut-off.
- **Q5 (Container / Author / Schema / Realism Tells):** Clear. Container gate PASS (0 FAIL, 0 WARN); LibreOffice 24.2 Writer PDFs and visible-only XLSX sheets carry distinct Swedish human authors (`Maria Berglund`, `Sven Eklund`, `Anders Lindquist`) with zero hidden sheets, comments, or synthetic tells; zero helper/giveaway columns exist across all 13 CSVs.
- **Q6 (Mechanical REVIEW disposition):** All mechanical REVIEW lines ruled harmless: risk channel names and tier labels in `LPA_Ergonomic_Safety_Standard_2027.pdf` are required compliance taxonomy definitions; domain nouns in both governing PDFs describe operational plant records without prescribing any estimator; cell tables follow canonical `01`..`07` order without ranking; `2027-*` dates in `capital_ergonomics_plan_2027.xlsx` and `production_schedule_and_staffing_2027.xlsx` are prospective 2027 operating baseline schedules.
