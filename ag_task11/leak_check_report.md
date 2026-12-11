# leak check, ag_task11

**Verdict: REVIEW.** 15 files read, 70 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: barc-cat, vale-lev, sevi-and, staggered, cross-price, elasticity, own-price, labelled, standard, causal, regions, margin, static, dropped, prior-shift, method, shortcut, maturity, substitute, demand, volunteered, receipt-scan, re-estimation, identification, independent

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `SOLT_Brand_Campaign_Standard_2027.pdf`: 7 of 25 stump-paragraph terms appear (barc-cat, vale-lev, sevi-and, standard, regions, margin); read whether the document names the move
- **REVIEW** `SOLT_Commercial_Analytics_Manual_2026.pdf`: 7 of 25 stump-paragraph terms appear (barc-cat, vale-lev, sevi-and, standard, regions, margin); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 2)
- **REVIEW** `annual_commercial_activity_2024_2026.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `commercial_region_roster_2027.xlsx`: names 6 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `SOLT_Commercial_Analytics_Manual_2026.pdf`: names 6 of 8 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `region_code_crosswalk.csv`: names 6 of 8 answer-set candidates; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `ctv_regional_panel_2024_2026.csv`: columns a generator names and an organisation does not: ctv_active_flag
- **REVIEW** `shopper_campaign_panel_2025_2026.csv`: columns a generator names and an organisation does not: reported_adopted_flag

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `SOLT_Commercial_Analytics_Manual_2026.pdf`: names 5 column(s) of the data files verbatim (basket_affinity_z, category_velocity_z, receipt_scan_status, reported_adopted_flag, status): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 11 prompt gate (clean)
## Solver's-eye read (v3 isolated leak-reader 234f3c86)

- **Verdict:** `CLEAR`
- **Summary:** All 15 files inspected (3 single-page LibreOffice PDFs visually verified crisp with dates <= 2026-12-31, 7 workbooks with zero hidden sheets, 5 CSVs with positive margins/prices/volumes and uniform 2025-01-01 ES-R1..ES-R6 cutover). Zero answer leaks, zero Gate G ranking artifacts, zero helper-only files, zero method or trap announcements, exact arithmetic across all 3 non-commercial distractors. All 7 mechanical `REVIEW` lines audited (6 `harmless`, 1 non-leak `concern` on operational column naming in SOLT-OPS-2026-12).
