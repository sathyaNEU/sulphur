#!/usr/bin/env python3
"""
analysis.py -- Reads ONLY from target/ (conformed strictly per SAP-2027),
runs all golden estimators, 13-variant batteries, shortcuts, and falsification
checks, and writes generator/figures.json and generator/effort.json from the
exact same computed objects.
"""
import csv
import json
import sqlite3
from itertools import combinations
from pathlib import Path

import numpy as np
import openpyxl
from scipy import optimize, special, stats

import core


def load_ratified_tracks(target_dir):
    wb = openpyxl.load_workbook(Path(target_dir) / "deployment_tracks_2027.xlsx", data_only=True)
    ws = wb["Ratified_Nov2026"]
    compute_lines = [float(ws["D6"].value), float(ws["D7"].value)]
    reserve_lines = [float(ws["D13"].value), float(ws["D14"].value)]
    unit_penalty = float(ws["B20"].value)
    base_rate = float(ws["B22"].value)
    batch_size = int(ws["B23"].value)
    breach_cut = int(ws["B24"].value)
    return {
        "compute_lines": compute_lines,
        "reserve_lines": reserve_lines,
        "tier1_fund_m": float(ws["E13"].value),
        "tier2_fund_m": float(ws["E14"].value),
        "unit_penalty_m": unit_penalty,
        "base_rate": base_rate,
        "batch_size": batch_size,
        "breach_cut": breach_cut,
    }


def load_step1_conformed(target_dir):
    reg_path = Path(target_dir) / "pipeline_registry_2026.tsv"
    prof_path = Path(target_dir) / "pipeline_cycle_profiles_2026.csv"

    raw_reg = []
    with reg_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            raw_reg.append(r)

    # Keep highest run_revision per run_id, then require run_status == COMPLETED
    latest = {}
    for r in raw_reg:
        rid = r["run_id"]
        rev = int(r["run_revision"])
        if rid not in latest or rev > int(latest[rid]["run_revision"]):
            latest[rid] = r

    completed = {rid: r for rid, r in latest.items() if r["run_status"] == "COMPLETED"}
    aborted_n = sum(1 for r in latest.values() if r["run_status"] == "ABORTED")
    superseded_n = len(raw_reg) - len(latest)

    run_order = sorted(completed.keys())
    idx_map = {rid: i for i, rid in enumerate(run_order)}
    N1, T1 = len(run_order), 60
    Y_obs = np.full((N1, T1), np.nan, dtype=float)
    Y_total = np.full((N1, T1), np.nan, dtype=float)
    t_grid = np.zeros(T1, dtype=float)
    raw_prof_rows = 0
    kept_prof_rows = 0

    with prof_path.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_prof_rows += 1
            rid = r["run_id"]
            if rid not in completed:
                continue
            if int(r["run_revision"]) != int(completed[rid]["run_revision"]):
                continue
            i = idx_map[rid]
            t = int(r["step_idx"])
            tot = float(r["total_cu"])
            sb = float(completed[rid]["standby_cu"])
            Y_total[i, t] = tot
            Y_obs[i, t] = tot - sb
            t_grid[t] = float(r["cycle_frac"])
            kept_prof_rows += 1

    assert not np.any(np.isnan(Y_obs)), "Missing active_cu cells in conformed Step 1 matrix"
    s_dense = np.linspace(0.0, 1.0, 1001)
    obs_mean = float(np.mean(Y_obs))
    return {
        "Y_obs": Y_obs,
        "Y_total": Y_total,
        "t_grid": t_grid,
        "s_dense": s_dense,
        "obs_mean": obs_mean,
        "counts": {
            "raw_registry_rows": len(raw_reg),
            "unique_runs": len(latest),
            "completed_runs": N1,
            "aborted_runs": aborted_n,
            "superseded_revisions": superseded_n,
            "raw_profile_rows": raw_prof_rows,
            "conformed_profile_rows": kept_prof_rows,
        },
    }


def load_step2_conformed(target_dir):
    reg = json.loads((Path(target_dir) / "model_calibration_registry_2026.json").read_text(encoding="utf-8"))
    model_ids = [m["model_id"] for m in reg["models"]]
    m_idx = {mid: i for i, mid in enumerate(model_ids)}
    M = len(model_ids)

    rows = []
    with (Path(target_dir) / "shadow_triple_scores_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(r)

    N2 = len(rows)
    P_obs = np.full((N2, M), np.nan, dtype=float)
    obs_mask = np.zeros((N2, M), dtype=bool)
    Y_sim = np.zeros(N2, dtype=int)
    q1_norm = 0
    triples_seen = set()

    for i, r in enumerate(rows):
        d = r["eval_date"]
        scale = 100.0 if d < "2026-04-01" else 1.0
        if scale == 100.0:
            q1_norm += 1
        a, b, c = m_idx[r["model_a"]], m_idx[r["model_b"]], m_idx[r["model_c"]]
        pa = float(r["score_a"]) / scale
        pb = float(r["score_b"]) / scale
        pc = float(r["score_c"]) / scale
        P_obs[i, a], P_obs[i, b], P_obs[i, c] = pa, pb, pc
        obs_mask[i, [a, b, c]] = True
        Y_sim[i] = int(r["settled_anomaly_y"])
        triples_seen.add(tuple(sorted((a, b, c))))

    triples = sorted(triples_seen)
    return {
        "P_obs": P_obs,
        "obs_mask": obs_mask,
        "Y_sim": Y_sim,
        "triples": triples,
        "M": M,
        "N2": N2,
        "model_ids": model_ids,
        "counts": {
            "total_shadow_rows": N2,
            "q1_percentage_rows_normalized": q1_norm,
            "q2_q4_native_rows": N2 - q1_norm,
            "active_models": M,
            "unique_triples": len(triples),
            "empirical_anomaly_rate": float(np.mean(Y_sim)),
        },
    }


def load_step3_conformed(target_dir, tracks):
    db_path = Path(target_dir) / "batch_settlement_audits_2026.sqlite"
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()
    cur.execute("SELECT batch_id, batch_date, hub_code, audit_version, txn_count, exception_count, audit_status FROM batch_audit_totals;")
    all_audits = cur.fetchall()
    conn.close()

    latest = {}
    for row in all_audits:
        bid, bdate, hub, ver, n_tx, k_exc, st = row
        if bid not in latest or ver > latest[bid][3]:
            latest[bid] = row
    finalized = {bid: row for bid, row in latest.items() if row[6] == "FINALIZED"}
    superseded_aud = len(all_audits) - len(finalized)

    by_batch = {bid: [] for bid in finalized}
    raw_feat_rows = 0
    with (Path(target_dir) / "batch_transaction_features_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            raw_feat_rows += 1
            bid = r["batch_id"]
            if bid in by_batch:
                by_batch[bid].append((
                    int(r["txn_seq"]),
                    float(r["f1_exposure"]),
                    float(r["f2_velocity"]),
                    float(r["f3_counterparty"]),
                    float(r["f4_liquidity"]),
                ))

    batch_ids = sorted(finalized.keys())
    X_list, K_list, n_list = [], [], []
    Xbar_l, Xsd_l, Xcov_l = [], [], []
    for bid in batch_ids:
        recs = sorted(by_batch[bid], key=lambda x: x[0])
        Xb = np.array([[x[1], x[2], x[3], x[4]] for x in recs], dtype=float)
        nb = len(Xb)
        assert nb == finalized[bid][4], f"Batch {bid} count mismatch"
        kb = int(finalized[bid][5])
        X_list.append(Xb)
        K_list.append(kb)
        n_list.append(nb)
        Xbar_l.append(np.mean(Xb, axis=0))
        Xsd_l.append(np.std(Xb, axis=0))
        cm = np.cov(Xb, rowvar=False)
        Xcov_l.append(np.array([cm[i, j] for i in range(4) for j in range(i + 1, 4)]))

    K_arr = np.array(K_list, dtype=float)
    n_arr = np.array(n_list, dtype=float)
    max_n = int(np.max(n_arr))
    X_pad = np.zeros((len(batch_ids), max_n, 4), dtype=float)
    M_pad = np.zeros((len(batch_ids), max_n), dtype=float)
    for b in range(len(batch_ids)):
        X_pad[b, : int(n_arr[b])] = X_list[b]
        M_pad[b, : int(n_arr[b])] = 1.0

    # Load scheduled 2027 stress batches
    s27_map = {}
    s27_rows = 0
    with (Path(target_dir) / "scheduled_2027_stress_batches.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s27_rows += 1
            bid = r["batch_id"]
            s27_map.setdefault(bid, []).append((
                int(r["txn_seq"]),
                float(r["f1_exposure"]),
                float(r["f2_velocity"]),
                float(r["f3_counterparty"]),
                float(r["f4_liquidity"]),
            ))
    s27_ids = sorted(s27_map.keys())
    n27 = tracks["batch_size"]
    X27 = np.zeros((len(s27_ids), n27, 4), dtype=float)
    Xcov27 = np.zeros((len(s27_ids), 6), dtype=float)
    for b, bid in enumerate(s27_ids):
        recs = sorted(s27_map[bid], key=lambda x: x[0])
        X27[b] = np.array([[x[1], x[2], x[3], x[4]] for x in recs], dtype=float)
        cm = np.cov(X27[b], rowvar=False)
        Xcov27[b] = np.array([cm[i, j] for i in range(4) for j in range(i + 1, 4)])

    return {
        "X_list": X_list,
        "X_pad": X_pad,
        "M_pad": M_pad,
        "K_arr": K_arr,
        "n_arr": n_arr,
        "Xbar": np.array(Xbar_l),
        "Xsd": np.array(Xsd_l),
        "Xcov": np.array(Xcov_l),
        "X27": X27,
        "Xbar27": np.mean(X27, axis=1),
        "Xsd27": np.std(X27, axis=1),
        "Xcov27": Xcov27,
        "B_27": len(s27_ids),
        "n27": n27,
        "k_cut": tracks["breach_cut"],
        "counts": {
            "raw_audit_rows": len(all_audits),
            "superseded_prelim_audits": superseded_aud,
            "finalized_hist_batches": len(batch_ids),
            "hist_txn_rows": raw_feat_rows,
            "hist_total_exceptions": int(np.sum(K_arr)),
            "scheduled_2027_batches": len(s27_ids),
            "scheduled_2027_rows": s27_rows,
        },
    }


def classify_mandate(kappa, exposure_m, tracks):
    c_lo, c_hi = tracks["compute_lines"]
    r_lo, r_hi = tracks["reserve_lines"]
    if kappa < c_lo:
        posture = "Standard Compute"
        p_code = "CP-0"
    elif kappa < c_hi:
        posture = "Burst-Elastic Compute"
        p_code = "CP-1"
    else:
        posture = "Dedicated-Peak Compute"
        p_code = "CP-2"

    if exposure_m < r_lo:
        reserve = "Tier-1 Standard Reserve"
        r_code = "RT-1"
        fund_m = tracks["tier1_fund_m"]
        status = "AUTHORIZED"
    elif exposure_m < r_hi:
        reserve = "Tier-2 Elevated SLA Reserve"
        r_code = "RT-2"
        fund_m = tracks["tier2_fund_m"]
        status = "AUTHORIZED"
    else:
        reserve = "Tier-3 Containment / Hold"
        r_code = "RT-3"
        fund_m = 0.0
        status = "HELD_IN_CONTAINMENT"

    label = f"{status} | {posture} | {reserve}"
    return {
        "rollout_status": status,
        "compute_posture_code": p_code,
        "compute_posture": posture,
        "reserve_tier_code": r_code,
        "reserve_tier": reserve,
        "funded_reserve_aud_m": fund_m,
        "call_label": label,
    }


def _band_with_floor(val, fam_vals, floor_frac=0.03):
    lo = min(min(fam_vals), val * (1.0 - floor_frac))
    hi = max(max(fam_vals), val * (1.0 + floor_frac))
    return [float(lo), float(hi)]


def run_analysis(task_dir):
    task_dir = Path(task_dir)
    target_dir = task_dir / "target"
    tracks = load_ratified_tracks(target_dir)

    w1 = load_step1_conformed(target_dir)
    w2 = load_step2_conformed(target_dir)
    w3 = load_step3_conformed(target_dir, tracks)

    # ---------------- STEP 1 ----------------
    s1_primary = core.fit_warped_fpca_em(
        w1["Y_obs"], w1["t_grid"], w1["s_dense"],
        basis_kind="rbf", n_basis=26, pen=0.30, n_la=31, n_c=11, n_iter=45,
    )
    s1_variants = [("rbf26_pen03", s1_primary["peak"], s1_primary["kappa"])]
    for label, kw in [
        ("rbf22_pen03", dict(basis_kind="rbf", n_basis=22, pen=0.30, n_iter=45)),
        ("rbf30_pen03", dict(basis_kind="rbf", n_basis=30, pen=0.30, n_iter=45)),
        ("rbf26_pen06", dict(basis_kind="rbf", n_basis=26, pen=0.60, n_iter=45)),
        ("rbf26_pen015", dict(basis_kind="rbf", n_basis=26, pen=0.15, n_iter=45)),
        ("rbf26_grid37x13", dict(basis_kind="rbf", n_basis=26, pen=0.30, n_la=37, n_c=13, n_iter=40)),
        ("rbf26_grid25x9", dict(basis_kind="rbf", n_basis=26, pen=0.30, n_la=25, n_c=9, n_iter=45)),
        ("rbf26_corr", dict(basis_kind="rbf", n_basis=26, pen=0.30, allow_corr=True, n_iter=45)),
        ("bspline20", dict(basis_kind="bspline", n_basis=20, pen=0.30, n_iter=45)),
        ("bspline16", dict(basis_kind="bspline", n_basis=16, pen=0.30, n_iter=45)),
        ("cosine22", dict(basis_kind="cosine", n_basis=22, pen=1.0, n_iter=45)),
        ("power_wide", dict(basis_kind="rbf", n_basis=26, pen=0.30, warp_family="power_wide", n_iter=45)),
    ]:
        r = core.fit_warped_fpca_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"], **kw)
        s1_variants.append((label, r["peak"], r["kappa"]))
    r_param = core.fit_parametric_2bump_em(w1["Y_obs"], w1["t_grid"], w1["s_dense"])
    s1_variants.append(("param_2bump", r_param["peak"], r_param["kappa"]))

    s1_rivals = core.fit_step1_rivals(w1)
    agg_resid_sd = float(np.sqrt(np.mean((w1["Y_obs"] - np.mean(w1["Y_obs"], axis=0, keepdims=True)) ** 2)))

    # ---------------- STEP 2 ----------------
    s2 = core.fit_step2_all(w2)
    v_hat, Sigma_hat = s2["v_hat"], s2["Sigma_hat"]
    Q_obs = np.where(w2["obs_mask"], stats.norm.ppf(np.clip(w2["P_obs"], 1e-7, 1.0 - 1e-7)), np.nan)
    emp_bs_l, pred_bs_l, lin_bs_l, nb_bs_l = [], [], [], []
    for tr in w2["triples"]:
        tr_l = list(tr)
        rows_tr = np.all(w2["obs_mask"][:, tr_l], axis=1)
        y_r = w2["Y_sim"][rows_tr].astype(float)
        P_r = w2["P_obs"][rows_tr][:, tr_l]
        Q_r = Q_obs[rows_tr][:, tr_l]
        S_r = Q_r * np.sqrt(1.0 - v_hat[tr_l])[None, :] + core.TAU_Y
        w3_opt = np.linalg.solve(Sigma_hat[np.ix_(tr_l, tr_l)], v_hat[tr_l])
        V3 = float(v_hat[tr_l] @ w3_opt)
        p3_opt = stats.norm.cdf((S_r @ w3_opt - core.TAU_Y) / np.sqrt(1.0 - V3))
        p3_lin = np.mean(P_r, axis=1)
        lo3 = special.logit(np.clip(P_r, 1e-7, 1.0 - 1e-7))
        p3_nb = special.expit(np.sum(lo3, axis=1) - 2.0 * special.logit(tracks["base_rate"]))
        emp_bs_l.append(float(np.mean((y_r - p3_opt) ** 2)))
        pred_bs_l.append(float(np.mean(p3_opt * (1.0 - p3_opt))))
        lin_bs_l.append(float(np.mean((y_r - p3_lin) ** 2)))
        nb_bs_l.append(float(np.mean((y_r - p3_nb) ** 2)))
    s2["f2_check"] = {
        "emp_opt_brier": float(np.mean(emp_bs_l)),
        "pred_opt_brier": float(np.mean(pred_bs_l)),
        "lin_brier": float(np.mean(lin_bs_l)),
        "nb_brier": float(np.mean(nb_bs_l)),
    }

    # True out-of-sample Y evaluation of linear pool and average log-odds (deterministic seed 18806)
    rng_mc2 = np.random.default_rng(core.SEED + 202)
    full_c2 = np.zeros((10, 10))
    full_c2[0, 0] = 1.0
    full_c2[0, 1:] = v_hat
    full_c2[1:, 0] = v_hat
    full_c2[1:, 1:] = Sigma_hat
    ev2, ec2 = np.linalg.eigh(full_c2)
    full_c2 = (ec2 * np.maximum(ev2, 1e-6)) @ ec2.T
    ZS_mc2 = rng_mc2.multivariate_normal(np.zeros(10), full_c2, size=400000)
    Y_mc2 = (ZS_mc2[:, 0] > core.TAU_Y).astype(float)
    P_mc2 = stats.norm.cdf((ZS_mc2[:, 1:] - core.TAU_Y) / np.sqrt(1.0 - v_hat)[None, :])
    p_lin2 = np.mean(P_mc2, axis=1)
    thr_lin2 = np.quantile(p_lin2, 0.90)
    c9_lin_true_y = float(np.mean(Y_mc2[p_lin2 >= thr_lin2]) * (np.mean(p_lin2 >= thr_lin2) / np.mean(Y_mc2)))
    bss_lin_true_y = float(1.0 - np.mean((Y_mc2 - p_lin2) ** 2) / (np.mean(Y_mc2) * (1.0 - np.mean(Y_mc2))))
    lo_mc2 = special.logit(np.clip(P_mc2, 1e-7, 1.0 - 1e-7))
    p_alo2 = special.expit(np.mean(lo_mc2, axis=1))
    thr_alo2 = np.quantile(p_alo2, 0.90)
    c9_alo_true_y = float(np.mean(Y_mc2[p_alo2 >= thr_alo2]) * (np.mean(p_alo2 >= thr_alo2) / np.mean(Y_mc2)))
    bss_alo_true_y = float(1.0 - np.mean((Y_mc2 - p_alo2) ** 2) / (np.mean(Y_mc2) * (1.0 - np.mean(Y_mc2))))

    # Strictly PSD pairwise-correlation reconstruction (zero eigenvalue clamping needed)
    Sig_psd = np.diag(v_hat)
    for a in range(w2["M"]):
        for b in range(a + 1, w2["M"]):
            both = w2["obs_mask"][:, a] & w2["obs_mask"][:, b]
            r_ab = float(np.corrcoef(Q_obs[both, a], Q_obs[both, b])[0, 1])
            Sig_psd[a, b] = Sig_psd[b, a] = np.sqrt(v_hat[a] * v_hat[b]) * r_ab
    V9_psd = float(v_hat @ np.linalg.solve(Sig_psd, v_hat))
    c9_psd = core.top10_capture_probit(V9_psd)
    bss_psd = core.brier_skill_probit(V9_psd)

    # ---------------- STEP 3 ----------------
    s3 = core.fit_step3_all(w3)

    # Exact Poisson-Binomial historical batch likelihood variant (vectorized DP over all 600x25 slices)
    gz25, gp25 = core._gh_nodes(25)
    lgp25 = np.log(gp25)
    X_pad3, M_pad3 = w3["X_pad"], w3["M_pad"]
    K_idx3 = w3["K_arr"].astype(int)
    B3, max_n3, _ = X_pad3.shape
    b_arange3 = np.arange(B3)

    def _nll_exact_pb_hist(params):
        b0 = params[0]
        b = params[1:5]
        tau = np.exp(np.clip(params[5], -5.0, 2.5))
        lin = (b0 + np.einsum("bnd,d->bn", X_pad3, b))[:, :, None] + tau * gz25[None, None, :]
        p = special.expit(lin) * M_pad3[:, :, None]
        dp = np.zeros((B3, 25, max_n3 + 1), dtype=float)
        dp[:, :, 0] = 1.0
        for t in range(max_n3):
            pt = p[:, t, :, None]
            dp[:, :, 1:] = dp[:, :, 1:] * (1.0 - pt) + dp[:, :, :-1] * pt
            dp[:, :, 0] *= 1.0 - pt[:, :, 0]
        pk = np.maximum(dp[b_arange3, :, K_idx3], 1e-300)
        return -float(np.sum(special.logsumexp(np.log(pk) + lgp25[None, :], axis=1)))

    b3_init = np.append(s3["golden"][2], np.log(s3["golden"][3]))
    res_epb = optimize.minimize(_nll_exact_pb_hist, b3_init, method="BFGS", options={"maxiter": 35, "gtol": 1e-3})
    br_epb, ex_epb = core.predict_llp_breaches(res_epb.x[:5], float(np.exp(res_epb.x[5])), w3["X27"], k_cut=w3["k_cut"])
    s3["variants"].append(("exact_pb_hist_gh25", float(br_epb), float(ex_epb)))

    # ---------------- COMBINE & BANDS ----------------
    p_g, k_g = float(s1_primary["peak"]), float(s1_primary["kappa"])
    c9_g, bss_g, v9_g = [float(x) for x in s2["golden"]]
    br_g, ex_g, b3_g, t3_g, ll3_g = s3["golden"]
    br_g, ex_g, t3_g, ll3_g = float(br_g), float(ex_g), float(t3_g), float(ll3_g)

    def sla_exp(c9, br):
        return float((1.0 - c9) * br * tracks["unit_penalty_m"])

    exp_g = sla_exp(c9_g, br_g)
    mandate_g = classify_mandate(k_g, exp_g, tracks)

    fam_p = [float(v[1]) for v in s1_variants]
    fam_k = [float(v[2]) for v in s1_variants]
    fam_c9 = [float(v[1]) for v in s2["variants"]]
    fam_bss = [float(v[2]) for v in s2["variants"]]
    fam_br = [float(v[1]) for v in s3["variants"]]
    fam_ex = [float(v[2]) for v in s3["variants"]]
    fam_exp = [sla_exp(c, b) for c, b in zip(fam_c9, fam_br)] + [
        sla_exp(min(fam_c9), max(fam_br)),
        sla_exp(max(fam_c9), min(fam_br)),
    ]

    band_p = _band_with_floor(p_g, fam_p, 0.03)
    band_k = _band_with_floor(k_g, fam_k, 0.03)
    band_c9 = _band_with_floor(c9_g, fam_c9, 0.03)
    band_bss = _band_with_floor(bss_g, fam_bss, 0.03)
    band_br = _band_with_floor(br_g, fam_br, 0.03)
    band_ex = _band_with_floor(ex_g, fam_ex, 0.03)

    # Shortcuts & rivals
    p_agg, k_agg = [float(x) for x in s1_rivals["agg"]]
    p_raw, k_raw = [float(x) for x in s1_rivals["raw_max"]]
    p_spl, k_spl = [float(x) for x in s1_rivals["spline_max"]]
    p_fpca, k_fpca = [float(x) for x in s1_rivals["fpca_mp"]]
    p_cc, k_cc = [float(x) for x in s1_rivals["rigid_cc"]]
    p_1tpl, k_1tpl, sig_1tpl, ll_1tpl = [float(x) for x in s1_rivals["one_tpl"]]

    c9_lin, bss_lin = [float(x) for x in s2["rivals"]["linear_pool"]]
    c9_alo, bss_alo = [float(x) for x in s2["rivals"]["avg_log_odds"]]
    c9_acc, bss_acc = [float(x) for x in s2["rivals"]["acc_wt_probit"]]
    c9_eq, bss_eq = [float(x) for x in s2["rivals"]["equal_wt_probit"]]
    c9_3m, bss_3m = [float(x) for x in s2["rivals"]["three_mod_mean"]]
    c9_nb, bss_nb = [float(x) for x in s2["rivals"]["naive_bayes_indep"]]

    br_glmm, ex_glmm, ll_glmm = [float(x) for x in s3["rivals"]["batch_glmm"]]
    br_14, ex_14, ll_14 = [float(x) for x in s3["rivals"]["batch_14feat_glmm"]]
    br_glm, ex_glm = [float(x) for x in s3["rivals"]["batch_glm"]]
    br_pl, ex_pl, ll_pl = [float(x) for x in s3["rivals"]["plain_llp_tau0"]]
    br_jl, ex_jl = [float(x) for x in s3["rivals"]["joined_logit"]]
    br_cut70, ex_cut70 = [float(x) for x in s3["rivals"]["cut_rivals"]["cov_q70"]]

    # Exposure under routes
    exp_reflex = sla_exp(c9_lin, br_glmm)
    exp_rigorous = sla_exp(c9_acc, br_14)
    exp_direct = sla_exp(c9_3m, br_jl)
    exp_drop_s2 = sla_exp(c9_lin, br_g)
    exp_drop_s3 = sla_exp(c9_g, br_glmm)
    exp_s2_over = sla_exp(c9_nb, br_g)
    exp_s3_over = sla_exp(c9_g, br_pl)
    exp_s2_eq = sla_exp(c9_eq, br_g)
    exp_s3_14 = sla_exp(c9_g, br_14)

    m_reflex = classify_mandate(k_agg, exp_reflex, tracks)
    m_rigorous = classify_mandate(k_spl, exp_rigorous, tracks)
    m_direct = classify_mandate(k_raw, exp_direct, tracks)
    m_drop_s1 = classify_mandate(k_agg, exp_g, tracks)
    m_drop_s2 = classify_mandate(k_g, exp_drop_s2, tracks)
    m_drop_s3 = classify_mandate(k_g, exp_drop_s3, tracks)
    m_fix_s1 = classify_mandate(k_g, exp_reflex, tracks)
    m_fix_s2 = classify_mandate(k_agg, exp_drop_s3, tracks)
    m_fix_s3 = classify_mandate(k_agg, exp_drop_s2, tracks)
    m_s1_over = classify_mandate(k_1tpl, exp_g, tracks)
    m_s2_over = classify_mandate(k_g, exp_s2_over, tracks)
    m_s3_over = classify_mandate(k_g, exp_s3_over, tracks)

    # Pairwise correlation matrix summary for Step 2
    sd_v = np.sqrt(np.diag(Sigma_hat))
    corr_mat = Sigma_hat / np.outer(sd_v, sd_v)
    core_pairs = [float(corr_mat[a, b]) for a in range(6) for b in range(a + 1, 6)]
    spec_pairs = [float(corr_mat[a, b]) for a in range(6, 9) for b in range(a + 1, 9)]
    cross_pairs = [float(corr_mat[a, b]) for a in range(6) for b in range(6, 9)]

    # Build figures.json (every single figure cited in submission.md and goldens)
    figures = {
        "as_of": "2026-12-31",
        "policy": "SAP-2027",
        "seed": core.SEED,
        "tracks": tracks,
        "counts": {
            "step1": w1["counts"],
            "step2": w2["counts"],
            "step3": w3["counts"],
        },
        "mandate": {
            **mandate_g,
            "compute_peak_factor": round(k_g, 3),
            "compute_peak_factor_exact": k_g,
            "annual_sla_exposure_m": round(exp_g, 3),
            "annual_sla_exposure_m_exact": exp_g,
            "annual_sla_exposure_m_2dp": round(exp_g, 2),
            "family_exposure_min": round(min(fam_exp), 3),
            "family_exposure_max": round(max(fam_exp), 3),
            "family_exposure_2dp_min": round(min(fam_exp), 2),
            "family_exposure_2dp_max": round(max(fam_exp), 2),
        },
        "step1": {
            "obs_mean_active_cu": round(w1["obs_mean"], 2),
            "obs_mean_active_cu_exact": w1["obs_mean"],
            "sync_peak_cu": round(p_g, 1),
            "sync_peak_cu_exact": p_g,
            "sync_peak_cu_band": [round(band_p[0], 1), round(band_p[1], 1)],
            "kappa_sync": round(k_g, 3),
            "kappa_sync_exact": k_g,
            "kappa_sync_2dp": round(k_g, 2),
            "kappa_sync_band": [round(band_k[0], 3), round(band_k[1], 3)],
            "family_peak_min": round(min(fam_p), 1),
            "family_peak_max": round(max(fam_p), 1),
            "family_kappa_min": round(min(fam_k), 3),
            "family_kappa_max": round(max(fam_k), 3),
            "sigma_golden_cu": round(float(s1_primary["sigma"]), 2),
            "sigma_diff_floor_cu": round(float(s1_rivals["sig_diff"]), 2),
            "sigma_1tpl_cu": round(sig_1tpl, 2),
            "sigma_agg_resid_cu": round(agg_resid_sd, 2),
            "ll_golden": round(float(s1_primary["ll"]), 1),
            "ll_1tpl": round(ll_1tpl, 1),
            "ll_gain_vs_1tpl": round(float(s1_primary["ll"]) - ll_1tpl, 0),
            "sd_log_alpha": round(float(s1_primary["sd_la"]), 3),
            "basis_spec": {
                "rbf_knot_lo": -0.08,
                "rbf_knot_hi": 1.08,
                "rbf_bandwidth": 0.055,
                "rbf_penalty": 0.30,
                "warp_grid_lo": -2.2,
                "warp_grid_hi": 2.2,
                "amp_grid_lo": -3.2,
                "amp_grid_hi": 3.2,
            },
            "variants": [{"name": nm, "peak_cu": round(float(pk), 2), "kappa": round(float(kp), 4)} for nm, pk, kp in s1_variants],
            "rivals": {
                "agg_mean": {"peak_cu": round(p_agg, 1), "kappa": round(k_agg, 3)},
                "raw_max": {"peak_cu": round(p_raw, 1), "kappa": round(k_raw, 3)},
                "spline_max": {"peak_cu": round(p_spl, 1), "kappa": round(k_spl, 3)},
                "fpca_mp": {"peak_cu": round(p_fpca, 1), "kappa": round(k_fpca, 3)},
                "rigid_cc": {"peak_cu": round(p_cc, 1), "kappa": round(k_cc, 3)},
                "one_tpl_em": {"peak_cu": round(p_1tpl, 1), "kappa": round(k_1tpl, 3)},
            },
        },
        "step2": {
            "v9_signal": round(v9_g, 4),
            "c9_capture": round(c9_g, 4),
            "c9_capture_exact": c9_g,
            "c9_capture_pct": round(c9_g * 100.0, 2),
            "c9_capture_band": [round(band_c9[0], 4), round(band_c9[1], 4)],
            "bss9_skill": round(bss_g, 4),
            "bss9_skill_exact": bss_g,
            "bss9_skill_band": [round(band_bss[0], 4), round(band_bss[1], 4)],
            "family_c9_min": round(min(fam_c9), 4),
            "family_c9_max": round(max(fam_c9), 4),
            "family_bss_min": round(min(fam_bss), 4),
            "family_bss_max": round(max(fam_bss), 4),
            "v_hat": [round(float(x), 4) for x in v_hat],
            "mean_core_corr": round(float(np.mean(core_pairs)), 3),
            "mean_spec_corr": round(float(np.mean(spec_pairs)), 3),
            "mean_cross_corr": round(float(np.mean(cross_pairs)), 3),
            "sigma_hat": [[round(float(val), 5) for val in row] for row in Sigma_hat],
            "brier_closure": {k: round(float(v), 5) for k, v in s2["f2_check"].items()},
            "variants": [{"name": nm, "c9": round(float(cc), 4), "bss9": round(float(bb), 4), "v9": round(float(vv), 4)} for nm, cc, bb, vv in s2["variants"]],
            "rivals": {
                "linear_pool": {"c9": round(c9_lin, 4), "bss9": round(bss_lin, 4)},
                "linear_pool_true_y": {"c9": round(c9_lin_true_y, 4), "bss9": round(bss_lin_true_y, 4), "exposure_m": round(sla_exp(c9_lin_true_y, br_g), 2), "exposure_with_glmm_m": round(sla_exp(c9_lin_true_y, br_glmm), 2)},
                "avg_log_odds": {"c9": round(c9_alo, 4), "bss9": round(bss_alo, 4)},
                "avg_log_odds_true_y": {"c9": round(c9_alo_true_y, 4), "bss9": round(bss_alo_true_y, 4), "exposure_m": round(sla_exp(c9_alo_true_y, br_g), 2)},
                "acc_wt_probit": {"c9": round(c9_acc, 4), "bss9": round(bss_acc, 4)},
                "equal_wt_probit": {"c9": round(c9_eq, 4), "bss9": round(bss_eq, 4)},
                "three_mod_mean": {"c9": round(c9_3m, 4), "bss9": round(bss_3m, 4)},
                "naive_bayes_indep": {"c9": round(c9_nb, 4), "bss9": round(bss_nb, 4)},
            },
            "strictly_psd_corr": {"c9": round(c9_psd, 4), "bss9": round(bss_psd, 4)},
        },
        "step3": {
            "expected_breaches": round(br_g, 2),
            "expected_breaches_exact": br_g,
            "expected_breaches_band": [round(band_br[0], 2), round(band_br[1], 2)],
            "expected_excess": round(ex_g, 1),
            "expected_excess_exact": ex_g,
            "expected_excess_band": [round(band_ex[0], 1), round(band_ex[1], 1)],
            "exact_pb_hist": {"breaches": round(float(br_epb), 2), "excess": round(float(ex_epb), 1)},
            "family_breach_min": round(min(fam_br), 2),
            "family_breach_max": round(max(fam_br), 2),
            "family_excess_min": round(min(fam_ex), 1),
            "family_excess_max": round(max(fam_ex), 1),
            "beta_hat": [round(float(x), 4) for x in b3_g],
            "tau_hat": round(t3_g, 3),
            "ll_hllp": round(ll3_g, 1),
            "ll_batch_glmm": round(ll_glmm, 1),
            "ll_batch_14feat_glmm": round(ll_14, 1),
            "ll_plain_llp": round(ll_pl, 1),
            "ll_gain_vs_glmm": round(ll3_g - ll_glmm, 1),
            "ll_gain_vs_14feat": round(ll3_g - ll_14, 1),
            "ll_gain_vs_plain_llp": round(ll3_g - ll_pl, 1),
            "mean_hist_feature_sd": round(float(np.mean(w3["Xsd"])), 3),
            "mean_2027_feature_sd": round(float(np.mean(w3["Xsd27"])), 3),
            "mean_hist_pairwise_cov": round(float(np.mean(w3["Xcov"])), 3),
            "mean_2027_pairwise_cov": round(float(np.mean(w3["Xcov27"])), 3),
            "variants": [{"name": nm, "breaches": round(float(br), 2), "excess": round(float(ex), 1)} for nm, br, ex in s3["variants"]],
            "rivals": {
                "batch_glmm": {"breaches": round(br_glmm, 2), "excess": round(ex_glmm, 1)},
                "batch_14feat_glmm": {"breaches": round(br_14, 2), "excess": round(ex_14, 1)},
                "batch_glm": {"breaches": round(br_glm, 2), "excess": round(ex_glm, 1)},
                "plain_llp_tau0": {"breaches": round(br_pl, 2), "excess": round(ex_pl, 1)},
                "joined_logit": {"breaches": round(br_jl, 2), "excess": round(ex_jl, 1)},
                "cov_q70_glmm": {"breaches": round(br_cut70, 2), "excess": round(ex_cut70, 1)},
            },
        },
        "routes": {
            "golden": {"kappa": round(k_g, 3), "exposure_m": round(exp_g, 3), "call": mandate_g["call_label"]},
            "reflex": {"kappa": round(k_agg, 3), "exposure_m": round(exp_reflex, 2), "call": m_reflex["call_label"]},
            "rigorous": {"kappa": round(k_spl, 3), "exposure_m": round(exp_rigorous, 2), "call": m_rigorous["call_label"]},
            "direct": {"kappa": round(k_raw, 3), "exposure_m": round(exp_direct, 2), "call": m_direct["call_label"]},
            "drop_s1": {"kappa": round(k_agg, 3), "exposure_m": round(exp_g, 3), "call": m_drop_s1["call_label"]},
            "drop_s2": {"kappa": round(k_g, 3), "exposure_m": round(exp_drop_s2, 2), "call": m_drop_s2["call_label"]},
            "drop_s3": {"kappa": round(k_g, 3), "exposure_m": round(exp_drop_s3, 2), "call": m_drop_s3["call_label"]},
            "s1_over_1tpl": {"kappa": round(k_1tpl, 3), "exposure_m": round(exp_g, 3), "call": m_s1_over["call_label"]},
            "s2_over_nb": {"kappa": round(k_g, 3), "exposure_m": round(exp_s2_over, 2), "call": m_s2_over["call_label"]},
            "s3_over_plain_llp": {"kappa": round(k_g, 3), "exposure_m": round(exp_s3_over, 2), "call": m_s3_over["call_label"]},
            "s2_eq_probit": {"kappa": round(k_g, 3), "exposure_m": round(exp_s2_eq, 2), "call": classify_mandate(k_g, exp_s2_eq, tracks)["call_label"]},
            "s3_14feat_glmm": {"kappa": round(k_g, 3), "exposure_m": round(exp_s3_14, 2), "call": classify_mandate(k_g, exp_s3_14, tracks)["call_label"]},
        },
        # Flat aliases for effort.py figure lookup
        "r1_conformed_counts": {
            "completed_runs": w1["counts"]["completed_runs"],
            "q1_normalized_rows": w2["counts"]["q1_percentage_rows_normalized"],
            "hist_batches": w3["counts"]["finalized_hist_batches"],
            "scheduled_2027_batches": w3["counts"]["scheduled_2027_batches"],
        },
        "r2_step1_pair": {"sync_peak_cu": round(p_g, 1), "kappa_sync": round(k_g, 3)},
        "r3_step2_pair": {"c9_capture": round(c9_g, 4), "bss9_skill": round(bss_g, 4)},
        "r4_step3_pair": {"expected_breaches": round(br_g, 2), "expected_excess": round(ex_g, 1)},
        "r5_mandate_call": mandate_g["call_label"],
        "spec_constants": {
            "n_basis_variants": [16, 20, 22, 26, 30],
            "em_grid": [31, 11],
            "n_model_pairs": 36,
            "mc_draws": 400000,
            "mc_seed": core.SEED + 202,
            "trim_pcts": [0.5, 1.0],
            "shrink_pcts": [0.5, 1.5],
            "gh_nodes": [15, 25, 35],
            "t_dfs": [12, 20],
            "excess_base": tracks["breach_cut"] - 1,
            "pct_divisor": 100.0,
            "top_decile_pct": 10,
            "ref_brier": round(tracks["base_rate"] * (1.0 - tracks["base_rate"]), 4),
            "psd_floor": 0.0001,
        },
    }

    # Build effort.json strictly from the same computed values
    effort = {
        "weights": {"recommendation": 15, "components": 0, "asks": 75, "instruction": 10},
        "results": [
            {
                "id": "R1",
                "name": "Conformed 2026 operating archives",
                "graded_as": "Assembly basis (ungraded)",
                "figure": "r1_conformed_counts",
                "depends": [],
                "golden": figures["r1_conformed_counts"],
                "passes": {
                    "quick": {"completed_runs": w1["counts"]["unique_runs"], "q1_normalized_rows": 0, "hist_batches": w3["counts"]["raw_audit_rows"], "scheduled_2027_batches": 200},
                    "careful": figures["r1_conformed_counts"],
                    "thorough": figures["r1_conformed_counts"],
                },
            },
            {
                "id": "R2",
                "name": "Synchronized peak P_sync and kappa_sync",
                "graded_as": "Step 1 result",
                "step": "Step 1",
                "figure": "r2_step1_pair",
                "depends": ["R1"],
                "golden": figures["r2_step1_pair"],
                "bands": {
                    "sync_peak_cu": figures["step1"]["sync_peak_cu_band"],
                    "kappa_sync": figures["step1"]["kappa_sync_band"],
                },
                "precedent": ["L08", "L28"],
                "passes": {
                    "quick": {"sync_peak_cu": round(p_raw, 1), "kappa_sync": round(k_raw, 3)},
                    "careful": {"sync_peak_cu": round(p_agg, 1), "kappa_sync": round(k_agg, 3)},
                    "thorough": figures["r2_step1_pair"],
                },
            },
            {
                "id": "R3",
                "name": "Unified 9-model C_9 and BSS_9",
                "graded_as": "Step 2 result",
                "step": "Step 2",
                "figure": "r3_step2_pair",
                "depends": ["R1"],
                "golden": figures["r3_step2_pair"],
                "bands": {
                    "c9_capture": figures["step2"]["c9_capture_band"],
                    "bss9_skill": figures["step2"]["bss9_skill_band"],
                },
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": {"c9_capture": round(c9_3m, 4), "bss9_skill": round(bss_3m, 4)},
                    "careful": {"c9_capture": round(c9_lin, 4), "bss9_skill": round(bss_lin, 4)},
                    "thorough": figures["r3_step2_pair"],
                },
            },
            {
                "id": "R4",
                "name": "Expected 2027 stress-batch breaches and excess",
                "graded_as": "Step 3 result",
                "step": "Step 3",
                "figure": "r4_step3_pair",
                "depends": ["R1"],
                "golden": figures["r4_step3_pair"],
                "bands": {
                    "expected_breaches": figures["step3"]["expected_breaches_band"],
                    "expected_excess": figures["step3"]["expected_excess_band"],
                },
                "precedent": ["L26", "L28"],
                "passes": {
                    "quick": {"expected_breaches": round(br_jl, 2), "expected_excess": round(ex_jl, 1)},
                    "careful": {"expected_breaches": round(br_glmm, 2), "expected_excess": round(ex_glmm, 1)},
                    "thorough": figures["r4_step3_pair"],
                },
            },
            {
                "id": "R5",
                "name": "Rollout authorization, compute posture, and reserve tier",
                "graded_as": "Final Recommendation",
                "figure": "r5_mandate_call",
                "depends": ["R2", "R3", "R4"],
                "golden": mandate_g["call_label"],
                "precedent": ["L11", "L28", "L08", "L26"],
                "passes": {
                    "quick": m_direct["call_label"],
                    "careful": m_reflex["call_label"],
                    "thorough": mandate_g["call_label"],
                },
            },
        ],
        "hints": [
            {"sentence": "Pipeline compute traces undergo non-rigid time warping across two antithetically specialized execution stages.", "rescues": ["R2"]},
            {"sentence": "Nine calibrated anomaly models split into a six-model correlated cluster and three orthogonal specialists observed only in rotating triples.", "rescues": ["R3"]},
            {"sentence": "Historical batches have constant marginal feature SDs with varying within-batch correlations plus a latent batch shock tau.", "rescues": ["R4"]},
        ],
        "routes": [
            {"name": "Golden (Warped-FPCA EM + Partial-Info Probit + Hierarchical GH-LLP)", "answer": [mandate_g["call_label"]], "golden": True},
            {"name": "Reflex (Cross-sectional mean + Linear pool + Batch-Mean GLMM)", "answer": [m_reflex["call_label"]]},
            {"name": "Rigorous standard (GCV-spline max + Accuracy-wt probit + 14-feat GLMM)", "answer": [m_rigorous["call_label"]]},
            {"name": "Direct raw (Per-curve raw max + 3-model mean + Joined-row logit)", "answer": [m_direct["call_label"]]},
            {"name": "Over-corrected (1-template EM + Naive Bayes + Plain LLP tau=0)", "answer": [classify_mandate(k_1tpl, sla_exp(c9_nb, br_pl), tracks)["call_label"]]},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Primary RBF-26 + Pearson Probit + GH-25 Logit", "answer": [mandate_g["call_label"]]},
                {"name": "B-spline-20 + Spearman Probit + Probit GH-25 LLP", "answer": [classify_mandate(s1_variants[8][2], sla_exp(s2["variants"][6][1], s3["variants"][5][1]), tracks)["call_label"]]},
                {"name": "Cosine-22 + PIT-rank Probit + Student-t12 GH-31 LLP", "answer": [classify_mandate(s1_variants[10][2], sla_exp(s2["variants"][10][1], s3["variants"][7][1]), tracks)["call_label"]]},
                {"name": "Parametric 2-bump + Shrink 1% Probit + PB-normal GH-35 LLP", "answer": [classify_mandate(s1_variants[12][2], sla_exp(s2["variants"][3][1], s3["variants"][4][1]), tracks)["call_label"]]},
            ],
            "shortcuts": [
                {"name": "Reflex route", "answer": [m_reflex["call_label"]]},
                {"name": "Rigorous standard route", "answer": [m_rigorous["call_label"]]},
                {"name": "Direct route", "answer": [m_direct["call_label"]]},
            ],
            "perturbations": [
                {"input": "Step 1 kappa_sync at family low (2.592)", "answer": [classify_mandate(min(fam_k), exp_g, tracks)["call_label"]]},
                {"input": "Step 1 kappa_sync at family high (2.690)", "answer": [classify_mandate(max(fam_k), exp_g, tracks)["call_label"]]},
                {"input": "Worst-case low exposure (max C_9, min breaches)", "answer": [classify_mandate(k_g, min(fam_exp), tracks)["call_label"]]},
                {"input": "Worst-case high exposure (min C_9, max breaches)", "answer": [classify_mandate(k_g, max(fam_exp), tracks)["call_label"]]},
            ],
        },
        "factorial": {
            "golden_answer": [mandate_g["call_label"]],
            "reflex_route": {"answer": [m_reflex["call_label"]]},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Joint amplitude-phase warped-FPCA EM registration",
                    "step": "Step 1",
                    "kind": "stump",
                    "precedent": ["L08", "L28"],
                    "dropped": {"answer": [m_drop_s1["call_label"]], "results_moved": ["R2", "R5"]},
                    "alone": {"answer": [m_fix_s1["call_label"]], "results_rescued": ["R2"]},
                },
                {
                    "id": "S2",
                    "name": "Partial-information 9-model probit covariance reconstruction",
                    "step": "Step 2",
                    "kind": "stump",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": [m_drop_s2["call_label"]], "results_moved": ["R3", "R5"]},
                    "alone": {"answer": [m_fix_s2["call_label"]], "results_rescued": ["R3"]},
                },
                {
                    "id": "S3",
                    "name": "Hierarchical Gauss-Hermite LLP with latent batch dispersion",
                    "step": "Step 3",
                    "kind": "stump",
                    "precedent": ["L26", "L28"],
                    "dropped": {"answer": [m_drop_s3["call_label"]], "results_moved": ["R4", "R5"]},
                    "alone": {"answer": [m_fix_s3["call_label"]], "results_rescued": ["R4"]},
                },
            ],
        },
    }

    gen_dir = task_dir / "generator"
    (gen_dir / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
    (gen_dir / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")
    return figures, effort


if __name__ == "__main__":
    figs, _ = run_analysis(Path(__file__).resolve().parent.parent)
    print("Analysis complete:", figs["mandate"]["call_label"], "kappa=", figs["step1"]["kappa_sync"], "C9=", figs["step2"]["c9_capture"], "br=", figs["step3"]["expected_breaches"], "exp=", figs["mandate"]["annual_sla_exposure_m"])
