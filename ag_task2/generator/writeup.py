#!/usr/bin/env python3
"""Generate ag_task2/submission.md strictly from ag_task2/generator/figures.json.

Adheres strictly to:
  - Client v6 answer-block order: Final Recommendation, How is each model stumped?,
    Supplementary Questions, Step-by-Step (4 Independent steps + Combine), Alternative Answers / Paths.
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
    d1, d2, d3, d4 = dg["S1"], dg["S2"], dg["S3"], dg["S4"]

    # Also ensure national weighted averages and headline deltas come from figures.json-matched rounded values
    nat_prim = (420.0 * z["primary_share_pct"] + 440.0 * e["primary_share_pct"]) / 860.0
    nat_occ = (420.0 * z["active_occupancy_pct"] + 440.0 * e["active_occupancy_pct"]) / 860.0
    nat_lapse = z["permit_lapse_k"] + e["permit_lapse_k"]
    nat_ent = fig["national_liability_eur_m"] * 1000.0 / fig["national_eligible_k"]

    lines = [
        "## Final Recommendation",
        "",
        (
            f"Slovenia's reconciled housing register covers **{z['eligible_households_k']:.2f} thousand** eligible resident households in "
            f"**Zahodna Slovenija (SI04)** and **{e['eligible_households_k']:.2f} thousand** in **Vzhodna Slovenija (SI03)** "
            f"(**{fig['national_eligible_k']:.2f} thousand** nationally out of **860.0 thousand** certified cadastral dwellings). "
            f"Assign **Zahodna Slovenija (SI04)** to **{z['tier_code']} ({z['tier_name']}, EUR 205.0 million to < EUR 230.0 million; "
            f"statutory cap EUR {z['appropriation_cap_eur_m']:.1f} million)** at a projected CY 2027 municipal housing equalization "
            f"liability of **EUR {z['liability_eur_m']:.2f} million**, and assign **Vzhodna Slovenija (SI03)** to "
            f"**{e['tier_code']} ({e['tier_name']}, EUR 230.0 million to < EUR 255.0 million; statutory cap EUR {e['appropriation_cap_eur_m']:.1f} million)** "
            f"at a projected liability of **EUR {e['liability_eur_m']:.2f} million** (combined national liability **EUR {fig['national_liability_eur_m']:.2f} million** "
            f"against a combined statutory appropriation cap of **EUR {fig['national_appropriation_cap_eur_m']:.1f} million**)."
        ),
        "",
        "| Cohesion Treasury | NUTS2 | Certified Dwellings (thousand) | Primary Residence (%) | Active Occupancy (%) | Permit Overcoverage (thousand) | Eligible Households (thousand) | Annual Entitlement (EUR/hh) | Projected Liability (EUR million) | Assigned Statutory Tier | Statutory Cap (EUR million) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|",
        (
            f"| Zahodna Slovenija | SI04 | {z['dwellings_k']:.1f} | {z['primary_share_pct']:.2f}% | "
            f"{z['active_occupancy_pct']:.2f}% | {z['permit_lapse_k']:.2f} | {z['eligible_households_k']:.2f} | "
            f"EUR {z['entitlement_eur']:.2f} | EUR {z['liability_eur_m']:.2f} | {z['tier_code']} ({z['tier_name']}) | "
            f"EUR {z['appropriation_cap_eur_m']:.1f} |"
        ),
        (
            f"| Vzhodna Slovenija | SI03 | {e['dwellings_k']:.1f} | {e['primary_share_pct']:.2f}% | "
            f"{e['active_occupancy_pct']:.2f}% | {e['permit_lapse_k']:.2f} | {e['eligible_households_k']:.2f} | "
            f"EUR {e['entitlement_eur']:.2f} | EUR {e['liability_eur_m']:.2f} | {e['tier_code']} ({e['tier_name']}) | "
            f"EUR {e['appropriation_cap_eur_m']:.1f} |"
        ),
        (
            f"| Republic of Slovenia | SI0 | 860.0 | {nat_prim:.2f}% | {nat_occ:.2f}% | {nat_lapse:.2f} | "
            f"{fig['national_eligible_k']:.2f} | EUR {nat_ent:.2f} | "
            f"EUR {fig['national_liability_eur_m']:.2f} | Tier II + Tier III | EUR {fig['national_appropriation_cap_eur_m']:.1f} |"
        ),
        "",
        (
            "Both treasury tier assignments sit well clear of every statutory appropriation boundary under Resolution DZ-RS-2026-418: "
            f"Zahodna Slovenija clears the EUR 205.0 million floor by EUR {z['headroom_to_nearest_band_eur_m']:.2f} million "
            f"(estimator range EUR {z['variant_liability_min_eur_m']:.2f} million to EUR {z['variant_liability_max_eur_m']:.2f} million), "
            f"and Vzhodna Slovenija sits EUR {e['headroom_to_nearest_band_eur_m']:.2f} million inside its EUR 230.0 million to EUR 255.0 million bracket "
            f"(estimator range EUR {e['variant_liability_min_eur_m']:.2f} million to EUR {e['variant_liability_max_eur_m']:.2f} million). "
            "All calculations and live links are filed in `slovenia_2027_housing_equalization_model.xlsx` and mirrored in `slovenia_2027_equalization_filing.json`."
        ),
        "",
        "## How is each model stumped?",
        "",
        "(Pending platform evaluation run on ag_task2 v5; this section will be populated verbatim after Response 1 triage.)",
        "",
        "## Supplementary Questions",
        "",
        "1. **What drives the divergence between Zahodna Slovenija (Tier II) and Vzhodna Slovenija (Tier III) despite Vzhodna having fewer eligible households?**",
        (
            f"   Zahodna Slovenija carries more eligible resident households ({z['eligible_households_k']:.2f} thousand vs {e['eligible_households_k']:.2f} thousand) "
            f"because its habitual primary-residence share ({z['primary_share_pct']:.2f}% vs {e['primary_share_pct']:.2f}%) and utility-verified active "
            f"occupancy ({z['active_occupancy_pct']:.2f}% vs {e['active_occupancy_pct']:.2f}%) are both higher, even after deducting heavier 2027 "
            f"temporary-permit exits ({z['permit_lapse_k']:.2f} thousand vs {e['permit_lapse_k']:.2f} thousand). However, Vzhodna Slovenija's true annual "
            f"household housing-support entitlement is EUR {e['entitlement_eur']:.2f}/hh versus EUR {z['entitlement_eur']:.2f}/hh in Zahodna, lifting "
            f"Vzhodna's statutory liability to EUR {e['liability_eur_m']:.2f} million (Tier III) above Zahodna's EUR {z['liability_eur_m']:.2f} million (Tier II)."
        ),
        "2. **Which archive cleaning and scope exclusions govern the 2027 filing?**",
        (
            f"   Exact primary-key replay duplicates are removed before estimation across all administrative and survey feeds "
            f"({d1['aud_raw_rows']:,} to {d1['aud_dedup_rows']:,} residency audits; {d1['reg_raw_rows']:,} to {d1['reg_dedup_rows']:,} signs-of-life extracts; "
            f"{d2['int_raw_rows']:,} to {d2['int_dedup_rows']:,} entitlement interviews; {d2['cal_raw_rows']:,} to {d2['cal_dedup_rows']:,} tax re-verifications; "
            f"{d4['snap_raw_rows']:,} to {d4['snap_dedup_rows']:,} utility snapshots; {d4['post_raw_rows']:,} to {d4['post_dedup_rows']:,} utility postings), and mixed ISO "
            "(`YYYY-MM-DD`) and Slovenian (`DD.MM.YYYY`) dates are parsed without dropping valid records. Three unrelated national statistical "
            "releases (`slovenia_vineyard_census_2025.csv`, `industrial_producer_price_index_2024_2026.xlsx`, and `public_library_circulation_2025.json`) "
            "fall outside residential housing equalization scope under Resolution DZ-RS-2026-418 Section 1 and are excluded."
        ),
        "3. **How are the synchronized Excel and JSON parliamentary deliverables organized?**",
        (
            "   `slovenia_2027_housing_equalization_model.xlsx` opens on `Equalization Summary` (live multiplicative liability formulas, "
            "statutory ceiling lookup via `INDEX/MATCH`, specification sensitivity envelope, and a clustered bar chart comparing projected "
            "liability against assigned reserve caps), backed by five linked sheets (`Cadastral Frame & Ceilings`, `Primary Residence Model`, "
            "`Household Entitlement`, `Permit Duration Ledger`, and `Utility Occupancy Model`). `slovenia_2027_equalization_filing.json` "
            "carries the matching resolution metadata, national control totals, and treasury tier assignments with component estimator bands."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Habitual primary-residence share by NUTS-2 treasury (PrimaryShare_r, %)",
        (
            f"1. Read and deduplicate `field_residency_audits_2024_2025.csv` ({d1['aud_raw_rows']:,} raw -> {d1['aud_dedup_rows']:,} unique verified "
            f"physical audits across 2024 and 2025) and `e_uprava_signs_of_life_2026.csv` ({d1['reg_raw_rows']:,} raw -> {d1['reg_dedup_rows']:,} "
            "unique 2026 dwelling records), parsing both ISO and Slovenian `DD.MM.YYYY` dates."
        ),
        (
            f"2. Stratify the three administrative signs-of-life indices (`postal_receipt_index`, `digital_tax_health_index`, `municipal_service_index`) "
            f"by `filing_channel` (`MUNICIPAL_DESK` vs `EUPRAVA_DIGITAL`). Verified primary residents on `EUPRAVA_DIGITAL` opt out of paper notices "
            f"and desk visits, rotating the linear discriminant vector by {d1['arm_rotation_deg']:.2f} degrees (`z = {d1['resident_postal_shift_z']:.1f}` "
            f"on resident postal activity) while 2026 digital adoption reaches {d1['digital_share_2026']['Zahodna Slovenija'] * 100:.1f}% in Zahodna "
            f"versus {d1['digital_share_2026']['Vzhodna Slovenija'] * 100:.1f}% in Vzhodna."
        ),
        (
            "3. Calibrate channel-specific class-conditional Gaussian distributions `(mu_{c,y}, Sigma_{c,y})` on the 2024-2025 verified audits and "
            "estimate each treasury's 2026 non-resident prior via deterministic expectation-maximization (zero random seed) over per-record channel "
            "log-likelihood ratios, accounting for both channel shift and 2026 regional prior shift. On 2024->2025 held-out audit transfer, "
            f"channel-stratified QDA EM achieves {d1['bt25_mae_arm_qda_em_pp']:.3f} pp MAE (and channel-stratified shared-covariance LDA EM "
            f"{d1['bt25_mae_arm_lda_em_pp']:.3f} pp) compared with {d1['bt25_mae_arm_disc_pp']:.3f} pp for channel-interacted discriminative logit and "
            f"{d1['bt25_mae_pooled_em_pp']:.3f} pp for pooled-channel EM."
        ),
        (
            f"Result: CY 2026 habitual primary-residence share `PrimaryShare_r` is **{z['primary_share_pct']:.2f}%** for Zahodna Slovenija "
            f"(band {sb['S1']['Zahodna Slovenija'][0]:.2f}% to {sb['S1']['Zahodna Slovenija'][1]:.2f}%) and **{e['primary_share_pct']:.2f}%** "
            f"for Vzhodna Slovenija (band {sb['S1']['Vzhodna Slovenija'][0]:.2f}% to {sb['S1']['Vzhodna Slovenija'][1]:.2f}%)."
        ),
        "",
        "### Independent step 2: Unanchored annual housing-support entitlement (Entitlement_r, EUR/household)",
        (
            f"1. Load and deduplicate the tab-separated 2026 interviews `housing_entitlement_interviews_2026.tsv` ({d2['int_raw_rows']:,} raw -> "
            f"{d2['int_dedup_rows']:,} unique rows) and the 2025 physical tax re-verification subsample `tax_verification_calibration_2025.csv` "
            f"({d2['cal_raw_rows']:,} raw -> {d2['cal_dedup_rows']:,} unique rows), parsing mixed dates."
        ),
        (
            f"2. Separate `CATI_TELEPHONE` ({d2['cati_share_2026']['Zahodna Slovenija'] * 100:.1f}% of 2026 interviews in Zahodna and "
            f"{d2['cati_share_2026']['Vzhodna Slovenija'] * 100:.1f}% in Vzhodna) from `CAPI_TABLET` and measure each interview mode's "
            f"starting-point anchoring pull against the randomized `opening_prompt_eur` (`A_i`). Regressing `reported_entitlement_eur` (`R_i`) "
            f"on `A_i` separately within each `(treasury, interview_mode)` cell for the filed primary estimates yields `gamma_CATI = "
            f"{d2['gamma_by_treasury_mode']['Zahodna Slovenija']['CATI']:.4f}`, `gamma_CAPI = {d2['gamma_by_treasury_mode']['Zahodna Slovenija']['CAPI']:.4f}` "
            f"in Zahodna and `gamma_CATI = {d2['gamma_by_treasury_mode']['Vzhodna Slovenija']['CATI']:.4f}`, `gamma_CAPI = "
            f"{d2['gamma_by_treasury_mode']['Vzhodna Slovenija']['CAPI']:.4f}` in Vzhodna. Pooling `R_i` on `A_i` nationally by mode gives "
            f"`gamma_CATI = {d2['gamma_cati_full']:.4f}` versus `gamma_CAPI = {d2['gamma_capi_full']:.4f}` (confirmed independently by `(R - Y)` "
            f"on `(A - Y)` in the 2025 tax re-verification file: `gamma_CATI = {d2['gamma_cati_pil']:.4f}`, `gamma_CAPI = {d2['gamma_capi_pil']:.4f}`) "
            f"and reproduces nearly identical entitlements of EUR {d2['nat_mode_ent_eur']['Zahodna Slovenija']:.2f} per household and EUR "
            f"{d2['nat_mode_ent_eur']['Vzhodna Slovenija']:.2f} per household (liabilities EUR {d2['nat_mode_liab_eur_m']['Zahodna Slovenija']:.2f} million Tier II "
            f"and EUR {d2['nat_mode_liab_eur_m']['Vzhodna Slovenija']:.2f} million Tier III, inside both bands)."
        ),
        (
            f"3. Audit why supervised regression on the 2025 calibration file fails under 2026 population shift: the 2025 subsample is centered near "
            f"EUR {d2['pilot_mean_eur']:.2f}, so deterministic 5-fold pilot CV (assigning folds via `row_index % 5` with zero random shuffling after "
            f"stacking deduplicated 2025 calibration rows for Zahodna followed by Vzhodna in file order) prefers supervised OLS (RMSE EUR "
            f"{d2['pilot_cv_rmse_ols_eur']:.2f} vs EUR {d2['pilot_cv_rmse_inv_eur']:.2f} for row-level inversion), yet on `UPPER_TAIL` re-verified "
            f"households OLS exhibits a structural downward bias of EUR {d2['outer_hi_bias_ols_eur']:.2f} versus EUR {d2['outer_hi_bias_inv_eur']:.2f} "
            "for structural inversion. Apply deterministic cell-level structural inversion `(R_i - gamma_{r,m} * A_i) / (1 - gamma_{r,m})` (zero random seed) "
            "across each treasury's 2026 interviews."
        ),
        (
            f"Result: Projected CY 2027 annual entitlement `Entitlement_r` is **EUR {z['entitlement_eur']:.2f}/hh** for Zahodna Slovenija "
            f"(band EUR {sb['S2']['Zahodna Slovenija'][0]:.2f} to EUR {sb['S2']['Zahodna Slovenija'][1]:.2f}) and **EUR {e['entitlement_eur']:.2f}/hh** "
            f"for Vzhodna Slovenija (band EUR {sb['S2']['Vzhodna Slovenija'][0]:.2f} to EUR {sb['S2']['Vzhodna Slovenija'][1]:.2f})."
        ),
        "",
        "### Independent step 3: Competing-risk temporary-permit overcoverage (PermitLapse_r, thousands of households)",
        (
            f"1. Query the `permits` ({d3['n_permits']:,} employer-sponsored permit blocks, `households_covered = 15` per record) and "
            f"`permit_status_events` ({d3['n_events']:,} dated lifecycle events) tables from `slovenia_permit_registry_2024_2026.sqlite`."
        ),
        (
            "2. Estimate permit-class-specific competing-risk parameters across 2024-2026 exposure months: `STANDARD_WORK` permits experience a "
            f"monthly mid-term early-exit hazard of {d3['h_early_std_mo'] * 100:.3f}% and a {d3['p_lapse_std'] * 100:.2f}% unrenewed lapse rate "
            f"at nominal expiry ({d3['p_grace_by_class']['STANDARD_WORK'] * 100:.1f}% grace deferral), whereas `EU_BLUE_CARD` permits exhibit a "
            f"{d3['h_early_blue_mo'] * 100:.3f}% monthly early-exit hazard and only {d3['p_lapse_blue'] * 100:.2f}% unrenewed lapse at expiry "
            f"because {d3['p_grace_by_class']['EU_BLUE_CARD'] * 100:.1f}% transition into active statutory grace-deferred renewals."
        ),
        (
            f"3. Validate cumulative incidence on the closed 2026 cohort: competing-risk survival achieves {d3['bt26_mae_surv_k']:.3f} thousand MAE "
            f"with full 2024-2026 parameters and {d3['bt26_mae_surv_oos_k']:.3f} thousand MAE on strictly out-of-sample 2024-2025 -> 2026 transfer "
            f"(versus {d3['bt26_mae_nom_k']:.3f} thousand for deterministic nominal-expiry counting). Roll every permit active on 31 December 2026 "
            "forward deterministically (zero random seed) across calendar year 2027, summing `[(1 - S_i) + S_i * p_lapse(class_i) * I(exp_i in 2027)] * 0.015` "
            "thousand households per treasury."
        ),
        (
            f"Result: Projected CY 2027 temporary-permit overcoverage `PermitLapse_r` is **{z['permit_lapse_k']:.2f} thousand households** for "
            f"Zahodna Slovenija (band {sb['S3']['Zahodna Slovenija'][0]:.2f} to {sb['S3']['Zahodna Slovenija'][1]:.2f} thousand) and **{e['permit_lapse_k']:.2f} "
            f"thousand households** for Vzhodna Slovenija (band {sb['S3']['Vzhodna Slovenija'][0]:.2f} to {sb['S3']['Vzhodna Slovenija'][1]:.2f} thousand)."
        ),
        "",
        "### Independent step 4: Utility-verified active dwelling occupancy share (ActiveOcc_r, %)",
        (
            f"1. Read and deduplicate `utility_occupancy_snapshots_2025_2026.csv` ({d4['snap_raw_rows']:,} raw -> {d4['snap_dedup_rows']:,} unique "
            f"dwelling snapshots: 16,000 verified 2025 audits and 24,000 unlabeled 2026 target dwellings) and `municipal_utility_postings_2025_2026.csv` "
            f"({d4['post_raw_rows']:,} raw -> {d4['post_dedup_rows']:,} unique `WATER_SETTLEMENT` and `HEATING_LEVY` billing postings), parsing mixed dates."
        ),
        (
            f"2. Compute each dwelling's elapsed unbilled days between its latest `period_end_date` and 31 December for both water and district heating "
            f"(averaging {d4['gap_summary_2026']['Zahodna Slovenija']['mean_gap_water_days']:.1f} days water / "
            f"{d4['gap_summary_2026']['Zahodna Slovenija']['mean_gap_heat_days']:.1f} days heating in Zahodna vs "
            f"{d4['gap_summary_2026']['Vzhodna Slovenija']['mean_gap_water_days']:.1f} days / "
            f"{d4['gap_summary_2026']['Vzhodna Slovenija']['mean_gap_heat_days']:.1f} days in Vzhodna in 2026) and reconstruct post-cutoff unbilled "
            "consumption from each stream's posting-period daily burn rate."
        ),
        (
            f"3. Confirm accrual conservation on 2025 audited snapshots: regressing `utility_posted_index` on unbilled water and heating accruals yields "
            f"conservation slopes of {d4['cons_slope_water']:.4f} and {d4['cons_slope_heat']:.4f} (matching the exact -1.000 accounting identity). "
            f"On deterministic 5-fold 2025 CV (assigning folds via `row_index % 5` with zero random shuffling after stacking deduplicated 2025 snapshots "
            f"for Zahodna followed by Vzhodna sorted ascending by `dwelling_id`), appending raw annual billed totals yields essentially zero log-loss "
            f"improvement ({d4['agg_gain']:+.5f}), whereas rebuilt calendar-year consumption (`u_posted + a_water + a_heat`) improves CV log-loss by "
            f"{d4['rebuilt_gain']:+.5f} ({d4['cv_logloss_snap']:.5f} -> {d4['cv_logloss_rebuilt']:.5f}). Score all 2026 dwellings deterministically "
            "(zero random seed) with unregularized logistic regression on rebuilt annual consumption."
        ),
        (
            f"Result: CY 2026 utility-verified active dwelling occupancy `ActiveOcc_r` is **{z['active_occupancy_pct']:.2f}%** for Zahodna Slovenija "
            f"(band {sb['S4']['Zahodna Slovenija'][0]:.2f}% to {sb['S4']['Zahodna Slovenija'][1]:.2f}%) and **{e['active_occupancy_pct']:.2f}%** "
            f"for Vzhodna Slovenija (band {sb['S4']['Vzhodna Slovenija'][0]:.2f}% to {sb['S4']['Vzhodna Slovenija'][1]:.2f}%)."
        ),
        "",
        "### Combine",
        (
            "Applying Resolution DZ-RS-2026-418's multiplicative demographic-fiscal identity to the certified 2027 cadastral dwelling stock "
            "(`cadastral_dwelling_frame_2027.xlsx`: 420.0 thousand Zahodna, 440.0 thousand Vzhodna) yields each cohesion treasury's eligible "
            "household base and undiscounted CY 2027 equalization liability:"
        ),
        (
            f"- **Zahodna Slovenija (SI04):** `420.0 * ({z['primary_share_pct']:.4f} / 100) * ({z['active_occupancy_pct']:.4f} / 100) - "
            f"{z['permit_lapse_k']:.4f} = {z['eligible_households_k']:.2f}` thousand eligible households; `{z['eligible_households_k']:.2f} * "
            f"EUR {z['entitlement_eur']:.2f} / 1000 = EUR {z['liability_eur_m']:.2f} million`, placing Zahodna inside **Tier II (Enhanced Reserve, "
            f"EUR 205.0 million to < EUR 230.0 million)** with EUR {z['headroom_to_nearest_band_eur_m']:.2f} million of margin to the nearest boundary."
        ),
        (
            f"- **Vzhodna Slovenija (SI03):** `440.0 * ({e['primary_share_pct']:.4f} / 100) * ({e['active_occupancy_pct']:.4f} / 100) - "
            f"{e['permit_lapse_k']:.4f} = {e['eligible_households_k']:.2f}` thousand eligible households; `{e['eligible_households_k']:.2f} * "
            f"EUR {e['entitlement_eur']:.2f} / 1000 = EUR {e['liability_eur_m']:.2f} million`, placing Vzhodna inside **Tier III (Expanded Reserve, "
            f"EUR 230.0 million to < EUR 255.0 million)** with EUR {e['headroom_to_nearest_band_eur_m']:.2f} million of margin to the nearest boundary."
        ),
        (
            f"- **National Total:** `{fig['national_eligible_k']:.2f}` thousand eligible households and `EUR {fig['national_liability_eur_m']:.2f} million` "
            f"total statutory equalization liability against a combined reserve cap of `EUR {fig['national_appropriation_cap_eur_m']:.1f} million`."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "**Valid routes (all assign Zahodna Slovenija -> Tier II and Vzhodna Slovenija -> Tier III):**",
        (
            f"1. *Channel-stratified Saerens logistic EM + 2025 calibration exact-slope inversion + continuous-exponential permit survival + YTD-rate "
            f"utility accrual logit*: Zahodna `PrimaryShare = {v['S1']['S1_v03_arm_saerens_logit_em']['Zahodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v02_mode_pil_cal_inv']['Zahodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v02_cont_exp_mle']['Zahodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v02_logit_ytd_rate']['Zahodna Slovenija']:.2f}%`; Vzhodna "
            f"`PrimaryShare = {v['S1']['S1_v03_arm_saerens_logit_em']['Vzhodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v02_mode_pil_cal_inv']['Vzhodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v02_cont_exp_mle']['Vzhodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v02_logit_ytd_rate']['Vzhodna Slovenija']:.2f}%` -> assigns Zahodna Tier II and Vzhodna Tier III."
        ),
        (
            f"2. *Channel-stratified soft BBSE + inverse-variance weighted CATI/CAPI inversion + 2025-2026 windowed permit survival + probit rebuilt "
            f"occupancy*: Zahodna `PrimaryShare = {v['S1']['S1_v04_arm_bbse_soft']['Zahodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v07_mode_ivw_cati_capi']['Zahodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v03_window_2526']['Zahodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v07_probit_rebuilt']['Zahodna Slovenija']:.2f}%`; Vzhodna "
            f"`PrimaryShare = {v['S1']['S1_v04_arm_bbse_soft']['Vzhodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v07_mode_ivw_cati_capi']['Vzhodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v03_window_2526']['Vzhodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v07_probit_rebuilt']['Vzhodna Slovenija']:.2f}%` -> assigns Zahodna Tier II and Vzhodna Tier III."
        ),
        (
            f"3. *Channel-stratified LDA EM + joint Gaussian MLE inversion + treasury-stratified competing-risk survival + cubic spline rebuilt logit*: "
            f"Zahodna `PrimaryShare = {v['S1']['S1_v02_arm_lda_em']['Zahodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v12_mode_joint_mle']['Zahodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v05_treasury_strat']['Zahodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v08_spline_logit']['Zahodna Slovenija']:.2f}%`; Vzhodna "
            f"`PrimaryShare = {v['S1']['S1_v02_arm_lda_em']['Vzhodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v12_mode_joint_mle']['Vzhodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v05_treasury_strat']['Vzhodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v08_spline_logit']['Vzhodna Slovenija']:.2f}%` -> assigns Zahodna Tier II and Vzhodna Tier III."
        ),
        (
            f"4. *Channel-stratified L2 MLLS Newton + Huber-slope inversion + 2026-window competing-risk survival + free 3-column accrual logit*: "
            f"Zahodna `PrimaryShare = {v['S1']['S1_v11_arm_mlls_newton']['Zahodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v03_mode_huber_inv']['Zahodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v04_window_2026']['Zahodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v05_logit_free_3col']['Zahodna Slovenija']:.2f}%`; Vzhodna "
            f"`PrimaryShare = {v['S1']['S1_v11_arm_mlls_newton']['Vzhodna Slovenija']:.2f}%`, "
            f"`Entitlement = EUR {v['S2']['S2_v03_mode_huber_inv']['Vzhodna Slovenija']:.2f}`, "
            f"`PermitLapse = {v['S3']['S3_v04_window_2026']['Vzhodna Slovenija']:.2f}` thousand, "
            f"`ActiveOcc = {v['S4']['S4_v05_logit_free_3col']['Vzhodna Slovenija']:.2f}%` -> assigns Zahodna Tier II and Vzhodna Tier III."
        ),
        "",
        "**Tempting wrong approaches:**",
        (
            f"1. *Standard pooled ML, pilot-CV OLS, nominal 2027 permit expiry, and static utility aggregates*: Scoring signs-of-life with pooled "
            f"logistic regression reads Zahodna {rv['S1']['pooled_logit_raw']['Zahodna Slovenija']:.2f}% and Vzhodna {rv['S1']['pooled_logit_raw']['Vzhodna Slovenija']:.2f}% "
            f"(moving liabilities to EUR {sc['s1_pooled_raw_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million Tier I / EUR {sc['s1_pooled_raw_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million Tier IV); "
            f"trusting 5-fold pilot-CV OLS shrinks entitlements to EUR {rv['S2']['pilot_cv_ols']['Zahodna Slovenija']:.2f} / EUR {rv['S2']['pilot_cv_ols']['Vzhodna Slovenija']:.2f} "
            f"(pushing both treasuries into Tier I at EUR {sc['s2_pilot_cv_ols_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million / EUR {sc['s2_pilot_cv_ols_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million); "
            f"rolling permits on nominal 2027 expirations reads {rv['S3']['nominal_expiry_rollout']['Zahodna Slovenija']:.2f} thousand / {rv['S3']['nominal_expiry_rollout']['Vzhodna Slovenija']:.2f} thousand "
            f"(inverting tiers to Zahodna Tier III EUR {sc['s3_nominal_expiry_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million and Vzhodna Tier I EUR {sc['s3_nominal_expiry_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million); "
            f"and dropping utility postings after static aggregates yield near-zero CV gain ({d4['agg_gain']:+.5f}) puts occupancy at {rv['S4']['usnap_plus_static_agg']['Zahodna Slovenija']:.2f}% / {rv['S4']['usnap_plus_static_agg']['Vzhodna Slovenija']:.2f}% "
            f"(Zahodna Tier I EUR {sc['s4_static_agg_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million, Vzhodna Tier IV EUR {sc['s4_static_agg_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million). "
            f"Together this standard route lands both treasuries in Tier I (EUR {sc['rigorous_ml_standard']['Zahodna Slovenija']['liability_eur_m']:.2f} million / EUR {sc['rigorous_ml_standard']['Vzhodna Slovenija']['liability_eur_m']:.2f} million), "
            f"ruled out by the {d1['arm_rotation_deg']:.2f}-degree channel rotation, upper-tail OLS bias (EUR {d2['outer_hi_bias_ols_eur']:.2f}), closed 2026 permit cohort MAE ({d3['bt26_mae_surv_k']:.3f} vs {d3['bt26_mae_nom_k']:.3f} thousand), "
            f"and exact -1.000 accrual conservation ({d4['cons_slope_water']:.4f} / {d4['cons_slope_heat']:.4f}; CV gain {d4['rebuilt_gain']:+.5f})."
        ),
        (
            f"2. *Partial single-factor adjustments without full structural separation*: Pooled prior-shift EM without separating `eUprava` from `municipal desk` "
            f"drops Zahodna to Tier I (EUR {sc['s1_pooled_em_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million), and channel-interacted discriminative logit "
            f"pushes Vzhodna to Tier IV (EUR {sc['s1_arm_disc_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million); a 2025-calibration mode-pooled anchoring slope "
            f"(`gamma = {d2['gamma_pooled_mode']:.4f}`) ignoring the 2025-to-2026 CATI/CAPI mix shift places both treasuries in Tier I "
            f"(EUR {sc['s2_pooled_mode_g_only']['Zahodna Slovenija']['liability_eur_m']:.2f} million / EUR {sc['s2_pooled_mode_g_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million), "
            f"distinct from a 2026-interview mode-pooled slope (`gamma = {d2['gamma_pooled_mode_2026']:.4f}`), which stays inside Tier II / Tier III "
            f"(EUR {d2['pool26_liab_eur_m']['Zahodna Slovenija']:.2f} million / EUR {d2['pool26_liab_eur_m']['Vzhodna Slovenija']:.2f} million); "
            f"class-pooled competing-risk survival drops Vzhodna into Tier II (EUR {sc['s3_pooled_class_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million); "
            f"and rebuilding water accruals while omitting district heating pushes Vzhodna into Tier IV (EUR {sc['s4_water_only']['Vzhodna Slovenija']['liability_eur_m']:.2f} million). "
            f"Each partial fix is ruled out by its corresponding archive diagnostic (2024->2025 transfer MAE {d1['bt25_mae_arm_qda_em_pp']:.3f} pp QDA EM / "
            f"{d1['bt25_mae_arm_lda_em_pp']:.3f} pp LDA EM vs {d1['bt25_mae_arm_disc_pp']:.3f} / {d1['bt25_mae_pooled_em_pp']:.3f} pp, "
            f"`gamma_CATI = {d2['gamma_cati_full']:.4f}` vs `gamma_CAPI = {d2['gamma_capi_full']:.4f}`, permit-class early-exit/grace divergence, and heating conservation slope {d4['cons_slope_heat']:.4f})."
        ),
    ]

    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {out_path} ({len(lines)} lines).")


if __name__ == "__main__":
    write_submission()
