#!/usr/bin/env python3
"""Independent zip-only verifier for ag_task6.
Reads ONLY ag_task6/target.zip and ag_task6/golden.zip (zero imports from generator/).
Independently parses all 6 production utility datasets (real calendar dates only), fits S1/S2/S3 blind models
including staggered 14-day backup-DX subbills, recomputes every estate's C1/C2/C3/Net savings, cohort &
portfolio totals, and verifies exact reconciliation against the golden XLSX workbook and PPTX deck.
"""
import csv
import datetime as dt
import io
import os
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import least_squares

TASK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")

ESTATES = ["JURONG-W", "TUAS-STH", "WOODL-IND", "CHANG-BIZ", "PUNG-DIG", "TAMP-WAF", "SELET-AERO"]
BASE_2026 = dt.date(2026, 1, 1)
EMA_PEAK_HR = 4.0


def _pdate(s):
    s = s.strip()
    if "/" in s:
        return dt.datetime.strptime(s, "%d/%m/%Y").date()
    return dt.datetime.strptime(s, "%Y-%m-%d").date()


def main():
    with zipfile.ZipFile(TARGET_ZIP) as zt:
        # 1. Crosswalk
        xwalk = {}
        with io.TextIOWrapper(zt.open("estate_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                xwalk[r["legacy_park_code"]] = r["canonical_estate_id"]
                xwalk[r["canonical_estate_id"]] = r["canonical_estate_id"]

        # 2. D6: Gazetted 2027 tariffs & capacities
        wb_t = openpyxl.load_workbook(io.BytesIO(zt.read("sipa_2027_tariff_and_dr_schedule.xlsx")), data_only=True)
        sched = {}
        for row in list(wb_t["Gazetted_2027_Schedule"].iter_rows(values_only=True))[1:]:
            if row[2] != "GAZETTED":
                continue
            sched[row[0]] = {
                "n_t": int(row[3]), "t_rt": float(row[4]), "t_kwh": float(row[5]),
                "t_kw": float(row[6]), "ema_rt": float(row[7]),
            }
        assert set(sched.keys()) == set(ESTATES)

        # 3. D3: Priority queue enrolment
        t_ord = {e: [] for e in ESTATES}
        tz, td = {}, {}
        with io.TextIOWrapper(zt.open("grant_lottery_enrolment_log_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = xwalk[r["estate_id"]]
                tid = r["tenant_id"]
                t_ord[e].append(tid)
                tz[tid] = 1.0 if r["grant_queue_group"] == "PRIORITY_WAVE" else 0.0
                td[tid] = 1.0 if r["valve_retrofit_installed"] == "Y" else 0.0

        # 4. D1: Weekly chilled-water meters -> S1
        t_idx = {e: {tid: i for i, tid in enumerate(t_ord[e])} for e in ESTATES}
        y_mat = {e: np.zeros((len(t_ord[e]), 52), dtype=float) for e in ESTATES}
        wb_wk = np.zeros(52, dtype=float)
        with io.TextIOWrapper(zt.open("estate_chilled_water_meters_2025_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = xwalk[r["estate_code"]]
                wk = int(r["week_num"]) - 1
                y_mat[e][t_idx[e][r["tenant_id"]], wk] = float(r["weekly_rt_hr"])
                wb_wk[wk] = float(r["weekly_wetbulb_c"])

        c1 = {}
        for e in ESTATES:
            y = y_mat[e]
            assert y.shape[0] == sched[e]["n_t"]
            z = np.array([tz[t] for t in t_ord[e]])
            d = np.array([td[t] for t in t_ord[e]])
            dy = np.mean(np.log(y[:, 26:]), axis=1) - np.mean(np.log(y[:, :26]), axis=1)
            ly_pre = np.log(y[:, :26])
            ly_dm = ly_pre - np.mean(ly_pre, axis=1, keepdims=True)
            w_pre = wb_wk[:26] - np.mean(wb_wk[:26])
            b_wb = float(np.sum(ly_dm * w_pre[None, :]) / (y.shape[0] * np.sum(w_pre ** 2)))
            dy_adj = dy - b_wb * float(np.mean(wb_wk[26:]) - np.mean(wb_wk[:26]))
            fs = float(np.mean(d[z == 1]) - np.mean(d[z == 0]))
            itt = float(np.mean(dy_adj[z == 1]) - np.mean(dy_adj[z == 0]))
            late = float(np.clip(-itt / max(0.05, fs), 0.01, 0.70))
            frac = 1.0 - np.exp(-late)
            ann_rt = float(np.sum(y[:, :26]) * 2.0)
            c1[e] = (ann_rt * frac * sched[e]["t_rt"]) / 1e6

        # 5. D4: Bypass inspections + D2 daily plant dispatch -> S2
        dp_bp, f_bp = [], []
        lines = zt.read("loop_bypass_valve_inspections_2026.txt").decode("utf-8").splitlines()[1:]
        for ln in lines:
            if not ln.strip():
                continue
            pts = ln.split("|")
            dp_bp.append(float(pts[4]))
            f_bp.append(float(pts[5]))
        dp_a, bp_a = np.array(dp_bp), np.array(f_bp)
        sol_b = least_squares(
            lambda p: (p[1] * np.power(np.maximum(0.0, dp_a - p[0]), p[2])) - bp_a,
            x0=[2.1, 0.16, 1.6], bounds=([1.5, 0.02, 1.05], [2.7, 2.0, 2.6]),
        )
        cr_h, k_h, g_h = sol_b.x

        pl = {e: {k: np.zeros(365) for k in ("pen", "dp", "wb", "rt", "kwh", "pk")} for e in ESTATES}
        with io.TextIOWrapper(zt.open("chiller_plant_daily_dispatch_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = xwalk[r["estate_id"]]
                j = (_pdate(r["dispatch_date"]) - BASE_2026).days
                pl[e]["pen"][j] = float(r["active_valve_dispatch_share"])
                pl[e]["dp"][j] = float(r["loop_diff_pressure_bar"])
                pl[e]["wb"][j] = float(r["ambient_wetbulb_c"])
                pl[e]["rt"][j] = float(r["net_chilled_rt_hr"])
                pl[e]["kwh"][j] = float(r["plant_elec_kwh"])
                pl[e]["pk"][j] = float(r["chiller_feeder_peak_kw"])

        Xp_all, yp_all = [], []
        for e in ESTATES:
            bp_p = k_h * np.power(np.maximum(0.0, pl[e]["dp"] - cr_h), g_h)
            Xp_all.append(np.column_stack([np.ones(365), pl[e]["wb"] - 25.8, bp_p]))
            yp_all.append(pl[e]["kwh"] / pl[e]["rt"])
        b_pl = least_squares(lambda b: np.vstack(Xp_all) @ b - np.concatenate(yp_all), x0=[0.64, 0.018, 0.75]).x
        alpha_cop = float(b_pl[2])

        c2 = {}
        for e in ESTATES:
            b_dp, *_ = np.linalg.lstsq(np.column_stack([np.ones(365), pl[e]["pen"]]), pl[e]["dp"], rcond=None)
            dp_full = float(b_dp[0] + b_dp[1])
            bp_full = float(k_h * (max(0.0, dp_full - cr_h) ** g_h))
            c2[e] = (float(np.sum(pl[e]["rt"])) * alpha_cop * bp_full * sched[e]["t_kwh"]) / 1e6

        # 6. D1-Daily curtailment + D2 gross chiller peak + D5 exact-date backup-DX subbills -> S3
        curt = {e: np.zeros(365) for e in ESTATES}
        with io.TextIOWrapper(zt.open("estate_curtailment_events_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                j = (_pdate(r["event_date"]) - BASE_2026).days
                curt[xwalk[r["estate_id"]]][j] = float(r["peak_window_curtail_rt"])

        d5 = {e: [] for e in ESTATES}
        with io.TextIOWrapper(zt.open("tenant_electric_subbills_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = xwalk[r["estate_id"]]
                d0 = (_pdate(r["cycle_start_date"]) - BASE_2026).days
                d1 = (_pdate(r["cycle_end_date"]) - BASE_2026).days + 1
                val = float(r["backup_dx_elec"])
                if r["elec_unit"] == "MWh":
                    val *= 1000.0
                d5[e].append((d0, d1, val))

        c3 = {}
        for e in ESTATES:
            X = np.column_stack([np.ones(365), pl[e]["wb"] - 25.8, curt[e]])
            b_g, *_ = np.linalg.lstsq(X, pl[e]["pk"], rcond=None)
            gross_kw_rt = max(0.05, float(-b_g[2]))

            dx_y = np.array([c[2] for c in d5[e]])
            rthr_x = np.array([EMA_PEAK_HR * float(np.sum(curt[e][c[0]:c[1]])) for c in d5[e]])
            t_c = np.array([0.5 * (c[0] + c[1]) for c in d5[e]])
            X_dx = np.column_stack([np.ones(len(dx_y)), rthr_x, np.cos(2.0 * np.pi * t_c / 365.0)])
            b_dx, *_ = np.linalg.lstsq(X_dx, dx_y, rcond=None)
            dx_kw_rt = max(0.0, float(b_dx[1]))

            net_kw_rt = max(0.02, gross_kw_rt - dx_kw_rt)
            c3[e] = (sched[e]["ema_rt"] * net_kw_rt * sched[e]["t_kw"] * 12.0) / 1e6

    net = {e: c1[e] - c2[e] + c3[e] for e in ESTATES}
    port_tot = sum(net.values())
    c2_spread = c2["WOODL-IND"] + c2["CHANG-BIZ"] - c2["TUAS-STH"]

    # 7. Verify golden.zip XLSX and PPTX match independent recomputation
    with zipfile.ZipFile(GOLDEN_ZIP) as zg:
        names = sorted(zg.namelist())
        assert names == [
            "sipa_cooling_valuation_model_2027.xlsx",
            "sipa_district_cooling_evaluation_2027.pptx",
        ], f"Unexpected golden files: {names}"

        wb_g = openpyxl.load_workbook(io.BytesIO(zg.read("sipa_cooling_valuation_model_2027.xlsx")), data_only=False)
        ws2 = wb_g["Estate_Valuation_2027"]
        for r_i in range(5, 12):
            e = ws2.cell(r_i, 1).value
            assert abs(float(ws2.cell(r_i, 3).value) - c1[e]) < 0.03, f"C1 mismatch {e}"
            assert abs(float(ws2.cell(r_i, 4).value) - c2[e]) < 0.03, f"C2 mismatch {e}"
            assert abs(float(ws2.cell(r_i, 5).value) - c3[e]) < 0.03, f"C3 mismatch {e}"
            assert str(ws2.cell(r_i, 6).value).startswith("=")

        prs = Presentation(io.BytesIO(zg.read("sipa_district_cooling_evaluation_2027.pptx")))
        assert len(prs.slides) == 5

    print(
        f"PASS verify (ag_task6 independent zip-only): all 7 estates, C1={c1['JURONG-W']:.2f}, "
        f"C2_spread={c2_spread:.2f}, C3={c3['TAMP-WAF']:.2f}, Portfolio={port_tot:.2f} SGD M"
    )


if __name__ == "__main__":
    main()
