"""Emit ag_task6/submission.md strictly from figures.json (H2 headings, space before units, zero em/en dashes)."""


def write(path, fig):
    emap = {r["estate_id"]: r for r in fig["estate_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]
    wm = fig["writeup_metrics"]

    def _fmt_grp(ids):
        return ", ".join(
            f"{e} (SGD {emap[e]['net_utility_savings_sgd_m']:.2f} M, band {emap[e]['band_low_sgd_m']:.2f} to "
            f"{emap[e]['band_high_sgd_m']:.2f} M)"
            for e in ids
        )

    exp_str = _fmt_grp(fig["tier_groups"]["expansion"])
    pil_str = _fmt_grp(fig["tier_groups"]["pilot"])
    hld_str = _fmt_grp(fig["tier_groups"]["hold"])

    tbl_lines = [
        "| Estate ID | Industrial Park Estate | 2027 Tenants | Commodity Savings C1 (SGD M) | Bypass Penalty C2 (SGD M) | Peak Demand C3 (SGD M) | 2027 Net Utility Savings (SGD M) | Honest Band (SGD M) | Rollout Decision |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in fig["estate_rows"]:
        tbl_lines.append(
            f"| {r['estate_id']} | {r['estate_name']} | {r['tenants_2027']} | "
            f"{r['commodity_savings_sgd_m']:.2f} | {r['bypass_penalty_sgd_m']:.2f} | "
            f"{r['peak_demand_savings_sgd_m']:.2f} | {r['net_utility_savings_sgd_m']:.2f} | "
            f"{r['band_low_sgd_m']:.2f} to {r['band_high_sgd_m']:.2f} | {r['rollout_decision']} |"
        )
    est_table = "\n".join(tbl_lines)

    bp = s2p["bp"]
    txt = f"""## Final Recommendation

For the 2027 Smart Chilled-Water and Pressure Management Program investment review under Circular SIPA-2027-03 (as of {fig['as_of']}), the Straits Industrial Park Authority projects **Full Portfolio 2027 Annual Net Utility Savings of SGD {fig['portfolio_net_savings_m']:.2f} M** (honest estimation band SGD {fig['portfolio_band'][0]:.2f} M to {fig['portfolio_band'][1]:.2f} M) across all {wm['total_estates']} Singapore industrial estates ({ps['total_tenants_2027']} active gazetted 2027 industrial tenants) under Singapore's published 2027 industrial utility tariff schedule. The three Full Estate Expansion estates deliver **SGD {fig['expansion_cohort_savings_m']:.2f} M** in combined annual net utility savings (band SGD {fig['expansion_band'][0]:.2f} M to {fig['expansion_band'][1]:.2f} M), while the three Targeted Sub-Loop Pilot estates deliver **SGD {fig['pilot_cohort_savings_m']:.2f} M** (band SGD {fig['pilot_band'][0]:.2f} M to {fig['pilot_band'][1]:.2f} M).

Assigned 2027 industrial estate rollout decisions under Circular SIPA-2027-03:

- **Full Estate Expansion (>= SGD {wm['tier_exp_min']:.2f} M/yr, {wm['expansion_count']} estates):** {exp_str}.
- **Targeted Sub-Loop Pilot (SGD {wm['tier_pilot_min']:.2f} M to < {wm['tier_exp_min']:.2f} M/yr, {wm['pilot_count']} estates):** {pil_str}.
- **Hold at Current Tariff (< SGD {wm['tier_pilot_min']:.2f} M/yr, {wm['hold_count']} estate):** {hld_str}.

This filing explicitly rejects three shortcut appraisals that misclassify five to seven estates and fail native-unit 2026 falsification checks (F1 to F3) by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times:

1. **Direct face-value / as-treated OLS appraisal (portfolio net savings SGD {rt['direct']['portfolio_total']:.2f} M):** Running as-treated DiD OLS on voluntary valve installation, omitting central chiller bypass COP penalties, and pricing gross chiller substation peak reductions without tenant backup-DX subbills falsely expands WOODL-IND (SGD {rt['direct']['members']['WOODL-IND']:.2f} M), CHANG-BIZ (SGD {rt['direct']['members']['CHANG-BIZ']:.2f} M), and PUNG-DIG (SGD {rt['direct']['members']['PUNG-DIG']:.2f} M) while demoting JURONG-W (SGD {rt['direct']['members']['JURONG-W']:.2f} M), TUAS-STH (SGD {rt['direct']['members']['TUAS-STH']:.2f} M), and TAMP-WAF (SGD {rt['direct']['members']['TAMP-WAF']:.2f} M) to Pilot.
2. **Rigorous standard / pooled appraisal (portfolio net savings SGD {rt['rigorous']['portfolio_total']:.2f} M):** Using unscaled priority-queue ITT, subtracting a flat pooled plant loss factor, and applying a pooled average backup-DX rebound across all estates drops JURONG-W (SGD {rt['rigorous']['members']['JURONG-W']:.2f} M), PUNG-DIG (SGD {rt['rigorous']['members']['PUNG-DIG']:.2f} M), and TAMP-WAF (SGD {rt['rigorous']['members']['TAMP-WAF']:.2f} M) into Hold and demotes TUAS-STH (SGD {rt['rigorous']['members']['TUAS-STH']:.2f} M) to Pilot.
3. **Generous / uniform over-correction route (generous portfolio SGD {rt['generous']['portfolio_total']:.2f} M; over-all portfolio SGD {rt['over_all']['portfolio_total']:.2f} M):** Scaling every estate by the lowest estate compliance (50.0%, Changi Business) and ignoring bypass penalties and backup-DX rebound pushes every estate above SGD {wm['tier_pilot_min']:.2f} M and inflates Pilot estates above SGD {wm['tier_exp_min']:.2f} M, while applying worst-case bypass and backup-DX penalties uniformly drops all Expansion estates below SGD {wm['tier_exp_min']:.2f} M.

## Supplementary Questions

1. **Estate-Level 2027 Annual Net Utility Savings, Three-Stream Reconciliation, Uncertainty Ranges, and Rollout Decisions:** What is each Singapore estate's causal chilled-water commodity savings (`C1`), full-deployment bypass plant electricity penalty (`C2`), aligned net coincident-peak demand savings (`C3`), net annual utility savings (`C1 - C2 + C3`), uncertainty range, and rollout tier?

{est_table}

2. **Expansion, Pilot, and Portfolio 2027 Net Utility Savings Totals:** What are the combined annual net utility savings for the Full Estate Expansion group, Targeted Sub-Loop Pilot group, and full seven-estate portfolio?
   - **Full Estate Expansion Group Net Savings (TAMP-WAF, JURONG-W, TUAS-STH):** SGD {fig['expansion_cohort_savings_m']:.2f} M/yr (honest band SGD {fig['expansion_band'][0]:.2f} M to {fig['expansion_band'][1]:.2f} M).
   - **Targeted Sub-Loop Pilot Group Net Savings (CHANG-BIZ, PUNG-DIG, WOODL-IND):** SGD {fig['pilot_cohort_savings_m']:.2f} M/yr (honest band SGD {fig['pilot_band'][0]:.2f} M to {fig['pilot_band'][1]:.2f} M).
   - **Full Portfolio 2027 Annual Net Utility Savings (All {wm['total_estates']} Estates):** SGD {fig['portfolio_net_savings_m']:.2f} M/yr (honest band SGD {fig['portfolio_band'][0]:.2f} M to {fig['portfolio_band'][1]:.2f} M).

3. **Native-Unit 2026 Falsification Diagnostics and Cross-Specification Stability:** How do the validated causal, hydraulic, and subbill-aligned models perform on split-half priority-queue ITT (F1), elevated-pressure plant specific power (F2), and staggered 14-day backup-DX subbill prediction (F3) compared with rival routes, and does the seven-estate rollout call hold across estimation variants and +/-{wm['perturbation_pct']}% component perturbations?
   - **F1 (Split-Half Reduced-Form Priority-Queue ITT RMSE across {ps['lottery_tenants']} active tenants):** Validated estate-specific 2SLS Wald IV achieves **{fal['golden']['f1_pp']:.3f} pp** vs unscaled ITT rigorous ({fal['rigorous']['f1_pp']:.3f} pp, {wm['f1_rig_ratio']:.1f} times worse), as-treated OLS direct ({fal['direct']['f1_pp']:.3f} pp), and over-correction ({fal['over_all']['f1_pp']:.3f} pp).
   - **F2 (Elevated-Pressure `dp >= {wm['dp_hi_cut']:.1f} bar` Central Plant Specific Power RMSE in centi-kWh/RT-hr across {ps['plant_dispatch_rows']:,} plant-days):** Validated bypass-valve cracking and chiller COP model achieves **{fal['golden']['f2_cop']:.3f}** vs flat-loss rigorous ({fal['rigorous']['f2_cop']:.3f}, {wm['f2_rig_ratio']:.1f} times worse), zero-bypass direct ({fal['direct']['f2_cop']:.3f}), and worst-case over-correction ({fal['over_all']['f2_cop']:.3f}).
   - **F3 (Exact {wm['cycle_days']}-Day Cycle Backup-DX Electric Subbill RMSE across {ps['subbill_rows']} billing cycles):** Validated exact date-aligned peak rebound model achieves **{fal['golden']['f3_kwh']:.1f} kWh/cycle** vs pooled-DX rigorous ({fal['rigorous']['f3_kwh']:.1f} kWh/cycle, {wm['f3_rig_ratio']:.1f} times worse), zero-DX direct ({fal['direct']['f3_kwh']:.1f} kWh/cycle), and uniform worst-case rebound over-correction ({fal['over_all']['f3_kwh']:.1f} kWh/cycle).
   - **Composite Falsification Index & Forcing:** Validated composite = **{fal['golden']['composite']:.2f} times** vs rigorous ({fal['rigorous']['composite']:.2f} times), direct ({fal['direct']['composite']:.2f} times), cutoff ({fal['cutoff']['composite']:.2f} times), and over-correction ({fal['over_all']['composite']:.2f} times). Every estate's honest band clears its nearest decision hurdle without straddling SGD {wm['tier_pilot_min']:.2f} M or SGD {wm['tier_exp_min']:.2f} M, and all {wm['variant_count']} blind cross-specification variants plus all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% stream perturbations preserve the exact seven-estate rollout decision set.

## Critical Components

1. **Jurong West Causal 2027 Chilled-Water Commodity Savings (C1):** **SGD {fig['c1_jurong_commodity_m']:.2f} M/yr** (honest band SGD {fig['c1_band'][0]:.2f} M to {fig['c1_band'][1]:.2f} M), reported in `sipa_district_cooling_evaluation_2027.pptx` and `sipa_cooling_valuation_model_2027.xlsx` (`Executive_Summary`, `Estate_Valuation_2027`, and `S1_Lottery_2SLS_IV`). Dropping estate-specific 2SLS Wald IV alone collapses C1 to SGD {rt['S1_lost']['c1']:.2f} M and drops JURONG-W from Full Expansion (SGD {emap['JURONG-W']['net_utility_savings_sgd_m']:.2f} M) into Targeted Pilot (SGD {rt['S1_lost']['members']['JURONG-W']:.2f} M).
2. **Woodlands plus Changi minus Tuas South Bypass Plant Energy Penalty Spread (C2):** **SGD {fig['c2_highpress_bypass_m']:.2f} M/yr** (honest band SGD {fig['c2_band'][0]:.2f} M to {fig['c2_band'][1]:.2f} M), reported in `sipa_district_cooling_evaluation_2027.pptx` and `sipa_cooling_valuation_model_2027.xlsx` (`Executive_Summary`, `Estate_Valuation_2027`, and `S2_Bypass_COP_Replay`). Dropping nonlinear bypass-valve COP replay alone reduces C2 spread to SGD {rt['S2_lost']['c2']:.2f} M and drops TUAS-STH from Full Expansion (SGD {emap['TUAS-STH']['net_utility_savings_sgd_m']:.2f} M) into Targeted Pilot (SGD {rt['S2_lost']['members']['TUAS-STH']:.2f} M) under flat loss (or pushes WOODL-IND and CHANG-BIZ above SGD {wm['tier_exp_min']:.2f} M under zero bypass loss).
3. **Tampines Wafer Net Coincident-Peak Electricity Demand Savings (C3):** **SGD {fig['c3_tampines_peak_m']:.2f} M/yr** (honest band SGD {fig['c3_band'][0]:.2f} M to {fig['c3_band'][1]:.2f} M), reported in `sipa_district_cooling_evaluation_2027.pptx` and `sipa_cooling_valuation_model_2027.xlsx` (`Executive_Summary`, `Estate_Valuation_2027`, and `S3_Coincident_Peak`). Dropping exact date-aligned cross-meter backup-DX reconciliation alone reduces C3 to SGD {rt['S3_lost']['c3']:.2f} M and drops TAMP-WAF from Full Expansion (SGD {emap['TAMP-WAF']['net_utility_savings_sgd_m']:.2f} M) into Targeted Pilot (SGD {rt['S3_lost']['members']['TAMP-WAF']:.2f} M).

## Step-by-Step

### Step 1: Six-Table Singapore Industrial Utility Conformance (R1)
1. **Crosswalk, Calendar Dates & Gazetted Tariff Filtering:** Map pre-2026 park codes (`SG-JW1` through `SG-SA7`) to canonical identifiers via `estate_code_crosswalk.csv` across {ps['legacy_meter_rows']:,} pre-grant rows of `estate_chilled_water_meters_2025_2026.csv` ({ps['meter_rows']:,} total rows across {wm['weeks_per_year']} weeks covering all {ps['total_tenants_2027']} active tenants). Parse mixed `DD/MM/YYYY` and ISO `YYYY-MM-DD` date strings across all meter, dispatch, curtailment, inspection, and subbill records, and retain strictly `schedule_status = GAZETTED` rows in `sipa_2027_tariff_and_dr_schedule.xlsx` (excluding {ps['draft_tariff_excluded']} superseded `DRAFT_2026` rows).
2. **Field Inspection Logs, Unit Harmonization & Distractor Exclusion:** Parse all {ps['bypass_inspections']:,} relief-valve inspection records from `loop_bypass_valve_inspections_2026.txt`, join {ps['plant_dispatch_rows']:,} daily chiller-plant dispatch rows (`chiller_plant_daily_dispatch_2026.csv`) and {ps['curtailment_rows']:,} daily EMA curtailment rows (`estate_curtailment_events_2026.csv`), load {ps['lottery_tenants']} tenant grant records (`grant_lottery_enrolment_log_2026.csv`), and convert {ps['mwh_converted_rows']} `MWh` rows in `tenant_electric_subbills_2026.csv` ({ps['subbill_rows']} staggered {wm['cycle_days']}-day cycles) to `kWh` (`* {wm['kwh_per_mwh']:,}`). Exclude non-cooling distractors (`tuas_port_gate_volumes_2026.csv`, `industrial_shuttle_bus_logs_2026.xlsx`, `rooftop_solar_lease_notice_2026.pdf`).

### Step 2: Estate-Specific Two-Sided Noncompliance 2SLS Wald IV (R2 / S1 -> C1)
1. **Why As-Treated OLS, Unscaled ITT, and Pooled Compliance IV Fail:** Expanding factory tenants voluntarily self-selected into valve retrofits, biasing as-treated DiD OLS downward (`F1 = {fal['direct']['f1_pp']:.3f} pp`, JURONG-W SGD {rt['direct']['members']['JURONG-W']:.2f} M). Meanwhile, raw unscaled ITT (`F1 = {fal['rigorous']['f1_pp']:.3f} pp`) and pooled-average compliance scaling (JURONG-W SGD {rt['ofs_S1']['members']['JURONG-W']:.2f} M) miss Jurong West's sharply lower first-stage compliance ({wm['jurong_fs_pct']:.1f}%, first-stage `F = {wm['jurong_f_first']:.1f}`).
2. **Blind Pre-Post Wet-Bulb Adjusted Wald IV:** Compute tenant-level pre-post log RT-hr differences net of pre-period wet-bulb temperature elasticity, divide each estate's reduced-form ITT by its own first-stage compliance (`JURONG-W LATE = {s1p['JURONG-W']['late_log']:.4f}`, fractional reduction {wm['jurong_frac_red_pct']:.1f}%, `F1 = {fal['golden']['f1_pp']:.3f} pp`), and price full annual estate baseline chilled-water volume (reconciled 1:1 with central chiller plant output) at SGD {wm['tariff_rt_hr']:.3f} per RT-hr, yielding **C1 = SGD {fig['c1_jurong_commodity_m']:.2f} M/yr** on JURONG-W.

### Step 3: Nonlinear Bypass-Valve Cracking & Central Chiller Plant COP Replay (R3 / S2 -> C2)
1. **Why Zero-Bypass and Flat Distribution-Loss Factors Fail:** Omitting bypass recirculation (`F2 = {fal['direct']['f2_cop']:.3f}`) falsely inflates narrow-bore legacy loops WOODL-IND (SGD {rt['direct']['members']['WOODL-IND']:.2f} M) and CHANG-BIZ (SGD {rt['direct']['members']['CHANG-BIZ']:.2f} M) above SGD {wm['tier_exp_min']:.2f} M. Conversely, spreading pooled linear plant losses uniformly (`F2 = {fal['rigorous']['f2_cop']:.3f}`) unfairly penalizes wide-bore low-pressure TUAS-STH (dropping it to SGD {rt['S2_lost']['members']['TUAS-STH']:.2f} M).
2. **Blind Hydraulic Valve Curve & Plant COP Estimation:** Fit `bypass_frac = k_bp * max(0, dp - dp_crack)^gamma` across all {ps['bypass_inspections']:,} inspections in `loop_bypass_valve_inspections_2026.txt` (`dp_crack = {bp['crack']:.3f} bar`, `k_bp = {bp['coef']:.3f}`, `gamma = {bp['exp']:.3f}`) and regress daily plant `kWh / RT-hr` on wet-bulb and fitted bypass flow (`alpha_cop = {s2p['alpha_cop']:.3f} kWh/RT-hr`, `F2 = {fal['golden']['f2_cop']:.3f}`). Evaluating full-dispatch loop pressure (`WOODL-IND {s2p['dp_full']['WOODL-IND']:.2f} bar`, `CHANG-BIZ {s2p['dp_full']['CHANG-BIZ']:.2f} bar` vs `TUAS-STH {s2p['dp_full']['TUAS-STH']:.2f} bar`) on baseline annual central plant output at SGD {wm['tariff_plant_kwh']:.3f} per kWh yields **C2 Spread = SGD {fig['c2_highpress_bypass_m']:.2f} M/yr**.

### Step 4: Exact Date-Aligned Coincident-Peak Substation & Backup-DX Reconciliation (R4 / S3 -> C3)
1. **Why Ignoring Subbills, Pooled DX Rebound, and Unaligned Biweekly Regressions Fail:** Central plant substation meters (`chiller_feeder_peak_kw`) record central chiller plant electrical drop only; omitting tenant rooftop backup-DX subbills (`F3 = {fal['direct']['f3_kwh']:.1f} kWh/cycle`) falsely pushes PUNG-DIG to SGD {rt['direct']['members']['PUNG-DIG']:.2f} M. Applying a pooled average DX rebound (`F3 = {fal['rigorous']['f3_kwh']:.1f} kWh/cycle`) penalizes thermal-storage TAMP-WAF (dropping it to SGD {rt['S3_lost']['members']['TAMP-WAF']:.2f} M), while matching staggered {wm['cycle_days']}-day billing cycles against unaligned Monday-Sunday calendar weeks severely attenuates rebound on PUNG-DIG (SGD {rt['ofs_S3']['members']['PUNG-DIG']:.2f} M).
2. **Exact Date-Aligned Gross-Minus-DX Peak Estimation:** Regress daily `chiller_feeder_peak_kw` on ambient wet-bulb and `peak_window_curtail_rt` (`RT`) to obtain gross central plant reduction (`TAMP-WAF {s3p['TAMP-WAF']['gross_kw_per_rt']:.4f} kW/RT`, `PUNG-DIG {s3p['PUNG-DIG']['gross_kw_per_rt']:.4f} kW/RT`). Sum daily curtailed cooling (`{wm['peak_window_hr']} hours/day * peak_window_curtail_rt`, in `RT-hr`) strictly over each subbill's exact `[cycle_start_date, cycle_end_date]` window and regress harmonized `backup_dx_elec` (`kWh`) with annual seasonality to isolate estate-specific backup-DX rebound (`TAMP-WAF {s3p['TAMP-WAF']['dx_rebound_kw_rt']:.4f} kW/RT`, `PUNG-DIG {s3p['PUNG-DIG']['dx_rebound_kw_rt']:.4f} kW/RT`; `F3 = {fal['golden']['f3_kwh']:.1f} kWh/cycle`). Subtracting DX rebound from gross chiller reduction gives TAMP-WAF net peak reduction `{s3p['TAMP-WAF']['net_kw_per_rt']:.4f} kW/RT`; pricing gazetted 2027 `registered_ema_curtail_rt` at SGD {wm['tariff_peak_kw_mo']:.2f} per kW-month x {wm['months_per_year']} months yields **C3 = SGD {fig['c3_tampines_peak_m']:.2f} M/yr** on TAMP-WAF.

### Step 5: Portfolio Synthesis, Validation, and Why No Rival Call Survives (R5-R8)
Combining `C1 - C2 + C3` yields **Portfolio Net Utility Savings SGD {fig['portfolio_net_savings_m']:.2f} M/yr**, placing TAMP-WAF (SGD {emap['TAMP-WAF']['net_utility_savings_sgd_m']:.2f} M), JURONG-W (SGD {emap['JURONG-W']['net_utility_savings_sgd_m']:.2f} M), and TUAS-STH (SGD {emap['TUAS-STH']['net_utility_savings_sgd_m']:.2f} M) into Full Estate Expansion (**SGD {fig['expansion_cohort_savings_m']:.2f} M**), CHANG-BIZ (SGD {emap['CHANG-BIZ']['net_utility_savings_sgd_m']:.2f} M), PUNG-DIG (SGD {emap['PUNG-DIG']['net_utility_savings_sgd_m']:.2f} M), and WOODL-IND (SGD {emap['WOODL-IND']['net_utility_savings_sgd_m']:.2f} M) into Targeted Sub-Loop Pilot (**SGD {fig['pilot_cohort_savings_m']:.2f} M**), and SELET-AERO (SGD {emap['SELET-AERO']['net_utility_savings_sgd_m']:.2f} M) on Hold. Every estate clears its nearest decision hurdle by at least SGD {wm['min_boundary_margin']:.2f} M with zero straddling honest bands, all {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% component perturbations preserve the exact seven-estate rollout call, and every shortcut or over-correction fails 2026 native-unit falsification F1 to F3 by {fal['rigorous']['composite']:.2f} times to {fal['over_all']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
