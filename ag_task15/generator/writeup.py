#!/usr/bin/env python3
"""ag_task15/generator/writeup.py -- Emit ag_task15/submission.md strictly from generator/figures.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def build_writeup(out_dir=None):
    base_dir = os.path.abspath(out_dir) if out_dir else TASK_DIR
    figures_path = os.path.join(base_dir, "generator", "figures.json")
    submission_path = os.path.join(base_dir, "submission.md")

    with open(figures_path, "r", encoding="utf-8") as f:
        fig = json.load(f)

    b = fig["bands"]
    h = fig["hurried"]
    vr = fig["valid_routes"]

    def _sgbp(val):
        return f"+GBP {val:.2f}" if val >= 0 else f"GBP {val:.2f}"

    lines = [
        "## Tags",
        "",
        "Domain: Product Analytics (Monetization & Subscriptions)",
        "Analysis Type: Opportunity Sizing & Decision Support",
        "Deliverables: bramley_flexplus_payback_model.xlsx, bramley_flexplus_payback_sizing.py",
        "",
        "## Final Recommendation",
        "",
        (
            "Bramley Flex recovers its upfront Flex-Plus and drop-in pod buildout outlay in Q1 FY2028, "
            "rejecting earlier Q4 FY2027 recovery and Beyond FY2028 deferral. "
            f"Reconciling the {fig['n_renewing']} scheduled FY2027-FY2028 corporate renewals requires "
            f"{fig['F1a']:,.1f} physical floorplate desks (a {fig['F1b']:.3f}x physical-to-billed ratio and "
            f"GBP {fig['F1c']:,.1f} thousand per year in annualized bay-slack lease overhead). "
            f"Pre-enrollment causal attribution of the 2024-2026 Flex-Plus pilot delivers +GBP {fig['F2a']:.2f} "
            f"per baseline seat-month in net subscription revenue and +{fig['F2b']:.2f} percentage points in "
            f"12-month seat expansion (GBP {fig['F2c']:,.1f} thousand in cumulative two-year gross subscription revenue). "
            f"Time-stratified occupancy inversion across all {fig['n_pods']} shared drop-in pods recovers "
            f"{fig['F3a']:.2f} thousand annual billable visits ({fig['F3b']:.3f} visits per pod-hour at Tier-1 hubs "
            f"during peak midday hours) and GBP {fig['F3c']:,.1f} thousand per year in annualized net pod contribution."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### bramley_flexplus_payback_model.xlsx",
        "Six-sheet live-formula workbook opening on the Q1 FY2028 payback trajectory with reconciled floorplate, pilot causal lift, drop-in pod demand, and capital outlay schedules.",
        "",
        "1. Account-level physical floorplate footprint and bay-slack lease overhead across the scheduled FY2027-FY2028 renewing corporate accounts:",
        f"a. Total reconciled physical floorplate desks required: {fig['F1a']:,.1f} desks (acceptable range {b['F1a'][0]:,.0f} to {b['F1a'][1]:,.0f} desks).",
        f"b. Renewing cohort physical-to-billed desk ratio: {fig['F1b']:.3f}x (acceptable range {b['F1b'][0]:.3f}x to {b['F1b'][1]:.3f}x).",
        f"c. Annualized unbillable structural bay-slack landlord lease overhead across the full renewing cohort: GBP {fig['F1c']:,.1f} thousand per year (acceptable range GBP {b['F1c'][0]:,.1f} thousand to GBP {b['F1c'][1]:,.1f} thousand per year).",
        "",
        "2. Causal Flex-Plus corporate subscription uplift estimated on flex-eligible accounts from the 2024-2026 pilot:",
        f"a. Monthly net subscription revenue lift per baseline contracted seat: +GBP {fig['F2a']:.2f} per baseline seat-month (acceptable range +GBP {b['F2a'][0]:.2f} to +GBP {b['F2a'][1]:.2f}).",
        f"b. Twelve-month corporate seat expansion rate lift: +{fig['F2b']:.2f} percentage points (acceptable range +{b['F2b'][0]:.2f} to +{b['F2b'][1]:.2f} percentage points).",
        f"c. Cumulative two-year gross Flex-Plus subscription revenue uplift across Q1 FY2027 through Q4 FY2028 at {fig['adoption_share_pct']:.1f}% adoption: GBP {fig['F2c']:,.1f} thousand (acceptable range GBP {b['F2c'][0]:,.1f} thousand to GBP {b['F2c'][1]:,.1f} thousand).",
        "",
        "### bramley_flexplus_payback_sizing.py",
        "Standalone reproducible Python script rebuilding all quarterly cash-flow figures, underlying drivers, and structural checks directly from the operating extracts.",
        "",
        "3. Annualized billable drop-in collaboration pod demand and metered contribution across all 16 UK hubs:",
        f"a. Annualized distinct drop-in pod visits across all {fig['n_pods']} pods: {fig['F3a']:.2f} thousand visits per year (acceptable range {b['F3a'][0]:.2f} thousand to {b['F3a'][1]:.2f} thousand visits per year).",
        f"b. Tier-1 hub peak Tuesday-Thursday midday (10:00-15:00) arrival intensity: {fig['F3b']:.3f} visits per pod-hour (acceptable range {b['F3b'][0]:.3f} to {b['F3b'][1]:.3f} visits per pod-hour).",
        f"c. Annualized metered drop-in pod net incremental contribution at GBP {fig['pod_contrib_per_visit_gbp']:.2f} per visit: GBP {fig['F3c']:,.1f} thousand per year (acceptable range GBP {b['F3c'][0]:,.1f} thousand to GBP {b['F3c'][1]:,.1f} thousand per year).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Account-level physical structural bay-module floorplate reconciliation",
        (
            f"1. Evaluated aggregate historical desk scaling on the {fig['n_audit_rows']} surveyor audits in "
            f"`hub_floorplate_audit_ledger_2024_2026.csv`: regressing net occupied desks on billed seats with "
            f"hub fixed effects produces a near-linear slope of {fig['s1_hub_fe_slope']:.3f}x (R^2 = {fig['s1_hub_fe_r2']:.4f}), "
            f"and the pooled historical ratio is {fig['s1_pooled_hist_ratio']:.3f}x. Applying either aggregate factor "
            f"to the {fig['n_renewing']} renewing corporate accounts ({fig['renewing_billed_seats']:,} billed seats in "
            f"`fy2027_2028_renewal_schedule.csv`) projects only {h['s1_fe_slope_desks']:,.1f} desks (Hub-FE) or "
            f"{h['s1_hist_ratio_desks']:,.1f} desks (hub ratio), severely understating floorplate demand."
        ),
        (
            f"2. Derived each hub's structural bay module (desks per demisable acoustic bay) by dividing "
            f"`structural_bay_sqft` by `desk_density_sqft` in `hub_property_lease_schedule.tsv` (yielding 8, 12, "
            f"or 16 desks per bay across the {fig['n_hubs']} hubs) and paired that geometry with monthly tenant rosters in "
            f"`tenant_contracts_2024_2026.csv` and suite partitioning conventions in `estates_and_telemetry_notes.txt`."
        ),
        (
            f"3. Audited physical space conservation across all {fig['n_audit_rows']} historical hub-month surveyor "
            f"records by assigning whole indivisible bays ceil(billed_seats / bay_desks) * bay_desks to every "
            f"`PRIVATE_SUITE` account and exact 1.0x desks to every `COWORKING_FLEX` account: summed exact physical "
            f"desks reconcile net occupied surveyor desks across the network to {fig['s1_conservation_gap_pct']:.2f}% "
            f"(whereas linear {fig['s1_hub_fe_slope']:.3f}x scaling violates whole-bay acoustic partitioning because "
            f"historical audits are dominated by large {fig['n_anchors']}-account anchor leases, masking the heavier "
            f"proportional bay slack of smaller {fig['s1_mean_ren_seats']:.1f}-seat renewing SME suites)."
        ),
        (
            f"4. Applied whole-bay allocation to the {fig['renewing_private_suite_orgs']} `PRIVATE_SUITE` accounts "
            f"and 1.0x allocation to the {fig['renewing_coworking_flex_orgs']} `COWORKING_FLEX` accounts in "
            f"`fy2027_2028_renewal_schedule.csv`, pricing unbilled physical desk overhead at each hub's monthly "
            f"`landlord_desk_cost_gbp` across each renewal quarter."
        ),
        (
            f"Result: {fig['F1a']:,.1f} reconciled physical floorplate desks (band {b['F1a'][0]:,.0f} to "
            f"{b['F1a'][1]:,.0f}), {fig['F1b']:.3f}x physical-to-billed desk ratio (band {b['F1b'][0]:.3f}x to "
            f"{b['F1b'][1]:.3f}x), and GBP {fig['F1c']:,.1f} thousand per year annualized structural bay-slack lease "
            f"overhead (band GBP {b['F1c'][0]:,.1f} thousand to GBP {b['F1c'][1]:,.1f} thousand)."
        ),
        "",
        "### Independent step 2: Pre-enrollment longitudinal causal attribution of Flex-Plus subscription uplift",
        (
            f"1. Standardized CRM spacing and casing across `tenant_monthly_ops_2024_2026.csv` and linked monthly "
            f"billed seats from `tenant_contracts_2024_2026.csv`, filtering strictly to the {fig['n_flex_eligible']} "
            f"flex-eligible accounts active throughout the review window ({fig['n_pilot']} early pilot adopters and "
            f"{fig['n_renewing']} scheduled non-pilot renewals) while excluding the {fig['n_anchors']} locked "
            f"post-2028 anchor leases, {fig['n_exited']} prior exited accounts, and {fig['n_new_signup']} post-2024 "
            f"new signups per `bramley_flexplus_capex_memo_oct2026.docx`."
        ),
        (
            f"2. Tested the hurried alternatives on May-Oct 2026 vs Jul-Nov 2024 revenue and seat changes: "
            f"unadjusted pilot difference-in-differences yields {_sgbp(h['s2_unadj_did_att_rev'])} per baseline "
            f"seat-month due to strong positive pre-enrollment growth selection, whereas kitchen-sink regression "
            f"(R^2 = {fig['s2_kitchen_r2']:.4f}), kitchen-sink doubly-robust estimation, and 1-month lagged controls "
            f"collapse the estimate to {_sgbp(h['s2_kitchen_twfe_att_rev'])}, {_sgbp(h['s2_kitchen_dr_att_rev'])}, "
            f"and {_sgbp(h['s2_lag1_att_rev'])} per baseline seat-month respectively."
        ),
        (
            f"3. Ran an enrollment-month event-study check (comparing 3 months post-enrollment against 3 months "
            f"pre-enrollment across all {fig['n_pilot']} pilot accounts): monthly Tuesday-Thursday badge utilization "
            f"jumps by +{fig['s2_es_badge_jump_pp']:.2f} percentage points, meeting-room overage billings shift by "
            f"GBP {fig['s2_es_overage_jump_gbp']:.1f} per account-month, and account NPS pulse climbs by "
            f"+{fig['s2_es_nps_jump_pts']:.2f} points immediately at enrollment. Conditioning on post-enrollment "
            f"or 1-month-lagged realizations of those three metrics blocks true Flex-Plus mediated uplift and "
            f"introduces collider bias."
        ),
        (
            f"4. Froze all adjustment covariates strictly at pre-enrollment baselines (pre-enrollment six-month growth, "
            f"May 2024 initial seats and tenure, vertical, suite type, hub tier, and Jul-Nov 2024 pre-pilot badge, "
            f"overage, and NPS averages) and fit doubly-robust difference-in-differences across the "
            f"{fig['n_flex_eligible']} flex-eligible accounts, then phased cumulative gross subscription revenue "
            f"across Q1 FY2027-Q4 FY2028 at {fig['adoption_share_pct']:.1f}% adoption across "
            f"`fy2027_2028_renewal_schedule.csv`."
        ),
        (
            f"Result: +GBP {fig['F2a']:.2f} per baseline seat-month net subscription revenue lift (band "
            f"+GBP {b['F2a'][0]:.2f} to +GBP {b['F2a'][1]:.2f}), +{fig['F2b']:.2f} percentage points 12-month seat "
            f"expansion lift (band +{b['F2b'][0]:.2f} to +{b['F2b'][1]:.2f} pp), and GBP {fig['F2c']:,.1f} thousand "
            f"cumulative two-year gross subscription revenue uplift (band GBP {b['F2c'][0]:,.1f} thousand to "
            f"GBP {b['F2c'][1]:,.1f} thousand)."
        ),
        "",
        "### Independent step 3: Time-stratified occupancy inversion for shared drop-in collaboration pods",
        (
            f"1. Parsed all {fig['n_pod_episodes']:,} ceiling passive infrared occupancy intervals in "
            f"`pod_occupancy_episodes_2025_2026.csv` alongside each hub's pod count and annual open workday calendar "
            f"in `hub_property_lease_schedule.tsv` and 08:00-18:00 operating hours in `estates_and_telemetry_notes.txt`, "
            f"scaling each hub for observed sensor maintenance availability ({fig['s3_avail_pct']:.1f}% of scheduled pod-days)."
        ),
        (
            f"2. Checked naive visit counts against within-hub episode duration physics: raw outage-adjusted episode "
            f"counting yields only {h['s3_raw_visits_k']:.2f} thousand visits per year (GBP {h['s3_raw_contrib_gbpk']:,.1f} "
            f"thousand), and linear division of occupied pod-hours by quiet-shoulder episode duration "
            f"({fig['s3_solo_dur_min']:.1f} minutes) yields only {h['s3_occ_div_dur_visits_k']:.2f} thousand visits "
            f"per year (GBP {h['s3_occ_div_dur_contrib_gbpk']:,.1f} thousand). Both approaches fail the non-target "
            f"midday duration check: observed Tuesday-Thursday midday (10:00-15:00) mean episode duration is "
            f"{fig['s3_obs_pk_dur_min']:.1f} minutes, more than double the quiet-shoulder episode duration because "
            f"concurrent drop-in visitors merge into contiguous occupied intervals."
        ),
        (
            f"3. Partitioned each hub's open pod-hours into two weekday regimes (Monday/Friday shoulder vs "
            f"Tuesday-Thursday peak) and three intraday blocks (08:00-10:00, 10:00-15:00, 15:00-18:00) and inverted "
            f"the underlying Poisson arrival intensity from vacant time in each cell as episode starts divided by "
            f"vacant pod-hours (exact for an M_t/G/infinity occupancy process). That inversion reproduces peak midday "
            f"clump duration at {fig['s3_pred_pk_dur_min']:.1f} minutes ({fig['s3_pred_pk_dur_err_min']:.2f} minutes "
            f"error vs {fig['s3_obs_pk_dur_min']:.1f} minutes observed, whereas raw counts predict {fig['s3_raw_pred_pk_dur_min']:.1f} "
            f"minutes and occupied-hours division predicts {fig['s3_occ_pred_pk_dur_min']:.1f} minutes)."
        ),
        (
            f"4. Multiplied each hub's outage-adjusted annualized visits by GBP {fig['pod_contrib_per_visit_gbp']:.2f} "
            f"net contribution per visit per `bramley_flexplus_capex_memo_oct2026.docx` and phased quarterly run-rates "
            f"across Wave-1 (Q1 FY2027) and Wave-2 (Q2 FY2027) hubs."
        ),
        (
            f"Result: {fig['F3a']:.2f} thousand annualized drop-in pod visits across all {fig['n_hubs']} hubs (band "
            f"{b['F3a'][0]:.2f} thousand to {b['F3a'][1]:.2f} thousand), {fig['F3b']:.3f} visits per pod-hour Tier-1 "
            f"peak midday arrival intensity (band {b['F3b'][0]:.3f} to {b['F3b'][1]:.3f}), and GBP {fig['F3c']:,.1f} "
            f"thousand per year annualized net pod contribution (band GBP {b['F3c'][0]:,.1f} thousand to "
            f"GBP {b['F3c'][1]:,.1f} thousand)."
        ),
        "",
        "### Combine",
        (
            f"Assembling the quarterly cash-flow schedule per `bramley_flexplus_capex_memo_oct2026.docx` across Q1 FY2027 "
            f"through Q4 FY2028 combines cumulative quarterly Flex-Plus subscription revenue uplift, less recurring "
            f"quarterly landlord lease charges on unbilled physical bay overhead and Flex-Plus expansion seats, plus "
            f"Wave-1 and Wave-2 metered drop-in pod net contribution. Undiscounted cumulative net incremental cash flow "
            f"reaches GBP {fig['cum_cf_q3_fy2027_gbpk']:,.1f} thousand in Q3 FY2027 and GBP {fig['cum_cf_q4_fy2027_gbpk']:,.1f} "
            f"thousand in Q4 FY2027 (still GBP {fig['q4_fy2027_shortfall_gbpk']:,.1f} thousand short of the "
            f"GBP {fig['enterprise_capex_gbpk']:,.1f} thousand upfront buildout outlay), crosses the payback threshold in "
            f"Q1 FY2028 at GBP {fig['cum_cf_q1_fy2028_gbpk']:,.1f} thousand (+GBP {fig['q1_fy2028_surplus_gbpk']:,.1f} "
            f"thousand above outlay), and rises to GBP {fig['cum_cf_q2_fy2028_gbpk']:,.1f} thousand in Q2 FY2028 and "
            f"GBP {fig['cum_cf_q4_fy2028_gbpk']:,.1f} thousand by Q4 FY2028. Every individual analytical shortcut flips "
            f"the payback quarter away from Q1 FY2028, while all defensible estimation specifications stay cleanly on "
            f"Q1 FY2028."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Surveyor audit-calibrated bay reconciliation (scaling exact discrete bays by each hub's full-window "
            f"surveyor compliance factor): {vr['s1_audit_calibrated']['F1a']:,.1f} physical desks "
            f"({vr['s1_audit_calibrated']['F1b']:.3f}x, GBP {vr['s1_audit_calibrated']['F1c']:,.1f} thousand/yr), "
            f"reaching GBP {vr['s1_audit_calibrated']['q1_fy2028_gbpk']:,.1f} thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        (
            f"2. Multi-bay partition-flex tolerance (allowing 1-desk adjoining partition flex on multi-bay private "
            f"suites): {vr['s1_partition_flex_1desk']['F1a']:,.1f} physical desks ({vr['s1_partition_flex_1desk']['F1b']:.3f}x, "
            f"GBP {vr['s1_partition_flex_1desk']['F1c']:,.1f} thousand/yr), reaching GBP {vr['s1_partition_flex_1desk']['q1_fy2028_gbpk']:,.1f} "
            f"thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        (
            f"3. Pre-enrollment regression-adjusted OLS-DiD on flex-eligible accounts: +GBP {vr['s2_pre_ols_did']['F2a']:.2f} "
            f"per baseline seat-month (+{vr['s2_pre_ols_did']['F2b']:.2f} pp expansion, GBP {vr['s2_pre_ols_did']['F2c']:,.1f} "
            f"thousand 2-yr gross rev), reaching GBP {vr['s2_pre_ols_did']['q1_fy2028_gbpk']:,.1f} thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        (
            f"4. Pre-enrollment Hajek IPW, Callaway-Sant'Anna staggered cohorts, AIPW-ATE, or DR-ATU on scheduled renewals: "
            f"+GBP {vr['s2_pre_ipw_hajek']['F2a']:.2f} (IPW-ATT), +GBP {vr['s2_callaway_santanna']['F2a']:.2f} (CS cohorts), "
            f"+GBP {vr['s2_pre_aipw_ate']['F2a']:.2f} (AIPW-ATE), and +GBP {vr['s2_pre_dr_atu']['F2a']:.2f} (DR-ATU) "
            f"per baseline seat-month, reaching GBP {vr['s2_pre_ipw_hajek']['q1_fy2028_gbpk']:,.1f} thousand, "
            f"GBP {vr['s2_callaway_santanna']['q1_fy2028_gbpk']:,.1f} thousand, GBP {vr['s2_pre_aipw_ate']['q1_fy2028_gbpk']:,.1f} "
            f"thousand, and GBP {vr['s2_pre_dr_atu']['q1_fy2028_gbpk']:,.1f} thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        (
            f"5. Finer 1-hour intraday vacant-gap hazard stratification for drop-in pods: {vr['s3_hourly_bins']['F3a']:.2f} "
            f"thousand annual visits (GBP {vr['s3_hourly_bins']['F3c']:,.1f} thousand/yr), reaching GBP "
            f"{vr['s3_hourly_bins']['q1_fy2028_gbpk']:,.1f} thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        (
            f"6. Exact log-vacancy moment inversion (-ln(1 - occupied_fraction) / mu_hat using deconvolved solo-visit "
            f"duration mu_hat = {fig['s3_deconv_mu_min']:.1f} minutes inverted from Monday/Friday shoulder vacancy and "
            f"starts, rather than raw shoulder episode duration {fig['s3_solo_dur_min']:.1f} minutes): "
            f"{vr['s3_log_vacancy_moment']['F3a']:.2f} thousand annual visits (GBP {vr['s3_log_vacancy_moment']['F3c']:,.1f} "
            f"thousand/yr), reaching GBP {vr['s3_log_vacancy_moment']['q1_fy2028_gbpk']:,.1f} thousand in Q1 FY2028; same payback quarter (Q1 FY2028)."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Aggregate historical floorplate scaling (hub ratio {h['s1_hist_ratio']:.3f}x -> {h['s1_hist_ratio_desks']:,.1f} "
            f"desks, or Hub-FE slope {fig['s1_hub_fe_slope']:.3f}x at R^2 = {fig['s1_hub_fe_r2']:.4f} -> {h['s1_fe_slope_desks']:,.1f} "
            f"desks) or unadjusted pilot DiD ({_sgbp(h['s2_unadj_did_att_rev'])} per seat-month): each pulls payback one quarter "
            f"early to Q4 FY2027 (GBP {h['s1_drop_q4_fy2027_gbpk']:,.1f} thousand on floorplate ratio; GBP "
            f"{h['s2_unadj_did_q4_fy2027_gbpk']:,.1f} thousand on unadjusted DiD). Ruled out by physical space conservation "
            f"across the {fig['n_audit_rows']} historical surveyor audits ({fig['s1_conservation_gap_pct']:.2f}% network gap "
            f"for whole bays vs impossible fractional acoustic-wall partitions) and strong positive pre-enrollment pilot selection."
        ),
        (
            f"2. Kitchen-sink concurrent TWFE (R^2 = {fig['s2_kitchen_r2']:.4f}, {_sgbp(h['s2_kitchen_twfe_att_rev'])} per seat-month), "
            f"concurrent DR/AIPW ({_sgbp(h['s2_kitchen_dr_att_rev'])}), or 1-month lagged controls ({_sgbp(h['s2_lag1_att_rev'])}), "
            f"alongside raw pod episode counting ({h['s3_raw_visits_k']:.2f} thousand visits/yr, GBP {h['s3_raw_contrib_gbpk']:,.1f} "
            f"thousand) or linear occupied-hours divided by solo duration ({h['s3_occ_div_dur_visits_k']:.2f} thousand visits/yr, "
            f"GBP {h['s3_occ_div_dur_contrib_gbpk']:,.1f} thousand): pushes payback Beyond FY2028 (GBP {h['s2_drop_q1_fy2028_gbpk']:,.1f} "
            f"thousand on kitchen-sink TWFE; GBP {h['s3_drop_q1_fy2028_gbpk']:,.1f} thousand raw / GBP {h['s3_ofs_q1_fy2028_gbpk']:,.1f} "
            f"thousand occupied-hours in Q1 FY2028). Ruled out by enrollment-month event-study shifts (+{fig['s2_es_badge_jump_pp']:.2f} pp "
            f"badge, GBP {fig['s2_es_overage_jump_gbp']:.1f} overage, +{fig['s2_es_nps_jump_pts']:.2f} pts NPS) and the midday pod "
            f"episode duration check ({fig['s3_obs_pk_dur_min']:.1f} minutes observed vs {fig['s3_pred_pk_dur_min']:.1f} minutes "
            f"vacant-time inversion, {fig['s3_raw_pred_pk_dur_min']:.1f} minutes raw, and {fig['s3_occ_pred_pk_dur_min']:.1f} minutes linear)."
        ),
        "",
    ]

    with open(submission_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"WRITEUP BUILT: {submission_path} ({os.path.getsize(submission_path):,} bytes)")


if __name__ == "__main__":
    build_writeup()
