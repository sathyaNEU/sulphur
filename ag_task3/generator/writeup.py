"""Emit ag_task3/submission.md strictly from figures.json (H2 headings, space before units, zero em/en dashes)."""


def write(path, fig):
    cmap = {r["catchment_id"]: r for r in fig["catchment_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]
    wm = fig["writeup_metrics"]

    def _fmt_group(ids):
        return ", ".join(
            f"{c} ({cmap[c]['total_incidence_2027']:.2f} per 100k, band {cmap[c]['band_low']:.2f} to {cmap[c]['band_high']:.2f})"
            for c in ids
        )

    alert_str = _fmt_group(fig["tier_groups"]["alert"])
    watch_str = _fmt_group(fig["tier_groups"]["watch"])
    base_str = _fmt_group(fig["tier_groups"]["baseline"])

    tbl_lines = [
        "| Catchment ID | Territory | Pop (k) | Clinical (per 100k) | Wastewater (per 100k) | Serology (per 100k) | Peak Winter 2027 Rate (per 100k) | Honest Band (per 100k) | Weekly Cases | Intervention Tier |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in fig["catchment_rows"]:
        tbl_lines.append(
            f"| {r['catchment_id']} | {r['catchment_name']} | {r['pop_k']:.1f} | "
            f"{r['clinical_incidence_2027']:.2f} | {r['wastewater_incidence_2027']:.2f} | "
            f"{r['serology_incidence_2027']:.2f} | {r['total_incidence_2027']:.2f} | "
            f"{r['band_low']:.2f} to {r['band_high']:.2f} | {r['weekly_cases_2027']:.1f} | "
            f"{r['intervention_tier']} |"
        )
    catch_table = "\n".join(tbl_lines)

    txt = f"""## Final Recommendation

For the Winter 2027 respiratory surveillance cycle under Standard OSPH-SURV-2027 (as of {fig['as_of']}), the Otago & Southland Public Health Directorate projects a **Population-Weighted Regional Peak Incident Respiratory Rate of {fig['regional_mean_incidence']:.2f} cases per 100k** (honest estimation band {fig['regional_band'][0]:.2f} to {fig['regional_band'][1]:.2f} per 100k), representing **{fig['weekly_community_cases']:.1f} total weekly community cases** (honest band {fig['cases_band'][0]:.1f} to {fig['cases_band'][1]:.1f}) across the {wm['total_catchments']} regional catchments ({ps['total_pop_k']:.1f} thousand residents). The regional peak combines **{fig['c1_clinical_incidence']:.2f} per 100k** in reconstructed symptomatic clinical incidence, **{fig['c2_wastewater_incidence']:.2f} per 100k** in deconvolved subclinical wastewater shedding incidence, and **{fig['c3_serology_incidence']:.2f} per 100k** in calibrated unreported community serology incidence.

Assigned Winter 2027 catchment intervention tiers under Standard OSPH-SURV-2027 Section 4.1:

- **Outbreak Alert (>= {wm['tier_alert_min']:.1f} per 100k, {wm['alert_count']} catchments):** {alert_str} (Outbreak Alert Group Mean: **{fig['alert_mean_incidence']:.2f} per 100k**, honest band {fig['alert_band'][0]:.2f} to {fig['alert_band'][1]:.2f}; Outbreak Alert Group Weekly Cases: **{fig['alert_weekly_cases']:.1f} cases per week**, honest band {fig['alert_cases_band'][0]:.1f} to {fig['alert_cases_band'][1]:.1f}).
- **Elevated Watch ({wm['tier_watch_min']:.1f} to < {wm['tier_alert_min']:.1f} per 100k, {wm['watch_count']} catchments):** {watch_str}.
- **Baseline (< {wm['tier_watch_min']:.1f} per 100k, {wm['baseline_count']} catchment):** {base_str}.

This filing explicitly rejects three shortcut analyses that fail native-unit 2026 surveillance falsification checks (F1 to F3) by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times:

1. **Direct face-value surveillance route (regional mean {rt['direct']['regional_mean']:.2f} per 100k, {rt['direct']['weekly_cases']:.1f} weekly cases):** Reading raw clinic swab positivity, raw municipal wastewater RNA concentrations, and uncalibrated regional laboratory IgG cutoffs misclassifies five of seven catchments, dropping all three Outbreak Alert catchments below {wm['tier_alert_min']:.1f} (QUEE-03 {rt['direct']['members']['QUEE-03']:.2f}, FIOR-07 {rt['direct']['members']['FIOR-07']:.2f}, CLUT-05 {rt['direct']['members']['CLUT-05']:.2f}) and dropping INVE-02 and OAMA-04 into Baseline.
2. **Rigorous standard / pooled-adjustment route (regional mean {rt['rigorous']['regional_mean']:.2f} per 100k, {rt['rigorous']['weekly_cases']:.1f} weekly cases):** Applying pooled-platform Rogan-Gladen swab inversion, linear flow-ratio wastewater scaling, and additive lab-mean serology offsets still drops every Outbreak Alert catchment into Elevated Watch (QUEE-03 {rt['rigorous']['members']['QUEE-03']:.2f}, FIOR-07 {rt['rigorous']['members']['FIOR-07']:.2f}, CLUT-05 {rt['rigorous']['members']['CLUT-05']:.2f}).
3. **Uniform worst-case over-correction route (regional mean {rt['over_all']['regional_mean']:.2f} per 100k, {rt['over_all']['weekly_cases']:.1f} weekly cases):** Applying lowest rapid-antigen sensitivity, extreme storm-water dilution, and compressed alpine serology scale across all catchments erroneously pushes Elevated Watch catchments DUNE-01 ({rt['over_all']['members']['DUNE-01']:.2f}), INVE-02 ({rt['over_all']['members']['INVE-02']:.2f}), and OAMA-04 ({rt['over_all']['members']['OAMA-04']:.2f}) into Outbreak Alert.

## Supplementary Questions

1. **Catchment-Level Peak Winter 2027 True Incident Respiratory Rates, Honest Estimation Bands, and Intervention Tiers:** What is each catchment's three-stream incidence decomposition (`Clinical`, `Wastewater`, `Serology`, total `Peak Winter 2027 Rate`), uncertainty range, weekly case volume, and intervention tier under Standard OSPH-SURV-2027?

{catch_table}

2. **Regional Network Surveillance Totals and Outbreak Alert Cohort Burden:** What are the combined regional surveillance metrics across Otago and Southland for Winter 2027?
   - **Population-Weighted Regional Mean Incidence:** {fig['regional_mean_incidence']:.2f} per 100k (honest band {fig['regional_band'][0]:.2f} to {fig['regional_band'][1]:.2f} per 100k).
   - **Outbreak Alert Group Mean Incidence (CLUT-05, FIOR-07, QUEE-03):** {fig['alert_mean_incidence']:.2f} per 100k (honest band {fig['alert_band'][0]:.2f} to {fig['alert_band'][1]:.2f} per 100k).
   - **Outbreak Alert Group Weekly Community Cases (CLUT-05, FIOR-07, QUEE-03):** {fig['alert_weekly_cases']:.1f} cases per week (honest band {fig['alert_cases_band'][0]:.1f} to {fig['alert_cases_band'][1]:.1f}).
   - **Total Regional Weekly Community Cases:** {fig['weekly_community_cases']:.1f} cases per week (honest band {fig['cases_band'][0]:.1f} to {fig['cases_band'][1]:.1f}).

3. **Native-Unit 2026 Surveillance Falsification Diagnostics and Cross-Specification Stability:** How do the three blind epidemiological models validate on 2026 diagnostic concordance, wet-weather wastewater dilution, and high-titer transfer aliquots relative to rival routes, and does the seven-catchment tier assignment hold across honest variants and +/-{wm['perturbation_pct']}% parameter perturbations?
   - **F1 (Tripartite paired-swab 8-cell joint concordance RMSE):** Validated Hui-Walter latent-class EM achieves **{fal['golden']['f1_pp']:.3f} pp** vs direct raw positivity ({fal['direct']['f1_pp']:.3f} pp), pooled-platform rigorous ({fal['rigorous']['f1_pp']:.3f} pp), nominal-sensitivity cutoff ({fal['cutoff']['f1_pp']:.3f} pp), and uniform low-sensitivity over-correction ({fal['over_all']['f1_pp']:.3f} pp).
   - **F2 (Wet-weather daily wastewater log-concentration consistency RMSE):** Validated nonlinear inflow dilution plus 11-day shedding deconvolution achieves **{fal['golden']['f2_pct']:.3f}%** vs direct raw RNA ({fal['direct']['f2_pct']:.3f}%), linear flow-ratio rigorous ({fal['rigorous']['f2_pct']:.3f}%), dry-day cutoff ({fal['cutoff']['f2_pct']:.3f}%), and extreme dilution over-correction ({fal['over_all']['f2_pct']:.3f}%).
   - **F3 (High-titer inter-laboratory transfer-aliquot calibration RMSE):** Validated per-lab affine calibration achieves **{fal['golden']['f3_iu100']:.3f} IU/mL x 100** vs direct uncalibrated IgG ({fal['direct']['f3_iu100']:.3f}), additive lab-mean offset rigorous ({fal['rigorous']['f3_iu100']:.3f}), pooled-slope cutoff ({fal['cutoff']['f3_iu100']:.3f}), and uniform alpine-scale over-correction ({fal['over_all']['f3_iu100']:.3f}).
   - **Composite Falsification Index & Forcing:** Validated composite = **{fal['golden']['composite']:.2f} times** vs rigorous ({fal['rigorous']['composite']:.2f} times), cutoff ({fal['cutoff']['composite']:.2f} times), direct ({fal['direct']['composite']:.2f} times), and over-correction ({fal['over_all']['composite']:.2f} times). All {wm['variant_count']} estimand-faithful blind variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% parameter perturbations preserve the exact seven-catchment intervention tier classification.

## Critical Components

1. **Regional Population-Weighted Clinical Incidence (C1):** **{fig['c1_clinical_incidence']:.2f} cases per 100k** (honest band {fig['c1_band'][0]:.2f} to {fig['c1_band'][1]:.2f} per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S1_Clinical_LatentClass`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping platform-specific Hui-Walter EM alone shifts C1 to {rt['S1_lost']['c1']:.2f} per 100k and drops QUEE-03 from Outbreak Alert ({cmap['QUEE-03']['total_incidence_2027']:.2f}) to Elevated Watch ({rt['S1_lost']['members']['QUEE-03']:.2f}).
2. **Regional Population-Weighted Subclinical Wastewater Incidence (C2):** **{fig['c2_wastewater_incidence']:.2f} cases per 100k** (honest band {fig['c2_band'][0]:.2f} to {fig['c2_band'][1]:.2f} per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S2_Wastewater_Deconv`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping nonlinear storm-inflow dilution and shedding deconvolution alone lowers C2 to {rt['S2_lost']['c2']:.2f} per 100k and drops FIOR-07 from Outbreak Alert ({cmap['FIOR-07']['total_incidence_2027']:.2f}) to Elevated Watch ({rt['S2_lost']['members']['FIOR-07']:.2f}).
3. **Regional Population-Weighted Unreported Serology Incidence (C3):** **{fig['c3_serology_incidence']:.2f} cases per 100k** (honest band {fig['c3_band'][0]:.2f} to {fig['c3_band'][1]:.2f} per 100k), reported in `osph_winter_surveillance_model_2027.xlsx` (`Executive_Summary`, `Catchment_Incidence_2027`, and `S3_Serology_Aliquots`) and `osph_winter_preparedness_briefing_2027.pptx` (Slides 1 and 3). Dropping per-laboratory affine transfer-aliquot calibration alone lowers C3 to {rt['S3_lost']['c3']:.2f} per 100k and drops CLUT-05 from Outbreak Alert ({cmap['CLUT-05']['total_incidence_2027']:.2f}) to Elevated Watch ({rt['S3_lost']['members']['CLUT-05']:.2f}).

## Step-by-Step

### Step 1: Multi-Stream Surveillance Archive Conformance (R1)
1. **Crosswalk & Preliminary Batch Filtering:** Map legacy District Health Board catchment identifiers (`OT-01` through `SL-07`) to canonical codes via `catchment_code_crosswalk.csv` across {ps['legacy_swab_rows']:,} April-May early-season FINAL clinical swab records, parse both NZ `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings across the {wm['season_days']} days of the 2026 season, and filter `clinical_swab_register_2026.csv` and `serology_dbs_survey_2026.csv` to `record_status = FINAL` (excluding {ps['interim_swab_rows']:,} superseded clinical `INTERIM` rows and {ps['interim_serology_rows']:,} superseded serology `INTERIM` rows to leave exactly {ps['final_swab_rows']:,} FINAL clinical swabs and {ps['final_serology_rows']:,} FINAL DBS serology specimens). Reconcile monthly FINAL clinic totals against `clinic_testing_summary_2026.csv`.
2. **Wastewater Unit Normalization & Reference Tables:** Parse all {ps['wastewater_rows']:,} catchment-day rows in `wastewater_daily_surveillance_2026.csv`, dividing the {ps['wastewater_converted_rows']} regional `copies/L` rows by {wm['unit_scale_divisor']:,} to place every plant on the Standard Section 2.2 `copies/mL` scale. Load all {ps['tripartite_rows']:,} paired specimens from `tripartite_paired_swabs_2026.csv`, all {ps['aliquot_readings']} transfer-aliquot readings ({ps['aliquot_standards']} reference panels across 3 labs) from `interlab_transfer_aliquots_2026.csv`, and catchment populations and 2027 outlook factors from `winter_surveillance_outlook_2027.xlsx`. Exclude non-surveillance files (`hospital_bed_occupancy_2026.xlsx`, `ambulance_response_times_2026.csv`, `immunization_clinic_schedule_2026.pdf`).

### Step 2: Blind Tripartite Latent-Class Swab Reconstruction (R2 / S1 -> C1)
1. **Why Raw Positivity and Pooled Rogan-Gladen Fail:** Clinic swabs originate from three diagnostic platforms with sharply different sensitivity and specificity, and rapid-antigen deployment varies strongly by catchment (highest in QUEE-03). Treating raw positivity at face value (`F1 = {fal['direct']['f1_pp']:.3f} pp`) or fitting one pooled platform sensitivity across all three assays (`F1 = {fal['rigorous']['f1_pp']:.3f} pp`, {wm['f1_rig_ratio']:.1f} times worse than validated) severely understates rapid-antigen-heavy QUEE-03 ({rt['S1_lost']['members']['QUEE-03']:.2f} vs {cmap['QUEE-03']['total_incidence_2027']:.2f}).
2. **Hui-Walter EM & Platform-Aware Catchment Inversion:** Fit blind three-test latent-class EM across the three prevalence strata in `tripartite_paired_swabs_2026.csv`, recovering platform sensitivities `LAB_FAST_AG = {s1p['se'][0]:.3f}`, `LAB_MULTIPLEX = {s1p['se'][1]:.3f}`, `LAB_SENTINEL = {s1p['se'][2]:.3f}` and specificities `{s1p['sp'][0]:.3f}`, `{s1p['sp'][1]:.3f}`, `{s1p['sp'][2]:.3f}` (`F1 = {fal['golden']['f1_pp']:.3f} pp`). Invert each catchment's platform-stratified swab register by Binomial MLE and scale by 2027 swab rates, yielding population-weighted **C1 = {fig['c1_clinical_incidence']:.2f} per 100k** (QUEE-03 clinical {cmap['QUEE-03']['clinical_incidence_2027']:.2f}, DUNE-01 {cmap['DUNE-01']['clinical_incidence_2027']:.2f}, INVE-02 {cmap['INVE-02']['clinical_incidence_2027']:.2f}).

### Step 3: Nonlinear Storm-Water Dilution & Shedding Deconvolution (R3 / S2 -> C2)
1. **Why Raw RNA and Linear Flow Scaling Fail:** Rainfall pipe infiltration dilutes viral RNA nonlinearly (`Q_obs / Q_dry` exponent > 1) while infected residents shed viral RNA over an 11-day biological tail. Raw concentrations (`F2 = {fal['direct']['f2_pct']:.3f}%`) and linear flow-ratio adjustment (`F2 = {fal['rigorous']['f2_pct']:.3f}%`, {wm['f2_rig_ratio']:.1f} times worse than validated) suppress wet alpine catchment FIOR-07 ({rt['S2_lost']['members']['FIOR-07']:.2f} vs {cmap['FIOR-07']['total_incidence_2027']:.2f}).
2. **Joint Inflow-Exponent Estimation & Tikhonov Deconvolution:** Estimate storm-water dilution exponent `gamma_dil = {s2p['gamma_dil']:.3f}` from within-week dry-vs-wet log-concentration innovations and jointly recover the asymmetric biological shedding kernel (`mu = {s2p['mu_k']:.3f}`, `decay = {s2p['dec_k']:.3f}`), deconvolving daily incident shedding via second-difference regularized least squares (`F2 = {fal['golden']['f2_pct']:.3f}%`). Averaging each catchment's top {wm['peak_top_days']} incident shedding days times `ww_winter_mult_2027` yields population-weighted **C2 = {fig['c2_wastewater_incidence']:.2f} per 100k** (FIOR-07 wastewater {cmap['FIOR-07']['wastewater_incidence_2027']:.2f} per 100k).

### Step 4: Affine Inter-Laboratory Transfer-Aliquot Serology Calibration (R4 / S3 -> C3)
1. **Why Raw Cutoffs and Additive Lab Offsets Fail:** Regional DBS laboratories exhibit both additive offset and strong multiplicative slope compression relative to the National Reference Standard (especially `LAB_ALPINE`). Evaluating raw optical densities at {wm['sero_cutoff_iu_ml']:.2f} IU/mL (`F3 = {fal['direct']['f3_iu100']:.3f}`) or subtracting only each lab's mean aliquot bias (`F3 = {fal['rigorous']['f3_iu100']:.3f}`, {wm['f3_rig_ratio']:.1f} times worse than validated) collapses high-titer sensitivity and drops CLUT-05 to {rt['S3_lost']['members']['CLUT-05']:.2f}.
2. **Per-Lab Affine Calibration & Seropositivity Inversion:** Fit `y_lab = a_L + b_L * x_ref` per regional lab on `interlab_transfer_aliquots_2026.csv`, recovering `LAB_NORTH (a={s3p['a_hat'][0]:.3f}, b={s3p['b_hat'][0]:.3f})`, `LAB_SOUTH (a={s3p['a_hat'][1]:.3f}, b={s3p['b_hat'][1]:.3f})`, and `LAB_ALPINE (a={s3p['a_hat'][2]:.3f}, b={s3p['b_hat'][2]:.3f})` (`F3 = {fal['golden']['f3_iu100']:.3f} IU/mL x 100`). Inverting all {ps['final_serology_rows']:,} FINAL community specimens onto the reference scale above {wm['sero_cutoff_iu_ml']:.2f} IU/mL and multiplying by `sero_scale_2027` yields population-weighted **C3 = {fig['c3_serology_incidence']:.2f} per 100k** (CLUT-05 serology {cmap['CLUT-05']['serology_incidence_2027']:.2f} per 100k).

### Step 5: Incidence Synthesis, Validation, and Why No Rival Call Survives (R5-R8)
Summing all three reconstructed streams under Standard Section 2.0 yields **Regional Mean Incidence {fig['regional_mean_incidence']:.2f} per 100k** and **{fig['weekly_community_cases']:.1f} weekly community cases**, placing CLUT-05 ({cmap['CLUT-05']['total_incidence_2027']:.2f}), FIOR-07 ({cmap['FIOR-07']['total_incidence_2027']:.2f}), and QUEE-03 ({cmap['QUEE-03']['total_incidence_2027']:.2f}) firmly into Outbreak Alert, INVE-02 ({cmap['INVE-02']['total_incidence_2027']:.2f}), DUNE-01 ({cmap['DUNE-01']['total_incidence_2027']:.2f}), and OAMA-04 ({cmap['OAMA-04']['total_incidence_2027']:.2f}) into Elevated Watch, and GORE-06 ({cmap['GORE-06']['total_incidence_2027']:.2f}) into Baseline. Every catchment stands at least {wm['min_boundary_margin']:.2f} cases per 100k away from its nearest threshold ({wm['tier_watch_min']:.1f} or {wm['tier_alert_min']:.1f}), all {wm['variant_count']} estimand-faithful blind variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% parameter perturbations file the identical tier set, and every shortcut or over-correction fails 2026 native-unit falsification checks by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
