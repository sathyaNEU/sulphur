# leak check, ag_task12

**Verdict: REVIEW.** 16 files read, 61 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: luik-maas, leuv-brab, brug-kust, char-samb, gent-leie, namu-arde, missed, staleness, shortcut, active, policy, interval-censored, workflow, cached, antw-noord, reflex, portfolios, native-unit, reactivation, guarantee, regression, checks, spread, rigorous, belgian

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `BSK_Collections_Operations_Charter_2026.pdf`: 11 of 25 stump-paragraph terms appear (luik-maas, leuv-brab, brug-kust, char-samb, gent-leie, namu-arde); read whether the document names the move
- **REVIEW** `BSK_Credit_Recovery_Valuation_Policy_2027.pdf`: 4 of 25 stump-paragraph terms appear (active, policy, portfolios, guarantee); read whether the document names the move

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `collections_budget_allocation_2026.xlsx`: names 6 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `portfolio_bids_and_schedules_2027.xlsx`: names 6 of 7 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `book_code_crosswalk.csv`: names 6 of 7 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 2)
- **REVIEW** `loan_guarantee_register_2026.csv`: 2176 ISO dates after 2026-12-31, e.g. 2027-03-20, 2027-03-21, 2027-03-22, 2027-03-23, 2027-03-24
- **REVIEW** `portfolio_bids_and_schedules_2027.xlsx`: 7 ISO dates after 2026-12-31, e.g. 2027-01-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 1)
- **REVIEW** `metadata.json`: files[5].description shares the design note's stump vocabulary (active, portfolios, belgian): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Isolated leak-reader clearance (Stage 4 determinism reship)

- **Verdict:** `CLEAR` (`0` leaks, `0` spoon-feeding across Q1-Q6; read strictly from isolated scratch copy `/tmp/leak-ag_task12/`).
- Confirmed `BSK_Collections_Operations_Charter_2026.pdf` Section 2.2 states only neutral operational governance (twenty accredited regional servicing and judicial bailiff panels `PNL-*` per center and operational panel-transfer definition) with zero mention of `workflow_event_log_2024_2026.csv`, `handler_id`, sorting keys, cost regression, the 2025 guarantee regime break, or calendar-time exposure estimation.
- Confirmed all 7 mechanical `REVIEW` lines above are harmless operational metadata (candidate names in charter/schedules, future 2027 maturity/bid dates in contracts, neutral file description).
