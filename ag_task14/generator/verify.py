#!/usr/bin/env python3
"""
ag_task14 v10 -- Zero-Shared-Import Independent Bundle Verifier
Opens ag_task14/target.zip from scratch, executes the archive's own ETL into a temporary
staging directory, independently recomputes:
  - Step 1: Joint Correlated Unobserved-Components (UC-UR-X) Predictive MLE + Ljung-Box(24)
            whiteness + orthogonal UC-0 BIC dominance check
  - Step 2: Kitagawa (1987) cell-integrated AR(1) HMM-SVJ (K=21, hourly blocks, exact RV-IV, divisor 18,500)
            + <=15% sparsity + causal Q1-Q3 -> Q4 1-hour-ahead PIT Gaussian diffusion calibration test
  - Step 3: Exact Maddala-Nelson Normal Short-Side MLE + crossing-region unbiasedness check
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
from scipy import ndimage, optimize, signal, stats

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def _indep_uc_to_ma2(p1: float, p2: float, s_eta: float, s_eps: float, rho: float):
    ve, vc, cov = s_eta ** 2, s_eps ** 2, rho * s_eta * s_eps
    g0 = (1.0 + p1 ** 2 + p2 ** 2) * ve + 2.0 * vc + 2.0 * (1.0 + p1) * cov
    g1 = -p1 * (1.0 - p2) * ve - vc + (-1.0 - p1 + p2) * cov
    g2 = -p2 * (ve + cov)
    om = np.linspace(0.0, math.pi, 129)
    if float(np.min(g0 + 2.0 * g1 * np.cos(om) + 2.0 * g2 * np.cos(2.0 * om))) <= 1e-12:
        return None
    roots = np.roots(np.array([g2, g1, g0, g1, g2], dtype=float))
    out_r = [r for r in roots if abs(r) > 1.0 + 1e-9]
    if len(out_r) != 2:
        return None
    inv1, inv2 = 1.0 / out_r[0], 1.0 / out_r[1]
    q1 = float((-(inv1 + inv2)).real)
    q2 = float((inv1 * inv2).real)
    sa2 = g2 / q2 if abs(q2) > 1e-10 else g0 / (1.0 + q1 ** 2 + q2 ** 2)
    return (q1, q2, math.sqrt(sa2)) if sa2 > 0 else None


def _indep_lb(e: np.ndarray, lags: int = 24) -> Tuple[float, float]:
    n = len(e)
    ec = e - float(np.mean(e))
    v = float(np.dot(ec, ec))
    q = sum((float(np.dot(ec[k:], ec[:-k])) / max(v, 1e-18)) ** 2 / (n - k) for k in range(1, lags + 1)) * n * (n + 2.0)
    return float(q), float(stats.chi2.sf(q, lags))


def _indep_uc_ur_mle(W: np.ndarray, P: np.ndarray) -> Tuple[float, float, float, float, float]:
    dW, dP = np.diff(W), np.diff(P)
    bw0 = float(np.cov(dW, dP, ddof=1)[0, 1] / np.var(dW, ddof=1))

    def _fit(corr_free: bool) -> dict:
        def unpack(th: np.ndarray):
            bw = float(th[0])
            r1, r2 = 0.98 * math.tanh(float(th[1])), 0.98 * math.tanh(float(th[2]))
            p2, p1 = r2, r1 * (1.0 - r2)
            se = math.exp(float(np.clip(th[3], -6.0, 4.0)))
            sc = math.exp(float(np.clip(th[4], -6.0, 4.0)))
            rh = 0.985 * math.tanh(float(th[5])) if corr_free else 0.0
            return bw, p1, p2, se, sc, rh

        def nll(th: np.ndarray) -> float:
            bw, p1, p2, se, sc, rh = unpack(th)
            ma = _indep_uc_to_ma2(p1, p2, se, sc, rh)
            if ma is None:
                return 1e12
            q1, q2, sa = ma
            dy = dP - bw * dW
            e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dy))[2:]
            return 0.5 * len(e) * (math.log(2.0 * math.pi) + 2.0 * math.log(sa)) + 0.5 * float(np.sum(e ** 2)) / (sa ** 2)

        starts = (
            [[bw0, 1.05, -0.42, math.log(0.30), math.log(0.42), -1.45],
             [bw0, 0.75, -0.30, math.log(0.26), math.log(0.38), -0.85]]
            if corr_free
            else [[bw0, 1.65, -0.60, math.log(0.28), math.log(0.35)],
                  [bw0, 1.10, -0.35, math.log(0.25), math.log(0.50)]]
        )
        best = None
        for st in starts:
            res = optimize.minimize(nll, np.array(st, dtype=float), method="BFGS", options={"gtol": 1e-6})
            if best is None or res.fun < best.fun:
                best = res
        bw, p1, p2, se, sc, rh = unpack(best.x)
        q1, q2, _ = _indep_uc_to_ma2(p1, p2, se, sc, rh)
        e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dP - bw * dW))[2:]
        _, lb_p = _indep_lb(e, 24)
        var_c = (1.0 - p2) * (sc ** 2) / ((1.0 + p2) * ((1.0 - p2) ** 2 - p1 ** 2))
        k_par = 6 if corr_free else 5
        bic = k_par * math.log(len(e)) + 2.0 * float(best.fun)
        return dict(rho=rh, sig_c=math.sqrt(var_c), bic=bic, lb_p=lb_p)

    f_ur = _fit(True)
    f_0 = _fit(False)
    assert f_ur["lb_p"] >= 0.05, f"Independent Step 1 UC-UR LB24 failed: p={f_ur['lb_p']}"
    assert f_0["bic"] - f_ur["bic"] > 2000.0 and f_0["lb_p"] < 0.001, "UC-0 did not fail BIC/LB24"
    return f_ur["rho"], f_ur["sig_c"], 250.0 * f_ur["sig_c"], f_ur["lb_p"], f_0["bic"] - f_ur["bic"]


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
    tail3 = float(np.sum(wn * (np.abs(z_pit) > 3.0)))
    q4_pass = bool((full["p"] <= 0.15 + 1e-9) and (jb_p >= 0.05) and (abs(kurt) <= 0.15) and (0.94 <= var <= 1.06) and (tail3 >= 0.0015))

    # SF10 independent Calendar-Q4 (39,312 / 13,248; 2027-10-01T00:00Z) calm/storm halves & strictly causal predictive LL
    cal_q4_start = 39312
    tr_c = _run(r[:cal_q4_start], max(n_iter - 2, 12))
    Pc, pc, mjc, vjc = tr_c["P"], tr_c["p"], tr_c["mj"], tr_c["vj"]
    v1c = 1.0 + vjc
    rq4c = r[cal_q4_start:]
    nb4c = len(rq4c) // B
    uq4c = rq4c[:, None] / sigs[None, :]
    l0c = math.log(max(1.0 - pc, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * (uq4c ** 2)
    lpc = math.log(max(0.5 * pc, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1c) - log_sig - 0.5 * ((uq4c - mjc) ** 2) / v1c
    lmc = math.log(max(0.5 * pc, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1c) - log_sig - 0.5 * ((uq4c + mjc) ** 2) / v1c
    mxc = np.maximum(l0c, np.maximum(lpc, lmc))
    e0c, epc, emc = np.exp(l0c - mxc), np.exp(lpc - mxc), np.exp(lmc - mxc)
    totc = e0c + epc + emc
    log_Btc = mxc + np.log(totc)
    log_Bc = log_Btc.reshape(nb4c, B, K).sum(axis=1)
    a_prev_c = tr_c["gam_b"][-1]
    z_c = np.empty(len(rq4c), dtype=float)
    g0_c = np.empty(len(rq4c), dtype=float)
    loc_sig_c = np.empty(len(rq4c), dtype=float)
    q4_causal_ll = 0.0
    for b in range(nb4c):
        pred_c = a_prev_c @ Pc
        sl = slice(b * B, (b + 1) * B)
        lp_k = np.log(np.maximum(pred_c, 1e-300)) + log_Bc[b]
        m_lp = float(np.max(lp_k))
        q4_causal_ll += m_lp + math.log(float(np.sum(np.exp(lp_k - m_lp))))
        cdfs_c = stats.norm.cdf(rq4c[sl, None] / sigs[None, :]) @ pred_c
        z_c[sl] = stats.norm.ppf(np.clip(cdfs_c, 1e-12, 1.0 - 1e-12))
        bt_c = np.exp(log_Btc[sl] - np.max(log_Btc[sl], axis=1, keepdims=True))
        g0_c[sl] = ((bt_c * (e0c[sl] / totc[sl])) @ pred_c) / np.maximum(bt_c @ pred_c, 1e-300)
        loc_sig_c[sl] = float(pred_c @ sigs)
        B_sc_bc = np.exp(log_Bc[b] - float(np.max(log_Bc[b])))
        anc = pred_c * B_sc_bc
        a_prev_c = anc / max(float(anc.sum()), 1e-300)

    def _pass_subset(zv: np.ndarray, wv: np.ndarray) -> bool:
        ne = float(np.sum(wv))
        w_n = wv / max(ne, 1e-12)
        m_v = float(np.sum(w_n * zv))
        v_v = float(np.sum(w_n * ((zv - m_v) ** 2)))
        s_v = math.sqrt(max(v_v, 1e-12))
        sk_v = float(np.sum(w_n * (((zv - m_v) / s_v) ** 3)))
        ku_v = float(np.sum(w_n * (((zv - m_v) / s_v) ** 4)) - 3.0)
        jbp_v = float(stats.chi2.sf((ne / 6.0) * (sk_v ** 2 + 0.25 * (ku_v ** 2)), 2))
        t3_v = float(np.sum(w_n * (np.abs(zv) > 3.0)))
        return bool((jbp_v >= 0.05) and (abs(ku_v) <= 0.15) and (0.94 <= v_v <= 1.06) and (t3_v >= 0.0015))

    med_sig = float(np.median(loc_sig_c))
    sf10_halves_pass = bool(
        (full["p"] <= 0.15 + 1e-9)
        and _pass_subset(z_c, g0_c)
        and _pass_subset(z_c[loc_sig_c <= med_sig], g0_c[loc_sig_c <= med_sig])
        and _pass_subset(z_c[loc_sig_c > med_sig], g0_c[loc_sig_c > med_sig])
    )
    return jv_ann, iv_ann, q4_pass, sf10_halves_pass, q4_causal_ll


def _indep_mn_mle(Y: np.ndarray, X: np.ndarray, Z: np.ndarray, W1: np.ndarray, W2: np.ndarray) -> Tuple[float, float, float]:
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
    mS = aS + bX * X + bZ * Z
    mD = aD + g1 * W1 + g2 * W2
    zS = (Y - mS) / sS
    zD = (Y - mD) / sD
    lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
    lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
    p_bind = float(np.mean(1.0 / (1.0 + np.exp(np.clip(lt1 - lt2, -40.0, 40.0)))))
    th = math.hypot(sS, sD)
    alp = (mS - mD) / th
    Ey = mS * stats.norm.cdf(-alp) + mD * stats.norm.cdf(alp) - th * stats.norm.pdf(alp)
    rm = Y - Ey
    cr = np.abs(mS - mD) <= 3.0
    cross_t = float(np.mean(rm[cr])) / (float(np.std(rm[cr], ddof=1)) / math.sqrt(int(np.sum(cr))))
    return float(bX), p_bind, cross_t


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
        rho, sig_c, c_opp, lb_p, dbic_uc0 = _indep_uc_ur_mle(W_15m, P_15m)

        # Step 2 independent recomputation
        with (stg_dir / "conformed_ree_ace_10min.csv").open("r", encoding="utf-8", newline="") as fh:
            ace_rows = sorted(csv.DictReader(fh), key=lambda r: int(r["epoch_sec"]))
        r_ace = np.array([float(r["ace_delta_mw"]) for r in ace_rows], dtype=float)
        assert len(r_ace) == 52560
        jv_ann, iv_ann, q4_pass2, sf10_halves_pass, q4_causal_ll = _indep_kitagawa_hmm_svj(r_ace)
        assert q4_pass2, "Independent Step 2 Q4 + sparsity failed"
        assert sf10_halves_pass, "Independent Step 2 SF10 Calendar-Q4 calm/storm halves failed"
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
        beta_dr, bind_rate, cross_t = _indep_mn_mle(Y, X, Z, W1, W2)
        assert abs(cross_t) < 2.0, f"Independent Step 3 crossing residual biased: t={cross_t}"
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
        assert abs(rho - figs["step1"]["rho"]) < 1e-4
        assert abs(sig_c - figs["step1"]["sig_c"]) < 1e-4
        assert abs(c_opp - figs["step1"]["c_opp_eur_k_mw_yr"]) < 1e-2
        assert abs(jv_hr - figs["step2"]["jv_hr"]) < 1e-4
        assert abs(iv_hr - figs["step2"]["iv_hr"]) < 1e-4
        assert abs(sig_jump - figs["step2"]["sig_jump_mw"]) < 1e-5
        assert abs(q4_causal_ll - figs["step2"]["sf10_regime_causal_audit"]["qualifying_causal"]["hmm_k21_b6"]["q4_causal_ll"]) < 0.2
        assert abs(beta_dr - figs["step3"]["beta_dr_kw_per_kwh"]) < 1e-5
        assert abs(r_vpp - figs["step3"]["r_vpp_mw"]) < 1e-4
        assert abs(bind_rate - figs["step3"]["feeder_bind_rate"]) < 1e-4
        assert abs(costs[best_r] - figs["decision"]["min_annual_cost_eur_m"]) < 1e-5
        assert call == figs["decision"]["call"] == "FCR_50MW|VPP_30MW|MID"

    print(
        f"PASS  ag_task14 v10 independent verify: {call} | rho={rho:.4f}, sig_c={sig_c:.4f}, c_opp={c_opp:.4f} (LB24 p={lb_p:.4f}, dBIC_UC0={dbic_uc0:+.1f}) | "
        f"sig_jump={sig_jump:.4f} MW (Q4+SF10 halves PASS, causal LL={q4_causal_ll:.1f}) | R_vpp={r_vpp:.4f} MW (cross_t={cross_t:+.2f}) | C(50)={costs[best_r]:.6f} EUR M/yr"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
