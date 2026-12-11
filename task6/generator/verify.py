#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 14): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/ (CSV + XLSX + PPTX), and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files on independent valid estimators:
  - Step 1: Two-step per-arm interval-censored LogNormal MLE + linear inversion on log reference band
  - Step 2: Per-cycle exact Gaussian REML variance-components deconvolution
  - Step 3: Observation-level heteroskedastic two-step probit Heckit control function
Verifies Basis PDF literal pins via pdftotext, checks golden CSV and PPTX text, and evaluates
golden Excel formulas via LibreOffice Calc headless recalculation (0 formula errors).
"""
import csv
import json
import math
import os
import subprocess
import tempfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_CSV = os.path.join(TASK_DIR, "golden", "tasman_2027_network_triage.csv")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "tasman_2027_quality_loss_model.xlsx")
GOLDEN_PPTX = os.path.join(TASK_DIR, "golden", "tasman_2027_board_briefing.pptx")
FIG_PATH = os.path.join(HERE, "figures.json")

NETWORKS = ["AKL-01", "WLG-02", "CHC-03", "HLZ-04", "TRG-05", "DUD-06", "NPE-07"]
BRACKETS = ["UNDER_25K", "25K_TO_45K", "45K_TO_70K", "70K_TO_100K", "100K_TO_145K", "145K_AND_OVER"]
LOG_EDGES = np.array([-np.inf, math.log(25.0), math.log(45.0), math.log(70.0), math.log(100.0), math.log(145.0), np.inf])
LOG_ARMS = np.log(np.array([20.0, 52.0, 155.0]))
GL40_X, GL40_W = np.polynomial.legendre.leggauss(40)
INV_SQRT2PI = 1.0 / math.sqrt(2.0 * math.pi)


def read_crosswalk():
    legacy = {}
    with open(os.path.join(TARGET, "network_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["network_code"]
    return legacy


def read_approved_plan():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "network_calibration_plan_2027.xlsx"), data_only=True)
    ws = wb["APPROVED_2027"]
    hdr = [c.value for c in ws[1]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        out[rec["network_code"]] = rec
    wb.close()
    return out


def verify_step1_two_step(legacy):
    """Independent Step 1: Per-arm interval-censored LogNormal fits + linear anchoring inversion."""
    arm_map = {20.0: 0, 52.0: 1, 155.0: 2}
    brk_map = {b: i for i, b in enumerate(BRACKETS)}
    dsp = {}
    with open(os.path.join(TARGET, "field_assessment_dispatch_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            dsp[r["assessment_id"]] = arm_map[round(float(r["opening_reference_nzd_k"]), 1)]

    seen = set()
    counts = {g: np.zeros((3, 6), dtype=float) for g in NETWORKS}
    with open(os.path.join(TARGET, "field_severity_brackets_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            aid = r["assessment_id"]
            if aid in seen:
                continue
            seen.add(aid)
            g = legacy.get(r["network_code"], r["network_code"])
            counts[g][dsp[aid], brk_map[r["severity_bracket_nzd"]]] += 1.0
    assert len(seen) == 42000

    def fit_arm(c6):
        def nll(th):
            m, ls = th
            s = math.exp(np.clip(ls, -4.0, 1.5))
            cdfs = np.empty(7)
            cdfs[0] = 0.0
            cdfs[1:6] = special.ndtr((LOG_EDGES[1:-1] - m) / s)
            cdfs[6] = 1.0
            probs = np.clip(np.diff(cdfs), 1e-12, 1.0)
            return -float(np.sum(c6 * np.log(probs)))
        r = optimize.minimize(nll, [4.15, math.log(0.35)], method="BFGS")
        return float(r.x[0]), float(math.exp(r.x[1]))

    out = {}
    x_c = LOG_ARMS - LOG_ARMS.mean()
    for g in NETWORKS:
        m_a, s_a = np.zeros(3), np.zeros(3)
        for a in range(3):
            m_a[a], s_a[a] = fit_arm(counts[g][a])
        gamma = float(np.clip(np.sum(x_c * (m_a - m_a.mean())) / np.sum(x_c * x_c), 0.01, 0.90))
        mu_u = float((m_a.mean() - gamma * LOG_ARMS.mean()) / (1.0 - gamma))
        sig_u = float(s_a.mean() / (1.0 - gamma))
        out[g] = 1000.0 * float(1.0 - special.ndtr((math.log(100.0) - mu_u) / sig_u))
    return out


def verify_step2_reml(legacy, plan):
    """Independent Step 2: Per-cycle exact Gaussian REML variance-components deconvolution."""
    seen = set()
    dates = set()
    rigs = {g: set() for g in NETWORKS}
    recs = []
    with open(os.path.join(TARGET, "daily_rig_telemetry_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tid = r["telemetry_id"]
            if tid in seen:
                continue
            seen.add(tid)
            g = legacy.get(r["network_code"], r["network_code"])
            d_iso = r["obs_date"]
            rid = r["rig_id"]
            dates.add(d_iso)
            rigs[g].add(rid)
            recs.append((g, rid, d_iso, float(r["sensor_reading_mv"])))
    assert len(seen) == 231000

    d_list = sorted(dates)
    d_idx = {d: i for i, d in enumerate(d_list)}
    T = len(d_list)
    r_lists = {g: sorted(rigs[g]) for g in NETWORKS}
    r_idx = {g: {rid: i for i, rid in enumerate(r_lists[g])} for g in NETWORKS}
    Y_net = {g: np.zeros((len(r_lists[g]), T), dtype=float) for g in NETWORKS}
    for g, rid, d_iso, mv in recs:
        Y_net[g][r_idx[g][rid], d_idx[d_iso]] = mv

    rmask = {g: np.zeros((len(r_lists[g]), T), dtype=bool) for g in NETWORKS}
    with open(os.path.join(TARGET, "calibration_reset_log_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = legacy.get(r["network_code"], r["network_code"])
            rmask[g][r_idx[g][r["rig_id"]], d_idx[r["reset_date"]]] = True

    out = {}
    for g in NETWORKS:
        Y = Y_net[g]
        r_mat = Y - Y.mean(axis=0, keepdims=True)
        M = Y.shape[0]
        d_hats, se2s = [], []
        for i in range(M):
            rd = np.where(rmask[g][i])[0]
            for k, d0 in enumerate(rd):
                d1 = int(rd[k + 1]) if k + 1 < len(rd) else T
                L = d1 - d0
                if L >= 15:
                    x = np.arange(L, dtype=float)
                    y = r_mat[i, d0:d1]
                    xc, yc = x - x.mean(), y - y.mean()
                    sxx = float(np.sum(xc * xc))
                    b = float(np.sum(xc * yc) / sxx)
                    rv = yc - b * xc
                    s2 = float(np.sum(rv * rv) / (L - 2))
                    d_hats.append(b)
                    se2s.append(s2 / sxx)
        dh = np.array(d_hats)
        s2v = np.array(se2s)
        def nll_reml(th):
            mu, lv = th
            v = math.exp(np.clip(lv, -18.0, 2.0))
            tv = v + s2v
            return 0.5 * float(np.sum(np.log(tv) + ((dh - mu) ** 2) / tv))
        res = optimize.minimize(nll_reml, [float(np.mean(dh)), math.log(max(float(np.var(dh) - np.mean(s2v)), 1e-6))], method="BFGS")
        mu_r = float(res.x[0])
        sig_r = math.sqrt(math.exp(float(np.clip(res.x[1], -18.0, 2.0))))
        c27 = float(plan[g]["cadence_operating_days_2027"])
        taus = 0.5 * c27 * (GL40_X + 1.0)
        wts = 0.5 * GL40_W
        sd = np.maximum(sig_r * taus, 1e-9)
        m = mu_r * taus
        pex = (1.0 - special.ndtr((4.0 - m) / sd)) + special.ndtr((-4.0 - m) / sd)
        out[g] = 1000.0 * float(np.sum(wts * pex))
    return out


def verify_step3_heckit(legacy):
    """Independent Step 3: Heteroskedastic two-step probit Heckit control function."""
    z_map = {}
    with open(os.path.join(TARGET, "outreach_contact_attempts_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            z_map[r["module_id"]] = float(int(r["scheduled_retry_rounds"]) - 1)

    seen = set()
    by_g = {g: [] for g in NETWORKS}
    with open(os.path.join(TARGET, "commissioning_verification_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            mid = r["module_id"]
            if mid in seen:
                continue
            seen.add(mid)
            g = legacy.get(r["network_code"], r["network_code"])
            x = (float(r["baseline_risk_index"]) - 50.0) / 12.0
            rv = 1.0 if r["verification_status"] == "COMPLETED" else 0.0
            yv = 1.0 if r["audit_outcome"] == "SEVERE_FAULT" else 0.0
            by_g[g].append((x, z_map[mid], rv, yv))
    assert len(seen) == 84000

    out = {}
    for g in NETWORKS:
        A = np.array(by_g[g], dtype=float)
        X, Z, R, Y = A[:, 0], A[:, 1], A[:, 2], A[:, 3]
        def nll_r(th):
            p = np.clip(special.ndtr(th[0] + th[1] * X + th[2] * Z), 1e-12, 1.0 - 1e-12)
            return -float(np.sum(R * np.log(p) + (1.0 - R) * np.log(1.0 - p)))
        rr = optimize.minimize(nll_r, [-0.85, 0.35, 0.58], method="BFGS")
        eta_r = rr.x[0] + rr.x[1] * X + rr.x[2] * Z
        imr = (INV_SQRT2PI * np.exp(-0.5 * eta_r * eta_r)) / np.clip(special.ndtr(eta_r), 1e-8, 1.0)
        delta_i = np.clip(imr * (imr + eta_r), 0.0, 0.999)
        m = R == 1
        Xm, Ym, imrm, dm = X[m], Y[m], imr[m], delta_i[m]
        def nll_y(th):
            c0, c1, ar = th
            rho = math.tanh(float(np.clip(ar, -2.2, 2.2)))
            sd_i = np.sqrt(np.clip(1.0 - (rho * rho) * dm, 0.05, 1.0))
            p = np.clip(special.ndtr((c0 + c1 * Xm + rho * imrm) / sd_i), 1e-12, 1.0 - 1e-12)
            return -float(np.sum(Ym * np.log(p) + (1.0 - Ym) * np.log(1.0 - p)))
        ry = optimize.minimize(nll_y, [-0.75, 0.50, 0.0], method="BFGS")
        out[g] = 1000.0 * float(np.mean(special.ndtr(ry.x[0] + ry.x[1] * X)))
    return out


def verify_excel_formulas(fig):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, GOLDEN_XLSX],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        recalc_path = os.path.join(td, os.path.basename(GOLDEN_XLSX))
        wb = openpyxl.load_workbook(recalc_path, data_only=True)
        errs = []
        for sname in wb.sheetnames:
            ws = wb[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("#"):
                        errs.append((sname, val))
        assert not errs, f"Excel formula errors: {errs}"
        ws_dec = wb["00 Executive Triage"]
        xl_top3 = []
        xl_ru = None
        for r in range(6, 13):
            ncode = ws_dec.cell(r, 2).value
            tot_v = float(ws_dec.cell(r, 11).value)
            desig = ws_dec.cell(r, 13).value
            exp_v = fig["networks"][ncode]["total_loss_nzd_k"]
            assert abs(tot_v - exp_v) < 0.05, f"Excel formula mismatch on {ncode}: {tot_v} vs {exp_v}"
            if desig == "Priority Intervention (2027)":
                xl_top3.append(ncode)
            elif desig == "Next-in-Line Runner-Up":
                xl_ru = ncode
        assert xl_top3 == fig["top3_ordered"], f"Excel Top-3 mismatch: {xl_top3} vs {fig['top3_ordered']}"
        assert xl_ru == fig["runner_up"], f"Excel Runner-Up mismatch: {xl_ru} vs {fig['runner_up']}"
        wb.close()


def main():
    fig = json.load(open(FIG_PATH, encoding="utf-8"))
    legacy = read_crosswalk()
    plan = read_approved_plan()

    # Verify Basis PDF literal pins
    pdf_txt = " ".join(subprocess.run(
        ["pdftotext", "-layout", os.path.join(TARGET, "TPI_RM_2027_Reliability_Measurement_Basis.pdf"), "-"],
        capture_output=True, text=True, check=True,
    ).stdout.split())
    for tok in ("TPI-RM-2027", "NZD 340.0 thousand", "NZD 100.0 thousand", "4.0 mV", "APPROVED_2027", "unreturned"):
        assert tok in pdf_txt, f"Missing Basis PDF pin: {tok}"

    s1 = verify_step1_two_step(legacy)
    s2 = verify_step2_reml(legacy, plan)
    s3 = verify_step3_heckit(legacy)

    B = fig["bands"]
    tots = {}
    for g in NETWORKS:
        lo1, hi1 = B["step1"][g]
        lo2, hi2 = B["step2"][g]
        lo3, hi3 = B["step3"][g]
        assert lo1 <= s1[g] <= hi1, f"Verify S1 out of band on {g}: {s1[g]:.2f} not in [{lo1},{hi1}]"
        assert lo2 <= s2[g] <= hi2, f"Verify S2 out of band on {g}: {s2[g]:.2f} not in [{lo2},{hi2}]"
        assert lo3 <= s3[g] <= hi3, f"Verify S3 out of band on {g}: {s3[g]:.2f} not in [{lo3},{hi3}]"
        tots[g] = 1.00 * s1[g] + 0.70 * s2[g] + 0.65 * s3[g]

    above = sorted([g for g in NETWORKS if tots[g] >= 340.0], key=lambda g: (-tots[g], g))
    top3 = above[:3]
    ru = above[3] if len(above) >= 4 else "NONE"
    assert top3 == fig["top3_ordered"], f"Independent Top-3 mismatch: {top3} vs {fig['top3_ordered']}"
    assert ru == fig["runner_up"], f"Independent Runner-Up mismatch: {ru} vs {fig['runner_up']}"

    # Verify CSV & PPTX & Excel formulas
    with open(GOLDEN_CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 7 and [r["network_code"] for r in rows[:3]] == top3 and rows[3]["network_code"] == ru

    prs = Presentation(GOLDEN_PPTX)
    assert len(prs.slides) == 5
    s1_txt = " ".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    for tok in top3 + [ru]:
        assert tok in s1_txt, f"Missing {tok} on PPTX Slide 1"

    verify_excel_formulas(fig)

    print("VERIFY PASS (standalone Two-Step Arm Inversion + Cycle REML + Heteroskedastic Heckit CF + LibreOffice Calc 0 errors)")
    print(f"Independent Top-3: {top3}, Runner-up: {ru}")


if __name__ == "__main__":
    main()
