#!/usr/bin/env python3
"""task6 architecture 8: the core, proved on the world's own arrays before any pack exists.

Brynmor Housing, a housing association with six lettings areas, takes its gas heating work in-house on 1 January
2027, when the contractor framework ends. The board wants the number of heating engineers each area needs in 2027:
the year's engineer-hours over one engineer's productive year (1,480 hours), rounded up. The hours add over three
kinds of job, each priced at a filed standard time, and each kind is one independent step on its own records:

  step 1 (hard, S1)  end-of-life replacements of the boilers handed over when the heat lease ends on 31 December
                     2026 (the owned stock's replacements stay with the capital programme's installer). The lessor's
                     removal history is not the association's; the only failure record is the association's own
                     register. A boiler fails sooner the more gas its home burns, and the lessor took the homes that
                     burn most, so the chance of failing is fitted on the register's boiler-years in age and the
                     home's yearly gas use together, and read at each handed-over boiler's 2027 age and use. An age
                     table, with or without an area level, prices them as average homes.
  step 2 (hard, S2)  repairs raised by the annual safety check. A check records fewer defects when the engineer's
                     day is long (the day's list is built by counting each engineer's checks per date) and when a
                     contractor does it; the contractor runs the long lists and works four areas alone, so each
                     effect read on its own carries the other and the areas' own level. From 2027 every check is
                     in-house on a list of nine, so the defects a check finds are read at that condition: one joint
                     fit of area, who checked and the length of the day.
  step 3 (hard, S3)  fault call-outs on the heat pumps commissioned by December 2026, when the grant round ends. A
                     call-out belongs to its unit, a unit draws call-outs over its first three years, and the
                     call-outs per unit rose with the unit generations until 2024. The 2027 figure is each quarter's
                     units times its own call-outs per unit (young cohorts completed at equal age) times the lag
                     profile; the call-out series carried forward from itself follows the installs that have
                     stopped.

The area's engineer-hours (the combine) are graded only as the call. Nothing here reads a prompt or solves a task:
it simulates the process that writes the files and runs named estimators on what the files will hold. Standard
library and numpy only. --detail prints the tables the design note quotes.
"""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 60801
AREAS = ("Bryn Heulog", "Cwm Tawel", "Glan-y-Don", "Maes Derw", "Pen-y-Bryn", "Tan-y-Coed")
NA = len(AREAS)
STREAMS = ("fleet", "checks", "callouts")


def area_rng(stream, a):
    """One generator per record and area, so one area's size never moves another area's draws."""
    return np.random.default_rng([SEED, STREAMS.index(stream), a])
DETAIL = "--detail" in sys.argv

# ---------------------------------------------------------------------------------------------- filed constants
GO_LIVE, CUT, TARGET = 2016, 2026, 2027            # register go-live (1 January), last full year on file, the year staffed
HOURS = {"replacement": 14.0, "repair": 2.0, "callout": 2.5}   # the schedule of standard times (hours per job)
ENGINEER_HOURS = 1480.0                             # one engineer's productive hours a year (the workforce standard)
LIST_STD = 9                                        # the 2027 workforce standard: a day's list of nine checks

# ---------------------------------------------------------------------------------------------- step 1: the fleet
HOMES = np.array([6400, 6300, 6900, 3100, 5700, 6950])       # homes with a gas boiler (one safety check a year each)
LEASED = np.array([900, 800, 3400, 1300, 700, 700])       # of them, boilers on the heat lease that ends 31 Dec 2026
OWNED = HOMES - LEASED
LEASE_YEARS = (2009, 2013)                                    # the lessor fitted its boilers in these years
# when each area's homes first got a gas boiler (the estates' ages): (first year, last year)
FIRST = [(1976, 1990), (1998, 2011), (2003, 2015), (1978, 2004), (2003, 2015), (1975, 1988)]
L0, AL, BE = 0.004, 0.0009, 0.165                   # hazard by age: random failures plus wear-out (Gompertz-Makeham)
THETA = 1.90                                         # a boiler that burns more gas wears faster: hazard times use^theta
USE_SD = 0.30                                        # spread of a home's yearly gas use about its group's level (log)
USE_AREA = np.array([1.0, 0.94, 1.02, 1.06, 0.95, 1.05])    # an area's owned homes against the fleet's level
USE_LEASE = 1.36                                     # the lessor took on the homes that burned most gas
NEW_HOMES, NEW_USE = 0.06, 0.80                      # owned homes first let since the go-live, and their use (newer fabric)
AMAX = 46


def base_true(age):
    return L0 + AL * np.exp(BE * np.asarray(age, float))


def p_true(age, use):
    return np.minimum(base_true(age) * np.asarray(use, float) ** THETA, 0.9)


def simulate_fleet():
    """Every owned boiler ever fitted: area, fitted year, removed year (0 while in service at the end of CUT), with
    the home's yearly gas use against the fleet's level; and the leased boilers that return at the handover: area,
    fitted year, the home's use. A leased boiler condemned during the term left the lease (the lessor's record, not
    the association's) and the home's next boiler was the association's own, on its register from the day it was
    fitted, so the boilers that return are the lease's first fittings still in service, and nothing on file counts
    the ones that went. Homes first let since the go-live (new homes, each with a new boiler) join the register the
    same way, with no boiler before theirs."""
    rows, uses, lease, luse = [], [], [], []
    for a in range(NA):
        rng = area_rng("fleet", a)
        # the lease: boilers fitted LEASE_YEARS in the homes that burn most; the first M of them, M set so that the
        # ones still in service at the end of CUT number LEASED[a]
        n0 = int(LEASED[a] * 1.6)
        li = rng.integers(LEASE_YEARS[0], LEASE_YEARS[1] + 1, n0)
        lu = USE_AREA[a] * USE_LEASE * np.exp(rng.normal(-0.5 * USE_SD ** 2, USE_SD, n0))
        gone = np.zeros(n0, int)
        for y in range(LEASE_YEARS[0], CUT + 1):
            fail = (gone == 0) & (li < y) & (rng.random(n0) < p_true(y - li, lu))
            gone[fail] = y
        m = int(np.nonzero(gone == 0)[0][LEASED[a] - 1]) + 1
        back, went = np.nonzero(gone[:m] == 0)[0], np.nonzero(gone[:m] > 0)[0]
        lease.append(np.column_stack([np.full(back.size, a), li[back]]))
        luse.append(lu[back])
        # the owned stock: the homes on the association's own boilers throughout, the homes first let since the
        # go-live, and the homes whose leased boiler went (owned from the year it went)
        n_new = int(round(NEW_HOMES * OWNED[a]))
        n_old = OWNED[a] - n_new - went.size
        inst = np.concatenate([rng.integers(FIRST[a][0], FIRST[a][1] + 1, n_old),
                               rng.integers(GO_LIVE, CUT + 1, n_new), gone[went]])
        u = np.concatenate([USE_AREA[a] * np.exp(rng.normal(-0.5 * USE_SD ** 2, USE_SD, n_old)),
                            USE_AREA[a] * NEW_USE * np.exp(rng.normal(-0.5 * USE_SD ** 2, USE_SD, n_new)),
                            lu[went]])
        for y in range(1975, CUT + 1):
            fail = (inst < y) & (rng.random(OWNED[a]) < p_true(y - inst, u))
            idx = np.nonzero(fail)[0]
            rows.append(np.column_stack([np.full(idx.size, a), inst[idx], np.full(idx.size, y)]))
            uses.append(u[idx])
            inst[idx] = y                             # the replacement is fitted the same year
        rows.append(np.column_stack([np.full(OWNED[a], a), inst, np.zeros(OWNED[a], int)]))
        uses.append(u)
    return np.vstack(rows), np.concatenate(uses), np.vstack(lease), np.concatenate(luse)


FLEET, FLEET_USE, HANDOVER, HAND_USE = simulate_fleet()
_keep = (FLEET[:, 2] == 0) | (FLEET[:, 2] >= GO_LIVE)
REG, REG_USE = FLEET[_keep], FLEET_USE[_keep]                       # what the register holds, and the homes' gas use
_ins = REG[:, 2] == 0
IN_SERVICE, IN_USE = REG[_ins], REG_USE[_ins]
AGE27 = np.minimum(TARGET - IN_SERVICE[:, 1], AMAX)
AGE27_H = np.minimum(TARGET - HANDOVER[:, 1], AMAX)


def boiler_years(entry="golive", first_year=GO_LIVE, cohort_from=None):
    """One row per boiler-year at risk on the register: age, the home's use, removed that year, area. entry
    "golive": at risk from the later of the fitting and first_year (delayed entry: the survival reflex's table
    from the fitting date, entry "fitting", also counts the years before the go-live, in which no boiler on the
    register could have failed)."""
    keep = np.ones(len(REG), bool) if cohort_from is None else REG[:, 1] >= cohort_from
    inst, rem, use, area = REG[keep, 1], REG[keep, 2], REG_USE[keep], REG[keep, 0]
    A, U, E, R = [], [], [], []
    for y in range(1975 if entry == "fitting" else first_year, CUT + 1):
        risk = (inst < y) & ((rem == 0) | (rem >= y))
        A.append(np.minimum(y - inst[risk], AMAX))
        U.append(use[risk])
        E.append((rem[risk] == y) & (y >= first_year))
        R.append(area[risk])
    return np.concatenate(A), np.concatenate(U), np.concatenate(E).astype(float), np.concatenate(R)


BY = boiler_years()


def age_bands(width, top=38):
    edges = list(range(1, top, width)) + [top, AMAX + 1]
    idx = np.zeros(AMAX + 1, int)
    for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        idx[lo:hi] = i
    return idx, len(edges) - 1


def fit_hazard(by=BY, width=1, use="power", theta=None, clock="age", groups=10):
    """Occurrence over exposure by age band with the home's gas use beside it. use "none": age only; "power":
    hazard = base(age) x use^theta, theta by Poisson likelihood (or fixed when given); "deciles": a free level for
    each tenth of the homes by use. clock "effective": age times use as the clock (the far end). Returns a function
    (age, use) -> chance of failing in the year."""
    A, U, E, _ = by
    if clock == "effective":
        A = np.minimum(np.round(A * U).astype(int), AMAX)
        A = np.maximum(A, 1)
    idx, nb = age_bands(width)
    g = idx[A]
    if use == "deciles":
        cuts = np.quantile(REG_USE, np.linspace(0, 1, groups + 1)[1:-1])
        q = np.searchsorted(cuts, U)
        f = np.ones(groups)
        for _ in range(40):
            base = np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=f[q], minlength=nb), 1e-9)
            f = np.bincount(q, weights=E, minlength=groups) / np.maximum(np.bincount(q, weights=base[g], minlength=groups), 1e-9)
            f = f / np.average(f, weights=np.bincount(q, minlength=groups))
        base = np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=f[q], minlength=nb), 1e-9)
        return lambda a, u: np.minimum(_fill(base)[idx[a]] * f[np.searchsorted(cuts, u)], 0.9)
    if use == "quadratic":
        lu, th = np.log(U), np.array([1.0, 0.0])
        Z = np.column_stack([lu, lu * lu])
        for _ in range(40):
            w = np.exp(Z @ th)
            base = np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-9)
            mu = base[g] * w
            th = th + np.linalg.solve(Z.T @ (Z * mu[:, None]), Z.T @ (E - mu))
        w = np.exp(Z @ th)
        base = _fill(np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-9))
        return lambda a, u: np.minimum(base[idx[a]] * np.exp(th[0] * np.log(u) + th[1] * np.log(u) ** 2), 0.9)
    th = 0.0 if use == "none" or clock == "effective" else (theta if theta is not None else 1.0)
    lu = np.log(U)
    for _ in range(30 if (use == "power" and theta is None and clock == "age") else 1):
        w = np.exp(th * lu)
        base = np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-9)
        mu = base[g] * w
        if use == "power" and theta is None and clock == "age":
            th = th + ((E - mu) * lu).sum() / (mu * lu * lu).sum()
    w = np.exp(th * lu)
    base = _fill(np.bincount(g, weights=E, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-9))
    if clock == "effective":
        return lambda a, u: np.minimum(base[idx[np.clip(np.round(a * u).astype(int), 1, AMAX)]], 0.9)
    f = lambda a, u, base=base, th=th: np.minimum(base[idx[a]] * np.asarray(u, float) ** th, 0.9)
    f.theta = th
    return f


def _fill(base):
    out, last = base.copy(), 0.0
    for i in range(out.size):                         # an empty band carries the band below
        if not np.isfinite(out[i]) or out[i] <= 0:
            out[i] = last
        last = out[i]
    return out


def at_ages(f):
    """Expected 2027 end-of-life replacements by area, each boiler read at its 2027 age and its home's use:
    (owned, handed over)."""
    own = np.bincount(IN_SERVICE[:, 0], weights=f(AGE27, IN_USE), minlength=NA)
    hand = np.bincount(HANDOVER[:, 0], weights=f(AGE27_H, HAND_USE), minlength=NA)
    return own, hand


REM_BY_YEAR = np.array([[int(((REG[:, 0] == a) & (REG[:, 2] == y)).sum()) for y in range(GO_LIVE, CUT + 1)]
                        for a in range(NA)])                     # the register's removals by area and year
HIST3 = REM_BY_YEAR[:, -3:].mean(axis=1)                         # the last three years' removals a year
PER_BOILER = HIST3 / OWNED                                       # per owned boiler


def area_effects():
    """Age bands with a level for each area beside them (indirect standardisation): the group effect a reviewer
    adds, which gives each handed-over boiler its area's level."""
    f0 = fit_hazard(use="none")
    A, U, E, R = BY
    k = np.bincount(R, weights=E, minlength=NA) / np.bincount(R, weights=f0(A, U), minlength=NA)
    own = np.bincount(IN_SERVICE[:, 0], weights=f0(AGE27, IN_USE), minlength=NA) * k
    hand = np.bincount(HANDOVER[:, 0], weights=f0(AGE27_H, HAND_USE), minlength=NA) * k
    return own, hand


def use_split(q):
    """A cut in place of the fit: the homes split at the q-th quantile of use, age rates (three-year bands) read
    inside each half."""
    A, U, E, R = BY
    cut = np.quantile(REG_USE, q)
    own, hand = np.zeros(NA), np.zeros(NA)
    for side in (0, 1):
        m = (U > cut) == bool(side)
        f = fit_hazard(by=(A[m], U[m], E[m], R[m]), width=3, use="none")
        mo, mh = (IN_USE > cut) == bool(side), (HAND_USE > cut) == bool(side)
        own += np.bincount(IN_SERVICE[mo, 0], weights=f(AGE27[mo], IN_USE[mo]), minlength=NA)
        hand += np.bincount(HANDOVER[mh, 0], weights=f(AGE27_H[mh], HAND_USE[mh]), minlength=NA)
    return own, hand


F_GOLD = fit_hazard()
BY18 = boiler_years(first_year=2018)
_forms = {"golden": F_GOLD, "band2": fit_hazard(width=2), "band3": fit_hazard(width=3),
          "from2018": fit_hazard(by=BY18), "from2018b2": fit_hazard(by=BY18, width=2),
          "twentieths": fit_hazard(use="deciles", groups=20), "quadratic": fit_hazard(use="quadratic"),
          "deciles": fit_hazard(use="deciles"),
          # the routes
          "age_only": fit_hazard(use="none"),                    # the period table by age, the use never brought in
          "proportional": fit_hazard(theta=1.0),                 # the fix once named: failures in proportion to use
          "effective": fit_hazard(clock="effective"),            # the far end: age times use as the clock
          "fitting": fit_hazard(by=boiler_years("fitting"), use="none")}   # the survival reflex: from the fitting date
S1O = {k: at_ages(f)[0] for k, f in _forms.items()}              # owned
S1H = {k: at_ages(f)[1] for k, f in _forms.items()}              # handed over
S1O["truth"] = np.bincount(IN_SERVICE[:, 0], weights=p_true(AGE27, IN_USE), minlength=NA)
S1H["truth"] = np.bincount(HANDOVER[:, 0], weights=p_true(AGE27_H, HAND_USE), minlength=NA)
S1O["prorata"], S1H["prorata"] = HIST3.copy(), PER_BOILER * LEASED      # the register's removals per boiler, on every boiler
S1O["area_fx"], S1H["area_fx"] = area_effects()
S1_CUTS_OH = {"use split at the %d%% point" % int(100 * q): use_split(q) for q in (0.5, 0.67, 0.75, 0.9)}
S1O["cutoff"], S1H["cutoff"] = S1_CUTS_OH["use split at the 67% point"]
S1O["over"], S1H["over"] = S1O["effective"], S1H["effective"]
# The heating engineers' replacements in 2027 are the handed-over boilers' (the owned stock's replacements stay with
# the capital programme's installer, the filed scope): step 1's figure is the member's whole first stream.
S1 = {k: S1H[k] for k in S1H}
S1_CUTS_H = {k: v[1] for k, v in S1_CUTS_OH.items()}
S1_CUTS = S1_CUTS_H


def s1_admit(f):
    """The printed admission test of step 1's forms: the register's removals 2016 to 2026 by fifth of the homes'
    gas use against the form's expected (chi-square on five groups; refuse above CHI_CRIT)."""
    A, U, E, _ = BY
    cuts = np.quantile(REG_USE, [0.2, 0.4, 0.6, 0.8])
    q = np.searchsorted(cuts, U)
    o, e = np.bincount(q, weights=E, minlength=5), np.bincount(q, weights=f(A, U), minlength=5)
    return float(((o - e) ** 2 / e).sum())


def s1_admit_top(f):
    """The second printed test, where the handed-over homes sit: the top fifth of the register's boiler-years by gas
    use, split into four twentieths, removals against the form's expected (refuse above TOP_CRIT)."""
    A, U, E, _ = BY
    cuts = np.quantile(REG_USE, [0.8, 0.85, 0.9, 0.95])
    q = np.searchsorted(cuts, U)
    o, e = np.bincount(q, weights=E, minlength=5)[1:], np.bincount(q, weights=f(A, U), minlength=5)[1:]
    return float(((o - e) ** 2 / e).sum())


S1_CHI = {k: s1_admit(f) for k, f in _forms.items()}
S1_TOP = {k: s1_admit_top(f) for k, f in _forms.items()}
CHI_CRIT = 15.1                                       # chi-square, 5 groups, 1 per cent
TOP_CRIT = 13.3                                       # chi-square, 4 groups, 1 per cent

# ---------------------------------------------------------------------------------------------- step 2: the checks
PREV = np.array([0.15, 0.118, 0.096, 0.141, 0.168, 0.176])       # defects a check at the standard finds, per check
INHOUSE = np.array([0.0, 0.0, 0.5, 0.05, 0.0, 0.0])            # the share of checks the association's own team did
CONTR = 1.0 - INHOUSE                                             # (three areas have always been contracted out)
KAPPA, GAMMA = 0.80, 0.075                                         # a contractor's check; each further check on the day
LOADS = np.arange(4, 15)
W_IN = np.array([18, 26, 24, 16, 9, 4, 2, 1, 0, 0, 0]) / 100.0     # in-house days by list length 4..14 (checks fitted
#                                                                    around repairs: short lists, so nine is a step up)
W_CO = np.array([0, 0, 0, 2, 6, 12, 18, 21, 19, 14, 8]) / 100.0    # contractor days by list length
YEARS_CHK = 5                                                      # the checks of 2022 to 2026


def simulate_checks():
    """Engineer-days, checks and defects recorded by area, who checked (0 in-house, 1 contractor) and the length of
    the day's list. Whole days are drawn: a day carries its list of L checks in one area for one employer, so the
    checks on lists of L are L times the days, and a day's list is rebuilt from the visits by engineer and date."""
    d = np.zeros((NA, 2, LOADS.size), int)
    y = np.zeros_like(d)
    for a in range(NA):
        rng = area_rng("checks", a)
        tot = HOMES[a] * YEARS_CHK
        nc = int(round(tot * CONTR[a]))
        for t, w, m in ((0, W_IN, tot - nc), (1, W_CO, nc)):
            if m == 0:
                continue
            d[a, t] = rng.multinomial(int(round(m / (w * LOADS).sum())), w)
            det = (KAPPA if t else 1.0) * np.exp(-GAMMA * (LOADS - LIST_STD))
            y[a, t] = rng.binomial(d[a, t] * LOADS, PREV[a] * det)
    return d * LOADS[None, None, :], y, d


CHK_N, CHK_Y, CHK_D = simulate_checks()
CHECKS_2027 = HOMES.astype(float)                    # one check a home in 2027
BOTH = [a for a in range(NA) if CHK_N[a, 0].sum() > 0 and CHK_N[a, 1].sum() > 0]
RICH = [a for a in BOTH if 0.15 <= CHK_N[a, 0].sum() / CHK_N[a].sum() <= 0.85]     # both kinds of check in numbers


def glm(X, yv, nv, link="log", iters=80):
    b = np.zeros(X.shape[1])
    r = yv.sum() / nv.sum()
    b[:NA] = np.log(r) if link == "log" else np.log(r / (1 - r))
    for _ in range(iters):
        eta = X @ b
        if link == "log":
            mu = nv * np.exp(eta)
            W, g = mu, yv - mu
        else:
            pr = 1.0 / (1.0 + np.exp(-eta))
            mu = nv * pr
            W, g = mu * (1 - pr), yv - mu
        b = b + np.linalg.solve(X.T @ (X * W[:, None]) + 1e-10 * np.eye(X.shape[1]), X.T @ g)
    return b


def fit_checks(load="linear", link="log", contractor=True):
    """Recorded defects fitted jointly on area, who checked and the length of the day; returns each area's rate at
    the 2027 condition (in-house, a list of LIST_STD) and the fitted effects. Every load term is zero at LIST_STD,
    so the area terms are the rate at the 2027 condition."""
    cells = [(a, t, j) for a in range(NA) for t in range(2) for j in range(LOADS.size) if CHK_N[a, t, j] > 0]
    nv = np.array([CHK_N[c] for c in cells], float)
    yv = np.array([CHK_Y[c] for c in cells], float)
    cols = [np.array([1.0 if c[0] == a else 0.0 for c in cells]) for a in range(NA)]
    T = np.array([float(c[1]) for c in cells])
    L = np.array([LOADS[c[2]] for c in cells], float) - LIST_STD
    if contractor:
        cols.append(T)
    if load == "linear":
        cols.append(L)
    elif load == "quadratic":
        cols += [L, L * L]
    elif load == "interaction":
        cols += [L * (1 - T), L * T]
    elif load == "bands":
        for lo, hi in ((-5, -4), (-3, -3), (-2, -2), (-1, -1), (1, 1), (2, 2), (3, 3), (4, 5)):
            cols.append(((L >= lo) & (L <= hi)).astype(float))
    X = np.column_stack(cols)
    b = glm(X, yv, nv, link)
    rate = np.exp(b[:NA]) if link == "log" else 1.0 / (1.0 + np.exp(-b[:NA]))
    return rate, b


def face_rate(mask=None):
    n = CHK_N if mask is None else CHK_N * mask
    y = CHK_Y if mask is None else CHK_Y * mask
    return y.sum(axis=(1, 2)) / np.maximum(n.sum(axis=(1, 2)), 1)


def marginal_double():
    """Each effect read on its own table and both applied: the contractor ratio inside the areas where both kinds
    of check are done in numbers, the fall per extra check on the day from the rate by list length over every check."""
    ratio = float(np.mean([(CHK_Y[a, 1].sum() / CHK_N[a, 1].sum()) / (CHK_Y[a, 0].sum() / CHK_N[a, 0].sum())
                           for a in RICH]))
    nl, yl = CHK_N.sum(axis=(0, 1)), CHK_Y.sum(axis=(0, 1))
    keep = nl > 0
    slope = np.polyfit(LOADS[keep], np.log(yl[keep] / nl[keep]), 1, w=np.sqrt(nl[keep]))[0]
    adj = np.zeros(NA)
    f = (ratio ** np.array([0, 1])[:, None]) * np.exp(slope * (LOADS - LIST_STD))[None, :]
    for a in range(NA):
        adj[a] = CHK_Y[a].sum() / (CHK_N[a] * f).sum()
    return adj, ratio, slope, f


def clean_cell(lo=LIST_STD, hi=LIST_STD):
    """The filter once both effects are named: only the checks on lists of lo to hi, the in-house ones where an
    area has a hundred or more of them, the contractor's where it has not."""
    sel = (LOADS >= lo) & (LOADS <= hi)
    n_in, y_in = CHK_N[:, 0, sel].sum(axis=1), CHK_Y[:, 0, sel].sum(axis=1)
    n_all, y_all = CHK_N[:, :, sel].sum(axis=(1, 2)), CHK_Y[:, :, sel].sum(axis=(1, 2))
    return np.where(n_in >= 100, y_in / np.maximum(n_in, 1), y_all / np.maximum(n_all, 1))


def stratified(lo=LIST_STD - 1, hi=LIST_STD + 1):
    """A valid route without a fitted line: inside lists of lo to hi, the contractor's rate over the in-house rate
    where both are done in numbers, then every area's contractor checks on those lists divided by that ratio (the
    in-house checks as they stand where an area has a thousand or more of them on those lists)."""
    sel = (LOADS >= lo) & (LOADS <= hi)
    k = float(np.mean([(CHK_Y[a, 1, sel].sum() / CHK_N[a, 1, sel].sum()) / (CHK_Y[a, 0, sel].sum() / CHK_N[a, 0, sel].sum())
                       for a in RICH]))
    n_in, y_in = CHK_N[:, 0, sel].sum(axis=1), CHK_Y[:, 0, sel].sum(axis=1)
    n_co, y_co = CHK_N[:, 1, sel].sum(axis=1), CHK_Y[:, 1, sel].sum(axis=1)
    return np.where(n_in >= 1000, y_in / np.maximum(n_in, 1), y_co / np.maximum(n_co, 1) / k)


def load_cut(k):
    """Days over k checks dropped, the rest read as recorded."""
    mask = np.zeros_like(CHK_N)
    mask[:, :, LOADS <= k] = 1
    n = (CHK_N * mask).sum(axis=(1, 2))
    return np.where(n > 200, face_rate(mask), face_rate())


S2R = {"truth": PREV.copy(),
       "golden": fit_checks()[0],
       "logit": fit_checks(link="logit")[0], "bands": fit_checks(load="bands")[0],
       "quadratic": fit_checks(load="quadratic")[0], "interaction": fit_checks(load="interaction")[0],
       "bands_logit": fit_checks(load="bands", link="logit")[0],
       "face": face_rate(),
       "type_only": fit_checks(load="none")[0],          # area and who checked, the day's list never built
       "load_only": fit_checks(contractor=False)[0],
       "double": marginal_double()[0],
       "clean": clean_cell(LIST_STD - 1, LIST_STD + 1),
       "stratified": stratified()}
S2_CUTS = {"lists of %d or fewer" % k: load_cut(k) for k in (8, 9, 10, 11, 12)}
S2_CLEAN = {"in-house, lists of %d to %d" % k: clean_cell(*k) for k in ((9, 9), (8, 10), (7, 11), (4, 14))}
S2R["cutoff"] = S2_CUTS["lists of 10 or fewer"]
S2 = {k: v * CHECKS_2027 for k, v in S2R.items()}
S2_CUTS_J = {k: v * CHECKS_2027 for k, v in list(S2_CUTS.items()) + list(S2_CLEAN.items())}
_b = fit_checks()[1]
S2_FIT = {"contractor": float(np.exp(_b[NA])), "per check on the day": float(_b[NA + 1])}


def s2_flatness(kind):
    """The falsification check on the checks' own record: inside the areas with both kinds of check, the adjusted
    rate on lists of twelve or more over the adjusted rate on lists of nine or fewer (1.0 if the adjustment has
    taken the length of the day and who checked out)."""
    if kind == "golden":
        b = fit_checks()[1]
        f = np.exp(b[NA] * np.array([0, 1])[:, None] + b[NA + 1] * (LOADS - LIST_STD)[None, :])
    elif kind == "face":
        f = np.ones((2, LOADS.size))
    elif kind == "type_only":
        b = fit_checks(load="none")[1]
        f = np.exp(b[NA] * np.array([0, 1])[:, None]) * np.ones((1, LOADS.size))
    elif kind == "double":
        f = marginal_double()[3]
    hi, lo = LOADS >= 12, LOADS <= 9
    num = sum(CHK_Y[a][:, hi].sum() for a in BOTH) / sum((CHK_N[a] * f)[:, hi].sum() * S2R["golden"][a] for a in BOTH)
    den = sum(CHK_Y[a][:, lo].sum() for a in BOTH) / sum((CHK_N[a] * f)[:, lo].sum() * S2R["golden"][a] for a in BOTH)
    return float(num / den)


# ---------------------------------------------------------------------------------------------- step 3: call-outs
# The heat-pump programme: units commissioned 2019Q1 to 2026Q4 (the grant round's last installs are December 2026),
# each drawing fault call-outs over its first three years.
NQ = 32                                              # commissioning quarters 2019Q1 to 2026Q4
LAG = np.array([0.09, 0.20, 0.19, 0.15, 0.11, 0.08, 0.06, 0.045, 0.03, 0.02, 0.015, 0.01])
LAG = LAG / LAG.sum()
NL = LAG.size
SHARE = 0.60 + 0.55 / (1.0 + np.exp(-(np.arange(NQ) - 13.0) / 1.6))   # call-outs per unit over three years, by cohort
AREA_FX = np.zeros(NA)                               # the same units everywhere: no area effect in the world
_q = np.arange(NQ)
SHAPES = {"steady": np.ones(NQ),                                     # the same number every quarter
          "ended 2024": np.where(_q < 22, 1.0, 0.375),               # an estate programme finished mid-2024
          "from 2025": np.where(_q < 24, 0.27, 1.0),                 # a roll-out from 2025
          "from mid-2025": np.where(_q < 26, 0.38, 1.0),             # a roll-out from mid-2025
          "2022 to 2024": np.where((_q >= 12) & (_q < 23), 1.0, 0.3),  # one grant round, 2022 to 2024
          "rising": np.linspace(0.57, 1.0, NQ),                      # rising year on year
          "autumn 2026": np.concatenate([np.full(NQ - 2, 0.12), [0.6, 1.4]])}   # the grant round's last batch
PROGRAMME = [('steady', 62), ('ended 2024', 200), ('autumn 2026', 135), ('from mid-2025', 205), ('steady', 150), ('rising', 205)]
INSTALL_PLAN = np.array([SHAPES[k] * n for k, n in PROGRAMME])       # units commissioned a quarter, by area


def simulate_callouts():
    inst = np.zeros((NA, NQ), int)
    cb = np.zeros((NA, NQ, NL), int)
    for a in range(NA):
        rng = area_rng("callouts", a)
        inst[a] = rng.poisson(INSTALL_PLAN[a])
        for c in range(NQ):
            cb[a, c] = rng.poisson(inst[a, c] * SHARE[c] * (1.0 + AREA_FX[a]) * LAG)
    return inst, cb


INST, CB = simulate_callouts()
OBS = np.array([[c + l <= NQ - 1 for l in range(NL)] for c in range(NQ)])       # the cells on file at the end of 2026
WIN = np.array([[NQ <= c + l <= NQ + 3 for l in range(NL)] for c in range(NQ)])  # the cells that fall in 2027
S3_TRUTH = np.array([(INST[a][:, None] * SHARE[:, None] * (1.0 + AREA_FX[a]) * LAG[None, :] * WIN).sum()
                     for a in range(NA)])
SERIES = np.zeros((NA, NQ))
for _c in range(NQ):
    for _l in range(NL):
        if _c + _l <= NQ - 1:
            SERIES[:, _c + _l] += CB[:, _c, _l]


def cohort_callouts(mature=(8, 19), own_from=2, recent=(20, 29), by_area=False, bf=False):
    """Each cohort's installs times its own lifetime share times the lag profile, summed over the cells in 2027.
    The lag profile comes from the cohorts whose three years are all on file (mature); a cohort with own_from or
    more quarters on file is completed at equal age from what it has shown; a younger one takes the level of the
    recent completed-at-equal-age cohorts."""
    m = np.arange(mature[0], mature[1] + 1)
    prof = CB[:, m, :].sum(axis=(0, 1)) / CB[:, m, :].sum()
    F = np.cumsum(prof)
    out = np.zeros(NA)
    groups = [[a] for a in range(NA)] if by_area else [list(range(NA))]
    for g in groups:
        s = np.zeros(NQ)
        for c in range(NQ):
            k = min(NQ - 1 - c, NL - 1)               # the last lag on file
            seen = CB[g, c, :k + 1].sum()
            s[c] = seen / (INST[g, c].sum() * F[k])
        rec = np.arange(recent[0], recent[1] + 1)
        level = float(np.sum([CB[g, c, :min(NQ - 1 - c, NL - 1) + 1].sum() for c in rec]) /
                      np.sum([INST[g, c].sum() * F[min(NQ - 1 - c, NL - 1)] for c in rec]))
        for c in range(NQ):
            k = NQ - 1 - c
            if k + 1 < own_from:
                s[c] = level
            elif bf and k < NL - 1:
                w = F[k]
                s[c] = w * s[c] + (1 - w) * level
        for a in g:
            out[a] = (INST[a][:, None] * s[:, None] * prof[None, :] * WIN).sum()
    return out


def pooled_profile(min_age=0):
    """The link once named, at one conversion profile for every cohort: call-outs over installs by quarters since
    the install, pooled over every cohort that has reached that age (min_age: only cohorts at least that old)."""
    h = np.zeros(NL)
    for l in range(NL):
        cs = [c for c in range(NQ) if c + l <= NQ - 1 and (NQ - 1 - c) >= min_age]
        h[l] = CB[:, cs, l].sum() / INST[:, cs].sum()
    return np.array([(INST[a][:, None] * h[None, :] * WIN).sum() for a in range(NA)])


def trend(nq):
    """The call-out series' own straight line over its last nq quarters, carried over the four quarters of 2027."""
    x = np.arange(NQ - nq, NQ)
    out = np.zeros(NA)
    for a in range(NA):
        b1, b0 = np.polyfit(x, SERIES[a, -nq:], 1)
        out[a] = max(sum(b0 + b1 * (NQ + i) for i in range(4)), 0.0)
    return out


def drift_extrapolated():
    """Every correction at full strength: the cohorts' rising share fitted as a straight line in the log over the
    cohorts with three years on file and carried to the young cohorts in place of what they have shown."""
    m = np.arange(0, 20)
    prof = CB[:, 8:20, :].sum(axis=(0, 1)) / CB[:, 8:20, :].sum()
    s_m = CB[:, m, :].sum(axis=(0, 2)) / INST[:, m].sum(axis=0)
    b1, b0 = np.polyfit(m, np.log(s_m), 1)
    s = np.exp(b0 + b1 * np.arange(NQ))
    s[m] = s_m
    return np.array([(INST[a][:, None] * s[:, None] * prof[None, :] * WIN).sum() for a in range(NA)])


S3 = {"truth": S3_TRUTH,
      "golden": cohort_callouts(),
      "mature20": cohort_callouts(mature=(4, 19)), "mature22": cohort_callouts(mature=(12, 19)),
      "own3": cohort_callouts(own_from=3), "own1": cohort_callouts(own_from=1),
      "recent24": cohort_callouts(recent=(20, 27)), "bf": cohort_callouts(bf=True),
      "by_area": cohort_callouts(by_area=True),
      "last_year": SERIES[:, -4:].sum(axis=1),                     # last year's call-outs
      "trend8": trend(8), "trend12": trend(12),
      "pooled": pooled_profile(),
      "drift": drift_extrapolated()}
def trend_calibrated(nq=8):
    """The series' line scaled by its own back-test: the line over the nq quarters to the end of 2025 carried over
    2026, the 2026 count over it, and that ratio applied to the 2027 line (the check a run can make on the series)."""
    out = np.zeros(NA)
    x = np.arange(NQ - 4 - nq, NQ - 4)
    for a in range(NA):
        b1, b0 = np.polyfit(x, SERIES[a, NQ - 4 - nq:NQ - 4], 1)
        pred = max(sum(b0 + b1 * (NQ - 4 + i) for i in range(4)), 1.0)
        out[a] = trend(nq)[a] * float(np.clip(SERIES[a, -4:].sum() / pred, 0.5, 2.0))
    return out


S3["calibrated"] = trend_calibrated()
S3_CUTS = {"cohorts %d quarters old or more" % k: pooled_profile(k) for k in (4, 8, 11)}
S3["cutoff"] = S3_CUTS["cohorts 8 quarters old or more"]
S3["over"] = 2.0 * S3["golden"] - S3["trend8"]


def s3_equal_age():
    """The printed test of the level: call-outs in the first four quarters over installs, by install year."""
    out = {}
    for yr in range(8):
        cs = [c for c in range(yr * 4, yr * 4 + 4) if c + 3 <= NQ - 1]
        if cs:
            out[2019 + yr] = float(CB[:, cs, :4].sum() / INST[:, cs].sum())
    return out


# ---------------------------------------------------------------------------------------------- the combine
def hours(r, p, c):
    return HOURS["replacement"] * r + HOURS["repair"] * p + HOURS["callout"] * c


def engineers(h):
    return np.ceil(h / ENGINEER_HOURS)


GOLD = hours(S1["golden"], S2["golden"], S3["golden"])
TRUTH = hours(S1["truth"], S2["truth"], S3["truth"])
HUR = {"S1": "age_only", "S2": "face", "S3": "trend8"}       # the hurried choice of each step


def lat(lost):
    return hours(S1[HUR["S1"]] if "S1" in lost else S1["golden"], S2[HUR["S2"]] if "S2" in lost else S2["golden"],
                 S3[HUR["S3"]] if "S3" in lost else S3["golden"])


SIDS = ("S1", "S2", "S3")
LAT = {"+".join(k): lat(k) for r in (1, 2, 3) for k in itertools.combinations(SIDS, r)}

# the variant battery: one convention at a time, then crossed
V1 = ("golden", "band2", "band3", "from2018", "from2018b2", "quadratic", "twentieths")
V2 = ("golden", "logit", "bands", "quadratic", "interaction", "bands_logit")
V3 = ("golden", "mature20", "mature22", "own3", "own1", "recent24", "bf", "by_area")
FAMILY = ([(a, "golden", "golden") for a in V1[1:]] + [("golden", b, "golden") for b in V2[1:]] +
          [("golden", "golden", c) for c in V3[1:]] +
          [("band2", "logit", "bf"), ("quadratic", "bands", "own3"), ("from2018", "interaction", "mature22"),
           ("band3", "quadratic", "by_area"), ("from2018b2", "bands_logit", "own1"), ("twentieths", "logit", "recent24")])
FAM = [hours(S1[a], S2[b], S3[c]) for a, b, c in FAMILY]

ROUTES = {"direct": hours(S1["prorata"], S2["face"], S3["last_year"]),
          "rigorous": hours(S1["area_fx"], S2["type_only"], S3["trend12"]),
          "generous": hours(S1["effective"], S2["double"], S3["drift"]),
          "hedge": hours(S1["age_only"], S2["face"], S3["last_year"]),
          "cutoff": hours(S1["cutoff"], S2["cutoff"], S3["cutoff"]),
          # the calibrated run: each step scaled to the one check its own record allows (the age table to the area's
          # own removals, who checked fitted, the series' line to its 2026 back-test)
          "calibrated": hours(S1["area_fx"], S2["type_only"], S3["calibrated"])}
ROUTE_FIG = {"direct": ("prorata", "face", "last_year"), "rigorous": ("area_fx", "type_only", "trend12"),
             "generous": ("effective", "double", "drift"), "hedge": ("age_only", "face", "last_year"),
             "cutoff": ("cutoff", "cutoff", "cutoff"), "calibrated": ("area_fx", "type_only", "calibrated")}
SETTINGS = {}
for k1, v1 in S1_CUTS.items():
    for k2, v2 in S2_CUTS_J.items():
        for k3, v3 in S3_CUTS.items():
            SETTINGS["cutoff:%s; %s; %s" % (k1, k2, k3)] = hours(v1, v2, v3)
for nq in (4, 6, 8, 12, 16):
    SETTINGS["hedge:trend over %d quarters" % nq] = hours(S1["age_only"], S2["face"], trend(nq))
SHORT = {"S1": (S1["proportional"], S2["golden"], S3["golden"]), "S2": (S1["golden"], S2["clean"], S3["golden"]),
         "S3": (S1["golden"], S2["golden"], S3["pooled"])}
OVER = {"S1": hours(S1["over"], S2["golden"], S3["golden"]), "S2": hours(S1["golden"], S2["double"], S3["golden"]),
        "S3": hours(S1["golden"], S2["golden"], S3["over"])}


STEPS = {"1": ("handed_over", S1H, 0, "S1"), "2": ("repairs", S2, 1, "S2"), "3": ("callouts", S3, 2, "S3")}
# Every setting of every shortcut that takes one, over the whole range a run could choose (the task35 lesson: a
# shortcut with a setting lands each unit's band at some setting, so no one setting may land two of a step's figures).
# The stratified cross-tab is a valid route, not a shortcut, and is left out.
GRID = {"1": dict([("use split at the %d%% point" % q, use_split(q / 100.0)[1]) for q in range(30, 96, 5)] +
                  [("failures in proportion to use", S1H["proportional"])]),
        "2": dict([("lists of %d or fewer" % k, load_cut(k) * CHECKS_2027) for k in range(5, 15)] +
                  [("in-house, lists of %d to %d" % w, clean_cell(*w) * CHECKS_2027)
                   for w in ((9, 9), (8, 9), (9, 10), (8, 10), (7, 11), (6, 12), (5, 13), (4, 14))]),
        "3": dict([("cohorts %d quarters old or more" % k, pooled_profile(k)) for k in range(0, 12)] +
                  [("trend over %d quarters" % n, trend(n)) for n in range(3, 25)] +
                  [("trend over %d quarters, back-tested" % n, trend_calibrated(n)) for n in (4, 6, 8, 12)] +
                  [("last year's count", S3["last_year"])])}

# Every wrong form of each step a strong run builds (the hurried reflex, the rigorous standard design, the generous
# and calibrated run routes, and the one-step fix once the mechanism is named). A one-step fix may land the call on
# its own (it never lands its step's figures: corelib's one-fact rows); nothing else may, and no two steps lost in any
# of these forms, with the third golden, may land it (any two hard steps lost earn 35, whatever forms they are lost in).
WRONG = {"S1": ("age_only", "area_fx", "prorata", "fitting", "effective", "proportional", "cutoff"),
         "S2": ("face", "type_only", "double", "clean", "load_only", "cutoff"),
         "S3": ("trend8", "trend12", "last_year", "calibrated", "drift", "pooled", "cutoff")}
ONE_STEP = {"S1": ("proportional", "cutoff"), "S2": ("clean", "load_only", "cutoff"), "S3": ("pooled", "cutoff")}


def band(g, fam):
    """corelib's band for a graded figure: the battery's range and a quarter of its width each side, stretched by
    one and a half about the golden, never under 3 per cent each side."""
    lo, hi = min(min(fam), g), max(max(fam), g)
    lo, hi = lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)
    return min(g - 1.5 * (g - lo), g - 0.03 * abs(g)), max(g + 1.5 * (hi - g), g + 0.03 * abs(g))


def landings():
    """Every setting of every shortcut that has one, against each step's six graded figures: the areas whose band
    the setting lands. No one setting may land two of a step's figures."""
    out = {}
    for step, (tag, tab, pos, sid) in STEPS.items():
        fams = np.array([tab[v[pos]] for v in FAMILY])
        bands = [band(float(tab["golden"][a]), [float(x) for x in fams[:, a]]) for a in range(NA)]
        for label, x in GRID[step].items():
            out[(step, label)] = [AREAS[a] for a in range(NA) if bands[a][0] <= x[a] <= bands[a][1]]
    return out


def strong_grid():
    """Every wrong form of WRONG alone, every pair of two steps' wrong forms and every triple, each against the
    golden call: the forms and combinations that land it."""
    tabs, gcall = {"S1": S1, "S2": S2, "S3": S3}, engineers(GOLD)

    def lands(sel):
        return bool((engineers(hours(*[tabs[s][sel.get(s, "golden")] for s in SIDS])) == gcall).all())
    alone = [(s, w) for s in SIDS for w in WRONG[s] if lands({s: w})]
    pairs = [((s, a), (t, b)) for s, t in itertools.combinations(SIDS, 2) for a in WRONG[s] for b in WRONG[t]
             if lands({s: a, t: b})]
    triples = [(a, b, c) for a in WRONG["S1"] for b in WRONG["S2"] for c in WRONG["S3"]
               if lands({"S1": a, "S2": b, "S3": c})]
    n_pairs = sum(len(WRONG[s]) * len(WRONG[t]) for s, t in itertools.combinations(SIDS, 2))
    return alone, pairs, triples, n_pairs, len(WRONG["S1"]) * len(WRONG["S2"]) * len(WRONG["S3"])


def gates():
    """The two architect's gates corelib does not hold, printed and enforced before corelib runs: the setting grid
    (no setting of any shortcut lands two of a step's graded figures) and the strong-run grid (no wrong form but a
    one-step fix lands the call alone, and no two steps lost in any wrong forms land it)."""
    land = landings()
    worst = max(land.items(), key=lambda kv: len(kv[1]))
    alone, pairs, triples, n_pairs, n_triples = strong_grid()
    bad_alone = [x for x in alone if x[1] not in ONE_STEP[x[0]]]
    ok_land, ok_alone, ok_pairs = len(worst[1]) <= 1, not bad_alone, not pairs
    print("%-4s  %-40s %d settings over the three steps; the most figures of one step one setting lands: %d (%s, "
          "step %s: %s)" % ("PASS" if ok_land else "FAIL", "setting grid (no setting lands two)", len(land),
                            len(worst[1]), worst[0][1], worst[0][0], ", ".join(worst[1]) or "none"))
    print("%-4s  %-40s %d wrong forms; landing the call alone: %s (one-step fixes: they miss their step's band)"
          % ("PASS" if ok_alone else "FAIL", "strong-run grid, each form alone", sum(len(v) for v in WRONG.values()),
             ", ".join("%s %s" % x for x in alone) or "none"))
    print("%-4s  %-40s %d pairs of two steps lost, %d land the call; all three lost: %d of %d land it by offsetting "
          "errors (earning 25)" % ("PASS" if ok_pairs else "FAIL", "strong-run grid, two steps lost", n_pairs,
                                   len(pairs), len(triples), n_triples))
    return ok_land and ok_alone and ok_pairs


def pick_opens():
    """Each stump's member: an area the stump moves across a line when it alone is lost, by three times the
    battery's spread there or more; an area the all-lost route also misses is preferred, then the clearance."""
    gcall, spread = engineers(GOLD), np.max(np.abs(np.array(FAM) - GOLD), axis=0)
    allc = engineers(LAT["S1+S2+S3"])
    opens = {}
    for s in sorted(SIDS, key=lambda s: sum(engineers(LAT[s]) != gcall)):
        cand = [a for a in range(NA) if engineers(LAT[s])[a] != gcall[a]
                and abs(LAT[s][a] - GOLD[a]) >= 3.0 * spread[a]]
        cand = cand or [a for a in range(NA) if engineers(LAT[s])[a] != gcall[a]] or [0]
        def clear(a):
            x = LAT[s][a]
            return min(x % ENGINEER_HOURS, ENGINEER_HOURS - x % ENGINEER_HOURS)
        key = lambda a: (AREAS[a] not in opens.values(), allc[a] != gcall[a], clear(a))
        opens[s] = AREAS[max(cand, key=key)]
    return opens


def build_spec():
    lines = [ENGINEER_HOURS * k for k in range(1, 8)]
    asmap = lambda x: {AREAS[a]: float(x[a]) for a in range(NA)}
    members = {AREAS[a]: {"lines": lines, "truth": float(TRUTH[a]), "golden": float(GOLD[a]),
                          "family": [float(f[a]) for f in FAM],
                          "routes": {"direct": float(ROUTES["direct"][a]), "rigorous": float(ROUTES["rigorous"][a])}}
               for a in range(NA)}
    gcall, figures, ofs = engineers(GOLD), [], {s: {} for s in SIDS}
    steps = STEPS
    halves = ((0, 1, 2), (3, 4, 5))
    for step, (tag, tab, pos, sid) in steps.items():
        for hi, group in enumerate(halves):
            for a in group:
                fid = "%s_%s" % (tag, AREAS[a].replace(" ", "").replace("-", ""))
                fam = [float(tab[v[pos]][a]) for v in FAMILY]
                lattice = {k: float(tab[HUR[sid]][a] if sid in k.split("+") else tab["golden"][a]) for k in LAT}
                routes = {r: float(tab[ROUTE_FIG[r][pos]][a]) for r in ROUTE_FIG}
                figures.append({"id": fid, "step": step, "sentence": "%s, areas %d" % (tag, hi + 1),
                                "golden": float(tab["golden"][a]), "family": fam, "lattice": lattice, "routes": routes})
                ofs[sid][fid] = float(S1H["proportional"][a] if sid == "S1" else SHORT[sid][pos][a])
    opens = pick_opens()
    fals = {"check": "the checks' own record, in the two areas with both kinds of check: the adjusted defect rate "
                     "on lists of twelve or more over the adjusted rate on lists of nine or fewer",
            "observes_target": False, "truth": 1.0, "golden": s2_flatness("golden"),
            "rivals": {"face": s2_flatness("face"), "rigorous": s2_flatness("type_only"),
                       "generous": s2_flatness("double")}}
    run = {k: asmap(ROUTES[k]) for k in ("generous", "calibrated", "hedge", "cutoff")}
    run.update({k: asmap(v) for k, v in SETTINGS.items()})
    spec = {
        "task": "task6 architecture 8 (seed %d)" % SEED, "rubric": "v6", "call": "lines", "members": members,
        "stumps": {
            "S1": {"axis": "who", "opens": opens["S1"], "steps_left": 4, "precedents": ["L79", "L13", "N01", "L57"],
                   "said_out_loud": "A boiler fails sooner the more gas its home burns, and the boilers coming back "
                                    "from the heat lease sit in the homes that burn most.",
                   "sides": {"over": asmap(OVER["S1"])},
                   "one_fact_shortcut": {"members": asmap(hours(*SHORT["S1"])), "figures": ofs["S1"]}},
            "S2": {"axis": "what", "opens": opens["S2"], "steps_left": 4, "precedents": ["L58", "L56", "L57", "L78"],
                   "said_out_loud": "A check records fewer defects on a long day's list and when a contractor does "
                                    "it, and from 2027 every check is in-house on a list of nine.",
                   "sides": {"over": asmap(OVER["S2"])},
                   "one_fact_shortcut": {"members": asmap(hours(*SHORT["S2"])), "figures": ofs["S2"]}},
            "S3": {"axis": "when", "opens": opens["S3"], "steps_left": 4, "precedents": ["L59", "L60", "L65"],
                   "said_out_loud": "A call-out comes from a heat pump commissioned up to three years before, and no "
                                    "more are commissioned after December 2026, so next year's call-outs follow the "
                                    "units already in, not this year's call-outs.",
                   "sides": {"over": asmap(OVER["S3"])},
                   "one_fact_shortcut": {"members": asmap(hours(*SHORT["S3"])), "figures": ofs["S3"]}}},
        "steps": {"1": {"title": "replacements of the handed-over boilers: the chance of failing by age and the "
                                 "home's gas use, read at each boiler's own", "stumps": ["S1"]},
                  "2": {"title": "repairs from the safety checks: the defects a check finds at the 2027 standard",
                        "stumps": ["S2"]},
                  "3": {"title": "call-outs on the heat pumps already in: each cohort at its own rate and age",
                        "stumps": ["S3"]}},
        "lattice": {k: asmap(v) for k, v in LAT.items()}, "figures": figures, "falsification": fals,
        "run_routes": run}
    return spec


def detail():
    np.set_printoptions(linewidth=200, suppress=True)
    pr = lambda name, x, f="%8.0f": print("  %-34s" % name + " ".join(f % v for v in x))
    print("AREAS " + " | ".join(AREAS))
    print("\nSTEP 1  end-of-life replacements in 2027 (jobs): the handed-over boilers (graded), then the owned stock "
          "(outside the engineers' scope; a back-check of the fit)")
    keys = ("truth", "golden", "band2", "band3", "from2018", "from2018b2", "quadratic", "twentieths", "deciles",
            "age_only", "proportional", "effective", "area_fx", "fitting", "prorata", "cutoff")
    for k in keys:
        pr("handed over: " + k, S1H[k])
    for k, v in S1_CUTS_H.items():
        pr("handed over: cut: " + k, v)
    for k in keys:
        pr("owned: " + k, S1O[k])
    print("  fitted theta %.3f (world %.2f)" % (F_GOLD.theta, THETA))
    print("  admission (the register's removals by fifth of gas use against expected, refuse above %.1f): " % CHI_CRIT +
          ", ".join("%s %.1f" % kv for kv in S1_CHI.items()))
    print("  admission at the top (the top fifth by gas use in four twentieths, refuse above %.1f): " % TOP_CRIT +
          ", ".join("%s %.1f" % kv for kv in S1_TOP.items()))
    print("  share of handed-over homes above the register's 80th, 90th, 95th percentile of use: " +
          ", ".join("%.2f" % float((HAND_USE > np.quantile(REG_USE, q)).mean()) for q in (0.8, 0.9, 0.95)))
    pr("removals per owned boiler (%)", 100 * PER_BOILER, "%8.2f")
    pr("handed-over boilers", LEASED)
    pr("mean use, handed over", np.bincount(HANDOVER[:, 0], weights=HAND_USE, minlength=NA) / LEASED, "%8.2f")
    pr("mean use, owned in service", np.bincount(IN_SERVICE[:, 0], weights=IN_USE, minlength=NA) / OWNED, "%8.2f")
    print("  register rows %d, in service %d, removals on file %d; owned boilers that failed before the go-live (not "
          "on file) %d; handed over %d" % (len(REG), len(IN_SERVICE), int((REG[:, 2] > 0).sum()),
                                          int(len(FLEET) - len(REG)), len(HANDOVER)))
    print("\nSTEP 2  defects per check at the 2027 standard")
    for k in ("truth", "golden", "logit", "bands", "quadratic", "interaction", "bands_logit", "stratified", "face",
              "type_only", "load_only", "double", "clean", "cutoff"):
        pr(k, S2R[k], "%8.4f")
    for k, v in list(S2_CUTS.items()) + list(S2_CLEAN.items()):
        pr("cut: " + k, v, "%8.4f")
    pr("in-house checks, all lists", CHK_N[:, 0].sum(axis=1))
    pr("in-house checks, lists of 8 to 10", CHK_N[:, 0, (LOADS >= 8) & (LOADS <= 10)].sum(axis=1))
    print("  fitted: a contractor's check records %.3f of an in-house one (world %.2f); each further check on the day "
          "%.4f in the log (world %.3f)" % (S2_FIT["contractor"], KAPPA, S2_FIT["per check on the day"], -GAMMA))
    _, ratio, slope, _ = marginal_double()
    print("  read one at a time: contractor ratio %.3f, slope per check on the day %.4f" % (ratio, slope))
    print("  flatness check: " + ", ".join("%s %.3f" % (k, s2_flatness(k)) for k in ("golden", "face", "type_only", "double")))
    pr("repair jobs 2027, golden", S2["golden"])
    pr("repair jobs 2027, face", S2["face"])
    print("\nSTEP 3  call-outs in 2027 on the heat pumps commissioned by December 2026 (jobs)")
    for k in ("truth", "golden", "mature20", "mature22", "own3", "own1", "recent24", "bf", "by_area", "last_year",
              "trend8", "trend12", "calibrated", "pooled", "drift", "cutoff", "over"):
        pr(k, S3[k])
    for k, v in S3_CUTS.items():
        pr("cut: " + k, v)
    print("  first-year call-outs per unit by commissioning year: " +
          ", ".join("%d %.3f" % kv for kv in s3_equal_age().items()))
    print("\nCOMBINE  engineer-hours and engineers")
    pr("truth hours", TRUTH)
    pr("golden hours", GOLD)
    pr("golden engineers", engineers(GOLD))
    pr("margin to nearest line (hours)", np.minimum(GOLD % ENGINEER_HOURS, ENGINEER_HOURS - GOLD % ENGINEER_HOURS))
    pr("family spread (hours)", np.max(np.abs(np.array(FAM) - GOLD), axis=0))
    for k, v in LAT.items():
        pr("lost %s: hours" % k, v)
        pr("   engineers", engineers(v))
    for k, v in ROUTES.items():
        pr("route %s: engineers" % k, engineers(v))
    for s in SIDS:
        pr("one-fact %s: engineers" % s, engineers(hours(*SHORT[s])))
        pr("over %s: engineers" % s, engineers(OVER[s]))
    wrong = sum(1 for v in SETTINGS.values() if (engineers(v) != engineers(GOLD)).any())
    print("  settings grid: %d settings, %d file a wrong call" % (len(SETTINGS), wrong))
    print("\nSETTING GRID  the areas whose graded figure each setting lands (no setting may land two of a step's)")
    worst = 0
    for (step, label), hit in landings().items():
        worst = max(worst, len(hit))
        print("  step %s  %-34s %d  %s" % (step, label, len(hit), ", ".join(hit)))
    print("  most figures of one step landed by one setting: %d" % worst)
    print()


if __name__ == "__main__":
    if DETAIL:
        detail()
    if not gates():
        print("CORE FAIL  task6 architecture 8 (seed %d): the setting grid or the strong-run grid" % SEED)
        sys.exit(1)
    sys.exit(corelib.run(build_spec()))
