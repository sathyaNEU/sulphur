#!/usr/bin/env python3
"""task22 architecture 3: the core, proved on the world's own arrays before any pack exists.

Brandvold Public Utilities, fourteen gas pressure districts, gas year October 2025 to September 2026. A district
enters the 2027-2029 main replacement program when its continuing leak loss is over 1.0 per cent of the gas delivered
into it. Continuing leak loss is the gas delivered in, less the recorded lines every route rebuilds the same way
(billed use at base conditions, company use, damage losses), less three estimated lines, each one independent step
on its own records and none using another's result:

  step 1 (demanding)  the gas the outdoor non-compensating meters did not register: the gas temperature at the meter
                      from the logger study (air and soil together), carried to every such meter's daily volume
  step 2 (hard, S1)   the gas taken without authorization on active accounts: each premise whose use fell is a
                      furnace tap, a meter bypass, a dual-fuel heat pump or a household away, told apart by fitting
                      its own twelve months to each rival process; what a visit found stands on every route
  step 3 (hard, S2)   the gas lost through leaks repaired in the gas year: each ran from the day it began, which the
                      leak log does not hold; each is dated and sized as a pulse on its district's own daily balance
                      over two gas years, jointly with the weather, season and meter-temperature parts and with
                      the district's other leaks

WITHDRAWN 2026-12-08, not for build. corelib grades this core level 4, and audit() below, the architect's own
reading of the v6 audit's Part D, fails it: step 3 is a catch. A plain walk-back from each repair on the same daily
balance files the golden's call, the balance cannot tell its pulses from the joint fit's in three of the four graded
districts, and with its figures inside step 3's bands a run that loses step 2 outright keeps 57.5. The file is kept as
the record of the attempt and of the test; it exits 1.

The district's share (the combine) is graded only as the call. Nothing here reads a prompt or solves a task: it
simulates the process that writes the files and runs named estimators on what the files will hold. Standard library
and numpy only. It ends on corelib.run(spec); --detail prints the tables the design note and the build brief quote.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 22083
LINE = 1.0                                   # per cent of gas delivered in (Resolution 2026-11, Rule 1)
DEEMED = {1: 2.4, 2: 0.6}                    # the filed leak loss factors, Mcf a day by grade (Schedule C)
SIGMA = 0.08                                 # month-to-month scatter of a household's use about its own line

# district: gas in (Mcf, gas year 2026, to the nearest thousand before the station totals are drawn), continuing leak (per cent of gas in), share of the leak that follows the
# winter operating pressure, share of residential volume through outdoor non-compensating meters,
# falls in use by kind (tap, part tap, bypass, dual fuel with a rebate, dual fuel without, away and back by April,
# away past April), Grade 1 leaks and main breaks repaired in the year
DIST = [
    ("Airport",         78000, 0.33, 0.10, 0.30, (0, 0, 0, 1, 0, 1, 0), 0),
    ("College Hill",   121000, 0.80, 0.20, 0.45, (2, 1, 1, 1, 0, 1, 0), 1),
    ("Downtown",       198000, 1.36, 0.40, 0.35, (1, 0, 1, 1, 1, 2, 1), 2),
    ("East Industrial", 262000, 0.62, 0.15, 0.20, (0, 1, 0, 0, 0, 1, 0), 1),
    ("Elm Grove",      109000, 0.66, 0.15, 0.70, (0, 0, 0, 3, 2, 2, 1), 1),
    ("Halvorsen",       96000, 0.78, 0.25, 0.65, (1, 0, 0, 2, 1, 1, 0), 2),
    ("Heritage Park",   88000, 0.47, 0.20, 0.50, (0, 0, 0, 2, 1, 4, 2), 1),
    ("Lakeview",       131000, 1.17, 0.30, 0.60, (1, 1, 0, 2, 5, 3, 5), 1),
    ("North End",      142000, 0.76, 0.30, 0.55, (1, 1, 1, 1, 0, 1, 0), 2),
    ("Old Town",       117000, 1.58, 0.50, 0.40, (1, 0, 1, 0, 1, 1, 1), 3),
    ("Prairie Rose",    84000, 0.41, 0.10, 0.70, (0, 0, 0, 2, 2, 2, 1), 0),
    ("Riverside",      152000, 1.14, 0.35, 0.60, (1, 0, 1, 1, 1, 1, 0), 3),
    ("Sundquist",      126000, 1.15, 0.30, 0.65, (0, 1, 0, 3, 5, 2, 1), 1),
    ("Westgate",       140000, 0.55, 0.15, 0.60, (0, 0, 0, 3, 2, 2, 1), 1),
]
NAMES = [d[0] for d in DIST]
_g = np.random.default_rng([SEED, 99])
GAS = {d[0]: float(round(d[1] * (1.0 + _g.uniform(-0.012, 0.012)))) for d in DIST}   # Mcf delivered in, gas year 2026
KINDS = ("tap", "part", "bypass", "dual_r", "dual_u", "away", "away_late")
THEFT = ("tap", "part", "bypass")

# ---------------------------------------------------------------------------------------------- calendar, weather
RNG = {k: np.random.default_rng([SEED, i]) for i, k in enumerate(("weather", "loggers", "premises", "past", "leaks", "noise", "reflex"))}
rng = RNG["weather"]
DAY0, DAYN = np.datetime64("2023-08-01"), np.datetime64("2026-11-02")       # the extract is cut on 2 November 2026
DAYS = np.arange(DAY0, DAYN + np.timedelta64(1, "D"))
ND = len(DAYS)
DOY = (DAYS - DAYS.astype("datetime64[Y]")).astype(int)
MONTH = DAYS.astype("datetime64[M]")
ar = np.zeros(ND)
e = rng.normal(0, 1, ND)
for t in range(1, ND):
    ar[t] = 0.72 * ar[t - 1] + e[t]
TEMP = 40.5 + 31.5 * np.cos(2 * np.pi * (DOY - 203) / 365.25) + 5.6 * ar          # the airport's daily mean, F
SOIL = np.zeros(ND)                                                               # the soil station at 40 inches
SOIL[0] = 62.0
for t in range(1, ND):
    SOIL[t] = SOIL[t - 1] + (0.55 * TEMP[t] + 0.45 * 46.0 - SOIL[t - 1]) / 38.0
SOIL = np.maximum(SOIL, 29.0)
FY = (DAYS >= np.datetime64("2025-10-01")) & (DAYS <= np.datetime64("2026-09-30"))
FYM = [np.datetime64("2025-10") + np.timedelta64(i, "M") for i in range(12)]                           # the gas year's months
PREM = [np.datetime64("2023-10") + np.timedelta64(i, "M") for i in range(24)]                          # the two years before it


def hdd(base):
    return np.maximum(0.0, base - TEMP)


def by_month(x, months):
    return np.array([x[MONTH == m].sum() for m in months])


H65 = hdd(65.0)
H65_FY, H65_PRE = by_month(H65, FYM), by_month(H65, PREM)
H50_FY = by_month(hdd(50.0), FYM)
H55_FY = by_month(hdd(55.0), FYM)
HTAU_FY = {float(t): by_month(hdd(t), FYM) for t in np.arange(6.0, 46.0, 1.0)}
HDD_NORMAL = float(H65[(DAYS >= np.datetime64("2023-10-01")) & (DAYS <= np.datetime64("2025-09-30"))].sum() / 2.0)

# ------------------------------------------------------------- step 1 (demanding): the non-compensating meters
# An outdoor meter set holds its gas between the air and the buried service; the 2024-25 study logged 28 sets.
TG_TRUE = lambda air, soil, n: 3.5 + 0.56 * air + 0.38 * soil + n
rng = RNG["loggers"]
LOGD = (DAYS >= np.datetime64("2024-11-04")) & (DAYS <= np.datetime64("2025-04-18"))
site = rng.normal(0, 1.1, 28)
LOG_Y = np.concatenate([TG_TRUE(TEMP[LOGD], SOIL[LOGD], rng.normal(0, 1.3, LOGD.sum())) + s for s in site])
LOG_AIR, LOG_SOIL = np.tile(TEMP[LOGD], 28), np.tile(SOIL[LOGD], 28)
LAG = np.concatenate([[TEMP[0]], TEMP[:-1]])
LOG_LAG = np.tile(LAG[LOGD], 28)
HEAT_SHARE = H65[FY] / H65[FY].sum()
RES_SHARE = {"East Industrial": 0.35, "Downtown": 0.55, "Airport": 0.55}


def nc_volume(d):
    """The district's daily registered volume through outdoor non-compensating meters in the gas year, Mcf."""
    row = DIST[NAMES.index(d)]
    res = GAS[d] * RES_SHARE.get(d, 0.80) * row[4]
    return res * (0.20 / FY.sum() + 0.80 * HEAT_SHARE)


def underreg(d, coef, cols):
    tg = coef[0] + sum(c * x[FY] for c, x in zip(coef[1:], cols))
    return float((nc_volume(d) * (519.67 / (459.67 + tg) - 1.0)).sum())


def fit_tg(use_lag, trim, months):
    keep = np.ones(len(LOG_Y), bool)
    if months == "core":                         # the months every logger ran whole
        m = np.tile(MONTH[LOGD], 28)
        keep &= (m >= np.datetime64("2024-12")) & (m <= np.datetime64("2025-03"))
    X = [np.ones(len(LOG_Y)), LOG_AIR, LOG_SOIL] + ([LOG_LAG] if use_lag else [])
    X = np.array(X).T
    for _ in range(2 if trim else 1):
        b = np.linalg.lstsq(X[keep], LOG_Y[keep], rcond=None)[0]
        r = LOG_Y - X @ b
        if trim:
            keep &= np.abs(r) < 3.0 * r[keep].std()
    return b, ([TEMP, SOIL] + ([LAG] if use_lag else []))


M_TRUE = {d: float((nc_volume(d) * (519.67 / (459.67 + TG_TRUE(TEMP[FY], SOIL[FY], 0.0)) - 1.0)).sum()) for d in NAMES}
M_VARIANTS = [fit_tg(a, b, c) for a in (False, True) for b in (False, True) for c in ("all", "core")]
M_FAM = [{d: underreg(d, *v) for d in NAMES} for v in M_VARIANTS]
M_GOLD = M_FAM[0]


def fit_one(x):
    X = np.array([np.ones(len(LOG_Y)), x]).T
    return np.linalg.lstsq(X, LOG_Y, rcond=None)[0]


M_AIR = {d: underreg(d, fit_one(LOG_AIR), [TEMP]) for d in NAMES}          # rivals the logger records rule out
M_SOIL = {d: underreg(d, fit_one(LOG_SOIL), [SOIL]) for d in NAMES}
_Xf = np.array([np.ones(len(LOG_Y)), LOG_AIR, LOG_SOIL]).T
_bf = np.linalg.lstsq(_Xf, LOG_Y, rcond=None)[0]
RMS_FULL = float(np.sqrt(np.mean((LOG_Y - _Xf @ _bf) ** 2)))
RMS_AIR = float(np.sqrt(np.mean((LOG_Y - np.array([np.ones(len(LOG_Y)), LOG_AIR]).T @ fit_one(LOG_AIR)) ** 2)))
RMS_SOIL = float(np.sqrt(np.mean((LOG_Y - np.array([np.ones(len(LOG_Y)), LOG_SOIL]).T @ fit_one(LOG_SOIL)) ** 2)))

# ------------------------------------------------------------------- step 2 (hard, S1): the falls in use
def household():
    heat = float(np.exp(rng.normal(np.log(66.0), 0.25)))            # Mcf of heating in a normal year
    return float(rng.normal(1.9, 0.35)), heat / HDD_NORMAL          # base Mcf a month, Mcf per degree-day


def metered(kind, b, s):
    """A fallen premise's twelve metered months in the gas year, the months it really burned, and its facts."""
    normal = (b + s * H65_FY) * rng.normal(1.0, SIGMA, 12)
    u, k = normal.copy(), 0
    if kind in THEFT:
        k = int(rng.choice([0, 0, 0, 1, 2, 3]))                      # most began before the gas year
        if kind == "tap":
            u[k:] = (b + rng.uniform(0.0, 0.08) * s * H65_FY[k:]) * rng.normal(1.0, SIGMA, 12 - k)
        elif kind == "part":                                         # one of two furnaces, or a garage heater
            u[k:] = (b + rng.uniform(0.2, 0.45) * s * H65_FY[k:]) * rng.normal(1.0, SIGMA, 12 - k)
        else:
            u[k:] = rng.uniform(0.02, 0.12) * normal[k:]
        return u, normal, k
    if kind in ("dual_r", "dual_u"):
        tau = float(rng.integers(10, 39))                           # the switchover the installer set, F
        k = int(rng.choice([0, 0, 0, 0, 1, 2]))
        actual = normal.copy()
        actual[k:] = (b + s * HTAU_FY[tau][k:]) * rng.normal(1.0, SIGMA, 12 - k)
        return actual.copy(), actual, k
    start = int(rng.choice([1, 2, 3]))
    length = int(rng.integers(3, 6)) if kind == "away" else int(rng.integers(6, 12))
    end = min(12, start + length) if kind == "away_late" else min(7, start + length)   # back by the end of April
    actual = normal.copy()
    if kind == "away" and rng.random() < 0.8:                        # a thermostat set back; a house shut for the
        actual[start:end] = (0.25 * b + s * H50_FY[start:end]) * rng.normal(1.0, SIGMA, end - start)   # season is drained
    else:
        actual[start:end] = 0.05 * b * rng.normal(1.0, SIGMA, end - start)
    return actual.copy(), actual, start


def make_candidates(counts_by_district, past=False):
    rows = []
    for d, counts in counts_by_district:
        for kind, n in zip(KINDS, counts):
            for _ in range(n):
                b, s = household()
                pre = (b + s * H65_PRE) * rng.normal(1.0, SIGMA, 24)
                X = np.array([np.ones(24), H65_PRE]).T
                b0, s0 = np.linalg.lstsq(X, pre, rcond=None)[0]
                u, actual, k = metered(kind, b, s)
                rows.append({"d": d, "kind": kind, "b0": float(b0), "s0": float(s0), "u": u,
                             "taken": float((actual - u).sum()) if kind in THEFT else 0.0,
                             "rebate": kind == "dual_r" and not past})
    return rows


rng = RNG["premises"]
CAND = make_candidates([(d[0], d[5]) for d in DIST])
for c in CAND:
    c["e"] = c["b0"] + c["s0"] * H65_FY
    c["gap"] = float(max(0.0, (c["e"] - c["u"]).sum()))
    heat = c["s0"] * H65_FY
    c["jan"] = float((c["u"][3] - c["b0"]) / heat[3])                 # January's metered heating against its line
    c["may_back"] = bool(c["u"][7] >= 0.8 * c["e"][7])
    c["winter"] = float(c["u"][1:6].sum() / c["e"][1:6].sum())
    c["summer"] = float(c["u"][8:12].sum() / c["e"][8:12].sum())
# the premises revenue protection visited in spring 2026 (two routes worked in address order, outcome unknown before)
# the 2021-2025 revenue protection cases: tips and tamper flags, before the heat pump rebates of 2024
rng = RNG["past"]
PAST = make_candidates([("past", (12, 2, 9, 0, 3, 22, 8))], past=True)
for c in PAST:
    c["e"] = c["b0"] + c["s0"] * H65_FY
    c["winter"] = float(c["u"][1:6].sum() / c["e"][1:6].sum())
    c["summer"] = float(c["u"][8:12].sum() / c["e"][8:12].sum())


def class_fit(c, sigma, tau_step):
    """The best fit of each rival process to a premise's twelve months. The scatter is a share of the level the
    process predicts, with the meter's reading resolution (0.1 Mcf) as its floor."""
    e_, u, b0, s0 = c["e"], c["u"], c["b0"], c["s0"]
    heat = s0 * H65_FY
    best = {"tap": -1e18, "bypass": -1e18, "dual": -1e18, "away": -1e18}

    def ll(pred):
        sd = np.sqrt((sigma * pred) ** 2 + 0.1 ** 2)
        return float(-(0.5 * ((u - pred) / sd) ** 2 + np.log(sd)).sum())

    best["as before"] = ll(e_)
    for k in range(0, 7):
        head = e_[:k]
        for phi in np.arange(0.0, 0.61, 0.05):
            best["tap"] = max(best["tap"], ll(np.concatenate([head, b0 + phi * heat[k:]])))
        for psi in np.arange(0.0, 0.26, 0.025):
            best["bypass"] = max(best["bypass"], ll(np.concatenate([head, psi * e_[k:]])))
        for tau in np.arange(6.0, 45.0, tau_step):
            best["dual"] = max(best["dual"], ll(np.concatenate([head, b0 + s0 * HTAU_FY[float(tau)][k:]])))
    for start in (1, 2, 3):
        for end in range(start + 2, 13):
            for kb, hs in ((0.25, H50_FY), (0.05, 0.0 * H50_FY), (0.25, HTAU_FY[44.0]), (0.25, H55_FY)):
                pred = e_.copy()
                pred[start:end] = kb * b0 + s0 * hs[start:end]
                best["away"] = max(best["away"], ll(pred))
    return best


def step2(sigma=SIGMA, prior="flat", tau_step=2.0, months="all"):
    """Each fall's probability of being gas taken (a tap or a bypass) and the district totals, Mcf."""
    fits = [class_fit(c, sigma, tau_step) for c in CAND]
    pri = {k: 0.2 for k in ("tap", "bypass", "dual", "away", "as before")}
    for _ in range(1 if prior == "flat" else 6):                    # "em": the class shares fitted to the falls
        post = []
        for f in fits:
            m = max(f.values())
            p = {k: pri[k] * np.exp(f[k] - m) for k in f}
            z = sum(p.values())
            post.append({k: p[k] / z for k in p})
        if prior == "em":
            pri = {k: max(0.02, float(np.mean([p[k] for p in post]))) for k in pri}
    p_theft = np.array([p["tap"] + p["bypass"] for p in post])
    gap = np.array([c["gap"] if months == "all" else max(0.0, (c["e"][:8] - c["u"][:8]).sum()) +
                    max(0.0, (c["e"][8:] - c["u"][8:]).sum()) for c in CAND])
    return p_theft, gap


def by_district(weights, gap=None):
    gap = np.array([c["gap"] for c in CAND]) if gap is None else gap
    out = {d: 0.0 for d in NAMES}
    for c, w, g in zip(CAND, weights, gap):
        out[c["d"]] += float(w * g)
    return out


def logistic(X, y, iters=60):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(X @ b)))
        W = p * (1 - p) + 1e-6
        b = b + np.linalg.solve((X * W[:, None]).T @ X + 1e-3 * np.eye(X.shape[1]), X.T @ (y - p))
    return b


P_MODEL, GAP = step2()                                                   # the fit alone, before any visit is read
VISITED = ("Downtown", "Old Town")                                       # the two districts' rounds worked in spring 2026
VISIT = [i for i, c in enumerate(CAND) if c["d"] in VISITED]
SEEN = np.array([1.0 if (i in VISIT and c["kind"] in THEFT) else 0.0 for i, c in enumerate(CAND)])


def with_visits(p):
    p = np.array(p, float)
    p[VISIT] = SEEN[VISIT]
    return p


P_GOLD = with_visits(P_MODEL)
U1_GOLD = by_district(P_GOLD)
U1_TRUE = {d: sum(c["taken"] for c in CAND if c["d"] == d) for d in NAMES}
ONES = np.ones(len(CAND))
# the routes on step 2: each is a weight on every fallen premise
confirmed = np.array([1.0 if (i in VISIT and c["kind"] in THEFT) else 0.0 for i, c in enumerate(CAND)])
flag = lambda keep: np.array([1.0 if keep(c) else 0.0 for c in CAND])
Xp = np.array([[1.0, c["winter"], c["summer"]] for c in PAST])
yp = np.array([1.0 if c["kind"] in THEFT else 0.0 for c in PAST])
XC = np.array([[1.0, c["winter"], c["summer"]] for c in CAND])
p_cal = 1.0 / (1.0 + np.exp(-(XC @ logistic(Xp, yp))))                   # the 2021-2025 cases' classifier, carried over
p_vis = 1.0 / (1.0 + np.exp(-(XC @ logistic(XC[VISIT], confirmed[VISIT]))))
p_vis[VISIT] = confirmed[VISIT]                                          # the 2026 visits' classifier; a visit stands
z = np.array([(c["e"][1:6].sum() - c["u"][1:6].sum()) / (SIGMA * c["e"][1:6].sum() / np.sqrt(5.0)) for c in CAND])
S1W = {
    "every fall": ONES,
    "what a visit confirmed": confirmed,
    "back by May or a rebate on file": flag(lambda c: not c["may_back"] and not c["rebate"]),
    "back by May": flag(lambda c: not c["may_back"]),
    "a rebate on file": flag(lambda c: not c["rebate"]),
    "January heating under 15% of its line": flag(lambda c: c["jan"] < 0.15),
    "January heating under 30% of its line": flag(lambda c: c["jan"] < 0.30),
    "January heating under 45% of its line": flag(lambda c: c["jan"] < 0.45),
    "under 30% in January, not back by May, no rebate": flag(lambda c: c["jan"] < 0.30 and not c["may_back"] and not c["rebate"]),
    "winter use under 25% of its line": flag(lambda c: c["winter"] < 0.25),
    "winter use under 40% of its line, no rebate": flag(lambda c: c["winter"] < 0.40 and not c["rebate"]),
    "the 2021-2025 cases' classifier": p_cal,
    "the 2026 visits' classifier": p_vis,
    "falls significant on the premise's own history, no rebate": np.array([1.0 if (zi > 3.0 and not c["rebate"]) else 0.0 for zi, c in zip(z, CAND)]),
    "half of every fall": 0.5 * ONES,
}
RAWW = {k: np.array(w, float) for k, w in S1W.items()}                   # each rule before any visit is read
for k in S1W:                                                            # a visit's finding stands on every route
    w = np.array(S1W[k], float)
    w[VISIT] = confirmed[VISIT]
    S1W[k] = w
U1 = {k: by_district(w) for k, w in S1W.items()}
U1_ALL, U1_CONF, U1_SHORT = U1["every fall"], U1["what a visit confirmed"], U1["back by May or a rebate on file"]
S2_VARIANTS = [dict(sigma=s, prior=p, tau_step=t) for s in (0.06, 0.08, 0.10) for p in ("flat", "em") for t in (2.0, 1.0)]
U1_FAM, PREM_FAM = [], []
for v in S2_VARIANTS:
    p, g = step2(**v)
    U1_FAM.append(by_district(with_visits(p), g))
    PREM_FAM.append(float(with_visits(p).sum()))

# ---------------------------------------------- step 3 (hard, S2): the Grade 1 leaks and main breaks repaired
W0, W1 = np.datetime64("2024-10-01"), np.datetime64("2026-09-30")       # two gas years of daily balance
WIN = (DAYS >= W0) & (DAYS <= W1)
WD = DAYS[WIN]
NW = len(WD)
FYW = FY[WIN]
H65W = H65[WIN]
WINTER = (((WD >= np.datetime64("2025-11-01")) & (WD <= np.datetime64("2026-04-15"))) |
          ((WD >= np.datetime64("2024-11-01")) & (WD <= np.datetime64("2025-04-15")))).astype(float)   # the winter pressure setting
FY0 = int(np.argmax(FYW))


def flow_in(d):
    return GAS[d] * (0.22 / 365.0 + 0.78 * H65W / H65[FY].sum())


def wday(date):
    return int(np.where(WD == np.datetime64(date))[0][0])


rng = RNG["leaks"]
LEAKS = []
for row in DIST:
    d, n = row[0], row[6]
    for year in (0, 1):                                               # the year before, by the same process
        for j in range(n):
            q = float(np.clip(np.exp(rng.normal(np.log(3.6), 0.4)), 1.8, 9.0))
            remote = rng.random() < 0.3                               # a crossing, a field, a vent into a sewer
            if remote:                                                # found when the survey walks the main
                lead = int(np.clip(np.exp(rng.normal(np.log(55.0), 0.5)), 10, 150))
                found = int(rng.integers(wday("2026-07-01"), wday("2026-09-26")))    # the walking survey runs July to September
            else:                                                     # an odor call
                lead = int(np.clip(np.exp(rng.normal(np.log(4.0), 0.8)), 1, 20))
                found = int(rng.integers(FY0 + lead + 2, wday("2026-09-24")))
            found -= 365 * (1 - year)
            LEAKS.append({"d": d, "q": q, "onset": found - lead, "found": found, "repair": found + int(rng.integers(0, 4)),
                          "grade": 1, "survey": found - int(rng.integers(300, 1000)), "how": "survey" if remote else "odor call",
                          "fy": year == 1})
# the Halvorsen Creek crossing: found on the July survey, repaired three days later
hv = next(l for l in LEAKS if l["d"] == "Halvorsen" and l["fy"])
found = wday("2026-08-04")
hv.update({"q": 5.2, "onset": wday("2026-05-11"), "found": found, "repair": found + 3, "how": "survey",
           "survey": found - 731})
for l in LEAKS:
    if l["d"] == "Riverside" and l["fy"]:                                         # three breaks on streets where people smell gas
        lead = int(rng.integers(3, 10))
        l.update({"onset": l["found"] - lead, "how": "odor call"})


def fy_days(a, b):
    """Days of the gas year from window day a up to and including day b."""
    return float(FYW[max(a, 0):b + 1].sum())


R_TRUE = {d: sum(l["q"] * fy_days(l["onset"], l["repair"]) for l in LEAKS if l["d"] == d) for d in NAMES}
N_LEAKS_FY = sum(1 for l in LEAKS if fy_days(l["found"], l["repair"]) > 0)
R_LOG = {d: sum(DEEMED[l["grade"]] * fy_days(l["found"], l["repair"]) for l in LEAKS if l["d"] == d) for d in NAMES}
# what every route's raw daily residual holds: the continuing leak, the unbilled gas that follows the weather,
# the pulses of the leaks since repaired, and the day-to-day error of a modelled daily use
rng = RNG["noise"]
RESID, FLOW, UNDER = {}, {}, {}
TGW = TG_TRUE(TEMP[WIN], SOIL[WIN], 0.0)
SOILW, TEMPW = SOIL[WIN], TEMP[WIN]
for row in DIST:
    d = row[0]
    FLOW[d] = flow_in(d)
    cont = GAS[d] * row[2] / 100.0 / 365.0
    seas = 1.0 + row[3] * (WINTER - WINTER[FYW].mean())
    taken = U1_TRUE[d] * H65W / H65[FY].sum()
    nc = GAS[d] * RES_SHARE.get(d, 0.80) * row[4] * (0.20 / 365.0 + 0.80 * H65W / H65[FY].sum())
    under = nc * (519.67 / (459.67 + TGW) - 1.0)
    noise = np.zeros(NW)
    eps = rng.normal(0, 1, NW)
    for t in range(1, NW):
        noise[t] = 0.4 * noise[t - 1] + eps[t]
    UNDER[d] = under
    r = cont * seas + taken + under + 0.022 * FLOW[d] * noise
    for l in LEAKS:
        if l["d"] == d:
            r[max(l["onset"], 0):l["repair"] + 1] += l["q"]
    RESID[d] = r


def step3(d, nuisance="hdd+season+soil", grid=2, gate=16.0, back=200, passes=2, power=1.0):
    """Each repaired leak dated and sized on the district's own daily balance: a pulse that ends on the repair date,
    its start searched day by day, beside the weather-shaped, seasonal and meter-temperature parts, every day
    weighted by the gas delivered (the day-to-day error is a share of throughput). A pulse the balance cannot see
    (t under the gate, the serial correlation allowed for) is carried from the day it was found at the filed factor."""
    leaks = [l for l in LEAKS if l["d"] == d]
    w = 1.0 / FLOW[d] ** power
    r = RESID[d] * w
    cols = [np.ones(NW), H65W]
    if "season" in nuisance:
        cols.append(WINTER)
    if "soil" in nuisance:
        cols.append(FLOW[d] * (60.0 - SOILW) / 520.0)
    if "air" in nuisance:
        cols.append(FLOW[d] * (60.0 - TEMPW) / 520.0)
    cols = [c * w for c in cols]
    onset = [l["found"] for l in leaks]

    def fit(on):
        P = [np.zeros(NW) for _ in leaks]
        for p, l, o in zip(P, leaks, on):
            p[max(o, 0):l["repair"] + 1] = 1.0
        X = np.array(cols + [p * w for p in P]).T
        b, *_ = np.linalg.lstsq(X, r, rcond=None)
        res = r - X @ b
        return b, float(res @ res), X, res

    for _ in range(passes):
        for i, l in enumerate(leaks):
            best = (1e30, onset[i])
            for o in range(l["found"], max(l["found"] - back, 1), -grid):
                trial = list(onset)
                trial[i] = o
                sse = fit(trial)[1]
                if sse < best[0]:
                    best = (sse, o)
            onset[i] = best[1]
    total, detail = 0.0, []
    if leaks:
        b, sse, X, res = fit(onset)
        rho = float(np.corrcoef(res[1:], res[:-1])[0, 1])
        infl = (1 + rho) / (1 - rho)
        s2 = sse / (NW - X.shape[1]) * infl
        for i, l in enumerate(leaks):
            q = float(b[len(cols) + i])
            at_found = list(onset)
            at_found[i] = l["found"]
            lr = (fit(at_found)[1] - sse) / s2            # does the balance need the leak to start before it was found?
            if q > 0 and lr >= gate:
                v = q * fy_days(onset[i], l["repair"])
            else:
                v = DEEMED[l["grade"]] * fy_days(l["found"], l["repair"])
            total += v
            detail.append((l, onset[i], q, lr, v))
    return total, detail


R_GOLD, R_DETAIL = {}, {}
for d in NAMES:
    R_GOLD[d], R_DETAIL[d] = step3(d)
S3_VARIANTS = [dict(nuisance=n, power=w, gate=t) for n in ("hdd+season+soil", "hdd+season+soil+air") for w in (1.0, 0.75)
               for t in (12.0, 16.0, 20.0)]
R_FAM, HV_FAM = [], []
for v in S3_VARIANTS:
    out = {d: step3(d, **v) for d in NAMES}
    R_FAM.append({d: out[d][0] for d in NAMES})
    HV_FAM.append(float(hv["repair"] - next(x for x in out["Halvorsen"][1] if x[0] is hv)[1] + 1))



def step_down(l):
    r = RESID[l["d"]]
    a, b = l["repair"], min(NW - 1, l["repair"] + 14)
    return max(0.0, float(r[max(a - 14, 0):a].mean() - r[a + 1:b + 1].mean()))


# the routes on step 3: each gives every leak of the gas year a volume and a first day
FYL = [l for l in LEAKS if l["fy"]]
WM = WD.astype("datetime64[M]")
ADJ = {}
for d in NAMES:
    cf = np.linalg.lstsq(np.array([np.ones(NW), H65W]).T, RESID[d], rcond=None)[0]
    ADJ[d] = RESID[d] - cf[1] * H65W - cf[0]                          # the residual with its line on degree days out


def per_log(l):
    return DEEMED[l["grade"]] * fy_days(l["found"], l["repair"]), l["found"]


def per_survey(l):
    return DEEMED[l["grade"]] * fy_days(l["survey"], l["repair"]), l["survey"]


def per_mid(l):
    o = (l["survey"] + l["found"]) // 2
    return DEEMED[l["grade"]] * fy_days(o, l["repair"]), o


def per_gen(l):
    return step_down(l) * fy_days(l["survey"], l["repair"]), l["survey"]


def per_year(l):
    return max(DEEMED[l["grade"]], step_down(l)) * fy_days(0, l["repair"]), FY0


def per_walk(theta):
    """The cut-off a strong run builds: the step seen at the repair, walked back a week at a time while the week
    stands over the level after the repair by a share of that step."""
    def f(l):
        adj = ADJ[l["d"]]
        after = float(adj[l["repair"] + 1:min(NW, l["repair"] + 29)].mean()) if l["repair"] + 8 < NW else float(adj[-28:].mean())
        q = float(adj[max(l["found"] - 14, 0):l["found"] + 1].mean()) - after
        if q < 1.0:
            return per_log(l)
        o = l["found"]
        while o - 7 > 0 and l["found"] - (o - 7) <= 200 and float(adj[o - 7:o].mean()) - after > theta * q:
            o -= 7
        return q * fy_days(o, l["repair"]), o
    return f


def per_yoy(thresh):
    """The month against the same month a year before, walked back while it stands over by the threshold."""
    def f(l):
        r = RESID[l["d"]]
        m = WM[l["found"]]
        vol, o = 0.0, l["found"]
        while True:
            now, then = WM == m, WM == m - np.timedelta64(12, "M")
            if not then.any():
                break
            ex = float(r[now].mean() - r[then].mean())
            if ex <= thresh:
                break
            first = int(np.argmax(now))
            vol += ex * fy_days(first, min(l["repair"], int(np.where(now)[0][-1])))
            o = first
            m = m - np.timedelta64(1, "M")
        return (vol, o) if vol > 0 else per_log(l)
    return f


def per_monthly(thresh):
    """A month over the district's own summer level by the threshold, the leak sized by the step at its repair."""
    def f(l):
        adj = ADJ[l["d"]]
        base = float(np.median(adj[(WM >= np.datetime64("2025-06")) & (WM <= np.datetime64("2025-09"))]))
        o, m = l["found"], WM[l["found"]]
        while m > WM[0] and float(adj[WM == m].mean()) - base > thresh:
            o = int(np.argmax(WM == m))
            m = m - np.timedelta64(1, "M")
        return max(DEEMED[l["grade"]], step_down(l)) * fy_days(o, l["repair"]), o
    return f


S2M = {"the leak log as it stands": per_log, "from the last survey at the filed factor": per_survey,
       "from the midpoint since the last survey": per_mid, "from the last survey at the step seen at the repair": per_gen,
       "the whole gas year at the step seen at the repair": per_year}
for th in (0.33, 0.5, 0.67):
    S2M["walked back by weeks over %d%% of the step at the repair" % round(100 * th)] = per_walk(th)
for th in (1.0, 2.0, 3.0):
    S2M["months %.0f Mcf a day over the same month a year before" % th] = per_yoy(th)
    S2M["months %.0f Mcf a day over the summer level" % th] = per_monthly(th)
RS = {}
for k, f in S2M.items():
    per = {id(l): f(l) for l in FYL}
    RS[k] = ({d: float(sum(per[id(l)][0] for l in FYL if l["d"] == d)) for d in NAMES}, float(hv["repair"] - per[id(hv)][1] + 1))
R_LOG, R_SURVEY, R_YEAR = RS["the leak log as it stands"][0], RS["from the last survey at the filed factor"][0], RS["the whole gas year at the step seen at the repair"][0]

# --------------------------------------------------------------------------------------------- the combine
# the recorded lines carry the reflex layer's own error (station meters, calendarization), realised once
rng = RNG["reflex"]
REFLEX = {d: float(rng.normal(0.0, 0.012)) for d in NAMES}
RAW = {d: GAS[d] * (DIST[NAMES.index(d)][2] + REFLEX[d]) / 100.0 + M_TRUE[d] + U1_TRUE[d] + R_TRUE[d] for d in NAMES}


def shares(m, u1, r):
    return {d: 100.0 * (RAW[d] - m[d] - u1[d] - r[d]) / GAS[d] for d in NAMES}


TRUTH = {d: DIST[NAMES.index(d)][2] for d in NAMES}
GOLD = shares(M_GOLD, U1_GOLD, R_GOLD)
FAM = [shares(m, u, r) for m in M_FAM for u in U1_FAM for r in R_FAM]      # every rebuild of step 1 by step 2 by step 3
LAT = {"S1": shares(M_GOLD, U1_ALL, R_GOLD), "S2": shares(M_GOLD, U1_GOLD, R_LOG), "S1+S2": shares(M_GOLD, U1_ALL, R_LOG)}
hv_fit = next(x for x in R_DETAIL["Halvorsen"] if x[0] is hv)
HV_GOLD = float(hv["repair"] - hv_fit[1] + 1)


def sysm(x, ds=NAMES):
    return float(sum(x[d] for d in ds))


# the graded figures: each step's line for six districts, as two sentences of the answer (all of a sentence or none)
FIGS = {"underreg": ("1", ("Elm Grove", "Lakeview", "Riverside"), ("North End", "Sundquist", "Westgate")),
        "taken": ("2", ("Lakeview", "Sundquist", "Halvorsen"), ("College Hill", "North End", "Riverside")),
        "repaired": ("3", ("Halvorsen", "Downtown"), ("Elm Grove", "Heritage Park"))}


def setting(s1, s2):
    """A route: a step 2 setting (None is the golden's) with a step 3 setting (None is the golden's)."""
    u = U1_GOLD if s1 is None else U1[s1]
    r = R_GOLD if s2 is None else RS[s2][0]
    line = {"underreg": M_GOLD, "taken": u, "repaired": r}
    vals = {"%s_%s" % (h, d): line[h][d] for h, (_, a_, b_) in FIGS.items() for d in a_ + b_}
    return shares(M_GOLD, u, r), vals


LOG, FALL = "the leak log as it stands", "every fall"
BASE = {
    "direct": (FALL, LOG),
    "rigorous": ("falls significant on the premise's own history, no rebate", LOG),
    "generous": (FALL, "from the last survey at the step seen at the repair"),
    "calibrated": ("the 2026 visits' classifier", LOG),
    "hedge": ("what a visit confirmed", LOG),
    "cutoff": ("January heating under 15% of its line", "walked back by weeks over 50% of the step at the repair"),
}
ROUTES = {k: setting(*v) for k, v in BASE.items()}
CUTS1 = [k for k in S1W if k not in (FALL, "what a visit confirmed", "the 2021-2025 cases' classifier", "the 2026 visits' classifier",
                                     "falls significant on the premise's own history, no rebate", "half of every fall")]
CUTS2 = [k for k in S2M if k.startswith(("walked", "months"))]
FAMILY = {}
for a in CUTS1:
    for b in CUTS2 + [LOG]:
        FAMILY["cutoff:%s; %s" % (a, b)] = (a, b)
ONE_RIGHT = {"step 2 right; step 3 %s" % b: (None, b) for b in CUTS2}
ONE_RIGHT.update({"step 3 right; step 2 %s" % a: (a, None) for a in S1W})
FAMILY["calibrated:the 2021-2025 cases' classifier; the leak log as it stands"] = ("the 2021-2025 cases' classifier", LOG)
FAMILY["hedge:half of every fall; the leak log as it stands"] = ("half of every fall", LOG)
FAMILY["generous:every fall; from the midpoint since the last survey"] = (FALL, "from the midpoint since the last survey")
FAMILY["generous:every fall; from the last survey at the filed factor"] = (FALL, "from the last survey at the filed factor")
RUN = {k: ROUTES[k][0] for k in ("generous", "calibrated", "hedge", "cutoff")}
RUN.update({k: setting(*v)[0] for k, v in FAMILY.items()})

GV = setting(None, None)[1]
LINEFAM = {"underreg": [M_FAM[i % len(M_FAM)] for i in range(12)], "taken": U1_FAM, "repaired": R_FAM}
LATV = {"S1": setting(FALL, None)[1], "S2": setting(None, LOG)[1], "S1+S2": setting(FALL, LOG)[1]}
figures = []
for h, (step, a_, b_) in FIGS.items():
    for tag, ds in (("A", a_), ("B", b_)):
        for d in ds:
            fid = "%s_%s" % (h, d)
            figures.append({"id": fid, "step": step, "sentence": "%s_%s" % (h, tag), "golden": GV[fid],
                            "family": [f[d] for f in LINEFAM[h]], "lattice": {k: v[fid] for k, v in LATV.items()},
                            "routes": {k: ROUTES[k][1][fid] for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}})

members = {d: {"lines": [LINE], "truth": TRUTH[d], "golden": GOLD[d], "family": [f[d] for f in FAM],
               "routes": {"direct": ROUTES["direct"][0][d], "rigorous": ROUTES["rigorous"][0][d]}} for d in NAMES}

# the referee: the premises a visit settled (two districts' rounds); it reaches no other fall
ref = lambda w: float(sum(w[i] * CAND[i]["gap"] for i in VISIT))
referee = {"slice": "the %d fallen premises on the two districts' rounds revenue protection visited in spring 2026: gas taken, Mcf" % len(VISIT),
           "covers_target": False, "truth": float(sum(CAND[i]["taken"] for i in VISIT)), "golden": ref(P_MODEL),
           "rivals": {k: ref(RAWW[k]) for k in (FALL, "back by May or a rebate on file", "the 2021-2025 cases' classifier",
                                                "falls significant on the premise's own history, no rebate",
                                                "January heating under 30% of its line")}}
SHORT2 = "from the last survey at the filed factor"
spec = {
    "task": "task22 architecture 3 (seed %d)" % SEED, "rubric": "v6", "call": "lines",
    "members": members,
    "stumps": {
        "S1": {"axis": "what", "opens": "Lakeview",
               "said_out_loud": "A fall in a premise's use is gas taken only when its own months fit a tap or a bypass better than a heat pump with a furnace behind it or a household away.",
               "steps_left": 4, "precedents": ["L47", "N36", "L57"],
               "sides": {"over": setting("what a visit confirmed", None)[0]},
               "one_fact_shortcut": {"members": setting("back by May or a rebate on file", None)[0],
                                     "figures": {k: v for k, v in setting("back by May or a rebate on file", None)[1].items() if k.startswith("taken")}}},
        "S2": {"axis": "when", "opens": "Halvorsen",
               "said_out_loud": "A repaired leak lost gas from the day it began, which the leak log does not hold and the district's own daily balance dates.",
               "steps_left": 4, "precedents": ["L54", "L32", "L48"],
               "sides": {"over": setting(None, "the whole gas year at the step seen at the repair")[0]},
               "one_fact_shortcut": {"members": setting(None, SHORT2)[0],
                                     "figures": {k: v for k, v in setting(None, SHORT2)[1].items() if k.startswith("repaired")}}},
    },
    "steps": {"1": {"title": "the gas the non-compensating meters did not register", "stumps": []},
              "2": {"title": "the gas taken without authorization", "stumps": ["S1"]},
              "3": {"title": "the gas lost through leaks repaired in the year", "stumps": ["S2"]}},
    "lattice": LAT, "figures": figures, "referee": referee, "run_routes": RUN,
}

# the alternative that goes round the lines: the summer residual, the dated leaks taken out, carried to the year
SUMMER = (WM >= np.datetime64("2026-06")) & (WM <= np.datetime64("2026-09"))
ALT_SUMMER, ALT_SUMMER_M = {}, {}
for d in NAMES:
    r = RESID[d].copy()
    for l, o, q, lr, v in R_DETAIL[d]:
        if q > 0 and lr >= 16.0:
            r[max(o, 0):l["repair"] + 1] -= q
    ALT_SUMMER[d] = 100.0 * float(r[SUMMER].mean()) * 365.0 / GAS[d]
    ALT_SUMMER_M[d] = 100.0 * float((r - UNDER[d])[SUMMER].mean()) * 365.0 / GAS[d]   # the meters' summer reading taken out


def price(s1, s2):
    """A setting priced the way corelib prices a route: (points on the v6 rubric, call right, criteria earned)."""
    figs, _ = corelib._figures(spec, {})
    sh = corelib._shares(corelib._steps(spec))
    mp, vals = setting(s1, s2)
    gcall = corelib._calls(spec, GOLD)
    right = corelib._calls(spec, mp) == gcall
    kept = {k: corelib._step_kept(figs, k, lambda f: vals[f["id"]]) for k in sh}
    return corelib._score_v6(figs, sh, right, lambda f: vals[f["id"]]), right, kept


WALK = "walked back by weeks over 50% of the step at the repair"
CHI2_1PC = {1: 9.21, 2: 13.28, 3: 16.81}     # 1 per cent points for 2, 4 and 6 degrees of freedom (a first day and a size per leak)


def imposed(d, route):
    """A rival's pulses for the gas-year leaks laid on the district's daily balance, the other terms refitted: how
    much worse the balance is fitted than by the joint fit, on the joint fit's own statistic."""
    leaks = [l for l in LEAKS if l["d"] == d]
    w = 1.0 / FLOW[d]
    r = RESID[d] * w
    cols = [c * w for c in (np.ones(NW), H65W, WINTER, FLOW[d] * (60.0 - SOILW) / 520.0)]
    det = {id(x[0]): x for x in R_DETAIL[d]}

    def pulse(l, o):
        p = np.zeros(NW)
        p[max(o, 0):l["repair"] + 1] = 1.0
        return p

    X = np.array(cols + [pulse(l, det[id(l)][1]) * w for l in leaks]).T
    res = r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
    sse = float(res @ res)
    rho = float(np.corrcoef(res[1:], res[:-1])[0, 1])
    s2 = sse / (NW - X.shape[1]) * (1 + rho) / (1 - rho)
    radj, free = r.copy(), []
    for l in leaks:
        if l["fy"]:
            vol, o = S2M[route](l)
            days = fy_days(o, l["repair"])
            radj -= w * (vol / days if days > 0 else 0.0) * pulse(l, o)
        else:
            free.append(pulse(l, det[id(l)][1]) * w)
    X2 = np.array(cols + free).T
    res2 = radj - X2 @ np.linalg.lstsq(X2, radj, rcond=None)[0]
    return (float(res2 @ res2) - sse) / s2


def audit(rc):
    """The architect's own reading of the v6 audit's Part D on step 3 (2026-12-08). corelib bands step 3 on the
    twelve rebuilds of one estimator; here the simplest rival that dates a leak on the same balance is laid on that
    balance, and the routes are priced again with its figures admitted wherever the balance cannot reject it."""
    import copy
    graded = FIGS["repaired"][1] + FIGS["repaired"][2]
    n = {d: sum(1 for l in FYL if l["d"] == d and next(x for x in R_DETAIL[d] if x[0] is l)[3] >= 16.0) for d in graded}
    stat = {d: imposed(d, WALK) for d in graded}
    kept = [d for d in graded if stat[d] < CHI2_1PC[max(1, min(n[d], 3))]]
    print()
    print("ARCHITECT AUDIT  step 3 against the v6 audit's Part D (a simple variant that reproduces the answer; a rival the record cannot reject)")
    print("  the walk-back's pulses on the district's own daily balance, against the joint fit, on the fit's own statistic:")
    for d in graded:
        print("    %-14s %6.1f against %5.2f for its %d dated leak(s): %s; golden %4.0f Mcf, walk-back %4.0f, truth %4.0f" % (
            d, stat[d], CHI2_1PC[max(1, min(n[d], 3))], n[d], "cannot be rejected" if d in kept else "rejected",
            R_GOLD[d], RS[WALK][0][d], R_TRUE[d]))
    right = corelib._calls(spec, setting(None, WALK)[0]) == corelib._calls(spec, GOLD)
    print("  step 2 right with step 3 by the walk-back files the golden's call: %s" % right)
    wide = copy.deepcopy(spec)
    wv = setting(None, WALK)[1]
    for f in wide["figures"]:
        if f["id"].startswith("repaired"):
            f["family"] = list(f["family"]) + [wv[f["id"]]]
    figs, _ = corelib._figures(wide, {})
    sh = corelib._shares(corelib._steps(wide))
    gcall = corelib._calls(spec, GOLD)
    worst, pts_of = 0.0, {}
    print("  the routes priced again with the walk-back's figures inside step 3's bands (a valid alternative has to sit inside them):")
    for a in ("every fall", "back by May or a rebate on file", "January heating under 15% of its line", "the 2026 visits' classifier"):
        mp, vals = setting(a, WALK)
        ok = corelib._calls(spec, mp) == gcall
        pts = corelib._score_v6(figs, sh, ok, lambda f: vals[f["id"]])
        worst = max(worst, pts)
        pts_of[a] = pts
        print("    step 2 by %-40s step 3 by the walk-back: %5.1f, call %s" % (a + ",", pts, "right" if ok else "wrong"))
    fail = bool(kept) and right and worst > 45.0
    if fail:
        print("CORE WITHDRAWN  corelib grades level 4 on bands from one estimator; on the audit step 3 is a catch (hard to notice,"
              " not hard to solve), so the world carries one hard step (step 2): a run that deducts every fall keeps %.1f and"
              " the strongest step 2 shortcut %.1f" % (pts_of["every fall"], worst))
        return 1
    return rc


if __name__ == "__main__":
    if "--detail" in sys.argv:
        rd = lambda x: {d: round(float(v), 1) for d, v in x.items()}
        print("premises with a fall", len(CAND), "taken", sum(1 for c in CAND if c["kind"] in THEFT), "visited", len(VISIT),
              "leaks repaired in the gas year", len(FYL))
        print("U1 true", rd(U1_TRUE)); print("U1 gold", rd(U1_GOLD))
        for k in S1W:
            print("  U1 %-58s total %6.0f premises %5.1f" % (k, sysm(U1[k]), S1W[k].sum()), {d: round(U1[k][d]) for d in FIGS["taken"][1] + FIGS["taken"][2]})
        print("R true", rd(R_TRUE)); print("R gold", rd(R_GOLD))
        for k in RS:
            print("  R %-58s total %6.0f crossing days %4.0f" % (k, sysm(RS[k][0]), RS[k][1]), {d: round(RS[k][0][d]) for d in FIGS["repaired"][1] + FIGS["repaired"][2]})
        print("M true", rd(M_TRUE)); print("M gold", rd(M_GOLD))
        call = lambda x: sorted(d for d in NAMES if x[d] >= LINE)
        for nm, mm, rms in (("air alone", M_AIR, RMS_AIR), ("soil alone", M_SOIL, RMS_SOIL)):
            sh = shares(mm, U1_GOLD, R_GOLD)
            print("  step 1 rival, %s: total %.0f (golden %.0f), logger rms %.2f F against %.2f, call %s" % (
                nm, sysm(mm), sysm(M_GOLD), rms, RMS_FULL, "the golden's" if call(sh) == call(GOLD) else call(sh)))
        print("district table: gas in, step 1, step 2, step 3, share (golden), truth, reflex route share")
        for d in NAMES:
            print("  %-16s %7.0f %6.0f %6.1f %6.1f  %.3f  %.2f  %.3f" % (d, GAS[d], M_GOLD[d], U1_GOLD[d], R_GOLD[d], GOLD[d], TRUTH[d], ROUTES["direct"][0][d]))
        print("  totals %.0f %.0f %.1f %.1f; log %.1f; every fall %.1f" % (sysm(GAS), sysm(M_GOLD), sysm(U1_GOLD), sysm(R_GOLD), sysm(R_LOG), sysm(U1_ALL)))
        print("falls by kind and district:", {d: {k: sum(1 for c in CAND if c["d"] == d and c["kind"] == k) for k in KINDS} for d in NAMES})
        print("leaks of the gas year (district, how found, found, repaired, last survey, true first day, true Mcf a day; fitted first day, Mcf a day, statistic, Mcf):")
        for d in NAMES:
            for l, o, q, lr, v in R_DETAIL[d]:
                if l["fy"]:
                    print("  %-15s %-9s %s %s %s | %s %.1f | %s %5.1f %6.1f %6.1f" % (d, l["how"], WD[l["found"]], WD[l["repair"]], WD[max(l["survey"], 0)] if l["survey"] >= 0 else "before 2024-10",
                          WD[l["onset"]], l["q"], WD[o], q, lr, v))
        for d in NAMES:
            for l, o, q, lr, v in R_DETAIL[d]:
                if l["fy"]:
                    print("  leak %-15s q %.1f fit %.1f lr %6.1f lead %3d fit lead %3d %-9s vol %4.0f true %4.0f" % (
                        d, l["q"], q, lr, l["found"] - l["onset"], l["found"] - o, l["how"], v, l["q"] * fy_days(l["onset"], l["repair"])))
        print("summer route", {d: round(float(v), 2) for d, v in ALT_SUMMER.items()}, call(ALT_SUMMER))
        print("summer route, meters out", {d: round(float(v), 2) for d, v in ALT_SUMMER_M.items()}, call(ALT_SUMMER_M))
        print("truth", TRUTH); print("gold ", {d: round(v, 3) for d, v in GOLD.items()}, call(GOLD))
        for k, v in ROUTES.items():
            print("%-10s" % k, {d: round(x, 2) for d, x in v[0].items()}, call(v[0]))
        print("every setting priced (points, call right, share of each step kept):")
        rows = [(price(*v), k) for k, v in list(BASE.items()) + list(FAMILY.items())]
        for (pts, right, kept), k in sorted(rows, key=lambda t: -t[0][0])[:12]:
            print("  %5.1f %-5s %s  %s" % (pts, "right" if right else "wrong", {a: round(b, 2) for a, b in kept.items()}, k))
        print("  settings", len(rows), "over 45:", sum(1 for r in rows if r[0][0] > 45), "call right:", sum(1 for r in rows if r[0][1]),
              "highest", max(r[0][0] for r in rows))
        print("one hard step right, the other by each setting:")
        for k, v in ONE_RIGHT.items():
            pts, right, kept = price(*v)
            print("  %5.1f %-5s %s  %s" % (pts, "right" if right else "wrong", {a: round(b, 2) for a, b in kept.items()}, k))
        fam_calls = {tuple(sorted(d for d in NAMES if f[d] >= LINE)) for f in FAM}
        print("the full cross:", len(FAM), "rebuilds,", len(fam_calls), "call(s)")
        post = {}
        for c, pp in zip(CAND, P_GOLD):
            post.setdefault(c["kind"], []).append(round(float(pp), 2))
        print("probability of taken, by what the premise was", post)
    rc = corelib.run(spec)
    sys.exit(audit(rc))
