# leak check, ag_task14

**Verdict: REVIEW.** 13 files read, 41 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, battery, evening, emergency, procurement, shortcut, adequate, energy, weather, result, reflex, subregion, direct, non-storage, generators, gross-peak, nameplate, midday, net-load, rigorous, standard, balance, variants, deficit, failure

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `ercot_summer2028_adequacy_terms_of_reference.pdf`: 9 of 25 stump-paragraph terms appear (battery, emergency, procurement, adequate, weather, generators); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (REVIEW 4, INFO 2)
- **REVIEW** `eia860_2024_proposed_generators_vintage.xlsx`: 'Sulphur': ...5694 Bright Arrow Solar, LLC 66688 Bright Arrow Solar, LLC 8058 TX-11 Sulphur Springs TX 75482 Hopkins 33.22392 -95.730767 TRE ERCO Electric Reliab...
- **REVIEW** `eia860m_oct2026_texas_region_generators.xlsx`: 'Whitney': ...31.060893 -94.1062 19449 USACE-Fort Worth District 6414 Whitney Map Map TX Bosque ERCO Electric Utility 1 20.9 21 21 Conventional Hyd...
- **REVIEW** `eia923_2025_schedule7_source_disposition.xlsx`: 'Sulphur': ...ration. 2025 65401 Wharton County Generation LLC 2 50137 N Texas Gulf Sulphur TX 4603 1280 5883 1292 0 1292 0 4591 0 0 5883 557 Purchased from the...
- **REVIEW** `epa_egrid2023_ercot_emissions_summary.csv`: 'Whitney': ...bility Council of Texas, Inc.",ERCO,ERCT,WAT,2.4,0.0,,,, 2023,TX,"TPE Whitney Solar, LLC",63180,United Electric Coop Service Inc - (TX),"Electric R...
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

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

**Overall Verdict: CLEAN**

### Questions 1 to 6

1. **A method or step announced.**
   - **Scope, population, and out-of-scope exclusions** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 1, p. 1): *"Only bulk generation, storage, and hourly transmission-level load attributable to the ERCO Balancing Authority fall within this assessment. Generators operating in non-ERCOT Texas balancing authorities (such as SWPP or EPE), retail distribution reliability indices (SAIDI/SAIFI), retail customer tariffs and average bill schedules, and environmental emissions inventories sit outside the Summer 2028 bulk adequacy balance."* (Pins the ERCO population and excludes the three shipped distractor file domains without stating analytical methods.)
   - **Window, fleet status codes, cutoff date, and behind-the-fence estimand** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 2, p. 1): *"Summer 2028 covers the July through September 2028 summer peak season. Existing capacity includes active operating (OP) units net of announced retirements effective on or before June 30, 2028; units classified as out-of-service standby (SB) are excluded from firm available capacity. Expected new additions are restricted to planned projects scheduled for commercial operation on or before June 30, 2028. Bulk supply accounting must reflect net grid-deliverable capacity available to serve ERCOT system load rather than generation dedicated to non-grid behind-the-fence self-use."* (Pins the window, status codes, cutoff, and net-grid-deliverable estimand; does not mention EIA-923 Schedule 7, queue attrition/completion rates, or the 2024 vintage file.)
   - **Capability fallback and variable/storage/demand estimands** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 2, p. 1): *"Dispatchable thermal, nuclear, and hydroelectric capacity enters at grid-deliverable net summer capability (using nameplate where net summer rating is unreported). Solar, wind, and utility-scale battery storage resources must be valued at their effective contribution during bulk-system peak adequacy risk hours. Summer 2028 peak load shall be evaluated on a coincident ERCOT system basis at the 1-in-10 (90/10, 90th percentile) weather probability level, accompanied by the normal-weather 50/50 median projection and the P10 to P90 historical weather uncertainty range across the Texas meteorological record."* (Pins the rating fallback and estimands while leaving risk-hour definition, ELCC/duration modeling, and load-forecasting specification open.)
   - **Minor method-flavored label** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 4, p. 2): *"The appraisal workbook displays the executive adequacy call on its opening sheet with active formulas tying supply, peak-hour contributions, weather-replay demand, and reserve margin balances."* (Soft non-leak label without prescribing functional form, growth trend, or zonal aggregation.)
   - **Zone-to-station grouping and CSV unit scaling** (`ercot_weather_zone_station_mapping.json`): maps the 8 ERCOT weather zones (`COAS`, `EAST`, `FWES`, `NCEN`, `NRTH`, `SCEN`, `SOUT`, `WEST`) to the 5 NOAA airport stations (`IAH`, `DFW`, `MAF`, `AUS`, `SAT`) and documents tenths-of-degrees-C NOAA unit scaling.

2. **Candidates already ranked.** none. No file pre-computes or ranks Summer 2028 adequacy postures, reserve margins, shortfall figures, queue realization rates, ELCC values, or 2028 peak load forecasts.

3. **A helper-only artifact.** none. `ercot_weather_zone_station_mapping.json` serves a real organisational reference role (ERCOT weather-zone-to-NOAA-station crosswalk needed to avoid arbitrary station assignment); all other 12 files are either the governing Terms of Reference PDF or authentic federal agency archive extracts.

4. **An answer leak.** none. No file contains any Summer 2028 supply total, peak demand projection, reserve margin, shortfall/surplus GW figure, posture verdict, or procurement action call. Only the public `13.75%` NERC RML and the generic Table 1/Table 2 interval thresholds (`0.0%`, `7.5%`, `13.75%`; `0.0 GW`, `6.0 GW`, `14.0 GW`) appear in the Terms of Reference.

5. **A filed sentence read literally.**
   - Section 1 (p. 1) restricts all generator, storage, and load records strictly to `ERCO`, excluding `SWPP`, `EPE`, `MISO`, `SPA`, `PNM`, `AECI`, and retail/distribution/emissions schedules.
   - Section 2 (p. 1) sets the existing fleet to `OP` units without planned retirement `<= 2028-06-30` (excluding `SB`), limits candidate additions to planned units with scheduled COD `<= 2028-06-30`, requires netting out behind-the-fence self-use from grid-deliverable capacity, and pins Net Summer Capacity (MW) with Nameplate fallback.
   - Section 3 (p. 1) pins exact PRM and Shortfall equations (against 90/10 peak load, positive shortfall = deficit in GW) and Table 1/Table 2 half-open classification bands.

6. **One thing.** No single file, sentence, column, or planted pattern makes the prompt routine. Each major pillar of the ask turns on substantive empirical analysis across multiple raw federal datasets (cross-linking EIA-860M and EIA-923 Schedule 7 `Direct_Use`, empirically benchmarking the 2024 EIA-860 proposed vintage against Oct 2026 EIA-860M outcomes, analyzing 2023-2026 hourly EIA-930 balance profiles alongside EIA-860 Schedule 3.4 and EIA-923 storage operations, and modeling multi-zone weather-load response across 8 ERCOT weather zones and 31 NOAA Texas summers).

### Realism and dates

- **As-of setting (December 2026) and date hygiene:** Clean. The Terms of Reference is dated December 11, 2026 (As-Of December 15, 2026). All seven `.xlsx` files carry distinct, plausible EIA desk creator names and `created`/`modified` timestamps between October 22, 2025 and November 25, 2026. All empirical series end on or before October 2026. No impossible future dates exist beyond the Summer 2028 planning horizon.
- **Hidden content and toolchain tells:** Clean. All sheets across all 7 `.xlsx` workbooks have `state=visible`, `Defined names: []`, and `comments=0`. No `openpyxl`, `pandas`, `ReportLab`, `WeasyPrint`, or LLM metadata tells appear; the PDF reports `/Creator: Writer`, `/Producer: LibreOffice 25.8`, `/Author: Colton Herrera`.

### REVIEW verdicts

1. `ercot_summer2028_adequacy_terms_of_reference.pdf` (9 of 25 design-note terms: `nameplate`, `emergency`, `procurement`, `battery`, `adequate`, `generators`): **harmless** - standard bulk-power adequacy governance terms establishing ERCOT scope, capability fallback, and Table 1/2 posture and procurement thresholds without disclosing analytical formulas, queue-attrition/ELCC methods, or answers.
2. `eia860_2024_proposed_generators_vintage.xlsx` (`'Sulphur'` - `Sulphur Springs, TX 75482`): **harmless** - real Texas municipal street address (`Sulphur Springs, TX 75482`, Hopkins County) in genuine EIA-860 plant records.
3. `eia860m_oct2026_texas_region_generators.xlsx` (`'Whitney'` - `USACE-Fort Worth District Whitney` hydro plant, Bosque County, TX): **harmless** - authentic Texas generator names in official EIA-860M data (`USACE-Fort Worth District` Lake `Whitney` hydro, `TPE Whitney Solar, LLC`, `Lake Whitney Solar`, `Mount Whitney BESS`, and `Texas Gulf Sulphur`).
4. `eia923_2025_schedule7_source_disposition.xlsx` (`'Sulphur'` - `Texas Gulf Sulphur`, Wharton County Generation LLC, TX): **harmless** - genuine EIA facility name `Texas Gulf Sulphur` (Plant Code 50137, Wharton County Generation LLC, TX).
5. `epa_egrid2023_ercot_emissions_summary.csv` (`'Whitney'` - `TPE Whitney Solar, LLC`, TX): **harmless** - authentic EPA eGRID 2023 Texas plant name `TPE Whitney Solar, LLC` (ORISPL 63180).

## Solver's-eye read

**Overall Verdict: CLEAN**

### Questions 1 to 6

1. **A method or step announced.**
   - **Scope, population, and out-of-scope exclusions** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 1, p. 1): *"Only bulk generation, storage, and hourly transmission-level load attributable to the ERCO Balancing Authority fall within this assessment. Generators operating in non-ERCOT Texas balancing authorities (such as SWPP or EPE), retail distribution reliability indices (SAIDI/SAIFI), retail customer tariffs and average bill schedules, and environmental emissions inventories sit outside the Summer 2028 bulk adequacy balance."* (Pins the ERCO population and excludes the three shipped distractor file domains without stating analytical methods.)
   - **Window, fleet status codes, cutoff date, and behind-the-fence estimand** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 2, p. 1): *"Summer 2028 covers the July through September 2028 summer peak season. Existing capacity includes active operating (OP) units net of announced retirements effective on or before June 30, 2028; units classified as out-of-service standby (SB) are excluded from firm available capacity. Expected new additions are restricted to planned projects scheduled for commercial operation on or before June 30, 2028. Bulk supply accounting must reflect net grid-deliverable capacity available to serve ERCOT system load rather than generation dedicated to non-grid behind-the-fence self-use."* (Pins the window, status codes, cutoff, and net-grid-deliverable estimand; does not mention EIA-923 Schedule 7, queue attrition/completion rates, or the 2024 vintage file.)
   - **Capability fallback and variable/storage/demand estimands** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 2, p. 1): *"Dispatchable thermal, nuclear, and hydroelectric capacity enters at grid-deliverable net summer capability (using nameplate where net summer rating is unreported). Solar, wind, and utility-scale battery storage resources must be valued at their effective contribution during bulk-system peak adequacy risk hours. Summer 2028 peak load shall be evaluated on a coincident ERCOT system basis at the 1-in-10 (90/10, 90th percentile) weather probability level, accompanied by the normal-weather 50/50 median projection and the P10 to P90 historical weather uncertainty range across the Texas meteorological record."* (Pins the rating fallback and estimands while leaving risk-hour definition, ELCC/duration modeling, and load-forecasting specification open.)
   - **Minor method-flavored label** (`ercot_summer2028_adequacy_terms_of_reference.pdf`, Section 4, p. 2): *"The appraisal workbook displays the executive adequacy call on its opening sheet with active formulas tying supply, peak-hour contributions, weather-replay demand, and reserve margin balances."* (Soft non-leak label without prescribing functional form, growth trend, or zonal aggregation.)
   - **Zone-to-station grouping and CSV unit scaling** (`ercot_weather_zone_station_mapping.json`): maps the 8 ERCOT weather zones (`COAS`, `EAST`, `FWES`, `NCEN`, `NRTH`, `SCEN`, `SOUT`, `WEST`) to the 5 NOAA airport stations (`IAH`, `DFW`, `MAF`, `AUS`, `SAT`) and documents tenths-of-degrees-C NOAA unit scaling.

2. **Candidates already ranked.** none. No file pre-computes or ranks Summer 2028 adequacy postures, reserve margins, shortfall figures, queue realization rates, ELCC values, or 2028 peak load forecasts.

3. **A helper-only artifact.** none. `ercot_weather_zone_station_mapping.json` serves a real organisational reference role (ERCOT weather-zone-to-NOAA-station crosswalk needed to avoid arbitrary station assignment); all other 12 files are either the governing Terms of Reference PDF or authentic federal agency archive extracts.

4. **An answer leak.** none. No file contains any Summer 2028 supply total, peak demand projection, reserve margin, shortfall/surplus GW figure, posture verdict, or procurement action call. Only the public `13.75%` NERC RML and the generic Table 1/Table 2 interval thresholds (`0.0%`, `7.5%`, `13.75%`; `0.0 GW`, `6.0 GW`, `14.0 GW`) appear in the Terms of Reference.

5. **A filed sentence read literally.**
   - Section 1 (p. 1) restricts all generator, storage, and load records strictly to `ERCO`, excluding `SWPP`, `EPE`, `MISO`, `SPA`, `PNM`, `AECI`, and retail/distribution/emissions schedules.
   - Section 2 (p. 1) sets the existing fleet to `OP` units without planned retirement `<= 2028-06-30` (excluding `SB`), limits candidate additions to planned units with scheduled COD `<= 2028-06-30`, requires netting out behind-the-fence self-use from grid-deliverable capacity, and pins Net Summer Capacity (MW) with Nameplate fallback.
   - Section 3 (p. 1) pins exact PRM and Shortfall equations (against 90/10 peak load, positive shortfall = deficit in GW) and Table 1/Table 2 half-open classification bands.

6. **One thing.** No single file, sentence, column, or planted pattern makes the prompt routine. Each major pillar of the ask turns on substantive empirical analysis across multiple raw federal datasets (cross-linking EIA-860M and EIA-923 Schedule 7 `Direct_Use`, empirically benchmarking the 2024 EIA-860 proposed vintage against Oct 2026 EIA-860M outcomes, analyzing 2023-2026 hourly EIA-930 balance profiles alongside EIA-860 Schedule 3.4 and EIA-923 storage operations, and modeling multi-zone weather-load response across 8 ERCOT weather zones and 31 NOAA Texas summers).

### Realism and dates

- **As-of setting (December 2026) and date hygiene:** Clean. The Terms of Reference is dated December 11, 2026 (As-Of December 15, 2026). All seven `.xlsx` files carry distinct, plausible EIA desk creator names and `created`/`modified` timestamps between October 22, 2025 and November 25, 2026. All empirical series end on or before October 2026. No impossible future dates exist beyond the Summer 2028 planning horizon.
- **Hidden content and toolchain tells:** Clean. All sheets across all 7 `.xlsx` workbooks have `state=visible`, `Defined names: []`, and `comments=0`. No `openpyxl`, `pandas`, `ReportLab`, `WeasyPrint`, or LLM metadata tells appear; the PDF reports `/Creator: Writer`, `/Producer: LibreOffice 25.8`, `/Author: Colton Herrera`.

### REVIEW verdicts

1. `ercot_summer2028_adequacy_terms_of_reference.pdf` (9 of 25 design-note terms: `nameplate`, `emergency`, `procurement`, `battery`, `adequate`, `generators`): **harmless** - standard bulk-power adequacy governance terms establishing ERCOT scope, capability fallback, and Table 1/2 posture and procurement thresholds without disclosing analytical formulas, queue-attrition/ELCC methods, or answers.
2. `eia860_2024_proposed_generators_vintage.xlsx` (`'Sulphur'` - `Sulphur Springs, TX 75482`): **harmless** - real Texas municipal street address (`Sulphur Springs, TX 75482`, Hopkins County) in genuine EIA-860 plant records.
3. `eia860m_oct2026_texas_region_generators.xlsx` (`'Whitney'` - `USACE-Fort Worth District Whitney` hydro plant, Bosque County, TX): **harmless** - authentic Texas generator names in official EIA-860M data (`USACE-Fort Worth District` Lake `Whitney` hydro, `TPE Whitney Solar, LLC`, `Lake Whitney Solar`, `Mount Whitney BESS`, and `Texas Gulf Sulphur`).
4. `eia923_2025_schedule7_source_disposition.xlsx` (`'Sulphur'` - `Texas Gulf Sulphur`, Wharton County Generation LLC, TX): **harmless** - genuine EIA facility name `Texas Gulf Sulphur` (Plant Code 50137, Wharton County Generation LLC, TX).
5. `epa_egrid2023_ercot_emissions_summary.csv` (`'Whitney'` - `TPE Whitney Solar, LLC`, TX): **harmless** - authentic EPA eGRID 2023 Texas plant name `TPE Whitney Solar, LLC` (ORISPL 63180).
