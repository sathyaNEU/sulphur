# leak check, task31

**Verdict: REVIEW.** 15 files read, 25 golden figures and 4 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: stamps, arrival, handheld, counts, consignments, record, branches, booked, driver, transport, cargas, levantia, meseta, closed, result, consignment, earlier, clause, device, cierzo, graded, shortcut, delivery, receipts, planned

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `carriage_contract_2025_2027.pdf`: 16 of 25 stump-paragraph terms appear (arrival, handheld, consignments, record, branches, booked); read whether the document names the move
- **REVIEW** `receiving_procedures_RP-03.pdf`: 8 of 25 stump-paragraph terms appear (arrival, handheld, counts, branches, booked, driver); read whether the document names the move
- **REVIEW** `prompt`: prompt sentence carries two or more stump terms: 'Late arrivals and transit losses have to be estimated from the 2026 records.'

## 5 announcements (REVIEW 2)
- **REVIEW** `carriage_contract_2025_2027.pdf`: Advice note: the Distributor's list of the units consigned, by line, issued when the Consignment is collected.
- **REVIEW** `carriage_contract_2025_2027.pdf`: Loss in transit 4.1 Units lost in transit are the units consigned on the advice note that did not reach the Branch, whether or not a shortage was booked at receipt and whether or not a claim was raised.

## 6 ranking artifacts (REVIEW 3)
- **REVIEW** `carriage_contract_2025_2027.pdf`: names 3 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `carriage_invoices_2026.xlsx`: names 3 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `draft_award_2027.xlsx`: names 3 of 4 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `handheld_events_2026.csv`: columns a generator names and an organisation does not: device_code
- **REVIEW** `handheld_register.csv`: columns a generator names and an organisation does not: device_code

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

One isolated reader (Sonnet, medium) on a fresh copy of prompt.txt and the 15 shipped files, 2026-12-06. It solved nothing and computed no figure; it did not inspect the large event files for time grids.

1. **A sentence or file that says how the analysis is done:** none names an estimator. It quoted the contract's 14.1 (the charge by lane type, weighted by the carriage planned for the award year), 3.2 (the slot in force), 3.3 and 4.3 (the two credits), 4.2 (loss per 1,000 units consigned), 14.3 ("No record kept by either party is conclusive of the time of arrival; the charge is settled on a reasonable estimate made from the records of both parties"), RP-03 3.3 (the order the records can be made in) and the draft award's header. Ruled: each is the WHAT of a result (the charge, its base, its weights, the unit), and 14.3 says an estimate is owed without saying how; it is the same sentence the prompt carries.
2. **A file that ranks or scores the carriers:** none. No file gives a charge rate, a call, an on-time share or a loss rate.
3. **A file that exists only to help the analyst:** none; every file reads as the organisation's own record.
4. **A figure or name that reads as the answer:** none; the 2.5 and 3.5 lines are the contract's and the prompt's.
5. **Filed sentences read literally:** 14.1 gives the charge's structure; 3.3 the late credit as 20 per cent of each late consignment's carriage; 4.3 the loss credit as three times the pro-rata carriage of the units lost, where 4.1 counts every advised unit that did not reach the branch, booked or not; 14.2 compares the charge unrounded; 3.4 counts each consignment once; 3.1 makes an early arrival no failure. Each executes to the golden's estimand.
6. **One thing that makes the task routine:** none. The nearest candidates it named are the contract's definition of arrival with 14.3 (arrival has to be estimated from several records, "I did not test how") and RP-03 2.1's receiving modes (loss at the cross-dock branches has to be rebuilt). It read the charge and the call as rule application on top of real estimation, the on-time share and the loss as estimation with the definitions filed, and the superseded bookings, the platform clock and the branch renumbering as record defects to handle.

**The three files the ranking sweep flagged:** the contract states rules and lines and names the carriers; the invoices carry monthly carriage and fuel surcharge by carrier; the draft award carries planned carriage and allocation by carrier and lane type. None ranks the carriers on the question.

**Realism:** one tell: `draft_award_2027.xlsx` shows floating-point residue in an allocation change (0.1000000000000001). Nothing else read as a generator's setting.

**To fix:** the allocation changes in the draft award are written as the plain decimals a planner types (pack only; no figure moves).
