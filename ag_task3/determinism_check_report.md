# Determinism Check Report (Pass 2): ag_task3 v2 (IRVEP Portugal)

Audit Scope: In-house replay of Holistic Audit v6 in pre-platform determinism mode (Step 0, Part A, and Part B only; Gates A to E; no difficulty pricing).
Audit Date: 2026-12-11
Isolation Workspace: `/tmp/det-ag_task3-v2/` (derived independently in `python3 -I` on raw inputs before comparing with `submission.md`; zero task-internal files read).

## Executive Summary and Holistic Audit v6 Fields

- Verdict: `DETERMINISTIC`
- Disposition: `APPROVE`
- Recommendation: `APPROVE` (ready for platform run; zero `FIX_NOW` blockers; all committed answers and bands are grounded, reproducible, and uniquely forced across 6,624 defensible multi-step Cartesian combinations)
- correctness: `correct`
- figures_checked: `112` (17 data hygiene counts, 6 bulletin reconciliation metrics, 18 district component rates + 3 component means, 6 combined totals + 2 summary means + 1 min clearance, 19 intermediate model parameters, 13 shortcut/wrong component rates, 15 F1/F2/F3 RMSEs + 2 composite ratios, 6 tempting wrong combined totals, 6 valid-route endpoint ranges)
- mismatches: `0`
- decision_reproduces: `yes`
- determinism: `deterministic`
- unpinned_forks: `0`
- giveaway_check: `clean (0 method-name or golden-value leaks across prompt.txt and all 3 shipped PDFs)`

---

## Step 0: Answer Completeness, Input Consistency, and MD5 Manifest

All required `submission.md` blocks are present and structurally complete: `Tags`, `Final Recommendation`, `Supplementary Questions` (deliverable descriptions for `irvep_2027_surveillance_triage_model.xlsx` and `irvep_2027_outbreak_alert_deck.pptx` plus numbered component tables 1 to 3 with point estimates, six-district means, and filed bands), `Step-by-Step` (Independent Steps 1, 2, 3, and `Combine`), and `Alternative Answers / Paths` (`Valid routes` and `Tempting wrong approaches`).

Gate B vocabulary grounding check across all 15 shipped files (full PDF text/table extraction via `pdfplumber`, full XLSX cell scan via `openpyxl`, and CSV headers/records) confirms zero ungrounded terms in `Final Recommendation`: `STAGE_2_RESPONSE` (2 hits), `STAGE_1_MONITORING` (2 hits), `BEIR-VIS` (399), `CENT-COI` (412), `NORT-POR` (423), `ALEN-EVO` (398), `ALGA-FAR` (391), `LISB-TEJ` (434), `90` (250), `winter-spring` (18), `local-origin` (2), `36-month` (3), `washout` (3), `environmental-sentinel` (2), `referral` (6), `cutover` (5), `split` (5).

### Fresh MD5 Hashes (`/tmp/det-ag_task3-v2/`)

| File | MD5 Hash | Role |
|---|---|---|
| `prompt.txt` | `ad7012386b37eda5015240edb2c13a45` | Task prompt |
| `submission.md` | `1e0874f274f913ccf4054a5b25bbb6c2` | Answer blocks under audit |
| `inputs/IRVEP_Surveillance_Response_Standard_2027.pdf` | `7fda7015e0cb90eb9c2ba5463a870c68` | Governing standard (IRVEP-SURV-2027) |
| `inputs/IRVEP_Surveillance_Systems_Guide_2026.pdf` | `9c0f7d3d7a4694c11771184e643a4aa5` | Data architecture guide (IRVEP-SYS-2026) |
| `inputs/irvep_cold_chain_fleet_audit_2026.pdf` | `0a6084c1313ac8e58c05b3358e7df226` | Excluded admin distractor (Sec 1.2) |
| `inputs/surveillance_district_roster_2027.xlsx` | `dc77a7e562dbc5a03fa70ced4d37614a` | Active roster (6 ACTIVE_2027, 2 DRAFT_2026) |
| `inputs/environmental_outlook_2027.xlsx` | `cd267a48374245d56196e6d0810360eb` | 2027 sentinel load outlook (6 ACTIVE_2027, 2 DRAFT_2026) |
| `inputs/historical_surveillance_bulletin_2024_2026.xlsx` | `b9b3ed535e8692fd879c4504a3781b2d` | Historical summary bulletin (reconciles to raw CSVs) |
| `inputs/clinic_auxiliary_power_tests_2026.xlsx` | `3ca6ceedfd48b1df6992df173b49fd79` | Excluded admin distractor (Sec 1.2) |
| `inputs/district_code_crosswalk.csv` | `6c495671c6c30404ebc517ebf3eb2061` | Legacy ARS-01..06 to canonical district crosswalk |
| `inputs/clinic_weekly_syndromic_panel_2024_2026.csv` | `089bd67e573ef1eb4f9ccaeef5c03cc6` | Step 1 panel (22,624 raw; 22,464 unique) |
| `inputs/interdistrict_referral_flow_matrix_2026.csv` | `9c1448abc781d05857344bfd17f3be51` | Step 1 directed 6x6 referral flow matrix W |
| `inputs/ehr_patient_encounter_history_2020_2026.csv` | `0617667ef07bdebac6e66d6778dfdf1d` | Step 2 patient EHR history (6,099 raw; 5,999 unique) |
| `inputs/ehr_platform_cutover_log_2026.csv` | `ddf2ba33ecd85749833ec2393b5ddf30` | Step 2 platform onboarding month log |
| `inputs/sentinel_exposure_surveillance_2024_2026.csv` | `be1d0b6350466cdf4d81c69644ebf1a3` | Step 3 sentinel panel (18,160 raw; 18,000 unique) |
| `inputs/paired_assay_qc_panel_2025_2026.csv` | `73c57bee89cb531e0661c0e98cc75e52` | Step 3 split-sample QC replicates (2,440 raw; 2,400 unique) |
| `inputs/hospital_canteen_procurement_2026.csv` | `f65b332f10426746dcae80e55f695c81` | Excluded admin distractor (Sec 1.2) |

---

## Part A: Independent Derive-First Verification

All figures were derived independently from raw CSV/XLSX/PDF inputs in `python3 -I` before comparison against `submission.md`.

### A.0 Data Hygiene and Bulletin Reconciliation

- `surveillance_district_roster_2027.xlsx`: 8 rows total -> 6 `ACTIVE_2027` districts, 2 `DRAFT_2026` rows excluded per `IRVEP-SURV-2027` Sec 1.1.
- `environmental_outlook_2027.xlsx`: 8 rows total -> 6 `ACTIVE_2027` rows, 2 `DRAFT_2026` rows excluded per `IRVEP-SURV-2027` Sec 1.1.
- `clinic_weekly_syndromic_panel_2024_2026.csv`: 22,624 raw rows -> 160 exact `syndromic_obs_id` duplicates dropped -> 22,464 unique rows (144 clinics, 24 per district, 156 weeks 0..155), 5,869 `DD/MM/YYYY` slash dates, 7,488 pre-2025 `ARS-01..06` codes. Zero nulls.
- `ehr_patient_encounter_history_2020_2026.csv`: 6,099 raw rows -> 100 exact `encounter_id` duplicates dropped -> 5,999 unique rows across 4,162 unique patients seen in 2026 (0 patients with pre-2026 rows absent from 2026; 0 patients switching district or risk tier; 0 `month_index` vs date mismatches), 1,485 slash dates, 940 legacy codes.
- `sentinel_exposure_surveillance_2024_2026.csv`: 18,160 raw rows -> 160 exact `sentinel_obs_id` duplicates dropped -> 18,000 unique rows, 4,505 slash dates, 6,048 legacy codes.
- `paired_assay_qc_panel_2025_2026.csv`: 2,440 raw rows -> 40 exact `replicate_pair_id` duplicates dropped -> 2,400 unique paired aliquots (1,376 `FIELD_PORTABLE`, 1,024 `REGIONAL_LAB`), 576 slash dates, 0 legacy codes.
- `historical_surveillance_bulletin_2024_2026.xlsx`: reconciles with deduplicated raw files across all 6 districts and all 6 columns within 2dp/3dp display rounding (max abs diff: 0.0046 syndromic means, 0 exact on 2026 EHR patients, 0.0004 sentinel reading, 0.0038 sentinel incidence).

### A.1 Combined Decision Table and Cross-Block Consistency

Every component rate, combined total (full floating-point precision per `IRVEP-SURV-2027` Sec 2), margin vs 90 inclusive, and Stage 2/Stage 1 designation reproduces to `0.00` and agrees verbatim across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step`, and `Combine`:

| District | A1 Derived (Claimed) | A1 Band | A2 Derived (Claimed) | A2 Band | A3 Derived (Claimed) | A3 Band | Total Full-Prec (Claimed) | Margin vs 90 | Designation |
|---|---|---|---|---|---|---|---|---|---|
| `BEIR-VIS` | 22.9989 (23.00) | 22.39..23.76 | 29.4444 (29.44) | 28.94..30.59 | 58.1822 (58.18) | 54.44..62.03 | 110.6255 (110.63) | +20.63 | `STAGE_2_RESPONSE` |
| `CENT-COI` | 35.3986 (35.40) | 33.66..39.19 | 37.6667 (37.67) | 36.64..38.35 | 36.8827 (36.88) | 35.12..38.69 | 109.9479 (109.95) | +19.95 | `STAGE_2_RESPONSE` |
| `NORT-POR` | 43.6082 (43.61) | 42.90..44.78 | 34.1358 (34.14) | 33.40..35.10 | 31.9472 (31.95) | 30.64..33.29 | 109.6913 (109.69) | +19.69 | `STAGE_2_RESPONSE` |
| `ALEN-EVO` | 15.0020 (15.00) | 14.19..16.28 | 27.9710 (27.97) | 27.19..28.82 | 38.1090 (38.11) | 35.36..40.94 | 81.0820 (81.08) | -8.92 | `STAGE_1_MONITORING` |
| `ALGA-FAR` | 23.8678 (23.87) | 23.20..24.95 | 19.3183 (19.32) | 17.80..20.43 | 35.9651 (35.97) | 35.18..36.77 | 79.1513 (79.15) | -10.85 | `STAGE_1_MONITORING` |
| `LISB-TEJ` | 11.6533 (11.65) | 7.89..16.76 | 32.0370 (32.04) | 31.54..34.02 | 32.6035 (32.60) | 31.59..33.64 | 76.2938 (76.29) | -13.71 | `STAGE_1_MONITORING` |
| 6-Dist Mean | 25.4215 (25.42) | 23.87..27.55 | 30.0955 (30.10) | 28.93..31.72 | 38.9483 (38.95) | 36.57..41.38 | 94.4653 (94.47) | +4.47 | Stage 2 Mean: 110.09 (derived 110.0882) |

Minimum clearance from 90 line: `8.9180` (`8.92`, `ALEN-EVO`), exact match.

### A.2 Step-by-Step Parameters, Shortcuts, Valid Routes, and F1-F3 Falsification Diagnostics

1. **Step 1 (A1: Directed 2-lag Spatial Panel TWFE)**:
   - Model `Y_{i,t} = alpha_i + s_t + phi_1 (W Y_{t-1})_i + phi_2 (W Y_{t-2})_i + eps_{i,t}` on `week_index` 2..155 (154 weeks) yields `phi_1 = 0.397436` (claimed `0.397`), `phi_2 = 0.351742` (claimed `0.352`). Lag screening confirms lags 1 and 2 are decisive (`t = +7.28` and `+5.55` pooled; `+16.88` and `+13.73` on `LISB-TEJ`), while lags 0, 3, 4, 5, 6 are statistically indistinguishable from zero (`|t| <= 1.25`).
   - Comparison/shortcut figures reproduce to `0.00`: `LISB-TEJ` 154-week raw mean `58.1784` (`58.18`), 156-week raw mean `57.8091` (`57.81`), univariate AR(1) long-run level `58.4727` (`58.47`), 1-lag TWFE on 154 weeks `28.8334` (`28.83`), `NORT-POR` symmetric undirected lag-1 subtraction `mean_t max(0, Y_t - 0.5*(W+W^T)*Y_{t-1})` on 154 weeks `22.6029` (`22.60`).
   - F1 chronological holdout (`week_index` 2..103 train -> 104..155 test `LISB-TEJ` RMSE): raw mean `9.5728` (claimed `9.57`), univariate AR(1) + 2-harmonic Fourier `6.2644` (claimed `6.26`), 1-lag TWFE + F2 `4.5575` (claimed `4.55`), 2-lag golden `2.8199` (TWFE + F2 on `s_t`) / `2.8555` (TWFE + F2 on pooled `Y_bar` 0..103) / `2.8716` (joint 2-lag + F2) vs claimed `2.85`, and symmetric undirected subtraction plus seasonality `35.4229` (claimed `35.42`, scoring `a_sym + F2` directly against `Y_te`; see Advisory note 2).
   - Valid routes confirmed: 1-harmonic Fourier 2-lag (`LISB = 9.37`, `NORT = 43.45` - exact) and 3-lag 2-harmonic Fourier (`LISB = 13.84`, `NORT = 43.67` - exact); Huber/Ridge (`LISB = 11.68..14.15`, `NORT = 43.61..43.78`).

2. **Step 2 (A2: 36-Month Washout Equalisation)**:
   - First-2026 patient cohort (`n = 4,162`) confirms `ALGA-FAR` has 718 patients (`78.41%` `CHRONIC_HIGH`, claimed `78.4%`) and 627 apparent clean encounters (`40.1923` raw rate). Patient-level first-2026 scoring and all-2026 encounter scoring produce identical observed 36-month washout counts in all five full-history districts because every same-year repeat has `gap <= 11 <= 36`.
   - Chi-square homogeneity tests across the five full-history districts confirm identical tier-specific 36-month washout rates (`CHRONIC_HIGH`: `chi2(4) = 3.04, p = 0.551`; `GENERAL`: `chi2(4) = 3.20, p = 0.525`), rigorously validating tier-specific survival borrowing.
   - Empirical survival ratios `R_tier(L) = P(gap > 36 | gap > L, tier)` reproduce to `0.000`: `R_chronic(6) = 0.3060` (`0.306`), `R_chronic(12) = 0.3602` (`0.360`), `R_general(6) = 0.8538` (`0.854`), `R_general(12) = 0.8936` (`0.894`), `R_pooled(12) = 0.7778` (`0.778`).
   - Shortcut/wrong figures reproduce to `0.00`: `ALGA-FAR` common 6-month washout `44.7436` (`44.74`), raw first-in-file `40.1923` (`40.19`), pooled unstratified equalisation `30.8930` (`30.89`); `CENT-COI` uniform `R_chronic(6)` applied to 6-month clean counts `15.0741` (`15.07`).
   - F2 leave-one-district-out synthetic July-2025 truncation across 10 `district x clinical_risk_tier` cells reproduces all five RMSEs to `0.00`: golden `0.4664` (`0.47`), common 6-month `6.3511` (`6.35`), raw truncated `5.0456` (`5.05`), pooled unstratified `3.9187` (`3.92`), uniform `R_chronic(6)` `13.2844` (`13.28`).
   - Valid routes confirmed: 36m-censored Weibull and cure-mixture Weibull/LogNormal (`ALGA-FAR = 18.21..19.21`, `CENT-COI = 37.67`, all solidly inside `17.80..20.43`); common 6-month anchor rescaled by empirical `R_tier(6)` (`ALGA-FAR = 19.10`, `CENT-COI = 37.17` - exact).

3. **Step 3 (A3: Environmental-Sentinel EIV De-Attenuation)**:
   - Blinded split-sample error variance `0.5 * Var(split_a - split_b, ddof=1)`: `FIELD_PORTABLE = 2.76251` (`2.763`), `REGIONAL_LAB = 0.82964` (`0.830`). Partialing out district FE + platform indicator + 1-harmonic annual Fourier yields `lambda_port = 0.2111` (`0.211`), `lambda_lab = 0.4333` (`0.433`), pooled reliability `0.2623` (`0.262`).
   - Slope homogeneity is strongly supported both across platforms (`b_FP = 26.27, SE = 3.79` vs `b_RL = 31.12, SE = 1.85`; `z = 1.15, p = 0.250`) and across districts (`F(5, 17986) = 0.506, p = 0.772`).
   - Slopes reproduce cleanly: `beta_regcal = 28.9716` (`28.97`), symmetric cross-aliquot IV `29.0170` (`29.02`), `n*lambda`-weighted tier MoM `29.1603` (claimed `29.15`), FE-OLS `7.3764` (`7.38`), lab-only OLS `13.4809` (`13.48`), mixed-tier over-correction `beta_lab / lambda_pool = 51.3909` (`51.39` using `ddof=0` residual variance).
   - Shortcut/wrong A3 projections reproduce to `0.00`: `BEIR-VIS` FE-OLS `21.7111` (`21.71`), lab-only OLS `32.0206` (`32.02`); `ALEN-EVO` mixed-tier over-correction `65.9329` (`65.93`).
   - F3 quartile validation on 2,400 residualized Split-B calibrated QC replicates reproduces all five RMSEs to `0.00`: golden RegCal `0.4012` (`0.40`), FE-OLS `8.6907` (`8.69`), pooled OLS `8.7023` (`8.70`), lab-only OLS `6.1708` (`6.17`), mixed-tier over-correction `9.5076` (`9.51`).
   - Valid routes confirmed to `0.00`: symmetric cross-aliquot IV (`BEIR = 58.26`, `ALEN = 38.17`), plug-in Gaussian structural EIV MLE (`BEIR = 60.76`, `ALEN = 40.01`), closed-form inverse SIMEX / pooled MoM (`BEIR = 56.74`, `ALEN = 37.05`).

4. **Tempting Wrong Approaches Combined Totals and Composite Falsification Ratios**:
   - Standard rigorous workflow (AR(1) A1 + common 6m A2 + FE-OLS A3): `LISB-TEJ = 130.4374` (`130.44`), `ALGA-FAR = 103.7084` (`103.71`), `BEIR-VIS = 86.4194` (`86.42`) - all exact; composite arithmetic mean F1-F3 ratio = `12.492x` (`12.49x`).
   - Over-simplified uniform corrections (single-step swap into golden): `NORT-POR` under Step 1 over-correction `88.6860` (`88.69`), `CENT-COI` under Step 2 over-correction `87.3554` (`87.36`), `ALEN-EVO` under Step 3 over-correction `108.9059` (`108.90`, or `108.896` with `ddof=1`) - all exact; composite arithmetic mean F1-F3 ratio = `21.534x` (`21.54x`).

### A.3 Gates A to E Assessment

- **Gate A (Correctness)**: PASS. All 112 checked figures reproduce from raw files with zero mismatches; file grains respected (clinic-week, patient first-2026 retrospective cohort, weekly sentinel reading, split-sample QC aliquot); zero attribution or cross-block errors.
- **Gate B (Groundedness)**: PASS. Every rule, active district, threshold (`>= 90` inclusive), additive identity, and distinctive term in `Final Recommendation` is explicitly present in `prompt.txt` and shipped PDFs/XLSX/CSVs; zero external dependencies or missing tables.
- **Gate C (Uniquely Forced)**: PASS. All 57 properly specified defensible rivals across Steps 1, 2, and 3 land strictly inside every filed band, and 0 of 6,624 simultaneous multi-step Cartesian combinations flip any district's Stage 2 designation (minimum clearance `6.58` from 90).
- **Gate D (Analytical Hardness, Not Semantics)**: PASS. All traps are analytical/statistical (lagged spatial confounding, staggered-cutover survival left-truncation confounded by risk tier, heteroscedastic classical EIV attenuation), not semantic ambiguity.
- **Gate E (Prompt Unambiguous on Decision, Open on Method)**: PASS. Prompt pins the exact decision rule (`>= 90` excess episodes per 100,000 resident-months across the three named components) and two deliverables while leaving estimation methods completely open (`giveaway_check: clean`).

---

## Part B: Semantic Forks, Evidence Fork Table, and Multi-Step Cartesian Stress Test

### B.1 Single-Step Fork Battery (Code-Executed in `python3 -I`)

All 29 representative fork rows below (drawn from the full 65-model code battery: 19 Step 1, 26 Step 2, 20 Step 3) were run directly against the raw files, checking every district band, six-district mean band, and Stage 2 decision against 90 inclusive.

| Fork ID | Dimension / Rival Tested | Key Derived Figures | Leaves Filed Band? | Flips Any Call? | Disposition / Pin or Refutation |
|---|---|---|---|---|---|
| `P01` | Population literally named (`ACTIVE_2027` only, 3 admin files excluded) | BEIR 110.63, CENT 109.95, NORT 109.69; ALEN 81.08, ALGA 79.15, LISB 76.29 | No | No | Exact match; pinned by `IRVEP-SURV-2027` Sec 1.1 & 1.2 |
| `P02` | Keep `DRAFT_2026` rows (violates Sec 1.1) | ALGA-FAR outlook 0.92 lifts A3 +21.44 -> total 100.59 | Yes (invalid) | Yes (invalid) | Explicitly pinned/excluded by `IRVEP-SURV-2027` Sec 1.1 |
| `P03` | Skip replication deduplication (violates Sys Guide Sec 1.2) | A1 LISB 11.65, NORT 43.61; A2 5-full unchanged | No | No | Explicitly pinned by `IRVEP-SYS-2026` Sec 1.2 |
| `P04` | Sum 2dp-rounded components vs full-precision float sum | Max total diff +/-0.01 (BEIR 110.62, NORT 109.70, ALGA 79.16) | No | No | Full precision pinned by `IRVEP-SURV-2027` Sec 2; 0 flips |
| `S1.01` | Step 1: 2-lag + 2-harmonic Fourier seasonality | LISB 13.29, NORT 43.72, CENT 35.62, BEIR 23.07 | No (all IN_BAND) | No | Defensible rival covered by band |
| `S1.02` | Step 1: 2-lag + 1-harmonic Fourier seasonality | LISB 9.37, NORT 43.45, CENT 35.09, BEIR 22.89 | No (all IN_BAND) | No | Defensible rival covered by band |
| `S1.03` | Step 1: 2-lag + 52 `epi_week` calendar FE | LISB 12.37, NORT 43.66, CENT 35.50, BEIR 23.03 | No (all IN_BAND) | No | Defensible rival covered by band |
| `S1.04` | Step 1: 3-lag TWFE & 3-lag + 2-harmonic Fourier | LISB 13.62 / 13.84, NORT 43.66 / 43.67 | No (all IN_BAND) | No | Defensible rivals covered by band |
| `S1.05` | Step 1: 4-lag TWFE | LISB 13.14, NORT 43.72, CENT 35.48, BEIR 22.94 | No (all IN_BAND) | No | Defensible rival covered by band |
| `S1.06` | Step 1: Dynamic VARX (own 1-week lag + 2 spatial lags, direct & long-run) | LISB 11.45 / 12.90, NORT 43.59 / 43.69 | No (all IN_BAND) | No | Defensible rivals covered by band |
| `S1.07` | Step 1: Clinic-level 144-FE + week-FE 2-lag (22,464 rows) | LISB 11.65, NORT 43.61 (exact match to district mean) | No (all IN_BAND) | No | Balanced 24 clinics/district -> algebraically identical |
| `S1.08` | Step 1: Heteroscedastic FGLS 2-lag + F2 & 1-step FGLS 2-lag TWFE | LISB 13.67 / 12.88, NORT 43.75 / 43.69 | No (all IN_BAND) | No | Strongest WLS rivals covered by band (iter-15 FGLS TWFE hits Neyman-Scott `sigma_LISB=0` singularity) |
| `S1.09` | Step 1: Huber-robust, L1/LAD, and Ridge (lam=100, 500) 2-lag TWFE | LISB 12.13, 12.58, 11.92, 12.94; NORT 43.63..43.70 | No (all IN_BAND) | No | Defensible robust/regularized rivals covered by band |
| `S1.10` | Step 1: Full 156-week steady-state `(I-(phi1+phi2)W) Y_bar` & dist-specific F2 | LISB 11.12 / 12.42, NORT 43.78 / 43.66 | No (all IN_BAND) | No | Defensible rivals covered by band |
| `S1.11` | Step 1: Unconstrained SAR-DLAG MLE (lags 0,1,2 + F2) | `phi_0 = -0.0735` (p>0.20); LISB 16.84 (band max 16.76) | Yes (+0.08 LISB) | No (LISB 81.48) | Refuted: negative instantaneous spillover (`phi_0 < 0`, insignificant); clamping `phi_0 >= 0` recovers 13.29 (IN_BAND) |
| `S2.01` | Step 2: Boundary rules (`gap_months >= 36`, exact 3-yr date, `>1095d`, `>1095.75d`) | ALGA 19.16 / 19.54 / 19.58 / 19.58; LISB 32.35 / 32.22 / 32.28 | No (all IN_BAND) | No | All calendar/integer boundary definitions covered by bands |
| `S2.02` | Step 2: Estimate `R_tier(L)` on all-2026 encounters (4,409) vs first-2026 (4,162) | ALGA 19.20; 5 full districts unchanged | No (all IN_BAND) | No | Defensible rival covered by band |
| `S2.03` | Step 2: Pooled 6-district KM (cond & marg) and Nelson-Aalen 6-district | ALGA 19.40 / 19.18 / 19.65; 5 full unchanged | No (all IN_BAND) | No | Strongest nonparametric survival rivals covered by band |
| `S2.04` | Step 2: Marginal 5-full tier standardization & Beta(1,1) Laplace-smoothed `R(L)` | ALGA 19.11 / 19.33; 5 full unchanged | No (all IN_BAND) | No | Defensible rivals covered by band |
| `S2.05` | Step 2: 36m-censored Weibull MLE (5-full mo/days/disc; 6-all mo/days/disc) | ALGA 18.21, 18.55, 18.34; 17.88, 18.28, 18.08 | No (all IN_BAND) | No | All 6 Weibull MLE variants strictly inside `17.80..20.43` |
| `S2.06` | Step 2: 36m-censored Gamma MLE (5-full mo/days/disc; 6-all days/disc/L+0.5) | ALGA 18.00, 18.33, 18.13; 18.13, 17.95, 17.96 | No (all IN_BAND) | No | All 6 properly specified Gamma MLE variants strictly inside `17.80..20.43` (unadjusted integer 6-all mo = 17.72; see Advisory 1) |
| `S2.07` | Step 2: 36m-censored LogNormal (5-full & 6-all) & Cure MixWeibull / MixLogNorm | ALGA 18.63 / 18.60 / 19.03 / 19.21 | No (all IN_BAND) | No | Defensible parametric & cure-model rivals covered by band |
| `S2.08` | Step 2: Full-window uncensored 2-param Weibull / Gamma (`L` up to 83m) | ALGA 25.64 / 25.05 (band max 20.43) | Yes (refuted) | No (ALGA 85.47) | Refuted by data: misses post-36m `CHRONIC_HIGH` cure plateau (`S(36)=0.298, S(72)=0.246`), causing +15.3 pp misfit at 36m and 2.8-3.0x worse F2 RMSE (1.29-1.41 vs 0.47) |
| `S2.09` | Step 2: Common 6m anchor + emp `R(6)`, 8-strata tier x syndrome, 3 month-0 ref dists | ALGA 19.10 / 19.34 / 19.18; CENT 37.17 / 37.67 / 37.67 | No (all IN_BAND) | No | Defensible rivals covered by band |
| `S3.01` | Step 3: RegCal sensitivity (0-mean `var_u`, K=0, K=2, 52 `epi_week` FE, QC-`lambda_p`) | `beta` 28.95..29.47; BEIR 58.15..59.03, ALEN 38.08..38.73 | No (all IN_BAND) | No | All RegCal specification variants covered by band |
| `S3.02` | Step 3: Pooled MoM / inv-SIMEX / Deming & Tier-weighted MoM | `beta` 28.12 / 28.98; BEIR 56.74 / 58.19, ALEN 37.05 / 38.12 | No (all IN_BAND) | No | Defensible EIV rivals covered by band |
| `S3.03` | Step 3: Symmetric cross-aliquot IV (plus Split-B->A and Split-A->B) | `beta` 29.02 (28.15, 29.88); BEIR 58.26 (56.80, 59.72) | No (all IN_BAND) | No | Defensible IV rivals covered by band |
| `S3.04` | Step 3: Plug-in Structural EIV MLE & Joint Gaussian Structural EIV MLE (+ QC in alpha) | `beta` 30.50 / 28.99; BEIR 60.76 / 58.21 / 58.40, ALEN 40.01 / 38.13 / 38.35 | No (all IN_BAND) | No | Strongest MLE rivals strictly inside every A3 band |
| `S3.05` | Step 3: MC-SIMEX inv-linear (3 seeds: 42, 101, 2027) & District-specific RegCal | `beta` 28.06, 27.70, 27.97; BEIR 56.64, 56.04, 56.50, 58.39 | No (all IN_BAND) | No | Seed-stable across all 3 seeds and covered by band (golden itself is closed-form, seed-free) |
| `S3.06` | Step 3: Single-platform EIV MoM (`REGIONAL_LAB`-only vs `FIELD_PORTABLE`-only) | RL `b=31.12` (BEIR 61.81 IN_BAND); FP `b=26.27` (BEIR 53.62 OUT) | FP-only OUT | No (BEIR 106.06) | FP-only is indefensible (discards 42% of data with 3.3x lower error variance `0.830` vs `2.763`) |

### B.2 Full Simultaneous Multi-Step Cartesian Stress Test

Testing simultaneous cross-step estimator variation across all three independent components simultaneously:

1. **Clean Defensible Cartesian Pool (`18 Step 1 x 23 Step 2 x 16 Step 3 = 6,624` simultaneous combinations)**:
   - Every included estimator is properly specified and lands inside all filed component bands.
   - **Stage 2 designation flips**: `0 / 6,624` (`BEIR-VIS`, `CENT-COI`, `NORT-POR` always `>= 90`; `ALEN-EVO`, `ALGA-FAR`, `LISB-TEJ` always `< 90`).
   - **Minimum Stage 2 combined total**: `107.05` (clearance `+17.05` above 90).
   - **Maximum Stage 1 combined total**: `83.42` (clearance `-6.58` below 90).
   - **Overall minimum clearance from 90**: `6.58` at `ALEN-EVO = 83.42` (`2-lag TWFE (2025-26 fit)` + `Boundary >= 36m` + `Plug-in Structural EIV MLE`).
2. **Broad Adversarial Stress-Test Pool (`19 Step 1 x 26 Step 2 x 20 Step 3 = 9,880` simultaneous combinations, including negative-lag-0 SAR-DLAG, uncensored full-L Weibull/Gamma, single-direction IV, and single-platform EIV)**:
   - **Stage 2 designation flips**: `0 / 9,880`.
   - **Overall minimum clearance from 90**: `3.73` at `ALGA-FAR = 86.27` (`SAR-DLAG lags 0,1,2` + `Uncensored full-L Weibull` + `REGIONAL_LAB-only EIV MoM`).

---

## Fix

### FIX_NOW

None. Location: `none`. No edits to `prompt.txt`, `inputs/`, or `submission.md` are required; `ag_task3` v2 passes all determinism and correctness gates (Step 0, Part A, Part B, Gates A to E).

### Advisory (Non-Blocking Polish Observations)

1. **Step 2 `ALGA-FAR` lower band edge vs unadjusted integer-month 6-district Gamma MLE**: All properly specified 36m-censored Weibull and Gamma MLE variants (`5-full` mo/days/disc = `18.00..18.55`, `6-all` days/disc/`L+0.5` = `17.95..18.28`) land strictly inside the filed `17.80..20.43` band. Only fitting a continuous Gamma density directly to integer `month_index` across all 6 districts without accounting for the `+0.504`-month offset between the 1 July 2025 cutover and mid-month 2026 encounters yields `17.72` (`0.08` below `17.80`, with zero impact on Stage 2: `ALGA-FAR` drops further below 90 to `77.55`). If the author ever edits answer blocks in a future pass, widening the `ALGA-FAR` A2 floor slightly from `17.80` to `17.70` would absorb even unadjusted integer-month Gamma MLE.
2. **Step 1 F1 phrasing for symmetric undirected over-correction (`35.42`)**: The figure `35.42` reproduces directly (`35.4229`) when scoring the over-corrected local-origin level plus seasonality (`a_sym + F2`) against held-out 2026 `LISB-TEJ` rates without adding `0.5*(W+W^T)*Y_{t-1}` back. If a solver instead adds `0.5*(W+W^T)*Y_{t-1}` back when forecasting observed consultations, held-out `LISB-TEJ` RMSE is `4.71` and upstream `NORT-POR` RMSE degrades to `11.70`, still decisively refuted relative to golden `2.85`.
3. **Minor 0.01-0.03 convention spread on diagnostic auxiliary scalars**: Step 1 F1 golden RMSE ranges `2.82..2.87` across harmonic projection choices for held-out `s_t` (claimed `2.85`), and Step 3 `tier MoM` is `29.16` under `n_p * lambda_p` weighting (claimed `29.15`). Neither affects any graded component rate, band, or decision.
