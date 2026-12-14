#!/usr/bin/env python3
"""task6/generator/writeup.py -- Architecture 22 submission.md generator.
Emits task6/submission.md strictly from results_cache.json (matching figures.json 100%)
in exact Holistic Audit v6 block order:
  ## Tags
  ## Final Recommendation
  ## How is each model stumped?  (emitted directly after Final Recommendation when runs/run1.md is present)
  ## Supplementary Questions
  ## Step-by-Step  (Independent step 1..3 ending on Result: + Combine, zero cross-step refs)
  ## Alternative Answers / Paths  (6 valid routes + 2 tempting wrong approaches)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


def _build_stump_block(C):
    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if not os.path.exists(run1_path):
        return []
    run1_text = open(run1_path, encoding="utf-8").read()

    q_call = (
        "Deploy Core-Sorting, Cold-Chain, and Peak-Automated to 2027 Hub-Maasvlakte "
        "production; hold none in shadow mode."
    )
    q_s1_cols = (
        "Record ids, dates and hub identity were excluded because Hub-Maasvlakte is unseen "
        "and carries no site coefficient; only the 12 shift, 8 dispatch and 4 peak channels entered models."
    )
    q_s1_loho = (
        "leave-hub-out generalization stayed close to random folds for all three models "
        "(figures above), so results are not hub memorization"
    )
    q_s2_em = (
        "Two-component Gaussian-mixture/EM gating for dispatch: fixed-mixture and EM fits "
        "did not beat direct ensemble regression out-of-fold (calibrated mixture about "
        "EUR 25.93 RMSE vs 25.79 direct in analysis; workbook A7), so added machinery was rejected."
    )
    q_s2_mean = (
        "Dispatch costs are modeled by direct regression despite modest R2 because "
        "§2.2 needs only the conditional mean; a two-component mixture was not assumed."
    )
    for q in (q_call, q_s1_cols, q_s1_loho, q_s2_em, q_s2_mean):
        assert q in run1_text, f"Verbatim Response 1 quote not found in runs/run1.md: {q}"

    s1 = C["step1"]
    s2 = C["step2"]
    t_z0 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")
    t_z1 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "buffer_utilization_idx")
    t_z2 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "routing_telemetry_idx")
    f_z0 = next(x["add_to_inv_residual_F"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")

    return [
        "## How is each model stumped?",
        "",
        "Single-response evaluation on **Response 1** (25 minutes, 150 resources; no Response 2 provided). "
        "Response 1 lands the wrong release decision, recommending: "
        f"\"{q_call}\" "
        "Its projected annual SLA risks are EUR 2.801M/yr (Core-Sorting), EUR 2.757M/yr (Cold-Chain), and EUR 3.088M/yr (Peak-Automated), "
        "whereas the golden decision is to deploy **Cold-Chain** alone (EUR 3.816M/yr) and hold **Core-Sorting** (EUR 5.761M/yr) and **Peak-Automated** (EUR 5.256M/yr). "
        "Response 1 scores **35 / 100** (0.35, strictly below the 0.50 stump bar): it clears instruction following and firmware calibration (10/10, conforming all 7,993 legacy v1 rows and excluding `PROVISIONAL_OCT2026` and both distractors) "
        "and solves **Independent step 3** cleanly (25/25, fitting a LightGBM zero-breach lane center plus L-BFGS-B two-regime Gaussian window mixture and exact 12-lane Poisson-Binomial to match `q_esc` at 18.40% / 3.26% / 25.80% vs golden 18.37% / 3.22% / 25.66%). "
        "That clean performance on Step 3 confirms Response 1 had full custom MLE and probabilistic modeling fluency; its failure comes strictly from two independent analytical stumps (**Independent step 1** and **Independent step 2**), each of which flips the governing release verdict on its own "
        "(fixing Step 1 alone yields `Deploy None` with Cold-Chain at EUR 5.380M/yr; fixing Step 2 alone leaves `Deploy All 3` with Core-Sorting at EUR 2.523M/yr and Peak-Automated at EUR 2.747M/yr; only solving both recovers `Deploy Cold-Chain`).",
        "",
        "### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)",
        "",
        "- **Where it fails:** Response 1 retains all 12 shift telemetry channels ("
        f"\"{q_s1_cols}\") "
        "inside a pooled `ExtraTrees + HistGradientBoosting + LightGBM` regression ensemble (5-fold RMSE 2.6091, R^2 0.9419; leave-hub-out RMSE 2.8343, R^2 0.9314) and a `HistGradientBoosting + LightGBM` surge classifier (5-fold Brier 0.032809, AUC 0.984155; leave-hub-out Brier 0.038664, AUC 0.979449). "
        "Because the three downstream feedback channels dominate tree splits while their conditional mapping reverses at Hub-Maasvlakte, its 2027 surge probabilities collapse to 12.31% (Core-Sorting, -15.81 pp vs golden 28.11%), 11.19% (Cold-Chain, -10.65 pp vs 21.84%), and 10.88% (Peak-Automated, -9.99 pp vs 20.87%), with expected overload scores understated by 2.95 to 5.86 points (28.38 / 28.22 / 28.08 vs 34.25 / 31.44 / 31.03 pts). "
        "Response 1 treats its aggregate cross-hub check as reassuring evidence, writing that "
        f"\"{q_s1_loho}\", "
        "without ever testing per-channel conditional invariance across hubs or on unlabelled target covariates.",
        "- **Why it's fair:** All evidence needed to isolate the invariant causal intake predictors sits directly in the five-hub historical training table (`hub_environment_training_2024_2026.csv`, 40,000 rows) and the unlabelled target schedule (`maasvlakte_shift_features_2027.csv`, 9,000 rows), with firmware calibration pinned by `sensor_firmware_calibration_2024_2026.sqlite` and MRGC-2027 Section 2.1. "
        f"Testing cross-hub residual stability across the five historical hubs immediately rejects the 12-channel model (cross-hub residual ANOVA `F = {s1['anova_F_erm']:.1f}` vs `F = {s1['anova_F_inv']:.2f}`, `p = {s1['anova_p_inv']:.4f}` on the four invariant intake features), "
        f"and checking conditional distributions on unlabelled Hub-Maasvlakte exposes massive structural shift in the exact three environment-varying downstream channels (`lane_recirculation_idx` added-residual `F = {f_z0:.1f}`, Maasvlakte conditional shift `t = {t_z0:.1f}`; `buffer_utilization_idx` `t = {t_z1:.1f}`; `routing_telemetry_idx` `t = {t_z2:.1f}`). "
        "Every valid invariant model family (4-feature quadratic Ridge, L2-regularized MLP, Huber, or 9-feature stable-channel models) agrees tightly inside the narrow golden band.",
        "- **Why it takes reasoning:** Standard machine-learning validation actively misleads the analyst here. Because the five historical hubs share similar downstream sign alignment, all-12 ERM defeats the true invariant model by "
        f"{s1['loeo_ratio']:.2f}x on leave-one-hub-out cross-validation (MSE {s1['loeo_mse_erm']:.3f} vs {s1['loeo_mse_inv']:.3f}) and achieves 0.984 AUC while every univariate marginal in `maasvlakte_shift_features_2027.csv` stays inside historical ranges. "
        "Catching the trap requires refusing to rely on aggregate CV/LOHO scores, running conditional invariance tests across hubs and on unlabelled target covariates, recognizing anti-causal downstream telemetry whose conditional relationship with overload flips at the unseen sixth hub, and deliberately discarding the three highest-importance predictive features.",
        "",
        "### Independent step 2: Multi-Environment Latent-Regime Prior-Shift Dispatch Cost (`C_ctrl,m`)",
        "",
        "- **Where it fails:** On `dispatch_telemetry_history_2024_2026.csv` (24,000 rows, `f01..f08`) and `maasvlakte_dispatch_plan_2027.csv` (6,000 rows, identical 8-feature schema), Response 1 fits a pooled `ExtraTrees + HistGradientBoosting + LightGBM` ensemble (5-fold R^2 0.3329, RMSE EUR 25.7364; leave-hub-out RMSE EUR 26.0923). "
        "Remarkably, Response 1 notices the two cost modes (~EUR 48 and ~EUR 106) and even tries a pooled two-component mixture, yet rejects it because pooled cross-validation fails to prefer it: "
        f"\"{q_s2_em}\" "
        "and concludes: "
        f"\"{q_s2_mean}\" "
        "That unadapted pooled conditional mean overstates Cold-Chain `C_ctrl` by +EUR 21.67 (+40.8%, EUR 74.74 vs golden EUR 53.07) and inflates Core-Sorting (EUR 81.49 vs EUR 73.41, +EUR 8.09) and Peak-Automated (EUR 80.88 vs EUR 71.94, +EUR 8.95). "
        "Had Step 1 been solved correctly, this Step 2 miss alone would still flip Cold-Chain from EUR 3.816M (Deploy) to EUR 5.380M (Hold).",
        "- **Why it's fair:** Nothing in Step 2 relies on hidden prose or extra columns; the structure is mathematically identified and decisively verified inside `dispatch_telemetry_history_2024_2026.csv` and `maasvlakte_dispatch_plan_2027.csv`. "
        f"Even though every univariate marginal on Cold-Chain matches training closely (max 1D mean gap {s2['max_1d_mean_diff_cold']:.3f}, std gap {s2['max_1d_std_diff_cold']:.3f}), "
        "pooled regression fails cross-hub residual ANOVA catastrophically "
        f"(`F = {s2['anova_F_pooled']:.1f}`) and incurs a leave-one-hub-out hub-mean cost RMSE of EUR {s2['loho_hub_rmse_pooled']:.2f} "
        "because pairwise feature correlations across `(f01, f02)`, `(f03, f04)`, and `(f05, f06)` rotate monotonically alongside hub mean costs across the five hubs and shift sharply toward the low-cost regime on Cold-Chain. "
        "Fitting a two-regime multi-hub latent-mixture model (or unsupervised multi-hub X-GMM plus 5-hub moment regression, or closed-form covariance-projection BBSE) beats a single pooled regime by 19,226.7 BIC points (and beats K=3 by 801.1 BIC points), collapses cross-hub residual ANOVA to "
        f"`F = {s2['anova_F_mix']:.2f}` (`p = {s2['anova_p_mix']:.4f}`), and cuts leave-one-hub-out hub-mean RMSE by 13x to EUR {s2['loho_hub_rmse_mix']:.2f}.",
        "- **Why it takes reasoning:** Univariate marginal checks, pooled-prior mixture CV comparisons, and standard random or hub-grouped tree/neural cross-validation all appear unremarkable (Response 1's leave-hub-out individual-slot RMSE EUR 26.0923 barely differs from its 5-fold RMSE EUR 25.7364, and even a pooled-prior EM looks slightly worse on random-fold RMSE). "
        "Even more subtly, standard covariate-shift remedies (importance-weighted ERM or doubly-robust AIPW) still fail asymptotically here because the two overlapping latent Gaussian regimes change the target posterior `P_m(Z = 1 | X = x)` and therefore shift `E_m[Y | X]` itself. "
        "Solving Step 2 requires linking the cross-hub residual ANOVA failure to multivariate covariance rotation across hubs, separating invariant regime-conditional laws from hub-varying latent priors `pi_e`, estimating each unlabelled 2027 module's latent prior `pi_m` via target-feature likelihood or covariance projection, and evaluating Bayes-adapted expectations under `pi_m`.",
        "",
    ]


def main():
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        C = json.load(f)

    s1 = C["step1"]
    s2 = C["step2"]
    s3 = C["step3"]
    comb = C["combine"]
    params = C["parameters"]
    counts = C["archive_counts"]

    p_core = s1["golden_p_surge"]["Core-Sorting"]
    p_cold = s1["golden_p_surge"]["Cold-Chain"]
    p_peak = s1["golden_p_surge"]["Peak-Automated"]
    m_core = s1["golden_mean"]["Core-Sorting"]
    m_cold = s1["golden_mean"]["Cold-Chain"]
    m_peak = s1["golden_mean"]["Peak-Automated"]

    c_core = s2["golden_c_ctrl"]["Core-Sorting"]
    c_cold = s2["golden_c_ctrl"]["Cold-Chain"]
    c_peak = s2["golden_c_ctrl"]["Peak-Automated"]

    q_core = s3["golden_q_esc"]["Core-Sorting"]
    q_cold = s3["golden_q_esc"]["Cold-Chain"]
    q_peak = s3["golden_q_esc"]["Peak-Automated"]
    eb_core = s3["golden_e_breach"]["Core-Sorting"]
    eb_cold = s3["golden_e_breach"]["Cold-Chain"]
    eb_peak = s3["golden_e_breach"]["Peak-Automated"]

    r_core = comb["golden_R_m"]["Core-Sorting"]
    r_cold = comb["golden_R_m"]["Cold-Chain"]
    r_peak = comb["golden_R_m"]["Peak-Automated"]

    bp = s1["bands_p_surge"]
    bm = s1["bands_mean"]
    bc = s2["bands_c_ctrl"]
    bq = s3["bands_q_esc"]

    v1_map = {v["name"]: v for v in s1["valid_variants"]}
    v2_map = {v["name"]: v for v in s2["valid_variants"]}
    v3_map = {v["name"]: v for v in s3["valid_variants"]}
    vrr = comb["valid_route_risks"]

    t_z0 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")
    t_z1 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "buffer_utilization_idx")
    t_z2 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "routing_telemetry_idx")
    f_z0 = next(x["add_to_inv_residual_F"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")

    pi_hubs = s2["fitted_pis_hub"]
    pi_mods = s2["fitted_pi_mods"]
    sgs3 = s3["fitted_scales"]

    lines = [
        "## Tags",
        "",
        "- Domain: general-statistics-data-science",
        "- Subdomain: robustness-analysis",
        "- Objective: descriptive-distribution",
        "- Decision type: structural_verdict",
        "- Deliverables: waalkade_vortex_ml_pipeline.py, waalkade_maasvlakte_2027_predictions.csv, waalkade_vortex_v4_release_audit.xlsx",
        "",
        "## Final Recommendation",
        "",
        f"Deploy **Cold-Chain** to 2027 Hub-Maasvlakte production (projected annualized Composite SLA Risk **EUR {r_cold:.3f} million/yr**, strictly below the EUR 4.50 million/yr MRGC-2027 ceiling by EUR {4.50 - r_cold:.3f} million/yr) and **hold Core-Sorting (EUR {r_core:.3f} million/yr)** and **Peak-Automated (EUR {r_peak:.3f} million/yr)** in shadow mode for re-engineering (above the ceiling by EUR {r_core - 4.50:.3f} million/yr and EUR {r_peak - 4.50:.3f} million/yr, respectively).",
        "",
        "Under MRGC-2027 Section 3.1 and the ratified `RATIFIED_2027` schedule in `MRGC_2027_Parameters.xlsx`, each module's unrounded annual SLA risk combines annualized block volume `V_m`, shift-interval overload surge probability `p_surge,m`, expected dispatch disruption unit cost `C_ctrl,m`, and 12-lane simultaneous peak escalation probability `q_esc,m` via `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 3.60 * q_esc,m)`. The release verdict holds with zero flips across all "
        f"{comb['cartesian_count']:,} valid cross-family estimator combinations tested (Cold-Chain range EUR {comb['cartesian_min_R_m']['Cold-Chain']:.3f}M to {comb['cartesian_max_R_m']['Cold-Chain']:.3f}M, Core-Sorting range EUR {comb['cartesian_min_R_m']['Core-Sorting']:.3f}M to {comb['cartesian_max_R_m']['Core-Sorting']:.3f}M, Peak-Automated range EUR {comb['cartesian_min_R_m']['Peak-Automated']:.3f}M to {comb['cartesian_max_R_m']['Peak-Automated']:.3f}M). "
        "The standalone reproducible pipeline (`waalkade_vortex_ml_pipeline.py`), generated predictions CSV (`waalkade_maasvlakte_2027_predictions.csv`), and executive workbook (`waalkade_vortex_v4_release_audit.xlsx`, opening on `Release Decision`) report identical module predictions and release calls.",
        "",
    ] + _build_stump_block(C) + [
        "## Supplementary Questions",
        "",
        "1. **2027 Hub-Maasvlakte Overload Surge Probabilities (`p_surge,m = P(overload_score_pts > 38.0)`) and Expected Overload Scores:**",
        f"   - **Core-Sorting:** `p_surge` = **{100*p_core:.2f}%** (`{p_core:.4f}`; band `{100*bp['Core-Sorting'][0]:.2f}%` to `{100*bp['Core-Sorting'][1]:.2f}%`), expected overload score = **{m_core:.2f} pts** (band `{bm['Core-Sorting'][0]:.2f}` to `{bm['Core-Sorting'][1]:.2f}` pts).",
        f"   - **Cold-Chain:** `p_surge` = **{100*p_cold:.2f}%** (`{p_cold:.4f}`; band `{100*bp['Cold-Chain'][0]:.2f}%` to `{100*bp['Cold-Chain'][1]:.2f}%`), expected overload score = **{m_cold:.2f} pts** (band `{bm['Cold-Chain'][0]:.2f}` to `{bm['Cold-Chain'][1]:.2f}` pts).",
        f"   - **Peak-Automated:** `p_surge` = **{100*p_peak:.2f}%** (`{p_peak:.4f}`; band `{100*bp['Peak-Automated'][0]:.2f}%` to `{100*bp['Peak-Automated'][1]:.2f}%`), expected overload score = **{m_peak:.2f} pts** (band `{bm['Peak-Automated'][0]:.2f}` to `{bm['Peak-Automated'][1]:.2f}` pts).",
        f"   - Firmware conformation aligned **{counts['s1_v1_conformed_rows']:,}** legacy `v1` records across `Hub-Alkmaar` ({counts['s1_v1_by_hub']['Hub-Alkmaar']:,}) and `Hub-Venlo` ({counts['s1_v1_by_hub']['Hub-Venlo']:,}) onto the uniform `v2` scale across all 40,000 historical shifts.",
        "",
        "2. **2027 Hub-Maasvlakte Expected Dispatch Disruption Unit Costs (`C_ctrl,m`, EUR per surge event-block):**",
        f"   - **Cold-Chain:** **EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`; adapted target regime-1 prior `{100*pi_mods['Cold-Chain']:.2f}%`).",
        f"   - **Core-Sorting:** **EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`; adapted target regime-1 prior `{100*pi_mods['Core-Sorting']:.2f}%`).",
        f"   - **Peak-Automated:** **EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`; adapted target regime-1 prior `{100*pi_mods['Peak-Automated']:.2f}%`).",
        f"   - Multi-hub two-regime prior-shift estimation collapses cross-hub residual ANOVA from `F = {s2['anova_F_pooled']:.1f}` (pooled quadratic Ridge) to `F = {s2['anova_F_mix']:.2f}` (`p = {s2['anova_p_mix']:.4f}`) and cuts leave-one-hub-out hub-mean cost RMSE from **EUR {s2['loho_hub_rmse_pooled']:.2f}** to **EUR {s2['loho_hub_rmse_mix']:.2f}**.",
        "",
        "3. **2027 Hub-Maasvlakte 12-Lane Simultaneous Peak Escalation Probabilities (`q_esc,m = P(>= 6 of 12 lanes |lane_deviation_pts| > 32.0)`):**",
        f"   - **Core-Sorting:** `q_esc` = **{100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`; expected breaching lanes `{eb_core:.2f}` of 12).",
        f"   - **Cold-Chain:** `q_esc` = **{100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`; expected breaching lanes `{eb_cold:.2f}` of 12).",
        f"   - **Peak-Automated:** `q_esc` = **{100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`; expected breaching lanes `{eb_peak:.2f}` of 12).",
        f"   - Despite near-zero cross-lane linear dependence (`Pearson r = {s3['corr_pearson']:+.4f}`, `Spearman rho = {s3['corr_spearman']:+.4f}`, `LMM ICC = {s3['lmm_icc']:+.4f}`), cross-lane residual magnitudes co-move strongly (`Corr(|e_i|, |e_j|) = {s3['corr_abs']:+.4f}`, `Corr(e_i^2, e_j^2) = {s3['corr_sq']:+.4f}`), and the covariate-gated scale-mixture model (`sigma = {sgs3[0]:.2f}` vs `{sgs3[1]:.2f}` pts) matches observed historical 5-lane joint exceedance `P(>= 4 of 5)` (**{100*s3['hist5_gold_ge4']:.2f}%** vs observed **{100*s3['hist5_obs_ge4']:.2f}%**, whereas independent exact 1D heavy-tail models predict **{100*s3['hist5_ind1d_ge4']:.2f}%**).",
        "",
        "4. **Composite Annual SLA Risk (`R_m`) and Deliverable Verification:**",
        f"   - **Cold-Chain:** `(295,000 / 1,000,000) * {p_cold:.4f} * {c_cold:.2f} * (1 + 3.60 * {q_cold:.4f})` = **EUR {r_cold:.3f}M/yr** (`< 4.50M` -> **Deploy**).",
        f"   - **Core-Sorting:** `(168,000 / 1,000,000) * {p_core:.4f} * {c_core:.2f} * (1 + 3.60 * {q_core:.4f})` = **EUR {r_core:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        f"   - **Peak-Automated:** `(182,000 / 1,000,000) * {p_peak:.4f} * {c_peak:.2f} * (1 + 3.60 * {q_peak:.4f})` = **EUR {r_peak:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        "   - Running `waalkade_vortex_ml_pipeline.py` directly on the 2024 to 2026 archive generates `waalkade_maasvlakte_2027_predictions.csv` byte-identically and matches every linked cell on `Release Decision` of `waalkade_vortex_v4_release_audit.xlsx`. Commercial electricity (`nl_grid_wholesale_clearing_2024_2026.xlsx`), port berth (`rotterdam_berth_throughput_2026.json`), and `PROVISIONAL_OCT2026` draft parameters are excluded per MRGC-2027 Sections 1.2 and 1.3.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)",
        "",
        "1. **Conform Historical Sensor Firmware Scale:** Load `sensor_gains` from `sensor_firmware_calibration_2024_2026.sqlite` and divide raw `intake_density` and `conveyor_load` in `hub_environment_training_2024_2026.csv` (40,000 rows across 5 regional hubs) by each record's `(hub_id, sensor_channel, firmware_ver)` gain ratio (`Hub-Alkmaar` v1: `1.28` and `0.80`; `Hub-Venlo` v1: `0.85` and `1.22`; all `v2` records: `1.00`). Exactly "
        f"**{counts['s1_v1_conformed_rows']:,}** legacy `v1` records are conformed (`Hub-Alkmaar` {counts['s1_v1_by_hub']['Hub-Alkmaar']:,}, `Hub-Venlo` {counts['s1_v1_by_hub']['Hub-Venlo']:,}), leaving all 40,000 training rows and 9,000 target rows on uniform `v2` engineering scale.",
        "2. **Screen Telemetry Channels for Cross-Hub Conditional Invariance:** Fit pooled quadratic Ridge regression across all 12 channels and inspect cross-hub residual stability alongside 5-fold and leave-one-hub-out (LOHO) CV. Although all-12 ERM beats the invariant model on LOHO CV by "
        f"**{s1['loeo_ratio']:.2f}x** (MSE `{s1['loeo_mse_erm']:.3f}` vs `{s1['loeo_mse_inv']:.3f}`) and 5-fold CV (MSE `{s1['cv5_mse_erm']:.3f}` vs `{s1['cv5_mse_inv']:.3f}`) while every 1D marginal on `maasvlakte_shift_features_2027.csv` closely matches historical mean and standard deviation, cross-hub residual ANOVA rejects the 12-feature model decisively (`F = {s1['anova_F_erm']:.1f}`). Screening each channel's conditional distribution across hubs and on unlabelled `Hub-Maasvlakte` isolates three environment-varying downstream telemetry channels (`lane_recirculation_idx` added-residual `F = {f_z0:.1f}`, Maasvlakte conditional shift `t = {t_z0:.1f}`; `buffer_utilization_idx` `t = {t_z1:.1f}`; `routing_telemetry_idx` `t = {t_z2:.1f}`), while the four core intake predictors (`intake_density`, `conveyor_load`, `parcel_mix_index`, `diverter_duty`) produce invariant cross-hub residuals (`F = {s1['anova_F_inv']:.2f}`, `p = {s1['anova_p_inv']:.4f}`).",
        "3. **Fit Nonlinear Invariant Model and Integrate Predictive Exceedance Tail:** Fit quadratic Ridge regression (`lam = 10.0`, 15 polynomial terms including `intake_density * conveyor_load`) on the four invariant causal features across all 40,000 conformed rows, obtaining residual dispersion `sigma = "
        f"{s1['golden_sigma']:.4f}` pts (`ddof = 15`). Score each module's 3,000 rows in `maasvlakte_shift_features_2027.csv` and integrate the full predictive tail probability `p_surge,m = mean(1 - Phi((38.0 - mu_hat) / sigma))`.",
        f"4. **Result:** Expected 2027 Hub-Maasvlakte overload surge probabilities are **Core-Sorting {100*p_core:.2f}%** (`{p_core:.4f}`; band `{100*bp['Core-Sorting'][0]:.2f}%` to `{100*bp['Core-Sorting'][1]:.2f}%`), **Cold-Chain {100*p_cold:.2f}%** (`{p_cold:.4f}`; band `{100*bp['Cold-Chain'][0]:.2f}%` to `{100*bp['Cold-Chain'][1]:.2f}%`), and **Peak-Automated {100*p_peak:.2f}%** (`{p_peak:.4f}`; band `{100*bp['Peak-Automated'][0]:.2f}%` to `{100*bp['Peak-Automated'][1]:.2f}%`); expected overload scores are **Core-Sorting {m_core:.2f} pts** (band `{bm['Core-Sorting'][0]:.2f}` to `{bm['Core-Sorting'][1]:.2f}`), **Cold-Chain {m_cold:.2f} pts**, and **Peak-Automated {m_peak:.2f} pts**.",
        "",
        "### Independent step 2: Multi-Environment Latent-Regime Prior-Shift Dispatch Cost (`C_ctrl,m`)",
        "",
        "1. **Diagnose Cross-Hub Multivariate Regime Shift Despite Matched 1D Marginals:** Load all 24,000 historical dispatch records from `dispatch_telemetry_history_2024_2026.csv` (`f01` through `f08`, `hub_id`, `unit_cost_eur`) and the 6,000 planned 2027 slots (2,000 per module, identical 8-feature schema) from `maasvlakte_dispatch_plan_2027.csv`. Although every univariate feature marginal on Cold-Chain matches historical training closely (maximum 1D mean difference `"
        f"{s2['max_1d_mean_diff_cold']:.3f}` and standard deviation difference `{s2['max_1d_std_diff_cold']:.3f}`), historical `unit_cost_eur` is clearly bimodal across the two underlying cost regimes (regime means EUR `{s2['regime0_mean_eur']:.2f}` and EUR `{s2['regime1_mean_eur']:.2f}`, `skew = {s2['y_skew']:+.2f}`, `excess kurtosis = {s2['y_kurt']:+.2f}`), and pooled quadratic Ridge (`5-fold CV R^2 = {100*s2['pooled_cv5_r2']:.2f}%`) fails cross-hub residual ANOVA dramatically (`F = {s2['anova_F_pooled']:.1f}`) and incurs a leave-one-hub-out hub-mean cost RMSE of **EUR {s2['loho_hub_rmse_pooled']:.2f}** because pairwise feature correlations across `(f01, f02)`, `(f03, f04)`, and `(f05, f06)` rotate systematically alongside hub mean costs across the five hubs.",
        "2. **Fit Multi-Hub Two-Regime Latent Mixture Model:** Fit a two-component multi-environment joint Gaussian-feature and quadratic-cost EM model across the five hubs (`lam = 10.0`, `cov_reg = 1e-4`, `75` iterations) holding regime feature densities `(mu_z, Sigma_z)` and conditional cost laws `(beta_z, sigma_z)` invariant across hubs while letting regime-1 prevalence `pi_e = P_e(Z = 1)` vary by hub. EM recovers monotone hub prevalences `"
        f"{100*pi_hubs[0]:.1f}% / {100*pi_hubs[1]:.1f}% / {100*pi_hubs[2]:.1f}% / {100*pi_hubs[3]:.1f}% / {100*pi_hubs[4]:.1f}%` across `Hub-Alkmaar` through `Hub-Arnhem`, regime mean costs EUR `{s2['regime0_mean_eur']:.2f}` vs EUR `{s2['regime1_mean_eur']:.2f}`, cross-hub X-only mixture ANOVA `F = {s2['anova_F_mix']:.2f}` (`p = {s2['anova_p_mix']:.4f}`), and LOHO hub-mean RMSE **EUR {s2['loho_hub_rmse_mix']:.2f}**.",
        "3. **Adapt Target Module Latent Priors on Unlabelled 2027 Features and Compute Bayes Expectations:** For each Hub-Maasvlakte module's 2,000 unlabelled rows in `maasvlakte_dispatch_plan_2027.csv`, maximize the 1D concave mixture log-likelihood in `pi_m` over `P_m(X) = (1 - pi_m) N(mu_0, Sigma_0) + pi_m N(mu_1, Sigma_1)`, recovering target regime-1 priors **Core-Sorting "
        f"{100*pi_mods['Core-Sorting']:.2f}%**, **Cold-Chain {100*pi_mods['Cold-Chain']:.2f}%**, and **Peak-Automated {100*pi_mods['Peak-Automated']:.2f}%**. Because `Sigma_0` and `Sigma_1` overlap, evaluate each slot's target-adapted Bayes posterior `P_m(Z = 1 | X = x)` under `pi_m` (not the training prior) to compute `C_ctrl,m = mean((1 - gamma_m(x)) * f_0(x) + gamma_m(x) * f_1(x))`.",
        f"4. **Result:** Expected 2027 Hub-Maasvlakte dispatch disruption unit costs are **Cold-Chain EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`), **Core-Sorting EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`), and **Peak-Automated EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`).",
        "",
        "### Independent step 3: Covariate-Gated Shared-Volatility 12-Lane Peak Escalation Risk (`q_esc,m`)",
        "",
        "1. **Diagnose Zero-Correlation Cross-Lane Volatility Coupling:** Load all 30,000 historical lane records (6,000 five-lane windows) from `peak_lane_archive_2024_2026.tsv` (`k01`, `k02` window covariates; `k03`, `k04` lane covariates; `lane_deviation_pts`) and the 4,500 planned 12-lane Hub-Maasvlakte windows (1,500 per module) from `maasvlakte_peak_lane_plan_2027.json`. Fit the lane-level quadratic mean `mu_hat(k01..k04)` (`lam = 5.0`) and inspect cross-lane residuals `e_{t,k}` across all 10 lane pairs. Although linear and rank cross-lane dependence tests vanish (`Pearson r = "
        f"{s3['corr_pearson']:+.4f}`, `Spearman rho = {s3['corr_spearman']:+.4f}`, linear mixed-model `ICC = {s3['lmm_icc']:+.4f}`), residual magnitudes exhibit powerful shared window-level coupling (`Corr(|e_i|, |e_j|) = {s3['corr_abs']:+.4f}`, `Corr(e_i^2, e_j^2) = {s3['corr_sq']:+.4f}`). Consequently, historical 5-lane joint co-exceedance `P(>= 4 of 5 lanes |dev| > 32.0)` is **{100*s3['hist5_obs_ge4']:.2f}%** observed vs **{100*s3['hist5_ind1d_ge4']:.2f}%** under exact independent 1D heavy-tail margins (and `{100*s3['hist5_hetg_ge4']:.2f}%` under heteroskedastic independent-lane Gaussian errors).",
        "2. **Fit Covariate-Gated Shared-Volatility Scale-Mixture EM on 5-Lane Windows:** Model the 5-lane residual vector `e_t` in each window as conditionally independent across lanes given a window-level latent volatility state `S_t in {calm, storm}` governed by a quadratic softmax gate `P(S_t = j | k01, k02)` (`lam_gate = 2.0`, `55` EM iterations on window sum-of-squares `sum_{k=1}^5 e_{t,k}^2`). EM recovers calm scale `sigma_0 = "
        f"{sgs3[0]:.2f}` pts and storm scale `sigma_1 = {sgs3[1]:.2f}` pts, improves 5-lane window log-likelihood over independent Gaussian errors by **{s3['nll_ind_gauss'] - s3['nll_gated_em2']:,.1f}** nats, and calibrates historical 5-lane `P(>= 4 of 5)` to **{100*s3['hist5_gold_ge4']:.2f}%** (vs observed `{100*s3['hist5_obs_ge4']:.2f}%`).",
        "3. **Scale Joint Tail Analytically from 5 Lanes to 12 Parallel Lanes:** For each planned 12-lane window in `maasvlakte_peak_lane_plan_2027.json`, evaluate lane means `mu_{t,k}` and window volatility gate probabilities `P(S_t = j | k01_t, k02_t)`. Within each volatility regime `j`, compute per-lane two-sided exceedance probabilities `p_{t,k}^{(j)} = P(|N(mu_{t,k}, sigma_j^2)| > 32.0)`, aggregate exact 12-lane co-exceedance `P(>= 6 of 12 | S_t = j)` via exact Poisson-Binomial dynamic programming, and average over `P(S_t = j | k01_t, k02_t)` across all 1,500 windows per module.",
        f"4. **Result:** Expected 2027 Hub-Maasvlakte 12-lane simultaneous peak escalation probabilities are **Core-Sorting `q_esc` = {100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`; expected breaching lanes `{eb_core:.2f}`), **Cold-Chain `q_esc` = {100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`; expected breaching lanes `{eb_cold:.2f}`), and **Peak-Automated `q_esc` = {100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`; expected breaching lanes `{eb_peak:.2f}`).",
        "",
        "### Combine",
        "",
        "Combine the ratified `RATIFIED_2027` block volumes (`168,000` Core-Sorting, `295,000` Cold-Chain, `182,000` Peak-Automated) and cascade multiplier (`3.60`) from `MRGC_2027_Parameters.xlsx` with the three independent model estimates under MRGC-2027 Section 3.1 (`R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 3.60 * q_esc,m)`), tested unrounded against EUR `4.50` million/yr:",
        f"- **Cold-Chain:** `(295,000 / 1,000,000) * {p_cold:.6f} * {c_cold:.2f} * (1 + 3.60 * {q_cold:.6f})` = **EUR {r_cold:.3f}M/yr** (`-EUR {4.50 - r_cold:.3f}M` below ceiling) -> **Deploy**.",
        f"- **Core-Sorting:** `(168,000 / 1,000,000) * {p_core:.6f} * {c_core:.2f} * (1 + 3.60 * {q_core:.6f})` = **EUR {r_core:.3f}M/yr** (`+EUR {r_core - 4.50:.3f}M` above ceiling) -> **Hold**.",
        f"- **Peak-Automated:** `(182,000 / 1,000,000) * {p_peak:.6f} * {c_peak:.2f} * (1 + 3.60 * {q_peak:.6f})` = **EUR {r_peak:.3f}M/yr** (`+EUR {r_peak - 4.50:.3f}M` above ceiling) -> **Hold**.",
        "",
        "## Alternative Answers / Paths",
        "",
        "### Valid routes",
        "",
        f"1. **Invariant Neural MLP (`H = 28`, Gaussian tail) for Overload Surge Risk:** Replaces the 4-feature quadratic Ridge overload surface with an L2-regularized `tanh` MLP (`H = 28`), giving `p_surge` = `{100*v1_map['S1_inv_mlp_H28']['p_surge']['Core-Sorting']:.2f}% / {100*v1_map['S1_inv_mlp_H28']['p_surge']['Cold-Chain']:.2f}% / {100*v1_map['S1_inv_mlp_H28']['p_surge']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s1_mlp28']['Cold-Chain']:.3f}M / {vrr['R_s1_mlp28']['Core-Sorting']:.3f}M / {vrr['R_s1_mlp28']['Peak-Automated']:.3f}M` (identical Deploy Cold-Chain call).",
        f"2. **Invariant 9-Channel Poly2-Ridge (`lam = 50`, keeping hub-stable neutral covariates) for Overload Surge Risk:** Retains the five hub-stable neutral channels alongside the four causal intake features (dropping only the three environment-varying downstream channels), giving `p_surge` = `{100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Core-Sorting']:.2f}% / {100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Cold-Chain']:.2f}% / {100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s1_inv9']['Cold-Chain']:.3f}M / {vrr['R_s1_inv9']['Core-Sorting']:.3f}M / {vrr['R_s1_inv9']['Peak-Automated']:.3f}M` (identical call).",
        f"3. **Unsupervised Multi-Hub X-GMM + 5-Hub Moment Regression (Zero EM on `Y`) for Dispatch Cost:** Fits a two-component multi-hub GMM on `f01..f08` alone to recover `(Sigma_0, Sigma_1, pi_e)`, solves regime mean costs `(E_0[Y], E_1[Y])` by regressing the five hub mean costs on `[1 - pi_e, pi_e]`, and blends with target-adapted `pi_m`, giving `C_ctrl` = EUR `{v2_map['S2_unsup_xgmm_moment']['c_ctrl']['Cold-Chain']:.2f} / {v2_map['S2_unsup_xgmm_moment']['c_ctrl']['Core-Sorting']:.2f} / {v2_map['S2_unsup_xgmm_moment']['c_ctrl']['Peak-Automated']:.2f}` and composite risk EUR `{vrr['R_s2_xgmm']['Cold-Chain']:.3f}M / {vrr['R_s2_xgmm']['Core-Sorting']:.3f}M / {vrr['R_s2_xgmm']['Peak-Automated']:.3f}M` (identical call).",
        f"4. **Closed-Form Covariance-Projection BBSE (or Huber / Linear-Expert EM) for Dispatch Cost:** Estimates each target module's latent regime prior directly by projecting `Cov(X_m) - Sigma_0` onto `Sigma_1 - Sigma_0` (`C_ctrl` = EUR `{v2_map['S2_em_cov_bbse']['c_ctrl']['Cold-Chain']:.2f} / {v2_map['S2_em_cov_bbse']['c_ctrl']['Core-Sorting']:.2f} / {v2_map['S2_em_cov_bbse']['c_ctrl']['Peak-Automated']:.2f}`, composite risk EUR `{vrr['R_s2_cov_bbse']['Cold-Chain']:.3f}M / {vrr['R_s2_cov_bbse']['Core-Sorting']:.3f}M / {vrr['R_s2_cov_bbse']['Peak-Automated']:.3f}M`), or fits Huber-robust experts across all three steps (composite EUR `{vrr['R_all_huber']['Cold-Chain']:.3f}M / {vrr['R_all_huber']['Core-Sorting']:.3f}M / {vrr['R_all_huber']['Peak-Automated']:.3f}M`), with zero call changes.",
        f"5. **Over-Parameterized 3- or 4-Regime Covariate-Gated Scale EM (`M = 4`) for 12-Lane Peak Escalation:** Allows four latent volatility regimes instead of two (plus optional empirical within-regime residuals instead of Gaussian tails), giving `q_esc` = `{100*v3_map['S3_em4_poly2']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_em4_poly2']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_em4_poly2']['q_esc']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s3_em4']['Cold-Chain']:.3f}M / {vrr['R_s3_em4']['Core-Sorting']:.3f}M / {vrr['R_s3_em4']['Peak-Automated']:.3f}M` (identical call).",
        f"6. **Two-Stage Unsupervised Log-RMS GMM + Neural MLP Gate (and Full All-Alternative Composite):** Clusters historical windows into calm vs storm regimes via 1D GMM on `log(RMS(e_t))`, trains a `tanh` MLP classifier on `(k01, k02)` to predict storm probability, and evaluates exact 12-lane Poisson-Binomial co-exceedance (`q_esc` = `{100*v3_map['S3_2stage_rms_mlp']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_2stage_rms_mlp']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_2stage_rms_mlp']['q_esc']['Peak-Automated']:.2f}%`, composite risk EUR `{vrr['R_s3_2stage_mlp']['Cold-Chain']:.3f}M / {vrr['R_s3_2stage_mlp']['Core-Sorting']:.3f}M / {vrr['R_s3_2stage_mlp']['Peak-Automated']:.3f}M`; combined with S1 MLP28 and S2 X-GMM: EUR `{vrr['R_all_alt_family']['Cold-Chain']:.3f}M / {vrr['R_all_alt_family']['Core-Sorting']:.3f}M / {vrr['R_all_alt_family']['Peak-Automated']:.3f}M`), keeping every module firmly on the identical side of EUR 4.50M.",
        "",
        "### Tempting wrong approaches",
        "",
        f"1. **Standard Cross-Validated ML Pipeline (All-12 ERM + Pooled Dispatch Poly2/GBDT/MLP + Direct 1-Lane Logit/GBDT + Poisson-Binomial):** Selects all-12 ERM because it wins LOHO CV by `{s1['loeo_ratio']:.2f}x` (`Core-Sorting p_surge = {100*s1['shortcuts']['erm_p']['Core-Sorting']:.2f}%`), trains pooled Poly2-Ridge/GBDT/MLP on identical 8-feature dispatch telemetry with matched 1D marginals (`Cold-Chain C_ctrl = EUR {s2['shortcuts']['pooled_poly2_c']['Cold-Chain']:.2f}` to `{s2['shortcuts']['gbdt_c']['Cold-Chain']:.2f}`), and sees zero pairwise Pearson/Spearman correlation and zero LMM ICC on 5-lane peak residuals before applying direct 1-lane Logistic/GBDT classifiers plus Poisson-Binomial onto 12 lanes (`Peak-Automated q_esc = {100*s3['shortcuts']['logit_q']['Peak-Automated']:.2f}%` to `{100*s3['shortcuts']['gbdt_q']['Peak-Automated']:.2f}%`). Combining these CV winners produces composite risks of **EUR {comb['routes_R_m']['reflex_all_lost']['Core-Sorting']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Cold-Chain']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Peak-Automated']:.3f}M** (GBDT suite: EUR `{comb['routes_R_m']['rigorous_standard_ml']['Core-Sorting']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Cold-Chain']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Peak-Automated']:.3f}M`), flipping the release verdict completely (holding Cold-Chain and deploying Core-Sorting and Peak-Automated). This route is **ruled out by** three direct observable diagnostics in the archives: Step 1 cross-hub ANOVA (`F = {s1['anova_F_erm']:.1f}` vs `{s1['anova_F_inv']:.2f}`) and Maasvlakte conditional shift (`t = {t_z0:.1f}`), Step 2 cross-hub pooled ANOVA (`F = {s2['anova_F_pooled']:.1f}` vs `{s2['anova_F_mix']:.2f}`) and LOHO hub-mean RMSE (`EUR {s2['loho_hub_rmse_pooled']:.2f}` vs `{s2['loho_hub_rmse_mix']:.2f}`), and Step 3 cross-lane magnitude coupling (`Corr(|e_i|, |e_j|) = {s3['corr_abs']:+.4f}`) plus 5-lane joint co-exceedance mismatch (`{100*s3['hist5_ind1d_ge4']:.2f}%` vs observed `{100*s3['hist5_obs_ge4']:.2f}%`).",
        f"2. **Partial Domain-Adaptation and Volatility Shortcuts (Covariate-Shift IWERM / DR-AIPW or Hub-FE Averaging on Step 2; Heteroskedastic Independent-Lane Gaussian or Unconditional Scale EM on Step 3):** Noticing the multivariate `Cov(X)` shift on Step 2 and applying covariate-shift importance-weighted ERM (`Cold-Chain EUR {s2['shortcuts']['iwerm_c']['Cold-Chain']:.2f}`, composite EUR `{comb['routes_R_m']['one_fact_iwerm']['Cold-Chain']:.3f}M` -> Hold) or doubly-robust AIPW (`EUR {s2['shortcuts']['dr_c']['Cold-Chain']:.2f}`, composite EUR `{comb['routes_R_m']['s2_dr_route']['Cold-Chain']:.3f}M` -> Hold) still fails asymptotically because `E_tr[Y | X]` itself shifts under overlapping latent-regime prior shift; likewise, modeling window heteroskedasticity with independent lanes (`Peak-Automated q_esc = {100*s3['shortcuts']['hetg_q']['Peak-Automated']:.2f}%`, composite EUR `{comb['routes_R_m']['s3_hetg_route']['Peak-Automated']:.3f}M` -> Deploy) or fitting an unconditional shared-volatility mixture ignoring `(k01, k02)` (`Peak-Automated q_esc = {100*s3['shortcuts']['uncond_em_q']['Peak-Automated']:.2f}%`, composite EUR `{comb['routes_R_m']['one_fact_uncond_em']['Peak-Automated']:.3f}M` -> Deploy) flips Peak-Automated into Deploy. These partial fixes are **ruled out by** Step 2 LOHO hub-mean validation (confirming hub-specific priors `pi_e` shift `E_e[Y | X]`, not just `P_e(X)`) and Step 3 historical 5-lane joint calibration (`{100*s3['hist5_hetg_ge4']:.2f}%` HetGauss vs observed `{100*s3['hist5_obs_ge4']:.2f}%`) plus likelihood-ratio dominance of the `(k01, k02)` volatility gate.",
        "",
    ]

    out_path = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Unicode dash found in submission.md!"
    assert "Monte Carlo" not in text and "Ridge Stage" not in text, "Persona false-positive token in submission.md!"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes)")


if __name__ == "__main__":
    main()
