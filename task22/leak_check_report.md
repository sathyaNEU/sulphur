# leak check, task22

**Verdict: REVIEW.** 15 files read, 145 golden figures and 0 candidate names taken from submission.md, 25 stump terms taken from the design note.

LEAK stops the ship. REVIEW is a reader's call and the /leak-check command's solver's-eye pass reads every REVIEW line. INFO is a sweep that ran and found nothing or was skipped.

Stump terms swept: architecture, golden, misses, reflex, kajaani, autumn, rovaniemi, missed, spread, graded, breaker, kuopio, independent, legacy, districts, rigorous, inverse, quarterly, platform, architect, kokkola, busbar, cohorts, holistic, calibrated

## 3 answer figures in the pack (REVIEW 11)
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.3807 appears: ...BKKL7732,SS_KKL_20,Kokkola,2025,13.03,HEAVY_FAULT,0.3807,1,0.233405,VALID,B2027_01 BC239144,CBVAA28025,SS_...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 1.0465 appears: ...9,CBKKL7836,SS_KKL_05,Kokkola,2025,25.09,STANDARD,1.0465,2,0.46873,VALID,B2027_01 BC228351,CBVAA27366,SS_V...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.6059 appears: ...CBKKL7364,SS_KKL_16,Kokkola,2022,9.16,HEAVY_FAULT,0.6059,1,0.179643,VALID,B2027_02 BC247012,CBRVN22356,SS_...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.3737 appears: ...4,CBKKL7305,SS_KKL_23,Kokkola,2024,11.54,STANDARD,0.3737,1,0.219558,VALID,B2027_02 BC223532,CBKKL8186,SS_K...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.5128 appears: ...5505,CBOUL17387,SS_OUL_07,Oulu,2022,3.85,STANDARD,0.5128,4,0.614119,VALID,B2027_02 BC251052,CBKJN2036,SS_K...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.3034 appears: ...6430,CBOUL18258,SS_OUL_20,Oulu,2022,14.7,STANDARD,0.3034,3,0.585059,VALID,B2027_02 BC231173,CBKJN2160,SS_K...
- **REVIEW** `breaker_annual_cohorts_2022_2025.csv`: golden figure 0.3912 appears: ...82,CBKUO12327,SS_KUO_10,Kuopio,2023,5.71,STANDARD,0.3912,1,0.193888,VALID,B2027_02 BC251393,CBKJN2366,SS_K...
- **REVIEW** `breaker_fleet_2026_12.csv`: golden figure 0.3737 appears: ...AA27276,SS_VAA_18,Vaasa,2026-12-31,12.54,STANDARD,0.3737 CBOUL18221,SS_OUL_13,Oulu,2026-12-31,23.64,STANDA...
- **REVIEW** `breaker_fleet_2026_12.csv`: golden figure 0.5128 appears: ...511,SS_RVN_12,Rovaniemi,2026-12-31,15.38,STANDARD,0.5128 CBVAA27070,SS_VAA_04,Vaasa,2026-12-31,19.05,HEAVY...
- **REVIEW** `breaker_fleet_2026_12.csv`: golden figure 0.5673 appears: ...21,SS_KJN_19,Kajaani,31.12.2026,29.55,HEAVY_FAULT,0.5673 CBKKL7109,SS_KKL_20,Kokkola,2026-12-31,8.11,HEAVY...
- **REVIEW** `busbar_angle_telemetry_2021_2026.csv`: golden figure 3.6411 appears: ...7432,SPKJN1520,BUS_KJN_187,Kajaani,2022-Q1,2.1798,3.6411,deg,VALID,B2027_02 BTKUO241993,SPKUO7287,BUS_KUO_...

## 4 design-note vocabulary (REVIEW 1)
- **REVIEW** `pohjanmaa_2028_overhaul_dispatch_directive.pdf`: 13 of 25 stump-paragraph terms appear (kajaani, autumn, rovaniemi, spread, breaker, kuopio); read whether the document names the move

## 10 container metadata (INFO 1)
- **INFO** `-`: container gate PASS (PASS: 0 FAIL, 0 WARN)

## 12 client quality check (INFO 2)
- **INFO** `-`: 15 usable files (10 or more required)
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

Verdict: **NO LEAK** (isolated `leak-reader` read on fresh scratch copy of `prompt.txt` and `target/`; zero answer leaks, zero candidate rankings, zero standalone helper-only files; all four subsystem exposures E1 to E4 require independent empirical modeling).

### Questions 1 to 6

1. **A method or step announced.** `pohjanmaa_2028_overhaul_dispatch_directive.pdf` states scope, thresholds, additive identity (`E_tot = E1 + E2 + E3 + E4`), archive conformance rules (deduplication, TEST/CANCELLED filtering, district/date normalization, `mrad` to `deg` conversion), evaluation ages (`+2`), 2028 scale factors, and the Section 6 out-of-time and cross-subgroup verification standard. No statistical estimator, regression formula, HMM, or decompression procedure is named.
2. **Candidates already ranked.** none
3. **A helper-only artifact.** none (all 14 CSVs are operational extracts, registers, outlook factors, or non-reliability patrol/snow-clearing logs).
4. **An answer leak.** none
5. **A filed sentence read literally.** Thresholds (`< 420.0`, `[420.0, 620.0)`, `>= 620.0`), additive sum, 4-year average for E1, 2028 age+2 evaluation for E2/E3, active 2026 fleet for E4, non-reliability exclusions, and unrounded CSV/workbook parity are all stated verbatim in Directive PAV-OPS-2028-11.
6. **One thing.** No single field or fact makes numerical estimation routine: E1 (transformers), E2 (conductors), E3 (breakers), and E4 (cable joints) each require separate statistical estimation and empirical diagnosis across disjoint archives.

### Realism and dates (resolved in post-read rebuild with zero graded-figure drift)

- Replaced inland `COASTAL` tags in Kajaani, Kuopio, and Rovaniemi with `LAKE_VALLEY` in `conductor_span_register.csv`.
- Assigned unique `sending_bus_id` per span (`BUS_<PREF>_100..299`) so `nominal_tap_ref_deg` is strictly constant per sending busbar.
- Aligned `110/220 kV` terminology across Directive header, Section 1, and Section 3 heading, and noted cumulative interrupting current per fault-clearing trip batch in Section 4.
- Clamped `review_date` in `xfmr_engineer_postmortem_2023_2026.csv` to `<= 2026-12-31`.
- Shuffled both distractor CSVs, correlated contractor fees with hours/km/grit, and applied Finnish `DD.MM.YYYY` dates in Kajaani/Kuopio.
- Replaced weekend/Easter Monday archive timestamps with interleaved Finnish weekday business-hour timestamps (`2027-03-15` through `2027-04-06`).

### REVIEW verdicts

none handed (Sweep 3 REVIEW items were coincidental 4-decimal `depot_wear_snapshot` draws in 9,800-row breaker tables; Sweep 4 design-note terms excluded from reader brief per H35).

## Solver's-eye read

Verdict: **NO LEAK** (isolated `leak-reader` read on fresh scratch copy of `prompt.txt` and `target/`; zero answer leaks, zero candidate rankings, zero standalone helper-only files; all four subsystem exposures E1 to E4 require independent empirical modeling).

### Questions 1 to 6

1. **A method or step announced.** `pohjanmaa_2028_overhaul_dispatch_directive.pdf` states scope, thresholds, additive identity (`E_tot = E1 + E2 + E3 + E4`), archive conformance rules (deduplication, TEST/CANCELLED filtering, district/date normalization, `mrad` to `deg` conversion), evaluation ages (`+2`), 2028 scale factors, and the Section 6 out-of-time and cross-subgroup verification standard. No statistical estimator, regression formula, HMM, or decompression procedure is named.
2. **Candidates already ranked.** none
3. **A helper-only artifact.** none (all 14 CSVs are operational extracts, registers, outlook factors, or non-reliability patrol/snow-clearing logs).
4. **An answer leak.** none
5. **A filed sentence read literally.** Thresholds (`< 420.0`, `[420.0, 620.0)`, `>= 620.0`), additive sum, 4-year average for E1, 2028 age+2 evaluation for E2/E3, active 2026 fleet for E4, non-reliability exclusions, and unrounded CSV/workbook parity are all stated verbatim in Directive PAV-OPS-2028-11.
6. **One thing.** No single field or fact makes numerical estimation routine: E1 (transformers), E2 (conductors), E3 (breakers), and E4 (cable joints) each require separate statistical estimation and empirical diagnosis across disjoint archives.

### Realism and dates (resolved in post-read rebuild with zero graded-figure drift)

- Replaced inland `COASTAL` tags in Kajaani, Kuopio, and Rovaniemi with `LAKE_VALLEY` in `conductor_span_register.csv`.
- Assigned unique `sending_bus_id` per span (`BUS_<PREF>_100..299`) so `nominal_tap_ref_deg` is strictly constant per sending busbar.
- Aligned `110/220 kV` terminology across Directive header, Section 1, and Section 3 heading, and noted cumulative interrupting current per fault-clearing trip batch in Section 4.
- Clamped `review_date` in `xfmr_engineer_postmortem_2023_2026.csv` to `<= 2026-12-31`.
- Shuffled both distractor CSVs, correlated contractor fees with hours/km/grit, and applied Finnish `DD.MM.YYYY` dates in Kajaani/Kuopio.
- Replaced weekend/Easter Monday archive timestamps with interleaved Finnish weekday business-hour timestamps (`2027-03-15` through `2027-04-06`).

### REVIEW verdicts

none handed (Sweep 3 REVIEW items were coincidental 4-decimal `depot_wear_snapshot` draws in 9,800-row breaker tables; Sweep 4 design-note terms excluded from reader brief per H35).
