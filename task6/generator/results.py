#!/usr/bin/env python3
"""task6/generator/results.py (Architecture 18): Read ONLY cut files in task6/target/, conform
firmware/logger scales and active operating scope per SP-COV-2027, compute all three independent
steps, honest variant batteries, diagnostic closures, wrong routes, forcing perturbations, and emit
task6/generator/figures.json and task6/generator/effort.json from the same computed objects.
"""
import csv
import json
import math
import os
import sqlite3
import sys

import numpy as np
from scipy import optimize, signal, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402

QUARTERS = WD.QUARTERS
C1_MPA = 68.0
TAU_K = 27.0
H_DAYS = 1825.0

_GL_X28, _GL_W28 = np.polynomial.legendre.leggauss(28)
_GL_V28 = 0.5 * (_GL_X28 + 1.0)
_GL_VW28 = 0.5 * _GL_W28
_GL_X16, _GL_W16 = np.polynomial.legendre.leggauss(16)
_GL_V16 = 0.5 * (_GL_X16 + 1.0)
_GL_VW16 = 0.5 * _GL_W16
_GL_X44, _GL_W44 = np.polynomial.legendre.leggauss(44)
_GL_V44 = 0.5 * (_GL_X44 + 1.0)
_GL_VW44 = 0.5 * _GL_W44


def _floor_dec(x, dec):
    f = 10.0 ** dec
    return math.floor(x * f) / f


def _ceil_dec(x, dec):
    f = 10.0 ** dec
    return math.ceil(x * f) / f


def load_archive(target_dir=TARGET_DIR):
    """Read and conform all 6 covenant operational files directly from disk."""
    sched = json.load(open(os.path.join(target_dir, WD.FILES["schedule_json"]), encoding="utf-8"))
    pm_days = {q["quarter"]: float(q["T_PM_days"]) for q in sched["quarters"]}
    season_of_q = {q["quarter"]: q["season_window"] for q in sched["quarters"]}
    n_fleet = int(sched["active_skids_total"])
    c_event_eur_m = float(sched["severe_shutdown_cost_eur"]) / 1_000_000.0
    ceiling_eur_m = float(sched["covenant_ceiling_eur_m"])
    scale_eur_m = n_fleet * c_event_eur_m

    conn = sqlite3.connect(os.path.join(target_dir, WD.FILES["sqlite_db"]))
    cur = conn.cursor()

    fw_map = {}
    for code, fam, d0, d1, div, off, _ in cur.execute("SELECT * FROM sensor_firmware_revisions;"):
        fw_map[code] = {"family": fam, "from": d0, "to": d1, "div": float(div), "off": float(off)}

    bench_rows = cur.execute(
        "SELECT bench_test_id, test_date, test_year, wall_thickness_mm, eddy_current_index, "
        "ultrasonic_atten_index, core_embrittlement_mpa FROM certification_bench ORDER BY bench_test_id;"
    ).fetchall()
    Y_cal = np.array([r[6] for r in bench_rows], dtype=float)
    W_cal = np.array([r[3] for r in bench_rows], dtype=float)
    Z_cal = np.array([[r[4], r[5]] for r in bench_rows], dtype=float)
    yr_cal = np.array([r[2] for r in bench_rows], dtype=int)

    skid_rows = cur.execute(
        "SELECT skid_id, plant_site, commission_year, operating_pressure_bar, duty_cycle_pct, "
        "load_stress_index FROM skid_register ORDER BY skid_id;"
    ).fetchall()
    conn.close()

    skid_to_idx = {r[0]: i for i, r in enumerate(skid_rows)}
    x_skid = np.array([r[5] for r in skid_rows], dtype=float)
    skid_sites = [r[1] for r in skid_rows]

    # Field inline inspections CSV (conform FW-3.2 tenth-unit scaling on eddy_current_index)
    field_by_q = {q: {"W": [], "Z": [], "Z_raw": []} for q in QUARTERS}
    n_field_tot = 0
    n_field_fw32 = 0
    with open(os.path.join(target_dir, WD.FILES["field_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_field_tot += 1
            q = row["target_quarter"]
            fw = row["firmware_rev"]
            div = fw_map[fw]["div"]
            if div != 1.0:
                n_field_fw32 += 1
            z1_raw = float(row["eddy_current_index"])
            z2_raw = float(row["ultrasonic_atten_index"])
            w_val = float(row["wall_thickness_mm"])
            field_by_q[q]["W"].append(w_val)
            field_by_q[q]["Z"].append([z1_raw / div, z2_raw])
            field_by_q[q]["Z_raw"].append([z1_raw, z2_raw])
    for q in QUARTERS:
        field_by_q[q]["W"] = np.array(field_by_q[q]["W"], dtype=float)
        field_by_q[q]["Z"] = np.array(field_by_q[q]["Z"], dtype=float)
        field_by_q[q]["Z_raw"] = np.array(field_by_q[q]["Z_raw"], dtype=float)

    # Seal replacement lifecycle CSV
    uid_l, dur_l, evt_l, sp_l, t0_l = [], [], [], [], []
    with open(os.path.join(target_dir, WD.FILES["seals_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            uid_l.append(skid_to_idx[row["skid_id"]])
            dur_l.append(float(row["duration_days"]))
            evt_l.append(int(row["failure_event"]))
            sp_l.append(int(row["spell_number"]))
            # Exact elapsed days since 2022-01-01 from install_date
            y, m, d = map(int, row["install_date"].split("-"))
            import datetime as _dt
            t0_l.append(float((_dt.date(y, m, d) - _dt.date(2022, 1, 1)).days))
    s2 = {
        "x_skid": x_skid,
        "uid": np.array(uid_l, dtype=int),
        "dur": np.array(dur_l, dtype=float),
        "evt": np.array(evt_l, dtype=int),
        "spell": np.array(sp_l, dtype=int),
        "t_start": np.array(t0_l, dtype=float),
    }

    # Ambient idle circulation TSV
    q_by_sw = {v: k for k, v in season_of_q.items()}
    s3 = {q: {"T_idle": [], "B_idle": [], "yr_idle": [], "T_act": [], "W_act": [], "yr_act": [], "W_act_all": [], "T_act_all": []} for q in QUARTERS}
    n_idle_tot = 0
    with open(os.path.join(target_dir, WD.FILES["idle_tsv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            n_idle_tot += 1
            q = q_by_sw[row["season_window"]]
            s3[q]["T_idle"].append(float(row["intake_water_celsius"]))
            s3[q]["B_idle"].append(float(row["idle_delta_t_k"]))
            s3[q]["yr_idle"].append(int(row["obs_year"]))

    # Active thermal telemetry CSV (conform GEN-1 offset; exclude blank/zero active_load_mw outages)
    n_act_raw = 0
    n_act_outage = 0
    n_act_gen1 = 0
    with open(os.path.join(target_dir, WD.FILES["active_csv"]), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            n_act_raw += 1
            q = q_by_sw[row["season_window"]]
            off = fw_map[row["logger_gen"]]["off"]
            w_val = float(row["active_delta_t_raw"]) - off
            t_val = float(row["intake_water_celsius"])
            s3[q]["W_act_all"].append(w_val)
            s3[q]["T_act_all"].append(t_val)
            ld_str = (row["active_load_mw"] or "").strip()
            if not ld_str or float(ld_str) <= 0.0:
                n_act_outage += 1
                continue
            if off != 0.0:
                n_act_gen1 += 1
            s3[q]["T_act"].append(t_val)
            s3[q]["W_act"].append(w_val)
            s3[q]["yr_act"].append(int(row["obs_year"]))

    for q in QUARTERS:
        for k in list(s3[q]):
            s3[q][k] = np.array(s3[q][k], dtype=int if "yr" in k else float)

    audit = {
        "bench_rows": len(bench_rows),
        "skid_count": len(skid_rows),
        "field_rows": n_field_tot,
        "field_fw32_rows": n_field_fw32,
        "seal_spells": len(dur_l),
        "seal_failures": int(sum(evt_l)),
        "idle_rows": n_idle_tot,
        "active_raw_rows": n_act_raw,
        "active_outage_excluded": n_act_outage,
        "active_operating_rows": n_act_raw - n_act_outage,
        "active_gen1_conformed": n_act_gen1,
        "field_by_quarter": {q: int(len(field_by_q[q]["W"])) for q in QUARTERS},
        "idle_by_quarter": {q: int(len(s3[q]["B_idle"])) for q in QUARTERS},
        "active_by_quarter": {q: int(len(s3[q]["W_act"])) for q in QUARTERS},
        "skids_by_site": {s: int(sum(1 for x in skid_sites if x == s)) for s, _ in WD.SITES},
    }
    return {
        "pm_days": pm_days, "n_fleet": n_fleet, "c_event_eur_m": c_event_eur_m,
        "ceiling_eur_m": ceiling_eur_m, "scale_eur_m": scale_eur_m,
        "s1": {"Y_cal": Y_cal, "W_cal": W_cal, "Z_cal": Z_cal, "yr_cal": yr_cal, "field": field_by_q},
        "s2": s2, "s3": s3, "audit": audit,
    }


# ===================== STEP 1 =====================
def _fit_s1_fwd(Y_cal, W_cal, Z_cal, huber_c=None):
    X = np.column_stack([np.ones(len(Y_cal)), Y_cal, W_cal])
    B = np.linalg.lstsq(X, Z_cal, rcond=None)[0]
    if huber_c is not None:
        for _ in range(6):
            res = Z_cal - X @ B
            mad = np.median(np.abs(res), axis=0) * 1.4826 + 1e-6
            d = np.sqrt(np.mean((res / mad) ** 2, axis=1))
            wt = np.where(d <= huber_c, 1.0, huber_c / d)
            B = np.linalg.lstsq(X * wt[:, None], Z_cal * wt[:, None], rcond=None)[0]
    res = Z_cal - X @ B
    S = (res.T @ res) / (len(Y_cal) - 3)
    return B[0], B[1], B[2], S


def _s1_gls(Z, W, a, b, g, S):
    S_inv = np.linalg.inv(S)
    v_eff = 1.0 / float(b @ S_inv @ b)
    adj = Z - a[None, :] - np.outer(W, g)
    T = (adj @ S_inv @ b) * v_eff
    return T, v_eff


def _s1_deconv_norm(T, v_eff):
    mu = float(np.mean(T))
    sd = math.sqrt(max(1e-4, float(np.var(T, ddof=1)) - v_eff))
    return float(1.0 - stats.norm.cdf((C1_MPA - mu) / sd)), mu, sd


def _s1_deconv_gmm(T, v_eff, n_comp=2):
    mu0 = float(np.mean(T))
    sd0 = math.sqrt(max(4.0, float(np.var(T, ddof=1)) - v_eff))
    if n_comp == 2:
        w = np.array([0.55, 0.45])
        mus = np.array([mu0 - 0.5 * sd0, mu0 + 0.5 * sd0])
        vars_y = np.array([0.7 * sd0 ** 2, 0.7 * sd0 ** 2])
    else:
        w = np.array([0.33, 0.34, 0.33])
        mus = np.array([mu0 - 0.7 * sd0, mu0, mu0 + 0.7 * sd0])
        vars_y = np.array([0.55 * sd0 ** 2, 0.55 * sd0 ** 2, 0.55 * sd0 ** 2])
    for _ in range(80):
        tot_v = vars_y + v_eff
        logp = np.log(np.maximum(w, 1e-12))[None, :] - 0.5 * (
            np.log(2.0 * math.pi * tot_v)[None, :] + ((T[:, None] - mus[None, :]) ** 2) / tot_v[None, :]
        )
        m = np.max(logp, axis=1, keepdims=True)
        resp = np.exp(logp - m)
        resp /= np.sum(resp, axis=1, keepdims=True)
        nk = np.sum(resp, axis=0) + 1e-12
        w = nk / len(T)
        shrink = vars_y / (vars_y + v_eff)
        m_post = mus[None, :] + shrink[None, :] * (T[:, None] - mus[None, :])
        v_post = vars_y * v_eff / (vars_y + v_eff)
        mus = np.sum(resp * m_post, axis=0) / nk
        vars_y = np.maximum(4.0, np.sum(resp * ((m_post - mus[None, :]) ** 2 + v_post[None, :]), axis=0) / nk)
    return float(np.sum(w * (1.0 - stats.norm.cdf((C1_MPA - mus) / np.sqrt(vars_y)))))


def _s1_deconv_skewnorm(T, v_eff):
    mu0 = float(np.mean(T))
    sd0 = math.sqrt(max(4.0, float(np.var(T, ddof=1)) - v_eff))
    hist_c, edges = np.histogram(T, bins=120, range=(0.0, 130.0))
    mids = 0.5 * (edges[:-1] + edges[1:])
    y_grid = np.linspace(15.0, 115.0, 161)
    dy = y_grid[1] - y_grid[0]
    K = stats.norm.pdf(mids[:, None], loc=y_grid[None, :], scale=math.sqrt(v_eff)) * dy

    def nll(p):
        loc, lsc, a = p
        sc = math.exp(lsc)
        if sc < 2.0 or sc > 25.0 or abs(a) > 6.0:
            return 1e12
        fy = stats.skewnorm.pdf(y_grid, a, loc=loc, scale=sc)
        ft = np.maximum(K @ fy, 1e-15)
        return -float(np.sum(hist_c * np.log(ft)))

    res = optimize.minimize(nll, [mu0, math.log(sd0), 0.0], method="Nelder-Mead", options={"maxiter": 500})
    return float(1.0 - stats.skewnorm.cdf(C1_MPA, res.x[2], loc=res.x[0], scale=math.exp(res.x[1])))


def solve_step1(s1):
    Y_cal, W_cal, Z_cal, yr_cal = s1["Y_cal"], s1["W_cal"], s1["Z_cal"], s1["yr_cal"]
    w_bar = float(np.mean(W_cal))
    a_h, b_h, g_h, S_h = _fit_s1_fwd(Y_cal, W_cal, Z_cal)
    a_r, b_r, g_r, S_r = _fit_s1_fwd(Y_cal, W_cal, Z_cal, huber_c=1.5)
    a_h2, b_h2, g_h2, S_h2 = _fit_s1_fwd(Y_cal, W_cal, Z_cal, huber_c=2.0)

    X_fwd = np.column_stack([np.ones(len(Y_cal)), Y_cal, W_cal])
    b_z1 = np.linalg.lstsq(X_fwd, Z_cal[:, 0], rcond=None)[0]
    b_z2 = np.linalg.lstsq(X_fwd, Z_cal[:, 1], rcond=None)[0]

    wc = W_cal - w_bar
    X_fwq = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc, wc ** 2])
    B_fwq = np.linalg.lstsq(X_fwq, Z_cal, rcond=None)[0]
    res_fwq = Z_cal - X_fwq @ B_fwq
    S_fwq = (res_fwq.T @ res_fwq) / (len(Y_cal) - 4)

    X_fwc = np.column_stack([np.ones(len(Y_cal)), Y_cal, wc, wc ** 2, wc ** 3])
    B_fwc = np.linalg.lstsq(X_fwc, Z_cal, rcond=None)[0]
    res_fwc = Z_cal - X_fwc @ B_fwc
    S_fwc = (res_fwc.T @ res_fwc) / (len(Y_cal) - 5)

    X_fwy = np.column_stack([np.ones(len(Y_cal)), Y_cal, W_cal, (yr_cal == 2025).astype(float), (yr_cal == 2026).astype(float)])
    B_fwy = np.linalg.lstsq(X_fwy, Z_cal, rcond=None)[0]
    res_fwy = Z_cal - X_fwy @ B_fwy
    S_fwy = (res_fwy.T @ res_fwy) / (len(Y_cal) - 5)

    # Discriminative calibration models on bench
    X_cal = np.column_stack([np.ones(len(Y_cal)), Z_cal, W_cal - w_bar])
    b_ols = np.linalg.lstsq(X_cal, Y_cal, rcond=None)[0]
    res_ols = Y_cal - X_cal @ b_ols
    sd_ols = float(np.std(res_ols, ddof=4))
    yb = (Y_cal > C1_MPA).astype(float)
    w_log = optimize.minimize(
        lambda w: float(np.sum(np.logaddexp(0.0, X_cal @ w) - yb * (X_cal @ w))),
        np.zeros(4), method="BFGS"
    ).x
    X_cal_q = np.column_stack([np.ones(len(Y_cal)), Z_cal, Z_cal ** 2 / 100.0, (Z_cal[:, 0] * Z_cal[:, 1]) / 100.0, W_cal - w_bar])
    w_log_q = optimize.minimize(
        lambda w: float(np.sum(np.logaddexp(0.0, X_cal_q @ w) - yb * (X_cal_q @ w)) + 0.01 * np.sum(w[1:] ** 2)),
        np.zeros(7), method="BFGS"
    ).x

    T_cal, v_eff_cal = _s1_gls(Z_cal, W_cal, a_h, b_h, g_h, S_h)
    bench_r2 = 1.0 - float(np.var(res_ols)) / float(np.var(Y_cal))
    bench_rmse_ols = math.sqrt(float(np.mean(res_ols ** 2)))
    bench_rmse_inv = math.sqrt(float(np.mean((Y_cal - T_cal) ** 2)))

    variant_names = [
        "gls_normal_deconv", "joint_2d_gaussian_mle", "huber15_fwd_deconv", "huber20_fwd_deconv",
        "equal_weight_corr_deconv", "quad_wall_fwd_deconv", "cubic_wall_fwd_deconv",
        "bench_year_fe_deconv", "median_wall_strat_deconv", "tertile_wall_strat_deconv",
        "gmm2_em_deconv", "gmm3_em_deconv", "skewnorm_conv_deconv",
    ]

    golden, mu_est, sd_est, obs_t_sd = {}, {}, {}, {}
    variants = {q: {} for q in QUARTERS}
    routes = {r: {} for r in ("direct", "rigorous", "disc_ols_int", "disc_logit", "disc_ols_emp", "inv_emp", "cov_ipw")}
    closure = {"golden": 0.0, "disc_ols_int": 0.0, "disc_logit": 0.0, "inv_emp": 0.0}
    closure_by_q = {}

    for q in QUARTERS:
        Z_f = s1["field"][q]["Z"]
        W_f = s1["field"][q]["W"]
        T_f, v_eff = _s1_gls(Z_f, W_f, a_h, b_h, g_h, S_h)
        p_g, mu_g, sd_g = _s1_deconv_norm(T_f, v_eff)
        golden[q] = p_g
        mu_est[q] = mu_g
        sd_est[q] = sd_g
        obs_t_sd[q] = float(np.std(T_f, ddof=1))

        # Joint 2D Gaussian MLE directly on (Z1, Z2 | W)
        adj_f = Z_f - a_h[None, :] - np.outer(W_f, g_h)
        def nll_2d(p):
            mu, lsd = p
            sy2 = math.exp(2.0 * lsd)
            C = S_h + sy2 * np.outer(b_h, b_h)
            sign, ld = np.linalg.slogdet(C)
            if sign <= 0:
                return 1e12
            Cinv = np.linalg.inv(C)
            diff = adj_f - mu * b_h[None, :]
            return 0.5 * (len(Z_f) * ld + float(np.sum((diff @ Cinv) * diff)))
        r2d = optimize.minimize(nll_2d, [mu_g, math.log(sd_g)], method="Nelder-Mead")
        p_2d = float(1.0 - stats.norm.cdf((C1_MPA - r2d.x[0]) / math.exp(r2d.x[1])))

        T_r, v_r = _s1_gls(Z_f, W_f, a_r, b_r, g_r, S_r)
        T_h2, v_h2 = _s1_gls(Z_f, W_f, a_h2, b_h2, g_h2, S_h2)
        T_1 = (Z_f[:, 0] - b_z1[0] - b_z1[2] * W_f) / b_z1[1]
        T_2 = (Z_f[:, 1] - b_z2[0] - b_z2[2] * W_f) / b_z2[1]
        T_eq = 0.5 * (T_1 + T_2)
        v_eq = float(0.25 * (S_h[0, 0] / (b_z1[1] ** 2) + S_h[1, 1] / (b_z2[1] ** 2) + 2.0 * S_h[0, 1] / (b_z1[1] * b_z2[1])))

        wf_c = W_f - w_bar
        S_fwq_inv = np.linalg.inv(S_fwq)
        v_fwq = 1.0 / float(B_fwq[1] @ S_fwq_inv @ B_fwq[1])
        adj_q = Z_f - B_fwq[0][None, :] - np.outer(wf_c, B_fwq[2]) - np.outer(wf_c ** 2, B_fwq[3])
        T_fwq = (adj_q @ S_fwq_inv @ B_fwq[1]) * v_fwq

        S_fwc_inv = np.linalg.inv(S_fwc)
        v_fwc = 1.0 / float(B_fwc[1] @ S_fwc_inv @ B_fwc[1])
        adj_c = Z_f - B_fwc[0][None, :] - np.outer(wf_c, B_fwc[2]) - np.outer(wf_c ** 2, B_fwc[3]) - np.outer(wf_c ** 3, B_fwc[4])
        T_fwc = (adj_c @ S_fwc_inv @ B_fwc[1]) * v_fwc

        S_fwy_inv = np.linalg.inv(S_fwy)
        v_fwy = 1.0 / float(B_fwy[1] @ S_fwy_inv @ B_fwy[1])
        p25 = float(np.mean(yr_cal == 2025))
        p26 = float(np.mean(yr_cal == 2026))
        adj_y = Z_f - (B_fwy[0] + p25 * B_fwy[3] + p26 * B_fwy[4])[None, :] - np.outer(W_f, B_fwy[2])
        T_fwy = (adj_y @ S_fwy_inv @ B_fwy[1]) * v_fwy

        med_w = float(np.median(W_f))
        p_strat = 0.5 * (_s1_deconv_norm(T_f[W_f <= med_w], v_eff)[0] + _s1_deconv_norm(T_f[W_f > med_w], v_eff)[0])
        q1_w, q2_w = np.quantile(W_f, [1.0 / 3.0, 2.0 / 3.0])
        p_tert = (_s1_deconv_norm(T_f[W_f <= q1_w], v_eff)[0]
                  + _s1_deconv_norm(T_f[(W_f > q1_w) & (W_f <= q2_w)], v_eff)[0]
                  + _s1_deconv_norm(T_f[W_f > q2_w], v_eff)[0]) / 3.0

        vals = [
            p_g, p_2d, _s1_deconv_norm(T_r, v_r)[0], _s1_deconv_norm(T_h2, v_h2)[0],
            _s1_deconv_norm(T_eq, v_eq)[0], _s1_deconv_norm(T_fwq, v_fwq)[0], _s1_deconv_norm(T_fwc, v_fwc)[0],
            _s1_deconv_norm(T_fwy, v_fwy)[0], p_strat, p_tert,
            _s1_deconv_gmm(T_f, v_eff, 2), _s1_deconv_gmm(T_f, v_eff, 3), _s1_deconv_skewnorm(T_f, v_eff),
        ]
        variants[q] = dict(zip(variant_names, vals))

        X_f = np.column_stack([np.ones(len(Z_f)), Z_f, W_f - w_bar])
        X_fq = np.column_stack([np.ones(len(Z_f)), Z_f, Z_f ** 2 / 100.0, (Z_f[:, 0] * Z_f[:, 1]) / 100.0, W_f - w_bar])
        yh = X_f @ b_ols
        routes["direct"][q] = float(np.mean(0.5 * (Z_f[:, 0] + Z_f[:, 1]) > C1_MPA))
        routes["disc_ols_emp"][q] = float(np.mean(yh > C1_MPA))
        routes["disc_ols_int"][q] = float(np.mean(1.0 - stats.norm.cdf((C1_MPA - yh) / sd_ols)))
        routes["disc_logit"][q] = float(np.mean(special.expit(X_f @ w_log)))
        routes["rigorous"][q] = float(np.mean(special.expit(X_fq @ w_log_q)))
        routes["inv_emp"][q] = float(np.mean(T_f > C1_MPA))

        mu_zb, cov_zb = np.mean(Z_cal, axis=0), np.cov(Z_cal.T)
        mu_zf, cov_zf = np.mean(Z_f, axis=0), np.cov(Z_f.T)
        lw = stats.multivariate_normal.logpdf(Z_cal, mu_zf, cov_zf) - stats.multivariate_normal.logpdf(Z_cal, mu_zb, cov_zb)
        lw = np.clip(lw - np.max(lw), -30.0, 0.0)
        wt_cs = np.exp(lw); wt_cs /= np.sum(wt_cs)
        routes["cov_ipw"][q] = float(np.sum(wt_cs * yb))

        obs_z_mean = np.mean(Z_f - np.outer(W_f, g_h), axis=0)
        pred_z_gold = a_h + b_h * mu_g
        pred_z_ols = a_h + b_h * float(np.mean(yh))
        pred_z_cs = a_h + b_h * float(np.sum(wt_cs * Y_cal))
        pred_t_sd_gold = math.sqrt(sd_g ** 2 + v_eff)
        pred_t_sd_inv = math.sqrt(obs_t_sd[q] ** 2 + v_eff)
        eg = float(np.sum((pred_z_gold - obs_z_mean) ** 2)) + (pred_t_sd_gold - obs_t_sd[q]) ** 2
        eo = float(np.sum((pred_z_ols - obs_z_mean) ** 2))
        ec = float(np.sum((pred_z_cs - obs_z_mean) ** 2))
        ei = (pred_t_sd_inv - obs_t_sd[q]) ** 2
        closure["golden"] += eg
        closure["disc_ols_int"] += eo
        closure["disc_logit"] += ec
        closure["inv_emp"] += ei
        closure_by_q[q] = {
            "obs_z1_adj": float(obs_z_mean[0]), "obs_z2_adj": float(obs_z_mean[1]),
            "pred_z1_gold": float(pred_z_gold[0]), "pred_z2_gold": float(pred_z_gold[1]),
            "pred_z1_ols": float(pred_z_ols[0]), "pred_z2_ols": float(pred_z_ols[1]),
            "obs_t_sd": obs_t_sd[q], "pred_t_sd_inv": pred_t_sd_inv,
        }

    for k in closure:
        closure[k] = math.sqrt(closure[k] / 8.0)

    return {
        "golden": golden, "variants": variants, "variant_names": variant_names,
        "routes": routes, "closure": closure, "closure_by_q": closure_by_q,
        "params": {
            "alpha": [float(a_h[0]), float(a_h[1])], "beta": [float(b_h[0]), float(b_h[1])],
            "gamma_w": [float(g_h[0]), float(g_h[1])],
            "sigma": [[float(S_h[0, 0]), float(S_h[0, 1])], [float(S_h[1, 0]), float(S_h[1, 1])]],
            "v_eff": float(v_eff_cal), "sd_eff": math.sqrt(float(v_eff_cal)),
            "bench_r2": bench_r2, "bench_rmse_ols": bench_rmse_ols, "bench_rmse_inv": bench_rmse_inv,
            "mu_est": mu_est, "sd_est": sd_est, "obs_t_sd": obs_t_sd,
            "bench_y_min": float(np.min(Y_cal)), "bench_y_max": float(np.max(Y_cal)),
        },
    }


# ===================== STEP 2 =====================
def _ren_gw(T_days, k, lam0, bx, theta, x_skid, n_q=400, gl_v=_GL_V28, gl_vw=_GL_VW28):
    a = 1.0 / theta
    uq = (np.arange(1, n_q + 1) - 0.5) / float(n_q)
    zs = stats.gamma.ppf(uq, a=a, scale=1.0 / a)
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    mult = np.outer(zs, np.exp(bx * xq)).ravel() * ((T_days / lam0) ** k)
    vk = gl_v ** k
    denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ gl_vw)
    return 365.0 * float(np.mean((1.0 - np.exp(-mult)) / denom))


def _ren_eb(T_days, k, lam0, bx, theta, x_skid, d_u, H_u):
    a = 1.0 / theta
    base = (T_days / lam0) ** k
    vk = _GL_V28 ** k
    uq = (np.arange(1, 41) - 0.5) / 40.0
    ex = np.exp(bx * x_skid)
    rates = np.empty(len(x_skid))
    for d_val in np.unique(d_u):
        idx = np.where(d_u == d_val)[0]
        g_q = stats.gamma.ppf(uq, a=a + d_val, scale=1.0)
        scale_i = (ex[idx] * base) / (a + H_u[idx])
        m_flat = np.outer(scale_i, g_q).ravel()
        r_flat = 365.0 * (1.0 - np.exp(-m_flat)) / (T_days * (np.exp(-m_flat[:, None] * vk[None, :]) @ _GL_VW28))
        rates[idx] = np.mean(r_flat.reshape(len(idx), 40), axis=1)
    return float(np.mean(rates))


def _ren_hs(T_days, k, r_nodes, w_nodes, bx, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    vk = _GL_V28 ** k
    tot = 0.0
    for rn, wn in zip(r_nodes, w_nodes):
        mult = rn * np.exp(bx * xq) * (T_days ** k)
        denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ _GL_VW28)
        tot += wn * float(np.mean(365.0 * (1.0 - np.exp(-mult)) / denom))
    return tot


def _ren_marg_burr(T_days, k, lam0, bx, theta, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    ex = np.exp(bx * xq)
    u_vec = T_days * _GL_V28
    rates = []
    for e_val in ex:
        s_u = (1.0 + theta * e_val * ((u_vec / lam0) ** k)) ** (-1.0 / theta)
        s_T = (1.0 + theta * e_val * ((T_days / lam0) ** k)) ** (-1.0 / theta)
        rates.append(365.0 * (1.0 - s_T) / float(T_days * np.sum(s_u * _GL_VW28)))
    return float(np.mean(rates))


def _ren_homog_weib(T_days, k, lam0, bx, x_skid):
    xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
    mult = np.exp(bx * xq) * ((T_days / lam0) ** k)
    vk = _GL_V28 ** k
    denom = T_days * (np.exp(-mult[:, None] * vk[None, :]) @ _GL_VW28)
    return 365.0 * float(np.mean((1.0 - np.exp(-mult)) / denom))


def _fit_gw(uid, dur, evt, x_skid, use_cov=True):
    n_u = len(x_skid)
    d_u = np.bincount(uid, weights=evt, minlength=n_u)
    n_fail = int(evt.sum())
    sum_logt = float(np.sum(np.log(dur[evt == 1])))
    x_sp = x_skid[uid]
    sum_x_fail = float(np.sum(x_sp[evt == 1]))

    def nll(p):
        k = math.exp(p[0]); lam = math.exp(p[1]); th = math.exp(p[2])
        bx = p[3] if use_cov else 0.0
        if k < 0.3 or k > 8.0 or th < 1e-4 or th > 15.0 or abs(bx) > 4.0:
            return 1e15
        a = 1.0 / th
        tk = ((dur / lam) ** k) * np.exp(bx * x_sp)
        H_u = np.bincount(uid, weights=tk, minlength=n_u)
        ll = (
            n_fail * (math.log(k) - k * math.log(lam)) + (k - 1.0) * sum_logt + bx * sum_x_fail
            + n_u * (a * math.log(a) - special.gammaln(a))
            + float(np.sum(special.gammaln(a + d_u) - (a + d_u) * np.log(a + H_u)))
        )
        return -ll

    init = [math.log(2.2), math.log(280.0), math.log(1.8)] + ([0.5] if use_cov else [])
    res = optimize.minimize(nll, init, method="Nelder-Mead", options={"maxiter": 2500})
    k, lam, th = math.exp(res.x[0]), math.exp(res.x[1]), math.exp(res.x[2])
    bx = float(res.x[3]) if use_cov else 0.0
    tk = ((dur / lam) ** k) * np.exp(bx * x_sp)
    H_u = np.bincount(uid, weights=tk, minlength=n_u)
    return k, lam, th, bx, float(res.fun), d_u, H_u


def solve_step2(s2, pm_days):
    uid, dur, evt, spell, x_skid = s2["uid"], s2["dur"], s2["evt"], s2["spell"], s2["x_skid"]
    n_u = len(x_skid)
    x_sp = x_skid[uid]
    d_u = np.bincount(uid, weights=evt, minlength=n_u)
    n_fail = int(evt.sum())
    sum_logt = float(np.sum(np.log(dur[evt == 1])))
    sum_x_fail = float(np.sum(x_sp[evt == 1]))

    k_g, lam_g, th_g, bx_g, nll_g, d_u_g, H_u_g = _fit_gw(uid, dur, evt, x_skid, use_cov=True)
    k_nc, lam_nc, th_nc, _, nll_nc, _, _ = _fit_gw(uid, dur, evt, x_skid, use_cov=False)

    def fit_hs(M, use_cov=True):
        def obj(p):
            k = math.exp(p[0]); bx = p[1] if use_cov else 0.0
            if k < 0.3 or k > 8.0 or abs(bx) > 4.0:
                return 1e15
            off = 2 if use_cov else 1
            log_r = p[off:off + M]
            lg = np.concatenate([[0.0], p[off + M:off + 2 * M - 1]])
            lg -= np.max(lg)
            w = np.exp(lg); w /= w.sum()
            tk = (dur ** k) * (np.exp(bx * x_sp) if use_cov else 1.0)
            H_u = np.bincount(uid, weights=tk, minlength=n_u)
            r = np.exp(log_r)
            lm = d_u[:, None] * log_r[None, :] - H_u[:, None] * r[None, :]
            m = np.max(lm, axis=1)
            marg = m + np.log(np.sum(np.exp(lm - m[:, None]) * w[None, :], axis=1))
            return -(n_fail * math.log(k) + (k - 1.0) * sum_logt + bx * sum_x_fail + float(np.sum(marg)))
        qs = np.geomspace(0.04, 5.5, M)
        init = ([math.log(k_g), bx_g] if use_cov else [math.log(k_nc)]) + [math.log(q / (lam_g ** k_g)) for q in qs] + [0.0] * (M - 1)
        res = optimize.minimize(obj, init, method="BFGS", options={"maxiter": 300})
        k = math.exp(res.x[0]); bx = float(res.x[1]) if use_cov else 0.0
        off = 2 if use_cov else 1
        r = np.exp(res.x[off:off + M])
        lg = np.concatenate([[0.0], res.x[off + M:off + 2 * M - 1]])
        lg -= np.max(lg)
        w = np.exp(lg); w /= w.sum()
        return k, bx, r, w, float(res.fun)

    k_hs4, bx_hs4, r_hs4, w_hs4, nll_hs4 = fit_hs(4, True)
    k_hs5, bx_hs5, r_hs5, w_hs5, nll_hs5 = fit_hs(5, True)
    k_hs6, bx_hs6, r_hs6, w_hs6, nll_hs6 = fit_hs(6, True)
    k_hs7, bx_hs7, r_hs7, w_hs7, nll_hs7 = fit_hs(7, True)
    k_hs5u, _, r_hs5u, w_hs5u, _ = fit_hs(5, False)

    m_1460 = s2["t_start"] < 1460.0
    dur_4y = np.minimum(dur[m_1460], 1460.0 - s2["t_start"][m_1460])
    evt_4y = np.where(s2["t_start"][m_1460] + dur[m_1460] < 1460.0, evt[m_1460], 0)
    k_4y, lam_4y, th_4y, bx_4y, _, _, _ = _fit_gw(uid[m_1460], dur_4y, evt_4y, x_skid, use_cov=True)

    med_x = float(np.median(x_skid))
    lo_idx = np.where(x_skid <= med_x)[0]; hi_idx = np.where(x_skid > med_x)[0]
    lo_map = {u: j for j, u in enumerate(lo_idx)}; hi_map = {u: j for j, u in enumerate(hi_idx)}
    m_lo = np.isin(uid, lo_idx); m_hi = np.isin(uid, hi_idx)
    k_lo, lam_lo, th_lo, _, _, _, _ = _fit_gw(np.array([lo_map[u] for u in uid[m_lo]]), dur[m_lo], evt[m_lo], x_skid[lo_idx], use_cov=False)
    k_hi, lam_hi, th_hi, _, _, _, _ = _fit_gw(np.array([hi_map[u] for u in uid[m_hi]]), dur[m_hi], evt[m_hi], x_skid[hi_idx], use_cov=False)

    x2_sp = x_sp ** 2
    sum_x2_fail = float(np.sum(x2_sp[evt == 1]))
    def nll_gw2(p):
        k, lam, th, b1, b2 = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3], p[4]
        if k < 0.3 or k > 8.0 or th < 1e-4 or th > 15.0 or abs(b1) > 4.0 or abs(b2) > 2.0:
            return 1e15
        a = 1.0 / th
        tk = ((dur / lam) ** k) * np.exp(b1 * x_sp + b2 * x2_sp)
        H_u = np.bincount(uid, weights=tk, minlength=n_u)
        return -(n_fail * (math.log(k) - k * math.log(lam)) + (k - 1.0) * sum_logt + b1 * sum_x_fail + b2 * sum_x2_fail
                 + n_u * (a * math.log(a) - special.gammaln(a))
                 + float(np.sum(special.gammaln(a + d_u) - (a + d_u) * np.log(a + H_u))))
    r_gw2 = optimize.minimize(nll_gw2, [math.log(k_g), math.log(lam_g), math.log(th_g), bx_g, 0.0], method="Nelder-Mead", options={"maxiter": 2000})
    k_q2, lam_q2, th_q2, b1_q2, b2_q2 = math.exp(r_gw2.x[0]), math.exp(r_gw2.x[1]), math.exp(r_gw2.x[2]), float(r_gw2.x[3]), float(r_gw2.x[4])

    def fit_marg_burr(d_arr, e_arr, x_arr):
        def obj(p):
            k, lam, th, bx = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3]
            if k < 0.2 or k > 10.0 or th < 1e-4 or th > 20.0 or abs(bx) > 4.0:
                return 1e15
            ex = np.exp(bx * x_arr)
            u = ex * ((d_arr / lam) ** k)
            logS = -(1.0 / th) * np.log1p(th * u)
            logh = math.log(k / lam) + bx * x_arr + (k - 1.0) * np.log(d_arr / lam) - np.log1p(th * u)
            return -float(np.sum(e_arr * logh + logS))
        r = optimize.minimize(obj, [math.log(2.0), math.log(250.0), math.log(1.5), 0.4], method="Nelder-Mead", options={"maxiter": 2500})
        return math.exp(r.x[0]), math.exp(r.x[1]), math.exp(r.x[2]), float(r.x[3]), float(r.fun)

    k_pb, lam_pb, th_pb, bx_pb, nll_pb = fit_marg_burr(dur, evt, x_sp)
    m1 = (spell == 1)
    k_b1, lam_b1, th_b1, bx_b1, nll_b1 = fit_marg_burr(dur[m1], evt[m1], x_sp[m1])

    def nll_hw(p):
        k, lam, bx = math.exp(p[0]), math.exp(p[1]), p[2]
        if k < 0.2 or k > 8.0 or abs(bx) > 4.0:
            return 1e15
        u = np.exp(bx * x_sp) * ((dur / lam) ** k)
        return -float(np.sum(evt * (math.log(k / lam) + bx * x_sp + (k - 1.0) * np.log(dur / lam)) - u))
    r_hw = optimize.minimize(nll_hw, [math.log(1.2), math.log(300.0), 0.3], method="Nelder-Mead")
    k_hw, lam_hw, bx_hw, nll_hw_val = math.exp(r_hw.x[0]), math.exp(r_hw.x[1]), float(r_hw.x[2]), float(r_hw.fun)
    emp_rtf = float(evt.sum() / (n_u * H_DAYS / 365.0))

    variant_names = [
        "gamma_weibull_frailty_gl28", "eb_posterior_gamma_weibull", "gamma_weibull_frailty_q800",
        "gamma_weibull_frailty_gl16", "gamma_weibull_frailty_gl44", "unadj_gamma_weibull_frailty",
        "heckman_singer_4pt", "heckman_singer_5pt", "heckman_singer_6pt", "heckman_singer_7pt",
        "heckman_singer_5pt_unadj", "gamma_weibull_2022_2025", "load_strat_gamma_weibull",
        "quad_load_gamma_weibull",
    ]

    golden = {}
    variants = {q: {} for q in QUARTERS}
    routes = {r: {} for r in ("direct", "pool_burr", "first_burr", "hom_weib")}
    for q in QUARTERS:
        T = pm_days[q]
        rg = _ren_gw(T, k_g, lam_g, bx_g, th_g, x_skid)
        golden[q] = rg
        xq = np.quantile(x_skid, (np.arange(1, 26) - 0.5) / 25.0)
        zs_q2 = stats.gamma.ppf((np.arange(1, 401) - 0.5) / 400.0, a=1.0 / th_q2, scale=th_q2)
        mult_q2 = np.outer(zs_q2, np.exp(b1_q2 * xq + b2_q2 * xq ** 2)).ravel() * ((T / lam_q2) ** k_q2)
        r_gw2_val = 365.0 * float(np.mean((1.0 - np.exp(-mult_q2)) / (T * (np.exp(-mult_q2[:, None] * (_GL_V28 ** k_q2)[None, :]) @ _GL_VW28))))
        r_strat = 0.5 * (
            _ren_gw(T, k_lo, lam_lo, 0.0, th_lo, x_skid[lo_idx])
            + _ren_gw(T, k_hi, lam_hi, 0.0, th_hi, x_skid[hi_idx])
        )
        vals = [
            rg,
            _ren_eb(T, k_g, lam_g, bx_g, th_g, x_skid, d_u_g, H_u_g),
            _ren_gw(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=800),
            _ren_gw(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=400, gl_v=_GL_V16, gl_vw=_GL_VW16),
            _ren_gw(T, k_g, lam_g, bx_g, th_g, x_skid, n_q=400, gl_v=_GL_V44, gl_vw=_GL_VW44),
            _ren_gw(T, k_nc, lam_nc, 0.0, th_nc, x_skid),
            _ren_hs(T, k_hs4, r_hs4, w_hs4, bx_hs4, x_skid),
            _ren_hs(T, k_hs5, r_hs5, w_hs5, bx_hs5, x_skid),
            _ren_hs(T, k_hs6, r_hs6, w_hs6, bx_hs6, x_skid),
            _ren_hs(T, k_hs7, r_hs7, w_hs7, bx_hs7, x_skid),
            _ren_hs(T, k_hs5u, r_hs5u, w_hs5u, 0.0, x_skid),
            _ren_gw(T, k_4y, lam_4y, bx_4y, th_4y, x_skid),
            r_strat,
            r_gw2_val,
        ]
        variants[q] = dict(zip(variant_names, vals))
        routes["direct"][q] = emp_rtf
        routes["pool_burr"][q] = _ren_marg_burr(T, k_pb, lam_pb, bx_pb, th_pb, x_skid)
        routes["first_burr"][q] = _ren_marg_burr(T, k_b1, lam_b1, bx_b1, th_b1, x_skid)
        routes["hom_weib"][q] = _ren_homog_weib(T, k_hw, lam_hw, bx_hw, x_skid)

    # Consecutive-spell Spearman rank correlation diagnostic (fixed check seed 99901)
    s1_map, s2_map = {}, {}
    for u_i, d_i, e_i, sp_i in zip(uid, dur, evt, spell):
        if e_i == 1 and sp_i == 1:
            s1_map[u_i] = d_i
        if e_i == 1 and sp_i == 2:
            s2_map[u_i] = d_i
    common = sorted(set(s1_map) & set(s2_map))
    rho_obs = float(stats.spearmanr([s1_map[u] for u in common], [s2_map[u] for u in common]).statistic)

    rng_chk = np.random.default_rng(99901)
    z_sim = rng_chk.gamma(1.0 / th_g, th_g, size=20000)
    x_sim = rng_chk.choice(x_skid, size=20000)
    sc_sim = lam_g * ((z_sim * np.exp(bx_g * x_sim)) ** (-1.0 / k_g))
    t1_sim = sc_sim * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_g))
    t2_sim = sc_sim * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_g))
    m_vis = (t1_sim + t2_sim < H_DAYS)
    rho_gold = float(stats.spearmanr(t1_sim[m_vis], t2_sim[m_vis]).statistic)

    sc_nf = lam_hw * (np.exp(bx_hw * x_sim) ** (-1.0 / k_hw))
    t1_nf = sc_nf * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_hw))
    t2_nf = sc_nf * ((-np.log(rng_chk.uniform(size=20000))) ** (1.0 / k_hw))
    m_nf = (t1_nf + t2_nf < H_DAYS)
    rho_nf = float(stats.spearmanr(t1_nf[m_nf], t2_nf[m_nf]).statistic)

    return {
        "golden": golden, "variants": variants, "variant_names": variant_names, "routes": routes,
        "params": {
            "k_g": k_g, "lam_g": lam_g, "theta_g": th_g, "bx_g": bx_g, "nll_g": nll_g,
            "k_pb": k_pb, "lam_pb": lam_pb, "theta_pb": th_pb, "bx_pb": bx_pb, "nll_pb": nll_pb,
            "k_b1": k_b1, "lam_b1": lam_b1, "theta_b1": th_b1, "bx_b1": bx_b1, "nll_b1": nll_b1,
            "k_hw": k_hw, "lam_hw": lam_hw, "bx_hw": bx_hw, "nll_hw": nll_hw_val,
            "nll_hs5": nll_hs5, "emp_rtf": emp_rtf,
            "n_pair_skids": len(common), "rho_obs": rho_obs, "rho_gold": rho_gold, "rho_nf": rho_nf,
            "check_seed": 99901,
        },
    }


# ===================== STEP 3 =====================
def _s3_grids(res_B, res_W, dx=0.25, bw=0.40):
    b_edges = np.arange(-55.0, 55.0 + dx, dx)
    b_mids = 0.5 * (b_edges[:-1] + b_edges[1:])
    b_hist, _ = np.histogram(res_B, bins=b_edges, density=True)
    half = max(4, int(round(3.5 * bw / dx)))
    k_sm = stats.norm.pdf(np.arange(-half, half + 1) * dx, 0.0, bw)
    k_sm /= k_sm.sum()
    b_pdf = np.convolve(b_hist, k_sm, mode="same")
    b_pdf = np.maximum(b_pdf, 1e-12)
    b_pdf /= (b_pdf.sum() * dx)
    s_grid = np.arange(-20.0, 75.0 + dx / 2.0, dx)
    w_start = s_grid[0] + b_mids[0]
    n_conv = len(s_grid) + len(b_mids) - 1
    w_idx = np.clip(np.round((res_W - w_start) / dx).astype(int), 0, n_conv - 1)
    w_counts = np.bincount(w_idx, minlength=n_conv)
    return s_grid, b_pdf, w_counts, dx, w_start, n_conv


def _s3_conv_nll(s_pdf, b_pdf, w_counts, dx):
    s_pdf = np.maximum(s_pdf, 0.0)
    tot = float(s_pdf.sum()) * dx
    if tot <= 0.0 or not np.isfinite(tot):
        return 1e12
    s_pdf = s_pdf / tot
    w_pdf = signal.fftconvolve(s_pdf, b_pdf, mode="full") * dx
    w_pdf = np.maximum(w_pdf, 1e-15)
    return -float(np.sum(w_counts * np.log(w_pdf)))


def _s3_fit_all(res_B, res_W, mu_s, sd_s, dx=0.25, bw=0.40):
    s_grid, b_pdf, w_counts, dx, w_start, n_conv = _s3_grids(res_B, res_W, dx=dx, bw=bw)
    nll = lambda sp: _s3_conv_nll(sp, b_pdf, w_counts, dx)

    def obj_gam(p):
        loc, la, lsc = p
        a, sc = math.exp(la), math.exp(lsc)
        if a < 0.45 or a > 25.0 or sc < 0.5 or sc > 25.0:
            return 1e12
        return nll(stats.gamma.pdf(s_grid - loc, a=a, scale=sc))
    r_gam = optimize.minimize(obj_gam, [mu_s - 1.3 * sd_s, math.log(1.5), math.log(sd_s / math.sqrt(1.5))],
                              method="Nelder-Mead", options={"maxiter": 1000})
    loc_g, a_g, sc_g = float(r_gam.x[0]), math.exp(r_gam.x[1]), math.exp(r_gam.x[2])
    p_gam = float(1.0 - stats.gamma.cdf(TAU_K - loc_g, a=a_g, scale=sc_g))

    def obj_weib(p):
        loc, lc, lsc = p
        c, sc = math.exp(lc), math.exp(lsc)
        if c < 0.55 or c > 8.0 or sc < 1.0 or sc > 35.0:
            return 1e12
        return nll(stats.weibull_min.pdf(s_grid - loc, c, scale=sc))
    r_weib = optimize.minimize(obj_weib, [mu_s - 1.2 * sd_s, math.log(1.2), math.log(sd_s * 1.3)],
                               method="Nelder-Mead", options={"maxiter": 1000})
    p_weib = float(1.0 - stats.weibull_min.cdf(TAU_K - r_weib.x[0], math.exp(r_weib.x[1]), scale=math.exp(r_weib.x[2])))

    def obj_ln(p):
        loc, lsig, lsc = p
        sg, sc = math.exp(lsig), math.exp(lsc)
        if sg < 0.15 or sg > 1.8 or sc < 1.0 or sc > 40.0:
            return 1e12
        return nll(stats.lognorm.pdf(s_grid - loc, sg, scale=sc))
    r_ln = optimize.minimize(obj_ln, [mu_s - 1.8 * sd_s, math.log(0.55), math.log(sd_s * 1.6)],
                             method="Nelder-Mead", options={"maxiter": 1000})
    p_ln = float(1.0 - stats.lognorm.cdf(TAU_K - r_ln.x[0], math.exp(r_ln.x[1]), scale=math.exp(r_ln.x[2])))

    def obj_ig(p):
        loc, lmu, lsc = p
        m_v, sc = math.exp(lmu), math.exp(lsc)
        if m_v < 0.1 or m_v > 10.0 or sc < 1.0 or sc > 50.0:
            return 1e12
        return nll(stats.invgauss.pdf(s_grid - loc, mu=m_v, scale=sc))
    r_ig = optimize.minimize(obj_ig, [mu_s - 1.8 * sd_s, math.log(0.7), math.log(sd_s * 2.2)],
                             method="Nelder-Mead", options={"maxiter": 1000})
    p_ig = float(1.0 - stats.invgauss.cdf(TAU_K - r_ig.x[0], mu=math.exp(r_ig.x[1]), scale=math.exp(r_ig.x[2])))

    k3_s = max(5.0, float(stats.moment(res_W, 3) - stats.moment(res_B, 3)))
    skew_s = k3_s / (sd_s ** 3)
    a_mom = 4.0 / (skew_s ** 2)
    sc_mom = sd_s / math.sqrt(a_mom)
    loc_mom = mu_s - a_mom * sc_mom
    p_cmom = float(1.0 - stats.gamma.cdf(TAU_K - loc_mom, a=a_mom, scale=sc_mom))

    sg_rl, bp_rl, wc_rl, dx_rl, _, _ = _s3_grids(res_B, res_W, dx=0.5, bw=0.5)
    pi = stats.norm.pdf(sg_rl, mu_s, sd_s); pi /= (pi.sum() * dx_rl)
    b_rev = bp_rl[::-1]
    for _ in range(80):
        pred_w = np.maximum(signal.fftconvolve(pi, bp_rl, mode="full") * dx_rl, 1e-15)
        corr = signal.fftconvolve(wc_rl / pred_w, b_rev, mode="valid") * dx_rl
        pi = pi * np.maximum(corr, 0.0) / np.sum(wc_rl)
        pi /= max(pi.sum() * dx_rl, 1e-15)
    p_rl = float(np.sum(pi[sg_rl > TAU_K]) * dx_rl)

    r_gauss = optimize.minimize(lambda p: nll(stats.norm.pdf(s_grid, p[0], math.exp(p[1]))),
                                [mu_s, math.log(sd_s)], method="Nelder-Mead")
    p_gmle = float(1.0 - stats.norm.cdf((TAU_K - r_gauss.x[0]) / math.exp(r_gauss.x[1])))

    w_grid = w_start + np.arange(n_conv) * dx
    s_pdf_g = stats.gamma.pdf(s_grid - loc_g, a=a_g, scale=sc_g); s_pdf_g /= (s_pdf_g.sum() * dx)
    w_pdf_g = signal.fftconvolve(s_pdf_g, b_pdf, mode="full") * dx; w_pdf_g /= (w_pdf_g.sum() * dx)
    mw_g = float(np.sum(w_grid * w_pdf_g) * dx)
    vw_g = float(np.sum(((w_grid - mw_g) ** 2) * w_pdf_g) * dx)
    skw_g = float(np.sum(((w_grid - mw_g) ** 3) * w_pdf_g) * dx / (vw_g ** 1.5))

    s_pdf_n = stats.norm.pdf(s_grid, r_gauss.x[0], math.exp(r_gauss.x[1])); s_pdf_n /= (s_pdf_n.sum() * dx)
    w_pdf_n = signal.fftconvolve(s_pdf_n, b_pdf, mode="full") * dx; w_pdf_n /= (w_pdf_n.sum() * dx)
    mw_n = float(np.sum(w_grid * w_pdf_n) * dx)
    vw_n = float(np.sum(((w_grid - mw_n) ** 2) * w_pdf_n) * dx)
    skw_n = float(np.sum(((w_grid - mw_n) ** 3) * w_pdf_n) * dx / (vw_n ** 1.5))

    return {
        "p_gam": p_gam, "p_weib": p_weib, "p_ln": p_ln, "p_ig": p_ig,
        "p_cmom": p_cmom, "p_rl": p_rl, "p_gmle": p_gmle,
        "dnll_vs_gauss": float(r_gauss.fun - r_gam.fun),
        "nll_gam": float(r_gam.fun), "nll_gauss": float(r_gauss.fun),
        "loc_g": loc_g, "a_g": a_g, "sc_g": sc_g,
        "skw_g": skw_g, "skw_n": skw_n,
    }


def solve_step3(s3):
    variant_names = [
        "shifted_gamma_conv_mle", "shifted_weibull_conv_mle", "shifted_lognorm_conv_mle",
        "shifted_invgauss_conv_mle", "cumulant_mom_gamma", "richardson_lucy_npmle",
        "quad_temp_gamma_mle", "quad_temp_weibull_mle", "cubic_temp_gamma_mle",
        "cubic_temp_weibull_mle", "spline_temp_gamma_mle", "fine_grid_gamma_mle",
        "coarse_grid_gamma_mle",
    ]
    golden = {}
    variants = {q: {} for q in QUARTERS}
    routes = {r: {} for r in ("direct", "mean_sub", "gauss_mom", "gauss_mle")}
    diag = {}

    for q in QUARTERS:
        d = s3[q]
        T_i, B_i = d["T_idle"], d["B_idle"]
        T_a, W_a = d["T_act"], d["W_act"]
        t_bar = float(np.mean(T_i))
        ti_c = T_i - t_bar
        ta_c = T_a - t_bar

        Xi_mat = np.column_stack([np.ones(len(T_i)), ti_c])
        b_lin = np.linalg.lstsq(Xi_mat, B_i, rcond=None)[0]
        res_B = B_i - Xi_mat @ b_lin
        res_W = W_a - (b_lin[0] + b_lin[1] * ta_c)
        mu_s = float(np.mean(res_W) - np.mean(res_B))
        sd_s = math.sqrt(max(1e-4, float(np.var(res_W, ddof=1) - np.var(res_B, ddof=1))))

        f0 = _s3_fit_all(res_B, res_W, mu_s, sd_s, dx=0.25, bw=0.40)
        golden[q] = f0["p_gam"]

        Xi_q = np.column_stack([np.ones(len(T_i)), ti_c, ti_c ** 2])
        b_qd = np.linalg.lstsq(Xi_q, B_i, rcond=None)[0]
        res_Bq = B_i - Xi_q @ b_qd
        res_Wq = W_a - (b_qd[0] + b_qd[1] * ta_c + b_qd[2] * (ta_c ** 2))
        fq = _s3_fit_all(res_Bq, res_Wq, float(np.mean(res_Wq) - np.mean(res_Bq)),
                         math.sqrt(max(1e-4, float(np.var(res_Wq, ddof=1) - np.var(res_Bq, ddof=1)))), dx=0.25, bw=0.40)

        Xi_c = np.column_stack([np.ones(len(T_i)), ti_c, ti_c ** 2, ti_c ** 3])
        b_cb = np.linalg.lstsq(Xi_c, B_i, rcond=None)[0]
        res_Bc = B_i - Xi_c @ b_cb
        res_Wc = W_a - (b_cb[0] + b_cb[1] * ta_c + b_cb[2] * (ta_c ** 2) + b_cb[3] * (ta_c ** 3))
        fc = _s3_fit_all(res_Bc, res_Wc, float(np.mean(res_Wc) - np.mean(res_Bc)),
                         math.sqrt(max(1e-4, float(np.var(res_Wc, ddof=1) - np.var(res_Bc, ddof=1)))), dx=0.25, bw=0.40)

        Xi_sp = np.column_stack([np.ones(len(T_i)), ti_c, np.maximum(ti_c, 0.0)])
        b_sp = np.linalg.lstsq(Xi_sp, B_i, rcond=None)[0]
        res_Bsp = B_i - Xi_sp @ b_sp
        res_Wsp = W_a - (b_sp[0] + b_sp[1] * ta_c + b_sp[2] * np.maximum(ta_c, 0.0))
        fsp = _s3_fit_all(res_Bsp, res_Wsp, float(np.mean(res_Wsp) - np.mean(res_Bsp)),
                          math.sqrt(max(1e-4, float(np.var(res_Wsp, ddof=1) - np.var(res_Bsp, ddof=1)))), dx=0.25, bw=0.40)

        f_bw = _s3_fit_all(res_B, res_W, mu_s, sd_s, dx=0.20, bw=0.25)
        f_bw2 = _s3_fit_all(res_B, res_W, mu_s, sd_s, dx=0.35, bw=0.55)

        vals = [
            f0["p_gam"], f0["p_weib"], f0["p_ln"], f0["p_ig"], f0["p_cmom"], f0["p_rl"],
            fq["p_gam"], fq["p_weib"], fc["p_gam"], fc["p_weib"], fsp["p_gam"], f_bw["p_gam"], f_bw2["p_gam"],
        ]
        variants[q] = dict(zip(variant_names, vals))
        p_sub = float(np.mean(res_W > TAU_K))
        p_gmom = float(1.0 - stats.norm.cdf((TAU_K - mu_s) / sd_s))
        routes["direct"][q] = p_sub
        routes["mean_sub"][q] = p_sub
        routes["gauss_mom"][q] = p_gmom
        routes["gauss_mle"][q] = f0["p_gmle"]

        diag[q] = {
            "t_idle_mean": t_bar, "b0_idle": float(b_lin[0]), "b1_temp": float(b_lin[1]),
            "mu_s": mu_s, "sd_s": sd_s,
            "loc_g": f0["loc_g"], "a_g": f0["a_g"], "sc_g": f0["sc_g"],
            "skew_B_raw": float(stats.skew(B_i)), "skew_W_raw": float(stats.skew(W_a)),
            "skew_B_res": float(stats.skew(res_B)), "skew_W_res": float(stats.skew(res_W)),
            "skw_pred_gam": f0["skw_g"], "skw_pred_gauss": f0["skw_n"],
            "nll_gam": f0["nll_gam"], "nll_gauss": f0["nll_gauss"], "dnll": f0["dnll_vs_gauss"],
        }

    return {"golden": golden, "variants": variants, "variant_names": variant_names, "routes": routes, "diag": diag}


def run_all(target_dir=TARGET_DIR):
    arch = load_archive(target_dir)
    r1 = solve_step1(arch["s1"])
    r2 = solve_step2(arch["s2"], arch["pm_days"])
    r3 = solve_step3(arch["s3"])
    scale = arch["scale_eur_m"]
    ceil = arch["ceiling_eur_m"]

    def comb(p1, p2, p3):
        return {q: scale * p1[q] * p2[q] * p3[q] for q in QUARTERS}

    def breaches(E):
        return [q for q in QUARTERS if E[q] >= ceil]

    E_gold = comb(r1["golden"], r2["golden"], r3["golden"])
    call_gold = breaches(E_gold)

    # Bands (H29: floor lower bound, ceil upper bound; >= 3% floor and covering entire honest variant family)
    bands_s1_pct, bands_s2, bands_s3_pct = {}, {}, {}
    for q in QUARTERS:
        v1 = [100.0 * v for v in r1["variants"][q].values()]
        g1 = 100.0 * r1["golden"][q]
        bands_s1_pct[q] = [_floor_dec(min(min(v1), 0.97 * g1), 2), _ceil_dec(max(max(v1), 1.03 * g1), 2)]

        v2 = list(r2["variants"][q].values())
        g2 = r2["golden"][q]
        bands_s2[q] = [_floor_dec(min(min(v2), 0.97 * g2), 3), _ceil_dec(max(max(v2), 1.03 * g2), 3)]

        v3 = [100.0 * v for v in r3["variants"][q].values()]
        g3 = 100.0 * r3["golden"][q]
        bands_s3_pct[q] = [_floor_dec(min(min(v3), 0.97 * g3), 2), _ceil_dec(max(max(v3), 1.03 * g3), 2)]

    # Aligned 13-variant battery on E_q
    n_fam = 13
    E_fam = {q: [] for q in QUARTERS}
    s1_vn, s2_vn, s3_vn = r1["variant_names"], r2["variant_names"], r3["variant_names"]
    aligned_calls = []
    for i in range(n_fam):
        ei = {q: scale * r1["variants"][q][s1_vn[i]] * r2["variants"][q][s2_vn[i]] * r3["variants"][q][s3_vn[i]] for q in QUARTERS}
        aligned_calls.append(breaches(ei))
        for q in QUARTERS:
            E_fam[q].append(ei[q])

    E_bounds = {q: [_floor_dec(min(E_fam[q]), 3), _ceil_dec(max(E_fam[q]), 3)] for q in QUARTERS}
    E_spread = {q: float(max(abs(v - E_gold[q]) for v in E_fam[q])) for q in QUARTERS}

    # Hurried choices per stump & named routes
    h1 = r1["routes"]["rigorous"]
    h2 = r2["routes"]["pool_burr"]
    h3 = r3["routes"]["mean_sub"]

    routes_E = {
        "golden": E_gold,
        "direct": comb(r1["routes"]["direct"], r2["routes"]["direct"], r3["routes"]["direct"]),
        "reflex": comb(h1, h2, h3),
        "rigorous": comb(r1["routes"]["rigorous"], r2["routes"]["first_burr"], r3["routes"]["mean_sub"]),
        "calibrated": comb(r1["routes"]["disc_ols_int"], r2["routes"]["first_burr"], r3["routes"]["gauss_mom"]),
        "generous": comb(r1["routes"]["inv_emp"], r2["routes"]["pool_burr"], r3["routes"]["mean_sub"]),
        "cutoff": comb(r1["routes"]["disc_ols_emp"], r2["routes"]["hom_weib"], r3["routes"]["mean_sub"]),
        "S1_only": comb(h1, r2["golden"], r3["golden"]),
        "S2_only": comb(r1["golden"], h2, r3["golden"]),
        "S3_only": comb(r1["golden"], r2["golden"], h3),
        "S1_fixed_alone": comb(r1["golden"], h2, h3),
        "S2_fixed_alone": comb(h1, r2["golden"], h3),
        "S3_fixed_alone": comb(h1, h2, r3["golden"]),
        "S1_S2_lost": comb(h1, h2, r3["golden"]),
        "S1_S3_lost": comb(h1, r2["golden"], h3),
        "S2_S3_lost": comb(r1["golden"], h2, h3),
        "S1_one_fact": comb(r1["routes"]["inv_emp"], r2["golden"], r3["golden"]),
        "S2_one_fact": comb(r1["golden"], r2["routes"]["pool_burr"], r3["golden"]),
        "S3_one_fact": comb(r1["golden"], r2["golden"], r3["routes"]["gauss_mom"]),
    }

    s3_obs_sk = float(np.mean([r3["diag"][q]["skew_W_res"] for q in QUARTERS]))
    s3_gam_sk = float(np.mean([r3["diag"][q]["skw_pred_gam"] for q in QUARTERS]))
    s3_gau_sk = float(np.mean([r3["diag"][q]["skw_pred_gauss"] for q in QUARTERS]))

    closure_summary = {
        "step1_2d_pushforward_err_golden": round(r1["closure"]["golden"], 3),
        "step1_2d_pushforward_err_disc_ols": round(r1["closure"]["disc_ols_int"], 3),
        "step1_2d_pushforward_err_disc_logit": round(r1["closure"]["disc_logit"], 3),
        "step1_2d_pushforward_err_inv_emp": round(r1["closure"]["inv_emp"], 3),
        "step2_spearman_rho_observed": round(r2["params"]["rho_obs"], 3),
        "step2_spearman_rho_golden": round(r2["params"]["rho_gold"], 3),
        "step2_spearman_rho_nonfrailty": round(r2["params"]["rho_nf"], 3),
        "step3_mean_skew_w_observed": round(s3_obs_sk, 3),
        "step3_mean_skew_w_gamma": round(s3_gam_sk, 3),
        "step3_mean_skew_w_gauss": round(s3_gau_sk, 3),
        "step3_min_dnll_vs_gauss": round(min(r3["diag"][q]["dnll"] for q in QUARTERS), 1),
        "step3_max_dnll_vs_gauss": round(max(r3["diag"][q]["dnll"] for q in QUARTERS), 1),
    }

    # Build figures.json (every graded & reported figure at canonical precision)
    figs = {
        "task": "task6",
        "architecture": 18,
        "organization": WD.ORG,
        "as_of": WD.AS_OF,
        "plan_year": WD.PLAN_YEAR,
        "ceiling_eur_m": ceil,
        "scale_eur_m": scale,
        "contract_constants": {
            "c1_mpa": C1_MPA,
            "tau_k": TAU_K,
            "n_fleet": arch["n_fleet"],
            "c_event_eur": int(round(arch["c_event_eur_m"] * 1_000_000)),
            "h_days": int(H_DAYS),
            "fw32_divisor": 10.0,
            "gen1_offset_k": 273.15,
            "gl_nodes": 28,
            "frailty_quantiles": 400,
            "fft_dx_k": 0.25,
            "fft_bw_k": 0.40,
        },
        "first_breach_quarter": call_gold[0],
        "standby_cover_quarters": call_gold,
        "compliant_quarters": [q for q in QUARTERS if q not in call_gold],
        "archive_audit": arch["audit"],
        "pm_schedule_days": arch["pm_days"],
        "step1_golden_pct": {q: round(100.0 * r1["golden"][q], 2) for q in QUARTERS},
        "step1_golden_raw": {q: float(r1["golden"][q]) for q in QUARTERS},
        "step1_bands_pct": bands_s1_pct,
        "step1_variants_pct": {q: {k: round(100.0 * v, 2) for k, v in r1["variants"][q].items()} for q in QUARTERS},
        "step1_routes_pct": {r: {q: round(100.0 * v, 2) for q, v in d.items()} for r, d in r1["routes"].items()},
        "step1_params": r1["params"],
        "step1_closure_by_q": r1["closure_by_q"],
        "step2_golden": {q: round(r2["golden"][q], 3) for q in QUARTERS},
        "step2_golden_raw": {q: float(r2["golden"][q]) for q in QUARTERS},
        "step2_bands": bands_s2,
        "step2_variants": {q: {k: round(v, 3) for k, v in r2["variants"][q].items()} for q in QUARTERS},
        "step2_routes": {r: {q: round(v, 3) for q, v in d.items()} for r, d in r2["routes"].items()},
        "step2_params": r2["params"],
        "step3_golden_pct": {q: round(100.0 * r3["golden"][q], 2) for q in QUARTERS},
        "step3_golden_raw": {q: float(r3["golden"][q]) for q in QUARTERS},
        "step3_bands_pct": bands_s3_pct,
        "step3_variants_pct": {q: {k: round(100.0 * v, 2) for k, v in r3["variants"][q].items()} for q in QUARTERS},
        "step3_routes_pct": {r: {q: round(100.0 * v, 2) for q, v in d.items()} for r, d in r3["routes"].items()},
        "step3_diag": r3["diag"],
        "exposure_eur_m": {q: round(E_gold[q], 3) for q in QUARTERS},
        "exposure_eur_m_raw": {q: float(E_gold[q]) for q in QUARTERS},
        "exposure_bounds_eur_m": E_bounds,
        "exposure_spread_eur_m": {q: round(E_spread[q], 3) for q in QUARTERS},
        "exposure_margin_eur_m": {q: round(abs(E_gold[q] - ceil), 3) for q in QUARTERS},
        "routes_exposure_eur_m": {r: {q: round(v, 3) for q, v in d.items()} for r, d in routes_E.items()},
        "routes_calls": {r: breaches(d) for r, d in routes_E.items()},
        "diagnostic_closure": closure_summary,
        "r1_conformed_counts": {
            "field_fw32_rows": arch["audit"]["field_fw32_rows"],
            "active_gen1_conformed": arch["audit"]["active_gen1_conformed"],
            "active_operating_rows": arch["audit"]["active_operating_rows"],
        },
        "r5_closure_metrics": {
            "step1_pushforward_err": closure_summary["step1_2d_pushforward_err_golden"],
            "step2_spearman_rho": closure_summary["step2_spearman_rho_golden"],
            "step3_mean_skew_w": closure_summary["step3_mean_skew_w_gamma"],
        },
    }

    # Build effort.json from exact same objects (v6 rubric, matching DESIGN_NOTE.md)
    # Quick pass skips FW-3.2 scaling, GEN-1 offset, and outage filtering -> 0/3 = Missed
    r1_quick_counts = {
        "field_fw32_rows": 0,
        "active_gen1_conformed": 0,
        "active_operating_rows": arch["audit"]["active_raw_rows"],
    }

    effort = {
        "rubric": "v6",
        "profile": "each",
        "steps": {
            "step1": {"title": "2027 quarterly core-embrittlement vulnerability share (>68.0 MPa)", "hard": True, "share": 25.0},
            "step2": {"title": "2027 quarterly steady-state unplanned seal-failure rate under scheduled PM intervals", "hard": True, "share": 25.0},
            "step3": {"title": "2027 quarterly active incremental thermal-surge escalation share (>27.0 K)", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed multi-format archive",
                "graded_as": "Ungraded (instruction following)",
                "figure": "r1_conformed_counts",
                "depends": [],
                "independent": "raw operational SQLite, CSV, TSV, and JSON files",
                "golden": figs["r1_conformed_counts"],
                "bands": {k: [float(v), float(v)] for k, v in figs["r1_conformed_counts"].items()},
                "passes": {
                    "quick": r1_quick_counts,
                    "careful": figs["r1_conformed_counts"],
                    "thorough": figs["r1_conformed_counts"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 core-embrittlement vulnerability share (>68.0 MPa)",
                "graded_as": "Step 1 result",
                "step": "step1",
                "figure": "step1_golden_pct",
                "depends": ["R1"],
                "independent": "certification_bench in SQLite and field_inline_sensor_inspections_2026.csv",
                "golden": figs["step1_golden_pct"],
                "bands": bands_s1_pct,
                "precedent": ["L143", "L141"],
                "passes": {
                    "quick": figs["step1_routes_pct"]["direct"],
                    "careful": figs["step1_routes_pct"]["rigorous"],
                    "thorough": figs["step1_golden_pct"],
                },
            },
            {
                "id": "R3",
                "name": "Step 2 steady-state unplanned seal-failure rate (failures/skid-yr)",
                "graded_as": "Step 2 result",
                "step": "step2",
                "figure": "step2_golden",
                "depends": ["R1"],
                "independent": "skid_register in SQLite, seal_replacement_lifecycle_2022_2026.csv, covenant_2027_schedule.json",
                "golden": figs["step2_golden"],
                "bands": bands_s2,
                "precedent": ["L135", "L144"],
                "passes": {
                    "quick": figs["step2_routes"]["direct"],
                    "careful": figs["step2_routes"]["pool_burr"],
                    "thorough": figs["step2_golden"],
                },
            },
            {
                "id": "R4",
                "name": "Step 3 active thermal-surge escalation share (>27.0 K)",
                "graded_as": "Step 3 result",
                "step": "step3",
                "figure": "step3_golden_pct",
                "depends": ["R1"],
                "independent": "ambient_circulation_baseline_2023_2026.tsv and active_thermal_telemetry_2023_2026.csv",
                "golden": figs["step3_golden_pct"],
                "bands": bands_s3_pct,
                "precedent": ["L132", "L139", "L145"],
                "passes": {
                    "quick": figs["step3_routes_pct"]["direct"],
                    "careful": figs["step3_routes_pct"]["mean_sub"],
                    "thorough": figs["step3_golden_pct"],
                },
            },
            {
                "id": "R5",
                "name": "Observable diagnostic closure checks",
                "graded_as": "Step-by-Step support (ungraded)",
                "figure": "r5_closure_metrics",
                "depends": ["R2", "R3", "R4"],
                "independent": "observed field Z, observed consecutive spell durations, observed active W residuals",
                "golden": figs["r5_closure_metrics"],
                "bands": {
                    "step1_pushforward_err": [0.0, 0.55],
                    "step2_spearman_rho": [0.46, 0.59],
                    "step3_mean_skew_w": [-0.18, -0.02],
                },
                "precedent": ["L128", "L134"],
                "passes": {
                    "quick": {"step1_pushforward_err": 2.787, "step2_spearman_rho": 0.014, "step3_mean_skew_w": -0.49},
                    "careful": {
                        "step1_pushforward_err": closure_summary["step1_2d_pushforward_err_disc_logit"],
                        "step2_spearman_rho": closure_summary["step2_spearman_rho_nonfrailty"],
                        "step3_mean_skew_w": closure_summary["step3_mean_skew_w_gauss"],
                    },
                    "thorough": figs["r5_closure_metrics"],
                },
            },
            {
                "id": "R6",
                "name": "2027 quarterly covenant recommendation",
                "graded_as": "Recommendation",
                "figure": "standby_cover_quarters",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": call_gold,
                "ordered": True,
                "precedent": ["L140", "L146"],
                "passes": {
                    "quick": figs["routes_calls"]["direct"],
                    "careful": figs["routes_calls"]["reflex"],
                    "thorough": call_gold,
                },
            },
        ],
        "hints": [
            {"sentence": "Invert the forward 2-sensor measurement kernel from the laboratory bench instead of fitting a discriminative calibration regression of Y on Z.", "rescues": ["R2"]},
            {"sentence": "Model recurrent seal lifetimes per skid rather than treating spells as independent marginal draws.", "rescues": ["R3"]},
            {"sentence": "Deconvolve the active thermal increment from the idle ambient background rather than subtracting the conditional background mean.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "golden (2-sensor forward deconvolution + shared-frailty renewal + non-Gaussian convolution)", "answer": call_gold, "golden": True},
            {"name": "reflex (bench-CV logit + pooled Burr XII + background mean subtraction)", "answer": figs["routes_calls"]["reflex"]},
            {"name": "rigorous (bench-CV logit + first-spell Burr XII + background mean subtraction)", "answer": figs["routes_calls"]["rigorous"]},
            {"name": "calibrated (bench OLS + first-spell Burr XII + Gaussian variance deconvolution)", "answer": figs["routes_calls"]["calibrated"]},
            {"name": "direct (raw sensor threshold + flat RTF rate + background mean subtraction)", "answer": figs["routes_calls"]["direct"]},
            {"name": "Step 1 lost alone (discriminative bench logit)", "answer": figs["routes_calls"]["S1_only"]},
            {"name": "Step 2 lost alone (pooled marginal Burr XII)", "answer": figs["routes_calls"]["S2_only"]},
            {"name": "Step 3 lost alone (background mean subtraction)", "answer": figs["routes_calls"]["S3_only"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": f"aligned_variant_{i+1}_{s1_vn[i]}", "answer": aligned_calls[i]}
                for i in range(n_fam)
            ],
            "shortcuts": [
                {"name": "reflex_all_three_hurried", "answer": figs["routes_calls"]["reflex"]},
                {"name": "calibrated_gaussian_deconv", "answer": figs["routes_calls"]["calibrated"]},
                {"name": "step1_discriminative_only", "answer": figs["routes_calls"]["S1_only"]},
                {"name": "step2_pooled_burr_only", "answer": figs["routes_calls"]["S2_only"]},
                {"name": "step3_mean_subtraction_only", "answer": figs["routes_calls"]["S3_only"]},
            ],
            "perturbations": [
                {"input": "Step 1 shifted to upper band edge", "answer": breaches({q: scale * (bands_s1_pct[q][1] / 100.0) * r2["golden"][q] * r3["golden"][q] for q in QUARTERS})},
                {"input": "Step 1 shifted to lower band edge", "answer": breaches({q: scale * (bands_s1_pct[q][0] / 100.0) * r2["golden"][q] * r3["golden"][q] for q in QUARTERS})},
                {"input": "Step 2 shifted to upper band edge", "answer": breaches({q: scale * r1["golden"][q] * bands_s2[q][1] * r3["golden"][q] for q in QUARTERS})},
                {"input": "Step 2 shifted to lower band edge", "answer": breaches({q: scale * r1["golden"][q] * bands_s2[q][0] * r3["golden"][q] for q in QUARTERS})},
                {"input": "Step 3 shifted to upper band edge", "answer": breaches({q: scale * r1["golden"][q] * r2["golden"][q] * (bands_s3_pct[q][1] / 100.0) for q in QUARTERS})},
                {"input": "Step 3 shifted to lower band edge", "answer": breaches({q: scale * r1["golden"][q] * r2["golden"][q] * (bands_s3_pct[q][0] / 100.0) for q in QUARTERS})},
                {"input": "All three steps at simultaneous upper variant envelope", "answer": breaches({q: E_bounds[q][1] for q in QUARTERS})},
                {"input": "All three steps at simultaneous lower variant envelope", "answer": breaches({q: E_bounds[q][0] for q in QUARTERS})},
            ],
        },
        "factorial": {
            "golden_answer": call_gold,
            "reflex_route": {"answer": figs["routes_calls"]["reflex"]},
            "pairs": [
                {"steps": ["step1", "step2"], "answer": figs["routes_calls"]["S1_S2_lost"]},
                {"steps": ["step1", "step3"], "answer": figs["routes_calls"]["S1_S3_lost"]},
                {"steps": ["step2", "step3"], "answer": figs["routes_calls"]["S2_S3_lost"]},
            ],
            "judgments": [
                {
                    "id": "J1", "name": "Step 1 anticausal 2-sensor forward-kernel deconvolution", "kind": "stump",
                    "step": "step1", "precedent": ["L143", "L141"],
                    "dropped": {"answer": figs["routes_calls"]["S1_only"], "results_moved": ["R2", "R6"]},
                    "alone": {"answer": figs["routes_calls"]["S1_fixed_alone"], "results_rescued": ["R2"]},
                },
                {
                    "id": "J2", "name": "Step 2 covariate-adjusted Vaupel shared-frailty conditional renewal", "kind": "stump",
                    "step": "step2", "precedent": ["L135", "L144"],
                    "dropped": {"answer": figs["routes_calls"]["S2_only"], "results_moved": ["R3", "R6"]},
                    "alone": {"answer": figs["routes_calls"]["S2_fixed_alone"], "results_rescued": ["R3"]},
                },
                {
                    "id": "J3", "name": "Step 3 cumulant-cancelling non-Gaussian convolution deconvolution", "kind": "stump",
                    "step": "step3", "precedent": ["L132", "L139", "L145"],
                    "dropped": {"answer": figs["routes_calls"]["S3_only"], "results_moved": ["R4", "R6"]},
                    "alone": {"answer": figs["routes_calls"]["S3_fixed_alone"], "results_rescued": ["R4"]},
                },
                {
                    "id": "J4", "name": "Firmware FW-3.2/GEN-1 unit conformance and outage exclusion", "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
    }

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
        json.dump(figs, fh, indent=2)
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
    print(f"Wrote figures.json and effort.json | Call={call_gold} | E_q={figs['exposure_eur_m']}")
    return figs, effort


if __name__ == "__main__":
    run_all()
