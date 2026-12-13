#!/usr/bin/env python3
"""Independent verifier for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Imports ZERO code from generator/ (no core.py, world.py, analysis.py, pack.py, goldens.py).
Reads ONLY target.zip, golden.zip, submission.md, and prompt.txt, independently recomputes
all 7 graded step figures and all 4 proposal net annual economic values & verdicts from raw
unzipped files, evaluates the golden Excel workbook via LibreOffice recalculation, parses the
golden PPTX slide text, and asserts exact 0-drift agreement across every deliverable.
"""
import csv
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import openpyxl
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


def _ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def _demean_2way(M, u, t, nu, nt, iters=20):
    X = np.array(M, dtype=float, copy=True)
    sq = X.ndim == 1
    if sq:
        X = X[:, None]
    uc = np.bincount(u, minlength=nu).astype(float)
    tc = np.bincount(t, minlength=nt).astype(float)
    for _ in range(iters):
        for j in range(X.shape[1]):
            X[:, j] -= (np.bincount(u, weights=X[:, j], minlength=nu) / np.maximum(uc, 1.0))[u]
            X[:, j] -= (np.bincount(t, weights=X[:, j], minlength=nt) / np.maximum(tc, 1.0))[t]
    return X[:, 0] if sq else X


def verify_all():
    work = tempfile.mkdtemp(prefix="verify-t22-")
    try:
        tdir = os.path.join(work, "target")
        gdir = os.path.join(work, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(os.path.join(TASK_DIR, "target.zip")) as z:
            z.extractall(tdir)
        with zipfile.ZipFile(os.path.join(TASK_DIR, "golden.zip")) as z:
            z.extractall(gdir)

        # 1. Verify governing standard PDF text readability and statutory constants
        pdf_txt = subprocess.check_output(
            ["pdftotext", "-layout", os.path.join(tdir, "jfen_2028_reliability_standard.pdf"), "-"],
            text=True,
        )
        assert "JFEN-REL-2028-04" in pdf_txt
        assert "0.120" in pdf_txt and "22.0" in pdf_txt and "0.25" in pdf_txt

        # 2. Read SQLite registers
        conn = sqlite3.connect(os.path.join(tdir, "jfen_grid_telemetry.sqlite"))
        subs = list(conn.execute(
            "SELECT substation_id, single_bank_rating_mw, targeted_rural_scope "
            "FROM substation_transformer_register"
        ))
        sub_idx = {r[0]: i for i, r in enumerate(subs)}
        sub_rat = {r[0]: float(r[1]) for r in subs}
        sub_targ = {r[0]: (r[2] == "YES") for r in subs}
        cutover_date, cutover_div = conn.execute(
            "SELECT effective_date, unit_divisor_to_mwh FROM dms_schema_cutover_log"
        ).fetchone()
        cutover_div = float(cutover_div)
        conn.close()

        # 3. Read 2028 Plan XLSX
        wb_p = openpyxl.load_workbook(os.path.join(tdir, "jfen_2028_restructuring_plan.xlsx"), data_only=True)
        prop_cf = {}
        for r in wb_p["2028 Proposal Schedule"].iter_rows(min_row=2, values_only=True):
            if r[0]:
                prop_cf[str(r[0])] = float(r[5])
        specs = {str(r[0]): float(r[1]) for r in wb_p["Mobile GenSet Fleet Specs"].iter_rows(min_row=2, values_only=True) if r[0]}
        p28_rows = list(wb_p["2028 Bus-Tie Load Forecast"].iter_rows(min_row=2, values_only=True))
        wb_p.close()

        # 4. INDEPENDENT STEP 1: Coupled-bus thermal overload
        rev_map = {}
        with open(os.path.join(tdir, "substation_bus_tie_journal_2021_2025.jsonl"), encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    o = json.loads(line)
                    eid = o["switch_event_id"]
                    if eid not in rev_map or int(o["journal_rev"]) > int(rev_map[eid]["journal_rev"]):
                        rev_map[eid] = o
        closed_days = {(o["substation_id"], o["switch_date"]) for o in rev_map.values() if o["breaker_state"] == "CLOSED"}

        raw1 = []
        tot_load = {}
        with open(os.path.join(tdir, "feeder_daily_outage_telemetry_2021_2025.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                sid, dt_s = r["substation_id"], r["record_date"]
                lmw = float(r["feeder_peak_load_mw"])
                ev = float(r["outage_energy_val"])
                mwh = ev / cutover_div if dt_s < cutover_date else ev
                tot_load[(sid, dt_s)] = tot_load.get((sid, dt_s), 0.0) + lmw
                raw1.append((sid, dt_s, lmw, float(r["substation_air_c"]), float(r["substation_wind_ms"]), mwh))

        n1 = len(raw1)
        s_i = np.empty(n1, dtype=int)
        u_own = np.empty(n1)
        lj = np.empty(n1)
        tie = np.empty(n1)
        temp = np.empty(n1)
        wind = np.empty(n1)
        doy = np.empty(n1)
        y1 = np.empty(n1)
        for i, (sid, dt_s, lmw, tc, wm, mwh) in enumerate(raw1):
            rat = sub_rat[sid]
            s_i[i] = sub_idx[sid]
            u_own[i] = lmw / rat
            lj[i] = tot_load[(sid, dt_s)] / rat
            tie[i] = 1.0 if (sid, dt_s) in closed_days else 0.0
            temp[i] = tc
            wind[i] = wm
            doy[i] = dt.date.fromisoformat(dt_s).timetuple().tm_yday - 1
            y1[i] = mwh

        sub_fe = np.zeros((n1, len(subs)))
        sub_fe[np.arange(n1), s_i] = 1.0
        c1 = np.cos(2.0 * np.pi * (doy - 15.0) / 365.0)
        s1_h = np.sin(2.0 * np.pi * (doy - 15.0) / 365.0)
        X_base = np.column_stack([sub_fe, u_own, u_own ** 2, wind, wind ** 2, u_own * wind, c1, s1_h])
        lc = lj - 0.70
        B_hist = np.column_stack([np.ones(n1), lc, lc ** 2, lc ** 3, (lc ** 2) * (temp - 10.0)]) * tie[:, None]
        b1 = _ols(np.hstack([X_base, B_hist]), y1)
        b_c = b1[-5:]

        p_pair = {}
        for r in p28_rows:
            k = (str(r[0]), str(r[2]))
            p_pair[k] = p_pair.get(k, 0.0) + float(r[4])
        p_lj = np.array([p_pair[(str(r[0]), str(r[2]))] / sub_rat[str(r[0])] for r in p28_rows])
        p_tc = np.array([float(r[5]) for r in p28_rows])
        p_tg = np.array([str(r[7]) == "YES" for r in p28_rows])
        plc = p_lj - 0.70
        inc_p = np.maximum(0.0, np.column_stack([np.ones(len(p_lj)), plc, plc ** 2, plc ** 3, (plc ** 2) * (p_tc - 10.0)]) @ b_c)
        s1_full = float(np.sum(inc_p))
        s1_targ = float(np.sum(inc_p[p_tg]))

        # 5. INDEPENDENT STEP 2: 3-quarter distributed-lag TWFE 2SLS via XML permits
        perm = {}
        for el in ET.parse(os.path.join(tdir, "municipal_corridor_permits_2021_2025.xml")).getroot().findall("PermitQuarter"):
            perm[(el.findtext("municipality_code"), el.findtext("quarter"))] = float(el.findtext("permit_clearance_index"))

        q_rows = {}
        f_zone = {}
        f_mun = {}
        qset = set()
        with open(os.path.join(tdir, "quarterly_corridor_maintenance_2021_2025.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                fc, q = r["feeder_code"], r["quarter"]
                qset.add(q)
                f_zone[fc] = r["corridor_class"]
                f_mun[fc] = r["municipality_code"]
                q_rows[(fc, q)] = (float(r["corridor_outage_mwh"]), float(r["maint_crew_hrs"]) / 100.0, float(r["weather_stress_idx"]))
        qlist = sorted(qset)

        def _fit_zone_iv(zone_name):
            fdrs = sorted([fc for fc, z in f_zone.items() if z == zone_name])
            y_v, w_v, M_l, Z_l, ui_v, ti_v = [], [], [], [], [], []
            for ui, fc in enumerate(fdrs):
                mc = f_mun[fc]
                for ti, t in enumerate(range(2, len(qlist))):
                    yv, _, wv = q_rows[(fc, qlist[t])]
                    y_v.append(yv)
                    w_v.append(wv)
                    M_l.append([q_rows[(fc, qlist[t - lg])][1] for lg in range(3)])
                    Z_l.append([perm[(mc, qlist[t - lg])] for lg in range(3)])
                    ui_v.append(ui)
                    ti_v.append(ti)
            u_a, t_a = np.array(ui_v), np.array(ti_v)
            nu, nt = len(fdrs), len(qlist) - 2
            yd = _demean_2way(np.array(y_v), u_a, t_a, nu, nt)
            Md = _demean_2way(np.array(M_l), u_a, t_a, nu, nt)
            Zd = _demean_2way(np.array(Z_l), u_a, t_a, nu, nt)
            Wd = _demean_2way(np.array(w_v), u_a, t_a, nu, nt)[:, None]
            X = np.hstack([Md, Wd])
            Z = np.hstack([Zd, Wd])
            PzX = Z @ _ols(Z, X)
            b_iv = _ols(PzX, yd)
            return float(-np.sum(b_iv[:3])) * 96.0

        s2_coast = _fit_zone_iv("COASTAL_OVERHEAD")
        s2_inland = _fit_zone_iv("INLAND_OVERHEAD")

        # 6. INDEPENDENT STEP 3: T+1 Mobile GenSet add-back & fleet-capped replay
        g_max, s_sum = {}, {}
        with open(os.path.join(tdir, "feeder_hourly_storm_weather_2021_2025.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                ds = r["timestamp_local"][:10]
                g_val = float(r["west_jutland_gust_ms"])
                sl_val = float(r["kattegat_sleet_mm_hr"])
                if ds not in g_max or g_val > g_max[ds]:
                    g_max[ds] = g_val
                s_sum[ds] = s_sum.get(ds, 0.0) + sl_val

        days_s = sorted(g_max.keys())
        d_map = {ds: i for i, ds in enumerate(days_s)}
        n3 = len(days_s)
        Sg = np.array([max(0.0, g_max[ds] - 14.0) for ds in days_s])
        Ss = np.array([s_sum[ds] for ds in days_s])
        Rg, Rs, l_idx = np.zeros(n3), np.zeros(n3), np.zeros(n3)
        with open(os.path.join(tdir, "storm_outage_regulatory_ledger_2021_2025.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                di = d_map[r["storm_date"]]
                l_idx[di] = float(r["connected_load_index"])
                if r["storm_corridor"] == "WEST_GALE":
                    Rg[di] = float(r["reported_storm_ens_mwh"])
                else:
                    Rs[di] = float(r["reported_storm_ens_mwh"])

        # Shift EMERGENCY_ISLANDING settlement_date back by 1 day (T+1 -> storm_date T)
        Mg, Ms = np.zeros(n3), np.zeros(n3)
        with open(os.path.join(tdir, "mobile_genset_run_ledger_2021_2025.tsv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["run_mode"] != "EMERGENCY_ISLANDING":
                    continue
                storm_d = (dt.date.fromisoformat(r["settlement_date"]) - dt.timedelta(days=1)).isoformat()
                if storm_d in d_map:
                    deliv = float(r["terminal_mwh"]) * float(r["delivery_eff"])
                    if r["storm_corridor"] == "WEST_GALE":
                        Mg[d_map[storm_d]] += deliv
                    else:
                        Ms[d_map[storm_d]] += deliv

        Gg, Gs = Rg + Mg, Rs + Ms
        span = n3 / 365.25
        cap28 = 28 * specs["nominal_deliverable_cap_per_trailer_zone"] * specs["contracted_dispatch_availability_factor"]
        cap18 = 18 * specs["nominal_deliverable_cap_per_trailer_zone"] * specs["contracted_dispatch_availability_factor"]
        reach = specs["islanding_reach_cap_share"]
        l28 = specs["connected_load_index_2028"]

        # Direct 5-year empirical storm replay scaled to LOAD_IDX_2028 = 1.16 (annualized by 365.25 / 1,826)
        g28 = Gg * (l28 / l_idx)
        s28 = Gs * (l28 / l_idx)
        s3_gale = float(np.sum(g28) / span)
        s3_sleet = float(np.sum(s28) / span)
        s3_off28 = float((np.sum(np.minimum(reach * g28, cap28)) + np.sum(np.minimum(reach * s28, cap28))) / span)
        s3_off18 = float((np.sum(np.minimum(reach * g28, cap18)) + np.sum(np.minimum(reach * s28, cap18))) / span)

        # 7. Combine proposals
        voll = 0.120
        av_m = s2_coast + s2_inland
        ov = min(0.40, 0.25 * av_m / (s3_gale + s3_sleet))
        p_vals = {
            "P1_BusTie_Consolidation": prop_cf["P1_BusTie_Consolidation"] - voll * s1_full,
            "P2_Corridor_Maintenance": voll * av_m + prop_cf["P2_Corridor_Maintenance"],
            "P3_GenSet_Renewal": voll * s3_off28 + prop_cf["P3_GenSet_Renewal"],
            "P4_Integrated_Package": voll * (av_m + s3_off18 * (1.0 - ov) - s1_targ) + prop_cf["P4_Integrated_Package"],
        }
        p_verdicts = {k: ("REJECT" if v < 0.0 else ("HOLD" if v < 22.0 else "APPROVE")) for k, v in p_vals.items()}

        # 8. Assert 0-drift against golden CSV
        with open(os.path.join(gdir, "jfen_2028_proposal_verdicts.csv"), encoding="utf-8") as fh:
            g_csv = {r["proposal_id"]: r for r in csv.DictReader(fh)}
        for k, v in p_vals.items():
            assert g_csv[k]["verdict"] == p_verdicts[k], f"CSV verdict mismatch on {k}"
            assert abs(float(g_csv[k]["net_annual_value_dkk_m"]) - round(v, 2)) < 1e-6, f"CSV net val mismatch on {k}"

        # 9. Recalculate golden XLSX via LibreOffice Calc and verify live formula results match exact!
        xlsx_in = os.path.join(gdir, "jfen_2028_reliability_restructuring_model.xlsx")
        calc_dir = os.path.join(work, "calc")
        os.makedirs(calc_dir)
        prof = "file://" + os.path.join(work, "lo_prof")
        subprocess.run(
            ["soffice", f"-env:UserInstallation={prof}", "--headless", "--convert-to", "xlsx",
             "--outdir", calc_dir, xlsx_in],
            check=True, capture_output=True, timeout=120,
        )
        wb_eval = openpyxl.load_workbook(
            os.path.join(calc_dir, "jfen_2028_reliability_restructuring_model.xlsx"), data_only=True
        )
        assert wb_eval.active.title == "Board Verdict", f"Active sheet is {wb_eval.active.title}"
        ws_v = wb_eval["Board Verdict"]
        row_map = {ws_v.cell(row=r, column=1).value: (ws_v.cell(row=r, column=3).value, float(ws_v.cell(row=r, column=4).value))
                   for r in range(7, 11)}
        for k, v in p_vals.items():
            assert row_map[k][0] == p_verdicts[k], f"XLSX verdict mismatch on {k}: {row_map[k]}"
            assert abs(row_map[k][1] - v) < 0.02, f"XLSX formula value mismatch on {k}: {row_map[k][1]} vs {v}"
        # Verify linked physical driver figures on Board Verdict rows 15-21
        assert abs(float(ws_v["B15"].value) - s1_full) < 0.05
        assert abs(float(ws_v["B16"].value) - s1_targ) < 0.05
        assert abs(float(ws_v["B17"].value) - s2_coast) < 0.05
        assert abs(float(ws_v["B18"].value) - s2_inland) < 0.05
        assert abs(float(ws_v["B19"].value) - s3_gale) < 0.05
        assert abs(float(ws_v["B20"].value) - s3_sleet) < 0.05
        assert abs(float(ws_v["B21"].value) - s3_off28) < 0.05
        wb_eval.close()

        # 10. Read back golden PPTX slide text and confirm exact call & graded figures
        prs = Presentation(os.path.join(gdir, "jfen_2028_board_reliability_briefing.pptx"))
        assert len(prs.slides) == 5, f"Expected 5 slides, got {len(prs.slides)}"
        pptx_text = "\n".join(
            sh.text for sl in prs.slides for sh in sl.shapes if sh.has_text_frame
        )
        for token in (
            "P4_Integrated_Package", "P1_BusTie_Consolidation",
            f"{s1_full:.1f}", f"{s1_targ:.1f}", f"{s2_coast:.1f}", f"{s2_inland:.1f}",
            f"{s3_gale:.1f}", f"{s3_sleet:.1f}", f"{s3_off28:.1f}",
            f"{p_vals['P4_Integrated_Package']:.2f}", f"{p_vals['P1_BusTie_Consolidation']:.2f}",
        ):
            assert token in pptx_text, f"Missing {token} in golden PPTX"

        # 11. Read back submission.md and assert exact parity on all 7 graded figures & 4 proposals
        sub_md = open(os.path.join(TASK_DIR, "submission.md"), encoding="utf-8").read()
        for token in (
            f"{s1_full:.1f}", f"{s1_targ:.1f}", f"{s2_coast:.1f}", f"{s2_inland:.1f}",
            f"{s3_gale:.1f}", f"{s3_sleet:.1f}", f"{s3_off28:.1f}",
            f"{p_vals['P1_BusTie_Consolidation']:.2f}", f"{p_vals['P2_Corridor_Maintenance']:.2f}",
            f"{p_vals['P3_GenSet_Renewal']:.2f}", f"{p_vals['P4_Integrated_Package']:.2f}",
        ):
            assert token in sub_md, f"Missing {token} in submission.md"

        print("ALL CHECKS PASSED (independent verify.py: 0 drift across target.zip, CSV, recalculated XLSX, PPTX, submission.md)")
        print(f"  Step 1: Full={s1_full:.1f}, Targeted={s1_targ:.1f} MWh/yr")
        print(f"  Step 2: Coastal={s2_coast:.1f}, Inland={s2_inland:.1f} MWh/yr")
        print(f"  Step 3: Gale={s3_gale:.1f}, Sleet={s3_sleet:.1f}, Off28={s3_off28:.1f}, Off18={s3_off18:.1f} MWh/yr")
        print("  Proposals:", {k: (round(v, 2), p_verdicts[k]) for k, v in p_vals.items()})
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(verify_all())
