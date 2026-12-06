# leak check, task30

**Verdict: REVIEW.** 18 files read, 21 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: records, pennar, record, wexbourne, stowick, per-job, missed, controller, totals, gateway, nothing, thirlmoss, component, booked, quantity, fitted, spread, standard, harnsea, shortcut, window, weight, measurement, written, forecast

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `FS-07_time_recording_procedure.pdf`: 4 of 25 stump-paragraph terms appear (records, record, booked, standard); read whether the document names the move
- **REVIEW** `field_resource_plan_2026_brief.pdf`: 8 of 25 stump-paragraph terms appear (records, pennar, record, wexbourne, stowick, gateway); read whether the document names the move
- **REVIEW** `remote_desk_agreement_2026.pdf`: 3 of 25 stump-paragraph terms appear (record, controller, gateway); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 18 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

One isolated reader (Sonnet, medium) on a fresh copy of prompt.txt and the 18 shipped files, 2026-12-06. It solved nothing and computed no figure; it did not open the large CSVs beyond their heads.

1. **A sentence or file that says how the analysis is done:** none names a method. It quoted the definitions the pack files: the brief's 2.1 to 2.5 (what a depot's engineer hours are, a site visit, the planned visits' hours, a call-out on a visit of its own, the hours the desk frees), FS-07 2.1 (the STD and MAN bases) and 5.1 (one line per job, engineer and date), the desk agreement's 3.1 (85 per cent of the call-outs on gateway-connected lifts that are controller faults), the schedule's gateway column and the roster budget's basis. Ruled: each is the WHAT of a result (a population, a unit, a line), and none performs an estimate.
2. **A file that ranks or scores the depots:** none.
3. **A file that exists only to help the analyst:** none; the four code lists and the depot register read as reference tables an organisation keeps.
4. **A figure or name that reads as the answer:** none; the filed figures are the plan's inputs.
5. **Filed sentences read literally:** the roster basis gives the shortage test and not the hours; 2.1 makes every paid field hour count and does not say how to find them; 2.5 gives the hours freed once a call-out's time is known; 3.1 fixes the population the 85 per cent applies to and leaves which call-outs are controller faults to be settled; 5.1 drops the resent lines. Each executes to the golden's estimand.
6. **One thing that makes the task routine:** none. The nearest candidates it named are the timesheet's basis column and the code lists' cause groups, and with both in hand the hours per job and per visit and the cause of a call-out are still to be estimated. It read the depot codes, the resent lines, the two clocks and the cause groups as reading and hygiene steps beside the analysis.

**Realism:** no tell found. Document and export dates agree with one another; the two clocks read as a real difference between systems; the schedule's counts are not round; line hours are fractional.

**To fix:** nothing.
