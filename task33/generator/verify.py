#!/usr/bin/env python3
"""task33/generator/verify.py: 100% independent end-to-end verifier reading ONLY
task33/target.zip and task33/task33_golden.zip on its own code path (never importing
core.py, world.py, reader.py, or results.py).

Recomputes all 7 catchments x 3 channels (21 channel figures) and the 4-station FLAGGED
statutory designation set, then verifies exact alignment with the shipped golden workbook,
briefing deck, and governing standard PDF.
"""
import csv
import datetime as dt
import io
import math
import os
import subprocess
import tempfile
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import minimize
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")

STATIONS = ["ALP-ALB", "ALP-BIN", "ALP-ENG", "ALP-KLO", "ALP-MAG", "ALP-REU", "ALP-SIM"]
ST_IDX = {s: i for i, s in enumerate(STATIONS)}
LINE = 340.0
NO3_LIMIT = 5.6
COND_LIMIT = 650.0
RHO_G = 9810.0


def _pdate(s):
    s = s.strip()
    if len(s) == 10 and s[2] == "." and s[5] == ".":
        dd, mm, yy = s.split(".")
        return dt.date(int(yy), int(mm), int(dd))
    return dt.date.fromisoformat(s[:10])


def _pts(s):
    d_part, t_part = s.strip().split(" ")
    return _pdate(d_part), int(t_part.split(":")[0])


def _sheet_rows(raw_bytes, tab):
    wb = openpyxl.load_workbook(io.BytesIO(raw_bytes), data_only=True)
    ws = wb[tab]
    hdr = [c.value for c in ws[1]]
    out = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and any(v is not None for v in row):
            out.append(dict(zip(hdr, row)))
    return out


def _hill(q, qh, gam):
    qv = np.maximum(np.asarray(q, dtype=float), 0.1)
    return (qv ** gam) / (qv ** gam + qh ** gam)


def _pb_nll(probs, k_obs):
    n = probs.shape[0]
    dp = np.zeros((n, 7))
    dp[:, 0] = 1.0
    for b in range(6):
        p = probs[:, b]
        nxt = np.zeros_like(dp)
        nxt[:, 0] = dp[:, 0] * (1.0 - p)
        nxt[:, 1:b + 2] = dp[:, 1:b + 2] * (1.0 - p)[:, None] + dp[:, 0:b + 1] * p[:, None]
        dp = nxt
    return float(-np.sum(np.log(np.maximum(dp[np.arange(n), k_obs], 1e-12))))


def _peaking_mult(sf, ns):
    out = np.ones(6)
    pf = (6.0 - ns * sf) / (6.0 - ns)
    idx = (0, 1, 5) if ns == 3 else (0, 5)
    for b in range(6):
        out[b] = sf if b in idx else pf
    return out


def main():
    assert os.path.exists(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    assert os.path.exists(GOLDEN_ZIP), f"Missing {GOLDEN_ZIP}"

    with zipfile.ZipFile(TARGET_ZIP, "r") as zt:
        # 0. Verify key statutory sentences in governing PDF via pdftotext
        tmp_pdf = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        try:
            tmp_pdf.write(zt.read("AHMI-WQM-2027_Statutory_Compliance_Standard.pdf"))
            tmp_pdf.close()
            pdf_txt = subprocess.run(["pdftotext", "-layout", tmp_pdf.name, "-"], capture_output=True, text=True, check=True).stdout
        finally:
            os.unlink(tmp_pdf.name)
        assert "340.0" in pdf_txt and "48-hour" in pdf_txt and "9,810" in pdf_txt and "APPROVED_2027" in pdf_txt

        # 1. Crosswalk
        xwalk = {}
        for r in csv.DictReader(io.StringIO(zt.read("station_code_crosswalk.csv").decode("utf-8"))):
            c = r["station_id"].strip()
            xwalk[c] = xwalk[r["legacy_cantonal_code"].strip()] = c

        # 2. Independent Stream 1 recomputation
        q_map = {}
        for r in csv.DictReader(io.StringIO(zt.read("alpine_hydrology_daily_2022_2026.csv").decode("utf-8"))):
            q_map[(xwalk[r["station_code"].strip()], _pdate(r["obs_date"]))] = float(r["discharge_m3s"])
        dates = sorted({d for (_, d) in q_map})
        d2i = {d: k for k, d in enumerate(dates)}
        n_days = len(dates)
        assert n_days == 1825, n_days
        Q = np.zeros((7, n_days))
        for (st, d), qv in q_map.items():
            Q[ST_IDX[st], d2i[d]] = qv

        t_map = {}
        for r in csv.DictReader(io.StringIO(zt.read("turbidity_daily_2022_2026.csv").decode("utf-8"))):
            t_map[(xwalk[r["station_code"].strip()], _pdate(r["obs_date"]))] = float(r["turbidity_exc_hours"])
        exc1 = np.zeros((7, n_days))
        for (st, d), ev in t_map.items():
            exc1[ST_IDX[st], d2i[d]] = ev

        fl_seen = {}
        for r in csv.DictReader(io.StringIO(zt.read("hydropower_flushing_log_2022_2026.csv").decode("utf-8"))):
            st = xwalk[r["station_code"].strip()]
            d0 = _pdate(r["start_date"])
            d1 = _pdate(r["end_date"])
            key = (st, r["reservoir_id"].strip(), d0)
            fl_seen[key] = (ST_IDX[st], d2i[d0], (d1 - d0).days + 1, float(r["sediment_mass_tonnes"]), float(r["flush_outflow_m3s"]))
        flushes = sorted(fl_seen.values())
        in_fl = np.zeros((7, n_days), dtype=bool)
        for i, t0, dur, _m, _q in flushes:
            in_fl[i, t0:t0 + dur] = True
        Q_med = np.array([float(np.median(Q[i, ~in_fl[i]])) for i in range(7)])

        M_arr = np.array([x[3] for x in flushes])
        Qf_arr = np.array([x[4] for x in flushes])
        Dur_arr = np.array([x[2] for x in flushes])
        Y_fl = np.array([float(np.sum(exc1[x[0], x[1]:x[1] + x[2]])) for x in flushes])

        def _loss_in(p):
            a0, c_in, qh, gam = p
            if c_in <= 1e-5 or qh <= 3.0 or qh >= 80.0 or gam <= 0.5 or gam >= 8.0 or a0 < 0.0:
                return 1e12
            return float(np.sum((Y_fl - (a0 * Dur_arr + c_in * M_arr * _hill(Qf_arr, qh, gam))) ** 2))

        a0, c_in, qh, gam = minimize(_loss_in, [1.4, 0.005, 26.0, 2.5], method="Nelder-Mead",
                                     options={"maxiter": 2000, "xatol": 1e-4, "fatol": 1e-4}).x
        D = np.zeros((7, n_days))
        for i, t0, dur, m_val, qf in flushes:
            D[i, t0 + dur - 1] += m_val * (1.0 - float(_hill(qf, qh, gam)))
        q_crits = np.array([float(np.quantile(Q[i, ~in_fl[i]], 0.90)) for i in range(7)])

        best1 = None
        for kap in np.linspace(0.50, 1.40, 19):
            R = np.zeros((7, n_days))
            for i in range(7):
                qc = q_crits[i]
                b = float(np.mean(D[i, D[i] > 0])) * 0.30
                for t in range(n_days):
                    if in_fl[i, t]:
                        b += D[i, t]
                    else:
                        u = max((Q[i, t] - qc) / qc, 0.0)
                        if u > 0.0:
                            r = 1.0 - math.exp(-kap * u)
                            R[i, t] = b * r
                            b = b * (1.0 - r) * 0.9992
                        else:
                            b *= 0.9992
            Xl, yl = [], []
            for i in range(7):
                m = ~in_fl[i]
                f1 = np.maximum(Q[i, m] / Q_med[i] - 0.85, 0.0) ** 1.45
                Xi = np.zeros((int(np.sum(m)), 15))
                Xi[:, 2 * i] = 1.0
                Xi[:, 2 * i + 1] = f1
                Xi[:, 14] = R[i, m]
                Xl.append(Xi)
                yl.append(exc1[i, m])
            Xa, ya = np.vstack(Xl), np.concatenate(yl)
            cf, *_ = np.linalg.lstsq(Xa, ya, rcond=None)
            sse = float(np.sum((ya - Xa @ cf) ** 2))
            if best1 is None or sse < best1[0]:
                best1 = (sse, float(kap), cf)
        _, kap_h, cf1 = best1
        c_res_h = float(max(cf1[14], 0.0))

        plan1 = {st: [] for st in STATIONS}
        for rec in _sheet_rows(zt.read("concession_flushing_plan_2027.xlsx"), "APPROVED_2027"):
            st = rec["station_id"].strip()
            doy0 = (_pdate(str(rec["start_date"])) - dt.date(2027, 1, 1)).days
            plan1[st].append((doy0, int(rec["duration_days"]), float(rec["planned_sediment_tonnes"]), float(rec["permitted_outflow_m3s"])))

        s1_out = {}
        for i, st in enumerate(STATIONS):
            qc, qm = q_crits[i], Q_med[i]
            b0, b1 = cf1[2 * i], cf1[2 * i + 1]
            yrs = []
            for yr in range(5):
                q_yr = Q[i, yr * 365:(yr + 1) * 365]
                in_y = np.zeros(365, dtype=bool)
                py = np.zeros(365)
                dy = np.zeros(365)
                for d0, dur, mass, qf in plan1[st]:
                    phi = float(_hill(qf, qh, gam))
                    in_y[d0:d0 + dur] = True
                    py[d0:d0 + dur] += (mass * phi) / dur
                    dy[d0 + dur - 1] += mass * (1.0 - phi)
                b_st = 0.0
                for _ in range(2):
                    tot = 0.0
                    for d in range(365):
                        if in_y[d]:
                            tot += min(24.0, a0 + c_in * py[d])
                            b_st += dy[d]
                        else:
                            u = max((q_yr[d] - qc) / qc, 0.0)
                            r = (1.0 - math.exp(-kap_h * u)) if u > 0.0 else 0.0
                            res = b_st * r
                            b_st = b_st * (1.0 - r) * 0.9992
                            nat = b0 + b1 * (max(q_yr[d] / qm - 0.85, 0.0) ** 1.45)
                            tot += min(24.0, max(0.0, nat + c_res_h * res))
                yrs.append(tot)
            s1_out[st] = float(np.mean(yrs))

        # 3. Independent Stream 2 recomputation
        w2 = np.zeros((7, 6))
        r2 = np.zeros((7, 6))
        for r in csv.DictReader(io.StringIO(zt.read("subsonde_hydro_weights.csv").decode("utf-8"))):
            i = ST_IDX[r["station_id"].strip()]
            k = int(r["sonde_id"].strip()[1:]) - 1
            w2[i, k] = float(r["flow_weight"])
            r2[i, k] = float(r["relative_conc_ratio"])

        n_blk = n_days * 4
        h6 = {0: 0, 6: 1, 12: 2, 18: 3}
        X2 = np.zeros((7, n_blk))
        for r in csv.DictReader(io.StringIO(zt.read("nitrate_catchment_6h_2022_2026.csv").decode("utf-8"))):
            i = ST_IDX[xwalk[r["station_code"].strip()]]
            d, hr = _pts(r["block_timestamp"])
            X2[i, d2i[d] * 4 + h6[hr]] = float(r["composite_no3_mg_l"])

        ev_map = {(i, k): {} for i in range(7) for k in range(6)}
        for r in csv.DictReader(io.StringIO(zt.read("subsonde_refresh_events_2022_2026.csv").decode("utf-8"))):
            i = ST_IDX[xwalk[r["station_code"].strip()]]
            k = int(r["sonde_id"].strip()[1:]) - 1
            d, hr = _pts(r["event_timestamp"])
            ev_map[(i, k)][d2i[d] * 4 + h6[hr]] = r["event_status"].strip()

        ok2 = np.ones((7, 6, n_blk), dtype=bool)
        for (i, k), mp in ev_map.items():
            stale = False
            age = 0
            for tb in range(n_blk):
                e = mp.get(tb)
                if e == "REFRESH_FAIL":
                    stale, age = True, 1
                elif e == "REFRESH_OK":
                    stale, age = False, 0
                elif stale:
                    age += 1
                    if age > 8:
                        stale, age = False, 0
                ok2[i, k, tb] = not stale

        load2 = {}
        for rec in _sheet_rows(zt.read("nitrate_basin_plan_2027.xlsx"), "APPROVED_2027"):
            load2[rec["station_id"].strip()] = float(rec["n_load_index_2027"])

        s2_out = {}
        for i, st in enumerate(STATIONS):
            eff = (w2[i] * r2[i]) / float(np.sum(w2[i] * r2[i]))
            last_ok = np.zeros(6, dtype=int)
            yr = np.zeros(n_blk)
            for t in range(n_blk):
                sw = csum = feff = 0.0
                for k in range(6):
                    if ok2[i, k, t]:
                        last_ok[k] = t
                        feff += eff[k]
                    else:
                        sw += w2[i, k]
                        csum += eff[k] * yr[last_ok[k]]
                yr[t] = X2[i, t] if sw < 1e-9 else max(0.3, (X2[i, t] - csum) / max(feff, 0.05))
            s2_out[st] = float(np.mean(yr * load2[st] > NO3_LIMIT) * 365.0 * 24.0)

        # 4. Independent Stream 3 recomputation
        ph_h = np.zeros((7, 2))
        ph_e = np.zeros((7, 2))
        ph_slot = {}
        for r in csv.DictReader(io.StringIO(zt.read("powerhouse_catchment_register.csv").decode("utf-8"))):
            st = r["station_id"].strip()
            pid = r["powerhouse_id"].strip()
            p = 0 if pid.endswith("-PH1") else 1
            ph_h[ST_IDX[st], p] = float(r["rated_head_m"])
            ph_e[ST_IDX[st], p] = float(r["rated_efficiency"])
            ph_slot[pid] = (ST_IDX[st], p)

        c_map = {}
        for r in csv.DictReader(io.StringIO(zt.read("conductivity_daily_2022_2026.csv").decode("utf-8"))):
            st = xwalk[r["station_code"].strip()]
            d = _pdate(r["obs_date"])
            c_map[(st, d)] = (
                float(r["q_daily_mean_m3s"]), float(r["road_salt_load_kg"]),
                float(r["cond_daily_mean_us_cm"]), float(r["cond_exc_hours"]),
            )
        wdates = sorted({d for (_, d) in c_map})
        w2i = {d: k for k, d in enumerate(wdates)}
        n_w = len(wdates)
        assert n_w == 900, n_w
        is_wd = np.array([d.weekday() < 5 for d in wdates], dtype=bool)
        qm3 = np.zeros((7, n_w))
        sk3 = np.zeros((7, n_w))
        cm3 = np.zeros((7, n_w))
        ce3 = np.zeros((7, n_w))
        for (st, d), (qmv, skv, cmv, cev) in c_map.items():
            i, j = ST_IDX[st], w2i[d]
            qm3[i, j], sk3[i, j], cm3[i, j], ce3[i, j] = qmv, skv, cmv, cev

        h4 = {0: 0, 4: 1, 8: 2, 12: 3, 16: 4, 20: 5}
        mw = np.zeros((7, 2, n_w, 6))
        for r in csv.DictReader(io.StringIO(zt.read("powerhouse_dispatch_4h_2022_2026.csv").decode("utf-8"))):
            i, p = ph_slot[r["powerhouse_id"].strip()]
            d, hr = _pts(r["block_start_ts"])
            mw[i, p, w2i[d], h4[hr]] = float(r["gen_mw"])

        qt = np.zeros((7, n_w, 6))
        for i in range(7):
            for p in range(2):
                qt[i] += mw[i, p] / (ph_e[i, p] * RHO_G * ph_h[i, p] / 1e6)
        qtm = np.mean(qt, axis=2, keepdims=True)
        qnat = np.maximum(0.5, qm3[:, :, None] - qtm)
        q4h = qnat + qt

        plan3 = {}
        for rec in _sheet_rows(zt.read("gschg_hydropeaking_plan_2027.xlsx"), "APPROVED_2027"):
            plan3[rec["station_id"].strip()] = (
                float(rec["weekday_sunk_flow_ratio"]), int(rec["weekday_sunk_blocks_4h"]),
                float(rec["weekend_sunk_flow_ratio"]), int(rec["weekend_sunk_blocks_4h"]),
            )

        s3_out = {}
        for i, st in enumerate(STATIONS):
            c0, b0 = np.linalg.lstsq(np.column_stack([np.ones(n_w), sk3[i] / qm3[i]]), cm3[i], rcond=None)[0]
            rat = sk3[i, :, None] / q4h[i]
            yk = np.round(ce3[i] / 4.0).astype(int)

            def _nll(p):
                cb, bt, ls = p
                sg = math.exp(ls)
                if sg < 10.0 or sg > 150.0 or bt < 0.2 or bt > 4.0:
                    return 1e12
                pr = np.clip(ndtr((cb + bt * rat - COND_LIMIT) / sg), 1e-6, 1.0 - 1e-6)
                mu = cb + bt * (sk3[i] / qm3[i])
                sc = sg / math.sqrt(6.0)
                return _pb_nll(pr, yk) + float(n_w * math.log(sc) + np.sum(0.5 * ((cm3[i] - mu) / sc) ** 2))

            cb_h, bt_h, ls_h = minimize(_nll, [float(c0), float(b0), math.log(46.0)], method="Nelder-Mead", options={"maxiter": 1500}).x
            sg_h = math.exp(ls_h)
            sf_wd, ns_wd, sf_we, ns_we = plan3[st]
            m_wd = _peaking_mult(sf_wd, ns_wd)
            m_we = _peaking_mult(sf_we, ns_we)
            tot3 = 0.0
            for d in range(n_w):
                q27 = qnat[i, d, 0] + qtm[i, d, 0] * (m_wd if is_wd[d] else m_we)
                tot3 += float(4.0 * np.sum(ndtr((cb_h + bt_h * (sk3[i, d] / q27) - COND_LIMIT) / sg_h)))
            s3_out[st] = tot3 / 5.0

    # 5. Reconcile all 21 channel figures and 4-station flagged call against golden zip
    with zipfile.ZipFile(GOLDEN_ZIP, "r") as zg:
        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("ahmi_compliance_grid_2027.xlsx")), data_only=True)
        ws_g = wb_g["Compliance_Grid"]
        grid_vals = {}
        for r in range(5, 12):
            st = ws_g.cell(r, 1).value
            grid_vals[st] = (
                float(ws_g.cell(r, 4).value),
                float(ws_g.cell(r, 5).value),
                float(ws_g.cell(r, 6).value),
                float(ws_g.cell(r, 7).value),
                str(ws_g.cell(r, 10).value),
            )
        flagged = []
        for st in STATIONS:
            g_s1, g_s2, g_s3, g_tot, g_stat = grid_vals[st]
            assert abs(g_s1 - s1_out[st]) <= 0.02, f"S1 {st}: golden={g_s1} vs ver={s1_out[st]:.4f}"
            assert abs(g_s2 - s2_out[st]) <= 0.02, f"S2 {st}: golden={g_s2} vs ver={s2_out[st]:.4f}"
            assert abs(g_s3 - s3_out[st]) <= 0.02, f"S3 {st}: golden={g_s3} vs ver={s3_out[st]:.4f}"
            tot_v = s1_out[st] + s2_out[st] + s3_out[st]
            stat_v = "FLAGGED" if tot_v >= LINE else "ROUTINE"
            assert abs(g_tot - tot_v) <= 0.05 and g_stat == stat_v, f"TOT {st}: golden=({g_tot},{g_stat}) vs ver=({tot_v:.2f},{stat_v})"
            if stat_v == "FLAGGED":
                flagged.append(st)
            print(f"  {st} ({stat_v:7s}): S1={s1_out[st]:6.2f}  S2={s2_out[st]:6.2f}  S3={s3_out[st]:6.2f}  TOT={tot_v:6.1f}")
        assert flagged == ["ALP-ALB", "ALP-BIN", "ALP-ENG", "ALP-REU"], flagged

        prs = Presentation(io.BytesIO(zg.read("ahmi_inspectorate_briefing_2027.pptx")))
        all_txt = " ".join(sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame)
        for tok in ("ALP-ALB", "ALP-BIN", "ALP-ENG", "ALP-REU", "ALP-KLO", "ALP-MAG", "ALP-SIM", "340.0"):
            assert tok in all_txt, f"PPTX missing {tok}"

    print("INDEPENDENT VERIFIER PASS: 21/21 channel figures and 4-station FLAGGED call verified from zips.")


if __name__ == "__main__":
    main()
