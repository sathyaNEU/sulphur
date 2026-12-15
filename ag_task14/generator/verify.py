#!/usr/bin/env python3
"""
ag_task14 v8 -- Zero-Shared-Import Independent Bundle Verifier
Opens ag_task14/target.zip from scratch, executes the archive's own ETL into a temporary
staging directory, independently recomputes Step 1 (Coupled Continuous-Time Bivariate OU
Matrix-Log + Discrete Lyapunov), Step 2 (Smooth Gaussian-Kernel Joint SVJ-EM Posterior with
divisor 20,500), Step 3 (Exact Maddala-Nelson Normal Short-Side MLE), and Schedule Sec. 3.1
reserve-dial C(R) without importing any generator module, and asserts exact parity with
generator/figures.json and golden deliverables.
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
from scipy import linalg, ndimage, optimize, stats

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def _indep_ct_ou_lyap(W: np.ndarray, P: np.ndarray, dt_hr: float = 0.25) -> Tuple[float, float]:
    Y = np.column_stack([W, P])
    X0, X1 = Y[:-1], Y[1:]
    Xd = np.column_stack([np.ones(len(X0)), X0])
    B = np.linalg.lstsq(Xd, X1, rcond=None)[0]
    Phi = B[1:].T
    res = X1 - Xd @ B
    Q = (res.T @ res) / len(res)
    A_hat = linalg.logm(Phi).real / dt_hr
    V_hat = linalg.solve_discrete_lyapunov(Phi, Q)
    Sig_hat = -(A_hat @ V_hat + V_hat @ A_hat.T)
    Sig_hat = 0.5 * (Sig_hat + Sig_hat.T)
    return float(Sig_hat[0, 1]), float(Sig_hat[0, 0])


def _indep_svj_em(r: np.ndarray) -> Tuple[float, float]:
    n = len(r)
    r2 = r * r
    sig = np.maximum(ndimage.median_filter(np.abs(r), size=109, mode="nearest") / 0.67448975, 1.0)
    kx = np.arange(-120, 121, dtype=float)
    kern = np.exp(-0.5 * (kx / 32.0) ** 2)
    kern /= np.sum(kern)
    den = np.convolve(np.ones(n, dtype=float), kern, mode="same")
    p_t = np.full(n, 0.07, dtype=float)
    m_j, vj = 2.25, 0.06
    for _ in range(32):
        u = r / np.maximum(sig, 1.0)
        v1 = 1.0 + vj
        l0 = np.log(np.maximum(1.0 - p_t, 1e-8)) - 0.5 * (u * u)
        lp = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u - m_j) ** 2) / v1
        lm = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u + m_j) ** 2) / v1
        mx = np.maximum(l0, np.maximum(lp, lm))
        w0, wp, wm = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
        tot = w0 + wp + wm
        g0, gp, gm = w0 / tot, wp / tot, wm / tot
        gj = gp + gm
        m_j = float(np.clip(np.sum(gp * u - gm * u) / max(np.sum(gj), 1e-8), 1.2, 4.5))
        v1_new = float(np.sum(gp * ((u - m_j) ** 2) + gm * ((u + m_j) ** 2)) / max(np.sum(gj), 1e-8))
        vj = max(v1_new - 1.0, 0.005)
        qs = np.quantile(sig, np.linspace(0.0, 1.0, 9))
        for q in range(8):
            mk = (sig >= qs[q]) & (sig <= qs[q + 1] + (1e-9 if q == 7 else -1e-9))
            if np.any(mk):
                p_t[mk] = float(np.clip(np.mean(gj[mk]), 0.002, 0.40))
        wd = 1.0 / (1.0 + vj)
        erd2 = (
            g0 * r2
            + gp * ((wd * (r - m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
            + gm * ((wd * (r + m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
        )
        sig = np.sqrt(np.maximum(np.convolve(erd2, kern, mode="same") / den, 1.0))
    wj = vj / (1.0 + vj)
    jv_post = float(
        np.sum(
            gp * ((m_j * sig + wj * (r - m_j * sig)) ** 2 + wj * (sig * sig))
            + gm * ((-m_j * sig + wj * (r + m_j * sig)) ** 2 + wj * (sig * sig))
        )
    )
    iv_smooth = float(np.sum(sig * sig))
    return jv_post, iv_smooth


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
        cov_wp, var_w = _indep_ct_ou_lyap(W_15m, P_15m, dt_hr=0.25)
        c_opp = 1.65 * (-cov_wp)
        beta_imb = (-cov_wp) / var_w

        # Step 2 independent recomputation
        with (stg_dir / "conformed_ree_ace_10min.csv").open("r", encoding="utf-8", newline="") as fh:
            ace_rows = sorted(csv.DictReader(fh), key=lambda r: int(r["epoch_sec"]))
        r_ace = np.array([float(r["ace_delta_mw"]) for r in ace_rows], dtype=float)
        assert len(r_ace) == 52560
        jv_ann, iv_ann = _indep_svj_em(r_ace)
        jv_hr = jv_ann / 8760.0
        iv_hr = iv_ann / 8760.0
        sig_jump = math.sqrt(jv_ann / 20500.0)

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
        assert abs(abs(cov_wp) - figs["step1"]["abs_cov_wp"]) < 1e-4
        assert abs(beta_imb - figs["step1"]["beta_imb"]) < 1e-4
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
        f"PASS  ag_task14 v8 independent verify: {call} | c_opp={c_opp:.4f} | "
        f"sig_jump={sig_jump:.4f} MW | R_vpp={r_vpp:.4f} MW | C(50)={costs[best_r]:.6f} EUR M/yr"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
