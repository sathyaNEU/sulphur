# Determinism Audit Report (Holistic Audit v6, Determinism Mode): `task22`

- **Audit date**: 2026-12-12
- **Workspace**: `/tmp/holistic-task22-determinism-60kznehi` (`holistic.py task22 --mode determinism`, client text `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`)
- **Manifest MD5s**:
  - `prompt.txt`: `6d01f54b4ed2f3f583d6cb79eaf31d6e`
  - `target.zip`: `33cca6af53755dd8c25bd1b0eb61d936`
  - `submission.md`: `afb0585f8ce46fddf739fa7eb6738ad7`
- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`; prompt and input pack require zero changes)

## Audit Summary Lines

- **correctness**: `minor_block_errors` (every committed overhaul call, all 24 subsystem figures E1 to E4, all 6 district totals, all 12 threshold margins, network total 3503.86 MWh/yr, all archive conformance counts, F1 to F4 golden diagnostics, and all 6 valid routes reproduce verbatim or within 0.02 MWh/yr; two factual errors sit in the `Alternative Answers / Paths` block for the tempting wrong approaches, alongside one composite-error basis mismatch and four small rebuildability omissions in the Step-by-Step and Supplementary blocks)
- **figures_checked**: 68 deciding and diagnostic figures derived independently in Python (`python3 -I`) from the 15 shipped files before comparison
- **mismatches**:
  1. `Alternative Answers / Paths`, Tempting Wrong Approach 1: states `"understates Rovaniemi to 441.11 MWh/yr (wrongly deferring Rovaniemi to 2029)"`, which contradicts the 420.0 MWh/yr Defer upper threshold (`441.11 >= 420.0` is **Autumn 2028**, matching the golden schedule, not Defer 2029). In addition, its five quoted district totals (`Oulu 570.94, Vaasa 607.31, Kajaani 396.01, Rovaniemi 441.11, Kuopio 600.36`) do not reproduce verbatim from the named components without specifying how unreviewed legacy episodes are treated in pilot-trained inverse OLS (closest variant gives `570.09, 604.16, 392.96, 439.25, 598.39`; standard pilot inverse OLS across all legacy SCADA gives `586.26, 622.22, 388.04, 451.55, 587.00`).
  2. `Alternative Answers / Paths`, Tempting Wrong Approach 2: states `"Rovaniemi 442.83 (Autumn 2028), and Vaasa 626.16 MWh/yr (5 of 6 districts misclassified)"`. Under those six values (reproduced to within 0.02 to 0.24 MWh/yr: `397.33, 605.96, 593.91, 577.91, 442.95, 626.35`), Kajaani, Kokkola, Kuopio, and Oulu are misclassified, while both Rovaniemi (`442.83`, Autumn 2028) and Vaasa (`626.16 >= 620.0`, Spring 2028) match the golden schedule. The count is **4 of 6** districts misclassified, not 5 of 6.
  3. `Supplementary Question 4` and `Alternative Answers / Paths`, Tempting Wrong Approach 2: reports raw/hurried composite relative error `3.5090`. Recomputing `sum(|pred - obs| / obs)` across F1 to F4 yields `3.5090` only when F3 uses static annual aggregates (`0.0870`); using the depot snapshot-only breaker GLM named in Wrong Approach 2 (`F3 = 0.0070`) yields `3.6411`.
  4. Minor rebuildability omissions (no figure changes): Step 1.2 does not state the pilot regression includes an intercept while Step 1.3 divides `mean(y_leg)` by `k_d`; Step 2.3 omits the `|r_hat * dispatch_shift_pct| > 5.0` cutoff used for F2 (`1.0756` vs `1.0465`); Step 3.3 omits the `z(a_contact) + z(a_spring)` ranking score used for F3 (`0.5820` vs `0.6059`); Step 4.2 omits that `P_hat` is unconstrained 4x4 (not upper-triangular), that `mu_z_hat` is fit by OLS on Q4 posteriors, and the deterministic initialization/seed; `V1_02` Deming omits the error-variance ratio (`lambda ≈ 29`).
- **decision_reproduces**: `yes` (`Kajaani: Autumn 2028`, `Kokkola: Spring 2028`, `Kuopio: Defer 2029`, `Oulu: Spring 2028`, `Rovaniemi: Autumn 2028`, `Vaasa: Spring 2028`)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 call-flipping forks lack a quoted Directive pin or decisive data refutation; all clean defensible estimators across all 4 subsystems stay inside every stated band with 0 flips)
- **giveaways**: `none` (0 golden values, 0 method-leak terms in PDF text, PDF metadata, or CSV files; all Gate B action vocabulary terms verified present in the shipped Directive and outlook CSV)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions 1 to 4, Step-by-Step Solution (Independent steps 1 to 4 plus Combine), and Alternative Answers / Paths are all populated with explicit computed values.
2. **Inputs belong to this task**: PASS. All 15 input files belong to Pohjanmaa Alueverkko Oy's six regional districts (`Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, Vaasa`), closed archives through 31 December 2026, 2028 outlook factors (`district_asset_outlook_2028.csv`), and Directive Ref. `PAV-OPS-2028-11` (`pohjanmaa_2028_overhaul_dispatch_directive.pdf`, 2 pages, read visually and via `pypdf`).

---

## Part A: Solution Correctness and Gates A to E Check

### 1. Archive Conformance and Data Grain Verification (Gate A)

Every operational extract was inspected for exact full-row duplicates, primary-ID duplicates, `record_status` (`VALID`, `TEST`, `CANCELLED`), `export_batch`, district string anomalies, and mixed Finnish (`DD.MM.YYYY`) vs ISO (`YYYY-MM-DD`) dates. Across every file with `record_status` and `export_batch`, `TEST`/`CANCELLED` rows correspond 1-to-1 with `export_batch == B2027_DIAG` (zero primary-ID overlap with `VALID` rows), and duplicate primary IDs correspond 1-to-1 with `export_batch == B2027_01_RETRY` (identical on every non-batch column). Date parsing yields zero failures.

| Input File | Raw Rows | Conformed Rows | Author Stated | Match |
|---|---:|---:|---:|---|
| `xfmr_scada_provisional_2023_2026.csv` | 22,644 | 22,200 | 22,200 | Exact |
| `xfmr_engineer_postmortem_2023_2026.csv` | 13,404 | 13,167 | 13,167 | Exact |
| `xfmr_fiber_blind_audit_2023_2026.csv` | 4,093 | 4,025 | 4,025 | Exact |
| `conductor_span_register.csv` | 1,200 | 1,200 | 1,200 | Exact |
| `conductor_span_panel_2021_2026.csv` | 7,366 | 7,200 | 7,200 | Exact |
| `busbar_angle_telemetry_2021_2026.csv` | 29,319 | 28,800 (7,481 `mrad`) | 28,800 (7,481 `mrad`) | Exact |
| `breaker_annual_cohorts_2022_2025.csv` | 9,801 | 9,600 | 9,600 | Exact |
| `breaker_fleet_2026_12.csv` | 2,400 | 2,400 | 2,400 | Exact |
| `breaker_switching_pulse_log_2022_2026.csv` | 590,415 | 581,690 | 581,690 | Exact |
| `cable_joint_cohorts_2022_2025.csv` | 34,272 | 33,600 | 33,600 | Exact |
| `cable_joint_inspections_2026.csv` | 8,568 | 8,400 | 8,400 | Exact |
| `substation_perimeter_patrol_2026.csv` | 540 | Excluded (non-reliability) | 540 excluded | Exact |
| `winter_access_road_clearing_2026.csv` | 420 | Excluded (non-reliability) | 420 excluded | Exact |

Grain checks:
- **E1**: 24 substations per district (4 `FIBER_PILOT` with 100% review and 100% blind fiber coverage; 20 `LEGACY_OIL_RELAY` with ~50% review coverage and 0% fiber coverage); zero cross-table district mismatches; `event_date` year matches `event_year` on 100% of rows.
- **E2**: `(span_id, panel_year)` unique in panel (`1,200 x 6 = 7,200`); `(span_id, quarter_label)` unique in telemetry (`1,200 x 24 = 28,800`); `nominal_tap_ref_deg` is constant per `span_id` (not per `sending_bus_id`).
- **E3**: `(breaker_id, cohort_year)` unique (`2,400 x 4 = 9,600`); every `(breaker_id, event_year)` in `2022..2026` has 2 or 3 `CONTACT_DRESS_SERVICE` rows and 3 `SPRING_RECHARGE_SERVICE` rows (0 breaker-years with zero services), and **0** `FAULT_CLEAR_TRIP` or `LINE_SWITCH_OP` events occur on the exact same date as the year's last service (so `>` and `>=` are identical).
- **E4**: `(joint_id, cohort_year)` unique (`8,400 x 4 = 33,600`); 2026 active fleet has 1,400 joints per district (8,400 total); cross-year check (`2024 Q4` vs `2025 Q1`, `2025 Q4` vs `2026 Q1`) confirms annual 4-quarter cohorts are drawn independently per year rather than continuing a 20-quarter trajectory.

### 2. Independent Derivation vs Author Figures (Deciding Quantities)

| District | E1 Derived / Author | E2 Derived / Author | E3 Derived / Author | E4 Derived / Author | Total Derived / Author | Window (Derived / Author) |
|---|---:|---:|---:|---:|---:|---|
| Kajaani | 78.12 / 78.12 | 120.64 / 120.64 | 255.87 / 255.87 | 50.29 / 50.29 | 504.92 / 504.92 | Autumn 2028 / Autumn 2028 |
| Kokkola | 208.84 / 208.84 | 237.97 / 237.97 | 210.29 / 210.29 | 183.94 / 183.93 | 841.03 / 841.02 | Spring 2028 / Spring 2028 |
| Kuopio | 90.39 / 90.39 | 92.77 / 92.77 | 74.78 / 74.78 | 34.78 / 34.78 | 292.72 / 292.72 | Defer 2029 / Defer 2029 |
| Oulu | 262.13 / 262.13 | 187.39 / 187.39 | 139.77 / 139.77 | 83.72 / 83.72 | 673.00 / 673.00 | Spring 2028 / Spring 2028 |
| Rovaniemi | 86.51 / 86.51 | 65.98 / 65.98 | 50.83 / 50.83 | 295.74 / 295.72 | 499.06 / 499.04 | Autumn 2028 / Autumn 2028 |
| Vaasa | 152.70 / 152.70 | 310.50 / 310.50 | 157.30 / 157.30 | 72.65 / 72.66 | 693.15 / 693.16 | Spring 2028 / Spring 2028 |
| **Network** | **878.69 / 878.69** | **1015.24 / 1015.24** | **888.84 / 888.84** | **721.11 / 721.09** | **3503.88 / 3503.86** | **6 of 6 match** |

Supporting intermediate figures and diagnostics checked:
- **Step 1**: Pilot slopes `k_d` reproduce to 4 decimals (`Kajaani 0.3125, Kokkola 0.3468, Kuopio 0.2672, Oulu 0.2208, Rovaniemi 0.5515, Vaasa 0.6230`, pooled `0.3912`); decompressed legacy lognormal multipliers reproduce to 4 decimals (`0.7495, 1.9168, 0.5673, 2.7757, 1.8360, 1.5174`); F1 2026 Oulu-minus-Kuopio spread reproduces (`structural 0.3737` vs `observed 0.3807`, `raw review 0.0888`, `pilot inverse OLS 0.1259`/`0.1260`).
- **Step 2**: Export/import balance reproduces (`50.0%` export in every district); OLS coefficients reproduce to 6 decimals (`v220 0.176167`, `age 0.010927`, `log_len 0.237378`, `signed_inter 0.047767`, `abs_shift 0.003549`, Duan `1.060508`); F2 2026 high-vs-low signed alignment contrast (`|r_hat * dispatch_shift_pct| > 5.0`) reproduces to 4 decimals (`1.0756` vs `observed 1.0465`, `unsigned 0.0043`, `RMSE 0.3370` vs `0.6200`).
- **Step 3**: Quasi-Poisson coefficients reproduce to 5-6 decimals (`wear 0.853185` vs `0.853177`, `a_contact 0.011525`, `a_spring 0.029163`, `age 0.019113`, `HEAVY_FAULT 0.288335` vs `0.288334`); 2026 fleet means reproduce (`Kajaani 100.21 kA, 31.84 cycles, 105.69 days` vs `Kuopio 16.82 kA, 5.07 cycles, 15.10 days`); F3 held-out 2025 top-vs-bottom quartile (`z(a_contact)+z(a_spring)`) reproduces to 4 decimals (`0.5820` vs `observed 0.6059`, `static 0.0871`/`0.0870`, `contact-only 0.4206`).
- **Step 4**: Unconstrained historical HMM EM reproduces `eps_hist = 0.023919` (`0.0239`), `mu_z_hat = (0.00376, 0.01394, 0.05335, 0.27264)` vs `(0.00377, 0.01394, 0.05335, 0.27265)`, historical lag-2 reversal `0.0316`, 2026 lag-2 reversal `0.2990`, district `eps26_d` (`0.3449, 0.4380, 0.5018, 0.4368, 0.5129/0.5128, 0.4523`), and F4 predicted lag-2 reversal (`0.3034` vs `0.2990`, unadjusted `0.0330`/`0.0329`).
- **Composite relative error**: `sum(|pred - obs| / obs)` gives `0.1004` (golden, exact) and `3.4113` (frontier trap, exact). For raw/hurried baseline, `3.5090` reproduces only if F3 uses static aggregates (`0.0870`); with snapshot-only F3 (`0.0070`), it is `3.6411` (flagged as FIX_NOW).

### 3. Internal Consistency and Gates B to E Summary

- **Arithmetic consistency**: All 6 district totals, 12 margins against 420.0 and 620.0 MWh/yr, and network sums reconcile to unrounded calculations (0.01 rounding differences on Kokkola, Oulu, E2 sum, and E4 sum are exact unrounded sums per Directive Section 6). Every figure agrees across Final Recommendation, Supplementary Questions 1 to 4, and Step-by-Step Solution.
- **Alternatives Box internal errors (FIX_NOW)**:
  - **Wrong Approach 1** states `Rovaniemi 441.11 MWh/yr (wrongly deferring Rovaniemi to 2029)`, which is arithmetically impossible since `441.11 >= 420.0` (Autumn 2028), and its exact five totals do not reproduce verbatim without stating how unreviewed legacy episodes are handled under pilot inverse OLS.
  - **Wrong Approach 2** states `5 of 6 districts misclassified` right after listing `Rovaniemi 442.83 (Autumn 2028)` and `Vaasa 626.16 MWh/yr` (Spring 2028), both of which match the golden schedule, so exactly **4 of 6** districts are misclassified.
- **Gate B (Every decisive fact present, no missing vocabulary)**: PASS. Every threshold (`420.0`, `620.0`), 2028 outlook scale factor, age rule (`+2`), conformance rule, unit conversion formula, distractor exclusion, and specification selection standard sits explicitly inside `pohjanmaa_2028_overhaul_dispatch_directive.pdf` and `district_asset_outlook_2028.csv`. All distinctive action terms in Final Recommendation appear verbatim in the shipped files.
- **Gate C / D / E**: PASS. Every committed call and graded figure is uniquely forced with zero unpinned call-flipping alternatives; prompt pins WHAT is asked without leaking method.

---

## Part B: Determinism Analysis

### 1. Committed Answer and Deciding Steps

- **Committed schedule**: Spring 2028 (`Kokkola 841.02`, `Vaasa 693.16`, `Oulu 673.00`); Autumn 2028 (`Kajaani 504.92`, `Rovaniemi 499.04`); Defer 2029 (`Kuopio 292.72`); network total `3503.86 MWh/yr`.
- **Four independent deciding steps** (each flips at least one district if modeled with the tempting shortcut):
  1. **Step 1 (E1)**: Structural anchoring decompression of legacy oil-relay reviews using district pilot slopes `k_d` (separates `Oulu 262.13` Spring from pilot-inverse OLS `146.53` / raw reviews `129.75` Autumn).
  2. **Step 2 (E2)**: Nominal-tap-centered span-level busbar phase-angle flow polarity (`r_hat * dispatch_shift_pct`) after converting `mrad` to degrees (separates `Vaasa 310.50` Spring from unsigned OLS `181.74` / unsigned Gamma `197.95` Autumn).
  3. **Step 3 (E3)**: Per-breaker post-service contact-dress kA (`a_contact`) and spring-recharge cycles (`a_spring`) rebuilt from the 581,690-row RTU pulse log (separates `Kajaani 255.87` Autumn and `Kuopio 74.78` Defer from static annual totals `114.41 / 224.40` and depot snapshot `115.39 / 220.30`, which flip both districts).
  4. **Step 4 (E4)**: 4-state quarterly HMM deconvolution of 2026 symmetric grading noise `eps26_d` holding structural transition matrix `P_hat` fixed (separates `Rovaniemi 295.72` Autumn from raw 2026 Q4 `185.05` and Q1-Q4 trajectory OLS `193.24`, which flip Rovaniemi to Defer 2029).

### 2. Alternatives Box Verification (All 6 Valid Routes + Both Wrong Approaches)

| Box Entry | Source | Recomputed Figures | Author Stated | Band Status | Call Flip? | Pin Check |
|---|---|---|---|---|---|---|
| `V1_02` Deming EIV (`lam=29`) | Box valid | Oulu `261.09`, Kokkola `208.39` | Oulu `261.09`, Kokkola `208.39` | All 6 in band | None | Valid route (note: `lam=1` orthogonal Deming wrongly assumes equal sensor/desk error and drops Oulu to `235.02`, still Spring) |
| `V1_04` EB episode posterior | Box valid | Oulu `262.08`, Kuopio `90.43` | Oulu `262.08`, Kuopio `90.43` | All 6 in band | None | Valid route |
| `V2_02` Gamma log-link GLM | Box valid | Vaasa `309.97`, Kuopio `93.22` | Vaasa `309.97`, Kuopio `93.22` | All 6 in band | None | Valid route |
| `V3_01` Freq x Sev Poisson | Box valid | Kajaani `259.14`, Kuopio `75.03` | Kajaani `259.14`, Kuopio `75.03` | All 6 in band | None | Valid route |
| `V3_07` Tweedie IRLS (`p=1.5`) | Box valid | Kajaani `258.70`, Kokkola `210.25` | Kajaani `258.70`, Kokkola `210.25` | All 6 in band | None | Valid route |
| `V4_07` Baum-Welch EM / `V4_01` Marginal `pi4` | Box valid | EM (40 it / conv): Rvn `295.71`/`295.74`, Kuo `34.94`/`34.78`; Marg: Rvn `295.29`, Kuo `34.75` | Rvn `295.68` and `295.27`, Kuo `34.96` | All 6 in band | None | Valid routes |
| Wrong Approach 1 (Frontier trap) | Box wrong | Closest combo (`e1_inv_half` + unsig OLS + static QP + Q1-Q4 dummies): Kjn `392.96`, Kkl `597.46`, Kuo `598.39`, Oul `570.09`, Rvn `439.25`, Vaa `604.16` | Oul `570.94`, Vaa `607.31`, Kjn `396.01`, Rvn `441.11` (mislabeled Defer!), Kuo `600.36` | All 4 steps OOB | Flips Kjn, Kkl, Kuo, Oul, Vaa (Rvn stays Autumn at `441.11`!) | **PINNED** by Directive Section 6 (`F1 0.1260 vs 0.3807`, `F2 0.0043 vs 1.0465`, `F3 0.0870 vs 0.6059`, `F4 0.0329 vs 0.2990`, composite `3.4113 vs 0.1004`); **FIX_NOW** to correct Rovaniemi label and quote exact reproducible combo |
| Wrong Approach 2 (Unadjusted baseline) | Box wrong | Kjn `397.33`, Kkl `605.96`, Kuo `593.91`, Oul `577.91`, Rvn `442.95`, Vaa `626.35` | Kjn `397.35`, Kkl `605.99`, Kuo `593.95`, Oul `577.89`, Rvn `442.83`, Vaa `626.16` (mislabeled 5 of 6!) | All 4 steps OOB | Flips 4 of 6 (Kjn, Kkl, Kuo, Oul); Rvn & Vaa match | **PINNED** by Directive Section 6 (composite error `3.6411` with snapshot F3 `0.0070`, or `3.5090` with static F3 `0.0870`, vs golden `0.1004`); **FIX_NOW** to change `5 of 6` to `4 of 6` and reconcile `3.5090` vs `3.6411` |

### 3. Comprehensive Fork Battery (34 Concrete Forks Run in Code)

Every row below was executed in `python3 -I` on the shipped workspace files. "Call Flip?" tests replacing that subsystem's output while holding the other three subsystems at golden values.

| # | Category / Subsystem | Fork Tested | Key Recomputed Figures (MWh/yr) | Leaves Band? | Call Flip? | Pin / Refutation (Quoted or Computed) |
|---|---|---|---|---|---|---|
| 1 | Cleaning / Conformance | E1 keeping `B2027_01_RETRY` dupes & `TEST`/`CANCELLED` | Oulu `260.84`, Kkl `211.60`, Kuo `92.04` | No (0/6) | No | Stated pin: Directive Sec. 5 ("removing exact batch-retry duplicates and excluding TEST or CANCELLED diagnostic rows") |
| 2 | Scope / Distractors | Patrol (540 rows) & Snow-clearing (420 rows) logs | 0 MWh columns (EUR, hours, km, tonnes only) | N/A | No | Stated pin: Directive Sec. 1 ("Routine site security patrols and civil winter road maintenance sit outside equipment reliability energy accounting") |
| 3 | E1 Fitted Form | Include pilot intercept `a_d` in decompression `(mean(y)-a_d)/k_d` | Oulu `260.16`, Kkl `211.30`, Kuo `90.52` | No (0/6) | No | Defensible variant inside band (`|a_d| <= 0.0066, p > 0.23`) |
| 4 | E1 Fitted Form | No-intercept pilot OLS (`y ~ 0 + x`) | Oulu `262.12`, Kkl `209.09`, Kuo `90.41` | No (0/6) | No | Defensible variant inside band |
| 5 | E1 Estimator Family | Huber robust regression for pilot `k_d` | Oulu `257.39`, Kkl `209.06`, Kuo `90.57` | No (0/6) | No | Defensible variant inside band |
| 6 | E1 Weighting | WLS pilot regression weighted by `provisional_scada_mwh` | Oulu `261.89`, Kkl `209.08`, Kuo `90.20` | No (0/6) | No | Defensible variant inside band |
| 7 | E1 Estimator Family | Deming EIV (`lam=10` vs orthogonal `lam=1`) | `lam=10`: Oulu `259.13` (0 OOB); `lam=1`: Oulu `235.02`, Kkl `197.73` (4 OOB) | `lam=10`: No; `lam=1`: Yes | No (`Oulu 645.9` still Spring) | `lam=1` wrongly assumes blind fiber-optic audits have equal error variance to anchored desk reviews (`sig_rev = 0.139`) |
| 8 | E1 Time Window | 3-year closed window `2024-2026` vs 4-year `2023-2026` | Oulu `261.08`, Kkl `206.04`, Rvn `89.58` (band max `89.12`) | 1/6 (Rvn +0.46) | No | Stated pin: Directive Sec. 2 ("the 4-year closed annual average total actual transformer outage energy") |
| 9 | E1 Stratification | Pooled anchoring slope `k_pool = 0.3912` across all 6 districts | Oulu `171.20`, Kkl `190.66`, Kuo `101.20` | Yes (5/6) | **Yes: Oulu Spring->Autumn (582.1)** | **Data-refuted & Sec. 6 pin**: pilot slope heterogeneity `F(5, 4013) = 180.08, p = 2.15e-173`; 2026 OOT pilot RMSE worsens `0.1329 -> 0.1465` |
| 10 | E1 Constants / Order | Omit Jensen `0.5*var_leg` / omit `-sig_rev^2` / omit `xfmr_load_scale_2028` | Oulu `243.82` / `314.81` / `229.94` | Yes (4-6/6) | No | Standard lognormal expectation identity, deconvolution identity, and Directive Sec. 2 ("multiplied by the district's filed 2028 transformer load factor") |
| 11 | E1 Strongest Rival | Pilot-trained inverse OLS (`x_fib ~ a + b*y_rev`) | Oulu `146.53`, Kkl `170.71`, Kuo `120.75` | Yes (6/6) | **Yes: Oulu Spring->Autumn (557.4)** | **Pinned**: Directive Sec. 6 (`F1 = 0.1259` vs obs `0.3807`, structural `0.3737`) + standard non-transportability of inverse regression under prior shift (`E[x_pil] ≈ 0 != E[x_leg]`) |
| 12 | E1 Rival Baseline | Raw engineer desk reviews / naive pilot ratio (`sum(fib)/sum(rev)`) | Oulu `129.75` / `137.37`, Kkl `143.23` / `155.10` | Yes (6/6) | **Yes: Oulu Spring->Autumn (540.6 / 548.2)** | **Pinned**: pilot anchoring slopes `k_d = 0.2208..0.6230 << 1` and Directive Sec. 6 (`F1 = 0.0888` vs obs `0.3807`) |
| 13 | E2 Scope / Population | Filter to `voltage_kv == 110` only (literal Sec. 1 shorthand) | Vaasa `196.45`, Kkl `137.00`, Oulu `116.07` | Yes (6/6) | **Yes: Oulu (601.7) & Vaasa (579.1) Spring->Autumn** | **Stated pin**: Directive Sec. 3 explicitly defines E2 "across all active 110 kV and 220 kV overhead transmission spans on the asset register" and "evaluate every registered span" |
| 14 | E2 Unit Conversion | Omit `mrad -> deg` conversion on 7,481 rows | Vaasa `202.01`, Kkl `174.54`, Kuo `139.61` | Yes (6/6) | **Yes: Vaasa Spring->Autumn (584.7)** | **Stated pin**: Directive Sec. 5 ("degrees = milliradians * 180 / (1000 * pi)") |
| 15 | E2 Centering | Uncentered busbar angle (ignore `nominal_tap_ref_deg`) | Vaasa `197.55`, Kkl `169.37`, Kuo `142.96` | Yes (6/6) | **Yes: Vaasa Spring->Autumn (580.2)** | **Pinned**: Directive Sec. 3 ("alongside each busbar's fixed nominal transformer-tap reference angle") + Sec. 6 2026 OOT (`RMSE 0.5847 vs 0.3370`, `F2 0.1366 vs 1.0465`) |
| 16 | E2 Aggregation Unit | Average centered angle by `sending_bus_id` instead of `span_id` | Vaasa `222.67`, Kkl `173.25`, Kuo `138.46` | Yes (6/6) | **Yes: Vaasa Spring->Autumn (605.3)** | **Pinned**: file grain `(span_id, quarter_label)`, 93.3% of buses mix export & import spans, and Sec. 6 2026 OOT (`RMSE 0.5825 vs 0.3370`, `R2 0.3277 vs 0.7671`, `F2 0.2083 vs 1.0465`) |
| 17 | E2 Estimator Family | Quasi-Poisson GLM / Ridge (`alpha=1, 10`) / Huber+Duan / Lognormal smearing | Vaasa `308.91` to `310.57`, Kkl `236.26` to `238.92` | No (0/6) | No | All defensible estimators inside every band |
| 18 | E2 Fitted Form | Span Fixed Effects (1,200 FEs) / Extra covs (`terrain`, `r_hat`) / Annual `r_yr` / Binary `sign(r)` | Vaasa `306.87` to `311.13`, Kkl `232.32` to `239.04`, Kuo `90.12` to `94.68` | No (0/6) | No | All defensible specifications (including 1,200-FE panel) inside every band |
| 19 | E2 Time Window | 5-year windows (`2022-2026` and `2021-2025`) | Vaasa `309.72` / `310.07`, Kkl `240.00` / `235.80` | No (0/6) | No | Inside every band |
| 20 | E2 Constants / Age | Omit `/10.0` scaling on `r_hat` / Omit Duan smearing / `age+0` | No `/10`: identical; No Duan: Vaasa `292.78` (6 OOB); `age+0`: Vaasa `303.79` (0 OOB) | No Duan: Yes; others: No | No | `/10.0` is prediction-invariant; omitting Duan violates `E[exp(Y)]` expectation; Directive Sec. 3 pins `2026 registered age plus 2 years` |
| 21 | E2 Strongest Rival | Unsigned magnitude OLS+Duan / Unsigned Gamma GLM | Vaasa `181.74` / `197.95`, Kkl `159.97` / `174.44`, Kuo `150.66` / `163.83` | Yes (6/6) | **Yes: Vaasa Spring->Autumn (564.4 / 580.6)** | **Pinned**: Directive Sec. 6 2026 OOT validation (`F2 = 0.0043` vs obs `1.0465`, signed `1.0756`; `RMSE 0.6200` vs `0.3370`) |
| 22 | E3 Boundary / Clock | Same-day service events (`>` vs `>=`) and cross-year carry-over | 0 same-day events; 0 zero-service breaker-years -> exact identity | No (0/6) | No | Forced by data: every breaker has 2-3 services every year and 0 operational pulses on a last-service date |
| 23 | E3 Estimator Family | NegBin Freq x Sev / Tweedie `p=1.25` / Ridge QP / 3-yr (`2023-2025`) / Full+Annual totals | Kajaani `255.84` to `259.14`, Kkl `209.22` to `210.31`, Kuo `74.62` to `76.42` | No (0/6) | No | All defensible estimators inside every band |
| 24 | E3 Neighbor Family | Two-Part Hurdle (Logit+Gamma / Cloglog+Gamma) | Kjn `250.98`/`251.91`, Rvn `48.23`/`48.36` (band min `49.10`) | 1/6 (Rvn -0.87) | No | Misspecified for compound Poisson-Gamma count-severity; worse 2025 OOT (`PoissonDev 587.09 vs 558.00`, `RMSE 0.3178 vs 0.2775`, `F3 0.5377 vs 0.5820`) |
| 25 | E3 Partial Features | Contact-only (`a_contact`), Spring-only (`a_spring`), or Days-since-service proxy | Kjn `189.53` / `175.31` / `278.87` | Yes (3-6/6) | No | Refuted by 2025 OOT validation: `F3 = 0.4206` (contact-only) and `0.3293` (days proxy, `PoissonDev 809.92 vs 558.00`) vs full `0.5820` (obs `0.6059`) |
| 26 | E3 Constants / Age | `age+0` (2026 age) / Omit `breaker_duty_scale_2028` / Linear level OLS | Kjn `246.27` / `232.61` / `270.98` | Yes (5-6/6) | No | Stated pin: Directive Sec. 4 (`2026 age plus 2 years`, `multiplied by the district's filed 2028 breaker duty factor`); linear OLS permits negative risk and ignores log-multiplicative count rate |
| 27 | E3 Strongest Rival | Static annual pulse aggregates (`a_contact_tot`, `a_spring_tot`) / Depot snapshot only | Kjn `114.41` / `115.39`, Kuo `224.40` / `220.30` | Yes (6/6) | **Yes: Kajaani Autumn->Defer (363.5/364.4) & Kuopio Defer->Autumn (442.3/438.2)** | **Pinned**: Directive Sec. 6 held-out 2025 validation (`F3 = 0.0870` and `0.0070` vs obs `0.6059`, post-service `0.5820`) |
| 28 | E4 Solvers & Seeds | L-BFGS-B / Nelder-Mead / Random seeds `42, 101, 777, 999` (hist + 2026) | Rvn `295.73` to `295.74`, Kkl `183.94`, Kuo `34.23` to `34.78` | No (0/6) | No | Strictly unimodal likelihood; completely seed-invariant |
| 29 | E4 Fitted Form | Upper-triangular `P_hat` / Posterior-weighted `mu_z` / 3-yr hist (`2023-2025`) / Cable-type stratified (`XLPE`/`PILC`) | Rvn `292.40` to `298.36`, Kkl `182.86` to `184.75`, Kuo `33.95` to `35.78` | No (0/6) | No | All defensible HMM specifications inside every band |
| 30 | E4 Stratification | District-specific historical `P_d` and `mu_d` / Pooled `eps_26` across 6 districts | Dist `P_d`: Kjn `52.22` (+0.07 OOB), Rvn `296.34`; Pooled `eps_26`: Rvn `276.75`, Kuo `45.43` (3 OOB) | 1/6 and 3/6 | No | Pooled `eps_26` massively rejected by 2026 LRT (`2*ΔLL = 214.6, df=5, p < 1e-43`); district `P_d` overfits 6x when historical failure rates by grade are homogeneous across districts |
| 31 | E4 Emission Matrix | Adjacent-grade (ordinal tridiagonal) noise vs Symmetric noise | Rvn `117.20`, Kkl `106.26`, Kuo `61.40` | Yes (5/6) | **Yes: Rovaniemi Autumn->Defer (320.5)** | **Data-refuted & Sec. 6 pin**: symmetric noise beats adjacent noise by **`ΔLL = +8,108`** (`LL -44,258.9 vs -52,366.6`); 2026 1-quarter `G4 -> G1` jumps are `26.28%` (1,471 transitions), exceeding `G4 -> G2` (`20.42%`, 1,143), directly proving non-adjacent symmetric noise |
| 32 | E4 Emission Matrix | Unrestricted 4x4 emission matrix per district (EM, +66 extra params) | Rvn `296.67`, Kkl `185.29`, Kuo `87.78` | Yes (4/6) | No (`Kuopio 345.7` still Defer) | Rejected by AIC (`+65.8` worse), BIC (`+530` worse), and LRT (`2*ΔLL = 66.2, df=66, p = 0.47`); suffers weak identifiability in low-criticality Kuopio |
| 33 | E4 Constants | Omit `joint_exposure_scale_2028` | Rvn `264.05`, Kkl `170.31`, Kuo `35.49` | Yes (5/6) | No | Stated pin: Directive Sec. 5 ("multiplied by the filed 2028 cable-joint exposure factor") |
| 34 | E4 Strongest Rivals | Raw 2026 Q4 grades / Q1-Q4 trajectory OLS (dummies) / Median Q1-Q4 denoising | Rvn `185.05` / `193.24` / `128.74`, Kuo `86.78` / `91.12` / `45.24` | Yes (6/6) | **Yes: Rovaniemi Autumn->Defer (388.4 / 396.6 / 332.1)** | **Pinned**: Directive Sec. 6 2026 sequence consistency (`F4` lag-2 reversal `0.0329` vs observed `0.2990`, HMM `0.3034`) |

### 4. Convention Check (Part B Step 5)

No model runs exist yet; checked against every choice point where our independent first derivation differed or could plausibly differ:
- **E4 historical transition matrix constraint (upper-triangular vs unconstrained)**: Our first run tried upper-triangular `P_hat` (`eps_hist = 0.0307`, `Rovaniemi 294.81`, `Kuopio 35.07`), whereas the author's exact `0.0239` uses unconstrained `P_hat` (`Rovaniemi 295.74`, `Kuopio 34.78`). **Classification**: **forced** by historical log-likelihood (`ΔLL = +445.2` for unconstrained over upper-triangular, reflecting ~1% true remediation transitions), and **both** variants sit comfortably inside every E4 band with zero flips.
- **E2 `110 kV` shorthand in Section 1 vs `110 kV and 220 kV` in Section 3**: **Classification**: **stated** (`Directive Section 3` explicitly states `"across all active 110 kV and 220 kV overhead transmission spans on the asset register"` and `"evaluate every registered span"`).
- **E2 `/ 10.0` normalization of `r_hat`**: **Classification**: prediction-invariant scaling (leaves every E2 MWh/yr figure identical to machine precision); only affects the reported per-unit slope wording in Supp Q2 (`FIX_NOW` wording clarity).
- **Every other operational rule** (4-year E1 average, `+2` 2028 ages for E2/E3, 2028 outlook scale factors, `mrad -> deg`, `VALID`/dedup conformance, excluding patrol/snow logs, 420/620 thresholds with strict `< 420` and `>= 620`, out-of-time/consistency selection rule): **stated** verbatim in `pohjanmaa_2028_overhaul_dispatch_directive.pdf`.

### 5. Prompt-Instruction Replay and Literally Named Population (Part B Step 6 & Rule 4)

Replaying every sentence of `prompt.txt` literally:
1. `"When should Pohjanmaa Alueverkko schedule each regional substation district's 2028 major overhaul window against the 420 and 620 MWh annual equipment-failure outage thresholds?"` -> Literally names all six regional substation districts (`Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, Vaasa`) and the 420 and 620 MWh/yr thresholds. The author's answer prices this exact population and applies the Directive Section 1 thresholds literally (`< 420.0` Defer 2029; `420.0 <= E_tot < 620.0` Autumn 2028; `>= 620.0` Spring 2028).
2. `"Asset planning needs each district's 2028 overhaul slot and subsystem failure-energy breakdown estimated from the closed records through December 2026 in a scheduling CSV."` -> Literally followed: closed records through 31 December 2026 only, 6-row CSV schedule with `E1, E2, E3, E4`, totals, and margins.
3. `"Put the supporting schedules and calculations in a workbook opening on the district calls."` -> Literally followed per Directive Section 6 and Supplementary Questions 2 to 4.

Zero prompt-instruction departures.

### 6. Margin and Robustness (Part B Step 7)

Tested across **1,400 Cartesian combinations** of clean defensible estimators (`8 E1 x 7 E2 x 5 E3 x 5 E4`), across the **worst-case corners of the author's stated bands**, and across **all 8 `+/-20%` single-subsystem forcing perturbations**:

| District | Golden Total | Nearest Threshold | Gap to Line | 1,400-Combo Range | Combo Spread | Gap / Spread | Min Clearance | Band-Corner Range | Crossings |
|---|---:|---:|---:|---|---:|---:|---:|---|---:|
| Kokkola | 841.02 | 620.0 | +221.02 | [835.87, 846.36] | 10.49 | 21.06x | 215.87 | [815.75, 866.30] | 0 |
| Vaasa | 693.16 | 620.0 | +73.16 | [690.32, 697.17] | 6.86 | 10.67x | 70.32 | [672.33, 717.99] | 0 |
| Oulu | 673.00 | 620.0 | +53.00 | [666.12, 674.30] | 8.18 | 6.48x | 46.12 | [652.63, 695.39] | 0 |
| Kajaani | 504.92 | 420.0 | +84.92 | [503.43, 510.68] | 7.24 | 11.73x | 83.43 | [489.73, 520.44] | 0 |
| Rovaniemi | 499.04 | 420.0 | +79.04 | [494.28, 501.85] | 7.58 | 10.44x | 74.28 | [483.83, 515.78] | 0 |
| Kuopio | 292.72 | 420.0 | -127.28 | [290.77, 296.15] | 5.38 | 23.67x | 123.85 | [283.90, 302.65] | 0 |

- Even under the tightest district (`Oulu`, `+53.00 MWh/yr` above 620.0), the gap is **6.48x** the full Cartesian variant spread (well above the 2x thin-margin threshold).
- All 8 `+/-20%` single-subsystem forcing perturbations (`E1..E4` scaled by `0.8` or `1.2`) produce **0 flips** (minimum clearance `0.58 MWh/yr` under `E1 x 0.8` on Oulu, `11.06 MWh/yr` under `E2 x 0.8` on Vaasa, `19.90 MWh/yr` under `E4 x 0.8` on Rovaniemi, `25.06 MWh/yr` under `E3 x 0.8` on Kajaani).

### 7. Reproducibility and Seeds (Part B Step 9)

Steps 1 to 3 are purely deterministic closed-form OLS / convex IRLS GLM fits. Step 4 uses iterative Baum-Welch EM (historical `P_hat`, `eps_hist`) and BFGS MLE (2026 `pi1_d`, `eps26_d`), and does not explicitly state its initialization/seed in Step 4.2/4.3. Rerunning both historical EM and 2026 BFGS/EM from multiple random initializations (`seed = 42, 101, 777, 999`) and across 4 optimizers (`BFGS`, `L-BFGS-B`, `Nelder-Mead`, `EM`) converges to the identical global maximum (`eps_hist = 0.023919`, `Rovaniemi 295.74`, `Kuopio 34.78`, 0 OOB, 0 flips). Stating the deterministic initialization in Step 4 is a `FIX_NOW` polish item, not a fail.

### 8. Data Anomalies and Giveaways (Part B Steps 10 and 11)

- **Data anomalies**: Every anomaly (`B2027_01_RETRY` duplicates, `TEST`/`CANCELLED` diagnostic rows, district casing/whitespace, mixed Finnish/ISO dates, 7,481 `mrad` telemetry rows) has an explicit conformance policy in Directive Section 5, zero ambiguous boundary rows, and zero missing join keys.
- **Giveaways**: None. Automated sweep across `pohjanmaa_2028_overhaul_dispatch_directive.pdf` (text and PDF metadata) and all CSV schemas/files returned 0 hits for any golden figure (`841.02`, `693.16`, `673.00`, `504.92`, `499.04`, `292.72`, `3503.86`, `262.13`, `310.50`, `255.87`, `295.72`) or method-leak term (`anchoring`, `hmm`, `baum-welch`, `duan`, `decompression`, `deconvolution`).

### 9. Part B Decision

**Determinism: `pinned`**. Every call-flipping alternative has a quoted Directive pin or decisive empirical refutation, the convention check finds zero unstated or contradicted deciding rules, the prompt-instruction replay passes literally, no defensible variant crosses a threshold (minimum gap/spread ratio `6.48x`), optimization is seed-invariant, and there are zero giveaways.

---

## Fix

- **Where**: `solution` only (`submission.md`). **`prompt`: none. `input_files`: none.**
- **Exact `FIX_NOW` edits in `submission.md`**:
  1. **`Alternative Answers / Paths`, Tempting Wrong Approach 1**:
     - Correct the Rovaniemi classification: `441.11 MWh/yr` is **Autumn 2028** (`>= 420.0 MWh/yr`), NOT `"wrongly deferring Rovaniemi to 2029"`. Either report Rovaniemi's combined frontier-trap total accurately as Autumn 2028 (noting that Step 4 failure in isolation drops Rovaniemi to `396.6 MWh/yr` Defer 2029) and include Kokkola's demotion (`Spring -> Autumn`), AND specify the exact pilot-inverse OLS convention used (e.g., whether unreviewed legacy episodes use SCADA or the mean predicted multiplier) so all quoted district totals reproduce verbatim.
  2. **`Alternative Answers / Paths`, Tempting Wrong Approach 2**:
     - Change `"(5 of 6 districts misclassified)"` to `"(4 of 6 districts misclassified; Kajaani, Kokkola, Kuopio, and Oulu)"`, since both Rovaniemi (`442.83`, Autumn 2028) and Vaasa (`626.16`, Spring 2028) match the golden schedule.
  3. **`Supplementary Question 4` and `Alternative Answers / Paths`, Tempting Wrong Approach 2**:
     - Reconcile the raw/hurried composite relative error: update `3.5090` to `3.6411` if using the depot snapshot-only F3 (`0.0070`) named in Wrong Approach 2, or explicitly list the four F1 to F4 components (`0.0888`, `0.0043`, `0.0870`, `0.0329`) if keeping `3.5090`.
  4. **Rebuildability sentences (Rule 6 polish)**:
     - **Step 1.2**: note pilot OLS includes an intercept (`y ~ 1 + x`, `sig_rev^2 = RSS / (n - 2)`), while Step 1.3 sets `mu_leg = mean(y_leg) / k_d` (`|a_d| <= 0.0066`).
     - **Step 2.3 & Supp Q2**: state the F2 contrast threshold `|r_hat * dispatch_shift_pct| > 5.0`, clarify in Supp Q2 that `0.047767` is per 10-degree polarity unit `r_hat`, and optionally align `"110 kV overhead conductor"` to `"110/220 kV overhead conductor"` in Final Recommendation and Step 2 heading to match Directive Section 3.
     - **Step 3.3**: state the F3 phase-quartile score `z(a_contact) + z(a_spring)`.
     - **Step 4.2 & 4.3**: state that `P_hat` is an unconstrained 4x4 row-stochastic transition matrix, that `mu_z_hat` is estimated via OLS on Q4 posterior probabilities, and state the deterministic initialization (e.g., uniform `pi1 = 0.25`, `eps = 0.35`, verified invariant across random seeds `42, 101, 777, 999`).
     - **`Alternative Answers / Paths`, `V1_02`**: note the Deming error-variance ratio (`lambda ≈ 29`, reflecting blind fiber-sensor precision relative to desk-review noise).
