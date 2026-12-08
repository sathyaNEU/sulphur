# leak check, task22

**Verdict: REVIEW.** 14 files read, 87 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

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

## Solver's-eye read

One isolated leak reader on a fresh copy of prompt.txt and the 14 files of target.zip (2026-12-08, the stage 3 cut). It read and answered; it computed no figure.

1. A step, comparison, adjustment, grouping, population or window announced: none in the prompt. The policy and OP-07 state definitions in the organisation's voice (Policy 412 3.2 the normal-feed charge, 4.1 the year-end count of customers, 5.2 the year by the ticket's opened time, 6 the exclusions; OP-07 3.3 the ticket's circuit, 5.1 retired locations on the model).
2. A file that ranks the candidates on the question: none (the register's Circuits sheet carries kV, breaker, sections and miles only).
3. A file that exists only to help the analyst: none; the code lists read as the system's own; the weather, the pole inspections and the trim cycle read as possible distractors.
4. A figure or name that reads as the answer: none.
5. Filed sentences that fix a graded figure's computation or population, read literally: Policy 412 3.2, 4.1, 5.2, 6.3, 1.1 and 3.1; OP-07 3.3, 3.4, 3.6, 5.3, 4.3 and 6.1. Definitions of fields and the measure; none dictates an estimator. Possible wrinkle named: the calendar's adopted_on beside med_date.
6. One thing that makes most of it routine: the per-phase lockout (OP-07 5.3 with 5.2 and the register's bank rows) would turn the recloser part into a single-phase-fraction question; each such fact settles one part, and no single sentence settles the three asked figures.

REVIEW lines handed over, ruled by the reader: OP-07 "the model", harmless (the connectivity model, a defined term); device_register.xlsx beside numbers, harmless (no ranking, no SAIDI); temp_f, harmless (a weather export's header); Device, harmless (a dispatch log column); device_type and device_id, harmless (ordinary outage system fields, coded in the register); OP-07 naming columns, harmless (the cooperative's procedure, owner and revision table, written for dispatch and crews).

Realism notes: switching steps entered out of their order and a station-work tie order spanning days (by design); the ledger's UNK cause on exactly 2,000 tickets, read as a possible generator setting (changed at stage 4, below).

Main thread: the design-note vocabulary lines (policy, OP-07, prompt) ruled harmless in the design note's Leak rulings; the adopted_on wrinkle ruled harmless (Policy 412 6.3 excludes tickets opened on the declared day, med_date; adopted_on is the meeting that declared it); question 6's fraction is the one-step shortcut that lands 2 of step 2's 12 figures and files another list (checks.py R6). Fix: the ledger's cause weights moved so no cause sits on a round count (UNK 1,942; 58 cause cells; no step reads the cause). Verdict: no leak.
