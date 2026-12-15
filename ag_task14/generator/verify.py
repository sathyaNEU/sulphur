#!/usr/bin/env python3
"""
ag_task14 v7 -- Zero-Shared-Import Independent Bundle Verifier
Opens ag_task14/target.zip from scratch, executes the archive's own ETL into a temporary
staging directory, independently recomputes Step 1 (Hayashi-Yoshida), Step 2 (Smooth Gaussian-Kernel
Joint SVJ-EM Posterior), Step 3 (Exact Bipartite-Permutation Lahiri-Larsen Within-FE with
unsupervised EM linkage noise), and Schedule Sec. 3.1 reserve-dial C(R) without importing any
generator module, and asserts exact parity with generator/figures.json and golden deliverables.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy import ndimage, optimize

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent


def _indep_hy_cov(tw: np.ndarray, W: np.ndarray, tp: np.ndarray, P: np.ndarray) -> Tuple[float, float]:
    dw = np.diff(W)
    dp = np.diff(P)
    j0 = np.searchsorted(tp[1:], tw[:-1], side="right")
    j1 = np.searchsorted(tp[:-1], tw[1:], side="left")
    cs = np.concatenate([[0.0], np.cumsum(dp)])
    ok = j1 > j0
    cov = float(np.sum(dw[ok] * (cs[j1[ok]] - cs[j0[ok]])))
    vw = float(np.sum(dw * dw))
    return cov, vw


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


def _indep_bipartite_ll(blocks: List[dict]) -> Tuple[float, float]:
    perms_map = {m: np.array(list(itertools.permutations(range(m))), dtype=int) for m in (4, 5, 6)}
    dsq_list = [(b["Kd"][:, None, :] - b["Ko"][None, :, :]) ** 2 for b in blocks]
    sig2 = np.maximum(np.mean(np.vstack([np.var(b["Ko"], axis=0) for b in blocks]), axis=0), 1.0)
    n_tot = sum(b["m"] for b in blocks)

    def _post(dsq: np.ndarray, s2: np.ndarray, m: int) -> np.ndarray:
        perms = perms_map[m]
        C = -0.5 * np.sum(dsq / s2[None, None, :], axis=2)
        lw = np.sum(C[np.arange(m)[None, :], perms], axis=1)
        lw -= np.max(lw)
        w = np.exp(lw)
        w /= np.sum(w)
        P = np.zeros((m, m), dtype=float)
        for i in range(m):
            np.add.at(P[i], perms[:, i], w)
        return P

    for _ in range(80):
        acc = np.zeros(3, dtype=float)
        for b, dsq in zip(blocks, dsq_list):
            P = _post(dsq, sig2, b["m"])
            acc += np.sum(P[:, :, None] * dsq, axis=(0, 1))
        s2_new = np.maximum(acc / n_tot, 0.05)
        if float(np.max(np.abs(s2_new - sig2) / np.maximum(sig2, 0.1))) < 1e-5:
            sig2 = s2_new
            break
        sig2 = s2_new

    num, den = 0.0, 0.0
    p_max_all = []
    for b, dsq in zip(blocks, dsq_list):
        m = b["m"]
        P = _post(dsq, sig2, m)
        xt = P @ b["Xo"]
        xd = xt - np.mean(xt)
        yd = b["Yd"] - np.mean(b["Yd"])
        num += float(xd @ yd)
        den += float(xd @ xd)
        D_mat = np.sum(dsq / sig2[None, None, :], axis=2)
        ri, ci = optimize.linear_sum_assignment(D_mat)
        p_max_all.append(P[ri, ci])
    beta_dr = num / den
    hung_mm = float(1.0 - np.mean(np.concatenate(p_max_all)))
    return beta_dr, hung_mm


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
        w_s: Dict[int, List[Tuple[float, float]]] = {}
        p_s: Dict[int, List[Tuple[float, float]]] = {}
        with (stg_dir / "conformed_wind_scada_events.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                w_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["wind_mw"])))
        with (stg_dir / "conformed_mibel_price_ticks.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                p_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["price_eur_mwh"])))
        hy_c, hy_vw = 0.0, 0.0
        for sid in sorted(w_s):
            ws = sorted(w_s[sid], key=lambda x: x[0])
            ps = sorted(p_s[sid], key=lambda x: x[0])
            c, vw = _indep_hy_cov(
                np.array([x[0] for x in ws]), np.array([x[1] for x in ws]),
                np.array([x[0] for x in ps]), np.array([x[1] for x in ps]),
            )
            hy_c += c
            hy_vw += vw
        cov_wp = hy_c / 432.0
        var_w = hy_vw / 432.0
        c_opp = 1.65 * (-cov_wp)
        beta_imb = (-cov_wp) / var_w

        # Step 2 independent recomputation
        with (stg_dir / "conformed_ree_ace_10min.csv").open("r", encoding="utf-8", newline="") as fh:
            r_ace = np.array([float(r["ace_delta_mw"]) for r in csv.DictReader(fh)], dtype=float)
        assert len(r_ace) == 52560
        jv_ann, iv_ann = _indep_svj_em(r_ace)
        jv_hr = jv_ann / 8760.0
        iv_hr = iv_ann / 8760.0
        sig_jump = math.sqrt(jv_ann / 17800.0)

        # Step 3 independent recomputation
        d_b: Dict[int, List[dict]] = {}
        o_b: Dict[int, List[dict]] = {}
        with (stg_dir / "conformed_dso_dr_events.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                d_b.setdefault(int(r["block_id"]), []).append(r)
        with (stg_dir / "conformed_vpp_oem_registry.csv").open("r", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                o_b.setdefault(int(r["block_id"]), []).append(r)
        blocks = []
        for bid in sorted(d_b):
            ds = sorted(d_b[bid], key=lambda x: x["dso_anon_token"])
            os_ = sorted(o_b[bid], key=lambda x: x["oem_unit_token"])
            blocks.append({
                "m": len(ds),
                "Yd": np.array([float(x["peak_shave_kw"]) for x in ds]),
                "Xo": np.array([float(x["battery_kwh"]) for x in os_]),
                "Kd": np.array([[float(x["dso_annual_billed_mwh"]), float(x["dso_winter_peak_kw"]), float(x["dso_summer_base_kw"])] for x in ds]),
                "Ko": np.array([[float(x["oem_annual_billed_mwh"]), float(x["oem_winter_peak_kw"]), float(x["oem_summer_base_kw"])] for x in os_]),
            })
        beta_dr, hung_mm = _indep_bipartite_ll(blocks)
        r_vpp = 105.0 * beta_dr

        # Sec. 3.1 reserve cost curve
        def cost(r_mw: float) -> float:
            rb = max(0.0, r_mw - r_vpp)
            return (c_opp * rb + 0.5 * 6.20 * (rb ** 2) + 4.00 * 400.0 * sig_jump * math.exp(-r_mw / sig_jump)) / 1000.0

        costs = {r_mw: cost(float(r_mw)) for r_mw in (20, 30, 40, 50, 60, 70, 80)}
        best_r = min(costs, key=lambda r_mw: (costs[r_mw], r_mw))
        vpp_tier = f"VPP_{int(10 * round(r_vpp / 10.0))}MW"
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        call = f"FCR_{best_r}MW|{vpp_tier}|{opp_band}"

        # Assert exact parity with generator/figures.json
        assert abs(abs(cov_wp) - figs["step1"]["abs_cov_wp"]) < 1e-5
        assert abs(beta_imb - figs["step1"]["beta_imb"]) < 1e-5
        assert abs(c_opp - figs["step1"]["c_opp_eur_k_mw_yr"]) < 1e-4
        assert abs(jv_hr - figs["step2"]["jv_hr"]) < 1e-4
        assert abs(iv_hr - figs["step2"]["iv_hr"]) < 1e-4
        assert abs(sig_jump - figs["step2"]["sig_jump_mw"]) < 1e-5
        assert abs(beta_dr - figs["step3"]["beta_dr_kw_per_kwh"]) < 1e-6
        assert abs(r_vpp - figs["step3"]["r_vpp_mw"]) < 1e-5
        assert abs(hung_mm - figs["step3"]["hung_mismatch_rate"]) < 1e-6
        assert abs(costs[best_r] - figs["decision"]["min_annual_cost_eur_m"]) < 1e-5
        assert call == figs["decision"]["call"] == "FCR_50MW|VPP_30MW|MID"

    print(
        f"PASS  ag_task14 v7 independent verify: {call} | c_opp={c_opp:.4f} | "
        f"sig_jump={sig_jump:.4f} MW | R_vpp={r_vpp:.4f} MW | C(50)={costs[best_r]:.6f} EUR M/yr"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify_bundle())
