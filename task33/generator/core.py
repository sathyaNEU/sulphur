#!/usr/bin/env python3
"""task33 architecture 4: the coastguard's 2027 aerial patrol tier for each of seven sea sectors, set from the genuine
oil discharges each sector is expected to see in 2027 (under 75: radar only, flights on alert; 75 to 150: a weekly
patrol; over 150: a daily patrol).

The observation process. Ships discharge oily waste at sea; a discharge leaves a slick that lasts hours. No record
holds the discharges. Each record sees part of them:
  - the satellite radar service: a scene over a sector sees a slick only while it lasts and only in a moderate wind
    (2.5 to 11 m/s, the service's handbook); each dark feature it reports is an alert, real oil or a look-alike;
    one alert per feature (its first report);
  - the patrol aircraft: a patrol finds the slicks alive when it passes, so it finds the long ones; the unit then
    checks the next radar scenes for each slick it found (the tracking log: reported again or not, at a known gap);
  - AIS: the unit's matching run names a ship whose track passed upwind of each alert in the twelve hours before it
    (a "probable polluter"); in a busy lane a look-alike gets a ship by chance; the same run at shifted dates is the
    unit's own chance check;
  - verification flights reach some alerts hours after the scene and confirm oil or find nothing.

The estimand: genuine discharges in 2027 per sector =
    alerts x share genuine / share of discharges the radar reported   (discharges in the record)
    / transits in the record x 2027 transits.

Step R1 (hard, S1, when): how long a slick lasts, and the share of discharges the radar's schedule reported. The
  tracking log measures how much longer a slick lasts after a patrol finds it, and a patrol finds the long ones: the
  re-sighting curve is the residual life of a length-biased sample (the equilibrium law int_g S / E[L]). Read as the
  lifetime it makes slicks twice as long, the radar's catch half again too large and the discharges a third too few.
Step R2 (hard, S2, against): the share of alerts that are genuine oil. The unit's probable-polluter flag counts a
  chance ship as oil in the busy lanes and misses the dark ships everywhere; the chance rate is the shifted-date
  run's, the rate at which genuine slicks get their own ship comes from the flights that confirmed oil.
Step R3 (demanding): the 2027 transits per sector after the July 2025 traffic separation scheme moved a third of the
  inshore lane; the short route is the 2021 to 2026 average.

Arithmetic on the architect's world; nothing here reads a prompt or solves a task. numpy and math only.
"""
import math
import os
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 37
YEARS = 6                                   # 2021 to 2026
DAYS = 2191
T_H = DAYS * 24.0
TSS_H = (365 * 4 + 1 + 181) * 24.0          # 1 July 2025, hours from 1 January 2021
WIN = (2.5, 11.0)                           # wind window for a slick on radar (m/s), the service's handbook
P_DET = 0.85                                # chance a live slick in the window is reported (the service's handbook)
P_SEE = 0.90                                # chance a patrol sees a live slick in its sector
GROWTH = 0.025                              # traffic growth a year
LINES = [75.0, 150.0]
MED_L, SIG_L = 4.0, 1.30                    # slick lifetime: median 4 h, log-spread 1.3 (0.5 h to 34 h, 5% to 95%)
A_TRUE = 0.55                               # chance a genuine slick's own ship is named (AIS on, track upwind)
N_PLAC = 20                                 # the shifted-date runs: -10 to -1 and +1 to +10 days
GAP_MAX = 48.0                              # the tracking log follows a found slick for 48 hours
QUAD_ROOM = {"F2": 0.07}                     # F2's band holds a solver's own quadrature of the catch (see the note)
ADMIT = 6.0                                  # a residual-life form enters the battery within this log-likelihood of the best
L_MIN = 1.0                                 # a discharge counts when its slick lasts an hour or more (the policy)

# sector: transits a year before the scheme, discharges per 1,000 transits, mean wind (m/s), radar scenes a day,
# look-alikes per window scene, chance-ship rate, verification share, patrols a week
SECT = {
    "AV": dict(tr=24800, prop=4.41, wind=6.8, scenes=1.30, look=0.070, chance=0.16, ver=0.24, pat=3.5),
    "BR": dict(tr=6000, prop=16.6, wind=7.4, scenes=1.00, look=0.030, chance=0.05, ver=0.14, pat=2.5),
    "CA": dict(tr=17200, prop=4.13, wind=6.8, scenes=1.20, look=0.060, chance=0.14, ver=0.20, pat=3.5),
    "DU": dict(tr=10400, prop=14.7, wind=7.2, scenes=1.10, look=0.050, chance=0.12, ver=0.15, pat=3.0),
    "EL": dict(tr=9200, prop=43.2, wind=7.8, scenes=1.00, look=0.030, chance=0.09, ver=0.14, pat=3.0),
    "FE": dict(tr=3600, prop=7.73, wind=7.0, scenes=1.00, look=0.025, chance=0.04, ver=0.12, pat=2.5),
    "GL": dict(tr=6800, prop=16.1, wind=7.6, scenes=1.00, look=0.035, chance=0.06, ver=0.14, pat=2.5),
}
KEYS = list(SECT)
NAMES = {"AV": "Avon Lane", "BR": "Brannock Deep", "CA": "Carrick Inshore", "DU": "Dunmore Lane",
         "EL": "Ellery Bank", "FE": "Fenwick Shoal", "GL": "Glasson Outer"}
MOVED = 0.30 * 17200                         # transits a year the scheme moves from Carrick Inshore to Dunmore Lane
SHIFT = {"CA": -MOVED, "DU": +MOVED}


def rng(*k):
    return np.random.default_rng([SEED] + [zlib.crc32(str(x).encode()) for x in k])


# ---------------------------------------------------------------- normal tools
def ncdf(x):
    x = np.asarray(x, dtype=float)
    t = 1.0 / (1.0 + 0.2316419 * np.abs(x))
    poly = t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))))
    p = 1.0 - np.exp(-0.5 * x * x) / math.sqrt(2 * math.pi) * poly
    return np.where(x >= 0, p, 1.0 - p)


def gammaq(a, x):
    """Regularized upper incomplete gamma Q(a, x) for scalar a > 0 and an array x (series below a + 1, Lentz's
    continued fraction above), numpy only."""
    x = np.maximum(np.asarray(x, dtype=float), 0.0)
    out = np.ones_like(x)
    lg = math.lgamma(a)
    lo = (x > 0) & (x < a + 1)
    if lo.any():
        xs = x[lo]
        term = np.full(xs.shape, 1.0 / a)
        tot = term.copy()
        ap = a
        for _ in range(1000):
            ap += 1.0
            term = term * xs / ap
            tot += term
            if np.all(np.abs(term) <= np.abs(tot) * 1e-15):
                break
        out[lo] = 1.0 - tot * np.exp(-xs + a * np.log(xs) - lg)
    hi = x >= a + 1
    if hi.any():
        xl = x[hi]
        b = xl + 1.0 - a
        c = np.full(xl.shape, 1e300)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 1000):
            an = -i * (i - a)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < 1e-300, 1e-300, d)
            c = b + an / c
            c = np.where(np.abs(c) < 1e-300, 1e-300, c)
            d = 1.0 / d
            de = d * c
            h = h * de
            if np.all(np.abs(de - 1.0) < 1e-15):
                break
        out[hi] = np.exp(-xl + a * np.log(xl) - lg) * h
    return np.clip(out, 0.0, 1.0)


def surv(form, th, g):
    g = np.maximum(np.asarray(g, dtype=float), 1e-9)
    if form == "lognormal":
        return 1.0 - ncdf((np.log(g) - th[0]) / th[1])
    if form == "weibull":
        return np.exp(-(g / th[1]) ** th[0])
    if form == "gamma2":
        return np.exp(-g / th[0]) * (1 + g / th[0])
    if form == "exp":
        return np.exp(-g / th[0])
    if form == "loglogistic":                 # (scale, shape)
        return 1.0 / (1.0 + (g / th[0]) ** th[1])
    if form == "gamma":                       # (shape, scale)
        return gammaq(th[0], g / th[1])
    if form == "gengamma":                    # Stacy (scale a, shape d, power p): Q(d / p, (g / a) ** p)
        return gammaq(th[1] / th[2], (g / th[0]) ** th[2])
    if form == "mix2":                        # two exponentials (share of the first, its mean, the other's mean)
        return th[0] * np.exp(-g / th[1]) + (1 - th[0]) * np.exp(-g / th[2])
    raise ValueError(form)


def mean_life(form, th):
    if form == "lognormal":
        return math.exp(th[0] + th[1] ** 2 / 2)
    if form == "weibull":
        return th[1] * math.gamma(1 + 1 / th[0])
    if form == "gamma2":
        return 2 * th[0]
    if form == "exp":
        return th[0]
    if form == "loglogistic":
        b = math.pi / th[1]
        return th[0] * b / math.sin(b)
    if form == "gamma":
        return th[0] * th[1]
    if form == "gengamma":
        sh = th[1] / th[2]
        return th[0] * math.exp(math.lgamma(sh + 1 / th[2]) - math.lgamma(sh))
    if form == "mix2":
        return th[0] * th[1] + (1 - th[0]) * th[2]
    raise ValueError(form)


_GRID = np.linspace(0, 600, 12001)


def surv_eq(form, th, g):
    """Residual life of a slick found alive at a random time: S_eq(g) = int_g^inf S(u) du / E[L]."""
    g = np.maximum(np.asarray(g, dtype=float), 1e-9)
    m = mean_life(form, th)
    if form == "lognormal":
        mu, s = th
        return np.clip(ncdf((mu + s * s - np.log(g)) / s) - g / m * (1.0 - ncdf((np.log(g) - mu) / s)), 0, 1)
    if form == "exp":
        return np.exp(-g / th[0])
    if form == "mix2":
        return np.clip((th[0] * th[1] * np.exp(-g / th[1]) + (1 - th[0]) * th[2] * np.exp(-g / th[2])) / m, 0, 1)
    if form == "gamma":
        x = g / th[1]
        return np.clip(gammaq(th[0] + 1, x) - x / th[0] * gammaq(th[0], x), 0, 1)
    if form == "gengamma":
        sh = th[1] / th[2]
        y = (g / th[0]) ** th[2]
        return np.clip(gammaq(sh + 1 / th[2], y) - g / m * gammaq(sh, y), 0, 1)
    sg = surv(form, th, _GRID)               # the rest: S_eq(g) = 1 - int_0^g S / E[L] (the mean exact)
    cum = np.concatenate([[0], np.cumsum((sg[1:] + sg[:-1]) / 2 * np.diff(_GRID))])
    return np.clip(1.0 - np.interp(g, _GRID, cum) / m, 0, 1)


# ---------------------------------------------------------------- the world
def world():
    W = {}
    for k in KEYS:
        p = SECT[k]
        r = rng("world", k)
        days = np.arange(DAYS)
        fixed_p = 0.36 * p["scenes"]
        t1 = days[r.random(DAYS) < fixed_p] * 24 + 5.83
        t2 = days[r.random(DAYS) < fixed_p] * 24 + 17.67
        t3 = r.uniform(0, T_H, r.poisson(0.28 * p["scenes"] * DAYS))
        sc = np.sort(np.concatenate([t1, t2, t3]))
        wind = p["wind"] / 0.886 * np.sqrt(-np.log(1 - r.random(sc.size)))
        ok = (wind >= WIN[0]) & (wind <= WIN[1])
        months = np.arange(YEARS * 12)
        mid = (months + 0.5) * T_H / (YEARS * 12)
        season = 1 + 0.12 * np.cos(2 * np.pi * (months % 12 - 6.5) / 12)
        growth = (1 + GROWTH) ** (months / 12.0)
        base = p["tr"] + np.where(mid >= TSS_H, SHIFT.get(k, 0.0), 0.0)
        mean_tr = base / 12 * season * growth
        tr = r.poisson(mean_tr)
        nd = r.poisson(p["prop"] / 1000.0 * tr)
        births = np.concatenate([r.uniform(i * T_H / 72, (i + 1) * T_H / 72, n) for i, n in enumerate(nd)])
        life = np.exp(math.log(MED_L) + SIG_L * r.standard_normal(births.size))
        # radar: each live slick in the window is reported with P_DET; the first report is the alert
        first = np.full(births.size, np.nan)
        lo = np.searchsorted(sc, births)
        hi = np.searchsorted(sc, births + life)
        for i in np.where(hi > lo)[0]:
            js = np.arange(lo[i], hi[i])
            js = js[ok[js]]
            if js.size:
                rep = r.random(js.size) < P_DET
                if rep.any():
                    first[i] = sc[js[np.argmax(rep)]]
        det = ~np.isnan(first)
        la_rate = p["look"] * np.where(wind < 4.0, 2.5, 1.0) * ok
        la_t = np.repeat(sc, r.poisson(la_rate))
        a_t = np.concatenate([first[det], la_t])
        n_a = a_t.size
        a_real = np.concatenate([np.ones(det.sum(), bool), np.zeros(la_t.size, bool)])
        a_age = np.concatenate([first[det] - births[det], np.full(la_t.size, np.nan)])
        a_life = np.concatenate([life[det], np.full(la_t.size, np.nan)])
        own = a_real & (r.random(n_a) < A_TRUE)
        chance = r.random(n_a) < p["chance"]
        match = own | chance
        # the named ship's passage: its own ship's at the discharge; a chance ship's anywhere in the 12 hours
        pas = np.where(own, a_t - np.nan_to_num(a_age), a_t - r.uniform(0, 12, n_a))
        plac = r.random((n_a, N_PLAC)) < p["chance"]
        # each shifted-date match's passage before the shifted scene time, on its own stream (the pack writes it)
        plac_off = rng("placebo_passage", k).uniform(0, 12, (n_a, N_PLAC))
        ver = r.random(n_a) < p["ver"]
        delay = r.uniform(1.5, 5.0, n_a)
        conf = ver & a_real & (np.nan_to_num(a_life - a_age) > delay) & (r.random(n_a) < 0.95)
        # patrols: daytime flights; each finds the slicks alive then; the tracking log follows each find
        npat = r.poisson(p["pat"] * YEARS * 52)
        pt = np.sort(r.integers(0, DAYS, npat) * 24 + r.uniform(8, 16, npat))
        F = []
        for t in pt:
            live = np.where((births <= t) & (births + life > t))[0]
            live = live[r.random(live.size) < P_SEE]
            if not live.size:
                continue
            j0, j1 = np.searchsorted(sc, t), np.searchsorted(sc, t + GAP_MAX)
            js = np.arange(j0, j1)
            for i in live:
                alive = births[i] + life[i] > sc[js]
                seen = ok[js] & alive & (r.random(js.size) < P_DET)
                back = r.uniform(1.0, 3.5)          # the aircraft's return leg passes the slick again
                seen_back = bool(births[i] + life[i] > t + back and r.random() < P_SEE)
                F.append((sc[js] - t, ok[js].copy(), seen, back, seen_back))
        W[k] = dict(sc=sc, wind=wind, ok=ok, tr=tr, mean_tr=mean_tr, mid=mid, births=births, life=life, a_t=a_t,
                    a_real=a_real, a_age=a_age, match=match, own=own, pas=pas, plac=plac, plac_off=plac_off,
                    ver=ver, delay=delay,
                    conf=conf, finds=F, nd=nd)
    return W


def pad_finds(F, gmax=GAP_MAX):
    """The tracking log as arrays: each find's window scenes within gmax hours (gap, reported again)."""
    rows = []
    for g, okk, seen, back, seen_back in F:
        keep = okk & (g <= gmax)
        gg = np.concatenate([g[keep], [back]])
        ss = np.concatenate([seen[keep], [seen_back]])
        pp = np.concatenate([np.full(keep.sum(), P_DET), [P_SEE]])
        o = np.argsort(gg, kind="stable")
        rows.append((gg[o], ss[o], pp[o]))
    M = max(len(x[0]) for x in rows)
    G = np.full((len(rows), M), np.inf)
    S = np.zeros((len(rows), M), bool)
    P = np.ones((len(rows), M))
    for i, (g, s, pp) in enumerate(rows):
        G[i, :g.size] = g
        S[i, :g.size] = s
        P[i, :g.size] = pp
    return G, S, P


# ---------------------------------------------------------------- step R1: lifetime and the radar's catch
def track_loglik(GS, form, th, model):
    """Each found slick's residual life R: seen again at a window scene or on the return leg needs R > gap and a
    sighting (P_DET for the radar, P_SEE for the aircraft).
    model "eq": R follows the residual-life law of a slick found alive; "life": R read as a lifetime."""
    G, S, P = GS
    n, M = G.shape
    fn = surv_eq if model == "eq" else surv
    fin = np.isfinite(G)
    sv = np.zeros((n, M + 2))
    sv[:, 0] = 1.0
    sv[:, 1:M + 1] = np.where(fin, fn(form, th, np.where(fin, G, 1.0)), 0.0)
    later_seen = np.flip(np.cumsum(np.flip(S, 1), 1), 1) > 0      # reported at scene j or after
    tot = np.zeros(n)
    fac = np.ones(n)
    for i in range(M + 1):
        pr = np.maximum(sv[:, i] - sv[:, i + 1], 0.0)
        nolater = ~later_seen[:, i] if i < M else np.ones(n, bool)
        tot += np.where(nolater, pr * fac, 0.0)
        if i < M:
            fac = fac * np.where(fin[:, i], np.where(S[:, i], P[:, i], 1 - P[:, i]), 1.0)
    return float(np.sum(np.log(np.maximum(tot, 1e-300))))


# each form's starting grid and its parameters' admissible ranges
_START = {
    "lognormal": [(mu, s) for mu in np.linspace(0.2, 4.0, 39) for s in np.linspace(0.4, 2.4, 21)],
    "weibull": [(kk, lam) for kk in np.linspace(0.3, 2.5, 23) for lam in np.linspace(1, 60, 60)],
    "loglogistic": [(al, be) for al in np.geomspace(0.5, 30, 30) for be in np.linspace(1.1, 4.0, 30)],
    "gamma": [(kk, sc) for kk in np.geomspace(0.01, 4.0, 25) for sc in np.geomspace(0.5, 300, 30)],
    "mix2": [(pp, m1, m2) for pp in np.linspace(0.05, 0.95, 10) for m1 in np.geomspace(0.2, 10, 10)
             for m2 in np.geomspace(3, 120, 10) if m2 > m1],
    "gengamma": [(a, d, pw) for a in np.geomspace(0.05, 30, 12) for d in np.geomspace(0.05, 6, 12)
                 for pw in np.geomspace(0.2, 3.0, 10)],
}
_BOUNDS = {"lognormal": [(None, None), (0.05, None)], "weibull": [(0.05, None), (0.05, None)],
           "loglogistic": [(0.05, None), (1.02, None)], "gamma": [(1e-4, None), (0.05, None)],
           "mix2": [(1e-3, 0.999), (0.01, None), (0.01, None)],
           "gengamma": [(1e-3, None), (1e-3, None), (0.05, None)]}


def fit_life(GS, form="lognormal", model="eq"):
    grid = _START.get(form) or [(lam,) for lam in np.linspace(0.5, 30, 60)]
    bnd = _BOUNDS.get(form) or [(0.05, None)]
    vals = [track_loglik(GS, form, th, model) for th in grid]
    best = list(grid[int(np.argmax(vals))])
    cur = max(vals)
    step = [0.1 * abs(x) + 0.05 for x in best]
    for _ in range(400):
        moved = False
        for d in range(len(best)):
            for sgn in (1, -1):
                trial = list(best)
                trial[d] += sgn * step[d]
                lo, hi = bnd[d]
                if (lo is not None and trial[d] <= lo) or (hi is not None and trial[d] >= hi):
                    continue
                v = track_loglik(GS, form, tuple(trial), model)
                if v > cur + 1e-10:
                    best, cur, moved = trial, v, True
        if not moved:
            step = [x / 2 for x in step]
            if max(step) < 1e-6:
                break
    return tuple(best), cur


def fit_mix_tail(GS, m2=1000.0):
    """The two-exponential mixture with its slow component held at m2 hours: where a cut log cannot see the slow
    tail, the mixture's likelihood runs flat out along it (its maximum sits at an unbounded slow mean)."""
    grid = [(pp, m1) for pp in 1.0 - np.geomspace(1e-4, 0.3, 60) for m1 in np.geomspace(1.0, 20.0, 30)]
    vals = [track_loglik(GS, "mix2", (pp, m1, m2), "eq") for pp, m1 in grid]
    best = list(grid[int(np.argmax(vals))])
    cur = max(vals)
    step = [0.1 * (1 - best[0]), 0.2]
    for _ in range(400):
        moved = False
        for d in range(2):
            for sgn in (1, -1):
                t = list(best)
                t[d] += sgn * step[d]
                if t[0] <= 1e-3 or t[0] >= 0.99999 or t[1] <= 0.05:
                    continue
                v = track_loglik(GS, "mix2", (t[0], t[1], m2), "eq")
                if v > cur + 1e-10:
                    best, cur, moved = t, v, True
        if not moved:
            step = [x / 2 for x in step]
            if max(step) < 1e-7:
                break
    return (best[0], best[1], m2), cur


def cdf(form, th, x):
    """Lifetime distribution function; exp takes (mean,)."""
    x = np.maximum(np.asarray(x, dtype=float), 1e-12)
    if form == "exp":
        return 1.0 - np.exp(-x / th[0])
    return 1.0 - surv(form, th, x)


def share_beyond(form, th, hours=12.0):
    """The share of counted slicks (visible L_MIN hours or more) that last `hours` or more, exactly."""
    sx = 1.0 - cdf(form, th, hours)
    s1 = 1.0 - cdf(form, th, L_MIN)
    return float(sx / s1)


# lifetimes on a fine log grid: catch and age checks integrate each law's mass bin by bin (no random draws)
L_EDGES = np.exp(np.linspace(math.log(L_MIN), math.log(3000.0), 1201))
L_MID = np.sqrt(L_EDGES[1:] * L_EDGES[:-1])
A_EDGES = np.exp(np.linspace(math.log(0.05), math.log(3000.0), 151))
A_MID = np.sqrt(A_EDGES[1:] * A_EDGES[:-1])
MONTH_H = T_H / (YEARS * 12)
_CACHE = {}


def _month_weight(w, m):
    """Discharges per hour at time m, up to a constant: births spread evenly within each month in proportion to
    that month's recorded transits."""
    mi = np.minimum((m / MONTH_H).astype(int), YEARS * 12 - 1)
    return w["tr"].astype(float)[mi]


def report_curve(w):
    """For each lifetime on L_MID, the share of slicks born in the record (weighted by the monthly transits) that the
    radar reported: births integrated exactly between the breakpoints where a window scene enters or leaves."""
    key = ("rep", id(w))
    if key in _CACHE:
        return _CACHE[key]
    s = w["sc"][w["ok"]]
    edges_m = np.arange(YEARS * 12 + 1) * MONTH_H
    out = np.empty(L_MID.size)
    for i, L in enumerate(L_MID):
        bp = np.unique(np.clip(np.concatenate([s, s - L, edges_m]), 0.0, T_H))
        m = (bp[:-1] + bp[1:]) / 2
        d = np.diff(bp) * _month_weight(w, m)
        n = np.searchsorted(s, m + L) - np.searchsorted(s, m)
        out[i] = float(np.sum(d * (1 - (1 - P_DET) ** n)) / np.sum(d))
    _CACHE[key] = out
    return out


def catch_share(w, form, th):
    """Share of the record's counted discharges (slicks of L_MIN hours or more) the radar reported, exactly: the
    report curve integrated over the law's mass above L_MIN."""
    g = report_curve(w)
    F = cdf(form, th, L_EDGES)
    mass = np.diff(F)
    tail = 1.0 - F[-1]
    return float((np.sum(g * mass) + g[-1] * tail) / (1.0 - F[0]))


_GL2 = (np.array([-1.0, 1.0]) / math.sqrt(3.0), np.array([1.0, 1.0]))


def age_check(w, form, th, dly=(1.5, 5.0), nmax=9):
    """Mean age at first report of the alerts a flight confirmed (the flight 1.5 to 5 hours after the scene finds the
    slick if it is still there), predicted by a lifetime law, by exact integration over births between breakpoints
    and over the law's mass on A_MID."""
    s = w["sc"][w["ok"]]
    edges_m = np.arange(YEARS * 12 + 1) * MONTH_H
    F = cdf(form, th, A_EDGES)
    mass = np.diff(F)
    num = den = 0.0
    q = 1.0 - P_DET
    for L, pm in zip(A_MID, mass):
        if pm < 1e-12:
            continue
        bp = np.unique(np.clip(np.concatenate([s, s - L, s - L + dly[0], s - L + dly[1], edges_m]), 0.0, T_H))
        a, b = bp[:-1], bp[1:]
        mid, half = (a + b) / 2, (b - a) / 2
        wt = _month_weight(w, mid)
        lo = np.searchsorted(s, mid)
        n = np.searchsorted(s, mid + L) - lo
        for i in range(nmax):
            has = n > i
            if not has.any():
                break
            sj = s[np.minimum(lo + i, s.size - 1)]
            pr = q ** i * (1 - q)
            for xg, wg in zip(*_GL2):
                bb = mid + half * xg
                age = sj - bb
                c = np.clip((L - age - dly[0]) / (dly[1] - dly[0]), 0.0, 1.0)
                f = np.where(has, wt * half * wg * pr * c, 0.0)
                num += pm * float(np.sum(f * age))
                den += pm * float(np.sum(f))
    return num / max(den, 1e-300)


# ---------------------------------------------------------------- step R2: the share of alerts that are oil
def chance_rate(w, cols=None):
    c = w["plac"] if cols is None else w["plac"][:, list(cols)]
    return float(c.mean())


def a_hat(W, cols=None, net=True):
    num, den = 0.0, 0.0
    for k in KEYS:
        w = W[k]
        cm = w["conf"]
        c = chance_rate(w, cols) if net else 0.0
        n = cm.sum()
        num += w["match"][cm].sum() - n * c
        den += n * (1 - c)
    return num / den


def ppv(W, k, kind="golden", cols=None):
    w = W[k]
    m = float(w["match"].mean())
    if kind == "golden":
        c = chance_rate(w, cols)
        return float(np.clip((m - c) / (a_hat(W, cols) * (1 - c)), 0.02, 1.0))
    if kind == "flag":            # the unit's probable-oil share: a named ship or a flight's confirmation
        return float((w["match"] | w["conf"]).mean())
    if kind == "matched":         # the probable-polluter share alone
        return m
    if kind == "flights":         # the share of verified alerts the flight confirmed
        return float(w["conf"].sum() / max(w["ver"].sum(), 1))
    if kind == "netted":          # chance netted, every genuine slick assumed to carry its ship
        c = chance_rate(w)
        return float(np.clip((m - c) / (1 - c), 0.02, 1.0))
    if kind == "raw_a":           # the named-ship share over the confirmed alerts' named-ship share, no netting
        return float(np.clip(m / a_hat(W, net=False), 0.02, 1.0))
    raise ValueError(kind)


# ---------------------------------------------------------------- step R3: 2027 transits
def transits_2027(w, kind="golden"):
    tr = w["tr"].astype(float)
    n = tr.size
    t = np.arange(n) / 12.0
    mo = np.arange(n) % 12
    post = (w["mid"] >= TSS_H).astype(float)
    t27 = (np.arange(12) + n) / 12.0
    mo27 = np.arange(12)
    y = np.log(np.maximum(tr, 1.0))
    one, one27 = np.ones(n), np.ones(12)
    cs = [np.cos(2 * np.pi * mo / 12), np.sin(2 * np.pi * mo / 12)]
    cs27 = [np.cos(2 * np.pi * mo27 / 12), np.sin(2 * np.pi * mo27 / 12)]

    def fit(cols, cols27):
        X = np.stack(cols, 1)
        cf, *_ = np.linalg.lstsq(X, y, rcond=None)
        e = y - X @ cf
        return float(np.sum(np.exp(np.stack(cols27, 1) @ cf)) * np.mean(np.exp(e)))

    if kind == "golden":                       # level, trend, season and the scheme's step, carried to 2027
        return fit([one, t, post] + cs, [one27, t27, one27] + cs27)
    if kind == "dummies":                      # monthly dummies in place of the harmonic season
        D = [(mo == j).astype(float) for j in range(12)]
        D27 = [(mo27 == j).astype(float) for j in range(12)]
        return fit(D + [t, post], D27 + [t27, one27])
    if kind == "post_only":                    # the months since the scheme, with the season and trend fitted before
        pre = post == 0
        X = np.stack([one, t] + cs, 1)
        cf, *_ = np.linalg.lstsq(X[pre], y[pre], rcond=None)
        lvl = y[~pre] - X[~pre][:, 1:] @ cf[1:]
        return float(np.sum(np.exp(lvl.mean() + np.stack([t27] + cs27, 1) @ cf[1:])))
    if kind == "last12":                       # the last twelve months carried with a year's fitted trend growth
        X = np.stack([one, t, post] + cs, 1)
        cf, *_ = np.linalg.lstsq(X, y, rcond=None)
        return float(tr[-12:].sum() * math.exp(cf[1]))
    if kind == "last12_flat":
        return float(tr[-12:].sum())
    if kind == "mean":                         # the short route: the 2021 to 2026 average
        return float(tr.sum() / YEARS)
    raise ValueError(kind)


def truth_2027(k):
    p = SECT[k]
    keep = 1.0 - float(ncdf(math.log(L_MIN / MED_L) / SIG_L))
    return p["prop"] / 1000.0 * (p["tr"] + SHIFT.get(k, 0.0)) * (1 + GROWTH) ** 6.5 * keep


def discharges(W, k, catch, pv, t27):
    w = W[k]
    return w["a_t"].size * pv / catch / w["tr"].sum() * t27


def build():
    W = world()
    F = [f for k in KEYS for f in W[k]["finds"]]
    GS = pad_finds(F)
    GS24 = pad_finds(F, 24.0)
    GS36 = pad_finds(F, 36.0)

    # ---- R1: each kind a lifetime law (form, parameters) ----------------------------------------------------
    th_g, ll_g = fit_life(GS, "lognormal", "eq")
    th_n, _ = fit_life(GS, "lognormal", "life")
    th_nw, _ = fit_life(GS, "weibull", "life")
    th_n24, _ = fit_life(GS24, "lognormal", "life")
    th_w, ll_w = fit_life(GS, "weibull", "eq")
    th_e, ll_e = fit_life(GS, "gamma2", "eq")
    th_w36, _ = fit_life(GS36, "weibull", "eq")
    th_g24, _ = fit_life(GS24, "lognormal", "eq")
    th_g36, _ = fit_life(GS36, "lognormal", "eq")
    th_w24, _ = fit_life(GS24, "weibull", "eq")
    # the honest family beyond lognormal and Weibull: every residual-life form a careful solver fits, each at the
    # full 48-hour log and cut at 36 and 24 hours, admitted if its log-likelihood on the full log sits within ADMIT
    # of the best form's (the exponential and the Erlang-2 are refused by that printed test)
    MORE = {"ll": "loglogistic", "ga": "gamma", "mx": "mix2", "gg": "gengamma"}
    th_more, ll_more = {}, {}
    for tag, form in MORE.items():
        for cut, gs in (("", GS), ("36", GS36), ("24", GS24)):
            th_more[tag + cut], ll = fit_life(gs, form, "eq")
            if form == "mix2":                   # the slow tail a cut log cannot refute: keep the higher likelihood
                th_t, ll_t = fit_mix_tail(gs)
                print("two-exponential mixture, log to %s h: fitted %.2f, slow tail at 1,000 h %.2f (%s)" % (
                    cut or "48", ll, ll_t, "the tail" if ll_t >= ll - 1e-6 else "the fit"))
                if ll_t >= ll - 1e-6:
                    th_more[tag + cut], ll = th_t, ll_t
            if cut == "":
                ll_more[tag] = ll
    th_x, ll_x = fit_life(GS, "exp", "eq")
    best_ll = max([ll_g, ll_w] + list(ll_more.values()))
    adm = {"lognormal": ll_g, "Weibull": ll_w, "log-logistic": ll_more["ll"], "gamma": ll_more["ga"],
           "two-exponential mixture": ll_more["mx"], "generalised gamma": ll_more["gg"],
           "exponential": ll_x, "Erlang-2": ll_e}
    print("residual-life forms on the full log, log-likelihood (admitted within %.0f of the best, %.1f): %s" % (
        ADMIT, best_ll, ", ".join("%s %.1f %s" % (n, v, "admitted" if best_ll - v <= ADMIT else "REFUSED")
                                  for n, v in adm.items())))
    for n in ("log-logistic", "gamma", "two-exponential mixture", "generalised gamma"):
        assert best_ll - adm[n] <= ADMIT, n
    th_lb = (th_n[0] - th_n[1] ** 2, th_n[1])       # the lifetime fit taken as a length-biased lognormal
    gg = np.linspace(0.05, 60, 12000)
    half = float(gg[np.argmin(np.abs(surv("lognormal", th_n, gg) - 0.5))])
    LAW = {"golden": ("lognormal", th_g), "hurried": ("lognormal", th_n), "rigorous": ("weibull", th_nw),
           "cut24": ("lognormal", th_n24), "one_fact": ("lognormal", th_lb), "over": ("lognormal", th_lb),
           "halflife": ("exp", (half / math.log(2),)),
           "v_weibull": ("weibull", th_w), "v_w36": ("weibull", th_w36), "v_24": ("lognormal", th_g24),
           "v_36": ("lognormal", th_g36), "v_w24": ("weibull", th_w24)}
    for tag, form in MORE.items():
        for cut in ("", "36", "24"):
            LAW["v_" + tag + cut] = (form, th_more[tag + cut])
    EL = {n: share_beyond(f, th) for n, (f, th) in LAW.items()}     # the share of counted slicks lasting 12 h+
    CATCH = {n: {k: catch_share(W[k], f, th) for k in KEYS} for n, (f, th) in LAW.items()}
    C_true = {k: catch_share(W[k], "lognormal", (math.log(MED_L), SIG_L)) for k in KEYS}
    V1 = ["golden", "v_weibull", "v_w36", "v_24", "v_36", "v_w24"] + ["v_" + t + c for t in MORE for c in ("", "36", "24")]
    print("tracking-log fits (residual-life law): lognormal loglik %.1f, Weibull %.1f, Erlang-2 %.1f (refused, %.0f "
          "below)" % (ll_g, ll_w, ll_e, ll_g - ll_e))

    # ---- R2 -----------------------------------------------------------------------------------------------
    halves = [tuple(range(0, 10)), tuple(range(10, 20)), tuple(range(5, 15)), tuple(range(0, 20, 2)),
              tuple(range(1, 20, 2)), tuple(range(0, 5)) + tuple(range(15, 20))]
    PPV = {"golden": {k: ppv(W, k) for k in KEYS}}
    for kind in ("flag", "matched", "flights", "netted", "raw_a"):
        PPV[kind] = {k: ppv(W, k, kind) for k in KEYS}
    PPV["hurried"], PPV["one_fact"], PPV["rigorous"], PPV["over"] = (PPV["flag"], PPV["netted"], PPV["flights"],
                                                                     PPV["raw_a"])
    for i, cols in enumerate(halves):
        PPV["v_pl%d" % i] = {k: ppv(W, k, cols=cols) for k in KEYS}
    V2 = ["golden"] + ["v_pl%d" % i for i in range(len(halves))]
    P_true = {k: float(W[k]["a_real"].mean()) for k in KEYS}

    # ---- R3 -----------------------------------------------------------------------------------------------
    TR = {kind: {k: transits_2027(W[k], kind) for k in KEYS}
          for kind in ("golden", "dummies", "post_only", "last12", "last12_flat", "mean")}
    TR["hurried"] = TR["mean"]
    V3 = ["golden", "dummies", "post_only", "last12", "last12_flat"]
    T_true = {k: (SECT[k]["tr"] + SHIFT.get(k, 0.0)) * (1 + GROWTH) ** 6.5 for k in KEYS}

    return dict(W=W, F=F, th_g=th_g, th_n=th_n, th_nw=th_nw, half=half, LAW=LAW, EL=EL, CATCH=CATCH, C_true=C_true,
                V1=V1, PPV=PPV, V2=V2, P_true=P_true, TR=TR, V3=V3, T_true=T_true)


def main():
    B = build()
    W, LAW, EL, CATCH, PPV, TR = B["W"], B["LAW"], B["EL"], B["CATCH"], B["PPV"], B["TR"]
    V1, V2, V3 = B["V1"], B["V2"], B["V3"]

    def comps(a, b, c):
        return {k: (EL[a], CATCH[a][k], PPV[b][k], TR[c][k]) for k in KEYS}

    def tot(cm):
        return {k: discharges(W, k, cm[k][1], cm[k][2], cm[k][3]) for k in KEYS}

    G = comps("golden", "golden", "golden")
    golden = tot(G)
    truth = {k: truth_2027(k) for k in KEYS}
    lat_c = {"S1": comps("hurried", "golden", "golden"), "S2": comps("golden", "hurried", "golden"),
             "S1+S2": comps("hurried", "hurried", "golden")}
    over_c = {"S1": comps("over", "golden", "golden"), "S2": comps("golden", "over", "golden")}
    one_c = {"S1": comps("one_fact", "golden", "golden"), "S2": comps("golden", "one_fact", "golden")}
    rig_c = comps("rigorous", "rigorous", "golden")
    dir_c = comps("hurried", "matched", "last12")
    route_c = {"generous": comps("over", "over", "golden"),
               "calibrated": comps("hurried", "flights", "golden"),
               "hedge": comps("hurried", "matched", "last12"),
               "cutoff": comps("cut24", "netted", "golden")}

    fam_c = []
    for i in range(1, len(V1)):
        fam_c.append(comps(V1[i], "golden", "golden"))
    for i in range(1, len(V2)):
        fam_c.append(comps("golden", V2[i], "golden"))
    for i in range(1, len(V3)):
        fam_c.append(comps("golden", "golden", V3[i]))
    for i in range(6):
        fam_c.append(comps(V1[(i % (len(V1) - 1)) + 1], V2[(i * 2 % (len(V2) - 1)) + 1], V3[(i % (len(V3) - 1)) + 1]))
    fam_t = [tot(f) for f in fam_c]

    # the falsification check: the mean age at first report (hours since the named ship passed) of the alerts a
    # flight confirmed and a ship was named for; a named ship is the slick's own (age from the lifetime law through
    # the radar schedule) or a chance one (its passage offset as the shifted-date runs record theirs)
    sel = {k: W[k]["conf"] & W[k]["match"] for k in KEYS}
    obs_ages = np.concatenate([(W[k]["a_t"] - W[k]["pas"])[sel[k]] for k in KEYS])
    fal_truth = float(obs_ages.mean())
    ah = a_hat(W)
    wts = {k: float(sel[k].sum()) for k in KEYS}

    chance_off = float(np.concatenate([W[k]["plac_off"][W[k]["plac"]] for k in KEYS]).mean())
    dl = np.concatenate([W[k]["delay"][W[k]["ver"]] for k in KEYS])
    dly = (float(dl.min()), float(dl.max()))      # the flights' delays after the scene, as the sheets record them

    def age_pred(name):
        f, th = LAW[name] if isinstance(name, str) else name
        num = 0.0
        for k in KEYS:
            c = chance_rate(W[k])
            p_own = ah / (ah + (1 - ah) * c)
            num += wts[k] * (p_own * age_check(W[k], f, th, dly) + (1 - p_own) * chance_off)
        return num / sum(wts.values())

    fal_g = age_pred("golden")
    fal_nochance = sum(wts[k] * age_check(W[k], *LAW["golden"], dly) for k in KEYS) / sum(wts.values())
    fal_nosurv = sum(wts[k] * (ah / (ah + (1 - ah) * chance_rate(W[k])) * age_check(W[k], *LAW["golden"], (-1e6, -1e6 + 1e-9))
                              + (1 - ah / (ah + (1 - ah) * chance_rate(W[k]))) * chance_off) for k in KEYS) / sum(wts.values())
    fal_r = {"the re-sightings read as lifetimes": age_pred("hurried"),
             "an interval-censored Weibull lifetime": age_pred("rigorous"),
             "the re-sightings read as lifetimes inside 24 hours": age_pred("cut24")}
    print("falsification, the length-biased lognormal shift (the over side): %.2f h" % age_pred("one_fact"))

    direct, rig = tot(dir_c), tot(rig_c)
    members = {}
    for k in KEYS:
        members[NAMES[k]] = {"lines": LINES, "truth": round(truth[k], 3), "golden": round(golden[k], 3),
                             "family": [round(f[k], 3) for f in fam_t],
                             "routes": {"direct": round(direct[k], 3), "rigorous": round(rig[k], 3)}}

    def nm(d):
        return {NAMES[k]: round(v, 3) for k, v in d.items()}

    lattice = {key: nm(tot(c)) for key, c in lat_c.items()}

    FIG = [("F1", "R1", "BR", 0, "share of discharges whose slick lasts 12 hours or more"),
           ("F2", "R1", "GL", 1, "share of Glasson Outer's discharges the radar reported"),
           ("F3", "R2", "AV", 2, "share of Avon Lane's alerts that were genuine oil"),
           ("F4", "R2", "BR", 2, "share of Brannock Deep's alerts that were genuine oil"),
           ("F5", "R3", "CA", 3, "2027 transits, Carrick Inshore"),
           ("F6", "R3", "DU", 3, "2027 transits, Dunmore Lane")]
    figures = []
    for fid, step, k, j, title in FIG:
        fam = [f[k][j] for f in fam_c]
        g = G[k][j]
        lo, hi = min(fam + [g]), max(fam + [g])
        room = corelib.BAND_ROOM * (hi - lo)
        band = [min(lo - room, g * (1 - corelib.BAND_FLOOR)), max(hi + room, g * (1 + corelib.BAND_FLOOR))]
        if fid in QUAD_ROOM:      # a solver's own quadrature over births (random times, an hour's grid or finer)
            band = [min(band[0], g * (1 - QUAD_ROOM[fid])), max(band[1], g * (1 + QUAD_ROOM[fid]))]
        f = {"id": fid, "step": step, "title": title, "golden": round(g, 4), "family": [round(v, 4) for v in fam],
             "band": [round(band[0], 4), round(band[1], 4)],
             "lattice": {key: round(c[k][j], 4) for key, c in lat_c.items()},
             "routes": {"rigorous": round(rig_c[k][j], 4)}}
        for name, c in route_c.items():
            f["routes"][name] = round(c[k][j], 4)
        figures.append(f)

    def own(cm, step):
        return {fid: round(cm[k][j], 4) for (fid, st, k, j, _t) in FIG if st == step}

    rr = {name: nm(tot(c)) for name, c in route_c.items()}
    for lab, a, b in (("24 h window and the half-life", "halflife", "netted"),):
        rr["cutoff:%s" % lab] = nm(tot(comps(a, b, "golden")))
    for lab, b in (("flag share", "flag"), ("flights' share", "flights")):
        rr["hedge:%s" % lab] = nm(tot(comps("hurried", b, "last12")))
    rr["calibrated:Weibull lifetime"] = nm(tot(comps("rigorous", "flights", "golden")))

    stumps = {
        "S1": {"axis": "when", "opens": NAMES["GL"],
               "said_out_loud": "a patrol finds the slicks that last, and the tracking log times only what is left of "
                                "each, so the re-sighting curve is not the lifetime curve",
               "steps_left": 4, "precedents": ["L14", "L124", "L28"],
               "sides": {"over": nm(tot(over_c["S1"]))},
               "one_fact_shortcut": {"members": nm(tot(one_c["S1"])), "figures": own(one_c["S1"], "R1")}},
        "S2": {"axis": "against", "opens": NAMES["BR"],
               "said_out_loud": "a named ship is not proof of oil in a busy lane and a missing one is not proof of a "
                                "look-alike anywhere",
               "steps_left": 4, "precedents": ["L71", "L47", "L28"],
               "sides": {"over": nm(tot(over_c["S2"]))},
               "one_fact_shortcut": {"members": nm(tot(one_c["S2"])), "figures": own(one_c["S2"], "R2")}},
    }
    spec = {"task": "task33", "rubric": "v6", "call": "lines", "profile": "each", "members": members,
            "stumps": stumps, "lattice": lattice,
            "steps": {"R1": {"title": "how long a slick lasts and the share the radar reported", "stumps": ["S1"],
                             "share": 27.5},
                      "R2": {"title": "the share of alerts that are genuine oil", "stumps": ["S2"], "share": 27.5},
                      "R3": {"title": "the 2027 transits after the traffic scheme", "stumps": [], "share": 20.0}},
            "figures": [{a: b for a, b in f.items() if a != "title"} for f in figures],
            "falsification": {"check": "the mean age at first report (hours since the named ship passed) of the "
                                       "alerts a flight confirmed and a ship was named for, against each lifetime "
                                       "law's prediction through the radar schedule, chance ships at the shifted-date "
                                       "runs' own passage offsets",
                              "observes_target": False, "truth": round(fal_truth, 3), "golden": round(fal_g, 3),
                              "rivals": {a: round(b, 3) for a, b in fal_r.items()}},
            "run_routes": rr}

    # ---- report -----------------------------------------------------------------------------------------------
    print("tracking log: %d finds; lifetime golden lognormal (%.3f, %.3f); read as lifetime (%.3f, %.3f); "
          "re-sighting half-life %.2f h" % (len(B["F"]), B["th_g"][0], B["th_g"][1], B["th_n"][0], B["th_n"][1],
                                           B["half"]))
    print("share of counted slicks lasting 12 h or more: world %.3f; " % share_beyond("lognormal", (math.log(MED_L), SIG_L)) +
          ", ".join("%s %.3f" % (v, EL[v]) for v in V1 + ["hurried", "rigorous", "over", "halflife", "cut24"]))
    print("attribution rate from the confirmed alerts %.3f (world %.2f)" % (a_hat(W), A_TRUE))
    hdr = ("sector", "Ctrue", "Cg", "Cn", "Ptrue", "Pg", "Pflag", "Pfl", "Tg", "Tmean", "Ttrue", "alerts", "truth",
           "golden", "S1", "S2", "reflex", "spread", "near/sp")
    print("%-16s" % hdr[0] + " ".join("%7s" % h for h in hdr[1:]))
    for k in KEYS:
        sp = max(abs(f[k] - golden[k]) for f in fam_t)
        near = min(abs(golden[k] - l) for l in LINES)
        print("%-16s" % NAMES[k] + " ".join("%7.3f" % x for x in (
            B["C_true"][k], CATCH["golden"][k], CATCH["hurried"][k], B["P_true"][k], PPV["golden"][k],
            PPV["flag"][k], PPV["flights"][k])) + " " +
            " ".join("%7.0f" % x for x in (TR["golden"][k], TR["mean"][k], B["T_true"][k], W[k]["a_t"].size)) + " " +
            " ".join("%7.1f" % x for x in (truth[k], golden[k], lattice["S1"][NAMES[k]], lattice["S2"][NAMES[k]],
                                           lattice["S1+S2"][NAMES[k]], sp, near / max(sp, 1e-9))))
    for s in ("S1", "S2"):
        print("over %s: %s" % (s, nm(tot(over_c[s]))))
        print("one-fact %s: %s" % (s, nm(tot(one_c[s]))))
    print("direct: %s" % nm(direct))
    print("rigorous: %s" % nm(rig))
    print("figures:")
    for f in figures:
        s = {"R1": "S1", "R2": "S2"}.get(f["step"])
        print("  %s %-52s golden %.4g band %.4g to %.4g | own stump lost %s | %s" % (
            f["id"], f["title"], f["golden"], f["band"][0], f["band"][1],
            ("%.4g" % f["lattice"][s]) if s else "-", ", ".join("%s %.4g" % kv for kv in f["routes"].items())))
    print("step R3 short route (the 2021 to 2026 average): Carrick %.0f, Dunmore %.0f" % (TR["mean"]["CA"],
                                                                                         TR["mean"]["DU"]))
    print("run routes:")
    for k, v in sorted(rr.items()):
        print("  %-34s %s" % (k, ", ".join("%s %.1f" % (a[:6], b) for a, b in v.items())))
    print("falsification: observed %.2f h (n %d); golden %.2f; rivals %s; chance-ship offset from the shifted-date "
          "runs %.2f h" % (fal_truth, obs_ages.size, fal_g, {a: round(b, 2) for a, b in fal_r.items()}, chance_off))
    print("falsification method: flights %.2f to %.2f h after the scene (the sheets' own range); the world's law %.2f; "
          "the honest family %s; without the flight's survival %.2f; without chance names %.2f" % (
              dly[0], dly[1], age_pred(("lognormal", (math.log(MED_L), SIG_L))),
              {v: round(age_pred(v), 2) for v in ("v_weibull", "v_ll", "v_ga", "v_mx", "v_gg")},
              fal_nosurv, fal_nochance))
    print()
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
