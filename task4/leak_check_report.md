# leak check, task4

**Verdict: REVIEW.** 14 files read, 47 golden figures and 5 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: boreal-timber, scaling, parcel, telemetry, laurentian-flood, prairie-wheat, municipal, ingest, coastal-delta, verticals, specfuse-v, shadow, downlink, post-fusion, cadastral, radiometry, tagger, occupancy, causal, standard, amalgamations, pre-fusion, timestamp, pinned, parquet

## 1 file names (REVIEW 1)
- **REVIEW** `alouette_fy27_release_charter.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 8)
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 16.0 appears: ...e (GeoFormer-v4): N = 1.8 billion parameters, D = 16.0 billion training satellite tokens. Proposed FY202...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 12.0 appears: ...posed FY2027 production scale (GeoFormer-v5): N = 12.0 billion parameters, D = 96.0 billion training sat...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 5.40 appears: ...gmentation error ceiling: - Prairie-Wheat : 5.40% - Laurentian-Flood : 6.20% - Boreal-Timber...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 96.0 appears: ...(GeoFormer-v5): N = 12.0 billion parameters, D = 96.0 billion training satellite tokens. FY2027 product...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 6.20 appears: ...Prairie-Wheat : 5.40% - Laurentian-Flood : 6.20% - Boreal-Timber : 7.50% - Coastal-Delta...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 7.50 appears: ...Laurentian-Flood : 6.20% - Boreal-Timber : 7.50% - Coastal-Delta : 6.85% A vertical qualif...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 6.85 appears: ...Boreal-Timber : 7.50% - Coastal-Delta : 6.85% A vertical qualifies for FY2027 rollout (DEPLOY...
- **REVIEW** `alouette_fy27_release_charter.txt`: golden figure 1.8 appears: ...ts Incumbent production scale (GeoFormer-v4): N = 1.8 billion parameters, D = 16.0 billion training sat...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `alouette_fy27_release_charter.txt`: 16 of 25 stump-paragraph terms appear (boreal-timber, parcel, laurentian-flood, prairie-wheat, municipal, ingest); read whether the document names the move
- **REVIEW** `pipeline_stage_audit_2026.html`: 13 of 25 stump-paragraph terms appear (parcel, telemetry, municipal, ingest, specfuse-v, shadow); read whether the document names the move

## 9 dates after the setting (REVIEW 1)
- **REVIEW** `alouette_fy27_release_charter.txt`: 2 ISO dates after 2026-12-08, e.g. 2027-04-01, 2028-03-31

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
- **INFO** `-`: 3 file categories: document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 11 prompt gate (clean)

## Solver's-eye read (Pass 2 isolated leak-reader on target.zip MD5 598f005d7887163095a860be3310c636, prompt.txt MD5 a8f1d13b6d6b9b9a7a8e483865964bc3)

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation method (unseen-parcel deconvolution, causal identification/IV or post-treatment mediator avoidance, latent-truth multi-rater de-biasing, or scaling-law functional form) is announced in any shipped file. Only operational scope, archive windows, qualification/combination formulas, target populations, and ETL record-handling hygiene are stated in `alouette_fy27_release_charter.txt`.
2. **Candidates already ranked.** none
3. **A helper-only artifact.** none
4. **An answer leak.** none
5. **A filed sentence read literally.** Governance passages in `alouette_fy27_release_charter.txt` Sections 2.1, 2.2, 3.1-3.3, and 4.1-4.2 literally fix binary DEPLOY/HOLD qualification (`U_{90,m} <= ceiling_m`), multiplicative forecast and log-normal `U_{90,m}` (`z_90 = 1.28155`) at full precision, unseen-parcel / shadow-cohort / 12B-vs-1.8B true-error estimands, and latest-timestamp deduplication / `ABORTED_CLOUD` / MGRS / 14 municipal amalgamations.
6. **One thing.** none -- no single file, sentence, column, or pattern makes the ask routine; all three components require substantive statistical, causal, or latent-class scaling analysis.

### Realism and dates

Clean across as-of date (`2026-12-08`), archive windows (`2024-04` to `2026-11`), timestamp causality (`ingest_timestamp >= pass_date`, `downlink_utc` inside FPGA window, `telemetry_write_utc` +14-47 min, `pull_timestamp > telemetry_write_utc`), chronologically staggered QA anchors (`2025-07-28` through `2026-10-24`), and station-local weekday-only XML maintenance logs (`2025-04-08` to `2026-11-25`).

### REVIEW verdicts

- **REVIEW 1 (`alouette_fy27_release_charter.txt` text file):** `harmless` (signed Model Release Engineering Standard `ALOUETTE-REL-2027-01`, not a data description).
- **REVIEW 2-5 (`1.8`, `16.0`, `12.0`, `96.0`):** `harmless` (incumbent GeoFormer-v4 and proposed GeoFormer-v5 scale parameters).
- **REVIEW 6-9 (`5.40`, `6.20`, `7.50`, `6.85`):** `harmless` (contracted FY2027 vertical SLA ceilings).
- **REVIEW 10 (`alouette_fy27_release_charter.txt` domain terms):** `harmless` (standard EO nouns and record-hygiene rules; no analytical move named).
- **REVIEW 11 (`pipeline_stage_audit_2026.html` domain terms):** `harmless` (authentic internal engineering staging bulletin recording feed lineage and Stage A/B/C order; no method named).
- **REVIEW 12 (`2027-04-01`, `2028-03-31`):** `harmless` (prospective FY2027 production horizon defined as of `2026-12-08`).

**OVERALL_VERDICT: CLEAN**
