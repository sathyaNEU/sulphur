#!/usr/bin/env python3
"""Emit ag_task2/submission.md strictly from generator/figures.json in 2026-12-07 v6 house style."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission(figures_path=None, out_path=None):
    fig = json.load(open(figures_path or FIGURES_PATH, encoding="utf-8"))
    out_path = out_path or SUB_PATH

    order = fig["ranked_districts"]
    ds = fig["districts"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    rt = fig["routes"]
    vr = fig["variants"]
    cart = fig["cartesian"]
    t1 = fig["call_tier1"]
    t2 = fig["call_tier2"]
    t3 = fig["call_tier3"]
    letters = "abcdef"

    def _fmt_ask(key, band_key):
        lines = []
        for ch, r in zip(letters, order):
            rec = ds[r]
            lo, hi = rec[band_key]
            lines.append(
                f"   {ch}. {r} ({rec['district_name']}): {rec[key]:.2f} thousand FTE "
                f"(band {lo:.2f} thousand FTE to {hi:.2f} thousand FTE)."
            )
        return "\n".join(lines)

    def _fmt_res(key, band_key):
        parts = []
        for r in order:
            rec = ds[r]
            lo, hi = rec[band_key]
            parts.append(f"`{r}` {rec[key]:.2f} thousand FTE (band {lo:.2f} to {hi:.2f})")
        return ", ".join(parts[:-1]) + ", and " + parts[-1]

    pirk, pohj, kesk = ds["PIRK-TAM"], ds["POHJ-OUL"], ds["KESK-JYV"]
    lapl, uusi, vars_d = ds["LAPL-ROV"], ds["UUSI-HEL"], ds["VARS-TUR"]
    p1, p2, p3 = fp["s1"], fp["s2"], fp["s3"]
    b1_tot = fig["step_bands"]["S1"]["NATIONAL_TOTAL"]
    b2_tot = fig["step_bands"]["S2"]["NATIONAL_TOTAL"]
    b3_tot = fig["step_bands"]["S3"]["NATIONAL_TOTAL"]

    combine_str = ", ".join(
        f"`{r}` {ds[r]['total_active_k']:.2f} thousand FTE -> EUR {ds[r]['fund_alloc_eur_m']:.2f} million "
        f"({ds[r]['fund_share_pct']:.2f}%, {ds[r]['grant_tier']}; "
        f"E1 {ds[r]['e1_corp_k']:.2f}, E2 {ds[r]['e2_micro_k']:.2f}, E3 {ds[r]['e3_public_k']:.2f})"
        for r in order
    )

    body = f"""## Tags

Domain: Survey Research & Official Statistics (census, register, administrative data quality)
Task type: Census, Register & Administrative Data Quality
Analysis type: ETL, Data Integration & Conformation

## Final Recommendation

Allocate Finland's EUR 300 million 2027 Municipal Register Equalization Fund across the six approved regional districts proportionally to conformed active employment ({fig['national_total_active_k']:.2f} thousand FTE total): place `{t1[0]}` (EUR {pirk['fund_alloc_eur_m']:.2f} million, {pirk['total_active_k']:.2f} thousand FTE), `{t1[1]}` (EUR {pohj['fund_alloc_eur_m']:.2f} million, {pohj['total_active_k']:.2f} thousand FTE), and `{t1[2]}` (EUR {kesk['fund_alloc_eur_m']:.2f} million, {kesk['total_active_k']:.2f} thousand FTE) in `TIER_1_EXPANSION`; place `{t2[0]}` (EUR {lapl['fund_alloc_eur_m']:.2f} million, {lapl['total_active_k']:.2f} thousand FTE) and `{t2[1]}` (EUR {uusi['fund_alloc_eur_m']:.2f} million, {uusi['total_active_k']:.2f} thousand FTE) in `TIER_2_STANDARD`; and place `{t3[0]}` (EUR {vars_d['fund_alloc_eur_m']:.2f} million, {vars_d['total_active_k']:.2f} thousand FTE) in `TIER_3_MAINTENANCE`.

## Supplementary Questions

### fmsro_2027_municipal_register_conformed.csv

Conformed six-district statutory equalization register export carrying each approved regional district's physical-workplace corporate payroll (`E1`), harmonized micro-enterprise household (`E2`), and cell-stratified public core-statutory (`E3`) employment in thousands of FTE, total active employment, proportional EUR 300 million allocation share and euro amount, and 2027 statutory grant tier.

### fmsro_2027_register_allocation_model.xlsx

Linked seven-tab Excel register conformation workbook connecting independent corporate payroll, rotating-panel micro-enterprise survey bridge, and two-source public core-statutory schedules into the 2027 EUR 300 million allocation summary, statutory tier chart, {fig['n_step_variants']}-variant sensitivity battery, and historical out-of-sample falsification diagnostics.

1. **Conformed 2027 corporate payroll physical-workplace active employment `E1` (thousands of FTE) across all six districts (six-district total {fig['step1_total_k']:.2f} thousand FTE, band {b1_tot[0]:.2f} to {b1_tot[1]:.2f} thousand FTE):**
{_fmt_ask('e1_corp_k', 'e1_band')}

2. **Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise household employment `E2` (thousands of FTE) across all six districts (six-district total {fig['step2_total_k']:.2f} thousand FTE, band {b2_tot[0]:.2f} to {b2_tot[1]:.2f} thousand FTE):**
{_fmt_ask('e2_micro_k', 'e2_band')}

3. **Two-source cell-stratified 2027 public core-statutory employment `E3` (thousands of FTE) across all six districts (six-district total {fig['step3_total_k']:.2f} thousand FTE, band {b3_tot[0]:.2f} to {b3_tot[1]:.2f} thousand FTE):**
{_fmt_ask('e3_public_k', 'e3_band')}

## Step-by-Step

### Independent step 1: Conformed 2027 corporate payroll physical-workplace active employment (E1)

1. Load `equalization_district_plan_2027.xlsx` (`District_Equalization_Plan`) and filter strictly on `status = APPROVED_2027` to retain the {ctrl['active_districts']} approved regional districts while dropping {ctrl['drafts_dropped_plan']} superseded `DRAFT_2026` rows per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 1.1; set aside the three municipal service distractors (`finnish_public_library_circulation_2026.pdf`, `municipal_winter_road_salt_tonnage_2026.csv`, and `archipelago_commuter_ferry_fuel_2026.xlsx`) per Section 1.2.
2. Load `incomes_register_payroll_2024_2026.csv` ({ctrl['s1_payroll_raw']:,} raw rows), drop {ctrl['s1_payroll_dups']:,} exact `payroll_obs_id` replays to retain {ctrl['s1_payroll_clean']:,} unique employer-year filings across {ctrl['s1_employers']:,} employers ({p1['n_single_firms']:,} single-site and {p1['n_multi_firms']:,} multi-site), standardize {ctrl['s1_payroll_slash']:,} European slash (`DD/MM/YYYY`) dates, and map {ctrl['s1_payroll_legacy']:,} pre-2025 legacy codes (`FI-D1` through `FI-D6`) via `district_code_crosswalk.csv`. Load `workplace_establishment_directory_2024_2026.csv` ({ctrl['s1_sites_raw']:,} raw rows), drop {ctrl['s1_sites_dups']:,} exact `site_id` replays to keep {ctrl['s1_sites_clean']:,} unique premises (identifying {p1['n_closed_sites']:,} `CLOSED` legacy branches to exclude), and load `site_workforce_reconciliation_2025_2026.csv` ({ctrl['s1_recon_rows']:,} audited site rows covering {p1['n_recon_firms']:,} multi-site employers).
3. On the {p1['n_recon_firms']:,} reconciled multi-site employers' `ACTIVE` premises, fit a fractional-logit quasi-MLE model for head-office FTE share on `log(active_branch_count)` and industry sector indicators (`b0 = {p1['b0_hq']:.3f}`, `b1_log_nbr = {p1['b1_log_nbr']:.3f}`, `b2_tech = {p1['b2_tech']:.3f}`, `b3_forest = {p1['b3_forest']:.3f}`) alongside the within-firm active-branch log-FTE on log-floor-area elasticity (`gamma = {p1['gamma_floor']:.3f}`). Attribute 2026 payroll FTEs to single-site physical districts directly, use exact audited `ACTIVE` shares for the {p1['n_recon_firms']:,} reconciled multi-site employers, and allocate non-reconciled multi-site employers across `ACTIVE` head offices and `floor_area_sqm^gamma`-weighted `ACTIVE` branches (strictly excluding `CLOSED` sites), dividing by 1,000 per Section 2.1.
4. Confirm distortion magnitude and out-of-sample fit: raw filing district books `UUSI-HEL` at {rt['direct']['s1']['UUSI-HEL']:.2f} thousand FTE (versus {uusi['e1_corp_k']:.2f} conformed) because of centralized HQ and `TILI_KESKUS_BUREAU` remitting, whereas equal splitting across all directory addresses (including `CLOSED` branches) drags `UUSI-HEL` down to {rt['rigorous']['s1']['UUSI-HEL']:.2f} thousand FTE and inflates `VARS-TUR` to {rt['rigorous']['s1']['VARS-TUR']:.2f} thousand FTE (versus {vars_d['e1_corp_k']:.2f} conformed). Validate on a deterministic 50/50 even/odd split of sorted reconciled `employer_id` values predicting held-out firm-district active FTEs (F1 RMSE {fal['f1']['golden']:.2f} FTE versus {fal['f1']['rigorous']:.2f} equal all sites, {fal['f1']['ofs']:.2f} equal active sites, {fal['f1']['direct']:.2f} raw filing district, and {fal['f1']['over']:.2f} dropping bureau filers).

Result: Conformed 2027 corporate payroll physical-workplace active employment `E1` is {_fmt_res('e1_corp_k', 'e1_band')} (six-district total {fig['step1_total_k']:.2f} thousand FTE, band {b1_tot[0]:.2f} to {b1_tot[1]:.2f}).

### Independent step 2: Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise employment (E2)

1. Load `micro_labour_panel_survey_2024_2026.csv` ({ctrl['s2_raw_rows']:,} raw rows), drop {ctrl['s2_dups_dropped']:,} exact `segment_obs_id` replays to retain {ctrl['s2_clean_rows']:,} unique enumeration-area segments across 12 quarters (`2024-Q1` through `2026-Q4`), standardize {ctrl['s2_slash_dates']:,} European slash dates, and map {ctrl['s2_legacy_mapped']:,} pre-2025 legacy codes (`FI-D1` through `FI-D6`). Load `household_frame_2027.xlsx` (`Household_Frame_2027`) filtering strictly on `status = APPROVED_2027` while dropping {ctrl['drafts_dropped_hh']} superseded `DRAFT_2026` rows.
2. Aggregate segment counts (`households_interviewed` offset and `active_micro_fte_count`) by `(quarter, district, urbanicity_stratum, collection_mode, rotation_wave)` and fit a log-link Poisson GLM with district intercepts, rural stratum shift, district-specific linear time trends, calendar-quarter seasonality, separate `WEB_FIRST_1WK` mode shifts for `METRO_CORE` (`{p2['mode_metro']:.3f}`) and `REGIONAL_RURAL` (`{p2['mode_rural']:.3f}`), and separate rotation-wave profiles for `CAPI_4WK` (`W5 = {p2['capi_w5']:.3f}`) and `WEB_FIRST_1WK` (`W2 = {p2['web_w2']:.3f}`, `W3 = {p2['web_w3']:.3f}`, `W4 = {p2['web_w4']:.3f}`, `W5 = {p2['web_w5']:.3f}`), identified by the 2025-Q3 and 2025-Q4 50/50 randomized parallel split.
3. Evaluate each district and stratum's counterfactual 2026 four-quarter average Wave-1 `CAPI_4WK` rate (`collection_mode = CAPI_4WK`, `rotation_wave = 1`) and multiply by approved 2027 `working_age_households_k_2027` per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 2.2: rural-heavy `POHJ-OUL` (`{pohj['hh_rural_k']:.1f}` thousand rural vs `{pohj['hh_metro_k']:.1f}` thousand metro) reaches {pohj['e2_micro_k']:.2f} thousand FTE (versus {rt['direct']['s2']['POHJ-OUL']:.2f} raw 2026 web and {rt['rigorous']['s2']['POHJ-OUL']:.2f} under one pooled national parallel-run bridge scalar `{p2['pooled_nat_scalar']:.3f}`), while metro-heavy `UUSI-HEL` (`{uusi['hh_metro_k']:.1f}` thousand metro) sits at {uusi['e2_micro_k']:.2f} thousand FTE (versus {rt['rigorous']['s2']['UUSI-HEL']:.2f} under the pooled national scalar and {rt['over_S2']['s2']['UUSI-HEL']:.2f} under applying the rural Wave-5 scalar `{p2['over_rur_w5_scalar']:.3f}` uniformly).
4. Validate on the 12 `(district x urbanicity_stratum)` 2025-Q3/Q4 randomized parallel `CAPI_4WK` ground-truth cells by bridging the concurrent `WEB_FIRST_1WK` observations back to `CAPI_4WK` (F2 RMSE {fal['f2']['golden']:.2f} per 1,000 households versus {fal['f2']['rigorous']:.2f} pooled national bridge, {fal['f2']['direct']:.2f} raw web, {fal['f2']['ofs']:.2f} pre-2024 CAPI only, and {fal['f2']['over']:.2f} uniform rural-W5 scalar).

Result: Harmonized 2027 Wave-1 CAPI-equivalent micro-enterprise household employment `E2` is {_fmt_res('e2_micro_k', 'e2_band')} (six-district total {fig['step2_total_k']:.2f} thousand FTE, band {b2_tot[0]:.2f} to {b2_tot[1]:.2f}).

### Independent step 3: Two-source cell-stratified 2027 public core-statutory employment (E3)

1. Load `municipal_treasury_headcount_totals_2024_2026.csv` ({ctrl['s3_frame_rows']:,} complete quarterly frame rows; map {ctrl['s3_frame_legacy']:,} pre-2025 legacy codes) and `public_hr_detailed_subregister_2024_2026.csv` ({ctrl['s3_raw_rows']:,} raw rows), drop {ctrl['s3_dups_dropped']:,} exact `ehr_obs_id` replays to keep {ctrl['s3_clean_rows']:,} unique agency-quarter records, standardize {ctrl['s3_slash_dates']:,} European slash dates, and map {ctrl['s3_legacy_mapped']:,} pre-2025 legacy codes.
2. Compute each `(district x institution_group)` cell's 2026 annual average complete Treasury public headcount in thousands of FTE (averaging all 4 quarters of 2026 and dividing by 1,000, i.e., dividing 2026 summed quarterly FTEs by 4,000) and pair it with the 2026 headcount-weighted `core_statutory_fte / agency_total_fte` share observed inside that exact `(district x institution_group)` cell in the e-HR sub-register. National 2026 core-statutory shares diverge sharply across institutional groups (`HEALTH_WELFARE` {p3['p_nat_health_pct']:.1f}%, `EDUCATION_RESEARCH` {p3['p_nat_edu_pct']:.1f}%, `MUNICIPAL_ADMIN` {p3['p_nat_admin_pct']:.1f}%, `PUBLIC_UTILITIES` {p3['p_nat_util_pct']:.1f}%), while e-HR onboarding coverage runs in opposite directions (`VARS-TUR` Health {p3['cov_vars_health_pct']:.1f}% vs Utilities {p3['cov_vars_util_pct']:.1f}%; `PIRK-TAM` Health {p3['cov_pirk_health_pct']:.1f}% vs Utilities {p3['cov_pirk_util_pct']:.1f}%).
3. Multiply each cell's complete 2026 Treasury headcount by its cell-specific e-HR core-statutory share and sum across all four institutional groups per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 2.3: `PIRK-TAM` reaches {pirk['e3_public_k']:.2f} thousand FTE and `KESK-JYV` reaches {kesk['e3_public_k']:.2f} thousand FTE (versus {rt['rigorous']['s3']['PIRK-TAM']:.2f} and {rt['rigorous']['s3']['KESK-JYV']:.2f} under unstratified regional pooled shares and {rt['direct']['s3']['PIRK-TAM']:.2f} / {rt['direct']['s3']['KESK-JYV']:.2f} raw partial e-HR counts), while `VARS-TUR` sits at {vars_d['e3_public_k']:.2f} thousand FTE (versus {rt['rigorous']['s3']['VARS-TUR']:.2f} under regional pooled shares that overweight its high-coverage Health/Education agencies).
4. Validate out-of-sample on public agencies newly onboarded to e-HR in 2026 (absent in 2025), predicting their observed 2026 core-statutory share in percentage points strictly from 2025 cell shares (F3 RMSE {fal['f3']['golden']:.2f} pp versus {fal['f3']['rigorous']:.2f} pp regional pooled share, {fal['f3']['ofs']:.2f} pp national pooled share `{p3['p_nat_pool_pct']:.1f}%`, {fal['f3']['direct']:.2f} pp coverage-unadjusted raw share, and {fal['f3']['over']:.2f} pp 1.25x regional extrapolation).

Result: Two-source cell-stratified 2027 public core-statutory employment `E3` is {_fmt_res('e3_public_k', 'e3_band')} (six-district total {fig['step3_total_k']:.2f} thousand FTE, band {b3_tot[0]:.2f} to {b3_tot[1]:.2f}).

### Combine

Sum each district's three conformed employment blocks (`Total = E1 + E2 + E3` in thousands of FTE) at full floating-point precision, allocate the fixed EUR 300 million fund strictly proportionally (`300 * Total_r / {fig['national_total_active_k']:.2f}`), and assign statutory 2027 grant tiers against inclusive 120 thousand FTE (`TIER_1_EXPANSION`) and 85 thousand FTE (`TIER_2_STANDARD`, else `TIER_3_MAINTENANCE`) per `FMSRO_Register_Equalization_Standard_2027.pdf` Section 1.1: {combine_str}. Minimum clearance from any statutory tier cutoff is {fig['min_clearance_k']:.2f} thousand FTE; across all {cart['n_combos']:,} Cartesian combinations of the 14 Step 1, 16 Step 2, and 14 Step 3 blind estimators, {cart['n_flips']} flip any district's grant tier (minimum Cartesian margin {cart['min_margin_k']:.2f} thousand FTE).

## Alternative Answers / Paths

Valid routes:
- Nonparametric sector-by-branch-bin weighted cell means for Step 1 (`V_S1_cell_wmean_direct`) and linear active-branch floor weighting (`V_S1_qmle_linear_floor`): place `UUSI-HEL` at {vr['V_S1_cell_wmean_direct']['s1']['UUSI-HEL']:.2f} to {vr['V_S1_qmle_linear_floor']['s1']['UUSI-HEL']:.2f} thousand FTE and `VARS-TUR` at {vr['V_S1_cell_wmean_direct']['s1']['VARS-TUR']:.2f} to {vr['V_S1_qmle_linear_floor']['s1']['VARS-TUR']:.2f} thousand FTE, preserving every statutory grant tier unchanged.
- Full model-allocated fractional logit for Step 1 (`V_S1_qmle_model_all`, scoring even reconciled firms from fitted HQ/floor equations): places `UUSI-HEL` at {vr['V_S1_qmle_model_all']['s1']['UUSI-HEL']:.2f} thousand FTE and `VARS-TUR` at {vr['V_S1_qmle_model_all']['s1']['VARS-TUR']:.2f} thousand FTE with identical tiers.
- Nonparametric 2025-Q3/Q4 parallel-overlap stratum-and-wave ratio bridge for Step 2 (`V_S2_np_allw_overlap`) and quasi-negative-binomial GLM (`V_S2_nb_quasi`): place `POHJ-OUL` at {vr['V_S2_np_allw_overlap']['s2']['POHJ-OUL']:.2f} to {vr['V_S2_nb_quasi']['s2']['POHJ-OUL']:.2f} thousand FTE and `UUSI-HEL` at {vr['V_S2_np_allw_overlap']['s2']['UUSI-HEL']:.2f} to {vr['V_S2_nb_quasi']['s2']['UUSI-HEL']:.2f} thousand FTE, preserving every grant tier.
- Weighted log-rate least squares (`V_S2_wls_log`) and Huber-robust log-rate bridge (`V_S2_huber_log`) for Step 2: place `POHJ-OUL` at {vr['V_S2_wls_log']['s2']['POHJ-OUL']:.2f} to {vr['V_S2_huber_log']['s2']['POHJ-OUL']:.2f} thousand FTE and `UUSI-HEL` at {vr['V_S2_wls_log']['s2']['UUSI-HEL']:.2f} to {vr['V_S2_huber_log']['s2']['UUSI-HEL']:.2f} thousand FTE, preserving every tier.
- Three-year pooled cell-stratified e-HR shares (`V_S3_cell_hw_all3yr`) and empirical Bayes shrunk cell shares (`V_S3_emp_bayes_26`) for Step 3: place `PIRK-TAM` at {vr['V_S3_cell_hw_all3yr']['s3']['PIRK-TAM']:.2f} to {vr['V_S3_emp_bayes_26']['s3']['PIRK-TAM']:.2f} thousand FTE and `VARS-TUR` at {vr['V_S3_cell_hw_all3yr']['s3']['VARS-TUR']:.2f} to {vr['V_S3_emp_bayes_26']['s3']['VARS-TUR']:.2f} thousand FTE, keeping every tier unchanged.
- Additive logistic GLM cell shares (`V_S3_glm_add_26`) and quarter-matched 2026 cell stratification (`V_S3_qtr_matched_26`) for Step 3 (matching `V_JOINT_robust` with zero flips across all {cart['n_combos']:,} Cartesian combinations): place `PIRK-TAM` at {vr['V_S3_glm_add_26']['s3']['PIRK-TAM']:.2f} to {vr['V_S3_qtr_matched_26']['s3']['PIRK-TAM']:.2f} thousand FTE and `VARS-TUR` at {vr['V_S3_glm_add_26']['s3']['VARS-TUR']:.2f} to {vr['V_S3_qtr_matched_26']['s3']['VARS-TUR']:.2f} thousand FTE, filing identical statutory tiers across all six districts.

Tempting wrong approaches:
- Standard rigorous shortcut splitting multi-site payroll equally across all directory premises including `CLOSED` branches (Step 1), applying one pooled national 2025-Q3/Q4 parallel-run ratio `{p2['pooled_nat_scalar']:.3f}` across all strata and waves (Step 2), and multiplying complete regional Treasury totals by unstratified regional pooled e-HR core shares (Step 3): drops `PIRK-TAM` ({rt['rigorous']['tot']['PIRK-TAM']:.2f} thousand FTE), `POHJ-OUL` ({rt['rigorous']['tot']['POHJ-OUL']:.2f} thousand FTE), and `KESK-JYV` ({rt['rigorous']['tot']['KESK-JYV']:.2f} thousand FTE) out of `TIER_1_EXPANSION` and demotes `UUSI-HEL` ({rt['rigorous']['tot']['UUSI-HEL']:.2f} thousand FTE) into `TIER_3_MAINTENANCE`, ruled out by composite out-of-sample falsification F1-F3 ({fal['composite']['rigorous']:.2f}x versus 1.00x golden; `F1` {fal['f1']['rigorous']:.2f} vs {fal['f1']['golden']:.2f} FTE, `F2` {fal['f2']['rigorous']:.2f} vs {fal['f2']['golden']:.2f} per 1,000 households, `F3` {fal['f3']['rigorous']:.2f} vs {fal['f3']['golden']:.2f} pp).
- Raw administrative extract workflow using unadjusted payroll filing districts (Step 1), unbridged 2026 `WEB_FIRST_1WK` survey rates (Step 2), and raw partial e-HR onboarded core counts (Step 3): inflates `UUSI-HEL` to {rt['direct']['tot']['UUSI-HEL']:.2f} thousand FTE (`TIER_1_EXPANSION`, EUR {rt['direct']['alloc']['UUSI-HEL']:.2f} million) while collapsing `PIRK-TAM` ({rt['direct']['tot']['PIRK-TAM']:.2f} thousand FTE), `POHJ-OUL` ({rt['direct']['tot']['POHJ-OUL']:.2f} thousand FTE), `KESK-JYV` ({rt['direct']['tot']['KESK-JYV']:.2f} thousand FTE), and `LAPL-ROV` ({rt['direct']['tot']['LAPL-ROV']:.2f} thousand FTE) into `TIER_3_MAINTENANCE`, ruled out by composite falsification F1-F3 ({fal['composite']['direct']:.2f}x versus 1.00x golden).
"""

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"Wrote {out_path} ({len(body):,} bytes).")


if __name__ == "__main__":
    write_submission()
