#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 14): Emit task6/submission.md strictly from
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

NETWORKS = WD.NETWORKS


def _load_figures():
    with open(FIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _fmt_band(b):
    return f"{b[0]:.2f} to {b[1]:.2f}"


def build_submission(fig):
    N = fig["networks"]
    C = fig["cleaning"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    V1 = fig["variants_s1"]
    V2 = fig["variants_s2"]
    V3 = fig["variants_s3"]

    def _join_and(items):
        if len(items) <= 1:
            return "".join(items)
        return ", ".join(items[:-1]) + ", and " + items[-1]

    top3_names = _join_and([f"{g} {WD.NETWORK_META[g]['name']}" for g in fig["top3_ordered"]])
    ru = fig["runner_up"]
    ru_name = f"{ru} {WD.NETWORK_META[ru]['name']}"
    defer_names = _join_and([f"{g} {WD.NETWORK_META[g]['name']}" for g in fig["deferred_ordered"]])

    call_sentence = (
        f"Prioritize {top3_names} for 2027 reliability intervention under Standard {WD.STANDARD_ID}, "
        f"with {ru_name} as fourth-ranked next-in-line runner-up, and keep {defer_names} on routine monitoring."
    )

    lines = []
    # 0. Tags
    lines += [
        "## Tags",
        "Domain: General Statistics & Data Science",
        "Subdomain: Missing Data, Censoring & Measurement Error",
        "Task type: Regional Reliability Distribution Estimation and Priority Triage",
        "Analysis type: Descriptive & Distribution",
        "",
    ]

    # 1. Final Recommendation (sentence 1 call only, zero Combine figures!)
    lines += [
        "## Final Recommendation",
        (
            f"{call_sentence} "
            f"Estimated 2027 unanchored major repair-severity exceedance above NZD 100.0 thousand peaks at AKL-01 Auckland at {N['AKL-01']['s1_golden']:.2f} per 1,000 service incidents, compared with {N['NPE-07']['s1_golden']:.2f} at NPE-07 Napier and {N['CHC-03']['s1_golden']:.2f} at CHC-03 Christchurch. "
            f"Estimated 2027 between-calibration out-of-tolerance operating-day rate above plus or minus 4.0 mV peaks at WLG-02 Wellington at {N['WLG-02']['s2_golden']:.2f} per 1,000 active rig-days, versus {N['NPE-07']['s2_golden']:.2f} at NPE-07 Napier and {N['TRG-05']['s2_golden']:.2f} at TRG-05 Tauranga. "
            f"Estimated 2027 population post-commissioning severe-fault prevalence peaks at HLZ-04 Hamilton at {N['HLZ-04']['s3_golden']:.2f} per 1,000 commissioned modules, versus {N['DUD-06']['s3_golden']:.2f} at DUD-06 Dunedin and {N['NPE-07']['s3_golden']:.2f} at NPE-07 Napier."
        ),
        "",
    ]

    # 2. Supplementary Questions
    lines += [
        "## Supplementary Questions",
        "",
        f"### {WD.GOLDEN_FILES['csv']}",
        "Ranked seven-network triage CSV carrying projected 2027 component rates per 1,000 exposures, weighted component losses, total expected loss per 100 active rigs, screen clearance, and triage designation.",
        "",
        "1. Estimated 2027 unanchored major field repair-severity tail rate (> NZD 100.0 thousand per 1,000 service incidents):",
    ]
    for ch, g in zip("abcdefg", NETWORKS):
        r = N[g]
        lines.append(f"   {ch}. {g} ({r['network_name']}): {r['s1_golden']:.2f} per 1,000 incidents (band {_fmt_band(r['s1_band'])}).")

    lines += [
        "",
        "2. Estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/- 4.0 mV per 1,000 active rig-days under APPROVED_2027 cadences):",
    ]
    for ch, g in zip("abcdefg", NETWORKS):
        r = N[g]
        lines.append(f"   {ch}. {g} ({r['network_name']}): {r['s2_golden']:.2f} per 1,000 active rig-days (band {_fmt_band(r['s2_band'])}).")

    lines += [
        "",
        "3. Estimated 2027 population post-commissioning severe-fault prevalence (per 1,000 commissioned modules):",
    ]
    for ch, g in zip("abcdefg", NETWORKS):
        r = N[g]
        lines.append(f"   {ch}. {g} ({r['network_name']}): {r['s3_golden']:.2f} per 1,000 modules (band {_fmt_band(r['s3_band'])}).")

    lines += [
        "",
        f"### {WD.GOLDEN_FILES['xlsx']}",
        "Eight-sheet formula-driven Excel workbook linking component distribution estimates, 2026 archive verification checks, 36 valid estimator variants, shortcut audits, and archive conformance controls.",
        "",
        f"### {WD.GOLDEN_FILES['pptx']}",
        "Five-slide executive briefing deck opening with the 2027 priority slate, stacked component loss chart, per-stream statistical evidence, and 1,728-combination robustness chart.",
        "",
        "4. Chronological 2024 to 2025 trained, observable 2026 verification RMSEs across all three quality streams:",
        f"   a. Held-out 2026 Arm-H (NZD 155.0 thousand opening reference band) six-bracket proportion RMSE: joint per-network anchoring decompression {FAL['f1_golden']:.2f} percentage points versus pooled interval-censored MLE {FAL['f1_pooled_mle']:.2f} percentage points, unanchored single-arm average LogNormal (fitting 2024 to 2025 Arms L and M separately and projecting average location and SD to Arm H) {FAL['f1_arm_fe']:.2f} percentage points, direct raw proportions {FAL['f1_direct']:.2f} percentage points, and pooled national shared-gamma anchoring {FAL['f1_ofs_pooled_gamma']:.2f} percentage points.",
        f"   b. Held-out 2026 peer-adjusted reset-day excess RMS jump RMSE: per-cycle Empirical Bayes variance-components model {FAL['f2_golden']:.3f} mV versus 2024 to 2025 peer-demeaned rig SD {FAL['f2_direct']:.3f} mV, two-way fixed effects slope {FAL['f2_twfe_mean']:.3f} mV, per-rig REML slope (excluding initial pre-first-reset days) {FAL['f2_per_rig_reml']:.3f} mV, and unshrunk per-cycle OLS (minimum cycle length 12 operating days) {FAL['f2_ofs_unshrunk']:.3f} mV.",
        f"   c. Held-out 2026 Tier-4 minus Tier-1 observed severe-fault shift RMSE: per-network Bivariate-Probit MNAR MLE {FAL['f3_golden']:.2f} percentage points versus complete-case and MAR AIPW {FAL['f3_mar_aipw']:.2f} percentage points and pooled national shared-rho Bivariate-Probit {FAL['f3_ofs_pooled_rho']:.2f} percentage points.",
        f"   d. Composite normalized 2026 verification error ratio (fitted model = 1.00): rigorous default shortcuts {FAL['comp_rigorous']:.2f} times, direct raw defaults {FAL['comp_direct']:.2f} times, arm-FE plus per-rig REML plus MAR AIPW {FAL['comp_armfe_perrig_mar']:.2f} times, one-fact partial repairs (pooled national gamma, unshrunk per-cycle OLS, pooled national rho) {FAL['comp_ofs_all']:.2f} times, and uniform over-corrections {FAL['comp_over_all']:.2f} times.",
        "",
    ]

    # 3. Step-by-Step (STRICT zero cross-step citations inside independent steps!)
    lines += [
        "## Step-by-Step",
        "",
        "Independent step 1: Estimated 2027 unanchored major field repair-severity tail rate (> NZD 100.0 thousand per 1,000 service incidents)",
        (
            f"1. Reconciled `field_severity_brackets_2024_2026.csv` ({C['brackets_raw_rows']:,} raw rows; {C['brackets_dups_dropped']:,} exact `assessment_id` duplicates removed leaving {C['brackets_clean_rows']:,} assessments, {C['brackets_legacy_remapped']:,} legacy Q1 2024 depot codes mapped through `network_code_crosswalk.csv`) and joined `field_assessment_dispatch_2024_2026.csv` ({C['dispatch_rows']:,} dispatch packets, parsing {C['dispatch_dmy_parsed']:,} South Island DD/MM/YYYY dates) on `assessment_id` per Standard {WD.STANDARD_ID} Section 1.2."
        ),
        (
            f"2. Audited hurried bracket estimators ignoring the randomized opening reference bands (NZD 20.0, 52.0, and 155.0 thousand): pooled interval-censored LogNormal MLE files AKL-01 at {N['AKL-01']['s1_pooled_mle']:.2f}, CHC-03 at {N['CHC-03']['s1_pooled_mle']:.2f}, and NPE-07 at {N['NPE-07']['s1_pooled_mle']:.2f} per 1,000 incidents (direct raw > NZD 100.0 thousand share: AKL-01 {N['AKL-01']['s1_direct']:.2f}, CHC-03 {N['CHC-03']['s1_direct']:.2f}, NPE-07 {N['NPE-07']['s1_direct']:.2f}). Tabulating observed > NZD 100.0 thousand shares by randomized arm reveals massive starting-point pull and variance compression: AKL-01 shifts from {N['AKL-01']['s1_arm_obs_tail'][0]:.2f} (Form A20) to {N['AKL-01']['s1_arm_obs_tail'][1]:.2f} (Form B52) to {N['AKL-01']['s1_arm_obs_tail'][2]:.2f} (Form C155), while CHC-03 shifts from {N['CHC-03']['s1_arm_obs_tail'][0]:.2f} to {N['CHC-03']['s1_arm_obs_tail'][1]:.2f} to {N['CHC-03']['s1_arm_obs_tail'][2]:.2f}. Adding arm fixed effects without decompressing within-arm log-SD collapses AKL-01 to {N['AKL-01']['s1_arm_fe']:.2f}; debiasing only location while keeping the shared arm-FE within-arm SD leaves AKL-01 at {N['AKL-01']['s1_ofs_mean_only']:.2f} and NPE-07 at {N['NPE-07']['s1_ofs_mean_only']:.2f}, violating individual anchoring coherence (`log(C_obs) = (1 - gamma) * log(C) + gamma * log(A)` implies `sigma_a = (1 - gamma) * sigma`) and contradicting the model-free fixed-point binary probit evaluated at `A = 100` inside `[52, 155]` (`AKL-01 {N['AKL-01']['s1_probit_at_100']:.2f}`, `CHC-03 {N['CHC-03']['s1_probit_at_100']:.2f}`, `NPE-07 {N['NPE-07']['s1_probit_at_100']:.2f}`). On held-out 2026 Arm-H proportions trained on 2024 to 2025 Arms L and M, pooled MLE suffers RMSE {FAL['f1_pooled_mle']:.2f} percentage points, unanchored single-arm average LogNormal suffers {FAL['f1_arm_fe']:.2f} percentage points, and pooled national shared-gamma suffers {FAL['f1_ofs_pooled_gamma']:.2f} percentage points versus {FAL['f1_golden']:.2f} percentage points for per-network joint decompression."
        ),
        (
            f"3. Fitted per-network joint 3-arm interval-censored LogNormal maximum likelihood via BFGS over the 3 x 6 contingency count matrix (`[0, 25, 45, 70, 100, 145, inf)` NZD thousand), parameterizing each arm's log-severity distribution as `mu_a = (1 - gamma_g) * mu_g + gamma_g * log(A_a)` and `sigma_a = (1 - gamma_g) * sigma_g` with network-specific anchoring pull `gamma_g` (`AKL-01 {N['AKL-01']['s1_gamma']:.4f}`, `CHC-03 {N['CHC-03']['s1_gamma']:.4f}`, `NPE-07 {N['NPE-07']['s1_gamma']:.4f}`). Pooling one national `gamma` ({FAL['s1_pooled_gamma']:.4f}) misprices AKL-01 at {N['AKL-01']['s1_ofs_pooled_gamma']:.2f} and CHC-03 at {N['CHC-03']['s1_ofs_pooled_gamma']:.2f}, while applying a uniform anchoring inversion at `gamma = 0.66` to the unweighted arm-FE means and shared within-arm SD inflates NPE-07 to {N['NPE-07']['s1_over']:.2f}."
        ),
        (
            "4. Evaluated each network's unanchored tail exceedance `1,000 * (1 - Phi((log(100) - mu_g) / sigma_g))` per Section 3.1 and verified convergence across 12 valid anchoring-decompression estimators (LogNormal, Log-Logistic, Student-t with 12 and 20 degrees of freedom, minimum-chi-square, proportion WLS, two-step per-arm linear inversion, outer arms only, 5-bracket collapse, and 2024 to 2025 / 2025 to 2026 subsamples) as well as the model-free fixed-point binary probit at `A = 100`."
        ),
        (
            "5. Result: estimated 2027 major repair-severity tail rate (> NZD 100.0 thousand per 1,000 service incidents) is "
            + "; ".join(f"{g} {N[g]['s1_golden']:.2f} (band {_fmt_band(N[g]['s1_band'])})" for g in NETWORKS)
            + "."
        ),
        "",
        "Independent step 2: Estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/- 4.0 mV per 1,000 active rig-days)",
        (
            f"1. Reconciled `daily_rig_telemetry_2024_2026.csv` ({C['telemetry_raw_rows']:,} raw rows; {C['telemetry_dups_dropped']:,} exact `telemetry_id` duplicates removed leaving {C['telemetry_clean_rows']:,} active rig-days across {C['total_rigs']} rigs and {C['operating_days']} industrial operating days, {C['telemetry_legacy_remapped']:,} legacy Q1 2024 codes mapped via `network_code_crosswalk.csv`), joined `calibration_reset_log_2024_2026.csv` ({C['resets_rows']:,} zero-point reset dates), and read `APPROVED_2027` calibration cadences from `network_calibration_plan_2027.xlsx` (excluding `DRAFT_2026` per Section 1.2)."
        ),
        (
            f"2. Evaluated hurried telemetry summaries: marginal correlation between `sensor_reading_mv` and elapsed operating days since reset is at most {FAL['s2_max_abs_corr_y_tau']:.4f}, and two-way fixed effects (removing region-day and rig means across post-first-reset operating days) estimate mean drift slope at most {FAL['s2_max_abs_twfe_mu']:.4f} mV per operating day (`TWFE` projects WLG-02 at {N['WLG-02']['s2_twfe']:.2f} and TRG-05 at {N['TRG-05']['s2_twfe']:.2f}). Raw peer-demeaned exceedance above plus or minus 4.0 mV misprices WLG-02 at {N['WLG-02']['s2_direct']:.2f} while inflating high-noise TRG-05 (`sig_eps` {N['TRG-05']['s2_sig_eps']:.3f} mV) to {N['TRG-05']['s2_direct']:.2f}; fitting one random slope per rig across all post-first-reset days attenuates drift variance by the square root of cycle count (`WLG-02 {N['WLG-02']['s2_per_rig_reml']:.2f}`); and unshrunk per-cycle OLS (minimum cycle length 12 operating days) without subtracting slope sampling variance `SE^2` explodes TRG-05 to {N['TRG-05']['s2_ofs_unshrunk']:.2f} and NPE-07 to {N['NPE-07']['s2_ofs_unshrunk']:.2f}. On held-out 2026 peer-adjusted reset-day excess RMS jumps, 2024 to 2025 peer-demeaned rig SD suffers RMSE {FAL['f2_direct']:.3f} mV, TWFE suffers {FAL['f2_twfe_mean']:.3f} mV, per-rig REML suffers {FAL['f2_per_rig_reml']:.3f} mV, and unshrunk per-cycle OLS (minimum length 12) suffers {FAL['f2_ofs_unshrunk']:.3f} mV versus {FAL['f2_golden']:.3f} mV for per-cycle variance-components deconvolution."
        ),
        (
            f"3. Demeaned daily millivolt readings within each network and operating day (`r_it = Y_it - mean_j(Y_jt)`) to eliminate shared regional load, excluded each rig's initial left-truncated pre-first-reset segment, segmented each rig's series at every logged zero-point calibration reset date retaining every post-reset cycle (including the final right-censored open cycle) of length at least 15 active operating days (`WLG-02 {N['WLG-02']['s2_cycles_n']}`, `TRG-05 {N['TRG-05']['s2_cycles_n']}`, `NPE-07 {N['NPE-07']['s2_cycles_n']}` cycles), fitted within-cycle OLS slope `d_hat` and exact OLS slope sampling variance `SE^2 = s^2 / S_xx`, and deconvolved the true per-cycle drift distribution `(mu_d, sigma_d)` via DerSimonian-Laird Empirical Bayes (`WLG-02 sigma_d = {N['WLG-02']['s2_sig_eb']:.4f}`, `TRG-05 {N['TRG-05']['s2_sig_eb']:.4f}`, `NPE-07 {N['NPE-07']['s2_sig_eb']:.4f}` mV per operating day). Applying WLG-02's drift dispersion uniformly across networks over-corrects NPE-07 to {N['NPE-07']['s2_over']:.2f}."
        ),
        (
            f"4. Integrated `1,000 * E[P(|D(tau)| > 4.0 mV)]` uniformly across `tau in [0, cadence_operating_days_2027]` using 40-point Gauss-Legendre quadrature per Section 3.2: five of seven networks sit strictly inside their own historical complete reset-cycle support (`AKL-01` 62 in `[{N['AKL-01']['hist_cycle_min_days']}, {N['AKL-01']['hist_cycle_max_days']}]`, `WLG-02` 88 in `[{N['WLG-02']['hist_cycle_min_days']}, {N['WLG-02']['hist_cycle_max_days']}]`, `CHC-03` 72 in `[{N['CHC-03']['hist_cycle_min_days']}, {N['CHC-03']['hist_cycle_max_days']}]`, `HLZ-04` 72 in `[{N['HLZ-04']['hist_cycle_min_days']}, {N['HLZ-04']['hist_cycle_max_days']}]`, `DUD-06` 66 in `[{N['DUD-06']['hist_cycle_min_days']}, {N['DUD-06']['hist_cycle_max_days']}]`), while `TRG-05` (64 vs `[{N['TRG-05']['hist_cycle_min_days']}, {N['TRG-05']['hist_cycle_max_days']}]`) and `NPE-07` (72 vs `[{N['NPE-07']['hist_cycle_min_days']}, {N['NPE-07']['hist_cycle_max_days']}]`) extend modestly within the fleet-wide support `[{fig['constants']['s2_fleet_cycle_min']}, {fig['constants']['s2_fleet_cycle_max']}]` (and capping `TRG-05` and `NPE-07` at their own historical maxima still leaves NPE-07 at NZD {fig['s2_support_capped_npe_loss_nzd_k']:.2f} thousand above NZD 340.0 thousand with zero call change). Verified convergence across 12 per-cycle variance-components estimators (DerSimonian-Laird EB, exact Gaussian REML, Paule-Mandel iterative EB, unweighted EB, cycle-centered method-of-moments variance growth, 5-day pre-vs-post reset-window jump variance decomposition, minimum cycle lengths 12 and 18 days, and 2025 to 2026 subsamples) as well as calendar-day-scaled slopes (`WLG-02 {N['WLG-02']['s2_cal_day_scaled']:.2f}`, `TRG-05 {N['TRG-05']['s2_cal_day_scaled']:.2f}`, `NPE-07 {N['NPE-07']['s2_cal_day_scaled']:.2f}`)."
        ),
        (
            "5. Result: estimated 2027 between-calibration out-of-tolerance operating-day rate (> +/- 4.0 mV per 1,000 active rig-days) is "
            + "; ".join(f"{g} {N[g]['s2_golden']:.2f} (band {_fmt_band(N[g]['s2_band'])})" for g in NETWORKS)
            + "."
        ),
        "",
        "Independent step 3: Estimated 2027 population post-commissioning severe-fault prevalence (per 1,000 commissioned modules)",
        (
            f"1. Reconciled `commissioning_verification_2024_2026.csv` ({C['verif_raw_rows']:,} raw rows; {C['verif_dups_dropped']:,} exact `module_id` duplicates removed leaving {C['verif_clean_rows']:,} commissioned modules, {C['verif_legacy_remapped']:,} legacy Q1 2024 codes mapped via `network_code_crosswalk.csv`, {fig['constants']['s3_overall_missing_pct']:.2f}% unreturned) and joined `outreach_contact_attempts_2024_2026.csv` ({C['outreach_rows']:,} scheduled outreach records coding exogenous retry rounds 1 to 4 as `Z = scheduled_retry_rounds - 1`) on `module_id` per Standard {WD.STANDARD_ID} Section 1.2."
        ),
        (
            f"2. Audited complete-case and MAR reweighting estimators: across the national pooled archive, observed severe-fault correlation with outreach tier looks virtually flat (`corr(Y, Z | R=1) = {FAL['s3_nat_pooled_corr_yz']:+.4f}`, pooled national selection `rho = {FAL['s3_pooled_rho']:+.4f}`), masking opposite-signed selection within individual networks (`HLZ-04` observed severe-fault rate rises monotonically from {N['HLZ-04']['s3_tier_obs_rates'][0]:.2f} in Tier 1 to {N['HLZ-04']['s3_tier_obs_rates'][3]:.2f} in Tier 4, whereas `DUD-06` falls monotonically from {N['DUD-06']['s3_tier_obs_rates'][0]:.2f} to {N['DUD-06']['s3_tier_obs_rates'][3]:.2f}). Complete-case averaging misprices HLZ-04 at {N['HLZ-04']['s3_direct_cc']:.2f} and DUD-06 at {N['DUD-06']['s3_direct_cc']:.2f}; doubly-robust MAR AIPW conditioning on both baseline risk and outreach tier pushes bias even further wrong (`HLZ-04 {N['HLZ-04']['s3_aipw_xz']:.2f}`, `DUD-06 {N['DUD-06']['s3_aipw_xz']:.2f}`, `NPE-07 {N['NPE-07']['s3_aipw_xz']:.2f}`); and MAR AIPW on baseline risk alone leaves HLZ-04 at {N['HLZ-04']['s3_aipw_x']:.2f} and DUD-06 at {N['DUD-06']['s3_aipw_x']:.2f}. On held-out 2026 Tier-4 minus Tier-1 observed fault-rate shifts, complete-case and MAR AIPW suffer RMSE {FAL['f3_mar_aipw']:.2f} percentage points and pooled national shared-rho suffers {FAL['f3_ofs_pooled_rho']:.2f} percentage points versus {FAL['f3_golden']:.2f} percentage points for per-network MNAR selection modeling."
        ),
        (
            f"3. Fitted per-network full-information Bivariate-Probit MNAR maximum likelihood via BFGS with analytic gradients (`gtol = 1e-5`) and 12-point Gauss-Legendre Plackett quadrature for `P(Y=1, R=1)` over all 12,000 commissioned modules per network, with outcome probit linear in standardized baseline risk `X = (baseline_risk_index - 50) / 12`, selection probit in `(X, Z)`, and free per-network error correlation `rho_g = tanh(atanh_r)` (`HLZ-04 {N['HLZ-04']['s3_rho']:+.4f}`, `DUD-06 {N['DUD-06']['s3_rho']:+.4f}`, `NPE-07 {N['NPE-07']['s3_rho']:+.4f}`). Restricting to a single pooled national `rho` misprices HLZ-04 at {N['HLZ-04']['s3_ofs_pooled_rho']:.2f} and DUD-06 at {N['DUD-06']['s3_ofs_pooled_rho']:.2f}, while imposing a uniform negative `rho = -0.78` over-corrects NPE-07 to {N['NPE-07']['s3_over']:.2f}."
        ),
        (
            "4. Marginalized `1,000 * mean(Phi(c0_g + c1_g * X_i))` over every commissioned module in each network per Section 3.3 and verified convergence across 12 per-network MNAR estimators (12-point and 16-point Bivariate-Probit MLE, outcome-dependent Logistic MNAR and Probit MNAR with linear or categorical outreach tiers, flexible Bivariate-Probit with quadratic X and categorical Z, observation-level heteroskedastic two-step probit Heckit control function, and 2024 to 2025 / 2025 to 2026 subsamples)."
        ),
        (
            "5. Result: estimated 2027 population post-commissioning severe-fault prevalence (per 1,000 commissioned modules) is "
            + "; ".join(f"{g} {N[g]['s3_golden']:.2f} (band {_fmt_band(N[g]['s3_band'])})" for g in NETWORKS)
            + "."
        ),
        "",
        "Combine",
        (
            f"Per Standard {WD.STANDARD_ID} Sections 1.3 and 3.4, each network's unrounded projected 2027 expected annual quality-failure loss per 100 active rigs (NZD thousands) sums the three independent step outputs linearly as `L_g = 1.00 * R1_g + 0.70 * R2_g + 0.65 * R3_g`: "
            f"AKL-01 NZD {N['AKL-01']['total_loss_nzd_k']:.2f} thousand, "
            f"WLG-02 NZD {N['WLG-02']['total_loss_nzd_k']:.2f} thousand, "
            f"HLZ-04 NZD {N['HLZ-04']['total_loss_nzd_k']:.2f} thousand, "
            f"NPE-07 NZD {N['NPE-07']['total_loss_nzd_k']:.2f} thousand, "
            f"TRG-05 NZD {N['TRG-05']['total_loss_nzd_k']:.2f} thousand, "
            f"DUD-06 NZD {N['DUD-06']['total_loss_nzd_k']:.2f} thousand, and "
            f"CHC-03 NZD {N['CHC-03']['total_loss_nzd_k']:.2f} thousand. "
            f"Four networks clear the NZD 340.0 thousand screen: AKL-01, WLG-02, and HLZ-04 take the Top-3 Priority Intervention (2027) set, NPE-07 takes the fourth-ranked Next-in-Line Runner-Up slot (NZD {fig['golden_npe_vs_screen_nzd_k']:.2f} thousand above screen and NZD {fig['golden_gap45_nzd_k']:.2f} thousand above #5 TRG-05), and TRG-05, DUD-06, and CHC-03 remain on Routine Monitoring."
        ),
        (
            f"Independence and robustness checks verify that every step is necessary and zero valid variations move the call: dropping only Step 1 to pooled interval MLE flips the Top 3 to {', '.join(RT['drop_S1']['top3_ordered'])} (runner-up {RT['drop_S1']['runner_up']}); dropping only Step 2 to raw peer deviation flips Top 3 to {', '.join(RT['drop_S2']['top3_ordered'])} (runner-up {RT['drop_S2']['runner_up']}); dropping only Step 3 to MAR AIPW(X, Z) flips Top 3 to {', '.join(RT['drop_S3']['top3_ordered'])} (runner-up {RT['drop_S3']['runner_up']}); and taking all three defaults together inverts every Top-3 slot to {', '.join(RT['rigorous']['top3_ordered'])}. "
            f"Every one-fact partial repair and uniform over-correction also breaks the call (location-only Step 1 flips Top 3 to {', '.join(RT['ofs_S1']['top3_ordered'])}; unshrunk per-cycle Step 2 flips Top 3 to {', '.join(RT['ofs_S2']['top3_ordered'])}; pooled-rho Step 3 flips Top 3 to {', '.join(RT['ofs_S3']['top3_ordered'])}; uniform over-corrections promote NPE-07 into Top 3 at NZD {RT['over_S1']['totals']['NPE-07']:.2f}, {RT['over_S2']['totals']['NPE-07']:.2f}, and {RT['over_S3']['totals']['NPE-07']:.2f} thousand). "
            f"Across all {fig['cartesian_combos']:,} Cartesian crosses of the 12 valid estimators per step (36 single-step variants), 0 flips occur of the Priority Intervention Top-3 set (AKL-01, WLG-02, HLZ-04) or fourth-ranked runner-up NPE-07: the golden Rank-3 to Rank-4 gap is NZD {fig['golden_gap34_nzd_k']:.2f} thousand, the worst Cartesian Rank-3 to Rank-4 gap is NZD {fig['worst_cartesian_gap34']:.2f} thousand, the worst Rank-4 to Rank-5 gap is NZD {fig['worst_cartesian_gap45']:.2f} thousand, the minimum Cartesian NPE-07 margin above the NZD 340.0 thousand screen is NZD {fig['min_cart_npe_vs_screen_nzd_k']:.2f} thousand (ratio of NPE-07 golden screen margin to max Cartesian deviation {fig['npe_screen_margin_ratio']:.2f} times; against the third-ranked rival boundary across all seven networks, {fig['nearest_margin_terminal']} sits at {fig['nearest_margin_ratio_maxdev']:.2f} times its max Cartesian deviation). All deterministic BFGS, closed-form EB, OLS, and Gauss-Legendre quadrature calculations require no random sampling seed."
        ),
        "",
    ]

    # 4. Alternative Answers / Paths (6 valid routes + 2 tempting wrong approaches)
    lines += [
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        f"1. Step 1 Student-t(12) or Log-Logistic joint 3-arm anchoring MLE: AKL-01 {V1['t12_joint_mle']['AKL-01']:.2f} / {V1['ll_joint_mle']['AKL-01']:.2f}, CHC-03 {V1['t12_joint_mle']['CHC-03']:.2f} / {V1['ll_joint_mle']['CHC-03']:.2f}, NPE-07 {V1['t12_joint_mle']['NPE-07']:.2f} / {V1['ll_joint_mle']['NPE-07']:.2f} per 1,000 incidents (all inside Step 1 bands; preserves the Top-3 Priority Intervention set AKL-01, WLG-02, HLZ-04 and fourth-ranked runner-up NPE-07).",
        f"2. Step 1 minimum-chi-square joint LogNormal or two-step per-arm interval fit with linear inversion on log reference band: AKL-01 {V1['min_chi2_ln']['AKL-01']:.2f} / {V1['two_step_arm_inv']['AKL-01']:.2f}, CHC-03 {V1['min_chi2_ln']['CHC-03']:.2f} / {V1['two_step_arm_inv']['CHC-03']:.2f}, NPE-07 {V1['min_chi2_ln']['NPE-07']:.2f} / {V1['two_step_arm_inv']['NPE-07']:.2f} (inside bands; identical call).",
        f"3. Step 2 exact per-cycle Gaussian REML or Paule-Mandel iterative EB variance-components estimation: WLG-02 {V2['cycle_reml_mle']['WLG-02']:.2f} / {V2['cycle_pm_eb']['WLG-02']:.2f}, TRG-05 {V2['cycle_reml_mle']['TRG-05']:.2f} / {V2['cycle_pm_eb']['TRG-05']:.2f}, NPE-07 {V2['cycle_reml_mle']['NPE-07']:.2f} / {V2['cycle_pm_eb']['NPE-07']:.2f} per 1,000 rig-days (inside bands; identical call).",
        f"4. Step 2 cycle-centered method-of-moments variance-growth regression or 5-day pre-vs-post reset-window jump variance decomposition (subtracting `2 * sig_eps^2 / 5` noise variance): WLG-02 {V2['mom_tau2_wls']['WLG-02']:.2f} / {V2['reset_jump_var']['WLG-02']:.2f}, TRG-05 {V2['mom_tau2_wls']['TRG-05']:.2f} / {V2['reset_jump_var']['TRG-05']:.2f}, NPE-07 {V2['mom_tau2_wls']['NPE-07']:.2f} / {V2['reset_jump_var']['NPE-07']:.2f} (inside bands; identical call).",
        f"5. Step 3 outcome-dependent Logistic MNAR or Probit MNAR maximum likelihood with linear or categorical outreach tiers: HLZ-04 {V3['logistic_mnar_mle']['HLZ-04']:.2f} / {V3['probit_mnar_mle']['HLZ-04']:.2f}, DUD-06 {V3['logistic_mnar_mle']['DUD-06']:.2f} / {V3['probit_mnar_mle']['DUD-06']:.2f}, NPE-07 {V3['logistic_mnar_mle']['NPE-07']:.2f} / {V3['probit_mnar_mle']['NPE-07']:.2f} per 1,000 modules (inside bands; identical call).",
        f"6. Step 3 flexible Bivariate-Probit MLE (quadratic baseline risk X and categorical outreach tiers Z) or observation-level heteroskedastic two-step probit Heckit control function: HLZ-04 {V3['bvn_flex_mle']['HLZ-04']:.2f} / {V3['heckit_cf_scaled']['HLZ-04']:.2f}, DUD-06 {V3['bvn_flex_mle']['DUD-06']:.2f} / {V3['heckit_cf_scaled']['DUD-06']:.2f}, NPE-07 {V3['bvn_flex_mle']['NPE-07']:.2f} / {V3['heckit_cf_scaled']['NPE-07']:.2f} (all 1,728 Cartesian crosses hold the Top-3 Priority Intervention set AKL-01, WLG-02, HLZ-04 and fourth-ranked runner-up NPE-07).",
        "",
        "Tempting wrong approaches:",
        f"1. Standard pooled or arm fixed-effects interval-censored MLE on Step 1 (AKL-01 {N['AKL-01']['s1_pooled_mle']:.2f} / {N['AKL-01']['s1_arm_fe']:.2f}, CHC-03 {N['CHC-03']['s1_pooled_mle']:.2f} / {N['CHC-03']['s1_arm_fe']:.2f}), raw peer-demeaned exceedance or per-rig random-slope REML on Step 2 (WLG-02 {N['WLG-02']['s2_direct']:.2f} / {N['WLG-02']['s2_per_rig_reml']:.2f}, TRG-05 {N['TRG-05']['s2_direct']:.2f} / {N['TRG-05']['s2_per_rig_reml']:.2f}), and MAR AIPW(X, Z) or complete-case averaging on Step 3 (HLZ-04 {N['HLZ-04']['s3_aipw_xz']:.2f} / {N['HLZ-04']['s3_direct_cc']:.2f}, DUD-06 {N['DUD-06']['s3_aipw_xz']:.2f} / {N['DUD-06']['s3_direct_cc']:.2f}; combined default flips Top 3 completely to {', '.join(RT['rigorous']['top3_ordered'])}): ruled out by Standard {WD.STANDARD_ID} Sections 3.1 to 3.3 estimand definitions and Section 4.1 2026 verification checks (composite error {FAL['comp_rigorous']:.2f} to {FAL['comp_armfe_perrig_mar']:.2f} times worse than golden).",
        f"2. Partial one-fact repairs omitting variance decompression on Step 1 (AKL-01 {N['AKL-01']['s1_ofs_mean_only']:.2f} using shared arm-FE SD) or pooling one national gamma (AKL-01 {N['AKL-01']['s1_ofs_pooled_gamma']:.2f}, CHC-03 {N['CHC-03']['s1_ofs_pooled_gamma']:.2f}), omitting slope noise-variance subtraction on Step 2 (TRG-05 {N['TRG-05']['s2_ofs_unshrunk']:.2f}, NPE-07 {N['NPE-07']['s2_ofs_unshrunk']:.2f} at minimum length 12), or pooling one national selection correlation on Step 3 (HLZ-04 {N['HLZ-04']['s3_ofs_pooled_rho']:.2f}, DUD-06 {N['DUD-06']['s3_ofs_pooled_rho']:.2f}): each flips the Top-3 plus runner-up call alone ({', '.join(RT['ofs_S1']['top3_ordered'])}; {', '.join(RT['ofs_S2']['top3_ordered'])}; {', '.join(RT['ofs_S3']['top3_ordered'])}); location-only Step 1 is ruled out by Herriges-Shogren individual anchoring coherence (`sigma_a = (1 - gamma) * sigma`) and the model-free fixed-point binary probit at `A = 100` (`AKL-01 {N['AKL-01']['s1_probit_at_100']:.2f}`), while pooled national gamma, unshrunk per-cycle OLS, and pooled national rho are ruled out by Standard {WD.STANDARD_ID} Section 4.1 2026 verification checks ({FAL['f1_ofs_pooled_gamma']:.2f} vs {FAL['f1_golden']:.2f} percentage points, {FAL['f2_ofs_unshrunk']:.3f} vs {FAL['f2_golden']:.3f} mV, {FAL['f3_ofs_pooled_rho']:.2f} vs {FAL['f3_golden']:.2f} percentage points; composite {FAL['comp_ofs_all']:.2f} times worse).",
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
