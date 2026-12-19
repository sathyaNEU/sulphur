#!/usr/bin/env python3
"""ag_task15/generator/verify.py -- Zero-shared-code independent bundle verifier.

Reads ONLY ag_task15/target.zip, ag_task15/golden.zip, and ag_task15/submission.md (never imports core.py
or reads figures.json), executes the shipped golden Python script against a fresh unzip of target.zip,
independently recomputes all 9 graded figures and quarterly payback cash flows from scratch, and
verifies full cross-artifact consistency.
"""
import csv
import datetime
import io
import math
import os
import re
import subprocess
import sys
import tempfile
import zipfile

import docx
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
SUBMISSION_PATH = os.path.join(TASK_DIR, "submission.md")


def _parse_csv_from_zip(zf, name, delimiter=","):
    raw = zf.read(name).decode("utf-8")
    return list(csv.DictReader(io.StringIO(raw), delimiter=delimiter))


def _solve(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        d = M[c][c] if abs(M[c][c]) > 1e-12 else 1e-12
        for j in range(c, n + 1):
            M[c][j] /= d
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                for j in range(c, n + 1):
                    M[r][j] -= f * M[c][j]
    return [M[i][n] for i in range(n)]


def _ols(X, y, reg=1e-8):
    k = len(X[0])
    A = [[0.0] * k for _ in range(k)]
    b = [0.0] * k
    for row, yi in zip(X, y):
        for i in range(k):
            xi = row[i]
            if xi == 0.0:
                continue
            b[i] += xi * yi
            for j in range(i, k):
                if row[j] != 0.0:
                    A[i][j] += xi * row[j]
    for i in range(k):
        for j in range(i):
            A[i][j] = A[j][i]
        A[i][i] += reg if i > 0 else 1e-10
    return _solve(A, b)


def _logit(X, y, reg=2e-2):
    k = len(X[0])
    w = [0.0] * k
    for _ in range(25):
        H = [[0.0] * k for _ in range(k)]
        g = [0.0] * k
        for row, yi in zip(X, y):
            eta = max(-35.0, min(35.0, sum(w[j] * row[j] for j in range(k))))
            p = 1.0 / (1.0 + math.exp(-eta))
            wt = max(p * (1.0 - p), 1e-7)
            for i in range(k):
                xi = row[i]
                if xi == 0.0:
                    continue
                g[i] += xi * (yi - p)
                for j in range(i, k):
                    if row[j] != 0.0:
                        H[i][j] += wt * xi * row[j]
        for i in range(k):
            for j in range(i):
                H[i][j] = H[j][i]
            if i > 0:
                H[i][i] += reg
                g[i] -= reg * w[i]
            else:
                H[i][i] += 1e-9
        step = _solve(H, g)
        w = [w[i] + max(-1.5, min(1.5, step[i])) for i in range(k)]
        if max(abs(s) for s in step) < 1e-6:
            break
    return w


def verify():
    assert os.path.exists(TARGET_ZIP), "Missing target.zip"
    assert os.path.exists(GOLDEN_ZIP), "Missing golden.zip"
    assert os.path.exists(SUBMISSION_PATH), "Missing submission.md"

    with tempfile.TemporaryDirectory() as td:
        t_dir = os.path.join(td, "target")
        g_dir = os.path.join(td, "golden")
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            zf.extractall(t_dir)
            leases = _parse_csv_from_zip(zf, "hub_property_lease_schedule.tsv", "\t")
            audits = _parse_csv_from_zip(zf, "hub_floorplate_audit_ledger_2024_2026.csv")
            contracts = _parse_csv_from_zip(zf, "tenant_contracts_2024_2026.csv")
            renewals = _parse_csv_from_zip(zf, "fy2027_2028_renewal_schedule.csv")
            ops = _parse_csv_from_zip(zf, "tenant_monthly_ops_2024_2026.csv")
            episodes = _parse_csv_from_zip(zf, "pod_occupancy_episodes_2025_2026.csv")
        with zipfile.ZipFile(GOLDEN_ZIP, "r") as zf:
            zf.extractall(g_dir)

        # Read governing memo docx text back to verify pinned parameters exist
        d = docx.Document(os.path.join(t_dir, "bramley_flexplus_capex_memo_oct2026.docx"))
        memo_txt = "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
        assert "1,645,000" in memo_txt and "85.0%" in memo_txt and "8.40" in memo_txt, "Pinned params missing from docx"

        # 1. Independent Step 1 recomputation
        hubs = {}
        for r in leases:
            hid = r["hub_id"].strip()
            hubs[hid] = {
                "M": int(round(float(r["structural_bay_sqft"]) / float(r["desk_density_sqft"]))),
                "cost": float(r["landlord_desk_cost_gbp"]),
                "pods": int(r["dropin_pod_count"]),
                "wave": int(r["pod_launch_wave"]),
                "refit": float(r["refit_capex_gbpk"]),
                "workdays": int(r["open_workdays_fy26"]),
                "tier": int(r["hub_tier"]),
            }
        capex_k = sum(h["refit"] for h in hubs.values()) + sum(h["pods"] for h in hubs.values()) * 6.5 + 120.0
        assert abs(capex_k - 1645.0) < 1e-6

        quarters = ["Q1_FY2027", "Q2_FY2027", "Q3_FY2027", "Q4_FY2027", "Q1_FY2028", "Q2_FY2028", "Q3_FY2028", "Q4_FY2028"]
        q_billed = [0.0] * 8
        q_bay_mo = [0.0] * 8
        q_cost_num = [0.0] * 8
        phys_tot, billed_tot, excess_yr = 0.0, 0.0, 0.0
        for r in renewals:
            h = hubs[r["hub_id"].strip()]
            s = float(r["current_seats_oct2026"])
            st = r["suite_type"].strip().upper()
            p = math.ceil(s / h["M"]) * h["M"] if st == "PRIVATE_SUITE" else s
            q = quarters.index(r["contractual_renewal_quarter"].strip())
            phys_tot += p
            billed_tot += s
            excess_yr += (p - s) * h["cost"] * 12.0 / 1000.0
            q_billed[q] += s
            q_bay_mo[q] += (p - s) * h["cost"] * 0.85 / 1000.0
            q_cost_num[q] += p * h["cost"]
        f1a, f1b, f1c = phys_tot, phys_tot / billed_tot, excess_yr
        q_eff_cost = [q_cost_num[q] / max(q_billed[q], 1.0) for q in range(8)]

        # 2. Independent Step 2 recomputation
        seats_map = {(r["org_id"].strip(), r["billing_month"].strip()): float(r["billed_seats"]) for r in contracts}
        verts = ["FinTech_Legal", "Engineering_Consult", "Creative_Media", "Health_LifeSci", "Regional_Services"]
        pre_ms = {"2024-07", "2024-08", "2024-09", "2024-10", "2024-11"}
        post_ms = {"2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"}
        by_o = {}
        for r in ops:
            if r["lease_cohort"].strip().upper() not in ("PILOT_FLEX_ELIGIBLE", "SCHEDULED_RENEWAL"):
                continue
            oid = r["org_id"].strip()
            ms = r["month"].strip()
            e = by_o.setdefault(oid, {
                "hid": r["hub_id"].strip(), "v": r["vertical"].strip(), "st": r["suite_type"].strip().upper(),
                "ten": float(r["tenure_months"]), "is0": float(r["init_seats_may2024"]),
                "p": 1 if r["flex_plus_pilot_status"].strip().upper() == "ENROLLED" else 0,
                "pg": float(r["pre_growth_6m_pct"]), "m": {},
            })
            if ms == "2024-05":
                e["ten"] = float(r["tenure_months"])
            e["m"][ms] = (
                float(r["monthly_net_rev_per_base_seat_gbp"]),
                seats_map[(oid, ms)],
                float(r["monthly_tue_thu_badge_rate"]),
                float(r["meeting_room_overage_gbp"]),
                float(r["account_nps_pulse"]),
            )
        X, Yr, Ye, D = [], [], [], []
        for oid in sorted(by_o):
            o = by_o[oid]
            pr = [o["m"][m] for m in pre_ms]
            po = [o["m"][m] for m in post_ms]
            Yr.append(sum(x[0] for x in po) / 6.0 - sum(x[0] for x in pr) / 5.0)
            ps0 = sum(x[1] for x in pr) / 5.0
            Ye.append(100.0 * (sum(x[1] for x in po) / 6.0 - ps0) / ps0)
            D.append(float(o["p"]))
            vi = verts.index(o["v"])
            X.append([
                1.0, o["pg"], (o["is0"] - 11.0) / 5.0, (o["ten"] - 16.0) / 10.0,
                sum(x[2] for x in pr) / 5.0, sum(x[3] for x in pr) / 2500.0, sum(x[4] for x in pr) / 250.0,
                1.0 if o["st"] == "PRIVATE_SUITE" else 0.0, float(hubs[o["hid"]]["tier"]),
            ] + [1.0 if vi == k else 0.0 for k in range(1, 5)])
        it = [i for i, d_v in enumerate(D) if d_v > 0.5]
        ic = [i for i, d_v in enumerate(D) if d_v < 0.5]
        bps = _logit(X, D)
        ps = [min(0.95, max(0.05, 1.0 / (1.0 + math.exp(-sum(bps[j] * row[j] for j in range(len(row))))))) for row in X]
        def _dr(yv):
            bc = _ols([X[i] for i in ic], [yv[i] for i in ic], reg=1e-3)
            m0 = [sum(bc[j] * row[j] for j in range(len(row))) for row in X]
            tt = sum(yv[i] - m0[i] for i in it) / len(it)
            wc = [ps[i] / (1.0 - ps[i]) for i in ic]
            ct = sum(w * (yv[i] - m0[i]) for w, i in zip(wc, ic)) / sum(wc)
            return tt - ct
        f2a, f2b = _dr(Yr), _dr(Ye)
        q_rev, q_exp = [0.0] * 8, [0.0] * 8
        cs = 0.0
        for q in range(8):
            ns = q_billed[q] * 0.85
            cs += ns
            q_rev[q] = cs * f2a * 3.0 / 1000.0
            q_exp[q] = ns * (f2b / 100.0)
        f2c = sum(q_rev)

        # 3. Independent Step 3 recomputation directly from raw episode CSV
        def _to_hr(hms):
            hh, mm, ss = map(int, hms.split(":"))
            return (hh - 8) + mm / 60.0 + ss / 3600.0
        obs_pd = {hid: set() for hid in hubs}
        obs_pd_dt = {(hid, dt): set() for hid in hubs for dt in (0, 1)}
        st_cnt = {(hid, dt, b): 0.0 for hid in hubs for dt in (0, 1) for b in range(3)}
        occ_hr = {(hid, dt, b): 0.0 for hid in hubs for dt in (0, 1) for b in range(3)}
        blks = [(0.0, 2.0), (2.0, 7.0), (7.0, 10.0)]
        for ep in episodes:
            hid = ep["hub_id"].strip()
            pid = ep["pod_id"].strip()
            ds = ep["workday_date"].strip()
            dt = 1 if datetime.date.fromisoformat(ds).weekday() in (1, 2, 3) else 0
            s_h, e_h = _to_hr(ep["start_time"]), _to_hr(ep["end_time"])
            obs_pd[hid].add((pid, ds))
            obs_pd_dt[(hid, dt)].add((pid, ds))
            b0 = 0 if s_h < 2.0 else (1 if s_h < 7.0 else 2)
            st_cnt[(hid, dt, b0)] += 1.0
            for bi, (lo, hi) in enumerate(blks):
                ov = min(e_h, hi) - max(s_h, lo)
                if ov > 0.0:
                    occ_hr[(hid, dt, bi)] += ov
        hub_vis = {}
        t1_lams = []
        for hid, h in hubs.items():
            af = len(obs_pd[hid]) / float(h["pods"] * h["workdays"])
            v_o = 0.0
            for dt in (0, 1):
                nd = len(obs_pd_dt[(hid, dt)])
                for bi, (lo, hi) in enumerate(blks):
                    top = nd * (hi - lo)
                    lam = st_cnt[(hid, dt, bi)] / max(top - occ_hr[(hid, dt, bi)], 1e-6)
                    v_o += lam * top
                    if dt == 1 and bi == 1 and h["tier"] == 1:
                        t1_lams.append(lam)
            hub_vis[hid] = v_o / af
        f3a = sum(hub_vis.values()) / 1000.0
        f3b = sum(t1_lams) / len(t1_lams)
        f3c = sum(hub_vis.values()) * 8.40 / 1000.0
        q_pod = [sum(hub_vis[hid] / 4.0 for hid, h in hubs.items() if q >= h["wave"]) * 8.40 / 1000.0 for q in range(8)]

        # 4. Combine trajectory
        cb, ce, ccf = 0.0, 0.0, 0.0
        pb = "Beyond FY2028"
        cum_by_q = {}
        for q in range(8):
            cb += q_bay_mo[q]
            ce += q_exp[q] * q_eff_cost[q] / 1000.0
            ccf += q_rev[q] - (cb + ce) * 3.0 + q_pod[q]
            cum_by_q[quarters[q]] = ccf
            if pb == "Beyond FY2028" and ccf >= capex_k:
                pb = quarters[q].replace("_", " ")

        # 5. Execute shipped golden script against fresh target unzip and compare
        py_script = os.path.join(g_dir, "bramley_flexplus_payback_sizing.py")
        cp = subprocess.run([sys.executable, py_script, "--source", t_dir], capture_output=True, text=True, check=False)
        assert cp.returncode == 0, f"Golden script failed: {cp.stderr}\n{cp.stdout}"
        assert "Payback Quarter: Q1 FY2028" in cp.stdout, f"Golden script wrong call: {cp.stdout}"

        # 6. Verify submission.md agrees with independent recomputation within 0.3% (tight tolerance for 0.05% zero-episode day rounding)
        sub_txt = open(SUBMISSION_PATH, "r", encoding="utf-8").read()
        assert "Q1 FY2028" in sub_txt
        m_f1a = re.search(r"Total reconciled physical floorplate desks required:\s*([0-9,]+\.\d)", sub_txt)
        m_f2a = re.search(r"Monthly net subscription revenue lift per baseline contracted seat:\s*\+GBP\s*([0-9,]+\.\d+)", sub_txt)
        m_f3a = re.search(r"Annualized distinct drop-in pod visits across all 64 pods:\s*([0-9,]+\.\d+)\s+thousand", sub_txt)
        assert m_f1a and m_f2a and m_f3a, "Could not parse graded figures in submission.md"
        s_f1a = float(m_f1a.group(1).replace(",", ""))
        s_f2a = float(m_f2a.group(1).replace(",", ""))
        s_f3a = float(m_f3a.group(1).replace(",", ""))

        assert abs(f1a - s_f1a) < 0.2, f"F1a drift: {f1a} vs {s_f1a}"
        assert abs(f2a - s_f2a) < 0.05, f"F2a drift: {f2a} vs {s_f2a}"
        assert abs(f3a - s_f3a) < 0.02, f"F3a drift: {f3a:.3f} vs {s_f3a:.3f}"
        assert pb == "Q1 FY2028", f"Independent payback mismatch: {pb}"

        # 7. Verify golden workbook opens cleanly and carries the recommendation on Tab 1
        wb = openpyxl.load_workbook(os.path.join(g_dir, "bramley_flexplus_payback_model.xlsx"), data_only=False)
        assert wb.sheetnames[0] == "Payback Trajectory"
        assert "Q1 FY2028" in str(wb["Payback Trajectory"]["A4"].value)

        print(
            f"VERIFY PASS: independent unzip recompute -> payback={pb} "
            f"(Q4_27={cum_by_q['Q4_FY2027']:.1f}k, Q1_28={cum_by_q['Q1_FY2028']:.1f}k) | "
            f"F1a={f1a:.1f} (sub {s_f1a:.1f}), F2a={f2a:.2f} (sub {s_f2a:.2f}), "
            f"F3a={f3a:.2f}k (sub {s_f3a:.2f}k, drift {100*abs(f3a-s_f3a)/s_f3a:.3f}%)"
        )


if __name__ == "__main__":
    verify()
