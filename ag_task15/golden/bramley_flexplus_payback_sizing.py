#!/usr/bin/env python3
"""Bramley Flex Ltd -- FY2027-FY2028 Flex-Plus & Metered Drop-In Pod Payback Model.

Recommendation: Bramley Flex recovers its GBP 1,645,000 upfront buildout outlay in Q1 FY2028,
rejecting earlier Q4 FY2027 recovery and Beyond FY2028 deferral.

Reproduces the full quarterly cumulative cash-flow trajectory (Q1 FY2027 through Q4 FY2028) and
the three underlying commercial drivers directly from the raw operating records in target/ (or
target.zip) using the Python standard library only.
"""
import argparse
import csv
import datetime
import io
import math
import os
import sys
import zipfile

# Pinned commercial parameters from bramley_flexplus_capex_memo_oct2026.docx
POD_HARDWARE_CAPEX_K = 6.5
PORTAL_ROLLOUT_CAPEX_K = 120.0
FLEXPLUS_ADOPTION_SHARE = 0.85
POD_NET_CONTRIB_PER_VISIT = 8.40
OPEN_HOURS_PER_DAY = 10.0

ALL_QUARTERS = [
    "Q1_FY2027", "Q2_FY2027", "Q3_FY2027", "Q4_FY2027",
    "Q1_FY2028", "Q2_FY2028", "Q3_FY2028", "Q4_FY2028",
]
VERTICALS = ["FinTech_Legal", "Engineering_Consult", "Creative_Media", "Health_LifeSci", "Regional_Services"]
MONTHS_PRE = {"2024-07", "2024-08", "2024-09", "2024-10", "2024-11"}
MONTHS_POST = {"2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"}
MONTHS_LAG1 = {"2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"}
MONTH_LIST = [
    "2024-05", "2024-06", "2024-07", "2024-08", "2024-09", "2024-10",
    "2024-11", "2024-12", "2025-01", "2025-02", "2025-03", "2025-04",
    "2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
    "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10",
]
MONTH_IDX = {m: i for i, m in enumerate(MONTH_LIST)}


def _open_table(source, filename, delimiter=","):
    if os.path.isdir(source):
        with open(os.path.join(source, filename), "r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter=delimiter))
    with zipfile.ZipFile(source, "r") as zf:
        matches = [n for n in zf.namelist() if n.endswith("/" + filename) or n == filename]
        if not matches:
            raise FileNotFoundError(f"{filename} not found in {source}")
        raw = zf.read(matches[0]).decode("utf-8")
        return list(csv.DictReader(io.StringIO(raw), delimiter=delimiter))


def _sigmoid(x):
    if x > 35.0:
        return 1.0 - 1e-15
    if x < -35.0:
        return 1e-15
    return 1.0 / (1.0 + math.exp(-x))


def _solve_linear(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        diag = M[col][col] if abs(M[col][col]) >= 1e-12 else 1e-12
        inv_d = 1.0 / diag
        row_c = M[col]
        for j in range(col, n + 1):
            row_c[j] *= inv_d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                f = M[r][col]
                row_r = M[r]
                for j in range(col, n + 1):
                    row_r[j] -= f * row_c[j]
    return [M[i][n] for i in range(n)]


def _ols(X, y, l2=1e-8):
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yi in zip(X, y):
        for i in range(p):
            xi = row[i]
            if xi == 0.0:
                continue
            Xty[i] += xi * yi
            for j in range(i, p):
                xj = row[j]
                if xj != 0.0:
                    XtX[i][j] += xi * xj
    for i in range(p):
        for j in range(i):
            XtX[i][j] = XtX[j][i]
        XtX[i][i] += l2 if i > 0 else 1e-10
    return _solve_linear(XtX, Xty)


def _fit_logit(X, y, max_iter=25, l2=2e-2):
    p = len(X[0])
    beta = [0.0] * p
    for _ in range(max_iter):
        H = [[0.0] * p for _ in range(p)]
        g = [0.0] * p
        for row, yi in zip(X, y):
            pr = _sigmoid(sum(beta[j] * row[j] for j in range(p)))
            w = max(pr * (1.0 - pr), 1e-7)
            res = yi - pr
            for i in range(p):
                xi = row[i]
                if xi == 0.0:
                    continue
                g[i] += xi * res
                for j in range(i, p):
                    xj = row[j]
                    if xj != 0.0:
                        H[i][j] += w * xi * xj
        for i in range(p):
            for j in range(i):
                H[i][j] = H[j][i]
            if i > 0:
                H[i][i] += l2
                g[i] -= l2 * beta[i]
            else:
                H[i][i] += 1e-9
        step = _solve_linear(H, g)
        max_s = 0.0
        for i in range(p):
            si = max(-1.5, min(1.5, step[i]))
            beta[i] += si
            max_s = max(max_s, abs(si))
        if max_s < 1e-6:
            break
    return beta


def _parse_hrs_after_8am(hms):
    hh, mm, ss = map(int, hms.strip().split(":"))
    return (hh - 8) + mm / 60.0 + ss / 3600.0


def run_model(source):
    # Load hub property lease schedule
    hubs = _open_table(source, "hub_property_lease_schedule.tsv", delimiter="\t")
    hub_by_id = {}
    hub_idx_map = {}
    for hi, row in enumerate(hubs):
        hid = row["hub_id"].strip()
        bay_sqft = float(row["structural_bay_sqft"])
        desk_sqft = float(row["desk_density_sqft"])
        bay_desks = int(round(bay_sqft / desk_sqft))
        hub_by_id[hid] = {
            "hub_idx": hi,
            "hub_id": hid,
            "hub_name": row["hub_name"].strip(),
            "bay_desks": bay_desks,
            "landlord_cost": float(row["landlord_desk_cost_gbp"]),
            "pods": int(row["dropin_pod_count"]),
            "pod_wave": int(row["pod_launch_wave"]),
            "refit_capex_k": float(row["refit_capex_gbpk"]),
            "workdays": int(row["open_workdays_fy26"]),
            "hub_tier": int(row["hub_tier"]),
        }
        hub_idx_map[hid] = hi

    enterprise_capex_k = (
        sum(h["refit_capex_k"] for h in hub_by_id.values())
        + sum(h["pods"] for h in hub_by_id.values()) * POD_HARDWARE_CAPEX_K
        + PORTAL_ROLLOUT_CAPEX_K
    )

    # ------------------------------------------------------------------
    # 1. Account-level physical structural bay floorplate reconciliation
    # ------------------------------------------------------------------
    audits = _open_table(source, "hub_floorplate_audit_ledger_2024_2026.csv")
    contracts = _open_table(source, "tenant_contracts_2024_2026.csv")
    renewals = _open_table(source, "fy2027_2028_renewal_schedule.csv")

    # Verify physical bay space conservation against 467 surveyor audit ledgers
    exact_by_hm = {}
    for r in contracts:
        hid = r["hub_id"].strip()
        m_str = r["billing_month"].strip()
        s = float(r["billed_seats"])
        st = r["suite_type"].strip().upper()
        M = hub_by_id[hid]["bay_desks"]
        desks = math.ceil(s / M) * M if st == "PRIVATE_SUITE" else s
        exact_by_hm[(hid, m_str)] = exact_by_hm.get((hid, m_str), 0.0) + desks

    net_exact_tot = sum(exact_by_hm[(a["hub_id"].strip(), a["audit_month"].strip())] for a in audits)
    net_obs_tot = sum(float(a["net_occupied_desks"]) for a in audits)
    conservation_gap_pct = 100.0 * abs(net_exact_tot - net_obs_tot) / net_obs_tot

    # Compute naive Hub-FE slope (diagnostic)
    n_h = len(hub_by_id)
    X_fe, y_fe = [], []
    for a in audits:
        rv = [0.0] * (n_h + 1)
        rv[hub_idx_map[a["hub_id"].strip()]] = 1.0
        rv[n_h] = float(a["billed_seats"])
        X_fe.append(rv)
        y_fe.append(float(a["net_occupied_desks"]))
    b_fe = _ols(X_fe, y_fe)
    slope_fe = b_fe[n_h]

    # Reconcile scheduled FY2027-FY2028 renewing corporate accounts
    q_bay_overhead_mo_k = [0.0] * 8
    q_eff_cost_per_seat_mo = [0.0] * 8
    q_ren_billed = [0.0] * 8
    q_ren_cost_num = [0.0] * 8
    all_billed_ren = 0.0
    all_phys_ren = 0.0
    excess_lease_yr_k = 0.0

    for r in renewals:
        hid = r["hub_id"].strip()
        h = hub_by_id[hid]
        M = h["bay_desks"]
        s = float(r["current_seats_oct2026"])
        st = r["suite_type"].strip().upper()
        phys = math.ceil(s / M) * M if st == "PRIVATE_SUITE" else s
        rq = ALL_QUARTERS.index(r["contractual_renewal_quarter"].strip())
        all_billed_ren += s
        all_phys_ren += phys
        excess_lease_yr_k += (phys - s) * h["landlord_cost"] * 12.0 / 1000.0
        q_bay_overhead_mo_k[rq] += (phys - s) * h["landlord_cost"] * FLEXPLUS_ADOPTION_SHARE / 1000.0
        q_ren_billed[rq] += s
        q_ren_cost_num[rq] += (phys / s) * s * h["landlord_cost"]

    for q in range(8):
        q_eff_cost_per_seat_mo[q] = q_ren_cost_num[q] / max(q_ren_billed[q], 1.0)
    f1a = all_phys_ren
    f1b = all_phys_ren / all_billed_ren
    f1c = excess_lease_yr_k

    # ------------------------------------------------------------------
    # 2. Pre-enrollment longitudinal causal attribution (Flex-Plus pilot)
    # ------------------------------------------------------------------
    ops_rows = _open_table(source, "tenant_monthly_ops_2024_2026.csv")
    seats_by_om = {(r["org_id"].strip(), r["billing_month"].strip()): float(r["billed_seats"]) for r in contracts}

    by_org = {}
    for r in ops_rows:
        cohort = r["lease_cohort"].strip().upper()
        if cohort not in ("PILOT_FLEX_ELIGIBLE", "SCHEDULED_RENEWAL"):
            continue
        oid = r["org_id"].strip()
        m_str = r["month"].strip()
        ent = by_org.setdefault(oid, {
            "hub_id": r["hub_id"].strip(),
            "vert": r["vertical"].strip(),
            "suite_type": r["suite_type"].strip().upper(),
            "tenure": float(r["tenure_months"]),
            "init_seats": float(r["init_seats_may2024"]),
            "pilot": 1 if r["flex_plus_pilot_status"].strip().upper() == "ENROLLED" else 0,
            "start_m": r["flex_plus_start_month"].strip(),
            "pre_growth_pct": float(r["pre_growth_6m_pct"]),
            "months": {},
        })
        if m_str == "2024-05":
            ent["tenure"] = float(r["tenure_months"])
        ent["months"][m_str] = {
            "badge": float(r["monthly_tue_thu_badge_rate"]),
            "overage": float(r["meeting_room_overage_gbp"]),
            "nps": float(r["account_nps_pulse"]),
            "rev": float(r["monthly_net_rev_per_base_seat_gbp"]),
            "seats": seats_by_om[(oid, m_str)],
        }

    # Event-study diagnostic at k = 0 across pilot accounts
    es_b_pre, es_b_post, es_o_pre, es_o_post, es_n_pre, es_n_post = [], [], [], [], [], []
    Y_rev, Y_exp, D_t, X_pre, X_kitchen = [], [], [], [], []
    for oid in sorted(by_org.keys()):
        o = by_org[oid]
        md = o["months"]
        pre_r = sum(md[m]["rev"] for m in MONTHS_PRE) / len(MONTHS_PRE)
        post_r = sum(md[m]["rev"] for m in MONTHS_POST) / len(MONTHS_POST)
        pre_s = sum(md[m]["seats"] for m in MONTHS_PRE) / len(MONTHS_PRE)
        post_s = sum(md[m]["seats"] for m in MONTHS_POST) / len(MONTHS_POST)
        pre_b = sum(md[m]["badge"] for m in MONTHS_PRE) / len(MONTHS_PRE)
        pre_o = sum(md[m]["overage"] for m in MONTHS_PRE) / len(MONTHS_PRE)
        pre_n = sum(md[m]["nps"] for m in MONTHS_PRE) / len(MONTHS_PRE)
        post_b = sum(md[m]["badge"] for m in MONTHS_POST) / len(MONTHS_POST)
        post_o = sum(md[m]["overage"] for m in MONTHS_POST) / len(MONTHS_POST)
        post_n = sum(md[m]["nps"] for m in MONTHS_POST) / len(MONTHS_POST)

        v_idx = VERTICALS.index(o["vert"])
        v_dums = [1.0 if v_idx == k else 0.0 for k in range(1, 5)]
        xp = [
            1.0,
            o["pre_growth_pct"],
            (o["init_seats"] - 11.0) / 5.0,
            (o["tenure"] - 16.0) / 10.0,
            pre_b,
            pre_o / 500.0,
            pre_n / 50.0,
            1.0 if o["suite_type"] == "PRIVATE_SUITE" else 0.0,
            float(hub_by_id[o["hub_id"]]["hub_tier"]),
        ] + v_dums
        Y_rev.append(post_r - pre_r)
        Y_exp.append(100.0 * (post_s - pre_s) / max(pre_s, 1.0))
        D_t.append(float(o["pilot"]))
        X_pre.append(xp)
        X_kitchen.append(xp + [post_b, post_o / 500.0, post_n / 50.0])

        if o["pilot"] == 1:
            em = MONTH_IDX[o["start_m"]]
            pre_ms = MONTH_LIST[em - 3:em]
            post_ms = MONTH_LIST[em:em + 3]
            es_b_pre.append(sum(md[m]["badge"] for m in pre_ms) / 3.0)
            es_b_post.append(sum(md[m]["badge"] for m in post_ms) / 3.0)
            es_o_pre.append(sum(md[m]["overage"] for m in pre_ms) / 3.0)
            es_o_post.append(sum(md[m]["overage"] for m in post_ms) / 3.0)
            es_n_pre.append(sum(md[m]["nps"] for m in pre_ms) / 3.0)
            es_n_post.append(sum(md[m]["nps"] for m in post_ms) / 3.0)

    idx_t = [i for i, d in enumerate(D_t) if d > 0.5]
    idx_c = [i for i, d in enumerate(D_t) if d < 0.5]

    def _dr_aipw(X_mat, y_vec):
        b_ps = _fit_logit(X_mat, D_t, l2=2e-2)
        p_dim = len(X_mat[0])
        ps = [min(0.95, max(0.05, _sigmoid(sum(b_ps[j] * row[j] for j in range(p_dim))))) for row in X_mat]
        b_c = _ols([X_mat[i] for i in idx_c], [y_vec[i] for i in idx_c], l2=1e-3)
        mu0 = [sum(b_c[j] * row[j] for j in range(p_dim)) for row in X_mat]
        t_term = sum(y_vec[i] - mu0[i] for i in idx_t) / len(idx_t)
        w_c = [ps[i] / (1.0 - ps[i]) for i in idx_c]
        c_term = sum(wc * (y_vec[i] - mu0[i]) for wc, i in zip(w_c, idx_c)) / sum(w_c)
        return t_term - c_term

    f2a = _dr_aipw(X_pre, Y_rev)
    f2b = _dr_aipw(X_pre, Y_exp)
    kitchen_att_rev = _ols([[D_t[i]] + X_kitchen[i] for i in range(len(D_t))], Y_rev, l2=1e-4)[0]

    q_rev_uplift_k = [0.0] * 8
    q_exp_seats = [0.0] * 8
    cum_enr_seats = 0.0
    for q in range(8):
        new_seats = q_ren_billed[q] * FLEXPLUS_ADOPTION_SHARE
        cum_enr_seats += new_seats
        q_rev_uplift_k[q] = cum_enr_seats * f2a * 3.0 / 1000.0
        q_exp_seats[q] = new_seats * max(0.0, f2b / 100.0)
    f2c = sum(q_rev_uplift_k)

    # ------------------------------------------------------------------
    # 3. Boolean coverage coalescing clump inversion on shared drop-in pods
    # ------------------------------------------------------------------
    episodes = _open_table(source, "pod_occupancy_episodes_2025_2026.csv")
    # Track active pod-days observed per hub x day_type, plus starts & occupied hours per (hub, dt, block)
    active_pod_days = {hid: set() for hid in hub_by_id}
    active_pod_days_dt = {(hid, dt): set() for hid in hub_by_id for dt in (0, 1)}
    starts_hdb = {(hid, dt, b): 0.0 for hid in hub_by_id for dt in (0, 1) for b in range(3)}
    occ_hdb = {(hid, dt, b): 0.0 for hid in hub_by_id for dt in (0, 1) for b in range(3)}
    pk_dur_sum, pk_ep_cnt = 0.0, 0.0
    sh_dur_sum, sh_ep_cnt = 0.0, 0.0
    block_edges = [(0.0, 2.0), (2.0, 7.0), (7.0, 10.0)]

    for ep in episodes:
        hid = ep["hub_id"].strip()
        pid = ep["pod_id"].strip()
        d_str = ep["workday_date"].strip()
        wd = datetime.date.fromisoformat(d_str).weekday()
        dt = 1 if wd in (1, 2, 3) else 0
        s_hr = _parse_hrs_after_8am(ep["start_time"])
        e_hr = _parse_hrs_after_8am(ep["end_time"])
        dur_hr = max(0.0, e_hr - s_hr)

        active_pod_days[hid].add((pid, d_str))
        active_pod_days_dt[(hid, dt)].add((pid, d_str))
        blk = 0 if s_hr < 2.0 else (1 if s_hr < 7.0 else 2)
        starts_hdb[(hid, dt, blk)] += 1.0
        for bi, (lo, hi) in enumerate(block_edges):
            ov = min(e_hr, hi) - max(s_hr, lo)
            if ov > 0.0:
                occ_hdb[(hid, dt, bi)] += ov
        if dt == 1 and blk == 1:
            pk_dur_sum += dur_hr
            pk_ep_cnt += 1.0
        elif dt == 0 and blk in (0, 2):
            sh_dur_sum += dur_hr
            sh_ep_cnt += 1.0

    hub_ann_visits = {}
    tier1_peak_lams = []
    for hid, h in hub_by_id.items():
        tot_pod_days = h["pods"] * h["workdays"]
        obs_pd = len(active_pod_days[hid])
        avail_frac = obs_pd / float(tot_pod_days)
        v_obs = 0.0
        for dt in (0, 1):
            n_pd_dt = len(active_pod_days_dt[(hid, dt)])
            for bi, (lo, hi) in enumerate(block_edges):
                t_open = n_pd_dt * (hi - lo)
                t_occ = occ_hdb[(hid, dt, bi)]
                nst = starts_hdb[(hid, dt, bi)]
                lam = nst / max(t_open - t_occ, 1e-6)
                v_obs += lam * t_open
                if dt == 1 and bi == 1 and h["hub_tier"] == 1:
                    tier1_peak_lams.append(lam)
        hub_ann_visits[hid] = v_obs / avail_frac

    f3a = sum(hub_ann_visits.values()) / 1000.0
    f3b = sum(tier1_peak_lams) / len(tier1_peak_lams)
    f3c = sum(hub_ann_visits.values()) * POD_NET_CONTRIB_PER_VISIT / 1000.0

    q_pod_contrib_k = [0.0] * 8
    for q in range(8):
        q_pod_contrib_k[q] = (
            sum(hub_ann_visits[hid] / 4.0 for hid, h in hub_by_id.items() if q >= h["pod_wave"])
            * POD_NET_CONTRIB_PER_VISIT / 1000.0
        )

    # ------------------------------------------------------------------
    # 4. Assemble quarterly cumulative payback trajectory
    # ------------------------------------------------------------------
    cum_bay_mo, cum_exp_mo, cum_cf = 0.0, 0.0, 0.0
    trajectory = []
    payback_quarter = "Beyond FY2028"
    for q in range(8):
        cum_bay_mo += q_bay_overhead_mo_k[q]
        cum_exp_mo += q_exp_seats[q] * q_eff_cost_per_seat_mo[q] / 1000.0
        lease_q = (cum_bay_mo + cum_exp_mo) * 3.0
        cf_q = q_rev_uplift_k[q] - lease_q + q_pod_contrib_k[q]
        cum_cf += cf_q
        q_lbl = ALL_QUARTERS[q].replace("_", " ")
        if payback_quarter == "Beyond FY2028" and cum_cf >= enterprise_capex_k:
            payback_quarter = q_lbl
        trajectory.append({
            "quarter": q_lbl,
            "flexplus_rev_k": q_rev_uplift_k[q],
            "lease_drag_k": lease_q,
            "pod_contrib_k": q_pod_contrib_k[q],
            "net_cf_k": cf_q,
            "cum_cf_k": cum_cf,
        })

    return {
        "payback_quarter": payback_quarter,
        "enterprise_capex_k": enterprise_capex_k,
        "F1a": f1a, "F1b": f1b, "F1c": f1c,
        "F2a": f2a, "F2b": f2b, "F2c": f2c,
        "F3a": f3a, "F3b": f3b, "F3c": f3c,
        "conservation_gap_pct": conservation_gap_pct,
        "hub_fe_slope": slope_fe,
        "kitchen_att_rev": kitchen_att_rev,
        "es_badge_jump_pp": 100.0 * (sum(es_b_post) / len(es_b_post) - sum(es_b_pre) / len(es_b_pre)),
        "es_overage_jump_gbp": sum(es_o_post) / len(es_o_post) - sum(es_o_pre) / len(es_o_pre),
        "es_nps_jump_pts": sum(es_n_post) / len(es_n_post) - sum(es_n_pre) / len(es_n_pre),
        "obs_pk_dur_min": 60.0 * pk_dur_sum / max(pk_ep_cnt, 1.0),
        "solo_dur_min": 60.0 * sh_dur_sum / max(sh_ep_cnt, 1.0),
        "trajectory": trajectory,
    }


def main():
    parser = argparse.ArgumentParser(description="Bramley Flex FY2027-FY2028 Flex-Plus Payback Model")
    parser.add_argument("--source", default="target", help="Path to target/ folder or target.zip")
    args = parser.parse_args()
    res = run_model(args.source)

    assert abs(res["enterprise_capex_k"] - 1645.0) < 1e-6, "Capex schedule mismatch"
    assert res["payback_quarter"] == "Q1 FY2028", f"Unexpected payback quarter: {res['payback_quarter']}"
    assert res["conservation_gap_pct"] < 0.5, "Floorplate conservation check failed"

    print("Bramley Flex Ltd -- FY2027-FY2028 Flex-Plus Payback Summary")
    print(f"Payback Quarter: {res['payback_quarter']} (Upfront Capex: GBP {res['enterprise_capex_k']:,.1f}k)")
    print(f"Step 1 (Floorplate): {res['F1a']:,.1f} physical desks | {res['F1b']:.3f}x ratio | GBP {res['F1c']:,.1f}k/yr bay-slack lease")
    print(f"Step 2 (Pilot Lift): +GBP {res['F2a']:.2f}/seat-mo | +{res['F2b']:.2f} pp 12m exp | GBP {res['F2c']:,.1f}k 2-yr gross sub rev")
    print(f"Step 3 (Pod Demand): {res['F3a']:.2f}k visits/yr | {res['F3b']:.3f} Tier-1 peak /pod-hr | GBP {res['F3c']:,.1f}k/yr contrib")
    print("\nQuarterly Cumulative Cash-Flow Trajectory (GBP k):")
    print(f"{'Quarter':<10} {'Rev Uplift':>12} {'Lease Drag':>12} {'Pod Contrib':>12} {'Net CF':>12} {'Cumulative':>12}")
    for row in res["trajectory"]:
        print(
            f"{row['quarter']:<10} {row['flexplus_rev_k']:>12,.1f} {row['lease_drag_k']:>12,.1f} "
            f"{row['pod_contrib_k']:>12,.1f} {row['net_cf_k']:>12,.1f} {row['cum_cf_k']:>12,.1f}"
        )


if __name__ == "__main__":
    main()
