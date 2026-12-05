# Determinism Check Report (Holistic Audit v4, Determinism Mode): ag_task4

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` (solution-only edits to `submission.md` and golden workbook uncertainty bands; zero changes required to `prompt.txt` or `target.zip`)
- **Audit Mode:** Holistic Audit v4 `determinism` mode (Step 0, Part A, Part B, plus house Gates A to E; no difficulty pricing)
- **Workspace Manifest MD5s:**
  - `prompt.txt`: `fb45284d4bb9033b1883f76856de8a26`
  - `target.zip`: `ec95495e3693ebbfd6e9c7aa7c57a7b2`
  - `submission.md`: `5ca09a31a15685617182b151b6d99f5b`
  - `input_files`: 12
- **Summary Flags:**
  - `correctness`: `PASS_WITH_MINOR_EDITORIAL_DEFECTS` (100% mathematical reproduction of all 49 corridor cells, 7 network totals, 11 model parameters, ablations, Shortcut 1/2, F3, and composite falsification ratios; 2 minor prose/citation defects in `submission.md`)
  - `figures_checked`: 94 (all 7 corridors x 7 columns, 7 network totals, 3 critical components, 11 parameters, 7 conformance counts, 10 ablations/shortcuts, 10 F1-F3/composite figures)
  - `mismatches`: 2 minor editorial/citation discrepancies (`Sections 4.1 and 4.2` vs only `Section 4.1` in governing standard; Step 4.1 attributing SEK 41.38 M to `1/share_card` gross-up instead of uniform `SMART_CARD` elasticity across channels, plus internal token `OFS_S3`) + F1/F2 subset thresholds unstated in prose
  - `decision_reproduces`: `true` (exact 7-corridor funding tier match: Full Conversion = ANGE-05, HAGA-01, LIND-02; Standard Upgrade = MOLO-03, FRID-04, PART-06; Defer = TORSL-07)
  - `determinism`: `pinned` on all 7 corridor funding tiers (0 tier flips across 54 individual rivals, 960 simultaneous cross-stream combinations, and 500 joint bootstrap resamples); `band_enclosure_gaps` on 8 solution-only band endpoints (`C2`, `C3`, `MOLO-03`, `HAGA-01`, `FRID-04`, `LIND-02`, `NET`, `FC_VAL`)
  - `unpinned_forks`: 0 decision-flipping forks; 3 non-tier-flipping specification/boundary forks affecting band enclosure (S3 exact constant-elasticity bridge `exp(m_ch * dlogQ_card) - 1` vs percentage-lift bridge `m_ch * (exp(dlogQ_card) - 1)`; S2 Duan smearing / Student-t AFT vs normal `exp(0.5*sigma^2)` retransformation; S1 uncapped energy-equivalent drop `101.40 pp` vs 92 pp physical battery floor on LIND-02)
  - `giveaway_check`: `PASS` (zero decisive figures, zero deliverable copies, zero scripts, zero method giveaways in `prompt.txt` or input documents)

---

## Step 0: Pre-Flight

1. **Golden Present:** PASS. Final Recommendation, Supplementary Questions (Q1 to Q3), Critical Components (C1 to C3), and Step-by-Step Solution (Steps 1 to 5) are all populated with concrete computed figures.
2. **Inputs Belong to Task:** PASS. All 12 shipped files under `inputs/` match the Kattegat Metropolitan Mobility Agency (KMMA-CAP-2027) 2027 Gothenburg corridor electrification cycle (7 active corridors `HAGA-01` through `TORSL-07`, SEK 420 M budget, 2026 battery telemetry and daily fare clearing, 2021 to 2026 substation works, 2024 to 2025 regional tariff adjustments, plus 3 clearly non-scope municipal distractors: `harbor_ferry_boardings_2026.tsv`, `street_lighting_energy_2026.xlsx`, `transit_shelter_ad_revenue_2026.pdf`).

---

## Part A: Solution Correctness & Internal Consistency (Gate A)

Every raw file was parsed independently from `inputs/` and all three operational models were derived from scratch before comparison.

### A1. Data Conformance Verification

| Check | Derived Value | Author Value | Status |
|---|---|---|---|
| `fleet_battery_telemetry_2026.csv` total polls / Q1 legacy `GBG-11..77` & `DD.MM.YYYY` rows | 25,200 / 5,817 | 25,200 / 5,817 | EXACT |
| `daily_fare_channel_boardings_2026.csv` total rows / Q1 legacy & `DD.MM.YYYY` rows | 7,644 / 1,890 | 7,644 / 1,890 | EXACT |
| Daily-to-monthly clearing reconciliation vs `corridor_ridership_summary_2026.csv` (252 rows) | Max abs diff 0.0052 | Reconciled | EXACT |
| `capital_works_schedule_2027.xlsx` `APPROVED` / excluded `DRAFT_SUPERSEDED` rows | 7 / 3 | 7 / 3 | EXACT |
| `municipal_substation_works_2021_2026.csv` total / pre-2023 `meters` / right-censored `N` | 180 / 63 / 13 | 180 / 63 / 13 | EXACT |
| `regional_tariff_adjustments_2024_2025.csv` observations | 84 | 84 | EXACT |
| Retired corridors (`KUNG-98`, `ASKI-99`) present in operational tables | 0 | Excluded | EXACT |
| Crosswalk vs schedule vs board brief (`cycle_duration_min`, `route_grade_pct`, names) | 100% match | Match | EXACT |

### A2. Corridor-Level & Network-Level Verification Table

| Metric / Corridor | Derived S1 | Author S1 | Derived S2 | Author S2 | Derived S3 | Author S3 | Derived Total | Author Total | Derived Capex (Share) | Author Capex (Share) | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ANGE-05 | 14.99 | 14.99 | 21.75 | 21.75 | 17.71 | 17.71 | 54.45 | 54.45 | 90.25 (21.5%) | 90.25 (21.5%) | EXACT |
| HAGA-01 | 7.23 | 7.23 | 8.05 | 8.05 | 38.30 | 38.30 | 53.58 | 53.58 | 88.81 (21.1%) | 88.81 (21.1%) | EXACT |
| LIND-02 | 31.41 | 31.41 | 10.12 | 10.12 | 7.78 | 7.78 | 49.31 | 49.31 | 81.74 (19.5%) | 81.74 (19.5%) | EXACT |
| MOLO-03 | 13.14 | 13.14 | 6.70 | 6.70 | 15.81 | 15.81 | 35.65 | 35.65 | 59.09 (14.1%) | 59.09 (14.1%) | EXACT |
| FRID-04 | 11.94 | 11.94 | 4.49 | 4.49 | 16.14 | 16.14 | 32.57 | 32.57 | 53.98 (12.9%) | 53.98 (12.9%) | EXACT |
| PART-06 | 11.61 | 11.61 | 0.00 | 0.00 | 16.21 | 16.21 | 27.83 | 27.83 | 46.12 (11.0%) | 46.12 (11.0%) | EXACT |
| TORSL-07 | 4.28 | 4.28 | 0.00 | 0.00 | 7.34 | 7.34 | 11.62 | 11.62 | 0.00 (0.0%) | 0.00 (0.0%) | EXACT |
| **Network Totals** | **94.60** | **94.60** | **51.12** | **51.12** | **119.30** | **119.30** | **265.01** | **265.01** | **420.00 (100.0%)** | **420.00** | **EXACT** |
| **Full-Conversion Cohort** | - | - | - | - | - | - | **157.35** | **157.35** | **260.81 (62.1%)** | **260.81** | **EXACT** |
| **Standard Upgrade Cohort** | - | - | - | - | - | - | **96.04** | - | **159.19 (37.9%)** | **159.19** | **EXACT** |

### A3. Model Parameters, Ablations, Shortcuts, and Falsification Diagnostics

| Item | Derived Value | Author Value | Status |
|---|---|---|---|
| S1 NLS (`fix T0=14 C`): `c0, c1, c2, beta` | `14.6071, 1.1205, 1.6418, 1.8492` | `14.607, 1.121, 1.642, 1.849` | EXACT |
| S1 NLS (`free T0`): `T0`, `RMSE`, `R^2` | `14.0007 C`, `1.3524 pp`, `0.9778` | `14 C` | EXACT |
| S2 Right-Censored LN-AFT MLE: `b_trench, b_herit, b_hv, b_q, sigma` | `0.5518, 0.7369, 0.3582, 0.1475, 0.2217` | `0.552, 0.737, 0.358, 0.147, 0.222` | EXACT |
| S3 Harmonic K=1 `SMART_CARD` `e_card_HAGA = (exp(b)-1)/0.25` | `0.5966` | `0.597` | EXACT |
| S3 Tariff bridge ratios `m_app`, `m_emp` | `1.7237x`, `0.3086x` | `1.724x`, `0.309x` | EXACT |
| Ablation S1 (C1=0): LIND-02 total | `17.90 M` (Defer) | `17.90 M` (Defer) | EXACT |
| Ablation S2 (planned schedule): C2 / PART-06 total | `142.00 M` / `65.45 M` (Full) | `142.00 M` / `65.45 M` (Full) | EXACT |
| Ablation S3 (total-ridership pilot DiD): C3 / HAGA-01 total | `37.78 M` / `18.43 M` (Defer) | `37.78 M` / `18.43 M` (Defer) | EXACT |
| Shortcut 1 (Direct p95 + planned + total-DiD): Net / LIND / HAGA / PART / misclass | `186.58 / 23.07 / 14.23 / 44.39` (6/7) | `186.58 / 23.07 / 14.23 / 44.39` (6/7) | EXACT |
| Shortcut 2 (Rigorous OLS + pooled mean + total-DiD): Net / LIND / HAGA / PART | `56.59 / 5.46 / 4.14 / 13.41` (all <25) | `56.59 / 5.46 / 4.14 / 13.41` (all <25) | EXACT |
| F3 (2025 non-card tariff revisions, n=28): Val / Total-DiD / Unif-App | `0.00493 / 0.03710 / 0.02768` | `0.00493 / 0.03710 / 0.02768` | EXACT |
| Composite Falsification Index (mean of F1/F2/F3 ratios): Direct / Rigorous / Overcorr | `10.080x / 9.038x / 6.727x` | `10.08x / 9.04x / 6.73x` | EXACT |
| F1 (`phi>=0.70, T<=1 C`, n=311): Val / Direct-mean / Rigorous-OLS | `1.297 / 23.707 / 21.728 pp` | `1.280 / 23.840 / 21.976 pp` | SUBSET UNSTATED (consistent) |
| F2 (`trench>=2.1 km`, n=42): Val / Planned / Pooled / p95 | `3.889 / 15.748 / 9.447 / 9.082 m` | `3.798 / 15.532 / 9.191 / 8.933 m` | SUBSET UNSTATED (consistent) |
| Step 4.1 `41.38 M` attribution (`OFS_S3`) | Uniform `SMART_CARD` elasticity = `41.38 M`; literal `lift_tot/share_card` = `35.06 M` | Called `"flat 1 / share_card gross-ups (OFS_S3 drops HAGA-01 to SEK 41.38 M)"` | **DISCREPANT WORDING** |
| Final Rec Section Citation | Standard has `Section 4.1` only (no `4.2`) | Cites `"Sections 4.1 and 4.2"` | **DISCREPANT CITATION** |

### A4. Internal Consistency Notes

- All displayed 2-decimal sums reconcile to full-precision unrounded totals within standard 0.01 rounding (`S2` column sum 51.11 vs unrounded 51.1161 -> 51.12; `S3` 119.29 vs 119.2951 -> 119.30; `Full-Conversion` 157.34 vs 157.3500 -> 157.35; `Capex` 419.99 vs 420.0000; `PART-06` row 27.82 vs 27.827 -> 27.83; `Budget Share %` sum 100.1%).
- Two solution-only editorial issues require cleanup in `submission.md`: (1) replace `"Sections 4.1 and 4.2"` with `"Section 4.1"`; (2) correct Step 4.1's `41.38 M` label from `1/share_card` gross-up to uniform `SMART_CARD` elasticity across all channels and remove the internal authoring token `OFS_S3` (and optionally state exact F1/F2 subset definitions in Q3).

---

## Part B: Determinism, Conventions, and Band-Enclosure Analysis (Gates B to E)

### B1. Grounding & Giveaway Audit (Gates B, D, E)

- **Gate B (Every decisive fact and term grounded):** PASS. Every policy parameter (`SEK 420 M`, `42.0 M`, `25.0 M`, `-6 C`, `92%`, `30.0 pp`, `25%`, `31 December 2026`), every corridor specification, every stream identity (Sections 2.0 to 2.3), conformance rule (Section 3.1), tier rule (Section 4.1), and action term (`Full Depot & E-Bus Conversion`, `Standard E-Bus Fleet Upgrade`, `Defer to 2028`, `Full-Conversion Cohort`) appears verbatim in `kmma_capital_allocation_standard_2027.pdf` and `capital_works_schedule_2027.xlsx`.
- **Gate B Constant Check (`14.0 C` hinge):** No shipped file mentions `14.0 C`. However, estimating the cold-weather threshold freely from `fleet_battery_telemetry_2026.csv` uniquely pins `T0 = 14.0007 C` (`C1 = 94.60 M`, identical to 2 decimals), and even replacing the hinge with linear `T` (`C1 = 90.44 M`), quadratic `T` (`C1 = 99.60 M`), or any fixed hinge from `10 C` to `18 C` (`C1 = 91.10 to 99.89 M`) yields zero tier flips and lands inside the C1 band `[87.69, 101.11]`.
- **Giveaway Check:** PASS. Word-boundary and numeric scans across all 12 input files confirm zero leakage of decisive figures, recommendations, or solver scripts. `prompt.txt`, `kmma_electrification_board_brief_2027.pdf`, and `capital_works_schedule_2027.xlsx` contain zero method giveaways (`AFT`, `log-normal`, `Weibull`, `Cox`, `Fourier`, `harmonic`, `power-law`, `convex`, `OLS`, `MLE`, `14 C`, `right-censored` return zero hits). Standard Section 5.1 names only the three operational quantities already defined in Sections 2.1 to 2.3 (`cycle-discharge`, `commissioning-slippage`, `channel-elasticity`).
- **Gate E (Prompt & Deliverable Clarity):** PASS. `prompt.txt` pins the exact decision (allocation of SEK 420 M and tier classification under KMMA-CAP-2027), the exact requested outputs, and a single workbook deliverable, without prescribing method or rounding.

### B2. Full Fork & Rival Estimator Evidence Table (Run in Code)

Below is the complete sensitivity battery across 12+ fork dimensions (estimand basis, population/window, comparison units, estimator family, curve form/ceiling, covariates, weights, censoring/boundary handling, annualization, rounding, and unstated constants). Baseline reference: `C1 = 94.60`, `C2 = 51.12`, `C3 = 119.30`, `NET = 265.01`, `FC_VAL = 157.35`, `FC_CAP = 260.81`.

| # | Stream / Dimension | Rival Specification | Stream Val (SEK M) | Key Corridor (SEK M) | Net Val (SEK M) | Tier Flips | Leaves Author Band? | Refuted / Pin Status |
|---|---|---|---:|---:|---:|---:|---|---|
| 1 | S1 Constant | Power-law NLS with free hinge `T0` (recovers `14.0007 C`) | 94.60 | LIND 49.31 | 265.01 | 0 | No | Pinned by data |
| 2 | S1 Estimator | Power-law NLS with Huber loss | 94.66 | LIND 49.35 | 265.07 | 0 | No | Inside all bands |
| 3 | S1 Estimator | Power-law NLS with soft_l1 loss | 94.66 | LIND 49.35 | 265.07 | 0 | No | Inside all bands |
| 4 | S1 Estimator | Power-law NLS with Cauchy loss | 94.68 | LIND 49.36 | 265.09 | 0 | No | Inside all bands |
| 5 | S1 Temp Form | Power-law with fixed `T0 = 10 C / 12 C / 15 C / 18 C` | 91.10 to 99.89 | LIND 48.65 to 50.31 | 261.51 to 270.30 | 0 | No | Inside all bands |
| 6 | S1 Temp Form | Power-law with linear `T` (no hinge; `RMSE=1.390`, `dBIC=+1381`) | 90.44 | LIND 48.53 | 260.85 | 0 | No | Refuted by BIC; still inside |
| 7 | S1 Temp Form | Power-law with quadratic `T` (`RMSE=1.366`, `dBIC=+515`) | 99.60 | LIND 50.23 | 270.02 | 0 | No | Refuted by BIC; still inside |
| 8 | S1 Curve Form | Quadratic polynomial in `phi` (`RMSE=1.356`, `dBIC=+147`) | 98.88 | LIND 50.34 | 269.29 | 0 | No | Competitive; inside OAT |
| 9 | S1 Curve Form | Cubic polynomial in `phi` (`RMSE=1.353`) | 92.92 | LIND 48.91 | 263.33 | 0 | No | Competitive; inside OAT |
| 10 | S1 Curve Form | Unclamped Cubic B-spline in `phi` (`RMSE=1.3524`) | 93.93 | LIND 49.18 | 264.34 | 0 | No | Competitive; inside OAT |
| 11 | S1 Curve Form | OLS interacted quadratic `phi` (non-multiplicative, `RMSE=1.356`) | 98.56 | LIND 50.28 | 268.97 | 0 | No | Competitive; inside OAT |
| 12 | S1 Curve Form | Natural cubic spline (`f''=0` linear above `phi=0.85`, `dBIC=+168`) | 83.99 | LIND 46.77 | 254.40 | 0 | Yes (C1, LIND, MOLO, PART, NET) | Refuted (linear tail clamp; `dBIC=+168`) |
| 13 | S1 Curve Form | Exponential `(exp(k*phi)-1)/(exp(k)-1)` (`RMSE=1.486`, `dBIC=+4746`) | 136.33 | LIND 59.36 | 306.74 | 0 | Yes (all) | Decisively refuted (`dBIC=+4746`) |
| 14 | S1 Estimator | Log-log OLS on `drop > 1` (`RMSE=1.648`, late-cold `2.678`) | 75.47 | PART 24.67 | 245.88 | 1 (PART) | Yes (all) | Decisively refuted (2x late-cold RMSE) |
| 15 | S1 Pooling | Corridor-by-corridor independent power-law fits | 94.67 | LIND 49.17 | 265.08 | 0 | No | Inside all bands |
| 16 | S1 Covariates | Additive `grade + payload` (no `grade*payload` interaction, `RMSE=1.396`) | 94.60 | LIND 49.09 | 265.01 | 0 | No | Inside all bands |
| 17 | S1 Window | Cold-only polls (`T <= 14 C`) / Late polls (`phi >= 0.4`) / Drop `drop <= 0` | 93.92 to 94.56 | LIND 49.14 to 49.31 | 264.34 to 264.97 | 0 | No | Inside all bands |
| 18 | S1 Ceiling | Physical battery cap `drop <= 92.0 pp` (clips LIND-02 `101.40 -> 92.0 pp`) | 90.47 | LIND 45.18 | 260.88 | 0 | Yes (LIND 45.18, FC_VAL 153.22, FC_CAP 258.17) | Section 2.1 floors at 0 with no upper cap (energy-equivalent swap deficit) |
| 19 | S2 Survival | Weibull AFT MLE (`NLL=+3.9` vs LN `-9.45`) | 50.96 | FRID 32.31 | 264.86 | 0 | No | Inside all bands |
| 20 | S2 Survival | Log-Logistic AFT MLE (`NLL=-8.2`) | 51.05 | FRID 32.52 | 264.95 | 0 | No | Inside all bands |
| 21 | S2 Survival | Gamma AFT MLE (`NLL=-8.7`) | 51.09 | FRID 32.51 | 264.99 | 0 | No | Inside all bands |
| 22 | S2 Survival | Inverse Gaussian AFT MLE (`NLL=-9.5`) | 51.12 | FRID 32.57 | 265.01 | 0 | No | Inside all bands |
| 23 | S2 Survival | Right-censored Cox PH + Breslow RMST / exponential tail | 50.34 | FRID 32.23 | 264.24 | 0 | No | Inside all bands |
| 24 | S2 Retransform | **LN-AFT + Duan smearing (`1.01625` vs `exp(0.5*sig^2)=1.02489`)** | **51.41** | FRID 32.69 | 265.31 | 0 | **Yes (C2=51.41 > 51.34)** | **Competitive rival; C2 upper bound too narrow** |
| 25 | S2 Survival | **Student-t AFT (df=10, `NLL=-8.66`, Duan smearing)** | **51.41** | FRID 32.68 | 265.30 | 0 | **Yes (C2=51.41 > 51.34)** | **Competitive rival; C2 upper bound too narrow** |
| 26 | S2 Survival | **Student-t AFT (df=5, Duan smearing)** | **51.38** | FRID 32.67 | 265.28 | 0 | **Yes (C2=51.38 > 51.34)** | **Competitive rival; C2 upper bound too narrow** |
| 27 | S2 Covariates | LN-AFT with categorical `utility_queue_depth` | 51.20 | FRID 32.01 | 265.10 | 0 | No | Inside all bands |
| 28 | S2 Covariates | LN-AFT with 2-way interactions (`LR=10.43, p=0.015`) | 50.74 | FRID 32.24 | 264.64 | 0 | No | Inside all bands |
| 29 | S2 Covariates | LN-AFT with `municipal_district` FE (`LR p=0.505`) | 51.91 | FRID 33.28 | 265.81 | 0 | Yes (C2=51.91) | Refuted as noise (`p=0.505`) |
| 30 | S2 Covariates | LN-AFT with `vintage_year` trend (`LR p=0.206`) | 49.25 | FRID 31.83 | 263.15 | 0 | Yes (C2=49.25) | Refuted as noise (`p=0.206`) |
| 31 | S2 Functional | LN-AFT with `log(trench_km)` (`NLL=+11.3` vs `-9.45`) | 48.46 | MOLO 34.02 | 262.36 | 0 | Yes (C2, MOLO) | Refuted (`delta_NLL=+20.7`) |
| 32 | S2 Estimand | LN-AFT median `exp(mu)` (omits `0.5*sig^2`) | 51.97 | FRID 32.90 | 265.87 | 0 | Yes (C2=51.97) | Ruled out by Sec 2.2 ("expected") |
| 33 | S2 Estimand | Exact `E[max(0, (12 - planned - S)/12)]` (Jensen's inequality) | 52.55 | TORSL 12.86 | 266.44 | 0 | Yes (C2=52.55) | Ruled out by Sec 2.2 plug-in formula |
| 34 | S2 Censoring | Complete-case log-OLS (51.16) / Recalc `days/30.4375` (51.12) / 2021-2025 (51.19) | 51.12 to 51.19 | PART 27.83 | 265.01 to 265.09 | 0 | No | Inside all bands |
| 35 | S2 Scale | Linear Tobit on raw months (non-log) | 56.14 | LIND 51.69 | 270.04 | 0 | Yes (C2, LIND, MOLO, FC) | Refuted (heteroscedastic additive) |
| 36 | S3 Seasonal | Fourier K=2 / K=3 / Huber K=1 / Daily DOW+K2 (pct bridge) | 119.26 to 120.21 | HAGA 53.59 to 53.85 | 264.98 to 265.93 | 0 | No | Inside all bands |
| 37 | S3 Seasonal | Quarter FE / Month FE / TWFE week-FE (pct bridge) | 119.09 to 120.38 | HAGA 53.72 to 54.95 | 264.81 to 266.09 | 0 | No | Inside all bands |
| 38 | S3 Comparison | Control-channel DiD (`SMART_CARD` vs untreated non-card, pct bridge) | 121.40 | HAGA 55.83 | 267.12 | 0 | No | Inside all bands |
| 39 | S3 Window | 2024-only tariff adjustments (strict OOS from 2025 F3, pct bridge) | 116.55 | HAGA 52.47 | 262.27 | 0 | No | Inside all bands |
| 40 | S3 Pooling | Corridor-specific channel ratios `e_{i,ch}/e_{i,card}` (pct bridge) | 118.73 | HAGA 52.98 | 264.45 | 0 | No | Inside all bands |
| 41 | S3 Weights | Mean of weekly non-pilot shares vs sum of daily non-pilot boardings | 119.30 | HAGA 53.58 | 265.01 | 0 | No | Identical to 0.01 |
| 42 | S3 Demand Form | **Exact constant-elasticity bridge `exp(m_ch * dlogQ_card) - 1` (K=1)** | 122.55 | HAGA 55.33 | 268.27 | 0 | No (0.05 from 122.60) | **Competitive rival (matches 2026 pilot exactly)** |
| 43 | S3 Demand Form | **Exact constant-elasticity bridge `exp(m_ch * dlogQ_card) - 1` (K=2)** | **122.64** | HAGA 55.38 | 268.36 | 0 | **Yes (C3=122.64 > 122.60)** | **Competitive rival; C3 upper bound too narrow** |
| 44 | S3 Demand Form | **Exact constant-elasticity bridge with Month FE / Control-DiD** | **123.71 / 124.90** | **HAGA 55.50 / 57.77** | 269.43 / 270.62 | 0 | **Yes (C3, HAGA)** | **Competitive rival; C3 & HAGA upper bounds too narrow** |
| 45 | S3 Demand Form | Log-point approximation `m_ch * dlogQ_card` (omits `exp()-1`) | 112.15 | HAGA 50.99 | 257.87 | 0 | Yes (C3, HAGA, NET) | Understates +14.92% pilot lift as 13.90% |
| 46 | S3 Source | **Direct 2024-2025 corridor tariff elasticities with `0.25 * e_{i,c}`** | **115.56** | HAGA 52.36 | 261.28 | 0 | **Yes (C3=115.56 < 115.64)** | **Marginally below C3 lower bound (-0.08 M)** |
| 47 | S3 Source | Direct 2024-2025 corridor elasticities with `0.75^(-e_{i,c}) - 1` | 147.82 | HAGA 64.17 | 293.54 | 0 | Yes (most) | Refuted by 2026 pilot (`Chi2=297.6, p=2e-60` vs `Chi2=39.3`) |
| 48 | Rounding | Rounding S1, S2, S3 to 2 decimals before summing and allocating SEK 420 M | - | FC_CAP 260.81 | 265.01 | 0 | No | Max corridor capex diff = 0.01 M |

### B3. Tier-Stability, Joint Cross-Stream Envelope, and Bootstrap Band-Enclosure Table

We tested:
- **Joint Clean Cross-Stream Battery A (`pct_bridge` S3 only):** 8 clean S1 specs (`power_L2`, `huber`, `soft_l1`, `quad_phi`, `cubic_phi`, `cubic_Bspline`, `cor_indep`, `quadT`) x 8 clean S2 specs (`LN_AFT`, `LN_Duan`, `Weibull`, `LogLog`, `Gamma`, `CoxPH`, `LN_qcat`, `LN_interact`) x 7 clean S3 specs (`K1`, `K2`, `K3`, `CtrlDiD`, `TWFE`, `MonthFE`, `Tar24`) = 448 joint combinations -> **0 tier flips**.
- **Joint Clean Cross-Stream Battery B (including exact constant-elasticity S3 bridge `exp(m_ch * dlogQ_card) - 1`):** 8 S1 x 8 S2 x 11 S3 = 704 joint combinations -> **0 tier flips**.
- **Full 960-combination battery (earlier run including `LN_distFE` and `corridor_specific_ratios`):** **0 tier flips**.
- **Joint Nonparametric Bootstrap (B = 500 resamples across all 3 streams):** **0/500 (0.00%) tier flips**.

| Graded Quantity | Point (SEK M) | Author Band (SEK M) | Clean Joint Env (pct S3) | Clean Joint Env (incl. constE S3) | Bootstrap 95% CI (B=500) | Band Status | Recommended Solution-Only Band (SEK M) |
|---|---:|---|---|---|---|---|---|
| ANGE-05 | 54.45 | 52.61 to 59.50 | 53.59 to 55.33 | 53.59 to 55.63 | 53.12 to 55.77 | OK | Keep `52.61 to 59.50` |
| HAGA-01 | 53.58 | 51.73 to 56.63 | 52.20 to 56.41 | **52.20 to 58.36** | **50.67 to 56.61** | **UPPER TOO NARROW** (constE S3); lower inside boot CI | Widen to `50.65 to 58.40` (or `51.73 to 58.40` cross-spec) |
| LIND-02 | 49.31 | 47.66 to 50.88 | 48.62 to 50.74 | **48.62 to 50.89** | 48.63 to 49.99 | BORDERLINE UPPER (+0.01) | Widen to `47.66 to 51.00` |
| MOLO-03 | 35.65 | 34.65 to 36.59 | **35.07 to 37.32** | **35.07 to 37.48** | **34.34 to 36.94** | **UPPER TOO NARROW** (even pct-only!) | Widen to `34.30 to 37.50` |
| FRID-04 | 32.57 | 29.71 to 33.85 | 31.42 to 33.69 | **31.42 to 34.09** | **31.17 to 34.38** | **UPPER TOO NARROW** | Widen to `29.71 to 34.40` |
| PART-06 | 27.83 | 26.72 to 29.44 | 27.26 to 28.98 | 27.26 to 29.33 | **26.52 to 29.26** | OK cross-spec (0.20 above boot lo) | Widen lower to `26.50 to 29.44` (optional) |
| TORSL-07 | 11.62 | 8.52 to 13.68 | 11.27 to 12.43 | 11.27 to 12.52 | 11.01 to 12.29 | OK | Keep `8.52 to 13.68` |
| **C1 (Battery)** | 94.60 | 87.69 to 101.11 | 92.92 to 99.60 | 92.92 to 99.60 | 93.93 to 95.36 | OK | Keep `87.69 to 101.11` |
| **C2 (Substation)** | 51.12 | 50.01 to 51.34 | **50.34 to 51.41** | **50.34 to 51.41** | **49.16 to 52.83** | **UPPER TOO NARROW** (+0.22 M headroom only!) | Widen to `49.15 to 52.85` (min `50.01 to 51.50` cross-spec) |
| **C3 (Mode-Shift)** | 119.30 | 115.64 to 122.60 | 116.55 to 121.40 | **116.55 to 124.90** | **113.89 to 125.69** | **UPPER TOO NARROW** (constE S3 = 122.64-124.90; direct2425 = 115.56) | Widen to `113.85 to 125.70` (min `115.50 to 125.00` cross-spec) |
| **Total Network** | 265.01 | 257.94 to 272.29 | **259.80 to 272.42** | **259.80 to 275.92** | 259.41 to 272.18 | **UPPER TOO NARROW** (even pct-only!) | Widen to `257.94 to 276.00` |
| **Full-Conv Value** | 157.35 | 153.29 to 163.99 | 154.45 to 161.95 | **154.45 to 164.33** | - | **UPPER TOO NARROW** (constE S3) | Widen to `153.29 to 164.50` |
| **Full-Conv Capex** | 260.81 | 259.16 to 265.84 | 259.35 to 262.50 | 259.35 to 262.90 | - | OK | Keep `259.16 to 265.84` |

Note on `LIND-02` physical battery boundary (`101.40 pp` vs `92.0 pp`): Standard Section 2.1 defines Stream 1 as `swap_val_per_pp_sek_m * max(0, drop - 30.0)` with no upper ceiling (domain-wise, >92 pp energy-equivalent deficit means a bus requires a mid-cycle relief-bus swap). Capping `drop <= 92.0 pp` leaves all 7 tiers unchanged (`LIND-02 = 45.18 M >= 42.0 M`), so this does NOT break determinism, though it would fall below `LIND-02`'s current lower bound (`47.66 M`).

---

## Required Fixes (`FIX_NOW` List)

All required fixes are **SOLUTION-ONLY** (editing `submission.md` and matching golden workbook summary bands). **Zero changes to `prompt.txt` or `target.zip` are required.**

1. **[Solution-only, `submission.md` + golden workbook] Widen narrow honest-band endpoints to enclose joint cross-stream estimand-faithful rivals:**
   - Why: Current bands reflect one-stream-at-a-time sensitivity and exclude single-stream competitive rivals (`S2_LN_Duan`/`Student-t AFT` at `C2 = 51.41 M`; `S3_ExactConstElast` at `C3 = 122.64 to 124.90 M`, `HAGA-01 = 57.77 M`; `DirectTariff2425_lin` at `C3 = 115.56 M`) as well as simultaneous clean S1 x S2 x S3 combinations (`MOLO-03` up to `37.48 M`, `FRID-04` up to `34.09 M`, `LIND-02` up to `50.89 M`, `NET` up to `275.92 M`, `FC_VAL` up to `164.33 M`).
   - Exact change: Update the uncertainty bands in `Final Recommendation`, `Supplementary Q1`, `Supplementary Q2`, `Critical Components`, and the golden workbook to at least the Clean Joint Envelope (or bootstrap-inclusive envelope): `C2: 49.15 to 52.85 M` (cross-spec min `50.01 to 51.50 M`), `C3: 115.50 to 125.00 M` (boot-inclusive `113.85 to 125.70 M`), `HAGA-01: 51.73 to 58.40 M`, `LIND-02: 47.66 to 51.00 M`, `MOLO-03: 34.30 to 37.50 M`, `FRID-04: 29.71 to 34.40 M`, `NET: 257.94 to 276.00 M`, `FC_VAL: 153.29 to 164.50 M`. All widened bands remain far from every funding tier cutoff (`25.0 M`, `42.0 M`) and every rejected shortcut route.
2. **[Solution-only, `submission.md` Final Recommendation] Fix non-existent section citation:**
   - Exact change: Replace `"under Standard KMMA-CAP-2027 Sections 4.1 and 4.2:"` with `"under Standard KMMA-CAP-2027 Section 4.1:"` (Section 4.2 does not exist in `kmma_capital_allocation_standard_2027.pdf`).
3. **[Solution-only, `submission.md` Step 4.1] Fix imprecise `41.38 M` shortcut description and remove internal code token `OFS_S3`:**
   - Exact change: Replace `"flat 1 / share_card gross-ups (OFS_S3 drops HAGA-01 to SEK 41.38 M)"` with `"applying the observed SMART_CARD pilot elasticity uniformly across all three payment channels (dropping HAGA-01 to SEK 41.38 M; a literal 1 / share_card gross-up of corridor total-ridership pilot lift drops HAGA-01 further to SEK 35.06 M)"`.
4. **[Solution-only, `submission.md` Supplementary Q3 / Steps 2-3] Document exact F1 and F2 evaluation slice cutoffs:**
   - Exact change: State the exact `phi` and temperature cutoff used for F1 (`1.280 pp`) and exact `trenching_km` cutoff used for F2 (`3.798 months`) so every validation RMSE reproduces to 3 decimals directly from the prose (as F3 already does on 2025 non-card rows `n = 28`).
5. **[Optional, only if `target/` is ever rebuilt] Clarify uncapped energy-equivalent drop in `kmma_capital_allocation_standard_2027.pdf` Section 2.1:**
   - Not required for determinism (0 tier flips even if capped at 92 pp), but inserting `"uncapped energy-equivalent"` before `"end-of-cycle winter state-of-charge drop"` in Section 2.1 permanently closes any question about `LIND-02`'s `101.40 pp` drop exceeding `92%` departure SoC.
