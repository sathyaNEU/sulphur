# leak check, task22

**Verdict: REVIEW.** 16 files read, 102 golden figures and 3 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: coimbra, missed, one-fact, dependent, districts, aveiro, variant, rigorous, shortcut, setubal, dropping, golden, result, directive, segment, busbar, voltage, reclose, segment-level, leiria, daytime, stated, nonlinear, misses, estimate

## 3 answer figures in the pack (REVIEW 16)
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 1.3280 appears: ...8702,ACTIVE VT00130268,Evora,25/03/2024 18:00:00,-1.3280,ACTIVE VT00130271,Leiria,2024-03-25 18:00:00,-1.3...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.9786 appears: ...577,ACTIVE VT00138524,Setubal,17/04/2024 16:00:00,0.9786,ACTIVE VT00138525,Aveiro,2024-04-17 17:00:00,3.26...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.4800 appears: ...6121,ACTIVE VT00198210,Evora,30/09/2024 22:00:00,-0.4800,ACTIVE VT00198210,Evora,30/09/2024 22:00:00,-0.48...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.7558 appears: ....4372,ACTIVE VT00271463,Braga,2025-04-21 14:00:00,0.7558,ACTIVE VT00271465,Coimbra,2025-04-21 14:00:00,0.6...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.2016 appears: ...0404,ACTIVE VT00233812,Braga,2025-01-07 12:00:00,-0.2016,ACTIVE VT00233813,Coimbra,2025-01-07 12:00:00,-1....
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 1.3562 appears: ...8050,ACTIVE VT00128330,Evora,20/03/2024 09:00:00,-1.3562,ACTIVE VT00128333,Leiria,2024-03-20 09:00:00,-1.8...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.0652 appears: ...2456,ACTIVE VT00143803,Aveiro,2024-05-02 12:00:00,0.0652,ACTIVE VT00143805,Braga,2024-05-02 12:00:00,-1.07...
- **REVIEW** `grid_bus_voltage_hourly_2024_2026.csv`: golden figure 0.0859 appears: ...538,ACTIVE VT00437939,Coimbra,2026-07-29 12:00:00,0.0859,ACTIVE VT00437940,Evora,29/07/2026 12:00:00,-0.01...
- **REVIEW** `mv_feeder_outage_reclose_2022_2026.csv`: golden figure 0.7558 appears: ...8,Setubal,FD_STB_089,20/01/2023 14:11,0.996,10.93,0.7558,0.2529,0.4262,0.25189,ACTIVE MVO_0091523,Leiria,F...
- **REVIEW** `mv_feeder_outage_reclose_2022_2026.csv`: golden figure 0.2016 appears: ...EVR_034,09/01/2022 14:07,1.852,-2.37,0.7041,0.076,0.2016,0.14075,ACTIVE MVO_0080391,Leiria,FD_LRA_081,2022...
- **REVIEW** `mv_feeder_outage_reclose_2022_2026.csv`: golden figure 0.0652 appears: ...vora,FD_EVR_056,04/12/2024 10:09,3.568,2.3,0.5166,0.0652,0.1785,0.23263,ACTIVE MVO_0111642,Evora,FD_EVR_00...
- **REVIEW** `mv_feeder_outage_reclose_2022_2026.csv`: golden figure 0.0859 appears: ...ra,FD_EVR_038,05/10/2022 09:10,3.842,21.61,0.4079,0.0859,0.1679,0.33003,ACTIVE MVO_0088274,Setubal,FD_STB_...
- **REVIEW** `retn_2028_priority_grant_directive.pdf`: candidate 'Priority Grid Hardening Grant' sits beside decision vocabulary: ...ecords through 31 December 2026; forward evaluation year 2028 Allocation Rule Single 2028 Priority Grid Hardening Grant awarded to the mainland district with highest projected 2028 expected annual forced outa...
- **REVIEW** `segment_outage_panel_2022_2026.csv`: golden figure 0.7558 appears: ...0_S4,CKT_LRA_200,Leiria,2023,ROLLOUT_2028,0.07217,0.7558,0.054546,0,ACTIVE SG0444037,CKT_LRA_200_S5,CKT_LR...
- **REVIEW** `substation_busbar_metering_2022_2026.csv`: golden figure 0.9786 appears: ...CTIVE BM0022442,SUB_BRG_05,Braga,2022-09-26,19.45,0.9786,227.824,MW,ACTIVE BM0022443,SUB_BRG_06,Braga,2022...
- **REVIEW** `substation_busbar_metering_2022_2026.csv`: golden figure 255.82 appears: ...0029277,SUB_COI_05,Coimbra,2024-12-02,3.87,1.1325,255.82,MW,ACTIVE BM0029278,SUB_COI_06,Coimbra,2024-12-02...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `retn_2028_priority_grant_directive.pdf`: 9 of 25 stump-paragraph terms appear (coimbra, districts, aveiro, setubal, result, directive); read whether the document names the move

## 8 column names (REVIEW 2)
- **REVIEW** `mv_feeder_outage_reclose_2022_2026.csv`: columns a generator names and an organisation does not: outdoor_temp_c
- **REVIEW** `substation_busbar_metering_2022_2026.csv`: columns a generator names and an organisation does not: outdoor_temp_c

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 16 usable files (10 or more required)
- **INFO** `-`: 2 file categories: document, spreadsheet (2 or more required)

## 1 file names (clean)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 6 ranking artifacts (clean)

## 7 hidden content (clean)

## 9 dates after the setting (clean)

## 11 prompt gate (clean)

## Solver's-eye read

**Overall verdict: `NO LEAK`** (confirmed isolated read on `scratch/leak-task22-v2`, `prompt.txt` md5 `3f8388dd0d9cc0ee243b05a834c12f21`, `target.zip` md5 `261af3f065f1711ee6c3cedb45a09427`).

### Questions 1 to 6
1. **A method or step announced.** No analytical or statistical estimation method for any reliability stream (E1 to E4) is announced. `retn_2028_priority_grant_directive.pdf` states only WHAT definitions (population, cutoff 31 Dec 2026, additive sum `E_tot = E1 + E2 + E3 + E4`, single highest-EUE award rule, Layer-1 archive conformance rules, and generic out-of-time empirical selection governance).
2. **Candidates already ranked.** none
3. **A helper-only artifact.** none
4. **An answer leak.** none
5. **A filed sentence read literally.** Directive Sections 1 to 5 fix only the literal operational estimands, windows, scale factors, and Layer-1 archive conformance rules without prescribing any estimator.
6. **One thing.** none. Every one of the four independent reliability streams (E1, E2, E3, E4) turns on genuine empirical/statistical analysis (chronological `disturbance_id` ordering and balanced overlapping relay codes verified across all 6 districts on `subtransmission_outage_log_2024_2026.csv`).

### Realism and dates
All 16 file timestamps are distinct weekday stamps strictly before `2027-05-14`; `retn_2028_priority_grant_directive.pdf` carries `LibreOffice 24.2 / Writer` `CreationDate: Fri May 7 10:30:00 2027 UTC` matching its header; 2024 leap-year coverage through `2026-12-31 23:00:00` (`26,304` hours = `157,824` active voltage rows) and chronological active operational IDs are verified clean; seasonal temperature progression and `ghi_kwm2` header units are aligned.

### REVIEW verdicts
1. `grid_bus_voltage_hourly_2024_2026.csv` decimal tokens: **harmless** (routine coincidental 4-decimal readings across 159,709 continuous hourly voltage rows).
2. `mv_feeder_outage_reclose_2022_2026.csv` decimal tokens: **harmless** (routine coincidental 4-decimal readings across 18,285 feeder outage rows).
3. `segment_outage_panel_2022_2026.csv` decimal token (`0.7558`): **harmless** (coincidental match in 48,683 continuous segment outage-hours rows).
4. `substation_busbar_metering_2022_2026.csv` decimal tokens (`0.9786`, `255.82`): **harmless** (coincidental readings in 6,347 biweekly busbar telemetry rows).
5. `retn_2028_priority_grant_directive.pdf` `'Priority Grid Hardening Grant'` beside Allocation Rule: **harmless** (program title and award objective; names no winner or method).
6. `retn_2028_priority_grant_directive.pdf` domain/geographic words (`coimbra`, `districts`, `aveiro`, `setubal`, `result`, `directive`): **harmless** (neutral alphabetical district scope and directive metadata; no analytical hint).
7. `mv_feeder_outage_reclose_2022_2026.csv` and `substation_busbar_metering_2022_2026.csv` (`outdoor_temp_c`): **harmless** (standard utility weather telemetry column).
