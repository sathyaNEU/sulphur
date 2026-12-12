#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 15): Emit task6/submission.md strictly from
task6/generator/figures.json, conforming to submission-writeup (steps_block_check.py & figures_check.py):
  - ## Tags
  - ## Final Recommendation (sentence 1 call only, zero figures; sentences 2-4 single-step figures only, zero Combine figures)
  - ## Supplementary Questions (grouped by deliverable filename, 4 asks, one step per figure)
  - ## Step-by-Step (Independent step 1..3 + Combine; zero cross-step mentions inside any step)
  - ## Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)
Zero em/en dashes, zero markdown tables, zero decimal-attached k/x, zero Clause, zero Monte Carlo.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
FIG_PATH = os.path.join(HERE, "figures.json")
SUB_PATH = os.path.join(TASK_DIR, "submission.md")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402

CLASSES = WD.CLASSES


def _load_figures():
    with open(FIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def _join_and(items):
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + ", and " + items[-1]


def build_submission(fig):
    C_MAP = fig["classes"]
    CL = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    V1 = fig["variants_s1"]
    V2 = fig["variants_s2"]
    V3 = fig["variants_s3"]
    PHYS = fig["s3_fitted_physics"]

    cede_str = _join_and(fig["cede_ordered"])
    co_str = _join_and(fig["coinsure_ordered"])
    ret_str = _join_and(fig["retain_ordered"])

    call_sentence = (
        f"For FY2028 under the {WD.BASIS_NAME}, assign {cede_str} to Cede (Full Reinsurance), "
        f"assign {co_str} to Co-Insure (50% Quota Share), and assign {ret_str} to Retain (Self-Insure)."
    )

    lines = []
    # 0. Tags
    lines += [
        "## Tags",
        "Domain: General Statistics & Data Science",
        "Subdomain: Exploratory Data Analysis & Distribution Assessment",
        "Task type: Process-Equipment Reliability Distribution Assessment and Treaty Retention Placement",
        "Analysis type: Descriptive & Distribution",
        "",
    ]

    # 1. Final Recommendation (sentence 1 call only, zero Combine figures!)
    lines += [
        "## Final Recommendation",
        (
            f"{call_sentence} "
            f"Continuous-time degraded-state occupancy peaks at Hydraulic Actuators at {C_MAP['Hydraulic Actuators']['s1_golden']:.2f} per 1,000 active unit-days, compared with {C_MAP['Pressure Manifolds']['s1_golden']:.2f} at Pressure Manifolds and {C_MAP['Switchgear Breakers']['s1_golden']:.2f} at Switchgear Breakers. "
            f"Unanchored severe repair-claim exceedance above EUR 85.0 thousand peaks at Cryogenic Valves at {C_MAP['Cryogenic Valves']['s2_golden']:.2f} per 1,000 claims, versus {C_MAP['Pressure Manifolds']['s2_golden']:.2f} at Pressure Manifolds and {C_MAP['Optical Encoders']['s2_golden']:.2f} at Optical Encoders. "
            f"FY2028 expected annual SLA-breach excess disruption hours above 2.0 hours per day peak at Centrifugal Pumps at {C_MAP['Centrifugal Pumps']['s3_golden']:.2f} hours per fleet-block, versus {C_MAP['Pressure Manifolds']['s3_golden']:.2f} at Pressure Manifolds and {C_MAP['Compressor Trains']['s3_golden']:.2f} at Compressor Trains."
        ),
        "",
    ]

    # 2. Supplementary Questions
    lines += [
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        "Seven-sheet formula-driven Excel workbook linking component distribution estimates, 2026 archive verification checks, 36 valid estimator variants, route comparisons, and archive conformance controls.",
        "",
        "1. Continuous-time degraded-state occupancy rate (per 1,000 active unit-days across all registered units):",
    ]
    for ch, c in zip("abcdefg", CLASSES):
        r = C_MAP[c]
        lines.append(f"   {ch}. {c}: {r['s1_golden']:.2f} per 1,000 unit-days (band {_fmt_band(r['s1_band'])}).")

    lines += [
        "",
        "2. Unanchored severe repair-claim tail exceedance rate (> EUR 85.0 thousand per 1,000 field claims):",
    ]
    for ch, c in zip("abcdefg", CLASSES):
        r = C_MAP[c]
        lines.append(f"   {ch}. {c}: {r['s2_golden']:.2f} per 1,000 claims (band {_fmt_band(r['s2_band'])}).")

    lines += [
        "",
        "3. FY2028 expected annual SLA-breach excess disruption hours (> 2.0 hours per day per fleet-block under the ratified 2026-12-10 timetable):",
    ]
    for ch, c in zip("abcdefg", CLASSES):
        r = C_MAP[c]
        lines.append(f"   {ch}. {c}: {r['s3_golden']:.2f} excess hours per year (band {_fmt_band(r['s3_band'])}).")

    lines += [
        "",
        f"### {WD.GOLDEN_FILES['pptx']}",
        "Four-slide Trustees committee briefing deck opening with the FY2028 three-tier placement call, stacked burden chart across 1,728 model crosses, deconvolution vs shortcut chart, and 2026 verification scorecard.",
        "",
        "4. Chronological 2024 to 2025 trained, observable 2026 archive verification RMSEs across all three reliability streams:",
        f"   a. Held-out 2026 90-day next-inspection hazard contrast RMSE: per-class 2-state MMPP MLE {FAL['f1_golden']:.2f} percentage points versus direct raw visit shares {FAL['f1_direct']:.2f} percentage points, Voronoi / LOCF / non-informative CTMC {FAL['f1_rigorous']:.2f} percentage points, and strict 2024 to 2025 pooled national arrival-ratio MMPP (`nu_1 / nu_0 = {FAL['s1_pooled_ratio_2425']:.4f}`) {FAL['f1_pooled_ratio']:.2f} percentage points.",
        f"   b. Held-out 2026 Edition-3 (EUR 126.0 thousand opening reference) six-bracket proportion RMSE trained strictly on 2024 to 2025 Editions 1 and 2 (`WS_1`, `WS_2`): per-class joint anchoring decompression {FAL['f2_golden']:.2f} percentage points versus direct empirical proportions {FAL['f2_direct']:.2f} percentage points, pooled interval-censored LogNormal MLE {FAL['f2_rigorous']:.2f} percentage points, and pooled national shared-gamma anchoring (`gamma = {FAL['s2_pooled_gamma_2425_12']:.4f}`) {FAL['f2_pooled_gamma']:.2f} percentage points.",
        f"   c. Held-out 2026 non-service surge-day (load index above 70.0) disruption-hour RMSE: dormant servicing-cycle surge-release model {FAL['f3_golden']:.3f} hours per day versus pooled load model {FAL['f3_direct']:.3f} hours per day, per-class flexible load hinge-spline {FAL['f3_rigorous']:.3f} hours per day, and calendar-time exponential decay {FAL['f3_calendar_ema']:.3f} hours per day.",
        f"   d. Composite normalized 2026 verification error ratio (fitted models = 1.00): direct empirical defaults {FAL['comp_direct']:.2f} times, rigorous standard shortcuts {FAL['comp_rigorous']:.2f} times, and one-fact partial repairs {FAL['comp_one_fact']:.2f} times.",
        "",
    ]

    # 3. Step-by-Step (STRICT zero cross-step mentions inside independent steps!)
    lines += [
        "## Step-by-Step",
        "",
        "Independent step 1: Continuous-time degraded-state occupancy rate (per 1,000 active unit-days)",
        (
            f"1. Reconciled `installed_unit_register.csv` ({CL['units_total']:,} continuously active registered units across 2024 to 2026, including {CL['units_zero_visit_total']:,} zero-visit active units retained in scope per {WD.BASIS_NAME} Section 2.1) with `field_diagnostic_inspections_2024_2026.csv` ({CL['insp_raw_rows']:,} raw rows; {CL['insp_dups_dropped']:,} exact `visit_id` duplicates removed leaving {CL['insp_clean_rows']:,} clean visits, standardizing trailing spaces on {CL['insp_trimmed_class_rows']:,} class entries) over the 1,096-day observation horizon."
        ),
        (
            f"2. Audited hurried time-weighting and non-informative Markov estimators: raw DEGRADED visit shares file Hydraulic Actuators at {C_MAP['Hydraulic Actuators']['s1_direct']:.2f}, Pressure Manifolds at {C_MAP['Pressure Manifolds']['s1_direct']:.2f}, and Switchgear Breakers at {C_MAP['Switchgear Breakers']['s1_direct']:.2f} per 1,000 unit-days. Deterministic Voronoi half-intervals bounded by panel edges ({C_MAP['Hydraulic Actuators']['s1_voronoi']:.2f}, {C_MAP['Pressure Manifolds']['s1_voronoi']:.2f}, {C_MAP['Switchgear Breakers']['s1_voronoi']:.2f}), forward-fill LOCF ({C_MAP['Hydraulic Actuators']['s1_locf']:.2f}, {C_MAP['Pressure Manifolds']['s1_locf']:.2f}, {C_MAP['Switchgear Breakers']['s1_locf']:.2f}), observed-window weighting ({C_MAP['Hydraulic Actuators']['s1_obs_win']:.2f}, {C_MAP['Pressure Manifolds']['s1_obs_win']:.2f}, {C_MAP['Switchgear Breakers']['s1_obs_win']:.2f}), and a non-informative 2-state CTMC ({C_MAP['Hydraulic Actuators']['s1_ctmc_noninf']:.2f}, {C_MAP['Pressure Manifolds']['s1_ctmc_noninf']:.2f}, {C_MAP['Switchgear Breakers']['s1_ctmc_noninf']:.2f}) all agree closely while inverting Hydraulic Actuators and Switchgear Breakers because they assume state-independent visit arrivals. On held-out 2026 90-day next-visit probability contrasts (`P(visit <= 90 days | DEGRADED) - P(visit <= 90 days | NORMAL)`), Hydraulic Actuators exhibits {C_MAP['Hydraulic Actuators']['f1_2026_obs_pp']:+.2f} percentage points whereas Switchgear Breakers exhibits {C_MAP['Switchgear Breakers']['f1_2026_obs_pp']:+.2f} percentage points, refuting all state-independent estimators at RMSE {FAL['f1_rigorous']:.2f} percentage points and strict 2024 to 2025 pooled national arrival-ratio MMPP (`nu_1 / nu_0 = {FAL['s1_pooled_ratio_2425']:.4f}`) at {FAL['f1_pooled_ratio']:.2f} percentage points versus {FAL['f1_golden']:.2f} percentage points for per-class MMPP."
        ),
        (
            f"3. Fitted per-class continuous-time 2-state Markov-modulated Poisson process (MMPP) maximum likelihood via BFGS with exact 2 x 2 matrix exponential `exp((Q - diag(nu_0, nu_1)) * dt)` across every registered unit's full interval sequence (initial wait, inter-visit intervals, right-censored tail, and zero-visit unit survival probability over 1,096 days). Recovered opposite-signed state-dependent arrival ratios `nu_1 / nu_0`: Hydraulic Actuators {C_MAP['Hydraulic Actuators']['s1_nu_ratio']:.2f} (`q01 = {C_MAP['Hydraulic Actuators']['s1_q01']:.5f}`, `q10 = {C_MAP['Hydraulic Actuators']['s1_q10']:.5f}`), Switchgear Breakers {C_MAP['Switchgear Breakers']['s1_nu_ratio']:.2f} (`q01 = {C_MAP['Switchgear Breakers']['s1_q01']:.5f}`, `q10 = {C_MAP['Switchgear Breakers']['s1_q10']:.5f}`), and Pressure Manifolds {C_MAP['Pressure Manifolds']['s1_nu_ratio']:.2f}. Restricting all seven classes to a pooled arrival-rate ratio collapses Hydraulic Actuators to {C_MAP['Hydraulic Actuators']['s1_pooled_ratio']:.2f} and inflates Switchgear Breakers to {C_MAP['Switchgear Breakers']['s1_pooled_ratio']:.2f}, while inverse-multiplicity unit weighting still misses at {C_MAP['Hydraulic Actuators']['s1_inv_mult']:.2f} and {C_MAP['Switchgear Breakers']['s1_inv_mult']:.2f}."
        ),
        (
            "4. Computed stationary degraded occupancy `1,000 * q01 / (q01 + q10)` per class and verified stability across 12 valid MMPP specifications (stationary, free initial state `p0`, L2-penalized at 0.05 and 0.15, discrete 1-day / 3-day / 7-day grids, 2024 to 2025 and 2025 to 2026 sub-windows, 90-day burn-in, top-2% visit trimming, and 60-day burn-in with free `p0`)."
        ),
        (
            "5. Result: continuous-time degraded-state occupancy rate (per 1,000 active unit-days) is "
            + "; ".join(f"{c} {C_MAP[c]['s1_golden']:.2f} (band {_fmt_band(C_MAP[c]['s1_band'])})" for c in CLASSES)
            + "."
        ),
        "",
        "Independent step 2: Unanchored severe repair-claim tail exceedance rate (> EUR 85.0 thousand per 1,000 field claims)",
        (
            f"1. Reconciled `field_appraisal_brackets_2024_2026.csv` ({CL['appr_raw_rows']:,} raw rows with UTF-8 BOM stripped; {CL['appr_dups_dropped']:,} exact `claim_id` duplicates removed leaving {CL['appr_clean_rows']:,} deduplicated preliminary field adjuster appraisals across six fixed EUR brackets `[0, 22, 45, 85, 135, 200, inf)` thousand) and joined `intake_worksheet_assignments.csv` ({CL['ws_assign_rows']:,} intake records, parsing {CL['ws_assign_dmy_rows']:,} Austrian DD.MM.YYYY intake dates in Lower Austria and Styria, every intake date preceding or matching assessment date) plus `worksheet_reference_schedule.csv` (`WS_1` EUR 16.0 thousand, `WS_2` EUR 42.0 thousand, `WS_3` EUR 126.0 thousand) per {WD.BASIS_NAME} Sections 1.2 and 2.2."
        ),
        (
            f"2. Confirmed uniform independent worksheet rotation empirically across all seven classes (`chi-square = {CL['s2_balance_chi2_cls']:.2f}`, `p = {CL['s2_balance_p_cls']:.4f}`) and adjuster desks (`chi-square = {CL['s2_balance_chi2_desk']:.2f}`, `p = {CL['s2_balance_p_desk']:.4f}`), matching the documented intake protocol, then audited hurried bracket estimators: raw empirical > EUR 85.0 thousand shares file Cryogenic Valves at {C_MAP['Cryogenic Valves']['s2_direct']:.2f}, Optical Encoders at {C_MAP['Optical Encoders']['s2_direct']:.2f}, and Pressure Manifolds at {C_MAP['Pressure Manifolds']['s2_direct']:.2f} per 1,000 claims; pooled interval-censored LogNormal MLE files {C_MAP['Cryogenic Valves']['s2_pooled_ic']:.2f}, {C_MAP['Optical Encoders']['s2_pooled_ic']:.2f}, and {C_MAP['Pressure Manifolds']['s2_pooled_ic']:.2f}; restricting to middle edition `WS_2` files {C_MAP['Cryogenic Valves']['s2_mid_arm']:.2f}, {C_MAP['Optical Encoders']['s2_mid_arm']:.2f}, and {C_MAP['Pressure Manifolds']['s2_mid_arm']:.2f}; edition fixed effects without variance decompression collapse Cryogenic Valves to {C_MAP['Cryogenic Valves']['s2_arm_fe']:.2f}; and debiasing location while holding the compressed within-edition SD still collapses Cryogenic Valves to {C_MAP['Cryogenic Valves']['s2_mean_only']:.2f} and Pressure Manifolds to {C_MAP['Pressure Manifolds']['s2_mean_only']:.2f}. Tabulating observed > EUR 85.0 thousand shares across rotated editions exposes strong pull and dispersion compression: Cryogenic Valves shifts from {C_MAP['Cryogenic Valves']['s2_arm_obs_tail'][0]:.2f} (`WS_1`) to {C_MAP['Cryogenic Valves']['s2_arm_obs_tail'][1]:.2f} (`WS_2`) to {C_MAP['Cryogenic Valves']['s2_arm_obs_tail'][2]:.2f} (`WS_3`), while Optical Encoders shifts from {C_MAP['Optical Encoders']['s2_arm_obs_tail'][0]:.2f} to {C_MAP['Optical Encoders']['s2_arm_obs_tail'][1]:.2f} to {C_MAP['Optical Encoders']['s2_arm_obs_tail'][2]:.2f}. On held-out 2026 `WS_3` six-bracket proportions predicted strictly from 2024 to 2025 `WS_1` and `WS_2`, direct proportions suffer RMSE {FAL['f2_direct']:.2f} percentage points, pooled interval MLE suffers {FAL['f2_rigorous']:.2f} percentage points, and pooled national shared-gamma (`{FAL['s2_pooled_gamma_2425_12']:.4f}` on 2024 to 2025 `WS_1`/`WS_2`; `{FAL['s2_pooled_gamma_val']:.4f}` full sample) suffers {FAL['f2_pooled_gamma']:.2f} percentage points versus {FAL['f2_golden']:.2f} percentage points for per-class joint decompression."
        ),
        (
            f"3. Fitted per-class joint 3-edition interval-censored LogNormal maximum likelihood via BFGS over each class's 3 x 6 edition-by-bracket matrix under multiplicative log-scale anchoring `mu_a = (1 - gamma_g) * mu_g + gamma_g * log(A_a)` and `sigma_a = (1 - gamma_g) * sigma_g`, recovering class-specific pull (`Cryogenic Valves {C_MAP['Cryogenic Valves']['s2_gam']:.4f}`, `Optical Encoders {C_MAP['Optical Encoders']['s2_gam']:.4f}`, `Pressure Manifolds {C_MAP['Pressure Manifolds']['s2_gam']:.4f}`). An additive linear-scale Normal anchoring rival is rejected across every class by {fig['constants']['s2_min_nll_penalty']:.1f} to {fig['constants']['s2_max_nll_penalty']:.1f} NLL units ({fig['constants']['s2_tot_nll_penalty']:.1f} NLL total with a `1e-12` cell-probability floor; Cryogenic Valves {C_MAP['Cryogenic Valves']['s2_additive_lin']:.2f}), multiplicative-anchored Gamma and Weibull severity families are rejected by multinomial goodness-of-fit (LogNormal total deviance `G^2 = {FAL['s2_ln_g2_tot']:.1f}` vs Gamma `{FAL['s2_gamma_g2_tot']:.1f}`, `+{FAL['s2_gamma_nll_delta_tot']:.1f}` NLL; Weibull `+{FAL['s2_weibull_nll_delta_tot']:.1f}` NLL at the `1e-12` floor), and model-free fixed-point binary probit evaluated at `A = 85.0` corroborates Cryogenic Valves at {C_MAP['Cryogenic Valves']['s2_probit_at_85']:.2f} and Pressure Manifolds at {C_MAP['Pressure Manifolds']['s2_probit_at_85']:.2f} per 1,000 claims (refuting location-only debiasing)."
        ),
        (
            "4. Evaluated each class's underlying unanchored tail exceedance `1,000 * (1 - Phi((log(85.0) - mu_g) / sigma_g))` per Section 2.2 and verified convergence across 12 valid anchoring-decompression estimators (LogNormal, Student-t with 12 and 20 degrees of freedom, heavy-tailed Log-Logistic, minimum-chi-square, Huberized bin-count MLE, weighted and unweighted two-step per-edition inversion, outer editions `WS_1` and `WS_3` only, 5-bracket collapse, 2024 to 2025 subsample, and probit-CDF WLS), plus a multiplicative-anchored Inverse Gaussian check admitted inside the Step 2 bands."
        ),
        (
            "5. Result: unanchored severe repair-claim tail exceedance rate (> EUR 85.0 thousand per 1,000 field claims) is "
            + "; ".join(f"{c} {C_MAP[c]['s2_golden']:.2f} (band {_fmt_band(C_MAP[c]['s2_band'])})" for c in CLASSES)
            + "."
        ),
        "",
        "Independent step 3: FY2028 expected annual SLA-breach excess disruption hours (> 2.0 hours per day per fleet-block)",
        (
            f"1. Reconciled `unit_disruption_events_2024_2026.csv` ({CL['ev_raw_rows']:,} raw tickets; {CL['ev_void_dropped']:,} `VOID_DUP` entries excluded leaving {CL['ev_clean_rows']:,} `POSTED` tickets summing to `daily_load_exceedances_2024_2026.csv`'s {CL['daily_rows']:,} class-days within {CL['ev_recon_max_diff']:.6f} hours), joined `service_batch_log_2024_2026.csv` ({CL['batch_rows']:,} scheduled servicing cycles with `clearance_ratio`), and extracted the ratified `2026-12-10` FY2028 timetable from `fy2028_servicing_timetable.csv` ({CL['tt_ratified_rows']} ratified rows across a standardized 365-day year excluding the February leap day; {CL['tt_superseded_rows']} superseded `2026-09-18` draft rows excluded per the Trustees briefing note and Section 1.2)."
        ),
        (
            f"2. Audited static and calendar-decay shortcuts: historical annual SLA-breach excess hours file Centrifugal Pumps at {C_MAP['Centrifugal Pumps']['s3_direct_hist']:.2f}, Compressor Trains at {C_MAP['Compressor Trains']['s3_direct_hist']:.2f}, and Pressure Manifolds at {C_MAP['Pressure Manifolds']['s3_direct_hist']:.2f}. Fitting an in-window linear servicing ramp plus per-class flexible non-service load hinge-splines (knots at load 55, 70, and 85; point-mean excess without misspecified-model variance smearing) achieves strong in-window fit yet attributes historical carryover spikes to fixed class load sensitivity, inverting both reversing classes under FY2028 timetables (`Centrifugal Pumps {C_MAP['Centrifugal Pumps']['s3_class_gam']:.2f}` when compressed from historical bimodal median `clearance_ratio` {C_MAP['Centrifugal Pumps']['hist_median_clearance_ratio']:.3f}, mean {C_MAP['Centrifugal Pumps']['hist_mean_clearance_ratio']:.3f}, to {C_MAP['Centrifugal Pumps']['fy28_clearance_ratio']:.2f}; `Compressor Trains {C_MAP['Compressor Trains']['s3_class_gam']:.2f}` when expanded from historical bimodal median {C_MAP['Compressor Trains']['hist_median_clearance_ratio']:.3f}, mean {C_MAP['Compressor Trains']['hist_mean_clearance_ratio']:.3f}, to {C_MAP['Compressor Trains']['fy28_clearance_ratio']:.2f}; `Pressure Manifolds {C_MAP['Pressure Manifolds']['s3_class_gam']:.2f}`). Replacing load splines with an exponential calendar-time decay feature (`max(0, 0.90 - clearance_ratio)` deposited on servicing days, decaying by `rho = 0.95` on non-service days alongside quadratic load `(1, L/50, (L/50)^2)`, scored with servicing-day Normal smearing and non-service point-mean excess) smears backlog across ordinary days below the 2.0-hour daily tolerance and still collapses Centrifugal Pumps to {C_MAP['Centrifugal Pumps']['s3_calendar_ema']:.2f} and inflates Compressor Trains to {C_MAP['Compressor Trains']['s3_calendar_ema']:.2f}. On held-out 2026 non-service surge days (`daily_load_index > 70.0`), pooled load with a hinge at load 70 (`1, L/50, (L/50)^2, max(0, L - 70)/20`) suffers RMSE {FAL['f3_direct']:.3f} hours per day, per-class load splines suffer {FAL['f3_rigorous']:.3f} hours per day, and calendar-time EMA suffers {FAL['f3_calendar_ema']:.3f} hours per day versus {FAL['f3_golden']:.3f} hours per day for the dormant cycle-backlog surge-release model."
        ),
        (
            f"3. Fitted the two-regime operational disruption model jointly across all seven classes: on servicing days, OLS recovers linear in-window disruption `alpha_in = {PHYS['alpha_in']:.3f}` plus `beta_in = {PHYS['beta_in']:.3f} * clearance_ratio` (`sig_in = {PHYS['sig_in']:.3f}` hours); on non-service days, BFGS jointly estimates quadratic baseline load disruption (with scaled load `z = daily_load_index / 50.0`, `base_a0 = {PHYS['base_a0']:.3f}`, `base_a1 = {PHYS['base_a1']:.3f}`, `base_a2 = {PHYS['base_a2']:.3f}`), dormant cycle-backlog deposition `c_dep = {PHYS['c_dep']:.2f}` hours per unit deficit below `q_ref = {PHYS['q_ref']:.3f}` (initialized at `B_0 = 1.0 * c_dep * max(0, q_ref - q_bar_hist)` on `2024-01-01`, verified against free-`B_0` and zero-`B_0` with 60-day burn-in drop), and surge-day depletion release `frac = 1 - exp(-r_rel * (L - l_crit) / 20)` with `r_rel = {PHYS['r_rel']:.3f}` and `l_crit = {PHYS['l_crit']:.2f}` (`sig_non = {PHYS['sig_non']:.3f}` hours)."
        ),
        (
            f"4. Evaluated steady-state annual run-rate disruption per Section 2.3 by burning in one full 365-day steady-state cycle (`B_ss`) under each class's ratified FY2028 365-day servicing timetable across each of the three consecutive 365-day historical 2024 to 2026 load trajectories (verified within {fig['constants']['steady_state_align_tol_pct']:.1f}% of explicitly dropping `2024-02-29` at Pressure Manifolds {fig['constants']['s3_pm_drop_feb29']:.2f} and fiscal July-to-June rotation, all inside Step 3 bands), integrated expected daily SLA-breach excess `E[max(0, Y_t - 2.0)]` across both servicing and non-service days under Normal residual convolution, averaged across the three annual load trajectories, and verified stability across 12 valid surge-release specifications (exponential, Michaelis-Menten, and capped-linear release under OLS, Huber, and Charbonnier robust losses; free `B_0`; zero-`B_0` with 60-day burn-in exclusion; class baseline fixed effects; nonparametric empirical residual smearing; and 2024 to 2025 training subsample)."
        ),
        (
            "5. Result: FY2028 expected annual SLA-breach excess disruption hours (> 2.0 hours per day per fleet-block) is "
            + "; ".join(f"{c} {C_MAP[c]['s3_golden']:.2f} (band {_fmt_band(C_MAP[c]['s3_band'])})" for c in CLASSES)
            + "."
        ),
        "",
        "Combine",
        (
            f"Per {WD.BASIS_NAME} Sections 1.3 and 2.4, each equipment class's unrounded FY2028 expected composite reliability loss burden per 1,000 active unit-years (EUR thousands) combines the three independent component rates linearly as `L_g = 0.55 * R1_g + 1.05 * R2_g + 0.60 * R3_g`: "
            + ", ".join(f"{c} EUR {C_MAP[c]['total_burden_eur_k']:.2f} thousand" for c in sorted(CLASSES, key=lambda x: -C_MAP[x]["total_burden_unrounded"]))
            + f". Against the EUR 265.0 thousand and EUR 365.0 thousand treaty retention boundaries, {cede_str} clear EUR 365.0 thousand for Cede (Full Reinsurance), {co_str} sits mid-band between EUR 265.0 thousand and EUR 365.0 thousand for Co-Insure (50% Quota Share), and {ret_str} stay strictly below EUR 265.0 thousand for Retain (Self-Insure)."
        ),
        (
            f"Independence and robustness verification confirm that every independent step is required and zero valid specifications move any class across a retention line: dropping only Step 1 to Voronoi half-intervals drops Hydraulic Actuators to EUR {RT['drop_S1']['totals']['Hydraulic Actuators']:.2f} thousand (Co-Insure) and lifts Switchgear Breakers to EUR {RT['drop_S1']['totals']['Switchgear Breakers']:.2f} thousand (Co-Insure); dropping only Step 2 to pooled interval MLE drops Cryogenic Valves to EUR {RT['drop_S2']['totals']['Cryogenic Valves']:.2f} thousand (Co-Insure) and lifts Optical Encoders to EUR {RT['drop_S2']['totals']['Optical Encoders']:.2f} thousand (Co-Insure); dropping only Step 3 to per-class load splines drops Centrifugal Pumps to EUR {RT['drop_S3']['totals']['Centrifugal Pumps']:.2f} thousand (Retain) and lifts Compressor Trains to EUR {RT['drop_S3']['totals']['Compressor Trains']:.2f} thousand (Cede); and taking all three standard shortcuts together assigns zero classes to Cede and misclassifies six of seven classes. "
            f"Every one-fact partial repair also breaks the placement (pooled-ratio Step 1 drops Hydraulic Actuators to EUR {RT['ofs_S1']['totals']['Hydraulic Actuators']:.2f} thousand; location-only Step 2 drops Cryogenic Valves to EUR {RT['ofs_S2']['totals']['Cryogenic Valves']:.2f} thousand; calendar-EMA Step 3 drops Centrifugal Pumps to EUR {RT['ofs_S3']['totals']['Centrifugal Pumps']:.2f} thousand). "
            f"Across all {fig['cartesian_combos']:,} Cartesian crosses of the 12 valid estimators per step (36 single-step variants), 0 flips occur on any of the seven classes: the worst Cartesian margin to any retention line across all 1,728 models is EUR {fig['worst_cartesian_margin_eur_k']:.2f} thousand on {fig['worst_cartesian_class']}, and the tightest golden margin-to-half-band ratio is {fig['nearest_margin_ratio_halfband']:.2f} times on {fig['nearest_halfband_class']}. All deterministic BFGS, L-BFGS-B, matrix-exponential, and OLS optimizations require no random sampling seed."
        ),
        "",
    ]

    # 4. Alternative Answers / Paths
    lines += [
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Step 1 free-initial-state `p0` MMPP MLE or weakly L2-penalized (`lambda = 0.05` / `0.15`) continuous-time MMPP MLE: Hydraulic Actuators {V1['mmpp_free_p0']['Hydraulic Actuators']:.2f} / {V1['mmpp_l2_005']['Hydraulic Actuators']:.2f}, Switchgear Breakers {V1['mmpp_free_p0']['Switchgear Breakers']:.2f} / {V1['mmpp_l2_005']['Switchgear Breakers']:.2f}, Pressure Manifolds {V1['mmpp_free_p0']['Pressure Manifolds']:.2f} / {V1['mmpp_l2_005']['Pressure Manifolds']:.2f} per 1,000 unit-days (all inside Step 1 bands; preserves the identical seven-class FY2028 call).",
        f"2. Step 1 discrete-time 1-day or 7-day grid Markov-modulated Poisson approximation or 90-day burn-in landmark MMPP: Hydraulic Actuators {V1['mmpp_grid_1d']['Hydraulic Actuators']:.2f} / {V1['mmpp_grid_7d']['Hydraulic Actuators']:.2f} / {V1['mmpp_burn_90d']['Hydraulic Actuators']:.2f}, Switchgear Breakers {V1['mmpp_grid_1d']['Switchgear Breakers']:.2f} / {V1['mmpp_grid_7d']['Switchgear Breakers']:.2f} / {V1['mmpp_burn_90d']['Switchgear Breakers']:.2f}, Pressure Manifolds {V1['mmpp_grid_1d']['Pressure Manifolds']:.2f} / {V1['mmpp_grid_7d']['Pressure Manifolds']:.2f} / {V1['mmpp_burn_90d']['Pressure Manifolds']:.2f} (inside bands; identical call).",
        f"3. Step 2 Student-t(12), heavy-tailed Log-Logistic, or multiplicative-anchored Inverse Gaussian joint 3-edition anchoring decompression MLE: Cryogenic Valves {V2['t12_joint_mle']['Cryogenic Valves']:.2f} / {V2['ll_joint_mle']['Cryogenic Valves']:.2f} / {C_MAP['Cryogenic Valves']['s2_invgauss']:.2f}, Optical Encoders {V2['t12_joint_mle']['Optical Encoders']:.2f} / {V2['ll_joint_mle']['Optical Encoders']:.2f} / {C_MAP['Optical Encoders']['s2_invgauss']:.2f}, Pressure Manifolds {V2['t12_joint_mle']['Pressure Manifolds']:.2f} / {V2['ll_joint_mle']['Pressure Manifolds']:.2f} / {C_MAP['Pressure Manifolds']['s2_invgauss']:.2f} per 1,000 claims (inside bands; Inverse Gaussian passes multinomial GOF `G^2 = {FAL['s2_ig_g2_tot']:.1f}`, `+{FAL['s2_ig_nll_delta_tot']:.1f}` NLL and preserves the identical call; Gamma and Weibull preserve all seven tiers but are rejected by `G^2 = {FAL['s2_gamma_g2_tot']:.1f}` vs LogNormal `{FAL['s2_ln_g2_tot']:.1f}`, `+{FAL['s2_gamma_nll_delta_tot']:.1f}` and `+{FAL['s2_weibull_nll_delta_tot']:.1f}` NLL).",
        f"4. Step 2 minimum-chi-square joint LogNormal, weighted two-step per-edition linear inversion, or probit-CDF WLS: Cryogenic Valves {V2['min_chi2_ln']['Cryogenic Valves']:.2f} / {V2['twostep_wls']['Cryogenic Valves']:.2f} / {V2['probit_wls']['Cryogenic Valves']:.2f}, Optical Encoders {V2['min_chi2_ln']['Optical Encoders']:.2f} / {V2['twostep_wls']['Optical Encoders']:.2f} / {V2['probit_wls']['Optical Encoders']:.2f}, Pressure Manifolds {V2['min_chi2_ln']['Pressure Manifolds']:.2f} / {V2['twostep_wls']['Pressure Manifolds']:.2f} / {V2['probit_wls']['Pressure Manifolds']:.2f} (inside bands; identical call).",
        f"5. Step 3 Michaelis-Menten saturating or capped-linear surge-release dormant-backlog models under OLS or Huber loss: Centrifugal Pumps {V3['mm_ols']['Centrifugal Pumps']:.2f} / {V3['lincap_ols']['Centrifugal Pumps']:.2f} / {V3['exp_huber']['Centrifugal Pumps']:.2f}, Compressor Trains {V3['mm_ols']['Compressor Trains']:.2f} / {V3['lincap_ols']['Compressor Trains']:.2f} / {V3['exp_huber']['Compressor Trains']:.2f}, Pressure Manifolds {V3['mm_ols']['Pressure Manifolds']:.2f} / {V3['lincap_ols']['Pressure Manifolds']:.2f} / {V3['exp_huber']['Pressure Manifolds']:.2f} excess hours per year (inside bands; identical call).",
        f"6. Step 3 free initial-backlog `B_0`, zero-`B_0` with 60-day burn-in exclusion, or nonparametric empirical residual-smearing SLA excess: Centrifugal Pumps {V3['est_b0']['Centrifugal Pumps']:.2f} / {V3['zero_b0_d60']['Centrifugal Pumps']:.2f} / {V3['emp_smear']['Centrifugal Pumps']:.2f}, Compressor Trains {V3['est_b0']['Compressor Trains']:.2f} / {V3['zero_b0_d60']['Compressor Trains']:.2f} / {V3['emp_smear']['Compressor Trains']:.2f}, Pressure Manifolds {V3['est_b0']['Pressure Manifolds']:.2f} / {V3['zero_b0_d60']['Pressure Manifolds']:.2f} / {V3['emp_smear']['Pressure Manifolds']:.2f} (all 1,728 Cartesian crosses hold the identical seven-class FY2028 placement).",
        "",
        "Tempting wrong approaches:",
        f"1. Voronoi half-intervals, LOCF, or non-informative CTMC on Step 1 (Hydraulic Actuators {C_MAP['Hydraulic Actuators']['s1_voronoi']:.2f} / {C_MAP['Hydraulic Actuators']['s1_locf']:.2f} / {C_MAP['Hydraulic Actuators']['s1_ctmc_noninf']:.2f}, Switchgear Breakers {C_MAP['Switchgear Breakers']['s1_voronoi']:.2f} / {C_MAP['Switchgear Breakers']['s1_locf']:.2f} / {C_MAP['Switchgear Breakers']['s1_ctmc_noninf']:.2f}), pooled interval LogNormal MLE or empirical balanced shares on Step 2 (Cryogenic Valves {C_MAP['Cryogenic Valves']['s2_pooled_ic']:.2f} / {C_MAP['Cryogenic Valves']['s2_direct']:.2f}, Optical Encoders {C_MAP['Optical Encoders']['s2_pooled_ic']:.2f} / {C_MAP['Optical Encoders']['s2_direct']:.2f}), and per-class non-service load hinge-splines or historical SLA averages on Step 3 (Centrifugal Pumps {C_MAP['Centrifugal Pumps']['s3_class_gam']:.2f} / {C_MAP['Centrifugal Pumps']['s3_direct_hist']:.2f}, Compressor Trains {C_MAP['Compressor Trains']['s3_class_gam']:.2f} / {C_MAP['Compressor Trains']['s3_direct_hist']:.2f}; combined default assigns zero classes to Cede and misclassifies six of seven classes): ruled out by {WD.BASIS_NAME} Sections 2.1 to 2.3 operational definitions (continuous active unit scope including zero-visit units, independent preliminary appraisal worksheet rotation, and steady-state 365-day FY2028 servicing timetable coverage) and Section 3.1 chronological 2026 verification checks (F1 {FAL['f1_rigorous']:.2f} vs {FAL['f1_golden']:.2f} percentage points, F2 {FAL['f2_rigorous']:.2f} vs {FAL['f2_golden']:.2f} percentage points, F3 {FAL['f3_rigorous']:.3f} vs {FAL['f3_golden']:.3f} hours per day; composite {FAL['comp_rigorous']:.2f} to {FAL['comp_direct']:.2f} times worse).",
        f"2. Partial one-fact repairs pooling one national arrival-rate ratio on Step 1 (Hydraulic Actuators {C_MAP['Hydraulic Actuators']['s1_pooled_ratio']:.2f}, Switchgear Breakers {C_MAP['Switchgear Breakers']['s1_pooled_ratio']:.2f}), debiasing location without `(1 - gamma_g)` variance decompression or pooling one national gamma (`{FAL['s2_pooled_gamma_val']:.4f}` full sample; `{FAL['s2_pooled_gamma_2425_12']:.4f}` on 2024 to 2025 `WS_1`/`WS_2`) on Step 2 (Cryogenic Valves {C_MAP['Cryogenic Valves']['s2_mean_only']:.2f} / {C_MAP['Cryogenic Valves']['s2_pooled_gamma']:.2f}, Optical Encoders {C_MAP['Optical Encoders']['s2_mean_only']:.2f} / {C_MAP['Optical Encoders']['s2_pooled_gamma']:.2f}), or calendar-time exponential backlog decay without surge-gated release on Step 3 (Centrifugal Pumps {C_MAP['Centrifugal Pumps']['s3_calendar_ema']:.2f}, Compressor Trains {C_MAP['Compressor Trains']['s3_calendar_ema']:.2f}): each flips the underwriting call alone; location-only Step 2 is ruled out by multiplicative log-anchoring coherence (`sigma_a = (1 - gamma_g) * sigma_g`) and model-free fixed-point binary probit at `A = 85.0` (Cryogenic Valves {C_MAP['Cryogenic Valves']['s2_probit_at_85']:.2f}, Pressure Manifolds {C_MAP['Pressure Manifolds']['s2_probit_at_85']:.2f}), while pooled arrival ratio, pooled national gamma, and calendar-time EMA are ruled out by {WD.BASIS_NAME} Section 3.1 chronological 2026 verification checks ({FAL['f1_pooled_ratio']:.2f} vs {FAL['f1_golden']:.2f} percentage points, {FAL['f2_pooled_gamma']:.2f} vs {FAL['f2_golden']:.2f} percentage points, {FAL['f3_calendar_ema']:.3f} vs {FAL['f3_golden']:.3f} hours per day; composite {FAL['comp_one_fact']:.2f} times worse).",
        "",
    ]

    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md"
    return text


def main():
    fig = _load_figures()
    txt = build_submission(fig)
    with open(SUB_PATH, "w", encoding="utf-8") as fh:
        fh.write(txt)
    print(f"Wrote {SUB_PATH} ({len(txt):,} bytes)")


if __name__ == "__main__":
    main()
