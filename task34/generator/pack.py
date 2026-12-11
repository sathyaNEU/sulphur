"""The system exports in target/: the consumer lending system's December trigger snapshots, the commercial and
agricultural collateral tape, the provincial appraisal body's regional indices, the national publisher's property
series, risk management's annual default record and Treasury's deposit rate sheet (the golden never reads it).
Rows come from core.py's world through world.py; nothing here decides a figure.
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
FLAGS = ("dishonoured_payment_90d", "linked_account_over_limit", "bureau_delinquent_elsewhere", "deferral_request_90d")
PANEL_COLS = ("snapshot_date", "loan_number", "product", "months_on_book", "balance_cad") + FLAGS + \
    ("default_within_12m", "record_status")
TERMS = {"PER": (36, 48, 60), "VEH": (48, 60, 72, 84)}
TERM_P = {"PER": (0.31, 0.41, 0.28), "VEH": (0.17, 0.33, 0.31, 0.19)}
AMOUNT = {"PER": (9.42, 0.56), "VEH": (10.22, 0.47)}        # log-normal draw of the amount advanced, CAD
LIMITS = {"PER": (1000, 75000), "VEH": (5000, 150000)}      # the products' minimum and maximum advance, CAD
RATE = {"PER": (0.0849, 0.1449), "VEH": (0.0579, 0.0939)}
PREPAY = {"PER": 0.112, "VEH": 0.087}                       # paid off early within a year
PREFIX = {"PER": "PL", "VEH": "VL"}
SNAP_DATE = {y: "%d-12-31" % y for y in C.SNAP}
SNAP_DATE[2020] = "2021-01-04"                              # the December 2020 snapshot ran after the year-end freeze
MIGRATION = dt.date(2019, 1, 1)                             # the lending system change; older dates kept day/month/year


def product(b, y):
    """The warehouse extract joins every snapshot to today's product table, so the vehicle book carries its current
    name back to 2016 (the default record keeps each year's name as written at the time)."""
    return "Personal" if b == "PER" else WD.BOOK_NAME["VEH"]


def _ids(rs, n, lo, hi):
    """n distinct account numbers drawn from [lo, hi), in draw order."""
    out = np.empty(0, np.int64)
    while len(out) < n:
        x = rs.integers(lo, hi, size=int(1.2 * (n - len(out))) + 50)
        out = np.concatenate([out, x])
        _, first = np.unique(out, return_index=True)
        out = out[np.sort(first)]
    return out[:n]


def balance(amount, rate, term, age):
    i = rate / 12.0
    f = (1 + i) ** term
    b = amount * (f - (1 + i) ** age) / (f - 1)
    return np.where(age >= term, 0.0, b)


def panel_rows(b, rows, rs):
    """One book's December snapshots as column arrays: the loans performing at each snapshot (persistent account
    numbers, maturity and early payoff between snapshots, new lending to the next snapshot's count), the trigger
    flags dealt to the loans from core.py's pattern counts (exact per class), the outcome (blank in 2026) and the
    few renewals the system re-keyed (the old number carried once more, superseded)."""
    pool = iter(_ids(rs, 260000, 10_000_000, 99_999_999))
    out = []

    def advances(k):
        """The amounts advanced: the lending system books nothing outside the product's limits, so a request
        outside them is a different application (drawn again), never a clamp at the limit."""
        lo, hi = LIMITS[b]
        amt = np.exp(rs.normal(AMOUNT[b][0], AMOUNT[b][1], size=k))
        out = (amt < lo) | (amt > hi)
        while out.any():
            amt[out] = np.exp(rs.normal(AMOUNT[b][0], AMOUNT[b][1], size=int(out.sum())))
            out = (amt < lo) | (amt > hi)
        return np.round(amt, -2)

    def new_loans(k, mob_hi):
        term = rs.choice(TERMS[b], size=k, p=TERM_P[b])
        mob = np.array([rs.integers(0, min(mob_hi, t)) for t in term]) if mob_hi > 12 else rs.integers(0, 12, size=k)
        return {"id": np.array([next(pool) for _ in range(k)], np.int64), "term": term, "mob": mob,
                "amt": advances(k), "rate": np.round(rs.uniform(RATE[b][0], RATE[b][1], size=k), 4)}

    live = None
    for i, r in enumerate(rows):
        y, n, nd = r["year"], r["n"], r["nd"]
        if live is None:
            live = new_loans(n, 99)
        assert len(live["id"]) == n, (b, y, len(live["id"]), n)
        order = rs.permutation(n)
        dflt = np.zeros(n, bool)
        dflt[order[:nd]] = True
        pat = np.empty(n, np.int64)
        pat[dflt] = rs.permutation(np.repeat(np.arange(16), r["cd"]))
        pat[~dflt] = rs.permutation(np.repeat(np.arange(16), r["cn"]))
        bal = np.round(balance(live["amt"], live["rate"], live["term"], live["mob"]), 2)
        flags = np.array([(pat >> k) & 1 for k in range(4)]).T
        status = np.array(["ACTIVE"] * n, object)
        outcome = np.where(dflt, "Y", "N") if y < 2026 else np.array([""] * n, object)
        ids = live["id"].copy()
        rec = {"id": ids, "mob": live["mob"].copy(), "bal": bal, "flags": flags, "out": outcome, "status": status,
               "y": y}
        # renewals re-keyed this December: the old number's row was written too, marked superseded
        if y in (2018, 2019, 2021, 2023, 2024, 2025):
            k = int(rs.integers(3, 11))
            who = rs.choice(np.where(live["mob"] >= 6)[0], size=k, replace=False)
            fresh = np.array([next(pool) for _ in range(k)], np.int64)
            dup = {"id": ids[who].copy(), "mob": rec["mob"][who].copy(), "bal": bal[who].copy(),
                   "flags": flags[who].copy(), "out": outcome[who].copy(), "status": np.array(["SUPERSEDED"] * k, object),
                   "y": y}
            live["id"][who] = fresh
            rec["id"] = live["id"].copy()
            out.append(dup)
        out.append(rec)
        if i + 1 == len(rows):
            break
        # to the next December: defaults leave, matured loans leave, some pay off early, new lending fills the count
        stay = ~dflt & (live["mob"] + 12 < live["term"]) & (rs.random(n) > PREPAY[b])
        keep = {k: v[stay] for k, v in live.items()}
        keep["mob"] = keep["mob"] + 12
        add = rows[i + 1]["n"] - int(stay.sum())
        assert add > 0, (b, y, add)
        fresh = new_loans(add, 12)
        live = {k: np.concatenate([keep[k], fresh[k]]) for k in keep}
    return out


def panel(target, TW, rs):
    tot = {}
    lines = []
    for b in C.PANEL:
        for rec in panel_rows(b, TW[b], rs):
            y = rec["y"]
            for j in range(len(rec["id"])):
                lines.append((SNAP_DATE[y], "%s%d" % (PREFIX[b], rec["id"][j]), product(b, y), int(rec["mob"][j]),
                              "%.2f" % rec["bal"][j]) + tuple(int(v) for v in rec["flags"][j]) +
                             (rec["out"][j], rec["status"][j]))
            if y == 2026:
                act = rec["status"] == "ACTIVE"
                tot[b] = (int(act.sum()), float(rec["bal"][act].sum()))
    lines.sort(key=lambda t: (t[0], t[1]))
    with open(os.path.join(target, F["panel"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(PANEL_COLS)
        w.writerows(lines)
    return tot, len(lines)


# ------------------------------------------------------------------------------------------------ collateral tape
RM = ["RM of Sherwood No. 159", "RM of Corman Park No. 344", "RM of Moose Jaw No. 161", "RM of Swift Current No. 137",
      "RM of Orkney No. 244", "RM of Prince Albert No. 461", "RM of Battle River No. 438", "RM of Estevan No. 5",
      "RM of Weyburn No. 67", "RM of Humboldt No. 370", "RM of Star City No. 428", "RM of Kindersley No. 290",
      "RM of Rosthern No. 403", "RM of Lumsden No. 189", "RM of Indian Head No. 156", "RM of Wolseley No. 155"]
RM_W = np.array([0.08, 0.10, 0.07, 0.07, 0.07, 0.06, 0.05, 0.05, 0.06, 0.07, 0.06, 0.06, 0.06, 0.05, 0.05, 0.04])
PTYPE = {"office": "Office", "retail": "Retail", "industrial": "Industrial", "farm": "Farmland"}
TAPE_COLS = ("loan_number", "book", "property_type", "property_location", "appraisal_date", "appraised_value_cad",
             "balance_cad", "last_valuation_event", "last_valuation_event_date", "interest_rate_pct")
DESK_SHARE = 0.055


def qdates(t):
    """The first and last day of quarter t."""
    y, q = C.Q0 + t // 4, t % 4 + 1
    a = dt.date(y, 3 * q - 2, 1)
    b = dt.date(y + (q == 4), 1 if q == 4 else 3 * q + 1, 1) - dt.timedelta(days=1)
    return a, b


def fmt_date(d):
    return d.strftime("%d/%m/%Y") if d < MIGRATION else d.isoformat()


def tape_rows(L, rs):
    """Per loan: the last full appraisal (date inside its quarter, value as the appraiser reported it), the balance
    at the balance date, and the last valuation event (a desk review on a few loans: a file review, no new value)."""
    out = {}
    for b in ("CRE", "AGR"):
        d = L[b]
        n = len(d["A"])
        ids = _ids(rs, n, 100_000, 999_999)
        rows = []
        for i in range(n):
            a0, a1 = qdates(int(d["s"][i]))
            day = a0 + dt.timedelta(days=int(rs.integers(0, (a1 - a0).days + 1)))
            day = min(day, dt.date(2026, 12, 18))
            v = float(d["A"][i])
            val = round(v, -4) if v >= 2_000_000 else round(v, -3)
            kind = str(d["kind"][i])
            loc = str(rs.choice(RM, p=RM_W / RM_W.sum())) if b == "AGR" else \
                str(rs.choice(WD.REGIONS, p=WD.REGION_W / WD.REGION_W.sum()))
            event, edate = "Full appraisal", day
            if rs.random() < DESK_SHARE and day < dt.date(2025, 6, 1):
                event = "Desk review"
                edate = dt.date(2025, 7, 2) + dt.timedelta(days=int(rs.integers(0, 520)))
            rate = rs.uniform(5.05, 6.45) if b == "CRE" else rs.uniform(4.55, 5.95)
            rows.append({"loan_number": ("CM" if b == "CRE" else "AG") + "%06d" % ids[i], "book": WD.BOOK_NAME[b],
                         "property_type": PTYPE[kind], "property_location": loc, "appraisal": day,
                         "appraised_value_cad": val, "balance_cad": round(float(d["B"][i]), 2), "event": event,
                         "event_date": edate, "interest_rate_pct": round(float(rate), 2), "s": int(d["s"][i]),
                         "kind": kind})
        out[b] = rows
    return out


def tape(target, L, rs):
    T = tape_rows(L, rs)
    rows = T["CRE"] + T["AGR"]
    rows.sort(key=lambda r: r["loan_number"])
    with open(os.path.join(target, F["tape"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(TAPE_COLS)
        for r in rows:
            w.writerow((r["loan_number"], r["book"], r["property_type"], r["property_location"],
                        fmt_date(r["appraisal"]), "%.0f" % r["appraised_value_cad"], "%.2f" % r["balance_cad"],
                        r["event"], fmt_date(r["event_date"]), "%.2f" % r["interest_rate_pct"]))
    tot = {b: (len(T[b]), float(sum(r["balance_cad"] for r in T[b]))) for b in ("CRE", "AGR")}
    return tot, T


# ------------------------------------------------------------------------------------------- the property series
REG_COLS = ("quarter", "property_type", "index_value", "appraisals_in_quarter", "release_date")
NAT_COLS = ("series_code", "sector", "basis", "period_end", "index_value", "release_date")
NAT_BASE = {"office": 1.3184, "retail": 1.2611, "industrial": 1.2947, "farm": 1.4372}   # the 2006Q1 level, base 2001Q4
NAT_CODE = {("office", "appr"): "CPI-OFF-A", ("office", "txn"): "CPI-OFF-T", ("retail", "appr"): "CPI-RET-A",
            ("retail", "txn"): "CPI-RET-T", ("industrial", "appr"): "CPI-IND-A", ("industrial", "txn"): "CPI-IND-T",
            ("farm", "appr"): "PFL-APR", ("farm", "txn"): "PFL-SAL"}
REVISED = ("office", "txn", C.NQ - 2, 1.0043)              # the first estimate of 2026Q3, revised in the next release
FARM_QUARTERLY = 2012


def release(t, lag_days):
    """The release date of quarter t's value: lag_days after the quarter's end, moved off a weekend."""
    d = qdates(t)[1] + dt.timedelta(days=lag_days)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def regional(target, V, rs):
    lines = []
    for kind in ("office", "retail", "industrial", "farm"):
        v = V["loc_" + kind]["appr"]
        lvl = 100.0 * np.exp(v - v[0])
        base = {"office": 64, "retail": 51, "industrial": 47, "farm": 118}[kind]
        for t in range(C.NQ):
            seas = 1.0 + 0.18 * math.sin(2 * math.pi * ((t % 4) - 1) / 4.0)
            cnt = int(rs.poisson(base * seas * (1 + 0.012 * (t / 4.0))))
            lines.append((WD.quarter_label(t), PTYPE[kind], "%.2f" % lvl[t], cnt, release(t, 8).isoformat()))
    lines.sort(key=lambda r: (r[0], ["Office", "Retail", "Industrial", "Farmland"].index(r[1])))
    with open(os.path.join(target, F["regional"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(REG_COLS)
        w.writerows(lines)
    return len(lines)


def national(target, V):
    lines = []
    for kind in ("office", "retail", "industrial", "farm"):
        nat = V["nat_" + kind]
        base = nat["appr"][0] - math.log(NAT_BASE[kind])
        for basis in ("appr", "txn"):
            x = nat[basis]
            label = {"appr": "Appraisal-based", "txn": "Sale-price" if kind == "farm" else "Transaction-based"}[basis]
            sector = "Farmland (Prairie provinces)" if kind == "farm" else PTYPE[kind]
            for t in range(C.NQ):
                year, q = C.Q0 + t // 4, t % 4 + 1
                if kind == "farm" and year < FARM_QUARTERLY and q in (1, 3):
                    continue
                lag = 11 if kind == "farm" else 13
                lvl = 100.0 * math.exp(x[t] - base)
                rel = release(t, lag)
                if (kind, basis, t) == REVISED[:3]:
                    lines.append((NAT_CODE[(kind, basis)], sector, label, qdates(t)[1].isoformat(),
                                  "%.2f" % (lvl * REVISED[3]), rel.isoformat()))
                    rel = release(t + 1, lag)
                lines.append((NAT_CODE[(kind, basis)], sector, label, qdates(t)[1].isoformat(), "%.2f" % lvl,
                              rel.isoformat()))
    with open(os.path.join(target, F["national"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(NAT_COLS)
        w.writerows(lines)
    return len(lines)


# ---------------------------------------------------------------------------------------------- the default record
REC_COLS = ("book", "year", "loans_performing_1_jan", "defaults_in_year", "row_type", "note")
TRANSFER = (2011, 9)          # farm-commercial loans moved from Commercial real estate to Agriculture on 1 January


def record(target, R):
    lines = []
    for b in WD.ORDER:
        for j, y in enumerate(C.YEARS):
            name = WD.BOOK_NAME[b] if not (b == "VEH" and y < WD.RENAME_YEAR) else WD.OLD_VEH
            lines.append((name, y, int(R[b]["n"][j]), int(R[b]["d"][j]), "Annual", ""))
    y, k = TRANSFER
    lines.append((WD.BOOK_NAME["CRE"], y, k, "", "Transfer out",
                  "Mixed farm and commercial security moved to Agriculture; included in the annual rows"))
    lines.append((WD.BOOK_NAME["AGR"], y, k, "", "Transfer in",
                  "From Commercial real estate on 1 January; included in the annual row"))
    lines.sort(key=lambda r: (r[1], r[0], r[4]))
    with open(os.path.join(target, F["record"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(REC_COLS)
        w.writerows(lines)
    return len(lines)


# ----------------------------------------------------------------------------- the deposit rate sheet (distractor)
DEP_PRODUCTS = [("CHQ-PLUS", "Chequing Plus", 0), ("SAV-HI", "High Interest Savings", 0),
                ("TFSA-SAV", "TFSA Savings", 0), ("RRSP-SAV", "RRSP Savings", 0),
                ("TD-1", "Term deposit 1 year", 12), ("TD-2", "Term deposit 2 years", 24),
                ("TD-3", "Term deposit 3 years", 36), ("TD-5", "Term deposit 5 years", 60),
                ("TD-90", "Term deposit 90 days", 3), ("TD-180", "Term deposit 180 days", 6),
                ("YTH-SAV", "Youth Savings", 0), ("BUS-SAV", "Business Savings", 0)]
DEP_BASE = [0.05, 2.10, 2.00, 1.90, 3.10, 3.20, 3.30, 3.45, 2.45, 2.80, 2.25, 1.65]
DEP_DATES = ["2026-01-12", "2026-03-16", "2026-04-20", "2026-06-08", "2026-07-27", "2026-09-14", "2026-10-30",
             "2026-12-14"]
DEP_MOVE = [0.0, -0.25, 0.0, -0.15, 0.10, 0.0, -0.20, 0.0]


def deposits(target, rs):
    lines = []
    shift = 0.0
    for di, d in enumerate(DEP_DATES):
        shift += DEP_MOVE[di]
        for pi, (code, name, term) in enumerate(DEP_PRODUCTS):
            if di > 0 and DEP_MOVE[di] == 0.0 and rs.random() < 0.7:
                continue
            k = 0.2 if code == "CHQ-PLUS" else (0.85 if term == 0 else 1.0)
            rate = max(0.01, DEP_BASE[pi] + k * shift + float(rs.normal(0, 0.03)))
            mn = {0: "0", 3: "1000", 6: "1000", 12: "500", 24: "500", 36: "500", 60: "500"}[term]
            lines.append((d, code, name, term if term else "", "%.2f" % rate, mn))
    with open(os.path.join(target, F["deposits"]), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("effective_date", "product_code", "product_name", "term_months", "posted_rate_pct",
                    "minimum_balance_cad"))
        w.writerows(lines)
    return len(lines)


def res_total(rs):
    """Residential mortgages are not in any loan-level export: the book's count and balance from the servicing
    system's control total."""
    n = C.NLOANS["RES"]
    return n, float(np.round(np.exp(rs.normal(12.32, 0.48, size=n)), 2).sum())


def write_all(target):
    TW, V, L, R = WD.world()
    tot = {}
    t1, nrows = panel(target, TW, np.random.default_rng(WD.TEX + 1))
    tot.update(t1)
    t2, _ = tape(target, L, np.random.default_rng(WD.TEX + 2))
    tot.update(t2)
    tot["RES"] = res_total(np.random.default_rng(WD.TEX + 3))
    regional(target, V, np.random.default_rng(WD.TEX + 4))
    national(target, V)
    record(target, R)
    deposits(target, np.random.default_rng(WD.TEX + 5))
    return tot, nrows
