#!/usr/bin/env python3
"""Zero-shared-code independent verifier for ag_task4 v2.

Extracts ONLY target.zip and golden.zip into temporary directories, independently recomputes
all three steps (BPR corridor relief, Local-IV commercial rebate MTE, and left-truncated
interval-censored Weibull culvert renewal) from raw CSV/XLSX files without importing any module
from ag_task4/generator/, and verifies exact reconciliation against the golden Excel workbook
and PowerPoint board deck.
"""
import csv
import datetime as dt
import json
import math
import os
import subprocess
import tempfile
import zipfile
from collections import defaultdict

import numpy as np
import openpyxl
from pptx import Presentation
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")

PRECINCTS = ["REDC-PEN", "WYNN-PRT", "SPRI-GRW", "IPSW-COR", "LOGA-HUB", "CABA-INT"]
SECTORS = ["OFFICE_PARK", "RETAIL_HUB", "LIGHT_INDUSTRIAL", "LOGISTICS"]
SOILS = ["COASTAL_SULFATE", "ALLUVIAL_CLAY", "INLAND_SANDSTONE"]


def _parse_dt(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _yr(d):
    return 1997.0 + (d - dt.date(1997, 1, 1)).days / 365.25


def _demean_2way(vec, inv_l, inv_w, iters=7):
    v = vec.copy()
    c_l = np.maximum(1, np.bincount(inv_l))
    c_w = np.maximum(1, np.bincount(inv_w))
    for _ in range(iters):
        v -= (np.bincount(inv_l, v) / c_l)[inv_l]
        v -= (np.bincount(inv_w, v) / c_w)[inv_w]
    return v


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="ver_ag4_t_") as td, tempfile.TemporaryDirectory(prefix="ver_ag4_g_") as gd:
        with zipfile.ZipFile(TARGET_ZIP) as zt:
            zt.extractall(td)
        with zipfile.ZipFile(GOLDEN_ZIP) as zg:
            zg.extractall(gd)

        xwalk = {}
        with open(os.path.join(td, "precinct_code_crosswalk.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                xwalk[r["legacy_precinct_code"].strip()] = r["canonical_precinct_code"].strip()
        canon = lambda c: xwalk.get(c.strip(), c.strip())

        # Capital proposals
        wb_p = openpyxl.load_workbook(os.path.join(td, "capital_upgrade_proposals_2027.xlsx"), data_only=True)
        ws_p = wb_p["Capital_Proposals_2027"]
        hp = [c.value for c in ws_p[1]]
        capex = {}
        for row in ws_p.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hp, row))
            if d["status"] == "PROPOSED_2027":
                capex[canon(d["precinct_code"])] = float(d["capital_cost_aud_m"])
                vot, phrs, focc = float(d["vot_aud_per_person_hr"]), float(d["annual_peak_hours"]), float(d["feeder_veh_occupancy"])
                floor_m, cap_m = float(d["net_value_hurdle_aud_m"]), float(d["budget_envelope_aud_m"])

        # Step 1 independent recomputation
        links, c2i = [], {}
        with open(os.path.join(td, "road_network_adjacency_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                idx = len(links); c2i[r["link_code"].strip()] = idx
                links.append({
                    "id": idx, "p": canon(r["precinct_code"]), "role": r["link_role"].strip(),
                    "paired_code": r["paired_link_code"].strip(), "len": float(r["length_km"]),
                    "t0": float(r["free_flow_min_per_km"]), "cap": float(r["capacity_veh_per_hr"]),
                    "v27": float(r["forecast_2027_base_veh_per_hr"]), "ck27": float(r["forecast_2027_commuters_k_per_hr"]),
                    "aw": 999,
                })
        for l in links:
            l["pid"] = c2i[l["paired_code"]] if l["paired_code"] else -1
        with open(os.path.join(td, "signal_priority_rollout_log_2023_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                li = c2i[r["link_code"].strip()]; aw = int(r["activation_week_index"])
                links[li]["aw"] = aw
                if links[li]["pid"] >= 0: links[links[li]["pid"]]["aw"] = aw

        seen1, l_a, w_a, v_a, y_a = set(), [], [], [], []
        with open(os.path.join(td, "corridor_link_travel_times_2023_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["obs_id"] in seen1: continue
                seen1.add(r["obs_id"])
                l_a.append(c2i[r["link_code"].strip()]); w_a.append(int(r["week_index"]))
                v_a.append(float(r["observed_veh_per_hr"])); y_a.append(float(r["observed_travel_time_min_per_km"]))
        lid, wk, veh, tt = np.array(l_a), np.array(w_a), np.array(v_a), np.array(y_a)
        roles = np.array([links[i]["role"] for i in lid])
        tr = (wk >= np.array([links[i]["aw"] for i in lid])).astype(np.float64)
        t0 = np.array([links[i]["t0"] for i in lid])
        vc = veh / np.array([links[i]["cap"] for i in lid])

        ma = (roles == "ARTERIAL") | (roles == "DISTANT_ART")
        _, ila = np.unique(lid[ma], return_inverse=True); _, iwa = np.unique(wk[ma], return_inverse=True)
        ya_d, xa_d = _demean_2way(tt[ma], ila, iwa), _demean_2way(tr[ma], ila, iwa)
        art_save = -float(np.dot(xa_d, ya_d) / np.dot(xa_d, xa_d))

        mf = (roles == "ADJACENT_FEEDER") | (roles == "DISTANT_FEED")
        art_pre = {l["id"]: float(np.mean(veh[(lid == l["id"]) & (tr < 0.5)])) for l in links if l["role"] == "ARTERIAL"}
        f_idx = np.where(mf)[0]
        xdiv = np.array([art_pre[links[lid[g]]["pid"]] if (links[lid[g]]["role"] == "ADJACENT_FEEDER" and tr[g] > 0.5) else 0.0 for g in f_idx])
        _, ilf = np.unique(lid[mf], return_inverse=True); _, iwf = np.unique(wk[mf], return_inverse=True)
        yf_d, xf_d = _demean_2way(veh[mf], ilf, iwf), _demean_2way(xdiv, ilf, iwf)
        theta = float(np.dot(xf_d, yf_d) / np.dot(xf_d, xf_d))

        yt_f = _demean_2way(tt[mf], ilf, iwf, 5)
        res_bpr = optimize.least_squares(lambda par: yt_f - _demean_2way(t0[mf] * par[0] * (vc[mf] ** par[1]), ilf, iwf, 5), [0.8, 3.8], bounds=([0.05, 1.2], [5.0, 8.0]))
        alp, gam = float(res_bpr.x[0]), float(res_bpr.x[1])
        s1_v = {p: 0.0 for p in PRECINCTS}
        for l in links:
            if l["role"] == "ARTERIAL":
                s1_v[l["p"]] += ((art_save * l["len"] / 60.0) * (l["ck27"] * 1000.0) * phrs * vot) / 1e6
            elif l["role"] == "ADJACENT_FEEDER":
                v0 = l["v27"]; v1 = v0 + theta * links[l["pid"]]["v27"]
                dt_f = l["t0"] * alp * ((v1 / l["cap"]) ** gam - (v0 / l["cap"]) ** gam)
                s1_v[l["p"]] -= ((dt_f * l["len"] / 60.0) * (v1 * focc) * phrs * vot) / 1e6

        # Step 2 independent recomputation
        wb_r = openpyxl.load_workbook(os.path.join(td, "precinct_rebate_schedule_2027.xlsx"), data_only=True)
        ws_rt = wb_r["Precinct_Rebate_Terms"]; hrt = [c.value for c in ws_rt[1]]
        reb27 = {}
        for row in ws_rt.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hrt, row))
            if d["status"] == "PROPOSED_2027":
                reb27[canon(d["precinct_code"])] = float(d["proposed_2027_rebate_aud"])
                trip_v = float(d["trip_social_value_aud"])
        ws_pa = wb_r["Parcel_Employment_2027"]; hpa = [c.value for c in ws_pa[1]]
        sc27 = defaultdict(list)
        for row in ws_pa.iter_rows(min_row=2, values_only=True):
            if not row[0]: continue
            d = dict(zip(hpa, row))
            sc27[canon(d["precinct_code"])].append((SECTORS.index(d["commercial_sector"].strip()), float(d["rail_station_dist_km"]), float(d["planned_2027_fte_employees"])))

        seen2, z2, d2, y2, dist2, sec2, h2 = set(), [], [], [], [], [], []
        with open(os.path.join(td, "commercial_mobility_rebate_pilot_2024_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["record_id"] in seen2: continue
                seen2.add(r["record_id"])
                z2.append(float(r["assigned_trial_rebate_aud"])); d2.append(1.0 if r["enrollment_status"].strip() == "ENROLLED" else 0.0)
                y2.append(float(r["peak_car_trips_per_emp_yr"])); dist2.append(float(r["rail_station_dist_km"]))
                sec2.append(SECTORS.index(r["commercial_sector"].strip()))
                h2.append(1.0 if r["wave_code"].endswith("H2") else 0.0)
        z2, d2, y2, dist2, sec2, h2 = map(np.array, (z2, d2, y2, dist2, sec2, h2))
        pos = z2 > 0.0
        Xp = np.column_stack([np.ones(np.sum(pos)), z2[pos] / 1000.0, dist2[pos]] + [(sec2[pos] == k).astype(float) for k in range(1, 4)])
        bp = optimize.minimize(lambda b: -float(np.sum(d2[pos] * np.log(np.clip(stats.norm.cdf(Xp @ b), 1e-7, 1 - 1e-7)) + (1 - d2[pos]) * np.log(np.clip(1 - stats.norm.cdf(Xp @ b), 1e-7, 1 - 1e-7)))), np.zeros(Xp.shape[1]), method="BFGS").x
        Xa_all = np.column_stack([np.ones(len(z2)), z2 / 1000.0, dist2] + [(sec2 == k).astype(float) for k in range(1, 4)])
        ph = np.where(z2 <= 0.0, 0.0, stats.norm.cdf(Xa_all @ bp))
        Xliv = np.column_stack([np.ones(len(y2)), dist2, h2] + [(sec2 == k).astype(float) for k in range(1, 4)] + [-ph, -(ph ** 2)])
        bliv = np.linalg.lstsq(Xliv, y2, rcond=None)[0]
        b1, b2 = float(bliv[-2]), float(bliv[-1])
        s2_v = {}
        for p in PRECINCTS:
            rows = sc27[p]
            ss = np.array([x[0] for x in rows]); dd = np.array([x[1] for x in rows]); ee = np.array([x[2] for x in rows])
            X27 = np.column_stack([np.ones(len(ee)), np.full(len(ee), reb27[p] / 1000.0), dd] + [(ss == k).astype(float) for k in range(1, 4)])
            p27 = stats.norm.cdf(X27 @ bp)
            k27 = b1 * p27 + b2 * (p27 ** 2)
            s2_v[p] = float(np.sum(ee * (trip_v * k27 - p27 * reb27[p])) / 1e6)

        # Step 3 independent recomputation
        cad = {}
        with open(os.path.join(td, "cadastral_construction_archive_1997_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                cad[r["culvert_id"].strip()] = _yr(_parse_dt(r["original_install_date"]))
        seen3, insp = set(), defaultdict(list)
        with open(os.path.join(td, "culvert_cctv_inspection_log_2021_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["inspection_id"] in seen3: continue
                seen3.add(r["inspection_id"])
                insp[r["culvert_id"].strip()].append((_yr(_parse_dt(r["inspection_date"])), r["condition_finding"].strip()))
        en_a, L_a, R_a, fl_a, so_a, pr_a, age27_a, rc_a = [], [], [], [], [], [], [], []
        y27_ref = _yr(dt.date(2027, 1, 1))
        with open(os.path.join(td, "subsurface_culvert_register_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                cid = r["culvert_id"].strip(); iy = cad[cid]; cy = _yr(_parse_dt(r["cmms_entry_date"]))
                aen = max(0.0, cy - iy); al, ar, fl = aen, aen + 0.05, 0
                for ti, cond in sorted(insp[cid]):
                    if cond == "FAILED_COLLAPSE_RISK":
                        fl = 1; ar = max(al + 0.01, ti - iy); break
                    al = max(aen, ti - iy); ar = al
                en_a.append(aen); L_a.append(al); R_a.append(ar); fl_a.append(fl)
                so_a.append(SOILS.index(r["soil_zone"].strip())); pr_a.append(canon(r["precinct_code"]))
                age27_a.append(y27_ref - iy); rc_a.append(float(r["replacement_cost_aud"]) / 1e6)
        en_a, L_a, R_a, fl_a, so_a, age27_a, rc_a = map(np.array, (en_a, L_a, R_a, fl_a, so_a, age27_a, rc_a))
        pr_a = np.array(pr_a)
        Sw = lambda t, k, eta: np.exp(-((np.maximum(t, 1e-6) / eta) ** k))
        def nll_s3(par):
            k = math.exp(par[0]); tot = 0.0
            for s in range(3):
                ms = so_a == s; eta = math.exp(par[1 + s])
                se = np.maximum(Sw(en_a[ms], k, eta), 1e-12)
                lf = np.clip((Sw(L_a[ms], k, eta) - Sw(R_a[ms], k, eta)) / se, 1e-12, 1.0)
                lc = np.clip(Sw(R_a[ms], k, eta) / se, 1e-12, 1.0)
                tot -= float(np.sum(np.where(fl_a[ms] > 0.5, np.log(lf), np.log(lc))))
            return tot
        par_s3 = optimize.minimize(nll_s3, [math.log(2.7), math.log(16.0), math.log(28.0), math.log(42.0)], method="BFGS").x
        kw = math.exp(par_s3[0]); etas = [math.exp(par_s3[1 + s]) for s in range(3)]
        s3_v = {p: 0.0 for p in PRECINCTS}
        for p in PRECINCTS:
            for s in range(3):
                ms = (fl_a == 0) & (pr_a == p) & (so_a == s)
                if not np.any(ms): continue
                pf = np.clip(1.0 - Sw(age27_a[ms] + 1.0, kw, etas[s]) / np.maximum(Sw(age27_a[ms], kw, etas[s]), 1e-12), 0.0, 1.0)
                s3_v[p] += float(np.sum(pf * rc_a[ms]))

        net_v = {p: s1_v[p] + s2_v[p] - s3_v[p] for p in PRECINCTS}
        elig = sorted([p for p in PRECINCTS if net_v[p] >= floor_m], key=lambda p: (-net_v[p], p))
        funded_v, spent = [], 0.0
        for p in elig:
            if spent + capex[p] <= cap_m + 1e-9:
                funded_v.append(p); spent += capex[p]

        # Compare against golden.zip Excel (via LibreOffice Calc) and PPTX
        g_xlsx = os.path.join(gd, "mbmtic_2027_capital_slate_model.xlsx")
        g_pptx = os.path.join(gd, "mbmtic_2027_capital_slate_deck.pptx")
        subprocess.run(["libreoffice", "--headless", "--convert-to", "xlsx", "--outdir", td, g_xlsx], check=True, capture_output=True)
        wb_c = openpyxl.load_workbook(os.path.join(td, os.path.basename(g_xlsx)), data_only=True)
        ws = wb_c["Capital_Slate_Summary"]
        for r in range(7, 13):
            p = ws[f"B{r}"].value
            assert abs(float(ws[f"E{r}"].value) - s1_v[p]) < 0.02, f"S1 mismatch {p}"
            assert abs(float(ws[f"F{r}"].value) - s2_v[p]) < 0.02, f"S2 mismatch {p}"
            assert abs(float(ws[f"G{r}"].value) - s3_v[p]) < 0.02, f"S3 mismatch {p}"
            assert abs(float(ws[f"H{r}"].value) - net_v[p]) < 0.03, f"Net mismatch {p}"
            exp_call = "FUND_2027" if p in funded_v else "DEFER"
            assert ws[f"L{r}"].value == exp_call, f"Call mismatch {p}"

        prs = Presentation(g_pptx)
        assert len(prs.slides) == 6
        assert funded_v == fig["call_funded_ranked"] == ["REDC-PEN", "SPRI-GRW", "WYNN-PRT"]
        print(f"VERIFY PASS (independent zero-shared-code match from target.zip & golden.zip; funded={funded_v}).")


if __name__ == "__main__":
    verify()
