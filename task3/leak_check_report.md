# leak check, task3

**Verdict: REVIEW.** 14 files read, 28 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: recorded, factor, garrow, vehicle, conditions, missed, service, sensor, condition, decision, calder, component, evidence, counter, boarding, record, product, counters, balance, result, passages, records, people, dunmore, fenner

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `counting_standard.pdf`: 11 of 25 stump-paragraph terms appear (recorded, vehicle, conditions, service, sensor, condition); read whether the document names the move
- **REVIEW** `revenue_protection_policy.pdf`: 12 of 25 stump-paragraph terms appear (recorded, factor, garrow, vehicle, service, decision); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, image or presentation, spreadsheet (2 or more required)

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

One `leak-reader` (Sonnet 5.5, medium), 2026-12-06, on a fresh scratch copy of `prompt.txt` and an unzip of `target.zip` (md5 10b298ce8169d47310a7e8fccc976492). It read and answered; it solved nothing. No REVIEW line was handed to it (the two mechanical REVIEW lines are the stump-vocabulary sweep's and stay with the main thread; they are ruled in the design note's `## Leak rulings`).

### Questions 1 to 6

1. **A method or step announced.** The reader quotes the filed definitions and the funding rule, and no sentence on how either record is to be corrected: `revenue_protection_policy.pdf` section 2.3 ("A corridor's no-fare rate in a time band is the share of riders on a vehicle without a valid fare when no inspection is under way on the vehicle and none has been seen on the corridor that day. It is measured on the last three calendar years of checks."), section 2.4 (the lost revenue sum over the four time bands and the 2027 carry on the service plan's factor), section 3.1 (60 per cent of lost fare revenue against the yearly cost), section 3.2 (gross of what the program recovers); `counting_standard.pdf` section 1.3 (boardings are those of trips in revenue service) and section 2.1 (the time bands). Its own words: the check log's `ride_stop_seq` and `min_since_sweep_start` and the sentence of section 2.2 that describes them "point to the observation process. They do not say how to correct for it", and "the prompt itself names no method".
2. **Candidates already ranked.** None. The cost schedule gives costs and average fares and the service plan gives factors; no file scores or ranks the corridors on funding.
3. **A helper-only artifact.** None; every file has a use of the organisation's own.
4. **An answer leak.** None. No file states a no-fare rate, a 2026 boardings total, a lost revenue figure or a funding call; the cost schedule's figures are inputs.
5. **A filed sentence read literally.** Section 2.3: the no-fare rate over 2024 to 2026 checks, riders as the unit, at the condition where no inspection is under way and none has been seen. PCS-2 sections 1.2 and 1.3: boardings of trips in revenue service (`in_service` Y), renumbered routes counted under one corridor. Section 3.1: 60 per cent of the year's lost fare revenue against the corridor's cost. Section 2.4: per band, 2026 boardings times the plan's factor times the no-fare rate times the 2026 average fare. The cost schedule's note fixes the stop count as the corridor routes' stops in the stop register.
6. **One thing, and realism.** The reader names section 2.3 with the check log's condition fields as the one thing that, once noticed, settles the no-fare component, and reads it as pointing "to using only the first checks of a sweep before inspection is visible"; boardings and the revenue arithmetic stay separate steps. By part: boardings read to it as assembly and a definition (with the sensor types as possible extra work), the no-fare rate as analysis of how the checks were recorded, lost revenue and the funding call as a filed formula and rule once the inputs are right.

### Realism and dates

- `revenue_protection_policy.pdf` is stamped 23 February 2024 but states "Section 3 amended 24 September 2026": the file predates its own content.
- `service_plan_2027.xlsx` listed with no year in its file time: the listing tool's format for a recent date, not a property of the file (its content says adopted 19 November 2026 and its stamp is 20 November 2026).
- `cost_schedule_2027.xlsx` is dated 9 December 2026 (adopted 8 December 2026) beside data exports of January 2027: consistent, the pull dates differ.
- The cost schedule carries one team cost and one cost per stop for every corridor, so the cost follows the stop count: clean, and read as synthetic-looking.
- Lower-case `team_dress` and `sensor_type` values, `in_service` N rows and the route register's mix of dates and numbers read as plausible texture. No impossible value seen.

### REVIEW verdicts

None handed over.

### Main thread rulings

- Question 1: no fix. Every quoted sentence is a filed estimand or the funding rule (the WHAT: population, outcome, window, unit, the line); none names a comparison, an adjustment, a grouping or a step, and the reader says so itself.
- Question 5: each literal reading is the golden's own estimand. Section 2.3's condition holds no check row (every check is an inspection under way), so its literal execution is the rate at that condition and not a filter; a boarding is a passage in, "one person crossing a door's threshold" (PCS-2 section 1.1), which the counters' columns measure and do not define. Both are left to the determinism judge's ruling on the same cut.
- Question 6: no banned finding. The one thing named settles one of the two decisive steps at most, and the route the reader says it points to (the first checks of a sweep only) is a cut the generator prices as a shortcut that files a wrong set; the other decisive step was not seen at all on a cold read.
- Realism: the policy's stamp is a defect and is fixed in the generator (the amended policy re-exported after 24 September 2026). The single team cost and cost per stop are the program's unit rates, filed as a schedule of rates, and stay.
