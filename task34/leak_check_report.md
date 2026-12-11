# leak check, task34

**Verdict: REVIEW.** 11 files read, 20 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: record, trigger, golden, national, spread, family, carried, eastlake, appraisal, refused, counts, defaults, missed, inside, snapshot, january, history, months, triggers, farmland, points, fitted, second, investor, dropped

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `growth_framework_2027.pdf`: 12 of 25 stump-paragraph terms appear (record, spread, carried, appraisal, counts, defaults); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 2)
- **REVIEW** `prompt.txt`: shell quota: question form 'which' at 32% of 38 prompts (cap 30%); reword at the role level, not the verb
- **REVIEW** `prompt.txt`: templating signals: 1 of seven: a closing list of documents ("The pick and each book's return should open a workbook, since that is what gets ") (the portal marks two as borderline and three as templated: one question, each file named in the sentence that gives its reason, no closing list)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 3)
- **REVIEW** `metadata.json`: files.trigger_panel_2016_2026.csv.covers shares the design note's stump vocabulary (snapshot, months, triggers): say what the task decides, not how
- **REVIEW** `metadata.json`: files.national_property_indices_2006_2026.csv.covers shares the design note's stump vocabulary (national, appraisal, farmland): say what the task decides, not how
- **REVIEW** `metadata.json`: files.default_record_1990_2026.csv.covers shares the design note's stump vocabulary (record, defaults, january): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)


## Solver's-eye read

Stage 4, 2026-12-11: one isolated leak reader on a fresh copy of `prompt.txt` and `target/` (11 files), reading
nothing else.

### Questions 1 to 6
1. **Method announced:** none. The framework fixes definitions and the filed capital formula (3.2, 4.3 to 4.13); 4.10
   names the record an asset correlation is estimated from, not the estimator; 6.1 states the standard ("as tight as
   the credit union's own records can honestly support") and names no method or window.
2. **Candidates ranked:** none. No file ranks or scores the books on return.
3. **Helper-only artifact:** none. `branch_staffing_2026.xlsx`, `deposit_rate_sheet_2026.csv` and the board minutes
   read as context.
4. **Answer leak:** none. The filed default rates, LGDs, margins and balances read as inputs.
5. **Filed sentences read literally:** 4.6 (market value at 31 December 2026), 4.3 (loans performing at the balance
   date, each counted once), 4.5 (sale costs 6 and 5 per cent of value, workout 6 per cent of balance), 4.8
   (loan-years from the 1 January counts), 4.2 (the default event); each fixes a definition, none an estimator.
6. **One thing:** none. The deciding parts turn on analysis: the personal and vehicle 2027 rates from the trigger
   panel, the commercial collateral at market value from the appraisal-based indices against the national pair, and
   the asset correlations from a 37-year annual record. The superseded rows and the desk-review rows read as hygiene;
   both are asserted neutral (`checks.py` R2a and R2c: each mishandled keeps its graded figures in band).

### Realism and dates
No template leftover, impossible timestamp or artificial sorting. The January 2027 extract times fall inside the
framework's timetable (Annex A); the budget's forecast balances differ from the register's actual balances as a
December forecast does; the default record carries Auto to 2021 and Vehicle and equipment from 2022, which the
framework explains. The reader asked whether 6.2 ("interest rates and margins are taken as they stood at
31 December 2026") lets the tape's loan rates rebuild the margin: 4.12 pins the net margin to "Finance's budgeted
2027 net margin per dollar of balance ... as filed in the 2027 budget", so the margin has one reading.

### REVIEW verdicts
- `growth_framework_2027.pdf` (design-note vocabulary): **harmless**. The shared words are the policy's own
  definitions (the record, appraisals, defaults); no sentence names a model, adjustment, test or window.
- `prompt.txt` (templating signal, the closing sentence on the deliverables): **harmless**, a person saying what they
  need with a reason for each file and no list structure. The shell-quota warning (question form "which") is left to
  the author's voice rewrite.
- `metadata.json` (three `covers` lines sharing the note's vocabulary): **harmless** (ruled by the build; the reader
  does not read metadata). Each line says what the file holds (its rows and columns), never how a result is made, and
  metadata sits outside the ZIP.

**Verdict: clean** (no LEAK; every REVIEW line harmless).
