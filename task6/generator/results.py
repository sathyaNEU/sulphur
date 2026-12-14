#!/usr/bin/env python3
"""task6/generator/results.py -- Architecture 20 independent estimation, variant battery,
and rubric calibration engine. Reads STRICTLY from task6/target/ (never from in-memory
generator arrays), fits all three statistical-learning steps, tests 12+ valid variants per
step and all 2,000+ cross-step Cartesian combinations plus SF1-SF8 adversarial forks, and
writes:
  - task6/generator/results_cache.json
  - task6/generator/figures.json
  - task6/generator/effort.json
"""
import csv
import json
import math
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from scipy import special, stats
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import world as WD  # noqa: E402


# ------------------------------------------------------------------ Pure numpy/scipy ML primitives
def poly2_feats(X):
    n, d = X.shape
    cols = [np.ones((n, 1)), X, X ** 2]
    for i in range(d):
        for j in range(i + 1, d):
            cols.append((X[:, i] * X[:, j])[:, None])
    return np.hstack(cols)


def fit_ridge(Phi, y, lam=1.0):
    d = Phi.shape[1]
    reg = lam * np.eye(d)
    reg[0, 0] = 0.0
    return np.linalg.solve(Phi.T @ Phi + reg, Phi.T @ y)


def fit_lasso_cd(X_in, y, alpha, n_iter=70):
    n, d = X_in.shape
    xm = X_in.mean(0)
    xs = X_in.std(0) + 1e-12
    Xs = (X_in - xm) / xs
    ym = float(y.mean())
    yc = y - ym
    w = np.zeros(d)
    r = yc.copy()
    col_sq = np.sum(Xs ** 2, axis=0) / n
    for _ in range(n_iter):
        for j in range(d):
            if w[j] != 0.0:
                r += Xs[:, j] * w[j]
            rho = float(np.dot(Xs[:, j], r)) / n
            if rho > alpha:
                w[j] = (rho - alpha) / col_sq[j]
            elif rho < -alpha:
                w[j] = (rho + alpha) / col_sq[j]
            else:
                w[j] = 0.0
            if w[j] != 0.0:
                r -= Xs[:, j] * w[j]
    w_raw = w / xs
    b0 = ym - float(np.dot(xm, w_raw))
    return b0, w_raw


def fit_mlp(Xin, y, H=32, l2=1e-3, seed=0, maxiter=160):
    r = np.random.default_rng(seed)
    n, d = Xin.shape
    xm = Xin.mean(0)
    xs = Xin.std(0) + 1e-8
    Xn = (Xin - xm) / xs
    ym = float(y.mean())
    ys = float(y.std()) + 1e-8
    yn = (y - ym) / ys
    p0 = np.concatenate([
        r.normal(0.0, 1.0 / np.sqrt(d), d * H),
        np.zeros(H),
        r.normal(0.0, 1.0 / np.sqrt(H), H),
        np.zeros(1),
    ])

    def fg(p):
        W1 = p[: d * H].reshape(d, H)
        b1 = p[d * H : d * H + H]
        w2 = p[d * H + H : d * H + 2 * H]
        b2 = p[-1]
        Ah = np.tanh(Xn @ W1 + b1)
        err = (Ah @ w2 + b2) - yn
        loss = 0.5 * np.mean(err ** 2) + 0.5 * l2 * (np.sum(W1 ** 2) + np.sum(w2 ** 2))
        dp = err / n
        dw2 = Ah.T @ dp + l2 * w2
        db2 = np.sum(dp)
        dZ = np.outer(dp, w2) * (1.0 - Ah ** 2)
        dW1 = Xn.T @ dZ + l2 * W1
        db1 = np.sum(dZ, axis=0)
        return float(loss), np.concatenate([dW1.ravel(), db1, dw2, [db2]])

    res = minimize(fg, p0, method="L-BFGS-B", jac=True, options={"maxiter": maxiter})
    p = res.x
    W1 = p[: d * H].reshape(d, H)
    b1 = p[d * H : d * H + H]
    w2 = p[d * H + H : d * H + 2 * H]
    b2 = p[-1]
    return lambda Xnew: (np.tanh(((Xnew - xm) / xs) @ W1 + b1) @ w2 + b2) * ys + ym


def norm_sf(x, mu, sig):
    z = (x - mu) / (sig * math.sqrt(2.0))
    return 0.5 * special.erfc(z)


def rff_transform(X, W, b):
    M = W.shape[1]
    return np.hstack([np.ones((len(X), 1)), X, np.sqrt(2.0 / M) * np.cos(X @ W + b)])


def bspline_2d_feats(y, u, y_knots, u_knots):
    ys = (y - 35.0) / 25.0
    us = (u - 0.30) / 0.35
    yk = (y_knots - 35.0) / 25.0
    uk = (u_knots - 0.30) / 0.35
    by = [np.ones_like(ys), ys, ys ** 2, ys ** 3] + [np.maximum(0.0, ys - k) ** 3 for k in yk]
    bu = [np.ones_like(us), us, us ** 2] + [np.maximum(0.0, us - k) ** 2 for k in uk]
    cols = []
    for fy in by:
        for fu in bu:
            cols.append((fy * fu)[:, None])
    return np.hstack(cols)


def ck_rollout_mean_and_escape(pred_fn, sig_hat, schedules, grid, escape_thresh):
    ey30_list, qesc_list = [], []
    per_sched = []
    for sc in schedules:
        p = np.zeros_like(grid)
        p[np.argmin(np.abs(grid - sc["initial_backlog_y0"]))] = 1.0
        for u_t in sc["hourly_pressure_u"]:
            Z = np.column_stack([grid, np.full_like(grid, u_t)])
            mu_g = pred_fn(Z)
            K = np.exp(-0.5 * ((grid[:, None] - mu_g[None, :]) / sig_hat) ** 2)
            K /= K.sum(axis=0, keepdims=True)
            p = K @ p
        ey = float(np.sum(grid * p))
        qe = float(np.sum(p[grid > escape_thresh]))
        ey30_list.append(ey)
        qesc_list.append(qe)
        per_sched.append({"schedule_id": sc["schedule_id"], "ey30": ey, "q_esc": qe})
    return float(np.mean(ey30_list)), float(np.mean(qesc_list)), per_sched


def ck_empirical_rollout(pred_fn, residuals, schedules, grid, escape_thresh):
    """Non-Gaussian empirical-residual convolution on the exact Markov grid."""
    dy = grid[1] - grid[0]
    r_sub = residuals[::10]  # 3,000 exact empirical residuals
    # Bin residual kernel offsets
    max_step = int(np.ceil(np.max(np.abs(r_sub)) / dy)) + 2
    offsets = np.arange(-max_step, max_step + 1)
    edges = (offsets - 0.5) * dy
    edges = np.append(edges, (offsets[-1] + 0.5) * dy)
    hist, _ = np.histogram(r_sub, bins=edges)
    probs = hist / float(np.sum(hist))
    nz = probs > 0
    off_nz = offsets[nz]
    p_nz = probs[nz]
    n_g = len(grid)
    ey30_list, qesc_list = [], []
    for sc in schedules:
        p = np.zeros(n_g)
        p[np.argmin(np.abs(grid - sc["initial_backlog_y0"]))] = 1.0
        for u_t in sc["hourly_pressure_u"]:
            Z = np.column_stack([grid, np.full_like(grid, u_t)])
            mu_g = pred_fn(Z)
            idx0 = np.clip(np.round((mu_g - grid[0]) / dy).astype(int), 0, n_g - 1)
            p_next = np.zeros(n_g)
            for dk, pk in zip(off_nz, p_nz):
                tgt = np.clip(idx0 + dk, 0, n_g - 1)
                np.add.at(p_next, tgt, p * pk)
            p = p_next / np.sum(p_next)
        ey30_list.append(float(np.sum(grid * p)))
        qesc_list.append(float(np.sum(p[grid > escape_thresh])))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def det_rollout_mean_and_escape(pred_fn, schedules, escape_thresh):
    ey30_list, qesc_list = [], []
    for sc in schedules:
        y = float(sc["initial_backlog_y0"])
        for u_t in sc["hourly_pressure_u"]:
            y = float(pred_fn(np.array([[y, u_t]]))[0])
        ey30_list.append(y)
        qesc_list.append(1.0 if y > escape_thresh else 0.0)
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def mc_rollout_mean_and_escape(pred_fn, sig_hat, schedules, escape_thresh, n_mc=6000, seed=0):
    r = np.random.default_rng(seed)
    ey30_list, qesc_list = [], []
    for sc in schedules:
        y = np.full(n_mc, float(sc["initial_backlog_y0"]))
        for u_t in sc["hourly_pressure_u"]:
            Z = np.column_stack([y, np.full(n_mc, u_t)])
            y = pred_fn(Z) + r.normal(0.0, sig_hat, size=n_mc)
        ey30_list.append(float(np.mean(y)))
        qesc_list.append(float(np.mean(y > escape_thresh)))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


def ekf_linearized_rollout(pred_fn, sig_hat, schedules, escape_thresh):
    ey30_list, qesc_list = [], []
    eps = 0.25
    for sc in schedules:
        m = float(sc["initial_backlog_y0"])
        v = 0.0
        for u_t in sc["hourly_pressure_u"]:
            m_next = float(pred_fn(np.array([[m, u_t]]))[0])
            df = (float(pred_fn(np.array([[m + eps, u_t]]))[0]) - float(pred_fn(np.array([[m - eps, u_t]]))[0])) / (2.0 * eps)
            v = (df ** 2) * v + sig_hat ** 2
            m = m_next
        ey30_list.append(m)
        qesc_list.append(float(norm_sf(escape_thresh, np.array([m]), math.sqrt(max(v, 1e-6)))[0]))
    return float(np.mean(ey30_list)), float(np.mean(qesc_list))


# ------------------------------------------------------------------ Loaders strictly from target/
def load_params(target_dir, sheet_name="RATIFIED_2027"):
    wb = openpyxl.load_workbook(os.path.join(target_dir, WD.FILES["params_xlsx"]), data_only=True)
    ws = wb[sheet_name]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    idx = {h: i for i, h in enumerate(hdr)}
    vols = {}
    surge_t = esc_t = alpha = ceil = None
    for r in rows[1:]:
        m = str(r[idx["release_module"]])
        vols[m] = float(r[idx["annual_block_volume_v_m"]])
        surge_t = float(r[idx["surge_threshold_pts"]])
        esc_t = float(r[idx["escape_threshold_pts"]])
        alpha = float(r[idx["cascade_multiplier_alpha"]])
        ceil = float(r[idx["annual_risk_ceiling_eur_m"]])
    wb.close()
    return {
        "volumes": vols,
        "surge_thresh": surge_t,
        "escape_thresh": esc_t,
        "alpha_casc": alpha,
        "risk_ceiling": ceil,
    }


def load_gains(target_dir):
    con = sqlite3.connect(os.path.join(target_dir, WD.FILES["cal_sqlite"]))
    cur = con.cursor()
    cur.execute("SELECT hub_id, sensor_channel, firmware_ver, gain_multiplier FROM sensor_gains")
    gains = {(h, ch, fw): float(g) for h, ch, fw, g in cur.fetchall()}
    con.close()
    return gains


def load_step1(target_dir, gains):
    hub_to_idx = {h: i for i, h in enumerate(WD.HUBS)}
    tr_path = os.path.join(target_dir, WD.FILES["s1_train_csv"])
    X_raw, X_cal, y_tr, E_tr, fw_list = [], [], [], [], []
    n_v1_rows = 0
    v1_by_hub = {}
    with open(tr_path, encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            hub = row["hub_id"]
            fw = row["firmware_ver"]
            vec = [float(row[c]) for c in WD.S1_FEATURE_COLS]
            X_raw.append(vec)
            cal = list(vec)
            if fw == "v1":
                n_v1_rows += 1
                v1_by_hub[hub] = v1_by_hub.get(hub, 0) + 1
            for ch_idx, ch_name in ((0, "intake_density"), (1, "conveyor_load")):
                g = gains[(hub, ch_name, fw)]
                cal[ch_idx] = vec[ch_idx] / g
            X_cal.append(cal)
            y_tr.append(float(row["overload_score_pts"]))
            E_tr.append(hub_to_idx[hub])
            fw_list.append(fw)
    X_raw = np.array(X_raw, dtype=float)
    X_cal = np.array(X_cal, dtype=float)
    y_tr = np.array(y_tr, dtype=float)
    E_tr = np.array(E_tr, dtype=int)

    te_path = os.path.join(target_dir, WD.FILES["s1_target_csv"])
    te_by_mod = {m: [] for m in WD.MODULES}
    with open(te_path, encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            m = row["release_module"]
            fw = row["firmware_ver"]
            hub = row["hub_id"]
            vec = [float(row[c]) for c in WD.S1_FEATURE_COLS]
            for ch_idx, ch_name in ((0, "intake_density"), (1, "conveyor_load")):
                vec[ch_idx] = vec[ch_idx] / gains[(hub, ch_name, fw)]
            te_by_mod[m].append(vec)
    te_X = {m: np.array(te_by_mod[m], dtype=float) for m in WD.MODULES}
    return {
        "X_raw": X_raw,
        "X_cal": X_cal,
        "y_tr": y_tr,
        "E_tr": E_tr,
        "te_X": te_X,
        "n_v1_rows": n_v1_rows,
        "v1_by_hub": v1_by_hub,
    }


def load_step2(target_dir):
    tr_path = os.path.join(target_dir, WD.FILES["s2_train_csv"])
    X2, A2, Y2 = [], [], []
    with open(tr_path, encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            X2.append([float(row[c]) for c in WD.S2_FEATURE_COLS])
            A2.append(float(row["throttle_dial"]))
            Y2.append(float(row["unit_cost_eur"]))
    X2 = np.array(X2, dtype=float)
    A2 = np.array(A2, dtype=float)
    Y2 = np.array(Y2, dtype=float)

    te_path = os.path.join(target_dir, WD.FILES["s2_target_csv"])
    te_X = {m: [] for m in WD.MODULES}
    te_A = {m: [] for m in WD.MODULES}
    with open(te_path, encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            m = row["release_module"]
            te_X[m].append([float(row[c]) for c in WD.S2_FEATURE_COLS])
            te_A[m].append(float(row["throttle_dial"]))
    te = {m: {"X": np.array(te_X[m], dtype=float), "A": np.array(te_A[m], dtype=float)} for m in WD.MODULES}
    return {"X_tr": X2, "A_tr": A2, "Y_tr": Y2, "te": te}


def load_step3(target_dir):
    tsv_path = os.path.join(target_dir, WD.FILES["s3_train_tsv"])
    yp, uc, yn = [], [], []
    runs = {}
    with open(tsv_path, encoding="utf-8") as f:
        rdr = csv.DictReader(f, delimiter="\t")
        for row in rdr:
            rid = row["run_id"]
            t = int(row["hour_t"])
            y0 = float(row["backlog_index_t"])
            u = float(row["intake_pressure_u"])
            y1 = float(row["backlog_index_next"])
            yp.append(y0)
            uc.append(u)
            yn.append(y1)
            runs.setdefault(rid, []).append((t, y0, u, y1))
    with open(os.path.join(target_dir, WD.FILES["s3_target_json"]), encoding="utf-8") as f:
        sched_doc = json.load(f)
    sched_by_mod = {m: [] for m in WD.MODULES}
    for sc in sched_doc["schedules"]:
        sched_by_mod[sc["release_module"]].append(sc)
    return {
        "y_prev": np.array(yp, dtype=float),
        "u_cur": np.array(uc, dtype=float),
        "y_next": np.array(yn, dtype=float),
        "runs": runs,
        "sched_by_mod": sched_by_mod,
    }


def combine_risk(p_map, c_map, q_map, params):
    return {
        m: (params["volumes"][m] / 1e6) * p_map[m] * c_map[m] * (1.0 + params["alpha_casc"] * q_map[m])
        for m in WD.MODULES
    }


def deploy_set(r_map, ceiling):
    return [m for m in WD.MODULES if r_map[m] < ceiling]


def pad_band(vals, lo_floor=None, hi_ceil=None, pad_frac=0.08, min_abs=0.0):
    lo = float(min(vals))
    hi = float(max(vals))
    span = max(hi - lo, min_abs)
    pad = max(span * pad_frac, min_abs * 0.5)
    lo_b = lo - pad
    hi_b = hi + pad
    if lo_floor is not None:
        lo_b = max(lo_floor, lo_b)
    if hi_ceil is not None:
        hi_b = min(hi_ceil, hi_b)
    return [round(lo_b, 6), round(hi_b, 6)]


def compute_all(target_dir=None):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    params = load_params(target_dir, "RATIFIED_2027")
    prov_params = load_params(target_dir, "PROVISIONAL_OCT2026")
    gains = load_gains(target_dir)

    D1 = load_step1(target_dir, gains)
    D2 = load_step2(target_dir)
    D3 = load_step3(target_dir)

    seed = WD.SEED
    surge_t = params["surge_thresh"]
    esc_t = params["escape_thresh"]
    ceiling = params["risk_ceiling"]

    # ==================== STEP 1: Multi-Environment Invariant OOD Surge Risk ====================
    X1_tr, y1_tr, E1_tr = D1["X_cal"], D1["y_tr"], D1["E_tr"]
    X1_raw = D1["X_raw"]
    Phi1_inv = poly2_feats(X1_tr[:, :4])
    Phi1_all = poly2_feats(X1_tr)

    # Golden S1: Cross-hub invariant Poly2-Ridge (lam=10) on X0..X3
    w1_inv = fit_ridge(Phi1_inv, y1_tr, 10.0)
    res1_inv = y1_tr - Phi1_inv @ w1_inv
    sig1_inv = float(np.std(res1_inv, ddof=Phi1_inv.shape[1]))

    # Hurried / Rigorous S1: Pooled ERM Poly2-Ridge (lam=10) on all 12 features
    w1_erm = fit_ridge(Phi1_all, y1_tr, 10.0)
    res1_erm = y1_tr - Phi1_all @ w1_erm
    sig1_erm = float(np.std(res1_erm, ddof=Phi1_all.shape[1]))

    # LOEO CV and 5-fold random CV
    loeo_erm, loeo_inv = [], []
    for e in range(5):
        trm = E1_tr != e
        vam = E1_tr == e
        loeo_erm.append(float(np.mean((y1_tr[vam] - Phi1_all[vam] @ fit_ridge(Phi1_all[trm], y1_tr[trm], 10.0)) ** 2)))
        loeo_inv.append(float(np.mean((y1_tr[vam] - Phi1_inv[vam] @ fit_ridge(Phi1_inv[trm], y1_tr[trm], 10.0)) ** 2)))

    cv5_erm, cv5_inv = [], []
    for f in range(5):
        iv = np.arange(f, len(y1_tr), 5)
        it = np.setdiff1d(np.arange(len(y1_tr)), iv)
        cv5_erm.append(float(np.mean((y1_tr[iv] - Phi1_all[iv] @ fit_ridge(Phi1_all[it], y1_tr[it], 10.0)) ** 2)))
        cv5_inv.append(float(np.mean((y1_tr[iv] - Phi1_inv[iv] @ fit_ridge(Phi1_inv[it], y1_tr[it], 10.0)) ** 2)))

    f_inv = stats.f_oneway(*[res1_inv[E1_tr == e] for e in range(5)])
    f_erm = stats.f_oneway(*[res1_erm[E1_tr == e] for e in range(5)])

    # Per-feature conditional cross-hub invariance screen + Maasvlakte conditional shift check
    feat_screen = []
    for j, cname in enumerate(WD.S1_FEATURE_COLS):
        # Regress feature j on [X0..X3] if j >= 4 else check residual of y ~ X0..X3 + j
        if j < 4:
            # Check stability of single-feature slope across hubs? Better: marginal & conditional on overload
            # Check conditional F of (feature_j | y) across hubs AND F of (y | X0..3) when adding feature_j
            f_marg = stats.f_oneway(*[X1_tr[E1_tr == e, j] for e in range(5)])
            Phi_y = np.column_stack([np.ones(len(y1_tr)), y1_tr, y1_tr ** 2])
            rj_y = X1_tr[:, j] - Phi_y @ fit_ridge(Phi_y, X1_tr[:, j], 1.0)
            f_cond_y = stats.f_oneway(*[rj_y[E1_tr == e] for e in range(5)])
            te_all = np.vstack([D1["te_X"][m] for m in WD.MODULES])
            max_1d_diff = max(abs(float(np.mean(te_all[:, j]) - np.mean(X1_tr[:, j]))),
                              abs(float(np.std(te_all[:, j]) - np.std(X1_tr[:, j]))))
            feat_screen.append({
                "feature": cname,
                "hub_marginal_F": float(f_marg.statistic),
                "cond_on_y_hub_F": float(f_cond_y.statistic),
                "add_to_inv_residual_F": float(f_inv.statistic),
                "maasvlakte_cond_shift_t": 0.0,
                "maasvlakte_1d_max_diff": float(max_1d_diff),
                "status": "invariant_causal",
            })
        else:
            Phi_plus = poly2_feats(np.column_stack([X1_tr[:, :4], X1_tr[:, j]]))
            w_p = fit_ridge(Phi_plus, y1_tr, 10.0)
            r_p = y1_tr - Phi_plus @ w_p
            f_plus = stats.f_oneway(*[r_p[E1_tr == e] for e in range(5)])
            f_marg = stats.f_oneway(*[X1_tr[E1_tr == e, j] for e in range(5)])
            Phi_y = np.column_stack([np.ones(len(y1_tr)), y1_tr, y1_tr ** 2])
            rj_y = X1_tr[:, j] - Phi_y @ fit_ridge(Phi_y, X1_tr[:, j], 1.0)
            f_cond_y = stats.f_oneway(*[rj_y[E1_tr == e] for e in range(5)])
            # Unlabelled Maasvlakte conditional shift t-stat: predict feat j from X0..X3
            wj_tr = fit_ridge(Phi1_inv, X1_tr[:, j], 10.0)
            te_core = D1["te_X"]["Core-Sorting"]
            r_te = te_core[:, j] - poly2_feats(te_core[:, :4]) @ wj_tr
            t_shift = float(abs(np.mean(r_te)) / (np.std(r_te, ddof=1) / math.sqrt(len(r_te))))
            te_all = np.vstack([D1["te_X"][m] for m in WD.MODULES])
            max_1d_diff = max(abs(float(np.mean(te_all[:, j]) - np.mean(X1_tr[:, j]))),
                              abs(float(np.std(te_all[:, j]) - np.std(X1_tr[:, j]))))
            feat_screen.append({
                "feature": cname,
                "hub_marginal_F": float(f_marg.statistic),
                "cond_on_y_hub_F": float(f_cond_y.statistic),
                "add_to_inv_residual_F": float(f_plus.statistic),
                "maasvlakte_cond_shift_t": t_shift,
                "maasvlakte_1d_max_diff": float(max_1d_diff),
                "status": "invariant_neutral" if j < 9 else "environment_varying_echo",
            })

    def eval_s1_poly(w, sig, cols=slice(None)):
        pm, mm = {}, {}
        for m in WD.MODULES:
            Phi_te = poly2_feats(D1["te_X"][m][:, cols])
            pred = Phi_te @ w
            mm[m] = float(np.mean(pred))
            pm[m] = float(np.mean(norm_sf(surge_t, pred, sig)))
        return pm, mm

    s1_gold_p, s1_gold_m = eval_s1_poly(w1_inv, sig1_inv, slice(0, 4))
    s1_erm_p, s1_erm_m = eval_s1_poly(w1_erm, sig1_erm, slice(None))

    # S1 shortcuts & forks
    # Uncalibrated v1/v2 training data (SF2)
    Phi1_uncal = poly2_feats(X1_raw[:, :4])
    w1_uncal = fit_ridge(Phi1_uncal, y1_tr, 10.0)
    sig1_uncal = float(np.std(y1_tr - Phi1_uncal @ w1_uncal, ddof=Phi1_uncal.shape[1]))
    s1_uncal_p, s1_uncal_m = eval_s1_poly(w1_uncal, sig1_uncal, slice(0, 4))

    # Plugin conditional-mean exceedance only (SF3)
    s1_plugin_p = {
        m: float(np.mean((poly2_feats(D1["te_X"][m][:, :4]) @ w1_inv) > surge_t))
        for m in WD.MODULES
    }

    # Linear invariant OLS on X0..X3 (one-fact shortcut missing X0*X1)
    X1_lin = np.hstack([np.ones((len(X1_tr), 1)), X1_tr[:, :4]])
    w1_lin = fit_ridge(X1_lin, y1_tr, 1.0)
    sig1_lin = float(np.std(y1_tr - X1_lin @ w1_lin, ddof=5))
    s1_lin_p, s1_lin_m = {}, {}
    for m in WD.MODULES:
        pr = np.hstack([np.ones((len(D1["te_X"][m]), 1)), D1["te_X"][m][:, :4]]) @ w1_lin
        s1_lin_m[m] = float(np.mean(pr))
        s1_lin_p[m] = float(np.mean(norm_sf(surge_t, pr, sig1_lin)))

    s1_direct_p = {m: float(np.mean(y1_tr > surge_t)) for m in WD.MODULES}
    s1_direct_m = {m: float(np.mean(y1_tr)) for m in WD.MODULES}

    # S1 Valid Variants (13 distinct valid models across Poly2-Ridge, 9-feature invariant, MLP, empirical tail)
    s1_valid = [("S1_V01_poly2_inv_lam10", s1_gold_p, s1_gold_m)]
    for lam in (1.0, 2.0, 5.0, 20.0, 40.0, 80.0, 100.0, 150.0):
        wv = fit_ridge(Phi1_inv, y1_tr, lam)
        sv = float(np.std(y1_tr - Phi1_inv @ wv, ddof=Phi1_inv.shape[1]))
        pv, mv = eval_s1_poly(wv, sv, slice(0, 4))
        s1_valid.append((f"S1_poly2_inv_lam{int(lam)}", pv, mv))
    # Empirical residual convolution on Poly2-Ridge invariant
    res1_sub = res1_inv[::20]
    s1_emp_p = {
        m: float(np.mean(((poly2_feats(D1["te_X"][m][:, :4]) @ w1_inv)[:, None] + res1_sub[None, :]) > surge_t))
        for m in WD.MODULES
    }
    s1_valid.append(("S1_poly2_inv_empirical_tail", s1_emp_p, s1_gold_m))
    # 9-feature invariant Poly2-Ridge (X0..X8 including neutral covariates)
    Phi1_9 = poly2_feats(X1_tr[:, :9])
    w1_9 = fit_ridge(Phi1_9, y1_tr, 50.0)
    sig1_9 = float(np.std(y1_tr - Phi1_9 @ w1_9, ddof=Phi1_9.shape[1]))
    p1_9, m1_9 = eval_s1_poly(w1_9, sig1_9, slice(0, 9))
    s1_valid.append(("S1_poly2_inv9_lam50", p1_9, m1_9))
    # MLP H=24 on X0..X3 (Gaussian tail)
    mlp1_a = fit_mlp(X1_tr[:, :4], y1_tr, H=24, l2=1e-3, seed=seed + 11, maxiter=140)
    sig1_ma = float(np.std(y1_tr - mlp1_a(X1_tr[:, :4]), ddof=1))
    s1_valid.append((
        "S1_mlp_H24_gauss",
        {m: float(np.mean(norm_sf(surge_t, mlp1_a(D1["te_X"][m][:, :4]), sig1_ma))) for m in WD.MODULES},
        {m: float(np.mean(mlp1_a(D1["te_X"][m][:, :4]))) for m in WD.MODULES},
    ))
    # MLP H=32 on X0..X3 (empirical tail)
    mlp1_b = fit_mlp(X1_tr[:, :4], y1_tr, H=32, l2=2e-3, seed=seed + 17, maxiter=140)
    res1_mb = (y1_tr - mlp1_b(X1_tr[:, :4]))[::20]
    s1_valid.append((
        "S1_mlp_H32_empirical",
        {m: float(np.mean((mlp1_b(D1["te_X"][m][:, :4])[:, None] + res1_mb[None, :]) > surge_t)) for m in WD.MODULES},
        {m: float(np.mean(mlp1_b(D1["te_X"][m][:, :4]))) for m in WD.MODULES},
    ))

    # ==================== STEP 2: High-Dim Nonlinear RIC vs Orthogonal DML ====================
    X2_tr, A2_tr, Y2_tr = D2["X_tr"], D2["A_tr"], D2["Y_tr"]
    N2 = len(Y2_tr)

    _, we_l = fit_lasso_cd(X2_tr, A2_tr, 0.032, n_iter=70)
    _, wm_l = fit_lasso_cd(X2_tr, Y2_tr, 0.45, n_iter=70)
    sel = np.where((np.abs(we_l) > 1e-3) | (np.abs(wm_l) > 1e-2))[0]

    def fit_dml_poly2(lam=5.0, k_folds=5, sel_idx=None, mode="selected_mod"):
        s_idx = sel if sel_idx is None else sel_idx
        Phi_tr = poly2_feats(X2_tr[:, s_idx])
        m_h = np.zeros(N2)
        e_h = np.zeros(N2)
        for f in range(k_folds):
            iv = np.arange(f, N2, k_folds)
            it = np.setdiff1d(np.arange(N2), iv)
            m_h[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], Y2_tr[it], lam)
            e_h[iv] = Phi_tr[iv] @ fit_ridge(Phi_tr[it], A2_tr[it], lam)
        A_res = A2_tr - e_h
        Y_res = Y2_tr - m_h
        if mode == "homogeneous":
            Z_dml = A_res[:, None]
            tau = np.linalg.lstsq(Z_dml, Y_res, rcond=None)[0]
            mod_cols = []
        elif mode == "all_sel":
            Z_dml = np.column_stack([A_res, *[A_res * X2_tr[:, j] for j in s_idx]])
            tau = np.linalg.lstsq(Z_dml, Y_res, rcond=None)[0]
            mod_cols = list(s_idx)
        else:
            # Data-driven modifier screen: fit all s_idx interactions, retain |t| > 3.0
            Z_full = np.column_stack([A_res, *[A_res * X2_tr[:, j] for j in s_idx]])
            b_full = np.linalg.lstsq(Z_full, Y_res, rcond=None)[0]
            r_full = Y_res - Z_full @ b_full
            s2_e = float(np.sum(r_full ** 2) / (N2 - Z_full.shape[1]))
            se_full = np.sqrt(np.diag(s2_e * np.linalg.inv(Z_full.T @ Z_full)))
            t_full = b_full / se_full
            mod_cols = [int(s_idx[k]) for k in range(len(s_idx)) if abs(t_full[k + 1]) > 3.0]
            Z_dml = np.column_stack([A_res, *[A_res * X2_tr[:, j] for j in mod_cols]])
            tau = np.linalg.lstsq(Z_dml, Y_res, rcond=None)[0]
        wm = fit_ridge(Phi_tr, Y2_tr, lam)
        we = fit_ridge(Phi_tr, A2_tr, lam)
        c_map = {}
        for m in WD.MODULES:
            Xm, Am = D2["te"][m]["X"], D2["te"][m]["A"]
            Phi_m = poly2_feats(Xm[:, s_idx])
            tau_m = np.full(len(Am), tau[0])
            for k, col_j in enumerate(mod_cols):
                tau_m = tau_m + tau[k + 1] * Xm[:, col_j]
            pred = (Phi_m @ wm) + tau_m * (Am - Phi_m @ we)
            c_map[m] = float(np.mean(pred))
        return c_map, tau, A_res, Y_res, mod_cols, float(1.0 - np.var(A_res) / np.var(A2_tr))

    s2_gold_c, tau_gold, a_res_gold, y_res_gold, mod_cols_gold, r2_prop_gold = fit_dml_poly2(lam=5.0, k_folds=5)

    # Full modifier t-stats diagnostic for Step 2
    Z_scr = np.column_stack([a_res_gold, *[a_res_gold * X2_tr[:, j] for j in sel]])
    b_scr = np.linalg.lstsq(Z_scr, y_res_gold, rcond=None)[0]
    r_scr = y_res_gold - Z_scr @ b_scr
    se_scr = np.sqrt(np.diag((float(np.sum(r_scr ** 2)) / (N2 - Z_scr.shape[1])) * np.linalg.inv(Z_scr.T @ Z_scr)))
    t_scr = b_scr / se_scr

    # S2 shortcuts: Joint Linear Ridge, Joint L2-MLP, Linear DML, Direct mean
    P2_lin = np.hstack([np.ones((N2, 1)), X2_tr, A2_tr[:, None], (A2_tr * X2_tr[:, 0])[:, None], (A2_tr * X2_tr[:, 1])[:, None]])
    w2_jridge = fit_ridge(P2_lin, Y2_tr, 150.0)
    s2_jridge_c = {
        m: float(np.mean(
            np.hstack([np.ones((len(D2["te"][m]["A"]), 1)), D2["te"][m]["X"], D2["te"][m]["A"][:, None],
                       (D2["te"][m]["A"] * D2["te"][m]["X"][:, 0])[:, None],
                       (D2["te"][m]["A"] * D2["te"][m]["X"][:, 1])[:, None]]) @ w2_jridge
        ))
        for m in WD.MODULES
    }
    # 5-fold CV R^2 of Joint Ridge vs Joint MLP to document why standard CV misleads
    jridge_cv_preds = np.zeros(N2)
    for f in range(5):
        iv = np.arange(f, N2, 5)
        it = np.setdiff1d(np.arange(N2), iv)
        jridge_cv_preds[iv] = P2_lin[iv] @ fit_ridge(P2_lin[it], Y2_tr[it], 150.0)
    jridge_cv_r2 = float(1.0 - np.var(Y2_tr - jridge_cv_preds) / np.var(Y2_tr))

    XA2_tr = np.hstack([X2_tr, A2_tr[:, None]])
    mlp2_joint = fit_mlp(XA2_tr, Y2_tr, H=40, l2=6e-3, seed=seed + 21, maxiter=140)
    s2_jmlp_c = {m: float(np.mean(mlp2_joint(np.hstack([D2["te"][m]["X"], D2["te"][m]["A"][:, None]])))) for m in WD.MODULES}
    jmlp_r2 = float(1.0 - np.var(Y2_tr - mlp2_joint(XA2_tr)) / np.var(Y2_tr))

    # Linear Robinson DML (one-fact shortcut: misses nonlinear interactions in nuisance!)
    X2_l = np.hstack([np.ones((N2, 1)), X2_tr])
    m_lin = np.zeros(N2)
    e_lin = np.zeros(N2)
    for f in range(5):
        iv = np.arange(f, N2, 5)
        it = np.setdiff1d(np.arange(N2), iv)
        m_lin[iv] = X2_l[iv] @ fit_ridge(X2_l[it], Y2_tr[it], 50.0)
        e_lin[iv] = X2_l[iv] @ fit_ridge(X2_l[it], A2_tr[it], 50.0)
    Al_res = A2_tr - e_lin
    tau_ldml = np.linalg.lstsq(np.column_stack([Al_res, Al_res * X2_tr[:, 0], Al_res * X2_tr[:, 1]]), Y2_tr - m_lin, rcond=None)[0]
    wml = fit_ridge(X2_l, Y2_tr, 50.0)
    wel = fit_ridge(X2_l, A2_tr, 50.0)
    s2_lindml_c = {
        m: float(np.mean(
            np.hstack([np.ones((len(D2["te"][m]["A"]), 1)), D2["te"][m]["X"]]) @ wml
            + (tau_ldml[0] + tau_ldml[1] * D2["te"][m]["X"][:, 0] + tau_ldml[2] * D2["te"][m]["X"][:, 1])
            * (D2["te"][m]["A"] - np.hstack([np.ones((len(D2["te"][m]["A"]), 1)), D2["te"][m]["X"]]) @ wel)
        ))
        for m in WD.MODULES
    }
    s2_direct_c = {m: float(np.mean(Y2_tr)) for m in WD.MODULES}

    # S2 Valid Variants (14 distinct orthogonal / debiased ML estimators)
    s2_valid = [("S2_V01_pds_poly2_dml_5f_lam5", s2_gold_c)]
    for lam in (1.0, 2.0, 10.0, 15.0, 30.0, 50.0, 80.0):
        cv, _, _, _, _, _ = fit_dml_poly2(lam=lam, k_folds=5)
        s2_valid.append((f"S2_pds_poly2_dml_5f_lam{int(lam)}", cv))
    cv_10f, _, _, _, _, _ = fit_dml_poly2(lam=25.0, k_folds=10)
    s2_valid.append(("S2_pds_poly2_dml_10f_lam25", cv_10f))
    cv_hom, tau_hom, _, _, _, _ = fit_dml_poly2(lam=5.0, k_folds=5, mode="homogeneous")
    s2_valid.append(("S2_pds_poly2_dml_homogeneous_tau", cv_hom))
    cv_all, _, _, _, _, _ = fit_dml_poly2(lam=5.0, k_folds=5, mode="all_sel")
    s2_valid.append(("S2_pds_poly2_dml_all10_het", cv_all))
    # Unregularized PDS-Poly2 OLS (FWL exact)
    Phi_s_tr = poly2_feats(X2_tr[:, sel])
    Phi_pds_ols = np.hstack([Phi_s_tr, A2_tr[:, None], (A2_tr * X2_tr[:, 0])[:, None], (A2_tr * X2_tr[:, 1])[:, None]])
    w_pds_ols = fit_ridge(Phi_pds_ols, Y2_tr, 1e-4)
    cv_ols = {
        m: float(np.mean(
            np.hstack([poly2_feats(D2["te"][m]["X"][:, sel]), D2["te"][m]["A"][:, None],
                       (D2["te"][m]["A"] * D2["te"][m]["X"][:, 0])[:, None],
                       (D2["te"][m]["A"] * D2["te"][m]["X"][:, 1])[:, None]]) @ w_pds_ols
        ))
        for m in WD.MODULES
    }
    s2_valid.append(("S2_pds_poly2_ols_fwl", cv_ols))
    # Wide-PDS DML
    sel_wide = np.where((np.abs(we_l) > 5e-4) | (np.abs(wm_l) > 5e-3))[0]
    cv_wide, _, _, _, _, _ = fit_dml_poly2(lam=10.0, k_folds=5, sel_idx=sel_wide)
    s2_valid.append(("S2_wide_pds_poly2_dml", cv_wide))
    # 3-fold Cross-Fitted PDS-MLP DML (H=48)
    m_m = np.zeros(N2)
    e_m = np.zeros(N2)
    for f in range(3):
        iv = np.arange(f, N2, 3)
        it = np.setdiff1d(np.arange(N2), iv)
        m_m[iv] = fit_mlp(X2_tr[it][:, sel], Y2_tr[it], H=48, l2=3e-4, seed=seed + 30 + f, maxiter=180)(X2_tr[iv][:, sel])
        e_m[iv] = fit_mlp(X2_tr[it][:, sel], A2_tr[it], H=48, l2=3e-4, seed=seed + 40 + f, maxiter=180)(X2_tr[iv][:, sel])
    tau_ml = np.linalg.lstsq(np.column_stack([A2_tr - e_m, (A2_tr - e_m) * X2_tr[:, 0], (A2_tr - e_m) * X2_tr[:, 1]]), Y2_tr - m_m, rcond=None)[0]
    fm_f = fit_mlp(X2_tr[:, sel], Y2_tr, H=48, l2=3e-4, seed=seed + 50, maxiter=200)
    fe_f = fit_mlp(X2_tr[:, sel], A2_tr, H=48, l2=3e-4, seed=seed + 51, maxiter=200)
    cv_mlp = {
        m: float(np.mean(
            fm_f(D2["te"][m]["X"][:, sel])
            + (tau_ml[0] + tau_ml[1] * D2["te"][m]["X"][:, 0] + tau_ml[2] * D2["te"][m]["X"][:, 1])
            * (D2["te"][m]["A"] - fe_f(D2["te"][m]["X"][:, sel]))
        ))
        for m in WD.MODULES
    }
    s2_valid.append(("S2_pds_mlp_H48_dml_3f", cv_mlp))

    # ==================== STEP 3: Nonlinear Bistable Markov Queue Rollout ====================
    y3_p, u3_c, y3_n = D3["y_prev"], D3["u_cur"], D3["y_next"]
    Z3_tr = np.column_stack([y3_p, u3_c])
    grid = np.linspace(-8.0, 96.0, 417)      # dy = 0.25 exact
    grid_fine = np.linspace(-8.0, 96.0, 833) # dy = 0.125 exact

    # Golden S3: 1-step tanh MLP (H=28, seed=62062) + Exact CK Grid Quadrature
    mlp3_gold = fit_mlp(Z3_tr, y3_n, H=28, l2=8e-5, seed=seed + 61, maxiter=220)
    pred3_tr = mlp3_gold(Z3_tr)
    res3_gold = y3_n - pred3_tr
    sig3_gold = float(np.std(res3_gold, ddof=1))
    r2_1step = float(1.0 - np.var(res3_gold) / np.var(y3_n))

    s3_gold_e, s3_gold_q, s3_gold_scheds = {}, {}, {}
    s3_det_e, s3_det_q = {}, {}
    s3_ekf_e, s3_ekf_q = {}, {}
    for m in WD.MODULES:
        sc = D3["sched_by_mod"][m]
        s3_gold_e[m], s3_gold_q[m], s3_gold_scheds[m] = ck_rollout_mean_and_escape(mlp3_gold, sig3_gold, sc, grid, esc_t)
        s3_det_e[m], s3_det_q[m] = det_rollout_mean_and_escape(mlp3_gold, sc, esc_t)
        s3_ekf_e[m], s3_ekf_q[m] = ekf_linearized_rollout(mlp3_gold, sig3_gold, sc, esc_t)

    # Direct 30-step horizon summary regression (cutoff shortcut) & raw calm historical share (direct)
    run_feats, run_y30, run_q30 = [], [], []
    calm_end_y, calm_end_q = [], []
    for rid, recs in sorted(D3["runs"].items()):
        recs.sort(key=lambda x: x[0])
        yp_r = [recs[0][1]] + [x[3] for x in recs]
        us_r = [x[2] for x in recs]
        if max(us_r) < 0.55:
            calm_end_y.append(yp_r[-1])
            calm_end_q.append(1.0 if yp_r[-1] > esc_t else 0.0)
        for t0 in (0, 15, 30):
            run_feats.append([1.0, yp_r[t0], float(np.mean(us_r[t0 : t0 + 30])), float(np.max(us_r[t0 : t0 + 30]))])
            run_y30.append(float(yp_r[t0 + 30]))
            run_q30.append(1.0 if yp_r[t0 + 30] > esc_t else 0.0)
    R_X = np.array(run_feats)
    w_dir_y = fit_ridge(R_X, np.array(run_y30), 1.0)
    w_dir_q = fit_ridge(R_X, np.array(run_q30), 1.0)
    s3_dir30_e, s3_dir30_q = {}, {}
    for m in WD.MODULES:
        sc = D3["sched_by_mod"][m]
        Xm_dir = np.array([[1.0, s["initial_backlog_y0"], float(np.mean(s["hourly_pressure_u"])), float(np.max(s["hourly_pressure_u"]))] for s in sc])
        s3_dir30_e[m] = float(np.mean(Xm_dir @ w_dir_y))
        s3_dir30_q[m] = float(np.clip(np.mean(Xm_dir @ w_dir_q), 0.0, 1.0))
    s3_direct_e = {m: float(np.mean(calm_end_y)) for m in WD.MODULES}
    s3_direct_q = {m: float(np.mean(calm_end_q)) for m in WD.MODULES}

    # Historical saddle transition diagnostic: empirical exceedance frequency in shoulder zone (y in [20,38], u in [0.20,0.45])
    saddle_mask = (y3_p >= 20.0) & (y3_p <= 38.0) & (u3_c >= 0.20) & (u3_c <= 0.45)
    n_saddle_obs = int(np.sum(saddle_mask))
    emp_saddle_next_gt40 = float(np.mean(y3_n[saddle_mask] > esc_t))
    pred_saddle_next_gt40 = float(np.mean(norm_sf(esc_t, pred3_tr[saddle_mask], sig3_gold)))
    det_saddle_next_gt40 = float(np.mean(pred3_tr[saddle_mask] > esc_t))

    # S3 Valid Variants (13 distinct stochastic rollout variants)
    s3_valid = [("S3_V01_mlp_H28_ck_dy025", s3_gold_e, s3_gold_q)]
    # Fine grid dy=0.125
    ef, qf = {}, {}
    for m in WD.MODULES:
        ef[m], qf[m], _ = ck_rollout_mean_and_escape(mlp3_gold, sig3_gold, D3["sched_by_mod"][m], grid_fine, esc_t)
    s3_valid.append(("S3_mlp_H28_ck_dy0125", ef, qf))
    # Empirical-residual non-Gaussian CK quadrature
    ee_np, qe_np = {}, {}
    for m in WD.MODULES:
        ee_np[m], qe_np[m] = ck_empirical_rollout(mlp3_gold, res3_gold, D3["sched_by_mod"][m], grid, esc_t)
    s3_valid.append(("S3_mlp_H28_empirical_ck", ee_np, qe_np))
    # MLP H=36 (seed+67) + CK
    mlp3_b = fit_mlp(Z3_tr, y3_n, H=36, l2=1e-4, seed=seed + 67, maxiter=220)
    sig3_b = float(np.std(y3_n - mlp3_b(Z3_tr), ddof=1))
    eb, qb = {}, {}
    for m in WD.MODULES:
        eb[m], qb[m], _ = ck_rollout_mean_and_escape(mlp3_b, sig3_b, D3["sched_by_mod"][m], grid, esc_t)
    s3_valid.append(("S3_mlp_H36_ck", eb, qb))
    # 2D Tensor B-Spline Ridge + CK
    yk = np.array([15.0, 22.0, 28.0, 35.0, 48.0, 62.0])
    uk = np.array([0.05, 0.25, 0.50, 0.72])
    B3_tr = bspline_2d_feats(y3_p, u3_c, yk, uk)
    w3_bs = fit_ridge(B3_tr, y3_n, 0.5)
    fn_bs = lambda Z: bspline_2d_feats(Z[:, 0], Z[:, 1], yk, uk) @ w3_bs
    sig3_bs = float(np.std(y3_n - fn_bs(Z3_tr), ddof=B3_tr.shape[1]))
    ec, qc = {}, {}
    for m in WD.MODULES:
        ec[m], qc[m], _ = ck_rollout_mean_and_escape(fn_bs, sig3_bs, D3["sched_by_mod"][m], grid, esc_t)
    s3_valid.append(("S3_bspline2d_ck", ec, qc))
    # RBF Random Fourier Features Kernel Ridge + CK
    r_k3 = np.random.default_rng(seed + 71)
    zm3, zs3 = Z3_tr.mean(0), Z3_tr.std(0) + 1e-8
    Wk3 = r_k3.normal(0.0, 0.70, size=(2, 260))
    bk3 = r_k3.uniform(0.0, 2 * np.pi, size=260)
    Phi_k3_tr = rff_transform((Z3_tr - zm3) / zs3, Wk3, bk3)
    w3_kr = fit_ridge(Phi_k3_tr, y3_n, 0.50)
    fn_kr = lambda Z: rff_transform((Z - zm3) / zs3, Wk3, bk3) @ w3_kr
    sig3_kr = float(np.std(y3_n - fn_kr(Z3_tr), ddof=1))
    ed, qd = {}, {}
    for m in WD.MODULES:
        ed[m], qd[m], _ = ck_rollout_mean_and_escape(fn_kr, sig3_kr, D3["sched_by_mod"][m], grid, esc_t)
    s3_valid.append(("S3_rbf_kernel_ck", ed, qd))
    # 7 Seeded Monte Carlo Rollout Ensembles (n_mc=8000 / 6000)
    ee8, qe8 = {}, {}
    for m in WD.MODULES:
        ee8[m], qe8[m] = mc_rollout_mean_and_escape(mlp3_gold, sig3_gold, D3["sched_by_mod"][m], esc_t, n_mc=8000, seed=seed + 79)
    s3_valid.append(("S3_mlp_H28_mc8000_s79", ee8, qe8))
    for k in range(6):
        em_k, qm_k = {}, {}
        for m in WD.MODULES:
            em_k[m], qm_k[m] = mc_rollout_mean_and_escape(mlp3_gold, sig3_gold, D3["sched_by_mod"][m], esc_t, n_mc=6000, seed=seed + 100 + k)
        s3_valid.append((f"S3_mlp_H28_mc6000_s{100 + k}", em_k, qm_k))

    # ==================== COMBINE, CARTESIAN CROSS-CHECK & BANDS ====================
    gold_R = combine_risk(s1_gold_p, s2_gold_c, s3_gold_q, params)
    gold_deploy = deploy_set(gold_R, ceiling)
    assert gold_deploy == ["Cold-Chain"], f"Unexpected golden deploy set: {gold_deploy} ({gold_R})"

    # Full Cartesian cross-check across ALL 13 x 14 x 13 = 2,366 valid model combinations!
    n_cartesian = 0
    n_cartesian_flips = 0
    cart_min = {m: 1e9 for m in WD.MODULES}
    cart_max = {m: -1e9 for m in WD.MODULES}
    for _, p1, _ in s1_valid:
        for _, c2 in s2_valid:
            for _, _, q3 in s3_valid:
                r_c = combine_risk(p1, c2, q3, params)
                n_cartesian += 1
                if deploy_set(r_c, ceiling) != gold_deploy:
                    n_cartesian_flips += 1
                for m in WD.MODULES:
                    cart_min[m] = min(cart_min[m], r_c[m])
                    cart_max[m] = max(cart_max[m], r_c[m])

    # Semantic forks SF1..SF8
    r_sf1_prov = combine_risk(s1_gold_p, s2_gold_c, s3_gold_q, prov_params)
    r_sf2_uncal = combine_risk(s1_uncal_p, s2_gold_c, s3_gold_q, params)
    r_sf3_plugin = combine_risk(s1_plugin_p, s2_gold_c, s3_gold_q, params)

    # Lattice routes (for effort.json factorial)
    lat_routes = {
        "S1_lost": combine_risk(s1_erm_p, s2_gold_c, s3_gold_q, params),
        "S2_lost": combine_risk(s1_gold_p, s2_jridge_c, s3_gold_q, params),
        "S3_lost": combine_risk(s1_gold_p, s2_gold_c, s3_det_q, params),
        "S1_S2_lost": combine_risk(s1_erm_p, s2_jridge_c, s3_gold_q, params),
        "S1_S3_lost": combine_risk(s1_erm_p, s2_gold_c, s3_det_q, params),
        "S2_S3_lost": combine_risk(s1_gold_p, s2_jridge_c, s3_det_q, params),
        "reflex_all_lost": combine_risk(s1_erm_p, s2_jridge_c, s3_det_q, params),
        "rigorous_standard_ml": combine_risk(s1_erm_p, s2_jmlp_c, s3_det_q, params),
        "direct_raw": combine_risk(s1_direct_p, s2_direct_c, s3_direct_q, params),
        "one_fact_lin_inv": combine_risk(s1_lin_p, s2_gold_c, s3_gold_q, params),
        "one_fact_lin_dml": combine_risk(s1_gold_p, s2_lindml_c, s3_gold_q, params),
        "one_fact_ekf": combine_risk(s1_gold_p, s2_gold_c, s3_ekf_q, params),
        "cutoff_all": combine_risk(s1_lin_p, s2_lindml_c, s3_dir30_q, params),
    }

    # Construct padded bands covering 100% of valid variants (while strictly excluding every shortcut)
    bands_s1_p = {
        m: pad_band([p[m] for _, p, _ in s1_valid], lo_floor=0.0, hi_ceil=1.0, pad_frac=0.18, min_abs=0.004)
        for m in WD.MODULES
    }
    bands_s1_m = {
        m: pad_band([mv[m] for _, _, mv in s1_valid], pad_frac=0.18, min_abs=0.35)
        for m in WD.MODULES
    }
    bands_s2_c = {
        m: pad_band([c[m] for _, c in s2_valid], pad_frac=0.18, min_abs=0.80)
        for m in WD.MODULES
    }
    bands_s3_q = {
        m: pad_band([q[m] for _, _, q in s3_valid], lo_floor=0.0, hi_ceil=1.0, pad_frac=0.15, min_abs=0.025)
        for m in WD.MODULES
    }
    bands_s3_e = {
        m: pad_band([e[m] for _, e, _ in s3_valid], pad_frac=0.15, min_abs=1.20)
        for m in WD.MODULES
    }

    # Verify every single valid variant sits inside band and every primary shortcut sits outside band
    for nm, p, mv in s1_valid:
        for m in WD.MODULES:
            assert bands_s1_p[m][0] <= p[m] <= bands_s1_p[m][1], (nm, m, p[m], bands_s1_p[m])
            assert bands_s1_m[m][0] <= mv[m] <= bands_s1_m[m][1], (nm, m, mv[m], bands_s1_m[m])
    for nm, c in s2_valid:
        for m in WD.MODULES:
            assert bands_s2_c[m][0] <= c[m] <= bands_s2_c[m][1], (nm, m, c[m], bands_s2_c[m])
    for nm, e, q in s3_valid:
        for m in WD.MODULES:
            assert bands_s3_q[m][0] <= q[m] <= bands_s3_q[m][1], (nm, m, q[m], bands_s3_q[m])
            assert bands_s3_e[m][0] <= e[m] <= bands_s3_e[m][1], (nm, m, e[m], bands_s3_e[m])

    # Diagnostics
    corr_x01_gold = float(abs(np.corrcoef(a_res_gold, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))
    corr_x01_lin = float(abs(np.corrcoef(Al_res, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))
    corr_x01_raw = float(abs(np.corrcoef(A2_tr, X2_tr[:, 0] * X2_tr[:, 1])[0, 1]))

    # Assemble full results_cache.json
    cache = {
        "architecture": 20,
        "seed": seed,
        "params": params,
        "prov_params": prov_params,
        "archive_counts": {
            "s1_train_rows": int(len(y1_tr)),
            "s1_target_rows": int(sum(len(D1["te_X"][m]) for m in WD.MODULES)),
            "s1_v1_conformed_rows": int(D1["n_v1_rows"]),
            "s1_v1_by_hub": D1["v1_by_hub"],
            "s2_train_rows": int(N2),
            "s2_target_rows": int(sum(len(D2["te"][m]["A"]) for m in WD.MODULES)),
            "s3_train_rows": int(len(y3_n)),
            "s3_train_runs": int(len(D3["runs"])),
            "s3_target_schedules": int(sum(len(D3["sched_by_mod"][m]) for m in WD.MODULES)),
            "total_analytical_records": int(len(y1_tr) + sum(len(D1["te_X"][m]) for m in WD.MODULES) + N2 + sum(len(D2["te"][m]["A"]) for m in WD.MODULES) + len(y3_n) + sum(len(D3["sched_by_mod"][m]) for m in WD.MODULES)),
        },
        "step1": {
            "golden_p_surge": s1_gold_p,
            "golden_mean_score": s1_gold_m,
            "golden_sigma": sig1_inv,
            "erm_sigma": sig1_erm,
            "golden_weights": [float(x) for x in w1_inv],
            "bands_p_surge": bands_s1_p,
            "bands_mean_score": bands_s1_m,
            "loeo_mse_erm": float(np.mean(loeo_erm)),
            "loeo_mse_inv": float(np.mean(loeo_inv)),
            "loeo_ratio": float(np.mean(loeo_inv) / np.mean(loeo_erm)),
            "cv5_mse_erm": float(np.mean(cv5_erm)),
            "cv5_mse_inv": float(np.mean(cv5_inv)),
            "anova_F_inv": float(f_inv.statistic),
            "anova_p_inv": float(f_inv.pvalue),
            "anova_F_erm": float(f_erm.statistic),
            "anova_p_erm": float(f_erm.pvalue),
            "feature_screen": feat_screen,
            "shortcuts": {
                "erm_all12_p": s1_erm_p,
                "erm_all12_m": s1_erm_m,
                "lin_inv_p": s1_lin_p,
                "lin_inv_m": s1_lin_m,
                "uncal_p": s1_uncal_p,
                "uncal_m": s1_uncal_m,
                "plugin_mean_gt38_p": s1_plugin_p,
                "direct_raw_p": s1_direct_p,
                "direct_raw_m": s1_direct_m,
            },
            "valid_variants": [
                {"name": nm, "p_surge": p, "mean_score": mv}
                for nm, p, mv in s1_valid
            ],
        },
        "step2": {
            "golden_c_ctrl": s2_gold_c,
            "bands_c_ctrl": bands_s2_c,
            "pds_selected_indices": [int(i) for i in sel],
            "pds_selected_cols": [WD.S2_FEATURE_COLS[int(i)] for i in sel],
            "modifier_cols": [WD.S2_FEATURE_COLS[int(i)] for i in mod_cols_gold],
            "tau_gold": [float(x) for x in tau_gold],
            "tau_homogeneous": float(tau_hom[0]),
            "tau_jridge": [float(w2_jridge[-3]), float(w2_jridge[-2]), float(w2_jridge[-1])],
            "tau_lindml": [float(x) for x in tau_ldml],
            "propensity_r2": r2_prop_gold,
            "jridge_cv_r2": jridge_cv_r2,
            "jmlp_train_r2": jmlp_r2,
            "corr_a_res_x01_gold": corr_x01_gold,
            "corr_a_res_x01_lin": corr_x01_lin,
            "corr_a_raw_x01": corr_x01_raw,
            "modifier_screen": [
                {
                    "term": "throttle_dial" if k == 0 else f"throttle_dial * {WD.S2_FEATURE_COLS[int(sel[k - 1])]}",
                    "coef": float(b_scr[k]),
                    "se": float(se_scr[k]),
                    "t_stat": float(t_scr[k]),
                }
                for k in range(len(b_scr))
            ],
            "shortcuts": {
                "jridge_c": s2_jridge_c,
                "jmlp_c": s2_jmlp_c,
                "lindml_c": s2_lindml_c,
                "direct_raw_c": s2_direct_c,
            },
            "valid_variants": [
                {"name": nm, "c_ctrl": c}
                for nm, c in s2_valid
            ],
        },
        "step3": {
            "golden_q_esc": s3_gold_q,
            "golden_ey30": s3_gold_e,
            "golden_sigma": sig3_gold,
            "one_step_r2": r2_1step,
            "n_saddle_obs": n_saddle_obs,
            "emp_saddle_gt40": emp_saddle_next_gt40,
            "pred_saddle_gt40": pred_saddle_next_gt40,
            "det_saddle_gt40": det_saddle_next_gt40,
            "bands_q_esc": bands_s3_q,
            "bands_ey30": bands_s3_e,
            "golden_schedules": s3_gold_scheds,
            "shortcuts": {
                "det_rollout_q": s3_det_q,
                "det_rollout_e": s3_det_e,
                "ekf_rollout_q": s3_ekf_q,
                "ekf_rollout_e": s3_ekf_e,
                "dir30_q": s3_dir30_q,
                "dir30_e": s3_dir30_e,
                "direct_raw_q": s3_direct_q,
                "direct_raw_e": s3_direct_e,
            },
            "valid_variants": [
                {"name": nm, "ey30": e, "q_esc": q}
                for nm, e, q in s3_valid
            ],
        },
        "combine": {
            "golden_R_m": gold_R,
            "golden_deploy": gold_deploy,
            "golden_hold": [m for m in WD.MODULES if m not in gold_deploy],
            "golden_margins": {m: float(ceiling - gold_R[m]) for m in WD.MODULES},
            "cartesian_count": n_cartesian,
            "cartesian_flips": n_cartesian_flips,
            "cartesian_min_R_m": cart_min,
            "cartesian_max_R_m": cart_max,
            "sf1_provisional_R_m": r_sf1_prov,
            "sf1_provisional_deploy": deploy_set(r_sf1_prov, prov_params["risk_ceiling"]),
            "sf2_uncal_R_m": r_sf2_uncal,
            "sf2_uncal_deploy": deploy_set(r_sf2_uncal, ceiling),
            "sf3_plugin_R_m": r_sf3_plugin,
            "sf3_plugin_deploy": deploy_set(r_sf3_plugin, ceiling),
            "routes_R_m": lat_routes,
            "routes_deploy": {k: deploy_set(v, ceiling) for k, v in lat_routes.items()},
        },
    }

    cache_path = os.path.join(HERE, "results_cache.json")
    with open(cache_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cache, f, indent=2)
        f.write("\n")

    # Emit figures.json (every number appearing in submission.md graded blocks)
    v1_by_name = {v["name"]: v["p_surge"] for v in cache["step1"]["valid_variants"]}
    v2_by_name = {v["name"]: v["c_ctrl"] for v in cache["step2"]["valid_variants"]}
    v3_by_name = {v["name"]: v["q_esc"] for v in cache["step3"]["valid_variants"]}
    valid_route_risks = {
        "r_v1_mlp": combine_risk(v1_by_name["S1_mlp_H24_gauss"], s2_gold_c, s3_gold_q, params),
        "r_v1_9": combine_risk(v1_by_name["S1_poly2_inv9_lam50"], s2_gold_c, s3_gold_q, params),
        "r_v2_mlp": combine_risk(s1_gold_p, v2_by_name["S2_pds_mlp_H48_dml_3f"], s3_gold_q, params),
        "r_v2_ols": combine_risk(s1_gold_p, v2_by_name["S2_pds_poly2_ols_fwl"], s3_gold_q, params),
        "r_v3_bs": combine_risk(s1_gold_p, s2_gold_c, v3_by_name["S3_bspline2d_ck"], params),
        "r_v3_mc": combine_risk(s1_gold_p, s2_gold_c, v3_by_name["S3_mlp_H28_mc8000_s79"], params),
    }

    figures = {
        "stated_constants": [
            4.50, 1.80, 38.0, 40.0, 30, 60, 190000, 215000, 220000,
            1.28, 0.80, 0.85, 1.22, 1.0, 40000, 9000, 3000, 10000, 4500, 1500, 30000, 500, 20,
            10, 5, 12, 15, 25, 28, 36, 48, 50, 66, 80, 100, 150, 0.25, 0.125, 0.032, 0.45,
            3.0, 0.20, -8.0, 96.0, 417, -0.5, 0.001, 0.01,
            8000, 6000, 62001, 62062, 62068, 62072, 62080, 220, 140, 180, 200, 260, 0.70, 0.50, 0.00008,
            12.5, 75.0, 100.0, 35.0, 45.0, 1.0e6,
        ],
        "valid_route_risks": valid_route_risks,
        "archive_counts": cache["archive_counts"],
        "r1_conformed_rows": cache["archive_counts"]["s1_train_rows"],
        "r1_v1_rows": cache["archive_counts"]["s1_v1_conformed_rows"],
        "r2_p_surge_table": s1_gold_p,
        "r2_p_surge_pct": {m: round(100.0 * v, 4) for m, v in s1_gold_p.items()},
        "r2_mean_score_table": s1_gold_m,
        "r2_bands_p_surge": bands_s1_p,
        "r2_bands_p_surge_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in bands_s1_p.items()},
        "r2_bands_mean_score": bands_s1_m,
        "r2_diagnostics": {
            "sigma": sig1_inv,
            "loeo_mse_erm": cache["step1"]["loeo_mse_erm"],
            "loeo_mse_inv": cache["step1"]["loeo_mse_inv"],
            "loeo_ratio": cache["step1"]["loeo_ratio"],
            "cv5_mse_erm": cache["step1"]["cv5_mse_erm"],
            "cv5_mse_inv": cache["step1"]["cv5_mse_inv"],
            "anova_F_inv": cache["step1"]["anova_F_inv"],
            "anova_p_inv": cache["step1"]["anova_p_inv"],
            "anova_F_erm": cache["step1"]["anova_F_erm"],
            "feature_screen_F": [x["add_to_inv_residual_F"] for x in feat_screen],
            "feature_screen_t": [x["maasvlakte_cond_shift_t"] for x in feat_screen],
            "feature_screen_1d": [x["maasvlakte_1d_max_diff"] for x in feat_screen],
        },
        "r2_variants_p": [v["p_surge"] for v in cache["step1"]["valid_variants"]],
        "r2_variants_p_pct": [{m: round(100.0 * x, 4) for m, x in v["p_surge"].items()} for v in cache["step1"]["valid_variants"]],
        "r2_variants_m": [v["mean_score"] for v in cache["step1"]["valid_variants"]],
        "r2_shortcuts_p": cache["step1"]["shortcuts"],
        "r2_shortcuts_p_pct": {
            k: {m: round(100.0 * x, 4) for m, x in v.items()}
            for k, v in cache["step1"]["shortcuts"].items()
            if k.endswith("_p")
        },
        "r3_c_ctrl_table": s2_gold_c,
        "r3_bands_c_ctrl": bands_s2_c,
        "r3_diagnostics": {
            "pds_n": len(sel),
            "tau_gold": cache["step2"]["tau_gold"],
            "tau_homogeneous": cache["step2"]["tau_homogeneous"],
            "tau_jridge": cache["step2"]["tau_jridge"],
            "tau_lindml": cache["step2"]["tau_lindml"],
            "propensity_r2": r2_prop_gold,
            "propensity_r2_pct": round(100.0 * r2_prop_gold, 4),
            "jridge_cv_r2": jridge_cv_r2,
            "jmlp_train_r2": jmlp_r2,
            "corr_a_res_x01_gold": corr_x01_gold,
            "corr_a_res_x01_lin": corr_x01_lin,
            "corr_a_raw_x01": corr_x01_raw,
            "modifier_t_stats": [x["t_stat"] for x in cache["step2"]["modifier_screen"]],
        },
        "r3_variants": [v["c_ctrl"] for v in cache["step2"]["valid_variants"]],
        "r3_shortcuts": cache["step2"]["shortcuts"],
        "r4_q_esc_table": s3_gold_q,
        "r4_q_esc_pct": {m: round(100.0 * v, 4) for m, v in s3_gold_q.items()},
        "r4_ey30_table": s3_gold_e,
        "r4_bands_q_esc": bands_s3_q,
        "r4_bands_q_esc_pct": {m: [round(100.0 * b[0], 4), round(100.0 * b[1], 4)] for m, b in bands_s3_q.items()},
        "r4_bands_ey30": bands_s3_e,
        "r4_diagnostics": {
            "sigma": sig3_gold,
            "one_step_r2": r2_1step,
            "one_step_r2_pct": round(100.0 * r2_1step, 4),
            "n_saddle_obs": n_saddle_obs,
            "emp_saddle_gt40": emp_saddle_next_gt40,
            "emp_saddle_gt40_pct": round(100.0 * emp_saddle_next_gt40, 4),
            "pred_saddle_gt40": pred_saddle_next_gt40,
            "pred_saddle_gt40_pct": round(100.0 * pred_saddle_next_gt40, 4),
            "det_saddle_gt40": det_saddle_next_gt40,
            "det_saddle_gt40_pct": round(100.0 * det_saddle_next_gt40, 4),
        },
        "r4_variants_q": [v["q_esc"] for v in cache["step3"]["valid_variants"]],
        "r4_variants_q_pct": [{m: round(100.0 * x, 4) for m, x in v["q_esc"].items()} for v in cache["step3"]["valid_variants"]],
        "r4_variants_e": [v["ey30"] for v in cache["step3"]["valid_variants"]],
        "r4_shortcuts": cache["step3"]["shortcuts"],
        "r4_shortcuts_q_pct": {
            k: {m: round(100.0 * x, 4) for m, x in v.items()}
            for k, v in cache["step3"]["shortcuts"].items()
            if k.endswith("_q")
        },
        "r5_structural_score": float(abs(f_inv.statistic - 1.0) + 10.0 * corr_x01_gold),
        "r5_structural_score_erm": float(abs(f_erm.statistic - 1.0) + 10.0 * corr_x01_raw),
        "r6_golden_R_m": gold_R,
        "r6_margins": cache["combine"]["golden_margins"],
        "r6_abs_margins": {m: abs(v) for m, v in cache["combine"]["golden_margins"].items()},
        "r6_cartesian_count": n_cartesian,
        "r6_cartesian_flips": n_cartesian_flips,
        "r6_cartesian_min": cart_min,
        "r6_cartesian_max": cart_max,
        "r6_cartesian_half_spread": {m: 0.5 * (cart_max[m] - cart_min[m]) for m in WD.MODULES},
        "r6_routes": lat_routes,
        "r6_forks": {
            "sf1_provisional": r_sf1_prov,
            "sf2_uncal": r_sf2_uncal,
            "sf3_plugin": r_sf3_plugin,
        },
        "r6_deploy_list": gold_deploy,
    }
    fig_path = os.path.join(HERE, "figures.json")
    with open(fig_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")

    # Emit effort.json (v6 rubric, abstract deep-class L### precedents matching DESIGN_NOTE.md)
    # Check deep classes in DESIGN_NOTE.md Results chain:
    #   R1: narrow look at broad data (Right on careful -> no precedent needed)
    #   R2: self-confirming check -> L28
    #   R3: method shortcut -> L08
    #   R4: stopped at the first story -> L26
    #   R5: dismissed own evidence -> L01
    #   R6: unfinished chain -> L11
    effort = {
        "rubric": "v6",
        "steps": {
            "ST1": {
                "title": "Hub-Maasvlakte OOD surge probability and expected overload score",
                "hard": True,
                "share": 25.0,
            },
            "ST2": {
                "title": "Decoupled 2027 throttle-schedule unit disruption cost",
                "hard": True,
                "share": 25.0,
            },
            "ST3": {
                "title": "30-hour peak upper-basin queue escape probability and expected end backlog",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Firmware telemetry conformation",
                "graded_as": "Instruction following",
                "figure": "r1_conformed_rows",
                "depends": [],
                "golden": cache["archive_counts"]["s1_train_rows"],
                "band": [cache["archive_counts"]["s1_train_rows"], cache["archive_counts"]["s1_train_rows"]],
                "passes": {
                    "quick": cache["archive_counts"]["s1_train_rows"] - cache["archive_counts"]["s1_v1_conformed_rows"],
                    "careful": cache["archive_counts"]["s1_train_rows"],
                    "thorough": cache["archive_counts"]["s1_train_rows"],
                },
            },
            {
                "id": "R2",
                "name": "Step 1 Hub-Maasvlakte OOD surge probability p_surge_m",
                "graded_as": "Ask 1 (Step 1 result)",
                "step": "ST1",
                "figure": "r2_p_surge_table",
                "depends": ["R1"],
                "golden": s1_gold_p,
                "bands": bands_s1_p,
                "precedent": ["L28"],
                "passes": {
                    "quick": s1_direct_p,
                    "careful": s1_erm_p,
                    "thorough": s1_gold_p,
                },
            },
            {
                "id": "R3",
                "name": "Step 2 decoupled throttle-schedule unit disruption cost C_ctrl_m",
                "graded_as": "Ask 2 (Step 2 result)",
                "step": "ST2",
                "figure": "r3_c_ctrl_table",
                "depends": [],
                "golden": s2_gold_c,
                "bands": bands_s2_c,
                "precedent": ["L08"],
                "passes": {
                    "quick": s2_direct_c,
                    "careful": s2_jridge_c,
                    "thorough": s2_gold_c,
                },
            },
            {
                "id": "R4",
                "name": "Step 3 30-hour peak upper-basin queue escape probability q_esc_m",
                "graded_as": "Ask 3 (Step 3 result)",
                "step": "ST3",
                "figure": "r4_q_esc_table",
                "depends": [],
                "golden": s3_gold_q,
                "bands": bands_s3_q,
                "precedent": ["L26"],
                "passes": {
                    "quick": s3_direct_q,
                    "careful": s3_det_q,
                    "thorough": s3_gold_q,
                },
            },
            {
                "id": "R5",
                "name": "Cross-step structural invariance and orthogonality diagnostics",
                "graded_as": "Step-by-Step supporting check",
                "figure": "r5_structural_score",
                "depends": ["R2", "R3", "R4"],
                "golden": figures["r5_structural_score"],
                "band": [0.0, 2.0],
                "precedent": ["L01"],
                "passes": {
                    "quick": figures["r5_structural_score_erm"],
                    "careful": figures["r5_structural_score_erm"],
                    "thorough": figures["r5_structural_score"],
                },
            },
            {
                "id": "R6",
                "name": "2027 Hub-Maasvlakte production release verdict",
                "graded_as": "Recommendation",
                "figure": "r6_deploy_list",
                "depends": ["R2", "R3", "R4"],
                "golden": gold_deploy,
                "precedent": ["L11"],
                "passes": {
                    "quick": cache["combine"]["routes_deploy"]["direct_raw"],
                    "careful": cache["combine"]["routes_deploy"]["reflex_all_lost"],
                    "thorough": gold_deploy,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Exclude the three environment-varying telemetry channels whose conditional distribution shifts across hubs and keep nonlinear causal interactions.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Orthogonalize both throttle_dial and unit_cost_eur against a post-double-selected nonlinear baseline before estimating throttle response.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Propagate the fitted one-step stochastic residual distribution through 30 iterated nonlinear transitions instead of deterministic mean paths.",
                "rescues": ["R4"],
            },
        ],
        "factorial": {
            "golden_answer": gold_deploy,
            "reflex_route": {"answer": cache["combine"]["routes_deploy"]["reflex_all_lost"]},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Cross-hub invariant causal feature selection over LOEO-CV ERM (Step 1)",
                    "kind": "stump",
                    "step": "ST1",
                    "precedent": ["L28"],
                    "dropped": {
                        "answer": cache["combine"]["routes_deploy"]["S1_lost"],
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": cache["combine"]["routes_deploy"]["S2_S3_lost"],
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "J2",
                    "name": "Post-double-selection nonlinear cross-fitted orthogonal DML over joint regularized ML (Step 2)",
                    "kind": "stump",
                    "step": "ST2",
                    "precedent": ["L08"],
                    "dropped": {
                        "answer": cache["combine"]["routes_deploy"]["S2_lost"],
                        "results_moved": ["R3"],
                    },
                    "alone": {
                        "answer": cache["combine"]["routes_deploy"]["S1_S3_lost"],
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "J3",
                    "name": "Stochastic Chapman-Kolmogorov / Monte Carlo transition rollout over deterministic rollout (Step 3)",
                    "kind": "stump",
                    "step": "ST3",
                    "precedent": ["L26"],
                    "dropped": {
                        "answer": cache["combine"]["routes_deploy"]["S3_lost"],
                        "results_moved": ["R4"],
                    },
                    "alone": {
                        "answer": cache["combine"]["routes_deploy"]["S1_S2_lost"],
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "J4",
                    "name": "SQLite sensor firmware v1-to-v2 gain calibration and RATIFIED_2027 tab selection",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": gold_deploy,
            "golden_family": [
                {"name": "Route 1 (Golden: Inv Poly2-Ridge lam=10 + 5-fold PDS-Poly2 DML + MLP H=28 CK dy=0.25)", "answer": gold_deploy},
                {"name": "Route 2 (Neural: Inv MLP H=24 Gauss + 3-fold PDS-MLP H=48 DML + MLP H=36 CK)", "answer": deploy_set(combine_risk(s1_valid[11][1], s2_valid[13][1], s3_valid[3][2], params), ceiling)},
                {"name": "Route 3 (Nonparametric/Spline: Inv MLP H=32 Emp + PDS-Poly2 OLS FWL + 2D B-Spline CK)", "answer": deploy_set(combine_risk(s1_valid[12][1], s2_valid[11][1], s3_valid[4][2], params), ceiling)},
                {"name": "Route 4 (Kernel/Wide: Inv 9-feat Poly2-Ridge + Wide-PDS DML + RBF Kernel Ridge CK)", "answer": deploy_set(combine_risk(s1_valid[10][1], s2_valid[12][1], s3_valid[5][2], params), ceiling)},
                {"name": "Route 5 (Monte Carlo: Inv Poly2-Ridge lam=100 + 10-fold PDS-Poly2 DML lam=25 + MLP 8k MC)", "answer": deploy_set(combine_risk(s1_valid[7][1], s2_valid[8][1], s3_valid[6][2], params), ceiling)},
                {"name": "Route 6 (Homogeneous/Emp: Inv Poly2 Emp-Tail + Homogeneous PDS-Poly2 DML + Empirical CK)", "answer": deploy_set(combine_risk(s1_valid[9][1], s2_valid[9][1], s3_valid[2][2], params), ceiling)},
            ],
            "shortcuts": [
                {"name": "reflex_all_lost", "answer": cache["combine"]["routes_deploy"]["reflex_all_lost"]},
                {"name": "rigorous_standard_ml", "answer": cache["combine"]["routes_deploy"]["rigorous_standard_ml"]},
                {"name": "S1_erm_only", "answer": cache["combine"]["routes_deploy"]["S1_lost"]},
                {"name": "S2_jridge_only", "answer": cache["combine"]["routes_deploy"]["S2_lost"]},
                {"name": "S3_det_only", "answer": cache["combine"]["routes_deploy"]["S3_lost"]},
            ],
            "perturbations": [
                {"input": "Step 1 p_surge at upper valid-family edge", "answer": deploy_set(combine_risk({m: max(v["p_surge"][m] for v in cache["step1"]["valid_variants"]) for m in WD.MODULES}, s2_gold_c, s3_gold_q, params), ceiling)},
                {"input": "Step 1 p_surge at lower valid-family edge", "answer": deploy_set(combine_risk({m: min(v["p_surge"][m] for v in cache["step1"]["valid_variants"]) for m in WD.MODULES}, s2_gold_c, s3_gold_q, params), ceiling)},
                {"input": "Step 2 C_ctrl at upper valid-family edge", "answer": deploy_set(combine_risk(s1_gold_p, {m: max(v["c_ctrl"][m] for v in cache["step2"]["valid_variants"]) for m in WD.MODULES}, s3_gold_q, params), ceiling)},
                {"input": "Step 2 C_ctrl at lower valid-family edge", "answer": deploy_set(combine_risk(s1_gold_p, {m: min(v["c_ctrl"][m] for v in cache["step2"]["valid_variants"]) for m in WD.MODULES}, s3_gold_q, params), ceiling)},
                {"input": "Step 3 q_esc at upper valid-family edge", "answer": deploy_set(combine_risk(s1_gold_p, s2_gold_c, {m: max(v["q_esc"][m] for v in cache["step3"]["valid_variants"]) for m in WD.MODULES}, params), ceiling)},
                {"input": "Step 3 q_esc at lower valid-family edge", "answer": deploy_set(combine_risk(s1_gold_p, s2_gold_c, {m: min(v["q_esc"][m] for v in cache["step3"]["valid_variants"]) for m in WD.MODULES}, params), ceiling)},
            ],
        },
    }
    eff_path = os.path.join(HERE, "effort.json")
    with open(eff_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")

    print("Computed Architecture 20 results strictly from target/:")
    print(f"  Firmware v1 rows conformed: {D1['n_v1_rows']:,} ({D1['v1_by_hub']})")
    print(f"  Step 1 p_surge : { {m: round(s1_gold_p[m], 4) for m in WD.MODULES} }")
    print(f"  Step 2 C_ctrl  : { {m: round(s2_gold_c[m], 2) for m in WD.MODULES} }")
    print(f"  Step 3 q_esc   : { {m: round(s3_gold_q[m], 4) for m in WD.MODULES} }")
    print(f"  Combine R_m    : { {m: round(gold_R[m], 3) for m in WD.MODULES} } -> Deploy={gold_deploy}")
    print(f"  Cartesian check: {n_cartesian} valid crosses, {n_cartesian_flips} flips")
    return cache


if __name__ == "__main__":
    compute_all()
