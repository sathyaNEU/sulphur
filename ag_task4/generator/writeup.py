"""Emit ag_task4/submission.md strictly from figures.json (H2 headings, space before units, zero em/en dashes)."""


def write(path, fig):
    rmap = {r["corridor_id"]: r for r in fig["corridor_rows"]}
    fal = fig["falsification"]
    rt = fig["routes"]
    ps = fig["pack_stats"]
    s1p = fig["s1_params"]
    s2p = fig["s2_params"]
    s3p = fig["s3_params"]
    wm = fig["writeup_metrics"]

    def _fmt_grp(ids):
        return ", ".join(
            f"{c} (SEK {rmap[c]['total_relief_value_sek_m']:.2f} M, band {rmap[c]['band_low_sek_m']:.2f} to "
            f"{rmap[c]['band_high_sek_m']:.2f} M, capex SEK {rmap[c]['capex_allocation_sek_m']:.2f} M)"
            for c in ids
        )

    full_str = _fmt_grp(fig["tier_groups"]["full"])
    std_str = _fmt_grp(fig["tier_groups"]["standard"])
    def_str = _fmt_grp(fig["tier_groups"]["defer"])

    tbl_lines = [
        "| Corridor ID | Corridor Alignment | Battery Relief (SEK M) | Substation Elec (SEK M) | Mode-Shift (SEK M) | 2027 Total Value (SEK M) | Honest Band (SEK M) | Funding Tier | 2027 Capex (SEK M) | Budget Share (%) |",
        "|---|---|---:|---:|---:|---:|---|---|---:|---:|",
    ]
    for r in fig["corridor_rows"]:
        tbl_lines.append(
            f"| {r['corridor_id']} | {r['corridor_name']} | {r['battery_relief_sek_m']:.2f} | "
            f"{r['substation_elec_sek_m']:.2f} | {r['fare_mode_shift_sek_m']:.2f} | "
            f"{r['total_relief_value_sek_m']:.2f} | {r['band_low_sek_m']:.2f} to {r['band_high_sek_m']:.2f} | "
            f"{r['funding_tier']} | {r['capex_allocation_sek_m']:.2f} | {r['budget_share_pct']:.1f}% |"
        )
    corr_table = "\n".join(tbl_lines)

    txt = f"""## Final Recommendation

For the 2027 Metropolitan Electric Fleet and Depot Capital Cycle under Standard KMMA-CAP-2027 (as of {fig['as_of']}), the Kattegat Metropolitan Mobility Agency projects a **Total Network 2027 Annualized Electrification Relief Value of SEK {fig['total_network_value_m']:.2f} M** (honest estimation band SEK {fig['total_val_band'][0]:.2f} M to {fig['total_val_band'][1]:.2f} M) across the {wm['total_corridors']} Gothenburg trunk corridors, composed of **SEK {fig['c1_cycle_deficit_value']:.2f} M** in winter end-of-cycle battery deficit relief, **SEK {fig['c2_slippage_adjusted_elec']:.2f} M** in slippage-adjusted 2027 depot electrification savings, and **SEK {fig['c3_all_channel_mode_value']:.2f} M** in 2027 all-channel fare-integration mode-shift value. Allocating the fixed **SEK {wm['budget_sek_m']} M** capital envelope proportionally across funded corridors (>= SEK {wm['tier_std_min']:.1f} M) assigns **SEK {fig['tier2_capex_sek_m']:.2f} M** (honest band SEK {fig['tier2_capex_band'][0]:.2f} M to {fig['tier2_capex_band'][1]:.2f} M) to the Full Conversion cohort and **SEK {wm['std_upgrade_capex_sek_m']:.2f} M** to the Standard Upgrade cohort.

Assigned 2027 corridor funding tiers and capital allocations under Standard KMMA-CAP-2027 Section 4.1:

- **Full Depot & E-Bus Conversion (>= SEK {wm['tier_full_min']:.1f} M, {wm['full_count']} corridors):** {full_str} (Full-Conversion Cohort Value: **SEK {fig['full_conv_value_m']:.2f} M**, band SEK {fig['full_val_band'][0]:.2f} M to {fig['full_val_band'][1]:.2f} M; Full-Conversion Capital Allocation: **SEK {fig['tier2_capex_sek_m']:.2f} M**).
- **Standard E-Bus Fleet Upgrade (SEK {wm['tier_std_min']:.1f} M to < {wm['tier_full_min']:.1f} M, {wm['std_count']} corridors):** {std_str}.
- **Defer to 2028 (< SEK {wm['tier_std_min']:.1f} M, {wm['defer_count']} corridor):** {def_str}.

This filing explicitly rejects three shortcut appraisals that fail native-unit historical falsification checks (F1 to F3) by {fal['over_all']['composite']:.2f} times to {fal['direct']['composite']:.2f} times:

1. **Direct face-value / schedule appraisal (network value SEK {rt['direct']['total_value']:.2f} M):** Using p95 observed polled SoC drops, planned 2027 substation commissioning dates at face value, and corridor-level total-ridership pilot DiD misclassifies six of seven corridors, dropping LIND-02 (SEK {rt['direct']['members']['LIND-02']:.2f} M) and HAGA-01 (SEK {rt['direct']['members']['HAGA-01']:.2f} M) into Defer while falsely promoting heritage-trenching PART-06 (SEK {rt['direct']['members']['PART-06']:.2f} M) into Full Conversion.
2. **Rigorous standard / pooled-average appraisal (network value SEK {rt['rigorous']['total_value']:.2f} M):** Fitting phase-averaged temperature OLS, one pooled completed-works slippage mean, and total-ridership pilot DiD collapses all seven corridors below SEK {wm['tier_std_min']:.1f} M (LIND-02 SEK {rt['rigorous']['members']['LIND-02']:.2f} M, HAGA-01 SEK {rt['rigorous']['members']['HAGA-01']:.2f} M, PART-06 SEK {rt['rigorous']['members']['PART-06']:.2f} M).
3. **Uniform worst-case over-correction route (network value SEK {rt['over_all']['total_value']:.2f} M; generous route SEK {rt['generous']['total_value']:.2f} M):** Over-inflating winter battery discharge and applying mobile-app elasticity uniformly across all channels pushes Standard Upgrade corridors MOLO-03 and FRID-04 above SEK {wm['tier_full_min']:.1f} M, while applying p95 worst-case slippage uniformly drops Full Conversion corridors ANGE-05 and LIND-02 below SEK {wm['tier_full_min']:.1f} M.

## Supplementary Questions

1. **Corridor-Level 2027 Annualized Electrification Relief Values, Honest Estimation Bands, Funding Tiers, and Proportional Capital Allocations:** What is each Gothenburg corridor's three-stream valuation breakdown (`Battery Relief`, `Substation Elec`, `Mode-Shift`, total `2027 Total Value`), uncertainty range, funding tier, and share of the SEK {wm['budget_sek_m']} M budget?

{corr_table}

2. **Network-Wide Capital Allocation & Full-Conversion Cohort Totals:** What are the combined 2027 capital allocation and electrification value totals across the Gothenburg transit network?
   - **Full-Conversion Cohort Capital Allocation (ANGE-05, HAGA-01, LIND-02):** SEK {fig['tier2_capex_sek_m']:.2f} M (honest band SEK {fig['tier2_capex_band'][0]:.2f} M to {fig['tier2_capex_band'][1]:.2f} M).
   - **Full-Conversion Cohort Combined Relief Value:** SEK {fig['full_conv_value_m']:.2f} M (honest band SEK {fig['full_val_band'][0]:.2f} M to {fig['full_val_band'][1]:.2f} M).
   - **Total Network 2027 Annualized Electrification Relief Value:** SEK {fig['total_network_value_m']:.2f} M (honest band SEK {fig['total_val_band'][0]:.2f} M to {fig['total_val_band'][1]:.2f} M).

3. **Native-Unit Historical Falsification Diagnostics and Cross-Specification Stability:** How do the three reconstructed operational models perform on late-phase cold telemetry (F1), high-trenching municipal works (F2), and 2025 non-card tariff revisions (F3) compared with rival routes, and does the seven-corridor funding tier call hold across estimation variants and +/-{wm['perturbation_pct']}% parameter perturbations?
   - **F1 (Late-phase cold-weather SoC telemetry RMSE on polls with `phi >= {wm['f1_phi_cut']:.2f}` and `ambient_temp_c <= {wm['f1_temp_cut']:.1f} C`):** Validated convex cycle-phase trajectory achieves **{fal['golden']['f1_pp']:.3f} pp** vs direct observed mean ({fal['direct']['f1_pp']:.3f} pp), phase-averaged OLS rigorous ({fal['rigorous']['f1_pp']:.3f} pp), and over-correction ({fal['over_all']['f1_pp']:.3f} pp).
   - **F2 (Completed high-trenching works commissioning slippage RMSE on completed projects at or above the {wm['f2_trench_pctl']}th trenching-length percentile of all {ps['substation_works_rows']} works):** Validated right-censored covariate log-normal AFT achieves **{fal['golden']['f2_mo']:.3f} months** vs planned schedule ({fal['direct']['f2_mo']:.3f} months), pooled completed average rigorous ({fal['rigorous']['f2_mo']:.3f} months), and uniform p95 over-correction ({fal['over_all']['f2_mo']:.3f} months).
   - **F3 (2025 non-card fare-tariff ridership shift RMSE):** Validated channel-elasticity bridge achieves **{fal['golden']['f3_dlogq']:.5f} dlogQ** vs corridor total-ridership DiD ({fal['direct']['f3_dlogq']:.5f} dlogQ) and uniform mobile-app over-correction ({fal['over_all']['f3_dlogq']:.5f} dlogQ).
   - **Composite Falsification Index & Forcing:** Validated composite = **{fal['golden']['composite']:.2f} times** vs over-correction ({fal['over_all']['composite']:.2f} times), rigorous ({fal['rigorous']['composite']:.2f} times), cutoff ({fal['cutoff']['composite']:.2f} times), and direct ({fal['direct']['composite']:.2f} times). All {wm['variant_count']} blind cross-specification variants and all {wm['perturbation_count']} independent +/-{wm['perturbation_pct']}% parameter perturbations preserve the exact seven-corridor tier call.

## Critical Components

1. **Network End-of-Cycle Winter Battery Deficit Relief Value (C1):** **SEK {fig['c1_cycle_deficit_value']:.2f} M** (honest band SEK {fig['c1_band'][0]:.2f} M to {fig['c1_band'][1]:.2f} M), reported in `kmma_capital_allocation_model_2027.xlsx` (`Executive_Summary`, `Corridor_Allocation_2027`, and `S1_Battery_Cycle`). Dropping convex end-of-cycle battery trajectory reconstruction alone reduces C1 to SEK {rt['S1_lost']['c1']:.2f} M and flips LIND-02 from Full Conversion (SEK {rmap['LIND-02']['total_relief_value_sek_m']:.2f} M) to Defer (SEK {rt['S1_lost']['members']['LIND-02']:.2f} M).
2. **Network Slippage-Adjusted 2027 Depot Electrification Savings (C2):** **SEK {fig['c2_slippage_adjusted_elec']:.2f} M** (honest band SEK {fig['c2_band'][0]:.2f} M to {fig['c2_band'][1]:.2f} M), reported in `kmma_capital_allocation_model_2027.xlsx` (`Executive_Summary`, `Corridor_Allocation_2027`, and `S2_Substation_Slippage`). Dropping right-censored covariate slippage modeling alone inflates C2 to SEK {rt['S2_lost']['c2']:.2f} M and falsely pushes PART-06 from Standard Upgrade (SEK {rmap['PART-06']['total_relief_value_sek_m']:.2f} M) into Full Conversion (SEK {rt['S2_lost']['members']['PART-06']:.2f} M).
3. **Network 2027 All-Channel Fare-Integration Mode-Shift Value (C3):** **SEK {fig['c3_all_channel_mode_value']:.2f} M** (honest band SEK {fig['c3_band'][0]:.2f} M to {fig['c3_band'][1]:.2f} M), reported in `kmma_capital_allocation_model_2027.xlsx` (`Executive_Summary`, `Corridor_Allocation_2027`, and `S3_Fare_Channels`). Dropping single-reader channel decomposition and tariff elasticity bridging alone lowers C3 to SEK {rt['S3_lost']['c3']:.2f} M and drops HAGA-01 from Full Conversion (SEK {rmap['HAGA-01']['total_relief_value_sek_m']:.2f} M) to Defer (SEK {rt['S3_lost']['members']['HAGA-01']:.2f} M).

## Step-by-Step

### Step 1: Multi-System Transit & Municipal Register Conformance (R1)
1. **Crosswalk, Dates & Schedule Filtering:** Map legacy Gothenburg route identifiers (`GBG-11` through `GBG-77`) to canonical seven-corridor codes via `corridor_code_crosswalk.csv` across {ps['telemetry_legacy_rows']:,} Q1 telemetry rows and {ps['boarding_legacy_rows']:,} Q1 fare-clearing rows, normalize mixed `DD.MM.YYYY` and ISO `YYYY-MM-DD` dates, and retain strictly `schedule_status = APPROVED` rows in `capital_works_schedule_2027.xlsx` (excluding {ps['draft_schedule_excluded']} superseded draft rows).
2. **Trenching Unit Normalization & Clearing Reconciliation:** Parse all {ps['substation_works_rows']} projects in `municipal_substation_works_2021_2026.csv`, dividing {ps['meters_converted_rows']} pre-2023 `meters` rows by {wm['meters_divisor']:,} to place every project on a uniform `kilometers` scale while retaining {ps['censored_ongoing_works']} right-censored ongoing works (`completed_flag = N`). Aggregate all {ps['daily_boarding_rows']:,} daily channel clearing rows in `daily_fare_channel_boardings_2026.csv` into {wm['weeks_per_year']} corridor-weeks across all three payment channels and reconcile monthly totals against `corridor_ridership_summary_2026.csv`. Load {ps['tariff_event_rows']} tariff revision observations from `regional_tariff_adjustments_2024_2025.csv` and exclude non-scope municipal files (`harbor_ferry_boardings_2026.tsv`, `street_lighting_energy_2026.xlsx`, `transit_shelter_ad_revenue_2026.pdf`).

### Step 2: End-of-Cycle Winter Battery Discharge Reconstruction (R2 / S1 -> C1)
1. **Why Polled Troughs and Phase-Averaged OLS Fail:** Clock-hour polls in `fleet_battery_telemetry_2026.csv` ({ps['telemetry_polls']:,} polls) capture buses mid-cycle (`phi = cycle_elapsed_min / cycle_duration_min` in 0.05 to 0.88) before steep return-leg climbs and winter cabin heating accelerate discharge. Evaluated on late-phase cold telemetry (`phi >= {wm['f1_phi_cut']:.2f}`, `ambient_temp_c <= {wm['f1_temp_cut']:.1f} C`), direct observed corridor means (`F1 = {fal['direct']['f1_pp']:.3f} pp`) and phase-averaged OLS (`F1 = {fal['rigorous']['f1_pp']:.3f} pp`, {wm['f1_rig_ratio']:.1f} times worse than validated) severely understate steep long-cycle LIND-02 (dropping it to SEK {rt['S1_lost']['members']['LIND-02']:.2f} M).
2. **Blind Convex Cycle-Phase Fit & Winter Evaluation:** Fit `SoC_drop = (c0 + c1 * max(0, 14 - T) + c2 * grade * load) * (cycle_min / 60) * phi^beta` across all {ps['telemetry_polls']:,} polls, recovering `c0 = {s1p['c0']:.3f}`, `c1 = {s1p['c1']:.3f}`, `c2 = {s1p['c2']:.3f}`, `beta = {s1p['beta']:.3f}` (`F1 = {fal['golden']['f1_pp']:.3f} pp`). Evaluating full cycle completion (`phi = 1.0`) at Standard Section 2.1 winter design temperature ({wm['winter_temp_c']:.1f} C), {wm['soc_dep_pct']:.1f}% departure SoC, and {wm['buffer_pp']:.1f} pp thermal buffer yields network **C1 = SEK {fig['c1_cycle_deficit_value']:.2f} M** (LIND-02 SEK {rmap['LIND-02']['battery_relief_sek_m']:.2f} M).

### Step 3: Right-Censored Covariate Substation Slippage Modeling (R3 / S2 -> C2)
1. **Why Face-Value Schedules and Pooled Averages Fail:** Evaluated on completed projects at or above the {wm['f2_trench_pctl']}th trenching-length percentile of all {ps['substation_works_rows']} works, taking planned 2027 commissioning months at face value (`F2 = {fal['direct']['f2_mo']:.3f} months`) or applying one pooled delay across completed projects (`F2 = {fal['rigorous']['f2_mo']:.3f} months`, {wm['f2_rig_ratio']:.1f} times worse than validated) ignores both right-censored ongoing 2026 works and severe trenching, heritage-permit, high-voltage, and queue-depth slippage, falsely inflating PART-06 to SEK {rt['S2_lost']['members']['PART-06']:.2f} M.
2. **Right-Censored Log-Normal AFT MLE:** Fit right-censored log-normal AFT MLE across all {ps['substation_works_rows']} municipal works ({ps['censored_ongoing_works']} censored), recovering `beta_trench = {s2p['beta'][1]:.3f}`, `beta_heritage = {s2p['beta'][2]:.3f}`, `beta_hi_kv = {s2p['beta'][3]:.3f}`, `beta_queue = {s2p['beta'][4]:.3f}`, `sigma = {s2p['sig']:.3f}` (`F2 = {fal['golden']['f2_mo']:.3f} months`). Computing expected slippage and active 2027 service fraction `max(0, (12 - eff_month) / 12)` across all seven corridors yields **C2 = SEK {fig['c2_slippage_adjusted_elec']:.2f} M** (reducing PART-06 electrification credit to SEK {rmap['PART-06']['substation_elec_sek_m']:.2f} M).

### Step 4: Single-Reader Pilot Decomposition & Channel Elasticity Bridge (R4 / S3 -> C3)
1. **Why Total-Ridership Pilot DiD and Uniform-Elasticity Scaling Fail:** During the 2026 pilot, legacy clearing gateways applied the {wm['rollout_disc_pct']:.1f}% transfer discount strictly to `SMART_CARD` readers, leaving `MOBILE_APP` and `EMPLOYER_PASS` riders untreated. Corridor total-ridership seasonal OLS (`F3 = {fal['direct']['f3_dlogq']:.5f} dlogQ`, {wm['f3_rig_ratio']:.1f} times worse than validated) and applying the `SMART_CARD` pilot elasticity uniformly across all three channels (dropping HAGA-01 to SEK {rt['ofs_S3']['members']['HAGA-01']:.2f} M; literal `1 / share_card` total-ridership gross-up yields an even lower value) miss divergent channel price elasticities.
2. **Blind Seasonal SMART_CARD Estimation & Tariff Elasticity Bridge:** Estimate each corridor's `SMART_CARD` elasticity via blind harmonic seasonal log-regression across the {wm['weeks_per_year']} weeks of 2026 (`e_card_HAGA = {s3p['e_card_hat']['HAGA-01']:.3f}`), then estimate relative channel multipliers from `regional_tariff_adjustments_2024_2025.csv`, recovering `MOBILE_APP = {s3p['mult_hat'][1]:.3f} times` and `EMPLOYER_PASS = {s3p['mult_hat'][2]:.3f} times` `SMART_CARD` (`F3 = {fal['golden']['f3_dlogq']:.5f} dlogQ`). Weighting by non-pilot 2026 baseline channel shares under the {wm['rollout_disc_pct']:.1f}% all-channel rollout yields **C3 = SEK {fig['c3_all_channel_mode_value']:.2f} M** (HAGA-01 mode-shift SEK {rmap['HAGA-01']['fare_mode_shift_sek_m']:.2f} M).

### Step 5: Capital Allocation Synthesis, Validation, and Why No Rival Call Survives (R5-R8)
Combining all three streams under Standard KMMA-CAP-2027 yields **Total Network Relief Value SEK {fig['total_network_value_m']:.2f} M**, classifying ANGE-05 (SEK {rmap['ANGE-05']['total_relief_value_sek_m']:.2f} M), HAGA-01 (SEK {rmap['HAGA-01']['total_relief_value_sek_m']:.2f} M), and LIND-02 (SEK {rmap['LIND-02']['total_relief_value_sek_m']:.2f} M) into Full Conversion (**SEK {fig['tier2_capex_sek_m']:.2f} M** capex), MOLO-03 (SEK {rmap['MOLO-03']['total_relief_value_sek_m']:.2f} M), FRID-04 (SEK {rmap['FRID-04']['total_relief_value_sek_m']:.2f} M), and PART-06 (SEK {rmap['PART-06']['total_relief_value_sek_m']:.2f} M) into Standard Upgrade (**SEK {wm['std_upgrade_capex_sek_m']:.2f} M** capex), and TORSL-07 (SEK {rmap['TORSL-07']['total_relief_value_sek_m']:.2f} M) into Defer to 2028 (SEK 0.00 M). Every corridor sits at least SEK {wm['min_boundary_margin']:.2f} M from its nearest funding threshold ({wm['tier_std_min']:.1f} or {wm['tier_full_min']:.1f} M), all {wm['variant_count']} blind estimation variants and all {wm['perturbation_count']} +/-{wm['perturbation_pct']}% parameter perturbations preserve the identical tier set, and every shortcut or over-correction fails native-unit historical falsification by {fal['over_all']['composite']:.2f} times to {fal['direct']['composite']:.2f} times.
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt.strip() + "\n")
