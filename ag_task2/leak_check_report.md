# leak check, ag_task2

**Verdict: REVIEW.** 15 files read, 18 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: linear, additive, crossing, ida-viru, laane-viru, canvass, missed, municipal, poisson, exemption, log-ols, audits, multiplicative, formal, golden, nonlinear, synoptic-stripped, refuted, spread, dwelling, district, telemetry, bulletins, attribution, graded

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `Dwelling_Register_Certification_Notice_2026.pdf`: 7 of 25 stump-paragraph terms appear (additive, ida-viru, laane-viru, municipal, exemption, dwelling); read whether the document names the move
- **REVIEW** `Estonian_Register_Operations_Circular_2026.pdf`: 8 of 25 stump-paragraph terms appear (canvass, municipal, exemption, audits, dwelling, district); read whether the document names the move
- **REVIEW** `Tallinn_Office_Facilities_Memo_2026.pdf`: 3 of 25 stump-paragraph terms appear (municipal, dwelling, district); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `Dwelling_Register_Certification_Notice_2026.pdf`: names 3 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

Isolated Pass 2 `leak-reader` audit (read ONLY `/tmp/leak-ag_task2-v4-p2/`: `prompt.txt` md5 `36c78df9bf94082a92049e5337e1b803` and all 15 shipped files in `target.zip` md5 `b47cfe06ebd5e8aec03064b8877b2fcb`; never solved the task):

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation, modeling, or origin-attribution method is announced for C1, C2, or C3. Only statutory scope/estimand rules and basic archive-hygiene conventions are stated:
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 1, p. 1): `"Active 2026 dwelling frame tables govern certification; superseded 2025 preliminary draft frames are excluded."`
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 2, p. 1): `"Total Register Error Rate (%) = Address-Frame Drift (C1, %) + Primary-Residence Misclassification (C2, %) + Inter-County Duplicate-Registration Burden (C3, %)"` and `"any county whose CY 2026 Total Register Error Rate is greater than or equal to 10.00% (inclusive) is designated Mandatory Field Re-Enumeration prior to census publication."`
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 3, p. 1): `"County C2 is the expected misclassification rate across all active 2026 valuation-roll parcels evaluated at each tax district's statutory 2026 municipal tax parameters."` and `"For certification, each episode's error impact is attributed to the county in which the underlying duplication event originated, and a county's annual C3 rate equals the sum of its origin-attributed episode impacts across 2022 through 2026 divided by five."`
   - `Estonian_Register_Operations_Circular_2026.pdf` (Sec. 1, p. 1): `"Every unique audit batch or daily district telemetry record must be counted once by its primary identifier. Regional municipal offices log event and audit dates in both ISO (YYYY-MM-DD) and Estonian dot-separated day-first (DD.MM.YYYY) conventions; both represent valid records and must be parsed according to format before date arithmetic or year filtering."` (Layer 1 deduplication/date-parsing hygiene; does not reveal any analytical method.)
2. **Candidates already ranked (Gate G).** none. All eight counties appear in standard descending-dwelling-count frame order in `county_dwelling_frame_2026.xlsx`, `estonian_county_reference_2026.csv`, and `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 1), with no error rates, scores, or re-enumeration rankings anywhere.
3. **A helper-only artifact.** none. All 15 files serve plausible agency or Estonian public-statistics roles, including the three unlabelled distractors (`Tallinn_Office_Facilities_Memo_2026.pdf`, `municipal_street_lighting_energy_2026.xlsx`, `estonian_port_cargo_throughput_2026.csv`). No document enumerates unrelated topics or files to ignore.
4. **An answer leak.** none. No C1, C2, C3, Total Register Error Rate, or county certification call appears in any shipped file.
5. **A filed sentence read literally.**
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 1, p. 1): literally fixes the county universe and dwelling frame to `Active_2026_Frame` in `county_dwelling_frame_2026.xlsx` (excluding `Preliminary_2025_Frame`).
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 2, p. 1): literally fixes the additive combination identity `Total = C1 + C2 + C3` and inclusive `>= 10.00%` breach boundary.
   - `Dwelling_Register_Certification_Notice_2026.pdf` (Sec. 3, p. 1): literally fixes C1 to the point-in-time `31 December 2026` state, fixes C2's evaluation population to `parcel_valuation_roll_2026.csv` under each district's 2026 parameters in `municipal_tax_parameters_2022_2026.csv`, and requires attributing `cumulative_error_impact_5yr_pp` to the originating county and dividing the 5-year total by `5`.
   - `Estonian_Register_Operations_Circular_2026.pdf` (Sec. 1, p. 1): literally fixes primary-key deduplication and dual-format (`YYYY-MM-DD` and `DD.MM.YYYY`) date parsing.
6. **One thing, and realism.** No single file, sentence, column, or planted shortcut settles the task or makes C1, C2, or C3 routine. No impossible post-setting dates or broken container/template artifacts were found (all document issue/review dates - 14, 17, 18, 21 Dec 2026 - fall on valid weekdays, and facility/lighting arithmetic checks out).

### REVIEW verdicts

- **`Dwelling_Register_Certification_Notice_2026.pdf` (7 of 25 design-note terms: `additive, ida-viru, laane-viru, municipal, exemption, dwelling`)**: `harmless` - Terms appear solely in the agency name, the neutral statutory listing of all eight counties in scope (Sec. 1), and the statutory definitions of the additive error identity (`C1 + C2 + C3`, Sec. 2) and tax-exemption misclassification estimand (Sec. 3). No analytical move or modeling step is named.
- **`Estonian_Register_Operations_Circular_2026.pdf` (8 of 25 design-note terms: `canvass, municipal, exemption, audits, dwelling, district`)**: `harmless` - Terms occur exclusively in factual operational and archive descriptions (agency title, 730/1,095/1,460-day canvass cycles vs. desk spot checks, tax-district schedule fields, audit programs, and 40-district telemetry/bulletin operations). No analytical move is named.
- **`Tallinn_Office_Facilities_Memo_2026.pdf` (3 of 25 design-note terms: `municipal, dwelling, district`)**: `harmless` - Routine corporate-services lease, regional-desk, fleet, and 2027 HVAC-upgrade memo; `municipal` and `dwelling` appear only in the agency header/footer and `district` appears in `"winter district heating consumption"`.
- **`Dwelling_Register_Certification_Notice_2026.pdf` (names 3 of 6 answer-set candidates beside numbers)**: `harmless` - All eight statistical counties are listed once in frame order in Sec. 1; the only adjacent numbers are calendar/frame years (`31 December 2026`, `2026`, `2025`). No candidates are scored or ranked on the decision question.

Verdict: CLEAR
