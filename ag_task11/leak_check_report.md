# leak check, ag_task11

**Verdict: REVIEW.** 13 files read, 70 golden figures and 32 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: weekly, missed, cold-store, staging, export, exogenous, causal, raw-milk, seasonal, wien-ost, shortcut, demand, graz-stei, inns-tir, reflex, brand-app, anonymous, chilled, stockout, direct, instruments, channel, shocks, pass-through, legacy

## 3 answer figures in the pack (REVIEW 1)
- **REVIEW** `AFG_Trade_Promo_Governance_2027.pdf`: golden figure 120 appears: ...Margin Commercial Governance Decision Authorize 120 EUR k or higher Approve full 12-week national she...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `AFG_Trade_Promo_Governance_2027.pdf`: 5 of 25 stump-paragraph terms appear (weekly, cold-store, staging, chilled, direct); read whether the document names the move
- **REVIEW** `ERP_Channel_Cutover_Note_2025.pdf`: 11 of 25 stump-paragraph terms appear (weekly, cold-store, staging, export, wien-ost, graz-stei); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: "Report Wien Ost's incremental volume margin, Graz Steiermark's shelf-tag margin dilution, and Innsbruck Tirol's chilled-staging shortfall cost."

## 6 ranking artifacts (REVIEW 2, INFO 1)
- **REVIEW** `AFG_Trade_Promo_Governance_2027.pdf`: names 6 of 32 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `retail_partner_banner_master.xlsx`: names 7 of 32 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `ERP_Channel_Cutover_Note_2025.pdf`: names 9 of 32 answer-set candidates; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `coldstore_campaign_schedule_2027.csv`: 112 ISO dates after 2026-10-31, e.g. 2027-03-01, 2027-03-08, 2027-03-15, 2027-03-22, 2027-03-29

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2 isolated leak-reader)

- **Verdict:** `CLEAR`
- **Summary:** Zero answer leaks, zero Gate G ranking artifacts, zero bypass tables, zero elasticity/IV or cold-store congestion method announcements, and zero post-cutoff realized dates. All 7 mechanical `REVIEW` lines reviewed (6 `harmless`, 1 non-leak `concern` on operational systems directory scope).
