# leak check, task33

**Verdict: REVIEW.** 13 files read, 37 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: pillar, cylinder, baseline, recursive, replay, composite, persistent, missed, midt-dal, cassettes, reconciliation, stations, nord-trondelag, vest-kyst, gravimetric, filter, operational, station, active, automated, checks, orders, statutory, gaussian, bergen-vest

## 1 file names (REVIEW 2)
- **REVIEW** `calibration_lab_technical_memo_2025.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `field_ops_handoff_notes_2024_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `VMAMC_QA_Accreditation_Manual_Rev4.docx`: 16 of 25 stump-paragraph terms appear (pillar, cylinder, baseline, midt-dal, cassettes, stations); read whether the document names the move
- **REVIEW** `calibration_lab_technical_memo_2025.txt`: 4 of 25 stump-paragraph terms appear (cylinder, cassettes, gravimetric, filter); read whether the document names the move
- **REVIEW** `field_ops_handoff_notes_2024_2026.txt`: 5 of 25 stump-paragraph terms appear (cylinder, stations, filter, station, bergen-vest); read whether the document names the move

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 11 prompt gate (REVIEW 1)
- **REVIEW** `prompt.txt`: deliverable formats: asks for a written document (report.docx): the house set is a CSV, a workbook and at most a deck; keep one only where the decision's reader needs it, with the reason in the design note

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No file announces an analytical method, statistical estimator, decay/calibration formula, or SCADA rolling-baseline update rule. Statutory populations, evaluation windows, aggregation bases, and operational dispatch rules are stated in `prompt.txt`, `inspectorate_2027_filing_notice.eml`, and `VMAMC_QA_Accreditation_Manual_Rev4.docx`:
   - `prompt.txt` (line 1): "What are Vest-Midt Airshed Monitoring Cooperative's calibrated 2026 NO2 exceedance hours and valid capture, modeled 2027 ozone watchdog depot costs, and estimated daily 24-hour PM2.5 exceedance rates across its Norwegian airsheds? Build an Excel workbook from the 2024 to 2026 sensor and sampler records to determine where the network clears or misses 2027 monitoring standards, plus a CSV for the regional air-quality database. Engineering needs a short Word report covering the regional determinations and priority field fixes for 2027." (Names the target estimands and 2024-2026 record window; "calibrated", "modeled", and "estimated" frame the requested outputs without naming any failure mode or method.)
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 1): "Historical monitoring extracts cover 2024-01-01 through 2026-12-31 in Coordinated Universal Time (UTC). Statutory 2026 accreditation compliance is evaluated strictly across stations active throughout the full 2026 calendar year (stations with no decommissioning date recorded in the master station registry); legacy stations decommissioned prior to 2026 remain in the multi-year archive for audit traceability only and are excluded from 2026 regional compliance denominators." And: "Statutory compliance accounting is restricted strictly to these three regulated pollutant programs."
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 2): "missing hourly readings are excluded from valid exceedance numerators while remaining in the 8,760-hour annual calendar denominator. On days when daily MDA8 ozone is missing, no automated alert is issued and the SCADA rolling baseline state carries forward unchanged. Lab-voided gravimetric filter cassettes (torn quartz filters, taring rejects, or sampler flow faults) are excluded from valid particulate compliance calculations."
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 3.1): "Regional compliance requires the mean annual count of valid exceedance hours (> 200.0 ug/m^3) across active stations in the airshed district not to exceed 18.0 hours/year, and the district mean annual valid data capture rate to be at least 90.0% of the 8,760 scheduled calendar hours in 2026." And: "Whenever an analyzer's true span response error relative to the actual delivered span-gas concentration exceeds +/- 10.0%, the preceding 72-hour unverified sampling bracket is invalidated. Official physical cylinder custody at each station is governed by the field service work-order installation and removal log."
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 3.2): "Operational readiness is evaluated by applying the proposed 2027 watchdog threshold across the full active-station daily MDA8 O3 record from station commissioning through 2026-12-31 and pricing the resulting 2026 regional field-depot workload against an annual operating cost ceiling of NOK 1.50 million/year (NOK 1,500,000/yr) per regional service depot." Followed by operational dispatch and queue rules (a)-(f) (2 vans per depot, 08:00 UTC ticket arrival, 2-day per-station deduplication cooldown suppressing day d+1, real O3 UV-lamp faults entering at logged fault onset, strict FIFO with alphabetical station-code tie-break and hardware faults ahead on identical timestamps, round-trip transit plus 6.5 hours service time, NOK 2,400 direct dispatch cost per ticket, 24.0-hour SLA on real faults with NOK 1,450/hr breach penalty).
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 3.3): "Under EU Directive 2024/2881 and EN-12341, regional PM2.5 compliance is governed by the daily 24-hour concentration limit of 25.0 ug/m^3, with a statutory ceiling of at most 12.0 exceedance days per year (district mean across active stations)... Annual accreditation compliance is certified on the EU daily 24-hour statutory basis (> 25.0 ug/m^3, in days/year) using the valid multi-year gravimetric cassette archive."

2. **Candidates already ranked.** none. Table 2 of `VMAMC_QA_Accreditation_Manual_Rev4.docx` and `inspectorate_2027_filing_notice.eml` list the ten statutory gates and ceilings with no determinations, scores, or rankings.

3. **A helper-only artifact.** none. All 13 files in `target/` serve plausible VMAMC or Inspectorate functions (regulatory filing notice, QA accreditation manual, year-end calibration lab consumables memo, winter field ops handoff log, asset registry, telemetry/span/historian/cassette/work-order/metrology operational logs, and two unlabelled operational context files: ambient meteorology and shelter HVAC telemetry). No README, data dictionary, or analyst guide is shipped.

4. **An answer leak.** none. No document or data file contains computed compliance metrics, PASS/FAIL verdicts, decay parameters, calibration multipliers, or identifies which suppliers, stations, airsheds, or depots fail or pass.

5. **A filed sentence read literally.**
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 1): Restricts all 2026 district means and depot evaluations strictly to the 24 active stations (`decommissioned_date: null`), excluding `STN-BRY` (`2025-07-31`) and `STN-KVA` (`2025-11-30`).
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sections 2 and 3.1): Fixes unweighted arithmetic mean across the 6 active stations per airshed, strict `> 200.0 ug/m^3` exceedance test on valid non-missing hours, and fixed 8,760-hour denominator for 2026 capture.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 3.1): Judges span validity against actual delivered gas concentration using cylinder custody from `field_service_work_orders_2024_2026.ndjson` rather than `reported_cylinder_serial`.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sections 2 and 3.2): Runs dynamic 1.98-SD replay from each active station's commissioning date through `2026-12-31` (state frozen on missing days), with 2026 tickets and real UV-lamp faults priced through the 2-van FIFO queue (NOK 2,400/ticket; NOK 1,450/hr beyond 24.0 h on real UV-lamp faults).
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sections 2 and 3.3): Excludes all `VOID_*` rows and uses the full valid 2024-2026 archive to estimate annualized daily 24-hour exceedance days (> 25.0 ug/m^3), averaged across active stations per district.

6. **One thing.** No single file, sentence, column, or pattern makes most of the prompt routine, because the three pillars are independent problems requiring separate analytical reconstructions across NO2 multi-table forensic metrology/calibration, O3 SCADA baseline reverse-engineering + queue replay, and PM2.5 multi-day-to-daily statistical deconvolution.

### Realism and dates

- **Dates and chronology:** Coherent for a January 2027 filing window with no post-setting dates across all 13 shipped files and operational time series (`2024-01-01` through `2026-12-31`, with `STN-BRY` and `STN-KVA` ending ahead of their 2025 decommissioning work orders).
- **Realism notes (non-leaking):** Depot geography/travel times, depot-aligned O3 seasonality, year-boundary 72h span reset, and minor work-order spacing were noted as non-leaking.

### REVIEW verdicts

- `calibration_lab_technical_memo_2025.txt` (Sweep 1 & 4): **harmless** - Genuine Dec 2025 year-end consumables, gas-lot, analyzer-spares, and weighing-room QA rotation memo for VMAMC laboratory staff with no method or answer leaks.
- `field_ops_handoff_notes_2024_2026.txt` (Sweep 1 & 4): **harmless** - Genuine Jan 2027 winter field-operations handoff log explaining operational realities behind the data without announcing custody mismatches, analytical steps, or results.
- `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sweep 4 domain vocab): **harmless** - Governing accreditation manual defining regulatory standards, active-station scope, dispatch/SLA rules, and the ten conformance gates with zero hidden mechanism or answer leaks.
- `prompt.txt` (Sweep 11 Word report deliverable): **harmless** - Requests an Excel workbook, CSV, and short Word report matching the three coordinated docket deliverables in `inspectorate_2027_filing_notice.eml`, framing the three requested outputs without leaking any trap, method, or answer.

Reader verdict: PASS
