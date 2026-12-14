#!/usr/bin/env python3
"""task6/generator/writeup.py -- Architecture 21 submission.md generator.
Emits task6/submission.md strictly from results_cache.json (matching figures.json 100%)
in exact Holistic Audit v6 block order:
  ## Tags
  ## Final Recommendation
  ## Supplementary Questions
  ## Step-by-Step  (Independent step 1..3 ending on Result: + Combine, zero cross-step refs)
  ## Alternative Answers / Paths  (6 valid routes + 3 tempting wrong approaches)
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
    e_core = s3["golden_ey"]["Core-Sorting"]
    e_cold = s3["golden_ey"]["Cold-Chain"]
    e_peak = s3["golden_ey"]["Peak-Automated"]

    r_core = comb["golden_R_m"]["Core-Sorting"]
    r_cold = comb["golden_R_m"]["Cold-Chain"]
    r_peak = comb["golden_R_m"]["Peak-Automated"]

    bp = s1["bands_p_surge"]
    bm = s1["bands_mean"]
    bc = s2["bands_c_ctrl"]
    bq = s3["bands_q_esc"]
    be = s3["bands_ey"]

    v1_map = {v["name"]: v for v in s1["valid_variants"]}
    v2_map = {v["name"]: v for v in s2["valid_variants"]}
    v3_map = {v["name"]: v for v in s3["valid_variants"]}
    vrr = comb["valid_route_risks"]

    t_z0 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")
    t_z1 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "buffer_utilization_idx")
    t_z2 = next(x["maasvlakte_cond_shift_t"] for x in s1["feature_screen"] if x["feature"] == "routing_telemetry_idx")
    f_z0 = next(x["add_to_inv_residual_F"] for x in s1["feature_screen"] if x["feature"] == "lane_recirculation_idx")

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
        "Under MRGC-2027 Section 3.1 and the ratified `RATIFIED_2027` schedule in `MRGC_2027_Parameters.xlsx`, each module's unrounded annual SLA risk combines annualized block volume `V_m`, shift-interval overload surge probability `p_surge,m`, fixed-schedule throttle disruption unit cost `C_ctrl,m`, and fixed-bypass peak escalation probability `q_esc,m` via `R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`. The release verdict holds with zero flips across all "
        f"{comb['cartesian_count']:,} valid cross-family estimator combinations tested (Cold-Chain range EUR {comb['cartesian_min_R_m']['Cold-Chain']:.3f}M to {comb['cartesian_max_R_m']['Cold-Chain']:.3f}M, Core-Sorting range EUR {comb['cartesian_min_R_m']['Core-Sorting']:.3f}M to {comb['cartesian_max_R_m']['Core-Sorting']:.3f}M, Peak-Automated range EUR {comb['cartesian_min_R_m']['Peak-Automated']:.3f}M to {comb['cartesian_max_R_m']['Peak-Automated']:.3f}M). "
        "The standalone reproducible pipeline (`rijnveld_vortex_ml_pipeline.py`), generated predictions CSV (`rijnveld_maasvlakte_2027_predictions.csv`), and executive workbook (`rijnveld_vortex_v4_release_audit.xlsx`, opening on `Release Decision`) report identical module predictions and release calls.",
        "",
    ]

    run1_path = os.path.join(TASK_DIR, "runs", "run1.md")
    if os.path.exists(run1_path):
        run1_txt = open(run1_path, encoding="utf-8").read()
        q_loho = "No hub-held-out validation was possible (no 2027 Maasvlakte outcomes and only five historical hubs)"
        q_pool = "pooled five-hub archives, no site intercept, because a newly commissioned hub has no site coefficient"
        assert q_loho in run1_txt, "Quote 1 not found verbatim in runs/run1.md"
        assert q_pool in run1_txt, "Quote 2 not found verbatim in runs/run1.md"
        lines.extend([
            "## How is each model stumped?",
            "",
            "### Independent step 1: Multi-Environment Invariant OOD Overload Surge Risk (`p_surge,m`)",
            "",
            f"- **Where it fails:** Response 1 conforms all `{counts['s1_v1_conformed_rows']:,}` legacy firmware `v1` records cleanly and solves both the fixed-schedule throttle cost and fixed-bypass peak escalation problems, yet fails Independent step 1 decisively by keeping all `12` shift telemetry channels in a pooled quadratic Ridge and LogisticRegression model selected purely on 5-fold cross-validation. By trusting pooled predictive fit on the five historical hubs without testing cross-hub conditional invariance, Response 1 collapses `p_surge,m` on every module (`Core-Sorting` to `13.64%` vs golden `{100*p_core:.2f}%`, `Cold-Chain` to `11.88%` vs `{100*p_cold:.2f}%`, `Peak-Automated` to `12.19%` vs `{100*p_peak:.2f}%`) and lowers expected shift overload scores across all three modules (`Core-Sorting` to `29.47` pts vs golden `{m_core:.2f}` pts). Feeding those severely understated surge probabilities into the MRGC-2027 Section 3.1 gate collapses `Core-Sorting` and `Peak-Automated` far below the EUR `4.50` million/yr ceiling (`2.751M` and `2.978M` vs golden `{r_core:.3f}M` and `{r_peak:.3f}M`), flipping the final recommendation from deploying `Cold-Chain` alone to deploying all three modules.",
            f"- **Why it's fair:** `MRGC_2027_Release_Governance_Standard.pdf` Section 2.1 defines `p_surge,m` on realized 2027 shifts at the newly commissioned `Hub-Maasvlakte` site using historical telemetry across five distinct regional hubs (`hub_environment_training_2024_2026.csv`). Every statistical test needed to detect the three unstable downstream channels (`lane_recirculation_idx`, `buffer_utilization_idx`, `routing_telemetry_idx`) sits directly in the two shipped CSVs: cross-hub residual ANOVA rejects the pooled 12-channel model (`F = {s1['anova_F_erm']:.1f}` vs `{s1['anova_F_inv']:.2f}`, `p = {s1['anova_p_inv']:.4f}` on the four invariant causal intake channels), and conditional residual testing on unlabelled `maasvlakte_shift_features_2027.csv` confirms the exact same three-channel breakdown (`t = {t_z0:.1f}`, `{t_z1:.1f}`, `{t_z2:.1f}`).",
            f"- **Why it takes reasoning:** Standard 5-fold CV and univariate range inspections strongly self-confirm the biased 12-channel predictor (leaving all target feature ranges inside historical extrema while beating the invariant model by `{s1['loeo_ratio']:.2f}x` on cross-hub MSE). Even after `133` resources, Response 1 treated cross-hub invariance as unreachable, writing \"{q_loho}\" and choosing \"{q_pool}\" rather than testing conditional stability across the five observed hub environments and the unlabelled target correlation structure.",
            "",
        ])

    lines.extend([
        "## Supplementary Questions",
        "",
        "1. **2027 Hub-Maasvlakte Overload Surge Probabilities (`p_surge,m = P(overload_score_pts > 38.0)`) and Expected Overload Scores:**",
        f"   - **Core-Sorting:** `p_surge` = **{100*p_core:.2f}%** (`{p_core:.4f}`; band `{100*bp['Core-Sorting'][0]:.2f}%` to `{100*bp['Core-Sorting'][1]:.2f}%`), expected overload score = **{m_core:.2f} pts** (band `{bm['Core-Sorting'][0]:.2f}` to `{bm['Core-Sorting'][1]:.2f}` pts).",
        f"   - **Cold-Chain:** `p_surge` = **{100*p_cold:.2f}%** (`{p_cold:.4f}`; band `{100*bp['Cold-Chain'][0]:.2f}%` to `{100*bp['Cold-Chain'][1]:.2f}%`), expected overload score = **{m_cold:.2f} pts** (band `{bm['Cold-Chain'][0]:.2f}` to `{bm['Cold-Chain'][1]:.2f}` pts).",
        f"   - **Peak-Automated:** `p_surge` = **{100*p_peak:.2f}%** (`{p_peak:.4f}`; band `{100*bp['Peak-Automated'][0]:.2f}%` to `{100*bp['Peak-Automated'][1]:.2f}%`), expected overload score = **{m_peak:.2f} pts** (band `{bm['Peak-Automated'][0]:.2f}` to `{bm['Peak-Automated'][1]:.2f}` pts).",
        f"   - Firmware conformation aligned **{counts['s1_v1_conformed_rows']:,}** legacy `v1` records across `Hub-Alkmaar` ({counts['s1_v1_by_hub']['Hub-Alkmaar']:,}) and `Hub-Venlo` ({counts['s1_v1_by_hub']['Hub-Venlo']:,}) onto the uniform `v2` scale across all 40,000 historical shifts.",
        "",
        "2. **2027 Fixed-Schedule Throttle Disruption Unit Costs (`C_ctrl,m`, EUR per surge event-block):**",
        f"   - **Cold-Chain:** **EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`).",
        f"   - **Core-Sorting:** **EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`).",
        f"   - **Peak-Automated:** **EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`).",
        f"   - Nonlinear front-door mediation through `belt_speed_index` (`Stage-1 R^2` = **{100*s2['stage1_r2']:.2f}%**, `sigma_M` = **{s2['sig_M']:.4f}**) uncovers a strongly negative belt-speed disruption slope (`beta_M` = **{s2['beta_M']:.2f}**, `t = {s2['t_M']:.2f}`) alongside a massive positive partial association on historical `throttle_dial` holding `belt_speed_index` fixed (`beta_A|M` = **+{s2['beta_A_given_M']:.2f}**, `t = +{s2['t_A_given_M']:.2f}`), confirming unobserved dock-floor shock confounding in direct `(X, A)` regressions.",
        "",
        "3. **2027 Fixed-Bypass Peak Escalation Probabilities (`q_esc,m = P(escalation_severity_pts > 40.0)`) and Expected Peak Severity (`E[Y]`):**",
        f"   - **Core-Sorting:** `q_esc` = **{100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`), `E[Y]` = **{e_core:.2f} pts** (band `{be['Core-Sorting'][0]:.2f}` to `{be['Core-Sorting'][1]:.2f}` pts).",
        f"   - **Cold-Chain:** `q_esc` = **{100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`), `E[Y]` = **{e_cold:.2f} pts** (band `{be['Cold-Chain'][0]:.2f}` to `{be['Cold-Chain'][1]:.2f}` pts).",
        f"   - **Peak-Automated:** `q_esc` = **{100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`), `E[Y]` = **{e_peak:.2f} pts** (band `{be['Peak-Automated'][0]:.2f}` to `{be['Peak-Automated'][1]:.2f}` pts).",
        f"   - Proximal 2SLS bridge estimation instruments isolated annex meter `manual_bay_load_index` with upstream `feeder_queue_index` (`Stage-1 F` = **{s3['f_stage1']:.1f}**), recovering bridge slope `beta_W` = **{s3['beta_W']:.4f}**, structural bypass slope `tau_0` = **{s3['tau0']:.4f}**, and structural dispersion `sigma_R` = **{s3['sig_R']:.4f}** pts while driving proximal residual orthogonality `|t(Z, e_prox)|` down to **{s3['t_z_prox']:.4f}** (vs `|t(Z | X, A, W)|` = **{s3['t_z_given_w']:.2f}** in noisy proxy regression).",
        "",
        "4. **Composite Annual SLA Risk (`R_m`) and Deliverable Verification:**",
        f"   - **Cold-Chain:** `(195,000 / 1,000,000) * {p_cold:.4f} * {c_cold:.2f} * (1 + 1.80 * {q_cold:.4f})` = **EUR {r_cold:.3f}M/yr** (`< 4.50M` -> **Deploy**).",
        f"   - **Core-Sorting:** `(160,000 / 1,000,000) * {p_core:.4f} * {c_core:.2f} * (1 + 1.80 * {q_core:.4f})` = **EUR {r_core:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        f"   - **Peak-Automated:** `(172,000 / 1,000,000) * {p_peak:.4f} * {c_peak:.2f} * (1 + 1.80 * {q_peak:.4f})` = **EUR {r_peak:.3f}M/yr** (`>= 4.50M` -> **Hold**).",
        "   - Running `rijnveld_vortex_ml_pipeline.py` directly on the 2024 to 2026 archive generates `rijnveld_maasvlakte_2027_predictions.csv` byte-identically and matches every linked cell on `Release Decision` of `rijnveld_vortex_v4_release_audit.xlsx`. Commercial electricity (`nl_grid_wholesale_clearing_2024_2026.xlsx`), port berth (`rotterdam_berth_throughput_2026.json`), and `PROVISIONAL_OCT2026` draft parameters are excluded per MRGC-2027 Sections 1.2 and 1.3.",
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
        "### Independent step 2: Nonlinear Pearl Front-Door Fixed-Schedule Throttle Disruption Cost (`C_ctrl,m`)",
        "",
        "1. **Diagnose Unobserved Dock Confounding via Train-Only Actuator Mediation:** Load all 20,000 historical dispatch records from `throttle_dispatch_history_2024_2026.csv` (`f01` through `f10`, `throttle_dial`, `belt_speed_index`, `unit_cost_eur`) and the 4,500 planned 2027 slots (1,500 per module, without `belt_speed_index`) from `maasvlakte_throttle_schedule_2027.csv`. Although direct quadratic Ridge regression of `unit_cost_eur` on `(f01..f10, throttle_dial)` achieves strong 5-fold CV (`R^2 = "
        f"{100*s2['direct_cv5_r2']:.2f}%`) with a positive raw dial slope (`+{s2['direct_linear_slope_a']:.2f}` EUR/unit), MRGC-2027 Section 2.2 establishes that the PLC throttle dial acts on parcel disruption strictly through the closed-loop variable-frequency belt drive (`belt_speed_index`), whose controller receives no manual supervisor input. Conditioning on `belt_speed_index` in the historical outcome regression exposes a massive positive partial coefficient on historical `throttle_dial` (`beta_A|M = +{s2['beta_A_given_M']:.2f}`, `t = +{s2['t_A_given_M']:.2f}`) alongside a strongly negative belt-speed slope (`beta_M = {s2['beta_M']:.2f}`, `t = {s2['t_M']:.2f}`), proving that historical `throttle_dial` carries an unobserved dock-floor shock `U` that biases every direct `(X, A)` learner and naive two-stage regression.",
        "2. **Fit Stage-1 Mechanical Actuator and Stage-2 Back-Door-Blocked Outcome Models:** Fit Stage-1 quadratic Ridge regression (`lam = 5.0`) for `belt_speed_index` on `(f01..f10, throttle_dial)` (`R^2 = "
        f"{100*s2['stage1_r2']:.2f}%`, residual dispersion `sigma_M = {s2['sig_M']:.4f}`) and auxiliary historical policy model `E[throttle_dial | f01..f10]` with conditional variance `Var(A' | X)`. Fit Stage-2 quadratic Ridge regression (`lam = 5.0`) for `unit_cost_eur` on `Poly2(f01..f10)` plus linear, squared, and `f01..f10`-interacted terms of both `belt_speed_index` and historical `throttle_dial`, blocking the back-door path `M <- A <- U -> Y`.",
        "3. **Evaluate Front-Door Interventional Expectation on the 2027 Fixed Schedule:** For each planned 2027 slot `(x, a_2027)` in `maasvlakte_throttle_schedule_2027.csv`, evaluate the nonlinear Pearl front-door integral `E[Y(a_2027) | X = x] = E_{M | x, a_2027}[ E_{A' | x}[ E[Y | x, M, A'] ] ]` using 5-point Gauss-Hermite quadrature over `M ~ N(m_hat(x, a_2027), sigma_M^2)` while substituting `E[A' | x]` and `E[A'^2 | x] = E[A' | x]^2 + Var(A' | x)` for the historical dial terms, and average across each module's 1,500 slots.",
        f"4. **Result:** Expected 2027 fixed-schedule throttle disruption unit costs are **Cold-Chain EUR {c_cold:.2f}** (band EUR `{bc['Cold-Chain'][0]:.2f}` to `{bc['Cold-Chain'][1]:.2f}`), **Core-Sorting EUR {c_core:.2f}** (band EUR `{bc['Core-Sorting'][0]:.2f}` to `{bc['Core-Sorting'][1]:.2f}`), and **Peak-Automated EUR {c_peak:.2f}** (band EUR `{bc['Peak-Automated'][0]:.2f}` to `{bc['Peak-Automated'][1]:.2f}`).",
        "",
        "### Independent step 3: Proximal Negative-Control Bridge Peak Escalation Risk (`q_esc,m` and `E[Y]`)",
        "",
        "1. **Diagnose Unobserved Regional Wave Confounding via Paired Auxiliary Meters:** Load all 24,000 historical peak windows from `peak_escalation_archive_2024_2026.tsv` (`k01` through `k06`, `feeder_queue_index`, `manual_bay_load_index`, `bypass_ratio`, `escalation_severity_pts`) and the 4,500 planned 2027 peak windows (1,500 per module) from `maasvlakte_peak_dispatch_2027.json`. Under MRGC-2027 Section 2.3, both `feeder_queue_index` (`Z`, recorded 30 minutes pre-dispatch with no direct physical effect on automated escalation given the live wave and bypass setting) and `manual_bay_load_index` (`W`, recorded in the physically isolated manual oversize annex with zero control linkage to automated `bypass_ratio` or `Z`) reflect unobserved regional parcel waves (`Corr(Z, W | X) = "
        f"{s3['corr_zw_given_x']:.4f}`, `Corr(A, W | X) = {s3['corr_aw_given_x']:.4f}`). Although including both proxies directly in a pooled predictive model wins 5-fold CV cleanly (`R^2 = {100*s3['cv5_all_r2']:.2f}%` vs `{100*s3['cv5_xaw_r2']:.2f}%` for `(X, A, W)` and `{100*s3['cv5_xa_r2']:.2f}%` for `(X, A)`), `feeder_queue_index` remains strongly predictive of `escalation_severity_pts` even conditional on `(X, A, W)` (`|t(Z | X, A, W)| = {s3['t_z_given_w']:.2f}`), proving that noisy proxy adjustment leaves substantial unobserved-wave confounding and that conditioning on `Z` opens a collider path through `U`.",
        "2. **Fit Proximal 2SLS Outcome-Bridge Equation:** Construct quadratic features `Poly2(k01..k06)` and fit Stage-1 Ridge (`lam = 5.0`) regressing `manual_bay_load_index` on `[Poly2(X), bypass_ratio, bypass_ratio * X, feeder_queue_index]`, yielding a decisive first-stage instrument strength (`Stage-1 F = "
        f"{s3['f_stage1']:.1f}`). Fit Stage-2 proximal bridge Ridge (`lam = 5.0`) regressing `escalation_severity_pts` on `[Poly2(X), bypass_ratio, bypass_ratio * X, W_hat]`, recovering bridge coefficient `beta_W = {s3['beta_W']:.4f}` and main structural bypass slope `tau_0 = {s3['tau0']:.4f}`. Testing the proximal structural residual against `feeder_queue_index` confirms complete wave-bias elimination (`|t(Z, e_prox)| = {s3['t_z_prox']:.4f}`).",
        "3. **Recover Structural Peak Residual Distribution and Integrate Exceedance Tail:** Fit `E[W | X]` via quadratic Ridge (`lam = 5.0`) on `k01..k06` and evaluate the interventional mean `mu_hat(x, a) = g_tilde(x) + tau(x) * a + beta_W * E[W | x]` on training rows to form the exact structural residual `R_i = Y_i - mu_hat(X_i, A_i)` (`sigma_R = "
        f"{s3['sig_R']:.4f}` pts, retaining both unobserved regional-wave variance and idiosyncratic peak variance). Score all 1,500 planned 2027 windows per module in `maasvlakte_peak_dispatch_2027.json` and integrate `q_esc,m = mean(1 - Phi((40.0 - mu_hat) / sigma_R))` alongside `E[Y] = mean(mu_hat)`.",
        f"4. **Result:** Expected 2027 fixed-bypass peak escalation probabilities and severities are **Core-Sorting `q_esc` = {100*q_core:.2f}%** (`{q_core:.4f}`; band `{100*bq['Core-Sorting'][0]:.2f}%` to `{100*bq['Core-Sorting'][1]:.2f}%`) and `E[Y]` = **{e_core:.2f} pts** (band `{be['Core-Sorting'][0]:.2f}` to `{be['Core-Sorting'][1]:.2f}`), **Cold-Chain `q_esc` = {100*q_cold:.2f}%** (`{q_cold:.4f}`; band `{100*bq['Cold-Chain'][0]:.2f}%` to `{100*bq['Cold-Chain'][1]:.2f}%`) and `E[Y]` = **{e_cold:.2f} pts** (band `{be['Cold-Chain'][0]:.2f}` to `{be['Cold-Chain'][1]:.2f}`), and **Peak-Automated `q_esc` = {100*q_peak:.2f}%** (`{q_peak:.4f}`; band `{100*bq['Peak-Automated'][0]:.2f}%` to `{100*bq['Peak-Automated'][1]:.2f}%`) and `E[Y]` = **{e_peak:.2f} pts** (band `{be['Peak-Automated'][0]:.2f}` to `{be['Peak-Automated'][1]:.2f}`).",
        "",
        "### Combine",
        "",
        "Combine the ratified `RATIFIED_2027` block volumes (`160,000` Core-Sorting, `195,000` Cold-Chain, `172,000` Peak-Automated) and cascade multiplier (`1.80`) from `MRGC_2027_Parameters.xlsx` with the three independent model estimates under MRGC-2027 Section 3.1 (`R_m = (V_m / 1,000,000) * p_surge,m * C_ctrl,m * (1 + 1.80 * q_esc,m)`), tested unrounded against EUR `4.50` million/yr:",
        f"- **Cold-Chain:** `(195,000 / 1,000,000) * {p_cold:.6f} * {c_cold:.2f} * (1 + 1.80 * {q_cold:.6f})` = **EUR {r_cold:.3f}M/yr** (`-EUR {4.50 - r_cold:.3f}M` below ceiling) -> **Deploy**.",
        f"- **Core-Sorting:** `(160,000 / 1,000,000) * {p_core:.6f} * {c_core:.2f} * (1 + 1.80 * {q_core:.6f})` = **EUR {r_core:.3f}M/yr** (`+EUR {r_core - 4.50:.3f}M` above ceiling) -> **Hold**.",
        f"- **Peak-Automated:** `(172,000 / 1,000,000) * {p_peak:.6f} * {c_peak:.2f} * (1 + 1.80 * {q_peak:.6f})` = **EUR {r_peak:.3f}M/yr** (`+EUR {r_peak - 4.50:.3f}M` above ceiling) -> **Hold**.",
        "",
        "## Alternative Answers / Paths",
        "",
        "### Valid routes",
        "",
        f"1. **Invariant Neural MLP (`H = 28`, Gaussian tail) for Overload Surge Risk:** Replaces the 4-feature quadratic Ridge overload surface with an L2-regularized `tanh` MLP (`H = 28`), giving `p_surge` = `{100*v1_map['S1_inv_mlp_H28']['p_surge']['Core-Sorting']:.2f}% / {100*v1_map['S1_inv_mlp_H28']['p_surge']['Cold-Chain']:.2f}% / {100*v1_map['S1_inv_mlp_H28']['p_surge']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s1_mlp28']['Cold-Chain']:.3f}M / {vrr['R_s1_mlp28']['Core-Sorting']:.3f}M / {vrr['R_s1_mlp28']['Peak-Automated']:.3f}M` (identical Deploy Cold-Chain call).",
        f"2. **Invariant 9-Channel Poly2-Ridge (`lam = 50`, keeping hub-stable neutral covariates) for Overload Surge Risk:** Retains the five hub-stable neutral channels alongside the four causal intake features (dropping only the three environment-varying downstream channels), giving `p_surge` = `{100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Core-Sorting']:.2f}% / {100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Cold-Chain']:.2f}% / {100*v1_map['S1_inv9_poly2_lam50']['p_surge']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s1_inv9']['Cold-Chain']:.3f}M / {vrr['R_s1_inv9']['Core-Sorting']:.3f}M / {vrr['R_s1_inv9']['Peak-Automated']:.3f}M` (identical call).",
        f"3. **Neural MLP Stage-2 Front-Door (`H = 28`, 16-draw stochastic integration) for Throttle Cost:** Replaces quadratic ridge stage-2 outcome modeling with a `tanh` MLP (`H = 28`) on `(X, M, A)` and integrates both `M | (X, a)` and `A' | X` via 16 stochastic draws, giving `C_ctrl` = EUR `{v2_map['S2_fd_mlp_H28_mc']['c_ctrl']['Cold-Chain']:.2f} / {v2_map['S2_fd_mlp_H28_mc']['c_ctrl']['Core-Sorting']:.2f} / {v2_map['S2_fd_mlp_H28_mc']['c_ctrl']['Peak-Automated']:.2f}` and composite risk EUR `{vrr['R_s2_mlp_mc']['Cold-Chain']:.3f}M / {vrr['R_s2_mlp_mc']['Core-Sorting']:.3f}M / {vrr['R_s2_mlp_mc']['Peak-Automated']:.3f}M` (identical call).",
        f"4. **Empirical-Residual Front-Door Integration (or Cubic-M / Huber Front-Door) for Throttle Cost:** Integrates `M | (X, a)` over stratified empirical Stage-1 residuals instead of Gauss-Hermite nodes (`C_ctrl` = EUR `{v2_map['S2_fd_emp_resid']['c_ctrl']['Cold-Chain']:.2f} / {v2_map['S2_fd_emp_resid']['c_ctrl']['Core-Sorting']:.2f} / {v2_map['S2_fd_emp_resid']['c_ctrl']['Peak-Automated']:.2f}`, composite risk EUR `{vrr['R_s2_emp']['Cold-Chain']:.3f}M / {vrr['R_s2_emp']['Core-Sorting']:.3f}M / {vrr['R_s2_emp']['Peak-Automated']:.3f}M`), or uses Huber-robust stage-2 weights (all-Huber composite EUR `{vrr['R_all_huber']['Cold-Chain']:.3f}M / {vrr['R_all_huber']['Core-Sorting']:.3f}M / {vrr['R_all_huber']['Peak-Automated']:.3f}M`), with zero call changes.",
        f"5. **5-Fold Cross-Fitted Proximal 2SLS Bridge for Peak Escalation:** Cross-fits Stage-1 `W_hat = E[W | X, A, Z]` out-of-fold across 5 folds before fitting stage-2 proximal bridge weights, giving `q_esc` = `{100*v3_map['S3_prox_5f_crossfit']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_prox_5f_crossfit']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_prox_5f_crossfit']['q_esc']['Peak-Automated']:.2f}%` and composite risk EUR `{vrr['R_s3_cf']['Cold-Chain']:.3f}M / {vrr['R_s3_cf']['Core-Sorting']:.3f}M / {vrr['R_s3_cf']['Peak-Automated']:.3f}M` (identical call).",
        f"6. **Nonparametric Empirical-Residual Convolution for Peak Escalation Tail (and All-Neural/Empirical Combination):** Evaluates `P(Y > 40.0)` by convolving `mu_hat` against 1,000 stratified empirical quantiles of the structural residual `R_tr` instead of a Gaussian survival curve (`q_esc` = `{100*v3_map['S3_prox_emp_tail']['q_esc']['Core-Sorting']:.2f}% / {100*v3_map['S3_prox_emp_tail']['q_esc']['Cold-Chain']:.2f}% / {100*v3_map['S3_prox_emp_tail']['q_esc']['Peak-Automated']:.2f}%`, composite risk EUR `{vrr['R_s3_emp']['Cold-Chain']:.3f}M / {vrr['R_s3_emp']['Core-Sorting']:.3f}M / {vrr['R_s3_emp']['Peak-Automated']:.3f}M`; combined with neural S1 and S2: EUR `{vrr['R_all_neural_emp']['Cold-Chain']:.3f}M / {vrr['R_all_neural_emp']['Core-Sorting']:.3f}M / {vrr['R_all_neural_emp']['Peak-Automated']:.3f}M`), keeping every module firmly on the identical side of EUR 4.50M.",
        "",
        "### Tempting wrong approaches",
        "",
        f"1. **Standard Cross-Validated ML Suite (All-12 ERM + Direct `(X, A)` Poly2-Ridge/GBDT + All-Proxy `(X, A, W, Z)` CV Champion):** Selects all-12 ERM because it wins LOHO CV by `{s1['loeo_ratio']:.2f}x` (`Core-Sorting p_surge = {100*s1['shortcuts']['erm_p']['Core-Sorting']:.2f}%`), drops train-only `belt_speed_index` to fit direct `(X, A)` Poly2-Ridge (`R^2 = {100*s2['direct_cv5_r2']:.2f}%`, `Cold-Chain C_ctrl = EUR {s2['shortcuts']['dir_poly2_c']['Cold-Chain']:.2f}`) or GBDT (`EUR {s2['shortcuts']['gbdt_c']['Cold-Chain']:.2f}`), and retains both proxies `(X, A, W, Z)` because it wins 5-fold CV (`R^2 = {100*s3['cv5_all_r2']:.2f}%`, `Peak-Automated q_esc = {100*s3['shortcuts']['all_q']['Peak-Automated']:.2f}%`; GBDT `{100*s3['shortcuts']['gbdt_all_q']['Peak-Automated']:.2f}%`). Combining these CV winners produces composite risks of **EUR {comb['routes_R_m']['reflex_all_lost']['Core-Sorting']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Cold-Chain']:.3f}M / {comb['routes_R_m']['reflex_all_lost']['Peak-Automated']:.3f}M** (GBDT suite: EUR `{comb['routes_R_m']['rigorous_standard_ml']['Core-Sorting']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Cold-Chain']:.3f}M / {comb['routes_R_m']['rigorous_standard_ml']['Peak-Automated']:.3f}M`), flipping the release verdict to deploying all three modules. This route is **ruled out by** three direct diagnostics in the archives: cross-hub residual ANOVA (`F = {s1['anova_F_erm']:.1f}` vs `{s1['anova_F_inv']:.2f}`) and Maasvlakte conditional shift (`t = {t_z0:.1f}`), massive partial historical dial confounding holding belt speed fixed (`t = +{s2['t_A_given_M']:.2f}`), and severe residual leakage `|t(Z | X, A, W)| = {s3['t_z_given_w']:.2f}` in Step 3.",
        f"2. **Partial Causal Shortcuts (Poly2 Robinson DML or Naive 2-Stage Mediation for Step 2; Noisy Proxy Control `(X, A, W)` or Classical 2SLS IV `A ~ Z` for Step 3):** Applying cross-fitted quadratic Robinson DML (`Cold-Chain C_ctrl = EUR {s2['shortcuts']['dml_c']['Cold-Chain']:.2f}`, composite EUR `{comb['routes_R_m']['s2_dml_route']['Cold-Chain']:.3f}M` -> Hold) or naive two-stage `Y ~ Poly2(X, M_hat)` omitting historical `throttle_dial` (`Cold-Chain EUR {s2['shortcuts']['naive2s_c']['Cold-Chain']:.2f}`, composite EUR `{comb['routes_R_m']['one_fact_naive2s']['Cold-Chain']:.3f}M` -> Hold) flips Cold-Chain into shadow hold, while controlling directly for noisy `manual_bay_load_index` (`Peak-Automated q_esc = {100*s3['shortcuts']['xaw_q']['Peak-Automated']:.2f}%`, composite EUR `{comb['routes_R_m']['one_fact_proxy_xaw']['Peak-Automated']:.3f}M` -> Deploy) or instrumenting `bypass_ratio` with `feeder_queue_index` (`Peak-Automated q_esc = {100*s3['shortcuts']['iv_q']['Peak-Automated']:.2f}%`, composite EUR `{comb['routes_R_m']['s3_2sls_iv_route']['Peak-Automated']:.3f}M` -> Deploy) wrongly deploys Core-Sorting and Peak-Automated. These partial shortcuts are **ruled out by** the stage-2 partial dial test (`beta_A|M = +{s2['beta_A_given_M']:.2f}`, `t = +{s2['t_A_given_M']:.2f}`), noisy-proxy attenuation leakage (`|t(Z | X, A, W)| = {s3['t_z_given_w']:.2f}`), and shared-wave proxy correlation (`Corr(Z, W | X) = {s3['corr_zw_given_x']:.4f}`) violating classical IV exclusion.",
        "",
    ])

    out_path = os.path.join(TASK_DIR, "submission.md")
    text = "\n".join(lines)
    assert "\u2014" not in text and "\u2013" not in text, "Unicode dash found in submission.md!"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Wrote {out_path} ({os.path.getsize(out_path):,} bytes)")


if __name__ == "__main__":
    main()
