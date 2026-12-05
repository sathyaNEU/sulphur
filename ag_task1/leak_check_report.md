# leak check, ag_task1

**Verdict: REVIEW.** 19 files read, 91 golden figures and 25 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, omnibus, haircuts, nord-eq, wrong-way, alpen-ir, jura-cm, policy, lct-lr-, collateral, haircut, offset, intraday, shortcut, stock-flow, expand, snapshots, family, volatility, offsets, method, golden, falsification, ultimate-parent, alignment

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `limmat_liquidity_reserve_policy_2027.pdf`: golden figure 2.3 appears: ...e sum of H_{b,stress,2027} across all six books. 2.3 Effective Omnibus Cross-Margin Offset (theta_{b,e...
- **REVIEW** `limmat_liquidity_reserve_policy_2027.pdf`: carries 5 of 5 distinctive words of the committed call: 'Total Pool 2027 5-Day ES95 Stress Liquidity Reserve of CHF 348.25 M'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `limmat_liquidity_reserve_policy_2027.pdf`: 13 of 25 stump-paragraph terms appear (omnibus, nord-eq, alpen-ir, jura-cm, policy, lct-lr-); read whether the document names the move
- **REVIEW** `treasury_liquidity_committee_brief_2027.pdf`: 5 of 25 stump-paragraph terms appear (nord-eq, alpen-ir, jura-cm, policy, lct-lr-); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `treasury_liquidity_committee_brief_2027.pdf`: Book-level dispositions must be supported by full reconciliation schedules.

## 6 ranking artifacts (REVIEW 1, INFO 1)
- **REVIEW** `limmat_liquidity_reserve_policy_2027.pdf`: names 13 of 25 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `treasury_liquidity_committee_brief_2027.pdf`: names 4 of 25 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 3)
- **REVIEW** `clearing_subaccount_crosswalk.csv`: 18 ISO dates after 2027-01-12, e.g. 2099-12-31
- **REVIEW** `entity_guarantee_hierarchy.csv`: 216 ISO dates after 2027-01-12, e.g. 2099-12-31
- **REVIEW** `exchange_delivery_calendar_2026_2027.csv`: 19 ISO dates after 2027-01-12, e.g. 2027-03-15, 2027-03-16, 2027-03-18, 2027-06-14, 2027-06-15

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 19 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, isolated `leak-reader` 1afb29cf4c1240243fc3d4d1b8cb0af1)

- **Verdict:** `PASS (clean)`
- **Scope:** Read-only audit of `/tmp/leak-ag_task1/` (`prompt.txt`, all 19 input files including extracted PDFs and `office_text/*.xlsx.txt`). Never solved the task.
- **Pass 1 resolutions verified:** `VOL_SCALE_2027 = 1.18x` pinned cleanly in Policy Section 2.1, `standing baseline reserve` pinned cleanly in Policy Section 2.3, 252 trading days pinned cleanly in Policy Section 1.2, zero raw formula cues, zero method/stump leaks.
- **Adjudication of `leak.py` REVIEW lines:**
  - Sweep 3 (`limmat_liquidity_reserve_policy_2027.pdf`): `harmless` (defines the policy KPI name only; carries zero forecast values).
  - Sweep 4 (`limmat_liquidity_reserve_policy_2027.pdf`, `treasury_liquidity_committee_brief_2027.pdf`): `harmless` (domain terms and book identifiers; zero methodological hints or stump naming).
  - Sweep 5 (`treasury_liquidity_committee_brief_2027.pdf`): `harmless` (standard board governance phrasing).
  - Sweep 6 (`limmat_liquidity_reserve_policy_2027.pdf`): `harmless` (lists all 6 books neutrally without ranking or classification).
  - Sweep 9 (`clearing_subaccount_crosswalk.csv`, `entity_guarantee_hierarchy.csv`, `exchange_delivery_calendar_2026_2027.csv`): `harmless` (sentinel `2099-12-31` open-ended validity dates and forward 2027 scheduled exchange delivery calendar dates required by the prompt).
