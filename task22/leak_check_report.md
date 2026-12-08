# leak check, task22

**Verdict: REVIEW.** 14 files read, 88 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ledger, record, cienega, turkey, opened, service, behind, ticket, lockout, missed, lateral, device, calling, forced, supply, spread, graded, result, reflex, golden, counts, member, tickets, switching, inside

## 2 author vocabulary (REVIEW 1)
- **REVIEW** `outage_ticket_procedure.pdf`: \bthe model\b x1: ...e circuit it is normally fed from. Retired service locations stay on the model until the mapping crew removes the service drop; the customer file ho...

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `board_policy_412.pdf`: 6 of 25 stump-paragraph terms appear (opened, service, ticket, supply, member, tickets); read whether the document names the move
- **REVIEW** `outage_ticket_procedure.pdf`: 9 of 25 stump-paragraph terms appear (record, opened, service, behind, ticket, device); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: "Lead the spreadsheet with the list, backed by each circuit's customer-minutes from substation breaker lockouts, its customers interrupted by line recloser lockouts and its customer-minutes from fuse and transformer outag"

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `device_register.xlsx`: names 4 of 5 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 3)
- **REVIEW** `airfield_weather_hourly_2023-10_2026-09.csv`: columns a generator names and an organisation does not: temp_f
- **REVIEW** `dispatch_switching_log_2019-2026.xlsx`: columns a generator names and an organisation does not: Device
- **REVIEW** `outage_tickets_2019-10_2026-09.csv`: columns a generator names and an organisation does not: device_type, device_id

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `outage_ticket_procedure.pdf`: names 9 column(s) of the data files verbatim (Line sections, Substation, Ticket, circuit, class, crew): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)
