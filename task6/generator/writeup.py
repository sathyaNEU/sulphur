#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 12): Emit task6/submission.md strictly from
task6/generator/figures.json in the 2026-12-07 v6 answer-block format:
  ## Tags
  ## Final Recommendation          (call with zero figures in sentence 1 + single-step Result figures only)
  [## How is each model stumped?]  (preserved once triage-runs writes it after platform runs)
  ## Supplementary Questions       (grouped under JSON and XLSX deliverables; 4 asks + exact component costs + Q4 scoring rules)
  ## Step-by-Step                  (Independent step 1..3 ending on Result: + Combine; 100% self-rebuilding)
  ## Alternative Answers / Paths   (6 Valid routes + 2 Tempting wrong approaches)

Addresses every Stage-4 determinism-judge FIX_NOW item and leak-reader physical column update.
Zero em dashes, zero en dashes, zero markdown tables, zero cross-step references or R-numbers
inside Independent step 1..3, and plain-English variant names everywhere.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
RINGS = ["GEN-01", "LAU-02", "BRN-03", "BAS-04", "ZUR-05", "LUG-06", "STG-07"]
LETTERS = "abcdefg"


def fmt(x, dp=2):
    return f"{float(x):,.{dp}f}"


def fmt_int(x):
    return f"{int(round(float(x))):,}"


def band_str(fig, step_key, g):
    lo, hi = fig["bands"][step_key][g]
    return f"{fmt(lo, 2)} to {fmt(hi, 2)}"


def var_range(vmap, g):
    vals = [float(v[g]) for v in vmap.values()]
    return f"{fmt(min(vals), 2)} to {fmt(max(vals), 2)}"


def existing_stump_block():
    if not os.path.exists(SUB_PATH):
        return ""
    text = open(SUB_PATH, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", text, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def build_blocks(fig):
    RG = fig["rings"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    VS1 = fig["variants_s1"]
    VS2 = fig["variants_s2"]
    VS3 = fig["variants_s3"]

    out = []
    w = out.append

    # 0. Tags
    w("## Tags\n")
    w("Domain: General Statistics & Data Science (robustness analysis, instrumental-variable causal estimation, state-space dynamic systems, and errors-in-variables measurement calibration).")
    w("Analytical objective: Descriptive & Distribution Analysis.")
    w("Task type: Multi-stream statistical reliability distribution analysis and 2027 regional optical backbone reinforcement designation under HGF-SLA-2027.\n")

    # 1. Final Recommendation (sentence 1 = call + rejection with zero figures; sentences 2-4 = single-step Result figures only)
    w("## Final Recommendation\n")
    w(
        "Designate LAU-02, BRN-03, and ZUR-05 for Mandatory Backbone Reinforcement and retain GEN-01, "
        "BAS-04, LUG-06, and STG-07 on Routine Maintenance under Charter HGF-SLA-2027, rejecting both "
        "the standard unadjusted modeling pipeline and the pooled or single-correction shortcuts that "
        "invert multiple regional rings. "
        f"Expected 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km under "
        f"approved fixed allocations are {fmt(RG['GEN-01']['s1_golden'])} on GEN-01, "
        f"{fmt(RG['ZUR-05']['s1_golden'])} on ZUR-05, and {fmt(RG['STG-07']['s1_golden'])} on STG-07. "
        f"Expected 2027 steady-state weekly DWDM optical-link error events per 100 route-km under "
        f"sustained drive power are {fmt(RG['LAU-02']['s2_golden'])} on LAU-02, "
        f"{fmt(RG['BAS-04']['s2_golden'])} on BAS-04, and {fmt(RG['STG-07']['s2_golden'])} on STG-07. "
        f"Expected 2027 annual access-node emergency splice repair costs per distribution node are "
        f"CHF {fmt(RG['BRN-03']['s3_golden'])} thousand on BRN-03, CHF {fmt(RG['LUG-06']['s3_golden'])} "
        f"thousand on LUG-06, and CHF {fmt(RG['STG-07']['s3_golden'])} thousand on STG-07.\n"
    )

    # 2. How is each model stumped? (preserved once written by triage-runs)
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")

    # 3. Supplementary Questions (grouped by deliverable; independent step asks + verification)
    w("## Supplementary Questions\n")

    w("### hgf_2027_backbone_designations.json\n")
    tot_json_line = "; ".join(
        f"{g} CHF {fmt(RG[g]['total_cost_chf_k'])} thousand ({RG[g]['designation']})"
        for g in RINGS
    )
    comp_json_line = "; ".join(
        f"{g} {fmt(RG[g]['cost_s1_chf_k'])} / {fmt(RG[g]['cost_s2_chf_k'])} / {fmt(RG[g]['cost_s3_chf_k'])}"
        for g in RINGS
    )
    w(
        "One structured JSON summary carrying charter metadata, network summary, and one entry per "
        "Swiss regional optical backbone ring with all three 2027 reliability streams, statutory cost "
        f"components (`0.65*S1 / 0.26*S2 / 10.0*S3` in CHF thousands per 100 route-km: {comp_json_line}), "
        f"composite annual reliability costs per 100 route-km, and reinforcement designations "
        f"({tot_json_line}; {fmt_int(fig['n_mandatory_rings'])} Mandatory Backbone Reinforcement and "
        f"{fmt_int(fig['n_routine_rings'])} Routine Maintenance against the unrounded CHF "
        f"{fmt(fig['threshold_chf_k'], 1)} thousand threshold).\n"
    )

    w("1. Expected 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km under fixed allocations by ring:")
    for k, g in enumerate(RINGS):
        w(f"   {LETTERS[k]}. {g}: {fmt(RG[g]['s1_golden'])} minutes per 100 route-km per week (band {band_str(fig, 'step1', g)})")
    w("")

    w("2. Expected 2027 steady-state weekly DWDM optical-link error events per 100 route-km under sustained drive power by ring:")
    for k, g in enumerate(RINGS):
        w(f"   {LETTERS[k]}. {g}: {fmt(RG[g]['s2_golden'])} events per 100 route-km per week (band {band_str(fig, 'step2', g)})")
    w("")

    w("3. Expected 2027 annual access-node emergency splice repair cost per distribution node (CHF thousands per node-year) by ring:")
    for k, g in enumerate(RINGS):
        w(f"   {LETTERS[k]}. {g}: CHF {fmt(RG[g]['s3_golden'])} thousand per node-year (band {band_str(fig, 'step3', g)})")
    w("")

    w("### hgf_2027_ring_reliability_model.xlsx\n")
    w(
        "One formula-driven Excel workbook containing the executive designation schedule, all three "
        "independent ring estimation schedules, the chronological 2026 verification checks below, "
        f"the routes comparison, and the sensitivity audit across all {fmt_int(fig['cartesian_combos'])} "
        f"valid modeling combinations ({fmt_int(fig['cartesian_flips'])} designation flips; worst "
        f"Cartesian margin CHF {fmt(fig['worst_cartesian_margin'])} thousand per 100 route-km on "
        f"{fig['worst_cartesian_ring']}).\n"
    )

    w("4. Chronological 2024 to 2025 fit scored strictly on observable 2026 operational records:")
    w(
        f"   a. Protection-switching SLA check: comparing each 2024 to 2025 model's weekly slope "
        f"(`21 * beta`) against the held-out 2026 reduced-form slope of `21 * outage_min_per_100km` "
        f"on 2024 to 2025 first-stage predicted capacity `x_hat_2026` (FWL-residualized on quadratic "
        f"`W`) yields a seven-ring RMSE of {fmt(FAL['f1_golden'])} weekly minutes per Tbps "
        f"(versus {fmt(FAL['f1_uncond_wald'])} for unconditional Wald IV, {fmt(FAL['f1_pooled_2sls'])} "
        f"for ring-pooled 2SLS, {fmt(FAL['f1_gam_ols'])} for spline/GAM OLS, {fmt(FAL['f1_direct'])} "
        f"for bivariate OLS, and {fmt(FAL['f1_ols_with_Z'])} for OLS controlling for depot capacity)."
    )
    w(
        f"   b. Optical-amplifier steady-state check: averaging open-loop 2026 predictions (zero "
        f"lagged-outcome teacher forcing) across six contiguous 60-day blocks covering days 1 to "
        f"{fmt_int(fig['s2_block_end_day'])} of 2026 yields a seven-ring RMSE of {fmt(FAL['f2_golden'])} "
        f"weekly events per 100 route-km (versus {fmt(FAL['f2_fdl4'])} for 4-day FDL, "
        f"{fmt(FAL['f2_arx3'])} for ARX(3), {fmt(FAL['f2_arx2'])} for ARX(2), {fmt(FAL['f2_arx1'])} "
        f"for ARX(1), {fmt(FAL['f2_pooled'])} for pooled reservoir holding pooled decay at "
        f"{fmt(fig['s2_pooled_rho'], 4)}, and {fmt(FAL['f2_static'])} for static OLS)."
    )
    w(
        f"   c. Access-node splice repair check: scoring 2024 to 2025 fits on 2026 feeder-district "
        f"aggregate alert rates `sum(K) / sum(n)` and district mean repair costs across all "
        f"{fmt_int(C['n_districts_total'])} districts (holding `W` at each district's 2024 to 2025 "
        f"baseline `node_age_yr` and `is_buried_vault` profile, and using the 2024 to 2025 pooled "
        f"reliability ratio {fmt(fig['s3_lam_global_2425'], 3)} for global EIV) yields an RMSE of "
        f"CHF {fmt(FAL['f3_golden'], 3)} thousand per node-year (versus {fmt(FAL['f3_global_eiv'], 3)} "
        f"for global reliability-ratio EIV, {fmt(FAL['f3_huber_wls'], 3)} for Huber-WLS, "
        f"{fmt(FAL['f3_wls'], 3)} for check-count-weighted WLS, and {fmt(FAL['f3_direct'], 3)} for "
        f"bivariate raw OLS without `W`), giving an equal-weighted arithmetic mean composite "
        f"verification error ratio `(F1/F1_gold + F2/F2_gold + F3/F3_gold) / 3` of "
        f"{fmt(FAL['composite_golden'])} versus {fmt(FAL['composite_pooled'])} for pooled shortcuts, "
        f"{fmt(FAL['composite_rigorous'])} for the rigorous standard route, "
        f"{fmt(FAL['composite_direct'])} for direct OLS, and {fmt(FAL['composite_comb_b'])} for "
        f"Frontier Trap B.\n"
    )

    # 4. Step-by-Step (strictly independent: zero cross-step names or R-numbers inside Independent step 1..3)
    w("## Step-by-Step\n")

    # Independent step 1
    w("### Independent step 1: 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km under fixed allocations\n")
    w(
        f"1. Read `ring_traffic_and_sla_penalties_2024_2026.csv`, `noc_transponder_availability_2024_2026.csv`, "
        f"`ring_code_crosswalk.csv`, and `backbone_schedule_2027.xlsx` per HGF-SLA-2027 Section 1.2: "
        f"dropped {fmt_int(C['sla_dups_dropped'])} exact duplicate shift rows on `shift_record_id` and "
        f"remapped {fmt_int(C['sla_legacy_remapped'])} Q1 2024 legacy cantonal ring codes to retain "
        f"{fmt_int(C['sla_clean_rows'])} clean eight-hour shifts ({fmt_int(fig['n_days'])} days times "
        f"{fmt_int(fig['shifts_per_day'])} shifts per day across {fmt_int(fig['n_rings'])} rings), "
        f"remapped {fmt_int(C['depot_legacy_remapped'])} legacy codes in the {fmt_int(C['depot_rows'])} "
        f"daily NOC depot availability records, merged daily `depot_optics_capacity_tbps` and "
        f"`scheduled_rack_readiness_pct` onto shift logs by canonical ring and calendar date, and "
        f"loaded `protection_alloc_2027_tbps` from `APPROVED_2027` (excluding "
        f"{fmt_int(C['draft_plan_rows_excluded'])} `DRAFT_2026` rows)."
    )
    w(
        f"2. Evaluated observational nonlinear regression (`outage_min_per_100km` on centered capacity "
        f"terms `[x_c, x_c^2, max(0, x_c)^2]` plus quadratic controls `[w1, w2, w1^2, w1*w2, w2^2]`, "
        f"truncated-quadratic hinge splines `max(0, w - q)^2` at knots `q in {{-0.6, 0.0, 0.6}}` in "
        f"standardized `w1 = (traffic_load_gbps - 180) / 25` and `w2 = alpine_weather_idx`, shift "
        f"indicators `DAY_08` and `EVENING_16`, and annual Fourier sine/cosine harmonics). Although "
        f"spline/GAM OLS wins passive 2026 holdout CV (mean R^2 {fmt(FAL['cv26_s1_r2_gam'], 3)}, RMSE "
        f"{fmt(FAL['cv26_s1_rmse_gam'], 3)} versus {fmt(FAL['cv26_s1_rmse_2sls'], 3)} for 2SLS), "
        "historical NOC operators raise protection capacity reactively during unobserved transient "
        f"stress shocks. That simultaneity biases the observational linear slope at mean capacity "
        f"`x_c = 0` strongly upward (GEN-01 {fmt(RG['GEN-01']['s1_beta_gam'], 3)} versus "
        f"{fmt(RG['GEN-01']['s1_beta_2sls'], 3)}; STG-07 {fmt(RG['STG-07']['s1_beta_gam'], 3)} versus "
        f"{fmt(RG['STG-07']['s1_beta_2sls'], 3)}), inflating GEN-01 to {fmt(RG['GEN-01']['s1_rigorous'])} "
        f"min per week (raw bivariate OLS {fmt(RG['GEN-01']['s1_direct'])}) and compressing ZUR-05 to "
        f"{fmt(RG['ZUR-05']['s1_rigorous'])} and STG-07 to {fmt(RG['STG-07']['s1_rigorous'])}. Adding "
        f"depot readiness directly as OLS controls worsens the bias (GEN-01 {fmt(RG['GEN-01']['s1_ols_with_Z'])}, "
        f"ZUR-05 {fmt(RG['ZUR-05']['s1_ols_with_Z'])}, STG-07 {fmt(RG['STG-07']['s1_ols_with_Z'])}), "
        f"while pooling 2SLS into one shared slope ({fmt(fig['s1_pooled_2sls_beta'], 4)}) with ring "
        f"fixed effects, shared quadratic `W`, and ring-interacted first-stage instruments (`ring * Z`) "
        f"misses ring heterogeneity (GEN-01 {fmt(RG['GEN-01']['s1_ofs'])}, ZUR-05 "
        f"{fmt(RG['ZUR-05']['s1_ofs'])}, STG-07 {fmt(RG['STG-07']['s1_ofs'])}). Held-out 2026 exogenous "
        f"depot-readiness reduced-form slope RMSE refutes every shortcut: {fmt(FAL['f1_golden'])} for "
        f"per-ring 2SLS versus {fmt(FAL['f1_pooled_2sls'])} (pooled 2SLS), {fmt(FAL['f1_gam_ols'])} "
        f"(GAM OLS), {fmt(FAL['f1_direct'])} (bivariate OLS), and {fmt(FAL['f1_ols_with_Z'])} (OLS plus depot)."
    )
    w(
        f"3. Within each ring, fitted per-ring two-stage least squares instrumenting `protection_capacity_tbps` "
        f"with daily `depot_optics_capacity_tbps` and `scheduled_rack_readiness_pct` conditioned on "
        f"quadratic exogenous covariates `W = [1, w1, w2, is_day, is_eve, sin(2*pi*d/365.25), "
        f"cos(2*pi*d/365.25), w1^2, w1*w2, w2^2]` (minimum first-stage F = "
        f"{fmt(fig['s1_min_first_stage_F'], 1)}, minimum Hansen J over-identification p = "
        f"{fmt(fig['s1_min_hansen_p'], 3)}; avoiding unconditional Wald IV ignoring weather correlation, "
        f"which over-corrects STG-07 to {fmt(RG['STG-07']['s1_over'])} at 2026 reduced-form RMSE "
        f"{fmt(FAL['f1_uncond_wald'])}), evaluated expected shift outage at `protection_alloc_2027_tbps` "
        f"and each ring's 2024 to 2026 mean baseline `W`, and multiplied by "
        f"{fmt_int(fig['shifts_per_week'])} shifts per week per HGF-SLA-2027 Section 2.1."
    )
    s1_res = "; ".join(f"{g} {fmt(RG[g]['s1_golden'])} (band {band_str(fig, 'step1', g)})" for g in RINGS)
    w(f"4. Result: expected 2027 weekly SLA-breach protection-switching outage minutes per 100 route-km, {s1_res}.\n")

    # Independent step 2
    w("### Independent step 2: 2027 steady-state weekly DWDM optical-link error events per 100 route-km under sustained drive power\n")
    w(
        f"1. Read `amplifier_thermal_load_and_ber_2024_2026.csv`, `ring_code_crosswalk.csv`, and "
        f"`backbone_schedule_2027.xlsx` per HGF-SLA-2027 Section 1.2: dropped "
        f"{fmt_int(C['amp_dups_dropped'])} exact duplicate daily records on `amp_day_id` and remapped "
        f"{fmt_int(C['amp_legacy_remapped'])} Q1 2024 legacy cantonal ring codes to retain "
        f"{fmt_int(C['amp_clean_rows'])} clean daily amplifier telemetry records ({fmt_int(fig['n_days'])} "
        f"days per ring), sorted chronologically by `obs_date`, and loaded "
        "`sustained_drive_power_2027_dbm` from `APPROVED_2027`."
    )
    w(
        f"2. Evaluated static contemporaneous OLS, lagged-outcome autoregressions `ARX(1)` through "
        f"`ARX(6)`, short finite distributed lags `FDL(0)` through `FDL(10)`, and a ring-pooled "
        f"common-parameter geometric stock (pooled decay {fmt(fig['s2_pooled_rho'], 4)}, pooled slope "
        f"{fmt(fig['s2_pooled_beta'])}). Although `ARX(3)` looks close to optimal on teacher-forced "
        f"1-step-ahead 2026 CV (RMSE {fmt(FAL['cv26_s2_1step_arx3'])} versus "
        f"{fmt(FAL['cv26_s2_1step_nls'])} for open-loop NLS; `ARX(1)` {fmt(FAL['cv26_s2_1step_arx1'])}), "
        "additive daily BER measurement noise induces negative MA(1) endogeneity in lagged outcomes, "
        f"collapsing LAU-02 persistence from {fmt(RG['LAU-02']['s2_rho_nls'], 3)} to "
        f"{fmt(RG['LAU-02']['s2_phi_arx1'], 3)} and steady-state slope from "
        f"{fmt(RG['LAU-02']['s2_beta_nls'])} to {fmt(RG['LAU-02']['s2_beta_arx1'])}. As a result, "
        f"`ARX(1)` understates LAU-02 at {fmt(RG['LAU-02']['s2_rigorous'])} (static OLS "
        f"{fmt(RG['LAU-02']['s2_direct'])}, `ARX(3)` {fmt(RG['LAU-02']['s2_arx3'])}, `FDL(4)` "
        f"{fmt(RG['LAU-02']['s2_fdl4'])}) and overstates BAS-04 at {fmt(RG['BAS-04']['s2_rigorous'])} "
        f"(`ARX(3)` {fmt(RG['BAS-04']['s2_arx3'])}, `FDL(4)` {fmt(RG['BAS-04']['s2_fdl4'])}), while "
        f"pooling decay and slope collapses LAU-02 to {fmt(RG['LAU-02']['s2_ofs'])} and inflates "
        f"BAS-04 to {fmt(RG['BAS-04']['s2_ofs'])}. Held-out 2026 open-loop 60-day bi-monthly "
        f"block-average RMSE refutes every shortcut: {fmt(FAL['f2_golden'])} for per-ring profiled "
        f"NLS versus {fmt(FAL['f2_fdl4'])} (`FDL(4)`), {fmt(FAL['f2_arx3'])} (`ARX(3)`), "
        f"{fmt(FAL['f2_arx2'])} (`ARX(2)`), {fmt(FAL['f2_arx1'])} (`ARX(1)`), "
        f"{fmt(FAL['f2_pooled'])} (pooled reservoir), and {fmt(FAL['f2_static'])} (static OLS)."
    )
    w(
        f"3. Within each ring, initialized the geometric thermal-fatigue stock recursion "
        f"`S_t = rho * S_(t-1) + (1 - rho) * drive_power_dbm_t` at the first "
        f"{fmt_int(fig['s2_init_window_days'])}-day mean drive power, profiled `rho` over `[0.10, 0.98]` "
        f"to minimize squared error of `fec_events_wk_per_100km` on `[S_t, 1, vault_thermal_anom_c, "
        f"dwdm_spectrum_util_pct]` (corroborated by exact Kalman state-space MLE and Koyck-IV 2SLS "
        f"with minimum F = {fmt(fig['s2_min_koyck_F'], 1)}, while avoiding fixed near-unit permanent "
        f"persistence at `rho = {fmt(fig['s2_rho999_fixed'], 3)}`, which over-extrapolates STG-07 to "
        f"{fmt(fig['s2_over_rho999_stg'])} events per week), and evaluated the steady-state weekly "
        f"FEC-event rate at `S = sustained_drive_power_2027_dbm` and each ring's 2024 to 2026 mean "
        "vault thermal and spectrum utilization baseline per HGF-SLA-2027 Section 2.2."
    )
    s2_res = "; ".join(f"{g} {fmt(RG[g]['s2_golden'])} (band {band_str(fig, 'step2', g)})" for g in RINGS)
    w(f"4. Result: expected 2027 steady-state weekly DWDM optical-link error events per 100 route-km, {s2_res}.\n")

    # Independent step 3
    w("### Independent step 3: 2027 annual access-node emergency splice repair cost per distribution node (CHF thousands per node-year)\n")
    w(
        f"1. Read `access_node_otdr_checks_2024_2026.csv`, `node_emergency_repairs_2024_2026.csv`, "
        f"`ring_code_crosswalk.csv`, and `backbone_schedule_2027.xlsx` per HGF-SLA-2027 Section 1.2: "
        f"dropped {fmt_int(C['otdr_dups_dropped'])} exact duplicate check records on `otdr_check_id` "
        f"and remapped {fmt_int(C['otdr_legacy_remapped'])} Q1 2024 legacy ring codes to retain "
        f"{fmt_int(C['otdr_clean_rows'])} field OTDR splice-closure checks across "
        f"{fmt_int(C['n_nodes_total'])} distribution nodes ({fmt_int(fig['s3_nodes_per_ring'])} nodes "
        f"and {fmt_int(fig['s3_districts_per_ring'])} feeder districts per ring), aggregated alert "
        f"counts and check totals `(K_i, n_i)` per node (and odd/even `check_seq` halves), merged "
        f"with the {fmt_int(C['repair_rows'])} annual repair ledger rows to form each node's 3-year "
        f"mean repair cost and 3-year mean `node_age_yr`, and loaded `target_splice_alert_rate_2027` "
        "from `APPROVED_2027`."
    )
    w(
        f"2. Audited node-level check volumes and finite-sample binomial sampling error across rings: "
        f"mean 3-year OTDR checks per node range from {fmt(RG['BRN-03']['s3_mean_n_checks'], 1)} on "
        f"BRN-03 and {fmt(RG['LUG-06']['s3_mean_n_checks'], 1)} on LUG-06 up to "
        f"{fmt(RG['STG-07']['s3_mean_n_checks'], 1)} on STG-07, driving odd/even split-half alert "
        f"correlations of just {fmt(RG['BRN-03']['s3_corr_odd_even'], 3)} on BRN-03 and "
        f"{fmt(RG['LUG-06']['s3_corr_odd_even'], 3)} on LUG-06 versus "
        f"{fmt(RG['GEN-01']['s3_corr_odd_even'], 3)} on GEN-01 and "
        f"{fmt(RG['STG-07']['s3_corr_odd_even'], 3)} on STG-07. Although check-count-weighted WLS "
        f"shows highly significant slopes (minimum homoskedastic t = {fmt(FAL['s3_wls_min_t'], 1)}, "
        f"HC1 t = {fmt(FAL['s3_wls_min_t_hc1'], 1)}, mean R^2 = {fmt(FAL['s3_wls_mean_r2'], 3)}), "
        f"finite-sample binomial error severely attenuates WLS slopes (BRN-03 "
        f"{fmt(RG['BRN-03']['s3_beta_wls'])} versus {fmt(RG['BRN-03']['s3_beta_mom'])}; LUG-06 "
        f"{fmt(RG['LUG-06']['s3_beta_wls'])} versus {fmt(RG['LUG-06']['s3_beta_mom'])}), "
        f"understating BRN-03 at CHF {fmt(RG['BRN-03']['s3_rigorous'])} thousand (raw bivariate OLS "
        f"{fmt(RG['BRN-03']['s3_direct'])}, Huber-WLS {fmt(RG['BRN-03']['s3_huber_wls'])}, Ridge-WLS "
        f"{fmt(RG['BRN-03']['s3_ridge_wls'])}) and overstating LUG-06 at CHF "
        f"{fmt(RG['LUG-06']['s3_rigorous'])} thousand. Dividing each ring's WLS slope by one pooled "
        f"global reliability ratio ({fmt(fig['s3_lam_global'], 3)}) still under-corrects BRN-03 to "
        f"CHF {fmt(RG['BRN-03']['s3_ofs'])} thousand and over-corrects LUG-06 to CHF "
        f"{fmt(RG['LUG-06']['s3_ofs'])} thousand. Held-out 2026 feeder-district aggregated repair "
        f"cost RMSE refutes every shortcut: CHF {fmt(FAL['f3_golden'], 3)} thousand versus "
        f"{fmt(FAL['f3_global_eiv'], 3)} (global EIV), {fmt(FAL['f3_huber_wls'], 3)} (Huber-WLS), "
        f"{fmt(FAL['f3_wls'], 3)} (check-weighted WLS), and {fmt(FAL['f3_direct'], 3)} (bivariate OLS)."
    )
    w(
        f"3. Within each ring, partialled out `W = [1, node_age_yr, is_buried_vault]` from node "
        f"alert rate `p_hat_i = K_i / n_i` and 3-year mean repair cost `C_i`, subtracted the exact "
        f"unbiased mean binomial sampling variance `mean(p_hat_i * (1 - p_hat_i) / (n_i - 1))` from "
        f"the sample residualized variance `Var(p_hat_perp)` (`ddof = {fmt_int(fig['s3_ddof'])}`, "
        f"divisor `N - 1`) to recover ring-specific reliability ratios (BRN-03 "
        f"{fmt(RG['BRN-03']['s3_lam_ring'], 3)}, LUG-06 {fmt(RG['LUG-06']['s3_lam_ring'], 3)}, "
        f"STG-07 {fmt(RG['STG-07']['s3_lam_ring'], 3)}) and deattenuated structural slope "
        f"`beta_EIV = Cov(p_hat_perp, C_perp) / (Var(p_hat_perp) - V_err)` (`ddof = 1`; corroborated "
        f"by {fmt_int(fig['s3_gl_nodes'])}-node Beta-Binomial-Gaussian marginal MLE, odd/even "
        f"split-half 2SLS with minimum F = {fmt(fig['s3_min_split_half_F'], 1)}, and hypergeometric "
        f"SIMEX using inverse-linear extrapolation `1 / beta(zeta)` linear in `zeta = mean(n / m - 1)` "
        f"across subsampling fractions `0.80, 0.65, 0.52, 0.42` with base seed "
        f"{fmt_int(fig['s3_simex_seed_base'])} and {fmt_int(fig['s3_simex_reps'])} replicates, while "
        f"avoiding uniform worst-ring BRN-03 reliability scaling `beta_OLS / {fmt(RG['BRN-03']['s3_lam_ring'], 3)}`, "
        f"which over-scales STG-07 to CHF {fmt(fig['s3_over_brn_lam_stg'])} thousand), then evaluated "
        f"expected annual repair cost at `target_splice_alert_rate_2027` and each ring's 2024 to "
        "2026 mean node age and cabinet class share per HGF-SLA-2027 Section 2.3."
    )
    s3_res = "; ".join(f"{g} CHF {fmt(RG[g]['s3_golden'])} thousand (band {band_str(fig, 'step3', g)})" for g in RINGS)
    w(f"4. Result: expected 2027 annual access-node emergency splice repair cost per distribution node, {s3_res}.\n")

    # Combine (ungraded)
    w("### Combine\n")
    tot_line = "; ".join(
        f"{g} CHF {fmt(RG[g]['total_cost_chf_k'])} thousand ({RG[g]['designation']})"
        for g in RINGS
    )
    w(
        f"Per HGF-SLA-2027 Section 1.3, each regional ring's projected 2027 annual reliability cost "
        f"per 100 route-km combines the three independent stream estimates using the statutory cost "
        f"weights (`{fmt(fig['w1_chf_k_per_wk_min'])} * S1 + {fmt(fig['w2_chf_k_per_wk_event'])} * S2 "
        f"+ {fmt(fig['w3_chf_k_per_node_cost'], 1)} * S3` in CHF thousands per 100 route-km per year, "
        f"from CHF {fmt(fig['sla_chf_per_min'])} per outage minute times {fmt_int(fig['statutory_weeks'])} "
        f"weeks, CHF {fmt(fig['fec_chf_per_event'])} per FEC event times {fmt_int(fig['statutory_weeks'])} "
        f"weeks, and {fmt_int(fig['nodes_per_100km'])} access nodes per 100 route-km) and compares "
        f"unrounded totals against CHF {fmt(fig['threshold_chf_k'], 1)} thousand: {tot_line}. "
        f"This designates {fmt_int(fig['n_mandatory_rings'])} rings (LAU-02, BRN-03, ZUR-05) for "
        f"Mandatory Backbone Reinforcement and retains {fmt_int(fig['n_routine_rings'])} rings "
        "(GEN-01, BAS-04, LUG-06, STG-07) on Routine Maintenance."
    )
    w(
        f"The three steps rest on disjoint operational archives and are strictly independent. Dropping "
        f"step 1 onto spline/GAM OLS alone flips GEN-01 up to CHF {fmt(RT['drop_S1']['totals']['GEN-01'])} "
        f"thousand (Mandatory) and ZUR-05 down to CHF {fmt(RT['drop_S1']['totals']['ZUR-05'])} thousand "
        f"(Routine; call {RT['drop_S1']['call']}), while OLS controlling for depot capacity flips GEN-01 "
        f"to CHF {fmt(RT['s1_ols_with_Z_only']['totals']['GEN-01'])} thousand and ZUR-05 to CHF "
        f"{fmt(RT['s1_ols_with_Z_only']['totals']['ZUR-05'])} thousand, and ring-pooled 2SLS flips "
        f"GEN-01 to CHF {fmt(RT['ofs_S1']['totals']['GEN-01'])} thousand and ZUR-05 to CHF "
        f"{fmt(RT['ofs_S1']['totals']['ZUR-05'])} thousand. Dropping step 2 onto `ARX(1)` alone flips "
        f"LAU-02 down to CHF {fmt(RT['drop_S2']['totals']['LAU-02'])} thousand (Routine) and BAS-04 up "
        f"to CHF {fmt(RT['drop_S2']['totals']['BAS-04'])} thousand (Mandatory; call {RT['drop_S2']['call']}), "
        f"while `ARX(3)` alone flips LAU-02 down to CHF {fmt(RT['s2_arx3_only']['totals']['LAU-02'])} "
        f"thousand, `FDL(4)` alone flips LAU-02 down to CHF {fmt(RT['s2_fdl4_only']['totals']['LAU-02'])} "
        f"thousand, and a pooled reservoir flips LAU-02 to CHF {fmt(RT['ofs_S2']['totals']['LAU-02'])} "
        f"thousand and BAS-04 to CHF {fmt(RT['ofs_S2']['totals']['BAS-04'])} thousand. Dropping step 3 "
        f"onto check-weighted WLS alone flips BRN-03 down to CHF {fmt(RT['drop_S3']['totals']['BRN-03'])} "
        f"thousand (Routine) and LUG-06 up to CHF {fmt(RT['drop_S3']['totals']['LUG-06'])} thousand "
        f"(Mandatory; call {RT['drop_S3']['call']}), while Huber-WLS and Ridge-WLS flip both rings "
        f"(BRN-03 {fmt(RT['s3_huber_wls_only']['totals']['BRN-03'])} / "
        f"{fmt(RT['s3_ridge_wls_only']['totals']['BRN-03'])}) and global reliability EIV alone flips "
        f"BRN-03 down to CHF {fmt(RT['ofs_S3']['totals']['BRN-03'])} thousand. Dropping any pair of "
        f"steps files a distinct wrong set (steps 1 and 2: {RT['drop_S1_S2']['call']}; steps 1 and 3: "
        f"{RT['drop_S1_S3']['call']}; steps 2 and 3: {RT['drop_S2_S3']['call']}), and all three "
        f"over-corrections flip STG-07 above CHF 240.0 thousand (step 1 unconditional Wald IV CHF "
        f"{fmt(RT['over_S1']['totals']['STG-07'])} thousand, step 2 fixed `rho = 0.999` CHF "
        f"{fmt(fig['combine_over_s2_rho999_stg'])} thousand, step 3 literal BRN-03 reliability scaling "
        f"CHF {fmt(fig['combine_over_s3_brn_lam_stg'])} thousand)."
    )
    w(
        f"Why this answer and no other: HGF-SLA-2027 pins the seven-ring scope, the statutory cost "
        f"weights, the unrounded CHF {fmt(fig['threshold_chf_k'], 1)} thousand reinforcement cut, "
        "exact primary-key deduplication, legacy cantonal crosswalk mapping, and the `APPROVED_2027` "
        f"operating schedule. All {fmt_int(fig['single_step_variants_count'])} listed single-step valid "
        f"variants and all {fmt_int(fig['cartesian_combos'])} Cartesian combinations across the "
        f"{fmt_int(fig['n_variants_per_step'])} valid estimators per step preserve the exact seven-ring "
        f"designation set ({fmt_int(fig['cartesian_flips'])} flips). The thinnest absolute golden margin "
        f"sits on {fig['thinnest_abs_margin_ring']} at CHF {fmt(fig['thinnest_abs_margin_chf_k'])} "
        f"thousand per 100 route-km, the nearest margin-to-maximum-deviation ratio sits on "
        f"{fig['nearest_margin_ratio_maxdev_ring']} at {fmt(fig['nearest_margin_ratio_maxdev'])}x "
        f"({fmt(RG[fig['nearest_margin_ratio_halfsp_ring']]['cart_margin_ratio_halfsp'])}x half-spread "
        f"on {fig['nearest_margin_ratio_halfsp_ring']}), and the worst Cartesian margin across all "
        f"{fmt_int(fig['cartesian_combos'])} crosses is CHF {fmt(fig['worst_cartesian_margin'])} "
        f"thousand per 100 route-km on {fig['worst_cartesian_ring']} ({fig['worst_cartesian_combo_label']}).\n"
    )

    # 5. Alternative Answers / Paths
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w(
        f"1. Step 1 per-ring structural IV estimation via linear-control 2SLS, LIML, Fuller-1 or "
        f"Fuller-4 k-class IV, two-step efficient GMM, or jackknife IV (JIVE1): GEN-01 "
        f"{var_range(VS1, 'GEN-01')}, ZUR-05 {var_range(VS1, 'ZUR-05')}, STG-07 "
        f"{var_range(VS1, 'STG-07')} weekly minutes per 100 route-km; all inside band and preserving "
        "the exact three-ring reinforcement set."
    )
    w(
        f"2. Step 1 per-ring control-function and nonparametric IV variants via linear or cubic-spline "
        f"control function, FWL-residualized quartile binned Wald IV, Huber-weighted second-stage 2SLS, "
        f"or 2025 to 2026 recent-window 2SLS: GEN-01 {fmt(VS1['cf_quad']['GEN-01'])} (cubic CF) and "
        f"{fmt(VS1['recent_2sls']['GEN-01'])} (recent 2SLS), ZUR-05 {fmt(VS1['cf_quad']['ZUR-05'])} "
        f"and {fmt(VS1['recent_2sls']['ZUR-05'])}, STG-07 {fmt(VS1['cf_quad']['STG-07'])} and "
        f"{fmt(VS1['recent_2sls']['STG-07'])}; all inside band and preserving the exact call."
    )
    w(
        f"3. Step 2 per-ring state-space and dynamic-IV recovery via exact Kalman state-space MLE, "
        f"unconstrained ARMAX(1,1) MLE, Koyck-IV 2SLS or LIML using lagged drive-power blocks (lags "
        f"1 to 5, 6 to 17, and 18 to 40 days), Huber-weighted NLS, or 2025 to 2026 recent-window NLS: "
        f"LAU-02 {fmt(VS2['kalman']['LAU-02'])} (Kalman) and {fmt(VS2['koyck_2sls']['LAU-02'])} "
        f"(Koyck-2SLS), BAS-04 {fmt(VS2['kalman']['BAS-04'])} and {fmt(VS2['koyck_2sls']['BAS-04'])}, "
        f"STG-07 {fmt(VS2['kalman']['STG-07'])} and {fmt(VS2['koyck_2sls']['STG-07'])}; all inside "
        "band and preserving the exact call."
    )
    w(
        f"4. Step 2 per-ring long-horizon nonparametric dynamic gain estimation via 80-day finite "
        f"distributed lag OLS, 90-day smoothness-penalized Ridge FDL (penalty {fmt(fig['s2_ridge_fdl_pen'], 1)}), "
        f"cubic Almon polynomial distributed lag (80-day), 28-day two-lag non-overlapping block "
        f"regression, or flat-top M={fmt_int(fig['s2_spectral_M'])} zero-frequency cross-spectral gain: "
        f"LAU-02 {var_range(VS2, 'LAU-02')}, BAS-04 {var_range(VS2, 'BAS-04')}, STG-07 "
        f"{var_range(VS2, 'STG-07')} weekly events per 100 route-km; all inside band and preserving "
        "the exact call."
    )
    w(
        f"5. Step 3 per-ring binomial errors-in-variables calibration via 200-node Beta-Binomial-Gaussian "
        f"marginal likelihood MLE, odd/even check-sequence symmetric split-half 2SLS, split-year IV, "
        f"Empirical-Bayes Beta-Binomial posterior regression, hypergeometric binomial SIMEX (inverse-linear "
        f"extrapolation), Fuller-1 or LIML split-plus-district IV, feeder-district grouped JIVE, "
        f"Huber-MoM EIV, leave-one-district jackknife EIV, or 2025 to 2026 window MoM EIV: BRN-03 "
        f"{var_range(VS3, 'BRN-03')}, LUG-06 {var_range(VS3, 'LUG-06')}, STG-07 "
        f"{var_range(VS3, 'STG-07')} CHF thousands per node-year; all inside band and preserving the "
        "exact call."
    )
    w(
        f"6. Combining any of the {fmt_int(fig['n_variants_per_step'])} valid estimators per step "
        f"across all {fmt_int(fig['cartesian_combos'])} Cartesian combinations: "
        f"{fmt_int(fig['cartesian_flips'])} designation flips with worst Cartesian margin CHF "
        f"{fmt(fig['worst_cartesian_margin'])} thousand per 100 route-km on {fig['worst_cartesian_ring']}.\n"
    )

    w("Tempting wrong approaches:")
    w(
        f"1. Rigorous standard ML and econometric suite (spline/GAM OLS on shift outages certified on "
        f"passive 2026 CV at R^2 {fmt(FAL['cv26_s1_r2_gam'], 3)} and RMSE {fmt(FAL['cv26_s1_rmse_gam'], 3)}, "
        f"lagged-outcome `ARX(1)` on daily amplifier FEC certified on 1-step-ahead CV at "
        f"{fmt(FAL['cv26_s2_1step_arx1'])}, and check-count-weighted WLS on access-node splice costs "
        f"certified on minimum homoskedastic t = {fmt(FAL['s3_wls_min_t'], 1)}): files GEN-01 at "
        f"{fmt(RG['GEN-01']['s1_rigorous'])} and ZUR-05 at {fmt(RG['ZUR-05']['s1_rigorous'])} min/wk, "
        f"LAU-02 at {fmt(RG['LAU-02']['s2_rigorous'])} and BAS-04 at {fmt(RG['BAS-04']['s2_rigorous'])} "
        f"events/wk, and BRN-03 at CHF {fmt(RG['BRN-03']['s3_rigorous'])} thousand and LUG-06 at CHF "
        f"{fmt(RG['LUG-06']['s3_rigorous'])} thousand, inverting all six open rings to designate "
        f"{RT['rigorous']['call']} (zero overlap with golden {fig['call_answer']}). Ruled out by all "
        f"three chronological 2026 verification checks: F1 RMSE {fmt(FAL['f1_gam_ols'])} versus "
        f"{fmt(FAL['f1_golden'])}, F2 open-loop 60-day RMSE {fmt(FAL['f2_arx1'])} versus "
        f"{fmt(FAL['f2_golden'])}, and F3 district RMSE {fmt(FAL['f3_wls'], 3)} versus "
        f"{fmt(FAL['f3_golden'], 3)} (composite error ratio {fmt(FAL['composite_rigorous'])} versus "
        f"{fmt(FAL['composite_golden'])})."
    )
    w(
        f"2. Upgraded frontier alternatives and pooled shortcuts (Frontier Trap B combining OLS "
        f"controlling for depot capacity, `ARX(2)`, and Huber-WLS files {RT['frontier_comb_b']['call']}; "
        f"Frontier Trap C combining ring-pooled 2SLS, `ARX(3)`, and Ridge-WLS files "
        f"{RT['frontier_comb_c']['call']}; pooling all three fixes via ring-pooled 2SLS, pooled "
        f"common-parameter reservoir, and global reliability-ratio EIV files {RT['ofs_all']['call']}): "
        f"every upgraded shortcut fails 0/3 on its graded rings and flips designations on its own "
        f"(pooled 2SLS GEN-01 {fmt(RG['GEN-01']['s1_ofs'])} and ZUR-05 {fmt(RG['ZUR-05']['s1_ofs'])}; "
        f"`ARX(3)` LAU-02 {fmt(RG['LAU-02']['s2_arx3'])} and `FDL(4)` LAU-02 {fmt(RG['LAU-02']['s2_fdl4'])}; "
        f"global EIV BRN-03 CHF {fmt(RG['BRN-03']['s3_ofs'])} thousand). Ruled out by 2026 verification "
        f"checks: composite error ratio {fmt(FAL['composite_comb_b'])} for Frontier Trap B and "
        f"{fmt(FAL['composite_pooled'])} for pooled shortcuts versus {fmt(FAL['composite_golden'])} "
        "for the golden basis."
    )

    text = "\n".join(out) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    return text


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    text = build_blocks(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"submission.md written ({len(text):,} bytes)")


if __name__ == "__main__":
    main()
