#!/usr/bin/env python3
"""task40/generator/verify.py -- Independent End-to-End Verifier (ZERO imports from build.py or core.py).

Reads ONLY the shipped files in task40/target/ using stdlib + numpy + scipy, recomputes every
Step 1, Step 2, Step 3, and Combine figure independently from scratch, and asserts exact tie-out
against task40/generator/figures.json.
"""
import csv
import datetime as dt
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")


def _sigmoid(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def _transform_features(wh, sso, mr, ud, st, et):
    return np.column_stack([
        (np.log1p(wh) - 1.35) / 0.70,
        sso,
        mr,
        (-ud) / 0.12,
        st,
        (np.log1p(et) - 0.85) / 0.55,
    ])


def main():
    figs = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

    # --- STEP 1: Independent Opening ARR & Bank Closure Reconciliation ---
    hier = {}
    with open(os.path.join(TARGET_DIR, "crm_account_hierarchy_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hier[r["org_id"]] = r

    q4_rec, q4_stub, q4_days = defaultdict(float), defaultdict(float), defaultdict(int)
    with open(os.path.join(TARGET_DIR, "billing_ledger_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["billing_quarter"] != "2026-Q4":
                continue
            oid = r["org_id"]
            if r["line_type"] == "RECURRING_SUBSCRIPTION":
                q4_rec[oid] += float(r["billed_amount_gbp"])
            elif r["line_type"] == "PRORATION_STUB":
                q4_stub[oid] += float(r["billed_amount_gbp"])
                q4_days[oid] = int(r["days_covered"])

    q4_bank = defaultdict(float)
    with open(os.path.join(TARGET_DIR, "bank_ar_settlements_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["billing_quarter"] == "2026-Q4":
                q4_bank[r["org_id"]] += float(r["settled_amount_gbp"])

    active = [oid for oid, r in hier.items() if r["account_status_2026q4"] == "active"]
    shadows = {
        oid for oid in active
        if hier[oid]["is_subsidiary"] == "1"
        and hier[oid]["parent_msa_seat_pool_cap"] != ""
        and q4_bank.get(oid, 0.0) <= 1e-6
    }
    valid_active = [oid for oid in active if oid not in shadows]

    arr_by_org = {}
    for oid in valid_active:
        val = q4_rec[oid] * 4.0
        if q4_days[oid] > 0:
            val += q4_stub[oid] * (365.0 / q4_days[oid])
        arr_by_org[oid] = val

    b0 = sum(arr_by_org.values()) / 1e6
    b0_ent = sum(v for oid, v in arr_by_org.items() if hier[oid]["segment"] == "Enterprise") / 1e6
    strip = sum(q4_rec[oid] * 4.0 for oid in shadows) / 1e6
    assert abs(b0 - figs["step1"]["B0_total"]) < 5e-4, f"B0 mismatch: {b0} vs {figs['step1']['B0_total']}"
    assert abs(b0_ent - figs["step1"]["B0_enterprise"]) < 5e-4, f"B0_ent mismatch: {b0_ent}"
    assert abs(strip - figs["step1"]["overlap_stripped"]) < 5e-4, f"strip mismatch: {strip}"

    # --- STEP 2: Independent Contractual Additions & API Ratchet Replay ---
    prov_arch = defaultdict(list)
    with open(os.path.join(TARGET_DIR, "implementation_provisioning_log_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            prov_arch[r["deployment_arch"]].append((float(r["qtr_queue_depth"]), float(r["provisioning_lag_days"])))
    lag_coef = {}
    for a, pts in prov_arch.items():
        X = np.column_stack([np.ones(len(pts)), [p[0] for p in pts]])
        y = np.array([p[1] for p in pts])
        lag_coef[a] = np.linalg.lstsq(X, y, rcond=None)[0]

    ps_map, bc_map, api_map = {}, {}, {}
    with open(os.path.join(TARGET_DIR, "signed_enterprise_amendments.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec["amendment_type"] == "ps_ssp_carveout":
                ps_map[rec["order_form_id"]] = float(rec["ps_fee_ssp_gbp"])
            elif rec["amendment_type"] == "convenience_break_clause":
                bc_map[rec["order_form_id"]] = rec
            elif rec["amendment_type"] == "api_ratchet_schedule":
                api_map[rec["org_id"]] = rec

    d0 = dt.date(2027, 1, 1)
    q_add = np.zeros(4)
    with open(os.path.join(TARGET_DIR, "crm_order_forms_2024_2027.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ot = r["order_form_type"]
            if ot == "new_logo_fy2027":
                rec_arr = (float(r["headline_tcv_gbp"]) - ps_map.get(r["order_form_id"], 0.0)) / int(r["contract_term_years"])
                abs_d = (dt.date.fromisoformat(r["scheduled_start_date"]) - d0).days
                b_a = lag_coef[r["deployment_arch"]]
                lag = float(b_a[0] + b_a[1] * float(r["projected_qtr_queue_depth"]))
                rq = int(math.floor((abs_d + lag) / 91.0)) + 1
                if 1 <= rq <= 4:
                    q_add[rq - 1] += rec_arr
            elif ot == "scheduled_ramp_fy2027":
                bc = bc_map.get(r["order_form_id"])
                if not (bc and bc["has_90d_break_clause"] and bc["notice_deadline_date"] > "2026-12-31"):
                    q_add[int(r["scheduled_start_quarter"][-1]) - 1] += float(r["scheduled_ramp_arr_gbp"])

    prod_m = defaultdict(lambda: {"2026-10": 0.0, "2026-11": 0.0, "2026-12": 0.0})
    with open(os.path.join(TARGET_DIR, "api_daily_burst_log_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["environment"] == "production":
                oid = r["org_id"]
                cap = float(api_map[oid]["daily_burst_waiver_cap_k"])
                prod_m[oid][r["usage_month"]] += min(float(r["api_calls_k"]), cap)
    for oid, ar in api_map.items():
        if ar["api_schedule_type"] != "COMMIT_RATCHET":
            continue
        prior = float(ar["prior_monthly_floor_k"])
        sust = min(prod_m[oid].values())
        if sust >= 1.15 * prior:
            inc = (max(prior, 0.80 * sust) - prior) * float(ar["unit_rate_gbp_per_k"]) * 12.0
            q_add[int(ar["anniversary_quarter"][-1]) - 1] += inc

    n_cum = np.cumsum(q_add) / 1e6
    for i, q in enumerate(("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")):
        assert abs(n_cum[i] - figs["step2"]["N_gold"][q]) < 5e-4, f"Step 2 mismatch {q}: {n_cum[i]} vs {figs['step2']['N_gold'][q]}"

    # --- STEP 3: Independent Unpartitioned 6-Feature Joint Mixture-Cure MLE ---
    h_term, h_tp, h_tc, h_ren, h_lr = [], [], [], [], []
    h_wh, h_sso, h_mr, h_ud, h_st, h_et = [], [], [], [], [], []
    with open(os.path.join(TARGET_DIR, "subscription_renewals_2024_2026.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ren = int(r["renewed"])
            h_term.append(float(r["contract_term_years"]))
            h_tp.append(float(r["prev_gate_tenure_yrs"]))
            h_tc.append(float(r["gate_tenure_yrs"]))
            h_ren.append(float(ren))
            h_lr.append(math.log(float(r["post_renewal_arr_ratio"])) if ren == 1 else np.nan)
            h_wh.append(float(r["webhook_integrations_cnt"]))
            h_sso.append(float(r["sso_enforced"]))
            h_mr.append(float(r["multi_region"]))
            h_ud.append(float(r["seat_util_6m_delta"]))
            h_st.append(float(r["sponsor_turnover"]))
            h_et.append(float(r["escalated_tickets_qtr"]))

    h_term = np.array(h_term)
    h_tp = np.array(h_tp)
    h_tc = np.array(h_tc)
    h_ren = np.array(h_ren)
    h_lr = np.array(h_lr)
    F_h = _transform_features(np.array(h_wh), np.array(h_sso), np.array(h_mr), np.array(h_ud), np.array(h_st), np.array(h_et))
    rm = h_ren == 1.0

    def nll(th):
        g0, g = th[0], th[1:7]
        b0_p, b = th[7], th[8:14]
        k = math.exp(float(np.clip(th[14], -3.0, 3.0)))
        mu_e, mu_s = th[15], th[16]
        sd_e = math.exp(float(np.clip(th[17], -4.0, 1.5)))
        sd_s = math.exp(float(np.clip(th[18], -4.0, 1.5)))
        pi = np.clip(_sigmoid(g0 + F_h @ g), 1e-7, 1.0 - 1e-7)
        lam = np.exp(np.clip(b0_p + F_h @ b, -6.0, 4.0))
        sp = pi + (1.0 - pi) * np.where(h_tp <= 0.0, 1.0, np.exp(-np.power(np.maximum(lam * h_tp, 1e-12), k)))
        sc = pi + (1.0 - pi) * np.exp(-np.power(np.maximum(lam * h_tc, 1e-12), k))
        pr = np.clip(sc / np.maximum(sp, 1e-12), 1e-9, 1.0 - 1e-9)
        ll_s = np.sum(h_ren * np.log(pr) + (1.0 - h_ren) * np.log(1.0 - pr))
        w = np.clip(pi[rm] / np.maximum(sc[rm], 1e-12), 1e-7, 1.0 - 1e-7)
        se_t, ss_t = sd_e * np.sqrt(h_term[rm]), sd_s * np.sqrt(h_term[rm])
        lp_e = -np.log(se_t) - 0.5 * math.log(2.0 * math.pi) - 0.5 * ((h_lr[rm] - mu_e * h_term[rm]) / se_t) ** 2
        lp_s = -np.log(ss_t) - 0.5 * math.log(2.0 * math.pi) - 0.5 * ((h_lr[rm] - mu_s * h_term[rm]) / ss_t) ** 2
        return -(ll_s + np.sum(np.logaddexp(np.log(w) + lp_e, np.log(1.0 - w) + lp_s)))

    init = np.zeros(19)
    init[0], init[1:4], init[7], init[11:14] = -0.2, [0.7, 0.9, 0.6], -0.75, [0.5, 0.5, 0.3]
    init[14:] = [math.log(1.85), 0.08, -0.15, math.log(0.075), math.log(0.105)]
    th = optimize.minimize(nll, init, method="BFGS", options={"maxiter": 450, "gtol": 1e-5}).x

    ws_q4 = {}
    with open(os.path.join(TARGET_DIR, "workspace_usage_snapshots_2024_2026.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["snapshot_quarter"] == "2026-Q4":
                ws_q4[r["org_id"]] = r

    a_wh, a_sso, a_mr, a_ud, a_st, a_et = [], [], [], [], [], []
    a_term, a_tp, a_tc, a_rq, a_wt = [], [], [], [], []
    for oid in sorted(valid_active):
        w = ws_q4[oid]
        h = hier[oid]
        a_wh.append(float(w["webhook_integrations_cnt"]))
        a_sso.append(float(w["sso_enforced"]))
        a_mr.append(float(w["multi_region"]))
        a_ud.append(float(w["seat_util_6m_delta"]))
        a_st.append(float(w["sponsor_turnover"]))
        a_et.append(float(w["escalated_tickets_qtr"]))
        a_term.append(float(h["contract_term_years"]))
        a_tp.append(float(h["prev_gate_tenure_yrs"]))
        a_tc.append(float(h["next_gate_tenure_yrs"]))
        nq = h["next_renewal_quarter"]
        a_rq.append(int(nq[-1]) if nq.startswith("2027-Q") else 5)
        a_wt.append(arr_by_org[oid])

    Fa = _transform_features(np.array(a_wh), np.array(a_sso), np.array(a_mr), np.array(a_ud), np.array(a_st), np.array(a_et))
    a_term, a_tp, a_tc, a_rq, a_wt = np.array(a_term), np.array(a_tp), np.array(a_tc), np.array(a_rq), np.array(a_wt) / sum(a_wt)
    k = math.exp(float(th[14]))
    pi = _sigmoid(th[0] + Fa @ th[1:7])
    lam = np.exp(th[7] + Fa @ th[8:14])
    sp = pi + (1.0 - pi) * np.where(a_tp <= 0.0, 1.0, np.exp(-np.power(np.maximum(lam * a_tp, 1e-12), k)))
    sc = pi + (1.0 - pi) * np.exp(-np.power(np.maximum(lam * a_tc, 1e-12), k))
    pr = np.clip(sc / np.maximum(sp, 1e-12), 0.0, 1.0)
    wp = np.clip(pi / np.maximum(sc, 1e-12), 0.0, 1.0)
    m_e = np.exp(th[15] * a_term + 0.5 * (math.exp(th[17]) ** 2) * a_term)
    m_s = np.exp(th[16] * a_term + 0.5 * (math.exp(th[18]) ** 2) * a_term)
    exp_m = pr * (wp * m_e + (1.0 - wp) * m_s)

    r_net = [float(np.sum(a_wt * np.where(a_rq <= qn, exp_m, 1.0))) for qn in (1, 2, 3, 4)]
    for i, q in enumerate(("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")):
        assert abs(r_net[i] - figs["step3"]["R_gold"][q]) < 5e-4, f"Step 3 mismatch {q}: {r_net[i]} vs {figs['step3']['R_gold'][q]}"

    arr = [b0 * r_net[i] + n_cum[i] for i in range(4)]
    call = next((q for q, v in zip(("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4"), arr) if v >= 42.0), "No FY2027 Trigger")
    assert call == figs["call"], f"Call mismatch: {call}"
    for i, q in enumerate(("2027-Q1", "2027-Q2", "2027-Q3", "2027-Q4")):
        assert abs(arr[i] - figs["combine"]["ARR_gold"][q]) < 5e-3, f"ARR mismatch {q}: {arr[i]} vs {figs['combine']['ARR_gold'][q]}"

    print(f"VERIFY PASS task40 v2 -> call={call}, B0={b0:.4f}M, N={[round(x, 4) for x in n_cum]}, R={[round(x, 4) for x in r_net]}, ARR={[round(x, 3) for x in arr]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
