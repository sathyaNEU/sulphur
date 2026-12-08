"""The system exports in target/, written around core.py's world:

  no_receipt_refunds_2024_2026.csv     the point-of-sale refund log (every refund line keyed at a till, with receipt
                                       or without, voided lines and training-mode lines as the till writes them)
  refund_till_journal_2026.csv         every transaction at the six listed stores' refund-enabled tills in 2026
  store_trading_weekly_2024_2026.csv   each store's till sales by week
  web_returns_received_2024_2026.csv   the distribution centre's returns log (one row per returned line, no store)
  web_sales_daily_2023_2026.csv        web order value by dispatch day
  special_order_deposits_2024_2026.csv the special-order ledger's deposit lines
  stores.csv, trading_calendar_2024_2026.csv, and the two files the analysis never reads
"""
import csv
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
REASONS = ["CHANGED MIND", "FAULTY", "WRONG SIZE", "NOT AS DESCRIBED", "DAMAGED", "UNWANTED GIFT", "OTHER"]
REASON_P = np.array([0.36, 0.17, 0.16, 0.08, 0.07, 0.06, 0.10])
TENDERS = ["CASH", "STORE CREDIT", "CARD"]
BANK_HOLIDAYS = [dt.date(2024, 1, 1), dt.date(2024, 3, 29), dt.date(2024, 4, 1), dt.date(2024, 5, 6),
                 dt.date(2024, 5, 27), dt.date(2024, 8, 26), dt.date(2024, 12, 25), dt.date(2024, 12, 26),
                 dt.date(2025, 1, 1), dt.date(2025, 4, 18), dt.date(2025, 4, 21), dt.date(2025, 5, 5),
                 dt.date(2025, 5, 26), dt.date(2025, 8, 25), dt.date(2025, 12, 25), dt.date(2025, 12, 26),
                 dt.date(2026, 1, 1), dt.date(2026, 4, 3), dt.date(2026, 4, 6), dt.date(2026, 5, 4),
                 dt.date(2026, 5, 25), dt.date(2026, 8, 31), dt.date(2026, 12, 25), dt.date(2026, 12, 28)]


def _write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def _money(x):
    return "%.2f" % x


# ------------------------------------------------------------------------------------------- the refund log
@functools.lru_cache(maxsize=1)
def refund_lines():
    """Every line the refund log carries, as tuples (timestamp, store, till, value, tender, operator, reason,
    receipt, status, mode, kind) where kind is core.py's line kind for a live no-receipt line and '' otherwise.
    The texture is drawn on its own stream; core.py's lines are written as they stand."""
    W = WD.world()
    ref, cal = W["ref"], W["cal"]
    till = WD.till_of_line()
    rs = np.random.default_rng([C.SEED, 51])
    st_info = WD.stores()
    ops, tmix = {}, {}
    for s in W["stores"]:
        r2 = np.random.default_rng([C.SEED, 52, int(s[1:])])
        n = int(r2.integers(9, 21))
        ops[s] = (["%04d" % x for x in r2.choice(np.arange(1100, 9900), size=n, replace=False)],
                  np.sort(r2.dirichlet(np.ones(n) * 0.9))[::-1])
        c = float(r2.uniform(0.35, 0.6))
        sc = float(r2.uniform(0.25, 0.45)) * (1 - c)
        tmix[s] = np.array([c, sc, 1 - c - sc])
    out = []
    n = len(ref["val"])
    reason = rs.choice(len(REASONS), size=n, p=REASON_P)
    u_t, u_o = rs.random(n), rs.random(n)
    for i in range(n):
        s = ref["store"][i]
        t = WD.ts(ref["day"][i], ref["min"][i])
        tender = TENDERS[int(np.searchsorted(np.cumsum(tmix[s]), u_t[i]))]
        ol, op = ops[s]
        opr = ol[min(int(np.searchsorted(np.cumsum(op), u_o[i])), len(ol) - 1)]
        out.append((t, s, int(till[i]), float(ref["val"][i]), tender, opr, REASONS[reason[i]], "", "COMPLETE",
                    "LIVE", ref["kind"][i]))
    # voided lines and their re-keys: the operator keys a wrong value, voids it and keys the line again
    pick = np.nonzero(rs.random(n) < 0.011)[0]
    for i in pick:
        t0, s, tl, v, tender, opr, rsn = out[i][:7]
        k = rs.random()
        # most are keyed against the wrong tender or reason and keyed again at the same value; some carry a typo
        bad = v if k < 0.6 else (float(C.price_point(v * float(rs.choice([0.8, 0.9, 1.12, 1.25])))) if k < 0.95
                                 else v * 10)
        bad = bad if bad > 0 else v
        out.append((t0 - dt.timedelta(seconds=int(rs.integers(25, 240))), s, tl, round(bad, 2), tender, opr, rsn, "",
                    "VOIDED", "LIVE", ""))
    # refunds against a receipt (the same log; the receipt number scanned or keyed)
    for s in W["stores"]:
        lam = W["own"][s] * 1000.0 * 0.0021 / 34.0
        k = rs.poisson(lam)
        for i in np.nonzero(k)[0]:
            m = C.minutes_of_day(rs, cal[i], int(k[i]))
            for j in range(int(k[i])):
                v = float(C.price_point(rs.gamma(2.2, 34.0 / 2.2)))
                tl = int(rs.integers(1, W["tills"][s] + 1))
                d0 = cal[i] - dt.timedelta(int(rs.integers(1, 29)))
                rcp = "%03d%d%s%04d" % (int(s[1:]), int(rs.integers(1, W["tills"][s] + 4)), d0.strftime("%y%m%d"),
                                        int(rs.integers(1, 9999)))
                ol, op = ops[s]
                opr = ol[min(int(np.searchsorted(np.cumsum(op), rs.random())), len(ol) - 1)]
                out.append((WD.ts(i, m[j]), s, tl, v, TENDERS[int(rs.integers(0, 3))], opr,
                            REASONS[int(rs.choice(len(REASONS), p=REASON_P))], rcp, "COMPLETE", "LIVE", ""))
    # training-mode lines (new starters on the till before opening, or in a quiet hour)
    for s in W["stores"]:
        for _ in range(int(rs.integers(10, 26))):
            i = int(rs.integers(0, len(cal)))
            if not W["open"][i]:
                continue
            m = float(rs.uniform(500.0, 1040.0))
            out.append((WD.ts(i, m), s, int(rs.integers(1, W["tills"][s] + 1)),
                        float(rs.choice([4.99, 9.99, 12.99, 15.0, 20.0, 25.0, 1.99])), "CASH", "9001", "OTHER", "",
                        "COMPLETE", "TRAINING", ""))
    out.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    return out


def write_refunds(target):
    rows, seq = [], {}
    for t, s, tl, v, tender, opr, rsn, rcp, status, mode, kind in refund_lines():
        key = (s, tl, t.date())
        seq[key] = seq.get(key, 0) + 1
        ref = "%d-%d-%s-%03d" % (int(s[1:]), tl, t.strftime("%y%m%d"), seq[key])
        rows.append((ref, int(s[1:]), tl, t.strftime("%Y-%m-%d %H:%M:%S"), _money(v), tender, opr, rsn, rcp, status,
                     mode))
    _write(os.path.join(target, F["refunds"]),
           ["refund_ref", "store_no", "till_no", "refund_ts", "line_value_gbp", "tender", "operator_id",
            "reason_code", "receipt_no", "line_status", "till_mode"], rows)
    return len(rows)


def write_journal(target):
    W = WD.world()
    lines = refund_lines()
    rows = []
    for s in C.MEMBERS:
        jr = W["journal"][s]
        for d, tl, m, v in zip(jr["day"], jr["till"], jr["min"], jr["val"]):
            rows.append((WD.ts(d, m), int(s[1:]), int(tl), "SALE", float(v)))
    mem = set(C.MEMBERS)
    for t, s, tl, v, tender, opr, rsn, rcp, status, mode, kind in lines:
        if s in mem and t.year == 2026 and mode == "LIVE":
            typ = "VOID" if status == "VOIDED" else ("REFUND" if rcp else "REFUND NR")
            rows.append((t, int(s[1:]), tl, typ, v))
    rows.sort(key=lambda r: (r[1], r[2], r[0], r[3]))
    _write(os.path.join(target, F["journal"]), ["store_no", "till_no", "txn_ts", "txn_type", "value_gbp"],
           [(r[1], r[2], r[0].strftime("%Y-%m-%d %H:%M:%S"), r[3], _money(r[4])) for r in rows])
    return len(rows)


# -------------------------------------------------------------------------------------------- weekly trading
def write_trading(target):
    W = WD.world()
    nd = len(W["cal"])
    rows = []
    for w in range((nd + 6) // 7):
        d0 = C.A0 + dt.timedelta(7 * w)
        for s in W["stores"]:
            v = float(W["own"][s][7 * w:7 * w + 7].sum()) * 1000.0
            rows.append((s, d0.isoformat(), _money(v)))
    _write(os.path.join(target, F["trading"]), ["store", "week_commencing", "till_sales_gbp"], rows)
    return len(rows)


# ------------------------------------------------------------------------------- the distribution centre's log
def dc_lines():
    """(booked-in day index, value, route, dispatch date, order no, dept) for every returned web line."""
    W = WD.world()
    dc = W["dc"]
    rs = np.random.default_rng([C.SEED, 61])
    lag = np.arange(0, 41)
    kern = lag ** 1.4 * np.exp(-lag / 6.0)
    kern[:3] = 0.0
    kern /= kern.sum()
    depts = ["HOME", "BEDDING", "KITCHEN", "WOMENSWEAR", "MENSWEAR", "KIDS", "LIGHTING"]
    dp = np.array([0.22, 0.14, 0.12, 0.22, 0.12, 0.1, 0.08])

    def dispatch(taken):
        d = C.A0 + dt.timedelta(int(taken))
        if ((d.month == 12 and d.day >= 27) or d.month == 1) and rs.random() < 0.5:
            y = d.year if d.month == 12 else d.year - 1
            return dt.date(y, 11, 15) + dt.timedelta(int(rs.integers(0, 38)))
        return d - dt.timedelta(int(rs.choice(41, p=kern)))

    out = []
    for a, v, tk in zip(dc["arrive"], dc["val"], dc["taken"]):
        out.append((int(a), float(v), "STORE", dispatch(tk), int(rs.choice(len(depts), p=dp))))
        for _ in range(int(rs.poisson(0.6))):
            pa = int(tk) + int(rs.integers(2, 7))
            if pa <= int(dc["arrive"].max()):
                out.append((pa, float(C.price_point(rs.gamma(2.0, 13.5))), "POST", dispatch(tk),
                            int(rs.choice(len(depts), p=dp))))
    rs.shuffle(out)
    out.sort(key=lambda r: r[0])
    rows = []
    rid = 40211873
    onos = {}
    for a, v, route, disp, dpt in out:
        rid += int(rs.integers(1, 4))
        key = disp.toordinal()
        onos.setdefault(key, 0)
        onos[key] += int(rs.integers(1, 3))
        ono = "W%s%05d" % (disp.strftime("%y%m%d"), onos[key] % 100000)
        bk = C.A0 + dt.timedelta(a)
        rows.append(("RT%d" % rid, ono, disp.isoformat(), route, bk.isoformat(), _money(v), depts[dpt]))
    # a line scanned twice at goods-in keeps its return id and posts twice
    dup = [rows[i] for i in np.nonzero(rs.random(len(rows)) < 0.0025)[0]]
    rows = sorted(rows + dup, key=lambda r: (r[4], r[0]))
    return rows


def write_dc(target):
    rows = dc_lines()
    _write(os.path.join(target, F["dc"]), ["return_id", "order_no", "dispatch_date", "return_route", "booked_in_date",
                                            "refund_value_gbp", "dept"], rows)
    return len(rows)


def write_web(target):
    W = WD.world()
    rs = np.random.default_rng([C.SEED, 71])
    wcal = C.days(C.D0, C.A1)
    rows = []
    for d, v in zip(wcal, W["wd"]):
        val = float(v) * 1000.0
        rows.append((d.isoformat(), int(rs.poisson(val / 61.0)), _money(val)))
    _write(os.path.join(target, F["web"]), ["dispatch_date", "orders_dispatched", "dispatch_value_gbp"], rows)
    return len(rows)


# --------------------------------------------------------------------------------------- the special-order ledger
def ledger_rows():
    W = WD.world()
    L = W["ledger"]
    rs = np.random.default_rng([C.SEED, 81])
    groups = ["SOFA", "CURTAINS MTM", "BLINDS MTM", "SOFA", "CHAIR"]
    first = {}
    for oid, st, k, dep in sorted(L["applied"] + L["taken"], key=lambda r: (r[2], r[0])):
        first.setdefault(oid, (k, st))
    order = sorted(first, key=lambda o: (first[o][0], o))
    num, newid, grp = 318540, {}, {}
    for o in order:
        num += int(rs.integers(1, 4))
        newid[o] = "SO%d" % num
        grp[o] = groups[int(rs.integers(0, len(groups)))]
    lines = [(k, newid[o], st, "DEPOSIT TAKEN", dep, grp[o]) for o, st, k, dep in L["taken"]]
    lines += [(k, newid[o], st, "DEPOSIT APPLIED", dep, grp[o]) for o, st, k, dep in L["applied"]]
    lines.sort(key=lambda r: (r[0], r[1], r[3]))
    st_info = WD.stores()
    return [(r[1], st_info[r[2]]["branch"], (C.A0 + dt.timedelta(r[0])).strftime("%d/%m/%Y"), r[3], r[5],
             _money(r[4])) for r in lines]


def write_ledger(target):
    rows = ledger_rows()
    _write(os.path.join(target, F["ledger"]), ["order_no", "branch", "line_date", "line_type", "product_group",
                                                "deposit_gbp"], rows)
    return len(rows)


# --------------------------------------------------------------------------------------------- reference files
def write_stores(target):
    rows = []
    for s, r in sorted(WD.stores().items()):
        rows.append((s, r["pos_no"], r["branch"], r["town"], r["format"], r["area"], r["opened"], "09:00-17:30",
                     "10:00-16:00", r["tills"], "Y" if r["studio"] else "N"))
    _write(os.path.join(target, F["stores"]), ["store", "pos_store_no", "so_branch", "town", "format", "area",
                                                "opened", "mon_sat_hours", "sun_hours", "refund_tills",
                                                "home_studio"], rows)
    return len(rows)


def write_calendar(target):
    rows = []
    for d in C.days(C.A0, C.A1):
        if C.closed(d):
            what = {12: "Christmas Day", 1: "New Year's Day"}.get(d.month, "Easter Sunday")
            rows.append((d.isoformat(), "ALL", "CLOSED", what))
        elif d in BANK_HOLIDAYS:
            rows.append((d.isoformat(), "ALL", "OPEN", "Bank holiday, normal hours"))
        elif d.month == 12 and d.day == 24:
            rows.append((d.isoformat(), "ALL", "OPEN", "Christmas Eve, normal hours"))
    rows.append(("2026-09-01", "s140", "OPEN", "Home floor closed for refit; home studio not taking special orders"))
    others = [s for s in WD.world()["stores"] if s not in C.MEMBERS]
    rows.append(("2025-03-10", others[17], "OPEN", "Fitting rooms closed for refurbishment to 21 March"))
    rows.append(("2024-07-22", others[8], "OPEN", "Car park resurfacing; reduced parking to 2 August"))
    rows.sort()
    _write(os.path.join(target, F["calendar"]), ["date", "store", "trading", "note"], rows)
    return len(rows)


# ------------------------------------------------------------------------------------------ the other two files
def write_giftcards(target):
    W = WD.world()
    rs = np.random.default_rng([C.SEED, 91])
    rows = []
    for s in W["stores"]:
        bal = float(rs.uniform(18000, 60000))
        for m in range(1, 13):
            k = (W["year"] == 2026) & np.array([d.month == m for d in W["cal"]])
            sales = float(W["own"][s][k].sum()) * 1000.0
            iss = sales * float(rs.uniform(0.012, 0.02)) * (2.4 if m == 12 else 1.0)
            red = bal * float(rs.uniform(0.05, 0.09)) + (iss * 0.3 if m == 1 else 0.0)
            exp_ = bal * float(rs.uniform(0.002, 0.006))
            bal = bal + iss - red - exp_
            rows.append(("2026-%02d" % m, s, _money(iss), _money(red), _money(exp_), _money(bal)))
    _write(os.path.join(target, F["giftcards"]), ["month", "store", "issued_gbp", "redeemed_gbp", "expired_gbp",
                                                   "closing_liability_gbp"], rows)
    return len(rows)


def write_stock(target):
    W = WD.world()
    rs = np.random.default_rng([C.SEED, 92])
    depts = ["HOME", "BEDDING", "KITCHEN", "WOMENSWEAR", "MENSWEAR", "KIDS", "LIGHTING", "SEASONAL"]
    rows = []
    for s in W["stores"]:
        for q, cd in enumerate((dt.date(2026, 3, 22), dt.date(2026, 9, 20))):
            cd = cd + dt.timedelta(int(rs.integers(0, 3)))
            for dpt in depts:
                book = int(rs.integers(800, 9000))
                cnt = book - int(rs.normal(book * 0.012, book * 0.01))
                avg = float(rs.uniform(6, 38))
                rows.append((s, cd.isoformat(), dpt, book, cnt, _money((cnt - book) * avg)))
    _write(os.path.join(target, F["stock"]), ["store", "count_date", "dept", "book_units", "counted_units",
                                               "variance_gbp"], rows)
    return len(rows)


def write_all(target):
    counts = {}
    for key, fn in (("refunds", write_refunds), ("journal", write_journal), ("trading", write_trading),
                    ("dc", write_dc), ("web", write_web), ("ledger", write_ledger), ("stores", write_stores),
                    ("calendar", write_calendar), ("giftcards", write_giftcards), ("stock", write_stock)):
        counts[F[key]] = fn(target)
    return counts
