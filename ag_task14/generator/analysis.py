#!/usr/bin/env python3
"""
ag_task14 v10 -- Cut-Pack Empirical Analysis, figures.json, and effort.json Generator
Runs IberRed's shipped target/iberred_telemetry_conformation_etl.py directly on target/,
reconstructs the 3 conformed operational streams, computes all 6 valid estimators + all
wrong triages + Schedule Sec. 2.1/2.2/2.3 business acceptance audits + 216 Cartesian
variant battery + 7-block reserve cost curve, asserts exact numerical parity with core.py,
and emits generator/figures.json and generator/effort.json.
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy import signal as _sig
from scipy.optimize import brentq, minimize
from scipy.stats import levene as _levene, norm as _norm, skew as _skew, ttest_1samp as _ttest_1samp

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import core  # noqa: E402

FIGURES_PATH = os.path.join(GEN_DIR, "figures.json")
EFFORT_PATH = os.path.join(GEN_DIR, "effort.json")

CORRIDOR_IDX = {
    "MESETA_NORTE_400KV": 0,
    "DUERO_EOLO_220KV": 1,
    "TIERRA_CAMPOS_220KV": 2,
    "PALENCIA_SUR_400KV": 3,
}


def _load_conformed_world(staged_dir: Path) -> Tuple[dict, dict]:
    """Read conformed CSVs and conformation_manifest.json emitted by the shipped ETL."""
    manifest = json.loads((staged_dir / "conformation_manifest.json").read_text(encoding="utf-8"))

    w_rows: List[Tuple[str, float]] = []
    with (staged_dir / "conformed_wind_scada_15min.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            w_rows.append((r["interval_utc"], float(r["wind_mw"])))
    p_map: Dict[str, float] = {}
    with (staged_dir / "conformed_mibel_price_15min.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            p_map[r["interval_utc"]] = float(r["price_eur_mwh"])
    assert len(w_rows) == 35040 and len(p_map) == 35040
    W_15m = np.array([v for _, v in w_rows], dtype=float)
    P_15m = np.array([p_map[ts] for ts, _ in w_rows], dtype=float)

    ace_vals: List[float] = []
    with (staged_dir / "conformed_ree_ace_10min.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            ace_vals.append(float(r["ace_delta_mw"]))
    r_ace = np.array(ace_vals, dtype=float)
    assert len(r_ace) == 52560

    oem_map: Dict[str, dict] = {}
    with (staged_dir / "conformed_vpp_oem_registry.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            oem_map[r["unit_id"]] = r
    assert len(oem_map) == 480

    X_l, Z_l, W1_l, W2_l, Y_l, cor_l, sub_l = [], [], [], [], [], [], []
    with (staged_dir / "conformed_dso_dr_events.csv").open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            o = oem_map[r["unit_id"]]
            X_l.append(float(o["battery_kwh"]))
            Z_l.append(float(r["pre_event_soc_frac"]))
            W1_l.append(float(r["feeder_load_ratio"]))
            W2_l.append(float(r["transformer_temp_c"]))
            Y_l.append(float(r["peak_shave_kw"]))
            cor_l.append(CORRIDOR_IDX[r["corridor_code"]])
            sub_l.append(int(r["substation_id"]))
    assert len(Y_l) == 4800

    cut_world = {
        "seed": core.SEED,
        "s1": {"W": W_15m, "P": P_15m, "dt_hr": core.S1_DT_HR, "total_hrs": core.S1_TOTAL_HRS},
        "s2": {"r_ace": r_ace, "total_hrs": len(r_ace) / core.S2_TICKS_PER_HR},
        "s3": {
            "X": np.array(X_l, dtype=float),
            "Z": np.array(Z_l, dtype=float),
            "W1": np.array(W1_l, dtype=float),
            "W2": np.array(W2_l, dtype=float),
            "Y": np.array(Y_l, dtype=float),
            "ev_cor_idx": np.array(cor_l, dtype=int),
            "ev_sub_idx": np.array(sub_l, dtype=int),
        },
    }
    return cut_world, manifest


def _cost_curve_rows(c_opp: float, sig_jump: float, r_vpp: float) -> List[Dict[str, Any]]:
    rows = []
    for r_mw in core.DIAL_BLOCKS_MW:
        r_f = float(r_mw)
        r_bess = max(0.0, r_f - r_vpp)
        opp_eur_k = c_opp * r_bess
        cong_eur_k = 0.5 * core.KAPPA_CONG * (r_bess ** 2)
        pen_eur_k = core.P_PEN_EURK_MW * core.S2_N_ACTUARIAL_YR * sig_jump * math.exp(-r_f / sig_jump)
        tot_eur_m = (opp_eur_k + cong_eur_k + pen_eur_k) / 1000.0
        rows.append({
            "block_code": f"FCR_{int(r_mw)}MW",
            "reserve_mw": int(r_mw),
            "r_bess_mw": r_bess,
            "opp_cost_eur_m": opp_eur_k / 1000.0,
            "cong_cost_eur_m": cong_eur_k / 1000.0,
            "shortfall_pen_eur_m": pen_eur_k / 1000.0,
            "total_cost_eur_m": tot_eur_m,
        })
    order = sorted(range(len(rows)), key=lambda i: (rows[i]["total_cost_eur_m"], rows[i]["reserve_mw"]))
    for rank, idx in enumerate(order, 1):
        rows[idx]["cost_rank"] = rank
        rows[idx]["selected"] = (rank == 1)
    return rows


def _band(gold: float, vals: List[float], floor_rel: float = 0.035) -> List[float]:
    half = max(floor_rel * abs(gold), 1.25 * max(abs(v - gold) for v in vals))
    return [round(gold - half, 6), round(gold + half, 6)]


def _fit_ar1_cycle_audit(W: np.ndarray, P: np.ndarray, bw: float, bic_gold: float) -> Dict[str, Any]:
    """Audit under-specified AR(1) cycle (ARMAX(1,1,1) on dy_t) against UC-UR AR(2) BIC & Ljung-Box(24)."""
    dy = np.diff(P) - bw * np.diff(W)

    def nll(th: np.ndarray) -> float:
        p1v = 0.98 * math.tanh(float(th[0]))
        q1v = 0.98 * math.tanh(float(th[1]))
        e = _sig.lfilter([1.0], [1.0, q1v], _sig.lfilter([1.0, -p1v], [1.0], dy))[2:]
        sa2 = float(np.mean(e ** 2))
        return 0.5 * len(e) * (math.log(2.0 * math.pi) + math.log(max(sa2, 1e-18)) + 1.0)

    res = minimize(nll, np.array([0.5, -0.3]), method="BFGS")
    p1v = 0.98 * math.tanh(float(res.x[0]))
    q1v = 0.98 * math.tanh(float(res.x[1]))
    e = _sig.lfilter([1.0], [1.0, q1v], _sig.lfilter([1.0, -p1v], [1.0], dy))[2:]
    lb_q, lb_p = core._ljung_box(e, 24)
    bic_a1 = 4.0 * math.log(len(e)) + 2.0 * float(res.fun)
    return {
        "phi1": round(p1v, 6),
        "q1": round(q1v, 6),
        "bic": round(bic_a1, 2),
        "dbic_vs_gold": round(bic_a1 - bic_gold, 2),
        "lb_q": round(lb_q, 2),
        "lb_p": round(lb_p, 6),
        "passed": bool(lb_p >= 0.05 and bic_a1 <= bic_gold + 1e-6),
    }


def _fit_det_kink_nlls_diagnostics(cut_world: dict, p3: dict) -> Dict[str, Any]:
    """Fit deterministic-kink additive-error NLLS Y = min(mu_S, mu_D) + eps and strictly nested
    Clark-expectation NLLS E[min(Y_S, Y_D)] on the conformed 4,800-row Step 3 panel."""
    s3 = cut_world["s3"]
    X, Z, W1, W2, Y = s3["X"], s3["Z"], s3["W1"], s3["W2"], s3["Y"]
    n = len(Y)
    p_mn = np.asarray(p3["p_mn"], dtype=float)

    def _nlls_sse(th: np.ndarray) -> float:
        mu_s = th[0] + th[1] * X + th[2] * Z
        mu_d = th[3] + th[4] * W1 + th[5] * W2
        r = Y - np.minimum(mu_s, mu_d)
        return float(np.dot(r, r))

    A_s = np.column_stack([np.ones(n), X, Z])
    A_d = np.column_stack([np.ones(n), W1, W2])

    def _gn_polish(th_init: np.ndarray) -> np.ndarray:
        th_cur = np.asarray(th_init, dtype=float).copy()
        sse_cur = _nlls_sse(th_cur)
        lam = 1e-4
        for _ in range(250):
            mu_s = A_s @ th_cur[:3]
            mu_d = A_d @ th_cur[3:]
            use_s = mu_s <= mu_d
            r = Y - np.where(use_s, mu_s, mu_d)
            J = np.zeros((n, 6), dtype=float)
            J[use_s, :3] = A_s[use_s]
            J[~use_s, 3:] = A_d[~use_s]
            H = J.T @ J + lam * np.eye(6)
            g = J.T @ r
            try:
                step = np.linalg.solve(H, g)
            except np.linalg.LinAlgError:
                break
            accepted = False
            for alpha in (1.0, 0.5, 0.25, 0.1, 0.02, 0.005):
                cand = th_cur + alpha * step
                sse_cand = _nlls_sse(cand)
                if sse_cand < sse_cur - 1e-12:
                    th_cur, sse_cur = cand, sse_cand
                    lam = max(1e-8, lam * 0.5)
                    accepted = True
                    break
            if not accepted:
                lam *= 5.0
                if lam > 1e6:
                    break
        return th_cur

    starts = [
        np.array([p_mn[0], p_mn[1], p_mn[2], p_mn[4], p_mn[5], p_mn[6]], dtype=float),
        np.array([17.0, 0.23, 18.0, 65.0, -25.0, -0.2], dtype=float),
        np.array([15.0, 0.28, 16.0, 68.0, -28.0, -0.25], dtype=float),
    ]
    best_th = starts[0]
    best_sse = _nlls_sse(best_th)
    for st0 in starts:
        th_g = _gn_polish(st0)
        res_nm = minimize(_nlls_sse, th_g, method="Nelder-Mead", options={"xatol": 1e-11, "fatol": 1e-11, "maxiter": 25000})
        for cand in (th_g, res_nm.x, _gn_polish(res_nm.x)):
            s_val = _nlls_sse(cand)
            if s_val < best_sse:
                best_sse, best_th = s_val, cand
    th = best_th
    mu_s_nl = th[0] + th[1] * X + th[2] * Z
    mu_d_nl = th[3] + th[4] * W1 + th[5] * W2
    y_hat_nl = np.minimum(mu_s_nl, mu_d_nl)
    e_nl = Y - y_hat_nl
    delta_nl = mu_s_nl - mu_d_nl
    sse_nl = float(np.dot(e_nl, e_nl))
    sig_nl = math.sqrt(sse_nl / n)
    ll_nl_i = -0.5 * math.log(2.0 * math.pi * sig_nl * sig_nl) - 0.5 * (e_nl / sig_nl) ** 2
    ll_nl = float(np.sum(ll_nl_i))

    mu_s_mn = p_mn[0] + p_mn[1] * X + p_mn[2] * Z
    sig_s_mn = math.exp(float(p_mn[3]))
    mu_d_mn = p_mn[4] + p_mn[5] * W1 + p_mn[6] * W2
    sig_d_mn = math.exp(float(p_mn[7]))
    zs = (Y - mu_s_mn) / sig_s_mn
    zd = (Y - mu_d_mn) / sig_d_mn
    dens_mn = (_norm.pdf(zs) / sig_s_mn) * _norm.sf(zd) + (_norm.pdf(zd) / sig_d_mn) * _norm.sf(zs)
    ll_mn_i = np.log(np.maximum(dens_mn, 1e-300))
    ll_mn = float(np.sum(ll_mn_i))
    dbic_vs_mn = (2.0 * ll_mn - 8.0 * math.log(n)) - (2.0 * ll_nl - 7.0 * math.log(n))
    diff_ll = ll_mn_i - ll_nl_i
    vuong_z = float((np.sum(diff_ll) - 0.5 * (8.0 - 7.0) * math.log(n)) / (math.sqrt(n) * np.std(diff_ll, ddof=1)))
    vuong_z_unadj = float(np.sum(diff_ll) / (math.sqrt(n) * np.std(diff_ll, ddof=1)))

    m_cross = np.abs(delta_nl) <= 3.0
    m_tight = np.abs(delta_nl) <= 2.0
    m_near = np.abs(delta_nl) < 4.0
    m_far = np.abs(delta_nl) >= 8.0
    cross_t, _ = _ttest_1samp(e_nl[m_cross], 0.0)
    kink_t, _ = _ttest_1samp(e_nl[m_tight], 0.0)
    lev_f, _ = _levene(e_nl[m_near], e_nl[m_far])

    def _clark_sse(th_c: np.ndarray) -> float:
        mu_s = th_c[0] + th_c[1] * X + th_c[2] * Z
        mu_d = th_c[3] + th_c[4] * W1 + th_c[5] * W2
        s_eff = math.exp(float(th_c[6]))
        a = (mu_s - mu_d) / s_eff
        ey = mu_s * _norm.cdf(-a) + mu_d * _norm.cdf(a) - s_eff * _norm.pdf(a)
        r = Y - ey
        return float(np.dot(r, r))

    x0_c = np.append(starts[0], math.log(math.hypot(sig_s_mn, sig_d_mn)))
    res_c = minimize(_clark_sse, x0_c, method="BFGS", options={"gtol": 1e-8})
    th_c = res_c.x
    sse_c = float(res_c.fun)
    delta_sse = sse_nl - sse_c
    f_stat = (delta_sse / 1.0) / (sse_c / (n - 7.0))

    bind_cnt = int(np.sum(mu_d_nl < mu_s_nl))
    return {
        "beta_dr": round(float(th[1]), 6),
        "r_vpp_mw": round(float(th[1]) * core.S3_Q_VPP_MWH, 6),
        "a_vpp": round(float(th[0]), 6),
        "feeder_bind_count": bind_cnt,
        "feeder_bind_rate": round(bind_cnt / n, 6),
        "feeder_bind_pct": round(100.0 * bind_cnt / n, 4),
        "rms_kw": round(sig_nl, 6),
        "sse_kw2": round(sse_nl, 2),
        "loglik": round(ll_nl, 4),
        "dbic_vs_mn": round(dbic_vs_mn, 2),
        "vuong_z": round(vuong_z_unadj, 4),
        "vuong_z_bic_adj": round(vuong_z, 4),
        "cross3_n": int(np.sum(m_cross)),
        "cross3_mean_resid_kw": round(float(np.mean(e_nl[m_cross])), 4),
        "cross3_t_stat": round(float(cross_t), 4),
        "kink_n": int(np.sum(m_tight)),
        "kink_mean_resid_kw": round(float(np.mean(e_nl[m_tight])), 4),
        "kink_t_stat": round(float(kink_t), 4),
        "kink_skew": round(float(_skew(e_nl[m_tight])), 4),
        "levene_f": round(float(lev_f), 4),
        "clark_sse_kw2": round(sse_c, 2),
        "clark_delta_sse": round(delta_sse, 2),
        "clark_f_stat": round(float(f_stat), 4),
        "clark_sigma_eff_kw": round(math.exp(float(th_c[6])), 4),
        "clark_beta_dr": round(float(th_c[1]), 6),
        "clark_r_vpp_mw": round(float(th_c[1]) * core.S3_Q_VPP_MWH, 6),
    }


def run_analysis(
    target_dir: str | Path = os.path.join(TASK_DIR, "target"),
    write_files: bool = True,
    figures_path: str = FIGURES_PATH,
    effort_path: str = EFFORT_PATH,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    target_dir = Path(target_dir).resolve()
    etl_script = target_dir / "iberred_telemetry_conformation_etl.py"
    assert etl_script.exists(), f"Missing shipped ETL at {etl_script}"

    with tempfile.TemporaryDirectory(prefix="iberred_analysis_") as tmp_s:
        staged_dir = Path(tmp_s)
        res = subprocess.run(
            [sys.executable, str(etl_script), "--input", str(target_dir), "--out", str(staged_dir), "--quiet"],
            capture_output=True,
            text=True,
            check=True,
        )
        assert res.returncode == 0, res.stderr
        cut_world, manifest = _load_conformed_world(staged_dir)

    assert manifest["watermark_sealed"] is True
    assert manifest["checks_passed"] == manifest["checks_total"] == 6

    p1 = core._prep_step1(cut_world)
    p2 = core._prep_step2(cut_world)
    p3 = core._prep_step3(cut_world)

    r1_v = {m: core.est_step1(cut_world, m, p1) for m in core.S1_VARIANTS}
    r2_v = {m: core.est_step2(cut_world, m, p2) for m in core.S2_VARIANTS}
    r3_v = {m: core.est_step3(cut_world, m, p3) for m in core.S3_VARIANTS}
    g1, g2, g3 = r1_v["golden"], r2_v["golden"], r3_v["golden"]

    s1_sh = {m: core.est_step1(cut_world, m, p1) for m in ("hurried", "rigorous", "one_fact", "over")}
    s2_sh = {m: core.est_step2(cut_world, m, p2) for m in ("hurried", "rigorous", "one_fact", "over")}
    s3_sh = {m: core.est_step3(cut_world, m, p3) for m in ("hurried", "rigorous", "one_fact", "over")}

    # Verify exact numerical parity against core.generate_world(core.SEED)
    ref_world = core.generate_world(core.SEED)
    ref_g1 = core.est_step1(ref_world, "golden")
    ref_g2 = core.est_step2(ref_world, "golden")
    ref_g3 = core.est_step3(ref_world, "golden")
    assert abs(g1["c_opp"] - ref_g1["c_opp"]) < 1e-2, f"S1 drift: {g1['c_opp']} vs {ref_g1['c_opp']}"
    assert abs(g2["sig_jump"] - ref_g2["sig_jump"]) < 1e-4, f"S2 drift: {g2['sig_jump']} vs {ref_g2['sig_jump']}"
    assert abs(g3["beta_dr"] - ref_g3["beta_dr"]) < 1e-4, f"S3 drift: {g3['beta_dr']} vs {ref_g3['beta_dr']}"

    d_gold = core.solve_optimal_dial(g1["c_opp"], g2["sig_jump"], g3["r_vpp"])
    g_call = core.classify_dial(g1, g2, g3)
    opp_band = "LOW" if g1["c_opp"] < core.OPP_BAND_LINES[0] else ("HIGH" if g1["c_opp"] >= core.OPP_BAND_LINES[1] else "MID")
    assert g_call == "FCR_50MW|VPP_30MW|MID", f"Unexpected call: {g_call}"

    # Verify Schedule Sec. 2.1, 2.2, and 2.3 business acceptance gates in code!
    s1_fcr50_to_60_copp = float(brentq(
        lambda c: core.annual_reserve_cost_eur_m(60.0, c, g2["sig_jump"], g3["r_vpp"])
        - core.annual_reserve_cost_eur_m(50.0, c, g2["sig_jump"], g3["r_vpp"]),
        10.0, 250.0,
    ))
    s1_fcr50_to_40_copp = float(brentq(
        lambda c: core.annual_reserve_cost_eur_m(40.0, c, g2["sig_jump"], g3["r_vpp"])
        - core.annual_reserve_cost_eur_m(50.0, c, g2["sig_jump"], g3["r_vpp"]),
        150.0, 600.0,
    ))
    s2_fcr50_floor = float(brentq(
        lambda s: core.annual_reserve_cost_eur_m(50.0, g1["c_opp"], s, g3["r_vpp"])
        - core.annual_reserve_cost_eur_m(40.0, g1["c_opp"], s, g3["r_vpp"]),
        10.0, 40.0,
    ))
    s2_fcr50_ceil = float(brentq(
        lambda s: core.annual_reserve_cost_eur_m(60.0, g1["c_opp"], s, g3["r_vpp"])
        - core.annual_reserve_cost_eur_m(50.0, g1["c_opp"], s, g3["r_vpp"]),
        25.0, 60.0,
    ))

    # Step 1 BIC + Ljung-Box(24) whiteness + AR(1) audit
    s1_ar1_audit = _fit_ar1_cycle_audit(cut_world["s1"]["W"], cut_world["s1"]["P"], p1["joint"]["beta_w"], p1["joint"]["bic"])
    assert p1["joint"]["lb_p"] >= 0.05, f"Golden Step 1 LB24 failed: p={p1['joint']['lb_p']}"
    assert p1["dbic_uc0_ar2"] > 2000.0 and p1["uc0_ar2"]["lb_p"] < 0.001
    assert p1["dbic_uc0_meas"] > 2000.0 and p1["dbic_uc0_ar4"] > 400.0 and p1["dbic_uc0_arma21"] > 500.0
    assert s1_ar1_audit["dbic_vs_gold"] > 500.0 and s1_ar1_audit["lb_p"] < 0.001
    assert p1["dbic_ar3"] > 0.0 and p1["dbic_lvl2s"] > 2000.0
    assert p1["spectral_dip_ratio"] < 0.35

    # Step 2 Q4 + sparsity + tail3 audit
    q4a = p2["q4_audit"]
    assert abs(g2["iv_ann"] + g2["jv_ann"] - p2["rv"]) < 1e-2, (
        f"Exact additivity violated: IV+JV={g2['iv_ann'] + g2['jv_ann']:.2f} vs RV={p2['rv']:.2f}"
    )
    assert q4a["hmm_k21_rviv"]["passed"], "Golden HMM-SVJ (RV-IV) must pass held-out Q4 + sparsity test"
    assert q4a["hourly_loggarch_bimodal_sp15"]["passed"], "Hourly Log-GARCH-Bimodal (<=15%) must pass Q4 + sparsity and hold FCR_50MW"
    for bad_k in (
        "raw_garch_merton_uncon", "raw_garch_merton_sp15",
        "bipower_variation", "medrv", "minrv", "tripower", "mad25_4sigma",
        "local_bv_4.0s", "local_bv_3.5s", "local_bv_3.0s", "mancini_loo12_c285",
        "static_3sd", "global_gmm2",
    ):
        assert not q4a[bad_k]["passed"], f"Wrong Step 2 shortcut {bad_k} must FAIL Q4 + sparsity acceptance test"
    for k_name, qv in q4a.items():
        if qv["passed"]:
            assert s2_fcr50_floor < qv["sig_jump"] < s2_fcr50_ceil, (
                f"Q4-passing Step 2 route {k_name} ({qv['sig_jump']:.2f} MW) escaped FCR_50MW [{s2_fcr50_floor:.2f}, {s2_fcr50_ceil:.2f}]"
            )

    # Step 3 BIC + unbiased crossing-region residual audit
    assert abs(p3["cross_t_mn"]) < 2.0, f"Golden MN crossing residual biased: t={p3['cross_t_mn']}"
    assert p3["cross_t_detk"] < -3.0 and p3["cross_t_irw"] < -3.0
    assert p3["dbic_detk"] > 80.0 and p3["dbic_p2"] > 80.0 and p3["dbic_sfa"] > 200.0 and p3["dbic_moe"] > 80.0

    # Core 6 x 6 x 6 = 216 Cartesian variant battery
    cart_flips = 0
    cart_r_cont: List[float] = []
    cart_cost: List[float] = []
    cart_margin: List[float] = []
    for m1 in core.S1_VARIANTS:
        for m2 in core.S2_VARIANTS:
            for m3 in core.S3_VARIANTS:
                d_v = core.solve_optimal_dial(r1_v[m1]["c_opp"], r2_v[m2]["sig_jump"], r3_v[m3]["r_vpp"])
                cart_r_cont.append(d_v["r_cont_mw"])
                cart_cost.append(d_v["min_cost_eur_m"])
                cart_margin.append(d_v["cost_margin_eur_m"])
                if core.classify_dial(r1_v[m1], r2_v[m2], r3_v[m3]) != g_call:
                    cart_flips += 1
    assert cart_flips == 0, f"Cartesian variant flips: {cart_flips}/216"

    # Extended valid-route envelope covering ALL Q4-passing Step 2 routes (324 combos)
    ext_s2_sigs = [r2_v[m2]["sig_jump"] for m2 in core.S2_VARIANTS] + [
        q4a["loo_unif12_rviv"]["sig_jump"],
        q4a["hmm_merton_rviv"]["sig_jump"],
        q4a["hourly_loggarch_bimodal_sp15"]["sig_jump"],
    ]
    ext_r_cont: List[float] = []
    ext_flips = 0
    for m1 in core.S1_VARIANTS:
        for sg2 in ext_s2_sigs:
            for m3 in core.S3_VARIANTS:
                d_e = core.solve_optimal_dial(r1_v[m1]["c_opp"], sg2, r3_v[m3]["r_vpp"])
                ext_r_cont.append(d_e["r_cont_mw"])
                if core.classify_dial(r1_v[m1], {"sig_jump": sg2}, r3_v[m3]) != g_call:
                    ext_flips += 1
    assert ext_flips == 0, f"Extended 324-combo valid-route flips: {ext_flips}/324"

    curve = _cost_curve_rows(g1["c_opp"], g2["sig_jump"], g3["r_vpp"])
    third_row = [r for r in curve if r["cost_rank"] == 3][0]

    b_s1_rho = _band(g1["rho"], [r1_v[m]["rho"] for m in core.S1_VARIANTS])
    b_s1_sigc = _band(g1["sig_c"], [r1_v[m]["sig_c"] for m in core.S1_VARIANTS])
    b_s1_copp = _band(g1["c_opp"], [r1_v[m]["c_opp"] for m in core.S1_VARIANTS])

    b_s2_jv = _band(g2["jv_hr"], [r2_v[m]["jv_hr"] for m in core.S2_VARIANTS])
    b_s2_iv = _band(g2["iv_hr"], [r2_v[m]["iv_hr"] for m in core.S2_VARIANTS])
    b_s2_sig = _band(g2["sig_jump"], [r2_v[m]["sig_jump"] for m in core.S2_VARIANTS])

    b_s3_beta = _band(g3["beta_dr"], [r3_v[m]["beta_dr"] for m in core.S3_VARIANTS])
    b_s3_rvpp = _band(g3["r_vpp"], [r3_v[m]["r_vpp"] for m in core.S3_VARIANTS])
    b_s3_bind = _band(g3["feeder_bind_rate"], [r3_v[m]["feeder_bind_rate"] for m in core.S3_VARIANTS])

    st = manifest["streams"]
    r1_totals = {
        "wind_conformed": int(st["wind_scada_15min"]["conformed_records"]),
        "price_conformed": int(st["mibel_imbalance_15min"]["conformed_records"]),
        "ace_conformed": int(st["ree_ace_10min"]["conformed_records"]),
        "dso_conformed": int(st["dso_substation_dr"]["conformed_records"]),
        "oem_conformed": int(st["vpp_oem_registry"]["conformed_records"]),
    }

    r2_table = {
        "S1_Trend_Cycle_Corr": round(g1["rho"], 6),
        "S1_Pop_Cycle_SD": round(g1["sig_c"], 6),
        "S1_Opp_Cost_Rate": round(g1["c_opp"], 6),
    }
    r3_table = {
        "S2_Jump_Var_Hr": round(g2["jv_hr"], 6),
        "S2_Diff_Var_Hr": round(g2["iv_hr"], 6),
        "S2_Jump_Risk_Scale_MW": round(g2["sig_jump"], 6),
    }
    r4_table = {
        "S3_Beta_DR_kW_kWh": round(g3["beta_dr"], 6),
        "S3_Firm_VPP_MW": round(g3["r_vpp"], 6),
        "S3_Feeder_Bind_Rate": round(g3["feeder_bind_rate"], 6),
    }

    call_legacy = core.classify_dial(s1_sh["hurried"], s2_sh["hurried"], s3_sh["hurried"])
    call_rigorous = core.classify_dial(s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"])
    call_drop_s1 = core.classify_dial(s1_sh["rigorous"], g2, g3)
    call_drop_s2 = core.classify_dial(g1, s2_sh["rigorous"], g3)
    call_drop_s3 = core.classify_dial(g1, g2, s3_sh["rigorous"])
    call_alone_s1 = core.classify_dial(g1, s2_sh["rigorous"], s3_sh["rigorous"])
    call_alone_s2 = core.classify_dial(s1_sh["rigorous"], g2, s3_sh["rigorous"])
    call_alone_s3 = core.classify_dial(s1_sh["rigorous"], s2_sh["rigorous"], g3)
    call_drop_12 = core.classify_dial(s1_sh["rigorous"], s2_sh["rigorous"], g3)
    call_drop_13 = core.classify_dial(s1_sh["rigorous"], g2, s3_sh["rigorous"])
    call_drop_23 = core.classify_dial(g1, s2_sh["rigorous"], s3_sh["rigorous"])

    d_legacy = core.solve_optimal_dial(s1_sh["hurried"]["c_opp"], s2_sh["hurried"]["sig_jump"], s3_sh["hurried"]["r_vpp"])
    d_rigorous = core.solve_optimal_dial(s1_sh["rigorous"]["c_opp"], s2_sh["rigorous"]["sig_jump"], s3_sh["rigorous"]["r_vpp"])

    jv_ann_gold = g2["jv_ann"]
    iv_ann_gold = g2["iv_ann"]
    rv_ann_gold = p2["rv"]
    rv_hr_gold = rv_ann_gold / 8760.0
    iv_plus_jv_hr = g2["iv_hr"] + g2["jv_hr"]
    assert abs(iv_plus_jv_hr - rv_hr_gold) < 1e-4

    det_kink_diag = _fit_det_kink_nlls_diagnostics(cut_world, p3)
    det_kink_diag["alone_call"] = core.classify_dial(g1, g2, {"r_vpp": det_kink_diag["r_vpp_mw"]})
    det_kink_diag["with_uc0_call"] = core.classify_dial(s1_sh["rigorous"], g2, {"r_vpp": det_kink_diag["r_vpp_mw"]})

    # Clean rounded Step 2 Q4 audit records
    s2_q4_out = {}
    for k, v in q4a.items():
        d_alone = core.solve_optimal_dial(g1["c_opp"], v["sig_jump"], g3["r_vpp"])
        pj_raw = float(v["p_jump"])
        s2_q4_out[k] = {
            "sig_jump_mw": round(float(v["sig_jump"]), 6),
            "alone_fcr_block": d_alone["dial_label"],
            "p_jump": round(pj_raw, 6) if math.isfinite(pj_raw) else None,
            "p_jump_pct": round(100.0 * pj_raw, 4) if math.isfinite(pj_raw) else None,
            "sparse_ok": bool(v["sparse_ok"]),
            "var": round(float(v["var"]), 4),
            "skew": round(float(v["skew"]), 4),
            "kurt": round(float(v["kurt"]), 4),
            "jb": round(float(v["jb"]), 2),
            "jb_p": round(float(v["jb_p"]), 6),
            "zdr": round(float(v["zdr"]), 4),
            "tail3": round(float(v["tail3"]), 6),
            "tail3_pct": round(100.0 * float(v["tail3"]), 3),
            "passed": bool(v["passed"]),
        }

    # Helper to format Step 1 wrong triages with alone block & call
    def _s1_wrong(sig_c_v: float, extra: Dict[str, Any] | None = None) -> Dict[str, Any]:
        c_v = core.S1_OPP_MULT * sig_c_v
        d_a = core.solve_optimal_dial(c_v, g2["sig_jump"], g3["r_vpp"])
        out = {
            "sig_c": round(sig_c_v, 6),
            "c_opp": round(c_v, 6),
            "alone_fcr_block": d_a["dial_label"],
            "alone_call": core.classify_dial({"c_opp": c_v}, g2, g3),
        }
        if extra:
            out.update(extra)
        return out

    jf = p1["joint"]
    kc = p1["kalman_chk"]
    p_mn = p3["p_mn"]
    figures: Dict[str, Any] = {
        "task_id": "ag_task14",
        "version": "v10",
        "seed": core.SEED,
        "entity": "IberRed Grid Storage and Balancing S.A.",
        "hub_code": "ES_MESETA_NORTE",
        "as_of": "2028-03-15",
        "R1_conformed_totals": r1_totals,
        "R2_step1_bundle": r2_table,
        "R3_step2_bundle": r3_table,
        "R4_step3_bundle": r4_table,
        "R5_decision_call": g_call,
        "decision": {
            "call": g_call,
            "fcr_block_code": d_gold["dial_label"],
            "fcr_block_mw": d_gold["dial_mw"],
            "vpp_tier_code": d_gold["vpp_tier_label"],
            "vpp_tier_mw": d_gold["vpp_tier_mw"],
            "merchant_opp_band": opp_band,
            "continuous_r_star_mw": round(d_gold["r_cont_mw"], 6),
            "bess_lockup_continuous_mw": round(d_gold["r_bess_cont_mw"], 6),
            "bess_lockup_discrete_mw": round(d_gold["r_bess_disc_mw"], 6),
            "min_annual_cost_eur_m": round(d_gold["min_cost_eur_m"], 6),
            "runner_up_code": f"FCR_{d_gold['runner_up_mw']}MW",
            "runner_up_mw": d_gold["runner_up_mw"],
            "runner_up_cost_eur_m": round(d_gold["runner_up_cost_eur_m"], 6),
            "cost_margin_eur_m": round(d_gold["cost_margin_eur_m"], 6),
            "cost_margin_eur_k": round(d_gold["cost_margin_eur_m"] * 1000.0, 3),
            "third_place_code": third_row["block_code"],
            "third_place_cost_eur_m": round(third_row["total_cost_eur_m"], 6),
            "margin_vs_third_eur_m": round(third_row["total_cost_eur_m"] - d_gold["min_cost_eur_m"], 6),
        },
        "constants": {
            "S1_OPP_MULT": core.S1_OPP_MULT,
            "S1_N_TICKS": core.S1_N_TICKS,
            "S1_DT_HR": core.S1_DT_HR,
            "S1_TOTAL_HRS": core.S1_TOTAL_HRS,
            "S1_LB_LAGS": 24,
            "S1_LB_P_MIN": 0.05,
            "S2_N_TICKS": core.S2_N_TICKS,
            "S2_Q4_START": core.S2_Q4_START,
            "S2_Q4_TICKS": core.S2_N_TICKS - core.S2_Q4_START,
            "S2_TOTAL_HRS": 8760.0,
            "S2_JUMP_DIVISOR": core.S2_JUMP_DIVISOR,
            "S2_MAX_JUMP_RATE": core.S2_MAX_JUMP_RATE,
            "S3_N_SUBSTATIONS": core.S3_N_SUBSTATIONS,
            "S3_N_UNITS": core.S3_N_SUBSTATIONS * core.S3_UNITS_PER_SUB,
            "S3_N_EVENTS": core.S3_N_EVENTS,
            "S3_Q_VPP_MWH": core.S3_Q_VPP_MWH,
            "KAPPA_CONG": core.KAPPA_CONG,
            "P_PEN_EURK_MW": core.P_PEN_EURK_MW,
            "S2_N_ACTUARIAL_YR": core.S2_N_ACTUARIAL_YR,
            "PEN_ANNUAL_COEF": core.P_PEN_EURK_MW * core.S2_N_ACTUARIAL_YR,
            "EUR_K_PER_M": 1000.0,
            "OPP_BAND_LOW": core.OPP_BAND_LINES[0],
            "OPP_BAND_HIGH": core.OPP_BAND_LINES[1],
            "VPP_LINES": core.VPP_ACCRED_LINES_MW,
            "DIAL_BLOCKS": [int(x) for x in core.DIAL_BLOCKS_MW],
            "HMM_GRID_K": 21,
            "HMM_BLOCK_TICKS": 6,
            "HMM_EM_ITERS": 16,
            "HMM_Q4_EM_ITERS": 14,
            "HMM_MAD_WINDOW": 109,
            "HMM_MAD_SCALE": 0.67448975,
            "HMM_GRID_LO_MULT": 0.72,
            "HMM_GRID_HI_MULT": 1.35,
            "HMM_INIT_P": 0.11,
            "HMM_INIT_MJ": 2.40,
            "HMM_INIT_VJ": 0.04,
            "HMM_INIT_PHI": 0.985,
            "HMM_INIT_TAU": 0.10,
            "Q4_JB_P_MIN": 0.05,
            "Q4_KURT_MAX": 0.15,
            "Q4_VAR_LO": 0.94,
            "Q4_VAR_HI": 1.06,
            "Q4_TAIL3_SIGMA": 3.0,
            "Q4_TAIL3_MIN": 0.0015,
            "MANCINI_C_THR": 2.85,
        },
        "conformation_manifest": manifest,
        "step1": {
            "beta_w": round(jf["beta_w"], 10),
            "phi1": round(jf["phi1"], 10),
            "phi2": round(jf["phi2"], 10),
            "sig_eta": round(jf["sig_eta"], 10),
            "sig_eps": round(jf["sig_eps"], 10),
            "rho": round(g1["rho"], 10),
            "q1": round(jf["q1"], 10),
            "q2": round(jf["q2"], 10),
            "sig_a": round(jf["sig_a"], 10),
            "sig_c": round(g1["sig_c"], 10),
            "c_opp_eur_k_mw_yr": round(g1["c_opp"], 10),
            "merchant_opp_band": opp_band,
            "ll": round(jf["ll"], 4),
            "bic": round(jf["bic"], 2),
            "n_eff": int(jf["n_eff"]),
            "lb24_q": round(jf["lb_q"], 4),
            "lb24_p": round(jf["lb_p"], 6),
            "lb24_passed": bool(jf["lb_p"] >= 0.05),
            "adf_t": round(p1["adf_t"], 4),
            "spectral_dip_ratio": round(p1["spectral_dip_ratio"], 6),
            "fcr50_to_60_copp_floor": round(s1_fcr50_to_60_copp, 4),
            "fcr50_to_40_copp_ceil": round(s1_fcr50_to_40_copp, 4),
            "kalman_rts_check": {
                "ll_kalman": round(kc["ll_kalman"], 4),
                "bn_filt_sd": round(kc["bn_filt_sd"], 6),
                "bn_filt_copp": round(core.S1_OPP_MULT * kc["bn_filt_sd"], 6),
                "rts_point_sd": round(kc["rts_point_sd"], 6),
                "rts_point_copp": round(core.S1_OPP_MULT * kc["rts_point_sd"], 6),
                "rts_post_rms": round(kc["rts_post_rms"], 6),
                "rts_post_rms_copp": round(core.S1_OPP_MULT * kc["rts_post_rms"], 6),
            },
            "bic_audit": {
                "uc_ur_ar2_joint": {"bic": round(jf["bic"], 2), "dbic": 0.0, "lb24_q": round(jf["lb_q"], 2), "lb24_p": round(jf["lb_p"], 6), "c_opp": round(g1["c_opp"], 4), "passed": True},
                "arimax212_mnz": {"bic": round(p1["arimax"]["bic"], 2), "dbic": round(p1["arimax"]["bic"] - jf["bic"], 4), "lb24_q": round(p1["arimax"]["lb_q"], 2), "lb24_p": round(p1["arimax"]["lb_p"], 6), "c_opp": round(core.S1_OPP_MULT * p1["arimax"]["sig_c"], 4), "passed": True},
                "diff_ols_ucur": {"bic": round(p1["diff2s"]["bic"], 2), "dbic": round(p1["diff2s"]["bic"] - jf["bic"], 2), "lb24_q": round(p1["diff2s"]["lb_q"], 2), "lb24_p": round(p1["diff2s"]["lb_p"], 6), "c_opp": round(core.S1_OPP_MULT * p1["diff2s"]["sig_c"], 4), "passed": True},
                "uc_ur_ar3_whittle": {"dbic": round(p1["dbic_ar3"], 2), "c_opp": round(core.S1_OPP_MULT * p1["ar3"]["sig_c"], 4), "passed": False},
                "uc0_ar2": {"bic": round(p1["uc0_ar2"]["bic"], 2), "dbic": round(p1["dbic_uc0_ar2"], 2), "lb24_q": round(p1["uc0_ar2"]["lb_q"], 2), "lb24_p": round(p1["uc0_ar2"]["lb_p"], 6), "c_opp": round(core.S1_OPP_MULT * p1["uc0_ar2"]["sig_c"], 4), "passed": False},
                "uc0_ar2_meas": {"dbic": round(p1["dbic_uc0_meas"], 2), "c_opp": round(core.S1_OPP_MULT * p1["uc0_meas"]["sig_c"], 4), "passed": False},
                "uc0_ar4": {"dbic": round(p1["dbic_uc0_ar4"], 2), "c_opp": round(core.S1_OPP_MULT * p1["uc0_ar4"]["sig_c"], 4), "passed": False},
                "uc0_arma21": {"dbic": round(p1["dbic_uc0_arma21"], 2), "c_opp": round(core.S1_OPP_MULT * p1["uc0_arma21"]["sig_c"], 4), "passed": False},
                "ar1_cycle_armax111": s1_ar1_audit,
                "level_ols_ucur": {"bic": round(p1["lvl2s"]["bic"], 2), "dbic": round(p1["dbic_lvl2s"], 2), "lb24_q": round(p1["lvl2s"]["lb_q"], 2), "lb24_p": round(p1["lvl2s"]["lb_p"], 6), "c_opp": round(core.S1_OPP_MULT * p1["lvl2s"]["sig_c"], 4), "passed": False},
            },
            "bands": {"rho": b_s1_rho, "sig_c": b_s1_sigc, "c_opp": b_s1_copp},
            "valid_variants": {
                m: {
                    "beta_w": round(r1_v[m]["beta_w"], 6),
                    "rho": round(r1_v[m]["rho"], 6),
                    "sig_eta": round(r1_v[m]["sig_eta"], 6),
                    "sig_c": round(r1_v[m]["sig_c"], 6),
                    "c_opp": round(r1_v[m]["c_opp"], 6),
                }
                for m in core.S1_VARIANTS
            },
            "wrong_triages": {
                "uc0_ar2": _s1_wrong(p1["uc0_ar2"]["sig_c"], {"dbic": round(p1["dbic_uc0_ar2"], 2), "lb24_q": round(p1["uc0_ar2"]["lb_q"], 2), "lb24_p": round(p1["uc0_ar2"]["lb_p"], 6)}),
                "uc0_ar2_meas": _s1_wrong(p1["uc0_meas"]["sig_c"], {"dbic": round(p1["dbic_uc0_meas"], 2)}),
                "uc0_ar4": _s1_wrong(p1["uc0_ar4"]["sig_c"], {"dbic": round(p1["dbic_uc0_ar4"], 2)}),
                "uc0_arma21": _s1_wrong(p1["uc0_arma21"]["sig_c"], {"dbic": round(p1["dbic_uc0_arma21"], 2)}),
                "bn_filtered_sd": _s1_wrong(p1["sig_c_bn_filt"]),
                "diff15_resid_sd": _s1_wrong(p1["sig_c_diff15"]),
                "legacy_ols_resid_sd": _s1_wrong(p1["sig_c_ols"]),
                "raw_p_omit_w": _s1_wrong(p1["raw_p"]["sig_c"]),
                "hp_1600": _s1_wrong(p1["sig_c_hp1600"]),
                "hamilton_24_4": _s1_wrong(p1["sig_c_ham24"]),
                "rolling_24h": _s1_wrong(p1["sig_c_roll24"]),
            },
        },
        "step2": {
            "rv_ann": round(rv_ann_gold, 8),
            "rv_hr": round(rv_hr_gold, 8),
            "jv_ann": round(jv_ann_gold, 8),
            "iv_ann": round(iv_ann_gold, 8),
            "jv_hr": round(g2["jv_hr"], 8),
            "iv_hr": round(g2["iv_hr"], 8),
            "iv_plus_jv_hr": round(iv_plus_jv_hr, 8),
            "sig_jump_mw": round(g2["sig_jump"], 8),
            "jv_share": round(g2["jv_share"], 6),
            "jv_share_pct": round(100.0 * g2["jv_share"], 4),
            "fcr50_sig_jump_floor_mw": round(s2_fcr50_floor, 4),
            "fcr50_sig_jump_ceil_mw": round(s2_fcr50_ceil, 4),
            "hmm_params": {
                "p_jump": round(float(p2["hmm21"]["p_jump"]), 6),
                "p_jump_pct": round(100.0 * float(p2["hmm21"]["p_jump"]), 2),
                "m_jump": round(float(p2["hmm21"]["m_jump"]), 6),
                "v_jump": round(float(p2["hmm21"]["v_jump"]), 6),
                "phi_hr": round(float(p2["hmm21"]["phi_hr"]), 6),
                "tau_hr": round(float(p2["hmm21"]["tau_hr"]), 6),
            },
            "mad25_4s_flags": p2["mad25_flags"],
            "q4_acceptance_audit": s2_q4_out,
            "bands": {"jv_hr": b_s2_jv, "iv_hr": b_s2_iv, "sig_jump": b_s2_sig},
            "valid_variants": {
                m: {
                    "jv_hr": round(r2_v[m]["jv_hr"], 6),
                    "iv_hr": round(r2_v[m]["iv_hr"], 6),
                    "sig_jump_mw": round(r2_v[m]["sig_jump"], 6),
                    "jv_share_pct": round(100.0 * r2_v[m]["jv_share"], 4),
                }
                for m in core.S2_VARIANTS
            },
            "wrong_triages": {
                "legacy_static_sd3": {
                    "jv_hr": round(s2_sh["hurried"]["jv_hr"], 6),
                    "sig_jump_mw": round(s2_sh["hurried"]["sig_jump"], 6),
                    "alone_fcr_block": s2_q4_out["static_3sd"]["alone_fcr_block"],
                },
                "bipower_variation": {
                    "jv_hr": round(s2_sh["rigorous"]["jv_hr"], 6),
                    "sig_jump_mw": round(s2_sh["rigorous"]["sig_jump"], 6),
                    "alone_fcr_block": s2_q4_out["bipower_variation"]["alone_fcr_block"],
                },
                "medrv": {
                    "jv_hr": round(s2_sh["one_fact"]["jv_hr"], 6),
                    "sig_jump_mw": round(s2_sh["one_fact"]["sig_jump"], 6),
                    "alone_fcr_block": s2_q4_out["medrv"]["alone_fcr_block"],
                },
                "minrv": {
                    "jv_hr": round(p2["jv_minrv"] / 8760.0, 6),
                    "sig_jump_mw": round(math.sqrt(p2["jv_minrv"] / core.S2_JUMP_DIVISOR), 6),
                    "alone_fcr_block": s2_q4_out["minrv"]["alone_fcr_block"],
                },
                "tripower": {
                    "jv_hr": round(p2["jv_tpv"] / 8760.0, 6),
                    "sig_jump_mw": round(math.sqrt(p2["jv_tpv"] / core.S2_JUMP_DIVISOR), 6),
                    "alone_fcr_block": s2_q4_out["tripower"]["alone_fcr_block"],
                },
                "mad25_4sigma": {
                    "jv_hr": round(p2["jv_mad25"] / 8760.0, 6),
                    "sig_jump_mw": round(math.sqrt(p2["jv_mad25"] / core.S2_JUMP_DIVISOR), 6),
                    "alone_fcr_block": s2_q4_out["mad25_4sigma"]["alone_fcr_block"],
                },
                "local_bv_3.5s": {
                    "jv_hr": round(p2["loc_bv_jv"]["3.5"] / 8760.0, 6),
                    "sig_jump_mw": round(math.sqrt(p2["loc_bv_jv"]["3.5"] / core.S2_JUMP_DIVISOR), 6),
                    "alone_fcr_block": s2_q4_out["local_bv_3.5s"]["alone_fcr_block"],
                },
                "raw_garch_merton_uncon": {
                    "jv_hr": round(p2["garch_uncon"]["jv_rviv"] / 8760.0, 6),
                    "sig_jump_mw": s2_q4_out["raw_garch_merton_uncon"]["sig_jump_mw"],
                    "p_jump_pct": round(100.0 * float(p2["garch_uncon"]["p_jump"]), 2),
                    "alone_fcr_block": s2_q4_out["raw_garch_merton_uncon"]["alone_fcr_block"],
                },
                "raw_garch_merton_sp15": {
                    "jv_hr": round(p2["garch_sp15"]["jv_rviv"] / 8760.0, 6),
                    "sig_jump_mw": s2_q4_out["raw_garch_merton_sp15"]["sig_jump_mw"],
                    "p_jump_pct": round(100.0 * float(p2["garch_sp15"]["p_jump"]), 2),
                    "alone_fcr_block": s2_q4_out["raw_garch_merton_sp15"]["alone_fcr_block"],
                },
                "global_gmm2": {
                    "jv_hr": round(s2_sh["over"]["jv_hr"], 6),
                    "sig_jump_mw": round(s2_sh["over"]["sig_jump"], 6),
                    "alone_fcr_block": s2_q4_out["global_gmm2"]["alone_fcr_block"],
                },
            },
        },
        "step3": {
            "beta_dr_kw_per_kwh": round(g3["beta_dr"], 10),
            "r_vpp_mw": round(g3["r_vpp"], 10),
            "vpp_tier_code": d_gold["vpp_tier_label"],
            "feeder_bind_rate": round(g3["feeder_bind_rate"], 6),
            "feeder_bind_pct": round(100.0 * g3["feeder_bind_rate"], 4),
            "unconstrained_pct": round(100.0 * (1.0 - g3["feeder_bind_rate"]), 4),
            "mn_params": {
                "a_vpp": round(float(p_mn[0]), 6),
                "beta_dr": round(float(p_mn[1]), 6),
                "gamma_soc": round(float(p_mn[2]), 6),
                "sigma_vpp": round(math.exp(float(p_mn[3])), 6),
                "a_grid": round(float(p_mn[4]), 6),
                "gamma_load": round(float(p_mn[5]), 6),
                "gamma_temp": round(float(p_mn[6]), 6),
                "sigma_grid": round(math.exp(float(p_mn[7])), 6),
            },
            "bic_mn": round(p3["bic_mn"], 2),
            "cross_bias_mn_kw": round(p3["cross_bias_mn"], 4),
            "cross_t_mn": round(p3["cross_t_mn"], 4),
            "loglik_mn": round(p3["ll_mn"], 4),
            "loglik_poly2": round(p3["ll_p2"], 4),
            "loglik_sfa": round(p3["ll_sfa"], 4),
            "loglik_moe": round(p3["ll_moe"], 4),
            "dbic_vs_detk": round(p3["dbic_detk"], 2),
            "dbic_vs_poly2": round(p3["dbic_p2"], 2),
            "dbic_vs_sfa": round(p3["dbic_sfa"], 2),
            "dbic_vs_moe": round(p3["dbic_moe"], 2),
            "poly2_resid_skew": round(p3["res_p2_skew"], 4),
            "y_obs_min_kw": round(p3["y_min"], 4),
            "bvn_rho_hat": round(p3["rho_bvn"], 4),
            "bands": {"beta_dr": b_s3_beta, "r_vpp": b_s3_rvpp, "feeder_bind_rate": b_s3_bind},
            "valid_variants": {
                m: {
                    "beta_dr": round(r3_v[m]["beta_dr"], 6),
                    "r_vpp_mw": round(r3_v[m]["r_vpp"], 6),
                    "feeder_bind_rate": round(r3_v[m]["feeder_bind_rate"], 6),
                }
                for m in core.S3_VARIANTS
            },
            "wrong_triages": {
                "legacy_uni_ols": {
                    "beta_dr": round(p3["beta_uni"], 6),
                    "r_vpp_mw": round(p3["beta_uni"] * core.S3_Q_VPP_MWH, 6),
                },
                "multiple_ols": {
                    "beta_dr": round(p3["beta_mul"], 6),
                    "r_vpp_mw": round(p3["beta_mul"] * core.S3_Q_VPP_MWH, 6),
                },
                "top15_headroom_ols": {
                    "beta_dr": round(p3["beta_top15"], 6),
                    "r_vpp_mw": round(p3["beta_top15"] * core.S3_Q_VPP_MWH, 6),
                },
                "poly2_p05": {
                    "beta_dr": round(p3["beta_p2_p05"], 6),
                    "r_vpp_mw": round(p3["beta_p2_p05"] * core.S3_Q_VPP_MWH, 6),
                },
                "poly2_min": {
                    "beta_dr": round(p3["beta_p2_min"], 6),
                    "r_vpp_mw": round(p3["beta_p2_min"] * core.S3_Q_VPP_MWH, 6),
                },
                "quantreg_95": {
                    "beta_dr": round(p3["beta_qr95"], 6),
                    "r_vpp_mw": round(p3["beta_qr95"] * core.S3_Q_VPP_MWH, 6),
                },
                "std_sfa": {
                    "beta_dr": round(p3["beta_sfa"], 6),
                    "r_vpp_mw": round(p3["beta_sfa"] * core.S3_Q_VPP_MWH, 6),
                },
                "ord_2comp_moe": {
                    "beta_dr": round(p3["beta_moe"], 6),
                    "r_vpp_mw": round(p3["beta_moe"] * core.S3_Q_VPP_MWH, 6),
                },
                "naive_avg_ratio": {
                    "beta_dr": round(p3["beta_avg_ratio"], 6),
                    "r_vpp_mw": round(p3["beta_avg_ratio"] * core.S3_Q_VPP_MWH, 6),
                },
                "irw_nlls_25bin": {
                    "beta_dr": round(p3["beta_irw"], 6),
                    "r_vpp_mw": round(p3["beta_irw"] * core.S3_Q_VPP_MWH, 6),
                    "feeder_bind_rate": round(p3["bind_irw"], 6),
                    "cross_bias_kw": round(p3["cross_bias_irw"], 4),
                    "cross_t_stat": round(p3["cross_t_irw"], 4),
                },
                "det_kink_nlls": det_kink_diag,
            },
        },
        "cost_curve": curve,
        "variant_battery": {
            "combinations": len(cart_r_cont),
            "flips": cart_flips,
            "r_cont_min_mw": round(min(cart_r_cont), 6),
            "r_cont_max_mw": round(max(cart_r_cont), 6),
            "all_valid_combinations": len(ext_r_cont),
            "all_valid_flips": ext_flips,
            "all_valid_r_cont_min_mw": round(min(ext_r_cont), 6),
            "all_valid_r_cont_max_mw": round(max(ext_r_cont), 6),
            "min_cost_min_eur_m": round(min(cart_cost), 6),
            "min_cost_max_eur_m": round(max(cart_cost), 6),
            "margin_min_eur_m": round(min(cart_margin), 6),
            "margin_max_eur_m": round(max(cart_margin), 6),
        },
        "wrong_routes_summary": {
            "legacy_etl_v24": {
                "call": call_legacy,
                "r_cont_mw": round(d_legacy["r_cont_mw"], 6),
                "min_cost_eur_m": round(d_legacy["min_cost_eur_m"], 6),
            },
            "rigorous_standard_de": {
                "call": call_rigorous,
                "r_cont_mw": round(d_rigorous["r_cont_mw"], 6),
                "min_cost_eur_m": round(d_rigorous["min_cost_eur_m"], 6),
            },
            "s1_plus_s3_dropped": {
                "call": call_drop_13,
                "r_cont_mw": round(core.solve_optimal_dial(s1_sh["rigorous"]["c_opp"], g2["sig_jump"], s3_sh["rigorous"]["r_vpp"])["r_cont_mw"], 6),
            },
        },
    }

    effort: Dict[str, Any] = {
        "rubric": "v6",
        "steps": {
            "1": {"title": "Correlated trend-cycle intraday arbitrage dispersion", "hard": True, "share": 25.0},
            "2": {"title": "Q4-calibrated stochastic-volatility submerged contingency jump deconvolution", "hard": True, "share": 25.0},
            "3": {"title": "Stochastic feeder-curtailed short-side VPP firm yield", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed telemetry control totals",
                "graded_as": "Instruction following",
                "figure": "R1_conformed_totals",
                "depends": [],
                "golden": r1_totals,
                "passes": {
                    "quick": {
                        "wind_conformed": int(st["wind_scada_15min"]["raw_records"]),
                        "price_conformed": int(st["mibel_imbalance_15min"]["raw_records"]),
                        "ace_conformed": int(st["ree_ace_10min"]["raw_records"]),
                        "dso_conformed": int(st["dso_substation_dr"]["raw_records"]),
                        "oem_conformed": int(st["vpp_oem_registry"]["raw_records"]),
                    },
                    "careful": r1_totals,
                    "thorough": r1_totals,
                },
            },
            {
                "id": "R2",
                "name": "Stationary intraday arbitrage cycle dispersion and c_opp",
                "graded_as": "Step 1",
                "step": "1",
                "figure": "R2_step1_bundle",
                "depends": ["R1"],
                "precedent": ["L162", "L163"],
                "golden": r2_table,
                "bands": {
                    "S1_Trend_Cycle_Corr": b_s1_rho,
                    "S1_Pop_Cycle_SD": b_s1_sigc,
                    "S1_Opp_Cost_Rate": b_s1_copp,
                },
                "passes": {
                    "quick": {
                        "S1_Trend_Cycle_Corr": round(s1_sh["hurried"]["rho"], 6),
                        "S1_Pop_Cycle_SD": round(s1_sh["hurried"]["sig_c"], 6),
                        "S1_Opp_Cost_Rate": round(s1_sh["hurried"]["c_opp"], 6),
                    },
                    "careful": {
                        "S1_Trend_Cycle_Corr": round(s1_sh["rigorous"]["rho"], 6),
                        "S1_Pop_Cycle_SD": round(s1_sh["rigorous"]["sig_c"], 6),
                        "S1_Opp_Cost_Rate": round(s1_sh["rigorous"]["c_opp"], 6),
                    },
                    "thorough": r2_table,
                },
            },
            {
                "id": "R3",
                "name": "Q4-calibrated submerged contingency jump deconvolution",
                "graded_as": "Step 2",
                "step": "2",
                "figure": "R3_step2_bundle",
                "depends": ["R1"],
                "precedent": ["L161", "L162"],
                "golden": r3_table,
                "bands": {
                    "S2_Jump_Var_Hr": b_s2_jv,
                    "S2_Diff_Var_Hr": b_s2_iv,
                    "S2_Jump_Risk_Scale_MW": b_s2_sig,
                },
                "passes": {
                    "quick": {
                        "S2_Jump_Var_Hr": round(s2_sh["hurried"]["jv_hr"], 6),
                        "S2_Diff_Var_Hr": round(s2_sh["hurried"]["iv_hr"], 6),
                        "S2_Jump_Risk_Scale_MW": round(s2_sh["hurried"]["sig_jump"], 6),
                    },
                    "careful": {
                        "S2_Jump_Var_Hr": round(s2_sh["rigorous"]["jv_hr"], 6),
                        "S2_Diff_Var_Hr": round(s2_sh["rigorous"]["iv_hr"], 6),
                        "S2_Jump_Risk_Scale_MW": round(s2_sh["rigorous"]["sig_jump"], 6),
                    },
                    "thorough": r3_table,
                },
            },
            {
                "id": "R4",
                "name": "Short-side feeder-curtailed VPP yield and firm accreditation",
                "graded_as": "Step 3",
                "step": "3",
                "figure": "R4_step3_bundle",
                "depends": ["R1"],
                "precedent": ["L163", "L165"],
                "golden": r4_table,
                "bands": {
                    "S3_Beta_DR_kW_kWh": b_s3_beta,
                    "S3_Firm_VPP_MW": b_s3_rvpp,
                    "S3_Feeder_Bind_Rate": b_s3_bind,
                },
                "passes": {
                    "quick": {
                        "S3_Beta_DR_kW_kWh": round(s3_sh["hurried"]["beta_dr"], 6),
                        "S3_Firm_VPP_MW": round(s3_sh["hurried"]["r_vpp"], 6),
                        "S3_Feeder_Bind_Rate": round(s3_sh["hurried"]["feeder_bind_rate"], 6),
                    },
                    "careful": {
                        "S3_Beta_DR_kW_kWh": round(s3_sh["rigorous"]["beta_dr"], 6),
                        "S3_Firm_VPP_MW": round(s3_sh["rigorous"]["r_vpp"], 6),
                        "S3_Feeder_Bind_Rate": round(s3_sh["rigorous"]["feeder_bind_rate"], 6),
                    },
                    "thorough": r4_table,
                },
            },
            {
                "id": "R5",
                "name": "Conformed 2028/29 balancing schedule",
                "graded_as": "Recommendation",
                "figure": "R5_decision_call",
                "depends": ["R2", "R3", "R4"],
                "precedent": ["L162", "L163"],
                "golden": g_call,
                "passes": {
                    "quick": call_legacy,
                    "careful": call_rigorous,
                    "thorough": g_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Permanent marginal-cost baseline shocks and stationary intraday arbitrage cycles carry strongly negatively correlated innovations.",
                "rescues": [],
            },
            {
                "sentence": "Discrete contingency trips are submerged inside smooth time-varying synoptic wind volatility.",
                "rescues": [],
            },
            {
                "sentence": "Metered substation peak shaving reflects the unobserved minimum of true VPP battery capability and stochastic local feeder thermal headroom.",
                "rescues": [],
            },
        ],
        "routes": [
            {"name": "Golden (Joint UC-UR-X MLE + Kitagawa HMM-SVJ RV-IV + Maddala-Nelson MLE)", "answer": g_call, "golden": True},
            {"name": "Legacy ETL v2.4 (OLS resid SD + static 3.5*SD + pooled univariate OLS)", "answer": call_legacy},
            {"name": "Rigorous standard DE (Orthogonal UC-0 AR(2) + Bipower Variation + Det-Kink NLLS)", "answer": call_rigorous},
            {"name": "One-fact shortcut (BN filtered cycle SD + MedRV + 25-bin IRW-NLLS)", "answer": core.classify_dial(s1_sh["one_fact"], s2_sh["one_fact"], s3_sh["one_fact"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [
                {"name": "Joint UC-UR-X MLE + Kitagawa HMM-SVJ K=21 (RV-IV) + MN Normal MLE", "answer": g_call},
                {"name": "ARIMAX(2,1,2)+MNZ + HMM-SVJ K=17 (RV-IV) + MN Exact EM", "answer": core.classify_dial(r1_v["v_arimax212_mnz"], r2_v["v_hmm_k17"], r3_v["v_mn_em"])},
                {"name": "Diff-OLS+UC-UR + HMM-SVJ K=25 (RV-IV) + MN Student-t15", "answer": core.classify_dial(r1_v["v_diff_ols_ucur"], r2_v["v_hmm_k25"], r3_v["v_mn_t15"])},
                {"name": "Whittle Spectral UC-UR + LOO SVJ-EM Unif bw=16 + MN Logistic", "answer": core.classify_dial(r1_v["v_whittle_ucur"], r2_v["v_loo_unif16"], r3_v["v_mn_logistic"])},
                {"name": "UC-UR AR(3) + LOO SVJ-EM Oct24 + MN BVN", "answer": core.classify_dial(r1_v["v_ucur_ar3"], r2_v["v_loo_oct24"], r3_v["v_mn_bvn"])},
                {"name": "Split-Half UC-UR + LOO SVJ-EM Unif bw=24 + 4-Corridor Strat MN", "answer": core.classify_dial(r1_v["v_split_ucur"], r2_v["v_loo_unif24"], r3_v["v_mn_strat4"])},
            ],
            "shortcuts": [
                {"name": "Legacy ETL v2.4", "answer": call_legacy},
                {"name": "Rigorous standard DE", "answer": call_rigorous},
                {"name": "Step 1 dropped alone (Orthogonal UC-0 AR(2))", "answer": call_drop_s1},
                {"name": "Step 2 dropped alone (Bipower Variation)", "answer": call_drop_s2},
                {"name": "Step 3 dropped alone (Det-Kink NLLS)", "answer": call_drop_s3},
            ],
            "perturbations": [
                {"input": "c_opp +10% (within valid family envelope)", "answer": core.classify_dial({"c_opp": g1["c_opp"] * 1.10}, g2, g3)},
                {"input": "c_opp -10% (within valid family envelope)", "answer": core.classify_dial({"c_opp": g1["c_opp"] * 0.90}, g2, g3)},
                {"input": "sig_jump +4% (within valid family envelope)", "answer": core.classify_dial(g1, {"sig_jump": g2["sig_jump"] * 1.04}, g3)},
                {"input": "sig_jump -4% (within valid family envelope)", "answer": core.classify_dial(g1, {"sig_jump": g2["sig_jump"] * 0.96}, g3)},
                {"input": "R_vpp +4% (within valid family envelope)", "answer": core.classify_dial(g1, g2, {"r_vpp": g3["r_vpp"] * 1.04})},
                {"input": "R_vpp -4% (within valid family envelope)", "answer": core.classify_dial(g1, g2, {"r_vpp": g3["r_vpp"] * 0.96})},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": g_call,
            "reflex_route": {"answer": call_rigorous},
            "pairs": [
                {"steps": ["1", "2"], "answer": call_drop_12},
                {"steps": ["1", "3"], "answer": call_drop_13},
                {"steps": ["2", "3"], "answer": call_drop_23},
            ],
            "judgments": [
                {
                    "id": "J1",
                    "name": "Morley-Nelson-Zivot correlated UC-UR intraday arbitrage cycle dispersion (Joint UC-UR-X / ARIMAX(2,1,2) / Whittle)",
                    "kind": "stump",
                    "step": "1",
                    "precedent": ["L162", "L163"],
                    "dropped": {"answer": call_drop_s1, "results_moved": ["R2", "R5"]},
                    "alone": {"answer": call_alone_s1, "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Q4-calibrated smooth 30h synoptic HMM-SVJ / LOO SVJ-EM submerged-jump deconvolution",
                    "kind": "stump",
                    "step": "2",
                    "precedent": ["L161", "L162"],
                    "dropped": {"answer": call_drop_s2, "results_moved": ["R3", "R5"]},
                    "alone": {"answer": call_alone_s2, "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Maddala-Nelson two-sided stochastic short-side disequilibrium MLE",
                    "kind": "stump",
                    "step": "3",
                    "precedent": ["L163", "L165"],
                    "dropped": {"answer": call_drop_s3, "results_moved": ["R4", "R5"]},
                    "alone": {"answer": call_alone_s3, "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Multi-format telemetry watermark conformation and distractor exclusion",
                    "kind": "reflex",
                    "precedent": ["R233", "R234", "R238"],
                },
            ],
        },
    }

    if write_files:
        Path(figures_path).write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")
        Path(effort_path).write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")

    return figures, effort


if __name__ == "__main__":
    figs, eff = run_analysis()
    d = figs["decision"]
    print(
        f"ag_task14 v10 analysis PASS: {d['call']} | R*={d['continuous_r_star_mw']:.3f} MW | "
        f"C(50)={d['min_annual_cost_eur_m']:.4f}M (margin={d['cost_margin_eur_m']:.4f}M vs {d['runner_up_code']}) | "
        f"flips={figs['variant_battery']['flips']}/216"
    )
    print(
        f"  S1: rho={figs['step1']['rho']:.4f}, sig_c={figs['step1']['sig_c']:.4f}, c_opp={figs['step1']['c_opp_eur_k_mw_yr']:.4f} (LB24 p={figs['step1']['lb24_p']:.4f})"
    )
    print(
        f"  S2: JV_hr={figs['step2']['jv_hr']:.4f}, IV_hr={figs['step2']['iv_hr']:.4f}, sig_jump={figs['step2']['sig_jump_mw']:.4f} MW (FCR_50MW floor={figs['step2']['fcr50_sig_jump_floor_mw']:.2f})"
    )
    print(
        f"  S3: beta_DR={figs['step3']['beta_dr_kw_per_kwh']:.6f}, R_vpp={figs['step3']['r_vpp_mw']:.4f} MW, bind={figs['step3']['feeder_bind_rate']:.4f} (cross_t={figs['step3']['cross_t_mn']:+.2f})"
    )
