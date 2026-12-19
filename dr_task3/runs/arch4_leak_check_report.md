# leak check, dr_task3

**Verdict: REVIEW.** 12 files read, 22 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: fork-join, physical, missed, shortcut, union-find, pooled, independent, facilities, paired, streams, operational, campaigns, result, switching, statistical, material-specification, coupled, conflict, custody, plug-in, per-bench, beta-binomial, blackout, analytical, distinct

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `fy2028_staffing_committee_memo.pdf`: 8 of 25 stump-paragraph terms appear (physical, independent, facilities, streams, campaigns, switching); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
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

### Questions 1 to 6

1. **A method or step announced.** No file names a statistical, linkage, changepoint, or simulation algorithm; the governing documents state only the business population, grouping, recency basis, evaluation window, dispatch mechanics, and decision thresholds:
   - `fy2028_staffing_committee_memo.pdf` (p. 1): defines active physical testing facilities (excluding retired/closed sites and consolidating corporate headquarters PO-box billing shells to their operating physical facility), closing June 30, 2027 ISO 2859-1 streak basis and current incoming supplier quality basis, interior business days 6 through 57 inclusive evaluation window, and quarterly integer supplemental block commitment rules (`0`, `1`, or `2` blocks).
   - `contractor_framework_agreement.docx` (Sec. 2): defines paired cross-certified floating technician allocation in proportion to pending bench backlog and non-preemptive `EMERGENCY_EXPEDITE` front-of-queue dispatch priority.
   - `rig_calibration_blackouts.xml` (`<capacity_impact_rule>`): states scheduled dedicated bench and paired floater availability drops during NIST rig calibration outage windows.
   - `iso2859_protocol_schedule.xml` (`<switching_rules>`): states standard ISO 2859-1 / ANSI Z1.4 switching rules (`10` clean Normal -> Reduced; `1` fail Reduced -> Normal; `2`-of-`5` fail Normal -> Tightened; `5` clean Tightened -> Normal) and `3` scheduled lots per stream per quarter.

2. **Candidates already ranked.** `none` (no file ranks, scores, or recommends quarterly block counts in `{0, 1, 2}` or reports projected workloads or SLA capacities).

3. **A helper-only artifact.** `none` (all 12 files represent authentic cooperative documents, schedules, or system extracts).

4. **An answer leak.** `none` (no graded count, workload, Tightened share, SLA capacity, benchmark turnaround, or block commitment appears in any shipped file; nominal shift-hours `1,512`/`2,016` and stress load `8,600` are contractual/scenario inputs).

5. **A filed sentence read literally.**
   - `fy2028_staffing_committee_memo.pdf` (p. 1) active physical facility scope -> drops `RETIRED_CLOSED`, consolidates PO-box billing shells and duplicate LIMS/CRM rows to one physical facility each while keeping distinct regional yards separate, and multiplies reconciled active sites per sector by `fy2028_contract_pipeline.xlsx` (`Sector Cadence`).
   - `fy2028_staffing_committee_memo.pdf` (p. 1) ISO 2859-1 quality sampling basis -> filters `qa_lot_inspections.csv` to `ACTIVE` streams, initializes FY2028 from each stream's closing June 30, 2027 streak state, propagates 3 lots/quarter under current incoming supplier defect quality as of close, and weights by `fy2028_contract_pipeline.xlsx` (`Discipline Mix`).
   - `fy2028_staffing_committee_memo.pdf` (p. 1) turnaround standard & benchmark -> evaluates complete-campaign turnaround strictly on interior arrivals (business days 6 through 57 inclusive) incorporating `technician_cross_cert_roster.csv`, proportional-backlog floaters, non-preemptive `EMERGENCY_EXPEDITE` priority, and `rig_calibration_blackouts.xml` for both permanent baseline SLA capacity (at 5.0-day P90) and FY28-Q3 stress turnaround at `8,600` direct bench-hours.
   - `fy2028_staffing_committee_memo.pdf` (p. 1) supplemental block rule -> compares each quarter's `(projected direct workload - permanent baseline SLA capacity)` against `0` and one supplemental block's incremental SLA capacity yield to assign `0`, `1`, or `2` blocks per quarter and sum across Q1 to Q4.

6. **One thing.** `none`. No single file, sentence, column, or planted pattern makes the prompt routine: active facility reconciliation requires multi-attribute linkage across `hub_registry_extracts.csv` and `chain_of_custody_manifests.tsv`; inspection effort requires closing-streak reconstruction and current-quality propagation across 54,429 lot rows in `qa_lot_inspections.csv`; and SLA capacity requires empirical multi-bench Fork-Join characterization across 30,089 queue rows coupled with floaters, expedites, and NIST blackouts.

### Realism and dates

- Cut-off dates (`<= 2027-06-30`) and Mountain Time DST offsets (`-06:00` MDT / `-07:00` MST) are consistent across all 12 files; Monday `"weekend drop box transfer"` notes align with calendars; `hub_registry_extracts.csv` maintains `opened_date < last_extract_date` and pre-migration `CRM_2024_MIG` dates; `qa_lot_inspections.csv` ambient temperatures vary organically (`20.6 C` to `22.3 C`); `bench_queue_events.csv` `FY27-Q4` open carryover rows properly leave completion/report/turnaround blank as of June 30, 2027 close; and both distractors (`archived_cert_renewals.csv` and `safety_training_completions.ndjson`) maintain realistic ~24-month and ~12-month recertification intervals.

### REVIEW verdicts

- `REVIEW 1` (`fy2028_staffing_committee_memo.pdf`): `harmless` (every overlapping term appears strictly as standard cooperative, ISO 2859-1, or contractual budget language: `physical` and `facilities` define the operating-site billing unit, `campaigns` denotes scheduled test orders, `streams` and `switching` name standard ISO 2859-1 inspection streams and switching rules, and `independently` specifies quarter-by-quarter budget evaluation rather than any analytical method or move).
