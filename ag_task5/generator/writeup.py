"""Emit ag_task5/submission.md strictly from figures.json (H2 headings, space before units, zero em/en dashes)."""


def write(path, fig):
    rmap = {r["desk_id"]: r for r in fig["desk_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]
    wm = fig["writeup_metrics"]

    def _fmt_grp(ids):
        return ", ".join(
            f"{d} ({rmap[d]['total_overrun_rate_2027']:.2f} / 1,000 hrs, band {rmap[d]['band_low']:.2f} to "
            f"{rmap[d]['band_high']:.2f}, {rmap[d]['annual_overruns_2027']:.1f} overruns)"
            for d in ids
        )

    split_str = _fmt_grp(fig["tier_groups"]["split"])
    stag_str = _fmt_grp(fig["tier_groups"]["stagger"])
    rout_str = _fmt_grp(fig["tier_groups"]["routine"])

    tbl_lines = [
        "| Desk ID | Corridor Control Desk | Active Hrs (k) | Steady Single-Desk (C1) | Night Amalgamation (C2) | Handover Rotation (C3) | 2027 Overrun Rate (/1k hrs) | Honest Band | Annual Overruns | Intervention Tier |",
        "|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for r in fig["desk_rows"]:
        tbl_lines.append(
            f"| {r['desk_id']} | {r['corridor_name']} | {r['active_dispatch_hours_k']:.2f} | "
            f"{r['steady_single_desk_rate']:.2f} | {r['night_amalgamation_rate']:.2f} | "
            f"{r['handover_rotation_rate']:.2f} | {r['total_overrun_rate_2027']:.2f} | "
            f"{r['band_low']:.2f} to {r['band_high']:.2f} | {r['annual_overruns_2027']:.1f} | "
            f"{r['intervention_tier']} |"
        )
    desk_table = "\n".join(tbl_lines)

    gw0 = s1p["gw"]["0"] if "0" in s1p["gw"] else s1p["gw"][0]
    gw1 = s1p["gw"]["1"] if "1" in s1p["gw"] else s1p["gw"][1]
    lam_map = dict(zip(fig["desks"], s2p["lam_hat"]))
    gipp_b = s3p["GIPP-REG"]

    vmap = {v["name"]: v for v in fig["variants"]}
    v_ll = vmap["V06_s1_loglog_tail"]
    v_atp = vmap["V08_s1_atp_blend"]
    v_nb = vmap["V09_s2_negbin"]
    v_shap = vmap["V14_s2_shapley"]
    v_cll = vmap["V17_s3_cloglog"]
    v_joint = vmap["V24_joint_b"]

    txt = f"""## Final Recommendation

For the 2027 Victorian timetable roster review under Victorian Rail Safety Notice VRSN-14 and Operations Planning Circular OC-2027-04 (as of {fig['as_of']}), Tasman Rail Operations Control projects a **Full-Network Hours-Weighted Human Overrun Rate of {fig['network_overrun_rate']:.2f} overruns per 1,000 active dispatch hours** (honest estimation band {fig['net_rate_band'][0]:.2f} to {fig['net_rate_band'][1]:.2f}) and **{fig['total_network_annual_overruns']:.1f} Total Annual Human Overruns** (honest band {fig['tot_ov_band'][0]:.1f} to {fig['tot_ov_band'][1]:.1f}) across the {wm['total_desks']} Victorian train-control desks ({ps['total_2027_hours_k']:.2f} thousand approved active dispatch hours). Across the three Console Split desks, the unweighted mean overrun rate is **{fig['split_group_mean_rate']:.2f} per 1,000 active hours** (band {fig['split_mean_band'][0]:.2f} to {fig['split_mean_band'][1]:.2f}) accounting for **{fig['split_group_annual_overruns']:.1f} annual overruns** (band {fig['split_ov_band'][0]:.1f} to {fig['split_ov_band'][1]:.1f}).

Assigned 2027 control-desk intervention classifications under VRSN-14 (`> {wm['sla_sec']:.1f} s` human acknowledgement threshold):

- **Console Split & Roster Redesign (>= {wm['tier_split_min']:.1f} per 1,000 active hrs, {wm['split_count']} desks):** {split_str}.
- **Targeted Roster Stagger ({wm['tier_stagger_min']:.1f} to < {wm['tier_split_min']:.1f} per 1,000 active hrs, {wm['stagger_count']} desks):** {stag_str}.
- **Routine Monitoring (< {wm['tier_stagger_min']:.1f} per 1,000 active hrs, {wm['routine_count']} desk):** {rout_str}.

This filing explicitly rejects three shortcut attributions that misclassify six of seven desks and fail native-unit 2026 falsification checks (F1 to F3) by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times:

1. **Direct face-value SCADA and roster appraisal (network rate {rt['direct']['network_rate']:.2f} / 1,000 hrs; {rt['direct']['total_overruns']:.1f} overruns):** Reading raw gateway-timestamped acknowledgements above {wm['sla_sec']:.1f} s, crediting night pools only to the first-listed desk, and carrying 2026 static handover means forward inflates metropolitan desks MEL-EAST ({rt['direct']['members']['MEL-EAST']:.2f}), MEL-WEST ({rt['direct']['members']['MEL-WEST']:.2f}), and GEEL-COR ({rt['direct']['members']['GEEL-COR']:.2f}) into Console Split while dropping all three genuinely overloaded regional desks (BEND-LIN {rt['direct']['members']['BEND-LIN']:.2f}, BALL-COR {rt['direct']['members']['BALL-COR']:.2f}, GIPP-REG {rt['direct']['members']['GIPP-REG']:.2f}) below {wm['tier_split_min']:.1f}.
2. **Rigorous standard / pooled-average appraisal (network rate {rt['rigorous']['network_rate']:.2f} / 1,000 hrs; {rt['rigorous']['total_overruns']:.1f} overruns):** Subtracting flat mean gateway ping latency, splitting amalgamated night pools equally (`1 / k`), and regressing handover overruns on shift length alone still falsely places MEL-EAST ({rt['rigorous']['members']['MEL-EAST']:.2f}), MEL-WEST ({rt['rigorous']['members']['MEL-WEST']:.2f}), and GEEL-COR ({rt['rigorous']['members']['GEEL-COR']:.2f}) above {wm['tier_split_min']:.1f} while dropping BEND-LIN ({rt['rigorous']['members']['BEND-LIN']:.2f}), BALL-COR ({rt['rigorous']['members']['BALL-COR']:.2f}), and GIPP-REG ({rt['rigorous']['members']['GIPP-REG']:.2f}) below {wm['tier_split_min']:.1f}.
3. **Uniform worst-case over-correction route (network rate {rt['over_all']['network_rate']:.2f} / 1,000 hrs; generous route {rt['generous']['network_rate']:.2f} / 1,000 hrs):** Treating all elevated SCADA timestamps as breaches, double-counting joint night pools onto every constituent desk, and applying peak backward-swap hazards to all shift transitions pushes every single desk above {wm['tier_split_min']:.1f} (including Routine ALBU-FRT at {rt['over_all']['members']['ALBU-FRT']:.2f}).

## Supplementary Questions

1. **Desk-Level 2027 Human Overrun Rates, Three-Window Attribution, Uncertainty Bands, Annual Volumes, and Intervention Tiers:** What is each Victorian control desk's steady single-desk rate (`C1`), amalgamated night-console burden (`C2`), post-handover rotation rate (`C3`), total 2027 human overrun rate, uncertainty range, annual overrun count, and intervention tier?

{desk_table}

2. **Console Split Group & Full-Network 2027 Totals:** What are the combined 2027 human alarm overrun rate and volume metrics for the Console Split group and full Tasman Rail control network?
   - **Console Split Group Unweighted Mean Rate (BEND-LIN, BALL-COR, GIPP-REG):** {fig['split_group_mean_rate']:.2f} overruns per 1,000 active hours (honest band {fig['split_mean_band'][0]:.2f} to {fig['split_mean_band'][1]:.2f}).
   - **Console Split Group Annual Overruns:** {fig['split_group_annual_overruns']:.1f} overruns (honest band {fig['split_ov_band'][0]:.1f} to {fig['split_ov_band'][1]:.1f}).
   - **Total Network 2027 Annual Human Overruns:** {fig['total_network_annual_overruns']:.1f} overruns (honest band {fig['tot_ov_band'][0]:.1f} to {fig['tot_ov_band'][1]:.1f}).
   - **Full-Network Hours-Weighted Overrun Rate:** {fig['network_overrun_rate']:.2f} overruns per 1,000 active hours (honest band {fig['net_rate_band'][0]:.2f} to {fig['net_rate_band'][1]:.2f}).

3. **Native-Unit 2026 Falsification Diagnostics and Cross-Specification Stability:** How do the three reconstructed control-room models perform against onboard locomotive ATP human latency (F1), three-desk and Ballarat night-amalgamation templates (F2), and four-cell rotation-by-swap handover rates (F3), and does the seven-desk tier call hold across estimation variants and +/-{wm['perturbation_pct']}% stream perturbations?
   - **F1 (Independent Onboard Locomotive ATP Human Response RMSE across {ps['atp_trigger_rows']} triggers):** Validated convex burst-queue deconvolution and right-censored 12.0 s tail model achieves **{fal['golden']['f1_s']:.3f} s** vs flat mean-ping rigorous ({fal['rigorous']['f1_s']:.3f} s, {wm['f1_rig_ratio']:.1f} times worse), raw SCADA direct ({fal['direct']['f1_s']:.3f} s), and uniform over-correction ({fal['over_all']['f1_s']:.3f} s).
   - **F2 (Amalgamated 3-Desk & Ballarat Night-Console Template RMSE across {ps['night_amalg_blocks']} night blocks):** Validated joint cognitive-load Poisson inversion achieves **{fal['golden']['f2_pool']:.3f} overruns/block** vs equal-split rigorous ({fal['rigorous']['f2_pool']:.3f}, {wm['f2_rig_ratio']:.1f} times worse), home-desk direct ({fal['direct']['f2_pool']:.3f}), and double-counted over-correction ({fal['over_all']['f2_pool']:.3f}).
   - **F3 (4-Cell Forward/Backward x Regular/Swap Handover Overrun RMSE across {ps['roster_handover_rows']:,} handovers):** Validated desk-specific asymmetric interaction logit achieves **{fal['golden']['f3_pp']:.3f} pp** vs shift-length OLS rigorous ({fal['rigorous']['f3_pp']:.3f} pp, {wm['f3_rig_ratio']:.1f} times worse), static 2026 direct ({fal['direct']['f3_pp']:.3f} pp), and worst-case over-correction ({fal['over_all']['f3_pp']:.3f} pp).
   - **Composite Falsification Index & Forcing:** Validated composite = **{fal['golden']['composite']:.2f} times** vs rigorous ({fal['rigorous']['composite']:.2f} times), direct ({fal['direct']['composite']:.2f} times), cutoff ({fal['cutoff']['composite']:.2f} times), and over-correction ({fal['over_all']['composite']:.2f} times). All {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% stream perturbations preserve the exact seven-desk intervention classification.

## Step-by-Step

### Independent step 1: Steady Single-Desk SCADA Burst-Queue Deconvolution and Right-Censored 12.0 s Tail Reconstruction
1. Conform `scada_alarm_acknowledgements_2026.csv` ({ps['scada_alarm_rows']:,} rows, mapping {ps['s1_legacy_rows']:,} Q1 legacy `VL-` codes via `desk_code_crosswalk.csv` and normalizing `DD/MM/YYYY` and `YYYY-MM-DD` dates), parse all {ps['gateway_ping_rows']:,} pings in `scada_gateway_diagnostics_2026.json` (converting {ps['ms_converted_pings']} Q1 `GW-REG-EAST` `ms` readings by `/ {wm['ms_divisor']:,}`), apply the Week {ps['geel_switch_week']} Geelong cutover from `GW-REG-EAST` to `GW-METRO-1` in `console_topology_amalgamations_2026.xlsx`, retain `plan_status = APPROVED` rows in `timetable_2027_roster_plan.xlsx` (excluding {ps['draft_timetable_excluded']} `DRAFT_REV1` rows), and exclude non-signalling distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).
2. Fit each gateway's convex M/M/1 queueing latency curve `tau(g, rho)` on `scada_gateway_diagnostics_2026.json` (`GW-METRO-1`: `a = {gw0[0]:.3f} s`, `b = {gw0[1]:.3f} s`, `c = {gw0[2]:.3f}`; `GW-REG-WEST`: `a = {gw1[0]:.3f} s`, `b = {gw1[1]:.3f} s`, `c = {gw1[2]:.3f}`), then subtract `tau_hat` from recorded timestamps rather than using raw times (`F1 = {fal['direct']['f1_s']:.3f} s`) or flat mean-ping subtraction (`F1 = {fal['rigorous']['f1_s']:.3f} s`, which inflates MEL-EAST to {rt['rigorous']['members']['MEL-EAST']:.2f} and MEL-WEST to {rt['rigorous']['members']['MEL-WEST']:.2f}).
3. Evaluate unclipped desks directly on `rec_ack - tau_hat > {wm['sla_sec']:.1f} s` and fit right-censored log-normal MLE on `GW-REG-WEST` where `AUTO_SUPPRESS` clips at `{wm['suppress_cap_sec']:.1f} - tau_hat` (rejecting both unadjusted 0.00 overruns and naively counting every `AUTO_SUPPRESS` record as > {wm['sla_sec']:.1f} s), recovering BEND-LIN `mu = {s1p['desks']['BEND-LIN']['mu']:.3f}`, `sigma = {s1p['desks']['BEND-LIN']['sig']:.3f}`, `P(> 15 s) = {wm['bendigo_p15_pct']:.2f}%`, validated against {ps['atp_trigger_rows']} onboard triggers in `locomotive_atp_triggers_2026.csv` (`F1 = {fal['golden']['f1_s']:.3f} s`).
4. Result: Steady single-desk 2027 human overrun rates (`C1`) are **BEND-LIN {fig['c1_bendigo_single_desk_rate']:.2f}** (band {fig['c1_band'][0]:.2f} to {fig['c1_band'][1]:.2f}), MEL-EAST {rmap['MEL-EAST']['steady_single_desk_rate']:.2f}, MEL-WEST {rmap['MEL-WEST']['steady_single_desk_rate']:.2f}, GEEL-COR {rmap['GEEL-COR']['steady_single_desk_rate']:.2f}, GIPP-REG {rmap['GIPP-REG']['steady_single_desk_rate']:.2f}, BALL-COR {rmap['BALL-COR']['steady_single_desk_rate']:.2f}, and ALBU-FRT {rmap['ALBU-FRT']['steady_single_desk_rate']:.2f} overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Independent step 2: Varying-Pairing Amalgamated Night-Console Joint Cognitive-Load Inversion
1. Join all {ps['night_amalg_blocks']} combined wing-console overnight shift blocks in `night_console_amalgamation_log_2026.csv` to the varying 2-desk and 3-desk pairing templates and train counts in `console_topology_amalgamations_2026.xlsx`, and load the {wm['weeks_per_year']} approved 2027 paired night blocks from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit the joint cognitive-load Poisson MLE `mu_pool = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10` across all {ps['night_amalg_blocks']} varying-pairing blocks, recovering super-additive overload `kappa = {s2p['kappa_hat']:.4f}` and desk marginal intensities led by BALL-COR (`lambda = {wm['ball_lam_per10']:.3f}`), verified on 3-desk and Ballarat templates (`F2 = {fal['golden']['f2_pool']:.3f} overruns/block` vs equal `1 / k` split `F2 = {fal['rigorous']['f2_pool']:.3f}` and home-desk direct `F2 = {fal['direct']['f2_pool']:.3f}`).
3. Project each desk's marginal night-console burden over its {wm['weeks_per_year']} approved 2027 paired blocks, rejecting equal `1 / k` splitting (which lowers BALL-COR `C2` to {rt['S2_lost']['c2']:.2f}) and proportional train-count allocation.
4. Result: Amalgamated night-console 2027 human overrun rates (`C2`) are **BALL-COR {fig['c2_ballarat_night_amalg_rate']:.2f}** (band {fig['c2_band'][0]:.2f} to {fig['c2_band'][1]:.2f}), GEEL-COR {rmap['GEEL-COR']['night_amalgamation_rate']:.2f}, BEND-LIN {rmap['BEND-LIN']['night_amalgamation_rate']:.2f}, ALBU-FRT {rmap['ALBU-FRT']['night_amalgamation_rate']:.2f}, GIPP-REG {rmap['GIPP-REG']['night_amalgamation_rate']:.2f}, MEL-EAST {rmap['MEL-EAST']['night_amalgamation_rate']:.2f}, and MEL-WEST {rmap['MEL-WEST']['night_amalgamation_rate']:.2f} overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Independent step 3: Asymmetric Backward Circadian Rotation and Cross-Desk Swap Handover Hazard
1. Conform `roster_shift_chains_2026.csv` ({ps['roster_handover_rows']:,} operator transitions, resolving {ps['s3_legacy_rows']:,} Q1 legacy `VL-` codes via `desk_code_crosswalk.csv` and normalizing date strings), and extract each desk's 2027 forward/backward rotation and regular/swap cover shares from `timetable_2027_roster_plan.xlsx` (`plan_status = APPROVED`).
2. Fit desk-specific logistic models over `is_backward`, `is_swap`, `is_backward * is_swap`, and `shift_length_hr - 8.0` (GIPP-REG coefficients: intercept `{gipp_b[0]:.3f}`, backward `{gipp_b[1]:.3f}`, swap `{gipp_b[2]:.3f}`, interaction `{gipp_b[3]:.3f}`), verified on the four-cell rotation-by-swap matrix (`F3 = {fal['golden']['f3_pp']:.3f} pp` vs static shift-length OLS `F3 = {fal['rigorous']['f3_pp']:.3f} pp` and 2026 static direct `F3 = {fal['direct']['f3_pp']:.3f} pp`).
3. Weight each desk's fitted four-cell handover hazard probabilities by its approved 2027 timetable rotation and cross-desk swap shares, rejecting static 2026 shift-length regression (which drops GIPP-REG `C3` to {rt['S3_lost']['c3']:.2f}) and additive backward-only main effects.
4. Result: Post-handover circadian-rotation 2027 human overrun rates (`C3`) are **GIPP-REG {fig['c3_gippsland_rotation_rate']:.2f}** (band {fig['c3_band'][0]:.2f} to {fig['c3_band'][1]:.2f}), BEND-LIN {rmap['BEND-LIN']['handover_rotation_rate']:.2f}, BALL-COR {rmap['BALL-COR']['handover_rotation_rate']:.2f}, GEEL-COR {rmap['GEEL-COR']['handover_rotation_rate']:.2f}, MEL-EAST {rmap['MEL-EAST']['handover_rotation_rate']:.2f}, MEL-WEST {rmap['MEL-WEST']['handover_rotation_rate']:.2f}, and ALBU-FRT {rmap['ALBU-FRT']['handover_rotation_rate']:.2f} overruns per 1,000 active dispatch hours (reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx`).

### Combine
1. Sum the three mutually exclusive physical operating windows (`C1 + C2 + C3`) from Independent step 1, Independent step 2, and Independent step 3 for each desk and multiply by approved 2027 active dispatch hours ({ps['total_2027_hours_k']:.2f} thousand total hours) to obtain **Full-Network Hours-Weighted Rate {fig['network_overrun_rate']:.2f} / 1,000 hrs**, **{fig['total_network_annual_overruns']:.1f} total annual overruns**, and Console Split group mean **{fig['split_group_mean_rate']:.2f} / 1,000 hrs** (**{fig['split_group_annual_overruns']:.1f} overruns**).
2. Applying the VRSN-14 thresholds ({wm['tier_stagger_min']:.1f} and {wm['tier_split_min']:.1f}) places BEND-LIN ({rmap['BEND-LIN']['total_overrun_rate_2027']:.2f}), BALL-COR ({rmap['BALL-COR']['total_overrun_rate_2027']:.2f}), and GIPP-REG ({rmap['GIPP-REG']['total_overrun_rate_2027']:.2f}) in Console Split & Roster Redesign, MEL-EAST ({rmap['MEL-EAST']['total_overrun_rate_2027']:.2f}), GEEL-COR ({rmap['GEEL-COR']['total_overrun_rate_2027']:.2f}), and MEL-WEST ({rmap['MEL-WEST']['total_overrun_rate_2027']:.2f}) in Targeted Roster Stagger, and ALBU-FRT ({rmap['ALBU-FRT']['total_overrun_rate_2027']:.2f}) in Routine Monitoring, with a minimum boundary clearance of {wm['min_boundary_margin']:.2f} overruns per 1,000 active hours.
3. Dropping Independent step 1 alone drops BEND-LIN to {rt['S1_lost']['members']['BEND-LIN']:.2f} (Routine) while inflating metropolitan desks above {wm['tier_split_min']:.1f}; dropping Independent step 2 alone drops BALL-COR to {rt['S2_lost']['members']['BALL-COR']:.2f} (Targeted Roster Stagger); dropping Independent step 3 alone drops GIPP-REG to {rt['S3_lost']['members']['GIPP-REG']:.2f} (Routine). Every desk keeps its exact tier across all {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% perturbations.

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. **Log-logistic right-censored tail on `GW-REG-WEST` (`V06_s1_loglog_tail`):** Keeps the exact seven-desk classification with BEND-LIN `C1 = {v_ll['c1']:.2f}` / 1,000 hrs and full-network rate {v_ll['network_rate']:.2f} / 1,000 hrs ({v_ll['total_overruns']:.1f} overruns).
2. **ATP-anchored empirical Bayes tail blend (`V08_s1_atp_blend`):** Keeps the exact seven-desk classification with BEND-LIN `C1 = {v_atp['c1']:.2f}` / 1,000 hrs and full-network rate {v_atp['network_rate']:.2f} / 1,000 hrs ({v_atp['total_overruns']:.1f} overruns).
3. **Negative-binomial overdispersed night-console MLE (`V09_s2_negbin`):** Keeps the exact seven-desk classification with BALL-COR `C2 = {v_nb['c2']:.2f}` / 1,000 hrs and full-network rate {v_nb['network_rate']:.2f} / 1,000 hrs ({v_nb['total_overruns']:.1f} overruns).
4. **Cooperative Shapley night-console overload attribution (`V14_s2_shapley`):** Keeps the exact seven-desk classification with BALL-COR `C2 = {v_shap['c2']:.2f}` / 1,000 hrs and full-network rate {v_shap['network_rate']:.2f} / 1,000 hrs ({v_shap['total_overruns']:.1f} overruns).
5. **Complementary log-log four-cell handover GLM (`V17_s3_cloglog`):** Keeps the exact seven-desk classification with GIPP-REG `C3 = {v_cll['c3']:.2f}` / 1,000 hrs and full-network rate {v_cll['network_rate']:.2f} / 1,000 hrs ({v_cll['total_overruns']:.1f} overruns).
6. **Joint robust cross-specification (`V24_joint_b`, power-law queue + Shapley night + additive logit):** Keeps the exact seven-desk classification with full-network rate {v_joint['network_rate']:.2f} / 1,000 hrs ({v_joint['total_overruns']:.1f} overruns) and Console Split mean {v_joint['split_mean']:.2f} / 1,000 hrs.

Tempting wrong approaches:
1. **Standard flat-ping subtraction, equal `1 / k` night splitting, and shift-length OLS (`rigorous` route):** Produces a full-network rate of {rt['rigorous']['network_rate']:.2f} / 1,000 hrs ({rt['rigorous']['total_overruns']:.1f} overruns) and misclassifies six of seven desks by pushing MEL-EAST ({rt['rigorous']['members']['MEL-EAST']:.2f}), MEL-WEST ({rt['rigorous']['members']['MEL-WEST']:.2f}), and GEEL-COR ({rt['rigorous']['members']['GEEL-COR']:.2f}) into Console Split while dropping BEND-LIN ({rt['rigorous']['members']['BEND-LIN']:.2f}), BALL-COR ({rt['rigorous']['members']['BALL-COR']:.2f}), and GIPP-REG ({rt['rigorous']['members']['GIPP-REG']:.2f}) below {wm['tier_split_min']:.1f}; ruled out by the 2026 native-unit data checks (`F1 = {fal['rigorous']['f1_s']:.3f} s` vs `{fal['golden']['f1_s']:.3f} s`, `F2 = {fal['rigorous']['f2_pool']:.3f}` vs `{fal['golden']['f2_pool']:.3f}`, `F3 = {fal['rigorous']['f3_pp']:.3f} pp` vs `{fal['golden']['f3_pp']:.3f} pp`, composite `{fal['rigorous']['composite']:.2f} times` worse).
2. **Direct face-value SCADA timestamps, home-desk night attribution, and static 2026 handover rates (`direct` route):** Produces a full-network rate of {rt['direct']['network_rate']:.2f} / 1,000 hrs ({rt['direct']['total_overruns']:.1f} overruns) and misclassifies six of seven desks by placing MEL-EAST ({rt['direct']['members']['MEL-EAST']:.2f}), MEL-WEST ({rt['direct']['members']['MEL-WEST']:.2f}), and GEEL-COR ({rt['direct']['members']['GEEL-COR']:.2f}) in Console Split while dropping BEND-LIN ({rt['direct']['members']['BEND-LIN']:.2f}), BALL-COR ({rt['direct']['members']['BALL-COR']:.2f}), and GIPP-REG ({rt['direct']['members']['GIPP-REG']:.2f}) below {wm['tier_split_min']:.1f}; ruled out by the onboard ATP and 2026 operational data checks (`F1 = {fal['direct']['f1_s']:.3f} s`, `F2 = {fal['direct']['f2_pool']:.3f}`, `F3 = {fal['direct']['f3_pp']:.3f} pp`, composite `{fal['direct']['composite']:.2f} times` worse).
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
