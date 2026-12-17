# leak check, ag_task4

**Verdict: REVIEW.** 12 files read, 25 golden figures and 21 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: ascending, structural, missed, standard, leontief, rigorous, parcel, spatial, relief, golden, hurried, sector, disjoint, structural-invariant, direct, office, off-diagonal, uplift, retention, dedicated, residential, independent, reflex, composite, choice-set

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `rsmsa_corridor_capacity_report.pdf`: 6 of 25 stump-paragraph terms appear (ascending, parcel, spatial, sector, office, residential); read whether the document names the move
- **REVIEW** `rsmsa_deltalijn_spatial_planning_framework.pdf`: 14 of 25 stump-paragraph terms appear (ascending, standard, parcel, spatial, relief, sector); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `rsmsa_deltalijn_spatial_planning_framework.pdf`: names 18 of 21 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No file names any of the three underlying econometric/regionalization methods (commuting choice model, mixed-use auction selection correction, or RPC estimation method). `rsmsa_deltalijn_spatial_planning_framework.pdf` does announce populations, windows, exclusions, cleaning steps, and estimand/aggregation formulas verbatim:
   - Scope exclusions (Section 1.4): `"Provincial recreational bicycle path counter logs and municipal listed-monument conservation grant registers sit under separate provincial leisure and cultural heritage votes and are excluded from Deltalijn capital appraisal calculations."`
   - Commuting populations & travel-time exclusion (Sections 2.1-2.2): `"Defined strictly as the projected net incremental change (2030 proposed rapid-rail timetable minus 2025 baseline) in daily weekday commuters travelling from the 22 Rotterdam-Delft-Haaglanden core employment hubs to the 6 Outer Polder Branch residential wards, evaluated using peak door-to-door rail and transit-equivalent travel times (excluding off-peak highway road times)."` and `"summed across all 48 metropolitan employment hubs and all 30 residential wards"`.
   - Land-value estimands & retransformation cue (Sections 3.1-3.2): `"Appraisal requires the unconditional percentage increase in expected Commercial-Office land value per square meter when a parcel moves from its pre-rail accessibility baseline to its post-rail TOD target accessibility as scheduled in the station-precinct zoning specification: 100 times (expected post-rail value divided by expected pre-rail value minus 1), expressed in percent."` and `"fiscal land-value capture calculations require the arithmetic expected equilibrium land value in EUR per square meter (not the geometric median) for a dedicated Residential parcel."`
   - Unit-standardization step (Section 3.3): `"All historical mixed-use parcel auction records across Zuid-Holland must be converted to standardized metric EUR per square meter prior to estimation. Legacy pre-2021 notary extracts reported in Dutch ares use semicolon field delimiters and European comma decimal marks and convert at the exact statutory metric factor of 100 square meters per are (reported EUR per are divided by 100)."`
   - I-O formulas, window, and vintage filter (Sections 4.1-4.3): `"(value-added vector transposed times regional total-requirements inverse times programme demand vector) divided by (value-added vector transposed times programme demand vector). Household-induced (Type-II) rounds are excluded."`, `"100 times the direct-demand-weighted average of sector-specific metropolitan regional purchase coefficients across the eight NACE sectors, weighted strictly by the Deltalijn direct capital demand shares."`, and `"across the 50 closed quarters from 2013Q2 through 2025Q3. Analytical work must retain strictly the latest definitive release vintage for every sub-region, quarter, and industry group, excluding superseded provisional estimates."`

2. **Candidates already ranked.** none. (`rsmsa_deltalijn_spatial_planning_framework.pdf` Sections 1.2-1.3 list the three tier bands and charter codes beside statutory cutoffs without scoring or ranking them; `deltalijn_engineering_cost_schedule.json` lists CapEx and national grant schedules by band in ascending tier order without ranking.)

3. **A helper-only artifact.** none strictly (no data dictionary, codebook, or methodology note is shipped). Borderline observation: `deltalijn_station_precinct_zoning_plan.json` combines statutory LVC parameters and phasing shares with two standardized-covariate evaluation blocks (`"commercial_office_tod_evaluation"`, `"residential_station_hub_evaluation"`, e.g. `"reference_lot_frontage_std": 0.1`) whose keys mirror CSV regression columns rather than typical zoning-ordinance terms; similarly, `cbs_national_io_and_accounts.xlsx` (`ZuidHolland_Employment_LQ`) appends `"Note: Cell G14 reports overall Zuid-Holland share of national employment (E_reg / E_nat = 0.2200)."` and bundles RSMSA's `Deltalijn_Capital_Demand` sheet into a CBS-named workbook, and `rsmsa_corridor_capacity_report.pdf` summarizes descriptive baseline counts already present in the tables.

4. **An answer leak.** No graded benchmark figure (commuting gain, commute-hours saved, office uplift %, residential EUR/sqm, GVA multiplier, or local supply retention %) appears in any file. Note on baseline-anchor coincidence: `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 1.1 states `"The baseline metropolitan capital programme allocates EUR 1,450.0 million (EUR 1.45 billion) of direct civil, rail-systems, freight-interface, and urban precinct expenditure across 2027 through 2032."` (echoed in `cbs_national_io_and_accounts.xlsx` `Deltalijn_Capital_Demand` summing to `1,450.0` EUR million for `2027-2032`), which matches Band 1's CapEx/horizon in `deltalijn_engineering_cost_schedule.json`. While direct-demand weights are scale-invariant in the I-O multiplier and all three benchmarks are evaluated independently, a reader could view Band 1 as the programme's baseline anchor (settling none of the six quantitative benchmarks).

5. **A filed sentence read literally.** All ten operational clauses in `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sections 1.2-1.4, 2.1-2.2, 3.1-3.3, 4.1-4.3) directly fix scope, populations, filters, units, and formulas cleanly: lower-inclusive upper-exclusive `[lower, upper)` tiers (`35.0k/58.0k`, `190.0%/260.0%`, `1.26/1.59`) with hybrid code `Plan P(ModeBand+1)-(LVCBand)-(FinBand)`; exclusion of cycling and heritage files; 22 core hubs to 6 Outer Polder wards peak rail times for gain and all 48x30 hubs/wards for commute-hours saved; unconditional single-use Office `%` uplift (`-0.6` to `0.9`) and Residential arithmetic expected EUR/sqm (`1.15`, `0.1`, `0.15`); pre-2021 `EUR_PER_ARE` divided by 100; Type-I GVA multiplier `(v' (I - A_r)^(-1) w) / (v' w)`, direct-demand-weighted retention, and latest `DEFINITIVE` CBS vintage across `2013Q2-2025Q3`.

6. **One thing.** No single file, sentence, column, or pattern makes most of the prompt routine: the three empirical pillars sit on separate datasets (`deltalijn_mobility_network.sqlite`, `zuid_holland_mixed_use_parcel_sales.csv`, and `cbs_national_io_and_accounts.xlsx` + `regional_subzone_sector_output_panel.csv` + `nl_macro_business_cycle_index.tsv`) and require independent analytical modelling.
   - *2030 Outer Polder commuting gain & metropolitan travel-time savings*: turns on genuine spatial-interaction/discrete-choice analysis; only OD populations and peak-time column choice follow stated definitions.
   - *Dedicated Commercial-Office uplift & Residential station-hub EUR/sqm*: turns on genuine selection/competing-bidder econometric analysis; unit conversion and arithmetic-mean retransformation follow stated conventions.
   - *Type-I regional GVA multiplier & local supply retention*: turns on genuine regionalization analysis (estimating sector-specific metropolitan RPCs from the quarterly subzone panel rather than pre-computed employment LQs); vintage deduplication and I-O algebra follow stated procedures.
   - *Authorized plan selection & phasing schedule*: turns on applying the stated band rule to the three analytical outputs.

### Realism and dates

- **File mtimes vs internal record dates & PDF issue dates:** All 12 file mtimes are distinct Dec 2025 weekdays (`2025-12-04` to `2025-12-30`). Every internal transaction/inspection/publication record date precedes its file's mtime (`heritage` max `2025-12-05 <= 2025-12-09`; `macro` max `2025-11-06 <= 2025-12-22`; `cycling` cutoff `2025-11-30 <= 2025-12-23`; `panel` max `2025-12-15 <= 2025-12-24`; `parcel_sales` max `2025-12-23 <= 2025-12-29`). PDF issue/approval dates match file mtimes exactly (`19 December 2025` and `30 December 2025`). Minor non-blocking notes: mid-December reference files carry the `2025-12-31` appraisal valuation anchor date in headers; some movable Dutch spring holidays (Easter Monday, Ascension, Whit Monday) appear in historical daily dates.
- **Monument historical epochs:** Clean across all 381 rows (`17th-Century Warehouse` 1606-1696, `Railway Viaduct Arch` 1857-1936, `Polder Pumping Station` 1845-1935, etc.).
- **CBS quarter range & post-quarter publication dates:** Consistent across all referencing files (`2013Q2-2025Q3`, 50 closed quarters), with all `PROVISIONAL`, `DEFINITIVE`, and macro release dates strictly post-quarter-end and before file mtimes.
- **Cycling cutoff:** `provincial_cycling_counter_monthly.json` closes cleanly at `2025-11` (`reporting_cutoff: "2025-11-30"`).
- **Zoning JSON keys & meta disclaimers:** Neutral, leak-free keys with zero `evaluation_basis` hints, zero duplicate cleaning prose, and zero meta anti-leak disclaimers.

### REVIEW verdicts

1. `rsmsa_corridor_capacity_report.pdf` (Sweep 4: `regional`, `parcel`, `sector`, `office`): **`harmless`** - Ordinary domain nouns in an authority baseline-inventory brief stating only observed 2025 baseline counts and naming no analytical move.
2. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 4: `regional`, `standard`, `parcel`, `sector`, `office`, `direct`): **`harmless`** - Governance language in the Capital Authorization Charter (`RSMSA-DL-2026-01`) defining statutory option tiers, zoning classes, metric unit standardization, and I-O estimands without naming any analytical method.
3. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 6: names 17 of 20 answer-set candidates beside numbers): **`harmless`** - The Option Matrix (Section 1.2) and Official Plan Designations (Section 1.3) list candidate mandates beside statutory tier cutoffs to specify the board's authorization rule; it does not score, evaluate, or rank the candidates on the decision question.

**Pass-2 isolated reader verdict:** `CLEAR` (0 `LEAK`, all 3 mechanical `REVIEW` lines ruled `harmless`).

## Solver's-eye read (Pass 3, post `/fix-determinism`)

Isolated Pass-3 `leak-reader` inspected a fresh scratch copy of the repaired `prompt.txt` and all 12 files in `target/` (including the new Charter §§2.1-2.3 & §4.2, Context Brief row 4, and `historical_commuting_2022`) without seeing `DESIGN_NOTE.md`, `submission.md`, `generator/`, or `runs/`:

- **1. Method or step announced:** None names any statistical estimator or structural model family. `prompt.txt` sentence 4 and Charter §§2.1/2.3 pin the fixed-hub-employment / free-ward counterfactual and 2022-2025 pair-level shift validation without naming any commuting model class; Charter §4.2 pins empirical measurement from `regional_subzone_sector_output_panel.csv` over non-survey employment/LQ proxies without naming any I-O estimator or mentioning `nl_macro_business_cycle_index.tsv`.
- **2. Candidates already ranked:** `none`.
- **3. Helper-only artifact:** `none`.
- **4. Answer leak:** `none` (all counts in `rsmsa_corridor_capacity_report.pdf`, including `352 upgraded OD pairs` and `+93,527 commuters/day`, are historical 2020-2025 baseline inventory statistics).
- **5. Filed sentences read literally:** All operational charter clauses (§§1.2-1.4, 2.1-2.3, 3.1-3.3, 4.1-4.3) fix scope, counterfactual totals, units, vintage, and empirical sources cleanly with zero numerical answer disclosure.
- **6. One thing:** `none` - all three analytical pillars remain independent and substantive across separate archives.
- **REVIEW verdicts (all 3 mechanical REVIEW lines):**
  1. `rsmsa_corridor_capacity_report.pdf` (Sweep 4: `parcel`, `sector`, `spatial`, `office`): **`harmless`**.
  2. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 4: `standard`, `parcel`, `sector`, `spatial`, `office`, `retention`): **`harmless`**.
  3. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 6: names 17 of 20 answer-set candidates beside tier cutoffs): **`harmless`**.

**Pass-3 isolated reader verdict:** `CLEAR` (0 `LEAK`, all 3 mechanical `REVIEW` lines ruled `harmless`).

## Solver's-eye read (Pass 4, Architecture v4)

Isolated Pass-4 `leak-reader` inspected a fresh scratch copy of `prompt.txt` and all 12 files in `target/` (including v4 Charter Section 2.2 Core-to-Suburban Ring daily commuting relief and Charter Section 3.3 / Capacity Brief Section 2 factual `openbare veiling bij opbod` open ascending public auction wording) without seeing `DESIGN_NOTE.md`, `submission.md`, `generator/`, `golden/`, or `runs/`:

- **1. Method or step announced:** `none` — zero econometric estimators or analytical moves are named anywhere. Special evaluation of Charter Section 3.3 / Capacity Brief Section 2: stating that municipal land offices allocate unrestricted parcels via open ascending public auctions (`openbare veiling bij opbod`, closing to the highest-bidding sector at the withdrawal price of that last competing bid) is purely a factual description of the real-world market institution required for identifiability, NOT a methodological giveaway (zero mention of order statistics, second-order statistic, competing risks, Athey-Haile, selection bias, OLS bias, or Heckman).
- **2. Candidates already ranked:** `none`.
- **3. Helper-only artifact:** `none`.
- **4. Answer leak:** `none` (zero graded figures in any file).
- **5. Filed sentences read literally:** All operational charter clauses (Sections 1.2-1.4, 2.1-2.3, 3.1-3.3, 4.1-4.3) cleanly pin scope, fixed-hub/free-ward totals, Suburban Ring relief, exclusionary single-use valuation, arithmetic expectation, open ascending auction institution, metric unit standardization, empirical CBS output-panel RPCs, and definitive release vintage.
- **6. One thing:** `none` — all three analytical pillars remain independent and substantive across separate archives.
- **Realism and dates:** Clean December 2025 weekday mtimes (`2025-12-04` to `2025-12-30`), all internal record dates strictly before file mtimes, zero post-`2025-12-31` historical dates, clean `2013Q2-2025Q3` 50-quarter CBS span, clean monument epochs.
- **REVIEW verdicts (all 3 mechanical REVIEW lines):**
  1. `rsmsa_corridor_capacity_report.pdf` (Sweep 4: `ascending`, `parcel`, `spatial`, `sector`, `office`): **`harmless`** — routine authority baseline-inventory nouns plus factual Dutch auction format (`openbare veiling bij opbod`).
  2. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 4: `ascending`, `standard`, `parcel`, `spatial`, `relief`, `sector`, etc.): **`harmless`** — statutory charter operational definitions pinning WHAT and market mechanics while naming zero estimators.
  3. `rsmsa_deltalijn_spatial_planning_framework.pdf` (Sweep 6: names 18 of 21 answer-set candidates beside tier cutoffs): **`harmless`** — neutral unranked statutory authorization matrix.

**Pass-4 isolated reader verdict:** `CLEAR` (0 `LEAK`, all 3 mechanical `REVIEW` lines ruled `harmless`).
