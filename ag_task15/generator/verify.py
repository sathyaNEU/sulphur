#!/usr/bin/env python3
"""ag_task15/generator/verify.py -- Independent zero-shared-code verifier reading ONLY ag_task15/target/ and ag_task15/golden/.

Imports nothing from core.py or build.py. Independently parses every shipped archive (PDF, XLSX, CSV, SQLite, NDJSON),
recomputes all three independent steps and the combined FY2027 tier valuation from scratch, and verifies agreement with
both golden deliverables and generator/figures.json.
"""
import csv
import datetime as dt
import json
import math
import sqlite3
import sys
from pathlib import Path

import numpy as np
import openpyxl
from pypdf import PdfReader
from scipy import optimize, stats

TASK_DIR = Path(__file__).resolve().parent.parent
TARGET = TASK_DIR / "target"
GOLDEN = TASK_DIR / "golden"


def solve_step1(target: Path):
    wb = openpyxl.load_workbook(str(target / "fy2027_package_tiers_and_arr_book.xlsx"), data_only=True)
    book = {}
    for row in wb["FY2027_Renewal_Book"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            book[str(row[0])] = (str(row[2]), float(row[6]) / 1000.0)

    by_ws = {wid: [] for wid in book}
    with open(target / "seat_metering_weekly_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            wid = r["workspace_id"]
            if r["util_ratio"] != "":
                val = float(r["util_ratio"]) * 100.0
            else:
                val = float(r["active_seat_pct"])
            by_ws[wid].append(val)

    wids = sorted(book.keys())
    seg = np.array([1 if book[w][0] == "Enterprise" else 0 for w in wids])
    arr_k = np.array([book[w][1] for w in wids])
    n_obs = np.array([len(by_ws[w]) for w in wids], dtype=float)
    y_bar = np.array([np.mean(by_ws[w]) for w in wids], dtype=float)
    ss_w = sum(sum((x - y_bar[i]) ** 2 for x in by_ws[wids[i]]) for i in range(len(wids)))
    df_w = int(np.sum(n_obs) - len(wids))

    def nll_reml(p):
        t2, s2 = math.exp(p[0]), math.exp(p[1])
        ll = -0.5 * (df_w * math.log(s2) + ss_w / s2)
        for g in (0, 1):
            m = seg == g
            vi = t2 + s2 / n_obs[m]
            wi = 1.0 / vi
            mg = np.sum(wi * y_bar[m]) / np.sum(wi)
            ll += -0.5 * (np.sum(np.log(vi)) + np.sum(wi * (y_bar[m] - mg) ** 2) + math.log(np.sum(wi)))
        return -ll

    opt = optimize.minimize(nll_reml, [math.log(60.0), math.log(220.0)], method="BFGS")
    tau2, sig2 = math.exp(opt.x[0]), math.exp(opt.x[1])
    mu = np.zeros(len(wids))
    for g in (0, 1):
        m = seg == g
        wi = 1.0 / (tau2 + sig2 / n_obs[m])
        mu[m] = np.sum(wi * y_bar[m]) / np.sum(wi)
    sig2_i = sig2 / n_obs
    B = tau2 / (tau2 + sig2_i)
    post_m = B * y_bar + (1.0 - B) * mu
    post_v = B * sig2_i
    p_below = stats.norm.cdf((55.0 - post_m) / np.sqrt(post_v))
    return {
        "n_breach": float(np.sum(p_below)),
        "arr_breach_k": float(np.sum(arr_k * p_below)),
        "n_breach_mm": float(np.sum(p_below[seg == 0])),
    }


def solve_step2(target: Path):
    conn = sqlite3.connect(str(target / "billing_renewal_outcomes.db"))
    ren = {r[0]: (r[1], float(r[2]) / 1000.0, int(r[3]))
           for r in conn.execute("SELECT billing_workspace_id, segment, contract_arr_usd, renewed_12m FROM workspace_renewals")}
    crm = {r[0]: (float(r[1]), int(r[2]), float(r[3]), int(r[4]))
           for r in conn.execute("SELECT billing_workspace_id, prior_30d_logins, support_tickets_90d, exec_sponsor_score, account_tenure_months FROM account_crm_snapshots")}
    conn.close()

    rows = list(csv.DictReader(open(target / "savedesk_queue_attempts_2024_2026.csv", encoding="utf-8")))
    ovf_dates = {r["queue_date"] for r in rows if r["disposition_code"] == "SHIFT_OVERFLOW_UNWORKED"}
    ovf_rows = [r for r in rows if r["queue_date"] in ovf_dates]

    def iv_subset(sub_rows, include_seg=True):
        days = sorted({r["queue_date"] for r in sub_rows})
        dmap = {d: i for i, d in enumerate(days)}
        n = len(sub_rows)
        y = np.zeros(n)
        d_tr = np.zeros(n)
        z_in = np.zeros(n)
        day_i = np.zeros(n, dtype=int)
        X_cols = []
        for k, r in enumerate(sub_rows):
            wid = r["crm_workspace_key"].upper().replace("_", "-")
            seg_s, arr_k, rv = ren[wid]
            lg, tx, sp, tn = crm[wid]
            y[k] = rv
            d_tr[k] = 1.0 if r["disposition_code"] == "CONTACTED_RESCUE_COMPLETE" else 0.0
            z_in[k] = 0.0 if r["disposition_code"] == "SHIFT_OVERFLOW_UNWORKED" else 1.0
            day_i[k] = dmap[r["queue_date"]]
            row_x = [lg, tx, sp, tn, math.log(arr_k)]
            if include_seg:
                row_x.append(1.0 if seg_s == "Enterprise" else 0.0)
            X_cols.append(row_x)
        X = np.array(X_cols)
        cnt = np.bincount(day_i, minlength=len(days)).astype(float)

        def dm(v):
            return v - (np.bincount(day_i, weights=v, minlength=len(days)) / cnt)[day_i]

        yd, dd, zd = dm(y), dm(d_tr), dm(z_in)
        Xd = np.column_stack([dm(X[:, j]) for j in range(X.shape[1])])
        yd -= Xd @ np.linalg.lstsq(Xd, yd, rcond=None)[0]
        dd -= Xd @ np.linalg.lstsq(Xd, dd, rcond=None)[0]
        zd -= Xd @ np.linalg.lstsq(Xd, zd, rcond=None)[0]
        return 100.0 * float(np.dot(zd, yd) / np.dot(zd, dd))

    mm_rows = [r for r in ovf_rows if ren[r["crm_workspace_key"].upper().replace("_", "-")][0] == "Mid-Market"]
    ent_rows = [r for r in ovf_rows if ren[r["crm_workspace_key"].upper().replace("_", "-")][0] == "Enterprise"]
    return {
        "late_all_pp": iv_subset(ovf_rows, include_seg=True),
        "late_mm_pp": iv_subset(mm_rows, include_seg=False),
        "late_ent_pp": iv_subset(ent_rows, include_seg=False),
    }


def solve_step3(target: Path):
    raw = {}
    dates_s, accts_s = set(), set()
    with open(target / "workspace_telemetry_daily_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            dates_s.add(r["telemetry_date"])
            accts_s.add(r["account_id"])
            raw[(r["account_id"], r["telemetry_date"])] = float(r["workflow_engagement_index"])
    dates = sorted(dates_s)
    accts = sorted(accts_s)
    di = {d: i for i, d in enumerate(dates)}
    ai = {a: i for i, a in enumerate(accts)}
    n_a, T = len(accts), len(dates)

    X = np.zeros((n_a, T))
    for (a, d), v in raw.items():
        X[ai[a], di[d]] = v

    M = np.zeros((n_a, T))
    S = np.zeros((n_a, T))
    F = np.zeros((n_a, T), dtype=bool)
    with open(target / "alert_engine_audit_2026.ndjson", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            a = rec["account_id"].upper().replace("_", "-")
            d = dt.datetime.fromtimestamp(rec["ts_ms"] / 1000.0, tz=dt.timezone.utc).strftime("%Y-%m-%d")
            M[ai[a], di[d]] = float(rec["logged_baseline_mean"]) if rec["logged_baseline_mean"] is not None else 0.0
            S[ai[a], di[d]] = float(rec["logged_baseline_sd"]) if rec["logged_baseline_sd"] is not None else 0.0
            F[ai[a], di[d]] = bool(rec["alert_fired"])

    unflg = ~F[:, 20:-1]
    dm = M[:, 21:] - M[:, 20:-1]
    dx = X[:, 20:-1] - M[:, 20:-1]
    am = float(np.dot(dx[unflg], dm[unflg]) / np.dot(dx[unflg], dx[unflg]))
    V = S ** 2
    dv = V[:, 21:] - V[:, 20:-1]
    dz2 = (dx ** 2) - V[:, 20:-1]
    unc = unflg & (S[:, 20:-1] > 2.2) & (S[:, 21:] > 2.2)
    av = float(np.dot(dz2[unc], dv[unc]) / np.dot(dz2[unc], dz2[unc]))

    spirals = []
    with open(target / "severe_churn_incidents_2026.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            spirals.append((ai[r["account_id"]], di[r["onset_date"]], di[r["collapse_date"]]))

    wb = openpyxl.load_workbook(str(target / "fy2027_package_tiers_and_arr_book.xlsx"), data_only=True)
    tiers = {}
    for row in wb["Package_Tiers"].iter_rows(min_row=2, values_only=True):
        if row[0]:
            tiers[str(row[0])] = (float(row[2]), float(row[3]), float(row[4]) / 1000.0)

    caps = {}
    for tk, (tau, _, _) in tiers.items():
        m = np.mean(X[:, :20], axis=1)
        v = np.maximum(4.0, np.var(X[:, :20], axis=1, ddof=1))
        al = np.zeros((n_a, T), dtype=bool)
        for t in range(20, T):
            s = np.sqrt(v)
            flg = ((X[:, t] - m) / s) <= -tau
            al[:, t] = flg
            u = ~flg
            diff = X[:, t] - m
            m = np.where(u, m + am * diff, m)
            v = np.where(u, np.maximum(4.0, (1.0 - av) * v + av * diff * diff), v)
        hits = sum(1 for a, t0, t1 in spirals if np.any(al[a, t0 : t1 + 1]))
        caps[tk] = 100.0 * hits / len(spirals)
    return caps, tiers


def main():
    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(str(TARGET / "cairndesk_fy27_retention_operating_plan.pdf")).pages)
    assert "55.0%" in pdf_txt and "1.85" in pdf_txt and "Net Economic Value" in pdf_txt

    r1 = solve_step1(TARGET)
    r2 = solve_step2(TARGET)
    caps, tiers = solve_step3(TARGET)

    net = {}
    for tk, (tau, q, cost_k) in tiers.items():
        net[tk] = r1["arr_breach_k"] * (r2["late_all_pp"] / 100.0) * (q * caps[tk] / 100.0) - cost_k
    winner = max(net, key=lambda k: net[k])

    figs = json.loads((TASK_DIR / "generator" / "figures.json").read_text(encoding="utf-8"))
    assert abs(r1["n_breach"] - figs["step1"]["n_breach"]) < 0.02, (r1, figs["step1"])
    assert abs(r1["arr_breach_k"] - figs["step1"]["arr_breach_k"]) < 0.2, (r1, figs["step1"])
    assert abs(r1["n_breach_mm"] - figs["step1"]["n_breach_mm"]) < 0.02, (r1, figs["step1"])
    assert abs(r2["late_all_pp"] - figs["step2"]["late_all_pp"]) < 0.02, (r2, figs["step2"])
    assert abs(r2["late_mm_pp"] - figs["step2"]["late_mm_pp"]) < 0.02, (r2, figs["step2"])
    assert abs(r2["late_ent_pp"] - figs["step2"]["late_ent_pp"]) < 0.02, (r2, figs["step2"])
    for tk in tiers:
        assert abs(caps[tk] - figs["step3"]["capture_pct"][tk]) < 0.02, (tk, caps[tk], figs["step3"]["capture_pct"][tk])
        assert abs(net[tk] - figs["combine"]["golden_net_k"][tk]) < 0.2, (tk, net[tk], figs["combine"]["golden_net_k"][tk])
    assert winner == figs["recommendation_tier"] == "Tier_C", winner

    g_csv = {r["tier_code"]: r for r in csv.DictReader(open(GOLDEN / "cairndesk_fy2027_tier_evaluation.csv", encoding="utf-8"))}
    for tk in tiers:
        assert abs(float(g_csv[tk]["expected_net_surplus_usd_k"]) - net[tk]) < 0.2
        assert abs(float(g_csv[tk]["severe_churn_capture_pct"]) - caps[tk]) < 0.02
    assert g_csv["Tier_C"]["recommended_tier"] == "Yes"

    print("INDEPENDENT VERIFY PASS (zero shared code):")
    print(f"  Step 1: N={r1['n_breach']:.2f}, ARR=${r1['arr_breach_k']:.1f}k, MM={r1['n_breach_mm']:.2f}")
    print(f"  Step 2: LATE_all=+{r2['late_all_pp']:.2f} pp, MM=+{r2['late_mm_pp']:.2f} pp, ENT=+{r2['late_ent_pp']:.2f} pp")
    print(f"  Step 3: Tier_D={caps['Tier_D']:.2f}%, Tier_A={caps['Tier_A']:.2f}%, Tier_B={caps['Tier_B']:.2f}%, Tier_C={caps['Tier_C']:.2f}%, Tier_E={caps['Tier_E']:.2f}%")
    print(f"  Combine: Winner={winner} (+${net[winner]:.1f}k, margin +${net['Tier_C'] - net['Tier_E']:.1f}k over Tier_E)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
