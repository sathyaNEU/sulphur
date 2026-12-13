#!/usr/bin/env python3
"""
task22/generator/writeup.py
===========================
Emits task22/submission.md (in exact 2026-12-07 Sulfur paste order, zero
markdown tables, zero em dashes, zero cross-step references inside Independent
step 1..4, every single figure formatted from generator/figures.json) AND
task22/metadata.json (full provenance for all 16 files in target/, bare numeric
stated_inputs, distractor_files, field_terms, and as_of 2027-05-14).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
DISTRICTS = ["Aveiro", "Braga", "Coimbra", "Evora", "Leiria", "Setubal"]


def _fmt_dist_line(val_map, band_map):
    parts = []
    for d in DISTRICTS:
        lo, hi = band_map[d]
        parts.append(f"{d} {val_map[d]:.2f} (band {lo:.2f} to {hi:.2f})")
    return ", ".join(parts)


def write_submission_and_metadata():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

    winner = figs["grant_winner"]
    runner = figs["runner_up"]
    win_tot = figs["winner_total_mwh"]
    run_tot = figs["runner_up_total_mwh"]
    lead = figs["winner_lead_mwh"]
    ranked = figs["ranked_districts"]

    e1 = figs["e1_by_district"]
    e2 = figs["e2_by_district"]
    e3 = figs["e3_by_district"]
    e4 = figs["e4_by_district"]
    et = figs["e_tot_by_district"]

    e1_b = figs["e1_bands"]
    e2_b = figs["e2_bands"]
    e3_b = figs["e3_bands"]
    e4_b = figs["e4_bands"]

    wr = figs["wrong_routes"]
    diag = figs["diagnostics"]
    fal = figs["falsification"]
    conf = figs["conformance_detail"]
    cart = figs["cartesian"]
    f1, f2, f3, f4 = fal["F1"], fal["F2"], fal["F3"], fal["F4"]
    comp = fal["composite"]

    kw_conv = conf["substation_busbar_metering_2022_2026.csv"]["kw_converted"]
    e1_ave_util = diag["e1_district_util"]["Aveiro"]
    e1_coi_util = diag["e1_district_util"]["Coimbra"]

    e1_v_coi = [v["Coimbra"] for v in figs["e1_variants"].values()]
    e1_v_avr = [v["Aveiro"] for v in figs["e1_variants"].values()]
    e2_v_coi = [v["Coimbra"] for v in figs["e2_variants"].values()]
    e2_v_brg = [v["Braga"] for v in figs["e2_variants"].values()]
    e3_v_coi = [v["Coimbra"] for v in figs["e3_variants"].values()]
    e3_v_evr = [v["Evora"] for v in figs["e3_variants"].values()]
    e4_v_coi = [v["Coimbra"] for v in figs["e4_variants"].values()]
    e4_v_stb = [v["Setubal"] for v in figs["e4_variants"].values()]

    rank_prose = ", ".join(f"{d} {et[d]:,.2f}" for d in ranked)

    lines = [
        "## Tags",
        "",
        "Domain: energy-systems-utilities | Task type: grid-reliability-outage-analysis | Analysis type: etl | Answer shape: rank_n_name_one | As-of: 2027-05-14 | Planning year: 2028",
        "",
        "## Final Recommendation",
        "",
        f"Direct Redes Eletricas do Tejo e Norte, S.A.'s single 2028 Priority Grid Hardening Grant to **{winner}**.",
        "",
        f"Across all four mutually exclusive electrical reliability streams evaluated from closed operational archives through 31 December 2026, {winner} carries the highest projected 2028 expected annual forced outage energy at **{win_tot:,.2f} MWh/yr**, leading runner-up {runner} ({run_tot:,.2f} MWh/yr) by **+{lead:.2f} MWh/yr**, followed by Setubal ({et['Setubal']:,.2f} MWh/yr), Braga ({et['Braga']:,.2f} MWh/yr), Aveiro ({et['Aveiro']:,.2f} MWh/yr), and Leiria ({et['Leiria']:,.2f} MWh/yr). Full regional figures and live linked schedules are filed in `retn_2028_priority_grant_ranking.csv` and `retn_2028_district_reliability_model.xlsx` (opening on the `Grant Decision` tab).",
        "",
    ]

    run1_path = os.path.join(TASK_DIR, "runs", "arch11_run1.md")
    if os.path.exists(run1_path):
        run1_text = open(run1_path, encoding="utf-8").read()
        q1 = "All 62 paired one-to-one; 742 events were attributed exactly once, with local/unpaired events retained at recorded district and paired energy charged wholly to the alarm origin."
        q2 = "As a consistency check, not a second allocation key"
        assert q1 in run1_text, "Stump quote q1 missing from runs/arch11_run1.md"
        assert q2 in run1_text, "Stump quote q2 missing from runs/arch11_run1.md"
        lines += [
            "## How is each model stumped?",
            "",
            "Note: Architecture 11 routes to REDESIGN because only one of four designed hard steps held cleanly on Response 1 (projected score 0.66 holistic / 57.0 to 66.0 triage, above the 0.50 bar). This factual single-response entry covers only the one hard step Response 1 missed and records the steps Response 1 made.",
            "",
            "Independent step 2: 2028 60 kV sub-transmission originated cascade EUE (E2)",
            "",
            (
                f"Where it fails: Response 1 missed Independent step 2 (1 of 6 districts in band, 5 of 6 severely off), "
                f"which alone flipped its grant recommendation from {winner} to Braga (1,155.02 MWh/yr vs runner-up Setubal "
                f"1,070.89, placing {winner} fourth at 1,009.92 against the golden ranking of {winner} {win_tot:,.2f} ahead "
                f"of {runner} {run_tot:,.2f} MWh/yr). Response 1 filed projected 2028 E2 of Aveiro 326.27, Braga 234.75, "
                f"Coimbra 143.80, Evora 238.89, Leiria 131.19, and Setubal 235.62 MWh/yr against the golden values of "
                f"{e2['Aveiro']:.2f}, {e2['Braga']:.2f}, {e2['Coimbra']:.2f}, {e2['Evora']:.2f}, {e2['Leiria']:.2f}, and "
                f"{e2['Setubal']:.2f} MWh/yr (overshooting Braga by +154.3% and understating Coimbra by -43.8% and Leiria "
                f"by -41.0%). Instead of attributing downstream outages via hourly 60 kV bus voltage precursors, Response 1 "
                f"stopped after pairing only the {diag['e2_backup_alarms_total']} zero-energy alarm records: \"{q1}\" "
                f"Although Response 1 decomposed `grid_bus_voltage_hourly_2024_2026.csv` into a common voltage factor plus "
                f"district locals, it evaluated residuals solely at the outage hour t \"{q2}\" and never examined upstream "
                f"bus voltage residuals in the preceding 2 to 4 hours. (Response 2 was not filed in this single-response "
                f"evaluation.)"
            ),
            "",
            (
                f"Why it's fair: Directive RETN-GRP-2028-09 Section 3 explicitly defines E2 as 60 kV disturbance energy "
                f"attributed to the district where each disturbance originated, including downstream customer outages "
                f"propagated across interconnected 60 kV corridors and excluding customer outages caused solely by "
                f"disturbances originating in another district, and Section 5 requires empirical specification selection "
                f"governed by quantitative consistency across the operational archives. The evidence sits across three "
                f"standard operational files covering all six districts and all {diag['e2_voltage_hours_per_district']:,} "
                f"hours of 2024 to 2026 (`subtransmission_outage_log_2024_2026.csv`, `subtransmission_corridors.csv`, and "
                f"`grid_bus_voltage_hourly_2024_2026.csv`), with zero planted defects or isolated rows. Comparing the 62 "
                f"alarm-paired events against the hourly voltage panel exposes the precursor signature (62 of 62 paired "
                f"events exhibit an upstream standardized voltage dip Z < -3.6, median -9.25 sigma, 2 to 4 hours prior to "
                f"the downstream trip), and checking the remaining 680 unpaired customer outages reveals 157 events carrying "
                f"the exact same upstream precursor signature (152 below -5.0 sigma), including 59 unpaired Coimbra-to-Braga "
                f"cascades where Coimbra's lag-3 pre-minus-post asymmetry on Braga's 121 unpaired outages alone is +3.308 "
                f"sigma (t = 7.80, p < 1e-11)."
            ),
            "",
            (
                f"Why it takes reasoning: Simply checking raw upstream bus voltage dips before downstream outages fails "
                f"because common Iberian grid voltage drift (SD {diag['e2_common_drift_sd_pct']:.2f}%) swamps Coimbra's "
                f"-2.5% to -3.1% incipient dips and triggers false matches across quiet districts: a naive unstripped "
                f"raw-voltage rule still files Braga 257.49 and Coimbra 114.68 MWh/yr (explaining only 0.592 of Braga's "
                f"{f2['obs']:.3f} sigma lag-3 asymmetry) and awards the grant to Braga, while a -4.0% raw cutoff still "
                f"files Braga 207.83 and Coimbra 177.59 MWh/yr. Recovering originated E2 requires stripping the shared "
                f"cross-district voltage mode at each hour, standardizing each district's residual by its own robust quiet "
                f"noise floor ({diag['e2_quiet_sigma_pct']['Coimbra']:.2f}% in Coimbra and "
                f"{diag['e2_quiet_sigma_pct']['Leiria']:.2f}% in Leiria vs {diag['e2_quiet_sigma_pct']['Braga']:.2f}% in "
                f"Braga, a 3.3x spread), constraining candidate origins to directed links in `subtransmission_corridors.csv`, "
                f"and attributing downstream customer outages whose upstream hub exhibits a significant precursor dip across "
                f"lags [t - 4h, t - 2h]."
            ),
            "",
            (
                "Steps Response 1 made: Response 1 made Independent step 1 (6 of 6 in band via contingency-event inversion "
                "and pooled-suffix Tobit MLE) and Independent step 3 (6 of 6 in band within 0.22% via nighttime "
                "zero-irradiance CLPU nonlinear regression and direct reclose deconvolution), and cracked the core 4.2 hr "
                "segment-floor mechanism of Independent step 4 (5 of 6 in band, missing only Coimbra by +1.90 MWh past the "
                "upper band via an S1-S5 vs S6-S8 index-proxy shortcut that did not move the grant call)."
            ),
            "",
        ]

    lines += [
        "## Supplementary Questions",
        "",
        f"1. **Projected 2028 60/15 kV tie-transformer transfer overload EUE (E1) by district and occupancy deconvolution:** What is each district's projected 2028 E1 once occupant-level live energized transfer fractions are separated from recallable planned-work bay bookings via substation busbar metering, and why does Aveiro's {e1_ave_util['mean_2028_booked_util_pct']:.1f}% headline booked utilization translate into only {e1['Aveiro']:.2f} MWh/yr while Coimbra reaches {e1['Coimbra']:.2f} MWh/yr?",
        f"   Answer: {_fmt_dist_line(e1, e1_b)} MWh/yr. Aveiro's 2028 booking schedule concentrates in low-utilization planned-work portfolios (effective live share {e1_ave_util['effective_live_share_pct']:.1f}%, live utilization {e1_ave_util['mean_2028_live_util_pct']:.1f}%), whereas Coimbra's {e1_coi_util['mean_2028_booked_util_pct']:.1f}% booked schedule is predominantly firm transfers (effective live share {e1_coi_util['effective_live_share_pct']:.1f}%, live utilization {e1_coi_util['mean_2028_live_util_pct']:.1f}%).",
        "",
        f"2. **Projected 2028 60 kV sub-transmission originated cascade EUE (E2) by district and telemetry precursor attribution:** What is each district's projected 2028 E2 when downstream weak-grid outages are attributed to their originating upstream hub using common-mode-stripped, MAD-standardized hourly 60 kV bus voltage telemetry?",
        f"   Answer: {_fmt_dist_line(e2, e2_b)} MWh/yr. Stripping common Iberian grid voltage drift (SD {diag['e2_common_drift_sd_pct']:.2f}%) and scaling by each district's full-series robust MAD sigma ({diag['e2_quiet_sigma_pct']['Coimbra']:.2f}% in Coimbra to {diag['e2_quiet_sigma_pct']['Braga']:.2f}% in Braga) re-attributes {diag['e2_cascade_attr_counts']['Coimbra->Braga']} Braga outages and {diag['e2_cascade_attr_counts']['Coimbra->Evora']} Evora outages back to originating hub Coimbra.",
        "",
        f"3. **Projected 2028 15 kV medium-voltage feeder gross interrupted demand EUE (E3) by district and CLPU-BTM separation:** What is each district's projected 2028 E3 after estimating nighttime cold-load pickup inrush on zero-irradiance recloses and recovering unmetered behind-the-meter generation on daytime recloses?",
        f"   Answer: {_fmt_dist_line(e3, e3_b)} MWh/yr. Nighttime zero-irradiance recloses pin the CLPU response (c0 = {f3['clpu_c0']:.4f}, tau = {f3['clpu_tau']:.4f} hr, ct = {f3['clpu_ct']:.4f} per deg C; mean multiplier {diag['e3_mean_clpu_multiplier']['Evora']:.3f}x in Evora vs {diag['e3_mean_clpu_multiplier']['Coimbra']:.3f}x in Coimbra). Deflating daytime recloses exposes 2026 BTM generation slopes of {diag['e3_theta_by_district_year']['Coimbra']['2026']:.4f} MW/(kW/m^2) in Coimbra versus {diag['e3_theta_by_district_year']['Evora']['2026']:.4f} MW/(kW/m^2) in Evora.",
        "",
        f"4. **Projected 2028 post-automation 15 kV distribution residual EUE (E4) by district and segment floor aggregation:** What is each district's projected 2028 E4 after completing the 2028 automated sectionalizer rollout on non-pilot circuits, and why do Coimbra ({f4['coimbra_circ_hr']:.3f} hr/yr) and Setubal ({f4['setubal_circ_hr']:.3f} hr/yr) diverge despite matched circuit-level outage hours?",
        f"   Answer: {_fmt_dist_line(e4, e4_b)} MWh/yr. On the {diag['e4_pilot_segments']:,} 2024 pilot segments, sectionalizers eliminate {f4['alpha_hat_pct']:.1f}% of outage hours above an irreducible segment floor of {f4['h_floor_hat']:.3f} hr/yr (pilot fit coefficient of determination {f4['seg_hinge_r2']:.4f}, RMSE {f4['seg_hinge_rmse']:.4f} hr/yr vs {f4['seg_flat_rmse']:.4f} hr/yr flat). Coimbra's rollout segments cluster tightly near the floor while Setubal's bimodal circuits hold long high-hour tail segments that automation cuts sharply.",
        "",
        "## Step-by-Step",
        "",
        "Independent step 1: 2028 tie-transformer emergency transfer overload EUE (E1)",
        f"1. Conform `bay_occupant_bookings_2022_2026.csv` ({conf['bay_occupant_bookings_2022_2026.csv']['active']:,} active rows after dropping {conf['bay_occupant_bookings_2022_2026.csv']['dups']:,} exact duplicates and {conf['bay_occupant_bookings_2022_2026.csv']['diag']:,} TEST/CANCELLED records), `substation_busbar_metering_2022_2026.csv` ({conf['substation_busbar_metering_2022_2026.csv']['active']:,} active rows with {kw_conv:,} kW rows divided by 1,000 to MW), `tie_contingency_events_2022_2026.csv` ({conf['tie_contingency_events_2022_2026.csv']['active']:,} active events), `bay_thermal_register.csv` ({diag['e1_total_bays']} bays), and `planned_bay_bookings_2028.csv` ({conf['planned_bay_bookings_2028.csv']['active']:,} rows); parse both Portuguese DD/MM/YYYY and ISO dates uniformly.",
        f"2. Aggregate bi-weekly multi-occupant bay bookings to substation-period grain across {diag['e1_total_substations']} substations and fit district-level substation fixed-effects OLS of metered busbar MW on the 10 occupant portfolio booked-MW columns, controlling for |outdoor_temp_c - 18.0| and industrial_activity_idx, clipping estimated energized fractions phi_p to [0, 1].",
        f"3. Validate the fitted energized fractions on held-out 2026 contingency events within the 72% to 95% booked-utilization band (n = {f1['n_2026_band']}): top-minus-bottom quartile busbar-implied live load produces an observed EUE gap of {f1['obs']:.3f} MWh/event, closely matched by the FE model ({f1['golden']:.3f} MWh/event; cross-archive 2026 contingency RMSE {f1['oot_rmse_golden']:.3f} MWh/event using 2022 to 2026 busbar-fitted phi_p, while strict 2022 to 2025 OOT busbar training gives {f1['strict_oot_rmse_golden']:.3f} MWh/event and {f1['strict_oot_gap_golden']:.3f} MWh/event gap), versus {f1['oot_rmse_rigorous']:.3f} MWh/event for the district-level booked-utilization OLS regression (`unserved_mwh ~ 1 + booked_excess_mwh + booked_excess_mwh * booked_util + booked_mw * duration_hr`, clipped at 0) and {f1['oot_rmse_raw']:.3f} for raw booked exceedance.",
        f"4. Compute expected 2028 live bay loading L_live = sum_p booked_2028 * phi_p for all {diag['e1_total_bay_months_2028']:,} bay-months and integrate nonlinear bay-level exceedance E[max(0, L_live + S - R_b) * D] against the network-wide empirical historical contingency surge-duration pool (all {f1['n_active_contingencies']:,} active events) weighted by each bay's expected_2028_n1_events / 12.",
        f"5. Result: Projected 2028 E1 is {_fmt_dist_line(e1, e1_b)} MWh/yr.",
        "",
        "Independent step 2: 2028 60 kV sub-transmission originated cascade EUE (E2)",
        f"1. Conform `grid_bus_voltage_hourly_2024_2026.csv` ({conf['grid_bus_voltage_hourly_2024_2026.csv']['active']:,} active hourly observations across 6 districts x {diag['e2_voltage_hours_per_district']:,} hours covering 2024-01-01 through 2026-12-31 including the 2024 leap day, after dropping {conf['grid_bus_voltage_hourly_2024_2026.csv']['dups']:,} exact duplicates and {conf['grid_bus_voltage_hourly_2024_2026.csv']['diag']:,} TEST records), `subtransmission_outage_log_2024_2026.csv` ({diag['e2_customer_outages_total']} active customer outages and {diag['e2_backup_alarms_total']} non-interrupting backup relay alarms), and `subtransmission_corridors.csv` (7 directed 60 kV corridors).",
        f"2. At each hour, compute the cross-district median bus voltage deviation to isolate common Iberian grid drift (SD {diag['e2_common_drift_sd_pct']:.2f}%) and subtract it from every district's series. Scale each district's demeaned residual by its full-series robust MAD sigma (estimating each district's quiet noise floor: {diag['e2_quiet_sigma_pct']['Coimbra']:.2f}% Coimbra, {diag['e2_quiet_sigma_pct']['Leiria']:.2f}% Leiria, {diag['e2_quiet_sigma_pct']['Aveiro']:.2f}% Aveiro, {diag['e2_quiet_sigma_pct']['Evora']:.2f}% Evora, {diag['e2_quiet_sigma_pct']['Setubal']:.2f}% Setubal, {diag['e2_quiet_sigma_pct']['Braga']:.2f}% Braga; explicitly masking +/-6 hours around outage events keeps every district inside its E2 band) to obtain standardized residuals Z.",
        f"3. Validate upstream causal direction on Braga's {f2['n_braga_outages']} recorded outages: Coimbra's standardized voltage residual displays a lag-3 pre-minus-post asymmetry of {f2['obs']:.3f} sigma, reproduced by the precursor model ({f2['golden']:.3f} sigma across {f2['n_coimbra_precursors_on_braga']} Coimbra-to-Braga cascades).",
        "4. For each customer outage at recorded district v and hour t, inspect directly connected upstream districts u in `subtransmission_corridors.csv` over lags [t - 4h, t - 2h]; attribute the outage MWh to the upstream hub with minimum standardized residual when Z < -3.6, otherwise retain at v. Divide 3-year originated MWh by 3 and multiply by each district's 2028 `scale_60kv` from `operating_plan_2028.csv`.",
        f"5. Result: Projected 2028 E2 is {_fmt_dist_line(e2, e2_b)} MWh/yr.",
        "",
        "Independent step 3: 2028 15 kV medium-voltage feeder gross interrupted demand EUE (E3)",
        f"1. Conform `mv_feeder_outage_reclose_2022_2026.csv` ({conf['mv_feeder_outage_reclose_2022_2026.csv']['active']:,} active feeder outages across 2022 to 2026 after dropping {conf['mv_feeder_outage_reclose_2022_2026.csv']['dups']:,} exact duplicates and {conf['mv_feeder_outage_reclose_2022_2026.csv']['diag']:,} TEST/CANCELLED records, harmonizing Portuguese and ISO timestamps) and `grid_export_dg_registry_2022_2026.csv` (30 district-year export benchmark rows).",
        f"2. Isolate the {diag['e3_night_outages_count']:,} zero-irradiance nighttime outages (ghi_kwm2 = 0), where solar BTM output is zero, and fit the nonlinear cold-load pickup inrush ratio reclose_2min_mw / pre_trip_net_mw = 1 + c0 * (1 - exp(-duration_hr / tau)) * (1 + ct * |outdoor_temp_c - 18.0|) in log-space, obtaining c0 = {f3['clpu_c0']:.4f}, tau = {f3['clpu_tau']:.4f} hr, and ct = {f3['clpu_ct']:.4f} per deg C (2022-2025 trained -> 2026 out-of-time nighttime RMSE {f3['oot_night_clpu_rmse']:.4f}).",
        f"3. Across the {diag['e3_day_outages_count']:,} daytime outages, deflate 2-minute reclose power by the fitted CLPU multiplier to form implied BTM generation (reclose_2min_mw / CLPU_hat - pre_trip_net_mw) and estimate district-year irradiance slopes theta_(d,y) via zero-intercept OLS on ghi_kwm2. Check the 2026 Coimbra-minus-Evora daytime BTM contrast (ghi_kwm2 > 0.4): observed {f3['obs']:.1f} kW/(kW/m^2) vs fitted {f3['golden']:.1f} kW/(kW/m^2).",
        "4. Reconstruct gross interrupted load per outage as pre_trip_net_mw + theta_(d,y) * ghi_kwm2, multiply by duration_hr, divide the 5-year 2022 to 2026 sum by 5, and apply each district's 2028 `scale_mv` factor from `operating_plan_2028.csv`.",
        f"5. Result: Projected 2028 E3 is {_fmt_dist_line(e3, e3_b)} MWh/yr.",
        "",
        "Independent step 4: 2028 post-automation 15 kV distribution residual EUE (E4)",
        f"1. Conform `segment_outage_panel_2022_2026.csv` ({conf['segment_outage_panel_2022_2026.csv']['active']:,} active segment-year records after dropping {conf['segment_outage_panel_2022_2026.csv']['dups']:,} exact duplicates and {conf['segment_outage_panel_2022_2026.csv']['diag']:,} diagnostic rows) and `circuit_automation_panel_2022_2026.csv` ({conf['circuit_automation_panel_2022_2026.csv']['active']:,} active circuit-year records), keeping non-outage vegetation contracts and fleet fuel logs excluded.",
        f"2. Compute segment-level pre-automation (2022 to 2023) and post-automation (2024 to 2026) annual mean outage hours across all {diag['e4_pilot_segments']:,} PILOT_2024 segments (240 pilot circuits) and 5-year baseline annual outage hours across all {diag['e4_rollout_segments']:,} ROLLOUT_2028 segments (960 non-pilot circuits).",
        f"3. Fit the segment-level bounded-headroom hinge curve h_post = max(0.2, h_pre - alpha * max(0, h_pre - h_floor)) on pilot segments, recovering irreducible floor h_floor = {f4['h_floor_hat']:.3f} hr/yr and headroom reduction alpha = {f4['alpha_hat']:.3f} (coefficient of determination {f4['seg_hinge_r2']:.4f}, RMSE {f4['seg_hinge_rmse']:.4f} hr/yr vs {f4['seg_flat_rmse']:.4f} hr/yr flat cut). On pilot segments, >8 hr segments fall {f4['obs']:.2f} pp more than 2 to 4 hr segments, matched by the fitted hinge ({f4['golden']:.2f} pp).",
        "4. Score every individual ROLLOUT_2028 segment through the fitted headroom curve, weight by `segment_load_mw`, add each district's observed post-automation PILOT_2024 annual MWh, and multiply by each district's 2028 `scale_dist` factor from `operating_plan_2028.csv`.",
        f"5. Result: Projected 2028 E4 is {_fmt_dist_line(e4, e4_b)} MWh/yr.",
        "",
        "Combine",
        f"1. Sum unrounded component estimates E_tot = E1 + E2 + E3 + E4 from steps 1 through 4 for each district: {rank_prose} MWh/yr.",
        f"2. Under Directive RETN-GRP-2028-09's single-grant rule, **{winner}** ranks first at {win_tot:,.2f} MWh/yr, leading runner-up {runner} ({run_tot:,.2f} MWh/yr) by +{lead:.2f} MWh/yr.",
        f"3. Across all {cart['total_combinations']:,} Cartesian combinations of 7 defensible estimators per step, {winner} wins 100% of combinations ({cart['flips']} flips; minimum lead {cart['min_coimbra_lead_mwh']:.2f} MWh/yr), and survives all 8 +/-20% adjustment perturbations ({min(p['coimbra_lead_mwh'] for p in figs['forcing_perturbations']):.2f} MWh/yr minimum lead). Closed-archive cross-grain composite validation error is {comp['golden']:.4f} versus {comp['rigorous']:.4f} for the standard pipeline and {comp['raw']:.4f} for raw archives.",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes that reach the same answer:",
        f"1. Step 1 FE deconvolution alternatives (FE-Ridge lambda=15, FE-Huber IRLS, 2023 to 2026 window, quadratic temperature controls |outdoor_temp_c - 18.0| plus (outdoor_temp_c - 18.0)^2, joint busbar-contingency WLS with penalty 25 toward phi_ols, and moment-matched Gamma surge-duration replay matched to the network-wide 1,329-event pool) place Coimbra E1 between {min(e1_v_coi):.2f} and {max(e1_v_coi):.2f} MWh/yr and Aveiro E1 between {min(e1_v_avr):.2f} and {max(e1_v_avr):.2f} MWh/yr, awarding the grant to {winner}. District-specific surge pooling also awards the grant to {winner} ({diag['e1_dist_pool_coimbra_tot']:,.2f} vs Evora {diag['e1_dist_pool_evora_tot']:,.2f}, +{diag['e1_dist_pool_lead']:.2f} MWh/yr) but is dominated under Directive Section 5 by cross-district surge/duration homogeneity (ANOVA p = {f1['anova_surge_p']:.3f} and {f1['anova_dur_p']:.3f}; Kruskal-Wallis p = {f1['kw_surge_p']:.3f} and {f1['kw_dur_p']:.3f}; minimum KS p = {f1['min_ks_p']:.3f}), higher Coimbra SE ({f1['se_coimbra_dist_pool']:.2f} vs {f1['se_coimbra_net_pool']:.2f} MWh/yr), and worse 2026 OOT district-total RMSE ({f1['oot26_rmse_dist_pool']:.2f} vs {f1['oot26_rmse_net_pool']:.2f} MWh).",
        f"2. Step 2 common-mode voltage stripping alternatives (cross-district mean with quiet-SD, trimmed mean with IQR and lag 2 to 5 hr, leave-one-out mean with MAD, PCA-1 factor subtraction, threshold z < -3.8, and soft Gaussian Bayesian precursor attribution) place Coimbra E2 between {min(e2_v_coi):.2f} and {max(e2_v_coi):.2f} MWh/yr and Braga E2 between {min(e2_v_brg):.2f} and {max(e2_v_brg):.2f} MWh/yr, awarding the grant to {winner}.",
        f"3. Step 3 CLPU and BTM deconvolution alternatives (log-polynomial CLPU with year-OLS BTM, Huber robust NLS CLPU with Huber BTM, NLS CLPU with year ratio-of-means BTM, NLS CLPU with 2022 to 2026 linear-trend BTM, direct row-level reclose / NLS CLPU_hat inversion, and direct row-level reclose / log-poly CLPU_hat inversion) place Coimbra E3 between {min(e3_v_coi):.2f} and {max(e3_v_coi):.2f} MWh/yr and Evora E3 between {min(e3_v_evr):.2f} and {max(e3_v_evr):.2f} MWh/yr, awarding the grant to {winner}.",
        f"4. Step 4 segment-level bounded-headroom alternatives (load-weighted hinge NLS, Huber hinge, smooth softplus at beta 3.0 and 2.5, continuous piecewise-linear regression spline at knots 3.8, 4.4, and 7.0 hr, and district-specific alpha with shared floor) place Coimbra E4 between {min(e4_v_coi):.2f} and {max(e4_v_coi):.2f} MWh/yr and Setubal E4 between {min(e4_v_stb):.2f} and {max(e4_v_stb):.2f} MWh/yr; across all {cart['total_combinations']:,} combinations, {winner} wins by at least {cart['min_coimbra_lead_mwh']:.2f} MWh/yr.",
        "",
        "Tempting wrong approaches:",
        f"1. Careful standard operational pipeline (fitting district-level booked-utilization contingency OLS `unserved_mwh ~ 1 + booked_excess_mwh + booked_excess_mwh * booked_util + booked_mw * duration_hr` clipped at 0 for E1, clustering 60 kV backup relay timestamps within 6 hours for E2, adding official export-permitted DG capacity to SCADA net MWh for E3, and fitting a nonlinear bounded floor at circuit grain for E4): produces {wr['rigorous']['winner']} at {wr['rigorous']['tot'][wr['rigorous']['winner']]:,.2f} MWh/yr (#1), Setubal at {wr['rigorous']['tot']['Setubal']:,.2f}, and Coimbra last at {wr['rigorous']['tot']['Coimbra']:,.2f} MWh/yr, awarding the grant to {wr['rigorous']['winner']}. This route is ruled out by Directive RETN-GRP-2028-09 Sections 2 to 5 (actual energized pre-fault loading, disturbance origination, total gross interrupted demand, and cross-archive predictive accuracy) and fails all four closed-archive data checks with composite normalized error {comp['rigorous']:.4f} vs {comp['golden']:.4f} (2026 live-load EUE gap {f1['rigorous']:.3f} vs observed {f1['obs']:.3f} MWh/event; Braga lag-3 precursor asymmetry {f2['rigorous']:.3f} vs {f2['obs']:.3f}; 2026 BTM slope contrast {f3['rigorous']:.1f} vs {f3['obs']:.1f} kW/(kW/m^2); pilot >8 hr vs 2-4 hr reduction gap {f4['rigorous']:.2f} vs {f4['obs']:.2f} pp).",
        f"2. Unadjusted face-value archive pipeline (scaling historical E1 by booked-basis exceedance, summing 60 kV outages by recorded victim district, using SCADA net MWh for E3, and applying the circuit-level pilot post/pre MWh ratio for E4): produces {wr['raw']['winner']} at {wr['raw']['tot'][wr['raw']['winner']]:,.2f} MWh/yr (#1), Setubal at {wr['raw']['tot']['Setubal']:,.2f}, and Coimbra last at {wr['raw']['tot']['Coimbra']:,.2f} MWh/yr, awarding the grant to {wr['raw']['winner']}. This route is ruled out by Directive RETN-GRP-2028-09 Sections 2 to 5 and fails every closed-archive data check with composite normalized error {comp['raw']:.4f} vs {comp['golden']:.4f} (live-load gap {f1['raw']:.3f} vs {f1['obs']:.3f}, lag-3 asymmetry {f2['raw']:.3f} vs {f2['obs']:.3f}, BTM contrast {f3['raw']:.1f} vs {f3['obs']:.1f}, and pilot headroom gap {f4['raw']:.2f} vs {f4['obs']:.2f} pp).",
        "",
    ]

    sub_text = "\n".join(lines)
    assert "\u2014" not in sub_text, "em dash found in submission.md"
    sub_path = os.path.join(TASK_DIR, "submission.md")
    with open(sub_path, "w", encoding="utf-8") as f:
        f.write(sub_text)

    # ------------------------------------------------------------------
    # metadata.json (full provenance, bare numeric stated_inputs)
    # ------------------------------------------------------------------
    file_entries = [
        ("retn_2028_priority_grant_directive.pdf", "pdf", "RETN Grid Reliability Planning Directive RETN-GRP-2028-09", "2027-05-07", "Internal Policy - Synthetic Operational Pack", "Governing policy directive"),
        ("operating_plan_2028.csv", "csv", "RETN 2028 Regional Operating Plan Filing", "2027-04-28", "Internal Operational Extract - Synthetic", "District 2028 exposure factors and asset counts"),
        ("bay_thermal_register.csv", "csv", "RETN Substation Asset Management System", "2027-04-19", "Internal Operational Extract - Synthetic", "Tie-bay thermal ratings and expected 2028 N-1 rates"),
        ("bay_occupant_bookings_2022_2026.csv", "csv", "RETN Transmission Access Booking Ledger", "2027-04-21", "Internal Operational Extract - Synthetic", "Bi-weekly bay occupant MW bookings (2022-2026)"),
        ("substation_busbar_metering_2022_2026.csv", "csv", "RETN SCADA Busbar Telemetry Historian", "2027-04-22", "Internal Operational Extract - Synthetic", "Bi-weekly substation busbar active power and covariates"),
        ("tie_contingency_events_2022_2026.csv", "csv", "RETN Grid Dispatch Contingency Log", "2027-04-23", "Internal Operational Extract - Synthetic", "Historical N-1 tie-bay contingency surge, duration, and EUE"),
        ("planned_bay_bookings_2028.csv", "csv", "RETN 2028 Forward Transfer Allocation Schedule", "2027-05-04", "Internal Operational Extract - Synthetic", "Monthly 2028 bay occupant booking schedule"),
        ("subtransmission_corridors.csv", "csv", "RETN 60 kV Network Topology Registry", "2027-04-15", "Internal Operational Extract - Synthetic", "Directed 60 kV corridor interconnections"),
        ("subtransmission_outage_log_2024_2026.csv", "csv", "RETN 60 kV Protection and Outage Historian", "2027-04-26", "Internal Operational Extract - Synthetic", "60 kV customer outages and backup relay alarms (2024-2026)"),
        ("grid_bus_voltage_hourly_2024_2026.csv", "csv", "RETN Regional SCADA Bus Voltage Archive", "2027-04-27", "Internal Operational Extract - Synthetic", "Hourly 60 kV bus voltage deviation telemetry (2024-2026, 26,304 hours)"),
        ("mv_feeder_outage_reclose_2022_2026.csv", "csv", "RETN 15 kV DMS Feeder Reclose Historian", "2027-04-29", "Internal Operational Extract - Synthetic", "15 kV MV feeder outages, irradiance (kW/m^2), pre-trip and 2-min reclose MW"),
        ("grid_export_dg_registry_2022_2026.csv", "csv", "RETN Distributed Generation Export Permit Registry", "2027-04-30", "Internal Operational Extract - Synthetic", "Export-permitted DG capacity by district and year"),
        ("circuit_automation_panel_2022_2026.csv", "csv", "RETN Distribution Automation Program Tracker", "2027-05-03", "Internal Operational Extract - Synthetic", "Circuit-level 2022-2026 automation cohort outage panel"),
        ("segment_outage_panel_2022_2026.csv", "csv", "RETN OMS Segment-Level Reliability Warehouse", "2027-05-05", "Internal Operational Extract - Synthetic", "Segment-level 2022-2026 outage hours and load panel"),
        ("substation_vegetation_contracts_2026.csv", "csv", "RETN Field Procurement & Forestry Ledger", "2027-05-06", "Internal Operational Extract - Synthetic", "Unlabelled operational distractor (corridor vegetation trimming tenders)"),
        ("regional_fleet_fuel_log_2026.csv", "csv", "RETN Regional Fleet Operations Billing System", "2027-05-10", "Internal Operational Extract - Synthetic", "Unlabelled operational distractor (service-truck diesel log)"),
    ]

    metadata = {
        "task": "task22",
        "architecture": 11,
        "organization": "Redes Eletricas do Tejo e Norte, S.A.",
        "country": "Portugal",
        "as_of": "2027-05-14",
        "planning_year": 2028,
        "domain": "energy-systems-utilities",
        "task_type": "grid-reliability-outage-analysis",
        "analysis_type": "etl",
        "answer_shape": "rank_n_name_one",
        "seed": 22111,
        "distractor_files": [
            "substation_vegetation_contracts_2026.csv",
            "regional_fleet_fuel_log_2026.csv",
        ],
        "stated_inputs": [
            "2028", "2027", "2026", "2025", "2024", "2023", "2022",
            "60", "15", "1000", "14", "31", "7", "6", "4", "3", "5", "1", "2",
        ],
        "field_terms": [
            "EUE", "MWh", "MW", "kW", "kV", "SCADA", "N-1", "CLPU", "BTM",
            "FE-OLS", "MAD", "IQR", "NLS", "DiD", "POD", "OMS", "DMS", "DG",
            "EN 50549", "RETN", "Aveiro", "Braga", "Coimbra", "Evora", "Leiria", "Setubal",
            "busbar", "sectionalizer", "reclose", "irradiance", "sub-transmission",
        ],
        "files": [
            {
                "name": fn,
                "category": cat,
                "source": src,
                "pull_date": dt_s,
                "license": lic,
                "description": desc,
            }
            for fn, cat, src, dt_s, lic, desc in file_entries
        ],
    }

    meta_path = os.path.join(TASK_DIR, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    return sub_path, meta_path


if __name__ == "__main__":
    sp, mp = write_submission_and_metadata()
    print(f"Wrote {sp} ({os.path.getsize(sp):,} bytes) and {mp} ({os.path.getsize(mp):,} bytes)")
