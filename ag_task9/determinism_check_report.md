# Holistic Audit v6 (Determinism Mode) - ag_task9 v3

Audit mode: determinism (pre-platform pass: Step 0, Part A, Part B, and giveaway/Gate B checks only; no difficulty pricing or Part C/D).
Audit date: 2026-12-11
Workspace audited: `/tmp/det-ag_task9-v3/` (strict isolation: `ag_task9/generator/*` and `DESIGN_NOTE.md` were not opened).

## Artifact Checksums (MD5)

- `prompt.txt`: `598606decd2cac1d883a302206a8b1f8`
- `submission.md`: `cab228cf29b067df87bf7c73320cf95f`
- `golden.zip`: `1f1ce2115e80a9b03f3e53051b939dc8`
- `golden/bcrbfa_2027_freshet_stage_model.xlsx`: `859978ae5bb08285f3898bce7a88aa72` (matches `golden.zip` entry byte-for-byte)
- `golden/bcrbfa_2027_levee_mandates.json`: `2599cde992f847bc8da072d15a11524f` (matches `golden.zip` entry byte-for-byte)
- `target/` (15 files):
  - `BCRBFA_Freshet_Levee_Standard_2027.pdf`: `3f892e7dca7507945d8cf5afff050d8c`
  - `BCRBFA_Hydrometric_Operations_Manual_2026.pdf`: `5278f6cae470230bfad1a8db94bf1cda`
  - `annual_hydrometric_bulletin_2024_2026.xlsx`: `cde863bd485ede979840257123e2af78`
  - `basin_code_crosswalk.csv`: `e3d868aec58339c075933d87bb56a4f7`
  - `basin_levee_roster_2027.xlsx`: `e67fa93dcbabcc190b184aef7138272f`
  - `bcrbfa_vehicle_fleet_review_2026.pdf`: `a0580d19fc7f85bdeb19cfcba9087e6b`
  - `bridge_pier_backwater_log_2024_2026.csv`: `2fb330ac0688831a379c98f2e064102e`
  - `bypass_channel_rating_log_2024_2026.csv`: `c8ebac4d401d18b2e331321a4a11485c`
  - `daily_catchment_storage_2024_2026.csv`: `bb1d5ede537f9a94c72f33f16a3849ae`
  - `daily_storm_gauge_bypass_2024_2026.csv`: `dffd7aa1969c5c48261889956d7b44c0`
  - `depot_fuel_invoices_2026.csv`: `caf509901dfb7c24e1f38eab1e7a1823`
  - `design_storm_bypass_plan_2027.xlsx`: `cd8ca2ed40c8e62a86b7138cb3d0f6b5`
  - `freshet_inflow_scenario_2027.xlsx`: `0afce0620920e63a3c4154b403ac8bd3`
  - `station_office_utilities_2026.xlsx`: `61a123d939b47b5503fdc65d72c5a571`
  - `watershed_debris_outlook_2027.xlsx`: `15baa3912d2abf874f3ce4b8e41d8032`

## Verdict and Summary Lines

- **Verdict:** DETERMINISTIC
- **Disposition:** APPROVE
- `correctness: passed`
- `figures_checked: 55 deciding and supporting figures independently reproduced (6 H1, 6 H2, 6 H3, 6 combined totals, 6 margins, 6 statutory classifications, 3 network/tier means, min clearance, 10 calibrated model parameters, 5 data-hygiene control counts, 15 out-of-time 2026 F1-F3 falsification RMSEs and composite ratios, all 42 sensitivity rows, all 6 JSON records, and all 234 Excel formulas)`
- `mismatches: 0`
- `decision_reproduces: yes`
- `determinism: pinned`
- `unpinned_forks: none`
- `giveaway_check: clean`
- `reproducibility: no random step (golden pipeline is strictly closed-form OLS; stochastic tree rivals tested across 3 seeds yield 0 call flips)`
- `margin: SKEE-TER 343.88 cm vs 320.00 cm inclusive threshold (+23.88 cm golden clearance; range across 2,744 author Cartesian variants [342.93, 346.50] cm and across 8,280 expanded adversarial Cartesian variants [341.02, 346.50] cm) - clear`

---

## Step 0: Pre-Flight Completeness and Scope Match

1. **Answer present:** PASS. `submission.md` contains complete, concrete numerical values across Final Recommendation, Supplementary Questions (all 3 hydraulic components for all 6 active sub-basins plus six-basin means and explicit bands), Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternative Answers / Paths (6 valid-route bullets and 2 tempting wrong approaches with quantitative falsification pins). Both requested deliverables (`bcrbfa_2027_freshet_stage_model.xlsx` and `bcrbfa_2027_levee_mandates.json`) are present and match `golden.zip` byte-for-byte.
2. **Inputs belong to this task:** PASS. All entities, dates, files, and statutory rules align exactly across `prompt.txt`, `target/*`, `submission.md`, and `golden/*`:
   - Authority and standard: British Columbia River Basin Flood Authority (BCRBFA), circular `BCRBFA-FLD-2027` (`BCRBFA_Freshet_Levee_Standard_2027.pdf`, issued 31 December 2026, effective 1 January 2027) and `BCRBFA-OPS-2026-12` (`BCRBFA_Hydrometric_Operations_Manual_2026.pdf`, issued 17 December 2026).
   - Active 2027 scope: 6 sub-basins carrying `status = ACTIVE_2027` (`COLU-REV`, `FRAS-LOW`, `NECH-PRG`, `PEAC-FSJ`, `SKEE-TER`, `THOM-KAM`), each evaluated independently against the inclusive `>= 320 cm` statutory line (`LEVEE_REINFORCEMENT_REQUIRED` vs `ROUTINE_SURVEILLANCE`).
   - Excluded drafts: 8 `DRAFT_2026` rows (2 in `basin_levee_roster_2027.xlsx`, 2 in `design_storm_bypass_plan_2027.xlsx`, 2 in `freshet_inflow_scenario_2027.xlsx`, 2 in `watershed_debris_outlook_2027.xlsx`), explicitly excluded by Standard Section 1.1.
   - Excluded administrative distractors: 3 non-hydrometric files (`bcrbfa_vehicle_fleet_review_2026.pdf`, `depot_fuel_invoices_2026.csv`, `station_office_utilities_2026.xlsx`), explicitly excluded outside flood-stage accounting by Standard Section 1.2.
   - Historical archive window: 2024-01-02 through 2026-12-31 (0 dates after 2026-12-31 across all CSVs).

---

## Part A: Independent Reproduction (Derive-First, Then Compare)

### Blind Derivation Summary

Before opening `submission.md` or `golden/*`, we cleaned the four hydrometric CSVs using `basin_code_crosswalk.csv`, exact primary-ID deduplication, and mixed ISO/Canadian (`DD/MM/YYYY`) date standardization, then independently discovered and estimated all three hydraulic processes from the data:
- **H1 (Storm-Bypass):** Off-storm calibration tests (`n = 480`) give through-origin bypass gain `gamma = 0.420037 cm/(m3/s)` (`SE = 0.001231`, `R2 = 0.9959`, intercept `p = 0.649`, basin FE `p = 0.723`). Naturalizing daily storm stages (`recorded_stage_cm + gamma * bypass_diversion_m3s`) and testing basin-by-inflow slope heterogeneity (`F = 505.70, p < 1e-300`, reducing RMSE from `5.6285` to `4.7835 cm`) yields basin-specific unregulated storm slopes (`THOM-KAM` `0.5196` vs attenuated recorded slope `0.2379`). Blind H1 projections matched the author to `0.00 cm` on all 6 basins.
- **H2 (6-Day Storage Routing):** Chronologically ordered consecutive daily pairs (`n = 6,564`) reveal a clean coupled AR(1) storage state equation (`S_t = 0.0259 + 0.7997 S_{t-1} + 0.9203 I_t`, intercept `p = 0.785`, basin heterogeneity `p = 0.191`, lag-2 `p = 0.436`) and detention stage observation equation (`H2_t = mu2_b + 0.5766 S_t + 0.3525 I_t`, basin FE `p < 1e-300`, basin-specific slope heterogeneity `p = 0.644`, quadratic `S^2` `p = 0.812`). Blind H2 projections (with the insignificant state intercept retained) landed within `0.00 to 0.06 cm` of the author on all 6 basins; dropping the insignificant intercept matched the author to `0.0001 cm`.
- **H3 (Overbank Floodplain & Woody-Debris Pier Backwater):** Binned local regressions across `channel_flow_m3s` revealed zero debris effect below `100 m3/s` (`p = 0.26 to 0.78`) and linearly growing debris backwater plus a flattened floodplain slope above `100 m3/s`. Continuous profile-RSS optimization located the bankfull inflection blindly at `tau_hat = 99.9690 m3/s` (integer profile minimum `100.0 m3/s`, `RMSE = 4.194 cm`, `R2 = 0.9585`, quadratic terms `p = 0.60 / 0.95`, linear debris main effect `p = 0.81`, basin-specific slopes `p = 0.24`). Blind H3 projections matched the author to `0.00 cm` on all 6 basins.

### Deciding Figures Comparison (`figures_checked`)

| Sub-Basin | H1 Derived | H1 Author | H2 Derived (No-Int / Blind-Int) | H2 Author | H3 Derived | H3 Author | Total Derived | Total Author | Margin Derived | Margin Author | Tier | Agree |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| FRAS-LOW | 158.8414 | 158.84 | 125.9170 / 125.884 | 125.92 | 101.3568 | 101.36 | 386.1152 | 386.12 | +66.12 | +66.12 | LEVEE_REINFORCEMENT_REQUIRED | Agree |
| COLU-REV | 92.7698 | 92.77 | 86.8304 / 86.827 | 86.83 | 174.4524 | 174.45 | 354.0526 | 354.05 | +34.05 | +34.05 | LEVEE_REINFORCEMENT_REQUIRED | Agree |
| THOM-KAM | 192.5328 | 192.53 | 80.3636 / 80.363 | 80.36 | 79.8021 | 79.80 | 352.6985 | 352.70 | +32.70 | +32.70 | LEVEE_REINFORCEMENT_REQUIRED | Agree |
| SKEE-TER | 98.9603 | 98.96 | 157.1405 / 157.080 | 157.14 | 87.7829 | 87.78 | 343.8836 | 343.88 | +23.88 | +23.88 | LEVEE_REINFORCEMENT_REQUIRED | Agree |
| NECH-PRG | 86.7038 | 86.70 | 105.9798 / 105.961 | 105.98 | 83.0687 | 83.07 | 275.7523 | 275.75 | -44.25 | -44.25 | ROUTINE_SURVEILLANCE | Agree |
| PEAC-FSJ | 91.2356 | 91.24 | 96.6769 / 96.691 | 96.68 | 82.1676 | 82.17 | 270.0801 | 270.08 | -49.92 | -49.92 | ROUTINE_SURVEILLANCE | Agree |
| **Six-Basin Mean** | **120.1740** | **120.17** | **108.8180** | **108.82** | **101.4384** | **101.44** | **330.4304** | **330.43** | **+10.43** | **+10.43** | 4 Required / 2 Routine | Agree |

Additional headline and parameter checks (all Agree):
- Flagged 4-basin mean: `359.1875` vs author `359.19`; routine 2-basin mean: `272.9162` vs author `272.92`; min clearance: `23.8836 cm` (`SKEE-TER`) vs author `23.88 cm`.
- Step 1 parameters: `gamma = 0.420037` (author `0.420037`), joint panel `gamma = 0.423546` (author `0.423546`), all 6 basin intercepts and naturalized/recorded slopes match to 6 decimal places.
- Step 2 parameters: `rho = 0.800071` (author `0.800071`), `eta = 0.920447` (author `0.920447`), `kappa = 0.576612` (author `0.576612`), `phi = 0.352498` (author `0.352498`), all 6 basin bases `mu2_b` match to 6 decimal places; `SKEE-TER` Day-6 storage `189.18 mm` matches exact.
- Step 3 parameters: knot `100.0 m3/s` (continuous optimum `99.9690 m3/s`), `c1 = 0.483082` (author `0.483082`), `c2 = 0.039119` (author `0.039119`), `theta3 = 0.779350` (author `0.779350`), all 6 basin bases `mu3_b` match to 6 decimal places.
- Data-hygiene control counts: `daily_storm_gauge_bypass` (6,700 raw -> 6,570 unique, 130 exact ID dups, 1,454 slash dates, 2,190 legacy codes), `bypass_channel_rating_log` (492 -> 480, 12 dups, 102 slash, 170 legacy), `daily_catchment_storage` (6,700 -> 6,570, 130 dups, 1,413 slash, 2,190 legacy, 6,564 lag pairs), `bridge_pier_backwater_log` (9,750 -> 9,600, 150 dups, 2,068 slash, 3,139 legacy) - 100% exact match.

### Verification of Falsification Diagnostics (F1-F3) and Shortcut Claims

All 2026 out-of-time falsification diagnostics (train 2024-2025, score held-out 2026) reproduced to `0.000 cm`:
- **F1** (`n = 173` held-out 2026 days: `GATE_MAINTENANCE` storm days with `Q >= 130 m3/s` in `FRAS-LOW`/`NECH-PRG` plus high-bypass days `D >= 70 m3/s` in `THOM-KAM`/`PEAC-FSJ`): Golden `4.741 cm` vs Recorded-Stage Rating `15.363 cm` (both linear and quadratic recorded-stage curves give `15.363 cm`), Mean-Bypass Adjustment `14.072 cm`, Unregulated Projection `22.829 cm`.
- **F2** (`n = 8` held-out 2026 6-day wet bursts with `I >= 35 mm/day` for `>= 6` contiguous days): Golden `4.630 cm` vs Fixed Day-0 `62.654 cm`, Static Same-Day Inflow `47.280 cm`, 1-Day Lag `44.901 cm`, Zero-Drainage Accumulation `85.604 cm`.
- **F3** (`n = 703` held-out 2026 overbank survey events with `F >= 120 m3/s`): Golden `4.214 cm` vs Additive Debris `18.305 cm`, Plateau-Only `22.464 cm`, Linear Flow `18.419 cm`, Uniform Max-Debris `60.534 cm`.
- **Composite geometric ratios:** Golden `1.00x`, Standard Rigorous `5.754x` (author `5.75x`), Direct Historical `5.608x`, One-Fact Shortcuts `5.011x`, Over-Corrections `10.855x` (author `10.85x`).
- **Shortcut / Wrong-Approach figures verified:**
  - Step 1: `THOM-KAM` quadratic-plus-seasonal recorded-stage rating reproduces `119.89 cm` exact (all 6 basins within `0.17 cm` of Sheet 01 Col L; linear recorded-stage gives `126.63 cm` used in Direct Historical `285.44 cm`), mean-bypass adjustment reproduces `133.72 cm` exact, `PEAC-FSJ` unregulated reproduces `164.74 cm` exact.
  - Step 2: `SKEE-TER` fixed Day-0 `78.04 cm` exact, 1-day lag `101.77 cm` exact, `NECH-PRG` zero-drainage `160.73 cm` exact.
  - Step 3: `COLU-REV` additive debris `114.12 cm` exact, plateau-only `101.74 cm` exact, `NECH-PRG` linear flow `100.02 cm` exact, uniform max-debris `171.91 cm` exact.
  - Wrong Approach 1 (`FRAS-LOW` 320.18, `THOM-KAM` 263.31, `SKEE-TER` 264.30, `COLU-REV` 265.17) and Wrong Approach 2 (`PEAC-FSJ` 343.59 / 338.35, `NECH-PRG` 330.50 / 364.60, `THOM-KAM` 363.20, `SKEE-TER` 424.01, `COLU-REV` 354.05) all reproduce cleanly.

### Golden Deliverable Verification (Excel Workbook & JSON Register)

- **`bcrbfa_2027_freshet_stage_model.xlsx`:** 7 visible tabs (`00_Executive_Decision` [1 chart, 43 formulas], `01_Step1_Bypass_Naturalize` [18 formulas], `02_Step2_Storage_Routing` [48 formulas], `03_Step3_Overbank_Debris` [36 formulas], `04_Sensitivity_42_Variants` [84 formulas], `05_Falsification_2026` [5 formulas], `06_Audit_Controls` [0 formulas]). Total **234 live formulas**, **0 `None` cached values** under `openpyxl(data_only=True)`, **0 Excel error tokens** (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`), and **0 cached-vs-recalculated discrepancies (`> 1e-6`)** after fresh headless LibreOffice Calc recalculation (`libreoffice --headless --convert-to xlsx`). Every figure agrees across all 7 tabs, `submission.md`, and the JSON register.
- **`bcrbfa_2027_levee_mandates.json`:** Valid JSON containing top-level metadata (`BCRBFA-FLD-2027`, `2026-12-31`, `320.0`, inclusive rule), summary block (`active_basin_count = 6`, `required_count = 4`, `routine_count = 2`, means, `min_clearance_cm = 23.88`, `cartesian_variants_tested = 2744`, `cartesian_flips = 0`), and all 6 ranked basin records with exact H1, H2, H3, full-precision rounded totals, margins, statutory classifications, dispatch actions, and component bands matching `submission.md` and the workbook.

---

## Part B: Determinism, Convention Check, Prompt Replay, and Adversarial Fork Battery

### Prompt-Instruction Replay

| Prompt Sentence | Literal Solver Action | Author Matches | Status |
|---|---|---|---|
| "Which British Columbia River Basin Flood Authority sub-basins cross the 320 cm 2027 freshet peak stage threshold for mandatory levee reinforcement?" | Classify each active BCRBFA sub-basin against `>= 320 cm` inclusive per `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 (`LEVEE_REINFORCEMENT_REQUIRED` vs `ROUTINE_SURVEILLANCE`). No basin sits within 23 cm of 320 cm, so `>=` vs `>` is identical. | Yes | Pass |
| "The engineering committee needs each active sub-basin's 2027 classification, projected peak stage, and three statutory hydraulic components from the 2024 to 2026 hydrometric archive." | Filter strictly to the 6 `ACTIVE_2027` sub-basins (excluding 8 `DRAFT_2026` rows and 3 administrative files per Standard Sec 1.1-1.2), derive H1, H2, H3 from 2024-2026 hydrometric CSVs, sum at full precision (`Total = H1 + H2 + H3` per Sec 2), and report all six basins. | Yes | Pass |
| "A linked Excel workbook carries the basin calculations and verification checks, paired with a JSON mandate register for flood dispatch." | Deliver formula-linked `bcrbfa_2027_freshet_stage_model.xlsx` (calculations, margins, classification, sensitivity and 2026 falsification checks) and `bcrbfa_2027_levee_mandates.json` (basin mandates, components, totals, margins per Sec 3). | Yes | Pass |

### Verification of Author's Alternative Answers / Paths Box

All 6 valid-route bullets in `submission.md` were independently reproduced in code and cross-checked against Sheet `04_Sensitivity_42_Variants`:
- Bullet 1 (Step 1 two-stage OLS/int/median/Huber/WLS): `THOM-KAM` `[192.24, 192.55]`, `PEAC-FSJ` `[90.89, 91.57]` (author: `192.24 to 192.55`, `90.89 to 91.56`; 0.01 cm rounding). All 6 calls unchanged.
- Bullet 2 (Step 1 joint OLS/Huber/basin-gamma/2025-26): `THOM-KAM` `[192.26, 193.09]`, `PEAC-FSJ` `[90.43, 91.59]` (author: `192.26 to 193.09`, `90.43 to 91.58`). All 6 calls unchanged.
- Bullet 3 (Step 2 Huber/WLS/ridge/basin-dyn): `SKEE-TER` `[157.14, 157.44]`, `PEAC-FSJ` `[96.63, 96.81]` (author: `157.14 to 157.43`, `96.62 to 96.81`). All 6 calls unchanged.
- Bullet 4 (Step 2 Koyck/2025-26/leave-SKEE-TER-out): `SKEE-TER` `[156.88, 159.04]`, `PEAC-FSJ` `[96.53, 98.36]` (author: `156.87 to 159.04`, `96.52 to 98.36`). All 6 calls unchanged.
- Bullet 5 (Step 3 profile knot/Huber/WLS/softplus): `COLU-REV` `[174.31, 174.45]`, `NECH-PRG` `[83.05, 83.13]` (author: `174.31 to 174.45`, `83.04 to 83.12`). All 6 calls unchanged.
- Bullet 6 (Step 3 overbank slice `F >= 105`/additive+interaction/2025-26): `COLU-REV` `[174.27, 174.56]`, `NECH-PRG` `[83.01, 83.11]` (author: `174.27 to 174.56`, `83.00 to 83.11`). All 6 calls unchanged.
- Author's 14 x 14 x 14 = 2,744 Cartesian grid: **0 flips**, minimum margin `22.93 cm` at full precision (`22.92 cm` from Sheet 04's 2-decimal rounded cells).
- Alternatives box status: **filled (6 valid route families, 2 tempting wrong approaches; complete, no unpinned call-changing alternative omitted)**.

### Evidence Fork Table (26 Forks Run in Code)

| # | Fork / Estimator Tested | Source | Key Deciding Figures (cm) | All 6 In Band? | Min Margin (cm) | Call Flip? | Pin / Refutation & Convention Class |
|---|---|---|---|---:|---:|---|---|
| 1 | Scope: Include `DRAFT_2026` rows (last-row-wins) | Choice point | COLU 266.61, THOM 288.70, SKEE 271.53, NECH 414.61, PEAC 318.27 (thr 290) | No | N/A | **5 flips** | **Stated pin:** `BCRBFA_Freshet_Levee_Standard_2027.pdf` Sec 1.1 explicitly excludes `DRAFT_2026` across rosters and 2027 schedules. |
| 2 | Scope: Exclude 3 administrative files | Choice point | Identical to golden | Yes | 23.88 | No (0) | **Stated pin:** Standard Sec 1.2 explicitly places administrative/depot files outside flood-stage accounting. |
| 3 | Hygiene: Keep duplicate CSV primary IDs | Choice point | H1 FRAS 158.99, THOM 192.43, PEAC 91.28 | Yes (6/6) | 23.90 | No (0) | **Stated pin:** `BCRBFA_Hydrometric_Operations_Manual_2026.pdf` Sec 1 ("repeated primary record identifiers are counted once"); even un-deduped stays in band with 0 flips. |
| 4 | Hygiene: Drop Canadian `DD/MM/YYYY` slash dates (ISO only) | Choice point | H2 SKEE 156.98, FRAS 126.07, PEAC 96.77 (4,053 lag pairs) | Yes (6/6) | 23.72 | No (0) | **Stated pin:** Operations Manual Sec 1 specifies ISO (`YYYY-MM-DD`) and Canadian (`DD/MM/YYYY`); even ISO-only stays in band with 0 flips. |
| 5 | Threshold inclusivity: `> 320` vs `>= 320` | Choice point | Identical (closest basin SKEE-TER 343.88) | Yes | 23.88 | No (0) | **Stated pin:** Standard Sec 1.1 (`>= 320 cm inclusive`); also invariant since min clearance is 23.88 cm. |
| 6 | Rounding order: Sum 2-dec rounded H1+H2+H3 vs full precision | Choice point | THOM 352.69 (-0.01), PEAC 270.09 (+0.01), others 0.00 | Yes | 23.88 | No (0) | **Stated pin:** Standard Sec 2 ("evaluated at full floating-point precision"); 0.01 cm max rounding shift, 0 flips. |
| 7 | S1: Two-stage off-storm gate OLS with intercept (slope-only & full-intercept subtraction) | Box valid route / Choice point | THOM 192.30 / 192.12; PEAC 91.40 / 91.22 | Yes (6/6) | 23.70 | No (0) | Valid route; stays inside H1 bands, 0 flips. |
| 8 | S1: Two-stage median ratio, Huber, WLS, seasonal, ridge, basin-specific gate `gamma_b`, `NORMAL_OPS`-only, 2024-25, 2025-26, `Q >= 120` | Box valid route / Adversarial | THOM `[191.65, 192.95]`, PEAC `[90.87, 92.34]` | Yes (6/6) | 23.70 | No (0) | Valid routes (10 variants); all 6 basins stay inside H1 bands, 0 flips. |
| 9 | S1: Joint storm-bypass panel OLS, Huber, WLS, seasonal, basin-specific bypass `gamma_b` | Box valid route | THOM `[192.26, 193.10]`, PEAC `[90.36, 91.58]` | Yes (6/6) | 23.88 | No (0) | Valid routes (5 variants); all 6 basins stay inside H1 bands, 0 flips. |
| 10 | S1: Nonlinear quadratic naturalized curve (`Q + Q^2` per basin) | Strongest S1 rival | FRAS 158.04, THOM 190.72, PEAC 94.10 | Yes (6/6) | 24.46 | No (0) | Valid rival; quadratic `Q^2` is null (`p = 0.21 to 0.97` in 5/6 basins), and all 6 basins stay inside H1 bands, 0 flips. |
| 11 | S1: 2SLS using `GATE_MAINTENANCE` as IV (discarding 480 gate tests) | Adversarial rival | THOM 196.64 (+1.05 above 195.59), PEAC 88.19, others in band | 5/6 (THOM OOB) | 24.02 | No (0) | **Dominated by data/standard practice:** `GATE_MAINTENANCE` exists in only 2 basins in 2026 (`SE = 0.0117`, 9.5x noisier than 480-test calibration log `SE = 0.00123`); zero call flips and within +/-3% rubric floor (`198.31`). |
| 12 | S1: Pooled common inflow slope across all 6 basins | First blind attempt / Rival | FRAS 146.83, THOM 166.60, PEAC 82.27 | No (0/6) | 6.76 | No (0) | **Refuted by data (`forced`):** Basin*inflow heterogeneity `F = 505.70, p < 1e-300`; 2026 F1 RMSE degrades from `4.741` to `7.616 cm`. Even so, 0 call flips. |
| 13 | S1: Recorded-stage rating curve (linear & quadratic+seasonal) / Mean-bypass / No 2027 bypass | Box wrong approach | THOM H1 119.89 / 126.63 / 133.72; PEAC 164.74 | No | N/A | **Flips THOM / PEAC** | **Refuted by data (`forced`):** 2026 F1 RMSE `15.363` / `14.072` / `22.829 cm` vs `4.741 cm` golden; breaks off-storm calibration identity. |
| 14 | S2: State eq with intercept (blind first run), Huber, WLS, ridge (10/50), wet subsets (`S>=45`, `I>=15`), sub-windows (24-25, 25-26, 2026), leave-SKEE-TER-out | Box valid route / You | SKEE `[156.54, 157.53]`, PEAC `[96.39, 96.87]` | Yes (6/6) | 23.28 | No (0) | Valid routes (11 variants); all 6 basins stay inside H2 bands, 0 flips. |
| 15 | S2: Basin-specific recession dynamics (`rho_b, eta_b`) & fully separate per-basin state + obs equations | Box valid route / Adversarial | SKEE 157.43 / 157.86, FRAS 125.56 / 125.33 | Yes (6/6) | 24.18 | No (0) | Valid routes; basin heterogeneity F-tests are null (`p = 0.191`, `p = 0.644`), and all 6 basins stay inside H2 bands, 0 flips. |
| 16 | S2: Direct 6-step-ahead regression (`H2_t ~ basin + S_{t-6} + I_t..I_{t-5}`, pooled & per-basin) | Strongest S2 rival | SKEE 157.69 / 158.52, PEAC 96.66 / 97.29 | Yes (6/6) | 24.43 | No (0) | Strongest reduced-form rival; skips state recursion entirely yet lands 100% inside all 6 H2 bands, 0 flips. |
| 17 | S2: Reduced-form 12-day distributed lag / Koyck & quadratic storage obs eq | Box valid route / Adversarial | SKEE 158.19 / 159.04 / 156.98, PEAC 97.02 / 98.36 / 96.68 | Yes (6/6) | 23.73 | No (0) | Valid routes; all 6 basins stay inside H2 bands, 0 flips. |
| 18 | S2: Omit direct inflow `I_t` from obs equation (`H2 ~ basin + S_t`) | Adversarial rival | PEAC 84.43 (OOB vs `[93.89, 100.86]`), others in band | 5/6 (PEAC OOB) | 24.42 | No (0) | **Refuted by data (`forced`):** `daily_inflow_mm` has `t = 80.01, p < 1e-300`; 2026 F2 RMSE degrades from `4.630` to `6.562 cm`. Even so, 0 call flips. |
| 19 | S2: Fixed Day-0 storage / Static inflow / 1-day lag / Zero drainage (`rho = 1`) | Box wrong approach | SKEE H2 78.04 / 109.59 / 101.77 / 237.26; NECH 160.73 | No | N/A | **Flips SKEE / NECH** | **Refuted by data (`forced`):** 2026 F2 RMSE `62.654` / `47.280` / `44.901` / `85.604 cm` vs `4.630 cm` golden. |
| 20 | S3: Continuous profile-knot (`tau_hat = 99.9690`), fixed knots 98/102, Huber, WLS, ridge, additive+interaction (`W` included), sub-windows (24-25, 25-26, 2026), `F >= 80` | Box valid route / You | COLU `[174.03, 174.94]`, NECH `[82.64, 83.27]` | Yes (6/6) | 23.71 | No (0) | Valid routes (11 variants); all 6 basins stay inside H3 bands, 0 flips. |
| 21 | S3: Smooth softplus transitions (`k = 3, 5, 10`) & strictly overbank slice (`F >= 105`) | Box valid route | COLU `[173.95, 174.46]`, NECH `[83.01, 83.36]` | Yes (6/6) | 23.80 | No (0) | Valid routes; all 6 basins stay inside H3 bands, 0 flips. |
| 22 | S3: Fully separate per-basin hinge regressions | Adversarial rival | FRAS 101.54, COLU 173.83, NECH 82.97 | Yes (6/6) | 24.16 | No (0) | Valid rival; basin slope F-test null (`p = 0.243`), all 6 basins inside H3 bands, 0 flips. |
| 23 | S3: Cubic B-spline tensor interaction (`6 knots x W`, blind to `tau = 100`) & Degree-3 polynomial `(F, W)` | Strongest S3 rivals | B-spline: FRAS 101.31, COLU 174.04, NECH 83.19; Poly3: FRAS 101.32, COLU 175.54, NECH 83.03 | Yes (6/6) | 23.74 | No (0) | Strongest smooth nonparametric rivals; both land 100% inside all 6 H3 bands (B-spline F3 RMSE `4.234 cm`), 0 flips. |
| 24 | S3: Gradient Boosting (3 seeds: 42, 101, 2027) & Random Forest (`seed = 42`) | Adversarial ML rivals | GBR: FRAS 93.51, COLU 172.81, NECH 81.92; RF: FRAS 89.25, NECH 80.09 | 5/6 (GBR) / 4/6 (RF) | 21.81 | No (0) | **Dominated by data/physics:** Overbank archive (`F > 100`) has 0 rows in `W in (0.4, 0.6]`, so axis-aligned step trees drop FRAS-LOW (`W = 0.45`) into the low-debris leaf (`W <= 0.25`) instead of interpolating continuously; worse 2026 F3 RMSE (`4.485`/`4.641` vs `4.214`/`4.234 cm`); 0 call flips across all seeds. |
| 25 | S3: Additive debris plateau / Plateau-only / Linear flow / Uniform max-debris | Box wrong approach | COLU H3 114.12 / 101.74 / 116.06; NECH 100.02 / 171.91 | No | N/A | **Flips COLU / NECH / PEAC** | **Refuted by data (`forced`):** 2026 F3 RMSE `18.305` / `22.464` / `18.419` / `60.534 cm` vs `4.214 cm` golden. |
| 26 | Full Adversarial Cartesian Grid (`20 S1 x 18 S2 x 23 S3 = 8,280` combinations) | Full Cartesian sweep | FRAS `[372.62, 387.56]`, COLU `[352.15, 356.60]`, THOM `[350.51, 358.49]`, SKEE `[341.02, 346.50]`, NECH `[272.08, 277.37]`, PEAC `[266.58, 274.49]` | N/A (Totals) | **21.02** | **No (0 / 8,280)** | Zero classification flips across every combination of all blind estimators (including 2SLS, GBR, and RF); excluding step-function trees, min clearance is `22.93 cm`. |

### Convention Check Summary

Every deciding rule in the task is either **stated** verbatim in `BCRBFA_Freshet_Levee_Standard_2027.pdf` / `BCRBFA_Hydrometric_Operations_Manual_2026.pdf` (active scope, `DRAFT_2026` exclusion, administrative file exclusion, primary-ID deduplication, crosswalk mapping, `DD/MM/YYYY` date format, additive full-precision sum, inclusive `>= 320 cm` cutoff) or **forced** by clean data identities and 2026 out-of-time falsification (`4.74` vs `15.36 cm`, `4.63` vs `62.65 cm`, `4.21` vs `18.30 cm`, and `F = 505.70` / `t = 80.01`). No unstated, contradicted, or unsourced deciding rule was found.

---

## Giveaway Check and Gate B Vocabulary Grounding

### Giveaway Scan (All 15 Target Files)

- **Golden answer leaks:** NONE. Scanning all PDFs, XLSX sheets/XML/comments, and CSVs returned zero occurrences of any golden Total, headline mean, parameter, or deliverable filename. Coincidental 4-digit decimal matches in raw 23,000-row sensor logs (e.g., `86.70`, `0.8001`) are ordinary random float readings.
- **Method hints and generator tells:** NONE. Terms such as `naturalize`, `endogenous`, `AR(1)`, `state-space`, `Koyck`, `recursive`, `bankfull`, `hinge`, `softplus`, `knot`, `interaction`, `100 m3/s`, `falsification`, `Cartesian`, `stump`, `golden`, `python`, `openpyxl`, `reportlab`, `Claude`, and `GPT` return zero hits across all target document text (`plateau` appears only in the geographic basin name `Nechako Prince George Plateau Basin`, and `backwater` only in the authentic survey filename `bridge_pier_backwater_log_2024_2026.csv`).
- **Hidden content and metadata:** 0 hidden XLSX sheets, 0 cell comments, 0 dates after `2026-12-31` in any historical archive. All 3 PDFs carry `Creator: Writer` / `Producer: LibreOffice 24.2` with realistic BCRBFA staff authors and Nov-Dec 2026 timestamps; all 6 XLSX files carry distinct realistic staff creators and Dec 2026 timestamps.
- **`submission.md` hygiene:** 0 non-ASCII characters (0 em/en dashes).

### Gate B Vocabulary Grounding (Whitespace-Normalized Scan)

18 / 18 distinctive terms from Final Recommendation and JSON dispatch actions are verbatim grounded in the shipped files:
- `LEVEE_REINFORCEMENT_REQUIRED`, `ROUTINE_SURVEILLANCE`, `levee crest reinforcement`, `Authorize pre-freshet levee crest reinforcement works`, `Continue standard spring freshet gauge surveillance`, `Projected 2027 Freshet Peak Flood Stage Index`, `320 cm`, `BCRBFA-FLD-2027`, `overbank floodplain`, `catchment detention stage`: verbatim in `BCRBFA_Freshet_Levee_Standard_2027.pdf`.
- `Storm-Gauge`, `off-storm calibration`, `GATE_MAINTENANCE`, `NORMAL_OPS`, `burn-scar`: verbatim in `BCRBFA_Hydrometric_Operations_Manual_2026.pdf` (and CSVs).
- `ACTIVE_2027`, `DRAFT_2026`, `FRAS-LOW`, `COLU-REV`, `THOM-KAM`, `SKEE-TER`, `NECH-PRG`, `PEAC-FSJ`, `bypass`, `woody-debris`, `bridge-pier`: verbatim across PDFs, rosters, and CSVs.

---

## Fix and Optional Notes

- **Fix:** none (Verdict `DETERMINISTIC`, Disposition `APPROVE`).
- **Improve (optional, non-blocking):** Four high-magnitude component bands (`THOM-KAM H1` `[-1.76%, +1.59%]`, `FRAS-LOW H1` `[-2.06%, +1.96%]`, `SKEE-TER H2` `[-1.97%, +2.80%]`, `COLU-REV H3` `[-1.67%, +1.71%]`) and the three six-basin mean bands (`+/-1.3%` to `3.0%`) are constructed as `min/max +/- 2.50 cm`, which is narrower than Holistic Audit v6's +/-3% rubric floor on modelled estimates. Every continuous blind estimator already falls inside these stated bands, and the platform's rubric builder automatically applies the wider of +/-3% or the stated spread, so no repair is required; widening those four bands to +/-3% in a future edit would still exclude every wrong method by 45+ cm while also covering the noisy 2-basin 2SLS estimate (`THOM-KAM 196.64 cm`).
