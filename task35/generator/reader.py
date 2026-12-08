"""Read target/ back into the structures core.py's estimators take, from the shipped files alone:

  ref       the 2024 to 2026 no-receipt refund lines (no receipt number, status COMPLETE, mode LIVE): store, day
            index from 1 January 2024, minute of day (from the timestamp to the second), value, till
  dc        the returns log's STORE lines, each return id once: booked-in day index and value
  own       each store's till sales, the week's value spread evenly over its trading days
  journal   the SALE lines at the six listed stores' refund tills in 2026
  ledger    the deposit lines taken and applied, and the month-end open deposits
  open      trading days (the calendar's CLOSED days out)

    python3 task35/generator/reader.py [target]   -> prints the counts
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

TARGET = os.path.join(os.path.dirname(HERE), "target")
FILES = {"refunds": "no_receipt_refunds_2024_2026.csv", "journal": "refund_till_journal_2026.csv",
         "trading": "store_trading_weekly_2024_2026.csv", "dc": "web_returns_received_2024_2026.csv",
         "web": "web_sales_daily_2023_2026.csv", "ledger": "special_order_deposits_2024_2026.csv",
         "open": "special_order_open_deposits_month_end.xlsx", "stores": "stores.csv",
         "calendar": "trading_calendar_2024_2026.csv"}


def _rows(target, key):
    with open(os.path.join(target, FILES[key]), newline="") as f:
        return list(csv.DictReader(f))


def _day(d):
    return (d - C.A0).days


def _stamp(s):
    d = dt.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    sec = int(s[11:13]) * 3600 + int(s[14:16]) * 60 + int(s[17:19])
    return _day(d), sec / 60.0


def read(target=TARGET):
    cal = C.days(C.A0, C.A1)
    nd = len(cal)
    year = np.array([d.year for d in cal])
    stores_rows = _rows(target, "stores")
    pos = {r["pos_store_no"]: r["store"] for r in stores_rows}
    branch = {r["so_branch"]: r["store"] for r in stores_rows}
    tills = {r["store"]: int(r["refund_tills"]) for r in stores_rows}
    stores = sorted(r["store"] for r in stores_rows)
    open_ = np.ones(nd, dtype=bool)
    for r in _rows(target, "calendar"):
        if r["store"] == "ALL" and r["trading"] == "CLOSED":
            open_[_day(dt.date.fromisoformat(r["date"]))] = False

    st, dy, mi, va, tl = [], [], [], [], []
    counts = {"refund log rows": 0, "with receipt": 0, "voided": 0, "training": 0}
    for r in _rows(target, "refunds"):
        counts["refund log rows"] += 1
        if r["receipt_no"]:
            counts["with receipt"] += 1
            continue
        if r["line_status"] != "COMPLETE":
            counts["voided"] += 1
            continue
        if r["till_mode"] != "LIVE":
            counts["training"] += 1
            continue
        d, m = _stamp(r["refund_ts"])
        st.append(pos[r["store_no"]]); dy.append(d); mi.append(m); va.append(float(r["line_value_gbp"]))
        tl.append(int(r["till_no"]))
    ref = {"store": np.array(st), "day": np.array(dy), "min": np.array(mi), "val": np.array(va),
           "till": np.array(tl)}

    seen, ar, dv = set(), [], []
    counts["returns log rows"] = 0
    counts["post"] = 0
    for r in _rows(target, "dc"):
        counts["returns log rows"] += 1
        if r["return_id"] in seen:
            continue
        seen.add(r["return_id"])
        if r["return_route"] != "STORE":
            counts["post"] += 1
            continue
        ar.append(_day(dt.date.fromisoformat(r["booked_in_date"])))
        dv.append(float(r["refund_value_gbp"]))
    counts["re-scanned"] = counts["returns log rows"] - len(seen)
    dc = {"arrive": np.array(ar), "val": np.array(dv)}

    # a week's till sales spread evenly over its trading days (the file is weekly; a daily reading needs a day's)
    own = {s: np.zeros(nd) for s in stores}
    for r in _rows(target, "trading"):
        k = _day(dt.date.fromisoformat(r["week_commencing"]))
        days_ = [i for i in range(k, min(k + 7, nd)) if open_[i]]
        for i in days_:
            own[r["store"]][i] += float(r["till_sales_gbp"]) / 1000.0 / len(days_)

    jr = {}
    for r in _rows(target, "journal"):
        if r["txn_type"] != "SALE":
            continue
        s = pos[r["store_no"]]
        d, m = _stamp(r["txn_ts"])
        j = jr.setdefault(s, ([], [], [], []))
        j[0].append(d); j[1].append(int(r["till_no"])); j[2].append(m); j[3].append(float(r["value_gbp"]))
    journal = {s: {"day": np.array(v[0]), "till": np.array(v[1]), "min": np.array(v[2]), "val": np.array(v[3])}
               for s, v in jr.items()}

    taken, applied = [], []
    for r in _rows(target, "ledger"):
        d = dt.datetime.strptime(r["line_date"], "%d/%m/%Y").date()
        rec = (r["order_no"], branch[r["branch"]], _day(d),
               float(r["deposit_gbp"]))
        (taken if r["line_type"] == "DEPOSIT TAKEN" else applied).append(rec)
    wb = load_workbook(os.path.join(target, FILES["open"]), read_only=True)
    ws = wb.worksheets[0]
    grid = list(ws.iter_rows(min_row=4, values_only=True))
    head = grid[0]
    studios = [branch[h] for h in head[1:]]
    bal = {s: {} for s in studios}
    for row in grid[1:]:
        if row[0] is None:
            continue
        me = row[0].date() if isinstance(row[0], dt.datetime) else row[0]
        for s, v in zip(studios, row[1:]):
            bal[s][me] = float(v)
    ledger = {"studios": sorted(studios), "taken": taken, "applied": applied, "balance": bal}

    wd = np.array([float(r["dispatch_value_gbp"]) / 1000.0 for r in _rows(target, "web")])
    W = {"cal": cal, "open": open_, "year": year, "stores": stores, "own": own, "ref": ref, "dc": dc,
         "journal": journal, "tills": tills, "ledger": ledger, "wd": wd}
    return W, counts


if __name__ == "__main__":
    W, counts = read(sys.argv[1] if len(sys.argv) > 1 else TARGET)
    print(counts, len(W["ref"]["val"]), len(W["dc"]["val"]), {s: len(j["val"]) for s, j in W["journal"].items()})
