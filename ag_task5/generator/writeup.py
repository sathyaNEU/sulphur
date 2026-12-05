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

## Critical Components

1. **Bendigo Line Steady Single-Desk Human Overrun Rate (C1):** **{fig['c1_bendigo_single_desk_rate']:.2f} overruns per 1,000 active dispatch hours** (honest band {fig['c1_band'][0]:.2f} to {fig['c1_band'][1]:.2f}), reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx` (`Executive_Summary`, `Desk_Attribution_2027`, and `S1_SCADA_Deconvolution`). Dropping convex gateway queue deconvolution and right-censored 12.0 s tail reconstruction alone collapses C1 to {rt['S1_lost']['c1']:.2f} (pushing BEND-LIN from Console Split at {rmap['BEND-LIN']['total_overrun_rate_2027']:.2f} down to Routine at {rt['S1_lost']['members']['BEND-LIN']:.2f} while inflating MEL-EAST, MEL-WEST, and GEEL-COR above {wm['tier_split_min']:.1f}).
2. **Ballarat Corridor Amalgamated Night-Console Overrun Rate (C2):** **{fig['c2_ballarat_night_amalg_rate']:.2f} overruns per 1,000 active dispatch hours** (honest band {fig['c2_band'][0]:.2f} to {fig['c2_band'][1]:.2f}), reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx` (`Executive_Summary`, `Desk_Attribution_2027`, and `S2_Night_Amalgamation`). Dropping varying-pairing joint cognitive-load inversion alone lowers C2 to {rt['S2_lost']['c2']:.2f} and drops BALL-COR from Console Split ({rmap['BALL-COR']['total_overrun_rate_2027']:.2f}) into Targeted Roster Stagger ({rt['S2_lost']['members']['BALL-COR']:.2f}).
3. **Gippsland Regional Post-Handover & Circadian-Rotation Overrun Rate (C3):** **{fig['c3_gippsland_rotation_rate']:.2f} overruns per 1,000 active dispatch hours** (honest band {fig['c3_band'][0]:.2f} to {fig['c3_band'][1]:.2f}), reported in `tasman_control_fatigue_summary_2027.csv` and `tasman_control_fatigue_reconciliation_2027.xlsx` (`Executive_Summary`, `Desk_Attribution_2027`, and `S3_Handover_Rotation`). Dropping asymmetric backward-rotation and cross-desk swap hazard modeling alone drops C3 to {rt['S3_lost']['c3']:.2f} and drops GIPP-REG from Console Split ({rmap['GIPP-REG']['total_overrun_rate_2027']:.2f}) down to Routine Monitoring ({rt['S3_lost']['members']['GIPP-REG']:.2f}).

## Step-by-Step

### Step 1: Six-Table Victorian Control-Room Data Conformance (R1)
1. **Legacy Desk Crosswalk, Date Normalization & Approved Timetable Filtering:** Map legacy V/Line Q1 codes (`VL-E1` through `VL-AF`) to canonical seven-desk identifiers via `desk_code_crosswalk.csv` across {ps['s1_legacy_rows']:,} Q1 steady SCADA rows (`scada_alarm_acknowledgements_2026.csv`, {ps['scada_alarm_rows']:,} total rows) and {ps['s3_legacy_rows']:,} Q1 shift-handover rows (`roster_shift_chains_2026.csv`, {ps['roster_handover_rows']:,} total rows). Normalize Australian `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings uniformly, and retain strictly `plan_status = APPROVED` rows in `timetable_2027_roster_plan.xlsx` (excluding {ps['draft_timetable_excluded']} superseded `DRAFT_REV1` rows).
2. **Gateway Diagnostics Unit Harmonization, Dated Topology & Distractor Exclusion:** Parse all {ps['gateway_ping_rows']:,} weekly burst-load pings in `scada_gateway_diagnostics_2026.json`, converting {ps['ms_converted_pings']} Q1 `GW-REG-EAST` `ms` readings to seconds (`/ {wm['ms_divisor']:,}`). Apply the dated Week {ps['geel_switch_week']} Geelong gateway cutover (`GW-REG-EAST` to `GW-METRO-1`) and join all {ps['night_amalg_blocks']} night blocks between `night_console_amalgamation_log_2026.csv` and `console_topology_amalgamations_2026.xlsx`. Load all {ps['atp_trigger_rows']} independent onboard triggers from `locomotive_atp_triggers_2026.csv`, and exclude non-signalling operational distractors (`station_retail_leases_2026.csv`, `regional_diesel_depot_stock_2026.xlsx`, `passenger_kiosk_feedback_2026.pdf`).

### Step 2: SCADA Gateway Burst-Queue Deconvolution & Right-Censored Tail MLE (R2 / S1 -> C1)
1. **Why Raw Timestamps, Flat Ping Subtraction, and Auto-Suppress Count Shortcuts Fail:** `GW-METRO-1` exhibits severe convex queueing latency under high burst loads (`a = {gw0[0]:.3f} s`, `b = {gw0[1]:.3f} s`, `c = {gw0[2]:.3f}`), causing raw SCADA alarms and flat mean-ping subtraction (`F1 = {fal['rigorous']['f1_s']:.3f} s`) to falsely blame metropolitan signallers (inflating MEL-EAST to {rt['rigorous']['members']['MEL-EAST']:.2f} and MEL-WEST to {rt['rigorous']['members']['MEL-WEST']:.2f}). Simultaneously, `GW-REG-WEST` (`a = {gw1[0]:.3f} s`, `b = {gw1[1]:.3f} s`, `c = {gw1[2]:.3f}`) clips `AUTO_SUPPRESS` records at {wm['suppress_cap_sec']:.1f} s, dropping unadjusted BEND-LIN steady overruns to 0.00 (`BEND-LIN` total {rt['S1_lost']['members']['BEND-LIN']:.2f}), whereas naively counting every `AUTO_SUPPRESS` record as > {wm['sla_sec']:.1f} s overstates BEND-LIN (`{rt['ofs_S1']['members']['BEND-LIN']:.2f}`) by ignoring the 12.0 s to 15.0 s non-breach tail.
2. **Blind Queue Deconvolution & Censored Tail Reconstruction:** Subtract each gateway's fitted M/M/1 delay `tau(g, rho)` using the dated Week {ps['geel_switch_week']} topology table, evaluate unclipped desks directly on `rec_ack - tau_hat > {wm['sla_sec']:.1f} s`, and fit right-censored log-normal MLE on `GW-REG-WEST` (`AUTO_SUPPRESS` right-censored at `{wm['suppress_cap_sec']:.1f} - tau_hat`), recovering BEND-LIN `mu = {s1p['desks']['BEND-LIN']['mu']:.3f}`, `sigma = {s1p['desks']['BEND-LIN']['sig']:.3f}`, `P(> 15 s) = {wm['bendigo_p15_pct']:.2f}%` and **C1 = {fig['c1_bendigo_single_desk_rate']:.2f} overruns per 1,000 active hours** (`F1 = {fal['golden']['f1_s']:.3f} s`).

### Step 3: Varying-Pairing Amalgamated Night-Console Joint Load Inversion (R3 / S2 -> C2)
1. **Why Equal Splitting and Proportional Train-Count Allocation Fail:** Overnight alarm counts in `night_console_amalgamation_log_2026.csv` are recorded at the combined 2-desk or 3-desk wing-console level across {ps['night_amalg_blocks']} shifts. Splitting shared console totals equally (`1 / k`, `F2 = {fal['rigorous']['f2_pool']:.3f}`) or proportionally by raw train count (`F2` and `BALL-COR = {rt['ofs_S2']['members']['BALL-COR']:.2f}`) washes out Ballarat's elevated freight-switching marginal intensity and ignores super-additive joint console overload, falsely dropping BALL-COR below {wm['tier_split_min']:.1f}.
2. **Blind Joint Cognitive-Load Poisson MLE & 2027 Pairing Projection:** Exploit the varying 2-desk and 3-desk pairing templates in `console_topology_amalgamations_2026.xlsx` to fit Poisson MLE `mu_pool = (sum lambda_d * m_d) * (1 + kappa * sum m_d) / 10`, recovering `kappa = {s2p['kappa_hat']:.4f}` and desk marginal intensities led by BALL-COR (`lambda = {wm['ball_lam_per10']:.3f}`) (`F2 = {fal['golden']['f2_pool']:.3f} overruns/block`). Evaluating each desk's marginal burden across its {wm['weeks_per_year']} approved 2027 paired night blocks yields **C2 = {fig['c2_ballarat_night_amalg_rate']:.2f} overruns per 1,000 active hours** on BALL-COR.

### Step 4: Asymmetric Backward Circadian Rotation & Cross-Desk Swap Hazard (R4 / S3 -> C3)
1. **Why Static Shift-Length Averages and Backward-Only Main Effects Fail:** In `roster_shift_chains_2026.csv` ({ps['roster_handover_rows']:,} operator transitions), backward circadian shifts (`NIGHT_2200 -> AFTERNOON_1400 -> DAY_0600 -> NIGHT_2200`) combined with `CROSS_DESK_SWAP` relief generate a nonlinear jump in handover overruns. Projecting 2026 static shift-length regression (`F3 = {fal['rigorous']['f3_pp']:.3f} pp`, GIPP-REG {rt['S3_lost']['members']['GIPP-REG']:.2f}) or additive backward-only main effects (GIPP-REG {rt['ofs_S3']['members']['GIPP-REG']:.2f}) misses the 2027 Gippsland timetable's surge in backward rotations and swap cover.
2. **Blind 4-Cell Interaction Logit & 2027 Roster Weighting:** Fit desk-specific logistic models across `is_backward`, `is_swap`, `is_backward * is_swap`, and `shift_length_hr - 8.0` (GIPP-REG coefficients: intercept `{gipp_b[0]:.3f}`, backward `{gipp_b[1]:.3f}`, swap `{gipp_b[2]:.3f}`, interaction `{gipp_b[3]:.3f}`; `F3 = {fal['golden']['f3_pp']:.3f} pp`). Weighting the four transition cells by each desk's approved 2027 timetable shares yields **C3 = {fig['c3_gippsland_rotation_rate']:.2f} overruns per 1,000 active hours** on GIPP-REG.

### Step 5: Network Synthesis, Sensitivity Envelope, and Why No Rival Call Survives (R5-R8)
Summing all three mutually exclusive physical windows (`C1 + C2 + C3`) produces **Network Hours-Weighted Rate {fig['network_overrun_rate']:.2f} / 1,000 hrs** and **{fig['total_network_annual_overruns']:.1f} annual overruns**, classifying BEND-LIN ({rmap['BEND-LIN']['total_overrun_rate_2027']:.2f}), BALL-COR ({rmap['BALL-COR']['total_overrun_rate_2027']:.2f}), and GIPP-REG ({rmap['GIPP-REG']['total_overrun_rate_2027']:.2f}) into Console Split & Roster Redesign (mean **{fig['split_group_mean_rate']:.2f}**, **{fig['split_group_annual_overruns']:.1f} overruns**), MEL-EAST ({rmap['MEL-EAST']['total_overrun_rate_2027']:.2f}), GEEL-COR ({rmap['GEEL-COR']['total_overrun_rate_2027']:.2f}), and MEL-WEST ({rmap['MEL-WEST']['total_overrun_rate_2027']:.2f}) into Targeted Roster Stagger, and ALBU-FRT ({rmap['ALBU-FRT']['total_overrun_rate_2027']:.2f}) into Routine Monitoring. Every desk clears its nearest tier threshold ({wm['tier_stagger_min']:.1f} or {wm['tier_split_min']:.1f}) by at least {wm['min_boundary_margin']:.2f} overruns per 1,000 active hours, all {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% stream perturbations preserve the exact seven-desk classification, and every shortcut or over-correction fails 2026 native-unit falsification F1 to F3 by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
