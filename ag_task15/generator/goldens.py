#!/usr/bin/env python3
"""ag_task15/generator/goldens.py -- Build golden deliverables (XLSX + standalone PY) and golden.zip.

Deliverables matching ag_task15/prompt.txt:
  1. bramley_flexplus_payback_model.xlsx  (live-formula 6-tab commercial finance & analytics workbook)
  2. bramley_flexplus_payback_sizing.py   (standalone reproducible Python stdlib sizing script)
"""
import datetime
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import postprocess  # noqa: E402
import openpyxl  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")

XLSX_NAME = "bramley_flexplus_payback_model.xlsx"
PY_NAME = "bramley_flexplus_payback_sizing.py"


def _build_standalone_script(out_path, figures):
    """Write standalone reproducible Python stdlib script regenerating all figures directly from target/."""
    script_body = f'''#!/usr/bin/env python3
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
MONTHS_PRE = {{"2024-07", "2024-08", "2024-09", "2024-10", "2024-11"}}
MONTHS_POST = {{"2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"}}
MONTHS_LAG1 = {{"2026-04", "2026-05", "2026-06", "2026-07", "2026-08", "2026-09"}}
MONTH_LIST = [
    "2024-05", "2024-06", "2024-07", "2024-08", "2024-09", "2024-10",
    "2024-11", "2024-12", "2025-01", "2025-02", "2025-03", "2025-04",
    "2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
    "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10",
]
MONTH_IDX = {{m: i for i, m in enumerate(MONTH_LIST)}}


def _open_table(source, filename, delimiter=","):
    if os.path.isdir(source):
        with open(os.path.join(source, filename), "r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter=delimiter))
    with zipfile.ZipFile(source, "r") as zf:
        matches = [n for n in zf.namelist() if n.endswith("/" + filename) or n == filename]
        if not matches:
            raise FileNotFoundError(f"{{filename}} not found in {{source}}")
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
    hubs = _open_table(source, "hub_property_lease_schedule.tsv", delimiter="\\t")
    hub_by_id = {{}}
    hub_idx_map = {{}}
    for hi, row in enumerate(hubs):
        hid = row["hub_id"].strip()
        bay_sqft = float(row["structural_bay_sqft"])
        desk_sqft = float(row["desk_density_sqft"])
        bay_desks = int(round(bay_sqft / desk_sqft))
        hub_by_id[hid] = {{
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
        }}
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
    exact_by_hm = {{}}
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
    seats_by_om = {{(r["org_id"].strip(), r["billing_month"].strip()): float(r["billed_seats"]) for r in contracts}}

    by_org = {{}}
    for r in ops_rows:
        cohort = r["lease_cohort"].strip().upper()
        if cohort not in ("PILOT_FLEX_ELIGIBLE", "SCHEDULED_RENEWAL"):
            continue
        oid = r["org_id"].strip()
        m_str = r["month"].strip()
        ent = by_org.setdefault(oid, {{
            "hub_id": r["hub_id"].strip(),
            "vert": r["vertical"].strip(),
            "suite_type": r["suite_type"].strip().upper(),
            "tenure": float(r["tenure_months"]),
            "init_seats": float(r["init_seats_may2024"]),
            "pilot": 1 if r["flex_plus_pilot_status"].strip().upper() == "ENROLLED" else 0,
            "start_m": r["flex_plus_start_month"].strip(),
            "pre_growth_pct": float(r["pre_growth_6m_pct"]),
            "months": {{}},
        }})
        if m_str == "2024-05":
            ent["tenure"] = float(r["tenure_months"])
        ent["months"][m_str] = {{
            "badge": float(r["monthly_tue_thu_badge_rate"]),
            "overage": float(r["meeting_room_overage_gbp"]),
            "nps": float(r["account_nps_pulse"]),
            "rev": float(r["monthly_net_rev_per_base_seat_gbp"]),
            "seats": seats_by_om[(oid, m_str)],
        }}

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
    active_pod_days = {{hid: set() for hid in hub_by_id}}
    active_pod_days_dt = {{(hid, dt): set() for hid in hub_by_id for dt in (0, 1)}}
    starts_hdb = {{(hid, dt, b): 0.0 for hid in hub_by_id for dt in (0, 1) for b in range(3)}}
    occ_hdb = {{(hid, dt, b): 0.0 for hid in hub_by_id for dt in (0, 1) for b in range(3)}}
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

    hub_ann_visits = {{}}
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
        trajectory.append({{
            "quarter": q_lbl,
            "flexplus_rev_k": q_rev_uplift_k[q],
            "lease_drag_k": lease_q,
            "pod_contrib_k": q_pod_contrib_k[q],
            "net_cf_k": cf_q,
            "cum_cf_k": cum_cf,
        }})

    return {{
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
    }}


def main():
    parser = argparse.ArgumentParser(description="Bramley Flex FY2027-FY2028 Flex-Plus Payback Model")
    parser.add_argument("--source", default="target", help="Path to target/ folder or target.zip")
    args = parser.parse_args()
    res = run_model(args.source)

    assert abs(res["enterprise_capex_k"] - 1645.0) < 1e-6, "Capex schedule mismatch"
    assert res["payback_quarter"] == "Q1 FY2028", f"Unexpected payback quarter: {{res['payback_quarter']}}"
    assert res["conservation_gap_pct"] < 0.5, "Floorplate conservation check failed"

    print("Bramley Flex Ltd -- FY2027-FY2028 Flex-Plus Payback Summary")
    print(f"Payback Quarter: {{res['payback_quarter']}} (Upfront Capex: GBP {{res['enterprise_capex_k']:,.1f}}k)")
    print(f"Step 1 (Floorplate): {{res['F1a']:,.1f}} physical desks | {{res['F1b']:.3f}}x ratio | GBP {{res['F1c']:,.1f}}k/yr bay-slack lease")
    print(f"Step 2 (Pilot Lift): +GBP {{res['F2a']:.2f}}/seat-mo | +{{res['F2b']:.2f}} pp 12m exp | GBP {{res['F2c']:,.1f}}k 2-yr gross sub rev")
    print(f"Step 3 (Pod Demand): {{res['F3a']:.2f}}k visits/yr | {{res['F3b']:.3f}} Tier-1 peak /pod-hr | GBP {{res['F3c']:,.1f}}k/yr contrib")
    print("\\nQuarterly Cumulative Cash-Flow Trajectory (GBP k):")
    print(f"{{'Quarter':<10}} {{'Rev Uplift':>12}} {{'Lease Drag':>12}} {{'Pod Contrib':>12}} {{'Net CF':>12}} {{'Cumulative':>12}}")
    for row in res["trajectory"]:
        print(
            f"{{row['quarter']:<10}} {{row['flexplus_rev_k']:>12,.1f}} {{row['lease_drag_k']:>12,.1f}} "
            f"{{row['pod_contrib_k']:>12,.1f}} {{row['net_cf_k']:>12,.1f}} {{row['cum_cf_k']:>12,.1f}}"
        )


if __name__ == "__main__":
    main()
'''
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(script_body)


def _style_header(ws, row_idx, max_col):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _apply_thin_borders(ws, min_r, max_r, min_c, max_c):
    thin = Side(style="thin", color="D0D7DE")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r in range(min_r, max_r + 1):
        for c in range(min_c, max_c + 1):
            ws.cell(row=r, column=c).border = bdr


def _autosize(ws, min_w=12, max_w=40):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        longest = 0
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            if val.startswith("="):
                longest = max(longest, 14)
            else:
                longest = max(longest, len(val))
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, longest + 3))


def _build_workbook(out_path, figures):
    """Build bramley_flexplus_payback_model.xlsx with 6 domain-native live-formula tabs."""
    wb = openpyxl.Workbook()

    title_font = Font(name="Calibri", size=14, bold=True, color="1B365D")
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    call_font = Font(name="Calibri", size=11, bold=True, color="065F46")
    call_fill = PatternFill("solid", fgColor="ECFDF5")
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    norm_font = Font(name="Calibri", size=10, color="111827")
    total_fill = PatternFill("solid", fgColor="F1F5F9")
    warn_fill = PatternFill("solid", fgColor="FEF3C7")

    # ------------------------------------------------------------------
    # Tab 1: Payback Trajectory (opens with 1-sentence recommendation & live quarterly model)
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Payback Trajectory"
    ws1.views.sheetView[0].showGridLines = True

    ws1["A1"] = "Bramley Flex Ltd - FY2027-FY2028 Flex-Plus & Drop-In Pod Capital Payback Model"
    ws1["A1"].font = title_font
    ws1["A2"] = f"Commercial Planning Cut-Off: {figures['as_of']}  |  Currency: GBP thousands (ex-VAT)  |  16 UK Hubs"
    ws1["A2"].font = sub_font

    ws1["A4"] = (
        "Recommendation: Bramley Flex recovers its GBP 1,645.0k upfront buildout outlay in Q1 FY2028, "
        "rejecting earlier Q4 FY2027 recovery and Beyond FY2028 deferral."
    )
    ws1["A4"].font = call_font
    ws1["A4"].fill = call_fill
    ws1.merge_cells("A4:I4")
    ws1.row_dimensions[4].height = 24

    # KPI summary linked cleanly to supporting sheets
    ws1["A6"] = "Enterprise Capital Payback Summary"
    ws1["A6"].font = bold_font
    kpi_headers = ["Metric", "Value", "Units / Basis", "Source Tab"]
    for c, h in enumerate(kpi_headers, 1):
        ws1.cell(row=7, column=c, value=h)
    _style_header(ws1, 7, 4)

    kpis = [
        ("Upfront Enterprise Buildout Outlay", "='Hub Capex Schedule'!F20", "GBP k (ex-VAT)", "Hub Capex Schedule"),
        ("Payback Quarter (First Quarter >= Capex)", '=INDEX(A18:A25,MATCH("RECOVERED",I18:I25,0))', "Fiscal Quarter", "Payback Trajectory"),
        ("Cumulative Net Cash Flow at Q4 FY2027", "=H21", "GBP k (< Capex)", "Payback Trajectory"),
        ("Cumulative Net Cash Flow at Q1 FY2028", "=H22", "GBP k (>= Capex)", "Payback Trajectory"),
        ("Reconciled Renewing Physical Desks", "='Floorplate Reconciliation'!C23", f"Physical desks ({figures['n_renewing']} renewals)", "Floorplate Reconciliation"),
        ("Renewing Physical-to-Billed Desk Ratio", "='Floorplate Reconciliation'!D23", "Physical / Billed", "Floorplate Reconciliation"),
        ("Annualized Bay-Slack Lease Overhead", "='Floorplate Reconciliation'!E23", "GBP k / yr", "Floorplate Reconciliation"),
        ("Flex-Plus Causal Monthly Revenue Lift", "='Flex-Plus Pilot Lift'!B7", "GBP / baseline seat-mo", "Flex-Plus Pilot Lift"),
        ("Annualized True Drop-In Pod Visits", "='Drop-In Pod Demand'!E22", "Thousand visits / yr", "Drop-In Pod Demand"),
    ]
    kpi_fmts = ["#,##0.0", "@", "#,##0.0", "#,##0.0", "#,##0.0", "0.000", "#,##0.0", "#,##0.00", "#,##0.00"]
    for idx, (m, fml, u, src) in enumerate(kpis):
        r = 8 + idx
        ws1.cell(row=r, column=1, value=m).font = norm_font
        vc = ws1.cell(row=r, column=2, value=fml)
        vc.font = bold_font
        vc.number_format = kpi_fmts[idx]
        ws1.cell(row=r, column=3, value=u).font = norm_font
        ws1.cell(row=r, column=4, value=src).font = sub_font
    _apply_thin_borders(ws1, 7, 16, 1, 4)

    # Quarterly Payback Table (Rows 17-26)
    q_headers = [
        "Quarter", "Active Enrolled Seats", "Flex-Plus Rev Uplift (GBP k)",
        "Bay-Slack Lease Drag (GBP k)", "Expansion Lease Drag (GBP k)",
        "Pod Net Contrib (GBP k)", "Quarterly Net CF (GBP k)",
        "Cumulative Net CF (GBP k)", "Capex Recovery Status",
    ]
    for c, h in enumerate(q_headers, 1):
        ws1.cell(row=17, column=c, value=h)
    _style_header(ws1, 17, 9)

    for qi, qrow in enumerate(figures["quarterly_schedule"]):
        r = 18 + qi
        ws1.cell(row=r, column=1, value=qrow["quarter"].replace("_", " ")).font = bold_font
        ws1.cell(row=r, column=2, value=qrow["active_enrolled_seats"]).number_format = "#,##0.0"
        ws1.cell(row=r, column=3, value=qrow["flexplus_rev_uplift_gbpk"]).number_format = "#,##0.0"
        ws1.cell(row=r, column=4, value=qrow["bay_overhead_lease_gbpk"]).number_format = "#,##0.0"
        ws1.cell(row=r, column=5, value=qrow["expansion_seat_lease_gbpk"]).number_format = "#,##0.0"
        ws1.cell(row=r, column=6, value=qrow["pod_contrib_gbpk"]).number_format = "#,##0.0"
        ws1.cell(row=r, column=7, value=f"=C{r}-D{r}-E{r}+F{r}").number_format = "#,##0.0"
        ws1.cell(row=r, column=8, value=f"=G{r}" if qi == 0 else f"=H{r-1}+G{r}").number_format = "#,##0.0"
        ws1.cell(row=r, column=9, value=f'=IF(H{r}>=$B$8,"RECOVERED","UNRECOVERED")')
        if qrow["quarter"] == "Q1_FY2028":
            for cc in range(1, 10):
                ws1.cell(row=r, column=cc).fill = call_fill
                ws1.cell(row=r, column=cc).font = call_font

    ws1.cell(row=26, column=1, value="2-Year Total").font = bold_font
    ws1.cell(row=26, column=2, value="=B25").number_format = "#,##0.0"
    for col_i, col_l in [(3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G")]:
        c_tot = ws1.cell(row=26, column=col_i, value=f"=SUM({col_l}18:{col_l}25)")
        c_tot.number_format = "#,##0.0"
        c_tot.font = bold_font
    ws1.cell(row=26, column=8, value="=H25").number_format = "#,##0.0"
    ws1.cell(row=26, column=9, value="=I25")
    for cc in range(1, 10):
        ws1.cell(row=26, column=cc).fill = total_fill
        ws1.cell(row=26, column=cc).font = bold_font
    _apply_thin_borders(ws1, 17, 26, 1, 9)
    ws1.freeze_panes = "A18"

    # ------------------------------------------------------------------
    # Tab 2: Floorplate Reconciliation (Step 1)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Floorplate Reconciliation")
    ws2["A1"] = f"Account-Level Structural Bay-Module Floorplate Reconciliation ({figures['n_renewing']} Renewing Accounts)"
    ws2["A1"].font = title_font
    ws2["A2"] = (
        f"Physical bay conservation across {figures['n_audit_rows']} historical surveyor audits: "
        f"{figures['s1_conservation_gap_pct']:.2f}% net network gap (vs Hub-FE linear slope {figures['s1_hub_fe_slope']:.3f}x, "
        f"R^2 = {figures['s1_hub_fe_r2']:.4f})."
    )
    ws2["A2"].font = sub_font

    # Build hub-level renewal reconciliation table directly from core world
    world = core.build_bramley_enterprise(core.PRIMARY_SEED)
    renewing = [o for o in world["orgs"] if o["lease_cohort"] == "SCHEDULED_RENEWAL"]

    hdr2 = [
        "Hub ID", "Hub Name", "Reconciled Physical Desks", "Phys/Billed Ratio",
        "Annual Bay-Slack Lease (GBP k)", "Renewing Accounts", "Private Suites",
        "Coworking Flex", "Billed Seats (Oct 2026)", "Bay Module (Desks)",
        "Landlord Cost (GBP/desk-mo)",
    ]
    for c, h in enumerate(hdr2, 1):
        ws2.cell(row=6, column=c, value=h)
    _style_header(ws2, 6, 11)

    for hi, h in enumerate(core.HUB_SCHEDULE):
        r = 7 + hi
        M = h["bay_sqft"] // h["desk_sqft"]
        h_ren = [o for o in renewing if o["hub_idx"] == hi]
        n_priv = sum(1 for o in h_ren if o["suite_type"] == "PRIVATE_SUITE")
        n_flex = len(h_ren) - n_priv
        b_sum = sum(float(o["current_seats"]) for o in h_ren)
        p_sum = sum((math.ceil(o["current_seats"] / M) * M if o["suite_type"] == "PRIVATE_SUITE" else float(o["current_seats"])) for o in h_ren)
        ws2.cell(row=r, column=1, value=h["hub_id"])
        ws2.cell(row=r, column=2, value=h["name"])
        ws2.cell(row=r, column=3, value=p_sum).number_format = "#,##0.0"
        ws2.cell(row=r, column=4, value=f"=C{r}/I{r}").number_format = "0.000"
        ws2.cell(row=r, column=5, value=f"=(C{r}-I{r})*K{r}*12/1000").number_format = "#,##0.0"
        ws2.cell(row=r, column=6, value=len(h_ren)).number_format = "#,##0"
        ws2.cell(row=r, column=7, value=n_priv).number_format = "#,##0"
        ws2.cell(row=r, column=8, value=n_flex).number_format = "#,##0"
        ws2.cell(row=r, column=9, value=b_sum).number_format = "#,##0"
        ws2.cell(row=r, column=10, value=M).number_format = "#,##0"
        ws2.cell(row=r, column=11, value=h["landlord_cost"]).number_format = "#,##0.00"

    r_tot2 = 23
    ws2.cell(row=r_tot2, column=1, value="TOTAL")
    ws2.cell(row=r_tot2, column=2, value="All 16 UK Hubs")
    ws2.cell(row=r_tot2, column=3, value="=SUM(C7:C22)").number_format = "#,##0.0"
    ws2.cell(row=r_tot2, column=4, value="=C23/I23").number_format = "0.000"
    ws2.cell(row=r_tot2, column=5, value="=SUM(E7:E22)").number_format = "#,##0.0"
    ws2.cell(row=r_tot2, column=6, value="=SUM(F7:F22)").number_format = "#,##0"
    ws2.cell(row=r_tot2, column=7, value="=SUM(G7:G22)").number_format = "#,##0"
    ws2.cell(row=r_tot2, column=8, value="=SUM(H7:H22)").number_format = "#,##0"
    ws2.cell(row=r_tot2, column=9, value="=SUM(I7:I22)").number_format = "#,##0"
    ws2.cell(row=r_tot2, column=10, value="=AVERAGE(J7:J22)").number_format = "0.0"
    ws2.cell(row=r_tot2, column=11, value="=AVERAGE(K7:K22)").number_format = "#,##0.00"
    for cc in range(1, 12):
        ws2.cell(row=r_tot2, column=cc).fill = total_fill
        ws2.cell(row=r_tot2, column=cc).font = bold_font
    _apply_thin_borders(ws2, 6, 23, 1, 11)

    # Comparison vs aggregate shortcuts
    ws2["A26"] = "Comparison Against Aggregate Floorplate Scaling Shortcuts"
    ws2["A26"].font = bold_font
    for c, h in enumerate(["Basis", "Physical Desks", "Ratio", "Annual Bay-Slack (GBP k)", "Implied Payback Quarter"], 1):
        ws2.cell(row=27, column=c, value=h)
    _style_header(ws2, 27, 5)
    comp2 = [
        ("Account-Level Discrete Bay Reconciliation (Selected)", "=C23", "=D23", "=E23", "Q1 FY2028"),
        (f"Historical Pooled Hub Ratio ({figures['hurried']['s1_hist_ratio']:.3f}x)", figures["hurried"]["s1_hist_ratio_desks"], figures["hurried"]["s1_hist_ratio"], figures["hurried"]["s1_hist_excess_lease_gbpk"], figures["hurried"]["s1_drop_call"].replace("_", " ")),
        (f"Hub-FE Linear Desk Slope ({figures['s1_hub_fe_slope']:.3f}x, R^2={figures['s1_hub_fe_r2']:.4f})", figures["hurried"]["s1_fe_slope_desks"], figures["s1_hub_fe_slope"], figures["hurried"]["s1_fe_slope_excess_lease_gbpk"], "Q4 FY2027"),
        ("All Accounts Rounded Including Coworking Flex", figures["hurried"]["s1_ofs_all_rounded_desks"], figures["hurried"]["s1_ofs_all_rounded_ratio"], figures["hurried"]["s1_ofs_all_rounded_excess_gbpk"], figures["hurried"]["s1_ofs_call"].replace("_", " ")),
    ]
    for i, row_v in enumerate(comp2):
        rr = 28 + i
        for cc, vv in enumerate(row_v, 1):
            cell = ws2.cell(row=rr, column=cc, value=vv)
            if cc in (2, 4):
                cell.number_format = "#,##0.0"
            elif cc == 3:
                cell.number_format = "0.000"
    _apply_thin_borders(ws2, 27, 31, 1, 5)
    ws2.freeze_panes = "A7"

    # ------------------------------------------------------------------
    # Tab 3: Flex-Plus Pilot Lift (Step 2)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Flex-Plus Pilot Lift")
    ws3["A1"] = f"Longitudinal Causal Attribution of Flex-Plus Subscription Uplift ({figures['n_flex_eligible']} Flex-Eligible Accounts)"
    ws3["A1"].font = title_font
    ws3["A2"] = (
        f"Sample: {figures['n_pilot']} pilot adopters vs {figures['n_renewing']} scheduled renewals "
        f"(excluding {figures['n_anchors']} locked post-2028 anchor leases, {figures['n_exited']} prior exited "
        f"accounts, and {figures['n_new_signup']} post-2024 signups)."
    )
    ws3["A2"].font = sub_font

    for c, h in enumerate(["Primary Causal Parameter", "Estimate", "Band (3% / Variant Spread)", "Units"], 1):
        ws3.cell(row=6, column=c, value=h)
    _style_header(ws3, 6, 4)
    p3_rows = [
        ("Monthly Net Subscription Revenue Lift (Pre-Enrollment DR-DiD)", figures["F2a"], f"{figures['bands']['F2a'][0]:.2f} to {figures['bands']['F2a'][1]:.2f}", "GBP / baseline seat-mo"),
        ("12-Month Corporate Seat Expansion Lift (Pre-Enrollment DR-DiD)", figures["F2b"], f"{figures['bands']['F2b'][0]:.2f} to {figures['bands']['F2b'][1]:.2f}", "percentage points"),
        ("Cumulative 2-Year Gross Flex-Plus Subscription Revenue", figures["F2c"], f"{figures['bands']['F2c'][0]:,.1f} to {figures['bands']['F2c'][1]:,.1f}", "GBP k (Q1 2027-Q4 2028)"),
    ]
    for i, (lbl, val, bnd, unit) in enumerate(p3_rows):
        rr = 7 + i
        ws3.cell(row=rr, column=1, value=lbl).font = bold_font
        vc = ws3.cell(row=rr, column=2, value=val)
        vc.font = bold_font
        vc.number_format = "#,##0.00" if i < 2 else "#,##0.0"
        ws3.cell(row=rr, column=3, value=bnd)
        ws3.cell(row=rr, column=4, value=unit)
    _apply_thin_borders(ws3, 6, 9, 1, 4)

    ws3["A12"] = "Enrollment-Month Event-Study Shifts (3 Months Post vs 3 Months Pre Enrollment, Pilot Accounts)"
    ws3["A12"].font = bold_font
    for c, h in enumerate(["Operational Telemetry Metric", "Shift at Enrollment (k=0)", "Units", "Causal Role"], 1):
        ws3.cell(row=13, column=c, value=h)
    _style_header(ws3, 13, 4)
    es_rows = [
        ("Monthly Tue-Thu Badge Utilization", figures["s2_es_badge_jump_pp"], "percentage points", "Post-enrollment descendant (exclude post-period)"),
        ("Monthly Meeting-Room Overage Billing", figures["s2_es_overage_jump_gbp"], "GBP / account-mo", "Post-enrollment descendant (exclude post-period)"),
        ("Account NPS Pulse Rating", figures["s2_es_nps_jump_pts"], "NPS points", "Post-enrollment descendant (exclude post-period)"),
    ]
    for i, (m_n, val, u, role) in enumerate(es_rows):
        rr = 14 + i
        ws3.cell(row=rr, column=1, value=m_n)
        c2 = ws3.cell(row=rr, column=2, value=val)
        c2.number_format = "+0.00;-0.00;0.00" if i != 1 else "+#,##0.0;-#,##0.0;0.0"
        ws3.cell(row=rr, column=3, value=u)
        ws3.cell(row=rr, column=4, value=role)
    _apply_thin_borders(ws3, 13, 16, 1, 4)

    ws3["A19"] = "Specification Comparison (Pre-Enrollment Causal Family vs Biased Routes)"
    ws3["A19"].font = bold_font
    for c, h in enumerate(["Specification", "Rev Lift (GBP/seat-mo)", "12m Exp Lift (pp)", "2-Yr Gross Rev (GBP k)", "Implied Payback Quarter"], 1):
        ws3.cell(row=20, column=c, value=h)
    _style_header(ws3, 20, 5)
    sp3 = [
        ("Pre-Enrollment Doubly-Robust DiD (ATT, Selected)", "=B7", "=B8", "=B9", "Q1 FY2028"),
        ("Pre-Enrollment OLS-DiD", figures["valid_routes"]["s2_pre_ols_did"]["F2a"], figures["valid_routes"]["s2_pre_ols_did"]["F2b"], figures["valid_routes"]["s2_pre_ols_did"]["F2c"], "Q1 FY2028"),
        ("Pre-Enrollment Hajek IPW (ATT)", figures["valid_routes"]["s2_pre_ipw_hajek"]["F2a"], figures["valid_routes"]["s2_pre_ipw_hajek"]["F2b"], figures["valid_routes"]["s2_pre_ipw_hajek"]["F2c"], "Q1 FY2028"),
        ("Callaway-Sant'Anna Early/Late Cohorts (ATT)", figures["valid_routes"]["s2_callaway_santanna"]["F2a"], figures["valid_routes"]["s2_callaway_santanna"]["F2b"], figures["valid_routes"]["s2_callaway_santanna"]["F2c"], "Q1 FY2028"),
        ("Pre-Enrollment AIPW (ATE)", figures["valid_routes"]["s2_pre_aipw_ate"]["F2a"], figures["valid_routes"]["s2_pre_aipw_ate"]["F2b"], figures["valid_routes"]["s2_pre_aipw_ate"]["F2c"], "Q1 FY2028"),
        ("Pre-Enrollment Doubly-Robust (ATU on Renewals)", figures["valid_routes"]["s2_pre_dr_atu"]["F2a"], figures["valid_routes"]["s2_pre_dr_atu"]["F2b"], figures["valid_routes"]["s2_pre_dr_atu"]["F2c"], "Q1 FY2028"),
        ("Unadjusted Pilot DiD (Selection-Biased High)", figures["hurried"]["s2_unadj_did_att_rev"], figures["hurried"]["s2_unadj_did_att_exp"], figures["hurried"]["s2_unadj_did_2yr_rev"], "Q4 FY2027"),
        (f"Kitchen-Sink Concurrent TWFE (R^2={figures['s2_kitchen_r2']:.4f})", figures["hurried"]["s2_kitchen_twfe_att_rev"], figures["hurried"]["s2_kitchen_twfe_att_exp"], figures["hurried"]["s2_kitchen_twfe_2yr_rev"], "Beyond FY2028"),
        ("Kitchen-Sink Concurrent DR/AIPW", figures["hurried"]["s2_kitchen_dr_att_rev"], figures["hurried"]["s2_kitchen_dr_att_exp"], figures["hurried"]["s2_kitchen_dr_2yr_rev"], "Beyond FY2028"),
        ("1-Month Lagged Operational Controls", figures["hurried"]["s2_lag1_att_rev"], figures["hurried"]["s2_lag1_att_exp"], figures["hurried"]["s2_lag1_2yr_rev"], "Beyond FY2028"),
    ]
    for i, rv in enumerate(sp3):
        rr = 21 + i
        for cc, vv in enumerate(rv, 1):
            cell = ws3.cell(row=rr, column=cc, value=vv)
            if cc in (2, 3):
                cell.number_format = "#,##0.00"
            elif cc == 4:
                cell.number_format = "#,##0.0"
            if i >= 6:
                cell.fill = warn_fill
    _apply_thin_borders(ws3, 20, 30, 1, 5)
    ws3.freeze_panes = "A7"

    # ------------------------------------------------------------------
    # Tab 4: Drop-In Pod Demand (Step 3)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Drop-In Pod Demand")
    ws4["A1"] = "Shared Drop-In Collaboration Pod Demand & Occupancy Inversion (16 UK Hubs, 64 Pods)"
    ws4["A1"].font = title_font
    ws4["A2"] = (
        f"Midday Peak Tue-Thu (10:00-15:00) Mean Episode Duration: {figures['s3_obs_pk_dur_min']:.1f} min observed "
        f"vs {figures['s3_pred_pk_dur_min']:.1f} min inverted ({figures['s3_pred_pk_dur_err_min']:.2f} min error), "
        f"compared with {figures['s3_solo_dur_min']:.1f} min quiet-shoulder episode duration (deconvolved solo mu_hat = {figures['s3_deconv_mu_min']:.1f} min)."
    )
    ws4["A2"].font = sub_font

    hdr4 = [
        "Hub ID", "Hub Name", "Pods", "Launch Wave", "Annualized Visits (k)",
        "Annual Pod Contrib (GBP k)", "Quarterly Run-Rate (GBP k)",
        "Open Workdays", "Sensor Availability", "Raw Episodes (Ann.)",
        "Occupied Pod-Hours (Ann.)",
    ]
    for c, h in enumerate(hdr4, 1):
        ws4.cell(row=6, column=c, value=h)
    _style_header(ws4, 6, 11)

    for hi, hp in enumerate(figures["hub_pod_summary"]):
        r = 7 + hi
        ws4.cell(row=r, column=1, value=hp["hub_id"])
        ws4.cell(row=r, column=2, value=hp["hub_name"])
        ws4.cell(row=r, column=3, value=hp["pods"]).number_format = "#,##0"
        ws4.cell(row=r, column=4, value=f"Wave {hp['pod_wave'] + 1} ({'Q1 2027' if hp['pod_wave'] == 0 else 'Q2 2027'})")
        ws4.cell(row=r, column=5, value=hp["bool_visits_ann"] / 1000.0).number_format = "#,##0.00"
        ws4.cell(row=r, column=6, value=f"=E{r}*{core.POD_NET_CONTRIB_PER_VISIT:.2f}").number_format = "#,##0.0"
        ws4.cell(row=r, column=7, value=f"=F{r}/4").number_format = "#,##0.0"
        ws4.cell(row=r, column=8, value=hp["workdays"]).number_format = "#,##0"
        ws4.cell(row=r, column=9, value=hp["avail_frac"]).number_format = "0.00%"
        ws4.cell(row=r, column=10, value=hp["raw_episodes_ann"]).number_format = "#,##0.0"
        ws4.cell(row=r, column=11, value=hp["occ_hours_ann"]).number_format = "#,##0.0"

    r_tot4 = 23
    ws4.cell(row=r_tot4 - 1, column=1)  # row 22 is last hub (7+15=22)
    ws4.cell(row=r_tot4, column=1, value="TOTAL")
    ws4.cell(row=r_tot4, column=2, value="All 16 UK Hubs")
    ws4.cell(row=r_tot4, column=3, value="=SUM(C7:C22)").number_format = "#,##0"
    ws4.cell(row=r_tot4, column=4, value="Wave 1 (10) / Wave 2 (6)")
    ws4.cell(row=r_tot4, column=5, value="=SUM(E7:E22)").number_format = "#,##0.00"
    ws4.cell(row=r_tot4, column=6, value="=SUM(F7:F22)").number_format = "#,##0.0"
    ws4.cell(row=r_tot4, column=7, value="=SUM(G7:G22)").number_format = "#,##0.0"
    ws4.cell(row=r_tot4, column=8, value="=AVERAGE(H7:H22)").number_format = "0.0"
    ws4.cell(row=r_tot4, column=9, value="=AVERAGE(I7:I22)").number_format = "0.00%"
    ws4.cell(row=r_tot4, column=10, value="=SUM(J7:J22)").number_format = "#,##0.0"
    ws4.cell(row=r_tot4, column=11, value="=SUM(K7:K22)").number_format = "#,##0.0"
    for cc in range(1, 12):
        ws4.cell(row=r_tot4, column=cc).fill = total_fill
        ws4.cell(row=r_tot4, column=cc).font = bold_font
    _apply_thin_borders(ws4, 6, 23, 1, 11)
    # Fix Tab 1 link to row 23 on Drop-In Pod Demand!
    ws1["B16"] = "='Drop-In Pod Demand'!E23"

    ws4["A26"] = "Pod Volume Method Comparison & Midday Duration Check"
    ws4["A26"].font = bold_font
    for c, h in enumerate(["Method", "Annual Visits (k)", "Annual Contrib (GBP k)", "Predicted Peak Dur (min)", "Implied Payback"], 1):
        ws4.cell(row=27, column=c, value=h)
    _style_header(ws4, 27, 5)
    c4_rows = [
        ("Time-Stratified Vacant-Gap Inversion (Selected)", "=E23", "=F23", figures["s3_pred_pk_dur_min"], "Q1 FY2028"),
        ("1-Hour Bin Vacant-Gap Inversion", figures["valid_routes"]["s3_hourly_bins"]["F3a"], figures["valid_routes"]["s3_hourly_bins"]["F3c"], figures["s3_pred_pk_dur_min"], "Q1 FY2028"),
        (f"Log-Vacancy Moment Inversion (-ln(1-u)/mu_hat, mu_hat={figures['s3_deconv_mu_min']:.1f} min)", figures["valid_routes"]["s3_log_vacancy_moment"]["F3a"], figures["valid_routes"]["s3_log_vacancy_moment"]["F3c"], figures["s3_pred_pk_dur_min"], "Q1 FY2028"),
        ("Raw PIR Episode Counts (Ignores Overlap)", figures["hurried"]["s3_raw_visits_k"], figures["hurried"]["s3_raw_contrib_gbpk"], figures["s3_raw_pred_pk_dur_min"], "Beyond FY2028"),
        ("Occupied Hours / Solo Visit Duration (Linear)", figures["hurried"]["s3_occ_div_dur_visits_k"], figures["hurried"]["s3_occ_div_dur_contrib_gbpk"], figures["s3_occ_pred_pk_dur_min"], "Beyond FY2028"),
    ]
    for i, rv in enumerate(c4_rows):
        rr = 28 + i
        for cc, vv in enumerate(rv, 1):
            cell = ws4.cell(row=rr, column=cc, value=vv)
            if cc == 2:
                cell.number_format = "#,##0.00"
            elif cc in (3, 4):
                cell.number_format = "#,##0.0"
            if i >= 3:
                cell.fill = warn_fill
    _apply_thin_borders(ws4, 27, 32, 1, 5)
    ws4.freeze_panes = "A7"

    # ------------------------------------------------------------------
    # Tab 5: Hub Capex Schedule
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Hub Capex Schedule")
    ws5["A1"] = "Single Enterprise Upfront Buildout Capital Outlay Schedule (GBP 1,645.0k)"
    ws5["A1"].font = title_font
    hdr5 = ["Hub ID", "Hub Name", "Launch Wave", "Pod Count", "Hub Refit Capex (GBP k)", "Pod Hardware Capex (GBP k)", "Total Hub Capex (GBP k)"]
    for c, h in enumerate(hdr5, 1):
        ws5.cell(row=3, column=c, value=h)
    _style_header(ws5, 3, 7)

    for hi, h in enumerate(core.HUB_SCHEDULE):
        r = 4 + hi
        ws5.cell(row=r, column=1, value=h["hub_id"])
        ws5.cell(row=r, column=2, value=h["name"])
        ws5.cell(row=r, column=3, value=f"Wave {h['pod_wave'] + 1}")
        ws5.cell(row=r, column=4, value=h["pods"]).number_format = "#,##0"
        ws5.cell(row=r, column=5, value=h["refit_capex_k"]).number_format = "#,##0.0"
        ws5.cell(row=r, column=6, value=f"=D{r}*{core.POD_HARDWARE_CAPEX_K:.1f}").number_format = "#,##0.0"
        ws5.cell(row=r, column=7, value=f"=E{r}+F{r}").number_format = "#,##0.0"

    # Row 20: Central Billing & Portal Launch? Wait: rows 4..19 are 16 hubs -> row 20 = Portal Launch, row 21 = Grand Total!
    ws5.cell(row=20, column=1, value="CENTRAL")
    ws5.cell(row=20, column=2, value="Billing & Member Portal Launch")
    ws5.cell(row=20, column=3, value="Enterprise")
    ws5.cell(row=20, column=4, value=0).number_format = "#,##0"
    ws5.cell(row=20, column=5, value=core.PORTAL_ROLLOUT_CAPEX_K).number_format = "#,##0.0"
    ws5.cell(row=20, column=6, value=0.0).number_format = "#,##0.0"
    ws5.cell(row=20, column=7, value="=E20+F20").number_format = "#,##0.0"

    ws5.cell(row=21, column=1, value="TOTAL")
    ws5.cell(row=21, column=2, value="Total Enterprise Upfront Outlay")
    ws5.cell(row=21, column=3, value="16 Hubs + Central")
    ws5.cell(row=21, column=4, value="=SUM(D4:D19)").number_format = "#,##0"
    ws5.cell(row=21, column=5, value="=SUM(E4:E20)").number_format = "#,##0.0"
    ws5.cell(row=21, column=6, value="=SUM(F4:F20)").number_format = "#,##0.0"
    ws5.cell(row=21, column=7, value="=SUM(G4:G20)").number_format = "#,##0.0"
    for cc in range(1, 8):
        ws5.cell(row=21, column=cc).fill = total_fill
        ws5.cell(row=21, column=cc).font = bold_font
    _apply_thin_borders(ws5, 3, 21, 1, 7)
    # Point Tab 1 B8 directly to G21 on Hub Capex Schedule!
    ws1["B8"] = "='Hub Capex Schedule'!G21"
    ws5.freeze_panes = "A4"

    # ------------------------------------------------------------------
    # Tab 6: Notes & Definitions
    # ------------------------------------------------------------------
    ws6 = wb.create_sheet("Notes & Definitions")
    ws6["A1"] = "Bramley Flex Ltd - Planning Definitions, Scope, and Exclusions"
    ws6["A1"].font = title_font
    notes = [
        ("As-Of Date", "31 October 2026 (2026-10-31); FY2027 begins 1 January 2027, FY2028 ends 31 December 2028."),
        ("Currency & Tax Basis", "All monetary figures in GBP (thousands unless noted), excluding UK VAT."),
        ("Payback Quarter Rule", "First fiscal quarter in Q1 FY2027-Q4 FY2028 where undiscounted cumulative net incremental cash flow >= GBP 1,645.0k."),
        ("Addressable Rollout Cohort", f"{figures['n_renewing']} scheduled FY2027-FY2028 non-pilot renewing corporate accounts ({figures['adoption_share_pct']:.1f}% budgeted Flex-Plus adoption share); {figures['n_anchors']} locked post-2028 anchor leases, {figures['n_pilot']} existing 2024-2026 pilot accounts, {figures['n_exited']} prior exited accounts, and {figures['n_new_signup']} post-2024 new signups are excluded from incremental conversion."),
        ("Floorplate Reconciliation", "Private suites occupy indivisible whole structural bays ceil(billed_seats / M_h) * M_h where M_h = structural_bay_sqft / desk_density_sqft from hub_property_lease_schedule.tsv; open-plan coworking flex occupies 1.0x desks."),
        ("Pilot Causal Identification", f"Flex-Plus monthly net revenue and 12-month expansion lifts are estimated on the {figures['n_flex_eligible']} flex-eligible accounts using strictly pre-enrollment covariates (May-Nov 2024 growth, May 2024 seats and tenure, and Jul-Nov 2024 pre-pilot badge, overage, and NPS averages), excluding post-enrollment operational outcomes that shift discontinuously at enrollment."),
        ("Drop-In Pod Demand", "Annualized distinct visits across 64 shared 6-seat pods are inverted from ceiling PIR vacant-time hazards across intraday blocks and weekday types, adjusted for ~2.5% sensor maintenance outages, and monetized at GBP 8.40 net contribution/visit across Wave-1 (Q1 2027) and Wave-2 (Q2 2027) hubs."),
        ("Excluded Non-Operating Files", "Hub pantry roaster orders, community networking events, and local art wall gallery rotations do not enter programme economics."),
    ]
    for c, h in enumerate(["Topic", "Definition / Basis"], 1):
        ws6.cell(row=3, column=c, value=h)
    _style_header(ws6, 3, 2)
    for idx, (k, v) in enumerate(notes):
        rr = 4 + idx
        ws6.cell(row=rr, column=1, value=k).font = bold_font
        c2 = ws6.cell(row=rr, column=2, value=v)
        c2.font = norm_font
        c2.alignment = Alignment(wrap_text=True)
    _apply_thin_borders(ws6, 3, 3 + len(notes), 1, 2)
    ws6.column_dimensions["A"].width = 28
    ws6.column_dimensions["B"].width = 105

    for ws in (ws1, ws2, ws3, ws4, ws5):
        _autosize(ws)

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Phoebe Hargreaves",
        last_by="Imogen Aldridge",
        created="2026-11-02T09:18:00Z",
        modified="2026-11-03T14:46:00Z",
        title="Bramley Flex FY2027-FY2028 Flex-Plus Payback Model",
        excel=True,
        company="Bramley Flex Ltd",
    )


def build_goldens(out_dir=None):
    base_dir = os.path.abspath(out_dir) if out_dir else TASK_DIR
    figures_path = os.path.join(base_dir, "generator", "figures.json")
    golden_dir = os.path.join(base_dir, "golden")
    golden_zip = os.path.join(base_dir, "golden.zip")

    if not os.path.exists(figures_path):
        raise FileNotFoundError(f"Missing {figures_path}; run pack.py first.")
    with open(figures_path, "r", encoding="utf-8") as f:
        figures = json.load(f)

    if os.path.exists(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir, exist_ok=True)

    xlsx_path = os.path.join(golden_dir, XLSX_NAME)
    py_path = os.path.join(golden_dir, PY_NAME)

    _build_workbook(xlsx_path, figures)
    _build_standalone_script(py_path, figures)

    stamps = {
        XLSX_NAME: datetime.datetime(2026, 11, 3, 14, 46, 12, tzinfo=datetime.timezone.utc),
        PY_NAME: datetime.datetime(2026, 11, 2, 17, 24, 38, tzinfo=datetime.timezone.utc),
    }
    for fname, dt_s in stamps.items():
        fp = os.path.join(golden_dir, fname)
        ts = dt_s.timestamp()
        os.utime(fp, (ts, ts))

    postprocess.zip_folder(golden_dir, golden_zip, zone="Europe/London")
    print(
        f"GOLDENS BUILT: {XLSX_NAME} ({os.path.getsize(xlsx_path):,} B), "
        f"{PY_NAME} ({os.path.getsize(py_path):,} B) | golden.zip={os.path.getsize(golden_zip):,} B"
    )


if __name__ == "__main__":
    build_goldens()
