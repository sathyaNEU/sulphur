#!/usr/bin/env python3
"""
verify.py -- Completely independent verifier for task4 (Architecture 18).
Reads ONLY target/ and golden/ (sharing zero functions with core.py, pack.py,
or analysis.py), recomputes all six graded 2027 forecasts and the rollout
determination from raw files, and asserts zero drift against both goldens.
"""
import csv
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import integrate, optimize, special, stats


def _verify_step1(tdir):
    # Read registry TSV independently
    latest = {}
    with (tdir / "pipeline_registry_2026.tsv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            rid = row["run_id"]
            rev = int(row["run_revision"])
            if rid not in latest or rev > int(latest[rid]["run_revision"]):
                latest[rid] = row
    comp = {k: v for k, v in latest.items() if v["run_status"] == "COMPLETED"}
    assert len(comp) == 1600, f"Expected 1600 completed runs, got {len(comp)}"

    rids = sorted(comp.keys())
    rmap = {r: i for i, r in enumerate(rids)}
    Y = np.empty((1600, 60), dtype=float)
    t_grid = np.empty(60, dtype=float)
    with (tdir / "pipeline_cycle_profiles_2026.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = row["run_id"]
            if rid in comp and int(row["run_revision"]) == int(comp[rid]["run_revision"]):
                idx = rmap[rid]
                t = int(row["step_idx"])
                Y[idx, t] = float(row["total_cu"]) - float(comp[rid]["standby_cu"])
                t_grid[t] = float(row["cycle_frac"])

    # Independent RBF warped-FPCA EM
    s_dense = np.linspace(0.0, 1.0, 1001)
    nb = 26
    knots = np.linspace(0.0, 1.0, nb)
    bw = (1.0 / (nb - 1)) * 1.10
    D2 = np.diff(np.eye(nb), n=2, axis=0)
    P_mat = D2.T @ D2
    la_g = np.linspace(-2.3, 2.3, 31)
    c_g = np.linspace(-2.2, 2.2, 11)
    LA, CC = np.meshgrid(la_g, c_g, indexing="ij")
    la_f, c_f = LA.ravel(), CC.ravel()
    S_grid = np.power(t_grid[None, :], np.exp(la_f)[:, None])
    Phi = np.exp(-0.5 * ((S_grid[..., None] - knots) / bw) ** 2)
    B_d = np.exp(-0.5 * ((s_dense[..., None] - knots) / bw) ** 2)

    d2 = Y[:, 2:] - 2.0 * Y[:, 1:-1] + Y[:, :-2]
    sig2 = float(np.mean(d2 ** 2) / 6.0)
    BtB = B_d.T @ B_d + 1e-3 * np.eye(nb)
    init_mu = 55.0 + 145.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2) + 155.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    init_psi = 105.0 * np.exp(-0.5 * ((s_dense - 0.25) / 0.06) ** 2) - 105.0 * np.exp(-0.5 * ((s_dense - 0.75) / 0.06) ** 2)
    th_mu = np.linalg.solve(BtB, B_d.T @ init_mu)
    th_psi = np.linalg.solve(BtB, B_d.T @ init_psi)
    sd_la2 = 0.75 ** 2
    yn = np.sum(Y ** 2, axis=1, keepdims=True)

    for _ in range(45):
        Gp = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        ll = -0.5 * (yn + np.sum(Gp ** 2, axis=1)[None, :] - 2.0 * (Y @ Gp.T)) / sig2
        lp = -0.5 * (la_f ** 2 / sd_la2 + c_f ** 2)
        lp -= special.logsumexp(lp)
        lpo = ll + lp[None, :]
        lpo -= special.logsumexp(lpo, axis=1, keepdims=True)
        W = np.exp(lpo)
        wm = np.mean(W, axis=0)
        sd_la2 = float(np.sum(wm * la_f ** 2) + 1e-4)
        Ws = np.sum(W, axis=0)
        WY = W.T @ Y
        H00 = np.einsum("m,mtb,mtc->bc", Ws, Phi, Phi) + 0.30 * P_mat
        H01 = np.einsum("m,mtb,mtc->bc", Ws * c_f, Phi, Phi)
        H11 = np.einsum("m,mtb,mtc->bc", Ws * (c_f ** 2), Phi, Phi) + 0.30 * P_mat
        r0 = np.einsum("mt,mtb->b", WY, Phi)
        r1 = np.einsum("mt,mtb->b", WY * c_f[:, None], Phi)
        sol = np.linalg.solve(np.block([[H00, H01], [H01.T, H11]]), np.concatenate([r0, r1]))
        th_mu, th_psi = sol[:nb], sol[nb:]
        Gp2 = np.einsum("mtb,b->mt", Phi, th_mu) + c_f[:, None] * np.einsum("mtb,b->mt", Phi, th_psi)
        sig2 = float(np.sum(W * (yn + np.sum(Gp2 ** 2, axis=1)[None, :] - 2.0 * (Y @ Gp2.T))) / Y.size)

    p_sync = float(np.max(B_d @ (th_mu + float(wm @ c_f) * th_psi)))
    p_bar = float(np.mean(Y))
    return p_sync, p_sync / p_bar


def _verify_step2(tdir):
    reg = json.loads((tdir / "model_calibration_registry_2026.json").read_text(encoding="utf-8"))
    m_ids = [m["model_id"] for m in reg["models"]]
    m_map = {m: i for i, m in enumerate(m_ids)}
    M = len(m_ids)
    with (tdir / "shadow_triple_scores_2026.csv").open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    N = len(rows)
    assert N == 33600, f"Expected 33600 shadow rows, got {N}"
    Q = np.full((N, M), np.nan)
    mask = np.zeros((N, M), dtype=bool)
    for i, r in enumerate(rows):
        sc = 100.0 if r["eval_date"] < "2026-04-01" else 1.0
        for mk, sk in (("model_a", "score_a"), ("model_b", "score_b"), ("model_c", "score_c")):
            idx = m_map[r[mk]]
            p = np.clip(float(r[sk]) / sc, 1e-7, 1.0 - 1e-7)
            Q[i, idx] = stats.norm.ppf(p)
            mask[i, idx] = True

    v_hat = np.zeros(M)
    for m in range(M):
        vq = float(np.var(Q[mask[:, m], m], ddof=1))
        v_hat[m] = vq / (1.0 + vq)
    Sig = np.diag(v_hat)
    for a in range(M):
        for b in range(a + 1, M):
            both = mask[:, a] & mask[:, b]
            cov_q = float(np.cov(Q[both, a], Q[both, b], ddof=1)[0, 1])
            s_ab = np.sqrt((1.0 - v_hat[a]) * (1.0 - v_hat[b])) * cov_q
            Sig[a, b] = Sig[b, a] = s_ab
    ev, ec = np.linalg.eigh(Sig)
    Sig = (ec * np.maximum(ev, 1e-4)) @ ec.T
    V9 = float(v_hat @ np.linalg.solve(Sig, v_hat))

    tau_y = float(stats.norm.ppf(0.90))
    rho = np.sqrt(V9)
    c9, _ = integrate.quad(lambda u: stats.norm.cdf((rho * u - tau_y) / np.sqrt(1.0 - V9)) * stats.norm.pdf(u), tau_y, 9.0)
    c9 /= 0.10
    bs, _ = integrate.quad(lambda u: stats.norm.cdf((rho * u - tau_y) / np.sqrt(1.0 - V9)) * (1.0 - stats.norm.cdf((rho * u - tau_y) / np.sqrt(1.0 - V9))) * stats.norm.pdf(u), -8.0, 8.0)
    bss9 = 1.0 - bs / 0.09
    return float(c9), float(bss9)


def _verify_step3(tdir):
    conn = sqlite3.connect(str(tdir / "batch_settlement_audits_2026.sqlite"))
    rows = conn.execute("SELECT batch_id, audit_version, txn_count, exception_count, audit_status FROM batch_audit_totals").fetchall()
    conn.close()
    latest = {}
    for bid, ver, n_tx, k_ex, st in rows:
        if bid not in latest or ver > latest[bid][0]:
            latest[bid] = (ver, n_tx, k_ex, st)
    fin = {k: v for k, v in latest.items() if v[3] == "FINALIZED"}
    assert len(fin) == 600, f"Expected 600 finalized batches, got {len(fin)}"

    fmap = {k: [] for k in fin}
    with (tdir / "batch_transaction_features_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            bid = r["batch_id"]
            if bid in fmap:
                fmap[bid].append((int(r["txn_seq"]), float(r["f1_exposure"]), float(r["f2_velocity"]), float(r["f3_counterparty"]), float(r["f4_liquidity"])))
    bids = sorted(fin.keys())
    max_n = max(fin[b][1] for b in bids)
    X_pad = np.zeros((600, max_n, 4))
    M_pad = np.zeros((600, max_n))
    K_arr = np.zeros(600)
    n_arr = np.zeros(600)
    for i, b in enumerate(bids):
        recs = sorted(fmap[b], key=lambda x: x[0])
        X_pad[i, : len(recs)] = np.array([[x[1], x[2], x[3], x[4]] for x in recs])
        M_pad[i, : len(recs)] = 1.0
        n_arr[i] = fin[b][1]
        K_arr[i] = fin[b][2]

    gx, gw = np.polynomial.hermite.hermgauss(25)
    gz, gp = np.sqrt(2.0) * gx, gw / np.sqrt(np.pi)
    lgp = np.log(gp)
    lc = special.gammaln(n_arr + 1) - special.gammaln(K_arr + 1) - special.gammaln(n_arr - K_arr + 1)

    def nll(par):
        lin = (par[0] + np.einsum("bnd,d->bn", X_pad, par[1:5]))[:, :, None] + np.exp(np.clip(par[5], -5, 2.5)) * gz[None, None, :]
        p = special.expit(lin) * M_pad[:, :, None]
        pbar = np.clip(np.sum(p, axis=1) / n_arr[:, None], 1e-12, 1.0 - 1e-12)
        lp = lc[:, None] + K_arr[:, None] * np.log(pbar) + (n_arr - K_arr)[:, None] * np.log(1.0 - pbar)
        return -float(np.sum(special.logsumexp(lp + lgp[None, :], axis=1)))

    res = optimize.minimize(nll, np.array([-3.5, 1.2, 1.2, 1.2, 1.2, 0.3]), method="BFGS")
    beta, tau = res.x[:5], float(np.exp(res.x[5]))

    s27_map = {}
    with (tdir / "scheduled_2027_stress_batches.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s27_map.setdefault(r["batch_id"], []).append((int(r["txn_seq"]), float(r["f1_exposure"]), float(r["f2_velocity"]), float(r["f3_counterparty"]), float(r["f4_liquidity"])))
    s27_ids = sorted(s27_map.keys())
    assert len(s27_ids) == 200
    ks = np.arange(61)
    ew = np.maximum(0.0, ks - 44.0)
    tot_br, tot_ex = 0.0, 0.0
    for bid in s27_ids:
        Xb = np.array([[x[1], x[2], x[3], x[4]] for x in sorted(s27_map[bid], key=lambda x: x[0])])
        eta = beta[0] + Xb @ beta[1:]
        for g in range(len(gz)):
            ps = special.expit(eta + tau * gz[g])
            dp = np.zeros(61)
            dp[0] = 1.0
            for pi in ps:
                dp[1:] = dp[1:] * (1.0 - pi) + dp[:-1] * pi
                dp[0] *= 1.0 - pi
            tot_br += gp[g] * float(np.sum(dp[45:]))
            tot_ex += gp[g] * float(dp @ ew)
    return tot_br, tot_ex


def main():
    td = Path(__file__).resolve().parent.parent
    tdir = td / "target"
    gdir = td / "golden"

    # Read policy PDF & tracks workbook independently
    pdf_txt = subprocess.run(["pdftotext", "-layout", str(tdir / "SAP-2027_statistical_assurance_policy.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    assert "31 December 2026" in pdf_txt and "Burst-Elastic Compute" in pdf_txt and "AUD 0.25M" in pdf_txt
    wb_tr = openpyxl.load_workbook(tdir / "deployment_tracks_2027.xlsx", data_only=True)["Ratified_Nov2026"]
    c_lo, c_hi = float(wb_tr["D6"].value), float(wb_tr["D7"].value)
    r_lo, r_hi = float(wb_tr["D13"].value), float(wb_tr["D14"].value)
    unit_pen = float(wb_tr["B20"].value)

    p_sync, kappa = _verify_step1(tdir)
    c9, bss9 = _verify_step2(tdir)
    br, ex = _verify_step3(tdir)
    exp_m = (1.0 - c9) * br * unit_pen

    g_json = json.loads((gdir / "yarra_2027_meridian9_mandate.json").read_text(encoding="utf-8"))
    wb_g = openpyxl.load_workbook(gdir / "yarra_2027_meridian9_forecast.xlsx", data_only=True)
    ws_e = wb_g["Executive_Mandate"]

    diffs = {
        "P_sync": abs(p_sync - g_json["primary_2027_forecasts"]["synchronized_peak_compute_cu"]["unrounded"]),
        "kappa_sync": abs(kappa - g_json["primary_2027_forecasts"]["compute_peak_factor_kappa_sync"]["unrounded"]),
        "C_9": abs(c9 - g_json["primary_2027_forecasts"]["unified_9_model_top10_capture_c9"]["unrounded"]),
        "BSS_9": abs(bss9 - g_json["primary_2027_forecasts"]["unified_9_model_brier_skill_bss9"]["unrounded"]),
        "E_breach": abs(br - g_json["primary_2027_forecasts"]["expected_2027_sla_breach_batches"]["unrounded"]),
        "E_excess": abs(ex - g_json["primary_2027_forecasts"]["expected_2027_excess_exceptions"]["unrounded"]),
        "Exposure_M": abs(exp_m - g_json["operating_axes"]["annual_sla_loss_exposure_aud_m"]["unrounded"]),
        "XLSX_kappa": abs(kappa - float(ws_e["B8"].value)),
        "XLSX_exp": abs(exp_m - float(ws_e["B9"].value)),
    }
    max_diff = max(diffs.values())
    assert max_diff < 1e-4, f"Verifier drift too large: {diffs}"
    assert c_lo <= kappa < c_hi, f"kappa {kappa} outside [{c_lo}, {c_hi})"
    assert r_lo <= exp_m < r_hi, f"exposure {exp_m} outside [{r_lo}, {r_hi})"
    assert g_json["rollout_determination"]["status"] == "AUTHORIZED"
    assert ws_e["B10"].value == "AUTHORIZED"

    print(f"VERIFY PASS (independent recompute): P_sync={p_sync:.2f}, kappa={kappa:.4f}, C9={c9:.5f}, BSS9={bss9:.5f}, br={br:.3f}, ex={ex:.2f}, exp={exp_m:.4f}M | max_diff={max_diff:.2e}")


if __name__ == "__main__":
    main()
