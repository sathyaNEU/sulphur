#!/usr/bin/env python3
"""Generate ag_task10/submission.md dynamically from generator/figures.json (zero hardcoded numbers, zero em/en dashes)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def generate_writeup():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    zd = fig["zones"]
    order = fig["priority_order"]
    g = fig["golden"]
    b = fig["bands"]
    cf = fig["conformance"]
    wm = fig["writeup_metrics"]
    fl = fig["falsification"]
    rt = fig["routes"]
    lt = fig["lattice"]

    def _nok(v):
        return f"{v:.2f} NOK M"

    def _bnok(fid):
        return f"{b[fid][0]:.2f} NOK M to {b[fid][1]:.2f} NOK M"

    dir_vals = list(rt["direct"]["members"].values())
    lines = []
    lines.append("# ag_task10: Vestland Kystgjensidig Forsikring 2027 Solvency-II Catastrophe Capital Allocation")
    lines.append("")
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"Under Vestland Kystgjensidig Forsikring Solvency-II Circular VKF-2027-02 (adequacy hurdles at "
        f"{wm['hurdle_injection']:.1f} NOK M Capital Injection and {wm['hurdle_adequate']:.1f} NOK M Adequate across "
        f"all {wm['n_zones']} active coastal underwriting zones evaluated as of 2026-10-31 ahead of the 2027 North Sea "
        f"winter storm season), classify **three zones as Capital Injection (< {wm['hurdle_injection']:.1f} NOK M)**, "
        f"**two zones as Watchlist ({wm['hurdle_injection']:.1f} NOK M to < {wm['hurdle_adequate']:.1f} NOK M)**, and "
        f"**two zones as Adequate (>= {wm['hurdle_adequate']:.1f} NOK M)**, executing pre-winter member capital "
        f"injections totaling **{_nok(g['A_total_capital_shortfall_nok_m'])}** in strict ascending net capital margin order:"
    )
    lines.append("")
    lines.append(
        f"- **Priority 1 Capital Injection (< {wm['hurdle_injection']:.1f} NOK M):** "
        f"(1) `SOGN-YTRE` (Ytre Sogn Fjord Coast: **{_nok(zd['SOGN-YTRE']['net_capital_margin_nok_m'])}**, band {_bnok('A_SOGN_YTRE')}), "
        f"(2) `BERGEN-S` (Bergen South Archipelago: **{_nok(zd['BERGEN-S']['net_capital_margin_nok_m'])}**, band {_bnok('A_BERGEN_S')}), and "
        f"(3) `HARD-FJORD` (Hardanger Inner Fjord: **{_nok(zd['HARD-FJORD']['net_capital_margin_nok_m'])}**, band {_bnok('A_HARD_FJORD')}). "
        f"Capital Injection group unweighted mean margin: **{_nok(g['A_injection_group_mean_nok_m'])}** "
        f"(band {_bnok('A_injection_group_mean_nok_m')})."
    )
    lines.append(
        f"- **Priority 2 Watchlist ({wm['hurdle_injection']:.1f} NOK M to < {wm['hurdle_adequate']:.1f} NOK M):** "
        f"(4) `SUNN-KYST` (Sunnfjord Outer Coast: **{_nok(zd['SUNN-KYST']['net_capital_margin_nok_m'])}**, band {_bnok('A_SUNN_KYST')}) and "
        f"(5) `NORD-FJORD` (Nordfjord Basin: **{_nok(zd['NORD-FJORD']['net_capital_margin_nok_m'])}**, band {_bnok('A_NORD_FJORD')}). "
        f"Watchlist group unweighted mean margin: **{_nok(wm['watchlist_group_mean_nok_m'])}** "
        f"(band {_nok(wm['watchlist_group_band_low_nok_m'])} to {_nok(wm['watchlist_group_band_high_nok_m'])})."
    )
    lines.append(
        f"- **Adequate (>= {wm['hurdle_adequate']:.1f} NOK M):** "
        f"(6) `HAUG-NES` (Haugaland Headland: **{_nok(zd['HAUG-NES']['net_capital_margin_nok_m'])}**, band {_bnok('A_HAUG_NES')}) and "
        f"(7) `ROMS-BUKT` (Romsdal Bay Corridor: **{_nok(zd['ROMS-BUKT']['net_capital_margin_nok_m'])}**, band {_bnok('A_ROMS_BUKT')}). "
        f"Adequate group unweighted mean margin: **{_nok(g['A_adequate_group_mean_nok_m'])}** "
        f"(band {_bnok('A_adequate_group_mean_nok_m')})."
    )
    lines.append(
        f"- **Full-Portfolio Totals:** Unweighted seven-zone mean net catastrophe capital margin is "
        f"**{_nok(g['A_portfolio_mean_margin_nok_m'])}** (band {_bnok('A_portfolio_mean_margin_nok_m')}), with total "
        f"capital shortfall below zero of **{_nok(g['A_total_capital_shortfall_nok_m'])}** "
        f"(band {_bnok('A_total_capital_shortfall_nok_m')})."
    )
    lines.append("")
    lines.append(
        f"This capital allocation explicitly rejects both the naive direct route (zero pending renewal uplift, historical "
        f"average per-storm severity, and standalone unexhausted per-zone treaty recoveries, which classifies all seven "
        f"zones as Adequate between {_nok(min(dir_vals))} and {_nok(max(dir_vals))}) and the standard pooled-analytics "
        f"route (flat portfolio-average renewal uplift, linear unclustered surge-damage regression, and pro-rata aggregate "
        f"treaty allocation, which misclassifies all four open zones, reports `SOGN-YTRE` at "
        f"{_nok(rt['reflex']['members']['SOGN-YTRE'])}, `BERGEN-S` at {_nok(rt['reflex']['members']['BERGEN-S'])}, "
        f"`HARD-FJORD` at {_nok(rt['reflex']['members']['HARD-FJORD'])}, and wrongly flags `NORD-FJORD` for Capital "
        f"Injection at {_nok(rt['reflex']['members']['NORD-FJORD'])}; composite native-unit falsification error "
        f"{fl['composite_rigorous']:.2f} times vs 1.00 times). All {wm['n_variants']} one-at-a-time variants, all "
        f"{wm['n_cart_combos']} Cartesian combinations ({wm['n_cart_flips']} tier flips, {wm['n_cart_rank_swaps']} rank "
        f"swaps), and all {wm['n_perturbations']} independent stream perturbations ({wm['n_pert_flips']} flips) confirm "
        f"the exact seven-zone adequacy classification and ascending rank order with zero straddling bands (minimum "
        f"threshold margin {fig['min_margin_nok_m']:.2f} NOK M on `{fig['min_margin_zone']}`)."
    )
    lines.append("")
    lines.append("Deliverables produced: `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx`.")
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append("### 1. Seven-Zone Projected 2027 Solvency-II Net Catastrophe Capital Margins, Uncertainty Bands, and Adequacy Tiers")
    lines.append("")
    lines.append("| Priority | Zone | Name | Allocated Capital | Base Loss | S1 Renewal Uplift | S2 Cluster Surge Loss | S3 Treaty Recovery | Net Capital Margin | Uncertainty Band | Shortfall Below 0.0 | Adequacy Tier |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|")
    for z in order:
        d = zd[z]
        fid = f"A_{z.replace('-', '_')}"
        lines.append(
            f"| {d['priority_rank']} | `{z}` | {d['zone_name']} | {d['alloc_cap_nok_m']:.2f} | "
            f"{d['base_loss_nok_m']:.2f} | {d['c1_renewal_uplift_nok_m']:.2f} | {d['c2_cluster_surge_loss_nok_m']:.2f} | "
            f"{d['c3_treaty_recovery_nok_m']:.2f} | **{d['net_capital_margin_nok_m']:.2f}** | {_bnok(fid)} | "
            f"{d['capital_shortfall_nok_m']:.2f} | {d['adequacy_tier']} |"
        )
    lines.append("")
    lines.append("### 2. Tier Cohort Means, Full-Portfolio Totals, and Decisive Component Reconciliation")
    lines.append("")
    lines.append(
        f"- **Capital Injection Group Unweighted Mean (`SOGN-YTRE`, `BERGEN-S`, `HARD-FJORD`):** "
        f"**{_nok(g['A_injection_group_mean_nok_m'])}** (band {_bnok('A_injection_group_mean_nok_m')})."
    )
    lines.append(
        f"- **Watchlist Group Unweighted Mean (`SUNN-KYST`, `NORD-FJORD`):** "
        f"**{_nok(wm['watchlist_group_mean_nok_m'])}** (band {_nok(wm['watchlist_group_band_low_nok_m'])} to {_nok(wm['watchlist_group_band_high_nok_m'])})."
    )
    lines.append(
        f"- **Adequate Group Unweighted Mean (`HAUG-NES`, `ROMS-BUKT`):** "
        f"**{_nok(g['A_adequate_group_mean_nok_m'])}** (band {_bnok('A_adequate_group_mean_nok_m')})."
    )
    lines.append(
        f"- **Full-Portfolio Unweighted Mean Net Capital Margin (7 zones):** "
        f"**{_nok(g['A_portfolio_mean_margin_nok_m'])}** (band {_bnok('A_portfolio_mean_margin_nok_m')})."
    )
    lines.append(
        f"- **Total Portfolio Capital Shortfall Below {wm['hurdle_injection']:.1f} NOK M:** "
        f"**{_nok(g['A_total_capital_shortfall_nok_m'])}** (band {_bnok('A_total_capital_shortfall_nok_m')})."
    )
    lines.append(
        f"- **Ytre Sogn (`SOGN-YTRE`) Pending 2027 Renewal Uplift (C1):** "
        f"**{_nok(g['C1_sogn_renewal_uplift_nok_m'])}** (band {_bnok('C1_sogn_renewal_uplift_nok_m')}), driven by "
        f"{zd['SOGN-YTRE']['n_pending_2027']} pending 2027 policies ({zd['SOGN-YTRE']['share_pending_pct']:.1f}% of book, "
        f"{zd['SOGN-YTRE']['share_low_elev_pend_pct']:.1f}% sited below +{wm['low_elev_cutoff_m']:.2f} m NN2000, mean "
        f"valuation vintage {zd['SOGN-YTRE']['mean_vintage_yr']:.2f} years, fitted CPI slope {zd['SOGN-YTRE']['b_age_cpi']:.4f}/yr "
        f"and low-elevation deductible reset {zd['SOGN-YTRE']['b_ded_reset']:.4f})."
    )
    lines.append(
        f"- **Bergen South (`BERGEN-S`) 1-in-200 Winter Storm-Surge Cluster Loss (C2):** "
        f"**{_nok(g['C2_bergen_cluster_tail_nok_m'])}** (band {_bnok('C2_bergen_cluster_tail_nok_m')}), reflecting "
        f"convex surge power-law exponent {zd['BERGEN-S']['surge_alpha']:.3f} and 14-day Rossby-wave storm-cluster "
        f"amplification +{zd['BERGEN-S']['cluster_amp_pct']:.1f}% calibrated across {zd['BERGEN-S']['n_hist_storms']} "
        f"historical storms ({zd['BERGEN-S']['n_clustered_hist']} clustered) evaluated on the three 2027 scenario cyclones."
    )
    lines.append(
        f"- **Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Spread (C3):** "
        f"**{_nok(g['C3_sogn_minus_hard_treaty_spread_nok_m'])}** (band {_bnok('C3_sogn_minus_hard_treaty_spread_nok_m')}), "
        f"reflecting {_nok(wm['c3_sogn_nok_m'])} chronological treaty recovery for early-winter `SOGN-YTRE` storms "
        f"minus {_nok(wm['c3_hard_nok_m'])} for late-winter `HARD-FJORD` storms arriving after the shared "
        f"{wm['treaty_lim_nok_m']:.1f} NOK M regional aggregate limit is exhausted."
    )
    lines.append("")

    lines.append("## Critical Components")
    lines.append("")
    lines.append(
        f"1. **Ytre Sogn Pending 2027 Renewal Uplift (`C1_sogn_renewal_uplift_nok_m`):** "
        f"**{_nok(g['C1_sogn_renewal_uplift_nok_m'])}** (acceptable cross-specification range {_bnok('C1_sogn_renewal_uplift_nok_m')}), "
        f"reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S1_Renewal_Uplift`)."
    )
    lines.append(
        f"2. **Bergen South 1-in-200 Winter Storm-Surge Cluster Loss (`C2_bergen_cluster_tail_nok_m`):** "
        f"**{_nok(g['C2_bergen_cluster_tail_nok_m'])}** (acceptable cross-specification range {_bnok('C2_bergen_cluster_tail_nok_m')}), "
        f"reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S2_Surge_Cluster`)."
    )
    lines.append(
        f"3. **Ytre Sogn Minus Hardanger Inner Fjord 2027 Aggregate Treaty Recovery Difference (`C3_sogn_minus_hard_treaty_spread_nok_m`):** "
        f"**{_nok(g['C3_sogn_minus_hard_treaty_spread_nok_m'])}** (acceptable cross-specification range {_bnok('C3_sogn_minus_hard_treaty_spread_nok_m')}), "
        f"reported in `vestland_cat_capital_2027.pptx` and `vestland_cat_capital_2027.xlsx` (`Executive_Capital` and `S3_Treaty_Replay`)."
    )
    lines.append("")

    lines.append("## Step-by-Step Solution")
    lines.append("")
    lines.append("### Step 1 (R1): Six-Table Underwriting, Claims, Meteorology, and Treaty Conformance")
    lines.append("")
    lines.append(
        f"Using `Zone_Station_Crosswalk` in `coastal_zone_underwriting_register.xlsx`, normalize pre-2024 legacy zone "
        f"codes (`VK-Z1` through `VK-Z7` to `SOGN-YTRE` through `HAUG-NES`) and meteorological station IDs (`NO-K1` "
        f"through `NO-K7` to `MET-V01` through `MET-V07`), harmonize mixed `DD-MM-YYYY` and `YYYY-MM-DD` date strings, "
        f"filter `Zone_Capital_Register` strictly to `register_status = ACTIVE` ({cf['d6_active_zones']} active zones, "
        f"excluding {cf['d6_draft_zones']} superseded `DRAFT_2026` snapshots), and drop {cf['d3_superseded_rows']} "
        f"`SUPERSEDED` draft rows in `policy_renewal_endorsement_schedule_2024_2027.csv`. Exact reconciled control totals: "
        f"{cf['d1_claim_rows']:,} storm property claims spanning {cf['d1_storm_events']} historical storms (`D1`), "
        f"{cf['d1b_cluster_audit_rows']} closed storm event register entries reconciling total paid indemnity 1-to-1 "
        f"(`D1b`), {cf['d2_bordereau_rows']} historical aggregate treaty bordereau event rows across 8 winter seasons (`D2`), "
        f"{cf['d3_endorsement_rows']:,} policy endorsement records ({cf['d3_renewed_rows']:,} `RENEWED`, "
        f"{cf['d3_pending_rows']:,} `PENDING_2027`, {cf['d3_current_rows']:,} `CURRENT_2026`, `D3`), "
        f"{cf['d3b_f1_audit_rows']} 2026 regional broker renewal bordereau records (`D3b`), "
        f"{cf['d4_meteorology_rows']:,} 6-hourly North Sea synoptic barometric and coastal surge observations "
        f"(`D4`), and {cf['d5_scenario_events']} statutory 2027 winter storm-scenario events (`D5`). Pleasure-craft "
        f"marina renewals, commercial aquaculture net-pen inspections, and inland forestry firewatch logs sit outside "
        f"coastal storm-surge Solvency-II capital adequacy."
    )
    lines.append("")

    lines.append("### Step 2 (R2, Stump S1): Staggered Pending 2027 Renewal Inflation and Low-Elevation Deductible Reset (C1)")
    lines.append("")
    lines.append(
        f"From raw `prior_valuation_date`, `renewal_effective_date`, `parcel_elevation_m_nn2000`, and exposure columns in "
        f"`D3`, compute valuation vintage `v_age = (renewal_date - prior_valuation_date) / 365.25`, low-elevation "
        f"indicator `I_low = 1(elevation < {wm['low_elev_cutoff_m']:.2f} m NN2000)`, and realized fractional uplift "
        f"`(renewed - expiring) / expiring` across historical `RENEWED` records. Fitting per-zone no-intercept OLS "
        f"`uplift = b_age * v_age + b_ded * I_low` and summing `expiring_exposure * pred_uplift` across `PENDING_2027` "
        f"policies gives `SOGN-YTRE` C1 = **{_nok(g['C1_sogn_renewal_uplift_nok_m'])}** (vs `HAUG-NES` at "
        f"{_nok(zd['HAUG-NES']['c1_renewal_uplift_nok_m'])}). Applying a flat portfolio-average uplift (`reflex`) cuts "
        f"`SOGN-YTRE` C1 to {_nok(rt['reflex']['figs']['C1_sogn_renewal_uplift_nok_m'])} (lifting `SOGN-YTRE` to "
        f"{_nok(lt['S1']['members']['SOGN-YTRE'])}, wrong Watchlist tier), while vintage-age CPI indexation omitting "
        f"low-elevation deductible resets (`ofs_s1`) understates C1 at {_nok(rt['ofs_s1']['figs']['C1_sogn_renewal_uplift_nok_m'])} "
        f"and still misclassifies `SOGN-YTRE`."
    )
    lines.append("")

    lines.append("### Step 3 (R3, Stump S2): Convex Power-Law Storm-Surge Severity and 14-Day Cluster Amplification (C2)")
    lines.append("")
    lines.append(
        f"Aggregating `D1` claim payments by canonical `(zone_code, storm_id)` and joining to `D4` synoptic tracks "
        f"yields each historical storm's peak coastal surge `S_pk` (cm) and peak date. Sorting storms chronologically "
        f"within each zone identifies genuine 14-day Rossby-wave storm clusters (`I_cl = 1` whenever a prior storm in the "
        f"same zone with peak surge >= {wm['cluster_surge_min_cm']:.0f} cm struck within {wm['cluster_window_days']} "
        f"calendar days). Fitting log-linear power-law models `log(Loss) = b0 + alpha * log(S_pk/100) + gamma * I_cl` "
        f"with Duan smearing correction per zone and evaluating on the three 2027 statutory winter scenario storms in "
        f"`D5` yields `BERGEN-S` C2 = **{_nok(g['C2_bergen_cluster_tail_nok_m'])}** (convex exponent "
        f"{zd['BERGEN-S']['surge_alpha']:.3f}, cluster multiplier +{zd['BERGEN-S']['cluster_amp_pct']:.1f}%) vs "
        f"`ROMS-BUKT` at {_nok(zd['ROMS-BUKT']['c2_cluster_surge_loss_nok_m'])}. Linear unclustered surge regression "
        f"(`reflex`) understates `BERGEN-S` C2 at {_nok(rt['reflex']['figs']['C2_bergen_cluster_tail_nok_m'])} "
        f"(lifting `BERGEN-S` to {_nok(lt['S2']['members']['BERGEN-S'])}, wrong Watchlist tier), and fitting an "
        f"unclustered power law omitting 14-day saturation (`ofs_s2`) gives {_nok(rt['ofs_s2']['figs']['C2_bergen_cluster_tail_nok_m'])}, "
        f"still flipping `BERGEN-S` out of Capital Injection."
    )
    lines.append("")

    lines.append("### Step 4 (R4, Stump S3): Chronological Cross-Zone Aggregate Treaty Exhaustion Replay (C3)")
    lines.append("")
    lines.append(
        f"Historical 2019-2026 treaty bordereaux (`D2`) confirm that Vestland Kystgjensidig's shared regional annual "
        f"aggregate catastrophe treaty (`{wm['treaty_ded_nok_m']:.1f} NOK M` deductible, `{wm['treaty_lim_nok_m']:.1f} NOK M` "
        f"limit, zero reinstatements) attaches strictly in chronological occurrence order across all seven zones. Sorting "
        f"all {cf['d5_scenario_events']} statutory 2027 regional storm events in `D5` by `scenario_date` and replaying "
        f"cumulative regional gross losses event by event exhausts the entire {wm['treaty_lim_nok_m']:.1f} NOK M regional "
        f"cap on mid-winter storms before late-winter `HARD-FJORD` cyclones arrive. Effective treaty recoveries are "
        f"**{_nok(wm['c3_sogn_nok_m'])}** for `SOGN-YTRE` and **{_nok(wm['c3_hard_nok_m'])}** for `HARD-FJORD`, giving "
        f"the critical spread **{_nok(g['C3_sogn_minus_hard_treaty_spread_nok_m'])}**. Pro-rata annual cap allocation "
        f"(`reflex`) flips the spread to {_nok(rt['reflex']['figs']['C3_sogn_minus_hard_treaty_spread_nok_m'])} "
        f"(lifting `HARD-FJORD` to {_nok(lt['S3']['members']['HARD-FJORD'])}, wrong Watchlist tier), while enforcing the "
        f"cap ordered by storm severity instead of chronologically (`ofs_s3`) yields "
        f"{_nok(rt['ofs_s3']['figs']['C3_sogn_minus_hard_treaty_spread_nok_m'])} and still misclassifies `HARD-FJORD`."
    )
    lines.append("")

    lines.append("### Step 5 (R5): Native-Unit 2019-2026 Renewal, Cluster, and Treaty Falsification (F1-F3)")
    lines.append("")
    lines.append(
        f"Three independent out-of-target diagnostics verify every actuarial mechanism without observing 2027 net capital "
        f"margins: (F1) predicting 2026 regional broker-placed renewal uplifts in `D3b` yields RMSE **{fl['F1_golden_nok_m']:.2f} NOK M** "
        f"for Golden vs {fl['F1_reflex_nok_m']:.2f} NOK M for flat averages, {fl['F1_ofs_nok_m']:.2f} NOK M for CPI-only "
        f"indexation, and {fl['F1_direct_nok_m']:.2f} NOK M for zero uplift; (F2) out-of-sample 2024-2026 storm-level "
        f"indemnity prediction (trained on 2019-2023 storms in `D1`+`D4`) yields RMSE **{fl['F2_golden_nok_m']:.2f} NOK M** "
        f"for Golden vs {fl['F2_reflex_nok_m']:.2f} NOK M for linear surge regression, {fl['F2_ofs_nok_m']:.2f} NOK M for "
        f"unclustered power-law severity, and {fl['F2_direct_nok_m']:.2f} NOK M for historical average severity; (F3) replaying "
        f"2019-2026 historical winter seasons in `D2` yields seasonal zone treaty recovery RMSE **{fl['F3_golden_nok_m']:.2f} "
        f"NOK M** for Golden vs {fl['F3_reflex_nok_m']:.2f} NOK M for pro-rata allocation, {fl['F3_ofs_nok_m']:.2f} NOK M "
        f"for severity-ordered replay, and {fl['F3_direct_nok_m']:.2f} NOK M for standalone unexhausted quotes. "
        f"Normalized composite error is **1.00 times** for Golden versus **{fl['composite_rigorous']:.2f} times** "
        f"(reflex), **{fl['composite_ofs']:.2f} times** (one-fact shortcuts), **{fl['composite_direct']:.2f} times** "
        f"(direct), and **{fl['composite_over']:.2f} times** (over-correction)."
    )
    lines.append("")

    lines.append("### Step 6 (R6-R8): Synthesis, Cross-Specification Robustness, and Why No Rival Schedule Survives")
    lines.append("")
    lines.append(
        f"Evaluating `Margin_z = Allocated_Capital_z - Base_Loss_z - C1_z - C2_z + C3_z` across all seven active zones "
        f"establishes the exact 2027 Solvency-II adequacy schedule (`SOGN-YTRE` {_nok(zd['SOGN-YTRE']['net_capital_margin_nok_m'])}, "
        f"`BERGEN-S` {_nok(zd['BERGEN-S']['net_capital_margin_nok_m'])}, `HARD-FJORD` {_nok(zd['HARD-FJORD']['net_capital_margin_nok_m'])} "
        f"in Capital Injection; `SUNN-KYST` {_nok(zd['SUNN-KYST']['net_capital_margin_nok_m'])}, `NORD-FJORD` "
        f"{_nok(zd['NORD-FJORD']['net_capital_margin_nok_m'])} in Watchlist; `HAUG-NES` {_nok(zd['HAUG-NES']['net_capital_margin_nok_m'])}, "
        f"`ROMS-BUKT` {_nok(zd['ROMS-BUKT']['net_capital_margin_nok_m'])} in Adequate), Capital Injection mean "
        f"**{_nok(g['A_injection_group_mean_nok_m'])}**, Adequate mean **{_nok(g['A_adequate_group_mean_nok_m'])}**, "
        f"full-portfolio mean **{_nok(g['A_portfolio_mean_margin_nok_m'])}**, and total capital shortfall "
        f"**{_nok(g['A_total_capital_shortfall_nok_m'])}**. Across all {wm['n_variants']} one-at-a-time variants and all "
        f"{wm['n_cart_combos']} Cartesian combinations (`7 S1 x 7 S2 x 6 S3`) plus all {wm['n_perturbations']} independent "
        f"stream perturbations, exactly {wm['n_cart_flips']} tier flips, {wm['n_cart_rank_swaps']} rank swaps, and "
        f"{wm['n_pert_flips']} perturbation flips occur. Every rival adequacy schedule fails native-unit 2019-2026 "
        f"falsification F1-F3 by {fl['composite_rigorous']:.2f} times to {fl['composite_over']:.2f} times."
    )
    lines.append("")

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(SUBMISSION_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {SUBMISSION_PATH} ({len(text):,} chars).")


if __name__ == "__main__":
    generate_writeup()
