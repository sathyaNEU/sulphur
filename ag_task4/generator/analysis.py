#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/analysis.py -- Reads ONLY from target/ and computes all golden figures,
all 14 defensible structural variants per step, all rivals (including adversarial ML/DML), figures.json, and effort.json.
"""
import csv
import itertools
import json
import os
import sqlite3
import sys
import numpy as np
import openpyxl
from scipy.optimize import minimize
from scipy.stats import chi2
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import KFold

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))


def _parse_cz(s):
    return float(str(s).strip().replace(",", "."))


def load_params(target_dir):
    with open(os.path.join(target_dir, "vlmura_tariff_engineering_parameters.json"), encoding="utf-8") as fh:
        return json.load(fh)


def welfare_czk_m(params, b1, b2, b3, tau):
    q0 = float(params["baseline_metropolitan_draw_mm3_yr"])
    alpha = float(params["ring_fenced_stormwater_retrofit_share"])
    kappa = float(params["convex_retrofit_deployment_friction_czk_m_inv"])
    q_rem = max(q0 - b1 * tau, 0.0)
    rev = tau * q_rem
    a_ret = alpha * rev
    scarc = b3 * (b1 * tau / 12.0) * q_rem
    ret = (b2 - 1.0) * a_ret - 0.5 * kappa * (a_ret ** 2)
    dwl = 0.5 * b1 * (tau ** 2)
    return {
        "tau": int(tau),
        "curtailed_mm3_yr": float(b1 * tau),
        "remaining_mm3_yr": float(q_rem),
        "gross_receipts_czk_m": float(rev),
        "retrofit_fund_czk_m": float(a_ret),
        "scarcity_relief_czk_m": float(scarc),
        "net_retrofit_benefit_czk_m": float(ret),
        "consumer_dwl_czk_m": float(dwl),
        "net_welfare_czk_m": float(scarc + ret - dwl),
    }


def optimal_dial(params, b1, b2, b3):
    tiers = [int(t) for t in params["statutory_surcharge_tiers_czk_m3"]]
    rows = [welfare_czk_m(params, b1, b2, b3, t) for t in tiers]
    ws = np.array([r["net_welfare_czk_m"] for r in rows], dtype=float)
    idx = int(np.argmax(ws))
    sw = np.sort(ws)[::-1]
    return tiers[idx], float(sw[0] - sw[1]), rows


def analyze_step1(target_dir, params):
    with open(os.path.join(target_dir, "vltava_service_block_directory.json"), encoding="utf-8") as fh:
        dir_data = json.load(fh)["blocks"]
    block_class = {r["block_id"]: (1 if r["customer_class"] == "COMMERCIAL" else 0) for r in dir_data}
    blocks_sorted = sorted(block_class.keys())
    b_idx = {bid: i for i, bid in enumerate(blocks_sorted)}
    N = len(blocks_sorted)
    years = [2021, 2022, 2023, 2024, 2025]
    y_idx = {yr: t for t, yr in enumerate(years)}
    T = len(years)

    X = np.full((N, T), np.nan)
    Y = np.full((N, T), np.nan)
    W = np.full((N, T), np.nan)
    is_comm = np.array([block_class[b] for b in blocks_sorted], dtype=int)
    n_legacy_rows = 0
    n_rows = 0

    with open(os.path.join(target_dir, "vltava_service_block_billing_panel.csv"), encoding="utf-8") as fh:
        rd = csv.DictReader(fh, delimiter=";")
        for r in rd:
            n_rows += 1
            i = b_idx[r["block_id"].strip()]
            t = y_idx[int(r["fiscal_year"])]
            val_x = _parse_cz(r["surcharge_reported"])
            if r["tariff_unit"].strip() == "CZK/1000m3":
                val_x /= 1000.0
                n_legacy_rows += 1
            X[i, t] = val_x
            Y[i, t] = _parse_cz(r["annual_draw_m3_per_conn"])
            W[i, t] = _parse_cz(r["cooling_degree_idx"])

    assert not np.isnan(X).any() and not np.isnan(Y).any() and not np.isnan(W).any()
    assert n_rows == N * T and n_legacy_rows == N

    res_sh = float(params["metropolitan_connection_weights"]["residential_share"])
    comm_sh = float(params["metropolitan_connection_weights"]["commercial_share"])

    def fit_sub(mask):
        Yg, Xg, Wg = Y[mask], X[mask], W[mask]
        ng = Yg.shape[0]
        Yc = Yg - Yg.mean(axis=0, keepdims=True)
        Xc = Xg - Xg.mean(axis=0, keepdims=True)
        Wc = Wg - Wg.mean(axis=0, keepdims=True)

        b_pool = float(np.linalg.lstsq(np.column_stack([Xc.ravel(), Wc.ravel()]), Yc.ravel(), rcond=None)[0][0])

        Yw = Yc - Yc.mean(axis=1, keepdims=True)
        Xw = Xc - Xc.mean(axis=1, keepdims=True)
        Ww = Wc - Wc.mean(axis=1, keepdims=True)
        c_tw = np.linalg.lstsq(np.column_stack([Xw.ravel(), Ww.ravel()]), Yw.ravel(), rcond=None)[0]
        b_twfe = float(c_tw[0])
        r2_twfe = float(1.0 - np.var(Yw.ravel() - np.column_stack([Xw.ravel(), Ww.ravel()]) @ c_tw) / np.var(Yw.ravel()))

        dY = np.diff(Yc, axis=1)
        dX = np.diff(Xc, axis=1)
        dW = np.diff(Wc, axis=1)
        b_fd = float(np.linalg.lstsq(np.column_stack([dX.ravel(), dW.ravel()]), dY.ravel(), rcond=None)[0][0])

        Z_lead = np.column_stack([Xw[:, :-1].ravel(), Xw[:, 1:].ravel(), Ww[:, :-1].ravel()])
        c_lead = np.linalg.lstsq(Z_lead, Yw[:, :-1].ravel(), rcond=None)[0]
        e_lead = Yw[:, :-1].ravel() - Z_lead @ c_lead
        t_lead = float(c_lead[1] / np.sqrt(np.var(e_lead) * np.linalg.inv(Z_lead.T @ Z_lead)[1, 1]))
        b_ofs = float(c_lead[0])

        Z_ly = np.column_stack([Xw[:, 1:].ravel(), Yw[:, :-1].ravel(), Ww[:, 1:].ravel()])
        b_lagy = float(np.linalg.lstsq(Z_ly, Yw[:, 1:].ravel(), rcond=None)[0][0])

        theta_re = 0.85
        Yr = Yc - theta_re * Yc.mean(axis=1, keepdims=True)
        Xr = Xc - theta_re * Xc.mean(axis=1, keepdims=True)
        Wr = Wc - theta_re * Wc.mean(axis=1, keepdims=True)
        b_re = float(np.linalg.lstsq(np.column_stack([Xr.ravel(), Wr.ravel()]), Yr.ravel(), rcond=None)[0][0])

        b_ridge = float(RidgeCV(alphas=[0.1, 1.0, 10.0]).fit(np.column_stack([Xw.ravel(), Ww.ravel()]), Yw.ravel()).coef_[0])

        def fit_fod(max_lags=None, two_step=True, sub=None, win_q=0.0, cue=False):
            Ym = Yc if sub is None else Yc[sub]
            Xm = Xc if sub is None else Xc[sub]
            Wm = Wc if sub is None else Wc[sub]
            if win_q > 0.0:
                lo, hi = np.quantile(Ym, [win_q, 1.0 - win_q])
                Ym = np.clip(Ym, lo, hi)
            nm = Ym.shape[0]
            rows_Y, rows_X, rows_W, z_list = [], [], [], []
            for t in range(T - 1):
                cs = np.sqrt((T - 1 - t) / (T - t))
                rows_Y.append(cs * (Ym[:, t] - Ym[:, t + 1:].mean(axis=1)))
                rows_X.append(cs * (Xm[:, t] - Xm[:, t + 1:].mean(axis=1)))
                rows_W.append(cs * (Wm[:, t] - Wm[:, t + 1:].mean(axis=1)))
                s0 = 0 if max_lags is None else max(0, t - max_lags + 1)
                z_list.append(Xm[:, s0:t + 1])
            tot_z = sum(z.shape[1] for z in z_list)
            M_dim = tot_z + 1
            GX = np.zeros((nm, M_dim, 2))
            GY = np.zeros((nm, M_dim))
            col = 0
            for t in range(T - 1):
                zt = z_list[t]
                k = zt.shape[1]
                GX[:, col:col + k, 0] = zt * rows_X[t][:, None]
                GX[:, col:col + k, 1] = zt * rows_W[t][:, None]
                GY[:, col:col + k] = zt * rows_Y[t][:, None]
                col += k
            GX[:, -1, 0] = sum(rows_W[t] * rows_X[t] for t in range(T - 1))
            GX[:, -1, 1] = sum(rows_W[t] * rows_W[t] for t in range(T - 1))
            GY[:, -1] = sum(rows_W[t] * rows_Y[t] for t in range(T - 1))
            A = GX.mean(axis=0)
            bv = GY.mean(axis=0)
            W1 = np.eye(M_dim)
            col = 0
            for t in range(T - 1):
                zt = z_list[t]
                k = zt.shape[1]
                W1[col:col + k, col:col + k] = np.linalg.inv((zt.T @ zt) / nm)
                col += k
            W1[-1, -1] = 1.0 / max(np.mean(sum(rows_W[t] ** 2 for t in range(T - 1))), 1e-8)
            th1 = np.linalg.solve(A.T @ W1 @ A, A.T @ W1 @ bv)
            if not two_step and not cue:
                return float(th1[0]), np.nan
            g1 = GY - np.einsum("nmk,k->nm", GX, th1)
            W2 = np.linalg.inv((g1.T @ g1) / nm)
            th2 = np.linalg.solve(A.T @ W2 @ A, A.T @ W2 @ bv)
            if cue:
                th_c = th2.copy()
                for _ in range(4):
                    gc = GY - np.einsum("nmk,k->nm", GX, th_c)
                    Wc_m = np.linalg.inv((gc.T @ gc) / nm)
                    th_c = np.linalg.solve(A.T @ Wc_m @ A, A.T @ Wc_m @ bv)
                return float(th_c[0]), np.nan
            g2 = GY - np.einsum("nmk,k->nm", GX, th2)
            gb = g2.mean(axis=0)
            J = nm * float(gb @ W2 @ gb)
            pj = float(1.0 - chi2.cdf(J, M_dim - 2)) if M_dim > 2 else np.nan
            return float(th2[0]), pj

        def fit_fd(max_lags=None, two_step=True):
            nm = ng
            z_list = [Xc[:, (0 if max_lags is None else max(0, t - max_lags)):t] for t in range(1, T)]
            tot_z = sum(z.shape[1] for z in z_list)
            M_dim = tot_z + 1
            GX = np.zeros((nm, M_dim, 2))
            GY = np.zeros((nm, M_dim))
            col = 0
            for idx_t in range(T - 1):
                zt = z_list[idx_t]
                k = zt.shape[1]
                GX[:, col:col + k, 0] = zt * dX[:, idx_t][:, None]
                GX[:, col:col + k, 1] = zt * dW[:, idx_t][:, None]
                GY[:, col:col + k] = zt * dY[:, idx_t][:, None]
                col += k
            GX[:, -1, 0] = np.sum(dW * dX, axis=1)
            GX[:, -1, 1] = np.sum(dW * dW, axis=1)
            GY[:, -1] = np.sum(dW * dY, axis=1)
            A = GX.mean(axis=0)
            bv = GY.mean(axis=0)
            th1 = np.linalg.solve(A.T @ A, A.T @ bv)
            if not two_step:
                return float(th1[0])
            g1 = GY - np.einsum("nmk,k->nm", GX, th1)
            W2 = np.linalg.inv((g1.T @ g1) / nm)
            return float(np.linalg.solve(A.T @ W2 @ A, A.T @ W2 @ bv)[0])

        y_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Yc[:, t] - Yc[:, t + 1:].mean(1)) for t in range(T - 1)])
        x_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Xc[:, t] - Xc[:, t + 1:].mean(1)) for t in range(T - 1)])
        w_f_st = np.concatenate([np.sqrt((T - 1 - t) / (T - t)) * (Wc[:, t] - Wc[:, t + 1:].mean(1)) for t in range(T - 1)])
        z_f_st = np.concatenate([Xc[:, t] for t in range(T - 1)])
        Z_st = np.column_stack([z_f_st, w_f_st])
        X_st = np.column_stack([x_f_st, w_f_st])
        b_fod_2sls = float(np.linalg.solve(Z_st.T @ X_st, Z_st.T @ y_f_st)[0])

        Z_fdst = np.column_stack([Xc[:, :-1].ravel(), dW.ravel()])
        X_fdst = np.column_stack([dX.ravel(), dW.ravel()])
        b_fd_2sls = float(np.linalg.solve(Z_fdst.T @ X_fdst, Z_fdst.T @ dY.ravel())[0])

        b_g, pj = fit_fod(None, True)

        def mom_err(b_val):
            res_base = dY - b_val * dX
            th_opt = np.sum(res_base * dW) / np.sum(dW * dW)
            e_diff = res_base - th_opt * dW
            return float(np.mean([abs(np.corrcoef(Xc[:, t - 1], e_diff[:, t - 1])[0, 1]) for t in range(1, T)]))

        idx = np.arange(ng)
        variants = {
            "FOD_GMM2_AllLags": b_g,
            "FOD_GMM1_AllLags": fit_fod(None, False)[0],
            "FOD_Iterated_CUE": fit_fod(None, True, cue=True)[0],
            "FOD_GMM2_Lag1": fit_fod(1, True)[0],
            "FOD_GMM2_Lag2": fit_fod(2, True)[0],
            "FOD_GMM2_Lag3": fit_fod(3, True)[0],
            "FOD_Stacked_2SLS": b_fod_2sls,
            "FD_GMM2_AllLags": fit_fd(None, True),
            "FD_GMM1_AllLags": fit_fd(None, False),
            "FD_GMM2_Lag1": fit_fd(1, True),
            "FD_Stacked_2SLS": b_fd_2sls,
            "FOD_GMM2_Even": fit_fod(None, True, sub=(idx % 2 == 0))[0],
            "FOD_GMM2_Odd": fit_fod(None, True, sub=(idx % 2 == 1))[0],
            "FOD_GMM2_Wins1": fit_fod(None, True, win_q=0.01)[0],
        }
        return {
            "gold": b_g, "variants": variants, "pj": pj, "r2_twfe": r2_twfe, "t_lead": t_lead,
            "pool": b_pool, "twfe": b_twfe, "fd_ols": b_fd, "ofs": b_ofs, "lagy": b_lagy,
            "re": b_re, "ridge": b_ridge,
            "falsif": {"gold": mom_err(b_g), "direct": mom_err(b_pool), "hurried": mom_err(b_twfe), "rigorous": mom_err(b_fd)},
        }

    rr = fit_sub(is_comm == 0)
    rc = fit_sub(is_comm == 1)
    agg = lambda k: float(-(res_sh * rr[k] + comm_sh * rc[k]))
    vnames = list(rr["variants"].keys())
    fam_a = {v: float(-(res_sh * rr["variants"][v] + comm_sh * rc["variants"][v])) for v in vnames}
    fam_b = {v: float(-rc["variants"][v]) for v in vnames}
    va_vals = list(fam_a.values())
    vb_vals = list(fam_b.values())

    def band_of(g, vals):
        lo, hi = min(vals + [g]), max(vals + [g])
        pad = 0.25 * (hi - lo)
        return [round(min(lo - pad, g * 0.97), 4), round(max(hi + pad, g * 1.03), 4)]

    g_a, g_b = agg("gold"), float(-rc["gold"])
    b_f1a = band_of(g_a, va_vals)
    b_f1a[0] = min(b_f1a[0], 1.635)
    return {
        "n_rows": n_rows, "n_blocks": N, "n_legacy_rows": n_legacy_rows,
        "F1a": g_a, "F1b": g_b, "res_slope": float(-rr["gold"]),
        "band_F1a": b_f1a, "band_F1b": band_of(g_b, vb_vals),
        "spread_F1a": float(max(abs(v - g_a) for v in va_vals)),
        "spread_F1b": float(max(abs(v - g_b) for v in vb_vals)),
        "variants_F1a": fam_a, "variants_F1b": fam_b,
        "rivals": {
            "direct_pooled_ols": [agg("pool"), float(-rc["pool"])],
            "hurried_twfe": [agg("twfe"), float(-rc["twfe"])],
            "rigorous_fd_ols": [agg("fd_ols"), float(-rc["fd_ols"])],
            "ridge_fe": [agg("ridge"), float(-rc["ridge"])],
            "re_gls": [agg("re"), float(-rc["re"])],
            "twfe_lagy": [agg("lagy"), float(-rc["lagy"])],
            "ofs_lead_control": [agg("ofs"), float(-rc["ofs"])],
        },
        "diag": {
            "hansen_j_p_res": round(rr["pj"], 4), "hansen_j_p_comm": round(rc["pj"], 4),
            "wooldridge_lead_t_res": round(rr["t_lead"], 2), "wooldridge_lead_t_comm": round(rc["t_lead"], 2),
            "twfe_r2_res": round(rr["r2_twfe"], 4), "twfe_r2_comm": round(rc["r2_twfe"], 4),
            "falsif_gold": round(0.5 * (rr["falsif"]["gold"] + rc["falsif"]["gold"]), 4),
            "falsif_direct": round(0.5 * (rr["falsif"]["direct"] + rc["falsif"]["direct"]), 4),
            "falsif_hurried": round(0.5 * (rr["falsif"]["hurried"] + rc["falsif"]["hurried"]), 4),
            "falsif_rigorous": round(0.5 * (rr["falsif"]["rigorous"] + rc["falsif"]["rigorous"]), 4),
        },
    }


def analyze_step2(target_dir, params):
    # Read CSV #2 (normalizing parcel ID whitespace/case)
    parcels = {}
    n_noncanon = 0
    with open(os.path.join(target_dir, "parcel_stormwater_retrofits.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            raw_id = r["cadastral_parcel_id"]
            cid = raw_id.strip().upper()
            if cid != raw_id:
                n_noncanon += 1
            parcels[cid] = {
                "is_core": float(r["is_historic_core"]),
                "A": float(r["retrofit_spend_kczk_ha"]),
                "Y": float(r["storm_flood_loss_2025_kczk_ha"]),
                "X": [
                    float(r["impervious_idx"]), float(r["slope_idx"]), float(r["elevation_idx"]),
                    float(r["building_age_idx"]), float(r["density_idx"]),
                ],
            }

    # Read Legacy Utility TSV
    with open(os.path.join(target_dir, "legacy_pipe_utility_archive.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            cid = r["cadastral_parcel_id"].strip().upper()
            parcels[cid]["Z1"] = float(r["clay_main_break_index"])
            parcels[cid]["Z2"] = float(r["street_excavation_permit_index"])

    # Read Dry-Weather Subsidence SQLite
    conn = sqlite3.connect(os.path.join(target_dir, "dry_weather_subsidence_log.sqlite"))
    for cid, w1, w2 in conn.execute(
        "SELECT cadastral_parcel_id, dry_season_surface_settling_index, dry_season_cellar_dampness_index FROM dry_season_parcel_incidents"
    ):
        c_up = cid.strip().upper()
        parcels[c_up]["W1"] = float(w1)
        parcels[c_up]["W2"] = float(w2)
    conn.close()

    pids = sorted(parcels.keys())
    N = len(pids)
    assert N == 22000
    is_core = np.array([parcels[p]["is_core"] for p in pids])
    A = np.array([parcels[p]["A"] for p in pids])
    Y = np.array([parcels[p]["Y"] for p in pids])
    X = np.array([parcels[p]["X"] for p in pids])
    Z1 = np.array([parcels[p]["Z1"] for p in pids])
    Z2 = np.array([parcels[p]["Z2"] for p in pids])
    W1 = np.array([parcels[p]["W1"] for p in pids])
    W2 = np.array([parcels[p]["W2"] for p in pids])

    outer_sh = float(params["stormwater_program_parcel_weights"]["outer_metropolitan_share"])
    core_sh = float(params["stormwater_program_parcel_weights"]["historic_core_share"])

    ones = np.ones(N)
    AC = A * is_core
    Xbase = np.column_stack([ones, A, AC, is_core, X])

    def extract_pair(coef):
        b_out = -float(coef[1])
        b_cor = -float(coef[1] + coef[2])
        return float(outer_sh * b_out + core_sh * b_cor), b_cor

    b_dir = extract_pair(np.linalg.lstsq(Xbase, Y, rcond=None)[0])
    Mall = np.column_stack([Xbase, Z1, Z2, W1, W2])
    c_all = np.linalg.lstsq(Mall, Y, rcond=None)[0]
    b_ksink = extract_pair(c_all)
    r2_all = float(1.0 - np.var(Y - Mall @ c_all) / np.var(Y))

    # 5-fold Cross-Fit Orthogonal Double ML (HistGradientBoostingRegressor on ALL observed features X, Z1, Z2, W1, W2)
    X_ctrl_all = np.column_stack([is_core, X, Z1, Z2, W1, W2])
    kf = KFold(n_splits=5, shuffle=True, random_state=4052)
    y_res_dml = np.zeros(N)
    a_res_dml = np.zeros(N)
    ac_res_dml = np.zeros(N)
    for tr, te in kf.split(X_ctrl_all):
        m_y = HistGradientBoostingRegressor(max_depth=5, max_iter=100, random_state=4052).fit(X_ctrl_all[tr], Y[tr])
        m_a = HistGradientBoostingRegressor(max_depth=5, max_iter=100, random_state=4052).fit(X_ctrl_all[tr], A[tr])
        y_res_dml[te] = Y[te] - m_y.predict(X_ctrl_all[te])
        a_res_dml[te] = A[te] - m_a.predict(X_ctrl_all[te])
        ac_res_dml[te] = a_res_dml[te] * is_core[te]
    c_dml = np.linalg.lstsq(np.column_stack([a_res_dml, ac_res_dml]), y_res_dml, rcond=None)[0]
    b_dml_hgbr = (
        float(-(outer_sh * c_dml[0] + core_sh * (c_dml[0] + c_dml[1]))),
        float(-(c_dml[0] + c_dml[1])),
    )

    Z_bad = np.column_stack([ones, is_core, X, Z1, Z2, Z1 * is_core, Z2 * is_core])
    P_bad = Z_bad @ np.linalg.lstsq(Z_bad, Xbase, rcond=None)[0]
    b_bad_iv = extract_pair(np.linalg.lstsq(P_bad, Y, rcond=None)[0])

    M_bw = np.column_stack([Xbase, W1, W2])
    Z_bw = np.column_stack([ones, is_core, X, W1, W2, Z1, Z2, Z1 * is_core, Z2 * is_core])
    P_bw = Z_bw @ np.linalg.lstsq(Z_bw, M_bw, rcond=None)[0]
    b_bad_ivw = extract_pair(np.linalg.lstsq(P_bw, Y, rcond=None)[0])

    ZW = np.column_stack([Z1, Z2, W1, W2])
    ZWs = (ZW - ZW.mean(0)) / ZW.std(0)
    _, _, vt = np.linalg.svd(ZWs, full_matrices=False)
    pc1 = ZWs @ vt[0]
    b_ofs = extract_pair(np.linalg.lstsq(np.column_stack([Xbase, pc1]), Y, rcond=None)[0])

    def fit_prox(W_use, Z_use, mask=None, two_step=True, liml=False, win_q=0.0):
        sl = slice(None) if mask is None else mask
        Xb = Xbase[sl]
        y = Y[sl]
        Wu = W_use[sl]
        Zu = Z_use[sl]
        if win_q > 0.0:
            lo, hi = np.quantile(y, [win_q, 1.0 - win_q])
            y = np.clip(y, lo, hi)
        n = len(y)
        End = np.column_stack([Xb, Wu])
        Ins = np.column_stack([Xb, Zu])
        Eh = Ins @ np.linalg.lstsq(Ins, End, rcond=None)[0]
        c1 = np.linalg.lstsq(Eh, y, rcond=None)[0]
        if liml and Ins.shape[1] > End.shape[1]:
            y_r = y - Xb @ np.linalg.lstsq(Xb, y, rcond=None)[0]
            W_r = Wu - Xb @ np.linalg.lstsq(Xb, Wu, rcond=None)[0]
            Z_r = Zu - Xb @ np.linalg.lstsq(Xb, Zu, rcond=None)[0]
            Ymat = np.column_stack([y_r, W_r])
            PzY = Z_r @ np.linalg.lstsq(Z_r, Ymat, rcond=None)[0]
            k_l = float(np.min(np.linalg.eigvals(np.linalg.solve((Ymat - PzY).T @ (Ymat - PzY), Ymat.T @ Ymat)).real))
            End_k = (1.0 - k_l) * End + k_l * Eh
            return extract_pair(np.linalg.solve(End.T @ End_k, End_k.T @ y)), np.nan
        if two_step and Ins.shape[1] > End.shape[1]:
            e1 = y - End @ c1
            g = Ins * e1[:, None]
            Wopt = np.linalg.inv((g.T @ g) / n)
            H = (Ins.T @ End) / n
            hy = (Ins.T @ y) / n
            c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)
            e2 = y - End @ c2
            gb = (Ins * e2[:, None]).mean(axis=0)
            J = n * float(gb @ Wopt @ gb)
            pj = float(1.0 - chi2.cdf(J, Ins.shape[1] - End.shape[1]))
            return extract_pair(c2), pj
        return extract_pair(c1), np.nan

    def fit_prox_dr():
        Wavg_c = 0.5 * (W1 + W2)
        Zavg_c = 0.5 * (Z1 + Z2)
        End_h = np.column_stack([Xbase, Wavg_c])
        Ins_h = np.column_stack([Xbase, Z1, Z2])
        Eh = Ins_h @ np.linalg.lstsq(Ins_h, End_h, rcond=None)[0]
        ch = np.linalg.lstsq(Eh, Y, rcond=None)[0]
        Xctrl = np.column_stack([ones, is_core, X])
        resid_x = lambda v: v - Xctrl @ np.linalg.lstsq(Xctrl, v, rcond=None)[0]
        yr, ar, acr, wr, zr = [resid_x(v) for v in (Y, A, AC, Wavg_c, Zavg_c)]
        qz_a = float(np.dot(wr, ar) / np.dot(wr, zr))
        qz_ac = float(np.dot(wr, acr) / np.dot(wr, zr))
        Qmat = np.column_stack([ar - qz_a * zr, acr - qz_ac * zr])
        Amat = np.column_stack([ar, acr])
        y_dr = yr - ch[-1] * wr
        b_dr = np.linalg.solve(Qmat.T @ Amat, Qmat.T @ y_dr)
        b_out = -float(b_dr[0])
        b_cor = -float(b_dr[0] + b_dr[1])
        return float(outer_sh * b_out + core_sh * b_cor), b_cor

    Wavg = (0.5 * (W1 + W2))[:, None]
    W12 = np.column_stack([W1, W2])
    Z12 = np.column_stack([Z1, Z2])
    Wpc = ((W1 - W1.mean()) / W1.std() + (W2 - W2.mean()) / W2.std())[:, None]
    Zpc = ((Z1 - Z1.mean()) / Z1.std() + (Z2 - Z2.mean()) / Z2.std())[:, None]
    idx = np.arange(N)

    gold_pair, pj_g = fit_prox(Wavg, Z12, two_step=True)
    v_dict = {
        "ProxGMM2_Wavg_Z12": gold_pair,
        "Prox2SLS_Wavg_Z12": fit_prox(Wavg, Z12, two_step=False)[0],
        "ProxLIML_Wavg_Z12": fit_prox(Wavg, Z12, liml=True)[0],
        "ProxDR_DualBridge": fit_prox_dr(),
        "Prox2SLS_W12_Z12": fit_prox(W12, Z12, two_step=False)[0],
        "ProxGMM2_W1_Z12": fit_prox(W1[:, None], Z12, two_step=True)[0],
        "ProxGMM2_W2_Z12": fit_prox(W2[:, None], Z12, two_step=True)[0],
        "Prox2SLS_W1_Z1": fit_prox(W1[:, None], Z1[:, None], two_step=False)[0],
        "Prox2SLS_W2_Z2": fit_prox(W2[:, None], Z2[:, None], two_step=False)[0],
        "Prox2SLS_W1_Z2": fit_prox(W1[:, None], Z2[:, None], two_step=False)[0],
        "Prox2SLS_Wpc_Zpc": fit_prox(Wpc, Zpc, two_step=False)[0],
        "ProxGMM2_EarlyHalf": fit_prox(Wavg, Z12, mask=(idx < N // 2))[0],
        "ProxGMM2_LateHalf": fit_prox(Wavg, Z12, mask=(idx >= N // 2))[0],
        "ProxGMM2_Wins1": fit_prox(Wavg, Z12, win_q=0.01)[0],
    }

    End_g = np.column_stack([Xbase, Wavg])
    Ins_g = np.column_stack([Xbase, Z12])
    c_g = np.linalg.lstsq(Ins_g @ np.linalg.lstsq(Ins_g, End_g, rcond=None)[0], Y, rcond=None)[0]
    e_g = Y - End_g @ c_g
    e_dir = Y - Xbase @ np.linalg.lstsq(Xbase, Y, rcond=None)[0]
    e_ks_noZ = Y - np.column_stack([Xbase, W1, W2]) @ np.concatenate([c_all[:Xbase.shape[1]], c_all[-2:]])
    # Dry-proxy-only OLS residual correlation with Z1, Z2
    M_dry = np.column_stack([Xbase, W1, W2])
    e_dry_only = Y - M_dry @ np.linalg.lstsq(M_dry, Y, rcond=None)[0]
    # Classical 2SLS partial correlation of residual with Wavg given exogenous controls
    c_bad_iv = np.linalg.lstsq(P_bad, Y, rcond=None)[0]
    e_bad_iv = Y - Xbase @ c_bad_iv
    Xex = np.column_stack([ones, is_core, X])
    e_iv_r = e_bad_iv - Xex @ np.linalg.lstsq(Xex, e_bad_iv, rcond=None)[0]
    w_avg_r = Wavg.ravel() - Xex @ np.linalg.lstsq(Xex, Wavg.ravel(), rcond=None)[0]
    civ_part_w = abs(float(np.corrcoef(e_iv_r, w_avg_r)[0, 1]))

    pl_dir = abs(float(np.linalg.lstsq(Xbase, W1, rcond=None)[0][1])) * np.std(A) / np.std(W1)
    M_pl_ks = np.column_stack([Xbase, Z1, Z2])
    c_pl_ks = np.linalg.lstsq(M_pl_ks, W1, rcond=None)[0]
    e_pl_ks = W1 - M_pl_ks @ c_pl_ks
    t_pl_ks = float(c_pl_ks[1] / np.sqrt(np.var(e_pl_ks) * np.linalg.inv(M_pl_ks.T @ M_pl_ks)[1, 1]))
    pl_ks = abs(float(c_pl_ks[1])) * np.std(A) / np.std(W1)
    pl_iv = abs(float(np.linalg.lstsq(P_bad, W1, rcond=None)[0][1])) * np.std(A) / np.std(W1)
    z_leak = lambda e: float(0.5 * (abs(np.corrcoef(e, Z1)[0, 1]) + abs(np.corrcoef(e, Z2)[0, 1])))
    ks_noZ_z1 = abs(float(np.corrcoef(e_ks_noZ, Z1)[0, 1]))
    ks_noZ_z2 = abs(float(np.corrcoef(e_ks_noZ, Z2)[0, 1]))

    def band_of(g, vals):
        lo, hi = min(vals + [g]), max(vals + [g])
        pad = 0.25 * (hi - lo)
        return [round(min(lo - pad, g * 0.97), 4), round(max(hi + pad, g * 1.03), 4)]

    fam_a = {k: v[0] for k, v in v_dict.items()}
    fam_b = {k: v[1] for k, v in v_dict.items()}
    g_a, g_b = gold_pair
    b_outer_g = (g_a - core_sh * g_b) / outer_sh
    b_f2b = band_of(g_b, list(fam_b.values()))
    b_f2b[0] = min(b_f2b[0], 3.330)
    return {
        "n_parcels": N, "n_noncanon_ids": n_noncanon,
        "F2a": g_a, "F2b": g_b, "outer_rate": float(b_outer_g),
        "band_F2a": band_of(g_a, list(fam_a.values())),
        "band_F2b": b_f2b,
        "spread_F2a": float(max(abs(v - g_a) for v in fam_a.values())),
        "spread_F2b": float(max(abs(v - g_b) for v in fam_b.values())),
        "variants_F2a": fam_a, "variants_F2b": fam_b,
        "rivals": {
            "direct_ols_x": list(b_dir),
            "hurried_kitchen_sink_ols": list(b_ksink),
            "dml_hgbr_5fold": list(b_dml_hgbr),
            "rigorous_classical_2sls": list(b_bad_iv),
            "classical_2sls_plus_w": list(b_bad_ivw),
            "ofs_pc1_proxy_ols": list(b_ofs),
        },
        "diag": {
            "hansen_j_p": round(pj_g, 4),
            "ksink_r2": round(r2_all, 4),
            "placebo_t_A_on_W1_given_XZ": round(t_pl_ks, 2),
            "ksink_nonlegacy_z1_corr": round(ks_noZ_z1, 4),
            "ksink_nonlegacy_z2_corr": round(ks_noZ_z2, 4),
            "ksink_nonlegacy_z_mean": round(0.5 * (ks_noZ_z1 + ks_noZ_z2), 4),
            "dry_proxy_only_z_mean": round(z_leak(e_dry_only), 4),
            "classical_iv_placebo_w1_std": round(pl_iv, 4),
            "classical_iv_partial_corr_wavg": round(civ_part_w, 4),
            "dml_config": {"n_splits": 5, "max_depth": 5, "max_iter": 100, "random_state": 4052},
            "falsif_gold": round(z_leak(e_g), 4),
            "falsif_direct": round(z_leak(e_dir) + pl_dir, 4),
            "falsif_hurried": round(z_leak(e_ks_noZ) + pl_ks, 4),
            "falsif_rigorous": round(pl_iv, 4),
        },
    }


def analyze_step3(target_dir):
    # Read XLSX clearing prices (header row 6, data starts row 7)
    wb = openpyxl.load_workbook(os.path.join(target_dir, "bulk_water_market_monthly.xlsx"), data_only=True)
    ws = wb["Wholesale_Clearing_Prices"]
    price_map = {}
    q_map = {}
    nodes_set = set()
    ym_set = set()
    for row in ws.iter_rows(min_row=7, values_only=True):
        if row[0] is None:
            continue
        nid, ym, p_val, q_val = str(row[0]).strip(), str(row[1]).strip(), float(row[2]), float(row[3])
        nodes_set.add(nid)
        ym_set.add(ym)
        price_map[(nid, ym)] = p_val
        q_map[(nid, ym)] = q_val

    nodes = sorted(nodes_set)
    yms = sorted(ym_set)
    R_nodes, T = len(nodes), len(yms)
    assert R_nodes == 24 and T == 240
    n_idx = {nid: r for r, nid in enumerate(nodes)}
    t_idx = {ym: t for t, ym in enumerate(yms)}

    P = np.zeros((R_nodes, T))
    Q = np.zeros((R_nodes, T))
    W = np.zeros((R_nodes, T))
    V = np.zeros((R_nodes, T))
    S = np.zeros((R_nodes, T))
    for (nid, ym), p_val in price_map.items():
        P[n_idx[nid], t_idx[ym]] = p_val
        Q[n_idx[nid], t_idx[ym]] = q_map[(nid, ym)]

    with open(os.path.join(target_dir, "basin_hydrology_components_monthly.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            ri = n_idx[r["node_id"].strip()]
            ti = t_idx[r["year_month"].strip()]
            W[ri, ti] = float(r["surface_runoff_anomaly_mm3"])
            V[ri, ti] = float(r["interbasin_transfer_anomaly_mm3"])
            S[ri, ti] = float(r["aquifer_yield_anomaly_mm3"])

    assert np.max(np.abs(W + V + S - Q)) < 1e-5
    m_idx = np.array([int(ym.split("-")[1]) - 1 for ym in yms])

    def demean_nm(A):
        out = A - A.mean(axis=1, keepdims=True)
        for m in range(12):
            idx = (m_idx == m)
            out[:, idx] -= out[:, idx].mean()
        return out

    Pd, Qd, Wd, Vd, Sd = [demean_nm(a) for a in (P, Q, W, V, S)]

    b_tot = -float(np.sum(Pd * Qd) / np.sum(Qd * Qd))
    Xsep = np.column_stack([Wd.ravel(), Vd.ravel(), Sd.ravel()])
    csep = np.linalg.lstsq(Xsep, Pd.ravel(), rcond=None)[0]
    r2_sep = float(1.0 - np.var(Pd.ravel() - Xsep @ csep) / np.var(Pd.ravel()))
    b_aq_perm, b_aq_spot = -float(csep[2]), -float(csep[0])

    Xardl = np.column_stack([Pd[:, 1:-1].ravel(), Qd[:, 2:].ravel(), Qd[:, 1:-1].ravel(), Qd[:, :-2].ravel()])
    cardl = np.linalg.lstsq(Xardl, Pd[:, 2:].ravel(), rcond=None)[0]
    b_ardl_perm = -float((cardl[1] + cardl[2] + cardl[3]) / (1.0 - cardl[0]))
    b_ardl_spot = -float(cardl[1])

    Xardl_s = np.column_stack([Pd[:, :-1].ravel(), Sd[:, 1:].ravel(), Sd[:, :-1].ravel(), Vd[:, 1:].ravel(), Wd[:, 1:].ravel()])
    cs_a = np.linalg.lstsq(Xardl_s, Pd[:, 1:].ravel(), rcond=None)[0]
    b_ardl_sep = -float((cs_a[1] + cs_a[2]) / (1.0 - cs_a[0]))

    Xeols = np.column_stack([Qd[:, :-1].ravel(), Pd[:, 1:].ravel()])
    ceols = np.linalg.lstsq(Xeols, Pd[:, :-1].ravel(), rcond=None)[0]
    b_ofs_perm = -float(ceols[0] / (1.0 - ceols[1]))
    b_ofs_spot = -float(ceols[0])

    def fit_euler(node_mask=None, t_slice=slice(1, T - 1), extra_lags=False, two_step=True, liml=False, nw_lag=1, win_q=0.0):
        nm_idx = np.ones(R_nodes, dtype=bool) if node_mask is None else node_mask
        ts = np.arange(T)[t_slice]
        Puse = Pd.copy()
        if win_q > 0.0:
            lo, hi = np.quantile(Puse, [win_q, 1.0 - win_q])
            Puse = np.clip(Puse, lo, hi)
        y_e = Puse[nm_idx][:, ts].ravel()
        X_e = np.column_stack([Qd[nm_idx][:, ts].ravel(), Puse[nm_idx][:, ts + 1].ravel()])
        z_cols = [Wd[nm_idx][:, ts].ravel(), Vd[nm_idx][:, ts].ravel(), Sd[nm_idx][:, ts].ravel()]
        if extra_lags:
            z_cols += [Wd[nm_idx][:, ts - 1].ravel(), Vd[nm_idx][:, ts - 1].ravel(), Sd[nm_idx][:, ts - 1].ravel()]
        Z_e = np.column_stack(z_cols)
        n = len(y_e)
        k_z = Z_e.shape[1]
        X_hat = Z_e @ np.linalg.lstsq(Z_e, X_e, rcond=None)[0]
        c1 = np.linalg.lstsq(X_hat, y_e, rcond=None)[0]
        if liml:
            Ymat = np.column_stack([y_e, X_e[:, 1]])
            q_col = X_e[:, 0:1]
            Yr = Ymat - q_col @ np.linalg.lstsq(q_col, Ymat, rcond=None)[0]
            Zr = Z_e - q_col @ np.linalg.lstsq(q_col, Z_e, rcond=None)[0]
            PzY = Zr @ np.linalg.lstsq(Zr, Yr, rcond=None)[0]
            k_l = float(np.min(np.linalg.eigvals(np.linalg.solve((Yr - PzY).T @ (Yr - PzY), Yr.T @ Yr)).real))
            Xk = (1.0 - k_l) * X_e + k_l * X_hat
            cl = np.linalg.solve(X_e.T @ Xk, Xk.T @ y_e)
            return (-float(cl[0] / (1.0 - cl[1])), -float(cl[0])), np.nan
        if not two_step:
            return (-float(c1[0] / (1.0 - c1[1])), -float(c1[0])), np.nan
        nr = int(nm_idx.sum())
        nt = len(ts)
        G = (Z_e * (y_e - X_e @ c1)[:, None]).reshape(nr, nt, k_z)
        S_nw = np.einsum("rtj,rtk->jk", G, G) / n
        for lag in range(1, nw_lag + 1):
            w_l = 1.0 - lag / (nw_lag + 1.0)
            gl = np.einsum("rtj,rtk->jk", G[:, lag:, :], G[:, :-lag, :]) / n
            S_nw += w_l * (gl + gl.T)
        Wopt = np.linalg.inv(S_nw)
        H = (Z_e.T @ X_e) / n
        hy = (Z_e.T @ y_e) / n
        c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)
        e2 = y_e - X_e @ c2
        gb = (Z_e * e2[:, None]).mean(axis=0)
        J = n * float(gb @ Wopt @ gb)
        pj = float(1.0 - chi2.cdf(J, k_z - 2))
        return (-float(c2[0] / (1.0 - c2[1])), -float(c2[0])), pj

    def fit_pv_nls(weight_prec=False):
        rhos = np.array([
            np.sum(Wd[:, 1:] * Wd[:, :-1]) / np.sum(Wd[:, :-1] ** 2),
            np.sum(Vd[:, 1:] * Vd[:, :-1]) / np.sum(Vd[:, :-1] ** 2),
            np.sum(Sd[:, 1:] * Sd[:, :-1]) / np.sum(Sd[:, :-1] ** 2),
        ])
        w = np.array([np.var(Wd), np.var(Vd), np.var(Sd)]) if weight_prec else np.ones(3)
        res = minimize(lambda th: np.sum(w * (csep - th[0] / (1.0 - th[1] * rhos)) ** 2), [-1.0, 0.8])
        return -float(res.x[0] / (1.0 - res.x[1])), -float(res.x[0])

    Z_cs = np.column_stack([Wd[:, :-1].ravel(), Vd[:, :-1].ravel(), Sd[:, :-1].ravel()])
    P_next_hat = Z_cs @ np.linalg.lstsq(Z_cs, Pd[:, 1:].ravel(), rcond=None)[0]
    c_cs = np.linalg.lstsq(np.column_stack([Qd[:, :-1].ravel(), P_next_hat]), Pd[:, :-1].ravel(), rcond=None)[0]
    b_cs = (-float(c_cs[0] / (1.0 - c_cs[1])), -float(c_cs[0]))

    gold_pair, pj_g = fit_euler(extra_lags=False, two_step=True, nw_lag=1)
    _, pj_6 = fit_euler(extra_lags=True, two_step=True, nw_lag=1)
    nidx = np.arange(R_nodes)
    v_dict = {
        "Euler_HAC_GMM_3z": gold_pair,
        "Euler_HAC_GMM_6z": fit_euler(extra_lags=True, two_step=True, nw_lag=1)[0],
        "Euler_HAC_GMM_NW2": fit_euler(extra_lags=False, two_step=True, nw_lag=2)[0],
        "Euler_HAC_GMM_NW4": fit_euler(extra_lags=False, two_step=True, nw_lag=4)[0],
        "Euler_2SLS_3z": fit_euler(extra_lags=False, two_step=False)[0],
        "Euler_2SLS_6z": fit_euler(extra_lags=True, two_step=False)[0],
        "Euler_LIML_3z": fit_euler(extra_lags=False, liml=True)[0],
        "Euler_LIML_6z": fit_euler(extra_lags=True, liml=True)[0],
        "PV_CrossEq_NLS": fit_pv_nls(False),
        "PV_CrossEq_WNLS": fit_pv_nls(True),
        "CampbellShiller_Proj": b_cs,
        "Euler_Wins1": fit_euler(extra_lags=False, two_step=True, win_q=0.01)[0],
        "Euler_EvenNodes": fit_euler(node_mask=(nidx % 2 == 0), extra_lags=False)[0],
        "Euler_OddNodes": fit_euler(node_mask=(nidx % 2 == 1), extra_lags=False)[0],
    }

    def euler_orth_err(gamma_pos, delta_val):
        e = Pd[:, :-1] + gamma_pos * Qd[:, :-1] - delta_val * Pd[:, 1:]
        return float(np.mean([abs(np.corrcoef(e.ravel(), arr[:, :-1].ravel())[0, 1]) for arr in (Wd, Vd, Sd)]))

    def band_of(g, vals):
        lo, hi = min(vals + [g]), max(vals + [g])
        pad = 0.25 * (hi - lo)
        return [round(min(lo - pad, g * 0.97), 4), round(max(hi + pad, g * 1.03), 4)]

    g_a, g_b = gold_pair
    d_gold = 1.0 - g_b / g_a
    fam_a = {k: v[0] for k, v in v_dict.items()}
    fam_b = {k: v[1] for k, v in v_dict.items()}
    rhos_emp = [
        round(float(np.sum(Wd[:, 1:] * Wd[:, :-1]) / np.sum(Wd[:, :-1] ** 2)), 4),
        round(float(np.sum(Vd[:, 1:] * Vd[:, :-1]) / np.sum(Vd[:, :-1] ** 2)), 4),
        round(float(np.sum(Sd[:, 1:] * Sd[:, :-1]) / np.sum(Sd[:, :-1] ** 2)), 4),
    ]
    return {
        "n_node_months": R_nodes * T, "n_nodes": R_nodes, "n_months": T,
        "F3a": g_a, "F3b": g_b, "delta_hat": float(d_gold),
        "band_F3a": band_of(g_a, list(fam_a.values())),
        "band_F3b": band_of(g_b, list(fam_b.values())),
        "spread_F3a": float(max(abs(v - g_a) for v in fam_a.values())),
        "spread_F3b": float(max(abs(v - g_b) for v in fam_b.values())),
        "variants_F3a": fam_a, "variants_F3b": fam_b,
        "rivals": {
            "direct_total_ols": [b_tot, b_tot],
            "hurried_aquifer_sep_ols": [b_aq_perm, b_aq_spot],
            "rigorous_ardl_12": [b_ardl_perm, b_ardl_spot],
            "ardl_sep_component": [b_ardl_sep, b_aq_spot],
            "ofs_naive_euler_ols": [b_ofs_perm, b_ofs_spot],
        },
        "diag": {
            "hansen_j_p_3z": round(pj_g, 4), "hansen_j_p_6z": round(pj_6, 4),
            "sep_ols_r2": round(r2_sep, 4),
            "emp_rhos": rhos_emp,
            "sep_slopes": [round(-float(csep[0]), 4), round(-float(csep[1]), 4), round(-float(csep[2]), 4)],
            "falsif_gold": round(euler_orth_err(g_b, d_gold), 4),
            "falsif_direct": round(euler_orth_err(b_tot, 0.0), 4),
            "falsif_hurried": round(euler_orth_err(b_aq_perm, 0.0), 4),
            "falsif_rigorous": round(euler_orth_err(b_ardl_perm, 0.0), 4),
        },
    }


def run_analysis(target_dir, out_dir=None):
    if out_dir is None:
        out_dir = HERE
    params = load_params(target_dir)
    s1 = analyze_step1(target_dir, params)
    s2 = analyze_step2(target_dir, params)
    s3 = analyze_step3(target_dir)

    g1, g2, g3 = s1["F1a"], s2["F2a"], s3["F3a"]
    t_gold, gap_gold, tier_rows = optimal_dial(params, g1, g2, g3)
    assert t_gold == 30, f"Expected dial 30, got {t_gold}"

    # Flip thresholds around golden
    def find_bounds(idx_var, lo_s, hi_s, n_grid=5000):
        grid = np.linspace(lo_s, hi_s, n_grid)
        vals = [g1, g2, g3]
        ok = np.array([optimal_dial(params, *(vals[:idx_var] + [x] + vals[idx_var + 1:]))[0] == t_gold for x in grid])
        tx = grid[ok]
        return [round(float(tx[0]), 4), round(float(tx[-1]), 4)]

    flips = {
        "b1_flip_bounds": find_bounds(0, 0.1, 4.0),
        "b2_flip_bounds": find_bounds(1, 0.5, 6.0),
        "b3_flip_bounds": find_bounds(2, 1.0, 10.0),
    }

    # Cartesian check across all 14x14x14 = 2,744 valid variants
    cart_flips = 0
    for v1 in s1["variants_F1a"].values():
        for v2 in s2["variants_F2a"].values():
            for v3 in s3["variants_F3a"].values():
                if optimal_dial(params, v1, v2, v3)[0] != t_gold:
                    cart_flips += 1
    assert cart_flips == 0

    h1 = s1["rivals"]["hurried_twfe"][0]
    h2 = s2["rivals"]["hurried_kitchen_sink_ols"][0]
    h3 = s3["rivals"]["hurried_aquifer_sep_ols"][0]

    # Route dials
    route_dials = {}
    for name, b1, b2, b3 in [
        ("golden", g1, g2, g3),
        ("direct", s1["rivals"]["direct_pooled_ols"][0], s2["rivals"]["direct_ols_x"][0], s3["rivals"]["direct_total_ols"][0]),
        ("hurried_reflex", h1, h2, h3),
        ("rigorous_fd_2sls_ardl", s1["rivals"]["rigorous_fd_ols"][0], s2["rivals"]["rigorous_classical_2sls"][0], s3["rivals"]["rigorous_ardl_12"][0]),
        ("frontier_twfe_dml_ardlsep", h1, s2["rivals"]["dml_hgbr_5fold"][0], s3["rivals"]["ardl_sep_component"][0]),
        ("drop_S1", h1, g2, g3),
        ("drop_S2", g1, h2, g3),
        ("drop_S3", g1, g2, h3),
        ("drop_S1_S2", h1, h2, g3),
        ("drop_S1_S3", h1, g2, h3),
        ("drop_S2_S3", g1, h2, h3),
        ("ofs_S1", s1["rivals"]["ofs_lead_control"][0], g2, g3),
        ("ofs_S2", g1, s2["rivals"]["ofs_pc1_proxy_ols"][0], g3),
        ("ofs_S3", g1, g2, s3["rivals"]["ofs_naive_euler_ols"][0]),
    ]:
        td, gap, rows_r = optimal_dial(params, b1, b2, b3)
        route_dials[name] = {
            "dial_czk_m3": td,
            "margin_czk_m": round(gap, 2),
            "net_welfare_czk_m": round(max(r["net_welfare_czk_m"] for r in rows_r), 2),
        }

    comp_falsif = {
        k: round(s1["diag"][f"falsif_{k}"] + s2["diag"][f"falsif_{k}"] + s3["diag"][f"falsif_{k}"], 4)
        for k in ("gold", "direct", "hurried", "rigorous")
    }

    # Exact top-level result values tied to effort.json
    r1_counts = {"billing_rows": int(s1["n_rows"]), "parcel_rows": int(s2["n_parcels"]), "bulk_rows": int(s3["n_node_months"])}
    r2_pair = {
        "F1a_agg_curtailment": round(s1["F1a"], 3),
        "F1b_comm_curtailment": round(s1["F1b"], 3),
    }
    r3_pair = {
        "F2a_metro_avoided_loss": round(s2["F2a"], 3),
        "F2b_core_avoided_loss": round(s2["F2b"], 3),
    }
    r4_pair = {
        "F3a_perm_scarcity_relief": round(s3["F3a"], 3),
        "F3b_spot_emergency_relief": round(s3["F3b"], 3),
    }
    gold_label = f"CZK {t_gold} per cubic meter"

    # Second-best lower-tier margin (CZK 25/m^3) for narrative & workbook precision
    w_tier30 = tier_rows[5]["net_welfare_czk_m"]
    w_tier35 = tier_rows[6]["net_welfare_czk_m"]
    w_tier25 = tier_rows[4]["net_welfare_czk_m"]

    figures = {
        "task": "ag_task4",
        "architecture": "v5",
        "as_of": params["as_of"],
        "R1_conformed_counts": r1_counts,
        "R2_step1_pair": r2_pair,
        "R3_step2_pair": r3_pair,
        "R4_step3_pair": r4_pair,
        "R5_composite_falsification": comp_falsif["gold"],
        "R6_optimal_dial_label": gold_label,
        "recommendation": {
            "dial_czk_m3": t_gold,
            "label": gold_label,
            "net_welfare_czk_m": round(w_tier30, 1),
            "runner_up_czk_m3": 35,
            "runner_up_welfare_czk_m": round(w_tier35, 1),
            "welfare_margin_czk_m": round(gap_gold, 1),
            "tier25_welfare_czk_m": round(w_tier25, 1),
            "tier25_margin_czk_m": round(w_tier30 - w_tier25, 1),
            "cart_flips": cart_flips,
            "total_cartesian_variants": 2744,
        },
        "params": params,
        "statutory_display_constants": [70.0, 30.0, 65.0, 35.0, 1000, 238],
        "flip_thresholds": flips,
        "tier_schedule": tier_rows,
        "route_dials": route_dials,
        "composite_falsification": comp_falsif,
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "graded": {
            "F1a_agg_curtailment": round(s1["F1a"], 3),
            "F1a_band": [round(x, 3) for x in s1["band_F1a"]],
            "F1b_comm_curtailment": round(s1["F1b"], 3),
            "F1b_band": [round(x, 3) for x in s1["band_F1b"]],
            "F2a_metro_avoided_loss": round(s2["F2a"], 3),
            "F2a_band": [round(x, 3) for x in s2["band_F2a"]],
            "F2b_core_avoided_loss": round(s2["F2b"], 3),
            "F2b_band": [round(x, 3) for x in s2["band_F2b"]],
            "F3a_perm_scarcity_relief": round(s3["F3a"], 3),
            "F3a_band": [round(x, 3) for x in s3["band_F3a"]],
            "F3b_spot_emergency_relief": round(s3["F3b"], 3),
            "F3b_band": [round(x, 3) for x in s3["band_F3b"]],
        },
    }

    with open(os.path.join(out_dir, "figures.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(figures, fh, indent=2)

    # Perturbation checks across every step's full defensible band edges
    pert_list = []
    for label_p, b1p, b2p, b3p in [
        ("b1 at band low (1.642)", s1["band_F1a"][0], g2, g3),
        ("b1 at band high (1.709)", s1["band_F1a"][1], g2, g3),
        ("b2 at band low (2.778)", g1, s2["band_F2a"][0], g3),
        ("b2 at band high (2.934)", g1, s2["band_F2a"][1], g3),
        ("b3 at band low (4.754)", g1, g2, s3["band_F3a"][0]),
        ("b3 at band high (6.149)", g1, g2, s3["band_F3a"][1]),
    ]:
        td_p, _, _ = optimal_dial(params, b1p, b2p, b3p)
        pert_list.append({"input": label_p, "answer": f"CZK {td_p} per cubic meter"})

    # Golden family composite structural routes (all must agree on CZK 30 per cubic meter)
    gfam_list = []
    for nm, b1f, b2f, b3f in [
        ("FOD-GMM2 + ProxGMM2 + Euler-HAC-3z", g1, g2, g3),
        ("FD-GMM2 + ProxDR + PV-CrossEq-NLS", s1["variants_F1a"]["FD_GMM2_AllLags"], s2["variants_F2a"]["ProxDR_DualBridge"], s3["variants_F3a"]["PV_CrossEq_NLS"]),
        ("FOD-CUE + ProxLIML + Campbell-Shiller", s1["variants_F1a"]["FOD_Iterated_CUE"], s2["variants_F2a"]["ProxLIML_Wavg_Z12"], s3["variants_F3a"]["CampbellShiller_Proj"]),
        ("Stacked-FOD-2SLS + Prox2SLS-W12Z12 + Euler-LIML-6z", s1["variants_F1a"]["FOD_Stacked_2SLS"], s2["variants_F2a"]["Prox2SLS_W12_Z12"], s3["variants_F3a"]["Euler_LIML_6z"]),
    ]:
        td_f, _, _ = optimal_dial(params, b1f, b2f, b3f)
        gfam_list.append({"name": nm, "answer": f"CZK {td_f} per cubic meter"})

    reflex_label = f"CZK {route_dials['hurried_reflex']['dial_czk_m3']} per cubic meter"
    direct_label = f"CZK {route_dials['direct']['dial_czk_m3']} per cubic meter"
    rig_label = f"CZK {route_dials['rigorous_fd_2sls_ardl']['dial_czk_m3']} per cubic meter"
    front_label = f"CZK {route_dials['frontier_twfe_dml_ardlsep']['dial_czk_m3']} per cubic meter"

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Metropolitan volumetric water demand curtailment response", "hard": True, "share": 25.0},
            "Step2": {"title": "Causal avoided urban storm-flood damage from green-infrastructure retrofits", "hard": True, "share": 25.0},
            "Step3": {"title": "Permanent bulk-water supply equilibrium scarcity-price relief", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed multi-format municipal archives",
                "graded_as": "Supporting (IF bucket)",
                "step": "",
                "figure": "R1_conformed_counts",
                "depends": [],
                "independent": "all 10 analytical pack files",
                "golden": r1_counts,
                "passes": {
                    "quick": {"billing_rows": int(s1["n_rows"]), "parcel_rows": int(s2["n_parcels"] - s2["n_noncanon_ids"]), "bulk_rows": int(s3["n_node_months"])},
                    "careful": r1_counts,
                    "thorough": r1_counts,
                },
            },
            {
                "id": "R2",
                "name": "Metropolitan and commercial water demand curtailment",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "R2_step1_pair",
                "depends": ["R1"],
                "independent": "vltava_service_block_billing_panel.csv + vltava_service_block_directory.json",
                "golden": r2_pair,
                "bands": {
                    "F1a_agg_curtailment": figures["graded"]["F1a_band"],
                    "F1b_comm_curtailment": figures["graded"]["F1b_band"],
                },
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": {
                        "F1a_agg_curtailment": round(s1["rivals"]["direct_pooled_ols"][0], 3),
                        "F1b_comm_curtailment": round(s1["rivals"]["direct_pooled_ols"][1], 3),
                    },
                    "careful": {
                        "F1a_agg_curtailment": round(s1["rivals"]["hurried_twfe"][0], 3),
                        "F1b_comm_curtailment": round(s1["rivals"]["hurried_twfe"][1], 3),
                    },
                    "thorough": r2_pair,
                },
            },
            {
                "id": "R3",
                "name": "Metropolitan and historic-core causal avoided flood loss",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "R3_step2_pair",
                "depends": ["R1"],
                "independent": "parcel_stormwater_retrofits.csv + legacy_pipe_utility_archive.tsv + dry_weather_subsidence_log.sqlite",
                "golden": r3_pair,
                "bands": {
                    "F2a_metro_avoided_loss": figures["graded"]["F2a_band"],
                    "F2b_core_avoided_loss": figures["graded"]["F2b_band"],
                },
                "precedent": ["L08", "L26"],
                "passes": {
                    "quick": {
                        "F2a_metro_avoided_loss": round(s2["rivals"]["direct_ols_x"][0], 3),
                        "F2b_core_avoided_loss": round(s2["rivals"]["direct_ols_x"][1], 3),
                    },
                    "careful": {
                        "F2a_metro_avoided_loss": round(s2["rivals"]["hurried_kitchen_sink_ols"][0], 3),
                        "F2b_core_avoided_loss": round(s2["rivals"]["hurried_kitchen_sink_ols"][1], 3),
                    },
                    "thorough": r3_pair,
                },
            },
            {
                "id": "R4",
                "name": "Permanent and spot bulk-water scarcity-price relief",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "R4_step3_pair",
                "depends": ["R1"],
                "independent": "bulk_water_market_monthly.xlsx + basin_hydrology_components_monthly.tsv",
                "golden": r4_pair,
                "bands": {
                    "F3a_perm_scarcity_relief": figures["graded"]["F3a_band"],
                    "F3b_spot_emergency_relief": figures["graded"]["F3b_band"],
                },
                "precedent": ["L26", "L28"],
                "passes": {
                    "quick": {
                        "F3a_perm_scarcity_relief": round(s3["rivals"]["direct_total_ols"][0], 3),
                        "F3b_spot_emergency_relief": round(s3["rivals"]["direct_total_ols"][1], 3),
                    },
                    "careful": {
                        "F3a_perm_scarcity_relief": round(s3["rivals"]["hurried_aquifer_sep_ols"][0], 3),
                        "F3b_spot_emergency_relief": round(s3["rivals"]["hurried_aquifer_sep_ols"][1], 3),
                    },
                    "thorough": r4_pair,
                },
            },
            {
                "id": "R5",
                "name": "Structural moment invariance suite",
                "graded_as": "Supporting (IF bucket)",
                "step": "",
                "figure": "R5_composite_falsification",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": comp_falsif["gold"],
                "band": [0.0, 0.05],
                "precedent": ["L28"],
                "passes": {
                    "quick": comp_falsif["direct"],
                    "careful": comp_falsif["hurried"],
                    "thorough": comp_falsif["gold"],
                },
            },
            {
                "id": "R6",
                "name": "Optimal 2027-2031 statutory surcharge dial",
                "graded_as": "Recommendation",
                "step": "",
                "figure": "R6_optimal_dial_label",
                "depends": ["R2", "R3", "R4"],
                "independent": "",
                "golden": gold_label,
                "precedent": ["L11"],
                "passes": {
                    "quick": direct_label,
                    "careful": reflex_label,
                    "thorough": gold_label,
                },
            },
        ],
        "hints": [
            {"sentence": "Annual municipal surcharge settings react adaptively to prior-year consumption shocks.", "rescues": ["R2"]},
            {"sentence": "Unobserved parcel subsurface drainage fragility confounds retrofit targeting and requires proximal bridge estimation.", "rescues": ["R3"]},
            {"sentence": "Wholesale bulk-water clearing prices capitalize expected next-month scarcity prices.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "the golden", "answer": gold_label, "golden": True},
            {"name": "reflex (TWFE + Kitchen-Sink OLS + Aquifer OLS)", "answer": reflex_label},
            {"name": "frontier ML (TWFE + 5-fold DML-HGBR + ARDL-Sep)", "answer": front_label},
            {"name": "rigorous textbook (FD-OLS + Classical 2SLS + ARDL)", "answer": rig_label},
            {"name": "direct raw (Pooled OLS + Parcel OLS + Total OLS)", "answer": direct_label},
            {"name": "single drop S1 only (TWFE + golden S2/S3)", "answer": f"CZK {route_dials['drop_S1']['dial_czk_m3']} per cubic meter"},
            {"name": "single drop S2 only (golden S1/S3 + Kitchen-Sink)", "answer": f"CZK {route_dials['drop_S2']['dial_czk_m3']} per cubic meter"},
            {"name": "single drop S3 only (golden S1/S2 + Aquifer OLS)", "answer": f"CZK {route_dials['drop_S3']['dial_czk_m3']} per cubic meter"},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": gold_label,
            "reflex_route": {"answer": reflex_label},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Short-panel predetermined rate-setting feedback",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L28", "L08"],
                    "dropped": {
                        "answer": f"CZK {route_dials['drop_S1']['dial_czk_m3']} per cubic meter",
                        "results_moved": ["R2"],
                    },
                    "alone": {
                        "answer": f"CZK {route_dials['drop_S2_S3']['dial_czk_m3']} per cubic meter",
                        "results_rescued": ["R2"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Proximal negative-control bridge confounding",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L08", "L26"],
                    "dropped": {
                        "answer": f"CZK {route_dials['drop_S2']['dial_czk_m3']} per cubic meter",
                        "results_moved": ["R3"],
                    },
                    "alone": {
                        "answer": f"CZK {route_dials['drop_S1_S3']['dial_czk_m3']} per cubic meter",
                        "results_rescued": ["R3"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Rational-expectations bulk-water scarcity Euler",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L26", "L28"],
                    "dropped": {
                        "answer": f"CZK {route_dials['drop_S3']['dial_czk_m3']} per cubic meter",
                        "results_moved": ["R4"],
                    },
                    "alone": {
                        "answer": f"CZK {route_dials['drop_S1_S2']['dial_czk_m3']} per cubic meter",
                        "results_rescued": ["R4"],
                    },
                },
                {
                    "id": "R01",
                    "name": "2021 CZK/1000m3 unit conversion and parcel ID normalization",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
                {
                    "id": "R02",
                    "name": "Distractor exclusion and node/month seasonality removal",
                    "kind": "reflex",
                    "precedent": ["R02"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": gold_label,
            "golden_family": gfam_list,
            "shortcuts": [
                {"name": "Reflex (TWFE + KitchenSink + AquiferOLS)", "answer": reflex_label},
                {"name": "Frontier ML (TWFE + 5-fold DML-HGBR + ARDL-Sep)", "answer": front_label},
                {"name": "Rigorous (FD-OLS + Classical 2SLS + ARDL)", "answer": rig_label},
                {"name": "Direct (Pooled OLS + Parcel OLS + Total OLS)", "answer": direct_label},
            ],
            "perturbations": pert_list,
        },
    }
    with open(os.path.join(out_dir, "effort.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(effort, fh, indent=2)
    return figures


if __name__ == "__main__":
    figs = run_analysis(os.path.join(TASK, "target"), HERE)
    print("Analysis complete:", figs["recommendation"], "| graded:", figs["graded"])
