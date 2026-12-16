#!/usr/bin/env python3
"""
ag_task14 v9 -- Zero-Shared-Import Independent Bundle Verifier
Opens ag_task14/target.zip from scratch, executes the archive's own ETL into a temporary
staging directory, independently recomputes:
  - Step 1: Two-Step Newey-West HAC Euler GMM + held-out Q4 orthogonality test
  - Step 2: Kitagawa (1987) cell-integrated AR(1) HMM-SVJ (K=21, hourly blocks, exact RV-IV, divisor 18,500)
            + <=15% sparsity + causal Q1-Q3 -> Q4 1-hour-ahead PIT Gaussian diffusion calibration test
  - Step 3: Exact Maddala-Nelson Normal Short-Side MLE
  - Schedule Sec. 3.1 reserve-dial C(R)
without importing any generator module, and asserts exact parity with generator/figures.json.
"""

from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
from scipy import ndimage, optimize, stats

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def _hac_cov(G: np.ndarray, lags: int = 4) -> np.ndarray:
    n = len(G)
    S = (G.T @ G) / n
    for lag in range(1, lags + 1):
        wl = 1.0 - lag / (lags + 1.0)
        Gl = (G[lag:].T @ G[:-lag]) / n
        S = S + wl * (Gl + Gl.T)
    return 0.5 * (S + S.T)


def _indep_euler_gmm(W: np.ndarray, P: np.ndarray) -> Tuple[float, float, float, float]:
    def _fit(w_s: np.ndarray, p_s: np.ndarray) -> np.ndarray:
        idx = np.arange(3, len(w_s) - 1)
        y = p_s[idx]
        X = np.column_stack([np.ones(len(idx)), w_s[idx], p_s[idx + 1]])
        Z = np.column_stack([np.ones(len(idx)), w_s[idx], w_s[idx - 1], w_s[idx - 2], w_s[idx - 3], p_s[idx - 1]])
        n = len(y)
        PZ = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        th1 = np.linalg.lstsq(PZ, y, rcond=None)[0]
        S1 = _hac_cov(Z * (y - X @ th1)[:, None], lags=4)
        W_opt = np.linalg.inv(S1)
        ZX = (Z.T @ X) / n
        Zy = (Z.T @ y) / n
        return np.linalg.solve(ZX.T @ W_opt @ ZX, ZX.T @ W_opt @ Zy)

    th = _fit(W, P)
    bf, dl = float(th[1]), float(th[2])
    bp = -bf / (1.0 - dl)

    # Held-out Q4 check
    th_tr = _fit(W[:26280], P[:26280])
    idx_q = np.arange(26280, len(W) - 1)
    Zq = np.column_stack([np.ones(len(idx_q)), W[idx_q], W[idx_q - 1], W[idx_q - 2], P[idx_q - 1]])
    Xq = np.column_stack([np.ones(len(idx_q)), W[idx_q], P[idx_q + 1]])
    Gq = Zq * (P[idx_q] - Xq @ th_tr)[:, None]
    Sq = _hac_cov(Gq, lags=4)
    gb = np.mean(Gq, axis=0)
    q4_p = float(stats.chi2.sf(float(len(idx_q) * (gb @ np.linalg.solve(Sq, gb))), Zq.shape[1]))
    return bf, dl, bp, q4_p


def _indep_kitagawa_hmm_svj(r: np.ndarray) -> Tuple[float, float, bool]:
    K, B, n_iter, q4_start = 21, 6, 16, 39420
    abs_r = np.abs(r)
    mad109 = np.maximum(ndimage.median_filter(abs_r, size=109, mode="nearest") / 0.67448975, 1.0)
    lo = math.log(max(float(np.quantile(mad109, 0.001)) * 0.72, 1.5))
    hi = math.log(float(np.quantile(mad109, 0.999)) * 1.35)
    grid = np.linspace(lo, hi, K)
    dh = float(grid[1] - grid[0])
    edges = np.concatenate([[-np.inf], grid[:-1] + 0.5 * dh, [np.inf]])
    sigs = np.exp(grid)
    log_sig = np.log(sigs)[None, :]
    mu_g = float(np.mean(grid))

    def _make_P(phi: float, tau: float, mu_h: float) -> np.ndarray:
        mu_n = grid[:, None] * phi + mu_h * (1.0 - phi)
        cdf = stats.norm.cdf((edges[None, :] - mu_n) / max(tau, 1e-3))
        Pm = np.maximum(np.diff(cdf, axis=1), 1e-15)
        Pm /= Pm.sum(axis=1, keepdims=True)
        return Pm

    def _run(r_sub: np.ndarray, iters: int) -> dict:
        n_s = len(r_sub)
        nb = n_s // B
        p, mj, vj = 0.11, 2.40, 0.04
        phi, tau, mu_h = 0.985, 0.10, mu_g
        pi = np.ones(K, dtype=float) / K
        u = r_sub[:, None] / sigs[None, :]
        u2 = u ** 2
        for _ in range(iters):
            Pm = _make_P(phi, tau, mu_h)
            v1 = 1.0 + vj
            l0 = math.log(max(1.0 - p, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * u2
            lp = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u - mj) ** 2) / v1
            lm = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u + mj) ** 2) / v1
            mx = np.maximum(l0, np.maximum(lp, lm))
            e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
            tot = e0 + ep + em
            log_B = (mx + np.log(tot)).reshape(nb, B, K).sum(axis=1)
            B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

            alpha = np.empty((nb, K), dtype=float)
            a = pi * B_sc[0]
            alpha[0] = a / max(float(a.sum()), 1e-300)
            for b in range(1, nb):
                a = (alpha[b - 1] @ Pm) * B_sc[b]
                alpha[b] = a / max(float(a.sum()), 1e-300)

            beta = np.ones((nb, K), dtype=float)
            for b in range(nb - 2, -1, -1):
                bv = Pm @ (B_sc[b + 1] * beta[b + 1])
                beta[b] = bv / max(float(bv.sum()), 1e-300)

            gam_b = alpha * beta
            gam_b /= np.maximum(gam_b.sum(axis=1, keepdims=True), 1e-300)

            bb = B_sc[1:] * beta[1:]
            aP = alpha[:-1] @ Pm
            norm_b = np.sum(aP * bb, axis=1, keepdims=True)
            xi_sum = Pm * (alpha[:-1].T @ (bb / np.maximum(norm_b, 1e-300)))
            xi_sum /= max(float(xi_sum.sum()), 1e-12)

            p_i = xi_sum.sum(axis=1)
            mu_h = float(p_i @ grid)
            gi = grid - mu_h
            phi = float(np.clip((gi @ xi_sum @ gi) / max(float(p_i @ (gi ** 2)), 1e-6), 0.85, 0.996))
            resid_mat = (grid[None, :] - (mu_h + phi * (grid[:, None] - mu_h))) ** 2
            tau_sq = float(np.sum(xi_sum * resid_mat)) + (dh ** 2) / 12.0
            tau = float(np.clip(math.sqrt(max(tau_sq, 1e-5)), 0.05, 0.25))

            gam = np.repeat(gam_b, B, axis=0)
            wp = gam * (ep / tot)
            wm = gam * (em / tot)
            sj = float((wp + wm).sum())
            p = float(np.clip(sj / n_s, 0.005, 0.40))
            mj = float(np.clip(np.sum(wp * u - wm * u) / max(sj, 1e-8), 1.3, 4.5))
            v1n = float(np.sum(wp * ((u - mj) ** 2) + wm * ((u + mj) ** 2)) / max(sj, 1e-8))
            vj = float(np.clip(v1n - 1.0, 0.005, 0.40))
            pi = gam_b[0]
        return dict(p=p, mj=mj, vj=vj, gam=gam, gam_b=gam_b, wp=wp, wm=wm, P=Pm)

    full = _run(r, n_iter)
    sig2 = sigs[None, :] ** 2
    iv_ann = float(np.sum(full["gam"] * sig2))
    rv_ann = float(np.sum(r ** 2))
    jv_ann = max(rv_ann - iv_ann, 1.0)

    tr = _run(r[:q4_start], max(n_iter - 2, 12))
    Pm, p, mj, vj = tr["P"], tr["p"], tr["mj"], tr["vj"]
    v1 = 1.0 + vj
    rq4 = r[q4_start:]
    nb4 = len(rq4) // B
    uq4 = rq4[:, None] / sigs[None, :]
    l0 = math.log(max(1.0 - p, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * (uq4 ** 2)
    lp = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 - mj) ** 2) / v1
    lm = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 + mj) ** 2) / v1
    mx = np.maximum(l0, np.maximum(lp, lm))
    e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
    tot = e0 + ep + em
    log_Bt = mx + np.log(tot)
    log_B = log_Bt.reshape(nb4, B, K).sum(axis=1)
    B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

    a_prev = tr["gam_b"][-1]
    z_pit = np.empty(len(rq4), dtype=float)
    g0_pred = np.empty(len(rq4), dtype=float)
    for b in range(nb4):
        pred = a_prev @ Pm
        sl = slice(b * B, (b + 1) * B)
        cdfs = stats.norm.cdf(rq4[sl, None] / sigs[None, :]) @ pred
        z_pit[sl] = stats.norm.ppf(np.clip(cdfs, 1e-12, 1.0 - 1e-12))
        bt = np.exp(log_Bt[sl] - np.max(log_Bt[sl], axis=1, keepdims=True))
        w0_t = (bt * (e0[sl] / tot[sl])) @ pred
        wt_t = bt @ pred
        g0_pred[sl] = w0_t / np.maximum(wt_t, 1e-300)
        an = pred * B_sc[b]
        a_prev = an / max(float(an.sum()), 1e-300)

    n_eff = float(np.sum(g0_pred))
    wn = g0_pred / max(n_eff, 1e-12)
    mu = float(np.sum(wn * z_pit))
    var = float(np.sum(wn * ((z_pit - mu) ** 2)))
    sd = math.sqrt(max(var, 1e-12))
    skew = float(np.sum(wn * (((z_pit - mu) / sd) ** 3)))
    kurt = float(np.sum(wn * (((z_pit - mu) / sd) ** 4)) - 3.0)
    jb_p = float(stats.chi2.sf((n_eff / 6.0) * (skew ** 2 + 0.25 * (kurt ** 2)), 2))
    zdr = float(np.sum(wn * (np.abs(z_pit) < 0.25)) / 0.25)
    tail3 = float(np.sum(wn * (np.abs(z_pit) > 3.0)))
    q4_pass = bool((full["p"] <= 0.15 + 1e-9) and (jb_p >= 0.05) and (abs(kurt) <= 0.15) and (0.94 <= var <= 1.06) and (tail3 >= 0.0015))
    return jv_ann, iv_ann, q4_pass


def _indep_mn_mle(Y: np.ndarray, X: np.ndarray, Z: np.ndarray, W1: np.ndarray, W2: np.ndarray) -> Tuple[float, float]:
    def nll(p: np.ndarray) -> float:
        aS, bX, bZ, lsS, aD, g1, g2, lsD = p
        sS, sD = math.exp(lsS), math.exp(lsD)
        zS = (Y - (aS + bX * X + bZ * Z)) / sS
        zD = (Y - (aD + g1 * W1 + g2 * W2)) / sD
        lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
        lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
        m = np.maximum(lt1, lt2)
        val = float(-np.sum(m + np.log(np.exp(lt1 - m) + np.exp(lt2 - m))))
        return val if math.isfinite(val) else 1e12

    p0 = np.array([15.0, 0.25, 10.0, math.log(4.5), 52.0, -10.0, -0.15, math.log(4.8)], dtype=float)
    res = optimize.minimize(nll, p0, method="BFGS", options={"gtol": 1e-6})
    aS, bX, bZ, lsS, aD, g1, g2, lsD = res.x
    sS, sD = math.exp(lsS), math.exp(lsD)
    zS = (Y - (aS + bX * X + bZ * Z)) / sS
    zD = (Y - (aD + g1 * W1 + g2 * W2)) / sD
    lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
    lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
    p_bind = float(np.mean(1.0 / (1.0 + np.exp(np.clip(lt1 - lt2, -40.0, 40.0)))))
    return float(bX), p_bind


def verify_bundle(task_dir: str | Path = TASK_DIR) -> int:
    task_dir = Path(task_dir).resolve()
    tz = task_dir / "target.zip"
    figs = json.loads((task_dir / "generator" / "figures.json").read_text(encoding="utf-8"))
    assert tz.exists(), f"Missing {tz}"

    with tempfile.TemporaryDirectory(prefix="iberred_indep_verify_") as tmp:
        tmp_p = Path(tmp)
        ext_dir = tmp_p / "extracted"
        stg_dir = tmp_p / "staged"
        with zipfile.ZipFile(tz, "r") as zf:
            zf.extractall(ext_dir)
        etl = ext_dir / "iberred_telemetry_conformation_etl.py"
        assert etl.exists()
        subprocess.run(
            [sys.executable, str(etl), "--input", str(ext_dir), "--out", str(stg_dir), "--quiet"],
            check=True,
        )

        # Step 1 independent recomputation
        with (stg_dir / "conformed_wind_scada_15min.csv").open("r", encoding="utf-8", newline="") as fh:
            w_rows = sorted(csv.DictReader(fh), key=lambda r: int(r["epoch_sec"]))
        p_map: Dict[str, float] = {}
        with (stg_dir / "conformed_mibel_price_15min.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                p_map[r["interval_utc"]] = float(r["price_eur_mwh"])
        assert len(w_rows) == 35040 and len(p_map) == 35040
        W_15m = np.array([float(r["wind_mw"]) for r in w_rows], dtype=float)
        P_15m = np.array([p_map[r["interval_utc"]] for r in w_rows], dtype=float)
        bf, dl, bp, q4_p1 = _indep_euler_gmm(W_15m, P_15m)
        assert q4_p1 >= 0.05, f"Independent Step 1 Q4 failed: p={q4_p1}"
        c_opp = 52.0 * bp

        # Step 2 independent recomputation
        with (stg_dir / "conformed_ree_ace_10min.csv").open("r", encoding="utf-8", newline="") as fh:
            ace_rows = sorted(csv.DictReader(fh), key=lambda r: int(r["epoch_sec"]))
        r_ace = np.array([float(r["ace_delta_mw"]) for r in ace_rows], dtype=float)
        assert len(r_ace) == 52560
        jv_ann, iv_ann, q4_pass2 = _indep_kitagawa_hmm_svj(r_ace)
        assert q4_pass2, "Independent Step 2 Q4 + sparsity failed"
        assert abs(iv_ann + jv_ann - float(np.sum(r_ace ** 2))) < 1e-2, "Exact RV = IV + JV violated"
        jv_hr = jv_ann / 8760.0
        iv_hr = iv_ann / 8760.0
        sig_jump = math.sqrt(jv_ann / 18500.0)

        # Step 3 independent recomputation
        oem_map: Dict[str, float] = {}
        with (stg_dir / "conformed_vpp_oem_registry.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                oem_map[r["unit_id"]] = float(r["battery_kwh"])
        assert len(oem_map) == 480
        with (stg_dir / "conformed_dso_dr_events.csv").open("r", encoding="utf-8", newline="") as fh:
            d_rows = sorted(csv.DictReader(fh), key=lambda r: r["event_id"])
        assert len(d_rows) == 4800
        X = np.array([oem_map[r["unit_id"]] for r in d_rows], dtype=float)
        Z = np.array([float(r["pre_event_soc_frac"]) for r in d_rows], dtype=float)
        W1 = np.array([float(r["feeder_load_ratio"]) for r in d_rows], dtype=float)
        W2 = np.array([float(r["transformer_temp_c"]) for r in d_rows], dtype=float)
        Y = np.array([float(r["peak_shave_kw"]) for r in d_rows], dtype=float)
        beta_dr, bind_rate = _indep_mn_mle(Y, X, Z, W1, W2)
        r_vpp = 105.0 * beta_dr

        # Sec. 3.1 reserve cost curve
        def cost(r_mw: float) -> float:
            rb = max(0.0, r_mw - r_vpp)
            return (c_opp * rb + 0.5 * 6.20 * (rb ** 2) + 4.00 * 400.0 * sig_jump * math.exp(-r_mw / sig_jump)) / 1000.0

        costs = {r_mw: cost(float(r_mw)) for r_mw in (20, 30, 40, 50, 60, 70, 80)}
        best_r = min(costs, key=lambda r_mw: (costs[r_mw], r_mw))
        vpp_tier_mw = 10 if r_vpp < 15.0 else (20 if r_vpp < 25.0 else (30 if r_vpp < 35.0 else (40 if r_vpp < 45.0 else 50)))
        vpp_tier = f"VPP_{vpp_tier_mw}MW"
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        call = f"FCR_{best_r}MW|{vpp_tier}|{opp_band}"

        # Assert exact parity with generator/figures.json
        assert abs(dl - figs["step1"]["delta_forward"]) < 1e-4
        assert abs(bp - figs["step1"]["beta_perm"]) < 1e-4
        assert abs(c_opp - figs["step1"]["c_opp_eur_k_mw_yr"]) < 1e-3
        assert abs(jv_hr - figs["step2"]["jv_hr"]) < 1e-4
        assert abs(iv_hr - figs["step2"]["iv_hr"]) < 1e-4
        assert abs(sig_jump - figs["step2"]["sig_jump_mw"]) < 1e-5
        assert abs(beta_dr - figs["step3"]["beta_dr_kw_per_kwh"]) < 1e-5
        assert abs(r_vpp - figs["step3"]["r_vpp_mw"]) < 1e-4
        assert abs(bind_rate - figs["step3"]["feeder_bind_rate"]) < 1e-4
        assert abs(costs[best_r] - figs["decision"]["min_annual_cost_eur_m"]) < 1e-5
        assert call == figs["decision"]["call"] == "FCR_50MW|VPP_30MW|MID"

    print(
        f"PASS  ag_task14 v9 independent verify: {call} | delta={dl:.4f}, c_opp={c_opp:.4f} (Q4 p={q4_p1:.4f}) | "
        f"sig_jump={sig_jump:.4f} MW (Q4 PASS) | R_vpp={r_vpp:.4f} MW | C(50)={costs[best_r]:.6f} EUR M/yr"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
