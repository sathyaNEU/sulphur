#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task1 v2 (Nordhavn Systematic Capital A/S).

Reads target/ and golden/ independently (NEVER imports analysis.py or core.py) using alternative
estimators (Step 1: REML EB, Step 2: 2-step Nonlinear GMM, Step 3: Joint piecewise-hinge OLS)
and confirms the exact same 3-Approve / 3-Hold launch call and component band containment.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import openpyxl
from scipy import optimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_JSON = os.path.join(TASK_DIR, "golden", "nsc_sleeve_deployment_manifest_2027.json")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def _pdate(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d)).isoformat()
    return s


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    man = json.load(open(GOLDEN_JSON, encoding="utf-8"))

    xwalk = {}
    with open(os.path.join(TARGET_DIR, "sleeve_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            xwalk[r["legacy_sleeve_code"].strip()] = r["canonical_sleeve_id"].strip()
            xwalk[r["canonical_sleeve_id"].strip()] = r["canonical_sleeve_id"].strip()

    wb = openpyxl.load_workbook(os.path.join(TARGET_DIR, "sleeve_deployment_plan_2027.xlsx"), data_only=True)
    ws = wb["Production_Deployment_2027"]
    hdr = [c.value for c in ws[1]]
    plan = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr, row))
        if rec["status"] == "PROPOSED_2027":
            plan[rec["sleeve_id"]] = rec
    sleeves = sorted(plan.keys())
    assert len(sleeves) == 6

    # Independent Step 1: REML Empirical Bayes
    by_sl = {sl: {} for sl in sleeves}
    with open(os.path.join(TARGET_DIR, "research_backtest_trials_2017_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sl = xwalk[r["sleeve_code"].strip()]
            by_sl[sl].setdefault(r["model_id"].strip(), []).append((r["month_end_date"].strip(), float(r["monthly_gross_active_return_pct"])))
    ind_s1 = {}
    for sl in sleeves:
        mids = sorted(by_sl[sl].keys())
        R = np.column_stack([[v for _, v in sorted(by_sl[sl][m])] for m in mids])
        T, M = R.shape
        ann = 12.0 * R.mean(axis=0)
        ch = int(np.argmax(ann))
        mu_bar = float(ann.mean())
        D = R - R.mean(axis=0, keepdims=True)
        res = D - D.mean(axis=1, keepdims=True)
        vi = (144.0 / T) * np.sum(res ** 2, axis=0) / ((T - 1) * (M - 1) / M)
        r_opt = optimize.minimize_scalar(lambda lt: 0.5 * float(np.sum(np.log(math.exp(lt) + vi) + ((ann - mu_bar) ** 2) / (math.exp(lt) + vi))), bounds=(-12.0, 4.0), method="bounded")
        t2 = math.exp(float(r_opt.x))
        ind_s1[sl] = float(mu_bar + (t2 / (t2 + float(vi[ch]))) * (ann[ch] - mu_bar))

    # Independent Step 2: 2SLS / Nonlinear GMM on external LP flows
    flows = {}
    with open(os.path.join(TARGET_DIR, "fund_capital_flows_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            flows[r["flow_date"].strip()] = abs(float(r["net_flow_eur_m"])) / float(r["fund_nav_eur_m"])
    seen = set()
    sl_i, q_v, adv_v, vol_v, spr_v, is_v, fl_v = [], [], [], [], [], [], []
    smap = {sl: i for i, sl in enumerate(sleeves)}
    with open(os.path.join(TARGET_DIR, "execution_parent_orders_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            oid = r["order_id"].strip()
            if oid in seen:
                continue
            seen.add(oid)
            sl_i.append(smap[xwalk[r["sleeve_code"].strip()]])
            q_v.append(float(r["order_notional_eur"]) / 1e6)
            adv_v.append(float(r["adv_eur"]) / 1e6)
            vol_v.append(float(r["daily_vol_bps"]))
            spr_v.append(float(r["quoted_half_spread_bps"]))
            is_v.append(float(r["realized_is_bps"]))
            fl_v.append(flows[_pdate(r["trade_date"])])
    sl_i, q_v, adv_v, vol_v, spr_v, is_v, fl_v = map(np.array, (sl_i, q_v, adv_v, vol_v, spr_v, is_v, fl_v))
    pov_v = q_v / adv_v
    Z = np.column_stack([spr_v, vol_v * fl_v, vol_v * (fl_v ** 2), vol_v * np.exp(14.0 * fl_v), vol_v * np.exp(24.0 * fl_v), vol_v * fl_v / np.sqrt(adv_v)])
    Zn = Z / (np.std(Z, axis=0) + 1e-12)
    Pinv = np.linalg.pinv(Zn.T @ Zn)

    def gmm_j(dl):
        X = np.column_stack([spr_v, vol_v * (pov_v ** dl)])
        ZX, Zy = Zn.T @ X, Zn.T @ is_v
        th1 = np.linalg.solve(ZX.T @ Pinv @ ZX + 1e-10 * np.eye(2), ZX.T @ Pinv @ Zy)
        e1 = is_v - X @ th1
        W = np.linalg.pinv((Zn * e1[:, None]).T @ (Zn * e1[:, None]))
        th2 = np.linalg.solve(ZX.T @ W @ ZX + 1e-10 * np.eye(2), ZX.T @ W @ Zy)
        m2 = Zn.T @ (is_v - X @ th2)
        return float(m2 @ W @ m2), float(th2[0]), float(th2[1])

    best_dl = float(optimize.minimize_scalar(lambda dl: gmm_j(dl)[0], bounds=(0.35, 0.75), method="bounded").x)
    _, c0_v, Y_v = gmm_j(best_dl)
    ind_s2 = {}
    for sl in sleeves:
        m = sl_i == smap[sl]
        sc = float(plan[sl]["target_aum_eur_m"]) / float(plan[sl]["pilot_aum_eur_m"])
        q27 = q_v[m] * sc
        is27 = c0_v * spr_v[m] + Y_v * vol_v[m] * ((q27 / adv_v[m]) ** best_dl)
        ind_s2[sl] = float(plan[sl]["planned_annual_turnover_2027"]) * float(np.sum(q27 * is27) / np.sum(q27)) / 100.0

    # Independent Step 3: Joint piecewise-hinge total cost
    recalls = {}
    with open(os.path.join(TARGET_DIR, "prime_broker_recall_notices_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            recalls[r["invoice_id"].strip()] = float(r["buyin_cost_eur"])
    seen_i = set()
    u_v, y_v = [], []
    with open(os.path.join(TARGET_DIR, "prime_broker_borrow_invoices_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            iid = r["invoice_id"].strip()
            if iid in seen_i:
                continue
            seen_i.add(iid)
            nt = float(r["short_notional_eur"])
            u_v.append(float(r["market_utilization_pct"]) / 100.0)
            y_v.append(12.0 * (float(r["invoiced_borrow_fee_eur"]) + recalls.get(iid, 0.0)) / nt * 100.0)
    u_v, y_v = np.array(u_v), np.array(y_v)
    X3 = np.column_stack([np.ones_like(u_v), u_v, np.maximum(0.0, u_v - 0.78) ** 1.5])
    b3, _, _, _ = np.linalg.lstsq(X3, y_v, rcond=None)

    avail = {}
    with open(os.path.join(TARGET_DIR, "stock_loan_availability_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            avail[r["ticker"].strip()] = (float(r["lendable_supply_eur_m"]), float(r["market_borrowed_ex_nsc_eur_m"]))
    ind_s3 = {sl: 0.0 for sl in sleeves}
    wsum = {sl: 0.0 for sl in sleeves}
    with open(os.path.join(TARGET_DIR, "target_short_baskets_2027.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sl = r["sleeve_id"].strip()
            lend, mkt = avail[r["ticker"].strip()]
            u27 = (mkt + float(r["target_short_notional_eur_m"])) / lend
            wt = float(r["short_weight"])
            rate = float(b3[0] + b3[1] * u27 + b3[2] * (max(0.0, u27 - 0.78) ** 1.5))
            ind_s3[sl] += wt * rate
            wsum[sl] += wt
    for sl in sleeves:
        ind_s3[sl] /= wsum[sl]

    ind_net = {sl: ind_s1[sl] - ind_s2[sl] - ind_s3[sl] for sl in sleeves}
    ind_app = sorted([sl for sl in sleeves if ind_net[sl] >= 4.50])
    assert ind_app == fig["call_approved"] == sorted(man["approved_sleeves"]), f"Independent call mismatch: {ind_app}"
    for sl in sleeves:
        lo1, hi1 = fig["step_bands"]["S1"][sl]
        lo2, hi2 = fig["step_bands"]["S2"][sl]
        lo3, hi3 = fig["step_bands"]["S3"][sl]
        assert lo1 <= ind_s1[sl] <= hi1, f"Ind S1 outside band on {sl}: {ind_s1[sl]} vs [{lo1},{hi1}]"
        assert lo2 <= ind_s2[sl] <= hi2, f"Ind S2 outside band on {sl}: {ind_s2[sl]} vs [{lo2},{hi2}]"
        assert lo3 <= ind_s3[sl] <= hi3, f"Ind S3 outside band on {sl}: {ind_s3[sl]} vs [{lo3},{hi3}]"

    print(f"VERIFY PASS: independent REML + GMM + hinge-OLS reproduces call {ind_app} and lands 18/18 sleeve metrics inside bands.")


if __name__ == "__main__":
    verify()
