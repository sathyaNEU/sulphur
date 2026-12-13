#!/usr/bin/env python3
"""task6/generator/verify.py (Architecture 18): Independent end-to-end verifier reading ONLY the
shipped files under task6/target/, task6/golden/, and task6/submission.md on a completely standalone
code path sharing nothing with results.py or core.py.
"""
import csv
import datetime as dt
import json
import math
import os
import sqlite3
import subprocess
import tempfile

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import optimize, signal, special, stats

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
QUARTERS = ("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")


def main():
    # 1. Read PDF specification and verify governing constants are on disk
    pdf_path = os.path.join(TARGET_DIR, "SP_Covenant_2027_Specification.pdf")
    pdf_text = "\n".join(p.extract_text() or "" for p in PdfReader(pdf_path).pages)
    for tok in ("SP-COV-2027", "2,500", "EUR 112,000", "280.0", "EUR 2.40 million", "68.0 MPa", "27.0 K", "2026-12-31"):
        assert tok in pdf_text, f"Missing governing token in PDF: {tok}"

    # 2. Read ratified schedule JSON
    sched = json.load(open(os.path.join(TARGET_DIR, "covenant_2027_schedule.json"), encoding="utf-8"))
    pm_days = {row["quarter"]: float(row["T_PM_days"]) for row in sched["quarters"]}
    sw_to_q = {row["season_window"]: row["quarter"] for row in sched["quarters"]}
    scale_eur_m = float(sched["active_skids_total"]) * float(sched["severe_shutdown_cost_eur"]) / 1e6
    ceiling = float(sched["covenant_ceiling_eur_m"])

    # 3. Read SQLite tables
    con = sqlite3.connect(os.path.join(TARGET_DIR, "metrology_and_skid_register.sqlite"))
    fw_div = {r[0]: float(r[1]) for r in con.execute("SELECT revision_code, scale_divisor FROM sensor_firmware_revisions;")}
    fw_off = {r[0]: float(r[1]) for r in con.execute("SELECT revision_code, additive_offset FROM sensor_firmware_revisions;")}
    bench = con.execute("SELECT core_embrittlement_mpa, wall_thickness_mm, eddy_current_index, ultrasonic_atten_index FROM certification_bench;").fetchall()
    skids = con.execute("SELECT skid_id, load_stress_index FROM skid_register;").fetchall()
    con.close()

    # 4. Independent Step 1: Forward 2-sensor GLS deconvolution
    Y_b = np.array([r[0] for r in bench])
    W_b = np.array([r[1] for r in bench])
    Z_b = np.array([[r[2], r[3]] for r in bench])
    Xb = np.column_stack([np.ones(len(Y_b)), Y_b, W_b])
    coef, *_ = np.linalg.lstsq(Xb, Z_b, rcond=None)
    res_b = Z_b - Xb @ coef
    S_cov = (res_b.T @ res_b) / (len(Y_b) - 3)
    S_inv = np.linalg.inv(S_cov)
    a_v, b_v, g_v = coef[0], coef[1], coef[2]
    v_eff = 1.0 / float(b_v @ S_inv @ b_v)

    fld = {q: ([], [], []) for q in QUARTERS}
    with open(os.path.join(TARGET_DIR, "field_inline_sensor_inspections_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            q = r["target_quarter"]
            z1 = float(r["eddy_current_index"]) / fw_div[r["firmware_rev"]]
            z2 = float(r["ultrasonic_atten_index"])
            fld[q][0].append(z1)
            fld[q][1].append(z2)
            fld[q][2].append(float(r["wall_thickness_mm"]))

    p1 = {}
    for q in QUARTERS:
        Zf = np.column_stack([fld[q][0], fld[q][1]])
        Wf = np.array(fld[q][2])
        T_stat = ((Zf - a_v[None, :] - np.outer(Wf, g_v)) @ S_inv @ b_v) * v_eff
        mu_y = float(np.mean(T_stat))
        sd_y = math.sqrt(float(np.var(T_stat, ddof=1)) - v_eff)
        p1[q] = float(1.0 - stats.norm.cdf((68.0 - mu_y) / sd_y))

    # 5. Independent Step 2: Shared-frailty Gamma-Weibull MLE & renewal integration
    sid_idx = {r[0]: i for i, r in enumerate(skids)}
    x_vec = np.array([r[1] for r in skids], dtype=float)
    uid, dur, evt = [], [], []
    with open(os.path.join(TARGET_DIR, "seal_replacement_lifecycle_2022_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            uid.append(sid_idx[r["skid_id"]])
            dur.append(float(r["duration_days"]))
            evt.append(int(r["failure_event"]))
    uid = np.array(uid, dtype=int)
    dur = np.array(dur, dtype=float)
    evt = np.array(evt, dtype=int)
    d_u = np.bincount(uid, weights=evt, minlength=len(x_vec))
    x_sp = x_vec[uid]
    n_f = int(evt.sum())
    sum_lt = float(np.sum(np.log(dur[evt == 1])))
    sum_xf = float(np.sum(x_sp[evt == 1]))

    def gw_nll(p):
        k, lam, th, bx = math.exp(p[0]), math.exp(p[1]), math.exp(p[2]), p[3]
        if k < 0.3 or k > 8.0 or th < 1e-4 or th > 15.0:
            return 1e15
        a = 1.0 / th
        H_u = np.bincount(uid, weights=((dur / lam) ** k) * np.exp(bx * x_sp), minlength=len(x_vec))
        return -(
            n_f * (math.log(k) - k * math.log(lam)) + (k - 1.0) * sum_lt + bx * sum_xf
            + len(x_vec) * (a * math.log(a) - special.gammaln(a))
            + float(np.sum(special.gammaln(a + d_u) - (a + d_u) * np.log(a + H_u)))
        )

    opt2 = optimize.minimize(gw_nll, [math.log(2.0), math.log(260.0), math.log(1.6), 0.4], method="Nelder-Mead", options={"maxiter": 3000})
    k_hat, lam_hat, th_hat, bx_hat = math.exp(opt2.x[0]), math.exp(opt2.x[1]), math.exp(opt2.x[2]), float(opt2.x[3])

    gl_x, gl_w = np.polynomial.legendre.leggauss(32)
    gl_v = 0.5 * (gl_x + 1.0)
    gl_vw = 0.5 * gl_w
    a_hat = 1.0 / th_hat
    z_q = stats.gamma.ppf((np.arange(1, 501) - 0.5) / 500.0, a=a_hat, scale=1.0 / a_hat)
    ex_all = np.exp(bx_hat * np.quantile(x_vec, (np.arange(1, 41) - 0.5) / 40.0))
    lam2 = {}
    for q in QUARTERS:
        T = pm_days[q]
        mult = np.outer(z_q, ex_all).ravel() * ((T / lam_hat) ** k_hat)
        den = T * (np.exp(-mult[:, None] * (gl_v ** k_hat)[None, :]) @ gl_vw)
        lam2[q] = 365.0 * float(np.mean((1.0 - np.exp(-mult)) / den))

    # 6. Independent Step 3: Non-Gaussian Shifted-Gamma FFT convolution MLE
    idle_d = {q: ([], []) for q in QUARTERS}
    with open(os.path.join(TARGET_DIR, "ambient_circulation_baseline_2023_2026.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            q = sw_to_q[r["season_window"]]
            idle_d[q][0].append(float(r["intake_water_celsius"]))
            idle_d[q][1].append(float(r["idle_delta_t_k"]))

    act_d = {q: ([], []) for q in QUARTERS}
    with open(os.path.join(TARGET_DIR, "active_thermal_telemetry_2023_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ld = (r["active_load_mw"] or "").strip()
            if not ld or float(ld) <= 0.0:
                continue
            q = sw_to_q[r["season_window"]]
            act_d[q][0].append(float(r["intake_water_celsius"]))
            act_d[q][1].append(float(r["active_delta_t_raw"]) - fw_off[r["logger_gen"]])

    p3 = {}
    dx, bw = 0.25, 0.40
    for q in QUARTERS:
        ti, bi = np.array(idle_d[q][0]), np.array(idle_d[q][1])
        ta, wa = np.array(act_d[q][0]), np.array(act_d[q][1])
        Xi = np.column_stack([np.ones(len(ti)), ti])
        bl, *_ = np.linalg.lstsq(Xi, bi, rcond=None)
        rb = bi - Xi @ bl
        rw = wa - (bl[0] + bl[1] * ta)
        mu_s = float(np.mean(rw) - np.mean(rb))
        sd_s = math.sqrt(float(np.var(rw, ddof=1) - np.var(rb, ddof=1)))
        be = np.arange(-55.0, 55.0 + dx, dx)
        bm = 0.5 * (be[:-1] + be[1:])
        bh, _ = np.histogram(rb, bins=be, density=True)
        half = max(4, int(round(3.5 * bw / dx)))
        ksm = stats.norm.pdf(np.arange(-half, half + 1) * dx, 0.0, bw); ksm /= ksm.sum()
        bpdf = np.maximum(np.convolve(bh, ksm, mode="same"), 1e-12); bpdf /= (bpdf.sum() * dx)
        sg = np.arange(-20.0, 75.0 + dx / 2.0, dx)
        w0 = sg[0] + bm[0]
        nc = len(sg) + len(bm) - 1
        wc = np.bincount(np.clip(np.round((rw - w0) / dx).astype(int), 0, nc - 1), minlength=nc)

        def nll3(p):
            loc, a, sc = p[0], math.exp(p[1]), math.exp(p[2])
            if a < 0.45 or a > 25.0 or sc < 0.5 or sc > 25.0:
                return 1e12
            sp = np.maximum(stats.gamma.pdf(sg - loc, a=a, scale=sc), 0.0)
            tot = float(sp.sum()) * dx
            if tot <= 0.0:
                return 1e12
            wp = np.maximum(signal.fftconvolve(sp / tot, bpdf, mode="full") * dx, 1e-15)
            return -float(np.sum(wc * np.log(wp)))

        o3 = optimize.minimize(nll3, [mu_s - 1.3 * sd_s, math.log(1.5), math.log(sd_s / math.sqrt(1.5))],
                               method="Nelder-Mead", options={"maxiter": 1000})
        p3[q] = float(1.0 - stats.gamma.cdf(27.0 - o3.x[0], a=math.exp(o3.x[1]), scale=math.exp(o3.x[2])))

    # 7. Independent Combine & Comparison against Golden JSON, Golden XLSX (recalculated via LibreOffice), and submission.md
    E_ind = {q: scale_eur_m * p1[q] * lam2[q] * p3[q] for q in QUARTERS}
    breach_ind = [q for q in QUARTERS if E_ind[q] >= ceiling]
    assert breach_ind == ["2027-Q4"], f"Independent call mismatch: {breach_ind} ({E_ind})"

    gjson = json.load(open(os.path.join(GOLDEN_DIR, "schelde_2027_covenant_forecast.json"), encoding="utf-8"))
    assert gjson["first_breach_quarter"] == breach_ind[0]
    assert gjson["standby_cover_quarters"] == breach_ind
    for q_obj in gjson["quarters"]:
        q = q_obj["quarter"]
        assert abs(q_obj["core_embrittlement_exceedance_pct"] - 100.0 * p1[q]) < 0.02, (q, q_obj, p1[q])
        assert abs(q_obj["unplanned_seal_failure_rate_per_skid_yr"] - lam2[q]) < 0.005, (q, q_obj, lam2[q])
        assert abs(q_obj["thermal_surge_exceedance_pct"] - 100.0 * p3[q]) < 0.02, (q, q_obj, p3[q])
        assert abs(q_obj["annualized_exposure_eur_m"] - E_ind[q]) < 0.01, (q, q_obj, E_ind[q])

    # Recalculate golden workbook via LibreOffice Calc and assert zero formula errors + exact cell agreement
    xlsx_path = os.path.join(GOLDEN_DIR, "schelde_2027_distribution_workbook.xlsx")
    tmpd = tempfile.mkdtemp(prefix="verify-xlsx-")
    try:
        prof = "file://" + os.path.join(tmpd, "profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx", "--outdir", tmpd, xlsx_path],
            check=True, capture_output=True, timeout=120,
        )
        recalc = os.path.join(tmpd, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(recalc, data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith("#"):
                        raise AssertionError(f"Formula error {val} in sheet {ws.title}")
        ws_sum = wb["Covenant Summary"]
        for i, q in enumerate(QUARTERS):
            r = 8 + i
            assert ws_sum.cell(r, 1).value == q
            assert abs(float(ws_sum.cell(r, 2).value) - 100.0 * p1[q]) < 0.02
            assert abs(float(ws_sum.cell(r, 3).value) - lam2[q]) < 0.005
            assert abs(float(ws_sum.cell(r, 4).value) - 100.0 * p3[q]) < 0.02
            assert abs(float(ws_sum.cell(r, 5).value) - E_ind[q]) < 0.01
    finally:
        import shutil
        shutil.rmtree(tmpd, ignore_errors=True)

    sub_txt = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
    assert "fourth quarter of the 2027 operating year" in sub_txt
    for q in QUARTERS:
        assert f"{100.0 * p1[q]:.2f}%" in sub_txt
        assert f"{lam2[q]:.3f}" in sub_txt
        assert f"{100.0 * p3[q]:.2f}%" in sub_txt

    print(f"VERIFY PASS: independent recomputation matched JSON, recalculated XLSX (0 formula errors), and submission.md | E_q={ {q: round(v, 3) for q, v in E_ind.items()} }")


if __name__ == "__main__":
    main()
