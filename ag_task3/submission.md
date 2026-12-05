## Final Recommendation

For the Winter 2027 respiratory surveillance cycle under Standard OSPH-SURV-2027 (as of 2027-02-01), the Otago & Southland Public Health Directorate projects a **Population-Weighted Regional Peak Incident Respiratory Rate of 84.08 cases per 100k** (honest estimation band 81.88 to 85.28 per 100k), representing **261.5 total weekly community cases** (honest band 254.7 to 265.2) across the 7 regional catchments (311.0 thousand residents). The regional peak combines **40.97 per 100k** in reconstructed symptomatic clinical incidence, **26.96 per 100k** in deconvolved subclinical wastewater shedding incidence, and **16.15 per 100k** in calibrated unreported community serology incidence.

Assigned Winter 2027 catchment intervention tiers under Standard OSPH-SURV-2027 Section 4.1:

- **Outbreak Alert (>= 95.0 per 100k, 3 catchments):** CLUT-05 (108.52 per 100k, band 106.29 to 109.76), FIOR-07 (107.86 per 100k, band 104.44 to 110.89), QUEE-03 (107.62 per 100k, band 104.27 to 109.69) (Outbreak Alert Group Mean: **108.00 per 100k**, honest band 105.16 to 109.82; Outbreak Alert Group Weekly Cases: **88.4 cases per week**, honest band 86.1 to 89.9).
- **Elevated Watch (60.0 to < 95.0 per 100k, 3 catchments):** INVE-02 (79.82 per 100k, band 77.52 to 81.39), DUNE-01 (76.93 per 100k, band 74.64 to 78.42), OAMA-04 (75.87 per 100k, band 72.88 to 78.19).
- **Baseline (< 60.0 per 100k, 1 catchment):** GORE-06 (42.00 per 100k, band 40.24 to 43.20).

This filing explicitly rejects three shortcut analyses that fail native-unit 2026 surveillance falsification checks (F1 to F3) by 6.20 times to 16.06 times:

1. **Direct face-value surveillance route (regional mean 59.79 per 100k, 185.9 weekly cases):** Reading raw clinic swab positivity, raw municipal wastewater RNA concentrations, and uncalibrated regional laboratory IgG cutoffs misclassifies five of seven catchments, dropping all three Outbreak Alert catchments below 95.0 (QUEE-03 72.66, FIOR-07 48.77, CLUT-05 41.11) and dropping INVE-02 and OAMA-04 into Baseline.
2. **Rigorous standard / pooled-adjustment route (regional mean 78.22 per 100k, 243.3 weekly cases):** Applying pooled-platform Rogan-Gladen swab inversion, linear flow-ratio wastewater scaling, and additive lab-mean serology offsets still drops every Outbreak Alert catchment into Elevated Watch (QUEE-03 90.07, FIOR-07 87.22, CLUT-05 73.91).
3. **Uniform worst-case over-correction route (regional mean 148.51 per 100k, 461.9 weekly cases):** Applying lowest rapid-antigen sensitivity, extreme storm-water dilution, and compressed alpine serology scale across all catchments erroneously pushes Elevated Watch catchments DUNE-01 (156.53), INVE-02 (137.60), and OAMA-04 (111.82) into Outbreak Alert.

## Supplementary Questions

1. **Catchment-Level Peak Winter 2027 True Incident Respiratory Rates, Honest Estimation Bands, and Intervention Tiers:** What is each catchment's three-stream incidence decomposition (`Clinical`, `Wastewater`, `Serology`, total `Peak Winter 2027 Rate`), uncertainty range, weekly case volume, and intervention tier under Standard OSPH-SURV-2027?

| Catchment ID | Territory | Pop (k) | Clinical (per 100k) | Wastewater (per 100k) | Serology (per 100k) | Peak Winter 2027 Rate (per 100k) | Honest Band (per 100k) | Weekly Cases | Intervention Tier |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| CLUT-05 | Clutha & Balclutha Valley | 19.0 | 19.29 | 21.65 | 67.58 | 108.52 | 106.29 to 109.76 | 20.6 | Outbreak Alert |
| FIOR-07 | Fiordland & Western Southland | 11.0 | 23.67 | 72.94 | 11.24 | 107.86 | 104.44 to 110.89 | 11.9 | Outbreak Alert |
| QUEE-03 | Queenstown-Lakes & Wakatipu | 52.0 | 78.84 | 19.70 | 9.08 | 107.62 | 104.27 to 109.69 | 56.0 | Outbreak Alert |
| INVE-02 | Invercargill & Bluff Basin | 58.0 | 39.20 | 27.18 | 13.44 | 79.82 | 77.52 to 81.39 | 46.3 | Elevated Watch |
| DUNE-01 | Dunedin Metropolitan & Peninsula | 134.0 | 35.55 | 28.08 | 13.30 | 76.93 | 74.64 to 78.42 | 103.1 | Elevated Watch |
| OAMA-04 | Waitaki & Oamaru Coastal | 24.0 | 32.26 | 25.46 | 18.16 | 75.87 | 72.88 to 78.19 | 18.2 | Elevated Watch |
| GORE-06 | Gore & Eastern Southland | 13.0 | 15.64 | 15.28 | 11.08 | 42.00 | 40.24 to 43.20 | 5.5 | Baseline |

2. **Regional Network Surveillance Totals and Outbreak Alert Cohort Burden:** What are the combined regional surveillance metrics across Otago and Southland for Winter 2027?
   - **Population-Weighted Regional Mean Incidence:** 84.08 per 100k (honest band 81.88 to 85.28 per 100k).
   - **Outbreak Alert Group Mean Incidence (CLUT-05, FIOR-07, QUEE-03):** 108.00 per 100k (honest band 105.16 to 109.82 per 100k).
   - **Outbreak Alert Group Weekly Community Cases (CLUT-05, FIOR-07, QUEE-03):** 88.4 cases per week (honest band 86.1 to 89.9).
   - **Total Regional Weekly Community Cases:** 261.5 cases per week (honest band 254.7 to 265.2).

3. **Native-Unit 2026 Surveillance Falsification Diagnostics and Cross-Specification Stability:** How do the three blind epidemiological models validate on 2026 diagnostic concordance, wet-weather wastewater dilution, and high-titer transfer aliquots relative to rival routes, and does the seven-catchment tier assignment hold across honest variants and +/-15% parameter perturbations?
   - **F1 (Tripartite paired-swab 8-cell joint concordance RMSE):** Validated Hui-Walter latent-class EM achieves **0.350 pp** vs direct raw positivity (9.012 pp), pooled-platform rigorous (3.948 pp), nominal-sensitivity cutoff (5.536 pp), and uniform low-sensitivity over-correction (5.451 pp).
   - **F2 (Wet-weather daily wastewater log-concentration consistency RMSE):** Validated nonlinear inflow dilution plus 11-day shedding deconvolution achieves **3.699%** vs direct raw RNA (31.569%), linear flow-ratio rigorous (9.686%), dry-day cutoff (22.831%), and extreme dilution over-correction (30.809%).
   - **F3 (High-titer inter-laboratory transfer-aliquot calibration RMSE):** Validated per-lab affine calibration achieves **3.747 IU/mL x 100** vs direct uncalibrated IgG (37.534), additive lab-mean offset rigorous (17.591), pooled-slope cutoff (39.290), and uniform alpine-scale over-correction (90.916).
   - **Composite Falsification Index & Forcing:** Validated composite = **1.00 times** vs rigorous (6.20 times), cutoff (10.82 times), direct (14.77 times), and over-correction (16.06 times). All 25 estimand-faithful blind variants and all 6 independent +/-15% parameter perturbations preserve the exact seven-catchment intervention tier classification.

## Critical Components

1. **Regional Population-Weighted Clinical Incidence (C1):** **40.97 cases per 100k** (honest band 39.45 to 41.40 per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S1_Clinical_LatentClass`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping platform-specific Hui-Walter EM alone shifts C1 to 42.46 per 100k and drops QUEE-03 from Outbreak Alert (107.62) to Elevated Watch (89.87).
2. **Regional Population-Weighted Subclinical Wastewater Incidence (C2):** **26.96 cases per 100k** (honest band 26.51 to 27.58 per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S2_Wastewater_Deconv`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping nonlinear storm-inflow dilution and shedding deconvolution alone lowers C2 to 23.73 per 100k and drops FIOR-07 from Outbreak Alert (107.86) to Elevated Watch (86.65).
3. **Regional Population-Weighted Unreported Serology Incidence (C3):** **16.15 cases per 100k** (honest band 15.92 to 16.30 per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S3_Serology_Aliquots`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping per-laboratory affine transfer-aliquot calibration alone lowers C3 to 12.03 per 100k and drops CLUT-05 from Outbreak Alert (108.52) to Elevated Watch (71.39).

## Step-by-Step

### Step 1: Multi-Stream Surveillance Archive Conformance (R1)
1. **Crosswalk & Preliminary Batch Filtering:** Map legacy District Health Board catchment identifiers (`OT-01` through `SL-07`) to canonical codes via `catchment_code_crosswalk.csv` across 9,839 April-May early-season FINAL clinical swab records, parse both NZ `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings across the 180 days of the 2026 season, and filter `clinical_swab_register_2026.csv` and `serology_dbs_survey_2026.csv` to `record_status = FINAL` (excluding 1,331 superseded clinical `INTERIM` rows and 567 superseded serology `INTERIM` rows to leave exactly 29,400 FINAL clinical swabs and 12,600 FINAL DBS serology specimens). Reconcile monthly FINAL clinic totals against `clinic_testing_summary_2026.csv`.
2. **Wastewater Unit Normalization & Reference Tables:** Parse all 1,260 catchment-day rows in `wastewater_daily_surveillance_2026.csv`, dividing the 360 regional `copies/L` rows by 1,000 to place every plant on the Standard Section 2.2 `copies/mL` scale. Load all 4,500 paired specimens from `tripartite_paired_swabs_2026.csv`, all 108 transfer-aliquot readings (36 reference panels across 3 labs) from `interlab_transfer_aliquots_2026.csv`, and catchment populations and 2027 outlook factors from `winter_surveillance_outlook_2027.xlsx`. Exclude non-surveillance files (`hospital_bed_occupancy_2026.xlsx`, `ambulance_response_times_2026.csv`, `immunization_clinic_schedule_2026.pdf`).

### Step 2: Blind Tripartite Latent-Class Swab Reconstruction (R2 / S1 -> C1)
1. **Why Raw Positivity and Pooled Rogan-Gladen Fail:** Clinic swabs originate from three diagnostic platforms with sharply different sensitivity and specificity, and rapid-antigen deployment varies strongly by catchment (highest in QUEE-03). Treating raw positivity at face value (`F1 = 9.012 pp`) or fitting one pooled platform sensitivity across all three assays (`F1 = 3.948 pp`, 11.3 times worse than validated) severely understates rapid-antigen-heavy QUEE-03 (89.87 vs 107.62).
2. **Hui-Walter EM & Platform-Aware Catchment Inversion:** Fit blind three-test latent-class EM across the three prevalence strata in `tripartite_paired_swabs_2026.csv`, recovering platform sensitivities `LAB_FAST_AG = 0.394`, `LAB_MULTIPLEX = 0.785`, `LAB_SENTINEL = 0.914` and specificities `0.932`, `0.985`, `0.998` (`F1 = 0.350 pp`). Invert each catchment's platform-stratified swab register by Binomial MLE and scale by 2027 swab rates, yielding population-weighted **C1 = 40.97 per 100k** (QUEE-03 clinical 78.84, DUNE-01 35.55, INVE-02 39.20).

### Step 3: Nonlinear Storm-Water Dilution & Shedding Deconvolution (R3 / S2 -> C2)
1. **Why Raw RNA and Linear Flow Scaling Fail:** Rainfall pipe infiltration dilutes viral RNA nonlinearly (`Q_obs / Q_dry` exponent > 1) while infected residents shed viral RNA over an 11-day biological tail. Raw concentrations (`F2 = 31.569%`) and linear flow-ratio adjustment (`F2 = 9.686%`, 2.6 times worse than validated) suppress wet alpine catchment FIOR-07 (86.65 vs 107.86).
2. **Joint Inflow-Exponent Estimation & Tikhonov Deconvolution:** Estimate storm-water dilution exponent `gamma_dil = 1.420` from within-week dry-vs-wet log-concentration innovations and jointly recover the asymmetric biological shedding kernel (`mu = 2.228`, `decay = 0.343`), deconvolving daily incident shedding via second-difference regularized least squares (`F2 = 3.699%`). Averaging each catchment's top 14 incident shedding days times `ww_winter_mult_2027` yields population-weighted **C2 = 26.96 per 100k** (FIOR-07 wastewater 72.94 per 100k).

### Step 4: Affine Inter-Laboratory Transfer-Aliquot Serology Calibration (R4 / S3 -> C3)
1. **Why Raw Cutoffs and Additive Lab Offsets Fail:** Regional DBS laboratories exhibit both additive offset and strong multiplicative slope compression relative to the National Reference Standard (especially `LAB_ALPINE`). Evaluating raw optical densities at 1.65 IU/mL (`F3 = 37.534`) or subtracting only each lab's mean aliquot bias (`F3 = 17.591`, 4.7 times worse than validated) collapses high-titer sensitivity and drops CLUT-05 to 71.39.
2. **Per-Lab Affine Calibration & Seropositivity Inversion:** Fit `y_lab = a_L + b_L * x_ref` per regional lab on `interlab_transfer_aliquots_2026.csv`, recovering `LAB_NORTH (a=0.069, b=1.077)`, `LAB_SOUTH (a=0.119, b=0.780)`, and `LAB_ALPINE (a=0.146, b=0.543)` (`F3 = 3.747 IU/mL x 100`). Inverting all 12,600 FINAL community specimens onto the reference scale above 1.65 IU/mL and multiplying by `sero_scale_2027` yields population-weighted **C3 = 16.15 per 100k** (CLUT-05 serology 67.58 per 100k).

### Step 5: Incidence Synthesis, Validation, and Why No Rival Call Survives (R5-R8)
Summing all three reconstructed streams under Standard Section 2.0 yields **Regional Mean Incidence 84.08 per 100k** and **261.5 weekly community cases**, placing CLUT-05 (108.52), FIOR-07 (107.86), and QUEE-03 (107.62) firmly into Outbreak Alert, INVE-02 (79.82), DUNE-01 (76.93), and OAMA-04 (75.87) into Elevated Watch, and GORE-06 (42.00) into Baseline. Every catchment stands at least 12.62 cases per 100k away from its nearest threshold (60.0 or 95.0), all 25 estimand-faithful blind variants and all 6 +/-15% parameter perturbations file the identical tier set, and every shortcut or over-correction fails 2026 native-unit falsification checks by 6.20 times to 16.06 times.
