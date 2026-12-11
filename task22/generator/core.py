#!/usr/bin/env python3
"""task22 architecture 6 core.py: level 5, three all-hard independent steps (25 / 25 / 25 + 15 REC + 10 IF).

World: Sjeverojadranska Distribucija d.o.o. (SJD), a fictional electricity distribution operator in Croatia (EUR)
with six supply districts: Karlovac, Pula, Rijeka, Sisak, Varazdin, Zadar. Technical loss energy for 2027 is already
contracted under the regulator's formula. The decision is the 2027 commercial-loss cover: how many whole 0.5 MW
annual baseload lots (4.38 GWh each in 2027) each district buys forward, never above its central estimate of 2027
commercial loss, which is the sum of three lines kept by three desks on three sets of records:

  R1 (S1, axis when): no-contract consumption, the energy drawn at supplies between an account closing and the next
     contract. The vacant-supply disconnection round that ended a large share of these spells is withdrawn from
     1 January 2027, so sign-up time is a competing-exit estimate (round-ended and open spells censored) and 2027 is
     a stock and flow replay in transition, not the old level and not the new steady state.
  R2 (S2, axis who): bypass energy on the December 2026 revenue-assurance watch list at the Order's assessed annual
     quantity. Past inspections ran top score first, so the ledger's hit rates are those of the picked supplies, the
     supplies already visited are a worked-over pool, and the 2027 plan removes the likeliest supplies first.
  R3 (S3, axis what): excess burn of unmetered street lanterns whose photocell has failed on (day-burners). A lamp
     that burns round the clock ages 2.1 times faster and goes dark sooner, dark lamps are repaired on report, and
     day-burning is seen only when a crew attends: fault visits over-represent it, scheduled rounds under-represent
     it, and the onset is never recorded. A joint likelihood of onset and lamp life, then a 2027 replay per lantern
     through the rota and the LED conversion plan.

No file observes a 2027 quantity or any of the three unrecorded parts (the sign-up time of a disconnected supply,
the state of an uninspected supply, the onset of day-burning). core.py is arithmetic on this world only.
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 22601
DIST = ["Karlovac", "Pula", "Rijeka", "Sisak", "Varazdin", "Zadar"]
LOT = 4.38                       # GWh: 0.5 MW of baseload over the 8,760 hours of 2027
BASE = np.datetime64("2023-01-01")
LO, HI = -3400, 1461 + 366       # day index range of the calendar arrays
T0 = 1461                        # 2027-01-01
DATES = BASE + np.arange(LO, HI)
MONTH = (DATES.astype("datetime64[M]").astype(int) % 12)          # 0..11 by day (offset LO)
YEAR = DATES.astype("datetime64[Y]").astype(int) + 1970


def mon(day):
    return MONTH[np.asarray(day) - LO]


def rng_for(*key):
    return np.random.default_rng([SEED] + [int(k) for k in key])


# ------------------------------------------------------------------------------------------------------------------
# Line A: no-contract consumption
# ------------------------------------------------------------------------------------------------------------------
A_CLS = ["flat", "house", "small business"]
A_PFAST = [0.56, 0.48, 0.42]           # share of closed accounts with a prompt successor contract
A_FASTMEAN = 11.0                      # days
A_WSHAPE = 0.78                        # the slow sign-ups: Weibull shape and scale (days) by class
A_WSCALE = [430.0, 560.0, 380.0]
A_USE = [5.6, 8.4, 21.0]               # kWh per day at a no-contract supply, by class
A_SEAS = np.array([1.45, 1.35, 1.15, 0.95, 0.80, 0.75, 0.80, 0.80, 0.85, 1.00, 1.20, 1.40])
A_SEAS = A_SEAS / A_SEAS.mean()
A_MOVE = np.array([0.7, 0.7, 0.9, 1.0, 1.1, 1.2, 1.3, 1.3, 1.4, 1.1, 0.8, 0.7])
A_STARTS = {"Karlovac": [4160, 3120, 640], "Pula": [7655, 3920, 1400], "Rijeka": [12410, 4520, 2000],
            "Sisak": [3880, 2970, 580], "Varazdin": [6420, 5960, 1145], "Zadar": [7205, 4520, 1383]}
A_Q = {"Karlovac": 0.30, "Pula": 0.20, "Rijeka": 0.42, "Sisak": 0.24, "Varazdin": 0.36, "Zadar": 0.16}
A_GRACE = 45
A_SIGMA = 0.6
A_TMAX = T0 + 366
ROUNDS = np.array([(np.datetime64("%04d-%02d-01" % (y, m)) - BASE).astype(int)
                   for y in range(2023, 2027) for m in range(1, 13)])
CUMSEAS = np.concatenate([[0.0], np.cumsum(A_SEAS[MONTH[-LO:]])])      # index by day >= 0
CUMMON = np.zeros((12, HI + 1))
for _m in range(12):
    CUMMON[_m, 1:] = np.cumsum(MONTH[-LO:] == _m)
M27 = MONTH[T0 - LO:T0 - LO + 365]


def a_true_surv(c):
    t = np.arange(A_TMAX + 1, dtype=float)
    return A_PFAST[c] * np.exp(-t / A_FASTMEAN) + (1 - A_PFAST[c]) * np.exp(-(t / A_WSCALE[c]) ** A_WSHAPE)


def a_world():
    rows = []
    dayw = A_MOVE[MONTH[-LO:-LO + T0]]
    dayw = dayw / dayw.sum()
    for di, d in enumerate(DIST):
        for c in range(3):
            g = rng_for(1, di, c)
            n = g.poisson(A_STARTS[d][c] * 4)
            start = g.choice(T0, size=n, p=dayw)
            fast = g.random(n) < A_PFAST[c]
            t1 = np.where(fast, g.exponential(A_FASTMEAN, n), A_WSCALE[c] * (-np.log(g.random(n))) ** (1 / A_WSHAPE))
            t1 = np.maximum(1, np.ceil(t1)).astype(int)
            first = np.searchsorted(ROUNDS, start + A_GRACE, "left")
            ridx = first + g.geometric(A_Q[d], n) - 1
            t3 = np.where(ridx < len(ROUNDS), ROUNDS[np.minimum(ridx, len(ROUNDS) - 1)] - start, 10 ** 6)
            dur = np.minimum(t1, t3)
            end = start + dur
            opened = end >= T0
            kind = np.where(opened, 0, np.where(t1 <= t3, 1, 2))            # 0 open, 1 sign-up, 2 round
            tau = np.where(opened, T0 - start - 1, dur)
            mult = g.lognormal(-A_SIGMA ** 2 / 2, A_SIGMA, n)
            e = np.minimum(end, T0)
            kwh = mult * A_USE[c] * (CUMSEAS[e] - CUMSEAS[start])
            rows.append(np.column_stack([np.full(n, di), np.full(n, c), start, tau, kind, e, kwh]))
    r = np.vstack(rows)
    return {"d": r[:, 0].astype(int), "c": r[:, 1].astype(int), "start": r[:, 2].astype(int),
            "tau": r[:, 3].astype(int), "kind": r[:, 4].astype(int), "end": r[:, 5].astype(int), "kwh": r[:, 6]}


def a_km(tau, event, tail="const", window=365, nmin=200):
    """Kaplan-Meier on integer days with the tail carried past the last well-supported day."""
    L = A_TMAX + 1
    tot = np.bincount(np.minimum(tau, L - 1), minlength=L).astype(float)
    dd = np.bincount(np.minimum(tau[event], L - 1), minlength=L).astype(float)
    atrisk = tot[::-1].cumsum()[::-1]
    haz = np.where(atrisk > 0, dd / np.maximum(atrisk, 1), 0.0)
    ok = np.where(atrisk >= nmin)[0]
    ustar = int(ok.max()) if len(ok) else 30
    S = np.cumprod(1 - haz)
    if tail == "const":
        lo = max(1, ustar - min(window, max(60, ustar // 3)))       # the hazard of the last supported stretch
        hbar = dd[lo:ustar + 1].sum() / max(atrisk[lo:ustar + 1].sum(), 1.0)
        S[ustar + 1:] = S[ustar] * (1 - hbar) ** np.arange(1, L - ustar)
    else:                                   # a Weibull tail through the upper part of the curve
        u = np.arange(max(90, ustar // 3), ustar + 1)
        y = np.log(-np.log(np.clip(S[u], 1e-12, 1 - 1e-12)))
        b, a = np.polyfit(np.log(u), y, 1)
        uu = np.arange(ustar + 1, L)
        S[ustar + 1:] = S[ustar] * np.exp(-(np.exp(a) * uu ** b - np.exp(a) * ustar ** b))
    return S


def a_mix(tau, event):
    """Sign-up time as a prompt exponential part and a slow Weibull part, by maximum likelihood on censored days."""
    L = A_TMAX + 1
    ne = np.bincount(tau[event], minlength=L).astype(float)
    nc = np.bincount(tau[~event], minlength=L).astype(float)
    t = np.arange(L, dtype=float)

    def surv(th):
        p, m, k, sc = expit(th[0]), math.exp(th[1]), math.exp(th[2]), math.exp(th[3])
        return p * np.exp(-t / m) + (1 - p) * np.exp(-(t / sc) ** k)

    def nll(th):
        S = surv(th)
        f = np.maximum(S[:-1] - S[1:], 1e-300)
        return -((ne[1:] * np.log(f)).sum() + (nc * np.log(np.maximum(S, 1e-300))).sum()) / (ne.sum() + nc.sum())
    r = minimize(nll, [0.0, math.log(10.0), math.log(0.8), math.log(400.0)], method="L-BFGS-B")
    return surv(r.x)


def a_rates(A, by="month"):
    """Daily use by class and calendar month (or season), least squares of spell kWh on the days in each."""
    out = np.zeros((3, 12))
    done = A["kind"] > 0
    grp = np.arange(12) if by == "month" else (np.zeros(12, int) if by == "flat" else np.array([0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 0]))
    for c in range(3):
        m = done & (A["c"] == c)
        X12 = (CUMMON[:, A["end"][m]] - CUMMON[:, A["start"][m]]).T
        X = np.column_stack([X12[:, grp == g].sum(1) for g in np.unique(grp)])
        days = X.sum(1)
        w = 1.0 / np.sqrt(np.maximum(days, 1.0))
        beta = np.linalg.lstsq(X * w[:, None], A["kwh"][m] * w, rcond=None)[0]
        out[c] = beta[grp] if by != "month" else beta
    return out


def a_replay(A, S_of, rates, stock="cond", flow=True):
    """2027 GWh by district: the open spells of 1 January carried on conditional survival, and the 2027 closures
    (the 2026 closures by day, class and district, the filed basis) run from their own day to year end."""
    out = np.zeros(len(DIST))
    j = np.arange(365)
    s26 = T0 - 365
    for di in range(len(DIST)):
        for c in range(3):
            S = S_of(di, c)
            m = (A["d"] == di) & (A["c"] == c)
            alive = np.zeros(365)
            if stock != "none":
                age = (T0 - A["start"][m & (A["kind"] == 0)])
                h = np.bincount(age, minlength=T0 + 1).astype(float)
                a = np.nonzero(h)[0]
                if stock == "cond":
                    alive += (h[a][:, None] * S[a[:, None] + j[None, :]] / np.maximum(S[a - 1][:, None], 1e-12)).sum(0)
                else:                                                    # carried whole, no exit
                    alive += h[a].sum()
            if flow:
                st = A["start"][m & (A["start"] >= s26)] - s26
                alive += np.convolve(np.bincount(st, minlength=365).astype(float), S[:365])[:365]
            out[di] += (alive * rates[c][M27]).sum() / 1e6
    return out


def a_all(A):
    R = {}
    sign, rnd = A["kind"] == 1, A["kind"] == 2
    true_rates = np.array(A_USE)[:, None] * A_SEAS[None, :]
    R["truth"] = a_replay(A, lambda di, c: a_true_surv(c), true_rates)

    def pooled(tail="const", window=365, nmin=200, strata="class", sel=None, event=None):
        ev = sign if event is None else event
        keep = np.ones(len(sign), bool) if sel is None else sel
        cache = {}

        def f(di, c):
            if strata == "class":
                k = (c,)
                m = keep & (A["c"] == c)
            elif strata == "group":               # districts pooled in two groups by how hard the round ran
                gq = A_Q[DIST[di]] >= 0.28
                k = (c, gq)
                m = keep & (A["c"] == c) & np.isin(A["d"], [i for i, d in enumerate(DIST) if (A_Q[d] >= 0.28) == gq])
            else:
                k = (c, di)
                m = keep & (A["c"] == c) & (A["d"] == di)
            if k not in cache:
                cache[k] = a_mix(A["tau"][m], ev[m]) if tail == "mix" else a_km(A["tau"][m], ev[m], tail, window, nmin)
            return cache[k]
        return f

    rm, rs, rf = a_rates(A, "month"), a_rates(A, "season"), a_rates(A, "flat")
    R["golden"] = a_replay(A, pooled(), rm)
    fam = []
    for tail, window, nmin, strata, rate in [
            ("const", 180, 200, "class", rm), ("const", 730, 200, "class", rm), ("weib", 365, 200, "class", rm),
            ("const", 365, 500, "class", rm), ("const", 365, 200, "group", rm), ("weib", 365, 200, "group", rm),
            ("const", 365, 200, "class", rs), ("weib", 365, 500, "class", rs), ("mix", 365, 200, "class", rm),
            ("const", 365, 100, "district", rm), ("weib", 365, 100, "district", rm), ("const", 365, 200, "class", rf)]:
        fam.append(a_replay(A, pooled(tail, window, nmin, strata), rate))
    R["family"] = fam
    e26 = (A["kind"] > 0) & (A["end"] >= T0 - 365)
    R["hurried"] = np.array([A["kwh"][e26 & (A["d"] == di)].sum() / 1e6 for di in range(len(DIST))])
    R["rigorous"] = a_replay(A, pooled(strata="district", nmin=100, event=sign | rnd), rm)
    R["cutoff"] = a_replay(A, pooled(sel=~rnd), rm)                       # the round's rows deleted
    S_g = pooled()
    n26 = np.array([[((A["d"] == di) & (A["c"] == c) & (A["start"] >= T0 - 365)).sum() for c in range(3)]
                    for di in range(len(DIST))])
    mean_days = np.array([S_g(0, c)[:T0 + 365].sum() for c in range(3)])
    R["onefact"] = (n26 * mean_days[None, :] * rm.mean(1)[None, :]).sum(1) / 1e6        # the stationary level
    R["over"] = a_replay(A, pooled(), rm, stock="whole")
    R["newonly"] = a_replay(A, pooled(), rm, stock="none")
    done_days = np.array([A["tau"][sign & (A["c"] == c)].mean() for c in range(3)])
    R["completed"] = (n26 * done_days[None, :] * rm.mean(1)[None, :]).sum(1) / 1e6
    # falsification statistic on the records: sign-ups during 2026 among the spells open on 1 January 2026
    s26 = T0 - 365
    open26 = (A["start"] < s26) & (A["start"] + np.where(A["kind"] == 0, 10 ** 6, A["tau"]) >= s26)
    obs = float((open26 & sign).sum())
    pre = A["start"] < s26

    def pred(Sf):
        tot = 0.0
        CR = np.searchsorted(ROUNDS, np.arange(-1, HI), "right")          # rounds on or before day x, at index x + 1
        jj = np.arange(365)
        for di in range(len(DIST)):
            q = A_Q[DIST[di]]
            for c in range(3):
                S = Sf(di, c)
                m = open26 & (A["d"] == di) & (A["c"] == c)
                st = A["start"][m]
                age = s26 - st
                p = (S[age[:, None] + jj[None, :] - 1] - S[age[:, None] + jj[None, :]]) / np.maximum(S[age - 1][:, None], 1e-12)
                first = np.maximum(st + A_GRACE, s26)
                nr = np.maximum(CR[s26 + jj[None, :]] - CR[first[:, None]], 0)   # rounds from first to day - 1
                tot += (p * (1 - q) ** nr).sum()
        return tot
    R["fals"] = {"obs": obs, "golden": pred(pooled(sel=pre)), "cutoff": pred(pooled(sel=pre & ~rnd)),
                 "rigorous": pred(pooled(strata="district", nmin=100, sel=pre, event=sign | rnd))}
    R["share_round"] = np.array([rnd[A["d"] == di].mean() for di in range(len(DIST))])
    R["n_open"] = np.array([(A["kind"][A["d"] == di] == 0).sum() for di in range(len(DIST))])
    return R


# ------------------------------------------------------------------------------------------------------------------
# Line B: bypass energy on the watch list
# ------------------------------------------------------------------------------------------------------------------
B_N = {"Karlovac": 16300, "Pula": 21600, "Rijeka": 27700, "Sisak": 15200, "Varazdin": 18000, "Zadar": 22900}
B_CAP = {"Karlovac": 420, "Pula": 330, "Rijeka": 1150, "Sisak": 210, "Varazdin": 750, "Zadar": 260}
B_FIRST = {"Karlovac": 0, "Pula": 6, "Rijeka": 0, "Sisak": 12, "Varazdin": 0, "Zadar": 10}    # month the desk began
B_K27 = {"Karlovac": 560, "Pula": 600, "Rijeka": 1150, "Sisak": 420, "Varazdin": 750, "Zadar": 520}
B_Q = np.array([6.0, 14.0, 32.0])            # MWh a year: the Order's assessed quantity by connection class
B_QP = [0.62, 0.28, 0.10]
B_A0, B_A1, B_GC, B_GR = -4.3, 4.6, -1.5, -0.8
B_REST = 24                                   # months before a visited supply returns to the queue


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def b_world():
    led, lst = [], []
    for di, d in enumerate(DIST):
        g = rng_for(2, di)
        n = B_N[d]
        s = g.beta(2.0, 3.4, n)
        qc = g.choice(3, size=n, p=B_QP)
        hist = np.zeros(n, int)
        last = np.full(n, -999)
        b = g.random(n) < expit(B_A0 + B_A1 * s)
        order = np.argsort(-s)
        for t in range(B_FIRST[d], 36):
            el = order[(t - last[order]) >= B_REST][:B_CAP[d]]
            led.append(np.column_stack([np.full(len(el), di), el, np.full(len(el), t), s[el], hist[el], b[el]]))
            found = b[el]
            hist[el] = np.where(found, 2, 1)
            b[el] = g.random(len(el)) < expit(B_A0 + B_A1 * s[el] + np.where(found, B_GR, B_GC))
            last[el] = t
        lst.append({"s": s, "qc": qc, "hist": hist.copy(), "last": last.copy(), "b": b.copy()})
    L = np.vstack(led)
    return {"led": {"d": L[:, 0].astype(int), "t": L[:, 2].astype(int), "s": L[:, 3], "hist": L[:, 4].astype(int),
                    "y": L[:, 5]}, "list": lst}


def b_plan(lst, d):
    """The 2027 plan replayed: the share of the year each listed supply runs before its 2027 visit (1 if none)."""
    s, last = lst["s"], lst["last"].copy()
    order = np.argsort(-s)
    f = np.ones(len(s))
    for m in range(12):
        el = order[(36 + m - last[order]) >= B_REST][:B_K27[d]]
        f[el] = (m + 0.5) / 12.0
        last[el] = 36 + m
    return f


def glm_fit(X, y, link="logit", iters=40):
    """A yes/no regression by Fisher scoring, logit or probit link."""
    from scipy.special import ndtr
    beta = np.zeros(X.shape[1])
    beta[0] = -1.5 if link == "logit" else -1.0
    for _ in range(iters):
        eta = X @ beta
        if link == "logit":
            p = expit(eta)
            dmu = p * (1 - p)
        else:
            p = np.clip(ndtr(eta), 1e-10, 1 - 1e-10)
            dmu = np.exp(-0.5 * eta * eta) / math.sqrt(2 * math.pi)
        W = dmu * dmu / (p * (1 - p))
        H = X.T @ (X * W[:, None]) + 1e-8 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ ((y - p) * dmu / (p * (1 - p))))
        beta = beta + step
        if np.abs(step).max() < 1e-10:
            break
    return beta


def b_design(s, hist, d, form="lin", fe=False, use_hist=True, year=None, inter=False):
    cols = [np.ones(len(s))]
    if form == "lin":
        cols.append(s)
    elif form == "logit":
        cols.append(np.log(s / (1 - s)))
    else:
        cols += [s, s * s]
    if use_hist:
        cols += [(hist == 1).astype(float), (hist == 2).astype(float)]
    if inter:
        cols += [(hist > 0) * (s - 0.5)]
    if fe:
        cols += [(d == i).astype(float) for i in range(1, len(DIST))]
    if year is not None:
        cols += [(year == 1).astype(float), (year == 2).astype(float)]
    return np.column_stack(cols)


def b_all(B):
    led, lst = B["led"], B["list"]
    R = {}
    plans = [b_plan(lst[di], d) for di, d in enumerate(DIST)]
    qv = [B_Q[lst[di]["qc"]] for di in range(len(DIST))]

    def energy(pf, replay=True, shift=0.0):
        out = []
        for di in range(len(DIST)):
            f = np.clip(plans[di] - shift, 0, 1) if replay else 1.0
            out.append((pf(di) * qv[di] * f).sum() / 1e3)
        return np.array(out)

    R["truth"] = energy(lambda di: expit(B_A0 + B_A1 * lst[di]["s"] + np.where(lst[di]["hist"] == 1, B_GC, 0.0)
                                         + np.where(lst[di]["hist"] == 2, B_GR, 0.0)))

    def model(form="lin", fe=False, use_hist=True, window=0, link="logit", cal=False, inter=False):
        from scipy.special import ndtr
        m = led["t"] >= window
        yr = led["t"][m] // 12 if cal else None
        X = b_design(led["s"][m], led["hist"][m], led["d"][m], form, fe, use_hist, yr, inter)
        beta = glm_fit(X, led["y"][m], link)

        def pf(di):
            n = len(lst[di]["s"])
            Xp = b_design(lst[di]["s"], lst[di]["hist"], np.full(n, di), form, fe, use_hist,
                          np.full(n, 2) if cal else None, inter)
            return expit(Xp @ beta) if link == "logit" else ndtr(Xp @ beta)
        return pf

    R["golden"] = energy(model())
    R["family"] = [energy(model(**kw)) for kw in [
        {"form": "logit"}, {"form": "quad"}, {"fe": True}, {"form": "quad", "fe": True}, {"window": 12},
        {"form": "quad", "window": 12}, {"inter": True}, {"form": "quad", "inter": True}, {"link": "probit", "form": "quad"},
        {"link": "probit", "form": "quad", "inter": True}, {"form": "quad", "cal": True}]]

    def binned(di):
        """Hit rates by score tenth and visit history, the fitted curve where a cell has under 200 visits."""
        p = model()(di).copy()
        bl, bp = np.minimum((led["s"] * 10).astype(int), 9), np.minimum((lst[di]["s"] * 10).astype(int), 9)
        for h in range(3):
            for b in range(10):
                m = (led["hist"] == h) & (bl == b)
                if m.sum() >= 200:
                    p[(lst[di]["hist"] == h) & (bp == b)] = led["y"][m].mean()
        return p
    R["family"].append(energy(binned))
    R["fe_window"] = energy(model(fe=True, window=12))
    rate_d = np.array([led["y"][led["d"] == di].mean() for di in range(len(DIST))])
    R["rate_d"] = rate_d
    R["hurried"] = np.array([rate_d[di] * qv[di].sum() / 1e3 for di in range(len(DIST))])
    R["rigorous"] = energy(model("quad", True, False))                     # score and district, no visit history
    R["generous"] = energy(model("lin", False, False), replay=False)       # the scored list held whole all year
    cls = np.array([led["y"][led["hist"] == h].mean() for h in range(3)])
    R["onefact"] = energy(lambda di: cls[lst[di]["hist"]], replay=False)   # visit-history rates, no score
    R["over"] = energy(lambda di: np.where(lst[di]["hist"] == 0, model()(di), 0.0), shift=0.5 / 12)
    r26 = np.array([led["y"][(led["d"] == di) & (led["t"] >= 24)].mean() for di in range(len(DIST))])
    R["hedge"] = np.array([(r26[di] * qv[di] * plans[di])[plans[di] < 1].sum() / 1e3 for di in range(len(DIST))])
    for tau in (0.6, 0.7, 0.8):
        R["cut%d" % int(tau * 100)] = np.array([qv[di][lst[di]["s"] >= tau].sum() / 1e3 for di in range(len(DIST))])
    R["nohist_replay"] = energy(model("lin", False, False))
    R["hist_noreplay"] = energy(model(), replay=False)
    R["mix"] = np.array([[(lst[di]["hist"] == h).mean() for h in range(3)] for di in range(len(DIST))])
    # falsification statistic on the ledger: the hit rate of 2026 return visits to supplies cleared before
    rv = (led["t"] >= 24) & (led["hist"] == 1)

    def implied(form, fe, use_hist):
        X = b_design(led["s"], led["hist"], led["d"], form, fe, use_hist)
        return float(expit(X[rv] @ glm_fit(X, led["y"]))).__float__() if False else float(expit(X[rv] @ glm_fit(X, led["y"])).mean())
    R["fals"] = {"obs": float(led["y"][rv].mean()), "golden": implied("lin", False, True),
                 "rigorous": implied("quad", True, False), "score_only": implied("lin", False, False),
                 "district_rate": float(rate_d[led["d"][rv]].mean())}
    R["planned"] = np.array([(plans[di] < 1).sum() for di in range(len(DIST))])
    return R


# ------------------------------------------------------------------------------------------------------------------
# Line C: excess burn of day-burning street lanterns
# ------------------------------------------------------------------------------------------------------------------
C_N = {"Karlovac": 66000, "Pula": 98000, "Rijeka": 118000, "Sisak": 58000, "Varazdin": 76000, "Zadar": 104000}
C_MTTF = {"Karlovac": 10.0, "Pula": 7.0, "Rijeka": 8.5, "Sisak": 11.5, "Varazdin": 10.5, "Zadar": 6.5}   # years
C_K, C_SC = 3.2, 16000.0               # lamp life in burn hours: Weibull shape and scale
RN, RD = 11.3, 24.0                    # burn hours a day: on the lighting-up table, and with the photocell failed on
C_P = 1096                             # the group round returns every three years
C_ROUTES = 48
C_KW = np.array([0.083, 0.116, 0.172, 0.283])
C_KWP = [0.15, 0.30, 0.35, 0.20]
C_CONV = {"Karlovac": 0.25, "Pula": 0.40, "Rijeka": 0.45, "Sisak": 0.20, "Varazdin": 0.30, "Zadar": 0.35}
C_LOG0 = -730                          # the visit log opens on 2021-01-01
DOY = (DATES - DATES.astype("datetime64[Y]")).astype(int)
LIT = 12.0 + 3.6 * np.cos(2 * np.pi * (DOY + 10) / 365.25)
LIT = LIT * (RN / LIT[-LO:-LO + 1461].mean())
CUME = np.concatenate([[0.0], np.cumsum(24.0 - LIT[T0 - LO:T0 - LO + 365])])        # excess hours, by day of 2027
GLX, GLW = np.polynomial.legendre.leggauss(24)


def c_death(X, H):
    return np.where(X * RN >= H, H / RN, X + (H - RN * X) / RD)


def c_world():
    out = []
    for di, d in enumerate(DIST):
        g = rng_for(3, di)
        n = C_N[d]
        route = g.integers(0, C_ROUTES, n)
        phase = np.round(g.permutation(C_ROUTES) * (C_P / C_ROUTES)) + g.integers(0, 20, C_ROUTES)
        kw = C_KW[g.choice(4, size=n, p=C_KWP)]
        lam = 1.0 / (C_MTTF[d] * 365.25)
        t0 = (LO + g.integers(0, 300, n)).astype(float)
        idx = np.arange(n)
        rec = []
        act = np.ones(n, bool)
        while act.any():
            i = idx[act]
            X = g.exponential(1 / lam, len(i))
            H = C_SC * (-np.log(g.random(len(i)))) ** (1 / C_K)
            D = np.maximum(1.0, np.round(c_death(X, H)))
            c = phase[route[i]] + (np.floor((t0[i] - phase[route[i]]) / C_P) + 1) * C_P
            reactive = t0[i] + D < c
            lag = 3 + np.floor(g.exponential(6.0, len(i)))
            visit = np.where(reactive, np.minimum(t0[i] + D + lag, c), c)
            state = np.where(reactive, D, c - t0[i])
            failed = np.where(reactive, X < D, X < c - t0[i])
            rec.append(np.column_stack([i, t0[i], visit, reactive, failed, state]))
            t0[i] = np.where(visit < T0, visit, t0[i])
            act[i[visit >= T0]] = False
        r = np.vstack(rec)
        nr = C_ROUTES
        conv_routes = g.permutation(nr)[:int(round(C_CONV[d] * nr))]
        conv_day = np.full(nr, 10 ** 6)
        conv_day[conv_routes] = T0 + 31 + g.integers(0, 300, len(conv_routes))
        out.append({"lan": r[:, 0].astype(int), "t0": r[:, 1], "visit": r[:, 2], "reactive": r[:, 3] > 0,
                    "failed": r[:, 4] > 0, "state": r[:, 5], "route": route, "phase": phase, "kw": kw,
                    "last": t0.copy(), "conv": conv_day, "lam": lam})
    return out


def c_table(C, lo_start=C_LOG0):
    """The log as counts by district, kind and state time: 0 fault visit with the cell failed, 1 fault visit cell
    sound, 2 round cell failed, 3 round cell sound, 4 no visit yet (age on 1 January 2027)."""
    keys = []
    for di, w in enumerate(C):
        seen = (w["t0"] >= lo_start) & (w["visit"] < T0)
        kind = np.where(w["reactive"], np.where(w["failed"], 0, 1), np.where(w["failed"], 2, 3))[seen]
        keys.append(np.column_stack([np.full(seen.sum(), di), kind, w["state"][seen]]))
        opn = (w["visit"] >= T0) & (w["t0"] >= lo_start)
        keys.append(np.column_stack([np.full(opn.sum(), di), np.full(opn.sum(), 4), T0 - w["t0"][opn]]))
    K = np.vstack(keys).astype(int)
    K[:, 2] = np.maximum(K[:, 2], 1)
    u, cnt = np.unique(K, axis=0, return_counts=True)
    return u[:, 0], u[:, 1], u[:, 2].astype(float), cnt.astype(float)


def c_terms(lam, D, life, xk=1.0):
    """The four interval terms at state time D (days): fault visit with the cell failed or sound, alive at a round
    with the cell failed or sound. life = ("weib", k, scale) or ("logn", mu, sigma); xk is the onset's Weibull shape."""
    x = 0.5 * D[:, None] * (GLX[None, :] + 1)
    w = 0.5 * D[:, None] * GLW[None, :]
    lam = lam[:, None] if np.ndim(lam) else lam

    def sf_pdf(h):
        h = np.maximum(h, 1e-9)
        if life[0] == "weib":
            z = (h / life[2]) ** life[1]
            sf = np.exp(-z)
            return sf, life[1] / h * z * sf
        from scipy.special import ndtr
        zz = (np.log(h) - life[1]) / life[2]
        return 1 - ndtr(zz), np.exp(-0.5 * zz * zz) / (h * life[2] * math.sqrt(2 * math.pi))

    zx = (lam * np.maximum(x, 1e-9)) ** xk
    fx = xk / np.maximum(x, 1e-9) * zx * np.exp(-zx)
    sf, pdf = sf_pdf(RN * x + RD * (D[:, None] - x))
    rf = (w * fx * pdf * RD).sum(1)
    cf = (w * fx * sf).sum(1)
    lam1 = lam[:, 0] if np.ndim(lam) else lam
    sx = np.exp(-(lam1 * D) ** xk)
    sf0, pdf0 = sf_pdf(RN * D)
    return rf, sx * pdf0 * RN, cf, sx * sf0


def c_fit(tab, life_kind="weib", free_xk=False, per_district=False):
    d, kind, D, cnt = tab
    nd = len(DIST)

    def unpack(th):
        lam = np.exp(th[:nd])
        life = ("weib", math.exp(th[nd]), math.exp(th[nd + 1])) if life_kind == "weib" else ("logn", th[nd], math.exp(th[nd + 1]))
        xk = math.exp(th[nd + 2]) if free_xk else 1.0
        return lam, life, xk

    def nll(th, sel=slice(None)):
        lam, life, xk = unpack(th)
        rf, ro, cf, co = c_terms(lam[d[sel]], D[sel], life, xk)
        k = kind[sel]
        t = np.where(k == 0, rf, np.where(k == 1, ro, np.where(k == 2, cf, np.where(k == 3, co, cf + co))))
        return -(cnt[sel] * np.log(np.maximum(t, 1e-300))).sum() / cnt.sum()

    th0 = np.concatenate([np.full(nd, math.log(1 / 3650.0)),
                          [math.log(3.0), math.log(15000.0)] if life_kind == "weib" else [math.log(14000.0), math.log(0.35)],
                          [0.0] if free_xk else []])
    if not per_district:
        r = minimize(nll, th0, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-12, "gtol": 1e-9})
        lam, life, xk = unpack(r.x)
        return {"lam": lam, "life": [life] * nd, "xk": xk, "ll": -r.fun * cnt.sum(), "n": cnt.sum()}
    lams, lifes, lls = np.zeros(nd), [], []
    for di in range(nd):
        sel = d == di
        r = minimize(lambda th: nll(th, sel), th0, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-12, "gtol": 1e-9})
        lls.append(r.fun * cnt.sum())
        lam, life, xk = unpack(r.x)
        lams[di] = lam[di]
        lifes.append(life)
    return {"lam": lams, "life": lifes, "xk": 1.0, "ll": -sum(lls), "n": cnt.sum()}


def c_draw(g, n, lam, life, xk, indep=None):
    X = (-np.log(g.random(n))) ** (1 / xk) / lam
    if indep is not None:                                  # lamp life in calendar days, blind to the cell
        return X, None, indep[1] * (-np.log(g.random(n))) ** (1 / indep[0])
    if life[0] == "weib":
        H = life[2] * (-np.log(g.random(n))) ** (1 / life[1])
    else:
        H = np.exp(life[1] + life[2] * g.standard_normal(n))
    return X, H, c_death(X, H)


def c_replay(C, par, seed=0, reps=5, conv=True, indep=None, passes=4):
    """2027 excess GWh by district: each lantern carried from its last visit (no visit since, so the lamp is alive
    and the cell's state unseen) through the 2027 rota and the conversion plan."""
    out = np.zeros(len(DIST))
    for di, w in enumerate(C):
        g = rng_for(4, di, seed)
        n = len(w["last"]) * reps
        last = np.tile(w["last"], reps)
        route = np.tile(w["route"], reps)
        kw = np.tile(w["kw"], reps)
        lam, life, xk = par["lam"][di], par["life"][di], par["xk"]
        ind = indep[di] if indep is not None else None
        nxt = w["phase"][route] + (np.floor((last - w["phase"][route]) / C_P) + 1) * C_P
        cv = w["conv"][route] if conv else np.full(n, 10 ** 6)
        age = T0 - last
        X, H, D = c_draw(g, n, lam, life, xk, ind)
        for _ in range(400):
            bad = D <= age
            if not bad.any():
                break
            X[bad], _h, D[bad] = c_draw(g, int(bad.sum()), lam, life, xk, ind)
        e = np.zeros(n)
        live = np.ones(n, bool)
        for _ in range(passes):
            c = np.minimum(nxt, cv)
            lag = 3 + np.floor(g.exponential(6.0, n))
            visit = np.where(last + D < c, np.minimum(last + D + lag, c), c)
            a = np.clip(last + X - T0, 0, 365)
            b = np.clip(np.minimum(last + D, c) - T0, 0, 365)
            burn = live & (X < D) & (b > a)
            e += np.where(burn, kw * (np.interp(b, np.arange(366), CUME) - np.interp(a, np.arange(366), CUME)), 0.0)
            live &= (visit < T0 + 365) & ~((visit >= cv) & (cv < 10 ** 6))
            last = np.where(live, visit, last)
            nxt = w["phase"][route] + (np.floor((last - w["phase"][route]) / C_P) + 1) * C_P
            X, H, D = c_draw(g, n, lam, life, xk, ind)
        out[di] = e.sum() / reps / 1e6
    return out


def c_all(C):
    R = {}
    nd = len(DIST)
    true_par = {"lam": np.array([w["lam"] for w in C]), "life": [("weib", C_K, C_SC)] * nd, "xk": 1.0}
    R["truth"] = c_replay(C, true_par, 0)
    tab = c_table(C)
    fit = c_fit(tab)
    R["fit"] = fit
    R["golden"] = c_replay(C, fit, 0)
    f_xk = c_fit(tab, free_xk=True)
    f_pd = c_fit(tab, per_district=True)
    f_w = c_fit(c_table(C, 0))
    f_ln = c_fit(tab, "logn")
    R["fits"] = {"golden": fit, "free onset shape": f_xk, "per district": f_pd, "2023 on": f_w, "lognormal life": f_ln}
    R["family"] = [c_replay(C, f, s) for f, s in [(fit, 1), (fit, 2), (fit, 3), (f_xk, 0), (f_xk, 1), (f_xk, 2),
                                                  (f_pd, 0), (f_pd, 1), (f_pd, 2), (f_w, 0), (f_w, 1), (f_w, 2)]]
    R["firstonly"] = c_replay(C, fit, 0, passes=1)             # no new spell after a 2027 visit
    R["lognormal"] = c_replay(C, f_ln, 0)
    d, kind, D, cnt = tab
    ebar = CUME[-1] / 365.0

    def cs_lambda(sel_kinds):
        """Current-status reading of the cell: P(failed at a visit v days after the last) = 1 - exp(-lam v)."""
        out = np.zeros(nd)
        for di in range(nd):
            m = (d == di) & np.isin(kind, sel_kinds)
            fl = np.isin(kind[m], [0, 2])

            def nll(th):
                lam = math.exp(th[0])
                p = np.clip(1 - np.exp(-lam * D[m]), 1e-12, 1 - 1e-12)
                return -(cnt[m] * np.where(fl, np.log(p), np.log(1 - p))).sum()
            out[di] = math.exp(minimize(nll, [math.log(1 / 3650.0)], method="Nelder-Mead").x[0])
        return out

    def cal_life():
        """Lamp life in calendar days from the fault visits, rounds and open intervals censored."""
        ev = np.isin(kind, [0, 1])
        Dp = np.maximum(D, 1.0)

        def nll(th):
            k, sc = math.exp(th[0]), math.exp(th[1])
            z = (Dp / sc) ** k
            return -(cnt * np.where(ev, np.log(k / Dp) + np.log(np.maximum(z, 1e-300)) - z, -z)).sum() / cnt.sum()
        r = minimize(nll, [math.log(2.5), math.log(1200.0)], method="Nelder-Mead")
        return math.exp(r.x[0]), math.exp(r.x[1])

    cal = cal_life()
    R["cal_life"] = cal

    def naive(lams, conv=True):
        return c_replay(C, {"lam": lams, "life": [None] * nd, "xk": 1.0}, 0, conv=conv, indep=[cal] * nd)

    R["lam_all"], R["lam_round"], R["lam_react"] = cs_lambda([0, 1, 2, 3]), cs_lambda([2, 3]), cs_lambda([0, 1])
    R["rigorous"] = naive(R["lam_all"])
    R["onefact"] = naive(R["lam_round"])
    R["cutoff"] = R["onefact"]
    R["over"] = naive(R["lam_react"])
    R["noconv"] = c_replay(C, fit, 0, conv=False)
    hur = np.zeros(nd)
    full = np.zeros(nd)
    for di, w in enumerate(C):
        m = w["failed"] & (w["visit"] >= T0 - 365) & (w["visit"] < T0) & (w["t0"] >= C_LOG0)
        span = (w["visit"] - w["t0"])[m] * w["kw"][w["lan"][m]]
        hur[di] = 0.5 * span.sum() * ebar / 1e6
        full[di] = span.sum() * ebar / 1e6
    R["hurried"], R["fullspan"] = hur, full
    # falsification statistic on the log: among fault visits, the share with the cell failed, short intervals
    # (under 600 days) less long ones (900 days or more)
    react = np.isin(kind, [0, 1])

    def contrast(p_of):
        s = react & (D < 600)
        l = react & (D >= 900)
        p = p_of()
        return float((cnt[s] * p[s]).sum() / cnt[s].sum() - (cnt[l] * p[l]).sum() / cnt[l].sum())

    def p_model():
        rf, ro, cf, co = c_terms(fit["lam"][d], D, fit["life"][0], fit["xk"])
        return rf / np.maximum(rf + ro, 1e-300)
    R["fals"] = {"obs": contrast(lambda: (kind == 0).astype(float)), "golden": contrast(p_model),
                 "rigorous": contrast(lambda: 1 - np.exp(-R["lam_all"][d] * D)),
                 "round_only": contrast(lambda: 1 - np.exp(-R["lam_round"][d] * D)),
                 "fault_only": contrast(lambda: 1 - np.exp(-R["lam_react"][d] * D))}
    R["share_failed"] = {k: float(cnt[kind == k].sum()) for k in range(5)}
    return R


def show(name, R, keys):
    print("\n%s (GWh, 2027)" % name)
    print("  %-16s" % "route" + "".join("%10s" % d[:8] for d in DIST))
    for k in keys:
        if k in R:
            print("  %-16s" % k + "".join("%10.3f" % v for v in R[k]))
    fam = np.array(R["family"])
    print("  %-16s" % "family min" + "".join("%10.3f" % v for v in fam.min(0)))
    print("  %-16s" % "family max" + "".join("%10.3f" % v for v in fam.max(0)))
    g = R["golden"]
    for k in keys:
        if k in R and k not in ("truth", "golden"):
            print("  %-16s" % (k + " / golden") + "".join("%10.2f" % v for v in (R[k] / g)))


def in_band(golden, family, x):
    """corelib's test of a graded figure: the family's range and a quarter of its width each side, stretched by
    one and a half about the golden, never under 3 per cent each side."""
    lo, hi = min(family + [golden]), max(family + [golden])
    b0, b1 = lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)
    l = min(golden - 1.5 * (golden - b0), golden * 0.97)
    h = max(golden + 1.5 * (b1 - golden), golden * 1.03)
    return l <= x <= h


def build():
    RA, RB, RC = a_all(a_world()), b_all(b_world()), c_all(c_world())
    L = {"A": RA, "B": RB, "C": RC}
    name = {"A": "no-contract energy", "B": "watch-list bypass energy", "C": "day-burn excess energy"}
    keys = {"A": ["truth", "golden", "hurried", "rigorous", "cutoff", "onefact", "over", "newonly", "completed"],
            "B": ["truth", "golden", "hurried", "rigorous", "generous", "onefact", "over", "hedge", "cut60", "cut70",
                  "cut80", "nohist_replay", "hist_noreplay", "fe_window"],
            "C": ["truth", "golden", "hurried", "fullspan", "rigorous", "onefact", "over", "noconv", "firstonly", "lognormal"]}
    for k in "ABC":
        show("Line %s, %s" % (k, name[k]), L[k], keys[k])
    print("\nLine A records: share of spells ended by the round %s; open on 1 Jan 2027 %s" % (
        np.round(RA["share_round"], 3).tolist(), RA["n_open"].tolist()))
    print("Line B list mix (never visited, cleared, regularised) %s; 2027 visits planned %s; ledger hit rate %s" % (
        np.round(RB["mix"], 2).tolist(), RB["planned"].tolist(), np.round(RB["rate_d"], 3).tolist()))
    f = RC["fit"]
    print("Line C fit: years to cell failure %s; lamp life %s; log-likelihood against the golden's: %s" % (
        np.round(1 / f["lam"] / 365.25, 2).tolist(), tuple(round(float(v), 1) if not isinstance(v, str) else v for v in f["life"][0]),
        {k: round(float(v["ll"] - f["ll"]), 1) for k, v in RC["fits"].items() if k != "2023 on"}))
    print("Line C current-status years to failure: all visits %s, rounds only %s, fault visits only %s" % (
        np.round(1 / RC["lam_all"] / 365.25, 2).tolist(), np.round(1 / RC["lam_round"] / 365.25, 2).tolist(),
        np.round(1 / RC["lam_react"] / 365.25, 2).tolist()))
    print("Falsification checks on the records (observed, golden, rivals):")
    print("  A sign-ups in 2026 among spells open on 1 Jan 2026: %s" % {k: round(float(v), 1) for k, v in RA["fals"].items()})
    print("  B hit rate of 2026 return visits to cleared supplies: %s" % {k: round(float(v), 4) for k, v in RB["fals"].items()})
    print("  C cell-failed share of fault visits, intervals under 600 days less 900 days or more: %s" % {
        k: round(float(v), 4) for k, v in RC["fals"].items()})

    nd = len(DIST)
    g = {k: L[k]["golden"] for k in "ABC"}
    fam = {k: np.array(L[k]["family"]) for k in "ABC"}
    tot = g["A"] + g["B"] + g["C"]
    truth = RA["truth"] + RB["truth"] + RC["truth"]
    famtot = [fam["A"][i] + fam["B"][i] + fam["C"][i] for i in range(12)]
    famtot.append(sum(np.maximum(fam[k].max(0), g[k]) for k in "ABC"))
    famtot.append(sum(np.minimum(fam[k].min(0), g[k]) for k in "ABC"))
    famtot = np.array(famtot)
    spread = np.abs(famtot - tot[None, :]).max(0)
    lines = [round(LOT * i, 2) for i in range(1, 24)]
    hur = {k: L[k]["hurried"] for k in "ABC"}
    stump_of = {"A": "S1", "B": "S2", "C": "S3"}
    step_of = {"A": "R1", "B": "R2", "C": "R3"}

    def total(**swap):
        return sum(swap.get(k, g[k]) for k in "ABC")

    lat = {}
    import itertools
    for r in (1, 2, 3):
        for combo in itertools.combinations("ABC", r):
            lat["+".join(stump_of[k] for k in combo)] = total(**{k: hur[k] for k in combo})
    routes = {"rigorous": {"A": RA["rigorous"], "B": RB["rigorous"], "C": RC["rigorous"]},
              "generous": {"A": RA["onefact"], "B": RB["generous"], "C": RC["over"]},
              "hedge": {"A": RA["hurried"], "B": RB["hedge"], "C": RC["hurried"]},
              "cutoff": {"A": RA["cutoff"], "B": RB["cut70"], "C": RC["onefact"]}}
    extra = {"cutoff:score 0.60": {"A": RA["cutoff"], "B": RB["cut60"], "C": RC["onefact"]},
             "cutoff:score 0.80": {"A": RA["cutoff"], "B": RB["cut80"], "C": RC["onefact"]},
             "cutoff:completed spells": {"A": RA["completed"], "B": RB["cut70"], "C": RC["onefact"]},
             "generous:near": {"A": RA["over"], "B": RB["hist_noreplay"], "C": RC["noconv"]},
             "hedge:new spells only": {"A": RA["newonly"], "B": RB["hedge"], "C": RC["hurried"]}}
    onefact = {"A": RA["onefact"], "B": RB["onefact"], "C": RC["onefact"]}
    over = {"A": RA["over"], "B": RB["over"], "C": RC["over"]}

    def mm(arr):
        return {d: float(arr[i]) for i, d in enumerate(DIST)}

    print("\nMembers (GWh; lot %.2f GWh)" % LOT)
    print("  %-9s %8s %8s %5s %6s %8s %8s %8s %8s %8s" % ("district", "truth", "golden", "lots", "frac", "to line", "spread",
                                                         "S1 lost", "S2 lost", "S3 lost"))
    for i, d in enumerate(DIST):
        room = min(tot[i] % LOT, LOT - tot[i] % LOT)
        print("  %-9s %8.3f %8.3f %5d %6.2f %8.3f %8.3f %8.3f %8.3f %8.3f" % (
            d, truth[i], tot[i], tot[i] // LOT, tot[i] / LOT % 1, room, spread[i], lat["S1"][i], lat["S2"][i], lat["S3"][i]))
    print("  every member's nearest line is %.1f spreads away or more (twice is the floor)" % (
        min(min(tot[i] % LOT, LOT - tot[i] % LOT) / spread[i] for i in range(nd))))
    step_spread = {k: np.abs(fam[k] - g[k][None, :]).max(0) for k in "ABC"}
    print("  nearest line over twice each step's own spread (1 is the floor): " + ", ".join("%s %.1f" % (k, min(
        min(tot[i] % LOT, LOT - tot[i] % LOT) / (2 * step_spread[k][i]) for i in range(nd))) for k in "ABC"))
    print("\nFigures in band by route (of six a step), the audit's Part D on every route:")
    table = {"A": ["hurried", "rigorous", "cutoff", "onefact", "over", "newonly", "completed"],
             "B": ["hurried", "rigorous", "generous", "onefact", "over", "hedge", "cut60", "cut70", "cut80",
                   "nohist_replay", "hist_noreplay"],
             "C": ["hurried", "fullspan", "rigorous", "onefact", "over", "noconv", "firstonly", "lognormal"]}
    leaks = 0
    for k in "ABC":
        cells = []
        for r in table[k]:
            n = sum(in_band(float(g[k][i]), [float(v) for v in fam[k][:, i]], float(L[k][r][i])) for i in range(nd))
            leaks += n
            cells.append("%s %d" % (r, n))
        print("  %s: %s" % (step_of[k], ", ".join(cells)))
    print("  figures landed by any wrong route: %d" % leaks)
    print("  truth inside each figure's band: " + ", ".join("%s %d of 6" % (step_of[k], sum(
        in_band(float(g[k][i]), [float(v) for v in fam[k][:, i]], float(L[k]["truth"][i])) for i in range(nd))) for k in "ABC"))

    figures = []
    for k in "ABC":
        for i, d in enumerate(DIST):
            figures.append({
                "id": "%s_%s" % (k, d), "step": step_of[k], "golden": float(g[k][i]),
                "family": [float(v) for v in fam[k][:, i]], "weight": 1.0,
                "lattice": {key: float(hur[k][i]) if stump_of[k] in key.split("+") else float(g[k][i]) for key in lat},
                "routes": {r: float(routes[r][k][i]) for r in routes}})
    said = {
        "S1": "The disconnection round that ended a third of the no-contract spells stops in 2027, so its spells are "
              "censored sign-up times and 2027 is the old stock running off into a new, longer regime.",
        "S2": "Inspections went top score first, so the ledger's hit rates are the picked supplies', the visited "
              "supplies are a worked-over pool, and the 2027 plan takes the likeliest ones out early.",
        "S3": "A fault visit happens because the lamp died, and a lamp burning by day dies sooner, so the visit's "
              "timing carries the state: onset and lamp life have to be fitted together and replayed per lantern."}
    spec = {
        "task": "task22 architecture 6: 2027 commercial-loss cover, half-megawatt lots by district (seed %d)" % SEED,
        "rubric": "v6", "call": "lines", "profile": "each", "v4_hardened": True,
        "members": {d: {"lines": lines, "truth": float(truth[i]), "golden": float(tot[i]),
                        "family": [float(v) for v in famtot[:, i]],
                        "routes": {"direct": float(lat["S1+S2+S3"][i]),
                                   "rigorous": float(total(**routes["rigorous"])[i])}} for i, d in enumerate(DIST)},
        "stumps": {
            "S1": {"axis": "when", "opens": "Varazdin", "said_out_loud": said["S1"], "steps_left": 4,
                   "precedents": ["L121", "L98", "N28"]},
            "S2": {"axis": "who", "opens": "Sisak", "said_out_loud": said["S2"], "steps_left": 4,
                   "precedents": ["L81", "L13"]},
            "S3": {"axis": "what", "opens": "Rijeka", "said_out_loud": said["S3"], "steps_left": 5,
                   "precedents": ["L97", "L39", "N13"]}},
        "lattice": {key: mm(v) for key, v in lat.items()},
        "steps": {"R1": {"title": "no-contract energy once the disconnection round stops", "stumps": ["S1"], "share": 25.0},
                  "R2": {"title": "bypass energy left on the watch list through the 2027 plan", "stumps": ["S2"], "share": 25.0},
                  "R3": {"title": "excess burn of day-burning lanterns", "stumps": ["S3"], "share": 25.0}},
        "figures": figures,
        "falsification": {
            "check": "among fault visits, the share that found the photocell failed on, intervals under 600 days less "
                     "intervals of 900 days or more, in the visit log (no 2027 quantity and no onset date is observed)",
            "observes_target": False, "truth": RC["fals"]["obs"], "golden": RC["fals"]["golden"],
            "rivals": {"current status on all visits": RC["fals"]["rigorous"],
                       "current status on rounds only": RC["fals"]["round_only"],
                       "current status on fault visits only": RC["fals"]["fault_only"]}},
        "run_routes": dict(
            {r: mm(total(**routes[r])) for r in ("generous", "hedge", "cutoff")},
            calibrated={"none": "no shipped file observes a 2027 quantity, a disconnected supply's sign-up, an "
                                "uninspected supply's state or a day-burn onset, so no chain can be calibrated"},
            **{r: mm(total(**v)) for r, v in extra.items()}),
    }
    for k in "ABC":
        st = spec["stumps"][stump_of[k]]
        st["sides"] = {"over": mm(total(**{k: over[k]}))}
        st["one_fact_shortcut"] = {"members": mm(total(**{k: onefact[k]})),
                                   "figures": {"%s_%s" % (k, d): float(onefact[k][i]) for i, d in enumerate(DIST)}}
    print("\nGolden call (lots by district): " + ", ".join("%s %d" % (d, tot[i] // LOT) for i, d in enumerate(DIST)))
    for label, arr in [("S1 lost", lat["S1"]), ("S2 lost", lat["S2"]), ("S3 lost", lat["S3"]), ("reflex", lat["S1+S2+S3"]),
                       ("rigorous", total(**routes["rigorous"])), ("generous", total(**routes["generous"])),
                       ("hedge", total(**routes["hedge"])), ("cutoff", total(**routes["cutoff"])),
                       ("near", total(**extra["generous:near"]))]:
        print("  %-9s %s" % (label, ", ".join("%s %d" % (d[:3], arr[i] // LOT) for i, d in enumerate(DIST))))
    print()
    return spec


if __name__ == "__main__":
    sys.exit(corelib.run(build()))
