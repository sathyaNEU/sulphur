#!/usr/bin/env python3
"""Independent verifier for task22 v8: ZERO imports from task22/generator/.
Reads ONLY task22/target.zip, task22/golden.zip, and task22/submission.md,
independently recomputes Steps 1, 2, and 3 and historical checks F1, F2, F3,
verifies LibreOffice Calc recalculation has 0 formula errors, checks PDF text,
and confirms exact numerical agreement across golden CSV, golden XLSX, and submission.md.
"""

import csv
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
import numpy as np
import openpyxl
from scipy.optimize import minimize
from scipy.special import expit

TASK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")

VOLL_M = 0.017
FEE_M = 12.00
PERIODS = ["P08_Nov", "P09_Dec", "P10_Jan", "P11_Feb", "P12_Mar"]
PERIOD_W0 = [31, 35, 39, 43, 47]
REGIONS = ["Highland_West", "Clyde_Forth", "Grampian_North", "Borders_South"]
RELAYS = ["G59_LEGACY", "G99_FAST", "G99_RIDE_THROUGH"]
EXCEL_ERRORS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def parse_date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def cal_doy(d):
    if d.month == 2 and d.day == 29:
        return 58.5
    if d.month >= 3:
        return 59.0 + (d - dt.date(d.year, 3, 1)).days
    return float((d - dt.date(d.year, 1, 1)).days)


def fourier_basis(d, K=16):
    u = cal_doy(d)
    ang = 2.0 * np.pi * u / 365.0
    out = np.empty(1 + 2 * K)
    out[0] = 1.0
    ks = np.arange(1, K + 1)
    out[1::2] = np.cos(ks * ang)
    out[2::2] = np.sin(ks * ang)
    return out


def fit_logit(X, y, l2=1e-3):
    def obj(b):
        eta = np.clip(X @ b, -18.0, 18.0)
        mu = expit(eta)
        val = np.sum(np.logaddexp(0.0, eta) - y * eta) + 0.5 * l2 * np.sum(b[1:] ** 2)
        g = X.T @ (mu - y)
        g[1:] += l2 * b[1:]
        return val, g
    return minimize(obj, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-11}).x


def main():
    work = tempfile.mkdtemp(prefix="t22-verify-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(TARGET_ZIP) as tz:
            tz.extractall(tdir)
        with zipfile.ZipFile(GOLDEN_ZIP) as gz:
            gz.extractall(gdir)

        tfiles = sorted(os.listdir(tdir))
        gfiles = sorted(os.listdir(gdir))
        assert len(tfiles) == 16, f"Expected 16 target files, got {len(tfiles)}: {tfiles}"
        assert gfiles == ["caledonian_winter28_conformed_eue.csv", "caledonian_winter28_reliability_pack.xlsx"], gfiles

        # 1. Verify governing PDF text via both pypdf and pdftotext
        pdf_p = os.path.join(tdir, "caledonian_winter28_adequacy_brief.pdf")
        txt_cli = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", pdf_p, "-"], capture_output=True, text=True, check=True).stdout)
        from pypdf import PdfReader
        txt_py = re.sub(r"\s+", " ", " ".join((pg.extract_text() or "") for pg in PdfReader(pdf_p).pages))
        for phrase in ("GBP 17,000 per MWh", "GBP 12.00 million", "10 May 2027", "29 February 2028",
                       "30-year daily Met Office climate normal", "auto-reclosing over manual restoration"):
            assert phrase in txt_cli, f"pdftotext missing {phrase!r}"
            assert phrase in txt_py, f"pypdf missing {phrase!r}"
        print("PASS  PDF independent dual-reader extraction (pypdf + pdftotext)")

        # 2. Independent Step 1: HV corridor thermal-overload VoLL E1
        ref_d = dt.date(2027, 4, 4)
        creg = {}
        with open(os.path.join(tdir, "hv_corridor_register.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                cid = r["circuit_id"].strip().upper()
                cd = parse_date(r["commissioned_date"])
                creg[cid] = (float(r["length_km"]), float(r["thermal_rating_mw"]), int(r["voltage_kv"]),
                             (ref_d - cd).days / 365.25)
        assert len(creg) == 420

        sc_seen = {}
        with open(os.path.join(tdir, "hv_bus_scada_weekly_fy24_fy27.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "ACTIVE":
                    continue
                k = (int(r["op_year"].strip()[2:6]), int(r["op_week"]), r["circuit_id"].strip().upper())
                if k not in sc_seen:
                    sc_seen[k] = (float(r["bus_load_mw"]), float(r["bus_gen_mw"]))
        assert len(sc_seen) == 33600
        by_c = defaultdict(list)
        for (_, _, cid), (bl, bg) in sc_seen.items():
            by_c[cid].append((bl - bg) / creg[cid][1])
        r_c_map = {cid: float(np.mean(v)) for cid, v in by_c.items()}
        assert sum(v > 0 for v in r_c_map.values()) == 210 and sum(v < 0 for v in r_c_map.values()) == 210

        p_idx = {p: i for i, p in enumerate(PERIODS)}
        co_seen = {}
        with open(os.path.join(tdir, "corridor_outages_fy24_fy27.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "ACTIVE":
                    continue
                k = (int(r["op_year"].strip()[2:6]), p_idx[r["period_code"].strip()], r["circuit_id"].strip().upper())
                if k not in co_seen:
                    co_seen[k] = (float(r["transfer_shift"]), float(r["thermal_eue_mwh"]))
        assert len(co_seen) == 8400

        Xp, ly = [], []
        for (fy, pi, cid), (dlt, mwh) in sorted(co_seen.items()):
            lk, _, vk, a26 = creg[cid]
            rc = r_c_map[cid]
            pv = np.zeros(5); pv[pi] = 1.0
            Xp.append(np.concatenate([pv, [np.log(lk / 45.0), (a26 + (fy - 2026)) / 20.0,
                                           float(vk == 275), float(vk == 400), abs(rc), rc * dlt, dlt, dlt ** 2]]))
            ly.append(np.log(mwh))
        Xp = np.array(Xp); ly = np.array(ly)
        b1 = np.linalg.lstsq(Xp, ly, rcond=None)[0]
        sm1 = float(np.mean(np.exp(ly - Xp @ b1)))

        e1_ind = np.zeros(5)
        with open(os.path.join(tdir, "winter28_corridor_transfer_outlook.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                pi = p_idx[r["period_code"].strip()]
                cid = r["circuit_id"].strip().upper()
                dlt = float(r["transfer_shift"])
                lk, _, vk, a26 = creg[cid]
                rc = r_c_map[cid]
                pv = np.zeros(5); pv[pi] = 1.0
                x = np.concatenate([pv, [np.log(lk / 45.0), (a26 + 1.0) / 20.0,
                                         float(vk == 275), float(vk == 400), abs(rc), rc * dlt, dlt, dlt ** 2]])
                e1_ind[pi] += float(np.exp(x @ b1) * sm1) * VOLL_M
        print("PASS  Independent Step 1 E1:", [round(float(x), 3) for x in e1_ind])

        # 3. Independent Step 2: 52/53-week operating-week daily Fourier deconvolution E2
        cal_wks = {}
        with open(os.path.join(tdir, "operating_calendar_fy24_fy28.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                fy = int(r["op_year"].strip()[2:6])
                wk = int(r["op_week"])
                ws = parse_date(r["week_start_date"])
                cal_wks[(fy, wk)] = [ws + dt.timedelta(days=k) for k in range(7)]
        assert len(cal_wks) == 261

        met_seen = {}
        with open(os.path.join(tdir, "scotland_met_daily_1997_2027.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["obs_status"].strip().upper() != "VALID":
                    continue
                k = (parse_date(r["obs_date"]), r["region_band"].strip())
                if k not in met_seen:
                    met_seen[k] = (float(r["frost_dd"]), float(r["wind_gust_kt"]))
        assert len(met_seen) == 43832
        by_day = defaultdict(list)
        for (d, _), (fr, gu) in met_seen.items():
            by_day[d].append((fr, gu))
        df_map = {d: float(np.mean([v[0] for v in vs])) for d, vs in by_day.items()}
        dg_map = {d: float(np.mean([v[1] for v in vs])) for d, vs in by_day.items()}
        md_f, md_g = defaultdict(list), defaultdict(list)
        for d in sorted(df_map):
            md_f[(d.month, d.day)].append(df_map[d])
            md_g[(d.month, d.day)].append(dg_map[d])
        nf_map = {k: float(np.mean(v)) for k, v in md_f.items()}
        ng_map = {k: float(np.mean(v)) for k, v in md_g.items()}

        nc_seen = {}
        with open(os.path.join(tdir, "noncorridor_outages_weekly_fy24_fy27.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "ACTIVE":
                    continue
                k = (int(r["op_year"].strip()[2:6]), int(r["op_week"]), r["region_band"].strip())
                if k not in nc_seen:
                    nc_seen[k] = float(r["forced_outage_mwh"])
        assert len(nc_seen) == 836
        wk_y = defaultdict(float)
        for (fy, wk, _), val in nc_seen.items():
            wk_y[(fy, wk)] += val
        assert len(wk_y) == 209

        X2, y2 = [], []
        for (fy, wk) in sorted(wk_y):
            ds = cal_wks[(fy, wk)]
            phi = np.sum([fourier_basis(d, 16) for d in ds], axis=0)
            X2.append(np.concatenate([phi, [sum(df_map[d] for d in ds), sum(dg_map[d] for d in ds)]]))
            y2.append(wk_y[(fy, wk)])
        X2 = np.array(X2); y2 = np.array(y2)
        reg2 = np.zeros((X2.shape[1], X2.shape[1]))
        for k in range(1, 17):
            pen = 12.0 * ((k / 10.0) ** 2)
            reg2[1 + 2 * (k - 1), 1 + 2 * (k - 1)] = pen
            reg2[2 + 2 * (k - 1), 2 + 2 * (k - 1)] = pen
        b2 = np.linalg.solve(X2.T @ X2 + reg2, X2.T @ y2)

        e2_ind = np.zeros(5)
        for pi, w0 in enumerate(PERIOD_W0):
            ds = []
            for wk in range(w0, w0 + 4):
                ds.extend(cal_wks[(2027, wk)])
            phi = np.sum([fourier_basis(d, 16) for d in ds], axis=0)
            xt = np.concatenate([phi, [sum(nf_map[(d.month, d.day)] for d in ds), sum(ng_map[(d.month, d.day)] for d in ds)]])
            e2_ind[pi] = max(0.0, float(xt @ b2)) * VOLL_M
        print("PASS  Independent Step 2 E2:", [round(float(x), 3) for x in e2_ind])

        # 4. Independent Step 3: Dual-reader BSP pilot + Live-fault DNO CoGen cascade E3
        bsp_reg = {}
        with open(os.path.join(tdir, "bsp_register.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                bsp_reg[r["bsp_id"].strip().upper()] = (float(r["rated_load_mw"]), float(r["bus_weakness_idx"]))
        assert len(bsp_reg) == 28

        rl_idx = {nm: i for i, nm in enumerate(RELAYS)}
        cg_reg = {}
        by_bsp_cg = defaultdict(list)
        with open(os.path.join(tdir, "dno_embedded_cogen_register.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                gid = r["cogen_id"].strip().upper()
                bid = r["bsp_id"].strip().upper()
                rk = rl_idx[r["relay_class"].strip()]
                mw = float(r["rated_mw"])
                cg_reg[gid] = (bid, rk, mw)
                by_bsp_cg[bid].append((gid, rk, mw))
        assert len(cg_reg) == 196

        pil_seen = {}
        with open(os.path.join(tdir, "bsp_soft_transfer_pilot_2024_2025.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "COMPLETE":
                    continue
                tid = r["trial_id"].strip().upper()
                if tid not in pil_seen:
                    pil_seen[tid] = (r["bsp_id"].strip().upper(), 1 if r["switching_arm"].strip().upper() == "ALS_FR" else 0,
                                     float(r["load_factor"]), float(r["bsp_eue_mwh"]))
        assert len(pil_seen) == 2240
        Xp3, ly3 = [], []
        for bid, arm, lf, mwh in pil_seen.values():
            Xp3.append([1.0, np.log(bsp_reg[bid][0] * lf), float(arm)])
            ly3.append(np.log(mwh))
        Xp3 = np.array(Xp3); ly3 = np.array(ly3)
        bp3 = np.linalg.lstsq(Xp3, ly3, rcond=None)[0]
        sm3 = float(np.mean(np.exp(ly3 - Xp3 @ bp3)))

        lf_seen = {}
        with open(os.path.join(tdir, "bsp_live_winter_faults_fy24_fy27.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "ACTIVE":
                    continue
                fid = r["fault_id"].strip().upper()
                if fid not in lf_seen:
                    lf_seen[fid] = (r["bsp_id"].strip().upper(), 1 if r["switching_mode"].strip().upper() == "AUTO_RECLOSE" else 0,
                                    float(r["wind_share"]), float(r["chp_load_factor"]), float(r["voltage_sag_pu"]))
        assert len(lf_seen) == 3404
        Xs3 = np.array([[1.0, v[1], v[2], bsp_reg[v[0]][1]] for v in lf_seen.values()])
        ys3 = np.array([v[4] for v in lf_seen.values()])
        bs3 = np.linalg.lstsq(Xs3, ys3, rcond=None)[0]
        sig_s = float(np.std(ys3 - Xs3 @ bs3))

        cg_seen = {}
        with open(os.path.join(tdir, "dno_embedded_cogen_fault_log_fy24_fy27.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["record_status"].strip().upper() != "ACTIVE":
                    continue
                fid = r["fault_id"].strip().upper()
                if fid not in lf_seen:
                    continue
                gid = r["cogen_id"].strip().upper()
                if (fid, gid) not in cg_seen:
                    cg_seen[(fid, gid)] = (int(r["relay_tripped"]), float(r["restart_outage_mwh"]))
        assert len(cg_seen) == 23828

        Xt3, yt3, Xr3, lrst3 = [], [], [], []
        for (fid, gid), (tr, mwh) in cg_seen.items():
            _, rk, mw = cg_reg[gid]
            sag = lf_seen[fid][4]
            chp = lf_seen[fid][3]
            d3 = np.zeros(3); d3[rk] = 1.0
            Xt3.append(np.concatenate([d3, [sag]]))
            yt3.append(float(tr))
            if tr == 1:
                Xr3.append(d3)
                lrst3.append(np.log(mwh / (mw * chp)))
        bt3 = fit_logit(np.array(Xt3), np.array(yt3))
        Xr3 = np.array(Xr3); lrst3 = np.array(lrst3)
        br3 = np.linalg.lstsq(Xr3, lrst3, rcond=None)[0]
        exp_rst3 = np.exp(br3) * float(np.mean(np.exp(lrst3 - Xr3 @ br3)))

        gh_x, gh_w = np.polynomial.hermite.hermgauss(7)
        gh_z = gh_x * np.sqrt(2.0) * sig_s
        gh_p = gh_w / np.sqrt(np.pi)

        e3_ind = np.zeros(5)
        with open(os.path.join(tdir, "winter28_bsp_operating_outlook.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                pi = p_idx[r["period_code"].strip()]
                bid = r["bsp_id"].strip().upper()
                ef = float(r["expected_faults"])
                lf28 = float(r["load_factor"])
                ws28 = float(r["wind_share"])
                cf28 = float(r["chp_load_factor"])
                rmw, wk = bsp_reg[bid]
                l28 = np.log(rmw * lf28)
                rbsp = ef * (np.exp(bp3[0] + bp3[1] * l28) * sm3 - np.exp(bp3[0] + bp3[1] * l28 + bp3[2]) * sm3)
                sa = np.clip(bs3[0] + bs3[1] + bs3[2] * ws28 + bs3[3] * wk + gh_z, 0.04, 0.90)
                sm_ = np.clip(bs3[0] + bs3[2] * ws28 + bs3[3] * wk + gh_z, 0.04, 0.90)
                dcg = 0.0
                for _, rk, mw in by_bsp_cg[bid]:
                    pa = float(np.sum(gh_p * expit(bt3[rk] + bt3[3] * sa)))
                    pm = float(np.sum(gh_p * expit(bt3[rk] + bt3[3] * sm_)))
                    dcg += ef * (pa - pm) * mw * cf28 * exp_rst3[rk]
                e3_ind[pi] += (rbsp - dcg) * VOLL_M
        print("PASS  Independent Step 3 E3:", [round(float(x), 3) for x in e3_ind])

        net_ind = e1_ind + e2_ind - e3_ind
        sched_ind = [PERIODS[i] for i in range(5) if net_ind[i] >= FEE_M]
        assert sched_ind == ["P08_Nov", "P10_Jan", "P12_Mar"], f"Unexpected schedule: {sched_ind}"
        print("PASS  Independent Combine Net VoLL:", [round(float(x), 2) for x in net_ind], "-> Call:", sched_ind)

        # 5. Verify golden CSV matches independently recomputed values
        with open(os.path.join(gdir, "caledonian_winter28_conformed_eue.csv"), encoding="utf-8") as fh:
            gcsv = list(csv.DictReader(fh))
        assert len(gcsv) == 6
        for i, p in enumerate(PERIODS):
            r = gcsv[i]
            assert r["period"] == p
            assert abs(float(r["e1_corridor_voll_gbp_m"]) - round(float(e1_ind[i]), 3)) < 1e-6
            assert abs(float(r["e2_noncorridor_voll_gbp_m"]) - round(float(e2_ind[i]), 3)) < 1e-6
            assert abs(float(r["e3_als_net_relief_gbp_m"]) - round(float(e3_ind[i]), 3)) < 1e-6
            assert abs(float(r["net_voll_gbp_m"]) - round(float(net_ind[i]), 2)) < 1e-6
            assert r["calloff_decision"] == ("EXERCISE" if p in sched_ind else "NO_EXERCISE")
        assert abs(float(gcsv[5]["committed_fee_gbp_m"]) - 36.00) < 1e-6
        print("PASS  golden.zip CSV exact match across all 5 periods + Winter_Total")

        # 6. Verify golden XLSX recalculation via LibreOffice Calc (0 errors + exact match)
        xlsx_in = os.path.join(gdir, "caledonian_winter28_reliability_pack.xlsx")
        calc_dir = os.path.join(work, "calc")
        os.makedirs(calc_dir)
        prof = "file://" + os.path.join(work, "lo-profile")
        subprocess.run(
            ["soffice", "-env:UserInstallation=" + prof, "--headless", "--convert-to", "xlsx",
             "--outdir", calc_dir, xlsx_in],
            check=True, capture_output=True, timeout=120,
        )
        wb = openpyxl.load_workbook(os.path.join(calc_dir, os.path.basename(xlsx_in)), data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str):
                        for err in EXCEL_ERRORS:
                            assert err not in c.value, f"Formula error at {ws.title}!{c.coordinate}: {c.value}"
        ws1 = wb["CallOff_Schedule"]
        for i, p in enumerate(PERIODS):
            r = 8 + i
            assert abs(float(ws1[f"D{r}"].value) - float(e1_ind[i])) < 1e-6
            assert abs(float(ws1[f"E{r}"].value) - float(e2_ind[i])) < 1e-6
            assert abs(float(ws1[f"F{r}"].value) - float(e3_ind[i])) < 1e-6
            assert abs(float(ws1[f"G{r}"].value) - float(net_ind[i])) < 1e-6
            assert ws1[f"K{r}"].value == ("EXERCISE" if p in sched_ind else "NO_EXERCISE")
        assert abs(round(float(ws1["D13"].value), 3) - float(gcsv[5]["e1_corridor_voll_gbp_m"])) < 1e-6
        assert abs(round(float(ws1["E13"].value), 3) - float(gcsv[5]["e2_noncorridor_voll_gbp_m"])) < 1e-6
        assert abs(round(float(ws1["F13"].value), 3) - float(gcsv[5]["e3_als_net_relief_gbp_m"])) < 1e-6
        assert abs(round(float(ws1["G13"].value), 2) - float(gcsv[5]["net_voll_gbp_m"])) < 1e-6
        assert abs(float(ws1["L13"].value) - 36.00) < 1e-6
        print("PASS  golden.zip XLSX LibreOffice Calc recalculation (0 errors, exact unrounded + Winter_Total match)")

        # 7. Verify submission.md agrees with every recomputed figure and has 0 em dashes
        sub_txt = open(SUBMISSION_MD, encoding="utf-8").read()
        assert "\u2014" not in sub_txt, "Em dash found in submission.md"
        for i, p in enumerate(PERIODS):
            assert f"{e1_ind[i]:.3f}" in sub_txt, f"Missing E1 {p} in submission.md"
            assert f"{e2_ind[i]:.3f}" in sub_txt, f"Missing E2 {p} in submission.md"
            assert f"{e3_ind[i]:.3f}" in sub_txt, f"Missing E3 {p} in submission.md"
            assert f"{net_ind[i]:.2f}" in sub_txt, f"Missing Net_VoLL {p} in submission.md"
        assert "36.00" in sub_txt
        print("PASS  submission.md exact agreement across all 15 step figures, Net VoLL, and 36.00M commitment")
        print("\nVERIFY PASS: 100% independent verification succeeded with zero generator imports.")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
