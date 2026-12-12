#!/usr/bin/env python3
"""
task22/generator/writeup.py
===========================
Emits task22/submission.md and task22/metadata.json strictly from generator/figures.json
and the cut pack, ensuring 0 typed figures, 0 em dashes, exact v6 answer-block structure
(no 'How is each model stumped?' block prior to platform Response 1), and clean metadata.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as W  # noqa: E402


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def write_submission(fig=None, task_dir=TASK_DIR):
    if fig is None:
        with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
            fig = json.load(fh)

    e1 = fig["step1_golden"]
    b1 = fig["step1_bands"]
    e2 = fig["step2_golden"]
    b2 = fig["step2_bands"]
    e3 = fig["step3_golden"]
    b3 = fig["step3_bands"]
    tot = fig["combine_totals"]
    mgn = fig["combine_margins"]
    ctrl = fig["r1_controls"]
    cfull = fig["r1_controls_full"]
    d1 = fig["step1_diagnostics"]
    d2 = fig["step2_diagnostics"]
    d3 = fig["step3_diagnostics"]
    fal = fig["falsification"]
    rt = fig["routes_totals"]
    v1 = fig["step1_variants"]
    v2 = fig["step2_variants"]
    v3 = fig["step3_variants"]

    lines = [
        "## Tags",
        "",
        "Domain: Energy Systems & Utilities",
        "Subdomain: Grid Reliability & Outage Analysis",
        "Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)",
        "",
        "## Final Recommendation",
        "",
        (
            "Activate 2028 ARERA TIQE standby restoration readiness in Bergamo and Verona, Hold in Brescia and Modena, "
            "and Defer in Novara, rejecting the direct ETL route that defers Bergamo and Brescia while holding Modena "
            "and Verona and rejecting the rigorous textbook route that holds Modena while deferring Bergamo, Brescia, "
            "Novara, and Verona. "
            f"Projected 2028 overhead-feeder outage exposure (E1) is {e1['Bergamo']:.2f} min/cust/yr in Bergamo, "
            f"{e1['Verona']:.2f} in Verona, {e1['Modena']:.2f} in Modena, {e1['Brescia']:.2f} in Brescia, and "
            f"{e1['Novara']:.2f} in Novara. "
            f"Projected 2028 automation-degraded FLISR manual-restoration excess (E2) is {e2['Verona']:.2f} min/cust/yr "
            f"in Verona, {e2['Bergamo']:.2f} in Bergamo, {e2['Brescia']:.2f} in Brescia, {e2['Modena']:.2f} in Modena, "
            f"and {e2['Novara']:.2f} in Novara. "
            f"Projected 2028 underground-cable and switchgear outage exposure (E3) is {e3['Brescia']:.2f} min/cust/yr "
            f"in Brescia, {e3['Verona']:.2f} in Verona, {e3['Modena']:.2f} in Modena, {e3['Bergamo']:.2f} in Bergamo, "
            f"and {e3['Novara']:.2f} in Novara."
        ),
        "",
        "## Supplementary Questions",
        "",
        f"### {W.GOLDEN_FILES['csv']}",
        "Five-row provincial dispatch table carrying each operating area's 2028 readiness tier, total projected SAIDI, component exposures E1, E2, and E3 with admissible bands, threshold margin, and 2028 served PODs.",
        "",
        f"### {W.GOLDEN_FILES['xlsx']}",
        "Six-tab controlling workbook opening on 00_Readiness_Schedule with live links to 01_Overhead_Linkage, 02_RTU_Cache_Telemetry, 03_Cable_Reconciliations, 04_Archive_Controls, and 05_Historical_Checks.",
        "",
        "1. Projected 2028 overhead-feeder unplanned outage SAIDI (E1, min/cust/yr) by provincial operating area:",
        f"a. Bergamo: {e1['Bergamo']:.2f} min/cust/yr (band {_fmt_band(b1['Bergamo'])} min/cust/yr)",
        f"b. Brescia: {e1['Brescia']:.2f} min/cust/yr (band {_fmt_band(b1['Brescia'])} min/cust/yr)",
        f"c. Modena: {e1['Modena']:.2f} min/cust/yr (band {_fmt_band(b1['Modena'])} min/cust/yr)",
        f"d. Novara: {e1['Novara']:.2f} min/cust/yr (band {_fmt_band(b1['Novara'])} min/cust/yr)",
        f"e. Verona: {e1['Verona']:.2f} min/cust/yr (band {_fmt_band(b1['Verona'])} min/cust/yr)",
        "",
        "2. Projected 2028 FLISR stale-RTU manual-restoration excess SAIDI (E2, min/cust/yr) by provincial operating area:",
        f"a. Bergamo: {e2['Bergamo']:.2f} min/cust/yr (band {_fmt_band(b2['Bergamo'])} min/cust/yr)",
        f"b. Brescia: {e2['Brescia']:.2f} min/cust/yr (band {_fmt_band(b2['Brescia'])} min/cust/yr)",
        f"c. Modena: {e2['Modena']:.2f} min/cust/yr (band {_fmt_band(b2['Modena'])} min/cust/yr)",
        f"d. Novara: {e2['Novara']:.2f} min/cust/yr (band {_fmt_band(b2['Novara'])} min/cust/yr)",
        f"e. Verona: {e2['Verona']:.2f} min/cust/yr (band {_fmt_band(b2['Verona'])} min/cust/yr)",
        "",
        "3. Projected 2028 underground-cable and switchgear outage SAIDI (E3, min/cust/yr) by provincial operating area:",
        f"a. Bergamo: {e3['Bergamo']:.2f} min/cust/yr (band {_fmt_band(b3['Bergamo'])} min/cust/yr)",
        f"b. Brescia: {e3['Brescia']:.2f} min/cust/yr (band {_fmt_band(b3['Brescia'])} min/cust/yr)",
        f"c. Modena: {e3['Modena']:.2f} min/cust/yr (band {_fmt_band(b3['Modena'])} min/cust/yr)",
        f"d. Novara: {e3['Novara']:.2f} min/cust/yr (band {_fmt_band(b3['Novara'])} min/cust/yr)",
        f"e. Verona: {e3['Verona']:.2f} min/cust/yr (band {_fmt_band(b3['Verona'])} min/cust/yr)",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2028 overhead-feeder outage SAIDI by operating area",
        (
            f"1. Conform call_center_tickets_2023_2026.csv ({ctrl['call_center_tickets']:,} valid rows after removing "
            f"{cfull['call_center_tickets']['duplicates_removed']} exact duplicates and {cfull['call_center_tickets']['status_excluded']} cancelled/test rows), "
            f"crew_dispatch_tickets_2023_2026.csv ({ctrl['crew_dispatch_tickets']:,} valid rows), "
            f"legacy_overhead_linkage_2023_2026.csv ({ctrl['legacy_overhead_linkage']:,} linked pairs), and "
            f"substation_fpi_phase_log_2023_2026.csv ({ctrl['substation_fpi_phase_log']:,} valid FPI readings), "
            "normalizing Modena and Novara DD/MM/YYYY dates and area labels per Circular REP-TIQE-2028-04 Section 5."
        ),
        (
            "2. Join legacy_overhead_linkage_2023_2026.csv to crew_dispatch_tickets_2023_2026.csv and left-join "
            "substation_fpi_phase_log_2023_2026.csv on ticket_id to compare substation tripped phase against crew repaired phase. "
            f"Measure baseline relay phase-coding noise e0 = {d1['e0_pool']:.4f} ({d1['e0_pool_pct']:.2f}%) on isolated calm-day "
            "pairs (daily area ticket volume at most 4 and 4-key cell size equal to 2) and distinct-pair phase collision "
            f"probability q_eff from empirical crew phase shares (Bergamo {d1['q_eff']['Bergamo']:.4f}, Brescia {d1['q_eff']['Brescia']:.4f}, "
            f"Modena {d1['q_eff']['Modena']:.4f}, Novara {d1['q_eff']['Novara']:.4f}, Verona {d1['q_eff']['Verona']:.4f}). "
            f"FPI coverage sits heavily on low-clustering urban and industrial feeders ({d1['fpi_cov_urban_ind_pct']['Bergamo']:.1f}% in Bergamo) "
            f"versus storm-prone alpine and rural feeders ({d1['fpi_cov_alpine_rural_pct']['Bergamo']:.1f}% in Bergamo), diluting raw pooled "
            f"FPI conflict rates ({d1['fpi_conflict_pooled_pct']['Bergamo']:.2f}% in Bergamo)."
        ),
        (
            "3. Fit a conflict-marker logistic MLE for pair false-merge probability f(area, feeder_class, log cell_size, log day_tot) "
            "under P(conflict) = e0 + (q_eff - e0) * f with light L2 regularization (0.05), add recovered falsely-dropped crew CMI "
            "sum(f_i * crew_cmi_i) to base CMI (all Feed A tickets plus unlinked Feed B work orders), divide by 4 archive years, "
            "scale by overhead_exposure_scale_2028, and divide by served_customers_2028 in operating_plan_2028.csv. "
            f"Direct 4-key deduplication (f = 0) understates Bergamo at {fig['step1_direct']['Bergamo']:.2f} min/cust/yr "
            f"(independent-field Fellegi-Sunter yields {fig['step1_rigorous']['Bergamo']:.2f}, unstratified pooled FPI yields "
            f"{fig['step1_ofs']['Bergamo']:.2f}, and dropping all 4-key deduplication over-inflates Modena to {fig['step1_over']['Modena']:.2f}); "
            f"on held-out 2026 alpine/rural storm vs calm FPI phase conflicts (F1, observed jump {fal['F1']['obs']:.4f}), the fitted "
            f"conflict-marker model trained on 2023 to 2025 predicts {fal['F1']['golden']:.4f} against {fal['F1']['direct']:.4f} (direct), "
            f"{fal['F1']['rigorous']:.4f} (independent Fellegi-Sunter), and {fal['F1']['ofs']:.4f} (pooled FPI)."
        ),
        (
            f"4. Result: Projected 2028 overhead-feeder outage SAIDI (E1) is Bergamo {e1['Bergamo']:.2f} min/cust/yr "
            f"(band {_fmt_band(b1['Bergamo'])}), Brescia {e1['Brescia']:.2f} ({_fmt_band(b1['Brescia'])}), "
            f"Modena {e1['Modena']:.2f} ({_fmt_band(b1['Modena'])}), Novara {e1['Novara']:.2f} ({_fmt_band(b1['Novara'])}), "
            f"and Verona {e1['Verona']:.2f} ({_fmt_band(b1['Verona'])})."
        ),
        "",
        "### Independent step 2: 2028 FLISR stale-RTU manual-restoration excess SAIDI by operating area",
        (
            f"1. Conform feeder_automation_register.csv ({ctrl['feeder_automation_register']} automated feeders across five areas), "
            f"rtu_heartbeat_log_2025_2026.csv ({ctrl['rtu_heartbeat_log']:,} valid 1.5-hour polls after removing "
            f"{cfull['rtu_heartbeat_log']['duplicates_removed']:,} duplicates and {cfull['rtu_heartbeat_log']['status_excluded']} diagnostic test polls, "
            f"forming {d2['n_polls_per_feeder']:,} contiguous 1.5-hour polls per feeder across 2025 and 2026), and "
            f"flisr_fault_history_2025_2026.csv ({ctrl['flisr_fault_history']:,} faults with {d2['hist_lockouts_total']} legacy 6.0-hour lockouts)."
        ),
        (
            "2. Count sequential two-state transition counts (N00, N01, N10, N11) per feeder at historical polling interval "
            f"Delta_hist = {d2['hist_poll_hr']:.1f} hours, apply light empirical-Bayes shrinkage (weight 1.0 toward provincial transition rates), "
            "and invert the continuous-time two-state Markov (CTMC) generator eigenvalue rho_1 = 1 - p01 - p10 = exp(-(alpha + beta) * Delta_hist) "
            "to obtain feeder-specific stationary failure share pi_D and transition rate sum alpha + beta."
        ),
        (
            f"3. Rescale every feeder's persistence to the 2028 IEC-104 schedule (Delta_2028 = {d2['plan_2028_poll_hr']:.1f} hour, "
            f"cache validity TTL {d2['plan_2028_ttl_urban_suburban_hr']:.1f} hours on URBAN_RING and SUBURBAN_TIE feeders and "
            f"{d2['plan_2028_ttl_alpine_hr']:.1f} hours on ALPINE_RADIAL feeders) under Circular Section 3 discrete polling-tick freshness "
            "P_stale = pi_D * P(1->1 | 1h)^(K - 1), multiply by expected_faults_2028 * customers_2028 * manual_excess_min, and divide by "
            "served_customers_2028. Carrying historical 6.0-hour lockout rates flat understates Verona at "
            f"{fig['step2_direct_hist6h']['Verona']:.2f} min/cust/yr and Bergamo at {fig['step2_direct_hist6h']['Bergamo']:.2f} "
            f"(independent Bernoulli pi_D^K collapses Verona to {fig['step2_rigorous_bern']['Verona']:.2f}, area-pooled CTMC drops Verona "
            f"to {fig['step2_ofs_pool']['Verona']:.2f}, and raw RTU failure rate inflates Novara to {fig['step2_raw_pi']['Novara']:.2f}); "
            f"on held-out 2026 high-vs-low exposure feeder lockout polarity (F2, observed {fal['F2']['obs']:.4f}), the per-feeder CTMC "
            f"trained on 2025 polls predicts {fal['F2']['golden']:.4f} versus {fal['F2']['direct']:.4f} (raw fail rate), "
            f"{fal['F2']['indep']:.4f} (independent Bernoulli), and {fal['F2']['pool']:.4f} (area-pooled CTMC)."
        ),
        (
            f"4. Result: Projected 2028 FLISR stale-RTU manual-restoration excess SAIDI (E2) is Bergamo {e2['Bergamo']:.2f} min/cust/yr "
            f"(band {_fmt_band(b2['Bergamo'])}), Brescia {e2['Brescia']:.2f} ({_fmt_band(b2['Brescia'])}), "
            f"Modena {e2['Modena']:.2f} ({_fmt_band(b2['Modena'])}), Novara {e2['Novara']:.2f} ({_fmt_band(b2['Novara'])}), "
            f"and Verona {e2['Verona']:.2f} ({_fmt_band(b2['Verona'])})."
        ),
        "",
        "### Independent step 3: 2028 underground-cable and switchgear outage SAIDI by operating area",
        (
            f"1. Conform underground_oms_provisional_2023_2026.csv ({ctrl['underground_oms_provisional']:,} valid outages spanning "
            f"{d3['legacy_share_pct']:.0f}% LEGACY_NON_AMI and {d3['pilot_share_pct']:.0f}% PILOT_2G_AMI substations), "
            f"desk_audit_reconciliations_2023_2026.csv ({ctrl['desk_audit_reconciliations']:,} workstation reviews), and "
            f"ami_blind_verification_2023_2026.csv ({ctrl['ami_blind_verification']:,} blind 2G smart-meter verifications) and join on outage_id."
        ),
        (
            "2. Check incident-level log-discrepancy on the 2G AMI pilot overlap. Although mean log(desk/ami) sits near zero across "
            f"all five areas (Bergamo {d3['pilot_mean_log_gap']['Bergamo']:.4f}, Brescia {d3['pilot_mean_log_gap']['Brescia']:.4f}, "
            f"Modena {d3['pilot_mean_log_gap']['Modena']:.4f}, Novara {d3['pilot_mean_log_gap']['Novara']:.4f}, "
            f"Verona {d3['pilot_mean_log_gap']['Verona']:.4f}) because modern tele-signaled pilot substations carry near-zero mean OMS bias, "
            "regressing y = log(desk/oms) on x = log(ami/oms) per area reveals strong provincial workstation anchoring slopes k_a = 1 - alpha_a: "
            f"Bergamo {d3['k_hat']['Bergamo']:.4f}, Brescia {d3['k_hat']['Brescia']:.4f}, Modena {d3['k_hat']['Modena']:.4f}, "
            f"Novara {d3['k_hat']['Novara']:.4f}, and Verona {d3['k_hat']['Verona']:.4f}, alongside residual desk variance sig2_desk."
        ),
        (
            "3. Stratify each area into LEGACY_NON_AMI and PILOT_2G_AMI substations. On PILOT_2G_AMI outages apply the empirical 2G AMI "
            "lognormal duration multiplier; on LEGACY_NON_AMI outages decompress both mean log-discrepancy mu_true = mu_desk / k_a and "
            "residual variance var_true = max((var_desk - sig2_desk) / k_a^2, 0) into exp(mu_true + 0.5 * var_true), sum total 4-year "
            "underground CMI, divide by 4, scale by cable_exposure_scale_2028, and divide by served_customers_2028. "
            f"Raw desk-audit ratios understate Brescia at {fig['step3_direct_desk']['Brescia']:.2f} min/cust/yr and overstate Modena at "
            f"{fig['step3_direct_desk']['Modena']:.2f} (direct 2G AMI pilot ratio yields Brescia {fig['step3_calibrated_ami']['Brescia']:.2f}, "
            f"pooled national k_pool = {d3['k_pool']:.4f} without variance decompression yields Brescia {fig['step3_ofs_pool']['Brescia']:.2f}, "
            f"and applying global k_min over-inflates Brescia to {fig['step3_over']['Brescia']:.2f}); on held-out 2026 weak-vs-strong "
            f"anchoring slope contrast (F3, observed {fal['F3']['obs']:.4f}), the per-area anchoring model trained on 2023 to 2025 predicts "
            f"{fal['F3']['golden']:.4f} versus {fal['F3']['direct']:.4f} (unanchored desk) and {fal['F3']['pool']:.4f} (pooled slope)."
        ),
        (
            f"4. Result: Projected 2028 underground-cable and switchgear outage SAIDI (E3) is Bergamo {e3['Bergamo']:.2f} min/cust/yr "
            f"(band {_fmt_band(b3['Bergamo'])}), Brescia {e3['Brescia']:.2f} ({_fmt_band(b3['Brescia'])}), "
            f"Modena {e3['Modena']:.2f} ({_fmt_band(b3['Modena'])}), Novara {e3['Novara']:.2f} ({_fmt_band(b3['Novara'])}), "
            f"and Verona {e3['Verona']:.2f} ({_fmt_band(b3['Verona'])})."
        ),
        "",
        "### Combine",
        (
            "1. Sum each provincial operating area's three disjoint exposure streams in full floating-point precision per Circular "
            "REP-TIQE-2028-04 Section 1 (SAIDI_2028 = E1 + E2 + E3, excluding the two non-outage asset logs substation_sf6_gas_inventory_2026.csv "
            "and fleet_aerial_bucket_inspections_2026.csv) and classify against 36.0 (Defer ceiling) and 48.0 (Activate floor) min/cust/yr: "
            f"Bergamo {tot['Bergamo']:.2f} (Activate, margin {mgn['Bergamo']:.2f}), "
            f"Brescia {tot['Brescia']:.2f} (Hold, margin {mgn['Brescia']:.2f}), "
            f"Modena {tot['Modena']:.2f} (Hold, margin {mgn['Modena']:.2f}), "
            f"Novara {tot['Novara']:.2f} (Defer, margin {mgn['Novara']:.2f}), and "
            f"Verona {tot['Verona']:.2f} (Activate, margin {mgn['Verona']:.2f})."
        ),
        (
            "2. Independence across steps: omitting Step 1 alone (exact 4-key dedup) drops Bergamo from "
            f"{tot['Bergamo']:.2f} to {rt['drop_S1']['Bergamo']:.2f} (Hold) while leaving all Step 2 and Step 3 figures unchanged; "
            f"omitting Step 2 alone (historical 6.0-hour lockout rate flat) drops Verona from {tot['Verona']:.2f} to {rt['drop_S2']['Verona']:.2f} "
            f"(Hold) and Bergamo to {rt['drop_S2']['Bergamo']:.2f} (Hold); omitting Step 3 alone (raw desk audits) drops Brescia from "
            f"{tot['Brescia']:.2f} to {rt['drop_S3']['Brescia']:.2f} (Defer). Omitting all three steps (reflex route) files "
            f"Bergamo {rt['reflex']['Bergamo']:.2f} (Defer), Brescia {rt['reflex']['Brescia']:.2f} (Defer), Modena {rt['reflex']['Modena']:.2f} (Hold), "
            f"Novara {rt['reflex']['Novara']:.2f} (Defer), and Verona {rt['reflex']['Verona']:.2f} (Hold)."
        ),
        (
            f"3. Margins and robustness: the thinnest golden distance to any threshold is {fig['min_golden_margin']:.2f} min/cust/yr on Brescia "
            f"({tot['Brescia']:.2f} vs 48.0). Across all {fig['cartesian_total']:,} Cartesian combinations (15 x 15 x 15 across Steps 1, 2, and 3), "
            f"{fig['cartesian_flips']} flip the readiness call (minimum Cartesian margin {fig['min_cartesian_margin']:.2f} min/cust/yr), "
            "all six +/-20% single-stream perturbations hold the exact call, and composite held-out 2026 contrast error is "
            f"{fal['composite_golden']:.3f} vs {fal['composite_direct']:.3f} (direct, {fal['ratio_direct_vs_golden']:.1f}x worse), "
            f"{fal['composite_rigorous']:.3f} (rigorous textbook, {fal['ratio_rigorous_vs_golden']:.1f}x worse), and "
            f"{fal['composite_pooled']:.3f} (pooled shortcuts, {fal['ratio_pooled_vs_golden']:.1f}x worse)."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            "1. Alternative Step 1 conflict-marker link families (probit, complementary log-log, interaction or quadratic density GLMs, "
            "per-area MLE, CMI-weighted MLE, area-specific e0, or uniform q_eff = 2/3): probit yields Bergamo "
            f"{v1['V2_probit']['Bergamo']:.2f} and Verona {v1['V2_probit']['Verona']:.2f} min/cust/yr; per-area MLE yields Bergamo "
            f"{v1['V6_per_area']['Bergamo']:.2f} and Modena {v1['V6_per_area']['Modena']:.2f}; all 15 Step 1 variants sit within "
            f"{d1['spread_max']:.2f} min/cust/yr inside bands and preserve the exact 5-area call."
        ),
        (
            "2. Nonparametric stratified moment inversion on Step 1 across (area, feeder-class group, daily ticket volume tier) with "
            f"empirical-Bayes shrinkage (0, 15, or 40): unshrunk stratified inversion yields Bergamo {v1['V7_strat_raw']['Bergamo']:.2f} "
            f"and Verona {v1['V7_strat_raw']['Verona']:.2f} min/cust/yr (EB-15 yields Bergamo {v1['V8_strat_eb15']['Bergamo']:.2f}); "
            "every variant lands inside its Step 1 band and holds the identical call."
        ),
        (
            "3. Alternative Step 2 per-feeder continuous-time Markov estimators (unshrunk MLE, EB weights 0.25 to 4.0, empirical stationary pi_D, "
            "composite lag-1/lag-2 autocorrelation, numerical L-BFGS-B generator MLE, or empirical DOWN-run alternating renewal): "
            f"unshrunk CTMC MLE yields Verona {v2['V2_ctmc_mle']['Verona']:.2f} and Bergamo {v2['V2_ctmc_mle']['Bergamo']:.2f} min/cust/yr; "
            f"numerical MLE yields Verona {v2['V9_num_mle']['Verona']:.2f}; DOWN-run alternating renewal yields Verona "
            f"{v2['V11_runlen']['Verona']:.2f}; all 15 Step 2 variants sit within {d2['spread_max']:.2f} min/cust/yr and hold the call."
        ),
        (
            "4. Exposure-quantile stratified CTMC on Step 2 (3-bin or 4-bin feeder exposure strata within each operating area): "
            f"3-bin exposure CTMC yields Verona {v2['V12_exp_q3']['Verona']:.2f} and Bergamo {v2['V12_exp_q3']['Bergamo']:.2f} min/cust/yr "
            f"(4-bin yields Verona {v2['V13_exp_q4']['Verona']:.2f}), landing inside bands and preserving the exact call."
        ),
        (
            "5. Alternative Step 3 anchoring slope and variance-decompression estimators (no-intercept OLS, Huber robust, Deming TLS, "
            "unconstrained log-log, L1 quantile, EB-shrunk desk variance, de-noised Duan smearing, AMI variance transfer, cable-class "
            "stratification, customer WLS, or 2024 to 2026 three-year window): Deming TLS yields Brescia "
            f"{v3['V4_deming_exact']['Brescia']:.2f} and Bergamo {v3['V4_deming_exact']['Bergamo']:.2f} min/cust/yr; de-noised Duan smearing "
            f"yields Brescia {v3['V8_ols_duan']['Brescia']:.2f}; 2024 to 2026 window yields Brescia {v3['V12_3yr_24_26']['Brescia']:.2f}; "
            f"all 15 Step 3 variants sit within {d3['spread_max']:.2f} min/cust/yr and all {fig['cartesian_total']:,} Cartesian combinations preserve the call."
        ),
        "",
        "Tempting wrong approaches:",
        (
            "1. Direct ETL / Reflex route (4-key exact overhead deduplication + historical 6.0-hour FLISR lockout rate carried flat + "
            f"raw desk-audit underground cable ratio) files Bergamo {rt['reflex']['Bergamo']:.2f} (Defer), Brescia {rt['reflex']['Brescia']:.2f} (Defer), "
            f"Modena {rt['reflex']['Modena']:.2f} (Hold), Novara {rt['reflex']['Novara']:.2f} (Defer), and Verona {rt['reflex']['Verona']:.2f} (Hold), "
            "while the rigorous textbook route (independent-field Fellegi-Sunter + independent Bernoulli TTL formula pi_D^K + raw desk audits) "
            f"files Bergamo {rt['rigorous']['Bergamo']:.2f} (Defer), Brescia {rt['rigorous']['Brescia']:.2f} (Defer), Modena {rt['rigorous']['Modena']:.2f} (Hold), "
            f"Novara {rt['rigorous']['Novara']:.2f} (Defer), and Verona {rt['rigorous']['Verona']:.2f} (Defer). Both are ruled out by Circular REP-TIQE-2028-04 "
            "Section 5 (out-of-time 2026 predictive accuracy across feeder classes, exposure tiers, and substation groups) and the closed 2026 "
            f"data checks F1, F2, and F3 (composite normalized error {fal['composite_direct']:.3f} direct and {fal['composite_rigorous']:.3f} rigorous vs {fal['composite_golden']:.3f} golden)."
        ),
        (
            "2. Unstratified pooled one-step shortcuts (area-pooled FPI conflict rate ignoring 5x urban FPI skew yielding Bergamo E1 "
            f"{fig['step1_ofs']['Bergamo']:.2f}, area-pooled CTMC ignoring feeder persistence-exposure covariance dropping Verona E2 to "
            f"{fig['step2_ofs_pool']['Verona']:.2f} and total Verona SAIDI to {rt['ofs_S2']['Verona']:.2f} Hold, and pooled national anchoring slope "
            f"k_pool = {d3['k_pool']:.4f} without variance decompression yielding Brescia E3 {fig['step3_ofs_pool']['Brescia']:.2f}) miss every "
            "area band on their own steps and flip Verona to Hold; ruled out by Circular REP-TIQE-2028-04 Section 5 and the held-out 2026 data checks "
            f"F1 ({fal['F1']['ofs']:.4f} vs {fal['F1']['obs']:.4f}), F2 ({fal['F2']['pool']:.4f} vs {fal['F2']['obs']:.4f}), and "
            f"F3 ({fal['F3']['pool']:.4f} vs {fal['F3']['obs']:.4f}), composite error {fal['composite_pooled']:.3f} vs {fal['composite_golden']:.3f}."
        ),
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text, "Em dash found in submission.md!"
    out_path = os.path.join(task_dir, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return out_path


def write_metadata(task_dir=TASK_DIR):
    """Write task22/metadata.json with full per-file provenance, pull dates, license, and clean terminology."""
    F = W.FILES
    src_note = (
        "Simulated operational export for Rete Elettrica Padana S.p.A. (northern Italian 20 kV electricity "
        "distribution network, Italy; no external third-party files)."
    )
    lic = "Proprietary operational dataset (Rete Elettrica Padana S.p.A., internal use)"
    covers = {
        F["circular"]: "2028 ARERA TIQE Standby Restoration Readiness Circular REP-TIQE-2028-04 defining scope, exposure components, tier thresholds, polling-tick freshness rule, and deliverables.",
        F["plan"]: "2028 provincial operating plan with planned served customer PODs, overhead and cable network exposure growth factors, and TIQE readiness bounds.",
        F["call_tickets"]: "2023 to 2026 provincial call-center overhead trouble-ticket intake log with customer-minutes, caller counts, and export status.",
        F["crew_orders"]: "2023 to 2026 overhead field-crew dispatch work-order register with crew customer-minutes, repaired phase, and depot.",
        F["linkage"]: "2023 to 2026 nightly four-attribute overhead ticket-to-work-order linkage extract across five provincial operating areas.",
        F["fpi_log"]: "2023 to 2026 substation three-phase fault-passage indicator relay trip phase and fault current telemetry log.",
        F["feeder_reg"]: "Master register of 120 automated 20 kV feeders listing tier, physical attributes, 2028 customer and fault forecasts, manual restoration excess, and polling/TTL schedules.",
        F["rtu_log"]: "2025 to 2026 sequential 1.5-hour SCADA remote terminal unit heartbeat polling archive across 120 automated 20 kV feeders.",
        F["flisr_hist"]: "2025 to 2026 automated feeder FLISR fault event history under the 1.5-hour polling and 6.0-hour cache validity configuration.",
        F["ug_oms"]: "2023 to 2026 underground 20 kV cable and ring-main switchgear provisional OMS interruption register across non-AMI and 2G AMI pilot sites.",
        F["desk_audit"]: "2023 to 2026 post-event provincial OMS workstation desk reconciliation durations for audited underground outages.",
        F["ami_blind"]: "2023 to 2026 independent 2G smart-meter last-gasp and restoration-gasp verification durations on pilot substations.",
        F["dist_sf6"]: "2026 substation SF6 switchgear gas pressure inspection and cylinder top-up maintenance ledger.",
        F["dist_fleet"]: "2026 provincial utility aerial bucket-truck hydraulic and dielectric safety certification inspection ledger.",
    }
    files_meta = {}
    for fname in sorted(covers.keys()):
        files_meta[fname] = {
            "source": src_note,
            "pulled": W.EXPORTED[fname].strftime("%Y-%m-%d"),
            "license": lic,
            "covers": covers[fname],
        }

    meta = {
        "task": "task22",
        "as_of": W.AS_OF,
        "decision": "2028 ARERA TIQE standby restoration readiness tier assignment (Activate, Hold, Defer) across Rete Elettrica Padana S.p.A.'s five northern Italian 20 kV provincial operating areas.",
        "deliverables": [
            W.GOLDEN_FILES["csv"],
            W.GOLDEN_FILES["xlsx"],
        ],
        "distractor_files": list(W.DISTRACTOR_FILES),
        "stated_inputs": ["36.0", "48.0", "2028", "2026", "480,000", "540,000", "340,000", "260,000", "420,000", "120", "1.5", "6.0", "1.0", "3.0", "4.0"],
        "field_terms": [],
        "files": files_meta,
    }

    out_path = os.path.join(task_dir, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out_path


if __name__ == "__main__":
    sp = write_submission()
    mp = write_metadata()
    print("Wrote:", sp, os.path.getsize(sp), "bytes")
    print("Wrote:", mp, os.path.getsize(mp), "bytes")
