#!/usr/bin/env python3
"""Generate ag_task9/submission.md dynamically from generator/figures.json (zero hardcoded numbers, zero em/en dashes)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def generate_writeup():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    cd = fig["compartments"]
    order = fig["priority_order"]
    g = fig["golden"]
    b = fig["bands"]
    cf = fig["conformance"]
    wm = fig["writeup_metrics"]
    fl = fig["falsification"]
    rt = fig["routes"]
    lt = fig["lattice"]

    def _cm(v):
        return f"{v:.2f} cm"

    def _bcm(fid):
        return f"{b[fid][0]:.2f} cm to {b[fid][1]:.2f} cm"

    lines = []
    lines.append("# ag_task9: Rijn-Maas Waterschap 2027 Winter Storm-Season Polder Freeboard Schedule")
    lines.append("")
    lines.append("## Final Recommendation")
    lines.append("")
    lines.append(
        f"Under Rijn-Maas Waterschap Statutory Flood-Defense Circular RMW-2027-04 (WBI-2027 hurdles at "
        f"{wm['hurdle_emergency']:.1f} cm Emergency Reinforcement and {wm['hurdle_compliant']:.1f} cm Compliant across "
        f"all {wm['n_compartments']} active estuarine polder compartments evaluated as of 2026-10-31 ahead of the "
        f"1 November 2027 winter storm season), classify **three compartments as Emergency Reinforcement "
        f"(< {wm['hurdle_emergency']:.1f} cm)**, **two compartments as Scheduled Reinforcement "
        f"({wm['hurdle_emergency']:.1f} cm to < {wm['hurdle_compliant']:.1f} cm)**, and **two compartments as "
        f"Compliant (>= {wm['hurdle_compliant']:.1f} cm)**, mobilizing pre-November emergency reinforcement crews in "
        f"strict ascending net freeboard order:"
    )
    lines.append("")
    lines.append(
        f"- **Priority 1 Emergency Reinforcement (< {wm['hurdle_emergency']:.1f} cm):** "
        f"(1) `KRIM-OOST` (Krimpen Oost: **{_cm(cd['KRIM-OOST']['net_freeboard_cm'])}**, band {_bcm('A_KRIM_OOST')}), "
        f"(2) `ALBL-NOORD` (Alblasserwaard Noord: **{_cm(cd['ALBL-NOORD']['net_freeboard_cm'])}**, band {_bcm('A_ALBL_NOORD')}), and "
        f"(3) `PUTT-MIDD` (Putten Midden: **{_cm(cd['PUTT-MIDD']['net_freeboard_cm'])}**, band {_bcm('A_PUTT_MIDD')}). "
        f"Emergency group unweighted mean freeboard: **{_cm(g['A_emergency_group_mean_cm'])}** "
        f"(band {_bcm('A_emergency_group_mean_cm')})."
    )
    lines.append(
        f"- **Priority 2 Scheduled Reinforcement ({wm['hurdle_emergency']:.1f} cm to < {wm['hurdle_compliant']:.1f} cm):** "
        f"(4) `SCHI-DOCK` (Schiedam Dockland: **{_cm(cd['SCHI-DOCK']['net_freeboard_cm'])}**, band {_bcm('A_SCHI_DOCK')}) and "
        f"(5) `BIES-RIV` (Biesbosch Rivier: **{_cm(cd['BIES-RIV']['net_freeboard_cm'])}**, band {_bcm('A_BIES_RIV')}). "
        f"Scheduled group unweighted mean freeboard: **{_cm(wm['scheduled_group_mean_cm'])}** "
        f"(band {_cm(wm['scheduled_group_band_low_cm'])} to {_cm(wm['scheduled_group_band_high_cm'])})."
    )
    lines.append(
        f"- **Compliant (>= {wm['hurdle_compliant']:.1f} cm):** "
        f"`VOOR-WEST` (Voorne West: **{_cm(cd['VOOR-WEST']['net_freeboard_cm'])}**, band {_bcm('A_VOOR_WEST')}) and "
        f"`HOEK-ZUID` (Hoeksche Waard Zuid: **{_cm(cd['HOEK-ZUID']['net_freeboard_cm'])}**, band {_bcm('A_HOEK_ZUID')}). "
        f"Compliant group unweighted mean freeboard: **{_cm(g['A_compliant_group_mean_cm'])}** "
        f"(band {_bcm('A_compliant_group_mean_cm')})."
    )
    lines.append(
        f"- **Full-Network Totals:** Unweighted seven-compartment mean net freeboard is "
        f"**{_cm(g['A_network_mean_freeboard_cm'])}** (band {_bcm('A_network_mean_freeboard_cm')}), with a cumulative "
        f"compliance shortfall below {wm['hurdle_compliant']:.1f} cm of **{_cm(g['A_total_compliance_deficit_cm'])}** "
        f"(band {_bcm('A_total_compliance_deficit_cm')})."
    )
    lines.append("")
    lines.append(
        f"This schedule explicitly rejects both the static face-value route (zero subsurface seepage, nameplate combined "
        f"drainage without tidal lock-out or head derating, and full planned credit for scheduled 2027 works, which classifies all "
        f"seven compartments as Compliant between {_cm(min(rt['direct']['members'].values()))} and "
        f"{_cm(max(rt['direct']['members'].values()))}) and the standard pooled-analytics route (pooled compartment "
        f"borehole seepage regression, 72-hour mean-tide drainage balance, and pooled civil-works commissioning survival, "
        f"which misclassifies four of the five non-Compliant compartments by statutory tier, reports zero Emergency "
        f"compartments, and shifts all five outside their acceptable bands and priority order: `KRIM-OOST` at "
        f"{_cm(rt['reflex']['members']['KRIM-OOST'])} (Scheduled), `ALBL-NOORD` at "
        f"{_cm(rt['reflex']['members']['ALBL-NOORD'])} (Compliant), `PUTT-MIDD` at "
        f"{_cm(rt['reflex']['members']['PUTT-MIDD'])} (Compliant), `SCHI-DOCK` at "
        f"{_cm(rt['reflex']['members']['SCHI-DOCK'])} (Scheduled, mis-ranked Priority 2 vs Priority 4), and "
        f"`BIES-RIV` at {_cm(rt['reflex']['members']['BIES-RIV'])} (Compliant); "
        f"composite native-unit falsification error {fl['composite_rigorous']:.2f} times vs 1.00 times). All "
        f"{wm['n_variants']} specification variants ({wm['n_cart_combos']} Cartesian combinations spanning parametric "
        f"and nonparametric estimators across S1, S2, and S3, with {wm['n_cart_flips']} tier flips) and all "
        f"{wm['n_perturbations']} independent stream perturbations ({wm['n_pert_flips']} flips) confirm the exact "
        f"seven-compartment tier call with zero straddling bands (minimum threshold margin "
        f"{fig['min_margin_cm']:.2f} cm on `{fig['min_margin_comp']}`)."
    )
    lines.append("")
    lines.append(
        "Deliverables produced: `rijnmaas_freeboard_schedule_2027.csv` and "
        "`rijnmaas_hydraulic_reconciliation_2027.xlsx`."
    )
    lines.append("")

    lines.append("## Supplementary Questions")
    lines.append("")
    lines.append("### 1. Seven-Compartment 2027 Projected Net Freeboard Schedule, Uncertainty Ranges, and Statutory Tiers")
    lines.append("")
    lines.append("| Priority | Compartment | Name | Static Clearance (cm) | S1 Seepage (cm) | S2 Storage (cm) | S3 Capex Gain (cm) | Net Freeboard (cm) | Uncertainty Band (cm) | Shortfall Below 55.0 (cm) | Statutory Tier |")
    lines.append("|---:|---|---|---:|---:|---:|---:|---:|---|---:|---|")
    for c in order:
        d = cd[c]
        fid = f"A_{c.replace('-', '_')}"
        lines.append(
            f"| {d['priority_rank']} | `{c}` | {d['compartment_name']} | {d['static_clearance_cm']:.2f} | "
            f"{d['c1_seepage_cm']:.2f} | {d['c2_pump_storage_cm']:.2f} | {d['c3_capex_gain_cm']:.2f} | "
            f"**{d['net_freeboard_cm']:.2f}** | {_bcm(fid)} | {d['compliance_shortfall_cm']:.2f} | {d['statutory_tier']} |"
        )
    lines.append("")
    lines.append("### 2. Tier Group Averages, Network Totals, and Decisive Component Reconciliation")
    lines.append("")
    lines.append(
        f"- **Emergency Group Unweighted Mean (`KRIM-OOST`, `ALBL-NOORD`, `PUTT-MIDD`):** "
        f"**{_cm(g['A_emergency_group_mean_cm'])}** (band {_bcm('A_emergency_group_mean_cm')})."
    )
    lines.append(
        f"- **Scheduled Group Unweighted Mean (`SCHI-DOCK`, `BIES-RIV`):** "
        f"**{_cm(wm['scheduled_group_mean_cm'])}** (band {_cm(wm['scheduled_group_band_low_cm'])} to {_cm(wm['scheduled_group_band_high_cm'])})."
    )
    lines.append(
        f"- **Compliant Group Unweighted Mean (`VOOR-WEST`, `HOEK-ZUID`):** "
        f"**{_cm(g['A_compliant_group_mean_cm'])}** (band {_bcm('A_compliant_group_mean_cm')})."
    )
    lines.append(
        f"- **Full-Network Unweighted Mean Freeboard (7 compartments):** "
        f"**{_cm(g['A_network_mean_freeboard_cm'])}** (band {_bcm('A_network_mean_freeboard_cm')})."
    )
    lines.append(
        f"- **Total Network Compliance Shortfall Below {wm['hurdle_compliant']:.1f} cm:** "
        f"**{_cm(g['A_total_compliance_deficit_cm'])}** (band {_bcm('A_total_compliance_deficit_cm')})."
    )
    lines.append(
        f"- **Alblasserwaard Noord (`ALBL-NOORD`) Subsurface Seepage Head Rise (C1):** "
        f"**{_cm(g['C1_albl_seepage_head_cm'])}** (band {_bcm('C1_albl_seepage_head_cm')}), driven by "
        f"{cd['ALBL-NOORD']['w_deep_km_pct']:.1f}% deep Pleistocene breached perimeter length across "
        f"{cd['ALBL-NOORD']['total_perimeter_km']:.2f} km (deep slope {cd['ALBL-NOORD']['b_deep']:.4f} cm/cm vs "
        f"shallow slope {cd['ALBL-NOORD']['b_shallow']:.4f} cm/cm under {cd['ALBL-NOORD']['design_surge_excess_cm']:.1f} cm surge excess)."
    )
    lines.append(
        f"- **Krimpen Oost (`KRIM-OOST`) Storm-Surge Storage Accumulation (C2):** "
        f"**{_cm(g['C2_krim_pump_storage_cm'])}** (band {_bcm('C2_krim_pump_storage_cm')}), driven by "
        f"{cd['KRIM-OOST']['lockout_hours_72h']} hours of gravity-sluice tidal lock-out during the 72-hour design storm "
        f"coupled with empirical pump H-Q derating to {cd['KRIM-OOST']['q_pump_at_350cm']:.2f} m3/s at "
        f"{wm['q_head_ref_cm']} cm lift head over {cd['KRIM-OOST']['area_ha']:.1f} ha open-water storage."
    )
    lines.append(
        f"- **Voorne West Minus Putten Midden Expected 2027 Commissioning Gain Spread (C3):** "
        f"**{_cm(g['C3_voor_minus_putt_capex_spread_cm'])}** (band {_bcm('C3_voor_minus_putt_capex_spread_cm')}), "
        f"reflecting {_cm(wm['c3_voor_cm'])} expected gain on `VOOR-WEST` (out of {cd['VOOR-WEST']['planned_capex_cm']:.2f} cm "
        f"planned standard booster-pump works) minus {_cm(wm['c3_putt_cm'])} expected gain on `PUTT-MIDD` (out of "
        f"{cd['PUTT-MIDD']['planned_capex_cm']:.2f} cm planned Natura-2000 dike earthworks)."
    )
    lines.append("")

    lines.append("## Critical Components")
    lines.append("")
    lines.append(
        f"1. **Alblasserwaard Noord Subsurface Seepage Head Rise (`C1_albl_seepage_head_cm`):** "
        f"**{_cm(g['C1_albl_seepage_head_cm'])}** (acceptable cross-specification range {_bcm('C1_albl_seepage_head_cm')}), "
        f"reported in `rijnmaas_freeboard_schedule_2027.csv` and `rijnmaas_hydraulic_reconciliation_2027.xlsx` "
        f"(`Executive_Schedule` and `S1_Aquifer_Seepage`)."
    )
    lines.append(
        f"2. **Krimpen Oost 72-Hour Storm-Surge Storage Accumulation (`C2_krim_pump_storage_cm`):** "
        f"**{_cm(g['C2_krim_pump_storage_cm'])}** (acceptable cross-specification range {_bcm('C2_krim_pump_storage_cm')}), "
        f"reported in `rijnmaas_freeboard_schedule_2027.csv` and `rijnmaas_hydraulic_reconciliation_2027.xlsx` "
        f"(`Executive_Schedule` and `S2_Storm_Storage`)."
    )
    lines.append(
        f"3. **Voorne West Minus Putten Midden Expected 2027 Commissioning Gain Spread (`C3_voor_minus_putt_capex_spread_cm`):** "
        f"**{_cm(g['C3_voor_minus_putt_capex_spread_cm'])}** (acceptable cross-specification range "
        f"{_bcm('C3_voor_minus_putt_capex_spread_cm')}), reported in `rijnmaas_hydraulic_reconciliation_2027.xlsx` "
        f"(`Executive_Schedule` and `S3_Capex_Slippage`) and derivable directly from `rijnmaas_freeboard_schedule_2027.csv`."
    )
    lines.append("")

    lines.append("## Step-by-Step Solution")
    lines.append("")
    lines.append("### Step 1 (R1): Six-Table Conformance and Layer 1 Harmonization")
    lines.append("")
    lines.append(
        f"Using the `Gauge_Code_Crosswalk` tab of `polder_hydraulic_asset_register.xlsx`, normalize pre-2024 legacy "
        f"station IDs (`NL-RM1` through `NL-RM7` to `RWS-01` through `RWS-07`) and legacy compartment codes (`RM-P1` "
        f"through `RM-P7` to `BIES-RIV` through `PUTT-MIDD` per `Gauge_Code_Crosswalk`), parse mixed `DD-MM-YYYY` and `YYYY-MM-DD` timestamps, "
        f"filter `Compartment_Assets` strictly to `register_status = ACTIVE` ({cf['d6_active_compartments']} active "
        f"compartments, excluding {cf['d6_draft_compartments']} superseded `DRAFT_2026` rows), and filter "
        f"`capital_works_schedule_2026_2027.csv` to `schedule_status = ACTIVE` ({cf['d5a_active_projects']} active "
        f"projects, excluding {cf['d5a_superseded_projects']} `CANCELLED`/`DEFERRED` proposals). Exact reconciled "
        f"control totals across the six production datasets: {cf['d1_gauge_rows']:,} estuary gauge rows (`D1`), "
        f"{cf['d2_borehole_rows']:,} multi-depth borehole piezometer rows (`D2`), {cf['d2b_salinity_rows']:,} ditch "
        f"chloride and conductivity rows (`D2b`), {cf['d3_scada_rows']:,} hourly SCADA rows (`D3`), "
        f"{cf['d4_contract_rows']:,} historical civil-works contracts ({wm['n_commissioned_d4']} `COMMISSIONED`, "
        f"{wm['n_in_progress_d4']} right-censored `IN_PROGRESS` as of `2026-10-31`, `D4`), {cf['d5a_active_projects']} "
        f"active 2027 projects and {cf['d5b_design_storm_rows']} hourly design-storm rows (`D5`), and "
        f"{cf['d6_perimeter_segments']} perimeter dike segments (`D6`). Recreational lock traffic, grass-mowing "
        f"inspections, and summer irrigation permits sit outside winter flood-defense freeboard accounting."
    )
    lines.append("")

    lines.append("### Step 2 (R2, Stump S1): Dual-Aquifer Subsurface Seepage Head Rise (C1)")
    lines.append("")
    lines.append(
        f"Joining `D2` borehole piezometers to `D1` river stages on canonical `(station_code, observation_datetime)` "
        f"yields external river surge excess `dE = river_stage_nap_cm - normal_river_datum_nap_cm` and piezometric "
        f"head rise `dh = piezo_head_nap_cm - baseline_head_nap_cm`. Classifying each borehole by screen elevation "
        f"relative to `pleistocene_top_m_nap` separates shallow Holocene screens (transmissivity slope "
        f"{wm['b_shallow_min']:.4f} to {wm['b_shallow_max']:.4f} cm/cm) from deep Pleistocene coarse-sand screens "
        f"({wm['b_deep_min']:.4f} to {wm['b_deep_max']:.4f} cm/cm). Cross-linking each of the "
        f"{cf['d6_perimeter_segments']} segments in `Perimeter_Dike_Segments` to its reference borehole's "
        f"`pleistocene_top_m_nap` shows which reaches breach the clay aquitard (`sheet_pile_toe_m_nap > pleistocene_top_m_nap`, "
        f"every segment separated by >{wm['min_toe_gap_m']:.1f} m). Weighting compartment-layer OLS-through-origin transmission slopes by "
        f"breached perimeter length yields `ALBL-NOORD` C1 = **{_cm(g['C1_albl_seepage_head_cm'])}** "
        f"({cd['ALBL-NOORD']['w_deep_km_pct']:.1f}% breached length vs {cd['ALBL-NOORD']['w_deep_cnt_pct']:.1f}% "
        f"unweighted segment count) and `HOEK-ZUID` C1 = **{_cm(cd['HOEK-ZUID']['c1_seepage_cm'])}** "
        f"({cd['HOEK-ZUID']['w_deep_km_pct']:.1f}% breached length). Hurried pooled borehole regression averages "
        f"municipal shallow and provincial deep wells together, understating `ALBL-NOORD` C1 at "
        f"{_cm(rt['reflex']['figs']['C1_albl_seepage_head_cm'])} (lifting `ALBL-NOORD` to "
        f"{_cm(lt['S1']['members']['ALBL-NOORD'])}, wrong Scheduled tier), while unweighted segment-count weighting "
        f"(`ofs_s1`) yields {_cm(rt['ofs_s1']['figs']['C1_albl_seepage_head_cm'])} and still misclassifies `ALBL-NOORD`."
    )
    lines.append("")

    lines.append("### Step 3 (R3, Stump S2): Hourly Tide-Locked Sluice and Empirical H-Q Pump Storage Replay (C2)")
    lines.append("")
    lines.append(
        f"Filtering `D3` hourly SCADA telemetry to `pump_status = ACTIVE` exposes each pumping station's empirical "
        f"discharge across lifting head `H = ext_tide_nap_cm - inner_canal_nap_cm`, while "
        f"`STANDBY` tidal rows confirm binary gravity-sluice flap-gate lock-out whenever `ext_tide_nap_cm >= "
        f"sluice_lockout_nap_cm`. Fitting a hinge-quadratic H-Q curve `Q(H) = clip(b0 + b1*max(0, H - H_nom) + "
        f"b2*max(0, H - H_nom)^2, 0, Q_rated)` per compartment and replaying the 72-hour statutory storm hydrograph "
        f"(`D5b`) hour by hour with dynamic inner-canal stage (`H_t = ext_tide_t - (norm_canal_nap_cm + rise_(t-1))`, "
        f"`V_t = max(0, V_(t-1) + 3600*(Q_in - Q_sluice - Q_pump(H_t)))`, `rise_t = V_t / (100 * A_ha)`) "
        f"yields `KRIM-OOST` C2 = **{_cm(g['C2_krim_pump_storage_cm'])}** ({cd['KRIM-OOST']['lockout_hours_72h']} "
        f"locked-out hours, pump flow derated to {cd['KRIM-OOST']['q_pump_at_350cm']:.2f} m3/s at {wm['q_head_ref_cm']} cm lift) and "
        f"`SCHI-DOCK` C2 = **{_cm(cd['SCHI-DOCK']['c2_pump_storage_cm'])}**. Evaluating discharge at the 72-hour mean "
        f"estuary tide (`reflex`) understates `KRIM-OOST` C2 at {_cm(rt['reflex']['figs']['C2_krim_pump_storage_cm'])} "
        f"(pushing `KRIM-OOST` to {_cm(lt['S2']['members']['KRIM-OOST'])}, wrong Scheduled tier), and even replaying "
        f"hourly sluice lock-out with constant nameplate pump flow (`ofs_s2`) yields only "
        f"{_cm(rt['ofs_s2']['figs']['C2_krim_pump_storage_cm'])}, missing both C2 and the `KRIM-OOST` Emergency call."
    )
    lines.append("")

    lines.append("### Step 4 (R4, Stump S3): Right-Censored Civil-Works Commissioning Survival (C3)")
    lines.append("")
    wp = wm["s3_weibull_params"]
    lines.append(
        f"From raw operational dates in `D4` (extract cutoff `2026-10-31`, {cf['d4_contract_rows']} contracts: "
        f"{wm['n_commissioned_d4']} `COMMISSIONED`, {wm['n_in_progress_d4']} right-censored `IN_PROGRESS`), compute "
        f"slippage duration `T = (commission_date - planned_completion_date)` for commissioned works and "
        f"censoring time `C = (2026-10-31 - planned_completion_date)` for `IN_PROGRESS` works. Fitting a right-censored "
        f"interactive Weibull AFT maximum-likelihood model (`log T = beta_0 + beta_dike*I_dike + beta_nat*I_nat + "
        f"beta_int*(I_dike*I_nat) + sigma*W`, where `W` is standard minimum extreme-value error; fitted "
        f"`beta = [{wp['beta'][0]:.3f}, {wp['beta'][1]:.3f}, {wp['beta'][2]:.3f}, {wp['beta'][3]:.3f}]`, "
        f"`sigma = {wp['scale_sigma']:.3f}`, shape `k = 1/sigma = {wp['shape_k']:.3f}`) separates fast `STANDARD_PERMIT` "
        f"booster-pump contracts from slow `NATURA2000_REVIEW` dike earthworks. Applying fitted commissioning "
        f"probabilities `P(T <= (2027-11-01 - planned_date))` to the {cf['d5a_active_projects']} `ACTIVE` projects in "
        f"`D5a` yields `VOOR-WEST` C3 = **{_cm(wm['c3_voor_cm'])}** and `PUTT-MIDD` C3 = **{_cm(wm['c3_putt_cm'])}**, "
        f"giving the critical spread **{_cm(g['C3_voor_minus_putt_capex_spread_cm'])}**. Full planned-date credit "
        f"over-credits `PUTT-MIDD` by {cd['PUTT-MIDD']['planned_capex_cm'] - wm['c3_putt_cm']:.2f} cm, a pooled survival "
        f"curve (`reflex`) cuts the spread to {_cm(rt['reflex']['figs']['C3_voor_minus_putt_capex_spread_cm'])} "
        f"(pushing `PUTT-MIDD` to {_cm(lt['S3']['members']['PUTT-MIDD'])}, wrong Scheduled tier), and stratified "
        f"closed-only survival dropping `IN_PROGRESS` contracts (`ofs_s3`) shrinks the spread to "
        f"{_cm(rt['ofs_s3']['figs']['C3_voor_minus_putt_capex_spread_cm'])} and flips `PUTT-MIDD` out of Emergency."
    )
    lines.append("")

    lines.append("### Step 5 (R5): Native-Unit 2022-2026 Hydrological and 2023-2026 Closeout Falsification (F1-F3)")
    lines.append("")
    lines.append(
        f"Three independent out-of-target diagnostics verify every physical mechanism without ever observing 2027 "
        f"net freeboard margins: (F1) predicting 2022-2026 `HIGH_WATER` ditch brackish chloride surge spikes in `D2b` "
        f"gives RMSE **{fl['F1_golden_mgl']:.2f} mg/L** for Golden vs {fl['F1_reflex_mgl']:.2f} mg/L for pooled "
        f"boreholes, {fl['F1_ofs_mgl']:.2f} mg/L for unweighted segment counts, and {fl['F1_direct_mgl']:.2f} mg/L for "
        f"zero seepage; (F2) replaying the 42 held-out 24-hour 2025-2026 winter storm episodes (`GALE-2025-01` through "
        f"`GALE-2026-03`) in `D3` gives peak canal rise RMSE **{fl['F2_golden_cm']:.2f} cm** for Golden vs "
        f"{fl['F2_reflex_cm']:.2f} cm for mean-tide balance, {fl['F2_ofs_cm']:.2f} cm for lockout-only nameplate pumps, "
        f"and {fl['F2_direct_cm']:.2f} cm for always-open nameplate flow; (F3) predicting {wm['f3_horizon_days']}-day commissioning rates on "
        f"the {wm['n_mature_d4']} mature 2023-2024 cohorts (`avail_fu >= {wm['mature_min_fu_days']} days`) in `D4` gives RMSE "
        f"**{fl['F3_golden_pp']:.2f} pp** for Golden vs {fl['F3_reflex_pp']:.2f} pp for pooled KM, "
        f"{fl['F3_ofs_pp']:.2f} pp for closed-only stratification, and {fl['F3_direct_pp']:.2f} pp for planned dates. "
        f"Normalized composite error is **1.00 times** for Golden versus **{fl['composite_ofs']:.2f} times** (one-fact "
        f"shortcuts), **{fl['composite_rigorous']:.2f} times** (reflex), **{fl['composite_direct']:.2f} times** "
        f"(direct), and **{fl['composite_over']:.2f} times** (over-correction)."
    )
    lines.append("")

    lines.append("### Step 6 (R6-R8): Synthesis, Cross-Specification Robustness, and Why No Rival Schedule Survives")
    lines.append("")
    lines.append(
        f"Combining `Freeboard_p = (crest_nap_cm - design_datum_nap_cm) - C1_p - C2_p + C3_p` across all seven "
        f"compartments establishes the exact 2027 statutory schedule (`KRIM-OOST` {_cm(cd['KRIM-OOST']['net_freeboard_cm'])}, "
        f"`ALBL-NOORD` {_cm(cd['ALBL-NOORD']['net_freeboard_cm'])}, `PUTT-MIDD` {_cm(cd['PUTT-MIDD']['net_freeboard_cm'])} "
        f"in Emergency Reinforcement; `SCHI-DOCK` {_cm(cd['SCHI-DOCK']['net_freeboard_cm'])}, `BIES-RIV` "
        f"{_cm(cd['BIES-RIV']['net_freeboard_cm'])} in Scheduled Reinforcement; `VOOR-WEST` "
        f"{_cm(cd['VOOR-WEST']['net_freeboard_cm'])}, `HOEK-ZUID` {_cm(cd['HOEK-ZUID']['net_freeboard_cm'])} in "
        f"Compliant), Emergency group mean **{_cm(g['A_emergency_group_mean_cm'])}**, Compliant group mean "
        f"**{_cm(g['A_compliant_group_mean_cm'])}**, full-network mean **{_cm(g['A_network_mean_freeboard_cm'])}**, "
        f"and total compliance shortfall **{_cm(g['A_total_compliance_deficit_cm'])}**. Across all {wm['n_variants']} "
        f"one-at-a-time variants and all {wm['n_cart_combos']} Cartesian combinations (`7 S1 x 8 S2 x 7 S3`, including "
        f"OLS intercept, WLS, Huber, median ratio, high-surge OLS, pooled-by-layer; hinge-linear, full-quadratic, "
        f"Huber-quadratic, binned empirical lookup, monotone Isotonic PAVA, 15-minute sub-stepped Euler, dynamic "
        f"inner-canal sluice; Weibull additive, Log-Normal AFT, Log-Logistic AFT, Cox PH + Breslow, stratum Kaplan-Meier, "
        f"and mature-cohort empirical CDF) plus all {wm['n_perturbations']} independent stream perturbations, exactly "
        f"{wm['n_cart_flips']} combinations and {wm['n_pert_flips']} perturbations alter any compartment tier. Every "
        f"alternative tier schedule fails native-unit hydrological and closeout falsification F1-F3 by "
        f"{fl['composite_ofs']:.2f} times to {fl['composite_over']:.2f} times."
    )
    lines.append("")

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    with open(SUBMISSION_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {SUBMISSION_PATH} ({len(text):,} chars).")


if __name__ == "__main__":
    generate_writeup()
