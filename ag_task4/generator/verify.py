#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/verify.py -- 100% independent zero-shared-code verifier.

Reads ONLY target.zip, golden.zip, and submission.md from raw zipped bytes (imports ZERO modules from
generator/) and independently recomputes all six structural estimates, the welfare schedule across all
eight statutory tiers, the optimal surcharge dial (CZK 30 per cubic meter), and verifies agreement with
golden CSV, golden XLSX formulas, and submission.md.
"""
import csv
import io
import json
import os
import re
import sqlite3
import tempfile
import zipfile
import numpy as np
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))


def _fcz(s):
    return float(s.strip().replace(",", "."))


def recompute_step1(zf, params):
    dir_obj = json.loads(zf.read("vltava_service_block_directory.json").decode("utf-8"))
    cls_map = {b["block_id"]: (1 if b["customer_class"] == "COMMERCIAL" else 0) for b in dir_obj["blocks"]}

    rows_by_blk = {}
    txt = zf.read("vltava_service_block_billing_panel.csv").decode("utf-8")
    for r in csv.DictReader(io.StringIO(txt), delimiter=";"):
        bid = r["block_id"]
        yr = int(r["fiscal_year"])
        s = _fcz(r["surcharge_reported"])
        if r["tariff_unit"].strip() == "CZK/1000m3":
            s /= 1000.0
        y = _fcz(r["annual_draw_m3_per_conn"])
        w = _fcz(r["cooling_degree_idx"])
        rows_by_blk.setdefault(bid, {})[yr] = (s, y, w)

    years = [2021, 2022, 2023, 2024, 2025]
    bids = sorted(rows_by_blk.keys())
    assert len(bids) == 4800

    res_idx = [i for i, b in enumerate(bids) if cls_map[b] == 0]
    comm_idx = [i for i, b in enumerate(bids) if cls_map[b] == 1]

    def fod_gmm2(group_idx):
        n = len(group_idx)
        T = 5
        X = np.zeros((n, T))
        Y = np.zeros((n, T))
        W = np.zeros((n, T))
        for k, bi in enumerate(group_idx):
            d = rows_by_blk[bids[bi]]
            for t, yr in enumerate(years):
                X[k, t], Y[k, t], W[k, t] = d[yr]
        # Year-demean inside class
        Xd = X - X.mean(axis=0, keepdims=True)
        Yd = Y - Y.mean(axis=0, keepdims=True)
        Wd = W - W.mean(axis=0, keepdims=True)
        # Forward orthogonal deviations for t=0..3
        F_X = np.zeros((n, T - 1))
        F_Y = np.zeros((n, T - 1))
        F_W = np.zeros((n, T - 1))
        for t in range(T - 1):
            m = T - 1 - t
            scale = np.sqrt(m / (m + 1.0))
            F_X[:, t] = scale * (Xd[:, t] - Xd[:, t + 1:].mean(axis=1))
            F_Y[:, t] = scale * (Yd[:, t] - Yd[:, t + 1:].mean(axis=1))
            F_W[:, t] = scale * (Wd[:, t] - Wd[:, t + 1:].mean(axis=1))
        # Block-diagonal predetermined instruments: for eq t, lags Xd[:, 0..t] plus F_W[:, t]
        Z_list = []
        y_list = []
        R_list = []
        tot_z = sum(t + 2 for t in range(T - 1))
        for t in range(T - 1):
            col0 = sum(s + 2 for s in range(t))
            Zt = np.zeros((n, tot_z))
            for s in range(t + 1):
                Zt[:, col0 + s] = Xd[:, s]
            Zt[:, col0 + t + 1] = F_W[:, t]
            Z_list.append(Zt)
            y_list.append(F_Y[:, t])
            R_list.append(np.column_stack([F_X[:, t], F_W[:, t]]))
        # Two-step GMM
        H = sum((Zt.T @ Rt) for Zt, Rt in zip(Z_list, R_list)) / n
        hy = sum((Zt.T @ yt) for Zt, yt in zip(Z_list, y_list)) / n
        W1 = np.linalg.inv(sum((Zt.T @ Zt) for Zt in Z_list) / n)
        b1 = np.linalg.solve(H.T @ W1 @ H, H.T @ W1 @ hy)
        g_i = np.zeros((n, tot_z))
        for Zt, Rt, yt in zip(Z_list, R_list, y_list):
            et = yt - Rt @ b1
            g_i += Zt * et[:, None]
        S = (g_i.T @ g_i) / n
        W2 = np.linalg.inv(S)
        b2 = np.linalg.solve(H.T @ W2 @ H, H.T @ W2 @ hy)
        return float(-b2[0])

    b_res = fod_gmm2(res_idx)
    b_comm = fod_gmm2(comm_idx)
    w_res = float(params["metropolitan_connection_weights"]["residential_share"])
    w_comm = float(params["metropolitan_connection_weights"]["commercial_share"])
    return w_res * b_res + w_comm * b_comm, b_comm


def recompute_step2(zf, params):
    rec = {}
    csv_txt = zf.read("parcel_stormwater_retrofits.csv").decode("utf-8")
    for r in csv.DictReader(io.StringIO(csv_txt)):
        pid = r["cadastral_parcel_id"].strip().upper()
        rec[pid] = {
            "core": float(r["is_historic_core"]),
            "A": float(r["retrofit_spend_kczk_ha"]),
            "Y": float(r["storm_flood_loss_2025_kczk_ha"]),
            "X": [
                float(r["impervious_idx"]), float(r["slope_idx"]), float(r["elevation_idx"]),
                float(r["building_age_idx"]), float(r["density_idx"]),
            ],
        }
    tsv_txt = zf.read("legacy_pipe_utility_archive.tsv").decode("utf-8")
    for r in csv.DictReader(io.StringIO(tsv_txt), delimiter="\t"):
        pid = r["cadastral_parcel_id"].strip().upper()
        rec[pid]["Z1"] = float(r["clay_main_break_index"])
        rec[pid]["Z2"] = float(r["street_excavation_permit_index"])

    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
        tf.write(zf.read("dry_weather_subsidence_log.sqlite"))
        tmp_db = tf.name
    try:
        conn = sqlite3.connect(tmp_db)
        for pid, w1, w2 in conn.execute(
            "SELECT cadastral_parcel_id, dry_season_surface_settling_index, dry_season_cellar_dampness_index "
            "FROM dry_season_parcel_incidents"
        ):
            p_up = pid.strip().upper()
            rec[p_up]["W1"] = float(w1)
            rec[p_up]["W2"] = float(w2)
        conn.close()
    finally:
        os.remove(tmp_db)

    pids = sorted(rec.keys())
    N = len(pids)
    assert N == 22000
    core_v = np.array([rec[p]["core"] for p in pids])
    A = np.array([rec[p]["A"] for p in pids])
    Y = np.array([rec[p]["Y"] for p in pids])
    X = np.array([rec[p]["X"] for p in pids])
    Z1 = np.array([rec[p]["Z1"] for p in pids])
    Z2 = np.array([rec[p]["Z2"] for p in pids])
    Wavg = 0.5 * (np.array([rec[p]["W1"] for p in pids]) + np.array([rec[p]["W2"] for p in pids]))

    Xb = np.column_stack([np.ones(N), A, A * core_v, core_v, X])
    End = np.column_stack([Xb, Wavg])
    Ins = np.column_stack([Xb, Z1, Z2])

    # 2-step GMM
    PzEnd = Ins @ np.linalg.lstsq(Ins, End, rcond=None)[0]
    c1 = np.linalg.lstsq(PzEnd, Y, rcond=None)[0]
    e1 = Y - End @ c1
    g = Ins * e1[:, None]
    Wopt = np.linalg.inv((g.T @ g) / N)
    H = (Ins.T @ End) / N
    hy = (Ins.T @ Y) / N
    c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)

    b_outer = float(-c2[1])
    b_core = float(-(c2[1] + c2[2]))
    w_out = float(params["stormwater_program_parcel_weights"]["outer_metropolitan_share"])
    w_cor = float(params["stormwater_program_parcel_weights"]["historic_core_share"])
    return w_out * b_outer + w_cor * b_core, b_core


def recompute_step3(zf):
    wb = openpyxl.load_workbook(io.BytesIO(zf.read("bulk_water_market_monthly.xlsx")), data_only=True)
    ws = wb["Wholesale_Clearing_Prices"]
    p_map, q_map = {}, {}
    nodes_set, ym_set = set(), set()
    for row in ws.iter_rows(min_row=7, values_only=True):
        if row[0]:
            nid, ym = str(row[0]), str(row[1])
            nodes_set.add(nid)
            ym_set.add(ym)
            p_map[(nid, ym)] = float(row[2])
            q_map[(nid, ym)] = float(row[3])
    nodes = sorted(nodes_set)
    yms = sorted(ym_set)
    R, T = len(nodes), len(yms)
    assert R == 24 and T == 240

    w_map, v_map, s_map = {}, {}, {}
    tsv_txt = zf.read("basin_hydrology_components_monthly.tsv").decode("utf-8")
    for r in csv.DictReader(io.StringIO(tsv_txt), delimiter="\t"):
        key = (r["node_id"], r["year_month"])
        w_map[key] = float(r["surface_runoff_anomaly_mm3"])
        v_map[key] = float(r["interbasin_transfer_anomaly_mm3"])
        s_map[key] = float(r["aquifer_yield_anomaly_mm3"])

    P = np.zeros((R, T))
    Q = np.zeros((R, T))
    W = np.zeros((R, T))
    V = np.zeros((R, T))
    S = np.zeros((R, T))
    for ri, nid in enumerate(nodes):
        for ti, ym in enumerate(yms):
            P[ri, ti] = p_map[(nid, ym)]
            Q[ri, ti] = q_map[(nid, ym)]
            W[ri, ti] = w_map[(nid, ym)]
            V[ri, ti] = v_map[(nid, ym)]
            S[ri, ti] = s_map[(nid, ym)]

    def demean_nm(A):
        out = A - A.mean(axis=1, keepdims=True)
        for m in range(12):
            out[:, m::12] -= out[:, m::12].mean()
        return out

    Pd, Qd, Wd, Vd, Sd = [demean_nm(M) for M in (P, Q, W, V, S)]

    # Hansen-Singleton Newey-West HAC (L=3) Euler GMM: P_t = gamma * Q_t + delta * P_{t+1} + u_t
    y = Pd[:, :-1].ravel()
    X = np.column_stack([Qd[:, :-1].ravel(), Pd[:, 1:].ravel()])
    Z = np.column_stack([Wd[:, :-1].ravel(), Vd[:, :-1].ravel(), Sd[:, :-1].ravel()])
    n = len(y)
    Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
    c1 = np.linalg.lstsq(Xh, y, rcond=None)[0]
    e1 = (y - X @ c1).reshape(R, T - 1)
    Zr = Z.reshape(R, T - 1, 3)
    G = Zr * e1[:, :, None]
    # Bartlett NW(3) covariance
    Smat = np.einsum("rti,rtj->ij", G, G)
    L = 3
    for lag in range(1, L + 1):
        wt = 1.0 - lag / (L + 1.0)
        Gl = np.einsum("rti,rtj->ij", G[:, lag:, :], G[:, :-lag, :])
        Smat += wt * (Gl + Gl.T)
    Wopt = np.linalg.inv(Smat / n)
    H = (Z.T @ X) / n
    hy = (Z.T @ y) / n
    c2 = np.linalg.solve(H.T @ Wopt @ H, H.T @ Wopt @ hy)
    g_pos = float(-c2[0])
    delta = float(c2[1])
    return g_pos / (1.0 - delta), g_pos


def main():
    tz_path = os.path.join(TASK, "target.zip")
    gz_path = os.path.join(TASK, "golden.zip")
    sub_path = os.path.join(TASK, "submission.md")

    with zipfile.ZipFile(tz_path) as tz:
        params = json.loads(tz.read("vlmura_tariff_engineering_parameters.json").decode("utf-8"))
        b1, f1b = recompute_step1(tz, params)
        b2, f2b = recompute_step2(tz, params)
        b3, f3b = recompute_step3(tz)

    Q0 = float(params["baseline_metropolitan_draw_mm3_yr"])
    alpha = float(params["ring_fenced_stormwater_retrofit_share"])
    kappa = float(params["convex_retrofit_deployment_friction_czk_m_inv"])
    tiers = [int(t) for t in params["statutory_surcharge_tiers_czk_m3"]]

    w_by_tier = {}
    for tau in tiers:
        q_rem = max(Q0 - b1 * tau, 0.0)
        q_curt = Q0 - q_rem
        a_ret = alpha * tau * q_rem
        w = b3 * (q_curt / 12.0) * q_rem + (b2 - 1.0) * a_ret - 0.5 * kappa * (a_ret ** 2) - 0.5 * b1 * (tau ** 2)
        w_by_tier[tau] = w
    best_tau = max(tiers, key=lambda t: (w_by_tier[t], -t))
    assert best_tau == 30, f"Independent recompute chose {best_tau}, expected 30"

    # Cross-check golden.zip CSV and XLSX
    with zipfile.ZipFile(gz_path) as gz:
        g_csv = list(csv.DictReader(io.StringIO(gz.read("vltava_tariff_schedule.csv").decode("utf-8"))))
        assert len(g_csv) == 8
        for r in g_csv:
            tau = int(r["tariff_tier_czk_m3"])
            w_csv = float(r["net_annual_metropolitan_welfare_czk_m"])
            rel_err = abs(w_csv - w_by_tier[tau]) / max(abs(w_csv), 1.0)
            assert rel_err < 0.005, f"Tier {tau}: CSV {w_csv} vs indie {w_by_tier[tau]} (rel {rel_err:.4%})"
            assert (r["recommended_tier_flag"] == "RECOMMENDED") == (tau == best_tau)

        wb_g = openpyxl.load_workbook(io.BytesIO(gz.read("vltava_resilience_appraisal.xlsx")), data_only=False)
        wb_b1 = 0.70 * float(wb_g["Municipal Demand Panel"]["C6"].value) + 0.30 * float(wb_g["Municipal Demand Panel"]["C7"].value)
        wb_f1b = float(wb_g["Municipal Demand Panel"]["C7"].value)
        wb_b2 = 0.65 * float(wb_g["Stormwater Retrofit Valuation"]["C6"].value) + 0.35 * float(wb_g["Stormwater Retrofit Valuation"]["C7"].value)
        wb_f2b = float(wb_g["Stormwater Retrofit Valuation"]["C7"].value)
        wb_f3b = float(wb_g["Bulk-Water Scarcity Pricing"]["C6"].value)
        wb_delta = float(wb_g["Bulk-Water Scarcity Pricing"]["C7"].value)
        wb_b3 = wb_f3b / (1.0 - wb_delta)
        assert abs(wb_b1 - b1) < 0.005, f"b1 mismatch: {wb_b1} vs {b1}"
        assert abs(wb_f1b - f1b) < 0.005, f"f1b mismatch: {wb_f1b} vs {f1b}"
        assert abs(wb_b2 - b2) < 0.002, f"b2 mismatch: {wb_b2} vs {b2}"
        assert abs(wb_f2b - f2b) < 0.002, f"f2b mismatch: {wb_f2b} vs {f2b}"
        assert abs(wb_b3 - b3) < 0.025, f"b3 mismatch: {wb_b3} vs {b3}"
        assert abs(wb_f3b - f3b) < 0.005, f"f3b mismatch: {wb_f3b} vs {f3b}"
        # Exact algebraic check of golden CSV welfare against Charter formula evaluated on workbook structural estimates
        for r in g_csv:
            tau = int(r["tariff_tier_czk_m3"])
            q_r = max(Q0 - wb_b1 * tau, 0.0)
            a_r = alpha * tau * q_r
            w_exact = wb_b3 * (wb_b1 * tau / 12.0) * q_r + (wb_b2 - 1.0) * a_r - 0.5 * kappa * (a_r ** 2) - 0.5 * wb_b1 * (tau ** 2)
            assert abs(float(r["net_annual_metropolitan_welfare_czk_m"]) - w_exact) < 0.01

    # Cross-check submission.md carries exact independent figures and optimal tier
    sub_txt = open(sub_path, encoding="utf-8").read()
    for token in (
        "CZK 30 per cubic meter",
        f"{wb_b1:.3f}",
        f"{wb_f1b:.3f}",
        f"{wb_b2:.3f}",
        f"{wb_f2b:.3f}",
        f"{wb_b3:.3f}",
        f"{wb_f3b:.3f}",
    ):
        assert token in sub_txt, f"Figure {token!r} missing from submission.md"

    print(
        f"VERIFY PASS (independent zero-shared-code recompute): "
        f"b1={b1:.3f} (comm={f1b:.3f}), b2={b2:.3f} (core={f2b:.3f}), "
        f"b3={b3:.3f} (spot={f3b:.3f}), optimal dial=CZK {best_tau}/m3 (W=CZK {w_by_tier[30]:,.1f}M/yr)."
    )


if __name__ == "__main__":
    main()
