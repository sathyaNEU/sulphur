#!/usr/bin/env python3
"""100% blind analytical engine for ag_task12 v5 reading ONLY target/ files.

Imports zero simulation constants from core.py: reads mandate schedule, regional crosswalk,
tribunal registry reform dates, and all three operational archives strictly from target/.
"""
import calendar
import csv
import datetime as dt
import math
import os
import re

import numpy as np
import openpyxl
from scipy import optimize, special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

REGIONS = ["BORD-NAQ", "LILL-HDF", "LYON-ARA", "NANT-PDL", "STRA-GES", "TOUL-OCC"]
REG_IDX = {r: i for i, r in enumerate(REGIONS)}
SECTORS = ["MANUFACTURING", "WHOLESALE", "CONSTRUCTION", "SERVICES"]
SEC_IDX = {s: i for i, s in enumerate(SECTORS)}
TIERS = ["TIER_A", "TIER_B", "TIER_C"]
TIER_IDX = {t: i for i, t in enumerate(TIERS)}
CASE_TYPES = ["ORDER_TO_PAY", "ASSET_SEIZURE", "CONTESTED_COURT"]
CT_IDX = {c: i for i, c in enumerate(CASE_TYPES)}
STATUS_IDX = {"OPEN": 0, "CURED": 1, "WRITTEN_OFF": 2}

BASE_DATE = dt.date(2021, 1, 1)
AS_OF = dt.date(2026, 12, 31)
DAYS_PER_MONTH = (AS_OF - BASE_DATE).days / 72.0  # 2190 / 72 = 30.4166666667
HURDLE_EUR_M = 1.80
CAP_REGIONS = 3
S1_HORIZON = 24.0


def _parse_money(val):
    s = str(val or "").strip()
    if not s:
        return float("nan")
    s = re.sub(r"^(?:EUR|€)\s*", "", s, flags=re.I)
    s = s.replace(",", "").strip()
    return float(s)


def _add_months(d, months):
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    day = min(d.day, calendar.monthrange(y, m)[1])
    return dt.date(y, m, day)


def _norm_region(raw, xwalk):
    s = str(raw or "").strip().upper()
    if s in xwalk:
        return xwalk[s], True
    return s, False


def load_pack(target_dir, dedup=True):
    """Read and reconcile all 10 analytical input files strictly from target_dir."""
    wb = openpyxl.load_workbook(os.path.join(target_dir, "mandate_conversion_schedule_2027.xlsx"), data_only=True)
    ws_cw = wb["Regional_Crosswalk"]
    xwalk = {}
    juris_names = {}
    trib_names = {}
    for row in ws_cw.iter_rows(min_row=4, values_only=True):
        if not row or not row[0]:
            continue
        leg = str(row[0]).strip().upper()
        can = str(row[1]).strip().upper()
        xwalk[leg] = can
        juris_names[can] = str(row[2]).strip()
        trib_names[can] = str(row[3]).strip()

    ws_sc = wb["Mandate_Schedule_2027"]
    schedule = {}
    drafts_dropped = 0
    for row in ws_sc.iter_rows(min_row=5, values_only=True):
        if not row or not row[0]:
            continue
        status = str(row[3]).strip().upper()
        if status != "BINDING_2027":
            drafts_dropped += 1
            continue
        rc = str(row[1]).strip().upper()
        schedule[rc] = {
            "mandate_id": str(row[0]).strip(),
            "region_code": rc,
            "jurisdiction_name": str(row[2]).strip(),
            "tribunal_name": trib_names.get(rc, ""),
            "submission_date": str(row[4]).strip(),
            "w1_flow_m": float(row[5]),
            "w2_plan_m": float(row[6]),
            "dca_bench_pct": float(row[7]),
            "w3_enf_m": float(row[8]),
        }

    # --- Archive 1: workout outcomes + committee dockets ---
    dockets_approved = {}
    dockets_raw = 0
    dockets_dups = 0
    dockets_nonapp = 0
    dockets_legacy = 0
    seen_dck = set()
    with open(os.path.join(target_dir, "restructuring_committee_dockets_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            dockets_raw += 1
            did = r["docket_id"].strip()
            if dedup:
                if did in seen_dck:
                    dockets_dups += 1
                    continue
                seen_dck.add(did)
            _, was_leg = _norm_region(r["region_code"], xwalk)
            if was_leg:
                dockets_legacy += 1
            dstat = r["decision_status"].strip().upper()
            if dstat == "APPROVED":
                dockets_approved[r["workout_account_id"].strip()] = dt.date.fromisoformat(r["committee_date"].strip())
            else:
                dockets_nonapp += 1

    s1_raw = 0
    s1_dups = 0
    s1_legacy = 0
    seen_wkt = set()
    s1_lists = {k: [] for k in ("reg", "def_m", "def_year", "max_obs", "bureau", "coll", "prin", "sec", "exit_m", "status", "rf", "enr_m", "recov")}
    with open(os.path.join(target_dir, "sme_workout_outcomes_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s1_raw += 1
            wid = r["workout_account_id"].strip()
            if dedup:
                if wid in seen_wkt:
                    s1_dups += 1
                    continue
                seen_wkt.add(wid)
            rc, was_leg = _norm_region(r["region_code"], xwalk)
            if was_leg:
                s1_legacy += 1
            def_d = dt.date.fromisoformat(r["default_date"].strip())
            def_m = (def_d - BASE_DATE).days / DAYS_PER_MONTH
            mo = min(S1_HORIZON, (AS_OF - def_d).days / DAYS_PER_MONTH)
            st = STATUS_IDX[r["final_status"].strip().upper()]
            if st in (1, 2):
                cl_d = dt.date.fromisoformat(r["close_date"].strip())
                ex_m = max(0.03, min(S1_HORIZON, (cl_d - def_d).days / DAYS_PER_MONTH))
            else:
                ex_m = max(0.03, mo)
            rf = 1 if r["workout_track"].strip().upper() == "CONSENSUAL_RESTRUCTURING" else 0
            if rf == 1 and wid in dockets_approved:
                em = max(0.02, (dockets_approved[wid] - def_d).days / DAYS_PER_MONTH)
            else:
                em = float("nan")
            pr = _parse_money(r["principal_eur_k"])
            gr = _parse_money(r["gross_recovery_eur_k"])
            rpct = (100.0 * gr / pr) if math.isfinite(gr) else float("nan")

            s1_lists["reg"].append(REG_IDX[rc])
            s1_lists["def_m"].append(def_m)
            s1_lists["def_year"].append(def_d.year)
            s1_lists["max_obs"].append(mo)
            s1_lists["bureau"].append(float(r["bureau_score"].strip()))
            s1_lists["coll"].append(float(r["collateral_ratio"].strip()))
            s1_lists["prin"].append(pr)
            s1_lists["sec"].append(SEC_IDX[r["sector"].strip().upper()])
            s1_lists["exit_m"].append(ex_m)
            s1_lists["status"].append(st)
            s1_lists["rf"].append(rf)
            s1_lists["enr_m"].append(em)
            s1_lists["recov"].append(rpct)

    b_arr = np.array(s1_lists["bureau"], dtype=float)
    c_arr = np.array(s1_lists["coll"], dtype=float)
    s1_data = {
        "region": np.array(s1_lists["reg"], dtype=int),
        "def_m": np.array(s1_lists["def_m"], dtype=float),
        "def_year": np.array(s1_lists["def_year"], dtype=int),
        "max_obs": np.array(s1_lists["max_obs"], dtype=float),
        "bureau_score": b_arr,
        "coll_ratio": c_arr,
        "bureau_z": (b_arr - np.mean(b_arr)) / np.std(b_arr),
        "coll_z": (c_arr - np.mean(c_arr)) / np.std(c_arr),
        "principal_k": np.array(s1_lists["prin"], dtype=float),
        "sector": np.array(s1_lists["sec"], dtype=int),
        "exit_m": np.array(s1_lists["exit_m"], dtype=float),
        "status": np.array(s1_lists["status"], dtype=int),
        "restruct_flag": np.array(s1_lists["rf"], dtype=int),
        "enroll_m": np.array(s1_lists["enr_m"], dtype=float),
        "recov_pct": np.array(s1_lists["recov"], dtype=float),
    }

    # --- Archive 2: active arrangement payments + origination register ---
    s2_pay_raw = 0
    s2_pay_dups = 0
    seen_pmt = set()
    active_ids_dec26 = set()
    pay_lists = {k: [] for k in ("reg", "age", "tier", "mo", "ratio", "sched")}
    with open(os.path.join(target_dir, "active_arrangement_payments_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_pay_raw += 1
            pid = r["payment_id"].strip()
            if dedup:
                if pid in seen_pmt:
                    s2_pay_dups += 1
                    continue
                seen_pmt.add(pid)
            rc, _ = _norm_region(r["region_code"], xwalk)
            sm_str = r["snapshot_month"].strip()
            if sm_str == "2026-12":
                active_ids_dec26.add(r["arrangement_plan_id"].strip())
            sy, sm = int(sm_str[:4]), int(sm_str[5:7])
            snap_end = dt.date(sy, sm, calendar.monthrange(sy, sm)[1])
            start_d = dt.date.fromisoformat(r["plan_start_date"].strip())
            a_pt = max(0.5, (snap_end - start_d).days / DAYS_PER_MONTH - 0.5)
            sched_e = _parse_money(r["scheduled_installment_eur"])
            cash_e = _parse_money(r["cash_collected_eur"])
            pay_lists["reg"].append(REG_IDX[rc])
            pay_lists["age"].append(a_pt)
            pay_lists["tier"].append(TIER_IDX[r["borrower_tier"].strip().upper()])
            pay_lists["mo"].append(sm - 1)
            pay_lists["ratio"].append(cash_e / sched_e)
            pay_lists["sched"].append(sched_e / 1000.0)

    s2_orig_raw = 0
    s2_orig_dups = 0
    s2_legacy = 0
    seen_arr = set()
    o_lists = {k: [] for k in ("reg", "orig_m", "orig_year", "age_dec26", "tenor", "tier", "sched_mo", "unm", "act")}
    with open(os.path.join(target_dir, "arrangement_origination_register_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_orig_raw += 1
            aid = r["arrangement_plan_id"].strip()
            if dedup:
                if aid in seen_arr:
                    s2_orig_dups += 1
                    continue
                seen_arr.add(aid)
            rc, was_leg = _norm_region(r["region_code"], xwalk)
            if was_leg:
                s2_legacy += 1
            od = dt.date.fromisoformat(r["origination_date"].strip())
            tn = int(r["plan_tenor_months"].strip())
            orig_m = (od - BASE_DATE).days / DAYS_PER_MONTH
            age_d = (AS_OF - od).days / DAYS_PER_MONTH
            unm = 1 if _add_months(od, tn) > AS_OF else 0
            act = 1 if aid in active_ids_dec26 else 0
            sched_k = _parse_money(r["monthly_installment_eur"]) / 1000.0
            o_lists["reg"].append(REG_IDX[rc])
            o_lists["orig_m"].append(orig_m)
            o_lists["orig_year"].append(od.year)
            o_lists["age_dec26"].append(age_d)
            o_lists["tenor"].append(tn)
            o_lists["tier"].append(TIER_IDX[r["borrower_tier"].strip().upper()])
            o_lists["sched_mo"].append(sched_k)
            o_lists["unm"].append(unm)
            o_lists["act"].append(act)

    s2_data = {
        "region": np.array(o_lists["reg"], dtype=int),
        "orig_m": np.array(o_lists["orig_m"], dtype=float),
        "orig_year": np.array(o_lists["orig_year"], dtype=int),
        "age_dec26": np.array(o_lists["age_dec26"], dtype=float),
        "tenor": np.array(o_lists["tenor"], dtype=int),
        "tier": np.array(o_lists["tier"], dtype=int),
        "sched_mo": np.array(o_lists["sched_mo"], dtype=float),
        "unmatured": np.array(o_lists["unm"], dtype=int),
        "active_dec26": np.array(o_lists["act"], dtype=int),
        "pay_reg": np.array(pay_lists["reg"], dtype=int),
        "pay_age": np.array(pay_lists["age"], dtype=float),
        "pay_tier": np.array(pay_lists["tier"], dtype=int),
        "pay_mo": np.array(pay_lists["mo"], dtype=int),
        "pay_ratio": np.array(pay_lists["ratio"], dtype=float),
        "pay_sched": np.array(pay_lists["sched"], dtype=float),
    }

    # --- Archive 3: registry log + judicial enforcement costs + target 2027 roster ---
    reform_dates = {}
    reg_notices = 0
    with open(os.path.join(target_dir, "regional_court_registry_log_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg_notices += 1
            rc, _ = _norm_region(r["region_code"], xwalk)
            if r["notice_category"].strip().upper() == "TARIFF_SCHEDULE_UPDATE":
                reform_dates[rc] = dt.date.fromisoformat(r["effective_date"].strip())

    s3_raw = 0
    s3_dups = 0
    s3_legacy = 0
    seen_lit = set()
    e_lists = {k: [] for k in ("reg", "fm", "fy", "cm", "cy", "cl", "ct", "pr", "co", "yc", "pf", "fdate")}
    with open(os.path.join(target_dir, "judicial_enforcement_costs_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s3_raw += 1
            lid = r["litigation_case_id"].strip()
            if dedup:
                if lid in seen_lit:
                    s3_dups += 1
                    continue
                seen_lit.add(lid)
            rc, was_leg = _norm_region(r["region_code"], xwalk)
            if was_leg:
                s3_legacy += 1
            f_d = dt.date.fromisoformat(r["filing_date"].strip())
            fm = (f_d - BASE_DATE).days / DAYS_PER_MONTH
            is_cl = r["case_status"].strip().upper() == "CLOSED"
            if is_cl:
                c_d = dt.date.fromisoformat(r["close_date"].strip())
                cm = (c_d - BASE_DATE).days / DAYS_PER_MONTH
                cy = c_d.year
            else:
                cm = 72.0
                cy = -1
            pr = _parse_money(r["principal_eur_k"])
            cost_e = _parse_money(r["billed_legal_cost_eur"])
            cpct = 100.0 * cost_e / (pr * 1000.0)
            pf = f_d >= reform_dates[rc]
            e_lists["reg"].append(REG_IDX[rc])
            e_lists["fm"].append(fm)
            e_lists["fy"].append(f_d.year)
            e_lists["cm"].append(cm)
            e_lists["cy"].append(cy)
            e_lists["cl"].append(is_cl)
            e_lists["ct"].append(CT_IDX[r["case_type"].strip().upper()])
            e_lists["pr"].append(pr)
            e_lists["co"].append(1 if r["collateral_status"].strip().upper() == "SECURED" else 0)
            e_lists["yc"].append(cpct)
            e_lists["pf"].append(pf)
            e_lists["fdate"].append(f_d)

    t_lists = {k: [] for k in ("reg", "ct", "pr", "co")}
    with open(os.path.join(target_dir, "target_2027_enforcement_roster.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rc, _ = _norm_region(r["region_code"], xwalk)
            t_lists["reg"].append(REG_IDX[rc])
            t_lists["ct"].append(CT_IDX[r["case_type"].strip().upper()])
            t_lists["pr"].append(_parse_money(r["principal_eur_k"]))
            t_lists["co"].append(1 if r["collateral_status"].strip().upper() == "SECURED" else 0)

    s3_data = {
        "region": np.array(e_lists["reg"], dtype=int),
        "file_m": np.array(e_lists["fm"], dtype=float),
        "file_year": np.array(e_lists["fy"], dtype=int),
        "close_m": np.array(e_lists["cm"], dtype=float),
        "close_year": np.array(e_lists["cy"], dtype=int),
        "is_closed": np.array(e_lists["cl"], dtype=bool),
        "ctype": np.array(e_lists["ct"], dtype=int),
        "principal_k": np.array(e_lists["pr"], dtype=float),
        "coll": np.array(e_lists["co"], dtype=int),
        "billed_cost_pct": np.array(e_lists["yc"], dtype=float),
        "post_ref": np.array(e_lists["pf"], dtype=bool),
        "filing_dates": e_lists["fdate"],
        "t_reg": np.array(t_lists["reg"], dtype=int),
        "t_ctype": np.array(t_lists["ct"], dtype=int),
        "t_prin": np.array(t_lists["pr"], dtype=float),
        "t_coll": np.array(t_lists["co"], dtype=int),
    }

    controls = {
        "active_regions": len(schedule),
        "drafts_dropped": drafts_dropped,
        "s1_raw_rows": s1_raw,
        "s1_dups_dropped": s1_dups,
        "s1_clean_rows": len(s1_data["region"]),
        "s1_legacy_mapped": s1_legacy,
        "s1_restructured": int(s1_data["restruct_flag"].sum()),
        "s1_dockets_raw": dockets_raw,
        "s1_dockets_dups": dockets_dups,
        "s1_dockets_approved": len(dockets_approved),
        "s1_dockets_nonapproved": dockets_nonapp,
        "s1_dockets_legacy_mapped": dockets_legacy,
        "s2_orig_raw": s2_orig_raw,
        "s2_orig_dups": s2_orig_dups,
        "s2_orig_clean": len(s2_data["region"]),
        "s2_orig_legacy_mapped": s2_legacy,
        "s2_unmatured": int(s2_data["unmatured"].sum()),
        "s2_matured": int((s2_data["unmatured"] == 0).sum()),
        "s2_active_dec26": int(s2_data["active_dec26"].sum()),
        "s2_pay_raw": s2_pay_raw,
        "s2_pay_dups": s2_pay_dups,
        "s2_pay_clean": len(s2_data["pay_reg"]),
        "s3_raw_rows": s3_raw,
        "s3_dups_dropped": s3_dups,
        "s3_clean_rows": len(s3_data["region"]),
        "s3_legacy_mapped": s3_legacy,
        "s3_closed": int(s3_data["is_closed"].sum()),
        "s3_open": int((~s3_data["is_closed"]).sum()),
        "s3_post_ref": int(s3_data["post_ref"].sum()),
        "s3_post_closed": int((s3_data["is_closed"] & s3_data["post_ref"]).sum()),
        "s3_registry_notices": reg_notices,
        "s3_target_cases": len(s3_data["t_reg"]),
        "reform_dates": {r: reform_dates[r].isoformat() for r in REGIONS},
    }

    return {
        "schedule": schedule,
        "xwalk": xwalk,
        "reform_dates": reform_dates,
        "s1_data": s1_data,
        "s2_data": s2_data,
        "s3_data": s3_data,
        "controls": controls,
    }


def _combine(schedule, s1_map, s2_map, s3_map):
    out = {}
    for r in REGIONS:
        m = schedule[r]
        out[r] = float(
            m["w1_flow_m"] * (s1_map[r] / 100.0)
            + m["w2_plan_m"] * ((s2_map[r] - m["dca_bench_pct"]) / 100.0)
            - m["w3_enf_m"] * (s3_map[r] / 100.0)
        )
    return out


def _qualifying_set(surplus_map):
    ranked = sorted(REGIONS, key=lambda r: -surplus_map[r])
    qual = [r for r in ranked if surplus_map[r] >= HURDLE_EUR_M][:CAP_REGIONS]
    return sorted(qual)


# ==============================================================================
# BLIND ESTIMATORS FOR STEP 1, STEP 2, STEP 3
# ==============================================================================

def _s1_fit_pwe_tv(exit_m, status, enroll_m, X_cov, weights, bin_width=1.0, H=24.0):
    edges = np.arange(0.0, H + 1e-9, bin_width)
    nb = len(edges) - 1
    p_cov = X_cov.shape[1] if X_cov is not None else 0
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)

    def fit_cause(cause_code):
        expo0 = np.zeros((len(exit_m), nb))
        expo1 = np.zeros((len(exit_m), nb))
        ev0 = np.zeros((len(exit_m), nb))
        ev1 = np.zeros((len(exit_m), nb))
        is_ev = (status == cause_code)
        for j in range(nb):
            a, b = edges[j], edges[j + 1]
            t_hi = np.minimum(exit_m, b)
            split = np.clip(enr_t, a, t_hi)
            expo0[:, j] = np.maximum(0.0, split - a)
            expo1[:, j] = np.maximum(0.0, t_hi - split)
            in_b = is_ev & (exit_m > a) & (exit_m <= b)
            ev0[:, j] = (in_b & (exit_m < enr_t - 1e-9)).astype(float)
            ev1[:, j] = (in_b & (exit_m >= enr_t - 1e-9)).astype(float)

        w = weights[:, None]
        w_ev0, w_ev1 = w * ev0, w * ev1
        w_ex0, w_ex1 = w * expo0, w * expo1
        sum_ev_j = np.sum(w_ev0 + w_ev1, axis=0)
        sum_ev1 = float(np.sum(w_ev1))
        sum_ev_x = (np.sum(w_ev0 + w_ev1, axis=1) @ X_cov)

        def nll_and_grad(theta):
            log_lam = np.clip(theta[:nb], -12.0, 4.0)
            bz = float(np.clip(theta[nb], -4.0, 4.0))
            bx = np.clip(theta[nb + 1:], -4.0, 4.0)
            lam = np.exp(log_lam)
            eb = math.exp(bz)
            ex = np.exp(np.clip(X_cov @ bx, -8.0, 8.0))
            eff_e0 = w_ex0 * ex[:, None]
            eff_e1 = (w_ex1 * eb) * ex[:, None]
            eff_tot = eff_e0 + eff_e1
            mu_j = np.sum(eff_tot, axis=0)
            nll = -(np.dot(sum_ev_j, log_lam) + sum_ev1 * bz + np.dot(sum_ev_x, bx) - np.dot(lam, mu_j))
            g_ll = -(sum_ev_j - lam * mu_j)
            g_bz = -(sum_ev1 - float(np.dot(lam, np.sum(eff_e1, axis=0))))
            g_bx = -(sum_ev_x - ((eff_tot @ lam) @ X_cov))
            return float(nll), np.concatenate([g_ll, [g_bz], g_bx])

        init_lam = np.log(np.maximum(1e-4, sum_ev_j / np.maximum(1.0, np.sum(w_ex0 + w_ex1, axis=0))))
        th0 = np.concatenate([init_lam, [0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll_and_grad, th0, jac=True, method="L-BFGS-B")
        th = res.x
        return np.exp(np.clip(th[:nb], -12.0, 4.0)), float(th[nb]), th[nb + 1:]

    lam_c, bz_c, bx_c = fit_cause(1)
    lam_w, bz_w, bx_w = fit_cause(2)
    return {"edges": edges, "lam_c": lam_c, "bz_c": bz_c, "bx_c": bx_c, "lam_w": lam_w, "bz_w": bz_w, "bx_w": bx_w}


def _s1_predict_pwe_lift(fit, X_cov, sev_c_vec, sev_w_vec, sev_o_vec, weights=None):
    edges = fit["edges"]
    dt_b = np.diff(edges)
    n = len(sev_c_vec)
    mc = np.exp(np.clip(X_cov @ fit["bx_c"], -8.0, 8.0))
    mw = np.exp(np.clip(X_cov @ fit["bx_w"], -8.0, 8.0))

    def exp_rec(z_val):
        ec = math.exp(fit["bz_c"] * z_val)
        ew = math.exp(fit["bz_w"] * z_val)
        S = np.ones(n)
        pc = np.zeros(n)
        pw = np.zeros(n)
        for j, d in enumerate(dt_b):
            rc = mc * (fit["lam_c"][j] * ec)
            rw = mw * (fit["lam_w"][j] * ew)
            rt = np.maximum(1e-12, rc + rw)
            ex = 1.0 - np.exp(-rt * d)
            pc += S * ex * (rc / rt)
            pw += S * ex * (rw / rt)
            S *= np.exp(-rt * d)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    r0 = exp_rec(0.0)
    r1 = exp_rec(1.0)
    if weights is None:
        return float(np.mean(r1 - r0))
    return float(np.average(r1 - r0, weights=weights))


def _s1_fit_weibull_tv(exit_m, status, enroll_m, X_cov, weights, H=24.0):
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)
    p_cov = X_cov.shape[1]

    def fit_cause(cause_code):
        is_ev = (status == cause_code).astype(float)
        t_split = np.minimum(exit_m, enr_t)

        def nll(th):
            k = math.exp(np.clip(th[0], -2.0, 2.5))
            lam = math.exp(np.clip(th[1], -1.0, 5.0))
            bz = float(np.clip(th[2], -4.0, 4.0))
            bx = np.clip(th[3:], -4.0, 4.0)
            eb = math.exp(bz)
            ex = np.exp(np.clip(X_cov @ bx, -8.0, 8.0))
            log_h = math.log(k) - k * math.log(lam) + (k - 1.0) * np.log(exit_m) + (X_cov @ bx) + bz * (exit_m >= enr_t - 1e-9)
            H_pre = ex * ((t_split / lam) ** k)
            H_post = ex * eb * np.maximum(0.0, (exit_m / lam) ** k - (t_split / lam) ** k)
            return float(-np.sum(weights * (is_ev * log_h - H_pre - H_post)))

        th0 = np.concatenate([[0.0, math.log(12.0), 0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll, th0, method="BFGS")
        th = res.x
        return math.exp(np.clip(th[0], -2.0, 2.5)), math.exp(np.clip(th[1], -1.0, 5.0)), float(th[2]), th[3:]

    kc, lc, bzc, bxc = fit_cause(1)
    kw, lw, bzw, bxw = fit_cause(2)
    return (kc, lc, bzc, bxc, kw, lw, bzw, bxw)


def _s1_predict_weibull_lift(pars, X_cov, sev_c_vec, sev_w_vec, sev_o_vec, H=24.0):
    kc, lc, bzc, bxc, kw, lw, bzw, bxw = pars
    tg = np.linspace(1e-3, H, 240)
    h0c = (kc / lc) * ((tg / lc) ** (kc - 1.0))
    h0w = (kw / lw) * ((tg / lw) ** (kw - 1.0))
    H0c = (tg / lc) ** kc
    H0w = (tg / lw) ** kw
    mc = np.exp(np.clip(X_cov @ bxc, -8.0, 8.0))
    mw = np.exp(np.clip(X_cov @ bxw, -8.0, 8.0))

    def exp_rec(z_val):
        mcz = mc[:, None] * math.exp(bzc * z_val)
        mwz = mw[:, None] * math.exp(bzw * z_val)
        S = np.exp(-(mcz * H0c[None, :] + mwz * H0w[None, :]))
        pc = np.trapezoid(S * (mcz * h0c[None, :]), tg, axis=1)
        pw = np.trapezoid(S * (mwz * h0w[None, :]), tg, axis=1)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    return float(np.mean(exp_rec(1.0) - exp_rec(0.0)))


def _s1_fit_discrete_glm(exit_m, status, enroll_m, X_cov, link="logit", H=24):
    enr_t = np.where(np.isfinite(enroll_m), enroll_m, H + 10.0)
    nb = int(H)
    rows_m, rows_z, rows_x, rows_y1, rows_y2 = [], [], [], [], []
    for m_idx in range(nb):
        a, b = float(m_idx), float(m_idx + 1)
        at_risk = exit_m > a + 1e-9
        if not np.any(at_risk):
            continue
        t_sub = exit_m[at_risk]
        st_sub = status[at_risk]
        enr_sub = enr_t[at_risk]
        z_sub = (enr_sub <= np.minimum(t_sub, a + 0.5)).astype(float)
        y1 = ((st_sub == 1) & (t_sub <= b + 1e-9)).astype(float)
        y2 = ((st_sub == 2) & (t_sub <= b + 1e-9)).astype(float)
        rows_m.append(np.full(at_risk.sum(), m_idx, dtype=int))
        rows_z.append(z_sub)
        rows_x.append(X_cov[at_risk])
        rows_y1.append(y1)
        rows_y2.append(y2)
    m_arr = np.concatenate(rows_m)
    z_arr = np.concatenate(rows_z)
    x_arr = np.vstack(rows_x)
    y1_arr = np.concatenate(rows_y1)
    y2_arr = np.concatenate(rows_y2)
    p_cov = x_arr.shape[1]

    def fit_bin(y):
        def nll_grad(th):
            alpha, bz, bx = th[:nb], th[nb], th[nb + 1:]
            eta = np.clip(alpha[m_arr] + bz * z_arr + x_arr @ bx, -12.0, 12.0)
            if link == "logit":
                pr = special.expit(eta)
                nll = -np.sum(y * np.log(np.clip(pr, 1e-12, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - pr, 1e-12, 1.0)))
                diff = pr - y
            else:
                ee = np.exp(np.clip(eta, -12.0, 3.0))
                pr = np.clip(1.0 - np.exp(-ee), 1e-12, 1.0 - 1e-12)
                nll = -np.sum(y * np.log(pr) + (1.0 - y) * (-ee))
                diff = (ee * (1.0 - pr) / pr) * (-y) + ee * (1.0 - y)
            g_a = np.bincount(m_arr, weights=diff, minlength=nb)
            g_z = float(np.dot(diff, z_arr))
            g_x = diff @ x_arr
            return float(nll), np.concatenate([g_a, [g_z], g_x])

        th0 = np.concatenate([np.full(nb, -3.2), [0.0], np.zeros(p_cov)])
        res = optimize.minimize(nll_grad, th0, jac=True, method="L-BFGS-B")
        return res.x[:nb], float(res.x[nb]), res.x[nb + 1:]

    a1, bz1, bx1 = fit_bin(y1_arr)
    a2, bz2, bx2 = fit_bin(y2_arr)
    return (a1, bz1, bx1, a2, bz2, bx2, link)


def _s1_predict_discrete_lift(pars, X_cov, sev_c_vec, sev_w_vec, sev_o_vec):
    a1, bz1, bx1, a2, bz2, bx2, link = pars
    nb = len(a1)
    n = len(sev_c_vec)
    xb1, xb2 = X_cov @ bx1, X_cov @ bx2

    def prob_fn(eta):
        if link == "logit":
            return special.expit(np.clip(eta, -12.0, 12.0))
        return 1.0 - np.exp(-np.exp(np.clip(eta, -12.0, 3.0)))

    def exp_rec(z_val):
        S = np.ones(n)
        pc = np.zeros(n)
        pw = np.zeros(n)
        for m in range(nb):
            h1 = prob_fn(a1[m] + bz1 * z_val + xb1)
            h2 = prob_fn(a2[m] + bz2 * z_val + xb2)
            tot = h1 + h2
            scale = np.where(tot > 0.995, 0.995 / np.maximum(tot, 1e-9), 1.0)
            h1 *= scale
            h2 *= scale
            pc += S * h1
            pw += S * h2
            S *= np.maximum(0.0, 1.0 - h1 - h2)
        po = np.maximum(0.0, 1.0 - pc - pw)
        return pc * sev_c_vec + pw * sev_w_vec + po * sev_o_vec

    return float(np.mean(exp_rec(1.0) - exp_rec(0.0)))


def _s1_static_aipw(recov_pct, restruct_flag, X_cov, mask):
    y = recov_pct[mask]
    a = restruct_flag[mask].astype(float)
    X = X_cov[mask]
    Xd = np.column_stack([np.ones(len(y)), X])

    def ps_nll(b):
        p = special.expit(np.clip(Xd @ b, -12.0, 12.0))
        return float(-np.sum(a * np.log(np.clip(p, 1e-12, 1.0)) + (1.0 - a) * np.log(np.clip(1.0 - p, 1e-12, 1.0))))

    b_ps = optimize.minimize(ps_nll, np.zeros(Xd.shape[1]), method="BFGS").x
    e_hat = np.clip(special.expit(Xd @ b_ps), 0.05, 0.95)
    b1 = np.linalg.lstsq(Xd[a == 1], y[a == 1], rcond=None)[0]
    b0 = np.linalg.lstsq(Xd[a == 0], y[a == 0], rcond=None)[0]
    m1, m0 = Xd @ b1, Xd @ b0
    return float(np.mean((m1 + (a / e_hat) * (y - m1)) - (m0 + ((1.0 - a) / (1.0 - e_hat)) * (y - m0))))


def solve_step1(s1):
    reg, exit_m, status = s1["region"], s1["exit_m"], s1["status"]
    rf, enr_m, rec = s1["restruct_flag"], s1["enroll_m"], s1["recov_pct"]
    mo, yr, pr = s1["max_obs"], s1["def_year"], s1["principal_k"]
    bz, cz, sec = s1["bureau_z"], s1["coll_z"], s1["sector"]

    m_c = (status == 1) & np.isfinite(rec)
    m_w = (status == 2) & np.isfinite(rec)
    m_o = (status == 0) & np.isfinite(rec)
    bc_sev = np.linalg.lstsq(np.column_stack([np.ones(m_c.sum()), cz[m_c]]), rec[m_c], rcond=None)[0]
    bw_sev = np.linalg.lstsq(np.column_stack([np.ones(m_w.sum()), cz[m_w]]), rec[m_w], rcond=None)[0]
    bo_sev = np.linalg.lstsq(np.column_stack([np.ones(m_o.sum()), cz[m_o]]), rec[m_o], rcond=None)[0]

    sc_trim = float(stats.trim_mean(rec[m_c] - bc_sev[1] * cz[m_c], 0.02))
    sw_trim = float(stats.trim_mean(rec[m_w] - bw_sev[1] * cz[m_w], 0.02))
    so_trim = float(stats.trim_mean(rec[m_o] - bo_sev[1] * cz[m_o], 0.02))

    X_base = np.column_stack([bz, cz])
    X_quad = np.column_stack([bz, cz, bz ** 2, cz ** 2])
    sec_d = np.column_stack([(sec == k).astype(float) for k in (1, 2, 3)])
    X_sec = np.column_stack([bz, cz, sec_d])

    sev_c_all = bc_sev[0] + bc_sev[1] * cz
    sev_w_all = bw_sev[0] + bw_sev[1] * cz
    sev_o_all = bo_sev[0] + bo_sev[1] * cz
    sev_c_tr = sc_trim + bc_sev[1] * cz
    sev_w_tr = sw_trim + bw_sev[1] * cz
    sev_o_tr = so_trim + bo_sev[1] * cz

    variant_names = [
        "V_S1_pwe_1m_gold", "V_S1_pwe_0p5m_breslow", "V_S1_pwe_1p5m", "V_S1_pwe_2m", "V_S1_pwe_3m",
        "V_S1_weibull_tv", "V_S1_disc_logit", "V_S1_disc_cloglog", "V_S1_principal_wt",
        "V_S1_quad_cov_tv", "V_S1_sector_fe_tv", "V_S1_recent_2022", "V_S1_mature_2024", "V_S1_trimmed_sev",
    ]
    variants = {vn: {} for vn in variant_names}
    fitted_s1 = {}

    for ri, rname in enumerate(REGIONS):
        m = reg == ri
        w1 = np.ones(m.sum())
        sc_m, sw_m, so_m = sev_c_all[m], sev_w_all[m], sev_o_all[m]

        f_gold = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1, bin_width=1.0)
        variants["V_S1_pwe_1m_gold"][rname] = _s1_predict_pwe_lift(f_gold, X_base[m], sc_m, sw_m, so_m)
        fitted_s1[rname] = {
            "bz_c": round(float(f_gold["bz_c"]), 4),
            "bz_w": round(float(f_gold["bz_w"]), 4),
            "hr_cure": round(math.exp(f_gold["bz_c"]), 3),
            "hr_wo": round(math.exp(f_gold["bz_w"]), 3),
            "median_enroll_m": round(float(np.nanmedian(enr_m[m])), 2),
            "early_cure_share_pct": round(100.0 * float(np.mean((status[m] == 1) & (exit_m[m] < 4.0))), 2),
            "early_wo_share_pct": round(100.0 * float(np.mean((status[m] == 2) & (exit_m[m] < 4.0))), 2),
        }

        for vname, bw in [("V_S1_pwe_0p5m_breslow", 0.5), ("V_S1_pwe_1p5m", 1.5), ("V_S1_pwe_2m", 2.0), ("V_S1_pwe_3m", 3.0)]:
            f = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1, bin_width=bw)
            variants[vname][rname] = _s1_predict_pwe_lift(f, X_base[m], sc_m, sw_m, so_m)

        fw = _s1_fit_weibull_tv(exit_m[m], status[m], enr_m[m], X_base[m], w1)
        variants["V_S1_weibull_tv"][rname] = _s1_predict_weibull_lift(fw, X_base[m], sc_m, sw_m, so_m)

        fdl = _s1_fit_discrete_glm(exit_m[m], status[m], enr_m[m], X_base[m], link="logit")
        variants["V_S1_disc_logit"][rname] = _s1_predict_discrete_lift(fdl, X_base[m], sc_m, sw_m, so_m)

        fdc = _s1_fit_discrete_glm(exit_m[m], status[m], enr_m[m], X_base[m], link="cloglog")
        variants["V_S1_disc_cloglog"][rname] = _s1_predict_discrete_lift(fdc, X_base[m], sc_m, sw_m, so_m)

        fpw = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_base[m], pr[m] / np.mean(pr[m]), bin_width=1.0)
        variants["V_S1_principal_wt"][rname] = _s1_predict_pwe_lift(fpw, X_base[m], sc_m, sw_m, so_m, weights=pr[m])

        fq = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_quad[m], w1, bin_width=1.0)
        variants["V_S1_quad_cov_tv"][rname] = _s1_predict_pwe_lift(fq, X_quad[m], sc_m, sw_m, so_m)

        fsec = _s1_fit_pwe_tv(exit_m[m], status[m], enr_m[m], X_sec[m], w1, bin_width=1.0)
        variants["V_S1_sector_fe_tv"][rname] = _s1_predict_pwe_lift(fsec, X_sec[m], sc_m, sw_m, so_m)

        m22 = m & (yr >= 2022)
        f22 = _s1_fit_pwe_tv(exit_m[m22], status[m22], enr_m[m22], X_base[m22], np.ones(m22.sum()), bin_width=1.0)
        variants["V_S1_recent_2022"][rname] = _s1_predict_pwe_lift(f22, X_base[m], sc_m, sw_m, so_m)

        m24 = m & (yr <= 2024)
        f24 = _s1_fit_pwe_tv(exit_m[m24], status[m24], enr_m[m24], X_base[m24], np.ones(m24.sum()), bin_width=1.0)
        variants["V_S1_mature_2024"][rname] = _s1_predict_pwe_lift(f24, X_base[m], sc_m, sw_m, so_m)

        variants["V_S1_trimmed_sev"][rname] = _s1_predict_pwe_lift(f_gold, X_base[m], sev_c_tr[m], sev_w_tr[m], sev_o_tr[m])

    golden = variants["V_S1_pwe_1m_gold"]
    direct, rigorous, ofs_s1, cutoff_s1, over_s1 = {}, {}, {}, {}, {}
    for ri, rname in enumerate(REGIONS):
        m_mat = (reg == ri) & (mo >= S1_HORIZON - 0.1) & np.isfinite(rec)
        m_all = (reg == ri) & np.isfinite(rec)
        direct[rname] = float(np.mean(rec[m_all & (rf == 1)]) - np.mean(rec[m_all & (rf == 0)]))
        rigorous[rname] = _s1_static_aipw(rec, rf, X_base, m_mat)
        m_cut3 = m_mat & (exit_m >= 3.0)
        ofs_s1[rname] = float(np.mean(rec[m_cut3 & (rf == 1)]) - np.mean(rec[m_cut3 & (rf == 0)]))
        m_cut4 = m_mat & (exit_m >= 4.0)
        cutoff_s1[rname] = _s1_static_aipw(rec, rf, X_base, m_cut4)
        m_ne = m_mat & (~((rf == 0) & (status == 1) & (exit_m < 4.5)))
        over_s1[rname] = float(np.mean(rec[m_ne & (rf == 1)]) - np.mean(rec[m_ne & (rf == 0)]))

    # F1 out-of-time falsification
    f1_obs, f1_pred_g = {}, {}
    sev_gap = float(bc_sev[0] - bw_sev[0])
    dir_tr, rig_tr, ofs_tr, cut_tr, ovr_tr = {}, {}, {}, {}, {}
    for ri, rname in enumerate(REGIONS):
        m_tr = (reg == ri) & (yr <= 2023)
        f_tr = _s1_fit_pwe_tv(exit_m[m_tr], status[m_tr], enr_m[m_tr], X_base[m_tr], np.ones(m_tr.sum()), bin_width=2.0)

        m_te = (reg == ri) & (yr >= 2024) & (exit_m > 2.0) & (exit_m <= 18.0) & ((status == 1) | (status == 2))
        te_t, te_st = exit_m[m_te], status[m_te]
        te_enr = np.where(np.isfinite(enr_m[m_te]), enr_m[m_te], 99.0)
        te_x = X_base[m_te]
        z_at_exit = (te_t >= te_enr - 1e-9)
        f1_obs[rname] = (float(np.mean(te_st[z_at_exit] == 1)) - float(np.mean(te_st[~z_at_exit] == 1))) * sev_gap

        bin_idx = np.clip(np.floor(te_t / 2.0).astype(int), 0, len(f_tr["lam_c"]) - 1)
        hc = f_tr["lam_c"][bin_idx] * np.exp(te_x @ f_tr["bx_c"] + f_tr["bz_c"] * z_at_exit)
        hw = f_tr["lam_w"][bin_idx] * np.exp(te_x @ f_tr["bx_w"] + f_tr["bz_w"] * z_at_exit)
        p_cure = hc / (hc + hw)
        f1_pred_g[rname] = (float(np.mean(p_cure[z_at_exit])) - float(np.mean(p_cure[~z_at_exit]))) * sev_gap

        m_trm = m_tr & (mo >= S1_HORIZON - 0.1) & np.isfinite(rec)
        dir_tr[rname] = float(np.mean(rec[m_trm & (rf == 1)]) - np.mean(rec[m_trm & (rf == 0)]))
        rig_tr[rname] = _s1_static_aipw(rec, rf, X_base, m_trm)
        m_c3 = m_trm & (exit_m >= 3.0)
        ofs_tr[rname] = float(np.mean(rec[m_c3 & (rf == 1)]) - np.mean(rec[m_c3 & (rf == 0)]))
        m_c4 = m_trm & (exit_m >= 4.0)
        cut_tr[rname] = _s1_static_aipw(rec, rf, X_base, m_c4)
        m_ne = m_trm & (~((rf == 0) & (status == 1) & (exit_m < 4.5)))
        ovr_tr[rname] = float(np.mean(rec[m_ne & (rf == 1)]) - np.mean(rec[m_ne & (rf == 0)]))

    def f1_mae(pmap):
        return float(np.mean([abs(pmap[r] - f1_obs[r]) for r in REGIONS]))

    f1 = {
        "golden": f1_mae(f1_pred_g), "direct": f1_mae(dir_tr), "rigorous": f1_mae(rig_tr),
        "ofs": f1_mae(ofs_tr), "cutoff": f1_mae(cut_tr), "over": f1_mae(ovr_tr),
    }
    sev_info = {
        "cure_base_pct": round(float(bc_sev[0]), 2),
        "wo_base_pct": round(float(bw_sev[0]), 2),
        "open_24m_base_pct": round(float(bo_sev[0]), 2),
        "coll_slope_cure": round(float(bc_sev[1]), 2),
    }
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs_s1, "cutoff": cutoff_s1, "over": over_s1, "f1": f1,
        "fitted": fitted_s1, "sev": sev_info,
    }


def _fit_cs_weibull(ages, alive, tiers=None, weights=None):
    if weights is None:
        weights = np.ones(len(ages))
    use_tier = tiers is not None
    t1 = (tiers == 1).astype(float) if use_tier else None
    t2 = (tiers == 2).astype(float) if use_tier else None

    def nll(th):
        k = math.exp(np.clip(th[0], -1.5, 2.0))
        lam = math.exp(np.clip(th[1], 1.0, 6.5))
        eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0)) if use_tier else 1.0
        H = eb * ((ages / lam) ** k)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(weights * (alive * (-H) + (1.0 - alive) * np.log(1.0 - S))))

    th0 = [0.2, math.log(55.0), 0.2, 0.4] if use_tier else [0.2, math.log(55.0)]
    th = optimize.minimize(nll, th0, method="BFGS").x
    return (
        math.exp(np.clip(th[0], -1.5, 2.0)),
        math.exp(np.clip(th[1], 1.0, 6.5)),
        (0.0, float(th[2]), float(th[3])) if use_tier else (0.0, 0.0, 0.0),
    )


def _fit_cs_loglogistic(ages, alive, tiers):
    t1, t2 = (tiers == 1).astype(float), (tiers == 2).astype(float)

    def nll(th):
        k, lam = math.exp(np.clip(th[0], -1.5, 2.2)), math.exp(np.clip(th[1], 1.0, 6.5))
        eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0))
        S = np.clip(1.0 / (1.0 + eb * ((ages / lam) ** k)), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * np.log(S) + (1.0 - alive) * np.log(1.0 - S)))

    th = optimize.minimize(nll, [0.3, math.log(60.0), 0.2, 0.4], method="BFGS").x
    return math.exp(np.clip(th[0], -1.5, 2.2)), math.exp(np.clip(th[1], 1.0, 6.5)), (0.0, float(th[2]), float(th[3]))


def _fit_cs_gompertz(ages, alive, tiers):
    t1, t2 = (tiers == 1).astype(float), (tiers == 2).astype(float)

    def nll(th):
        a0 = math.exp(np.clip(th[0], -9.0, -1.0))
        g = float(np.clip(th[1], -0.04, 0.08))
        eb = np.exp(np.clip(th[2] * t1 + th[3] * t2, -3.0, 3.0))
        H = eb * a0 * ages if abs(g) < 1e-5 else eb * (a0 / g) * (np.exp(np.clip(g * ages, -10.0, 10.0)) - 1.0)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)))

    th = optimize.minimize(nll, [-4.5, 0.015, 0.2, 0.4], method="BFGS").x
    return math.exp(np.clip(th[0], -9.0, -1.0)), float(np.clip(th[1], -0.04, 0.08)), (0.0, float(th[2]), float(th[3]))


def _fit_cs_pwe(ages, alive, tiers, bin_w=6.0):
    edges = np.arange(0.0, 72.0 + 1e-9, bin_w)
    nb = len(edges) - 1
    expo = np.column_stack([np.clip(ages - edges[j], 0.0, bin_w) for j in range(nb)])
    t1, t2 = (tiers == 1).astype(float), (tiers == 2).astype(float)

    def nll(th):
        rates = np.exp(np.clip(th[:nb], -10.0, -0.5))
        eb = np.exp(np.clip(th[nb] * t1 + th[nb + 1] * t2, -3.0, 3.0))
        H = eb * (expo @ rates)
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        pen = 0.25 * float(np.sum(np.diff(th[:nb]) ** 2))
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)) + pen)

    th = optimize.minimize(nll, np.concatenate([np.full(nb, -4.2), [0.2, 0.4]]), method="L-BFGS-B").x
    return edges, np.exp(np.clip(th[:nb], -10.0, -0.5)), (0.0, float(th[nb]), float(th[nb + 1]))


def _fit_cs_cloglog_quad(ages, alive, tiers):
    la = np.log(np.maximum(0.5, ages))
    X = np.column_stack([np.ones(len(ages)), la, la ** 2, (tiers == 1).astype(float), (tiers == 2).astype(float)])

    def nll(th):
        H = np.exp(np.clip(X @ th, -10.0, 3.0))
        S = np.clip(np.exp(-H), 1e-12, 1.0 - 1e-12)
        return float(-np.sum(alive * (-H) + (1.0 - alive) * np.log(1.0 - S)))

    return optimize.minimize(nll, [-4.5, 1.2, 0.0, 0.2, 0.4], method="BFGS").x


def _fit_cs_isotonic_pava(ages, alive):
    edges = np.arange(0.0, 63.0, 3.0)
    mids, vals, wts = [], [], []
    for j in range(len(edges) - 1):
        m = (ages >= edges[j]) & (ages < edges[j + 1])
        if m.sum() >= 8:
            mids.append(0.5 * (edges[j] + edges[j + 1]))
            vals.append(float(np.mean(alive[m])))
            wts.append(float(m.sum()))
    blocks = [[v, w, 1] for v, w in zip(vals, wts)]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            wn = blocks[i][1] + blocks[i + 1][1]
            vn = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / wn
            blocks[i] = [vn, wn, blocks[i][2] + blocks[i + 1][2]]
            blocks.pop(i + 1)
            if i > 0:
                i -= 1
        else:
            i += 1
    iso_s = []
    for v, _, cnt in blocks:
        iso_s.extend([v] * cnt)
    mids = np.array([0.0] + mids)
    iso_s = np.clip(np.array([1.0] + iso_s), 0.02, 1.0)
    h_tail = max(0.001, -(math.log(iso_s[-1]) - math.log(iso_s[max(0, len(iso_s) - 5)])) / max(1.0, mids[-1] - mids[max(0, len(mids) - 5)]))
    return mids, iso_s, h_tail


def solve_step2(s2):
    reg, age, yr = s2["region"], s2["age_dec26"], s2["orig_year"]
    tenor, tier, sched = s2["tenor"], s2["tier"], s2["sched_mo"]
    unm = s2["unmatured"] == 1
    act = s2["active_dec26"] == 1
    pr_reg, pr_age, pr_tier, pr_mo, pr_y = s2["pay_reg"], s2["pay_age"], s2["pay_tier"], s2["pay_mo"], s2["pay_ratio"]

    def build_pay_X(r_arr, a_arr, t_arr, m_arr, use_season=True, use_quad=False):
        cols = [np.ones(len(a_arr)), a_arr]
        if use_quad:
            cols.append((a_arr / 24.0) ** 2)
        for ri in range(1, len(REGIONS)):
            cols.append((r_arr == ri).astype(float))
        for ti in (1, 2):
            cols.append((t_arr == ti).astype(float))
        if use_season:
            for mi in range(1, 12):
                cols.append((m_arr == mi).astype(float))
        return np.column_stack(cols)

    b_pay_full = np.linalg.lstsq(build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, True, False), pr_y, rcond=None)[0]
    b_pay_noseas = np.linalg.lstsq(build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, False, False), pr_y, rcond=None)[0]
    b_pay_quad = np.linalg.lstsq(build_pay_X(pr_reg, pr_age, pr_tier, pr_mo, True, True), pr_y, rcond=None)[0]

    def project_region(ri, S_fn, pay_b=b_pay_full, use_season=True, use_quad=False, offset=0.5):
        idx = np.where((reg == ri) & act)[0]
        a0_arr, u_arr, t_arr, sc_arr = [], [], [], []
        for ai in idx:
            rem_m = min(12, max(1, int(math.ceil(tenor[ai] - age[ai]))))
            for u in range(1, rem_m + 1):
                a0_arr.append(age[ai])
                u_arr.append(u)
                t_arr.append(tier[ai])
                sc_arr.append(sched[ai])
        a0_arr = np.array(a0_arr)
        u_arr = np.array(u_arr, dtype=int)
        t_arr = np.array(t_arr, dtype=int)
        sc_arr = np.array(sc_arr)
        a_eval = a0_arr + u_arr - offset
        p_surv = np.clip(np.clip(S_fn(a_eval, t_arr), 1e-9, 1.0) / np.clip(S_fn(a0_arr, t_arr), 1e-9, 1.0), 0.0, 1.0)
        Xp = build_pay_X(np.full(len(a_eval), ri, dtype=int), a_eval, t_arr, u_arr - 1, use_season, use_quad)
        r_hat = np.clip(Xp @ pay_b, 0.40, 0.995)
        return float(100.0 * np.sum(sc_arr * p_surv * r_hat) / np.sum(sc_arr))

    vnames = [
        "V_S2_weibull_tier_gold", "V_S2_weibull_notier", "V_S2_loglogistic", "V_S2_gompertz",
        "V_S2_pwe_6m", "V_S2_pwe_12m", "V_S2_cloglog_quad", "V_S2_isotonic_pava",
        "V_S2_bal_weighted", "V_S2_recent_2022", "V_S2_recent_2023",
        "V_S2_pay_noseas", "V_S2_pay_quad", "V_S2_end_month_step",
    ]
    variants = {vn: {} for vn in vnames}
    fitted_s2 = {}

    for ri, rname in enumerate(REGIONS):
        mu = (reg == ri) & unm
        ag, al, tr, sc = age[mu], act[mu].astype(float), tier[mu], sched[mu]

        k, lam, bt = _fit_cs_weibull(ag, al, tr)
        bt_arr = np.array(bt)
        S_wb = lambda a, t, k=k, lam=lam, bt_arr=bt_arr: np.exp(-np.exp(bt_arr[t]) * ((a / lam) ** k))
        variants["V_S2_weibull_tier_gold"][rname] = project_region(ri, S_wb)
        variants["V_S2_pay_noseas"][rname] = project_region(ri, S_wb, b_pay_noseas, use_season=False)
        variants["V_S2_pay_quad"][rname] = project_region(ri, S_wb, b_pay_quad, use_quad=True)
        variants["V_S2_end_month_step"][rname] = project_region(ri, S_wb, offset=0.0)

        m_reg = reg == ri
        fitted_s2[rname] = {
            "weibull_k": round(float(k), 3),
            "weibull_lam_m": round(float(lam), 2),
            "unmatured_n": int(mu.sum()),
            "matured_n": int((m_reg & (~unm)).sum()),
            "active_dec26_n": int((m_reg & act).sum()),
            "unmatured_survival_pct": round(100.0 * float(np.mean(act[mu])), 2),
            "raw_active_over_all_pct": round(100.0 * float(np.mean(act[m_reg])), 2),
        }

        kn, ln, _ = _fit_cs_weibull(ag, al, None)
        variants["V_S2_weibull_notier"][rname] = project_region(ri, lambda a, t, k=kn, lam=ln: np.exp(-((a / lam) ** k)))

        kl, ll, btl = _fit_cs_loglogistic(ag, al, tr)
        btl_a = np.array(btl)
        variants["V_S2_loglogistic"][rname] = project_region(ri, lambda a, t, k=kl, lam=ll, ba=btl_a: 1.0 / (1.0 + np.exp(ba[t]) * ((a / lam) ** k)))

        a0g, gg, btg = _fit_cs_gompertz(ag, al, tr)
        btg_a = np.array(btg)
        def S_gomp(a, t, a0=a0g, g=gg, ba=btg_a):
            if abs(g) < 1e-5:
                return np.exp(-np.exp(ba[t]) * a0 * a)
            return np.exp(-np.exp(ba[t]) * (a0 / g) * (np.exp(np.clip(g * a, -10.0, 10.0)) - 1.0))
        variants["V_S2_gompertz"][rname] = project_region(ri, S_gomp)

        for vnm, bw in [("V_S2_pwe_6m", 6.0), ("V_S2_pwe_12m", 12.0)]:
            ed, rts, btp = _fit_cs_pwe(ag, al, tr, bin_w=bw)
            btp_a = np.array(btp)
            def S_pwe(a, t, ed=ed, rts=rts, ba=btp_a, bw=bw):
                ex = np.column_stack([np.clip(a - ed[j], 0.0, bw) for j in range(len(rts))])
                return np.exp(-np.exp(ba[t]) * (ex @ rts))
            variants[vnm][rname] = project_region(ri, S_pwe)

        th_cl = _fit_cs_cloglog_quad(ag, al, tr)
        def S_cl(a, t, th=th_cl):
            la = np.log(np.maximum(0.5, a))
            eta = np.clip(th[0] + th[1] * la + th[2] * (la ** 2) + th[3] * (t == 1) + th[4] * (t == 2), -10.0, 3.0)
            return np.exp(-np.exp(eta))
        variants["V_S2_cloglog_quad"][rname] = project_region(ri, S_cl)

        mids, iso_s, h_tail = _fit_cs_isotonic_pava(ag, al)
        def S_iso(a, t, mids=mids, iso_s=iso_s, ht=h_tail):
            base = np.interp(np.minimum(a, mids[-1]), mids, iso_s)
            return base * np.exp(-ht * np.maximum(0.0, a - mids[-1]))
        variants["V_S2_isotonic_pava"][rname] = project_region(ri, S_iso)

        kw, lw, btw = _fit_cs_weibull(ag, al, tr, weights=sc / np.mean(sc))
        btw_a = np.array(btw)
        variants["V_S2_bal_weighted"][rname] = project_region(ri, lambda a, t, k=kw, lam=lw, ba=btw_a: np.exp(-np.exp(ba[t]) * ((a / lam) ** k)))

        for vnm, ymin in [("V_S2_recent_2022", 2022), ("V_S2_recent_2023", 2023)]:
            m_sub = mu & (yr >= ymin)
            kr, lr, btr = _fit_cs_weibull(age[m_sub], act[m_sub].astype(float), tier[m_sub])
            btr_a = np.array(btr)
            variants[vnm][rname] = project_region(ri, lambda a, t, k=kr, lam=lr, ba=btr_a: np.exp(-np.exp(ba[t]) * ((a / lam) ** k)))

    golden = variants["V_S2_weibull_tier_gold"]
    direct = {r: float(100.0 * np.mean(pr_y[pr_reg == ri])) for ri, r in enumerate(REGIONS)}
    rigorous = {r: project_region(ri, lambda a, t: np.ones(len(a))) for ri, r in enumerate(REGIONS)}

    k_pool, lam_pool, _ = _fit_cs_weibull(age[unm], act[unm].astype(float), None)
    cutoff_s2 = {r: project_region(ri, lambda a, t, k=k_pool, lam=lam_pool: np.exp(-((a / lam) ** k))) for ri, r in enumerate(REGIONS)}

    ofs_s2, over_s2 = {}, {}
    for ri, rname in enumerate(REGIONS):
        raw_share = float(np.mean(act[reg == ri]))
        ofs_s2[rname] = project_region(ri, lambda a, t, rs=raw_share: np.power(np.clip(rs, 0.1, 0.99), a / 18.0))
        over_s2[rname] = project_region(ri, lambda a, t, rs=raw_share: np.power(np.clip(rs, 0.1, 0.99), a / 12.0))

    # F2 falsification
    even_m = (np.floor(s2["orig_m"]).astype(int) % 2) == 0
    odd_m = ~even_m
    age_bins = [(0.0, 12.0), (12.0, 24.0), (24.0, 36.0), (36.0, 60.0)]
    tr_wb = {r: _fit_cs_weibull(age[(reg == ri) & unm & odd_m], act[(reg == ri) & unm & odd_m].astype(float), tier[(reg == ri) & unm & odd_m]) for ri, r in enumerate(REGIONS)}
    kp_tr, lp_tr, _ = _fit_cs_weibull(age[unm & odd_m], act[unm & odd_m].astype(float), None)

    errs = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for ri, rname in enumerate(REGIONS):
        k, lam, bt = tr_wb[rname]
        bt_a = np.array(bt)
        raw_tr = float(np.mean(act[(reg == ri) & odd_m]))
        for lo, hi in age_bins:
            m_te = (reg == ri) & unm & even_m & (age >= lo) & (age < hi)
            if m_te.sum() < 15:
                continue
            obs_s = 100.0 * float(np.mean(act[m_te]))
            ag_t, tr_t = age[m_te], tier[m_te]
            errs["golden"].append(abs(100.0 * float(np.mean(np.exp(-np.exp(bt_a[tr_t]) * ((ag_t / lam) ** k)))) - obs_s))
            errs["direct"].append(abs(100.0 - obs_s))
            errs["rigorous"].append(abs(100.0 - obs_s))
            errs["cutoff"].append(abs(100.0 * float(np.mean(np.exp(-((ag_t / lp_tr) ** kp_tr)))) - obs_s))
            errs["ofs"].append(abs(100.0 * float(np.mean(np.power(np.clip(raw_tr, 0.1, 0.99), ag_t / 18.0))) - obs_s))
            errs["over"].append(abs(100.0 * float(np.mean(np.power(np.clip(raw_tr, 0.1, 0.99), ag_t / 12.0))) - obs_s))

    f2 = {k: float(np.mean(v)) for k, v in errs.items()}
    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs_s2, "cutoff": cutoff_s2, "over": over_s2, "f2": f2, "fitted": fitted_s2,
    }


def _s3_design(reg, ctype, prin_k, coll, post_flag=None, include_coll=True, cubic_invp=False):
    n = len(reg)
    invp = 85.0 / prin_k
    cols = [np.ones(n), invp]
    if cubic_invp:
        cols.extend([invp ** 2, invp ** 3])
    for ci in (1, 2):
        cols.append((ctype == ci).astype(float))
        cols.append(((ctype == ci).astype(float)) * invp)
    if include_coll:
        cols.append(coll.astype(float))
    for ri in range(1, len(REGIONS)):
        cols.append((reg == ri).astype(float))
    if post_flag is not None:
        pf = post_flag.astype(float)
        for ri in range(len(REGIONS)):
            cols.append(pf * (reg == ri).astype(float))
    return np.column_stack(cols)


def _fit_gamma_log_glm(X, y, weights=None):
    if weights is None:
        weights = np.ones(len(y))
    sw = np.sqrt(weights)
    b0 = np.linalg.lstsq(X * sw[:, None], np.log(np.maximum(1e-4, y)) * sw, rcond=None)[0]

    def obj_grad(b):
        eta = np.clip(X @ b, -6.0, 6.0)
        mu = np.exp(eta)
        return float(np.sum(weights * (y / mu + eta))), X.T @ (weights * (1.0 - y / mu))

    return optimize.minimize(obj_grad, b0, jac=True, method="L-BFGS-B").x


def _fit_log_ols_duan(X, y, weights=None, huber=False):
    ly = np.log(np.maximum(1e-4, y))
    if weights is None:
        weights = np.ones(len(y))
    if not huber:
        sw = np.sqrt(weights)
        b = np.linalg.lstsq(X * sw[:, None], ly * sw, rcond=None)[0]
    else:
        b0 = np.linalg.lstsq(X, ly, rcond=None)[0]
        delta = 0.25
        def h_obj(b):
            r = ly - X @ b
            ar = np.abs(r)
            return float(np.sum(weights * np.where(ar <= delta, 0.5 * r ** 2, delta * (ar - 0.5 * delta))))
        b = optimize.minimize(h_obj, b0, method="BFGS").x
    smear = float(np.average(np.exp(ly - X @ b), weights=weights))
    return b, smear


def solve_step3(s3):
    reg, fm, fy = s3["region"], s3["file_m"], s3["file_year"]
    cy, cl, ct = s3["close_year"], s3["is_closed"], s3["ctype"]
    pr, co, y, pf = s3["principal_k"], s3["coll"], s3["billed_cost_pct"], s3["post_ref"]
    fdates = s3["filing_dates"]
    t_reg, t_ct, t_pr, t_co = s3["t_reg"], s3["t_ctype"], s3["t_prin"], s3["t_coll"]

    def eval_pred(pred_t):
        return {r: float(np.average(pred_t[t_reg == ri], weights=t_pr[t_reg == ri])) for ri, r in enumerate(REGIONS)}

    mc = cl
    mp = mc & pf
    X_cl = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc])
    Xt_1 = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)))
    Xp = _s3_design(reg[mp], ct[mp], pr[mp], co[mp], None)
    Xtp = _s3_design(t_reg, t_ct, t_pr, t_co, None)

    variants = {}
    b_g = _fit_gamma_log_glm(X_cl, y[mc])
    variants["V_S3_gamma_post_gold"] = eval_pred(np.exp(Xt_1 @ b_g))

    # Extract fitted regional post-reform multipliers from b_g tail (last 6 coefficients)
    post_mults = {r: round(math.exp(float(b_g[-len(REGIONS) + ri])), 3) for ri, r in enumerate(REGIONS)}

    b_lo, sm_lo = _fit_log_ols_duan(X_cl, y[mc])
    variants["V_S3_logols_post"] = eval_pred(np.exp(Xt_1 @ b_lo) * sm_lo)

    b_pw = _fit_gamma_log_glm(X_cl, y[mc], weights=pr[mc] / np.mean(pr[mc]))
    variants["V_S3_prin_wt_gamma"] = eval_pred(np.exp(Xt_1 @ b_pw))

    b_hu, sm_hu = _fit_log_ols_duan(X_cl, y[mc], huber=True)
    variants["V_S3_huber_post"] = eval_pred(np.exp(Xt_1 @ b_hu) * sm_hu)

    b_pg = _fit_gamma_log_glm(Xp, y[mp])
    variants["V_S3_post_only_gamma"] = eval_pred(np.exp(Xtp @ b_pg))

    b_pl, sm_pl = _fit_log_ols_duan(Xp, y[mp])
    variants["V_S3_post_only_logols"] = eval_pred(np.exp(Xtp @ b_pl) * sm_pl)

    out_np = {}
    for ri, rname in enumerate(REGIONS):
        num, den = 0.0, 0.0
        for ci in (0, 1, 2):
            m_cell = mp & (reg == ri) & (ct == ci)
            mt_cell = (t_reg == ri) & (t_ct == ci)
            if m_cell.sum() >= 5:
                cell_rate = float(np.average(y[m_cell], weights=pr[m_cell]))
            else:
                m0_pre = mc & (~pf) & (reg == ri) & (ct == 0)
                m0_post = mp & (reg == ri) & (ct == 0)
                mc_pre = mc & (~pf) & (reg == ri) & (ct == ci)
                cell_rate = float(np.average(y[mc_pre], weights=pr[mc_pre])) * (float(np.mean(y[m0_post])) / max(1e-6, float(np.mean(y[m0_pre]))))
            w_cell = float(np.sum(t_pr[mt_cell]))
            num += cell_rate * w_cell
            den += w_cell
        out_np[rname] = num / den
    variants["V_S3_nonparam_cell_post"] = out_np

    ipcw_w = np.ones(mp.sum())
    avail_mp = 72.0 - fm[mp]
    ct_mp = ct[mp]
    for ci in (0, 1, 2):
        m_mat = (fy <= 2023) & (ct == ci) & cl
        durs = s3["close_m"][m_mat] - fm[m_mat]
        idx_c = np.where(ct_mp == ci)[0]
        p_cl = np.array([max(0.08, float(np.mean(durs <= av))) for av in avail_mp[idx_c]])
        ipcw_w[idx_c] = 1.0 / p_cl
    ipcw_w /= np.mean(ipcw_w)
    b_ipcw = _fit_gamma_log_glm(Xp, y[mp], weights=ipcw_w)
    variants["V_S3_ipcw_post_gamma"] = eval_pred(np.exp(Xtp @ b_ipcw))

    pf_q4 = np.array([d >= dt.date(2025, 10, 1) for d in fdates], dtype=bool)
    variants["V_S3_uniform_2025Q4"] = eval_pred(np.exp(Xt_1 @ _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_q4[mc]), y[mc])))

    pf_26 = np.array([d >= dt.date(2026, 1, 1) for d in fdates], dtype=bool)
    variants["V_S3_uniform_2026"] = eval_pred(np.exp(Xt_1 @ _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_26[mc]), y[mc])))

    pf_sep = np.array([d >= dt.date(2025, 9, 1) for d in fdates], dtype=bool)
    variants["V_S3_uniform_Sep25"] = eval_pred(np.exp(Xt_1 @ _fit_gamma_log_glm(_s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf_sep[mc]), y[mc])))

    X_nc = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc], include_coll=False)
    Xt_nc = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)), include_coll=False)
    variants["V_S3_nocoll_post"] = eval_pred(np.exp(Xt_nc @ _fit_gamma_log_glm(X_nc, y[mc])))

    X_cu = _s3_design(reg[mc], ct[mc], pr[mc], co[mc], pf[mc], cubic_invp=True)
    Xt_cu = _s3_design(t_reg, t_ct, t_pr, t_co, np.ones(len(t_reg)), cubic_invp=True)
    variants["V_S3_cubic_prin_post"] = eval_pred(np.exp(Xt_cu @ _fit_gamma_log_glm(X_cu, y[mc])))

    lo_q, hi_q = np.quantile(y[mc], [0.02, 0.98])
    m_trm = mc & (y >= lo_q) & (y <= hi_q)
    variants["V_S3_trimmed_post"] = eval_pred(np.exp(Xt_1 @ _fit_gamma_log_glm(_s3_design(reg[m_trm], ct[m_trm], pr[m_trm], co[m_trm], pf[m_trm]), y[m_trm])))

    golden = variants["V_S3_gamma_post_gold"]
    direct = {r: float(np.average(y[mc & (reg == ri)], weights=pr[mc & (reg == ri)])) for ri, r in enumerate(REGIONS)}
    X_rig = np.column_stack([_s3_design(reg[mc], ct[mc], pr[mc], co[mc], None), (fy[mc] - 2023.5) / 2.0])
    b_rig = _fit_gamma_log_glm(X_rig, y[mc])
    rigorous = eval_pred(np.exp(np.column_stack([Xtp, np.full(len(t_reg), (2026.0 - 2023.5) / 2.0)]) @ b_rig))

    ofs_s3 = {r: float(np.average(y[mc & (cy == 2026) & (reg == ri)], weights=pr[mc & (cy == 2026) & (reg == ri)])) for ri, r in enumerate(REGIONS)}
    cutoff_s3 = {r: float(np.average(y[mp & (reg == ri)], weights=pr[mp & (reg == ri)])) for ri, r in enumerate(REGIONS)}

    m_cont = mp & (ct == 2)
    over_s3 = {}
    for ri, rname in enumerate(REGIONS):
        m_c2 = m_cont & (reg == ri)
        over_s3[rname] = float(np.average(y[m_c2], weights=pr[m_c2])) if m_c2.sum() >= 5 else golden[rname] * 2.15

    # F3 falsification (train <= 2025 filings, test 2026 closed filings by region x case_type)
    m_tr = mc & (fy <= 2025)
    m_te = mc & (fy >= 2026)
    b_g_tr = _fit_gamma_log_glm(_s3_design(reg[m_tr], ct[m_tr], pr[m_tr], co[m_tr], pf[m_tr]), y[m_tr])
    b_rig_tr = _fit_gamma_log_glm(np.column_stack([_s3_design(reg[m_tr], ct[m_tr], pr[m_tr], co[m_tr], None), (fy[m_tr] - 2023.5) / 2.0]), y[m_tr])
    pred_g_te = np.exp(_s3_design(reg[m_te], ct[m_te], pr[m_te], co[m_te], np.ones(m_te.sum())) @ b_g_tr)
    pred_rig_te = np.exp(np.column_stack([_s3_design(reg[m_te], ct[m_te], pr[m_te], co[m_te], None), np.full(m_te.sum(), (2026.0 - 2023.5) / 2.0)]) @ b_rig_tr)

    f3_errs = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for ri, rname in enumerate(REGIONS):
        dir_r = float(np.average(y[m_tr & (reg == ri)], weights=pr[m_tr & (reg == ri)]))
        ofs_r = float(np.average(y[m_tr & (cy == 2025) & (reg == ri)], weights=pr[m_tr & (cy == 2025) & (reg == ri)]))
        cut_r = float(np.average(y[m_tr & pf & (reg == ri)], weights=pr[m_tr & pf & (reg == ri)]))
        m_c2_tr = m_tr & pf & (ct == 2) & (reg == ri)
        ovr_r = float(np.average(y[m_c2_tr], weights=pr[m_c2_tr])) if m_c2_tr.sum() >= 3 else golden[rname] * 2.15
        for ci in (0, 1):
            cell_te = (reg[m_te] == ri) & (ct[m_te] == ci)
            if cell_te.sum() < 10:
                continue
            obs_c = float(np.average(y[m_te][cell_te], weights=pr[m_te][cell_te]))
            g_c = float(np.average(pred_g_te[cell_te], weights=pr[m_te][cell_te]))
            rig_c = float(np.average(pred_rig_te[cell_te], weights=pr[m_te][cell_te]))
            type_rel = float(np.mean(y[m_tr & (reg == ri) & (ct == ci)]) / max(1e-6, dir_r))
            f3_errs["golden"].append(abs(g_c - obs_c))
            f3_errs["rigorous"].append(abs(rig_c - obs_c))
            f3_errs["direct"].append(abs(dir_r * type_rel - obs_c))
            f3_errs["ofs"].append(abs(ofs_r * type_rel - obs_c))
            f3_errs["cutoff"].append(abs(cut_r * type_rel - obs_c))
            f3_errs["over"].append(abs(ovr_r * type_rel - obs_c))

    f3_all3_errs = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for ri, rname in enumerate(REGIONS):
        dir_r = float(np.average(y[m_tr & (reg == ri)], weights=pr[m_tr & (reg == ri)]))
        ofs_r = float(np.average(y[m_tr & (cy == 2025) & (reg == ri)], weights=pr[m_tr & (cy == 2025) & (reg == ri)]))
        cut_r = float(np.average(y[m_tr & pf & (reg == ri)], weights=pr[m_tr & pf & (reg == ri)]))
        m_c2_tr = m_tr & pf & (ct == 2) & (reg == ri)
        ovr_r = float(np.average(y[m_c2_tr], weights=pr[m_c2_tr])) if m_c2_tr.sum() >= 3 else golden[rname] * 2.15
        for ci in (0, 1, 2):
            cell_te = (reg[m_te] == ri) & (ct[m_te] == ci)
            if cell_te.sum() < 1:
                continue
            obs_c = float(np.average(y[m_te][cell_te], weights=pr[m_te][cell_te]))
            g_c = float(np.average(pred_g_te[cell_te], weights=pr[m_te][cell_te]))
            rig_c = float(np.average(pred_rig_te[cell_te], weights=pr[m_te][cell_te]))
            f3_all3_errs["golden"].append(abs(g_c - obs_c))
            f3_all3_errs["rigorous"].append(abs(rig_c - obs_c))
            f3_all3_errs["direct"].append(abs(dir_r - obs_c))
            f3_all3_errs["ofs"].append(abs(ofs_r - obs_c))
            f3_all3_errs["cutoff"].append(abs(cut_r - obs_c))
            f3_all3_errs["over"].append(abs(ovr_r - obs_c))

    f3 = {k: float(np.mean(v)) for k, v in f3_errs.items()}
    f3_all3 = {k: float(np.mean(v)) for k, v in f3_all3_errs.items()}
    nat_by_fy = {int(yr_k): round(float(np.average(y[mc & (fy == yr_k)], weights=pr[mc & (fy == yr_k)])), 2) for yr_k in range(2021, 2027)}
    nant_by_fy = {int(yr_k): round(float(np.average(y[mc & (reg == REG_IDX["NANT-PDL"]) & (fy == yr_k)], weights=pr[mc & (reg == REG_IDX["NANT-PDL"]) & (fy == yr_k)])), 2) for yr_k in range(2021, 2027)}
    toul_by_fy = {int(yr_k): round(float(np.average(y[mc & (reg == REG_IDX["TOUL-OCC"]) & (fy == yr_k)], weights=pr[mc & (reg == REG_IDX["TOUL-OCC"]) & (fy == yr_k)])), 2) for yr_k in range(2021, 2027)}

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs_s3, "cutoff": cutoff_s3, "over": over_s3, "f3": f3, "f3_all3": f3_all3,
        "fitted": {"post_multipliers": post_mults, "nat_by_fy": nat_by_fy, "nant_by_fy": nant_by_fy, "toul_by_fy": toul_by_fy},
    }


def _compute_bands(g_map, variants_dict):
    out = {}
    v_maps = list(variants_dict.values())
    for r in REGIONS:
        g = g_map[r]
        vs = [m[r] for m in v_maps]
        lo, hi = min(vs + [g]), max(vs + [g])
        w = hi - lo
        blo = min(lo - 0.25 * w, g - 0.03 * abs(g))
        bhi = max(hi + 0.25 * w, g + 0.03 * abs(g))
        # H29 outward rounding (floor lower bound, ceil upper bound at 2 decimals)
        out[r] = [math.floor(blo * 100.0) / 100.0, math.ceil(bhi * 100.0) / 100.0]
    return out


def solve_all(target_dir=None, dedup=True):
    target_dir = target_dir or os.path.join(TASK_DIR, "target")
    data = load_pack(target_dir, dedup=dedup)
    sched = data["schedule"]
    r1 = solve_step1(data["s1_data"])
    r2 = solve_step2(data["s2_data"])
    r3 = solve_step3(data["s3_data"])

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    h1, h2, h3 = r1["rigorous"], r2["rigorous"], r3["rigorous"]

    gold_surplus = _combine(sched, g1, g2, g3)
    ranked = sorted(REGIONS, key=lambda r: -gold_surplus[r])
    qual_set = _qualifying_set(gold_surplus)

    # Full 14 x 14 x 14 = 2,744 blind Cartesian battery
    v1_k = list(r1["variants"].keys())
    v2_k = list(r2["variants"].keys())
    v3_k = list(r3["variants"].keys())
    cart_n = len(v1_k) * len(v2_k) * len(v3_k)
    cart_flips = 0
    cart_min_clr = float("inf")
    for k1 in v1_k:
        for k2 in v2_k:
            for k3 in v3_k:
                cm = _combine(sched, r1["variants"][k1], r2["variants"][k2], r3["variants"][k3])
                if _qualifying_set(cm) != qual_set:
                    cart_flips += 1
                clr = min(abs(cm[r] - HURDLE_EUR_M) for r in REGIONS)
                if clr < cart_min_clr:
                    cart_min_clr = clr

    lattice = {
        "S1": _combine(sched, h1, g2, g3),
        "S2": _combine(sched, g1, h2, g3),
        "S3": _combine(sched, g1, g2, h3),
        "S1+S2": _combine(sched, h1, h2, g3),
        "S1+S3": _combine(sched, h1, g2, h3),
        "S2+S3": _combine(sched, g1, h2, h3),
        "S1+S2+S3": _combine(sched, h1, h2, h3),
    }

    def _route_obj(s1m, s2m, s3m):
        sur = _combine(sched, s1m, s2m, s3m)
        qs = _qualifying_set(sur)
        return {"qualifying": qs, "count": len(qs), "s1": s1m, "s2": s2m, "s3": s3m, "surplus": sur}

    hedge_s1 = {r: 0.70 * r1["direct"][r] + 0.30 * g1[r] for r in REGIONS}
    hedge_s2 = {r: 0.70 * r2["direct"][r] + 0.30 * g2[r] for r in REGIONS}
    hedge_s3 = {r: 0.70 * r3["direct"][r] + 0.30 * g3[r] for r in REGIONS}

    routes = {
        "direct": _route_obj(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _route_obj(h1, h2, h3),
        "cutoff": _route_obj(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff_s1_only": _route_obj(r1["cutoff"], g2, g3),
        "cutoff_s2_only": _route_obj(g1, r2["cutoff"], g3),
        "cutoff_s3_only": _route_obj(g1, g2, r3["cutoff"]),
        "generous": _route_obj(r1["over"], r2["over"], r3["over"]),
        "hedge": _route_obj(hedge_s1, hedge_s2, hedge_s3),
        "ofs_S1": _route_obj(r1["ofs"], g2, g3),
        "ofs_S2": _route_obj(g1, r2["ofs"], g3),
        "ofs_S3": _route_obj(g1, g2, r3["ofs"]),
        "over_S1": _route_obj(r1["over"], g2, g3),
        "over_S2": _route_obj(g1, r2["over"], g3),
        "over_S3": _route_obj(g1, g2, r3["over"]),
    }

    # 6 single-stream +/-10% sensitivity perturbations
    perturbations = {}
    for nm, s1p, s2p, s3p in [
        ("S1_lift_plus_10pct", {r: g1[r] * 1.10 for r in REGIONS}, g2, g3),
        ("S1_lift_minus_10pct", {r: g1[r] * 0.90 for r in REGIONS}, g2, g3),
        ("S2_spread_plus_10pct", g1, {r: sched[r]["dca_bench_pct"] + (g2[r] - sched[r]["dca_bench_pct"]) * 1.10 for r in REGIONS}, g3),
        ("S2_spread_minus_10pct", g1, {r: sched[r]["dca_bench_pct"] + (g2[r] - sched[r]["dca_bench_pct"]) * 0.90 for r in REGIONS}, g3),
        ("S3_cost_plus_10pct", g1, g2, {r: g3[r] * 1.10 for r in REGIONS}),
        ("S3_cost_minus_10pct", g1, g2, {r: g3[r] * 0.90 for r in REGIONS}),
    ]:
        psur = _combine(sched, s1p, s2p, s3p)
        pqual = _qualifying_set(psur)
        perturbations[nm] = {
            "qualifying": pqual,
            "count": len(pqual),
            "flipped": pqual != qual_set,
            "min_clearance_m": min(abs(psur[r] - HURDLE_EUR_M) for r in REGIONS),
        }

    f1, f2, f3, f3_all3 = r1["f1"], r2["f2"], r3["f3"], r3["f3_all3"]
    comp = {k: float((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0) for k in f1}
    comp_all3 = {k: float((f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3_all3[k] / f3_all3["golden"]) / 3.0) for k in f1}

    return {
        "data": data,
        "r1": r1,
        "r2": r2,
        "r3": r3,
        "s1_gold": g1,
        "s2_gold": g2,
        "s3_gold": g3,
        "s1_bands": _compute_bands(g1, r1["variants"]),
        "s2_bands": _compute_bands(g2, r2["variants"]),
        "s3_bands": _compute_bands(g3, r3["variants"]),
        "gold_surplus": gold_surplus,
        "ranked": ranked,
        "qualifying": qual_set,
        "cart_n": cart_n,
        "cart_flips": cart_flips,
        "cart_min_clearance": cart_min_clr,
        "lattice": lattice,
        "routes": routes,
        "perturbations": perturbations,
        "falsification": {"f1": f1, "f2": f2, "f3": f3, "f3_all3": f3_all3, "composite": comp, "composite_all3": comp_all3},
        "fitted_params": {"s1": r1["fitted"], "s1_sev": r1["sev"], "s2": r2["fitted"], "s3": r3["fitted"]},
    }


if __name__ == "__main__":
    res = solve_all()
    print(f"Blind qualifying set ({len(res['qualifying'])}): {res['qualifying']}")
    for r in res["ranked"]:
        print(
            f"  {r:10s}  S1={res['s1_gold'][r]:6.2f} pp  S2={res['s2_gold'][r]:6.2f}%  "
            f"S3={res['s3_gold'][r]:6.2f}%  Surplus=EUR {res['gold_surplus'][r]:+6.3f}M"
        )
    print(f"Cartesian: {res['cart_flips']}/{res['cart_n']} flips, worst-case clearance=EUR {res['cart_min_clearance']:.3f}M")
    print("Falsification composite:", {k: round(v, 2) for k, v in res["falsification"]["composite"].items()})
