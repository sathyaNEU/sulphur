# leak check, task33

**Verdict: REVIEW.** 13 files read, 37 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: pillar, cylinder, baseline, watchdog, recursive, replay, composite, persistent, missed, midt-dal, cassettes, reconciliation, stations, nord-trondelag, vest-kyst, gravimetric, filter, operational, station, active, checks, orders, statutory, gaussian, bergen-vest

## 1 file names (REVIEW 2)
- **REVIEW** `calibration_lab_technical_memo_2025.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data
- **REVIEW** `field_ops_handoff_notes_2024_2026.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 4 design-note vocabulary (REVIEW 3)
- **REVIEW** `VMAMC_QA_Accreditation_Manual_Rev4.docx`: 16 of 25 stump-paragraph terms appear (pillar, cylinder, baseline, watchdog, midt-dal, cassettes); read whether the document names the move
- **REVIEW** `calibration_lab_technical_memo_2025.txt`: 4 of 25 stump-paragraph terms appear (cylinder, cassettes, gravimetric, filter); read whether the document names the move
- **REVIEW** `field_ops_handoff_notes_2024_2026.txt`: 5 of 25 stump-paragraph terms appear (cylinder, stations, filter, station, bergen-vest); read whether the document names the move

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

## 9 dates after the setting (clean)

## Solver's-eye read

### Questions 1 to 6

1. **A method or step announced.** No analytical method for solving any of the three pillars (cylinder decay kinetics, auto-recalibration diagnosis/correction, SCADA PLC rolling-baseline update/freeze reverse-engineering, or multi-day composite-to-daily PM2.5 deconvolution) is announced. Only statutory scope, thresholds, authoritative record-of-truth, and contractual depot-dispatch rules are stated:
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 1): *"Statutory 2026 accreditation compliance is evaluated strictly across stations active throughout the full 2026 calendar year (stations with no decommissioning date recorded in the master station registry); legacy stations decommissioned prior to 2026 remain in the multi-year archive for audit traceability only and are excluded from 2026 regional compliance denominators."* (Also echoed in `inspectorate_2027_filing_notice.eml`.)
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 1): *"Statutory compliance accounting is restricted strictly to these three regulated pollutant programs."*
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 2): *"missing hourly readings are excluded from valid exceedance numerators while remaining in the 8,760-hour annual calendar denominator. On days when daily MDA8 ozone is missing, no automated alert is issued and the SCADA rolling baseline state carries forward unchanged. Lab-voided gravimetric filter cassettes (torn quartz filters, taring rejects, or sampler flow faults) are excluded from valid particulate compliance calculations."*
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 3.1): *"Whenever an analyzer's true span response error relative to the actual delivered span-gas concentration exceeds +/- 10.0%, the preceding 72-hour unverified sampling bracket is invalidated. Official physical cylinder custody at each station is governed by the field service work-order installation and removal log."* (Paired with factual SCADA note in `field_ops_handoff_notes_2024_2026.txt` Sec. 3: *"telemetry engineering refreshes station data-logger metadata tables periodically during scheduled remote SCADA maintenance windows."*)
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 3.2): *"Operational readiness is evaluated by applying the proposed 2027 watchdog threshold across the full active-station daily MDA8 O3 record from station commissioning through 2026-12-31 and pricing the resulting 2026 regional field-depot workload against an annual operating cost ceiling of NOK 1.50 million/year (NOK 1,500,000/yr) per regional service depot."* Followed by binding depot queue rules (a)-(f): 2 vans/depot, 08:00 UTC arrival, 2-day per-station cooldown, UV-lamp fault onset timestamps, strict FIFO (alphabetical `station_id` tie-break, hardware faults ahead on identical timestamps), `travel_rt_hr + 6.5` h service time, NOK 2,400/dispatch, and 24.0-hour hardware-fault SLA with NOK 1,450/hr breach penalty.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 3.3): *"Annual accreditation compliance is certified on the EU daily 24-hour statutory basis (> 25.0 ug/m^3, in days/year) using the valid multi-year gravimetric cassette archive."*
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 4): *"Each regional gate is audited and reported independently in its native unit; compliance results are never summed across pillars."*
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. All 13 shipped files correspond to authentic organisational artifacts (QA manual, regulatory filing notice, calibration lab consumables memo, seasonal field-ops handoff log, master station registry, continuous/span/O3/PM2.5/work-order/cylinder records, plus two unlabelled operational distractors: `ambient_meteorology_precip_2024_2026.tsv` and `station_shelter_hvac_telemetry_2024_2026.json`).
4. **An answer leak.** none. No document or data column states a graded regional metric, pass/fail gate verdict, faulty gas supplier/lot, or remediation priority.
5. **A filed sentence read literally.**
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 1): *"Statutory 2026 accreditation compliance is evaluated strictly across stations active throughout the full 2026 calendar year (stations with no decommissioning date recorded in the master station registry)"* -> Literally fixes the compliance population to the 24 `ACTIVE` stations with `decommissioned_date: null` (6 per airshed, 8 per depot), excluding `STN-BRY` (`2025-07-31`) and `STN-KVA` (`2025-11-30`) while retaining mid-2024 commissions `STN-VOS` and `STN-FLA`.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 2, Sec. 3.1): *"missing hourly readings are excluded from valid exceedance numerators while remaining in the 8,760-hour annual calendar denominator"* and *"mean annual count of valid exceedance hours (> 200.0 ug/m^3) across active stations in the airshed district ... and the district mean annual valid data capture rate ... of the 8,760 scheduled calendar hours in 2026"* -> Literally fixes unweighted district means over 6 active stations, strict `> 200.0`, and fixed denominator `8,760` hours.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 3.1): *"Whenever an analyzer's true span response error relative to the actual delivered span-gas concentration exceeds +/- 10.0%, the preceding 72-hour unverified sampling bracket is invalidated. Official physical cylinder custody at each station is governed by the field service work-order installation and removal log."* -> Literally requires evaluating error against true delivered bottle concentration (not nominal `400.0` `span_err_pct`) using `field_service_work_orders_2024_2026.ndjson` for cylinder custody. *(Minor boundary note: `automated_zero_span_checks_2024_2026.csv` ends on `2026-12-29T23:00:00Z`, leaving the final 48 hours of 2026 without a closing span check.)*
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 2, Sec. 3.2): *"On days when daily MDA8 ozone is missing, no automated alert is issued and the SCADA rolling baseline state carries forward unchanged"* and *"applying the proposed 2027 watchdog threshold across the full active-station daily MDA8 O3 record from station commissioning through 2026-12-31 and pricing the resulting 2026 regional field-depot workload"* (plus rules a-f) -> Literally fixes sequential replay from station commissioning through `2026-12-31` at `1.98` SD with 2026-only cost pricing under exact 2-van FIFO rules.
   - `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sec. 2, Sec. 3.3): *"Lab-voided gravimetric filter cassettes ... are excluded from valid particulate compliance calculations"* and *"certified on the EU daily 24-hour statutory basis (> 25.0 ug/m^3, in days/year) using the valid multi-year gravimetric cassette archive."* -> Literally excludes `VOID_*` cassettes and specifies daily 24-hour exceedance days estimated from the full valid 2024-2026 cassette archive rather than raw multi-day composite counts.
6. **One thing.** No single file, sentence, column, or pattern makes most of the prompt routine; the ten gates span three decoupled pillars with distinct analytical demands:
   - **Pillar 1 (NO2):** Turns on multi-table analysis: reconciling lagged SCADA cylinder IDs against work-order custody, estimating lot-specific bottle decay from ~1-in-4 FTIR reassays in `gas_cylinder_metrology_ledger_2024_2026.tsv`, and cross-referencing automated span checks against quarterly portable-reference audits to separate healthy analyzers on decayed gas from auto-recalibrated analyzers (notably, this split does *not* map to `Thermo 42i` vs `42iQ`).
   - **Pillar 2 (O3 Watchdog & Depots):** Turns on reverse-engineering the unstated SCADA rolling-baseline update law (including alert-day baseline freezing visible in historical episodes like `STN-ASK` in May 2024) and replaying it dynamically at `1.98` SD before following the stated 2-van FIFO depot queueing procedure.
   - **Pillar 3 (PM2.5):** Turns purely on statistical deconvolution from 2-7 day multi-day composite filter averages to daily 24-hour exceedance rates (`> 25.0 ug/m^3`), with no procedural hint in any file.

### Realism and dates

- **Dates and calendar alignment:** All document and metadata timestamps are consistent with a January 2027 FY2027 filing (`calibration_lab_technical_memo_2025.txt`: `2025-12-16`; manual Rev. 4: issued `2026-11-18` / revised `2026-12-09`; `station_master_registry_2026.json`: `2027-01-04`; `inspectorate_2027_filing_notice.eml`: `Tue, 05 Jan 2027 09:14:37 +0000` [valid Tuesday]; `field_ops_handoff_notes_2024_2026.txt`: `2027-01-08`; `station_shelter_hvac_telemetry_2024_2026.json`: `2027-01-09T14:38:22Z`). Decommissioned stations (`STN-BRY` `2025-07-31`, `STN-KVA` `2025-11-30`) consistently cease telemetry at `23:00Z` the day prior across hourly telemetry, meteorology, and O3 historian. No impossible future dates.
- **Substantive realism notes (non-leaking, logged for record):** Ambient O3 seasonality differs across administrative depots; depot round-trip travel times are calibrated operational figures; swap-order `as_found_span_pct` reflects verification at swap; minor 2024-2026 operational workflow quirks and year-boundary cassette endpoints were noted as non-leaking.

### REVIEW verdicts

- `calibration_lab_technical_memo_2025.txt` and `field_ops_handoff_notes_2024_2026.txt` (Sweep 1 & 4): **Harmless** - authentic operational memos that do not describe the dataset or name analytical moves.
- `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Sweep 4): **Harmless** - domain vocabulary carries statutory scope and operational rules only, with zero method/trap leaks.
- `prompt.txt` (Sweep 11): **Harmless** - Word report deliverable explicitly justified by Inspectorate accreditation determination format (`written_brief_pack`).

Reader verdict: PASS
