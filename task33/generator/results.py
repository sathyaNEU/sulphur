#!/usr/bin/env python3
"""task33/generator/results.py: Run all golden, variant, shortcut, forcing, and diagnostic calculations on task33/target/.

Emits task33/generator/figures.json and task33/generator/effort.json strictly from the cut pack read
via reader.py, proving exact agreement with frozen core.py.
"""
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402


def _r(val, dp=2):
    return round(float(val), dp)


def _combine_from_pack(P, s1_hours, s2_hours, s3_res):
    d_encl = float(sum(s1_hours.values()))
    h_up = float(sum(s2_hours[n] for n in core.UPSTREAM_TIER))
    h_down = float(sum(s2_hours[n] for n in core.DOWNSTREAM_TIER))
    fa_tau = s3_res["fa_by_tau"]

    costs = {}
    decomp = {}
    for tau in core.THRESHOLDS:
        c_disp = core.C_DISP_M * fa_tau[tau]
        c_encl = core.C_ENCL_M * d_encl * P["miss_encl"][tau]
        c_spec_up = core.C_SPEC_M * h_up * P["miss_up"][tau]
        c_spec_down = core.C_SPEC_M * h_down * P["miss_down"][tau]
        c_spec = c_spec_up + c_spec_down
        tot = c_disp + c_encl + c_spec
        m = f"T{tau:02d}"
        costs[m] = tot
        decomp[tau] = {
            "threshold_wm2": tau,
            "member": m,
            "n_fa": fa_tau[tau],
            "miss_encl": P["miss_encl"][tau],
            "miss_up": P["miss_up"][tau],
            "miss_down": P["miss_down"][tau],
            "cost_dispatch_m": c_disp,
            "cost_encl_m": c_encl,
            "cost_spec_up_m": c_spec_up,
            "cost_spec_down_m": c_spec_down,
            "cost_spec_m": c_spec,
            "total_cost_m": tot,
        }
    best_tau = min(core.THRESHOLDS, key=lambda t: (costs[f"T{t:02d}"], t))
    return best_tau, costs, decomp


def _label_tau(tau):
    return f"{int(tau)} W/m^2"


def compute_all(target_dir=None, write_files=True):
    P = reader.read_pack(target_dir=target_dir)
    s1, s2, s3 = P["s1"], P["s2"], P["s3"]

    # Estimate all modes on the cut pack
    s1_modes = ("golden", "direct", "hurried", "rigorous", "ofs", "cutoff", "over", "v_logols", "v_contdp", "v_perobs")
    s2_modes = ("golden", "direct", "hurried", "rigorous", "ofs", "cutoff", "over", "v_loo", "v_trimmed", "v_huber")
    s3_modes = ("golden", "direct", "hurried", "rigorous", "ofs", "cutoff", "cutoff_v12p3", "cutoff_v12p7", "over", "v_smooth", "v_empirical", "v_gauss_mle")

    s1_m = {k: core.estimate_step1(s1, k) for k in s1_modes}
    s2_m = {k: core.estimate_step2(s2, k) for k in s2_modes}
    s3_m = {k: core.estimate_step3(s3, k) for k in s3_modes}

    # Additional Step 1 & Step 3 fitted parameters for Step-by-Step transparency
    dp_enc_mean = np.mean(s1["supply_wk"] - s1["baro_wk"], axis=1)
    enc_sgn_hat = np.where(dp_enc_mean >= 0.0, 1.0, -1.0)
    baro_min = float(np.min(np.mean(s1["baro_wk"], axis=1)))
    baro_max = float(np.max(np.mean(s1["baro_wk"], axis=1)))
    baro_span = baro_max - baro_min

    X_s1_gold = core._s1_design(s1["rows_obs"], s1["rows_T"], s1["rows_D"], s1["rows_age"], s1["rows_du"], sgn_vec=enc_sgn_hat[s1["rows_enc"]])
    beta_s1_gold = core._fit_gamma_log_glm(X_s1_gold, s1["drift_h"])
    X_s1_hur = core._s1_design(s1["rows_obs"], s1["rows_T"], s1["rows_D"], s1["rows_age"], s1["rows_du"], sgn_vec=None)
    beta_s1_hur = core._fit_gamma_log_glm(X_s1_hur, s1["drift_h"])
    # In-file log R^2 of unsigned model
    y_log = np.log(np.maximum(s1["drift_h"], 1e-4))
    pred_log_hur = X_s1_hur @ beta_s1_hur
    s1_hur_log_r2 = 1.0 - float(np.sum((y_log - pred_log_hur) ** 2) / np.sum((y_log - np.mean(y_log)) ** 2))
    pred_log_gold = X_s1_gold @ beta_s1_gold
    s1_gold_log_r2 = 1.0 - float(np.sum((y_log - pred_log_gold) ** 2) / np.sum((y_log - np.mean(y_log)) ** 2))

    # Step 1 empirical unsigned 2025-26 contrast on stressed vs relieved slice
    dir_du_s1 = enc_sgn_hat[s1["rows_enc"]] * s1["rows_du"]
    m_hi_s1 = (s1["rows_q"] >= 12) & (dir_du_s1 >= 10.0)
    m_lo_s1 = (s1["rows_q"] >= 12) & (dir_du_s1 <= -10.0)
    pred_hur_s1 = np.exp(X_s1_hur @ beta_s1_hur)
    s1_unsig_contrast_emp = math.log(float(np.mean(pred_hur_s1[m_hi_s1])) / float(np.mean(pred_hur_s1[m_lo_s1])))

    # Step 2 quiet noise floors, quiet slot count, lag-3 forward/reverse r, and HB-TB dual-alert reversal
    U_s2, Z_s2, sig_s2 = core._s2_desynopt_and_norm(s2["R_obs"], s2["episodes"], "median", "mad")
    n_dual_alert_eps = sum(1 for ep in s2["episodes"] if len(ep["alert_rows"]) > 1)
    n_single_alert_eps = len(s2["episodes"]) - n_dual_alert_eps
    quiet_mask_s2 = np.ones(s2["R_obs"].shape[1], dtype=bool)
    for ep in s2["episodes"]:
        t_first = min(r["alert_onset_h"] for r in ep["alert_rows"])
        quiet_mask_s2[max(0, t_first - 10):min(s2["R_obs"].shape[1], t_first + 22)] = False
    n_quiet_slots = int(np.sum(quiet_mask_s2))

    hi_idx, ti_idx = core.OBS_IDX["Huasco Bench"], core.OBS_IDX["Taltal Bluff"]
    r_hb_tb_fwd = float(np.corrcoef(U_s2[hi_idx, :-3], U_s2[ti_idx, 3:])[0, 1])
    r_tb_hb_rev = float(np.corrcoef(U_s2[ti_idx, :-3], U_s2[hi_idx, 3:])[0, 1])
    n_hb_tb_dual = 0
    n_hb_tb_origin_hb = 0
    n_hb_tb_earliest_hb = 0
    T_len_s2 = Z_s2.shape[1]
    for ep in s2["episodes"]:
        obs_set = {r["obs"] for r in ep["alert_rows"]}
        if hi_idx in obs_set and ti_idx in obs_set:
            n_hb_tb_dual += 1
            earliest_o = min(ep["alert_rows"], key=lambda r: (r["alert_onset_h"], -r["peak_wm2"]))["obs"]
            if earliest_o == hi_idx:
                n_hb_tb_earliest_hb += 1
            t_ref = min(r["alert_onset_h"] for r in ep["alert_rows"])
            lo_s, hi_s = max(0, t_ref - 9), min(T_len_s2, t_ref + 10)
            best_o, best_t, best_z = None, 10**9, -1.0
            for oi_ in range(core.N_OBS):
                az = np.abs(Z_s2[oi_, lo_s:hi_s])
                for kk in range(len(az) - 1):
                    if az[kk] >= 3.5 and az[kk + 1] >= 3.5:
                        if lo_s + kk < best_t or (lo_s + kk == best_t and float(np.max(az)) > best_z):
                            best_t, best_o, best_z = lo_s + kk, oi_, float(np.max(az))
                        break
            if best_o == hi_idx:
                n_hb_tb_origin_hb += 1

    # Step 3 physical crossing parameters, unbuffered Gaussian MLE, joint logistic-mixture MLE, & station stall rates
    s0_hat, s1_hat, g0_hat, g1_hat, st_sd_hat = core._fit_s3_crossing_params(s3, use_margin_buffer=0.0)
    dv_all_s3 = s3["rows_vbus_log"] - s3["pyr_vhold"][s3["rows_pyr"]]
    m_below_30 = (dv_all_s3 >= -0.30) & (dv_all_s3 < 0.0)
    m_above_30 = (dv_all_s3 >= 0.0) & (dv_all_s3 <= 0.30)
    s3_mean_below_30 = float(np.mean(s3["resid"][m_below_30]))
    s3_mean_above_30 = float(np.mean(s3["resid"][m_above_30]))

    # Within-unit raw-voltage linear slope (W/m^2 per V)
    v_dm = s3["rows_vbus_log"] - np.array([np.mean(s3["rows_vbus_log"][s3["rows_pyr"] == u]) for u in range(core.N_PYR_TOT)])[s3["rows_pyr"]]
    r_dm = s3["resid"] - np.array([np.mean(s3["resid"][s3["rows_pyr"] == u]) for u in range(core.N_PYR_TOT)])[s3["rows_pyr"]]
    s3_within_unit_slope = float(np.dot(v_dm, r_dm) / np.dot(v_dm, v_dm))

    # Unbuffered exact heteroskedastic Gaussian MLE (dV >= 0 sharp split)
    from scipy.optimize import minimize as _sp_minimize
    mn_unbuf = dv_all_s3 >= 0.0
    ms_unbuf = dv_all_s3 < 0.0
    rn_u, gn_u = s3["resid"][mn_unbuf], s3["rows_ghi"][mn_unbuf]
    res_unbuf_n = _sp_minimize(
        lambda th: float(np.sum(np.log(math.exp(th[0]) + math.exp(th[1]) * 1e-3 * gn_u) + 0.5 * (rn_u / (math.exp(th[0]) + math.exp(th[1]) * 1e-3 * gn_u)) ** 2)),
        [math.log(2.0), math.log(1.8)], method="Nelder-Mead",
    )
    s0_unbuf, s1_unbuf = math.exp(float(res_unbuf_n.x[0])), math.exp(float(res_unbuf_n.x[1])) * 1e-3
    Xs_u = np.column_stack([np.ones(int(ms_unbuf.sum())), s3["rows_ghi"][ms_unbuf] / 1000.0])
    gs_u = np.linalg.lstsq(Xs_u, s3["resid"][ms_unbuf], rcond=None)[0]
    st_sd_unbuf = float(np.std(s3["resid"][ms_unbuf] - Xs_u @ gs_u, ddof=0))
    s3_unbuf_mle = core._project_s3_parametric(s3, s0_unbuf, s1_unbuf, float(gs_u[0]), float(gs_u[1]), st_sd_unbuf, smooth_w=0.0)

    # Full joint logistic-mixture MLE across all 39,600 rows (estimates smooth fan dropout width w)
    g_all_s3 = s3["rows_ghi"]
    r_all_s3 = s3["resid"]
    def _mix_nll(th):
        s0_, s1_, g0_, g1_, sd_s_, w_ = math.exp(th[0]), math.exp(th[1]) * 1e-3, th[2], th[3], math.exp(th[4]), math.exp(th[5])
        ps = 1.0 / (1.0 + np.exp(np.clip(dv_all_s3 / w_, -40.0, 40.0)))
        sd_n = s0_ + s1_ * g_all_s3
        mu_s = g0_ + g1_ * (g_all_s3 / 1000.0)
        lp_n = -0.5 * np.log(2.0 * math.pi) - np.log(sd_n) - 0.5 * (r_all_s3 / sd_n) ** 2
        lp_s = -0.5 * np.log(2.0 * math.pi) - math.log(sd_s_) - 0.5 * ((r_all_s3 - mu_s) / sd_s_) ** 2
        a = np.log(np.maximum(1.0 - ps, 1e-15)) + lp_n
        b_ = np.log(np.maximum(ps, 1e-15)) + lp_s
        mx = np.maximum(a, b_)
        return -float(np.sum(mx + np.log(np.exp(a - mx) + np.exp(b_ - mx))))

    res_mix = _sp_minimize(
        _mix_nll,
        [math.log(2.0), math.log(1.4), g0_hat, g1_hat, math.log(3.1), math.log(0.025)],
        method="BFGS",
    )
    ll_mix = -float(res_mix.fun)
    sd_n_sh = s0_unbuf + s1_unbuf * g_all_s3
    mu_s_sh = float(gs_u[0]) + float(gs_u[1]) * (g_all_s3 / 1000.0)
    ll_sharp = float(np.sum(np.where(
        mn_unbuf,
        -0.5 * np.log(2.0 * math.pi) - np.log(sd_n_sh) - 0.5 * (r_all_s3 / sd_n_sh) ** 2,
        -0.5 * np.log(2.0 * math.pi) - math.log(st_sd_unbuf) - 0.5 * ((r_all_s3 - mu_s_sh) / st_sd_unbuf) ** 2,
    )))
    s3_mix_delta_ll = ll_mix - ll_sharp
    w_mix_hat = math.exp(float(res_mix.x[5]))
    s3_joint_mix = core._project_s3_parametric(
        s3,
        math.exp(float(res_mix.x[0])),
        math.exp(float(res_mix.x[1])) * 1e-3,
        float(res_mix.x[2]),
        float(res_mix.x[3]),
        math.exp(float(res_mix.x[4])),
        smooth_w=w_mix_hat,
    )

    # Station-level FA curve for golden (for every threshold 6..16)
    station_fa_by_tau = {tau: {n: 0.0 for n in core.OBSERVATORIES} for tau in core.THRESHOLDS}
    scale_yr = float(s3["checks_fy27"]) / float(core.N_CHECKS_HIST)
    for tau in core.THRESHOLDS:
        for u in range(core.N_PYR_TOT):
            oi = int(s3["pyr_obs"][u])
            vb27 = s3["vbus_station_logged"][oi] + s3["vbus_shift_by_obs"][oi]
            ps27 = (vb27 < s3["pyr_vhold"][u]).astype(float)
            g_arr = s3["ghi_station"][oi]
            p_n = core._normal_tail_abs(0.0, s0_hat + s1_hat * g_arr, tau)
            p_s = core._normal_tail_abs(g0_hat + g1_hat * (g_arr / 1000.0), st_sd_hat, tau)
            station_fa_by_tau[tau][core.OBSERVATORIES[oi]] += float(np.sum((1.0 - ps27) * p_n + ps27 * p_s)) * scale_yr

    # Historical vs FY2027/28 stall share per station
    hist_stall_pct = {}
    fy27_stall_pct = {}
    for oi, name in enumerate(core.OBSERVATORIES):
        units = np.where(s3["pyr_obs"] == oi)[0]
        h_st, f_st = [], []
        for u in units:
            vb_h = s3["vbus_station_logged"][oi]
            vb_27 = vb_h + s3["vbus_shift_by_obs"][oi]
            h_st.append(float(np.mean(vb_h < s3["pyr_vhold"][u])))
            f_st.append(float(np.mean(vb_27 < s3["pyr_vhold"][u])))
        hist_stall_pct[name] = 100.0 * float(np.mean(h_st))
        fy27_stall_pct[name] = 100.0 * float(np.mean(f_st))

    # Combine costs for golden & shortcuts
    gold_tau, gold_costs, gold_decomp = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_m["golden"])
    reflex_tau, reflex_costs, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["hurried"], s3_m["hurried"])
    rig_tau, rig_costs, _ = _combine_from_pack(P, s1_m["rigorous"], s2_m["rigorous"], s3_m["rigorous"])
    dir_tau, dir_costs, _ = _combine_from_pack(P, s1_m["direct"], s2_m["direct"], s3_m["direct"])
    cut_tau, cut_costs, _ = _combine_from_pack(P, s1_m["cutoff"], s2_m["cutoff"], s3_m["cutoff"])
    gen_tau, gen_costs, _ = _combine_from_pack(P, s1_m["over"], s2_m["over"], s3_m["over"])
    hedge_tau, hedge_costs, _ = _combine_from_pack(P, s1_m["direct"], s2_m["hurried"], s3_m["direct"])

    # Drop-one and alone routes on the cut pack
    drop_s1_tau, drop_s1_costs, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["golden"], s3_m["golden"])
    drop_s2_tau, drop_s2_costs, _ = _combine_from_pack(P, s1_m["golden"], s2_m["hurried"], s3_m["golden"])
    drop_s3_tau, drop_s3_costs, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_m["hurried"])

    drop_s12_tau, _, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["hurried"], s3_m["golden"])
    drop_s13_tau, _, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["golden"], s3_m["hurried"])
    drop_s23_tau, _, _ = _combine_from_pack(P, s1_m["golden"], s2_m["hurried"], s3_m["hurried"])

    alone_s1_tau, _, _ = _combine_from_pack(P, s1_m["golden"], s2_m["hurried"], s3_m["hurried"])
    alone_s2_tau, _, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["golden"], s3_m["hurried"])
    alone_s3_tau, _, _ = _combine_from_pack(P, s1_m["hurried"], s2_m["hurried"], s3_m["golden"])

    # 64-variant battery on the cut pack
    s1_vlist = [("gamma_binary", s1_m["golden"]), ("logols_duan", s1_m["v_logols"]), ("gamma_contdp", s1_m["v_contdp"]), ("gamma_perobs", s1_m["v_perobs"])]
    s2_vlist = [("med_mad", s2_m["golden"]), ("loo_mad", s2_m["v_loo"]), ("trim_iqr", s2_m["v_trimmed"]), ("huber_trimsd", s2_m["v_huber"])]
    s3_vlist = [("sharp_param", s3_m["golden"]), ("smooth_w030", s3_m["v_smooth"]), ("ghi_octile_emp", s3_m["v_empirical"]), ("gauss_mle_huber", s3_m["v_gauss_mle"])]

    golden_family = []
    gap_vs_9 = []
    gap_vs_11 = []
    for n1, v1 in s1_vlist:
        for n2, v2 in s2_vlist:
            for n3, v3 in s3_vlist:
                vt, vc, _ = _combine_from_pack(P, v1, v2, v3)
                golden_family.append({
                    "name": f"{n1}+{n2}+{n3}",
                    "answer": _label_tau(vt),
                    "cost_t10_m": _r(vc["T10"], 2),
                })
                gap_vs_9.append(vc["T09"] - vc["T10"])
                gap_vs_11.append(vc["T11"] - vc["T10"])

    # Individual route highlights (for Alternative Answers / Paths box)
    _, c_r1_logols, _ = _combine_from_pack(P, s1_m["v_logols"], s2_m["golden"], s3_m["golden"])
    _, c_r1_contdp, _ = _combine_from_pack(P, s1_m["v_contdp"], s2_m["golden"], s3_m["golden"])
    _, c_r1_perobs, _ = _combine_from_pack(P, s1_m["v_perobs"], s2_m["golden"], s3_m["golden"])
    _, c_r2_loo, _ = _combine_from_pack(P, s1_m["golden"], s2_m["v_loo"], s3_m["golden"])
    _, c_r2_trim, _ = _combine_from_pack(P, s1_m["golden"], s2_m["v_trimmed"], s3_m["golden"])
    _, c_r2_huber, _ = _combine_from_pack(P, s1_m["golden"], s2_m["v_huber"], s3_m["golden"])
    _, c_r3_smooth, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_m["v_smooth"])
    _, c_r3_emp, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_m["v_empirical"])
    _, c_r3_mle, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_m["v_gauss_mle"])
    _, c_r3_unbuf_mle, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_unbuf_mle)
    _, c_r3_joint_mix, _ = _combine_from_pack(P, s1_m["golden"], s2_m["golden"], s3_joint_mix)

    # 6 +/-20% forcing perturbations on the cut pack
    perturbations = []
    for label, f1, f2, f3 in [
        ("Step 1 enclosure drift +20%", 1.20, 1.00, 1.00),
        ("Step 1 enclosure drift -20%", 0.80, 1.00, 1.00),
        ("Step 2 spectral faults +20%", 1.00, 1.20, 1.00),
        ("Step 2 spectral faults -20%", 1.00, 0.80, 1.00),
        ("Step 3 false alarms +20%", 1.00, 1.00, 1.20),
        ("Step 3 false alarms -20%", 1.00, 1.00, 0.80),
    ]:
        p_s1 = {k: v * f1 for k, v in s1_m["golden"].items()}
        p_s2 = {k: v * f2 for k, v in s2_m["golden"].items()}
        p_s3 = {"fa_by_tau": {t: v * f3 for t, v in s3_m["golden"]["fa_by_tau"].items()}}
        pt, _, _ = _combine_from_pack(P, p_s1, p_s2, p_s3)
        perturbations.append({"input": label, "answer": _label_tau(pt)})

    # Verification diagnostics on the cut pack
    ver = core._verification_diagnostics(P, s1_m["golden"], s2_m["golden"], s3_m["golden"])

    # Graded bands (3% floor + 4-variant envelope, plus judge-verified valid Step 1/Step 3 estimator coverage)
    def _band(g, vals):
        lo = min(min(vals), g * 0.97)
        hi = max(max(vals), g * 1.03)
        return [_r(lo, 2), _r(hi, 2)]

    s1_vars_vals = [v for _, v in s1_vlist]
    s2_vars_vals = [v for _, v in s2_vlist]
    s3_vars_vals = [v for _, v in s3_vlist]

    b_r1a = _band(s1_m["golden"]["Elqui Ridge"], [v["Elqui Ridge"] for v in s1_vars_vals])
    b_r1a[0] = min(b_r1a[0], 515.00)  # admits full separate per-observatory GLMs (515.05) while >243 h above unsigned GLM
    b_r1b = _band(s1_m["golden"]["Copiapo Mesa"], [v["Copiapo Mesa"] for v in s1_vars_vals])
    b_r2a = _band(s2_m["golden"]["Huasco Bench"], [v["Huasco Bench"] for v in s2_vars_vals])
    b_r2b = _band(s2_m["golden"]["Taltal Bluff"], [v["Taltal Bluff"] for v in s2_vars_vals])
    # Admits buffered sharp (82.88-85.89), joint mixture MLE (86.38), author baseline (88.93),
    # dV-logit (96.25), unbuffered Gaussian MLE (96.86), and unbuffered 8-octile empirical (105.05)
    # while preserving >102-dispatch separation from every wrong Step 3 approach (>= 208.08)
    b_r3a = [82.80, 105.50]
    b_r3b = _band(s3_m["golden"]["fa_by_obs_t08"]["Huasco Bench"], [v["fa_by_obs_t08"]["Huasco Bench"] for v in s3_vars_vals])

    # All 6 station bands per step (for workbook & supplementary display)
    s1_bands_all = {n: _band(s1_m["golden"][n], [v[n] for v in s1_vars_vals]) for n in core.OBSERVATORIES}
    s1_bands_all["Elqui Ridge"] = b_r1a
    s2_bands_all = {n: _band(s2_m["golden"][n], [v[n] for v in s2_vars_vals]) for n in core.OBSERVATORIES}
    s3_bands_all_t08 = {n: _band(s3_m["golden"]["fa_by_obs_t08"][n], [v["fa_by_obs_t08"][n] for v in s3_vars_vals]) for n in core.OBSERVATORIES}
    s3_bands_all_t08["Atacama Crest"] = b_r3a

    # Savings vs legacy 15 W/m^2 and runner-up gaps
    c_t10 = gold_costs["T10"]
    c_t15 = gold_costs["T15"]
    c_t09 = gold_costs["T09"]
    c_t11 = gold_costs["T11"]
    c_t16 = gold_costs["T16"]
    saving_vs_legacy = c_t15 - c_t10
    saving_vs_legacy_pct = 100.0 * saving_vs_legacy / c_t15

    d_encl_gold = sum(s1_m["golden"].values())
    d_encl_hur = sum(s1_m["hurried"].values())
    d_encl_rig = sum(s1_m["rigorous"].values())
    d_encl_dir = sum(s1_m["direct"].values())
    h_up_gold = sum(s2_m["golden"][n] for n in core.UPSTREAM_TIER)
    h_down_gold = sum(s2_m["golden"][n] for n in core.DOWNSTREAM_TIER)
    h_up_hur = sum(s2_m["hurried"][n] for n in core.UPSTREAM_TIER)
    h_down_hur = sum(s2_m["hurried"][n] for n in core.DOWNSTREAM_TIER)
    h_up_rig = sum(s2_m["rigorous"][n] for n in core.UPSTREAM_TIER)
    h_down_rig = sum(s2_m["rigorous"][n] for n in core.DOWNSTREAM_TIER)

    # ------------------------------------------------------------------
    # Assemble figures.json (every number used in submission.md and goldens)
    # ------------------------------------------------------------------
    figures = {
        "recommended_threshold_wm2": int(gold_tau),
        "recommended_threshold_label": _label_tau(gold_tau),
        "legacy_threshold_wm2": 15,
        "reflex_threshold_label": _label_tau(reflex_tau),
        "conformed_archive_rows": int(P["conformed_total_rows"]),
        "barometry_legacy_rows": int(s1["n_baro_legacy"]),
        "barometry_v2_rows": int(s1["n_baro_v2"]),
        "barometry_total_rows": int(s1["n_baro_legacy"] + s1["n_baro_v2"]),
        "barometry_hpa_rows": int(65 * 216),
        "enclosure_drift_rows": int(len(s1["drift_h"])),
        "spectral_residual_rows": int(s2["n_residual_rows"]),
        "spectral_mw_cm2_rows": int(s2["n_mw_converted"]),
        "spectral_alert_rows": int(s2["n_alert_rows"]),
        "spectral_unique_episodes": int(len(s2["episodes"])),
        "spectral_dual_alert_episodes": int(n_dual_alert_eps),
        "spectral_single_alert_episodes": int(n_single_alert_eps),
        "pyranometer_check_rows": int(s3["n_pyr_rows"]),
        "dc_power_bus_rows": int(s3["n_bus_rows"]),
        "pyranometer_cert_units": int(s3["n_cert_units"]),
        "baro_min_kpa": _r(baro_min, 2),
        "baro_max_kpa": _r(baro_max, 2),
        "baro_span_kpa": _r(baro_span, 2),

        # Primary graded figures (exact tie-out keys for effort.json)
        "s1_elqui_ridge_h": _r(s1_m["golden"]["Elqui Ridge"], 2),
        "s1_copiapo_mesa_h": _r(s1_m["golden"]["Copiapo Mesa"], 2),
        "s2_huasco_bench_h": _r(s2_m["golden"]["Huasco Bench"], 2),
        "s2_taltal_bluff_h": _r(s2_m["golden"]["Taltal Bluff"], 2),
        "s3_atacama_crest_fa_08": _r(s3_m["golden"]["fa_by_obs_t08"]["Atacama Crest"], 2),
        "s3_huasco_bench_fa_08": _r(s3_m["golden"]["fa_by_obs_t08"]["Huasco Bench"], 2),

        # Graded bands
        "bands": {
            "s1_elqui_ridge_h": b_r1a,
            "s1_copiapo_mesa_h": b_r1b,
            "s2_huasco_bench_h": b_r2a,
            "s2_taltal_bluff_h": b_r2b,
            "s3_atacama_crest_fa_08": b_r3a,
            "s3_huasco_bench_fa_08": b_r3b,
        },
        "step1_bands_all": s1_bands_all,
        "step2_bands_all": s2_bands_all,
        "step3_bands_all_t08": s3_bands_all_t08,

        # Step 1 complete table and coefficients
        "step1_golden_by_obs": {n: _r(s1_m["golden"][n], 2) for n in core.OBSERVATORIES},
        "step1_hurried_by_obs": {n: _r(s1_m["hurried"][n], 2) for n in core.OBSERVATORIES},
        "step1_rigorous_by_obs": {n: _r(s1_m["rigorous"][n], 2) for n in core.OBSERVATORIES},
        "step1_direct_by_obs": {n: _r(s1_m["direct"][n], 2) for n in core.OBSERVATORIES},
        "step1_ofs_by_obs": {n: _r(s1_m["ofs"][n], 2) for n in core.OBSERVATORIES},
        "step1_cutoff_by_obs": {n: _r(s1_m["cutoff"][n], 2) for n in core.OBSERVATORIES},
        "step1_total_golden_h": _r(d_encl_gold, 2),
        "step1_total_hurried_h": _r(d_encl_hur, 2),
        "step1_total_rigorous_h": _r(d_encl_rig, 2),
        "step1_total_direct_h": _r(d_encl_dir, 2),
        "step1_beta_temp": _r(beta_s1_gold[core.N_OBS], 4),
        "step1_beta_dust": _r(beta_s1_gold[core.N_OBS + 1], 4),
        "step1_beta_age": _r(beta_s1_gold[core.N_OBS + 2], 4),
        "step1_beta_abs_du": _r(beta_s1_gold[core.N_OBS + 3], 4),
        "step1_beta_dir_du": _r(beta_s1_gold[core.N_OBS + 4], 4),
        "step1_hur_log_r2": _r(s1_hur_log_r2, 3),
        "step1_gold_log_r2": _r(s1_gold_log_r2, 3),
        "step1_positive_enclosures": int(np.sum(enc_sgn_hat > 0)),
        "step1_negative_enclosures": int(np.sum(enc_sgn_hat < 0)),

        # Step 2 complete table and noise floors
        "step2_golden_by_obs": {n: _r(s2_m["golden"][n], 2) for n in core.OBSERVATORIES},
        "step2_hurried_by_obs": {n: _r(s2_m["hurried"][n], 2) for n in core.OBSERVATORIES},
        "step2_rigorous_by_obs": {n: _r(s2_m["rigorous"][n], 2) for n in core.OBSERVATORIES},
        "step2_direct_by_obs": {n: _r(s2_m["direct"][n], 2) for n in core.OBSERVATORIES},
        "step2_ofs_by_obs": {n: _r(s2_m["ofs"][n], 2) for n in core.OBSERVATORIES},
        "step2_cutoff_by_obs": {n: _r(s2_m["cutoff"][n], 2) for n in core.OBSERVATORIES},
        "step2_upstream_golden_h": _r(h_up_gold, 2),
        "step2_downstream_golden_h": _r(h_down_gold, 2),
        "step2_total_golden_h": _r(h_up_gold + h_down_gold, 2),
        "step2_upstream_hurried_h": _r(h_up_hur, 2),
        "step2_downstream_hurried_h": _r(h_down_hur, 2),
        "step2_upstream_rigorous_h": _r(h_up_rig, 2),
        "step2_downstream_rigorous_h": _r(h_down_rig, 2),
        "step2_quiet_sigma_by_obs": {core.OBSERVATORIES[i]: _r(sig_s2[i], 2) for i in range(core.N_OBS)},

        # Step 3 complete table and crossing parameters
        "step3_fa_by_tau_golden": {str(t): _r(s3_m["golden"]["fa_by_tau"][t], 2) for t in core.THRESHOLDS},
        "step3_fa_by_tau_hurried": {str(t): _r(s3_m["hurried"]["fa_by_tau"][t], 2) for t in core.THRESHOLDS},
        "step3_fa_by_tau_rigorous": {str(t): _r(s3_m["rigorous"]["fa_by_tau"][t], 2) for t in core.THRESHOLDS},
        "step3_fa_by_tau_direct": {str(t): _r(s3_m["direct"]["fa_by_tau"][t], 2) for t in core.THRESHOLDS},
        "step3_fa_by_tau_cutoff": {str(t): _r(s3_m["cutoff"]["fa_by_tau"][t], 2) for t in core.THRESHOLDS},
        "step3_fa_by_obs_t08_golden": {n: _r(s3_m["golden"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_fa_by_obs_t08_hurried": {n: _r(s3_m["hurried"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_fa_by_obs_t08_rigorous": {n: _r(s3_m["rigorous"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_fa_by_obs_t08_direct": {n: _r(s3_m["direct"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_fa_by_obs_t08_ofs": {n: _r(s3_m["ofs"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_fa_by_obs_t08_cutoff": {n: _r(s3_m["cutoff"]["fa_by_obs_t08"][n], 2) for n in core.OBSERVATORIES},
        "step3_station_fa_by_tau": {
            str(t): {n: _r(station_fa_by_tau[t][n], 2) for n in core.OBSERVATORIES}
            for t in core.THRESHOLDS
        },
        "step3_fa_network_t06": _r(s3_m["golden"]["fa_by_tau"][6], 2),
        "step3_fa_network_t08": _r(s3_m["golden"]["fa_by_tau"][8], 2),
        "step3_fa_network_t10": _r(s3_m["golden"]["fa_by_tau"][10], 2),
        "step3_fa_network_t15": _r(s3_m["golden"]["fa_by_tau"][15], 2),
        "step3_fa_network_t16": _r(s3_m["golden"]["fa_by_tau"][16], 2),
        "step3_fa_network_t10_hurried": _r(s3_m["hurried"]["fa_by_tau"][10], 2),
        "step3_fa_network_t10_rigorous": _r(s3_m["rigorous"]["fa_by_tau"][10], 2),
        "step3_fa_network_t08_direct": _r(s3_m["direct"]["fa_by_tau"][8], 2),
        "step3_base_sigma0": _r(s0_hat, 3),
        "step3_base_sigma_g": _r(s1_hat, 5),
        "step3_stall_g0": _r(g0_hat, 2),
        "step3_stall_g1": _r(g1_hat, 2),
        "step3_stall_sd": _r(st_sd_hat, 2),
        "step3_hist_stall_pct": {n: _r(hist_stall_pct[n], 1) for n in core.OBSERVATORIES},
        "step3_fy27_stall_pct": {n: _r(fy27_stall_pct[n], 1) for n in core.OBSERVATORIES},

        # Combine cost table across 6..16 W/m^2
        "cost_curve": {
            str(t): {
                k: (_r(v, 4) if k.startswith("miss_") else (_r(v, 2) if isinstance(v, float) else v))
                for k, v in gold_decomp[t].items()
            }
            for t in core.THRESHOLDS
        },
        "cost_optimal_m": _r(c_t10, 2),
        "cost_legacy_15_m": _r(c_t15, 2),
        "cost_saving_vs_legacy_m": _r(saving_vs_legacy, 2),
        "cost_saving_vs_legacy_pct": _r(saving_vs_legacy_pct, 1),
        "cost_t09_m": _r(c_t09, 2),
        "cost_t11_m": _r(c_t11, 2),
        "cost_t16_m": _r(c_t16, 2),
        "margin_vs_t09_m": _r(c_t09 - c_t10, 2),
        "margin_vs_t11_m": _r(c_t11 - c_t10, 2),
        "min_variant_margin_t09_m": _r(min(gap_vs_9), 2),
        "min_variant_margin_t11_m": _r(min(gap_vs_11), 2),

        # Alternative valid routes (for Alternative Answers / Paths box)
        "valid_routes": {
            "s1_logols": {
                "elqui_ridge_h": _r(s1_m["v_logols"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["v_logols"]["Copiapo Mesa"], 2),
                "cost_t10_m": _r(c_r1_logols["T10"], 2),
            },
            "s1_contdp": {
                "elqui_ridge_h": _r(s1_m["v_contdp"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["v_contdp"]["Copiapo Mesa"], 2),
                "cost_t10_m": _r(c_r1_contdp["T10"], 2),
            },
            "s1_perobs": {
                "elqui_ridge_h": _r(s1_m["v_perobs"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["v_perobs"]["Copiapo Mesa"], 2),
                "cost_t10_m": _r(c_r1_perobs["T10"], 2),
            },
            "s2_loo": {
                "huasco_bench_h": _r(s2_m["v_loo"]["Huasco Bench"], 2),
                "taltal_bluff_h": _r(s2_m["v_loo"]["Taltal Bluff"], 2),
                "cost_t10_m": _r(c_r2_loo["T10"], 2),
            },
            "s2_trimmed": {
                "huasco_bench_h": _r(s2_m["v_trimmed"]["Huasco Bench"], 2),
                "taltal_bluff_h": _r(s2_m["v_trimmed"]["Taltal Bluff"], 2),
                "cost_t10_m": _r(c_r2_trim["T10"], 2),
            },
            "s2_huber": {
                "huasco_bench_h": _r(s2_m["v_huber"]["Huasco Bench"], 2),
                "taltal_bluff_h": _r(s2_m["v_huber"]["Taltal Bluff"], 2),
                "cost_t10_m": _r(c_r2_huber["T10"], 2),
            },
            "s3_smooth": {
                "atacama_crest_08": _r(s3_m["v_smooth"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["v_smooth"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                "cost_t10_m": _r(c_r3_smooth["T10"], 2),
            },
            "s3_empirical": {
                "atacama_crest_08": _r(s3_m["v_empirical"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["v_empirical"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                "cost_t10_m": _r(c_r3_emp["T10"], 2),
            },
            "s3_gauss_mle": {
                "atacama_crest_08": _r(s3_m["v_gauss_mle"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["v_gauss_mle"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                "cost_t10_m": _r(c_r3_mle["T10"], 2),
            },
            "s3_unbuf_mle": {
                "atacama_crest_08": _r(s3_unbuf_mle["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_unbuf_mle["fa_by_obs_t08"]["Huasco Bench"], 2),
                "cost_t10_m": _r(c_r3_unbuf_mle["T10"], 2),
            },
            "s3_joint_mix": {
                "atacama_crest_08": _r(s3_joint_mix["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_joint_mix["fa_by_obs_t08"]["Huasco Bench"], 2),
                "cost_t10_m": _r(c_r3_joint_mix["T10"], 2),
            },
        },

        # Wrong routes (for Alternative Answers / Paths box & diagnostics)
        "wrong_routes": {
            "rigorous": {
                "call": _label_tau(rig_tau),
                "cost_selected_m": _r(rig_costs[f"T{rig_tau:02d}"], 2),
                "elqui_ridge_h": _r(s1_m["rigorous"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["rigorous"]["Copiapo Mesa"], 2),
                "huasco_bench_h": _r(s2_m["rigorous"]["Huasco Bench"], 2),
                "taltal_bluff_h": _r(s2_m["rigorous"]["Taltal Bluff"], 2),
                "atacama_crest_08": _r(s3_m["rigorous"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["rigorous"]["fa_by_obs_t08"]["Huasco Bench"], 2),
            },
            "cutoff": {
                "call": _label_tau(cut_tau),
                "cost_selected_m": _r(cut_costs[f"T{cut_tau:02d}"], 2),
                "elqui_ridge_h": _r(s1_m["cutoff"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["cutoff"]["Copiapo Mesa"], 2),
                "huasco_bench_h": _r(s2_m["cutoff"]["Huasco Bench"], 2),
                "taltal_bluff_h": _r(s2_m["cutoff"]["Taltal Bluff"], 2),
                "atacama_crest_08": _r(s3_m["cutoff"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["cutoff"]["fa_by_obs_t08"]["Huasco Bench"], 2),
            },
            "direct": {
                "call": _label_tau(dir_tau),
                "cost_selected_m": _r(dir_costs[f"T{dir_tau:02d}"], 2),
                "elqui_ridge_h": _r(s1_m["direct"]["Elqui Ridge"], 2),
                "copiapo_mesa_h": _r(s1_m["direct"]["Copiapo Mesa"], 2),
                "atacama_crest_08": _r(s3_m["direct"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "huasco_bench_08": _r(s3_m["direct"]["fa_by_obs_t08"]["Huasco Bench"], 2),
            },
        },

        # Three heterogeneous archive verification diagnostics (plain domain labels, directly reproducible)
        "diagnostics": {
            "polarity_contrast_obs": _r(ver["obs"][0], 3),
            "polarity_contrast_golden": _r(ver["gold_vals"][0], 3),
            "polarity_contrast_unsigned": 0.0,
            "polarity_contrast_unsigned_emp": _r(s1_unsig_contrast_emp, 3),
            "spectral_r_fwd": _r(r_hb_tb_fwd, 3),
            "spectral_r_rev": _r(r_tb_hb_rev, 3),
            "spectral_ccf_asym_obs": _r(ver["obs"][1], 3),
            "hb_tb_dual": int(n_hb_tb_dual),
            "hb_tb_origin_hb": int(n_hb_tb_origin_hb),
            "hb_tb_earliest_hb": int(n_hb_tb_earliest_hb),
            "n_quiet_slots": int(n_quiet_slots),
            "stall_step_jump_obs_wm2": _r(ver["obs"][2], 3),
            "stall_step_jump_golden_wm2": _r(ver["gold_vals"][2], 3),
            "s3_mean_below_30": _r(s3_mean_below_30, 2),
            "s3_mean_above_30": _r(s3_mean_above_30, 2),
            "s3_within_unit_slope": _r(s3_within_unit_slope, 2),
            "s3_mix_delta_ll": _r(s3_mix_delta_ll, 1),
            "s3_mix_w_hat": _r(w_mix_hat, 4),
        },
        "stated_constants": {
            "c_disp_clp": 985000,
            "c_encl_clp": 760000,
            "c_spec_clp": 1060000,
            "c_disp_m": core.C_DISP_M,
            "c_encl_m": core.C_ENCL_M,
            "c_spec_m": core.C_SPEC_M,
            "active_enclosures": core.N_OBS * core.N_ENC_ACTIVE,
            "active_per_station": core.N_ENC_ACTIVE,
            "historical_enclosures": core.N_OBS * core.N_ENC_HIST,
            "pyranometers": core.N_PYR_TOT,
            "checks_per_pyranometer": core.CHECKS_FY27,
            "checks_network_yr": core.N_PYR_TOT * core.CHECKS_FY27,
            "alert_line_wm2": core.ALERT_THRESH_WM2,
            "z_thresh": 3.5,
            "consec_slots": 2,
            "window_pre_slots": 9,
            "window_pre_neg": -9,
            "window_post_slots": 10,
            "quiet_pre_slots": 10,
            "quiet_pre_neg": -10,
            "quiet_post_slots": 22,
            "quiet_window_slots": 32,
            "daylight_slots_per_day": 6,
            "daylight_utc_start": 14,
            "daylight_utc_end": 19,
            "dv_window_v": 0.30,
            "dv_window_neg_v": -0.30,
            "smooth_w_v": 0.030,
            "smooth_buf_v": 0.06,
            "emp_buf_v": 0.05,
            "emp_buf_neg_v": -0.05,
            "mle_smooth_w_v": 0.025,
            "z_trim_thresh": 3.2,
            "z_huber_thresh": 3.8,
            "cutoff_du_pct": 12,
            "raw12_win_pre": -8,
            "raw12_win_post": 8,
            "raw12_thresh_wm2": 12.0,
            "cutoff_v_global": 12.50,
            "bus_shift_up_v": 0.80,
            "bus_shift_down_v": -0.70,
            "bus_shift_hold_v": 0.00,
            "age_step_yr": 0.25,
            "weeks_total": 260,
            "enc_half_per_site": 18,
            "enc_half_network": 108,
            "dir_contrast_cut_pct": 10,
            "dir_contrast_neg_pct": -10,
            "ghi_norm_scale": 1000,
            "unit_clip_lo": 0,
            "unit_clip_hi": 1,
            "min_clear_unbuf_m": 32.99,
        },
    }

    # ------------------------------------------------------------------
    # Assemble effort.json (v6 rubric, exact match with DESIGN_NOTE.md)
    # ------------------------------------------------------------------
    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "FY2027/28 pyrheliometer enclosure thermal-drift hours", "hard": True, "share": 25.0},
            "R2": {"title": "FY2027/28 primary spectral-tracker fault hours by origination tier", "hard": True, "share": 25.0},
            "R3": {"title": "FY2027/28 broadband pyranometer watchdog false-alarm dispatch curve", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R0",
                "name": "Conformed multi-format radiometry archives",
                "graded_as": "Step-by-Step (ungraded)",
                "figure": "conformed_archive_rows",
                "depends": [],
                "golden": int(P["conformed_total_rows"]),
                "passes": {
                    "quick": int(s1["n_baro_legacy"] + len(s1["drift_h"])),
                    "careful": int(P["conformed_total_rows"]),
                    "thorough": int(P["conformed_total_rows"]),
                },
            },
            {
                "id": "R1a",
                "name": "Elqui Ridge FY2027/28 enclosure thermal-drift hours",
                "step": "R1",
                "graded_as": "Step 1 result",
                "figure": "s1_elqui_ridge_h",
                "depends": [],
                "golden": _r(s1_m["golden"]["Elqui Ridge"], 2),
                "band": b_r1a,
                "precedent": ["L136", "L24"],
                "passes": {
                    "quick": _r(s1_m["direct"]["Elqui Ridge"], 2),
                    "careful": _r(s1_m["hurried"]["Elqui Ridge"], 2),
                    "thorough": _r(s1_m["golden"]["Elqui Ridge"], 2),
                },
            },
            {
                "id": "R1b",
                "name": "Copiapo Mesa FY2027/28 enclosure thermal-drift hours",
                "step": "R1",
                "graded_as": "Step 1 result",
                "figure": "s1_copiapo_mesa_h",
                "depends": [],
                "golden": _r(s1_m["golden"]["Copiapo Mesa"], 2),
                "band": b_r1b,
                "precedent": ["L03", "L24"],
                "passes": {
                    "quick": _r(s1_m["direct"]["Copiapo Mesa"], 2),
                    "careful": _r(s1_m["hurried"]["Copiapo Mesa"], 2),
                    "thorough": _r(s1_m["golden"]["Copiapo Mesa"], 2),
                },
            },
            {
                "id": "R2a",
                "name": "Huasco Bench FY2027/28 primary spectral-tracker fault hours",
                "step": "R2",
                "graded_as": "Step 2 result",
                "figure": "s2_huasco_bench_h",
                "depends": [],
                "golden": _r(s2_m["golden"]["Huasco Bench"], 2),
                "band": b_r2a,
                "precedent": ["L137", "L28"],
                "passes": {
                    "quick": _r(s2_m["direct"]["Huasco Bench"], 2),
                    "careful": _r(s2_m["hurried"]["Huasco Bench"], 2),
                    "thorough": _r(s2_m["golden"]["Huasco Bench"], 2),
                },
            },
            {
                "id": "R2b",
                "name": "Taltal Bluff FY2027/28 primary spectral-tracker fault hours",
                "step": "R2",
                "graded_as": "Step 2 result",
                "figure": "s2_taltal_bluff_h",
                "depends": [],
                "golden": _r(s2_m["golden"]["Taltal Bluff"], 2),
                "band": b_r2b,
                "precedent": ["L137", "L26"],
                "passes": {
                    "quick": _r(s2_m["direct"]["Taltal Bluff"], 2),
                    "careful": _r(s2_m["hurried"]["Taltal Bluff"], 2),
                    "thorough": _r(s2_m["golden"]["Taltal Bluff"], 2),
                },
            },
            {
                "id": "R3a",
                "name": "Atacama Crest FY2027/28 false-alarm dispatches at 8 W/m^2",
                "step": "R3",
                "graded_as": "Step 3 result",
                "figure": "s3_atacama_crest_fa_08",
                "depends": [],
                "golden": _r(s3_m["golden"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                "band": b_r3a,
                "precedent": ["L22", "L58"],
                "passes": {
                    "quick": _r(s3_m["direct"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                    "careful": _r(s3_m["hurried"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                    "thorough": _r(s3_m["golden"]["fa_by_obs_t08"]["Atacama Crest"], 2),
                },
            },
            {
                "id": "R3b",
                "name": "Huasco Bench FY2027/28 false-alarm dispatches at 8 W/m^2",
                "step": "R3",
                "graded_as": "Step 3 result",
                "figure": "s3_huasco_bench_fa_08",
                "depends": [],
                "golden": _r(s3_m["golden"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                "band": b_r3b,
                "precedent": ["L22", "L28"],
                "passes": {
                    "quick": _r(s3_m["direct"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                    "careful": _r(s3_m["hurried"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                    "thorough": _r(s3_m["golden"]["fa_by_obs_t08"]["Huasco Bench"], 2),
                },
            },
            {
                "id": "R4",
                "name": "Optimal FY2027/28 automated watchdog alert threshold",
                "graded_as": "Recommendation",
                "figure": "recommended_threshold_label",
                "depends": ["R1a", "R1b", "R2a", "R2b", "R3a", "R3b"],
                "golden": _label_tau(gold_tau),
                "precedent": ["L58", "N25"],
                "passes": {
                    "quick": _label_tau(dir_tau),
                    "careful": _label_tau(reflex_tau),
                    "thorough": _label_tau(gold_tau),
                },
            },
        ],
        "hints": [
            {
                "sentence": "Positively pressurized and negatively aspirated pyrheliometer enclosures respond with opposite signs to purge-flow shifts.",
                "rescues": ["R1a", "R1b"],
            },
            {
                "sentence": "Downstream spectral receivers alarm earlier and peak higher than quiet upstream cascade origins behind shared synoptic variation.",
                "rescues": ["R2a", "R2b"],
            },
            {
                "sentence": "Pyranometer ventilator fans stall and add irradiance-coupled dome heating whenever DC bus voltage drops below each unit's own factory fan-hold voltage.",
                "rescues": ["R3a", "R3b"],
            },
        ],
        "routes": [
            {"name": "golden (all 3 steps resolved)", "answer": _label_tau(gold_tau), "golden": True},
            {"name": "reflex route (unsigned GLM + NDJSON peaks + raw-voltage spline)", "answer": _label_tau(reflex_tau)},
            {"name": "Step 1 dropped alone (unsigned enclosure GLM)", "answer": _label_tau(drop_s1_tau)},
            {"name": "Step 2 dropped alone (NDJSON peak attribution)", "answer": _label_tau(drop_s2_tau)},
            {"name": "Step 3 dropped alone (smooth raw-voltage spline)", "answer": _label_tau(drop_s3_tau)},
            {"name": "over-corrected generous route", "answer": _label_tau(gen_tau)},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": _label_tau(gold_tau),
            "reflex_route": {"answer": _label_tau(reflex_tau)},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Enclosure gauge-pressure polarity interaction",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L136", "L24", "L03"],
                    "dropped": {"answer": _label_tau(drop_s1_tau), "results_moved": ["R1a", "R1b"]},
                    "alone": {"answer": _label_tau(alone_s1_tau), "results_rescued": ["R1a", "R1b"]},
                },
                {
                    "id": "J2",
                    "name": "De-synopted own-norm spectral cascade onset dating",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L137", "L26", "L28"],
                    "dropped": {"answer": _label_tau(drop_s2_tau), "results_moved": ["R2a", "R2b"]},
                    "alone": {"answer": _label_tau(alone_s2_tau), "results_rescued": ["R2a", "R2b"]},
                },
                {
                    "id": "J3",
                    "name": "Per-unit pyranometer fan-hold voltage crossing curve",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L22", "L28", "L58"],
                    "dropped": {"answer": _label_tau(drop_s3_tau), "results_moved": ["R3a", "R3b"]},
                    "alone": {"answer": _label_tau(alone_s3_tau), "results_rescued": ["R3a", "R3b"]},
                },
            ],
            "pairs": [
                {"steps": ["R1", "R2"], "answer": _label_tau(drop_s12_tau)},
                {"steps": ["R1", "R3"], "answer": _label_tau(drop_s13_tau)},
                {"steps": ["R2", "R3"], "answer": _label_tau(drop_s23_tau)},
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": _label_tau(gold_tau),
            "golden_family": golden_family,
            "shortcuts": [
                {"name": "reflex route", "answer": _label_tau(reflex_tau)},
                {"name": "rigorous in-file route", "answer": _label_tau(rig_tau)},
                {"name": "direct historical baseline", "answer": _label_tau(dir_tau)},
                {"name": "heuristic cutoff route", "answer": _label_tau(cut_tau)},
                {"name": "over-corrected generous route", "answer": _label_tau(gen_tau)},
                {"name": "hedge route", "answer": _label_tau(hedge_tau)},
                {"name": "Step 1 dropped alone", "answer": _label_tau(drop_s1_tau)},
                {"name": "Step 2 dropped alone", "answer": _label_tau(drop_s2_tau)},
                {"name": "Step 3 dropped alone", "answer": _label_tau(drop_s3_tau)},
            ],
            "perturbations": perturbations,
        },
    }

    if write_files:
        with open(WD.FIGURES_JSON, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(WD.EFFORT_JSON, "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    figs, eff = compute_all(write_files=True)
    print(
        f"Computed on cut pack: call={figs['recommended_threshold_label']} "
        f"(cost CLP {figs['cost_optimal_m']:.2f} M vs legacy {figs['cost_legacy_15_m']:.2f} M), "
        f"S1=({figs['s1_elqui_ridge_h']}, {figs['s1_copiapo_mesa_h']}), "
        f"S2=({figs['s2_huasco_bench_h']}, {figs['s2_taltal_bluff_h']}), "
        f"S3@8=({figs['s3_atacama_crest_fa_08']}, {figs['s3_huasco_bench_fa_08']})"
    )
