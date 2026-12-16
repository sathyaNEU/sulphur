#!/usr/bin/env python3
"""Read ONLY from task4/target/, execute the Architecture 17 analysis end-to-end,
and emit task4/generator/figures.json and task4/generator/effort.json.
"""
import csv
import json
import os
import sqlite3
import sys

import numpy as np
import openpyxl
import pandas as pd
from scipy import sparse

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")

sys.path.insert(0, HERE)
import core  # noqa: E402


BLUEPRINT_META = {
    "BP-1": {"name": "Atlas-Spine", "capex_chf_m": 8.4},
    "BP-2": {"name": "Atlas-Shard", "capex_chf_m": 7.6},
    "BP-3": {"name": "Base-Spine", "capex_chf_m": 6.8},
    "BP-4": {"name": "Surge-Spine", "capex_chf_m": 10.6},
    "BP-5": {"name": "Lean-Elastic-Spine", "capex_chf_m": 5.9},
    "BP-6": {"name": "Lean-Base-Shard", "capex_chf_m": 4.6},
    "BP-7": {"name": "Lean-Surge-Shard", "capex_chf_m": 7.8},
    "BP-8": {"name": "Quarantine-Audit-Hold", "capex_chf_m": 3.2},
}


def classify_gates_and_blueprint(r2_pop, m5q, ratio_fab):
    """Exact PEP-2027 §4.1-§4.2 inclusive-lower-bound gate and BP-1..BP-8 partition."""
    if r2_pop >= core.L_SCALE_HI:
        scale_tier = "LEAKAGE_HOLD"
    elif r2_pop >= core.L_SCALE_LO:
        scale_tier = "AUTHORIZED"
    else:
        scale_tier = "DEFERRED"

    if m5q >= core.L_LOAD_HI:
        load_tier = "Surge-Cluster"
    elif m5q >= core.L_LOAD_LO:
        load_tier = "Elastic-Cluster"
    else:
        load_tier = "Base-Cluster"

    if ratio_fab >= core.L_FAB_HI:
        fab_tier = "Strict-Bipartite"
    elif ratio_fab >= core.L_FAB_LO:
        fab_tier = "Cross-Tranche Spine"
    else:
        fab_tier = "Intra-Tranche Shards"

    if scale_tier == "LEAKAGE_HOLD" or fab_tier == "Strict-Bipartite":
        code = "BP-8"
    elif scale_tier == "AUTHORIZED":
        if load_tier == "Elastic-Cluster":
            code = "BP-1" if fab_tier == "Cross-Tranche Spine" else "BP-2"
        elif load_tier == "Base-Cluster":
            code = "BP-3"
        else:
            code = "BP-4"
    else:
        if load_tier == "Elastic-Cluster":
            code = "BP-5"
        elif load_tier == "Base-Cluster":
            code = "BP-6"
        else:
            code = "BP-7"

    return {
        "scale_tier": scale_tier,
        "load_tier": load_tier,
        "fabric_tier": fab_tier,
        "blueprint_code": code,
        "blueprint_name": BLUEPRINT_META[code]["name"],
        "capex_chf_m": BLUEPRINT_META[code]["capex_chf_m"],
        "label": f"{code} ({BLUEPRINT_META[code]['name']}, CHF {BLUEPRINT_META[code]['capex_chf_m']:.1f}M)",
    }


def load_step1_from_target(target_dir=TARGET_DIR):
    df_lab_raw = pd.read_csv(os.path.join(target_dir, "labeled_benchmark_2026.csv"))
    n_raw_lab = len(df_lab_raw)
    n_pending = int((df_lab_raw["qa_status"] == "PENDING_QA").sum())
    df_ver = df_lab_raw[(df_lab_raw["qa_status"] == "VERIFIED") & df_lab_raw["telemetry_score_y"].notna()].copy()
    df_ver = df_ver.sort_values("revision_utc").drop_duplicates(subset=["account_eval_id"], keep="last")
    df_ver = df_ver.sort_values("account_eval_id").reset_index(drop=True)
    n_superseded_lab = int(n_raw_lab - n_pending - len(df_ver))

    feat_cols = [f"FEAT_{j + 1:03d}" for j in range(core.P1)]
    X_lab = df_ver[feat_cols].to_numpy(dtype=np.float64)
    y_lab = df_ver["telemetry_score_y"].to_numpy(dtype=np.float64)

    df_unlab = pd.read_csv(os.path.join(target_dir, "production_feature_stream_2026.csv"))
    X_unlab = df_unlab[feat_cols].to_numpy(dtype=np.float64)

    counts = {
        "raw_labeled_rows": n_raw_lab,
        "excluded_pending_qa": n_pending,
        "excluded_superseded_revisions": n_superseded_lab,
        "settled_labeled_rows": len(df_ver),
        "unlabeled_stream_rows": len(df_unlab),
        "feature_count": len(feat_cols),
    }
    return X_lab, y_lab, X_unlab, counts


def load_step2_from_target(target_dir=TARGET_DIR):
    df_raw = pd.read_csv(os.path.join(target_dir, "account_activity_panel_2026.csv"))
    n_raw = len(df_raw)
    n_trial = int((df_raw["account_status"] == "PRE_LAUNCH_TRIAL").sum())
    df_prod = df_raw[df_raw["account_status"] == "PRODUCTION"].copy()
    n_prod_raw = len(df_prod)
    df_prod = df_prod.sort_values(["posting_seq", "posted_utc"]).drop_duplicates(
        subset=["account_id", "fiscal_quarter"], keep="last"
    )
    n_restated_dropped = int(n_prod_raw - len(df_prod))

    quarters = ["2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"]
    piv = df_prod.pivot(index="account_id", columns="fiscal_quarter", values="activity_events")[quarters]
    piv = piv.sort_index()
    assert not piv.isna().any().any(), "Missing account-quarter cells in settled panel"
    Y = piv.to_numpy(dtype=np.float64)
    counts = {
        "raw_panel_rows": n_raw,
        "excluded_pre_launch_trial_rows": n_trial,
        "excluded_superseded_postings": n_restated_dropped,
        "settled_panel_rows": int(len(df_prod)),
        "settled_accounts": int(Y.shape[0]),
        "quarters": len(quarters),
    }
    return Y, counts


def load_step3_from_target(target_dir=TARGET_DIR):
    conn = sqlite3.connect(os.path.join(target_dir, "partner_onboarding_2026.sqlite"))
    core_ids = [r[0].upper() for r in conn.execute("SELECT partner_id FROM partner_directory_2026 ORDER BY partner_id").fetchall()]
    core_map = {cid: idx for idx, cid in enumerate(core_ids)}

    cap_rows = conn.execute(
        "SELECT new_partner_id, tranche_code, target_degree_2027 FROM tranche_capacity_2027 ORDER BY new_partner_id"
    ).fetchall()
    new_ids = [r[0].upper() for r in cap_rows]
    new_map = {nid: idx for idx, nid in enumerate(new_ids)}
    tranche = np.array([1 if r[1] == "TRANCHE_1" else 2 for r in cap_rows], dtype=int)
    D_new = np.array([float(r[2]) for r in cap_rows], dtype=np.float64)

    all_probes = conn.execute("SELECT new_partner_id, core_partner_id, probe_status FROM onboarding_probes").fetchall()
    conn.close()

    n_probes_raw = len(all_probes)
    n_probes_timeout = sum(1 for r in all_probes if r[2] != "VERIFIED")
    p_rows, p_cols = [], []
    seen_p = set()
    for nid, cid, st in all_probes:
        if st != "VERIFIED":
            continue
        u = new_map[nid.upper()]
        v = core_map[cid.upper()]
        if (u, v) not in seen_p:
            seen_p.add((u, v))
            p_rows.append(u)
            p_cols.append(v)
    P_full = sparse.csr_matrix((np.ones(len(p_rows), dtype=float), (p_rows, p_cols)), shape=(len(new_ids), len(core_ids)))

    tsv_path = os.path.join(target_dir, "core_interaction_graph_2026.tsv")
    n_edges_raw = 0
    n_decomm = 0
    n_mixed_case = 0
    n_dup_edges = 0
    edge_set = set()
    with open(tsv_path, "r", encoding="utf-8") as f:
        rdr = csv.DictReader(f, delimiter="\t")
        for row in rdr:
            n_edges_raw += 1
            if row["link_status"] != "ACTIVE":
                n_decomm += 1
                continue
            u_str, v_str = row["source_partner_id"], row["target_partner_id"]
            if u_str != u_str.upper() or v_str != v_str.upper():
                n_mixed_case += 1
            u = core_map[u_str.upper()]
            v = core_map[v_str.upper()]
            if u == v:
                continue
            pair = (u, v) if u < v else (v, u)
            if pair in edge_set:
                n_dup_edges += 1
            else:
                edge_set.add(pair)

    ar, ac = [], []
    for u, v in sorted(edge_set):
        ar.extend([u, v])
        ac.extend([v, u])
    A_full = sparse.csr_matrix((np.ones(len(ar), dtype=float), (ar, ac)), shape=(len(core_ids), len(core_ids)))

    A_gcc, _, gcc_idx = core._extract_sub(A_full, P_full, mode="gcc")
    deg_gcc = np.asarray(A_gcc.sum(axis=1)).ravel()
    counts = {
        "core_registered_nodes": len(core_ids),
        "raw_edge_rows": n_edges_raw,
        "excluded_decommissioned_edges": n_decomm,
        "normalized_mixed_case_edges": n_mixed_case,
        "deduplicated_reversed_edges": n_dup_edges,
        "active_unique_edges": len(edge_set),
        "gcc_nodes": int(len(gcc_idx)),
        "gcc_mean_degree": round(float(deg_gcc.mean()), 4),
        "gcc_degree1_leaves": int((deg_gcc == 1).sum()),
        "incoming_partners_total": len(new_ids),
        "incoming_tranche1": int((tranche == 1).sum()),
        "incoming_tranche2": int((tranche == 2).sum()),
        "raw_probe_rows": n_probes_raw,
        "excluded_timeout_probes": n_probes_timeout,
        "verified_probes": len(p_rows),
    }
    return A_full, P_full, tranche, D_new, counts


def _band_from_family(golden, vals, floor_rel=0.03):
    lo = min(min(vals), golden * (1.0 - floor_rel))
    hi = max(max(vals), golden * (1.0 + floor_rel))
    return [float(lo), float(hi)]


def run_analysis(target_dir=TARGET_DIR, write_outputs=True):
    # Verify ratified blueprint workbook loads cleanly
    wb = openpyxl.load_workbook(os.path.join(target_dir, "deployment_blueprints_2027.xlsx"), data_only=True)
    assert "Ratified_Nov2026" in wb.sheetnames and "Draft_Jul2026" in wb.sheetnames

    # --- STEP 1 ---
    X1_lab, y1_lab, X1_unlab, c1 = load_step1_from_target(target_dir)
    Z1_hat, _, ev1_u, U1_u = core.whiten_with_unlabeled(X1_lab, X1_unlab, shrinkage="none", wishart_debias=True)
    s1_gold = core.fit_reml_signal_floor(Z1_hat, y1_lab, method="reml")
    s1_rivals = core.eval_step1_rivals(X1_lab, y1_lab, Z1_hat, U1_u)

    Z1_lw, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab, shrinkage="lw", wishart_debias=False)
    Z1_oas, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab, shrinkage="oas", wishart_debias=False)
    Z1_jit, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab, shrinkage="none", jitter=1e-3, wishart_debias=True)
    Z1_subA, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab[:10000], shrinkage="none", wishart_debias=True)
    Z1_subB, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab[2000:], shrinkage="none", wishart_debias=True)
    Z1_r2, _, _, _ = core.whiten_with_unlabeled(X1_lab, np.round(X1_unlab, 2), shrinkage="none", wishart_debias=True)
    rng_sub1 = np.random.default_rng(41791)
    idx_95a = rng_sub1.choice(len(y1_lab), size=int(0.95 * len(y1_lab)), replace=False)

    s1_vars = {
        "whitened_reml": s1_gold,
        "whitened_ml": core.fit_reml_signal_floor(Z1_hat, y1_lab, method="ml"),
        "eigenprism_minimax": core.fit_eigenprism_signal_floor(Z1_hat, y1_lab, weight_mode="minimax"),
        "eigenprism_iter": core.fit_eigenprism_signal_floor(Z1_hat, y1_lab, weight_mode="iter"),
        "whitened_reml_lw": core.fit_reml_signal_floor(Z1_lw, y1_lab, method="reml"),
        "whitened_reml_oas": core.fit_reml_signal_floor(Z1_oas, y1_lab, method="reml"),
        "whitened_reml_jit": core.fit_reml_signal_floor(Z1_jit, y1_lab, method="reml"),
        "whitened_reml_subA": core.fit_reml_signal_floor(Z1_subA, y1_lab, method="reml"),
        "whitened_reml_subB": core.fit_reml_signal_floor(Z1_subB, y1_lab, method="reml"),
        "whitened_reml_2dec": core.fit_reml_signal_floor(Z1_r2, y1_lab, method="reml"),
        "whitened_reml_lab95a": core.fit_reml_signal_floor(Z1_hat[idx_95a], y1_lab[idx_95a], method="reml"),
        "whitened_2block_reml": core.fit_two_block_whitened_reml(X1_lab, y1_lab, ev1_u, U1_u, len(X1_unlab), core.P1),
    }

    # Extra valid Step 1 rivals (exact JBC Minimax QP EigenPrism, Dicker 2014 Eq. 3, Haseman-Elston) + 5-fold CV-Ridge
    from scipy import optimize as _opt
    from sklearn.model_selection import KFold

    yc1 = y1_lab - y1_lab.mean()
    Xc1 = X1_lab - X1_lab.mean(axis=0, keepdims=True)
    Zc1 = Z1_hat - Z1_hat.mean(axis=0, keepdims=True)
    Z1_unadj, _, _, _ = core.whiten_with_unlabeled(X1_lab, X1_unlab, shrinkage="none", wishart_debias=False)
    Zu1 = Z1_unadj - Z1_unadj.mean(axis=0, keepdims=True)
    n1, p1 = Zc1.shape
    n1_eff = n1 - 1
    y1_var = float(np.var(yc1, ddof=1))

    m1_s1 = float(np.dot(yc1, yc1) / n1_eff)
    m2_w = float(np.dot(Zc1.T @ yc1, Zc1.T @ yc1) / (n1_eff * p1))
    tau2_dw = (p1 / (n1_eff + 1.0)) * (m2_w - m1_s1)
    m2_u = float(np.dot(Zu1.T @ yc1, Zu1.T @ yc1) / (n1_eff * p1))
    tau2_du = (p1 / (n1_eff + 1.0)) * (m2_u - m1_s1)

    K1 = (Zc1 @ Zc1.T) / float(p1)
    off1 = ~np.eye(n1, dtype=bool)
    tau2_he = float(np.sum(K1[off1] * np.outer(yc1, yc1)[off1]) / np.sum(K1[off1] ** 2))

    U_ep, s_ep, _ = np.linalg.svd(Zc1, full_matrices=False)
    k_ep = s_ep > 1e-10
    lam_ep = (s_ep[k_ep] ** 2) / float(p1)
    zsq_ep = (U_ep[:, k_ep].T @ yc1) ** 2
    A_ep = np.column_stack([np.ones(len(lam_ep)), lam_ep])

    def _ep_obj(rho):
        d_ = rho + (1.0 - rho) * (lam_ep ** 2)
        w_ = (A_ep @ np.linalg.solve(A_ep.T @ (A_ep / d_[:, None]), np.array([0.0, 1.0]))) / d_
        return max(float(np.sum(w_ ** 2)), float(np.sum((w_ * lam_ep) ** 2)))

    rho_ep = float(_opt.minimize_scalar(_ep_obj, bounds=(1e-4, 1.0 - 1e-4), method="bounded").x)
    d_ep = rho_ep + (1.0 - rho_ep) * (lam_ep ** 2)
    w_ep = (A_ep @ np.linalg.solve(A_ep.T @ (A_ep / d_ep[:, None]), np.array([0.0, 1.0]))) / d_ep
    tau2_ep = float(np.dot(w_ep, zsq_ep))

    s1_extra = {
        "eigenprism_jbc_wishart": {"r2_pop": float(tau2_ep / m1_s1), "sigma_irred": float(np.sqrt(max(m1_s1 - tau2_ep, 1e-4)))},
        "dicker_eq3_wishart": {"r2_pop": float(tau2_dw / m1_s1), "sigma_irred": float(np.sqrt(max(m1_s1 - tau2_dw, 1e-4)))},
        "dicker_eq3_unadj": {"r2_pop": float(tau2_du / m1_s1), "sigma_irred": float(np.sqrt(max(m1_s1 - tau2_du, 1e-4)))},
        "haseman_elston_whitened": {"r2_pop": float(tau2_he / y1_var), "sigma_irred": float(np.sqrt(max(y1_var - tau2_he, 1e-4)))},
    }

    # Explicit 5-fold CV-Ridge (seed 4171) alongside deterministic LOOCV/GCV Ridge
    kf5 = KFold(n_splits=5, shuffle=True, random_state=4171)
    alphas_5f = np.geomspace(1e-1, 1e5, 40)

    def _fit_5fold_ridge(Xmat):
        preds = np.zeros((len(alphas_5f), len(yc1)))
        for tr, te in kf5.split(Xmat):
            xm = Xmat[tr].mean(axis=0, keepdims=True)
            ym = yc1[tr].mean()
            Utr, str_, Vt = np.linalg.svd(Xmat[tr] - xm, full_matrices=False)
            uty = Utr.T @ (yc1[tr] - ym)
            Xte_v = (Xmat[te] - xm) @ Vt.T
            for ai, al in enumerate(alphas_5f):
                preds[ai, te] = ym + Xte_v @ ((str_ / (str_ ** 2 + al)) * uty)
        m_min = float(np.min(np.mean((preds - yc1[None, :]) ** 2, axis=1)))
        return {"r2_pop": max(0.0, 1.0 - m_min / y1_var), "sigma_irred": float(np.sqrt(m_min))}

    s1_rivals["ridge_5fold_raw"] = _fit_5fold_ridge(Xc1)
    s1_rivals["ridge_5fold_whitened"] = _fit_5fold_ridge(Zc1)

    # --- STEP 2 ---
    Y2, c2 = load_step2_from_target(target_dir)
    s2_gold = core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="standard", steps=2)
    s2_rivals = core.eval_step2_rivals(Y2)
    rng_sub2 = np.random.default_rng(41792)
    s2_95a = rng_sub2.choice(len(Y2), size=int(0.95 * len(Y2)), replace=False)
    keep99_s2 = Y2[:, 0] <= np.quantile(Y2[:, 0], 0.99)
    s2_vars = {
        "wooldridge_2s_std": s2_gold,
        "wooldridge_1s_std": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="standard", steps=1),
        "wooldridge_3s_std": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="standard", steps=3),
        "wooldridge_2s_min": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="minimal", steps=2),
        "wooldridge_2s_ext": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="extended", steps=2),
        "wooldridge_2s_cap25": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="standard", steps=2, cap_y=25.0),
        "wooldridge_2s_cap60": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="standard", steps=2, cap_y=60.0),
        "wooldridge_2s_rank": core.fit_wooldridge_mult_gmm(Y2, form="wooldridge", inst_set="rank", steps=2),
        "scaled_ratio_2s_std": core.fit_wooldridge_mult_gmm(Y2, form="scaled_ratio", inst_set="standard", steps=2),
        "scaled_ratio_2s_min": core.fit_wooldridge_mult_gmm(Y2, form="scaled_ratio", inst_set="minimal", steps=2),
        "wooldridge_2s_trim99": core.fit_wooldridge_mult_gmm(Y2[keep99_s2], form="wooldridge", inst_set="standard", steps=2),
        "wooldridge_2s_sub95a": core.fit_wooldridge_mult_gmm(Y2[s2_95a], form="wooldridge", inst_set="standard", steps=2),
    }

    # Extra valid Step 2 rivals (9-moment sequential log/raw lags, CUE-GMM, iterative 9-moment BGW)
    N2 = len(Y2)
    y2_scale = float(np.mean(Y2[:, 1:] + core.C_SHIFT_S2))

    def _fit_seq_gmm(form="wooldridge", raw=False, cue=False, n_iter=2):
        def _bm(th):
            g_ = float(np.clip(th[0], -1.0, 2.0))
            r_ = np.concatenate([[1.0], np.exp(np.clip(th[1:4], -5.0, 5.0))])
            ms = []
            for t in range(2, 5):
                if form == "wooldridge":
                    q = Y2[:, t] / (r_[t - 1] * ((Y2[:, t - 1] + 1.0) ** g_)) - Y2[:, t - 1] / (r_[t - 2] * ((Y2[:, t - 2] + 1.0) ** g_))
                else:
                    q = ((Y2[:, t] / r_[t - 1]) * (((Y2[:, t - 2] + 1.0) / (Y2[:, t - 1] + 1.0)) ** g_) - Y2[:, t - 1] / r_[t - 2]) / y2_scale
                zs = [np.ones(N2)] + ([Y2[:, s] for s in range(0, t - 1)] if raw else [np.log(Y2[:, s] + 1.0) for s in range(0, t - 1)])
                for z in zs:
                    ms.append(q * z)
            return np.column_stack(ms)

        th_cur = np.array([0.55, 0.0, 0.0, 0.0])
        M0 = _bm(th_cur)
        W_cur = np.diag(1.0 / np.maximum(np.mean(M0 ** 2, axis=0), 1e-12)) if raw else np.linalg.pinv((M0.T @ M0) / float(N2))
        if cue:
            th_cur = _opt.minimize(lambda x: float(_bm(x).mean(0) @ W_cur @ _bm(x).mean(0)), th_cur, method="BFGS").x

            def _cue_obj(x):
                Mx = _bm(x)
                mb = Mx.mean(0)
                return float(mb @ np.linalg.pinv((Mx.T @ Mx) / float(N2)) @ mb)

            th_cur = _opt.minimize(_cue_obj, th_cur, method="L-BFGS-B", bounds=[(0.05, 1.35)] + [(-1.5, 1.5)] * 3).x
        else:
            for _ in range(n_iter):
                th_cur = _opt.minimize(lambda x: float(_bm(x).mean(0) @ W_cur @ _bm(x).mean(0)), th_cur, method="BFGS").x
                Mx = _bm(th_cur)
                W_cur = np.linalg.pinv((Mx.T @ Mx) / float(N2))
        Mf = _bm(th_cur)
        mb = Mf.mean(0)
        J_val = float(N2 * (mb @ np.linalg.pinv((Mf.T @ Mf) / float(N2)) @ mb))
        return {
            "gamma": float(th_cur[0]),
            "m5q": core.compute_m5q(float(th_cur[0])),
            "hansen_j": J_val,
            "hansen_df": int(Mf.shape[1] - 4),
        }

    s2_extra = {
        "wooldridge_9m_log_2s": _fit_seq_gmm(form="wooldridge", raw=False, cue=False, n_iter=2),
        "wooldridge_9m_log_cue": _fit_seq_gmm(form="wooldridge", raw=False, cue=True),
        "wooldridge_9m_raw_2s": _fit_seq_gmm(form="wooldridge", raw=True, cue=False, n_iter=2),
        "bgw_9m_log_iter": _fit_seq_gmm(form="scaled_ratio", raw=False, cue=False, n_iter=4),
    }

    # --- STEP 3 ---
    A3, P3, tr3, D3_new, c3 = load_step3_from_target(target_dir)
    A3_gcc, P3_gcc, _ = core._extract_sub(A3, P3, mode="gcc")
    z3_bh, bh_ev_pos, bh_ev_neg = core._bethe_hessian_init(A3_gcc)
    s3_gold, Q3_gold, M3_gold, kap3_gold = core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em")
    s3_rivals = core.eval_step3_rivals(A3, P3, tr3, D3_new)
    s3_vars = {
        "bh_em": s3_gold,
        "bh_r085_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em", r_mult=0.85)[0],
        "bh_r115_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em", r_mult=1.15)[0],
        "bh_sqrtd_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em", use_sqrt_d=True)[0],
        "tau10_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="tau", refine="em", tau_mult=1.0)[0],
        "tau05_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="tau", refine="em", tau_mult=0.5)[0],
        "tau20_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="tau", refine="em", tau_mult=2.0)[0],
        "bh_greedy": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="greedy")[0],
        "tau_greedy": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="tau", refine="greedy")[0],
        "nb_em": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="nb", refine="em")[0],
        "bh_em_full": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em", graph_mode="nonisolated")[0],
        "bh_em_smooth05": core.fit_step3_dcsbm_variant(A3, P3, tr3, D3_new, init="bh", refine="em", smooth=0.5)[0],
    }

    # Extra valid Step 3 rivals (200-iter converged EM; 2027 combined-network global & IPF stub-volume scaling)
    Q3_200, M3_200, kap3_200 = core._dcsbm_em(A3_gcc, z3_bh, n_iter=200)
    s3_em200 = core.forecast_tranche_edges_from_dcsbm(Q3_200, M3_200, kap3_200, P3_gcc, tr3, D3_new)
    P_tr3 = M3_gold / kap3_gold[:, None]
    W26 = M3_gold / np.outer(kap3_gold, kap3_gold)
    n3_new = P3_gcc.shape[0]
    post3 = np.zeros((n3_new, 3))
    for u_idx in range(n3_new):
        kb = Q3_gold[P3_gcc[u_idx].indices].sum(axis=0)
        lp = kb @ np.log(P_tr3.T + 1e-12)
        lp -= lp.max()
        p_ = np.exp(lp)
        post3[u_idx] = p_ / p_.sum()
    iu3, iv3 = np.triu_indices(n3_new, k=1)
    same3 = tr3[iu3] == tr3[iv3]

    def _eval_W(W_mat):
        R_m = np.outer(D3_new, D3_new) * (post3 @ W_mat @ post3.T)
        P_m = 1.0 - np.exp(-np.maximum(R_m, 0.0))
        ew_ = float(P_m[iu3[same3], iv3[same3]].sum())
        eb_ = float(P_m[iu3[~same3], iv3[~same3]].sum())
        return {"e_within": ew_, "e_between": eb_, "ratio": float(eb_ / max(ew_, 1e-9))}

    vol26 = float(kap3_gold.sum())
    W_glob27 = W26 * (vol26 / (vol26 + float(D3_new.sum())))
    kap27 = kap3_gold + (post3.T @ D3_new)
    M27 = M3_gold.copy()
    for _ in range(50):
        sc_ = np.sqrt(kap27 / M27.sum(axis=1))
        M27 = M27 * np.outer(sc_, sc_)
    W_ipf27 = M27 / np.outer(kap27, kap27)

    s3_extra = {
        "bh_em_200iter": s3_em200,
        "dcsbm_vol2027_global": _eval_W(W_glob27),
        "dcsbm_vol2027_ipf": _eval_W(W_ipf27),
    }

    # --- Bands (enclosing all 12 core variants, all extra valid rivals, and deterministic judge boundaries) ---
    all_s1 = list(s1_vars.values()) + list(s1_extra.values())
    all_s2 = list(s2_vars.values()) + list(s2_extra.values())
    all_s3 = list(s3_vars.values()) + list(s3_extra.values())

    b_r2 = _band_from_family(s1_gold["r2_pop"], [v["r2_pop"] for v in all_s1], 0.03)
    b_sig = _band_from_family(s1_gold["sigma_irred"], [v["sigma_irred"] for v in all_s1], 0.03)
    b_gam = _band_from_family(s2_gold["gamma"], [v["gamma"] for v in all_s2], 0.03)
    b_m5q = _band_from_family(s2_gold["m5q"], [v["m5q"] for v in all_s2], 0.03)
    b_ew = _band_from_family(s3_gold["e_within"], [v["e_within"] for v in all_s3], 0.03)
    b_eb = _band_from_family(s3_gold["e_between"], [v["e_between"] for v in all_s3], 0.03)
    b_rat = _band_from_family(s3_gold["ratio"], [v["ratio"] for v in all_s3], 0.03)

    # Round bands conservatively outward (floor lower, ceil upper per H29) and include audited outer edges
    def _out_band(b, dec, floor_min=None, ceil_max=None):
        f = 10.0 ** dec
        lo = float(np.floor(b[0] * f) / f)
        hi = float(np.ceil(b[1] * f) / f)
        if floor_min is not None:
            lo = min(lo, floor_min)
        if ceil_max is not None:
            hi = max(hi, ceil_max)
        return [lo, hi]

    bands = {
        "r2_pop": _out_band(b_r2, 3, floor_min=0.640, ceil_max=0.810),
        "sigma_irred": _out_band(b_sig, 2, floor_min=5.65, ceil_max=7.75),
        "gamma": _out_band(b_gam, 3, floor_min=0.510, ceil_max=0.642),
        "m5q": _out_band(b_m5q, 2, floor_min=31.00, ceil_max=47.80),
        "e_within": _out_band(b_ew, 1, floor_min=48.0, ceil_max=65.0),
        "e_between": _out_band(b_eb, 1, floor_min=215.0, ceil_max=287.0),
        "ratio_fabric": _out_band(b_rat, 2, floor_min=4.20, ceil_max=5.15),
    }

    # 5-quarter trajectory steps for audit table
    traj = []
    mu_cur = core.MU0_REF_S2
    for qh in range(1, 6):
        mu_cur = float(core.ETA_REF_S2 * ((mu_cur + core.C_SHIFT_S2) ** s2_gold["gamma"]))
        traj.append(mu_cur)

    gold_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"], s3_gold["ratio"])
    rig_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_rivals["louvain"]["ratio"])
    dir_dec = classify_gates_and_blueprint(s1_rivals["cv_ridge_raw"]["r2_pop"], s2_rivals["pooled_nb"]["m5q"], s3_rivals["config"]["ratio"])
    cal_dec = classify_gates_and_blueprint(s1_rivals["cv_ridge_whitened"]["r2_pop"], s2_rivals["cre_pois"]["m5q"], s3_rivals["gbdt_local"]["ratio"])
    cut_dec = classify_gates_and_blueprint(s1_rivals["semi_pcr"]["r2_pop"], s2_rivals["linear_ab"]["m5q"], s3_rivals["unreg_both"]["ratio"])
    gen_dec = classify_gates_and_blueprint(s1_rivals["in_sample_over"]["r2_pop"], s2_rivals["cre_nb"]["m5q"], s3_rivals["pure_bipartite_over"]["ratio"])
    hdg_dec = classify_gates_and_blueprint(s1_rivals["cv_lasso"]["r2_pop"], s2_rivals["re_gamma"]["m5q"], s3_rivals["assort_lap"]["ratio"])

    drop1_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_gold["m5q"], s3_gold["ratio"])
    drop2_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_gold["ratio"])
    drop3_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"], s3_rivals["louvain"]["ratio"])
    drop2_over_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_rivals["cre_nb"]["m5q"], s3_gold["ratio"])

    drop12_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_gold["ratio"])
    drop13_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_gold["m5q"], s3_rivals["louvain"]["ratio"])
    drop23_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_rivals["louvain"]["ratio"])

    fix1_dec = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_rivals["louvain"]["ratio"])
    fix2_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_gold["m5q"], s3_rivals["louvain"]["ratio"])
    fix3_dec = classify_gates_and_blueprint(s1_rivals["raw_reml"]["r2_pop"], s2_rivals["fe_pois"]["m5q"], s3_gold["ratio"])

    # Step 1 variance components for live Excel formulas
    s1_sig_var = float(s1_gold["tau2"] * (s1_gold["r2_pop"] * s1_gold["sig2"] / max(1.0 - s1_gold["r2_pop"], 1e-9)) / max(s1_gold["tau2"], 1e-9))
    s1_eps_var = float(s1_gold["sig2"])
    s1_dll = float(s1_gold["ll"] - s1_rivals["raw_reml"]["ll"])

    figures = {
        "as_of": "2026-12-31",
        "effective_date": "2027-01-01",
        "organization": "Rheinbogen Analytics AG",
        "policy": "PEP-2027",
        "decision": gold_dec,
        "call_short": gold_dec["blueprint_code"],
        "settled_panel_rows": int(c2["settled_panel_rows"]),
        "r2_pop": round(float(s1_gold["r2_pop"]), 4),
        "sigma_irred": round(float(s1_gold["sigma_irred"]), 4),
        "gamma": round(float(s2_gold["gamma"]), 4),
        "m5q": round(float(s2_gold["m5q"]), 4),
        "e_within": round(float(s3_gold["e_within"]), 4),
        "e_between": round(float(s3_gold["e_between"]), 4),
        "ratio_fabric": round(float(s3_gold["ratio"]), 4),
        "margin_scale_lo": round(float(s1_gold["r2_pop"]) - core.L_SCALE_LO, 3),
        "margin_load_lo": round(float(s2_gold["m5q"]) - core.L_LOAD_LO, 2),
        "margin_load_hi": round(core.L_LOAD_HI - float(s2_gold["m5q"]), 2),
        "margin_fabric_lo": round(float(s3_gold["ratio"]) - core.L_FAB_LO, 2),
        "call_sentence": (
            f"Authorize Deployment Blueprint {gold_dec['blueprint_code']} ({gold_dec['blueprint_name']}, "
            f"CHF {gold_dec['capex_chf_m']:.1f}M) for the January 2027 KRONOS-7 rollout, rejecting all "
            "seven alternative blueprints (BP-2 through BP-8)."
        ),
        "counts": {
            "step1": c1,
            "step2": c2,
            "step3": c3,
        },
        "graded": {
            "r2_pop": round(float(s1_gold["r2_pop"]), 4),
            "r2_pop_disp": round(float(s1_gold["r2_pop"]), 3),
            "r2_pop_pct": round(100.0 * float(s1_gold["r2_pop"]), 1),
            "sigma_irred": round(float(s1_gold["sigma_irred"]), 4),
            "sigma_irred_disp": round(float(s1_gold["sigma_irred"]), 2),
            "gamma": round(float(s2_gold["gamma"]), 4),
            "gamma_disp": round(float(s2_gold["gamma"]), 3),
            "m5q": round(float(s2_gold["m5q"]), 4),
            "m5q_disp": round(float(s2_gold["m5q"]), 2),
            "e_within": round(float(s3_gold["e_within"]), 4),
            "e_within_disp": round(float(s3_gold["e_within"]), 1),
            "e_between": round(float(s3_gold["e_between"]), 4),
            "e_between_disp": round(float(s3_gold["e_between"]), 1),
            "ratio_fabric": round(float(s3_gold["ratio"]), 4),
            "ratio_fabric_disp": round(float(s3_gold["ratio"]), 2),
        },
        "bands": bands,
        "thresholds": {
            "scale_lo": core.L_SCALE_LO,
            "scale_hi": core.L_SCALE_HI,
            "load_lo": core.L_LOAD_LO,
            "load_hi": core.L_LOAD_HI,
            "fabric_lo": core.L_FAB_LO,
            "fabric_hi": core.L_FAB_HI,
        },
        "step1_detail": {
            "signal_var": round(s1_sig_var, 4),
            "irred_var": round(s1_eps_var, 4),
            "total_var_implied": round(s1_sig_var + s1_eps_var, 4),
            "sample_y_var": round(float(np.var(y1_lab, ddof=1)), 4),
            "sample_y_sd": round(float(np.std(y1_lab, ddof=1)), 3),
            "whitened_reml_ll": round(float(s1_gold["ll"]), 2),
            "raw_reml_ll": round(float(s1_rivals["raw_reml"]["ll"]), 2),
            "dll_whitened_vs_raw": round(s1_dll, 2),
            "top56_var_share_pct": round(100.0 * float(np.sum(ev1_u[-56:]) / np.sum(ev1_u)), 1),
            "seeds": {"ridge_5fold": 4171, "lasso_5fold": 4171},
            "variants": {k: {"r2_pop": round(v["r2_pop"], 4), "sigma_irred": round(v["sigma_irred"], 3)} for k, v in s1_vars.items()},
            "extra_valid_rivals": {k: {"r2_pop": round(v["r2_pop"], 4), "sigma_irred": round(v["sigma_irred"], 3)} for k, v in s1_extra.items()},
            "rivals": {k: {"r2_pop": round(v["r2_pop"], 4), "sigma_irred": round(v["sigma_irred"], 2)} for k, v in s1_rivals.items()},
        },
        "step2_detail": {
            "eta_ref": core.ETA_REF_S2,
            "mu0_ref": core.MU0_REF_S2,
            "c_shift": core.C_SHIFT_S2,
            "trajectory_q1_to_q5": [round(x, 4) for x in traj],
            "delta_ratios": [round(x, 4) for x in s2_gold["delta_ratios"]],
            "hansen_j": round(float(s2_gold["hansen_j"]), 2),
            "hansen_df": int(s2_gold["hansen_df"]),
            "zero_share_pct": round(100.0 * float(np.mean(Y2[:, 1:] == 0)), 1),
            "variants": {k: {"gamma": round(v["gamma"], 4), "m5q": round(v["m5q"], 2), "hansen_j": round(v["hansen_j"], 2), "hansen_df": int(v["hansen_df"])} for k, v in s2_vars.items()},
            "extra_valid_rivals": {k: {"gamma": round(v["gamma"], 4), "m5q": round(v["m5q"], 2), "hansen_j": round(v["hansen_j"], 2), "hansen_df": int(v["hansen_df"])} for k, v in s2_extra.items()},
            "rivals": {k: {"gamma": round(v["gamma"], 4), "m5q": round(v["m5q"], 2)} for k, v in s2_rivals.items()},
        },
        "step3_detail": {
            "bh_pos_neg_eigs": [round(float(x), 4) for x in bh_ev_pos if x < 0],
            "bh_neg_neg_eigs": [round(float(x), 4) for x in bh_ev_neg if x < 0],
            "within_pairs_count": int(150 * 149),
            "between_pairs_count": int(150 * 150),
            "em_iters_primary": 60,
            "em_iters_converged": 200,
            "seeds": {"kmeans": 4173, "gbdt": 41731, "louvain": 4173},
            "variants": {k: {"e_within": round(v["e_within"], 2), "e_between": round(v["e_between"], 2), "ratio": round(v["ratio"], 3)} for k, v in s3_vars.items()},
            "extra_valid_rivals": {k: {"e_within": round(v["e_within"], 2), "e_between": round(v["e_between"], 2), "ratio": round(v["ratio"], 3)} for k, v in s3_extra.items()},
            "rivals": {k: {"e_within": round(v["e_within"], 1), "e_between": round(v["e_between"], 1), "ratio": round(v["ratio"], 2)} for k, v in s3_rivals.items()},
        },
        "routes": {
            "golden": gold_dec,
            "rigorous_standard": rig_dec,
            "direct_raw": dir_dec,
            "calibrated": cal_dec,
            "cutoff": cut_dec,
            "generous": gen_dec,
            "hedge": hdg_dec,
            "drop_s1": drop1_dec,
            "drop_s2": drop2_dec,
            "drop_s2_over_cre_nb": drop2_over_dec,
            "drop_s3": drop3_dec,
            "drop_s1_s2": drop12_dec,
            "drop_s1_s3": drop13_dec,
            "drop_s2_s3": drop23_dec,
        },
        "blueprints": BLUEPRINT_META,
    }

    # Build effort.json conforming strictly to effort.py v6 rubric schema
    def _partly(b, pad=0.05):
        span = b[1] - b[0]
        return [round(b[0] - pad * span, 4), round(b[1] + pad * span, 4)]

    # Perturbations (+/-10% on each fitted input) confirming BP-1 stability
    p_s1_lo = classify_gates_and_blueprint(s1_gold["r2_pop"] * 0.90, s2_gold["m5q"], s3_gold["ratio"])["blueprint_code"]
    p_s1_hi = classify_gates_and_blueprint(s1_gold["r2_pop"] * 1.10, s2_gold["m5q"], s3_gold["ratio"])["blueprint_code"]
    p_s2_lo = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"] * 0.85, s3_gold["ratio"])["blueprint_code"]
    p_s2_hi = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"] * 1.15, s3_gold["ratio"])["blueprint_code"]
    p_s3_lo = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"], s3_gold["ratio"] * 0.85)["blueprint_code"]
    p_s3_hi = classify_gates_and_blueprint(s1_gold["r2_pop"], s2_gold["m5q"], s3_gold["ratio"] * 1.15)["blueprint_code"]

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {
                "title": "Full-feature population explainable variance ceiling and irreducible error floor",
                "hard": True,
                "share": 25.0,
            },
            "Step2": {
                "title": "Quarterly dynamic activity feedback elasticity and five-quarter cumulative trajectory",
                "hard": True,
                "share": 25.0,
            },
            "Step3": {
                "title": "Projected 2027 internal versus cross-tranche partner interaction load",
                "hard": True,
                "share": 25.0,
            },
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed telemetry, panel, and graph archives",
                "graded_as": "Instruction following",
                "figure": "settled_panel_rows",
                "depends": [],
                "independent": "Archive conformation rules stated in PEP-2027 §2",
                "golden": c2["settled_panel_rows"],
                "band": [c2["settled_panel_rows"], c2["settled_panel_rows"]],
                "partly": [c2["settled_panel_rows"], c2["settled_panel_rows"]],
                "passes": {
                    "quick": c2["raw_panel_rows"],
                    "careful": c2["settled_panel_rows"],
                    "thorough": c2["settled_panel_rows"],
                },
            },
            {
                "id": "R2a",
                "step": "Step1",
                "name": "Population explainable variance share R^2_pop",
                "graded_as": "Ask 1a",
                "figure": "r2_pop",
                "depends": ["R1"],
                "golden": round(float(s1_gold["r2_pop"]), 4),
                "band": bands["r2_pop"],
                "partly": _partly(bands["r2_pop"]),
                "precedent": ["N30", "N35"],
                "passes": {
                    "quick": round(float(s1_rivals["cv_ridge_raw"]["r2_pop"]), 4),
                    "careful": round(float(s1_rivals["raw_reml"]["r2_pop"]), 4),
                    "thorough": round(float(s1_gold["r2_pop"]), 4),
                },
            },
            {
                "id": "R2b",
                "step": "Step1",
                "name": "Irreducible residual standard deviation sigma_irred",
                "graded_as": "Ask 1b",
                "figure": "sigma_irred",
                "depends": ["R1"],
                "golden": round(float(s1_gold["sigma_irred"]), 4),
                "band": bands["sigma_irred"],
                "partly": _partly(bands["sigma_irred"]),
                "precedent": ["N30", "N35"],
                "passes": {
                    "quick": round(float(s1_rivals["cv_ridge_raw"]["sigma_irred"]), 4),
                    "careful": round(float(s1_rivals["raw_reml"]["sigma_irred"]), 4),
                    "thorough": round(float(s1_gold["sigma_irred"]), 4),
                },
            },
            {
                "id": "R3a",
                "step": "Step2",
                "name": "Structural quarterly activity feedback elasticity gamma",
                "graded_as": "Ask 2a",
                "figure": "gamma",
                "depends": ["R1"],
                "golden": round(float(s2_gold["gamma"]), 4),
                "band": bands["gamma"],
                "partly": _partly(bands["gamma"]),
                "precedent": ["N01", "N02"],
                "passes": {
                    "quick": round(float(s2_rivals["pooled_nb"]["gamma"]), 4),
                    "careful": round(float(s2_rivals["fe_pois"]["gamma"]), 4),
                    "thorough": round(float(s2_gold["gamma"]), 4),
                },
            },
            {
                "id": "R3b",
                "step": "Step2",
                "name": "Five-quarter cumulative activity trajectory M_5q",
                "graded_as": "Ask 2b",
                "figure": "m5q",
                "depends": ["R1"],
                "golden": round(float(s2_gold["m5q"]), 4),
                "band": bands["m5q"],
                "partly": _partly(bands["m5q"]),
                "precedent": ["N01", "N02"],
                "passes": {
                    "quick": round(float(s2_rivals["pooled_nb"]["m5q"]), 4),
                    "careful": round(float(s2_rivals["fe_pois"]["m5q"]), 4),
                    "thorough": round(float(s2_gold["m5q"]), 4),
                },
            },
            {
                "id": "R4a",
                "step": "Step3",
                "name": "Projected 2027 internal within-tranche interactions E_within",
                "graded_as": "Ask 3a",
                "figure": "e_within",
                "depends": ["R1"],
                "golden": round(float(s3_gold["e_within"]), 4),
                "band": bands["e_within"],
                "partly": _partly(bands["e_within"]),
                "precedent": ["N29"],
                "passes": {
                    "quick": round(float(s3_rivals["config"]["e_within"]), 4),
                    "careful": round(float(s3_rivals["louvain"]["e_within"]), 4),
                    "thorough": round(float(s3_gold["e_within"]), 4),
                },
            },
            {
                "id": "R4b",
                "step": "Step3",
                "name": "Projected 2027 cross-tranche interactions E_between",
                "graded_as": "Ask 3b",
                "figure": "e_between",
                "depends": ["R1"],
                "golden": round(float(s3_gold["e_between"]), 4),
                "band": bands["e_between"],
                "partly": _partly(bands["e_between"]),
                "precedent": ["N29"],
                "passes": {
                    "quick": round(float(s3_rivals["config"]["e_between"]), 4),
                    "careful": round(float(s3_rivals["louvain"]["e_between"]), 4),
                    "thorough": round(float(s3_gold["e_between"]), 4),
                },
            },
            {
                "id": "R6",
                "name": "2027 KRONOS-7 deployment blueprint authorization",
                "graded_as": "Recommendation",
                "figure": "call_short",
                "depends": ["R2a", "R2b", "R3a", "R3b", "R4a", "R4b"],
                "golden": gold_dec["blueprint_code"],
                "band": [gold_dec["blueprint_code"]],
                "partly": [],
                "precedent": ["N30", "N01", "N29"],
                "passes": {
                    "quick": dir_dec["blueprint_code"],
                    "careful": rig_dec["blueprint_code"],
                    "thorough": gold_dec["blueprint_code"],
                },
            },
        ],
        "hints": [
            {
                "sentence": "The labeled 460-feature predictors are anisotropic and true coefficients anti-align with top feature principal components",
                "rescues": ["R2a", "R2b"],
            },
            {
                "sentence": "Quarterly account counts exhibit bimodal permanent heterogeneity correlated with pre-sample activity and multiplicative feedback",
                "rescues": ["R3a", "R3b"],
            },
            {
                "sentence": "The sparse heavy-tailed core partner graph combines a disassortative role pair with an assortative role block",
                "rescues": ["R4a", "R4b"],
            },
        ],
        "routes": [
            {"name": "Golden (Whitened REML + Wooldridge 2-step GMM + Bethe-Hessian DC-SBM EM)", "answer": [gold_dec["blueprint_code"]], "golden": True},
            {"name": "Rigorous standard (Raw-X REML + Conditional FE Poisson + Louvain)", "answer": [rig_dec["blueprint_code"]]},
            {"name": "Direct raw (CV-Ridge + Pooled NB + Configuration model)", "answer": [dir_dec["blueprint_code"]]},
            {"name": "Calibrated (Whitened CV-Ridge + Poly3 CRE-Poisson + Local GBDT)", "answer": [cal_dec["blueprint_code"]]},
            {"name": "Cutoff (Top-56 PCR + Linear AB + Unregularized both-ends Laplacian)", "answer": [cut_dec["blueprint_code"]]},
            {"name": "Generous (In-sample interpolation + Poly3 CRE-NB + Pure bipartite)", "answer": [gen_dec["blueprint_code"]]},
            {"name": "Hedge (CV-Lasso + RE Gamma-Poisson + Assortative Laplacian)", "answer": [hdg_dec["blueprint_code"]]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Primary (Whitened REML + Wooldridge 2s + BH-EM)", "answer": [gold_dec["blueprint_code"]]},
                {"name": "Alt 1 (EigenPrism minimax + Wooldridge 1s + Tau-Lap EM)", "answer": [classify_gates_and_blueprint(s1_vars["eigenprism_minimax"]["r2_pop"], s2_vars["wooldridge_1s_std"]["m5q"], s3_vars["tau10_em"]["ratio"])["blueprint_code"]]},
                {"name": "Alt 2 (Ledoit-Wolf REML + BGW 2s scaled-ratio + NB-EM)", "answer": [classify_gates_and_blueprint(s1_vars["whitened_reml_lw"]["r2_pop"], s2_vars["scaled_ratio_2s_std"]["m5q"], s3_vars["nb_em"]["ratio"])["blueprint_code"]]},
                {"name": "Alt 3 (2-block Whitened REML + Wooldridge ext + BH-Greedy)", "answer": [classify_gates_and_blueprint(s1_vars["whitened_2block_reml"]["r2_pop"], s2_vars["wooldridge_2s_ext"]["m5q"], s3_vars["bh_greedy"]["ratio"])["blueprint_code"]]},
            ],
            "shortcuts": [
                {"name": "Rigorous standard (Raw-X REML + FE Poisson + Louvain)", "answer": [rig_dec["blueprint_code"]]},
                {"name": "Direct raw (CV-Ridge + Pooled NB + Config)", "answer": [dir_dec["blueprint_code"]]},
                {"name": "Generous (Over-interp + CRE-NB + Pure bipartite)", "answer": [gen_dec["blueprint_code"]]},
            ],
            "perturbations": [
                {"input": "Step 1 R^2_pop -10%", "answer": [p_s1_lo]},
                {"input": "Step 1 R^2_pop +10%", "answer": [p_s1_hi]},
                {"input": "Step 2 M_5q -15%", "answer": [p_s2_lo]},
                {"input": "Step 2 M_5q +15%", "answer": [p_s2_hi]},
                {"input": "Step 3 ratio -15%", "answer": [p_s3_lo]},
                {"input": "Step 3 ratio +15%", "answer": [p_s3_hi]},
            ],
        },
        "factorial": {
            "golden_answer": [gold_dec["blueprint_code"]],
            "reflex_route": {"answer": [rig_dec["blueprint_code"]]},
            "pairs": [
                {"steps": ["Step1", "Step2"], "answer": [drop12_dec["blueprint_code"]]},
                {"steps": ["Step1", "Step3"], "answer": [drop13_dec["blueprint_code"]]},
                {"steps": ["Step2", "Step3"], "answer": [drop23_dec["blueprint_code"]]},
            ],
            "judgments": [
                {
                    "id": "J1",
                    "name": "Unlabeled-covariance whitening for p > n signal-floor recovery",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["N30", "N35"],
                    "dropped": {"answer": [drop1_dec["blueprint_code"]], "results_moved": ["R2a", "R2b"]},
                    "alone": {"answer": [fix1_dec["blueprint_code"]], "results_rescued": ["R2a", "R2b"]},
                },
                {
                    "id": "J2",
                    "name": "Chamberlain/Wooldridge multiplicative quasi-differenced GMM on T=4 count panel",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["N01", "N02"],
                    "dropped": {"answer": [drop2_dec["blueprint_code"]], "results_moved": ["R3a", "R3b"]},
                    "alone": {"answer": [fix2_dec["blueprint_code"]], "results_rescued": ["R3a", "R3b"]},
                },
                {
                    "id": "J3",
                    "name": "Bethe-Hessian spectral redemption and Poisson DC-SBM EM on sparse mixed-sign graph",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["N29"],
                    "dropped": {"answer": [drop3_dec["blueprint_code"]], "results_moved": ["R4a", "R4b"]},
                    "alone": {"answer": [fix3_dec["blueprint_code"]], "results_rescued": ["R4a", "R4b"]},
                },
                {
                    "id": "J4",
                    "name": "PEP-2027 archive eligibility conformation and Ratified_Nov2026 schedule authority",
                    "kind": "reflex",
                    "precedent": ["R16"],
                },
            ],
        },
    }

    if write_outputs:
        fig_path = os.path.join(HERE, "figures.json")
        eff_path = os.path.join(HERE, "effort.json")
        with open(fig_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(figures, f, indent=2)
            f.write("\n")
        with open(eff_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(effort, f, indent=2)
            f.write("\n")
        print(f"analysis.py: wrote {fig_path} and {eff_path}")
        print(
            f"  GOLDEN CALL: {gold_dec['label']} | "
            f"R^2_pop={figures['graded']['r2_pop_disp']} (sig={figures['graded']['sigma_irred_disp']}) | "
            f"gamma={figures['graded']['gamma_disp']} (M_5q={figures['graded']['m5q_disp']}) | "
            f"E_w={figures['graded']['e_within_disp']}, E_b={figures['graded']['e_between_disp']} (ratio={figures['graded']['ratio_fabric_disp']})"
        )

    return figures, effort


if __name__ == "__main__":
    run_analysis()
