# leak check, task6

**Verdict: REVIEW.** 12 files read, 80 golden figures and 15 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, assays, dolomite, gravel, sampling, feldspar, apatite, olivine, tariff, spears, controller, variance, density, per-stream, specification, golden, spells, batches, exceedance, powder, holdout, quartz, concentrate, result, rigorous

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `pohjola_2026_tariff_specification.pdf`: 15 of 25 stump-paragraph terms appear (dolomite, gravel, sampling, feldspar, apatite, olivine); read whether the document names the move
- **REVIEW** `tampere_operations_committee_note_oct2025.docx`: 4 of 25 stump-paragraph terms appear (assays, sampling, tariff, controller); read whether the document names the move

## 6 ranking artifacts (REVIEW 4, INFO 4)
- **REVIEW** `controller_cache_config_history_2023_2025.csv`: names 6 of 15 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `kiln_discharge_batches_2023_2025.csv`: names 6 of 15 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `lot_impurity_assays_2023_2025.csv`: names 6 of 15 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `pohjola_2026_tariff_specification.pdf`: names 7 of 15 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `controller_fallback_spells_2023_2025.csv`: names 6 of 15 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `operating_schedule_2026.csv`: names 6 of 15 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `quarry_2026_bench_assays.csv`: names 6 of 15 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `silo_discharge_quality_2023_2025.csv`: names 6 of 15 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `pohjola_2026_tariff_specification.pdf`: names 5 column(s) of the data files verbatim (batch_id, cache_ttl_hours, discharge_day_id, lot_id, spell_id): confirm it is the organisation's own record and not a note written for the analyst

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

**Verdict: CLEAN** (foreground Solver's-eye read across `prompt.txt` and all 12 files in `target/`; `prompt.txt` `d9f044648f9472d54a4252212cd34f3e`, `target.zip` `b069fef58b6e92ca647514e2176d5f5c`).

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation, variance-component deconvolution, left-truncated renewal likelihood, or vertical density-stratum receptor method is announced anywhere in `prompt.txt` or the 12 shipped files. Only factual operational provenance, archive conformance keys, ratified schedule selection, WHAT definitions/units, tariff weights, boundary cuts, and chronological 2025 verification requirements appear in `pohjola_2026_tariff_specification.pdf` (Sections 1.1 to 3.2) and `tampere_operations_committee_note_oct2025.docx` (Sections 1 to 3).
2. **Candidates already ranked.** none.
3. **A helper-only artifact.** none. All 12 files serve ordinary industrial manufacturing, laboratory, process-control, geology, governance, and logistics roles at Pohjola Massatutkimus Oy (tariff specification, committee note, barge-lot assays, field sampling logs, fallback spells, controller cache config history, daily silo discharge, kiln discharge batches, 2026 operating schedule, 2026 quarry bench core assays, VR rail freight tariff index, and Tampere/Turku electricity and coastal bunker ledger).
4. **An answer leak.** none.
5. **A filed sentence read literally.** Sections 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, and 3.1 of `pohjola_2026_tariff_specification.pdf` literally fix single primary-key deduplication (`lot_id`, `spell_id`, `discharge_day_id`, `batch_id`), `RATIFIED (2025-10-14)` schedule filtering excluding `PRELIMINARY (2025-08-29)`, true 64-tonne barge-lot impurity grade strictly above 14.0 (32,000 standard 2-kg spear equivalents) per 1,000 lots for R1, expected 2026 stale-certificate fallback hours per 1,000 active inline analyzer operating hours (4 parallel analyzers per stream) past `cache_ttl_hours` for R2, annualized full-year 2026 chute off-grade discharge rate per 1,000 kt under `quarry_2026_bench_assays.csv` for R3, unrounded `E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g` against EUR 12.0, 18.0, and 24.0/kt dial cuts excluding rail freight and power/bunker logs, and chronological 2023-2024 trained / 2025 evaluated verification.
6. **One thing.** none. Every step requires independent statistical distribution modeling rather than reading a field, applying a stated formula, or catching a single planted defect; no secondary operational column (`probe_spears`, `cache_ttl_hours`, `batch_density_kg_m3`) is flagged as a modeling hint, and `probe_spears` exhibits zero mean slope (`|t| <= 0.73`), 2026 quarry bench cores preserve 1D marginals identically, and daily bulk silo regressions yield plausible `R^2 = 0.56 to 0.67`.

### Realism and dates

All 12 file modification timestamps sit on distinct Finnish business days between `2025-10-06` and `2025-10-16` (`Europe/Helsinki`, ahead of the `2025-10-20` setting), skipping weekends. Historical operational archives span `2023-01-01` through `2025-09-30` (`1,004` calendar days including leap day `2024-02-29`). `field_sampling_logs_2023_2025.csv` includes realistic Layer-1 mess (UTF-8 BOM, 15,171 raw Finnish `DD.MM.YYYY` dates, trailing whitespace on `rig_code`, 260 duplicate rows), `controller_cache_config_history_2023_2025.csv` has natural non-uniform window widths (`176.8 to 224.8` calendar hours) summing to exact `96,384.0` analyzer-hours/stream, `silo_discharge_quality_2023_2025.csv` uses unit-matched `chute_offgrade_per_1000kt`, and `tampere_turku_energy_and_barge_costs_2023_2025.xlsx` has populated numeric power totals. Container metadata passes `audit_containers.py` with `0 FAIL, 0 WARN`.

### REVIEW verdicts

1. `pohjola_2026_tariff_specification.pdf` (design-note vocabulary sweep, 15/25 terms): **harmless** (governing tariff specification naming the six mineral streams and operational archive terms; names zero statistical methods or analytical moves).
2. `tampere_operations_committee_note_oct2025.docx` (design-note vocabulary sweep, 4/25 terms): **harmless** (operations committee minutes referring to assays, sampling logs, tariff, and controllers; names zero analytical moves).
3. `controller_cache_config_history_2023_2025.csv` (ranking artifacts sweep): **harmless** (raw contiguous UTC configuration history sorted chronologically per stream; contains no scores, rankings, or surcharge dials).
4. `kiln_discharge_batches_2023_2025.csv` (ranking artifacts sweep): **harmless** (54,768-row raw kiln telemetry export sorted chronologically per stream; contains no scores or rankings).
5. `lot_impurity_assays_2023_2025.csv` (ranking artifacts sweep): **harmless** (54,420-row raw laboratory assay archive sorted chronologically per stream; contains no scores or dials).
6. `pohjola_2026_tariff_specification.pdf` (ranking artifacts sweep): **harmless** (lists the six stream names in Section 1.1 and uniform dial boundary table in Section 1.3 separately; assigns no stream to any dial).
7. `pohjola_2026_tariff_specification.pdf` (describing content sweep, 5 column names `batch_id, cache_ttl_hours, discharge_day_id, lot_id, spell_id`): **harmless** (organisation's formal tariff specification citing primary deduplication record identifiers in Section 1.2 and the ratified controller parameter `cache_ttl_hours` in Section 2.2; does not cite `probe_spears` or describe analytical steps).
