# leak check, ag_task13

**Verdict: REVIEW.** 12 files read, 40 golden figures and 8 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: missed, own-load, result, clearing, schedule, bv-ffr-, repowered, section, margin, simultaneous, structural, inverse, hurried, dropping, method, shortcut, headroom, independent, annual, distinct, reliability, derate, endogeneity, balanced, loading

## 1 file names (REVIEW 1)
- **REVIEW** `bow_valley_scada_historian_etl.py`: code shipped in the input pack, confirm it is in-fiction and carries no construction of the answer

## 3 answer figures in the pack (REVIEW 4)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 100 appears: ...t tiers (T025: 25 MW, T050: 50 MW, T075: 75 MW, T100: 100 MW, T125: 125 MW, T150: 150 MW) prior to the...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.1 appears: ...Required Component Estimates and Reporting Basis 2.1 Effective Continuous Fast-Ramp Headroom (C_eff, M...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.2 appears: ...lot modules with independent PMU audit metering. 2.2 Projected 2028 Annual Net Clearing Margin (R_net,...
- **REVIEW** `schedule_bv_ffr_2028.pdf`: golden figure 2.3 appears: ...8.76 times the 2028 hourly mean clearing price). 2.3 Expected Annual Forced Curtailment Exposure (E_tr...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: 8 of 25 stump-paragraph terms appear (clearing, schedule, bv-ffr-, margin, simultaneous, headroom); read whether the document names the move

## 6 ranking artifacts (REVIEW 1)
- **REVIEW** `schedule_bv_ffr_2028.pdf`: names 4 of 8 answer-set candidates beside numbers; confirm it does not rank them on the decision question

## 8 column names (REVIEW 5)
- **REVIEW** `bank_dispatch_telemetry_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `commissioning_ramp_tests_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `dcs_curtailment_trips_2025_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `lh2_cryo_trailer_boiloff_2027.csv`: columns a generator names and an organisation does not: ambient_temp_c
- **REVIEW** `ro_feedwater_conductivity_2027.csv`: columns a generator names and an organisation does not: resin_regen_flag

## 9 dates after the setting (INFO 1)
- **INFO** `-`: no --asof given, sweep skipped (pass the fiction's as-of date)

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 12 usable files (10 or more required)
- **INFO** `-`: 3 file categories: code, document, spreadsheet (2 or more required)

## 2 author vocabulary (clean)

## 5 announcements (clean)

## 7 hidden content (clean)

## 11 prompt gate (clean)


## Solver's-eye read

*Audited bundle MD5s: `prompt.txt` = `3eefd8fe417e28cabc8697a436e5fcd2`; `target.zip` = `d06ec673a6726c65eec1d8b6b36ae345` (12 files in `target/`, as-of date `2028-01-12`).*

### Questions 1 to 6

1. **A method or step announced.** No analytical estimation method, statistical model, identification strategy, or bias adjustment for `C_eff`, `R_net`, or `E_trip(K)` is announced in any file. Contractual scope, Layer-1 operational data hygiene, evaluation populations/windows, and the settlement payoff identity are stated in `schedule_bv_ffr_2028.pdf`:
   - Sec. 1.1: `"Bow Valley Hydrogen and Storage Corp. must lock in exactly one binding 2028 AESO Firm Fast Frequency Response (FFR) commitment block from the six discrete contract tiers (T025: 25 MW, T050: 50 MW, T075: 75 MW, T100: 100 MW, T125: 125 MW, T150: 150 MW) ... Per AESO annual bilateral block convention, contract valuation is standardized on 8,760 hours (excluding leap day February 29)."`
   - Sec. 1.2: `"Historical operational archives span calendar years 2025 through 2027 (26,280 continuous UTC hours from 2025-01-01 00:00Z through 2027-12-31 23:00Z). Records flagged DRY_RUN_ABORT, BENCH_DIAG, SIM_TEST_DRILL, or SENSOR_FAULT_DROP represent pre-commissioning or diagnostic drills and are excluded from engineering and commercial calculations. Where SCADA or market export feeds contain duplicate transmissions for the same observation key, retain only the latest reconciled gateway transmission expressed in canonical MW and UTC timestamps."`
   - Sec. 2.1: `"Sustained fast-ramp delivery capability reported by module bank (Bank_A, Bank_B, Bank_C) and facility aggregate C_eff across all 24 power-conversion modules."`
   - Sec. 2.2: `"Expected 2028 hourly AESO FFR clearing prices (CAD/MWh) reported by wind tranche (Low_Wind, Moderate_Wind, High_Wind) across the 8,760 standard contract hours in aeso_2028_wind_reserve_outlook.csv, reflecting the scheduled 2028 Alberta merchant battery storage additions, converted to annual net availability margin per committed MW over the full 8,760-hour firm contract year: R_net = (sum over h=1..8760 of E[clearing_h]) / 1,000, expressed in CAD thousands per MW-year (8.76 times the 2028 hourly mean clearing price)."`
   - Sec. 2.3: `"Expected annual plant-wide forced curtailment energy across 8,760 operating hours under each candidate bid tier's symmetric three-bank Firm FFR operating allocation in plant_dispatch_envelope_2028.xlsx (sheet Bid_Tier_Schedule_2028), where Banks A, B, and C operate simultaneously at equal per-bank load L_A = L_B = L_C = K / 3 MW on the shared 240 kV Strathmore rectifier bus and cooling-water header."`
   - Sec. 3.1-3.2: `"V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]"` with `"E[max(0, K - C_eff + eta)] = sigma_op * (phi(z) + z * Phi(z)) with z = (K - C_eff) / sigma_op"` and `"Bow Valley Commercial Dispatch shall elect the single discrete bid tier K* from T025 through T150 that maximizes expected net annual contract value V(K) in CAD millions."`
   - (`bow_valley_scada_historian_etl.py` implements only the Sec. 1.2 raw-stream staging rules - status filtering, 16-bit sequence unwrap, UTC alignment, kW->MW scaling, replay deduplication - and announces no downstream modeling.)
2. **Candidates already ranked.** `none`. Both `schedule_bv_ffr_2028.pdf` (Secs. 1.1, 3.1-3.2) and `plant_dispatch_envelope_2028.xlsx` (`Bid_Tier_Schedule_2028`) list `T025`-`T150` solely in ascending MW block-size order (`25..150 MW`) with their `K/3` per-bank split and `8,760` contract hours; neither scores, values, or ranks tiers on `V(K)`.
3. **A helper-only artifact.** `none`. Every file has an in-fiction organizational purpose: commercial bid terms (`schedule_bv_ffr_2028.pdf`), facility module inventory/tier schedule (`plant_dispatch_envelope_2028.xlsx`), operational/market historian extracts (the four 2025-2027 CSVs plus `aeso_intertie_maintenance_2025_2027.csv` and `aeso_2028_wind_reserve_outlook.csv`), Bow Valley's existing SCADA staging ETL pipeline (`bow_valley_scada_historian_etl.py`, carrying warehouse partitioning, SHA-256 manifests, quarantine logs, and baseline diffing with zero analytical logic), and three unlabelled plant-operations distractors (`lh2_cryo_trailer_boiloff_2027.csv`, `ro_feedwater_conductivity_2027.csv`, `strathmore_utility_water_tariff_2028.xlsx`). No README, data dictionary, or analyst-only script is shipped.
4. **An answer leak.** `none`. No estimated `C_eff`, bank headroom, `R_net`, 2028 clearing price, `E_trip(K)`, `V(K)`, or winning tier `K*` appears anywhere in the pack, properties, formulas, or comments.
5. **A filed sentence read literally.** All filed computation/population rules appear in `schedule_bv_ffr_2028.pdf` and are mutually consistent with no trap or conflict:
   - Sec. 1.1: `"contract valuation is standardized on 8,760 hours (excluding leap day February 29)."` -> Literal result: fixes the 2028 contract horizon at 8,760 hours (not 8,784).
   - Sec. 1.2: `"Historical operational archives span calendar years 2025 through 2027 (26,280 continuous UTC hours from 2025-01-01 00:00Z through 2027-12-31 23:00Z). Records flagged DRY_RUN_ABORT, BENCH_DIAG, SIM_TEST_DRILL, or SENSOR_FAULT_DROP ... are excluded ... retain only the latest reconciled gateway transmission expressed in canonical MW and UTC timestamps."` -> Literal result: fixes the cleaned historical population to latest-reconciled, non-excluded records across the 26,280-hour 2025-2027 UTC window in MW/UTC.
   - Sec. 2.1: `"reported by module bank (Bank_A, Bank_B, Bank_C) and facility aggregate C_eff across all 24 power-conversion modules."` -> Literal result: fixes the headroom population to all 24 modules (A-M01..C-M08), while leaving estimation open.
   - Sec. 2.2: `"across the 8,760 standard contract hours in aeso_2028_wind_reserve_outlook.csv ... R_net = (sum over h=1..8760 of E[clearing_h]) / 1,000, expressed in CAD thousands per MW-year (8.76 times the 2028 hourly mean clearing price)."` -> Literal result: fixes the 2028 evaluation spine to the 8,760 rows of `aeso_2028_wind_reserve_outlook.csv` and the unit scaling `R_net = 8.76 * mean_2028_clearing_price`, leaving price estimation open.
   - Sec. 2.3 and 3.1: `"Expected annual forced curtailment energy E_trip(K) is the total annual curtailed MWh across all three banks under simultaneous equal-bank dispatch L_A = L_B = L_C = K / 3 MW over 8,760 contract hours."` -> Literal result: fixes the curtailment evaluation regime to simultaneous equal-bank loading (`K/3` per bank) summed across all three banks over 8,760 hours, leaving curtailment modeling open.
   - Sec. 3.1-3.2: `"V(K) = (K * R_net / 1,000) - (P_pen / 1,000,000) * [ N_calls * E[max(0, K - C_eff + eta)] + f_coinc * E_trip(K) ]"` with filed parameters `P_pen = CAD 6,800/MWh`, `N_calls = 1,150 hr/yr`, `sigma_op = 4.6 MW`, `f_coinc = 0.145`, and `"elect the single discrete bid tier K* from T025 through T150 that maximizes expected net annual contract value V(K) in CAD millions."` -> Literal result: fixes the exact commercial payoff mapping and argmax selection rule once `(C_eff, R_net, E_trip(K))` are estimated.
6. **One thing.** There is no single file, sentence, column, or planted pattern that makes most of the task routine. Noticing `bow_valley_scada_historian_etl.py` automates only Layer-1 raw-CSV staging (already defined in Sec. 1.2), and noticing `aeso_intertie_maintenance_2025_2027.csv` (unmentioned in the PDF or ETL) only supplies candidate market-outage data rather than a stated shortcut. Every empirical pillar turns on distinct analysis rather than a single field, code, unit, or stated procedure: `C_eff` requires reconciling SCADA ramp readings across repowered vs. pilot banks using Bank C's partial `pmu_audit_mw` metering; `R_net` requires projecting 2028 clearing prices across a large shift in competing FFR supply using historical clearing and intertie outage records; and `E_trip(K)` requires modeling plant-wide forced curtailment under simultaneous symmetric bank loading from historically asymmetric dispatch, THD, and ambient conditions. Only the final assembly of `V(K)` and `K*` follows the stated contractual formula.

### Realism and dates

- **Dates vs. as-of `2028-01-12`:** Clean. All historical records end on or before `2027-12-31 23:00Z`; `schedule_bv_ffr_2028.pdf` is issued `2028-01-10 (As-of 2028-01-12)`; workbook creation/modification timestamps (`2027-12-20` to `2028-01-10`) and all 12 `target.zip` entry mtimes (`2028-01-03` to `2028-01-11`, all distinct) precede `2028-01-12`. The 2028 outlook, bid schedule, and water tariff (`effective_date = 2028-01-01`) are properly forward-dated planning/tariff files. No hidden sheets, hidden rows/columns, comments, or toolchain/template leftovers appear in either workbook.
- **Minor synthetic/realism observations (non-leaking):** Explicit numeric offsets ensure unambiguous UTC reconciliation across 2025-2027; minor diurnal phasing, intraday sequence ordering, 40 MW supply floor, and `-0.0` formatting in `lh2_cryo_trailer_boiloff_2027.csv` leak no method or answer.

### REVIEW verdicts

1. `bow_valley_scada_historian_etl.py` (file names): **harmless** - In-fiction Bow Valley SCADA/historian staging ETL (`v4.3.0`, `BVHS-STRATHMORE-AB`) performing row-level staging conformation on the four raw 2025-2027 CSV streams only, with zero analytical modeling, cross-stream joins, valuation, or answer construction.
2. `schedule_bv_ffr_2028.pdf` (answer figures): **harmless** - Tokens `2.1`, `2.2`, and `2.3` are Section 2 headings, and `100` appears solely as `T100: 100 MW` inside the symmetrical enumeration of all six discrete bid tiers (`25, 50, 75, 100, 125, 150 MW`).
3. `schedule_bv_ffr_2028.pdf` (design-note vocabulary): **harmless** - Routine commercial-dispatch / power-engineering terms and Bow Valley's contract ID (`BV-FFR-2028`) used purely to define contractual estimands and settlement rules; no statistical method, estimator, bias correction, or instrument is named.
4. `schedule_bv_ffr_2028.pdf` (ranking artifacts): **harmless** - Candidate tiers `T025` through `T150` appear strictly in ascending MW block-size order with no scoring or ranking.
5. `ambient_temp_c` across four operational CSVs and `resin_regen_flag` in `ro_feedwater_conductivity_2027.csv` (column names): **harmless** - Standard SCADA outdoor temperature and water-treatment ion-exchange polishing-bed regeneration indicator in an unlabelled distractor log.

Verdict: NO LEAK
