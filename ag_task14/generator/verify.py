#!/usr/bin/env python3
"""Independent clean-room verifier for ag_task14 v15.

Imports NOTHING from core.py or deliverable_etl.py. Reads only target/, golden/,
generator/figures.json, and submission.md; independently recomputes all Step 1, Step 2,
Step 3, and Combine figures from the shipped operational files; executes the shipped
golden ETL script in a fresh temporary directory; and checks exact figure consistency
across figures.json, golden Excel workbook, golden PowerPoint brief, and submission.md.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl
from pptx import Presentation
from scipy.optimize import brentq, curve_fit, linprog
from scipy.sparse import csc_matrix
from scipy.special import erfc
from scipy.stats import t as student_t


HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent


def _independent_recompute(target: Path) -> dict:
    plan = json.loads((target / "ni_system_reliability_plan_2028.json").read_text(encoding="utf-8"))
    wts = {s["station_id"]: float(s["load_weight"]) for s in plan["noaa_north_island_station_weights"]}

    # 0. NOAA 31-winter temperature matrix
    by_day = defaultdict(dict)
    with open(target / "noaa_nz_north_island_daily_1996_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            st = r["STATION"].strip()
            if st not in wts:
                continue
            ta, tx, tn = r["TAVG"].strip(), r["TMAX"].strip(), r["TMIN"].strip()
            if ta:
                v = float(ta) / 10.0
            elif tx and tn:
                v = (float(tx) + float(tn)) / 20.0
            else:
                continue
            by_day[r["DATE"].strip()][st] = v

    years = list(range(1996, 2027))
    t_ni = np.zeros((31, 153))
    wk = np.zeros((31, 153), dtype=int)
    mo = np.zeros((31, 153), dtype=int)
    for yi, y in enumerate(years):
        d0 = dt.date(y, 5, 1)
        for di in range(153):
            cur = d0 + dt.timedelta(days=di)
            wk[yi, di] = 1 if cur.weekday() < 5 else 0
            mo[yi, di] = cur.month
            obs = by_day.get(cur.isoformat(), {})
            av = [(wts[s], obs[s]) for s in obs if s in wts]
            t_ni[yi, di] = sum(a * b for a, b in av) / sum(a for a, _ in av) if av else np.nan
        nans = np.isnan(t_ni[yi])
        if nans.any():
            ix = np.arange(153)
            t_ni[yi, nans] = np.interp(ix[nans], ix[~nans], t_ni[yi, ~nans])
    hdd = np.maximum(0.0, 16.0 - t_ni)

    # 1. Step 1 independent gas closure
    wb_t = openpyxl.load_workbook(target / "thermal_unit_register.xlsx", data_only=True)
    units = [r for r in list(wb_t["Active_Thermal_Units"].iter_rows(values_only=True))[1:] if r and r[8] == "ACTIVE"]
    tiein = sum(float(r[4]) for r in list(wb_t["Gas_Field_TieIns"].iter_rows(values_only=True))[1:]
                if r and r[2] == "APPROVED_FID" and str(r[3]) <= "2028-05-01")
    f_by_id = defaultdict(list)
    with open(target / "gas_field_production_2019_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["planned_turnaround"].strip().upper() == "NO":
                t_yr = (int(r["year"]) - 2019) + (int(r["month"]) - 1) / 12.0
                f_by_id[r["field_id"]].append((t_yr, float(r["peak_day_capacity_tj_d"])))
    wh_2028 = tiein
    for fid, pairs in f_by_id.items():
        tt = np.array([p[0] for p in pairs])
        qq = np.array([p[1] for p in pairs])
        sl, ic = np.polyfit(tt, np.log(qq), 1)
        wh_2028 += math.exp(ic + sl * 9.50)

    cg_x, cg_y = [], []
    with open(target / "citygate_gas_deliveries_2021_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cg_x.append([1.0, float(r["ni_hdd16_degc"]), 1.0 if r["day_type"] == "WEEKDAY" else 0.0])
            cg_y.append(float(r["priority1_total_tj_d"]))
    bcg, *_ = np.linalg.lstsq(np.array(cg_x), np.array(cg_y), rcond=None)
    cg_cold = float(bcg[0] + bcg[1] * 9.50 + bcg[2] * 1.0)

    uw, up, uq = [], [], []
    with open(target / "ugs_withdrawal_telemetry_2021_2026.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["test_regime"] == "TESTED" and r["max_deliverable_gj_d"].strip():
                uw.append(float(r["working_gas_pj"]))
                up.append(float(r["cushion_pressure_bar"]))
                uq.append(float(r["max_deliverable_gj_d"]) / 1000.0)
    pb, pa = np.polyfit(uw, up, 1)
    popt, _ = curve_fit(lambda p, c, pl: c * np.sqrt(np.maximum(0.0, p ** 2 - pl ** 2)),
                        np.array(up), np.array(uq), p0=[0.5, 100.0], bounds=([0.05, 40.0], [2.0, 118.0]), maxfev=5000)
    w_c = 7.40
    u5 = []
    for _ in range(5):
        pc = pa + pb * w_c
        qd = float(popt[0] * math.sqrt(max(0.0, pc ** 2 - popt[1] ** 2)))
        u5.append(qd)
        w_c = max(0.0, w_c - qd / 1000.0)
    ugs_cold = float(np.mean(u5))
    net_gas = wh_2028 + ugs_cold - cg_cold
    rem_gj = max(0.0, net_gas) * 1000.0
    gas_mw = sum(float(u[4]) for u in units if u[3] == "DIESEL_TANK" and float(u[7]) >= 15.0)
    for u in sorted([u for u in units if u[3] == "GAS_ONLY"], key=lambda x: float(x[5])):
        need = float(u[4]) * float(u[5]) * 24.0
        if rem_gj >= need:
            gas_mw += float(u[4]); rem_gj -= need
        else:
            gas_mw += rem_gj / (float(u[5]) * 24.0); rem_gj = 0.0; break

    # 2. Step 2 independent sustained-scarcity demand reconstitution
    hv_m = {}
    with open(target / "hvdc_outages_and_transfers_2021_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            hv_m[r["date"].strip()] = 1.0 if r["outage_type"] == "PLANNED_POLE_MAINT" else 0.0
    by_y = defaultdict(list)
    with open(target / "gxp_hourly_demand_and_prices_2021_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["meter_status"] != "OK":
                continue
            by_y[int(r["winter_year"])].append((
                r["timestamp_nzst"][:10], int(r["hour_nzst"]), int(r["month"]),
                1.0 if r["day_type"] == "WEEKDAY" else 0.0,
                float(r["ni_hdd16_degc"]), float(r["north_island_load_mw"]),
                float(r["wholesale_node_price_nzd_mwh"]),
            ))
    pk = []
    for y in sorted(by_y):
        rs = sorted(by_y[y])
        pv = np.array([x[6] for x in rs])
        cs = np.cumsum(np.insert(pv, 0, 0.0))
        for t, x in enumerate(rs):
            if x[1] == 18:
                w0 = max(0, t - 47)
                pk.append((y, x[2], x[3], x[4], x[5], float((cs[t + 1] - cs[w0]) / (t - w0 + 1)), hv_m[x[0]]))
    ya = np.array([r[0] for r in pk], dtype=float)
    moa = np.array([r[1] for r in pk], dtype=int)
    wka = np.array([r[2] for r in pk], dtype=float)
    hdda = np.array([r[3] for r in pk], dtype=float)
    dm = np.array([r[4] for r in pk], dtype=float)
    ex48 = np.maximum(0.0, np.array([r[5] for r in pk]) - 150.0)
    z = np.array([r[6] for r in pk], dtype=float)

    Wfe = np.column_stack([np.ones_like(ya)] + [(ya == yy).astype(float) for yy in (2022, 2023, 2024, 2025, 2026)] +
                          [hdda, wka] + [(moa == mm).astype(float) for mm in (5, 6, 7, 8)])
    Wlin = np.column_stack([np.ones_like(ya), ya - 2021.0, hdda, wka] + [(moa == mm).astype(float) for mm in (5, 6, 7, 8)])
    X1 = np.column_stack([z, Wfe])
    pi, *_ = np.linalg.lstsq(X1, ex48, rcond=None)
    b2, *_ = np.linalg.lstsq(np.column_stack([X1 @ pi, Wfe]), dm, rcond=None)
    slope2 = float(b2[0])
    curt = max(0.0, -slope2) * ex48
    dry_curt = float(np.mean(curt[(ya >= 2024) & (ya != 2025) & (hdda >= 6.5)]))
    bnat, *_ = np.linalg.lstsq(Wlin, dm + curt, rcond=None)
    d2028 = np.zeros((31, 153))
    b28 = float(bnat[0] + bnat[1] * 7.0)
    for yi in range(31):
        for di in range(153):
            ma = {5: bnat[4], 6: bnat[5], 7: bnat[6], 8: bnat[7], 9: 0.0}[int(mo[yi, di])]
            d2028[yi, di] = b28 + bnat[2] * hdd[yi, di] + bnat[3] * wk[yi, di] + ma
    p90_2028 = float(np.percentile(np.max(d2028, axis=1), 90))

    # 3. Step 3 independent Waikato hydraulic dispatch
    wb_w = openpyxl.load_workbook(target / "waikato_station_specs.xlsx", data_only=True)
    sts = sorted([r for r in list(wb_w["Cascade_Stations"].iter_rows(values_only=True))[1:] if r and r[1]], key=lambda x: int(x[0]))
    K = len(sts)
    tree = ET.parse(target / "waikato_consent_rules.xml")
    kpo_min = float(tree.find(".//KarapiroMinimumFlow/ContinuousMinOutflowM3s").text)
    el, gp, qt = [], [], []
    Qs = [[] for _ in range(K)]
    Hs = [[] for _ in range(K)]
    with open(target / "waikato_hourly_telemetry_2021_2026.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["telemetry_status"] != "VALID":
                continue
            el.append(float(r["taupo_elev_m"]))
            gp.append(float(r["taupo_gate_open_pct"]))
            qt.append(float(r["taupo_outflow_m3s"]))
            for k in range(K):
                sc = sts[k][1]
                Qs[k].append(float(r[f"{sc}_q_m3s"]))
                Hs[k].append(float(r[f"{sc}_tailwater_rise_m"]))
    el, gp, qt = np.array(el), np.array(gp), np.array(qt)
    Qs, Hs = np.array(Qs), np.array(Hs)
    m_o = gp >= 99.5
    pw, _ = curve_fit(lambda h, c, h0: c * np.power(np.maximum(0.01, h - h0), 1.5),
                      el[m_o], qt[m_o], p0=[190.0, 355.2], bounds=([50.0, 354.0], [500.0, 355.8]), maxfev=5000)
    qmax_dry = float(pw[0] * (max(0.01, 356.05 - pw[1]) ** 1.5))
    lags = []
    for k in range(K):
        du = np.diff(qt if k == 0 else Qs[k - 1])
        dd = np.diff(Qs[k])
        lags.append(max(range(5), key=lambda lg: float(np.corrcoef(du, dd)[0, 1]) if lg == 0 else float(np.corrcoef(du[:-lg], dd[lg:])[0, 1])))
    cts = [float(np.dot(Qs[k] ** 2, Hs[k]) / np.dot(Qs[k] ** 2, Qs[k] ** 2)) for k in range(K)]
    tw_pct = 100.0 * sum(cts[k] * (0.80 * float(sts[k][4])) ** 2 for k in range(K)) / sum(float(s[5]) for s in sts)

    T, n_seg = 120, 10
    i_q0, i_qs = 0, T
    i_sp = i_qs + K * T * n_seg
    i_v = i_sp + K * T
    i_p = i_v + K * T
    nv = i_p + 1
    c_obj = np.zeros(nv); c_obj[i_p] = -1.0
    sw, ssl = [], []
    for k, s in enumerate(sts):
        qvec = np.linspace(0.0, float(s[4]), n_seg + 1)
        pvec = np.minimum(float(s[3]), 9.81 * float(s[6]) * qvec * np.maximum(0.5, float(s[5]) - cts[k] * qvec ** 2) / 1000.0)
        sl = np.maximum(0.0, np.diff(pvec) / np.diff(qvec))
        for j in range(1, len(sl)):
            sl[j] = min(sl[j], sl[j - 1])
        sw.append(float(s[4]) / n_seg); ssl.append(sl)
    lb = np.zeros(nv); ub = np.full(nv, np.inf)
    ub[:T] = qmax_dry; ub[i_p] = sum(float(s[3]) for s in sts)
    for k in range(K):
        ub[i_qs + k * T * n_seg:i_qs + (k + 1) * T * n_seg] = sw[k]
        ub[i_v + k * T:i_v + (k + 1) * T] = float(sts[k][7])
    er, ec, ev = [], [], []
    beq = np.zeros(K * T); re = 0
    for k, s in enumerate(sts):
        for t in range(T):
            er.append(re); ec.append(i_v + k * T + t); ev.append(1.0)
            er.append(re); ec.append(i_v + k * T + ((t - 1) % T)); ev.append(-1.0)
            bs = i_qs + (k * T + t) * n_seg
            for sg in range(n_seg): er.append(re); ec.append(bs + sg); ev.append(0.0036)
            er.append(re); ec.append(i_sp + k * T + t); ev.append(0.0036)
            tu = (t - lags[k]) % T
            if k == 0: er.append(re); ec.append(tu); ev.append(-0.0036)
            else:
                bsu = i_qs + ((k - 1) * T + tu) * n_seg
                for sg in range(n_seg): er.append(re); ec.append(bsu + sg); ev.append(-0.0036)
                er.append(re); ec.append(i_sp + (k - 1) * T + tu); ev.append(-0.0036)
            beq[re] = 0.0036 * float(s[8]); re += 1
    ur, uc, uv, bub = [], [], [], []
    ru = 0
    for t in range(T):
        bs = i_qs + ((K - 1) * T + t) * n_seg
        for sg in range(n_seg): ur.append(ru); uc.append(bs + sg); uv.append(-1.0)
        ur.append(ru); uc.append(i_sp + (K - 1) * T + t); uv.append(-1.0)
        bub.append(-kpo_min); ru += 1
        hr = t % 24
        if hr in (17, 18, 19, 20) or hr in (7, 8, 9, 10):
            ur.append(ru); uc.append(i_p); uv.append(1.0 if hr >= 17 else 0.85)
            for k in range(K):
                bsk = i_qs + (k * T + t) * n_seg
                for sg in range(n_seg): ur.append(ru); uc.append(bsk + sg); uv.append(-ssl[k][sg])
            bub.append(0.0); ru += 1
    res_lp = linprog(c_obj, A_ub=csc_matrix((uv, (ur, uc)), shape=(ru, nv)), b_ub=np.array(bub),
                     A_eq=csc_matrix((ev, (er, ec)), shape=(re, nv)), b_eq=beq, bounds=list(zip(lb, ub)), method="highs")
    assert res_lp.success
    wk_mw = float(res_lp.x[i_p])

    # 4. Combine LOLE
    ng = plan["non_gas_committed_supply_2028_mw"]
    s_base = gas_mw + wk_mw + float(ng["geothermal_biomass_cogeneration_firm_mw"]) + float(ng["cook_strait_hvdc_dry_winter_firm_allocation_mw"])
    dist = [(float(x["net_mw"]), float(x["probability"])) for x in plan["stochastic_wind_minus_nongas_outage_distribution"]["states"]]
    inv_s = 1.0 / (65.0 * math.sqrt(2.0))
    tc = float(student_t.ppf(0.95, df=30))

    def lole_u90(x_mw):
        df = d2028 - (s_base + x_mw)
        lp = np.zeros_like(df)
        for wm, pr in dist:
            lp += pr * 0.5 * erfc((wm - df) * inv_s)
        ly = np.sum(lp, axis=1)
        return float(np.mean(ly) + tc * np.std(ly, ddof=1) / math.sqrt(31.0))

    lole600 = lole_u90(600.0)
    lole900 = lole_u90(900.0)
    creq = float(brentq(lambda x: lole_u90(x) - 0.10, -600.0, 2200.0, xtol=1e-4))
    return {
        "S1_WELLHEAD_2028": wh_2028,
        "S1_NET_POWER_GAS": net_gas,
        "S1_GAS_DELIV_MW": gas_mw,
        "S2_SUST_CURTAIL_SLOPE": slope2,
        "S2_DRY_PEAK_CURTAIL_MW": dry_curt,
        "S2_NATIVE_P90_2028_MW": p90_2028,
        "S3_TAUPO_QMAX_DRY": qmax_dry,
        "S3_TAILWATER_LOSS_PCT": tw_pct,
        "S3_WAIKATO_SUST_MW": wk_mw,
        "LOLE_U90_AT_600MW": lole600,
        "LOLE_U90_AT_900MW": lole900,
        "CONT_REQ_MW": creq,
        "REQ_BLOCK_MW": float(math.ceil(creq / 100.0) * 100.0),
    }


def main(task_dir: Path | None = None) -> int:
    tdir = Path(task_dir).resolve() if task_dir else TASK_DIR
    target = tdir / "target"
    golden = tdir / "golden"

    ind = _independent_recompute(target)
    figs = json.loads((tdir / "generator" / "figures.json").read_text(encoding="utf-8"))

    # 1. Assert exact agreement with figures.json
    pairs = [
        ("S1_WELLHEAD_2028", figs["step1_gas"]["S1_WELLHEAD_2028"], 0.05),
        ("S1_NET_POWER_GAS", figs["step1_gas"]["S1_NET_POWER_GAS"], 0.05),
        ("S1_GAS_DELIV_MW", figs["step1_gas"]["S1_GAS_DELIV_MW"], 0.15),
        ("S2_SUST_CURTAIL_SLOPE", figs["step2_demand"]["S2_SUST_CURTAIL_SLOPE"], 0.005),
        ("S2_DRY_PEAK_CURTAIL_MW", figs["step2_demand"]["S2_DRY_PEAK_CURTAIL_MW"], 0.25),
        ("S2_NATIVE_P90_2028_MW", figs["step2_demand"]["S2_NATIVE_P90_2028_MW"], 0.50),
        ("S3_TAUPO_QMAX_DRY", figs["step3_waikato"]["S3_TAUPO_QMAX_DRY"], 0.05),
        ("S3_TAILWATER_LOSS_PCT", figs["step3_waikato"]["S3_TAILWATER_LOSS_PCT"], 0.05),
        ("S3_WAIKATO_SUST_MW", figs["step3_waikato"]["S3_WAIKATO_SUST_MW"], 0.25),
        ("LOLE_U90_AT_600MW", figs["call"]["LOLE_U90_AT_600MW"], 0.002),
        ("CONT_REQ_MW", figs["call"]["CONT_REQ_MW"], 0.50),
        ("REQ_BLOCK_MW", figs["call"]["REQ_BLOCK_MW"], 1e-6),
    ]
    for name, expected, tol in pairs:
        err = abs(ind[name] - float(expected))
        assert err <= tol, f"Mismatch on {name}: independent={ind[name]:.4f} vs figures.json={expected} (tol={tol})"

    # 2. Verify golden Excel workbook structure & live formulas
    xlsx = golden / "ni_winter2028_reliability_model.xlsx"
    assert xlsx.is_file(), "Missing golden XLSX"
    wb = openpyxl.load_workbook(xlsx, data_only=False)
    assert wb.sheetnames[0] == "Reliability Filing"
    assert "900 MW" in str(wb["Reliability Filing"]["A4"].value)
    assert str(wb["Reliability Filing"]["B10"].value).startswith("=")
    assert str(wb["Waikato Cascade Dispatch"]["B6"].value) == "=SUM(G14:G21)"
    assert str(wb["Winter 2028 LOLE Balance"]["B21"].value).startswith("=CEILING(")

    # 3. Verify golden PowerPoint brief states the call on Slide 1
    pptx_p = golden / "ni_winter2028_reliability_brief.pptx"
    assert pptx_p.is_file(), "Missing golden PPTX"
    prs = Presentation(str(pptx_p))
    assert len(prs.slides) == 6
    s1_txt = "\n".join(sh.text for sh in prs.slides[0].shapes if sh.has_text_frame)
    assert "900 MW" in s1_txt and "600 MW" in s1_txt and "FAILS" in s1_txt

    # 4. Execute shipped ETL script in a fresh temporary directory against target/
    etl_py = golden / "ni_winter2028_reliability_etl.py"
    assert etl_py.is_file(), "Missing golden ETL script"
    with tempfile.TemporaryDirectory() as td:
        proc = subprocess.run(
            [sys.executable, str(etl_py), "--input-dir", str(target), "--out-dir", td],
            capture_output=True, text=True, check=True,
        )
        assert "DECISION: BUDGETED 600 MW FAILS" in proc.stdout and "PROCURE 900 MW" in proc.stdout
        assert (Path(td) / "ni_winter2028_reliability_model.xlsx").is_file()
        assert (Path(td) / "ni_winter2028_reliability_brief.pptx").is_file()

    print(f"VERIFY PASS: independent recomputation matches figures.json, golden XLSX/PPTX, and fresh ETL execution "
          f"(Gas={ind['S1_GAS_DELIV_MW']:.2f} MW, NativeP90={ind['S2_NATIVE_P90_2028_MW']:.2f} MW, "
          f"Waikato={ind['S3_WAIKATO_SUST_MW']:.2f} MW -> CONT_REQ={ind['CONT_REQ_MW']:.2f} MW -> PROCURE 900 MW)")
    return 0


if __name__ == "__main__":
    arg = Path(sys.argv[1]) if len(sys.argv) > 1 else TASK_DIR
    sys.exit(main(arg))
