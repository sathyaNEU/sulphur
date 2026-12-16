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
    iv = d3["inspection_validation"]
    ms = iv["method_summary"]
    bmap = {b["inspection_block_id"]: b for b in iv["blocks"]}
    b_z1, b_z2, b_z3 = bmap["BLK-SI04-01"], bmap["BLK-SI04-02"], bmap["BLK-SI04-03"]
    b_e1, b_e2, b_e3 = bmap["BLK-SI03-01"], bmap["BLK-SI03-02"], bmap["BLK-SI03-03"]

    nat_prim = fig["national_weighted_primary_pct"]
    nat_occ = fig["national_weighted_occupancy_pct"]
    nat_ent = fig["national_weighted_entitlement_eur"]

    pipe_path = os.path.join(TASK_DIR, "pipeline.json")
    active_runs = []
    if os.path.exists(pipe_path):
        pj = json.load(open(pipe_path, encoding="utf-8"))
        active_runs = (pj.get("runs") or {}).get("files") or []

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
            f"National primary-residence share ({nat_prim:.2f}%) and active occupancy ({nat_occ:.2f}%) in the rollup row are certified dwelling-weighted averages across the 860.0 thousand national stock "
            f"({z['dwellings_k']:.1f} thousand Zahodna and {e['dwellings_k']:.1f} thousand Vzhodna), while national eligible households ({fig['national_eligible_k']:.2f} thousand) "
            f"and liability (EUR {fig['national_liability_eur_m']:.2f} million) equal the exact sum of the two independent treasury filings. "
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
    ]

    if active_runs:
        r1_path = os.path.join(TASK_DIR, active_runs[0])
        if os.path.exists(r1_path):
            r1_text = open(r1_path, encoding="utf-8").read()
            r1_norm = re.sub(r"\s+", " ", r1_text)

            def _q(phrase):
                assert re.sub(r"\s+", " ", phrase) in r1_norm, f"Quote not found verbatim in {active_runs[0]}: {phrase!r}"
                return f'"{phrase}"'

            # Compute exact single-step counterfactual liabilities on Response 1's actual filed numbers
            r1_s1_z, r1_s1_e = 90.433089, 86.764564
            r1_s2_z, r1_s2_e = 655.7625, 1205.8875
            r1_s3_z, r1_s3_e = 87.682007, 73.168364
            for tok in ("90.433089%", "86.764564%", "655.7625", "1,205.8875", "87.682007%", "73.168364%", "218.390487", "336.841198"):
                assert tok in r1_text, f"Response 1 figure {tok!r} missing from {active_runs[0]}"
            cf_s1_e_liab = e["dwellings_k"] * (r1_s1_e / 100.0) * (e["active_occupancy_pct"] / 100.0) * e["entitlement_eur"] / 1000.0
            cf_s2_z_liab = z["dwellings_k"] * (z["primary_share_pct"] / 100.0) * (z["active_occupancy_pct"] / 100.0) * r1_s2_z / 1000.0
            cf_s3_e_liab = e["dwellings_k"] * (e["primary_share_pct"] / 100.0) * (r1_s3_e / 100.0) * e["entitlement_eur"] / 1000.0
            s1_z_diff = r1_s1_z - z["primary_share_pct"]
            s1_e_diff = r1_s1_e - e["primary_share_pct"]
            s2_z_diff = r1_s2_z - z["entitlement_eur"]
            s2_z_pct = 100.0 * s2_z_diff / z["entitlement_eur"]
            s2_e_diff = r1_s2_e - e["entitlement_eur"]
            s2_e_pct = 100.0 * s2_e_diff / e["entitlement_eur"]
            s3_e_diff = r1_s3_e - e["active_occupancy_pct"]
            s3_z_margin_hi = sb["S3"]["Zahodna Slovenija"][1] - r1_s3_z

            q_s1_fit = _q("fitted unpenalized treasury-by-channel logistic models on the 2025 verified field audits, separately for the EUPRAVA digital and municipal-desk channels, using postal-receipt, digital tax/health and municipal-service indices")
            q_s1_shift = _q("This is the latest-year regime because audits showed a structural shift, especially Zahodna Slovenija: verified non-residence prevalence moved from 3.2750% in 2024 to 16.8417% in 2025, while channel/covariate distributions differ sharply between audits and signs")
            q_s1_auc = _q("Five-fold cross-validation AUC was about 0.91-0.96 and municipality indicators did not improve log loss")
            q_s1_boot = _q("Bootstrap: 200 record resamples of 2025 audits with signs fixed, yielding the 2.5th-97.5th percentile ranges above")

            q_s2_fit = _q("estimated a two-way household/employer AKM fixed-effects model on log annual equivalized income by sparse least-squares solution, with a 2026 year intercept")
            q_s2_perm = _q("permanent household log income is the two-year mean after removing employer premia and the year term, i.e. income at the regional weighted-average employer pay level; exponentiated directly without arithmetic variance smearing")
            q_s2_stress = _q("Stress spans CY 2026 year-level, equal-weight employer centring, and single-year employer-adjusted specifications")

            q_s3_fit = _q("Within municipality, winsorized the 1st/99th percentile tails, standardized features, whitened with principal components, and fitted full-covariance Gaussian mixtures, selecting the vacant component by proximity to the independently verified vacant/low-load profile from the Ljubljana and Maribor vacancy blocks; active occupancy is one minus that component weight; municipality estimates were weighted to certified cadastral stock.")
            q_s3_z = _q("Zahodna Slovenija log-feature K4 gave mean absolute block error 2.38 percentage points (maximum 6.89) versus 5.56 (maximum 10.10) raw-feature K4; filed log K4 stock-weighted ActiveOcc = 87.682007%.")
            q_s3_e = _q("Vzhodna Slovenija raw-feature K4 gave 5.12 (maximum 8.51) versus 10.51 (maximum 25.93) log-feature K4; filed raw K4 = 73.168364%.")
            q_s3_overfit = _q("Selection on three blocks per treasury carries over-fit risk, mitigated but not eliminated by five-start diagnostics and retained grid sensitivity.")

            lines.extend([
                "## How is each model stumped?",
                "",
                "### Independent step 1: Habitual Primary-Residence Share by NUTS-2 Treasury",
                "",
                (
                    f"**Where it fails.** Response 1 filed primary-residence shares of 90.433089% for Zahodna Slovenija and 86.764564% for Vzhodna Slovenija, "
                    f"missing the golden estimates of {z['primary_share_pct']:.2f}% (band {sb['S1']['Zahodna Slovenija'][0]:.2f}% to {sb['S1']['Zahodna Slovenija'][1]:.2f}%) "
                    f"and {e['primary_share_pct']:.2f}% (band {sb['S1']['Vzhodna Slovenija'][0]:.2f}% to {sb['S1']['Vzhodna Slovenija'][1]:.2f}%) "
                    f"by {s1_z_diff:+.2f} percentage points and {s1_e_diff:+.2f} percentage points. Response 1 {q_s1_fit} and averaged those 2025-calibrated discriminative probabilities "
                    f"across the 2026 signs-of-life archive. Although Response 1 directly observed the prior shift in the audits, writing {q_s1_shift}, "
                    f"it never tested whether class-conditional proxy distributions stayed invariant across years. Instead, it froze the 2025 discriminative intercepts, "
                    f"validated in-sample fit by noting {q_s1_auc}, and confirmed its biased estimates with a fixed-signs audit bootstrap ({q_s1_boot}) "
                    f"spanning 89.660454% to 91.069149% and 86.082372% to 87.453302%. Holding the other two steps at golden values, Response 1's primary-residence share estimate alone "
                    f"pushes Vzhodna Slovenija to EUR {cf_s1_e_liab:.2f} million (Tier IV instead of Tier III)."
                ),
                "",
                (
                    f"**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 defines PrimaryShare as the CY 2026 habitual primary-residence share evaluated across the full 2026 signs-of-life population, "
                    f"which Response 1 read verbatim. All evidence sits openly across all {d1['aud_dedup_rows']} deduplicated physical audits in `field_residency_audits_2024.csv` and `field_residency_audits_2025.csv` "
                    f"paired with all {d1['reg_dedup_rows']} deduplicated dwelling extracts in `e_uprava_signs_of_life_2026.csv`, with no planted rows or hidden indicators. "
                    f"Comparing the 2024 and 2025 physical audits within each filing channel shows that `EUPRAVA_DIGITAL` rotates the three-indicator mean-shift vector by {d1['arm_rotation_deg']:.2f} degrees "
                    f"relative to `MUNICIPAL_DESK`, while class-conditional proxy distributions remain statistically invariant across years and only the regional residency prior shifts. "
                    f"A held-out 2024-to-2025 transfer test directly verifies this without observing 2026 outcomes: channel-stratified generative prior-shift EM achieves a transfer MAE of {d1['bt25_mae_arm_em_pp']:.3f} percentage points "
                    f"compared with {d1['bt25_mae_arm_disc_pp']:.3f} percentage points for channel-stratified discriminative logistic regression."
                ),
                "",
                (
                    f"**Why it takes reasoning.** The obvious single repair after recognizing label shift is to run pooled prior-shift EM across all filings, "
                    f"yet ignoring the {d1['arm_rotation_deg']:.2f} degree channel proxy rotation (where 2026 digital adoption reaches {d1['digital_share_2026']['Zahodna Slovenija']*100:.1f}% in Zahodna Slovenija "
                    f"versus {d1['digital_share_2026']['Vzhodna Slovenija']*100:.1f}% in Vzhodna Slovenija) yields {rv['S1']['pooled_saerens_em']['Zahodna Slovenija']:.2f}% in Zahodna Slovenija and "
                    f"{rv['S1']['pooled_saerens_em']['Vzhodna Slovenija']:.2f}% in Vzhodna Slovenija, raising the 2024-to-2025 transfer MAE to {d1['bt25_mae_pooled_em_pp']:.3f} percentage points and "
                    f"flipping Zahodna Slovenija to {sc['drop_s1_pooled_em']['Zahodna_tier']} at EUR {sc['drop_s1_pooled_em']['Zahodna_eur_m']:.2f} million. "
                    f"Conversely, stratifying a discriminative classifier by channel without prior-shift deconvolution locks in the 2025 audit priors and misclassifies Vzhodna Slovenija into Tier IV. "
                    f"Recovering the 2026 shares requires combining channel-specific class-conditional likelihood modeling with generative prior-shift deconvolution (EM, MLLS, or soft BBSE) per treasury on the 2026 signs-of-life records."
                ),
                "",
                "### Independent step 2: Leave-Out Bias-Corrected Permanent Household Entitlement",
                "",
                (
                    f"**Where it fails.** Response 1 filed annual entitlements of EUR 655.7625 per household in Zahodna Slovenija (36.43125% eligible, 5,829 of 16,000 panel households) "
                    f"and EUR 1,205.8875 per household in Vzhodna Slovenija (66.99375% eligible, 10,719 of 16,000 panel households), missing the golden estimates of EUR {z['entitlement_eur']:.2f} per household "
                    f"(band EUR {sb['S2']['Zahodna Slovenija'][0]:.2f} to EUR {sb['S2']['Zahodna Slovenija'][1]:.2f}) and EUR {e['entitlement_eur']:.2f} per household "
                    f"(band EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f} to EUR {sb['S2']['Vzhodna Slovenija'][1]:.2f}) by {s2_z_diff:+.2f} EUR per household ({s2_z_pct:+.1f}%) "
                    f"and {s2_e_diff:+.2f} EUR per household ({s2_e_pct:+.1f}%). Response 1 {q_s2_fit} and treated {q_s2_perm}, then evaluated the statutory EUR 35,000 cutoff directly on the noisy plug-in household fixed effects. "
                    f"For sensitivity, it varied only nuisance conventions ({q_s2_stress}), producing tight plug-in intervals of EUR 634.9500 to EUR 659.9250 and EUR 1,205.8875 to EUR 1,234.5750 "
                    f"that sit more than EUR 230 away from the unbiased estimates. Holding the other two steps at golden values, Response 1's entitlement estimate alone pushes Zahodna Slovenija to EUR {cf_s2_z_liab:.2f} million (Tier III instead of Tier II)."
                ),
                "",
                (
                    f"**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 explicitly defines employer-standardized permanent income on a geometric-mean log-earnings scale at the employment-weighted regional geometric-average employer pay level, "
                    f"excluding employer-specific pay premia and single-year transitory fluctuations without arithmetic variance-smearing adjustment, and Response 1 followed every normalization and zero-smearing convention verbatim. "
                    f"The econometric bias runs across all {d2['panel_dedup_rows']} deduplicated household-year observations in `linked_household_employer_panel_2025_2026.tsv` "
                    f"({d2z['n_workers']} households linked to {d2z['n_firms']} employers per treasury in a single 2-edge-connected mover graph with 0 bridges and {d2z['n_movers']} and {d2e['n_movers']} movers). "
                    f"Because each household is observed for only two tax years on a sparse bipartite network, plug-in household fixed-effect variance ({d2z['var_a_plug']:.5f} in Zahodna Slovenija and {d2e['var_a_plug']:.5f} in Vzhodna Slovenija) "
                    f"is inflated {d2z['var_inflation_ratio']:.2f}x and {d2e['var_inflation_ratio']:.2f}x above the unbiased permanent variance ({d2z['var_a_kss']:.5f} and {d2e['var_a_kss']:.5f}), "
                    f"flipping true positive assortative matching ({d2z['corr_ap_kss']:+.3f} and {d2e['corr_ap_kss']:+.3f}) into spurious negative plug-in correlations ({d2z['corr_ap_plug']:+.3f} and {d2e['corr_ap_plug']:+.3f}). "
                    f"Passing an individual estimate composed of roughly 80% noise through the nonlinear step threshold biases Zahodna Slovenija upward (geometric mean EUR {d2z['mu_alpha_eur']:.2f} above EUR 35,000) "
                    f"and Vzhodna Slovenija downward (geometric mean EUR {d2e['mu_alpha_eur']:.2f} below EUR 35,000)."
                ),
                "",
                (
                    f"**Why it takes reasoning.** The obvious first repair after spotting two-year noise is to subtract only naive transitory variance from plug-in variance, "
                    f"yet omitting the bipartite firm-effect leverage error ({d2z['bias_psi_kss']:.5f} in Zahodna Slovenija and {d2e['bias_psi_kss']:.5f} in Vzhodna Slovenija) still leaves Zahodna Slovenija at "
                    f"EUR {rv['S2']['akm_naive_half_sige2']['Zahodna Slovenija']:.2f} per household ({sc['drop_s2_akm_naive_half_sige2']['Zahodna_tier']} at EUR {sc['drop_s2_akm_naive_half_sige2']['Zahodna_eur_m']:.2f} million) "
                    f"and Vzhodna Slovenija at EUR {rv['S2']['akm_naive_half_sige2']['Vzhodna Slovenija']:.2f} per household. "
                    f"Ridge-shrunk two-way fixed effects (EUR {rv['S2']['akm_ridge_shrinkage']['Zahodna Slovenija']:.2f} and EUR {rv['S2']['akm_ridge_shrinkage']['Vzhodna Slovenija']:.2f} per household) also flip Zahodna Slovenija to "
                    f"{sc['drop_s2_akm_ridge']['Zahodna_tier']} (EUR {sc['drop_s2_akm_ridge']['Zahodna_eur_m']:.2f} million), while exact crossed random-effects REML imposing zero household-employer covariance dumps positive assortative matching "
                    f"into employer variance ({d2z['var_p_reml']:.4f} and {d2e['var_p_reml']:.4f}), shrinks permanent worker variance to {d2z['var_a_reml']:.4f} and {d2e['var_a_reml']:.4f}, and yields "
                    f"EUR {rv['S2']['crossed_reml_cov0']['Zahodna Slovenija']:.2f} and EUR {rv['S2']['crossed_reml_cov0']['Vzhodna Slovenija']:.2f} per household, flipping Zahodna Slovenija to "
                    f"{sc['drop_s2_crossed_reml_cov0']['Zahodna_tier']} (EUR {sc['drop_s2_crossed_reml_cov0']['Zahodna_eur_m']:.2f} million) and failing the empirical coworker-vs-mover Hausman test "
                    f"(coworker covariance {d2z['cov_coworker']:.4f} and {d2e['cov_coworker']:.4f} versus KSS mover-identified employer variance {d2z['var_p_kss']:.4f} and {d2e['var_p_kss']:.4f}). "
                    f"Recovering the true permanent eligibility shares requires exact limited-mobility quadratic-form bias correction (Kline-Saggio-Solvsten leave-out, Andrews exact trace, split-sample cross-fitting, "
                    f"heteroskedastic Empirical-Bayes marginal likelihood, or Bonhomme-Lamadon-Manresa grouped fixed effects)."
                ),
                "",
                "### Independent step 3: ICA-Unmixed Active Residential Dwelling Occupancy Share",
                "",
                (
                    f"**Where it fails.** Response 1 filed active occupancy shares of 87.682007% in Zahodna Slovenija and 73.168364% in Vzhodna Slovenija, "
                    f"missing Vzhodna Slovenija's golden estimate of {e['active_occupancy_pct']:.2f}% (band {sb['S3']['Vzhodna Slovenija'][0]:.2f}% to {sb['S3']['Vzhodna Slovenija'][1]:.2f}%) "
                    f"by {s3_e_diff:+.2f} percentage points while landing Zahodna Slovenija {s3_z_margin_hi:.2f} percentage points inside the upper edge of its golden band of "
                    f"{sb['S3']['Zahodna Slovenija'][0]:.2f}% to {sb['S3']['Zahodna Slovenija'][1]:.2f}% (golden {z['active_occupancy_pct']:.2f}%) purely as an artifact of low true Zahodna vacancy. "
                    f"Response 1 wrote: {q_s3_fit} Tuning K=4 and switching feature transformations across identical-schema treasuries on just three inspection blocks per treasury, it reported {q_s3_z} and {q_s3_e} "
                    f"Even its entire K3 to K5 Vzhodna sensitivity grid (71.073703% to 79.558891%) sits more than 11.6 percentage points above Vzhodna Slovenija's band, and Response 1 itself conceded {q_s3_overfit} "
                    f"Because a single low-envelope vacant Gaussian cannot cover Vzhodna Slovenija's vacant stock stretched along the heavy-tailed building-envelope confounder, large-envelope vacant dwellings leak into clusters Response 1 labels 100% active. "
                    f"Holding the other two steps at golden values, Response 1's active occupancy estimate alone pushes Vzhodna Slovenija to EUR {cf_s3_e_liab:.2f} million (Tier IV instead of Tier III)."
                ),
                "",
                (
                    f"**Why it's fair.** Resolution DZ-RS-2026-418 Section 2 explicitly defines ActiveOcc as the proportion of registered dwellings physically lived in during CY 2026, "
                    f"states that positive base building water, frost-protection heating, and standby electrical loads do not establish active occupancy, and ties evaluation across the full three-utility metering archive to "
                    f"`municipal_occupancy_inspections_2026.json`, which Response 1 read verbatim. All evidence sits openly across {d3['meters_dedup_rows']} deduplicated readings in `municipal_utility_meters_2026.csv` "
                    f"joined to {d3['dwellings_db']} dwellings in `municipal_meter_registry_2026.sqlite`, alongside the {iv['block_count']} purposive municipal field verification blocks "
                    f"({iv['total_inspected_dwellings']} dwellings: {iv['total_verified_occupied']} verified occupied and {iv['total_verified_vacant_idle']} verified vacant or idle). "
                    f"All three utility marginals are strictly unimodal on both physical and log scales because shared non-Gaussian building-envelope and thermal-load confounders dominate individual meters. "
                    f"In joint three-utility log space, non-Gaussian Independent Component Analysis recovers the unique strictly-positive bimodal residential occupancy component ({d3z['ica_sep_sigma']:.2f} sigma and {d3e['ica_sep_sigma']:.2f} sigma mode separation), "
                    f"beats full-covariance two-component Gaussian mixtures by {d3z['delta_ll_ica_vs_gmm2']:.1f} and {d3e['delta_ll_ica_vs_gmm2']:.1f} log-likelihood nats, and reproduces all {iv['block_count']} physical verification blocks "
                    f"with MAE {ms['ica_fastica_logcosh']['mae_pp']:.2f} percentage points and maximum error {ms['ica_fastica_logcosh']['max_err_pp']:.2f} percentage points (compared with Response 1's 2.38 pp and 5.12 pp MAE and 6.89 pp and 8.51 pp maximum errors)."
                ),
                "",
                (
                    f"**Why it takes reasoning.** Standard clustering, linear-residual, and latent-class repairs all collapse on the {iv['block_count']} field blocks and flip statutory tiers: "
                    f"treating all positive meters as active yields 100.00% and 100.00% ({ms['all_active']['mae_pp']:.2f} pp MAE, Vzhodna {sc['drop_s3_any_nonzero']['Vzhodna_tier']} EUR {sc['drop_s3_any_nonzero']['Vzhodna_eur_m']:.2f} million); "
                    f"OLS log-water residual 1D GMM yields {rv['S3']['ols_water_resid_1dgmm']['Zahodna Slovenija']:.2f}% and {rv['S3']['ols_water_resid_1dgmm']['Vzhodna Slovenija']:.2f}% "
                    f"({ms['ols_water_resid_1dgmm']['mae_pp']:.2f} pp MAE, {sc['drop_s3_ols_water_resid']['Zahodna_tier']} EUR {sc['drop_s3_ols_water_resid']['Zahodna_eur_m']:.2f} million and "
                    f"{sc['drop_s3_ols_water_resid']['Vzhodna_tier']} EUR {sc['drop_s3_ols_water_resid']['Vzhodna_eur_m']:.2f} million); "
                    f"1D GMM on PC2 yields {rv['S3']['pc2_1dgmm']['Zahodna Slovenija']:.2f}% and {rv['S3']['pc2_1dgmm']['Vzhodna Slovenija']:.2f}% ({ms['pc2_1dgmm']['mae_pp']:.2f} pp MAE, Zahodna {sc['drop_s3_pc2_1dgmm']['Zahodna_tier']} EUR {sc['drop_s3_pc2_1dgmm']['Zahodna_eur_m']:.2f} million); "
                    f"3D full-covariance two-component GMM fails under both polarities (upper-active {rv['S3']['gmm_2_log_full']['Zahodna Slovenija']:.2f}% and {rv['S3']['gmm_2_log_full']['Vzhodna Slovenija']:.2f}%, "
                    f"{ms['gmm_2_log_full_upper']['mae_pp']:.2f} pp MAE, {sc['drop_s3_gmm_log_full']['Zahodna_tier']} EUR {sc['drop_s3_gmm_log_full']['Zahodna_eur_m']:.2f} million; "
                    f"lower-active {rv['S3']['gmm_2_log_full_lower']['Zahodna Slovenija']:.2f}% and {rv['S3']['gmm_2_log_full_lower']['Vzhodna Slovenija']:.2f}%, {ms['gmm_2_log_full_lower']['mae_pp']:.2f} pp MAE, "
                    f"{sc['drop_s3_gmm_log_full_lower']['Zahodna_tier']} EUR {sc['drop_s3_gmm_log_full_lower']['Zahodna_eur_m']:.2f} million); "
                    f"24-bin discrete LCA leaves upper-class within-class water-heating correlation at {d3z['corr_wh_within_lca']:+.3f} and {d3e['corr_wh_within_lca']:+.3f} and yields "
                    f"{rv['S3']['discrete_lca_24bin_v7']['Zahodna Slovenija']:.2f}% and {rv['S3']['discrete_lca_24bin_v7']['Vzhodna Slovenija']:.2f}% ({ms['discrete_lca_24bin_v7']['mae_pp']:.2f} pp MAE, "
                    f"{sc['drop_s3_v7_24bin_lca']['Zahodna_tier']} EUR {sc['drop_s3_v7_24bin_lca']['Zahodna_eur_m']:.2f} million); and fitting K=4 Gaussian mixtures with a 1-minus-vacant-cluster rule fails to unmix the non-orthogonal confounders, "
                    f"leaking large-envelope vacant units into active clusters and flipping Vzhodna to Tier IV. Unmixing the non-orthogonal linear sources requires higher-order non-Gaussian blind source separation "
                    f"(FastICA, JADE fourth-order cumulant joint diagonalization, or RADICAL minimum-mutual-information ICA) across all three log-utilities, verified against the {iv['block_count']} field inspection blocks."
                ),
                "",
                "### Summary of Steps Made",
                "",
                (
                    f"In single-response mode, Response 1 completed archive conformance cleanly but made zero of the three independent hard steps: "
                    f"it missed Independent step 1, Independent step 2, and Independent step 3 (landing Zahodna Slovenija's Step 3 occupancy inside the upper band edge while missing Vzhodna Slovenija by {s3_e_diff:+.2f} percentage points), "
                    f"causing both statutory reserve tiers to fail strictly for analytical reasons rather than a misread or planted detail "
                    f"(committed Zahodna Tier III at EUR 218.390487 million and Vzhodna Tier IV at EUR 336.841198 million versus golden "
                    f"Zahodna {z['tier_code']} at EUR {z['liability_eur_m']:.2f} million and Vzhodna {e['tier_code']} at EUR {e['liability_eur_m']:.2f} million)."
                ),
                "",
            ])

    lines.extend([
        "## Supplementary Questions",
        "",
        f"1. **Why does Vzhodna Slovenija require Tier III (EUR {e['liability_eur_m']:.2f} million) while Zahodna Slovenija requires Tier II (EUR {z['liability_eur_m']:.2f} million) despite Zahodna carrying nearly double the eligible resident household count?**",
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
            f"`municipal_meter_registry_2026.sqlite`). In addition, `municipal_occupancy_inspections_2026.json` supplies {iv['block_count']} purposive block-aggregated municipal housing-inspectorate "
            f"field verification blocks ({iv['total_inspected_dwellings']} dwellings matched by `dwelling_id` to `municipal_meter_registry_2026.sqlite`: {iv['total_verified_occupied']} verified occupied and "
            f"{iv['total_verified_vacant_idle']} verified vacant or idle). Unrelated national releases (`slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, "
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
            f"{d3z['delta_ll_ica_vs_gmm2']:.1f} and {d3e['delta_ll_ica_vs_gmm2']:.1f} log-likelihood nats. Crucially, joining the {iv['block_count']} municipal field verification blocks in "
            f"`municipal_occupancy_inspections_2026.json` ({iv['total_inspected_dwellings']} dwellings: {iv['total_verified_occupied']} occupied, {iv['total_verified_vacant_idle']} vacant or idle) "
            f"confirms both Resolution DZ-RS-2026-418 Section 2's base-load vacancy rule (vacant-majority blocks `BLK-SI04-01` in Ljubljana at {b_z1['verified_occupancy_pct']:.2f}% occupied and "
            f"`BLK-SI03-01` in Maribor at {b_e1['verified_occupancy_pct']:.2f}% occupied still average {b_z1['mean_water_m3']:.2f} m3 / {b_z1['mean_heat_mwh']:.2f} MWh / {b_z1['mean_elec_kwh']:.1f} kWh and "
            f"{b_e1['mean_water_m3']:.2f} m3 / {b_e1['mean_heat_mwh']:.2f} MWh / {b_e1['mean_elec_kwh']:.1f} kWh) and the physical meaning of the unmixed ICA occupancy mode: FastICA matches all "
            f"{iv['block_count']} field blocks with MAE {ms['ica_fastica_logcosh']['mae_pp']:.2f} pp (max error {ms['ica_fastica_logcosh']['max_err_pp']:.2f} pp; JADE MAE {ms['ica_jade']['mae_pp']:.2f} pp; "
            f"RADICAL MAE {ms['ica_radical']['mae_pp']:.2f} pp), whereas all-active ({ms['all_active']['mae_pp']:.2f} pp MAE), OLS log-water residual 1D GMM ({ms['ols_water_resid_1dgmm']['mae_pp']:.2f} pp MAE), "
            f"principal component 1D GMM ({ms['pc2_1dgmm']['mae_pp']:.2f} pp MAE on PC2), 3D full-covariance GMM2 upper-active ({ms['gmm_2_log_full_upper']['mae_pp']:.2f} pp MAE) "
            f"and lower-active ({ms['gmm_2_log_full_lower']['mae_pp']:.2f} pp MAE), and 24-bin discrete LCA ({ms['discrete_lca_24bin_v7']['mae_pp']:.2f} pp MAE) fail the field blocks decisively."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Archive Conformance and Certified Frame Assembly",
        (
            "Read `Parliamentary_Resolution_2027_Housing_Equalization.pdf`, `statutory_appropriation_bands_2027.json`, `cadastral_dwelling_frame_2027.xlsx`, and `municipal_occupancy_inspections_2026.json`. "
            "Verify the 16 municipal clusters sum to exactly 420.0 thousand certified dwellings in Zahodna Slovenija (SI04) and 440.0 thousand in Vzhodna Slovenija (SI03), "
            "totaling 860.0 thousand dwellings nationwide. Deduplicate exact primary keys across all CSV and TSV files while retaining both ISO and Slovenian DD.MM.YYYY dates, "
            "join `municipal_utility_meters_2026.csv` to `municipal_meter_registry_2026.sqlite` by `meter_id`, match the 6 municipal field verification blocks in `municipal_occupancy_inspections_2026.json` "
            "to `municipal_meter_registry_2026.sqlite` by `dwelling_id`, and exclude the three unrelated national statistical releases."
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
            "reflecting shared continuous non-Gaussian building-envelope and thermal-load confounders alongside positive base building utility load in unoccupied premises under Resolution DZ-RS-2026-418 Section 2."
        ),
        (
            f"3. Apply non-Gaussian Independent Component Analysis (`FastICA` with `logcosh` contrast, fixed `random_state=0`, verified invariant across independent seeds and against `exp`/`cube`, JADE 4th-order cumulant joint diagonalization, and RADICAL minimum-mutual-information unmixing) "
            f"to recover the unique strictly-positive bimodal occupancy source ({d3z['ica_sep_sigma']:.2f} sigma and {d3e['ica_sep_sigma']:.2f} sigma separation; ICA product log-likelihood beats full-covariance 2-component GMM by "
            f"{d3z['delta_ll_ica_vs_gmm2']:.1f} and {d3e['delta_ll_ica_vs_gmm2']:.1f} nats) and read off the upper occupied mode weight via 1D 2-component GMM (`random_state=0`)."
        ),
        (
            f"4. Tie the latent upper/lower occupancy modes directly to physical residential occupancy using the {iv['block_count']} municipal housing-inspectorate field verification blocks in "
            f"`municipal_occupancy_inspections_2026.json` ({iv['total_inspected_dwellings']} dwellings: {iv['total_verified_occupied']} verified occupied, {iv['total_verified_vacant_idle']} verified vacant or idle). "
            f"FastICA posterior probabilities reproduce all {iv['block_count']} block occupancy rates with MAE {ms['ica_fastica_logcosh']['mae_pp']:.2f} pp (max error {ms['ica_fastica_logcosh']['max_err_pp']:.2f} pp): "
            f"Ljubljana `BLK-SI04-01` {b_z1['ica_pred_pct']:.2f}% vs {b_z1['verified_occupancy_pct']:.2f}% verified, Kranj `BLK-SI04-02` {b_z2['ica_pred_pct']:.2f}% vs {b_z2['verified_occupancy_pct']:.2f}%, "
            f"Koper `BLK-SI04-03` {b_z3['ica_pred_pct']:.2f}% vs {b_z3['verified_occupancy_pct']:.2f}%, Maribor `BLK-SI03-01` {b_e1['ica_pred_pct']:.2f}% vs {b_e1['verified_occupancy_pct']:.2f}%, "
            f"Celje `BLK-SI03-02` {b_e2['ica_pred_pct']:.2f}% vs {b_e2['verified_occupancy_pct']:.2f}%, and Novo mesto `BLK-SI03-03` {b_e3['ica_pred_pct']:.2f}% vs {b_e3['verified_occupancy_pct']:.2f}%."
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
            f"per-treasury audit-calibrated channel-stratified EM (`{d1['per_treasury_arm_gauss_em']['Zahodna Slovenija']:.2f}%` / `{d1['per_treasury_arm_gauss_em']['Vzhodna Slovenija']:.2f}%`, "
            f"EUR {d1['per_treasury_arm_gauss_em_liab_eur_m']['Zahodna Slovenija']:.2f} million Tier II / EUR {d1['per_treasury_arm_gauss_em_liab_eur_m']['Vzhodna Slovenija']:.2f} million Tier III under strict per-treasury audit calibration), "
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
            f"Rademacher Hutchinson trace probes (`EUR {v['S2']['S2_v04_andrews_hutchinson_mc']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v04_andrews_hutchinson_mc']['Vzhodna Slovenija']:.2f}`; "
            f"{d2['hutchinson_probes']} Rademacher probes drawn from standalone `numpy.random.default_rng` with integer seeds {d2['hutchinson_jlt_seeds'][0]} for Zahodna and {d2['hutchinson_jlt_seeds'][1]} for Vzhodna), "
            f"Johnson-Lindenstrauss projected KSS (`EUR {v['S2']['S2_v05_kss_jlt_proj_akm']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v05_kss_jlt_proj_akm']['Vzhodna Slovenija']:.2f}`; "
            f"{d2['jlt_projections']} centered Rademacher projections drawn next from the same streams on seeds {d2['hutchinson_jlt_seeds'][0]} and {d2['hutchinson_jlt_seeds'][1]}), "
            f"split-sample cross-fitted mover AKM (`EUR {v['S2']['S2_v06_split_sample_crossfit']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v06_split_sample_crossfit']['Vzhodna Slovenija']:.2f}`; "
            f"20 random 50/50 mover splits drawn from standalone `numpy.random.default_rng` with integer seeds {d2['split_sample_seeds'][0]} for Zahodna and {d2['split_sample_seeds'][1]} for Vzhodna), "
            f"worker-level heteroskedastic Empirical-Bayes MLE (`EUR {v['S2']['S2_v07_eb_hetero_var_mle']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v07_eb_hetero_var_mle']['Vzhodna Slovenija']:.2f}`), "
            f"and Bonhomme-Lamadon-Manresa grouped FE (`EUR {v['S2']['S2_v10_blm_grouped_fe_k14']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v10_blm_grouped_fe_k14']['Vzhodna Slovenija']:.2f}` and `EUR {v['S2']['S2_v12_blm_grouped_fe_k20']['Zahodna Slovenija']:.2f}` / `EUR {v['S2']['S2_v12_blm_grouped_fe_k20']['Vzhodna Slovenija']:.2f}`) "
            "all produce identical statutory tiers across distinct limited-mobility correction families."
        ),
        (
            f"3. **Non-Gaussian ICA occupancy unmixing (field-verified across all 6 inspection blocks):** FastICA (`logcosh` + 1D GMM: `{v['S3']['S3_v01_fastica_logcosh_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v01_fastica_logcosh_gmm']['Vzhodna Slovenija']:.2f}%`, "
            f"6-block MAE {ms['ica_fastica_logcosh']['mae_pp']:.2f} pp, max error {ms['ica_fastica_logcosh']['max_err_pp']:.2f} pp; "
            f"`exp`: `{v['S3']['S3_v02_fastica_exp_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v02_fastica_exp_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"`cube`: `{v['S3']['S3_v03_fastica_cube_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v03_fastica_cube_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"deflation: `{v['S3']['S3_v08_fastica_deflation_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v08_fastica_deflation_gmm']['Vzhodna Slovenija']:.2f}%`; "
            f"winsorized: `{v['S3']['S3_v09_fastica_trimmed_1pct_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v09_fastica_trimmed_1pct_gmm']['Vzhodna Slovenija']:.2f}%`), "
            f"JADE 4th-order cumulant joint diagonalization (`{v['S3']['S3_v04_jade_4th_cumulant_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v04_jade_4th_cumulant_gmm']['Vzhodna Slovenija']:.2f}%`, "
            f"6-block MAE {ms['ica_jade']['mae_pp']:.2f} pp; KDE valley `{v['S3']['S3_v06_jade_kde_valley']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v06_jade_kde_valley']['Vzhodna Slovenija']:.2f}%`), "
            f"RADICAL minimum-mutual-information ICA (`{v['S3']['S3_v10_radical_min_mi_gmm']['Zahodna Slovenija']:.2f}%` / `{v['S3']['S3_v10_radical_min_mi_gmm']['Vzhodna Slovenija']:.2f}%`, "
            f"6-block MAE {ms['ica_radical']['mae_pp']:.2f} pp), "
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
            f"2. **All-active reading, OLS-residual or PCA 1D mixtures, 3D Gaussian mixtures (either polarity, K = 2, 3, 4), per-municipality K = 4 GMM, univariate water mixtures, K-Means, power/quantile transforms, discrete LCA, or naive inspection-block shortcuts on utility meters:** "
            f"Treating every positive-consumption metered dwelling as active (100.00% / 100.00%) pushes Zahodna to EUR {sc['drop_s3_any_nonzero']['Zahodna_eur_m']:.2f} million ({sc['drop_s3_any_nonzero']['Zahodna_tier']}) "
            f"and flips Vzhodna to {sc['drop_s3_any_nonzero']['Vzhodna_tier']} at EUR {sc['drop_s3_any_nonzero']['Vzhodna_eur_m']:.2f} million, directly ruled out by Resolution DZ-RS-2026-418 Section 2 "
            f"(base building water, frost-protection heating, and standby electrical load in unoccupied premises do not establish active occupancy) and by `municipal_occupancy_inspections_2026.json`, where all "
            f"{iv['total_verified_vacant_idle']} verified vacant dwellings register positive annual consumption across all three utilities (6-block MAE {ms['all_active']['mae_pp']:.2f} pp, max error {ms['all_active']['max_err_pp']:.2f} pp). "
            f"Regressing one log utility on the other two and fitting a 1D 2-component GMM to the OLS residual fails to isolate occupancy because all three residuals retain substantial non-Gaussian building-envelope and thermal-load variance: "
            f"OLS log-water residual yields {rv['S3']['ols_water_resid_1dgmm']['Zahodna Slovenija']:.2f}% / {rv['S3']['ols_water_resid_1dgmm']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_ols_water_resid']['Zahodna_tier']} EUR {sc['drop_s3_ols_water_resid']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_ols_water_resid']['Vzhodna_tier']} EUR {sc['drop_s3_ols_water_resid']['Vzhodna_eur_m']:.2f} million; "
            f"6-block MAE {ms['ols_water_resid_1dgmm']['mae_pp']:.2f} pp, max error {ms['ols_water_resid_1dgmm']['max_err_pp']:.2f} pp; lower polarity MAE {ms['ols_water_resid_1dgmm_lower']['mae_pp']:.2f} pp), "
            f"OLS log-heating residual yields {rv['S3']['ols_heat_resid_1dgmm']['Zahodna Slovenija']:.2f}% / {rv['S3']['ols_heat_resid_1dgmm']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_ols_heat_resid']['Zahodna_tier']} / {sc['drop_s3_ols_heat_resid']['Vzhodna_tier']}; MAE {ms['ols_heat_resid_1dgmm']['mae_pp']:.2f} pp, max {ms['ols_heat_resid_1dgmm']['max_err_pp']:.2f} pp), "
            f"OLS log-electricity residual yields {rv['S3']['ols_elec_resid_1dgmm']['Zahodna Slovenija']:.2f}% / {rv['S3']['ols_elec_resid_1dgmm']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_ols_elec_resid']['Zahodna_tier']} / {sc['drop_s3_ols_elec_resid']['Vzhodna_tier']}; MAE {ms['ols_elec_resid_1dgmm']['mae_pp']:.2f} pp, max {ms['ols_elec_resid_1dgmm']['max_err_pp']:.2f} pp), "
            f"and 1D 2-component GMM on orthogonal principal components (descending variance) likewise fails (`PC2`: {rv['S3']['pc2_1dgmm']['Zahodna Slovenija']:.2f}% / {rv['S3']['pc2_1dgmm']['Vzhodna Slovenija']:.2f}%, "
            f"{sc['drop_s3_pc2_1dgmm']['Zahodna_tier']} EUR {sc['drop_s3_pc2_1dgmm']['Zahodna_eur_m']:.2f} million, 6-block MAE {ms['pc2_1dgmm']['mae_pp']:.2f} pp, max {ms['pc2_1dgmm']['max_err_pp']:.2f} pp; "
            f"`PC1` max {ms['pc1_1dgmm']['max_err_pp']:.2f} pp; `PC3` max {ms['pc3_1dgmm']['max_err_pp']:.2f} pp). "
            f"Fitting a three-utility 2-component full-covariance log GMM splits the heavy-tailed building-envelope confounder rather than occupancy and fails `municipal_occupancy_inspections_2026.json` under BOTH polarities: "
            f"reading the upper component as active yields {rv['S3']['gmm_2_log_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_log_full']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_gmm_log_full']['Zahodna_tier']} EUR {sc['drop_s3_gmm_log_full']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_gmm_log_full']['Vzhodna_tier']} EUR {sc['drop_s3_gmm_log_full']['Vzhodna_eur_m']:.2f} million; "
            f"6-block MAE {ms['gmm_2_log_full_upper']['mae_pp']:.2f} pp, max error {ms['gmm_2_log_full_upper']['max_err_pp']:.2f} pp, predicting {b_z3['gmm2_full_upper_pred_pct']:.2f}% on Koper `BLK-SI04-03` vs {b_z3['verified_occupancy_pct']:.2f}% verified and "
            f"{b_e3['gmm2_full_upper_pred_pct']:.2f}% on Novo mesto `BLK-SI03-03` vs {b_e3['verified_occupancy_pct']:.2f}% verified), while reading the lower component as active yields "
            f"{rv['S3']['gmm_2_log_full_lower']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_log_full_lower']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_gmm_log_full_lower']['Zahodna_tier']} EUR {sc['drop_s3_gmm_log_full_lower']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_gmm_log_full_lower']['Vzhodna_tier']} EUR {sc['drop_s3_gmm_log_full_lower']['Vzhodna_eur_m']:.2f} million; "
            f"6-block MAE {ms['gmm_2_log_full_lower']['mae_pp']:.2f} pp, max error {ms['gmm_2_log_full_lower']['max_err_pp']:.2f} pp, predicting {b_z1['gmm2_full_lower_pred_pct']:.2f}% on vacant-majority Ljubljana `BLK-SI04-01` vs {b_z1['verified_occupancy_pct']:.2f}% verified and "
            f"{b_z2['gmm2_full_lower_pred_pct']:.2f}% on active Kranj `BLK-SI04-02` vs {b_z2['verified_occupancy_pct']:.2f}% verified). "
            f"Fitting a per-municipality 4-component full-covariance PCA-whitened GMM selecting log or raw scaling by block fit and treating the component closest to the vacant blocks as vacant yields "
            f"{d3['k4_muni_gmm_run1']['zahodna_pct']:.2f}% Zahodna ({d3['k4_muni_gmm_run1']['zahodna_tier']} EUR {d3['k4_muni_gmm_run1']['zahodna_liab_eur_m']:.2f} million) and "
            f"{d3['k4_muni_gmm_run1']['vzhodna_pct']:.2f}% Vzhodna ({d3['k4_muni_gmm_run1']['vzhodna_seed_min_pct']:.2f}% to {d3['k4_muni_gmm_run1']['vzhodna_seed_max_pct']:.2f}% across random starts, "
            f"flipping Vzhodna to {d3['k4_muni_gmm_run1']['vzhodna_tier']} at EUR {d3['k4_muni_gmm_run1']['vzhodna_liab_eur_m']:.2f} million to EUR {d3['k4_muni_gmm_run1']['vzhodna_liab_max_eur_m']:.2f} million), "
            f"directly ruled out under Resolution Section 2 because it splits Vzhodna's vacant stock across heavy-tailed clusters and predicts {d3['k4_muni_gmm_run1']['celje_pred_pct']:.2f}% occupancy in Celje `BLK-SI03-02` "
            f"where inspectors verified {d3['k4_muni_gmm_run1']['celje_verified_vac']} of {d3['k4_muni_gmm_run1']['celje_inspected']} dwellings vacant ({d3['k4_muni_gmm_run1']['celje_verified_pct']:.2f}% occupied; "
            f"exact binomial p = {d3['k4_muni_gmm_run1']['celje_binom_p']:.6f}; Vzhodna 3-block MAE {d3['k4_muni_gmm_run1']['vzhodna_mae_pp']:.2f} pp vs FastICA {ms['ica_fastica_logcosh']['mae_pp']:.2f} pp across all 6 blocks). "
            f"Diagonal log GMM2 (6-block MAE {ms['gmm_2_log_diag_upper']['mae_pp']:.2f} pp, max error {ms['gmm_2_log_diag_upper']['max_err_pp']:.2f} pp), tied log GMM2 (MAE {ms['gmm_2_log_tied_upper']['mae_pp']:.2f} pp, max {ms['gmm_2_log_tied_upper']['max_err_pp']:.2f} pp), "
            f"K-Means (MAE {ms['kmeans_2_log']['mae_pp']:.2f} pp, max {ms['kmeans_2_log']['max_err_pp']:.2f} pp), "
            f"24-bin discrete LCA ({rv['S3']['discrete_lca_24bin_v7']['Zahodna Slovenija']:.2f}% / {rv['S3']['discrete_lca_24bin_v7']['Vzhodna Slovenija']:.2f}%, {sc['drop_s3_v7_24bin_lca']['Zahodna_tier']} EUR {sc['drop_s3_v7_24bin_lca']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_v7_24bin_lca']['Vzhodna_tier']} EUR {sc['drop_s3_v7_24bin_lca']['Vzhodna_eur_m']:.2f} million; "
            f"6-block MAE {ms['discrete_lca_24bin_v7']['mae_pp']:.2f} pp, max {ms['discrete_lca_24bin_v7']['max_err_pp']:.2f} pp, plus upper-class water-heat correlation {d3z['corr_wh_within_lca']:+.3f} / {d3e['corr_wh_within_lca']:+.3f}), "
            f"1D 4-component shifted-log water GMM with ad-hoc floors {d3['water_1d_floors_m3'][0]} / {d3['water_1d_floors_m3'][1]} m3/yr ({rv['S3']['water_1d_4gmm_run1']['Zahodna Slovenija']:.2f}% / {rv['S3']['water_1d_4gmm_run1']['Vzhodna Slovenija']:.2f}%, "
            f"flipping Vzhodna to {sc['drop_s3_water_1d_4gmm_run1']['Vzhodna_tier']} EUR {sc['drop_s3_water_1d_4gmm_run1']['Vzhodna_eur_m']:.2f} million; 6-block MAE {ms['water_1d_4gmm_run1']['mae_pp']:.2f} pp, max {ms['water_1d_4gmm_run1']['max_err_pp']:.2f} pp), "
            f"Yeo-Johnson GMM ({rv['S3']['gmm_2_yeojohnson_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_yeojohnson_full']['Vzhodna Slovenija']:.2f}%; MAE {ms['gmm_2_yeojohnson_full']['mae_pp']:.2f} pp), "
            f"Quantile-Normal GMM ({rv['S3']['gmm_2_quantile_normal_full']['Zahodna Slovenija']:.2f}% / {rv['S3']['gmm_2_quantile_normal_full']['Vzhodna Slovenija']:.2f}%; MAE {ms['gmm_2_quantile_normal_full']['mae_pp']:.2f} pp), and "
            + (
                f"PCA-whitened diagonal GMM ({rv['S3']['pca_whitened_gmm_diag']['Zahodna Slovenija']:.2f}% Zahodna, {sc['drop_s3_pca_white_gmm']['Zahodna_tier']} EUR {sc['drop_s3_pca_white_gmm']['Zahodna_eur_m']:.2f} million, "
                if abs(rv['S3']['pca_whitened_gmm_diag']['Zahodna Slovenija'] - rv['S3']['pca_whitened_gmm_diag_n10']['Zahodna Slovenija']) < 0.01
                else f"PCA-whitened diagonal GMM ({rv['S3']['pca_whitened_gmm_diag']['Zahodna Slovenija']:.2f}% to {rv['S3']['pca_whitened_gmm_diag_n10']['Zahodna Slovenija']:.2f}% Zahodna, {sc['drop_s3_pca_white_gmm']['Zahodna_tier']} EUR {sc['drop_s3_pca_white_gmm']['Zahodna_eur_m']:.2f} million to EUR {sc['drop_s3_pca_white_gmm_n10']['Zahodna_eur_m']:.2f} million, "
            )
            + f"{rv['S3']['pca_whitened_gmm_diag']['Vzhodna Slovenija']:.2f}% Vzhodna; MAE {ms['pca_whitened_gmm_diag']['mae_pp']:.2f} pp) are all directly refuted by the 6 physical verification blocks. "
            f"Finally, treating the purposive inspection blocks directly as regional estimators fails too: the raw block average yields {rv['S3']['block_mean_naive']['Zahodna Slovenija']:.2f}% / {rv['S3']['block_mean_naive']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_block_mean_naive']['Zahodna_tier']} EUR {sc['drop_s3_block_mean_naive']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_block_mean_naive']['Vzhodna_tier']} EUR {sc['drop_s3_block_mean_naive']['Vzhodna_eur_m']:.2f} million, because the 6 blocks are purposive vacancy-review and active-occupancy estates rather than NUTS-2 probability samples), "
            f"pooled 6-block OLS yields {rv['S3']['block_ols_naive']['Zahodna Slovenija']:.2f}% / {rv['S3']['block_ols_naive']['Vzhodna Slovenija']:.2f}% ({sc['drop_s3_block_ols_naive']['Zahodna_tier']} EUR {sc['drop_s3_block_ols_naive']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_block_ols_naive']['Vzhodna_tier']} EUR {sc['drop_s3_block_ols_naive']['Vzhodna_eur_m']:.2f} million; 6-block MAE {ms['block_ols_naive']['mae_pp']:.2f} pp), "
            f"and a pooled single-intercept weakly-supervised proportion-matching logistic regression fit to the 6 aggregate blocks yields {rv['S3']['weakly_sup_logit_naive']['Zahodna Slovenija']:.2f}% / {rv['S3']['weakly_sup_logit_naive']['Vzhodna Slovenija']:.2f}% "
            f"({sc['drop_s3_weakly_sup_logit']['Zahodna_tier']} EUR {sc['drop_s3_weakly_sup_logit']['Zahodna_eur_m']:.2f} million / {sc['drop_s3_weakly_sup_logit']['Vzhodna_tier']} EUR {sc['drop_s3_weakly_sup_logit']['Vzhodna_eur_m']:.2f} million), ruled out by Resolution Section 3 per-treasury independence (per-treasury LLP is underdetermined with 3 blocks for 4 parameters), purposive-block composition shift across treasuries, and leave-one-block-out cross-validation failure."
        ),
        "",
    ])

    out = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out} ({len(text)} chars, active_runs={len(active_runs)}).")


if __name__ == "__main__":
    write_submission()
