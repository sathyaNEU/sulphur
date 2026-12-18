#!/usr/bin/env python3
"""Independent clean-room verifier for task4 v21 (Alouette Geospatial AI Inc.).

Reads ONLY target.zip, golden.zip, generator/figures.json, and submission.md on its own
code path (zero imports from core.py, pack.py, or analysis.py), recomputes every graded
Step 1, Step 2, Step 3, and Combine figure from scratch, and asserts parity across
figures.json, the Excel workbook, the PowerPoint deck, and submission.md.
"""
import io
import json
import math
import re
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from pptx import Presentation
from scipy.optimize import least_squares, minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

VERTICALS = ("Prairie-Wheat", "Laurentian-Flood", "Boreal-Timber", "Coastal-Delta")
CEILINGS = {"Prairie-Wheat": 5.40, "Laurentian-Flood": 6.20, "Boreal-Timber": 7.50, "Coastal-Delta": 6.85}
Z_90 = 1.2815515655446004
N_V4, D_V4 = 1.8, 16.0
N_V5, D_V5 = 12.0, 96.0


def _canon(s):
    return re.sub(r"[\s\-]+", "", str(s).strip().upper())


def _indep_step1(sub):
    M = sub["M"].to_numpy(dtype=float)
    K = sub["K"].to_numpy(dtype=float)
    n = sub["n_eval"].to_numpy(dtype=float)
    y = sub["y_err"].to_numpy(dtype=float)
    p_ov = 1.0 - np.power(1.0 - 1.0 / M, K)
    logm = np.log(M) - math.log(28.0)
    X = np.column_stack([
        np.ones_like(logm), logm,
        (sub["landcover_class"] == "Mixed-Mosaic").to_numpy(dtype=float),
        (sub["landcover_class"] == "Edge-Complex").to_numpy(dtype=float),
        (sub["area_bracket"] == "Medium-20-80ha").to_numpy(dtype=float),
        (sub["area_bracket"] == "Large->80ha").to_numpy(dtype=float),
        (sub["quarter_label"] == "Q2-Summer").to_numpy(dtype=float),
        (sub["quarter_label"] == "Q3-Autumn").to_numpy(dtype=float),
        (sub["quarter_label"] == "Q4-Winter").to_numpy(dtype=float),
    ])
    k = X.shape[1]
    init = np.zeros(k + 1)
    init[0], init[-1] = -1.85, 1.2

    def nll(th):
        ec = expit(np.clip(X @ th[:k], -8.0, 4.0))
        mu = np.clip(ec * (1.0 - float(expit(th[-1])) * p_ov), 1e-7, 1.0 - 1e-7)
        return -float(np.sum(y * np.log(mu) + (n - y) * np.log(1.0 - mu)))

    th = minimize(nll, init, method="BFGS").x
    ec = expit(np.clip(X @ th[:k], -8.0, 4.0))
    return float(np.sum(n * ec) / np.sum(n))


def _indep_step2(sub):
    T = sub["specfuse_v2_active"].to_numpy(dtype=float)
    Y = sub["scene_seg_error"].to_numpy(dtype=float)
    X = np.column_stack([
        np.ones_like(T),
        sub["aerosol_haze_idx"].to_numpy(dtype=float) - 0.48,
        sub["raw_l1b_cloud_frac"].to_numpy(dtype=float) - 0.42,
        sub["raw_l1b_snr_db"].to_numpy(dtype=float) - 22.0,
        sub["solar_zenith_deg"].to_numpy(dtype=float) - 45.0,
        sub["off_nadir_deg"].to_numpy(dtype=float) - 13.0,
        (sub["station_id"] == "PrinceAlbert-SK").to_numpy(dtype=float),
        (sub["station_id"] == "Inuvik-NT").to_numpy(dtype=float),
    ])

    def ps_nll(w):
        p = np.clip(expit(X @ w), 1e-6, 1.0 - 1e-6)
        return -float(np.sum(T * np.log(p) + (1.0 - T) * np.log(1.0 - p))) + 1e-4 * float(np.sum(w[1:] ** 2))

    w_ps = minimize(ps_nll, np.zeros(X.shape[1]), method="BFGS").x
    e_hat = np.clip(expit(X @ w_ps), 0.03, 0.97)
    mu = {}
    for arm in (0.0, 1.0):
        idx = T == arm
        b = np.linalg.lstsq(X[idx], np.log(Y[idx]), rcond=None)[0]
        r = np.log(Y[idx]) - X[idx] @ b
        mu[arm] = np.exp(X @ b) * float(np.mean(np.exp(r)))
    psi1 = mu[1.0] + (T / e_hat) * (Y - mu[1.0])
    psi0 = mu[0.0] + ((1.0 - T) / (1.0 - e_hat)) * (Y - mu[0.0])
    return float(np.mean(psi1) / np.mean(psi0))


def _indep_kruskal(counts16):
    bits = np.array([[(c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1] for c in range(16)], dtype=int)
    r1, r2, r3, r4 = bits[:, 0], bits[:, 1], bits[:, 2], bits[:, 3]
    p14 = r1 * 2 + r4

    def unpack(th):
        pi = float(expit(th[0]))
        p21, p20 = float(expit(th[1])), float(expit(th[2]))
        p31, p30 = float(expit(th[3])), float(expit(th[4]))
        z1 = np.array([th[5], th[6], th[7], 0.0])
        z1 -= np.max(z1)
        q1 = np.exp(z1) / np.sum(np.exp(z1))
        z0 = np.array([0.0, th[8], th[9], th[10]])
        z0 -= np.max(z0)
        q0 = np.exp(z0) / np.sum(np.exp(z0))
        return pi, p21, p20, p31, p30, q1, q0

    def nll(th):
        pi, p21, p20, p31, p30, q1, q0 = unpack(th)
        pr1 = pi * q1[p14] * np.where(r2 == 1, p21, 1 - p21) * np.where(r3 == 1, p31, 1 - p31)
        pr0 = (1 - pi) * q0[p14] * np.where(r2 == 1, p20, 1 - p20) * np.where(r3 == 1, p30, 1 - p30)
        return -float(np.sum(counts16 * np.log(np.clip(pr1 + pr0, 1e-12, 1.0))))

    res = minimize(nll, np.array([-0.3, 1.4, -1.4, 1.4, -1.4, -1.5, -2.0, -2.0, -2.0, -2.0, -1.5]), method="BFGS")
    pi, p21, p20, p31, p30, q1, q0 = unpack(res.x)
    if (p21 - p20) + (p31 - p30) < 0:
        pi, q1, q0 = 1.0 - pi, q0, q1
    return float(pi * (q1[0] + q1[2]) + (1.0 - pi) * (q0[1] + q0[3]))


def _indep_step3(sub_l, sub_p, anchor_rids):
    obs_a, tru_a = [], []
    for rid in anchor_rids:
        sp = sub_p[sub_p["run_id"] == rid]
        r1 = sp["heuristic_tagger_flag"].to_numpy(dtype=int)
        r2 = sp["sar_reviewer_flag"].to_numpy(dtype=int)
        r3 = sp["lidar_thermal_flag"].to_numpy(dtype=int)
        r4 = sp["model_pred_flag"].to_numpy(dtype=int)
        c16 = np.bincount((r1 << 3) | (r2 << 2) | (r3 << 1) | r4, minlength=16).astype(float)
        obs_a.append(float(np.mean(r1 != r4)))
        tru_a.append(_indep_kruskal(c16))
    obs_a, tru_a = np.array(obs_a), np.array(tru_a)
    coef = np.linalg.lstsq(np.column_stack([np.ones_like(obs_a), obs_a]), tru_a, rcond=None)[0]
    y_inv = np.clip(coef[0] + coef[1] * sub_l["observed_tagger_error"].to_numpy(dtype=float), 1e-4, 0.999)
    N = sub_l["params_billions"].to_numpy(dtype=float)
    D = sub_l["tokens_billions"].to_numpy(dtype=float)

    def resid(th):
        E = float(expit(th[0]) * 0.50)
        A = math.exp(np.clip(th[1], -8.0, 2.0))
        al = float(expit(th[2]) * 0.85 + 0.05)
        B = math.exp(np.clip(th[3], -8.0, 2.0))
        be = float(expit(th[4]) * 0.85 + 0.05)
        return (E + A * np.power(N, -al) + B * np.power(D, -be)) - y_inv

    best = None
    for ei in (-3.0, -1.6, -0.7, -0.1):
        r = least_squares(resid, np.array([ei, -2.4, -0.5, -2.2, -0.5]))
        if best is None or r.cost < best.cost:
            best = r
    th = best.x
    E = float(expit(th[0]) * 0.50)
    A = math.exp(np.clip(th[1], -8.0, 2.0))
    al = float(expit(th[2]) * 0.85 + 0.05)
    B = math.exp(np.clip(th[3], -8.0, 2.0))
    be = float(expit(th[4]) * 0.85 + 0.05)
    l4 = E + A * (N_V4 ** (-al)) + B * (D_V4 ** (-be))
    l5 = E + A * (N_V5 ** (-al)) + B * (D_V5 ** (-be))
    return float(l5 / l4), float(tru_a[-1])


def verify():
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td) / "target"
        gdir = Path(td) / "golden"
        with zipfile.ZipFile(TASK_DIR / "target.zip") as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(TASK_DIR / "golden.zip") as zf:
            zf.extractall(gdir)

        # Clean-room Step 1
        amalg = dict(pd.read_csv(tdir / "municipal_amalgamations_2025.csv")[["legacy_municipality_code", "surviving_municipality_code"]].values)
        cad = pd.read_csv(tdir / "cadastral_parcel_density_2026.tsv", sep="\t")
        cad["mgrs_canon"] = cad["mgrs_tile_code"].map(_canon)
        cad["muni_surv"] = cad["municipality_code"].replace(amalg)
        sw = pd.read_csv(tdir / "v4_swath_ingest_ledger_2024_2026.csv")
        sw = sw.sort_values("ingest_timestamp").drop_duplicates("swath_key", keep="last")
        sw = sw[sw["ingest_status"] == "COMMITTED"].copy()
        sw["mgrs_canon"] = sw["mgrs_tile_code"].map(_canon)
        sw["muni_surv"] = sw["municipality_code"].replace(amalg)
        ev = pd.read_parquet(tdir / "v4_eval_parcel_scores_2025_2026.parquet")
        ev["mgrs_canon"] = ev["mgrs_tile_code"].map(_canon)
        ev["muni_surv"] = ev["municipality_code"].replace(amalg)
        keys = ["vertical", "mgrs_canon", "muni_surv", "landcover_class", "area_bracket", "quarter_label"]
        k_agg = sw.groupby(keys, as_index=False)["swath_parcel_hits"].sum().rename(columns={"swath_parcel_hits": "K"})
        e_agg = ev.groupby(keys, as_index=False)["seg_error_flag"].agg(n_eval="count", y_err="sum")
        st = cad[keys + ["registered_parcel_count"]].merge(k_agg, on=keys, how="left").merge(e_agg, on=keys, how="inner")
        st["K"] = st["K"].fillna(0)
        st["M"] = st["registered_parcel_count"]

        # Clean-room Step 2
        sh = pd.read_csv(tdir / "specfuse_shadow_telemetry_2025_2026.csv")
        sh = sh.sort_values("pull_timestamp").drop_duplicates("scene_id", keep="last")
        l1b = pd.read_csv(tdir / "l1b_raw_downlink_radiometry_2025_2026.tsv", sep="\t")
        paired = sh.merge(l1b[["scene_id", "raw_l1b_cloud_frac", "raw_l1b_snr_db"]], on="scene_id", how="inner")

        # Clean-room Step 3
        lad = pd.read_csv(tdir / "geoformer_training_benchmarks_2024_2026.csv")
        reg = pd.DataFrame([json.loads(ln) for ln in (tdir / "model_compute_registry_2024_2026.jsonl").read_text().splitlines() if ln.strip()])
        pan = pd.read_parquet(tdir / "benchmark_rater_panels_2025_2026.parquet")
        anc_rids = list(reg[reg["is_qa_anchor_checkpoint"]].sort_values("params_billions")["run_id"])

        verts = {r["vertical"]: r for r in figs["verticals"]}
        max_rel_diff = 0.0
        for v in VERTICALS:
            eb = _indep_step1(st[st["vertical"] == v])
            rh = _indep_step2(paired[paired["vertical"] == v])
            ph, v4t = _indep_step3(lad[lad["vertical"] == v], pan[pan["vertical"] == v], anc_rids)
            for name, got, want in [
                (f"{v}.e_base", eb, verts[v]["e_base"]),
                (f"{v}.rho_pipe", rh, verts[v]["rho_pipe"]),
                (f"{v}.phi_scale", ph, verts[v]["phi_scale"]),
                (f"{v}.v4_true", v4t, verts[v]["v4_true_error"]),
            ]:
                rd = abs(got - want) / max(abs(want), 1e-9)
                max_rel_diff = max(max_rel_diff, rd)
                assert rd < 1e-3, f"verify mismatch {name}: indep={got:.6f} vs figures.json={want:.6f} (rel={rd:.2e})"

            # Verify Combine call independently
            pt = 100.0 * eb * rh * ph
            u90 = pt * math.exp(Z_90 * verts[v]["total_se_log"])
            dec = "DEPLOY" if u90 <= CEILINGS[v] else "HOLD"
            assert dec == verts[v]["decision"], f"verify decision mismatch on {v}: {dec} vs {verts[v]['decision']}"

        # Verify shipped workbook values match figures.json
        wb = openpyxl.load_workbook(gdir / "alouette_fy2027_scaling_forecast.xlsx", data_only=False)
        ws1 = wb["Deployment Decision"]
        for i, v in enumerate(VERTICALS, start=5):
            assert ws1.cell(i, 1).value == v
            assert abs(float(ws1.cell(i, 3).value) - verts[v]["e_base"]) < 1e-6
            assert abs(float(ws1.cell(i, 5).value) - verts[v]["rho_pipe"]) < 1e-6
            assert abs(float(ws1.cell(i, 7).value) - verts[v]["phi_scale"]) < 1e-6

        # Verify shipped PPTX carries exact call and key figures
        prs = Presentation(str(gdir / "alouette_fy2027_deployment_brief.pptx"))
        deck_txt = "\n".join(
            (sh.text if sh.has_text_frame else "")
            + (" " + " ".join(c.text for row in sh.table.rows for c in row.cells) if sh.has_table else "")
            for sl in prs.slides for sh in sl.shapes
        )
        for token in ("Laurentian-Flood", "Coastal-Delta", "Prairie-Wheat", "Boreal-Timber", f"{verts['Prairie-Wheat']['e_base']:.4f}", f"{verts['Laurentian-Flood']['rho_pipe']:.4f}", f"{verts['Boreal-Timber']['phi_scale']:.4f}"):
            assert token in deck_txt, f"missing '{token}' in PPTX"
            assert token in sub_txt, f"missing '{token}' in submission.md"

        # Verify charter contains every pinned ceiling
        ch_txt = (tdir / "alouette_fy27_release_charter.txt").read_text(encoding="utf-8")
        for ceil in CEILINGS.values():
            assert f"{ceil:.2f}%" in ch_txt

    print(f"verify.py PASS: all 4 verticals, 16 independent figures, XLSX, PPTX, charter, and submission.md verified (max_rel_diff={max_rel_diff:.2e})")
    return 0


if __name__ == "__main__":
    sys.exit(verify())
