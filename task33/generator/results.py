#!/usr/bin/env python3
"""task33/generator/results.py: Compute all golden, variant, shortcut, forcing, and diagnostic figures strictly from task33/target/.

Writes task33/generator/figures.json and task33/generator/effort.json from the exact same objects.
Never reads core.world() or latent generator truth; reads exclusively via reader.read_pack().
"""
import json
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import kurtosis, norm, skew

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402


def _slug(obs):
    return obs.lower().replace(" ", "_")


def _band_with_floor(golden_val, variant_vals, floor_pct=0.03):
    # H29: floor lower band edge and ceiling upper band edge so printed band strictly encloses every variant
    lo = min(min(variant_vals), golden_val * (1.0 - floor_pct))
    hi = max(max(variant_vals), golden_val * (1.0 + floor_pct))
    return [math.floor(float(lo) * 100.0) / 100.0, math.ceil(float(hi) * 100.0) / 100.0]


def _estimate_s1_loo_signed(s1):
    """Polarity-signed leave-one-out median/MAD onset attribution (admitted valid route)."""
    R_obs = s1["R_obs"]
    eps = s1["episodes"]
    duty = s1["duty_2027"]
    _, Z, _ = core._s1_desynopt_and_norm(R_obs, eps, syn_method="loo_median", scale_method="mad")
    T_len = Z.shape[1]
    h5 = np.zeros(core.N_OBS)
    for ep in eps:
        t_ref = min(r["alert_onset_h"] for r in ep["alert_rows"])
        lo, hi = max(0, t_ref - 9), min(T_len, t_ref + 10)
        ep_sgn = int(max(ep["alert_rows"], key=lambda r: r["peak_wm2"])["peak_sign"])
        best_obs, best_t, best_z = None, 10**9, -1.0
        for i in range(core.N_OBS):
            sz = ep_sgn * Z[i, lo:hi]
            for k in range(len(sz) - 1):
                if sz[k] >= 3.5 and sz[k + 1] >= 3.5:
                    t_hit = lo + k
                    pz = float(np.max(sz))
                    if (t_hit < best_t) or (t_hit == best_t and pz > best_z):
                        best_t, best_obs, best_z = t_hit, i, pz
                    break
        if best_obs is None:
            best_obs = min(ep["alert_rows"], key=lambda r: (r["alert_onset_h"], -r["peak_wm2"]))["obs"]
        h5[best_obs] += ep["dur_h"]
    return {core.OBSERVATORIES[i]: float(h5[i] / core.N_YEARS * duty[i]) for i in range(core.N_OBS)}


def _q_label(q):
    return core.QUARTER_LABELS[int(q)]


def _m_to_q(member_id):
    return core.Q_BY_MEMBER[member_id]


def _winner_q(cost_by_q):
    # Governance §2.1: minimum annualized equivalent QA cost; earlier quarter breaks exact ties
    return min(core.QUARTERS, key=lambda q: (cost_by_q[q], q))


def _cost_breakdown(s1_hours, s2_q90, s3_q_mat, ops):
    H_up = float(sum(s1_hours[n] for n in core.UPSTREAM_TIER))
    H_down = float(sum(s1_hours[n] for n in core.DOWNSTREAM_TIER))
    q90_vec = np.array([s2_q90[n] for n in core.OBSERVATORIES], dtype=float)
    w_vec = ops["weights"]
    weighted_q90_sq = float(np.sum(w_vec * (q90_vec ** 2)))
    bb_campaign_m = float(core.C_BB_M * weighted_q90_sq)
    camp_fixed_m = float(core.K_MOB_M + bb_campaign_m)

    m_up = ops["m_up"]
    m_down = ops["m_down"]

    grid = {}
    cost_by_q = {}
    for q in core.QUARTERS:
        spec_cum = 0.0
        disp_cum = 0.0
        for k in range(1, q + 1):
            spec_cum += 0.25 * core.C_SPEC_M * (H_up * m_up[k] + H_down * m_down[k])
            disp_cum += core.C_DISP_M * float(np.sum(s3_q_mat[:, k - 1]))
        ann_factor = 4.0 / float(q)
        ann_mob = ann_factor * core.K_MOB_M
        ann_bb = ann_factor * bb_campaign_m
        ann_spec = ann_factor * spec_cum
        ann_disp = ann_factor * disp_cum
        tot = ann_mob + ann_bb + ann_spec + ann_disp
        cost_by_q[q] = float(tot)
        grid[q] = {
            "q": int(q),
            "quarter": _q_label(q),
            "member_id": f"Q{q:02d}_{_q_label(q).replace('-', '')}",
            "ann_mob_m": round(ann_mob, 2),
            "ann_bb_m": round(ann_bb, 2),
            "ann_spec_m": round(ann_spec, 2),
            "ann_disp_m": round(ann_disp, 2),
            "total_cost_m": round(tot, 2),
            "total_cost_exact_m": float(tot),
            "cum_spec_m": round(spec_cum, 2),
            "cum_disp_m": round(disp_cum, 2),
        }
    opt_q = _winner_q(cost_by_q)
    opt_cost = cost_by_q[opt_q]
    for q in core.QUARTERS:
        grid[q]["delta_vs_opt_m"] = round(cost_by_q[q] - opt_cost, 2)
        grid[q]["recommended"] = (q == opt_q)

    return {
        "H_up": H_up,
        "H_down": H_down,
        "weighted_q90_sq": weighted_q90_sq,
        "bb_campaign_m": bb_campaign_m,
        "camp_fixed_m": camp_fixed_m,
        "grid": grid,
        "cost_by_q": cost_by_q,
        "opt_q": opt_q,
        "opt_label": _q_label(opt_q),
        "opt_cost_m": float(opt_cost),
    }


def _s2_param_diagnostics(s2):
    obs = s2["obs"]
    X_amb = s2["X_amb"]
    Z_bat = s2["Z_bat"]
    D = s2["D"]
    Y = s2["Y"]
    n = len(Y)
    X_mat = np.column_stack([np.eye(core.N_OBS)[obs], X_amb])
    X_ols = np.column_stack([X_mat, D])

    # OLS residuals (clean unimodal Gaussian check)
    b_ols = np.linalg.lstsq(X_ols, Y, rcond=None)[0]
    r_ols = Y - X_ols @ b_ols
    ols_skew = float(skew(r_ols))
    ols_ex_kurt = float(kurtosis(r_ols, fisher=True))
    ols_r2 = float(1.0 - np.sum(r_ols ** 2) / np.sum((Y - np.mean(Y)) ** 2))

    # First-stage F-statistics: 1-df linear Z_bat and 3-df cubic [Z_bat, Z_bat^2, Z_bat^3]
    XZ1 = np.column_stack([X_mat, Z_bat])
    b_fs_full = np.linalg.lstsq(XZ1, D, rcond=None)[0]
    b_fs_red = np.linalg.lstsq(X_mat, D, rcond=None)[0]
    rss_full = float(np.sum((D - XZ1 @ b_fs_full) ** 2))
    rss_red = float(np.sum((D - X_mat @ b_fs_red) ** 2))
    df_res = n - XZ1.shape[1]
    fs_f_stat = float(((rss_red - rss_full) / 1.0) / (rss_full / df_res))
    fs_z_slope = float(b_fs_full[-1])

    XZ3 = np.column_stack([X_mat, Z_bat, Z_bat ** 2, Z_bat ** 3])
    b_fs3 = np.linalg.lstsq(XZ3, D, rcond=None)[0]
    rss_fs3 = float(np.sum((D - XZ3 @ b_fs3) ** 2))
    df_res3 = n - XZ3.shape[1]
    fs_f_cubic = float(((rss_red - rss_fs3) / 3.0) / (rss_fs3 / df_res3))

    # Golden IVQR (linear Z_bat)
    res_iv = minimize_scalar(
        lambda bc: abs(core._fit_qr(XZ1, Y - bc * D, core.S2_TAU)[-1]),
        bounds=(-0.45, 0.20),
        method="bounded",
        options={"xatol": 1e-5},
    )
    b_ivqr_d = float(res_iv.x)
    g_ivqr = core._fit_qr(XZ1, Y - b_ivqr_d * D, core.S2_TAU)

    # Naive QuantReg(0.90)
    b_qr = core._fit_qr(X_ols, Y, core.S2_TAU)

    # Textbook 2SLS IV (cubic Z_bat)
    D_hat = XZ3 @ b_fs3
    b_2sls = np.linalg.lstsq(np.column_stack([X_mat, D_hat]), Y, rcond=None)[0]
    r_2sls = Y - X_ols @ b_2sls
    q90_r_2sls = float(np.percentile(r_2sls, 90.0))

    # Linear Control-Function QuantReg (OFS)
    V_hat = D - D_hat
    b_cf = core._fit_qr(np.column_stack([X_mat, D, V_hat]), Y, core.S2_TAU)

    # Plug-in QuantReg(Y ~ X + D_hat)
    b_pl = core._fit_qr(np.column_stack([X_mat, D_hat]), Y, core.S2_TAU)

    # Quantile-exclusion |t_Z| tests on 1{Y <= Q90_hat(D, X)} ~ obs + X_amb + Z_bat
    def _excl_t(b_obs_vec, b_x, b_d):
        q_hat = b_obs_vec[obs] + b_x * X_amb + b_d * D
        ind = (Y <= q_hat).astype(float)
        coef = np.linalg.lstsq(XZ1, ind, rcond=None)[0]
        se = float(np.std(ind - XZ1 @ coef)) * math.sqrt(float(np.linalg.inv(XZ1.T @ XZ1)[-1, -1]))
        return abs(float(coef[-1] / max(se, 1e-9)))

    return {
        "ols_beta_d": round(float(b_ols[-1]), 4),
        "ols_r2": round(ols_r2, 4),
        "ols_resid_skew": round(ols_skew, 4),
        "ols_resid_ex_kurt": round(ols_ex_kurt, 4),
        "first_stage_f": round(fs_f_stat, 1),
        "first_stage_f_cubic": round(fs_f_cubic, 1),
        "first_stage_z_slope": round(fs_z_slope, 4),
        "ivqr_beta_d": round(b_ivqr_d, 4),
        "ivqr_gamma_x": round(float(g_ivqr[core.N_OBS]), 4),
        "ivqr_alpha_obs": {core.OBSERVATORIES[i]: round(float(g_ivqr[i]), 3) for i in range(core.N_OBS)},
        "naive_qr_beta_d": round(float(b_qr[-1]), 4),
        "twosls_beta_d": round(float(b_2sls[-1]), 4),
        "twosls_q90_resid": round(q90_r_2sls, 3),
        "cf_qr_beta_d": round(float(b_cf[-2]), 4),
        "plugin_qr_beta_d": round(float(b_pl[-1]), 4),
        "excl_t_golden": round(_excl_t(g_ivqr[:core.N_OBS], g_ivqr[core.N_OBS], b_ivqr_d), 4),
        "excl_t_naive_qr": round(_excl_t(b_qr[:core.N_OBS], b_qr[core.N_OBS], b_qr[-1]), 2),
        "excl_t_2sls": round(_excl_t(b_2sls[:core.N_OBS] + q90_r_2sls, b_2sls[core.N_OBS], b_2sls[-1]), 2),
        "excl_t_cf_qr": round(_excl_t(b_cf[:core.N_OBS], b_cf[core.N_OBS], b_cf[-2]), 2),
    }


def _s3_param_diagnostics(s3):
    X_mat = s3["X_mat"]
    dt_h = float(s3["dt_h"])
    per_obs = {}
    d_nll_ou, d_nll_rbf, d_nll_car2 = 0.0, 0.0, 0.0
    r2_curv = []
    for i, obs in enumerate(core.OBSERVATORIES):
        x = X_mat[i]
        xc, I_per, w_grid = core._s3_whittle_setup(x, dt_h)
        s0 = math.log(max(float(np.std(xc)), 0.1))
        r1 = float(np.mean(xc[:-1] * xc[1:]) / np.var(xc))
        r2 = float(np.mean(xc[:-2] * xc[2:]) / np.var(xc))
        curv = r2 - r1 * r1
        r2_curv.append(curv)

        res_m32 = minimize(lambda p: core._whittle_nll(core._S_m32, p, I_per, w_grid), [s0, math.log(0.35)], method="BFGS")
        res_ou = minimize(lambda p: core._whittle_nll(core._S_ou, p, I_per, w_grid), [s0, math.log(0.35)], method="BFGS")
        res_rbf = minimize(lambda p: core._whittle_nll(core._S_rbf, p, I_per, w_grid), [s0, math.log(1.5)], method="BFGS")
        res_car2 = minimize(lambda p: core._whittle_nll(core._S_car2, p, I_per, w_grid), [s0, 0.0, math.log(0.35)], method="BFGS")

        d_nll_ou += float(res_ou.fun - res_m32.fun)
        d_nll_rbf += float(res_rbf.fun - res_m32.fun)
        d_nll_car2 += abs(float(res_car2.fun - res_m32.fun))

        sig_k, a_k = core._fit_m32_kalman(x, dt_h)
        per_obs[obs] = {
            "sample_sd_wm2": round(float(np.std(xc)), 3),
            "r1": round(r1, 4),
            "r2": round(r2, 4),
            "r2_minus_r1sq": round(curv, 4),
            "whittle_sigma_wm2": round(float(math.exp(res_m32.x[0])), 3),
            "whittle_alpha_hinv": round(float(math.exp(res_m32.x[1])), 4),
            "kalman_sigma_wm2": round(float(sig_k), 3),
            "kalman_alpha_hinv": round(float(a_k), 4),
            "delta_nll_ou": round(float(res_ou.fun - res_m32.fun), 1),
            "delta_nll_rbf": round(float(res_rbf.fun - res_m32.fun), 1),
        }

    return {
        "per_obs": per_obs,
        "pooled_delta_nll_ou": round(d_nll_ou, 1),
        "pooled_delta_nll_rbf": round(d_nll_rbf, 1),
        "pooled_delta_nll_car2": round(d_nll_car2, 2),
        "mean_r2_minus_r1sq": round(float(np.mean(r2_curv)), 4),
    }


def compute_all(target_dir=None, write_files=True):
    P = reader.read_pack(target_dir)
    ops = P["ops"]

    # Step 1 modes (+ admitted polarity-signed LOO-median valid route)
    s1_modes = ["golden", "v_loo", "v_trim", "v_huber", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S1 = {m: core.estimate_step1(P["s1"], m) for m in s1_modes}
    S1["v_loo_signed"] = _estimate_s1_loo_signed(P["s1"])

    # Step 1 diagnostics
    U_s1, _, sig_mad = core._s1_desynopt_and_norm(P["s1"]["R_obs"], P["s1"]["episodes"], "median", "mad")
    hb_u = U_s1[core.OBS_IDX["Huasco Bench"]]
    tb_u = U_s1[core.OBS_IDX["Taltal Bluff"]]
    d1_r_fwd = float(np.corrcoef(hb_u[:-3], tb_u[3:])[0, 1])
    d1_r_rev = float(np.corrcoef(tb_u[:-3], hb_u[3:])[0, 1])
    d1_asym = d1_r_fwd - d1_r_rev
    n_single_eps = sum(1 for ep in P["s1"]["episodes"] if len(ep["alert_rows"]) == 1)
    n_multi_eps = sum(1 for ep in P["s1"]["episodes"] if len(ep["alert_rows"]) > 1)
    n_exact_ties = sum(
        1 for ep in P["s1"]["episodes"]
        if len(ep["alert_rows"]) > 1 and len({r["alert_onset_h"] for r in ep["alert_rows"]}) == 1
    )

    # Step 2 modes & diagnostics
    s2_modes = ["golden", "v_dhat", "v_gmm", "v_zbins", "direct", "hurried", "rigorous", "ofs", "plugin", "cutoff", "over"]
    S2 = {m: core.estimate_step2(P["s2"], m) for m in s2_modes}
    s2_diag = _s2_param_diagnostics(P["s2"])

    # Step 3 modes & diagnostics
    s3_modes = ["golden", "v_kalman", "v_car2", "v_matern_free", "direct", "hurried", "rigorous", "ofs", "cutoff", "over"]
    S3_full = {m: core.estimate_step3(P["s3"], m) for m in s3_modes}
    S3_mat = {m: S3_full[m][0] for m in s3_modes}
    S3_q6 = {m: S3_full[m][1] for m in s3_modes}
    s3_diag = _s3_param_diagnostics(P["s3"])

    # Golden combine cost grid
    gold_comb = _cost_breakdown(S1["golden"], S2["golden"], S3_mat["golden"], ops)
    opt_q = gold_comb["opt_q"]
    opt_label = gold_comb["opt_label"]

    # Variant families & bands (H29 floor/ceil with 3% floor; Step 1 includes polarity-signed LOO-median)
    v1_list = ["golden", "v_loo", "v_trim", "v_huber"]
    v1_band_modes = v1_list + ["v_loo_signed"]
    v2_list = ["golden", "v_dhat", "v_gmm", "v_zbins"]
    v3_list = ["golden", "v_kalman", "v_car2", "v_matern_free"]

    s1_bands = {o: _band_with_floor(S1["golden"][o], [S1[v][o] for v in v1_band_modes]) for o in core.OBSERVATORIES}
    s2_bands = {o: _band_with_floor(S2["golden"][o], [S2[v][o] for v in v2_list]) for o in core.OBSERVATORIES}
    s3_q6_bands = {o: _band_with_floor(S3_q6["golden"][o], [S3_q6[v][o] for v in v3_list]) for o in core.OBSERVATORIES}

    # 64-variant Cartesian battery
    v1_names = {"golden": "med_mad", "v_loo": "loo_mad", "v_trim": "trim_iqr", "v_huber": "huber_trimsd"}
    v2_names = {"golden": "ivqr_linz", "v_dhat": "ivqr_dhat", "v_gmm": "ivqr_gmm", "v_zbins": "ivqr_zbins"}
    v3_names = {"golden": "m32_whittle", "v_kalman": "m32_kalman", "v_car2": "car2_whittle", "v_matern_free": "matern_free"}

    golden_family = []
    q6_clearances = []
    q8_clearances = []
    q7_costs = []
    for a in v1_list:
        for b in v2_list:
            for c in v3_list:
                cb = _cost_breakdown(S1[a], S2[b], S3_mat[c], ops)
                golden_family.append({
                    "name": f"{v1_names[a]}+{v2_names[b]}+{v3_names[c]}",
                    "answer": cb["opt_label"],
                    "cost_opt_m": round(cb["opt_cost_m"], 2),
                })
                q7_costs.append(cb["cost_by_q"][7])
                q6_clearances.append(cb["cost_by_q"][6] - cb["cost_by_q"][7])
                q8_clearances.append(cb["cost_by_q"][8] - cb["cost_by_q"][7])

    # Lattice and run routes
    def _eval_route(m1, m2, m3):
        return _cost_breakdown(S1[m1], S2[m2], S3_mat[m3], ops)

    r_reflex = _eval_route("hurried", "hurried", "hurried")
    r_rigorous = _eval_route("rigorous", "rigorous", "rigorous")
    r_direct = _eval_route("direct", "direct", "direct")
    r_cutoff = _eval_route("cutoff", "cutoff", "cutoff")
    r_generous = _eval_route("over", "over", "over")

    hedge_s1 = {n: 0.75 * S1["hurried"][n] + 0.25 * S1["golden"][n] for n in core.OBSERVATORIES}
    hedge_s2 = {n: 0.75 * S2["hurried"][n] + 0.25 * S2["golden"][n] for n in core.OBSERVATORIES}
    hedge_s3 = 0.75 * S3_mat["hurried"] + 0.25 * S3_mat["golden"]
    r_hedge = _cost_breakdown(hedge_s1, hedge_s2, hedge_s3, ops)

    drop_s1 = _eval_route("hurried", "golden", "golden")
    drop_s2 = _eval_route("golden", "hurried", "golden")
    drop_s3 = _eval_route("golden", "golden", "hurried")
    drop_s12 = _eval_route("hurried", "hurried", "golden")
    drop_s13 = _eval_route("hurried", "golden", "hurried")
    drop_s23 = _eval_route("golden", "hurried", "hurried")

    alone_s1 = _eval_route("golden", "hurried", "hurried")
    alone_s2 = _eval_route("hurried", "golden", "hurried")
    alone_s3 = _eval_route("hurried", "hurried", "golden")

    ofs_s1 = _eval_route("ofs", "golden", "golden")
    ofs_s2 = _eval_route("golden", "ofs", "golden")
    ofs_s3 = _eval_route("golden", "golden", "ofs")

    # 6 +/-20% forcing perturbations on cost components (+ verify Q90_s +/-15%)
    perturbations = []
    for label, f1, f2, f3 in [
        ("Step 1 spectral faults +20%", 1.2, 1.0, 1.0),
        ("Step 1 spectral faults -20%", 0.8, 1.0, 1.0),
        ("Step 2 broadband Q90^2 +20%", 1.0, 1.2, 1.0),
        ("Step 2 broadband Q90^2 -20%", 1.0, 0.8, 1.0),
        ("Step 3 cavity dispatches +20%", 1.0, 1.0, 1.2),
        ("Step 3 cavity dispatches -20%", 1.0, 1.0, 0.8),
    ]:
        s1p = {k: v * f1 for k, v in S1["golden"].items()}
        s2p = {k: v * math.sqrt(f2) for k, v in S2["golden"].items()}
        s3p = S3_mat["golden"] * f3
        cb_p = _cost_breakdown(s1p, s2p, s3p, ops)
        perturbations.append({
            "input": label,
            "answer": cb_p["opt_label"],
            "cost_opt_m": round(cb_p["opt_cost_m"], 2),
        })

    # Conformed archive row total
    conformed_rows = int(
        P["s1"]["n_csv_rows"]
        + P["s1"]["n_alert_rows"]
        + P["s2"]["n_legacy"]
        + P["s2"]["n_v2"]
        + P["s2"]["n_battery"]
        + P["s3"]["n_csv_rows"]
    )

    # Assemble flat & structured figures.json
    max_q = max(core.QUARTERS)
    net_s3_golden_q = [round(float(np.sum(S3_mat["golden"][:, k - 1])), 2) for k in range(1, max_q + 1)]
    net_s3_hurried_q = [round(float(np.sum(S3_mat["hurried"][:, k - 1])), 2) for k in range(1, max_q + 1)]
    net_s3_rigorous_q = [round(float(np.sum(S3_mat["rigorous"][:, k - 1])), 2) for k in range(1, max_q + 1)]

    # Build stated constants so figures_check.py validates every filed constant & count cleanly
    stated_constants = [
        -12.2, -12, -10, -9, -0.45, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 25, 30, 35, 45, 50, 60, 64, 72, 74, 75, 76, 78, 90, 100,
        120, 320, 365, 1000, 1480, 1480.0, 1825, 1920, 2000, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030,
        2190, 2680, 3840, 4120, 4320, 8760, 9060, 10950, 12000, 65700, 155822,
        0.03, 0.08, 0.18, 0.20, 0.22, 0.24, 0.25, 0.90, 0.97, 0.98, 1.00, 1.01, 1.02, 1.03, 1.04, 1.05, 1.32, 2.02, 3.2, 3.5, 3.8, 4.0,
        12.2, 15.0, 18.0, 20.0, 72.0, 74.0, 76.0, 78.0,
        1.4826, 1.34898, 1.15, 3.0, 1.2816,
        7703, 7709, 60000, 120000, 500, 3309,
    ]
    for d in (core.M_UP_K, core.M_DOWN_K):
        for v in d.values():
            stated_constants.append(round(float(v), 3))
    for i in range(core.N_OBS):
        for k in range(1, max_q + 1):
            stated_constants.append(round(float(ops["mu_table"][i, k - 1]), 3))
            stated_constants.append(round(float(ops["mu_table"][i, k - 1]), 2))
    for entry in WD.CAVITY_CERT_HISTORY:
        for rev in entry["calibration_revisions"]:
            stated_constants.append(round(float(rev["uv_per_wm2"]), 3))
            stated_constants.append(round(float(rev["zero_offset_uv"]), 2))
    for v in ops["hist_mean_w"].values():
        stated_constants.append(round(float(v), 2))
        stated_constants.append(round(float(v), 1))

    figures = {
        "task": "task33",
        "architecture": 9,
        "seed": WD.SEED,
        "as_of": WD.AS_OF_DATE,
        "recommended_quarter": opt_label,
        "recommended_cycle_q": int(opt_q),
        "recommended_member_id": f"Q{opt_q:02d}_{opt_label.replace('-', '')}",
        "cost_optimal_m": round(gold_comb["opt_cost_m"], 2),
        "cost_prev_q6_m": round(gold_comb["cost_by_q"][6], 2),
        "cost_next_q8_m": round(gold_comb["cost_by_q"][8], 2),
        "clearance_vs_q6_m": round(gold_comb["cost_by_q"][6] - gold_comb["opt_cost_m"], 2),
        "clearance_vs_q8_m": round(gold_comb["cost_by_q"][8] - gold_comb["opt_cost_m"], 2),
        "clearance_q6_min_64v_m": round(float(min(q6_clearances)), 2),
        "clearance_q6_max_64v_m": round(float(max(q6_clearances)), 2),
        "clearance_q6_spread_64v_m": round(float(max(q6_clearances) - min(q6_clearances)), 2),
        "clearance_q8_min_64v_m": round(float(min(q8_clearances)), 2),
        "clearance_q8_max_64v_m": round(float(max(q8_clearances)), 2),
        "clearance_q8_spread_64v_m": round(float(max(q8_clearances) - min(q8_clearances)), 2),
        "cost_opt_min_64v_m": round(float(min(q7_costs)), 2),
        "cost_opt_max_64v_m": round(float(max(q7_costs)), 2),
        "n_variants_battery": len(golden_family),
        "n_variants_unanimous": sum(1 for x in golden_family if x["answer"] == opt_label),
        "conformed_archive_rows": conformed_rows,
        "archive_counts": {
            "spectral_csv_rows": P["s1"]["n_csv_rows"],
            "spectral_mw_cm2_rows": P["s1"]["n_mw_cm2"],
            "spectral_episodes": P["s1"]["n_episodes"],
            "spectral_alert_rows": P["s1"]["n_alert_rows"],
            "spectral_single_alert_episodes": n_single_eps,
            "spectral_multi_alert_episodes": n_multi_eps,
            "spectral_exact_onset_ties": n_exact_ties,
            "dome_legacy_rows": P["s2"]["n_legacy"],
            "dome_v2_rows": P["s2"]["n_v2"],
            "dome_total_rows": P["s2"]["n_legacy"] + P["s2"]["n_v2"],
            "battery_tsv_rows": P["s2"]["n_battery"],
            "cavity_csv_rows": P["s3"]["n_csv_rows"],
            "cavity_mv_rows": P["s3"]["n_mv"],
        },
        # Graded scalar keys (referenced directly by effort.json)
        "s1_huasco_bench_h": round(S1["golden"]["Huasco Bench"], 2),
        "s1_taltal_bluff_h": round(S1["golden"]["Taltal Bluff"], 2),
        "s2_atacama_crest_q90": round(S2["golden"]["Atacama Crest"], 2),
        "s2_copiapo_mesa_q90": round(S2["golden"]["Copiapo Mesa"], 2),
        "s3_atacama_crest_q6": round(S3_q6["golden"]["Atacama Crest"], 2),
        "s3_taltal_bluff_q6": round(S3_q6["golden"]["Taltal Bluff"], 2),
        # Step 1 complete table
        "step1": {
            "golden_by_obs": {o: round(S1["golden"][o], 2) for o in core.OBSERVATORIES},
            "bands_by_obs": s1_bands,
            "H_up_golden": round(gold_comb["H_up"], 2),
            "H_down_golden": round(gold_comb["H_down"], 2),
            "H_total_golden": round(gold_comb["H_up"] + gold_comb["H_down"], 2),
            "quiet_mad_wm2": {core.OBSERVATORIES[i]: round(float(sig_mad[i]), 2) for i in range(core.N_OBS)},
            "hb_tb_lag3_fwd": round(d1_r_fwd, 4),
            "hb_tb_lag3_rev": round(d1_r_rev, 4),
            "hb_tb_lag3_asym": round(d1_asym, 4),
            "variants": {
                m: {
                    "by_obs": {o: round(S1[m][o], 2) for o in core.OBSERVATORIES},
                    "H_up": round(sum(S1[m][n] for n in core.UPSTREAM_TIER), 2),
                    "H_down": round(sum(S1[m][n] for n in core.DOWNSTREAM_TIER), 2),
                }
                for m in v1_band_modes
            },
            "shortcuts": {
                m: {
                    "by_obs": {o: round(S1[m][o], 2) for o in core.OBSERVATORIES},
                    "H_up": round(sum(S1[m][n] for n in core.UPSTREAM_TIER), 2),
                    "H_down": round(sum(S1[m][n] for n in core.DOWNSTREAM_TIER), 2),
                }
                for m in ("direct", "hurried", "rigorous", "ofs", "cutoff", "over")
            },
        },
        # Step 2 complete table
        "step2": {
            "golden_by_obs": {o: round(S2["golden"][o], 2) for o in core.OBSERVATORIES},
            "bands_by_obs": s2_bands,
            "planned_duty_w": {o: round(float(core.S2_D_PLAN_2027[core.OBS_IDX[o]]), 1) for o in core.OBSERVATORIES},
            "historical_mean_duty_w": {o: round(float(ops["hist_mean_w"][o]), 2) for o in core.OBSERVATORIES},
            "weighted_q90_sq_golden": round(gold_comb["weighted_q90_sq"], 2),
            "bb_campaign_cost_m": round(gold_comb["bb_campaign_m"], 2),
            "diagnostics": s2_diag,
            "variants": {
                m: {o: round(S2[m][o], 2) for o in core.OBSERVATORIES}
                for m in v2_list
            },
            "shortcuts": {
                m: {o: round(S2[m][o], 2) for o in core.OBSERVATORIES}
                for m in ("direct", "hurried", "rigorous", "ofs", "plugin", "cutoff", "over")
            },
        },
        # Step 3 complete table
        "step3": {
            "golden_q6_by_obs": {o: round(S3_q6["golden"][o], 2) for o in core.OBSERVATORIES},
            "bands_q6_by_obs": s3_q6_bands,
            "golden_q_matrix": {
                o: [round(float(S3_mat["golden"][core.OBS_IDX[o], k - 1]), 2) for k in range(1, max_q + 1)]
                for o in core.OBSERVATORIES
            },
            "network_by_quarter_golden": net_s3_golden_q,
            "network_by_quarter_hurried": net_s3_hurried_q,
            "network_by_quarter_rigorous": net_s3_rigorous_q,
            "network_q6_golden": net_s3_golden_q[5],
            "network_q7_golden": net_s3_golden_q[6],
            "network_q1_golden": net_s3_golden_q[0],
            "network_q12_golden": net_s3_golden_q[11],
            "diagnostics": s3_diag,
            "variants_q6": {
                m: {o: round(S3_q6[m][o], 2) for o in core.OBSERVATORIES}
                for m in v3_list
            },
            "shortcuts_q6": {
                m: {o: round(S3_q6[m][o], 2) for o in core.OBSERVATORIES}
                for m in ("direct", "hurried", "rigorous", "ofs", "cutoff", "over")
            },
        },
        # Combine cost trajectory across all 11 candidate quarters
        "cost_trajectory": [gold_comb["grid"][q] for q in core.QUARTERS],
        # Routes & shortcuts summary
        "routes_summary": {
            "golden": {"quarter": gold_comb["opt_label"], "cost_m": round(gold_comb["opt_cost_m"], 2)},
            "reflex": {"quarter": r_reflex["opt_label"], "cost_m": round(r_reflex["opt_cost_m"], 2)},
            "rigorous": {"quarter": r_rigorous["opt_label"], "cost_m": round(r_rigorous["opt_cost_m"], 2)},
            "direct": {"quarter": r_direct["opt_label"], "cost_m": round(r_direct["opt_cost_m"], 2)},
            "cutoff": {"quarter": r_cutoff["opt_label"], "cost_m": round(r_cutoff["opt_cost_m"], 2)},
            "generous": {"quarter": r_generous["opt_label"], "cost_m": round(r_generous["opt_cost_m"], 2)},
            "hedge": {"quarter": r_hedge["opt_label"], "cost_m": round(r_hedge["opt_cost_m"], 2)},
            "drop_s1": {"quarter": drop_s1["opt_label"], "cost_m": round(drop_s1["opt_cost_m"], 2)},
            "drop_s2": {"quarter": drop_s2["opt_label"], "cost_m": round(drop_s2["opt_cost_m"], 2)},
            "drop_s3": {"quarter": drop_s3["opt_label"], "cost_m": round(drop_s3["opt_cost_m"], 2)},
            "drop_s12": {"quarter": drop_s12["opt_label"], "cost_m": round(drop_s12["opt_cost_m"], 2)},
            "drop_s13": {"quarter": drop_s13["opt_label"], "cost_m": round(drop_s13["opt_cost_m"], 2)},
            "drop_s23": {"quarter": drop_s23["opt_label"], "cost_m": round(drop_s23["opt_cost_m"], 2)},
            "ofs_s1": {"quarter": ofs_s1["opt_label"], "cost_m": round(ofs_s1["opt_cost_m"], 2)},
            "ofs_s2": {"quarter": ofs_s2["opt_label"], "cost_m": round(ofs_s2["opt_cost_m"], 2)},
            "ofs_s3": {"quarter": ofs_s3["opt_label"], "cost_m": round(ofs_s3["opt_cost_m"], 2)},
        },
        "forcing_perturbations": perturbations,
        "stated_constants": sorted(set(stated_constants)),
    }

    # Build effort.json (v6 rubric aligned row-for-row with DESIGN_NOTE.md ## Results chain & ## Effort test)
    effort_doc = {
        "rubric": "v6",
        "steps": {
            "R1": {
                "title": "Annualized primary spectral-tracker fault hours by originating site",
                "hard": True,
                "share": 25.0,
            },
            "R2": {
                "title": "Planned-schedule structural 90th-percentile broadband pyranometer drift by site",
                "hard": True,
                "share": 25.0,
            },
            "R3": {
                "title": "Quarterly live continuous-time cavity-watchdog dispatches by site",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Multi-archive radiometry conformance",
                "graded_as": "Step-by-Step (ungraded)",
                "figure": "conformed_archive_rows",
                "depends": [],
                "golden": conformed_rows,
                "passes": {
                    "quick": 65700,
                    "careful": conformed_rows,
                    "thorough": conformed_rows,
                },
            },
            {
                "id": "R2",
                "name": "Huasco Bench annualized primary spectral-tracker fault hours",
                "step": "R1",
                "graded_as": "Step 1 result",
                "figure": "s1_huasco_bench_h",
                "depends": ["R1"],
                "golden": figures["s1_huasco_bench_h"],
                "band": s1_bands["Huasco Bench"],
                "precedent": ["L137"],
                "passes": {
                    "quick": round(S1["direct"]["Huasco Bench"], 2),
                    "careful": round(S1["hurried"]["Huasco Bench"], 2),
                    "thorough": figures["s1_huasco_bench_h"],
                },
            },
            {
                "id": "R3",
                "name": "Taltal Bluff annualized primary spectral-tracker fault hours",
                "step": "R1",
                "graded_as": "Step 1 result",
                "figure": "s1_taltal_bluff_h",
                "depends": ["R1"],
                "golden": figures["s1_taltal_bluff_h"],
                "band": s1_bands["Taltal Bluff"],
                "precedent": ["L137"],
                "passes": {
                    "quick": round(S1["direct"]["Taltal Bluff"], 2),
                    "careful": round(S1["hurried"]["Taltal Bluff"], 2),
                    "thorough": figures["s1_taltal_bluff_h"],
                },
            },
            {
                "id": "R4",
                "name": "Atacama Crest planned-schedule 90th-percentile broadband pyranometer drift",
                "step": "R2",
                "graded_as": "Step 2 result",
                "figure": "s2_atacama_crest_q90",
                "depends": ["R1"],
                "golden": figures["s2_atacama_crest_q90"],
                "band": s2_bands["Atacama Crest"],
                "precedent": ["L136"],
                "passes": {
                    "quick": round(S2["direct"]["Atacama Crest"], 2),
                    "careful": round(S2["hurried"]["Atacama Crest"], 2),
                    "thorough": figures["s2_atacama_crest_q90"],
                },
            },
            {
                "id": "R5",
                "name": "Copiapo Mesa planned-schedule 90th-percentile broadband pyranometer drift",
                "step": "R2",
                "graded_as": "Step 2 result",
                "figure": "s2_copiapo_mesa_q90",
                "depends": ["R1"],
                "golden": figures["s2_copiapo_mesa_q90"],
                "band": s2_bands["Copiapo Mesa"],
                "precedent": ["L136"],
                "passes": {
                    "quick": round(S2["direct"]["Copiapo Mesa"], 2),
                    "careful": round(S2["hurried"]["Copiapo Mesa"], 2),
                    "thorough": figures["s2_copiapo_mesa_q90"],
                },
            },
            {
                "id": "R6",
                "name": "Atacama Crest Quarter-6 live cavity-watchdog dispatches",
                "step": "R3",
                "graded_as": "Step 3 result",
                "figure": "s3_atacama_crest_q6",
                "depends": ["R1"],
                "golden": figures["s3_atacama_crest_q6"],
                "band": s3_q6_bands["Atacama Crest"],
                "precedent": ["L132", "L58"],
                "passes": {
                    "quick": round(S3_q6["direct"]["Atacama Crest"], 2),
                    "careful": round(S3_q6["hurried"]["Atacama Crest"], 2),
                    "thorough": figures["s3_atacama_crest_q6"],
                },
            },
            {
                "id": "R7",
                "name": "Taltal Bluff Quarter-6 live cavity-watchdog dispatches",
                "step": "R3",
                "graded_as": "Step 3 result",
                "figure": "s3_taltal_bluff_q6",
                "depends": ["R1"],
                "golden": figures["s3_taltal_bluff_q6"],
                "band": s3_q6_bands["Taltal Bluff"],
                "precedent": ["L132", "L58"],
                "passes": {
                    "quick": round(S3_q6["direct"]["Taltal Bluff"], 2),
                    "careful": round(S3_q6["hurried"]["Taltal Bluff"], 2),
                    "thorough": figures["s3_taltal_bluff_q6"],
                },
            },
            {
                "id": "R8",
                "name": "Optimal network-wide primary reference recalibration campaign quarter",
                "graded_as": "Recommendation",
                "figure": "recommended_quarter",
                "depends": ["R2", "R3", "R4", "R5", "R6", "R7"],
                "golden": opt_label,
                "precedent": ["L137", "L136", "L132", "N24"],
                "passes": {
                    "quick": r_direct["opt_label"],
                    "careful": r_reflex["opt_label"],
                    "thorough": opt_label,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Downstream high-gain spectral receivers alarm earlier and peak higher than quiet slow-ramping upstream cascade origins concealed behind shared synoptic aerosol variation.",
                "rescues": ["R2", "R3"],
            },
            {
                "sentence": "Dome-heater power is raised endogenously during latent condensation episodes while compressing upper-tail dispersion alongside slight mean warming, so structural 90th-percentile drift must be inverted against exogenous battery-reserve variation.",
                "rescues": ["R4", "R5"],
            },
            {
                "sentence": "Live cavity-watchdog dispatches occur on continuous-time threshold crossings between synchronous 4-hour synoptic snapshots of a smooth second-order thermal process rather than on discrete grid transitions.",
                "rescues": ["R6", "R7"],
            },
        ],
        "routes": [
            {"name": "golden (all 3 steps resolved)", "answer": opt_label, "golden": True},
            {"name": "reflex route (NDJSON peak + conditional QuantReg + discrete 4h crossings)", "answer": r_reflex["opt_label"]},
            {"name": "rigorous standard route (earliest alert + textbook 2SLS + discrete AR(2))", "answer": r_rigorous["opt_label"]},
            {"name": "Step 1 dropped alone (NDJSON peak attribution)", "answer": drop_s1["opt_label"]},
            {"name": "Step 2 dropped alone (conditional QuantReg)", "answer": drop_s2["opt_label"]},
            {"name": "Step 3 dropped alone (discrete 4h crossings)", "answer": drop_s3["opt_label"]},
            {"name": "over-corrected generous route", "answer": r_generous["opt_label"]},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": opt_label,
            "reflex_route": {"answer": r_reflex["opt_label"]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "De-synopted own-norm onset attribution of lagged spectral cascades",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L137"],
                    "dropped": {"answer": drop_s1["opt_label"], "results_moved": ["R2", "R3"]},
                    "alone": {"answer": alone_s1["opt_label"], "results_rescued": ["R2", "R3"]},
                },
                {
                    "id": "S2",
                    "name": "Chernozhukov-Hansen IVQR inversion of non-separable scale-shift dome heating",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L136"],
                    "dropped": {"answer": drop_s2["opt_label"], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": alone_s2["opt_label"], "results_rescued": ["R4", "R5"]},
                },
                {
                    "id": "S3",
                    "name": "Smooth CAR(2)/Matern-3/2 spectral-moment Rice continuous-time level crossings",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L132"],
                    "dropped": {"answer": drop_s3["opt_label"], "results_moved": ["R6", "R7"]},
                    "alone": {"answer": alone_s3["opt_label"], "results_rescued": ["R6", "R7"]},
                },
            ],
            "pairs": [
                {"steps": ["R1", "R2"], "answer": drop_s12["opt_label"]},
                {"steps": ["R1", "R3"], "answer": drop_s13["opt_label"]},
                {"steps": ["R2", "R3"], "answer": drop_s23["opt_label"]},
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": opt_label,
            "golden_family": golden_family,
            "shortcuts": [
                {"name": "reflex route", "answer": r_reflex["opt_label"]},
                {"name": "rigorous standard route", "answer": r_rigorous["opt_label"]},
                {"name": "direct historical baseline", "answer": r_direct["opt_label"]},
                {"name": "heuristic cutoff route", "answer": r_cutoff["opt_label"]},
                {"name": "over-corrected generous route", "answer": r_generous["opt_label"]},
                {"name": "hedge route", "answer": r_hedge["opt_label"]},
                {"name": "Step 1 dropped alone", "answer": drop_s1["opt_label"]},
                {"name": "Step 2 dropped alone", "answer": drop_s2["opt_label"]},
                {"name": "Step 3 dropped alone", "answer": drop_s3["opt_label"]},
            ],
            "perturbations": perturbations,
        },
    }

    if write_files:
        with open(WD.FIGURES_JSON, "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(WD.EFFORT_JSON, "w", encoding="utf-8") as fh:
            json.dump(effort_doc, fh, indent=2)
            fh.write("\n")

    return figures, effort_doc


if __name__ == "__main__":
    figs, eff = compute_all(write_files=True)
    print(
        f"Wrote figures.json & effort.json | Call={figs['recommended_quarter']} "
        f"(CLP {figs['cost_optimal_m']:,.2f} M/yr; clears Q6 by {figs['clearance_vs_q6_m']:.2f} M/yr, "
        f"Q8 by {figs['clearance_vs_q8_m']:.2f} M/yr; {figs['n_variants_unanimous']}/{figs['n_variants_battery']} unanimous)"
    )
