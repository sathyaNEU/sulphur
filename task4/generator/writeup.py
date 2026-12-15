#!/usr/bin/env python3
"""Emit task4/submission.md strictly from task4/generator/figures.json.

Follows submission-writeup rules:
  - ## Tags, ## Final Recommendation, ## Supplementary Questions, ## Step-by-Step, ## Alternative Answers / Paths
  - Sentence 1 of Final Recommendation states the committed call and rejected alternatives with NO figure.
  - Subsequent sentences of Final Recommendation state ONLY single-step graded figures (never a Combine figure).
  - Independent steps 1, 2, 3 never name or cite another step; only Combine joins results.
  - Zero markdown tables, zero em dashes, zero internal scaffold jargon.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def write_submission():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    g = fig["graded"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    conf = fig["conformation"]
    rt = fig["routes"]
    d = fig["display"]

    b1_val, b1_lo, b1_hi = g["F1_beta1"]["display"], g["F1_beta1"]["band"][0], g["F1_beta1"]["band"][1]
    gm_val, gm_lo, gm_hi = g["F1_gamma"]["display"], g["F1_gamma"]["band"][0], g["F1_gamma"]["band"][1]
    u2_val, u2_lo, u2_hi = g["F2_u2"]["display"], g["F2_u2"]["band"][0], g["F2_u2"]["band"][1]
    u3_val, u3_lo, u3_hi = g["F2_u3"]["display"], g["F2_u3"]["band"][0], g["F2_u3"]["band"][1]
    et_val, et_lo, et_hi = g["F3_eta"]["display"], g["F3_eta"]["band"][0], g["F3_eta"]["band"][1]
    ed_val, ed_lo, ed_hi = g["F3_e_dual"]["display"], g["F3_e_dual"]["band"][0], g["F3_e_dual"]["band"][1]

    cv_best = s1["rivals"]["best_l2"]
    cv_t = s1["rivals"]["cv_table"]
    cv_ll_ridge = cv_t[str(cv_best)]["ll"] if str(cv_best) in cv_t else cv_t[cv_best]["ll"]
    cv_cs_ridge = cv_t[str(cv_best)]["cal_slope"] if str(cv_best) in cv_t else cv_t[cv_best]["cal_slope"]
    cv_ll_mle = cv_t["0.0"]["ll"] if "0.0" in cv_t else cv_t[0.0]["ll"]
    cv_cs_mle = cv_t["0.0"]["cal_slope"] if "0.0" in cv_t else cv_t[0.0]["cal_slope"]

    bt = s2["rivals"]["backtest_50_50"]
    chi_c = s3["rivals"]["chi_curve"]
    chi_90 = chi_c["0.9"] if "0.9" in chi_c else chi_c[0.9]
    chi_95 = chi_c["0.95"] if "0.95" in chi_c else chi_c[0.95]
    chi_98 = chi_c["0.98"] if "0.98" in chi_c else chi_c[0.98]
    chi_995 = chi_c["0.995"] if "0.995" in chi_c else chi_c[0.995]

    md = fig["method_diagnostics"]

    lines = [
        "## Tags",
        "",
        "Domain: General Statistics & Data Science",
        "Subdomain / Task Type: Regression & Classification Model Diagnostics",
        "Analysis Type: Forecasting & Predictive Modeling",
        "",
        "## Final Recommendation",
        "",
        (
            "Activate Monitoring Rule Profile Band-2 (Elevated) for Gate_Cls, Band-2 (Expanded) for Gate_Nov, "
            "and Band-2 (Active-Breaker) for Gate_Tail with Systemic Reserve Escalation Dial-B (Elevated Monitoring) "
            "for the January 2027 RASE-4 national rollout, rejecting both the Band-1/Dial-A under-provisioning "
            "profile and the Band-3/Dial-C over-escalation profile. "
            f"For the full-model population logistic regression, the debiased conditional log-odds slope of VEL_SIG_01 is "
            f"{b1_val:.3f} per standard deviation and the population linear-predictor standard deviation gamma is {gm_val:.3f}. "
            f"Across the planned screening volume expansion, Stichting Rijnwaard Statistiek should expect {u2_val:,} "
            f"previously unseen canonical anomaly signatures during Phase 1 (double historical volume) and {u3_val:,} unseen "
            f"signatures across the full 2027 rollout (triple historical volume). "
            f"In the dual-channel clearing stress archive, the upper-tail joint survival scaling exponent eta is "
            f"{et_val:.3f}, projecting {ed_val:.2f} simultaneous extreme dual-channel breaches per million "
            "planned clearing windows."
        ),
        "",
        "## Supplementary Questions",
        "",
        "### rijnwaard_monitoring_rule_2027.json",
        "",
        (
            "Production gateway configuration JSON holding the committed 2027 monitoring rule profile, systemic "
            "reserve escalation dial, all six population forecasts with bands, and rejected alternative profiles."
        ),
        "",
        "1. Population classifier structural signal parameters for the full-model logistic specification:",
        f"a. Conditional structural log-odds slope beta_1 of VEL_SIG_01: {b1_val:.3f} log-odds per SD (band {b1_lo:.3f} to {b1_hi:.3f}).",
        f"b. Population full-model linear-predictor standard deviation gamma: {gm_val:.3f} log-odds SD (band {gm_lo:.3f} to {gm_hi:.3f}).",
        "",
        "2. Forward unseen canonical anomaly-signature discovery counts beyond the settled 2026 production archive:",
        f"a. Phase 1 expansion (double historical volume): {u2_val:,} unseen signature codes (band {u2_lo:,} to {u2_hi:,}).",
        f"b. Full 2027 rollout (triple historical volume): {u3_val:,} unseen signature codes (band {u3_lo:,} to {u3_hi:,}).",
        "",
        "3. Dual-channel simultaneous extreme breach exposure at the MRS-2027 marginal tail level across the planned 2027 clearing windows:",
        f"a. Upper-tail joint survival scaling exponent eta: {et_val:.3f} (band {et_lo:.3f} to {et_hi:.3f}).",
        f"b. Expected annual simultaneous dual-channel breaches E_dual: {ed_val:.2f} breaches per million clearing windows (band {ed_lo:.2f} to {ed_hi:.2f}).",
        "",
        "### rijnwaard_statistical_calibration_2027.xlsx",
        "",
        (
            "Six-tab calibration audit workbook opening on the committed monitoring rule determination with live "
            "Excel formulas reconciling all six forecasts, gate indices, I_sys, and alternative specifications."
        ),
        "",
        "1. Tab Rule Determination carries the committed Band-2 / Band-2 / Band-2 profile and Dial-B classification linked via live formulas to all three component calibration sheets.",
        "2. Tabs Classifier Signal AMP, Signature Discovery, Dual-Channel Extremes, Alternative Methods, and Definitions & Scope reconcile every conformation count, diagnostic check, and rejected alternative.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Full-model structural signal sensitivity and linear-predictor dispersion",
        "",
        (
            f"1. Read benchmark_cohort_2026.csv ({conf['cohort']['raw_rows']:,} raw rows) and feature_registry_2026.json "
            f"(544 deployed standardized predictors, primary velocity indicator VEL_SIG_01); excluded "
            f"{conf['cohort']['provisional_excluded']} unlabelled PROVISIONAL_BENCH rows and superseded "
            f"{conf['cohort']['duplicates_superseded']} earlier duplicate extractions by retaining the latest "
            f"extracted_utc per eval_id, leaving {conf['cohort']['settled_rows']:,} settled labelled records "
            f"(aspect ratio p/n = {s1['kappa']:.3f})."
        ),
        (
            f"2. Evaluated standard logistic specifications on the conformed cohort using {md['cv_folds']}-fold "
            f"cross-validation (shuffled KFold, seed {md['cv_seed']} on eval_id-sorted rows): unpenalized logistic MLE "
            f"converged cleanly but inflated raw coefficients to beta_1 = {s1['rivals']['mle']['beta1']:.3f} and "
            f"||beta||_2 = {s1['rivals']['mle']['gamma']:.3f} while failing cross-validation "
            f"(log-loss {cv_ll_mle:.4f}, calibration slope {cv_cs_mle:.3f}); CV-winning Ridge logistic "
            f"regression (L2 = {cv_best:.0f}, log-loss {cv_ll_ridge:.4f}, calibration slope {cv_cs_ridge:.3f}) "
            f"attracted the hurried standard route yet shrank the structural estimates downward to "
            f"beta_1 = {s1['rivals']['ridge_cv']['beta1']:.3f} and ||beta||_2 = {s1['rivals']['ridge_cv']['gamma']:.3f}, "
            f"while univariate logit attenuated beta_1 to {s1['rivals']['univariate']['beta1']:.3f} through logistic non-collapsibility."
        ),
        (
            f"3. Solved the exact 4-equation Sur-Candes (2019) and Salehi-Abbasi-Hassibi (2019) logistic approximate "
            f"message passing fixed-point system via {md['amp_quadrature_nodes']}-node Gauss-Hermite quadrature, inverting empirical norm "
            f"({s1['golden']['raw_norm']:.3f}) and intercept ({s1['golden']['raw_b0']:.3f}) into unbiased population "
            f"parameters (alpha* = {s1['golden']['alpha']:.3f} at L2 = 0); verified invariance across L2 penalties "
            f"from 0 to {md['amp_l2_grid'][-1]} (debiased beta_1 spanning {s1['variants']['amp_l2_180']['beta1']:.3f} to "
            f"{s1['golden']['beta1']:.3f} and gamma spanning {s1['variants']['amp_l2_180']['gamma']:.3f} to "
            f"{s1['golden']['gamma']:.3f})."
        ),
        (
            f"4. Result: structural log-odds slope beta_1 = {b1_val:.3f} log-odds per SD (band {b1_lo:.3f} to {b1_hi:.3f}) "
            f"and population linear-predictor standard deviation gamma = {gm_val:.3f} log-odds SD (band {gm_lo:.3f} to {gm_hi:.3f})."
        ),
        "",
        "### Independent step 2: Multi-horizon unseen anomaly-signature discovery forecasts",
        "",
        (
            f"1. Read signature_event_log_2026.csv ({conf['signatures']['raw_rows']:,} raw rows) and "
            f"signature_crosswalk_2026.tsv per MRS-2027 and rase4_deployment_notes_2026.txt; excluded "
            f"{conf['signatures']['shadow_excluded']} REPLAY_SHADOW harness rows and mapped "
            f"{conf['signatures']['legacy_remapped']:,} early-January LEG4-XXXXX tokens to canonical RW-XXXXXX hashes, "
            f"yielding {conf['signatures']['settled_events']:,} settled production events covering "
            f"{conf['signatures']['s_obs']:,} distinct signatures (singletons phi_1 = {conf['phi_1_to_10'][0]:,}, "
            f"doubletons phi_2 = {conf['phi_1_to_10'][1]:,}, phi_3 = {conf['phi_1_to_10'][2]:,}, phi_4 = {conf['phi_1_to_10'][3]:,})."
        ),
        (
            f"2. Tested standard extrapolation approaches and ruled each out against empirical diagnostics: "
            f"Heaps power law fitted the rarefaction curve with R^2 = {s2['rivals']['heaps_r2']:.5f} yet overshot "
            f"the 50/50 chronological split ({bt['heaps']:,.0f} vs actual {bt['actual']:,.0f}) and projected "
            f"U(2.0) = {s2['rivals']['heaps']['u2']:,.0f} and U(3.0) = {s2['rivals']['heaps']['u3']:,.0f}; "
            f"Chao-2009 finite-horizon extrapolation undershot at U(2.0) = {s2['rivals']['chao2009']['u2']:,.0f} and "
            f"U(3.0) = {s2['rivals']['chao2009']['u3']:,.0f} due to medium-tier doubleton contamination; "
            f"exact all-k zero-truncated Negative Binomial MLE converged toward the logarithmic-series boundary and collapsed to "
            f"{s2['rivals']['ztnb']['u3']:,.0f}; and raw alternating Good-Toulmin diverged past {s2['rivals']['raw_gt']['u3']:,.0f} at t = 3.0."
        ),
        (
            f"3. Solved the exact KKT-converged Kiefer-Wolfowitz zero-truncated Poisson-mixture NPMLE over phi_1 through "
            f"phi_{md['kw_k_fit']} ({md['kw_n_grid']} log-spaced rate nodes from {md['kw_lam_min']:.2f} to {md['kw_lam_max']:.1f}) to project "
            f"over {md['horizon_events_2x']:,} events (2.0x volume) and {md['horizon_events_3x']:,} events (3.0x volume), "
            f"and corroborated it against all-k NPMLE (U(3.0) = {s2['variants']['kw_allk']['u3']:,.0f}), "
            f"Orlitsky-Suresh-Wu (2016) Binomial Smoothed Good-Toulmin (U(3.0) = {s2['variants']['osw_bin_k2']['u3']:,.0f}), "
            f"and Efron-Thisted weighted NNLS (U(3.0) = {s2['variants']['et_nnls_k18']['u3']:,.0f}); on the 50/50 split "
            f"the nonparametric estimators tracked actual discoveries ({bt['kw']:,.0f} and {bt['sgt']:,.0f} vs {bt['actual']:,.0f})."
        ),
        (
            f"4. Result: expected unseen canonical anomaly signatures of {u2_val:,} (band {u2_lo:,} to {u2_hi:,}) "
            f"for Phase 1 expansion (double historical volume) and {u3_val:,} (band {u3_lo:,} to {u3_hi:,}) "
            f"for the full 2027 rollout (triple historical volume)."
        ),
        "",
        "### Independent step 3: Sub-asymptotic dual-channel simultaneous extreme breach exposure",
        "",
        (
            f"1. Read dual_channel_stress_telemetry.sqlite per MRS-2027 and schema_audit_log: divided all "
            f"{conf['stress']['v1_2025_rows']:,} readings in stress_2025_v1 by 100.0 to conform to native units "
            f"and pooled with {conf['stress']['v2_2026_rows']:,} native windows in stress_2026_v2 for "
            f"{conf['stress']['total_windows']:,} paired windows (normal-score correlation {s3['rivals']['rho_g']:.3f}, "
            f"Kendall tau {s3['rivals']['tau_e']:.3f})."
        ),
        (
            f"2. Diagnosed upper-tail dependence directly from empirical chi(u) = P(U > u, V > u) / (1 - u): "
            f"chi(u) declined monotonically from {chi_90:.4f} at u = 0.90 to {chi_95:.4f} at u = 0.95, {chi_98:.4f} "
            f"at u = 0.98, and {chi_995:.4f} at u = {md['chi_u_levels'][-1]:.3f}, refuting positive asymptotic dependence (chi > 0). "
            f"Full-sample Student-t copula MLE (nu >= {md['student_t_nu_min']:.1f}) won global copula log-likelihood ({s3['rivals']['ll_t']:,.1f} vs "
            f"Gaussian {s3['rivals']['ll_gauss']:,.1f}) yet imposed chi > 0 and overstated 1-in-5,000 concurrent "
            f"breaches at E_dual = {s3['rivals']['student_t']['e_dual']:.2f} per million (deterministic MC seed {md['student_t_mc_seed']}, "
            f"{md['student_t_mc_draws']:,} draws; Kendall-tau Gumbel gave {s3['rivals']['gumbel']['e_dual']:.2f}), whereas Gaussian copula "
            f"({s3['rivals']['gaussian']['e_dual']:.2f}), Kendall-tau Survival-Gumbel ({s3['rivals']['surv_gumbel']['e_dual']:.2f}), "
            f"and BIC-winning 3-component GMM ({s3['rivals']['gmm3_bic']['e_dual']:.2f}) severely understated joint tails."
        ),
        (
            f"3. Transformed conformed channels to mid-rank unit-Frechet margins and applied Ledford-Tawn (1996) "
            f"upper-tail Hill estimation to the structure variable T = min(-1/log U, -1/log V) at threshold q = {md['lt_q_primary']:.3f} "
            f"({md['lt_exceedances_primary']:,} tail exceedances) evaluated at marginal tail level p* = 0.0002 over 1,000,000 planned 2027 windows, "
            f"verified for flat threshold stability across q = {md['lt_q_grid'][0]:.3f} to {md['lt_q_grid'][-1]:.3f} "
            f"(eta = {md['lt_hill_q960_990_eta_min']:.3f} to {md['lt_hill_q960_990_eta_max']:.3f}, "
            f"E_dual = {md['lt_hill_q960_990_edual_min']:.2f} to {md['lt_hill_q960_990_edual_max']:.2f}) "
            f"and across unit-Pareto Hill, POT-GPD MLE, and log-log survival OLS."
        ),
        (
            f"4. Result: residual upper-tail dependence exponent eta = {et_val:.3f} (band {et_lo:.3f} to {et_hi:.3f}) "
            f"and 2027 simultaneous extreme dual-channel breach count E_dual = {ed_val:.2f} breaches per million "
            f"clearing windows (band {ed_lo:.2f} to {ed_hi:.2f})."
        ),
        "",
        "### Combine",
        "",
        (
            f"Using unrounded estimates under MRS-2027 and the ratified Ratified_Dec2026 schedule in "
            f"monitoring_dial_schedule_2027.xlsx (ignoring the archived Provisional_Q2_2026 draft, the historical "
            f"2025 retrospective review, and non-scoped latency/fee extracts): Gate_Cls = beta_1 * gamma = "
            f"{d['gate_cls']:.2f} sits inside [1.55, 2.75), assigning Band-2 (Elevated); Gate_Nov = U(3.0) = {d['gate_nov']:,} "
            f"sits inside [24,000, 32,000), assigning Band-2 (Expanded); Gate_Tail = E_dual = {d['gate_tail']:.2f} sits inside "
            f"[9.5, 21.0), assigning Band-2 (Active-Breaker). Combining non-additively yields I_sys = "
            f"({d['gate_cls']:.2f})^0.70 * ({d['gate_nov']:,}/10,000)^0.65 * (1 + {d['gate_tail']:.2f}/10)^0.75 = "
            f"{d['dial_sys']:.2f}, comfortably inside [5.10, 7.95), assigning Dial-B (Elevated Monitoring) with clear margins "
            f"to every gate and dial cutoff. By contrast, the CV/R^2/AIC standard workflow activates "
            f"Band-1 / Band-3 / Band-3 and Dial-C (I_sys = {rt['rigorous_standard']['values']['Dial_Sys']:.2f})."
        ),
        "",
        "## Alternative Answers / Paths",
        "",
        "Valid routes:",
        (
            f"1. Salehi-Abbasi-Hassibi Ridge-AMP inversion at L2 = {md['amp_l2_grid'][2]} yields beta_1 = {s1['variants']['amp_l2_50']['beta1']:.3f} "
            f"and gamma = {s1['variants']['amp_l2_50']['gamma']:.3f} (Gate_Cls = "
            f"{s1['variants']['amp_l2_50']['beta1']*s1['variants']['amp_l2_50']['gamma']:.2f}, Band-2), and at L2 = {md['amp_l2_grid'][4]} "
            f"yields beta_1 = {s1['variants']['amp_l2_120']['beta1']:.3f} and gamma = {s1['variants']['amp_l2_120']['gamma']:.3f} "
            f"(Gate_Cls = {s1['variants']['amp_l2_120']['beta1']*s1['variants']['amp_l2_120']['gamma']:.2f}, Band-2), both inside band and keeping Dial-B."
        ),
        (
            f"2. Column-standardized MLE-AMP (sample column SD = 1) yields beta_1 = {s1['variants']['amp_colstd_mle']['beta1']:.3f} "
            f"and gamma = {s1['variants']['amp_colstd_mle']['gamma']:.3f}, inside band and keeping Band-2 and Dial-B."
        ),
        (
            f"3. Orlitsky-Suresh-Wu Binomial Smoothed Good-Toulmin (k+2, q = 1/(t+1)) yields U(2.0) = "
            f"{int(round(s2['variants']['osw_bin_k2']['u2'])):,} and U(3.0) = {int(round(s2['variants']['osw_bin_k2']['u3'])):,} "
            f"(Band-2), and Efron-Thisted weighted NNLS yields U(2.0) = {int(round(s2['variants']['et_nnls_k18']['u2'])):,} "
            f"and U(3.0) = {int(round(s2['variants']['et_nnls_k18']['u3'])):,} (Band-2), both inside band and keeping Dial-B."
        ),
        (
            f"4. Canonical Orlitsky-Suresh-Wu (2016) Theorem 1 Poisson Smoothed Good-Toulmin (r = (1/(2t)) log(n(t+1)^2/(t-1)), "
            f"giving r = {md['osw_thm1_r2']:.3f} at t = 2.0 and r = {md['osw_thm1_r3']:.3f} at t = 3.0) yields U(2.0) = "
            f"{int(round(s2['osw_thm1']['u2'])):,} and U(3.0) = {int(round(s2['osw_thm1']['u3'])):,} (Band-2), keeping Dial-B."
        ),
        (
            f"5. Ledford-Tawn unit-Pareto Hill (q = {md['lt_q_grid'][4]:.3f}) yields eta = {s3['variants']['lt_pareto_hill_985']['eta']:.3f} "
            f"and E_dual = {s3['variants']['lt_pareto_hill_985']['e_dual']:.2f} (Band-2), and Weibull plotting positions "
            f"i/(N+1) at q = {md['lt_q_primary']:.3f} yield E_dual = {s3['variants']['lt_frechet_weib_975']['e_dual']:.2f} (Band-2), both keeping Dial-B."
        ),
        (
            f"6. Ledford-Tawn unit-Frechet log-log survival OLS (q = {md['lt_q_primary']:.3f}) yields eta = "
            f"{s3['variants']['lt_frechet_ols_975']['eta']:.3f} and E_dual = {s3['variants']['lt_frechet_ols_975']['e_dual']:.2f} "
            "(Band-2), keeping Dial-B."
        ),
        "",
        "Tempting wrong approaches:",
        (
            f"1. Standard cross-validation, rarefaction R^2, and copula AIC workflow (5-fold CV-winning Ridge L2 = {cv_best:.0f} "
            f"giving beta_1 = {s1['rivals']['ridge_cv']['beta1']:.3f}, gamma = {s1['rivals']['ridge_cv']['gamma']:.3f}, Gate_Cls = "
            f"{rt['rigorous_standard']['values']['Gate_Cls']:.2f} Band-1; Heaps rarefaction power law giving U(3.0) = "
            f"{int(round(s2['rivals']['heaps']['u3'])):,} Band-3; AIC-winning Student-t copula giving E_dual = "
            f"{s3['rivals']['student_t']['e_dual']:.2f} Band-3) selects Band-1 / Band-3 / Band-3 and Dial-C "
            f"(I_sys = {rt['rigorous_standard']['values']['Dial_Sys']:.2f}). Ruled out by MRS-2027 Section 3.1 "
            "requiring underlying population parameters rather than regularized predictive weights, by 50/50 split "
            f"discovery overshoot ({bt['heaps']:,.0f} vs actual {bt['actual']:,.0f}), and by empirical chi(u) decaying "
            f"from {chi_90:.4f} to {chi_995:.4f} refuting Student-t asymptotic dependence."
        ),
        (
            f"2. Direct raw estimation (unpenalized logistic MLE giving beta_1 = {s1['rivals']['mle']['beta1']:.3f}, "
            f"gamma = {s1['rivals']['mle']['gamma']:.3f}, Gate_Cls = {rt['direct_raw']['values']['Gate_Cls']:.2f} Band-3; "
            f"linear Good-Turing t * f_1 giving U(3.0) = {int(round(s2['rivals']['lin_gt']['u3'])):,} Band-3 or Chao-2009 "
            f"giving {int(round(s2['rivals']['chao2009']['u3'])):,} Band-1; Gaussian copula giving E_dual = "
            f"{s3['rivals']['gaussian']['e_dual']:.2f} Band-1) activates Band-3 / Band-3 / Band-1 and Dial-C "
            f"(I_sys = {rt['direct_raw']['values']['Dial_Sys']:.2f}). Ruled out by severe high-dimensional MLE "
            f"calibration failure (CV slope {cv_cs_mle:.3f}), neglect of multi-tier re-discovery overlap, and "
            f"Gaussian copula understatement of empirical upper-tail exceedance by {md['gauss_chi995_understatement_pct']:.1f}% at u = {md['chi_u_levels'][-1]:.3f}."
        ),
        "",
    ]

    out = os.path.join(TASK_DIR, "submission.md")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"writeup.py: wrote {out}")
    return out


if __name__ == "__main__":
    write_submission()
