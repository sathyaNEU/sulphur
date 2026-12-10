#!/usr/bin/env python3
"""Emit ag_task5/submission.md strictly from figures.json in the 2026-12-07 approved house style (v5).

Rules enforced by construction:
- Zero markdown tables anywhere in submission.md.
- Figure-free 2-sentence Final Recommendation naming designations, all 3 primary risk channels,
  and rejected alternatives only.
- How is each model stumped? directly after Final Recommendation (single-response mode from
  runs/arch5_run1.md, naming missed hard steps with Where it fails / Why it's fair / Why it takes
  reasoning and verbatim quotes from Response 1).
- Supplementary Questions grouped under ### lpa_ergonomic_redesign_2027.xlsx with 3 single-step asks.
- Step-by-Step: Independent step 1, Independent step 2, Independent step 3 (zero cross-step references
  and zero R1/R2/R3 tokens inside steps), each ending on a Result: line, followed by Combine.
- Alternative Answers / Paths: 6 valid blind routes + 2 tempting wrong approaches on plain numbered lines.
- No Critical Components, zero em/en dashes.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIGURES_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")


def write_submission():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = fig["desc_order"]
    cells = fig["cells"]
    ctrl = fig["controls"]
    fp = fig["fitted_params"]
    fal = fig["falsification"]
    routes = fig["routes"]
    lat = fig["lattice"]
    vars_m = fig["variants"]
    red_list = fig["redesign_cells"]
    mon_list = fig["monitoring_cells"]
    red_txt = ", ".join(red_list[:-1]) + f", and {red_list[-1]}"
    mon_txt = ", ".join(mon_list[:-1]) + f", and {mon_list[-1]}"

    letters = "abcdefg"

    def _step_lines(rate_key, band_key):
        out = []
        for ch, c in zip(letters, order):
            rec = cells[c]
            out.append(
                f"   {ch}. {c} ({rec['cell_name']}): {rec[rate_key]:.2f} events per 1,000 operator-hours "
                f"(band {rec[band_key][0]:.2f} to {rec[band_key][1]:.2f})."
            )
        return "\n".join(out)

    s1p = fp["s1"]
    s2p = fp["s2"]
    s3p = fp["s3"]

    v_sep = vars_m["V_S1_sep_union"]
    v_clin = vars_m["V_S1_clinic_anchored"]
    v_sev = vars_m["V_S1_sev_invariance"]
    v_lm = vars_m["V_S1_linear_mix_cr"]
    v_lm_sep = vars_m["V_S1_linear_mix_sep"]
    v_km = vars_m["V_S2_badge_exit_km"]
    v_bkeom = vars_m["V_S2_badge_km_eom"]
    v_qwear = vars_m["V_S3_quad_wear"]
    v_spl = vars_m["V_S3_a8_spline"]
    v_bin8 = vars_m["V_S3_binned_a8"]
    v_pw90 = vars_m["V_S3_piecewise_90d"]
    v_j1 = vars_m["V_J1_chap_km_quad"]

    r_rig = routes["rigorous"]
    r_dir = routes["direct"]
    r_ofs1 = routes["ofs_S1"]
    r_ofs2 = routes["ofs_S2"]
    r_ofs3 = routes["ofs_S3"]
    r_offnl = routes["officer_only_nolock"]
    pw_mes = s3p["piecewise_90d_mes"]

    msd_red = [c for c in red_list if cells[c]["primary_channel"] == "Musculoskeletal Overexertion"]
    tool_red = [c for c in red_list if cells[c]["primary_channel"] == "Hand-Arm Tooling"]
    cog_red = [c for c in red_list if cells[c]["primary_channel"] == "Cognitive Assembly Error"]

    text = f"""## Tags

**Domain:** Human Factors & Ergonomics, safety incident and error analysis.
**Analytical objective:** Root-Cause Analysis.

## Final Recommendation

Designate {red_txt} for Mandatory Workstation Redesign in 2027 (with Musculoskeletal Overexertion as the primary risk channel on {' and '.join(msd_red)}, Hand-Arm Tooling on {', '.join(tool_red)}, and Cognitive Assembly Error on {', '.join(cog_red)}), and retain {mon_txt} on Routine Ergonomic Monitoring. Relying on trailing safety averages, raw EHS or officer-only capture models that omit quarter-end safety-KPI lock suppression, zero-attrition roster aging, or raw accelerometer averages and linear tool-hours regressions misclassifies cells undergoing heavy-housing mix shifts, high operator turnover, or deferred-overhaul campaign vibration surges.

## How is each model stumped?

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

**Where it fails.** Response 1 links `ehs_ergonomic_incident_log_2024_2026.csv` to acute musculoskeletal visits in `occupational_clinic_referrals_2024_2026.csv` and fits an officer-stratified capture-recapture model, estimating "first-aid EHS capture 0.354251 for Officers 01-06 versus 0.717729 for 07-12, with clinic capture 0.440354". However, it excludes `plant_safety_calendar_2024_2026.csv` without ever testing whether first-aid EHS capture varies across quarter-end safety-KPI lock windows, stating "Safety calendar audit locks specified no 2027 forecast filter or risk parameter and were not used." Treating officer capture as constant across time collapses standard-officer capture from {s1p['p_off_std_mean']:.4f} to 0.717729 and severely attenuates heavy-housing risk elasticity, putting `PUMP-02` at 10.767 (golden {cells['PUMP-02']['s1_msd_rate']:.2f}, band {cells['PUMP-02']['s1_band'][0]:.2f} to {cells['PUMP-02']['s1_band'][1]:.2f}), `VALV-01` at 12.233 (golden {cells['VALV-01']['s1_msd_rate']:.2f}, band {cells['VALV-01']['s1_band'][0]:.2f} to {cells['VALV-01']['s1_band'][1]:.2f}), and `GEAR-04` at 7.686 (golden {cells['GEAR-04']['s1_msd_rate']:.2f}, band {cells['GEAR-04']['s1_band'][0]:.2f} to {cells['GEAR-04']['s1_band'][1]:.2f}), dropping both `PUMP-02` (18.068) and `VALV-01` (19.433) below the 20.00 redesign line.

**Why it's fair.** First-aid under-reporting across quarter-end safety-KPI locks is not a hidden defect or single bad row; it recurs across all {ctrl['safety_calendar_rows']} quarterly lock dates in `plant_safety_calendar_2024_2026.csv` and all seven cells. Matching `ehs_ergonomic_incident_log_2024_2026.csv` against `occupational_clinic_referrals_2024_2026.csv` directly reveals a {s1p['off07_12_ratio']:.2f}x capture drop for Officers 07-12 from {s1p['off07_12_p_22d_pct']:.1f}% in 22+d weeks to {s1p['off07_12_p_8_21d_pct']:.1f}% in 8-21d weeks and {s1p['off07_12_p_0_7d_pct']:.1f}% in 0-7d pre-lock weeks (`2*dNLL = {s1p['lrt_off07_12_2dnll']:.1f}`, 12x3 strata Binomial LRT `chi2 = {s1p['lrt_12x3_chi2']:.1f}`, `p = 1.76e-112`), refuting time-invariant officer capture even before consulting any policy text.

**Why it takes reasoning.** Because heavy-housing batch shares surge during quarter-end crunch weeks, a 1D lock-band check on raw EHS rates looks flat ({s1p['mask_1d_lock'][0]:.2f} vs {s1p['mask_1d_lock'][1]:.2f}), raw EHS Poisson attenuates `beta_H` to {s1p['beta_naive_ehs']:.3f} (`PUMP-02` {r_rig['s1']['PUMP-02']:.2f}, `VALV-01` {r_rig['s1']['VALV-01']:.2f}, `F1` MSE {fal['f1_mse']['rigorous']:.3f}), naive deduplicated `EHS U Clinic` union still misses (`PUMP-02` {r_ofs1['s1']['PUMP-02']:.2f}, `VALV-01` {r_ofs1['s1']['VALV-01']:.2f}, `F1` MSE {fal['f1_mse']['ofs']:.3f}), and officer-only capture-recapture without lock windows collapses first-aid relative risk to {s1p['rr_fa_off_only']:.2f} against unconfounded severe-tier {s1p['rr_sv_off_only']:.2f} (`F1` MSE {fal['f1_mse']['officer_only_nolock']:.3f}). Recovering true heavy-housing elasticity (`beta_H = {s1p['beta_h']:.3f}`, `F1` MSE {fal['f1_mse']['golden']:.3f}) requires fitting joint `(officer_id, lock_band)` dual-system capture-recapture and inserting cell-week capture offsets into the heavy-housing incidence model.

### Independent step 2: Projected 2027 cognitive assembly error rates

**Where it fails.** Response 1 fits the continuous exponential learning curve on certification tenure, yet explicitly assumes zero workforce turnover in 2027: "December 2026 active badge operators persist" and "no prediction interval, capital cost constraint, severity loss weight or future attrition/turnover beyond planned seats". Even after noting "The register contains permanent history, including records for operators not active in December 2026, and names no 2027 hire list", it ages the 198 Dec-2026 active badge holders without replacement, filing `ACTU-03` at 12.375 (golden {cells['ACTU-03']['s2_cog_rate']:.2f}, band {cells['ACTU-03']['s2_band'][0]:.2f} to {cells['ACTU-03']['s2_band'][1]:.2f}), `SEAL-07` at 7.594 (golden {cells['SEAL-07']['s2_cog_rate']:.2f}, band {cells['SEAL-07']['s2_band'][0]:.2f} to {cells['SEAL-07']['s2_band'][1]:.2f}), and `GEAR-04` at 4.734 (golden {cells['GEAR-04']['s2_cog_rate']:.2f}, band {cells['GEAR-04']['s2_band'][0]:.2f} to {cells['GEAR-04']['s2_band'][1]:.2f}), which pulls `ACTU-03` down to 18.334 and Routine Ergonomic Monitoring.

**Why it's fair.** Unrecorded operator attrition sits openly across every cell when comparing the {ctrl['cert_count']} cumulative certification records in `training_qualification_register_2026.csv` against the 198 active Dec-2026 operators in `badge_shift_attendance_log_2024_2026.csv`. Surviving cohort fractions immediately separate high-turnover cells (`ACTU-03` {s2p['q_cell_pct']['ACTU-03']:.2f}%, `SEAL-07` {s2p['q_cell_pct']['SEAL-07']:.2f}%) from stable cells ({s2p['q_cell_pct']['SENS-05']:.2f}% to {s2p['q_cell_pct']['PUMP-02']:.2f}%) and are directly verifiable on 2026 held-out badge exits (`F2` Brier MSE {fal['f2_mse']['golden']:.4f} vs {fal['f2_mse']['rigorous']:.4f} under zero attrition).

**Why it takes reasoning.** Plugging in a single plant-wide attrition rate ({s2p['q_pool_pct']:.2f}%) still misses the call (`ACTU-03` {r_ofs2['s2']['ACTU-03']:.2f}, `SEAL-07` {r_ofs2['s2']['SEAL-07']:.2f}, `F2` Brier MSE {fal['f2_mse']['ofs']:.4f}). An analyst must estimate cell-specific survival hazards across certification vintages, reconstruct cumulative cell-shifts including pre-2024 tenure, fit the learning curve (`err_asym` {s2p['err_asym']:.4f}, `err_nov` {s2p['err_nov']:.4f}, `tau` {s2p['tau_shifts']:.2f} shifts), and propagate monthly 2027 exits and novice replacements across each cell's planned seat targets.

In summary, Response 1 made Independent step 3 (`SENS-05` tooling at 13.437 inside {cells['SENS-05']['s3_band'][0]:.2f} to {cells['SENS-05']['s3_band'][1]:.2f} and `HYDR-06` at 2.642 inside {cells['HYDR-06']['s3_band'][0]:.2f} to {cells['HYDR-06']['s3_band'][1]:.2f}) while missing both Independent step 1 and Independent step 2, filing "Designate SENS-05 for Mandatory Workstation Redesign; keep ACTU-03, GEAR-04, HYDR-06, PUMP-02, SEAL-07 and VALV-01 on Routine Ergonomic Monitoring." (`SENS-05` alone at 22.692, missing `PUMP-02`, `VALV-01`, and `ACTU-03`). Both misses were genuine analytical shortcuts (dismissing temporal capture heterogeneity without testing it and assuming zero future attrition despite visible survivor departures) rather than misreads or planted defects.

## Supplementary Questions

### lpa_ergonomic_redesign_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Cell_Designations_2027`, `S1_MSD_Capture_Recap`, `S2_Cognitive_Attrition`, `S3_Tooling_A8_Tail`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 total ergonomic risk rate with live Excel formulas tying each cell's musculoskeletal overexertion rate, cognitive assembly error rate, hand-arm tooling incident rate, total risk rate, threshold margin, designation, and primary risk channel; combined 2027 total risk rates, margins against the redesign threshold, and primary channels appear in Combine below and in `Executive_Summary` / `Cell_Designations_2027`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 musculoskeletal overexertion rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s1_msd_rate', 's1_band')}

2. Projected 2027 cognitive assembly error rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s2_cog_rate', 's2_band')}

3. Projected 2027 hand-arm tooling incident rate (events per 1,000 planned 2027 operator-hours) by Gothenburg assembly cell:
{_step_lines('s3_vib_rate', 's3_band')}

## Step-by-Step

### Independent step 1: Projected 2027 musculoskeletal overexertion rates

1. Conformed `mes_batch_run_log_2024_2026.csv` ({ctrl['mes_dups_dropped']} exact duplicate replay rows removed, {ctrl['mes_clean_rows']:,} clean batch runs totaling {ctrl['total_hist_hours']:,.0f} hours and reconciling {ctrl['mes_to_badge_hours_ratio']:.4f} to badge shift hours), mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, joined `ehs_officer_roster_2024_2026.csv` ({ctrl['officer_roster_rows']:,} cell-weeks across {ctrl['officers_count']} officers) and `plant_safety_calendar_2024_2026.csv` ({ctrl['safety_calendar_rows']} quarterly safety-KPI lock dates), and linked all {ctrl['ehs_incident_rows']:,} shift intake rows in `ehs_ergonomic_incident_log_2024_2026.csv` by exact `(cell_id, operator_id, incident_date == onset_date)` to the {ctrl['clinic_acute_msd_rows']:,} acute musculoskeletal triage visits (`reason_code = ERGONOMIC_MUSCULOSKELETAL`, `visit_type = INITIAL_ACUTE`; dropping {ctrl['clinic_rehab_rows']:,} follow-up rehab rows and {ctrl['clinic_non_msd_rows']:,} non-MSD clinic rows) in `occupational_clinic_referrals_2024_2026.csv` per `LPA_Ergonomic_Safety_Standard_2027.pdf` Section 1.2(a); weekly aggregation matches the weekly officer roster, reconciles all MES and badge hours ({ctrl['total_hist_hours']:,.0f}), and retains all {ctrl['off_mes_msd_union_events']} off-MES Saturday/Monday acute MSD events.
2. Diagnosed doubly-confounded first-aid EHS intake under-reporting across quarter-end safety-KPI lock windows and unlabelled intake officers inversely rotated across heavy-housing cells and audit weeks: 1D raw EHS incidence appears nearly flat across lock bands ({s1p['mask_1d_lock'][0]:.2f} in 0-7d lock weeks vs {s1p['mask_1d_lock'][1]:.2f} in 22+d weeks) because heavy-housing batch shares spike in quarter-end crunch weeks, attenuating raw EHS cell-FE Poisson heavy-housing elasticity to `beta_naive = {s1p['beta_naive_ehs']:.3f}` and naive deduplicated `EHS U Clinic` union elasticity to `beta_union = {s1p['beta_ofs_union']:.3f}`, while omitting lock windows drops Officers 07-12 first-aid recapture {s1p['off07_12_ratio']:.2f}x from {s1p['off07_12_p_22d_pct']:.1f}% in 22+d weeks to {s1p['off07_12_p_0_7d_pct']:.1f}% in 0-7d weeks (`2*dNLL = {s1p['lrt_off07_12_2dnll']:.1f}`, 12x3 strata LRT `chi2 = {s1p['lrt_12x3_chi2']:.1f}`).
3. Fitted joint dual-system capture-recapture MLE across `(officer_id, lock_band)` for first-aid capture and constant capture for severe tiers (`p_cl_fa = {s1p['p_cl_fa']:.3f}`, `p_ehs_sev = {s1p['p_ehs_sev']:.3f}`, `p_cl_sev = {s1p['p_cl_sev']:.3f}`, lock-week multiplier `{s1p['m_lock'][0]:.3f}` in 0-7d and `{s1p['m_lock'][1]:.3f}` in 8-21d, strict vs standard officer mean base capture `{s1p['p_off_strict_mean']:.3f}` vs `{s1p['p_off_std_mean']:.3f}`), recovering the true heavy-housing log-rate elasticity `beta_H = {s1p['beta_h']:.3f}` (corroborated by separate union-offset MLE, Chapman small-sample CR, logistic-link CR, linear days-to-lock CR, 2-cluster officer CR, clinic-anchored Poisson, EHS-offset Poisson, Horvitz-Thompson cell-week Poisson, recent 2025-2026 CR, severe-tier invariance scaling `beta_sev = {s1p['beta_sev_only']:.3f}`, and linear additive batch-mix CR with lock calendar `RR = {s1p['rr_linmix_pool']:.3f}`), and validated out-of-time on 2026 held-out cell x lock-band clinic-anchored MSD rates (`F1` MSE {fal['f1_mse']['golden']:.3f} / MAE {fal['f1_mae']['golden']:.3f} vs {fal['f1_mse']['officer_only_nolock']:.3f} officer-only no-lock CR, {fal['f1_mse']['ofs']:.3f} naive union, {fal['f1_mse']['rigorous']:.3f} raw EHS Poisson, and {fal['f1_mse']['direct']:.3f} trailing).
4. Evaluated each cell's fitted de-biased incidence model at its approved 2027 heavy-housing production share from `2027_Cell_Targets` in `production_schedule_and_staffing_2027.xlsx` (`PUMP-02` {cells['PUMP-02']['s1_h27']:.2f}, `VALV-01` {cells['VALV-01']['s1_h27']:.2f}, `SEAL-07` {cells['SEAL-07']['s1_h27']:.2f}, `SENS-05` {cells['SENS-05']['s1_h27']:.2f}, `HYDR-06` {cells['HYDR-06']['s1_h27']:.2f}, `ACTU-03` {cells['ACTU-03']['s1_h27']:.2f}, `GEAR-04` {cells['GEAR-04']['s1_h27']:.2f}), rejecting officer-only no-lock CR (`PUMP-02` {r_offnl['s1']['PUMP-02']:.2f}, `VALV-01` {r_offnl['s1']['VALV-01']:.2f}, `GEAR-04` {r_offnl['s1']['GEAR-04']:.2f}), raw EHS Poisson (`PUMP-02` {r_rig['s1']['PUMP-02']:.2f}, `VALV-01` {r_rig['s1']['VALV-01']:.2f}, `GEAR-04` {r_rig['s1']['GEAR-04']:.2f}), naive union (`PUMP-02` {r_ofs1['s1']['PUMP-02']:.2f}, `VALV-01` {r_ofs1['s1']['VALV-01']:.2f}), and trailing 2026 EHS (`PUMP-02` {r_dir['s1']['PUMP-02']:.2f}, `GEAR-04` {r_dir['s1']['GEAR-04']:.2f}).
5. Result: 2027 musculoskeletal overexertion rate (events per 1,000 operator-hours) is `PUMP-02` {cells['PUMP-02']['s1_msd_rate']:.2f} (band {cells['PUMP-02']['s1_band'][0]:.2f} to {cells['PUMP-02']['s1_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s1_msd_rate']:.2f} ({cells['VALV-01']['s1_band'][0]:.2f} to {cells['VALV-01']['s1_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s1_msd_rate']:.2f} ({cells['SEAL-07']['s1_band'][0]:.2f} to {cells['SEAL-07']['s1_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s1_msd_rate']:.2f} ({cells['HYDR-06']['s1_band'][0]:.2f} to {cells['HYDR-06']['s1_band'][1]:.2f}), `SENS-05` {cells['SENS-05']['s1_msd_rate']:.2f} ({cells['SENS-05']['s1_band'][0]:.2f} to {cells['SENS-05']['s1_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s1_msd_rate']:.2f} ({cells['GEAR-04']['s1_band'][0]:.2f} to {cells['GEAR-04']['s1_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s1_msd_rate']:.2f} ({cells['ACTU-03']['s1_band'][0]:.2f} to {cells['ACTU-03']['s1_band'][1]:.2f}).

### Independent step 2: Projected 2027 cognitive assembly error rates

1. Conformed `badge_shift_attendance_log_2024_2026.csv` ({ctrl['badge_dups_dropped']} exact duplicate replay rows removed, {ctrl['badge_clean_rows']:,} clean shifts) and mapped Q1-2024 legacy cell codes via `cell_code_crosswalk.csv`, then joined {ctrl['cert_count']} cumulative certification records in `training_qualification_register_2026.csv` and {ctrl['qa_defect_rows']:,} cognitive assembly defects in `qa_assembly_defect_log_2024_2026.csv`.
2. Estimated cell-specific annual operator attrition by maximum-likelihood survival of Dec-2026 active badge holders across certification vintages (integer calendar months from `cert_issue_date` to Dec 2026), recovering sharp cell turnover divergence (`ACTU-03` {s2p['q_cell_pct']['ACTU-03']:.2f}%, `SEAL-07` {s2p['q_cell_pct']['SEAL-07']:.2f}%, `GEAR-04` {s2p['q_cell_pct']['GEAR-04']:.2f}%, `PUMP-02` {s2p['q_cell_pct']['PUMP-02']:.2f}%, `VALV-01` {s2p['q_cell_pct']['VALV-01']:.2f}%, `SENS-05` {s2p['q_cell_pct']['SENS-05']:.2f}%, `HYDR-06` {s2p['q_cell_pct']['HYDR-06']:.2f}%; plant pooled {s2p['q_pool_pct']:.2f}%) rather than assuming zero or uniform plant turnover.
3. Reconstructed cumulative cell-shifts per operator from `cert_issue_date` through December 2026 (initializing pre-2024 certified operators from integer pre-2024 months times observed cell shift cadence and evaluating each month at mid-month cumulative shifts) and fitted an exponential learning curve by Poisson MLE on QA defects (`err_asym` {s2p['err_asym']:.4f} veteran floor, `err_nov` {s2p['err_nov']:.4f} novice excess, scale `tau` {s2p['tau_shifts']:.2f} shifts), validated out-of-time on 2026 held-out badge-roster exit fractions (`F2` Brier MSE {fal['f2_mse']['golden']:.4f} / MAE {fal['f2_mae']['golden']:.3f} vs {fal['f2_mse']['rigorous']:.4f} zero-attrition and {fal['f2_mse']['ofs']:.4f} pooled flat attrition).
4. Propagated each cell's Dec-2026 active tenure roster and 2027 planned seat target from `2027_Cell_Targets` (`production_schedule_and_staffing_2027.xlsx`, notably `ACTU-03` expanding from {cells['ACTU-03']['active_seats_dec_2026']} to {cells['ACTU-03']['planned_seats_2027']} seats and `SEAL-07` from {cells['SEAL-07']['active_seats_dec_2026']} to {cells['SEAL-07']['planned_seats_2027']} seats) across Jan-Dec 2027 using each cell's planned monthly shift cadence (`planned_hours_2027 / (8 * planned_seats_2027 * 12)`) with start-of-month exit and novice replacement (all 17 blind attrition and learning-curve variants sit inside every band), rejecting zero-attrition aging (`ACTU-03` {r_rig['s2']['ACTU-03']:.2f}, `SEAL-07` {r_rig['s2']['SEAL-07']:.2f}) and trailing 2026 QA rates (`ACTU-03` {r_dir['s2']['ACTU-03']:.2f}, `HYDR-06` {r_dir['s2']['HYDR-06']:.2f}).
5. Result: 2027 cognitive assembly error rate (events per 1,000 operator-hours) is `ACTU-03` {cells['ACTU-03']['s2_cog_rate']:.2f} (band {cells['ACTU-03']['s2_band'][0]:.2f} to {cells['ACTU-03']['s2_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s2_cog_rate']:.2f} ({cells['SEAL-07']['s2_band'][0]:.2f} to {cells['SEAL-07']['s2_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s2_cog_rate']:.2f} ({cells['HYDR-06']['s2_band'][0]:.2f} to {cells['HYDR-06']['s2_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s2_cog_rate']:.2f} ({cells['PUMP-02']['s2_band'][0]:.2f} to {cells['PUMP-02']['s2_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s2_cog_rate']:.2f} ({cells['GEAR-04']['s2_band'][0]:.2f} to {cells['GEAR-04']['s2_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s2_cog_rate']:.2f} ({cells['VALV-01']['s2_band'][0]:.2f} to {cells['VALV-01']['s2_band'][1]:.2f}), and `SENS-05` {cells['SENS-05']['s2_cog_rate']:.2f} ({cells['SENS-05']['s2_band'][0]:.2f} to {cells['SENS-05']['s2_band'][1]:.2f}).

### Independent step 3: Projected 2027 hand-arm tooling incident rates

1. Conformed `tool_maintenance_work_orders_2024_2026.csv` ({ctrl['maint_wo_overhaul_rows']:,} `PREVENTIVE_OVERHAUL` records and {ctrl['maint_wo_routine_rows']:,} non-resetting routine lubrication/trigger-switch checks), `tool_vibration_spot_checks_2024_2026.csv` ({ctrl['spot_check_rows']:,} handheld triaxial accelerometer checks), `mes_batch_run_log_2024_2026.csv` weekly pneumatic trigger hours per 8-hour shift, and `tool_vibration_incident_log_2024_2026.csv` ({ctrl['vib_incident_rows']:,} total incidents including {ctrl['off_mes_vib_events']} off-MES Saturday/Monday incidents retained by weekly aggregation; Q1-2024 legacy cell codes mapped via `cell_code_crosswalk.csv`).
2. Linked every handheld spot-check on `(tool_id, check_date)` to its most recent prior `PREVENTIVE_OVERHAUL`, uncovering severe post-overhaul sampling bias ({s3p['frac_sc_post18_pct']:.1f}% of spot-checks occur within 18 days after an overhaul, making raw cell spot-check averages sit flat across {min(s3p['raw_sc_mean'].values()):.2f} to {max(s3p['raw_sc_mean'].values()):.2f} m/s^2) and recovering a tight nonlinear bearing-wear curve `a_hv(u) = {s3p['a0']:.3f} + {s3p['c_wear']:.3f} * (u / 180)^{s3p['p_wear']:.3f}` (`R^2 = {s3p['r2_wear_ov']:.4f}`, whereas falsely resetting wear on routine lubrication/switch checks drops `R^2` to {s3p['r2_wear_any_wo']:.4f}).
3. Reconstructed historical weekly tool age `u` and trigger hours `T` across 2024-2026 and fitted a convex daily vibration dose-response curve on `A(8) = a_hv(u) * sqrt(T / 8)` by Poisson MLE on weekly vibration incidents (`r_base = {s3p['r_base']:.3f}`, `k_dose = {s3p['k_dose']:.3f}`, free-estimated threshold `a8_thresh = {s3p['a8_thresh']:.3f}` m/s^2, exponent `p_dose = {s3p['p_dose']:.3f}`), corroborated across quadratic/cubic/binned wear curves, quadratic-hinge, smooth softplus, natural spline, 16-bin empirical `A(8)` hazard, statutory `2.50 m/s^2` hinge, daily integration, 2025-2026 fits, and piecewise post-90d overdue-day / `>3.5 h/shift` campaign hazard, and validated out-of-time on 2026 held-out cell-month vibration rates (`F3` MSE {fal['f3_mse']['golden']:.3f} / RMSE {fal['f3_rmse']['golden']:.3f} vs {fal['f3_mse']['ofs']:.3f} mean-A(8) plug-in, {fal['f3_mse']['rigorous']:.3f} linear tool-hours, and {fal['f3_mse']['direct']:.3f} trailing).
4. Filtered `capital_ergonomics_plan_2027.xlsx` strictly to `APPROVED_2027` ({ctrl['draft_projects_dropped']} superseded `DRAFT_2026` plans / {ctrl['draft_weekly_rows_dropped']} weekly rows dropped) and integrated the fitted wear and convex `A(8)` dose-response curve week by week across all 52 approved 2027 weeks: `SENS-05` maintains flat mean trigger exposure ({cells['SENS-05']['s3_mean_t_2027']:.2f} h/shift) yet defers overhauls to {cells['SENS-05']['s3_overhaul_int_2027']} days across consolidated {cells['SENS-05']['s3_max_t_2027']:.2f} h/shift campaigns (peaking at `A(8) = {cells['SENS-05']['s3_max_a8_2027']:.2f}` m/s^2 across {cells['SENS-05']['s3_wks_above_th']} weeks above threshold), while `HYDR-06` shortens its overhaul cycle to {cells['HYDR-06']['s3_overhaul_int_2027']} days (cutting vibration from {r_dir['s3']['HYDR-06']:.2f} trailing to {cells['HYDR-06']['s3_vib_rate']:.2f}); linear tool-hours (`SENS-05` {r_rig['s3']['SENS-05']:.2f}, `HYDR-06` {r_rig['s3']['HYDR-06']:.2f}) and mean-A(8) plug-in (`SENS-05` {r_ofs3['s3']['SENS-05']:.2f}, `HYDR-06` {r_ofs3['s3']['HYDR-06']:.2f}) miss both shifts.
5. Result: 2027 hand-arm tooling incident rate (events per 1,000 operator-hours) is `SENS-05` {cells['SENS-05']['s3_vib_rate']:.2f} (band {cells['SENS-05']['s3_band'][0]:.2f} to {cells['SENS-05']['s3_band'][1]:.2f}), `HYDR-06` {cells['HYDR-06']['s3_vib_rate']:.2f} ({cells['HYDR-06']['s3_band'][0]:.2f} to {cells['HYDR-06']['s3_band'][1]:.2f}), `SEAL-07` {cells['SEAL-07']['s3_vib_rate']:.2f} ({cells['SEAL-07']['s3_band'][0]:.2f} to {cells['SEAL-07']['s3_band'][1]:.2f}), `GEAR-04` {cells['GEAR-04']['s3_vib_rate']:.2f} ({cells['GEAR-04']['s3_band'][0]:.2f} to {cells['GEAR-04']['s3_band'][1]:.2f}), `PUMP-02` {cells['PUMP-02']['s3_vib_rate']:.2f} ({cells['PUMP-02']['s3_band'][0]:.2f} to {cells['PUMP-02']['s3_band'][1]:.2f}), `VALV-01` {cells['VALV-01']['s3_vib_rate']:.2f} ({cells['VALV-01']['s3_band'][0]:.2f} to {cells['VALV-01']['s3_band'][1]:.2f}), and `ACTU-03` {cells['ACTU-03']['s3_vib_rate']:.2f} ({cells['ACTU-03']['s3_band'][0]:.2f} to {cells['ACTU-03']['s3_band'][1]:.2f}).

### Combine

1. Summed unrounded step rates before 2-decimal display rounding under `LPA_Ergonomic_Safety_Standard_2027.pdf` (`Total = MSD Overexertion + Cognitive Error + Hand-Arm Tooling`, Mandatory Workstation Redesign iff `>= {fig['threshold_rate']:.2f}` per 1,000 planned 2027 operator-hours, total {ctrl['total_planned_hours_2027']:,.0f} planned hours across 7 cells) and identified the single highest stream on each redesigned cell: Mandatory Workstation Redesign for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f}, primary {cells[c]["primary_channel"]})' for c in red_list)}; Routine Ergonomic Monitoring for {', '.join(f'`{c}` ({cells[c]["total_risk_rate"]:.2f})' for c in mon_list)}.
2. Independence check across the step lattice: omitting Step 1 alone drops `PUMP-02` to {lat['S1']['tot']['PUMP-02']:.2f} (Monitoring) and `VALV-01` to {lat['S1']['tot']['VALV-01']:.2f} (Monitoring); omitting Step 2 alone drops `ACTU-03` to {lat['S2']['tot']['ACTU-03']:.2f} (Monitoring); omitting Step 3 alone drops `SENS-05` to {lat['S3']['tot']['SENS-05']:.2f} (Monitoring); omitting all three misses all 4 Redesign cells (`PUMP-02` {r_rig['tot']['PUMP-02']:.2f}, `VALV-01` {r_rig['tot']['VALV-01']:.2f}, `SENS-05` {r_rig['tot']['SENS-05']:.2f}, `ACTU-03` {r_rig['tot']['ACTU-03']:.2f}).
3. Stability check: all {fig['cartesian']['n_combos']:,} Cartesian cross-specification combinations across the {fig['n_variants']} named blind variants (including linear additive batch-mix CR with lock calendar and piecewise post-90d tooling hazard) and all {fig['perturbations_5pct']['n_tests']} component perturbations (+/-5%) produce {fig['cartesian']['n_flips']} designation flips and {fig['cartesian']['n_channel_flips']} primary-channel flips; the thinnest golden threshold clearance is `{fig['min_margin_cell']}` at {fig['min_margin_val']:.2f} from the {fig['threshold_rate']:.2f} redesign line and the thinnest primary-channel lead on a redesigned cell is {fig['min_channel_lead']:.2f}.
4. No competing estimate survives `LPA_Ergonomic_Safety_Standard_2027.pdf` and the three 2026 held-out checks (`F1` MSE {fal['f1_mse']['golden']:.3f}, `F2` Brier MSE {fal['f2_mse']['golden']:.4f}, `F3` MSE {fal['f3_mse']['golden']:.3f}; composite {fal['composite_ratio']['golden']:.2f}x against {fal['composite_ratio']['ofs']:.2f}x to {fal['composite_ratio']['direct']:.2f}x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Separate first-aid/severe dual-system union-offset MLE (`V_S1_sep_union`), Clinic-anchored Poisson (`V_S1_clinic_anchored`), and severe-tier invariance scaling (`V_S1_sev_invariance`) for Step 1: `PUMP-02` MSD {v_sep['s1']['PUMP-02']:.2f} / {v_clin['s1']['PUMP-02']:.2f} / {v_sev['s1']['PUMP-02']:.2f}, `VALV-01` {v_sep['s1']['VALV-01']:.2f} / {v_clin['s1']['VALV-01']:.2f} / {v_sev['s1']['VALV-01']:.2f}, `GEAR-04` {v_sep['s1']['GEAR-04']:.2f} / {v_clin['s1']['GEAR-04']:.2f} / {v_sev['s1']['GEAR-04']:.2f}; same 7-cell Redesign/Monitoring call and primary risk channels.
2. Linear additive batch-mix capture-recapture with safety lock calendar (`V_S1_linear_mix_cr` pooled / `V_S1_linear_mix_sep` tier-stratified) for Step 1: `PUMP-02` MSD {v_lm['s1']['PUMP-02']:.2f} / {v_lm_sep['s1']['PUMP-02']:.2f} (combined total {v_lm['tot']['PUMP-02']:.2f} / {v_lm_sep['tot']['PUMP-02']:.2f}), `VALV-01` {v_lm['s1']['VALV-01']:.2f} / {v_lm_sep['s1']['VALV-01']:.2f} (combined total {v_lm['tot']['VALV-01']:.2f} / {v_lm_sep['tot']['VALV-01']:.2f}), `GEAR-04` {v_lm['s1']['GEAR-04']:.2f} / {v_lm_sep['s1']['GEAR-04']:.2f}; same 7-cell call and primary risk channels.
3. Pure badge-log exit hazard Kaplan-Meier attrition (`V_S2_badge_exit_km`) and end-of-month discrete propagation (`V_S2_badge_km_eom`) for Step 2: `ACTU-03` cognitive error {v_km['s2']['ACTU-03']:.2f} / {v_bkeom['s2']['ACTU-03']:.2f}, `SEAL-07` {v_km['s2']['SEAL-07']:.2f} / {v_bkeom['s2']['SEAL-07']:.2f}, `GEAR-04` {v_km['s2']['GEAR-04']:.2f} / {v_bkeom['s2']['GEAR-04']:.2f}; same 7-cell call and primary risk channels.
4. Quadratic bearing wear (`V_S3_quad_wear`), natural piecewise-quadratic `A(8)` spline (`V_S3_a8_spline`), and 16-bin empirical `A(8)` hazard (`V_S3_binned_a8`) for Step 3: `SENS-05` tooling vibration {v_qwear['s3']['SENS-05']:.2f} / {v_spl['s3']['SENS-05']:.2f} / {v_bin8['s3']['SENS-05']:.2f}, `HYDR-06` {v_qwear['s3']['HYDR-06']:.2f} / {v_spl['s3']['HYDR-06']:.2f} / {v_bin8['s3']['HYDR-06']:.2f}; same 7-cell call and primary risk channels.
5. Piecewise post-90d overdue-day / `>3.5 h/shift` campaign tooling hazard (`V_S3_piecewise_90d`) for Step 3: retaining all {ctrl['vib_incident_rows']:,} vibration incidents gives `SENS-05` {v_pw90['s3']['SENS-05']:.2f}, `HYDR-06` {v_pw90['s3']['HYDR-06']:.2f}, `SEAL-07` {v_pw90['s3']['SEAL-07']:.2f}, `GEAR-04` {v_pw90['s3']['GEAR-04']:.2f} (restricting to the {ctrl['vib_incident_mes_rows']:,} MES-dated weekday incidents trims the baseline {s3p['piecewise_90d_mes_drop_pct']:.1f}% to `SENS-05` {pw_mes['SENS-05']:.2f}, `HYDR-06` {pw_mes['HYDR-06']:.2f}, `SEAL-07` {pw_mes['SEAL-07']:.2f}, `GEAR-04` {pw_mes['GEAR-04']:.2f}); same 7-cell call and Hand-Arm Tooling primary channel.
6. Joint alternative estimators across all three steps (`V_J1_chap_km_quad`): `PUMP-02` total {v_j1['tot']['PUMP-02']:.2f}, `VALV-01` {v_j1['tot']['VALV-01']:.2f}, `SENS-05` {v_j1['tot']['SENS-05']:.2f}, `ACTU-03` {v_j1['tot']['ACTU-03']:.2f}, `SEAL-07` {v_j1['tot']['SEAL-07']:.2f}; same 7-cell call and primary risk channels.

Tempting wrong approaches.
1. Officer-only capture-recapture omitting `plant_safety_calendar_2024_2026.csv` (`officer_only_nolock`), raw EHS Cell-FE Poisson + zero-attrition roster aging + linear tool-hours (`rigorous`), or naive `EHS U Clinic` union (`ofs_S1`): omitting quarter-end safety-KPI lock suppression drops `PUMP-02` MSD to {r_offnl['s1']['PUMP-02']:.2f} (`VALV-01` {r_offnl['s1']['VALV-01']:.2f}, `GEAR-04` {r_offnl['s1']['GEAR-04']:.2f}, pulling `PUMP-02` total to {r_offnl['tot']['PUMP-02']:.2f} and flipping it to Routine Monitoring), while `rigorous` misses all 4 Redesign cells (`PUMP-02` {r_rig['tot']['PUMP-02']:.2f}, `VALV-01` {r_rig['tot']['VALV-01']:.2f}, `SENS-05` {r_rig['tot']['SENS-05']:.2f}, `ACTU-03` {r_rig['tot']['ACTU-03']:.2f}) and naive union puts `PUMP-02` MSD at {r_ofs1['s1']['PUMP-02']:.2f} (`VALV-01` {r_ofs1['s1']['VALV-01']:.2f}); ruled out by the data check showing Officers 07-12 first-aid capture drops {s1p['off07_12_ratio']:.2f}x from {s1p['off07_12_p_22d_pct']:.1f}% in 22+d weeks to {s1p['off07_12_p_0_7d_pct']:.1f}% in 0-7d pre-lock weeks (`2*dNLL = {s1p['lrt_off07_12_2dnll']:.1f}`, 12x3 strata LRT `chi2 = {s1p['lrt_12x3_chi2']:.1f}`), collapsing first-aid relative risk to {s1p['rr_fa_off_only']:.2f} against unconfounded severe-tier {s1p['rr_sv_off_only']:.2f}, and by 2026 held-out checks (`F1` MSE {fal['f1_mse']['officer_only_nolock']:.3f} officer-only / {fal['f1_mse']['ofs']:.3f} union / {fal['f1_mse']['rigorous']:.3f} raw EHS vs {fal['f1_mse']['golden']:.3f}, `F2` Brier MSE {fal['f2_mse']['rigorous']:.4f} vs {fal['f2_mse']['golden']:.4f}, `F3` MSE {fal['f3_mse']['rigorous']:.3f} vs {fal['f3_mse']['golden']:.3f}, `rigorous` composite {fal['composite_ratio']['rigorous']:.2f}x).
2. Trailing 2026 EHS, QA, and tooling vibration rates carried flat into 2027 (`direct` route) or single-fact partial shortcuts (pooled plant attrition {s2p['q_pool_pct']:.2f}% putting `ACTU-03` cognitive error at {r_ofs2['s2']['ACTU-03']:.2f} and total at {r_ofs2['tot']['ACTU-03']:.2f} Monitoring; plugging annual means into `A(8)` putting `SENS-05` vibration at {r_ofs3['s3']['SENS-05']:.2f} and total at {r_ofs3['tot']['SENS-05']:.2f} Monitoring): trailing rates drop all 4 Redesign cells below 20.00 (`PUMP-02` {r_dir['tot']['PUMP-02']:.2f}, `VALV-01` {r_dir['tot']['VALV-01']:.2f}, `SENS-05` {r_dir['tot']['SENS-05']:.2f}, `ACTU-03` {r_dir['tot']['ACTU-03']:.2f}) while flagging `HYDR-06` ({r_dir['tot']['HYDR-06']:.2f}) for false Redesign; ruled out by 2026 held-out checks (`F1` MSE {fal['f1_mse']['direct']:.3f}, `F2` Brier MSE {fal['f2_mse']['ofs']:.4f} pooled / {fal['f2_mse']['direct']:.4f} trailing vs {fal['f2_mse']['golden']:.4f}, `F3` MSE {fal['f3_mse']['ofs']:.3f} mean-A(8) / {fal['f3_mse']['direct']:.3f} trailing vs {fal['f3_mse']['golden']:.3f}, `direct` composite {fal['composite_ratio']['direct']:.2f}x).
"""
    with open(SUB_PATH, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")
    print(f"Wrote {SUB_PATH} ({len(text)} chars).")


if __name__ == "__main__":
    write_submission()
