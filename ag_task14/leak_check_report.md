# leak check, ag_task14

**Verdict: REVIEW.** 11 files read, 44 golden figures and 6 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, result, schedule, adf-flex-, section, golden, hurried, dropping, self-confirming, independent, unlock, structural, energized, consensus, substation, nonlinear, opposite-signed, curvature, residential, rigorous, reflex, conformed, staging, modeling, optimal

## 1 file names (REVIEW 1)
- **REVIEW** `aotearoa_der_conformation_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_adf_flex_2028.pdf`: 7 of 25 stump-paragraph terms appear (schedule, adf-flex-, section, unlock, energized, substation); read whether the document names the move

## 8 column names (REVIEW 3)
- **REVIEW** `adms_feeder_headroom_2025_2027.csv`: columns a generator names and an organisation does not: air_temp_c
- **REVIEW** `inverter_ota_calibration_log_2025_2027.csv`: columns a generator names and an organisation does not: device_id, air_temp_c
- **REVIEW** `transformer_dga_lab_samples_2027.csv`: columns a generator names and an organisation does not: oil_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 11 usable files (10 or more required)
- **INFO** `-`: 3 file categories: code, document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2, 2026-12-13)

**Verdict: NO LEAK**

Isolated read of scratch copy (`prompt.txt`, `target/`, `zip_mtimes.txt`, `schedule_adf_flex_2028.pdf`, workbooks, and all 7 CSVs; zero access to `DESIGN_NOTE.md`, `submission.md`, `golden/`, or `generator/`):

1. **Method or step announced**: none. Only operational staging hygiene is stated in `schedule_adf_flex_2028.pdf` Section 1.2; zero estimation methods, statistical models, latent-class algorithms, confounding hints, or drift functional forms are announced.
2. **Candidates already ranked**: none.
3. **Helper-only artifact**: none. `aotearoa_der_conformation_etl.py` (1,715 lines) performs strictly in-fiction staging (Pacific/Auckland NZDT/NZST UTC alignment, poll-jitter snapping, 16-bit sequence rollover unwrapping, unit scaling, `BENCH_DIAG` quarantine, max-sequence deduplication) with zero analytical modeling, thresholds, tariffs, or rankings.
4. **Answer leak**: none.
5. **Commercial terms read literally**: Sections 2.1, 2.2, 2.3, 3.1, and 3.2 pin settlement payoffs, valuation equations, zero-reset boundary condition, and the NZD 1,400 thousand capital ceiling cleanly without prescribing any statistical estimator.
6. **Realism and dates**: All 11 `zip_mtimes.txt` entries are Mon-Fri NZ business hours (`2028-03-02` through `2028-03-13`, `08:12` to `16:40` NZDT) prior to `15 March 2028`, with all three distractors interleaved (`Mar 03`, `Mar 07`, `Mar 09`). `BENCH_DIAG` rows are interleaved with varied payloads across all 5 operational CSVs; mess masks occur at irregular intervals; `inverter_ota_calibration_log_2025_2027.csv` has pre-2024 install vintages (`2019-Q1` to `2023-Q2`), unique residential devices, physically consistent repeat visits across all 1,200 C&I gateways, balanced technician assignments, and strictly monotonic UTC timestamps.
7. **REVIEW verdicts**: All five mechanical REVIEW items (`aotearoa_der_conformation_etl.py`, `schedule_adf_flex_2028.pdf` vocabulary, and `air_temp_c` / `device_id` / `oil_temp_c` columns) confirmed **harmless / NO LEAK**.
