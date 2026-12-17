#!/usr/bin/env python3
"""End-to-end statistical estimation on the cut pack for ag_task4 (architecture v4).

Reads ONLY the shipped files inside target/ (SQLite, semicolon/comma-decimal CSV,
CBS vintage CSV, Eurostat XLSX, JSON, TSV), computes:
  - Golden point estimates across all 3 strictly independent steps
  - Full 14-variant structural battery per step (42 defensible rebuilds)
  - Direct, Hurried/Reflex, Rigorous, Cutoff (+ sub-settings including observed-flow pivots,
    Binary Heckman ML/2Step, First-Price B_(1) MLE, LOO-Mean OLS, RowNorm OLS, Eq-Aoff OLS,
    QtrOnly FIML, FLQ, SLQ), Generous, Hedge, Over-corrected, and One-Fact Shortcut routes
  - Non-target structural-invariant diagnostic suite
  - 2027-2032 Deltalijn capital phasing trajectory (Combine)
and writes generator/figures.json and generator/effort.json from the exact same objects.
"""
import csv
import json
import os
import sqlite3

import numpy as np
import openpyxl
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from scipy.stats import gamma as gammadist, invgauss, norm, t as tdist, weibull_min

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")

BAND_LABELS_M1 = [
    "Core Rail Spine Only (Defer Outer Branch)",
    "Core Rail + Outer Express BRT Feeder",
    "Full Dual-Branch Heavy Rail",
]
BAND_LABELS_M2 = [
    "Deficit-Grant Required TOD Framework",
    "Standard Commercial-Anchor TOD Land-Value Capture",
    "Self-Financing High-Yield TOD District",
]
BAND_LABELS_M3 = [
    "Extended 8-Year Phased Co-Financing (2027-2034)",
    "6-Year Standard National Co-Financing (2027-2032)",
    "Accelerated 4-Year Growth Bond (2027-2030)",
]

THRESH_M1 = (35.0, 58.0)
THRESH_M2 = (190.0, 260.0)
THRESH_M3 = (1.26, 1.59)


def _band_of(val, lo, hi):
    if val < lo:
        return 0
    if val < hi:
        return 1
    return 2


def plan_code_from_metrics(m1, m2, m3):
    b1 = _band_of(m1, *THRESH_M1)
    b2 = _band_of(m2, *THRESH_M2)
    b3 = _band_of(m3, *THRESH_M3)
    prof = (b1, b2, b3)
    if prof == (0, 0, 0):
        return "Plan P1-Lite", prof
    if prof == (1, 1, 1):
        return "Plan P2-Standard", prof
    if prof == (2, 2, 2):
        return "Plan P3-Full", prof
    return f"Plan P{b1 + 1}-{b2}-{b3}", prof


def _parse_eu_float(s):
    return float(str(s).strip().replace(",", "."))


def load_pack(target_dir=TARGET_DIR):
    """Load and clean all 3 disjoint systems strictly from shipped files in target_dir."""
    # --- System 1: SQLite mobility network ---
    db_path = os.path.join(target_dir, "deltalijn_mobility_network.sqlite")
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    hubs = cur.execute(
        "SELECT hub_id, hub_name, hub_cluster, rd_x_km, rd_y_km, commuters_daily_2025 "
        "FROM employment_hubs ORDER BY hub_id"
    ).fetchall()
    wards = cur.execute(
        "SELECT ward_id, ward_name, ward_zone, rd_x_km, rd_y_km "
        "FROM residential_wards ORDER BY ward_id"
    ).fetchall()
    od_rows = cur.execute(
        "SELECT hub_id, ward_id, daily_commuters_2025 FROM commuting_od_flows_2025"
    ).fetchall()
    tt_rows = cur.execute(
        "SELECT hub_id, ward_id, tau_peak_min_2025, tau_peak_min_2030, tau_offpeak_road_min_2025 "
        "FROM peak_travel_times_2025_2030"
    ).fetchall()
    hist_rows = cur.execute(
        "SELECT hub_id, ward_id, daily_commuters_2022, tau_peak_min_2022, upgraded_2022_2025 "
        "FROM historical_commuting_2022"
    ).fetchall()
    conn.close()

    M, J = len(hubs), len(wards)
    hub_idx = {h[0]: i for i, h in enumerate(hubs)}
    ward_idx = {w[0]: j for j, w in enumerate(wards)}
    W_hub = np.array([float(h[5]) for h in hubs])
    is_core_hub = np.array([h[2] == "CORE_RDH" for h in hubs], dtype=bool)
    is_suburban_ward = np.array([w[2] == "SUBURBAN_RING" for w in wards], dtype=bool)
    is_outer_ward = np.array([w[2] == "OUTER_POLDER_BRANCH" for w in wards], dtype=bool)

    T_obs = np.zeros((M, J), dtype=float)
    for hid, wid, cnt in od_rows:
        T_obs[hub_idx[hid], ward_idx[wid]] = float(cnt)

    tau = np.zeros((M, J), dtype=float)
    tau_2030 = np.zeros((M, J), dtype=float)
    tau_offpeak = np.zeros((M, J), dtype=float)
    for hid, wid, t25, t30, toff in tt_rows:
        tau[hub_idx[hid], ward_idx[wid]] = float(t25)
        tau_2030[hub_idx[hid], ward_idx[wid]] = float(t30)
        tau_offpeak[hub_idx[hid], ward_idx[wid]] = float(toff)

    T_obs_2022 = np.zeros((M, J), dtype=float)
    tau_2022 = np.zeros((M, J), dtype=float)
    upgraded_2022_2025 = np.zeros((M, J), dtype=int)
    for hid, wid, cnt22, t22, upg in hist_rows:
        T_obs_2022[hub_idx[hid], ward_idx[wid]] = float(cnt22)
        tau_2022[hub_idx[hid], ward_idx[wid]] = float(t22)
        upgraded_2022_2025[hub_idx[hid], ward_idx[wid]] = int(upg)

    s1_data = {
        "M": M, "J": J, "hubs": hubs, "wards": wards,
        "W_hub": W_hub, "is_core_hub": is_core_hub,
        "is_suburban_ward": is_suburban_ward, "is_outer_ward": is_outer_ward,
        "T_obs": T_obs, "tau": tau, "tau_2030": tau_2030, "tau_offpeak": tau_offpeak,
        "T_obs_2022": T_obs_2022, "tau_2022": tau_2022, "upgraded_2022_2025": upgraded_2022_2025,
    }

    # --- System 2: Semicolon-delimited cadastral CSV + zoning JSON ---
    with open(os.path.join(target_dir, "deltalijn_station_precinct_zoning_plan.json"), encoding="utf-8") as fh:
        zoning = json.load(fh)

    sec_map = {"OFFICE": 0, "LOGISTICS": 1, "RESIDENTIAL": 2}
    A_l, X_l, Z0_l, Z1_l, Z2_l, win_l, y_l, q_l, are_l = [], [], [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "zuid_holland_mixed_use_parcel_sales.csv"), encoding="utf-8", newline="") as fh:
        rdr = csv.DictReader(fh, delimiter=";")
        for r in rdr:
            unit = r["unit_code"].strip()
            p_rep = _parse_eu_float(r["clearing_price_reported"])
            is_are = (unit == "EUR_PER_ARE")
            p_sqm = p_rep / 100.0 if is_are else p_rep
            y_l.append(np.log(p_sqm))
            A_l.append(_parse_eu_float(r["log_access_index"]))
            X_l.append(_parse_eu_float(r["lot_frontage_std"]))
            Z0_l.append(_parse_eu_float(r["fiber_trunk_grade"]))
            Z1_l.append(_parse_eu_float(r["freight_bay_clearance"]))
            Z2_l.append(_parse_eu_float(r["park_school_frontage"]))
            win_l.append(sec_map[r["winning_sector"].strip()])
            q_l.append(r["sale_quarter"].strip())
            are_l.append(is_are)

    s2_data = {
        "N": len(y_l),
        "A": np.array(A_l), "X": np.array(X_l),
        "Z0": np.array(Z0_l), "Z1": np.array(Z1_l), "Z2": np.array(Z2_l),
        "win": np.array(win_l, dtype=int),
        "y_obs": np.array(y_l),
        "sale_quarters": q_l,
        "are_mask": np.array(are_l, dtype=bool),
        "A_pre": float(zoning["commercial_office_tod_evaluation"]["pre_rail_log_access_index"]),
        "A_post": float(zoning["commercial_office_tod_evaluation"]["post_rail_log_access_index"]),
        "A_hub": float(zoning["residential_station_hub_evaluation"]["hub_log_access_index"]),
        "X_ref": float(zoning["residential_station_hub_evaluation"]["reference_lot_frontage_std"]),
        "Z2_ref": float(zoning["residential_station_hub_evaluation"]["reference_park_school_frontage"]),
        "zoning": zoning,
    }

    # --- System 3: Eurostat XLSX + CBS vintage CSV + macro TSV + subzone TSV ---
    wb = openpyxl.load_workbook(os.path.join(target_dir, "cbs_national_io_and_accounts.xlsx"), data_only=False)
    ws1 = wb["NACE_Tech_Matrix_A"]
    codes = [ws1.cell(row=6 + i, column=1).value for i in range(8)]
    names = [ws1.cell(row=6 + i, column=2).value for i in range(8)]
    A_nat = np.array([[float(ws1.cell(row=6 + i, column=3 + j).value) for j in range(8)] for i in range(8)])
    v_nat = 1.0 - A_nat.sum(axis=0)

    ws2 = wb["ZuidHolland_Employment_LQ"]
    zh_fte_8 = np.array([float(ws2.cell(row=5 + i, column=3).value) for i in range(8)])
    nl_fte_8 = np.array([float(ws2.cell(row=5 + i, column=4).value) for i in range(8)])
    zh_other = float(ws2.cell(row=13, column=3).value)
    nl_other = float(ws2.cell(row=13, column=4).value)
    tot_zh = float(zh_fte_8.sum()) + zh_other
    tot_nl = float(nl_fte_8.sum()) + nl_other
    e_share = tot_zh / tot_nl
    LQ = (zh_fte_8 / tot_zh) / (nl_fte_8 / tot_nl)

    ws3 = wb["Deltalijn_Capital_Demand"]
    capex_vec = np.array([float(ws3.cell(row=5 + i, column=3).value) for i in range(8)])
    capex_tot = float(capex_vec.sum())
    w_prog = capex_vec / capex_tot
    wb.close()

    with open(os.path.join(target_dir, "zuid_holland_subzone_directory.tsv"), encoding="utf-8", newline="") as fh:
        subzones = [r["subzone_id"].strip() for r in csv.DictReader(fh, delimiter="\t")]
    sz_idx = {s: i for i, s in enumerate(subzones)}

    quarters, macro_vals = [], []
    with open(os.path.join(target_dir, "nl_macro_business_cycle_index.tsv"), encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            quarters.append(r["quarter"].strip())
            macro_vals.append(float(r["nl_macro_cycle_idx"]))
    q_idx = {q: i for i, q in enumerate(quarters)}
    macro_q = np.array(macro_vals)

    sec_idx = {c: i for i, c in enumerate(codes)}
    n_z, n_q, K = len(subzones), len(quarters), len(codes)
    Y_panel = np.full((n_z, n_q, K), np.nan)
    n_raw_panel = 0
    n_prov = 0
    n_def = 0
    best_rev = {}
    with open(os.path.join(target_dir, "regional_subzone_sector_output_panel.csv"), encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            n_raw_panel += 1
            vint = r["release_vintage"].strip()
            if vint != "DEFINITIVE":
                n_prov += 1
                continue
            n_def += 1
            key = (sz_idx[r["subzone_id"].strip()], q_idx[r["quarter"].strip()], sec_idx[r["nace_code"].strip()])
            rev = int(r["revision_seq"])
            if key not in best_rev or rev >= best_rev[key]:
                best_rev[key] = rev
                Y_panel[key] = float(r["output_growth_idx"])
    assert not np.isnan(Y_panel).any(), "Missing definitive panel cells"

    with open(os.path.join(target_dir, "deltalijn_engineering_cost_schedule.json"), encoding="utf-8") as fh:
        eng_sched = json.load(fh)

    s3_data = {
        "K": K, "n_zones": n_z, "n_q": n_q,
        "codes": codes, "names": names,
        "A_nat": A_nat, "v_nat": v_nat, "LQ": LQ, "e_share": e_share,
        "capex_vec": capex_vec, "capex_tot": capex_tot, "w_prog": w_prog,
        "subzones": subzones, "quarters": quarters, "macro_q": macro_q,
        "Y_panel": Y_panel, "n_raw_panel": n_raw_panel, "n_prov": n_prov, "n_def": n_def,
        "eng_sched": eng_sched,
    }
    return {"s1": s1_data, "s2": s2_data, "s3": s3_data}


def run_step1(d):
    M, J = d["M"], d["J"]
    W_hub = d["W_hub"]
    T_obs = d["T_obs"]
    tau, tau_2030 = d["tau"], d["tau_2030"]
    core_m = d["is_core_hub"]
    sub_j = d["is_suburban_ward"]
    outer_j = d["is_outer_ward"]
    inner_j = ~outer_j

    base_outer = float(T_obs[np.ix_(core_m, outer_j)].sum() / 1000.0)
    base_sub = float(T_obs[np.ix_(core_m, sub_j)].sum() / 1000.0)

    def ml_probs_betas(delta, betas, weights, tau_mat):
        u = delta[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]
        lp = u - logsumexp(u, axis=-1, keepdims=True)
        return np.tensordot(weights, np.exp(lp), axes=([0], [0]))

    def outer_gain_k(T_post):
        return float(T_post[np.ix_(core_m, outer_j)].sum() / 1000.0 - base_outer)

    def suburban_relief_k(T_post):
        return float(base_sub - T_post[np.ix_(core_m, sub_j)].sum() / 1000.0)

    def model_metrics(P_post):
        T_post = W_hub[:, None] * P_post
        return outer_gain_k(T_post), suburban_relief_k(T_post)

    def pivot_metrics(P_base, P_post):
        T_raw = T_obs * (P_post / np.clip(P_base, 1e-15, 1.0))
        T_piv = W_hub[:, None] * (T_raw / np.clip(T_raw.sum(axis=1, keepdims=True), 1e-15, None))
        return outer_gain_k(T_piv), suburban_relief_k(T_piv)

    def fit_lognorm_ml(n_nodes=20, hub_mask=None, qmc=False):
        if hub_mask is None:
            hub_mask = np.ones(M, dtype=bool)
        Tm = T_obs[hub_mask]
        t0 = tau[hub_mask]
        if qmc:
            u_q = (np.arange(1, n_nodes + 1) - 0.5) / n_nodes
            z_nd = norm.ppf(u_q)
            p_wt = np.full(n_nodes, 1.0 / n_nodes)
        else:
            gx, gw = np.polynomial.hermite.hermgauss(n_nodes)
            z_nd, p_wt = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)

        def nll_and_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            mu_b = theta[J - 1]
            log_s = np.clip(theta[J], -4.0, 2.0)
            sig_b = np.exp(log_s)
            betas = np.exp(mu_b + sig_b * z_nd)
            u = delta[None, None, :] - betas[:, None, None] * t0[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(p_wt, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(Tm * np.log(P_safe))
            W_qmj = p_wt[:, None, None] * pq * (Tm / P_safe)[None, :, :]
            grad_u = W_qmj - W_qmj.sum(axis=-1, keepdims=True) * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_beta = -np.sum(grad_u * (-t0[None, :, :]), axis=(1, 2))
            g_mu = np.sum(g_beta * betas)
            g_logs = np.sum(g_beta * betas * (sig_b * z_nd))
            return nll, np.concatenate([g_d, [g_mu, g_logs]])

        x0 = np.concatenate([np.zeros(J - 1), [np.log(0.07), np.log(1.1)]])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS")
        d_hat = np.concatenate([[0.0], res.x[:J - 1]])
        mu_h, sig_h = float(res.x[J - 1]), float(np.exp(np.clip(res.x[J], -4.0, 2.0)))
        betas_h = np.exp(mu_h + sig_h * z_nd)
        p0 = ml_probs_betas(d_hat, betas_h, p_wt, tau)
        p1 = ml_probs_betas(d_hat, betas_h, p_wt, tau_2030)
        g, s = model_metrics(p1)
        return float(res.fun), d_hat, mu_h, sig_h, p0, p1, g, s

    nll_gold, d_gold, mu_gold, sig_gold, p0_gold, p1_gold, gold_gain, gold_sub = fit_lognorm_ml(n_nodes=20)

    def fit_param_ml(dist_kind, n_nodes=24):
        u_q = (np.arange(1, n_nodes + 1) - 0.5) / n_nodes
        p_wt = np.full(n_nodes, 1.0 / n_nodes)

        def get_betas(a, b):
            if dist_kind == "gamma":
                return np.clip(gammadist.ppf(u_q, a=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            if dist_kind == "weibull":
                return np.clip(weibull_min.ppf(u_q, c=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            if dist_kind == "invgauss":
                return np.clip(invgauss.ppf(u_q, mu=np.exp(a), scale=np.exp(b)), 1e-4, 3.0)
            raise ValueError(dist_kind)

        def nll_and_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            a, b = theta[J - 1], theta[J]
            betas = get_betas(a, b)
            u = delta[None, None, :] - betas[:, None, None] * tau[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(p_wt, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(T_obs * np.log(P_safe))
            W_qmj = p_wt[:, None, None] * pq * (T_obs / P_safe)[None, :, :]
            grad_u = W_qmj - W_qmj.sum(axis=-1, keepdims=True) * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_beta = -np.sum(grad_u * (-tau[None, :, :]), axis=(1, 2))
            eps = 1e-5
            db_da = (get_betas(a + eps, b) - get_betas(a - eps, b)) / (2.0 * eps)
            db_db = (get_betas(a, b + eps) - get_betas(a, b - eps)) / (2.0 * eps)
            return nll, np.concatenate([g_d, [np.dot(g_beta, db_da), np.dot(g_beta, db_db)]])

        inits = {
            "gamma": [np.log(0.60), np.log(0.24)],
            "weibull": [np.log(0.70), np.log(0.14)],
            "invgauss": [np.log(1.8), np.log(0.08)],
        }
        x0 = np.concatenate([d_gold[1:], inits[dist_kind]])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS", options={"maxiter": 120})
        d_h = np.concatenate([[0.0], res.x[:J - 1]])
        betas_h = get_betas(res.x[J - 1], res.x[J])
        p1 = ml_probs_betas(d_h, betas_h, p_wt, tau_2030)
        return model_metrics(p1)

    def fit_lc_ml(K_cls):
        def nll_and_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            betas = np.exp(np.clip(theta[J - 1:J - 1 + K_cls], -6.0, 1.5))
            w_raw = np.concatenate([[0.0], theta[J - 1 + K_cls:]])
            w = np.exp(w_raw - logsumexp(w_raw))
            u = delta[None, None, :] - betas[:, None, None] * tau[None, :, :]
            lp = u - logsumexp(u, axis=-1, keepdims=True)
            pq = np.exp(lp)
            P = np.tensordot(w, pq, axes=([0], [0]))
            P_safe = np.clip(P, 1e-15, 1.0)
            nll = -np.sum(T_obs * np.log(P_safe))
            W_qmj = w[:, None, None] * pq * (T_obs / P_safe)[None, :, :]
            grad_u = W_qmj - W_qmj.sum(axis=-1, keepdims=True) * pq
            g_d = -grad_u.sum(axis=(0, 1))[1:]
            g_logb = -np.sum(grad_u * (-tau[None, :, :]), axis=(1, 2)) * betas
            q_tot = W_qmj.sum(axis=(1, 2))
            g_w = -(q_tot - w * q_tot.sum())[1:]
            return nll, np.concatenate([g_d, g_logb, g_w])

        init_b = np.linspace(np.log(0.015), np.log(0.35), K_cls)
        x0 = np.concatenate([d_gold[1:], init_b, np.zeros(K_cls - 1)])
        res = minimize(nll_and_grad, x0, jac=True, method="BFGS")
        d_h = np.concatenate([[0.0], res.x[:J - 1]])
        betas_h = np.exp(np.clip(res.x[J - 1:J - 1 + K_cls], -6.0, 1.5))
        w_raw = np.concatenate([[0.0], res.x[J - 1 + K_cls:]])
        w_h = np.exp(w_raw - logsumexp(w_raw))
        p1 = ml_probs_betas(d_h, betas_h, w_h, tau_2030)
        return model_metrics(p1)

    variants = {}
    variants["LogNormal_GH20"] = (gold_gain, gold_sub)
    variants["LogNormal_GH20_Pivot"] = pivot_metrics(p0_gold, p1_gold)
    for nn in (12, 32, 48):
        _, _, _, _, _, _, g, s = fit_lognorm_ml(n_nodes=nn)
        variants[f"LogNormal_GH{nn}"] = (g, s)
    for nn in (30, 60):
        _, _, _, _, _, _, g, s = fit_lognorm_ml(n_nodes=nn, qmc=True)
        variants[f"LogNormal_QMC{nn}"] = (g, s)
    for dk in ("gamma", "weibull", "invgauss"):
        variants[f"{dk.capitalize()}_ML"] = fit_param_ml(dk)
    for kc in (3, 4, 5):
        variants[f"LatentClass_K{kc}"] = fit_lc_ml(kc)
    ord_w = np.argsort(W_hub)
    m_sm = np.ones(M, dtype=bool); m_sm[ord_w[:5]] = False
    _, _, _, _, _, _, g, s = fit_lognorm_ml(n_nodes=20, hub_mask=m_sm)
    variants["LogNormal_Drop5SmallHubs"] = (g, s)

    # IIA Rivals (PPML: both FE-gravity model and observed-2025-flow pivots)
    tau_2022 = d["tau_2022"]
    T_obs_2022 = d["T_obs_2022"]
    upg_mask = d["upgraded_2022_2025"] == 1

    def fit_ppml(basis_fn, T_fit=None, tau_fit=None):
        if T_fit is None:
            T_fit = T_obs
        if tau_fit is None:
            tau_fit = tau
        B_fit = basis_fn(tau_fit)
        B0, B1, B22 = basis_fn(tau), basis_fn(tau_2030), basis_fn(tau_2022)
        K = B_fit.shape[-1]
        def nll_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            coef = theta[J - 1:]
            u = delta[None, :] + np.tensordot(B_fit, coef, axes=([-1], [0]))
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.exp(lp)
            nll = -np.sum(T_fit * lp)
            diff = p * W_hub[:, None] - T_fit
            return nll, np.concatenate([diff.sum(axis=0)[1:], np.tensordot(diff, B_fit, axes=([0, 1], [0, 1]))])
        res = minimize(nll_grad, np.zeros(J - 1 + K), jac=True, method="BFGS")
        delta = np.concatenate([[0.0], res.x[:J - 1]])
        coef = res.x[J - 1:]
        u0 = delta[None, :] + np.tensordot(B0, coef, axes=([-1], [0]))
        p0 = np.exp(u0 - logsumexp(u0, axis=1, keepdims=True))
        u1 = delta[None, :] + np.tensordot(B1, coef, axes=([-1], [0]))
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        u22 = delta[None, :] + np.tensordot(B22, coef, axes=([-1], [0]))
        p22 = np.exp(u22 - logsumexp(u22, axis=1, keepdims=True))
        return float(res.fun), p0, p1, p22, model_metrics(p1), pivot_metrics(p0, p1)

    nll_exp, p0_exp, _, p22_exp, (exp_gain, exp_sub), (expp_gain, expp_sub) = fit_ppml(lambda t: (-t)[..., None])
    nll_pow, p0_pow, _, p22_pow, (pow_gain, pow_sub), (powp_gain, powp_sub) = fit_ppml(lambda t: (-np.log(t))[..., None])
    nll_tan, p0_tan, _, p22_tan, (tan_gain, tan_sub), (tanp_gain, tanp_sub) = fit_ppml(lambda t: np.stack([-t, -np.log(t)], axis=-1))
    knots = np.quantile(tau, [0.15, 0.30, 0.50, 0.70, 0.85])
    def spline_basis(t):
        cols = [-t, -t**2 / 100.0, -t**3 / 10000.0] + [-np.maximum(0.0, t - k)**3 / 10000.0 for k in knots]
        return np.stack(cols, axis=-1)
    nll_spl, p0_spl, p1_spl_full, p22_spl, (spl_gain, spl_sub), (splp_gain, splp_sub) = fit_ppml(spline_basis)

    pred_spl = W_hub[:, None] * p0_spl
    spl_r2 = float(1.0 - np.sum((T_obs - pred_spl)**2) / np.sum((T_obs - T_obs.mean())**2))

    # One-Fact Shortcut: Origin-specific slope PPML
    def fit_origin_slope_ppml():
        def nll_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            bm = theta[J - 1:]
            u = delta[None, :] - bm[:, None] * tau
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.exp(lp)
            nll = -np.sum(T_obs * lp)
            diff = p * W_hub[:, None] - T_obs
            return nll, np.concatenate([diff.sum(axis=0)[1:], np.sum(diff * (-tau), axis=1)])
        res = minimize(nll_grad, np.concatenate([np.zeros(J - 1), np.full(M, 0.08)]), jac=True, method="BFGS")
        delta = np.concatenate([[0.0], res.x[:J - 1]])
        bm = res.x[J - 1:]
        u1 = delta[None, :] - bm[:, None] * tau_2030
        p1 = np.exp(u1 - logsumexp(u1, axis=1, keepdims=True))
        return model_metrics(p1)
    ofs_gain, ofs_sub = fit_origin_slope_ppml()

    # Cutoff routes
    def fit_ppml_cutoff(cut_min):
        cmask = tau <= cut_min
        W_c = np.where(cmask, T_obs, 0.0).sum(axis=1)
        def nll_grad(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            b = theta[J - 1]
            u = np.where(cmask, delta[None, :] - b * tau, -1e9)
            lp = u - logsumexp(u, axis=1, keepdims=True)
            p = np.where(cmask, np.exp(lp), 0.0)
            nll = -np.sum(np.where(cmask, T_obs * lp, 0.0))
            diff = p * W_c[:, None] - np.where(cmask, T_obs, 0.0)
            return nll, np.concatenate([diff.sum(axis=0)[1:], [np.sum(diff * (-tau))]])
        res = minimize(nll_grad, np.concatenate([np.zeros(J - 1), [0.10]]), jac=True, method="BFGS")
        delta = np.concatenate([[0.0], res.x[:J - 1]])
        b = res.x[J - 1]
        p1 = np.exp(delta[None, :] - b * tau_2030 - logsumexp(delta[None, :] - b * tau_2030, axis=1, keepdims=True))
        return model_metrics(p1)
    cut35_gain, cut35_sub = fit_ppml_cutoff(35.0)
    cut45_gain, cut45_sub = fit_ppml_cutoff(45.0)

    # Over-corrected / generous nested logit (rigid Outer-Polder nesting)
    gh20_x, gh20_w = np.polynomial.hermite.hermgauss(20)
    gh20_z, gh20_p = np.sqrt(2.0) * gh20_x, gh20_w / np.sqrt(np.pi)
    def nested_outer_probs(lam_nest, tau_mat):
        betas = np.exp(mu_gold + sig_gold * gh20_z)
        u = d_gold[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]
        u_in = u[:, :, inner_j]
        u_out = u[:, :, outer_j]
        iv_out = lam_nest * logsumexp(u_out / lam_nest, axis=-1, keepdims=True)
        denom = logsumexp(np.concatenate([u_in, iv_out], axis=-1), axis=-1, keepdims=True)
        p_in = np.exp(u_in - denom)
        p_nest = np.exp(iv_out - denom)
        p_cond_out = np.exp(u_out / lam_nest - logsumexp(u_out / lam_nest, axis=-1, keepdims=True))
        pq = np.empty_like(u)
        pq[:, :, inner_j] = p_in
        pq[:, :, outer_j] = p_nest * p_cond_out
        return np.tensordot(gh20_p, pq, axes=([0], [0]))

    over_gain, over_sub = model_metrics(nested_outer_probs(0.20, tau_2030))
    gen_gain, gen_sub = model_metrics(nested_outer_probs(0.25, tau_2030))

    # Historical 2022-2025 timetable acceleration validation (Charter Section 2.3)
    dT_obs = T_obs - T_obs_2022
    obs_upg_gain_k = float(dT_obs[upg_mask].sum() / 1000.0)

    def _hist_metrics(dT_pred):
        e_u = dT_pred[upg_mask] - dT_obs[upg_mask]
        y_u = dT_obs[upg_mask]
        rmse_u = float(np.sqrt(np.mean(e_u**2)))
        r2_u = float(1.0 - np.sum(e_u**2) / np.sum((y_u - y_u.mean())**2))
        rmse_all = float(np.sqrt(np.mean((dT_pred - dT_obs)**2)))
        return {
            "upg_rmse": round(rmse_u, 2),
            "upg_r2": round(r2_u, 4),
            "all1440_rmse": round(rmse_all, 2),
            "pred_upg_gain_k": round(float(dT_pred[upg_mask].sum() / 1000.0), 2),
        }

    p22_gold = ml_probs_betas(d_gold, np.exp(mu_gold + sig_gold * gh20_z), gh20_p, tau_2022)
    ly = np.log(np.maximum(T_obs, 1.0))
    lt = np.log(tau)
    ly_2w = ly - ly.mean(axis=0, keepdims=True) - ly.mean(axis=1, keepdims=True) + ly.mean()
    lt_2w = lt - lt.mean(axis=0, keepdims=True) - lt.mean(axis=1, keepdims=True) + lt.mean()
    beta_loglog = float(np.sum(lt_2w * ly_2w) / np.sum(lt_2w**2))
    dT_loglog_back = T_obs - T_obs * (tau_2022 / tau) ** beta_loglog

    # Observed-2022 pivot backcast for power-law PPML (matches v3 Run 1 protocol)
    T_pow_piv_25 = T_obs_2022 * (p0_pow / np.clip(p22_pow, 1e-15, 1.0))
    T_pow_piv_25 = W_hub[:, None] * (T_pow_piv_25 / np.clip(T_pow_piv_25.sum(axis=1, keepdims=True), 1e-15, None))
    dT_pow_piv = T_pow_piv_25 - T_obs_2022

    def _fit_ln_general(T_list, tau_list):
        def nll_g(theta):
            delta = np.concatenate([[0.0], theta[:J - 1]])
            mu_b = theta[J - 1]
            sig_b = np.exp(np.clip(theta[J], -4.0, 2.0))
            betas = np.exp(mu_b + sig_b * gh20_z)
            tot_nll = 0.0
            g_d = np.zeros(J - 1)
            g_mu, g_logs = 0.0, 0.0
            for T_m, t_m in zip(T_list, tau_list):
                u = delta[None, None, :] - betas[:, None, None] * t_m[None, :, :]
                lp = u - logsumexp(u, axis=-1, keepdims=True)
                pq = np.exp(lp)
                P = np.clip(np.tensordot(gh20_p, pq, axes=([0], [0])), 1e-15, 1.0)
                tot_nll += -float(np.sum(T_m * np.log(P)))
                W_qmj = gh20_p[:, None, None] * pq * (T_m / P)[None, :, :]
                grad_u = W_qmj - W_qmj.sum(axis=-1, keepdims=True) * pq
                g_d += -grad_u.sum(axis=(0, 1))[1:]
                g_beta = -np.sum(grad_u * (-t_m[None, :, :]), axis=(1, 2))
                g_mu += float(np.sum(g_beta * betas))
                g_logs += float(np.sum(g_beta * betas * (sig_b * gh20_z)))
            return tot_nll, np.concatenate([g_d, [g_mu, g_logs]])
        x0 = np.concatenate([d_gold[1:], [mu_gold, np.log(sig_gold)]])
        res = minimize(nll_g, x0, jac=True, method="BFGS")
        dh = np.concatenate([[0.0], res.x[:J - 1]])
        bh = np.exp(res.x[J - 1] + np.exp(np.clip(res.x[J], -4.0, 2.0)) * gh20_z)
        return (
            ml_probs_betas(dh, bh, gh20_p, tau_2022),
            ml_probs_betas(dh, bh, gh20_p, tau),
            ml_probs_betas(dh, bh, gh20_p, tau_2030),
        )

    _, _, p30_pool = _fit_ln_general([T_obs_2022, T_obs], [tau_2022, tau])
    p22_oos_ln, p25_oos_ln, p30_oos_ln = _fit_ln_general([T_obs_2022], [tau_2022])
    _, p25_oos_spl, _, p22_oos_spl, _, _ = fit_ppml(spline_basis, T_fit=T_obs_2022, tau_fit=tau_2022)
    pool_g, pool_s = model_metrics(p30_pool)
    oos_g, oos_s = model_metrics(p30_oos_ln)

    historical_validation = {
        "upgraded_pairs": int(upg_mask.sum()),
        "obs_upg_gain_k": round(obs_upg_gain_k, 2),
        "backcast_2025_fit": {
            "lognormal_mxl": _hist_metrics(W_hub[:, None] * (p0_gold - p22_gold)),
            "spline_ppml": _hist_metrics(W_hub[:, None] * (p0_spl - p22_spl)),
            "tanner_ppml": _hist_metrics(W_hub[:, None] * (p0_tan - p22_tan)),
            "power_pivot": _hist_metrics(dT_pow_piv),
            "exp_ppml": _hist_metrics(W_hub[:, None] * (p0_exp - p22_exp)),
            "unconstrained_loglog_fe": _hist_metrics(dT_loglog_back),
        },
        "oos_2022_to_2025": {
            "lognormal_mxl": _hist_metrics(W_hub[:, None] * (p25_oos_ln - p22_oos_ln)),
            "spline_ppml": _hist_metrics(W_hub[:, None] * (p25_oos_spl - p22_oos_spl)),
            "lognormal_mxl_2030_gain_k": round(oos_g, 2),
            "lognormal_mxl_2030_sub_k": round(oos_s, 2),
        },
        "pooled_2022_2025_lognormal_mxl": {
            "gain_k": round(pool_g, 2),
            "sub_k": round(pool_s, 2),
        },
    }

    # Structural-invariant diagnostic: Choice-set congestion orthogonality
    C_mj = np.sum(np.exp(-0.10 * tau)[:, None, :] * (1.0 - np.eye(J)[None, :, :]), axis=-1)
    cm = (tau < 18.0) & (T_obs > 5)
    def cong_stats(p0):
        y = np.log(T_obs[cm] / (W_hub[:, None] * p0)[cm])
        x = np.log(C_mj[cm])
        xc = x - x.mean()
        slope = float(np.dot(xc, y) / np.dot(xc, xc))
        resid = y - y.mean() - slope * xc
        se = float(np.sqrt(np.sum(resid**2) / (len(y) - 2) / np.dot(xc, xc)))
        return abs(slope), slope, slope / se

    fg_s, fg_signed, fg_t = cong_stats(p0_gold)
    fd_s, fd_signed, fd_t = cong_stats(p0_exp)
    fh_s, fh_signed, fh_t = cong_stats(p0_tan)
    fr_s, fr_signed, fr_t = cong_stats(p0_spl)

    # Per-outer-ward breakdown for golden workbook
    ward_breakdown = []
    for j in range(J):
        if outer_j[j]:
            b25 = float(T_obs[core_m, j].sum())
            f30 = float((W_hub[core_m] * p1_gold[core_m, j]).sum())
            f30_s = float((W_hub[core_m] * p1_spl_full[core_m, j]).sum())
            ward_breakdown.append({
                "ward_id": d["wards"][j][0],
                "ward_name": d["wards"][j][1],
                "base_core_2025": round(b25, 1),
                "proj_core_2030_mixed_logit": round(f30, 1),
                "gain_2030_mixed_logit": round(f30 - b25, 1),
                "proj_core_2030_spline_iia": round(f30_s, 1),
                "gain_2030_spline_iia": round(f30_s - b25, 1),
            })

    fam_g = [v[0] for v in variants.values()]
    fam_s = [v[1] for v in variants.values()]
    sp_g = max(fam_g) - min(fam_g)
    sp_s = max(fam_s) - min(fam_s)
    band_g = [min(min(fam_g) - sp_g / 3.0, gold_gain * 0.97), max(max(fam_g) + sp_g / 3.0, gold_gain * 1.03)]
    band_s = [min(min(fam_s) - sp_s / 3.0, gold_sub * 0.97), max(max(fam_s) + sp_s / 3.0, gold_sub * 1.03)]

    return {
        "golden_gain_k": gold_gain,
        "golden_sub_k": gold_sub,
        "band_gain_k": band_g,
        "band_sub_k": band_s,
        "spread_gain_k": sp_g,
        "spread_sub_k": sp_s,
        "variants": {k: {"gain_k": v[0], "sub_k": v[1]} for k, v in variants.items()},
        "routes": {
            "direct": {"gain_k": exp_gain, "sub_k": exp_sub},
            "hurried": {"gain_k": tan_gain, "sub_k": tan_sub},
            "rigorous": {"gain_k": spl_gain, "sub_k": spl_sub},
            "pow_pivot": {"gain_k": powp_gain, "sub_k": powp_sub},
            "tan_pivot": {"gain_k": tanp_gain, "sub_k": tanp_sub},
            "spl_pivot": {"gain_k": splp_gain, "sub_k": splp_sub},
            "ofs": {"gain_k": ofs_gain, "sub_k": ofs_sub},
            "over": {"gain_k": over_gain, "sub_k": over_sub},
            "generous": {"gain_k": gen_gain, "sub_k": gen_sub},
            "hedge": {"gain_k": 0.8 * tan_gain + 0.2 * gold_gain, "sub_k": 0.8 * tan_sub + 0.2 * gold_sub},
            "cutoff": {"gain_k": cut45_gain, "sub_k": cut45_sub},
            "cutoff_tau35": {"gain_k": cut35_gain, "sub_k": cut35_sub},
        },
        "diagnostics": {
            "nll_gold": nll_gold, "nll_spline": nll_spl, "nll_gain_over_spline": nll_spl - nll_gold,
            "spline_r2": spl_r2, "base_outer_k": base_outer, "base_sub_k": base_sub,
            "mu_b": mu_gold, "sig_b": sig_gold,
            "cong_slope_gold": fg_s, "cong_slope_gold_signed": fg_signed, "cong_t_gold": fg_t,
            "cong_slope_direct": fd_s, "cong_slope_direct_signed": fd_signed, "cong_t_direct": fd_t,
            "cong_slope_hurried": fh_s, "cong_slope_hurried_signed": fh_signed, "cong_t_hurried": fh_t,
            "cong_slope_rigorous": fr_s, "cong_slope_rigorous_signed": fr_signed, "cong_t_rigorous": fr_t,
        },
        "historical_validation": historical_validation,
        "ward_breakdown": ward_breakdown,
    }


def run_step2(d):
    N = d["N"]
    A, X, Z0, Z1, Z2 = d["A"], d["X"], d["Z0"], d["Z1"], d["Z2"]
    win, y_obs = d["win"], d["y_obs"]
    Zs = [Z0, Z1, Z2]
    A_pre, A_post, A_hub = d["A_pre"], d["A_post"], d["A_hub"]
    X_ref, Z2_ref = d["X_ref"], d["Z2_ref"]
    q_arr = np.array(d["sale_quarters"])

    def off_uplift_pct(b0, b0_q=0.0):
        return float(100.0 * (np.exp(b0 * (A_post - A_pre) + b0_q * (A_post**2 - A_pre**2)) - 1.0))

    def res_hub_eur(a2, b2, g2, z2, s2, b2_q=0.0):
        return float(np.exp(a2 + b2 * A_hub + b2_q * A_hub**2 + g2 * X_ref + z2 * Z2_ref + 0.5 * s2**2))

    # Exact Ascending-Auction Second-Order-Statistic MLE WITH ANALYTIC GRADIENT
    def fit_asc_mle(kind="normal", df=20.0, quad=False, mask=None, all_covs=False):
        sl = slice(None) if mask is None else mask
        Aa, Xa, Z0a, Z1a, Z2a, wa, ya = A[sl], X[sl], Z0[sl], Z1[sl], Z2[sl], win[sl], y_obs[sl]
        Zsa = [Z0a, Z1a, Z2a]
        n = len(ya)
        ii = np.arange(n)
        o1 = (wa + 1) % 3
        o2 = (wa + 2) % 3
        if all_covs:
            Xmat = [np.column_stack([np.ones(n), Aa, Xa, Z0a, Z1a, Z2a]) for _ in range(3)]
        elif quad:
            Xmat = [np.column_stack([np.ones(n), Aa, Aa**2, Xa, Zsa[k]]) for k in range(3)]
        else:
            Xmat = [np.column_stack([np.ones(n), Aa, Xa, Zsa[k]]) for k in range(3)]
        k_b = Xmat[0].shape[1]

        def nll_and_grad(theta):
            B = theta[:3 * k_b].reshape(3, k_b)
            ls = np.clip(theta[3 * k_b:], -3.0, 1.5)
            sigs = np.exp(ls)
            mus = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            z = (ya[:, None] - mus) / sigs[None, :]
            if kind == "normal":
                lpdf_u = -0.5 * np.log(2.0 * np.pi) - 0.5 * z**2
                lcdf = norm.logcdf(z)
                lsf = norm.logsf(z)
                d_lpdf = -z
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
            elif kind == "t":
                lpdf_u = tdist.logpdf(z, df=df)
                lcdf = tdist.logcdf(z, df=df)
                lsf = tdist.logsf(z, df=df)
                d_lpdf = -(df + 1.0) * z / (df + z**2)
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
            elif kind == "logistic":
                lpdf_u = -z - 2.0 * np.logaddexp(0.0, -z)
                lcdf = -np.logaddexp(0.0, -z)
                lsf = -np.logaddexp(0.0, z)
                d_lpdf = 1.0 - 2.0 * expit(z)
                d_lcdf = expit(-z)
                d_lsf = -expit(z)
            else:
                raise ValueError(kind)

            lpdf = lpdf_u - ls[None, :]
            t1 = lpdf[ii, o1] + lcdf[ii, o2]
            t2 = lpdf[ii, o2] + lcdf[ii, o1]
            lse = np.logaddexp(t1, t2)
            p1 = np.exp(t1 - lse)
            p2 = 1.0 - p1
            ll = np.sum(lsf[ii, wa] + lse)

            d_ll_dz = np.zeros_like(z)
            hit_prob = np.zeros_like(z)
            d_ll_dz[ii, wa] = d_lsf[ii, wa]
            d_ll_dz[ii, o1] = p1 * d_lpdf[ii, o1] + p2 * d_lcdf[ii, o1]
            d_ll_dz[ii, o2] = p2 * d_lpdf[ii, o2] + p1 * d_lcdf[ii, o2]
            hit_prob[ii, o1] = p1
            hit_prob[ii, o2] = p2

            gB = np.zeros_like(B)
            gls = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (d_ll_dz[:, k] / sigs[k])
                gls[k] = np.sum(d_ll_dz[:, k] * z[:, k] + hit_prob[:, k])
            return -float(ll), np.concatenate([gB.ravel(), gls])

        B0 = np.zeros((3, k_b))
        B0[:, 0] = [6.12, 6.34, 6.45]
        B0[:, 1] = [0.75, 0.12, 0.34]
        ls0 = np.log([0.44, 0.38, 0.44]) if kind != "logistic" else np.log([0.24, 0.21, 0.24])
        res = minimize(nll_and_grad, np.concatenate([B0.ravel(), ls0]), jac=True, method="BFGS")
        B = res.x[:3 * k_b].reshape(3, k_b)
        sigs = np.exp(np.clip(res.x[3 * k_b:], -3.0, 1.5))
        sd2 = sigs[2] * (np.sqrt(df / (df - 2.0)) if kind == "t" else (np.pi / np.sqrt(3.0) if kind == "logistic" else 1.0))
        if all_covs:
            up = off_uplift_pct(B[0, 1])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 5], sd2)
        elif quad:
            up = off_uplift_pct(B[0, 1], B[0, 2])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 3], B[2, 4], sd2, B[2, 2])
        else:
            up = off_uplift_pct(B[0, 1])
            rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 3], sd2)
        return B, sigs, up, rv, -float(res.fun)

    def fit_asc_corr(B_init, s_init):
        gx, gw = np.polynomial.hermite.hermgauss(8)
        gz, gp = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)
        Q = len(gz)
        idx = np.arange(N)
        o1 = (win + 1) % 3
        o2 = (win + 2) % 3
        Xmat = [np.column_stack([np.ones(N), A, X, Zs[k]]) for k in range(3)]

        def nll_and_grad(theta):
            B = theta[:12].reshape(3, 4)
            ls = np.clip(theta[12:15], -3.0, 1.5)
            sigs = np.exp(ls)
            lam = theta[15:18]
            mus_base = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            log_liks = np.empty((Q, N))
            d_ll_dz_q = np.empty((Q, N, 3))
            hit_q = np.empty((Q, N, 3))
            z_q = np.empty((Q, N, 3))
            for q in range(Q):
                z = (y_obs[:, None] - (mus_base + lam[None, :] * gz[q])) / sigs[None, :]
                z_q[q] = z
                lpdf_u = -0.5 * np.log(2.0 * np.pi) - 0.5 * z**2
                lcdf = norm.logcdf(z)
                lsf = norm.logsf(z)
                lpdf = lpdf_u - ls[None, :]
                t1 = lpdf[idx, o1] + lcdf[idx, o2]
                t2 = lpdf[idx, o2] + lcdf[idx, o1]
                lse_i = np.logaddexp(t1, t2)
                p1 = np.exp(t1 - lse_i)
                p2 = 1.0 - p1
                log_liks[q] = lsf[idx, win] + lse_i + np.log(gp[q])
                d_lcdf = np.exp(np.clip(lpdf_u - lcdf, -50.0, 50.0))
                d_lsf = -np.exp(np.clip(lpdf_u - lsf, -50.0, 50.0))
                dz = np.zeros_like(z)
                hp = np.zeros_like(z)
                dz[idx, win] = d_lsf[idx, win]
                dz[idx, o1] = p1 * (-z[idx, o1]) + p2 * d_lcdf[idx, o1]
                dz[idx, o2] = p2 * (-z[idx, o2]) + p1 * d_lcdf[idx, o2]
                hp[idx, o1] = p1
                hp[idx, o2] = p2
                d_ll_dz_q[q] = dz
                hit_q[q] = hp
            lse = logsumexp(log_liks, axis=0)
            wq = np.exp(log_liks - lse[None, :])
            E_dz = np.einsum("qn,qnk->nk", wq, d_ll_dz_q)
            E_dzz = np.einsum("qn,qnk,qnk->nk", wq, d_ll_dz_q, z_q)
            E_hit = np.einsum("qn,qnk->nk", wq, hit_q)
            E_dzg = np.einsum("qn,q,qnk->nk", wq, gz, d_ll_dz_q)
            gB = np.zeros((3, 4))
            gls = np.zeros(3)
            glam = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (E_dz[:, k] / sigs[k])
                gls[k] = np.sum(E_dzz[:, k] + E_hit[:, k])
                glam[k] = np.sum(E_dzg[:, k] / sigs[k])
            return -float(np.sum(lse)), np.concatenate([gB.ravel(), gls, glam])

        init = np.concatenate([B_init.ravel(), np.log(s_init), [0.02, 0.01, 0.02]])
        res = minimize(nll_and_grad, init, jac=True, method="BFGS", options={"maxiter": 200})
        B = res.x[:12].reshape(3, 4)
        sigs = np.exp(np.clip(res.x[12:15], -3.0, 1.5))
        lam = res.x[15:18]
        tot_s2 = float(np.sqrt(sigs[2]**2 + lam[2]**2))
        return off_uplift_pct(B[0, 1]), res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 3], tot_s2)

    B_gold, sigs_gold, gold_up, gold_res, ll_gold = fit_asc_mle(kind="normal")
    B_all_asc, _, up_all_asc, res_all_asc, _ = fit_asc_mle(kind="normal", all_covs=True)

    variants = {}
    variants["AscAuction_Normal_Own"] = (gold_up, gold_res)
    variants["AscAuction_Normal_AllCovs"] = (up_all_asc, res_all_asc)
    variants["AscAuction_Corr1Factor"] = fit_asc_corr(B_gold, sigs_gold)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=15.0); variants["AscAuction_StudentT15"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=25.0); variants["AscAuction_StudentT25"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=40.0); variants["AscAuction_StudentT40"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="t", df=60.0); variants["AscAuction_StudentT60"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="logistic"); variants["AscAuction_Logistic"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", quad=True); variants["AscAuction_QuadGuard"] = (u, r)
    lo_x, hi_x = np.quantile(X, [0.01, 0.99])
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(X >= lo_x) & (X <= hi_x)); variants["AscAuction_TrimX_1_99"] = (u, r)
    lo_a, hi_a = np.quantile(A, [0.01, 0.99])
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(A >= lo_a) & (A <= hi_a)); variants["AscAuction_TrimA_1_99"] = (u, r)
    early_m = np.array([q <= "2022Q4" for q in q_arr])
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=early_m); variants["AscAuction_EarlyHalf"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=~early_m); variants["AscAuction_LateHalf"] = (u, r)
    _, _, u, r, _ = fit_asc_mle(kind="normal", mask=(np.abs(A) <= 2.2)); variants["AscAuction_CoreSupport"] = (u, r)

    # Rivals: OLS, Quad OLS, Binary Heckman ML/2Step All & Own (R250), First-Price B_(1) MLE, Binary Survival Probit
    m0, m2 = (win == 0), (win == 2)
    X_all = np.column_stack([np.ones(N), A, X, Z0, Z1, Z2])
    X_o0 = np.column_stack([np.ones(N), A, X, Z0])
    X_o2 = np.column_stack([np.ones(N), A, X, Z2])

    c0_own = np.linalg.lstsq(X_o0[m0], y_obs[m0], rcond=None)[0]
    c2_own = np.linalg.lstsq(X_o2[m2], y_obs[m2], rcond=None)[0]
    s2_own = float(np.std(y_obs[m2] - X_o2[m2] @ c2_own))
    naive_up, naive_res = off_uplift_pct(c0_own[1]), res_hub_eur(*c2_own, s2_own)

    X_q = np.column_stack([np.ones(N), A, A**2, X, Z0, Z1, Z2])
    c0_q = np.linalg.lstsq(X_q[m0], y_obs[m0], rcond=None)[0]
    c2_q = np.linalg.lstsq(X_q[m2], y_obs[m2], rcond=None)[0]
    s2_q = float(np.std(y_obs[m2] - X_q[m2] @ c2_q))
    quad_up = off_uplift_pct(c0_q[1], c0_q[2])
    quad_res = res_hub_eur(c2_q[0], c2_q[1], c2_q[3], c2_q[6], s2_q, c2_q[2])

    # t-stats of cross-sector shifters Z1, Z2 inside observed Office OLS
    c0_all = np.linalg.lstsq(X_all[m0], y_obs[m0], rcond=None)[0]
    res0_all = y_obs[m0] - X_all[m0] @ c0_all
    s2_0all = float(np.sum(res0_all**2) / (m0.sum() - X_all.shape[1]))
    se_0all = np.sqrt(np.diag(s2_0all * np.linalg.inv(X_all[m0].T @ X_all[m0])))
    t_z1_off = float(c0_all[4] / se_0all[4])
    t_z2_off = float(c0_all[5] / se_0all[5])

    def fit_probit(sel, Xs):
        def nll_g(g):
            xb = np.clip(Xs @ g, -8.0, 8.0)
            lp, lq = norm.logcdf(xb), norm.logsf(xb)
            r1 = np.exp(norm.logpdf(xb) - lp)
            r0 = np.exp(norm.logpdf(xb) - lq)
            return -float(np.sum(sel * lp + (1 - sel) * lq)), -(Xs.T @ (sel * r1 - (1 - sel) * r0))
        return minimize(nll_g, np.zeros(Xs.shape[1]), jac=True, method="BFGS").x

    def fit_heck_ml(sel, Xo, Xs):
        ko, ks = Xo.shape[1], Xs.shape[1]
        g0 = fit_probit(sel, Xs)
        s1 = (sel == 1); s0 = ~s1
        b0 = np.linalg.lstsq(Xo[s1], y_obs[s1], rcond=None)[0]
        sd0 = float(np.std(y_obs[s1] - Xo[s1] @ b0))
        def nll(p):
            b, g = p[:ko], p[ko:ko + ks]
            sig = np.exp(np.clip(p[-2], -4.0, 2.0))
            rho = np.tanh(np.clip(p[-1], -3.5, 3.5))
            xg = np.clip(Xs @ g, -8.0, 8.0)
            r1 = (y_obs[s1] - Xo[s1] @ b) / sig
            arg = np.clip((xg[s1] + rho * r1) / np.sqrt(max(1.0 - rho * rho, 1e-10)), -8.0, 8.0)
            return -float(np.sum(norm.logsf(xg[s0])) + np.sum(-np.log(sig) + norm.logpdf(r1) + norm.logcdf(arg)))
        res = minimize(nll, np.concatenate([b0, g0, [np.log(sd0), 0.0]]), method="L-BFGS-B", options={"maxiter": 250})
        return res.x[:ko], float(np.exp(res.x[-2])), float(np.tanh(res.x[-1]))

    def fit_heck_2s(sel, Xo, Xs):
        g = fit_probit(sel, Xs)
        s1 = (sel == 1)
        xg = np.clip(Xs[s1] @ g, -8.0, 8.0)
        imr = np.exp(norm.logpdf(xg) - norm.logcdf(xg))
        Z = np.column_stack([Xo[s1], imr])
        c = np.linalg.lstsq(Z, y_obs[s1], rcond=None)[0]
        b, th = c[:-1], c[-1]
        sig = float(np.sqrt(max(np.mean((y_obs[s1] - Z @ c) ** 2 + (th ** 2) * imr * (imr + xg)), 1e-6)))
        return b, sig

    b0_hma, _, _ = fit_heck_ml(m0.astype(int), X_all, X_all)
    b2_hma, s2_hma, _ = fit_heck_ml(m2.astype(int), X_all, X_all)
    heck_mla_up = off_uplift_pct(b0_hma[1])
    heck_mla_res = res_hub_eur(b2_hma[0], b2_hma[1], b2_hma[2], b2_hma[5], s2_hma)

    b0_hmo, _, _ = fit_heck_ml(m0.astype(int), X_o0, X_all)
    b2_hmo, s2_hmo, _ = fit_heck_ml(m2.astype(int), X_o2, X_all)
    heck_mlo_up = off_uplift_pct(b0_hmo[1])
    heck_mlo_res = res_hub_eur(*b2_hmo, s2_hmo)

    b0_h2a, _ = fit_heck_2s(m0.astype(int), X_all, X_all)
    b2_h2a, s2_h2a = fit_heck_2s(m2.astype(int), X_all, X_all)
    heck_2sa_up = off_uplift_pct(b0_h2a[1])
    heck_2sa_res = res_hub_eur(b2_h2a[0], b2_h2a[1], b2_h2a[2], b2_h2a[5], s2_h2a)

    b0_h2o, _ = fit_heck_2s(m0.astype(int), X_o0, X_all)
    b2_h2o, s2_h2o = fit_heck_2s(m2.astype(int), X_o2, X_all)
    heck_2so_up = off_uplift_pct(b0_h2o[1])
    heck_2so_res = res_hub_eur(*b2_h2o, s2_h2o)

    # First-Price Upper-Envelope 3-Sector MLE (misreading B_(2) as B_(1))
    idx = np.arange(N)
    def fit_first_price_b1(all_covs=False):
        Xmat = [X_all for _ in range(3)] if all_covs else [np.column_stack([np.ones(N), A, X, Zs[k]]) for k in range(3)]
        kb = Xmat[0].shape[1]
        def nll_g(theta):
            B = theta[:3 * kb].reshape(3, kb)
            ls = np.clip(theta[3 * kb:], -3.0, 1.5)
            sigs = np.exp(ls)
            mus = np.column_stack([Xmat[k] @ B[k] for k in range(3)])
            z = (y_obs[:, None] - mus) / sigs[None, :]
            zw = z[idx, win]
            lcdf = norm.logcdf(z)
            ll = np.sum(-0.5 * np.log(2.0 * np.pi) - 0.5 * zw**2 - ls[win]) + np.sum(lcdf) - np.sum(lcdf[idx, win])
            imr = np.exp(np.clip(-0.5 * np.log(2.0 * np.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
            imr[idx, win] = -zw
            gB = np.zeros_like(B)
            gls = np.zeros(3)
            for k in range(3):
                gB[k] = Xmat[k].T @ (imr[:, k] / sigs[k])
                gls[k] = np.sum(imr[:, k] * z[:, k]) + np.sum(win == k)
            return -float(ll), np.concatenate([gB.ravel(), gls])
        B0 = np.zeros((3, kb))
        B0[:, 0] = [6.1, 6.3, 6.4]; B0[:, 1] = [0.5, 0.15, 0.25]
        res = minimize(nll_g, np.concatenate([B0.ravel(), np.log([0.4, 0.4, 0.4])]), jac=True, method="BFGS")
        B = res.x[:3 * kb].reshape(3, kb)
        sigs = np.exp(res.x[3 * kb:])
        rv = res_hub_eur(B[2, 0], B[2, 1], B[2, 2], B[2, 5] if all_covs else B[2, 3], sigs[2])
        return B, off_uplift_pct(B[0, 1]), rv, -float(res.fun)

    _, fp_up, fp_res, ll_fp = fit_first_price_b1(all_covs=False)
    B_fp_all, _, _, _ = fit_first_price_b1(all_covs=True)

    # One-Fact Shortcut: Binary Survival Probit P(win=k | y, X) ignoring runner-up endogeneity
    def fit_bin_surv(sec_k, Xm):
        sel = (win == sec_k).astype(float)
        kb = Xm.shape[1]
        def nll_g(theta):
            g = theta[:-1]; gy = np.exp(np.clip(theta[-1], -3.0, 3.0))
            u = np.clip(Xm @ g - gy * y_obs, -8.0, 8.0)
            lp, lq = norm.logcdf(u), norm.logsf(u)
            ll = np.sum(sel * lp + (1.0 - sel) * lq)
            d_u = sel * np.exp(norm.logpdf(u) - lp) - (1.0 - sel) * np.exp(norm.logpdf(u) - lq)
            return -float(ll), np.concatenate([-(Xm.T @ d_u), [np.sum(d_u * y_obs) * gy]])
        res = minimize(nll_g, np.concatenate([np.zeros(kb), [0.5]]), jac=True, method="BFGS")
        gy = float(np.exp(res.x[-1])); s = 1.0 / gy; b = res.x[:-1] * s
        return b, s

    b0_bs, _ = fit_bin_surv(0, X_o0)
    b2_bs, s2_bs = fit_bin_surv(2, X_o2)
    ofs_up, ofs_res = off_uplift_pct(b0_bs[1]), res_hub_eur(*b2_bs, s2_bs)

    over_up = off_uplift_pct(B_gold[0, 1] + 0.16)
    over_res = res_hub_eur(B_gold[2, 0] - 0.16, B_gold[2, 1] - 0.10, B_gold[2, 2], B_gold[2, 3], sigs_gold[2])
    gen_up = off_uplift_pct(B_gold[0, 1] + 0.14)
    gen_res = res_hub_eur(B_gold[2, 0] - 0.13, B_gold[2, 1] - 0.08, B_gold[2, 2], B_gold[2, 3], sigs_gold[2])

    # Cross-sector exclusion-shifter leakage into Office valuation
    falsif_gold = float(0.5 * (abs(B_all_asc[0, 4]) + abs(B_all_asc[0, 5])))
    falsif_direct = float(0.5 * (abs(c0_all[4]) + abs(c0_all[5])))
    falsif_hurried = float(0.5 * (abs(b0_hma[4]) + abs(b0_hma[5])))
    falsif_rigorous = float(0.5 * (abs(B_fp_all[0, 4]) + abs(B_fp_all[0, 5])))

    fam_u = [v[0] for v in variants.values()]
    fam_r = [v[1] for v in variants.values()]
    sp_u = max(fam_u) - min(fam_u)
    sp_r = max(fam_r) - min(fam_r)
    band_u = [min(min(fam_u) - sp_u / 3.0, gold_up * 0.97), max(max(fam_u) + sp_u / 3.0, gold_up * 1.03)]
    band_r = [min(min(fam_r) - sp_r / 3.0, gold_res * 0.97), max(max(fam_r) + sp_r / 3.0, gold_res * 1.03)]

    return {
        "golden_up_pct": gold_up,
        "golden_res_eur": gold_res,
        "band_up_pct": band_u,
        "band_res_eur": band_r,
        "spread_up_pct": sp_u,
        "spread_res_eur": sp_r,
        "variants": {k: {"up_pct": v[0], "res_eur": v[1]} for k, v in variants.items()},
        "routes": {
            "direct": {"up_pct": naive_up, "res_eur": naive_res},
            "hurried": {"up_pct": heck_mla_up, "res_eur": heck_mla_res},
            "rigorous": {"up_pct": fp_up, "res_eur": fp_res},
            "ofs": {"up_pct": ofs_up, "res_eur": ofs_res},
            "over": {"up_pct": over_up, "res_eur": over_res},
            "generous": {"up_pct": gen_up, "res_eur": gen_res},
            "hedge": {"up_pct": 0.8 * heck_mla_up + 0.2 * gold_up, "res_eur": 0.8 * heck_mla_res + 0.2 * gold_res},
            "cutoff": {"up_pct": heck_2so_up, "res_eur": heck_2so_res},
            "cutoff_heck_ml_own": {"up_pct": heck_mlo_up, "res_eur": heck_mlo_res},
            "cutoff_heck_2s_all": {"up_pct": heck_2sa_up, "res_eur": heck_2sa_res},
            "cutoff_quad_ols": {"up_pct": quad_up, "res_eur": quad_res},
        },
        "params": {
            "office": {"a": float(B_gold[0, 0]), "b": float(B_gold[0, 1]), "g": float(B_gold[0, 2]), "z": float(B_gold[0, 3]), "sig": float(sigs_gold[0])},
            "logistics": {"a": float(B_gold[1, 0]), "b": float(B_gold[1, 1]), "g": float(B_gold[1, 2]), "z": float(B_gold[1, 3]), "sig": float(sigs_gold[1])},
            "residential": {"a": float(B_gold[2, 0]), "b": float(B_gold[2, 1]), "g": float(B_gold[2, 2]), "z": float(B_gold[2, 3]), "sig": float(sigs_gold[2])},
        },
        "diagnostics": {
            "n_total": N, "n_are_rows": int(d["are_mask"].sum()),
            "n_office": int(m0.sum()), "n_logistics": int((win == 1).sum()), "n_residential": int(m2.sum()),
            "ll_asc": round(ll_gold, 1), "ll_fp": round(ll_fp, 1),
            "delta_ll_asc_vs_fp": round(ll_gold - ll_fp, 1),
            "lr_asc_vs_fp": round(2.0 * (ll_gold - ll_fp), 1),
            "falsif_gold": falsif_gold, "falsif_direct": falsif_direct,
            "falsif_hurried": falsif_hurried, "falsif_rigorous": falsif_rigorous,
            "t_z1_office_ols": t_z1_off, "t_z2_office_ols": t_z2_off,
        },
    }


def run_step3(d):
    K, n_z, n_q = d["K"], d["n_zones"], d["n_q"]
    N_obs = n_z * n_q
    A_nat, v_nat, LQ, w_prog = d["A_nat"], d["v_nat"], d["LQ"], d["w_prog"]
    Y_panel, macro_q = d["Y_panel"], d["macro_q"]
    e_share = d["e_share"]

    def metrics_from_r(r_vec):
        L = np.linalg.inv(np.eye(K) - np.diag(r_vec) @ A_nat)
        gva_m = float(v_nat @ (L @ w_prog)) / float(v_nat @ w_prog)
        prog_ret = float(100.0 * (w_prog @ r_vec))
        return gva_m, prog_ret

    def demean_2way(Yp):
        return Yp - Yp.mean(axis=0, keepdims=True) - Yp.mean(axis=1, keepdims=True) + Yp.mean(axis=(0, 1), keepdims=True)

    def strip_macro_ols(Yp):
        Yd = Yp - Yp.mean(axis=1, keepdims=True)
        mc = macro_q - macro_q.mean()
        out = np.empty_like(Yd)
        for k in range(K):
            b = np.sum(Yd[:, :, k] * mc[None, :]) / (n_z * np.dot(mc, mc))
            out[:, :, k] = Yd[:, :, k] - b * mc[None, :]
        return out

    X_2w = demean_2way(Y_panel).reshape(N_obs, K)
    S_2w = (X_2w.T @ X_2w) / N_obs

    def fit_leontief_mle(S_mat, n_eff=N_obs):
        def nll(r_vec):
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            sign, ld = np.linalg.slogdet(M_mat)
            if sign <= 0:
                return 1e12
            C = M_mat @ S_mat @ M_mat.T
            dh = np.diag(C)
            if np.any(dh <= 1e-12):
                return 1e12
            return 0.5 * n_eff * (np.sum(np.log(dh)) - 2.0 * ld)
        return minimize(
            nll, np.full(K, 0.45), bounds=[(0.02, 1.0)] * K,
            method="L-BFGS-B", options={"ftol": 1e-13, "gtol": 1e-9},
        ).x

    def fit_leontief_decorr(S_mat, weighted=False):
        iu = np.triu_indices(K, 1)
        def obj(r_vec):
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            C = M_mat @ S_mat @ M_mat.T
            if weighted:
                sd = np.sqrt(np.clip(np.diag(C), 1e-12, None))
                R = C / np.outer(sd, sd)
                return float(np.sum(R[iu]**2))
            return float(np.sum(C[iu]**2))
        return minimize(obj, np.full(K, 0.45), bounds=[(0.02, 1.0)] * K, method="L-BFGS-B").x

    r_gold = fit_leontief_mle(S_2w)
    gold_gm, gold_pr = metrics_from_r(r_gold)

    def fit_leontief_qml_t(X_mat, df=15.0):
        n_eff = X_mat.shape[0]
        def nll(theta):
            r_vec = theta[:K]
            log_d = np.clip(theta[K:], -4.0, 6.0)
            d_vec = np.exp(log_d)
            M_mat = np.eye(K) - np.diag(r_vec) @ A_nat
            sign, ld = np.linalg.slogdet(M_mat)
            if sign <= 0:
                return 1e12
            F_hat = X_mat @ M_mat.T
            q_term = np.sum((F_hat**2) / d_vec[None, :], axis=1)
            ll = n_eff * ld - 0.5 * n_eff * np.sum(log_d) - 0.5 * (df + K) * np.sum(np.log1p(q_term / df))
            return -float(ll)
        d0 = np.diag((np.eye(K) - np.diag(r_gold) @ A_nat) @ S_2w @ (np.eye(K) - np.diag(r_gold) @ A_nat).T)
        res = minimize(nll, np.concatenate([r_gold, np.log(d0)]),
                       bounds=[(0.02, 1.0)] * K + [(-4.0, 6.0)] * K, method="L-BFGS-B")
        return res.x[:K]

    variants = {}
    def add_v(name, rv):
        gm, pr = metrics_from_r(rv)
        variants[name] = {"gva_mult": gm, "retention_pct": pr}

    add_v("Leontief_MLE_2Way", r_gold)
    add_v("Decorr_GMM_Corr", fit_leontief_decorr(S_2w, weighted=True))
    add_v("MinDist_Frobenius", fit_leontief_decorr(S_2w, weighted=False))
    add_v("Leontief_QML_t15", fit_leontief_qml_t(X_2w, df=15.0))
    add_v("Leontief_QML_t30", fit_leontief_qml_t(X_2w, df=30.0))

    X_mac = strip_macro_ols(Y_panel).reshape(N_obs, K)
    add_v("Leontief_MLE_MacroReg", fit_leontief_mle((X_mac.T @ X_mac) / N_obs))
    Y_fd = np.diff(Y_panel, axis=1)
    X_fd = (Y_fd - Y_fd.mean(axis=0, keepdims=True)).reshape(n_z * (n_q - 1), K)
    add_v("Leontief_MLE_FirstDiff", fit_leontief_mle((X_fd.T @ X_fd) / X_fd.shape[0]))
    add_v("Decorr_GMM_FirstDiff", fit_leontief_decorr((X_fd.T @ X_fd) / X_fd.shape[0], weighted=True))

    X_e = demean_2way(Y_panel[:, :25, :]).reshape(n_z * 25, K)
    X_l = demean_2way(Y_panel[:, 25:, :]).reshape(n_z * 25, K)
    add_v("Leontief_MLE_Early", fit_leontief_mle((X_e.T @ X_e) / X_e.shape[0]))
    add_v("Leontief_MLE_Late", fit_leontief_mle((X_l.T @ X_l) / X_l.shape[0]))

    X_ev = demean_2way(Y_panel[0::2, :, :]).reshape((n_z // 2) * n_q, K)
    X_od = demean_2way(Y_panel[1::2, :, :]).reshape((n_z // 2) * n_q, K)
    add_v("Leontief_MLE_EvenZones", fit_leontief_mle((X_ev.T @ X_ev) / X_ev.shape[0]))
    add_v("Leontief_MLE_OddZones", fit_leontief_mle((X_od.T @ X_od) / X_od.shape[0]))

    lo_x, hi_x = np.quantile(X_2w, [0.01, 0.99], axis=0)
    X_win = np.clip(X_2w, lo_x, hi_x)
    add_v("Leontief_MLE_Wins1", fit_leontief_mle((X_win.T @ X_win) / N_obs))
    S_shr = 0.98 * S_2w + 0.02 * np.diag(np.diag(S_2w))
    add_v("Leontief_MLE_Shrink02", fit_leontief_mle(S_shr))

    # Rivals: SLQ, FLQ (delta=0.30), LOO-Mean OLS (R251), RowNorm A_off OLS, Eq-Aoff OLS, QtrOnly FIML, Uniform FIML
    r_slq = np.minimum(1.0, LQ)
    r_flq30 = np.minimum(1.0, LQ * ((np.log2(1.0 + e_share)) ** 0.30))

    A_off = A_nat.copy(); np.fill_diagonal(A_off, 0.0)
    r_loo_ols = np.zeros(K)
    r_rn_ols = np.zeros(K)
    r_eq_ols = np.zeros(K)
    for k in range(K):
        w_loo = np.ones(K) / (K - 1.0); w_loo[k] = 0.0
        r_loo_ols[k] = np.clip((S_2w[k] @ w_loo) / (w_loo @ S_2w @ w_loo), 0.0, 1.0)
        w_rn = A_off[k] / A_off[k].sum()
        r_rn_ols[k] = np.clip((S_2w[k] @ w_rn) / (w_rn @ S_2w @ w_rn), 0.0, 1.0)
        w_eq = A_off[k]
        r_eq_ols[k] = np.clip((S_2w[k] @ w_eq) / (w_eq @ S_2w @ w_eq), 0.0, 1.0)

    X_qonly = (Y_panel - Y_panel.mean(axis=0, keepdims=True)).reshape(N_obs, K)
    r_qonly = fit_leontief_mle((X_qonly.T @ X_qonly) / N_obs)

    def nll_unif(x):
        rv = np.full(K, x[0])
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        sign, ld = np.linalg.slogdet(M_mat)
        if sign <= 0:
            return 1e12
        C = M_mat @ S_2w @ M_mat.T
        return 0.5 * N_obs * (np.sum(np.log(np.diag(C))) - 2.0 * ld)
    r_unif = np.full(K, minimize(nll_unif, [0.45], bounds=[(0.02, 1.0)], method="L-BFGS-B").x[0])
    r_over = r_gold * 0.35
    r_gen = r_gold * 0.42

    def rms_off_corr(rv):
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        C = M_mat @ S_2w @ M_mat.T
        sd = np.sqrt(np.clip(np.diag(C), 1e-12, None))
        R = C / np.outer(sd, sd)
        return float(np.sqrt(np.mean(R[np.triu_indices(K, 1)]**2)))

    def leontief_nll_val(rv):
        M_mat = np.eye(K) - np.diag(rv) @ A_nat
        _, ld = np.linalg.slogdet(M_mat)
        C = M_mat @ S_2w @ M_mat.T
        return float(0.5 * N_obs * (np.sum(np.log(np.diag(C))) - 2.0 * ld))

    nll_s3_gold = leontief_nll_val(r_gold)
    rms_g = rms_off_corr(r_gold)
    rms_d = rms_off_corr(r_slq)
    rms_h = rms_off_corr(r_loo_ols)
    rms_r = rms_off_corr(r_rn_ols)
    rms_f = rms_off_corr(r_flq30)

    slq_gm, slq_pr = metrics_from_r(r_slq)
    flq30_gm, flq30_pr = metrics_from_r(r_flq30)
    loo_gm, loo_pr = metrics_from_r(r_loo_ols)
    rn_gm, rn_pr = metrics_from_r(r_rn_ols)
    eq_gm, eq_pr = metrics_from_r(r_eq_ols)
    qonly_gm, qonly_pr = metrics_from_r(r_qonly)
    unif_gm, unif_pr = metrics_from_r(r_unif)
    over_gm, over_pr = metrics_from_r(r_over)
    gen_gm, gen_pr = metrics_from_r(r_gen)

    fam_gm = [v["gva_mult"] for v in variants.values()]
    fam_pr = [v["retention_pct"] for v in variants.values()]
    sp_gm = max(fam_gm) - min(fam_gm)
    sp_pr = max(fam_pr) - min(fam_pr)
    band_gm = [min(min(fam_gm) - sp_gm / 3.0, gold_gm * 0.97), max(max(fam_gm) + sp_gm / 3.0, gold_gm * 1.03)]
    band_pr = [min(min(fam_pr) - sp_pr / 3.0, gold_pr * 0.97), max(max(fam_pr) + sp_pr / 3.0, gold_pr * 1.03)]

    direct_gva_eur_m = float(d["capex_tot"] * (v_nat @ w_prog))
    total_gva_eur_m = direct_gva_eur_m * gold_gm

    return {
        "golden_gva_mult": gold_gm,
        "golden_ret_pct": gold_pr,
        "band_gva_mult": band_gm,
        "band_ret_pct": band_pr,
        "spread_gva_mult": sp_gm,
        "spread_ret_pct": sp_pr,
        "r_gold": [float(x) for x in r_gold],
        "r_slq": [float(x) for x in r_slq],
        "r_flq30": [float(x) for x in r_flq30],
        "r_loo_ols": [float(x) for x in r_loo_ols],
        "r_rn_ols": [float(x) for x in r_rn_ols],
        "r_eq_ols": [float(x) for x in r_eq_ols],
        "r_unif_scalar": float(r_unif[0]),
        "direct_gva_eur_m": direct_gva_eur_m,
        "total_gva_eur_m": total_gva_eur_m,
        "variants": variants,
        "routes": {
            "direct": {"gva_mult": slq_gm, "retention_pct": slq_pr},
            "hurried": {"gva_mult": loo_gm, "retention_pct": loo_pr},
            "rigorous": {"gva_mult": rn_gm, "retention_pct": rn_pr},
            "ofs": {"gva_mult": unif_gm, "retention_pct": unif_pr},
            "over": {"gva_mult": over_gm, "retention_pct": over_pr},
            "generous": {"gva_mult": gen_gm, "retention_pct": gen_pr},
            "hedge": {"gva_mult": 0.8 * loo_gm + 0.2 * gold_gm, "retention_pct": 0.8 * loo_pr + 0.2 * gold_pr},
            "cutoff": {"gva_mult": flq30_gm, "retention_pct": flq30_pr},
            "cutoff_eq_ols": {"gva_mult": eq_gm, "retention_pct": eq_pr},
            "cutoff_qtr_fiml": {"gva_mult": qonly_gm, "retention_pct": qonly_pr},
        },
        "diagnostics": {
            "n_raw_panel": d["n_raw_panel"], "n_prov": d["n_prov"], "n_def": d["n_def"],
            "rms_gold": rms_g,
            "rms_direct": rms_d,
            "rms_hurried": rms_h,
            "rms_rigorous": rms_r,
            "rms_flq30": rms_f,
            "rms_ratio_rigorous": round(rms_r / rms_g, 1),
            "rms_ratio_hurried": round(rms_h / rms_g, 1),
            "rms_ratio_flq30": round(rms_f / rms_g, 1),
            "dll_rigorous": round(leontief_nll_val(r_rn_ols) - nll_s3_gold, 1),
            "dll_hurried": round(leontief_nll_val(r_loo_ols) - nll_s3_gold, 1),
            "dll_flq30": round(leontief_nll_val(r_flq30) - nll_s3_gold, 1),
        },
    }


def build_phasing_trajectory(pack, s1_res, s2_res, s3_res):
    """Build the 2027-2032 Deltalijn Plan P2-Standard annual phasing trajectory (ungraded Combine schedule)."""
    zoning = pack["s2"]["zoning"]
    eng = pack["s3"]["eng_sched"]
    opt = eng["corridor_mode_options"]["Band_1_Core_Rail_Plus_Express_BRT"]
    fin = eng["national_cofinancing_schedules"]["Band_1_Standard_6Yr_2027_2032"]
    nat_share = fin["national_grant_share_pct"] / 100.0
    v_w = float(pack["s3"]["v_nat"] @ pack["s3"]["w_prog"])

    ridership_ramp = {"2027": 0.00, "2028": 0.00, "2029": 0.45, "2030": 1.00, "2031": 1.00, "2032": 1.00}
    lvc_ramp = {"2027": 0.05, "2028": 0.12, "2029": 0.20, "2030": 0.25, "2031": 0.22, "2032": 0.16}
    p_off = s2_res["params"]["office"]
    v_off_pre = float(np.exp(p_off["a"] + p_off["b"] * pack["s2"]["A_pre"] + 0.5 * p_off["sig"]**2))
    v_off_uplift_eur_sqm = v_off_pre * (s2_res["golden_up_pct"] / 100.0)
    tot_lvc_eur_m = (
        zoning["statutory_lvc_parameters"]["upzoned_office_land_hectares"] * 10000.0
        * v_off_uplift_eur_sqm * (zoning["statutory_lvc_parameters"]["municipal_capture_rate_pct"] / 100.0)
        / 1e6
    )

    rows = []
    for yr in ("2027", "2028", "2029", "2030", "2031", "2032"):
        capex = float(opt["annual_spend_eur_m"][yr])
        nat_grant = capex * nat_share
        reg_share = capex - nat_grant
        dir_gva = capex * v_w
        tot_gva = dir_gva * s3_res["golden_gva_mult"]
        lvc_yr = tot_lvc_eur_m * lvc_ramp[yr]
        rows.append({
            "year": int(yr),
            "plan_code": "Plan P2-Standard",
            "direct_capex_eur_m": round(capex, 2),
            "national_cofinancing_eur_m": round(nat_grant, 2),
            "regional_municipal_share_eur_m": round(reg_share, 2),
            "direct_gva_eur_m": round(dir_gva, 2),
            "total_type1_regional_gva_eur_m": round(tot_gva, 2),
            "indicative_office_lvc_eur_m": round(lvc_yr, 2),
            "projected_outer_branch_gain_k_day": round(s1_res["golden_gain_k"] * ridership_ramp[yr], 2),
            "projected_suburban_relief_k_day": round(s1_res["golden_sub_k"] * ridership_ramp[yr], 2),
        })
    return rows, round(tot_lvc_eur_m, 2), round(v_off_pre, 2)


def run_all(target_dir=TARGET_DIR, write_outputs=True):
    pack = load_pack(target_dir)
    s1 = run_step1(pack["s1"])
    s2 = run_step2(pack["s2"])
    s3 = run_step3(pack["s3"])

    plan_code, prof = plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"])
    assert plan_code == "Plan P2-Standard" and prof == (1, 1, 1), f"Unexpected call: {plan_code} {prof}"

    traj_rows, tot_lvc_m, v_off_pre = build_phasing_trajectory(pack, s1, s2, s3)

    comp_gold = s1["diagnostics"]["cong_slope_gold"] + s2["diagnostics"]["falsif_gold"] + s3["diagnostics"]["rms_gold"]
    comp_dir = s1["diagnostics"]["cong_slope_direct"] + s2["diagnostics"]["falsif_direct"] + s3["diagnostics"]["rms_direct"]
    comp_hur = s1["diagnostics"]["cong_slope_hurried"] + s2["diagnostics"]["falsif_hurried"] + s3["diagnostics"]["rms_hurried"]
    comp_rig = s1["diagnostics"]["cong_slope_rigorous"] + s2["diagnostics"]["falsif_rigorous"] + s3["diagnostics"]["rms_rigorous"]

    def route_call(rk):
        return plan_code_from_metrics(
            s1["routes"][rk]["gain_k"],
            s2["routes"][rk]["up_pct"],
            s3["routes"][rk]["gva_mult"],
        )

    calls = {rk: {"plan": route_call(rk)[0], "profile": list(route_call(rk)[1])}
             for rk in ("direct", "hurried", "rigorous", "generous", "hedge", "cutoff")}

    drop_s1_plan, drop_s1_prof = plan_code_from_metrics(s1["routes"]["hurried"]["gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"])
    drop_s2_plan, drop_s2_prof = plan_code_from_metrics(s1["golden_gain_k"], s2["routes"]["hurried"]["up_pct"], s3["golden_gva_mult"])
    drop_s3_plan, drop_s3_prof = plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"], s3["routes"]["hurried"]["gva_mult"])

    fix_s1_plan, _ = plan_code_from_metrics(s1["golden_gain_k"], s2["routes"]["hurried"]["up_pct"], s3["routes"]["hurried"]["gva_mult"])
    fix_s2_plan, _ = plan_code_from_metrics(s1["routes"]["hurried"]["gain_k"], s2["golden_up_pct"], s3["routes"]["hurried"]["gva_mult"])
    fix_s3_plan, _ = plan_code_from_metrics(s1["routes"]["hurried"]["gain_k"], s2["routes"]["hurried"]["up_pct"], s3["golden_gva_mult"])

    figures = {
        "task": "ag_task4",
        "architecture": "v4",
        "as_of": "2025-12-31",
        "recommendation": plan_code,
        "recommendation_profile": list(prof),
        "recommendation_components": {
            "mode_phasing": BAND_LABELS_M1[prof[0]],
            "tod_zoning_lvc": BAND_LABELS_M2[prof[1]],
            "national_cofinancing": BAND_LABELS_M3[prof[2]],
        },
        "F1a_outer_gain_k": round(s1["golden_gain_k"], 2),
        "F1a_band": [round(s1["band_gain_k"][0], 2), round(s1["band_gain_k"][1], 2)],
        "F1b_suburban_relief_k": round(s1["golden_sub_k"], 2),
        "F1b_band": [round(s1["band_sub_k"][0], 2), round(s1["band_sub_k"][1], 2)],
        "F2a_office_uplift_pct": round(s2["golden_up_pct"], 1),
        "F2a_band": [round(s2["band_up_pct"][0], 1), round(s2["band_up_pct"][1], 1)],
        "F2b_res_tod_hub_eur": round(s2["golden_res_eur"], 0),
        "F2b_res_tod_hub_eur_1d": round(s2["golden_res_eur"], 1),
        "F2b_band": [round(s2["band_res_eur"][0], 0), round(s2["band_res_eur"][1], 0)],
        "F3a_regional_gva_mult": round(s3["golden_gva_mult"], 3),
        "F3a_band": [round(s3["band_gva_mult"][0], 3), round(s3["band_gva_mult"][1], 3)],
        "F3b_prog_retention_pct": round(s3["golden_ret_pct"], 2),
        "F3b_band": [round(s3["band_ret_pct"][0], 2), round(s3["band_ret_pct"][1], 2)],
        "R1_panel_definitive_rows": int(pack["s3"]["n_def"]),
        "R5_composite_invariant": round(comp_gold, 4),
        "assembly_counts": {
            "od_pairs": int(pack["s1"]["M"] * pack["s1"]["J"]),
            "hubs": int(pack["s1"]["M"]),
            "core_hubs": int(pack["s1"]["is_core_hub"].sum()),
            "wards": int(pack["s1"]["J"]),
            "suburban_wards": int(pack["s1"]["is_suburban_ward"].sum()),
            "outer_wards": int(pack["s1"]["is_outer_ward"].sum()),
            "total_daily_commuters_2025": int(pack["s1"]["W_hub"].sum()),
            "parcel_sales": int(pack["s2"]["N"]),
            "legacy_are_rows": int(pack["s2"]["are_mask"].sum()),
            "panel_raw_rows": int(pack["s3"]["n_raw_panel"]),
            "panel_provisional_rows": int(pack["s3"]["n_prov"]),
            "panel_definitive_rows": int(pack["s3"]["n_def"]),
        },
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "structural_invariants": {
            "composite_golden": round(comp_gold, 4),
            "composite_direct": round(comp_dir, 4),
            "composite_hurried": round(comp_hur, 4),
            "composite_rigorous": round(comp_rig, 4),
            "ratio_rigorous_vs_golden": round(comp_rig / comp_gold, 1),
            "ratio_hurried_vs_golden": round(comp_hur / comp_gold, 1),
            "ratio_direct_vs_golden": round(comp_dir / comp_gold, 1),
        },
        "rival_calls": calls,
        "single_drops": {
            "S1": {"plan": drop_s1_plan, "profile": list(drop_s1_prof)},
            "S2": {"plan": drop_s2_plan, "profile": list(drop_s2_prof)},
            "S3": {"plan": drop_s3_plan, "profile": list(drop_s3_prof)},
        },
        "single_fixes": {"S1": fix_s1_plan, "S2": fix_s2_plan, "S3": fix_s3_plan},
        "phasing_trajectory_2027_2032": traj_rows,
        "combine_totals": {
            "total_capex_eur_m": round(sum(r["direct_capex_eur_m"] for r in traj_rows), 2),
            "total_national_cofinancing_eur_m": round(sum(r["national_cofinancing_eur_m"] for r in traj_rows), 2),
            "total_regional_share_eur_m": round(sum(r["regional_municipal_share_eur_m"] for r in traj_rows), 2),
            "total_direct_gva_eur_m": round(s3["direct_gva_eur_m"], 2),
            "total_type1_regional_gva_eur_m": round(s3["total_gva_eur_m"], 2),
            "indicative_office_lvc_eur_m": tot_lvc_m,
            "pre_rail_office_eur_sqm": v_off_pre,
        },
        "thresholds": {
            "M1_lo": THRESH_M1[0], "M1_hi": THRESH_M1[1],
            "M2_lo": THRESH_M2[0], "M2_hi": THRESH_M2[1],
            "M3_lo": THRESH_M3[0], "M3_hi": THRESH_M3[1],
        },
        "evaluation_constants": {
            "A_pre": pack["s2"]["A_pre"],
            "A_post": pack["s2"]["A_post"],
            "A_hub": pack["s2"]["A_hub"],
            "X_ref": pack["s2"]["X_ref"],
            "Z2_ref": pack["s2"]["Z2_ref"],
            "are_to_sqm": 100,
            "national_grant_pct": 55,
            "n_quarters": int(pack["s3"]["n_q"]),
            "flq_delta": 0.30,
        },
        "rpc_bounds_pct": {
            "tradable_min_pct": round(100.0 * min(s3["r_gold"][:4]), 1),
            "tradable_max_pct": round(100.0 * max(s3["r_gold"][:4]), 1),
            "local_min_pct": round(100.0 * min(s3["r_gold"][4:]), 1),
            "local_max_pct": round(100.0 * max(s3["r_gold"][4:]), 1),
        },
        "threshold_margins": {
            "M1_below_upper": round(THRESH_M1[1] - s1["golden_gain_k"], 2),
            "M1_above_lower": round(s1["golden_gain_k"] - THRESH_M1[0], 2),
            "M2_above_lower": round(s2["golden_up_pct"] - THRESH_M2[0], 1),
            "M2_below_upper": round(THRESH_M2[1] - s2["golden_up_pct"], 1),
            "M3_below_upper": round(THRESH_M3[1] - s3["golden_gva_mult"], 3),
            "M3_above_lower": round(s3["golden_gva_mult"] - THRESH_M3[0], 3),
        },
        "seeds": {"S1": 4041, "S2": 4042, "S3": 4043},
    }

    golden_family_forcing = []
    v1_list = list(s1["variants"].items())
    v2_list = list(s2["variants"].items())
    v3_list = list(s3["variants"].items())
    for i in range(14):
        n1, d1 = v1_list[i]
        n2, d2 = v2_list[i]
        n3, d3 = v3_list[i]
        pc, _ = plan_code_from_metrics(d1["gain_k"], d2["up_pct"], d3["gva_mult"])
        golden_family_forcing.append({"name": f"{n1} + {n2} + {n3}", "answer": pc})

    perturbations = [
        {"input": f"Step 1 outer gain -1x family spread (-{s1['spread_gain_k']:.2f}k)",
         "answer": plan_code_from_metrics(s1["golden_gain_k"] - s1["spread_gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"])[0]},
        {"input": f"Step 1 outer gain +1x family spread (+{s1['spread_gain_k']:.2f}k)",
         "answer": plan_code_from_metrics(s1["golden_gain_k"] + s1["spread_gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"])[0]},
        {"input": f"Step 2 Office uplift -1x family spread (-{s2['spread_up_pct']:.2f} pp)",
         "answer": plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"] - s2["spread_up_pct"], s3["golden_gva_mult"])[0]},
        {"input": f"Step 2 Office uplift +1x family spread (+{s2['spread_up_pct']:.2f} pp)",
         "answer": plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"] + s2["spread_up_pct"], s3["golden_gva_mult"])[0]},
        {"input": f"Step 3 GVA multiplier -1x family spread (-{s3['spread_gva_mult']:.4f})",
         "answer": plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"] - s3["spread_gva_mult"])[0]},
        {"input": f"Step 3 GVA multiplier +1x family spread (+{s3['spread_gva_mult']:.4f})",
         "answer": plan_code_from_metrics(s1["golden_gain_k"], s2["golden_up_pct"], s3["golden_gva_mult"] + s3["spread_gva_mult"])[0]},
    ]

    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "2030 Outer Polder Branch commuting redistribution and Suburban Ring relief", "hard": True, "share": 25.0},
            "R2": {"title": "Dedicated station-precinct TOD land-value recovery from open ascending auctions", "hard": True, "share": 25.0},
            "R3": {"title": "Metropolitan input-output cross-hauling and regional GVA multiplier", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Reconciled multi-format urban archives",
                "graded_as": "Step-by-Step",
                "figure": "R1_panel_definitive_rows",
                "depends": [],
                "golden": figures["R1_panel_definitive_rows"],
                "band": [19200, 19200],
                "passes": {
                    "quick": {"value": figures["assembly_counts"]["panel_raw_rows"], "grade": "partly", "why": "Reads SQLite cleanly but leaves provisional CBS rows and pre-2021 are records raw"},
                    "careful": figures["R1_panel_definitive_rows"],
                    "thorough": figures["R1_panel_definitive_rows"],
                },
            },
            {
                "id": "R2",
                "name": "2030 Outer Polder Branch commuting gain and Suburban Ring relief",
                "graded_as": "Ask 1 (Step 1)",
                "step": "R1",
                "figure": "F1a_outer_gain_k",
                "depends": ["R1"],
                "independent": "deltalijn_mobility_network.sqlite",
                "golden": figures["F1a_outer_gain_k"],
                "band": figures["F1a_band"],
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": round(s1["routes"]["direct"]["gain_k"], 2),
                    "careful": round(s1["routes"]["hurried"]["gain_k"], 2),
                    "thorough": figures["F1a_outer_gain_k"],
                },
            },
            {
                "id": "R3",
                "name": "Dedicated Office TOD uplift and Residential hub value",
                "graded_as": "Ask 2 (Step 2)",
                "step": "R2",
                "figure": "F2a_office_uplift_pct",
                "depends": ["R1"],
                "independent": "zuid_holland_mixed_use_parcel_sales.csv",
                "golden": figures["F2a_office_uplift_pct"],
                "band": figures["F2a_band"],
                "precedent": ["L08", "L01"],
                "passes": {
                    "quick": round(s2["routes"]["direct"]["up_pct"], 1),
                    "careful": round(s2["routes"]["hurried"]["up_pct"], 1),
                    "thorough": figures["F2a_office_uplift_pct"],
                },
            },
            {
                "id": "R4",
                "name": "Deltalijn Type-I GVA multiplier and local supply retention",
                "graded_as": "Ask 3 (Step 3)",
                "step": "R3",
                "figure": "F3a_regional_gva_mult",
                "depends": ["R1"],
                "independent": "cbs_national_io_and_accounts.xlsx + regional_subzone_sector_output_panel.csv",
                "golden": figures["F3a_regional_gva_mult"],
                "band": figures["F3a_band"],
                "precedent": ["L26", "L08"],
                "passes": {
                    "quick": round(s3["routes"]["direct"]["gva_mult"], 3),
                    "careful": round(s3["routes"]["hurried"]["gva_mult"], 3),
                    "thorough": figures["F3a_regional_gva_mult"],
                },
            },
            {
                "id": "R5",
                "name": "Structural-invariant diagnostic suite",
                "graded_as": "Step-by-Step",
                "figure": "R5_composite_invariant",
                "depends": ["R2", "R3", "R4"],
                "golden": figures["R5_composite_invariant"],
                "band": [0.0, 0.05],
                "precedent": ["L28"],
                "passes": {
                    "quick": figures["structural_invariants"]["composite_direct"],
                    "careful": figures["structural_invariants"]["composite_hurried"],
                    "thorough": figures["R5_composite_invariant"],
                },
            },
            {
                "id": "R6",
                "name": "Committed 2027-2032 Plan P2-Standard recommendation",
                "graded_as": "Recommendation",
                "figure": "recommendation",
                "depends": ["R2", "R3", "R4"],
                "golden": plan_code,
                "precedent": ["L11", "L08"],
                "passes": {
                    "quick": calls["direct"]["plan"],
                    "careful": calls["hurried"]["plan"],
                    "thorough": plan_code,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Workers have unobserved heterogeneous commute-time disutility breaking IIA across the six clustered Outer Polder wards.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Open ascending municipal parcel auctions close at the final competing bidder's withdrawal price (second-order statistic B_(2)), requiring joint three-sector competing-risks valuation MLE.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Open-economy cross-hauling lowers tradable sector RPCs far below location quotients and requires full-information Leontief precision-matrix MLE with its simultaneous Jacobian.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "Golden (Mixed Logit + Ascending-Auction B_(2) MLE + Leontief Precision MLE)", "answer": plan_code, "golden": True},
            {"name": "Direct (Exp PPML + Stratified Linear OLS + SLQ)", "answer": calls["direct"]["plan"]},
            {"name": "Reflex/Hurried (Tanner PPML + Binary Heckman ML All + LOO-Mean OLS)", "answer": calls["hurried"]["plan"]},
            {"name": "Rigorous Textbook (Cubic-Spline PPML + First-Price B_(1) MLE + RowNorm A_off OLS)", "answer": calls["rigorous"]["plan"]},
            {"name": "Cutoff (Short-commute PPML + Binary Heckman 2Step Own + FLQ 0.30)", "answer": calls["cutoff"]["plan"]},
            {"name": "Generous Over-Corrected (Rigid Nest + Over-Selectivity + 0.42x Import Cut)", "answer": calls["generous"]["plan"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": golden_family_forcing,
            "shortcuts": [
                {"name": "Direct", "answer": calls["direct"]["plan"]},
                {"name": "Hurried/Reflex", "answer": calls["hurried"]["plan"]},
                {"name": "Rigorous", "answer": calls["rigorous"]["plan"]},
                {"name": "Cutoff", "answer": calls["cutoff"]["plan"]},
                {"name": "Generous", "answer": calls["generous"]["plan"]},
                {"name": "Hedge", "answer": calls["hedge"]["plan"]},
            ],
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": plan_code,
            "reflex_route": {"answer": calls["hurried"]["plan"]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Non-IIA random-coefficient commuting sorting across clustered Outer Polder wards",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": drop_s1_plan, "results_moved": ["R2"]},
                    "alone": {"answer": fix_s1_plan, "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Open ascending municipal land-auction second-order-statistic valuation recovery",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L08", "L01"],
                    "dropped": {"answer": drop_s2_plan, "results_moved": ["R3"]},
                    "alone": {"answer": fix_s2_plan, "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Full-information structural Leontief covariance cross-hauling inversion",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L26", "L08"],
                    "dropped": {"answer": drop_s3_plan, "results_moved": ["R4"]},
                    "alone": {"answer": fix_s3_plan, "results_rescued": ["R4"]},
                },
                {
                    "id": "R01",
                    "name": "CBS definitive vintage selection and Dutch pre-2021 are metric conversion",
                    "kind": "reflex",
                    "precedent": ["R113"],
                    "dropped": {"answer": plan_code, "results_moved": ["R1"]},
                    "alone": {"answer": calls["hurried"]["plan"], "results_rescued": []},
                },
            ],
        },
    }

    if write_outputs:
        with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as fh:
            json.dump(figures, fh, indent=2)
            fh.write("\n")
        with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as fh:
            json.dump(effort, fh, indent=2)
            fh.write("\n")
    return figures, effort


if __name__ == "__main__":
    figs, eff = run_all(TARGET_DIR, write_outputs=True)
    print(f"ANALYSIS OK: {figs['recommendation']} | M1={figs['F1a_outer_gain_k']}k ({figs['F1b_suburban_relief_k']}k sub relief) "
          f"| M2={figs['F2a_office_uplift_pct']}% (EUR {figs['F2b_res_tod_hub_eur']:.0f}/m^2) "
          f"| M3={figs['F3a_regional_gva_mult']} ({figs['F3b_prog_retention_pct']}%)")
