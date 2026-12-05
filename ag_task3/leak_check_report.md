# leak check, ag_task3

**Verdict: REVIEW.** 13 files read, 108 golden figures and 31 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: tripartite, missed, wastewater, shedding, serology, calibration, clinical, shortcut, aliquots, transfer, method, cutoff, records, dilution, native-unit, high-titer, rogan-gladen, additive, variant, falsification, platforms, latent-class, nonlinear, concordance, component

## 3 answer figures in the pack (REVIEW 5)
- **REVIEW** `osph_surveillance_standard_2027.pdf`: golden figure 95.0 appears: ...ce Directorate Preparedness Action Outbreak Alert 95.0 or more cases / 100k Activate regional surge clin...
- **REVIEW** `osph_surveillance_standard_2027.pdf`: golden figure 60.0 appears: ...pre-positioning & daily reporting Elevated Watch 60.0 to under 95.0 cases / 100k Expand sentinel labora...
- **REVIEW** `osph_surveillance_standard_2027.pdf`: golden figure 4.1 appears: .... 4. Winter 2027 Intervention Tiers and Reporting 4.1 Each catchment is assigned independently using in...
- **REVIEW** `osph_surveillance_standard_2027.pdf`: golden figure 100 appears: ...ue Incident Respiratory Infection Rate (cases per 100,000 residents per week) equals the sum of three...
- **REVIEW** `osph_surveillance_standard_2027.pdf`: carries 8 of 8 distinctive words of the committed call: 'Population-Weighted Regional Peak Incident Respiratory Rate of 84.08 cases per 100k'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `osph_surveillance_standard_2027.pdf`: 7 of 25 stump-paragraph terms appear (tripartite, wastewater, shedding, serology, calibration, clinical); read whether the document names the move
- **REVIEW** `osph_winter_preparedness_brief_2027.pdf`: 7 of 25 stump-paragraph terms appear (tripartite, wastewater, serology, clinical, aliquots, transfer); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 3)
- **REVIEW** `osph_surveillance_standard_2027.pdf`: names 9 of 31 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `catchment_code_crosswalk.csv`: names 6 of 31 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `osph_winter_preparedness_brief_2027.pdf`: names 9 of 31 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `winter_surveillance_outlook_2027.xlsx`: names 8 of 31 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Verdict: CLEAR** (isolated `leak-reader` read on `/tmp/leak-ag_task3/` covering `prompt.txt`, all 3 PDFs, both XLSX workbooks, and all 8 CSVs; `prompt.txt` MD5 `f48413ea41e61e7c1e5c93d20c883767`, `target.zip` MD5 `7c4fc92eb47db050b1042da83f226efb`).

- **No method or step announced:** Neither `prompt.txt` nor any shipped document names an analytical estimator, bias direction, dilution exponent, shedding kernel, latent-class algorithm, or nonlinear assay transfer curve. Standard `OSPH-SURV-2027` pins business definitions (WHAT), scope/window (`1 April 2026` through `27 September 2026`), and Layer 1 register rules (`FINAL` filtering, DHB crosswalks, `copies/L` to `copies/mL`).
- **No Gate G ranking artifact:** Every table across all PDFs, XLSX workbooks, and CSVs lists catchments strictly in fixed canonical ID order (`DUNE-01` through `FIOR-07`) without incidence scores or tier designations.
- **No answer leak:** Zero projected catchment rates, regional totals, community case counts, uncertainty bands, or tier classifications appear anywhere in `prompt.txt` or `target/`.
- **All mechanical REVIEW lines adjudicated `harmless`:** Sweep 3 (`95.0`, `60.0`, `4.1`, `100`, metric title words) are policy thresholds, clause labels, rate denominators, and metric definitions; Sweep 4 domain terms in both PDFs describe operational surveillance streams without telegraphing analytical moves; Sweep 6 lists canonical IDs and static policy cutoffs without ranking.
