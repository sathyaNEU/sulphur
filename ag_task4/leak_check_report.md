# leak check, ag_task4

**Verdict: REVIEW.** 12 files read, 53 golden figures and 7 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, municipal, bulk-water, rigorous, structural, parcel, independent, golden, disjoint, hurried, curtailment, feedback, avoided, permanent, archives, vlmura, orthogonality, direct, commercial, relief, optimal, econometric, bridge, result, reflex

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `vlmura_operations_context_log.pdf`: 4 of 25 stump-paragraph terms appear (municipal, curtailment, vlmura, direct); read whether the document names the move
- **REVIEW** `vlmura_water_security_surcharge_charter.pdf`: 9 of 25 stump-paragraph terms appear (municipal, bulk-water, parcel, curtailment, avoided, permanent); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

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

Isolated cold `leak-reader` (Pass 2, reading only a scratch copy of `prompt.txt` and the 12 unpacked `target.zip` files) reported:

1. **Method or step announced:** None. No econometric estimator or analytical identification move is named in `prompt.txt` or any shipped file. `vlmura_water_security_surcharge_charter.pdf` defines only the statutory welfare formula, operational estimands, covariate conditioning, population weights, legacy `CZK/1000m3` unit definition, and 1-to-1 parcel ID linkage.
2. **Candidates already ranked:** None. All eight statutory tiers (`CZK 5` to `CZK 40/m3`) appear only in ascending numerical order.
3. **Helper-only artifact:** None with leaks (`vlmura_tariff_engineering_parameters.json` provides a machine-readable copy of Table 1 statutory constants; `vlmura_operations_context_log.pdf` is a clean 1-page utility operations bulletin with zero schema roadmap or row counts).
4. **Answer leak:** None. Zero empirical parameter estimates, welfare values, or winning surcharge tiers appear anywhere in the pack.
5. **Filed sentences read literally:** Charter Sections 1.1-1.2, 2.1, 3.1, and 4.1 pin the deterministic welfare formula `W(tau)`, positive sign conventions, class/district weights, and target estimands without prescribing econometric methods.
6. **One thing:** None. Each of the three empirical pillars turns on substantive causal or time-series econometric identification rather than reading a single field or procedure.

### REVIEW verdicts (cold leak-reader Pass 2)

- `REVIEW vlmura_operations_context_log.pdf`: **harmless** (four ordinary authority/operations terms: `vlmura`, `municipal`, `curtailment` in winter reservoir readiness, and `direct` inside `Directorate`; zero method or schema hints).
- `REVIEW vlmura_water_security_surcharge_charter.pdf`: **harmless** (flagged domain nouns `municipal`, `bulk-water`, `parcel`, `curtailment`, `avoided`, `permanent` occur solely in statutory objective and estimand definitions without naming any econometric estimator or identification move).

### Post-Pass-2 realism polish resolved before READY

All four non-numeric realism defects noted by the cold `leak-reader` were resolved in `pack.py` and `metadata.py` with zero change to any modeled numeric array, `prompt.txt`, `submission.md`, or `golden/` figures:
- JSON internal `as_of` fields set to `"2025-12-31"` (exact data cutoff, strictly before every January 2026 ZIP mtime).
- All 12 `FILE_STAMPS` and `metadata.json` `pull_date` entries moved to realistic weekdays (`2026-01-02` through `2026-01-09`, `<= 2026-01-12`); Operations Bulletin dated Friday `2 January 2026`.
- Charter Table 1 dimensional typo corrected from `"Per CZK million squared"` to `"Per CZK million ((CZK million)^-1)"`, and Charter layout tightened cleanly onto 1 cohesive page (zero orphan Page 2).
- `vltava_service_block_directory.json` `pressure_zone_elevation_m` calibrated to authentic Central Bohemia district elevations (e.g., `STC-ME` ~168 m, `PRG-07` ~192 m, `STC-PB` ~488 m).

**Final leak verdict:** `CLEAR` (0 LEAK, both Sweep-4 REVIEW items confirmed harmless, 4 non-numeric realism items closed).
