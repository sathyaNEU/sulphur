#!/usr/bin/env python3
"""100% blind analytical solver for ag_task2 v2 (Finnish Municipal Statistics and Register Office 2027 Equalization).

Reads ONLY the shipped input files under target/ (zero imports from core.py or pack.py).
Implements all three strictly independent steps:
  Step 1: Corporate payroll physical-workplace re-attribution (14 variants + F1)
  Step 2: Micro-enterprise Q3-2025 rotating-panel survey redesign bridge (14 variants + F2)
  Step 3: Two-source complete Treasury frame x partial e-HR cell stratification (14 variants + F3)
Plus 2,744 Cartesian combinations, frontier wrong routes, 8-node lattice, and +/-10% perturbations.
"""
import csv
import datetime as dt
import itertools
import math
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import minimize

REGIONS = ("UUSI-HEL", "PIRK-TAM", "VARS-TUR", "POHJ-OUL", "KESK-JYV", "LAPL-ROV")
SECTORS = ("RETAIL_LOG", "FOREST_IND", "SERVICES_TECH")
INST_GROUPS = ("HEALTH_WELFARE", "EDUCATION_RESEARCH", "MUNICIPAL_ADMIN", "PUBLIC_UTILITIES")


def parse_date(s):
    s = str(s).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def classify_tier(v, t1=120.0, t2=85.0):
    if v >= t1:
        return "TIER_1_EXPANSION"
    if v >= t2:
        return "TIER_2_STANDARD"
    return "TIER_3_MAINTENANCE"


def call_dict(tot_map, t1=120.0, t2=85.0):
    return {r: classify_tier(float(tot_map[r]), t1, t2) for r in REGIONS}


def combine_tot(m1, m2, m3):
    return {r: float(m1[r] + m2[r] + m3[r]) for r in REGIONS}


def allocate_fund(tot_map, fund_m=300.0):
    s = sum(float(tot_map[r]) for r in REGIONS)
    return {r: float(fund_m * tot_map[r] / s) for r in REGIONS}


def load_data(target_dir, dedup=True):
    controls = {}

    xwalk = {}
    with open(os.path.join(target_dir, "district_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_district_code"].strip()] = r["canonical_district_code"].strip()
    canon = lambda c: xwalk.get(c.strip(), c.strip())

    # 1. Equalization plan (filter APPROVED_2027)
    wb_p = openpyxl.load_workbook(os.path.join(target_dir, "equalization_district_plan_2027.xlsx"), data_only=True)
    ws_p = wb_p["District_Equalization_Plan"]
    hp = [c.value for c in ws_p[1]]
    plan, drafts_p = {}, 0
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hp, row))
        if rec["status"] != "APPROVED_2027":
            drafts_p += 1
            continue
        rc = canon(rec["district_code"])
        plan[rc] = {
            "schedule_id": rec["schedule_id"],
            "district_code": rc,
            "district_name": rec["district_name"],
            "fund_eur_m": float(rec["equalization_fund_eur_m"]),
            "line_t1": float(rec["tier1_expansion_cutoff_k_fte"]),
            "line_t2": float(rec["tier2_standard_cutoff_k_fte"]),
        }
    p0 = plan[REGIONS[0]]
    policy = {"fund_eur_m": p0["fund_eur_m"], "line_t1": p0["line_t1"], "line_t2": p0["line_t2"]}
    controls["active_districts"] = len(plan)
    controls["drafts_dropped_plan"] = drafts_p

    # 2. 2027 Household frame (filter APPROVED_2027)
    wb_hh = openpyxl.load_workbook(os.path.join(target_dir, "household_frame_2027.xlsx"), data_only=True)
    ws_hh = wb_hh["Household_Frame_2027"]
    hhh = [c.value for c in ws_hh[1]]
    pop_frame_2027 = {r: {} for r in REGIONS}
    drafts_hh = 0
    for row in ws_hh.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hhh, row))
        if rec["status"] != "APPROVED_2027":
            drafts_hh += 1
            continue
        rc = canon(rec["district_code"])
        pop_frame_2027[rc][rec["urbanicity_stratum"].strip()] = float(rec["working_age_households_k_2027"])
    controls["drafts_dropped_hh"] = drafts_hh

    # 3. Step 1: Corporate payroll + Workplace directory + Site reconciliation
    seen_p, p_raw, p_dup, p_sl, p_leg = set(), 0, 0, 0, 0
    emp_map = {}
    with open(os.path.join(target_dir, "incomes_register_payroll_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            p_raw += 1
            oid = r["payroll_obs_id"].strip()
            if dedup and oid in seen_p:
                p_dup += 1
                continue
            seen_p.add(oid)
            if "/" in r["filing_date"]:
                p_sl += 1
            _ = parse_date(r["filing_date"])
            if r["filing_district_code"].strip() in xwalk:
                p_leg += 1
            eid = r["employer_id"].strip()
            yr = int(r["tax_year"])
            fd = canon(r["filing_district_code"])
            fte = float(r["annual_active_fte"])
            if eid not in emp_map:
                emp_map[eid] = {
                    "employer_id": eid,
                    "sector": r["industry_sector"].strip(),
                    "payroll_channel": r["payroll_channel"].strip(),
                    "fte_by_yr": defaultdict(list),
                    "fd_by_yr": {},
                }
            emp_map[eid]["fte_by_yr"][yr].append(fte)
            emp_map[eid]["fd_by_yr"][yr] = fd

    seen_s, s_raw, s_dup, s_sl = set(), 0, 0, 0
    sites = []
    with open(os.path.join(target_dir, "workplace_establishment_directory_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s_raw += 1
            sid = r["site_id"].strip()
            if dedup and sid in seen_s:
                s_dup += 1
                continue
            seen_s.add(sid)
            if "/" in r["status_updated_date"]:
                s_sl += 1
            _ = parse_date(r["status_updated_date"])
            sites.append({
                "site_id": sid,
                "employer_id": r["employer_id"].strip(),
                "site_district": canon(r["site_district_code"]),
                "site_role": r["site_role"].strip(),
                "site_status": r["site_status"].strip(),
                "floor_sqm": float(r["floor_area_sqm"]),
            })

    sites_by_emp = defaultdict(list)
    for s in sites:
        sites_by_emp[s["employer_id"]].append(s)

    employers = []
    for eid in sorted(emp_map.keys()):
        em = emp_map[eid]
        slist = sites_by_emp[eid]
        act_s = [x for x in slist if x["site_status"] == "ACTIVE"]
        is_multi = 1 if any(x["site_role"] == "HEAD_OFFICE" for x in act_s) else 0
        hq_s = [x for x in act_s if x["site_role"] in ("HEAD_OFFICE", "SINGLE_SITE")]
        hq_d = hq_s[0]["site_district"] if hq_s else em["fd_by_yr"][2026]
        employers.append({
            "employer_id": eid,
            "sector": em["sector"],
            "payroll_channel": em["payroll_channel"],
            "is_multi": is_multi,
            "hq_district": hq_d,
            "filing_district_2024": em["fd_by_yr"][2024],
            "filing_district_2025": em["fd_by_yr"][2025],
            "filing_district_2026": em["fd_by_yr"][2026],
            "fte_2026": float(np.sum(em["fte_by_yr"][2026])) if not dedup else float(em["fte_by_yr"][2026][0]),
        })

    recon, rc_sl = [], 0
    with open(os.path.join(target_dir, "site_workforce_reconciliation_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if "/" in r["audit_date"]:
                rc_sl += 1
            _ = parse_date(r["audit_date"])
            recon.append({
                "employer_id": r["employer_id"].strip(),
                "site_id": r["site_id"].strip(),
                "site_district": canon(r["site_district_code"]),
                "site_role": r["site_role"].strip(),
                "site_status": r["site_status"].strip(),
                "floor_sqm": float(r["floor_area_sqm"]),
                "verified_fte_2026": float(r["verified_fte_2026"]),
            })

    controls.update({
        "s1_employers": len(employers),
        "s1_payroll_raw": p_raw, "s1_payroll_clean": p_raw - p_dup, "s1_payroll_dups": p_dup,
        "s1_payroll_slash": p_sl, "s1_payroll_legacy": p_leg,
        "s1_sites_raw": s_raw, "s1_sites_clean": len(sites), "s1_sites_dups": s_dup,
        "s1_recon_rows": len(recon),
    })

    # 4. Step 2: Micro-enterprise rotating-panel survey
    seen_2, s2_raw, s2_dup, s2_sl, s2_leg = set(), 0, 0, 0, 0
    s2_rows = []
    with open(os.path.join(target_dir, "micro_labour_panel_survey_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_raw += 1
            oid = r["segment_obs_id"].strip()
            if dedup and oid in seen_2:
                s2_dup += 1
                continue
            seen_2.add(oid)
            if "/" in r["quarter_end_date"]:
                s2_sl += 1
            _ = parse_date(r["quarter_end_date"])
            if r["district_code"].strip() in xwalk:
                s2_leg += 1
            yr = int(r["survey_year"])
            qtr = int(r["survey_quarter"])
            q_idx = (yr - 2024) * 4 + (qtr - 1)
            s2_rows.append((
                oid, yr, qtr, q_idx, canon(r["district_code"]),
                r["urbanicity_stratum"].strip(), r["collection_mode"].strip(),
                int(r["rotation_wave"]), int(r["households_interviewed"]), int(r["active_micro_fte_count"]),
            ))
    controls.update({
        "s2_raw_rows": s2_raw, "s2_clean_rows": len(s2_rows), "s2_dups_dropped": s2_dup,
        "s2_slash_dates": s2_sl, "s2_legacy_mapped": s2_leg,
    })

    # 5. Step 3: Municipal Treasury frame + Public e-HR sub-register
    frame_rows, tr_leg = [], 0
    with open(os.path.join(target_dir, "municipal_treasury_headcount_totals_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            _ = parse_date(r["quarter_end_date"])
            if r["district_code"].strip() in xwalk:
                tr_leg += 1
            frame_rows.append((
                int(r["fiscal_year"]), int(r["fiscal_quarter"]),
                canon(r["district_code"]), r["institution_group"].strip(),
                float(r["total_public_fte"]),
            ))

    seen_3, s3_raw, s3_dup, s3_sl, s3_leg = set(), 0, 0, 0, 0
    subreg_rows = []
    with open(os.path.join(target_dir, "public_hr_detailed_subregister_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s3_raw += 1
            oid = r["ehr_obs_id"].strip()
            if dedup and oid in seen_3:
                s3_dup += 1
                continue
            seen_3.add(oid)
            if "/" in r["quarter_end_date"]:
                s3_sl += 1
            _ = parse_date(r["quarter_end_date"])
            if r["district_code"].strip() in xwalk:
                s3_leg += 1
            subreg_rows.append((
                r["agency_id"].strip(), int(r["fiscal_year"]), int(r["fiscal_quarter"]),
                canon(r["district_code"]), r["institution_group"].strip(),
                float(r["agency_total_fte"]), float(r["core_statutory_fte"]),
                float(r["fixed_term_project_fte"]), float(r["external_contractor_fte"]),
            ))
    controls.update({
        "s3_frame_rows": len(frame_rows), "s3_frame_legacy": tr_leg,
        "s3_raw_rows": s3_raw, "s3_clean_rows": len(subreg_rows), "s3_dups_dropped": s3_dup,
        "s3_slash_dates": s3_sl, "s3_legacy_mapped": s3_leg,
    })

    return {
        "plan": plan, "policy": policy, "controls": controls,
        "s1": {"employers": employers, "sites": sites, "recon": recon},
        "s2": {"rows": s2_rows, "pop_frame_2027": pop_frame_2027},
        "s3": {"frame_rows": frame_rows, "subreg_rows": subreg_rows},
    }


# =============================================================================
# STEP 1 SOLVER (Corporate Payroll Physical-Workplace Re-Attribution)
# =============================================================================

def solve_step1(d1):
    emps, sites, recon = d1["employers"], d1["sites"], d1["recon"]
    emp_by_id = {e["employer_id"]: e for e in emps}
    sites_by_emp = defaultdict(list)
    for s in sites:
        sites_by_emp[s["employer_id"]].append(s)
    recon_by_emp = defaultdict(list)
    for rc in recon:
        recon_by_emp[rc["employer_id"]].append(rc)

    train_hq_y, train_X, train_w, train_sec, train_nbr = [], [], [], [], []
    branch_flr_x, branch_fte_y = [], []
    for eid in sorted(recon_by_emp.keys()):
        rlist = recon_by_emp[eid]
        e = emp_by_id[eid]
        act = [x for x in rlist if x["site_status"] == "ACTIVE"]
        tot_v = sum(x["verified_fte_2026"] for x in act)
        if tot_v <= 0:
            continue
        hq_v = sum(x["verified_fte_2026"] for x in act if x["site_role"] == "HEAD_OFFICE")
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        n_br = len(brs)
        if n_br == 0:
            continue
        sec = e["sector"]
        train_hq_y.append(np.clip(hq_v / tot_v, 0.01, 0.99))
        train_X.append([1.0, math.log(float(n_br)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
        train_w.append(tot_v)
        train_sec.append(sec)
        train_nbr.append(n_br)
        if (tot_v - hq_v) > 1.0 and n_br >= 2:
            m_lf = float(np.mean([math.log(max(b["floor_sqm"], 1.0)) for b in brs]))
            m_ly = float(np.mean([math.log(max(b["verified_fte_2026"], 0.1)) for b in brs]))
            for b in brs:
                branch_flr_x.append(math.log(max(b["floor_sqm"], 1.0)) - m_lf)
                branch_fte_y.append(math.log(max(b["verified_fte_2026"], 0.1)) - m_ly)

    X_tr = np.asarray(train_X, dtype=float)
    y_tr = np.asarray(train_hq_y, dtype=float)
    w_tr = np.asarray(train_w, dtype=float)
    bx, by = np.asarray(branch_flr_x, dtype=float), np.asarray(branch_fte_y, dtype=float)
    gamma_hat = float(np.dot(bx, by) / max(np.dot(bx, bx), 1e-9))

    def _frac_logit(X, y, w=None, l2=0.0):
        wt = np.ones(len(y)) if w is None else w / np.mean(w)
        def fg(b):
            eta = np.clip(X @ b, -20.0, 20.0)
            p = 1.0 / (1.0 + np.exp(-eta))
            loss = -float(np.sum(wt * (y * np.log(p + 1e-12) + (1.0 - y) * np.log(1.0 - p + 1e-12))))
            grad = X.T @ (wt * (p - y))
            if l2 > 0:
                loss += 0.5 * l2 * float(np.dot(b[1:], b[1:]))
                grad[1:] += l2 * b[1:]
            return loss, grad
        return minimize(fg, np.zeros(X.shape[1]), jac=True, method="BFGS").x

    b_qmle = _frac_logit(X_tr, y_tr)
    b_qmle_w = _frac_logit(X_tr, y_tr, w=w_tr)
    b_qmle_r = _frac_logit(X_tr, y_tr, l2=2.0)
    logit_y = np.log(y_tr / (1.0 - y_tr))
    b_ols_logit = np.linalg.lstsq(X_tr, logit_y, rcond=None)[0]
    W_sqrt = np.sqrt(w_tr)[:, None]
    b_wls_logit = np.linalg.lstsq(X_tr * W_sqrt, logit_y * W_sqrt[:, 0], rcond=None)[0]
    b_lin_ols = np.linalg.lstsq(X_tr, y_tr, rcond=None)[0]
    b_lin_wls = np.linalg.lstsq(X_tr * W_sqrt, y_tr * W_sqrt[:, 0], rcond=None)[0]

    cell_hq = defaultdict(list)
    for sec, nb, yv, wv in zip(train_sec, train_nbr, y_tr, w_tr):
        cell_hq[(sec, 0 if nb <= 3 else (1 if nb <= 5 else 2))].append((yv, wv))
    cell_hq_mean = {k: float(np.mean([v[0] for v in vs])) for k, vs in cell_hq.items()}
    cell_hq_wmean = {k: float(sum(v[0] * v[1] for v in vs) / sum(v[1] for v in vs)) for k, vs in cell_hq.items()}
    sec_hq_mean = {s: float(np.mean([yv for sc, yv in zip(train_sec, y_tr) if sc == s])) for s in SECTORS}

    hq_num, hq_den = 0.0, 0.0
    for eid, rlist in recon_by_emp.items():
        act = [x for x in rlist if x["site_status"] == "ACTIVE"]
        hqs = [x for x in act if x["site_role"] == "HEAD_OFFICE"]
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        if hqs and brs:
            hq_num += hqs[0]["verified_fte_2026"] / max(hqs[0]["floor_sqm"] ** gamma_hat, 1e-6)
            hq_den += sum(b["verified_fte_2026"] for b in brs) / max(sum(b["floor_sqm"] ** gamma_hat for b in brs), 1e-6)
    hq_flr_mult = hq_num / max(hq_den, 1e-6)

    def _project(mode, branch_power=gamma_hat, use_direct=True, scale_mult=1.0):
        tot = {r: 0.0 for r in REGIONS}
        for e in emps:
            eid, fte = e["employer_id"], e["fte_2026"]
            if e["is_multi"] == 0:
                tot[e["hq_district"]] += fte
                continue
            if use_direct and eid in recon_by_emp:
                act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
                sv = sum(x["verified_fte_2026"] for x in act)
                if sv > 0:
                    for x in act:
                        tot[x["site_district"]] += fte * (x["verified_fte_2026"] / sv)
                    continue
            slist = [x for x in sites_by_emp[eid] if x["site_status"] == "ACTIVE"]
            hqs = [x for x in slist if x["site_role"] == "HEAD_OFFICE"]
            brs = [x for x in slist if x["site_role"] == "BRANCH"]
            n_br, sec = len(brs), e["sector"]
            x_v = np.array([1.0, math.log(float(max(n_br, 1))), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
            if mode == "qmle": s_hq = 1.0 / (1.0 + math.exp(-float(x_v @ b_qmle)))
            elif mode == "qmle_w": s_hq = 1.0 / (1.0 + math.exp(-float(x_v @ b_qmle_w)))
            elif mode == "qmle_r": s_hq = 1.0 / (1.0 + math.exp(-float(x_v @ b_qmle_r)))
            elif mode == "ols_logit": s_hq = 1.0 / (1.0 + math.exp(-float(x_v @ b_ols_logit)))
            elif mode == "wls_logit": s_hq = 1.0 / (1.0 + math.exp(-float(x_v @ b_wls_logit)))
            elif mode == "lin_ols": s_hq = float(np.clip(x_v @ b_lin_ols, 0.05, 0.90))
            elif mode == "lin_wls": s_hq = float(np.clip(x_v @ b_lin_wls, 0.05, 0.90))
            elif mode == "cell_mean": s_hq = cell_hq_mean[(sec, 0 if n_br <= 3 else (1 if n_br <= 5 else 2))]
            elif mode == "cell_wmean": s_hq = cell_hq_wmean[(sec, 0 if n_br <= 3 else (1 if n_br <= 5 else 2))]
            elif mode == "sec_mean": s_hq = sec_hq_mean[sec]
            elif mode == "flr_mult":
                hq_w = hq_flr_mult * (hqs[0]["floor_sqm"] ** branch_power)
                br_ws = [b["floor_sqm"] ** branch_power for b in brs]
                sw = hq_w + sum(br_ws)
                tot[hqs[0]["site_district"]] += fte * (hq_w / sw)
                for b, bw in zip(brs, br_ws):
                    tot[b["site_district"]] += fte * (bw / sw)
                continue
            tot[hqs[0]["site_district"]] += fte * s_hq
            br_ws = [max(b["floor_sqm"], 1.0) ** branch_power for b in brs]
            sb = sum(br_ws)
            for b, bw in zip(brs, br_ws):
                tot[b["site_district"]] += fte * (1.0 - s_hq) * (bw / sb)
        return {r: float(scale_mult * tot[r] / 1000.0) for r in REGIONS}

    variants = {
        "V_S1_qmle_direct_gam": _project("qmle", gamma_hat, True),
        "V_S1_qmle_w_direct_gam": _project("qmle_w", gamma_hat, True),
        "V_S1_qmle_ridge_direct": _project("qmle_r", gamma_hat, True),
        "V_S1_ols_logit_direct": _project("ols_logit", gamma_hat, True),
        "V_S1_wls_logit_direct": _project("wls_logit", gamma_hat, True),
        "V_S1_lin_ols_direct": _project("lin_ols", gamma_hat, True),
        "V_S1_lin_wls_direct": _project("lin_wls", gamma_hat, True),
        "V_S1_cell_mean_direct": _project("cell_mean", gamma_hat, True),
        "V_S1_cell_wmean_direct": _project("cell_wmean", gamma_hat, True),
        "V_S1_qmle_linear_floor": _project("qmle", 1.0, True),
        "V_S1_qmle_sqrt_floor": _project("qmle", 0.5, True),
        "V_S1_qmle_model_all": _project("qmle", gamma_hat, False),
        "V_S1_flr_mult_direct": _project("flr_mult", gamma_hat, True),
        "V_S1_sec_mean_direct": _project("sec_mean", gamma_hat, True),
    }
    golden = variants["V_S1_qmle_direct_gam"]

    direct = {r: 0.0 for r in REGIONS}
    rigorous = {r: 0.0 for r in REGIONS}
    ofs = {r: 0.0 for r in REGIONS}
    over = {r: 0.0 for r in REGIONS}
    for e in emps:
        fte_k = e["fte_2026"] / 1000.0
        direct[e["filing_district_2026"]] += fte_k
        if e["payroll_channel"] != "TILI_KESKUS_BUREAU":
            over[e["filing_district_2026"]] += fte_k
        s_all = sites_by_emp[e["employer_id"]]
        for s in s_all:
            rigorous[s["site_district"]] += fte_k / len(s_all)
        s_act = [x for x in s_all if x["site_status"] == "ACTIVE"]
        for s in s_act:
            ofs[s["site_district"]] += fte_k / len(s_act)

    # F1: 50/50 split on sorted reconciled employer_ids
    re_ids = sorted(recon_by_emp.keys())
    tr_ids, hold_ids = set(re_ids[0::2]), set(re_ids[1::2])
    X_h, y_h = [], []
    for eid in tr_ids:
        e = emp_by_id[eid]
        act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
        tv = sum(x["verified_fte_2026"] for x in act)
        hqv = sum(x["verified_fte_2026"] for x in act if x["site_role"] == "HEAD_OFFICE")
        nb = sum(1 for x in act if x["site_role"] == "BRANCH")
        if tv > 0 and nb > 0:
            sec = e["sector"]
            X_h.append([1.0, math.log(float(nb)), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
            y_h.append(np.clip(hqv / tv, 0.01, 0.99))
    b_hold = _frac_logit(np.asarray(X_h), np.asarray(y_h))
    eg, er, ed, eo, ev = [], [], [], [], []
    for eid in hold_ids:
        e = emp_by_id[eid]
        act = [x for x in recon_by_emp[eid] if x["site_status"] == "ACTIVE"]
        all_s = sites_by_emp[eid]
        tv = sum(x["verified_fte_2026"] for x in act)
        actual_r = {r: 0.0 for r in REGIONS}
        for x in act:
            actual_r[x["site_district"]] += x["verified_fte_2026"]
        hqs = [x for x in act if x["site_role"] == "HEAD_OFFICE"]
        brs = [x for x in act if x["site_role"] == "BRANCH"]
        sec = e["sector"]
        xv = np.array([1.0, math.log(float(max(len(brs), 1))), 1.0 if sec == "SERVICES_TECH" else 0.0, 1.0 if sec == "FOREST_IND" else 0.0])
        shq = 1.0 / (1.0 + math.exp(-float(xv @ b_hold)))
        pg = {r: 0.0 for r in REGIONS}
        pg[hqs[0]["site_district"]] += tv * shq
        bws = [b["floor_sqm"] ** gamma_hat for b in brs]
        sb = sum(bws)
        for b, bw in zip(brs, bws):
            pg[b["site_district"]] += tv * (1.0 - shq) * (bw / sb)
        pr = {r: 0.0 for r in REGIONS}
        for s in all_s: pr[s["site_district"]] += tv / len(all_s)
        pofs = {r: 0.0 for r in REGIONS}
        for s in act: pofs[s["site_district"]] += tv / len(act)
        pd_r = {r: 0.0 for r in REGIONS}; pd_r[e["filing_district_2026"]] += tv
        pov = {r: 0.0 for r in REGIONS}
        if e["payroll_channel"] != "TILI_KESKUS_BUREAU": pov[e["filing_district_2026"]] += tv
        for r in REGIONS:
            eg.append(pg[r] - actual_r[r]); er.append(pr[r] - actual_r[r])
            ed.append(pd_r[r] - actual_r[r]); eo.append(pofs[r] - actual_r[r]); ev.append(pov[r] - actual_r[r])

    f1 = {
        "golden": float(np.sqrt(np.mean(np.square(eg)))),
        "rigorous": float(np.sqrt(np.mean(np.square(er)))),
        "direct": float(np.sqrt(np.mean(np.square(ed)))),
        "ofs": float(np.sqrt(np.mean(np.square(eo)))),
        "cutoff": float(np.sqrt(np.mean(np.square(er)))),
        "over": float(np.sqrt(np.mean(np.square(ev)))),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f1": f1,
        "params": {
            "b0_hq": float(b_qmle[0]), "b1_log_nbr": float(b_qmle[1]),
            "b2_tech": float(b_qmle[2]), "b3_forest": float(b_qmle[3]),
            "gamma_floor": gamma_hat, "hq_flr_mult": hq_flr_mult,
            "n_recon_firms": len(recon_by_emp),
            "n_multi_firms": sum(e["is_multi"] for e in emps),
            "n_single_firms": sum(1 - e["is_multi"] for e in emps),
            "n_closed_sites": sum(1 for s in sites if s["site_status"] == "CLOSED"),
        },
        "proj_fn": lambda sm=1.0: _project("qmle", gamma_hat, True, sm),
    }


# =============================================================================
# STEP 2 SOLVER (Rotating-Panel Survey Redesign Bridge)
# =============================================================================

def solve_step2(d2):
    rows, pop = d2["rows"], d2["pop_frame_2027"]
    cells = {}
    for (_, yr, qtr, q_idx, r, st, mode, wave, n_hh, y) in rows:
        k = (q_idx, yr, qtr, r, st, mode, wave)
        if k not in cells:
            cells[k] = [0.0, 0.0]
        cells[k][0] += float(n_hh)
        cells[k][1] += float(y)
    reg_i = {r: i for i, r in enumerate(REGIONS)}

    def _fit_bridge(spec="full_poisson", scale_mult=1.0):
        ckeys = sorted(cells.keys())
        n_v = np.array([cells[k][0] for k in ckeys], dtype=float)
        y_v = np.array([cells[k][1] for k in ckeys], dtype=float)
        X_rows = []
        for (q_idx, yr, qtr, r, st, mode, wave) in ckeys:
            ri = reg_i[r]
            is_rur = 1.0 if st == "REGIONAL_RURAL" else 0.0
            is_web = 1.0 if mode == "WEB_FIRST_1WK" else 0.0
            row = [1.0 if ri == j else 0.0 for j in range(6)]
            row += [is_rur if ri == j else 0.0 for j in range(6)] if spec == "rs_inter_poisson" else [is_rur]
            t_sc = q_idx / 11.0
            row += [t_sc if ri == j else 0.0 for j in range(6)]
            if spec == "quad_trend_poisson":
                row.append(t_sc * t_sc)
            row += [1.0 if qtr == qq else 0.0 for qq in (2, 3, 4)]
            row += [is_web * (1.0 - is_rur), is_web * is_rur]
            if spec == "lin_wave_poisson":
                row += [(1.0 - is_web) * (wave - 1.0), is_web * (wave - 1.0)]
            else:
                row += [1.0 if (not is_web and wave == wv) else 0.0 for wv in (2, 3, 4, 5)]
                row += [1.0 if (is_web and wave == wv) else 0.0 for wv in (2, 3, 4, 5)]
            X_rows.append(row)
        X = np.asarray(X_rows, dtype=float)
        p_dim = X.shape[1]

        if spec == "wls_log":
            rates = np.clip((y_v + 0.5) / (n_v + 1.0), 1e-4, 2.0)
            wt = np.sqrt(n_v * rates)
            b_hat = np.linalg.lstsq(X * wt[:, None], np.log(rates) * wt, rcond=None)[0]
        elif spec == "nb_quasi":
            a_nb = 0.20
            def fg_nb(b):
                eta = np.clip(X @ b, -15.0, 2.0); mu = n_v * np.exp(eta); ia = 1.0 / a_nb
                return float(np.sum((y_v + ia) * np.log(1.0 + a_nb * mu) - y_v * eta)), X.T @ (((y_v + ia) * a_nb * mu / (1.0 + a_nb * mu)) - y_v)
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_nb, b0, jac=True, method="BFGS").x
        elif spec == "huber_log":
            rates = np.clip((y_v + 0.5) / (n_v + 1.0), 1e-4, 2.0); ly = np.log(rates); wt = n_v * rates; d_h = 0.25
            def fg_h(b):
                re = X @ b - ly; ar = np.abs(re); q = ar <= d_h
                return float(np.sum(wt * np.where(q, 0.5 * re * re, d_h * (ar - 0.5 * d_h)))), X.T @ (wt * np.where(q, re, d_h * np.sign(re)))
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_h, b0, jac=True, method="BFGS").x
        else:
            l2 = 0.25 if spec == "ridge_poisson" else 0.0
            def fg_p(b):
                eta = np.clip(X @ b, -15.0, 2.0); mu = n_v * np.exp(eta)
                loss = float(np.sum(mu - y_v * eta)); grad = X.T @ (mu - y_v)
                if l2 > 0:
                    loss += 0.5 * l2 * float(np.dot(b[6:], b[6:])); grad[6:] += l2 * b[6:]
                return loss, grad
            b0 = np.zeros(p_dim); b0[:6] = -2.0
            b_hat = minimize(fg_p, b0, jac=True, method="BFGS").x

        out = {r: 0.0 for r in REGIONS}
        for r in REGIONS:
            ri = reg_i[r]
            for st, pop_k in pop[r].items():
                is_rur = 1.0 if st == "REGIONAL_RURAL" else 0.0
                qps = []
                for q_idx, qtr in ((8, 1), (9, 2), (10, 3), (11, 4)):
                    t_sc = q_idx / 11.0
                    x = [1.0 if ri == j else 0.0 for j in range(6)]
                    x += [is_rur if ri == j else 0.0 for j in range(6)] if spec == "rs_inter_poisson" else [is_rur]
                    x += [t_sc if ri == j else 0.0 for j in range(6)]
                    if spec == "quad_trend_poisson": x.append(t_sc * t_sc)
                    x += [1.0 if qtr == qq else 0.0 for qq in (2, 3, 4)] + [0.0, 0.0]
                    x += [0.0, 0.0] if spec == "lin_wave_poisson" else [0.0] * 8
                    qps.append(math.exp(float(np.asarray(x) @ b_hat)))
                out[r] += scale_mult * pop_k * float(np.mean(qps))

        if spec == "full_poisson":
            im = 16
            return out, {
                "mode_metro": math.exp(float(b_hat[im])),
                "mode_rural": math.exp(float(b_hat[im + 1])),
                "w_capi": {1: 1.0, 2: math.exp(float(b_hat[im + 2])), 3: math.exp(float(b_hat[im + 3])), 4: math.exp(float(b_hat[im + 4])), 5: math.exp(float(b_hat[im + 5]))},
                "w_web": {1: 1.0, 2: math.exp(float(b_hat[im + 6])), 3: math.exp(float(b_hat[im + 7])), 4: math.exp(float(b_hat[im + 8])), 5: math.exp(float(b_hat[im + 9]))},
            }
        return out, {}

    e2_full, p_full = _fit_bridge("full_poisson")
    ov_n = {(m, st, w): 0.0 for m in ("CAPI_4WK", "WEB_FIRST_1WK") for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)}
    ov_y = {k: 0.0 for k in ov_n}
    ww_n = {w: 0.0 for w in range(1, 6)}; ww_y = {w: 0.0 for w in range(1, 6)}
    for (qi, yr, qtr, r, st, mode, wave), (nn, yy) in cells.items():
        if qi in (6, 7): ov_n[(mode, st, wave)] += nn; ov_y[(mode, st, wave)] += yy
        if yr == 2026 and mode == "WEB_FIRST_1WK": ww_n[wave] += nn; ww_y[wave] += yy

    capi_n = {w: sum(v[0] for (qi, yr, qt, r, st, m, ww), v in cells.items() if m == "CAPI_4WK" and ww == w) for w in range(1, 6)}
    capi_y = {w: sum(v[1] for (qi, yr, qt, r, st, m, ww), v in cells.items() if m == "CAPI_4WK" and ww == w) for w in range(1, 6)}
    capi_rat = {w: (capi_y[w] / capi_n[w]) / (capi_y[1] / capi_n[1]) for w in range(1, 6)}
    web_rat = {w: (ww_y[w] / ww_n[w]) / (ww_y[1] / ww_n[1]) for w in range(1, 6)}

    np_mode = {}
    for st in ("METRO_CORE", "REGIONAL_RURAL"):
        wa = sum(ov_y[("WEB_FIRST_1WK", st, w)] / web_rat[w] for w in range(1, 6)) / sum(ov_n[("WEB_FIRST_1WK", st, w)] for w in range(1, 6))
        ca = sum(ov_y[("CAPI_4WK", st, w)] / capi_rat[w] for w in range(1, 6)) / sum(ov_n[("CAPI_4WK", st, w)] for w in range(1, 6))
        np_mode[st] = wa / max(ca, 1e-6)

    def _inv_br(m_map, w_map):
        out = {r: 0.0 for r in REGIONS}
        for r in REGIONS:
            for st, pop_k in pop[r].items():
                num = sum(yy / (m_map[st] * w_map[w]) for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st)
                den = sum(nn for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st)
                out[r] += pop_k * (num / max(den, 1.0))
        return out

    sat_fac = {
        (st, w): (ov_y[("WEB_FIRST_1WK", st, w)] / ov_n[("WEB_FIRST_1WK", st, w)]) / max((ov_y[("CAPI_4WK", st, w)] / ov_n[("CAPI_4WK", st, w)]) / capi_rat[w], 1e-6)
        for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)
    }
    e2_sat = {
        r: sum(
            pop_k * (sum(yy / sat_fac[(st, w)] for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st)
                     / max(sum(nn for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st), 1.0))
            for st, pop_k in pop[r].items()
        )
        for r in REGIONS
    }
    e2_pemp = _inv_br({"METRO_CORE": p_full["mode_metro"], "REGIONAL_RURAL": p_full["mode_rural"]}, p_full["w_web"])
    e2_np = _inv_br(np_mode, web_rat)

    # Direct nonparametric 2025-Q3/Q4 overlap stratum all-WEB / W1-CAPI ratio (no parametric wave model)
    ov_allw_w1 = {
        st: (sum(ov_y[("WEB_FIRST_1WK", st, w)] for w in range(1, 6)) / sum(ov_n[("WEB_FIRST_1WK", st, w)] for w in range(1, 6)))
            / max(ov_y[("CAPI_4WK", st, 1)] / ov_n[("CAPI_4WK", st, 1)], 1e-6)
        for st in ("METRO_CORE", "REGIONAL_RURAL")
    }
    e2_ov_w1 = _inv_br(ov_allw_w1, {w: 1.0 for w in range(1, 6)})

    # Same-wave overlap ratio x stratum-specific 2024-25 CAPI wave profile
    capi_rat_st = {}
    for st in ("METRO_CORE", "REGIONAL_RURAL"):
        cn_s = {w: sum(v[0] for (qi, yr, qt, r, sst, m, ww), v in cells.items() if m == "CAPI_4WK" and sst == st and ww == w) for w in range(1, 6)}
        cy_s = {w: sum(v[1] for (qi, yr, qt, r, sst, m, ww), v in cells.items() if m == "CAPI_4WK" and sst == st and ww == w) for w in range(1, 6)}
        for w in range(1, 6):
            capi_rat_st[(st, w)] = (cy_s[w] / cn_s[w]) / (cy_s[1] / cn_s[1])
    sat_fac_st = {
        (st, w): (ov_y[("WEB_FIRST_1WK", st, w)] / ov_n[("WEB_FIRST_1WK", st, w)]) / max((ov_y[("CAPI_4WK", st, w)] / ov_n[("CAPI_4WK", st, w)]) / capi_rat_st[(st, w)], 1e-6)
        for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)
    }
    e2_sat_st = {
        r: sum(
            pop_k * (sum(yy / sat_fac_st[(st, w)] for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st)
                     / max(sum(nn for (qi, yr, qt, rr, sst, md, w), (nn, yy) in cells.items() if yr == 2026 and rr == r and sst == st), 1.0))
            for st, pop_k in pop[r].items()
        )
        for r in REGIONS
    }

    variants = {
        "V_S2_full_poisson": e2_full,
        "V_S2_rs_inter_poisson": _fit_bridge("rs_inter_poisson")[0],
        "V_S2_quad_trend_poisson": _fit_bridge("quad_trend_poisson")[0],
        "V_S2_lin_wave_poisson": _fit_bridge("lin_wave_poisson")[0],
        "V_S2_ridge_poisson": _fit_bridge("ridge_poisson")[0],
        "V_S2_nb_quasi": _fit_bridge("nb_quasi")[0],
        "V_S2_wls_log": _fit_bridge("wls_log")[0],
        "V_S2_huber_log": _fit_bridge("huber_log")[0],
        "V_S2_pois_emp26_all": e2_pemp,
        "V_S2_np_allw_overlap": e2_np,
        "V_S2_hybrid_np_pois": _inv_br(np_mode, p_full["w_web"]),
        "V_S2_sat_np_overlap": e2_sat,
        "V_S2_np_ov_stratum_w1": e2_ov_w1,
        "V_S2_np_ov_strat_capi": e2_sat_st,
        "V_S2_blend_model_emp": {r: 0.5 * e2_full[r] + 0.5 * e2_pemp[r] for r in REGIONS},
        "V_S2_blend_model_np": {r: 0.5 * e2_full[r] + 0.5 * e2_np[r] for r in REGIONS},
    }

    direct = _inv_br({"METRO_CORE": 1.0, "REGIONAL_RURAL": 1.0}, {w: 1.0 for w in range(1, 6)})
    ov_w = sum(ov_y[("WEB_FIRST_1WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)) / sum(ov_n[("WEB_FIRST_1WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6))
    ov_c = sum(ov_y[("CAPI_4WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6)) / sum(ov_n[("CAPI_4WK", st, w)] for st in ("METRO_CORE", "REGIONAL_RURAL") for w in range(1, 6))
    pool_sc = ov_w / ov_c
    rigorous = _inv_br({"METRO_CORE": pool_sc, "REGIONAL_RURAL": pool_sc}, {w: 1.0 for w in range(1, 6)})
    ofs = {
        r: sum(
            pop_k * (sum(v[1] for (qi, yr, qt, rr, sst, md, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
                     / max(sum(v[0] for (qi, yr, qt, rr, sst, md, w), v in cells.items() if yr == 2024 and rr == r and sst == st), 1.0))
            for st, pop_k in pop[r].items()
        )
        for r in REGIONS
    }
    over_fac = p_full["mode_rural"] * p_full["w_web"][5]
    over = _inv_br({"METRO_CORE": over_fac, "REGIONAL_RURAL": over_fac}, {w: 1.0 for w in range(1, 6)})

    f2_g, f2_r, f2_d, f2_o, f2_v = [], [], [], [], []
    for r in REGIONS:
        for st in ("METRO_CORE", "REGIONAL_RURAL"):
            ms = p_full["mode_metro" if st == "METRO_CORE" else "mode_rural"]
            cn = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "CAPI_4WK")
            cy = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "CAPI_4WK")
            wn = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK")
            wy = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK")
            obs_c, obs_w = cy / max(cn, 1.0), wy / max(wn, 1.0)
            pg = sum(v[1] * (p_full["w_capi"][w] / (ms * p_full["w_web"][w])) for (qi, yr, qt, rr, sst, m, w), v in cells.items() if qi in (6, 7) and rr == r and sst == st and m == "WEB_FIRST_1WK") / max(wn, 1.0)
            n24 = sum(v[0] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            y24 = sum(v[1] for (qi, yr, qt, rr, sst, m, w), v in cells.items() if yr == 2024 and rr == r and sst == st)
            f2_g.append(1000.0 * (pg - obs_c)); f2_r.append(1000.0 * (obs_w / pool_sc - obs_c))
            f2_d.append(1000.0 * (obs_w - obs_c)); f2_o.append(1000.0 * (y24 / max(n24, 1.0) - obs_c)); f2_v.append(1000.0 * (obs_w / over_fac - obs_c))
    f2 = {
        "golden": float(np.sqrt(np.mean(np.square(f2_g)))), "rigorous": float(np.sqrt(np.mean(np.square(f2_r)))),
        "direct": float(np.sqrt(np.mean(np.square(f2_d)))), "ofs": float(np.sqrt(np.mean(np.square(f2_o)))),
        "cutoff": float(np.sqrt(np.mean(np.square(f2_r)))), "over": float(np.sqrt(np.mean(np.square(f2_v)))),
    }

    return {
        "golden": e2_full, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f2": f2,
        "params": {
            "mode_metro": p_full["mode_metro"], "mode_rural": p_full["mode_rural"],
            "web_w2": p_full["w_web"][2], "web_w3": p_full["w_web"][3], "web_w4": p_full["w_web"][4], "web_w5": p_full["w_web"][5],
            "capi_w5": p_full["w_capi"][5], "np_mode_metro": np_mode["METRO_CORE"], "np_mode_rural": np_mode["REGIONAL_RURAL"],
            "pooled_nat_scalar": pool_sc, "over_rur_w5_scalar": over_fac,
        },
        "proj_fn": lambda sm=1.0: {r: float(sm * e2_full[r]) for r in REGIONS},
    }


# =============================================================================
# STEP 3 SOLVER (Two-Source Stratified Public Core-Statutory FTE)
# =============================================================================

def solve_step3(d3):
    frame_rows, subreg_rows = d3["frame_rows"], d3["subreg_rows"]
    L_2026 = {(r, g): 0.0 for r in REGIONS for g in INST_GROUPS}
    L_all = defaultdict(float)
    for (yr, qtr, r, g, tot_fte) in frame_rows:
        L_all[(yr, r, g)] += tot_fte / 4000.0
        if yr == 2026:
            L_2026[(r, g)] += tot_fte / 4000.0

    sb_tot, sb_core = defaultdict(float), defaultdict(float)
    sb_sh_list = defaultdict(list)
    sb_q_sh = defaultdict(lambda: [0.0, 0.0])
    for (aid, yr, qtr, r, g, sz, cf, tf, ctf) in subreg_rows:
        k = (yr, r, g)
        sb_tot[k] += sz; sb_core[k] += cf; sb_sh_list[k].append(cf / max(sz, 1e-6))
        sb_q_sh[(yr, qtr, r, g)][0] += sz; sb_q_sh[(yr, qtr, r, g)][1] += cf

    _eval = lambda pm, sm=1.0: {r: float(sm * sum(L_2026[(r, g)] * pm[(r, g)] for g in INST_GROUPS)) for r in REGIONS}
    p_26_hw = {(r, g): sb_core[(2026, r, g)] / sb_tot[(2026, r, g)] for r in REGIONS for g in INST_GROUPS}
    p_all_hw = {(r, g): sum(sb_core[(y, r, g)] for y in (2024, 2025, 2026)) / sum(sb_tot[(y, r, g)] for y in (2024, 2025, 2026)) for r in REGIONS for g in INST_GROUPS}
    p_2526_hw = {(r, g): sum(sb_core[(y, r, g)] for y in (2025, 2026)) / sum(sb_tot[(y, r, g)] for y in (2025, 2026)) for r in REGIONS for g in INST_GROUPS}
    p_26_uw = {(r, g): float(np.mean(sb_sh_list[(2026, r, g)])) for r in REGIONS for g in INST_GROUPS}
    p_all_uw = {(r, g): float(np.mean(sb_sh_list[(2024, r, g)] + sb_sh_list[(2025, r, g)] + sb_sh_list[(2026, r, g)])) for r in REGIONS for g in INST_GROUPS}
    p_26_med = {(r, g): float(np.median(sb_sh_list[(2026, r, g)])) for r in REGIONS for g in INST_GROUPS}
    def _tm(xs):
        a = np.sort(xs); k = max(1, int(0.10 * len(a)))
        return float(np.mean(a[k:-k])) if len(a) > 2 * k else float(np.mean(a))
    p_26_trim = {(r, g): _tm(sb_sh_list[(2026, r, g)]) for r in REGIONS for g in INST_GROUPS}
    e3_qm = {r: 0.0 for r in REGIONS}
    for (yr, qtr, r, g, tot_fte) in frame_rows:
        if yr == 2026:
            ss, cc = sb_q_sh[(2026, qtr, r, g)]
            e3_qm[r] += (tot_fte / 4000.0) * (cc / ss)
    p_nat_g = {g: sum(sb_core[(2026, r, g)] for r in REGIONS) / sum(sb_tot[(2026, r, g)] for r in REGIONS) for g in INST_GROUPS}
    p_eb = {(r, g): (len(sb_sh_list[(2026, r, g)]) / (len(sb_sh_list[(2026, r, g)]) + 25.0)) * p_26_hw[(r, g)] + (25.0 / (len(sb_sh_list[(2026, r, g)]) + 25.0)) * p_nat_g[g] for r in REGIONS for g in INST_GROUPS}

    reg_i = {r: i for i, r in enumerate(REGIONS)}; grp_i = {g: i for i, g in enumerate(INST_GROUPS)}
    X_g, y_g, n_g = [], [], []
    for r in REGIONS:
        for g in INST_GROUPS:
            X_g.append([1.0] + [1.0 if reg_i[r] == j else 0.0 for j in range(1, 6)] + [1.0 if grp_i[g] == j else 0.0 for j in range(1, 4)])
            y_g.append(sb_core[(2026, r, g)]); n_g.append(sb_tot[(2026, r, g)])
    X_g, y_g, n_g = np.asarray(X_g), np.asarray(y_g), np.asarray(n_g)
    def _fgg(b):
        eta = np.clip(X_g @ b, -15.0, 15.0); p = 1.0 / (1.0 + np.exp(-eta))
        return -float(np.sum(y_g * np.log(p + 1e-12) + (n_g - y_g) * np.log(1.0 - p + 1e-12))), X_g.T @ (n_g * p - y_g)
    b_glm = minimize(_fgg, np.zeros(X_g.shape[1]), jac=True, method="BFGS").x
    b_wls = np.linalg.lstsq(X_g * np.sqrt(n_g)[:, None], (y_g / n_g) * np.sqrt(n_g), rcond=None)[0]
    p_glm, p_wls = {}, {}
    for r in REGIONS:
        for g in INST_GROUPS:
            rv = np.array([1.0] + [1.0 if reg_i[r] == j else 0.0 for j in range(1, 6)] + [1.0 if grp_i[g] == j else 0.0 for j in range(1, 4)])
            p_glm[(r, g)] = 1.0 / (1.0 + math.exp(-float(rv @ b_glm)))
            p_wls[(r, g)] = float(np.clip(rv @ b_wls, 0.05, 0.99))
    p_nat_only = {(r, g): p_nat_g[g] for r in REGIONS for g in INST_GROUPS}
    p_h2 = {(r, g): (sb_q_sh[(2026, 3, r, g)][1] + sb_q_sh[(2026, 4, r, g)][1]) / (sb_q_sh[(2026, 3, r, g)][0] + sb_q_sh[(2026, 4, r, g)][0]) for r in REGIONS for g in INST_GROUPS}

    variants = {
        "V_S3_cell_hw_2026": _eval(p_26_hw),
        "V_S3_cell_hw_all3yr": _eval(p_all_hw),
        "V_S3_cell_hw_2526": _eval(p_2526_hw),
        "V_S3_cell_uw_2026": _eval(p_26_uw),
        "V_S3_cell_uw_all3yr": _eval(p_all_uw),
        "V_S3_cell_med_2026": _eval(p_26_med),
        "V_S3_cell_trim_2026": _eval(p_26_trim),
        "V_S3_qtr_matched_26": e3_qm,
        "V_S3_emp_bayes_26": _eval(p_eb),
        "V_S3_glm_add_26": _eval(p_glm),
        "V_S3_wls_add_26": _eval(p_wls),
        "V_S3_nat_inst_share": _eval(p_nat_only),
        "V_S3_ht_inv_cov_26": _eval(p_26_hw),
        "V_S3_h2_2026_cell_hw": _eval(p_h2),
    }
    golden = variants["V_S3_cell_hw_2026"]

    direct = {r: sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / 4000.0 for r in REGIONS}
    rigorous = {r: sum(L_2026[(r, g)] for g in INST_GROUPS) * (sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / sum(sb_tot[(2026, r, g)] for g in INST_GROUPS)) for r in REGIONS}
    p_np = sum(sb_core[(2026, r, g)] for r in REGIONS for g in INST_GROUPS) / sum(sb_tot[(2026, r, g)] for r in REGIONS for g in INST_GROUPS)
    ofs = {r: sum(L_2026[(r, g)] for g in INST_GROUPS) * p_np for r in REGIONS}
    over = {r: (sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / 4000.0) * math.sqrt((sum(sb_core[(2026, r, g)] for g in INST_GROUPS) / 4000.0) / max(sum(sb_core[(2024, r, g)] for g in INST_GROUPS) / 4000.0, 0.1)) for r in REGIONS}

    obs25 = set(aid for (aid, yr, qtr, r, g, sz, cf, tf, ctf) in subreg_rows if yr == 2025)
    n26_t, n26_c = defaultdict(float), defaultdict(float)
    for (aid, yr, qtr, r, g, sz, cf, tf, ctf) in subreg_rows:
        if yr == 2026 and aid not in obs25:
            n26_t[(r, g)] += sz / 4000.0; n26_c[(r, g)] += cf / 4000.0
    fg, fr, fd, fo, fv = [], [], [], [], []
    p_nat25 = sum(sb_core[(2025, r, g)] for r in REGIONS for g in INST_GROUPS) / sum(sb_tot[(2025, r, g)] for r in REGIONS for g in INST_GROUPS)
    for r in REGIONS:
        pp25 = sum(sb_core[(2025, r, g)] for g in INST_GROUPS) / sum(sb_tot[(2025, r, g)] for g in INST_GROUPS)
        c25 = (sum(sb_tot[(2025, r, g)] for g in INST_GROUPS) / 4000.0) / sum(L_all[(2025, r, g)] for g in INST_GROUPS)
        for g in INST_GROUPS:
            if n26_t[(r, g)] < 0.05: continue
            ap = n26_c[(r, g)] / n26_t[(r, g)]
            fg.append(100.0 * (sb_core[(2025, r, g)] / sb_tot[(2025, r, g)] - ap))
            fr.append(100.0 * (pp25 - ap)); fd.append(100.0 * (pp25 * c25 - ap))
            fo.append(100.0 * (p_nat25 - ap)); fv.append(100.0 * (min(0.99, pp25 * 1.25) - ap))
    f3 = {
        "golden": float(np.sqrt(np.mean(np.square(fg)))), "rigorous": float(np.sqrt(np.mean(np.square(fr)))),
        "direct": float(np.sqrt(np.mean(np.square(fd)))), "ofs": float(np.sqrt(np.mean(np.square(fo)))),
        "cutoff": float(np.sqrt(np.mean(np.square(fr)))), "over": float(np.sqrt(np.mean(np.square(fv)))),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f3": f3, "L_2026": L_2026, "p_26_hw": p_26_hw,
        "params": {
            "p_nat_health_pct": 100.0 * p_nat_g["HEALTH_WELFARE"], "p_nat_edu_pct": 100.0 * p_nat_g["EDUCATION_RESEARCH"],
            "p_nat_admin_pct": 100.0 * p_nat_g["MUNICIPAL_ADMIN"], "p_nat_util_pct": 100.0 * p_nat_g["PUBLIC_UTILITIES"],
            "p_nat_pool_pct": 100.0 * p_np,
            "cov_vars_health_pct": 100.0 * (sb_tot[(2026, "VARS-TUR", "HEALTH_WELFARE")] / 4000.0) / L_2026[("VARS-TUR", "HEALTH_WELFARE")],
            "cov_vars_util_pct": 100.0 * (sb_tot[(2026, "VARS-TUR", "PUBLIC_UTILITIES")] / 4000.0) / L_2026[("VARS-TUR", "PUBLIC_UTILITIES")],
            "cov_pirk_health_pct": 100.0 * (sb_tot[(2026, "PIRK-TAM", "HEALTH_WELFARE")] / 4000.0) / L_2026[("PIRK-TAM", "HEALTH_WELFARE")],
            "cov_pirk_util_pct": 100.0 * (sb_tot[(2026, "PIRK-TAM", "PUBLIC_UTILITIES")] / 4000.0) / L_2026[("PIRK-TAM", "PUBLIC_UTILITIES")],
        },
        "proj_fn": lambda sm=1.0: _eval(p_26_hw, sm),
    }


def _make_bands(g_map, var_maps, pad_floor=0.50, tot_pad_floor=1.00):
    bands = {}
    for r in REGIONS:
        vs = [m[r] for m in var_maps]
        lo, hi = min(vs + [g_map[r]]), max(vs + [g_map[r]])
        pad = max(0.25 * (hi - lo), pad_floor)
        bands[r] = [round(lo - pad, 3), round(hi + pad, 3)]
    tots = [sum(m[r] for r in REGIONS) for m in var_maps]
    gt = sum(g_map[r] for r in REGIONS)
    lo_t, hi_t = min(tots + [gt]), max(tots + [gt])
    pad_t = max(0.25 * (hi_t - lo_t), tot_pad_floor)
    bands["NATIONAL_TOTAL"] = [round(lo_t - pad_t, 3), round(hi_t + pad_t, 3)]
    return bands


def solve_all(target_dir, dedup=True):
    data = load_data(target_dir, dedup=dedup)
    pol = data["policy"]
    t1, t2, fund = pol["line_t1"], pol["line_t2"], pol["fund_eur_m"]

    r1, r2, r3 = solve_step1(data["s1"]), solve_step2(data["s2"]), solve_step3(data["s3"])
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_tot = combine_tot(g1, g2, g3)
    gold_tiers = call_dict(gold_tot, t1, t2)
    gold_alloc = allocate_fund(gold_tot, fund)
    ranked = sorted(REGIONS, key=lambda r: (-gold_tot[r], r))

    s1_bands = _make_bands(g1, list(r1["variants"].values()), 0.50, 1.00)
    s2_bands = _make_bands(g2, list(r2["variants"].values()), 0.50, 1.20)
    s3_bands = _make_bands(g3, list(r3["variants"].values()), 0.50, 1.00)

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_tot(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_dict(nm, t1, t2) != gold_tiers:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(min(abs(nm[r] - t1), abs(nm[r] - t2)) for r in REGIONS))

    gen_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    gen_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    gen_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}
    hedge_s1 = {r: 0.50 * r1["rigorous"][r] + 0.50 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.50 * r2["rigorous"][r] + 0.50 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.50 * r3["rigorous"][r] + 0.50 * g3[r] for r in REGIONS}

    def _rt(m1, m2, m3):
        nm = combine_tot(m1, m2, m3)
        return {"s1": m1, "s2": m2, "s3": m3, "tot": nm, "alloc": allocate_fund(nm, fund), "tiers": call_dict(nm, t1, t2)}

    routes = {
        "direct": _rt(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _rt(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "ofs_S1": _rt(r1["ofs"], g2, g3),
        "ofs_S2": _rt(g1, r2["ofs"], g3),
        "ofs_S3": _rt(g1, g2, r3["ofs"]),
        "over_S1": _rt(r1["over"], g2, g3),
        "over_S2": _rt(g1, r2["over"], g3),
        "over_S3": _rt(g1, g2, r3["over"]),
        "cutoff": _rt(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff_pool_all": _rt(r1["ofs"], r2["ofs"], r3["ofs"]),
        "generous": _rt(gen_s1, gen_s2, gen_s3),
        "hedge": _rt(hedge_s1, hedge_s2, hedge_s3),
    }

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_tot(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    perturbs = []
    for pname, nm in [
        ("s1_payroll_plus_10pct", combine_tot(r1["proj_fn"](1.10), g2, g3)),
        ("s1_payroll_minus_10pct", combine_tot(r1["proj_fn"](0.90), g2, g3)),
        ("s2_micro_plus_10pct", combine_tot(g1, r2["proj_fn"](1.10), g3)),
        ("s2_micro_minus_10pct", combine_tot(g1, r2["proj_fn"](0.90), g3)),
        ("s3_public_plus_10pct", combine_tot(g1, g2, r3["proj_fn"](1.10))),
        ("s3_public_minus_10pct", combine_tot(g1, g2, r3["proj_fn"](0.90))),
    ]:
        td_p = call_dict(nm, t1, t2)
        perturbs.append({
            "name": pname, "answer": td_p, "same_call": td_p == gold_tiers,
            "min_margin_k": round(min(min(abs(nm[r] - t1), abs(nm[r] - t2)) for r in REGIONS), 3),
        })

    return {
        "data": data, "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3, "gold_tot": gold_tot,
        "gold_alloc": gold_alloc, "ranked": ranked, "gold_tiers": gold_tiers,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "routes": routes, "lattice": lattice, "perturbations": perturbs,
        "cart_n": len(v1n) * len(v2n) * len(v3n), "cart_flips": cart_flips, "cart_min_margin": cart_min_margin,
    }
