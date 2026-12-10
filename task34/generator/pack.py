"""The system exports in target/: the loan-month ledger, the loan register, the business relationship summaries,
the published trade-weighted index, the civil defence declarations, the branch network and ANZSIC class lookups,
and the marketing calendar (the golden never reads it). Rows come from world.py; nothing here decides a figure.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
LEGACY = {"CUR": "C", "ARR": "A", "DEF": "D", "WOF": "W", "PDO": "P", "MAT": "M", "TRF": "T"}


def _dates(fmt):
    return {t: (d.strftime("%d/%m/%Y") if t < WD.MIGRATION_T else d.isoformat()) if fmt == "ledger" else d.isoformat()
            for t, d in WD.ME.items()}


DATE_L = _dates("ledger")


def _due(year_month_t, day):
    d = WD.ME[year_month_t]
    return dt.date(d.year, d.month, int(day))


def _lead(t_d, day):
    """The first unpaid due date of a default reached in month t_d: the latest due date at least 90 days before the
    month's end."""
    lim = WD.ME[t_d] - dt.timedelta(days=90)
    for k in range(1, 6):
        due = _due(t_d - k, day)
        if due <= lim:
            return due
    return _due(t_d - 3, day)


def ledger_rows(b, W, X, rng):
    """One book's ledger rows as arrays: loan number, month, product, scheduled balance, days past due, status."""
    w, x = W[b], X[b]
    n = w["n"]
    o = w["o"]
    t0 = np.maximum(o, 0)
    t1 = WD.last_month(w)
    dflt = w["defaulted"] & (w["exit_t"] < C.T_OBS)
    pay = (w["exit_t"] < C.T_OBS) & ~w["defaulted"] & (w["exit_t"] < o + C.TERM)
    mat = (o + C.TERM - 1 <= C.T_OBS - 1) & ~dflt & ~pay
    early = dflt & (w["exit_t"] - o < 3)
    # collections rows after a default reached by days past due, ended by a write-off or by December 2026
    post = np.where(dflt & ~early, rng.integers(3, 9, n), 0)
    post = np.minimum(post, C.T_OBS - 1 - t1)
    L = (t1 - t0 + 1) + post
    idx = np.repeat(np.arange(n), L)
    start = np.repeat(t0, L)
    off = np.arange(len(idx)) - np.repeat(np.cumsum(L) - L, L)
    t = start + off
    age = t - o[idx]
    bal = WD.annuity_balance(w["amount"][idx], age)
    after = t > t1[idx]
    status = np.full(len(idx), "CUR", object)
    dpd = np.zeros(len(idx), np.int32)
    # the exit month
    ex = t == t1[idx]
    status[ex & pay[idx]] = "PDO"
    bal[ex & pay[idx]] = 0.0
    status[ex & mat[idx]] = "MAT"
    bal[ex & mat[idx]] = 0.0
    status[ex & early[idx]] = "WOF"
    bal[ex & early[idx]] = 0.0
    # arrears before each default reached by days past due (2019 to 2026, and early 2027 on the December rows),
    # days past due from the first unpaid due date; the default month at 90 days or more
    first = {}
    for i in np.nonzero(dflt & ~early)[0]:
        first[i] = (int(w["exit_t"][i]), _lead(int(w["exit_t"][i]), x["day"][i]))
    for i in np.nonzero(X[b]["d27"] >= 0)[0]:
        first[i] = (int(X[b]["d27"][i]), _lead(int(X[b]["d27"][i]), x["day"][i]))
    rowstart = np.cumsum(L) - L
    me = np.array([WD.ME[k].toordinal() for k in range(-72, C.T_ALL + 1)])
    for i, (td, due) in first.items():
        a, k = rowstart[i], L[i]
        tt = t[a:a + k]
        days = me[tt + 72] - due.toordinal()
        lead = (tt < td) & (days > 0)
        dpd[a:a + k][lead] = np.minimum(days[lead], 89)
        status[a:a + k][lead] = "ARR"
        if td <= C.T_OBS - 1:
            at = tt == td
            dpd[a:a + k][at] = np.maximum(days[at], 90)
            status[a:a + k][at] = "DEF"
            bal_d = WD.annuity_balance(w["amount"][i], td - o[i])
            aft = tt > td
            dpd[a:a + k][aft] = days[aft]
            status[a:a + k][aft] = "DEF"
            bal[a:a + k][aft] = bal_d
            if aft.any() and tt[aft][-1] < C.T_OBS - 1:
                last = a + k - 1
                status[last] = "WOF"
                bal[last] = 0.0
    # arrears that cure: a missed instalment paid the next month, now and then two
    plain = (status == "CUR") & ~after
    start_ep = plain & (rng.random(len(idx)) < 0.0055)
    day = x["day"][idx]
    for j in np.nonzero(start_ep)[0]:
        due = _due(int(t[j]), day[j])
        d1 = (WD.ME[int(t[j])] - due).days
        if d1 <= 0:
            continue
        dpd[j] = d1
        status[j] = "ARR"
        if j + 1 < len(idx) and idx[j + 1] == idx[j] and status[j + 1] == "CUR" and rng.random() < 0.15:
            dpd[j + 1] = (WD.ME[int(t[j + 1])] - due).days
            status[j + 1] = "ARR"
    # loans moved to a new number: the old number's last month marked transferred
    loan = x["loan_no"][idx].copy()
    rk = x["rekey_t"][idx]
    moved = (rk >= 0) & (t >= rk)
    loan[moved] = x["new_no"][idx][moved]
    trf = (rk >= 0) & (t == rk - 1)
    status[trf & (status == "CUR")] = "TRF"
    prod = x["product"][idx]
    return {"loan": loan, "t": t, "prod": prod, "bal": np.round(bal, 2), "dpd": dpd, "status": status}


def ledger(out, W, X):
    rng = np.random.default_rng(WD.TEX + 10)
    parts = [ledger_rows(b, W, X, rng) for b in C.BOOKS]
    R = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    # a payment reversal re-run after month end leaves a second row for the month, the month-end row standing
    cur = np.nonzero(R["status"] == "CUR")[0]
    dup = cur[rng.random(len(cur)) < 0.0022]
    dup = dup[R["t"][dup] >= 0]
    extra = {k: v[dup].copy() for k, v in R.items()}
    extra["status"] = np.full(len(dup), "ARR", object)
    extra["dpd"] = rng.integers(1, 10, len(dup)).astype(np.int32)
    order_main = np.lexsort((R["loan"], R["t"]))
    order_extra = np.lexsort((extra["loan"], extra["t"]))
    key = np.concatenate([R["t"][order_main] * 2, extra["t"][order_extra] * 2 + 1])
    cat = {k: np.concatenate([R[k][order_main], extra[k][order_extra]]) for k in R}
    o = np.argsort(key, kind="stable")
    cat = {k: v[o] for k, v in cat.items()}
    tt = cat["t"]
    st = cat["status"]
    legacy = tt < WD.MIGRATION_T
    st = np.where(legacy, np.vectorize(LEGACY.get)(st), st)
    df = pd.DataFrame({"loan_no": cat["loan"], "month_end": [DATE_L[k] for k in tt], "product": cat["prod"],
                       "sched_balance_nzd": cat["bal"], "days_past_due": cat["dpd"], "status": st})
    df.to_csv(os.path.join(out, F["ledger"]), index=False, float_format="%.2f", lineterminator="\n")
    return len(df)


def register(out, W, X):
    rows = []
    for b in C.BOOKS:
        w, x = W[b], X[b]
        code = WD.BOOK_CODE[b]
        br = WD.BOOK_BRANCHES[b]
        for i in range(w["n"]):
            o = int(w["o"][i])
            wd = WD.ME[o].replace(day=int(x["day"][i]))
            bri = br[x["branch"][i]]
            branch = bri[0] if o < WD.RECODE_T else bri[1]
            written = wd.strftime("%d/%m/%Y") if o < WD.MIGRATION_T else wd.isoformat()
            cust = str(x["cust"][i]) if b in ("trade", "agri") else ""
            anz = x["anzsic"][i] if b in ("trade", "agri") else ""
            rate = "%.2f" % (100.0 * w["p_app"][i])
            rows.append((x["loan_no"][i], cust, code, x["product"][i], branch, written, "%.2f" % w["amount"][i],
                         C.TERM, WD.GRADE[w["grade"][i]], rate, anz, ""))
            tm = int(x["rekey_t"][i])
            if tm >= 0:
                nd = WD.ME[tm].replace(day=int(x["day"][i]))
                amt = WD.annuity_balance(w["amount"][i], tm - o - 1)
                br2 = bri[0] if tm < WD.RECODE_T else bri[1]
                nw = nd.strftime("%d/%m/%Y") if tm < WD.MIGRATION_T else nd.isoformat()
                rows.append((x["new_no"][i], cust, code, x["product"][i], br2, nw, "%.2f" % amt, C.TERM - (tm - o),
                             WD.GRADE[w["grade"][i]], rate, anz, x["loan_no"][i]))
    rows.sort(key=lambda r: r[0])
    with open(os.path.join(out, F["register"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["loan_no", "customer_no", "book", "product", "branch", "written", "amount_nzd", "term_months",
                     "risk_grade", "approval_rate_pct", "anzsic", "former_loan_no"])
        cw.writerows(rows)
    return len(rows)


def relationship_summary(out, W, X):
    """Business Banking's quarterly relationship summary: per customer and quarter, receipts and payments through the
    customer's accounts by transaction currency, foreign-currency amounts at their NZD value on the day, with the
    number of credits and debits."""
    rng = np.random.default_rng(WD.TEX + 11)
    rows = []
    for b in ("trade", "agri"):
        x = X[b]
        fl = x["flows"]
        for i, (qs, rq, pq, fr, fp) in enumerate(fl["rows"]):
            cust = int(x["cust"][i])
            cc = WD.CCY[fl["ccy"][i]]
            tick = float(np.exp(rng.normal(np.log(6500.0), 0.5)))
            ftick = tick * float(rng.uniform(2.5, 6.0))
            for j, q in enumerate(qs):
                lab = WD.quarter_label(int(q))
                nr, npay = rq[j] - fr[j], pq[j] - fp[j]
                rows.append((cust, lab, "NZD", nr, npay, _count(nr, tick, rng), _count(npay, tick * 0.6, rng)))
                if fr[j] > 0.005 or fp[j] > 0.005:
                    rows.append((cust, lab, cc, fr[j], fp[j], _count(fr[j], ftick, rng), _count(fp[j], ftick, rng)))
    rows.sort(key=lambda r: (r[1], r[0], r[2] != "NZD"))
    with open(os.path.join(out, F["flows"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["customer_no", "quarter", "currency", "receipts_nzd", "payments_nzd", "credits", "debits"])
        for r in rows:
            cw.writerow((r[0], r[1], r[2], "%.2f" % r[3], "%.2f" % r[4], r[5], r[6]))
    return len(rows)


def _count(amount, ticket, rng):
    if amount < 0.005:
        return 0
    return max(1, int(round(amount / ticket * float(np.exp(rng.normal(0, 0.25))))))


def twi(out, X):
    s = X["twi"]
    with open(os.path.join(out, F["twi"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["month", "twi_index"])
        for k, v in enumerate(s):
            y, m = 2000 + k // 12, 1 + k % 12
            cw.writerow(["%d-%02d" % (y, m), "%.2f" % v])
    return len(s)


DECLARATIONS = [
    ("CDEM-2019-04", "Westland District", "2019-03-26", "2019-03-29", "Heavy rain and flooding"),
    ("CDEM-2020-11", "Whangarei District", "2020-07-17", "2020-07-20", "Flooding"),
    ("CDEM-2021-07", "Buller District", "2021-07-16", "2021-07-27", "Heavy rain and flooding"),
    ("CDEM-2022-03", "Gisborne District", "2022-03-23", "2022-03-30", "Heavy rain"),
    ("CDEM-2022-14", "Nelson City", "2022-08-17", "2022-09-01", "Heavy rain and landslides"),
    ("CDEM-2023-01", "Whangarei District", "2023-01-10", "2023-02-07", "Severe flooding and landslides"),
    ("CDEM-2023-02", "Far North District", "2023-01-10", "2023-02-14", "Severe flooding and landslides"),
    ("CDEM-2023-03", "Kaipara District", "2023-01-11", "2023-02-07", "Severe flooding and landslides"),
    ("CDEM-2024-06", "Wairoa District", "2024-06-26", "2024-07-03", "Flooding"),
    ("CDEM-2024-09", "Dunedin City", "2024-10-03", "2024-10-08", "Heavy rain and flooding"),
    ("CDEM-2025-05", "Selwyn District", "2025-05-01", "2025-05-04", "Heavy rain"),
    ("CDEM-2025-11", "Southland District", "2025-10-23", "2025-10-28", "Severe wind"),
    ("CDEM-2026-02", "Gisborne District", "2026-02-05", "2026-03-19", "Severe flooding and landslides"),
    ("CDEM-2026-03", "Wairoa District", "2026-02-05", "2026-03-12", "Severe flooding and landslides"),
    ("CDEM-2026-04", "Hastings District", "2026-02-06", "2026-03-12", "Severe flooding and landslides"),
    ("CDEM-2026-05", "Napier City", "2026-02-06", "2026-03-05", "Severe flooding"),
    ("CDEM-2026-06", "Central Hawke's Bay District", "2026-02-06", "2026-03-12", "Severe flooding and landslides"),
    ("CDEM-2026-09", "Tasman District", "2026-06-27", "2026-07-03", "Heavy rain and flooding"),
]


def declarations(out):
    with open(os.path.join(out, F["decl"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["declaration_ref", "area", "declared", "terminated", "event", "type"])
        for r in DECLARATIONS:
            cw.writerow(list(r) + ["Local state of emergency"])
    return len(DECLARATIONS)


def branches(out):
    with open(os.path.join(out, F["branch"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["branch_code", "code_before_july_2024", "branch_name", "town", "territorial_authority",
                     "region"])
        for old, new, name, town, ta, reg, _ in WD.BRANCHES:
            cw.writerow([new, old, name, town, ta, reg])
    return len(WD.BRANCHES)


def anzsic(out):
    rows = sorted({c for b in WD.ANZSIC.values() for pool in b.values() for c in pool})
    with open(os.path.join(out, F["anzsic"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["anzsic_class", "class_title", "division"])
        div = {"A": "Agriculture, Forestry and Fishing", "C": "Manufacturing", "E": "Construction",
               "F": "Wholesale Trade", "L": "Rental, Hiring and Real Estate Services"}
        for code, title in rows:
            cw.writerow([code, title, div[code[0]]])
    return len(rows)


CAMPAIGNS = [
    ("MKT-25-01", "Summer car loan offer", "Vehicle loans", "Eastern and Northern branches", "2025-01-13", "2025-02-28",
     "Radio, branch posters", 48500),
    ("MKT-25-02", "Solar and EV launch", "Green loans", "Digital", "2025-08-25", "2025-10-31", "Search, social", 126000),
    ("MKT-25-03", "Members' week", "All personal lending", "All branches", "2025-05-12", "2025-05-18",
     "Branch events", 21400),
    ("MKT-25-04", "Online personal loan refresh", "Online personal", "Digital", "2025-03-03", "2025-04-30",
     "Search, display", 88200),
    ("MKT-25-05", "Agribusiness field days", "Agri services", "Hamilton, Palmerston North, Ashburton",
     "2025-06-11", "2025-06-14", "Field days stand", 57300),
    ("MKT-25-06", "Business banking breakfast series", "Trade business", "Auckland, Wellington, Christchurch",
     "2025-09-03", "2025-11-26", "Events", 33900),
    ("MKT-26-01", "Back to school personal loans", "Personal loans", "All branches", "2026-01-19", "2026-02-27",
     "Radio, social", 39800),
    ("MKT-26-02", "Home battery add-on", "Green loans", "Digital", "2026-04-06", "2026-06-30", "Search, installer "
     "partners", 74600),
    ("MKT-26-03", "Members' week", "All personal lending", "All branches", "2026-05-11", "2026-05-17",
     "Branch events", 22900),
    ("MKT-26-04", "Agribusiness field days", "Agri services", "Hamilton, Palmerston North, Ashburton",
     "2026-06-10", "2026-06-13", "Field days stand", 59100),
    ("MKT-26-05", "Spring vehicle offer", "Vehicle loans", "Eastern and Northern branches", "2026-09-07",
     "2026-10-30", "Radio, branch posters", 51700),
    ("MKT-26-06", "Online personal loan rate promotion", "Online personal", "Digital", "2026-10-05", "2026-11-27",
     "Search, display, social", 96400),
]


def marketing(out):
    with open(os.path.join(out, F["mkt"]), "w", newline="") as f:
        cw = csv.writer(f, lineterminator="\n")
        cw.writerow(["campaign_id", "campaign", "product", "where", "start", "end", "channels", "budget_nzd"])
        cw.writerows(CAMPAIGNS)
    return len(CAMPAIGNS)


def write_all(out):
    W, X = WD.world()
    n = {}
    n["ledger"] = ledger(out, W, X)
    n["register"] = register(out, W, X)
    n["flows"] = relationship_summary(out, W, X)
    n["twi"] = twi(out, X)
    n["decl"] = declarations(out)
    n["branch"] = branches(out)
    n["anzsic"] = anzsic(out)
    n["mkt"] = marketing(out)
    return n
