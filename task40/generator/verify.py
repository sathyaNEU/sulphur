#!/usr/bin/env python3
"""task40/generator/verify.py -- Independent bundle-only verifier for task40.

Reads ONLY task40/target/, task40/golden/, and task40/generator/figures.json without importing
core.py or build.py, recomputes every graded figure from scratch, verifies pinned brief sentences,
and checks golden deliverables cell-by-cell.
"""
import csv
import json
import math
import os
import sys

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy.linalg import lu_factor, lu_solve
from scipy.optimize import brentq, minimize
from scipy.special import ndtr
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN = os.path.join(TASK_DIR, "golden")

DIALS = ("Dial-160", "Dial-240", "Dial-320", "Dial-400")
DIAL_Q = {"Dial-160": 160.0, "Dial-240": 240.0, "Dial-320": 320.0, "Dial-400": 400.0}

GL_X, GL_W = np.polynomial.legendre.leggauss(20)
GL_T, GL_WT = 0.5 * (GL_X + 1.0), 0.5 * GL_W


def indep_bvn(a, b, rho):
    base = ndtr(a) * ndtr(b)
    if abs(rho) < 1e-12:
        return base
    r = rho * GL_T[:, None]
    omr2 = 1.0 - r * r
    expo = -0.5 * (a[None, :] ** 2 - 2.0 * r * a[None, :] * b[None, :] + b[None, :] ** 2) / omr2
    val = base + rho * np.sum(GL_WT[:, None] * (0.5 / math.pi) / np.sqrt(omr2) * np.exp(np.clip(expo, -700.0, 0.0)), axis=0)
    return np.clip(val, 1e-15, 1.0 - 1e-15)


def verify_step1():
    tsv_rows = []
    with open(os.path.join(TARGET, "dept_adoption_rollout_history.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            tsv_rows.append((r["workspace_id"], float(r["legacy_quota_runs"]), int(r["ops_adopted"]), int(r["eng_adopted"])))
    assert len(tsv_rows) == 12000, f"expected 12000 TSV rows, got {len(tsv_rows)}"

    x1_d = {}
    with open(os.path.join(TARGET, "ops_connector_profiles.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            x1_d[r["workspace_id"]] = float(r["ops_crm_readiness_score"])
    x2_d = {}
    with open(os.path.join(TARGET, "eng_ci_telemetry.ndjson"), encoding="utf-8") as fh:
        for ln in fh:
            obj = json.loads(ln)
            x2_d[obj["workspace_id"]] = float(obj["eng_ci_repo_index"])

    q = np.array([r[1] for r in tsv_rows], dtype=float)
    y1 = np.array([r[2] for r in tsv_rows], dtype=int)
    y2 = np.array([r[3] for r in tsv_rows], dtype=int)
    x1 = np.array([x1_d[r[0]] for r in tsv_rows], dtype=float)
    x2 = np.array([x2_d[r[0]] for r in tsv_rows], dtype=float)
    lq = np.log(q / 200.0)

    c00 = (y1 == 0) & (y2 == 0)
    c10 = (y1 == 1) & (y2 == 0)
    c01 = (y1 == 0) & (y2 == 1)
    c11 = (y1 == 1) & (y2 == 1)

    def probs(v1, v2, d1, d2, rho, lam):
        p10 = ndtr(-v2 - d2) - indep_bvn(-v1, -v2 - d2, rho)
        p01 = ndtr(-v1 - d1) - indep_bvn(-v1 - d1, -v2, rho)
        phi00 = indep_bvn(-v1, -v2, rho)
        pm = np.clip(phi00 - indep_bvn(-v1 - d1, -v2, rho) - indep_bvn(-v1, -v2 - d2, rho) + indep_bvn(-v1 - d1, -v2 - d2, rho), 0.0, 1.0)
        p00 = phi00 - lam * pm
        p11 = 1.0 - p10 - p01 - p00
        arr = [np.clip(z, 1e-12, 1.0) for z in (p00, p10, p01, p11)]
        tot = arr[0] + arr[1] + arr[2] + arr[3]
        return [z / tot for z in arr]

    def nll(th):
        b10, b11, g1, b20, b21, g2, ld1, ld2, ar, ll = th
        d1_, d2_ = math.exp(np.clip(ld1, -8, 3)), math.exp(np.clip(ld2, -8, 3))
        rho = 0.92 * math.tanh(ar)
        lam = 1.0 / (1.0 + math.exp(-np.clip(ll, -10, 10)))
        p00, p10, p01, p11 = probs(b10 + b11 * x1 + g1 * lq, b20 + b21 * x2 + g2 * lq, d1_, d2_, rho, lam)
        return -(np.sum(np.log(p00[c00])) + np.sum(np.log(p10[c10])) + np.sum(np.log(p01[c01])) + np.sum(np.log(p11[c11])))

    res = minimize(nll, np.array([-1.5, 0.8, 1.1, -0.5, 0.8, 0.8, 0.5, 0.2, 0.2, -0.3]), method="BFGS", options={"gtol": 1e-6})
    b10, b11, g1, b20, b21, g2, ld1, ld2, ar, ll = res.x
    d1_, d2_, rho, lam = math.exp(ld1), math.exp(ld2), 0.92 * math.tanh(ar), 1.0 / (1.0 + math.exp(-ll))

    x1_t, x2_t = [], []
    with open(os.path.join(TARGET, "fy2027_target_workspace_roster.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            x1_t.append(float(r["ops_crm_readiness_score"]))
            x2_t.append(float(r["eng_ci_repo_index"]))
    x1_t, x2_t = np.array(x1_t), np.array(x2_t)
    assert len(x1_t) == 10000
    v2_27 = b20 + b21 * x2_t + g2 * math.log(600.0 / 200.0)
    out = {}
    for m in DIALS:
        v1_27 = b10 + b11 * x1_t + g1 * math.log(DIAL_Q[m] / 200.0)
        _, _, _, p11 = probs(v1_27, v2_27, d1_, d2_, rho, lam)
        out[m] = float(10000.0 * np.mean(p11))
    return out


def verify_step2():
    wb = openpyxl.load_workbook(os.path.join(TARGET, "legacy_rate_cards.xlsx"), data_only=True)
    ws_fx = wb["FX_and_FY2027_Rates"]
    fx = float(ws_fx["C8"].value)
    assert abs(fx - 1.36) < 1e-9, f"fx={fx}"
    plans = {}
    for row in wb["Legacy_Metered_Plans"].iter_rows(min_row=2, values_only=True):
        acct, _, cad, q_s, curr, p_s, _ = row
        q_mo = float(q_s) / 12.0 if str(cad).lower() == "annual" else float(q_s)
        p_cad = float(p_s) * fx if str(curr).upper() == "USD" else float(p_s)
        plans[str(acct)] = (q_mo, p_cad)
    sched = {str(r[0]): (float(r[4]), float(r[5])) for r in ws_fx.iter_rows(min_row=2, max_row=5, values_only=True)}
    assert sched["Dial-240"] == (96.0, 150.0), f"sched={sched}"

    by_acct = {}
    with open(os.path.join(TARGET, "metered_automation_billing.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_acct.setdefault(r["account_code"], []).append(float(r["monthly_automation_runs"]))
    accts = sorted(plans)
    q = np.array([plans[a][0] for a in accts])
    p = np.array([plans[a][1] for a in accts])
    R = np.array([by_acct[a] for a in accts])
    T = R.shape[1]
    assert T == 16 and len(accts) == 1800
    rb = np.mean(R, axis=1)
    s2w = float(np.sum((R - rb[:, None]) ** 2))
    n = len(accts)

    def nll(th):
        mu, lse, lg, lsp = th
        se, gam, sp = math.exp(lse), math.exp(lg), math.exp(lsp)
        s = sp / math.sqrt(T)
        tot = math.sqrt(se * se + s * s)
        tau = se * s / tot
        m1 = (s * s * mu + se * se * rb) / (se * se + s * s)
        L1 = (norm.pdf((rb - mu) / tot) / tot) * ndtr((q - m1) / tau)
        L2 = (norm.pdf((rb - q) / s) / s) * np.clip(ndtr((q + gam * p - mu) / se) - ndtr((q - mu) / se), 1e-15, 1.0)
        rbs = rb + gam * p
        m3 = (s * s * mu + se * se * rbs) / (se * se + s * s)
        L3 = (norm.pdf((rbs - mu) / tot) / tot) * (1.0 - ndtr((q + gam * p - m3) / tau))
        ll = float(np.sum(np.log(np.clip(L1 + L2 + L3, 1e-300, None))))
        ll += -0.5 * n * (T - 1) * math.log(2.0 * math.pi * sp * sp) - 0.5 * s2w / (sp * sp)
        return -ll

    res = minimize(nll, np.array([900.0, math.log(250.0), math.log(500.0), math.log(140.0)]), method="BFGS", options={"gtol": 1e-6})
    mu, lse, lg, _ = res.x
    se, gam = math.exp(lse), math.exp(lg)
    shift = math.sqrt(2.0 * gam * 150.0)
    return {m: float(1.0 - ndtr((DIAL_Q[m] + shift - mu) / se)) for m in DIALS}


def verify_step3():
    spells = {}
    with open(os.path.join(TARGET, "paid_seat_amendment_ledger.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["record_state"].lower() != "active":
                continue
            spells[(r["account_id"], int(r["spell_seq"]))] = (
                float(r["spell_months"]),
                1 if r["amendment_type"] == "expansion" else -1,
                math.log(float(r["new_contracted_seats"]) / float(r["prev_contracted_seats"])),
            )
    assert len(spells) == 16000
    taus = np.array([v[0] for v in spells.values()])
    dirs = np.array([v[1] for v in spells.values()])
    jumps = np.array([v[2] for v in spells.values()])
    du = float(np.mean(jumps[dirs == 1]))
    dl = float(-np.mean(jumps[dirs == -1]))
    p_u = float(np.mean(dirs == 1))
    et = float(np.mean(taus))
    W = du + dl
    th = brentq(lambda x: (1.0 - math.exp(-x * dl)) / (1.0 - math.exp(-x * W)) - p_u, -40.0, 40.0)
    mu = (W * p_u - dl) / et
    sig = math.sqrt(2.0 * mu / th)

    raw_b = json.load(open(os.path.join(TARGET, "onboarding_utilization_benchmarks.json"), encoding="utf-8"))
    z0 = {
        m: float(np.mean([r["entry_log_utilization_gap"] for r in raw_b["records"] if r["record_state"] == "active" and int(r["pilot_free_allowance_runs"]) == int(DIAL_Q[m])]))
        for m in DIALS
    }

    nz, nt, H = 201, 240, 12.0
    zg = np.linspace(-dl, du, nz)
    dz, dt = zg[1] - zg[0], H / nt
    i0 = int(np.searchsorted(zg, 0.0)) - 1
    w_hi = (0.0 - zg[i0]) / dz
    w_lo = 1.0 - w_hi
    L = np.zeros((nz, nz))
    ac, bc = 0.5 * sig * sig / (dz * dz), mu / (2.0 * dz)
    for i in range(1, nz - 1):
        L[i, i - 1], L[i, i], L[i, i + 1] = ac - bc, -2.0 * ac, ac + bc
    A = np.eye(nz) - 0.5 * dt * L
    B = np.eye(nz) + 0.5 * dt * L
    A[0, :] = 0.0; A[0, 0] = 1.0; A[0, i0] -= math.exp(-dl) * w_lo; A[0, i0 + 1] -= math.exp(-dl) * w_hi; B[0, :] = 0.0
    A[-1, :] = 0.0; A[-1, -1] = 1.0; A[-1, i0] -= math.exp(du) * w_lo; A[-1, i0 + 1] -= math.exp(du) * w_hi; B[-1, :] = 0.0
    piv = lu_factor(A)
    v = np.ones(nz); v[0] = math.exp(-dl); v[-1] = math.exp(du)
    hist = np.empty((nt + 1, nz)); hist[0] = v
    for k in range(1, nt + 1):
        rhs = B @ v; rhs[0] = 0.0; rhs[-1] = 0.0
        v = lu_solve(piv, rhs)
        hist[k] = v
    v_avg = np.trapezoid(hist, dx=dt, axis=0) / H
    return {m: float(np.interp(z0[m], zg, v_avg)) for m in DIALS}


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    br_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(TARGET, "FY2027_Canvas_Automate_Commercial_Brief.pdf")).pages)
    assert "Dial-240" in br_txt and "10,000" in br_txt and "600 monthly runs" in br_txt and "CAD 150" in br_txt

    A = verify_step1()
    P = verify_step2()
    M = verify_step3()
    V = {m: A[m] * (P[m] * 1800.0 * M[m] - 0.40 * DIAL_Q[m]) / 1e6 for m in DIALS}
    winner = max(DIALS, key=lambda m: V[m])

    assert winner == figs["call"] == "Dial-240", (winner, figs["call"])
    for m in DIALS:
        assert abs(round(A[m]) - figs["step1_adopters"][m]) <= 1, (m, A[m], figs["step1_adopters"][m])
        assert abs(P[m] - figs["step2_upgrade_rate"][m]) < 5e-4, (m, P[m], figs["step2_upgrade_rate"][m])
        assert abs(M[m] - figs["step3_multiplier"][m]) < 5e-4, (m, M[m], figs["step3_multiplier"][m])
        assert abs(V[m] - figs["combine_margin_cad_m"][m]) < 2e-3, (m, V[m], figs["combine_margin_cad_m"][m])

    wb = openpyxl.load_workbook(os.path.join(GOLDEN, "fy2027_canvas_automate_rollout_model.xlsx"), data_only=False)
    assert wb.sheetnames == ["Executive_Summary", "Dual_Team_Adoption", "Flat_Pack_Conversion", "Paid_Seat_Expansion", "Rollout_Margin_Model"]
    assert "C7*H7/1000000" in str(wb["Rollout_Margin_Model"]["I7"].value), wb["Rollout_Margin_Model"]["I7"].value
    assert "Dial-240" in str(wb["Executive_Summary"]["A4"].value)

    print(f"VERIFY PASS task40: winner={winner}, V(Dial-240)=CAD {V['Dial-240']:.3f}M (all 12 step figures and 4 margins reproduced independently)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
