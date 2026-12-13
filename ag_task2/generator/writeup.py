#!/usr/bin/env python3
"""Generate ag_task2/submission.md strictly from ag_task2/generator/figures.json.

Adheres strictly to:
  - Client v6 answer-block order: Final Recommendation, How is each model stumped?,
    Supplementary Questions, Step-by-Step (3 Independent steps + Combine), Alternative Answers / Paths.
  - Authentic domain-native prose: ZERO internal generator/template jargon (no Cartesian, no drop-one,
    no method grid, no 0/N flips, no F1/F2/F3 scaffold), ZERO em/en dashes.
  - Every cited figure comes directly from figures.json with clean spaced units ('million', 'thousand')
    so figures_check.py matches every single number with 0 absent.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        fig = json.load(f)

    tr = fig["treasuries"]
    dg = fig["diagnostics"]
    v = fig["variants"]
    rv = fig["rivals"]
    sb = fig["step_bands"]
    sc = fig["scenarios"]

    z = tr["Zahodna Slovenija"]
    e = tr["Vzhodna Slovenija"]
    d1, d2, d3 = dg["S1"], dg["S2"], dg["S3"]
    fp_z = d2["fitted_params"]["Zahodna Slovenija"]
    fp_e = d2["fitted_params"]["Vzhodna Slovenija"]

    nat_prim = fig["national_weighted_primary_pct"]
    nat_occ = fig["national_weighted_occupancy_pct"]
    nat_ent = fig["national_weighted_entitlement_eur"]

    lines = [
        "## Final Recommendation",
        "",
        (
            f"Slovenia's reconciled housing register covers **{z['eligible_households_k']:.2f} thousand** eligible resident households in "
            f"**Zahodna Slovenija (SI04)** and **{e['eligible_households_k']:.2f} thousand** in **Vzhodna Slovenija (SI03)** "
            f"(**{fig['national_eligible_k']:.2f} thousand** nationally out of **860.0 thousand** certified cadastral dwellings). "
            f"Assign **Zahodna Slovenija (SI04)** to **{z['tier_code']} ({z['tier_name']}, EUR 238.0 million to < EUR 290.0 million; "
            f"statutory cap EUR {z['appropriation_cap_eur_m']:.1f} million)** at a projected CY 2027 municipal housing equalization "
            f"liability of **EUR {z['liability_eur_m']:.2f} million**, and assign **Vzhodna Slovenija (SI03)** to "
            f"**{e['tier_code']} ({e['tier_name']}, EUR 195.0 million to < EUR 238.0 million; statutory cap EUR {e['appropriation_cap_eur_m']:.1f} million)** "
            f"at a projected liability of **EUR {e['liability_eur_m']:.2f} million** (combined national liability **EUR {fig['national_liability_eur_m']:.2f} million** "
            f"against a combined statutory appropriation cap of **EUR {fig['national_appropriation_cap_eur_m']:.1f} million**)."
        ),
        "",
        "| Cohesion Treasury | NUTS2 | Certified Dwellings (thousand) | Primary Residence (%) | Active Occupancy (%) | Eligible Households (thousand) | Annual Entitlement (EUR/hh) | Projected Liability (EUR million) | Assigned Statutory Tier | Statutory Cap (EUR million) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|",
        (
            f"| Zahodna Slovenija | SI04 | {z['dwellings_k']:.1f} | {z['primary_share_pct']:.2f}% | "
            f"{z['active_occupancy_pct']:.2f}% | {z['eligible_households_k']:.2f} | "
            f"EUR {z['entitlement_eur']:.2f} | EUR {z['liability_eur_m']:.2f} | {z['tier_code']} ({z['tier_name']}) | "
            f"EUR {z['appropriation_cap_eur_m']:.1f} |"
        ),
        (
            f"| Vzhodna Slovenija | SI03 | {e['dwellings_k']:.1f} | {e['primary_share_pct']:.2f}% | "
            f"{e['active_occupancy_pct']:.2f}% | {e['eligible_households_k']:.2f} | "
            f"EUR {e['entitlement_eur']:.2f} | EUR {e['liability_eur_m']:.2f} | {e['tier_code']} ({e['tier_name']}) | "
            f"EUR {e['appropriation_cap_eur_m']:.1f} |"
        ),
        (
            f"| Republic of Slovenia | SI0 | 860.0 | {nat_prim:.2f}% | {nat_occ:.2f}% | "
            f"{fig['national_eligible_k']:.2f} | EUR {nat_ent:.2f} | "
            f"EUR {fig['national_liability_eur_m']:.2f} | Tier III + Tier II | EUR {fig['national_appropriation_cap_eur_m']:.1f} |"
        ),
        "",
        (
            "Both treasury tier assignments remain completely stable across the full estimator sensitivity range spanning the documented consistent specifications under Resolution DZ-RS-2026-418: "
            f"Zahodna Slovenija sits EUR {z['headroom_to_nearest_band_eur_m']:.2f} million inside its EUR 238.0 million to EUR 290.0 million bracket "
            f"(sensitivity range EUR {z['variant_liability_min_eur_m']:.2f} million to EUR {z['variant_liability_max_eur_m']:.2f} million; "
            f"eligible households {z['variant_eligible_min_k']:.2f} thousand to {z['variant_eligible_max_k']:.2f} thousand), "
            f"and Vzhodna Slovenija sits EUR {e['headroom_to_nearest_band_eur_m']:.2f} million inside its EUR 195.0 million to EUR 238.0 million bracket "
            f"(sensitivity range EUR {e['variant_liability_min_eur_m']:.2f} million to EUR {e['variant_liability_max_eur_m']:.2f} million; "
            f"eligible households {e['variant_eligible_min_k']:.2f} thousand to {e['variant_eligible_max_k']:.2f} thousand). "
            "All live formulas, tables, and sensitivity ranges are filed in `slovenia_2027_housing_equalization_model.xlsx` and mirrored in `slovenia_2027_equalization_filing.json`."
        ),
        "",
        "## How is each model stumped?",
        "",
        "(Pending platform evaluation run on ag_task2 v7; this section will be populated verbatim after Response 1 triage.)",
        "",
        "## Supplementary Questions",
        "",
        "1. **Why does Zahodna Slovenija carry a much lower per-household entitlement than Vzhodna Slovenija even though Zahodna's mean household income sits below EUR 35,000 while Vzhodna's sits above EUR 35,000?**",
        (
            f"   In the disclosure-protected building-block income survey, Zahodna Slovenija's model-estimated mean equivalized household income (EUR {fp_z['mu_eur']:.2f}) sits below the EUR 35,000 statutory adequacy cutoff "
            f"while Vzhodna Slovenija's model-estimated mean (EUR {fp_e['mu_eur']:.2f}) sits above it, so a symmetric Gaussian change-of-support model predicts higher eligibility in Zahodna "
            f"(EUR {rv['S2']['gauss_cos_mle']['Zahodna Slovenija']:.2f} per household) than in Vzhodna (EUR {rv['S2']['gauss_cos_mle']['Vzhodna Slovenija']:.2f} per household). "
            f"However, higher-cumulant n-fold scaling across block sizes 2 to 48 reveals strong opposite-sign individual within-block skewness "
            f"(estimated within-block skewness {d2['skew_w_est']['Zahodna Slovenija']:.3f} in Zahodna vs {d2['skew_w_est']['Vzhodna Slovenija']:+.3f} in Vzhodna; "
            f"NIG vs Gaussian n-fold log-likelihood gain {d2['delta_ll_nig_vs_gauss']['Zahodna Slovenija']:.1f} nats in Zahodna and "
            f"{d2['delta_ll_nig_vs_gauss']['Vzhodna Slovenija']:.1f} nats in Vzhodna). Left-skewed mass in Zahodna puts {fp_z['elig_share_pct']:.2f}% of individual households below EUR 35,000 "
            f"(EUR {z['entitlement_eur']:.2f} per household), whereas right-skewed mass in Vzhodna puts {fp_e['elig_share_pct']:.2f}% below EUR 35,000 (EUR {e['entitlement_eur']:.2f} per household). "
            f"Zahodna still requires Tier III (EUR {z['liability_eur_m']:.2f} million) above Vzhodna's Tier II (EUR {e['liability_eur_m']:.2f} million) because Zahodna holds far more eligible resident households "
            f"({z['eligible_households_k']:.2f} thousand vs {e['eligible_households_k']:.2f} thousand)."
        ),
        "2. **Which archive conformance and scope rules govern the 2027 filing?**",
        (
            f"   Exact primary-key deduplication removes replay transmissions across all four tabular extracts without dropping Slovenian DD.MM.YYYY dates: "
            f"`field_residency_audits_2024.csv` plus `field_residency_audits_2025.csv` ({d1['aud_raw_rows']} raw to {d1['aud_dedup_rows']} unique audits), "
            f"`e_uprava_signs_of_life_2026.csv` ({d1['reg_raw_rows']} raw to {d1['reg_dedup_rows']} unique dwelling extracts), "
            f"`household_income_survey_blocks_2026.tsv` ({d2['blocks_raw_rows']} raw to {d2['blocks_dedup_rows']} unique building blocks), and "
            f"`municipal_utility_meters_2026.csv` ({d3['meters_raw_rows']} raw to {d3['meters_dedup_rows']} unique utility readings in physical units joined to {d3['dwellings_db']} dwellings in "
            f"`municipal_meter_registry_2026.sqlite`). Unrelated national releases (`slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, "
            f"and `public_library_circulation_2025.json`) fall outside Resolution DZ-RS-2026-418 scope and are excluded."
        ),
        "3. **How do the three empirical diagnostics confirm the filed methodology without observing CY 2027 outcomes?**",
        (
            f"   (a) In the 2024 and 2025 physical residency audits, the digital eUprava channel rotates the three signs-of-life indicators by {d1['arm_rotation_deg']:.2f} degrees "
            f"relative to municipal desk filings, and holding out 2025 yields a transfer MAE of {d1['bt25_mae_arm_em_pp']:.3f} percentage points for channel-stratified prior-shift EM "
            f"versus {d1['bt25_mae_arm_disc_pp']:.3f} percentage points for channel-stratified discriminative logit and {d1['bt25_mae_pooled_em_pp']:.3f} percentage points for pooled EM. "
            f"(b) Across the ten disclosure-protected building-block sizes (2 to 48 households), sample variance scales linearly with 1/n_b (R^2 = {d2['var_vs_inv_n_r2']['Zahodna Slovenija']:.5f} "
            f"and {d2['var_vs_inv_n_r2']['Vzhodna Slovenija']:.5f}) AND the third cumulant scales linearly with 1/n_b^2 (R^2 = {d2['k3_vs_inv_n2_r2']['Zahodna Slovenija']:.5f} "
            f"and {d2['k3_vs_inv_n2_r2']['Vzhodna Slovenija']:.5f}), while NIG n-fold convolution outperforms Gaussian random-effects CoS by {d2['delta_ll_nig_vs_gauss']['Zahodna Slovenija']:.1f} "
            f"and {d2['delta_ll_nig_vs_gauss']['Vzhodna Slovenija']:.1f} log-likelihood nats. "
            f"(c) In the three-utility physical consumption archive, the 8 x 8 Water-Heating bivariate joint-rank matrix displays a sharp rank-2 singular-value cliff (s2/s3 = {d3['svd_s2_over_s3']['Zahodna Slovenija']:.2f} "
            f"in Zahodna and {d3['svd_s2_over_s3']['Vzhodna Slovenija']:.2f} in Vzhodna), and the observed 3rd-order cross-moment ratio kappa ({d3['rank_kappa_m123']['Zahodna Slovenija']:.4f} "
            f"and {d3['rank_kappa_m123']['Vzhodna Slovenija']:.4f}) directly pins the distribution-free active occupancy shares while refuting parametric Gaussian mixtures."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Archive Conformance and Certified Frame Assembly",
        (
            "Read `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, and `cadastral_dwelling_frame_2027.xlsx`. "
            "Verify the 16 municipal clusters sum to exactly 420.0 thousand certified dwellings in Zahodna Slovenija (SI04) and 440.0 thousand in Vzhodna Slovenija (SI03), "
            "totaling 860.0 thousand dwellings nationwide. Deduplicate exact primary keys across all CSV and TSV files while retaining both ISO and Slovenian DD.MM.YYYY dates, "
            "join `municipal_utility_meters_2026.csv` to `municipal_meter_registry_2026.sqlite` by `meter_id`, and exclude the three unrelated national statistical releases."
        ),
        "",
        "### Independent step 1: Habitual Primary-Residence Share by NUTS-2 Treasury",
        (
            f"1. Deduplicate exact `audit_id` replays across `field_residency_audits_2024.csv` and `field_residency_audits_2025.csv` ({d1['aud_dedup_rows']} unique audits) "
            f"and exact `record_id` replays in `e_uprava_signs_of_life_2026.csv` ({d1['reg_dedup_rows']} unique 2026 dwelling extracts), parsing both ISO and Slovenian DD.MM.YYYY dates."
        ),
        (
            f"2. Stratify class-conditional three-indicator distributions separately for `MUNICIPAL_DESK` and `EUPRAVA_DIGITAL` because paperless digital filers rotate the "
            f"three-indicator mean-shift vector by {d1['arm_rotation_deg']:.2f} degrees relative to municipal desk filers (2026 digital adoption reaches "
            f"{d1['digital_share_2026']['Zahodna Slovenija']*100:.1f}% in Zahodna Slovenija vs {d1['digital_share_2026']['Vzhodna Slovenija']*100:.1f}% in Vzhodna Slovenija)."
        ),
        (
            f"3. Validate channel-stratified prior-shift EM on the held-out 2025 audits (MAE {d1['bt25_mae_arm_em_pp']:.3f} percentage points vs {d1['bt25_mae_arm_disc_pp']:.3f} percentage points "
            f"for discriminative logit and {d1['bt25_mae_pooled_em_pp']:.3f} percentage points for pooled EM) and solve the channel-stratified log-likelihood ratio EM per treasury on the 2026 population."
        ),
        (
            f"Result: **Zahodna Slovenija {z['primary_share_pct']:.2f}%** "
            f"(consistent band {sb['S1']['Zahodna Slovenija'][0]:.2f}% to {sb['S1']['Zahodna Slovenija'][1]:.2f}%) and "
            f"**Vzhodna Slovenija {e['primary_share_pct']:.2f}%** "
            f"(consistent band {sb['S1']['Vzhodna Slovenija'][0]:.2f}% to {sb['S1']['Vzhodna Slovenija'][1]:.2f}%)."
        ),
        "",
        "### Independent step 2: Non-Gaussian n-Fold Deconvolved Annual Household Entitlement",
        (
            f"1. Parse and deduplicate exact `block_id` replays in `household_income_survey_blocks_2026.tsv` ({d2['blocks_dedup_rows']} unique disclosure-protected building blocks "
            f"across sizes 2, 3, 4, 6, 8, 12, 16, 24, 36, and 48 households) and compute sample variance and third/fourth cumulants at each block size."
        ),
        (
            f"2. Verify multi-scale cumulant scaling: variance scales linearly with 1/n_b (R^2 = {d2['var_vs_inv_n_r2']['Zahodna Slovenija']:.5f} in Zahodna and "
            f"{d2['var_vs_inv_n_r2']['Vzhodna Slovenija']:.5f} in Vzhodna) while third cumulant scales linearly with 1/n_b^2 (R^2 = {d2['k3_vs_inv_n2_r2']['Zahodna Slovenija']:.5f} "
            f"and {d2['k3_vs_inv_n2_r2']['Vzhodna Slovenija']:.5f}), revealing strong opposite-sign individual skewness ({d2['skew_w_est']['Zahodna Slovenija']:.3f} vs "
            f"{d2['skew_w_est']['Vzhodna Slovenija']:+.3f}) camouflaged by central-limit averaging in larger blocks."
        ),
        (
            f"3. Fit the n-fold characteristic-function deconvolution model (NIG + Gaussian block effect via FFT MLE, beating Gaussian CoS by "
            f"{d2['delta_ll_nig_vs_gauss']['Zahodna Slovenija']:.1f} and {d2['delta_ll_nig_vs_gauss']['Vzhodna Slovenija']:.1f} log-likelihood nats) and invert the deconvolved "
            f"individual household CDF at EUR 35,000 ({fp_z['elig_share_pct']:.2f}% eligible in Zahodna and {fp_e['elig_share_pct']:.2f}% in Vzhodna) times the EUR 1,800 statutory annual grant."
        ),
        (
            f"Result: **Zahodna Slovenija EUR {z['entitlement_eur']:.2f} per household** (consistent band EUR {sb['S2']['Zahodna Slovenija'][0]:.2f} to EUR {sb['S2']['Zahodna Slovenija'][1]:.2f}) and "
            f"**Vzhodna Slovenija EUR {e['entitlement_eur']:.2f} per household** (consistent band EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f} to EUR {sb['S2']['Vzhodna Slovenija'][1]:.2f})."
        ),
        "",
        "### Independent step 3: Distribution-Free Three-View Active Dwelling Occupancy Share",
        (
            f"1. Deduplicate exact `reading_id` replays in `municipal_utility_meters_2026.csv` ({d3['meters_dedup_rows']} unique readings in physical water, heating, and electricity units) "
            f"and join by `meter_id` to `municipal_meter_registry_2026.sqlite` ({d3['dwellings_db']} dwellings) to form complete three-utility vectors (`WATER_SUPPLY`, `DISTRICT_HEATING`, `ELECTRIC_GRID`)."
        ),
        (
            f"2. Confirm strict unimodality on log-transformed utility consumption alongside a sharp rank-2 singular-value cliff in the 8 x 8 Water-Heating bivariate joint-rank matrix "
            f"(s2/s3 = {d3['svd_s2_over_s3']['Zahodna Slovenija']:.2f} in Zahodna and {d3['svd_s2_over_s3']['Vzhodna Slovenija']:.2f} in Vzhodna)."
        ),
        (
            f"3. Rank-transform each utility view to [0, 1] and solve the distribution-free binary conditional-independence model via nonparametric 8-bin three-view EM "
            f"(deterministic monotone linear bin initialization on [0.5, 1.5] vs [1.5, 0.5] with initial occupancy 0.72, verified invariant across independent random seeds), "
            f"cross-checked against rank-2 spectral tensor SVD, degree-24 Bernstein polynomial EM, smooth KDE EM, and the exact 3rd-order cross-moment ratio kappa "
            f"({d3['rank_kappa_m123']['Zahodna Slovenija']:.4f} and {d3['rank_kappa_m123']['Vzhodna Slovenija']:.4f})."
        ),
        (
            f"Result: **Zahodna Slovenija {z['active_occupancy_pct']:.2f}%** "
            f"(consistent band {sb['S3']['Zahodna Slovenija'][0]:.2f}% to {sb['S3']['Zahodna Slovenija'][1]:.2f}%) and "
            f"**Vzhodna Slovenija {e['active_occupancy_pct']:.2f}%** "
            f"(consistent band {sb['S3']['Vzhodna Slovenija'][0]:.2f}% to {sb['S3']['Vzhodna Slovenija'][1]:.2f}%)."
        ),
        "",
        "### Combine: Statutory Equalization Liability and Parliamentary Reserve Ceiling Tiers",
        (
            f"Applying the binding multiplicative identity from Resolution DZ-RS-2026-418: "
            f"Zahodna Slovenija combines 420.0 thousand dwellings x {z['primary_share_pct']:.2f}% primary-residence share x {z['active_occupancy_pct']:.2f}% active occupancy "
            f"= {z['eligible_households_k']:.2f} thousand eligible households, times EUR {z['entitlement_eur']:.2f} per household = **EUR {z['liability_eur_m']:.2f} million**, "
            f"placing Zahodna Slovenija cleanly inside **{z['tier_code']} ({z['tier_name']}, EUR 238.0 million to < EUR 290.0 million; statutory cap EUR {z['appropriation_cap_eur_m']:.1f} million)**. "
            f"Vzhodna Slovenija combines 440.0 thousand dwellings x {e['primary_share_pct']:.2f}% primary-residence share x {e['active_occupancy_pct']:.2f}% active occupancy "
            f"= {e['eligible_households_k']:.2f} thousand eligible households, times EUR {e['entitlement_eur']:.2f} per household = **EUR {e['liability_eur_m']:.2f} million**, "
            f"placing Vzhodna Slovenija cleanly inside **{e['tier_code']} ({e['tier_name']}, EUR 195.0 million to < EUR 238.0 million; statutory cap EUR {e['appropriation_cap_eur_m']:.1f} million)**. "
            f"Combined national equalization liability is **EUR {fig['national_liability_eur_m']:.2f} million** across **{fig['national_eligible_k']:.2f} thousand** eligible households."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "### Valid routes that reach the same answer",
        (
            f"1. **Primary-residence deconvolution:** Channel-stratified Gaussian EM (`{v['S1']['S1_v01_arm_gauss_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v01_arm_gauss_em']['Vzhodna Slovenija']:.2f}%`), "
            f"shared-covariance LDA EM (`{v['S1']['S1_v02_arm_lda_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v02_arm_lda_em']['Vzhodna Slovenija']:.2f}%`), "
            f"Saerens logistic EM (`{v['S1']['S1_v03_arm_saerens_logit_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v03_arm_saerens_logit_em']['Vzhodna Slovenija']:.2f}%`), "
            f"soft BBSE (`{v['S1']['S1_v04_arm_bbse_soft']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v04_arm_bbse_soft']['Vzhodna Slovenija']:.2f}%`), "
            f"probit EM (`{v['S1']['S1_v06_arm_probit_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v06_arm_probit_em']['Vzhodna Slovenija']:.2f}%`), "
            f"1%-winsorized EM (`{v['S1']['S1_v11_arm_trimmed_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v11_arm_trimmed_em']['Vzhodna Slovenija']:.2f}%`), "
            f"2024-only calibrated EM (`{v['S1']['S1_v10_arm_2024_only_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v10_arm_2024_only_em']['Vzhodna Slovenija']:.2f}%`), "
            f"and 1D LDA-projected histogram EM (`{v['S1']['S1_v12_arm_proj_hist_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v12_arm_proj_hist_em']['Vzhodna Slovenija']:.2f}%`) "
            "all agree tightly across both treasuries."
        ),
        (
            f"2. **Non-Gaussian n-fold entitlement deconvolution:** NIG + Normal n-fold FFT MLE (`EUR {v['S2']['S2_v01_nig_nfold_fft_mle']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v01_nig_nfold_fft_mle']['Vzhodna Slovenija']:.2f}`), "
            f"empirical characteristic-function matching (`EUR {v['S2']['S2_v03_nig_ecf_inversion']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v03_nig_ecf_inversion']['Vzhodna Slovenija']:.2f}`), "
            f"4-cumulant NIG method of moments (`EUR {v['S2']['S2_v05_nig_cumulant_mom']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v05_nig_cumulant_mom']['Vzhodna Slovenija']:.2f}`), "
            f"small/mid-block `n <= 16` NIG MLE (`EUR {v['S2']['S2_v06_nig_small_blocks_le16']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v06_nig_small_blocks_le16']['Vzhodna Slovenija']:.2f}`), "
            f"shifted/reflected Gamma + Normal n-fold FFT MLE (`EUR {v['S2']['S2_v09_gamma_nfold_fft_mle']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v09_gamma_nfold_fft_mle']['Vzhodna Slovenija']:.2f}`), "
            f"4-cumulant Johnson-SU (`EUR {v['S2']['S2_v10_johnsonsu_4cumulant']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v10_johnsonsu_4cumulant']['Vzhodna Slovenija']:.2f}`), "
            f"and Variance-Gamma + Normal n-fold FFT MLE (`EUR {v['S2']['S2_v11_vg_nfold_fft_mle']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v11_vg_nfold_fft_mle']['Vzhodna Slovenija']:.2f}`) "
            "all produce identical statutory tiers across distinct non-Gaussian deconvolution families."
        ),
        (
            f"3. **Distribution-free three-view occupancy deconvolution:** Nonparametric 8-bin EM (`{v['S3']['S3_v01_np3v_bin8_em']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v01_np3v_bin8_em']['Vzhodna Slovenija']:.2f}%`), "
            f"5-bin and 16-bin EM (`{v['S3']['S3_v02_np3v_bin5_em']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v02_np3v_bin5_em']['Vzhodna Slovenija']:.2f}%` and `{v['S3']['S3_v06_np3v_bin16_em']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v06_np3v_bin16_em']['Vzhodna Slovenija']:.2f}%`), "
            f"rank-2 spectral tensor SVD (`{v['S3']['S3_v07_spectral_svd_b8']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v07_spectral_svd_b8']['Vzhodna Slovenija']:.2f}%`), "
            f"reflected-kernel smooth KDE EM (`{v['S3']['S3_v09_benaglia_kde_npem']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v09_benaglia_kde_npem']['Vzhodna Slovenija']:.2f}%`), "
            f"degree-24 Bernstein polynomial EM (`{v['S3']['S3_v10_bernstein_npem']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v10_bernstein_npem']['Vzhodna Slovenija']:.2f}%`), "
            f"exact 3rd-order cross-moment ratio on ranks (`{v['S3']['S3_v11_mom3_rank_exact']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v11_mom3_rank_exact']['Vzhodna Slovenija']:.2f}%`), "
            f"and Lazarsfeld median binary inversion (`{v['S3']['S3_v12_lazarsfeld_q50']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v12_lazarsfeld_q50']['Vzhodna Slovenija']:.2f}%`) "
            "all preserve the filed reserve ceiling tiers (`Zahodna Tier III`, `Vzhodna Tier II`) with at least EUR "
            f"{fig['stability']['min_margin_eur_m']:.2f} million boundary headroom across every consistent pairing."
        ),
        "",
        "### Tempting wrong approaches",
        (
            f"1. **Gaussian or Lognormal random-effects change-of-support, block plug-in, or discriminative signs-of-life scoring:** Fitting Gaussian random-effects CoS (`Var = tau^2 + sigma^2 / n_b`) "
            f"yields EUR {rv['S2']['gauss_cos_mle']['Zahodna Slovenija']:.2f} per household in Zahodna ({sc['drop_s2_v6_gauss_cos']['Zahodna_tier']} at EUR {sc['drop_s2_v6_gauss_cos']['Zahodna_eur_m']:.2f} million) "
            f"and EUR {rv['S2']['gauss_cos_mle']['Vzhodna Slovenija']:.2f} per household in Vzhodna ({sc['drop_s2_v6_gauss_cos']['Vzhodna_tier']} at EUR {sc['drop_s2_v6_gauss_cos']['Vzhodna_eur_m']:.2f} million); "
            f"Lognormal CoS pushes Zahodna further to EUR {rv['S2']['lognormal_cos']['Zahodna Slovenija']:.2f} ({sc['drop_s2_v6_lognormal_cos']['Zahodna_tier']} at EUR {sc['drop_s2_v6_lognormal_cos']['Zahodna_eur_m']:.2f} million) "
            f"and Vzhodna to EUR {rv['S2']['lognormal_cos']['Vzhodna Slovenija']:.2f} ({sc['drop_s2_v6_lognormal_cos']['Vzhodna_tier']} at EUR {sc['drop_s2_v6_lognormal_cos']['Vzhodna_eur_m']:.2f} million); "
            f"Azzalini Skew-Normal CoS is capped below observed skewness ({sc['drop_s2_skewnormal_cos']['Zahodna_tier']} EUR {sc['drop_s2_skewnormal_cos']['Zahodna_eur_m']:.2f} million / "
            f"{sc['drop_s2_skewnormal_cos']['Vzhodna_tier']} EUR {sc['drop_s2_skewnormal_cos']['Vzhodna_eur_m']:.2f} million); direct block plug-in yields "
            f"{sc['drop_s2_naive_plugin']['Zahodna_tier']} (EUR {sc['drop_s2_naive_plugin']['Zahodna_eur_m']:.2f} million) and {sc['drop_s2_naive_plugin']['Vzhodna_tier']} (EUR {sc['drop_s2_naive_plugin']['Vzhodna_eur_m']:.2f} million), "
            f"and even smallest-block `n_b = 2` plug-in yields EUR {rv['S2']['small_blocks_n2']['Zahodna Slovenija']:.2f} / EUR {rv['S2']['small_blocks_n2']['Vzhodna Slovenija']:.2f} "
            f"({sc['drop_s2_small_n2']['Zahodna_tier']} EUR {sc['drop_s2_small_n2']['Zahodna_eur_m']:.2f} million / {sc['drop_s2_small_n2']['Vzhodna_tier']} EUR {sc['drop_s2_small_n2']['Vzhodna_eur_m']:.2f} million). "
            f"Likewise, 2025 treasury-and-channel-stratified discriminative logistic regression yields {rv['S1']['arm_disc_logit_2025']['Zahodna Slovenija']:.2f}% / {rv['S1']['arm_disc_logit_2025']['Vzhodna Slovenija']:.2f}% "
            f"(flipping Vzhodna to {sc['drop_s1_v6_2025_logit']['Vzhodna_tier']} at EUR {sc['drop_s1_v6_2025_logit']['Vzhodna_eur_m']:.2f} million), "
            f"treasury-and-channel logistic audit-year trend extrapolation yields {rv['S1']['arm_disc_year_extrap']['Zahodna Slovenija']:.2f}% / {rv['S1']['arm_disc_year_extrap']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s1_v5_year_extrap']['Zahodna_tier']} EUR {sc['drop_s1_v5_year_extrap']['Zahodna_eur_m']:.2f} million / {sc['drop_s1_v5_year_extrap']['Vzhodna_tier']} EUR {sc['drop_s1_v5_year_extrap']['Vzhodna_eur_m']:.2f} million), "
            f"and pooled Saerens prior-shift EM flips Zahodna to {sc['drop_s1_pooled_em']['Zahodna_tier']} (EUR {sc['drop_s1_pooled_em']['Zahodna_eur_m']:.2f} million). "
            "Both routes are ruled out by Resolution DZ-RS-2026-418 and by the empirical data checks showing third-cumulant 1/n_b^2 scaling, a massive NIG vs Gaussian n-fold log-likelihood advantage, and the 2024 to 2025 held-out audit transfer test."
        ),
        (
            f"2. **Parametric Gaussian mixtures (K = 2, 3, 4), power/quantile transforms, or positive-reading thresholds on physical utility meters:** "
            f"Log-scale 2-component diagonal GMM yields {rv['S3']['gmm_2_log_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_log_diag']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_v6_gmm_log_diag']['Zahodna_tier']} EUR {sc['drop_s3_v6_gmm_log_diag']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_v6_gmm_log_diag']['Vzhodna_tier']} EUR {sc['drop_s3_v6_gmm_log_diag']['Vzhodna_eur_m']:.2f} million), "
            f"Box-Cox and Yeo-Johnson diagonal GMM yield {rv['S3']['gmm_2_boxcox_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_boxcox_diag']['Vzhodna Slovenija']:.2f}% and "
            f"{rv['S3']['gmm_2_yeojohnson_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_yeojohnson_diag']['Vzhodna Slovenija']:.2f}%, "
            f"marginal QuantileTransformer(normal) + diagonal GMM yields {rv['S3']['gmm_2_quantile_normal_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_quantile_normal_diag']['Vzhodna Slovenija']:.2f}% "
            f"(flipping Zahodna to {sc['drop_s3_gmm_qt_diag']['Zahodna_tier']} at EUR {sc['drop_s3_gmm_qt_diag']['Zahodna_eur_m']:.2f} million and Vzhodna to {sc['drop_s3_gmm_qt_diag']['Vzhodna_tier']} at EUR {sc['drop_s3_gmm_qt_diag']['Vzhodna_eur_m']:.2f} million), "
            f"and 3-component or 4-component log GMM yield {rv['S3']['gmm_3_log_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_3_log_diag']['Vzhodna Slovenija']:.2f}% and "
            f"{rv['S3']['gmm_4_log_diag']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_4_log_diag']['Vzhodna Slovenija']:.2f}%; treating every positive reading as active inflates both treasuries to "
            f"{sc['drop_s3_any_nonzero']['Zahodna_tier']} (EUR {sc['drop_s3_any_nonzero']['Zahodna_eur_m']:.2f} million) and {sc['drop_s3_any_nonzero']['Vzhodna_tier']} (EUR {sc['drop_s3_any_nonzero']['Vzhodna_eur_m']:.2f} million). "
            "These parametric shortcuts are ruled out by the data check showing strict log-scale unimodality paired with a clean rank-2 joint-rank SVD cliff and consistent distribution-free three-view EM, Bernstein, KDE, spectral, and 3rd-order cross-moment estimates."
        ),
        "",
    ]

    out = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
