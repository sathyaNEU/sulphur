#!/usr/bin/env python3
"""100% independent, zero-generator-import verifier for ag_task12 (v8).

Reads ONLY ag_task12/target.zip, ag_task12/golden.zip, ag_task12/submission.md, and ag_task12/prompt.txt.
NEVER imports core.py, world.py, pack.py, analysis.py, goldens.py, writeup.py, or figures.json!
Recomputes every graded figure, shortcut, and archive falsification check (F1-F3) on its own clean-room
code path, verifies PDF pinned sentences through both pypdf and pdftotext, verifies golden.zip workbook
via LibreOffice Calc, and confirms submission.md reports the identical figures and call.
"""
import csv
import io
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
import pypdf
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUB_MD = os.path.join(TASK_DIR, "submission.md")
PROMPT_TXT = os.path.join(TASK_DIR, "prompt.txt")

PORTFOLIOS = ("CORE_DISC", "FOOD_DIST", "CHEM_PROC", "MED_EQUIP", "TRANS_FRT", "INDL_CONF")
FIXED_AMORT = {
    "CORE_DISC": 3.40,
    "FOOD_DIST": 3.50,
    "CHEM_PROC": 3.70,
    "MED_EQUIP": 3.60,
    "TRANS_FRT": 3.50,
    "INDL_CONF": 3.80,
}
HURDLE = 5.00


def _num(val):
    s = str(val).strip()
    s = re.sub(r"^(?:CAD|\$)\s*", "", s, flags=re.I)
    s = re.sub(r"\s*bps$", "", s, flags=re.I)
    return float(s.replace(",", "").strip())


def _read_zip_csv(zf, name, pk_col=None, status_col=None, valid=None):
    raw = zf.read(name).decode("utf-8")
    rd = csv.DictReader(io.StringIO(raw))
    rows = []
    seen = set()
    for r in rd:
        if pk_col is not None:
            pk = r[pk_col].strip()
            if pk in seen:
                continue
            seen.add(pk)
        if status_col is not None and valid is not None:
            if r[status_col].strip() not in valid:
                continue
        rows.append(r)
    return rows


def _e_min_gamma(mu, sd, D):
    k = (mu / sd) ** 2
    th = (sd ** 2) / mu
    return float(mu * stats.gamma.cdf(D, a=k + 1.0, scale=th) + D * stats.gamma.sf(D, a=k, scale=th))


def verify_step1(zf):
    ledger = _read_zip_csv(zf, "factoring_fee_ledger.csv", "entry_id", "entry_status", {"POSTED"})
    wires = _read_zip_csv(zf, "bank_lockbox_clearings.csv", "wire_id", "wire_status", {"CLEARED"})
    reserves = _read_zip_csv(zf, "seller_reserve_settlements.csv", "statement_id", "statement_status", {"SETTLED"})
    plan_rows = _read_zip_csv(zf, "fy28_portfolio_turnover_plan.csv")
    plan = {r["portfolio_code"].strip(): (float(r["fy28_planned_turnover_cad_m"]), float(r["contracted_gross_fee_rate"])) for r in plan_rows}

    desks = sorted({r["lockbox_desk_id"].strip() for r in ledger})
    months = sorted({r["billing_month"].strip() for r in ledger})
    assert len(desks) == 12 and len(months) == 72, (len(desks), len(months))
    d_idx = {d: i for i, d in enumerate(desks)}
    m_idx = {m: i for i, m in enumerate(months)}
    p_idx = {p: i for i, p in enumerate(PORTFOLIOS)}

    V = np.zeros((12, 72, 6))
    p_vol = np.zeros(6)
    p_log = np.zeros(6)
    seller_desk = {}
    for r in ledger:
        s = r["seller_id"].strip()
        d = d_idx[r["lockbox_desk_id"].strip()]
        t = m_idx[r["billing_month"].strip()]
        p = p_idx[r["portfolio_code"].strip()]
        seller_desk[s] = d
        v = _num(r["gross_invoice_volume_cad_k"]) / 1000.0
        lg = (_num(r["logged_credit_dispute_cad_k"]) + _num(r["posted_credit_memo_cad_k"])) / 1000.0
        V[d, t, p] += v
        p_vol[p] += v
        p_log[p] += lg

    reb = np.zeros((12, 72))
    for r in reserves:
        d = seller_desk[r["seller_id"].strip()]
        t = m_idx[r["settlement_month"].strip()]
        reb[d, t] += _num(r["commercial_rebate_chargeback_cad_k"]) / 1000.0

    raw_gap = np.zeros((12, 72))
    w_gross = np.zeros((12, 72))
    for r in wires:
        d = d_idx[r["lockbox_desk_id"].strip()]
        t = m_idx[r["clearing_month"].strip()]
        g = _num(r["batch_gross_face_cad_k"]) / 1000.0
        c = _num(r["wire_cash_received_cad_k"]) / 1000.0
        ld = _num(r["logged_dispute_deduction_cad_k"]) / 1000.0
        pm = _num(r["posted_memo_deduction_cad_k"]) / 1000.0
        w_gross[d, t] += g
        raw_gap[d, t] += (g - c - ld - pm)

    V_tot = np.sum(V, axis=2)
    assert float(np.max(np.abs(w_gross - V_tot))) < 1e-4, "Wire gross face does not tie out to ERP ledger!"

    net_u = raw_gap - reb
    X_sh = V.reshape(-1, 6) / V_tot.reshape(-1, 1)
    y_rt = net_u.reshape(-1) / V_tot.reshape(-1)
    delta_hat = np.linalg.lstsq(X_sh, y_rt, rcond=None)[0]
    logged_rt = p_log / p_vol

    s1_golden = {}
    s1_erp = {}
    for i, p in enumerate(PORTFOLIOS):
        turn, fee_rt = plan[p]
        s1_golden[p] = float(turn * (fee_rt - logged_rt[i] - delta_hat[i]))
        s1_erp[p] = float(turn * (fee_rt - logged_rt[i]))

    # Independent F1 held-out check (months 54..71)
    X_tr = (V[:, :54, :] / V_tot[:, :54, None]).reshape(-1, 6)
    y_tr = (net_u[:, :54] / V_tot[:, :54]).reshape(-1)
    b_tr = np.linalg.lstsq(X_tr, y_tr, rcond=None)[0]
    X_ho = (V[:, 54:, :] / V_tot[:, 54:, None]).reshape(-1, 6)
    y_ho = (net_u[:, 54:] / V_tot[:, 54:]).reshape(-1) * 100.0
    f1_g = float(np.mean(np.abs((X_ho @ b_tr) * 100.0 - y_ho)))
    f1_erp = float(np.mean(np.abs(y_ho)))
    assert f1_erp > 8.0 * f1_g, (f1_g, f1_erp)
    return s1_golden, s1_erp, f1_g


def verify_step2(zf):
    fund = _read_zip_csv(zf, "portfolio_funding_carry_monthly.csv", "record_id", "record_status", {"FINAL"})
    mon = _read_zip_csv(zf, "canadian_anchor_buyer_credit_monitor.csv", "monitor_id", "series_status", {"REALIZED", "SCHEDULED_REFI_WALL"})
    sched_rows = _read_zip_csv(zf, "fy28_buyout_funding_schedules.csv")
    sched = {r["portfolio_code"].strip(): (float(r["fy28_funded_ead_cad_m"]), float(r["fy28_corra_benchmark_pct"])) for r in sched_rows}

    months_all = sorted({r["credit_month"].strip() for r in mon})
    anchors = sorted({r["anchor_buyer_id"].strip() for r in mon})
    assert len(months_all) == 110 and len(anchors) == 18, (len(months_all), len(anchors))
    m_idx = {m: i for i, m in enumerate(months_all)}
    a_idx = {a: i for i, a in enumerate(anchors)}

    S = np.zeros((18, 110))
    for r in mon:
        S[a_idx[r["anchor_buyer_id"].strip()], m_idx[r["credit_month"].strip()]] = float(r["refinancing_stress_idx"])

    sp_sum = {p: np.zeros(96) for p in PORTFOLIOS}
    sp_cnt = {p: np.zeros(96) for p in PORTFOLIOS}
    for r in fund:
        p = r["portfolio_code"].strip()
        t = m_idx[r["funding_month"].strip()]
        sp_sum[p][t] += _num(r["warehouse_spread_bps"])
        sp_cnt[p][t] += 1.0
    Y = {p: sp_sum[p] / sp_cnt[p] for p in PORTFOLIOS}

    t_tr = np.arange(3, 96)
    t_ev = np.arange(98, 110)

    def build_X(t_arr):
        cols = [S[j, t_arr - k] for k in (1, 2, 3) for j in range(18)]
        return np.column_stack(cols)

    X_tr = build_X(t_tr)
    X_ev = build_X(t_ev)

    s2_golden = {}
    s2_hm = {}
    for p in PORTFOLIOS:
        y = Y[p][t_tr]
        yc = y - np.mean(y)
        yn = math.sqrt(float(np.sum(yc * yc)))
        sel = []
        for c in range(X_tr.shape[1]):
            xc = X_tr[:, c] - np.mean(X_tr[:, c])
            r = float(np.sum(xc * yc) / (math.sqrt(float(np.sum(xc * xc))) * yn))
            t_stat = abs(r) * math.sqrt((len(y) - 2) / max(1.0 - r * r, 1e-12))
            if t_stat >= 4.2:
                sel.append((t_stat, c))
        sel.sort(reverse=True)
        cols = [c for _, c in sel]
        Xd = np.column_stack([np.ones(len(y)), X_tr[:, cols]])
        b = np.linalg.lstsq(Xd, y, rcond=None)[0]
        pred_sp = float(np.mean(b[0] + X_ev[:, cols] @ b[1:]))
        ead, corra = sched[p]
        s2_golden[p] = float(ead * (corra + pred_sp / 100.0) / 100.0)
        s2_hm[p] = float(ead * (corra + float(np.mean(y)) / 100.0) / 100.0)

    # Independent F2 held-out check (months 72..95)
    t_f2_tr = np.arange(3, 72)
    t_f2_ho = np.arange(72, 96)
    Xf_tr, Xf_ho = build_X(t_f2_tr), build_X(t_f2_ho)
    errs_g, errs_hm = [], []
    for p in PORTFOLIOS:
        y = Y[p][t_f2_tr]
        yc = y - np.mean(y)
        yn = math.sqrt(float(np.sum(yc * yc)))
        sel = []
        for c in range(Xf_tr.shape[1]):
            xc = Xf_tr[:, c] - np.mean(Xf_tr[:, c])
            r = float(np.sum(xc * yc) / (math.sqrt(float(np.sum(xc * xc))) * yn))
            t_stat = abs(r) * math.sqrt((len(y) - 2) / max(1.0 - r * r, 1e-12))
            if t_stat >= 4.2:
                sel.append((t_stat, c))
        cols = [c for _, c in sorted(sel, reverse=True)]
        Xd = np.column_stack([np.ones(len(y)), Xf_tr[:, cols]])
        b = np.linalg.lstsq(Xd, y, rcond=None)[0]
        pred = b[0] + Xf_ho[:, cols] @ b[1:]
        errs_g.append(np.abs(pred - Y[p][t_f2_ho]) / 100.0)
        errs_hm.append(np.abs(float(np.mean(y)) - Y[p][t_f2_ho]) / 100.0)
    f2_g = float(np.mean(np.concatenate(errs_g)))
    f2_hm = float(np.mean(np.concatenate(errs_hm)))
    assert f2_hm > 9.0 * f2_g, (f2_g, f2_hm)
    return s2_golden, s2_hm, f2_g


def verify_step3(zf):
    ob = _read_zip_csv(zf, "obligor_loss_records.csv", "obligor_qtr_id", "record_status", {"SETTLED"})
    tr_rows = _read_zip_csv(zf, "fy28_tranche_treaty_terms.csv")
    treaty = {
        r["portfolio_code"].strip(): (
            float(r["annual_insured_exposure_cad_m"]),
            int(r["quarterly_tranche_obligors"]),
            float(r["stop_loss_deductible_rate"]),
        )
        for r in tr_rows
    }

    by_p = {p: {} for p in PORTFOLIOS}
    for r in ob:
        by_p[r["portfolio_code"].strip()].setdefault(r["pool_id"].strip(), []).append(float(r["realized_loss_rate"]))

    s3_golden = {}
    s3_clt = {}
    f3_g_list = []
    f3_clt_list = []
    for p in PORTFOLIOS:
        pools = list(by_p[p].values())
        assert len(pools) == 2400, (p, len(pools))
        obs = np.concatenate([np.array(v, dtype=float) for v in pools])
        sizes = np.array([len(v) for v in pools], dtype=int)
        pq_means = np.array([float(np.mean(v)) for v in pools], dtype=float)
        pq_idx = np.repeat(np.arange(len(pools)), sizes)
        N, G = len(obs), len(sizes)
        grand = float(np.mean(obs))
        msw = float(np.sum((obs - pq_means[pq_idx]) ** 2) / (N - G))
        msb = float(np.sum(sizes * (pq_means - grand) ** 2) / (G - 1))
        n0 = float((N - np.sum(sizes ** 2) / N) / (G - 1))
        tau2 = max(1e-10, (msb - msw) / n0)

        E, m_t, D = treaty[p]
        sd_m = math.sqrt(tau2 + msw / m_t)
        s3_golden[p] = E * _e_min_gamma(grand, sd_m, D)
        sd_clt = math.sqrt(float(np.var(obs, ddof=1)) / m_t)
        s3_clt[p] = E * _e_min_gamma(grand, sd_clt, D)

        # Held-out v=8 SD prediction trained strictly on v <= 6
        sub_pools = [v for v in pools if len(v) <= 6]
        obs_s = np.concatenate([np.array(v, dtype=float) for v in sub_pools])
        sz_s = np.array([len(v) for v in sub_pools], dtype=int)
        mn_s = np.array([float(np.mean(v)) for v in sub_pools], dtype=float)
        pq_s = np.repeat(np.arange(len(sub_pools)), sz_s)
        Ns, Gs = len(obs_s), len(sz_s)
        gr_s = float(np.mean(obs_s))
        msw_s = float(np.sum((obs_s - mn_s[pq_s]) ** 2) / (Ns - Gs))
        msb_s = float(np.sum(sz_s * (mn_s - gr_s) ** 2) / (Gs - 1))
        n0_s = float((Ns - np.sum(sz_s ** 2) / Ns) / (Gs - 1))
        t2_s = max(1e-10, (msb_s - msw_s) / n0_s)
        obs_sd8 = float(np.std(pq_means[sizes == 8], ddof=1))
        f3_g_list.append(abs(math.sqrt(t2_s + msw_s / 8.0) - obs_sd8))
        f3_clt_list.append(abs(math.sqrt(float(np.var(obs_s, ddof=1)) / 8.0) - obs_sd8))

    f3_g = float(np.mean(f3_g_list))
    f3_clt = float(np.mean(f3_clt_list))
    assert f3_clt > 2.5 * f3_g, (f3_g, f3_clt)
    return s3_golden, s3_clt, f3_g


def verify_pdf_dual_reader(zf):
    raw_pdf = zf.read("Laurentian_FY28_Buyout_Term_Sheet.pdf")
    # Reader 1: pypdf
    pr = pypdf.PdfReader(io.BytesIO(raw_pdf))
    t_pypdf = "\n".join(p.extract_text() or "" for p in pr.pages)
    # Reader 2: pdftotext
    tmp = tempfile.mkdtemp(prefix="vpdf-")
    try:
        fp = os.path.join(tmp, "ts.pdf")
        open(fp, "wb").write(raw_pdf)
        t_poppler = subprocess.run(["pdftotext", "-layout", fp, "-"], capture_output=True, text=True, check=True).stdout
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    for label, txt in (("pypdf", t_pypdf), ("pdftotext", t_poppler)):
        norm = re.sub(r"\s+", " ", txt)
        for phrase in [
            "1 July 2027 through 30 June 2028",
            "30 April 2027",
            "CAD 5.00M",
            "excluding commercial trade rebates",
            "3.80%",
            "5.90%",
            "out-of-sample prediction error",
        ]:
            assert phrase in norm, f"Term Sheet missing {phrase!r} under {label}"


def verify_golden_zip(s1, s2, s3, nc):
    tmp = tempfile.mkdtemp(prefix="vgold-")
    try:
        with zipfile.ZipFile(GOLDEN_ZIP) as gz:
            names = [i.filename for i in gz.infolist() if not i.is_dir()]
            assert names == ["laurentian_buyout_valuation_fy28.xlsx"], names
            gz.extractall(tmp)
        src = os.path.join(tmp, "laurentian_buyout_valuation_fy28.xlsx")
        out_dir = os.path.join(tmp, "calc_out")
        os.makedirs(out_dir, exist_ok=True)
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", out_dir, src],
            check=True, capture_output=True, timeout=180,
        )
        wb = openpyxl.load_workbook(os.path.join(out_dir, "laurentian_buyout_valuation_fy28.xlsx"), data_only=True)
        ws = wb["Buyout Call"]
        for r in range(6, 12):
            p = ws.cell(row=r, column=1).value
            assert p in PORTFOLIOS, p
            assert abs(float(ws.cell(row=r, column=3).value) - s1[p]) < 0.015, (p, ws.cell(row=r, column=3).value, s1[p])
            assert abs(float(ws.cell(row=r, column=4).value) - s2[p]) < 0.015, (p, ws.cell(row=r, column=4).value, s2[p])
            assert abs(float(ws.cell(row=r, column=5).value) - s3[p]) < 0.015, (p, ws.cell(row=r, column=5).value, s3[p])
            assert abs(float(ws.cell(row=r, column=7).value) - nc[p]) < 0.02, (p, ws.cell(row=r, column=7).value, nc[p])
            want = "Acquire" if p == "CORE_DISC" else "Reject"
            assert ws.cell(row=r, column=9).value == want, (p, ws.cell(row=r, column=9).value, want)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    assert os.path.isfile(TARGET_ZIP), "Missing target.zip"
    assert os.path.isfile(GOLDEN_ZIP), "Missing golden.zip"
    assert os.path.isfile(SUB_MD), "Missing submission.md"
    assert os.path.isfile(PROMPT_TXT), "Missing prompt.txt"

    with zipfile.ZipFile(TARGET_ZIP) as zf:
        verify_pdf_dual_reader(zf)
        s1, s1_erp, f1_g = verify_step1(zf)
        s2, s2_hm, f2_g = verify_step2(zf)
        s3, s3_clt, f3_g = verify_step3(zf)

    nc = {p: s1[p] - s2[p] - s3[p] - FIXED_AMORT[p] for p in PORTFOLIOS}
    nc["PASS"] = HURDLE
    winner = max(nc, key=lambda k: nc[k])
    assert winner == "CORE_DISC", f"Expected CORE_DISC, got {winner}: {nc}"
    assert abs(nc["CORE_DISC"] - 10.132) < 0.02, nc["CORE_DISC"]

    # Confirm 3 distinct single-drop wrong calls independently
    nc_d1 = {p: s1_erp[p] - s2[p] - s3[p] - FIXED_AMORT[p] for p in PORTFOLIOS}
    nc_d1["PASS"] = HURDLE
    nc_d2 = {p: s1[p] - s2_hm[p] - s3[p] - FIXED_AMORT[p] for p in PORTFOLIOS}
    nc_d2["PASS"] = HURDLE
    nc_d3 = {p: s1[p] - s2[p] - s3_clt[p] - FIXED_AMORT[p] for p in PORTFOLIOS}
    nc_d3["PASS"] = HURDLE
    assert max(nc_d1, key=lambda k: nc_d1[k]) == "FOOD_DIST"
    assert max(nc_d2, key=lambda k: nc_d2[k]) == "MED_EQUIP"
    assert max(nc_d3, key=lambda k: nc_d3[k]) == "PASS"

    verify_golden_zip(s1, s2, s3, nc)

    sub = open(SUB_MD, encoding="utf-8").read()
    assert "Acquire Core Invoice Discounting" in sub
    for p in PORTFOLIOS:
        assert f"{s1[p]:.2f}" in sub, f"Step 1 figure {s1[p]:.2f} missing from submission.md"
        assert f"{s2[p]:.2f}" in sub, f"Step 2 figure {s2[p]:.2f} missing from submission.md"
        assert f"{s3[p]:.2f}" in sub, f"Step 3 figure {s3[p]:.2f} missing from submission.md"
        assert f"{abs(nc[p]):.2f}" in sub, f"Net contrib {nc[p]:.2f} missing from submission.md"

    print("INDEPENDENT VERIFY PASS (zero generator imports):")
    print(f"  Winner: {winner} (CORE_DISC = +{nc['CORE_DISC']:.3f}M > CAD {HURDLE:.2f}M hurdle)")
    print(f"  Single-drop flips: Drop S1 -> {max(nc_d1, key=lambda k: nc_d1[k])}, "
          f"Drop S2 -> {max(nc_d2, key=lambda k: nc_d2[k])}, Drop S3 -> {max(nc_d3, key=lambda k: nc_d3[k])}")
    print(f"  Falsification MAEs: F1={f1_g:.4f}, F2={f2_g:.4f}, F3={f3_g:.5f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
