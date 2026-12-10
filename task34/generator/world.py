"""Kowhai Mutual Bank's systems around core.py's world: loan and customer numbers, branches, the register's fields,
the loan ledger's month rows, the business relationship summaries and the published trade-weighted index.

core.py fixes who defaults when and what each loan owes; this module adds what the bank's systems record about it
(arrears as days past due before a default, collections rows after it, a loan moved to a new number, a reversal
re-run, a core-banking migration's two date and status vocabularies) on streams of its own, never the main stream.
"""
import datetime as dt
import functools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402

ORG = "Kowhai Mutual Bank"
AS_OF = "2027-01-11"
PEOPLE = {"cro": "Mackenzie Duncan", "analytics": "Philip Fowler", "controller": "Lisa Bird",
          "chair": "Trevor McGrath", "analyst": "Philip Fowler"}
OTHERS = ["John Pritchard", "Paul Smith", "Bruce Gifford", "Mathew Booker", "Nicholas Ryan", "Gemma Corlett"]
FILES = {
    "ledger": "loan_month_ledger_2019_2026.csv",
    "register": "loan_register.csv",
    "flows": "business_relationship_summary_quarterly.csv",
    "twi": "trade_weighted_index_2000_2026.csv",
    "decl": "civil_defence_declarations_2019_2026.csv",
    "branch": "branch_network.csv",
    "anzsic": "anzsic_classes.csv",
    "policy": "credit_risk_policy_CRP-07_allowance.pdf",
    "rates": "official_cash_rate_and_base_rates.xlsx",
    "staff": "branch_staffing_2026.xlsx",
    "mkt": "marketing_calendar_2025_2026.csv",
}
DISTRACTORS = [FILES["staff"], FILES["mkt"], FILES["rates"]]
BOOK_CODE = {"east": "ED", "north": "ND", "trade": "TB", "agri": "AS", "green": "GR", "online": "OP"}
BOOK_NAME = {"ED": "Eastern district", "ND": "Northern district", "TB": "Trade business", "AS": "Agri services",
             "GR": "Green", "OP": "Online personal"}
GRADE = np.array(["A", "B", "C"])
TEX = C.SEED + 7001          # the texture streams' root; the main stream stays core.py's alone
MIGRATION_T = 27             # April 2021: the core-banking migration (ISO dates and three-letter status codes)
RECODE_T = 66                # July 2024: the regional boundary change renumbers the branches
RATE = 0.089
# branches: (old code, new code, name, town, territorial authority, district, weight in its book)
BRANCHES = [
    ("214", "2140", "Gisborne", "Gisborne", "Gisborne District", "Eastern", 0.27),
    ("217", "2170", "Wairoa", "Wairoa", "Wairoa District", "Eastern", 0.09),
    ("221", "2210", "Napier", "Napier", "Napier City", "Eastern", 0.26),
    ("223", "2230", "Hastings", "Hastings", "Hastings District", "Eastern", 0.29),
    ("226", "2260", "Waipukurau", "Waipukurau", "Central Hawke's Bay District", "Eastern", 0.09),
    ("101", "1010", "Whangarei", "Whangarei", "Whangarei District", "Northern", 0.34),
    ("104", "1040", "Kerikeri", "Kerikeri", "Far North District", "Northern", 0.18),
    ("106", "1060", "Kaitaia", "Kaitaia", "Far North District", "Northern", 0.12),
    ("108", "1080", "Kaikohe", "Kaikohe", "Far North District", "Northern", 0.11),
    ("112", "1120", "Dargaville", "Dargaville", "Kaipara District", "Northern", 0.13),
    ("115", "1150", "Mangawhai", "Mangawhai", "Kaipara District", "Northern", 0.12),
    ("501", "5010", "Auckland Business Centre", "Auckland", "Auckland", "Business banking", 0.52),
    ("503", "5030", "Wellington Business Centre", "Wellington", "Wellington City", "Business banking", 0.27),
    ("505", "5050", "Christchurch Business Centre", "Christchurch", "Christchurch City", "Business banking", 0.21),
    ("511", "5110", "Hamilton Agribusiness", "Hamilton", "Hamilton City", "Business banking", 0.38),
    ("513", "5130", "Palmerston North Agribusiness", "Palmerston North", "Palmerston North City",
     "Business banking", 0.33),
    ("515", "5150", "Ashburton Agribusiness", "Ashburton", "Ashburton District", "Business banking", 0.29),
    ("900", "9000", "Digital", "Auckland", "Auckland", "Digital", 1.0),
]
BOOK_BRANCHES = {"east": [b for b in BRANCHES if b[5] == "Eastern"], "north": [b for b in BRANCHES if b[5] == "Northern"],
                 "trade": [b for b in BRANCHES if b[0] in ("501", "503", "505")],
                 "agri": [b for b in BRANCHES if b[0] in ("511", "513", "515")],
                 "green": [b for b in BRANCHES if b[0] == "900"], "online": [b for b in BRANCHES if b[0] == "900"]}
# ANZSIC 2006 classes on the register: leaning to exports (1), to imports (2) or neither (0), by book
ANZSIC = {
    "trade": {1: [("F3311", "Wool Wholesaling"), ("F3312", "Cereal Grain Wholesaling"),
                  ("F3602", "Meat, Poultry and Smallgoods Wholesaling"), ("F3604", "Fish and Seafood Wholesaling"),
                  ("F3605", "Fruit and Vegetable Wholesaling")],
              2: [("F3491", "Professional and Scientific Goods Wholesaling"), ("F3494", "Other Electrical and "
                  "Electronic Goods Wholesaling"), ("F3712", "Clothing and Footwear Wholesaling"),
                  ("F3501", "Car Wholesaling"), ("F3731", "Furniture and Floor Coverings Wholesaling")],
              0: [("F3331", "Timber Wholesaling"), ("F3739", "Other Goods Wholesaling n.e.c."),
                  ("F3800", "Commission-Based Wholesaling")]},
    "agri": {1: [("C1111", "Meat Processing"), ("C1131", "Milk and Cream Processing"),
                 ("C1133", "Cheese and Other Dairy Product Manufacturing"), ("C1140", "Fruit and Vegetable Processing"),
                 ("C1214", "Wine and Other Alcoholic Beverage Manufacturing")],
             2: [("F3411", "Agricultural and Construction Machinery Wholesaling"), ("C1831", "Fertiliser Manufacturing"),
                 ("F3323", "Industrial and Agricultural Chemical Product Wholesaling"),
                 ("C1921", "Polymer Film and Sheet Packaging Material Manufacturing")],
             0: [("A0510", "Forestry Support Services"), ("A0522", "Shearing Services"),
                 ("A0529", "Other Agriculture and Fishing Support Services"),
                 ("L6620", "Farm Animal and Bloodstock Leasing")]},
}
CCY = ["USD", "AUD", "EUR", "GBP", "JPY", "CNY"]
CCY_P = [0.46, 0.27, 0.11, 0.06, 0.04, 0.06]


def month_end(t):
    """t months after January 2019 (t may be negative) to its month-end date."""
    y, m = 2019 + (t // 12), 1 + (t % 12)
    nxt = dt.date(y + (m == 12), 1 if m == 12 else m + 1, 1)
    return nxt - dt.timedelta(days=1)


ME = {t: month_end(t) for t in range(-72, C.T_ALL + 1)}


def quarter_label(q):
    """q quarters after 2019 Q1 (may be negative)."""
    return "%d-Q%d" % (2019 + q // 4, 1 + q % 4)


def annuity_balance(amount, a):
    """The scheduled balance after a+1 instalments at the book rate over the 60-month term (core.py's formula)."""
    r = RATE / 12
    n = C.TERM
    return amount * ((1 + r) ** n - (1 + r) ** np.clip(a + 1, 0, n)) / ((1 + r) ** n - 1)


@functools.lru_cache(maxsize=1)
def world():
    """core.py's world and everything the bank's systems add to it, built once."""
    W = C.build_world()
    rng = np.random.default_rng(TEX)
    X = {}
    # loan numbers in the order the loans were written across the six books, with the gaps other products leave
    allo, allb, alli = [], [], []
    for bi, b in enumerate(C.BOOKS):
        n = W[b]["n"]
        allo.append(W[b]["o"])
        allb.append(np.full(n, bi))
        alli.append(np.arange(n))
    o = np.concatenate(allo)
    bb = np.concatenate(allb)
    ii = np.concatenate(alli)
    day = rng.integers(1, 29, len(o))                         # the day of the month each loan was written
    tie = rng.random(len(o))                                  # the order of the loans written on one day
    order = np.lexsort((tie, day, o))
    gap = np.empty(len(o), np.int64)                          # the numbers other products take before each loan
    gap[order] = rng.integers(1, 7, len(o))
    cust = np.empty(len(o), np.int64)
    cust[order] = 4207000 + np.cumsum(rng.integers(1, 5, len(o)))
    for bi, b in enumerate(C.BOOKS):
        m = bb == bi
        w = W[b]
        n = w["n"]
        x = {"day": day[m][np.argsort(ii[m])], "cust": cust[m][np.argsort(ii[m])]}
        br = BOOK_BRANCHES[b]
        p = np.array([q[6] for q in br])
        x["branch"] = rng.choice(len(br), n, p=p / p.sum())
        if b in ("east", "north"):
            x["product"] = np.where(rng.random(n) < 0.38, "VL", "PL")
        else:
            x["product"] = np.full(n, {"trade": "BL", "agri": "AL", "green": "GL", "online": "OL"}[b])
        if b in ("trade", "agri"):
            codes = np.empty(n, object)
            for lean in (0, 1, 2):
                pool = ANZSIC[b][lean]
                k = w["ind"] == lean
                codes[k] = [pool[j][0] for j in rng.integers(0, len(pool), int(k.sum()))]
            x["anzsic"] = codes
        X[b] = x
    # the 2027 defaults of the loans performing at the balance date, drawn on their own stream from the world's
    # 2027 hazards, so the arrears that precede a January or February 2027 default stand on the December 2026 rows
    r27 = np.random.default_rng(TEX + 1)
    for b in C.BOOKS:
        w = W[b]
        h = w["h27"]
        u = r27.random(h.shape)
        v = r27.random(h.shape)
        d = (u < h) & (h > 0)
        pay = (v < C.PAYOUT) & (h > 0) & ~d
        ev = d | pay
        first = np.where(ev.any(1), ev.argmax(1), 99)
        is_d = np.zeros(w["n"], bool)
        hit = first < 12
        is_d[hit] = d[np.arange(w["n"])[hit], first[hit]]
        X[b]["d27"] = np.where(w["perf"] & is_d, C.T_OBS + first, -1)
    # loans moved to a new number inside the bank (a restructure): the month of the move, on the register
    rk = np.random.default_rng(TEX + 2)
    mv_gap = {}
    for b in C.BOOKS:
        w = W[b]
        x = X[b]
        t0 = np.maximum(w["o"], 0)
        t1 = last_month(w)
        # a move never falls in the months of arrears before a default, in 2019 to 2026 or early 2027
        td = np.where(w["defaulted"] & (w["exit_t"] < C.T_OBS), w["exit_t"], np.where(x["d27"] >= 0, x["d27"], 10 ** 6))
        t1 = np.minimum(t1, td - 5)
        # and a loan is moved with a year or more of its term to run
        t1 = np.minimum(t1, w["o"] + C.TERM - 13)
        span = t1 - t0
        pick = (rk.random(w["n"]) < (0.013 if b in ("east", "north", "trade", "agri") else 0.004)) & (span >= 6)
        tm = np.where(pick, t0 + 3 + (rk.random(w["n"]) * np.maximum(span - 4, 1)).astype(int), -1)
        # with NZD 1,000 or more outstanding: a smaller balance is paid down where it stands
        small = pick & (annuity_balance(w["amount"], tm - w["o"] - 1) < 1000.0)
        pick = pick & ~small
        tm = np.where(pick, tm, -1)
        x["rekey_t"] = tm
        mv_gap[b] = rk.integers(1, 9, int(pick.sum()))
    # loan numbers from the one sequence the bank's system issues, in the order loans were written or moved: a moved
    # loan's new number comes from the sequence on the day of the move
    tie_mv = np.random.default_rng(TEX + 5)
    ev_t, ev_d, ev_tie, ev_gap, ev_who = [o], [day], [tie], [gap], [np.arange(len(o))]
    first_mv = len(o)
    mv_of = {}
    for b in C.BOOKS:
        x = X[b]
        k = np.nonzero(x["rekey_t"] >= 0)[0]
        mv_of[b] = (first_mv, k)
        ev_t.append(x["rekey_t"][k])
        ev_d.append(x["day"][k])
        ev_tie.append(tie_mv.random(len(k)))
        ev_gap.append(mv_gap[b])
        ev_who.append(first_mv + np.arange(len(k)))
        first_mv += len(k)
    ev_t, ev_d, ev_tie = np.concatenate(ev_t), np.concatenate(ev_d), np.concatenate(ev_tie)
    ev_gap, ev_who = np.concatenate(ev_gap), np.concatenate(ev_who)
    seq = np.lexsort((ev_tie, ev_d, ev_t))
    number = np.empty(first_mv, np.int64)
    number[ev_who[seq]] = 30184000 + np.cumsum(ev_gap[seq])
    for bi, b in enumerate(C.BOOKS):
        m = bb == bi
        X[b]["loan_no"] = number[:len(o)][m][np.argsort(ii[m])]
        a, k = mv_of[b]
        newno = np.full(W[b]["n"], -1, np.int64)
        newno[k] = number[a:a + len(k)]
        X[b]["new_no"] = newno
    # business relationships: the quarterly summaries by currency, the last four quarters on the observed twelve-month
    # share and the last eight on the twenty-four-month share
    fl = np.random.default_rng(TEX + 3)
    for b in ("trade", "agri"):
        X[b]["flows"] = flows(W[b], X[b], fl)
    X["twi"] = twi_series()
    return W, X


def last_month(w):
    """The last month each loan is on the record: its exit month, its 59th month of age, or December 2026."""
    return np.minimum(np.minimum(w["exit_t"], w["o"] + C.TERM - 1), C.T_OBS - 1)


def flows(w, x, rng):
    """Per business loan's customer: quarterly receipts and payments by currency, the share of receipts in foreign
    currency less the share of payments in foreign currency equal, over the last four quarters, to the world's
    twelve-month reading and, over the last eight, as near the twenty-four-month reading as a share can be."""
    n = w["n"]
    lastq = last_month(w) // 3
    nq = 8 + rng.integers(0, 3, n)                         # quarters each summary keeps: eight to ten
    turn = np.exp(rng.normal(np.log(310000.0), 0.55, n))   # quarterly receipts, NZD
    grow = np.exp(rng.normal(0.03, 0.05, n))               # the last year's turnover over the year before
    pr = rng.uniform(0.88, 1.01, n)                        # payments over receipts
    two = rng.uniform(0.0, 0.14, n)                        # two-way foreign-currency business
    ccy = rng.choice(len(CCY), n, p=CCY_P)
    e12, e24 = w["e_obs12"], w["e_obs24"]
    wA = 1.0 / (1.0 + grow)                                # window A's share of the eight quarters' receipts
    sA = np.clip((e24 - (1 - wA) * e12) / wA, -1, 1)
    rows = []
    for i in range(n):
        qs = np.arange(lastq[i] - nq[i] + 1, lastq[i] + 1)
        seas = 1.0 + 0.08 * np.cos(2 * np.pi * (qs % 4) / 4 + 0.6)
        noise = np.exp(rng.normal(0, 0.12, len(qs)))
        rq = turn[i] * seas * noise
        k = len(qs)
        # windows: B the last four quarters, A the four before, older quarters free around the A share
        win = np.where(np.arange(k) >= k - 4, 2, np.where(np.arange(k) >= k - 8, 1, 0))
        RB = turn[i] * 4.0 * grow[i] / (1.0 + grow[i]) * 2.0
        RA = turn[i] * 4.0 * 1.0 / (1.0 + grow[i]) * 2.0
        rq[win == 2] *= RB / rq[win == 2].sum()
        rq[win == 1] *= RA / rq[win == 1].sum()
        pq = rq * pr[i] * np.exp(rng.normal(0, 0.05, k))
        pq[win == 2] *= pr[i] * RB / pq[win == 2].sum()
        pq[win == 1] *= pr[i] * RA / pq[win == 1].sum()
        fr = np.zeros(k)
        fp = np.zeros(k)
        for wv, s in ((2, e12[i]), (1, sA[i]), (0, float(np.clip(sA[i] + rng.normal(0, 0.08), -1, 1)))):
            m = win == wv
            if not m.any():
                continue
            rho = max(s, 0.0) + two[i] * (1 - abs(s))
            pi = max(-s, 0.0) + two[i] * (1 - abs(s))
            fr[m] = _split(rq[m], rho, rng)
            fp[m] = _split(pq[m], pi, rng)
        rows.append((qs, rq, pq, fr, fp))
    return {"rows": rows, "ccy": ccy}


def _split(tot, share, rng):
    """Foreign-currency amounts by quarter inside each quarter's total, summing to share times the window's total."""
    target = share * tot.sum()
    f = tot * np.clip(share + rng.normal(0, 0.05, len(tot)), 0, 1)
    gap = target - f.sum()
    if gap > 0:
        head = tot - f
        f = f + gap * head / max(head.sum(), 1e-9)
    elif gap < 0:
        f = f + gap * f / max(f.sum(), 1e-9)
    return np.clip(f, 0, tot)


def twi_series():
    """The trade-weighted index as published, monthly January 2000 to December 2026: its history before 2019 in the
    published path's own manner (holds and moves under the same month-to-month movement), level through 2016 to 2018
    at January 2019's published value (the value core.py's world reads for every month before 2019), then the
    published monthly averages from January 2019 as core.py's fx_points gives them."""
    rng = np.random.default_rng(TEX + 4)
    pts = C.fx_points()
    n_pre, flat = 228, 36
    lead = n_pre - flat
    kt, kl = [lead], [0.0]
    hold, lvl, t = False, 0.0, lead
    while t > 0:
        t -= int(rng.integers(10, 26)) if hold else int(rng.integers(5, 15))
        if not hold:
            mv = rng.normal(0, 0.08)
            while abs(mv) < 0.035:
                mv = rng.normal(0, 0.08)
            lvl = 0.6 * lvl + mv
        kt.append(t)
        kl.append(lvl)
        hold = not hold
    path = np.interp(np.arange(lead), kt[::-1], kl[::-1])
    wig = np.zeros(n_pre)
    x = 0.0
    for i in range(n_pre):
        x = C.FX_AR * x + rng.normal(0, C.FX_SD)
        wig[i] = x
    pre = pts[0] * np.exp(np.concatenate([path, np.zeros(flat)]) + wig)
    return np.concatenate([np.round(pre, 2), pts])


def fx_delta_on(twi):
    """core.py's fx_delta read on the index as shipped, its history before 2019 included (core.py's own array starts
    at January 2019 and reads that month's value for every earlier one); 2027 held at December 2026."""
    full = np.concatenate([np.asarray(twi, float), np.full(C.T_ALL - C.T_OBS, float(twi[-1]))]) / C.FX_LEVEL
    off = len(twi) - C.T_OBS

    def fd(t, lag=C.LAG, form="log"):
        t = np.asarray(t)
        a = full[off + t - lag[0]]
        b = full[off + t - lag[1]]
        return np.log(a / b) if form == "log" else a / b - 1.0
    return fd


def fx_for_core(twi):
    """The published index as core.py's array, 2019 to 2027, 2027 held at December 2026 (the policy's setting)."""
    post = np.asarray(twi[-C.T_OBS:], float) / 71.0
    return np.concatenate([post, np.full(C.T_ALL - C.T_OBS, post[-1])])
