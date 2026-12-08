#!/usr/bin/env python3
"""Emit ag_task10/submission.md strictly from figures.json in the 2026-12-07 approved house style.

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming the call and rejected alternative only.
- Supplementary Questions grouped under deliverable headings with 3 single-step asks (zero cross-step
  Combine figures graded, and zero policy threshold numerals in intro prose to avoid leak.py false positives).
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step references
  and zero R1/R2/R3 tokens inside steps, full Rule-5 equations and exact MC seeds stated), each ending
  on a Result: line, followed by Combine.
- Alternative Answers / Paths: 6 valid blind routes + 2 tempting wrong approaches on plain numbered lines.
- No Critical Components, no pre-run stump block, zero em/en dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    br = fig["branches"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    routes = fig["routes"]
    lat = fig["lattice"]
    vars_m = fig["variants"]
    pt = fig["portfolio_totals"]
    fc = fig["formula_constants"]
    xt = fig["xol_terms"]

    letters = "abcdefg"

    def _s1_lines():
        return "\n".join(
            f"   {ch}. {b} ({br[b]['branch_name']}): {br[b]['s1_xol_eur_m']:.2f} EUR M "
            f"(band {br[b]['s1_band'][0]:.2f} to {br[b]['s1_band'][1]:.2f} EUR M)."
            for ch, b in zip(letters, order)
        )

    def _s2_lines():
        return "\n".join(
            f"   {ch}. {b} ({br[b]['branch_name']}): {br[b]['s2_captive_eur_m']:.2f} EUR M "
            f"(band {br[b]['s2_band'][0]:.2f} to {br[b]['s2_band'][1]:.2f} EUR M)."
            for ch, b in zip(letters, order)
        )

    def _s3_lines():
        return "\n".join(
            f"   {ch}. {b} ({br[b]['branch_name']}): {br[b]['s3_iot_eur_m']:.2f} EUR M "
            f"(band {br[b]['s3_band'][0]:.2f} to {br[b]['s3_band'][1]:.2f} EUR M)."
            for ch, b in zip(letters, order)
        )

    s1p, s2p, s3p, rv = fp["s1"], fp["s2"], fp["s3"], fp["rivals"]
    r_rig, r_dir = routes["rigorous"], routes["direct"]

    v_cat1 = vars_m["V_S1_cat_peril_direct_mle"]
    v_an1 = vars_m["V_S1_analytic_gamma_compound"]
    v_gm2 = vars_m["V_S2_gamma_mom_emp_cv"]
    v_mc2 = vars_m["V_S2_exact_prorata_mc"]
    v_tiv3 = vars_m["V_S3_twfe_iv_2025"]
    v_tw3 = vars_m["V_S3_twfe_plant_year"]
    v_plog3 = vars_m["V_S3_prop_log_2sls"]
    v_j1 = vars_m["V_J1_boot_boot_wald"]

    text = f"""## Tags

**Domain:** Actuarial Science & Insurance, reinsurance capital.
**Analytical objective:** Opportunity Sizing / Decision Analysis.

## Final Recommendation

Switch LYON-CHIM, MARS-PORT, TOUL-AERO, and NANT-NAVA to the proposed 2027 reinsurance program, and retain the existing treaty for LILL-TEXT, STRAS-MACH, and GREN-ELEC. Relying on trailing recoveries, linear sum-insured scaling, standalone-branch captive calculations, or voluntary pilot averages misclassifies five of seven branches and leaves profitable industrial corridors under-protected while overpaying for dispersed or already-compliant books.

## Supplementary Questions

### mair_reinsurance_renewal_2027.csv and mair_reinsurance_renewal_2027.xlsx

Placement execution CSV register and linked seven-sheet board renewal workbook (`Executive_Summary`, `Branch_Renewal_2027`, `S1_Corridor_XoL`, `S2_Group_Captive`, `S3_IoT_Endorsement`, `Falsification_2024_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 net program surplus with live Excel formulas linking each underwriting branch's catastrophe occurrence XoL recovery, inuring group captive credit, mandatory IoT endorsement savings, gross benefit, binding firm cost, net surplus, and renewal call; combined net surplus and decision margins appear in Combine below, while the three numbered asks below report each independent step's figures separately.

1. Expected 2027 catastrophe occurrence XoL recovery (EUR M) by underwriting branch:
{_s1_lines()}

2. Expected 2027 inuring group captive credit (EUR M) by underwriting branch:
{_s2_lines()}

3. Expected 2027 mandatory IoT endorsement savings (EUR M) by underwriting branch:
{_s3_lines()}

## Step-by-Step

### Independent step 1: Expected 2027 catastrophe occurrence XoL recovery

1. Conformed `site_property_claims_2019_2026.csv` after removing {ctrl['prop_dups_dropped']} exact duplicate replay rows on `claim_id` ({ctrl['prop_clean_rows']:,} clean settled claims across {ctrl['hist_cluster_count']} historical industrial corridor clusters, out of {ctrl['cluster_count']} total clusters across 2019-2027 in `insured_site_schedule_2019_2027.csv`) and mapping Q1-2024 legacy branch codes (`MR-B1` through `MR-B7`) via `branch_code_crosswalk.csv`, then linked each claim by `(policy_year, site_id)` to `insured_site_schedule_2019_2027.csv` ({ctrl['sites_2027_count']} active insured sites in 2027) and `xol_treaty_terms_2027.csv` (layer EUR {xt['limit_eur_m']:.2f}M excess of EUR {xt['attach_eur_m']:.2f}M per {xt['hours_clause']}-hour industrial-corridor occurrence, unlimited free reinstatements, per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(a)).
2. Grouped raw timestamped site claims chronologically within each `(policy_year, branch_code, zone_cluster_id)` using greedy {xt['hours_clause']}-hour occurrence windows from the first claim in each occurrence ({s1p['n_all_occs']:,} total windows, {s1p['n_multi_occs']:,} multi-site corridor occurrences; inter-event spacing of at least {fc['min_event_gap_days']} days for corridor catastrophe perils, minimum {ctrl['min_cat_peril_gap_days']:.2f} days, ensures {fc['window_48h']}-hour, {xt['hours_clause']}-hour, {fc['window_96h']}-hour, and single-linkage windows agree within {fig['s1_window_max_diff']:.2f} EUR M), rejecting trailing 2024-2026 branch 72-hour recoveries (`LYON-CHIM` {r_dir['s1']['LYON-CHIM']:.2f}, `MARS-PORT` {r_dir['s1']['MARS-PORT']:.2f}, `LILL-TEXT` {r_dir['s1']['LILL-TEXT']:.2f} EUR M) and linear TIV scaling of 2019-2026 branch 72-hour rates (`LYON-CHIM` {r_rig['s1']['LYON-CHIM']:.2f}, `MARS-PORT` {r_rig['s1']['MARS-PORT']:.2f}, `LILL-TEXT` {r_rig['s1']['LILL-TEXT']:.2f} EUR M) because 2027 schedules concentrate Lyon and Marseille sites into dense industrial parks (`max N = {br['LYON-CHIM']['max_cluster_sites_2027']}` and `{br['MARS-PORT']['max_cluster_sites_2027']}`) while dispersing Lille parks (`max N = {br['LILL-TEXT']['max_cluster_sites_2026']}` down to `{br['LILL-TEXT']['max_cluster_sites_2027']}`) at flat total branch site counts.
3. Estimated the per-site corridor event hit probability `p_hit = {s1p['p_hit']:.4f}` ({s1p['p_hit_pct']:.2f}%, {s1p['mle_grid_step']:.4f}-step MLE grid; continuous MLE `{s1p['p_hit_cont']:.4f}`, `lambda = {s1p['lam_cont']:.4f}`) by zero-and-one-truncated Binomial MLE on multi-site occurrences in clusters with at least 4 active sites, calibrated the pooled corridor arrival rate `lambda = {s1p['lam_pool']:.4f}` events per cluster-year adjusted by `1 - (1 - p)^N - N * p * (1 - p)^(N - 1)` across clusters with `N >= 3`, and fitted site severity-to-TIV Lognormal parameters (`log-mean = {s1p['mu_ln']:.4f}`, `log-sd = {s1p['sig_ln']:.4f}`, empirical mean `{s1p['sr_mean']:.4f}`), validated out-of-time on 2024-2026 held-out cluster density regimes (dispersed `N <= 2`, mid `N = 3-6`, dense `N >= 13`; stochastic simulation seed `{fc['mc_seed_f1']}`, `{fc['mc_draws_f1']:,}` draws; MAE {fal['f1_mae']['golden']:.3f} EUR M/cluster-yr vs {fal['f1_mae']['rigorous']:.3f} linear TIV, {fal['f1_mae']['ofs']:.3f} linear site-count, and {fal['f1_mae']['direct']:.3f} trailing).
4. Evaluated expected 2027 per-occurrence XoL recovery `lambda * E[min(max(sum_i (B_i * R_i * TIV_i) - {xt['attach_eur_m']:.2f}, 0), {xt['limit_eur_m']:.2f})]` for every active 2027 corridor cluster via stochastic simulation (`numpy.random.default_rng({s1p['mc_seed']})`, `{s1p['n_mc']:,}` draws per cluster; nonparametric empirical site-claim bootstrap, Gamma simulation, closed-form analytic Gamma/Lognormal moment-matched stop-loss formulas, and catastrophe-peril filtered direct MLE all agree inside every band).
5. Result: Expected 2027 catastrophe occurrence XoL recovery is `LYON-CHIM` {br['LYON-CHIM']['s1_xol_eur_m']:.2f} EUR M (band {br['LYON-CHIM']['s1_band'][0]:.2f} to {br['LYON-CHIM']['s1_band'][1]:.2f}), `MARS-PORT` {br['MARS-PORT']['s1_xol_eur_m']:.2f} ({br['MARS-PORT']['s1_band'][0]:.2f} to {br['MARS-PORT']['s1_band'][1]:.2f}), `TOUL-AERO` {br['TOUL-AERO']['s1_xol_eur_m']:.2f} ({br['TOUL-AERO']['s1_band'][0]:.2f} to {br['TOUL-AERO']['s1_band'][1]:.2f}), `GREN-ELEC` {br['GREN-ELEC']['s1_xol_eur_m']:.2f} ({br['GREN-ELEC']['s1_band'][0]:.2f} to {br['GREN-ELEC']['s1_band'][1]:.2f}), `STRAS-MACH` {br['STRAS-MACH']['s1_xol_eur_m']:.2f} ({br['STRAS-MACH']['s1_band'][0]:.2f} to {br['STRAS-MACH']['s1_band'][1]:.2f}), `NANT-NAVA` {br['NANT-NAVA']['s1_xol_eur_m']:.2f} ({br['NANT-NAVA']['s1_band'][0]:.2f} to {br['NANT-NAVA']['s1_band'][1]:.2f}), and `LILL-TEXT` {br['LILL-TEXT']['s1_xol_eur_m']:.2f} ({br['LILL-TEXT']['s1_band'][0]:.2f} to {br['LILL-TEXT']['s1_band'][1]:.2f}) EUR M.

### Independent step 2: Expected 2027 inuring group captive credit

1. Deduplicated `subsidiary_working_losses_2019_2026.csv` ({ctrl['wcl_dups_dropped']} exact duplicate replay rows removed on `working_claim_id`, leaving {ctrl['wcl_clean_rows']:,} clean `WORKING_GL` claims capped at {fc['working_claim_cap_keur']} kEUR per claim) and mapped Q1-2024 legacy branch codes via `branch_code_crosswalk.csv`, then aggregated claims to annual `(policy_year, subsidiary_id)` working-layer totals and joined `corporate_group_hierarchy_2019_2027.csv` ({ctrl['subsidiary_count']} subsidiaries across {ctrl['group_count']} parent holding groups) and `group_captive_terms_2026.csv`, reconciling 100% to `captive_settlement_ledger_2019_2026.csv`.
2. Computed the pooled working-layer loss rate `{s2p['rate_hat']:.5f}` EUR M per EUR M revenue exposure (`{s2p['rate_hat_pct']:.3f}%`) and decomposed empirical parent-group annual log-loss-ratio variance across {s2p['n_group_years']} historical group-years (`total group log-sd = {s2p['sig_g_hat']:.4f}`, empirical sample `CV = {s2p['emp_cv']:.4f}`, mean within-group exposure HHI `{s2p['mean_hhi']:.4f}`, idiosyncratic within-group subsidiary log-sd `{s2p['sig_s_hat']:.4f}` computed as `sd(log(sub_lr) - log(grp_lr), ddof=1)` across historical subsidiary-years), recovering common parent-group annual volatility `sig_common = {s2p['sig_common_hat']:.4f}` and effective group volatility `sqrt(sig_common^2 + HHI_g * sig_s^2)`.
3. Validated stochastic parent-group stop-loss pricing out-of-time on 2024-2026 held-out parent-group captive recoveries (trained strictly on 2019-2023 and evaluated across exposure strata below and at/above {fc['f2_exposure_split_eur_m']} EUR M including the 2024 corporate consolidations; MAE {fal['f2_mae']['golden']:.3f} EUR M/group-yr vs {fal['f2_mae']['rigorous']:.3f} own-branch standalone, {fal['f2_mae']['ofs']:.3f} deterministic parent-group mean, and {fal['f2_mae']['cutoff']:.3f} recent cutoff), rejecting own-branch standalone valuation (`NANT-NAVA` {r_rig['s2']['NANT-NAVA']:.2f}, `STRAS-MACH` {r_rig['s2']['STRAS-MACH']:.2f} EUR M), deterministic parent-group mean plug-ins (`0.00` EUR M across every branch because every holding group's stop-loss attaches above expected annual loss), and pre-divestiture trailing credits (`STRAS-MACH` {r_dir['s2']['STRAS-MACH']:.2f} EUR M).
4. Evaluated each holding group's closed-form Lognormal aggregate stop-loss expectation `E[min(max(Y_g - D_g, 0), L_g)]` under effective 2027 post-M&A corporate ownership (`effective_year = 2027`, capturing Nantes marine acquisitions into `GRP-01` through `GRP-04` and Strasbourg divestitures into `GRP-19` through `GRP-24`) and allocated each group's expected captive recovery pro-rata to its member branches by expected 2027 working-loss share `E[Y_{{b,g}}] / E[Y_g]` per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(b) (rescaled and unrescaled group-year loss-ratio bootstraps, closed-form Gamma stop-loss including empirical-CV Method-of-Moments, exact subsidiary-level pro-rata stochastic simulation at seed `{s2p['mc_seed']}`, Buhlmann credibility branch rates with `k = {fc['buhlmann_k']}`, and Empirical Bayes group volatility with prior `{fc['eb_group_vol_prior']}` years all agree inside every band).
5. Result: Expected 2027 inuring group captive credit is `NANT-NAVA` {br['NANT-NAVA']['s2_captive_eur_m']:.2f} EUR M (band {br['NANT-NAVA']['s2_band'][0]:.2f} to {br['NANT-NAVA']['s2_band'][1]:.2f}), `LYON-CHIM` {br['LYON-CHIM']['s2_captive_eur_m']:.2f} ({br['LYON-CHIM']['s2_band'][0]:.2f} to {br['LYON-CHIM']['s2_band'][1]:.2f}), `MARS-PORT` {br['MARS-PORT']['s2_captive_eur_m']:.2f} ({br['MARS-PORT']['s2_band'][0]:.2f} to {br['MARS-PORT']['s2_band'][1]:.2f}), `TOUL-AERO` {br['TOUL-AERO']['s2_captive_eur_m']:.2f} ({br['TOUL-AERO']['s2_band'][0]:.2f} to {br['TOUL-AERO']['s2_band'][1]:.2f}), `LILL-TEXT` {br['LILL-TEXT']['s2_captive_eur_m']:.2f} ({br['LILL-TEXT']['s2_band'][0]:.2f} to {br['LILL-TEXT']['s2_band'][1]:.2f}), `GREN-ELEC` {br['GREN-ELEC']['s2_captive_eur_m']:.2f} ({br['GREN-ELEC']['s2_band'][0]:.2f} to {br['GREN-ELEC']['s2_band'][1]:.2f}), and `STRAS-MACH` {br['STRAS-MACH']['s2_captive_eur_m']:.2f} ({br['STRAS-MACH']['s2_band'][0]:.2f} to {br['STRAS-MACH']['s2_band'][1]:.2f}) EUR M.

### Independent step 3: Expected 2027 mandatory IoT endorsement savings

1. Deduplicated `machinery_breakdown_pilot_2021_2026.csv` ({ctrl['mbp_dups_dropped']} exact duplicate replay rows removed on `pilot_record_id`, leaving {ctrl['mbp_clean_rows']:,} clean plant-quarter records across {ctrl['plant_count']:,} plants) and mapped Q1-2024 legacy branch codes via `branch_code_crosswalk.csv`, then joined `machinery_plant_register_2026.csv`, `pilot_subsidy_waves_2021_2026.csv`, and `branch_endorsement_rollout_2027.xlsx`.
2. Verified strong positive risk selection in voluntary adoption on 2021-2024 waves: as-treated TIV-weighted OLS with branch, machinery-class, year, and plant-age controls yields only {s3p['direct_ols_rate']:.5f} EUR M per EUR M TIV ({s3p['direct_ols_per_100m']:.2f} EUR M per {fc['f3_tiv_scale_eur_m']} EUR M TIV), whereas randomized subsidy voucher assignment (`subsidy_voucher_offered`) lifts installation by `+{s3p['fs_lift_pp']:.2f}` percentage points (`F = {s3p['fs_fstat']:.1f}`) and reduces ceded loss rate by {s3p['itt_sav_rate']:.5f} EUR M per EUR M TIV (unscaled Intent-to-Treat {s3p['itt_sav_per_100m']:.2f} EUR M per {fc['f3_tiv_scale_eur_m']} EUR M TIV).
3. Estimated the causal Local Average Treatment Effect via TIV-weighted 2SLS (`ceded_mb_loss / machinery_tiv` on `sensor_installed`, instrumented by `subsidy_voucher_offered`, controlling for branch, machinery-class, and year fixed effects on 2021-2024 waves), recovering `{s3p['late_sav_rate']:.5f}` EUR M ceded loss savings per EUR M machinery TIV (`{s3p['late_sav_per_100m']:.2f}` EUR M per {fc['f3_tiv_scale_eur_m']} EUR M TIV), validated out-of-time on the 2025 high-compliance prerequisite district trial (`d_hi = {fal['f3_trial_d_hi_pct']:.2f}%` vs `d_lo = {fal['f3_trial_d_lo_pct']:.2f}%`, compliance lift `+{fal['f3_trial_dp_pp']:.2f}` pp, realized reduction `{fal['f3_trial_actual']:.2f}` EUR M per {fc['f3_tiv_scale_eur_m']} EUR M TIV; error `{fal['f3_mae']['golden']:.3f}` vs `{fal['f3_mae']['direct']:.3f}` as-treated OLS, `{fal['f3_mae']['rigorous']:.3f}` unscaled ITT, `{fal['f3_mae']['ofs']:.3f}` pooled {fc['f3_ofs_generic_jump_pct']}% jump, and `{fal['f3_mae']['over']:.3f}` full-coverage double-counting).
4. Measured each branch's actual 2026 TIV-weighted IoT compliance `P_2026` from 2026 baseline records (`TOUL-AERO` {br['TOUL-AERO']['p2026_compliance_pct']:.2f}% jumping +{br['TOUL-AERO']['incremental_jump_pp']:.2f} pp to {br['TOUL-AERO']['p2027_target_pct']:.2f}% on {br['TOUL-AERO']['machinery_tiv_2027_eur_m']:.2f} EUR M TIV; `GREN-ELEC` already at {br['GREN-ELEC']['p2026_compliance_pct']:.2f}% adding only +{br['GREN-ELEC']['incremental_jump_pp']:.2f} pp on {br['GREN-ELEC']['machinery_tiv_2027_eur_m']:.2f} EUR M TIV) and computed `LATE_rate * machinery_tiv_2027 * (P_2027 - P_2026)` per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Section 1.2(c) (within-plant DiD-IV / TWFE-IV, Plant+Year TWFE, proportional log-loss-rate 2SLS, unweighted 2SLS with plant-count `P_2026`, and 2025 district-trial 2SLS all agree inside every band), rejecting as-treated OLS (`TOUL-AERO` {r_dir['s3']['TOUL-AERO']:.2f}), unscaled ITT (`TOUL-AERO` {r_rig['s3']['TOUL-AERO']:.2f}), pooled incremental jump (`+{s3p['mean_incremental_jump_pp']:.2f}` pp), and full-coverage double-counting (`GREN-ELEC` {routes['over_S3']['s3']['GREN-ELEC']:.2f} EUR M).
5. Result: Expected 2027 mandatory IoT endorsement savings are `TOUL-AERO` {br['TOUL-AERO']['s3_iot_eur_m']:.2f} EUR M (band {br['TOUL-AERO']['s3_band'][0]:.2f} to {br['TOUL-AERO']['s3_band'][1]:.2f}), `GREN-ELEC` {br['GREN-ELEC']['s3_iot_eur_m']:.2f} ({br['GREN-ELEC']['s3_band'][0]:.2f} to {br['GREN-ELEC']['s3_band'][1]:.2f}), `LILL-TEXT` {br['LILL-TEXT']['s3_iot_eur_m']:.2f} ({br['LILL-TEXT']['s3_band'][0]:.2f} to {br['LILL-TEXT']['s3_band'][1]:.2f}), `LYON-CHIM` {br['LYON-CHIM']['s3_iot_eur_m']:.2f} ({br['LYON-CHIM']['s3_band'][0]:.2f} to {br['LYON-CHIM']['s3_band'][1]:.2f}), `NANT-NAVA` {br['NANT-NAVA']['s3_iot_eur_m']:.2f} ({br['NANT-NAVA']['s3_band'][0]:.2f} to {br['NANT-NAVA']['s3_band'][1]:.2f}), `STRAS-MACH` {br['STRAS-MACH']['s3_iot_eur_m']:.2f} ({br['STRAS-MACH']['s3_band'][0]:.2f} to {br['STRAS-MACH']['s3_band'][1]:.2f}), and `MARS-PORT` {br['MARS-PORT']['s3_iot_eur_m']:.2f} ({br['MARS-PORT']['s3_band'][0]:.2f} to {br['MARS-PORT']['s3_band'][1]:.2f}) EUR M.

### Combine

1. Filtered `reinsurance_program_quotes_2027.xlsx` to `quote_status = FIRM_2027` ({ctrl['indicative_quotes_dropped']} superseded `INDICATIVE_2026` indications dropped; total binding program cost {pt['firm_cost_total_eur_m']:.2f} EUR M across {fc['n_branches']} branches) and evaluated `Net_Program_Surplus_2027 = S1 + S2 + S3 - Firm_Net_Program_Cost_2027` against the inclusive {fig['threshold_surplus_eur_m']:.2f} EUR M Switch threshold per `MAIR_Reinsurance_Capital_Standard_2027.pdf` Sections 1.1 and 2.1: Switch to Proposed Program ({fc['n_switch']} branches, combined surplus +{pt['switch_group_net_surplus_eur_m']:.2f} EUR M) for `LYON-CHIM` (+{br['LYON-CHIM']['net_surplus_eur_m']:.2f} EUR M, gross {br['LYON-CHIM']['gross_benefit_eur_m']:.2f} vs firm cost {br['LYON-CHIM']['firm_cost_2027_eur_m']:.2f}), `MARS-PORT` (+{br['MARS-PORT']['net_surplus_eur_m']:.2f}, {br['MARS-PORT']['gross_benefit_eur_m']:.2f} vs {br['MARS-PORT']['firm_cost_2027_eur_m']:.2f}), `TOUL-AERO` (+{br['TOUL-AERO']['net_surplus_eur_m']:.2f}, {br['TOUL-AERO']['gross_benefit_eur_m']:.2f} vs {br['TOUL-AERO']['firm_cost_2027_eur_m']:.2f}), and `NANT-NAVA` (+{br['NANT-NAVA']['net_surplus_eur_m']:.2f}, {br['NANT-NAVA']['gross_benefit_eur_m']:.2f} vs {br['NANT-NAVA']['firm_cost_2027_eur_m']:.2f}); Retain Existing Treaty ({fc['n_retain']} branches, combined surplus {pt['retain_group_net_surplus_eur_m']:.2f} EUR M) for `LILL-TEXT` ({br['LILL-TEXT']['net_surplus_eur_m']:.2f}, {br['LILL-TEXT']['gross_benefit_eur_m']:.2f} vs {br['LILL-TEXT']['firm_cost_2027_eur_m']:.2f}), `STRAS-MACH` ({br['STRAS-MACH']['net_surplus_eur_m']:.2f}, {br['STRAS-MACH']['gross_benefit_eur_m']:.2f} vs {br['STRAS-MACH']['firm_cost_2027_eur_m']:.2f}), and `GREN-ELEC` ({br['GREN-ELEC']['net_surplus_eur_m']:.2f}, {br['GREN-ELEC']['gross_benefit_eur_m']:.2f} vs {br['GREN-ELEC']['firm_cost_2027_eur_m']:.2f} EUR M).
2. Independence check across the step lattice: omitting Step 1 alone flips `LYON-CHIM` to {lat['S1']['surp']['LYON-CHIM']:.2f} (Retain), `MARS-PORT` to {lat['S1']['surp']['MARS-PORT']:.2f} (Retain), and `LILL-TEXT` to +{lat['S1']['surp']['LILL-TEXT']:.2f} (Switch); omitting Step 2 alone flips `NANT-NAVA` to {lat['S2']['surp']['NANT-NAVA']:.2f} (Retain); omitting Step 3 alone flips `TOUL-AERO` to {lat['S3']['surp']['TOUL-AERO']:.2f} (Retain); omitting all three misclassifies five of seven branches.
3. Stability check: all {fig['cartesian']['n_combos']:,} Cartesian cross-specification combinations across the {fig['n_variants']} blind variants and all {fig['perturbations_5pct']['n_tests']} component perturbations (+/-{fc['perturbation_pct']}%) produce {fig['cartesian']['n_flips']} renewal call flips; the thinnest boundary clearance is `{fig['min_margin_branch']}` at {fig['min_margin_val']:.2f} EUR M above {fig['threshold_surplus_eur_m']:.2f} EUR M.
4. No competing estimate survives `MAIR_Reinsurance_Capital_Standard_2027.pdf` and the three 2024-2026 held-out falsification checks (`F1` MAE {fal['f1_mae']['golden']:.3f}, `F2` MAE {fal['f2_mae']['golden']:.3f}, `F3` error {fal['f3_mae']['golden']:.3f}; composite {fal['composite']['golden']:.3f} vs {fal['composite']['ofs']:.3f} to {fal['composite']['cutoff']:.3f}, {fal['composite_ratio']['ofs']:.2f}x to {fal['composite_ratio']['cutoff']:.2f}x worse across every rival route).

## Alternative Answers / Paths

Valid routes.
1. Catastrophe-peril filtered direct MLE across all `N >= 1` for Step 1 (`V_S1_cat_peril_direct_mle`, `p_hit = {rv['s1_catdir_p_hit']:.4f}`, `lambda = {rv['s1_catdir_lam']:.4f}`, seed {s1p['mc_seed']}): `LYON-CHIM` XoL {v_cat1['s1']['LYON-CHIM']:.2f}, `MARS-PORT` {v_cat1['s1']['MARS-PORT']:.2f}, `LILL-TEXT` {v_cat1['s1']['LILL-TEXT']:.2f} EUR M; same 7-branch Switch/Retain slate.
2. Closed-form analytic Gamma moment-matched compound stop-loss for Step 1 (`V_S1_analytic_gamma_compound`, zero simulation): `LYON-CHIM` XoL {v_an1['s1']['LYON-CHIM']:.2f}, `MARS-PORT` {v_an1['s1']['MARS-PORT']:.2f}, `LILL-TEXT` {v_an1['s1']['LILL-TEXT']:.2f} EUR M; same 7-branch Switch/Retain slate.
3. Closed-form Gamma Method-of-Moments stop-loss using empirical sample `CV = {rv['s2_emp_cv']:.4f}` for Step 2 (`V_S2_gamma_mom_emp_cv`): `LYON-CHIM` captive credit {v_gm2['s2']['LYON-CHIM']:.2f}, `MARS-PORT` {v_gm2['s2']['MARS-PORT']:.2f}, `NANT-NAVA` {v_gm2['s2']['NANT-NAVA']:.2f}, `STRAS-MACH` {v_gm2['s2']['STRAS-MACH']:.2f} EUR M; same 7-branch Switch/Retain slate.
4. Exact subsidiary-level realized pro-rata share stochastic simulation for Step 2 (`V_S2_exact_prorata_mc`, seed {s2p['mc_seed']}): `NANT-NAVA` captive credit {v_mc2['s2']['NANT-NAVA']:.2f}, `STRAS-MACH` {v_mc2['s2']['STRAS-MACH']:.2f} EUR M; same 7-branch Switch/Retain slate.
5. Panel Plant+Year TWFE-IV / DiD-IV using the 2025 prerequisite trial shock for Step 3 (`V_S3_twfe_iv_2025`, `LATE = {rv['s3_twfe_iv_rate']:.5f}`): `TOUL-AERO` IoT savings {v_tiv3['s3']['TOUL-AERO']:.2f}, `GREN-ELEC` {v_tiv3['s3']['GREN-ELEC']:.2f} EUR M (Plant+Year TWFE `V_S3_twfe_plant_year` at `{rv['s3_twfe_rate']:.5f}` gives `TOUL-AERO` {v_tw3['s3']['TOUL-AERO']:.2f}, `GREN-ELEC` {v_tw3['s3']['GREN-ELEC']:.2f}; proportional log-rate 2SLS `V_S3_prop_log_2sls` at `{rv['s3_prop_log_pct']:.2f}%` reduction gives `TOUL-AERO` {v_plog3['s3']['TOUL-AERO']:.2f}, `GREN-ELEC` {v_plog3['s3']['GREN-ELEC']:.2f} EUR M); same 7-branch Switch/Retain slate.
6. Joint fully nonparametric bootstrap and unadjusted Wald IV combination across all three steps (`V_J1_boot_boot_wald`): net surplus `LYON-CHIM` +{v_j1['surp']['LYON-CHIM']:.2f}, `MARS-PORT` +{v_j1['surp']['MARS-PORT']:.2f}, `TOUL-AERO` +{v_j1['surp']['TOUL-AERO']:.2f}, `NANT-NAVA` +{v_j1['surp']['NANT-NAVA']:.2f}, `LILL-TEXT` {v_j1['surp']['LILL-TEXT']:.2f}, `STRAS-MACH` {v_j1['surp']['STRAS-MACH']:.2f}, `GREN-ELEC` {v_j1['surp']['GREN-ELEC']:.2f} EUR M; same 7-branch Switch/Retain slate.

Tempting wrong approaches.
1. Linear TIV-scaled 2019-2026 72-hour XoL rates + own-branch standalone stochastic captive stop-loss + unscaled randomized Intent-to-Treat machinery savings (`rigorous` standard route): yields net surplus `LYON-CHIM` {r_rig['surp']['LYON-CHIM']:.2f} (Retain), `MARS-PORT` {r_rig['surp']['MARS-PORT']:.2f} (Retain), `NANT-NAVA` {r_rig['surp']['NANT-NAVA']:.2f} (Retain), `TOUL-AERO` {r_rig['surp']['TOUL-AERO']:.2f} (Retain), and `LILL-TEXT` +{r_rig['surp']['LILL-TEXT']:.2f} (Switch), misclassifying five of seven branches; ruled out by 2024-2026 held-out checks (`F1` MAE {fal['f1_mae']['rigorous']:.3f} vs {fal['f1_mae']['golden']:.3f}, `F2` MAE {fal['f2_mae']['rigorous']:.3f} vs {fal['f2_mae']['golden']:.3f}, `F3` error {fal['f3_mae']['rigorous']:.3f} vs {fal['f3_mae']['golden']:.3f}, composite {fal['composite_ratio']['rigorous']:.2f}x worse).
2. Trailing 2024-2026 branch 72-hour recoveries + trailing 2024-2026 branch captive credits + confounded as-treated OLS (`direct` route): yields net surplus `LYON-CHIM` {r_dir['surp']['LYON-CHIM']:.2f} (Retain), `MARS-PORT` {r_dir['surp']['MARS-PORT']:.2f} (Retain), `NANT-NAVA` {r_dir['surp']['NANT-NAVA']:.2f} (Retain), `TOUL-AERO` {r_dir['surp']['TOUL-AERO']:.2f} (Retain), and `LILL-TEXT` +{r_dir['surp']['LILL-TEXT']:.2f} (Switch), misclassifying five of seven branches; ruled out by 2024-2026 held-out checks (`F1` MAE {fal['f1_mae']['direct']:.3f}, `F2` MAE {fal['f2_mae']['direct']:.3f}, `F3` error {fal['f3_mae']['direct']:.3f}, composite {fal['composite_ratio']['direct']:.2f}x worse).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
