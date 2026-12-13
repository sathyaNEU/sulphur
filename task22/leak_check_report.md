# leak check, task22

**Verdict: REVIEW.** 13 files read, 23 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: maintenance, corridor, genset, overhead, coupled-bus, reported, consolidation, golden, substation, missed, inland, emergency, exposure, mobile, trailer, ledger, overload, proposal, rigorous, split-bus, coastal-exposure, journal, municipal, permits, distinct

## 1 file names (REVIEW 1)
- **REVIEW** `ot_migration_notice_2024.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 2 author vocabulary (REVIEW 1)
- **REVIEW** `jfen_2028_reliability_standard.pdf`: \bdesign note\b|\bgenerator\b x1, a field term declared in metadata.json: ...roposal 3 (P3_GenSet_Renewal) renews the lease on 28 Mobile Emergency Generator Trailers at an annual lease cost of 70.0 million DKK per year. For a...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `jfen_2028_reliability_standard.pdf`: 15 of 25 stump-paragraph terms appear (maintenance, corridor, genset, overhead, consolidation, substation); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `jfen_2028_reliability_standard.pdf`: Every component estimate must reconcile empirically with the closed 2021-2025 operational archives.

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `jfen_2028_reliability_standard.pdf`: names 3 of 6 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `jfen_2028_restructuring_plan.xlsx`: 5040 ISO dates after 2026-09-14, e.g. 2028-01-01, 2028-01-02, 2028-01-03, 2028-01-04, 2028-01-05

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 3 answer figures in the pack (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)


## Solver's-eye read

Isolated `leak-reader` Pass 2 audit (2026-12-13, `prompt.txt` `5cb5ce3882a49d8c8389e4410061ea4c`, `target.zip` `7c99177c868789d0b7a7a2ae5023f356`): **Verdict: CLEAN** (Pass 1 helper-artifact leak in `ot_migration_notice_2024.txt` and all timestamp/realism items verified resolved; zero answer, ranking, hidden-content, metadata, or method leaks).

### Questions 1 to 6

1. **Method or step announced:** None (no econometric estimator, analytical trap, or answer-bearing step is announced in `prompt.txt` or `target/`). Two routine operational accounting rules are stated in natural domain language without naming schema columns: `ot_migration_notice_2024.txt` states "Closed operational accounting relies on the final settled revision for each switching event" and documents the 1 April 2024 kWh-to-MWh cutover; `jfen_2028_reliability_standard.pdf` (Sec. 1 and Sec. 3) scopes out bulk 400 kV interconnectors and municipal district heating, includes "(including year-end settlement closeout postings dated 1 January 2026)" without hinting at a T+1 lag, and defines daily weather indices "aggregated on local Danish civil dates (Europe/Copenhagen)".
2. **Candidates already ranked / hidden content / metadata leaks:** None. Neither `jfen_2028_reliability_standard.pdf` nor `jfen_2028_restructuring_plan.xlsx` scores or ranks P1 to P4 on Gate G (ordered P1 to P4 beside fixed cash flows and symbolic net-value equations). Both `.xlsx` files and the 1-page PDF have zero hidden sheets, zero defined names, zero comments, zero formulas, zero embedded files, and clean fictional staff metadata (`Marius Winther`, `Benthe Nissen`, `Benjamin Klausen`, `Elna Iversen`).
3. **Helper-only artifact / data dictionary:** None. The revised `ot_migration_notice_2024.txt` (34 lines, dated `18 March 2024`, zip stamp `2024-03-18 14:25:00`) is scoped strictly to genuine Q1/April 2024 OT engineering changes (DMS-Classic to NetControl v5 kWh/MWh cutover at `00:00 CEST, 1 April 2024`, append-only switching revisions, GIS ED50-to-ETRS89 refresh, relay firmware v4.2) with zero snake_case column/table dumps, zero references to 2025 weather archives, and zero mention of municipal permit XMLs.
4. **Answer leak / authoring traces / post-cutoff dates:** None. Zero golden figures, verdicts, placeholder names, or software-authoring traces appear across the 13 files. All file metadata and zip timestamps are distinct and pre-cutoff (`2024-03-18` through `2026-09-04`, prior to `2026-09-14`); the `2026-01-01` closeout postings and forward 2028 planning schedules are explicitly in-scope.
5. **Filed sentence read literally:** None conflicting or ambiguous. Sec. 2 specifies "96 coastal-exposure overhead feeders" (matching `-OHC-` codes across all 16 municipalities); Sec. 3 states storm exposure is "expressed on a standard annualized basis over the five-year closed weather history"; Sec. 3 specifies daily mitigation "equals min(0.80 * daily unmitigated gross storm ENS, N * 0.45 * 0.90) MWh". Decision hurdles (`<0.0` Reject, `0.0` to `<22.0` Hold, `>=22.0` Approve) and all three deliverables match `prompt.txt` literally.
6. **One thing (single-fact shortcut vs multi-part analysis):** None. No single field, code, or planted pattern settles the prompt; each proposal requires independent multi-file operational and quantitative analysis.

### Realism and dates

All Pass 1 realism and timestamp defects are verified fixed:
- `ot_migration_notice_2024.txt`: Dated `18 March 2024`, states `00:00 CEST, 1 April 2024`, zero future-year references, zero analyst field listings.
- `jfen_2028_reliability_standard.pdf`: Fits cleanly on `Page 1 of 1` (A4), zero widow paragraph, clean `2026-08-24` metadata.
- `feeder_hourly_storm_weather_2021_2025.csv`: `43,824` rows with `43,824` unique UTC timestamps; exact Europe/Copenhagen DST transitions (`2021-03-28T01:00+01:00` to `03:00+02:00`; `2021-10-31T02:00+02:00` to `02:00+01:00`); asymmetric multi-pulse sleet profiles and smooth midnight transitions.
- `mobile_genset_run_ledger_2021_2025.tsv`: `9,462` rows, `max_ticket_hrs = 9.70`, `max_day_trailer_hrs = 14.66` (all below 24 hours), `max_depots_per_trailer = 1` (fixed depot per trailer), and per-ticket `delivery_eff` variation.
- `storm_outage_regulatory_ledger_2021_2025.csv`: `2024-12-31` correctly retains `connected_load_index = 1.03` under `FORSYNING-2024-Q4`, stepping to `1.07` on `2025-01-01` (`FORSYNING-2025-Q1`).
- `jfen_2028_restructuring_plan.xlsx` (`2028 Bus-Tie Load Forecast`): 1-indexed `day_of_year` (`1` for `2028-01-01` through `366` for `2028-12-31`), covering December winter peak days.
- `substation_bus_tie_journal_2021_2025.jsonl`: Irregular second-level timestamp intervals between `journal_rev = 1` and `2`.
- `quarterly_corridor_maintenance_2021_2025.csv`, `municipal_corridor_permits_2021_2025.xml`, and `jfen_grid_telemetry.sqlite`: Realistic 1-decimal `maint_crew_hrs` and `approved_corridor_access_days`; `-OHC-` codes aligned with coastal-exposure overhead feeders.
- `offshore_wind_interconnector_flows_2025.json`: `HORNS_REV_400KV` radial exports are positive across head and tail spot checks.

### REVIEW verdicts

- **Sweep 1 (`ot_migration_notice_2024.txt`)**: `harmless`. Authentic 18 March 2024 OT cutover notice covering only Q1/April 2024 control-system changes in plain engineering prose, with no anachronisms, no schema/column dump, and no analyst-facing guidance.
- **Sweep 2 (`jfen_2028_reliability_standard.pdf`, "Generator")**: `harmless`. Refers solely to physical "Mobile Emergency Generator Trailers" in the utility's emergency islanding fleet.
- **Sweep 4 (`jfen_2028_reliability_standard.pdf`, domain terms)**: `harmless`. Contains only authentic 60/10 kV distribution-reliability and regulatory-filing terminology; zero statistical, econometric, or design-note vocabulary.
- **Sweep 5 (`jfen_2028_reliability_standard.pdf`, empirical reconciliation sentence)**: `harmless`. Standard regulatory compliance requirement tying 2028 component estimates to the closed 2021-2025 operational archives; announces no method or step.
- **Sweep 6 (`jfen_2028_reliability_standard.pdf`, proposal cash-flow table)**: `harmless`. Lists P1 to P4 in ID order beside known fixed annual cash flows and symbolic net-value formulas; does not score or rank proposals on Gate G.
- **Sweep 9 (`jfen_2028_restructuring_plan.xlsx`, 5,040 dates in 2028)**: `harmless`. Authentic forward 2028 planning forecast (`2028 Bus-Tie Load Forecast`, 210 peak days x 24 feeders) required by the 2028 restructuring authorization scope; workbook metadata dates are `2026-08-29` / `2026-09-04` (pre-cutoff).
