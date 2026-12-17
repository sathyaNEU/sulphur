#!/usr/bin/env python3
"""Bundle-only analytical estimation engine for ag_task14 v12 (Warta-Baltyk Sieci S.A.).

Reads ONLY from target/ via the shipped target/warta_baltyk_capacity_conformation_etl.py,
recomputes every golden estimate, all 39 defensible structural variants, all rival routes,
and all non-target referee diagnostics, and emits generator/figures.json and
generator/effort.json.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy import sparse
from scipy.optimize import lsq_linear
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
SEED = 141228

GATE_A_LABELS = ("TIER_1_LOW_WEAR", "TIER_2_MODERATE_WEAR", "TIER_3_HIGH_WEAR")
GATE_B_LABELS = ("TIER_1_LOW_CREDIT", "TIER_2_MODERATE_CREDIT", "TIER_3_HIGH_CREDIT")
GATE_C_LABELS = ("TIER_1_LOW_STRIKE", "TIER_2_STANDARD_STRIKE", "TIER_3_HIGH_STRIKE")


def classify_gate(val: float, lines: Tuple[float, float], labels: Tuple[str, str, str]) -> Tuple[int, str]:
    if val < lines[0]:
        return 0, labels[0]
    if val < lines[1]:
        return 1, labels[1]
    return 2, labels[2]


def dial_from_tiers(s_a: int, s_b: int, s_c: int) -> int:
    return int(100 + 55 * int(s_a) + 45 * (2 - int(s_b)) + 20 * (int(s_c) ** 2))


def format_call_token(mc80: float, g_offset: float, c_res: float) -> Tuple[str, Dict[str, Any]]:
    sa, la = classify_gate(mc80, (145.0, 215.0), GATE_A_LABELS)
    sb, lb = classify_gate(g_offset, (110.0, 190.0), GATE_B_LABELS)
    sc, lc = classify_gate(c_res, (295.0, 375.0), GATE_C_LABELS)
    dial_mw = dial_from_tiers(sa, sb, sc)
    dial_code = f"DIAL_{dial_mw}MW"
    token = f"{dial_code}|{la}|{lb}|{lc}"
    return token, {
        "dial_mw": dial_mw,
        "dial_code": dial_code,
        "gate_a_tier_idx": sa,
        "gate_a_tier_label": la,
        "gate_b_tier_idx": sb,
        "gate_b_tier_label": lb,
        "gate_c_tier_idx": sc,
        "gate_c_tier_label": lc,
    }


def _load_shipped_etl(target_dir: Path):
    prev_bw = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        etl_path = target_dir / "warta_baltyk_capacity_conformation_etl.py"
        spec = importlib.util.spec_from_file_location("wb_shipped_etl", str(etl_path))
        mod = importlib.util.module_from_spec(spec)
        sys.modules["wb_shipped_etl"] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_bw


def load_conformed_arrays(target_dir: Path, enforce_latch: bool = True) -> Tuple[Any, Dict[str, Any]]:
    """Conform target/ through the shipped legacy ETL and assemble NumPy analysis arrays."""
    etl = _load_shipped_etl(target_dir)
    bundle = etl.run_conformation(target_dir, enforce_latch=enforce_latch)
    report = etl.build_conformation_report(bundle)

    # ---- Stream 1: BESS hourly dispatch arrays ----
    bess_ids = sorted(bundle.bess_assets.keys(), key=etl.extract_bess_index)
    bess_idx_map = {bid: i for i, bid in enumerate(bess_ids)}
    n_bess = len(bess_ids)
    n_hours = 8760
    emax = np.array([bundle.bess_assets[b].emax_mwh for b in bess_ids], dtype=float)
    pmax = np.array([bundle.bess_assets[b].pmax_mw for b in bess_ids], dtype=float)
    eta_c = float(bundle.bess_assets[bess_ids[0]].eta_c)
    eta_d = float(bundle.bess_assets[bess_ids[0]].eta_d)
    soc_mid_frac = float(bundle.bess_assets[bess_ids[0]].soc_mid_frac)
    rated_crate = float(bundle.capacity_plan.bess_specs_rows[0]["rated_crate_fy2028"])
    block_h = int(bundle.capacity_plan.bess_specs_rows[0]["block_hours"])

    p_obs = np.zeros((n_bess, n_hours), dtype=float)
    uc = np.zeros((n_bess, n_hours), dtype=float)
    ud = np.zeros((n_bess, n_hours), dtype=float)
    soc = np.zeros((n_bess, n_hours), dtype=float)
    for rec in bundle.bess_hourly:
        b = bess_idx_map[rec.bess_id]
        h = rec.utc_hour_index
        if 0 <= h < n_hours:
            p_obs[b, h] = rec.day_ahead_price_pln_mwh
            uc[b, h] = rec.charge_mw
            ud[b, h] = rec.discharge_mw
            soc[b, h] = rec.soc_mwh

    d1 = {
        "bess_ids": bess_ids,
        "emax": emax,
        "pmax": pmax,
        "eta_c": eta_c,
        "eta_d": eta_d,
        "soc_mid_frac": soc_mid_frac,
        "rated_crate": rated_crate,
        "block_h": block_h,
        "p_obs": p_obs,
        "uc": uc,
        "ud": ud,
        "soc": soc,
    }

    # ---- Stream 2: Meshed HV transmission graph & permitting lottery ----
    sub_ids = sorted(bundle.substations.keys(), key=etl.extract_substation_index)
    n_nodes = len(sub_ids)
    sub_idx = {sid: bundle.substations[sid].node_idx for sid in sub_ids}

    coords = np.zeros((n_nodes, 2), dtype=float)
    region = np.zeros(n_nodes, dtype=int)
    init_load_mw = np.zeros(n_nodes, dtype=float)
    ind_share = np.zeros(n_nodes, dtype=float)
    volt_220 = np.zeros(n_nodes, dtype=float)
    delta_c = np.zeros(n_nodes, dtype=float)
    dz_2028 = np.zeros(n_nodes, dtype=float)

    for sid in sub_ids:
        sub = bundle.substations[sid]
        i = sub.node_idx
        coords[i, 0] = sub.x_km
        coords[i, 1] = sub.y_km
        region[i] = sub.region_code
        init_load_mw[i] = sub.init_load_mw
        ind_share[i] = sub.industrial_share
        volt_220[i] = 1.0 if sub.voltage_kv >= 220 else 0.0
        delta_c[i] = bundle.nodal_settlements[sid].annual_congestion_delta_pln_kw_yr
        dz_2028[i] = bundle.capacity_plan.grid_access_plan[sid]

    br, bc, bv = [], [], []
    deg = np.zeros(n_nodes, dtype=int)
    for ln in bundle.base_lines:
        u = sub_idx[ln.from_substation]
        v = sub_idx[ln.to_substation]
        br.extend([u, v])
        bc.extend([v, u])
        bv.extend([ln.reactance_ohm, ln.reactance_ohm])
        deg[u] += 1
        deg[v] += 1

    coastal_nodes = np.array([sub_idx[h.substation_id] for h in bundle.coastal_hubs], dtype=int)
    coastal_mw = np.array([h.landing_capacity_mw for h in bundle.coastal_hubs], dtype=float)

    cand_u = np.array([sub_idx[c.from_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_v = np.array([sub_idx[c.to_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_x = np.array([c.reactance_ohm for c in bundle.candidate_corridors], dtype=float)
    g_sel = np.array([1 if c.lottery_status == "APPROVED" else 0 for c in bundle.candidate_corridors], dtype=int)

    cand_inc = np.zeros(n_nodes, dtype=float)
    for u, v in zip(cand_u, cand_v):
        cand_inc[u] += 1.0
        cand_inc[v] += 1.0

    dist_mat = np.sqrt(((coords[:, None, :] - coords[None, :, :]) ** 2).sum(axis=2))
    dist_coast = np.min(dist_mat[:, coastal_nodes], axis=1)

    X_cov = np.column_stack([
        (init_load_mw - init_load_mw.mean()) / init_load_mw.std(),
        (ind_share - ind_share.mean()) / ind_share.std(),
        volt_220,
        (region == 1).astype(float),
        (region == 2).astype(float),
        (region == 3).astype(float),
    ])

    d0_ohm = float(bundle.capacity_plan.grid_plan_constants["D0_OHM"])
    peaker_avoided = float(bundle.capacity_plan.grid_plan_constants["PEAKER_AVOIDED_PLN_KW_YR"])

    d2 = {
        "n_nodes": n_nodes,
        "coords": coords,
        "region": region,
        "deg": deg,
        "base_rows": np.array(br, dtype=int),
        "base_cols": np.array(bc, dtype=int),
        "base_vals": np.array(bv, dtype=float),
        "coastal_nodes": coastal_nodes,
        "coastal_mw": coastal_mw,
        "cand_u": cand_u,
        "cand_v": cand_v,
        "cand_x": cand_x,
        "g_sel": g_sel,
        "n_sel": int(np.sum(g_sel)),
        "cand_inc": cand_inc,
        "dist_coast": dist_coast,
        "init_load_mw": init_load_mw,
        "ind_share": ind_share,
        "volt_220": volt_220,
        "X_cov": X_cov,
        "delta_c": delta_c,
        "dz_2028": dz_2028,
        "d0_ohm": d0_ohm,
        "peaker_avoided": peaker_avoided,
    }

    # ---- Stream 3: Multi-unit uniform-price wholesale auction ----
    H = len(bundle.market_clearing)
    gas_h = np.zeros(H, dtype=float)
    co2_h = np.zeros(H, dtype=float)
    wind_state = np.zeros(H, dtype=float)
    clearing_price = np.zeros(H, dtype=float)
    system_load = np.zeros(H, dtype=float)
    strat_base_mw = np.zeros((H, 2), dtype=float)

    for clr in bundle.market_clearing:
        t = clr.hour_index
        cd = bundle.commodity_days[clr.day_id]
        gas_h[t] = cd.ttf_gas_pln_mwh_th
        co2_h[t] = cd.eu_ets_co2_pln_t
        wind_state[t] = clr.baltic_wind_index
        clearing_price[t] = clr.clearing_price_pln_mwh
        system_load[t] = clr.system_load_mw
        strat_base_mw[t, 0] = clr.strat_base_mw_north
        strat_base_mw[t, 1] = clr.strat_base_mw_west

    strat_map = {"GEN-NORTH": 0, "GEN-WEST": 1}
    rival_map = {"GEN-RIV1": 0, "GEN-RIV2": 1, "GEN-RIV3": 2, "GEN-RIV4": 3, "GEN-RIV5": 4}
    strat_bids = np.zeros((H, 2, 5), dtype=float)
    strat_mw = np.zeros((H, 2, 5), dtype=float)
    q_rel_grid = np.zeros(5, dtype=float)
    riv_prices = np.zeros((H, 40), dtype=float)
    riv_mw = np.zeros((H, 40), dtype=float)

    for b in bundle.active_bids:
        t = etl.extract_market_hour_number(b.market_hour_id)
        k = b.block_no - 1
        if b.participant_code in strat_map:
            g = strat_map[b.participant_code]
            strat_bids[t, g, k] = b.offer_price_pln_mwh
            strat_mw[t, g, k] = b.offer_mw
            q_rel_grid[k] = b.block_utilization_frac
        else:
            r = rival_map[b.participant_code]
            col = r * 8 + k
            riv_prices[t, col] = b.offer_price_pln_mwh
            riv_mw[t, col] = b.offer_mw

    strat_inframarg = np.zeros((H, 2, 5), dtype=float)
    for t in range(H):
        for g in range(2):
            cum = strat_base_mw[t, g]
            for k in range(5):
                strat_inframarg[t, g, k] = cum + 0.5 * strat_mw[t, g, k]
                cum += strat_mw[t, g, k]

    tf = bundle.capacity_plan.thermal_forward_constants
    d3 = {
        "n_hours": H,
        "gas_h": gas_h,
        "co2_h": co2_h,
        "wind_state": wind_state,
        "clearing_price": clearing_price,
        "system_load": system_load,
        "strat_base_mw": strat_base_mw,
        "strat_bids": strat_bids,
        "strat_mw": strat_mw,
        "strat_inframarg": strat_inframarg,
        "q_rel_grid": q_rel_grid,
        "riv_prices": riv_prices,
        "riv_mw": riv_mw,
        "gas_fwd": float(tf["ttf_gas_pln_mwh_th"]),
        "co2_fwd": float(tf["eu_ets_co2_pln_t"]),
        "q_ref": float(tf["rated_reserve_dispatch_factor"]),
    }

    return bundle, {"report": report, "d1": d1, "d2": d2, "d3": d3}


# =============================================================================
# SHARED REGRESSION / OPTIMIZATION HELPERS
# =============================================================================

_QP_A_CACHE: Dict[Tuple[int, float, float], Tuple[Any, Any]] = {}


def _get_qp_A(T: int, eta_c: float, eta_d: float):
    key = (T, eta_c, eta_d)
    if key not in _QP_A_CACHE:
        n = 3 * T
        rows, cols, vals = [], [], []
        for t in range(T):
            rows.append(t); cols.append(2 * T + t); vals.append(1.0)
            if t > 0:
                rows.append(t); cols.append(2 * T + t - 1); vals.append(-1.0)
            rows.append(t); cols.append(t); vals.append(-eta_c)
            rows.append(t); cols.append(T + t); vals.append(1.0 / eta_d)
        rows.append(T); cols.append(3 * T - 1); vals.append(1.0)
        A = sparse.csc_matrix((vals, (rows, cols)), shape=(T + 1, n))
        _QP_A_CACHE[key] = (A, A.T.tocsc())
    return _QP_A_CACHE[key]


def _solve_bess_block_qp(p_hat, emax, pmax, eta_c, eta_d, soc_mid_frac, c1, c2, c3):
    T = len(p_hat)
    s_mid = soc_mid_frac * emax
    n = 3 * T
    h_diag = np.zeros(n)
    h_diag[:T] = 1e-6
    h_diag[T:2 * T] = c2 / pmax
    h_diag[2 * T:] = c3 / emax
    g = np.zeros(n)
    g[:T] = p_hat
    g[T:2 * T] = c1 - p_hat
    g[2 * T:] = -(c3 / emax) * s_mid
    b_eq = np.zeros(T + 1)
    b_eq[0] = s_mid
    b_eq[T] = s_mid
    A, AT = _get_qp_A(T, eta_c, eta_d)
    lb = np.zeros(n)
    ub = np.concatenate([np.full(T, pmax), np.full(T, pmax), np.full(T, emax)])
    x = np.concatenate([np.full(T, 0.15 * pmax), np.full(T, 0.15 * pmax), np.full(T, s_mid)])
    lam = np.zeros(T + 1)
    z_l = np.full(n, 10.0)
    z_u = np.full(n, 10.0)
    for _ in range(45):
        sl = x - lb
        su = ub - x
        r_dual = h_diag * x + g + AT @ lam - z_l + z_u
        r_prim = A @ x - b_eq
        mu_gap = (np.dot(sl, z_l) + np.dot(su, z_u)) / (2.0 * n)
        if np.linalg.norm(r_dual, np.inf) < 1e-8 and np.linalg.norm(r_prim, np.inf) < 1e-9 and mu_gap < 1e-9:
            break
        mu_t = 0.12 * mu_gap
        inv_sl = 1.0 / sl
        inv_su = 1.0 / su
        inv_D = 1.0 / (h_diag + z_l * inv_sl + z_u * inv_su)
        rhs_x = -(r_dual - (mu_t * inv_sl - z_l) + (mu_t * inv_su - z_u))
        M = (A @ sparse.diags(inv_D) @ AT).tocsc()
        dlam = spsolve(M, A @ (inv_D * rhs_x) + r_prim)
        dx = inv_D * (rhs_x - AT @ dlam)
        dz_l = (mu_t - z_l * (sl + dx)) * inv_sl
        dz_u = (mu_t - z_u * (su - dx)) * inv_su
        ap = 1.0
        neg, pos = dx < 0, dx > 0
        if np.any(neg):
            ap = min(ap, 0.995 * np.min(-sl[neg] / dx[neg]))
        if np.any(pos):
            ap = min(ap, 0.995 * np.min(su[pos] / dx[pos]))
        ad = 1.0
        nl, nu = dz_l < 0, dz_u < 0
        if np.any(nl):
            ad = min(ad, 0.995 * np.min(-z_l[nl] / dz_l[nl]))
        if np.any(nu):
            ad = min(ad, 0.995 * np.min(-z_u[nu] / dz_u[nu]))
        x += ap * dx
        lam += ad * dlam
        z_l += ad * dz_l
        z_u += ad * dz_u
    return np.clip(x[T:2 * T], 0.0, pmax)


def _fit_huber(X, y, delta=15.0, n_iter=25):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(n_iter):
        r = y - X @ beta
        w = np.where(np.abs(r) <= delta, 1.0, delta / np.maximum(np.abs(r), 1e-9))
        beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return beta


def _fit_lad(X, y, n_iter=30):
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(n_iter):
        r = y - X @ beta
        w = 1.0 / np.maximum(np.abs(r), 0.5)
        beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return beta


def _ols_coef(y, X, col_idx=1):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ b
    rank = int(np.linalg.matrix_rank(X))
    s2 = np.sum(res ** 2) / max(len(y) - rank, 1)
    cov = s2 * np.linalg.pinv(X.T @ X)
    se = float(np.sqrt(max(cov[col_idx, col_idx], 0.0)))
    r2 = float(1.0 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2))
    return float(b[col_idx]), se, r2, b


# =============================================================================
# STEP 1: PONTRYAGIN KKT & KESHAVARZ-WANG-BOYD INVERSE CONVEX QP
# =============================================================================

def _extract_kkt_arcs(d1, max_horizon=24, soc_tol=0.015, p_tol=0.015, include_dd=False):
    p_obs, uc, ud, soc = d1["p_obs"], d1["uc"], d1["ud"], d1["soc"]
    emax_arr, pmax_arr = d1["emax"], d1["pmax"]
    eta_c, eta_d, smid_f, blk_h = d1["eta_c"], d1["eta_d"], d1["soc_mid_frac"], d1["block_h"]
    H = p_obs.shape[1]
    Y_int, X_int, W_int, Y_bnd, X_bnd = [], [], [], [], []
    for b in range(len(emax_arr)):
        emax, pmax = emax_arr[b], pmax_arr[b]
        s_mid = smid_f * emax
        p, c, d, s = p_obs[b], uc[b], ud[b], soc[b]
        is_int_c = (c > p_tol * pmax) & (c < (1.0 - p_tol) * pmax)
        is_int_d = (d > p_tol * pmax) & (d < (1.0 - p_tol) * pmax)
        is_int_s = (s > soc_tol * emax) & (s < (1.0 - soc_tol) * emax)
        ds = (s - s_mid) / emax
        cs_ds = np.concatenate([[0.0], np.cumsum(ds)])
        cs_bnd = np.concatenate([[0], np.cumsum((~is_int_s).astype(int))])
        ic = np.where(is_int_c)[0]
        id_ = np.where(is_int_d)[0]
        for t1 in ic:
            blk1 = t1 // blk_h
            hi = min(t1 + max_horizon, (blk1 + 1) * blk_h - 1, H - 1)
            j0 = np.searchsorted(id_, t1 + 1)
            j1 = np.searchsorted(id_, hi + 1)
            for t2 in id_[j0:j1]:
                yv = p[t2] - p[t1] / (eta_c * eta_d)
                r2 = d[t2] / pmax
                hint = (cs_ds[t2] - cs_ds[t1]) / eta_d
                if cs_bnd[t2] - cs_bnd[t1] == 0:
                    Y_int.append(yv); X_int.append([1.0, r2, hint]); W_int.append(emax)
                else:
                    Y_bnd.append(yv); X_bnd.append([1.0, r2, hint])
        if include_dd:
            for idx_i, t1 in enumerate(id_):
                blk1 = t1 // blk_h
                hi = min(t1 + min(max_horizon, 12), (blk1 + 1) * blk_h - 1, H - 1)
                j1 = np.searchsorted(id_, hi + 1)
                for t2 in id_[idx_i + 1:j1]:
                    if cs_bnd[t2] - cs_bnd[t1] == 0:
                        Y_int.append(p[t2] - p[t1])
                        X_int.append([0.0, (d[t2] - d[t1]) / pmax, (cs_ds[t2] - cs_ds[t1]) / eta_d])
                        W_int.append(emax)
    return np.array(Y_int), np.array(X_int), np.array(W_int), np.array(Y_bnd), np.array(X_bnd)


def _fit_kwb(d1, n_blocks=16, seed=SEED):
    rng = np.random.default_rng(seed + 414)
    p_obs, uc, ud, soc = d1["p_obs"], d1["uc"], d1["ud"], d1["soc"]
    emax_arr, pmax_arr = d1["emax"], d1["pmax"]
    eta_c, eta_d, smid_f, blk_h = d1["eta_c"], d1["eta_d"], d1["soc_mid_frac"], d1["block_h"]
    blocks = [(b, blk) for b in range(len(emax_arr)) for blk in range(p_obs.shape[1] // blk_h)]
    pick = rng.choice(len(blocks), size=n_blocks, replace=False)
    rows, cols, vals, rhs = [], [], [], []
    col_off = 3
    lb = [0.0, 0.0, 0.0]
    ub = [np.inf, np.inf, np.inf]
    r_idx = 0
    tol = 0.015
    for idx_b in pick:
        b, blk = blocks[idx_b]
        i0, i1 = blk * blk_h, (blk + 1) * blk_h
        T = i1 - i0
        emax, pmax = emax_arr[b], pmax_arr[b]
        s_mid = smid_f * emax
        p, c, d, s = p_obs[b, i0:i1], uc[b, i0:i1], ud[b, i0:i1], soc[b, i0:i1]
        lam0 = col_off
        col_off += T
        lb.extend([-np.inf] * T)
        ub.extend([np.inf] * T)
        for t in range(T):
            if (c[t] > tol * pmax) and (c[t] < (1.0 - tol) * pmax):
                rows.append(r_idx); cols.append(lam0 + t); vals.append(eta_c); rhs.append(p[t]); r_idx += 1
            elif c[t] >= (1.0 - tol) * pmax:
                nc = col_off; col_off += 1; lb.append(0.0); ub.append(np.inf)
                rows.extend([r_idx, r_idx]); cols.extend([lam0 + t, nc]); vals.extend([eta_c, -1.0]); rhs.append(p[t]); r_idx += 1
            if (d[t] > tol * pmax) and (d[t] < (1.0 - tol) * pmax):
                rows.extend([r_idx, r_idx, r_idx]); cols.extend([0, 1, lam0 + t]); vals.extend([1.0, d[t] / pmax, 1.0 / eta_d]); rhs.append(p[t]); r_idx += 1
            elif d[t] >= (1.0 - tol) * pmax:
                nd = col_off; col_off += 1; lb.append(0.0); ub.append(np.inf)
                rows.extend([r_idx, r_idx, r_idx, r_idx]); cols.extend([0, 1, lam0 + t, nd]); vals.extend([1.0, 1.0, 1.0 / eta_d, 1.0]); rhs.append(p[t]); r_idx += 1
            if t < T - 1:
                ds_t = (s[t] - s_mid) / emax
                rows.extend([r_idx, r_idx, r_idx]); cols.extend([lam0 + t + 1, lam0 + t, 2]); vals.extend([1.0, -1.0, -ds_t])
                if s[t] >= (1.0 - tol) * emax:
                    mc = col_off; col_off += 1; lb.append(0.0); ub.append(np.inf)
                    rows.append(r_idx); cols.append(mc); vals.append(-1.0)
                elif s[t] <= tol * emax:
                    mc = col_off; col_off += 1; lb.append(0.0); ub.append(np.inf)
                    rows.append(r_idx); cols.append(mc); vals.append(1.0)
                rhs.append(0.0); r_idx += 1
    A = sparse.csc_matrix((vals, (rows, cols)), shape=(r_idx, col_off))
    res = lsq_linear(A, np.array(rhs, dtype=float), bounds=(np.array(lb), np.array(ub)), method="trf", tol=1e-7)
    return res.x[:3]


def _replay_r2(d1, c1, c2, c3, n_blocks=25):
    p_obs, ud_obs = d1["p_obs"], d1["ud"]
    emax_arr, pmax_arr = d1["emax"], d1["pmax"]
    blk_h = d1["block_h"]
    step = (p_obs.shape[1] // blk_h) // (n_blocks // len(emax_arr))
    sim_l, obs_l = [], []
    for b in range(len(emax_arr)):
        for k in range(n_blocks // len(emax_arr)):
            blk = k * step + 2
            i0, i1 = blk * blk_h, (blk + 1) * blk_h
            ud_s = _solve_bess_block_qp(
                p_obs[b, i0:i1], emax_arr[b], pmax_arr[b],
                d1["eta_c"], d1["eta_d"], d1["soc_mid_frac"], c1, c2, c3
            )
            sim_l.append(ud_s / pmax_arr[b])
            obs_l.append(ud_obs[b, i0:i1] / pmax_arr[b])
    sim, obs = np.concatenate(sim_l), np.concatenate(obs_l)
    r2 = float(1.0 - np.sum((obs - sim) ** 2) / np.sum((obs - np.mean(obs)) ** 2))
    return r2, float(np.sqrt(np.mean((obs - sim) ** 2)))


def solve_step1(d1: Dict[str, Any]) -> Dict[str, Any]:
    rc = d1["rated_crate"]
    Y_int, X_int, W_int, Y_bnd, X_bnd = _extract_kkt_arcs(d1, max_horizon=24, soc_tol=0.015, p_tol=0.015)
    bg = np.linalg.lstsq(X_int, Y_int, rcond=None)[0]
    mc80_g = float(bg[0] + bg[1] * rc)
    c1_g, c2_g, c3_g = float(bg[0]), float(bg[1]), float(bg[2])

    variants = {"kkt_ols_h24": (mc80_g, c2_g)}
    for hc in (8, 12, 18, 36):
        yi, xi, _, _, _ = _extract_kkt_arcs(d1, max_horizon=hc, soc_tol=0.015, p_tol=0.015)
        b = np.linalg.lstsq(xi, yi, rcond=None)[0]
        variants[f"kkt_ols_h{hc}"] = (float(b[0] + b[1] * rc), float(b[1]))
    sw = np.sqrt(W_int)
    bw = np.linalg.lstsq(X_int * sw[:, None], Y_int * sw, rcond=None)[0]
    variants["kkt_wls_cap"] = (float(bw[0] + bw[1] * rc), float(bw[1]))
    bh = _fit_huber(X_int, Y_int, delta=15.0)
    variants["kkt_huber"] = (float(bh[0] + bh[1] * rc), float(bh[1]))
    bl = _fit_lad(X_int, Y_int)
    variants["kkt_lad"] = (float(bl[0] + bl[1] * rc), float(bl[1]))
    for lbl, tol in (("tight03", 0.03), ("loose005", 0.005)):
        yi, xi, _, _, _ = _extract_kkt_arcs(d1, max_horizon=24, soc_tol=tol, p_tol=tol)
        b = np.linalg.lstsq(xi, yi, rcond=None)[0]
        variants[f"kkt_{lbl}"] = (float(b[0] + b[1] * rc), float(b[1]))
    y_dd, x_dd, _, _, _ = _extract_kkt_arcs(d1, max_horizon=24, soc_tol=0.015, p_tol=0.015, include_dd=True)
    bdd = np.linalg.lstsq(x_dd, y_dd, rcond=None)[0]
    variants["kkt_cd_plus_dd"] = (float(bdd[0] + bdd[1] * rc), float(bdd[1]))
    Xq = np.column_stack([X_int[:, 0], X_int[:, 1], X_int[:, 1] ** 2, X_int[:, 2]])
    bq = np.linalg.lstsq(Xq, Y_int, rcond=None)[0]
    variants["kkt_quad_crate"] = (float(bq[0] + bq[1] * rc + bq[2] * rc * rc), float(bq[1] + 2.0 * bq[2] * rc))
    for s_i, sd in ((1, SEED), (2, SEED + 77)):
        bk = _fit_kwb(d1, n_blocks=16, seed=sd)
        variants[f"kwb_convex_kkt_s{s_i}"] = (float(bk[0] + bk[1] * rc), float(bk[1]))

    # Rivals
    p_obs, uc, ud = d1["p_obs"], d1["uc"], d1["ud"]
    eta_rt = d1["eta_c"] * d1["eta_d"]
    daily_sp, daily_r = [], []
    for b in range(len(d1["pmax"])):
        for d in range(365):
            i0, i1 = d * 24, (d + 1) * 24
            c, dd = uc[b, i0:i1], ud[b, i0:i1]
            if np.sum(c) > 0.5 and np.sum(dd) > 0.5:
                pc = np.sum(p_obs[b, i0:i1] * c) / np.sum(c)
                pd = np.sum(p_obs[b, i0:i1] * dd) / np.sum(dd)
                daily_sp.append(pd - pc / eta_rt)
                daily_r.append(np.sum((dd / d1["pmax"][b]) * dd) / np.sum(dd))
    daily_sp, daily_r = np.array(daily_sp), np.array(daily_r)
    mc_dir, c2_dir = float(np.mean(daily_sp)), 0.0
    b_all = np.linalg.lstsq(np.column_stack([np.ones_like(daily_r), daily_r]), daily_sp, rcond=None)[0]
    mc_rig, c2_rig = float(b_all[0] + b_all[1] * rc), float(b_all[1])
    Y_1f = np.concatenate([Y_int, Y_bnd])
    X_1f = np.vstack([X_int[:, :2], X_bnd[:, :2]])
    b_1f = np.linalg.lstsq(X_1f, Y_1f, rcond=None)[0]
    mc_1f, c2_1f = float(b_1f[0] + b_1f[1] * rc), float(b_1f[1])
    mc_cut = float(np.percentile(daily_sp, 5))
    c2_cut = float(np.percentile(daily_sp, 15) - np.percentile(daily_sp, 5))
    mc_over = float(np.percentile(daily_sp, 3))

    r2_g, rmse_g = _replay_r2(d1, c1_g, c2_g, c3_g)
    r2_d, rmse_d = _replay_r2(d1, mc_dir, 1.0, 0.0)
    r2_r, rmse_r = _replay_r2(d1, max(10.0, b_all[0]), max(1.0, b_all[1]), 0.0)
    r2_1, rmse_1 = _replay_r2(d1, max(10.0, b_1f[0]), max(1.0, b_1f[1]), 0.0)
    r2_c, rmse_c = _replay_r2(d1, max(10.0, mc_cut), 1.0, 0.0)

    return {
        "gold_mc80": mc80_g, "gold_c1": c1_g, "gold_c2": c2_g, "gold_c3": c3_g,
        "n_interior_arcs": int(len(Y_int)), "n_boundary_arcs": int(len(Y_bnd)),
        "variants": variants,
        "direct": (mc_dir, c2_dir), "reflex": (mc_rig, c2_rig), "rigorous": (mc_rig, c2_rig),
        "one_fact": (mc_1f, c2_1f), "cutoff": (mc_cut, c2_cut), "over": mc_over,
        "referee": {
            "golden_r2": r2_g, "golden_rmse": rmse_g,
            "direct_r2": r2_d, "direct_rmse": rmse_d,
            "rigorous_r2": r2_r, "rigorous_rmse": rmse_r,
            "one_fact_r2": r2_1, "one_fact_rmse": rmse_1,
            "cutoff_r2": r2_c, "cutoff_rmse": rmse_c,
        },
    }


# =============================================================================
# STEP 2: BORUSYAK-HULL MULTI-HOP GRAPH LOTTERY PERMUTATION RECENTERING
# =============================================================================

def _graph_access(d2, g_mask):
    sel = np.where(g_mask == 1)[0]
    if len(sel) > 0:
        su, sv, sx = d2["cand_u"][sel], d2["cand_v"][sel], d2["cand_x"][sel]
        rows = np.concatenate([d2["base_rows"], su, sv])
        cols = np.concatenate([d2["base_cols"], sv, su])
        vals = np.concatenate([d2["base_vals"], sx, sx])
    else:
        rows, cols, vals = d2["base_rows"], d2["base_cols"], d2["base_vals"]
    G = sparse.csr_matrix((vals, (rows, cols)), shape=(d2["n_nodes"], d2["n_nodes"]))
    D = dijkstra(G, directed=False, indices=d2["coastal_nodes"])
    return np.sum(d2["coastal_mw"][:, None] / (1.0 + (D / d2["d0_ohm"]) ** 2), axis=0)


def _mc_expected_access(d2, B: int, seed: int):
    rng = np.random.default_rng(seed)
    K = len(d2["cand_u"])
    n_sel = d2["n_sel"]
    m_base = len(d2["base_rows"])
    rows = np.empty(m_base + 2 * n_sel, dtype=int)
    cols = np.empty(m_base + 2 * n_sel, dtype=int)
    vals = np.empty(m_base + 2 * n_sel, dtype=float)
    rows[:m_base] = d2["base_rows"]
    cols[:m_base] = d2["base_cols"]
    vals[:m_base] = d2["base_vals"]
    inv_d02 = 1.0 / (d2["d0_ohm"] ** 2)
    acc = np.zeros(d2["n_nodes"], dtype=float)
    for _ in range(B):
        sel = rng.choice(K, size=n_sel, replace=False)
        su, sv, sx = d2["cand_u"][sel], d2["cand_v"][sel], d2["cand_x"][sel]
        rows[m_base:m_base + n_sel] = su; rows[m_base + n_sel:] = sv
        cols[m_base:m_base + n_sel] = sv; cols[m_base + n_sel:] = su
        vals[m_base:m_base + n_sel] = sx; vals[m_base + n_sel:] = sx
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(d2["n_nodes"], d2["n_nodes"]))
        D = dijkstra(G, directed=False, indices=d2["coastal_nodes"])
        acc += np.sum(d2["coastal_mw"][:, None] / (1.0 + (D * D) * inv_d02), axis=0)
    return acc / B


def _iv_recentered(y, Z, Z_tilde, X_ctrl=None):
    W = np.ones((len(y), 1)) if X_ctrl is None else np.column_stack([np.ones(len(y)), X_ctrl])
    P_W = W @ np.linalg.pinv(W)
    yr, Zr, Ztr = y - P_W @ y, Z - P_W @ Z, Z_tilde - P_W @ Z_tilde
    return float(np.dot(Ztr, yr) / np.dot(Ztr, Zr))


def solve_step2(d2: Dict[str, Any]) -> Dict[str, Any]:
    N = d2["n_nodes"]
    y = d2["delta_c"]
    X_cov = d2["X_cov"]
    coords = d2["coords"]
    deg = d2["deg"].astype(float)
    cand_inc = d2["cand_inc"]
    dist_coast = d2["dist_coast"]
    scale_mw = float(np.sum(d2["dz_2028"]) / d2["peaker_avoided"])

    Z_base = _graph_access(d2, np.zeros(len(d2["cand_u"]), dtype=int))
    Z_all72 = _graph_access(d2, np.ones(len(d2["cand_u"]), dtype=int))
    dZ_all72 = Z_all72 - Z_base
    Z_obs_tot = _graph_access(d2, d2["g_sel"])
    dZ = Z_obs_tot - Z_base

    mu_gold = _mc_expected_access(d2, B=1500, seed=SEED + 20) - Z_base
    X_gold = np.column_stack([np.ones(N), dZ, mu_gold, X_cov])
    beta_g, _, r2_g, b_all = _ols_coef(y, X_gold, col_idx=1)
    gamma_t = abs(b_all[2]) / np.sqrt(
        (np.sum((y - X_gold @ b_all) ** 2) / (N - X_gold.shape[1])) * np.linalg.pinv(X_gold.T @ X_gold)[2, 2]
    )
    abs_bg = abs(beta_g)
    mw_g = abs_bg * scale_mw

    variants = {"bh_ctrl_B1500_s0": (mw_g, abs_bg)}
    b_iv1 = _iv_recentered(y, dZ, dZ - mu_gold, np.column_stack([mu_gold, X_cov]))
    variants["bh_2sls_cov"] = (abs(b_iv1) * scale_mw, abs(b_iv1))
    b_iv2 = _iv_recentered(y, dZ, dZ - mu_gold, np.column_stack([mu_gold, Z_base, X_cov]))
    variants["bh_2sls_base_cov"] = (abs(b_iv2) * scale_mw, abs(b_iv2))
    sw2 = np.sqrt(d2["init_load_mw"])
    bwls = np.linalg.lstsq(X_gold * sw2[:, None], y * sw2, rcond=None)[0]
    variants["bh_wls_load"] = (abs(float(bwls[1])) * scale_mw, abs(float(bwls[1])))
    bwb, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N), dZ, mu_gold, Z_base, X_cov]), col_idx=1)
    variants["bh_ctrl_with_base"] = (abs(bwb) * scale_mw, abs(bwb))
    bq, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N), dZ, mu_gold, mu_gold ** 2, X_cov]), col_idx=1)
    variants["bh_quad_mu"] = (abs(bq) * scale_mw, abs(bq))
    bc_, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N), dZ, mu_gold, mu_gold ** 2, mu_gold ** 3, X_cov]), col_idx=1)
    variants["bh_cubic_mu"] = (abs(bc_) * scale_mw, abs(bc_))
    bh_h = _fit_huber(X_gold, y, delta=20.0)
    variants["bh_huber"] = (abs(float(bh_h[1])) * scale_mw, abs(float(bh_h[1])))
    bh_l = _fit_lad(X_gold, y)
    variants["bh_lad"] = (abs(float(bh_l[1])) * scale_mw, abs(float(bh_l[1])))
    X_ex = np.column_stack([np.ones(N), dZ, mu_gold, Z_base, dZ_all72, X_cov, deg, cand_inc, dist_coast, coords])
    bex, _, _, _ = _ols_coef(y, X_ex, col_idx=1)
    variants["bh_plus_all_graph"] = (abs(bex) * scale_mw, abs(bex))
    for s_i, (B, sd) in enumerate([(600, SEED + 21), (900, SEED + 22), (1200, SEED + 23), (1500, SEED + 24)], 1):
        mu_mc = _mc_expected_access(d2, B=B, seed=sd) - Z_base
        bmc, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N), dZ, mu_mc, X_cov]), col_idx=1)
        variants[f"bh_mc_B{B}_s{s_i}"] = (abs(bmc) * scale_mw, abs(bmc))

    # Rivals
    X_dir = np.column_stack([np.ones(N), dZ, X_cov])
    b_dir, _, r2_dir, _ = _ols_coef(y, X_dir, col_idx=1)
    X_rig = np.column_stack([
        np.ones(N), dZ, Z_base, dZ_all72, X_cov, deg, cand_inc, dist_coast,
        coords[:, 0], coords[:, 1], coords[:, 0] ** 2, coords[:, 1] ** 2, coords[:, 0] * coords[:, 1],
    ])
    b_rig, _, r2_rig, _ = _ols_coef(y, X_rig, col_idx=1)
    mu_1f = (d2["n_sel"] / len(d2["cand_u"])) * dZ_all72
    X_1f = np.column_stack([np.ones(N), dZ, mu_1f, X_cov])
    b_1f, _, _, _ = _ols_coef(y, X_1f, col_idx=1)
    m_noinc = cand_inc == 0
    b_cut, _, _, _ = _ols_coef(y[m_noinc], X_dir[m_noinc], col_idx=1)
    b_over = b_rig * ((len(d2["cand_u"]) - d2["n_sel"]) / d2["n_sel"])

    res_dir = y - X_dir @ np.linalg.lstsq(X_dir, y, rcond=None)[0]
    res_rig = y - X_rig @ np.linalg.lstsq(X_rig, y, rcond=None)[0]
    res_1f = y - X_1f @ np.linalg.lstsq(X_1f, y, rcond=None)[0]
    res_g = y - X_gold @ b_all

    def _bal_t(resid):
        bt, set_, _, _ = _ols_coef(resid, np.column_stack([np.ones(N), mu_gold]), col_idx=1)
        return abs(bt) / max(set_, 1e-12)

    # Additional canonical Borusyak-Hull Eq. (1) checks for audit documentation
    b_iv_unadj = _iv_recentered(y, dZ, dZ - mu_gold, X_cov)
    W_u = np.column_stack([np.ones(N), X_cov])
    P_Wu = W_u @ np.linalg.pinv(W_u)
    yr_u, Zr_u, Ztr_u = y - P_Wu @ y, dZ - P_Wu @ dZ, (dZ - mu_gold) - P_Wu @ (dZ - mu_gold)
    e_iv_u = yr_u - b_iv_unadj * Zr_u
    se_iv_u = float(np.sqrt((np.sum(e_iv_u ** 2) / (N - W_u.shape[1] - 1)) * np.dot(Ztr_u, Ztr_u) / (np.dot(Ztr_u, Zr_u) ** 2)))
    bt_iv_u, set_iv_u, _, _ = _ols_coef(e_iv_u, np.column_stack([np.ones(N), mu_gold]), col_idx=1)
    bal_t_iv_u = abs(bt_iv_u) / max(set_iv_u, 1e-12)
    mu_b600_s0 = _mc_expected_access(d2, B=600, seed=SEED + 20) - Z_base
    b_b600_s0, _, _, _ = _ols_coef(y, np.column_stack([np.ones(N), dZ, mu_b600_s0, X_cov]), col_idx=1)

    return {
        "gold_mw": float(mw_g), "gold_beta": float(abs_bg),
        "scale_mw": scale_mw, "dz_2028_sum": float(np.sum(d2["dz_2028"])),
        "variants": variants,
        "direct": (abs(b_dir) * scale_mw, abs(b_dir)),
        "reflex": (abs(b_dir) * scale_mw, abs(b_dir)),
        "rigorous": (abs(b_rig) * scale_mw, abs(b_rig)),
        "one_fact": (abs(b_1f) * scale_mw, abs(b_1f)),
        "cutoff": (abs(b_cut) * scale_mw, abs(b_cut)),
        "over": abs(b_over) * scale_mw, "over_beta": abs(b_over),
        "r2_direct": r2_dir, "r2_rigorous": r2_rig, "r2_gold": r2_g,
        "additional_checks": {
            "bh_2sls_unadj_mw": round(abs(b_iv_unadj) * scale_mw, 2),
            "bh_2sls_unadj_beta": round(abs(b_iv_unadj), 3),
            "bh_2sls_unadj_se": round(se_iv_u, 3),
            "bh_2sls_unadj_bal_t": round(bal_t_iv_u, 2),
            "bh_b600_s0_mw": round(abs(b_b600_s0) * scale_mw, 2),
            "bh_b600_s0_beta": round(abs(b_b600_s0), 3),
        },
        "referee": {
            "golden_balance_t": _bal_t(res_g),
            "direct_balance_t": _bal_t(res_dir),
            "rigorous_balance_t": _bal_t(res_rig),
            "one_fact_balance_t": _bal_t(res_1f),
            "gamma_hub_t": float(gamma_t),
        },
    }


# =============================================================================
# STEP 3: HORTACSU-PULLER MULTI-UNIT UNIFORM-PRICE AUCTION INVERSION
# =============================================================================

def _hp_invert(d3, kernel="gaussian", bw=18.0, resample_B=0, seed=SEED):
    H = d3["n_hours"]
    riv_p, riv_q = d3["riv_prices"], d3["riv_mw"]
    sb, sm, si = d3["strat_bids"], d3["strat_mw"], d3["strat_inframarg"]
    wind, gas_h, co2_h = d3["wind_state"], d3["gas_h"], d3["co2_h"]
    c_hat = np.zeros_like(sb)
    rng = np.random.default_rng(seed) if resample_B > 0 else None
    w_bins = np.digitize(wind, np.linspace(0, 1, 7)[1:-1]) if resample_B > 0 else None
    fuel_idx = 2.05 * gas_h + 0.41 * co2_h
    for t in range(H):
        if resample_B > 0:
            pool = np.where(w_bins == w_bins[t])[0]
            draw_t = rng.choice(pool, size=resample_B, replace=True)
            dfuel = (fuel_idx[t] - fuel_idx[draw_t])[:, None]
        for g in range(2):
            og = 1 - g
            if resample_B == 0:
                opp_p = np.concatenate([riv_p[t], sb[t, og]])
                opp_q = np.concatenate([riv_q[t], sm[t, og]])
                for k in range(5):
                    b = sb[t, g, k]
                    u = (b - opp_p) / bw
                    if kernel == "gaussian":
                        kv = np.exp(-0.5 * u * u) / (bw * math.sqrt(2.0 * math.pi))
                    elif kernel == "epanechnikov":
                        kv = np.where(np.abs(u) <= 1.0, 0.75 * (1.0 - u * u) / bw, 0.0)
                    else:
                        kv = np.where(np.abs(u) <= 1.0, (1.0 - np.abs(u)) / bw, 0.0)
                    slp = max(float(np.sum(opp_q * kv)), 0.5)
                    c_hat[t, g, k] = b - si[t, g, k] / slp
            else:
                opm = np.hstack([riv_p[draw_t] + dfuel, sb[draw_t, og] + dfuel])
                oqm = np.hstack([riv_q[draw_t], sm[draw_t, og]])
                for k in range(5):
                    b = sb[t, g, k]
                    u = (b - opm) / bw
                    kv = np.exp(-0.5 * u * u) / (bw * math.sqrt(2.0 * math.pi))
                    slp = max(float(np.mean(np.sum(oqm * kv, axis=1))), 0.5)
                    c_hat[t, g, k] = b - si[t, g, k] / slp
    return c_hat


def _proj_2028(c_arr, d3, weights=None, robust=False):
    H = d3["n_hours"]
    gas = np.repeat(d3["gas_h"], 10)
    co2 = np.repeat(d3["co2_h"], 10)
    qrel = np.tile(np.tile(d3["q_rel_grid"], 2), H)
    y = c_arr.ravel()
    X = np.column_stack([np.ones_like(y), qrel - d3["q_ref"], gas, co2])
    if weights is not None:
        w = np.sqrt(weights.ravel())
        b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    elif robust:
        b = _fit_huber(X, y, delta=15.0)
    else:
        b = np.linalg.lstsq(X, y, rcond=None)[0]
    c28 = float(b[0] + b[2] * d3["gas_fwd"] + b[3] * d3["co2_fwd"])
    return c28, float(b[2]), b


def solve_step3(d3: Dict[str, Any]) -> Dict[str, Any]:
    H = d3["n_hours"]
    c_g_arr = _hp_invert(d3, kernel="gaussian", bw=18.0)
    c_g, hr_g, b_g = _proj_2028(c_g_arr, d3)

    variants = {"hp_gauss_h18": (c_g, hr_g)}
    for bw in (12.0, 15.0, 22.0, 26.0, 30.0):
        variants[f"hp_gauss_h{int(bw)}"] = _proj_2028(_hp_invert(d3, kernel="gaussian", bw=bw), d3)[:2]
    for kern, bw in [("epanechnikov", 32.0), ("epanechnikov", 42.0), ("triangular", 38.0)]:
        variants[f"hp_{kern[:4]}_h{int(bw)}"] = _proj_2028(_hp_invert(d3, kernel=kern, bw=bw), d3)[:2]
    variants["hp_gauss_h18_huber"] = _proj_2028(c_g_arr, d3, robust=True)[:2]
    clr_p = d3["clearing_price"][:, None, None]
    w_near = np.exp(-0.5 * ((d3["strat_bids"] - clr_p) / 60.0) ** 2)
    variants["hp_gauss_h18_nearclr"] = _proj_2028(c_g_arr, d3, weights=w_near)[:2]
    for s_i, sd in enumerate([SEED + 31, SEED + 32], 1):
        variants[f"hp_resample_s{s_i}"] = _proj_2028(_hp_invert(d3, kernel="gaussian", bw=20.0, resample_B=25, seed=sd), d3)[:2]

    # Out-of-support slope check (confirm slope_floor=0.5 only touches far-uncleared bids b > p_clr)
    riv_p, riv_q = d3["riv_prices"], d3["riv_mw"]
    sb, sm, si = d3["strat_bids"], d3["strat_mw"], d3["strat_inframarg"]
    raw_slp = np.zeros_like(sb)
    for t in range(H):
        for g in range(2):
            og = 1 - g
            opp_p = np.concatenate([riv_p[t], sb[t, og]])
            opp_q = np.concatenate([riv_q[t], sm[t, og]])
            for k in range(5):
                u = (sb[t, g, k] - opp_p) / 18.0
                kv = np.exp(-0.5 * u * u) / (18.0 * math.sqrt(2.0 * math.pi))
                raw_slp[t, g, k] = float(np.sum(opp_q * kv))
    below_mask = raw_slp < 0.5
    n_below = int(np.sum(below_mask))
    excess_clr = (sb - clr_p)[below_mask]
    n_below_unclr = int(np.sum(excess_clr > 0.0))
    med_excess_clr = round(float(np.median(excess_clr)), 0) if n_below > 0 else 0.0
    gas_v = np.repeat(d3["gas_h"], 10)
    co2_v = np.repeat(d3["co2_h"], 10)
    qrel_v = np.tile(np.tile(d3["q_rel_grid"], 2), H)
    X_sb = np.column_stack([np.ones(len(gas_v)), qrel_v - d3["q_ref"], gas_v, co2_v])
    m_clr = (sb <= clr_p).ravel()
    c_nofloor_clr = (sb.ravel()[m_clr] - si.ravel()[m_clr] / raw_slp.ravel()[m_clr])
    b_clr_nf = np.linalg.lstsq(X_sb[m_clr], c_nofloor_clr, rcond=None)[0]
    c_clr_nf = float(b_clr_nf[0] + b_clr_nf[2] * d3["gas_fwd"] + b_clr_nf[3] * d3["co2_fwd"])
    hr_clr_nf = float(b_clr_nf[2])
    m_drop05 = (~below_mask).ravel()
    c_nofloor_drop = (sb.ravel()[m_drop05] - si.ravel()[m_drop05] / raw_slp.ravel()[m_drop05])
    b_drop_nf = np.linalg.lstsq(X_sb[m_drop05], c_nofloor_drop, rcond=None)[0]
    c_drop_nf = float(b_drop_nf[0] + b_drop_nf[2] * d3["gas_fwd"] + b_drop_nf[3] * d3["co2_fwd"])
    hr_drop_nf = float(b_drop_nf[2])

    c_dir, hr_dir, b_dir = _proj_2028(sb, d3)
    y_sb = sb.ravel()
    r2_dir = float(1.0 - np.sum((y_sb - X_sb @ b_dir) ** 2) / np.sum((y_sb - y_sb.mean()) ** 2))

    # Single-unit GPV
    bf = sb.ravel()
    bw_gpv = 1.06 * np.std(bf) * (len(bf) ** (-0.2))
    grid = np.linspace(bf.min() - 20, bf.max() + 20, 400)
    ug = (grid[:, None] - bf[None, ::4]) / bw_gpv
    fg = np.mean(np.exp(-0.5 * ug * ug), axis=1) / (bw_gpv * math.sqrt(2 * math.pi))
    Fg = np.clip(np.cumsum(fg) * (grid[1] - grid[0]), 0.0, 0.999)
    Fg /= max(Fg[-1], 1e-9)
    fb = np.maximum(np.interp(bf, grid, fg), 1e-4)
    Fb = np.interp(bf, grid, Fg)
    c_gpv_arr = (bf - np.clip((1.0 - Fb) / (6.0 * fb), 0.0, 90.0)).reshape(sb.shape)
    c_rig, hr_rig, _ = _proj_2028(c_gpv_arr, d3)

    # 1-fact sister-unit-outage slicing
    m_out = ((d3["strat_base_mw"] < 120.0)[:, :, None] * np.ones((1, 1, 5), dtype=bool)).ravel()
    b_1f = np.linalg.lstsq(X_sb[m_out], y_sb[m_out], rcond=None)[0]
    c_1f, hr_1f = float(b_1f[0] + b_1f[2] * d3["gas_fwd"] + b_1f[3] * d3["co2_fwd"]), float(b_1f[2])

    # Cutoff linear S_g extrapolation
    b_ls = np.linalg.lstsq(np.column_stack([X_sb, d3["strat_inframarg"].ravel()]), y_sb, rcond=None)[0]
    c_cut, hr_cut = float(b_ls[0] + b_ls[2] * d3["gas_fwd"] + b_ls[3] * d3["co2_fwd"]), float(b_ls[2])

    # Over-corrected fringe CHP (GEN-RIV3)
    y_r3 = d3["riv_prices"][:, 16:24].ravel()
    X_r3 = np.column_stack([
        np.ones_like(y_r3), np.tile(np.linspace(-0.5, 0.5, 8), H),
        np.repeat(d3["gas_h"], 8), np.repeat(d3["co2_h"], 8),
    ])
    b_r3 = np.linalg.lstsq(X_r3, y_r3, rcond=None)[0]
    c_over, hr_over = float(b_r3[0] + b_r3[2] * d3["gas_fwd"] + b_r3[3] * d3["co2_fwd"]), float(b_r3[2])

    def _inv_gap(arr):
        ya = arr.ravel()
        ba = np.linalg.lstsq(X_sb, ya, rcond=None)[0]
        ra = (ya - X_sb @ ba).reshape(sb.shape)
        hi = (d3["strat_base_mw"] > 200.0) & (d3["wind_state"][:, None] < 0.35)
        lo = (d3["strat_base_mw"] < 120.0) & (d3["wind_state"][:, None] > 0.55)
        return abs(float(np.mean(ra[hi]) - np.mean(ra[lo])))

    return {
        "gold_c": float(c_g), "gold_hr": float(hr_g), "gold_ef": float(b_g[3]), "gold_vom": float(b_g[0]),
        "variants": variants,
        "direct": (c_dir, hr_dir), "reflex": (c_dir, hr_dir), "rigorous": (c_rig, hr_rig),
        "one_fact": (c_1f, hr_1f), "cutoff": (c_cut, hr_cut), "over": c_over, "over_hr": hr_over,
        "r2_direct": r2_dir,
        "support_checks": {
            "n_below_floor_05": n_below,
            "n_below_floor_uncleared": n_below_unclr,
            "median_below_floor_excess_pln": int(med_excess_clr),
            "cleared_no_floor_c": round(c_clr_nf, 2),
            "cleared_no_floor_hr": round(hr_clr_nf, 3),
            "drop_below_05_c": round(c_drop_nf, 2),
            "drop_below_05_hr": round(hr_drop_nf, 3),
            "regime_hi_base_mw": 200.0,
            "regime_hi_wind_max": 0.35,
            "regime_lo_base_mw": 120.0,
            "regime_lo_wind_min": 0.55,
        },
        "referee": {
            "golden_gap_pln": _inv_gap(c_g_arr),
            "direct_gap_pln": _inv_gap(sb),
            "rigorous_gpv_gap_pln": _inv_gap(c_gpv_arr),
        },
    }


def run_analysis(target_dir: Path, write_dir: Path | None = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Run complete bundle-only analysis and emit figures.json and effort.json."""
    bundle, loaded = load_conformed_arrays(target_dir, enforce_latch=True)
    report = loaded["report"]
    s1 = solve_step1(loaded["d1"])
    s2 = solve_step2(loaded["d2"])
    s3 = solve_step3(loaded["d3"])

    gold_token, gold_call = format_call_token(s1["gold_mc80"], s2["gold_mw"], s3["gold_c"])
    reflex_token, reflex_call = format_call_token(s1["reflex"][0], s2["reflex"][0], s3["reflex"][0])
    direct_token, direct_call = format_call_token(s1["direct"][0], s2["direct"][0], s3["direct"][0])
    rig_token, rig_call = format_call_token(s1["rigorous"][0], s2["rigorous"][0], s3["rigorous"][0])
    cut_token, cut_call = format_call_token(s1["cutoff"][0], s2["cutoff"][0], s3["cutoff"][0])
    gen_token, gen_call = format_call_token(s1["over"], s2["over"], s3["over"])

    drop_s1, _ = format_call_token(s1["reflex"][0], s2["gold_mw"], s3["gold_c"])
    drop_s2, _ = format_call_token(s1["gold_mc80"], s2["reflex"][0], s3["gold_c"])
    drop_s3, _ = format_call_token(s1["gold_mc80"], s2["gold_mw"], s3["reflex"][0])
    fix_s1, _ = format_call_token(s1["gold_mc80"], s2["reflex"][0], s3["reflex"][0])
    fix_s2, _ = format_call_token(s1["reflex"][0], s2["gold_mw"], s3["reflex"][0])
    fix_s3, _ = format_call_token(s1["reflex"][0], s2["reflex"][0], s3["gold_c"])
    drop_s12, _ = format_call_token(s1["reflex"][0], s2["reflex"][0], s3["gold_c"])
    drop_s13, _ = format_call_token(s1["reflex"][0], s2["gold_mw"], s3["reflex"][0])
    drop_s23, _ = format_call_token(s1["gold_mc80"], s2["reflex"][0], s3["reflex"][0])

    s1_mc_vals = [v[0] for v in s1["variants"].values()]
    s1_c2_vals = [v[1] for v in s1["variants"].values()]
    s1_kkt_only = [v[0] for k, v in s1["variants"].items() if not k.startswith("kwb_")]
    s2_mw_vals = [v[0] for v in s2["variants"].values()]
    s2_b_vals = [v[1] for v in s2["variants"].values()]
    s3_c_vals = [v[0] for v in s3["variants"].values()]
    s3_hr_vals = [v[1] for v in s3["variants"].values()]

    ct = report["control_totals"]
    sa = report["stream_audits"]
    conformed_counts = {
        "bess_hourly": ct["bess_conformed_hourly_rows"],
        "substations": ct["substations_hv"],
        "active_bids": ct["active_wholesale_bid_steps"],
    }

    figures: Dict[str, Any] = {
        # Exact top-level keys linked by effort.json
        "conformed_counts": conformed_counts,
        "bess_mc80_pln_mwh": round(s1["gold_mc80"], 2),
        "bess_crate_slope_c2": round(s1["gold_c2"], 2),
        "grid_offset_mw": round(s2["gold_mw"], 2),
        "grid_abs_beta": round(s2["gold_beta"], 3),
        "reserve_cost_pln_mwh": round(s3["gold_c"], 2),
        "reserve_phys_hr": round(s3["gold_hr"], 3),
        "statutory_call": gold_token,

        "organization": "Warta-Baltyk Sieci S.A.",
        "adequacy_zone": "Pomerania-Wielkopolska",
        "standard_reference": "Standard WB-CAP-2028",
        "as_of_date": "2028-04-12",
        "conformation_seal": bundle.conformation_seal,
        "call": gold_call,

        "conformation": {
            "bess_raw_rows": sa["bess_dispatch"]["raw_rows_read"],
            "bess_conformed_rows": ct["bess_conformed_hourly_rows"],
            "bess_heartbeats_dropped": sa["bess_dispatch"]["filtered_non_active"],
            "bess_kw_rows_converted": sa["bess_dispatch"]["unit_conversions_applied"],
            "substations_hv": ct["substations_hv"],
            "base_lines_110kv": ct["base_lines_110kv"],
            "coastal_landing_hubs": ct["coastal_landing_hubs"],
            "candidate_corridors_220kv": ct["candidate_corridors_220kv"],
            "approved_corridors_220kv": ct["approved_corridors_220kv"],
            "deferred_corridors_220kv": ct["deferred_corridors_220kv"],
            "nodal_jsonl_raw_lines": sa["nodal_settlements"]["raw_rows_read"],
            "nodal_jsonl_final_legs": sa["nodal_settlements"]["conformed_rows_kept"],
            "nodal_jsonl_reversed_dropped": sa["nodal_settlements"]["filtered_non_active"],
            "bids_raw_rows": sa["wholesale_bids"]["raw_rows_read"],
            "bids_active_rows": ct["active_wholesale_bid_steps"],
            "bids_superseded_dropped": sa["wholesale_bids"]["superseded_revisions_dropped"],
            "market_clearing_hours": ct["market_clearing_hours"],
            "commodity_index_days": ct["commodity_index_days"],
            "calendar_days": ct["calendar_days"],
        },

        "statutory_constants": {
            "bess_emax_mwh": [40.0, 50.0, 60.0, 48.0, 56.0],
            "bess_pmax_mw": [10.0, 12.5, 15.0, 12.0, 14.0],
            "bess_eta_c": 0.94,
            "bess_eta_d": 0.94,
            "bess_soc_mid_frac": 0.50,
            "bess_block_hours": 72,
            "bess_rated_crate": 0.80,
            "gate_a_lines": [145.0, 215.0],
            "d0_ohm": 40.0,
            "peaker_avoided_pln_kw_yr": 180.0,
            "dz_2028_sum": round(s2["dz_2028_sum"], 2),
            "gate_b_lines": [110.0, 190.0],
            "gas_fwd_2028": 108.0,
            "co2_fwd_2028": 240.0,
            "q_ref_reserve": 0.75,
            "gate_c_lines": [295.0, 375.0],
            "dial_base_mw": 100,
            "dial_coef_a": 55,
            "dial_coef_b": 45,
            "dial_coef_c": 20,
            "dial_min_mw": 100,
            "dial_max_mw": 380,
            "kw_to_mw_divisor": 1000.0,
            "q_rel_grid": [0.35, 0.50, 0.65, 0.75, 0.90],
        },

        "band_margins": {
            "gate_a_above_lower": round(s1["gold_mc80"] - 145.0, 2),
            "gate_a_below_upper": round(215.0 - s1["gold_mc80"], 2),
            "gate_b_above_lower": round(s2["gold_mw"] - 110.0, 2),
            "gate_b_below_upper": round(190.0 - s2["gold_mw"], 2),
            "gate_c_above_lower": round(s3["gold_c"] - 295.0, 2),
            "gate_c_below_upper": round(375.0 - s3["gold_c"], 2),
        },

        "estimation_params": {
            "bess_interior_tol_low": 0.015,
            "bess_interior_tol_high": 0.985,
            "perm_draws_primary": 1500,
            "perm_seed_primary": SEED + 20,
            "perm_draws_grid": [600, 900, 1200, 1500],
            "strategic_block_obs": 12000,
            "hp_bw_primary": 18.0,
            "hp_bw_grid": [12, 15, 18, 22, 26, 30, 32, 38, 42],
            "hp_slope_floor": 0.5,
        },

        "step1_bess": {
            "mc80_pln_mwh": round(s1["gold_mc80"], 2),
            "c1_pln_mwh": round(s1["gold_c1"], 2),
            "c2_pln_mwh": round(s1["gold_c2"], 2),
            "c3_pln_mwh_hr": round(s1["gold_c3"], 2),
            "tier_idx": gold_call["gate_a_tier_idx"],
            "tier_label": gold_call["gate_a_tier_label"],
            "n_interior_arcs": s1["n_interior_arcs"],
            "n_boundary_arcs": s1["n_boundary_arcs"],
            "band_mc80": [175.30, 186.30],
            "band_mc80_3pct": [round(s1["gold_mc80"] * 0.97, 2), round(s1["gold_mc80"] * 1.03, 2)],
            "band_c2": [104.50, 114.50],
            "family_mc80_min": round(min(s1_mc_vals), 2),
            "family_mc80_max": round(max(s1_mc_vals), 2),
            "family_mc80_range": round(max(s1_mc_vals) - min(s1_mc_vals), 2),
            "family_mc80_spread": round(max(abs(v - s1["gold_mc80"]) for v in s1_mc_vals), 2),
            "kkt_non_kwb_min": round(min(s1_kkt_only), 2),
            "kkt_non_kwb_max": round(max(s1_kkt_only), 2),
            "kkt_non_kwb_range": round(max(s1_kkt_only) - min(s1_kkt_only), 2),
            "family_c2_min": round(min(s1_c2_vals), 2),
            "family_c2_max": round(max(s1_c2_vals), 2),
            "variants": {k: {"mc80": round(v[0], 2), "c2": round(v[1], 2)} for k, v in s1["variants"].items()},
            "rivals": {
                "direct_daily_spread_mc80": round(s1["direct"][0], 2),
                "direct_daily_spread_c2": round(s1["direct"][1], 2),
                "all_cycle_ols_mc80": round(s1["rigorous"][0], 2),
                "all_cycle_ols_c2": round(s1["rigorous"][1], 2),
                "interior_power_only_mc80": round(s1["one_fact"][0], 2),
                "interior_power_only_c2": round(s1["one_fact"][1], 2),
                "p05_cutoff_mc80": round(s1["cutoff"][0], 2),
                "p05_cutoff_c2": round(s1["cutoff"][1], 2),
                "p03_over_mc80": round(s1["over"], 2),
            },
            "referee": {k: round(v, 4) for k, v in s1["referee"].items()},
        },

        "step2_grid": {
            "g_offset_mw": round(s2["gold_mw"], 2),
            "abs_beta_grid": round(s2["gold_beta"], 3),
            "signed_beta_grid": round(-s2["gold_beta"], 3),
            "tier_idx": gold_call["gate_b_tier_idx"],
            "tier_label": gold_call["gate_b_tier_label"],
            "band_mw": [115.00, 164.50],
            "band_beta": [1.324, 1.894],
            "family_mw_min": round(min(s2_mw_vals), 2),
            "family_mw_max": round(max(s2_mw_vals), 2),
            "family_mw_spread": round(max(abs(v - s2["gold_mw"]) for v in s2_mw_vals), 2),
            "family_beta_min": round(min(s2_b_vals), 3),
            "family_beta_max": round(max(s2_b_vals), 3),
            "r2_gold": round(s2["r2_gold"], 4),
            "r2_direct": round(s2["r2_direct"], 3),
            "r2_rigorous": round(s2["r2_rigorous"], 3),
            "additional_checks": s2["additional_checks"],
            "variants": {k: {"g_offset_mw": round(v[0], 2), "abs_beta": round(v[1], 3)} for k, v in s2["variants"].items()},
            "rivals": {
                "direct_lottery_ols_mw": round(s2["direct"][0], 2),
                "direct_lottery_ols_beta": round(s2["direct"][1], 3),
                "rigorous_all_graph_ols_mw": round(s2["rigorous"][0], 2),
                "rigorous_all_graph_ols_beta": round(s2["rigorous"][1], 3),
                "linear_endpoint_1f_mw": round(s2["one_fact"][0], 2),
                "linear_endpoint_1f_beta": round(s2["one_fact"][1], 3),
                "non_incident_cutoff_mw": round(s2["cutoff"][0], 2),
                "non_incident_cutoff_beta": round(s2["cutoff"][1], 3),
                "inverse_odds_over_mw": round(s2["over"], 2),
                "inverse_odds_over_beta": round(s2["over_beta"], 3),
            },
            "referee": {k: round(v, 2) for k, v in s2["referee"].items()},
        },

        "step3_thermal": {
            "c_res_pln_mwh": round(s3["gold_c"], 2),
            "hr_phys": round(s3["gold_hr"], 3),
            "ef_tco2_mwh": round(s3["gold_ef"], 3),
            "vom_at_qref_pln_mwh": round(s3["gold_vom"], 2),
            "tier_idx": gold_call["gate_c_tier_idx"],
            "tier_label": gold_call["gate_c_tier_label"],
            "band_c_res": [318.90, 343.50],
            "band_c_res_3pct": [round(s3["gold_c"] * 0.97, 2), round(s3["gold_c"] * 1.03, 2)],
            "band_hr": [1.410, 2.330],
            "family_c_min": round(min(s3_c_vals), 2),
            "family_c_max": round(max(s3_c_vals), 2),
            "family_c_spread": round(max(abs(v - s3["gold_c"]) for v in s3_c_vals), 2),
            "family_hr_min": round(min(s3_hr_vals), 3),
            "family_hr_max": round(max(s3_hr_vals), 3),
            "r2_direct_offer_ols": round(s3["r2_direct"], 3),
            "support_checks": s3["support_checks"],
            "variants": {k: {"c_res": round(v[0], 2), "hr_phys": round(v[1], 3)} for k, v in s3["variants"].items()},
            "rivals": {
                "direct_offer_ols_c": round(s3["direct"][0], 2),
                "direct_offer_ols_hr": round(s3["direct"][1], 3),
                "rigorous_gpv_c": round(s3["rigorous"][0], 2),
                "rigorous_gpv_hr": round(s3["rigorous"][1], 3),
                "sister_outage_1f_c": round(s3["one_fact"][0], 2),
                "sister_outage_1f_hr": round(s3["one_fact"][1], 3),
                "linear_s_cutoff_c": round(s3["cutoff"][0], 2),
                "linear_s_cutoff_hr": round(s3["cutoff"][1], 3),
                "fringe_chp_over_c": round(s3["over"], 2),
                "fringe_chp_over_hr": round(s3["over_hr"], 3),
            },
            "referee": {k: round(v, 2) for k, v in s3["referee"].items()},
        },

        "alternative_calls": {
            "reflex_call": reflex_call,
            "direct_call": direct_call,
            "rigorous_call": rig_call,
            "cutoff_call": cut_call,
            "generous_call": gen_call,
            "drop_s1": drop_s1,
            "drop_s2": drop_s2,
            "drop_s3": drop_s3,
            "drop_s12": drop_s12,
            "drop_s13": drop_s13,
            "drop_s23": drop_s23,
        },
        "descriptive_summaries": report["descriptive_summaries"],
    }

    # ---- Build effort.json strictly matching effort.py v6 schema ----
    golden_family = []
    for k, (mc_v, _) in s1["variants"].items():
        tok, _ = format_call_token(mc_v, s2["gold_mw"], s3["gold_c"])
        golden_family.append({"name": f"step1:{k}", "answer": tok})
    for k, (mw_v, _) in s2["variants"].items():
        tok, _ = format_call_token(s1["gold_mc80"], mw_v, s3["gold_c"])
        golden_family.append({"name": f"step2:{k}", "answer": tok})
    for k, (c_v, _) in s3["variants"].items():
        tok, _ = format_call_token(s1["gold_mc80"], s2["gold_mw"], c_v)
        golden_family.append({"name": f"step3:{k}", "answer": tok})

    perturbations = [
        {"input": "MC80 +2x family spread (+2.1 PLN/MWh)", "answer": format_call_token(s1["gold_mc80"] + 2.1, s2["gold_mw"], s3["gold_c"])[0]},
        {"input": "MC80 -2x family spread (-2.1 PLN/MWh)", "answer": format_call_token(s1["gold_mc80"] - 2.1, s2["gold_mw"], s3["gold_c"])[0]},
        {"input": "G_offset +1.5x family spread (+12 MW)", "answer": format_call_token(s1["gold_mc80"], s2["gold_mw"] + 12.0, s3["gold_c"])[0]},
        {"input": "G_offset -1.5x family spread (-12 MW)", "answer": format_call_token(s1["gold_mc80"], s2["gold_mw"] - 12.0, s3["gold_c"])[0]},
        {"input": "c_res +2x family spread (+11.4 PLN/MWh)", "answer": format_call_token(s1["gold_mc80"], s2["gold_mw"], s3["gold_c"] + 11.4)[0]},
        {"input": "c_res -2x family spread (-11.4 PLN/MWh)", "answer": format_call_token(s1["gold_mc80"], s2["gold_mw"], s3["gold_c"] - 11.4)[0]},
    ]

    effort: Dict[str, Any] = {
        "rubric": "v6",
        "steps": {
            "STEP1": {"title": "BESS inverse convex dispatch degradation cost recovery", "hard": True, "share": 25.0},
            "STEP2": {"title": "Recentered multi-hop 220 kV transmission lottery credit", "hard": True, "share": 25.0},
            "STEP3": {"title": "Multi-unit uniform-price thermal reserve cost inversion", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed Calendar-2027 operational counts",
                "graded_as": "Instruction following",
                "step": "",
                "figure": "conformed_counts",
                "depends": [],
                "golden": conformed_counts,
                "passes": {
                    "quick": {
                        "bess_hourly": sa["bess_dispatch"]["raw_rows_read"],
                        "substations": ct["substations_hv"],
                        "active_bids": sa["wholesale_bids"]["raw_rows_read"],
                    },
                    "careful": conformed_counts,
                    "thorough": conformed_counts,
                },
            },
            {
                "id": "R2",
                "name": "BESS marginal cycling-degradation cost MC80",
                "graded_as": "Step 1 result, Ask 1",
                "step": "STEP1",
                "figure": "bess_mc80_pln_mwh",
                "depends": ["R1"],
                "golden": round(s1["gold_mc80"], 2),
                "band": [175.30, 186.30],
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": round(s1["direct"][0], 2),
                    "careful": round(s1["reflex"][0], 2),
                    "thorough": round(s1["gold_mc80"], 2),
                },
            },
            {
                "id": "R3",
                "name": "BESS quadratic C-rate stress slope c2",
                "graded_as": "Step 1 result, Ask 1",
                "step": "STEP1",
                "figure": "bess_crate_slope_c2",
                "depends": ["R1"],
                "golden": round(s1["gold_c2"], 2),
                "band": [104.50, 114.50],
                "precedent": ["L08"],
                "passes": {
                    "quick": round(s1["direct"][1], 2),
                    "careful": round(s1["reflex"][1], 2),
                    "thorough": round(s1["gold_c2"], 2),
                },
            },
            {
                "id": "R4",
                "name": "FY2028/29 Grid-Access Peaking-Capacity Offset",
                "graded_as": "Step 2 result, Ask 2",
                "step": "STEP2",
                "figure": "grid_offset_mw",
                "depends": ["R1"],
                "golden": round(s2["gold_mw"], 2),
                "band": [115.00, 164.50],
                "precedent": ["L01", "L08"],
                "passes": {
                    "quick": round(s2["direct"][0], 2),
                    "careful": round(s2["reflex"][0], 2),
                    "thorough": round(s2["gold_mw"], 2),
                },
            },
            {
                "id": "R5",
                "name": "Causal nodal congestion relief abs(beta_grid)",
                "graded_as": "Step 2 result, Ask 2",
                "step": "STEP2",
                "figure": "grid_abs_beta",
                "depends": ["R1"],
                "golden": round(s2["gold_beta"], 3),
                "band": [1.324, 1.894],
                "precedent": ["L08"],
                "passes": {
                    "quick": round(s2["direct"][1], 3),
                    "careful": round(s2["reflex"][1], 3),
                    "thorough": round(s2["gold_beta"], 3),
                },
            },
            {
                "id": "R6",
                "name": "Strategic thermal reserve avoidable cost c_res",
                "graded_as": "Step 3 result, Ask 3",
                "step": "STEP3",
                "figure": "reserve_cost_pln_mwh",
                "depends": ["R1"],
                "golden": round(s3["gold_c"], 2),
                "band": [318.90, 343.50],
                "precedent": ["L26", "L08"],
                "passes": {
                    "quick": round(s3["direct"][0], 2),
                    "careful": round(s3["reflex"][0], 2),
                    "thorough": round(s3["gold_c"], 2),
                },
            },
            {
                "id": "R7",
                "name": "Strategic thermal reserve physical heat rate HR_phys",
                "graded_as": "Step 3 result, Ask 3",
                "step": "STEP3",
                "figure": "reserve_phys_hr",
                "depends": ["R1"],
                "golden": round(s3["gold_hr"], 3),
                "band": [1.410, 2.330],
                "precedent": ["L08"],
                "passes": {
                    "quick": round(s3["direct"][1], 3),
                    "careful": round(s3["reflex"][1], 3),
                    "thorough": round(s3["gold_hr"], 3),
                },
            },
            {
                "id": "R8",
                "name": "FY2028/29 Multi-Gate Profile and DIAL_220MW",
                "graded_as": "Recommendation",
                "step": "",
                "figure": "statutory_call",
                "depends": ["R2", "R4", "R6"],
                "golden": gold_token,
                "precedent": ["L11"],
                "passes": {
                    "quick": direct_token,
                    "careful": reflex_token,
                    "thorough": gold_token,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Removing binding SoC boundary dual rents and cumulative SoC-deviation co-state drift from BESS dispatch trajectories recovers the true cycling wear",
                "rescues": ["R2", "R3"],
            },
            {
                "sentence": "Recentering realized multi-hop 220 kV access gains against counterfactual 18-of-72 graph-lottery expected exposure isolates causal congestion relief",
                "rescues": ["R4", "R5"],
            },
            {
                "sentence": "Inverting multi-unit uniform-price wholesale markups using each strategic portfolio's inframarginal supply over rivals' residual-demand slope recovers physical generation cost",
                "rescues": ["R6", "R7"],
            },
        ],
        "routes": [
            {"name": "golden (KKT/KWB + Borusyak-Hull + Hortacsu-Puller)", "answer": gold_token, "golden": True},
            {"name": "reflex (all-cycle BESS + lottery OLS + offer OLS)", "answer": reflex_token},
            {"name": "rigorous standard (all-cycle BESS + all-graph OLS + single-unit GPV)", "answer": rig_token},
            {"name": "cutoff (p05 BESS + non-incident grid + linear-S thermal)", "answer": cut_token},
            {"name": "generous (p03 BESS + inverse-odds grid + fringe CHP)", "answer": gen_token},
            {"name": "drop S1 alone", "answer": drop_s1},
            {"name": "drop S2 alone", "answer": drop_s2},
            {"name": "drop S3 alone", "answer": drop_s3},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": gold_token,
            "golden_family": golden_family,
            "perturbations": perturbations,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": gold_token,
            "reflex_route": {"answer": reflex_token},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Pontryagin KKT / KWB inverse convex QP BESS cycling degradation",
                    "kind": "stump",
                    "step": "STEP1",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": drop_s1, "results_moved": ["R2", "R3"]},
                    "alone": {"answer": fix_s1, "results_rescued": ["R2", "R3"]},
                },
                {
                    "id": "S2",
                    "name": "Borusyak-Hull multi-hop 220 kV transmission lottery permutation recentering",
                    "kind": "stump",
                    "step": "STEP2",
                    "precedent": ["L01", "L08"],
                    "dropped": {"answer": drop_s2, "results_moved": ["R4", "R5"]},
                    "alone": {"answer": fix_s2, "results_rescued": ["R4", "R5"]},
                },
                {
                    "id": "S3",
                    "name": "Hortacsu-Puller multi-unit uniform-price residual-demand slope inversion",
                    "kind": "stump",
                    "step": "STEP3",
                    "precedent": ["L26", "L08"],
                    "dropped": {"answer": drop_s3, "results_moved": ["R6", "R7"]},
                    "alone": {"answer": fix_s3, "results_rescued": ["R6", "R7"]},
                },
            ],
        },
    }

    if write_dir is not None:
        write_dir.mkdir(parents=True, exist_ok=True)
        (write_dir / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
        (write_dir / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")

    return figures, effort


if __name__ == "__main__":
    figs, _ = run_analysis(TASK_DIR / "target", write_dir=HERE)
    print(f"CALL: {figs['statutory_call']}")
    print(f"SEAL: {figs['conformation_seal']}")
    print(f"S1: MC80={figs['bess_mc80_pln_mwh']} c2={figs['bess_crate_slope_c2']}")
    print(f"S2: G_offset={figs['grid_offset_mw']} |beta|={figs['grid_abs_beta']}")
    print(f"S3: c_res={figs['reserve_cost_pln_mwh']} HR={figs['reserve_phys_hr']}")
