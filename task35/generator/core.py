#!/usr/bin/env python3
"""task35 core: which of six stores on the year-end no-receipt refund exception list get a covert refund review in
2027.

The world (a UK homeware and clothing chain of 36 stores, calendar 2024 to 2026):
  * a no-receipt refund at a till is legitimate in three ways only (the chain's refund policy, filed): a web order
    handed back in a store (the till cannot read a web order, so it posts as a no-receipt refund), the refund leg
    of an exchange (the customer buys the replacement at the same till straight after), or the deposit paid back on
    a cancelled special order (the till cannot read the special-order ledger). Every other no-receipt refund is
    fictitious: a register disbursement keyed by staff.
  * web returns reach a store by the web channel's clock (dispatch peaks at the web sales, then a return lag), in
    proportion to the store's catchment intake, which is not its own till sales. The web returns log at the
    distribution centre records each line on arrival, with no store.
  * exchange legs follow the store's own trade; the replacement sale lands at the same till a few minutes later.
    A busy refund till also rings unrelated sales minutes after any refund, so a pairing rule finds chance pairs.
  * special orders at the twelve stores with a home studio: the ledger books each deposit taken and each deposit
    applied at collection, and each store's open deposits at every month end; nothing records a cancellation.
  * fictitious refunds scale with the store's trade (keyed among genuine ones) at a store-specific rate.

The steps (each graded in the decision's words, none needing another's result):
  step1 (hard, S1)  each store's share of the chain's in-store web returns, fitted on the web channel's clock
                    against the store's own trade, not its share of till sales (S1: exposure basis decoupled).
  step2 (hard, S2)  the value of exchange legs at each store, the refund-then-sale pairs netted of the pairs chance
                    makes at that till, from its sales that day and its trade by clock time (S2: chance coincidence).
  step3 (demanding) each studio store's 2026 deposits paid back on cancelled special orders, by the roll-forward of
                    its open deposits (opening, plus taken, less applied, less closing).
  Combine: fictitious value = recorded no-receipt refunds - share x chain web returns in stores - exchange legs -
  deposits paid back; a store gets a covert review where it exceeds the policy's 30,000 pounds a year.

Run: python3 core.py [--diag]   (prints the routes, the battery and the corelib verdict; exit 0 on CORE PASS).
"""
import datetime as dt
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"), "/home/user/sulphur/.claude/skills/stumping"):
    if os.path.exists(os.path.join(p, "corelib.py")):
        sys.path.insert(0, p)
        break
import corelib  # noqa: E402

SEED = 3535
LINE = 30.0                      # thousand pounds a year: the refund policy's review threshold (filed)
D0 = dt.date(2023, 10, 2)        # web dispatch history starts here (a Monday)
A0 = dt.date(2024, 1, 1)         # refund log starts (a Monday)
A1 = dt.date(2026, 12, 31)
Y26 = dt.date(2026, 1, 1)
EASTER = {2024: dt.date(2024, 3, 31), 2025: dt.date(2025, 4, 20), 2026: dt.date(2026, 4, 5)}
BLACK_FRIDAY = {2023: dt.date(2023, 11, 24), 2024: dt.date(2024, 11, 29), 2025: dt.date(2025, 11, 28),
                2026: dt.date(2026, 11, 27)}

# members: the six stores on the exception list (store numbers as the chain writes them)
MEMBERS = ["s104", "s117", "s122", "s131", "s140", "s153"]
# annual own till sales 2026 (thousand pounds), catchment intake share of the chain's in-store web returns,
# exchange legs per pound of own sales, fictitious refunds per pound of own sales, refund-enabled tills, and the
# sales a refund till rings on an average trading day
MEMBER_SET = {
    #        sales   q      e        f        tills  sales/till/day
    "s104": (10000.0, 0.046, 0.0030, 0.00060, 2, 12.0),   # web-heavy catchment, clean
    "s117": (14000.0, 0.050, 0.0026, 0.00640, 2, 13.0),   # web-heavy, fictitious refunds
    "s122": (12000.0, 0.019, 0.0024, 0.00400, 2, 12.0),   # thin web intake, fictitious refunds
    "s131": (20000.0, 0.040, 0.0020, 0.00340, 2, 16.0),  # busy service desk, fictitious refunds
    "s140": (6400.0, 0.026, 0.0058, 0.00000, 2, 7.0),   # quiet, many exchanges, clean
    "s153": (12000.0, 0.030, 0.0050, 0.00050, 2, 11.0),   # busy service desk, many exchanges, clean
}
N_STORES = 36

# the chain's price architecture: every till and web line sits on a price point. A value is placed on its nearest
# tier (log scale); a tier that takes a round price is priced round or at a penny under, the choice read off the
# value's own trailing digits (no draw), round prices commoner up the ladder
TIERS = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15, 17, 18, 20, 23, 25, 28, 30, 35, 40, 45, 50, 60, 70, 75, 80, 90,
                  100, 150], dtype=float)
ROUND_OK = {10, 12, 15, 18, 20, 25, 30, 35, 40, 45, 50, 60, 70, 75, 80, 90, 100, 150}
_EDGES = np.sqrt(TIERS[:-1] * TIERS[1:])


def price_point(v):
    """The price point a value sits on (pounds): its nearest tier, round or a penny under."""
    v = np.asarray(v, dtype=float)
    t = TIERS[np.searchsorted(_EDGES, v)]
    u = np.modf(v * 7919.0)[0]
    p_round = np.where(t >= 60, 1.0, np.where(t >= 20, 0.5, 0.3))     # big-ticket lines in round pounds
    rnd = np.array([x in ROUND_OK for x in t.ravel()]).reshape(t.shape) & (u < p_round)
    return np.where(rnd, t, t - 0.01)


# store numbers: the thirty unlisted stores are drawn and computed under working labels s101 upward (so no stream
# depends on a label) and numbered as the chain writes them, across s101 to s160 with gaps
def store_numbers(working):
    free = [n for n in range(101, 161) if "s%03d" % n not in MEMBERS]
    pick = sorted(np.random.default_rng([SEED, 17]).choice(free, size=len(working), replace=False))
    return {w: "s%03d" % n for w, n in zip(sorted(working), pick)}
MU_W, MU_X, MU_F = 26.0, 19.0, 30.0      # mean refund line value by kind (pounds)
# each member's fictitious rate after the move (per pound of own sales); the base rates above keep the main
# stream's draws, and a member is moved on its own stream (a thinned or topped-up Poisson stream is again Poisson)
F_FINAL = {"s104": 0.00060, "s117": 0.00640, "s122": 0.00483, "s131": 0.00390, "s140": 0.00000, "s153": 0.00000}

# special orders (sofas, made-to-measure curtains and blinds) at the stores with a home studio: a deposit is taken
# on order and applied at collection; a cancelled order's deposit is paid back at the service desk as a no-receipt
# refund (the till cannot read the special-order ledger)
STUDIO_MEMBERS = ["s117", "s140"]
N_STUDIOS = 12
DEP_RATE = 0.008                  # deposits taken a year per pound of own sales
DEP_SHARE = 0.25                  # curtains and blinds: a quarter of the order, to the nearest ten pounds (30 to 100)
ORDER_MU, ORDER_SD = 320.0, 0.45  # curtain and blind order value (pounds), lognormal
SOFA_SHARE, SOFA_DEPOSIT = 0.30, 100.0   # sofa orders take a flat 100 pound deposit
MEAN_DEP = 0.7 * 80.0 + 0.3 * SOFA_DEPOSIT
LEAD_MU, LEAD_SD = 56.0, 0.25     # days from order to collection, lognormal
DELAY_FROM, DELAY_DAYS = dt.date(2026, 9, 1), 35   # the sofa maker's factory move lengthens lead times
P_CANCEL = 0.16
STUDIO_STOP = {"s140": dt.date(2026, 9, 1)}         # the home floor refit: no new orders from this date
L0 = dt.date(2023, 9, 1)          # special orders modelled from here; the ledger's lines start on A0


def days(a, b):
    n = (b - a).days + 1
    return [a + dt.timedelta(i) for i in range(n)]


def closed(d):
    return (d.month == 12 and d.day == 25) or (d.month == 1 and d.day == 1) or d == EASTER.get(d.year)


def own_season(d):
    m, x = d.month, d.day
    if m == 1:
        s = 1.25 if x <= 15 else 0.82
    elif m == 2:
        s = 0.82
    elif m in (3, 4):
        s = 0.95
    elif m in (5,):
        s = 1.0
    elif m == 6:
        s = 1.0 if x < 24 else 1.15
    elif m == 7:
        s = 1.15 if x <= 15 else 1.0
    elif m in (8, 9, 10):
        s = 0.95
    elif m == 11:
        s = 1.05 if x <= 20 else 1.3 + 0.03 * (x - 20)
    else:
        s = 1.6 + 0.03 * x if x <= 23 else (1.6 if x == 24 else 1.5)
    e = EASTER.get(d.year)
    if e and abs((d - e).days) <= 2:
        s *= 1.2
    dow = (0.85, 0.85, 0.9, 0.95, 1.1, 1.45, 0.9)[d.weekday()]
    return s * dow * (1.0 + 0.01 * (d.year - 2024))


def web_season(d):
    m, x = d.month, d.day
    s = 1.0
    bf = BLACK_FRIDAY.get(d.year)
    if bf is not None:
        k = (d - bf).days
        if k == 0:
            s = 5.0
        elif 1 <= k <= 3:
            s = 3.0
        elif 4 <= k <= 10:
            s = 1.8
    if m == 12 and s == 1.0:
        s = 1.5 if x <= 17 else (0.8 if x <= 24 else 2.4)
    if m == 1:
        s = 2.4 if x <= 3 else (1.4 if x <= 15 else 1.0)
    if m == 3 and 9 <= x <= 18:
        s = 3.0
    if m == 5 and 18 <= x <= 24:
        s = 2.2
    if m == 7 and 1 <= x <= 12:
        s = 3.0
    if m == 9 and 14 <= x <= 21:
        s = 2.6
    if m == 10 and 6 <= x <= 12:
        s = 1.8
    dow = (1.2, 1.0, 1.0, 1.0, 0.95, 0.9, 0.95)[d.weekday()]
    return s * dow * (1.32 ** ((d - dt.date(2024, 1, 1)).days / 365.25))


SLOTS_WK = np.array([0.5, 0.7, 0.9, 1.1, 1.3, 1.5, 1.6, 1.5, 1.3, 1.2, 1.2, 1.3, 1.4, 1.3, 1.1, 0.9, 0.7])  # 9:00-17:30
SLOTS_SU = np.array([0.7, 0.9, 1.1, 1.3, 1.4, 1.4, 1.3, 1.2, 1.1, 1.0, 0.8, 0.6])                          # 10:00-16:00


def minutes_of_day(rng, d, n, flat=False):
    """n minute-of-day stamps on a trading day, by the footfall profile (or flat over opening hours)."""
    if d.weekday() == 6:
        w, start = SLOTS_SU, 600
    else:
        w, start = SLOTS_WK, 540
    if flat:
        w = np.ones_like(w)
    slot = rng.choice(len(w), size=n, p=w / w.sum())
    return start + 30.0 * slot + 30.0 * rng.random(n)


# ---------------------------------------------------------------------------------------------------------------
# the world
# ---------------------------------------------------------------------------------------------------------------
def build_world(seed=SEED):
    rng = np.random.default_rng(seed)
    cal = days(A0, A1)
    ndays = len(cal)
    open_ = np.array([not closed(d) for d in cal])
    year = np.array([d.year for d in cal])

    # stores: members fixed, the rest drawn
    others = ["s%03d" % n for n in range(101, 101 + 60) if "s%03d" % n not in MEMBERS][:N_STORES - len(MEMBERS)]
    stores = sorted(MEMBERS + others)
    sales26, q, e, f, tills, tpd = {}, {}, {}, {}, {}, {}
    for s in others:
        sales26[s] = float(np.exp(rng.normal(np.log(8800.0), 0.38)))
        q[s] = sales26[s] ** 0.8 * float(np.exp(rng.normal(0.0, 0.22)))
        e[s] = float(rng.uniform(0.0014, 0.0030))
        f[s] = 0.0
        tills[s], tpd[s] = 3, 30.0
    for s in rng.choice(sorted(others), size=3, replace=False):
        f[s] = float(rng.uniform(0.0002, 0.0007))
    for s, (sv, qv, ev, fv, tv, cv) in MEMBER_SET.items():
        sales26[s], q[s], e[s], f[s], tills[s], tpd[s] = sv, qv, ev, fv, tv, cv
    qm = sum(MEMBER_SET[s][1] for s in MEMBERS)
    qo = sum(q[s] for s in others)
    for s in others:
        q[s] = q[s] / qo * (1.0 - qm)

    # own daily till sales (thousand pounds)
    seas = np.array([own_season(d) for d in cal]) * open_
    norm26 = seas[year == 2026].sum()
    own = {}
    for s in stores:
        base = sales26[s] / norm26
        own[s] = base * seas * np.clip(1.0 + 0.07 * rng.standard_normal(ndays), 0.6, 1.5)

    # web dispatch (chain, thousand pounds a day) and the in-store return stream it feeds
    wcal = days(D0, A1)
    wd = np.array([web_season(d) for d in wcal])
    wd = wd * (1.0 + 0.05 * rng.standard_normal(len(wd)))
    lag = np.arange(0, 41)
    kern = lag ** 1.4 * np.exp(-lag / 6.0)
    kern[:3] = 0.0
    kern /= kern.sum()
    rho = 0.16 * 0.42                         # return rate x share handed back in a store
    wstore = np.zeros(len(wd) + 80)
    glag = np.arange(0, 40)
    gk = glag ** 1.0 * np.exp(-glag / 5.0)
    gk /= gk.sum()
    for i, d in enumerate(wcal):
        gift = 0.55 if ((d.month == 11 and d.day >= 15) or (d.month == 12 and d.day <= 22)) else 0.0
        wstore[i:i + len(kern)] += wd[i] * (1.0 - gift) * kern
        if gift:
            j = (dt.date(d.year, 12, 27) - D0).days
            wstore[j:j + len(gk)] += wd[i] * gift * gk
    wstore = wstore[:len(wd)] * rho
    off = (A0 - D0).days
    wexp = wstore[off:off + ndays].copy()
    # a closed day's hand-backs wait for the next trading day
    for i in range(ndays):
        if not open_[i] and i + 1 < ndays:
            wexp[i + 1] += wexp[i]
            wexp[i] = 0.0
    scale = 2500.0 / wexp[year == 2026].sum()  # chain in-store web returns of about 2.5 million pounds in 2026
    wd = wd * scale
    wexp = wexp * scale

    # refund lines: (store, day index, minute, value, kind) for every no-receipt refund
    rows = []
    for s in stores:
        trail = np.convolve(own[s], np.ones(7) / 7.0)[:ndays]
        for kind, mu, shape, lam in (("W", MU_W, 2.0, q[s] * wexp), ("X", MU_X, 2.5, e[s] * trail * open_),
                                     ("F", MU_F, 3.0, f[s] * own[s])):
            n = rng.poisson(np.maximum(lam, 0.0) * 1000.0 / mu)
            for i in np.nonzero(n)[0]:
                k = int(n[i])
                v = rng.gamma(shape, mu / shape, size=k)
                mins = minutes_of_day(rng, cal[i], k, flat=(kind == "F"))
                for j in range(k):
                    rows.append((s, i, mins[j], float(price_point(v[j])), kind))
    ref = {"store": np.array([r[0] for r in rows]), "day": np.array([r[1] for r in rows]),
           "min": np.array([r[2] for r in rows]), "val": np.array([r[3] for r in rows]),
           "kind": np.array([r[4] for r in rows])}

    # the distribution centre's web returns log: each in-store hand-back arrives one to three days later
    wmask = ref["kind"] == "W"
    arrive = ref["day"][wmask] + rng.integers(1, 4, size=int(wmask.sum()))
    dc = {"arrive": arrive, "val": ref["val"][wmask], "taken": ref["day"][wmask]}

    # till journal 2026 for the six stores' refund tills: sales, plus each exchange's replacement sale
    i26 = np.nonzero(year == 2026)[0]
    till = np.zeros(len(rows), dtype=int)
    journal = {}
    for s in MEMBERS:
        idx = np.nonzero(ref["store"] == s)[0]
        till[idx] = rng.integers(1, tills[s] + 1, size=len(idx))
        sd, sm, sv, st = [], [], [], []
        mean26 = own[s][i26][open_[i26]].mean()
        for i in i26:
            if not open_[i]:
                continue
            for t in range(1, tills[s] + 1):
                n = rng.poisson(tpd[s] * own[s][i] / mean26)
                if n:
                    sd.append(np.full(n, i)); st.append(np.full(n, t))
                    sm.append(minutes_of_day(rng, cal[i], n))
                    sv.append(price_point(np.exp(rng.normal(np.log(28.0), 0.8, size=n))))
        # exchange replacement sales: same till, a few minutes after the refund leg, like for like or dearer
        x = idx[(ref["kind"][idx] == "X") & (year[ref["day"][idx]] == 2026)]
        gap = np.exp(rng.normal(np.log(4.0), 0.6, size=len(x)))
        u = rng.random(len(x))
        ratio = np.where(u < 0.6, 1.0, np.where(u < 0.85, 1.0 + 0.8 * rng.random(len(x)),
                                                0.85 + 0.15 * rng.random(len(x))))
        sd.append(ref["day"][x]); st.append(till[x]); sm.append(ref["min"][x] + gap)
        sv.append(np.where(ratio == 1.0, ref["val"][x], price_point(ref["val"][x] * ratio)))
        journal[s] = {"day": np.concatenate(sd), "till": np.concatenate(st), "min": np.concatenate(sm),
                      "val": np.concatenate(sv)}
    ref["till"] = till

    # members moved to their final fictitious rates, each on its own stream
    keep = np.ones(len(ref["val"]), dtype=bool)
    add = []
    for n_, st in enumerate(MEMBERS):
        rs = np.random.default_rng([SEED, 11, n_])
        fb, ff = f[st], F_FINAL[st]
        idx = np.nonzero((ref["store"] == st) & (ref["kind"] == "F"))[0]
        if ff < fb:
            keep[idx] = rs.random(len(idx)) < ff / fb
        elif ff > fb:
            n = rs.poisson((ff - fb) * own[st] * 1000.0 / MU_F)
            for i in np.nonzero(n)[0]:
                k = int(n[i])
                v = rs.gamma(3.0, MU_F / 3.0, size=k)
                mins = minutes_of_day(rs, cal[i], k, flat=True)
                tl = rs.integers(1, tills[st] + 1, size=k)
                for j in range(k):
                    add.append((st, i, mins[j], float(price_point(v[j])), "F", int(tl[j])))
        f[st] = ff

    # special orders and the deposit ledger, on their own stream
    rd = np.random.default_rng([SEED, 13])
    studios = sorted(STUDIO_MEMBERS + [str(x) for x in rd.choice(sorted(others), size=N_STUDIOS - len(STUDIO_MEMBERS),
                                                                 replace=False)])
    lcal = days(L0, A1)
    i0 = (A0 - L0).days

    def next_open(k):
        while k < len(lcal) and closed(lcal[k]):
            k += 1
        return k

    taken, applied, cancels = [], [], []
    orders = []
    on = 0
    for st in studios:
        mean_dep = MEAN_DEP
        per_day = DEP_RATE * sales26[st] * 1000.0 / mean_dep / 365.0
        stop = STUDIO_STOP.get(st)
        for k, d in enumerate(lcal):
            if closed(d) or (stop is not None and d >= stop):
                continue
            mo = d.month
            sea = 1.3 if mo in (3, 4, 9, 10) else (1.1 if mo == 1 else 0.85)
            n = rd.poisson(per_day * sea * (1.45 if d.weekday() == 5 else 0.92))
            for _ in range(n):
                val = float(np.exp(rd.normal(np.log(ORDER_MU), ORDER_SD)))
                if rd.random() < SOFA_SHARE:
                    dep = SOFA_DEPOSIT
                else:
                    dep = float(min(100.0, max(30.0, 10.0 * round(DEP_SHARE * val / 10.0))))
                lead = float(np.exp(rd.normal(np.log(LEAD_MU), LEAD_SD))) + (DELAY_DAYS if d >= DELAY_FROM else 0)
                on += 1
                oid = "SO%06d" % on
                if rd.random() < P_CANCEL:
                    kc = next_open(k + int(rd.integers(3, max(4, int(lead) - 2))))
                    orders.append((oid, st, k, dep, None, kc))
                else:
                    orders.append((oid, st, k, dep, next_open(k + int(round(lead))), None))
    ndl = len(lcal)
    for oid, st, k, dep, kcol, kc in orders:
        if k >= i0:
            taken.append((oid, st, k - i0, dep))
        if kcol is not None and i0 <= kcol < ndl:
            applied.append((oid, st, kcol - i0, dep))
        if kc is not None and i0 <= kc < ndl:
            cancels.append((oid, st, kc - i0, dep))
    # month-end open deposits by store, December 2023 to December 2026
    month_ends = [dt.date(2023, 12, 31)] + [dt.date(y, m, 1) - dt.timedelta(1) for y in (2024, 2025, 2026)
                                             for m in range(2, 13)] + [dt.date(y, 12, 31) for y in (2024, 2025, 2026)]
    month_ends = sorted(set(month_ends))
    bal = {st: {} for st in studios}
    for me in month_ends:
        km = (me - L0).days
        for st in studios:
            bal[st][me] = 0.0
        for oid, st, k, dep, kcol, kc in orders:
            end = kcol if kcol is not None else kc
            if k <= km < end:
                bal[st][me] += dep
    # the cancelled orders' deposits paid back at the service desk (no-receipt refunds)
    for oid, st, day, dep in cancels:
        mins = minutes_of_day(rd, cal[day], 1)
        tl = int(rd.integers(1, tills[st] + 1))
        add.append((st, day, float(mins[0]), dep, "D", tl))
    for key, col in (("store", 0), ("day", 1), ("min", 2), ("val", 3), ("kind", 4), ("till", 5)):
        ref[key] = np.concatenate([ref[key][keep], np.array([a[col] for a in add], dtype=ref[key].dtype)])
    ledger = {"studios": studios, "taken": taken, "applied": applied, "cancels": cancels, "balance": bal}

    # the chain's store numbers (labels only: every draw above ran under the working labels)
    num = store_numbers(others)
    lab = lambda x: num.get(x, x)
    ref["store"] = np.array([lab(x) for x in ref["store"]])
    stores = sorted(lab(x) for x in stores)
    own, q, e, f, sales26, tills = ({lab(k): v for k, v in dct.items()} for dct in (own, q, e, f, sales26, tills))
    ledger = {"studios": sorted(lab(x) for x in studios),
              "taken": [(o, lab(st), k, dep) for o, st, k, dep in taken],
              "applied": [(o, lab(st), k, dep) for o, st, k, dep in applied],
              "cancels": [(o, lab(st), k, dep) for o, st, k, dep in cancels],
              "balance": {lab(st): b for st, b in bal.items()}}
    return {"cal": cal, "open": open_, "year": year, "stores": stores, "own": own, "q": q, "e": e, "f": f,
            "sales26": sales26, "ref": ref, "dc": dc, "journal": journal, "wd": wd, "wexp": wexp, "tills": tills,
            "ledger": ledger}


def without_deposits(W):
    """The same world with the deposit refunds taken out of the refund log (they are drawn last, on their own
    stream, so nothing else moves)."""
    m = W["ref"]["kind"] != "D"
    W2 = dict(W)
    W2["ref"] = {k: v[m] for k, v in W["ref"].items()}
    return W2


# ---------------------------------------------------------------------------------------------------------------
# value matching, the route the pack's values invite: a web return to the refund lines of its value, an unapplied
# deposit to the refund lines of its value at its store
# ---------------------------------------------------------------------------------------------------------------
def web_match(W):
    """Each 2026 store-route web return (hand-back day in 2026, the arrival placed back two days) against every
    no-receipt refund line of its value at any store one to three days before it was booked in. Returns the shares
    by equal split over the candidates, the shares from returns with exactly one candidate, and the candidate counts."""
    ref, dc, year = W["ref"], W["dc"], W["year"]
    i26 = np.nonzero(year == 2026)[0]
    key = ref["day"].astype(np.int64) * 1000000 + np.round(ref["val"] * 100).astype(np.int64)
    o = np.argsort(key, kind="stable")
    ks, st = key[o], ref["store"][o]
    a = dc["arrive"].astype(np.int64)
    sel = (a - 2 >= i26[0]) & (a - 2 <= i26[-1])
    eq = {x: 0.0 for x in W["stores"]}
    un = {x: 0.0 for x in W["stores"]}
    counts = []
    for ai, vi in zip(a[sel], dc["val"][sel]):
        c = []
        for lag in (1, 2, 3):
            k = (ai - lag) * 1000000 + int(round(vi * 100))
            c.extend(st[np.searchsorted(ks, k):np.searchsorted(ks, k, side="right")])
        counts.append(len(c))
        for x in c:
            eq[x] += vi / len(c)
        if len(c) == 1:
            un[c[0]] += vi
    te, tu = sum(eq.values()), sum(un.values())
    return ({x: v / te for x, v in eq.items()}, {x: (v / tu if tu else 0.0) for x, v in un.items()},
            np.array(counts))


def deposit_match(W, st):
    """Every order at the store with a deposit taken and never applied, against the no-receipt refund lines of the
    deposit's value at the store after the deposit. Returns (orders, exactly one candidate, none, more than one,
    thousand pounds paid back in 2026 by the first match, the same from orders with exactly one candidate)."""
    L, ref, year = W["ledger"], W["ref"], W["year"]
    got = {oid for oid, s_, k, dep in L["applied"] if s_ == st}
    un = [(k, dep) for oid, s_, k, dep in L["taken"] if s_ == st and oid not in got]
    m = ref["store"] == st
    rd_, rv = ref["day"][m], ref["val"][m]
    one = none = more = 0
    first_sum = uniq_sum = 0.0
    for k, dep in un:
        c = np.sort(rd_[(np.abs(rv - dep) < 0.005) & (rd_ > k)])
        if len(c) == 0:
            none += 1
            continue
        if len(c) == 1:
            one += 1
            if year[c[0]] == 2026:
                uniq_sum += dep
        else:
            more += 1
        if year[c[0]] == 2026:
            first_sum += dep
    return len(un), one, none, more, first_sum / 1000.0, uniq_sum / 1000.0


# ---------------------------------------------------------------------------------------------------------------
# step 3: each studio store's 2026 deposits paid back on cancelled special orders, by the roll-forward
# ---------------------------------------------------------------------------------------------------------------
def deposits_back(W, st, route="rollforward"):
    """Thousand pounds of deposits paid back in 2026. rollforward: open deposits at the end of 2025, plus deposits
    taken in 2026, less deposits applied at collection in 2026, less open deposits at the end of 2026. flow: taken
    less applied (the balances left out). unapplied: deposits taken in 2026 on orders with no collection line."""
    L, year = W["ledger"], W["year"]
    t26 = sum(dep for oid, s_, k, dep in L["taken"] if s_ == st and year[k] == 2026)
    a26 = sum(dep for oid, s_, k, dep in L["applied"] if s_ == st and year[k] == 2026)
    b0 = L["balance"][st][dt.date(2025, 12, 31)]
    b1 = L["balance"][st][dt.date(2026, 12, 31)]
    if route == "rollforward":
        return (b0 + t26 - a26 - b1) / 1000.0
    if route == "flow":
        return (t26 - a26) / 1000.0
    got = {oid for oid, s_, k, dep in L["applied"] if s_ == st}
    return sum(dep for oid, s_, k, dep in L["taken"] if s_ == st and year[k] == 2026 and oid not in got) / 1000.0


# ---------------------------------------------------------------------------------------------------------------
# step 3: the chain's 2026 in-store web returns, from the distribution centre's arrivals
# ---------------------------------------------------------------------------------------------------------------
def step3(W, back=2.0, rule="shift"):
    """Thousand pounds of web returns handed back in stores in 2026. back: the days an arrival is placed back by
    (no file states the booking-in lag; the battery reads 0 to 3 days); rule 'calendar' takes arrivals dated 2026 as
    they stand (placed back 0 days)."""
    dc, year = W["dc"], W["year"]
    ndays = len(year)
    a = dc["arrive"].astype(float)
    if rule == "calendar":
        pos = a
    else:
        pos = a - back
    lo = float(np.nonzero(year == 2026)[0][0])
    hi = float(ndays)  # first day after 31 December 2026
    if rule == "spread":       # each arrival spread evenly over the three days it may have been taken on
        tot = 0.0
        for b in (1.0, 2.0, 3.0):
            p = a - b
            tot += dc["val"][(p >= lo) & (p < hi)].sum() / 3.0
        return tot / 1000.0
    return dc["val"][(pos >= lo) & (pos < hi)].sum() / 1000.0


# ---------------------------------------------------------------------------------------------------------------
# step 1: each store's share of the chain's in-store web returns
# ---------------------------------------------------------------------------------------------------------------
def weekly(W, x):
    """Daily array to Monday-to-Sunday weeks (the calendar starts on a Monday)."""
    n = len(x) // 7
    return x[:n * 7].reshape(n, 7).sum(axis=1)


def refunds_daily(W, s):
    ref = W["ref"]
    m = ref["store"] == s
    out = np.zeros(len(W["cal"]))
    np.add.at(out, ref["day"][m], ref["val"][m] / 1000.0)
    return out


def dc_series(W, back=2, rule="shift"):
    """The chain's in-store web returns a day, as the distribution centre's arrivals placed back by `back` days."""
    out = np.zeros(len(W["cal"]) + 5)
    pos = W["dc"]["arrive"] - (0 if rule == "calendar" else back)
    np.add.at(out, pos, W["dc"]["val"] / 1000.0)
    return out[:len(W["cal"])]


def week_thursdays(W):
    cal = W["cal"]
    return [cal[7 * i + 3] for i in range(len(cal) // 7)]


def christmas_weeks(W):
    """The Christmas weeks and the post-Christmas hand-back weeks (a week's Thursday from 20 December to 24 January)."""
    return np.array([(d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 24) for d in week_thursdays(W)])


def step1_design(W, s, back=2, basis="value"):
    """Weekly no-receipt refunds at the store, the chain's weekly in-store web returns (arrivals placed back `back`
    days) and the store's own weekly till sales; basis "count" counts refund lines and returned lines instead."""
    if basis == "value":
        y = weekly(W, refunds_daily(W, s))
        z = weekly(W, dc_series(W, back))
    else:
        ref = W["ref"]
        m = ref["store"] == s
        yd = np.zeros(len(W["cal"]))
        np.add.at(yd, ref["day"][m], 1.0)
        zd = np.zeros(len(W["cal"]) + 5)
        np.add.at(zd, W["dc"]["arrive"] - back, 1.0)
        y, z = weekly(W, yd), weekly(W, zd[:len(W["cal"])])
    return y, z, weekly(W, W["own"][s])


def step1_fit(W, s, years=(2025, 2026), intercept=False, own_lag=False, back=2, control=True, month=False,
              diff=False, drop=None, huber=False, basis="value"):
    """OLS of the store's weekly no-receipt refunds on its own weekly sales and the chain's weekly in-store web
    returns; the coefficient on the chain series is the store's intake share. diff: in first differences; drop
    "christmas": the Christmas and post-Christmas hand-back weeks left out; huber: Huber weights (1.345 robust
    scales); basis "count": lines rather than value."""
    y, z, own = step1_design(W, s, back, basis)
    wk_year = np.array([d.year for d in week_thursdays(W)])
    keep = np.isin(wk_year, years)
    keep[-1] = False        # the part week at the end
    if drop == "christmas":
        keep &= ~christmas_weeks(W)
    cols = [z]
    if control:
        cols.append(own)
        if own_lag:
            cols.append(np.r_[own[0], own[:-1]])
    if intercept and not month:
        cols.append(np.ones_like(z))
    if month:               # a level for each calendar month beside the chain series (the months span a constant)
        wk_month = np.array([d.month for d in week_thursdays(W)])
        for mo in range(1, 13):
            cols.append((wk_month == mo).astype(float))
    X = np.column_stack(cols)
    if diff:                # week-on-week changes, both weeks inside the window
        k = keep[1:] & keep[:-1]
        return float(np.linalg.lstsq(np.diff(X, axis=0)[k], np.diff(y)[k], rcond=None)[0][0])
    X, yy = X[keep], y[keep]
    w = np.ones(len(yy))
    for _ in range(60 if huber else 1):
        sw = np.sqrt(w)
        b = np.linalg.lstsq(X * sw[:, None], yy * sw, rcond=None)[0]
        if huber:
            r = yy - X @ b
            u = np.abs(r) / (1.345 * np.median(np.abs(r - np.median(r))) / 0.6745)
            w = np.where(u <= 1.0, 1.0, 1.0 / np.maximum(u, 1e-12))
    return float(b[0])


def step1_daily(W, s, back=2, years=(2025, 2026)):
    """The same fit on trading days: daily refunds on the chain's daily web returns placed back `back` days and the
    store's daily till sales, no constant."""
    yr = np.array([d.year for d in W["cal"]])
    keep = np.isin(yr, years) & W["open"]
    X = np.column_stack([dc_series(W, back), W["own"][s]])[keep]
    return float(np.linalg.lstsq(X, refunds_daily(W, s)[keep], rcond=None)[0][0])


def residual_lag1(W, s, diff=False):
    """The lag-one autocorrelation of the weekly fit's residuals (2025-26), in levels or in first differences. White
    level errors give about 0 in levels and -0.5 once differenced; errors that wander give about 0 once differenced."""
    y, z, own = step1_design(W, s)
    wk_year = np.array([d.year for d in week_thursdays(W)])
    keep = np.isin(wk_year, (2025, 2026))
    keep[-1] = False
    X = np.column_stack([z, own])
    if diff:
        k = keep[1:] & keep[:-1]
        X, yy = np.diff(X, axis=0)[k], np.diff(y)[k]
    else:
        X, yy = X[keep], y[keep]
    e = yy - X @ np.linalg.lstsq(X, yy, rcond=None)[0]
    return float(np.corrcoef(e[1:], e[:-1])[0, 1])


def outside_loading(W, s, qf, fit_weeks):
    """The weeks a form did not fit on (inside 2025 and 2026): the store's refunds less the form's share of the chain
    series, regressed on the chain series and own trade; the loading left on the chain series (share points) and its
    t. A share is the catchment's, so a right form leaves none."""
    y, z, own = step1_design(W, s)
    wk_year = np.array([d.year for d in week_thursdays(W)])
    keep = np.isin(wk_year, (2025, 2026)) & ~fit_weeks
    keep[-1] = False
    if keep.sum() < 8:
        return 0.0, 0.0
    X = np.column_stack([z, own])[keep]
    yy = (y - qf * z)[keep]
    b = np.linalg.lstsq(X, yy, rcond=None)[0]
    e = yy - X @ b
    se = float(np.sqrt(e @ e / (len(yy) - 2) * np.linalg.inv(X.T @ X)[0, 0]))
    return 100.0 * float(b[0]), float(b[0]) / se


S1_VARIANTS = [
    # (label, kwargs)
    ("2025-26, no constant", dict(years=(2025, 2026))),
    ("2025-26, constant", dict(years=(2025, 2026), intercept=True)),
    ("2025-26, own sales and last week's", dict(years=(2025, 2026), own_lag=True)),
    ("2024-26, no constant", dict(years=(2024, 2025, 2026))),
    ("2024-26, constant", dict(years=(2024, 2025, 2026), intercept=True)),
    ("2026 only, no constant", dict(years=(2026,))),
    ("2025-26, arrivals placed back 1 day", dict(years=(2025, 2026), back=1)),
    ("2025-26, arrivals placed back 3 days", dict(years=(2025, 2026), back=3)),
]


# the further forms a reviewer fits (the judge's rivals among them): each is admitted unless a figure from the files
# shows it wrong (its shares miss the chain's total, or its share leaves a loading on the chain series in the weeks
# it did not fit on)
S1_MORE = [
    ("2025 only, no constant", dict(years=(2025,))),
    ("2025-26, arrivals placed back 0 days", dict(years=(2025, 2026), back=0)),
    ("2025-26, first differences", dict(years=(2025, 2026), diff=True)),
    ("2025-26, Christmas and hand-back weeks left out", dict(years=(2025, 2026), drop="christmas")),
    ("2025-26, Huber weights", dict(years=(2025, 2026), huber=True)),
    ("2025-26, lines rather than value", dict(years=(2025, 2026), basis="count")),
    ("2025-26, daily, arrivals placed back 1 day", dict(daily=True, back=1)),
    ("2025-26, daily, arrivals placed back 2 days", dict(daily=True, back=2)),
    ("2025-26, daily, arrivals placed back 3 days", dict(daily=True, back=3)),
    ("2025-26, calendar-month levels beside the chain series", dict(years=(2025, 2026), month=True)),
    ("2024-26, calendar-month levels beside the chain series", dict(years=(2024, 2025, 2026), month=True)),
]


def step1_all(W, kw):
    if kw.get("daily"):
        return {s: step1_daily(W, s, back=kw.get("back", 2)) for s in W["stores"]}
    return {s: step1_fit(W, s, **kw) for s in W["stores"]}


def fit_weeks(W, kw):
    """The 2025 and 2026 weeks a form fits on."""
    wk_year = np.array([d.year for d in week_thursdays(W)])
    k = np.isin(wk_year, kw.get("years", (2025, 2026)))
    if kw.get("drop") == "christmas":
        k &= ~christmas_weeks(W)
    return k


SURGE = ((2025, 12, 27), (2026, 1, 24))      # the post-Christmas hand-back weeks (a week's Thursday inside)
CALM = ((2026, 1, 25), (2026, 3, 7))         # the six weeks after them, before the March web event
WINTERS = {2026: (SURGE, CALM), 2025: (((2024, 12, 27), (2025, 1, 24)), ((2025, 1, 25), (2025, 3, 7)))}


def surge_weeks(W, winter=2026):
    """The surge and calm weeks a surge difference reads (its fit weeks)."""
    (s0, s1), (c0, c1) = WINTERS[winter]
    thu = week_thursdays(W)
    return np.array([dt.date(*s0) <= d <= dt.date(*s1) or dt.date(*c0) <= d <= dt.date(*c1) for d in thu])


def step1_surge(W, denom="chain", winter=None):
    """A surge-difference share: the store's no-receipt refunds in the post-Christmas hand-back weeks less what its
    own trade predicts (its refunds per pound of till sales in the calm weeks after), over the chain's hand-backs in
    those weeks (denom "chain") or over the chain's own surge excess, its hand-backs less its calm-week rate on trade
    (denom "excess"). winter: 2026 (the 2025-26 winter, the default) or 2025."""
    global SURGE, CALM
    if winter is not None:
        keep = SURGE, CALM
        SURGE, CALM = WINTERS[winter]
        try:
            return step1_surge(W, denom)
        finally:
            SURGE, CALM = keep
    cal = W["cal"]
    n = len(cal) // 7
    thu = [cal[7 * i + 3] for i in range(n)]
    sw = np.array([dt.date(*SURGE[0]) <= d <= dt.date(*SURGE[1]) for d in thu])
    cw = np.array([dt.date(*CALM[0]) <= d <= dt.date(*CALM[1]) for d in thu])
    z = weekly(W, dc_series(W, 2))
    own_all = {st: weekly(W, W["own"][st]) for st in W["stores"]}
    tot_own = sum(own_all.values())
    if denom == "chain":
        d = z[sw].sum()
    else:
        d = z[sw].sum() - z[cw].sum() / tot_own[cw].sum() * tot_own[sw].sum()
    out = {}
    for st in W["stores"]:
        y = weekly(W, refunds_daily(W, st))
        r = y[cw].sum() / own_all[st][cw].sum()
        out[st] = float((y[sw].sum() - r * own_all[st][sw].sum()) / d)
    return out


# ---------------------------------------------------------------------------------------------------------------
# step 2: exchange legs, refund-then-sale pairs netted of chance
# ---------------------------------------------------------------------------------------------------------------
OPEN_MIN = {True: (600.0, 960.0), False: (540.0, 1050.0)}     # Sunday, other days


def pair_table(W, s, horizon=46.0, J=80):
    """For every 2026 no-receipt refund at the store: the gaps and values of the sales at the same till within
    `horizon` minutes after it ("fwd") and before it ("rev"), at its own time and at the placebo times (the same
    clock time 7 days either side, the same day 45 minutes either side, the same moment at the other refund till);
    and what the chance model needs (the qualifying sales at the till that day, the till's trade by clock time)."""
    ref, year, open_, cal = W["ref"], W["year"], W["open"], W["cal"]
    m = np.nonzero((ref["store"] == s) & (year[ref["day"]] == 2026))[0]
    jr = W["journal"][s]
    key = jr["till"] * 1e7 + jr["day"] * 1440.0 + jr["min"]
    o = np.argsort(key)
    key, sval = key[o], jr["val"][o]
    i26 = np.nonzero(year == 2026)[0]
    sun = np.array([d.weekday() == 6 for d in cal])
    ntill = W["tills"][s]
    v = ref["val"][m]
    day, till, mod = ref["day"][m], ref["till"][m], ref["min"][m]
    out = {"val": v, "mod": mod, "day": day, "till": till, "sun": sun[day]}

    def valid(dd, mm):
        ok = (dd >= i26[0]) & (dd <= i26[-1])
        dd = np.clip(dd, 0, len(cal) - 1)
        ok &= open_[dd]
        lo = np.where(sun[dd], OPEN_MIN[True][0], OPEN_MIN[False][0])
        hi = np.where(sun[dd], OPEN_MIN[True][1], OPEN_MIN[False][1])
        return ok & (mm >= lo) & (mm <= hi)

    places = {"own": (day, till, mod), "d-7": (day - 7, till, mod), "d+7": (day + 7, till, mod),
              "m-45": (day, till, mod - 45.0), "m+45": (day, till, mod + 45.0),
              "other": (day, np.where(till == 1, 2, 1), mod)}
    for name, (dd, tt, mm) in places.items():
        ok = valid(dd, mm) if name != "own" else np.ones(len(m), dtype=bool)
        if name == "other":
            ok &= ntill >= 2
        q = tt * 1e7 + dd * 1440.0 + mm
        res = {"ok": ok}
        for direction in ("fwd", "rev"):
            if direction == "fwd":
                i0 = np.searchsorted(key, q, side="right")
            else:
                i0 = np.searchsorted(key, q, side="left") - 1
            gaps = np.full((len(m), J), np.inf)
            vals = np.zeros((len(m), J))
            for j in range(J):
                ii = i0 + j if direction == "fwd" else i0 - j
                ok_i = (ii < len(key)) & (ii >= 0)
                ii = np.clip(ii, 0, len(key) - 1)
                g = (key[ii] - q) if direction == "fwd" else (q - key[ii])
                g = np.where(ok_i & (g <= horizon) & (g > 0), g, np.inf)
                gaps[:, j] = g
                vals[:, j] = sval[ii]
            res[direction] = (gaps, vals)
        out[name] = res
    # chance model inputs: the till's sales that day sorted by value, and the till's trade by clock time
    grp = jr["till"] * 2000 + jr["day"]
    comp = np.sort(grp * 1e6 + jr["val"])
    out["comp"], out["grp"] = comp, till * 2000 + day
    cdf = {}
    for flag in (True, False):
        k = sun[jr["day"]] == flag
        lo, hi = OPEN_MIN[flag]
        grid = np.arange(lo - 60.0, hi + 61.0)
        h = np.searchsorted(np.sort(jr["min"][k]), grid) / max(k.sum(), 1)
        cdf[flag] = (grid, h)
    out["cdf"] = cdf
    return out


def _hit(pt, place, direction, window, floor, band=None):
    gaps, vals = pt[place][direction]
    v = pt["val"][:, None]
    if band is None:
        h = (gaps <= window) & (vals >= floor * v - 1e-9)
    else:
        h = (gaps <= window) & (np.abs(vals - v) <= band * v + 1e-9)
    return h.any(axis=1)


def chance_model(pt, window, floor, direction="fwd"):
    """Each refund's chance of a qualifying sale in the window: the till's sales that day of at least floor x the
    refund's value, times the share of the till's trade that falls in that stretch of the clock."""
    v = pt["val"]
    comp, g = pt["comp"], pt["grp"]
    n = np.searchsorted(comp, g * 1e6 + 999999.0) - np.searchsorted(comp, g * 1e6 + floor * v - 1e-9)
    share = np.zeros(len(v))
    for flag in (True, False):
        k = pt["sun"] == flag
        grid, h = pt["cdf"][flag]
        t0 = pt["mod"][k] if direction == "fwd" else pt["mod"][k] - window
        share[k] = np.interp(t0 + window, grid, h) - np.interp(t0, grid, h)
    return 1.0 - (1.0 - np.clip(share, 0.0, 1.0)) ** n


VALUE_BINS = (0.0, 15.0, 25.0, 35.0, 50.0, 75.0, 1e9)
DAY_PARTS = (0.0, 660.0, 900.0, 1e9)      # opening to 11:00, 11:00 to 15:00, 15:00 to close


def exchange_netted(pt, window, floor, chance="model", direction="fwd", strata=True, cell_mean="value", cells=10,
                    parts=True):
    """Value (thousand pounds) of exchange legs: refund-then-sale pairs net of the pairs chance makes. chance="model"
    gives each refund its own chance from the till's sales that day and its trade by clock time and nets refund by
    refund; a placebo ("d7": the same clock time a week either side, "m45": the same day 45 minutes either side,
    "other": the same moment at the other refund till) nets cell by cell of refund value and time of day."""
    v = pt["val"]
    m0 = _hit(pt, "own", direction, window, floor)
    if chance == "model":
        # each refund's own chance, netted within tenths of the chance scale so that no refund carries a weight
        # of its own: matched value less the chance value, over one less the cell's chance
        p = chance_model(pt, window, floor, direction)
        cell = np.minimum((p * cells).astype(int), cells - 1)
        tot = 0.0
        for c in np.unique(cell):
            k = cell == c
            # the cell's chance: the refund-value-weighted mean of its refunds' chances (or their plain mean)
            ph = float((v[k] * p[k]).sum() / v[k].sum()) if cell_mean == "value" else float(p[k].mean())
            tot += (float((v[k] * m0[k]).sum()) - ph * float(v[k].sum())) / (1.0 - ph)
        return tot / 1000.0, float((v * p).sum() / v.sum())
    places = {"d7": ("d-7", "d+7"), "m45": ("m-45", "m+45"), "other": ("other",), "rev": ("own",)}[chance]
    num, den = np.zeros(len(v)), np.zeros(len(v))
    for pl in places:
        ok = pt[pl]["ok"]
        # the reverse-order baseline: the sale-then-refund pairs at the refund's own till and moment
        bdir = ("rev" if direction == "fwd" else "fwd") if chance == "rev" else direction
        num += _hit(pt, pl, bdir, window, floor) * ok
        den += ok
    good = den > 0
    p_i = np.where(good, num / np.maximum(den, 1), 0.0)
    if strata:
        cell = (np.digitize(v, VALUE_BINS) - 1) * 10 + ((np.digitize(pt["mod"], DAY_PARTS) - 1) if parts else 0)
    else:
        cell = np.zeros(len(v), dtype=int)
    tot, pw, nw = 0.0, 0.0, 0.0
    for c in np.unique(cell):
        k = cell == c
        gk = k & good
        if gk.sum() == 0:
            continue
        ph = float((v[gk] * p_i[gk]).sum() / v[gk].sum())
        Mh, Nh = float((v[k] * m0[k]).sum()), float(v[k].sum())
        tot += (Mh - ph * Nh) / (1.0 - ph)
        pw += ph * Nh
        nw += Nh
    return tot / 1000.0, pw / nw


def exchange_mixture(pt, window, floor, tail=(30.0, 45.0), direction="fwd"):
    """A gap-mixture netting: every refund-to-sale pair at the till with a sale of at least floor x the refund's
    value, weighted by the refund's value, read as a short exchange component over a flat chance floor; the floor
    is the tail's value per minute (tail[0] to tail[1] minutes) and the exchange value is the excess inside the
    window."""
    gaps, vals = pt["own"][direction]
    v = pt["val"][:, None]
    q = vals >= floor * v - 1e-9
    inside = float((v * (q & (gaps <= window))).sum())
    tl = float((v * (q & (gaps > tail[0]) & (gaps <= tail[1]))).sum())
    return (inside - tl / (tail[1] - tail[0]) * window) / 1000.0


def exchange_raw_rev(pt, window, floor):
    return float((pt["val"] * _hit(pt, "own", "rev", window, floor)).sum()) / 1000.0


def exchange_raw(pt, window, floor=None, band=None):
    m0 = _hit(pt, "own", "fwd", window, floor if floor is not None else 0.0, band)
    return float((pt["val"] * m0).sum()) / 1000.0


S2_VARIANTS = [
    ("chance model, 20 min, 0.8 of value", dict(window=20.0, floor=0.8)),
    ("chance model, 15 min, 0.8 of value", dict(window=15.0, floor=0.8)),
    ("chance model, 25 min, 0.8 of value", dict(window=25.0, floor=0.8)),
    ("chance model, 30 min, 0.8 of value", dict(window=30.0, floor=0.8)),
    ("chance model, 40 min, 0.8 of value", dict(window=40.0, floor=0.8)),
    ("chance model, 25 min, 0.7 of value", dict(window=25.0, floor=0.7)),
    ("chance model, 25 min, 0.6 of value", dict(window=25.0, floor=0.6)),
    ("chance model, 20 min, 0.7 of value", dict(window=20.0, floor=0.7)),
    ("other till, 20 min, 0.8 of value", dict(window=20.0, floor=0.8, chance="other")),
    ("other till, 25 min, 0.8 of value", dict(window=25.0, floor=0.8, chance="other")),
    ("other till, 30 min, 0.7 of value", dict(window=30.0, floor=0.7, chance="other")),
    ("other till, 25 min, 0.8, one pooled rate", dict(window=25.0, floor=0.8, chance="other", strata=False)),
]
# further nettings put through the same printed admission test (each is admitted or refused there)
S2_SCREENED = [
    ("a week either side, 25 min, 0.8 of value", dict(window=25.0, floor=0.8, chance="d7")),
    ("45 minutes either side, 25 min, 0.8 of value", dict(window=25.0, floor=0.8, chance="m45")),
    ("chance model, 10 min, 0.8 of value", dict(window=10.0, floor=0.8)),
    ("chance model, 25 min, full value or more", dict(window=25.0, floor=1.0)),
]
S2_REVERSE_BASE = [("reverse-order baseline, 20 min, 0.8 of value", dict(window=20.0, floor=0.8, chance="rev")),
                   ("reverse-order baseline, 25 min, 0.8 of value", dict(window=25.0, floor=0.8, chance="rev")),
                   ("reverse-order baseline, 15 min, 0.8 of value", dict(window=15.0, floor=0.8, chance="rev")),
                   ("reverse-order baseline, 30 min, 0.8 of value", dict(window=30.0, floor=0.8, chance="rev")),
                   ("reverse-order baseline, 30 min, 0.7 of value", dict(window=30.0, floor=0.7, chance="rev")),
                   ("reverse-order baseline, 20 min, 0.7 of value", dict(window=20.0, floor=0.7, chance="rev")),
                   ("reverse-order baseline, 20 min, 0.6 of value", dict(window=20.0, floor=0.6, chance="rev")),
                   ("reverse-order baseline, 20 min, any value", dict(window=20.0, floor=0.0, chance="rev"))]
# the judge's further nettings: no value floor (the policy allows a cheaper replacement), the cell chance as a plain
# mean, twenty cells of chance
S2_MORE = [("chance model, 20 min, any value", dict(window=20.0, floor=0.0)),
           ("chance model, 25 min, any value", dict(window=25.0, floor=0.0)),
           ("chance model, 20 min, 0.8, cell chance a plain mean", dict(window=20.0, floor=0.8, cell_mean="plain")),
           ("chance model, 20 min, 0.8, twenty cells of chance", dict(window=20.0, floor=0.8, cells=20)),
           ("chance model, 30 min, any value", dict(window=30.0, floor=0.0)),
           ("chance model, 40 min, any value", dict(window=40.0, floor=0.0)),
           ("chance model, 30 min, 0.6 of value", dict(window=30.0, floor=0.6)),
           ("chance model, 40 min, 0.6 of value", dict(window=40.0, floor=0.6)),
           ("chance model, 40 min, 0.7 of value", dict(window=40.0, floor=0.7)),
           ("other till, 40 min, any value", dict(window=40.0, floor=0.0, chance="other")),
           ("reverse-order baseline, 30 min, any value", dict(window=30.0, floor=0.0, chance="rev")),
           ("reverse-order baseline, 30 min, any value, value cells only",
            dict(window=30.0, floor=0.0, chance="rev", parts=False)),
           ("reverse-order baseline, 40 min, any value", dict(window=40.0, floor=0.0, chance="rev"))]


S2_BASES = (("chance model", "model"), ("other till", "other"), ("reverse-order baseline", "rev"),
            ("a week either side", "d7"), ("45 minutes either side", "m45"))
S2_WINDOWS = (15.0, 20.0, 25.0, 30.0, 40.0)
S2_FLOORS = (0.0, 0.6, 0.7, 0.8)


def _floor_words(f):
    return "any value" if f <= 0.0 else "%.1f of value" % f


def s2_grid():
    """The reviewer's grid: each chance basis at each window and value floor (the placebo bases also netted in
    value cells only), less every form already listed; the gap mixture keeps its three listed forms (inside every
    graded band at each window and floor tried)."""
    have = {lab for lab, _ in S2_VARIANTS + S2_SCREENED + S2_REVERSE_BASE + S2_MIXTURE + S2_MORE}
    out = []
    for name, ch in S2_BASES:
        for w in S2_WINDOWS:
            for f in S2_FLOORS:
                lab = "%s, %g min, %s" % (name, w, _floor_words(f))
                if lab not in have:
                    out.append((lab, dict(window=w, floor=f, chance=ch) if ch != "model" else dict(window=w, floor=f)))
                if ch != "model":
                    out.append((lab + ", value cells only", dict(window=w, floor=f, chance=ch, parts=False)))
    return out, []


def placebo_hits(pt, kw):
    """Each refund's placebo moments for a netting's basis (the moment a week either side, 45 minutes either side,
    at the other refund till, or the sale-then-refund pairs at its own till): whether a qualifying sale falls in the
    window, with the refund's value cell and part of the day, over the moments the journal holds."""
    ch = kw.get("chance", "other")
    places = {"d7": ("d-7", "d+7"), "m45": ("m-45", "m+45"), "other": ("other",), "rev": ("own",)}[ch]
    hits, cells, parts = [], [], []
    for pl in places:
        ok = pt[pl]["ok"]
        h = _hit(pt, pl, "rev" if ch == "rev" else "fwd", kw["window"], kw["floor"])
        hits.append(h[ok])
        cells.append(np.digitize(pt["val"][ok], VALUE_BINS) - 1)
        parts.append(np.digitize(pt["mod"][ok], DAY_PARTS) - 1)
    return np.concatenate(hits), np.concatenate(cells), np.concatenate(parts)


def stretch_pairs(pt, g0, g1, f0, f1):
    """Refund-to-sale pairs at the till with a gap in (g0, g1] minutes and a sale of f0 to f1 of the refund's value:
    forward (the sale after the refund) and reverse (the sale before it) counts."""
    out = []
    for d in ("fwd", "rev"):
        gaps, vals = pt["own"][d]
        v = pt["val"][:, None]
        h = (gaps > g0) & (gaps <= g1) & (vals >= f0 * v - 1e-9) & (vals < f1 * v - 1e-9)
        out.append(int(h.sum()))
    return out


def completeness(pts, window, floor):
    """What a netting leaves out, read off the till journal: the ten minutes past its window (at its value floor) and
    the fifth of value under its floor (inside its window), pooled over the listed stores. A chance pair is as likely
    before a refund as after it, so forward pairs over reverse ones in a stretch are exchanges; a netting is
    incomplete when a stretch it leaves out holds an excess of three of its standard errors or more."""
    res = []
    for g0, g1, f0, f1, what in ((window, window + 10.0, floor, 1e9, "the 10 minutes past the window"),
                                 (window, window, 0.0, 0.0, None) if floor <= 0.0 else
                                 (0.0, window, max(floor - 0.2, 0.0), floor, "the fifth of value under the floor")):
        if what is None:
            continue
        f = r = 0
        for pt in pts.values():
            a, b = stretch_pairs(pt, g0, g1, f0, f1)
            f, r = f + a, r + b
        res.append((what, f, r, (f - r) / max(np.sqrt(f + r), 1.0)))
    return res
S2_MIXTURE = [("gap mixture, 20 min, 0.8, tail 30 to 45", dict(window=20.0, floor=0.8)),
              ("gap mixture, 15 min, 0.8, tail 30 to 45", dict(window=15.0, floor=0.8)),
              ("gap mixture, 25 min, 0.7, tail 30 to 45", dict(window=25.0, floor=0.7))]

S3_VARIANTS = [("placed back 2 days", dict(back=2.0)), ("placed back 1 day", dict(back=1.0)),
               ("placed back 3 days", dict(back=3.0)), ("spread over 1 to 3 days", dict(rule="spread")),
               ("as booked in (placed back 0 days)", dict(rule="calendar"))]


# ---------------------------------------------------------------------------------------------------------------
# the routes
# ---------------------------------------------------------------------------------------------------------------
def main():
    W = build_world()
    diag = "--diag" in sys.argv
    ref, year = W["ref"], W["year"]
    m26 = year[ref["day"]] == 2026
    stores = W["stores"]

    # truth
    truth = {}
    R = {}
    comp = {}
    for s in MEMBERS:
        k = (ref["store"] == s) & m26
        R[s] = float(ref["val"][k].sum()) / 1000.0
        comp[s] = {c: float(ref["val"][k & (ref["kind"] == c)].sum()) / 1000.0 for c in "WXFD"}
        truth[s] = comp[s]["F"]
    wt_true = float(ref["val"][m26 & (ref["kind"] == "W")].sum()) / 1000.0
    q_true = {s: comp[s]["W"] / wt_true for s in MEMBERS}

    # the chain's in-store web returns (a small ask; it enters every store's remainder)
    wt = {lab: step3(W, **kw) for lab, kw in S3_VARIANTS}
    WT = wt["placed back 2 days"]
    web26 = float(W["wd"][(len(W["wd"]) - len(year)):][year == 2026].sum())

    # step 3: deposits paid back on cancelled special orders, from the ledger alone
    d_gold = {s: (deposits_back(W, s) if s in STUDIO_MEMBERS else 0.0) for s in MEMBERS}
    d_flow = {s: (deposits_back(W, s, "flow") if s in STUDIO_MEMBERS else 0.0) for s in MEMBERS}
    d_unap = {s: (deposits_back(W, s, "unapplied") if s in STUDIO_MEMBERS else 0.0) for s in MEMBERS}
    d_true = {s: comp[s]["D"] for s in MEMBERS}
    dm = {s: deposit_match(W, s) for s in STUDIO_MEMBERS}
    d_first = {s: (dm[s][4] if s in dm else 0.0) for s in MEMBERS}
    d_uniq = {s: (dm[s][5] if s in dm else 0.0) for s in MEMBERS}
    q_eq, q_un, cand = web_match(W)

    # step 1
    sales_tot = sum(W["own"][s][year == 2026].sum() for s in stores)
    own_share = {s: W["own"][s][year == 2026].sum() / sales_tot for s in stores}
    S1_FORMS = S1_VARIANTS + S1_MORE
    q_fits = {lab: step1_all(W, kw) for lab, kw in S1_FORMS}
    q_gold = q_fits[S1_VARIANTS[0][0]]
    fweeks = {lab: fit_weeks(W, kw) for lab, kw in S1_FORMS}
    surge_forms = []
    for winter in (2026, 2025):
        for den, lab in (("chain", "surge difference over the chain's hand-backs"),
                         ("excess", "surge difference over the chain's own surge excess")):
            lw = "%s, %d-%02d winter" % (lab, winter - 1, winter % 100)
            q_fits[lw] = step1_surge(W, den, winter)
            fweeks[lw] = surge_weeks(W, winter)
            surge_forms.append(lw)
    sumq = {lab: sum(v.values()) for lab, v in q_fits.items()}
    q_noctl = step1_all(W, dict(years=(2025, 2026), control=False))
    weeks2526 = fit_weeks(W, {})
    load1 = {lab: {s: outside_loading(W, s, q_fits[lab][s], fweeks[lab]) for s in MEMBERS}
             for lab in q_fits if (weeks2526 & ~fweeks[lab]).sum() >= 8}

    ac_lev = {s: residual_lag1(W, s) for s in MEMBERS}
    ac_fd = {s: residual_lag1(W, s, diff=True) for s in MEMBERS}

    def s1_refusal(lab):
        """A figure from the files that shows the form wrong, or None (admitted)."""
        if dict(S1_FORMS).get(lab, {}).get("diff") and all(ac_fd[m] < -0.25 for m in MEMBERS):
            # first differences suit level errors that wander; their residuals sit nearer -0.5 than 0 at every
            # listed store, the mark of white level errors differenced, which the levels' own residuals confirm
            return ("its residuals' lag-one autocorrelation is %.2f to %.2f at the listed stores (white level errors "
                    "differenced give -0.5; the levels fit's own residuals sit at %.2f to %.2f)" % (
                        min(ac_fd.values()), max(ac_fd.values()), min(ac_lev.values()), max(ac_lev.values())))
        if abs(sumq[lab] - 1.0) >= 0.25:
            return "its shares sum to %.3f of the chain's hand-backs" % sumq[lab]
        if lab in load1:
            st = max(MEMBERS, key=lambda m: abs(load1[lab][m][1]))
            if abs(load1[lab][st][1]) >= 3.0:
                return ("in the weeks it did not fit on, %s's refunds less its share still load %+.2f share points "
                        "of the chain series (t %.1f)" % (st, load1[lab][st][0], load1[lab][st][1]))
        return None
    refused1 = {lab: s1_refusal(lab) for lab in q_fits}
    adm1 = [lab for lab in q_fits if refused1[lab] is None]
    refund_tot = sum(refunds_daily(W, s)[year == 2026].sum() for s in stores)
    refund_share = {s: refunds_daily(W, s)[year == 2026].sum() / refund_tot for s in stores}
    jan = np.array([(d.month == 1) or (d.month == 12 and d.day >= 27) for d in W["cal"]]) & (year == 2026)
    jan_tot = sum(refunds_daily(W, s)[jan].sum() for s in stores)
    jan_share = {s: refunds_daily(W, s)[jan].sum() / jan_tot for s in stores}
    # pooled seasonal: a store's web returns as its own-sales share of the chain's, the level fitted pooled
    q_route = {"golden": q_gold, "hurried": own_share, "over": q_noctl, "rigorous": refund_share,
               "jan": jan_share}

    # step 2
    pts = {s: pair_table(W, s) for s in MEMBERS}
    x_fam = {lab: {s: exchange_netted(pts[s], **kw)[0] for s in MEMBERS} for lab, kw in S2_VARIANTS}
    grid2, mix2 = s2_grid()
    x_ref = {lab: {s: exchange_netted(pts[s], **kw)[0] for s in MEMBERS}
             for lab, kw in S2_SCREENED + S2_REVERSE_BASE + S2_MORE + grid2}
    for lab, kw in S2_MIXTURE + mix2:
        x_ref[lab] = {s: exchange_mixture(pts[s], **kw) for s in MEMBERS}
    s2_kw = dict(S2_VARIANTS + S2_SCREENED + S2_REVERSE_BASE + S2_MIXTURE + S2_MORE + grid2 + mix2)
    # a netting in value cells only assumes a refund's chance is the same at opening as at lunchtime; the basis's own
    # placebo moments test it (a chi-square of equal chance across the three parts of the day within each value cell,
    # pooled over the listed stores)
    part_chance = {}
    for lab, kw in s2_kw.items():
        if kw.get("parts", True) is False:
            hh, cc, dd = [], [], []
            for st in MEMBERS:
                a_, b_, c_ = placebo_hits(pts[st], kw)
                hh.append(a_), cc.append(b_), dd.append(c_)
            hh, cc, dd = np.concatenate(hh), np.concatenate(cc), np.concatenate(dd)
            chi, df, rates = 0.0, 0, []
            for c in np.unique(cc):
                kc = cc == c
                pc = float(hh[kc].mean())
                parts_c = [d for d in np.unique(dd[kc]) if (kc & (dd == d)).sum() > 0]
                for d in parts_c:
                    kd = kc & (dd == d)
                    rates.append(float(hh[kd].mean()))
                    if 0.0 < pc < 1.0:
                        chi += (hh[kd].sum() - pc * kd.sum()) ** 2 / (pc * (1 - pc) * kd.sum())
                df += len(parts_c) - 1
            part_chance[lab] = (min(rates), max(rates), chi, df)
    comp2 = {lab: completeness(pts, kw["window"], kw["floor"]) for lab, kw in s2_kw.items()}
    # a netting with one pooled rate assumes chance is the same for a cheap refund as for a dear one; the other
    # till's chance of a qualifying sale by refund value tests it (a chi-square of equal chance across the value
    # cells, pooled over the listed stores)
    pool_chance = {}
    for lab, kw in s2_kw.items():
        if kw.get("strata", True) is False:
            hits, oks, cells = [], [], []
            for st in MEMBERS:
                pt = pts[st]
                ok = pt[kw.get("chance", "other")]["ok"] if kw.get("chance", "other") in pt else np.ones(len(pt["val"]), bool)
                h = _hit(pt, kw.get("chance", "other"), "fwd", kw["window"], kw["floor"])
                hits.append(h[ok])
                cells.append(np.digitize(pt["val"][ok], VALUE_BINS) - 1)
            hh, cc = np.concatenate(hits), np.concatenate(cells)
            rates = [float(hh[cc == c].mean()) for c in np.unique(cc)]
            pbar_ = float(hh.mean())
            chi = sum(((hh[cc == c].sum() - pbar_ * (cc == c).sum()) ** 2) / (pbar_ * (1 - pbar_) * (cc == c).sum())
                      for c in np.unique(cc))
            pool_chance[lab] = (min(rates), max(rates), chi, len(rates) - 1)
    # where chance alone would pair most of the refund value, the excess a netting reads is the small difference of
    # two large counts and each refund's excess is divided by one less its chance: the value-weighted chance of a
    # qualifying sale in the form's window at its floor over the listed stores, and the share of refund value at a
    # chance of 0.9 or more, read off the till journal; a form at a chance of one half or more is refused
    dom2 = {}
    for lab, kw in s2_kw.items():
        key = (kw["window"], kw["floor"])
        if key not in dom2:
            vv = np.concatenate([pts[st]["val"] for st in MEMBERS])
            pp = np.concatenate([chance_model(pts[st], kw["window"], kw["floor"]) for st in MEMBERS])
            dom2[key] = (float(vv[pp >= 0.9].sum() / vv.sum()), float((vv * pp).sum() / vv.sum()))
    swamped2 = {lab for lab, kw in s2_kw.items() if dom2[(kw["window"], kw["floor"])][1] >= 0.5}
    def _chi_fails(t):
        return t[2] > 3 * t[3] + 6 * np.sqrt(2 * t[3])
    parted2 = {lab for lab in part_chance if _chi_fails(part_chance[lab])}
    adm2 = [lab for lab in s2_kw if all(t[3] < 3.0 for t in comp2[lab]) and lab not in swamped2 and
            lab not in parted2 and not (lab in pool_chance and _chi_fails(pool_chance[lab]))]
    for lab in adm2:
        x_fam.setdefault(lab, x_ref.get(lab))
    x_gold = x_fam[S2_VARIANTS[0][0]]
    pbar = {s: exchange_netted(pts[s], 20.0, 0.8)[1] for s in MEMBERS}
    rev_gold = {s: exchange_netted(pts[s], 20.0, 0.8, direction="rev")[0] for s in MEMBERS}
    x_route = {
        "golden": x_gold,
        "hurried": {s: exchange_raw(pts[s], 10.0, 0.0) for s in MEMBERS},            # raw pairing, 10 min, any value
        "raw10v": {s: exchange_raw(pts[s], 10.0, 0.8) for s in MEMBERS},             # raw, 10 min, 0.8 of value
        "generous": {s: exchange_raw(pts[s], 15.0, 0.7) for s in MEMBERS},           # raw, 15 min, 0.7
        "strict": {s: exchange_raw(pts[s], 3.0, band=0.05) for s in MEMBERS},        # 3 min, value within 5%
        "exact2": {s: exchange_raw(pts[s], 2.0, band=0.0) for s in MEMBERS},         # 2 min, exact value
        "raw5": {s: exchange_raw(pts[s], 5.0, 1.0) for s in MEMBERS},                # 5 min, full value or more
        "raw20": {s: exchange_raw(pts[s], 20.0, 0.8) for s in MEMBERS},
        "raw15": {s: exchange_raw(pts[s], 15.0, 0.8) for s in MEMBERS},
        "exact10": {s: exchange_raw(pts[s], 10.0, band=0.0) for s in MEMBERS},       # same value, 10 min
    }
    x_route["hedge"] = {s: 0.5 * (x_route["hurried"][s] + x_route["raw15"][s]) for s in MEMBERS}

    def fict(qmap, xmap, wt_=WT, dmap=None):
        dm = d_gold if dmap is None else dmap
        return {s: R[s] - qmap[s] * wt_ - xmap[s] - dm[s] for s in MEMBERS}

    gold = fict(q_gold, x_gold)
    if diag:
        print("chain in-store web returns 2026: truth %.1f, step3 %s; web dispatch 2026 %.0f" % (
            wt_true, ", ".join("%s %.1f" % kv for kv in wt.items()), web26))
        print("sum of fitted shares: " + ", ".join("%s %.3f" % kv for kv in sumq.items()) +
              "; no own-sales control %.3f" % sum(q_noctl.values()))
        for s in MEMBERS:
            print("%s R %.1f  W %.1f X %.1f F %.1f | q true %.4f gold %.4f own %.4f refund %.4f jan %.4f noctl %.4f | "
                  "x gold %.1f raw10 %.1f strict %.1f pbar %.3f | F gold %.1f" % (
                      s, R[s], comp[s]["W"], comp[s]["X"], comp[s]["F"], q_true[s], q_gold[s], own_share[s],
                      refund_share[s], jan_share[s], q_noctl[s], x_gold[s], x_route["hurried"][s],
                      x_route["strict"][s], pbar[s], gold[s]))
        others = [s for s in stores if s not in MEMBERS]
        rat = {s: refunds_daily(W, s)[year == 2026].sum() / W["own"][s][year == 2026].sum() for s in stores}
        print("refund/sales 2026: members " + ", ".join("%s %.2f%%" % (s, 100 * rat[s]) for s in MEMBERS) +
              "; others max %.2f%%, median %.2f%%" % (100 * max(rat[s] for s in others),
                                                     100 * float(np.median([rat[s] for s in others]))))
        for lab in q_fits:
            print("  q %-40s " % lab + " ".join("%s %.4f" % (s, q_fits[lab][s]) for s in MEMBERS))
        for lab in list(x_fam) + list(x_ref):
            xm = x_fam.get(lab) or x_ref.get(lab)
            print("  x %-52s " % lab + " ".join("%s %.1f" % (s, xm[s]) for s in MEMBERS))
        print("  x truth" + " " * 51 + " ".join("%s %.1f" % (s, comp[s]["X"]) for s in MEMBERS))
        print("  raw routes: " + "; ".join("%s %s" % (k, " ".join("%.1f" % v[s] for s in MEMBERS)) for k, v in x_route.items()))
        print("refund lines %d (2026 %d); journal rows %d" % (len(ref["val"]), int(m26.sum()),
                                                              sum(len(j["val"]) for j in W["journal"].values())))

    # --- the variant battery: every admitted S1 form, every admitted S2 netting and every reading of the chain's
    # hand-backs stacked at once (step 3 is an identity on the ledger: one answer) ---
    family = {s: [] for s in MEMBERS}
    labels = []
    for l1, l2, l3 in itertools.product(adm1, adm2, list(wt)):
        fm = fict(q_fits[l1], x_fam[l2], wt[l3])
        labels.append("%s | %s | chain total %s" % (l1, l2, l3))
        for s in MEMBERS:
            family[s].append(fm[s])

    # admission tests, printed: a form is refused only on a figure from the files that shows it wrong
    print("Variant battery admission tests")
    print("  (S1: a share is the catchment's, so a form is refused when its shares miss the chain's hand-backs by a "
          "quarter or more, or when, in the 2025-26 weeks it did not fit on, a listed store's refunds less the form's "
          "share still load the chain series by three standard errors or more; every other form is admitted)")
    for lab in q_fits:
        ld = load1.get(lab)
        lt = ("; outside its weeks the largest loading %s %+.2f points (t %.1f)" % (
            max(MEMBERS, key=lambda m: abs(ld[m][1])), *ld[max(MEMBERS, key=lambda m: abs(ld[m][1]))])
              if ld else "; fits every 2025-26 week")
        print("  S1 %-58s shares sum to %.3f%s (%s)" % (
            lab, sumq[lab], lt, "admitted" if refused1[lab] is None else "REFUSED: " + refused1[lab]))
    print("  S1 %-58s shares sum to %.3f (REFUSED: the shares put %.0f per cent more web returns in stores than the "
          "chain handed back)" % ("2025-26, no own-sales control", sum(q_noctl.values()),
                                  100 * (sum(q_noctl.values()) - 1)))
    print("  surge forms against the fits (share %%): " + "; ".join(
        "%s full %.2f, surge weeks left out %.2f, 2024-25 surge %.2f, 2025-26 surge %.2f" % (
            s, 100 * q_gold[s], 100 * q_fits["2025-26, Christmas and hand-back weeks left out"][s],
            100 * q_fits[surge_forms[3]][s], 100 * q_fits[surge_forms[1]][s]) for s in MEMBERS))
    for lw in surge_forms:
        if "excess" in lw:
            fm = fict(q_fits[lw], x_gold)
            print("  what is left under the %s: %s; the set %s" % (
                lw, " ".join("%s %.1f" % (s, fm[s]) for s in MEMBERS),
                "holds" if corelib._calls({"call": "lines", "members": {m: {"lines": [LINE]} for m in MEMBERS}}, fm) ==
                corelib._calls({"call": "lines", "members": {m: {"lines": [LINE]} for m in MEMBERS}}, gold)
                else "moves"))
    print("  (S2: chance pairs are as likely before a refund as after it, so forward pairs over reverse ones in a "
          "stretch of the till journal are exchanges; a netting is refused when a stretch it leaves out, the ten "
          "minutes past its window or the fifth of value under its floor, holds an excess of three standard errors "
          "or more over the six stores)")
    for lab, (lo_, hi_, chi_, df_) in pool_chance.items():
        print("  S2 %-52s the other till's chance of a qualifying sale by refund value runs from %.2f to %.2f "
              "(chi-square of equal chance %.0f on %d degrees of freedom) (%s)" % (
                  lab, lo_, hi_, chi_, df_, "admitted" if lab in adm2 else "REFUSED: one rate nets a dear refund's "
                                                                          "chance from a cheap one's"))
    print("  (S2: a netting is also refused when chance alone would pair a refund more often than not, a value-weighted "
          "chance of a qualifying sale of one half or more over the listed stores in its window at its floor: there "
          "the excess it reads is the small difference of two large counts; and a netting in value cells only when "
          "its own placebo's chance differs across the parts of the day within the value cells, by the test the "
          "pooled rate fails)")
    for lab in s2_kw:
        if lab in pool_chance and lab not in adm2:
            continue
        kw = s2_kw[lab]
        sh_, pb_ = dom2[(kw["window"], kw["floor"])]
        why = ("admitted" if lab in adm2 else
               "REFUSED: chance alone pairs most of the refund value (value-weighted chance %.2f; %.1f per cent of it "
               "at a chance of 0.9 or more)" % (pb_, 100 * sh_) if lab in swamped2 else
               "REFUSED: one rate across the day nets a lunchtime refund's chance from an opening one's (its "
               "placebo's chance by part of the day within the value cells runs from %.2f to %.2f, chi-square of equal "
               "chance %.0f on %d degrees of freedom)" % part_chance[lab] if lab in parted2 else
               "REFUSED: it leaves out exchanges the journal shows")
        print("  S2 %-52s %s; chance of 0.9 or more on %.1f%% of refund value, value-weighted chance %.2f (%s)" % (
            lab, "; ".join("%s %d forward, %d reverse (%.1f se)" % (w_, f_, r_, z_) for w_, f_, r_, z_ in comp2[lab]),
            100 * sh_, pb_, why))
    for l3, v in wt.items():
        print("  chain total %-36s %.1f (admitted: no file holds the booking-in lag)" % (l3, v))
    print("  S3 roll-forward (an identity on the ledger: one answer)  " + "; ".join(
        "%s %.2f (paid back %.2f)" % (s, d_gold[s], d_true[s]) for s in STUDIO_MEMBERS))

    # --- the routes on the members ---
    hurried_m = {"S1": fict(own_share, x_gold), "S2": fict(q_gold, x_route["hurried"])}
    both = fict(own_share, x_route["hurried"])
    lattice = {"S1": hurried_m["S1"], "S2": hurried_m["S2"], "S1+S2": both}
    over = {"S1": fict(q_noctl, x_gold), "S2": fict(q_gold, x_route["exact2"])}
    direct_ratio = float(np.median([refunds_daily(W, s)[year == 2026].sum() / W["own"][s][year == 2026].sum()
                                    for s in stores]))
    direct = {s: R[s] - direct_ratio * W["own"][s][year == 2026].sum() for s in MEMBERS}
    rigorous = fict(own_share, x_route["raw10v"])
    run_routes = {
        "generous": fict(refund_share, x_route["generous"]),
        "calibrated": fict(jan_share, x_route["raw10v"]),
        "hedge": fict({s: 0.5 * (own_share[s] + refund_share[s]) for s in MEMBERS}, x_route["hedge"]),
        "cutoff": fict(own_share, x_route["strict"]),
        "cutoff:2min-exact": fict(own_share, x_route["exact2"]),
        "cutoff:5min-full": fict(own_share, x_route["raw5"]),
        "generous:20min": fict(own_share, x_route["raw20"]),
        "calibrated:own-share": fict(own_share, x_route["raw5"]),
        # value matching: web returns, exchanges and deposits each matched on value
        "cutoff:value-match-equal-split": fict(q_eq, x_route["exact10"], dmap=d_first),
        "cutoff:value-match-unique": fict(q_un, x_route["exact10"], dmap=d_uniq),
    }
    match_s2_right = {"equal split": fict(q_eq, x_gold), "unique matches": fict(q_un, x_gold)}
    ofs = {"S1": fict(jan_share, x_gold), "S2": fict(q_gold, x_route["strict"])}

    # --- step figures ---
    def fam_q(s):
        return ([100.0 * q_fits[l][s] for l in adm1] * 2)[:max(12, len(adm1))]

    def fam_x(s):
        return ([x_fam[l][s] for l in adm2] * 2)[:max(12, len(adm2))]

    keys = ["S1", "S2", "S1+S2"]
    figures = []
    for fid, s, sent in (("q_s104", "s104", "store s104's share of the chain's in-store web returns"),
                         ("q_s122", "s122", "store s122's share of the chain's in-store web returns"),
                         ("q_s131", "s131", "store s131's share of the chain's in-store web returns")):
        hv = 100.0 * own_share[s]
        figures.append({"id": fid, "step": "step1", "sentence": sent, "golden": 100.0 * q_gold[s],
                        "family": fam_q(s), "lattice": {k: (hv if "S1" in k.split("+") else 100.0 * q_gold[s])
                                                         for k in keys},
                        "routes": {"rigorous": hv, "generous": 100.0 * refund_share[s],
                                   "calibrated": 100.0 * jan_share[s],
                                   "hedge": 50.0 * (own_share[s] + refund_share[s]), "cutoff": hv}})
    for fid, s, sent in (("x_s153", "s153", "the value of exchange legs at store s153 in 2026"),
                         ("x_s117", "s117", "the value of exchange legs at store s117 in 2026")):
        hv = x_route["hurried"][s]
        figures.append({"id": fid, "step": "step2", "sentence": sent, "golden": x_gold[s], "family": fam_x(s),
                        "lattice": {k: (hv if "S2" in k.split("+") else x_gold[s]) for k in keys},
                        "routes": {"rigorous": x_route["raw10v"][s], "generous": x_route["generous"][s],
                                   "calibrated": x_route["raw10v"][s], "hedge": x_route["hedge"][s],
                                   "cutoff": x_route["strict"][s]}})
    for fid, s, sent in (("d_s117", "s117", "the deposits store s117 paid back on cancelled special orders in 2026"),
                         ("d_s140", "s140", "the deposits store s140 paid back on cancelled special orders in 2026")):
        figures.append({"id": fid, "step": "step3", "sentence": sent, "golden": d_gold[s],
                        "family": [d_gold[s]] * 12, "lattice": {k: d_gold[s] for k in keys},
                        "routes": {r: d_gold[s] for r in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}})

    for f in figures:
        sid = f["id"].split("_")[1]
        if f["step"] == "step1":
            f["routes"].update({"cutoff:value-match-equal-split": 100.0 * q_eq[sid],
                                "cutoff:value-match-unique": 100.0 * q_un[sid]})
        elif f["step"] == "step2":
            f["routes"].update({"cutoff:value-match-equal-split": x_route["exact10"][sid],
                                "cutoff:value-match-unique": x_route["exact10"][sid]})
        else:
            f["routes"].update({"cutoff:value-match-equal-split": d_first[sid],
                                "cutoff:value-match-unique": d_uniq[sid]})

    members = {s: {"lines": [LINE], "truth": truth[s], "golden": gold[s], "family": family[s],
                   "routes": {"direct": direct[s], "rigorous": rigorous[s]}} for s in MEMBERS}

    # falsification: reverse-order pairs (a sale, then a no-receipt refund at the same till) hold no exchange, so
    # the netted estimator run in reverse should find none; the raw rule finds its chance pairs there
    fal_s = "s131"
    falsification = {"check": "reverse-order pairs at store s131 (a sale, then a no-receipt refund at the same till "
                              "within 20 minutes): no exchange makes one, so the exchange value the netted rule "
                              "finds there is zero",
                     "observes_target": False, "truth": 0.0, "golden": rev_gold[fal_s],
                     "rivals": {"raw pairing, 10 minutes, any value": exchange_raw_rev(pts[fal_s], 10.0, 0.0),
                                "raw pairing, 10 minutes, 0.8 of value": exchange_raw_rev(pts[fal_s], 10.0, 0.8),
                                "raw pairing, 15 minutes, 0.7 of value": exchange_raw_rev(pts[fal_s], 15.0, 0.7)}}

    stumps = {
        "S1": {"axis": "against", "opens": "s122",
               "said_out_loud": "web orders handed back in a store follow the web channel's clock and the store's "
                                "catchment, not the store's own till sales",
               "steps_left": 4, "precedents": ["L85", "L24"],
               "sides": {"over": over["S1"]}, "one_fact_shortcut": {"members": ofs["S1"], "figures": {
                   "q_s104": 100.0 * jan_share["s104"], "q_s122": 100.0 * jan_share["s122"],
                   "q_s131": 100.0 * jan_share["s131"]}}},
        "S2": {"axis": "what", "opens": "s131",
               "said_out_loud": "a busy refund till rings unrelated sales minutes after any refund, so a pairing "
                                "rule finds chance pairs",
               "steps_left": 4, "precedents": ["N07", "L57"],
               "sides": {"over": over["S2"]}, "one_fact_shortcut": {"members": ofs["S2"], "figures": {
                   "x_s153": x_route["strict"]["s153"],
                   "x_s117": x_route["strict"]["s117"]}}},
    }
    steps = {"step1": {"title": "each store's share of the chain's in-store web returns", "stumps": ["S1"]},
             "step2": {"title": "the value of exchange legs at each store", "stumps": ["S2"]},
             "step3": {"title": "each studio store's deposits paid back on cancelled special orders", "stumps": []}}
    spec = {"task": "task35", "rubric": "v6", "call": "lines", "members": members, "stumps": stumps,
            "lattice": lattice, "figures": figures, "falsification": falsification, "run_routes": run_routes,
            "steps": steps}

    # --- value matching, printed and priced on the v6 rubric ---
    figs_, _ = corelib._figures(spec, {})
    shares_ = corelib._shares(corelib._steps(spec))
    gcall_ = corelib._calls(spec, {m: members[m]["golden"] for m in members})
    scorer_ = lambda fs, cr, vo: corelib._score_v6(fs, shares_, cr, vo)
    print("Value matching (the route the pack's values invite)")
    print("  2026 store-route web returns: %d; candidate refund lines of the return's value 1 to 3 days before "
          "booking-in: median %d, mean %.1f, exactly one %.2f%%, none %.2f%%" % (
              len(cand), int(np.median(cand)), cand.mean(), 100 * (cand == 1).mean(), 100 * (cand == 0).mean()))
    print("  shares %%: equal split %s; unique matches %s; golden %s" % (
        " ".join("%s %.3f" % (s, 100 * q_eq[s]) for s in MEMBERS), " ".join("%s %.3f" % (s, 100 * q_un[s]) for s in MEMBERS),
        " ".join("%s %.3f" % (s, 100 * q_gold[s]) for s in MEMBERS)))
    for s in STUDIO_MEMBERS:
        n_, one, none, more, fs_, us_ = dm[s]
        print("  deposits at %s: %d orders taken and never applied; exactly one refund line of the deposit's value at "
              "the store after it %d (%.1f%%), none %d, more than one %d; paid back in 2026 by the first match %.2f, "
              "by unique matches %.2f, golden %.2f" % (s, n_, one, 100.0 * one / max(n_, 1), none, more, fs_, us_,
                                                         d_gold[s]))
    for name in ("cutoff:value-match-equal-split", "cutoff:value-match-unique"):
        mp = run_routes[name]
        sc, _ = corelib._run_route_score(spec, figs_, name, mp, gcall_, scorer_)
        print("  %s: %s; call %s; v6 rubric %.0f" % (name, " ".join("%s %.1f" % (s, mp[s]) for s in MEMBERS),
                                                    "right" if corelib._calls(spec, mp) == gcall_ else "wrong", sc))
    for lab, mp in match_s2_right.items():
        print("  matching shares (%s) with step 2 and step 3 golden: %s; call %s" % (
            lab, " ".join("%s %.1f" % (s, mp[s]) for s in MEMBERS),
            "right" if corelib._calls(spec, mp) == gcall_ else "wrong"))

    # --- the margin, printed ---
    print()
    print("Member figures (thousand pounds of fictitious refunds a year; line %.0f)" % LINE)
    print("| member | truth | golden | family lo..hi | S1 lost | S2 lost | both | S1 over | S2 over | direct | rigorous |"
          " ofs S1 | ofs S2 |")
    for s in MEMBERS:
        print("| %s | %.1f | %.1f | %.1f..%.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f |" % (
            s, truth[s], gold[s], min(family[s]), max(family[s]), lattice["S1"][s], lattice["S2"][s], both[s],
            over["S1"][s], over["S2"][s], direct[s], rigorous[s], ofs["S1"][s], ofs["S2"][s]))
    print("run routes: " + "; ".join("%s %s" % (k, " ".join("%.1f" % v[s] for s in MEMBERS))
                                     for k, v in run_routes.items()))
    # independence: steps 1 and 2 with and without the deposit refunds in the world; step 3 from the ledger alone
    W0 = without_deposits(W)
    q0 = step1_all(W0, dict(years=(2025, 2026)))
    x0 = {s: exchange_netted(pair_table(W0, s), 20.0, 0.8)[0] for s in MEMBERS}
    print("independence: step 1 and step 2 without the deposit refunds in the world (graded figures marked *)")
    print("  share %: " + "; ".join("%s%s %.3f with, %.3f without" % (s, "*" if s in ("s104", "s122", "s131") else "",
                                                                     100 * q_gold[s], 100 * q0[s]) for s in MEMBERS))
    print("  exchange legs: " + "; ".join("%s%s %.2f with, %.2f without" % (
        s, "*" if s in ("s117", "s153") else "", x_gold[s], x0[s]) for s in MEMBERS))
    print("  step 3 reads the special-order ledger only (no refund line, no till journal, no web series): "
          "every lattice point and route files %s" % "; ".join("%s %.2f" % (s, d_gold[s]) for s in STUDIO_MEMBERS))
    print("  step 3 hurried: taken less applied (balances left out) %s; deposits taken in 2026 on orders with no "
          "collection line %s" % ("; ".join("%s %.2f" % (s, d_flow[s]) for s in STUDIO_MEMBERS),
                                  "; ".join("%s %.2f" % (s, d_unap[s]) for s in STUDIO_MEMBERS)))
    c1 = {s: [fict(q_fits[l], x_gold)[s] - gold[s] for l in adm1] for s in MEMBERS}
    c2 = {s: [fict(q_gold, x_fam[l])[s] - gold[s] for l in adm2] for s in MEMBERS}
    cw = {s: [fict(q_gold, x_gold, wt[l])[s] - gold[s] for l in wt] for s in MEMBERS}
    sp1 = {s: max(c1[s]) - min(c1[s]) for s in MEMBERS}
    sp2 = {s: max(c2[s]) - min(c2[s]) for s in MEMBERS}
    spw = {s: max(cw[s]) - min(cw[s]) for s in MEMBERS}
    near = {s: min(abs(v - LINE) for v in family[s] + [gold[s]]) for s in MEMBERS}
    print("the stacked battery (%d readings a store: %d share forms x %d nettings x %d chain totals, step 3 one answer);"
          " worst case at each store:" % (len(labels), len(adm1), len(adm2), len(wt)))
    for s in MEMBERS:
        j = int(np.argmin([abs(v - LINE) for v in family[s]]))
        print("  %s golden %.1f, readings %.1f to %.1f, nearest the line %.1f: %s" % (
            s, gold[s], min(family[s]), max(family[s]), family[s][j], labels[j]))
    print("| member | golden | readings low..high | nearest approach | step 1 range | step 2 range | chain total range |"
          " twice the largest | S1 miss in step-1 ranges | S2 miss in step-2 ranges | held |")
    for s in MEMBERS:
        tw = 2 * max(sp1[s], sp2[s], spw[s])
        print("| %s | %.1f | %.1f..%.1f | %.1f | %.2f | %.2f | %.2f | %.2f | %.1f | %.1f | %s |" % (
            s, gold[s], min(family[s]), max(family[s]), near[s], sp1[s], sp2[s], spw[s], tw,
            abs(lattice["S1"][s] - gold[s]) / max(sp1[s], 1e-9), abs(lattice["S2"][s] - gold[s]) / max(sp2[s], 1e-9),
            "yes" if near[s] > tw else "no"))
    fd_lab = "2025-26, first differences"
    fd_fam = {s: [fict(q_fits[fd_lab], x_fam[l2], wt[l3])[s] for l2 in adm2 for l3 in wt] for s in MEMBERS}
    fd_ok = all(corelib._calls(spec, {m: fd_fam[m][i] for m in MEMBERS}) ==
                corelib._calls(spec, {m: gold[m] for m in MEMBERS}) for i in range(len(fd_fam[MEMBERS[0]])))
    print("first differences, if admitted beside them: shares %s; stacked readings %s; every one files the golden set: "
          "%s" % (" ".join("%s %.3f" % (s, 100 * q_fits[fd_lab][s]) for s in MEMBERS),
                  " ".join("%s %.1f..%.1f" % (s, min(fd_fam[s]), max(fd_fam[s])) for s in MEMBERS),
                  "yes" if fd_ok else "NO"))
    gnear = min(near.values())
    gtw = 2 * max(max(sp1.values()), max(sp2.values()), max(spw.values()))
    print("step ranges, largest over the members: step 1 %.2f, step 2 %.2f, step 3 0.00 (an identity), chain total %.2f"
          % (max(sp1.values()), max(sp2.values()), max(spw.values())))
    print("call: every one of the %d stacked readings files the golden set: %s; nearest approach %.2f (%s) against "
          "twice the largest step range %.2f: %s" % (
              len(labels), "yes" if all(corelib._calls(spec, {m: family[m][i] for m in MEMBERS}) ==
                                        corelib._calls(spec, {m: gold[m] for m in MEMBERS})
                                        for i in range(len(labels))) else "NO",
              gnear, min(near, key=near.get), gtw, "met" if gnear > gtw else "NOT MET"))
    print("falsification: golden %.2f, rivals %s" % (falsification["golden"], falsification["rivals"]))

    # --- the raw pairing grid: a pairing rule with no netting misses the exchanges its window or value rule leaves
    # out and keeps the chance pairs inside it; at some setting the two cancel at a store. The graded stores cross at
    # different settings, so no one rule lands two of step 2's graded figures (scored as corelib scores a route: the
    # family's band with its room, stretched about the golden, never under 3 per cent a side) ---
    global RAW_OK
    xfig = {}
    for f in figures:
        if f["step"] == "step2":
            lo_, hi_ = min(f["family"] + [f["golden"]]), max(f["family"] + [f["golden"]])
            xfig[f["id"]] = {"golden": f["golden"], "band": [lo_ - corelib.BAND_ROOM * (hi_ - lo_),
                                                             hi_ + corelib.BAND_ROOM * (hi_ - lo_)]}
    grid = [("%g min, %s" % (w_, "any value" if f_ == 0 else "%.1f of value or more" % f_), w_, f_, None)
            for w_ in RAW_WINDOWS for f_ in (0.0, 0.5, 0.7, 0.8, 0.9, 1.0)]
    grid += [("%g min, value within %d%%" % (w_, round(100 * b_)), w_, None, b_)
             for w_ in RAW_WINDOWS for b_ in (0.0, 0.05, 0.1, 0.2)]
    def inband(fid, x):
        g_, b_ = xfig[fid]["golden"], xfig[fid]["band"]
        return min(b_[0], g_ * (1 - corelib.BAND_FLOOR)) <= x <= max(b_[1], g_ * (1 + corelib.BAND_FLOOR))
    rawx = {lab: {fid: exchange_raw(pts[fid.split("_")[1]], w_, f_, b_) for fid in xfig} for lab, w_, f_, b_ in grid}
    lands = {lab: [fid for fid in sorted(xfig) if inband(fid, rawx[lab][fid])] for lab in rawx}
    near2 = [lab for lab in rawx if sum(corelib._earned_v6(xfig[fid], rawx[lab][fid]) for fid in xfig) >= 2]
    two = [lab for lab in lands if len(lands[lab]) >= 2]
    RAW_OK = not two
    print("raw pairing grid (%d rules: windows %s minutes; any value, 0.5 to 0.9 of value or full value or more; "
          "value within 0, 5, 10 or 20 per cent): %d land one graded exchange figure (%s), %s" % (
              len(grid), ", ".join("%g" % w_ for w_ in RAW_WINDOWS),
              sum(1 for v in lands.values() if len(v) == 1),
              ", ".join("%s %d" % (fid, sum(1 for v in lands.values() if v == [fid])) for fid in sorted(xfig)),
              "none lands two" if RAW_OK else "two or more: " + "; ".join("%s (%s)" % (l, ", ".join(lands[l]))
                                                                           for l in two)))
    print("  with the house's near-miss stretch (band widened %.1f times about the golden) %d rules land two: %s" % (
        corelib.NEAR_MISS, len(near2), "; ".join(near2) or "none"))
    print()
    return spec


RAW_WINDOWS = (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0)
RAW_OK = True

if __name__ == "__main__":
    rc = corelib.run(main())
    print("%s  no raw pairing lands two exchange figures" % ("PASS" if RAW_OK else "FAIL"))
    sys.exit(rc or (0 if RAW_OK else 1))
