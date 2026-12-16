#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task4 (architecture v3).

Imports NOTHING from sim.py, pack.py, analysis.py, core.py, or deliver.py.
Reads ONLY the shipped bundle under ag_task4/target/, ag_task4/golden/,
ag_task4/submission.md, and ag_task4/prompt.txt; independently recomputes all
six graded spatial-equilibrium figures and the Plan P2-Standard call from raw
files; and reads back every shipped format (SQLite, CSV, XLSX, JSON, TSV, PDF, PPTX).
"""
import csv
import json
import math
import os
import re
import sqlite3
import subprocess
import sys

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import minimize
from scipy.special import logsumexp
from scipy.stats import norm

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")


def _verify_step1_from_sqlite():
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "deltalijn_mobility_network.sqlite"))
    c = conn.cursor()
    hubs = c.execute("SELECT hub_id, hub_cluster, commuters_daily_2025 FROM employment_hubs ORDER BY hub_id").fetchall()
    wards = c.execute("SELECT ward_id, ward_zone FROM residential_wards ORDER BY ward_id").fetchall()
    hmap = {r[0]: i for i, r in enumerate(hubs)}
    wmap = {r[0]: j for j, r in enumerate(wards)}
    M, J = len(hubs), len(wards)
    assert M == 48 and J == 30
    W = np.array([float(r[2]) for r in hubs])
    core_mask = np.array([r[1] == "CORE_RDH" for r in hubs])
    outer_mask = np.array([r[1] == "OUTER_POLDER_BRANCH" for r in wards])

    T = np.zeros((M, J))
    for hid, wid, cnt in c.execute("SELECT hub_id, ward_id, daily_commuters_2025 FROM commuting_od_flows_2025"):
        T[hmap[hid], wmap[wid]] = float(cnt)
    t25 = np.zeros((M, J))
    t30 = np.zeros((M, J))
    for hid, wid, a, b in c.execute("SELECT hub_id, ward_id, tau_peak_min_2025, tau_peak_min_2030 FROM peak_travel_times_2025_2030"):
        t25[hmap[hid], wmap[wid]] = float(a)
        t30[hmap[hid], wmap[wid]] = float(b)
    T22 = np.zeros((M, J))
    t22 = np.zeros((M, J))
    upg = np.zeros((M, J), dtype=bool)
    for hid, wid, cnt22, tm22, uflag in c.execute(
        "SELECT hub_id, ward_id, daily_commuters_2022, tau_peak_min_2022, upgraded_2022_2025 FROM historical_commuting_2022"
    ):
        T22[hmap[hid], wmap[wid]] = float(cnt22)
        t22[hmap[hid], wmap[wid]] = float(tm22)
        upg[hmap[hid], wmap[wid]] = bool(uflag)
    conn.close()
    assert np.allclose(T.sum(axis=1), W), "Hub totals mismatch"
    assert np.allclose(T22.sum(axis=1), W) and int(upg.sum()) == 352, "Historical 2022 hub totals or upgraded count mismatch"

    # Independent Gauss-Hermite LogNormal Mixed Logit (20 nodes, matching submission.md specification)
    gx, gw = np.polynomial.hermite.hermgauss(20)
    z_q, p_q = math.sqrt(2.0) * gx, gw / math.sqrt(math.pi)

    def obj_and_g(th):
        d = np.concatenate([[0.0], th[:J - 1]])
        mu = th[J - 1]
        s = math.exp(max(-4.0, min(2.0, th[J])))
        betas = np.exp(mu + s * z_q)
        u = d[None, None, :] - betas[:, None, None] * t25[None, :, :]
        lp = u - logsumexp(u, axis=-1, keepdims=True)
        pq = np.exp(lp)
        P = np.clip(np.tensordot(p_q, pq, axes=([0], [0])), 1e-15, 1.0)
        nll = -float(np.sum(T * np.log(P)))
        post = p_q[:, None, None] * pq * (T / P)[None, :, :]
        gu = post - post.sum(axis=-1, keepdims=True) * pq
        gd = -gu.sum(axis=(0, 1))[1:]
        gb = -np.sum(gu * (-t25[None, :, :]), axis=(1, 2))
        return nll, np.concatenate([gd, [np.sum(gb * betas), np.sum(gb * betas * (s * z_q))]])

    res = minimize(obj_and_g, np.concatenate([np.zeros(J - 1), [-2.6, 0.2]]), jac=True, method="BFGS")
    d_h = np.concatenate([[0.0], res.x[:J - 1]])
    betas_h = np.exp(res.x[J - 1] + math.exp(res.x[J]) * z_q)

    def probs(tmat):
        u = d_h[None, None, :] - betas_h[:, None, None] * tmat[None, :, :]
        return np.tensordot(p_q, np.exp(u - logsumexp(u, axis=-1, keepdims=True)), axes=([0], [0]))

    P22, P0, P1 = probs(t22), probs(t25), probs(t30)
    dT_obs = T - T22
    dT_hat = W[:, None] * (P0 - P22)
    rmse_upg = float(np.sqrt(np.mean((dT_hat[upg] - dT_obs[upg])**2)))
    assert rmse_upg < 45.0, f"Historical 2022-2025 upgraded-pair RMSE too high: {rmse_upg:.2f}"
    gain_k = float((W[core_mask, None] * P1[np.ix_(core_mask, outer_mask)]).sum() - T[np.ix_(core_mask, outer_mask)].sum()) / 1000.0
    hrs_k = float(np.sum((W[:, None] * P0) * t25) - np.sum((W[:, None] * P1) * t30)) / 60000.0
    return gain_k, hrs_k


def _verify_step2_from_csv_json():
    with open(os.path.join(TARGET_DIR, "deltalijn_station_precinct_zoning_plan.json"), encoding="utf-8") as fh:
        zp = json.load(fh)
    A_pre = zp["commercial_office_tod_evaluation"]["pre_rail_log_access_index"]
    A_post = zp["commercial_office_tod_evaluation"]["post_rail_log_access_index"]
    A_hub = zp["residential_station_hub_evaluation"]["hub_log_access_index"]
    X_ref = zp["residential_station_hub_evaluation"]["reference_lot_frontage_std"]
    Z2_ref = zp["residential_station_hub_evaluation"]["reference_park_school_frontage"]

    rows = []
    with open(os.path.join(TARGET_DIR, "zuid_holland_mixed_use_parcel_sales.csv"), encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            p_raw = float(r["clearing_price_reported"].replace(",", "."))
            p_sqm = p_raw / 100.0 if r["unit_code"] == "EUR_PER_ARE" else p_raw
            rows.append((
                math.log(p_sqm),
                {"OFFICE": 0, "LOGISTICS": 1, "RESIDENTIAL": 2}[r["winning_sector"]],
                float(r["log_access_index"].replace(",", ".")),
                float(r["lot_frontage_std"].replace(",", ".")),
                float(r["fiber_trunk_grade"].replace(",", ".")),
                float(r["freight_bay_clearance"].replace(",", ".")),
                float(r["park_school_frontage"].replace(",", ".")),
            ))
    arr = np.array(rows)
    y = arr[:, 0]
    w = arr[:, 1].astype(int)
    A, X, Z0, Z1, Z2 = arr[:, 2], arr[:, 3], arr[:, 4], arr[:, 5], arr[:, 6]
    Zs = [Z0, Z1, Z2]
    N = len(y)
    idx = np.arange(N)

    def nll_g(th):
        p = th.reshape(3, 5)
        s = np.exp(np.clip(p[:, 4], -3.0, 1.5))
        mu = np.column_stack([p[k, 0] + p[k, 1] * A + p[k, 2] * X + p[k, 3] * Zs[k] for k in range(3)])
        z = (y[:, None] - mu) / s[None, :]
        zw = z[idx, w]
        lpdf = -0.5 * math.log(2.0 * math.pi) - 0.5 * zw**2 - np.log(s[w])
        lcdf = norm.logcdf(z)
        ll = float(np.sum(lpdf) + np.sum(lcdf) - np.sum(lcdf[idx, w]))
        imr = np.exp(np.clip(-0.5 * math.log(2.0 * math.pi) - 0.5 * z**2 - lcdf, -50.0, 50.0))
        imr[idx, w] = -zw
        dm = imr / s[None, :]
        g = np.zeros_like(p)
        for k in range(3):
            g[k, 0] = np.sum(dm[:, k])
            g[k, 1] = np.sum(dm[:, k] * A)
            g[k, 2] = np.sum(dm[:, k] * X)
            g[k, 3] = np.sum(dm[:, k] * Zs[k])
            g[k, 4] = np.sum(imr[:, k] * z[:, k]) + np.sum(w == k)
        return -ll, g.ravel()

    x0 = np.array([[6.2, 0.7, 0.1, 0.4, -0.9], [6.4, 0.2, 0.1, 0.4, -1.3], [6.6, 0.1, 0.1, 0.4, -0.8]]).ravel()
    res = minimize(nll_g, x0, jac=True, method="BFGS")
    p = res.x.reshape(3, 5)
    s = np.exp(p[:, 4])
    off_up = 100.0 * (math.exp(p[0, 1] * (A_post - A_pre)) - 1.0)
    res_hub = math.exp(p[2, 0] + p[2, 1] * A_hub + p[2, 2] * X_ref + p[2, 3] * Z2_ref + 0.5 * s[2]**2)
    return off_up, res_hub


def _verify_step3_from_xlsx_csv():
    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "cbs_national_io_and_accounts.xlsx"), data_only=False)
    ws1 = wb["NACE_Tech_Matrix_A"]
    codes = [ws1.cell(6 + i, 1).value for i in range(8)]
    A = np.array([[float(ws1.cell(6 + i, 3 + j).value) for j in range(8)] for i in range(8)])
    v = 1.0 - A.sum(axis=0)
    ws3 = wb["Deltalijn_Capital_Demand"]
    cap = np.array([float(ws3.cell(5 + i, 3).value) for i in range(8)])
    w = cap / cap.sum()
    wb.close()

    with open(os.path.join(TARGET_DIR, "zuid_holland_subzone_directory.tsv"), encoding="utf-8") as fh:
        szs = [r["subzone_id"] for r in csv.DictReader(fh, delimiter="\t")]
    with open(os.path.join(TARGET_DIR, "nl_macro_business_cycle_index.tsv"), encoding="utf-8") as fh:
        qs = [r["quarter"] for r in csv.DictReader(fh, delimiter="\t")]
    szm = {s: i for i, s in enumerate(szs)}
    qm = {q: i for i, q in enumerate(qs)}
    cm = {c: i for i, c in enumerate(codes)}

    Y = np.full((len(szs), len(qs), 8), np.nan)
    with open(os.path.join(TARGET_DIR, "regional_subzone_sector_output_panel.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["release_vintage"] == "DEFINITIVE":
                Y[szm[r["subzone_id"]], qm[r["quarter"]], cm[r["nace_code"]]] = float(r["output_growth_idx"])
    assert not np.isnan(Y).any()

    X = (Y - Y.mean(axis=0, keepdims=True) - Y.mean(axis=1, keepdims=True) + Y.mean(axis=(0, 1), keepdims=True)).reshape(-1, 8)
    S = (X.T @ X) / X.shape[0]

    def nll(rv):
        M = np.eye(8) - np.diag(rv) @ A
        sg, ld = np.linalg.slogdet(M)
        if sg <= 0:
            return 1e12
        C = M @ S @ M.T
        d = np.diag(C)
        if np.any(d <= 1e-12):
            return 1e12
        return 0.5 * X.shape[0] * (float(np.sum(np.log(d))) - 2.0 * float(ld))

    r_hat = minimize(nll, np.full(8, 0.5), bounds=[(0.02, 1.0)] * 8, method="L-BFGS-B").x
    L = np.linalg.inv(np.eye(8) - np.diag(r_hat) @ A)
    gva_m = float(v @ (L @ w)) / float(v @ w)
    ret_pct = float(100.0 * (w @ r_hat))
    return gva_m, ret_pct


def main():
    g1, h1 = _verify_step1_from_sqlite()
    u2, r2 = _verify_step2_from_csv_json()
    m3, p3 = _verify_step3_from_xlsx_csv()

    # Check Charter bands independently
    assert 35.0 <= g1 < 58.0, f"M1 out of Band 1: {g1}"
    assert 190.0 <= u2 < 260.0, f"M2 out of Band 1: {u2}"
    assert 1.26 <= m3 < 1.59, f"M3 out of Band 1: {m3}"

    # Read back every shipped golden deliverable & submission.md
    sub = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "Plan P2-Standard" in sub
    for s_val in (f"{g1:.2f}", f"{h1:.3f}", f"{u2:.1f}", f"{r2:,.0f}", f"{m3:.3f}", f"{p3:.2f}"):
        assert s_val in sub, f"Independent figure {s_val} not found in submission.md"

    # CSV readback
    with open(os.path.join(GOLDEN_DIR, "deltalijn_phasing_forecast.csv"), encoding="utf-8") as fh:
        crows = list(csv.DictReader(fh))
    assert len(crows) == 6
    assert abs(float(crows[3]["projected_outer_branch_gain_k_day"]) - g1) < 0.05
    assert abs(float(crows[0]["dedicated_office_tod_uplift_pct"]) - u2) < 0.2
    assert abs(float(crows[0]["deltalijn_type1_gva_multiplier"]) - m3) < 0.002

    # PPTX readback
    prs = Presentation(os.path.join(GOLDEN_DIR, "deltalijn_board_briefing.pptx"))
    txt = " ".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
    assert "Plan P2-Standard" in txt and f"{g1:.2f}" in txt and f"{u2:.1f}" in txt and f"{m3:.3f}" in txt

    # PDF readback
    fw = subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET_DIR, "rsmsa_deltalijn_spatial_planning_framework.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout
    assert "Plan P2-Standard" in fw and "35.0k" in fw and "190.0%" in fw and "1.59" in fw

    print(
        f"VERIFY PASS (independent zero-shared-code): Plan P2-Standard | "
        f"M1={g1:.2f}k ({h1:.3f}k hrs) | M2={u2:.1f}% (EUR {r2:,.0f}/m^2) | M3={m3:.3f} ({p3:.2f}%)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
