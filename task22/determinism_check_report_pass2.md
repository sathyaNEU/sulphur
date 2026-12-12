# Determinism Judge Confirmation Report (Pass 2): task22

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, and Part B, with Gates A to E), 2026-12-12; `prompt.txt` `6d01f54b4ed2f3f583d6cb79eaf31d6e`, `target.zip` `7e27556dd0d0210167de02ed14bef7c2`, `submission.md` `1145d546a1a067f4f4f3f0157ff31415`.

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** 118 (6 district window calls, 6 district totals, 12 threshold margins, 1 network total, 24 subsystem-district figures, 4 subsystem totals, 24 bands, 11 archive conformance counts, 4 composite/diagnostic metrics F1 to F4 across golden/raw/trap models, 12 valid-route quoted checks, 14 wrong-approach district totals and diagnostic contrasts)
- **mismatches:** `none` (all deciding figures, totals, margins, archive counts, and F1 to F4 diagnostics reproduce exactly from shipped inputs; minor 0.01 to 0.02 MWh/yr rounding on E4 between 30-iteration and 425-iteration Baum-Welch convergence and minor 0.01 to 1.23 MWh/yr variation on ungraded wrong-approach illustrations leave every call, misclassification count, and composite error identical)
- **decision_reproduces:** `yes` (`Kajaani:Autumn, Kokkola:Spring, Kuopio:Defer, Oulu:Spring, Rovaniemi:Autumn, Vaasa:Spring`)
- **determinism:** `pinned`
- **unpinned_forks:** `none`
- **giveaways:** `none` (scanned all 15 input files including directive PDF text/tables and all 14 CSVs; the lone substring `'255.87'` in `busbar_angle_telemetry_2021_2026.csv` is an unrelated milliradian measurement `255.8788 mrad` on row `BTKJN56041`)
- **Gates A to E:** Gate A PASS, Gate B PASS (31/31 distinctive recommendation terms present in shipped inputs), Gate C PASS (0 flips across 54 valid-route Cartesian combinations, minimum threshold clearance 50.42 MWh/yr = 13.0x variant spread), Gate D PASS, Gate E PASS.
- **Fix:** `none` (prompt: none; input_files: none; solution: none).

---

## Step 0: Pre-flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions (Q1 to Q4), Step-by-Step (Independent Steps 1 to 4 plus Combine), and Alternative Answers / Paths (6 valid routes plus 2 tempting wrong approaches) are all populated with explicit computed figures.
2. **Inputs belong to this task:** PASS. All 15 input files belong to Pohjanmaa Alueverkko Oy's six regional substation districts (`Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, Vaasa`), governed by Directive Ref. `PAV-OPS-2028-11` (effective 12 April 2027) covering closed archives through 31 December 2026 and the 2028 overhaul thresholds (`420.0` and `620.0 MWh/yr`).

---

## Part A: Solution Correctness

### 1. Archive Conformance and Structural Controls

Every raw count, deduplication count, status filter, date range, key cardinality, and voltage alignment was recomputed from the 14 CSVs in `inputs/`:

| File | Primary Key | Raw Rows | PK Dups (`export_batch` only) | TEST / CANCELLED | Valid Unique | Submission Claim | Match |
|---|---|---:|---:|---:|---:|---:|---|
| `xfmr_scada_provisional_2023_2026.csv` | `episode_id` | 22,644 | 289 | 83 / 72 | 22,200 | 22,200 | Exact |
| `xfmr_engineer_postmortem_2023_2026.csv` | `review_id` | 13,404 | 158 | 44 / 35 | 13,167 | 13,167 | Exact |
| `xfmr_fiber_blind_audit_2023_2026.csv` | `fiber_audit_id` | 4,093 | 44 | 8 / 16 | 4,025 | 4,025 | Exact |
| `conductor_span_register.csv` | `span_id` | 1,200 | 0 | n/a | 1,200 | 1,200 | Exact |
| `conductor_span_panel_2021_2026.csv` | `panel_record_id` | 7,366 | 108 | 35 / 23 | 7,200 | 7,200 | Exact |
| `busbar_angle_telemetry_2021_2026.csv` | `telemetry_id` | 29,319 | 346 | 90 / 83 | 28,800 | 28,800 | Exact |
| `breaker_annual_cohorts_2022_2025.csv` | `cohort_row_id` | 9,801 | 134 | 35 / 32 | 9,600 | 9,600 | Exact |
| `breaker_fleet_2026_12.csv` | `breaker_id` | 2,400 | 0 | n/a | 2,400 | 2,400 | Exact |
| `breaker_switching_pulse_log_2022_2026.csv` | `pulse_id` | 590,415 | 5,817 | 1,595 / 1,313 | 581,690 | 581,690 | Exact |
| `cable_joint_cohorts_2022_2025.csv` | `inspection_cohort_id` | 34,272 | 437 | 126 / 109 | 33,600 | 33,600 | Exact |
| `cable_joint_inspections_2026.csv` | `inspection_2026_id` | 8,568 | 109 | 36 / 23 | 8,400 | 8,400 | Exact |
| `substation_perimeter_patrol_2026.csv` | `patrol_log_id` | 540 | 0 | n/a | 540 (excluded) | 540 (excluded) | Exact |
| `winter_access_road_clearing_2026.csv` | `invoice_ref` | 420 | 0 | n/a | 420 (excluded) | 420 (excluded) | Exact |

Key data integrity checks:
- **Order invariance:** Deduplicating on primary key before vs after `record_status == VALID` yields identical row counts across every file; all PK duplicates differ exclusively in `export_batch`.
- **Archive cutoff (`<= 2026-12-31`):** Zero rows exceed `2026-12-31` in any file (`xfmr_scada` max `2026-12-31`; `xfmr_engineer_postmortem` `review_date` max `2026-12-31`, 0 rows > `2026-12-31`; `breaker_fleet_2026_12` `snapshot_date` all `2026-12-31`; `breaker_switching_pulse_log` max `2026-12-31`; `substation_perimeter_patrol` max `2026-12-30`; `winter_access_road_clearing` max `2026-12-31`).
- **Unique `sending_bus_id` per span:** `conductor_span_register.csv` and `busbar_angle_telemetry_2021_2026.csv` both contain 1,200 unique `span_id` and 1,200 unique `sending_bus_id` in exact 1-to-1 bijection (`spans/bus max = 1`, `buses/span max = 1`, `nominal_tap_ref_deg/bus max = 1`, 24 quarters per span).
- **110/220 kV alignment:** Directive Sections 1 and 3, `conductor_span_register.csv` (767 at 110 kV, 433 at 220 kV), `conductor_span_panel_2021_2026.csv` (4,602 at 110 kV, 2,598 at 220 kV; 0 mismatches against register), and `submission.md` all align strictly on 110/220 kV overhead conductors.
- **Milliradian rows:** `busbar_angle_telemetry_2021_2026.csv` contains exactly 7,481 `mrad` rows and 21,319 `deg` rows (matches submission's 7,481).
- **E3 boundary rows:** Zero operational rows (`FAULT_CLEAR_TRIP` or `LINE_SWITCH_OP`) share the same date as a breaker's last `CONTACT_DRESS_SERVICE` or `SPRING_RECHARGE_SERVICE` date in any year 2022 to 2026; every one of the 12,000 `(breaker_id, event_year)` pairs has at least 2 contact-dress and 3 spring-recharge services.

### 2. Independent Reproduction of Subsystems E1 to E4 and District Totals

All four subsystems were independently derived from raw CSVs and directive definitions, then compared against `submission.md`:

| District | E1 Derived / Author | E2 Derived / Author | E3 Derived / Author | E4 Derived (30 / 425 iters) / Author | Total Derived / Author | Window | Margin vs 420 / 620 |
|---|---:|---:|---:|---:|---:|---|---:|
| Kajaani | 78.12 / 78.12 | 120.64 / 120.64 | 255.87 / 255.87 | 50.29 (50.29) / 50.29 | 504.92 / 504.92 | Autumn 2028 | +84.92 / -115.08 |
| Kokkola | 208.84 / 208.84 | 237.97 / 237.97 | 210.29 / 210.29 | 183.93 (183.94) / 183.93 | 841.02 / 841.02 | Spring 2028 | +421.02 / +221.02 |
| Kuopio | 90.39 / 90.39 | 92.77 / 92.77 | 74.78 / 74.78 | 34.78 (34.78) / 34.78 | 292.72 / 292.72 | Defer 2029 | -127.28 / -327.28 |
| Oulu | 262.13 / 262.13 | 187.39 / 187.39 | 139.77 / 139.77 | 83.72 (83.72) / 83.72 | 673.00 / 673.00 | Spring 2028 | +253.00 / +53.00 |
| Rovaniemi | 86.51 / 86.51 | 65.98 / 65.98 | 50.83 / 50.83 | 295.72 (295.74) / 295.72 | 499.04 / 499.04 | Autumn 2028 | +79.04 / -120.96 |
| Vaasa | 152.70 / 152.70 | 310.50 / 310.50 | 157.30 / 157.30 | 72.66 (72.65) / 72.66 | 693.15 / 693.16 | Spring 2028 | +273.15 / +73.15 |
| **Network Total** | **878.69 / 878.69** | **1015.24 / 1015.24** | **888.84 / 888.84** | **721.09 (721.11) / 721.09** | **3503.86 / 3503.86** | **3 Spring, 2 Autumn, 1 Defer** | Exact unrounded sum |

### 3. Verification of Step-by-Step Rebuildability Rules and Intermediate Parameters

Every one of the four Step-by-Step rebuildability rules reproduces the author's reported parameters without guesswork:
1. **E1 (`y ~ 1 + x`, `sig_rev^2 = RSS / (n - 2)`):** Pilot slopes `k_d` reproduce to 4 decimals: Kajaani `0.3125`, Kokkola `0.3468`, Kuopio `0.2672`, Oulu `0.2208`, Rovaniemi `0.5515`, Vaasa `0.6230` (pooled `0.391206` vs `0.3912`); fitted intercepts span `-0.00459` to `+0.00664` (within `+/-0.007`). Decompressed legacy multipliers reproduce to 4 decimals: Kajaani `0.7495`, Kokkola `1.9168`, Kuopio `0.5673`, Oulu `2.7757`, Rovaniemi `1.8360`, Vaasa `1.5174`. Out-of-time 2026 `F1` reproduces to 4 decimals: observed `0.3807`, structural `0.3737`, raw review `0.0888`, pilot inverse OLS `0.1260`.
2. **E2 (`|r_hat * shift| > 5.0` on log-scale contrast and log-RMSE):** Export balance is exactly `50.0%` in all 6 districts. Regression coefficients reproduce to 6 decimals: 220 kV `0.176167`, conductor age `0.010927`, `log(length_km)` `0.237378`, `r_hat * shift` `0.047767`, `|shift|` `0.003549`, Duan smearing `1.060508`. Out-of-time 2026 `F2` reproduces to 4 decimals: observed `1.0465`, golden `1.0756`, unsigned `0.0043`, 2026 log-RMSE `0.3370` vs `0.6200`.
3. **E3 (`z(a_contact) + z(a_spring)` quartile ranking):** Active December 2026 fleet means reproduce exactly: Kajaani `100.21 kA`, `31.84 cycles`, `105.69` (`105.7`) days vs Kuopio `16.82 kA`, `5.07 cycles`, `15.10` (`15.1`) days. Quasi-Poisson GLM slopes reproduce: `depot_wear_snapshot` `0.853185` (author `0.853177`), `a_contact` `0.011525`, `a_spring` `0.029163`, `breaker_age` `0.019113`, `HEAVY_FAULT` `0.288335` (author `0.288334`). Held-out 2025 `F3` reproduces: observed `0.6059`, golden `0.5820`, snapshot-only `0.0070`, contact-only `0.4206`, static annual aggregates `0.0871` (author `0.0870`).
4. **E4 (unconstrained 4x4 row-stochastic `P_hat`, OLS `mu_z_hat` on historical Q4 posteriors, deterministic init `pi1 = 0.25, eps = 0.35`):** Historical lag-2 backward reversal rate is `0.0316` and 2026 rate is `0.2990` (exact). Historical `eps_hist = 0.0239` and `mu_z_hat = (0.00377, 0.01394, 0.05335, 0.27265)` reproduce to 5 decimals at 30 BW iterations (at full 425-iteration convergence: `0.02392` and `(0.00376, 0.01394, 0.05335, 0.27264)`, shifting E4 by at most `0.02 MWh/yr`). District 2026 `eps26_d` reproduce to `0.0001`: Kajaani `0.3449`, Kokkola `0.4380`, Kuopio `0.5018`, Oulu `0.4368`, Rovaniemi `0.5129` (author `0.5128`), Vaasa `0.4523`. `F4` reproduces: HMM `0.3034` vs observed `0.2990` vs unadjusted `0.0330` (author `0.0329`).
5. **Composite relative errors (`sum |F_i - obs_i| / |obs_i|`):** Golden `0.1004`, raw/hurried baseline `3.6411`, frontier-trap `3.4113`. All three reproduce to 4 decimals.
6. **Band checks:** All 24 stated subsystem-district bands are at least +/-3.0% around the golden estimate and enclose every valid route and every defensible fork.

### 4. Verification of All 6 Valid Routes and Both Tempting Wrong Approaches

| Box Entry | Derived Figures (MWh/yr) | Author Figures (MWh/yr) | Call / Misclassifications | Pin / Status |
|---|---|---|---|---|
| Valid V1_02: Deming (`delta = 29.16`) | Oulu 261.09, Kokkola 208.39 | Oulu 261.09, Kokkola 208.39 | Identical 6-district call | Exact match, inside bands |
| Valid V1_04: Empirical-Bayes posterior | Oulu 262.08, Kuopio 90.43 | Oulu 262.08, Kuopio 90.43 | Identical 6-district call | Exact match, inside bands |
| Valid V2_02: Gamma log-link GLM | Vaasa 309.97, Kuopio 93.22 | Vaasa 309.97, Kuopio 93.22 | Identical 6-district call | Exact match, inside bands |
| Valid V3_01: Freq-sev Poisson (global sev) | Kajaani 259.14, Kuopio 75.03 | Kajaani 259.14, Kuopio 75.03 | Identical 6-district call | Exact match, inside bands |
| Valid V3_07: Tweedie (`p = 1.5`) IRLS | Kajaani 258.70, Kokkola 210.25 | Kajaani 258.70, Kokkola 210.25 | Identical 6-district call | Exact match, inside bands |
| Valid V4_07 / V4_01: BW EM & marginal `pi4` | Rov 295.71 to 295.74 / 295.29; Kuo 34.78 to 34.94 / 34.75 | Rov 295.68 / 295.27; Kuo 34.96 | Identical 6-district call | Reproduces, inside bands |
| Wrong 1 (Frontier-trap) | Kok 598.97, Oul 570.96, Vaa 607.28, Kjn 394.78 (395.82 w/ srv counts), Kuo 600.29, Rov 441.09; Step 4 alone Rov 396.57 | Kok 598.98, Oul 570.94, Vaa 607.31, Kjn 396.01, Kuo 600.36, Rov 441.11; Step 4 alone Rov 396.57 | Misclassifies 5/6 (Kjn Defer; Kok, Oul, Vaa, Kuo Autumn; Rov stays Autumn; Step 4 alone flips Rov to Defer) | Pinned by Directive Sec. 6: composite error `3.4113` vs `0.1004` |
| Wrong 2 (Unadjusted baseline) | Kjn 397.37, Kok 606.02, Kuo 594.00, Oul 577.88, Rov 442.70, Vaa 625.92 | Kjn 397.35, Kok 605.99, Kuo 593.95, Oul 577.89, Rov 442.83, Vaa 626.16 | Misclassifies 4/6 (Kjn Defer; Kok, Kuo, Oul Autumn; Rov Autumn and Vaa Spring hold) | Pinned by Directive Sec. 6: composite error `3.6411` vs `0.1004` |

---

## Part B: Determinism

### 1. Deciding Steps, Population as Named, and Convention Check

- **Deciding steps:** All four independent subsystem exposure models (E1 structural anchoring decompression, E2 nominal-tap-centered busbar phase-angle flow polarity, E3 per-breaker post-service wear reconstruction, E4 4-state quarterly HMM deconvolution of 2026 grading noise).
- **Population as named:** Literally pricing the active substation districts named in the prompt and Directive (`24` substations/district matching `district_asset_outlook_2028.csv`, `xfmr_scada`, and `breaker_fleet`; `1,200` active 110/220 kV spans; `2,400` active Dec 2026 breakers; `8,400` active 2026 cable joints; excluding the 540 perimeter patrol rows and 420 snow-clearing invoices per Directive Section 1) reproduces the exact golden call and figures.
- **Prompt-instruction replay:** Every sentence in `prompt.txt` ("schedule each regional substation district's 2028 major overhaul window against the 420 and 620 MWh annual equipment-failure outage thresholds", "estimated from the closed records through December 2026 in a scheduling CSV", "supporting schedules and calculations in a workbook opening on the district calls") is obeyed literally by the author's solution.
- **Convention check:** No unstated, contradicted, or unsourced deciding rule exists. Additive exposure `E_tot = E1 + E2 + E3 + E4`, threshold inclusivity (`< 420.0`, `[420.0, 620.0)`, `>= 620.0`), 4-year closed E1 average, 2028 age `+ 2`, milliradian conversion formula, archive conformance rules, and Directive Section 6's out-of-time and cross-regime specification-selection standard are all explicitly stated in `pohjanmaa_2028_overhaul_dispatch_directive.pdf`.

### 2. Comprehensive 21-Row Fork List and Strongest Rivals (Run in Code)

| # | Step | Alternative / Fork (Source) | Band Exits | Call Flips | Min Clearance (MWh/yr) | Pin / Ruling |
|---|---|---|---:|---:|---:|---|
| 1 | E1 | No-intercept pilot OLS `y ~ x` (choice point) | 0 | 0 | 53.00 | Defensible; inside all bands, call unchanged |
| 2 | E1 | Subtract fitted pilot intercept `a_d` in decompression (choice point) | 0 | 0 | 51.03 | Defensible; inside all bands, call unchanged |
| 3 | E1 | Population variance `ddof=0` for legacy `var(y_leg)` (choice point) | 0 | 0 | 52.96 | Defensible; inside all bands, call unchanged |
| 4 | E1 | Pooled single pilot slope `k` across all 6 districts (choice point) | 5 | 1 (Oulu) | 37.92 | **Pinned (data + Dir. Sec. 6):** Pilot slope heterogeneity `F(10, 4013) = 90.49` (`RSS 91.02` vs `74.27`); `k_d` spans 2.8x (`0.2208` to `0.6230`) |
| 5 | E1 | Shorter 3-year window 2024 to 2026 (choice point) | 1 (Rov 89.58) | 0 | 51.96 | **Pinned (Dir. Sec. 2):** Literally mandates *"the 4-year closed annual average"* (2023 to 2026) |
| 6 | E1 | Pilot OLS adding `reviewer_desk` and `cooling_type` FE (strongest rival) | 0 | 0 | 52.76 | Defensible; inside all bands, call unchanged |
| 7 | E2 | Year-specific `r_yr` instead of 6-year span mean `r_hat` (choice point) | 0 | 0 | 52.35 | Defensible; inside all bands, call unchanged |
| 8 | E2 | Add `r_hat` and `dispatch_shift_pct` main effects (choice point) | 0 | 0 | 52.97 | Defensible; inside all bands, call unchanged |
| 9 | E2 | Add `terrain_class` and `panel_year` fixed effects (strongest rival) | 0 | 0 | 53.06 | Defensible; inside all bands, call unchanged |
| 10 | E2 | Quasi-Poisson log-link GLM (strongest rival) | 0 | 0 | 52.50 | Defensible; inside all bands, call unchanged |
| 11 | E2 | Gamma log-link GLM `V2_02` (box valid route / rival) | 0 | 0 | 53.30 | Defensible; inside all bands, call unchanged |
| 12 | E2 | Uncentered raw busbar angle without `nominal_tap_ref_deg` (choice point) | 6 | 1 (Vaasa) | 14.60 | **Pinned (Dir. Sec. 3 & 6):** 2026 `F2` collapses to `0.1366` (obs `1.0465`), log-RMSE jumps `0.3370 -> 0.5847` |
| 13 | E2 | Shorter 2023 to 2026 panel window (choice point) | 0 | 0 | 52.52 | Defensible; inside all bands, call unchanged |
| 14 | E3 | `a_spring` from `LINE_SWITCH_OP` cycles only (choice point) | 0 | 0 | 53.08 | Defensible; inside all bands, call unchanged |
| 15 | E3 | Add `days_since_cd` and `days_since_sr` controls (choice point) | 0 | 0 | 52.90 | Defensible; inside all bands, call unchanged |
| 16 | E3 | Add `a_contact * a_spring` interaction term (choice point) | 0 | 0 | 52.96 | Defensible; inside all bands, call unchanged |
| 17 | E3 | Tweedie `p = 1.5` IRLS `V3_07` (box valid route / strongest rival) | 0 | 0 | 52.48 | Defensible; inside all bands, call unchanged |
| 18 | E4 | Upper-triangular monotone `P_hat` (choice point) | 0 | 0 | 52.42 | Defensible; inside all bands, call unchanged (note: unconstrained `P_hat` improves historical LL by `+445.18`) |
| 19 | E4 | `cable_type`-stratified (`XLPE`/`PILC`) HMM (strongest rival) | 0 | 0 | 52.91 | Defensible; inside all bands, call unchanged |
| 20 | E4 | Single pooled `eps26` across all 6 districts (choice point) | 3 | 0 | 52.43 | **Pinned (Dir. Sec. 6 + LRT):** `2 * Delta_LL = 214.64` (5 df, `p < 1e-43`); misses district lag-2 reversal spread (`0.2475` Kajaani to `0.3268` Rovaniemi) |
| 21 | E4 | Adjacent-grade tridiagonal emission noise (choice point) | 6 | 1 (Rov) | 47.05 | **Pinned (Dir. Sec. 6 + LL):** Log-likelihood collapses by `9,442.6` points (`-53,701.5` vs `-44,258.9`) because 2026 `|Delta|=3` jumps surge 14x (`0.88% -> 12.14%`) |

Additionally verified:
- E3 service-date boundary (`>=` vs `>`): 0 same-day rows, exact 0.00 MWh/yr difference.
- E3 strongest alternative frequency-severity models (global severity `V3_01`, event-weighted Gamma severity, log-OLS severity): 0 call flips, all inside stated bands.
- E1 Deming (`V1_02`) and Empirical-Bayes (`V1_04`): 0 call flips, all inside stated bands.

### 3. Margin Robustness and Seed / Optimizer Invariance

- **Margin robustness (54 Cartesian valid-route combinations across E1 x E2 x E3 x E4):** Zero call flips (`0/54`), minimum clearance to any threshold **`50.42 MWh/yr`** (Oulu `[670.42, 674.30]` vs `620.0`, clearance `13.0x` its `3.88 MWh/yr` spread; Vaasa `17.7x` spread; Kajaani `19.0x` spread; Rovaniemi `62.7x` spread; Kokkola `65.2x` spread; Kuopio `66.3x` spread). Not thin.
- **Reproducibility and seeds:** The golden pipeline is fully deterministic (OLS, IRLS, deterministic Baum-Welch EM, and BFGS from uniform deterministic initialization `pi1 = 0.25, eps = 0.35`). Rerunning historical Baum-Welch from two random Dirichlet starts (`seed=11, 99`) reproduces every district E4 within `0.00014 MWh/yr`. Rerunning 2026 Baum-Welch EM from 5 random starts (`seed=7, 42, 101, 2026, 9999`) reproduces the unique global MLE (`max |LL diff| = 0.000000`, `max |E4 diff| = 0.000064 MWh/yr`). (Note: unconstrained finite-difference BFGS from extreme random initializations can saturate at the `eps = 0.75` white-noise boundary with log-likelihood 365 points below the global MLE; the deterministic uniform initialization `pi1 = 0.25, eps = 0.35` specified in Step-by-Step and Baum-Welch EM from any start both converge cleanly to the exact unique global MLE.)
