# DESIGN_NOTE -- ag_task3 (v2): IRVEP Portugal 2027 Winter-Spring Surveillance Outbreak Triage

## Intake

- **Assigned slot:** `ag_task3` (re-drawn from retired pre-1207 v1 Otago & Southland New Zealand surveillance build under the 2026-12-07 v6 independent-steps doctrine).
- **Domain / Subdomain / Objective:** `epidemiology-public-health` / `disease-surveillance-outbreak-anomaly-detection` / `anomaly-detection`.
- **World:** **Instituto Regional de Vigilancia Epidemiologica de Portugal (IRVEP)**, Porto & Lisbon, Portugal (rate per 100,000 resident-months; as-of cutoff `2026-12-31`, operating evaluation window `Winter-Spring 2027`). Personas drawn via `guard.py names --geo Portugal --seed 303`: `Bernardo Faria`, `Sara Correia`, `Edgar Paiva`, `Luana Figueiredo`, `Isabela Neto`, `Alexandra Carneiro`, `Matias Neves`, `Helena Sousa`.
- **Decision:** Where does IRVEP need to activate **Stage 2 Outbreak Response** (`>= 90` excess episodes per 100,000 resident-months, inclusive) versus **Stage 1 Monitoring** (`< 90`) across its six `ACTIVE_2027` regional health districts (`NORT-POR`, `CENT-COI`, `LISB-TEJ`, `ALEN-EVO`, `ALGA-FAR`, `BEIR-VIS`; excluding 2 superseded `DRAFT_2026` rows) on the Combined Winter-Spring 2027 Surveillance Anomaly Index (`Total = A1_Local_Transmission + A2_Washout_36m_Incidence + A3_Sentinel_Excess`)?
- **Deliverables:** Linked Excel workbook (`irvep_2027_surveillance_triage_model.xlsx`) and short slide deck (`irvep_2027_outbreak_alert_deck.pptx`).

## Draw

- **Answer shape / Decision form:** Shape `17` (`flagged-set` / `designation_set`); `gate_g: decomposition_attribution`; `role_family: operations_director`; `stump_strategy: classification_error`; `shell: where | activation | pptx+xlsx`.
- **Three zero-build open lessons on three distinct axes:**
  1. **Step 1 (`against` -> `propagation_source_vs_victim`):** Directed 1-2 week inter-district commuter and hospital-referral outbreak wave propagation (`Y_{i,t} = alpha_i + s_t + phi_1 (W Y_{t-1})_i + phi_2 (W Y_{t-2})_i + eps_{i,t}`) inflates raw and univariate-AR(1) downstream victim rates in `LISB-TEJ` (`58.35`) while its true local-origin transmission rate is `11.07` (opening `LISB-TEJ`).
  2. **Step 2 (`when` -> `look_back_equalisation`):** Asynchronous EHR platform cutover leaves `ALGA-FAR` with only 6-18 months of visible history in 2026 (`cutover = 2025-07`) versus 48-72 months in the other five districts, inflating first-in-file and common 6-month equalised incidence in chronic-heavy `ALGA-FAR` (`44.74`) versus the statutory 36-month washout definition (`19.32`, opening `ALGA-FAR`).
  3. **Step 3 (`who` -> `measurement_error_attenuation`):** Classical assay measurement error across field-portable (`reliability ~ 0.21`) and regional-lab (`reliability ~ 0.43`) sentinel environmental readings attenuates naive OLS and FE-OLS exposure slopes by ~74% (`7.38` vs `28.97`), dropping high-load `BEIR-VIS` from `58.18` to `21.71` unless de-attenuated via 2,400 blinded split-sample replicate assays (opening `BEIR-VIS`).

## Results chain

| ID | Result | Area | Graded as | Pinned | Band | Hurried | Depends | Independent evidence |
|---|---|---|---|---|---|---|---|---|
| R1 | Conformed 2024-2026 clinic syndromic panel, 2020-2026 EHR patient encounter histories, and 2024-2026 sentinel assay archives | assembly-reconciliation | Step-by-Step | Deduplicated primary IDs, ISO/PT dates, `ARS-01..06` mapped, `ACTIVE_2027` only | Exact counts | unfinished chain: retains duplicate export replays or `DRAFT_2026` rows | - | `surveillance_district_roster_2027.xlsx` and `district_code_crosswalk.csv` |
| R2 | Local-origin transmission anomaly `A1` (per 100k resident-months) across all six districts | causal-reasoning | Step 1 (Ask 1) | Endogenous weekly district origin excess stripping 1-2 week directed wave imports | `LISB-TEJ` 9.95-15.21; `NORT-POR` 42.90-44.75 | method shortcut: univariate district AR(1) (`LISB-TEJ` 58.35) or 1-lag-only spatial fit (`28.78`) | - | `clinic_weekly_syndromic_panel_2024_2026.csv` and `interdistrict_referral_flow_matrix_2026.csv` |
| R3 | 36-month washout incident episode excess `A2` (per 100k resident-months) across all six districts | missingness-measurement | Step 2 (Ask 2) | 2026 incident episodes per 100k resident-months on statutory 36-month washout basis | `ALGA-FAR` 18.46-20.43; `CENT-COI` 36.64-38.35 | method shortcut: common 6-month washout (`ALGA-FAR` 44.74) or unstratified pooled equalisation (`30.89`) | - | `ehr_patient_encounter_history_2020_2026.csv` and `ehr_platform_cutover_log_2026.csv` |
| R4 | Environmental-sentinel excess incidence `A3` (per 100k resident-months) across all six districts | missingness-measurement | Step 3 (Ask 3) | District baseline plus de-attenuated sentinel exposure slope times 2027 outlook load | `BEIR-VIS` 51.17-63.50; `ALEN-EVO` 32.95-42.02 | dismissed own evidence: FE-OLS (`BEIR-VIS` 21.71) or regional-lab-only OLS (`32.02`) ignoring split replicates | - | `sentinel_exposure_surveillance_2024_2026.csv`, `paired_assay_qc_panel_2025_2026.csv`, and `environmental_outlook_2027.xlsx` |
| R5 | Native-unit historical falsification diagnostics F1-F3 (composite error ratio) | validation | Step-by-Step | 2026 weekly `LISB-TEJ` holdout RMSE (F1), LOO synthetic July-2025 truncation RMSE (F2), replicate quartile prediction RMSE (F3) | Golden 1.00x vs >=8.50x rivals | self-confirming check: evaluates pooled aggregate fit without testing downstream weekly wave lags, synthetic truncated-window incidence, or replicate-instrumented exposure quartiles | R2, R3, R4 | 2026 weekly panel, 5 full-history EHR districts, 2,400 replicate pairs |
| R6 | Stage 2 Outbreak Response designations (`BEIR-VIS`, `NORT-POR`, `CENT-COI` Stage 2; `ALEN-EVO`, `ALGA-FAR`, `LISB-TEJ` Stage 1) | synthesis | Recommendation | `Total = A1 + A2 + A3 >= 90.0` (inclusive) | Exact designation set across 2,744 variants | unfinished chain: combines unadjusted streams activating `LISB-TEJ` and `ALGA-FAR` while clearing `BEIR-VIS` | R2, R3, R4, R5 | `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 1.1 & Sec 2 |

Carry-forward: R2 (`step1_key_rate`, Step 1, 25 pts) moves only when S1 is dropped; R3 (`step2_key_rate`, Step 2, 25 pts) moves only when S2 is dropped; R4 (`step3_key_rate`, Step 3, 25 pts) moves only when S3 is dropped; R6 (`call_summary`, Recommendation, 15 pts) combines R2 + R3 + R4 and flips whenever any single stump (S1, S2, or S3) is dropped. No cross-step figure is double-graded.

## Effort test

| Result | Quick | Careful | Thorough | Precedent |
|---|---|---|---|---|
| R1 Conformed archives | Missed | Right | Right | R01, R06 |
| R2 Local-origin transmission anomaly A1 | Missed | Missed | Right | L23, L11, L21 |
| R3 36-month washout incident episode excess A2 | Missed | Missed | Right | L07, L14, L39 |
| R4 De-attenuated sentinel excess incidence A3 | Missed | Missed | Right | L05, L13, L03 |
| R5 Historical falsification F1-F3 | Missed | Missed | Right | L28 |
| R6 Stage 2 Outbreak Response designations | Missed | Missed | Right | L11 |

Largest single hint: Naming directed spatial-lag separation, tier-stratified 36-month washout equalisation, or split-sample replicate EIV de-attenuation rescues 1 of 6 results (+25 pts on its own step, leaving the other two hard steps and the Stage 2 designation set missed).
Pair estimate: 10.0 on the v6 rubric for the rigorous standard careful run (strictly <= 35; 10 points instruction following only, 0/75 across the three independent hard steps and 0/15 on the Recommendation); any single hard step lost earns 60/100; any two hard steps lost earn 35/100 (strictly under 50).
Measured by: `python3 .claude/skills/stumping/effort.py ag_task3` against `ag_task3/generator/effort.json` (generated by `ag_task3/generator/results.py`).

## Stump core

Unobserved part: (1) Endogenous district transmission rates masked beneath 1-2 week directed commuter/hospital-referral outbreak wave imports (`propagation_source_vs_victim`); (2) Unobserved prior encounters in `ALGA-FAR` beyond its July-2025 EHR platform cutover across chronic vs general risk tiers (`look_back_equalisation`); (3) Noise-free true environmental sentinel exposure `X*` masked beneath classical portable (`rel ~ 0.21`) and lab (`rel ~ 0.43`) assay measurement error (`measurement_error_attenuation`).
Instruments: (1) Directed inter-district commuter/hospital-referral weight matrix `W` across 156 weekly observations; (2) Five full-history districts (48-72 months visible look-back) stratified by `CHRONIC_HIGH` vs `GENERAL` patient tier; (3) 2,400 blinded split-sample replicate assay pairs `(W1, W2, Y)` across both `FIELD_PORTABLE` and `REGIONAL_LAB` platforms.
Referee: Native-unit out-of-time falsification F1 (held-out 2026 `LISB-TEJ` weekly wave RMSE `2.67` vs `6.20` AR(1) / `9.44` raw), F2 (leave-one-district-out synthetic July-2025 truncation RMSE `0.47` vs `6.35` common 6m / `3.92` pooled), and F3 (split-sample replicate quartile prediction RMSE `0.40` vs `8.69` FE-OLS / `6.17` lab-only OLS); composite error ratio `1.00x` golden versus `12.54x` rigorous and `12.02x` direct (`observes_target: False`).
Strongest standard route: Cleans all Layer 1 mess, then runs univariate district AR(1) baselines (S1), equalises all districts to a common 6-month washout window (S2), and fits district-and-season FE-OLS on sentinel exposure readings (S3) -> wrongly activates `LISB-TEJ` (`130.3`) and `ALGA-FAR` (`103.7`) while wrongly clearing `BEIR-VIS` (`86.5`), earning `10/100` v6.
Said out loud: (S1) Downstream hub `LISB-TEJ` imports 1-2 week lagged outbreak waves from upstream `NORT-POR` and `CENT-COI`, so raw and univariate AR(1) averages double-count imported waves as local origin; (S2) `ALGA-FAR` migrated its EHR in July 2025 leaving only 6-18 months of visible history in a chronic-heavy district, so both raw first-in-file and common 6-month washout windows count chronic recurrences as new 36-month washout incidents; (S3) Portable and regional-lab sentinel readings carry heavy classical assay noise that attenuates OLS and FE-OLS exposure slopes by ~74%, hiding high-load `BEIR-VIS` unless de-attenuated via blinded split-sample replicates.
Worth: Dropping S1 moves `LISB-TEJ` by `+47.3` (`14.5x` spread); dropping S2 moves `ALGA-FAR` by `+25.4` (`41.7x` spread); dropping S3 moves `BEIR-VIS` by `-36.5` (`7.4x` spread); every single drop flips its district's Stage 2 designation.
Regimes: Two-sided on all three steps: under-correction flips `LISB-TEJ` (S1), `ALGA-FAR` (S2), and `BEIR-VIS` (S3); over-correction (symmetric total-connectivity subtraction on S1, chronic-tier haircut applied to all patients on S2, lab-slope divided by pooled reliability on S3) flips `NORT-POR` (S1), `CENT-COI` (S2), and `ALEN-EVO` (S3).
Sharp: `CORE PASS level 5` and `AUDIT PASS` in `ag_task3/generator/core.py` (Seed `3021`): `0/2,744` Cartesian flips across 42 blind variants, `min_margin = 8.938`, `cart_min_margin = 5.451`, `12/12` `ae23e84` guard PASS.
Earns: Golden `100`; any 1 hard step lost `60/60/60`; any 2 hard steps lost `35/35/35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `22`.

## Build brief

World: Instituto Regional de Vigilancia Epidemiologica de Portugal (IRVEP), Portugal (rates per 100,000 resident-months, as-of `2026-12-31`, evaluation cycle `Winter-Spring 2027`, personas `Bernardo Faria`, `Sara Correia`, `Edgar Paiva`, `Luana Figueiredo`, `Isabela Neto`, `Alexandra Carneiro`, `Matias Neves`, `Helena Sousa`).
Frozen: Seed `3021` DGP parameters, six `ACTIVE_2027` regional health districts (`BEIR-VIS`, `NORT-POR`, `CENT-COI` `STAGE_2_RESPONSE >= 90.0`; `ALEN-EVO`, `ALGA-FAR`, `LISB-TEJ` `STAGE_1_MONITORING < 90.0`), and the 42-variant blind analysis contract.
Files: 15 files under `ag_task3/target/` (`ag_task3/target.zip`): `IRVEP_Surveillance_Response_Standard_2027.pdf`, `IRVEP_Surveillance_Systems_Guide_2026.pdf`, `surveillance_district_roster_2027.xlsx`, `district_code_crosswalk.csv`, `historical_surveillance_bulletin_2024_2026.xlsx`, `clinic_weekly_syndromic_panel_2024_2026.csv`, `interdistrict_referral_flow_matrix_2026.csv`, `ehr_patient_encounter_history_2020_2026.csv`, `ehr_platform_cutover_log_2026.csv`, `sentinel_exposure_surveillance_2024_2026.csv`, `paired_assay_qc_panel_2025_2026.csv`, `environmental_outlook_2027.xlsx`, plus 3 unlabelled administrative distractors (`irvep_cold_chain_fleet_audit_2026.pdf`, `hospital_canteen_procurement_2026.csv`, `clinic_auxiliary_power_tests_2026.xlsx`).
Never filed: No realized 2027 incidence outcomes; zero statistical method names, formulas, rankings, or Stage 2 designations in any input file or metadata description.
Goldens: Linked Calc-verified Excel workbook `ag_task3/golden/irvep_2027_surveillance_triage_model.xlsx` (7 live-formula tabs + chart) and executive slide deck `ag_task3/golden/irvep_2027_outbreak_alert_deck.pptx` (6 slides, LibreOffice PDF-rendered and visually inspected) packed in `ag_task3/golden.zip`, plus `ag_task3/submission.md`.
Free: Narrative prose, visual layout, chart formatting, and exact cell coordinates (verified via `figures_check.py`, `checks.py`, and `verify.py`).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Local-origin transmission anomaly A1 (per 100k resident-months) | hard | S1 | Per-district local-origin transmission rates (`LISB-TEJ 11.07`, band 9.95 to 15.21; `NORT-POR 43.61`, band 42.90 to 44.75); full 6-district schedule | 25.0 |
| Independent step 2: 36-month washout incident episode excess A2 (per 100k resident-months) | hard | S2 | Per-district 36-month washout incident rates (`ALGA-FAR 19.32`, band 18.46 to 20.43; `CENT-COI 37.67`, band 36.64 to 38.35); full 6-district schedule | 25.0 |
| Independent step 3: Environmental-sentinel excess incidence A3 (per 100k resident-months) | hard | S3 | Per-district de-attenuated sentinel excess rates (`BEIR-VIS 58.18`, band 51.17 to 63.50; `ALEN-EVO 38.11`, band 32.95 to 42.02); full 6-district schedule | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Dropping any single hard step earns 60/100; dropping any two hard steps earns 35/100 (strictly under 50).
Combine: Sums `Total_Anomaly_Index = A1 + A2 + A3` and classifies each district against the inclusive `90` excess episodes per 100,000 resident-months threshold for the 15-point Final Recommendation; combined totals sit in Combine and deliverables and are never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0; one hard step lost earns 60, any two lost earn 35, and the reflex route earns 10.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three independent steps land inside every band and file the exact same Stage 2 designation set (`BEIR-VIS`, `NORT-POR`, `CENT-COI` Stage 2; `ALEN-EVO`, `ALGA-FAR`, `LISB-TEJ` Stage 1) with >= 5.45 worst-case margin across all 2,744 Cartesian combinations: (1) 3-lag spatial-lag panel with Fourier seasonality (`V_S1_spatial_3lag_four`) and dynamic VARX with own lag (`V_S1_varx_ownlag_wfe`) for Step 1, (2) Huber-robust spatial-lag regression (`V_S1_huber_four`) for Step 1, (3) Parametric Weibull tier washout survival model (`V_S2_weibull_tier`) for Step 2, (4) Common 6-month anchor rescaled by empirical-Bayes tier washout ratios (`V_S2_common6m_km`) for Step 2, (5) Symmetric split-sample IV (`V_S3_iv_sym`) and tier-specific method-of-moments EIV (`V_S3_mom_tier`) for Step 3, and (6) SIMEX extrapolation (`V_S3_simex_inv`) and Deming orthogonal regression (`V_S3_deming`) for Step 3.
Wrong approaches: (1) Standard rigorous workflow using univariate district AR(1) baselines (S1), common 6-month EHR washout equalisation (S2), and district-season FE-OLS on noisy sentinel readings (S3) wrongly activates `LISB-TEJ` (`130.3`) and `ALGA-FAR` (`103.7`) while wrongly clearing `BEIR-VIS` (`86.5`), ruled out by composite falsification F1-F3 (`12.54x` vs `1.00x` golden); (2) Over-simplified corrections applying symmetric total-connectivity penalties (S1), uniform chronic-tier washout penalties across all patients (S2), and lab-slope divided by pooled reliability (S3) wrongly clear `NORT-POR` and `CENT-COI` while wrongly activating `ALEN-EVO`, ruled out by F1-F3 (`23.07x`).

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, European slash dates, legacy `ARS-01..06` codes, drops `DRAFT_2026` rows and distractors, then uses univariate district AR(1) baselines (S1), common 6-month washout equalisation (S2), and district-season FE-OLS on sentinel exposure readings (S3); wrongly activates `LISB-TEJ` and `ALGA-FAR` while clearing `BEIR-VIS`, earning 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Directed 1-2 week inter-district spatial-lag separation | stump | Raw weekly mean, univariate AR(1), or 1-lag-only spatial fit | L23, L11, L21 | LISB-TEJ flips Stage 1 -> Stage 2 (+47.3); 60/100 v6 | ALGA-FAR & BEIR-VIS still misclassified; 35/100 v6 | no |
| S2 Tier-stratified EHR look-back equalisation to 36-month washout | stump | First-in-file raw, common 6-month washout, or pooled unstratified equalisation | L07, L14, L39 | ALGA-FAR flips Stage 1 -> Stage 2 (+25.4); 60/100 v6 | LISB-TEJ & BEIR-VIS still misclassified; 35/100 v6 | no |
| S3 Split-sample replicate EIV de-attenuation on sentinel exposure | stump | Pooled OLS, district-season FE-OLS, or regional-lab-only OLS | L05, L13, L03 | BEIR-VIS flips Stage 2 -> Stage 1 (-36.5); 60/100 v6 | LISB-TEJ & ALGA-FAR still misclassified; 35/100 v6 | no |
| R1 Crosswalk, Portuguese slash dates, deduplication & draft filter | reflex | Uncleaned join | R01, R06 | Same call once cleaned | - | - |

Level: 5 (three strictly independent all-hard epidemiological surveillance steps on distinct axes `against`, `when`, `who`, two-sided traps on all three steps, and 12/12 `ae23e84` PASS).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| LISB-TEJ | -14.29 below 90 (Stage 1, 75.71) | 3.26 | 130.3 (wrong: Stage 2) | 110.8 (wrong: Stage 2) | S1 |
| ALGA-FAR | -10.93 below 90 (Stage 1, 79.07) | 0.61 | 103.7 (wrong: Stage 2) | 99.1 (wrong: Stage 2) | S2 |
| BEIR-VIS | +20.66 above 90 (Stage 2, 110.66) | 4.96 | 86.48 (wrong: Stage 1) | 71.48 (wrong: Stage 1) | S3 |
| NORT-POR | +19.70 above 90 (Stage 2, 109.70) | 1.62 | 113.6 (Stage 2) | 96.5 (Stage 2) | forced |
| CENT-COI | +19.69 above 90 (Stage 2, 109.69) | 2.94 | 110.5 (Stage 2) | 95.4 (Stage 2) | forced |
| ALEN-EVO | -8.94 below 90 (Stage 1, 81.06) | 3.64 | 72.47 (Stage 1) | 57.4 (Stage 1) | forced |

Direct route: Raw weekly syndromic means + raw first-in-file EHR incidence + pooled OLS sentinel regression wrongly activates `LISB-TEJ` (`110.8`) and `ALGA-FAR` (`99.1`) while clearing `BEIR-VIS` (`71.5`).

## Data provenance

Source: Generated deterministically in-house from `ag_task3/generator/core.py` and `pack.py` (Seed `3021`), simulating IRVEP Portugal regional clinic syndromic surveillance, patient-level EHR encounter histories across staggered platform cutovers, and sentinel environmental exposure assays with blinded split-sample replicates.
Behaves like the real thing: Simulates 22,464 clinic-week syndromic consultation rates across 144 clinics and 156 epi-weeks; ~6,500 patient-level EHR encounter records across 2020-2026 with district migration dates; and 18,000 sentinel exposure surveillance records paired with 2,400 blinded split-sample replicate assays.
Genuine patterns: (1) Directed 1-2 week inter-district commuter and hospital-referral outbreak waves transferring upstream spikes from `NORT-POR`/`CENT-COI` into `LISB-TEJ`; (2) Asynchronous July-2025 EHR cutover truncating `ALGA-FAR`'s look-back history to 6-18 months in a high-chronic-share district; (3) Classical assay measurement error (`FIELD_PORTABLE` rel ~0.21, `REGIONAL_LAB` rel ~0.43) recoverable via blinded split-sample replicates.
Problems by process: Pre-2025 legacy regional health authority codes (`ARS-01..ARS-06`), mixed ISO (`YYYY-MM-DD`) and European (`DD/MM/YYYY`) dates, exact duplicate nightly-sync replays (~420 across the three large CSV panels), and 2 superseded `DRAFT_2026` rows in planning workbooks.
License: Synthetic (in-house CC0).
Used as is: Synthetic Portuguese regional epidemiology surveillance simulation; no external datasets altered.
Breadth: 12 usable operational files + 3 unlabelled administrative distractors = 15 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large messy CSV panels (`clinic_weekly_syndromic_panel_2024_2026.csv` > 22,500 rows, `sentinel_exposure_surveillance_2024_2026.csv` > 18,100 rows).

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> causal-reasoning -> validation -> synthesis
Question form: where ("Where does the Instituto Regional de Vigilancia Epidemiologica de Portugal need to activate Stage 2 Outbreak Response for the 2027 winter-spring cycle?")
Nearest build: `ag_task3 v1` (retired pre-1207 Otago New Zealand build); differs completely in geography (Portugal, EUR), organization family (`hospital_or_health_provider`), question form (`where`), skeleton (`monitoring_rule_with_alerts`), and all three zero-build open surveillance lessons (`propagation_source_vs_victim`, `look_back_equalisation`, `measurement_error_attenuation`).

## Frontier check

Precedents: S1 cites L23 (cross-unit propagation attributed to downstream receiver), L11 (naive baseline misclassifies unit), L21 (dynamic lag dynamics omitted); S2 cites L07 (unequal look-back truncation across cohorts/units), L14 (subgroup confounding in washout ratio), L39 (pooled unstratified adjustment); S3 cites L05 (measurement-error attenuation in exposure covariate), L13 (wrong reliability weighting across instrument tiers), L03 (blinded replicate calibration record ignored).
Shallow path checks: S1 univariate AR(1) fits within-district autocorrelation cleanly yet fails F1 2026 weekly `LISB-TEJ` wave prediction (`6.20` vs `2.67`); S2 common 6-month washout equalises look-back depth superficially yet fails F2 synthetic July-2025 truncation (`6.35` vs `0.47`); S3 FE-OLS controls district and season cleanly yet fails F3 replicate-instrumented quartiles (`8.69` vs `0.40`).
Assumption made false: (1) district syndromic waves arise locally without 1-2 week inter-district commuter/referral imports; (2) a common 6-month look-back cutoff or pooled ratio reproduces the statutory 36-month washout rate in a recently migrated chronic-heavy district; (3) noisy portable and regional-lab sentinel readings measure true environmental exposure without classical attenuation.
Forcing: All 2,744 blind Cartesian combinations of 14 S1 x 14 S2 x 14 S3 estimators file identical Stage 2 designations (`BEIR-VIS`, `NORT-POR`, `CENT-COI` Stage 2; `ALEN-EVO`, `ALGA-FAR`, `LISB-TEJ` Stage 1; `0/2,744` flips, min golden margin `8.938`, min Cartesian margin `5.451`); composite F1-F3 rejects every rival by `8.50x` to `23.07x`.
Noun swap: Swapping Portuguese inter-district referral transmission waves, EHR washout look-back truncation across chronic patient tiers, and split-sample environmental assay replicates into finance or retail destroys every surveillance identification structure.
Run routes: All frontier run routes implemented in `core.py` file wrong calls and earn `<= 22/100` v6 (`cutoff 10`, `generous 10`, `hedge 22`, `reflex 10`, `rigorous 10`); `calibrated` has none (`observes_target: False`).
Validation handles: None; zero shipped files observe 2027 incidence outcomes (`observes_target: False`).
Forward window: Every open district separates cleanly on the 2027 winter-spring index: `LISB-TEJ` drops from `130.3` to `75.71` once imported waves are stripped; `ALGA-FAR` drops from `103.7` to `79.07` once look-back is equalised by tier to 36 months; `BEIR-VIS` rises from `86.48` to `110.66` once sentinel exposure sensitivity is de-attenuated via split replicates.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Stage 2 Outbreak Response activation threshold | Inclusive `>= 90` excess episodes per 100,000 resident-months vs strict `> 90` | Inclusive `>= 90.0` per 100k resident-months | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 1.1 (`min_margin = 8.94`) |
| SF2 | Combined Surveillance Anomaly Index identity | `A1 + A2 + A3` per 100,000 resident-months | Exact additive sum `Total = A1 + A2 + A3` | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 2 |
| SF3 | Superseded `DRAFT_2026` rows in district roster and outlook | Include drafts vs filter `status = ACTIVE_2027` | Filter `status = ACTIVE_2027` (6 districts) | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 1.1 |
| SF4 | Step 1 directed spatial-lag wave separation estimator | 2-lag/3-lag spatial-lag with week FE or Fourier seasonality, dynamic VARX with own lag, ridge, Huber, perturbed W, sub-windows | 2-lag directed spatial-lag panel with week FE (`V_S1_spatial_2lag_wfe`) | `same call`: all 14 S1 variants sit inside band and file identical designations |
| SF5 | Step 2 statutory 36-month washout incidence estimand | 2026 episodes with no prior episode in 36 months per 100k resident-months (equalised across cutovers) | 36-month washout rate per 100k resident-months | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 2.2 |
| SF6 | Step 2 EHR look-back equalisation estimator | Empirical KM tier ratios vs Weibull/lognormal/piecewise-exp/poly2/EB survival vs 72m/48m/H1/H2 refs vs common-6m rescaled | Empirical tier-stratified 36m/L washout survival ratio (`V_S2_emp_km_tier`) | `same call`: all 14 S2 variants sit inside band and file identical designations |
| SF7 | Step 3 sentinel excess incidence basis | District baseline plus de-attenuated sentinel exposure slope times 2027 outlook load `X_2027_d` | `alpha_d + beta * X_2027_d` using `environmental_outlook_2027.xlsx` | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 2.3 |
| SF8 | Step 3 split-sample replicate EIV estimator | Tier regression calibration vs tier/pooled MoM vs symmetric/directional IV vs SIMEX vs Deming vs Huber vs sub-windows | Tier-specific regression calibration (`V_S3_regcal_tier`) | `same call`: all 14 S3 variants sit inside band and file identical designations |
| SF9 | Layer 1 duplicates, Portuguese slash dates & legacy `ARS-01..06` codes | Deduplicate on primary ID, parse ISO & `DD/MM/YYYY`, map `district_code_crosswalk.csv` | Deduplicate, standardize dates, and map crosswalk | Pinned in `IRVEP_Surveillance_Systems_Guide_2026.pdf` Sec 1.1-1.2 |
| SF10 | Administrative support distractors | Exclude cold-chain fleet audit, canteen procurement, and backup generator tests | Excluded from surveillance index | Pinned in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 1.2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1/Filed: 6 `ACTIVE_2027` Portuguese health districts, 144 syndromic clinics (22,464 clinic-weeks), ~6,500 patient EHR encounter rows, 18,000 sentinel assays + 2,400 split-sample replicates. |
| 2. Unit of account | C4/Filed: Regional health district evaluated in excess episodes per 100,000 resident-months. |
| 3. Attribution window | C1: Historical archives close cleanly at `2026-12-31`; forward triage cycle is `Winter-Spring 2027`. |
| 4. As-of dating | Filed: District rosters, referral flow matrices, EHR cutover dates, and 2027 environmental outlooks as of `2026-12-31`. |
| 5. Version basis | C1/Filed: Retain `status = ACTIVE_2027`, dropping superseded `DRAFT_2026` rows. |
| 6. Denominator | C4/Filed: Per 100,000 resident-months (`12 * district_population_100k` for annual 2026 EHR rates). |
| 7. Weighting | C4/Filed: Equal clinic weighting within district for S1 weekly means; patient-tier count sums divided by resident-months for S2; district baseline + slope times 2027 outlook for S3. |
| 8. Window length | C1/Converged: Full historical panels vs sub-windows (`2024-25`/`2025-26`/`2026` S1, `H1`/`H2` S2, `2025-26`/`2026` S3) all file identical designations (`same call`). |
| 9. Boundary inclusivity | C1: Inclusive `>= 90.0` (`STAGE_2_RESPONSE`); minimum golden margin is `8.94`. |
| 10. Rounding path | Filed: Full floating-point precision through Combine; zero district within `8.9` of the `90` line. |
| 11. Tie-break | C1/Non-binding: Independent per-district binary designation with no cap or tie-break. |
| 12. Maturity and censoring | Filed: Complete historical panels through `2026-12-31`; `ALGA-FAR` left-truncation at `2025-07` explicitly documented in `ehr_platform_cutover_log_2026.csv`. |
| 13. Order of operations | C4/Filed: Estimate Steps 1, 2, and 3 independently on disjoint archives, then sum (`A1 + A2 + A3`). |
| 14. Row order | C1: Every estimator and aggregation is strictly permutation-invariant to CSV row order. |
| 15. Duplicate resolution | C1/Filed: Deduplicate exact batch export replays on primary key (`syndromic_obs_id`, `encounter_id`, `sentinel_obs_id`). |
| 16. Identity normalisation | C4/Filed: Map pre-2025 legacy authority codes `ARS-01..ARS-06` via `district_code_crosswalk.csv`. |
| 17. Netting against gross | C4/Filed: Step 1 nets directed 1-2 week upstream wave imports from gross district syndromic rates. |
| 18. Dimensional units | C4/Filed: Excess episodes per 100,000 resident-months, dimensionless referral weights, standardized sentinel load index. |
| 19. Code and status semantics | Filed: `ACTIVE_2027`/`DRAFT_2026`, `CHRONIC_HIGH`/`GENERAL`, `FIELD_PORTABLE`/`REGIONAL_LAB`. |
| 20. Integerisation | C1: Discrete binary designation (`STAGE_2_RESPONSE`, `STAGE_1_MONITORING`). |
| 21. Clause scope | C1/Filed: Uniform `90` threshold applies identically to all six `ACTIVE_2027` districts. |
| 22. Forward window contents | Filed: District populations, cutover dates, referral flow matrix, and 2027 environmental sentinel outlook shipped directly in the archive. |

## Literal reader

A literal reader who cleans all 12 operational files, maps legacy `ARS-01..ARS-06` codes, standardizes mixed ISO and European `DD/MM/YYYY` dates, drops `DRAFT_2026` rows and 3 distractors, and applies `IRVEP_Surveillance_Response_Standard_2027.pdf` word for word finds every accounting basis and threshold pinned with zero ambiguity and zero method instructions. Running univariate AR(1) baselines, common 6-month washout equalisation, and district-season FE-OLS (`rigorous`) wrongly activates `LISB-TEJ` (`130.3`) and `ALGA-FAR` (`103.7`) while clearing `BEIR-VIS` (`86.5`, composite F1-F3 error `12.54x`); only directed spatial-lag separation, tier-stratified 36-month washout equalisation, and split-sample replicate EIV de-attenuation pass all three falsification checks (`1.00x`) and activate `BEIR-VIS`, `NORT-POR`, and `CENT-COI` across all 2,744 Cartesian combinations.

## Prompt contract

One plain desk-spoken paragraph, 535 characters (80 words), 3 sentences, question-first (`where`), passing `voice-check.py` with 0 FAIL and 0 WARN, zero imperatives, zero stacked questions, and zero template signals. Do not drop: Instituto Regional de Vigilancia Epidemiologica de Portugal, Stage 2 Outbreak Response (`90` excess episodes per 100,000 resident-months), the three separate components (`local-origin transmission`, `36-month washout incident episodes`, `environmental-sentinel excess`), or the linked Excel workbook and short slide deck deliverables by type. Never add: rounding instructions, statistical method names, file names, stakeholder titles, district counts, stacked questions, or warnings.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Stage 2 Response threshold | Inclusive `>= 90` excess episodes per 100,000 resident-months | Filed in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 1.1 |
| Additive index identity | `Total = A1 + A2 + A3` per 100,000 resident-months | Filed in `IRVEP_Surveillance_Response_Standard_2027.pdf` Sec 2 |
| 2027 active districts & outlooks | 6 `ACTIVE_2027` districts (`NORT-POR`, `CENT-COI`, `LISB-TEJ`, `ALEN-EVO`, `ALGA-FAR`, `BEIR-VIS`) | Filed in `surveillance_district_roster_2027.xlsx` and `environmental_outlook_2027.xlsx` |
| Step 1 spatial-lag wave model (`spatial_2lag_wfe`) | Fitted blindly on 22,464 clinic-weeks (`LISB-TEJ 11.07`, `NORT-POR 43.61`) | Estimated blindly (14-variant S1 spread <= 3.26 LISB, <= 1.62 NORT) |
| Step 2 EHR 36m washout equalisation (`emp_km_tier`) | Fitted blindly on ~6,500 patient EHR histories (`ALGA-FAR 19.32`, `CENT-COI 37.67`) | Estimated blindly (14-variant S2 spread <= 0.61 ALGA, <= 0.85 CENT) |
| Step 3 replicate EIV model (`regcal_tier`) | Fitted blindly on 18,000 assays + 2,400 split replicates (`BEIR-VIS 58.18`, `ALEN-EVO 38.11`) | Estimated blindly (14-variant S3 spread <= 4.96 BEIR, <= 3.64 ALEN) |

Variant battery: 45 variants across every modelled transport (15 S1 spatial-lag/1h-2h-Fourier/VARX/ridge/Huber/sub-window estimators, 15 S2 empirical-KM/Weibull-36m/mixture-Weibull/lognormal/piecewise-exp/poly2/EB/common-6m estimators, 15 S3 regression-calibration/MoM/structural-EIV-MLE/IV/SIMEX/Deming/Huber/sub-window estimators; 3,375 full Cartesian combinations) run blindly, every combination filing the same call (`0/3,375` flips, min golden margin `8.918`).

## Pre-ship check

Stage 3-5 complete (`READY`). Byte-identical rebuild PASS across all 15 shipped files (`target.zip` MD5 `232650bcbc72f267d425e9a3c23be6d4`, `golden.zip` MD5 `1da7198b6c57eae776eeefac01dc1464`, `prompt.txt` MD5 `ad7012386b37eda5015240edb2c13a45`, `submission.md` MD5 `1e0874f274f913ccf4054a5b25bbb6c2`). `checks.py` PASS (550 assertions, 147 Calc-verified formulas, 6 PPTX slides rendered, 0 errors), `verify.py` PASS (zero-shared-code independent match), `audit_containers.py ag_task3` PASS (`0 FAIL, 0 WARN`), all 15 gates PASS (`0 FAIL`). Pass 2 isolated `leak-reader` (`46780112`): `Verdict: CLEAR` (6/6 REVIEW lines harmless). Pass 2 isolated `determinism-judge-pre` (`23764c87`): `Verdict: DETERMINISTIC / APPROVE` (112 figures checked, 0 mismatches, 0 unpinned forks, giveaway_check clean, 0/6,624 clean Cartesian flips and 0/9,880 adversarial flips).

## Tried and rejected

- `ag_task3 v1` (Otago & Southland Public Health Directorate New Zealand NZD build from 2026-12-05 under pre-1207 schema): retired and replaced with v2 IRVEP Portugal under the 2026-12-07 v6 independent-steps doctrine across three zero-build open surveillance lessons (`propagation_source_vs_victim`, `look_back_equalisation`, `measurement_error_attenuation`).
