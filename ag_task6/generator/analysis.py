#!/usr/bin/env python3
"""100% blind analytical solver for ag_task6 v2 (Trondelag Regional Enterprise Board 2027 Renewal Review).

Reads ONLY the shipped input files under target/ (zero imports from core.py or pack.py).
Implements all three independent steps:
  Step 1: Stratified-odds SME modernization grant tier CATE post-stratification (14 variants + F1)
  Step 2: Ashenfelter-dip local RD / pre-dip dynamic ANCOVA stabilization credit model (23 variants + F2)
  Step 3: Unit-trend catchment DiD netting local-share competitor cannibalization (14 variants + F3)
Plus 4,508 Cartesian combinations, frontier wrong routes, 8-node lattice, and +/-10% perturbations.
"""
import csv
import datetime as dt
import itertools
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy import optimize

CLUSTERS = ["TROND-MAR", "ORDA-MET", "STEI-AGR", "VERD-FAB", "STJO-LOG", "NAMS-FOR"]
S1_TIERS = ["MICRO_LOCAL", "MID_DOMESTIC", "LARGE_EXPORTER"]
S2_CUTOFF = -0.07


def parse_date(s):
    s = str(s).strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def classify_tier(val, line_trans=28.0, line_renew=44.0):
    if val >= line_renew:
        return "FULL_RENEWAL"
    if val >= line_trans:
        return "TRANSITION"
    return "SUNSET"


def call_dict(net_map, line_trans=28.0, line_renew=44.0):
    return {c: classify_tier(net_map[c], line_trans, line_renew) for c in CLUSTERS}


def combine_net(m1, m2, m3):
    return {c: float(m1[c] + m2[c] + m3[c]) for c in CLUSTERS}


def load_data(target_dir, dedup=True):
    controls = {}

    xwalk = {}
    with open(os.path.join(target_dir, "cluster_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_cluster_code"].strip()] = r["canonical_cluster_code"].strip()
    canon = lambda c: xwalk.get(c.strip(), c.strip())

    # 1. Renewal proposals (filter PROPOSED_2027)
    wb_p = openpyxl.load_workbook(os.path.join(target_dir, "cluster_renewal_proposals_2027.xlsx"), data_only=True)
    ws_p = wb_p["Cluster_Renewal_Proposals"]
    hp = [c.value for c in ws_p[1]]
    plan = {}
    drafts_p = 0
    for row in ws_p.iter_rows(min_row=2, values_only=True):
        if not row[0]: continue
        rec = dict(zip(hp, row))
        if rec["status"] != "PROPOSED_2027":
            drafts_p += 1
            continue
        c = canon(rec["cluster_code"])
        plan[c] = {
            "proposal_id": rec["proposal_id"],
            "cluster_code": c,
            "cluster_name": rec["cluster_name"],
            "line_renew": float(rec["full_renewal_threshold_nok_m"]),
            "line_trans": float(rec["transition_threshold_nok_m"]),
            "s1_firms_2027": int(rec["planned_2027_grant_firms"]),
            "s2_firms_2027": int(rec["planned_2027_stab_firms"]),
            "s3_estab_2027": int(rec["planned_2027_voucher_estabs"]),
            "s3_local_share": float(rec["cluster_local_market_share"]),
        }
    controls["active_clusters"] = len(plan)
    controls["drafts_dropped_proposals"] = drafts_p
    p0 = plan[CLUSTERS[0]]
    policy = {"line_renew": p0["line_renew"], "line_trans": p0["line_trans"]}

    # 2. Step 1: 2027 firm-size register + 2023-2026 grant panel
    wb_f1 = openpyxl.load_workbook(os.path.join(target_dir, "cluster_firm_register_2027.xlsx"), data_only=True)
    ws_f1 = wb_f1["Eligible_Grant_Mix_2027"]
    hf1 = [c.value for c in ws_f1[1]]
    s1_mix27 = {}
    drafts_f1 = 0
    for row in ws_f1.iter_rows(min_row=2, values_only=True):
        if not row[0]: continue
        rec = dict(zip(hf1, row))
        if rec["status"] != "PROPOSED_2027":
            drafts_f1 += 1
            continue
        c = canon(rec["cluster_code"])
        s1_mix27[c] = [int(rec["micro_local_firms_2027"]), int(rec["mid_domestic_firms_2027"]), int(rec["large_exporter_firms_2027"])]
    controls["drafts_dropped_firm_mix"] = drafts_f1

    seen1, s1_raw, s1_dup, s1_sl, s1_leg = set(), 0, 0, 0, 0
    yr1, cl1, tr1, ag1, em1, d1_a, y1_a = [], [], [], [], [], [], []
    with open(os.path.join(target_dir, "sme_modernization_grant_panel_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s1_raw += 1
            oid = r["grant_obs_id"].strip()
            if dedup and oid in seen1:
                s1_dup += 1; continue
            seen1.add(oid)
            if "/" in r["filing_date"]: s1_sl += 1
            _ = parse_date(r["filing_date"])
            if r["cluster_code"].strip() in xwalk: s1_leg += 1
            yr1.append(int(r["fiscal_year"]))
            cl1.append(CLUSTERS.index(canon(r["cluster_code"])))
            tr1.append(S1_TIERS.index(r["firm_size_tier"].strip()))
            ag1.append(float(r["firm_age_years"]))
            em1.append(float(r["employees_fte"]))
            d1_a.append(1.0 if r["grant_award_status"].strip() == "AWARDED" else 0.0)
            y1_a.append(float(r["annual_value_added_knok"]))

    s1_data = {
        "year": np.array(yr1), "cluster": np.array(cl1), "tier": np.array(tr1),
        "age": np.array(ag1), "emp": np.array(em1), "D": np.array(d1_a), "y": np.array(y1_a),
        "mix_2027": s1_mix27,
    }
    controls.update({
        "s1_raw_rows": s1_raw, "s1_clean_rows": len(y1_a), "s1_dups_dropped": s1_dup,
        "s1_slash_dates": s1_sl, "s1_legacy_mapped": s1_leg,
    })

    # 3. Step 2: 2027 eligibility schedule + 2024-2026 quarterly stabilization panel
    wb_s2 = openpyxl.load_workbook(os.path.join(target_dir, "stabilization_eligibility_2027.xlsx"), data_only=True)
    ws_s2 = wb_s2["Eligible_Firms_2027"]
    hs2 = [c.value for c in ws_s2[1]]
    s2_sched = defaultdict(list)
    for row in ws_s2.iter_rows(min_row=2, values_only=True):
        if not row[0]: continue
        rec = dict(zip(hs2, row))
        s2_sched[canon(rec["cluster_code"])].append(float(rec["capital_intensity_index"]))
    s2_sched = {c: np.array(s2_sched[c]) for c in CLUSTERS}

    seen2, s2_raw, s2_dup, s2_sl, s2_leg = set(), 0, 0, 0, 0
    firms2 = {}
    with open(os.path.join(target_dir, "stabilization_credit_quarterly_panel_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_raw += 1
            oid = r["panel_obs_id"].strip()
            if dedup and oid in seen2:
                s2_dup += 1; continue
            seen2.add(oid)
            if "/" in r["quarter_end_date"]: s2_sl += 1
            _ = parse_date(r["quarter_end_date"])
            if r["cluster_code"].strip() in xwalk: s2_leg += 1
            org = r["org_number"].strip()
            qi = int(r["quarter_index"])
            if org not in firms2:
                firms2[org] = {
                    "cap": float(r["capital_intensity_index"]),
                    "score": float(r["baseline_dip_score"]),
                    "D": 0.0,
                    "y": defaultdict(list),
                }
            if r["credit_program_status"].strip() == "ENROLLED":
                firms2[org]["D"] = 1.0
            firms2[org]["y"][qi].append(float(r["quarterly_value_added_knok"]))

    org_keys = sorted(firms2.keys())
    n_f2 = len(org_keys)
    y_mat = np.zeros((n_f2, 10))
    cap_a = np.zeros(n_f2)
    sc_a = np.zeros(n_f2)
    D_a = np.zeros(n_f2)
    for i, ok in enumerate(org_keys):
        fd = firms2[ok]
        cap_a[i], sc_a[i], D_a[i] = fd["cap"], fd["score"], fd["D"]
        for t in range(10):
            y_mat[i, t] = float(np.mean(fd["y"][t]))
    s2_data = {"y": y_mat, "cap": cap_a, "score": sc_a, "D": D_a, "sched_2027": s2_sched}
    controls.update({
        "s2_firms": n_f2, "s2_raw_rows": s2_raw, "s2_clean_rows": s2_raw - s2_dup,
        "s2_dups_dropped": s2_dup, "s2_slash_dates": s2_sl, "s2_legacy_mapped": s2_leg,
    })

    # 4. Step 3: catchment register + rollout log + 48-month establishment sales
    estabs, e2i = [], {}
    with open(os.path.join(target_dir, "catchment_market_structure_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            idx = len(estabs); code = r["establishment_id"].strip(); e2i[code] = idx
            cc = canon(r["cluster_code"])
            estabs.append({
                "eid": idx, "code": code, "cluster": CLUSTERS.index(cc) if cc in CLUSTERS else -1,
                "role": r["catchment_role"].strip(), "paired_code": r["paired_establishment_id"].strip(),
                "paired": -1, "local_share": float(r["local_market_share"]), "act_m": 999,
            })
    for e in estabs:
        if e["paired_code"]:
            e["paired"] = e2i[e["paired_code"]]

    roll_cnt = 0
    with open(os.path.join(target_dir, "voucher_rollout_schedule_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ei = e2i[r["establishment_id"].strip()]
            am = int(r["activation_month_index"])
            estabs[ei]["act_m"] = am
            if estabs[ei]["paired"] >= 0:
                estabs[estabs[ei]["paired"]]["act_m"] = am
            roll_cnt += 1
    controls["s3_rollout_estabs"] = roll_cnt

    seen3, s3_raw, s3_dup, s3_sl, s3_leg = set(), 0, 0, 0, 0
    e_a, m_a, y3_yr, s3_v = [], [], [], []
    with open(os.path.join(target_dir, "export_voucher_establishment_sales_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s3_raw += 1
            oid = r["sales_obs_id"].strip()
            if dedup and oid in seen3:
                s3_dup += 1; continue
            seen3.add(oid)
            if "/" in r["month_end_date"]: s3_sl += 1
            _ = parse_date(r["month_end_date"])
            if r["cluster_code"].strip() in xwalk: s3_leg += 1
            e_a.append(e2i[r["establishment_id"].strip()])
            m_a.append(int(r["month_index"]))
            y3_yr.append(int(r["calendar_year"]))
            s3_v.append(float(r["monthly_vat_value_added_knok"]))

    obs_e = np.array(e_a, dtype=np.int64)
    obs_m = np.array(m_a, dtype=np.int64)
    obs_yr = np.array(y3_yr, dtype=np.int64)
    obs_s = np.array(s3_v, dtype=np.float64)
    obs_role = np.array([estabs[i]["role"] for i in obs_e])
    obs_cl = np.array([estabs[i]["cluster"] for i in obs_e])
    obs_loc = np.array([estabs[i]["local_share"] for i in obs_e])
    obs_tr = (obs_m >= np.array([estabs[i]["act_m"] for i in obs_e])).astype(np.float64)

    s3_data = {
        "estabs": estabs, "eid": obs_e, "month": obs_m, "year": obs_yr,
        "role": obs_role, "cluster": obs_cl, "local_share": obs_loc,
        "treated": obs_tr, "sales": obs_s, "plan": plan,
    }
    controls.update({
        "s3_estabs": len(estabs), "s3_raw_rows": s3_raw, "s3_clean_rows": len(obs_s),
        "s3_dups_dropped": s3_dup, "s3_slash_dates": s3_sl, "s3_legacy_mapped": s3_leg,
    })

    return {"plan": plan, "policy": policy, "controls": controls, "s1": s1_data, "s2": s2_data, "s3": s3_data}


# =============================================================================
# STEP 1 SOLVER
# =============================================================================

def _s1_project(d, taus, scale_mult=1.0):
    out = {}
    for c in CLUSTERS:
        cnts = d["mix_2027"][c]
        out[c] = float(scale_mult * sum(cnts[g] * taus[g] for g in range(3)) / 1000.0)
    return out


def _s1_est_cate(d, mask, method="lin_ols"):
    y, D, tier, age, emp, yr = d["y"][mask], d["D"][mask], d["tier"][mask], d["age"][mask], d["emp"][mask], d["year"][mask]
    taus = {}
    for g in range(3):
        mg = tier == g
        dg, yg = D[mg], y[mg]
        if method == "neyman":
            taus[g] = float(np.mean(yg[dg > 0.5]) - np.mean(yg[dg < 0.5]))
        elif method == "lin_ols":
            ag, em = age[mg] - np.mean(age[mg]), emp[mg] - np.mean(emp[mg])
            X = np.column_stack([np.ones(len(yg)), dg, ag, em, dg * ag, dg * em]
                                + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            taus[g] = float(np.linalg.lstsq(X, yg, rcond=None)[0][1])
        elif method == "ols_cov":
            X = np.column_stack([np.ones(len(yg)), dg, age[mg], emp[mg]]
                                + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            taus[g] = float(np.linalg.lstsq(X, yg, rcond=None)[0][1])
        elif method == "hajek_ipw":
            ph = float(np.mean(dg))
            w1, w0 = dg / ph, (1.0 - dg) / (1.0 - ph)
            taus[g] = float(np.sum(w1 * yg) / np.sum(w1) - np.sum(w0 * yg) / np.sum(w0))
        elif method == "aipw":
            Xg = np.column_stack([np.ones(len(yg)), age[mg], emp[mg]]
                                 + [(yr[mg] == yv).astype(float) for yv in range(2024, 2027)])
            ph = float(np.mean(dg))
            m1 = Xg @ np.linalg.lstsq(Xg[dg > 0.5], yg[dg > 0.5], rcond=None)[0]
            m0 = Xg @ np.linalg.lstsq(Xg[dg < 0.5], yg[dg < 0.5], rcond=None)[0]
            taus[g] = float(np.mean((m1 - m0) + dg * (yg - m1) / ph - (1.0 - dg) * (yg - m0) / (1.0 - ph)))
        elif method == "huber":
            Xg = np.column_stack([np.ones(len(yg)), dg, age[mg], emp[mg]])
            b0 = np.linalg.lstsq(Xg, yg, rcond=None)[0]
            taus[g] = float(optimize.least_squares(lambda b: yg - Xg @ b, b0, loss="huber", f_scale=100.0).x[1])
        elif method == "emp_weighted":
            sw = np.sqrt(emp[mg])
            Xg = np.column_stack([np.ones(len(yg)), dg, age[mg], emp[mg]])
            taus[g] = float(np.linalg.lstsq(Xg * sw[:, None], yg * sw, rcond=None)[0][1])
        elif method == "ridge":
            Xg = np.column_stack([np.ones(len(yg)), dg, age[mg], emp[mg]])
            taus[g] = float(np.linalg.solve(Xg.T @ Xg + np.diag([0.0, 1.0, 1.0, 1.0]), Xg.T @ yg)[1])
        elif method == "trim1":
            y1, y0 = yg[dg > 0.5], yg[dg < 0.5]
            q1, q0 = np.quantile(y1, [0.01, 0.99]), np.quantile(y0, [0.01, 0.99])
            taus[g] = float(np.mean(np.clip(y1, q1[0], q1[1])) - np.mean(np.clip(y0, q0[0], q0[1])))
        elif method == "log_prop_ipw":
            Xg = np.column_stack([np.ones(len(yg)), age[mg] / 10.0, emp[mg] / 100.0])
            def nll(b):
                p = np.clip(1.0 / (1.0 + np.exp(-np.clip(Xg @ b, -10, 10))), 1e-6, 1 - 1e-6)
                return -float(np.sum(dg * np.log(p) + (1 - dg) * np.log(1 - p)))
            bp = optimize.minimize(nll, np.zeros(3), method="BFGS").x
            ph = np.clip(1.0 / (1.0 + np.exp(-np.clip(Xg @ bp, -10, 10))), 0.05, 0.95)
            w1, w0 = dg / ph, (1 - dg) / (1 - ph)
            taus[g] = float(np.sum(w1 * yg) / np.sum(w1) - np.sum(w0 * yg) / np.sum(w0))
    if method == "eb_shrink":
        raw_t, raw_se2 = {}, {}
        for g in range(3):
            mg = tier == g
            y1, y0 = y[mg & (D > 0.5)], y[mg & (D < 0.5)]
            raw_t[g] = float(np.mean(y1) - np.mean(y0))
            raw_se2[g] = float(np.var(y1) / len(y1) + np.var(y0) / len(y0))
        mu_bar = float(np.mean(list(raw_t.values())))
        var_b = max(1e-3, float(np.var(list(raw_t.values()), ddof=1) - np.mean(list(raw_se2.values()))))
        for g in range(3):
            taus[g] = mu_bar + (var_b / (var_b + raw_se2[g])) * (raw_t[g] - mu_bar)
    return taus


def solve_step1(d):
    m_all = np.ones(len(d["year"]), dtype=bool)
    m2426, m2526, m26 = d["year"] >= 2024, d["year"] >= 2025, d["year"] == 2026
    t_g = _s1_est_cate(d, m_all, "lin_ols")
    golden = _s1_project(d, t_g)
    obs_p = [float(np.mean(d["D"][d["tier"] == g])) for g in range(3)]

    variants = {
        "V_S1_lin_ols": golden,
        "V_S1_neyman": _s1_project(d, _s1_est_cate(d, m_all, "neyman")),
        "V_S1_ols_cov": _s1_project(d, _s1_est_cate(d, m_all, "ols_cov")),
        "V_S1_hajek_ipw": _s1_project(d, _s1_est_cate(d, m_all, "hajek_ipw")),
        "V_S1_aipw": _s1_project(d, _s1_est_cate(d, m_all, "aipw")),
        "V_S1_huber": _s1_project(d, _s1_est_cate(d, m_all, "huber")),
        "V_S1_emp_w": _s1_project(d, _s1_est_cate(d, m_all, "emp_weighted")),
        "V_S1_ridge": _s1_project(d, _s1_est_cate(d, m_all, "ridge")),
        "V_S1_eb_shrink": _s1_project(d, _s1_est_cate(d, m_all, "eb_shrink")),
        "V_S1_trim1": _s1_project(d, _s1_est_cate(d, m_all, "trim1")),
        "V_S1_log_ipw": _s1_project(d, _s1_est_cate(d, m_all, "log_prop_ipw")),
        "V_S1_2426": _s1_project(d, _s1_est_cate(d, m2426, "lin_ols")),
        "V_S1_2526": _s1_project(d, _s1_est_cate(d, m2526, "lin_ols")),
        "V_S1_2026": _s1_project(d, _s1_est_cate(d, m26, "lin_ols")),
    }

    tau_dir = float(np.mean(d["y"][d["D"] > 0.5]) - np.mean(d["y"][d["D"] < 0.5]))
    direct = _s1_project(d, {0: tau_dir, 1: tau_dir, 2: tau_dir})
    X_fe = np.column_stack([
        np.ones(len(d["y"])), d["D"], d["age"], d["emp"],
        (d["tier"] == 1).astype(float), (d["tier"] == 2).astype(float),
        (d["year"] == 2024).astype(float), (d["year"] == 2025).astype(float), (d["year"] == 2026).astype(float),
    ])
    tau_fe = float(np.linalg.lstsq(X_fe, d["y"], rcond=None)[0][1])
    rigorous = _s1_project(d, {0: tau_fe, 1: tau_fe, 2: tau_fe})
    ph_all = np.array(obs_p)[d["tier"]]
    w1, w0 = d["D"] / ph_all, (1.0 - d["D"]) / (1.0 - ph_all)
    tau_ipw = float(np.sum(w1 * d["y"]) / np.sum(w1) - np.sum(w0 * d["y"]) / np.sum(w0))
    ofs = _s1_project(d, {0: tau_ipw, 1: tau_ipw, 2: tau_ipw})
    tau_over = 0.5 * (t_g[1] + t_g[2])
    over = _s1_project(d, {0: tau_over, 1: tau_over, 2: tau_over})

    tr, te = d["year"] < 2026, d["year"] == 2026
    obs_te = {g: float(np.mean(d["y"][te & (d["tier"] == g) & (d["D"] > 0.5)]) - np.mean(d["y"][te & (d["tier"] == g) & (d["D"] < 0.5)])) for g in range(3)}
    tg_tr = _s1_est_cate(d, tr, "lin_ols")
    tdir_tr = float(np.mean(d["y"][tr & (d["D"] > 0.5)]) - np.mean(d["y"][tr & (d["D"] < 0.5)]))
    tfe_tr = float(np.linalg.lstsq(X_fe[tr], d["y"][tr], rcond=None)[0][1])
    p_tr = np.array([float(np.mean(d["D"][tr & (d["tier"] == g)])) for g in range(3)])
    ph_tr = p_tr[d["tier"][tr]]
    w1t, w0t = d["D"][tr] / ph_tr, (1.0 - d["D"][tr]) / (1.0 - ph_tr)
    tipw_tr = float(np.sum(w1t * d["y"][tr]) / np.sum(w1t) - np.sum(w0t * d["y"][tr]) / np.sum(w0t))
    tover_tr = 0.5 * (tg_tr[1] + tg_tr[2])
    f1 = {
        "golden": float(np.mean([abs(tg_tr[g] - obs_te[g]) for g in range(3)])),
        "direct": float(np.mean([abs(tdir_tr - obs_te[g]) for g in range(3)])),
        "rigorous": float(np.mean([abs(tfe_tr - obs_te[g]) for g in range(3)])),
        "ofs": float(np.mean([abs(tipw_tr - obs_te[g]) for g in range(3)])),
        "cutoff": float(np.mean([abs(tfe_tr - obs_te[g]) for g in range(3)])),
        "over": float(np.mean([abs(tover_tr - obs_te[g]) for g in range(3)])),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f1": f1,
        "params": {
            "tau_micro_knok": t_g[0], "tau_mid_knok": t_g[1], "tau_large_knok": t_g[2],
            "obs_odds_micro_pct": 100.0 * obs_p[0], "obs_odds_mid_pct": 100.0 * obs_p[1], "obs_odds_large_pct": 100.0 * obs_p[2],
            "tau_fe_angrist_knok": tau_fe, "tau_ipw_pool_knok": tau_ipw, "tau_raw_diff_knok": tau_dir,
            "tau_over_knok": tau_over,
        },
        "proj_fn": lambda sm=1.0: _s1_project(d, t_g, sm),
    }


# =============================================================================
# STEP 2 SOLVER
# =============================================================================

def _s2_project(d, b0_q, b1_q, scale_mult=1.0):
    out = {}
    for c in CLUSTERS:
        cap_c = d["sched_2027"][c]
        out[c] = float(scale_mult * np.sum(4.0 * (b0_q + b1_q * cap_c)) / 1000.0)
    return out


def _s2_fit_rd(d, post_cols, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=True, pooled_cap=False, diff_pre01=False):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    y_pre01 = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34 = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    y_dep = (y_post - y_pre01) if diff_pre01 else y_post
    x, D, cap = d["score"] - S2_CUTOFF, d["D"], d["cap"]
    m = np.abs(x) <= bw
    xm, Dm, cm, ym = x[m], D[m], cap[m], y_dep[m]
    if kernel == "tri": w = np.maximum(1e-4, 1.0 - np.abs(xm) / bw)
    elif kernel == "epan": w = np.maximum(1e-4, 0.75 * (1.0 - (xm / bw) ** 2))
    else: w = np.ones_like(xm)
    sw = np.sqrt(w)
    cols = [np.ones(len(ym)), Dm]
    cols.extend([cm, Dm * cm] if not pooled_cap else [cm])
    for p in range(1, deg + 1):
        cols.extend([xm ** p, Dm * (xm ** p)])
        if not pooled_cap: cols.extend([cm * (xm ** p), Dm * cm * (xm ** p)])
    if use_pre_ctrl and not diff_pre01: cols.extend([y_pre01[m], d["y"][m, 2], y_pre34[m]])
    X = np.column_stack(cols)
    b = np.linalg.lstsq(X * sw[:, None], ym * sw, rcond=None)[0]
    return float(b[1]), (0.0 if pooled_cap else float(b[3]))


def _s2_fit_binned_rd(d, post_cols, n_bins=3, bw=0.14, use_pre_ctrl=False):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    y_pre01 = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34 = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    x, D, cap = d["score"] - S2_CUTOFF, d["D"], d["cap"]
    edges = np.quantile(cap, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    bin_taus = []
    for k in range(n_bins):
        mk = (np.abs(x) <= bw) & (cap >= edges[k]) & (cap < edges[k + 1])
        xm, Dm, ym = x[mk], D[mk], y_post[mk]
        sw = np.sqrt(np.maximum(1e-4, 1.0 - np.abs(xm) / bw))
        cols = [np.ones(len(ym)), Dm, xm, Dm * xm]
        if use_pre_ctrl:
            cols.extend([y_pre01[mk], d["y"][mk, 2], y_pre34[mk]])
        X = np.column_stack(cols)
        b = np.linalg.lstsq(X * sw[:, None], ym * sw, rcond=None)[0]
        bin_taus.append(float(b[1]))
    out = {}
    for c in CLUSTERS:
        cap_c = d["sched_2027"][c]
        idx = np.clip(np.searchsorted(edges[1:-1], cap_c, side="right"), 0, n_bins - 1)
        out[c] = float(np.sum(4.0 * np.array([bin_taus[i] for i in idx])) / 1000.0)
    return out


def _s2_fit_ancova(d, post_cols, poly_s=2, huber=False, weighted=False):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    D, cap, sc = d["D"], d["cap"], d["score"] - S2_CUTOFF
    cols = [np.ones(len(y_post)), D, cap, D * cap, d["y"][:, 0], d["y"][:, 1], d["y"][:, 2], d["y"][:, 3], d["y"][:, 4]]
    for p in range(1, poly_s + 1): cols.extend([sc ** p, D * (sc ** p)])
    X = np.column_stack(cols)
    sw = np.sqrt((1.0 + cap) if weighted else np.ones(len(y_post)))
    b0 = np.linalg.lstsq(X * sw[:, None], y_post * sw, rcond=None)[0]
    b = optimize.least_squares(lambda p: (y_post - X @ p) * sw, b0, loss="huber", f_scale=30.0).x if huber else b0
    return float(b[1]), float(b[3])


def _s2_fit_dyn_cf(d, post_cols):
    y_post = np.mean(d["y"][:, post_cols], axis=1)
    D, cap = d["D"], d["cap"]
    u = D < 0.5
    X_all = np.column_stack([np.ones(len(y_post)), cap, d["y"][:, 0], d["y"][:, 1], d["y"][:, 2], d["y"][:, 3], d["y"][:, 4]])
    bu = np.linalg.lstsq(X_all[u], y_post[u], rcond=None)[0]
    diff = y_post[D > 0.5] - (X_all @ bu)[D > 0.5]
    bt = np.linalg.lstsq(np.column_stack([np.ones(len(diff)), cap[D > 0.5]]), diff, rcond=None)[0]
    return float(bt[0]), float(bt[1])


def solve_step2(d):
    post_all, post_25, post_26 = list(range(5, 10)), [5, 6, 7], [7, 8, 9]
    b0_g, b1_g = _s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=True)
    golden = _s2_project(d, b0_g, b1_g)

    variants = {
        "V_S2_rd_tri_14": golden,
        "V_S2_rd_tri_10": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.10, deg=1, kernel="tri")),
        "V_S2_rd_tri_18": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.18, deg=1, kernel="tri")),
        "V_S2_rd_tri_24": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.24, deg=1, kernel="tri")),
        "V_S2_rd_unif_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="unif")),
        "V_S2_rd_epan_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="epan")),
        "V_S2_rd_quad_22": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.22, deg=2, kernel="tri")),
        "V_S2_unadj_rd_10": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.10, deg=1, kernel="tri", use_pre_ctrl=False)),
        "V_S2_unadj_rd_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=False)),
        "V_S2_unadj_rd_20": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.20, deg=1, kernel="tri", use_pre_ctrl=False)),
        "V_S2_unadj_quad_22": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.22, deg=2, kernel="tri", use_pre_ctrl=False)),
        "V_S2_bin3_unadj": _s2_fit_binned_rd(d, post_all, n_bins=3, bw=0.14, use_pre_ctrl=False),
        "V_S2_bin3_cov": _s2_fit_binned_rd(d, post_all, n_bins=3, bw=0.14, use_pre_ctrl=True),
        "V_S2_bin4_unadj": _s2_fit_binned_rd(d, post_all, n_bins=4, bw=0.16, use_pre_ctrl=False),
        "V_S2_bin4_cov": _s2_fit_binned_rd(d, post_all, n_bins=4, bw=0.16, use_pre_ctrl=True),
        "V_S2_ancova_p1": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=1)),
        "V_S2_ancova_p2": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2)),
        "V_S2_ancova_p3": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=3)),
        "V_S2_ancova_w": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2, weighted=True)),
        "V_S2_ancova_huber": _s2_project(d, *_s2_fit_ancova(d, post_all, poly_s=2, huber=True)),
        "V_S2_dyn_cf_ar": _s2_project(d, *_s2_fit_dyn_cf(d, post_all)),
        "V_S2_rd_2025": _s2_project(d, *_s2_fit_rd(d, post_25, bw=0.16, deg=1, kernel="tri")),
        "V_S2_rd_2026": _s2_project(d, *_s2_fit_rd(d, post_26, bw=0.16, deg=1, kernel="tri")),
        "V_S2_diffdisc_pre01_10": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.10, deg=1, kernel="tri", use_pre_ctrl=False, diff_pre01=True)),
        "V_S2_diffdisc_pre01_14": _s2_project(d, *_s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", use_pre_ctrl=False, diff_pre01=True)),
    }

    y_post_all = np.mean(d["y"][:, post_all], axis=1)
    y_dip = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    tr_m = d["D"] > 0.5
    ba_lift = float(np.mean(y_post_all[tr_m] - y_dip[tr_m]))
    direct = _s2_project(d, ba_lift, 0.0)

    y_pre_did = np.mean(d["y"][:, [2, 3, 4]], axis=1)
    X_did = np.column_stack([np.ones(len(y_post_all)), d["D"], d["cap"], d["D"] * d["cap"]])
    b_did = np.linalg.lstsq(X_did, y_post_all - y_pre_did, rcond=None)[0]
    rigorous = _s2_project(d, float(b_did[1]), float(b_did[3]))

    b0_pool, _ = _s2_fit_rd(d, post_all, bw=0.14, deg=1, kernel="tri", pooled_cap=True)
    ofs = _s2_project(d, b0_pool, 0.0)
    over = _s2_project(d, 5.0, 0.0)

    te_q, tr_q = [8, 9], [5, 6, 7]
    b0_tr, b1_tr = _s2_fit_rd(d, tr_q, bw=0.16, deg=1, kernel="tri")
    b0_pool_tr, _ = _s2_fit_rd(d, tr_q, bw=0.16, deg=1, kernel="tri", pooled_cap=True)
    y_tr_m = np.mean(d["y"][:, tr_q], axis=1)
    ba_tr = float(np.mean(y_tr_m[tr_m] - y_dip[tr_m]))
    b_did_tr = np.linalg.lstsq(X_did, y_tr_m - y_pre_did, rcond=None)[0]

    y_te_m = np.mean(d["y"][:, te_q], axis=1)
    y_pre01 = 0.5 * (d["y"][:, 0] + d["y"][:, 1])
    y_pre34 = 0.5 * (d["y"][:, 3] + d["y"][:, 4])
    u_m = d["D"] < 0.5
    X_res = np.column_stack([np.ones(len(y_te_m)), d["cap"], y_pre01, d["y"][:, 2], y_pre34])
    bu_te = np.linalg.lstsq(X_res[u_m], y_te_m[u_m], rcond=None)[0]
    y_te_res = y_te_m - X_res @ bu_te
    m_loc = np.abs(d["score"] - S2_CUTOFF) <= 0.09
    obs_cells, cap_means = [], []
    edges = [0.0, 0.25, 0.50, 0.75, 1.01]
    for q in range(4):
        mq = m_loc & (d["cap"] >= edges[q]) & (d["cap"] < edges[q + 1])
        obs_cells.append(float(np.mean(y_te_res[mq & (d["D"] > 0.5)]) - np.mean(y_te_res[mq & (d["D"] < 0.5)])))
        cap_means.append(float(np.mean(d["cap"][mq])))
    def _f2_mae(a0, a1):
        return float(np.mean([abs((a0 + a1 * cap_means[q]) - obs_cells[q]) for q in range(4)]))

    f2 = {
        "golden": _f2_mae(b0_tr, b1_tr),
        "direct": _f2_mae(ba_tr, 0.0),
        "rigorous": _f2_mae(float(b_did_tr[1]), float(b_did_tr[3])),
        "ofs": _f2_mae(b0_pool_tr, 0.0),
        "cutoff": _f2_mae(float(b_did_tr[1]), float(b_did_tr[3])),
        "over": _f2_mae(5.0, 0.0),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f2": f2,
        "params": {
            "rd_b0_q": b0_g, "rd_b1_q": b1_g, "did_b0_q": float(b_did[1]), "did_b1_q": float(b_did[3]),
            "ba_lift_q": ba_lift, "rd_pool_q": b0_pool, "n_enrolled_hist": int(np.sum(tr_m)),
        },
        "proj_fn": lambda sm=1.0: _s2_project(d, b0_g, b1_g, sm),
    }


# =============================================================================
# STEP 3 SOLVER
# =============================================================================

def _s3_project(plan, gross_m, cannib_slope_m, cannib_int_m=0.0, flat_keep_frac=None, scale_mult=1.0):
    out = {}
    for c in CLUSTERS:
        sp = plan[c]
        net_m = (gross_m * flat_keep_frac) if flat_keep_frac is not None else (gross_m - (cannib_int_m + cannib_slope_m * sp["s3_local_share"]))
        out[c] = float(scale_mult * sp["s3_estab_2027"] * 12.0 * net_m / 1000.0)
    return out


def _s3_est_trend(d, mask, deg_trend=1, huber=False, use_intercept=False, catchment_agg=False, pre_only_detrend=False):
    eids, mos, y, roles, tr = d["eid"][mask], d["month"][mask].astype(float), d["sales"][mask], d["role"][mask], d["treated"][mask]
    m_dc = roles == "DISTANT_CONTROL"
    u_mo = np.unique(mos)
    dc_mo = {int(mv): float(np.mean(y[m_dc & (mos == mv)])) for mv in u_mo}
    y_adj = y - np.array([dc_mo[int(mv)] for mv in mos])

    if catchment_agg:
        vals_net, x_loc_c = [], []
        for e in d["estabs"]:
            if e["role"] != "RECIPIENT": continue
            mr = mask & (d["eid"] == e["eid"])
            mn = mask & (d["eid"] == e["paired"])
            if not (np.any(mr) and np.any(mn)): continue
            # Align by month_index cleanly regardless of CSV row order!
            r_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mr], d["sales"][mr])}
            n_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mn], d["sales"][mn])}
            t_map = {int(mv): float(tv) for mv, tv in zip(d["month"][mr], d["treated"][mr])}
            common_m = sorted(set(r_map) & set(n_map))
            ms_e = np.array(common_m, dtype=float)
            ynet = np.array([r_map[mv] + n_map[mv] for mv in common_m])
            tr_e = np.array([t_map[mv] for mv in common_m])
            pre_m = tr_e < 0.5
            Xp = np.column_stack([np.ones(np.sum(pre_m)), ms_e[pre_m]] + ([ms_e[pre_m] ** 2] if deg_trend == 2 else []))
            bp = np.linalg.lstsq(Xp, ynet[pre_m], rcond=None)[0]
            Xa = np.column_stack([np.ones(len(ms_e)), ms_e] + ([ms_e ** 2] if deg_trend == 2 else []))
            res_post = (ynet - Xa @ bp)[tr_e > 0.5]
            if len(res_post) > 0:
                vals_net.append(float(np.mean(res_post))); x_loc_c.append(e["local_share"])
        bc = np.linalg.lstsq(np.column_stack([np.ones(len(vals_net)), -np.array(x_loc_c)]), np.array(vals_net), rcond=None)[0]
        return float(bc[0]), float(bc[1]), 0.0

    rec_lifts, non_lifts, non_locs = [], [], []
    for e in d["estabs"]:
        if e["role"] == "DISTANT_CONTROL": continue
        me = (eids == e["eid"])
        if not np.any(me): continue
        ye, mse, tre = y_adj[me], mos[me], tr[me]
        pre, post = tre < 0.5, tre > 0.5
        if np.sum(pre) < 6 or np.sum(post) < 2: continue
        if pre_only_detrend:
            Xp = np.column_stack([np.ones(np.sum(pre)), mse[pre]] + ([mse[pre] ** 2] if deg_trend == 2 else []))
            bp = np.linalg.lstsq(Xp, ye[pre], rcond=None)[0]
            Xa = np.column_stack([np.ones(len(mse)), mse] + ([mse ** 2] if deg_trend == 2 else []))
            lift = float(np.mean((ye - Xa @ bp)[post]))
        else:
            Xu = np.column_stack([np.ones(len(mse)), mse] + ([mse ** 2] if deg_trend == 2 else []) + [tre])
            lift = float(np.linalg.lstsq(Xu, ye, rcond=None)[0][-1])
        if e["role"] == "RECIPIENT": rec_lifts.append(lift)
        else: non_lifts.append(-lift); non_locs.append(e["local_share"])

    rec_arr, non_arr, loc_arr = np.array(rec_lifts), np.array(non_lifts), np.array(non_locs)
    if huber:
        g_m = float(optimize.least_squares(lambda p: rec_arr - p[0], [np.median(rec_arr)], loss="huber", f_scale=2.0).x[0])
        if use_intercept:
            Xn = np.column_stack([np.ones(len(non_arr)), loc_arr])
            bn = optimize.least_squares(lambda p: non_arr - Xn @ p, [0.0, 15.0], loss="huber", f_scale=2.0).x
            c_int, c_sl = float(bn[0]), float(bn[1])
        else:
            c_int, c_sl = 0.0, float(optimize.least_squares(lambda p: non_arr - p[0] * loc_arr, [15.0], loss="huber", f_scale=2.0).x[0])
    else:
        g_m = float(np.mean(rec_arr))
        if use_intercept:
            bn = np.linalg.lstsq(np.column_stack([np.ones(len(non_arr)), loc_arr]), non_arr, rcond=None)[0]
            c_int, c_sl = float(bn[0]), float(bn[1])
        else:
            c_int, c_sl = 0.0, float(np.dot(loc_arr, non_arr) / max(1e-12, np.dot(loc_arr, loc_arr)))
    return g_m, c_sl, c_int


def _s3_est_twfe(d, mask):
    m = mask & ((d["role"] == "RECIPIENT") | (d["role"] == "DISTANT_CONTROL"))
    eids, mos, y = d["eid"][m], d["month"][m], d["sales"][m]
    xr = ((d["role"][m] == "RECIPIENT") & (d["treated"][m] > 0.5)).astype(float)
    _, ie = np.unique(eids, return_inverse=True); _, im = np.unique(mos, return_inverse=True)
    def dm(v):
        v = v.copy()
        for _ in range(8):
            v -= (np.bincount(ie, v) / np.maximum(1, np.bincount(ie)))[ie]
            v -= (np.bincount(im, v) / np.maximum(1, np.bincount(im)))[im]
        return v
    yd, xrd = dm(y), dm(xr)
    return float(np.dot(xrd, yd) / max(1e-12, np.dot(xrd, xrd)))


def _s3_est_direct_catchment(d, mask, deg_trend=1, pre_only_detrend=False):
    plan = d["plan"]
    mos, y, roles = d["month"][mask].astype(float), d["sales"][mask], d["role"][mask]
    m_dc = roles == "DISTANT_CONTROL"
    u_mo = np.unique(mos)
    dc_mo = {int(mv): float(np.mean(y[m_dc & (mos == mv)])) for mv in u_mo}
    by_cl = {c: [] for c in CLUSTERS}
    for e in d["estabs"]:
        if e["role"] != "RECIPIENT":
            continue
        mr = mask & (d["eid"] == e["eid"])
        mn = mask & (d["eid"] == e["paired"])
        if not (np.any(mr) and np.any(mn)):
            continue
        r_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mr], d["sales"][mr])}
        n_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mn], d["sales"][mn])}
        t_map = {int(mv): float(tv) for mv, tv in zip(d["month"][mr], d["treated"][mr])}
        common_m = sorted(set(r_map) & set(n_map))
        ms_e = np.array(common_m, dtype=float)
        ynet = np.array([r_map[mv] + n_map[mv] for mv in common_m])
        tr_e = np.array([t_map[mv] for mv in common_m])
        pre_m, post_m = tr_e < 0.5, tr_e > 0.5
        if pre_only_detrend:
            Xp = np.column_stack([np.ones(np.sum(pre_m)), ms_e[pre_m]] + ([ms_e[pre_m] ** 2] if deg_trend == 2 else []))
            bp = np.linalg.lstsq(Xp, ynet[pre_m], rcond=None)[0]
            Xa = np.column_stack([np.ones(len(ms_e)), ms_e] + ([ms_e ** 2] if deg_trend == 2 else []))
            lift = float(np.mean((ynet - Xa @ bp)[post_m]))
        else:
            Xu = np.column_stack([np.ones(len(ms_e)), ms_e] + ([ms_e ** 2] if deg_trend == 2 else []) + [tr_e])
            lift = float(np.linalg.lstsq(Xu, ynet, rcond=None)[0][-1])
        by_cl[CLUSTERS[int(e["cluster"])]].append(lift)
    return {c: float(plan[c]["s3_estab_2027"] * 12.0 * float(np.mean(by_cl[c])) / 1000.0) for c in CLUSTERS}


def _s3_est_direct_cs(d, mask):
    """Pre-detrended direct Callaway-Sant'Anna (2021) cluster catchment-sum DiD (relative to g-1)."""
    plan = d["plan"]
    mos, y, roles = d["month"][mask].astype(float), d["sales"][mask], d["role"][mask]
    m_dc = roles == "DISTANT_CONTROL"
    u_mo = np.unique(mos)
    dc_mo = {int(mv): float(np.mean(y[m_dc & (mos == mv)])) for mv in u_mo}
    by_cl = {c: [] for c in CLUSTERS}
    for e in d["estabs"]:
        if e["role"] != "RECIPIENT":
            continue
        mr = mask & (d["eid"] == e["eid"])
        mn = mask & (d["eid"] == e["paired"])
        if not (np.any(mr) and np.any(mn)):
            continue
        r_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mr], d["sales"][mr])}
        n_map = {int(mv): float(sv) - dc_mo[int(mv)] for mv, sv in zip(d["month"][mn], d["sales"][mn])}
        t_map = {int(mv): float(tv) for mv, tv in zip(d["month"][mr], d["treated"][mr])}
        common_m = sorted(set(r_map) & set(n_map))
        ms_e = np.array(common_m, dtype=float)
        ynet = np.array([r_map[mv] + n_map[mv] for mv in common_m])
        tr_e = np.array([t_map[mv] for mv in common_m])
        pre_m, post_m = tr_e < 0.5, tr_e > 0.5
        Xp = np.column_stack([np.ones(np.sum(pre_m)), ms_e[pre_m]])
        bp = np.linalg.lstsq(Xp, ynet[pre_m], rcond=None)[0]
        res = ynet - (bp[0] + bp[1] * ms_e)
        g_idx = int(np.argmax(post_m))
        base_g = float(res[max(0, g_idx - 1)])
        by_cl[CLUSTERS[int(e["cluster"])]].append(float(np.mean(res[post_m] - base_g)))
    return {c: float(plan[c]["s3_estab_2027"] * 12.0 * float(np.mean(by_cl[c])) / 1000.0) for c in CLUSTERS}


def solve_step3(d):
    plan = d["plan"]
    m_all, m2426 = np.ones(len(d["month"]), dtype=bool), d["year"] >= 2024
    g_g, cs_g, ci_g = _s3_est_trend(d, m_all, deg_trend=1)
    golden = _s3_project(plan, g_g, cs_g, ci_g)
    _p3 = lambda tup: _s3_project(plan, tup[0], tup[1], tup[2])

    variants = {
        "V_S3_trend1_joint": golden,
        "V_S3_trend1_int": _p3(_s3_est_trend(d, m_all, deg_trend=1, use_intercept=True)),
        "V_S3_trend1_huber": _p3(_s3_est_trend(d, m_all, deg_trend=1, huber=True)),
        "V_S3_trend1_huber_int": _p3(_s3_est_trend(d, m_all, deg_trend=1, huber=True, use_intercept=True)),
        "V_S3_trend1_predet": _p3(_s3_est_trend(d, m_all, deg_trend=1, pre_only_detrend=True)),
        "V_S3_trend1_predet_int": _p3(_s3_est_trend(d, m_all, deg_trend=1, pre_only_detrend=True, use_intercept=True)),
        "V_S3_trend1_predet_hub": _p3(_s3_est_trend(d, m_all, deg_trend=1, pre_only_detrend=True, huber=True)),
        "V_S3_trend2_joint": _p3(_s3_est_trend(d, m_all, deg_trend=2)),
        "V_S3_trend2_int": _p3(_s3_est_trend(d, m_all, deg_trend=2, use_intercept=True)),
        "V_S3_trend2_huber": _p3(_s3_est_trend(d, m_all, deg_trend=2, huber=True)),
        "V_S3_catchment_agg": _p3(_s3_est_trend(d, m_all, deg_trend=1, catchment_agg=True)),
        "V_S3_catchment_q2": _p3(_s3_est_trend(d, m_all, deg_trend=2, catchment_agg=True)),
        "V_S3_2426_joint": _p3(_s3_est_trend(d, m2426, deg_trend=1)),
        "V_S3_2426_predet": _p3(_s3_est_trend(d, m2426, deg_trend=1, pre_only_detrend=True)),
        "V_S3_direct_catch_lin": _s3_est_direct_catchment(d, m_all, deg_trend=1, pre_only_detrend=False),
        "V_S3_direct_catch_predet": _s3_est_direct_catchment(d, m_all, deg_trend=1, pre_only_detrend=True),
        "V_S3_direct_catch_q2": _s3_est_direct_catchment(d, m_all, deg_trend=2, pre_only_detrend=False),
        "V_S3_direct_cs_predet": _s3_est_direct_cs(d, m_all),
    }

    direct = {}
    for pi, c in enumerate(CLUSTERS):
        mc = m_all & (((d["cluster"] == pi) & (d["role"] == "RECIPIENT")) | (d["role"] == "DISTANT_CONTROL"))
        gc = _s3_est_twfe(d, mc)
        direct[c] = float(plan[c]["s3_estab_2027"] * 12.0 * gc / 1000.0)
    rigorous = _s3_project(plan, g_g, 0.0, 0.0)
    ofs = _s3_project(plan, g_g, 0.0, 0.0, flat_keep_frac=0.52)
    over = _s3_project(plan, g_g, 0.0, 0.0, flat_keep_frac=0.22)

    m_tr = d["year"] < 2026
    g_tr, cs_tr, _ = _s3_est_trend(d, m_tr, deg_trend=1, pre_only_detrend=True)
    m_dc = d["role"] == "DISTANT_CONTROL"
    dc_mo = {mv: float(np.mean(d["sales"][m_dc & (d["month"] == mv)])) for mv in range(48)}
    obs_drops, obs_locs = [], []
    for e in d["estabs"]:
        if e["role"] != "SAME_CATCHMENT_NONRECIP": continue
        me = d["eid"] == e["eid"]
        ye = d["sales"][me] - np.array([dc_mo[int(mv)] for mv in d["month"][me]])
        mse = d["month"][me].astype(float)
        pre = d["treated"][me] < 0.5
        post26 = (d["year"][me] == 2026) & (d["treated"][me] > 0.5)
        bp = np.linalg.lstsq(np.column_stack([np.ones(np.sum(pre)), mse[pre]]), ye[pre], rcond=None)[0]
        obs_drops.append(-float(np.mean((ye - (bp[0] + bp[1] * mse))[post26])))
        obs_locs.append(e["local_share"])
    obs_drops, obs_locs = np.array(obs_drops), np.array(obs_locs)
    edges = np.quantile(obs_locs, [0.0, 0.25, 0.50, 0.75, 1.0])
    edges[0] -= 1e-6; edges[-1] += 1e-6
    def _f3_mae(pfn):
        return float(np.mean([abs(float(np.mean(pfn(obs_locs[(obs_locs >= edges[q]) & (obs_locs < edges[q + 1])])))
                                  - float(np.mean(obs_drops[(obs_locs >= edges[q]) & (obs_locs < edges[q + 1])]))) for q in range(4)]))

    f3 = {
        "golden": _f3_mae(lambda l: cs_tr * l),
        "direct": _f3_mae(lambda l: np.zeros_like(l)),
        "rigorous": _f3_mae(lambda l: np.zeros_like(l)),
        "ofs": _f3_mae(lambda l: np.full_like(l, 0.48 * g_tr)),
        "cutoff": _f3_mae(lambda l: np.zeros_like(l)),
        "over": _f3_mae(lambda l: np.full_like(l, 0.78 * g_tr)),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct, "rigorous": rigorous,
        "ofs": ofs, "cutoff": rigorous, "over": over, "f3": f3,
        "params": {"gross_m_knok": g_g, "cannib_slope_m_knok": cs_g, "cannib_beta": cs_g / g_g},
        "proj_fn": lambda sm=1.0: _s3_project(plan, g_g, cs_g, ci_g, scale_mult=sm),
    }


def _make_bands(g_map, var_maps, pad_floor=0.35, tot_pad_floor=0.80):
    bands = {}
    for c in CLUSTERS:
        vs = [m[c] for m in var_maps]
        lo, hi = min(vs + [g_map[c]]), max(vs + [g_map[c]])
        pad = max(0.25 * (hi - lo), pad_floor)
        bands[c] = [round(lo - pad, 3), round(hi + pad, 3)]
    tots = [sum(m[c] for c in CLUSTERS) for m in var_maps]
    gt = sum(g_map[c] for c in CLUSTERS)
    lo_t, hi_t = min(tots + [gt]), max(tots + [gt])
    pad_t = max(0.25 * (hi_t - lo_t), tot_pad_floor)
    bands["PORTFOLIO_TOTAL"] = [round(lo_t - pad_t, 3), round(hi_t + pad_t, 3)]
    return bands


def solve_all(target_dir, dedup=True):
    data = load_data(target_dir, dedup=dedup)
    pol = data["policy"]
    lt, lr = pol["line_trans"], pol["line_renew"]

    r1 = solve_step1(data["s1"])
    r2 = solve_step2(data["s2"])
    r3 = solve_step3(data["s3"])
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    gold_net = combine_net(g1, g2, g3)
    gold_tiers = call_dict(gold_net, lt, lr)
    ranked = sorted(CLUSTERS, key=lambda c: (-gold_net[c], c))

    s1_bands = _make_bands(g1, list(r1["variants"].values()), 0.35, 0.80)
    s2_bands = _make_bands(g2, list(r2["variants"].values()), 0.35, 0.90)
    s3_bands = _make_bands(g3, list(r3["variants"].values()), 0.35, 0.80)

    v1n, v2n, v3n = list(r1["variants"].keys()), list(r2["variants"].keys()), list(r3["variants"].keys())
    cart_flips, cart_min_margin = 0, 1e9
    for n1, n2, n3 in itertools.product(v1n, v2n, v3n):
        nm = combine_net(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        if call_dict(nm, lt, lr) != gold_tiers:
            cart_flips += 1
        cart_min_margin = min(cart_min_margin, min(min(abs(nm[c] - lt), abs(nm[c] - lr)) for c in CLUSTERS))

    gen_s1 = {c: 0.70 * r1["direct"][c] + 0.30 * g1[c] for c in CLUSTERS}
    gen_s2 = {c: 0.70 * r2["direct"][c] + 0.30 * g2[c] for c in CLUSTERS}
    gen_s3 = {c: 0.70 * r3["direct"][c] + 0.30 * g3[c] for c in CLUSTERS}
    hedge_s1 = {c: 0.50 * r1["rigorous"][c] + 0.50 * g1[c] for c in CLUSTERS}
    hedge_s2 = {c: 0.50 * r2["rigorous"][c] + 0.50 * g2[c] for c in CLUSTERS}
    hedge_s3 = {c: 0.50 * r3["rigorous"][c] + 0.50 * g3[c] for c in CLUSTERS}

    def _route(m1, m2, m3):
        nm = combine_net(m1, m2, m3)
        return {"s1": m1, "s2": m2, "s3": m3, "net": nm, "tiers": call_dict(nm, lt, lr)}

    routes = {
        "direct": _route(r1["direct"], r2["direct"], r3["direct"]),
        "rigorous": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "ofs_S1": _route(r1["ofs"], g2, g3),
        "ofs_S2": _route(g1, r2["ofs"], g3),
        "ofs_S3": _route(g1, g2, r3["ofs"]),
        "over_S1": _route(r1["over"], g2, g3),
        "over_S2": _route(g1, r2["over"], g3),
        "over_S3": _route(g1, g2, r3["over"]),
        "cutoff": _route(r1["rigorous"], r2["rigorous"], r3["rigorous"]),
        "cutoff_pool_all": _route(r1["ofs"], r2["ofs"], r3["ofs"]),
        "generous": _route(gen_s1, gen_s2, gen_s3),
        "hedge": _route(hedge_s1, hedge_s2, hedge_s3),
    }

    lattice = {}
    for bits in itertools.product([False, True], repeat=3):
        key = "+".join(s for s, b in zip(["S1", "S2", "S3"], bits) if b) or "none"
        lattice[key] = combine_net(r1["rigorous"] if bits[0] else g1, r2["rigorous"] if bits[1] else g2, r3["rigorous"] if bits[2] else g3)

    perturbs = []
    for pname, nm in [
        ("s1_grant_firms_plus_10pct", combine_net(r1["proj_fn"](1.10), g2, g3)),
        ("s1_grant_firms_minus_10pct", combine_net(r1["proj_fn"](0.90), g2, g3)),
        ("s2_stab_firms_plus_10pct", combine_net(g1, r2["proj_fn"](1.10), g3)),
        ("s2_stab_firms_minus_10pct", combine_net(g1, r2["proj_fn"](0.90), g3)),
        ("s3_voucher_estabs_plus_10pct", combine_net(g1, g2, r3["proj_fn"](1.10))),
        ("s3_voucher_estabs_minus_10pct", combine_net(g1, g2, r3["proj_fn"](0.90))),
    ]:
        td_p = call_dict(nm, lt, lr)
        perturbs.append({
            "name": pname, "answer": td_p, "same_call": td_p == gold_tiers,
            "min_margin_m": round(min(min(abs(nm[c] - lt), abs(nm[c] - lr)) for c in CLUSTERS), 3),
        })

    return {
        "data": data, "r1": r1, "r2": r2, "r3": r3,
        "s1_gold": g1, "s2_gold": g2, "s3_gold": g3, "gold_net": gold_net,
        "ranked": ranked, "gold_tiers": gold_tiers,
        "s1_bands": s1_bands, "s2_bands": s2_bands, "s3_bands": s3_bands,
        "cart_n": len(v1n) * len(v2n) * len(v3n), "cart_flips": cart_flips, "cart_min_margin": cart_min_margin,
        "routes": routes, "lattice": lattice, "perturbations": perturbs,
    }


if __name__ == "__main__":
    td = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "target")
    res = solve_all(td, dedup=True)
    for c in res["ranked"]:
        print(f"  {c}: S1={res['s1_gold'][c]:5.2f}  S2={res['s2_gold'][c]:5.2f}  S3={res['s3_gold'][c]:5.2f}  Total={res['gold_net'][c]:5.2f} -> {res['gold_tiers'][c]}")
    print(f"Cartesian: {res['cart_n']} combos, {res['cart_flips']} flips, min margin {res['cart_min_margin']:.3f}M")
    print("Perturbation flips:", sum(1 for x in res["perturbations"] if not x["same_call"]), "of", len(res["perturbations"]))
