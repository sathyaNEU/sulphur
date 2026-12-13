# leak check, task22

**Verdict: REVIEW.** 12 files read, 40 golden figures and 10 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: alpine, crew-hours, golden, missed, totals, overhead, substation, faults, retirement, projected, rigorous, standard, unobserved, feeder, valley, mandatory, deployment, implies, crew-hrs, one-fact, dropping, result, distinct, rfi-kit, duration

## 1 file names (REVIEW 1)
- **REVIEW** `it_systems_changeover_bulletin_2025.txt`: a text file in the pack: confirm it is the organisation's own record (a thread, a log, a letter) and does not describe the data

## 3 answer figures in the pack (REVIEW 2)
- **REVIEW** `stnb_2028_mutual_aid_trigger_standard.pdf`: golden figure 85.0 appears: ...BAN_CABLE}. Any 2028 calendar month with U(m) >= 85.0% requires mutual-aid crew activation (MOBILIZE_MU...
- **REVIEW** `stnb_2028_mutual_aid_trigger_standard.pdf`: golden figure 100 appears: ...(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100, summed across the three feeder classes c in {ALP...

## 4 design-note vocabulary (REVIEW 2)
- **REVIEW** `it_systems_changeover_bulletin_2025.txt`: 4 of 25 stump-paragraph terms appear (totals, substation, feeder, duration); read whether the document names the move
- **REVIEW** `stnb_2028_mutual_aid_trigger_standard.pdf`: 13 of 25 stump-paragraph terms appear (alpine, crew-hours, overhead, substation, faults, projected); read whether the document names the move

## 5 announcements (REVIEW 1)
- **REVIEW** `stnb_2028_mutual_aid_trigger_standard.pdf`: Empirical Consistency and Required Deliverables Each component estimate must reconcile empirically with the closed 2022-2026 operational archives.

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `stnb_2028_mutual_aid_trigger_standard.pdf`: names 4 of 10 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 2)
- **REVIEW** `depot_roster_transfers_2022_2026.tsv`: columns a generator names and an organisation does not: internal_transfers_in, internal_transfers_out
- **REVIEW** `work_order_dispatch_archive_2022_2023.csv`: columns a generator names and an organisation does not: crew_hours_actual

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 4 file categories: database, document, spreadsheet, structured (2 or more required)

## 2 author vocabulary (clean)

## 7 hidden content (clean)

## 11 prompt gate (clean)

---

## Solver's-eye read (Pass 2, isolated leak-reader 2026-12-13)

Isolated subagent `Task22 Arch 12 Pass 2 Leak Reader` inspected ONLY a scratch copy of `prompt.txt` and `target/` (12 files across 8 formats, zero design notes, zero golden deliverables, zero `submission.md`).

1. **Method or step announced:** None. `stnb_2028_mutual_aid_trigger_standard.pdf` states operational KPI definitions (`U(m)`, 85.0% inclusive trigger, 2022-2026 cutoff, mandatory 100% 2028 overhead rollout, general commercial-settlement/preventive-lab exclusion without naming distractor files or programs). `it_systems_changeover_bulletin_2025.txt` documents factual 2024-2025 platform cutovers and revision rules interleaved with three routine Graz OT/GIS/radio items (IEC 60870-5-104 TLS rotation, EPSG:31256 sync, TETRA v4.8).
2. **Candidates already ranked:** None.
3. **Helper-only artifact:** None. Every file serves an authentic Austrian DSO operational, planning, payroll, telemetry, or commercial/lab role.
4. **Answer leak:** None.
5. **Literal sentences:** Every operational definition, cutoff date (`2027-06-18`), threshold (`>= 85.0%`), revision convention, and scope exclusion reads cleanly and literally with zero HOW hints.
6. **One thing:** None. All three components require independent multi-source empirical estimation.
7. **Realism & REVIEW verdicts:** All 12 files, dates (`<= 2027-06-18`), exact 2028 stock-flow conservation (`306 -> 354` FTE seamlessly extending `2026-12` closing `301` FTE), uniform `110 kV` primary bus, seasonal causes, chronological per-year work-order IDs, smooth `Graz-Thalerhof` AR(1) weather, exact movable Austrian holidays, 13 Styrian political Bezirke PV settlements, and chronological multi-chemist DGA assays confirmed harmless.

**VERDICT: NO LEAK**
