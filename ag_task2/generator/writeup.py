"""Emit ag_task2/submission.md strictly from figures.json (zero typed figures, zero em/en dashes)."""


def write(path, fig):
    dmap = {r["district_id"]: r for r in fig["district_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s3p = fig["s3_params"]

    exp_str = ", ".join(
        f"{d} ({dmap[d]['official_active_enterprises_2027']:,} active, band {dmap[d]['count_band_low']:,} to {dmap[d]['count_band_high']:,})"
        for d in fig["tier_groups"]["expansion"]
    )
    mnt_str = ", ".join(
        f"{d} ({dmap[d]['official_active_enterprises_2027']:,} active, band {dmap[d]['count_band_low']:,} to {dmap[d]['count_band_high']:,})"
        for d in fig["tier_groups"]["maintenance"]
    )
    con_str = ", ".join(
        f"{d} ({dmap[d]['official_active_enterprises_2027']:,} active, band {dmap[d]['count_band_low']:,} to {dmap[d]['count_band_high']:,})"
        for d in fig["tier_groups"]["consolidation"]
    )

    table_lines = [
        "| District ID | Surviving Registered 2027 | True Duplicates Removed | Reactivated 2027 | Official Active 2027 | Honest Band | Municipal Grant Tier |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in fig["district_rows"]:
        table_lines.append(
            f"| {r['district_id']} | {r['surviving_registered_2027']:,} | {r['true_duplicates_removed']:,} | "
            f"{r['reactivated_enterprises_2027']:,} | {r['official_active_enterprises_2027']:,} | "
            f"{r['count_band_low']:,} to {r['count_band_high']:,} | {r['grant_tier']} |"
        )
    table_lines.append(
        f"| **TOTAL** | **{fig['c1_surviving_registered_2027']:,}** | **{fig['c2_true_duplicates_removed']:,}** | "
        f"**{fig['c3_reactivated_enterprises_2027']:,}** | **{fig['total_active_enterprises']:,}** | "
        f"**{fig['total_band'][0]:,} to {fig['total_band'][1]:,}** | **3 Expansion / 3 Maintenance / 1 Consolidation** |"
    )
    dist_table = "\n".join(table_lines)

    wm = fig["writeup_metrics"]

    txt = f"""## Final Recommendation

For the 2027 Official Active Enterprise Register under Standard STMK-REG-2027 (cut-off {fig['as_of']}), Landesamt Steiermark-Nord certifies **Total Official Active Enterprises of {fig['total_active_enterprises']:,}** across its seven statistical districts (honest cross-specification band {fig['total_band'][0]:,} to {fig['total_band'][1]:,}), constructed from **{fig['c1_surviving_registered_2027']:,}** surviving registered enterprises minus **{fig['c2_true_duplicates_removed']:,}** true cross-register duplicates removed (Net Deduplicated Survivors **{fig['net_dedup_survivors']:,}**) plus **{fig['c3_reactivated_enterprises_2027']:,}** expected 2027 dormant payroll reactivations.

Assigned 2027 Municipal Economic Grant Tiers under Standard STMK-REG-2027 Section 4.1:

- **Expansion Grant Tier (>= 10,000 active enterprises):** {exp_str} (Expansion-tier subtotal: **{fig['expansion_tier_enterprises']:,}**, band {fig['expansion_band'][0]:,} to {fig['expansion_band'][1]:,}).
- **Maintenance Grant Tier (7,000 to < 10,000 active enterprises):** {mnt_str}.
- **Consolidation Grant Tier (< 7,000 active enterprises):** {con_str}.

This conformation explicitly rejects three alternative register routes that fail 2026 native-unit quality falsification diagnostics by {fal['cutoff']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times:

1. **Direct canvass-scaled / deterministic dedup route ({rt['direct']['total_active']:,} total active):** Scaling Commercial Court filings by raw area-frame canvass hit rates, deducting all deterministic candidate pairs, and assigning zero dormant reactivations misclassifies six of seven districts, dropping all three Expansion districts (GRAZ-ST {rt['direct']['members']['GRAZ-ST']:,}, LIEZ-EN {rt['direct']['members']['LIEZ-EN']:,}, LEOB-MT {rt['direct']['members']['LEOB-MT']:,}) and all three Maintenance districts below 7,000.
2. **Rigorous standard route ({rt['rigorous']['total_active']:,} total active):** Fitting one pooled regional visibility intercept, independent linkage scores, and one pooled historical return rate still drops every Expansion district below 10,000 (GRAZ-ST {rt['rigorous']['members']['GRAZ-ST']:,}, LEOB-MT {rt['rigorous']['members']['LEOB-MT']:,}, LIEZ-EN {rt['rigorous']['members']['LIEZ-EN']:,}).
3. **Unadjusted raw-register over-correction route ({rt['over_all']['total_active']:,} total active):** Treating all active year-end Commercial Court filings as surviving without silent exits, removing only verified FB_NR duplicates (zero unkeyed deduplication), and counting all dormant payroll spells up to 8 quarters as active erroneously pushes Maintenance districts WEIZ-OS ({rt['over_all']['members']['WEIZ-OS']:,}), BRUC-MZ ({rt['over_all']['members']['BRUC-MZ']:,}), and MURT-OB ({rt['over_all']['members']['MURT-OB']:,}) above 10,000 and pushes HART-FU ({rt['over_all']['members']['HART-FU']:,}) above 10,000.

## Supplementary Questions

1. **District-Level 2027 Official Active Enterprise Counts, Honest Uncertainty Ranges, and Municipal Grant Tiers:** What is each Styrian district's conformed 2027 register breakdown (`N_surv`, `Delta_dup`, `R_react`, `E_d`), cross-specification honest band, and grant tier assignment under Standard STMK-REG-2027?

{dist_table}

2. **Regional Control Totals and Expansion-Tier Enterprise Base:** What are the combined 2027 provincial register totals across all seven districts and the Expansion Grant Tier?
   - **Total Official Active Enterprises (All 7 Districts):** {fig['total_active_enterprises']:,} (honest band {fig['total_band'][0]:,} to {fig['total_band'][1]:,}).
   - **Expansion Grant Tier Subtotal (GRAZ-ST, LIEZ-EN, LEOB-MT):** {fig['expansion_tier_enterprises']:,} (honest band {fig['expansion_band'][0]:,} to {fig['expansion_band'][1]:,}).
   - **Net Deduplicated Survivors (`C1 - C2`):** {fig['net_dedup_survivors']:,} (honest band {fig['net_dedup_band'][0]:,} to {fig['net_dedup_band'][1]:,}).

3. **2026 Native-Unit Falsification Diagnostics and Variant Sensitivity:** How do the three conformed statistical models perform on 2026 native-unit checks relative to shortcut routes, and does the seven-district grant tier assignment hold across estimation variants and parameter perturbations?
   - **F1 (Young/Old Age-Cohort Canvass Match RMSE):** Conformed district visibility + Weibull survival achieves **{fal['golden']['f1_pp']:.2f} pp** vs pooled regional visibility ({fal['rigorous']['f1_pp']:.2f} pp), raw canvass-hit direct/cutoff ({fal['direct']['f1_pp']:.2f} pp), and raw register without exits ({fal['over_all']['f1_pp']:.2f} pp).
   - **F2 (District x Industrial-Park Conflict-Marker RMSE):** Stratified conflict-marker inversion reproduces observed stratum conflict rates exactly ({wm['f2_plugin_pp']:.2f} pp plug-in residual, evaluated against the empirical **{fal['golden']['f2_pp']:.2f} pp** 14-stratum binomial sampling-error floor) vs pooled regional conflict rate ({fal['cutoff']['f2_pp']:.2f} pp), independent linkage scores ({fal['rigorous']['f2_pp']:.2f} pp), deterministic dedup ({fal['direct']['f2_pp']:.2f} pp), and zero unkeyed dedup ({fal['over_all']['f2_pp']:.2f} pp).
   - **F3 (2022-2025 Repeat-Spell Reactivation Calibration RMSE):** Multivariate logistic reactivation hazard achieves **{fal['golden']['f3_pp']:.2f} pp** vs short-spell cutoff ({fal['cutoff']['f3_pp']:.2f} pp), pooled historical rate ({fal['rigorous']['f3_pp']:.2f} pp), zero reactivation ({fal['direct']['f3_pp']:.2f} pp), and broad dormancy inclusion ({fal['over_all']['f3_pp']:.2f} pp).
   - **Composite Diagnostic & Robustness:** Validated composite = **{fal['golden']['composite']:.2f} times** vs cutoff ({fal['cutoff']['composite']:.2f} times), rigorous ({fal['rigorous']['composite']:.2f} times), direct ({fal['direct']['composite']:.2f} times), and over-correction ({fal['over_all']['composite']:.2f} times). All {wm['variant_count']} blind cross-specification estimation variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% parameter perturbations (Weibull attrition hazard scale, unkeyed duplicate share, and dormant reactivation propensity) file the exact same seven-district grant tier assignment.

## Critical Components

1. **2027 Regional Surviving Registered Enterprises (C1):** **{fig['c1_surviving_registered_2027']:,} enterprises** (honest band {fig['c1_band'][0]:,} to {fig['c1_band'][1]:,}), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S1_Visibility_Survival`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping district-specific field visibility separation alone drops C1 to {rt['S1_lost']['c1']:,} and flips GRAZ-ST from Expansion ({dmap['GRAZ-ST']['official_active_enterprises_2027']:,}) to Maintenance ({rt['S1_lost']['members']['GRAZ-ST']:,}).
2. **2027 Regional True Cross-Register Duplicates Removed (C2):** **{fig['c2_true_duplicates_removed']:,} enterprises** (honest band {fig['c2_band'][0]:,} to {fig['c2_band'][1]:,}), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S2_Linkage_Inversion`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping district-by-industrial-park conflict-marker inversion alone raises C2 to {rt['S2_lost']['c2']:,} and flips LEOB-MT from Expansion ({dmap['LEOB-MT']['official_active_enterprises_2027']:,}) to Consolidation ({rt['S2_lost']['members']['LEOB-MT']:,}).
3. **2027 Regional Expected Reactivated Dormant Payroll Enterprises (C3):** **{fig['c3_reactivated_enterprises_2027']:,} enterprises** (honest band {fig['c3_band'][0]:,} to {fig['c3_band'][1]:,}), reported in `steiermark_register_conformation_2027.xlsx` (`Executive_Summary`, `District_Register_2027`, and `S3_Dormant_Reactivation`) and summed from `steiermark_active_enterprise_register_2027.csv`. Dropping multivariate longitudinal reactivation modeling alone drops C3 to {rt['S3_lost']['c3']:,} and flips LIEZ-EN from Expansion ({dmap['LIEZ-EN']['official_active_enterprises_2027']:,}) to Maintenance ({rt['S3_lost']['members']['LIEZ-EN']:,}).

## Step-by-Step

### Step 1: Multi-Register Administrative Extraction & Conformance (R1)
1. **Crosswalk & Snapshot Cleaning:** Map legacy district codes (`ST-01` through `ST-07`) to canonical seven-district codes via `district_code_crosswalk.csv` across both `commercial_court_register_2026.csv` ({ps['legacy_court_rows']:,} legacy-coded rows) and `payroll_spell_transitions_2022_2025.csv` ({ps['legacy_spell_rows']:,} legacy-coded 2023-2024 archive rows). Filter `commercial_court_register_2026.csv` ({ps['total_court_rows']:,} raw rows) to `record_status = ACTIVE`, discarding {ps['superseded_court_rows']:,} superseded Q2 draft rows to retain exactly **{ps['active_court_rows']:,} active year-end Commercial Court records** across incorporation ages 0 through 24 years (`2026 - incorporation_year`).
2. **Frame Assembly & Scope Discipline:** Pair the active court register with the {ps['canvass_rows']:,} physical block inspections in `area_frame_canvass_2026.csv`, the {ps['candidate_pair_rows']:,} unkeyed candidate pairs in `linkage_candidate_pairs_2026.csv`, the {ps['verified_fbnr_rows']:,} verified national-ID duplicates in `verified_fbnr_pairs_2026.csv`, the {ps['unlinked_distinct_rows']:,} unlinked distinct pairs in `unlinked_distinct_pairs_2026.csv`, the {ps['historical_spell_rows']:,} longitudinal transitions in `payroll_spell_transitions_2022_2025.csv`, the {ps['dormant_pool_rows']:,} year-end dormant firms in `dormant_payroll_pool_2026.csv`, and the 2027 new incorporations and macro demand indices in `district_macro_outlook_2027.xlsx`. Exclude unlabelled non-register files (`styria_tourism_bednights_2026.csv`, `municipal_property_tax_receipts_2026.xlsx`, `commercial_vehicle_fleet_report_2026.pdf`).

### Step 2: District Field Visibility & Weibull Age-Cohort Survival (R2 / S1 -> C1)
1. **Why Raw Canvass Scaling & Pooled Visibility Fail:** Scaling Commercial Court records by raw canvass hit rates (`F1 = {fal['cutoff']['f1_pp']:.2f} pp`) or fitting one regional visibility intercept across Styria (`F1 = {fal['rigorous']['f1_pp']:.2f} pp`) treats urban home-office and digital non-visibility in GRAZ-ST as silent attrition, understating GRAZ-ST by {wm['graz_s1_gap']:,} enterprises.
2. **Blind Joint Visibility-Weibull Fit:** Anchoring newly incorporated enterprises at full survival at age 0 per Standard Section 2.1, fit `p_obs(d, a) = v_d * exp(-(lambda_d * a)^gamma_d)` by sample-weighted nonlinear least squares per district across ages 0 through 24 (and verify against Piecewise-3 hazard MLE, Gompertz MLE, Log-Logistic MLE, IVW-NLS, Age-0 anchored Weibull, and PAVA isotonic survival). GRAZ-ST recovers field visibility `v = {wm['graz_vis_pct']:.1f}%` (with hazard `lambda = {s1p['GRAZ-ST']['lam']:.4f}`, `gamma = {s1p['GRAZ-ST']['gam']:.4f}`) versus rural districts at `v = {wm['rural_vis_min_pct']:.1f}%` to `{wm['rural_vis_max_pct']:.1f}%`, cutting age-cohort F1 RMSE to **{fal['golden']['f1_pp']:.2f} pp**.
3. **2027 Cohort Aging & Entries:** Evaluate `S_d(a + 1)` across all 25 incorporation cohorts and add each district's projected 2027 new incorporations from `district_macro_outlook_2027.xlsx`. Regional Surviving Registered Enterprises **C1 = {fig['c1_surviving_registered_2027']:,}** (GRAZ-ST {dmap['GRAZ-ST']['surviving_registered_2027']:,}, LEOB-MT {dmap['LEOB-MT']['surviving_registered_2027']:,}, WEIZ-OS {dmap['WEIZ-OS']['surviving_registered_2027']:,}, BRUC-MZ {dmap['BRUC-MZ']['surviving_registered_2027']:,}, MURT-OB {dmap['MURT-OB']['surviving_registered_2027']:,}, LIEZ-EN {dmap['LIEZ-EN']['surviving_registered_2027']:,}, HART-FU {dmap['HART-FU']['surviving_registered_2027']:,}).

### Step 3: Stratified Conflict-Marker Linkage Inversion (R3 / S2 -> C2)
1. **Why Deterministic, Linkage-Score & Pooled Conflict Rates Fail:** Independent probabilistic linkage scores (`linkage_score`) ignore joint surname, trade-sector, and shared industrial-park clustering (`F2 = {fal['rigorous']['f2_pp']:.2f} pp`), over-deducting LEOB-MT by {wm['leob_s2_gap']:,} enterprises. Even applying a single regional conflict-marker rate fails district x park stratification (`F2 = {fal['cutoff']['f2_pp']:.2f} pp`).
2. **Blind Clerical Calibration & Stratum Inversion:** Measure the empirical clerical bank-BIC/birth-hash conflict baseline from `verified_fbnr_pairs_2026.csv` (`eps_hat = {wm['eps_hat_pct']:.2f}%`, {ps['verified_fbnr_conflicts']} conflicts across {ps['verified_fbnr_rows']:,} verified pairs) and each district x park random conflict baseline `c_rand` from `unlinked_distinct_pairs_2026.csv`. Invert `pi_hat = (c_rand - c_obs) / (c_rand - eps_hat)` per district x `PARK`/`NON_PARK` stratum. In LEOB-MT `PARK`, observed conflict rate `{wm['leob_park_cobs_pct']:.1f}%` against random baseline `{wm['leob_park_crand_pct']:.1f}%` reveals true duplicate share **{wm['leob_park_pi_pct']:.1f}%** (matching observed stratum conflict rates to {wm['f2_plugin_pp']:.2f} pp plug-in error, benchmarked against the **{fal['golden']['f2_pp']:.2f} pp** binomial sampling-error floor).
3. **Keyed + Unkeyed Deduplication:** Add verified `FB_NR` duplicates to inverted unkeyed expected duplicates per district. Regional True Cross-Register Duplicates Removed **C2 = {fig['c2_true_duplicates_removed']:,}**.

### Step 4: Longitudinal Dormant Payroll Reactivation Forecast (R4 / S3 -> C3)
1. **Why Zero & Pooled Return Rates Fail:** Treating 2026 dormant payroll firms as permanently closed (`F3 = {fal['direct']['f3_pp']:.2f} pp`), keeping only short-spell pauses (`F3 = {fal['cutoff']['f3_pp']:.2f} pp`), or applying one pooled regional return rate (`F3 = {fal['rigorous']['f3_pp']:.2f} pp`) misses strong seasonal reactivation persistence in Alpine tourism and construction, dropping LIEZ-EN below 10,000.
2. **Blind Logistic Hazard MLE:** Fit logistic regression on the {ps['historical_spell_rows']:,} historical 2022-2025 transitions (`payroll_spell_transitions_2022_2025.csv`), recovering intercept `{s3p['intercept']:.4f}` (base `ALPINE_TOURISM`), sector contrasts `CONSTRUCTION {s3p['sec_construction']:.4f}`, `MANUFACTURING {s3p['sec_manufacturing']:.4f}`, `RETAIL_SERVICES {s3p['sec_retail_services']:.4f}`, repeat spells `+{s3p['prior_spells']:.4f}`, `log(1 + dormancy_quarters)` slope `{s3p['log1p_dormancy_q']:.4f}`, and district macro demand `+{s3p['macro_demand_idx']:.4f}`, cutting repeat-spell calibration F3 RMSE to **{fal['golden']['f3_pp']:.2f} pp**.
3. **2027 Scoring:** Score all {ps['dormant_pool_rows']:,} firms in `dormant_payroll_pool_2026.csv` using 2027 district macro demand growth from `district_macro_outlook_2027.xlsx`. Regional Expected Reactivations **C3 = {fig['c3_reactivated_enterprises_2027']:,}** (led by LIEZ-EN at {dmap['LIEZ-EN']['reactivated_enterprises_2027']:,}).

### Step 5: Register Synthesis, Falsification, and Why No Rival Conclusion Survives (R5-R8)
Applying Standard Section 2.0 `E_d = N_{{d,surv,2027}} - Delta_{{d,true_dup}} + R_{{d,react,2027}}` certifies **Total Official Active Enterprises = {fig['total_active_enterprises']:,}** and **Expansion Grant Tier Subtotal = {fig['expansion_tier_enterprises']:,}** across GRAZ-ST ({dmap['GRAZ-ST']['official_active_enterprises_2027']:,}), LIEZ-EN ({dmap['LIEZ-EN']['official_active_enterprises_2027']:,}), and LEOB-MT ({dmap['LEOB-MT']['official_active_enterprises_2027']:,}). Every district clears its nearest grant boundary (7,000 or 10,000) by at least **{wm['min_boundary_margin']:,} enterprises**, all {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% parameter perturbations file the identical seven-district grant tier classification, and every rival shortcut or over-correction fails 2026 native-unit falsification diagnostics by {fal['cutoff']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
