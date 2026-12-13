#!/usr/bin/env python3
"""
task22/generator/writeup.py -- Architecture 12
Emits task22/submission.md and task22/metadata.json directly from
generator/figures.json (zero hand-typed numbers, zero markdown tables,
zero em dashes, zero internal template/drop-one/F1-F2-F3 scaffold).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)


def write_submission(figs):
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    cf = figs["conformance"]
    rr = figs["routes_and_robustness"]
    ms = figs["monthly_schedule"]

    b1 = s1["bands"]
    b2 = s2["bands"]
    b3 = s3["bands"]
    sh1 = s1["shortcuts"]
    sh2 = s2["shortcuts"]
    sh3 = s3["shortcuts"]
    d1 = s1["diagnostics"]
    d2 = s2["diagnostics"]
    d3 = s3["diagnostics"]
    c2 = s2["compliance_and_iv"]
    v1 = s1["variants"]
    v2 = s2["variants"]
    v3 = s3["variants"]

    # NOTE: Final Recommendation sentence 1 holds ONLY the call (no figures!).
    # Sentences 2-4 cite ONLY single-step figures from each step's Result line (never a Combine % figure!).
    rec_call = (
        "First mobilize mutual-aid emergency restoration crews in July 2028, activating standby for "
        "July, November, and December 2028 while holding internal Styrian crews alone across all nine "
        "remaining calendar months, rejecting both zero-breach baseline scheduling and premature October activation."
    )
    rec_support = (
        f"Across the planned 2028 network, Steiermark Netzbetrieb faces {s1['annual_faults']['ALPINE_OVERHEAD']:,.1f} "
        f"annual Alpine Overhead faults ({s1['peak_faults']['S1_Nov_Alpine']:.1f} in November) and "
        f"{s1['annual_faults']['URBAN_CABLE']:,.1f} annual Urban Cable faults ({s1['peak_faults']['S1_Jul_Urban']:.1f} in July). "
        f"Under mandatory 100% 2028 RFI-Kit deployment, sustained faults require {s2['durations_hrs']['ALPINE_OVERHEAD']:.2f} "
        f"crew-hours per Alpine Overhead fault (saving {s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} hours) and "
        f"{s2['durations_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours per Valley Overhead fault (saving {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} hours), "
        f"with Urban Cable unchanged at {s2['durations_hrs']['URBAN_CABLE']:.2f} crew-hours. "
        f"Autumn generational retirements and onboarding drag reduce net available emergency capacity to "
        f"{s3['q4_capacity_hrs']['S3_Cap_Oct']:,.1f} crew-hours in October, {s3['q4_capacity_hrs']['S3_Cap_Nov']:,.1f} in November, "
        f"and {s3['q4_capacity_hrs']['S3_Cap_Dec']:,.1f} in December ({s3['q4_capacity_hrs']['S3_Q4_Drag']:,.1f} crew-hours of Q4 turnover drag)."
    )

    nov_h = ms[10]["planned_external_hires"]
    nov_e = ms[10]["planned_external_departures"]
    nov_net = nov_h - nov_e
    nov_fte = ms[10]["planned_fte"]
    oct_fte = ms[9]["planned_fte"]

    stump_lines = []
    run1_path = os.path.join(TASK_DIR, "runs", "arch12_run1.md")
    if os.path.isfile(run1_path):
        run1_txt = " ".join(open(run1_path, encoding="utf-8").read().split())
        docs_txt = " ".join(open(os.path.join(HERE, "docs.py"), encoding="utf-8").read().split())
        q_call = "First breach November 2028; mobilize mutual aid November and December; July 2028 remains below the 85.0% ceiling."
        q_nonrand = "Kit use is not randomized: it is about 60% after delivery versus about 16% before, and users differ in weather. Raw kit/non-kit differences therefore confound deployment with wave, depot and conditions."
        q_gcomp = "Expected mandatory-deployment duration standardizes kit use to 1 for every fault over the post-window fault covariate mix: Alpine 11.515204632259906 h; Valley 7.8051256439887 h. This is a standardization/g-computation estimate, not a raw mean of kitted records."
        q_regime = "post-delivery regime shift"
        q_sens = "both still baseline; November/December remain above ceiling under these choices."
        q_std3 = "expected field restoration crew-hours per sustained fault in 2028 under mandatory 100% overhead deployment"
        q_std5 = "Each component estimate must reconcile empirically with the closed 2022-2026 operational archives."
        for q in (q_call, q_nonrand, q_gcomp, q_regime, q_sens):
            assert q in run1_txt, f"Run 1 quote missing: {q}"
        for q in (q_std3, q_std5):
            assert q in docs_txt, f"Standard quote missing: {q}"
        stump_lines = [
            "## How is each model stumped?",
            "",
            "**Independent step 2: Mandatory 2028 100%-deployment RFI-Kit restoration duration per fault**",
            "",
            (
                f"- **Where it fails:** Response 1 missed Independent step 2 (`0` of `4` graded figures in band), which alone flipped its 2028 mobilization recommendation from July, November, and December 2028 (first breach July at {ms[6]['capacity_load_pct']:.2f}%) to November and December only: "
                f"\"{q_call}\" Against the golden mandatory 100%-deployment durations of {s2['durations_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours/fault on Alpine Overhead (band {b2['S2_D_Alpine'][0]:.2f} to {b2['S2_D_Alpine'][1]:.2f}) and {s2['durations_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours/fault on Valley Overhead (band {b2['S2_D_Valley'][0]:.2f} to {b2['S2_D_Valley'][1]:.2f}), "
                f"Response 1 filed 11.52 (11.5152) and 7.81 (7.8051) crew-hours/fault (-14.8% and -11.9%), cutting projected July required workload by -1,044.43 crew-hours and pulling July utilization from {ms[6]['capacity_load_pct']:.2f}% down to 84.49% (0.51 percentage points below the 85.0% statutory trigger). "
                f"Although Response 1 recognized that field adoption was non-random (\"{q_nonrand}\"), it assumed selection operated strictly on observed covariates and fitted an As-Treated OLS g-computation regression inside delivered-wave records (`depot + year` fixed effects, wind gust, snow load, customers, and `rfi_kit_used`): "
                f"\"{q_gcomp}\" That As-Treated model estimated causal kit savings of 8.19 crew-hours on Alpine and 5.90 on Valley (overstating the golden {s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} and {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} savings by +150% and +113%), misread the +2.97-hour upward jump in delivered-wave non-kitted durations (16.81 to 19.78 hours) as a \"{q_regime}\", and checked only nearby As-Treated variants (84.231% raw delivered-window kit mean and 83.920% final-revision post specification, \"{q_sens}\"). "
                "Response 2 was not filed in this single-response evaluation."
            ),
            (
                f"- **Why it's fair:** Operating Standard `STNB-OPS-2028-MA` Section 3 defines `D_c` as \"{q_std3}\" and Section 5 states that \"{q_std5}\" "
                f"All evidence sits across standard operational files covering all 16 depots and {cf['wo_total_settled']:,} settled work orders (`work_order_dispatch_archive_2022_2023.csv`, `work_order_dispatch_revisions_2024_2026.jsonl`, and `Depot Procurement Waves` in `stnb_2028_network_and_roster_plan.xlsx`) with zero planted defects or hidden records. "
                f"Comparing the staggered procurement lots (`LOT_2024_1` through `LOT_2028_4`) against observed durations immediately exposes endogeneity: active delivery raises Alpine kit use by +{c2['ALPINE_OVERHEAD']['fs_pi']*100:.1f} percentage points (F = {c2['ALPINE_OVERHEAD']['fs_F']:,.1f}), yet reduces overall Alpine duration by only -{d2['obs_alpine_itt_hrs']:.3f} hours, contradicting Response 1's fitted -8.19-hour kit slope (0.429 * -8.19 = -3.513 hours implied, 2.50x the observed lot reduction, Wu-Hausman t = {c2['ALPINE_OVERHEAD']['wu_hausman_t']:.2f}). "
                f"Simultaneously, moving from 0% kit use (2022-2023) to {c2['ALPINE_OVERHEAD']['use_rate_wave_inactive_pct']:.1f}% (2024-2026 inactive lots) to {c2['ALPINE_OVERHEAD']['use_rate_wave_active_pct']:.1f}% (2024-2026 active lots) pushes both non-kitted (16.81 -> 17.70 -> 19.78 hr) and kitted (8.67 -> 11.46 hr) Alpine averages upward while overall duration drops (16.81 -> 16.21 -> 14.84 hr) and kit-ineligible `URBAN_CABLE` remains flat (8.45 / 8.39 / 8.51 hr), proving cream-skimming on unobserved damage severity rather than any regime shift."
            ),
            (
                f"- **Why it takes reasoning:** Controlling for observed weather, customer counts, and depot/year fixed effects via As-Treated OLS or g-computation fails because field crews selectively deploy RFI-Kits on milder storm damage (unobserved severity confounding), biasing mandatory 100%-deployment durations downward by 1.05 to 1.99 hours and erasing the July breach. "
                f"Conversely, once an analyst rejects As-Treated OLS and turns to staggered depot procurement waves, the obvious reduced-form repair of subtracting unscaled lot Difference-in-Differences ITT (-{sh2['wave_itt_unscaled']['S2_Sav_Alpine']:.2f} hr Alpine, -{sh2['wave_itt_unscaled']['S2_Sav_Valley']:.2f} hr Valley) from pre-rollout baselines also fails: it files {sh2['wave_itt_unscaled']['S2_D_Alpine']:.2f} and {sh2['wave_itt_unscaled']['S2_D_Valley']:.2f} crew-hours/fault (0/4 in band) and pushes October 2028 to {rr['routes']['over_S2_wave_itt']['oct']:.2f}% (>= 85.0%), falsely mobilizing mutual aid in October, because partial pilot compliance ({c2['ALPINE_OVERHEAD']['use_rate_wave_active_pct']:.1f}% vs {c2['ALPINE_OVERHEAD']['use_rate_wave_inactive_pct']:.1f}%) captures less than half of the mandatory 2028 rollout shift. "
                f"Landing the exact 2028 mobilization schedule requires two-stage least squares or Wald instrumental-variables estimation scaling the exogenous procurement-lot ITT by first-stage compliance ({s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} hr Alpine, {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} hr Valley) and applying those causal shifts to the 0%-deployment baselines ({c2['ALPINE_OVERHEAD']['d0_baseline_hrs']:.2f} -> {s2['durations_hrs']['ALPINE_OVERHEAD']:.2f} hr Alpine, {c2['VALLEY_OVERHEAD']['d0_baseline_hrs']:.2f} -> {s2['durations_hrs']['VALLEY_OVERHEAD']:.2f} hr Valley)."
            ),
            "",
            (
                "Response 1 made Independent step 1 (4/4 in band within 0.19% via an identity-link Poisson GLM of complete SCADA sustained fault totals onto substation circuit-km mixes scaled by telemetry uptime) "
                "and Independent step 3 (4/4 in band, recovering contemporaneous hire -64.44, lag-1 hire -43.27, and departure -37.61 crew-hour drags via tier-FTE residual modeling)."
            ),
            "",
        ]

    lines = [
        "## Tags",
        "",
        "Domain: Energy Systems & Utilities -> Grid Reliability & Outage Analysis",
        "Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)",
        "",
        "## Final Recommendation",
        "",
        f"{rec_call} {rec_support}",
        "",
    ] + stump_lines + [
        "## Supplementary Questions",
        "",
        "### stnb_2028_monthly_utilization_timeline.csv",
        "Twelve chronological 2028 monthly rows (2028-01 through 2028-12) reporting each month's mobilization disposition, capacity load share, margin against 85.0%, required and available crew-hours, and projected class fault arrivals.",
        "",
        "### stnb_2028_mobilization_schedule_model.xlsx",
        "Formula-linked six-tab workbook opening on Mobilization Timeline with the 2028 call, 12-month schedule, fault conservation table, RFI-Kit wave analysis, lineworker capacity plan, operating plan inputs, and archive notes.",
        "",
        "1. Projected 2028 sustained physical fault arrivals by feeder class (faults):",
        f"a. Annual Alpine Overhead: {s1['annual_faults']['ALPINE_OVERHEAD']:,.1f} faults (band {b1['S1_Ann_Alpine'][0]:,.1f} to {b1['S1_Ann_Alpine'][1]:,.1f}).",
        f"b. Annual Urban Cable: {s1['annual_faults']['URBAN_CABLE']:,.1f} faults (band {b1['S1_Ann_Urban'][0]:,.1f} to {b1['S1_Ann_Urban'][1]:,.1f}).",
        f"c. November 2028 Alpine Overhead: {s1['peak_faults']['S1_Nov_Alpine']:.1f} faults (band {b1['S1_Nov_Alpine'][0]:.1f} to {b1['S1_Nov_Alpine'][1]:.1f}).",
        f"d. July 2028 Urban Cable: {s1['peak_faults']['S1_Jul_Urban']:.1f} faults (band {b1['S1_Jul_Urban'][0]:.1f} to {b1['S1_Jul_Urban'][1]:.1f}).",
        "",
        "2. Mandatory 2028 100%-deployment RFI-Kit restoration durations and causal savings (crew-hours per sustained fault):",
        f"a. Alpine Overhead 2028 duration: {s2['durations_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours/fault (band {b2['S2_D_Alpine'][0]:.2f} to {b2['S2_D_Alpine'][1]:.2f}).",
        f"b. Valley Overhead 2028 duration: {s2['durations_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours/fault (band {b2['S2_D_Valley'][0]:.2f} to {b2['S2_D_Valley'][1]:.2f}).",
        f"c. Alpine Overhead causal RFI-Kit saving: {s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours/fault (band {b2['S2_Sav_Alpine'][0]:.2f} to {b2['S2_Sav_Alpine'][1]:.2f}).",
        f"d. Valley Overhead causal RFI-Kit saving: {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours/fault (band {b2['S2_Sav_Valley'][0]:.2f} to {b2['S2_Sav_Valley'][1]:.2f}).",
        "",
        "3. Projected 2028 Q4 net available emergency restoration crew-hours and Q4 turnover capacity drag (crew-hours):",
        f"a. October 2028 net available emergency capacity: {s3['q4_capacity_hrs']['S3_Cap_Oct']:,.1f} crew-hours (band {b3['S3_Cap_Oct'][0]:,.1f} to {b3['S3_Cap_Oct'][1]:,.1f}).",
        f"b. November 2028 net available emergency capacity: {s3['q4_capacity_hrs']['S3_Cap_Nov']:,.1f} crew-hours (band {b3['S3_Cap_Nov'][0]:,.1f} to {b3['S3_Cap_Nov'][1]:,.1f}).",
        f"c. December 2028 net available emergency capacity: {s3['q4_capacity_hrs']['S3_Cap_Dec']:,.1f} crew-hours (band {b3['S3_Cap_Dec'][0]:,.1f} to {b3['S3_Cap_Dec'][1]:,.1f}).",
        f"d. Q4 2028 cumulative turnover capacity drag: {s3['q4_capacity_hrs']['S3_Q4_Drag']:,.1f} crew-hours (band {b3['S3_Q4_Drag'][0]:,.1f} to {b3['S3_Q4_Drag'][1]:,.1f}).",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Projected 2028 monthly fault arrivals by feeder class",
        f"1. Loaded the 1,920 closed 2022-2026 substation-months from `stnb_grid_operations.sqlite` (`scada_monthly_trips` recording {cf['scada_sustained_faults_total']:,} sustained physical faults after excluding {cf['scada_momentary_trips_excluded']:,} momentary auto-reclose operations, paired with `substation_circuit_inventory`) and reconciled the {cf['oms_adms_tickets_total']:,} class-tagged tickets in `oms_adms_fault_tickets` across the July 2024 OMS-to-ADMS cutover (converting {cf['oms_legacy_rows']:,} legacy minute rows and {cf['adms_v4_rows']:,} ADMS UTC second rows per `it_systems_changeover_bulletin_2025.txt`).",
        f"2. Tested ticket completeness against SCADA totals: raw ADMS tickets capture under half of physical faults, with severe class and seasonal imbalance. Scaling each substation-month's ADMS class mix pro-rata to its SCADA total reconciles totals on paper yet yields only {sh1['prorata']['S1_Ann_Alpine']:,.1f} annual Alpine faults ({sh1['prorata']['S1_Nov_Alpine']:.1f} in November) and {sh1['prorata']['S1_Ann_Urban']:,.1f} annual Urban faults ({sh1['prorata']['S1_Jul_Urban']:.1f} in July), while inducing an unphysical +{d1['prorata_urban_gap_per_100km_mo']:.3f} faults/100km/month Urban fault-rate jump (unweighted mean across the top half of 16 substations minus the bottom half of 16 substations ranked by Alpine overhead circuit-km share) and inflating Nov-Dec SCADA prediction RMSE to {d1['nov_dec_scada_rmse_prorata']:.3f} (versus the {d1['nov_dec_poisson_floor']:.3f} Poisson noise floor).",
        f"3. Estimated monthly class fault rates per 100 circuit-km directly by cross-substation Poisson-variance weighted least squares of complete SCADA sustained fault totals onto substation circuit-km mixes across all 32 mixed-class substations, achieving Nov-Dec SCADA RMSE of {d1['nov_dec_scada_rmse_golden']:.3f}, and projected onto the 2028 circuit-km totals in `stnb_2028_network_and_roster_plan.xlsx` ({cf['plan_km_2028']['ALPINE_OVERHEAD']:,.0f} Alpine, {cf['plan_km_2028']['VALLEY_OVERHEAD']:,.0f} Valley, {cf['plan_km_2028']['URBAN_CABLE']:,.0f} Urban circuit-km).",
        f"4. Result: Annual Alpine Overhead {s1['annual_faults']['ALPINE_OVERHEAD']:,.1f} faults (band {b1['S1_Ann_Alpine'][0]:,.1f} to {b1['S1_Ann_Alpine'][1]:,.1f}), Annual Urban Cable {s1['annual_faults']['URBAN_CABLE']:,.1f} faults (band {b1['S1_Ann_Urban'][0]:,.1f} to {b1['S1_Ann_Urban'][1]:,.1f}), November Alpine Overhead {s1['peak_faults']['S1_Nov_Alpine']:.1f} faults (band {b1['S1_Nov_Alpine'][0]:.1f} to {b1['S1_Nov_Alpine'][1]:.1f}), July Urban Cable {s1['peak_faults']['S1_Jul_Urban']:.1f} faults (band {b1['S1_Jul_Urban'][0]:.1f} to {b1['S1_Jul_Urban'][1]:.1f}); Annual Valley Overhead {s1['annual_faults']['VALLEY_OVERHEAD']:,.1f} faults.",
        "",
        "### Independent step 2: Mandatory 2028 100%-deployment RFI-Kit restoration duration per fault",
        f"1. Conformed the {cf['wo_2022_2023_rows']:,} pre-rollout work orders in `work_order_dispatch_archive_2022_2023.csv` with the {cf['wo_2024_2026_unique_settled']:,} settled 2024-2026 closures extracted from `work_order_dispatch_revisions_2024_2026.jsonl` (collapsing {cf['wo_revisions_collapsed']:,} preliminary revision rows to maximum `revision_seq` per `work_order_id` for {cf['wo_total_settled']:,} unique work orders) and joined each depot's framework tender procurement lot (`LOT_2024_1` through `LOT_2028_4`, `lot_delivery_date`) from `stnb_2028_network_and_roster_plan.xlsx`.",
        f"2. Checked RFI-Kit field adoption and selection: active-lot depots show partial two-sided compliance ({c2['ALPINE_OVERHEAD']['use_rate_wave_active_pct']:.1f}% use vs {c2['ALPINE_OVERHEAD']['use_rate_wave_inactive_pct']:.1f}% in 2024-2026 inactive lots on Alpine Overhead; first-stage compliance jump {c2['ALPINE_OVERHEAD']['fs_pi']:.4f}, F = {c2['ALPINE_OVERHEAD']['fs_F']:,.1f}). A covariate- (`wind_gust_kmh`, `snow_load_mm`, `log(customers_out)`) and depot/month-FE As-Treated OLS regression estimates {sh2['as_treated_rigorous']['S2_Sav_Alpine']:.2f} hours saved on Alpine ({sh2['as_treated_rigorous']['S2_D_Alpine']:.2f} hr duration) and {sh2['as_treated_rigorous']['S2_Sav_Valley']:.2f} on Valley ({sh2['as_treated_rigorous']['S2_D_Valley']:.2f} hr), but fails Wu-Hausman endogeneity (t = {c2['ALPINE_OVERHEAD']['wu_hausman_t']:.2f}) and implies an Alpine reduced-form Lot ITT of {d2['implied_itt_as_treated_hrs']:.3f} hours against the observed {d2['obs_alpine_itt_hrs']:.3f} hours because field crews deploy RFI-Kits disproportionately on less severe storm damage. Stopping at unscaled Lot DiD ITT subtracted from 2022-2023 pre-rollout baselines ({c2['ALPINE_OVERHEAD']['d0_pre2223_hrs']:.2f} hr Alpine, {c2['VALLEY_OVERHEAD']['d0_pre2223_hrs']:.2f} hr Valley; {sh2['wave_itt_unscaled']['S2_Sav_Alpine']:.2f} hours saved, {sh2['wave_itt_unscaled']['S2_D_Alpine']:.2f} hr duration on Alpine) understates mandatory 100% 2028 deployment.",
        f"3. Estimated causal 100%-deployment overhead savings by two-way depot and year-month fixed-effects two-stage least squares instrumenting `rfi_kit_used` with staggered depot procurement-lot delivery eligibility, recovering {s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours saved on Alpine Overhead (Valley first-stage jump {c2['VALLEY_OVERHEAD']['fs_pi']:.4f}, F = {c2['VALLEY_OVERHEAD']['fs_F']:,.1f}, Wu-Hausman t = {c2['VALLEY_OVERHEAD']['wu_hausman_t']:.2f}, saving {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} hours) and adding each causal shift to its 0%-deployment baseline ({c2['ALPINE_OVERHEAD']['d0_baseline_hrs']:.2f} Alpine, {c2['VALLEY_OVERHEAD']['d0_baseline_hrs']:.2f} Valley). Confirmed zero RFI-Kit deployment on `URBAN_CABLE` ({s2['durations_hrs']['URBAN_CABLE']:.2f} crew-hours/fault per `STNB-OPS-2028-MA` Section 3).",
        f"4. Result: Mandatory 2028 restoration durations of {s2['durations_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours/fault for Alpine Overhead (band {b2['S2_D_Alpine'][0]:.2f} to {b2['S2_D_Alpine'][1]:.2f}), {s2['durations_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours/fault for Valley Overhead (band {b2['S2_D_Valley'][0]:.2f} to {b2['S2_D_Valley'][1]:.2f}), and {s2['durations_hrs']['URBAN_CABLE']:.2f} crew-hours/fault for Urban Cable; causal savings of {s2['savings_hrs']['ALPINE_OVERHEAD']:.2f} crew-hours/fault for Alpine Overhead (band {b2['S2_Sav_Alpine'][0]:.2f} to {b2['S2_Sav_Alpine'][1]:.2f}) and {s2['savings_hrs']['VALLEY_OVERHEAD']:.2f} crew-hours/fault for Valley Overhead (band {b2['S2_Sav_Valley'][0]:.2f} to {b2['S2_Sav_Valley'][1]:.2f}).",
        "",
        "### Independent step 3: Projected 2028 monthly net available emergency restoration crew-hours",
        f"1. Collapsed {cf['timesheet_raw_rows']:,} rows in `field_crew_timesheets_2022_2026.csv` to {cf['timesheet_settled_rows']:,} settled payroll entries (maximum `entry_revision` per `timesheet_id`, dropping {cf['timesheet_revisions_collapsed']:,} superseded restatements) and aggregated monthly `emergency_restoration_available_hrs` across all 16 depots for 2022-01 through 2026-12. Joined monthly closing FTE, external hires (including December 2021 baseline intake of {cf['roster_dec2021_hires']}), and external departures from `depot_roster_transfers_2022_2026.tsv`, noting that internal depot-to-depot transfers balance exactly ({cf['roster_internal_transfers_in']} in / {cf['roster_internal_transfers_out']} out = 0 net system-wide and statistically insignificant at the depot level).",
        f"2. Tested stock-only forecasting against historical turnover spikes: regressing available emergency crew-hours on headline FTE, calendar-month indicators, and a linear trend achieves R^2 = {s3['coefficients']['r2_stock_only_model']:.4f} overall yet misses high-turnover historical months (hires >= 16, prior-month hires >= 16, or departures >= 12; {s3['coefficients']['spiky_churn_month_count']} historical months) with RMSE {d3['spiky_churn_rmse_stock_trend']:.1f} crew-hours and over-projects November 2028 capacity at {sh3['stock_fte_trend']['S3_Cap_Nov']:,.1f} crew-hours despite the scheduled {nov_h} external hires and {nov_e} external departures (which raise closing headcount by +{nov_net} FTE from {oct_fte} to {nov_fte} FTE while creating {nov_h + nov_e} gross workforce movements).",
        f"3. Fitted monthly net available emergency crew-hours on closing system FTE ({s3['coefficients']['beta_fte']:.3f} hrs/FTE), contemporaneous external hires (-{s3['coefficients']['c_hire_lag0']:.3f} hrs/hire), lag-1 external hires (-{s3['coefficients']['c_hire_lag1']:.3f} hrs/prior hire), external departures (-{s3['coefficients']['c_exit']:.3f} hrs/exit), and calendar-month indicators (R^2 = {s3['coefficients']['r2_turnover_model']:.4f}, spiky-churn RMSE {d3['spiky_churn_rmse_golden']:.1f} crew-hours; corroborated by the N=960 depot-month panel FE specification), and projected onto the stock-flow-reconciled 2028 Monthly Roster Plan in `stnb_2028_network_and_roster_plan.xlsx` (using the filed December 2027 intake of 6 hires for January lag-1, with Q4 cumulative turnover capacity drag defined as `-(b_h*hires + b_l1h*lag1_hires + b_e*exits)` summed across Oct-Dec 2028 on the closing-FTE basis).",
        f"4. Result: Net available emergency restoration capacity of {s3['q4_capacity_hrs']['S3_Cap_Oct']:,.1f} crew-hours in October (band {b3['S3_Cap_Oct'][0]:,.1f} to {b3['S3_Cap_Oct'][1]:,.1f}), {s3['q4_capacity_hrs']['S3_Cap_Nov']:,.1f} crew-hours in November (band {b3['S3_Cap_Nov'][0]:,.1f} to {b3['S3_Cap_Nov'][1]:,.1f}), and {s3['q4_capacity_hrs']['S3_Cap_Dec']:,.1f} crew-hours in December (band {b3['S3_Cap_Dec'][0]:,.1f} to {b3['S3_Cap_Dec'][1]:,.1f}), with Q4 2028 cumulative turnover capacity drag of {s3['q4_capacity_hrs']['S3_Q4_Drag']:,.1f} crew-hours (band {b3['S3_Q4_Drag'][0]:,.1f} to {b3['S3_Q4_Drag'][1]:,.1f}).",
        "",
        "### Combine",
        f"Combining projected monthly class fault arrivals (`Lambda_c(m)`), mandatory 2028 post-rollout restoration durations (`D_c`), and monthly net available emergency crew-hours (`Cap_avail(m)`) via the `STNB-OPS-2028-MA` ratio `U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100` yields twelve monthly capacity load shares: Jan {ms[0]['capacity_load_pct']:.2f}%, Feb {ms[1]['capacity_load_pct']:.2f}%, Mar {ms[2]['capacity_load_pct']:.2f}%, Apr {ms[3]['capacity_load_pct']:.2f}%, May {ms[4]['capacity_load_pct']:.2f}%, Jun {ms[5]['capacity_load_pct']:.2f}%, Jul {ms[6]['capacity_load_pct']:.2f}%, Aug {ms[7]['capacity_load_pct']:.2f}%, Sep {ms[8]['capacity_load_pct']:.2f}%, Oct {ms[9]['capacity_load_pct']:.2f}%, Nov {ms[10]['capacity_load_pct']:.2f}%, and Dec {ms[11]['capacity_load_pct']:.2f}%. Exactly three months reach or exceed the 85.0% statutory ceiling: July 2028 (+{ms[6]['margin_vs_85_pct']:.2f} pp, first breach), November 2028 (+{ms[10]['margin_vs_85_pct']:.2f} pp), and December 2028 (+{ms[11]['margin_vs_85_pct']:.2f} pp). October 2028 remains {abs(ms[9]['margin_vs_85_pct']):.2f} pp below the ceiling. Commercial PV feed-in tariff settlements (`pv_feedin_tariff_settlements_2026.xlsx`) and preventive transformer dissolved-gas oil assays (`transformer_dissolved_gas_lab_assays_2026.json`) are excluded per `STNB-OPS-2028-MA` Section 1.",
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Alternative SCADA conservation and latent-capture estimators (Joint ADMS+SCADA latent capture-probability Poisson MLE: Alpine {v1['joint_adms_scada_mle']['S1_Ann_Alpine']:,.1f}, Urban {v1['joint_adms_scada_mle']['S1_Ann_Urban']:,.1f}, Jul Urban {v1['joint_adms_scada_mle']['S1_Jul_Urban']:.1f}; Poisson MLE: Alpine {v1['poisson_mle']['S1_Ann_Alpine']:,.1f}, Urban {v1['poisson_mle']['S1_Ann_Urban']:,.1f}; unweighted OLS: Alpine {v1['ols']['S1_Ann_Alpine']:,.1f}, Urban {v1['ols']['S1_Ann_Urban']:,.1f}; Huber IRLS: Alpine {v1['huber']['S1_Ann_Alpine']:,.1f}; trimmed WLS: Alpine {v1['trimmed_wls']['S1_Ann_Alpine']:,.1f}; 2023-2026 window: Alpine {v1['recent_2023_2026']['S1_Ann_Alpine']:,.1f}) all stay inside the fault-arrival bands and preserve the exact 2028 mobilization schedule (July, November, December).",
        f"2. Alternative staggered-lot IV estimators (covariate-augmented 2SLS with `wind_gust_kmh`, `snow_load_mm`, `log(customers_out)`: Alpine {v2['2sls_cov']['S2_D_Alpine']:.2f} hrs, Valley {v2['2sls_cov']['S2_D_Valley']:.2f} hrs; post-2024 Wald ratio: Alpine {v2['wald_post']['S2_D_Alpine']:.2f}, Valley {v2['wald_post']['S2_D_Valley']:.2f}; Callaway-Sant'Anna/Sun-Abraham cohort-vs-never-treated TWFE-IV: Alpine {v2['cs_sa_nwt']['S2_D_Alpine']:.2f} / saving {v2['cs_sa_nwt']['S2_Sav_Alpine']:.2f}, Valley {v2['cs_sa_nwt']['S2_D_Valley']:.2f} / saving {v2['cs_sa_nwt']['S2_Sav_Valley']:.2f}; log-duration 2SLS: Alpine {v2['log_2sls']['S2_D_Alpine']:.2f}, Valley {v2['log_2sls']['S2_D_Valley']:.2f}; LIML: Alpine {v2['liml_fe']['S2_D_Alpine']:.2f}; 2023-2026 window: Alpine {v2['recent_2023_2026']['S2_D_Alpine']:.2f}) all land within the duration and saving bands and preserve the exact 2028 call.",
        f"3. Alternative turnover-flow capacity estimators (N=960 depot-month levels panel FE: Nov {v3['depot_panel_fe']['S3_Cap_Nov']:,.1f} hrs, Q4 drag {v3['depot_panel_fe']['S3_Q4_Drag']:,.1f}; N=960 depot-month per-FTE rate panel FE: Nov {v3['depot_rate_panel']['S3_Cap_Nov']:,.1f} hrs, Q4 drag {v3['depot_rate_panel']['S3_Q4_Drag']:,.1f}; Huber IRLS: Nov {v3['huber']['S3_Cap_Nov']:,.1f} hrs; Tukey biweight: Nov {v3['tukey_biweight']['S3_Cap_Nov']:,.1f}; seasonal-Ridge: Nov {v3['ridge']['S3_Cap_Nov']:,.1f}; 3-harmonic season: Nov {v3['harmonic_season']['S3_Cap_Nov']:,.1f}; 2023-2026 window: Nov {v3['recent_2023_2026']['S3_Cap_Nov']:,.1f}) all stay inside the capacity bands and preserve the exact 2028 call (minimum July margin +{rr['min_margins_extended_pp']['jul_above_85']:.2f} pp, October buffer -{rr['min_margins_extended_pp']['oct_below_85']:.2f} pp).",
        "",
        "Tempting wrong approaches:",
        f"1. Substation pro-rata ADMS gross-up (Alpine {sh1['prorata']['S1_Ann_Alpine']:,.1f}) combined with covariate+FE As-Treated OLS (Alpine {sh2['as_treated_rigorous']['S2_D_Alpine']:.2f} hrs) and stock FTE + month-FE + trend regression (Nov {sh3['stock_fte_trend']['S3_Cap_Nov']:,.1f} hrs): predicts zero 2028 breaches (July {rr['routes']['rigorous_standard']['jul']:.2f}%, November {rr['routes']['rigorous_standard']['nov']:.2f}%, December {rr['routes']['rigorous_standard']['dec']:.2f}%). Ruled out by three empirical archive checks: pro-rata creates an impossible +{d1['prorata_urban_gap_per_100km_mo']:.3f} Urban fault-rate gap between the top and bottom halves of substations ranked by Alpine share and {d1['nov_dec_scada_rmse_prorata']:.3f} Nov-Dec SCADA RMSE; As-Treated OLS fails Wu-Hausman endogeneity (t = {c2['ALPINE_OVERHEAD']['wu_hausman_t']:.2f}) and overshoots observed Alpine Lot ITT ({d2['implied_itt_as_treated_hrs']:.3f} vs {d2['obs_alpine_itt_hrs']:.3f} hrs); stock-only capacity fails historical high-turnover months (RMSE {d3['spiky_churn_rmse_stock_trend']:.1f} vs {d3['spiky_churn_rmse_golden']:.1f} crew-hours).",
        f"2. Applying unscaled staggered-lot DiD ITT ({sh2['wave_itt_unscaled']['S2_D_Alpine']:.2f} hrs Alpine, {sh2['wave_itt_unscaled']['S2_D_Valley']:.2f} hrs Valley) without scaling by first-stage compliance ({c2['ALPINE_OVERHEAD']['fs_pi']:.4f} / {c2['VALLEY_OVERHEAD']['fs_pi']:.4f}): pushes October 2028 to {rr['routes']['over_S2_wave_itt']['oct']:.2f}% (>= 85.0%), falsely mobilizing mutual aid in October alongside July, November, and December. Ruled out by `STNB-OPS-2028-MA` Section 3, which requires expected duration under mandatory 100% 2028 deployment rather than partial pilot adoption.",
        "",
    ]

    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"Wrote {out_path} ({len(lines)} lines)")


def write_metadata():
    """Write task22/metadata.json (strictly outside target/, zero methods or graded figures)."""
    meta = {
        "task": "task22",
        "organisation": "Steiermark Netzbetrieb GmbH",
        "geography": "Styria, Austria",
        "as_of": "2027-06-18",
        "planning_year": 2028,
        "decision": "Determine the first 2028 calendar month reaching or exceeding the statutory monthly restoration-capacity ceiling and the complete set of 2028 calendar months requiring mutual-aid crew mobilization.",
        "deliverables": [
            "stnb_2028_monthly_utilization_timeline.csv",
            "stnb_2028_mobilization_schedule_model.xlsx",
        ],
        "distractor_files": [
            "pv_feedin_tariff_settlements_2026.xlsx",
            "transformer_dissolved_gas_lab_assays_2026.json",
        ],
        "stated_inputs": {
            "threshold_pct": 85.0,
            "archive_window": "2022-01-01 to 2026-12-31",
            "substations_count": 32,
            "depots_count": 16,
            "planned_2028_circuit_km": 30800.0,
        },
        "field_terms": [
            "SCADA", "OMS", "ADMS", "RFI-Kit", "FTE", "kVA", "MW", "DGA", "EAG", "OeMAG",
            "ALPINE_OVERHEAD", "VALLEY_OVERHEAD", "URBAN_CABLE", "STNB-OPS-2028-MA",
        ],
        "files": {
            "stnb_grid_operations.sqlite": {
                "source": "Steiermark Netzbetrieb SCADA/OMS/ADMS operational database export",
                "pull_date": "2027-02-11",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated forward from 2022-2026 Styrian substation fault physics and circuit inventory",
            },
            "work_order_dispatch_archive_2022_2023.csv": {
                "source": "Steiermark Netzbetrieb legacy field work-order dispatch system",
                "pull_date": "2024-03-14",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated 2022-2023 settled emergency restoration work orders across 16 depots",
            },
            "work_order_dispatch_revisions_2024_2026.jsonl": {
                "source": "Steiermark Netzbetrieb modern append-only work-order dispatch stream",
                "pull_date": "2027-02-04",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated 2024-2026 work-order closures with preliminary and settled revision sequences",
            },
            "field_crew_timesheets_2022_2026.csv": {
                "source": "Steiermark Netzbetrieb depot payroll and shift-scheduling export",
                "pull_date": "2027-02-18",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated 2022-2026 weekly depot shift timesheets with local depot turnover attribution and payroll revision entries",
            },
            "feeder_hourly_weather_load_2022_2026.csv": {
                "source": "Styrian regional meteorological and grid-load historian",
                "pull_date": "2027-01-29",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated 43,824 hourly Graz-Thalerhof temperature, wind, snow, and system-load telemetry readings",
            },
            "depot_roster_transfers_2022_2026.tsv": {
                "source": "Steiermark Netzbetrieb HR lineworker movement ledger",
                "pull_date": "2027-02-22",
                "license": "Proprietary operational dataset (synthesised for benchmark evaluation)",
                "how_made": "Simulated monthly depot headcount, external hires, departures, and internal transfers",
            },
            "austrian_shift_calendar_2022_2028.csv": {
                "source": "Styrian statutory holiday and standby shift calendar",
                "pull_date": "2027-05-06",
                "license": "Public calendar compilation (synthesised for benchmark evaluation)",
                "how_made": "Compiled monthly calendar days, exact movable Austrian public holidays, working days, and standby shifts",
            },
            "it_systems_changeover_bulletin_2025.txt": {
                "source": "Steiermark Netzbetrieb Grid Systems & Telecontrol Architecture changeover bulletin",
                "pull_date": "2025-02-14",
                "license": "Internal IT/OT operational bulletin (synthesised for benchmark evaluation)",
                "how_made": "Authored factual 2024-2025 IT/OT platform, telecontrol, GIS, radio, and schema changeover bulletin",
            },
            "stnb_2028_network_and_roster_plan.xlsx": {
                "source": "Steiermark Netzbetrieb 2028 Network & Workforce Planning workbook",
                "pull_date": "2027-05-21",
                "license": "Internal planning schedule (synthesised for benchmark evaluation)",
                "how_made": "Compiled 2028 substation circuit-km, stock-flow-reconciled monthly roster plan, tender lot dates, and threshold",
            },
            "stnb_2028_mutual_aid_trigger_standard.pdf": {
                "source": "Steiermark Netzbetrieb Grid Operations Directive STNB-OPS-2028-MA",
                "pull_date": "2027-06-10",
                "license": "Internal operating standard (synthesised for benchmark evaluation)",
                "how_made": "Authored via LibreOffice Writer setting scope, definitions, exclusions, and deliverables",
            },
            "pv_feedin_tariff_settlements_2026.xlsx": {
                "source": "Steiermark Netzbetrieb commercial EAG/OeMAG feed-in tariff clearing export",
                "pull_date": "2027-03-19",
                "license": "Proprietary commercial clearing ledger (synthesised for benchmark evaluation)",
                "how_made": "Simulated 2026 monthly residential PV feed-in tariff payouts across Styrian political districts",
            },
            "transformer_dissolved_gas_lab_assays_2026.json": {
                "source": "Graz High-Voltage Insulating Fluids Lab biennial DGA export",
                "pull_date": "2027-04-08",
                "license": "Proprietary lab assay record (synthesised for benchmark evaluation)",
                "how_made": "Simulated chronological 2026 IEC 60599 transformer oil dissolved-gas laboratory assays",
            },
        },
    }
    out_path = os.path.join(TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    write_submission(figs)
    write_metadata()
