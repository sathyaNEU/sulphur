#!/usr/bin/env python3
"""task33 architecture 5: the coastguard contractor's 2027 aerial patrol tier for each of seven sea sectors, set from
the genuine oil discharges (slicks visible an hour or more) each sector is expected to see in 2027 (under 75: radar
only with aircraft on alert; 75 to 150: a weekly patrol; over 150: a daily patrol).

The observation process. Ships pump oily waste overboard; most of it after dark, in the hours after the evening
satellite pass, when no aircraft is up and the next radar look is half a day away. No record holds a discharge:
  - the satellite radar reports a slick only while it lasts and only in a moderate wind, at scenes that come at dawn
    and dusk on most days and at other hours from the commercial satellites; each dark feature at its first report is
    an alert, real oil or a look-alike;
  - the surveillance aircraft (side-looking radar, flown round the clock at random hours) finds the slicks alive when
    it passes, re-sights each find while on station and re-checks it on the next sorties for 48 hours (the tracking
    log; its looks fall at gaps that do not depend on the hour, so the residual-life law holds for the pooled finds);
  - the matching desk names the ship whose AIS track the back-track along the drift meets (its passage time on the
    actual date; the same run at twenty shifted dates); a dark ship is never named and a chance ship sometimes is;
  - verification flights go out to a share of alerts, far more often when the desk has named a ship;
  - AIS counts each lane's transits a month; from July 2025 the inshore northbound through traffic has been moving,
    month by month, to the new offshore lane of the traffic separation scheme.

The estimand: each sector's counted genuine discharges in 2027 =
    alerts x genuine share x P(life >= 1 h) / catch of all slicks   (the record's counted discharges)
    / the record's transits x the 2027 transits.

Step R1 (hard, S1, what): the share of each sector's discharges the radar reported. The named ships' passage hours
  are the hours of the discharges the radar caught, and an evening discharge waits ten hours for the dawn pass, so
  the caught ones over-represent the hours just before a pass; the hours the record shows look like the hours ships
  discharge at any time of day. The clock is each caught hour weighted by the inverse of the catch at that hour
  (the lifetime law from the tracking log and the sector's own scene schedule), and the catch is that clock's.
Step R2 (hard, S2, who): the share of each sector's alerts that were genuine discharges. Chance names are netted with
  the shifted-date runs; the rate at which a genuine slick's own ship is named comes from the slicks a flight found,
  but flights go mostly to named alerts, so the found slicks are weighted by the inverse of their tasking rate.
Step R3 (hard, S3, when): each sector's 2027 transits. The scheme's move is still going on: the northbound through
  flow is one stream split between two lanes, the split's path fitted and carried to 2027; a level step averages the
  first eighteen months of the move.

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
NMON = YEARS * 12
MONTH_H = T_H / NMON
TSS_M = 54                                  # the scheme from 1 July 2025: month index 54 (January 2021 is 0)
WIN = (2.5, 11.0)                           # wind window for a slick on radar (m/s), the service's handbook
P_DET = 0.85                                # chance a live slick in a usable scene is reported (the handbook)
P_SEE = 0.90                                # the aircraft's chance of seeing a live slick on its track
A_TRUE = 0.55                               # chance a genuine slick's own ship is named (AIS on and tracked)
N_PLAC = 20                                 # the shifted-date runs: -10 to -1 and +1 to +10 days
GAP_MAX = 48.0                              # the tracking log follows a find for 48 hours
GROWTH = 0.025                              # traffic growth a year
LINES = [75.0, 150.0]
MED_L, SIG_L = 6.0, 0.70                    # slick lifetime: median 6 h, log-spread 0.7
L_MIN = 1.0                                 # a discharge counts when its slick lasts an hour or more (the policy)
DAWN, DUSK = 6.08, 17.92                    # the radar constellation's passes, hours UTC
CLOCK = dict(w=0.80, mu=19.9, sd=1.5)       # discharges: a share w in a bump after dark (centre, spread in hours)
NORTH = 0.60                                # Carrick Inshore's northbound through share: the traffic the scheme moves
ADOPT = dict(mid=10.0, tau=4.0)             # the move: months after July 2025 to half the flow, and its pace (months)
ADMIT = 7.0                                 # a lifetime form enters the battery within this AIC of the best

# sector: transits a year before the scheme, discharges per 1,000 transits, mean wind (m/s), dawn and dusk pass
# chance a day, commercial scenes a day, look-alikes per usable scene, chance-name rate, verification tasking rate
# when a ship is named and when none is, patrol sorties a week
SECT = {
    "AV": dict(tr=24800, prop=6.6, wind=6.8, pd=0.52, pk=0.52, com=0.05, look=0.060, chance=0.15, t1=0.55, t0=0.18, pat=7.0),
    "BR": dict(tr=6000, prop=17.0, wind=7.4, pd=0.48, pk=0.48, com=0.04, look=0.026, chance=0.05, t1=0.57, t0=0.19, pat=5.0),
    "CA": dict(tr=17200, prop=7.4, wind=6.8, pd=0.52, pk=0.52, com=0.05, look=0.050, chance=0.13, t1=0.55, t0=0.18, pat=7.0),
    "DU": dict(tr=6500, prop=4.4, wind=7.2, pd=0.50, pk=0.50, com=0.05, look=0.020, chance=0.08, t1=0.55, t0=0.18, pat=6.0),
    "EL": dict(tr=9200, prop=50.0, wind=7.8, pd=0.48, pk=0.48, com=0.04, look=0.030, chance=0.08, t1=0.57, t0=0.19, pat=6.0),
    "FE": dict(tr=3600, prop=15.0, wind=7.0, pd=0.46, pk=0.46, com=0.04, look=0.022, chance=0.04, t1=0.60, t0=0.20, pat=5.0),
    "GL": dict(tr=6800, prop=23.6, wind=7.6, pd=0.48, pk=0.48, com=0.04, look=0.032, chance=0.06, t1=0.57, t0=0.19, pat=5.0),
}
KEYS = list(SECT)
NAMES = {"AV": "Avon Lane", "BR": "Brannock Deep", "CA": "Carrick Inshore", "DU": "Dunmore Lane",
         "EL": "Ellery Bank", "FE": "Fenwick Shoal", "GL": "Glasson Outer"}
MONTHS = np.arange(NMON)
SEASON = 1 + 0.12 * np.cos(2 * np.pi * (MONTHS % 12 - 6.5) / 12)
M27 = np.arange(NMON, NMON + 12)
SEASON27 = 1 + 0.12 * np.cos(2 * np.pi * (M27 % 12 - 6.5) / 12)


def rng(*k):
    return np.random.default_rng([SEED] + [zlib.crc32(str(x).encode()) for x in k])


def ncdf(x):
    x = np.asarray(x, dtype=float)
    t = 1.0 / (1.0 + 0.2316419 * np.abs(x))
    poly = t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))))
    p = 1.0 - np.exp(-0.5 * x * x) / math.sqrt(2 * math.pi) * poly
    return np.where(x >= 0, p, 1.0 - p)


def gammaq(a, x):
    """Regularized upper incomplete gamma Q(a, x), numpy only."""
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


# ---------------------------------------------------------------- lifetime laws
def surv(form, th, g):
    g = np.maximum(np.asarray(g, dtype=float), 1e-9)
    if form == "lognormal":
        return 1.0 - ncdf((np.log(g) - th[0]) / th[1])
    if form == "weibull":
        return np.exp(-(g / th[1]) ** th[0])
    if form == "loglogistic":                 # (scale, shape)
        return 1.0 / (1.0 + (g / th[0]) ** th[1])
    if form == "gamma":                       # (shape, scale)
        return gammaq(th[0], g / th[1])
    if form == "exp":
        return np.exp(-g / th[0])
    raise ValueError(form)


def mean_life(form, th):
    if form == "lognormal":
        return math.exp(th[0] + th[1] ** 2 / 2)
    if form == "weibull":
        return th[1] * math.gamma(1 + 1 / th[0])
    if form == "loglogistic":
        b = math.pi / th[1]
        return th[0] * b / math.sin(b)
    if form == "gamma":
        return th[0] * th[1]
    if form == "exp":
        return th[0]
    raise ValueError(form)


_GRID = np.linspace(0, 600, 12001)


def surv_eq(form, th, g):
    """Remaining life of a slick found alive at a random time: S_eq(g) = int_g^inf S(u) du / E[L]."""
    g = np.maximum(np.asarray(g, dtype=float), 1e-9)
    m = mean_life(form, th)
    if form == "lognormal":
        mu, s = th
        return np.clip(ncdf((mu + s * s - np.log(g)) / s) - g / m * (1.0 - ncdf((np.log(g) - mu) / s)), 0, 1)
    if form == "exp":
        return np.exp(-g / th[0])
    if form == "gamma":
        x = g / th[1]
        return np.clip(gammaq(th[0] + 1, x) - x / th[0] * gammaq(th[0], x), 0, 1)
    sg = surv(form, th, _GRID)
    cum = np.concatenate([[0], np.cumsum((sg[1:] + sg[:-1]) / 2 * np.diff(_GRID))])
    return np.clip(1.0 - np.interp(g, _GRID, cum) / m, 0, 1)


def clock_pdf(h):
    h = np.asarray(h, dtype=float)
    d = (h - CLOCK["mu"] + 12) % 24 - 12
    bump = np.exp(-0.5 * (d / CLOCK["sd"]) ** 2) / (CLOCK["sd"] * math.sqrt(2 * math.pi))
    return CLOCK["w"] * bump + (1 - CLOCK["w"]) / 24.0


def clock_draw(r, n):
    u = r.random(n) < CLOCK["w"]
    return np.where(u, (CLOCK["mu"] + CLOCK["sd"] * r.standard_normal(n)) % 24, r.uniform(0, 24, n))


def adopt(m):
    """Share of the inshore northbound through traffic on the new offshore lane in month m (July 2025 is 54)."""
    x = np.asarray(m, dtype=float) - TSS_M + 0.5
    return np.where(x > 0, 1.0 / (1.0 + np.exp(-(x - ADOPT["mid"]) / ADOPT["tau"])), 0.0)


def lanes_mean(k, m):
    """Expected transits a month by lane code."""
    m = np.asarray(m)
    season = 1 + 0.12 * np.cos(2 * np.pi * (m % 12 - 6.5) / 12)
    base = SECT[k]["tr"] / 12.0 * season * (1 + GROWTH) ** (m / 12.0)
    if k == "CA":
        return {"CRK-S": base * (1 - NORTH), "CRK-N": base * NORTH * (1 - adopt(m))}
    if k == "DU":
        moved = SECT["CA"]["tr"] / 12.0 * season * (1 + GROWTH) ** (m / 12.0) * NORTH * adopt(m)
        return {"DML": base, "DML-NI": moved}
    return {k: base}


# ---------------------------------------------------------------- the world
def world():
    W = {}
    for k in KEYS:
        p = SECT[k]
        r = rng("world", k)
        days = np.arange(DAYS)
        dd = days[r.random(DAYS) < p["pd"]]
        dk = days[r.random(DAYS) < p["pk"]]
        sc_d = dd * 24 + DAWN + 0.06 * r.standard_normal(dd.size)
        sc_k = dk * 24 + DUSK + 0.06 * r.standard_normal(dk.size)
        sc_c = r.uniform(0, T_H, r.poisson(p["com"] * DAYS))
        sc = np.concatenate([sc_d, sc_k, sc_c])
        kind = np.concatenate([np.zeros(sc_d.size, int), np.ones(sc_k.size, int), np.full(sc_c.size, 2)])
        o = np.argsort(sc)
        sc, kind = sc[o], kind[o]
        wind = p["wind"] / 0.886 * np.sqrt(-np.log(1 - r.random(sc.size)))
        ok = (wind >= WIN[0]) & (wind <= WIN[1])
        lanes = lanes_mean(k, MONTHS)
        lane_tr = {ln: r.poisson(mu) for ln, mu in lanes.items()}
        tr = sum(lane_tr.values())
        nd = r.poisson(p["prop"] / 1000.0 * tr)
        mon = np.repeat(MONTHS, nd)
        d0 = np.floor(mon * MONTH_H / 24)
        d1 = np.floor((mon + 1) * MONTH_H / 24)
        births = np.floor(r.uniform(d0, d1)) * 24 + clock_draw(r, mon.size)
        life = np.exp(math.log(MED_L) + SIG_L * r.standard_normal(births.size))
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
        la_n = r.poisson(p["look"] * np.where(wind < 4.0, 2.5, 1.0) * ok)
        la_t = np.repeat(sc, la_n)
        a_t = np.concatenate([first[det], la_t])
        n_a = a_t.size
        a_real = np.concatenate([np.ones(det.sum(), bool), np.zeros(la_t.size, bool)])
        a_birth = np.concatenate([births[det], np.full(la_t.size, np.nan)])
        a_life = np.concatenate([life[det], np.full(la_t.size, np.nan)])
        own = a_real & (r.random(n_a) < A_TRUE)
        chance = r.random(n_a) < p["chance"]
        named = own | chance
        off0 = r.uniform(0, 12, n_a)
        pas = np.where(own, np.nan_to_num(a_birth), a_t - off0)
        plac = r.random((n_a, N_PLAC)) < p["chance"]
        plac_off = r.uniform(0, 12, (n_a, N_PLAC))
        tasked = r.random(n_a) < np.where(named, p["t1"], p["t0"])
        delay = r.uniform(1.0, 4.0, n_a)
        oil = tasked & a_real & (np.nan_to_num(a_birth + a_life - a_t) > delay) & (r.random(n_a) < 0.95)
        # surveillance sorties round the clock; each finds the slicks alive then; the tracking log follows each find
        npat = r.poisson(p["pat"] * YEARS * 52)
        pt = np.sort(r.uniform(0, T_H, npat))
        F = []
        for n_, t in enumerate(pt):
            live = np.where((births <= t) & (births + life > t))[0]
            live = live[r.random(live.size) < P_SEE]
            if not live.size:
                continue
            later = pt[n_ + 1:np.searchsorted(pt, t + GAP_MAX, side="right")] - t   # the next sorties' re-checks
            for i in live:
                back = np.cumsum(r.uniform(0.4, 1.1, r.integers(2, 6)))      # the aircraft's own re-sightings on station
                g = np.concatenate([back, later])
                seen = (births[i] + life[i] > t + g) & (r.random(g.size) < P_SEE)
                F.append((g, seen))
        W[k] = dict(sc=sc, kind=kind, ok=ok, wind=wind, lane_tr=lane_tr, tr=tr, births=births, life=life, nd=nd,
                    a_t=a_t, a_real=a_real, a_birth=a_birth, a_life=a_life, own=own, named=named, pas=pas,
                    plac=plac, plac_off=plac_off, tasked=tasked, delay=delay, oil=oil, finds=F)
    return W


# ---------------------------------------------------------------- the lifetime law (the tracking log; a reflex)
def pad_finds(F, gmax=GAP_MAX):
    rows = []
    for g, seen in F:
        keep = g <= gmax
        gg, ss = g[keep], seen[keep]
        o = np.argsort(gg, kind="stable")
        rows.append((gg[o], ss[o], np.full(gg.size, P_SEE)))
    M = max(len(x[0]) for x in rows)
    G = np.full((len(rows), M), np.inf)
    S = np.zeros((len(rows), M), bool)
    P = np.ones((len(rows), M))
    for i, (g, s, pp) in enumerate(rows):
        G[i, :g.size] = g
        S[i, :g.size] = s
        P[i, :g.size] = pp
    return G, S, P


def track_loglik(GS, form, th):
    G, S, P = GS
    n, M = G.shape
    fin = np.isfinite(G)
    sv = np.zeros((n, M + 2))
    sv[:, 0] = 1.0
    sv[:, 1:M + 1] = np.where(fin, surv_eq(form, th, np.where(fin, G, 1.0)), 0.0)
    later_seen = np.flip(np.cumsum(np.flip(S, 1), 1), 1) > 0
    tot = np.zeros(n)
    fac = np.ones(n)
    for i in range(M + 1):
        pr = np.maximum(sv[:, i] - sv[:, i + 1], 0.0)
        nolater = ~later_seen[:, i] if i < M else np.ones(n, bool)
        tot += np.where(nolater, pr * fac, 0.0)
        if i < M:
            fac = fac * np.where(fin[:, i], np.where(S[:, i], P[:, i], 1 - P[:, i]), 1.0)
    return float(np.sum(np.log(np.maximum(tot, 1e-300))))


_START = {
    "lognormal": [(mu, s) for mu in np.linspace(0.2, 3.4, 17) for s in np.linspace(0.5, 2.3, 10)],
    "weibull": [(kk, lam) for kk in np.linspace(0.4, 2.0, 9) for lam in np.geomspace(1, 40, 14)],
    "loglogistic": [(al, be) for al in np.geomspace(0.5, 30, 14) for be in np.linspace(1.1, 4.0, 12)],
    "gamma": [(kk, sc) for kk in np.geomspace(0.05, 4.0, 12) for sc in np.geomspace(0.5, 200, 14)],
    "exp": [(lam,) for lam in np.geomspace(0.5, 40, 30)],
}
_BOUNDS = {"lognormal": [(None, None), (0.05, None)], "weibull": [(0.05, None), (0.05, None)],
           "loglogistic": [(0.05, None), (1.02, None)], "gamma": [(1e-3, None), (0.05, None)], "exp": [(0.05, None)]}


def fit_life(GS, form):
    grid = _START[form]
    bnd = _BOUNDS[form]
    vals = [track_loglik(GS, form, th) for th in grid]
    best = list(grid[int(np.argmax(vals))])
    cur = max(vals)
    step = [0.1 * abs(x) + 0.05 for x in best]
    for _ in range(300):
        moved = False
        for d in range(len(best)):
            for sgn in (1, -1):
                trial = list(best)
                trial[d] += sgn * step[d]
                lo, hi = bnd[d]
                if (lo is not None and trial[d] <= lo) or (hi is not None and trial[d] >= hi):
                    continue
                v = track_loglik(GS, form, tuple(trial))
                if v > cur + 1e-10:
                    best, cur, moved = trial, v, True
        if not moved:
            step = [x / 2 for x in step]
            if max(step) < 1e-5:
                break
    return tuple(best), cur


# lifetimes on a log grid with an edge at the one-hour rule
L_EDGES = np.concatenate([np.exp(np.linspace(math.log(0.02), 0.0, 41)),
                          np.exp(np.linspace(0.0, math.log(1500.0), 161))[1:]])
L_MID = np.sqrt(L_EDGES[1:] * L_EDGES[:-1])
COUNTED = L_MID >= L_MIN
NSUB = 4                                     # birth points per clock hour
NJ = 24 * NSUB
SUB_H = (np.arange(NJ) + 0.5) / NSUB


def law_mass(form, th):
    F = 1.0 - surv(form, th, L_EDGES)
    m = np.diff(F)
    m[0] += F[0]
    m[-1] += 1.0 - F[-1]
    return m


def tables(w):
    """R[j, i]: the share of births at clock point j with lifetime L_MID[i] the radar reported, over the record's days
    weighted by each month's recorded transits; A[j, i]: the same weighted by the age at the first report."""
    s = w["sc"][w["ok"]]
    days = np.arange(DAYS)
    mon = np.minimum((days * 24 / MONTH_H).astype(int), NMON - 1)
    wt = w["tr"].astype(float)[mon]
    wt = wt / wt.sum()
    R = np.zeros((NJ, L_MID.size))
    A = np.zeros((NJ, L_MID.size))
    q = 1.0 - P_DET
    for j in range(NJ):
        t = days * 24 + SUB_H[j]
        n0 = np.searchsorted(s, t)
        n = np.searchsorted(s, t[:, None] + L_MID[None, :]) - n0[:, None]
        R[j] = wt @ (1 - q ** n)
        age = np.zeros((DAYS, L_MID.size))
        for i in range(8):
            sj = s[np.minimum(n0 + i, s.size - 1)] - t
            age += np.where(n > i, P_DET * q ** i * sj[:, None], 0.0)
        A[j] = wt @ age
    return R, A


def catch(R, f, mass, counted):
    f = np.asarray(f, dtype=float) / np.sum(f)
    mm = np.where(COUNTED, mass, 0.0) if counted else mass
    return float(f @ R @ mm / mm.sum())


def mean_age(R, A, f, mass):
    f = np.asarray(f, dtype=float) / np.sum(f)
    return float(f @ A @ mass / (f @ R @ mass))


# ---------------------------------------------------------------- step R1: the discharge clock and the catch
def netted_hours(w, cols=None):
    """Each sector's named-ship passage hours on the actual date (NJ bins), less the chance names the shifted-date
    runs give, scaled to the alerts that carry no own ship."""
    plac = w["plac"] if cols is None else w["plac"][:, list(cols)]
    off = w["plac_off"] if cols is None else w["plac_off"][:, list(cols)]
    N = w["a_t"].size
    fr = float(plac.mean())
    own_n = (w["named"].sum() - N * fr) / (1 - fr)
    H0 = np.bincount(np.floor((w["pas"][w["named"]] % 24) * NSUB).astype(int) % NJ, minlength=NJ).astype(float)
    hp = ((w["a_t"][:, None] - off) % 24)[plac]
    q = np.bincount(np.floor(hp * NSUB).astype(int) % NJ, minlength=NJ).astype(float)
    q = q / q.sum()
    return H0 - (N - own_n) * fr * q, own_n


def to_bins(x, width):
    """Pool NJ sub-bins into clock bins of `width` hours and spread each bin evenly back over its sub-bins."""
    k = width * NSUB
    return np.repeat(x.reshape(-1, k).sum(1), k) / k


def clock(W, T, mass, kind="golden", width=1, cols=None):
    """A discharge clock over the NJ clock points."""
    if kind == "uniform":
        return np.ones(NJ)
    num = np.zeros(NJ)
    for k in KEYS:
        net, _ = netted_hours(W[k], cols)
        mm = np.where(COUNTED, mass, 0.0)          # the catch of the discharges that count, hour by hour
        cb = to_bins(T[k][0] @ mm / mm.sum(), width)
        nb = to_bins(net, width)
        if kind == "golden":                   # each caught hour weighted by the inverse of the catch at that hour
            num += nb / cb
        elif kind == "detected":               # the caught hours read as the hours of discharges
            num += nb
        elif kind == "over":                   # the inverse weighting applied twice
            num += nb / cb ** 2
        else:
            raise ValueError(kind)
    return np.maximum(num, 0.0) + 1e-12


# ---------------------------------------------------------------- step R2: the genuine share
def chance_rate(w, cols=None):
    c = w["plac"] if cols is None else w["plac"][:, list(cols)]
    return float(c.mean())


def a_hat(W, kind="golden", cols=None):
    """The chance a genuine slick's own ship is named, from the slicks a flight found, chance names netted."""
    if kind == "one":
        return 1.0
    pooled = {}
    if kind == "pooled":
        nm = np.concatenate([W[k]["named"] for k in KEYS])
        tk = np.concatenate([W[k]["tasked"] for k in KEYS])
        pooled = {True: tk[nm].mean(), False: tk[~nm].mean()}
    num = den = 0.0
    for k in KEYS:
        w = W[k]
        c = chance_rate(w, cols)
        cf = w["oil"]
        if kind in ("golden", "over"):
            t1, t0 = w["tasked"][w["named"]].mean(), w["tasked"][~w["named"]].mean()
        elif kind == "pooled":
            t1, t0 = pooled[True], pooled[False]
        else:                                  # "confirmed": the found slicks taken as they come
            t1 = t0 = 1.0
        wt = np.where(w["named"], 1.0 / t1, 1.0 / t0)
        if kind == "over":
            wt = wt ** 2
        num += float(np.sum(wt * (w["named"] & cf))) - c * float(np.sum(wt * cf))
        den += (1 - c) * float(np.sum(wt * cf))
    return num / den


def share(W, k, a, cols=None):
    w = W[k]
    m = float(w["named"].mean())
    c = chance_rate(w, cols)
    return float(np.clip((m - c) / (a * (1 - c)), 0.02, 1.0))


def flights_share(w):
    return float(w["oil"].sum() / max(w["tasked"].sum(), 1))


# ---------------------------------------------------------------- step R3: the 2027 transits
def _season_cols(m, kind):
    if kind == "dummies":
        return [(m % 12 == j).astype(float) for j in range(12)]
    return [np.ones(m.size), np.cos(2 * np.pi * m / 12), np.sin(2 * np.pi * m / 12),
            np.cos(4 * np.pi * m / 12), np.sin(4 * np.pi * m / 12)]


def loglin(y, months, extra=None, extra27=None, season="harmonic", fit_months=None):
    """log transits on season and trend (and extra columns), the fitted months summed over 2027."""
    m = np.asarray(months)
    X = np.stack(_season_cols(m, season) + [m / 12.0] + (extra or []), 1)
    X27 = np.stack(_season_cols(M27, season) + [M27 / 12.0] + (extra27 or []), 1)
    sel = np.ones(m.size, bool) if fit_months is None else fit_months
    yy = np.log(np.maximum(y, 1.0))
    cf, *_ = np.linalg.lstsq(X[sel], yy[sel], rcond=None)
    e = yy[sel] - X[sel] @ cf
    return np.exp(X27 @ cf) * float(np.mean(np.exp(e)))


def split_path(share_obs, months, form="logistic"):
    """The new lane's share of the northbound through flow, fitted on the months since the scheme and read for 2027."""
    x = months - TSS_M + 0.5
    y = np.clip(share_obs, 1e-3, 1 - 1e-3)
    if form == "logistic":
        z = np.log(y / (1 - y))
    elif form == "gompertz":
        z = -np.log(-np.log(y))
    elif form == "cloglog":
        z = np.log(-np.log(1 - y))
    else:
        raise ValueError(form)
    cf = np.polyfit(x, z, 1)
    x27 = M27 - TSS_M + 0.5
    z27 = np.polyval(cf, x27)
    if form == "logistic":
        return 1 / (1 + np.exp(-z27))
    if form == "gompertz":
        return np.exp(-np.exp(-z27))
    return 1 - np.exp(-np.exp(z27))


def transits_2027(W, kind="golden", season="harmonic", form="logistic", window=None):
    """Every sector's 2027 transits."""
    out = {}
    post = MONTHS >= TSS_M
    for k in KEYS:
        lt = W[k]["lane_tr"]
        tot = sum(lt.values()).astype(float)
        if k not in ("CA", "DU") or kind in ("golden", "rigorous", "over", "cut"):
            if k not in ("CA", "DU"):
                if kind == "cut":
                    w_ = window or 12
                    out[k] = float(tot[-w_:].sum() * 12 / w_ * (1 + GROWTH) ** (0.5 + (w_ - 12) / 24.0))
                else:
                    out[k] = float(loglin(tot, MONTHS, season=season).sum())
                continue
        if kind in ("hurried", "one_fact"):    # each sector's total: season, trend and a step at the scheme
            step = post.astype(float)
            extra, extra27 = [step], [np.ones(12)]
            if kind == "one_fact":               # the move still going on: a slope after the scheme as well
                extra.append(np.where(post, (MONTHS - TSS_M) / 12.0, 0.0))
                extra27.append((M27 - TSS_M) / 12.0)
            out[k] = float(loglin(tot, MONTHS, extra, extra27, season="dummies").sum())
            continue
        q_obs = (W["CA"]["lane_tr"]["CRK-N"] + W["DU"]["lane_tr"]["DML-NI"]).astype(float)
        sh = W["DU"]["lane_tr"]["DML-NI"][post] / np.maximum(q_obs[post], 1.0)
        own = (lt["CRK-S"] if k == "CA" else lt["DML"]).astype(float)
        if kind == "cut":                      # the last months carried flat with a year of growth
            w_ = window or 12
            own27 = own[-w_:].sum() * 12 / w_ * (1 + GROWTH) ** (0.5 + (w_ - 12) / 24.0)
            mv = W["DU"]["lane_tr"]["DML-NI"][-w_:].sum() * 12 / w_ * (1 + GROWTH) ** (0.5 + (w_ - 12) / 24.0)
            out[k] = float(own27 + (q_obs[-w_:].sum() * 12 / w_ * (1 + GROWTH) ** (0.5 + (w_ - 12) / 24.0) - mv
                                    if k == "CA" else mv))
            continue
        own27 = float(loglin(own, MONTHS, season=season).sum())
        q27 = loglin(q_obs, MONTHS, season=season)
        if kind == "golden":
            mv = float(np.sum(split_path(sh, MONTHS[post], form) * q27))
        elif kind == "rigorous":               # the lanes fitted with a step at the scheme: the split held at its mean
            mv = float(np.sum(q27) * np.sum(W["DU"]["lane_tr"]["DML-NI"][post]) / np.sum(q_obs[post]))
        else:                                  # "over": the new lane's own growth since the scheme carried forward
            x = MONTHS[post] - TSS_M + 0.5
            cf = np.polyfit(x, np.log(np.maximum(W["DU"]["lane_tr"]["DML-NI"][post], 1.0)), 1)
            mv = float(np.sum(np.exp(np.polyval(cf, M27 - TSS_M + 0.5))))
        out[k] = own27 + (max(float(q27.sum()) - mv, 0.0) if k == "CA" else mv)
    return out


def truth_transits(k):
    return float(sum(v.sum() for v in lanes_mean(k, M27).values()))


# ---------------------------------------------------------------- the estimand
def discharges(W, k, C_all, p1, G, t27):
    w = W[k]
    return w["a_t"].size * G * p1 / C_all / w["tr"].sum() * t27


def build():
    W = world()
    T = {k: tables(W[k]) for k in KEYS}
    F = [f for k in KEYS for f in W[k]["finds"]]
    GS = pad_finds(F)

    # the lifetime law: every residual-life form a careful run fits, admitted within ADMIT of the best
    laws, ll = {}, {}
    for form in ("lognormal", "weibull", "gamma", "loglogistic", "exp"):
        laws[form], ll[form] = fit_life(GS, form)
    aic = {f: 2 * len(laws[f]) - 2 * ll[f] for f in laws}
    best = min(aic.values())
    admitted = [f for f in laws if aic[f] - best <= ADMIT]
    print("lifetime forms on the tracking log (residual life of slicks found alive), AIC over the best (admitted within "
          "%.0f): %s" % (ADMIT, ", ".join(
              "%s %.1f %s" % (f, aic[f] - best, "admitted" if f in admitted else "REFUSED") for f in laws)))
    MASS = {f: law_mass(f, laws[f]) for f in admitted}
    mass_true = law_mass("lognormal", (math.log(MED_L), SIG_L))
    gform = min(admitted, key=lambda f: aic[f])          # the golden: the form the tracking log supports best
    mass_g = MASS[gform]
    print("lifetime law: golden %s %s, mean %.2f h, %.1f%% of slicks under an hour; the world's lognormal (%.3f, %.3f), "
          "mean %.2f h" % (gform, tuple(round(float(x), 3) for x in laws[gform]), mean_life(gform, laws[gform]),
                           100 * (1 - float(mass_g[COUNTED].sum())), math.log(MED_L), SIG_L,
                           mean_life("lognormal", (math.log(MED_L), SIG_L))))

    halves = [tuple(range(0, 10)), tuple(range(10, 20)), tuple(range(0, 20, 2)), tuple(range(1, 20, 2))]

    # ---- R1 -------------------------------------------------------------------------------------------------
    def r1(kind="golden", form=gform, width=1, cols=None):
        mass = MASS[form]
        f = clock(W, T, mass, kind, width, cols)
        return {k: (catch(T[k][0], f, mass, True), catch(T[k][0], f, mass, False),
                    float(mass[COUNTED].sum())) for k in KEYS}, f

    R1 = {}
    R1["golden"], f_g = r1()
    R1["hurried"], f_u = r1("uniform")
    R1["rigorous"], f_d = r1("detected")
    R1["over"], f_o = r1("over")
    R1["one_fact"] = R1["rigorous"]
    V1 = []
    for form in admitted:
        for width in (1, 2, 3):
            tag = "v1_%s_%d" % (form, width)
            if (form, width) != (gform, 1):
                R1[tag], _ = r1("golden", form, width)
                V1.append(tag)
    for i, cols in enumerate(halves[:2]):
        R1["v1_half%d" % i], _ = r1("golden", gform, 1, cols)
        V1.append("v1_half%d" % i)
    f_true = clock_pdf(SUB_H)
    C_true = {k: catch(T[k][0], f_true, mass_true, True) for k in KEYS}

    # ---- R2 -------------------------------------------------------------------------------------------------
    A = {"golden": a_hat(W), "hurried": 1.0, "rigorous": a_hat(W, "confirmed"), "over": a_hat(W, "over"),
         "pooled": a_hat(W, "pooled")}
    for i, cols in enumerate(halves):
        A["half%d" % i] = a_hat(W, "golden", cols)
    R2 = {n: {k: share(W, k, A[n]) for k in KEYS} for n in ("golden", "hurried", "rigorous", "over", "pooled")}
    R2["one_fact"] = R2["rigorous"]
    V2 = ["pooled"]
    for i, cols in enumerate(halves):
        R2["v2_half%d" % i] = {k: share(W, k, A["half%d" % i], cols) for k in KEYS}
        V2.append("v2_half%d" % i)
    R2["flights"] = {k: flights_share(W[k]) for k in KEYS}
    P_true = {k: float(W[k]["a_real"].mean()) for k in KEYS}

    # ---- R3 -------------------------------------------------------------------------------------------------
    R3 = {"golden": transits_2027(W), "hurried": transits_2027(W, "hurried"),
          "rigorous": transits_2027(W, "rigorous"), "over": transits_2027(W, "over"),
          "one_fact": transits_2027(W, "one_fact")}
    V3 = []
    for season in ("harmonic", "dummies"):
        for form in ("logistic", "gompertz", "cloglog"):
            if (season, form) != ("harmonic", "logistic"):
                tag = "v3_%s_%s" % (season, form)
                R3[tag] = transits_2027(W, "golden", season, form)
                V3.append(tag)
    for wdw in (6, 12, 18):
        R3["cut%d" % wdw] = transits_2027(W, "cut", window=wdw)
    T_true = {k: truth_transits(k) for k in KEYS}

    return dict(W=W, T=T, laws=laws, ll=ll, aic=aic, gform=gform, admitted=admitted, MASS=MASS, mass_true=mass_true, f_g=f_g, f_u=f_u,
                f_d=f_d, f_true=f_true, R1=R1, V1=V1, C_true=C_true, A=A, R2=R2, V2=V2, P_true=P_true, R3=R3, V3=V3,
                T_true=T_true)


def main():
    B = build()
    W, R1, R2, R3, T = B["W"], B["R1"], B["R2"], B["R3"], B["T"]
    V1, V2, V3 = B["V1"], B["V2"], B["V3"]

    def tot(a, b, c):
        return {NAMES[k]: discharges(W, k, R1[a][k][1], R1[a][k][2], R2[b][k], R3[c][k]) for k in KEYS}

    # the world's own rate: the record's discharges whose slick lasted an hour or more, per recorded transit
    truth = {NAMES[k]: float((W[k]["life"] >= L_MIN).sum()) / float(W[k]["tr"].sum()) * B["T_true"][k] for k in KEYS}
    golden = tot("golden", "golden", "golden")
    H = {"S1": ("hurried", "golden", "golden"), "S2": ("golden", "hurried", "golden"),
         "S3": ("golden", "golden", "hurried"), "S1+S2": ("hurried", "hurried", "golden"),
         "S1+S3": ("hurried", "golden", "hurried"), "S2+S3": ("golden", "hurried", "hurried"),
         "S1+S2+S3": ("hurried", "hurried", "hurried")}
    lattice = {key: tot(*v) for key, v in H.items()}
    # the variant battery: each step's rebuilds crossed with the others'
    nfam = max(len(V1), len(V2), len(V3), 12)
    fam_keys = [(V1[i % len(V1)], V2[i % len(V2)], V3[i % len(V3)]) for i in range(nfam)]
    fam = [tot(*fk) for fk in fam_keys]
    one1 = tot("one_fact", "golden", "golden")
    one2 = tot("golden", "one_fact", "golden")
    one3 = tot("golden", "golden", "one_fact")
    over1 = tot("over", "golden", "golden")
    over2 = tot("golden", "over", "golden")
    over3 = tot("golden", "golden", "over")
    rig = tot("rigorous", "rigorous", "rigorous")
    R2["direct"] = R2["flights"]
    direct = {NAMES[k]: discharges(W, k, R1["hurried"][k][1], R1["hurried"][k][2], R2["flights"][k],
                                   R3["hurried"][k]) for k in KEYS}
    rr = {"generous": tot("rigorous", "rigorous", "one_fact"),
          "calibrated": {NAMES[k]: discharges(W, k, R1["rigorous"][k][1], R1["rigorous"][k][2], R2["flights"][k],
                                              R3["hurried"][k]) for k in KEYS},
          "hedge": tot("hurried", "hurried", "hurried"),
          "cutoff": tot("hurried", "rigorous", "cut12")}
    for wdw in (6, 18):
        rr["cutoff:last%d" % wdw] = tot("hurried", "rigorous", "cut%d" % wdw)

    names = [NAMES[k] for k in KEYS]
    members = {}
    for k in KEYS:
        n = NAMES[k]
        members[n] = {"lines": LINES, "truth": truth[n], "golden": golden[n], "family": [f[n] for f in fam],
                      "routes": {"direct": direct[n], "rigorous": rig[n]}}

    # graded figures: two per step
    FIG = [("F1", "R1", "BR", "catch"), ("F2", "R1", "GL", "catch"), ("F3", "R2", "AV", "share"),
           ("F4", "R2", "DU", "share"), ("F5", "R3", "CA", "transits"), ("F6", "R3", "DU", "transits")]

    def fig_val(kind, k, r1="golden", r2="golden", r3="golden"):
        if kind == "catch":
            return R1[r1][k][0]
        if kind == "share":
            return R2[r2][k]
        return R3[r3][k]

    figures = []
    for fid, step, k, kind in FIG:
        g = fig_val(kind, k)
        famv = [fig_val(kind, k, *fk) for fk in fam_keys]
        lat = {key: fig_val(kind, k, *v) for key, v in H.items()}
        lo, hi = min(famv + [g]), max(famv + [g])
        band = [min(lo - 0.25 * (hi - lo), g * (1 - corelib.BAND_FLOOR)), max(hi + 0.25 * (hi - lo), g * (1 + corelib.BAND_FLOOR))]
        figures.append({"id": fid, "step": step, "golden": g, "family": famv, "band": band, "lattice": lat,
                        "routes": {"rigorous": fig_val(kind, k, "rigorous", "rigorous", "rigorous"),
                                   "generous": fig_val(kind, k, "rigorous", "rigorous", "one_fact"),
                                   "calibrated": fig_val(kind, k, "rigorous", "flights", "hurried"),
                                   "hedge": fig_val(kind, k, "hurried", "hurried", "hurried"),
                                   "cutoff": fig_val(kind, k, "hurried", "rigorous", "cut12"),
                                   "cutoff:last6": fig_val(kind, k, "hurried", "rigorous", "cut6"),
                                   "cutoff:last18": fig_val(kind, k, "hurried", "rigorous", "cut18")},
                        "kind": kind, "sector": NAMES[k]})

    def own(step, r1="golden", r2="golden", r3="golden"):
        return {f["id"]: fig_val(f["kind"], [k for k in KEYS if NAMES[k] == f["sector"]][0], r1, r2, r3)
                for f in figures if f["step"] == step}

    # the falsification check: mean age at first report of the alerts whose own ship was named, netted for chance
    num = den = 0.0
    for k in KEYS:
        w = W[k]
        N = w["a_t"].size
        fr = chance_rate(w)
        own_n = (w["named"].sum() - N * fr) / (1 - fr)
        ages = (w["a_t"] - w["pas"])[w["named"]]
        chance_mean = float(w["plac_off"][w["plac"]].mean())
        num += float(ages.sum()) - (N - own_n) * fr * chance_mean
        den += own_n
    observed = num / den
    weights = {k: (W[k]["named"].sum() - W[k]["a_t"].size * chance_rate(W[k])) / (1 - chance_rate(W[k])) for k in KEYS}
    mg = B["MASS"][B["gform"]]

    def age_pred(f):
        return sum(weights[k] * mean_age(T[k][0], T[k][1], f, mg) for k in KEYS) / sum(weights.values())

    fal = {"check": "the mean age at first report (hours since the named ship passed) of the alerts whose own ship "
                    "the desk named, chance names netted with the shifted-date runs, against each discharge clock's "
                    "prediction through the sectors' scene schedules and the tracking log's lifetime law",
           "observes_target": False, "truth": observed, "golden": age_pred(B["f_g"]),
           "rivals": {"discharges at any hour": age_pred(B["f_u"]), "the caught hours read as the clock": age_pred(B["f_d"])}}

    stumps = {
        "S1": {"axis": "what", "opens": "Glasson Outer",
               "said_out_loud": "the named ships' passage hours are the hours of the discharges the radar caught, and "
                                "an evening discharge is caught far less often than one made just before a pass",
               "steps_left": 4, "precedents": ["L97", "L115", "N49"],
               "sides": {"over": over1},
               "one_fact_shortcut": {"members": one1, "figures": own("R1", r1="one_fact")}},
        "S2": {"axis": "who", "opens": "Avon Lane",
               "said_out_loud": "a genuine slick's own ship is named only part of the time, and the slicks a flight "
                                "found show how often",
               "steps_left": 4, "precedents": ["L128", "L86"],
               "sides": {"over": over2},
               "one_fact_shortcut": {"members": one2, "figures": own("R2", r2="one_fact")}},
        "S3": {"axis": "when", "opens": "Dunmore Lane",
               "said_out_loud": "the traffic is still moving to the new offshore lane",
               "steps_left": 3, "precedents": ["L98", "L89"],
               "sides": {"over": over3},
               "one_fact_shortcut": {"members": one3, "figures": own("R3", r3="one_fact")}},
    }
    spec = {"task": "task33", "rubric": "v6", "call": "lines", "profile": "each", "members": members,
            "stumps": stumps, "lattice": lattice,
            "steps": {"R1": {"title": "the share of each sector's discharges the radar reported", "stumps": ["S1"]},
                      "R2": {"title": "the share of each sector's alerts that were genuine discharges", "stumps": ["S2"]},
                      "R3": {"title": "each sector's 2027 transits", "stumps": ["S3"]}},
            "figures": [{a: b for a, b in f.items() if a not in ("kind", "sector")} for f in figures],
            "falsification": fal, "run_routes": rr}

    # ---- print what the note copies ---------------------------------------------------------------------------
    print("discharge clock (share of discharges by hour, UTC): world / golden / caught hours / any hour")
    for lo in range(0, 24, 3):
        sl = slice(lo * NSUB, (lo + 3) * NSUB)
        print("  %02d-%02d h  %.3f  %.3f  %.3f  %.3f" % (lo, lo + 3, B["f_true"][sl].sum() / B["f_true"].sum(),
              B["f_g"][sl].sum() / B["f_g"].sum(), B["f_d"][sl].sum() / B["f_d"].sum(), 3 / 24.0))
    print("naming rate of a genuine slick: golden (flights weighted by their tasking) %.3f, the found slicks as they "
          "come %.3f, over-weighted %.3f, tasking pooled %.3f; world %.2f" % (
              B["A"]["golden"], B["A"]["rigorous"], B["A"]["over"], B["A"]["pooled"], A_TRUE))
    print("%-16s %6s %6s %6s %6s %6s | %6s %6s %6s %6s %6s | %7s %7s %7s %7s | %6s %6s %6s %6s %6s %6s %6s" % (
        "sector", "Ctrue", "Cg", "Cunif", "Cdet", "Cover", "Ptrue", "Pg", "Pa1", "Pconf", "Pfl", "Tg", "Thur",
        "Ttrue", "Tover", "truth", "golden", "S1", "S2", "S3", "reflex", "spread"))
    for k in KEYS:
        n = NAMES[k]
        sp = max(abs(f[n] - golden[n]) for f in fam)
        print("%-16s %6.3f %6.3f %6.3f %6.3f %6.3f | %6.3f %6.3f %6.3f %6.3f %6.3f | %7.0f %7.0f %7.0f %7.0f | %6.1f "
              "%6.1f %6.1f %6.1f %6.1f %6.1f %6.1f" % (
                  n, B["C_true"][k], R1["golden"][k][0], R1["hurried"][k][0], R1["rigorous"][k][0], R1["over"][k][0],
                  B["P_true"][k], R2["golden"][k], R2["hurried"][k], R2["rigorous"][k], R2["flights"][k],
                  R3["golden"][k], R3["hurried"][k], B["T_true"][k], R3["over"][k], truth[n], golden[n],
                  lattice["S1"][n], lattice["S2"][n], lattice["S3"][n], lattice["S1+S2+S3"][n], sp))
    for nm, d in (("over S1", over1), ("over S2", over2), ("over S3", over3), ("one-fact S1", one1),
                  ("one-fact S2", one2), ("one-fact S3", one3)):
        print("%-12s %s" % (nm, ", ".join("%s %.1f" % (n.split()[0], d[n]) for n in names)))
    print("alerts: %s" % ", ".join("%s %d" % (NAMES[k].split()[0], W[k]["a_t"].size) for k in KEYS))
    print("flights: %s" % ", ".join("%s %d/%d" % (NAMES[k].split()[0], W[k]["oil"].sum(), W[k]["tasked"].sum())
                                    for k in KEYS))
    print("falsification: observed %.2f h; golden %.2f; %s" % (fal["truth"], fal["golden"], ", ".join(
        "%s %.2f" % kv for kv in fal["rivals"].items())))
    for f in figures:
        print("%s %s %-16s golden %.4g band %.4g to %.4g; hurried %.4g; family %.4g to %.4g" % (
            f["id"], f["step"], f["sector"], f["golden"], f["band"][0], f["band"][1],
            f["lattice"]["S1" if f["step"] == "R1" else "S2" if f["step"] == "R2" else "S3"],
            min(f["family"]), max(f["family"])))
    return spec


if __name__ == "__main__":
    sys.exit(corelib.run(main()))
