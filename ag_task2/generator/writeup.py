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
import re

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
    d2z = d2["treasury_stats"]["Zahodna Slovenija"]
    d2e = d2["treasury_stats"]["Vzhodna Slovenija"]
    d3z = d3["treasury_stats"]["Zahodna Slovenija"]
    d3e = d3["treasury_stats"]["Vzhodna Slovenija"]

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
            f"Assign **Zahodna Slovenija (SI04)** to **{z['tier_code']} ({z['tier_name']}, EUR 110.0 million to < EUR 185.0 million; "
            f"statutory cap EUR {z['appropriation_cap_eur_m']:.1f} million)** at a projected CY 2027 municipal housing equalization "
            f"liability of **EUR {z['liability_eur_m']:.2f} million**, and assign **Vzhodna Slovenija (SI03)** to "
            f"**{e['tier_code']} ({e['tier_name']}, EUR 185.0 million to < EUR 295.0 million; statutory cap EUR {e['appropriation_cap_eur_m']:.1f} million)** "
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
            f"EUR {fig['national_liability_eur_m']:.2f} | Tier II + Tier III | EUR {fig['national_appropriation_cap_eur_m']:.1f} |"
        ),
        "",
        (
            "Both treasury tier assignments remain completely stable across the full estimator sensitivity range spanning the documented consistent specifications under Resolution DZ-RS-2026-418: "
            f"Zahodna Slovenija sits EUR {z['headroom_to_nearest_band_eur_m']:.2f} million inside its EUR 110.0 million to EUR 185.0 million bracket "
            f"(sensitivity range EUR {z['variant_liability_min_eur_m']:.2f} million to EUR {z['variant_liability_max_eur_m']:.2f} million; "
            f"eligible households {z['variant_eligible_min_k']:.2f} thousand to {z['variant_eligible_max_k']:.2f} thousand), "
            f"and Vzhodna Slovenija sits EUR {e['headroom_to_nearest_band_eur_m']:.2f} million inside its EUR 185.0 million to EUR 295.0 million bracket "
            f"(sensitivity range EUR {e['variant_liability_min_eur_m']:.2f} million to EUR {e['variant_liability_max_eur_m']:.2f} million; "
            f"eligible households {e['variant_eligible_min_k']:.2f} thousand to {e['variant_eligible_max_k']:.2f} thousand). "
            "All live formulas, tables, and sensitivity ranges are filed in `slovenia_2027_housing_equalization_model.xlsx` and mirrored in `slovenia_2027_equalization_filing.json`."
        ),
        "",
        "## How is each model stumped?",
        "",
        "### Independent step 1: Habitual Primary-Residence Share by NUTS-2 Treasury",
        "",
        (
            f"**Where it fails.** Response 1 filed primary-residence shares of 90.433089% for Zahodna Slovenija and 86.764564% for Vzhodna Slovenija, "
            f"missing the golden estimates of {z['primary_share_pct']:.2f}% (band {sb['S1']['Zahodna Slovenija'][0]:.2f}% to {sb['S1']['Zahodna Slovenija'][1]:.2f}%) "
            f"and {e['primary_share_pct']:.2f}% (band {sb['S1']['Vzhodna Slovenija'][0]:.2f}% to {sb['S1']['Vzhodna Slovenija'][1]:.2f}%) by -5.66 percentage points and +15.95 percentage points. "
            'Response 1 correctly rejected a pooled classifier after noticing channel-specific slope differences, then "Fitted separate binary logistic regressions per treasury x channel on 2025 audits '
            'using postal_receipt_index, digital_tax_health_index and municipal_service_index" and averaged those 2025-calibrated probabilities across the 2026 signs-of-life population. '
            'Critically, Response 1 observed direct evidence of label shift in both years: it noted that "Vzhodna also has marked within-channel feature shifts, particularly digital tax-health and '
            'municipal-service indices" and reported that "2024 models evaluated on 2025 overpredict observed 2025 SI04 primary rates by 9.68 points in the desk channel (82.9296% observed vs about '
            '92.61% predicted) and 8.67 points in the digital channel (84.1912% vs 92.86%)". Rather than testing whether class-conditional proxy distributions stayed invariant under shifting priors, '
            'it dismissed the 2024 wave as "not a poolable current-regime estimate" and froze the 2025 discriminative intercepts, then confirmed its own biased point estimates with '
            '"A 500-replicate nonparametric audit bootstrap, holding the signs population fixed, gave 95% intervals" of 89.68% to 91.26% and 86.03% to 87.55%. '
            f"Holding the other two steps at golden values, Response 1's primary-residence share estimate alone pushes Vzhodna Slovenija to EUR {sc['drop_s1_v7_2025_logit']['Vzhodna_eur_m']:.2f} million (Tier IV instead of Tier III)."
        ),
        "",
        (
            "**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 defines PrimaryShare as the CY 2026 habitual primary-residence share evaluated across the full 2026 signs-of-life population, "
            f"which Response 1 read verbatim. All evidence sits openly across the {d1['aud_dedup_rows']:,} deduplicated physical audits in `field_residency_audits_2024.csv` and `field_residency_audits_2025.csv` "
            f"paired with the {d1['reg_dedup_rows']:,} deduplicated records in `e_uprava_signs_of_life_2026.csv`, with zero planted rows or hidden flags. Comparing 2024 and 2025 physical audits within each filing "
            f"channel shows that `EUPRAVA_DIGITAL` rotates the three-indicator mean-shift vector by {d1['arm_rotation_deg']:.2f} degrees relative to `MUNICIPAL_DESK`, while class-conditional distributions remain "
            "statistically invariant across 2024 and 2025 and only the regional residency prior changes. A held-out 2024-to-2025 transfer test directly verifies this without observing 2026 outcomes: "
            f"channel-stratified prior-shift EM achieves a transfer MAE of {d1['bt25_mae_arm_em_pp']:.3f} percentage points versus {d1['bt25_mae_arm_disc_pp']:.3f} percentage points for channel-stratified discriminative logistic regression."
        ),
        "",
        (
            "**Why it takes reasoning.** The obvious single repair after spotting label shift is to apply pooled prior-shift EM across all filings, yet ignoring the "
            f"{d1['arm_rotation_deg']:.2f} degree proxy rotation across filing channels (where digital adoption reaches {d1['digital_share_2026']['Zahodna Slovenija']*100:.1f}% in Zahodna Slovenija versus "
            f"{d1['digital_share_2026']['Vzhodna Slovenija']*100:.1f}% in Vzhodna Slovenija) yields {rv['S1']['pooled_saerens_em']['Zahodna Slovenija']:.2f}% in Zahodna Slovenija and "
            f"{rv['S1']['pooled_saerens_em']['Vzhodna Slovenija']:.2f}% in Vzhodna Slovenija, lifting 2024-to-2025 transfer MAE to {d1['bt25_mae_pooled_em_pp']:.3f} percentage points and flipping Zahodna Slovenija "
            f"to {sc['drop_s1_pooled_em']['Zahodna_tier']} at EUR {sc['drop_s1_pooled_em']['Zahodna_eur_m']:.2f} million. Conversely, stratifying a discriminative classifier by channel without prior-shift deconvolution "
            "locks in the 2025 audit priors and misclassifies Vzhodna Slovenija into Tier IV. Recovering the 2026 shares requires combining channel-specific class-conditional likelihood estimation with generative "
            "prior-shift deconvolution (EM, MLLS, or soft BBSE) per treasury on the 2026 signs-of-life archive."
        ),
        "",
        "### Independent step 2: Leave-Out Bias-Corrected Permanent Household Entitlement",
        "",
        (
            "**Where it fails.** Response 1 filed annual entitlements of EUR 650.925 per household in Zahodna Slovenija (36.1625% eligible, 5,786 of 16,000 households) and "
            f"EUR 1,208.3625 per household in Vzhodna Slovenija (67.13125% eligible, 10,741 of 16,000 households), missing the golden estimates of EUR {z['entitlement_eur']:.2f} per household "
            f"(band EUR {sb['S2']['Zahodna Slovenija'][0]:.2f} to EUR {sb['S2']['Zahodna Slovenija'][1]:.2f}) and EUR {e['entitlement_eur']:.2f} per household "
            f"(band EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f} to EUR {sb['S2']['Vzhodna Slovenija'][1]:.2f}) by +EUR 268.20 per household (+70.1%) and -EUR 288.52 per household (-19.3%). "
            'Response 1 stated that "Entitlement uses an AKM household/employer fixed-effects model per treasury on log income" and evaluated the statutory EUR 35,000 cutoff directly on the raw plug-in '
            'household fixed-effect estimates. In doing so, it printed the classic signature of sparse-graph limited-mobility variance inflation directly in its own output, reporting "SD(alpha) 0.295835" '
            'and "negative household-premium covariance -0.006939" in Zahodna Slovenija alongside "SD(alpha) 0.296896" and "covariance -0.008704" in Vzhodna Slovenija (and an unadjusted '
            '"residual log SD 0.188028" that ignores absorbed degrees of freedom in a two-year panel), yet never applied any limited-mobility bias correction. For sensitivity, it varied '
            '"Entitlement over a household bootstrap holding employer effects fixed", which freezes firm-effect estimation error at zero and resamples inflated individual estimates into narrow intervals '
            "(EUR 637.54 to EUR 664.76 and EUR 1,195.31 to EUR 1,221.19) more than EUR 200 away from the unbiased values. Holding the other two steps at golden values, Response 1's household entitlement "
            "estimate alone pushes Zahodna Slovenija to EUR 226.39 million (Tier III instead of Tier II)."
        ),
        "",
        (
            "**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 explicitly defines employer-standardized permanent income on a geometric-mean log-earnings scale at the employment-weighted regional "
            "geometric-average employer pay level, excluding employer-specific pay premia and single-year transitory fluctuations without arithmetic variance-smearing adjustment, and Response 1 applied every "
            f"normalization and zero-smearing convention verbatim. The econometric structure is visible across the entire {d2['panel_dedup_rows']:,}-row deduplicated panel in "
            f"`linked_household_employer_panel_2025_2026.tsv` ({d2z['n_workers']:,} households linked to {d2z['n_firms']:,} employers per treasury in a single 2-edge-connected mover graph with 0 bridges "
            f"and {d2z['n_movers']:,} and {d2e['n_movers']:,} movers). Because every household is observed for only two tax years across a sparse bipartite network, plug-in household fixed-effect variance "
            f"({d2z['var_a_plug']:.5f} in Zahodna Slovenija and {d2e['var_a_plug']:.5f} in Vzhodna Slovenija) is inflated {d2z['var_inflation_ratio']:.2f}x and {d2e['var_inflation_ratio']:.2f}x above "
            f"the unbiased permanent variance ({d2z['var_a_kss']:.5f} and {d2e['var_a_kss']:.5f}), flipping strong positive assortative matching ({d2z['corr_ap_kss']:+.3f} and {d2e['corr_ap_kss']:+.3f}) "
            f"into spurious negative plug-in correlations ({d2z['corr_ap_plug']:+.3f} and {d2e['corr_ap_plug']:+.3f}). Passing an individual estimate composed of roughly 80% noise through a nonlinear step "
            "threshold biases Zahodna Slovenija upward (mean above EUR 35,000) and Vzhodna Slovenija downward (mean below EUR 35,000)."
        ),
        "",
        (
            "**Why it takes reasoning.** The obvious first repair after noticing two-year noise is to subtract only the naive transitory variance term from plug-in variance, yet omitting the bipartite "
            f"firm-effect leverage covariance ({d2z['bias_psi_kss']:.5f} in Zahodna Slovenija and {d2e['bias_psi_kss']:.5f} in Vzhodna Slovenija) still leaves Zahodna Slovenija at "
            f"EUR {rv['S2']['akm_naive_half_sige2']['Zahodna Slovenija']:.2f} per household ({sc['drop_s2_akm_naive_half_sige2']['Zahodna_tier']} at EUR {sc['drop_s2_akm_naive_half_sige2']['Zahodna_eur_m']:.2f} million) "
            f"and Vzhodna Slovenija at EUR {rv['S2']['akm_naive_half_sige2']['Vzhodna Slovenija']:.2f} per household. Ridge-shrunk two-way fixed effects "
            f"(EUR {rv['S2']['akm_ridge_shrinkage']['Zahodna Slovenija']:.2f} and EUR {rv['S2']['akm_ridge_shrinkage']['Vzhodna Slovenija']:.2f} per household, flipping Zahodna Slovenija to "
            f"{sc['drop_s2_akm_ridge']['Zahodna_tier']} at EUR {sc['drop_s2_akm_ridge']['Zahodna_eur_m']:.2f} million), raw annual income (EUR {sc['drop_s2_raw_annual']['Zahodna_eur_m']:.2f} million), "
            f"and two-year household means (EUR {sc['drop_s2_hh_2yr_mean']['Zahodna_eur_m']:.2f} million) likewise fail. Recovering the true permanent eligibility shares requires exact quadratic-form "
            "limited-mobility bias correction (Kline-Saggio-Solvsten leave-out, Andrews exact trace, split-sample cross-fitting, heteroskedastic Empirical-Bayes marginal likelihood, or "
            "Bonhomme-Lamadon-Manresa grouped fixed effects)."
        ),
        "",
        "### Independent step 3: ICA-Unmixed Active Residential Dwelling Occupancy Share",
        "",
        (
            "**Where it fails.** Response 1 filed active occupancy shares of 90.928950% in Zahodna Slovenija and 80.032304% in Vzhodna Slovenija, missing the golden estimates of "
            f"{z['active_occupancy_pct']:.2f}% (band {sb['S3']['Zahodna Slovenija'][0]:.2f}% to {sb['S3']['Zahodna Slovenija'][1]:.2f}%) and "
            f"{e['active_occupancy_pct']:.2f}% (band {sb['S3']['Vzhodna Slovenija'][0]:.2f}% to {sb['S3']['Vzhodna Slovenija'][1]:.2f}%) by +4.75 percentage points and +22.19 percentage points. "
            'Rather than jointly modeling all three metered utilities, Response 1 declared that "Water was used as the primary occupancy measurement because it most directly tracks household activity; '
            'heat and electricity were retained for corroboration" ("rather than co-estimated"), and "Fitted four-component Gaussian mixtures separately per treasury to log10(water consumption - floor), '
            'selected by BIC, multiple restarts and strict convergence" using ad-hoc floors of 35 and 45 m3 per year and treating only the lowest of the four components as vacant or idle. '
            'Response 1 acknowledged that "Overlap is substantial" and that bootstrap resamples exposed "isolated lower modes under unrestricted starts showing real specification fragility", '
            "yet retained the water-only four-component mixture. Holding the other two steps at golden values, Response 1's active occupancy estimate alone pushes Vzhodna Slovenija to EUR 373.26 million "
            "(Tier IV instead of Tier III, above even the EUR 370.0 million cap)."
        ),
        "",
        (
            "**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 specifies that ActiveOcc is evaluated from the CY 2026 municipal water, district heating, and electricity metering archives, "
            f"all joined cleanly across {d3['meters_dedup_rows']:,} deduplicated readings in `municipal_utility_meters_2026.csv` and {d3['dwellings_db']:,} dwellings in `municipal_meter_registry_2026.sqlite`. "
            "Every continuous utility marginal is strictly unimodal on both physical and log scales because shared building-envelope size and heating-versus-electricity substitution confounders dominate "
            "individual meters, leaving log-water strongly correlated with log-heating (+0.66) and log-electricity (+0.75) even inside Response 1's own active-use group. In the joint three-utility log space, "
            "non-Gaussian Independent Component Analysis cleanly separates the two unimodal confounders from the unique strictly-positive bimodal residential occupancy component "
            f"({d3z['ica_sep_sigma']:.2f} sigma and {d3e['ica_sep_sigma']:.2f} sigma mode separation) while improving joint log-likelihood over full-covariance two-component Gaussian mixtures by "
            f"{d3z['delta_ll_ica_vs_gmm2']:.1f} nats in Zahodna Slovenija and {d3e['delta_ll_ica_vs_gmm2']:.1f} nats in Vzhodna Slovenija."
        ),
        "",
        (
            "**Why it takes reasoning.** Dropping two utilities for a univariate shifted-log mixture cannot identify occupancy from a unimodal marginal driven mostly by building size, while moving to "
            "standard three-utility clustering or latent-class tools still collapses: full-covariance two-component log GMM splits the heavy-tailed building-envelope factor and yields "
            f"{rv['S3']['gmm_2_log_full']['Zahodna Slovenija']:.2f}% and {rv['S3']['gmm_2_log_full']['Vzhodna Slovenija']:.2f}% ({sc['drop_s3_gmm_log_full']['Zahodna_tier']} at "
            f"EUR {sc['drop_s3_gmm_log_full']['Zahodna_eur_m']:.2f} million and {sc['drop_s3_gmm_log_full']['Vzhodna_tier']} at EUR {sc['drop_s3_gmm_log_full']['Vzhodna_eur_m']:.2f} million), "
            f"24-bin discrete latent class analysis leaves strong upper-class within-class water-heating residual correlation ({d3z['corr_wh_within_lca']:+.3f} and {d3e['corr_wh_within_lca']:+.3f}) "
            f"and yields {rv['S3']['discrete_lca_24bin_v7']['Zahodna Slovenija']:.2f}% and {rv['S3']['discrete_lca_24bin_v7']['Vzhodna Slovenija']:.2f}% ({sc['drop_s3_v7_24bin_lca']['Zahodna_tier']} at "
            f"EUR {sc['drop_s3_v7_24bin_lca']['Zahodna_eur_m']:.2f} million and {sc['drop_s3_v7_24bin_lca']['Vzhodna_tier']} at EUR {sc['drop_s3_v7_24bin_lca']['Vzhodna_eur_m']:.2f} million), "
            f"and Yeo-Johnson ({rv['S3']['gmm_2_yeojohnson_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_yeojohnson_full']['Vzhodna Slovenija']:.2f}%) or Quantile-Normal "
            f"({rv['S3']['gmm_2_quantile_normal_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_quantile_normal_full']['Vzhodna Slovenija']:.2f}%) full Gaussian mixtures still miss both treasuries by "
            "17 to 47 percentage points. Unmixing the non-orthogonal linear sources requires higher-order non-Gaussian blind source separation (FastICA, JADE fourth-order cumulant joint diagonalization, "
            "or minimum-mutual-information ICA) across all three physical utilities followed by reading off the upper occupied mode share."
        ),
        "",
        "### Summary of Independence",
        "",
        (
            "Response 1 conformed every archive cleanly and built both requested deliverables, yet missed all three independent hard steps (Independent step 1, Independent step 2, and Independent step 3) "
            'and made none of the three analytical judgments required. Combining its three distorted components led Response 1 to commit that "Zahodna Slovenija requires Tier III (Expanded Reserve); '
            f'Vzhodna Slovenija requires Tier IV (Emergency Reserve)." (projected liabilities of EUR 224.81 million and EUR 369.20 million versus golden Tier II at EUR {z["liability_eur_m"]:.2f} million '
            f'and Tier III at EUR {e["liability_eur_m"]:.2f} million). Every loss stemmed strictly from deep methodological shortcuts rather than a misread statutory rule, a missed cleaning step, or a '
            "planted defect, and fixing any one or even any two of Response 1's three independent errors still leaves at least one regional reserve tier misclassified."
        ),
        "",
        "## Supplementary Questions",
        "",
        "1. **Why does Vzhodna Slovenija require Tier III (EUR 269.77 million) while Zahodna Slovenija requires Tier II (EUR 133.11 million) despite Zahodna carrying nearly double the eligible resident household count?**",
        (
            f"   In the 2025 to 2026 linked household-employer panel ({d2['panel_dedup_rows']} deduplicated household-year rows across {d2z['n_workers']} households and {d2z['n_firms']} employers per treasury), "
            f"plug-in two-way fixed effects suffer massive sparse-graph limited-mobility variance inflation: plug-in worker-effect variance ({d2z['var_a_plug']:.5f} in Zahodna and {d2e['var_a_plug']:.5f} in Vzhodna) "
            f"is inflated {d2z['var_inflation_ratio']:.2f}x and {d2e['var_inflation_ratio']:.2f}x above the Kline-Saggio-Solvsten (2020) leave-out unbiased permanent variance "
            f"({d2z['var_a_kss']:.5f} and {d2e['var_a_kss']:.5f}), flipping the assortative household-employer correlation from strongly positive ({d2z['corr_ap_kss']:+.3f} and {d2e['corr_ap_kss']:+.3f}) "
            f"to spurious negative plug-in values ({d2z['corr_ap_plug']:+.3f} and {d2e['corr_ap_plug']:+.3f}). "
            f"Because Zahodna's geometric mean permanent income (EUR {d2z['mu_alpha_eur']:.2f}) sits above the EUR 35,000 threshold while Vzhodna's (EUR {d2e['mu_alpha_eur']:.2f}) sits below it, "
            f"variance inflation pushes plug-in AKM eligibility dramatically too high in Zahodna (EUR {rv['S2']['akm_plugin_norm']['Zahodna Slovenija']:.2f} vs true EUR {z['entitlement_eur']:.2f} per household) "
            f"and dramatically too low in Vzhodna (EUR {rv['S2']['akm_plugin_norm']['Vzhodna Slovenija']:.2f} vs true EUR {e['entitlement_eur']:.2f} per household). "
            f"Under unbiased permanent dispersion, Vzhodna's {d2e['elig_share_kss_pct']:.2f}% eligibility rate (EUR {e['entitlement_eur']:.2f} per household) across {e['eligible_households_k']:.2f} thousand households "
            f"generates EUR {e['liability_eur_m']:.2f} million (Tier III), whereas Zahodna's {d2z['elig_share_kss_pct']:.2f}% eligibility rate (EUR {z['entitlement_eur']:.2f} per household) across "
            f"{z['eligible_households_k']:.2f} thousand households generates EUR {z['liability_eur_m']:.2f} million (Tier II)."
        ),
        "2. **Which archive conformance and scope rules govern the 2027 filing?**",
        (
            f"   Exact primary-key deduplication removes replay transmissions across all four tabular extracts without dropping Slovenian DD.MM.YYYY dates: "
            f"`field_residency_audits_2024.csv` plus `field_residency_audits_2025.csv` ({d1['aud_raw_rows']} raw to {d1['aud_dedup_rows']} unique audits), "
            f"`e_uprava_signs_of_life_2026.csv` ({d1['reg_raw_rows']} raw to {d1['reg_dedup_rows']} unique dwelling extracts), "
            f"`linked_household_employer_panel_2025_2026.tsv` ({d2['panel_raw_rows']} raw to {d2['panel_dedup_rows']} unique household-year records, forming a single 2-edge-connected mover graph per treasury with 0 bridges), "
            f"and `municipal_utility_meters_2026.csv` ({d3['meters_raw_rows']} raw to {d3['meters_dedup_rows']} unique utility readings in physical units joined to {d3['dwellings_db']} dwellings in "
            f"`municipal_meter_registry_2026.sqlite`). Unrelated national releases (`slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, "
            f"and `public_library_circulation_2025.json`) fall outside Resolution DZ-RS-2026-418 scope and are excluded."
        ),
        "3. **How do the three empirical diagnostics confirm the filed methodology without observing CY 2027 outcomes?**",
        (
            f"   (a) In the 2024 and 2025 physical residency audits, the digital eUprava channel rotates the three signs-of-life indicators by {d1['arm_rotation_deg']:.2f} degrees "
            f"relative to municipal desk filings, and holding out 2025 yields a transfer MAE of {d1['bt25_mae_arm_em_pp']:.3f} percentage points for channel-stratified prior-shift EM "
            f"versus {d1['bt25_mae_arm_disc_pp']:.3f} percentage points for channel-stratified discriminative logit and {d1['bt25_mae_pooled_em_pp']:.3f} percentage points for pooled EM. "
            f"(b) In the sparse linked household-employer panel ({d2z['n_movers']} and {d2e['n_movers']} movers across {d2z['n_firms']} employers per treasury), "
            f"plug-in AKM exhibits spurious negative assortative correlation ({d2z['corr_ap_plug']:+.3f} and {d2e['corr_ap_plug']:+.3f}) and {d2z['var_inflation_ratio']:.2f}x / {d2e['var_inflation_ratio']:.2f}x "
            f"variance inflation, whereas exact leave-out (KSS) and exact trace (Andrews) corrections remove both transitory noise ({d2z['bias_eps_kss']:.5f} / {d2e['bias_eps_kss']:.5f}) "
            f"and bipartite graph-leverage error ({d2z['bias_psi_kss']:.5f} / {d2e['bias_psi_kss']:.5f}) to recover strong positive assortative matching ({d2z['corr_ap_kss']:+.3f} / {d2e['corr_ap_kss']:+.3f}). "
            f"(c) In the three-utility physical consumption archive, all three log-meter marginals are strictly unimodal, 24-bin discrete LCA leaves strong upper-class within-class water-heating residual correlation "
            f"({d3z['corr_wh_within_lca']:+.3f} in Zahodna and {d3e['corr_wh_within_lca']:+.3f} in Vzhodna; class-weighted average {d3z['corr_wh_within_lca_weighted']:+.3f} and {d3e['corr_wh_within_lca_weighted']:+.3f}, "
            f"directly refuting conditional independence), and non-Gaussian ICA unmixes a unique strictly-positive bimodal "
            f"occupancy source ({d3z['ica_sep_sigma']:.2f} sigma and {d3e['ica_sep_sigma']:.2f} sigma mode separation) while beating full-covariance 2-component GMM by "
            f"{d3z['delta_ll_ica_vs_gmm2']:.1f} and {d3e['delta_ll_ica_vs_gmm2']:.1f} log-likelihood nats."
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
        "### Independent step 2: Leave-Out Bias-Corrected Permanent Household Entitlement",
        (
            f"1. Parse and deduplicate exact `panel_record_id` replays in `linked_household_employer_panel_2025_2026.tsv` ({d2['panel_dedup_rows']} unique household-year observations covering "
            f"{d2z['n_workers']} households and {d2z['n_firms']} employers per treasury across tax years 2025 and 2026) and verify each treasury's bipartite mover network forms a single 2-edge-connected component with 0 bridges "
            f"({d2z['n_movers']} movers in Zahodna, {d2e['n_movers']} in Vzhodna)."
        ),
        (
            f"2. Fit the additive log-earnings two-way fixed-effects model (`log(income) = alpha_i + psi_j + eps_it`, normalized to regional average employer differential `E[psi] = 0`) and apply the exact "
            f"Kline-Saggio-Solvsten (2020) leave-out quadratic-form bias correction. Subtracting both transitory noise variance ({d2z['bias_eps_kss']:.5f} / {d2e['bias_eps_kss']:.5f}) and bipartite firm-FE leverage error "
            f"({d2z['bias_psi_kss']:.5f} / {d2e['bias_psi_kss']:.5f}) lowers plug-in variance ({d2z['var_a_plug']:.5f} / {d2e['var_a_plug']:.5f}) to unbiased permanent variance "
            f"({d2z['var_a_kss']:.5f} / {d2e['var_a_kss']:.5f}) and corrects the assortative correlation from {d2z['corr_ap_plug']:+.3f} / {d2e['corr_ap_plug']:+.3f} to {d2z['corr_ap_kss']:+.3f} / {d2e['corr_ap_kss']:+.3f}."
        ),
        (
            f"3. Evaluate each treasury's employer-standardized permanent log-income distribution at the statutory EUR 35,000 adequacy threshold "
            f"({d2z['elig_share_kss_pct']:.2f}% eligible in Zahodna and {d2e['elig_share_kss_pct']:.2f}% in Vzhodna) and multiply by the EUR 1,800 annual grant."
        ),
        (
            f"Result: **Zahodna Slovenija EUR {z['entitlement_eur']:.2f} per household** (consistent band EUR {sb['S2']['Zahodna Slovenija'][0]:.2f} to EUR {sb['S2']['Zahodna Slovenija'][1]:.2f}) and "
            f"**Vzhodna Slovenija EUR {e['entitlement_eur']:.2f} per household** (consistent band EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f} to EUR {sb['S2']['Vzhodna Slovenija'][1]:.2f})."
        ),
        "",
        "### Independent step 3: ICA-Unmixed Active Residential Dwelling Occupancy Share",
        (
            f"1. Deduplicate exact `reading_id` replays in `municipal_utility_meters_2026.csv` ({d3['meters_dedup_rows']} unique readings in physical water, heating, and electricity units) "
            f"and join by `meter_id` to `municipal_meter_registry_2026.sqlite` ({d3['dwellings_db']} dwellings) to form complete three-utility log-consumption vectors (`WATER_SUPPLY`, `DISTRICT_HEATING`, `ELECTRIC_GRID`)."
        ),
        (
            f"2. Confirm that all three log-utility marginals are strictly unimodal and that discrete conditional-independence clustering fails residual independence "
            f"(upper-class within-class water-heating correlation {d3z['corr_wh_within_lca']:+.3f} in Zahodna and {d3e['corr_wh_within_lca']:+.3f} in Vzhodna; class-weighted average {d3z['corr_wh_within_lca_weighted']:+.3f} and {d3e['corr_wh_within_lca_weighted']:+.3f}), "
            "reflecting shared continuous non-Gaussian building-envelope and heating-electrification confounders."
        ),
        (
            f"3. Apply non-Gaussian Independent Component Analysis (`FastICA` with `logcosh` contrast, fixed `random_state=0`, verified invariant across independent seeds and against `exp`/`cube`, JADE 4th-order cumulant joint diagonalization, and RADICAL minimum-mutual-information unmixing) "
            f"to recover the unique strictly-positive bimodal occupancy source ({d3z['ica_sep_sigma']:.2f} sigma and {d3e['ica_sep_sigma']:.2f} sigma separation; ICA product log-likelihood beats full-covariance 2-component GMM by "
            f"{d3z['delta_ll_ica_vs_gmm2']:.1f} and {d3e['delta_ll_ica_vs_gmm2']:.1f} nats) and read off the upper occupied mode weight via 1D 2-component GMM (`random_state=0`)."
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
            f"placing Zahodna Slovenija cleanly inside **{z['tier_code']} ({z['tier_name']}, EUR 110.0 million to < EUR 185.0 million; statutory cap EUR {z['appropriation_cap_eur_m']:.1f} million)**. "
            f"Vzhodna Slovenija combines 440.0 thousand dwellings x {e['primary_share_pct']:.2f}% primary-residence share x {e['active_occupancy_pct']:.2f}% active occupancy "
            f"= {e['eligible_households_k']:.2f} thousand eligible households, times EUR {e['entitlement_eur']:.2f} per household = **EUR {e['liability_eur_m']:.2f} million**, "
            f"placing Vzhodna Slovenija cleanly inside **{e['tier_code']} ({e['tier_name']}, EUR 185.0 million to < EUR 295.0 million; statutory cap EUR {e['appropriation_cap_eur_m']:.1f} million)**. "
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
            f"winsorized EM (`{v['S1']['S1_v11_arm_trimmed_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v11_arm_trimmed_em']['Vzhodna Slovenija']:.2f}%`), "
            f"2024-only calibrated EM (`{v['S1']['S1_v10_arm_2024_only_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v10_arm_2024_only_em']['Vzhodna Slovenija']:.2f}%`), "
            f"and 1D LDA-projected histogram EM (`{v['S1']['S1_v12_arm_proj_hist_em']['Zahodna Slovenija']:.2f}%` / `{v['S1']['S1_v12_arm_proj_hist_em']['Vzhodna Slovenija']:.2f}%`) "
            "all agree tightly across both treasuries."
        ),
        (
            f"2. **Bipartite permanent-income entitlement deconvolution:** KSS (2020) leave-out AKM (`EUR {v['S2']['S2_v01_kss_leaveout_akm']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v01_kss_leaveout_akm']['Vzhodna Slovenija']:.2f}`), "
            f"Andrews et al. (2008) exact trace correction (`EUR {v['S2']['S2_v02_andrews_exact_trace_akm']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v02_andrews_exact_trace_akm']['Vzhodna Slovenija']:.2f}`), "
            f"Rademacher Hutchinson trace probes (`EUR {v['S2']['S2_v04_andrews_hutchinson_mc']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v04_andrews_hutchinson_mc']['Vzhodna Slovenija']:.2f}`), "
            f"Johnson-Lindenstrauss projected KSS (`EUR {v['S2']['S2_v05_kss_jlt_proj_akm']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v05_kss_jlt_proj_akm']['Vzhodna Slovenija']:.2f}`), "
            f"split-sample cross-fitted mover AKM (`EUR {v['S2']['S2_v06_split_sample_crossfit']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v06_split_sample_crossfit']['Vzhodna Slovenija']:.2f}`; "
            f"20 random 50/50 mover splits drawn from standalone `numpy.random.default_rng` with integer seeds {d2['split_sample_seeds'][0]} for Zahodna and {d2['split_sample_seeds'][1]} for Vzhodna), "
            f"worker-level heteroskedastic Empirical-Bayes MLE (`EUR {v['S2']['S2_v07_eb_hetero_var_mle']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v07_eb_hetero_var_mle']['Vzhodna Slovenija']:.2f}`), "
            f"and Bonhomme-Lamadon-Manresa grouped FE (`EUR {v['S2']['S2_v10_blm_grouped_fe_k14']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v10_blm_grouped_fe_k14']['Vzhodna Slovenija']:.2f}` and `EUR {v['S2']['S2_v12_blm_grouped_fe_k20']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v12_blm_grouped_fe_k20']['Vzhodna Slovenija']:.2f}`) "
            "all produce identical statutory tiers across distinct limited-mobility correction families."
        ),
        (
            f"3. **Non-Gaussian ICA occupancy unmixing:** FastICA (`logcosh` + 1D GMM: `{v['S3']['S3_v01_fastica_logcosh_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v01_fastica_logcosh_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"`exp`: `{v['S3']['S3_v02_fastica_exp_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v02_fastica_exp_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"`cube`: `{v['S3']['S3_v03_fastica_cube_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v03_fastica_cube_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"deflation: `{v['S3']['S3_v08_fastica_deflation_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v08_fastica_deflation_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"winsorized: `{v['S3']['S3_v09_fastica_trimmed_1pct_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v09_fastica_trimmed_1pct_gmm']['Vzhodna Slovenija']:.2f}%`), "
            f"JADE 4th-order cumulant joint diagonalization (`{v['S3']['S3_v04_jade_4th_cumulant_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v04_jade_4th_cumulant_gmm']['Vzhodna Slovenija']:.2f}%`, KDE valley `{v['S3']['S3_v06_jade_kde_valley']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v06_jade_kde_valley']['Vzhodna Slovenija']:.2f}%`), "
            f"RADICAL minimum-mutual-information ICA (`{v['S3']['S3_v10_radical_min_mi_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v10_radical_min_mi_gmm']['Vzhodna Slovenija']:.2f}%`), "
            f"and 1D KDE valley or Otsu threshold cutoffs (`{v['S3']['S3_v05_fastica_logcosh_kde_valley']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v05_fastica_logcosh_kde_valley']['Vzhodna Slovenija']:.2f}%` and "
            f"`{v['S3']['S3_v07_fastica_logcosh_otsu']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v07_fastica_logcosh_otsu']['Vzhodna Slovenija']:.2f}%`) "
            "all preserve the filed reserve ceiling tiers (`Zahodna Tier II`, `Vzhodna Tier III`) with at least EUR "
            f"{fig['stability']['min_margin_eur_m']:.2f} million boundary headroom across every consistent pairing."
        ),
        "",
        "### Tempting wrong approaches",
        (
            f"1. **Plug-in two-way FE, naive noise subtraction, crossed random effects, raw income, or discriminative signs-of-life scoring:** Plug-in AKM OLS "
            f"yields EUR {rv['S2']['akm_plugin_norm']['Zahodna Slovenija']:.2f} per household in Zahodna ({sc['drop_s2_akm_plugin_norm']['Zahodna_tier']} at EUR {sc['drop_s2_akm_plugin_norm']['Zahodna_eur_m']:.2f} million) "
            f"and EUR {rv['S2']['akm_plugin_norm']['Vzhodna Slovenija']:.2f} per household in Vzhodna ({sc['drop_s2_akm_plugin_norm']['Vzhodna_tier']} at EUR {sc['drop_s2_akm_plugin_norm']['Vzhodna_eur_m']:.2f} million); "
            f"subtracting only naive transitory variance `sigma_eps^2 / 2` omits bipartite graph-leverage error and still pushes Zahodna to EUR {rv['S2']['akm_naive_half_sige2']['Zahodna Slovenija']:.2f} "
            f"({sc['drop_s2_akm_naive_half_sige2']['Zahodna_tier']} at EUR {sc['drop_s2_akm_naive_half_sige2']['Zahodna_eur_m']:.2f} million); "
            f"exact crossed random-effects REML imposing zero worker-employer covariance dumps positive assortative matching into employer variance ({d2z['var_p_reml']:.4f} in Zahodna and {d2e['var_p_reml']:.4f} in Vzhodna), "
            f"shrinks permanent worker variance to {d2z['var_a_reml']:.4f} / {d2e['var_a_reml']:.4f}, and yields EUR {rv['S2']['crossed_reml_cov0']['Zahodna Slovenija']:.2f} / "
            f"EUR {rv['S2']['crossed_reml_cov0']['Vzhodna Slovenija']:.2f} per household ({sc['drop_s2_crossed_reml_cov0']['Zahodna_tier']} EUR {sc['drop_s2_crossed_reml_cov0']['Zahodna_eur_m']:.2f} million / "
            f"{sc['drop_s2_crossed_reml_cov0']['Vzhodna_tier']} EUR {sc['drop_s2_crossed_reml_cov0']['Vzhodna_eur_m']:.2f} million), directly refuted by the empirical coworker-vs-mover Hausman test "
            f"(coworker covariance {d2z['cov_coworker']:.4f} / {d2e['cov_coworker']:.4f} versus KSS mover-identified employer variance {d2z['var_p_kss']:.4f} / {d2e['var_p_kss']:.4f}); "
            f"and raw annual income, two-year household means, or Ridge-shrunk AKM all flip Zahodna into Tier III (EUR {sc['drop_s2_raw_annual']['Zahodna_eur_m']:.2f} million, "
            f"EUR {sc['drop_s2_hh_2yr_mean']['Zahodna_eur_m']:.2f} million, and EUR {sc['drop_s2_akm_ridge']['Zahodna_eur_m']:.2f} million). "
            f"Likewise, 2025 treasury-and-channel discriminative logistic regression yields {rv['S1']['arm_disc_logit_2025']['Zahodna Slovenija']:.2f}% / {rv['S1']['arm_disc_logit_2025']['Vzhodna Slovenija']:.2f}% "
            f"(flipping Vzhodna to {sc['drop_s1_v7_2025_logit']['Vzhodna_tier']} at EUR {sc['drop_s1_v7_2025_logit']['Vzhodna_eur_m']:.2f} million), "
            f"audit-year trend extrapolation yields {rv['S1']['arm_disc_year_extrap']['Zahodna Slovenija']:.2f}% / {rv['S1']['arm_disc_year_extrap']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s1_v5_year_extrap']['Zahodna_tier']} EUR {sc['drop_s1_v5_year_extrap']['Zahodna_eur_m']:.2f} million / {sc['drop_s1_v5_year_extrap']['Vzhodna_tier']} EUR {sc['drop_s1_v5_year_extrap']['Vzhodna_eur_m']:.2f} million), "
            f"and pooled prior-shift EM without channel stratification flips Zahodna to {sc['drop_s1_pooled_em']['Zahodna_tier']} (EUR {sc['drop_s1_pooled_em']['Zahodna_eur_m']:.2f} million). "
            "All these routes are ruled out by Resolution DZ-RS-2026-418 and by the data checks showing the plug-in assortative correlation sign flip, bipartite leverage variance inflation, the coworker-vs-mover Hausman test, and the 2024 to 2025 held-out audit transfer test."
        ),
        (
            f"2. **Univariate water-only mixtures, 3D Gaussian mixtures (K = 2, 3, 4), K-Means, PCA whitening, marginal power/quantile transforms, or discrete conditional-independence LCA on utility meters:** "
            f"Dropping district heating and electricity to fit a 1D 4-component GMM on `log10(water - floor)` with unstated floors ({d3['water_1d_floors_m3'][0]} / {d3['water_1d_floors_m3'][1]} m3/yr) "
            f"yields {rv['S3']['water_1d_4gmm_run1']['Zahodna Slovenija']:.2f}% / {rv['S3']['water_1d_4gmm_run1']['Vzhodna Slovenija']:.2f}%, flipping Vzhodna to "
            f"{sc['drop_s3_water_1d_4gmm_run1']['Vzhodna_tier']} at EUR {sc['drop_s3_water_1d_4gmm_run1']['Vzhodna_eur_m']:.2f} million, and is ruled out because Resolution DZ-RS-2026-418 requires all three metered utilities and 1D log-water is strictly unimodal; "
            f"full-covariance 2-component log GMM splits the heavy-tailed building-envelope confounder and yields {rv['S3']['gmm_2_log_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_log_full']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_gmm_log_full']['Zahodna_tier']} EUR {sc['drop_s3_gmm_log_full']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_gmm_log_full']['Vzhodna_tier']} EUR {sc['drop_s3_gmm_log_full']['Vzhodna_eur_m']:.2f} million); "
            f"24-bin discrete latent class analysis yields {rv['S3']['discrete_lca_24bin_v7']['Zahodna Slovenija']:.2f}% / {rv['S3']['discrete_lca_24bin_v7']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_v7_24bin_lca']['Zahodna_tier']} EUR {sc['drop_s3_v7_24bin_lca']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_v7_24bin_lca']['Vzhodna_tier']} EUR {sc['drop_s3_v7_24bin_lca']['Vzhodna_eur_m']:.2f} million); "
            f"Yeo-Johnson and Quantile-Normal full GMM yield {rv['S3']['gmm_2_yeojohnson_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_yeojohnson_full']['Vzhodna Slovenija']:.2f}% and "
            f"{rv['S3']['gmm_2_quantile_normal_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_quantile_normal_full']['Vzhodna Slovenija']:.2f}%; "
            f"PCA-whitened diagonal GMM places the upper-consumption cluster at {rv['S3']['pca_whitened_gmm_diag']['Zahodna Slovenija']:.2f}% (n_init = 1 to 5) to "
            f"{rv['S3']['pca_whitened_gmm_diag_n10']['Zahodna Slovenija']:.2f}% (n_init = 10) in Zahodna ({sc['drop_s3_pca_white_gmm']['Zahodna_tier']} EUR {sc['drop_s3_pca_white_gmm']['Zahodna_eur_m']:.2f} million to "
            f"EUR {sc['drop_s3_pca_white_gmm_n10']['Zahodna_eur_m']:.2f} million) and {rv['S3']['pca_whitened_gmm_diag']['Vzhodna Slovenija']:.2f}% in Vzhodna; "
            f"and treating every positive reading as occupied inflates Vzhodna to {sc['drop_s3_any_nonzero']['Vzhodna_tier']} (EUR {sc['drop_s3_any_nonzero']['Vzhodna_eur_m']:.2f} million). "
            "All univariate, clustering, and LCA shortcuts are ruled out by Resolution DZ-RS-2026-418 and by the data check showing strong residual within-class water-heating correlation and the massive log-likelihood gain of non-Gaussian ICA unmixing over Gaussian mixtures."
        ),
        "",
    ]

    out = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    run1_path = os.path.join(TASK_DIR, "runs", "v8_run1.md")
    if os.path.exists(run1_path):
        run1_norm = re.sub(r"\s+", " ", open(run1_path, encoding="utf-8").read().replace("\u2019", "'").replace("\u2018", "'"))
        stump_match = re.search(r"^## How is each model stumped\?\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
        assert stump_match is not None, "Missing How is each model stumped? block!"
        stump_block = stump_match.group(1)
        quotes = re.findall(r'"([^"\n]{12,}?)"', stump_block)
        assert len(quotes) >= 10, f"Expected >= 10 verbatim Response 1 quotes, found {len(quotes)}"
        for q in quotes:
            q_norm = re.sub(r"\s+", " ", q).strip(" .,;:")
            assert q_norm in run1_norm, f"Stump quote not found verbatim in runs/v8_run1.md: {q_norm!r}"
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
