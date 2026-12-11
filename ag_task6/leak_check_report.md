# leak check, ag_task6

**Verdict: REVIEW.** 15 files read, 63 golden figures and 13 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: verd-fab, stjo-log, nams-for, pooled, dropped, causal, capital, competitor, cutoff, evidence, clusters, stei-agr, intensity, orda-met, catchment, recipient-only, cannibalization, wrongly, hurried, quarterly, establishment, step-by-step, unfinished, crosswalk, eligible

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `TREB_Program_Data_Operations_Guide_2026.pdf`: 13 of 25 stump-paragraph terms appear (verd-fab, stjo-log, nams-for, capital, clusters, stei-agr); read whether the document names the move
- **REVIEW** `TREB_Regional_Renewal_Policy_2027.pdf`: 5 of 25 stump-paragraph terms appear (causal, catchment, quarterly, establishment, eligible); read whether the document names the move

## 6 ranking artifacts (REVIEW 1, INFO 3)
- **REVIEW** `cluster_renewal_proposals_2027.xlsx`: names 12 of 13 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `cluster_code_crosswalk.csv`: names 12 of 13 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `cluster_firm_register_2027.xlsx`: names 12 of 13 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `historical_cluster_program_summary_2024_2026.xlsx`: names 12 of 13 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 13 task metadata (REVIEW 2)
- **REVIEW** `metadata.json`: files[11].description shares the design note's stump vocabulary (capital, intensity, quarterly): say what the task decides, not how
- **REVIEW** `metadata.json`: files[12].description shares the design note's stump vocabulary (capital, clusters, intensity, eligible): say what the task decides, not how

## 1 file names (clean)

## 2 author vocabulary (clean)

## 3 answer figures in the pack (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 8 column names (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)


## Solver's-eye read

**Verdict: CLEAR** (Pass 2; all 15 shipped files inspected).

### Questions 1 to 6

1. **A method or step announced.** No econometric estimator, bias warning, or analytical recipe is announced. Only governance scope, estimand definitions, and ETL deduplication are stated:
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1: "As of 31 December 2026, each active regional enterprise cluster proposed for 2027 continuation (PROPOSED_2027) is classified independently for calendar year 2027 (1 January through 31 December 2027) on its Total Projected 2027 Net Causal Regional Value-Added in NOK millions per year. Superseded 2026 preliminary drafts (DRAFT_2026) are excluded from the review."
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.3 (estimand definition only): "equal to twelve times expected monthly net catchment value-added per supported establishment (accounting for both supported establishment value-added gains and any indirect value-added changes at competing establishments within the same local catchment) multiplied by the cluster's planned 2027 voucher count (in NOK millions per year)."
   - `TREB_Program_Data_Operations_Guide_2026.pdf` Sec 1.2 (data hygiene only): "Nightly replication feeds occasionally replay exact duplicate records sharing identical primary observation identifiers; analytical datasets retain one record per unique primary identifier."
2. **Candidates already ranked (Gate G).** None. `cluster_renewal_proposals_2027.xlsx` and `cluster_firm_register_2027.xlsx` list clusters in district-ID order (`TRB-2027-01` to `06` / `MIX-2027-01` to `06`) with administrative inputs and thresholds only; `historical_cluster_program_summary_2024_2026.xlsx` is sorted alphabetically by `cluster_code` with three raw descriptive monitoring metrics and no composite score or renewal call.
3. **A helper-only artifact.** None. Every file serves an institutional TREB purpose (2 governance/ops PDFs, 10 program archives/registers/monitoring tables, and 3 unlabelled administrative distractors).
4. **An answer leak.** None. No projected 2027 causal lifts, component totals, threshold margins, or cluster renewal calls appear in any file.
5. **A filed sentence read literally.**
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1: "Superseded 2026 preliminary drafts (DRAFT_2026) are excluded from the review. A cluster is designated Full Renewal if and only if its projected 2027 Total Net Causal Regional Value-Added is at least NOK 44.00 million per year (inclusive); Transition Support if it is at least NOK 28.00 million per year (inclusive) and strictly below NOK 44.00 million per year; and Sunset if it is strictly below NOK 28.00 million per year." Literally restricts the graded set to the 6 `PROPOSED_2027` clusters and fixes inclusive threshold cutoffs (`>= 44.00`, `[28.00, 44.00)`, `< 28.00`).
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.1 to 2.3: Literally pins the accounting identity, annualization (`4x` quarterly stabilization credit summed across the 584 firms in `stabilization_eligibility_2027.xlsx`; `12x` monthly net catchment voucher VA times planned 2027 voucher count), and `kNOK / 1,000` conversion into NOK M/yr.
   - `TREB_Program_Data_Operations_Guide_2026.pdf` Sec 1.2: "analytical datasets retain one record per unique primary identifier." Literally pins exact deduplication by `grant_obs_id`, `panel_obs_id`, and `sales_obs_id`.
6. **One thing, and realism.** None: no single file, field, code, or planted pattern collapses the task. All three components require causal/statistical analysis on large shuffled panels (24k grant rows with tier-varying lottery probabilities mapped to 2027 size mixes; 100k stabilization rows around a sharp `-0.07` dip rule with capital-intensity heterogeneity mapped to 584 applicants; 17k monthly voucher rows across recipients, paired same-catchment competitors, and external controls under staggered 2025-2026 rollout and varying local market share). Only the final three-tier classification follows mechanically from summing the three estimates.

### Realism and dates

No dates exceed the `31 December 2026` evaluation setting, all large panels are shuffled (no artificial sorting), and all 5 `.xlsx` workbooks contain clean raw values. Minor non-leak realism notes recorded during review (VA-per-FTE scale on large firms, 30 December 2026 guide date, Trondheim trade-fair airfare rows, `EXTERNAL_CONTROL` vs `DISTANT_CONTROL` naming note, fixed 43,200-min February month on distractor tower file).

### REVIEW verdicts

- `TREB_Program_Data_Operations_Guide_2026.pdf` (design-note vocabulary): **harmless** - matched terms are institutional cluster codes, eligibility mechanics, and column descriptions in an internal data-operations guide; no causal estimator, bias warning, or analytical shortcut is named.
- `TREB_Regional_Renewal_Policy_2027.pdf` (design-note vocabulary): **harmless** - matched terms define TREB's 2027 evaluation estimands, accounting identity, scope exclusions, and decision thresholds without telling the analyst how to estimate any causal effect.
- `cluster_renewal_proposals_2027.xlsx` (ranking artifact): **harmless** - lists administrative 2027 proposal counts, thresholds, and local market share in district-ID order (`TRB-2027-01` to `06`); contains no value-added projections, composite scores, rankings, or renewal calls.
- `metadata.json` `files[11].description` (`stabilization_credit_quarterly_panel_2024_2026.csv`): **harmless** - factual catalog summary of the table's time span (`2024-Q1` to `2026-Q2`), enterprise count (`10,000`), and recorded columns; does not indicate how to model or adjust the data.
- `metadata.json` `files[12].description` (`stabilization_eligibility_2027.xlsx`): **harmless** - factual catalog summary listing the workbook's five columns (`applicant_id`, `cluster_code`, `municipality`, `nace_division`, `capital_intensity_index`); reveals no method or result.

## Solver's-eye read

**Verdict: CLEAR** (Pass 2; all 15 shipped files inspected).

### Questions 1 to 6

1. **A method or step announced.** No econometric estimator, bias warning, or analytical recipe is announced. Only governance scope, estimand definitions, and ETL deduplication are stated:
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1: "As of 31 December 2026, each active regional enterprise cluster proposed for 2027 continuation (PROPOSED_2027) is classified independently for calendar year 2027 (1 January through 31 December 2027) on its Total Projected 2027 Net Causal Regional Value-Added in NOK millions per year. Superseded 2026 preliminary drafts (DRAFT_2026) are excluded from the review."
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.3 (estimand definition only): "equal to twelve times expected monthly net catchment value-added per supported establishment (accounting for both supported establishment value-added gains and any indirect value-added changes at competing establishments within the same local catchment) multiplied by the cluster's planned 2027 voucher count (in NOK millions per year)."
   - `TREB_Program_Data_Operations_Guide_2026.pdf` Sec 1.2 (data hygiene only): "Nightly replication feeds occasionally replay exact duplicate records sharing identical primary observation identifiers; analytical datasets retain one record per unique primary identifier."
2. **Candidates already ranked (Gate G).** None. `cluster_renewal_proposals_2027.xlsx` and `cluster_firm_register_2027.xlsx` list clusters in district-ID order (`TRB-2027-01` to `06` / `MIX-2027-01` to `06`) with administrative inputs and thresholds only; `historical_cluster_program_summary_2024_2026.xlsx` is sorted alphabetically by `cluster_code` with three raw descriptive monitoring metrics and no composite score or renewal call.
3. **A helper-only artifact.** None. Every file serves an institutional TREB purpose (2 governance/ops PDFs, 10 program archives/registers/monitoring tables, and 3 unlabelled administrative distractors).
4. **An answer leak.** None. No projected 2027 causal lifts, component totals, threshold margins, or cluster renewal calls appear in any file.
5. **A filed sentence read literally.**
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 1.1: "Superseded 2026 preliminary drafts (DRAFT_2026) are excluded from the review. A cluster is designated Full Renewal if and only if its projected 2027 Total Net Causal Regional Value-Added is at least NOK 44.00 million per year (inclusive); Transition Support if it is at least NOK 28.00 million per year (inclusive) and strictly below NOK 44.00 million per year; and Sunset if it is strictly below NOK 28.00 million per year." Literally restricts the graded set to the 6 `PROPOSED_2027` clusters and fixes inclusive threshold cutoffs (`>= 44.00`, `[28.00, 44.00)`, `< 28.00`).
   - `TREB_Regional_Renewal_Policy_2027.pdf` Sec 2.1 to 2.3: Literally pins the accounting identity, annualization (`4x` quarterly stabilization credit summed across the 584 firms in `stabilization_eligibility_2027.xlsx`; `12x` monthly net catchment voucher VA times planned 2027 voucher count), and `kNOK / 1,000` conversion into NOK M/yr.
   - `TREB_Program_Data_Operations_Guide_2026.pdf` Sec 1.2: "analytical datasets retain one record per unique primary identifier." Literally pins exact deduplication by `grant_obs_id`, `panel_obs_id`, and `sales_obs_id`.
6. **One thing, and realism.** None: no single file, field, code, or planted pattern collapses the task. All three components require causal/statistical analysis on large shuffled panels (24k grant rows with tier-varying lottery probabilities mapped to 2027 size mixes; 100k stabilization rows around a sharp `-0.07` dip rule with capital-intensity heterogeneity mapped to 584 applicants; 17k monthly voucher rows across recipients, paired same-catchment competitors, and external controls under staggered 2025-2026 rollout and varying local market share). Only the final three-tier classification follows mechanically from summing the three estimates.

### Realism and dates

No dates exceed the `31 December 2026` evaluation setting, all large panels are shuffled (no artificial sorting), and all 5 `.xlsx` workbooks contain clean raw values. Minor non-leak realism notes recorded during review (VA-per-FTE scale on large firms, 30 December 2026 guide date, Trondheim trade-fair airfare rows, `EXTERNAL_CONTROL` vs `DISTANT_CONTROL` naming note, fixed 43,200-min February month on distractor tower file).

### REVIEW verdicts

- `TREB_Program_Data_Operations_Guide_2026.pdf` (design-note vocabulary): **harmless** - matched terms are institutional cluster codes, eligibility mechanics, and column descriptions in an internal data-operations guide; no causal estimator, bias warning, or analytical shortcut is named.
- `TREB_Regional_Renewal_Policy_2027.pdf` (design-note vocabulary): **harmless** - matched terms define TREB's 2027 evaluation estimands, accounting identity, scope exclusions, and decision thresholds without telling the analyst how to estimate any causal effect.
- `cluster_renewal_proposals_2027.xlsx` (ranking artifact): **harmless** - lists administrative 2027 proposal counts, thresholds, and local market share in district-ID order (`TRB-2027-01` to `06`); contains no value-added projections, composite scores, rankings, or renewal calls.
- `metadata.json` `files[11].description` (`stabilization_credit_quarterly_panel_2024_2026.csv`): **harmless** - factual catalog summary of the table's time span (`2024-Q1` to `2026-Q2`), enterprise count (`10,000`), and recorded columns; does not indicate how to model or adjust the data.
- `metadata.json` `files[12].description` (`stabilization_eligibility_2027.xlsx`): **harmless** - factual catalog summary listing the workbook's five columns (`applicant_id`, `cluster_code`, `municipality`, `nace_division`, `capital_intensity_index`); reveals no method or result.
