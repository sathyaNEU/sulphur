"""Emit ag_task5/submission.md strictly from figures.json (2026-12-07 v6 blocks, approved house style, zero tables, zero em/en dashes)."""


def write(path, fig):
    rmap = {r["desk_id"]: r for r in fig["desk_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]
    wm = fig["writeup_metrics"]

    gw0 = s1p["gw"]["0"] if "0" in s1p["gw"] else s1p["gw"][0]
    gw1 = s1p["gw"]["1"] if "1" in s1p["gw"] else s1p["gw"][1]
    gipp_b = s3p["GIPP-REG"]

    vmap = {v["name"]: v for v in fig["variants"]}
    v_ll = vmap["V06_s1_loglog_tail"]
    v_atp = vmap["V08_s1_atp_blend"]
    v_nb = vmap["V09_s2_negbin"]
    v_shap = vmap["V14_s2_shapley"]
    v_cll = vmap["V17_s3_cloglog"]
    v_joint = vmap["V24_joint_b"]

    letters = "abcdefg"
    csv_lines = []
    for ch, r in zip(letters, fig["desk_rows"]):
        csv_lines.append(
            f"   {ch}. {r['desk_id']} ({r['corridor_name']}): "
            f"{r['total_overrun_rate_2027']:.2f} per 1,000 hrs (band {r['band_low']:.2f} to {r['band_high']:.2f}), "
            f"{r['annual_overruns_2027']:.1f} annual overruns, {r['intervention_tier']}."
        )
    csv_block = "\n".join(csv_lines)

    win_lines = []
    for ch, r in zip(letters, fig["desk_rows"]):
        win_lines.append(
            f"   {ch}. {r['desk_id']}: C1 steady single-desk {r['steady_single_desk_rate']:.2f}, "
            f"C2 night amalgamation {r['night_amalgamation_rate']:.2f}, "
            f"C3 post-handover rotation {r['handover_rotation_rate']:.2f} per 1,000 hrs."
        )
    win_block = "\n".join(win_lines)

    txt = f"""# ag_task5: Tasman Rail Operations Control 2027 Desk Overrun Classification

## Tags

**Domain:** Engineering and Physical Sciences, Human Factors & Ergonomics (workload, fatigue, and shift analysis).
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

**Assign BEND-LIN, BALL-COR, and GIPP-REG to Console Split & Roster Redesign, MEL-EAST, GEEL-COR, and MEL-WEST to Targeted Roster Stagger, and ALBU-FRT to Routine Monitoring under the 2027 Victorian timetable.** This rejects both the face-value SCADA / home-desk / static-handover reading and the flat mean-ping / equal-split / shift-length standard reading, which place metropolitan desks into Console Split while dropping all three genuinely overloaded regional desks below the split hurdle.

## Supplementary Questions

### tasman_control_fatigue_summary_2027.csv

Seven rows, one per Victorian train-control desk sorted descending by 2027 human overrun rate, reporting each desk's operating-window rates (C1, C2, C3), combined 2027 overrun rate with honest band, annual overrun volume, and VRSN-14 intervention tier.

1. Assigned 2027 intervention tier, combined human overrun rate past 15.0 s per 1,000 active dispatch hours (honest band in parentheses), and annual overrun volume by control desk:
{csv_block}

### tasman_control_fatigue_reconciliation_2027.xlsx

Opening sheet `Executive_Summary` states the seven-desk tiering call and portfolio totals with live formulas linked to `Desk_Attribution_2027`, `S1_SCADA_Deconvolution`, `S2_Night_Amalgamation`, `S3_Handover_Rotation`, `Validation_Falsification`, and `Sensitivity_Variants`.

2. Corridor breakout across the three independent operating windows (per 1,000 active dispatch hours; primary-step bands BEND-LIN C1 {fig['c1_band'][0]:.2f} to {fig['c1_band'][1]:.2f}, BALL-COR C2 {fig['c2_band'][0]:.2f} to {fig['c2_band'][1]:.2f}, GIPP-REG C3 {fig['c3_band'][0]:.2f} to {fig['c3_band'][1]:.2f}):
{win_block}
3. Console Split group and full-network 2027 totals (honest band in parentheses):
   a. Console Split group unweighted mean rate: {fig['split_group_mean_rate']:.2f} per 1,000 hrs ({fig['split_mean_band'][0]:.2f} to {fig['split_mean_band'][1]:.2f}), {fig['split_group_annual_overruns']:.1f} annual overruns ({fig['split_ov_band'][0]:.1f} to {fig['split_ov_band'][1]:.1f}).
   b. Full-network hours-weighted rate: {fig['network_overrun_rate']:.2f} per 1,000 hrs ({fig['net_rate_band'][0]:.2f} to {fig['net_rate_band'][1]:.2f}), {fig['total_network_annual_overruns']:.1f} total annual overruns ({fig['tot_ov_band'][0]:.1f} to {fig['tot_ov_band'][1]:.1f}) across {ps['total_2027_hours_k']:.2f} thousand active hours.

## Step-by-Step

Independent step 1: Steady single-desk 2027 human overrun rate (C1)

1. Conform `scada_alarm_acknowledgements_2026.csv` ({ps['scada_alarm_rows']:,} rows, mapping {ps['s1_legacy_rows']:,} Q1 legacy `VL-` codes via `desk_code_crosswalk.csv`), convert {ps['ms_converted_pings']} Q1 `ms` pings in `scada_gateway_diagnostics_2026.json` (`{ps['gateway_ping_rows']:,}` pings), apply the Week {ps['geel_switch_week']} Geelong gateway cutover in `console_topology_amalgamations_2026.xlsx`, and drop {ps['draft_timetable_excluded']} `DRAFT_REV1` rows in `timetable_2027_roster_plan.xlsx` plus the three non-signalling distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
2. Fit each gateway's convex M/M/1 queueing latency curve on `scada_gateway_diagnostics_2026.json` (`GW-METRO-1`: `a = {gw0[0]:.3f} s`, `b = {gw0[1]:.3f} s`, `c = {gw0[2]:.3f}`; `GW-REG-WEST`: `a = {gw1[0]:.3f} s`, `b = {gw1[1]:.3f} s`, `c = {gw1[2]:.3f}`) and subtract burst-load latency from recorded timestamps.
3. Reject raw SCADA times (`F1 = {fal['direct']['f1_s']:.3f} s`) and flat mean-ping subtraction (`F1 = {fal['rigorous']['f1_s']:.3f} s`, which inflates MEL-EAST to {rt['rigorous']['members']['MEL-EAST']:.2f} and MEL-WEST to {rt['rigorous']['members']['MEL-WEST']:.2f}); fit right-censored log-normal MLE on `GW-REG-WEST` where `AUTO_SUPPRESS` clips at `{wm['suppress_cap_sec']:.1f} s` (BEND-LIN `mu = {s1p['desks']['BEND-LIN']['mu']:.3f}`, `sigma = {s1p['desks']['BEND-LIN']['sig']:.3f}`, `P(> 15 s) = {wm['bendigo_p15_pct']:.2f}%`), matching {ps['atp_trigger_rows']} onboard triggers in `locomotive_atp_triggers_2026.csv` to `F1 = {fal['golden']['f1_s']:.3f} s`.
4. Result: Steady single-desk 2027 human overrun rates (C1) are **BEND-LIN {fig['c1_bendigo_single_desk_rate']:.2f}** (band {fig['c1_band'][0]:.2f} to {fig['c1_band'][1]:.2f}), MEL-EAST {rmap['MEL-EAST']['steady_single_desk_rate']:.2f}, MEL-WEST {rmap['MEL-WEST']['steady_single_desk_rate']:.2f}, GEEL-COR {rmap['GEEL-COR']['steady_single_desk_rate']:.2f}, GIPP-REG {rmap['GIPP-REG']['steady_single_desk_rate']:.2f}, BALL-COR {rmap['BALL-COR']['steady_single_desk_rate']:.2f}, and ALBU-FRT {rmap['ALBU-FRT']['steady_single_desk_rate']:.2f} per 1,000 active hours.

Independent step 2: Amalgamated night-console 2027 human overrun rate (C2)

1. Join all {ps['night_amalg_blocks']} combined wing-console overnight shift blocks in `night_console_amalgamation_log_2026.csv` to the varying 2-desk and 3-desk pairing templates in `console_topology_amalgamations_2026.xlsx`, and read the {wm['weeks_per_year']} approved 2027 paired night blocks from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit the joint cognitive-load Poisson MLE `mu_pool = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10`, recovering super-additive overload `kappa = {s2p['kappa_hat']:.4f}` and BALL-COR marginal intensity `lambda = {wm['ball_lam_per10']:.3f}`.
3. Reject home-desk attribution (`F2 = {fal['direct']['f2_pool']:.3f} overruns/block`) and equal `1 / k` splitting (`F2 = {fal['rigorous']['f2_pool']:.3f}`, which lowers BALL-COR C2 to {rt['S2_lost']['c2']:.2f}); the joint-load inversion matches 3-desk and Ballarat templates to `F2 = {fal['golden']['f2_pool']:.3f} overruns/block`.
4. Result: Amalgamated night-console 2027 human overrun rates (C2) are **BALL-COR {fig['c2_ballarat_night_amalg_rate']:.2f}** (band {fig['c2_band'][0]:.2f} to {fig['c2_band'][1]:.2f}), GEEL-COR {rmap['GEEL-COR']['night_amalgamation_rate']:.2f}, BEND-LIN {rmap['BEND-LIN']['night_amalgamation_rate']:.2f}, ALBU-FRT {rmap['ALBU-FRT']['night_amalgamation_rate']:.2f}, GIPP-REG {rmap['GIPP-REG']['night_amalgamation_rate']:.2f}, MEL-EAST {rmap['MEL-EAST']['night_amalgamation_rate']:.2f}, and MEL-WEST {rmap['MEL-WEST']['night_amalgamation_rate']:.2f} per 1,000 active hours.

Independent step 3: Post-handover circadian-rotation 2027 human overrun rate (C3)

1. Conform `roster_shift_chains_2026.csv` ({ps['roster_handover_rows']:,} operator transitions, mapping {ps['s3_legacy_rows']:,} Q1 legacy `VL-` codes via `desk_code_crosswalk.csv`) and pull each desk's approved 2027 rotation and cross-desk swap shares from `timetable_2027_roster_plan.xlsx`.
2. Fit desk-specific logistic models over `is_backward`, `is_swap`, `is_backward * is_swap`, and `shift_length_hr - 8.0` (GIPP-REG intercept `{gipp_b[0]:.3f}`, backward `{gipp_b[1]:.3f}`, swap `{gipp_b[2]:.3f}`, interaction `{gipp_b[3]:.3f}`).
3. Reject static 2026 handover rates (`F3 = {fal['direct']['f3_pp']:.3f} pp`) and shift-length OLS (`F3 = {fal['rigorous']['f3_pp']:.3f} pp`, which drops GIPP-REG C3 to {rt['S3_lost']['c3']:.2f}); the four-cell logit matches observed rotation-by-swap rates to `F3 = {fal['golden']['f3_pp']:.3f} pp`.
4. Result: Post-handover circadian-rotation 2027 human overrun rates (C3) are **GIPP-REG {fig['c3_gippsland_rotation_rate']:.2f}** (band {fig['c3_band'][0]:.2f} to {fig['c3_band'][1]:.2f}), BEND-LIN {rmap['BEND-LIN']['handover_rotation_rate']:.2f}, BALL-COR {rmap['BALL-COR']['handover_rotation_rate']:.2f}, GEEL-COR {rmap['GEEL-COR']['handover_rotation_rate']:.2f}, MEL-EAST {rmap['MEL-EAST']['handover_rotation_rate']:.2f}, MEL-WEST {rmap['MEL-WEST']['handover_rotation_rate']:.2f}, and ALBU-FRT {rmap['ALBU-FRT']['handover_rotation_rate']:.2f} per 1,000 active hours.

Combine

1. Sum the three mutually exclusive operating windows (`C1 + C2 + C3`) per desk and multiply by approved 2027 active dispatch hours ({ps['total_2027_hours_k']:.2f} thousand total) to get Full-Network Hours-Weighted Rate {fig['network_overrun_rate']:.2f} per 1,000 hrs ({fig['total_network_annual_overruns']:.1f} total annual overruns) and Console Split mean {fig['split_group_mean_rate']:.2f} per 1,000 hrs ({fig['split_group_annual_overruns']:.1f} overruns).
2. Under VRSN-14 thresholds ({wm['tier_stagger_min']:.1f} and {wm['tier_split_min']:.1f}), BEND-LIN ({rmap['BEND-LIN']['total_overrun_rate_2027']:.2f}), BALL-COR ({rmap['BALL-COR']['total_overrun_rate_2027']:.2f}), and GIPP-REG ({rmap['GIPP-REG']['total_overrun_rate_2027']:.2f}) fall in Console Split & Roster Redesign, MEL-EAST ({rmap['MEL-EAST']['total_overrun_rate_2027']:.2f}), GEEL-COR ({rmap['GEEL-COR']['total_overrun_rate_2027']:.2f}), and MEL-WEST ({rmap['MEL-WEST']['total_overrun_rate_2027']:.2f}) in Targeted Roster Stagger, and ALBU-FRT ({rmap['ALBU-FRT']['total_overrun_rate_2027']:.2f}) in Routine Monitoring (minimum boundary clearance {wm['min_boundary_margin']:.2f}).
3. Each step independently flips its own desk: dropping Independent step 1 alone drops BEND-LIN to {rt['S1_lost']['members']['BEND-LIN']:.2f} (Routine) while pushing metro desks past {wm['tier_split_min']:.1f}; dropping Independent step 2 alone drops BALL-COR to {rt['S2_lost']['members']['BALL-COR']:.2f} (Targeted Roster Stagger); dropping Independent step 3 alone drops GIPP-REG to {rt['S3_lost']['members']['GIPP-REG']:.2f} (Routine). All {wm['variant_count']} blind variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% stream perturbations keep the exact seven-desk classification, with composite falsification error {fal['golden']['composite']:.2f} times versus {fal['rigorous']['composite']:.2f} times (rigorous) and {fal['direct']['composite']:.2f} times (direct).

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Log-logistic right-censored tail on `GW-REG-WEST` (`V06_s1_loglog_tail`): BEND-LIN C1 {v_ll['c1']:.2f}, full-network rate {v_ll['network_rate']:.2f} ({v_ll['total_overruns']:.1f} overruns), same seven-desk call.
2. ATP-anchored empirical Bayes tail blend (`V08_s1_atp_blend`): BEND-LIN C1 {v_atp['c1']:.2f}, full-network rate {v_atp['network_rate']:.2f} ({v_atp['total_overruns']:.1f} overruns), same seven-desk call.
3. Negative-binomial overdispersed night-console MLE (`V09_s2_negbin`): BALL-COR C2 {v_nb['c2']:.2f}, full-network rate {v_nb['network_rate']:.2f} ({v_nb['total_overruns']:.1f} overruns), same seven-desk call.
4. Cooperative Shapley night-console overload attribution (`V14_s2_shapley`): BALL-COR C2 {v_shap['c2']:.2f}, full-network rate {v_shap['network_rate']:.2f} ({v_shap['total_overruns']:.1f} overruns), same seven-desk call.
5. Complementary log-log four-cell handover GLM (`V17_s3_cloglog`): GIPP-REG C3 {v_cll['c3']:.2f}, full-network rate {v_cll['network_rate']:.2f} ({v_cll['total_overruns']:.1f} overruns), same seven-desk call.
6. Joint robust specification (`V24_joint_b`, power-law queue + Shapley night + additive logit): full-network rate {v_joint['network_rate']:.2f} ({v_joint['total_overruns']:.1f} overruns), Console Split mean {v_joint['split_mean']:.2f}, same seven-desk call.

Tempting wrong approaches:
1. Flat mean-ping subtraction, equal `1 / k` night splitting, and shift-length OLS (`rigorous` route): full-network rate {rt['rigorous']['network_rate']:.2f} ({rt['rigorous']['total_overruns']:.1f} overruns), misclassifying six of seven desks (MEL-EAST {rt['rigorous']['members']['MEL-EAST']:.2f}, MEL-WEST {rt['rigorous']['members']['MEL-WEST']:.2f}, GEEL-COR {rt['rigorous']['members']['GEEL-COR']:.2f} in Split; BEND-LIN {rt['rigorous']['members']['BEND-LIN']:.2f}, BALL-COR {rt['rigorous']['members']['BALL-COR']:.2f}, GIPP-REG {rt['rigorous']['members']['GIPP-REG']:.2f} below {wm['tier_split_min']:.1f}); ruled out by 2026 native-unit checks (`F1 = {fal['rigorous']['f1_s']:.3f} s` vs `{fal['golden']['f1_s']:.3f} s`, `F2 = {fal['rigorous']['f2_pool']:.3f}` vs `{fal['golden']['f2_pool']:.3f}`, `F3 = {fal['rigorous']['f3_pp']:.3f} pp` vs `{fal['golden']['f3_pp']:.3f} pp`, composite `{fal['rigorous']['composite']:.2f} times`).
2. Face-value SCADA timestamps, home-desk night attribution, and static 2026 handover rates (`direct` route): full-network rate {rt['direct']['network_rate']:.2f} ({rt['direct']['total_overruns']:.1f} overruns), misclassifying six of seven desks (MEL-EAST {rt['direct']['members']['MEL-EAST']:.2f}, MEL-WEST {rt['direct']['members']['MEL-WEST']:.2f}, GEEL-COR {rt['direct']['members']['GEEL-COR']:.2f} in Split; BEND-LIN {rt['direct']['members']['BEND-LIN']:.2f}, BALL-COR {rt['direct']['members']['BALL-COR']:.2f}, GIPP-REG {rt['direct']['members']['GIPP-REG']:.2f} below {wm['tier_split_min']:.1f}); ruled out by onboard ATP and 2026 operational checks (`F1 = {fal['direct']['f1_s']:.3f} s`, `F2 = {fal['direct']['f2_pool']:.3f}`, `F3 = {fal['direct']['f3_pp']:.3f} pp`, composite `{fal['direct']['composite']:.2f} times`).
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
