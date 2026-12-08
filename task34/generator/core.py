#!/usr/bin/env python3
"""task34 core: the 2027 expected credit loss of six home-loan books at 31 December 2026.

Arithmetic on this world's own arrays (standard library and numpy, seeded). It builds the lender's process month by
month (repayments, payments in advance, interest-only conversions, revaluations, defaults and mortgagee sales), then
computes every route's figures from what the files will hold and ends on corelib.run(spec). Nothing here reads a
prompt or solves a pack.

Level 4: steps 1 and 2 are the hard steps (S1, S2). Step 3, loss given default, is an independent step on the basis
the allowance policy files (the expected shortfall of the sale price about each security's indexed valuation; the
spread is left to the records, where the repeat valuations show it widening with a valuation's age). The
realised-loss regressions a run might fit instead are run below as TWO_STAGE, each printed with the call it would file.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 3407
DEV = bool(os.environ.get("CORE_DEV"))

# ---------------------------------------------------------------------------------------------------------------
# The world's dials (frozen; the build exports them into the lender's systems and may not move one)
# ---------------------------------------------------------------------------------------------------------------
BOOKS = ["voo", "fhb", "con", "inv", "rur", "est"]
BOOK_NAME = {"voo": "Variable owner-occupier", "fhb": "First-home", "con": "Construction and land",
             "inv": "Investor", "rur": "Rural and lifestyle", "est": "Eastlake legacy (closed 2017)"}
NB = {"voo": 6000, "fhb": 3600, "con": 2400, "inv": 8000, "rur": 3000, "est": 4200}
# repayment type at origination: 0 principal and interest with the payments-in-advance facility (variable rate),
# 1 principal and interest without it (fixed-rate packages, the legacy terms), 2 interest-only for five years
TYPE_P = {"voo": [1.0, .00, .00], "fhb": [.30, .58, .12], "con": [.50, .36, .14],
          "inv": [.05, .10, .85], "rur": [.52, .34, .14], "est": [.00, 1.0, .00]}
Q0 = {"voo": .0030, "fhb": .0034, "con": .0036, "inv": .0025, "rur": .0030, "est": .0024}   # monthly stop hazard
GM = np.array([0, 0.6, 1.0, 2.2])           # by credit grade 1, 2, 3
GSH = [0.45, 0.40, 0.15]
VF_SHARE = 0.20                              # variable borrowers on irregular income whose standing repayment sits above the instalment
PR_VF, PR_NO = 1.70, 1.00                    # their stop hazard against the rest
VOL_SCALE = 0.03                             # their months of instalment paid ahead per paying month: gamma(2, scale)
KEEP_SHARE = 0.92                            # variable borrowers who leave the direct debit where it was after a cut
T0, T = -35, 60                              # January 2019 to December 2026; t = 0 is the December 2021 snapshot
H = 12                                       # the forward window: January to December 2027
AM, CATCH = 2.0, 0.5                         # stop hazard multiple when behind; arrears cleared per paying month
RED_P, RED_KEEP, CAP = 0.015, 0.30, 24.0     # redraws of payments in advance: monthly chance, mean share left, cap in months
RED_BETA = (3.0, 7.0)                        # the share of the advance a redraw leaves, loan by loan (mean RED_KEEP)
COST_SD = (0.30, 0.20)                       # spread of the fixed and the proportional sale costs, case by case (mean one)
CLOSE = np.array([.007, .007, .035, .007, .007, .007])   # monthly payout or refinance away, by book (a build rolls off on completion)
REFI_MULT, REFI_FROM, REFI_TO = 9.0, -2, 9   # interest-only loans rolled into new terms, October 2021 to September 2022
A_IO, TAU_IO = 24.0, 12.0                     # stop hazard after conversion: 1 + A * step-up * exp(-months / tau)
DMAX = 12
IO_TERM = 60
REM_TERM = 300


def rfun(d):
    """monthly chance a stopped borrower starts paying again, by months stopped"""
    return 0.10 + 0.08 * np.exp(-0.35 * (np.minimum(d, DMAX) - 1))


RATE_LOW, RATE_HIGH = 4.25, 7.75
# the published standard variable rate moves in half and quarter points: four half-point rises from January 2023,
# then six quarter points, 7.75 from October 2023
HIKE_FROM, HIKE_STEPS = 12, (0.50, 0.50, 0.50, 0.50, 0.25, 0.25, 0.25, 0.25, 0.25, 0.25)
CUT_PATH = {55: 6.75, 56: 6.0, 57: 5.25, 58: 4.75}       # July to October 2026; 4.25 from November 2026


def rate_at(t):
    """the standard variable rate: 4.25 per cent to December 2022, raised from January to October 2023 to 7.75, cut
    from July 2026 and back at 4.25 from November 2026. Conversions before 2023 and those of 2027 meet the same
    step-up."""
    if t <= HIKE_FROM:
        return RATE_LOW
    if t <= HIKE_FROM + len(HIKE_STEPS):
        return RATE_LOW + sum(HIKE_STEPS[:t - HIKE_FROM])
    if t <= 54:
        return RATE_HIGH
    return CUT_PATH.get(t, RATE_LOW)


RATE = np.array([rate_at(t) for t in range(T0, T + H + 1)])     # index t - T0


def pmt(r, n=REM_TERM):
    i = r / 1200.0
    return i / (1 - (1 + i) ** (-n))


PEAK = pmt(7.75)
RMAX = np.array([[RATE[o:t + 1].max() if t >= o else RATE[t] for t in range(len(RATE))] for o in range(len(RATE))])
PMT_T = np.array([pmt(r) for r in RATE])


def keep_gain(o, t):
    """months of instalment gained in month t by a borrower who never lowered the direct debit: the instalment at
    the highest rate of the loan's life over the instalment now, less one"""
    oi = np.clip(o, T0, T + H) - T0
    return np.maximum(np.array([pmt(x) for x in np.unique(RMAX[:, t - T0])])[np.searchsorted(np.unique(RMAX[:, t - T0]), RMAX[oi, t - T0])] / PMT_T[t - T0] - 1.0, 0.0)
DOSE = np.array([pmt(RATE[t - T0]) / (RATE[t - T0] / 1200.0) - 1.0 for t in range(T0, T + H + 1)])


def dose_at(t):
    return DOSE[np.clip(t, T0, T + H) - T0]


def _first_cut_rate(t):
    """the rate path of the first cut (3.25 to December 2021, 7.75 by December 2022). It prices nothing: the main
    stream is run with its interest-only lives on it so that every other life keeps the first cut's draw, and those
    interest-only lives are then set aside for the interest-only book simulated on its own stream (build_world)"""
    if t <= 0:
        return 3.25
    if t <= 12:
        return 3.25 + 4.5 * t / 12.0
    if t <= 54:
        return 7.75
    return CUT_PATH.get(t, RATE_LOW)


PLACEHOLDER_DOSE = np.array([pmt(_first_cut_rate(t)) / (_first_cut_rate(t) / 1200.0) - 1.0 for t in range(T0, T + H + 1)])
IO_SEED = 30                                 # the interest-only book's own streams: SEED + 30, + 31, + 32


# property side (step 3)
PCLASS_P = {"voo": [.70, .30, .00], "fhb": [.40, .60, .00], "con": [.80, .20, .00],
            "inv": [.30, .70, .00], "rur": [.00, .00, 1.0], "est": [.00, .00, 1.0]}   # metro house, metro unit, regional
S_CLASS = np.array([0.075, 0.075, 0.110])    # yearly spread of one property's value about its index, per root year
SIG0 = 0.07                                  # spread of a valuation about the value on its day
SIGS = 0.10                                  # spread of a mortgagee sale price about value times the class ratio
H_CLASS = np.array([0.85, 0.85, 0.80])       # mortgagee sale price over value, by class
COST_FIX, COST_PCT = 9000.0, 0.045
TS_MED, TS_SIG, TS_MIN, TS_MAX = 10.0, 0.45, 3, 30    # months from default to settlement of a sale
CURE = 0.50                                  # share of defaults that resume and are returned to the book
DEFAULT_RATE = 8.0                           # per cent a year charged on a defaulted balance until settlement
REVAL = 0.003                                # monthly chance a loan's security is revalued
LVR0 = {"voo": (.72, .12), "fhb": (.88, .05), "con": (.76, .09), "inv": (.74, .10), "rur": (.68, .12), "est": (.88, .05)}
VMED = np.array([900e3, 610e3, 520e3])
AMORT = 0.0019                               # share of the original loan repaid per month on principal and interest
IX0 = 156                                    # index month of t = T0 (January 2019), counted from January 2006


def index_paths():
    """monthly log price index, metro and regional, January 2006 to December 2027 (held flat after December 2026)"""
    r = np.random.default_rng(SEED + 11)
    n = IX0 + (T - T0) + H + 1
    yr = np.arange(n) // 12 + 2006
    out = []
    for reg in (0, 1):
        drift = np.full(n, 0.0015 if reg == 0 else 0.0010) + 0.0012 * np.sin(2 * np.pi * (yr - 2006) / 9.0 + reg)
        x = np.cumsum(drift + r.normal(0, 0.003, n))
        x[IX0 + (T - T0):] = x[IX0 + (T - T0)]
        out.append(x)
    return np.array(out)


LIX = index_paths()


def lix(reg, t):
    return LIX[reg, np.clip(t - T0 + IX0, 0, LIX.shape[1] - 1)]


# ---------------------------------------------------------------------------------------------------------------
# The process, month by month: who pays, who stops, what the systems keep
# ---------------------------------------------------------------------------------------------------------------
class NS(object):
    pass


def pick(rng, probs_by_book, bk):
    out = np.zeros(len(bk), np.int8)
    for i, b in enumerate(BOOKS):
        m = bk == i
        if m.any():
            out[m] = rng.choice(len(probs_by_book[b]), size=int(m.sum()), p=probs_by_book[b])
    return out


def bal_of(L0, typ, o, ioend, t):
    m = np.where(typ == 2, np.maximum(t - ioend, 0), t - o)
    return L0 * (1.0 - np.minimum(AMORT * np.maximum(m, 0), 0.60))


AGES0 = (("e", 60, 150), ("e", 30, 90), ("u", 0, 30), ("e", 55, 150), ("e", 70, 150), ("u", 30, 66))


def _run(seed, slot_book, type_p, dose_table, seed_redraw, seed_cost):
    """one population's months on its own streams: every slot holds a loan, replaced when it leaves"""
    rng = np.random.default_rng(seed)
    n = len(slot_book)
    cap = n * 4
    Lf = {k: np.zeros(cap, dt) for k, dt in (("book", np.int8), ("typ", np.int8), ("grade", np.int8), ("vf", bool),
          ("vol", float), ("keep", bool), ("o", np.int32), ("ioend", np.int32), ("dose", float), ("pcl", np.int8),
          ("L0", float), ("tval", np.int32), ("vrec", float), ("ta", np.int32), ("lva", float), ("v0", float))}
    cnt = [0]

    def new_lives(slots, t, initial=False):
        m = len(slots)
        ids = np.arange(cnt[0], cnt[0] + m)
        cnt[0] += m
        bk = slot_book[slots]
        typ = pick(rng, type_p, bk)
        vf = (typ == 0) & (rng.random(m) < VF_SHARE)
        if initial:
            age = np.zeros(m)
            for i, (kind, a, c) in enumerate(AGES0):
                mm = bk == i
                k = int(mm.sum())
                age[mm] = np.minimum(rng.exponential(a, k), c) if kind == "e" else rng.uniform(a, c, k)
            o = (t - age).astype(np.int32)
        else:
            o = np.full(m, t, np.int32)
        pcl = pick(rng, PCLASS_P, bk)
        mu = np.array([LVR0[b][0] for b in BOOKS])[bk]
        sd = np.array([LVR0[b][1] for b in BOOKS])[bk]
        lvr0 = np.clip(rng.normal(mu, sd), 0.30, 0.97)
        v0 = VMED[pcl] * np.exp(rng.normal(0, 0.40, m))
        Lf["book"][ids] = bk
        Lf["typ"][ids] = typ
        Lf["grade"][ids] = rng.choice([1, 2, 3], size=m, p=GSH)
        Lf["vf"][ids] = vf
        Lf["vol"][ids] = np.where(vf, rng.gamma(2.0, VOL_SCALE, m), 0.0)
        Lf["keep"][ids] = (typ == 0) & (rng.random(m) < KEEP_SHARE)
        Lf["o"][ids] = o
        Lf["ioend"][ids] = np.where(typ == 2, o + IO_TERM, -9999)
        Lf["dose"][ids] = np.where(typ == 2, dose_table[np.clip(o + IO_TERM, T0, T + H) - T0], 0.0)
        Lf["pcl"][ids] = pcl
        Lf["L0"][ids] = lvr0 * v0
        Lf["tval"][ids] = o
        Lf["vrec"][ids] = v0
        Lf["v0"][ids] = v0
        Lf["ta"][ids] = o
        Lf["lva"][ids] = np.log(v0) - rng.normal(0, SIG0, m)
        return ids

    life = new_lives(np.arange(n), T0, initial=True).astype(np.int32)
    stopped = np.zeros(n, bool)
    d = np.zeros(n, np.int16)
    b = np.zeros(n)
    W = NS()
    W.n = n
    W.LIFE = np.full((T + 1, n), -1, np.int32)
    W.STP = np.zeros((T + 1, n), bool)
    W.D = np.zeros((T + 1, n), np.int16)
    W.B = np.zeros((T + 1, n), np.float32)
    W.EV = np.zeros((T + 1, n), np.int8)
    W.NSW = np.zeros((T + 1, n), bool)
    W.RSW = np.zeros((T + 1, n), bool)
    W.RED = np.zeros((T + 1, n), bool)
    W.PRE_S = np.zeros((T + 1, n), bool)
    W.PRE_D = np.zeros((T + 1, n), np.int16)
    W.PRE_B = np.zeros((T + 1, n), np.float32)
    W.GAIN = np.zeros((T + 1, n), np.float32)
    W.ELG = np.zeros((T + 1, n), bool)
    cases, pairs = [], []
    qbook = np.array([Q0[x] for x in BOOKS])
    rk, rc = np.random.default_rng(seed_redraw), np.random.default_rng(seed_cost)
    exit_t, exit_kind = np.full(cap, 999, np.int32), np.zeros(cap, np.int8)
    for t in range(T0 + 1, T + 1):
        act = life >= 0
        lf = np.where(act, life, 0)
        typ = Lf["typ"][lf]
        u = rng.random((5, n))
        q = qbook[Lf["book"][lf]] * GM[Lf["grade"][lf]] * np.where(Lf["vf"][lf], PR_VF, PR_NO)
        k = t - Lf["ioend"][lf]
        conv = (typ == 2) & (k >= 0)
        mult = np.where(conv, 1.0 + A_IO * Lf["dose"][lf] * np.exp(-np.maximum(k, 0) / TAU_IO), 1.0)
        pre_s, pre_d, pre_b = stopped.copy(), d.copy(), b.copy()
        ns = act & ~stopped & (u[0] < q * np.where(b < 0, AM, 1.0) * mult)
        rs = act & stopped & (u[1] < rfun(d))
        st2 = (stopped & ~rs) | ns
        d2 = np.where(st2, np.where(stopped & ~rs, d + 1, 1), 0).astype(np.int16)
        gain = np.where(typ == 0, Lf["vol"][lf] + np.where(Lf["keep"][lf], keep_gain(Lf["o"][lf], t), 0.0), 0.0)
        b2 = np.where(st2, b - 1.0, np.where(b < 0, np.minimum(b + CATCH, 0.0), b + gain))
        elg = act & ~st2 & (b2 > 0)
        red = elg & (u[2] < RED_P)
        b2 = np.minimum(np.where(red, b2 * rk.beta(RED_BETA[0], RED_BETA[1], n), b2), CAP)
        dflt = act & (b2 <= -3.0 + 1e-9)
        refi = (typ == 2) & (t >= REFI_FROM) & (t <= REFI_TO)
        close = act & ~dflt & (u[3] < CLOSE[Lf["book"][lf]] * np.where(refi, REFI_MULT, 1.0))
        stopped, d, b = st2, d2, b2
        # a security revalued: the value on the day, read with the valuer's error
        rv = np.where(act & ~dflt & ~close & (u[4] < REVAL))[0]
        if len(rv):
            li = life[rv]
            reg = (Lf["pcl"][li] == 2).astype(int)
            gap = (t - Lf["ta"][li]) / 12.0
            lv = Lf["lva"][li] + lix(reg, t) - lix(reg, Lf["ta"][li]) + rng.normal(0, 1, len(rv)) * S_CLASS[Lf["pcl"][li]] * np.sqrt(np.maximum(gap, 0))
            vnew = np.exp(lv + rng.normal(0, SIG0, len(rv)))
            for j in range(len(rv)):
                pairs.append((li[j], Lf["tval"][li[j]], Lf["vrec"][li[j]], t, vnew[j]))
            Lf["ta"][li] = t
            Lf["lva"][li] = lv
            Lf["tval"][li] = t
            Lf["vrec"][li] = vnew
        # a default goes to the recoveries system: it cures, or the security is sold
        df = np.where(dflt)[0]
        if len(df):
            li = life[df]
            bk = Lf["book"][li]
            cure = rng.random(len(df)) < CURE
            ts = np.clip(np.round(TS_MED * np.exp(rng.normal(0, TS_SIG, len(df)))), TS_MIN, TS_MAX).astype(int)
            tcure = rng.integers(1, 6, len(df))
            reg = (Lf["pcl"][li] == 2).astype(int)
            gap = (t + ts - Lf["ta"][li]) / 12.0
            lv = Lf["lva"][li] + lix(reg, t + ts) - lix(reg, Lf["ta"][li]) + rng.normal(0, 1, len(df)) * S_CLASS[Lf["pcl"][li]] * np.sqrt(gap)
            price = np.exp(lv + rng.normal(0, SIGS, len(df))) * H_CLASS[Lf["pcl"][li]]
            bal = bal_of(Lf["L0"][li], Lf["typ"][li], Lf["o"][li], Lf["ioend"][li], t)
            cn = np.exp(rc.normal(0, 1, (2, len(df))) * np.array(COST_SD)[:, None] - 0.5 * np.array(COST_SD)[:, None] ** 2)
            for j in range(len(df)):
                acc = bal[j] * DEFAULT_RATE / 1200.0 * ts[j]
                cost = COST_FIX * cn[0, j] + COST_PCT * cn[1, j] * price[j]
                loss = max(0.0, bal[j] + acc + cost - price[j])
                if cure[j]:
                    cases.append((li[j], t, bal[j], 1, t + tcure[j], 0.0, 0.0, 0.0, 0.0))
                else:
                    cases.append((li[j], t, bal[j], 0, t + ts[j], price[j], cost, acc, loss))
        if t >= 0:
            W.LIFE[t] = life
            W.STP[t], W.D[t], W.B[t] = stopped, d, b
            W.EV[t] = np.where(dflt, 1, np.where(close, 2, 0))
            W.NSW[t], W.RSW[t], W.RED[t] = ns, rs, red
            W.PRE_S[t], W.PRE_D[t], W.PRE_B[t] = pre_s, pre_d, pre_b
            W.GAIN[t], W.ELG[t] = gain, elg
        exit_t[life[dflt]], exit_kind[life[dflt]] = t, 1
        exit_t[life[close]], exit_kind[life[close]] = t, 2
        gone = np.where(dflt | close)[0]
        if len(gone):
            est = slot_book[gone] == 5
            life[gone[est]] = -1
            new = gone[~est]
            if len(new):
                life[new] = new_lives(new, t)
            stopped[gone], d[gone], b[gone] = False, 0, 0.0
    W.L = {k: v[:cnt[0]].copy() for k, v in Lf.items()}
    W.life, W.stopped, W.d, W.b = life.copy(), stopped.copy(), d.copy(), b.copy()
    W.cases = np.array(cases, dtype=float).reshape(-1, 9)
    W.pairs = np.array(pairs, dtype=float).reshape(-1, 5)
    W.slot_book = slot_book
    W.exit_t, W.exit_kind = exit_t[:cnt[0]].copy(), exit_kind[:cnt[0]].copy()
    return W


TYPE_IO = {b: [0.0, 0.0, 1.0] for b in BOOKS}


RUR_SEED = 40                                # the rural book's own streams: SEED + 40, + 41, + 42
NB_RUR = 12000                               # Rural and lifestyle principal-and-interest loans on the book in January 2019
TYPE_RUR = {b: [TYPE_P["rur"][0] / (1.0 - TYPE_P["rur"][2]), TYPE_P["rur"][1] / (1.0 - TYPE_P["rur"][2]), 0.0] for b in BOOKS}
_PARTS = {}


def _merge(parts):
    """populations that share nothing but the calendar, as one lender: parts is a list of (population, the lives of
    it that are kept); lives are numbered again in that order"""
    maps, n0 = [], 0
    for P, keep in parts:
        maps.append(np.where(keep, np.cumsum(keep) - 1 + n0, -1).astype(np.int32))
        n0 += int(keep.sum())

    def remap(x, newid):
        return np.where(x >= 0, newid[np.where(x >= 0, x, 0)], -1).astype(np.int32)
    lifes = [remap(P.LIFE, m) for (P, keep), m in zip(parts, maps)]
    W = NS()
    W.n = sum(P.n for P, keep in parts)
    W.LIFE = np.concatenate(lifes, axis=1)
    for k in ("STP", "D", "B", "EV", "NSW", "RSW", "RED", "PRE_S", "PRE_D", "PRE_B", "GAIN", "ELG"):
        arrs = []
        for (P, keep), lf in zip(parts, lifes):
            a = getattr(P, k).copy()
            a[(P.LIFE >= 0) & (lf < 0)] = 0                # slot-months of the lives set aside
            arrs.append(a)
        setattr(W, k, np.concatenate(arrs, axis=1))
    W.L = {k: np.concatenate([P.L[k][keep] for P, keep in parts]) for k in parts[0][0].L}
    cs, ps = [], []
    for (P, keep), m in zip(parts, maps):
        c, q = P.cases[keep[P.cases[:, 0].astype(int)]].copy(), P.pairs[keep[P.pairs[:, 0].astype(int)]].copy()
        c[:, 0], q[:, 0] = m[c[:, 0].astype(int)], m[q[:, 0].astype(int)]
        cs.append(c)
        ps.append(q)
    cs, ps = np.concatenate(cs), np.concatenate(ps)
    W.cases = cs[np.argsort(cs[:, 1], kind="stable")]
    W.pairs = ps[np.argsort(ps[:, 3], kind="stable")]
    lifeT = [remap(P.life, m) for (P, keep), m in zip(parts, maps)]
    gone = [(P.life >= 0) & (lt < 0) for (P, keep), lt in zip(parts, lifeT)]
    W.life = np.concatenate(lifeT)
    W.stopped = np.concatenate([P.stopped & ~g for (P, keep), g in zip(parts, gone)])
    W.d = np.concatenate([np.where(g, 0, P.d) for (P, keep), g in zip(parts, gone)]).astype(np.int16)
    W.b = np.concatenate([np.where(g, 0.0, P.b) for (P, keep), g in zip(parts, gone)])
    W.slot_book = np.concatenate([P.slot_book for P, keep in parts])
    W.exit_t = np.concatenate([P.exit_t[keep] for P, keep in parts])
    W.exit_kind = np.concatenate([P.exit_kind[keep] for P, keep in parts])
    return W


def build_world(rur_seed=None, nb_rur=None):
    """the lender, in three populations that share nothing but the calendar. The main stream (seed SEED) is run as
    the first cut ran it and keeps every loan that is neither interest-only nor a Rural and lifestyle loan: its
    interest-only and rural lives are placeholders, set aside here. The interest-only book is simulated on its own
    streams under the rate path as published, one slot for each interest-only loan the main stream opened with, each
    replaced by a new interest-only loan when it leaves. The Rural and lifestyle book's principal-and-interest loans
    are simulated on their own streams too: NB_RUR slots, the book's own ages and its own mix of variable and fixed
    loans, each replaced when it leaves, so the regional sale record is as thick as a book of that size makes it. A
    change to either process therefore moves no other loan's history. W.exit_t and W.exit_kind give each loan's
    month and kind of exit (1 default, 2 paid out; 999 and 0 while on the book)."""
    if "A" not in _PARTS:
        main_slots = np.concatenate([np.full(NB[b], i, np.int8) for i, b in enumerate(BOOKS)])
        A = _run(SEED, main_slots, TYPE_P, PLACEHOLDER_DOSE, SEED + 22, SEED + 21)
        first = A.L["typ"][:len(main_slots)] == 2
        io_slots = np.concatenate([np.full(int((first & (main_slots == i)).sum()), i, np.int8) for i in range(len(BOOKS))])
        _PARTS["A"] = A
        _PARTS["B"] = _run(SEED + IO_SEED, io_slots, TYPE_IO, DOSE, SEED + IO_SEED + 2, SEED + IO_SEED + 1)
    A, B = _PARTS["A"], _PARTS["B"]
    rs = SEED + (RUR_SEED if rur_seed is None else rur_seed)
    D = _run(rs, np.full(NB_RUR if nb_rur is None else nb_rur, BOOKS.index("rur"), np.int8), TYPE_RUR, DOSE, rs + 2, rs + 1)
    return _merge([(A, (A.L["typ"] != 2) & (A.L["book"] != BOOKS.index("rur"))), (B, np.ones(len(B.L["typ"]), bool)),
                   (D, np.ones(len(D.L["typ"]), bool))])


# ---------------------------------------------------------------------------------------------------------------
# Steps 1 and 2: the 2027 default rate, from what the tape and the ledger hold
# ---------------------------------------------------------------------------------------------------------------
def attrs(W, lf):
    L = W.L
    return {k: L[k][lf] for k in ("book", "typ", "grade", "vf", "vol", "keep", "o", "ioend", "dose", "L0")}


def fit_hazards(W, t_to=T, vf_split=True, d_groups=None, base_from=1, conv_form="decay", kmax=48, dose_term=True,
                adv_term=False, io_only=False):
    """stop, resume, redraw and closure hazards and the conversion effect, from loan-months 1..t_to"""
    ts = np.arange(base_from, t_to + 1)
    lf = W.LIFE[ts]
    act = lf >= 0
    a = attrs(W, np.where(act, lf, 0))
    pre_s, pre_d, pre_b = W.PRE_S[ts], W.PRE_D[ts], W.PRE_B[ts]
    ns, rs = W.NSW[ts], W.RSW[ts]
    k = ts[:, None] - a["ioend"]
    paying = act & ~pre_s
    quiet = paying & (pre_b >= 0) & ((a["typ"] != 2) | (k < 0))
    vfk = a["vf"].astype(int) if vf_split else np.zeros_like(a["book"])
    adv = ((pre_b >= 1.0) & (a["typ"] == 0)).astype(int) if adv_term else np.zeros_like(a["book"])   # one instalment or more held
    qb, gg, pv, pa = np.full(6, 0.002), np.ones(4), np.ones(2), np.ones(2)
    for _ in range(40):                                   # main-effects Poisson fit: book x grade x habit (x advance held)
        e = gg[a["grade"]] * pv[vfk] * pa[adv]
        qb = np.array([ns[quiet & (a["book"] == i)].sum() / max(e[quiet & (a["book"] == i)].sum(), 1e-9) for i in range(6)])
        e = qb[a["book"]] * pv[vfk] * pa[adv]
        gg = np.array([1.0] + [ns[quiet & (a["grade"] == g)].sum() / max(e[quiet & (a["grade"] == g)].sum(), 1e-9) for g in (1, 2, 3)])
        gg = gg / gg[2]
        e = qb[a["book"]] * gg[a["grade"]] * pa[adv]
        pv = np.array([ns[quiet & (vfk == v)].sum() / max(e[quiet & (vfk == v)].sum(), 1e-9) if (quiet & (vfk == v)).any() else 1.0 for v in (0, 1)])
        pv = pv / pv[0]
        if adv_term:
            e = qb[a["book"]] * gg[a["grade"]] * pv[vfk]
            pa = np.array([ns[quiet & (adv == v)].sum() / max(e[quiet & (adv == v)].sum(), 1e-9) for v in (0, 1)])
            pa = pa / pa[0]
    base = qb[a["book"]] * gg[a["grade"]] * pv[vfk] * pa[adv]
    behind = paying & (pre_b < 0) & ((a["typ"] != 2) | (k < 0))
    am = ns[behind].sum() / base[behind].sum()
    r = np.zeros(DMAX + 1)
    dd = np.minimum(pre_d, DMAX)
    st = act & pre_s
    for x in range(1, DMAX + 1):
        r[x] = rs[st & (dd == x)].sum() / max((st & (dd == x)).sum(), 1)
    prev = r[3]
    for g in (d_groups or [(4, 5, 6), (7, 8, 9, 10, 11, 12)]):          # long spells are few: one rate per group of months
        m = st & np.isin(dd, g)
        prev = rs[m].sum() / m.sum() if m.sum() >= 40 else prev
        r[list(g)] = prev
    elg = W.ELG[ts]
    redp = W.RED[ts][elg].sum() / elg.sum()
    red = W.RED[ts]
    before = (pre_b + W.GAIN[ts])[red]
    redkeep = float(np.mean(W.B[ts][red] / before))
    recent = ts[:, None] >= 13
    close = np.array([(W.EV[ts] == 2)[act & recent & (a["book"] == i)].sum() / (act & recent & (a["book"] == i)).sum() for i in range(6)])
    # the conversion effect on interest-only loans: excess stops over the quiet rate, by step-up and months since
    cv = paying & (pre_b >= 0) & (a["typ"] == 2) & (k >= 0) & (k < kmax)
    obs, ex, ds, kk = ns[cv].astype(float), base[cv], a["dose"][cv], k[cv].astype(float)
    if not dose_term:                                     # one conversion effect whatever the step-up
        ds = np.ones_like(ds)
    gk = np.zeros(GK_LEN)
    if conv_form == "decay":                              # excess = A * step-up * exp(-months / tau)
        best = None
        for tau in np.arange(4.0, 24.5, 0.5):
            w = ex * ds * np.exp(-kk / tau)
            A = max((obs.sum() - ex.sum()) / w.sum(), 0.0)
            mu = ex + A * w
            ll = float((obs * np.log(mu) - mu).sum())
            if best is None or ll > best[0]:
                best = (ll, A, tau)
        gk = best[1] * np.exp(-np.arange(GK_LEN) / best[2])
        A, tau = best[1], best[2]
        w = ex * ds * np.exp(-kk / tau)
        conv_se = {"A_se": float(1.0 / math.sqrt((w * w / (ex + A * w)).sum()))}
        inside = []                                       # the decay's 95 per cent profile range, A refitted at each end
        for t2 in np.arange(4.0, 24.5, 0.5):
            w2 = ex * ds * np.exp(-kk / t2)
            A2 = max((obs.sum() - ex.sum()) / w2.sum(), 0.0)
            mu2 = ex + A2 * w2
            if float((obs * np.log(mu2) - mu2).sum()) >= best[0] - 1.92:
                inside.append((float(t2), float(A2)))
        conv_se["tau_lo"], conv_se["tau_hi"] = inside[0], inside[-1]
    elif conv_form == "loglin":                           # rate ratio = exp(b * step-up * exp(-months / tau)), the Poisson default
        best = None
        for tau in np.arange(4.0, 60.5, 1.0):
            x = ds * np.exp(-kk / tau)
            bcoef = 1.0
            for _ in range(30):
                mu = ex * np.exp(bcoef * x)
                bcoef += float(((obs - mu) * x).sum() / max((mu * x * x).sum(), 1e-12))
            mu = ex * np.exp(bcoef * x)
            ll = float((obs * np.log(mu) - mu).sum())
            if best is None or ll > best[0]:
                best = (ll, bcoef, tau)
        A, tau = best[1], best[2]
        gk = A * np.exp(-np.arange(GK_LEN) / tau)
    else:                                                 # excess = a level per band of months since conversion, times step-up
        A, tau = None, None
        for lo, hi in ((0, 4), (4, 8), (8, 14), (14, 24), (24, kmax)):
            m = (kk >= lo) & (kk < hi)
            gk[lo:hi] = max((obs[m].sum() - ex[m].sum()) / (ex[m] * ds[m]).sum(), 0.0)
    io = None
    if io_only:                                           # base stop rates, a level for converted loans and resume rates,
        iom = paying & (pre_b >= 0) & (a["typ"] == 2)     # all fitted on interest-only loan-months alone
        post = iom & (k >= 0)
        kq = np.clip(k, 0, GK_LEN - 1)
        dsa = a["dose"] if dose_term else np.ones_like(a["dose"])
        qbi, ggi, lev = qb.copy(), gg.copy(), 1.0
        iob = [i for i in range(6) if (iom & (a["book"] == i)).sum() > 0]
        for _ in range(6):
            cm = np.where(k >= 0, lev * (1.0 + dsa * gk[kq]), 1.0)
            for __ in range(30):
                e = ggi[a["grade"]] * cm
                for i in iob:
                    qbi[i] = ns[iom & (a["book"] == i)].sum() / max(e[iom & (a["book"] == i)].sum(), 1e-9)
                e = qbi[a["book"]] * cm
                ggi = np.array([1.0] + [ns[iom & (a["grade"] == g)].sum() / max(e[iom & (a["grade"] == g)].sum(), 1e-9) for g in (1, 2, 3)])
                ggi = ggi / ggi[2]
            e = qbi[a["book"]] * ggi[a["grade"]] * np.where(k >= 0, 1.0 + dsa * gk[kq], 1.0)
            lev = float(ns[post].sum() / e[post].sum())
            exi = (qbi[a["book"]] * ggi[a["grade"]] * lev)[cv]
            best = None
            for tau2 in np.arange(4.0, 24.5, 0.5):
                w = exi * ds * np.exp(-kk / tau2)
                A2 = max((obs.sum() - exi.sum()) / w.sum(), 0.0)
                mu = exi + A2 * w
                ll = float((obs * np.log(mu) - mu).sum())
                if best is None or ll > best[0]:
                    best = (ll, A2, tau2)
            gk = best[1] * np.exp(-np.arange(GK_LEN) / best[2])
            A, tau = best[1], best[2]
        ri = r.copy()
        sti = st & (a["typ"] == 2)
        for x in (1, 2, 3):
            if (sti & (dd == x)).sum() >= 40:
                ri[x] = rs[sti & (dd == x)].sum() / (sti & (dd == x)).sum()
        prev = ri[3]
        for g in (d_groups or [(4, 5, 6), (7, 8, 9, 10, 11, 12)]):
            m = sti & np.isin(dd, g)
            prev = rs[m].sum() / m.sum() if m.sum() >= 40 else prev
            ri[list(g)] = prev
        io = {"qb": qbi, "gg": ggi, "lev": lev, "r": ri}
    grp = [(1,), (2,), (3,)] + [tuple(g) for g in (d_groups or [(4, 5, 6), (7, 8, 9, 10, 11, 12)])]
    cnt = {"qb": np.array([ns[quiet & (a["book"] == i)].sum() for i in range(6)], float), "am": float(ns[behind].sum()),
           "pv": float(ns[quiet & (vfk == 1)].sum()), "r": [(g, int((st & np.isin(dd, g)).sum())) for g in grp]}
    out = {"qb": qb, "gg": gg, "pv": pv, "am": am, "r": r, "redp": redp, "redkeep": redkeep, "close": close,
           "gk": gk, "A": A, "tau": tau, "vf_split": vf_split, "dose_term": dose_term, "cnt": cnt,
           "conv_se": conv_se if conv_form == "decay" else None}
    if adv_term:
        out["pa"] = pa
    if conv_form == "loglin":
        out["conv_log"] = True
    if io is not None:
        out["io"] = io
    return out


GK_LEN = 720
TABLE_EDGES = (0.25, 0.50)
TABLE_BANDINGS = ((0.40, 0.60), (0.45, 0.60), (0.15, 0.30, 0.45, 0.60), (0.20, 0.45))
# the spread read from the sales as a table: other cuts of the years since valuation (the filed table cuts at 2, 4, 7, 10, 13)
SALES_BANDINGS = ((0, 5, 10, 30.0), (0, 4, 8, 12, 30.0), (0, 3, 6, 9, 12, 30.0))


def table_effect(W, P, edges=TABLE_EDGES, kmax=48, min_stops=30):
    """the conversion effect as a table: excess stops over the quiet rate by step-up band and months since
    conversion, a cell with fewer than `min_stops` stops pooled with the months after it"""
    ts = np.arange(1, T + 1)
    lf = W.LIFE[ts]
    act = lf >= 0
    a = attrs(W, np.where(act, lf, 0))
    k = ts[:, None] - a["ioend"]
    vfk = a["vf"].astype(int) if P["vf_split"] else np.zeros_like(a["book"])
    base = P["qb"][a["book"]] * P["gg"][a["grade"]] * P["pv"][vfk]
    cv = act & ~W.PRE_S[ts] & (W.PRE_B[ts] >= 0) & (a["typ"] == 2) & (k >= 0) & (k < kmax)
    obs, ex, db, kk = W.NSW[ts][cv].astype(float), base[cv], np.digitize(a["dose"][cv], edges), k[cv]
    bands = [(0, 4), (4, 8), (8, 14), (14, 24), (24, kmax)]
    out = np.zeros((len(edges) + 1, GK_LEN))
    cells = []
    for j in range(len(edges) + 1):
        i = 0
        while i < len(bands):
            lo, e = bands[i][0], i
            m = (db == j) & (kk >= lo) & (kk < bands[e][1])
            while obs[m].sum() < min_stops and e + 1 < len(bands):
                e += 1
                m = (db == j) & (kk >= lo) & (kk < bands[e][1])
            out[j, lo:bands[e][1]] = max(obs[m].sum() / max(ex[m].sum(), 1e-9) - 1.0, 0.0)
            cells.append((j, lo, bands[e][1], int(obs[m].sum()), float(ex[m].sum())))
            i = e + 1
    return out, cells


def close_by_state(W):
    """the monthly payout rate by book over the golden's window (January 2023 on), apart for loans paying on time and
    for loans stopped or behind"""
    ts = np.arange(13, T + 1)
    lf = W.LIFE[ts]
    act = lf >= 0
    a = attrs(W, np.where(act, lf, 0))
    paying = act & ~W.PRE_S[ts] & (W.PRE_B[ts] >= 0)
    late = act & ~paying
    out = W.EV[ts] == 2
    rate = lambda m: np.array([out[m & (a["book"] == i)].sum() / max((m & (a["book"] == i)).sum(), 1) for i in range(6)])
    return rate(paying), rate(late), {"late_months": int(late.sum()), "late_payouts": int(out[late].sum()),
                                      "paying_months": int(paying.sum()), "paying_payouts": int(out[paying].sum())}


HZ_BANDS = ((0, 5), (6, 11), (12, 23), (24, 59))
HZ_IO_BOOKS = (1, 2, 3, 4)


def hazard_io(W, S2, P0):
    """the 2027 default rate of interest-only loans from a default hazard fitted directly on the tape's interest-only
    loan-months: Poisson, by book, grade and band of months since conversion (0 to 5, 6 to 11, 12 to 23, 24 to 59, 60
    on, against the months before), the step-up's effect in one of four forms (A one effect for every month after
    conversion, B over the first two years, C decaying, D by band); each loan followed through 2027 with its book's
    payout rate as fitted, the step-up of a 2027 conversion at the rate held at its balance-date level."""
    ts = np.arange(1, T + 1)
    lf = W.LIFE[ts]
    act = lf >= 0
    a = attrs(W, np.where(act, lf, 0))
    io = act & (a["typ"] == 2)
    k = (ts[:, None] - a["ioend"])[io]
    dose, book, grade = a["dose"][io], a["book"][io], a["grade"][io]
    ev = (W.EV[ts] == 1)[io].astype(float)

    def X_of(form, bk, gr, kk, ds, tau=12.0):
        cols = [(bk == i).astype(float) for i in HZ_IO_BOOKS] + [(gr == g).astype(float) for g in (1, 3)]
        cols += [((kk >= lo) & (kk <= hi)).astype(float) for lo, hi in HZ_BANDS] + [(kk >= 60).astype(float)]
        post = kk >= 0
        if form == "A":
            cols.append(ds * post)
        elif form == "B":
            cols.append(ds * ((kk >= 0) & (kk < 24)))
        elif form == "C":
            cols.append(ds * np.where(post, np.exp(-np.clip(kk, 0, None) / tau), 0.0))
        else:
            cols += [ds * ((kk >= lo) & (kk <= hi)) for lo, hi in HZ_BANDS]
        return np.column_stack(cols)

    def fit(X):
        b = np.zeros(X.shape[1])
        b[:len(HZ_IO_BOOKS)] = math.log(ev.mean())
        for _ in range(60):
            mu = np.exp(np.clip(X @ b, -30.0, 5.0))
            step = np.linalg.solve(X.T @ (X * mu[:, None]) + 1e-9 * np.eye(len(b)), X.T @ (ev - mu))
            b += step
            if np.abs(step).max() < 1e-10:
                break
        mu = np.exp(X @ b)
        return b, float((ev * np.log(mu) - mu).sum())
    d27 = np.where(S2["ioend"] > T, DOSE[T - T0], S2["dose"])

    def follow(form, b, tau=12.0):
        alive, p = np.ones(len(S2["bal"])), np.zeros(len(S2["bal"]))
        q = P0["close"][S2["book"]]                               # a loan repaid first cannot reach default
        for m in range(1, H + 1):
            h = np.exp(X_of(form, S2["book"], S2["grade"], (T + m) - S2["ioend"], d27, tau) @ b)
            p += alive * h
            alive *= 1.0 - h - q
        return by_book(S2, p, IO)
    out = {"forms": {}, "loglik": {}}
    for form in ("A", "B", "D"):
        b, ll = fit(X_of(form, book, grade, k, dose))
        out["forms"][form], out["loglik"][form] = follow(form, b), ll
    best = None
    for tau in np.arange(3.0, 61.0, 1.0):
        b, ll = fit(X_of("C", book, grade, k, dose, tau))
        if best is None or ll > best[0]:
            best = (ll, float(tau), b)
    out["forms"]["C"], out["loglik"]["C"], out["tau"] = follow("C", best[2], best[1]), best[0], best[1]
    out["loan_months"], out["defaults"] = int(io.sum()), int(ev.sum())
    return out


TRUE_P = {"qb": np.array([Q0[b] for b in BOOKS]) * PR_NO, "gg": GM.copy(), "pv": np.array([1.0, PR_VF / PR_NO]),
          "am": AM, "r": np.r_[0.0, rfun(np.arange(1, DMAX + 1))], "redp": RED_P, "redkeep": RED_KEEP, "redbeta": RED_BETA,
          "close": CLOSE.copy(),
          "gk": A_IO * np.exp(-np.arange(GK_LEN) / TAU_IO), "A": A_IO, "tau": TAU_IO, "vf_split": True}


def state_at(W, t=T):
    """every performing loan at the snapshot of month t, with what the ledger shows of it"""
    lf = W.LIFE[t]
    m = (lf >= 0) & (W.EV[t] == 0)
    a = attrs(W, lf[m])
    a["slot"] = np.where(m)[0]
    a["life"] = lf[m]
    a["stopped"], a["d"], a["b"] = W.STP[t][m], W.D[t][m], W.B[t][m].astype(float)
    a["bal"] = bal_of(a["L0"], a["typ"], a["o"], a["ioend"], t)
    a["t"] = t
    return a


BLOCK = 100


def project(S, P, R=100, seed=SEED + 1, months=H, over_io=False, safe_from=None, no_gain=False):
    """each loan's chance of reaching three missed instalments inside the next `months`, by simulation"""
    t0 = S["t"]
    n = len(S["b"])
    rg = np.random.default_rng(seed)
    vfk = S["vf"].astype(int) if P["vf_split"] else np.zeros(n, int)
    q = P["qb"][S["book"]] * P["gg"][S["grade"]] * P["pv"][vfk]
    is0 = S["typ"] == 0
    is2 = S["typ"] == 2
    pio = P.get("io")
    if pio is not None:                                    # interest-only loans on their own base and resume rates
        q = np.where(is2, pio["qb"][S["book"]] * pio["gg"][S["grade"]], q)
    pa1 = float(P["pa"][1]) if "pa" in P else 1.0
    gain_keep = np.where(S["keep"], keep_gain(S["o"], T), 0.0)      # rates are held at the balance date's level
    gain = np.where(is0, S["vol"] + gain_keep, 0.0)
    if no_gain:                                            # every repayment instruction reset to the instalment due
        gain = np.zeros(n)
    ioend = S["ioend"].copy()
    dose = np.where(ioend > T, DOSE[T - T0], S["dose"])
    if not P.get("dose_term", True):
        dose = np.ones(n)
    if over_io:                                            # every conversion of 2026 or 2027 at its first-month hazard all year
        ioend = np.where((S["typ"] == 2) & (ioend > T - 12) & (ioend <= T + months), -1, ioend)
    gk2 = P.get("gk2")
    band = np.digitize(dose, P["gk2_edges"]) if gk2 is not None else None
    r = P["r"]
    tot, done = np.zeros(n), 0
    while done < R:                                        # in blocks of replications, one stream
        Rc = min(BLOCK, R - done)
        done += Rc
        st = np.tile(S["stopped"], (Rc, 1))
        d = np.tile(S["d"], (Rc, 1)).astype(np.int16)
        b = np.tile(S["b"], (Rc, 1))
        alive = np.ones((Rc, n), bool)
        df = np.zeros((Rc, n), bool)
        for j in range(1, months + 1):
            t = t0 + j
            u = rg.random((4, Rc, n))
            k = t - ioend
            if gk2 is not None:                            # a table: step-up band by months since conversion
                mult = np.where((S["typ"] == 2) & (k >= 0), 1.0 + gk2[band, np.clip(k, 0, GK_LEN - 1)], 1.0)
            else:
                g = P["gk"][np.clip(k, 0, GK_LEN - 1)]
                mult = np.where((S["typ"] == 2) & (k >= 0), np.exp(dose * g) if P.get("conv_log") else 1.0 + dose * g, 1.0)
            if pio is not None:
                mult = np.where(is2 & (k >= 0), mult * pio["lev"], mult)
            if over_io:
                mult = np.where(ioend == -1, 1.0 + dose * P["gk"][0], mult)
            qq = q * np.where(b < 0, P["am"], 1.0) * mult
            if pa1 != 1.0:                                 # the advance term follows each loan's own instalments in advance
                qq = qq * np.where(is0 & (b >= 1.0), pa1, 1.0)
            ns = ~st & (u[0] < qq)
            rr = r[np.minimum(d, DMAX)]
            if pio is not None:
                rr = np.where(is2, pio["r"][np.minimum(d, DMAX)], rr)
            rs = st & (u[1] < rr)
            st2 = (st & ~rs) | ns
            d = np.where(st2, np.where(st & ~rs, d + 1, 1), 0).astype(np.int16)
            b = np.where(st2, b - 1.0, np.where(b < 0, np.minimum(b + CATCH, 0.0), b + gain))
            red = ~st2 & (b > 0) & (u[2] < P["redp"])
            left = rg.beta(P["redbeta"][0], P["redbeta"][1], (Rc, n)) if "redbeta" in P else P["redkeep"]
            b = np.minimum(np.where(red, b * left, b), CAP)
            st = st2
            nd = alive & (b <= -3.0 + 1e-9)
            df |= nd
            alive &= ~nd
            qc = P["close"][S["book"]]
            if "close_st" in P:                            # payouts at their own rate while stopped or behind
                qc = np.where(st | (b < 0), P["close_st"][S["book"]], qc)
            alive &= ~(alive & (u[3] < qc))
        tot += df.sum(0)
    p = tot / R
    if safe_from is not None:                              # months in advance read as cover for the whole year
        p = np.where(S["b"] >= safe_from, 0.0, p)
    return p


def by_book(S, p, typ_set, w=None):
    w = S["bal"] if w is None else w
    out = {}
    for i, bk in enumerate(BOOKS):
        m = (S["book"] == i) & np.isin(S["typ"], typ_set)
        if m.sum() >= 1:
            out[bk] = float((p[m] * w[m]).sum() / w[m].sum() * 100.0)
    return out


def cohort(W, t):
    """the loans performing at month t and whether each defaulted in the twelve months after"""
    S = state_at(W, t)
    fe = np.zeros(W.n, int)
    for s in range(t + 1, t + 13):
        e = W.EV[s]
        fe = np.where((fe == 0) & (e > 0), e, fe)
    S["dflt"] = (fe == 1)[S["slot"]].astype(float)
    return S


COHORTS = (0, 12, 24, 36, 48)
PI, IO = (0, 1), (2,)


def sub(S, m):
    return {k: (v[m] if isinstance(v, np.ndarray) else v) for k, v in S.items()}


def dpd_bucket(b):
    """what the tape shows: months behind, 0 when nothing is unmet"""
    return np.where(b >= 0, 0, np.minimum(np.ceil(-b - 1e-9), 3)).astype(int)


def band_key(S):
    """months in advance in bands, then the arrears buckets"""
    b = S["b"]
    return np.where(b < 0, 3 + dpd_bucket(b), np.where(b <= 1e-9, 0, np.where(b <= 1.0, 1, np.where(b <= 3.0, 2, 3)))).astype(int)


def conv_state(S):
    k = S["t"] - S["ioend"]
    return np.where(k < -12, 0, np.where(k < 0, 1, np.where(k < 12, 2, 3))).astype(int)


STEPUP_EDGES = [0.25, 0.50]


def stepup_key(S):
    """credit grade, then where the loan stands against its conversion (more than a year off, inside the next
    twelve months, inside the last twelve, longer ago), then for the two middle states the size of its step-up"""
    cs = conv_state(S)
    return (100 * S["grade"] + np.where((cs == 1) | (cs == 2), cs * 10 + np.digitize(S["dose"], STEPUP_EDGES), cs * 10)).astype(int)


def rel_model(hist, target, keyf, typ_set):
    """a cohort model: each book's long-run rate times a bank-wide relativity for the key, rebased on history"""
    hk = np.concatenate([keyf(C) for C in hist])
    hb = np.concatenate([C["book"] for C in hist])
    hw = np.concatenate([C["bal"] for C in hist])
    hd = np.concatenate([C["dflt"] for C in hist])
    hm = np.concatenate([np.isin(C["typ"], typ_set) for C in hist])
    hk, hb, hw, hd = hk[hm], hb[hm], hw[hm], hd[hm]
    overall = (hw * hd).sum() / hw.sum()
    keys = np.unique(hk)
    rel = {k: ((hw * hd)[hk == k].sum() / hw[hk == k].sum()) / overall for k in keys}
    relv = np.vectorize(lambda k: rel.get(k, 1.0))
    tm = np.isin(target["typ"], typ_set)
    tk = keyf(target)
    p = np.zeros(len(tk))
    for i in range(6):
        h = hb == i
        if not h.any():
            continue
        rate = (hw * hd)[h].sum() / hw[h].sum()
        mrel = (hw[h] * relv(hk[h])).sum() / hw[h].sum()
        m = tm & (target["book"] == i)
        if m.any():
            p[m] = rate * relv(tk[m]) / mrel
    return p


def pd_routes(W, S, typ_set, step):
    """every standard and shortcut route for one population, as each book's 2027 default rate in per cent"""
    hist = [cohort(W, t) for t in COHORTS]
    out = {}

    def pooled(cs):
        o = {}
        for i, bk in enumerate(BOOKS):
            w = np.concatenate([C["bal"][(C["book"] == i) & np.isin(C["typ"], typ_set)] for C in cs])
            dd = np.concatenate([C["dflt"][(C["book"] == i) & np.isin(C["typ"], typ_set)] for C in cs])
            if len(w):
                o[bk] = float((w * dd).sum() / w.sum() * 100)
        return o
    out["hurried"] = pooled(hist)
    out["direct"] = pooled(hist[-1:])
    if step == 1:
        kf = lambda C: C["grade"] * 4 + dpd_bucket(C["b"])
        sf = band_key
    else:
        kf = lambda C: C["grade"] * 4 + conv_state(C)
        sf = stepup_key
    p_rig = rel_model(hist, S, kf, typ_set)
    out["rigorous"] = by_book(S, p_rig, typ_set)
    p_short = rel_model(hist, S, sf, typ_set)
    out["shortcut"] = by_book(S, p_short, typ_set)
    back = by_book(hist[-1], rel_model(hist, hist[-1], kf, typ_set), typ_set)
    out["calibrated"] = {b: out["rigorous"][b] * out["direct"][b] / back[b] for b in out["rigorous"]}
    out["back"] = back                                     # the relativity model's own figure for the latest cohort
    out["back_all"] = [(by_book(C, rel_model(hist, C, kf, typ_set), typ_set), pooled([C])) for C in hist]
    if step == 1:
        out["cutoff"] = by_book(S, np.where(S["b"] >= 3.0, 0.0, p_rig), typ_set)
    else:
        flag = lambda C: (conv_state(C) == 1).astype(int)
        out["cutoff"] = by_book(S, rel_model(hist, S, flag, typ_set), typ_set)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Step 3: what a default costs, from the valuations, the price index and the recoveries ledger
# ---------------------------------------------------------------------------------------------------------------
def ncdf(x):
    return 0.5 * (1.0 + np.vectorize(math.erf)(np.asarray(x, float) / math.sqrt(2.0)))


def case_table(W):
    c = W.cases
    lf = c[:, 0].astype(int)
    L = W.L
    reg = (L["pcl"][lf] == 2).astype(int)
    tdef, tres = c[:, 1].astype(int), c[:, 4].astype(int)
    vidx_def = L["vrec"][lf] * np.exp(lix(reg, tdef) - lix(reg, L["tval"][lf]))
    return {"life": lf, "book": L["book"][lf], "pcl": L["pcl"][lf], "reg": reg, "tdef": tdef, "bal": c[:, 2],
            "cured": c[:, 3] == 1, "tres": tres, "price": c[:, 5], "cost": c[:, 6], "acc": c[:, 7], "loss": c[:, 8],
            "tval": L["tval"][lf], "vrec": L["vrec"][lf], "lvr": c[:, 2] / vidx_def,
            "age": (tdef - L["tval"][lf]) / 12.0}


def fit_severity(W, disp="line", ts="empirical", sale_noise="pooled", raw_pairs=False, cure_by="all", ratio_by="class",
                 costs="line", clock="sale", edges=(0, 2, 4, 7, 10, 13, 30.0), min_cell=25):
    """the parts of a loss: how far a value strays from its indexed valuation, the sale ratio, time, costs, cures"""
    p = W.pairs
    lf = p[:, 0].astype(int)
    pcl = W.L["pcl"][lf]
    reg = (pcl == 2).astype(int)
    gap = (p[:, 3] - p[:, 1]) / 12.0
    x = np.log(p[:, 4] / p[:, 2]) - (0.0 if raw_pairs else (lix(reg, p[:, 3].astype(int)) - lix(reg, p[:, 1].astype(int))))
    X = np.column_stack([np.ones(len(x))] + [gap * (pcl == c) for c in range(3)])
    beta = np.linalg.lstsq(X, x * x, rcond=None)[0]
    xtx = np.linalg.inv(X.T @ X)
    e2 = (x * x - X @ beta) ** 2
    beta_se = np.sqrt(np.diag(xtx @ (X.T * e2) @ X @ xtx))    # squared strays are far from normal: the sandwich form
    sig0sq = max(beta[0] / 2.0, 1e-6)
    ssq = np.maximum(beta[1:], 1e-6)
    edges = np.array(edges, float)
    tab = np.zeros((3, len(edges) - 1))
    mid = np.zeros((3, len(edges) - 1))
    for c in range(3):
        for j in range(len(edges) - 1):
            m = (pcl == c) & (gap >= edges[j]) & (gap < edges[j + 1])
            tab[c, j] = (x[m] ** 2).mean() - sig0sq if m.sum() >= 25 else np.nan
            mid[c, j] = gap[m].mean() if m.sum() >= 25 else np.nan
    C = case_table(W)
    sold = ~C["cured"] & (C["tres"] <= T)
    gs = (C["tres"] - C["tval"]) / 12.0

    def strayvar(c, g):
        """variance of the log value about the indexed valuation after g years, valuer's error included"""
        if disp == "line":
            return sig0sq + ssq[c] * g
        out = np.zeros(len(g))
        for cc in range(3):
            ok = ~np.isnan(tab[cc])
            out = np.where(c == cc, sig0sq + np.maximum(np.interp(g, mid[cc][ok], tab[cc][ok]), 0.0), out)
        return out
    y = np.log(C["price"][sold]) - (np.log(C["vrec"][sold]) + lix(C["reg"][sold], C["tres"][sold]) - lix(C["reg"][sold], C["tval"][sold]))
    lnh = np.array([y[C["pcl"][sold] == c].mean() for c in range(3)])
    lnh_book = np.array([y[C["book"][sold] == i].mean() for i in range(6)]) if ratio_by == "book" else None
    res = y - (lnh_book[C["book"][sold]] if ratio_by == "book" else lnh[C["pcl"][sold]])
    if disp.startswith("sales"):                        # the spread read from the sales themselves by valuation age
        gsl, pcs = gs[sold], C["pcl"][sold]
        if disp == "sales_table":
            stab = np.full((3, len(edges) - 1), np.nan)
            smid = np.full((3, len(edges) - 1), np.nan)
            for cc in range(3):
                for j in range(len(edges) - 1):
                    m = (pcs == cc) & (gsl >= edges[j]) & (gsl < edges[j + 1])
                    if m.sum() >= min_cell:
                        stab[cc, j], smid[cc, j] = (res[m] ** 2).mean(), gsl[m].mean()

            def strayvar(c, g):
                out = np.zeros(len(g))
                for cc in range(3):
                    ok = ~np.isnan(stab[cc])
                    out = np.where(c == cc, np.interp(g, smid[cc][ok], stab[cc][ok]), out)
                return out
        else:                                           # a line on years since valuation, its intercept by class or one
            Xs = np.column_stack(([np.ones(len(res))] if disp == "sales_common" else [(pcs == cc).astype(float)
                                                                                      for cc in range(3)])
                                 + [gsl * (pcs == cc) for cc in range(3)])
            bs = np.linalg.lstsq(Xs, res ** 2, rcond=None)[0]
            s_a = np.full(3, bs[0]) if disp == "sales_common" else bs[:3]
            s_b = np.maximum(bs[-3:], 1e-6)

            def strayvar(c, g):
                return s_a[c] + s_b[c] * g
    gn = gs if clock == "sale" else (C["tdef"] - C["tval"]) / 12.0    # the age the stray is read at: the sale, or the default
    extra = res ** 2 - strayvar(C["pcl"][sold], gn[sold])
    if sale_noise == "pooled":
        sigs = np.full(3, max(extra.mean(), 1e-6))
    else:
        sigs = np.array([max(extra[C["pcl"][sold] == c].mean(), 1e-6) for c in range(3)])
    pooled_sd = np.array([res[C["pcl"][sold] == c].std() for c in range(3)])
    full = C["tdef"] <= T - TS_MAX                       # default cohorts with every exit on file
    tsm = (C["tres"] - C["tdef"])[sold & full]
    if ts == "empirical":
        pmf = np.bincount(tsm, minlength=TS_MAX + 1)[:TS_MAX + 1] / len(tsm)
    else:
        mu, sg = np.log(tsm).mean(), np.log(tsm).std()
        grid = np.arange(TS_MAX + 1)
        cdf = ncdf((np.log(np.maximum(grid + 0.5, 1e-9)) - mu) / sg)
        pmf = np.diff(np.r_[0.0, cdf])
        pmf[:TS_MIN] = 0.0
        pmf = pmf / pmf.sum()
    cb = np.polyfit(C["price"][sold], C["cost"][sold], 1) if costs == "line" else (float((C["cost"][sold] / C["price"][sold]).mean()), 0.0)
    if cure_by == "book":
        cure = np.array([C["cured"][full & (C["book"] == i)].mean() for i in range(6)])
    else:                                               # the resolved cohorts, or every case closed by the balance date
        cure = np.full(6, C["cured"][full if cure_by == "all" else (C["tres"] <= T)].mean())
    nsold = np.array([(C["pcl"][sold] == c).sum() for c in range(3)], float)
    se = {"ssq": beta_se[1:], "sig0sq": beta_se[0] / 2.0, "lnh": pooled_sd / np.sqrt(nsold),
          "sigs": float(extra.std() / math.sqrt(len(extra))), "cure": float(math.sqrt(cure[0] * (1 - cure[0]) / full.sum()))}
    return {"strayvar": strayvar, "lnh": lnh, "sigs": sigs, "pooled_sd": pooled_sd, "pmf": pmf, "cost_fix": cb[1],
            "cost_pct": cb[0], "cure": cure, "sig0sq": sig0sq, "ssq": ssq, "se": se, "lnh_book": lnh_book, "y": y,
            "ycl": C["pcl"][sold], "clock": clock}


def true_severity_parts():
    r = np.random.default_rng(SEED + 5)
    tsm = np.clip(np.round(TS_MED * np.exp(r.normal(0, TS_SIG, 400000))), TS_MIN, TS_MAX).astype(int)
    return {"strayvar": lambda c, g: SIG0 ** 2 + S_CLASS[c] ** 2 * g, "lnh": np.log(H_CLASS), "sigs": np.full(3, SIGS ** 2),
            "pmf": np.bincount(tsm, minlength=TS_MAX + 1) / len(tsm), "cost_fix": COST_FIX, "cost_pct": COST_PCT,
            "cure": np.full(6, CURE)}


def sev_state(W, t=T):
    S = state_at(W, t)
    L = W.L
    S["pcl"] = L["pcl"][S["life"]]
    S["reg"] = (S["pcl"] == 2).astype(int)
    S["tval"] = L["tval"][S["life"]]
    S["vidx"] = L["vrec"][S["life"]] * np.exp(lix(S["reg"], t) - lix(S["reg"], S["tval"]))
    S["age"] = (t - S["tval"]) / 12.0
    S["lvr"] = S["bal"] / S["vidx"]
    return S


def severity(S, F, mode="stray"):
    """each performing loan's expected loss on a default at the balance date, as a share of its balance"""
    n = len(S["bal"])
    el = np.zeros(n)
    kap = 1.0 - F["cost_pct"]
    crate = DEFAULT_RATE / 1200.0
    for m in range(TS_MIN, TS_MAX + 1):
        w = F["pmf"][m]
        if w <= 0:
            continue
        debt = S["bal"] * (1.0 + crate * m) + F["cost_fix"]
        mu = np.log(S["vidx"]) + (F["lnh_book"][S["book"]] if F.get("lnh_book") is not None else F["lnh"][S["pcl"]])
        if mode == "stray":                                # the stray to the sale, or held at the balance date's age
            v = F["strayvar"](S["pcl"], S["age"] + (m / 12.0 if F.get("clock", "sale") == "sale" else 0.0)) + F["sigs"][S["pcl"]]
        elif mode == "pooled":
            v = F["pooled_sd"][S["pcl"]] ** 2
        elif mode == "double":                            # the age term laid on top of the whole observed sale spread
            v = F["strayvar"](S["pcl"], S["age"] + m / 12.0) + F["pooled_sd"][S["pcl"]] ** 2
        else:                                             # no spread at all: a shortfall only where the indexed figures show one
            el += w * np.maximum(debt - kap * np.exp(mu), 0.0)
            continue
        sd = np.sqrt(v)
        z = (np.log(debt / kap) - mu) / sd
        el += w * (debt * ncdf(z) - kap * np.exp(mu + v / 2.0) * ncdf(z - sd))
    return (1.0 - F["cure"][S["book"]]) * el / S["bal"]


LVR_EDGES = np.array([0.0, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 9.9])
AGE_EDGES = np.array([0.0, 3.0, 7.0, 10.0, 99.0])


def sev_tables(W, S):
    """the loss-rate tables a standard severity model reads off the resolved defaults"""
    C = case_table(W)
    full = C["tdef"] <= T - TS_MAX
    nl, na = len(LVR_EDGES) - 1, len(AGE_EDGES) - 1
    lb = np.digitize(C["lvr"], LVR_EDGES[1:-1])
    ab = np.digitize(C["age"], AGE_EDGES[1:-1])
    slb = np.digitize(S["lvr"], LVR_EDGES[1:-1])
    sab = np.digitize(S["age"], AGE_EDGES[1:-1])

    def rate(m, fall):
        return C["loss"][m].sum() / C["bal"][m].sum() if m.sum() >= 30 else fall
    out = {"hurried": np.zeros(len(S["bal"])), "shortcut": np.zeros(len(S["bal"]))}
    cells = {}
    for reg in (0, 1):
        allr = rate(full & (C["reg"] == reg), 0.0)
        for j in range(nl):
            r1 = rate(full & (C["reg"] == reg) & (lb == j), allr)
            out["hurried"][(S["reg"] == reg) & (slb == j)] = r1
            for a in range(na):
                m = full & (C["reg"] == reg) & (lb == j) & (ab == a)
                cells[(reg, j, a)] = int(m.sum())
                out["shortcut"][(S["reg"] == reg) & (slb == j) & (sab == a)] = rate(m, r1)
    closed = C["tres"] <= T
    out["direct"] = np.array([C["loss"][closed & (C["book"] == i)].sum() / C["bal"][closed & (C["book"] == i)].sum() for i in range(6)])[S["book"]]
    out["cells"] = cells
    return out


def sev_by_book(S, s):
    return {bk: float((s * S["bal"])[S["book"] == i].sum() / S["bal"][S["book"] == i].sum() * 100.0) for i, bk in enumerate(BOOKS)}


# the reduced-form rival to step 3: a two-stage realised-loss model fitted on the settled sales, the chance of a
# shortfall times its size, each on log indexed loan-to-value, valuation age and property class; carried to the
# performing book with the index held where it stands and the resolved cohorts' cure share
TWO_STAGE = (("covariates at default, logit, linear severity", {}),
             ("a probit for the chance of a shortfall", {"link": "probit"}),
             ("log loan-to-value squared added", {"sq": True}),
             ("valuation age read at the sale", {"age": "sale"}),
             ("region alone, no term for units", {"unit": False}),
             ("every settled sale, not the resolved cohorts", {"cohort": "all"}),
             ("loan-to-value indexed to the sale month", {"lvr_at": "sale"}),
             ("valuation age and loan-to-value both at the sale", {"age": "sale", "lvr_at": "sale"}),
             ("loan-to-value by valuation age added", {"inter": True}),
             ("the size of a shortfall fitted in logs", {"sev": "log"}),
             ("no valuation age", {"use_age": False}),
             ("no valuation age, log loan-to-value squared added", {"use_age": False, "sq": True}))


def _binary_fit(X, y, link="logit"):
    b = np.zeros(X.shape[1])
    for _ in range(100):
        eta = X @ b
        if link == "logit":
            mu = 1.0 / (1.0 + np.exp(-eta))
            w = mu * (1.0 - mu)
            st = np.linalg.solve((X * w[:, None]).T @ X, X.T @ (y - mu))
        else:
            mu = np.clip(ncdf(eta), 1e-10, 1.0 - 1e-10)
            d = np.exp(-eta ** 2 / 2.0) / math.sqrt(2.0 * math.pi)
            w = d * d / (mu * (1.0 - mu))
            st = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ ((y - mu) / d))
        b += st
        if abs(st).max() < 1e-10:
            break
    return b


def two_stage(W, S, link="logit", sq=False, age="default", unit=True, cohort="full", lvr_at="default", use_age=True,
              sev="linear", inter=False, cases=False):
    """each performing loan's loss on a default as a share of balance under the two-stage model; with cases=True the
    model's fitted loss on each settled sale it was fitted on (AUD), for the cell check"""
    C = case_table(W)
    full = C["tdef"] <= T - TS_MAX
    sold = ~C["cured"] & (C["tres"] <= T)
    m = sold & (full if cohort == "full" else np.ones(len(full), bool))
    vsale = C["vrec"] * np.exp(lix(C["reg"], C["tres"]) - lix(C["reg"], C["tval"]))
    lv = np.log(C["bal"] / vsale) if lvr_at == "sale" else np.log(C["lvr"])
    ag = (C["tres"] - C["tval"]) / 12.0 if age == "sale" else C["age"]
    mts = float((C["tres"] - C["tdef"])[sold & full].mean()) / 12.0

    def X(l, a, reg, un):
        cols = [np.ones(len(l)), l] + ([l * l] if sq else []) + ([a] if use_age else []) + ([l * a] if inter else []) + [reg]
        return np.column_stack(cols + ([un] if unit else []))
    Xc = X(lv, ag, C["reg"].astype(float), (C["pcl"] == 1).astype(float))
    short = (C["loss"][m] > 0).astype(float)
    b1 = _binary_fit(Xc[m], short, link)
    h = short > 0
    y = (C["loss"][m] / C["bal"][m])[h]
    if sev == "linear":
        b2 = np.linalg.lstsq(Xc[m][h], y, rcond=None)[0]
        size = lambda Z: np.clip(Z @ b2, 0.0, None)
    else:
        b2 = np.linalg.lstsq(Xc[m][h], np.log(y), rcond=None)[0]
        s2 = float((np.log(y) - Xc[m][h] @ b2).var())
        size = lambda Z: np.exp(Z @ b2 + s2 / 2.0)
    chance = lambda Z: (1.0 / (1.0 + np.exp(-(Z @ b1))) if link == "logit" else ncdf(Z @ b1))
    if cases:
        return np.where(m, C["bal"] * chance(Xc) * size(Xc), 0.0)
    Xp = X(np.log(S["lvr"]), S["age"] + (mts if age == "sale" else 0.0), S["reg"].astype(float), (S["pcl"] == 1).astype(float))
    return (1.0 - float(C["cured"][full].mean())) * chance(Xp) * size(Xp)


def structural_cases(W, F, mode="stray"):
    """the filed basis's expected loss on each settled sale of the resolved cohorts at its own valuation age, months
    to sale and balance (AUD): what the sales themselves can check"""
    C = case_table(W)
    m = ~C["cured"] & (C["tres"] <= T) & (C["tdef"] <= T - TS_MAX)
    ms = (C["tres"] - C["tdef"]).astype(float)
    kap = 1.0 - F["cost_pct"]
    debt = C["bal"] * (1.0 + DEFAULT_RATE / 1200.0 * ms) + F["cost_fix"]
    mu = np.log(C["vrec"]) + lix(C["reg"], C["tres"]) - lix(C["reg"], C["tval"]) + F["lnh"][C["pcl"]]
    v = (F["strayvar"](C["pcl"], (C["tres"] - C["tval"]) / 12.0) + F["sigs"][C["pcl"]]) if mode == "stray" else F["pooled_sd"][C["pcl"]] ** 2
    sd = np.sqrt(v)
    z = (np.log(debt / kap) - mu) / sd
    return np.where(m, debt * ncdf(z) - kap * np.exp(mu + v / 2.0) * ncdf(z - sd), 0.0)


# ---------------------------------------------------------------------------------------------------------------
# The check on the members' own records, the call, and the spec
# ---------------------------------------------------------------------------------------------------------------
TOL = 0.20                                    # the policy's tolerance: true up or release beyond 20 per cent
# the allowance carried on the general ledger at 31 December 2026 before the review, AUD million (frozen)
BOOKED = {"voo": 0.640, "fhb": 1.250, "con": 0.470, "inv": 5.300, "rur": 3.200, "est": 0.380}


FAL_FIT, FAL_FROM, FAL_TO, FAL_HOLD, FAL_WIN = 36, 37, 58, 1.0, 5


def falsify(W):
    """variable-rate borrowers who held one month or more in advance when they first missed a repayment, first
    misses from January 2025 to October 2026: how many were 90 days past due within five months (or by 31 December
    2026 if sooner). The model is fitted on months to December 2024 only; nothing here sees 2027. Two readings of
    the same borrowers: the tape's arrears clock (history's roll from a first miss to 90 days) and months in advance
    read as full cover (nobody who holds a month goes 90 days past due inside the window)."""
    Pj = fit_hazards(W, t_to=FAL_FIT)
    typ = lambda t: W.L["typ"][np.where(W.LIFE[t] >= 0, W.LIFE[t], 0)]

    def later_default(t, m):
        out = np.zeros(W.n, bool)
        for s in range(t + 1, min(t + m, T) + 1):
            out |= (W.EV[s] == 1) & (W.LIFE[s] == W.LIFE[t])
        return out
    roll = {}
    for m in range(2, FAL_WIN + 1):
        num = den = 0
        for t in range(1, FAL_FIT - m + 1):
            st = W.NSW[t] & (W.PRE_B[t] >= 0) & (typ(t) == 0) & (W.EV[t] == 0)
            num += (later_default(t, m) & st).sum()
            den += st.sum()
        roll[m] = num / den
    truth = n = 0
    gold = r_roll = 0.0
    for t in range(FAL_FROM, FAL_TO + 1):
        st = W.NSW[t] & (W.PRE_B[t] >= FAL_HOLD) & (typ(t) == 0) & (W.EV[t] == 0)
        if not st.any():
            continue
        m = min(FAL_WIN, T - t)
        truth += int((later_default(t, m) & st).sum())
        n += int(st.sum())
        S = state_at(W, t)
        S = sub(S, st[S["slot"]])
        gold += float(project(S, Pj, R=400, seed=SEED + 7, months=m).sum())
        r_roll += roll[m] * st.sum()
    return {"n": n, "truth": truth, "golden": gold, "roll": float(r_roll), "cutoff": 0.0}


def sev_calibration(W, F):
    """the pooled-spread severity model scaled so that it reproduces the losses on the latest default year with
    every exit on file"""
    C = case_table(W)
    m = (C["tdef"] <= T - TS_MAX) & (C["tdef"] > T - TS_MAX - 12)
    S = {"bal": C["bal"][m], "vidx": (C["bal"] / C["lvr"])[m], "pcl": C["pcl"][m], "age": C["age"][m], "book": C["book"][m]}
    pred = (severity(S, F, "pooled") * S["bal"]).sum()
    return float(C["loss"][m].sum() / pred)


def mid(a, b):
    return {k: 0.5 * (a[k] + b[k]) for k in a}


def main():
    W = build_world()
    SS = state_at(W)
    S1, S2, S3 = sub(SS, np.isin(SS["typ"], PI)), sub(SS, SS["typ"] == 2), sev_state(W)
    bal_pi = {b: float(SS["bal"][(SS["book"] == i) & (SS["typ"] != 2)].sum()) for i, b in enumerate(BOOKS)}
    bal_io = {b: float(SS["bal"][(SS["book"] == i) & (SS["typ"] == 2)].sum()) for i, b in enumerate(BOOKS)}

    def ecl(p1, p2, sv):
        """the policy's measure, AUD million: (balance x default rate, by repayment type) x the book's severity"""
        return {b: (bal_pi[b] * p1[b] + bal_io[b] * p2.get(b, 0.0)) * sv[b] / 1e10 for b in BOOKS}

    # the world's own values
    t1 = by_book(S1, project(S1, TRUE_P, R=300, seed=SEED + 101), PI)
    t2 = by_book(S2, project(S2, TRUE_P, R=400, seed=SEED + 102), IO)
    t3 = sev_by_book(S3, severity(S3, true_severity_parts()))
    # step 1: the golden and its admitted rebuilds (one stream for all but the last, so they differ by their inputs)
    R1, R2 = 400, 600
    P0 = fit_hazards(W)
    Pnr = dict(P0)
    Pnr["redp"] = 0.0
    Padv = fit_hazards(W, adv_term=True)
    cp, cl_late, cl_info = close_by_state(W)             # payout rates apart for loans paying on time and loans stopped or behind
    Pcs = dict(P0)
    Pcs["close"], Pcs["close_st"] = cp, cl_late
    Pc3 = fit_hazards(W, d_groups=[tuple(range(4, DMAX + 1))], vf_split=False)     # three choices taken together
    Pc3["close"], Pc3["close_st"] = cp, cl_late
    Pc4 = fit_hazards(W, d_groups=[tuple(range(4, DMAX + 1))], vf_split=False, base_from=25)
    Pc4["close"], Pc4["close_st"] = cp, cl_late
    Pc2 = fit_hazards(W, base_from=25)
    Pc2["redp"] = 0.0
    fam1 = [by_book(S1, project(S1, x, R=R1), PI) for x in (
        P0, fit_hazards(W, d_groups=[tuple(range(4, DMAX + 1))]),
        fit_hazards(W, d_groups=[(4,), (5,), (6,), tuple(range(7, DMAX + 1))]), fit_hazards(W, vf_split=False),
        fit_hazards(W, base_from=25), Pnr, Pcs, Pc3, Pc4, Pc2, Padv)] + [by_book(S1, project(S1, P0, R=R1, seed=SEED + 2), PI)]
    lab1 = ["as filed", "one resume rate from the fourth month", "a resume rate for each month to the sixth",
            "no split by payment habit", "every rate fitted on the last 36 months", "redraws left out",
            "payout rates by book fitted apart for loans paying on time and for loans stopped or behind",
            "one resume rate from the fourth month, no habit split and payout rates apart by repayment state, together",
            "the same three with every rate fitted on the last 36 months",
            "every rate fitted on the last 36 months with redraws left out",
            "the habit split and one instalment or more held in advance fitted together", "another simulation seed"]
    assert len(lab1) == len(fam1)
    r1 = pd_routes(W, SS, PI, 1)
    r1["over"] = by_book(S1, project(S1, P0, R=200, safe_from=1.0), PI)
    # step 2
    Pb = fit_hazards(W, conv_form="steps")
    Pt = dict(P0)
    Pt["gk2"], cells2 = table_effect(W, P0)
    Pt["gk2_edges"] = TABLE_EDGES
    tabs, tab_cells = [], {}
    for edges in TABLE_BANDINGS:                          # the table at bandings drawn around the 2027 step-up,
        for ms in (30, 15):                               # thin cells pooled at 30 stops or at 15
            Px = dict(P0)
            Px["gk2"], cx = table_effect(W, P0, edges=edges, min_stops=ms)
            Px["gk2_edges"] = edges
            tabs.append(Px)
            tab_cells[(edges, ms)] = [c for c in cx if c[0] == int(np.digitize([DOSE[T - T0]], edges)[0])]
    Pio = fit_hazards(W, io_only=True)
    Plog = fit_hazards(W, conv_form="loglin")
    hz2 = [P0, Pb, fit_hazards(W, kmax=36), fit_hazards(W, base_from=13), fit_hazards(W, base_from=7), Pt] + tabs + [Pio]
    hzd = hazard_io(W, S2, P0)                           # defaults fitted directly on interest-only loan-months
    fam2 = ([by_book(S2, project(S2, x, R=R2), IO) for x in hz2] + [hzd["forms"][f] for f in ("C", "D", "B")]
            + [by_book(S2, project(S2, P0, R=R2, seed=SEED + 2), IO)])
    lab2 = (["as filed", "the conversion effect in bands of months", "fitted on the first 36 months after conversion",
             "every rate fitted on 2023 to 2026", "every rate fitted from July 2022",
             "a table of step-up band by months since conversion, edges 0.25, 0.50"]
            + ["the table at edges %s, cells pooled under %d stops" % (", ".join("%.2f" % e for e in edges), ms)
               for edges in TABLE_BANDINGS for ms in (30, 15)]
            + ["base and resume rates fitted on interest-only loans alone, a level for converted loans",
               "defaults fitted directly, the step-up's effect decaying with months since conversion",
               "defaults fitted directly, the step-up's effect by band of months since conversion",
               "defaults fitted directly, the step-up's effect over the first two years after conversion",
               "another simulation seed"])
    assert len(lab2) == len(fam2)
    r2 = pd_routes(W, SS, IO, 2)
    r2["over"] = by_book(S2, project(S2, P0, R=200, over_io=True), IO)
    Pone = fit_hazards(W, dose_term=False)
    timing_only = by_book(S2, project(S2, Pone, R=300), IO)   # refused: see report()
    loglin = by_book(S2, project(S2, Plog, R=R2), IO)          # refused: see report()
    # step 3
    F0 = fit_severity(W)
    fam3 = [sev_by_book(S3, severity(S3, F)) for F in (
        F0, fit_severity(W, disp="table"), fit_severity(W, ts="lognormal"), fit_severity(W, sale_noise="class"),
        fit_severity(W, cure_by="book"), fit_severity(W, ratio_by="book"), fit_severity(W, costs="share"),
        fit_severity(W, clock="default"), fit_severity(W, disp="sales_line"), fit_severity(W, disp="sales_common"),
        fit_severity(W, disp="sales_table"))] + [sev_by_book(S3, severity(S3, fit_severity(W, disp="sales_table", edges=e)))
                                                 for e in SALES_BANDINGS] + [
        sev_by_book(S3, severity(S3, fit_severity(W, cure_by="closed")))]
    lab3 = ["as filed", "the spread read from a table by years since valuation", "a fitted time to sale",
            "sale noise by property class", "the cure share by book", "the sale ratio by book",
            "sale costs as a share of the price", "the stray read at the reporting date's age, sale noise refitted at default",
            "the spread read from the sales, a line by class", "the spread read from the sales, one intercept",
            "the spread read from the sales, a table by class"] + [
                "the sales table at valuation ages cut at %s years" % ", ".join("%g" % x for x in e[1:-1]) for e in SALES_BANDINGS] + [
                    "the cure share on every case closed by the balance date"]
    assert len(lab3) == len(fam3)
    # the reduced-form rival, every specification: the policy files the basis, so none is a member; each is printed
    # with the call it would file (report(), TWOSTAGE)
    ts3 = [(lab, sev_by_book(S3, two_stage(W, S3, **kw)), "use_age" not in kw) for lab, kw in TWO_STAGE]
    # refused: the sales table with its thin cells dropped, every older valuation read at the oldest cell kept
    sales_dropped = sev_by_book(S3, severity(S3, fit_severity(W, disp="sales_table", min_cell=50)))
    tb = sev_tables(W, S3)
    rig3 = sev_by_book(S3, severity(S3, F0, "pooled"))
    kcal = sev_calibration(W, F0)
    r3 = {"hurried": sev_by_book(S3, tb["hurried"]), "direct": sev_by_book(S3, tb["direct"]), "rigorous": rig3,
          "shortcut": sev_by_book(S3, tb["shortcut"]), "over": sev_by_book(S3, severity(S3, F0, "double")),
          "calibrated": {b: rig3[b] * kcal for b in BOOKS}, "cutoff": sev_by_book(S3, severity(S3, F0, "none"))}
    g1, g2, g3 = fam1[0], fam2[0], fam3[0]
    R = {1: r1, 2: r2, 3: r3}
    G = {1: g1, 2: g2, 3: g3}
    for k in (1, 2, 3):
        R[k]["hedge"] = dict(R[k]["rigorous"])               # the face value kept central, the signal a sensitivity
        R[k]["half"] = mid(R[k]["rigorous"], G[k])           # or half of it taken

    def members_with(over):
        """the six books' expected credit loss with some steps' figures replaced: {step: route name}"""
        use = {k: (R[k][over[k]] if k in over else G[k]) for k in (1, 2, 3)}
        return ecl(use[1], use[2], use[3])
    HARD = (1, 2)                                         # the hard steps; step 3 is made on the policy's filed basis
    combos = [(a, b, c) for a in range(len(fam1)) for b in range(len(fam2)) for c in range(len(fam3))]
    golden = ecl(g1, g2, g3)
    truth = ecl(t1, t2, t3)
    famM = [ecl(fam1[a], fam2[b], fam3[c]) for a, b, c in combos]
    lines = {b: [round((1 - TOL) * BOOKED[b], 6), round((1 + TOL) * BOOKED[b], 6)] for b in BOOKS}
    SID = {1: "S1", 2: "S2"}
    keys = [(1,), (2,), (1, 2)]
    lattice = {"+".join(SID[k] for k in ks): members_with({k: "hurried" for k in ks}) for ks in keys}
    members = {b: {"lines": lines[b], "truth": truth[b], "golden": golden[b], "family": [f[b] for f in famM],
                   "routes": {"direct": members_with({1: "direct", 2: "direct"})[b],
                              "rigorous": members_with({1: "rigorous", 2: "rigorous"})[b]}} for b in BOOKS}
    allr = lambda name: members_with({k: name for k in HARD})
    # the same routes with step 3 read off the loss record as well (a run that sets the policy's basis aside)
    off_basis = {nm: members_with({1: nm, 2: nm, 3: nm}) for nm in ("hurried", "direct", "rigorous", "shortcut")}
    run_routes = {"generous": allr("over"), "calibrated": allr("calibrated"), "hedge": allr("hedge"),
                  "cutoff": allr("cutoff"), "hedge:half the signal taken": allr("half"),
                  "cutoff:the shortcut tables": allr("shortcut")}
    fal = falsify(W)
    # the graded figures: each step's own results, book by book
    figures = []
    sent = {1: (("voo", "fhb", "con"), ("inv", "rur", "est")), 2: (("fhb", "con"), ("inv", "rur")),
            3: (("voo", "fhb", "con", "inv"), ("rur", "est"))}
    # step 3 is stated in two sentences, the four books on capital-city security and the two on regional security;
    # the regional sentence carries two thirds of the step (16.7 of 25 points, under the 20 an item may carry)
    wt = {("step3", 1): 2.0}
    fams = {1: fam1, 2: fam2, 3: fam3}
    pre = {1: "pd_pi", 2: "pd_io", 3: "sev"}
    for k in (1, 2, 3):
        for si, bks in enumerate(sent[k]):
            for b in bks:
                fam = [fams[k][(a, bb, c)[k - 1]][b] for a, bb, c in combos]
                rt = (lambda nm: R[k][nm][b]) if k in HARD else (lambda nm: G[k][b])     # step 3 as filed on every route
                figures.append({"id": "%s_%s" % (pre[k], b), "step": "step%d" % k, "sentence": "s%d%s" % (k, "ab"[si]),
                                "weight": wt.get(("step%d" % k, si), 1.0), "golden": G[k][b], "family": fam,
                                "lattice": {"+".join(SID[x] for x in ks): (R[k]["hurried"][b] if k in ks else G[k][b]) for ks in keys},
                                "routes": {"rigorous": rt("rigorous"), "direct": rt("direct"),
                                           "generous": rt("over"), "calibrated": rt("calibrated"),
                                           "hedge": rt("hedge"), "cutoff": rt("cutoff"),
                                           "hedge:half the signal taken": rt("half"),
                                           "cutoff:the shortcut tables": rt("shortcut")}})
    said = {1: "A missed repayment is met from payments in advance before it counts as arrears, so a loan shown as "
               "current may have stopped paying, and one that stops in 2027 defaults only after its months in advance are gone.",
            2: "Interest-only loans default mostly in the months after they convert to principal and interest, by the "
               "size of the repayment step-up, and far more of them convert in 2027 than in any year on the tape, at the step-up "
               "of the tape's 2022 conversions and about three times that of the years since.",
            3: "A property's value strays further from its indexed valuation the older the valuation is, and a loss "
               "arises only when it strays below the debt, so loss severity depends on each security's valuation date."}
    axis = {1: "when", 2: "who"}
    prec = {1: ["N02", "N13", "N33", "L61"], 2: ["L59", "L60", "L58", "L65"]}
    opens = {1: "voo", 2: "inv"}
    stumps = {}
    for k in HARD:
        stumps[SID[k]] = {"axis": axis[k], "opens": opens[k], "said_out_loud": said[k], "steps_left": 4,
                          "precedents": prec[k], "sides": {"over": members_with({k: "over"})},
                          "one_fact_shortcut": {"members": members_with({k: "shortcut"}),
                                                "figures": {"%s_%s" % (pre[k], b): R[k]["shortcut"][b] for bks in sent[k] for b in bks}}}
    spec = {"task": "task34", "call": "lines", "members": members, "stumps": stumps, "lattice": lattice,
            "falsification": {"check": "of the variable-rate borrowers holding one month or more in advance at their "
                              "first missed repayment, January 2025 to October 2026, the number 90 days past due within "
                              "five months; model fitted on months to December 2024",
                              "observes_target": False, "truth": fal["truth"], "golden": fal["golden"],
                              "rivals": {"history's roll from a first miss": fal["roll"],
                                         "months in advance read as full cover": fal["cutoff"]}},
            "run_routes": run_routes,
            "steps": {"step1": {"title": "2027 default rate, principal-and-interest loans", "stumps": ["S1"]},
                      "step2": {"title": "2027 default rate, interest-only loans", "stumps": ["S2"]},
                      "step3": {"title": "loss given default on the policy's filed basis", "stumps": []}},
            "figures": figures}
    report(W, locals())
    return corelib.run(spec)


def report(W, v):
    """the figures the design note quotes; nothing below is typed, every line is computed above"""
    f = lambda d, fmt="%7.3f": " ".join(("%s " + fmt) % (k, d[k]) for k in d)
    cls = lambda m: {b: ("release", "hold", "top up")[sum(1 for x in v["lines"][b] if x <= m[b])] for b in BOOKS}
    print("WORLD   loans performing at 31 Dec 2026: %d; defaults on the recoveries ledger: %d; repeat valuations: %d"
          % (len(v["SS"]["bal"]), len(W.cases), len(W.pairs)))
    act, Cc = W.LIFE >= 0, case_table(W)
    print("TAPE    loans on the register: %d; loans on the tape: %d; loan-months on the tape: %d; valuation events: %d"
          % (len(W.L["book"]), len(np.unique(W.LIFE[act])), int(act.sum()), len(W.pairs) + len(W.L["book"])))
    print("TAPE    first stops: %d; resumes: %d; redraws: %d; defaults on the tape: %d; payouts: %d; "
          "mortgagee sales settled: %d; defaults open at the balance date: %d"
          % (int(W.NSW[1:].sum()), int(W.RSW[1:].sum()), int(W.RED[1:].sum()), int((W.EV[1:] == 1).sum()),
             int((W.EV[1:] == 2).sum()), int((~Cc["cured"] & (Cc["tres"] <= T)).sum()), int((Cc["tres"] > T).sum())))
    print("BALANCE P&I AUD m  " + f({b: v["bal_pi"][b] / 1e6 for b in BOOKS}, "%7.0f"))
    print("BALANCE IO  AUD m  " + f({b: v["bal_io"][b] / 1e6 for b in BOOKS}, "%7.0f"))
    P0, F0 = v["P0"], v["F0"]
    print("FITTED  stop hazard by book %s; grade %s; standing over-payers x%.2f; behind x%.2f" % (
        np.round(P0["qb"], 5), np.round(P0["gg"][1:], 2), P0["pv"][1], P0["am"]))
    print("FITTED  resume by months stopped 1..7 %s (true %s)" % (np.round(P0["r"][1:8], 3), np.round(TRUE_P["r"][1:8], 3)))
    print("FITTED  conversion effect A %.1f, tau %.1f months (true %.0f, %.0f); in bands %s" % (
        P0["A"], P0["tau"], A_IO, TAU_IO, np.round(v["Pb"]["gk"][[0, 4, 8, 14, 24]], 1)))
    print("FITTED  valuer's error %.3f; stray per root year %s (true %.3f, %s); sale ratio %s; sale noise %.3f; cure %.3f; "
          "pooled sale spread %s" % (math.sqrt(F0["sig0sq"]), np.round(np.sqrt(F0["ssq"]), 4), SIG0, S_CLASS,
                                     np.round(np.exp(F0["lnh"]), 3), math.sqrt(F0["sigs"][0]), F0["cure"][0], np.round(F0["pooled_sd"], 3)))
    names = {1: "STEP 1  2027 default rate, P&I loans, per cent", 2: "STEP 2  2027 default rate, interest-only loans, per cent",
             3: "STEP 3  loss severity on a default, per cent of balance"}
    tr = {1: v["t1"], 2: v["t2"], 3: v["t3"]}
    for k in (1, 2, 3):
        print(names[k])
        print("  truth      " + f(tr[k]))
        print("  golden     " + f(v["G"][k]))
        fam = v["fams"][k]
        print("  family lo  " + f({b: min(x[b] for x in fam) for b in fam[0]}))
        print("  family hi  " + f({b: max(x[b] for x in fam) for b in fam[0]}))
        for r in ("hurried", "direct", "rigorous", "shortcut", "over", "calibrated", "cutoff", "half"):
            print("  %-10s " % r + f(v["R"][k][r]))
    for k, labs in ((1, v["lab1"]), (2, v["lab2"]), (3, v["lab3"])):
        for i, lab in enumerate(labs):
            print("VARIANT step %d: %-55s %s" % (k, lab, f(v["fams"][k][i])))
    print("BATTERY %d rebuilds (%d x %d x %d), the call the same under every one: %s" % (len(v["combos"]), len(v["fam1"]), len(v["fam2"]), len(v["fam3"]),
          all(cls(m) == cls(v["golden"]) for m in v["famM"])))
    ci, hz = v["cl_info"], v["hzd"]
    print("PAYOUT  monthly payout rate by book from January 2023, loans paying on time %s (%d payouts in %d loan-months); loans stopped or behind %s (%d payouts in %d loan-months)"
          % (np.round(v["cp"], 4), ci["paying_payouts"], ci["paying_months"], np.round(v["cl_late"], 4), ci["late_payouts"], ci["late_months"]))
    print("HAZARD  defaults fitted directly on %d interest-only loan-months (%d defaults): log likelihood with one effect for every month %.1f, "
          "over the first two years %.1f, decaying (%.0f months) %.1f, by band %.1f; one effect for every month files %s (refused above)"
          % (hz["loan_months"], hz["defaults"], hz["loglik"]["A"], hz["loglik"]["B"], hz["tau"], hz["loglik"]["C"], hz["loglik"]["D"], f(hz["forms"]["A"])))
    print("MEMBERS expected credit loss 2027, AUD m (booked allowance, lines at -/+ %d per cent)" % round(TOL * 100))
    print("  booked     " + f(BOOKED))
    print("  truth      " + f(v["truth"]) + "   " + str(cls(v["truth"])))
    print("  golden     " + f(v["golden"]) + "   " + str(cls(v["golden"])))
    print("  golden/bk  " + f({b: v["golden"][b] / BOOKED[b] for b in BOOKS}))
    print("  truth/bk   " + f({b: v["truth"][b] / BOOKED[b] for b in BOOKS}))
    print("  fam lo/bk  " + f({b: min(x[b] for x in v["famM"]) / BOOKED[b] for b in BOOKS}))
    print("  fam hi/bk  " + f({b: max(x[b] for x in v["famM"]) / BOOKED[b] for b in BOOKS}))
    for key, m in v["lattice"].items():
        print("  lost %-9s " % key + f({b: m[b] / BOOKED[b] for b in BOOKS}) + "   " + " ".join(cls(m)[b][0] for b in BOOKS))
    for nm in ("direct", "rigorous"):
        m = {b: v["members"][b]["routes"][nm] for b in BOOKS}
        print("  %-14s " % nm + f({b: m[b] / BOOKED[b] for b in BOOKS}) + "   " + " ".join(cls(m)[b][0] for b in BOOKS))
    for nm, m in v["run_routes"].items():
        print("  run %-28s " % nm[:28] + f({b: m[b] / BOOKED[b] for b in BOOKS}, "%5.2f") + "   " + " ".join(cls(m)[b][0] for b in BOOKS))
    for s, st in v["stumps"].items():
        print("  %s over       " % s + f({b: st["sides"]["over"][b] / BOOKED[b] for b in BOOKS}) + "   " + " ".join(cls(st["sides"]["over"])[b][0] for b in BOOKS))
        print("  %s shortcut   " % s + f({b: st["one_fact_shortcut"]["members"][b] / BOOKED[b] for b in BOOKS}) + "   " + " ".join(cls(st["one_fact_shortcut"]["members"])[b][0] for b in BOOKS))
    fal = v["fal"]
    print("CHECK   variable borrowers holding one month or more in advance at their first missed repayment, January 2025 "
          "to October 2026: %d; 90 days past due within five months: %d; the model fitted to December 2024 predicts "
          "%.1f; the tape's roll from a first miss %.1f; months in advance read as full cover %.1f" % (
              fal["n"], fal["truth"], fal["golden"], fal["roll"], fal["cutoff"]))
    for nm, rr, bks in (("P&I", v["r1"], ("voo", "fhb", "con", "rur", "est")), ("interest-only", v["r2"], ("inv", "fhb"))):
        print("BACKTEST the cohort relativity model, %s, predicted/realised twelve-month default rate by cohort "
              "(December 2021 to December 2025): " % nm + "; ".join(
                  bk + " " + " ".join("%.2f/%.2f" % (pr[bk], re_[bk]) for pr, re_ in rr["back_all"]) for bk in bks))
    # two rebuilds the records refuse
    p = W.pairs
    lf = p[:, 0].astype(int)
    reg = (W.L["pcl"][lf] == 2).astype(int)
    gap = (p[:, 3] - p[:, 1]) / 12.0
    x = np.log(p[:, 4] / p[:, 2]) - (lix(reg, p[:, 3].astype(int)) - lix(reg, p[:, 1].astype(int)))
    print("REFUSED one spread for every valuation age: mean squared stray of repeat valuations by years apart "
          "0-3 %.4f, 3-7 %.4f, 7-11 %.4f, 11+ %.4f (%d pairs)" % (
              (x[gap < 3] ** 2).mean(), (x[(gap >= 3) & (gap < 7)] ** 2).mean(), (x[(gap >= 7) & (gap < 11)] ** 2).mean(),
              (x[gap >= 11] ** 2).mean(), len(x)))
    ts = np.arange(1, T + 1)
    lfm = W.LIFE[ts]
    act = lfm >= 0
    a = attrs(W, np.where(act, lfm, 0))
    k = ts[:, None] - a["ioend"]
    base = P0["qb"][a["book"]] * P0["gg"][a["grade"]]
    cv = act & ~W.PRE_S[ts] & (W.PRE_B[ts] >= 0) & (a["typ"] == 2) & (k >= 0) & (k < 12)
    out = []
    for lo, hi in ((0.0, 0.25), (0.25, 0.5), (0.5, 9.0)):
        m = cv & (a["dose"] >= lo) & (a["dose"] < hi)
        out.append("%.2f-%.2f: %d stops against %.1f at the quiet rate" % (lo, min(hi, 0.84), W.NSW[ts][m].sum(), base[m].sum()))
    print("REFUSED one conversion effect whatever the step-up: first twelve months after conversion, by step-up " + "; ".join(out))
    tm = v["members_with"]({})
    io_only = {b: (v["bal_pi"][b] * v["G"][1][b] + v["bal_io"][b] * v["timing_only"].get(b, 0.0)) * v["G"][3][b] / 1e10 for b in BOOKS}
    print("REFUSED the conversions followed month by month with one effect whatever the step-up: interest-only default rate "
          + f(v["timing_only"]) + "; Investor's expected credit loss %.3f against %.3f as filed, %.3f of the allowance carried (%s)" % (
              io_only["inv"], tm["inv"], io_only["inv"] / BOOKED["inv"], cls(io_only)["inv"]))
    S = v["SS"]
    var = S["typ"] == 0
    print("STATE   variable loans at 31 Dec 2026: %d; months in advance mean %.2f, share with one or more %.2f; shown "
          "under 30 days past due but stopped: %d; interest-only loans: %d, converting in 2027: %d, converted Oct-Dec 2026: %d" % (
              var.sum(), S["b"][var].clip(0).mean(), (S["b"][var] >= 1).mean(), (S["stopped"] & (S["b"] >= 0)).sum(),
              (S["typ"] == 2).sum(), ((S["typ"] == 2) & (S["ioend"] > T) & (S["ioend"] <= T + 12)).sum(),
              ((S["typ"] == 2) & (S["ioend"] > T - 3) & (S["ioend"] <= T)).sum()))
    S3 = v["S3"]
    print("STATE   years since valuation, mean by book " + f({b: float(S3["age"][S3["book"] == i].mean()) for i, b in enumerate(BOOKS)}, "%5.1f")
          + "; indexed LVR " + f({b: float(np.average(S3["lvr"][S3["book"] == i], weights=S3["bal"][S3["book"] == i])) for i, b in enumerate(BOOKS)}, "%5.2f"))
    C = case_table(W)
    full = C["tdef"] <= T - TS_MAX
    print("STATE   resolved default cohorts: %d cases, %d sales, %d with a loss; regional sales with a valuation 10 or more "
          "years old: %d" % (full.sum(), (full & ~C["cured"]).sum(), (full & (C["loss"] > 0)).sum(),
                           (full & ~C["cured"] & (C["reg"] == 1) & (C["age"] >= 10)).sum()))
    ng = by_book(v["S1"], project(v["S1"], P0, R=200, no_gain=True), PI)
    m = v["ecl"](ng, v["G"][2], v["G"][3])
    print("PINNED  the 2027 scenario holds repayment instructions as they stand at the balance date; were every one reset to "
          "the instalment due (no further months gained): P&I default rate " + f(ng) + "; voo %.3f of the allowance "
          "carried (%s), every other book's call the same: %s" % (m["voo"] / BOOKED["voo"], cls(m)["voo"],
                                                              all(cls(m)[b] == cls(v["golden"])[b] for b in BOOKS if b != "voo")))
    # further rebuilds the records refuse, each with the figure and the call it would file
    G, ecl = v["G"], v["ecl"]
    st = act & W.PRE_S[ts]
    dd = np.minimum(W.PRE_D[ts], DMAX)
    rsw = W.RSW[ts]
    grp = [("1", dd == 1), ("2", dd == 2), ("3", dd == 3), ("4 to 6", (dd >= 4) & (dd <= 6)), ("7 or more", dd >= 7)]
    Pc = dict(P0)
    Pc["r"] = np.r_[0.0, np.full(DMAX, rsw[st].sum() / st.sum())]
    one = by_book(v["S1"], project(v["S1"], Pc, R=v["R1"]), PI)
    m = ecl(one, G[2], G[3])
    print("REFUSED one resume rate whatever the months stopped (%.3f): resumed in the month, by months stopped %s; P&I "
          "default rate %s; voo %.3f of the allowance carried (%s)" % (
              Pc["r"][1], "; ".join("%s: %d of %d (%.3f)" % (nm, rsw[st & g].sum(), (st & g).sum(), rsw[st & g].sum() / max((st & g).sum(), 1)) for nm, g in grp),
              f(one), m["voo"] / BOOKED["voo"], cls(m)["voo"]))
    Fa = dict(F0)
    Fa["lnh"] = np.full(3, F0["y"].mean())
    one = sev_by_book(S3, severity(S3, Fa))
    m = ecl(G[1], G[2], one)
    print("REFUSED one sale ratio for every property class (%.3f): sale price over indexed valuation by class %s, two standard "
          "errors %s; severity %s; est %.3f of the allowance carried (%s), rur %.3f (%s)" % (
              math.exp(F0["y"].mean()), np.round(np.exp(F0["lnh"]), 3), np.round(2 * F0["se"]["lnh"], 3), f(one),
              m["est"] / BOOKED["est"], cls(m)["est"], m["rur"] / BOOKED["rur"], cls(m)["rur"]))
    X = np.column_stack([np.ones(len(x)), gap])
    be = np.linalg.lstsq(X, x * x, rcond=None)[0]
    Fb = dict(F0)
    Fb["strayvar"] = lambda c, g: max(be[0] / 2.0, 1e-6) + be[1] * g
    one = sev_by_book(S3, severity(S3, Fb))
    m = ecl(G[1], G[2], one)
    print("REFUSED one stray per year for every property class (%.4f): squared stray per year by class %s, two standard "
          "errors %s; severity %s; est %.3f of the allowance carried (%s)" % (
              be[1], np.round(F0["ssq"], 4), np.round(2 * F0["se"]["ssq"], 4), f(one), m["est"] / BOOKED["est"], cls(m)["est"]))
    # the spread read from the sales: what its cells hold at Eastlake's valuation ages, and the table cut short
    sold = ~C["cured"] & (C["tres"] <= T)
    gsale = (C["tres"] - C["tval"]) / 12.0
    rg = sold & (C["reg"] == 1)
    est_i = S3["book"] == BOOKS.index("est")
    mts = float((np.arange(len(F0["pmf"])) * F0["pmf"]).sum()) / 12.0
    est_age, est_bal = S3["age"][est_i] + mts, S3["bal"][est_i]
    m = ecl(G[1], G[2], v["sales_dropped"])
    print("SALES   regional mortgagee sales by years since valuation: under 7: %d; 7 to 10: %d; 10 to 13: %d; 13 and over: %d; "
          "Eastlake's balance with a valuation 10 years old or more at the expected sale %.3f, 13 or more %.3f; regional "
          "repeat valuations 10 years apart or more: %d" % (
              int((rg & (gsale < 7)).sum()), int((rg & (gsale >= 7) & (gsale < 10)).sum()),
              int((rg & (gsale >= 10) & (gsale < 13)).sum()), int((rg & (gsale >= 13)).sum()),
              float(est_bal[est_age >= 10].sum() / est_bal.sum()), float(est_bal[est_age >= 13].sum() / est_bal.sum()),
              int(((W.L["pcl"][W.pairs[:, 0].astype(int)] == 2) & ((W.pairs[:, 3] - W.pairs[:, 1]) >= 120)).sum())))
    print("REFUSED the sales table with cells under 50 sales dropped, every older valuation read at the oldest cell kept "
          "(one spread beyond a cut-off, against the repeat valuations' stray still growing at 11 years and over): "
          "severity %s; est %.3f of the allowance carried (%s)" % (f(v["sales_dropped"]), m["est"] / BOOKED["est"], cls(m)["est"]))
    # step 3 off the policy's filed basis: the loss record's tables, then the realised-loss regressions, each with
    # the six figures over the allowance carried (steps 1 and 2 as filed) and the call it would file
    gc = cls(v["golden"])
    ratio = lambda m: f({b: m[b] / BOOKED[b] for b in BOOKS}, "%5.3f")
    calls = lambda m: " ".join(cls(m)[b][0] for b in BOOKS) + ("" if cls(m) == gc else "  CALL MOVES")
    for nm, lab in (("hurried", "the loss record by region and loan-to-value band"), ("direct", "each book's own realised loss rate"),
                    ("rigorous", "the shortfall with one sale spread per class"), ("shortcut", "the loss table with valuation-age bands")):
        m = ecl(G[1], G[2], v["R"][3][nm])
        print("OFFBASIS %-48s severity %s; of carried %s; %s" % (lab, f(v["R"][3][nm]), ratio(m), calls(m)))
    for nm, m in v["off_basis"].items():
        print("OFFBASIS steps 1 and 2 lost the %s way and step 3 off the basis too: of carried %s; %s" % (nm, ratio(m), calls(m)))
    for lab, sv, aged in v["ts3"]:
        m = ecl(G[1], G[2], sv)
        print("TWOSTAGE %-48s severity %s; of carried %s; %s" % (lab, f(sv), ratio(m), calls(m)))
    aged = [sv for lab, sv, a in v["ts3"] if a]
    wide = {b: [ecl(x1, x2, sv)[b] / BOOKED[b] for x1 in v["fam1"] for x2 in v["fam2"] for sv in aged] for b in BOOKS}
    moved = {b: sum(cls(ecl(G[1], G[2], sv))[b] != gc[b] for sv in aged) for b in BOOKS}
    moved_w = {b: sum(any(cls(ecl(x1, x2, sv))[b] != gc[b] for x1 in v["fam1"] for x2 in v["fam2"]) for sv in aged) for b in BOOKS}
    print("TWOSTAGE the %d specifications that carry valuation age: severity %s; of carried with steps 1 and 2 as filed %s; "
          "with every admitted form of steps 1 and 2 %s" % (
              len(aged), "; ".join("%s %.3f to %.3f" % (b, min(sv[b] for sv in aged), max(sv[b] for sv in aged)) for b in BOOKS),
              "; ".join("%s %.3f to %.3f" % (b, min(ecl(G[1], G[2], sv)[b] for sv in aged) / BOOKED[b],
                                             max(ecl(G[1], G[2], sv)[b] for sv in aged) / BOOKED[b]) for b in BOOKS),
              "; ".join("%s %.3f to %.3f" % (b, min(wide[b]), max(wide[b])) for b in BOOKS)))
    print("TWOSTAGE specifications of the %d filing another call than the golden's, steps 1 and 2 as filed: %s; under some "
          "admitted form of steps 1 and 2: %s; the widest book's highest over lowest: %s (a hold spans 1.5)" % (
              len(aged), ", ".join("%s %d" % (b, moved[b]) for b in BOOKS), ", ".join("%s %d" % (b, moved_w[b]) for b in BOOKS),
              ", ".join("%s %.2f" % (b, max(wide[b]) / min(wide[b])) for b in ("voo", "inv", "est"))))
    # what the settled sales can and cannot rule on between the two: realised loss against each model's own expectation
    sc, tl, tg = structural_cases(W, F0), two_stage(W, S3, cases=True), two_stage(W, S3, sev="log", cases=True)
    fs = sold & full
    for lab, mm in (("regional sales, valuation 10 years old or more at default", (C["reg"] == 1) & (C["age"] >= 10)),
                    ("of them, indexed loan-to-value under 0.65", (C["reg"] == 1) & (C["age"] >= 10) & (C["lvr"] < 0.65)),
                    ("regional sales, valuation 10 to 13 years old", (C["reg"] == 1) & (C["age"] >= 10) & (C["age"] < 13)),
                    ("regional sales, valuation 13 years old or more", (C["reg"] == 1) & (C["age"] >= 13)),
                    ("metropolitan sales, indexed loan-to-value under 0.5", (C["reg"] == 0) & (C["lvr"] < 0.5)),
                    ("every sale of the resolved cohorts", np.ones(len(fs), bool))):
        mm = mm & fs
        bal, a = C["bal"][mm].sum(), C["loss"][mm].sum()
        se = math.sqrt(((C["loss"][mm] - a / bal * C["bal"][mm]) ** 2).sum()) / bal
        print("SALESFIT %-58s %4d sales, %3d with a loss; realised %.2f per cent of balance (standard error %.2f); the "
              "filed basis expects %.2f, the two-stage model %.2f with a linear size and %.2f in logs" % (
                  lab, mm.sum(), (C["loss"][mm] > 0).sum(), 100 * a / bal, 100 * se, 100 * sc[mm].sum() / bal,
                  100 * tl[mm].sum() / bal, 100 * tg[mm].sum() / bal))
    q10 = float(np.quantile(C["lvr"][fs], 0.10))
    voo_i = S3["book"] == BOOKS.index("voo")
    print("SUPPORT Eastlake's balance on a valuation 10 years old or more with an indexed loan-to-value under 0.65: %.3f "
          "(%d regional sales there, %d with a loss); Variable owner-occupier's balance under the sales' tenth "
          "percentile of loan-to-value (%.3f): %.3f" % (
              float(S3["bal"][est_i & (S3["age"] >= 10) & (S3["lvr"] < 0.65)].sum() / S3["bal"][est_i].sum()),
              int((fs & (C["reg"] == 1) & (C["age"] >= 10) & (C["lvr"] < 0.65)).sum()),
              int((fs & (C["reg"] == 1) & (C["age"] >= 10) & (C["lvr"] < 0.65) & (C["loss"] > 0)).sum()),
              q10, float(S3["bal"][voo_i & (S3["lvr"] < q10)].sum() / S3["bal"][voo_i].sum())))
    # Investor's room above the 80 per cent line, against the lowest forms on file and the refused one-effect hazard
    lo1 = {b: min(x[b] for x in v["fam1"]) for b in BOOKS}
    lo3 = {b: min(x[b] for x in v["fam3"]) for b in BOOKS}
    lo2 = min(x["inv"] for x in v["fam2"])
    hzA = v["hzd"]["forms"]["A"]
    bpi, bio = v["bal_pi"]["inv"], v["bal_io"]["inv"]
    need = lambda p1, sv: ((1 - TOL) * BOOKED["inv"] * 1e10 / sv - bpi * p1) / bio
    print("INVROOM Investor's lowest crossing %.3f of carried; the refused one-effect default hazard (%.3f) with every "
          "other figure as filed %.3f, with the lowest admitted forms of steps 1 and 3 %.3f; the interest-only rate at "
          "which Investor meets the 80 per cent line: %.3f with the other figures as filed, %.3f with the lowest admitted "
          "forms of steps 1 and 3 (the lowest admitted form of step 2 reads %.3f, %.1f and %.1f per cent above them)" % (
              min(m["inv"] for m in v["famM"]) / BOOKED["inv"], hzA["inv"], ecl(G[1], hzA, G[3])["inv"] / BOOKED["inv"],
              ecl(lo1, hzA, lo3)["inv"] / BOOKED["inv"], need(G[1]["inv"], G[3]["inv"]), need(lo1["inv"], lo3["inv"]), lo2,
              100 * (lo2 / need(G[1]["inv"], G[3]["inv"]) - 1), 100 * (lo2 / need(lo1["inv"], lo3["inv"]) - 1)))
    print("TABLE   the conversion effect as a table (step-up band, months from, months to, stops, stops at the quiet rate): "
          + "; ".join("%d %d-%d %d/%.1f" % c for c in v["cells2"]))
    # step 2's forms: the table's cells at the 2027 step-up under each banding, and each form's own first-year check
    print("STEPUP  the 2027 conversions meet a step-up of %.3f; conversions on the tape by step-up: under 0.25 %d, 0.25 to "
          "0.45 %d, 0.45 and over %d (of them within 0.01 of the 2027 step-up: %d)" % (
              DOSE[T - T0], *conv_counts(W)))
    for (edges, ms), cx in v["tab_cells"].items():
        print("TABLE   edges %s, cells pooled under %d stops; the 2027 step-up's band (months from-to stops/at the quiet "
              "rate): %s" % (", ".join("%.2f" % e for e in edges), ms, "; ".join("%d-%d %d/%.1f" % c[1:] for c in cx)))
    refused = {}
    for nm, P in (("as filed (rate ratio linear in the step-up)", v["P0"]), ("log-linear in the step-up", v["Plog"]),
                  ("one effect whatever the step-up", v["Pone"])):
        rows, worst = conv_check(W, P)
        refused[nm] = worst > 3.0
        print("CHECK2  %-45s first-year stops by step-up, observed/expected: %s; largest miss %.1f standard errors (%s)" % (
            nm, "; ".join("%s %d/%.1f" % r for r in rows), worst, "refused" if worst > 3.0 else "admitted"))
    lg = {b: (v["bal_pi"][b] * v["G"][1][b] + v["bal_io"][b] * v["loglin"].get(b, 0.0)) * v["G"][3][b] / 1e10 for b in BOOKS}
    print("REFUSED the rate ratio log-linear in the step-up (b %.2f, decay %.1f months): interest-only default rate %s; "
          "Investor %.3f of the allowance carried (%s); every call the same: %s" % (
              v["Plog"]["A"], v["Plog"]["tau"], f(v["loglin"]), lg["inv"] / BOOKED["inv"], cls(lg)["inv"],
              cls(lg) == cls(v["golden"])))
    pio = v["Pio"]["io"]
    print("FITTED  on interest-only loan-months alone: stop hazard by book %s (all loans %s); converted-loan level %.3f; "
          "conversion effect A %.1f, tau %.1f; resume 1..4 %s" % (
              np.round(pio["qb"][1:5], 5), np.round(P0["qb"][1:5], 5), pio["lev"], v["Pio"]["A"], v["Pio"]["tau"],
              np.round(pio["r"][1:5], 3)))
    print("FITTED  habit and advance together: standing over-payers x%.2f, one instalment or more held x%.2f" % (
        v["Padv"]["pv"][1], v["Padv"]["pa"][1]))
    margin_rows(v)
    forcing_rows(W, v)


def conv_counts(W):
    L = W.L
    m = (L["typ"] == 2) & (L["ioend"] >= 1) & (L["ioend"] <= T)
    seen = np.zeros(len(L["typ"]), bool)
    for t in range(1, T + 1):
        lf = W.LIFE[t]
        lf = lf[lf >= 0]
        seen[lf[L["ioend"][lf] == t]] = True
    d = L["dose"][m & seen]
    return int((d < 0.25).sum()), int(((d >= 0.25) & (d < 0.45)).sum()), int((d >= 0.45).sum()), int((np.abs(d - DOSE[T - T0]) < 0.01).sum())


def conv_check(W, P):
    """stops in the first twelve months after conversion by step-up, against what a fitted form expects there"""
    ts = np.arange(1, T + 1)
    lf = W.LIFE[ts]
    act = lf >= 0
    a = attrs(W, np.where(act, lf, 0))
    k = ts[:, None] - a["ioend"]
    base = P["qb"][a["book"]] * P["gg"][a["grade"]]
    cv = act & ~W.PRE_S[ts] & (W.PRE_B[ts] >= 0) & (a["typ"] == 2) & (k >= 0) & (k < 12)
    ds = a["dose"] if P.get("dose_term", True) else np.ones_like(a["dose"])
    g = P["gk"][np.clip(k, 0, GK_LEN - 1)]
    mult = np.exp(ds * g) if P.get("conv_log") else 1.0 + ds * g
    rows, worst = [], 0.0
    for lo, hi, nm in ((0.0, 0.25, "under 0.25"), (0.25, 0.45, "0.25 to 0.45"), (0.45, 9.0, "0.45 and over")):
        m = cv & (a["dose"] >= lo) & (a["dose"] < hi)
        o, e = int(W.NSW[ts][m].sum()), float((base * mult)[m].sum())
        rows.append((nm, o, e))
        worst = max(worst, abs(o - e) / math.sqrt(max(e, 1e-9)))
    return rows, worst


def margin_rows(v):
    """each call's room against twice the spread of each step's admitted forms (the other steps as filed), and each
    graded figure's band (the family's range and half a per cent of the figure, never under 3 per cent) against the
    hurried figure"""
    G, ecl, fams = v["G"], v["ecl"], v["fams"]
    ok = []
    for b in BOOKS:
        g = v["golden"][b] / BOOKED[b]
        lo, hi = 1 - TOL, 1 + TOL
        up_room = (hi - g) if g <= hi else float("inf")
        dn_room = (g - lo) if g >= lo else float("inf")
        if g > hi:
            dn_room = g - hi
        if g < lo:
            up_room = lo - g
        parts = []
        for k in (1, 2, 3):
            rr = []
            for x in fams[k]:
                use = {1: G[1], 2: G[2], 3: G[3]}
                use[k] = x
                rr.append(ecl(use[1], use[2], use[3])[b] / BOOKED[b])
            up, dn = max(rr) - g, g - min(rr)
            good = (up_room >= 2 * up - 1e-12) and (dn_room >= 2 * dn - 1e-12)
            ok.append(good)
            parts.append("step %d -%.3f/+%.3f%s" % (k, dn, up, "" if good else " SHORT"))
        allr = [m[b] / BOOKED[b] for m in v["famM"]]
        print("MARGIN  %s golden %.3f of carried; room down %.3f, up %.3f; spread of each step's forms %s; every crossing "
              "%.3f to %.3f" % (b, g, dn_room, up_room, "; ".join(parts), min(allr), max(allr)))
    print("MARGIN  every call's room is twice the spread of each step's admitted forms or more: %s" % all(ok))
    out_n = tot = 0
    for fg in v["figures"]:
        gv, fam = fg["golden"], fg["family"]
        lo = min(min(fam) - 0.005 * gv, gv * 0.97)
        hi = max(max(fam) + 0.005 * gv, gv * 1.03)
        h = fg["lattice"].get("S%s" % fg["step"][-1], v["R"][int(fg["step"][-1])]["hurried"][fg["id"].split("_")[-1]])
        outside = (lo - h) / gv * 100 if h < lo else ((h - hi) / gv * 100 if h > hi else -min(h - lo, hi - h) / gv * 100)
        tot += 1
        out_n += outside >= 1.0
        print("BAND    %-10s golden %.3f band %.3f to %.3f (%.1f%% / +%.1f%%); hurried %.3f, %s by %.1f per cent of the figure" % (
            fg["id"], gv, lo, hi, (lo / gv - 1) * 100, (hi / gv - 1) * 100, h, "outside" if outside > 0 else "INSIDE", abs(outside)))
    print("BAND    hurried figures outside their band by 1 per cent or more: %d of %d" % (out_n, tot))


def forcing_rows(W, v):
    """each fitted input moved two standard errors either way (and, for the largest, the blunt 20 per cent), every
    other figure as filed: the six books' expected credit loss over the allowance carried, and the call"""
    P0, F0, G = v["P0"], v["F0"], v["G"]
    S1, S2, S3 = v["S1"], v["S2"], v["S3"]
    ecl = v["ecl"]
    gcall = {b: sum(1 for x in v["lines"][b] if x <= v["golden"][b]) for b in BOOKS}
    out = []

    def show(label, step, fig):
        use = {1: G[1], 2: G[2], 3: G[3]}
        use[step] = fig
        m = ecl(use[1], use[2], use[3])
        call = {b: sum(1 for x in v["lines"][b] if x <= m[b]) for b in BOOKS}
        same = call == gcall
        out.append(same or "20 per cent" in label)
        print("FORCING %-58s voo %.3f inv %.3f est %.3f  %s" % (label, m["voo"] / BOOKED["voo"], m["inv"] / BOOKED["inv"],
                                                           m["est"] / BOOKED["est"], "call holds" if same else "CALL MOVES"))

    def p1(label, **chg):
        P = dict(P0)
        P.update(chg)
        show(label, 1, by_book(S1, project(S1, P, R=60), PI))

    def p2(label, **chg):
        P = dict(P0)
        P.update(chg)
        show(label, 2, by_book(S2, project(S2, P, R=120), IO))

    def p3(label, **chg):
        F = dict(F0)
        s0, sq = chg.pop("sig0sq", F0["sig0sq"]), chg.pop("ssq", F0["ssq"])
        F.update(chg)
        F["strayvar"] = lambda c, g: s0 + sq[c] * g
        show(label, 3, sev_by_book(S3, severity(S3, F)))
    c = P0["cnt"]
    rel = 2.0 / np.sqrt(c["qb"])
    rse = np.zeros(DMAX + 1)
    for g, n in c["r"]:
        rse[list(g)] = 2.0 * math.sqrt(max(P0["r"][g[0]] * (1 - P0["r"][g[0]]), 1e-9) / max(n, 1))
    print("SPREAD  two standard errors: stop hazards %s per cent by book; behind multiplier %.1f; over-payer multiplier %.1f; "
          "resume rates by months stopped 1, 2, 3, 4 to 6, 7 on: %s; conversion effect %.1f per cent, decay %.1f to %.1f months; "
          "stray per year %s per cent, valuer's error %.1f, sale ratio %s, sale noise %.1f, cure share %.1f points" % (
              np.round(100 * rel, 1), 200 / math.sqrt(c["am"]), 200 / math.sqrt(c["pv"]),
              np.round([rse[1], rse[2], rse[3], rse[4], rse[7]], 3), 200 * P0["conv_se"]["A_se"] / P0["A"],
              P0["conv_se"]["tau_lo"][0], P0["conv_se"]["tau_hi"][0], np.round(200 * F0["se"]["ssq"] / F0["ssq"], 1),
              200 * F0["se"]["sig0sq"] / F0["sig0sq"], np.round(2 * F0["se"]["lnh"], 3), 200 * F0["se"]["sigs"] / F0["sigs"][0],
              200 * F0["se"]["cure"]))
    for sg, nm in ((1, "up"), (-1, "down")):
        p1("step 1: stop hazards two standard errors %s" % nm, qb=P0["qb"] * (1 + sg * rel))
        p1("step 1: arrears multiplier two standard errors %s" % nm, am=P0["am"] * (1 + sg * 2 / math.sqrt(c["am"])))
        p1("step 1: over-payer multiplier two standard errors %s" % nm,
           pv=np.array([1.0, P0["pv"][1] * (1 + sg * 2 / math.sqrt(c["pv"]))]))
        p1("step 1: every resume rate two standard errors %s" % nm, r=np.clip(P0["r"] + sg * rse, 0.0, 1.0))
        p2("step 2: conversion effect two standard errors %s" % nm,
           gk=P0["gk"] * (1 + sg * 2 * P0["conv_se"]["A_se"] / P0["A"]))
        t2, A2 = P0["conv_se"]["tau_hi" if sg > 0 else "tau_lo"]
        p2("step 2: decay at the %s end of its range (%.1f months)" % ("long" if sg > 0 else "short", t2),
           gk=A2 * np.exp(-np.arange(GK_LEN) / t2))
        p3("step 3: stray per year two standard errors %s" % nm, ssq=F0["ssq"] + sg * 2 * F0["se"]["ssq"])
        p3("step 3: valuer's error two standard errors %s" % nm, sig0sq=F0["sig0sq"] + sg * 2 * F0["se"]["sig0sq"])
        p3("step 3: sale ratio two standard errors %s" % nm, lnh=F0["lnh"] + sg * 2 * F0["se"]["lnh"])
        p3("step 3: sale noise two standard errors %s" % nm, sigs=F0["sigs"] + sg * 2 * F0["se"]["sigs"])
        p3("step 3: cure share two standard errors %s" % nm, cure=F0["cure"] + sg * 2 * F0["se"]["cure"])
        p1("step 1: stop hazards 20 per cent %s" % nm, qb=P0["qb"] * (1 + sg * 0.2))
        p1("step 1: every resume rate 20 per cent %s" % nm, r=np.clip(P0["r"] * (1 + sg * 0.2), 0.0, 1.0))
        p2("step 2: conversion effect 20 per cent %s" % nm, gk=P0["gk"] * (1 + sg * 0.2))
        p3("step 3: stray per year 20 per cent %s" % nm, ssq=F0["ssq"] * (1 + sg * 0.2))
    print("FORCING the call holds under every two-standard-error move: %s" % all(out))


if __name__ == "__main__":
    sys.exit(main())
