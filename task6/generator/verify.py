#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 17): Independent zero-shared-code verifier.
Reads ONLY files under task6/target/ (no imports from core.py, results.py, or world.py),
re-estimates all four 2026 statistical quality distributions from first principles, and
asserts tight agreement with task6/generator/figures.json.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
FIG_PATH = os.path.join(HERE, "figures.json")

LINES = [
    "Krakow Crown",
    "Tarnow Flint",
    "Wroclaw Silica",
    "Gdansk Fluorite",
    "Poznan Barium",
    "Lublin Zinc",
]
CHAMBERS = ("Kiln A", "Kiln B", "Kiln C")
W1, W2, W3, W4 = 0.48, 0.55, 0.50, 0.48
C1_BIREF = 18.0
C2_CRACK = 12.0
C3_WAVE = 43.0
COMP_MAX = 24
START_UTC = dt.datetime(2023, 1, 1, 0, 0, 0)


def _norm_sf(x):
    return 0.5 * special.erfc(x / math.sqrt(2.0))


def _norm_cdf(x):
    return 0.5 * (1.0 + special.erf(x / math.sqrt(2.0)))


def _dedup_csv(path, pk):
    seen, rows = set(), []
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            k = r[pk].strip()
            if k in seen:
                continue
            seen.add(k)
            rows.append({kk.strip(): vv.strip() for kk, vv in r.items()})
    return rows


def _utc_hr(s):
    return int(round((dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ") - START_UTC).total_seconds() / 3600.0))


def verify_step1():
    seq = _dedup_csv(os.path.join(TARGET_DIR, "kiln_chamber_run_sequence_2023_2025.csv"), "run_id")
    blks = _dedup_csv(os.path.join(TARGET_DIR, "annealing_birefringence_blanks_2023_2025.csv"), "blank_id")
    sch = [r for r in _dedup_csv(os.path.join(TARGET_DIR, "kiln_campaign_schedule_2026.csv"), "sched_id")
           if r["revision_status"] == "RATIFIED"]

    by_run = {}
    for b in blks:
        by_run.setdefault(b["run_id"], []).append(float(b["birefringence_nm_cm"]))

    hist_by_line = {ln: [] for ln in LINES}
    sched_by_line = {ln: [] for ln in LINES}
    for ch in CHAMBERS:
        cseq = sorted([r for r in seq if r["kiln_chamber"] == ch], key=lambda x: int(x["chamber_seq"]))
        prev_t = 540.0
        for r in cseq:
            t, d = float(r["soak_celsius"]), float(r["dwell_hours"])
            step = t - prev_t
            hist_by_line[r["line_name"]].append((t - 540.0, d - 12.0, max(step, 0.0), max(-step, 0.0), by_run[r["run_id"]]))
            prev_t = t
        c26 = sorted([r for r in sch if r["kiln_chamber"] == ch], key=lambda x: int(x["chamber_seq"]))
        for r in c26:
            t, d = float(r["soak_celsius"]), float(r["dwell_hours"])
            step = t - prev_t
            sched_by_line[r["line_name"]].append((t - 540.0, d - 12.0, max(step, 0.0), max(-step, 0.0)))
            prev_t = t

    out = {}
    for ln in LINES:
        rows = hist_by_line[ln]
        X_list, dn_list, y_list = [], [], []
        for t, d, up, dn, ys in rows:
            for yv in ys:
                X_list.append([1.0, t, d, up])
                dn_list.append(dn)
                y_list.append(yv)
        X = np.array(X_list, dtype=float)
        dn = np.array(dn_list, dtype=float)
        y = np.array(y_list, dtype=float)
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        v0 = max(float(np.var(y - X @ b0)), 1.0)

        def nll(th):
            mu = X @ th[:4]
            var = math.exp(th[4]) + math.exp(th[5]) * (dn ** 2)
            return 0.5 * float(np.sum(np.log(var) + ((y - mu) ** 2) / var))

        res = optimize.minimize(
            nll, np.concatenate([b0, [math.log(v0), math.log(0.005)]]),
            method="L-BFGS-B", bounds=[(None, None)] * 4 + [(-2.0, 5.0), (-12.0, 1.0)],
        )
        b_hat = res.x[:4]
        s0_sq, phi_dn = math.exp(res.x[4]), math.exp(res.x[5])
        probs = []
        for t, d, up, dn_26 in sched_by_line[ln]:
            mu_26 = b_hat[0] + b_hat[1] * t + b_hat[2] * d + b_hat[3] * up
            sd_26 = math.sqrt(s0_sq + phi_dn * (dn_26 ** 2))
            probs.append(float(_norm_sf((C1_BIREF - mu_26) / sd_26)))
        out[ln] = 1000.0 * float(np.mean(probs))
    return out


def verify_step2():
    certs = _dedup_csv(os.path.join(TARGET_DIR, "slurry_lot_certificates_2023_2025.csv"), "slurry_lot_id")
    vc = {r["slurry_lot_id"]: float(r["ductile_limit_ms"]) for r in certs}
    runs = _dedup_csv(os.path.join(TARGET_DIR, "grinding_crack_runs_2023_2025.csv"), "grind_run_id")
    sch = [r for r in _dedup_csv(os.path.join(TARGET_DIR, "grinding_slurry_schedule_2026.csv"), "alloc_id")
           if r["revision_status"] == "RATIFIED"]

    gh_x, gh_w = np.polynomial.hermite.hermgauss(55)
    gh_z = math.sqrt(2.0) * gh_x
    gh_p = gh_w / math.sqrt(math.pi)
    log_gp = np.log(gh_p)[None, :]

    out = {}
    for ln in LINES:
        sub = [r for r in runs if r["line_name"] == ln]
        f = np.array([float(r["downfeed_um"]) for r in sub], dtype=float)
        v = np.array([float(r["wheel_speed_ms"]) for r in sub], dtype=float)
        c = np.array([vc[r["slurry_lot_id"]] for r in sub], dtype=float)
        y = np.array([float(r["crack_depth_um"]) for r in sub], dtype=float)

        m0, m1 = v <= c, v > c
        X0 = np.column_stack([np.ones(np.sum(m0)), f[m0] - 12.0, v[m0] - 18.0])
        ly0 = np.log(y[m0])
        bd = np.linalg.lstsq(X0, ly0, rcond=None)[0]
        sig_d = float(np.std(ly0 - X0 @ bd, ddof=3))

        f1, v1, ex1, y1 = f[m1] - 12.0, v[m1] - 18.0, v[m1] - c[m1], y[m1]
        mu_d1 = bd[0] + bd[1] * f1 + bd[2] * v1
        yd_grid = np.exp(mu_d1[:, None] + sig_d * gh_z[None, :])
        diff_base = y1[:, None] - yd_grid

        def nll_b(th):
            mb = th[0] + th[1] * ex1
            sb = math.exp(th[2])
            lp = -0.5 * ((diff_base - mb[:, None]) / sb) ** 2 - math.log(sb * math.sqrt(2.0 * math.pi)) + log_gp
            mx = np.max(lp, axis=1, keepdims=True)
            return -float(np.sum(mx[:, 0] + np.log(np.sum(np.exp(lp - mx), axis=1))))

        res = optimize.minimize(
            nll_b, [3.0, 0.3, math.log(0.7)], method="L-BFGS-B",
            bounds=[(0.5, 15.0), (-0.5, 3.0), (math.log(0.2), math.log(3.0))],
            options={"ftol": 1e-12, "gtol": 1e-7},
        )
        b0_b, b1_b, sb_b = res.x[0], res.x[1], math.exp(res.x[2])

        qrows = [r for r in sch if r["line_name"] == ln]
        probs = []
        for qr in qrows:
            fq, vq, cq = float(qr["downfeed_um"]), float(qr["wheel_speed_ms"]), vc[qr["slurry_lot_id"]]
            mu_dq = bd[0] + bd[1] * (fq - 12.0) + bd[2] * (vq - 18.0)
            if vq <= cq:
                probs.append(float(_norm_sf((math.log(C2_CRACK) - mu_dq) / sig_d)))
            else:
                mb_q = b0_b + b1_b * (vq - cq)
                yd_q = np.exp(mu_dq + sig_d * gh_z)
                probs.append(float(np.sum(gh_p * _norm_sf((C2_CRACK - yd_q - mb_q) / sb_b))))
        out[ln] = 1000.0 * float(np.mean(probs))
    return out


def verify_step3():
    ev = _dedup_csv(os.path.join(TARGET_DIR, "wavefront_historian_events_2023_2025.csv"), "event_id")
    gl_u, gl_w = np.polynomial.legendre.leggauss(21)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(27)
    gh_z = math.sqrt(2.0) * gh_x
    gh_p = gh_w / math.sqrt(math.pi)

    out = {}
    for ln in LINES:
        sub = sorted([(_utc_hr(r["event_timestamp_utc"]), float(r["wavefront_rms_nm"]))
                      for r in ev if r["line_name"] == ln], key=lambda x: x[0])
        t = np.array([x[0] for x in sub], dtype=np.int64)
        y = np.array([x[1] for x in sub], dtype=float)
        gaps = np.diff(t)
        ad = np.abs(np.diff(y))
        delta = float(np.min(ad[gaps < COMP_MAX])) - 1e-4

        y_prev = y[:-1]
        y_curr = y[1:]
        is_hb = (gaps == COMP_MAX) & (np.abs(y_curr - y_prev) < delta)

        g1_m = gaps == 1
        y_p1, y_c1 = y_prev[g1_m], y_curr[g1_m]
        gt1_m = gaps > 1
        y_pg, y_cg, gg, hbg = y_prev[gt1_m], y_curr[gt1_m], gaps[gt1_m], is_hb[gt1_m]

        chunks = []
        n_g = len(gg)
        for lo in range(0, n_g, 600):
            hi = min(n_g, lo + 600)
            chunks.append((y_pg[lo:hi], y_cg[lo:hi], gg[lo:hi], hbg[lo:hi], int(np.max(gg[lo:hi]))))

        def nll(th):
            mu, rho, se = th[0], 1.0 / (1.0 + math.exp(-th[1])), math.exp(th[2])
            if se < 0.25 or se > 35.0 or rho < 0.02 or rho > 0.992:
                return 1e12
            inv_2s2 = 0.5 / (se * se)
            log_norm = -math.log(se * math.sqrt(2.0 * math.pi))
            ll = 0.0
            if len(y_p1):
                m1 = mu + rho * (y_p1 - mu)
                ll += float(np.sum(-inv_2s2 * ((y_c1 - m1) ** 2) + log_norm))
            for yp, yc, g_arr, hb_arr, mg in chunks:
                nc = len(g_arr)
                z = yp[:, None] + delta * gl_u[None, :]
                wt = delta * gl_w
                m_init = mu + rho * (yp - mu)
                p = np.exp(-inv_2s2 * ((z - m_init[:, None]) ** 2) + log_norm)
                K = np.exp(-inv_2s2 * ((z[:, None, :] - (mu + rho * (z - mu))[:, :, None]) ** 2) + log_norm)
                K_w = K * wt[None, :, None]
                active = np.ones(nc, dtype=bool)
                log_acc = np.zeros(nc, dtype=float)
                sc0 = np.maximum(np.sum(p, axis=1), 1e-300)
                log_acc += np.log(sc0)
                p = p / sc0[:, None]
                for s in range(2, mg + 1):
                    hit = g_arr == s
                    if np.any(hit):
                        mz = mu + rho * (z[hit] - mu)
                        dens = np.exp(-inv_2s2 * ((yc[hit, None] - mz) ** 2) + log_norm)
                        lik = np.sum(p[hit] * wt[None, :] * dens, axis=1)
                        ll += float(np.sum(log_acc[hit] + np.log(np.maximum(lik, 1e-300))))
                        active[hit] = False
                    if s < mg and np.any(active):
                        p_next = np.einsum("ij,ijk->ik", p[active], K_w[active])
                        sc = np.maximum(np.sum(p_next, axis=1), 1e-300)
                        log_acc[active] += np.log(sc)
                        p[active] = p_next / sc[:, None]
            return -ll

        mu0 = float(np.sum(y[:-1] * gaps) / np.sum(gaps))
        x0 = [mu0, math.log(0.65 / 0.35), math.log(4.5)]
        best = optimize.minimize(
            nll, x0, method="L-BFGS-B",
            bounds=[(10.0, 55.0), (-3.0, 4.5), (math.log(0.4), math.log(20.0))],
            options={"maxiter": 90, "ftol": 1e-9},
        )
        mu_h = float(best.x[0])
        rho_h = 1.0 / (1.0 + math.exp(-float(best.x[1])))
        se_h = math.exp(float(best.x[2]))
        ss_h = se_h / math.sqrt(max(1.0 - rho_h * rho_h, 1e-6))

        # Exact 1D Gauss-Hermite integral for P(X_0 > C, X_1 > C, X_2 > C)
        x1 = mu_h + ss_h * gh_z
        p_cond = np.where(x1 > C3_WAVE, _norm_sf((C3_WAVE - (mu_h + rho_h * (x1 - mu_h))) / se_h) ** 2, 0.0)
        # Use finer grid for exact integration above C3_WAVE
        z_c = (C3_WAVE - mu_h) / ss_h
        s_grid = np.linspace(0.0, 8.0, 401)
        ds = s_grid[1] - s_grid[0]
        z_vals = z_c + s_grid
        phi_z = np.exp(-0.5 * z_vals * z_vals) / math.sqrt(2.0 * math.pi)
        q_z = _norm_sf((z_c - rho_h * z_vals) / math.sqrt(max(1.0 - rho_h * rho_h, 1e-9)))
        integrand = phi_z * (q_z ** 2)
        p3 = float(np.trapezoid(integrand, dx=ds))
        out[ln] = 1000.0 * p3
    return out


def verify_step4():
    eps = _dedup_csv(os.path.join(TARGET_DIR, "polishing_scratch_episodes_2023_2025.csv"), "episode_id")
    pts = _dedup_csv(os.path.join(TARGET_DIR, "slurry_loop_particle_telemetry_2023_2025.csv"), "reading_id")
    sch = [r for r in _dedup_csv(os.path.join(TARGET_DIR, "grinding_slurry_schedule_2026.csv"), "alloc_id")
           if r["revision_status"] == "RATIFIED"]

    plan_k = {ln: sum(float(r["planned_blanks_k"]) for r in sch if r["line_name"] == ln) for ln in LINES}
    idx = {ln: i for i, ln in enumerate(LINES)}
    n_ticks = 1096 * 12
    P = np.zeros((len(LINES), n_ticks), dtype=float)
    for r in pts:
        P[idx[r["line_name"]], _utc_hr(r["timestamp_utc"]) // 2] = float(r["particles_gt05_per_ml"])

    quiet = np.ones(n_ticks, dtype=bool)
    ep_list = []
    for r in eps:
        tk = _utc_hr(r["alarm_timestamp_utc"]) // 2
        quiet[max(0, tk - 12):min(n_ticks, tk + 16)] = False
        ep_list.append((tk, r["initial_alarm_line"], float(r["scrapped_blanks"])))

    med_q = np.median(P[:, quiet], axis=1, keepdims=True)
    Pc = P - med_q
    C_hat = np.median(Pc, axis=0, keepdims=True)
    R = Pc - C_hat
    mu_r = np.median(R[:, quiet], axis=1, keepdims=True)
    mad_s = 1.4826 * np.median(np.abs(R[:, quiet] - mu_r), axis=1, keepdims=True)
    Z = (R - mu_r) / np.maximum(mad_s, 1.0)

    scrap = {ln: 0.0 for ln in LINES}
    for tk, init_ln, sc in ep_list:
        lo, hi = max(0, tk - 10), min(n_ticks - 1, tk + 2)
        bt, bln, bz = 10 ** 9, init_ln, -1e9
        for i, ln in enumerate(LINES):
            seg = Z[i, lo:hi + 1]
            onset = None
            for k in range(len(seg) - 1):
                if seg[k] >= 3.5 and seg[k + 1] >= 3.5:
                    onset = k
                    break
            if onset is not None:
                pk = float(np.max(seg[onset:min(len(seg), onset + 4)]))
                if onset < bt or (onset == bt and pk > bz):
                    bt, bln, bz = onset, ln, pk
        scrap[bln] += sc

    return {ln: (scrap[ln] / 3.0) / plan_k[ln] for ln in LINES}


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)

    m1 = verify_step1()
    m2 = verify_step2()
    m3 = verify_step3()
    m4 = verify_step4()
    B = {ln: W1 * m1[ln] + W2 * m2[ln] + W3 * m3[ln] + W4 * m4[ln] for ln in LINES}
    win = sorted(LINES, key=lambda ln: (-B[ln], ln))[0]

    assert win == fig["winner"], f"Independent winner mismatch: {win} vs {fig['winner']}"
    max_err = 0.0
    for ln in LINES:
        for name, got, want, band in [
            ("M1", m1[ln], fig["step1"]["golden"][ln], fig["step1"]["bands"][ln]),
            ("M2", m2[ln], fig["step2"]["golden"][ln], fig["step2"]["bands"][ln]),
            ("M3", m3[ln], fig["step3"]["golden"][ln], fig["step3"]["bands"][ln]),
            ("M4", m4[ln], fig["step4"]["golden"][ln], fig["step4"]["bands"][ln]),
            ("B_g", B[ln], fig["lines"][ln]["B_pln_k"], None),
        ]:
            err = abs(got - want)
            max_err = max(max_err, err)
            assert err < 2.50, f"Mismatch on {ln} {name}: independent={got:.4f} vs figures.json={want:.4f}"
            if band is not None:
                assert band[0] <= got <= band[1], f"Out of band on {ln} {name}: {got:.4f} not in {band}"
    print(f"INDEPENDENT VERIFY PASS: winner={win} ({B[win]:.2f} PLN k), 24/24 inside step bands, max abs diff = {max_err:.4f}")


if __name__ == "__main__":
    main()
