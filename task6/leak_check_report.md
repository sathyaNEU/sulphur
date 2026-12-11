# leak check, task6

**Verdict: REVIEW.** 13 files read, 87 golden figures and 4 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, golden, pooled, reflex, rigorous, held-out, over-correction, dropping, yields, result, one-fact, per-cycle, verification, outreach, anchoring, calibrated, cutoff, generous, archive, direct, interval, per-rig, national, composite, single

## 3 answer figures in the pack (REVIEW 3)
- **REVIEW** `board_reliability_review_minutes_dec2026.docx`: candidate 'Standard TPI' sits beside decision vocabulary: ...lier DRAFT_2026 working draft in network_calibration_plan_2027.xlsx. Under Edition 3.1 of Standard TPI-RM-2027, the 2027 regional reliability triage identifies the top three networks clearing...
- **REVIEW** `nz_industrial_power_tariffs_2024_2026.csv`: golden figure 182.59 appears: ..._220KV TPI-PWR-420192,TRG-05,North Island,2024-05,182.59,24.54,NI_GRID_220KV TPI-PWR-420195,DUD-06,South I...
- **REVIEW** `nz_industrial_power_tariffs_2024_2026.csv`: golden figure 192.70 appears: ..._220KV TPI-PWR-420712,HLZ-04,North Island,2026-07,192.70,26.49,NI_GRID_220KV TPI-PWR-420713,TRG-05,North I...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `TPI_RM_2027_Reliability_Measurement_Basis.pdf`: 4 of 25 stump-paragraph terms appear (verification, archive, national, composite); read whether the document names the move
- **REVIEW** `board_reliability_review_minutes_dec2026.docx`: 4 of 25 stump-paragraph terms appear (verification, outreach, archive, national); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 describing content (REVIEW 1)
- **REVIEW** `TPI_RM_2027_Reliability_Measurement_Basis.pdf`: names 6 column(s) of the data files verbatim (assessment_id, cadence_operating_days_2027, module_id, obs_date, rig_id, telemetry_id): confirm it is the organisation's own record and not a note written for the analyst

## 12 client quality check (INFO 2)
- **INFO** `-`: 13 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Verdict: CLEAN** (isolated leak-reader pass on staged scratch copy of `prompt.txt` and all 13 `target/` files; `prompt.txt` `f1cda054d8b464189249eec2d25c9728`, `target.zip` `4430360074d59a198f3104004d605740`).

### Questions 1 to 6

1. **A method or step announced.** None. No analytical or statistical estimation method is announced anywhere in the pack (nothing mentions anchoring/starting-point bias or `opening_reference_nzd_k`/`protocol_form_code` for R1; nothing mentions common daily process shocks or stochastic drift decomposition for R2; nothing mentions non-ignorable missingness/MNAR, selection modeling, `baseline_risk_index`, or `outreach_tier`/`scheduled_retry_rounds` for R3). Only legitimate governance, archive-conformance, estimand-scope, and 2026 chronological validation rules appear in `TPI_RM_2027_Reliability_Measurement_Basis.pdf` (Sections 1.2 and 4.1) and `board_reliability_review_minutes_dec2026.docx` (Section 4).
2. **Candidates already ranked.** None. All network tables list the seven networks in fixed station-ID order (`AKL-01` through `NPE-07`) with input parameters or depot metadata only; no file scores or ranks networks on expected quality-failure loss.
3. **A helper-only artifact.** None. Every file serves an organisational purpose (measurement basis, Board minutes, 2027 calibration plan, legacy depot-code crosswalk, operational field/telemetry/commissioning/outreach extracts, and depot power-tariff, spare-freight, and service-van overhead records). No README, data dictionary, or solver guide ships.
4. **An answer leak.** None. No document singles out any network as high-loss, clearing the screen, or runner-up, and no output figure appears in text or stands out in any table.
5. **A filed sentence read literally.** All governing scope, archive-conformance, unrounded `L_g = 1.00 * R1_g + 0.70 * R2_g + 0.65 * R3_g` formula, NZD 340.0 thousand screen, Top-3 Priority Intervention plus fourth-ranked runner-up rule, component estimand definitions (Sections 3.1 to 3.3), and 2024 to 2025 trained / 2026 scored verification rule (Section 4.1) read cleanly and unambiguously.
6. **One thing.** None. Each component turns on separate substantive statistical modeling rather than reading a field or following a stated recipe.

### Realism and dates

No disqualifying realism tells or date defects found. Document chronology lands on valid business days (Committee meeting 14 Dec 2026, minutes issued 15 Dec 2026, TPI-RM-2027 Ed. 3.1 issued 16 Dec 2026 effective 1 Jan 2027, archives closed 31 Dec 2026). Data dates stay within 2024 to 2026 and match New Zealand conventions (starting 3 Jan 2024 after NZ Jan 1 to 2 statutory holidays, skipping weekends, ending 29 Dec 2026; Southern Hemisphere `air_celsius` and winter-peak power tariffs; authentic NZ industrial depots and staff names).

### REVIEW verdicts

- `board_reliability_review_minutes_dec2026.docx` (mentions Standard `TPI-RM-2027` beside triage language): **harmless** - records Board ratification of `APPROVED_2027` over `DRAFT_2026` and restates the triage rule without naming any method, candidate, or figure.
- `board_reliability_review_minutes_dec2026.docx` (four operational words: `verification`, `outreach`, `archive`, `national`): **harmless** - executive title, 31 Dec 2026 archive freeze, and Commissioning Assurance extract names; discloses no statistical mechanism or answer.
- `TPI_RM_2027_Reliability_Measurement_Basis.pdf` (four operational words: `verification`, `archive`, `national`, `composite`): **harmless** - standard executive title, archive cutoff, backtest terminology, and additive loss label.
- `TPI_RM_2027_Reliability_Measurement_Basis.pdf` (six schema identifiers: `assessment_id`, `cadence_operating_days_2027`, `module_id`, `obs_date`, `rig_id`, `telemetry_id`): **harmless** - internal archive-conformance standard naming primary deduplication keys (Section 1.2) and the ratified planning column (Section 3.2); zero analytical signal columns are named.
- `nz_industrial_power_tariffs_2024_2026.csv` (`TPI-PWR-420712` = `192.70` and `TPI-PWR-420192` = `182.59`): **harmless** - ordinary NZ monthly industrial electricity tariffs (NZD/MWh) consistent with peer North Island rows; purely incidental numeric collisions.
