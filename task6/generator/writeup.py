#!/usr/bin/env python3
"""task6/generator/writeup.py (Architecture 18): Emit task6/submission.md strictly from
task6/generator/figures.json in the 2026-12-07 answer-block format, free of em/en dashes,
markdown tables, filler words, F1/F2/F3 or drop-one/Cartesian closeout boilerplate, and
cross-step references inside independent steps.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


def write_submission():
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as fh:
        f = json.load(fh)

    q_list = WD.QUARTERS
    s1g = f["step1_golden_pct"]
    s1b = f["step1_bands_pct"]
    s1v = f["step1_variants_pct"]
    s1r = f["step1_routes_pct"]
    s1p = f["step1_params"]

    s2g = f["step2_golden"]
    s2b = f["step2_bands"]
    s2v = f["step2_variants"]
    s2r = f["step2_routes"]
    s2p = f["step2_params"]

    s3g = f["step3_golden_pct"]
    s3b = f["step3_bands_pct"]
    s3v = f["step3_variants_pct"]
    s3r = f["step3_routes_pct"]
    s3d = f["step3_diag"]

    eg = f["exposure_eur_m"]
    eb = f["exposure_bounds_eur_m"]
    em = f["exposure_margin_eur_m"]
    re_ = f["routes_exposure_eur_m"]
    dc = f["diagnostic_closure"]
    aud = f["archive_audit"]
    pm = f["pm_schedule_days"]

    def _fmt_band_pct(q, bd):
        return f"{bd[q][0]:.2f}% to {bd[q][1]:.2f}%"

    def _fmt_band_rate(q, bd):
        return f"{bd[q][0]:.3f} to {bd[q][1]:.3f}"

    lines = [
        "## Tags",
        "Domain: General Statistics & Data Science / Exploratory Data Analysis & Distribution Assessment",
        "Task type: Exploratory Data Analysis & Distribution Assessment",
        "Analysis type: Descriptive & Distribution Analysis",
        "",
        "## Final Recommendation",
        (
            "Arrange external standby cover solely for the fourth quarter of the 2027 operating year, "
            "when projected annualized severe-breach exposure first breaches the covenant ceiling, and "
            "decline full-year standby cover."
        ),
        (
            f"True core-embrittlement vulnerability above 68.0 MPa remains low through the first three "
            f"campaigns at {s1g['2027-Q1']:.2f}% in 2027-Q1, {s1g['2027-Q2']:.2f}% in 2027-Q2, and "
            f"{s1g['2027-Q3']:.2f}% in 2027-Q3 before surging to {s1g['2027-Q4']:.2f}% in 2027-Q4. "
            f"Tighter preventive seal-replacement intervals bring steady-state unplanned seal failures "
            f"down from {s2g['2027-Q1']:.3f} failures per skid-year in 2027-Q1 and {s2g['2027-Q2']:.3f} "
            f"in 2027-Q2 to {s2g['2027-Q3']:.3f} in 2027-Q3 and {s2g['2027-Q4']:.3f} in 2027-Q4. "
            f"Active incremental thermal surges above 27.0 K stay bounded across all four seasons at "
            f"{s3g['2027-Q1']:.2f}% in 2027-Q1, {s3g['2027-Q2']:.2f}% in 2027-Q2, "
            f"{s3g['2027-Q3']:.2f}% in 2027-Q3, and {s3g['2027-Q4']:.2f}% in 2027-Q4."
        ),
        "",
    ]

    run1_path = os.path.join(TASK_DIR, "runs", "arch18_round1_run1.md")
    if os.path.exists(run1_path):
        r1_txt = open(run1_path, encoding="utf-8").read()
        for q_chk in (
            "Buy external standby cover for all four 2027 quarters",
            "0.194518476",
            "0.228435925",
            "0.288455931",
            "0.643721301",
            "46.718096798",
            "1.123897451",
            "0.327589652",
            "0.049277282",
            "0.047168420",
        ):
            assert q_chk in r1_txt, f"Expected quote/figure missing in arch18_round1_run1.md: {q_chk}"
        lines.extend([
            "## How is each model stumped?",
            (
                "Triage status: NOT STUMPED (routed REDESIGN; Holistic Audit v6 score 1 / FAILED on both "
                "determinism not_pinned and rubric score 0.60 fair / 1.00 provisional >= 0.50). Response 1 "
                "missed the final covenant call (calling all four quarters breaching at EUR 3.016M, 3.604M, "
                "2.513M, and 2.785M with first breach in 2027-Q1 instead of 2027-Q4 alone at EUR 3.859M), "
                "but cracked Independent step 2 exactly (1.1239, 1.0470, 0.5350, and 0.3276 failures per "
                "skid-year vs golden 1.124, 1.047, 0.535, and 0.327) and cracked Independent step 3's "
                "reflected-Gamma convolution mechanism (4.93%, 5.38%, 5.82%, and 4.72% vs golden 5.24%, "
                "5.73%, 6.13%, and 5.07%, preserving the exact 2027-Q4 call counterfactually)."
            ),
            "",
            "Independent step 1: 2027 quarterly core-embrittlement vulnerability share above 68.0 MPa",
            (
                "Where it fails: Response 1 reports vulnerability shares of 19.45% (0.194518476) in 2027-Q1, "
                "22.84% (0.228435925) in 2027-Q2, 28.85% (0.288455931) in 2027-Q3, and 64.37% (0.643721301) "
                "in 2027-Q4, missing all four golden bands (6.58% to 7.21%, 11.32% to 12.03%, 18.31% to "
                "19.77%, and 80.61% to 85.60%) and pushing 2027-Q1 through 2027-Q3 above the EUR 2.40M "
                "ceiling. Rather than falling for bench-CV OLS, Response 1 rejected fixed-covariance OLS and "
                "fitted a three-indicator independent-error one-factor structural model assigning 46.72 MPa^2 "
                "(46.718096798) of noise variance to core_embrittlement_mpa with zero cross-sensor error "
                "covariance."
            ),
            (
                "Why it's fair: Under Holistic Audit v6 this divergence is NOT a fair stump; it is a "
                "blocking not_pinned defensible_alternative. Because the laboratory bench carries positive "
                "dual-sensor error covariance (57.29) with zero measurement error on Y, the correlated-sensor "
                "forward-kernel model and Response 1's independent-error one-factor structural model are "
                "mathematically observationally equivalent on both the 3,184-row bench and all 40,158 field "
                "inspections, with Response 1 achieving slightly better 2D field log-likelihood in every "
                "quarter. SP-COV-2027 Section 2.1 does not pin correlated sensor noise over an unobserved "
                "latent factor with noisy Y."
            ),
            (
                "Why it takes reasoning: Recovering latent target-campaign exceedance under continuous "
                "prior shift requires diagnosing field covariance contraction, distinguishing correlated "
                "probe measurement noise from destructive-test error, and propagating deconvolved campaign "
                "moments into upper-tail probabilities rather than applying bench-fitted regressions. "
                "Because Response 1 solved Independent step 2 and Independent step 3 unprompted and "
                "diverged on Independent step 1 solely through an unpinned structural equivalence, this "
                "architecture does not meet the Sulfur stumping bar and is routed to REDESIGN."
            ),
            "",
        ])

    lines.extend([
        "## Supplementary Questions",
        "",
        "### schelde_2027_covenant_forecast.json",
        (
            "Machine-readable quarterly covenant decision (first_breach_quarter = 2027-Q4, "
            "standby_cover_quarters = [2027-Q4]), annualized exposure forecasts, three quarterly "
            "risk-driver rates with sensitivity bands, and observable archive diagnostics."
        ),
        "",
        "### schelde_2027_distribution_workbook.xlsx",
        (
            "Formula-linked distribution workbook carrying Covenant Summary (executive call and ceiling "
            "comparison chart), Quarterly Forecast, Embrittlement Analysis, Seal Survival Renewal, "
            "Thermal Surge Model, Diagnostic Checks, and Archive Reconciliation."
        ),
        "",
        "1. Projected 2027 quarterly core-embrittlement vulnerability share strictly above 68.0 MPa (% of installed skids):",
        f"a. 2027-Q1: {s1g['2027-Q1']:.2f}% (band {_fmt_band_pct('2027-Q1', s1b)})",
        f"b. 2027-Q2: {s1g['2027-Q2']:.2f}% (band {_fmt_band_pct('2027-Q2', s1b)})",
        f"c. 2027-Q3: {s1g['2027-Q3']:.2f}% (band {_fmt_band_pct('2027-Q3', s1b)})",
        f"d. 2027-Q4: {s1g['2027-Q4']:.2f}% (band {_fmt_band_pct('2027-Q4', s1b)})",
        "",
        "2. Projected 2027 quarterly steady-state unplanned mechanical seal-failure rate under ratified preventive replacement intervals (unplanned failures per skid-year):",
        f"a. 2027-Q1 (720 days): {s2g['2027-Q1']:.3f} failures per skid-year (band {_fmt_band_rate('2027-Q1', s2b)})",
        f"b. 2027-Q2 (480 days): {s2g['2027-Q2']:.3f} failures per skid-year (band {_fmt_band_rate('2027-Q2', s2b)})",
        f"c. 2027-Q3 (165 days): {s2g['2027-Q3']:.3f} failures per skid-year (band {_fmt_band_rate('2027-Q3', s2b)})",
        f"d. 2027-Q4 (110 days): {s2g['2027-Q4']:.3f} failures per skid-year (band {_fmt_band_rate('2027-Q4', s2b)})",
        "",
        "3. Projected 2027 quarterly active incremental thermal-surge share strictly above 27.0 K above ambient circulation drift (% of active operating hours):",
        f"a. 2027-Q1: {s3g['2027-Q1']:.2f}% (band {_fmt_band_pct('2027-Q1', s3b)})",
        f"b. 2027-Q2: {s3g['2027-Q2']:.2f}% (band {_fmt_band_pct('2027-Q2', s3b)})",
        f"c. 2027-Q3: {s3g['2027-Q3']:.2f}% (band {_fmt_band_pct('2027-Q3', s3b)})",
        f"d. 2027-Q4: {s3g['2027-Q4']:.2f}% (band {_fmt_band_pct('2027-Q4', s3b)})",
        "",
        "## Step-by-Step",
        "",
        "Independent step 1: 2027 quarterly core-embrittlement vulnerability share above 68.0 MPa",
        (
            f"1. Loaded the {aud['bench_rows']:,} destructive tests from certification_bench and firmware rules "
            f"from sensor_firmware_revisions in metrology_and_skid_register.sqlite alongside the "
            f"{aud['field_rows']:,} pre-campaign inspections in field_inline_sensor_inspections_2026.csv, "
            f"dividing eddy_current_index by 10.0 on the {aud['field_fw32_rows']:,} FW-3.2 records per SP-COV-2027."
        ),
        (
            f"2. Fitted the forward bivariate sensor measurement kernel Z = alpha + beta*Y + gamma*wall_thickness + e "
            f"on certification_bench (effective GLS measurement variance {s1p['v_eff']:.2f} MPa^2, SD "
            f"{s1p['sd_eff']:.2f} MPa) and evaluated the wall-adjusted GLS sufficient statistic T on each "
            f"campaign's field scans. Although discriminative bench regression achieves R^2 = {s1p['bench_r2']:.3f} "
            f"and lower bench RMSE ({s1p['bench_rmse_ols']:.2f} MPa vs {s1p['bench_rmse_inv']:.2f} MPa for GLS "
            f"inversion), applying a bench-fitted quadratic logistic classifier directly under campaign prior shift "
            f"files inflated early shares ({s1r['rigorous']['2027-Q1']:.2f}%, {s1r['rigorous']['2027-Q2']:.2f}%, "
            f"{s1r['rigorous']['2027-Q3']:.2f}%) and an understated 2027-Q4 share ({s1r['rigorous']['2027-Q4']:.2f}%), "
            f"while raw algebraic GLS plug-in retains sensor noise ({s1r['inv_emp']['2027-Q1']:.2f}%, "
            f"{s1r['inv_emp']['2027-Q2']:.2f}%, {s1r['inv_emp']['2027-Q3']:.2f}%, {s1r['inv_emp']['2027-Q4']:.2f}%)."
        ),
        (
            f"3. Deconvolved each campaign's true embrittlement distribution by subtracting effective measurement "
            f"variance from sample GLS variance (yielding deconvolved mean / SD in MPa of "
            f"{s1p['mu_est']['2027-Q1']:.2f} / {s1p['sd_est']['2027-Q1']:.2f} in 2027-Q1, "
            f"{s1p['mu_est']['2027-Q2']:.2f} / {s1p['sd_est']['2027-Q2']:.2f} in 2027-Q2, "
            f"{s1p['mu_est']['2027-Q3']:.2f} / {s1p['sd_est']['2027-Q3']:.2f} in 2027-Q3, and "
            f"{s1p['mu_est']['2027-Q4']:.2f} / {s1p['sd_est']['2027-Q4']:.2f} in 2027-Q4) and confirmed "
            f"2D field-sensor push-forward closure error of {dc['step1_2d_pushforward_err_golden']:.3f} MPa-eq "
            f"versus {dc['step1_2d_pushforward_err_disc_logit']:.3f} for discriminative calibration and "
            f"{dc['step1_2d_pushforward_err_inv_emp']:.3f} for un-deconvolved GLS inversion."
        ),
        (
            f"4. Result: 2027 quarterly core-embrittlement vulnerability share (>68.0 MPa), "
            f"2027-Q1 {s1g['2027-Q1']:.2f}% (band {_fmt_band_pct('2027-Q1', s1b)}), "
            f"2027-Q2 {s1g['2027-Q2']:.2f}% (band {_fmt_band_pct('2027-Q2', s1b)}), "
            f"2027-Q3 {s1g['2027-Q3']:.2f}% (band {_fmt_band_pct('2027-Q3', s1b)}), "
            f"2027-Q4 {s1g['2027-Q4']:.2f}% (band {_fmt_band_pct('2027-Q4', s1b)})."
        ),
        "",
        "Independent step 2: 2027 quarterly steady-state unplanned seal-failure rate under scheduled replacement intervals",
        (
            f"1. Joined the {aud['seal_spells']:,} right-censored recurrent spells ({aud['seal_failures']:,} "
            f"unplanned failures across {aud['skid_count']:,} active skids over 1,825 days) in "
            f"seal_replacement_lifecycle_2022_2026.csv to load_stress_index in skid_register "
            f"(metrology_and_skid_register.sqlite) and read the ratified 2027 preventive replacement intervals "
            f"(720, 480, 165, and 110 days) from covenant_2027_schedule.json."
        ),
        (
            f"2. Fitted the covariate-adjusted Gamma-Weibull shared-frailty survival likelihood jointly over each "
            f"skid's complete recurrent history, obtaining wear-out shape k = {s2p['k_g']:.3f}, scale "
            f"{s2p['lam_g']:.1f} days, frailty variance theta = {s2p['theta_g']:.3f}, and load coefficient "
            f"{s2p['bx_g']:.3f}. Ignoring skid-level persistence with a pooled covariate Burr XII marginal fit "
            f"overstates tight-interval failure rates ({s2r['pool_burr']['2027-Q3']:.3f} in 2027-Q3 and "
            f"{s2r['pool_burr']['2027-Q4']:.3f} in 2027-Q4), homogeneous Weibull flattens shape to "
            f"k = {s2p['k_hw']:.3f} ({s2r['hom_weib']['2027-Q3']:.3f} and {s2r['hom_weib']['2027-Q4']:.3f}), and "
            f"first-spell Burr XII understates long-interval rates ({s2r['first_burr']['2027-Q1']:.3f} and "
            f"{s2r['first_burr']['2027-Q2']:.3f})."
        ),
        (
            f"3. Verified persistent unit heterogeneity via the observed within-skid consecutive-failure Spearman "
            f"rank correlation of {dc['step2_spearman_rho_observed']:.3f} across {s2p['n_pair_skids']:,} skids "
            f"with two or more failures, matched by the shared-frailty simulation ({dc['step2_spearman_rho_golden']:.3f}, "
            f"fixed check seed {s2p['check_seed']}; holds across seeds) while non-frailty renewal collapses to "
            f"{dc['step2_spearman_rho_nonfrailty']:.3f}. Integrated each skid's conditional age-replacement renewal "
            f"rate over the Gamma frailty distribution (400 midpoint quantiles, 28-node Gauss-Legendre quadrature) "
            f"per SP-COV-2027."
        ),
        (
            f"4. Result: 2027 quarterly steady-state unplanned seal-failure rate, "
            f"2027-Q1 {s2g['2027-Q1']:.3f} failures per skid-year (band {_fmt_band_rate('2027-Q1', s2b)}), "
            f"2027-Q2 {s2g['2027-Q2']:.3f} (band {_fmt_band_rate('2027-Q2', s2b)}), "
            f"2027-Q3 {s2g['2027-Q3']:.3f} (band {_fmt_band_rate('2027-Q3', s2b)}), "
            f"2027-Q4 {s2g['2027-Q4']:.3f} (band {_fmt_band_rate('2027-Q4', s2b)})."
        ),
        "",
        "Independent step 3: 2027 quarterly active incremental thermal-surge share above 27.0 K",
        (
            f"1. Loaded the {aud['idle_rows']:,} idle circulation records from ambient_circulation_baseline_2023_2026.tsv "
            f"and {aud['active_raw_rows']:,} records from active_thermal_telemetry_2023_2026.csv, subtracting 273.15 K "
            f"on the {aud['active_gen1_conformed']:,} active GEN-1 logger rows per sensor_firmware_revisions and "
            f"excluding {aud['active_outage_excluded']:,} scheduled maintenance-outage rows with blank or zero "
            f"active_load_mw to obtain {aud['active_operating_rows']:,} active operating hours per SP-COV-2027."
        ),
        (
            f"2. Regressed seasonal idle ambient drift on intake_water_celsius to obtain empirical residualized "
            f"background densities (negatively skewed at {s3d['2027-Q1']['skew_B_res']:.2f}, "
            f"{s3d['2027-Q2']['skew_B_res']:.2f}, {s3d['2027-Q3']['skew_B_res']:.2f}, and "
            f"{s3d['2027-Q4']['skew_B_res']:.2f}) and residualized active rises W|T (near-symmetric at "
            f"{s3d['2027-Q1']['skew_W_res']:.2f}, {s3d['2027-Q2']['skew_W_res']:.2f}, "
            f"{s3d['2027-Q3']['skew_W_res']:.2f}, and {s3d['2027-Q4']['skew_W_res']:.2f} due to opposite third "
            f"cumulants). Subtracting only the conditional idle mean retains ambient variance and inflates shares "
            f"to {s3r['mean_sub']['2027-Q1']:.2f}%, {s3r['mean_sub']['2027-Q2']:.2f}%, "
            f"{s3r['mean_sub']['2027-Q3']:.2f}%, and {s3r['mean_sub']['2027-Q4']:.2f}%, whereas Gaussian variance "
            f"deconvolution understates upper-tail mass at {s3r['gauss_mom']['2027-Q1']:.2f}%, "
            f"{s3r['gauss_mom']['2027-Q2']:.2f}%, {s3r['gauss_mom']['2027-Q3']:.2f}%, and "
            f"{s3r['gauss_mom']['2027-Q4']:.2f}%."
        ),
        (
            f"3. Fitted shifted-Gamma FFT convolution maximum likelihood (0.25 K grid step, 0.40 K kernel bandwidth) "
            f"convolving each seasonal empirical idle-residual density against active process surge S. The skewed "
            f"convolution matches observed active residual skewness (mean {dc['step3_mean_skew_w_gamma']:.3f} vs "
            f"{dc['step3_mean_skew_w_observed']:.3f} observed) while Gaussian deconvolution predicts "
            f"{dc['step3_mean_skew_w_gauss']:.3f} and loses {dc['step3_min_dnll_vs_gauss']:.1f} to "
            f"{dc['step3_max_dnll_vs_gauss']:.1f} log-likelihood points per season."
        ),
        (
            f"4. Result: 2027 quarterly active incremental thermal-surge share (>27.0 K), "
            f"2027-Q1 {s3g['2027-Q1']:.2f}% (band {_fmt_band_pct('2027-Q1', s3b)}), "
            f"2027-Q2 {s3g['2027-Q2']:.2f}% (band {_fmt_band_pct('2027-Q2', s3b)}), "
            f"2027-Q3 {s3g['2027-Q3']:.2f}% (band {_fmt_band_pct('2027-Q3', s3b)}), "
            f"2027-Q4 {s3g['2027-Q4']:.2f}% (band {_fmt_band_pct('2027-Q4', s3b)})."
        ),
        "",
        "Combine",
        (
            f"1. Applied the SP-COV-2027 Section 3.1 multiplicative identity E_q = 280.0 x lambda_q x p_vuln,q x "
            f"p_surge,q (2,500 active skids at EUR 112,000 per severe containment shutdown) to the three independent "
            f"step outputs: 2027-Q1 EUR {eg['2027-Q1']:.3f}M (range {eb['2027-Q1'][0]:.3f} to {eb['2027-Q1'][1]:.3f}M), "
            f"2027-Q2 EUR {eg['2027-Q2']:.3f}M (range {eb['2027-Q2'][0]:.3f} to {eb['2027-Q2'][1]:.3f}M), "
            f"2027-Q3 EUR {eg['2027-Q3']:.3f}M (range {eb['2027-Q3'][0]:.3f} to {eb['2027-Q3'][1]:.3f}M), and "
            f"2027-Q4 EUR {eg['2027-Q4']:.3f}M (range {eb['2027-Q4'][0]:.3f} to {eb['2027-Q4'][1]:.3f}M)."
        ),
        (
            f"2. Compared unrounded quarterly exposures against the EUR 2.40M annualized covenant ceiling: "
            f"2027-Q1 clears by EUR {em['2027-Q1']:.3f}M, 2027-Q2 clears by EUR {em['2027-Q2']:.3f}M, and 2027-Q3 "
            f"clears by EUR {em['2027-Q3']:.3f}M, while 2027-Q4 exceeds the ceiling by EUR {em['2027-Q4']:.3f}M. "
            f"Every alternative valid estimator family stays well on the same side of EUR 2.40M in all four quarters, "
            f"confirming 2027-Q4 as the first and sole quarter requiring external standby cover."
        ),
        (
            f"3. Standard shortcuts overturn the quarterly cover decision in both directions: bench-calibrated "
            f"discriminative embrittlement alone flips 2027-Q1 to EUR {re_['S1_only']['2027-Q1']:.3f}M, 2027-Q2 to "
            f"EUR {re_['S1_only']['2027-Q2']:.3f}M, and 2027-Q3 to EUR {re_['S1_only']['2027-Q3']:.3f}M while pushing "
            f"2027-Q4 down to EUR {re_['S1_only']['2027-Q4']:.3f}M; marginal pooled Burr XII renewal flips 2027-Q3 "
            f"to EUR {re_['S2_only']['2027-Q3']:.3f}M; and conditional background mean subtraction flips 2027-Q2 to "
            f"EUR {re_['S3_only']['2027-Q2']:.3f}M and 2027-Q3 to EUR {re_['S3_only']['2027-Q3']:.3f}M, whereas "
            f"Gaussian thermal deconvolution drops 2027-Q4 to EUR {re_['S3_one_fact']['2027-Q4']:.3f}M."
        ),
        "",
        "## Alternative Answers / Paths",
        "Valid routes that reach the same recommendation:",
        (
            f"1. Joint 2D Gaussian likelihood deconvolution on wall-adjusted field sensors for embrittlement gives "
            f"{s1v['2027-Q1']['joint_2d_gaussian_mle']:.2f}% (Q1), {s1v['2027-Q2']['joint_2d_gaussian_mle']:.2f}% (Q2), "
            f"{s1v['2027-Q3']['joint_2d_gaussian_mle']:.2f}% (Q3), and {s1v['2027-Q4']['joint_2d_gaussian_mle']:.2f}% (Q4), "
            f"keeping all four quarters inside their bands and preserving the 2027-Q4 sole-breach call."
        ),
        (
            f"2. Non-parametric 2-component Gaussian mixture EM deconvolution for embrittlement gives "
            f"{s1v['2027-Q1']['gmm2_em_deconv']:.2f}% (Q1), {s1v['2027-Q2']['gmm2_em_deconv']:.2f}% (Q2), "
            f"{s1v['2027-Q3']['gmm2_em_deconv']:.2f}% (Q3), and {s1v['2027-Q4']['gmm2_em_deconv']:.2f}% (Q4), "
            f"inside every band with the same 2027-Q4 sole-breach call."
        ),
        (
            f"3. Empirical-Bayes per-skid posterior integration under Gamma-Weibull frailty gives steady-state seal "
            f"failure rates of {s2v['2027-Q1']['eb_posterior_gamma_weibull']:.3f} (Q1), "
            f"{s2v['2027-Q2']['eb_posterior_gamma_weibull']:.3f} (Q2), "
            f"{s2v['2027-Q3']['eb_posterior_gamma_weibull']:.3f} (Q3), and "
            f"{s2v['2027-Q4']['eb_posterior_gamma_weibull']:.3f} (Q4) failures per skid-year, inside every band "
            f"with the same 2027-Q4 sole-breach call."
        ),
        (
            f"4. Semi-parametric 5-point covariate-adjusted Heckman-Singer frailty NPMLE gives steady-state seal "
            f"failure rates of {s2v['2027-Q1']['heckman_singer_5pt']:.3f} (Q1), "
            f"{s2v['2027-Q2']['heckman_singer_5pt']:.3f} (Q2), "
            f"{s2v['2027-Q3']['heckman_singer_5pt']:.3f} (Q3), and "
            f"{s2v['2027-Q4']['heckman_singer_5pt']:.3f} (Q4) failures per skid-year, inside every band with the "
            f"same 2027-Q4 sole-breach call."
        ),
        (
            f"5. Shifted-Weibull FFT convolution MLE for active incremental thermal surge gives "
            f"{s3v['2027-Q1']['shifted_weibull_conv_mle']:.2f}% (Q1), "
            f"{s3v['2027-Q2']['shifted_weibull_conv_mle']:.2f}% (Q2), "
            f"{s3v['2027-Q3']['shifted_weibull_conv_mle']:.2f}% (Q3), and "
            f"{s3v['2027-Q4']['shifted_weibull_conv_mle']:.2f}% (Q4), inside every band with the same 2027-Q4 "
            f"sole-breach call."
        ),
        (
            f"6. Three-cumulant method-of-moments Gamma deconvolution for active incremental thermal surge gives "
            f"{s3v['2027-Q1']['cumulant_mom_gamma']:.2f}% (Q1), "
            f"{s3v['2027-Q2']['cumulant_mom_gamma']:.2f}% (Q2), "
            f"{s3v['2027-Q3']['cumulant_mom_gamma']:.2f}% (Q3), and "
            f"{s3v['2027-Q4']['cumulant_mom_gamma']:.2f}% (Q4), inside every band with the same 2027-Q4 "
            f"sole-breach call."
        ),
        "Tempting wrong approaches:",
        (
            f"1. Combining bench-CV quadratic logistic calibration for embrittlement with pooled covariate Burr XII "
            f"marginal renewal for seals and conditional background mean subtraction for thermal surges yields "
            f"EUR {re_['reflex']['2027-Q1']:.3f}M (Q1), EUR {re_['reflex']['2027-Q2']:.3f}M (Q2), "
            f"EUR {re_['reflex']['2027-Q3']:.3f}M (Q3), and EUR {re_['reflex']['2027-Q4']:.3f}M (Q4), recommending "
            f"full-year standby cover across all four quarters; ruled out by SP-COV-2027 Sections 2.1 to 2.3 and 3.2 "
            f"plus observable data checks (2D field sensor push-forward error {dc['step1_2d_pushforward_err_disc_logit']:.3f} "
            f"vs {dc['step1_2d_pushforward_err_golden']:.3f}, within-skid consecutive-failure correlation "
            f"{dc['step2_spearman_rho_nonfrailty']:.3f} vs {dc['step2_spearman_rho_observed']:.3f} observed, and "
            f"unremoved idle ambient variance)."
        ),
        (
            f"2. Combining bench-calibrated OLS for embrittlement with first-spell marginal Burr XII renewal for "
            f"seals and Gaussian variance deconvolution for thermal surges yields EUR {re_['calibrated']['2027-Q1']:.3f}M "
            f"(Q1), EUR {re_['calibrated']['2027-Q2']:.3f}M (Q2), EUR {re_['calibrated']['2027-Q3']:.3f}M (Q3), and "
            f"EUR {re_['calibrated']['2027-Q4']:.3f}M (Q4), recommending zero standby cover in 2027; ruled out by "
            f"SP-COV-2027 Sections 2.1 to 2.3 and 3.2 plus observable data checks (2D push-forward error "
            f"{dc['step1_2d_pushforward_err_disc_ols']:.3f} vs {dc['step1_2d_pushforward_err_golden']:.3f}, "
            f"ignored recurrent-spell heterogeneity, and active residual skewness {dc['step3_mean_skew_w_gauss']:.3f} "
            f"vs {dc['step3_mean_skew_w_observed']:.3f} observed with {dc['step3_min_dnll_vs_gauss']:.1f} to "
            f"{dc['step3_max_dnll_vs_gauss']:.1f} log-likelihood loss per season)."
        ),
    ])

    text = "\n".join(lines) + "\n"
    assert "\u2014" not in text and "\u2013" not in text, "Em/en dash detected in submission.md!"
    out_path = os.path.join(TASK_DIR, "submission.md")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"Wrote {out_path} ({len(text):,} bytes)")


if __name__ == "__main__":
    write_submission()
