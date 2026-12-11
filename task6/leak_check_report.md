# leak check, task6

**Verdict: REVIEW.** 12 files read, 100 golden figures and 9 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: binary, calibrated, frontier, conditional, shortcut, missed, rigorous, generous, golden, sld-em, commercial, shared-baseline, freeze, pooled, per-fleet, fine-gray, day-level, reflex, day-hmm-, post-expiry, discriminative, multi-stage, one-fact, cause-specific, label-shift

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `VAP_WRP_2027_Charter.pdf`: 3 of 25 stump-paragraph terms appear (commercial, freeze, post-expiry); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `VAP_WRP_2027_Charter.pdf`: names 4 of 9 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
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

Inspected strictly inside the pass 2 scratch copy (`prompt.txt`, all 12 files under `target/`, and verbatim plain-text extracts of the three Office files under `readable_dumps/`), without solving the task or running statistical models.

### Questions 1 to 6

1. **A method or step announced.** No statistical method, estimator, bias label, or modeling recipe is announced in any file. The only procedural statements are deterministic archive-conformance rules, operational keying notes, and a governance verification clause in `VAP_WRP_2027_Charter.pdf` (echoed in `board_warranty_committee_minutes_nov2026.docx`, `[P8]`):
   - `VAP_WRP_2027_Charter.pdf`, Section 1.2: *"Legacy Q1 2024 maintenance-ERP fleet identifiers map to canonical fleet codes through fleet_code_crosswalk.csv. Exact duplicate ingestion records in blade NDI telemetry, borescope work orders, or borescope audit result extracts are removed once on primary record keys. Each unscheduled AOG fault episode in aog_fault_resolution_2024_2026.csv is counted once at its latest terminal or 31 December 2026 freeze status (record_status in {TERMINAL_EXIT, OPEN_AT_FREEZE}, excluding interim AOG_INSPECTION_HOLD updates). Forward 2027 fleet mixes use the approved APPROVED_2027 worksheet in fleet_operating_plan_2027.xlsx and exclude the superseded DRAFT_2026 working table."*
   - `VAP_WRP_2027_Charter.pdf`, Section 2.2: *"Work orders enter the shop sequentially by work-order sequence number and floor borescope inspection outcomes are keyed by work_order_id."* (Operational schema note only; names no sampling rule or estimation step.)
   - `VAP_WRP_2027_Charter.pdf`, Section 3.1: *"Estimates for 2027 statutory reserve appropriation shall rely on the modeling basis best supported by 2026 historical verification checks and the observed operational record, documented alongside fleet tier sensitivity across reasonable modeling choices."* (Board governance verification standard; names no statistical model or winning specification.)
2. **Candidates already ranked.** none. No file scores, tiers, or ranks the seven Italian operator fleets on reliability metrics, unit reserve burdens, or reserve tiers. `VAP_WRP_2027_Charter.pdf` (Sections 1.1 and 1.3) only lists the seven fleet identifiers in numeric code order (`TOR-01` to `TRS-07`) to define scope and tabulates fleet-agnostic statutory weights and tier thresholds.
3. **A helper-only artifact.** none. Every file serves an ordinary organizational purpose: governance (`VAP_WRP_2027_Charter.pdf`, `board_warranty_committee_minutes_nov2026.docx`), ERP crosswalk and operating plan (`fleet_code_crosswalk.csv`, `fleet_operating_plan_2027.xlsx`), operational reliability extracts (`blade_ndi_telemetry_2024_2026.csv`, `oem_teardown_reference_2024_2026.csv`, `borescope_work_orders_2024_2026.csv`, `borescope_audit_results_2024_2026.csv`, `aog_fault_resolution_2024_2026.csv`), and routine operational distractors (`jet_fuel_and_lubricant_index_2024_2026.csv`, `regional_airfield_weather_2024_2026.csv`, `spare_engine_transport_tariffs_2024_2026.xlsx`).
4. **An answer leak.** none. No fleet-level reliability estimates, unit reserve burdens, tier assignments, or total 2027 reserve amounts appear in any narrative document, workbook, or CSV.
5. **A filed sentence read literally.** Five governing passages in `VAP_WRP_2027_Charter.pdf` fix population scope, estimand definitions, and statutory reserve arithmetic (none collapses an analytical step into a lookup):
   - Section 1.1: *"This charter governs the 2027 statutory engine warranty reserve allocation across Veltro AeroPropulsion S.p.A.'s seven Italian regional operator fleets (TOR-01 Torino, MXP-02 Milano-Malpensa, VCE-03 Venezia, BLQ-04 Bologna, GOA-05 Genova, VRN-06 Verona, and TRS-07 Trieste). The three independent OEM Metallurgical Teardown Reference Cells (CELL-ALP Bolzano, CELL-PAD Modena, and CELL-ADR Ancona) are separately funded bench evaluation laboratories excluded from commercial fleet reserve tiering."* Literal result: reserve tiering and total reserve cover strictly the seven commercial operator fleets, excluding the three OEM cells.
   - Section 1.2 (quoted in Q1). Literal result: fixes legacy Q1 2024 crosswalk mapping, exact primary-key deduplication, single-record AOG episode filtering to `record_status in {TERMINAL_EXIT, OPEN_AT_FREEZE}` (dropping `AOG_INSPECTION_HOLD`), and forward 2027 weights strictly from `APPROVED_2027` (excluding `DRAFT_2026`).
   - Section 1.3: *"Each operator fleet's projected 2027 composite unit reserve burden per active insured engine (EUR thousands per insured engine) is the sum of three statutory warranty components: (a) EUR 220,000 per hot-section blade set with a critical SUBSURFACE_CRACK, equal to 2.2 times expected 2027 critical subsurface crack prevalence expressed in percent (0 to 100); (b) EUR 50,000 per borescope-rejected shop rework multiplied by the statutory 20 shop work orders per insured engine-year, equal to 1.0 times expected 2027 shop borescope rejection rate per 1,000 work orders; and (c) EUR 325,000 per unscheduled heavy shop overhaul multiplied by the statutory 0.40 AOG fault events per insured engine-year, equal to 1.3 times expected 2027 post-expiry unscheduled heavy overhaul probability per AOG fault episode expressed in percent (0 to 100)."* and *"Reserve tiers are assigned per Italian operator fleet on an unrounded per-engine unit reserve burden basis: Standard Tier strictly below EUR 80.0k per insured engine (statutory allocation EUR 1.2 million); Enhanced Tier from EUR 80.0k up to strictly below EUR 130.0k per insured engine (statutory allocation EUR 2.6 million); and Intensive Tier at EUR 130.0k or higher per insured engine (statutory allocation EUR 4.5 million). Total 2027 statutory engine warranty reserve funding is the sum of the seven individual fleet allocations."* Literal result: `burden_eur_k = 2.2 * prevalence_pct + 1.0 * reject_per_1000 + 1.3 * post_expiry_overhaul_pct`; tiers use unrounded cutoffs (`<80.0`, `[80.0, 130.0)`, `>=130.0`) mapped to fixed per-fleet allocations (`EUR 1.2M`, `EUR 2.6M`, `EUR 4.5M`, not scaled by `active_insured_engines`), summed across the seven fleets.
   - Sections 2.1, 2.2, and 2.3: Section 2.1 (*"...expected percentage of active commercial hot-section blade sets in calendar year 2027 that would section as SUBSURFACE_CRACK under OEM destructive metallurgical standards (strictly excluding both INTACT blades and benign thermal-barrier COATING_SPALL), weighted by each fleet's approved 2027 operating duty-regime mix (STANDARD_CRUISE and HIGH_THERMAL_CYCLE)."*), Section 2.2 (*"...expected number of rejected shop work orders per 1,000 total scheduled shop work orders across all planned 2027 maintenance volume, weighted by each fleet's approved 2027 module-class mix (LP_COMPRESSOR_STD and HP_TURBINE_HOT)."*), and Section 2.3 (*"...expected percentage of unscheduled AOG fault episodes in calendar year 2027 resolving as HEAVY_OVERHAUL rather than LINE_CLEARED. The temporary 2024 to 2026 manufacturer OEM_LEASE_SWAP hot-spare pool expires permanently on 31 December 2026 and will not operate in calendar year 2027."*). Literal result: pins `SUBSURFACE_CRACK` alone (excluding `COATING_SPALL`), all scheduled shop work orders as the rejection-rate denominator, the post-expiry 2027 counterfactual `HEAVY_OVERHAUL` vs. `LINE_CLEARED` probability, and `APPROVED_2027` mix weights.
   - Section 3.1 (quoted in Q1). Literal result: fixes 2026 historical verification checks as the governing basis for selecting among candidate modeling choices.
6. **One thing.** none. No single file, sentence, column, or planted pattern makes most of the prompt routine. Each of the three core inputs turns on substantive statistical analysis across separate datasets: inferring unlabeled commercial `SUBSURFACE_CRACK` prevalence from three-channel NDI telemetry (`blade_ndi_telemetry_2024_2026.csv`) and three-class destructive teardowns (`oem_teardown_reference_2024_2026.csv`); estimating the population borescope rejection rate per 1,000 scheduled work orders when only ~14.8k of ~200k sequential work orders carry floor audit outcomes (`borescope_work_orders_2024_2026.csv` and `borescope_audit_results_2024_2026.csv`); and projecting the 2027 post-expiry `HEAVY_OVERHAUL` probability from multi-outcome and right-censored (`OPEN_AT_FREEZE`) AOG episode records (`aog_fault_resolution_2024_2026.csv`). Only the final composite burden, tier lookup, and seven-fleet sum follow the stated Charter arithmetic once all three estimates are in hand.

### Realism and dates

All document dates, Office file timestamps, and CSV records fall cleanly on or before the 31 December 2026 archive freeze (Charter issued 17 November 2026, committee minutes 24 to 25 November 2026, workbooks last modified 17 December and 22 December 2026, CSVs spanning `2024-01-01` to `2026-12-31`), and all seven Italian ICAO codes in `fleet_code_crosswalk.csv` match their real airports. Both pass 1 tells are resolved:
- `board_warranty_committee_minutes_nov2026.docx` (`[P7]`) now states that the three OEM teardown reference cells *"are completing the final weeks of their 2024 to 2026 destructive metallurgical sectioning cycle through 31 December 2026"*, consistent with the 24 November 2026 meeting date and `oem_teardown_reference_2024_2026.csv` running through `2026-12-31`.
- `aog_fault_resolution_2024_2026.csv` now records `egt_margin_c` (Exhaust Gas Temperature margin in degrees C, roughly 1 to 35 C across sampled rows), an authentic season-independent per-engine health telemetry metric where engine-to-engine spread at the same airport on the same day is physically plausible.

Minor non-blocking synthetic-schedule regularity noted for completeness: `borescope_work_orders_2024_2026.csv` schedules a uniform 26 work orders per day per fleet across all 1,096 calendar days (including 1 January, ending at `lot_seq = 28496` across differently sized fleets, arranged in contiguous `module_class` blocks within days), and NDI channel columns carry `_z1`/`_z2`/`_z3` suffixes. Neither creates an impossible timestamp, an implausible physical measurement, or any leak.

### REVIEW verdicts

- **Sweep 4 (`design-note vocabulary`, `VAP_WRP_2027_Charter.pdf`: `commercial`, `freeze`, `post-expiry`)**: `harmless`. All three terms serve ordinary organizational and contractual definitions: `commercial` distinguishes the seven Italian operator fleets from the three OEM bench teardown laboratories (Sections 1.1 and 2.1); `freeze` names the 31 December 2026 archive closeout cut-off and `OPEN_AT_FREEZE` status code (Sections 1.2 and 2.3); and `post-expiry` defines the 2027 counterfactual period after the 31 December 2026 permanent expiry of the `OEM_LEASE_SWAP` pool (Sections 1.3, 2.3, and 3.2). No statistical method or analytical move is named anywhere in the document.
- **Sweep 6 (`ranking artifacts`, `VAP_WRP_2027_Charter.pdf`)**: `harmless`. The Charter enumerates fleet identifiers strictly in sequential code order (`TOR-01` to `TRS-07`) to define commercial scope (Section 1.1) and tabulates fleet-agnostic statutory burden weights, unrounded tier cuts, and fixed tier allocations (Section 1.3). It never scores, tiers, or ranks any fleet on the decision question.

### Final verdict

`CLEAN` (zero leaks across Q1 to Q6, both mechanical REVIEW items confirmed `harmless`, and both pass 1 realism and date issues verified fixed).
