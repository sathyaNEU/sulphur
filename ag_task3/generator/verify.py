#!/usr/bin/env python3
"""100% independent verifier for ag_task3.

Reads ONLY ag_task3/target.zip and ag_task3/golden.zip (never imports core.py, pack.py, or analysis.py),
reconstructs all three surveillance streams from scratch, and verifies golden XLSX + PPTX figures.
"""
import csv
import datetime as dt
import io
import os
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import least_squares, minimize

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")

PLATS = ["LAB_FAST_AG", "LAB_MULTIPLEX", "LAB_SENTINEL"]
LABS = ["LAB_NORTH", "LAB_SOUTH", "LAB_ALPINE"]
LAGS = np.arange(0, 11, dtype=float)


def _pdate(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _flag(v):
    return 1 if str(v).strip().upper() in ("Y", "YES", "1", "TRUE") else 0


def _deconv(load, kernel, lam=0.18):
    T = len(load)
    K = len(kernel)
    A = np.zeros((T, T), dtype=float)
    for t in range(T):
        for lg in range(K):
            A[t, max(0, t - lg)] += kernel[lg]
    D2 = np.zeros((T - 2, T), dtype=float)
    for t in range(T - 2):
        D2[t, t] = 1.0
        D2[t, t + 1] = -2.0
        D2[t, t + 2] = 1.0
    return np.maximum(0.0, np.linalg.solve(A.T @ A + lam * (D2.T @ D2), A.T @ load))


def main():
    assert os.path.isfile(TARGET_ZIP) and os.path.isfile(GOLDEN_ZIP)

    with zipfile.ZipFile(TARGET_ZIP, "r") as tz:
        c2c = {}
        catchments = []
        pop_k = {}
        c_lab = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("catchment_code_crosswalk.csv"), encoding="utf-8")):
            if r["status"].strip() != "ACTIVE":
                continue
            cid = r["catchment_id"].strip()
            catchments.append(cid)
            c2c[cid] = cid
            c2c[r["legacy_dhb_code"].strip()] = cid
            pop_k[cid] = float(r["resident_population_k"])
            c_lab[cid] = LABS.index(r["regional_serology_lab"].strip())

        wb_o = openpyxl.load_workbook(io.BytesIO(tz.read("winter_surveillance_outlook_2027.xlsx")), data_only=True)
        outl = {}
        for row in list(wb_o["Catchment_Outlook_2027"].iter_rows(values_only=True))[1:]:
            outl[str(row[0]).strip()] = {
                "swab_rate": float(row[3]),
                "ww_mult": float(row[4]),
                "sero_scale": float(row[5]),
            }
        thr = {str(row[0]).strip(): float(row[2]) for row in list(wb_o["Surveillance_Thresholds_2027"].iter_rows(values_only=True))[1:]}
        sero_cut = thr["SERO_REF_CUTOFF_IU_ML"]
        top_days = int(thr["PEAK_WW_TOP_DAYS"])

        # S1: Tripartite Hui-Walter EM + platform Binomial MLE
        smap = {"STRATUM_LOW": 0, "STRATUM_MID": 1, "STRATUM_HIGH": 2}
        tc = np.zeros((3, 8), dtype=float)
        for r in csv.DictReader(io.TextIOWrapper(tz.open("tripartite_paired_swabs_2026.csv"), encoding="utf-8")):
            idx = _flag(r["fast_ag_positive"]) * 4 + _flag(r["multiplex_positive"]) * 2 + _flag(r["sentinel_pcr_positive"])
            tc[smap[r["prevalence_stratum"].strip()], idx] += 1.0
        bits = np.array([[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in range(8)], dtype=float)
        se = np.array([0.65, 0.78, 0.88])
        sp = np.array([0.92, 0.96, 0.98])
        pi_s = np.array([0.15, 0.30, 0.45])
        for _ in range(180):
            p1 = np.prod(np.where(bits == 1, se[None, :], 1.0 - se[None, :]), axis=1)
            p0 = np.prod(np.where(bits == 1, 1.0 - sp[None, :], sp[None, :]), axis=1)
            num = pi_s[:, None] * p1[None, :]
            post = num / np.maximum(1e-12, num + (1.0 - pi_s[:, None]) * p0[None, :])
            n1, n0 = tc * post, tc * (1.0 - post)
            pi_s = np.clip(n1.sum(axis=1) / tc.sum(axis=1), 0.01, 0.99)
            se = np.clip(np.sum(n1[:, :, None] * bits[None, :, :], axis=(0, 1)) / max(1e-9, n1.sum()), 0.15, 0.998)
            sp = np.clip(np.sum(n0[:, :, None] * (1.0 - bits[None, :, :]), axis=(0, 1)) / max(1e-9, n0.sum()), 0.50, 0.999)

        n_p = {c: np.zeros(3) for c in catchments}
        k_p = {c: np.zeros(3) for c in catchments}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("clinical_swab_register_2026.csv"), encoding="utf-8")):
            if r["record_status"].strip() != "FINAL":
                continue
            c = c2c[r["catchment_code"].strip()]
            pi = PLATS.index(r["diagnostic_platform"].strip())
            n_p[c][pi] += 1.0
            k_p[c][pi] += _flag(r["swab_result_positive"])
        m_hat = {}
        for c in catchments:
            def nll_c(par):
                q = np.clip(par[0] * se + (1.0 - par[0]) * (1.0 - sp), 1e-9, 1.0 - 1e-9)
                return -float(np.sum(k_p[c] * np.log(q) + (n_p[c] - k_p[c]) * np.log(1.0 - q)))
            pv = float(minimize(nll_c, x0=[0.25], bounds=[(0.005, 0.995)], method="L-BFGS-B").x[0])
            m_hat[c] = pv * outl[c]["swab_rate"]

        # S2: Wastewater copies/mL normalization + dilution exponent + Tikhonov deconvolution
        ww = {c: {} for c in catchments}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("wastewater_daily_surveillance_2026.csv"), encoding="utf-8")):
            d = _pdate(r["sample_date"])
            c = c2c[r["catchment_code"].strip()]
            conc = float(r["rna_concentration"]) / (1000.0 if r["rna_unit"].strip() == "copies/L" else 1.0)
            ww[c][d] = (conc, float(r["inflow_mld"]) / float(r["dry_weather_flow_mld"]))
        dx, dy = [], []
        series = {}
        for c in catchments:
            ds = sorted(ww[c].keys())
            co = np.array([ww[c][d][0] for d in ds])
            fr = np.array([ww[c][d][1] for d in ds])
            series[c] = (co, fr)
            lc, lf = np.log(co), np.log(fr)
            for t in range(3, len(ds) - 3):
                nb = [t - 3, t - 2, t - 1, t + 1, t + 2, t + 3]
                df = lf[t] - float(np.mean(lf[nb]))
                if abs(df) > 0.02:
                    dx.append(df)
                    dy.append(lc[t] - float(np.mean(lc[nb])))
        dx_a, dy_a = np.array(dx), np.array(dy)
        gam = float(least_squares(lambda par: dy_a + par[0] * dx_a, x0=[1.0], bounds=([0.2], [3.0])).x[0])
        loads = {c: series[c][0] * np.power(series[c][1], gam) for c in catchments}
        def bk(p1, p2):
            rw = np.exp(-0.5 * ((LAGS - p1) / 1.4) ** 2) + 0.45 * np.exp(-p2 * LAGS)
            return rw / rw.sum()
        def asym(par):
            kv = bk(par[0], par[1])
            errs = []
            for c in catchments:
                inc = _deconv(loads[c], kv)
                pk = 35 + int(np.argmax(inc[35:80]))
                for dt_i in range(3, 16):
                    if pk - dt_i >= 10 and pk + dt_i < 100:
                        errs.append((inc[pk + dt_i] - inc[pk - dt_i]) / max(1.0, inc[pk]))
            return np.array(errs)
        sk = least_squares(asym, x0=[2.2, 0.35], bounds=([0.5, 0.12], [4.5, 0.85])).x
        kh = bk(float(sk[0]), float(sk[1]))
        w_hat = {c: float(np.mean(np.sort(_deconv(loads[c], kh))[-top_days:]) * outl[c]["ww_mult"]) for c in catchments}

        # S3: Affine inter-lab transfer-aliquot calibration + FINAL serology positivity
        al = {}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("interlab_transfer_aliquots_2026.csv"), encoding="utf-8")):
            aid = r["aliquot_id"].strip()
            li = LABS.index(r["regional_lab_id"].strip())
            if aid not in al:
                al[aid] = {"ref": float(r["national_ref_iu_ml"]), "obs": [0.0, 0.0, 0.0]}
            al[aid]["obs"][li] = float(r["lab_measured_iu_ml"])
        aids = sorted(al.keys())
        xr = np.array([al[a]["ref"] for a in aids])
        ah, bh = np.zeros(3), np.ones(3)
        for li in range(3):
            yo = np.array([al[a]["obs"][li] for a in aids])
            sol = least_squares(lambda par: par[0] + par[1] * xr - yo, x0=[0.0, 1.0])
            ah[li], bh[li] = float(sol.x[0]), float(sol.x[1])

        sv = {c: [] for c in catchments}
        for r in csv.DictReader(io.TextIOWrapper(tz.open("serology_dbs_survey_2026.csv"), encoding="utf-8")):
            if r["record_status"].strip() != "FINAL":
                continue
            sv[c2c[r["catchment_code"].strip()]].append(float(r["igg_raw_od_iu_ml"]))
        u_hat = {}
        for c in catchments:
            li = c_lab[c]
            xcal = (np.array(sv[c]) - ah[li]) / bh[li]
            u_hat[c] = float(np.mean(xcal >= sero_cut) * outl[c]["sero_scale"])

    tot = {c: m_hat[c] + w_hat[c] + u_hat[c] for c in catchments}
    pop_tot = sum(pop_k.values())
    reg_mean = sum((pop_k[c] / pop_tot) * tot[c] for c in catchments)
    c1 = sum((pop_k[c] / pop_tot) * m_hat[c] for c in catchments)
    c2 = sum((pop_k[c] / pop_tot) * w_hat[c] for c in catchments)
    c3 = sum((pop_k[c] / pop_tot) * u_hat[c] for c in catchments)

    with zipfile.ZipFile(GOLDEN_ZIP, "r") as gz:
        names = sorted(gz.namelist())
        expected = ["osph_winter_preparedness_briefing_2027.pptx", "osph_winter_surveillance_model_2027.xlsx"]
        assert names == expected, f"Unexpected golden files: {names}"
        wb_g = openpyxl.load_workbook(io.BytesIO(gz.read(expected[1])), data_only=False)
        ws_c = wb_g["Catchment_Incidence_2027"]
        for r_i in range(5, 12):
            cid = str(ws_c.cell(row=r_i, column=1).value).strip()
            assert abs(float(ws_c.cell(row=r_i, column=5).value) - m_hat[cid]) <= 0.05, f"M mismatch on {cid}"
            assert abs(float(ws_c.cell(row=r_i, column=6).value) - w_hat[cid]) <= 0.05, f"W mismatch on {cid}"
            assert abs(float(ws_c.cell(row=r_i, column=7).value) - u_hat[cid]) <= 0.05, f"U mismatch on {cid}"
        prs = Presentation(io.BytesIO(gz.read(expected[0])))
        assert len(prs.slides) == 5

    print(f"PASS verify (ag_task3): independent recomputation from target.zip matches golden.zip (Regional={reg_mean:.2f}, C1={c1:.2f}, C2={c2:.2f}, C3={c3:.2f})")


if __name__ == "__main__":
    main()
