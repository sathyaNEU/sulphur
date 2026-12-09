#!/usr/bin/env python3
"""Generate task22/submission.md strictly from generator/figures.json in the 2026-12-07 answer-block format."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def write_submission(figures_path=None, out_path=None):
    figures_path = figures_path or os.path.join(HERE, "figures.json")
    out_path = out_path or os.path.join(TASK_DIR, "submission.md")
    F = json.load(open(figures_path, encoding="utf-8"))

    top3 = F["call_top3_ordered"]
    runner = F["call_runner_up"]
    top4 = top3 + [runner]
    other4 = [n for n in F["ranked_loops"] if n not in top4]

    s1 = F["step1_q_cond_2027_gj"]
    s2 = F["step2_e_pump_2027_mwh"]
    s3 = F["step3_q_bypass_2027_gj"]
    b1 = F["step_bands"]["S1"]
    b2 = F["step_bands"]["S2"]
    b3 = F["step_bands"]["S3"]
    bg = F["burdens_golden"]
    bd = F["burdens_direct"]
    br = F["burdens_rigorous"]
    cl = F["cleaning"]
    p1 = F["params"]["s1"]
    p2 = F["params"]["s2"]
    p3 = F["params"]["s3"]
    fals = F["falsification"]
    vr = F["valid_route_examples"]
    vb = F["verifiable_benchmarks"]
    cart = F["cartesian"]

    def fmt_s1_list(names):
        return "; ".join(f"{n} {s1[n]:,.1f} GJ/yr (band {b1[n][0]:,.1f} to {b1[n][1]:,.1f})" for n in names)

    def fmt_s2_list(names):
        return "; ".join(f"{n} {s2[n]:,.2f} MWh/yr (band {b2[n][0]:,.2f} to {b2[n][1]:,.2f})" for n in names)

    def fmt_s3_list(names):
        return "; ".join(f"{n} {s3[n]:,.1f} GJ/yr (band {b3[n][0]:,.1f} to {b3[n][1]:,.1f})" for n in names)

    lines = [
        "## Tags",
        "",
        "- Domain: Energy Systems & Utilities (Distribution Losses & Energy Balance)",
        "- Analysis Type: Data Extraction & Conformation (ETL / Pipeline Build)",
        "- Deliverables: `schedule_dh7_conformed_loops_2027.csv`, `mts_2027_modernization_slate.xlsx`",
        "",
        "## Final Recommendation",
        "",
        (
            f"**Direct the three 2027 Schedule DH-7 thermal modernization slots to {top3[0]}, {top3[1]}, and {top3[2]}, "
            f"designate {runner} as the official runner-up, and defer {', '.join(other4[:-1])}, "
            f"and {other4[-1]} below the efficiency screen.**"
        ),
        "",
        (
            "The conformed loop-level loss schedule and ranked allocation workbook are delivered in "
            "`schedule_dh7_conformed_loops_2027.csv` and `mts_2027_modernization_slate.xlsx` (opening on the "
            "Modernization Slate tab with live formula links to all three subsystem sheets, alternative route "
            "comparisons, and chronological out-of-time checks)."
        ),
        "",
        "## Supplementary Questions",
        "",
        (
            "1. **Projected 2027 normal-climate trunk conductive heat loss by loop (GJ/yr):** "
            f"For the four loops clearing the efficiency screen, projected conductive heat losses are {fmt_s1_list(top4)}. "
            f"For the four deferred loops, projected conductive heat losses are {fmt_s1_list(other4)}."
        ),
        "",
        (
            "2. **Projected 2027 low-temperature hydraulic pumping electricity by loop (MWh/yr):** "
            f"For the four loops clearing the efficiency screen, projected pumping electricity draws are {fmt_s2_list(top4)}. "
            f"For the four deferred loops, projected pumping electricity draws are {fmt_s2_list(other4)}."
        ),
        "",
        (
            "3. **Projected 2027 substation primary control-valve bypass thermal loss by loop (GJ/yr):** "
            f"For the four loops clearing the efficiency screen, projected valve bypass heat losses are {fmt_s3_list(top4)}. "
            f"For the four deferred loops, projected valve bypass heat losses are {fmt_s3_list(other4)}."
        ),
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: 2027 Normal-Climate Trunk Conductive Heat Loss",
        "",
        (
            f"1. **Clean and conform trunk metering records:** Load `trunk_branch_thermal_telemetry_2019_2026.csv` "
            f"({cl['trunk']['raw_rows']:,} raw rows), drop {cl['trunk']['dups_dropped']:,} exact duplicate historian retries "
            f"and {cl['trunk']['test_dropped']:,} `TEST_FLUSH` rows, and map {cl['trunk']['legacy_mapped']:,} pre-2023 legacy "
            f"`JM-01`..`JM-08` and legacy branch identifiers through `erp_loop_code_crosswalk.csv` and "
            f"`loop_asset_and_branch_register.xlsx` to retain {cl['trunk']['clean_rows']:,} clean branch-week observations "
            f"(64 branches x 416 weeks), reconciling 2026 annual conductive totals exactly to "
            f"`historical_operating_summary_2021_2026.xlsx` ({F['r0_controls']['total_2026_conductive_gj']:,.2f} GJ)."
        ),
        (
            "2. **Compute lagged subsurface soil recharge across the 30-year CHMI archive:** Join "
            "`chmi_moravia_hydro_1997_2026.csv` (3 river basins x 1,560 weeks, 1997-2026) and construct each basin's "
            "weekly net recharge `P - PET` and exponentially weighted antecedent soil-moisture state `S(tau)` initialized "
            "from the first-year mean."
        ),
        (
            "3. **Fit nonlinear soil-moisture thermal conductivity across soil classes:** Convert weekly branch conductive "
            "loss into effective thermal transmittance `U_obs = Q_obs / (L_km * max(T_avg - T_soil, 20) * 0.6048)` and "
            "jointly fit log-space nonlinear least squares across all 64 branches for the recharge decay constant, "
            "logistic saturation parameters, four soil/burial class multipliers, and per-branch dry U-values. The fitted "
            f"parameters are `tau = {p1['tau_weeks']:.2f}` weeks, `s0 = {p1['s0_midpoint']:.3f}` mm/wk, "
            f"`ws = {p1['ws_width']:.3f}` mm/wk, and soil multipliers `ALLUVIAL_DUCT = {p1['alpha_alluvial_duct']:.3f}`, "
            f"`ALLUVIAL_DIRECT = {p1['alpha_alluvial_direct']:.3f}`, `SANDY_LOAM = {p1['alpha_sandy_loam']:.3f}`, and "
            f"`LIMESTONE_DRY = {p1['alpha_limestone_dry']:.3f}`."
        ),
        (
            "4. **Validate out of time and normalize to 30-year Moravian climate:** On a chronological holdout fitted on "
            "2019-2024 and predicting 2025-2026 trunk conductive loss (F1), the lagged subsurface moisture model achieves "
            f"relative MAE {fals['f1_golden']:.4f} versus {fals['f1_rivals']['direct']:.4f} for 2019-2024 historical mean, "
            f"{fals['f1_rivals']['rigorous']:.4f} for contemporaneous precipitation OLS, and "
            f"{vb['f1_pure_pratio_mae']:.4f} for a scalar `P_test / P_train` precipitation ratio. Recovering the exact "
            "piecewise-linear outdoor-reset relation `T_avg(T_air)` from 2019-2026 `mean_water_temp_c` versus `air_temp_c` "
            "to populate 1997-2018 weekly water temperatures and evaluating every branch over all 30 years of "
            "`chmi_moravia_hydro_1997_2026.csv` (1997-2026 equal-year mean) removes the 2024-2026 drought distortion."
        ),
        (
            f"**Result:** Projected 2027 normal-climate trunk conductive heat losses for the four screen-clearing loops are "
            f"{fmt_s1_list(top4)}. For the remaining four loops, projected losses are {fmt_s1_list(other4)}."
        ),
        "",
        "### Independent step 2: 2027 Low-Temperature Hydraulic Pumping Electricity",
        "",
        (
            f"1. **Clean and conform SCADA hydraulic half-days:** Load `scada_hydraulic_halfday_2021_2026.csv` "
            f"({cl['scada']['raw_rows']:,} raw rows), deduplicate {cl['scada']['dups_dropped']:,} exact retry intervals, "
            f"exclude {cl['scada']['test_dropped']:,} `CAL_CHECK` rows, parse {cl['scada']['czech_dates']:,} pre-2023 Czech "
            f"`DD.MM.YYYY` dates, and map {cl['scada']['legacy_mapped']:,} legacy `JM-01`..`JM-08` codes through "
            f"`erp_loop_code_crosswalk.csv` to obtain {cl['scada']['clean_rows']:,} clean half-day intervals "
            f"(8 loops x 4,380 half-days), reconciling 2026 pumping electricity exactly to "
            f"`historical_operating_summary_2021_2026.xlsx` ({F['r0_controls']['total_2026_pumping_mwh']:,.3f} MWh)."
        ),
        (
            "2. **Identify building radiator return-temperature pinch on cold plant derates:** Using all clean SCADA "
            "half-days including flagged winter boiler/CHP derate intervals (`plant_derate_flag = Y`), jointly fit "
            "a pooled normal-regime return temperature `T_ret_base(u)` plus a smooth softplus pinch proportional to "
            "each loop's legacy radiator share (`gamma_i = g_leg * f_leg_i`) bounded by the physical minimum approach "
            "differential observed in SCADA (`T_ret = min(T_ret_base(u) + gamma_i * softplus(T_crit(u) - T_sup, s_pinch), "
            "T_sup - dT_min)`, with SCADA hard floor `T_sup - T_ret = 7.5` C and conditional mean approach cap "
            "`dT_min = 8.5` C), triggered when supply temperature falls below the load-dependent radiator threshold "
            f"`T_crit(u) = c0 + c1 * u^0.78`. The pooled fit recovers `c0 = {p2['c0_crit_c']:.2f}` C, "
            f"`c1 = {p2['c1_crit_c']:.2f}` C, `s_pinch = {p2['s_pinch_c']:.3f}` C, and loop pinch slopes tracking each "
            f"loop's legacy radiator share (for example, Dolina `gamma = {p2['gammas']['Dolina']:.3f}`, Brezova "
            f"`gamma = {p2['gammas']['Brezova']:.3f}`, Kamenice `gamma = {p2['gammas']['Kamenice']:.3f}`)."
        ),
        (
            "3. **Fit Darcy-Weisbach circulation pumping power law:** On each loop's clean mass flow `mdot` and 12-hour "
            "pumping draw `E_pump`, fit `E_pump = 12 * (p0 + k_hyd * mdot^p)` with lognormal smearing correction, "
            f"recovering mean hydraulic exponent `p = {p2['p_hyd_mean']:.3f}`."
        ),
        (
            "4. **Validate on held-out 2026 cold derates and integrate across the 2027 supply schedule:** Fitted on "
            "2021-2025 and tested on 2026 cold boiler-derate episodes (F2), the capped pinch-and-power-law model achieves "
            f"relative MAE {fals['f2_golden']:.4f} versus {fals['f2_rivals']['direct']:.4f} for constant delta-T scaling, "
            f"{fals['f2_rivals']['rigorous']:.4f} for normal-regime cubic pumping omitting derates, and "
            f"{fals['f2_rivals']['ofs']:.4f} for a flat delta-T rule. Applying the fitted return-temperature pinch and "
            "mass-flow balance `mdot = Q_mw * (3600 / 4.186) / (T_sup - T_ret)` across all 730 half-days of "
            "`supply_temp_schedule_2027.xlsx` yields each loop's annual 2027 pumping electricity."
        ),
        (
            f"**Result:** Projected 2027 low-temperature hydraulic pumping electricity draws for the four screen-clearing "
            f"loops are {fmt_s2_list(top4)}. For the remaining four loops, projected pumping electricity draws are "
            f"{fmt_s2_list(other4)}."
        ),
        "",
        "### Independent step 3: 2027 Substation Primary Control-Valve Bypass Thermal Loss",
        "",
        (
            f"1. **Clean valve visit logs and active substation register:** Load `substation_valve_visits_2021_2026.csv` "
            f"({cl['visits']['raw_rows']:,} raw rows), drop {cl['visits']['dups_dropped']:,} exact duplicate sync rows and "
            f"{cl['visits']['canc_dropped']:,} `CANCELLED` rows, and map {cl['visits']['legacy_mapped']:,} pre-2023 legacy "
            f"loop codes to retain {cl['visits']['clean_rows']:,} completed visits. From `substation_valve_register_2026.csv`, "
            f"exclude {cl['register']['decomm_dropped']:,} `DECOMMISSIONED` rows to retain {cl['register']['active']:,} "
            "active substations (300 per loop) matching `schedule_dh7_tariffs_2027.xlsx` connected MW and "
            "`historical_operating_summary_2021_2026.xlsx` visit counts."
        ),
        (
            "2. **Invert state-dependent inspection bias via competing-risk renewal MLE:** Model each completed "
            "inter-visit spell originating on or after 1 January 2021 (excluding left-truncated carry-in spells from "
            "before 2021) as a competing risk between Weibull scheduled preventive maintenance `(k0, eta0)` and valve "
            "fault onset (`lam1` for `GEN1_BRASS`, `r_cer * lam1` for `GEN2_CERAMIC`) followed by exponential reactive "
            "detection `nu1`, together with right-censored open spells at 31 December 2026. Jointly maximizing the exact "
            f"log-likelihood yields pooled ceramic hazard ratio `r_cer = {p3['Hradiste']['r_cer']:.3f}` and loop-specific "
            f"detection and PM parameters (for example, Hradiste `lam1 = {p3['Hradiste']['lam1']:.3f}`/yr, "
            f"`nu1 = {p3['Hradiste']['nu1']:.3f}`/yr, `eta0 = {p3['Hradiste']['eta0']:.3f}` yr; Slatina "
            f"`lam1 = {p3['Slatina']['lam1']:.3f}`/yr, `nu1 = {p3['Slatina']['nu1']:.3f}`/yr, "
            f"`eta0 = {p3['Slatina']['eta0']:.3f}` yr; Skalka `nu1 = {p3['Skalka']['nu1']:.3f}`/yr)."
        ),
        (
            "3. **Validate on held-out 2026 visits and conversions:** Fitted on 2021-2025 visits and open spells as of "
            "31 December 2025 and predicting 2026 bypassing visits and `GEN1_BRASS` to `GEN2_CERAMIC` conversions (F3), "
            f"the renewal model achieves relative MAE {fals['f3_golden']:.4f} versus {fals['f3_rivals']['direct']:.4f} "
            f"for raw visit-rate scaling, {fals['f3_rivals']['rigorous']:.4f} for static midpoint shares, and "
            f"{fals['f3_rivals']['ofs']:.4f} for a global interval-ratio shortcut."
        ),
        (
            "4. **Propagate staggered 2027 GEN1-to-GEN2 ceramic conversions:** Starting from each active substation's "
            "exact open spell age and valve series at 31 December 2026 (`substation_valve_register_2026.csv`), compute "
            "its posterior bypassing probability and propagate continuous-time renewal transitions across the 365 days "
            "of 2027 under Schedule DH-7's replacement mandate (every serviced `GEN1_BRASS` converts permanently to "
            "`GEN2_CERAMIC`), weighting daily expected bypassing MW by each loop's filed bypass intensity and the 365-day "
            "seasonal thermal factor in `schedule_dh7_tariffs_2027.xlsx`."
        ),
        (
            f"**Result:** Projected 2027 substation primary control-valve bypass thermal losses for the four "
            f"screen-clearing loops are {fmt_s3_list(top4)}. For the remaining four loops, projected valve bypass "
            f"losses are {fmt_s3_list(other4)}."
        ),
        "",
        "### Combine: Schedule DH-7 2027 Distribution Energy Burden and Modernization Slate",
        "",
        (
            "1. **Apply the Schedule DH-7 burden formula:** Combine the three independent loop loss results using filed "
            "heat tariffs `p_heat`, electricity tariffs `p_elec`, and active trunk lengths `L_km` from "
            "`schedule_dh7_tariffs_2027.xlsx`: `B_i = [p_heat_i * (Q_cond_2027_i + Q_bypass_2027_i) + p_elec_i * E_pump_2027_i] / (1,000 * L_km_i)`."
        ),
        (
            "2. **Rank all loops against the 1,710.0 thousand CZK/km-yr screen:** "
            f"Rank 1 {top3[0]} ({bg[top3[0]]:,.2f} kCZK/km-yr, Cartesian spread +/-{cart['max_spread'][top3[0]]:.1f}), "
            f"Rank 2 {top3[1]} ({bg[top3[1]]:,.2f}, +/-{cart['max_spread'][top3[1]]:.1f}), "
            f"Rank 3 {top3[2]} ({bg[top3[2]]:,.2f}, +/-{cart['max_spread'][top3[2]]:.1f}) receive the three 2027 "
            f"modernization slots; Rank 4 {runner} ({bg[runner]:,.2f}, +/-{cart['max_spread'][runner]:.1f}) clears the "
            f"{F['screen_kczk_km_yr']:,.1f} screen by {bg[runner] - F['screen_kczk_km_yr']:.2f} kCZK/km-yr and stands as "
            f"runner-up. The remaining four loops sit below screen: "
            + ", ".join(f"{n} ({bg[n]:,.2f})" for n in other4)
            + "."
        ),
        (
            f"3. **Verify cross-specification sensitivity and scope exclusions:** Across all {cart['total']:,} Cartesian combinations of valid "
            f"modeling choices (13 conductive x 14 hydraulic x 13 renewal variants), {cart['top3_flips']} top-3 flips and "
            f"{cart['runner_up_flips']} runner-up flips occur, with minimum #3-#4 gap {cart['min_gap_3_4']:.1f} kCZK/km-yr "
            f"and minimum screen margin {cart['min_screen_margin']:.1f} kCZK/km-yr. Non-distribution files "
            "`chp_coal_biomass_fuel_mix_2021_2026.csv`, `customer_billing_arrears_summary_2026.xlsx`, and "
            "`fleet_service_van_mileage_2026.csv` are excluded per Schedule DH-7 Section 1."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        (
            f"**Valid alternative routes (all selecting {top3[0]}, {top3[1]}, and {top3[2]} with {runner} as #4 runner-up):**"
        ),
        (
            f"1. **Untransformed nonlinear least squares in Step 1 (`v02_untransformed_nls`):** Fitting conductive U-values "
            f"in raw space instead of log space yields Bystrice conductive loss {vr['s1_untransformed_nls_bystrice']:,.1f} GJ/yr "
            f"(vs golden {s1['Bystrice']:,.1f} GJ/yr) and preserves the exact slate."
        ),
        (
            f"2. **Alternative soil-moisture saturation or 28-week moving average (`v03_tanh_saturation`, `v13_ma_28wk`):** "
            f"Replacing the logistic EWMA with tanh saturation or a 28-week rolling recharge window gives Bystrice "
            f"{vr['s1_tanh_bystrice']:,.1f} GJ/yr and {vr['s1_ma28_bystrice']:,.1f} GJ/yr respectively, with zero slate flips."
        ),
        (
            f"3. **Fixed theoretical Darcy-Weisbach cubic exponent (`v02_fixed_cubic_p3`, p = 3.0) in Step 2:** Holding the "
            f"pumping power-law exponent at exact cubic physics yields Dolina pumping electricity "
            f"{vr['s2_fixed_cubic_p3_dolina']:,.2f} MWh/yr in raw-space OLS and {vr['s2_fixed_cubic_p3_log_dolina']:,.2f} MWh/yr "
            f"in log-space NLS (vs golden {s2['Dolina']:,.2f} MWh/yr); both sit inside the band and preserve the exact slate."
        ),
        (
            f"4. **Piecewise hinge pinch or unpooled loop-specific pinch slopes (`v05_piecewise_hinge`, `v08_per_loop_gamma`):** "
            f"Using a sharp hinge return-temperature pinch or independent loop-specific pinch slopes gives Dolina "
            f"{vr['s2_hinge_dolina']:,.2f} MWh/yr and {vr['s2_per_loop_gamma_dolina']:,.2f} MWh/yr with zero slate flips."
        ),
        (
            f"5. **Gamma or Lognormal preventive maintenance renewal families (`v02_gamma_pm`, `v03_lognormal_pm`):** "
            f"Replacing Weibull PM cycles with Gamma or Lognormal renewal distributions gives Hradiste valve bypass "
            f"{vr['s3_gamma_pm_hradiste']:,.1f} GJ/yr and {vr['s3_lognormal_pm_hradiste']:,.1f} GJ/yr (vs golden "
            f"{s3['Hradiste']:,.1f} GJ/yr) with identical slate."
        ),
        (
            f"6. **Piecewise-constant PM hazard or weekly 52-step renewal propagation (`v04_piecewise_3bin_pm`, `v10_weekly_52step_prop`):** "
            f"Replacing parametric Weibull PM with a 3-bin piecewise hazard or advancing 2027 conversions on 52 weekly steps "
            f"gives Hradiste {vr['s3_piecewise_3bin_hradiste']:,.1f} GJ/yr and {vr['s3_weekly_52step_hradiste']:,.1f} GJ/yr "
            f"with zero flips across all {cart['total']:,} Cartesian combinations."
        ),
        "",
        "**Tempting wrong approaches:**",
        (
            f"1. **Using recent 2024-2026 dry-period conductive losses (or contemporaneous precipitation OLS) alongside "
            f"normal-regime hydraulic pumping scaling:** Reading 2024-2026 conductive losses at face value puts Bystrice "
            f"at {F['rivals_step1']['direct']['Bystrice']:,.1f} GJ/yr, while running same-week precipitation OLS on "
            f"2019-2026 projected onto the 30-year CHMI normal puts Bystrice at {vb['s1_ols_u_bystrice']:,.1f} GJ/yr "
            f"(U-space) to {vb['s1_ols_q_bystrice']:,.1f} GJ/yr (Q-space) vs golden {s1['Bystrice']:,.1f} GJ/yr, and "
            f"omitting cold boiler-derate episodes puts Dolina pumping at {F['rivals_step2']['direct']['Dolina']:,.2f} to "
            f"{F['rivals_step2']['rigorous']['Dolina']:,.2f} MWh/yr (vs golden {s2['Dolina']:,.2f} MWh/yr). Together these "
            f"shortcuts place Kamenice ({bd['Kamenice']:,.2f} direct / {br['Kamenice']:,.2f} rigorous kCZK/km-yr), Skalka "
            f"({bd['Skalka']:,.2f} direct), and Slatina ({br['Slatina']:,.2f} rigorous) into the Top-3, filing wrong "
            f"slates Kamenice, Skalka, and Slatina (direct) or Kamenice, Slatina, and Hradiste (rigorous). This is ruled "
            "out by Schedule DH-7's 30-year CHMI normal climate pin, district-heating thermal and hydraulic standard "
            f"practice (subsurface moisture diffuses with a {p1['tau_weeks']:.2f}-week decay constant and legacy radiator "
            "substations pinch whenever supply drops below load-dependent critical temperature), and chronological data "
            f"checks F1 (rel MAE {fals['f1_rivals']['direct']:.4f} and {fals['f1_rivals']['rigorous']:.4f} vs golden "
            f"{fals['f1_golden']:.4f}) and F2 (rel MAE {fals['f2_rivals']['direct']:.4f} and "
            f"{fals['f2_rivals']['rigorous']:.4f} vs golden {fals['f2_golden']:.4f})."
        ),
        (
            f"2. **Pricing 2027 valve bypass from raw observed bypassing visit shares or holding 2026-end GEN1 shares "
            f"static without 2027 ceramic conversions:** Scaling directly from 2024-2026 bypassing visit rates understates "
            f"unmanned Hradiste at {F['rivals_step3']['direct']['Hradiste']:,.1f} GJ/yr (vs golden {s3['Hradiste']:,.1f} GJ/yr), "
            f"dropping Hradiste out of the Top-3 (wrong slate Bystrice, Dolina, and Skalka). Applying static 2026-end "
            f"midpoint duration shares overstates Slatina at {F['rivals_step3']['rigorous']['Slatina']:,.1f} GJ/yr "
            f"(vs golden {s3['Slatina']:,.1f} GJ/yr), lifting Slatina burden to {vb['s3_static_midpoint_slatina_burden']:,.2f} kCZK/km-yr "
            f"and filing wrong slate {', '.join(vb['s3_static_midpoint_top3'][:2])}, and {vb['s3_static_midpoint_top3'][2]}; "
            f"omitting 2027 ceramic conversions even inside the renewal model raises Slatina to {vb['s3_no27_conv_slatina_gj']:,.1f} GJ/yr "
            f"({vb['s3_no27_conv_slatina_burden']:,.2f} kCZK/km-yr, falsely clearing the 1,710.0 screen as #5), while ignoring "
            f"the July 2025 replacement mandate altogether (holding the entire fleet on pre-cutover GEN1_BRASS rates) "
            f"inflates Slatina to {vb['s3_nomandate_slatina_gj']:,.1f} GJ/yr ({vb['s3_nomandate_slatina_burden']:,.2f} kCZK/km-yr, "
            f"wrong slate {', '.join(vb['s3_nomandate_top3'][:2])}, and {vb['s3_nomandate_top3'][2]}). This is ruled out "
            "by Schedule DH-7 Section 4's mandatory GEN1_BRASS-to-GEN2_CERAMIC replacement policy effective 1 July 2025, "
            "standard competing-risk inspection-bias renewal theory (faster reactive dispatch shortens bypassing intervals "
            "relative to healthy PM cycles), and "
            f"data check F3 (held-out 2026 bypass and conversion count rel MAE {fals['f3_rivals']['direct']:.4f} and "
            f"{fals['f3_rivals']['rigorous']:.4f} vs golden {fals['f3_golden']:.4f})."
        ),
    ]

    text = "\n".join(lines) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Found em/en dash in submission.md!"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {out_path} ({len(text):,} chars).")


if __name__ == "__main__":
    write_submission()
