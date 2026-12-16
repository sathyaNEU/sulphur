#!/usr/bin/env python3
"""
verify.py -- Completely independent verifier for task4 (Architecture 19).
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
from scipy import linalg, optimize, special, stats


def _verify_step1(tdir):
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


def _verify_step2(tdir, c_risk):
    reg = json.loads((tdir / "clearing_stream_registry_2026.json").read_text(encoding="utf-8"))
    active = {s["stream_id"] for s in reg["streams"] if s["stream_status"] == "ACTIVE_PRODUCTION"}
    assert len(active) == 800, f"Expected 800 active streams, got {len(active)}"
    T_hor = float(reg["monitoring_window_hours"])

    dedup = {}
    with (tdir / "adaptive_risk_monitor_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sid = r["stream_id"]
            if sid not in active:
                continue
            key = (sid, int(r["event_seq"]))
            ing = r["ingest_utc"]
            if key not in dedup or ing > dedup[key][2]:
                dedup[key] = (float(r["obs_hour"]), float(r["risk_index"]), ing)

    by_s = {sid: [] for sid in active}
    for (sid, seq), (oh, rx, _) in dedup.items():
        by_s[sid].append((seq, oh, rx))

    all_x, all_xp, all_dt = [], [], []
    first_x, first_t, last_x, last_rem = [], [], [], []
    zero_n = 0
    for sid in sorted(active):
        recs = sorted(by_s[sid], key=lambda x: x[0])
        if not recs:
            zero_n += 1
            continue
        ts = np.array([x[1] for x in recs])
        vs = np.array([x[2] for x in recs])
        first_t.append(ts[0])
        first_x.append(vs[0])
        last_x.append(vs[-1])
        last_rem.append(T_hor - ts[-1])
        if len(recs) >= 2:
            all_dt.append(np.diff(ts))
            all_xp.append(vs[:-1])
            all_x.append(vs[1:])

    all_x = np.concatenate(all_x)
    all_xp = np.concatenate(all_xp)
    all_dt = np.concatenate(all_dt)
    first_x = np.array(first_x)
    first_t = np.array(first_t)
    last_x = np.array(last_x)
    last_rem = np.array(last_rem)

    G = 75
    grid = np.linspace(-4.8, 5.6, G)
    h = grid[1] - grid[0]
    ip = np.clip(np.round((all_xp - grid[0]) / h).astype(int), 0, G - 1)
    ic = np.clip(np.round((all_x - grid[0]) / h).astype(int), 0, G - 1)
    if0 = np.clip(np.round((first_x - grid[0]) / h).astype(int), 0, G - 1)
    ilast = np.clip(np.round((last_x - grid[0]) / h).astype(int), 0, G - 1)

    def nll(p):
        m_, lt, ls, ll0, g_ = p
        if abs(m_) > 4.0 or lt < -4.0 or lt > 4.0 or ls < -2.5 or ls > 2.5:
            return 1e12
        th, sd, l0 = np.exp(lt), np.exp(ls), np.exp(ll0)
        lpi = -0.5 * ((grid - m_) / sd) ** 2
        lpi -= np.max(lpi)
        pi = np.exp(lpi)
        pi /= pi.sum()
        spi = np.sqrt(pi)
        Dr = th * (sd ** 2) / (h ** 2)
        rup = np.exp(0.5 * (lpi[1:] - lpi[:-1]))
        dq = np.zeros(G)
        dq[:-1] -= Dr * rup
        dq[1:] -= Dr / rup
        lam_g = l0 * np.exp(np.clip(g_ * grid, -20.0, 20.0))
        ev, evec = linalg.eigh_tridiagonal(dq - lam_g, np.full(G - 1, Dr))
        tot = 0.0
        for st in range(0, len(all_dt), 5000):
            ed = min(len(all_dt), st + 5000)
            ex = np.exp(all_dt[st:ed, None] * ev[None, :])
            kern = np.sum(evec[ip[st:ed]] * evec[ic[st:ed]] * ex, axis=1)
            dens = (spi[ic[st:ed]] / np.maximum(1e-300, spi[ip[st:ed]])) * kern * (lam_g[ic[st:ed]] / h)
            tot -= float(np.sum(np.log(np.maximum(1e-300, dens))))
        c_pi = spi @ evec
        k0 = np.sum((c_pi[None, :] * evec[if0]) * np.exp(first_t[:, None] * ev[None, :]), axis=1)
        tot -= float(np.sum(np.log(np.maximum(1e-300, spi[if0] * k0 * (lam_g[if0] / h)))))
        kr = np.sum((evec[ilast] * c_pi[None, :]) * np.exp(last_rem[:, None] * ev[None, :]), axis=1)
        tot -= float(np.sum(np.log(np.maximum(1e-300, kr / np.maximum(1e-300, spi[ilast])))))
        if zero_n > 0:
            tot -= zero_n * np.log(max(1e-300, float(np.sum((c_pi ** 2) * np.exp(ev * T_hor)))))
        return tot

    res = optimize.minimize(nll, np.array([0.02, 0.35, 0.0, -3.15, 1.38]), method="L-BFGS-B", options={"ftol": 1e-9, "gtol": 1e-3, "maxiter": 40})
    mf, sdf = float(res.x[0]), float(np.exp(res.x[2]))
    z = (c_risk - mf) / sdf
    p_stat = float(stats.norm.sf(z))
    ex_stat = float(sdf * (stats.norm.pdf(z) - z * p_stat))
    return p_stat, ex_stat


def _verify_step3(tdir, c_burst):
    conn = sqlite3.connect(str(tdir / "clearing_buffer_audit_2026.sqlite"))
    rows = conn.execute("SELECT interval_idx, audit_version, settled_buffered_load_cu, audit_status FROM interval_load_restatements").fetchall()
    conn.close()
    latest = {}
    for idx, ver, val, st in rows:
        if idx not in latest or ver > latest[idx][0]:
            latest[idx] = (ver, float(val), st)
    restated = {idx: v[1] for idx, v in latest.items() if v[2] == "FINALIZED"}
    assert len(restated) == 145

    prod = {}
    with (tdir / "buffered_settlement_load_2026.csv").open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["record_channel"] != "PRODUCTION":
                continue
            val = float(r["buffered_load"])
            if r["interval_utc"] < "2026-08-01T00:00:00Z":
                val /= 10.0
            prod[int(r["interval_idx"])] = val
    T = len(prod)
    assert T == 20000
    Y = np.array([restated.get(i, prod[i]) for i in range(T)], dtype=float)

    # Independent sample-ACF spectral factorization -> max-kurtosis initialization -> Shifted-Gamma MLE
    Yc = Y - np.mean(Y)
    acov = np.array([float(np.dot(Yc[: T - k], Yc[k:]) / T) for k in range(4)])
    poly = np.concatenate([acov[:0:-1], acov])
    inside = [r for r in np.roots(poly) if abs(r) < 1.0]
    rr = [r.real for r in inside if abs(r.imag) < 1e-6]
    rc = [r for r in inside if abs(r.imag) >= 1e-6]
    cp = [rc[0], np.conj(rc[0])]
    h_max = np.real(np.poly([1.0 / r for r in rr] + [1.0 / r for r in cp]))
    h_max /= h_max.sum()

    Y_fft = np.fft.rfft(Y)
    trim = 100
    T_eff = T - 2 * trim

    def unpack(u_r):
        u = np.concatenate([[0.0], u_r])
        u -= np.max(u)
        h = np.exp(u)
        return h / np.sum(h)

    def nll(par):
        h = unpack(par[:3])
        Hf = np.fft.rfft(h, n=T)
        if np.min(np.abs(Hf)) < 1e-4:
            return 1e12
        X = np.fft.irfft(Y_fft / Hf, n=T)[trim:-trim]
        loc = par[3]
        k = np.exp(np.clip(par[4], -4.0, 4.0))
        sc = np.exp(np.clip(par[5], -4.0, 6.0))
        z = X - loc
        zm = float(np.min(z))
        if zm <= 1e-4:
            return 1e12 + 1e5 * (1e-4 - zm)
        la = np.log(np.maximum(np.abs(Hf), 1e-12))
        ml = (la[0] + la[-1] + 2.0 * np.sum(la[1:-1])) / T
        ll = float(np.sum((k - 1.0) * np.log(z) - z / sc) - T_eff * (k * np.log(sc) + special.gammaln(k)) - T_eff * ml)
        return -ll

    X0 = np.fft.irfft(Y_fft / np.fft.rfft(h_max, n=T), n=T)[trim:-trim]
    p0 = np.concatenate([np.log(h_max[1:] / h_max[0]), [float(np.min(X0)) - 2.0, np.log(0.55), np.log(42.0)]])
    r = optimize.minimize(nll, p0, method="Nelder-Mead", options={"maxiter": 600, "xatol": 1e-4, "fatol": 1e-3})
    r = optimize.minimize(nll, r.x, method="L-BFGS-B", options={"ftol": 1e-10, "gtol": 1e-3, "maxiter": 40})
    h_hat = unpack(r.x[:3])
    X_hat = np.fft.irfft(Y_fft / np.fft.rfft(h_hat, n=T), n=T)[trim:-trim]
    return float(np.mean(X_hat > c_burst)), float(np.mean(np.maximum(0.0, X_hat - c_burst)))


def main():
    td = Path(__file__).resolve().parent.parent
    tdir = td / "target"
    gdir = td / "golden"

    pdf_txt = subprocess.run(["pdftotext", "-layout", str(tdir / "SAP-2027_statistical_assurance_policy.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    assert "31 December 2026" in pdf_txt and "Burst-Elastic Compute" in pdf_txt and "178.0" in pdf_txt
    wb_tr = openpyxl.load_workbook(tdir / "deployment_tracks_2027.xlsx", data_only=True)["Ratified_Nov2026"]
    c_lo, c_hi = float(wb_tr["D6"].value), float(wb_tr["D7"].value)
    r_lo, r_hi = float(wb_tr["D13"].value), float(wb_tr["D14"].value)
    exp_mult = float(wb_tr["B22"].value)
    c_risk = float(wb_tr["B23"].value)
    c_burst = float(wb_tr["B24"].value)

    p_sync, kappa = _verify_step1(tdir)
    p_stat, ex_stat = _verify_step2(tdir, c_risk)
    p_burst, ex_burst = _verify_step3(tdir, c_burst)
    exp_m = exp_mult * p_stat * ex_burst

    g_json = json.loads((gdir / "yarra_2027_meridian9_mandate.json").read_text(encoding="utf-8"))
    wb_g = openpyxl.load_workbook(gdir / "yarra_2027_meridian9_forecast.xlsx", data_only=True)
    ws_e = wb_g["Executive_Mandate"]

    diffs = {
        "P_sync": abs(p_sync - g_json["primary_2027_forecasts"]["synchronized_peak_compute_cu"]["unrounded"]),
        "kappa_sync": abs(kappa - g_json["primary_2027_forecasts"]["compute_peak_factor_kappa_sync"]["unrounded"]),
        "P_stat": abs(p_stat - g_json["primary_2027_forecasts"]["stationary_risk_exceedance_p_stat"]["unrounded"]),
        "E_stat": abs(ex_stat - g_json["primary_2027_forecasts"]["stationary_expected_excess_risk_e_stat"]["unrounded"]),
        "P_burst": abs(p_burst - g_json["primary_2027_forecasts"]["unbuffered_burst_breach_prob_p_burst"]["unrounded"]),
        "E_burst": abs(ex_burst - g_json["primary_2027_forecasts"]["unbuffered_expected_excess_load_cu"]["unrounded"]),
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

    print(
        f"VERIFY PASS (independent recompute): P_sync={p_sync:.2f}, kappa={kappa:.4f}, "
        f"P_stat={p_stat:.5f}, E_stat={ex_stat:.5f}, P_burst={p_burst:.5f}, E_burst={ex_burst:.4f}, "
        f"exp={exp_m:.4f}M | max_diff={max_diff:.2e}"
    )


if __name__ == "__main__":
    main()
