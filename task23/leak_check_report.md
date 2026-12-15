# leak check, task23

**Verdict: REVIEW.** 13 files read, 80 golden figures and 14 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: standard, kestrel-north, causal, gorse-south, interceptor, conductance, bioreactor, golden, conduit, adjusting, archive, covariance, cinder-north, tracer, geochemistry, simplex, constrained, shares, missed, cutoff, events, kestrel, cinder, gauging, gorse-east

## 3 answer figures in the pack (REVIEW 6)
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: candidate 'Gorse Horticulture' sits beside decision vocabulary: ...l Cinder Gorge dolomite quarry & mill Highest radiogenic strontium index 87Sr/86Sr index Gorse Horticulture Gorse Valley intensive berry & orchard belt Highest phosphate-oxygen isotope ratio d18O...
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: candidate 'Main Weir' sits beside decision vocabulary: ...lcium ratio Mg/Ca molar ratio Sector load represents the long-run physical share of total Main Weir DRP load originating from each catchment source sector, scaled to the 380.0 t P/yr statu...
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: candidate 'Cinder Quarry' sits beside decision vocabulary: ...Pastoral Upper Kestrel grazing flats Highest nitrate-nitrogen isotope ratio d15N (permil) Cinder Quarry-Mill Cinder Gorge dolomite quarry & mill Highest radiogenic strontium index 87Sr/86Sr in...
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: candidate 'Alpine Background' sits beside decision vocabulary: ...intensive berry & orchard belt Highest phosphate-oxygen isotope ratio d18O_PO4 (permil) Alpine Background Upper highland dolerite reserve (unmanaged) Highest magnesium-to-calcium ratio Mg/Ca mol...
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: candidate 'Kestrel Pastoral' sits beside decision vocabulary: ...Source Sector Primary Land-Use Zone Characteristic Dominant Tracer Analytical Parameter Kestrel Pastoral Upper Kestrel grazing flats Highest nitrate-nitrogen isotope ratio d15N (permil) Cinder Q...
- **REVIEW** `fy27_capital_remediation_tender_schedule.pdf`: carries 3 of 3 distinctive words of the committed call: 'Gorse-South Bioreactor'

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `fy27_capital_remediation_tender_schedule.pdf`: 11 of 25 stump-paragraph terms appear (kestrel-north, gorse-south, interceptor, bioreactor, conduit, archive); read whether the document names the move
- **REVIEW** `tallowmere_water_quality_directive_2026.pdf`: 7 of 25 stump-paragraph terms appear (standard, conductance, conduit, archive, tracer, kestrel); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 2)
- **REVIEW** `tallowmere_station_register.sqlite`: names 6 of 14 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `fy27_capital_remediation_tender_schedule.pdf`: names 8 of 14 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `tallowmere_water_quality_directive_2026.pdf`: names 11 of 14 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** Statutory evaluation identity, ranking rule, baseline, population filters, and calibration adjustments are stated verbatim in `tallowmere_water_quality_directive_2026.pdf` (Sections 2, 3, 4, 7) and the calibration/protocol registers (`geochemistry_sensor_qa_log.json`, `karst_gauge_calibration.xlsx`, `hydrochem_protocol_shifts.xlsx`, `tallowmere_station_register.sqlite`). No core statistical estimation method is announced for sector unmixing, karst conduit routing, or arm-sensitivity identification.
2. **Candidates already ranked.** `none` (No file scores or ranks the four shortlisted proposals, upstream sectors, karst pathways, or lake arms on the prompt's question.)
3. **A helper-only artifact.** `none` as a dedicated README/data-dictionary file. (Post-read polish applied: removed the Specific Conductance cue row from `hydrochem_protocol_shifts.xlsx` and replaced raw algebraic suffixes with domain parameter names.)
4. **An answer leak.** `none` (No file discloses any sector load, subsurface delivery fraction, arm sensitivity, abatement yield, or winning call.)
5. **A filed sentence read literally.** Directive Sections 2 to 7 and Tender Schedule Sections 1 and 3 pin the exact multiplicative yield identity, the 380.0 t P/yr 2021-2025 baseline, routine vs blind-split/blackout populations, the qualitative dominant-tracer source mapping, long-run mean conduit flow share, total interventional arm DRP sensitivity per 1 t P/yr external load abatement, four candidate proposals, and output filenames without prescribing any estimation algorithm.
6. **One thing.** No single fact or file makes most of the prompt routine, because all three quantitative pillars (geochemical sector unmixing, uninstrumented karst conduit routing, and lake-arm causal sensitivity) are independent analytical steps. (Post-read polish applied: renamed `_u`/`_w`/`_y` telemetry fields in `arm_hydrochemistry_events_2016_2025.ndjson` and `tallowmere_station_register.sqlite` to utility names `arm_inflow_drp_load_t_yr`, `specific_conductance_us_cm`, and `outlet_drp_conc_ug_l`.)

### Realism and dates

- **Dates vs `2026-06-30`:** Pass; zero dates exceed `2026-06-30`.
- **Post-read visual and realism fixes applied:**
  1. Fixed white-on-white table headers in both LibreOffice-exported PDFs (`tallowmere_water_quality_directive_2026.pdf` and `fy27_capital_remediation_tender_schedule.pdf`) to bold dark navy text on light-shaded header rows (verified visually via `pdftoppm`).
  2. Replaced algebraic `_u`/`_w`/`_y` field suffixes with utility limnology names (`arm_inflow_drp_load_t_yr`, `specific_conductance_us_cm`, `outlet_drp_conc_ug_l`) and replaced braced LaTeX subscripts in the Directive PDF with clean engineering prose.
  3. Sorted shortlisted proposals alphabetically (`CND`, `GEW`, `GSB`, `KNI`) in `fy27_capital_remediation_tender_schedule.pdf` Sections 1 and 2.
  4. Assigned sequential chronological IDs (`MWG-B001`..`MWG-B148`) to `MAINT_FLUSH` rows, extended `tallowmere_boat_ramp_counters_2023_2025.csv` to the full 1,096 calendar days (2023-01-01 to 2025-12-31) with stochastic ramp assignment, and replaced modulo arm cycling in `lake_bathymetry_sediment_cores_2022.json`.

### REVIEW verdicts

- **R1 (`tallowmere_water_quality_directive_2026.pdf`, `'Alpine Background'`):** `harmless` (Section 4 identifies the dominant geochemical tracer distinguishing the unmanaged reserve sector; excluded from proposals).
- **R2 (`tallowmere_water_quality_directive_2026.pdf`, `'Main Weir'`):** `harmless` (`TM-WEIR-01` is the outlet gauging station defining the 380.0 t P/yr baseline denominator, not a proposal candidate).
- **R3 (`tallowmere_water_quality_directive_2026.pdf`, `'Gorse Horticulture'`):** `harmless` (Section 4 dominant-tracer mapping for source attribution, not proposal ranking).
- **R4 (`tallowmere_water_quality_directive_2026.pdf`, `'Cinder Quarry'`):** `harmless` (Section 4 dominant-tracer mapping for source attribution, not proposal ranking).
- **R5 (`tallowmere_water_quality_directive_2026.pdf`, `'Kestrel Pastoral'`):** `harmless` (Section 4 dominant-tracer mapping for source attribution, not proposal ranking).
- **R6 (`fy27_capital_remediation_tender_schedule.pdf`, `'Gorse-South Bioreactor'`):** `harmless` (procurement shortlist must list all four shortlisted proposals neutrally; now sorted alphabetically at row 3).
- **R7 (`fy27_capital_remediation_tender_schedule.pdf`, 11 of 25 stump terms):** `harmless` (routine proposal names and catchment nouns; never names or hints at any statistical move).
- **R8 (`tallowmere_water_quality_directive_2026.pdf`, 7 of 25 stump terms):** `harmless` (standard regulatory and monitoring vocabulary; defines physical estimands with zero method hints).
- **R9 (`tallowmere_station_register.sqlite`, 6 of 14 candidates beside numbers):** `harmless` (contains only station coordinates, firmware revisions, datum offsets, and lab calibration factors; zero loads, shares, sensitivities, or rankings).
