# leak check, task6

**Verdict: REVIEW.** 13 files read, 82 golden figures and 4 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, charter, clause, result, priority, golden, mechanism, mid-stay, one-fact, pooled, estimators, curved, own-price, crew-week, reflex, rigorous, standard, calibrated, cutoff, generous, passive, static, t-learner, balanced, linear

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `import_container_dwell_2024_2026.csv`: golden figure 293.38 appears: ...-10-18 05:02:00,17.6330,STANDARD,RAIL_CUTOFF_MISS,293.38,67.9527,25.1796,DRY,NON_WINTER BIF-SPL-0522159,TO...
- **REVIEW** `import_container_dwell_2024_2026.csv`: golden figure 213.21 appears: ...-10-12 04:24:03,95.6538,STANDARD,EXTENDED_STORAGE,213.21,45.4987,21.6407,DRY,NON_WINTER BIF-SPL-0568595,HA...
- **REVIEW** `import_container_dwell_2024_2026.csv`: golden figure 284.83 appears: ...2 10:06:10,89.7691,PRIORITY_LANE,EXTENDED_STORAGE,284.83,69.5627,19.8848,REEFER,NON_WINTER BIF-SPL-0423215...
- **REVIEW** `import_container_dwell_2024_2026.csv`: golden figure 276.28 appears: ...-10-18 22:44:40,78.7641,STANDARD,EXTENDED_STORAGE,276.28,62.4864,31.5054,DRY,NON_WINTER BIF-SPL-0482058,WP...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `BIF_OPS_2027_Charter.pdf`: 4 of 25 stump-paragraph terms appear (priority, crew-week, standard, cutoff); read whether the document names the move
- **REVIEW** `terminal_ops_review_minutes_dec2026.docx`: 4 of 25 stump-paragraph terms appear (priority, mid-stay, crew-week, standard); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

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

### Questions 1 to 6

1. **A method or step announced.** No statistical estimator, causal-identification adjustment, survival specification, functional form, or cross-window demand method is named anywhere. Governing documents specify only operational archive hygiene, statutory exposure aggregation, target estimand definitions/covariate baselines, and the out-of-time validation split:
   - `BIF_OPS_2027_Charter.pdf`, Section 1.2: "Legacy Q1 2024 Canadian regional yard identifiers map to canonical terminal codes through terminal_code_crosswalk.csv. Exact duplicate ingestion records in import container dwell logs, yard crane turnaround logs, or daily gate volume exports are removed once on primary record keys (spell_id, turnaround_id, and gate_obs_id). All 2027 modernization inputs use the Board-ratified APPROVED_2027 worksheet in terminal_operating_plan_2027.xlsx and exclude the superseded DRAFT_2026 working tab."
   - `BIF_OPS_2027_Charter.pdf`, Section 1.3: "Each terminal's projected 2027 annual operational exposure per 1,000 container lifts (CAD thousands per 1,000 lifts) is the additive sum of three statutory exposure streams: (a) 1.00 times expected 2027 Day-0 PRIORITY_LANE residual demurrage and rail-cutoff penalty per 1,000 containers (CAD thousands per 1,000 lifts); (b) CAD 450 per yard crane rehandle-overrun hour, equal to 0.45 times expected 2027 yard crane rehandle-overrun hours per 1,000 lifts; and (c) CAD 250 net contribution margin loss per diverted TEU, equal to 0.25 times expected 2027 diverted gate TEUs per 1,000 baseline lifts." and "Terminals are sequenced into 2027 Wave 1 in strictly descending order of unrounded projected 2027 annual operational exposure per 1,000 lifts until adding the next terminal would exceed the national engineering capacity cap of 110 crew-weeks in 2027, using each terminal's crew-week allocation in APPROVED_2027."
   - `BIF_OPS_2027_Charter.pdf`, Section 3.1: "Estimates supporting the 2027 Wave-1 modernization sequence shall be grounded in the 2024 to 2026 terminal operating records, corroborated against observable 2026 actual operating slices trained on 2024 to 2025 history, and accompanied by terminal-level sensitivity across reasonable modeling alternatives."
   - `terminal_ops_review_minutes_dec2026.docx`, Item 3 and Item 4: reiterates the `APPROVED_2027` ratification, 1 January 2027 operational cutover ("transitions from mid-stay priority upgrades to continuous Day-0 PRIORITY_LANE enrollment at container discharge"), 110 crew-week cap, Q1 2024 crosswalk mapping, and identical primary record keys on EDI duplicate retransmissions without naming any analytical method.
2. **Candidates already ranked.** none. All tables and prose list the seven terminals geographically West to East (`VAN-01` to `HAL-07`) with no exposure scores or Wave-1 sequence.
3. **A helper-only artifact.** none. Every shipped file serves an operational, commercial, governance, or master-data role.
4. **An answer leak.** none. No terminal exposure estimate, Wave-1 winner, or ranked site appears in any document or table.
5. **A filed sentence read literally.**
   - `BIF_OPS_2027_Charter.pdf`, Section 1.2: pins canonical code mapping via `terminal_code_crosswalk.csv`, exact primary-key deduplication (`spell_id`, `turnaround_id`, `gate_obs_id`), and `APPROVED_2027` over `DRAFT_2026`.
   - `BIF_OPS_2027_Charter.pdf`, Section 1.3: pins `1.00 * S1 + 0.45 * S2 + 0.25 * S3` (CAD k per 1,000 lifts) and greedy strictly-descending Wave-1 selection up to 110 crew-weeks.
   - `BIF_OPS_2027_Charter.pdf`, Section 2.1: pins continuous hour-0 `PRIORITY_LANE` over the 72-hour dwell horizon combining `RAIL_CUTOFF_MISS` and `EXTENDED_STORAGE` (`EXPRESS_CLEAR = 0`), standardized over each terminal's deduplicated 2024 to 2026 covariate baseline.
   - `BIF_OPS_2027_Charter.pdf`, Section 2.2: pins `APPROVED_2027` compression and shipper-class shares evaluated across each terminal's deduplicated 2024 to 2026 `air_celsius` and `yard_util_pct` baseline.
   - `BIF_OPS_2027_Charter.pdf`, Section 2.3: pins total daily net TEU diversion summed across all three windows per 1,000 baseline daily TEUs under the simultaneous baseline-to-2027 fee shift, evaluated at each terminal's 2024 to 2026 `rail_freight_index`, `holiday_status`, and seasonal baseline.
   - `BIF_OPS_2027_Charter.pdf`, Section 3.1: pins 2024 to 2026 as the estimation window and 2024 to 2025 train vs. 2026 test for chronological checks.
6. **One thing.** none. No single file, sentence, column, or planted shortcut makes the prompt routine; all three core quantitative asks turn on distinct empirical modeling problems across the operational logs.

### Realism and dates

- Coherent end-to-end chronology (`2026-10-19` through `2027-01-12`), zero post-setting dates, zero toolchain signatures or template leftovers, `operating_season` 100% consistent with `discharge_ts`, realistic asynchronous 1-to-2-day EDI duplicate spacing across all three duplicated logs, and geographically consistent Canadian rail-port corridors.

### REVIEW verdicts

- **REVIEW 1 (`import_container_dwell_2024_2026.csv`, `293.38` in `penalty_cad`):** `harmless`. Single routine `RAIL_CUTOFF_MISS` row (`BIF-SPL-0502743`, `WPG-04`) among 42,312 continuous two-decimal container penalty records; pure numeric coincidence.
- **REVIEW 2 (`import_container_dwell_2024_2026.csv`, `213.21` in `penalty_cad`):** `harmless`. Single routine `EXTENDED_STORAGE` row (`BIF-SPL-0429687`, `VAN-01`, 95.7h dwell) among 42,312 container records; pure numeric coincidence.
- **REVIEW 3 (`import_container_dwell_2024_2026.csv`, `284.83` in `penalty_cad`):** `harmless`. Two routine container penalty rows across different terminals and exit outcomes (`BIF-SPL-0559427` at `HAL-07` and `BIF-SPL-0530474` at `MTL-06`) in a 42,312-row continuous penalty distribution; coincidental collisions only.
- **REVIEW 4 (`import_container_dwell_2024_2026.csv`, `276.28` in `penalty_cad`):** `harmless`. Two routine `EXTENDED_STORAGE` rows at different terminals (`BIF-SPL-0458383` at `CGY-03` and `BIF-SPL-0416547` at `VAN-01`) in a 42,312-row continuous penalty distribution; coincidental collisions only.
- **REVIEW 5 (`BIF_OPS_2027_Charter.pdf`, terms `priority`, `crew-week`, `standard`, `cutoff`):** `harmless`. Standard intermodal operations and capital-governance terminology referring to `PRIORITY_LANE`, the 110 crew-week engineering cap, Standard BIF-OPS-2027 / `STANDARD_DOMESTIC`, and `RAIL_CUTOFF_MISS`; reveals no analytical method or answer.
- **REVIEW 6 (`terminal_ops_review_minutes_dec2026.docx`, terms `priority`, `mid-stay`, `crew-week`, `standard`):** `harmless`. Operational minutes documenting the 1 January 2027 business-rule cutover from mid-stay priority upgrades to Day-0 gate-in `PRIORITY_LANE` enrollment, the ratified 110 crew-week cap, and Standard BIF-OPS-2027; reveals no statistical estimator or bias-correction method.
