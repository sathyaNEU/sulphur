"""The independent verifier: reads only target/ (and the golden files), on its own code path (no import from core.py,
reader.py or results.py), recomputes every graded figure and the call, and compares them with figures.json and the
golden CSV.

    python3 task35/generator/verify.py
"""
import bisect
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
START = dt.date(2024, 1, 1)
LISTED = ["s104", "s117", "s122", "s131", "s140", "s153"]
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-58s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def rows(name):
    with open(os.path.join(TGT, name), newline="") as f:
        return list(csv.DictReader(f))


def when(s):
    d = dt.date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    return (d - START).days, (int(s[11:13]) * 3600 + int(s[14:16]) * 60 + int(s[17:19])) / 60.0


def main():
    ndays = (dt.date(2026, 12, 31) - START).days + 1
    st = rows("stores.csv")
    by_pos = {r["pos_store_no"]: r["store"] for r in st}
    by_branch = {r["so_branch"]: r["store"] for r in st}
    names = sorted(by_pos.values())
    # ---------------------------------------------------------------- refunds
    daily = {s: np.zeros(ndays) for s in names}
    nr26 = {s: [] for s in LISTED}
    for r in rows("no_receipt_refunds_2024_2026.csv"):
        if r["receipt_no"] or r["line_status"] != "COMPLETE" or r["till_mode"] != "LIVE":
            continue
        s = by_pos[r["store_no"]]
        d, m = when(r["refund_ts"])
        v = float(r["line_value_gbp"])
        daily[s][d] += v / 1000.0
        if s in nr26 and r["refund_ts"][:4] == "2026":
            nr26[s].append((int(r["till_no"]), d, m, v))
    R = {s: sum(x[3] for x in nr26[s]) / 1000.0 for s in LISTED}
    ok("V1 2026 no-receipt refunds by store", all(abs(R[s] - FIG["bridge"][s]["no-receipt refunds"]) < 0.006
                                                  for s in LISTED), ", ".join("%s %.2f" % (s, R[s]) for s in LISTED))
    # ---------------------------------------------------------------- the returns log
    seen = set()
    arr = np.zeros(ndays + 5)
    total = 0.0
    lo26 = (dt.date(2026, 1, 1) - START).days
    for r in rows("web_returns_received_2024_2026.csv"):
        if r["return_id"] in seen:
            continue
        seen.add(r["return_id"])
        if r["return_route"] != "STORE":
            continue
        b = (dt.date.fromisoformat(r["booked_in_date"]) - START).days - 2
        v = float(r["refund_value_gbp"])
        if lo26 <= b < ndays:
            total += v / 1000.0
        if 0 <= b < ndays + 5:
            arr[b] += v / 1000.0
    ok("V2 the chain's 2026 web hand-backs", abs(total - FIG["chain web hand-backs 2026"]) < 0.006, "%.2f" % total)
    # ---------------------------------------------------------------- step 1: the weekly fit
    own = {s: np.zeros(ndays + 7) for s in names}
    for r in rows("store_trading_weekly_2024_2026.csv"):
        k = (dt.date.fromisoformat(r["week_commencing"]) - START).days
        own[r["store"]][k] += float(r["till_sales_gbp"]) / 1000.0
    nw = ndays // 7

    def wk(x):
        return np.array([x[7 * i:7 * i + 7].sum() for i in range(nw)])
    z = wk(arr[:ndays])
    thu = [(START + dt.timedelta(7 * i + 3)).year for i in range(nw)]
    keep = np.array([y in (2025, 2026) for y in thu])
    keep[nw - 1] = False
    share = {}
    for s in names:
        X = np.column_stack([z, wk(own[s])])[keep]
        share[s] = float(np.linalg.lstsq(X, wk(daily[s])[keep], rcond=None)[0][0])
    for s in ("s104", "s122", "s131"):
        ok("V3 share of the chain's web hand-backs %s" % s, abs(100 * share[s] - FIG["graded"]["q_" + s]["golden"])
           < 0.0006, "%.4f per cent" % (100 * share[s]))
    ok("V4 the shares sum to the chain within 0.90 to 1.10", 0.90 <= sum(share.values()) <= 1.10,
       "%.3f" % sum(share.values()))
    # ---------------------------------------------------------------- step 2: the chance netting
    sales = {}
    for r in rows("refund_till_journal_2026.csv"):
        if r["txn_type"] != "SALE":
            continue
        s = by_pos[r["store_no"]]
        d, m = when(r["txn_ts"])
        sales.setdefault(s, {}).setdefault((int(r["till_no"]), d), []).append((m, float(r["value_gbp"])))
    xval = {}
    for s in LISTED:
        tilldays = {k: sorted(v) for k, v in sales[s].items()}
        prof = {True: [], False: []}
        for (t, d), lst in tilldays.items():
            sun = (START + dt.timedelta(d)).weekday() == 6
            prof[sun].extend(m for m, _ in lst)
        cdf = {}
        for sun, (a, b) in ((True, (600.0, 960.0)), (False, (540.0, 1050.0))):
            mins = np.sort(np.array(prof[sun]))
            grid = np.arange(a - 60.0, b + 61.0)
            cdf[sun] = (grid, np.searchsorted(mins, grid) / max(len(mins), 1))
        vs, ps, ms = [], [], []
        for t, d, m, v in nr26[s]:
            lst = tilldays.get((t, d), [])
            hit = any(0 < sm - m <= 20.0 and sv >= 0.8 * v - 1e-9 for sm, sv in lst)
            k = sum(1 for _, sv in lst if sv >= 0.8 * v - 1e-9)
            sun = (START + dt.timedelta(d)).weekday() == 6
            g, h = cdf[sun]
            f = float(np.interp(m + 20.0, g, h) - np.interp(m, g, h))
            p = 1.0 - (1.0 - min(max(f, 0.0), 1.0)) ** k
            vs.append(v); ps.append(p); ms.append(hit)
        vs, ps, ms = np.array(vs), np.array(ps), np.array(ms)
        cell = np.minimum((ps * 10).astype(int), 9)
        tot = 0.0
        for c in np.unique(cell):
            kk = cell == c
            ph = float((vs[kk] * ps[kk]).sum() / vs[kk].sum())
            tot += (float((vs[kk] * ms[kk]).sum()) - ph * float(vs[kk].sum())) / (1.0 - ph)
        xval[s] = tot / 1000.0
    for s in ("s117", "s131", "s153"):
        ok("V5 exchange refunds %s" % s, abs(xval[s] - FIG["graded"]["x_" + s]["golden"]) < 0.006,
           "%.3f" % xval[s])
    # ---------------------------------------------------------------- step 3: the open book
    taken, applied = {}, {}
    for r in rows("special_order_deposits_2024_2026.csv"):
        s = by_branch[r["branch"]]
        if r["line_date"][-4:] != "2026":
            continue
        dd = taken if r["line_type"] == "DEPOSIT TAKEN" else applied
        dd[s] = dd.get(s, 0.0) + float(r["deposit_gbp"]) / 1000.0
    wb = load_workbook(os.path.join(TGT, "special_order_open_deposits_month_end.xlsx"), read_only=True)
    grid = list(wb.worksheets[0].iter_rows(min_row=4, values_only=True))
    cols = [by_branch[h] for h in grid[0][1:]]
    bal = {}
    for row in grid[1:]:
        if row[0] is None:
            continue
        for s, v in zip(cols, row[1:]):
            bal[(s, row[0].date())] = float(v) / 1000.0
    dpb = {}
    for s in ("s117", "s140"):
        dpb[s] = (bal[(s, dt.date(2025, 12, 31))] + taken.get(s, 0.0) - applied.get(s, 0.0)
                  - bal[(s, dt.date(2026, 12, 31))])
        ok("V6 deposits paid back %s" % s, abs(dpb[s] - FIG["graded"]["d_" + s]["golden"]) < 0.006, "%.3f" % dpb[s])
    # ---------------------------------------------------------------- the call and the golden CSV
    left = {s: R[s] - share[s] * total - xval[s] - dpb.get(s, 0.0) for s in LISTED}
    call = [s for s in LISTED if left[s] > 30.0]
    ok("V7 the call", call == ["s117", "s122", "s131"], "%s (%s)" % (call, ", ".join(
        "%s %.1f" % (s, left[s]) for s in LISTED)))
    with open(os.path.join(TASK, "golden", "store_refund_bridge_2026.csv"), newline="") as f:
        gold = {r["store"]: r for r in csv.DictReader(f)}
    good = True
    for s in LISTED:
        g = gold[s]
        good &= abs(float(g["no_receipt_refunds_2026_gbp_k"]) - R[s]) < 0.006
        good &= abs(float(g["web_return_share_pct"]) - 100 * share[s]) < 0.0006
        good &= abs(float(g["web_hand_backs_gbp_k"]) - share[s] * total) < 0.006
        good &= abs(float(g["deposits_paid_back_gbp_k"]) - dpb.get(s, 0.0)) < 0.006
        if s in xval:
            good &= abs(float(g["exchange_refunds_gbp_k"]) - xval[s]) < 0.006
        good &= (g["covert_review_2027"] == "Y") == (s in call)
    ok("V8 the golden CSV agrees with the recomputation", good)
    wb = load_workbook(os.path.join(TASK, "golden", "covert_review_plan_2027.xlsx"), read_only=True)
    first = wb.worksheets[0]
    vals = [c for row in first.iter_rows(values_only=True) for c in row if c is not None]
    ok("V9 the workbook opens on the review list with the call and the chain total",
       first.title == "Review list" and any(isinstance(v, str) and "s117, s122 and s131" in v for v in vals)
       and any(isinstance(v, float) and abs(v - round(total, 1)) < 1e-9 for v in vals))
    print("%s  verify: %d failing" % ("PASS" if not FAILS else "FAIL", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
