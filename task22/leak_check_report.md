# leak check, task22

**Verdict: REVIEW.** 16 files read, 55 golden figures and 1 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: golden, visits, rijeka, rigorous, varazdin, family, spells, record, ledger, independent, reflex, standard, misses, fitted, routes, graded, spread, karlovac, hurried, cutoff, generous, sign-up, evidence, estimate, replay

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `field_services_plan_2027.pdf`: 6 of 25 stump-paragraph terms appear (visits, rijeka, varazdin, standard, routes, karlovac); read whether the document names the move
- **REVIEW** `loss_cover_procedure_LC-27.pdf`: 10 of 25 stump-paragraph terms appear (visits, rijeka, varazdin, spells, record, ledger); read whether the document names the move

## 9 dates after the setting (REVIEW 3)
- **REVIEW** `led_conversion_plan_2027.xlsx`: 94 ISO dates after 2027-01-12, e.g. 2027-02-04, 2027-02-11, 2027-02-14, 2027-02-17, 2027-02-21
- **REVIEW** `lighting_up_table_2027.csv`: 353 ISO dates after 2027-01-12, e.g. 2027-01-13, 2027-01-14, 2027-01-15, 2027-01-16, 2027-01-17
- **REVIEW** `maintenance_rota.csv`: 187 ISO dates after 2027-01-12, e.g. 2027-01-18, 2027-01-27, 2027-02-01, 2027-02-04, 2027-02-11

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated read by `leak-reader` on a scratch copy of `prompt.txt` and `target/` (16 files, zero access to design notes, generator, goldens, or submission blocks).

### Questions 1 to 6
1. **Method announced:** `none`. No statistical estimator, survival model, regression, quadrature, or Monte Carlo procedure is named in `prompt.txt` or any shipped PDF; the documents carry only governing operational definitions, conformance rules, quotas, and schedules (`loss_cover_procedure_LC-27.pdf` Sections 2 to 5, `field_services_plan_2027.pdf` Sections 1 to 3, `order_assessed_unauthorised_consumption.pdf` Articles 4 and 6).
2. **Candidates ranked:** `none`. No shipped file ranks supply districts or supplies, or summarises hit rates, losses, or procurement lots.
3. **Helper-only artifact:** `none`. Every non-distractor file is a standard operational utility export or governing procedure/order; the three distractors (`transformer_loading_2026.csv`, `contact_centre_contacts_2026.csv`, `fleet_mileage_2026.xlsx`) are unlabelled routine operational extracts.
4. **Answer leak:** `none`. No expected 2027 commercial-loss figures, district totals, or baseload lot counts appear anywhere in the prompt or pack.
5. **Literal sentences:** Every governing clause executes directly to the golden convention (`LC-27` Section 2.1 three-line commercial scope excluding technical losses, Section 2.2 floor whole 4.38 GWh lots on expected annual loss, Section 3.1/3.2 calendar-2027 drawn energy and 2026 closures basis with crosswalk/admin-reopen/extract-date conformance, Section 4.1/4.2 December 2026 watch list only with Order Article 6 assessed quantities and mid-month visit cut-off, Section 5.1/5.2 11.3 h/day normal burn, full `circuit_w`, and planned LED conversion dates; `field_services_plan_2027.pdf` zero 2027 disconnection rounds with unchanged reminders, monthly inspection quotas, and 24-month rest rule).
6. **One thing:** `none`. No single sentence, field, or lookup resolves the task globally; all three lines require substantive analytical modeling on their own operational records.

### Realism and dates
- All historical event dates cap cleanly on or before `2026-12-31`, and all container and export timestamps fall on or before `2027-01-12`.
- Three minor operational realism items noted by `leak-reader` were fixed in the data generator (`pack.py` and `world.py`) without altering any PDF, prompt text, or analytical distribution:
  1. `disconnection_rounds_2023_2026.csv`: set `crew_days = 0` when `supplies_disconnected == 0` (2023-01-01 and 2023-02-01, inside the initial 45-day grace window).
  2. `inspection_ledger_2024_2026.csv`: excluded Croatian fixed and movable public holidays from weekday field inspection dates (reconciled identically with `watch_list_2026_12.csv`).
  3. `fleet_mileage_2026.xlsx`: added realistic month-to-month variation in `active_vehicles` and updated workbook creator metadata from Customer Accounts (`Danica Hren`) to `Fleet Services`.

### REVIEW verdicts
- **Sweep 4 (`field_services_plan_2027.pdf`, `loss_cover_procedure_LC-27.pdf`): ruled `harmless` (main thread):** matched design-note tokens (`visits`, `rijeka`, `varazdin`, `standard`, `routes`, `karlovac`, `spells`, `record`, `ledger`) are ordinary domain and district nouns; zero analytical or method vocabulary appears in any document.
- **Sweep 9 (`led_conversion_plan_2027.xlsx`): ruled `harmless` (`leak-reader`):** forward 2027 planned LED route conversion schedule published ahead of `2027-01-12` (saved 2026-12-09).
- **Sweep 9 (`lighting_up_table_2027.csv`): ruled `harmless` (`leak-reader`):** astronomical 2027 daily public street-lighting calendar published ahead of `2027-01-12` (exported 2026-10-15).
- **Sweep 9 (`maintenance_rota.csv`): ruled `harmless` (`leak-reader`):** multi-year 1,096-day scheduled group lamp-replacement rota extending through 2028, published ahead of `2027-01-12` (exported 2026-11-25).
