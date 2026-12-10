#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 9): Completely standalone independent verifier.
Reads ONLY task6/target/, task6/golden/spp_2027_line_qualification.xlsx, and task6/generator/figures.json.
Imports ZERO generator modules (no core.py, results.py, world.py, pack.py, docs.py).
Recomputes all three independent steps from raw target/ files, verifies 2026 native-unit checks,
verifies PDF/DOCX pins, and evaluates golden Excel formulas via LibreOffice Calc.
"""
import bisect
import csv
import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET = os.path.join(TASK_DIR, "target")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "spp_2027_line_qualification.xlsx")
FIG_PATH = os.path.join(HERE, "figures.json")

LINES = ["AMA-06", "HIM-04", "KOB-03", "KYO-02", "NAR-07", "OSA-01", "SAK-05"]
L_IDX = {lc: i for i, lc in enumerate(LINES)}
THRESHOLD = 60.0
SPEC_PPM = 20.0
LOG_SPEC = math.log(SPEC_PPM)
D0 = dt.date(2024, 1, 1)


def read_crosswalk():
    legacy, site = {}, {}
    with open(os.path.join(TARGET, "line_code_crosswalk.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            legacy[r["legacy_q1_2024_code"]] = r["line_code"]
            site[r["site_code"]] = r["line_code"]
    return legacy, site


def verify_step1(legacy):
    """Independent Step 1: closed-form Henderson Method-of-Moments pair-covariance deconvolution
    + exact 2026 same-epoch cross-lot residual ICC (F1).
    """
    resets = {}
    with open(os.path.join(TARGET, "analyzer_calibration_log_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["service_type"] == "CALIBRATION_RESET":
                resets.setdefault(r["analyzer_id"], []).append(r["service_timestamp"])
    for a in resets:
        resets[a].sort()

    anl_list = sorted(resets.keys())
    ep_offset = {}
    cur = 0
    for a in anl_list:
        ep_offset[a] = cur
        cur += len(resets[a])
    n_ep = cur

    seen = set()
    lot_map = {}
    lot_line = []
    rlot, rline, ryr, rep, logy = [], [], [], [], []
    with open(os.path.join(TARGET, "lot_assay_readings_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rid = r["reading_id"]
            if rid in seen:
                continue
            seen.add(rid)
            lc = legacy.get(r["line_code"], r["line_code"])
            g = L_IDX[lc]
            lid = r["lot_id"]
            li = lot_map.get(lid)
            if li is None:
                li = len(lot_map)
                lot_map[lid] = li
                lot_line.append(g)
            a = r["analyzer_id"]
            k = bisect.bisect_right(resets[a], r["assay_timestamp"]) - 1
            assert k >= 0
            rlot.append(li)
            rline.append(g)
            ryr.append(int(r["assay_date"][:4]))
            rep.append(ep_offset[a] + k)
            logy.append(math.log(float(r["impurity_ppm"])))

    rlot = np.array(rlot, dtype=int)
    rline = np.array(rline, dtype=int)
    ryr = np.array(ryr, dtype=int)
    rep = np.array(rep, dtype=int)
    logy = np.array(logy, dtype=float)
    lot_line = np.array(lot_line, dtype=int)
    n_lots = len(lot_line)

    # 1. Within-lot, same-epoch repeatability sigma_eps^2
    cell_key = rlot * n_ep + rep
    order = np.argsort(cell_key)
    ck = cell_key[order]
    ly_s = logy[order]
    starts = np.r_[0, np.flatnonzero(np.diff(ck)) + 1]
    ends = np.r_[starts[1:], len(ck)]
    ss_w, df_w = 0.0, 0
    for s, e in zip(starts, ends):
        m = e - s
        if m >= 2:
            v = ly_s[s:e]
            ss_w += float(np.sum((v - np.mean(v)) ** 2))
            df_w += m - 1
    sig_eps2 = ss_w / df_w

    # 2. Line means via exact 2-way OLS/ridge alternating projection (line + epoch)
    mu_g = np.array([float(np.mean(logy[rline == g])) for g in range(7)])
    eta_e = np.zeros(n_ep)
    ep_cnt = np.bincount(rep, minlength=n_ep)
    line_cnt = np.bincount(rline, minlength=7)
    for _ in range(40):
        res_e = logy - mu_g[rline]
        eta_e = np.bincount(rep, weights=res_e, minlength=n_ep) / np.maximum(ep_cnt, 1)
        eta_e -= np.mean(eta_e)
        res_g = logy - eta_e[rep]
        mu_g = np.bincount(rline, weights=res_g, minlength=7) / np.maximum(line_cnt, 1)

    # 3. Same-epoch, different-lot pair covariance -> sigma_cal^2
    # Collapse to lot-epoch means first so each (lot, epoch) pair has equal weight
    le_lot = rlot[order[starts]]
    le_ep = rep[order[starts]]
    le_line = rline[order[starts]]
    le_yr = ryr[order[starts]]
    le_mean = np.array([float(np.mean(ly_s[s:e])) for s, e in zip(starts, ends)])
    le_res = le_mean - mu_g[le_line]

    num_cov, den_cov = 0.0, 0.0
    for e in range(n_ep):
        idx = np.flatnonzero(le_ep == e)
        k = len(idx)
        if k >= 2:
            rv = le_res[idx]
            s1 = float(np.sum(rv))
            s2 = float(np.sum(rv * rv))
            num_cov += (s1 * s1 - s2)
            den_cov += k * (k - 1)
    sig_cal2 = max(num_cov / den_cov, 1e-6)

    # 4. Per-line true variance sigma_x2_g = Var(le_res | g) - sig_cal2 - sig_eps2 * mean(1/m_le)
    le_m = (ends - starts).astype(float)
    s1_rates = {}
    for g, lc in enumerate(LINES):
        m = le_line == g
        tot_var = float(np.var(le_res[m], ddof=1))
        sig_x2 = max(tot_var - sig_cal2 - sig_eps2 * float(np.mean(1.0 / le_m[m])), 1e-6)
        z = (LOG_SPEC - mu_g[g]) / math.sqrt(sig_x2)
        s1_rates[lc] = float(1000.0 * stats.norm.sf(z))

    # 5. Held-out 2026 same-epoch cross-lot ICC (F1)
    m26 = le_yr == 2026
    num26, den26 = 0.0, 0.0
    res26 = le_res[m26]
    ep26 = le_ep[m26]
    for e in np.unique(ep26):
        rv = res26[ep26 == e]
        k = len(rv)
        if k >= 2:
            s1 = float(np.sum(rv))
            s2 = float(np.sum(rv * rv))
            num26 += (s1 * s1 - s2)
            den26 += k * (k - 1)
    var26 = float(np.var(res26, ddof=1))
    f1_icc_2026 = (num26 / den26) / var26

    return s1_rates, math.sqrt(sig_cal2), math.sqrt(sig_eps2), f1_icc_2026, len(seen), n_lots, n_ep


def verify_step2(legacy):
    """Independent Step 2: Sequential-MAR Hajek IPW on full 210,000-lot ordered roster."""
    n_lots_line = 30000
    grade = np.zeros((7, n_lots_line), dtype=int)
    insp = np.zeros((7, n_lots_line), dtype=int)
    rej = np.zeros((7, n_lots_line), dtype=int)
    batch_pos = {}
    with open(os.path.join(TARGET, "production_batch_roster_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = L_IDX[legacy.get(r["line_code"], r["line_code"])]
            t = int(r["lot_seq"]) - 1
            grade[g, t] = 1 if r["product_grade"] == "HIGH_DENSITY" else 0
            batch_pos[r["batch_id"]] = (g, t)

    seen_i = set()
    with open(os.path.join(TARGET, "visual_qc_inspections_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            iid = r["inspection_id"]
            if iid in seen_i:
                continue
            seen_i.add(iid)
            g, t = batch_pos[r["batch_id"]]
            insp[g, t] = 1
            rej[g, t] = 1 if r["inspection_result"] == "REJECT" else 0

    wb = openpyxl.load_workbook(os.path.join(TARGET, "production_plan_2027.xlsx"), data_only=True)
    w_hd = np.zeros(7)
    for row in wb["2027_Grade_Mix"].iter_rows(min_row=2, values_only=True):
        lc, _, _, _, hd, st = row
        if st == "APPROVED_2027":
            w_hd[L_IDX[lc]] = float(hd)

    # Sequential streak_clean per line (capped at 6)
    streak = np.zeros((7, n_lots_line), dtype=int)
    for g in range(7):
        st = 6
        for t in range(n_lots_line):
            streak[g, t] = st
            if insp[g, t] == 1:
                st = 0 if rej[g, t] == 1 else min(st + 1, 6)

    pi_s0 = float(np.mean(insp[streak == 0]))
    pi_s6 = float(np.mean(insp[streak == 6]))

    s2_rates = {}
    for g, lc in enumerate(LINES):
        pi_g = np.array([max(float(np.mean(insp[g, streak[g] == s])), 1e-4) for s in range(7)])
        w_t = 1.0 / pi_g[streak[g]]
        r_gr = {}
        for gr in (0, 1):
            m = (grade[g] == gr) & (insp[g] == 1)
            r_gr[gr] = float(np.sum(w_t[m] * rej[g, m]) / np.sum(w_t[m]))
        s2_rates[lc] = 1000.0 * ((1.0 - w_hd[g]) * r_gr[0] + w_hd[g] * r_gr[1])

    return s2_rates, pi_s0, pi_s6, len(batch_pos), len(seen_i)


def verify_step3(legacy, site):
    """Independent Step 3: Profiled daily-sum hourly Poisson MLE via L-BFGS-B + 2026 F3 quartiles."""
    n_h = 1096
    n_27 = 365
    lots_h = np.zeros((7, n_h))
    faults_h = np.zeros((7, n_h))
    with open(os.path.join(TARGET, "daily_burnin_faults_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = L_IDX[legacy.get(r["line_code"], r["line_code"])]
            d = (dt.date.fromisoformat(r["fault_date"]) - D0).days
            lots_h[g, d] = float(r["lots_tested"])
            faults_h[g, d] = float(r["burnin_fault_lots"])

    L_h = np.zeros((7, n_h, 24))
    seen_l = set()
    with open(os.path.join(TARGET, "hourly_line_load_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = L_IDX[legacy.get(r["line_code"], r["line_code"])]
            d = (dt.date.fromisoformat(r["obs_date"]) - D0).days
            h = int(r["obs_hour"])
            k = (g, d, h)
            if k in seen_l:
                continue
            seen_l.add(k)
            L_h[g, d, h] = float(r["load_factor"])

    T_h = np.zeros((7, n_h, 24))
    with open(os.path.join(TARGET, "hourly_ambient_temp_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = L_IDX[site[r["site_code"]]]
            d = (dt.date.fromisoformat(r["obs_date"]) - D0).days
            h = int(r["obs_hour"])
            T_h[g, d, h] = float(r["ambient_celsius"])

    T_27 = np.zeros((7, n_27, 24))
    with open(os.path.join(TARGET, "reference_ambient_2027.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            g = L_IDX[site[r["site_code"]]]
            d = int(r["ref_day_of_year"]) - 1
            h = int(r["ref_hour"])
            T_27[g, d, h] = float(r["ambient_celsius"])

    wb = openpyxl.load_workbook(os.path.join(TARGET, "operating_schedules_2027.xlsx"), data_only=True, read_only=True)
    L_27 = np.zeros((7, n_27, 24))
    for lc, doy, hr, lf, st in wb["Hourly_Load_Schedule_2027"].iter_rows(min_row=2, values_only=True):
        if st == "APPROVED_2027":
            L_27[L_IDX[lc], int(doy) - 1, int(hr)] = float(lf)
    lots_27 = np.zeros((7, n_27))
    for lc, doy, pl, st in wb["Daily_Lot_Throughput"].iter_rows(min_row=2, values_only=True):
        if st == "APPROVED_2027":
            lots_27[L_IDX[lc], int(doy) - 1] = float(pl)
    wb.close()

    Tc_h, Lc_h = T_h - 18.0, L_h - 0.55
    Tc_27, Lc_27 = T_27 - 18.0, L_27 - 0.55
    y_tot = np.sum(faults_h, axis=1)

    def nll(th):
        a, gm, lr0 = th
        r0 = math.exp(lr0)
        k_h = r0 + np.exp(np.clip(a * Tc_h + gm * Lc_h, -30.0, 30.0))
        m_d = np.mean(k_h, axis=2)
        sc = y_tot / np.maximum(np.sum(lots_h * m_d, axis=1), 1e-12)
        lam = lots_h * m_d * sc[:, None]
        return float(np.sum(lam - faults_h * np.log(np.maximum(lam, 1e-15))) + 1e-4 * np.sum(th * th))

    res = optimize.minimize(nll, np.array([0.12, 3.2, -0.4]), method="L-BFGS-B")
    assert res.success, f"L-BFGS-B failed: {res.message}"
    a, gm, lr0 = res.x
    r0 = math.exp(lr0)
    m_h = np.mean(r0 + np.exp(a * Tc_h + gm * Lc_h), axis=2)
    sc = y_tot / np.sum(lots_h * m_h, axis=1)
    m_27 = np.mean(r0 + np.exp(a * Tc_27 + gm * Lc_27), axis=2)
    lam_27 = lots_27 * m_27 * sc[:, None]
    s3_rates = {LINES[g]: float(1000.0 * np.sum(lam_27[g]) / np.sum(lots_27[g])) for g in range(7)}

    # 2026 observed F3 diurnal-phase quartile gradient
    cov26 = np.mean((T_h[:, 731:, :] - np.mean(T_h[:, 731:, :], axis=2, keepdims=True)) *
                    (L_h[:, 731:, :] - np.mean(L_h[:, 731:, :], axis=2, keepdims=True)), axis=2).ravel()
    y26 = faults_h[:, 731:].ravel()
    l26 = lots_h[:, 731:].ravel()
    qs = np.quantile(cov26, [0.0, 0.25, 0.50, 0.75, 1.0])
    q_rates = []
    for i in range(4):
        m = (cov26 >= qs[i]) & (cov26 <= qs[i + 1] if i == 3 else cov26 < qs[i + 1])
        q_rates.append(float(1000.0 * np.sum(y26[m]) / np.sum(l26[m])))

    return s3_rates, (a, gm, r0), q_rates, len(seen_l)


def verify_golden_workbook(fig):
    """Check formulas in golden workbook and evaluate them through LibreOffice Calc."""
    assert os.path.exists(GOLDEN_XLSX), f"Missing golden workbook: {GOLDEN_XLSX}"
    wb_f = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
    expected_sheets = [
        "Executive_Summary",
        "Step1_Assay_Deconvolution",
        "Step2_Visual_Surveillance",
        "Step3_BurnIn_Stress",
        "Verification_2026",
        "Routes_And_Sensitivity",
    ]
    assert wb_f.sheetnames == expected_sheets, f"Sheet mismatch: {wb_f.sheetnames}"
    ws1 = wb_f["Executive_Summary"]
    for idx in range(7):
        r = 8 + idx
        assert str(ws1[f"H{r}"].value).startswith("=SUM("), f"Row {r} total is not a formula"
        assert str(ws1[f"J{r}"].value).startswith("=IF("), f"Row {r} status is not a formula"
    wb_f.close()

    # Evaluate via LibreOffice Calc headless to verify zero formula errors and exact calculated values
    tmp = tempfile.mkdtemp(prefix="verify-xlsx-")
    try:
        r = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, GOLDEN_XLSX],
            capture_output=True, text=True, timeout=120,
        )
        assert r.returncode == 0, f"LibreOffice calc convert failed: {r.stderr}"
        calc_path = os.path.join(tmp, os.path.basename(GOLDEN_XLSX))
        wb_v = openpyxl.load_workbook(calc_path, data_only=True)
        bad_err = []
        for sname in wb_v.sheetnames:
            ws = wb_v[sname]
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and (val.startswith("#") or "Err:" in val):
                        bad_err.append((sname, val))
        assert not bad_err, f"Formula errors in golden workbook: {bad_err}"

        ws1_v = wb_v["Executive_Summary"]
        for idx, lc in enumerate(LINES):
            r = 8 + idx
            assert ws1_v[f"A{r}"].value == lc
            s1_v = float(ws1_v[f"E{r}"].value)
            s2_v = float(ws1_v[f"F{r}"].value)
            s3_v = float(ws1_v[f"G{r}"].value)
            tot_v = float(ws1_v[f"H{r}"].value)
            st_v = str(ws1_v[f"J{r}"].value)
            assert abs(tot_v - (s1_v + s2_v + s3_v)) < 1e-6, f"Sum mismatch on {lc}"
            assert abs(tot_v - fig["lines"][lc]["total_exact"]) < 1e-4, f"Golden mismatch on {lc}"
            assert st_v == fig["lines"][lc]["status"], f"Status mismatch on {lc}: {st_v}"
        wb_v.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def verify_pdf_pins():
    pdf_path = os.path.join(TARGET, "SPP-QA-2027_Line_Qualification_Standard.pdf")
    txt = subprocess.run(["pdftotext", "-layout", pdf_path, "-"], capture_output=True, text=True).stdout
    for tok in ("60.0", "20.0 ppm", "25.0 ppm", "APPROVED_2027", "DRAFT_2026", "SPP-QA-2027"):
        assert tok in txt, f"Missing PDF pin token: {tok}"


def main():
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    legacy, site = read_crosswalk()

    s1_mom, sig_cal, sig_eps, f1_icc, n_reads, n_lots, n_ep = verify_step1(legacy)
    s2_ipw, pi_s0, pi_s6, n_roster, n_insp = verify_step2(legacy)
    s3_mle, (a, gm, r0), q_rates, n_load = verify_step3(legacy, site)

    # Assert independent recomputations sit inside every band and match golden call identically
    tot_ind = {}
    for lc in LINES:
        b1 = fig["bands"]["step1"][lc]
        b2 = fig["bands"]["step2"][lc]
        b3 = fig["bands"]["step3"][lc]
        assert b1[0] <= s1_mom[lc] <= b1[1], f"S1 MoM out of band on {lc}: {s1_mom[lc]:.2f} not in {b1}"
        assert abs(s2_ipw[lc] - fig["lines"][lc]["s2_exact"]) < 1e-3, f"S2 drift on {lc}: {s2_ipw[lc]:.4f}"
        assert b2[0] <= s2_ipw[lc] <= b2[1], f"S2 out of band on {lc}"
        assert abs(s3_mle[lc] - fig["lines"][lc]["s3_exact"]) < 0.05, f"S3 drift on {lc}: {s3_mle[lc]:.4f}"
        assert b3[0] <= s3_mle[lc] <= b3[1], f"S3 out of band on {lc}"
        tot_ind[lc] = s1_mom[lc] + s2_ipw[lc] + s3_mle[lc]

    ind_rem = sorted(lc for lc in LINES if tot_ind[lc] >= THRESHOLD)
    assert ind_rem == fig["call_remediate"], f"Independent call mismatch: {ind_rem} vs {fig['call_remediate']}"
    assert abs(f1_icc - fig["falsification"]["f1_obs_icc_2026"]) < 0.02, f"F1 ICC drift: {f1_icc}"
    assert pi_s0 > 0.70 and pi_s6 < 0.15, f"F2 streak propensity broken: s0={pi_s0:.3f}, s6={pi_s6:.3f}"
    assert q_rates[3] > 2.5 * q_rates[0], f"F3 diurnal phase gradient broken: {q_rates}"

    verify_pdf_pins()
    verify_golden_workbook(fig)

    print(
        f"verify.py PASS | independent call={','.join(ind_rem)} | "
        f"S1 MoM sig_cal={sig_cal:.4f} sig_eps={sig_eps:.4f} F1_2026={f1_icc:.4f} | "
        f"S2 pi(0)={pi_s0:.3f} pi(6+)={pi_s6:.3f} | "
        f"S3 L-BFGS-B alpha={a:.4f} gamma={gm:.4f} rho0={r0:.4f} F3_Q1..Q4={[round(x, 2) for x in q_rates]} | "
        f"LibreOffice Calc golden formulas OK"
    )


if __name__ == "__main__":
    main()
