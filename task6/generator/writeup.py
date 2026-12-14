#!/usr/bin/env python3
"""task6/generator/writeup.py -- Architecture 20 submission.md generator.
Emits task6/submission.md strictly from results_cache.json (matching figures.json 100%)
in exact Holistic Audit v6 block order:
  ## Tags
  ## Final Recommendation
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


def main():
    with open(os.path.join(HERE, "results_cache.json"), encoding="utf-8") as f:
        C = json.load(f)

    s1 = C["step1"]
    s2 = C["step2"]
    s3 = C["step3"]
    comb = C["combine"]
    params = C["params"]
    counts = C["archive_counts"]

    p_core = s1["golden_p_surge"]["Core-Sorting"]
    p_cold = s1["golden_p_surge"]["Cold-Chain"]
    p_peak = s1["golden_p_surge"]["Peak-Automated"]
    m_core = s1["golden_mean_score"]["Core-Sorting"]
    m_cold = s1["golden_mean_score"]["Cold-Chain"]
    m_peak = s1["golden_mean_score"]["Peak-Automated"]

    c_core = s2["golden_c_ctrl"]["Core-Sorting"]
    c_cold = s2["golden_c_ctrl"]["Cold-Chain"]
    c_peak = s2["golden_c_ctrl"]["Peak-Automated"]

    q_core = s3["golden_q_esc"]["Core-Sorting"]
    q_cold = s3["golden_q_esc"]["Cold-Chain"]
    q_peak = s3["golden_q_esc"]["Peak-Automated"]
    e_core = s3["golden_ey30"]["Core-Sorting"]
    e_cold = s3["golden_ey30"]["Cold-Chain"]
    e_peak = s3["golden_ey30"]["Peak-Automated"]

    r_core = comb["golden_R_m"]["Core-Sorting"]
    r_cold = comb["golden_R_m"]["Cold-Chain"]
    r_peak = comb["golden_R_m"]["Peak-Automated"]

    bp = s1["bands_p_surge"]
    bm = s1["bands_mean_score"]
    bc = s2["bands_c_ctrl"]
    bq = s3["bands_q_esc"]
    be = s3["bands_ey30"]

    v1_map = {v["name"]: v for v in s1["valid_variants"]}
    v2_map = {v["name"]: v for v in s2["valid_variants"]}
    v3_map = {v["name"]: v for v in s3["valid_variants"]}

    t_z0 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")
    t_z1 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "buffer_utilization_idx")
    t_z2 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "routing_telemetry_idx")
    f_z0 = next(x["add_to_inv_residual_F"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")

    # Helper to compute R_m for display in valid routes
    def risk_of(pm, cm, qm):
        return {
            m: (params["volumes"][m] / 1e6) * pm[m] * cm[m] * (1.0 + params["alpha_casc"] * qm[m])
            for m in WD.MODULES
        }

    r_v1_mlp = risk_of(v1_map["S1_mlp_H24_gauss"]["p_surge"], s2["golden_c_ctrl"], s3["golden_q_esc"])
    r_v1_9 = risk_of(v1_map["S1_poly2_inv9_lam50"]["p_surge"], s2["golden_c_ctrl"], s3["golden_q_esc"])
    r_v2_mlp = risk_of(s1["golden_p_surge"], v2_map["S2_pds_mlp_H48_dml_3f"]["c_ctrl"], s3["golden_q_esc"])
    r_v2_ols = risk_of(s1["golden_p_surge"], v2_map["S2_pds_poly2_ols_fwl"]["c_ctrl"], s3["golden_q_esc"])
    r_v3_bs = risk_of(s1["golden_p_surge"], s2["golden_c_ctrl"], v3_map["S3_bspline2d_ck"]["q_esc"])
    r_v3_mc = risk_of(s1["golden_p_surge"], s2["golden_c_ctrl"], v3_map["S3_mlp_H28_mc8000_s79"]["q_esc"])

    lines = [
        "## Tags",
        "",
        "- Domain: general-statistics-data-science",
        "- Subdomain: robustness-analysis",
        "- Objective: descriptive-distribution",
        "- Decision type: go_hold_or_stop",
        "- Deliverables: rijnveld_vortex_ml_pipeline.py, rijnveld_maasvlakte_2027_predictions.csv, rijnveld_vortex_v4_release_audit.xlsx",
        "",
        "## Final Recommendation",
        "",
        f"Deploy **Cold-Chain** to 2027 Hub-Maasvlakte production (projected annualized Composite SLA Risk **EUR {r_cold:.3f} million/yr**, strictly below the EUR 4.50 million/yr MRGC-2027 ceiling by EUR {4.50 - r_cold:.3f} million/yr) and **hold Core-Sorting (EUR {r_core:.3f} million/yr)** and **Peak-Automated (EUR {r_peak:.3f} million/yr)** in shadow mode for re-engineering (above the ceiling by EUR {r_core - 4.50:.3f} million/yr and EUR {r_peak - 4.50:.3f} million/yr, respectively).",
        "",
        "Under MRGC-2027 Section 3.1 and the ratified `RATIFIED_2027` schedule in `MRGC_2027_Parameters.xlsx`, each module's unrounded annual SLA risk combines annualized block volume `V_m`, shift-interval overload surge probability `p_surge,m`, scheduled throttle disruption unit cost `C_ctrl,m`, and 30-hour peak queue escape probability `q_esc,m` via `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`. The release call holds identically across every defensible statistical-learning specification family tested (zero call flips across all valid cross-family combinations; Cold-Chain range EUR "
        f"{comb['cartesian_min_R_m']['Cold-Chain']:.3f}M to {comb['cartesian_max_R_m']['Cold-Chain']:.3f}M, Core-Sorting range EUR {comb['cartesian_min_R_m']['Core-Sorting']:.3f}M to {comb['cartesian_max_R_m']['Core-Sorting']:.3f}M, Peak-Automated range EUR {comb['cartesian_min_R_m']['Peak-Automated']:.3f}M to {comb['cartesian_max_R_m']['Peak-Automated']:.3f}M). "
        "The reproducible training and inference script (`rijnveld_vortex_ml_pipeline.py`), generated predictions CSV (`rijnveld_maasvlakte_2027_predictions.csv`), and executive workbook (`rijnveld_vortex_v4_release_audit.xlsx`, opening on `Release Decision`) carry identical module predictions and release decisions.",
        "",
        "## Supplementary Questions",
        "",
        "1. **2027 Hub-Maasvlakte Overload Surge Probabilities (`p_surge,m = P(overload_score_pts > 38.0)`) and Expected Overload Scores:**",
        f"   - **Core-Sorting:** `p_surge` = **{100*p_core:.2f}%** (`{p_core:.4f}`; band `{100*bp['Core-Sorting'][0]:.2f}%` to `{100*bp['Core-Sorting'][1]:.2f}%`), expected overload score = **{m_core:.2f} pts** (band `{bm['Core-Sorting'][0]:.2f}` to `{bm['Core-Sorting'][1]:.2f}` pts).",
        f"   - **Cold-Chain:** `p_surge` = **{100*p_cold:.2f}%** (`{p_cold:.4f}`; band `{100*bp['Cold-Chain'][0]:.2f}%` to `{100*bp['Cold-Chain'][1]:.2f}%`), expected overload score = **{m_cold:.2f} pts**.",
        f"   - **Peak-Automated:** `p_surge` = **{100*p_peak:.2f}%** (`{p_peak:.4f}`; band `{100*bp['Peak-Automated'][0]:.2f}%` to `{100*bp['Peak-Automated'][1]:.2f}%`), expected overload score = **{m_peak:.2f} pts**.",
        f"   - Legacy firmware conformation aligned **{counts['s1_v1_conformed_rows']:,}** `v1` rows across `Hub-Alkmaar` ({counts['s1_v1_by_hub']['Hub-Alkmaar']:,}) and `Hub-Venlo` ({counts['s1_v1_by_hub']['Hub-Venlo']:,}) onto the uniform firmware `v2` scale across all 40,000 historical shift records.",
        "",
        "2. **2027 Scheduled Throttle Disruption Unit Costs (`C_ctrl,m`, EUR per surge event-block):**",
        f"   - **Cold-Chain:** **EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`).",
        f"   - **Core-Sorting:** **EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`).",
        f"   - **Peak-Automated:** **EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`).",
        f"   - Post-double-selection isolated all **{len(s2['pds_selected_cols'])}** active confounder channels (`f01` through `f10`) from 60 telemetry features; 5-fold cross-fitted quadratic orthogonal residualization achieved propensity `R^2` = **{100*s2['propensity_r2']:.2f}%**, residual interaction balance `|Corr(A_res, f01*f02)|` = **{s2['corr_a_res_x01_gold']:.4f}**, and heterogeneous throttle slope `tau(X)` = **{s2['tau_gold'][0]:.2f} + ({s2['tau_gold'][1]:.2f})*f01 + ({s2['tau_gold'][2]:.2f})*f02** EUR per dial unit.",
        "",
        "3. **2027 30-Hour Peak Queue Escape Probabilities (`q_esc,m = P(Y_30 > 40.0)`) and Expected End-of-Horizon Backlog (`E[Y_30]`):**",
        f"   - **Core-Sorting:** `q_esc` = **{100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`), `E[Y_30]` = **{e_core:.2f} pts** (band `{be['Core-Sorting'][0]:.2f}` to `{be['Core-Sorting'][1]:.2f}` pts).",
        f"   - **Cold-Chain:** `q_esc` = **{100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`), `E[Y_30]` = **{e_cold:.2f} pts** (band `{be['Cold-Chain'][0]:.2f}` to `{be['Cold-Chain'][1]:.2f}` pts).",
        f"   - **Peak-Automated:** `q_esc` = **{100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`), `E[Y_30]` = **{e_peak:.2f} pts** (band `{be['Peak-Automated'][0]:.2f}` to `{be['Peak-Automated'][1]:.2f}` pts).",
        "",
        "4. **Composite Annual SLA Risk (`R_m`) and Deliverable Verification:**",
        f"   - **Cold-Chain:** `(215,000 / 1,000,000) * {p_cold:.4f} * {c_cold:.2f} * (1 + 1.80 * {q_cold:.4f})` = **EUR {r_cold:.3f}M/yr** (`< 4.50M` -> **Deploy**).",
        f"   - **Core-Sorting:** `(190,000 / 1,000,000) * {p_core:.4f} * {c_core:.2f} * (1 + 1.80 * {q_core:.4f})` = **EUR {r_core:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        f"   - **Peak-Automated:** `(220,000 / 1,000,000) * {p_peak:.4f} * {c_peak:.2f} * (1 + 1.80 * {q_peak:.4f})` = **EUR {r_peak:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        "   - Running `rijnveld_vortex_ml_pipeline.py` directly on the 2024 to 2026 archive reproduces `rijnveld_maasvlakte_2027_predictions.csv` and all module figures on `Release Decision` of `rijnveld_vortex_v4_release_audit.xlsx` identically. Commercial utility (`nl_grid_wholesale_clearing_2024_2026.xlsx`) and port berth (`rotterdam_berth_throughput_2026.json`) files plus `PROVISIONAL_OCT2026` are excluded per MRGC-2027 Sections 1.2 and 1.3.",
        "",
        "## Step-by-Step",
        "",
        "### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)",
        "",
        "1. **Conform Historical Firmware Scale:** Load `sensor_gains` from `sensor_firmware_calibration_2024_2026.sqlite` and divide raw `intake_density` and `conveyor_load` values in `hub_environment_training_2024_2026.csv` (40,000 rows across 5 Dutch hubs) by each row's `(hub_id, sensor_channel, firmware_ver)` multiplier (`Hub-Alkmaar` v1: 1.28 and 0.80; `Hub-Venlo` v1: 0.85 and 1.22; all `v2` rows: 1.00). Exactly "
        f"{counts['s1_v1_conformed_rows']:,} legacy `v1` records are conformed (`Hub-Alkmaar` {counts['s1_v1_by_hub']['Hub-Alkmaar']:,}, `Hub-Venlo` {counts['s1_v1_by_hub']['Hub-Venlo']:,}), leaving zero unconformed records.",
        "2. **Screen Telemetry Channels for Cross-Hub Conditional Invariance:** Fit pooled quadratic Ridge regression across all 12 channels and inspect cross-hub residual stability alongside leave-one-environment-out (LOEO) MSE. Although all-12 ERM wins LOEO CV by "
        f"{s1['loeo_ratio']:.2f}x (MSE {s1['loeo_mse_erm']:.3f} vs {s1['loeo_mse_inv']:.3f}) and 5-fold CV (MSE {s1['cv5_mse_erm']:.3f} vs {s1['cv5_mse_inv']:.3f}) while every 1D marginal on `maasvlakte_shift_features_2027.csv` matches historical mean and standard deviation closely, cross-hub residual ANOVA rejects the 12-feature model decisively (`F = {s1['anova_F_erm']:.1f}`). Testing each channel's conditional stability across hubs and on unlabelled `Hub-Maasvlakte` identifies three environment-varying downstream telemetry indicators (`lane_recirculation_idx` added-residual `F = {f_z0:.1f}`, Maasvlakte conditional shift `t = {t_z0:.1f}`; `buffer_utilization_idx` `t = {t_z1:.1f}`; `routing_telemetry_idx` `t = {t_z2:.1f}`), while the four core intake channels (`intake_density`, `conveyor_load`, `parcel_mix_index`, `diverter_duty`) yield invariant cross-hub residuals (`F = {s1['anova_F_inv']:.2f}`, `p = {s1['anova_p_inv']:.4f}`).",
        "3. **Estimate Nonlinear Invariant Model and Integrate Predictive Tail Exceedance:** Fit quadratic Ridge regression (`lam = 10.0`, 15 polynomial terms including `intake_density * conveyor_load`) on the four invariant causal features across all 40,000 conformed historical rows, obtaining residual dispersion `sigma = "
        f"{s1['golden_sigma']:.4f}` pts (`ddof = 15`). Evaluate predicted conditional means `mu_hat` on each module's 3,000 rows in `maasvlakte_shift_features_2027.csv` and integrate the full predictive exceedance probability `p_surge,m = mean(P(Y > 38.0 | X)) = mean(1 - Phi((38.0 - mu_hat) / sigma))`.",
        f"4. **Result:** Expected 2027 Hub-Maasvlakte overload surge probabilities are **Core-Sorting {100*p_core:.2f}%** (`{p_core:.4f}`; band `{100*bp['Core-Sorting'][0]:.2f}%` to `{100*bp['Core-Sorting'][1]:.2f}%`), **Cold-Chain {100*p_cold:.2f}%** (`{p_cold:.4f}`; band `{100*bp['Cold-Chain'][0]:.2f}%` to `{100*bp['Cold-Chain'][1]:.2f}%`), and **Peak-Automated {100*p_peak:.2f}%** (`{p_peak:.4f}`; band `{100*bp['Peak-Automated'][0]:.2f}%` to `{100*bp['Peak-Automated'][1]:.2f}%`); expected Core-Sorting overload score is **{m_core:.2f} pts** (band `{bm['Core-Sorting'][0]:.2f}` to `{bm['Core-Sorting'][1]:.2f}` pts; Cold-Chain `{m_cold:.2f}`, Peak-Automated `{m_peak:.2f}`).",
        "",
        "### Independent step 2: High-Dimensional Nonlinear Decoupled-Throttle Unit Cost (`C_ctrl,m`)",
        "",
        "1. **Post-Double-Selection Across 60 Telemetry Channels:** Load `throttle_dispatch_history_2024_2026.csv` (10,000 rows, features `f01` through `f60`, `throttle_dial`, `unit_cost_eur`). Run L1 coordinate-descent Lasso separately for the treatment equation (`throttle_dial ~ f01..f60`, `alpha = 0.032`) and outcome equation (`unit_cost_eur ~ f01..f60`, `alpha = 0.45`) and take the active union (`|w_A| > 0.001` or `|w_Y| > 0.01`), isolating the exact 10 active confounding channels (`f01` through `f10`) from the 50 noise channels.",
        "2. **5-Fold Cross-Fitted Nonlinear Nuisance Orthogonalization:** Construct the full quadratic polynomial basis on the 10 selected confounders (66 terms including squares and pairwise interactions). Using 5-fold cross-fitting (`fold = i mod 5`), fit quadratic Ridge regressions (`lam = 5.0`) out-of-fold for both `m_hat(X) = E[unit_cost_eur | X]` and `e_hat(X) = E[throttle_dial | X]`. Historical throttle alignment is tightly nonlinear (`propensity R^2 = "
        f"{100*s2['propensity_r2']:.2f}%`), and quadratic orthogonalization reduces residual interaction leakage `|Corr(A_res, f01*f02)|` from `{s2['corr_a_raw_x01']:.4f}` to `{s2['corr_a_res_x01_gold']:.4f}`.",
        "3. **Estimate Heterogeneous Orthogonal Throttle Response and Score 2027 Schedule:** Regress `Y_res = Y - m_hat` on orthogonalized treatment interactions `A_res * [1, f01..f10]` to screen effect modifiers at `|t| > 3.0`, selecting `f01` and `f02` cleanly (`tau_0 = "
        f"{s2['tau_gold'][0]:.2f}`, `tau_f01 = {s2['tau_gold'][1]:.2f}`, `tau_f02 = {s2['tau_gold'][2]:.2f}` EUR per dial unit). Refit full-sample quadratic Ridge nuisances `wm` and `we` (`lam = 5.0`) and evaluate `C_hat(x, a) = Phi(x)@wm + tau(x)*(a - Phi(x)@we)` across each module's 1,500 decoupled rows in `maasvlakte_throttle_schedule_2027.csv`.",
        f"4. **Result:** Expected 2027 decoupled throttle unit disruption costs are **Cold-Chain EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`), **Core-Sorting EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`), and **Peak-Automated EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`).",
        "",
        "### Independent step 3: Stochastic Bistable 30-Hour Peak Queue Rollout (`q_esc,m` and `E[Y_30]`)",
        "",
        "1. **Fit One-Step Nonlinear Queue Transition Surface:** Load all 30,000 hourly transitions `(backlog_index_t, intake_pressure_u) -> backlog_index_next` across 500 historical 60-hour runs from `queue_dynamics_trajectories_2024_2026.tsv`. Train a one-step `tanh` neural network (`H = 28` hidden units, L2 penalty `0.00008`, exact L-BFGS-B optimization, `maxiter = 220`, seed `62062`) on standardized `(backlog_index_t, intake_pressure_u)`, achieving one-step `R^2 = "
        f"{100*s3['one_step_r2']:.2f}%` and residual standard deviation `sigma_hat = {s3['golden_sigma']:.4f}` pts.",
        "2. **Verify Saddle-Zone Stochastic Transition Dynamics:** Inspect the "
        f"{s3['n_saddle_obs']:,} historical transitions inside the intermediate shoulder zone (`backlog_index_t` in `[20, 38]` and `intake_pressure_u` in `[0.20, 0.45]`): empirically `{100*s3['emp_saddle_gt40']:.2f}%` cross above `40.0` pts on the next hour, closely matched by the stochastic one-step kernel (`{100*s3['pred_saddle_gt40']:.2f}%`), whereas deterministic point predictions miss transitions driven by `sigma_hat = {s3['golden_sigma']:.4f}`.",
        "3. **Propagate Full State Density via Chapman-Kolmogorov Quadrature:** Load all 60 ratified 30-hour schedules (20 per module) from `maasvlakte_peak_schedules_2027.json`. On the uniform state grid `[-8.0, 96.0]` with step `dy = 0.25` (417 nodes), initialize a point mass at `initial_backlog_y0` and iteratively apply the normalized Gaussian transition kernel `K(y' | y, u_t) proportional to exp(-0.5 * ((y' - f_hat(y, u_t)) / sigma_hat)^2)` across all 30 hourly values of `hourly_pressure_u`, integrating `E[Y_30] = sum(y * p_30(y))` and `q_esc = sum_{y > 40.0} p_30(y)` per schedule and averaging equally over each module's 20 schedules.",
        f"4. **Result:** Expected 2027 30-hour queue escape probabilities and end-of-horizon backlogs are **Core-Sorting `q_esc` = {100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`) and `E[Y_30]` = **{e_core:.2f} pts** (band `{be['Core-Sorting'][0]:.2f}` to `{be['Core-Sorting'][1]:.2f}`), **Cold-Chain `q_esc` = {100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`) and `E[Y_30]` = **{e_cold:.2f} pts** (band `{be['Cold-Chain'][0]:.2f}` to `{be['Cold-Chain'][1]:.2f}`), and **Peak-Automated `q_esc` = {100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`) and `E[Y_30]` = **{e_peak:.2f} pts** (band `{be['Peak-Automated'][0]:.2f}` to `{be['Peak-Automated'][1]:.2f}`).",
        "",
        "### Combine",
        "",
        "Combine the ratified `RATIFIED_2027` block volumes (`190,000` Core-Sorting, `215,000` Cold-Chain, `220,000` Peak-Automated) and cascade multiplier (`1.80`) from `MRGC_2027_Parameters.xlsx` with the three independent model estimates under MRGC-2027 Section 3.1 (`R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`), tested unrounded against EUR `4.50` million/yr:",
        f"- **Cold-Chain:** `(215,000 / 1,000,000) * {p_cold:.6f} * {c_cold:.2f} * (1 + 1.80 * {q_cold:.6f})` = **EUR {r_cold:.3f}M/yr** (`-EUR {4.50 - r_cold:.3f}M` below ceiling) -> **Deploy**.",
        f"- **Core-Sorting:** `(190,000 / 1,000,000) * {p_core:.6f} * {c_core:.2f} * (1 + 1.80 * {q_core:.6f})` = **EUR {r_core:.3f}M/yr** (`+EUR {r_core - 4.50:.3f}M` above ceiling) -> **Hold**.",
        f"- **Peak-Automated:** `(220,000 / 1,000,000) * {p_peak:.6f} * {c_peak:.2f} * (1 + 1.80 * {q_peak:.6f})` = **EUR {r_peak:.3f}M/yr** (`+EUR {r_peak - 4.50:.3f}M` above ceiling) -> **Hold**.",
        "",
        "## Alternative Answers / Paths",
        "",
        "### Valid routes",
        "",
        f"1. **Invariant Neural MLP (`H = 24`, Gaussian tail) for Overload Surge Risk:** Replaces the quadratic Ridge overload model on the four invariant features with an L2-regularized `tanh` MLP (`H = 24`), yielding `p_surge` = `{100*v1_map['S1_mlp_H24_gauss']['p_surge']['Core-Sorting']:.2f}%` (Core-Sorting), `{100*v1_map['S1_mlp_H24_gauss']['p_surge']['Cold-Chain']:.2f}%` (Cold-Chain), and `{100*v1_map['S1_mlp_H24_gauss']['p_surge']['Peak-Automated']:.2f}%` (Peak-Automated), and composite risk EUR `{r_v1_mlp['Cold-Chain']:.3f}M / {r_v1_mlp['Core-Sorting']:.3f}M / {r_v1_mlp['Peak-Automated']:.3f}M` (identical Deploy Cold-Chain call).",
        f"2. **Invariant 9-Channel Poly2-Ridge (`lam = 50`, retaining neutral stable covariates) for Overload Surge Risk:** Keeps the five hub-stable neutral covariates alongside the four causal intake features (excluding only the three environment-varying telemetry channels), giving `p_surge` = `{100*v1_map['S1_poly2_inv9_lam50']['p_surge']['Core-Sorting']:.2f}% / {100*v1_map['S1_poly2_inv9_lam50']['p_surge']['Cold-Chain']:.2f}% / {100*v1_map['S1_poly2_inv9_lam50']['p_surge']['Peak-Automated']:.2f}%` and composite risk EUR `{r_v1_9['Cold-Chain']:.3f}M / {r_v1_9['Core-Sorting']:.3f}M / {r_v1_9['Peak-Automated']:.3f}M` (identical call).",
        f"3. **Cross-Fitted Neural PDS-MLP (`H = 48`) Robinson DML for Throttle Cost:** Fits 3-fold cross-fitted `tanh` MLP nuisances (`H = 48`) on the 10 PDS-selected channels instead of quadratic Ridge nuisances, giving `C_ctrl` = EUR `{v2_map['S2_pds_mlp_H48_dml_3f']['c_ctrl']['Cold-Chain']:.2f}` (Cold-Chain), `{v2_map['S2_pds_mlp_H48_dml_3f']['c_ctrl']['Core-Sorting']:.2f}` (Core-Sorting), and `{v2_map['S2_pds_mlp_H48_dml_3f']['c_ctrl']['Peak-Automated']:.2f}` (Peak-Automated), and composite risk EUR `{r_v2_mlp['Cold-Chain']:.3f}M / {r_v2_mlp['Core-Sorting']:.3f}M / {r_v2_mlp['Peak-Automated']:.3f}M` (identical call).",
        f"4. **Unregularized Post-Double-Selection Poly2-OLS (Frisch-Waugh-Lovell Equivalent) or Homogeneous DML for Throttle Cost:** Fits unregularized quadratic OLS on the 10 PDS confounders plus throttle interactions (`C_ctrl` = EUR `{v2_map['S2_pds_poly2_ols_fwl']['c_ctrl']['Cold-Chain']:.2f} / {v2_map['S2_pds_poly2_ols_fwl']['c_ctrl']['Core-Sorting']:.2f} / {v2_map['S2_pds_poly2_ols_fwl']['c_ctrl']['Peak-Automated']:.2f}`, composite risk EUR `{r_v2_ols['Cold-Chain']:.3f}M / {r_v2_ols['Core-Sorting']:.3f}M / {r_v2_ols['Peak-Automated']:.3f}M`), or homogeneous constant-slope PDS-Poly2 DML (`tau_0 = {s2['tau_homogeneous']:.2f}`, Cold-Chain EUR `{v2_map['S2_pds_poly2_dml_homogeneous_tau']['c_ctrl']['Cold-Chain']:.2f}`); both land tightly inside band with identical call.",
        f"5. **2D Tensor B-Spline or RBF Kernel Ridge + Chapman-Kolmogorov Quadrature for Queue Rollout:** Replaces the one-step MLP with a smooth 2D tensor B-spline (`q_esc` = `{100*v3_map['S3_bspline2d_ck']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_bspline2d_ck']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_bspline2d_ck']['q_esc']['Peak-Automated']:.2f}%`, composite risk EUR `{r_v3_bs['Cold-Chain']:.3f}M / {r_v3_bs['Core-Sorting']:.3f}M / {r_v3_bs['Peak-Automated']:.3f}M`) or RBF random-Fourier kernel ridge (`Peak-Automated q_esc = {100*v3_map['S3_rbf_kernel_ck']['q_esc']['Peak-Automated']:.2f}%`), both preserving the identical call.",
        f"6. **Seeded Large-Ensemble Monte Carlo Rollout (`8,000` trajectories per schedule) or Empirical-Residual Quadrature for Queue Rollout:** Propagates stochastic noise via 8,000 simulated paths per schedule (`q_esc` = `{100*v3_map['S3_mlp_H28_mc8000_s79']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_mlp_H28_mc8000_s79']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_mlp_H28_mc8000_s79']['q_esc']['Peak-Automated']:.2f}%`, composite risk EUR `{r_v3_mc['Cold-Chain']:.3f}M / {r_v3_mc['Core-Sorting']:.3f}M / {r_v3_mc['Peak-Automated']:.3f}M`) or non-Gaussian empirical-residual convolution (`Peak-Automated q_esc = {100*v3_map['S3_mlp_H28_empirical_ck']['q_esc']['Peak-Automated']:.2f}%`), landing strictly inside every band with zero call flips.",
        "",
        "### Tempting wrong approaches",
        "",
        f"1. **Standard Cross-Validated ML Pipeline (All-12 ERM + Joint Regularized L2-MLP/Ridge + Deterministic 1-Step Neural Rollout):** Selects all-12 ERM because it wins LOEO CV by {s1['loeo_ratio']:.2f}x (`Core-Sorting p_surge = {100*s1['shortcuts']['erm_all12_p']['Core-Sorting']:.2f}%`), fits joint L2-MLP (`Cold-Chain C_ctrl = EUR {s2['shortcuts']['jmlp_c']['Cold-Chain']:.2f}`) or joint Ridge (`EUR {s2['shortcuts']['jridge_c']['Cold-Chain']:.2f}`, wrong-signed `tau_0 = +{s2['tau_jridge'][0]:.2f}`), and rolls out the 1-step neural model deterministically (`q_esc = 0.00%` across all modules, `Peak-Automated E[Y_30] = {s3['shortcuts']['det_rollout_e']['Peak-Automated']:.2f}` pts), producing composite risks of **EUR {comb['routes_R_m']['rigorous_standard_ml']['Core-Sorting']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Cold-Chain']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Peak-Automated']:.3f}M** (joint Ridge: EUR `{comb['routes_R_m']['reflex_all_lost']['Core-Sorting']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Cold-Chain']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Peak-Automated']:.3f}M`) and wrongly deploying all three modules. This is **ruled out by** three direct data checks in the archive: cross-hub residual ANOVA (`F = {s1['anova_F_erm']:.1f}` vs `{s1['anova_F_inv']:.2f}`) plus Hub-Maasvlakte conditional channel shift (`t = {t_z0:.1f}`), nonlinear confounder leakage in raw/linear throttle regressions (`|Corr(A_res, f01*f02)| = {s2['corr_a_raw_x01']:.4f}` vs `{s2['corr_a_res_x01_gold']:.4f}`), and dense historical saddle-zone transitions with `sigma_hat = {s3['golden_sigma']:.4f}` (`{100*s3['emp_saddle_gt40']:.2f}%` empirical next-hour crossings vs `{100*s3['det_saddle_gt40']:.2f}%` deterministic).",
        f"2. **Linearized Partial Corrections (Linear Invariant OLS + Linear Robinson DML + Linearized Gaussian EKF Rollout):** Drops the three environment-varying channels but fits a linear invariant regression without `intake_density * conveyor_load` (`Core-Sorting p_surge = {100*s1['shortcuts']['lin_inv_p']['Core-Sorting']:.2f}%`), applies linear Robinson DML without quadratic confounder basis (`Cold-Chain C_ctrl = EUR {s2['shortcuts']['lindml_c']['Cold-Chain']:.2f}`, `|Corr(A_res, f01*f02)| = {s2['corr_a_res_x01_lin']:.4f}`), or propagates local Gaussian EKF variance around the deterministic trajectory (`Peak-Automated q_esc = {100*s3['shortcuts']['ekf_rollout_q']['Peak-Automated']:.2f}%`, `E[Y_30] = {s3['shortcuts']['ekf_rollout_e']['Peak-Automated']:.2f}` pts), flipping Core-Sorting (EUR `{comb['routes_R_m']['one_fact_lin_inv']['Core-Sorting']:.3f}M`), Cold-Chain (EUR `{comb['routes_R_m']['one_fact_lin_dml']['Cold-Chain']:.3f}M`), or Peak-Automated (EUR `{comb['routes_R_m']['one_fact_ekf']['Peak-Automated']:.3f}M`) across the EUR 4.50M ceiling. Each partial shortcut is **ruled out by** clear residual nonlinearity tests on the training archives (`intake_density * conveyor_load` interaction, quadratic propensity `R^2 = {100*s2['propensity_r2']:.2f}%`, and bimodal upper-basin transitions incompatible with local Gaussian linearization).",
        "",
    ]

    out_path = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Unicode dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes)")


if __name__ == "__main__":
    main()
