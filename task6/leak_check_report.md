# leak check, task6

**Verdict: REVIEW.** 14 files read, 75 golden figures and 11 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: wroclaw, silica, poznan, barium, gdansk, krakow, tarnow, exceedance, missed, fluorite, sustained, historian, common-mode, expected, additive, deadband, chamber, particle, clearance, crossing, notice, golden, variance, ductile, homoskedastic

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `krakow_metrology_review_minutes_dec2025.docx`: 11 of 25 stump-paragraph terms appear (wroclaw, silica, poznan, barium, gdansk, krakow); read whether the document names the move
- **REVIEW** `kzop_2026_overhaul_notice.pdf`: 13 of 25 stump-paragraph terms appear (wroclaw, silica, poznan, barium, gdansk, krakow); read whether the document names the move

## 6 ranking artifacts (REVIEW 4, INFO 8)
- **REVIEW** `kiln_chamber_run_sequence_2023_2025.csv`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `krakow_metrology_review_minutes_dec2025.docx`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `kzop_2026_overhaul_notice.pdf`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **REVIEW** `kzop_cullet_and_pad_inventory_2023_2025.xlsx`: names 6 of 11 answer-set candidates beside numbers; confirm it does not rank them on the decision question
- **INFO** `annealing_birefringence_blanks_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `grinding_crack_runs_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `grinding_slurry_schedule_2026.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `kiln_campaign_schedule_2026.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `polishing_maintenance_log_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `polishing_scratch_episodes_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `slurry_loop_particle_telemetry_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question
- **INFO** `wavefront_historian_events_2023_2025.csv`: names 6 of 11 answer-set candidates; confirm it does not rank them on the decision question

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 14 usable files (10 or more required)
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

**Verdict: CLEAN** (foreground Solver's-eye read across `prompt.txt` and a fresh unzip of `target.zip` covering all 14 shipped files; `prompt.txt` `67fd5d25f8d48fd68073886385eb92fa`, `target.zip` `0ae368a16d7cf0c59cee94dc491f96bf`).

### Questions 1 to 6

1. **A method or step announced.** None. Neither `prompt.txt` nor `kzop_2026_overhaul_notice.pdf` nor `krakow_metrology_review_minutes_dec2025.docx` mentions heteroskedasticity, cool-down quench variance, zero mean shift, ductile-to-brittle crossing, additive vs multiplicative crack convolution, deadband exception reporting, CompMax heartbeats, censored Markov models, forward-fill bias, common-mode stripping, quiet-floor scaling, or z-score onset attribution. The governing notice fixes only literal WHAT definitions, archive close (`2025-12-31 23:59 UTC`), primary-key deduplication, ratified 2026 schedule filtering (`2025-12-12`), contractual thresholds/weights (`18.0 nm/cm`, `12.0 um`, `43.0 nm` across 3 consecutive hours, originating-line loop-wide scratch scrap, `B_g = 0.48 M1 + 0.55 M2 + 0.50 M3 + 0.48 M4`), exclusion of commercial ledgers, chronological 2023-2024 vs 2025 accuracy checks, and deliverable formats.
2. **Candidates already ranked.** None. Section 1.1 of `kzop_2026_overhaul_notice.pdf` lists the six production lines in plant/chamber order alongside planned 2026 blank volumes (`2.60k, 3.20k, 4.20k, 2.45k, 2.40k, 4.20k` — Wroclaw Silica and #6 Lublin Zinc tie at `4.20k`) and assigns no burden rank or overhaul winner.
3. **A helper-only artifact.** None. All 14 files belong to ordinary Polish optical-glass manufacturing, metrology, laboratory certification, process-historian, maintenance, governance, and procurement roles at Krakowskie Zaklady Optyki Precyzyjnej S.A. Zero verbatim CSV column names appear in the PDF notice (`leak.py` section 12 clean).
4. **An answer leak.** None. Zero golden figures appear anywhere in `target/` (`leak.py` section 3 clean), zero mechanism-revealing columns exist across any CSV (`soak_celsius` used rather than `hold_temp_c`, `leak.py` section 8 clean), and zero hidden sheets/comments/metadata exist (`leak.py` section 7 clean).
5. **A filed sentence read literally.** Sections 1.2, 2.1, 2.2, 2.3, 2.4, 3.1, and 3.2 of `kzop_2026_overhaul_notice.pdf` literally pin primary-key deduplication, ratified 2025-12-12 schedules (excluding October 2025 preliminary rows), strictly-above thresholds (`18.0 nm/cm`, `12.0 um`, `43.0 nm` across three successive hourly states), equal-weighted quarterly grinding allocations, originating-line loop-wide scratch scrap normalized by annual ratified 2026 planned blanks, unrounded `B_g` single-winner selection excluding power/cullet ledgers, and 2023-2024 vs 2025 chronological out-of-sample checks.
6. **One thing.** None. Each of the four independent quality streams requires genuine statistical distribution modeling and structural discovery across multi-file operational records rather than applying a stated rule or catching a single planted data defect.

### Realism and dates

All 14 file modification timestamps sit on distinct Polish business days between `2025-12-12` and `2025-12-31` (`Europe/Warsaw`, CET = UTC+1, strictly <= `as_of = 2025-12-31`, skipping Polish public holidays Dec 25-26). Historical archives span `2023-01-01` through `2025-12-31` (`1,096` days including leap day `2024-02-29`). Operational CSVs carry realistic Layer-1 mess (UTF-8 BOM, mixed Polish `DD.MM.YYYY` / ISO dates, trailing whitespace, byte-identical handover duplicates across 6 logs, superseded October 2025 preliminary rows, and realistic campaign `dwell_hours` variation). Container metadata passes `audit_containers.py` with `0 FAIL, 0 WARN`, and `guard.py surface` reports `0 BLOCK` and `0/6` house-template tells.

### REVIEW verdicts

1. `krakow_metrology_review_minutes_dec2025.docx` (section 4 design-note vocabulary, 11/25 terms): **harmless** (board review minutes naming the six optical-glass lines and general plant terms; states zero statistical methods or moves).
2. `kzop_2026_overhaul_notice.pdf` (section 4 design-note vocabulary, 13/25 terms): **harmless** (governing notice naming the six lines and literal contractual definitions; states zero statistical methods, zero CSV column names, and zero hints).
3. `kiln_chamber_run_sequence_2023_2025.csv` (section 6 ranking artifacts): **harmless** (960-row raw chronological chamber run sequence; contains no burden scores or overhaul rankings).
4. `krakow_metrology_review_minutes_dec2025.docx` (section 6 ranking artifacts): **harmless** (lists fixed 2026 annual planned volumes for the six lines; contains no quality rates or overhaul rankings).
5. `kzop_2026_overhaul_notice.pdf` (section 6 ranking artifacts): **harmless** (scope table lists plant sites, glass families, kiln chambers, and planned volumes; contains no quality forecasts or rankings).
6. `kzop_cullet_and_pad_inventory_2023_2025.xlsx` (section 6 ranking artifacts): **harmless** (unlabelled commercial cullet-recycling and polishing-pad stockroom distractor workbook explicitly excluded from `B_g` by Notice §3.1).

