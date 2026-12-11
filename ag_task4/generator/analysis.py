#!/usr/bin/env python3
"""100% blind analytical solver for ag_task4 v2 (MBMTIC Brisbane 2027 Capital Slate).

Reads ONLY the shipped input files under target/ (zero imports from core.py or pack.py).
Implements all three independent steps:
  Step 1: SUTVA-clean DiD against distant controls + convex BPR adjacent-feeder spillover (14 variants + F1)
  Step 2: Randomized-tier Local-IV / MTE voluntary rebate selection model (16 variants + F2)
  Step 3: 2021 CMMS left-truncated + CCTV interval-censored soil-stratified survival (14 variants + F3)
Plus 3,136 Cartesian cross-specification combos, frontier wrong routes, 8-node lattice, and +/-10% perturbations.
"""
import csv
import datetime as dt
import itertools
import math
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy import optimize, special, stats

PRECINCTS = ["REDC-PEN", "WYNN-PRT", "SPRI-GRW", "IPSW-COR", "LOGA-HUB", "CABA-INT"]
S2_SECTORS = ["OFFICE_PARK", "RETAIL_HUB", "LIGHT_INDUSTRIAL", "LOGISTICS"]
S2_REBATE_TIERS = np.array([0.0, 300.0, 600.0, 950.0, 1400.0, 1900.0])
S3_SOILS = ["COASTAL_SULFATE", "ALLUVIAL_CLAY", "INLAND_SANDSTONE"]

CAP_BUDGET_AUD_M = 190.0
MIN_NET_FLOOR_AUD_M = 17.0


def parse_date(s):
    s = str(s).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _date_to_yr(d):
    return 1997.0 + (d - dt.date(1997, 1, 1)).days / 365.25


def combine_net(m1, m2, m3):
    return {p: float(m1[p] + m2[p] - m3[p]) for p in PRECINCTS}


def select_funded_slate(net_map, capex_map, floor_m=MIN_NET_FLOOR_AUD_M, cap_m=CAP_BUDGET_AUD_M):
    eligible = [p for p in PRECINCTS if net_map[p] >= floor_m]
    eligible.sort(key=lambda p: (-net_map[p], p))
    funded = []
    spent = 0.0
    for p in eligible:
        cx = capex_map[p]
        if spent + cx <= cap_m + 1e-9:
            funded.append(p)
            spent += cx
    return funded


def load_data(target_dir, dedup=True):
    controls = {}

    # 1. Crosswalk
    xwalk = {}
    with open(os.path.join(target_dir, "precinct_code_crosswalk.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            xwalk[row["legacy_precinct_code"].strip()] = row["canonical_precinct_code"].strip()

    def canon(code):
        c = code.strip()
        return xwalk.get(c, c)

    # 2. Capital proposals (filter PROPOSED_2027)
    wb_prop = openpyxl.load_workbook(os.path.join(target_dir, "capital_upgrade_proposals_2027.xlsx"), data_only=True)
    ws_prop = wb_prop["Capital_Proposals_2027"]
    hdr_p = [c.value for c in ws_prop[1]]
    plan = {}
    drafts_prop = 0
    for row in ws_prop.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_p, row))
        if rec["status"] != "PROPOSED_2027":
            drafts_prop += 1
            continue
        p = canon(rec["precinct_code"])
        plan[p] = {
            "proposal_id": rec["proposal_id"],
            "precinct_code": p,
            "corridor_name": rec["corridor_name"],
            "capex_m": float(rec["capital_cost_aud_m"]),
            "hurdle_m": float(rec["net_value_hurdle_aud_m"]),
            "budget_m": float(rec["budget_envelope_aud_m"]),
            "vot_aud": float(rec["vot_aud_per_person_hr"]),
            "peak_hrs": float(rec["annual_peak_hours"]),
            "feed_occ": float(rec["feeder_veh_occupancy"]),
        }
    controls["active_precincts"] = len(plan)
    controls["drafts_dropped_proposals"] = drafts_prop

    # 3. Step 1 files: adjacency, rollout, weekly travel times
    links = []
    code_to_idx = {}
    with open(os.path.join(target_dir, "road_network_adjacency_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            idx = len(links)
            code = row["link_code"].strip()
            code_to_idx[code] = idx
            links.append({
                "link_id": idx,
                "link_code": code,
                "road_name": row["road_name"].strip(),
                "precinct": PRECINCTS.index(canon(row["precinct_code"])),
                "role": row["link_role"].strip(),
                "paired_code": row["paired_link_code"].strip(),
                "paired_id": -1,
                "len_km": float(row["length_km"]),
                "t0_min_km": float(row["free_flow_min_per_km"]),
                "cap_veh": float(row["capacity_veh_per_hr"]),
                "veh_2027": float(row["forecast_2027_base_veh_per_hr"]),
                "comm_k_2027": float(row["forecast_2027_commuters_k_per_hr"]),
                "act_week": 999,
            })
    for l in links:
        if l["paired_code"]:
            l["paired_id"] = code_to_idx[l["paired_code"]]

    rollout_count = 0
    with open(os.path.join(target_dir, "signal_priority_rollout_log_2023_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            li = code_to_idx[row["link_code"].strip()]
            aw = int(row["activation_week_index"])
            links[li]["act_week"] = aw
            if links[li]["paired_id"] >= 0:
                links[links[li]["paired_id"]]["act_week"] = aw
            rollout_count += 1
    controls["s1_rollout_pilots"] = rollout_count

    seen_s1 = set()
    s1_raw, s1_dups, s1_slash, s1_leg = 0, 0, 0, 0
    s1_lid, s1_wk, s1_yr, s1_veh, s1_tt = [], [], [], [], []
    with open(os.path.join(target_dir, "corridor_link_travel_times_2023_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s1_raw += 1
            oid = row["obs_id"].strip()
            if dedup and oid in seen_s1:
                s1_dups += 1
                continue
            seen_s1.add(oid)
            if "/" in row["week_start_date"]:
                s1_slash += 1
            _ = parse_date(row["week_start_date"])
            if row["precinct_code"].strip() in xwalk:
                s1_leg += 1
            s1_lid.append(code_to_idx[row["link_code"].strip()])
            s1_wk.append(int(row["week_index"]))
            s1_yr.append(int(row["calendar_year"]))
            s1_veh.append(float(row["observed_veh_per_hr"]))
            s1_tt.append(float(row["observed_travel_time_min_per_km"]))

    obs_link = np.array(s1_lid, dtype=np.int64)
    obs_week = np.array(s1_wk, dtype=np.int64)
    obs_year = np.array(s1_yr, dtype=np.int64)
    obs_veh = np.array(s1_veh, dtype=np.float64)
    obs_tt = np.array(s1_tt, dtype=np.float64)
    obs_role = np.array([links[i]["role"] for i in obs_link])
    obs_prec = np.array([links[i]["precinct"] for i in obs_link], dtype=np.int64)
    obs_t0 = np.array([links[i]["t0_min_km"] for i in obs_link], dtype=np.float64)
    obs_cap = np.array([links[i]["cap_veh"] for i in obs_link], dtype=np.float64)
    obs_act = np.array([links[i]["act_week"] for i in obs_link], dtype=np.int64)
    obs_treated = (obs_week >= obs_act).astype(np.float64)
    obs_vc = obs_veh / obs_cap

    s1_data = {
        "links": links, "link_id": obs_link, "week": obs_week, "year": obs_year,
        "role": obs_role, "precinct": obs_prec, "t0": obs_t0, "cap": obs_cap,
        "treated": obs_treated, "veh": obs_veh, "vc": obs_vc, "tt_min_km": obs_tt,
    }
    controls.update({
        "s1_raw_rows": s1_raw, "s1_clean_rows": len(obs_link), "s1_dups_dropped": s1_dups,
        "s1_slash_dates": s1_slash, "s1_legacy_mapped": s1_leg,
    })

    # 4. Step 2 files: rebate pilot + 2027 schedule
    wb_reb = openpyxl.load_workbook(os.path.join(target_dir, "precinct_rebate_schedule_2027.xlsx"), data_only=True)
    ws_rt = wb_reb["Precinct_Rebate_Terms"]
    hdr_rt = [c.value for c in ws_rt[1]]
    reb_terms = {}
    drafts_reb = 0
    trip_val = 24.0
    for row in ws_rt.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_rt, row))
        if rec["status"] != "PROPOSED_2027":
            drafts_reb += 1
            continue
        p = canon(rec["precinct_code"])
        reb_terms[p] = {"rebate": float(rec["proposed_2027_rebate_aud"]), "emp_total": float(rec["planned_2027_employees"])}
        trip_val = float(rec["trip_social_value_aud"])
    controls["drafts_dropped_rebates"] = drafts_reb

    ws_par = wb_reb["Parcel_Employment_2027"]
    hdr_par = [c.value for c in ws_par[1]]
    sched_by_p = {p: {"sec": [], "dist": [], "emp": [], "rebate": reb_terms[p]["rebate"]} for p in PRECINCTS}
    for row in ws_par.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_par, row))
        p = canon(rec["precinct_code"])
        sched_by_p[p]["sec"].append(S2_SECTORS.index(rec["commercial_sector"].strip()))
        sched_by_p[p]["dist"].append(float(rec["rail_station_dist_km"]))
        sched_by_p[p]["emp"].append(float(rec["planned_2027_fte_employees"]))
    sched_2027 = {
        p: {
            "sec": np.array(v["sec"], dtype=np.int64),
            "dist": np.array(v["dist"], dtype=np.float64),
            "emp": np.array(v["emp"], dtype=np.float64),
            "rebate": v["rebate"],
        }
        for p, v in sched_by_p.items()
    }

    seen_s2 = set()
    s2_raw, s2_dups, s2_slash, s2_leg = 0, 0, 0, 0
    s2_wave, s2_yr, s2_prec, s2_sec, s2_dist, s2_emp, s2_Z, s2_D, s2_y = [], [], [], [], [], [], [], [], []
    wave_map = {"2024-H1": 0, "2024-H2": 1, "2025-H1": 2, "2025-H2": 3, "2026-H1": 4, "2026-H2": 5}
    with open(os.path.join(target_dir, "commercial_mobility_rebate_pilot_2024_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s2_raw += 1
            rid = row["record_id"].strip()
            if dedup and rid in seen_s2:
                s2_dups += 1
                continue
            seen_s2.add(rid)
            if "/" in row["wave_end_date"]:
                s2_slash += 1
            _ = parse_date(row["wave_end_date"])
            if row["precinct_code"].strip() in xwalk:
                s2_leg += 1
            s2_wave.append(wave_map[row["wave_code"].strip()])
            s2_yr.append(int(row["calendar_year"]))
            s2_prec.append(PRECINCTS.index(canon(row["precinct_code"])))
            s2_sec.append(S2_SECTORS.index(row["commercial_sector"].strip()))
            s2_dist.append(float(row["rail_station_dist_km"]))
            s2_emp.append(float(row["employees_count"]))
            s2_Z.append(float(row["assigned_trial_rebate_aud"]))
            s2_D.append(1.0 if row["enrollment_status"].strip() == "ENROLLED" else 0.0)
            s2_y.append(float(row["peak_car_trips_per_emp_yr"]))

    s2_data = {
        "wave": np.array(s2_wave, dtype=np.int64),
        "year": np.array(s2_yr, dtype=np.int64),
        "precinct": np.array(s2_prec, dtype=np.int64),
        "sec": np.array(s2_sec, dtype=np.int64),
        "dist": np.array(s2_dist, dtype=np.float64),
        "emp": np.array(s2_emp, dtype=np.float64),
        "Z": np.array(s2_Z, dtype=np.float64),
        "D": np.array(s2_D, dtype=np.float64),
        "y": np.array(s2_y, dtype=np.float64),
        "sched_2027": sched_2027,
        "trip_val": trip_val,
    }
    controls.update({
        "s2_raw_rows": s2_raw, "s2_clean_rows": len(s2_y), "s2_dups_dropped": s2_dups,
        "s2_slash_dates": s2_slash, "s2_legacy_mapped": s2_leg,
    })

    # 5. Step 3 files: culvert register, cadastral install archive, CCTV inspection log
    cad_install = {}
    with open(os.path.join(target_dir, "cadastral_construction_archive_1997_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cad_install[row["culvert_id"].strip()] = parse_date(row["original_install_date"])

    seen_s3 = set()
    s3_raw, s3_dups, s3_slash, s3_leg = 0, 0, 0, 0
    insp_by_cid = defaultdict(list)
    with open(os.path.join(target_dir, "culvert_cctv_inspection_log_2021_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s3_raw += 1
            iid = row["inspection_id"].strip()
            if dedup and iid in seen_s3:
                s3_dups += 1
                continue
            seen_s3.add(iid)
            if "/" in row["inspection_date"]:
                s3_slash += 1
            if row["precinct_code"].strip() in xwalk:
                s3_leg += 1
            ins_d = parse_date(row["inspection_date"])
            insp_by_cid[row["culvert_id"].strip()].append((ins_d, row["condition_finding"].strip()))

    records = []
    with open(os.path.join(target_dir, "subsurface_culvert_register_2026.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cid = row["culvert_id"].strip()
            pi = PRECINCTS.index(canon(row["precinct_code"]))
            soil_idx = S3_SOILS.index(row["soil_zone"].strip())
            cmms_d = parse_date(row["cmms_entry_date"])
            inst_d = cad_install[cid]
            inst_yr = _date_to_yr(inst_d)
            cmms_yr = _date_to_yr(cmms_d)
            a_entry = max(0.0, cmms_yr - inst_yr)
            rep_cost_k = float(row["replacement_cost_aud"]) / 1000.0

            ins_list = sorted(insp_by_cid[cid], key=lambda x: x[0])
            insp_yrs = [_date_to_yr(d_i) for d_i, _ in ins_list]
            failed = 0
            a_L = a_entry
            a_R = a_entry + 0.05
            fail_cal = 9999.0
            for d_i, cond in ins_list:
                t_i = _date_to_yr(d_i)
                if cond == "FAILED_COLLAPSE_RISK":
                    failed = 1
                    a_R = max(a_L + 0.01, t_i - inst_yr)
                    fail_cal = t_i
                    break
                a_L = max(a_entry, t_i - inst_yr)
                a_R = a_L

            records.append({
                "culvert_id": cid, "precinct": pi, "soil": soil_idx,
                "inst_yr": inst_yr, "cmms_entry": cmms_yr, "a_entry": a_entry,
                "failed": failed, "a_L": a_L, "a_R": a_R,
                "a_cmms_L": max(0.0, a_L - a_entry),
                "a_cmms_R": max(0.05, a_R - a_entry),
                "age_2027": _date_to_yr(dt.date(2027, 1, 1)) - inst_yr,
                "cmms_age_2027": _date_to_yr(dt.date(2027, 1, 1)) - cmms_yr,
                "fail_cal": fail_cal, "rep_cost_k": rep_cost_k, "insp_dates": insp_yrs,
            })

    keys = ["precinct", "soil", "inst_yr", "cmms_entry", "a_entry", "failed", "a_L", "a_R",
            "a_cmms_L", "a_cmms_R", "age_2027", "cmms_age_2027", "fail_cal", "rep_cost_k"]
    s3_data = {k: np.array([r[k] for r in records]) for k in keys}
    s3_data["records"] = records

    controls.update({
        "s3_culverts": len(records),
        "s3_active_intact": int(np.sum(s3_data["failed"] == 0)),
        "s3_failed_historical": int(np.sum(s3_data["failed"] == 1)),
        "s3_cctv_raw_rows": s3_raw, "s3_cctv_clean_rows": s3_raw - s3_dups,
        "s3_cctv_dups_dropped": s3_dups, "s3_cctv_slash_dates": s3_slash, "s3_cctv_legacy_mapped": s3_leg,
    })

    # Shared policy parameters from Capital Proposals
    p0 = plan[PRECINCTS[0]]
    policy = {
        "cap_budget_m": p0["budget_m"],
        "min_net_floor_m": p0["hurdle_m"],
        "vot_aud": p0["vot_aud"],
        "peak_hrs": p0["peak_hrs"],
        "feed_occ": p0["feed_occ"],
        "trip_val": trip_val,
    }
    return {"plan": plan, "policy": policy, "controls": controls, "s1": s1_data, "s2": s2_data, "s3": s3_data}


# =============================================================================
# STEP 1: CORRIDOR TRAFFIC & ADJACENT FEEDER BPR DISPLACEMENT
# =============================================================================

def _s1_est_art_div(d, mask=None, use_adj_as_ctrl=False):
    if mask is None:
        mask = np.ones(len(d["week"]), dtype=bool)
    if use_adj_as_ctrl:
        m_a = mask & ((d["role"] == "ARTERIAL") | (d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_ART"))
        tr_a = ((d["role"] == "ARTERIAL") & (d["treated"] > 0.5)).astype(np.float64)[m_a]
    else:
        m_a = mask & ((d["role"] == "ARTERIAL") | (d["role"] == "DISTANT_ART"))
        tr_a = d["treated"][m_a]

    lid_a, wk_a, y_a = d["link_id"][m_a], d["week"][m_a], d["tt_min_km"][m_a]
    _, inv_l = np.unique(lid_a, return_inverse=True)
    _, inv_w = np.unique(wk_a, return_inverse=True)
    yt, xt = y_a.copy(), tr_a.copy()
    for _ in range(8):
        yt -= (np.bincount(inv_l, yt) / np.maximum(1, np.bincount(inv_l)))[inv_l]
        xt -= (np.bincount(inv_l, xt) / np.maximum(1, np.bincount(inv_l)))[inv_l]
        yt -= (np.bincount(inv_w, yt) / np.maximum(1, np.bincount(inv_w)))[inv_w]
        xt -= (np.bincount(inv_w, xt) / np.maximum(1, np.bincount(inv_w)))[inv_w]
    art_save = -float(np.dot(xt, yt) / max(1e-12, np.dot(xt, xt)))

    m_f = mask & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))
    lid_f, wk_f, veh_f = d["link_id"][m_f], d["week"][m_f], d["veh"][m_f]
    art_pre_mean = {}
    for l in d["links"]:
        if l["role"] == "ARTERIAL":
            ml = mask & (d["link_id"] == l["link_id"]) & (d["treated"] < 0.5)
            art_pre_mean[l["link_id"]] = float(np.mean(d["veh"][ml])) if np.any(ml) else float(np.mean(d["veh"][mask & (d["link_id"] == l["link_id"])]))
    x_div = np.zeros(np.sum(m_f))
    idx_f = np.where(m_f)[0]
    for k_i, gi in enumerate(idx_f):
        l = d["links"][d["link_id"][gi]]
        if l["role"] == "ADJACENT_FEEDER" and d["treated"][gi] > 0.5:
            x_div[k_i] = art_pre_mean[l["paired_id"]]
    _, inv_lf = np.unique(lid_f, return_inverse=True)
    _, inv_wf = np.unique(wk_f, return_inverse=True)
    yf, xf = veh_f.copy(), x_div.copy()
    for _ in range(8):
        yf -= (np.bincount(inv_lf, yf) / np.maximum(1, np.bincount(inv_lf)))[inv_lf]
        xf -= (np.bincount(inv_lf, xf) / np.maximum(1, np.bincount(inv_lf)))[inv_lf]
        yf -= (np.bincount(inv_wf, yf) / np.maximum(1, np.bincount(inv_wf)))[inv_wf]
        xf -= (np.bincount(inv_wf, xf) / np.maximum(1, np.bincount(inv_wf)))[inv_wf]
    theta = float(np.dot(xf, yf) / max(1e-12, np.dot(xf, xf)))
    return art_save, theta


def _s1_fit_curve(d, mask=None, method="bpr_nls", huber=False):
    if mask is None:
        mask = np.ones(len(d["week"]), dtype=bool)
    m = mask & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))
    vc, t0, y, lid, wk = d["vc"][m], d["t0"][m], d["tt_min_km"][m], d["link_id"][m], d["week"][m]
    _, inv_l = np.unique(lid, return_inverse=True)
    _, inv_w = np.unique(wk, return_inverse=True)

    def _dm(vec):
        v = vec.copy()
        for _ in range(5):
            v -= (np.bincount(inv_l, v) / np.maximum(1, np.bincount(inv_l)))[inv_l]
            v -= (np.bincount(inv_w, v) / np.maximum(1, np.bincount(inv_w)))[inv_w]
        return v

    y_dm = _dm(y)

    if method == "bpr_nls":
        def resid(p): return y_dm - _dm(t0 * p[0] * (vc ** p[1]))
        res = optimize.least_squares(resid, [0.80, 3.80], bounds=([0.05, 1.2], [5.0, 8.0]),
                                     loss=("huber" if huber else "linear"), f_scale=0.10)
        a, g = float(res.x[0]), float(res.x[1])
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** g), {"alpha": a, "gamma": g}

    if method == "bpr_fixed_g4":
        fb = _dm(t0 * (vc ** 4.0))
        a = float(np.dot(fb, y_dm) / max(1e-12, np.dot(fb, fb)))
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** 4.0), {"alpha": a, "gamma": 4.0}

    if method == "bpr_fixed_g38":
        fb = _dm(t0 * (vc ** 3.8))
        a = float(np.dot(fb, y_dm) / max(1e-12, np.dot(fb, fb)))
        return lambda t0_q, vc_q: t0_q * a * (vc_q ** 3.8), {"alpha": a, "gamma": 3.8}

    if method.startswith("poly_"):
        deg = int(method.split("_")[1])
        X = np.column_stack([_dm(t0 * (vc ** p)) for p in range(1, deg + 1)])
        b, _, _, _ = np.linalg.lstsq(X, y_dm, rcond=None)
        def _pred(t0_q, vc_q, bb=b, dd=deg):
            out = np.zeros_like(vc_q, dtype=np.float64)
            for idx_p, p in enumerate(range(1, dd + 1)): out += bb[idx_p] * t0_q * (vc_q ** p)
            return out
        return _pred, {"poly_deg": deg}

    if method.startswith("spline_"):
        knots = [0.50, 0.68, 0.82, 0.94, 1.04] if "5" in method else [0.55, 0.75, 0.90, 1.02]
        cols = [t0 * vc] + [t0 * np.maximum(0.0, vc - kn) ** 2 for kn in knots]
        X = np.column_stack([_dm(c) for c in cols])
        l2 = 1e-3 if "ridge" in method else 0.0
        b = np.linalg.solve(X.T @ X + l2 * np.eye(X.shape[1]), X.T @ y_dm)
        def _pred(t0_q, vc_q, bb=b, kns=knots):
            out = bb[0] * t0_q * vc_q
            for idx_k, kn in enumerate(kns): out += bb[idx_k + 1] * t0_q * (np.maximum(0.0, vc_q - kn) ** 2)
            return out
        return _pred, {"knots": knots}

    if method == "cubic_spline":
        knots = [0.55, 0.72, 0.86, 0.98]
        cols = [t0 * vc, t0 * (vc ** 2), t0 * (vc ** 3)] + [t0 * np.maximum(0.0, vc - kn) ** 3 for kn in knots]
        X = np.column_stack([_dm(c) for c in cols])
        b = np.linalg.solve(X.T @ X + 1e-4 * np.eye(X.shape[1]), X.T @ y_dm)
        def _pred(t0_q, vc_q, bb=b, kns=knots):
            out = bb[0] * t0_q * vc_q + bb[1] * t0_q * (vc_q ** 2) + bb[2] * t0_q * (vc_q ** 3)
            for idx_k, kn in enumerate(kns): out += bb[idx_k + 3] * t0_q * (np.maximum(0.0, vc_q - kn) ** 3)
            return out
        return _pred, {"cubic_knots": knots}

    if method == "exp_curve":
        def resid(p): return y_dm - _dm(t0 * p[0] * (np.exp(p[1] * vc) - 1.0))
        res = optimize.least_squares(resid, [0.04, 3.2], bounds=([1e-4, 0.5], [2.0, 8.0]))
        a, b_e = float(res.x[0]), float(res.x[1])
        return lambda t0_q, vc_q: t0_q * a * (np.exp(b_e * vc_q) - 1.0), {"a": a, "b": b_e}

    if method == "linear":
        X = _dm(t0 * vc)[:, None]
        b = float(np.linalg.lstsq(X, y_dm, rcond=None)[0][0])
        return lambda t0_q, vc_q, bb=b: bb * t0_q * vc_q, {"b_lin": b}

    raise ValueError(method)


def _s1_project(d, pol, art_save, theta, bpr_fn, spill_mult=1.0, flat_spill_frac=None, vot_mult=1.0, occ_mult=1.0):
    vot = pol["vot_aud"] * vot_mult
    phrs = pol["peak_hrs"]
    focc = pol["feed_occ"] * occ_mult
    out, art_gross, feed_pen, avg_vc_pre, avg_vc_post = {}, {}, {}, {}, {}
    for pi, p in enumerate(PRECINCTS):
        art_m, pen_m = 0.0, 0.0
        vcs_pre, vcs_post = [], []
        for l in d["links"]:
            if l["precinct"] != pi:
                continue
            if l["role"] == "ARTERIAL":
                hrs_pk = (art_save * l["len_km"] / 60.0) * (l["comm_k_2027"] * 1000.0)
                art_m += (hrs_pk * phrs * vot) / 1e6
            elif l["role"] == "ADJACENT_FEEDER":
                p_art = d["links"][l["paired_id"]]
                v_pre = l["veh_2027"]
                v_post = v_pre + theta * p_art["veh_2027"]
                vc0, vc1 = v_pre / l["cap_veh"], v_post / l["cap_veh"]
                vcs_pre.append(vc0); vcs_post.append(vc1)
                t0 = np.array([l["t0_min_km"]])
                dt_mk = float(bpr_fn(t0, np.array([vc1]))[0] - bpr_fn(t0, np.array([vc0]))[0])
                hrs_pen = (dt_mk * l["len_km"] / 60.0) * (v_post * focc)
                pen_m += (hrs_pen * phrs * vot) / 1e6
        art_gross[p] = float(art_m)
        feed_pen[p] = float(art_m * flat_spill_frac) if flat_spill_frac is not None else float(spill_mult * pen_m)
        out[p] = float(art_m - feed_pen[p])
        avg_vc_pre[p] = float(np.mean(vcs_pre))
        avg_vc_post[p] = float(np.mean(vcs_post))
    return out, {"art_gross": art_gross, "feed_pen": feed_pen, "vc_pre": avg_vc_pre, "vc_post": avg_vc_post}


def solve_step1(d, pol):
    art_g, theta_g = _s1_est_art_div(d)
    f_bpr_g, p_bpr = _s1_fit_curve(d, method="bpr_nls")
    golden, g_detail = _s1_project(d, pol, art_g, theta_g, f_bpr_g)

    m2426, m2526 = d["year"] >= 2024, d["year"] >= 2025
    art_24, th_24 = _s1_est_art_div(d, mask=m2426)
    art_25, th_25 = _s1_est_art_div(d, mask=m2526)

    variants = {
        "V_S1_bpr_nls": golden,
        "V_S1_bpr_huber": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="bpr_nls", huber=True)[0])[0],
        "V_S1_bpr_g4": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="bpr_fixed_g4")[0])[0],
        "V_S1_bpr_g38": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="bpr_fixed_g38")[0])[0],
        "V_S1_poly3": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="poly_3")[0])[0],
        "V_S1_poly4": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="poly_4")[0])[0],
        "V_S1_poly5": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="poly_5")[0])[0],
        "V_S1_spline4": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="spline_4")[0])[0],
        "V_S1_spline5": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="spline_5")[0])[0],
        "V_S1_spline5_ridge": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="spline_5_ridge")[0])[0],
        "V_S1_cubic_spline": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="cubic_spline")[0])[0],
        "V_S1_exp_curve": _s1_project(d, pol, art_g, theta_g, _s1_fit_curve(d, method="exp_curve")[0])[0],
        "V_S1_bpr_2426": _s1_project(d, pol, art_24, th_24, _s1_fit_curve(d, mask=m2426, method="bpr_nls")[0])[0],
        "V_S1_bpr_2526": _s1_project(d, pol, art_25, th_25, _s1_fit_curve(d, mask=m2526, method="bpr_nls")[0])[0],
    }

    direct = _s1_project(d, pol, art_g, theta_g, f_bpr_g, spill_mult=0.0)[0]
    art_sutva, _ = _s1_est_art_div(d, use_adj_as_ctrl=True)
    sutva_wrong = _s1_project(d, pol, art_sutva, theta_g, f_bpr_g, spill_mult=0.0)[0]
    f_lin, p_lin = _s1_fit_curve(d, method="linear")
    rigorous = _s1_project(d, pol, art_g, theta_g, f_lin)[0]
    ofs = _s1_project(d, pol, art_g, theta_g, f_bpr_g, flat_spill_frac=0.36)[0]
    over = _s1_project(d, pol, art_g, theta_g, f_bpr_g, flat_spill_frac=0.56)[0]

    # F1: 2023-2025 train -> 2026 treated high-load adjacent feeder delay (V/C >= 0.86)
    tr = d["year"] < 2026
    te = (d["year"] == 2026) & (d["role"] == "ADJACENT_FEEDER") & (d["treated"] > 0.5) & (d["vc"] >= 0.86)
    f_g_tr, _ = _s1_fit_curve(d, mask=tr, method="bpr_nls")
    f_lin_tr, _ = _s1_fit_curve(d, mask=tr, method="linear")
    m_tr_f = tr & ((d["role"] == "ADJACENT_FEEDER") | (d["role"] == "DISTANT_FEED"))

    def _f1_mae(fn, zero_spill=False, flat_mult=None):
        l_int = {}
        for i in np.unique(d["link_id"][m_tr_f]):
            mi = m_tr_f & (d["link_id"] == i)
            base_f = np.zeros(np.sum(mi)) if zero_spill else fn(d["t0"][mi], d["vc"][mi])
            l_int[i] = float(np.mean(d["tt_min_km"][mi] - base_f))
        te_idx = np.where(te)[0]
        pred = np.array([
            l_int[d["link_id"][gi]] + (0.0 if zero_spill else (
                flat_mult * float(f_g_tr(np.array([d["t0"][gi]]), np.array([d["vc"][gi]]))[0])
                if flat_mult is not None else float(fn(np.array([d["t0"][gi]]), np.array([d["vc"][gi]]))[0])
            ))
            for gi in te_idx
        ])
        y_te, vc_te = d["tt_min_km"][te_idx], d["vc"][te_idx]
        edges = np.quantile(vc_te, [0.0, 0.25, 0.50, 0.75, 1.0])
        edges[0] -= 1e-9; edges[-1] += 1e-9
        return float(np.mean([
            abs(float(np.mean(pred[(vc_te >= edges[q]) & (vc_te < edges[q + 1])])
                      - np.mean(y_te[(vc_te >= edges[q]) & (vc_te < edges[q + 1])])))
            for q in range(4)
        ]))

    f1 = {
        "golden": _f1_mae(f_g_tr),
        "direct": _f1_mae(f_g_tr, zero_spill=True),
        "rigorous": _f1_mae(f_lin_tr),
        "ofs": _f1_mae(f_g_tr, flat_mult=0.45),
        "cutoff": _f1_mae(f_lin_tr),
        "over": _f1_mae(f_g_tr, flat_mult=1.55),
    }

    return {
        "golden": golden, "detail": g_detail, "variants": variants,
        "direct": direct, "rigorous": rigorous, "sutva_wrong": sutva_wrong,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f1": f1,
        "params": {
            "art_save_min_km": art_g, "art_save_sutva_min_km": art_sutva,
            "theta_divert": theta_g, "bpr_alpha": p_bpr["alpha"], "bpr_gamma": p_bpr["gamma"],
            "linear_slope": p_lin["b_lin"],
        },
        "proj_fn": lambda vot_mult=1.0, occ_mult=1.0: _s1_project(d, pol, art_g, theta_g, f_bpr_g, vot_mult=vot_mult, occ_mult=occ_mult)[0],
    }


# =============================================================================
# STEP 2: VOLUNTARY COMMERCIAL REBATE -- LOCAL IV / MTE
# =============================================================================

def _s2_fit_propensity(d, mask, link="probit"):
    m = mask & (d["Z"] > 0.0)
    use_quad = (link == "probit_quad")
    def _X(z_v, d_v, s_v):
        cols = [np.ones(len(z_v)), z_v / 1000.0]
        if use_quad: cols.append((z_v / 1000.0) ** 2)
        cols.append(d_v)
        for k in range(1, len(S2_SECTORS)): cols.append((s_v == k).astype(np.float64))
        return np.column_stack(cols)
    X = _X(d["Z"][m], d["dist"][m], d["sec"][m])
    y_d = d["D"][m]
    def _cdf(eta):
        return stats.norm.cdf(np.clip(eta, -8.0, 8.0)) if "probit" in link else special.expit(np.clip(eta, -12.0, 12.0))
    def nll(b):
        p = np.clip(_cdf(X @ b), 1e-7, 1.0 - 1e-7)
        return -float(np.sum(y_d * np.log(p) + (1.0 - y_d) * np.log(1.0 - p)))
    b = optimize.minimize(nll, np.zeros(X.shape[1]), method="BFGS").x
    return (lambda z_v, d_v, s_v: np.where(z_v <= 0.0, 0.0, _cdf(_X(z_v, d_v, s_v) @ b))), b


def _s2_eval_mte(d, mask, link="probit", mte_form="poly2", weighted=False):
    pred_p, b_prop = _s2_fit_propensity(d, mask, link=link)
    p_hat = pred_p(d["Z"][mask], d["dist"][mask], d["sec"][mask])
    y, dist, sec, wv = d["y"][mask], d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
    w = d["emp"][mask] if weighted else np.ones(len(y))
    sw = np.sqrt(w)
    X_ctrl = np.column_stack(
        [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
        + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )

    if mte_form == "exp_mte":
        def _sse(lam):
            X = np.column_stack([X_ctrl, -(1.0 - np.exp(-lam * p_hat)) / lam])
            b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
            r = (y - X @ b) * sw
            return float(np.dot(r, r))
        lam_h = float(optimize.minimize_scalar(_sse, bounds=(0.15, 6.0), method="bounded").x)
        X = np.column_stack([X_ctrl, -(1.0 - np.exp(-lam_h * p_hat)) / lam_h])
        b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        A_h = float(b[-1])
        return pred_p, (lambda pv: A_h * (1.0 - np.exp(-lam_h * pv)) / lam_h), b[:X_ctrl.shape[1]], {"A": A_h, "lam": lam_h, "b_prop": b_prop.tolist()}

    if mte_form == "poly2":
        _Kb = lambda pv: np.column_stack([pv, pv ** 2])
    elif mte_form == "poly3":
        _Kb = lambda pv: np.column_stack([pv, pv ** 2, pv ** 3])
    elif mte_form == "spline_3":
        _Kb = lambda pv: np.column_stack([pv, np.maximum(0.0, pv - 0.30) ** 2, np.maximum(0.0, pv - 0.60) ** 2])
    elif mte_form == "spline_4":
        _Kb = lambda pv: np.column_stack([pv, np.maximum(0.0, pv - 0.25) ** 2, np.maximum(0.0, pv - 0.50) ** 2, np.maximum(0.0, pv - 0.72) ** 2])
    elif mte_form == "heckman_norm":
        def _phi_inv(pv):
            out = np.zeros_like(pv, dtype=np.float64)
            pos = (pv > 1e-6) & (pv < 1.0 - 1e-6)
            out[pos] = stats.norm.pdf(stats.norm.ppf(pv[pos]))
            return out
        _Kb = lambda pv: np.column_stack([pv, _phi_inv(pv)])
    elif mte_form == "linear_2sls":
        _Kb = lambda pv: pv[:, None]
    else:
        raise ValueError(mte_form)

    X = np.column_stack([X_ctrl, -_Kb(p_hat)])
    b, _, _, _ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    b_ctrl, b_k = b[:X_ctrl.shape[1]], b[X_ctrl.shape[1]:]
    return pred_p, (lambda pv: _Kb(pv) @ b_k), b_ctrl, {"b_k": b_k.tolist(), "b_prop": b_prop.tolist()}


def _s2_project(d, pred_p, K_fn, val_mult=1.0):
    tv = d["trip_val"] * val_mult
    out, takeup, gross_m, rebate_m, avg_trips = {}, {}, {}, {}, {}
    for p in PRECINCTS:
        sc = d["sched_2027"][p]
        ph = pred_p(np.full(len(sc["emp"]), sc["rebate"]), sc["dist"], sc["sec"])
        k_val = K_fn(ph)
        g_aud = float(np.sum(sc["emp"] * tv * k_val))
        r_aud = float(np.sum(sc["emp"] * ph * sc["rebate"]))
        out[p] = float((g_aud - r_aud) / 1e6)
        gross_m[p] = float(g_aud / 1e6)
        rebate_m[p] = float(r_aud / 1e6)
        takeup[p] = float(np.sum(sc["emp"] * ph) / np.sum(sc["emp"]))
        avg_trips[p] = float(np.sum(sc["emp"] * k_val) / np.sum(sc["emp"]))
    return out, {"takeup": takeup, "gross_m": gross_m, "rebate_m": rebate_m, "avg_trips_avoided": avg_trips}


def _s2_eval_binned_itt(d, mask):
    pred_p, _ = _s2_fit_propensity(d, mask, link="probit")
    y, Z, dist, sec, wv = d["y"][mask], d["Z"][mask], d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
    X_ctrl = np.column_stack(
        [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
        + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )
    Z_dums = np.column_stack([(Z == zt).astype(np.float64) for zt in S2_REBATE_TIERS[1:]])
    X = np.column_stack([X_ctrl, -Z_dums])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    itt_k = np.concatenate([[0.0], b[X_ctrl.shape[1]:]])
    p_knots = np.array([0.0] + [float(np.mean(d["D"][mask & (d["Z"] == zt)])) for zt in S2_REBATE_TIERS[1:]])
    return pred_p, (lambda pv: np.interp(pv, p_knots, itt_k)), b[:X_ctrl.shape[1]]


def _s2_eval_observational(d, mask, adjust_X=True):
    pred_p, _ = _s2_fit_propensity(d, mask, link="probit")
    y, D = d["y"][mask], d["D"][mask]
    if not adjust_X:
        eff = float(np.mean(y[D < 0.5]) - np.mean(y[D > 0.5]))
        b_ctrl = None
    else:
        dist, sec, wv = d["dist"][mask], d["sec"][mask], d["wave"][mask] % 2
        X = np.column_stack(
            [np.ones(len(y)), dist, (wv == 1).astype(np.float64)]
            + [(sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
            + [-D]
        )
        b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
        eff, b_ctrl = float(b[-1]), b[:-1]
    return pred_p, (lambda pv: eff * pv), b_ctrl, eff


def solve_step2(d):
    m_all = np.ones(len(d["year"]), dtype=bool)
    m2526, m26 = d["year"] >= 2025, d["year"] == 2026

    p_g, k_g, _, par_g = _s2_eval_mte(d, m_all, link="probit", mte_form="poly2")
    golden, g_detail = _s2_project(d, p_g, k_g)
    _, _, _, par_exp = _s2_eval_mte(d, m_all, link="probit", mte_form="exp_mte")

    variants = {
        "V_S2_liv_poly2_probit": golden,
        "V_S2_liv_poly2_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="poly2")[:2])[0],
        "V_S2_liv_poly2_quadp": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit_quad", mte_form="poly2")[:2])[0],
        "V_S2_liv_poly2_w": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="poly2", weighted=True)[:2])[0],
        "V_S2_liv_poly3_probit": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="poly3")[:2])[0],
        "V_S2_liv_poly3_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="poly3")[:2])[0],
        "V_S2_liv_spline3": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="spline_3")[:2])[0],
        "V_S2_liv_spline3_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="spline_3")[:2])[0],
        "V_S2_liv_spline4": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="spline_4")[:2])[0],
        "V_S2_liv_exp_mte": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="exp_mte")[:2])[0],
        "V_S2_liv_exp_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="exp_mte")[:2])[0],
        "V_S2_heckman_norm": _s2_project(d, *_s2_eval_mte(d, m_all, link="probit", mte_form="heckman_norm")[:2])[0],
        "V_S2_heckman_logit": _s2_project(d, *_s2_eval_mte(d, m_all, link="logit", mte_form="heckman_norm")[:2])[0],
        "V_S2_binned_itt": _s2_project(d, *_s2_eval_binned_itt(d, m_all)[:2])[0],
        "V_S2_liv_2526": _s2_project(d, *_s2_eval_mte(d, m2526, link="probit", mte_form="poly2")[:2])[0],
        "V_S2_liv_2026": _s2_project(d, *_s2_eval_mte(d, m26, link="probit", mte_form="poly2")[:2])[0],
    }

    p_dir, k_dir, _, eff_dir = _s2_eval_observational(d, m_all, adjust_X=False)
    direct = _s2_project(d, p_dir, k_dir)[0]
    p_rig, k_rig, _, eff_rig = _s2_eval_observational(d, m_all, adjust_X=True)
    rigorous = _s2_project(d, p_rig, k_rig)[0]
    p_2sls, k_2sls, _, par_2sls = _s2_eval_mte(d, m_all, link="probit", mte_form="linear_2sls")
    over = _s2_project(d, p_2sls, k_2sls)[0]
    p_2sls_pos, k_2sls_pos, _, par_2sls_pos = _s2_eval_mte(d, d["Z"] > 0.0, link="probit", mte_form="linear_2sls")
    ofs = _s2_project(d, p_2sls_pos, k_2sls_pos)[0]

    # F2: 2024-2025 train -> 2026 randomized tier ITT drops
    tr, te = d["year"] < 2026, d["year"] == 2026
    te_dist, te_sec, te_wv = d["dist"][te], d["sec"][te], d["wave"][te] % 2
    X_te = np.column_stack(
        [np.ones(np.sum(te)), te_dist, (te_wv == 1).astype(np.float64)]
        + [(te_sec == k).astype(np.float64) for k in range(1, len(S2_SECTORS))]
    )
    y_te, Z_te = d["y"][te], d["Z"][te]

    def _f2_mae(pred_p_fn, K_fn, b_c, raw_y0=None):
        ph_te = pred_p_fn(Z_te, te_dist, te_sec)
        y0_hat = np.full(len(y_te), raw_y0) if b_c is None else (X_te @ b_c)
        y_pred = y0_hat - K_fn(ph_te)
        obs_z0 = float(np.mean(y_te[Z_te == 0.0]))
        prd_z0 = float(np.mean(y_pred[Z_te == 0.0]))
        return float(np.mean([
            abs((float(np.mean(y_pred[Z_te == zt])) - prd_z0) - (float(np.mean(y_te[Z_te == zt])) - obs_z0))
            for zt in S2_REBATE_TIERS[1:]
        ]))

    pg_t, kg_t, bcg_t, _ = _s2_eval_mte(d, tr, link="probit", mte_form="poly2")
    pd_t, kd_t, _, _ = _s2_eval_observational(d, tr, adjust_X=False)
    pr_t, kr_t, bcr_t, _ = _s2_eval_observational(d, tr, adjust_X=True)
    p2_t, k2_t, bc2_t, _ = _s2_eval_mte(d, tr, link="probit", mte_form="linear_2sls")
    p2p_t, k2p_t, bc2p_t, _ = _s2_eval_mte(d, tr & (d["Z"] > 0.0), link="probit", mte_form="linear_2sls")
    y0_raw_tr = float(np.mean(d["y"][tr & (d["Z"] == 0.0)]))

    f2 = {
        "golden": _f2_mae(pg_t, kg_t, bcg_t),
        "direct": _f2_mae(pd_t, kd_t, None, raw_y0=y0_raw_tr),
        "rigorous": _f2_mae(pr_t, kr_t, bcr_t),
        "ofs": _f2_mae(p2p_t, k2p_t, bc2p_t),
        "cutoff": _f2_mae(p2_t, k2_t, bc2_t),
        "over": _f2_mae(p2_t, k2_t, bc2_t),
    }

    return {
        "golden": golden, "detail": g_detail, "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "cutoff": over, "over": over, "f2": f2,
        "params": {
            "poly2_b1": float(par_g["b_k"][0]), "poly2_b2": float(par_g["b_k"][1]),
            "probit_b": [round(float(x), 4) for x in par_g["b_prop"]],
            "exp_mte_A": float(par_exp["A"]), "exp_mte_lam": float(par_exp["lam"]),
            "obs_ols_eff": float(eff_rig), "raw_diff_eff": float(eff_dir),
            "linear_2sls_late": float(par_2sls["b_k"][0]),
            "linear_2sls_pos_late": float(par_2sls_pos["b_k"][0]),
        },
        "proj_fn": lambda val_mult=1.0: _s2_project(d, p_g, k_g, val_mult=val_mult)[0],
    }


# =============================================================================
# STEP 3: SUBSURFACE CULVERT RENEWAL -- LEFT-TRUNCATED + INTERVAL-CENSORED
# =============================================================================

def _surv_fn(t, family, params):
    t = np.maximum(t, 1e-6)
    if family == "weibull":
        k, eta = params
        return np.exp(-((t / eta) ** k))
    if family == "gamma":
        k, theta = params
        return stats.gamma.sf(t, a=k, scale=theta)
    if family == "piecewise":
        knots, rates = params
        edges = [0.0] + list(knots) + [1e9]
        H = np.zeros_like(t, dtype=np.float64)
        for j, r in enumerate(rates):
            H += r * np.clip(t - edges[j], 0.0, edges[j + 1] - edges[j])
        return np.exp(-H)
    raise ValueError(family)


def _fit_s3(a_en, a_L, a_R, failed, soil, family="weibull",
            left_trunc=True, interval_cens=True, pooled_soil=False,
            common_shape=True, use_midpoint=False, knots=None, weights=None):
    w_all = np.ones_like(a_en) if weights is None else weights / np.mean(weights)

    def _fit_one(en, L, R, fl, w):
        if family == "weibull":
            def nll(p):
                k, eta = math.exp(p[0]), math.exp(p[1])
                S_en = _surv_fn(en, "weibull", (k, eta)) if left_trunc else np.ones_like(en)
                if interval_cens:
                    lik_f = np.clip((_surv_fn(L, "weibull", (k, eta)) - _surv_fn(R, "weibull", (k, eta))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                    lik_c = np.clip(_surv_fn(R, "weibull", (k, eta)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                else:
                    t_e = np.maximum(0.5 * (L + R) if use_midpoint else R, en + 1e-4 if left_trunc else 1e-4)
                    S_t = _surv_fn(t_e, "weibull", (k, eta))
                    h_t = (k / eta) * ((t_e / eta) ** (k - 1.0))
                    lik_f = np.clip((h_t * S_t) / np.maximum(S_en, 1e-12), 1e-12, 1e6)
                    lik_c = np.clip(_surv_fn(R, "weibull", (k, eta)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(2.6), math.log(24.0)], method="Nelder-Mead", options={"maxiter": 2000})
            return (math.exp(res.x[0]), math.exp(res.x[1]))

        if family == "gamma":
            def nll(p):
                k, th = math.exp(p[0]), math.exp(p[1])
                S_en = _surv_fn(en, "gamma", (k, th)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "gamma", (k, th)) - _surv_fn(R, "gamma", (k, th))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "gamma", (k, th)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            res = optimize.minimize(nll, [math.log(6.0), math.log(4.0)], method="Nelder-Mead", options={"maxiter": 2500})
            return (math.exp(res.x[0]), math.exp(res.x[1]))

        if family == "piecewise":
            n_k = int(knots) if isinstance(knots, int) else len(knots or [1, 2, 3, 4])
            f_ages = R[fl > 0.5]
            qs = np.linspace(0.0, 1.0, n_k + 2)[1:-1]
            kns = sorted(set(round(float(x), 3) for x in np.quantile(f_ages, qs)))
            def nll(p):
                rates = np.exp(np.clip(p, -9.0, 1.5))
                S_en = _surv_fn(en, "piecewise", (kns, rates)) if left_trunc else np.ones_like(en)
                lik_f = np.clip((_surv_fn(L, "piecewise", (kns, rates)) - _surv_fn(R, "piecewise", (kns, rates))) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                lik_c = np.clip(_surv_fn(R, "piecewise", (kns, rates)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                return -float(np.sum(w * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c)))) + 0.01 * float(np.sum(np.diff(p) ** 2))
            res = optimize.minimize(nll, np.linspace(-5.2, -2.0, len(kns) + 1), method="BFGS")
            return (kns, np.exp(np.clip(res.x, -9.0, 1.5)).tolist())

        raise ValueError(family)

    if common_shape and (not pooled_soil) and family == "weibull":
        def nll_joint(p):
            shape_v = math.exp(p[0])
            tot = 0.0
            for s in range(3):
                ms = soil == s
                en, L, R, fl, ww = a_en[ms], a_L[ms], a_R[ms], failed[ms], w_all[ms]
                sc_v = math.exp(p[1 + s])
                par = (shape_v, sc_v)
                S_en = _surv_fn(en, "weibull", par) if left_trunc else np.ones_like(en)
                if interval_cens:
                    lik_f = np.clip((_surv_fn(L, "weibull", par) - _surv_fn(R, "weibull", par)) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                    lik_c = np.clip(_surv_fn(R, "weibull", par) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                else:
                    t_e = np.maximum(0.5 * (L + R) if use_midpoint else R, en + 1e-4 if left_trunc else 1e-4)
                    S_t = _surv_fn(t_e, "weibull", par)
                    h_t = (shape_v / sc_v) * ((t_e / sc_v) ** (shape_v - 1.0))
                    lik_f = np.clip((h_t * S_t) / np.maximum(S_en, 1e-12), 1e-12, 1e6)
                    lik_c = np.clip(_surv_fn(R, "weibull", par) / np.maximum(S_en, 1e-12), 1e-12, 1.0)
                tot -= float(np.sum(ww * np.where(fl > 0.5, np.log(lik_f), np.log(lik_c))))
            return tot
        res = optimize.minimize(nll_joint, [math.log(2.7), math.log(16.0), math.log(28.0), math.log(42.0)], method="BFGS")
        sh = math.exp(res.x[0])
        return {s: (sh, math.exp(res.x[1 + s])) for s in range(3)}

    if pooled_soil:
        par = _fit_one(a_en, a_L, a_R, failed, w_all)
        return {0: par, 1: par, 2: par}
    return {s: _fit_one(a_en[soil == s], a_L[soil == s], a_R[soil == s], failed[soil == s], w_all[soil == s]) for s in range(3)}


def _s3_project(d, family, soil_params, use_cmms_age=False, cost_mult=1.0):
    active = d["failed"] == 0
    ages = d["cmms_age_2027"] if use_cmms_age else d["age_2027"]
    out, active_cnt, exp_fails, mean_age = {}, {}, {}, {}
    for pi, p in enumerate(PRECINCTS):
        m = active & (d["precinct"] == pi)
        active_cnt[p] = int(np.sum(m))
        mean_age[p] = float(np.mean(ages[m])) if np.any(m) else 0.0
        tot_k, tot_f = 0.0, 0.0
        for s in range(3):
            ms = m & (d["soil"] == s)
            if not np.any(ms):
                continue
            a_now = ages[ms]
            S_now = _surv_fn(a_now, family, soil_params[s])
            S_nxt = _surv_fn(a_now + 1.0, family, soil_params[s])
            p_fail = np.clip(1.0 - S_nxt / np.maximum(S_now, 1e-12), 0.0, 1.0)
            tot_f += float(np.sum(p_fail))
            tot_k += float(np.sum(p_fail * d["rep_cost_k"][ms] * cost_mult))
        out[p] = float(tot_k / 1000.0)
        exp_fails[p] = float(tot_f)
    return out, {"active_cnt": active_cnt, "exp_fails": exp_fails, "mean_age": mean_age}


def solve_step3(d):
    a_en, a_L, a_R, fl, soil, rc = d["a_entry"], d["a_L"], d["a_R"], d["failed"], d["soil"], d["rep_cost_k"]

    par_g = _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, True)
    golden, g_detail = _s3_project(d, "weibull", par_g)

    m22 = (~((fl == 1) & (d["fail_cal"] < 2022.0)))
    en22 = np.maximum(2022.0, d["inst_yr"][m22]) - d["inst_yr"][m22]
    L22 = np.maximum(en22, a_L[m22])
    R22 = np.maximum(en22 + 0.05, a_R[m22])
    fl22, soil22 = fl[m22], soil[m22]

    variants = {
        "V_S3_weib_aft_lt_ic": golden,
        "V_S3_weib_strat_lt_ic": _s3_project(d, "weibull", _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, False))[0],
        "V_S3_weib_aft_lt_w": _s3_project(d, "weibull", _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, True, weights=rc))[0],
        "V_S3_weib_strat_lt_w": _s3_project(d, "weibull", _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, True, False, False, weights=rc))[0],
        "V_S3_weib_aft_lt_mid": _s3_project(d, "weibull", _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, False, False, True, use_midpoint=True))[0],
        "V_S3_weib_strat_lt_mid": _s3_project(d, "weibull", _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, False, False, False, use_midpoint=True))[0],
        "V_S3_pw5_lt_w": _s3_project(d, "piecewise", _fit_s3(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=5, weights=rc))[0],
        "V_S3_gamma_strat_lt_ic": _s3_project(d, "gamma", _fit_s3(a_en, a_L, a_R, fl, soil, "gamma", True, True, False, False))[0],
        "V_S3_gamma_strat_w": _s3_project(d, "gamma", _fit_s3(a_en, a_L, a_R, fl, soil, "gamma", True, True, False, False, weights=rc))[0],
        "V_S3_pw4_lt_ic": _s3_project(d, "piecewise", _fit_s3(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=4))[0],
        "V_S3_pw5_lt_ic": _s3_project(d, "piecewise", _fit_s3(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=5))[0],
        "V_S3_pw6_lt_ic": _s3_project(d, "piecewise", _fit_s3(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=6))[0],
        "V_S3_pw4_lt_w": _s3_project(d, "piecewise", _fit_s3(a_en, a_L, a_R, fl, soil, "piecewise", True, True, False, False, knots=4, weights=rc))[0],
        "V_S3_gamma_2226_lt_ic": _s3_project(d, "gamma", _fit_s3(en22, L22, R22, fl22, soil22, "gamma", True, True, False, False))[0],
    }

    par_dir = _fit_s3(np.zeros_like(a_en), d["a_cmms_L"], d["a_cmms_R"], fl, soil, "weibull", False, True, True, False)
    direct = _s3_project(d, "weibull", par_dir, use_cmms_age=True)[0]
    par_rig = _fit_s3(np.zeros_like(a_en), a_L, a_R, fl, soil, "weibull", False, True, False, False)
    rigorous = _s3_project(d, "weibull", par_rig)[0]
    par_ofs = _fit_s3(a_en, a_L, a_R, fl, soil, "weibull", True, True, True, False)
    ofs = _s3_project(d, "weibull", par_ofs)[0]
    over = _s3_project(d, "weibull", {0: par_g[0], 1: par_g[0], 2: par_g[0]})[0]

    # F3: 2021-2024 train -> 2025-2026 failure rates across soil x age>=15
    tr_fl = ((fl == 1) & (d["fail_cal"] < 2025.0)).astype(np.int64)
    tr_L, tr_R = np.zeros_like(a_L), np.zeros_like(a_R)
    for idx_i, r in enumerate(d["records"]):
        ins24 = [t for t in r["insp_dates"] if t < 2025.0]
        if tr_fl[idx_i] == 1:
            tr_L[idx_i], tr_R[idx_i] = r["a_L"], r["a_R"]
        else:
            last_t = ins24[-1] if ins24 else r["cmms_entry"]
            tr_L[idx_i] = max(r["a_entry"], last_t - r["inst_yr"])
            tr_R[idx_i] = max(r["a_entry"] + 0.05, last_t - r["inst_yr"])
    m_tr_in = d["inst_yr"] < 2025.0
    pg_tr = _fit_s3(a_en[m_tr_in], tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", True, True, False, True)
    pd_tr = _fit_s3(np.zeros(np.sum(m_tr_in)), np.maximum(0.0, tr_L[m_tr_in] - a_en[m_tr_in]),
                    np.maximum(0.05, tr_R[m_tr_in] - a_en[m_tr_in]), tr_fl[m_tr_in], soil[m_tr_in], "weibull", False, True, True, False)
    pr_tr = _fit_s3(np.zeros(np.sum(m_tr_in)), tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", False, True, False, False)
    po_tr = _fit_s3(a_en[m_tr_in], tr_L[m_tr_in], tr_R[m_tr_in], tr_fl[m_tr_in], soil[m_tr_in], "weibull", True, True, True, False)
    pov_tr = {0: pg_tr[0], 1: pg_tr[0], 2: pg_tr[0]}

    te_idx = [i for i, r in enumerate(d["records"]) if m_tr_in[i] and tr_fl[i] == 0 and any(t >= 2025.0 for t in r["insp_dates"])]
    def _f3_mae(sp_map, use_cmms=False):
        errs = []
        for s in range(3):
            for age_hi in (False, True):
                sub = [i for i in te_idx if soil[i] == s and ((2025.0 - d["inst_yr"][i] >= 15.0) == age_hi)]
                if len(sub) < 15:
                    continue
                obs_rate = 100.0 * float(np.mean([fl[i] for i in sub]))
                preds = []
                for i in sub:
                    r = d["records"][i]
                    a0 = (tr_L[i] - r["a_entry"]) if use_cmms else tr_L[i]
                    a1 = (r["a_R"] - r["a_entry"]) if use_cmms else r["a_R"]
                    S0 = float(_surv_fn(np.array([max(a0, 1e-4)]), "weibull", sp_map[s])[0])
                    S1 = float(_surv_fn(np.array([max(a1, a0 + 0.05)]), "weibull", sp_map[s])[0])
                    preds.append(np.clip(1.0 - S1 / max(S0, 1e-12), 0.0, 1.0))
                errs.append(abs(100.0 * float(np.mean(preds)) - obs_rate))
        return float(np.mean(errs))

    f3 = {
        "golden": _f3_mae(pg_tr),
        "direct": _f3_mae(pd_tr, use_cmms=True),
        "rigorous": _f3_mae(pr_tr),
        "ofs": _f3_mae(po_tr),
        "cutoff": _f3_mae(pr_tr),
        "over": _f3_mae(pov_tr),
    }

    return {
        "golden": golden, "detail": g_detail, "variants": variants,
        "direct": direct, "rigorous": rigorous, "ofs": ofs, "cutoff": rigorous, "over": over, "f3": f3,
        "params": {
            "weib_k": float(par_g[0][0]),
            "eta_coastal": float(par_g[0][1]),
            "eta_clay": float(par_g[1][1]),
            "eta_inland": float(par_g[2][1]),
            "rc_k_coastal": float(par_rig[0][0]),
            "rc_eta_coastal": float(par_rig[0][1]),
            "pooled_k": float(par_ofs[0][0]),
            "pooled_eta": float(par_ofs[0][1]),
            "cmms_k": float(par_dir[0][0]),
            "cmms_eta": float(par_dir[0][1]),
        },
        "proj_fn": lambda cost_mult=1.0: _s3_project(d, "weibull", par_g, cost_mult=cost_mult)[0],
    }


def _make_bands(g_map, var_maps, pad_floor=0.30, tot_pad_floor=0.70):
    bands = {}
    for p in PRECINCTS:
        vs = [m[p] for m in var_maps]
        lo, hi = min(vs + [g_map[p]]), max(vs + [g_map[p]])
        pad = max(0.25 * (hi - lo), pad_floor)
        bands[p] = [round(lo - pad, 3), round(hi + pad, 3)]
    tots = [sum(m[p] for p in PRECINCTS) for m in var_maps]
    gt = sum(g_map[p] for p in PRECINCTS)
    lo_t, hi_t = min(tots + [gt]), max(tots + [gt])
    pad_t = max(0.25 * (hi_t - lo_t), tot_pad_floor)
    bands["PORTFOLIO_TOTAL"] = [round(lo_t - pad_t, 3), round(hi_t + pad_t, 3)]
    return bands


def solve_all(target_dir, dedup=True):
    data = load_data(target_dir, dedup=dedup)
    plan, pol = data["plan"], data["policy"]
    capex_map = {p: plan[p]["capex_m"] for p in PRECINCTS}

    r1 = solve_step1(data["s1"], pol)
    r2 = solve_step2(data["s2"])
    r3 = solve_step3(data["s3"])

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_net = combine_net(g1, g2, g3)
    funded = select_funded_slate(gold_net, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
    ranked = sorted(PRECINCTS, key=lambda p: (-gold_net[p], p))

    s1_bands = _make_bands(g1, list(r1["variants"].values()), pad_floor=0.30, tot_pad_floor=0.80)
    s2_bands = _make_bands(g2, list(r2["variants"].values()), pad_floor=0.30, tot_pad_floor=0.90)
    s3_bands = _make_bands(g3, list(r3["variants"].values()), pad_floor=0.35, tot_pad_floor=0.60)

    # Cartesian cross-specification stability
    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    gold_key = tuple(sorted(funded))
    cart_flips = 0
    cart_min_margin = 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        sl = select_funded_slate(nm, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
        if tuple(sorted(sl)) != gold_key:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(abs(nm[p] - pol["min_net_floor_m"]) for p in PRECINCTS))

    # Wrong & frontier routes
    gen_s1 = {p: 0.70 * r1["direct"][p] + 0.30 * g1[p] for p in PRECINCTS}
    gen_s2 = {p: 0.70 * r2["direct"][p] + 0.30 * g2[p] for p in PRECINCTS}
    gen_s3 = {p: 0.70 * r3["direct"][p] + 0.30 * g3[p] for p in PRECINCTS}
    hedge_s1 = {p: 0.50 * r1["rigorous"][p] + 0.50 * g1[p] for p in PRECINCTS}
    hedge_s2 = {p: 0.50 * r2["rigorous"][p] + 0.50 * g2[p] for p in PRECINCTS}
    hedge_s3 = {p: 0.50 * r3["rigorous"][p] + 0.50 * g3[p] for p in PRECINCTS}

    def _route(m1, m2, m3):
        nm = combine_net(m1, m2, m3)
        sl = select_funded_slate(nm, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
        return {"s1": m1, "s2": m2, "s3": m3, "net": nm, "funded": sl, "funded_sorted": sorted(sl), "count": len(sl)}

    routes = {
        "direct": _route(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "sutva_wrong": _route(r1["sutva_wrong"], g2, g3),
        "ofs_S1": _route(r1["ofs"], g2, g3),
        "ofs_S2": _route(g1, r2["ofs"], g3),
        "ofs_S3": _route(g1, g2, r3["ofs"]),
        "over_S1": _route(r1["over"], g2, g3),
        "over_S2": _route(g1, r2["over"], g3),
        "over_S3": _route(g1, g2, r3["over"]),
        "cutoff": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff_flat_2sls_pooled": _route(r1["over"], r2["over"], r3["ofs"]),
        "generous": _route(gen_s1, gen_s2, gen_s3),
        "hedge": _route(hedge_s1, hedge_s2, hedge_s3),
    }

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        m1 = r1["rigorous"] if bits[0] else g1
        m2 = r2["rigorous"] if bits[1] else g2
        m3 = r3["rigorous"] if bits[2] else g3
        lattice[key] = combine_net(m1, m2, m3)

    # +/-10% unit-valuation & economic perturbations
    perturbs = []
    for pname, nm in [
        ("vot_plus_10pct", combine_net(r1["proj_fn"](vot_mult=1.10), g2, g3)),
        ("vot_minus_10pct", combine_net(r1["proj_fn"](vot_mult=0.90), g2, g3)),
        ("feeder_occ_plus_10pct", combine_net(r1["proj_fn"](occ_mult=1.10), g2, g3)),
        ("feeder_occ_minus_10pct", combine_net(r1["proj_fn"](occ_mult=0.90), g2, g3)),
        ("trip_value_plus_10pct", combine_net(g1, r2["proj_fn"](val_mult=1.10), g3)),
        ("trip_value_minus_10pct", combine_net(g1, r2["proj_fn"](val_mult=0.90), g3)),
        ("culvert_cost_plus_10pct", combine_net(g1, g2, r3["proj_fn"](cost_mult=1.10))),
        ("culvert_cost_minus_10pct", combine_net(g1, g2, r3["proj_fn"](cost_mult=0.90))),
    ]:
        sl = select_funded_slate(nm, capex_map, pol["min_net_floor_m"], pol["cap_budget_m"])
        perturbs.append({
            "name": pname,
            "answer": sorted(sl),
            "funded_ranked": sl,
            "same_call": tuple(sorted(sl)) == gold_key,
            "min_margin_m": round(min(abs(nm[p] - pol["min_net_floor_m"]) for p in PRECINCTS), 3),
        })

    return {
        "data": data, "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3, "gold_net": gold_net,
        "ranked": ranked, "funded": funded, "funded_sorted": sorted(funded),
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "cart_n": len(v1n) * len(v2n) * len(v3n), "cart_flips": cart_flips, "cart_min_margin": cart_min_margin,
        "routes": routes, "lattice": lattice, "perturbations": perturbs,
    }


if __name__ == "__main__":
    td = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = solve_all(td, dedup=True)
    print("Funded slate (ranked):", res["funded"])
    for p in res["ranked"]:
        print(f"  {p}: S1={res['s1_gold'][p]:6.2f}  S2={res['s2_gold'][p]:+6.2f}  S3={res['s3_gold'][p]:6.2f}  Net={res['gold_net'][p]:+6.2f}")
    print(f"Cartesian: {res['cart_n']} combos, {res['cart_flips']} flips, min margin {res['cart_min_margin']:.3f}M")
    print("Perturbation flips:", sum(1 for x in res["perturbations"] if not x["same_call"]), "of", len(res["perturbations"]))
