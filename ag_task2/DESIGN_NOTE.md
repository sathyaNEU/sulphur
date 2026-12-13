# ag_task2: Certifying Estonia's CY 2026 register-based occupied dwelling census across eight statistical counties

## Stump core

```
=== ag_task2 v4 ESTONIAN MUNICIPAL POPULATION & DWELLING REGISTER OFFICE (ESTONIA, 2026) ===
CEILING = 10.00% INCLUSIVE (Mandatory Field Re-Enumeration >= 10.00%; Direct Register Publication < 10.00%)

County        |  True  |   C1  |   C2  |   C3  | Total  | Call | RigML  | Reflx
Harju Urban   |  13.54 |  4.35 |  5.91 |  3.29 |  13.55 |    1 |  14.24 |  12.85
Harju Rural   |  10.99 |  2.58 |  5.48 |  2.99 |  11.05 |    1 |   9.92 |   7.57
Tartu         |  11.62 | 10.24 |  0.47 |  1.02 |  11.73 |    1 |   9.30 |   6.90
Ida-Viru      |   8.08 |  4.29 |  2.20 |  1.67 |   8.15 |    0 |  11.11 |  11.42
Parnu         |   8.30 |  1.68 |  5.22 |  1.60 |   8.50 |    0 |  10.42 |   8.84
Laane-Viru    |   9.00 |  0.51 |  4.94 |  3.47 |   8.92 |    0 |  10.41 |  11.47
Viljandi      |   5.09 |  3.28 |  0.57 |  1.24 |   5.10 |    0 |   5.12 |   5.67
Saare         |  11.49 |  3.65 |  2.57 |  5.22 |  11.45 |    1 |   8.01 |   8.63

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Harju Rural | 10 | 11.05 | 0.215 | 7.569 | 7.567 | 9.923 | S2 |
| Harju Urban | 10 | 13.55 | 0.253 | 12.85 | 12.80 | 14.24 | forced |
| Ida-Viru | 10 | 8.148 | 0.103 | 11.42 | 11.39 | 11.11 | forced |
| Laane-Viru | 10 | 8.922 | 0.171 | 11.47 | 11.49 | 10.41 | forced |
| Parnu | 10 | 8.501 | 0.161 | 8.836 | 8.845 | 10.42 | forced |
| Saare | 10 | 11.45 | 0.086 | 8.626 | 8.616 | 8.012 | S3 |
| Tartu | 10 | 11.73 | 0.254 | 6.897 | 6.910 | 9.297 | S1 |
| Viljandi | 10 | 5.096 | 0.078 | 5.666 | 5.665 | 5.123 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| C1_LaaneViru | Step1 | 0.51 | 0.34 to 0.95 | moves | - | - | lost |
| C1_Tartu | Step1 | 10.24 | 9.93 to 10.55 | moves | - | - | lost |
| C2_HarjuRural | Step2 | 5.48 | 5.32 to 5.65 | - | moves | - | lost |
| C2_Parnu | Step2 | 5.22 | 5.06 to 5.37 | - | moves | - | lost |
| C3_IdaViru | Step3 | 1.67 | 1.62 to 1.77 | - | - | moves | lost |
| C3_Saare | Step3 | 5.22 | 5.07 to 5.38 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

AUDIT PASS: flips=0/1728, stumped=25/25, min_margin=0.661pp
CORE PASS level 5
```

- **Unobserved part:** True CY 2026 Total Register Error Rate (`Total_c = C1_c + C2_c + C3_c`, percent of registered occupied dwellings) for each of Estonia's eight statistical counties (`Harju Urban`, `Harju Rural`, `Tartu`, `Ida-Viru`, `Parnu`, `Laane-Viru`, `Viljandi`, `Saare`) evaluated against the inclusive `10.00%` Mandatory Field Re-Enumeration ceiling. None of the three additive components is directly observed at year-end 2026 in any shipped table: (1) `C1` uncanvassed address-frame drift at each county's 31 December 2026 canvass-cycle position, (2) `C2` 2026 valuation-roll primary-residence misclassification after updated municipal exemption caps, and (3) `C3` true annual origin-attributed inter-county duplicate-registration error burden.
- **Instruments:** (1) `municipal_canvass_audit_history_2020_2026.csv` (24,000 deduplicated audit batches across 96 municipalities) paired with `municipal_field_canvass_register_2016_2026.csv` (`FULL_CANVASS` completion dates and non-resetting `SPOT_CHECK` desk reviews) and `county_canvass_schedule_2026.xlsx` (scheduled cycle lengths and year-end dates); naive county mean reads `Tartu 5.41%` / `Laane-Viru 3.97%` and linear OLS sawtooth reads `Tartu 7.80%` / `Laane-Viru 2.77%` vs `10.24%` / `0.51%` golden. (2) `dwelling_exemption_audits_2022_2026.csv` (48,000 deduplicated parcel-batch audits) paired with `municipal_tax_parameters_2022_2026.csv` (annual municipal homestead exemption caps and local fiscal parameters) and `parcel_valuation_roll_2026.csv` (24,000 assessed parcels for 2026); smooth valuation models ignoring caps read `Harju Rural 0.62%`, and multiplicative Poisson/Log-OLS crossing GLMs read `Harju Rural 3.87%` / `3.02%` and `Parnu 6.09%` / `11.67%` vs `5.48%` / `5.22%` golden. (3) `daily_district_duplicate_telemetry_2022_2026.csv` (73,000 daily district rows = 40 districts x 1,825 days) paired with `duplication_incident_bulletins_2022_2026.csv` (248 formal incident bulletins); formal bulletins assign `Ida-Viru 5.20%` and `Saare 1.74%` vs `1.67%` and `5.23%` golden.
- **Referee:** Self-contained non-target falsification checks F1-F3 (`observes_target: false`, zero calibration handle): F1 linear OLS intercepts collapse across all 8 counties (`2.62%` to `2.82%`, pooled `2.75%`, homogeneity `chi2/df = 1.057`), while quadratic TWFE `t(q^2)` rejects linearity from `-17.8` to `+24.8` (`min |t| = 10.5`) and 2026 held-out RMSE favors nonlinear (`1.697` vs `1.806` pp); F2 2026 held-out crossing RMSE favors additive over both multiplicative Log-OLS and Poisson in BOTH linear pp (`1.277` vs `1.897` Poisson / `3.661` Log-OLS) AND log-space (`0.9394` vs `1.0883`), while baseline-ordered crossing jumps stay flat additive (`2.87` to `3.41` pp) as log-ratios collapse `3.23x` (`0.70` to `2.26`); F3 quiet-day MAD floors separate quiet (`0.82` to `0.86/10k`) from noisy (`2.37` to `2.87/10k`) counties by `3.2x`, and synoptic-stripped lag-3 CCF gives `Saare -> Ida-Viru = +0.521` vs reverse `+0.019` (`asymmetry = +0.503`).
- **Strongest standard route:** Linear canvass sawtooth with precision-weighted pooled intercept (`Tartu` drops to `9.30%`, `Laane-Viru` rises to `10.41%`, refuted by F1 `|t(q^2)| >= 10.5`), multiplicative Poisson log-link GLM on joined tax-cap crossings (`Harju Rural` drops to `9.92%`, `Parnu` rises to `10.42%`, refuted by F2 `1.897` vs `1.277` pp RMSE and `3.23x` log-ratio collapse), and formal incident-bulletin county attribution (`Ida-Viru` rises to `11.11%`, `Saare` drops to `8.01%`, refuted by F3 `+0.503` lag-3 CCF asymmetry). Combined rigorous ML route scores `10/100` on v6 rubric and misclassifies six of eight counties.
- **Said out loud:**
  - `S1` (`L139`, `state_reset_at_inspection`): "Address-frame drift between staggered municipal field canvasses is nonlinear (concave saturation vs convex acceleration) rather than a linear sawtooth ramp." Still leaves 4 dependent steps: extract `FULL_CANVASS` completion dates excluding desk `SPOT_CHECK` rows, reconstruct exact elapsed cycle fraction `q(t)` per audit and at `2026-12-31`, test curvature (`q^2`) per county despite collapsed linear intercepts, and fit county-specific nonlinear decay curves evaluated at `q_2026_12_31`.
  - `S2` (`L142`, `response_at_crossing_point`): "False-primary misclassification jumps when parcel assessments cross municipal exemption thresholds, and the jump is scale-invariant additive rather than multiplicative on log-rate." Still leaves 4 dependent steps: join annual `primary_exemption_cap_eur` from `municipal_tax_parameters_2022_2026.csv` onto the 48,000 audits and 24,000 roll parcels, test additive vs log-link / Poisson crossing fit on both linear and log RMSE plus baseline-ordered jump constancy, estimate the identity-scale crossing model, and aggregate predictions across the 2026 valuation roll.
  - `S3` (`L137`, `propagation_source_vs_victim`): "Inter-county duplicate-registration cascades originate 3 days earlier as sub-15/10k spikes in quiet-floor counties masked by a shared national synoptic wave." Still leaves 4 dependent steps: aggregate 40-district telemetry to daily county means, strip the shared national synoptic wave across counties, standardize each county by its own quiet-day dispersion floor (MAD/IQR/SD), and re-attribute every formal bulletin to the earliest high-z (`z >= 4.5`) upstream origin within the prior 5 days before annualizing over 5 years.
- **Worth:** `S1` worth `2.44 pp` on `Tartu` (`9.6x` honest family spread `0.254 pp`), `S2` worth `1.62 pp` on `Harju Rural` (`7.5x` honest family spread `0.215 pp`), `S3` worth `3.48 pp` on `Saare` (`40.4x` honest family spread `0.086 pp`); every graded band encloses all 12 step variants with `>= 3%` floor.
- **Regimes:** Three distinct mechanisms on three distinct axes (`when`, `what`, `who`) across disjoint source tables and distinct open counties (`Tartu` and `Laane-Viru` opened by `S1`; `Harju Rural` and `Parnu` opened by `S2`; `Saare` and `Ida-Viru` opened by `S3`; `Harju Urban` anchors high at `13.55%` and `Viljandi` anchors low at `5.10%` across all routes).
- **Sharp:** Every stump is strictly analytical/methodological (zero planted tricks), defeated on clean data, fails both under-correction and over-correction (`two-sided PASS`), fails all three coded one-fact catch checks with `0%` step retention (`S1` unpooled linear OLS, `S2` Log-OLS crossing, `S3` synoptic-stripped raw `15/10k` cutoff without z-standardization), and achieves `0/1,728` Cartesian flips across 12 variants per step (`min_margin = 0.661 pp`).
- **Earns:** Golden `100`; each hard step lost alone `60`; any two hard steps lost `35`; any single stump fixed alone on reflex `35`; reflex route `10`; rigorous standard ML route `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

- **World:** Estonian Municipal Population and Dwelling Register Office (`EMPDRO`), Tallinn, Estonia (**EUR**, percentage error rates on occupied dwellings), eight Estonian statistical counties (`Harju Urban`, `Harju Rural`, `Tartu`, `Ida-Viru`, `Parnu`, `Laane-Viru`, `Viljandi`, `Saare`), CY 2026 register-based dwelling census certification as of `2026-12-31`. People drawn via `guard.py names --geo Estonia --seed 7409`: HQ officers Ene Kiil, Margus Lepik, Oleg Nikiforov, Irina Filatov, Natalja Beljajev, Meelis Olesk; county coordinators Jevgeni Drozdov, Toomas Kostin, Aleksei Lumiste, Rein Vahter, Maie Palm, Jekaterina Maeots, Anneli Joesaar, Juri Lehiste.
- **Frozen:** `SEED = 7409`, statutory inclusive `10.00%` Total Register Error Ceiling (`Mandatory Field Re-Enumeration >= 10.00%`, `Direct Register Publication < 10.00%`), exact additive identity `Total = C1 + C2 + C3`, 4 Re-Enumeration counties (`Harju Urban`, `Harju Rural`, `Tartu`, `Saare`) vs 4 Direct Publication counties (`Ida-Viru`, `Parnu`, `Laane-Viru`, `Viljandi`), and `core.py` Level 5 audit (`0/1,728` flips, `25/25` attacks stumped, `min_margin = 0.661 pp`).
- **Files:** 15 usable files under `ag_task2/target/` packed into `ag_task2/target.zip` (3 LibreOffice 1-page PDFs with non-template filenames, 3 normalized `.xlsx` workbooks, 9 `.csv` tables, including two large messy CSVs >= 48k rows: `dwelling_exemption_audits_2022_2026.csv` and `daily_district_duplicate_telemetry_2022_2026.csv`, plus 3 unlabelled administrative distractors: `Tallinn_Office_Facilities_Memo_2026.pdf`, `municipal_street_lighting_energy_2026.xlsx`, `estonian_port_cargo_throughput_2026.csv`). Layer 1 mess: exact primary-key duplicate replays (~0.3%-0.4%), mixed ISO `YYYY-MM-DD` and Estonian `DD.MM.YYYY` dates, and 1 superseded `Preliminary_2025_Frame` sheet in `county_dwelling_frame_2026.xlsx`. Zero `DRAFT_2026`, zero `crosswalk.csv`, zero `*_plan_2027.xlsx`, zero hyphenated `XXXX-YYY` codes, zero post-2026-12-31 dates, zero distractor enumeration in PDFs.
- **Never filed:** No precomputed `cycle_phase_q` column in canvass audits, no `exemption_cap_eur` column in exemption audits, no `true_origin_county` column in incident bulletins, no statistical method names (concave, convex, TWFE, additive vs multiplicative, Poisson, Log-OLS, Duan, synoptic wave, MAD, z-score, cross-correlation), no numeric `_flag` columns, and zero em/en dashes.
- **Goldens:** `empdro_2026_dwelling_register_audit.xlsx` (6 domain-native tabs with Calc-cached live formulas and native BarChart, scrubbed via `postprocess.normalize_ooxml`) and `empdro_2026_census_certification_briefing.pptx` (6 crisp widescreen slides opening on the county designations and error drivers, scrubbed via `postprocess.normalize_ooxml`) in `ag_task2/golden/` and `ag_task2/golden.zip`, plus `ag_task2/submission.md`.
- **Free:** Estimator choice inside each step's 12-variant consistent family, visual layout of workbook and slides, and benign distractor values.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Nonlinear canvass-cycle address-frame drift (`C1`) | hard | S1 | County 2026 year-end address-frame drift rate in percent (`Tartu 10.24%`, `Laane-Viru 0.51%`, all 8 counties) | 25.0 |
| Independent step 2: Additive tax-threshold crossing misclassification (`C2`) | hard | S2 | County 2026 valuation-roll primary-residence misclassification rate in percent (`Harju Rural 5.48%`, `Parnu 5.22%`, all 8 counties) | 25.0 |
| Independent step 3: Synoptic-stripped duplicate-registration cascade source attribution (`C3`) | hard | S3 | County annual origin-attributed inter-county duplicate-registration error rate in percent (`Saare 5.23%`, `Ida-Viru 1.67%`, all 8 counties) | 25.0 |

- **Pair test:** From `core.py`, every step's graded figures live on disjoint input files and move ONLY when that step's own stump is dropped (`C1_Tartu` and `C1_LaaneViru` unmoved under `S2` and `S3` drops; `C2_HarjuRural` and `C2_Parnu` unmoved under `S1` and `S3` drops; `C3_Saare` and `C3_IdaViru` unmoved under `S1` and `S2` drops). Any single hard step lost alone earns `60/100` (wrong call + step lost); every pair of hard steps dropped earns `35/100`.
- **Combine:** For each county `c`, `Total_Register_Error_Pct_c = C1_c + C2_c + C3_c` (percentage of registered occupied dwellings). Counties with `Total_Register_Error_Pct_c >= 10.00%` (inclusive) receive `Mandatory Field Re-Enumeration` (`Harju Urban 13.55%`, `Tartu 11.73%`, `Saare 11.45%`, `Harju Rural 11.05%`); counties `< 10.00%` receive `Direct Register Publication` (`Laane-Viru 8.92%`, `Parnu 8.50%`, `Ida-Viru 8.15%`, `Viljandi 5.10%`). Combine figures feed the Recommendation item (15 points, call only) and are never graded inside any step.
- **Points shape:** Recommendation `15.0`, Step 1 `25.0` (two items at `12.5`), Step 2 `25.0` (two items at `12.5`), Step 3 `25.0` (two items at `12.5`), Instruction Following `10.0` (total `100.0`, largest single item `12.5 < 20`, each step `25.0` within `20-30`).

## Alternative paths

- **Valid routes:** All 12 Step-1 county-specific nonlinear canvass-decay estimators plus cubic WLS / Binomial logit deg-4 (weighted and unweighted power/exponential NLS, 3-knot and 5-knot cubic splines, degree-3/4/5 polynomials, Huber degree-4 polynomial, local quadratic kernel at `bw=0.12` and `bw=0.18`, 2022-2026 and 2021-2025 subwindows, fractional polynomial, Binomial logit deg-4), all 12 Step-2 additive identity-scale crossing estimators (WLS, OLS, Huber IRLS, ridge, per-county WLS/OLS slopes, 2022-2025 / 2024-2026 / 2026-only windows, identity-link binomial IRLS, quadratic-excess additive, 120-municipality fixed-effect additive), and all 12 Step-3 synoptic-stripped quiet-floor onset attribution estimators (median/trimmed-mean/Huber/PCA1 synoptic removal, quiet MAD/SD/IQR and full MAD scales, `z` cutoffs `4.0/4.5/5.0/5.5`, lookbacks `3/4/5` days) file the exact same 8 county certifications across all `1,728` Cartesian combinations (`0/1,728` flips, `min_margin = 0.661 pp`).
- **Wrong approaches:**
  1. *Linear canvass ramp + multiplicative Poisson/Log-OLS crossing GLM + formal incident-bulletin county attribution*: Linear OLS pooled ramp understates `Tartu` (`7.80%` vs `10.24%`, flipping `Tartu` to `9.30%` Direct Publication) and overstates `Laane-Viru` (`2.77%` vs `0.51%`, flipping `Laane-Viru` to `10.41%` Re-Enumeration), refuted by `|t(q^2)| >= 10.5` and 2026 held-out RMSE (`1.806` vs `1.697` pp). Multiplicative Poisson log-link (`Harju Rural 3.87%`, `Parnu 6.09%`) and Log-OLS (`Harju Rural 3.02%`, `Parnu 11.67%`) flip `Harju Rural` below `10.00%` and `Parnu` above `10.00%`, refuted by 2026 linear RMSE (`1.897`/`3.661` vs `1.277` pp), log-space RMSE (`1.0883` vs `0.9394`), and flat additive quartile jumps (`2.87-3.41` pp vs `3.23x` log-ratio collapse). Formal bulletin attribution puts `Ida-Viru` at `5.20%` (`11.11%` total, Re-Enumeration) and `Saare` at `1.74%` (`8.01%` total, Direct Publication), refuted by quiet MAD floors (`0.85` vs `2.87/10k`) and lag-3 CCF asymmetry (`+0.503`).
  2. *One-fact partial fixes*: Unpooled linear canvass slopes (`Tartu` flipped to `9.36%`, `Laane-Viru` flipped to `10.15%`), Log-OLS crossing with joined tax caps (`Harju Rural` flipped below `10%`, `Parnu` flipped above `10%`), and synoptic-stripped onset search using a raw `15/10k` threshold without quiet-MAD standardization (`Saare` sub-threshold spikes missed, flipping `Saare` and `Ida-Viru`) all file wrong calls and keep `0%` of their step's graded points.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Estonian 2026 dwelling register spine (24,000 canvass audits, 96 municipal canvass timelines, 48,000 exemption audits, 600 municipal tax schedules, 24,000 roll parcels, 73,000 daily district telemetry rows, 248 incident bulletins) | assembly-reconciliation | Exact primary keys, mixed ISO and Estonian `DD.MM.YYYY` date parsing, and active 2026 frame status in Dwelling_Register_Certification_Notice_2026.pdf | Exact (`584.0k` occupied dwellings across 8 counties) | Method shortcut: drops dot-formatted dates, retains exact replay duplicates, or pulls preliminary 2025 frame rows | - | Instruction following / supporting |
| R2 | County year-end 2026 address-frame drift rate `C1_c` (`Tartu 10.24%`, `Laane-Viru 0.51%`, all 8 counties) | modeling | Elapsed cycle fraction `q(t)` from `FULL_CANVASS` dates only (excluding `SPOT_CHECK` desk reviews) fitted nonlinearly per county and evaluated at `2026-12-31` | 12-variant + cubic/logit spread (`Tartu 9.93-10.55%`, `Laane-Viru 0.34-0.95%`) | Self-confirming check: verifies linear OLS intercept homogeneity (`chi2/df = 1.057`) across counties and stops at a linear sawtooth ramp (`7.80%`/`2.77%`) without testing nonlinear `q^2` curvature | - | Step 1 result |
| R3 | County 2026 valuation-roll primary-residence misclassification rate `C2_c` (`Harju Rural 5.48%`, `Parnu 5.22%`, all 8 counties) | causal-reasoning | Municipal `primary_exemption_cap_eur` joined to historical audits and 2026 roll parcels, evaluated under additive crossing rate model | 12-variant spread with 3% floor (`Harju Rural 5.32-5.65%`, `Parnu 5.06-5.37%`) | Method shortcut: fits smooth valuation regression / GBDT without caps (`0.62%`) or multiplicative Poisson/Log-OLS crossing GLM (`3.87%`/`6.09%`) | - | Step 2 result |
| R4 | County annual origin-attributed inter-county duplicate-registration error rate `C3_c` (`Saare 5.23%`, `Ida-Viru 1.67%`, all 8 counties) | exploration-triage | 40-district daily telemetry aggregated to counties, stripped of shared national synoptic wave, standardized by quiet-day own dispersion, tracing upstream origin up to 5 days prior to each bulletin | 12-variant spread with 3% floor (`Saare 5.07-5.38%`, `Ida-Viru 1.62-1.77%`) | First story: accepts formal incident bulletins by primary alert county (`Saare 1.74%`, `Ida-Viru 5.20%`, 100% matching peak excess on alert day) or stops at raw `15/10k` residual cutoffs without quiet-floor z-standardization | - | Step 3 result |
| R5 | Self-contained falsification battery F1-F3 (`q^2` TWFE `t = -17.8..+24.8` & 2026 RMSE `1.697` vs `1.806`; 2026 additive RMSE `1.277` vs `1.897`/`3.661` & log RMSE `0.9394` vs `1.0883`; lag-3 CCF asymmetry `+0.503`) | validation | 2026 holdout canvass and exemption audits, baseline-ordered crossing jumps, and synoptic-stripped daily telemetry CCF | Exact per diagnostic | Self-confirming check: checks only linear intercept homogeneity (`chi2/df = 1.057`), Poisson deviance, or 100% bulletin alert-county agreement without checking curvature, additive scale-invariance, or lag-3 CCF | R2, R3, R4 | Supporting validation |
| R6 | CY 2026 county total dwelling-register error certification against the inclusive `10.00%` ceiling (4 Mandatory Field Re-Enumeration: Harju Urban, Harju Rural, Tartu, Saare; 4 Direct Register Publication: Ida-Viru, Parnu, Laane-Viru, Viljandi) | synthesis | Exact identity `Total = C1 + C2 + C3` and inclusive `>= 10.00%` bar in Dwelling_Register_Certification_Notice_2026.pdf | Zero flips across `1,728` Cartesian combinations (`min_margin = 0.661 pp`) | Unfinished chain: carries naive or standard-ML C1/C2/C3 into the ceiling test, misclassifying 5 to 6 counties | R1, R2, R3, R4, R5 | Recommendation |

Carry-forward: `R2` (`C1_Tartu`, `C1_LaaneViru`) belongs solely to Step 1 (`S1`); `R3` (`C2_HarjuRural`, `C2_Parnu`) belongs solely to Step 2 (`S2`); `R4` (`C3_Saare`, `C3_IdaViru`) belongs solely to Step 3 (`S3`); `R6` is the Combine recommendation (`15` points, call only).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed Estonian dwelling register spine | Missed | Right | Right |
| R2 Nonlinear canvass-cycle address drift (C1) | Missed | Missed | Right |
| R3 Additive tax-crossing misclassification (C2) | Missed | Missed | Right |
| R4 Synoptic-stripped duplicate cascade attribution (C3) | Missed | Missed | Right |
| R5 Falsification diagnostics (F1-F3) | Missed | Missed | Right |
| R6 County 2026 census certification call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on ag_task2/generator/effort.json
Largest single hint: Naming one step's structural distortion (e.g., concave vs convex canvass curvature in Step 1) rescues 1 of 6 results
Pair estimate: 10.0 out of 100 on the v6 rubric for both the reflex route and the rigorous standard ML route (45 or under; 0/3 hard steps earned, 10 instruction following).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Active dwelling population and calendar cutoff | CY 2026 active county occupied dwelling register (`Active_2026_Frame`) as of 31 Dec 2026 vs superseded `Preliminary_2025_Frame` | Active 2026 dwelling register across all 8 Estonian statistical counties (`584.0k` dwellings), closed 31 Dec 2026, excluding `Preliminary_2025_Frame` | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 1 |
| SF2 | Total Register Error Rate identity and units | Sum of three mutually exclusive percentage rates (`C1 + C2 + C3`) vs multiplicative union `1 - prod(1 - C_i)` | Exact additive sum `Total (%) = C1 (%) + C2 (%) + C3 (%)` of registered occupied dwellings | Filed verbatim in Dwelling_Register_Certification_Notice_2026.pdf Sec 2 |
| SF3 | Statutory 10.00% ceiling boundary inclusivity | Strict `> 10.00%` vs inclusive `>= 10.00%` | Inclusive `>= 10.00%` is `Mandatory Field Re-Enumeration`; `< 10.00%` is `Direct Register Publication` (same call under strict vs inclusive; min margin `0.661 pp`) | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 2 and `same call` |
| SF4 | Exact duplicate replays and mixed date formats | Keep raw records vs exact primary-key deduplication and format-aware parsing of ISO `YYYY-MM-DD` and Estonian `DD.MM.YYYY` | Exact primary-key deduplication (`audit_id`, `batch_id`, `telemetry_id`) and format-aware parsing retaining all valid dates | Filed in Estonian_Register_Operations_Circular_2026.pdf Sec 1 |
| SF5 | Step 1 canvass reset events (`FULL_CANVASS` vs `SPOT_CHECK`) | Reset elapsed cycle clock at every register event including desk `SPOT_CHECK` vs reset only at `FULL_CANVASS` physical door-to-door sweep completions | Elapsed cycle fraction `q(t) = (t - last_full_canvass_date) / cycle_days` resets ONLY on `FULL_CANVASS` physical sweeps; `SPOT_CHECK` desk reviews review correspondence without conducting a physical sweep | Filed in Estonian_Register_Operations_Circular_2026.pdf Sec 2 |
| SF6 | Step 1 evaluation point for CY 2026 certification | County historical multi-year average vs county year-end `2026-12-31` certification date | Expected address-frame error rate evaluated at the `2026-12-31` certification date | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 3 |
| SF7 | Step 2 target population and 2026 tax schedule | 2022-2025 historical audit average vs 2026 valuation roll parcels evaluated under each municipality's 2026 statutory `primary_exemption_cap_eur` | Mean predicted misclassification rate across all 2026 parcels in `parcel_valuation_roll_2026.csv` under 2026 municipal tax parameters | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 3 |
| SF8 | Step 3 cascade attribution rule and annualization horizon | Attribute bulletin burden to `primary_alert_county` vs attribute to the true originating county of each inter-county cascade, annualized over the 5-year 2022-2026 archive | Origin-attributed annual duplicate-registration error rate (`sum of 2022-2026 attributed burden_5yr_pp / 5 years`), crediting every inter-county propagation episode to its originating county | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 3 |
| SF9 | Unrelated administrative records outside dwelling-register scope | Include office facilities, street lighting, or port cargo records as covariates vs exclude | Excluded: certification is governed solely by active occupied dwelling-register, municipal property-tax, and civil-registry records | Filed in Dwelling_Register_Certification_Notice_2026.pdf Sec 1 |
| SF10 | Estimator choice inside each step's valid family | NLS vs spline vs poly vs local quadratic (S1); WLS vs OLS vs Huber vs binomial identity IRLS vs muni-FE (S2); median/trimmed/Huber/PCA1 + MAD/SD/IQR + z 4.0-5.5 + lookback 3-5 (S3) | All `1,728` Cartesian combinations across 12 variants per step yield the exact same 8 county calls | `same call` (`0/1,728` flips, `min_margin = 0.661 pp`) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory error ceiling and additive identity | Inclusive `10.00%` on `Total = C1 + C2 + C3`; `>= 10.00%` Mandatory Field Re-Enumeration, `< 10.00%` Direct Register Publication | Dwelling_Register_Certification_Notice_2026.pdf Sec 2 |
| Active 2026 county occupied dwelling counts | 8 counties summing to `584.0k` dwellings | county_dwelling_frame_2026.xlsx (`Active_2026_Frame` sheet) |
| Municipal canvass cycle lengths and 2026-12-31 elapsed phases | 96 municipalities across 8 counties (`cycle_days` 730/1095/1460; `q_2026_12_31` from `0.010` Laane-Viru to `0.985` Tartu) | county_canvass_schedule_2026.xlsx + municipal_field_canvass_register_2016_2026.csv |
| Annual municipal primary-residence exemption caps | 600 municipality-year rows (2022-2026) with `primary_exemption_cap_eur` (`65k` to `235k` EUR) | municipal_tax_parameters_2022_2026.csv |
| Step 1 address-frame drift (`S1_v01_nls_wls`) | `Tartu 10.24%`, `Laane-Viru 0.51%` (12-variant + cubic/logit band `0.34-0.95%` on Laane-Viru) | municipal_canvass_audit_history_2020_2026.csv |
| Step 2 tax-crossing misclassification (`S2_v01_add_wls`) | `Harju Rural 5.48%`, `Parnu 5.22%` (12-variant spread <= `0.174 pp` on Harju Rural) | dwelling_exemption_audits_2022_2026.csv + parcel_valuation_roll_2026.csv |
| Step 3 origin-attributed duplicate cascade burden (`S3_v01_med_qmad_z45`) | `Saare 5.23%`, `Ida-Viru 1.67%` (12-variant spread <= `0.086 pp` on Saare; 5-year archive `2022-2026`) | daily_district_duplicate_telemetry_2022_2026.csv + duplication_incident_bulletins_2022_2026.csv |

Variant battery: 36 variants (plus cubic WLS and Binomial logit deg-4) of every modelled transport (12+ Step-1 nonlinear canvass-decay estimators, 12 Step-2 additive tax-crossing estimators, 12 Step-3 synoptic-stripped quiet-floor onset estimators; 1,728 full Cartesian combinations) run blindly, filing the same call under every variant (`0/1,728` flips, `min_margin = 0.661 pp`).

## Tried and rejected

- `ag_task2 v1` (Landesamt Steiermark-Nord, Graz/Styria, Austria EUR build from 2026-12-04 under pre-1207 schema; never run on platform): retired and replaced with v2 under the 2026-12-07 v6 independent-steps doctrine.
- `ag_task2 v2` (Finnish Municipal Statistics and Register Office, EUR 300M grant allocation with 120k/85k cutoffs, 2026-12-11): rejected on platform Domains Fit (flagged as formulaic grant-tier allocation rather than official-statistics estimation) and blocked by 2026-12-11 client closed strategies (`OS-42` `recorded_at_billing_location` and `OS-40` `survey_design_change`) plus banned shape `05`.
- `ag_task2 v3` (Jutland and Islands Labour Register Office, Aarhus, Denmark, 2026-12-12): tested on platform Response 1 (`49m`, `188` resources) and was NOT stumped (`0/3` stumps, ~`75-100/100`): tier-stratified Hui-Walter BFGS MLE and Census-2021 Deming-Stephan IPF were frontier reflexes (`R155`), and non-overlapping bimodal `informal_fte_equiv` let Response 1 bypass 2SLS IV via histogram thresholding. Re-rooted from scratch into `v4` Estonia EMPDRO using three 0/1-live empirically frontier-crushing open lessons (`L139` `state_reset_at_inspection`, `L142` `response_at_crossing_point`, `L137` `propagation_source_vs_victim`).
- `ag_task2 v4` drafts 1-2 (`core.py` iterations): 5-day bulletin spacing collided with `lookback = 5` (`577/1,728` flips); high historical crossing in `Parnu` kept Poisson log-link under the ceiling; low telemetry `base_lvl = 18.0` clipped at `0.5` creating spurious `z > 4` troughs in `Viljandi`. Fixed with 5-year (`1,825`-day) 7-day-spaced episode slots, `Harju Rural` `cap_2026 = 90k` / `Parnu` `cap_hist = 192k -> 144k`, and `base_lvl = 42.5..53.0` (`CORE PASS level 5`, `0/1,728` flips, `25/25` attacks stumped, `min_margin = 0.661 pp`).

## Pre-ship check

- **Stage 3 gates (`gates.py ag_task2 --full`):** 15/15 PASS (`0 FAIL`; `precut` 101/101 `0 FAIL 0 WARN`, `effort` level 5, `tells` 0/6, `voice` 30/30 `0/9` signals, `figures` 206/206 `0 absent`, `stump`, `steps`, `containers` `0 FAIL 0 WARN`, `heart` 0 BLOCK, `surface` 0 BLOCK, `checks` 113 Calc-cached formulas 0 errors, `verify` zero-shared-code PASS, `rebuild` byte-identical `SHA256=2d1f8579822d93c2`, `cut`).
- **Fingerprint & anti-template:** `guard.py check` PASS (`0 BLOCK 0 WARN`, max driver sim `0.06`), `skeleton.py check` PASS (`0 BLOCK 0 WARN`, severity `none`, `0/55` closed strategies, `0` `house_lesson`/`house_shell` warnings).
- **Stage 4 isolated `leak-reader` (Pass 2):** `Verdict: CLEAR` across `prompt.txt` and all 15 shipped files (`4/4` mechanical `leak.py` REVIEW lines adjudicated `harmless`, `0` leaks, `0` distractor enumeration, `0` method prescriptions).
- **Stage 4 isolated `determinism-judge-pre` (Holistic Audit v6 Determinism Mode, Final Pass):** `Verdict: DETERMINISTIC`, `Disposition: APPROVE`, `Correctness: correct` (`68/68` figures exact, `0` mismatches), `determinism: pinned`, `unpinned_forks: none` (`0/2,548` Cartesian call flips across 14 Step-1 x 14 Step-2 x 13 Step-3 valid estimators; worst-case margin `0.551 pp` on expanded 2,548 grid and `0.661 pp` on 12-variant core), `giveaway_check: pass`, `Must-fix list: none`.
- **Visual QA & formatting:** All 3 PDFs (1 page each), 6 PPTX slides, and landscape fit-to-1-page-wide Excel workbook visually inspected clean with zero em/en dashes across all prose and deliverables.
- **Final MD5 checksums:**
  - `prompt.txt`: `36c78df9bf94082a92049e5337e1b803`
  - `target.zip`: `b47cfe06ebd5e8aec03064b8877b2fcb`
  - `golden.zip`: `0563c6b7b436f13ecb7d076f3e998a42`
  - `submission.md`: `1aeacbb74bcea77be82095be770ceb6f`

