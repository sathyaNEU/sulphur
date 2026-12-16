#!/usr/bin/env python3
"""Independent zero-import verifier for task4 Architecture 17 (Rheinbogen Analytics AG).

Imports NOTHING from core.py or analysis.py. Reads only task4/target/, task4/golden/,
task4/submission.md, and task4/generator/figures.json, recomputes every graded figure
from scratch, and verifies zero drift.
"""
import csv
import json
import os
import sqlite3
import subprocess
import sys

import networkx as nx
import numpy as np
import openpyxl
import pandas as pd
from pptx import Presentation
from scipy import optimize, sparse
from scipy.sparse.linalg import eigsh
from sklearn.cluster import KMeans

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")


def verify_step1():
    df_lab = pd.read_csv(os.path.join(TARGET_DIR, "labeled_benchmark_2026.csv"))
    df_lab = df_lab[(df_lab["qa_status"] == "VERIFIED") & df_lab["telemetry_score_y"].notna()].copy()
    df_lab = df_lab.sort_values("revision_utc").drop_duplicates("account_eval_id", keep="last")
    df_lab = df_lab.sort_values("account_eval_id").reset_index(drop=True)
    feat_cols = [f"FEAT_{j + 1:03d}" for j in range(460)]
    X = df_lab[feat_cols].to_numpy(dtype=np.float64)
    y = df_lab["telemetry_score_y"].to_numpy(dtype=np.float64)

    df_u = pd.read_csv(os.path.join(TARGET_DIR, "production_feature_stream_2026.csv"))
    Xu = df_u[feat_cols].to_numpy(dtype=np.float64)
    n_u, p = Xu.shape
    Xu_c = Xu - Xu.mean(axis=0, keepdims=True)
    S = (Xu_c.T @ Xu_c) / float(n_u - 1)
    ev, U = np.linalg.eigh(S)
    inv_sqrt = (U / np.sqrt(np.maximum(ev, 1e-8))) @ U.T
    Z = ((X - X.mean(axis=0, keepdims=True)) @ inv_sqrt) * np.sqrt((n_u - p - 2.0) / float(n_u))

    yc = y - y.mean()
    Zc = Z - Z.mean(axis=0, keepdims=True)
    Uz, sz, _ = np.linalg.svd(Zc, full_matrices=False)
    keep = sz > 1e-10
    Uz, sz = Uz[:, keep], sz[keep]
    lam = (sz ** 2) / float(p)
    uy2 = (Uz.T @ yc) ** 2
    yv = float(np.var(yc, ddof=1))

    def nll(th):
        t2, s2 = np.exp(np.clip(th[0], -15, 15)), np.exp(np.clip(th[1], -15, 15))
        v = t2 * lam + s2
        return 0.5 * float(np.sum(np.log(v) + uy2 / v))

    res = optimize.minimize(nll, [np.log(0.6 * yv), np.log(0.4 * yv)], method="BFGS")
    t2, s2 = float(np.exp(res.x[0])), float(np.exp(res.x[1]))
    sig_var = t2 * float(np.mean(lam))
    return float(sig_var / (sig_var + s2)), float(np.sqrt(s2))


def verify_step2():
    df = pd.read_csv(os.path.join(TARGET_DIR, "account_activity_panel_2026.csv"))
    df = df[df["account_status"] == "PRODUCTION"].copy()
    df = df.sort_values(["posting_seq", "posted_utc"]).drop_duplicates(["account_id", "fiscal_quarter"], keep="last")
    piv = df.pivot(index="account_id", columns="fiscal_quarter", values="activity_events")[
        ["2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"]
    ].sort_index()
    Y = piv.to_numpy(dtype=np.float64)
    N = Y.shape[0]

    def moments(th):
        g = th[0]
        r = np.concatenate([[1.0], np.exp(th[1:4])])
        cols = []
        for t in range(2, 5):
            q = Y[:, t] / (r[t - 1] * ((Y[:, t - 1] + 1.0) ** g)) - Y[:, t - 1] / (r[t - 2] * ((Y[:, t - 2] + 1.0) ** g))
            zs = [np.ones(N), np.log(Y[:, t - 2] + 1.0), np.minimum(Y[:, t - 2], 40.0) / 10.0]
            if t >= 3:
                zs.append(np.log(Y[:, t - 3] + 1.0))
            for z in zs:
                cols.append(q * z)
        return np.column_stack(cols)

    bnds = [(0.05, 1.35), (-1.5, 1.5), (-1.5, 1.5), (-1.5, 1.5)]
    th1 = optimize.minimize(lambda th: float(np.sum(moments(th).mean(axis=0) ** 2)), [0.55, 0.0, 0.0, 0.0], method="L-BFGS-B", bounds=bnds).x
    M1 = moments(th1)
    W = np.linalg.pinv((M1.T @ M1) / float(N))
    th2 = optimize.minimize(lambda th: float(moments(th).mean(axis=0) @ W @ moments(th).mean(axis=0)), th1, method="L-BFGS-B", bounds=bnds).x
    gam = float(th2[0])
    mu = 2.0
    m5q = 0.0
    for _ in range(5):
        mu = 2.5 * ((mu + 1.0) ** gam)
        m5q += mu
    return gam, float(m5q)


def verify_step3():
    conn = sqlite3.connect(os.path.join(TARGET_DIR, "partner_onboarding_2026.sqlite"))
    core_ids = [r[0].upper() for r in conn.execute("SELECT partner_id FROM partner_directory_2026 ORDER BY partner_id").fetchall()]
    cmap = {c: i for i, c in enumerate(core_ids)}
    cap = conn.execute("SELECT new_partner_id, tranche_code, target_degree_2027 FROM tranche_capacity_2027 ORDER BY new_partner_id").fetchall()
    nmap = {r[0].upper(): i for i, r in enumerate(cap)}
    tr = np.array([1 if r[1] == "TRANCHE_1" else 2 for r in cap], dtype=int)
    D_new = np.array([float(r[2]) for r in cap], dtype=float)
    probes = conn.execute("SELECT new_partner_id, core_partner_id FROM onboarding_probes WHERE probe_status='VERIFIED'").fetchall()
    conn.close()

    pr, pc = [], []
    seen_p = set()
    for n_id, c_id in probes:
        key = (nmap[n_id.upper()], cmap[c_id.upper()])
        if key not in seen_p:
            seen_p.add(key)
            pr.append(key[0])
            pc.append(key[1])
    P = sparse.csr_matrix((np.ones(len(pr)), (pr, pc)), shape=(len(cap), len(core_ids)))

    edges = set()
    with open(os.path.join(TARGET_DIR, "core_interaction_graph_2026.tsv"), encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["link_status"] != "ACTIVE":
                continue
            u, v = cmap[row["source_partner_id"].upper()], cmap[row["target_partner_id"].upper()]
            if u != v:
                edges.add((u, v) if u < v else (v, u))
    er, ec = [], []
    for u, v in sorted(edges):
        er.extend([u, v])
        ec.extend([v, u])
    A_full = sparse.csr_matrix((np.ones(len(er)), (er, ec)), shape=(len(core_ids), len(core_ids)))

    G = nx.from_scipy_sparse_array(A_full)
    gcc = np.array(sorted(max(nx.connected_components(G), key=len)), dtype=int)
    A = A_full[gcc][:, gcc].tocsr()
    Ps = P[:, gcc].tocsr()
    deg = np.asarray(A.sum(axis=1)).ravel()
    Nn = A.shape[0]
    r = float(np.sqrt(np.mean(deg ** 2) / np.mean(deg) - 1.0))
    D = sparse.diags(deg)
    I = sparse.eye(Nn)
    ep, Vp = eigsh((r ** 2 - 1.0) * I - r * A + D, k=4, which="SA")
    en, Vn = eigsh((r ** 2 - 1.0) * I + r * A + D, k=4, which="SA")
    V = np.column_stack([Vp[:, j] for j in range(4) if ep[j] < 0] + [Vn[:, j] for j in range(4) if en[j] < 0])
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-12
    z0 = KMeans(n_clusters=3, n_init=20, random_state=4173).fit_predict(V)

    Q = np.full((Nn, 3), 0.025)
    Q[np.arange(Nn), z0] = 0.95
    for _ in range(60):
        AQ = A @ Q
        M = Q.T @ AQ + 1e-6
        kap = Q.T @ deg + 1e-6
        pi = np.clip(Q.mean(axis=0), 1e-6, 1.0)
        logW = np.log(M / np.outer(kap, kap))
        logQ = np.log(pi)[None, :] + AQ @ logW.T
        logQ -= logQ.max(axis=1, keepdims=True)
        Q = np.exp(logQ)
        Q /= Q.sum(axis=1, keepdims=True)
    AQ = A @ Q
    M = Q.T @ AQ + 1e-6
    kap = Q.T @ deg + 1e-6

    Ptr = M / kap[:, None]
    Wmat = M / np.outer(kap, kap)
    post = np.zeros((len(cap), 3))
    for u in range(len(cap)):
        kb = Q[Ps[u].indices].sum(axis=0)
        lp = kb @ np.log(Ptr.T + 1e-12)
        lp -= lp.max()
        p = np.exp(lp)
        post[u] = p / p.sum()
    R = np.outer(D_new, D_new) * (post @ Wmat @ post.T)
    Pm = 1.0 - np.exp(-np.maximum(R, 0.0))
    iu, iv = np.triu_indices(len(cap), k=1)
    same = tr[iu] == tr[iv]
    ew = float(Pm[iu[same], iv[same]].sum())
    eb = float(Pm[iu[~same], iv[~same]].sum())
    return ew, eb, eb / ew


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    g = fig["graded"]

    r2, sig = verify_step1()
    gam, m5q = verify_step2()
    ew, eb, rat = verify_step3()

    checks = [
        ("Step 1 R^2_pop", r2, g["r2_pop"], 1e-4),
        ("Step 1 sigma_irred", sig, g["sigma_irred"], 1e-3),
        ("Step 2 gamma", gam, g["gamma"], 1e-4),
        ("Step 2 M_5q", m5q, g["m5q"], 1e-3),
        ("Step 3 E_within", ew, g["e_within"], 1e-2),
        ("Step 3 E_between", eb, g["e_between"], 1e-2),
        ("Step 3 ratio", rat, g["ratio_fabric"], 1e-3),
    ]
    fails = 0
    for name, got, exp, tol in checks:
        ok = abs(got - exp) <= tol
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<20s} recomputed={got:.4f} vs figures.json={exp:.4f} (diff={abs(got-exp):.6f})")
        if not ok:
            fails += 1

    # Verify PDF, XLSX, PPTX read-back
    pep_txt = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET_DIR, "PEP-2027_platform_expansion_policy.pdf"), "-"], check=True, capture_output=True, text=True).stdout
    assert "BP-1" in pep_txt and "Atlas-Spine" in pep_txt and "8.4" in pep_txt, "PEP-2027 read-back failed"

    wb_g = openpyxl.load_workbook(os.path.join(GOLDEN_DIR, "rheinbogen_2027_statistical_audit.xlsx"), data_only=False)
    assert "BP-1" in str(wb_g["Blueprint Determination"]["A2"].value), "Golden XLSX call missing"

    prs_g = Presentation(os.path.join(GOLDEN_DIR, "rheinbogen_2027_blueprint_decision.pptx"))
    s1_txt = " ".join(s.text for s in prs_g.slides[0].shapes if s.has_text_frame)
    assert "BP-1" in s1_txt and f"{g['r2_pop_disp']:.3f}" in s1_txt and f"{g['m5q_disp']:.2f}" in s1_txt, "Golden PPTX read-back failed"

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "Authorize Deployment Blueprint BP-1 (Atlas-Spine)" in sub_txt, "submission.md call missing"

    print(f"verify.py: {'PASS (zero drift)' if fails == 0 else f'FAIL ({fails} mismatches)'}")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
