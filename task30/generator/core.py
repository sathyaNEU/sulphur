#!/usr/bin/env python3
"""task30 architecture 2, the stump core (stumping Part 1d). Arithmetic on this world's own arrays: nothing here
reads a prompt or solves a task.

The world. Velmark's Labour Agency pays a short-time allowance for hours an establishment cannot employ its staff.
A working-time account is kept for every employee: it opens at nil on the day of entry, takes the hours worked
over or under contract between the limits of the establishment's agreement class, and the allowance is claimed for
an employee only once that employee's own account stands at the lower limit. An establishment keeps working at
capacity for as long as its order book lasts. No record holds a balance or a book: the survey holds orders booked,
output delivered and hours worked by establishment and month, and never the orders withdrawn; the register holds
the entries by month and, at each year end, the heads by year of entry; the ledger holds the hours claimed and the
employees claimed for. The review asks which industries' 2027 short-time hours reach 3 per cent of contract hours
with each establishment's order intake held at its July to December 2026 average and its workforce as it stood at
the end of 2026.

Two judgments, each with its own estimator on its own records:
  S1 (unit)  the account is the employee's, not the establishment's: every entry cohort's account is replayed from
             nil at its entry on the establishment's recorded hours, the heads still there read from the register's
             year-end table, and the cohorts are run forward one by one to the month each reaches its lower limit.
             Its own figure is the average balance of pumps' accounts at the end of 2026.
  S2 (what)  the work in the books: orders less deliveries less the withdrawals the survey never sees (their rate
             is fitted by industry on the months a book ran out), run forward to the month output falls to the
             intake. Its own figure is the months of work in machine tools' books at the end of 2026; every
             industry's book is a figure of its row. Frozen by the ruling of 2026-12-05: its arrays (orders, output,
             books) and their random stream are those of the round before.

The round's rule (the coordinator's ruling): the whole panel family is priced from the start. The regression of
hours on output with one slope for all, a slope per industry, each with and without establishment effects, and
slopes pooled partially across the whole strength, each feeds the establishment's one account (the field's first
move, taken here as the reflex) and each is priced with the books made and with the books lost; so is every
parameter of the shortcuts once the unit is named (an effective depth of the account as a share of its limits and
in round hours, an entry-year cut by year and as a share of the time an account takes to fill) and every setting
of the end-to-end calibration of claims on the account's distance from its limit.

As measured (2026-12-05) this core FAILS and the round stopped on its stop rule. The panel family and the depth
thresholds all file a wrong call, but once the unit is named the replay has no fitted parameter and a two-group cut
of the workforce brackets it (cuts by entry year and by the time an account takes to fill land the call, one of them
with the balance in its band), and the employees' accounts move too few figures outside pumps and bearings. The
families are priced in price_extra; corelib's rows say the rest.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "stumping"))
import corelib


SEED = 30212
C = 150.0                 # contract hours per employee and month
NU = 0.020                # monthly hours not explained by output, as a share of contract hours (sd)
SHARE_FLOOR = (0.12, 0.4)   # a share of contract hours is stated to a tenth of a point: no band is narrower than
                            # 0.12 points, or four tenths of the figure where that is smaller
BOOK_FLOOR = (0.05, 0.08)   # months of work in the books: no band narrower than 0.05 months or 8 per cent
GRID = 0.001              # the step of the withdrawal rates tried
LINE = 3.0                # the agency's line: 2027 short-time hours, per cent of contract hours
T0, H = 96, 12            # months of record (January 2019 to December 2026) and the forward year
PRE, NG = 120, 19         # months of workforce history before the record (2009 to 2018); year-of-entry groups
CLASSES = {"A": (40.0, 60.0), "B": (80.0, 120.0), "C": (160.0, 240.0)}   # hours per employee: lower, upper limit
IND = ["pumps", "bearings", "machine_tools", "rail_vehicles", "auto_parts", "packaging", "drives"]
MEMBERS = IND
STUMPS = ["S1", "S2"]
# the hours side by industry: the share of hours that stays when output falls (mean), the leavers a month, and how
# many times likelier an employee is to leave in the first year
HRS = {
    "pumps":         dict(phi=0.50, h=0.020, m1=1.5),
    "bearings":      dict(phi=0.25, h=0.012, m1=2.0),
    "machine_tools": dict(phi=0.30, h=0.010, m1=2.5),
    "rail_vehicles": dict(phi=0.30, h=0.010, m1=2.5),
    "auto_parts":    dict(phi=0.30, h=0.010, m1=2.5),
    "packaging":     dict(phi=0.30, h=0.010, m1=2.5),
    "drives":        dict(phi=0.30, h=0.010, m1=2.5),
}
# per industry: establishments, agreement class mix (A, B, C), share hit by the 2025 to 2026 downturn, its onset (mean
# month, sd) and depth (mean, sd), the contracts booked before the onset (share of establishments, level, months,
# spread of the months), norm output range, cancellation rate a month, the 2021 to 2022 boom (range of its level,
# first and last month) and the dip that followed it (share, depth range, months, first month)
PAR = {
    "pumps":         dict(n=120, mix=(0.02, 0.03, 0.95), hit=0.92, on=(87, 1.5), depth=(0.30, 0.03),
                          bk=[(0.50, 1.18, 14)], ys=(0.93, 0.95), chi=0.030),
    "bearings":      dict(n=120, mix=(0.02, 0.03, 0.95), hit=0.80, on=(82, 3), depth=(0.21, 0.04),
                          bk=[(0.50, 1.16, 14)], ys=(0.89, 0.91), chi=0.040),
    "machine_tools": dict(n=120, mix=(0.15, 0.75, 0.10), hit=0.85, on=(89, 1.2), depth=(0.45, 0.03),
                          bk=[(1.00, 1.45, 22, 0.1)], ys=(0.90, 0.97), chi=0.050,
                          b22=(0.35, 0.45, 42, 48), d23=(0.92, 0.36, 0.44, 7, 49)),
    "rail_vehicles": dict(n=120, mix=(0.85, 0.10, 0.05), hit=0.85, on=(86, 2.5), depth=(0.40, 0.04),
                          bk=[(0.90, 1.55, 26, 0.1), (0.07, 1.30, 12, 0.3)], ys=(0.90, 0.97), chi=0.010,
                          b22=(0.05, 0.12), d23=(0.95, 0.15, 0.25, 10)),
    "auto_parts":    dict(n=120, mix=(0.40, 0.35, 0.25), hit=0.85, on=(77, 9), depth=(0.28, 0.05),
                          bk=[(0.75, 1.20, 16, 0.25)], ys=(0.90, 0.97), chi=0.030),
    "packaging":     dict(n=120, mix=(0.45, 0.35, 0.20), hit=0.20, on=(88, 3), depth=(0.26, 0.04),
                          bk=[(0.75, 1.25, 18, 0.2)], ys=(0.90, 0.97), chi=0.025),
    "drives":        dict(n=120, mix=(0.35, 0.40, 0.25), hit=0.18, on=(87, 2.5), depth=(0.30, 0.04),
                          bk=[(0.80, 1.30, 20, 0.2)], ys=(0.90, 0.97), chi=0.045),
}


def simulate(O, phi, ys, L, U, chi, nu, b0=None, B0=None):
    """The process, month by month: output is the smaller of capacity (1) and the work in hand; hours worked follow
    output; the account takes the difference to contract hours between its limits; what overflows is paid out as
    overtime and what falls below the lower limit is claimed."""
    n, T = O.shape
    Y, ot, cl, bal, bk = (np.zeros((n, T)) for _ in range(5))
    B = np.zeros(n) if B0 is None else B0.copy()
    b = U / 2 if b0 is None else b0.copy()
    for t in range(T):
        avail = B * (1 - (chi[:, t] if np.ndim(chi) == 2 else chi)) + O[:, t]
        y = np.minimum(1.0, avail)
        B = avail - y
        z = phi + (1 - phi) * y / ys + nu[:, t]
        b2 = b + C * (z - 1)
        ot[:, t] = np.maximum(0, b2 - U)
        cl[:, t] = np.maximum(0, -L - b2)
        b = np.clip(b2, -L, U)
        Y[:, t], bal[:, t], bk[:, t] = y, b, B
    return Y, ot, cl, bal, bk


def group_of(j):
    """The register's year-of-entry group of the cohort that entered in month j of the simulated history: 0 the
    stock of January 2009 (entered before 2009), 1 to 10 the entry years 2009 to 2018, 11 to 18 the years 2019 on."""
    j = np.asarray(j)
    return np.where(j == 0, 0, (j - PRE) // 12 + 11)


def project_cohorts(heads, bal, zf, L, U, N):
    """Every cohort's account run forward on the hours zf (establishment x month): the hours claimed per employee
    of the establishment, month by month."""
    cl = np.zeros((len(N), zf.shape[1]))
    b = bal.copy()
    Lc, Uc = (L[:, None] if np.ndim(L) == 1 else L), U[:, None]
    for h in range(zf.shape[1]):
        b2 = b + C * (zf[:, h, None] - 1)
        cl[:, h] = (np.maximum(0, -Lc - b2) * heads).sum(1) / N
        b = np.clip(b2, -Lc, Uc)
    return cl


def people(W, seed):
    """The workforce. Every employee's account opens at nil on entry and is the employee's own: it moves with the
    establishment's hours between the limits of its agreement class, and the allowance is claimed for an employee
    once that employee's account stands at the lower limit. Employees leave (more often in their first year) and
    are replaced the month after. The register holds the entries by month and, at each year end, the heads by year
    of entry; no record holds a balance."""
    rng = np.random.default_rng(seed + 11)
    n, N, L, U = W["n"], W["N"], W["L"], W["U"]
    hk = np.array([HRS[name]["h"] for name in IND])[W["ind"]]
    m1 = np.array([HRS[name]["m1"] for name in IND])[W["ind"]]
    zpre = W["phi"] + (1 - W["phi"]) * W["Y"][:, :12].mean(1) / W["ys"]      # hours before 2019: the 2019 level
    M = PRE + T0
    heads = np.zeros((n, M))
    heads[:, 0] = N
    bal = np.zeros((n, M))
    bal[:, 0] = U
    cl, hc, ent = np.zeros((n, T0)), np.zeros((n, T0)), np.zeros((n, T0))
    tab = np.zeros((n, T0 // 12, NG))
    idx = np.arange(M)
    grp = group_of(idx)
    for m in range(M):
        t = m - PRE
        f = C * ((W["z"][:, t] if t >= 0 else zpre) - 1)
        act = (idx <= m)[None, :]
        b2 = bal + f[:, None] * act
        short = np.maximum(0, -L[:, None] - b2) * act
        bal = np.clip(b2, -L[:, None], U[:, None]) * act
        if t >= 0:
            cl[:, t] = (short * heads).sum(1) / N
            hc[:, t] = ((short > 0) * heads).sum(1)
            if (t + 1) % 12 == 0:
                for g in range(NG):
                    tab[:, t // 12, g] = heads[:, grp == g].sum(1)
        if m < M - 1:                      # leavers at the month's end, replaced the month after
            ten = (m - idx)[None, :]
            p = np.clip(hk[:, None] * np.where(ten < 12, m1[:, None], 1.0), 0, 1) * act
            x = rng.binomial(heads.astype(np.int64), p)
            heads = heads - x
            heads[:, m + 1] = x.sum(1)
            if t + 1 >= 0:
                ent[:, t + 1] = x.sum(1)
    hold = np.repeat(W["Y"][:, T0 - 6:].mean(1)[:, None], H, 1)
    zf = lambda Yh: W["phi"][:, None] + (1 - W["phi"])[:, None] * Yh / W["ys"][:, None]
    W.update(cl=cl, hc=hc, ent=ent, tab=tab, balT=(heads * bal).sum(1) / N, true_heads=heads, true_bal=bal,
             truth_cl=project_cohorts(heads, bal, zf(W["truth_Y"]), L, U, N),
             truth_held=project_cohorts(heads, bal, zf(hold), L, U, N))


def build(seed=SEED):
    rng = np.random.default_rng(seed)
    cols = {k: [] for k in ("ind", "cls", "N", "phi", "ys", "chi", "O")}
    for k, name in enumerate(IND):
        p = PAR[name]
        n = p["n"]
        cls = rng.choice(3, size=n, p=p["mix"])
        N = np.clip(np.exp(rng.normal(np.log(200), 0.5, n)), 50, 1500).round()
        pm = HRS[name]["phi"]
        phi = np.clip(rng.normal(pm, 0.05, n), pm - 0.15, pm + 0.15)
        ys = rng.uniform(p["ys"][0], p["ys"][1], n)
        f = np.ones((n, T0)) * rng.uniform(0.97, 1.01, n)[:, None]
        d20 = np.where(rng.random(n) < 0.7, rng.uniform(0.08, 0.22, n), 0.0)       # the 2020 dip
        f[:, 15:21] *= (1 - d20)[:, None]
        b22, p23 = p.get("b22", (0.0, 0.10)), p.get("d23", (0.35, 0.06, 0.14, 9))
        t22 = (b22[2], b22[3]) if len(b22) > 2 else (30, 48)
        f[:, t22[0]:t22[1]] *= (1 + rng.uniform(b22[0], b22[1], n))[:, None]       # the 2021 to 2022 boom
        d23 = np.where(rng.random(n) < p23[0], rng.uniform(p23[1], p23[2], n), 0.0)   # the dip that followed it
        t23 = p23[4] if len(p23) > 4 else 51
        f[:, t23:t23 + p23[3]] *= (1 - d23)[:, None]
        hit = rng.random(n) < p["hit"]
        on = np.clip(np.round(rng.normal(p["on"][0], p["on"][1], n)), 60, 94).astype(int)
        depth = np.clip(rng.normal(p["depth"][0], p["depth"][1], n), 0.05, 0.45)
        # the contracts booked before the onset: each establishment holds one of the industry's kinds, or none
        kinds = p["bk"] if isinstance(p["bk"], list) else [p["bk"]]
        sh = [g[0] for g in kinds]
        grp = rng.choice(len(kinds) + 1, size=n, p=sh + [max(0.0, 1 - sum(sh))])
        big = grp < len(kinds)
        gi = np.minimum(grp, len(kinds) - 1)
        lvl = np.array([g[1] for g in kinds])[gi] * rng.uniform(0.97, 1.03, n)
        spr = np.array([g[3] if len(g) > 3 else 0.3 for g in kinds])[gi]
        dur = np.round(np.array([g[2] for g in kinds])[gi] * rng.uniform(1 - spr, 1 + spr, n)).astype(int)
        for i in range(n):
            if big[i]:
                f[i, max(0, on[i] - dur[i]):on[i]] *= lvl[i]
            if hit[i]:
                ramp = np.clip((np.arange(T0) - on[i] + 1) / 4.0, 0, 1)
                f[i] *= 1 - depth[i] * ramp
        e = np.zeros((n, T0))
        for t in range(1, T0):
            e[:, t] = 0.5 * e[:, t - 1] + rng.normal(0, 0.035, n)
        cols["O"].append(f * np.exp(e))
        for key, v in (("ind", np.full(n, k)), ("cls", cls), ("N", N), ("phi", phi), ("ys", ys),
                       ("chi", np.full(n, p["chi"]))):
            cols[key].append(v)
    W = {k: np.concatenate(v) for k, v in cols.items()}
    lim = np.array([CLASSES[c] for c in "ABC"])
    W["L"], W["U"] = lim[W["cls"], 0], lim[W["cls"], 1]
    n = len(W["N"])
    nu = rng.normal(0, NU, (n, T0))                          # hours not explained by output: leave, sickness, set-up
    # cancellations come in lumps: a month's cancelled share of the book is the industry's rate on average
    chit = np.minimum(0.6, W["chi"][:, None] * rng.gamma(1.5, 1 / 1.5, (n, T0)))
    Y, _, _, _, bk = simulate(W["O"], W["phi"], W["ys"], W["L"], W["U"], chit, nu)
    W.update(Y=Y, bk=bk, n=n)
    # hours worked over contract hours, as the survey reports them for every establishment and month
    W["z"] = W["phi"][:, None] + (1 - W["phi"])[:, None] * Y / W["ys"][:, None] + nu
    # the forward year the review asks about: every establishment's intake held at its July to December average
    Of = np.repeat(W["O"][:, T0 - 6:].mean(1)[:, None], H, axis=1)
    W["truth_Y"] = simulate(Of, W["phi"], W["ys"], W["L"], W["U"], W["chi"], np.zeros((n, H)), b0=np.zeros(n),
                            B0=bk[:, -1])[0]
    people(W, seed)
    # output per worker at capacity differs by establishment (its own stream, so no other draw moves): the survey's
    # output and orders are values at constant prices, Y times the workforce times this
    W["v"] = np.exp(np.random.default_rng(seed + 7).normal(0, 0.2, n))
    return W


# ------------------------------------------------------------------------------------------------ estimators

def cap_of(W, T, kq=1.0):
    Y = W["Y"][:, :T]
    return Y.max(1) if kq >= 1 else np.quantile(Y, kq, axis=1)


_BOOKS = {}


def books(W, T, kq=1.0, thr=0.985, chimode="ind", full=False):
    """The work in the books at the end of month T-1: orders less deliveries less cancellations, the cancellation
    rate fitted by industry so that a book is empty in the month output falls short of capacity."""
    key = (T, kq, thr, chimode, full, float(W["O"][:, :T].sum()), float(W["Y"][:, :T].sum()))
    if key not in _BOOKS:                 # the same world and conventions are asked for many times
        _BOOKS[key] = _books(W, T, kq, thr, chimode, full)
    return tuple(x.copy() if isinstance(x, np.ndarray) else x for x in _BOOKS[key])


def _books(W, T, kq=1.0, thr=0.985, chimode="ind", full=False):
    Y, O, ind, n = W["Y"][:, :T], W["O"][:, :T], W["ind"], W["n"]
    K = cap_of(W, T, kq)
    empty = Y < thr * K[:, None]

    def roll(chi):
        # the book is carried without a floor between two months it is known to be empty, so a rate that empties it
        # too early is charged, in the month output falls, what a rate that leaves work in it is charged: the work
        # the book is out by. A book still being worked off at the end is charged only if it is negative
        B = np.zeros(n)
        sq, ab = np.zeros(n), np.zeros(n)
        for t in range(T):
            gap = B - chi * np.maximum(B, 0) + O[:, t] - Y[:, t]
            sq += np.where(empty[:, t], gap ** 2, 0.0)
            ab += np.where(empty[:, t], np.abs(gap), 0.0)
            B = np.where(empty[:, t], 0.0, gap)
        neg = np.minimum(B, 0)
        return np.maximum(B, 0), sq + neg ** 2, ab - neg

    grid = np.arange(0.0, 0.0801, GRID)
    rolls = [roll(np.full(n, g)) for g in grid]
    sq = np.array([r[1] for r in rolls])                                  # grid x establishments
    ab = np.array([r[2] for r in rolls])
    chi = np.zeros(n)
    if chimode == "none":
        pass
    elif chimode == "pooled":
        chi[:] = grid[sq.sum(1).argmin()]
    else:
        for k in range(len(IND)):
            m = ind == k
            tot = {"ind": sq[:, m].sum(1), "abs": ab[:, m].sum(1), "med": np.median(sq[:, m], axis=1)}[chimode]
            chi[m] = grid[tot.argmin()]
    if full:
        return roll(chi)[0], chi, K, grid, sq, ab
    return roll(chi)[0], chi, K


def intake(W, T, mode):
    """The forward year's order intake: the last six months' average (the review's convention), or for a back-cast
    the orders actually booked."""
    if mode == "real":
        return W["O"][:, T:T + H]
    return np.repeat(W["O"][:, T - 6:T].mean(1)[:, None], H, axis=1)


def out_book(B, chi, K, Of):
    Yh = np.zeros_like(Of)
    B = B.copy()
    for h in range(Of.shape[1]):
        avail = B * (1 - chi) + Of[:, h]
        Yh[:, h] = np.minimum(K, avail)
        B = avail - Yh[:, h]
    return Yh


def out_flat(W, T, w=6):
    return np.repeat(W["Y"][:, T - w:T].mean(1)[:, None], H, axis=1)


def out_dl(W, T, Of, K, lags=12):
    """Output on the current and twelve lagged months of order intake, by industry, establishment effects in."""
    Y, O, ind, n = W["Y"][:, :T] / K[:, None], W["O"][:, :T] / K[:, None], W["ind"], W["n"]
    Oall = np.concatenate([O, Of / K[:, None]], axis=1)
    Yh = np.zeros((n, H))
    for k in range(len(IND)):
        m = np.where(ind == k)[0]
        rows = [np.column_stack([Oall[m, t - j] for j in range(lags + 1)]) for t in range(lags, T)]
        X = np.concatenate(rows)
        y = np.concatenate([Y[m, t] for t in range(lags, T)])
        fe = np.tile(np.arange(len(m)), T - lags)
        ym = np.array([y[fe == i].mean() for i in range(len(m))])
        xm = np.array([X[fe == i].mean(0) for i in range(len(m))])
        beta = np.linalg.lstsq(X - xm[fe], y - ym[fe], rcond=None)[0]
        for h in range(H):
            x = np.column_stack([Oall[m, T + h - j] for j in range(lags + 1)])
            Yh[m, h] = np.clip(ym + (x - xm) @ beta, 0, 1.0)
    return Yh * K[:, None]


# ------------------------------------------------------------------------------------------------ the accounts

def hours_line(W, T, K, line="est", win=0, lam=0.5):
    """Hours worked over contract hours on output over capacity, from the survey's months before T. est: a line for
    every establishment; common, ind: one line for all or for an industry, no establishment effects; common_fe,
    ind_fe: one slope for all or for an industry within establishments, each establishment its own level; pp, ppc:
    the establishment's slope pooled partially (weight lam) toward its industry's or the common within slope."""
    t0 = T - win if win else 0
    y, z, ind = W["Y"][:, t0:T] / K[:, None], W["z"][:, t0:T], W["ind"]
    ym, zm = y.mean(1), z.mean(1)
    yc, zc = y - ym[:, None], z - zm[:, None]
    sxy, sxx = (yc * zc).sum(1), (yc ** 2).sum(1)
    est = sxy / np.maximum(sxx, 1e-9)
    allfe = sxy.sum() / sxx.sum()
    indfe = np.zeros(W["n"])
    for k in range(len(IND)):
        m = ind == k
        indfe[m] = sxy[m].sum() / sxx[m].sum()
    if line in ("common", "ind"):
        a, s = np.zeros(W["n"]), np.zeros(W["n"])
        for k in ([None] if line == "common" else range(len(IND))):
            m = np.ones(W["n"], dtype=bool) if k is None else ind == k
            yy, zz = y[m].ravel(), z[m].ravel()
            s[m] = ((yy - yy.mean()) * (zz - zz.mean())).sum() / ((yy - yy.mean()) ** 2).sum()
            a[m] = zz.mean() - s[m] * yy.mean()
        return a, s
    s = {"est": est, "common_fe": np.full(W["n"], allfe), "ind_fe": indfe,
         "pp": lam * indfe + (1 - lam) * est, "ppc": lam * allfe + (1 - lam) * est}[line]
    return zm - s * ym, s


def one_account(W, T, start=1.0):
    """One account for the establishment, run on its recorded hours between its class limits."""
    b = W["U"] * start
    for t in range(T):
        b = np.clip(b + C * (W["z"][:, t] - 1), -W["L"], W["U"])
    return b


_COH = {}


def cohort_state(W, T, pre="norm", within="prop", first=1.0):
    """Every entry cohort at the end of month T-1. Heads: the register's year-end table by year of entry, a year's
    survivors split over its months by the month's entries (prop) or evenly (even). Balance: each cohort's account
    replayed from nil at entry on the establishment's recorded hours (the entry month's hours counted first times);
    the employees who entered before 2019 start January 2019 full (full) or with what the 2019 level of hours had
    put in their accounts since the middle of their year of entry (norm)."""
    key = (T, pre, within, first, float(W["z"][:, :T].sum()))
    if key in _COH:
        return _COH[key]
    n, L, U = W["n"], W["L"], W["U"]
    tabT = W["tab"][:, T // 12 - 1, :]
    heads, bal = np.zeros((n, 11 + T)), np.zeros((n, 11 + T))
    heads[:, :11] = tabT[:, :11]
    for y in range(T // 12):
        e = W["ent"][:, 12 * y:12 * y + 12]
        w = e / np.maximum(e.sum(1, keepdims=True), 1e-9) if within == "prop" else np.full(e.shape, 1 / 12.0)
        heads[:, 11 + 12 * y:23 + 12 * y] = tabT[:, 11 + y][:, None] * w
    f0 = C * (W["z"][:, :12].mean(1) - 1)
    bal[:, 0] = U
    for g in range(1, 11):
        bal[:, g] = U if pre == "full" else np.clip(f0 * (12 * (11 - g) - 6), 0, U)
    act = np.zeros(11 + T)
    act[:11] = 1
    for t in range(T):
        act[11 + t] = first
        bal = np.clip(bal + (C * (W["z"][:, t] - 1))[:, None] * act[None, :], -L[:, None], U[:, None])
        act[11 + t] = 1
    _COH[key] = (heads, bal)
    return heads, bal


def young(W, y, k):
    """The share of the heads at year end y (0 is 2019) who entered in the last k calendar years, from the table."""
    g = np.arange(NG)[None, :]
    k = np.broadcast_to(np.asarray(k, dtype=float), (W["n"],))[:, None]
    return (W["tab"][:, y, :] * ((g > 11 + y - k) & (g >= 1) & (g <= 11 + y))).sum(1) / W["N"]


def fill_years(W):
    """The years an account takes to fill from nil at the establishment's 2019 level of hours."""
    f0 = np.maximum(C * (W["z"][:, :12].mean(1) - 1), 0.5)
    return W["U"] / f0 / 12.0


def accounts(W, T, K, own, held, how="cohort", **v):
    """The hours claimed per employee in each forward month under the route's own output path and under output
    held, and the average balance at the end of the record. cohort: every entry cohort's own account (the golden).
    one: one account for the establishment. kappa, theta: one account that claims once it has fallen a share kappa
    of its limits' span, or theta hours, below its upper limit. cut: the employees who entered in year X or later
    hold what the establishment's account holds less a full account (or the share shift of one); smart: the same
    for those who entered within mult times the years an account takes to fill. empty: nothing left in any
    account."""
    line = v.get("line", "est")
    a, s = hours_line(W, T, K, "pp" if line == "half" else line, v.get("win", 0), v.get("lam", 0.5))
    zf = lambda Yh: a[:, None] + s[:, None] * Yh / K[:, None]
    N, L, U = W["N"], W["L"], W["U"]
    Lx = L
    if how == "cohort":
        heads, bal = cohort_state(W, T, v.get("pre", "norm"), v.get("within", "prop"), v.get("first", 1.0))
    else:
        b1 = one_account(W, T, v.get("start", 1.0))
        heads, bal = N[:, None].astype(float), b1[:, None]
        if how in ("kappa", "theta"):
            Lx = (v["kappa"] * (U + L) if how == "kappa" else np.full(len(N), float(v["theta"]))) - U
            bal = np.maximum(bal, -Lx[:, None])
        elif how in ("cut", "smart"):
            y = T // 12 - 1
            k = (2019 + y - v["X"] + 1) if how == "cut" else np.ceil(v.get("mult", 1.0) * fill_years(W))
            w = young(W, y, k)
            heads = np.column_stack([N * (1 - w), N * w])
            bal = np.column_stack([b1, np.maximum(b1 - v.get("shift", 1.0) * U, -L)])
        elif how == "empty":
            bal = -L[:, None].astype(float)
    return (project_cohorts(heads, bal, zf(own), Lx, U, N), project_cohorts(heads, bal, zf(held), Lx, U, N),
            (heads * bal).sum(1) / N)


# ------------------------------------------------------------------------------------------------ routes
# every route returns the hours claimed per employee for each establishment and forward month under its own output
# path and under output held at the last six months' average, with its balance and its output path where it has one

def r_golden(W, T=T0, mode="pin", s1="cohort", s2="book", **v):
    K = cap_of(W, T, v.get("kq", 1.0))
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    B = None
    if s2 == "book":
        B, chi, _ = books(W, T, v.get("kq", 1.0), v.get("thr", 0.985), v.get("chimode", "ind"))
        own = out_book(B, chi, K, Of)
    elif s2 == "drop":
        own = np.minimum(K[:, None], Of)
        B = np.zeros(W["n"])
    elif s2 == "dl":
        own = out_dl(W, T, Of, K)
    elif s2 == "cut":                 # an establishment booking under nine tenths of its output falls to its intake
        own = held.copy()
        low = Of[:, 0] < 0.9 * held[:, 0]
        own[low, v.get("m0", 0):] = np.minimum(K[low, None], Of[low, v.get("m0", 0):])
    else:                             # the hurried books: output stays where the last months left it
        own = out_flat(W, T, v.get("w", 6))
    if s1 != "carry":
        co, ch, b = accounts(W, T, K, own, held, s1, **v)
        return dict(own=co, held=ch, bal=b, Y=own, B=B)
    # the hurried accounts: today's claiming is the state. Who claims keeps claiming, and claims the hours lost with
    # any further fall in output in proportion; who absorbs a shortfall today keeps absorbing it
    base = W["cl"][:, T - 6:T].mean(1)[:, None]
    yb = W["Y"][:, T - 6:T].mean(1)[:, None]
    more = np.where(base > 0, C * np.maximum(0, (yb - own) / yb), 0.0)
    return dict(own=base + more, held=np.repeat(base, H, axis=1), bal=None, Y=own, B=B)


def r_direct(W, T=T0, mode="pin"):
    base = np.repeat(W["cl"][:, T - 3:T].mean(1)[:, None], H, axis=1)
    return dict(own=base, held=base, bal=None, Y=None)


def r_dose(W, T=T0, mode="pin", by="width", grp="class", lam=0.0, cov=0, out="book"):
    """The chain calibrated end to end on the ledger: the share of a month's shortfall of hours that was claimed,
    by how far the establishment's one account (run on its recorded hours) stood from its lower limit, read off
    every establishment-month of the record in bins, for all establishments, by agreement class or by industry
    (an industry's bins pooled toward all with weight lam, and taken from all where it has under five months);
    with cov, the share of the heads who entered in the last cov years (or within the years an account takes to
    fill) beside it, a slope in every bin."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    if out == "book":
        B, chi, _ = books(W, T)
        own = out_book(B, chi, K, Of)
    else:
        own = out_dl(W, T, Of, K) if out == "dl" else held
    a, s = hours_line(W, T, K)
    n, L, U = W["n"], W["L"], W["U"]
    wid = (U + L) if by == "width" else np.ones(n)
    edges = (np.concatenate([[1e-9], np.linspace(0.1, 1.0, 10)]) if by == "width"
             else np.concatenate([[1e-9], np.arange(20.0, 401.0, 20.0)]))
    nb = len(edges) + 1
    b = U.astype(float).copy()
    R, S = np.zeros((n, T)), np.zeros((n, T))
    for t in range(T):
        b = np.clip(b + C * (W["z"][:, t] - 1), -L, U)
        R[:, t] = (b + L) / wid
        S[:, t] = C * np.maximum(0, 1 - W["z"][:, t])
    use = S > 1.0
    use[:, :12] = False
    share = np.clip(W["cl"][:, :T] / np.maximum(S, 1e-9), 0, 1)
    bins = np.digitize(R, edges)
    ky = None
    if cov:
        ky = np.ceil(fill_years(W)) if cov == "fill" else cov
        yr = [young(W, y, ky) for y in range(T // 12)]
        yg = np.column_stack([yr[max(0, t // 12 - 1)] for t in range(T)])
        y1 = yr[T // 12 - 1]

    def curve(mask):
        m = use & mask[:, None]
        cnt = np.bincount(bins[m], minlength=nb).astype(float)
        mean = np.bincount(bins[m], weights=share[m], minlength=nb) / np.maximum(cnt, 1)
        beta, ybar = np.zeros(nb), np.zeros(nb)
        if cov:
            for j in range(nb):
                mj = m & (bins == j)
                if mj.sum() >= 30:
                    xx, yy = yg[mj], share[mj]
                    ybar[j] = xx.mean()
                    beta[j] = ((xx - ybar[j]) * (yy - yy.mean())).sum() / max(((xx - ybar[j]) ** 2).sum(), 1e-9)
        return cnt, mean, beta, ybar

    def filled(cnt, mean):
        ok = np.where(cnt >= 5)[0]
        if not len(ok):
            return None
        out_ = np.interp(np.arange(nb), ok, mean[ok])
        if cnt[0] < 5:
            out_[0] = 1.0
        return out_

    allc = curve(np.ones(n, dtype=bool))
    base = filled(allc[0], allc[1])
    key = np.zeros(n, dtype=int) if grp == "all" else (W["cls"] if grp == "class" else W["ind"])
    tabl, beta, ybar = np.zeros((n, nb)), np.zeros((n, nb)), np.zeros((n, nb))
    for kv in np.unique(key):
        m = key == kv
        c = curve(m)
        own_c = np.where(c[0] >= 5, c[1], base)
        w = lam if grp == "ind" else 0.0
        tabl[m] = (1 - w) * own_c + w * base if grp != "all" else base
        beta[m], ybar[m] = allc[2], allc[3]
    res = {}
    for name, Yh in (("own", own), ("held", held)):
        bb = one_account(W, T)
        cl = np.zeros((n, H))
        for h in range(H):
            zf = a + s * Yh[:, h] / K
            bb = np.clip(bb + C * (zf - 1), -L, U)
            j = np.digitize((bb + L) / wid, edges)
            sh = tabl[np.arange(n), j]
            if cov:
                sh = sh + beta[np.arange(n), j] * (y1 - ybar[np.arange(n), j])
            cl[:, h] = np.clip(sh, 0, 1) * C * np.maximum(0, 1 - zf)
        res[name] = cl
    res.update(bal=None, Y=own, B=B if out == "book" else None)
    return res


# ------------------------------------------------------------------------------------------------ figures

def booked(W, T):
    """The book as booked: orders less deliveries, cumulated, no cancellation taken off."""
    key = ("booked", T)
    if key not in W:
        W[key] = books(W, T, chimode="none")[0]
    return W[key]


def figures(W, r, T=T0):
    """Every figure the answer blocks state, from one route's hours: each industry's 2027 short-time hours as a
    share of contract hours, the part from establishments with no claim in the last six months, the three causes
    nationally, the hours standing in pumps' accounts and machine tools' 2027 output against its last six months."""
    N, ind = W["N"], W["ind"]
    own, held = r["own"].sum(1) * N, r["held"].sum(1) * N
    newc = W["cl"][:, T - 6:T].sum(1) == 0
    now = W["cl"][:, T - 1] > 0
    out = {}
    for k, name in enumerate(IND):
        m = ind == k
        den = N[m].sum() * C * H
        out[name] = 100 * own[m].sum() / den
        out["new_" + name] = 100 * own[m & newc].sum() / den
    den = N.sum() * C * H
    out["cz_claiming"] = 100 * held[now].sum() / den
    out["cz_accounts"] = 100 * held[~now].sum() / den
    out["cz_books"] = 100 * (own.sum() - held.sum()) / den
    b = r["bal"] if r.get("bal") is not None else one_account(W, T)
    m = ind == IND.index("pumps")
    out["c_bal_pumps"] = float((b[m] * N[m]).sum() / N[m].sum())
    # the work in each industry's books at the end of the record, in months of its last six months' output, at
    # constant prices (machine tools' is the second step's own figure); a route that keeps no book of its own
    # states the book as booked, orders less deliveries
    Bk = r["B"] if r.get("B") is not None else booked(W, T)
    valv = N * W["v"]
    for k, name in enumerate(IND):
        m = ind == k
        out["book_" + name] = float((Bk[m] * valv[m]).sum() / (W["Y"][m, T - 6:T].mean(1) * valv[m]).sum())
    out["c_book_machine_tools"] = out["book_machine_tools"]
    m = ind == IND.index("machine_tools")
    # machine tools' monthly output in the forward year against its last six months, in per cent (printed, never
    # graded)
    Yh = r["Y"] if r.get("Y") is not None else out_flat(W, T)
    val = (N * W["v"])[m, None]
    out["c_out_machine_tools"] = float(100 * (Yh[m] * val).sum() / (H / 6.0 * (W["Y"][m, T - 6:T] * val).sum()))
    return out



def truth_figures(W):
    return figures(W, dict(own=W["truth_cl"], held=W["truth_held"], bal=W["balT"], Y=W["truth_Y"],
                           B=W["bk"][:, -1]))


# the battery: every convention of the golden a careful rebuild could set otherwise, each with its alternatives. The
# family the bands and the forcing rest on is every combination with up to three of them switched at once
SWITCHES = {
    "pre": ["norm", "full"],             # the employees who entered before 2019: accounts as the 2019 hours fill them, or full
    "within": ["prop", "even"],          # a year's survivors over its months: by the month's entries, or evenly
    "first": [1.0, 0.5, 0.0],            # the entry month's hours counted whole, by half, or from the month after
    "line": ["est", "ind_fe", "half"],   # the hours line: each establishment's, the industry's slope, halfway
    "win": [0, 60, 36],                  # the months the hours line is fitted on: all, the last 60, the last 36
    "kq": [1.0, 0.99, 0.98],             # capacity: the highest output, or its 99th or 98th percentile
    "thr": [0.985, 0.975, 0.99],         # output under this share of capacity: the book is empty
    "chimode": ["ind", "abs"],           # the withdrawal rate by the squares or by the absolute work out by
}
SWITCH_NAMES = {
    ("pre", "full"): "entered before 2019: accounts full", ("within", "even"): "a year's survivors evenly by month",
    ("first", 0.5): "half the entry month's hours", ("first", 0.0): "hours from the month after entry",
    ("line", "ind_fe"): "the industry's hours slope", ("line", "half"): "hours slope halfway to the industry's",
    ("win", 60): "hours line on the last 60 months", ("win", 36): "hours line on the last 36 months",
    ("kq", 0.99): "capacity at the 99th percentile", ("kq", 0.98): "capacity at the 98th percentile",
    ("thr", 0.975): "book empty under 97.5 per cent", ("thr", 0.99): "book empty under 99 per cent",
    ("chimode", "abs"): "withdrawal rate by absolute work out by",
}


def cross(W, maxk=3, T=T0, mode="pin"):
    """Every combination of the battery's switches with at most maxk switched, the shared pieces computed once."""
    import itertools
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    bookC = {}
    keys = list(SWITCHES)
    out = []
    for combo in itertools.product(*[SWITCHES[k] for k in keys]):
        v = dict(zip(keys, combo))
        nsw = sum(v[k] != SWITCHES[k][0] for k in keys)
        if nsw > maxk:
            continue
        bk = (v["kq"], v["thr"], v["chimode"])
        if bk not in bookC:
            B, chi, K = books(W, T, v["kq"], v["thr"], v["chimode"])
            bookC[bk] = (out_book(B, chi, K, Of), B, K)
        own, B, K = bookC[bk]
        co, ch, b = accounts(W, T, K, own, held, "cohort", **v)
        out.append((v, nsw, figures(W, dict(own=co, held=ch, bal=b, Y=own, B=B), T)))
    return out


def episodes(W, T, K):
    """For every establishment, the runs of months its orders stood under nine tenths of its output while it still
    worked at capacity (a book being worked off). A run is completed when output then fell under capacity."""
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    n = W["n"]
    q = np.ones((n, T))
    for t in range(2, T):
        q[:, t] = O[:, t - 2:t + 1].mean(1) / np.maximum(Y[:, t - 2:t + 1].mean(1), 1e-9)
    atcap = Y >= 0.985 * K[:, None]
    done, open_ = [], {}
    for i in range(n):
        start = None
        for t in range(T):
            if start is None and q[i, t] < 0.9 and atcap[i, t]:
                start = t
            elif start is not None and not atcap[i, t]:
                done.append((i, start, t - start))
                start = None
            elif start is not None and q[i, t] >= 1.0:
                start = None
        if start is not None:
            open_[i] = start
    return done, open_


def r_cut_lag(W, T=T0, mode="pin", pooled=True, km=False):
    """The cut rule at an onset read off the record: the months a book lasted in the completed runs (their median,
    pooled or by industry; with km the median of the survival curve with the open runs kept in as censored, and
    the longest run seen where the curve never reaches a half), counted from the month each open run began. The
    accounts are the golden's."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    done, open_ = episodes(W, T, K)
    ind = W["ind"]

    def med(mask):
        d = np.array([ln for i, st, ln in done if mask[i]])
        if not km:
            return np.median(d) if len(d) else np.nan
        cen = np.array([T - st for i, st in open_.items() if mask[i]])
        ev = np.concatenate([d, cen])
        dd = np.concatenate([np.ones(len(d)), np.zeros(len(cen))])
        o = np.argsort(ev, kind="stable")
        ev, dd = ev[o], dd[o]
        S = np.cumprod(1 - dd / (len(ev) - np.arange(len(ev))))
        below = np.where(S <= 0.5)[0]
        return ev[below[0]] if len(below) else ev.max()

    lag = np.full(W["n"], med(np.ones(W["n"], dtype=bool)))
    if not pooled:
        for k in range(len(IND)):
            lk = med(ind == k)
            if not np.isnan(lk):
                lag[ind == k] = lk
    own = held.copy()
    for i in np.where(Of[:, 0] < 0.9 * held[:, 0])[0]:
        m0 = int(max(0, min(H, round(open_.get(i, T - 1) + lag[i] - T))))
        own[i, m0:] = np.minimum(K[i], Of[i, m0:])
    co, ch, b = accounts(W, T, K, own, held)
    return dict(own=co, held=ch, bal=b, Y=own, B=None), lag


def asbooked_path(W, T, K, with_age=False):
    """The book as booked, month by month: orders less deliveries, set to zero in the months output fell short."""
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    B, age = np.zeros(W["n"]), np.zeros(W["n"])
    path, stood = np.zeros((W["n"], T)), np.zeros((W["n"], T))
    for t in range(T):
        B = np.where(empty[:, t], 0.0, np.maximum(B + O[:, t] - Y[:, t], 0))
        age = np.where(B > 0, age + 1, 0)                  # months the book has stood since it was last empty
        path[:, t], stood[:, t] = B, age
    return (path, stood) if with_age else path


def delivered_shares(W, T, K):
    """For every completed run: its length, the share of the book as booked at its start that was delivered, and
    the months that book had stood."""
    path, stood = asbooked_path(W, T, K, with_age=True)
    done, open_ = episodes(W, T, K)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    rows = []
    for i, st, ln in done:
        b0 = path[i, st - 1] if st > 0 else 0.0
        if b0 > 0.3:
            rows.append((i, ln, (Y[i, st:st + ln] - O[i, st:st + ln]).sum() / b0, stood[i, st - 1]))
    return rows, path, open_


def r_cut_share(W, T=T0, mode="pin", pooled=False):
    """The book as booked calibrated on the completed runs: the share of the book at a run's start that was
    delivered before output fell (the industry's median, or the pooled one), applied to every open run's book at
    its start; output falls to the intake the month that share is worked off. The accounts are the golden's."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    rows, path, open_ = delivered_shares(W, T, K)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    allr = np.array([r[2] for r in rows])
    fac = np.zeros(len(IND))
    for k in range(len(IND)):
        rk = np.array([r[2] for r in rows if W["ind"][r[0]] == k])
        fac[k] = np.median(rk) if (len(rk) >= 5 and not pooled) else np.median(allr)
    own = held.copy()
    Bk = np.zeros(W["n"])
    for i in np.where(Of[:, 0] < 0.9 * held[:, 0])[0]:
        st = open_.get(i)
        if st is None:
            continue
        left = fac[W["ind"][i]] * (path[i, st - 1] if st > 0 else 0.0) - (Y[i, st:T] - O[i, st:T]).sum()
        Bk[i] = max(left, 0.0)
        m0 = int(max(0, min(H, round(left / max(K[i] - Of[i, 0], 1e-6)))))
        own[i, m0:] = np.minimum(K[i], Of[i, m0:])
    co, ch, b = accounts(W, T, K, own, held)
    return dict(own=co, held=ch, bal=b, Y=own, B=Bk), fac


def backcast(W, route, **kw):
    """The check on the members' own records: the route run on the records to December 2025 with the 2026 orders
    as booked, its 2026 hours by industry against the ledger, mean absolute gap in points of contract hours."""
    T = T0 - H
    r = route(W, T=T, mode="real", **kw)
    N, ind = W["N"], W["ind"]
    gap = []
    for k in range(len(IND)):
        m = ind == k
        den = N[m].sum() * C * H
        gap.append(abs(100 * (r["own"][m].sum(1) * N[m]).sum() / den
                       - 100 * (W["cl"][m, T:T0].sum(1) * N[m]).sum() / den))
    return float(np.mean(gap))



MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def print_battery(res, gold, tr, ids):
    """The battery as the note carries it: each switch alone, then the family's range with one, two and three of
    them switched at once, the calls held, and where the truth sits."""
    gcall = tuple(sorted(m for m in MEMBERS if gold[m] >= LINE))
    print("battery, one switch at a time (figure, change against the golden):")
    print("  %-44s" % "switch" + "".join("%16s" % m[:13] for m in ("pumps", "machine_tools", "rail_vehicles", "drives",
                                                                 "c_bal_pumps", "c_book_mach")))
    for v, n, f in res:
        if n != 1:
            continue
        key = [(k, v[k]) for k in SWITCHES if v[k] != SWITCHES[k][0]][0]
        print("  %-44s" % SWITCH_NAMES[key] + "".join("%9.2f (%+.2f)" % (f[i], f[i] - gold[i]) for i in (
            "pumps", "machine_tools", "rail_vehicles", "drives", "c_bal_pumps", "c_book_machine_tools")))
    print("battery, stacked: %d rebuilds with up to three switches at once (%d singles, %d pairs, %d threes)" % (
        sum(1 for v, n, f in res if n), sum(1 for v, n, f in res if n == 1), sum(1 for v, n, f in res if n == 2),
        sum(1 for v, n, f in res if n == 3)))
    print("  %-22s %8s %8s  %-17s %-17s %-17s" % ("figure", "truth", "golden", "singles", "pairs", "threes"))
    for fid in ids:
        row = "  %-22s %8.2f %8.2f " % (fid, tr[fid], gold[fid])
        for k in (1, 2, 3):
            xs = [f[fid] for v, n, f in res if 0 < n <= k]
            row += " %7.2f..%-8.2f" % (min(xs), max(xs))
        print(row)
    for k in (1, 2, 3):
        sub = [f for v, n, f in res if 0 < n <= k]
        bad = sum(1 for f in sub if tuple(sorted(m for m in MEMBERS if f[m] >= LINE)) != gcall)
        print("  stacked forcing, up to %d switched: %d of %d rebuilds file the golden's call" % (k, len(sub) - bad,
                                                                                               len(sub)))
    for m in MEMBERS:
        xs = [f[m] for v, n, f in res if n]
        side = min(xs) - LINE if gold[m] >= LINE else LINE - max(xs)
        print("  stacked forcing, %-14s golden %5.2f, family %5.2f to %5.2f: nearest rebuild %.2f %s the line" % (
            m, gold[m], min(xs), max(xs), side, "over" if gold[m] >= LINE else "under"))


def print_refutations(W):
    """The rebuilds kept out of the family, each against a figure from the records themselves."""
    T = T0
    B, chi, K, grid, sq, ab = books(W, T, full=True)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    one = grid[sq.sum(1).argmin()]
    print("refutation, one cancellation rate for all (%.3f a month) against each industry's own: establishment-months "
          "delivered from a book more than a quarter month short | work the book still showed in the month output "
          "fell, months of work" % one)
    for lab_, vec in (("own", chi), ("one", np.full(W["n"], one))):
        Bk, neg, left, nleft = np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"])
        for t in range(T):
            gap = Bk - vec * np.maximum(Bk, 0) + O[:, t] - Y[:, t]
            first = empty[:, t] & (~empty[:, t - 1] if t else True)
            left += np.where(first, gap, 0.0)
            nleft += first
            neg += (~empty[:, t]) & (gap < -0.25)
            Bk = np.where(empty[:, t], 0.0, gap)
        print("  %-9s " % ("own rate" if lab_ == "own" else "one rate") + "; ".join("%s %.3f: %d, %+.2f" % (
            name, vec[W["ind"] == k][0], neg[W["ind"] == k].sum(),
            left[W["ind"] == k].sum() / max(nleft[W["ind"] == k].sum(), 1)) for k, name in enumerate(IND)))
    fo = figures(W, r_golden(W, chimode="pooled"))
    print("  one rate for all files: " + ", ".join("%s %.2f" % (m, fo[m]) for m in MEMBERS))
    print("rival inside the bands, the cancellation rate by the median establishment's loss (the rate by least "
          "squares and by least absolute work out by beside it):")
    for k, name in enumerate(IND):
        m = W["ind"] == k
        med = np.median(sq[:, m], axis=1)
        j = int(sq[:, m].sum(1).argmin())
        lo, hi = max(0, j - 5), min(len(grid), j + 6)
        flat = [g for g, x in zip(grid, med) if x <= med.min() * 1.10 + 1e-6]
        print("  %-14s least squares %.3f, least absolute %.3f, median loss lowest at %.3f and within a tenth of its "
              "lowest from %.3f to %.3f" % (name, grid[j], grid[int(ab[:, m].sum(1).argmin())], grid[int(med.argmin())],
                                             min(flat), max(flat)))
    fm = figures(W, r_golden(W, chimode="med"))
    print("  the median loss files: " + ", ".join("%s %.2f" % (m, fm[m]) for m in MEMBERS))


def print_people(W, gold, lost, tr):
    """What the employees' own accounts leave in every industry's records, for the note."""
    T, N, L, U, ind = T0, W["N"], W["L"], W["U"], W["ind"]
    b = U.astype(float).copy()
    room = np.zeros((W["n"], T))
    for t in range(T):
        b = np.clip(b + C * (W["z"][:, t] - 1), -L, U)
        room[:, t] = b + L
    cl, hc = W["cl"][:, :T], W["hc"][:, :T]
    early = (cl > 0) & (room > 1.0)
    first = (cl > 0) & np.column_stack([np.ones(W["n"], dtype=bool), cl[:, :-1] == 0])
    heads, bal = cohort_state(W, T)
    y = T // 12 - 1
    print("footprint, the employees' own accounts by industry: establishment-months with a claim | of them with the "
          "establishment's one account still above its lower limit | employees claimed for in the first month of a "
          "claim, share of the workforce | heads who entered in the last 2 and the last 5 years, share | years an "
          "account takes to fill at the 2019 hours, median | average balance at the end of 2026: every cohort's "
          "account, one account, true | employees within 100 hours of the lower limit, share: cohorts, one account")
    for k, name in enumerate(IND):
        m = ind == k
        w = N[m] / N[m].sum()
        near_c = ((bal[m] + L[m, None] < 100) * heads[m]).sum() / heads[m].sum()
        near_1 = (((b[m] + L[m]) < 100) * N[m]).sum() / N[m].sum()
        print("  %-14s %5d | %5d | %.2f | %.2f, %.2f | %4.1f | %6.1f, %6.1f, %6.1f | %.2f, %.2f" % (
            name, (cl[m] > 0).sum(), early[m].sum(),
            (hc[m][first[m]] / N[m][np.where(first[m])[0]]).mean() if first[m].any() else float("nan"),
            (young(W, y, 2)[m] * w).sum(), (young(W, y, 5)[m] * w).sum(), np.median(fill_years(W)[m]),
            ((heads[m] * bal[m]).sum(1) / N[m] * w).sum(), (b[m] * w).sum(), (W["balT"][m] * w).sum(), near_c, near_1))
    # the check on the members' own records: the employees claimed for, month by month, against what each account
    # model says of them (one account says all or none)
    g = (cl > 0) & (np.arange(T)[None, :] >= 12)
    print("referee, the employees claimed for as a share of the workforce in the %d establishment-months with a "
          "claim: recorded mean %.2f; under one account per establishment 1.00 in every one; share of these months "
          "with under half the workforce claimed for %.2f, by industry: %s" % (
              g.sum(), (hc / N[:, None])[g].mean(), ((hc / N[:, None])[g] < 0.5).mean(),
              ", ".join("%s %.2f" % (name, ((hc / N[:, None])[g & (ind == k)[:, None]] < 0.5).mean())
                        for k, name in enumerate(IND) if (g & (ind == k)[:, None]).any())))


def print_footprints(W, gold, asb, tr):
    """What the withdrawals leave in every industry's records, for the note."""
    T = T0
    print("footprint, agreement classes by industry: establishments | of them ever claiming | months with a claim")
    for k, name in enumerate(IND):
        row = "  %-14s" % name
        for c in range(3):
            m = (W["ind"] == k) & (W["cls"] == c)
            row += "  %s %3d | %3d | %4d" % ("ABC"[c], m.sum(), (W["cl"][m] > 0).any(1).sum(), (W["cl"][m] > 0).sum())
        print(row)
    B, chi, K = books(W, T)
    B0 = books(W, T, chimode="none")[0]
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    Bk, left, nleft = np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"])
    for t in range(T):
        gap = Bk + O[:, t] - Y[:, t]
        first = empty[:, t] & (~empty[:, t - 1] if t else True) & (Bk > 0.5)
        left += np.where(first, gap, 0.0)
        nleft += first
        Bk = np.where(empty[:, t], 0.0, np.maximum(gap, 0))
    print("footprint, withdrawals by industry: fitted rate a month (true) | run-outs of a book of half a month or "
          "more, and the work the book as booked still showed in them (months) | work in the books at the end of "
          "2026 as booked, fitted, true (months) | 2027 short-time share as booked, golden")
    for k, name in enumerate(IND):
        m = W["ind"] == k
        w = W["N"][m] / W["N"][m].sum()
        print("  %-14s %.3f (%.3f) | %3d, %.2f | %5.2f, %5.2f, %5.2f | %5.2f, %5.2f" % (
            name, chi[m][0], W["chi"][m].mean(), nleft[m].sum(), left[m].sum() / max(nleft[m].sum(), 1),
            (B0[m] / K[m] * w).sum(), (B[m] / K[m] * w).sum(), (W["bk"][m, -1] * w).sum(), asb[name], gold[name]))


def make_spec(seed=SEED, verbose=True):
    W = build(seed)
    tr = truth_figures(W)
    res = cross(W, 3)
    gold = [f for v, n, f in res if n == 0][0]
    fam = [f for v, n, f in res if n > 0]
    F = lambda **kw: figures(W, r_golden(W, **kw))
    D = lambda **kw: figures(W, r_dose(W, **kw))
    lat = {"S1": F(s1="one"), "S2": F(s2="flat"), "S1+S2": F(s1="one", s2="flat")}
    reflex = lat["S1+S2"]
    hur = F(s1="carry", s2="flat")
    drc = figures(W, r_direct(W))
    rig = F(s1="one", s2="dl", line="ind_fe")
    gen = F(s1="cut", X=2019, chimode="none")
    cal = D(out="dl")
    cut = {"cutoff": F(s1="kappa", kappa=0.5, s2="cut"),
           "cutoff:a quarter of the span": F(s1="kappa", kappa=0.25, s2="cut"),
           "cutoff:three quarters of the span": F(s1="kappa", kappa=0.75, s2="cut"),
           "cutoff:from April": F(s1="kappa", kappa=0.5, s2="cut", m0=3),
           "cutoff:from July": F(s1="kappa", kappa=0.5, s2="cut", m0=6)}
    gens = {"generous:lag output": F(s1="cut", X=2019, s2="dl"),
            "generous:output dropped to the intake": F(s1="cut", X=2019, s2="drop"),
            "calibrated:one curve for all classes": D(grp="all", out="dl"),
            "calibrated:by industry": D(grp="ind", out="dl")}
    # the far side of each judgment (its default's mirror): nothing left in any account; no work left in any book
    over = {"S1": F(s1="empty"), "S2": F(s2="drop")}
    # the one-step fix once each is named: the employees who entered within the time an account takes to fill hold
    # half an account less than the rest; orders less deliveries as booked
    asb = F(chimode="none")
    short = {"S1": F(s1="smart", mult=1.0, shift=0.5), "S2": asb}
    BK = (("books made", {}), ("books lost", dict(s2="flat")))
    fams = {}
    # the panel family: hours on output, every pooling of the slope, each feeding the establishment's one account
    lines = [("one line for all industries", dict(line="common")), ("one line per industry", dict(line="ind")),
             ("establishment effects, one slope for all", dict(line="common_fe")),
             ("establishment effects, one slope per industry", dict(line="ind_fe")),
             ("a line per establishment", dict(line="est"))]
    lines += [("slopes pooled toward the industry's, weight %.2f" % w, dict(line="pp", lam=w))
              for w in (0.1, 0.25, 0.5, 0.75, 0.9)]
    lines += [("slopes pooled toward the common slope, weight %.2f" % w, dict(line="ppc", lam=w))
              for w in (0.1, 0.25, 0.5, 0.75, 0.9)]
    lines += [("a line per establishment, the account from nil in January 2019", dict(line="est", start=0.0)),
              ("a line per establishment, the account from half full", dict(line="est", start=0.5))]
    fams["panel"] = {"%s; %s" % (a, b): F(s1="one", **dict(kw, **bkw)) for a, kw in lines for b, bkw in BK}
    fams["depth, share of the span"] = {"claims once %.0f per cent of the span is drawn; %s" % (100 * kp, b):
                                        F(s1="kappa", kappa=kp, **bkw)
                                        for kp in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9) for b, bkw in BK}
    fams["depth, hours"] = {"claims once %d hours are drawn; %s" % (th, b): F(s1="theta", theta=th, **bkw)
                            for th in (40, 80, 120, 160, 200, 240, 280, 320, 360) for b, bkw in BK}
    fams["entry-year cut"] = {"entered %d or later a full account short; %s" % (X, b): F(s1="cut", X=X, **bkw)
                              for X in range(2019, 2027) for b, bkw in BK}
    fams["fill-time cut"] = {"entered within %.2f of the time to fill a full account short; %s" % (mu, b):
                             F(s1="smart", mult=mu, **bkw) for mu in (0.25, 0.5, 0.75, 1.0, 1.5) for b, bkw in BK}
    fams["fill-time cut, half an account"] = {
        "entered within %.2f of the time to fill half an account short; %s" % (mu, b):
        F(s1="smart", mult=mu, shift=0.5, **bkw) for mu in (0.5, 0.75, 1.0, 1.5, 2.0) for b, bkw in BK}
    fams["calibration"] = {}
    for by in ("width", "hours"):
        for grp, lam in (("all", 0.0), ("class", 0.0), ("ind", 0.0), ("ind", 0.25), ("ind", 0.5), ("ind", 0.75)):
            for cov in (0, 2, 5, "fill"):
                if by == "hours" and (grp == "all" or cov in (2,)):
                    continue
                for b, o in (("books made", "book"), ("books lost", "flat")):
                    lab_ = "claims on the account's distance from its limit in %s, %s%s%s; %s" % (
                        "shares of the span" if by == "width" else "hours",
                        {"all": "one curve", "class": "by class", "ind": "by industry"}[grp],
                        (" pooled %.2f toward all" % lam) if grp == "ind" and lam else "",
                        "" if not cov else (", heads entered within the time to fill beside it" if cov == "fill"
                                            else ", heads of the last %d years beside it" % cov), b)
                    fams["calibration"][lab_] = D(by=by, grp=grp, lam=lam, cov=cov, out=o)
    fams["claims carried"] = {"December's claiming carried, the books made": F(s1="carry"),
                              "the last quarter's claims carried": drc}
    s2p = {"the book as booked, the accounts made": asb,
           "lag output with the golden accounts": F(s2="dl"),
           "the golden accounts, output held at December": F(s2="flat", w=1),
           "the golden accounts, output held at the last quarter": F(s2="flat", w=3)}
    for m0 in range(H):
        s2p["the accounts made, output dropped to the intake from %s" % MONTHS[m0]] = F(s2="cut", m0=m0)
    lags = {}
    for lab_, kw in (("the pooled median of the completed runs", dict(pooled=True)),
                     ("each industry's median of its completed runs", dict(pooled=False)),
                     ("the pooled survival median, open runs censored", dict(pooled=True, km=True)),
                     ("each industry's survival median, open runs censored", dict(pooled=False, km=True))):
        r, lag = r_cut_lag(W, **kw)
        s2p["the accounts made, output dropped at the lag of " + lab_] = figures(W, r)
        lags[lab_] = [float(np.median(lag[W["ind"] == k])) for k in range(len(IND))]
    shares = {}
    for lab_, kw in (("each industry's", dict(pooled=False)), ("the pooled", dict(pooled=True))):
        r, fac = r_cut_share(W, **kw)
        s2p["the accounts made, the book as booked scaled by %s delivered share" % lab_] = figures(W, r)
        shares[lab_] = [float(x) for x in fac]
    fams["the books, accounts made"] = s2p
    score = {"golden": backcast(W, r_golden), "hedge": backcast(W, r_golden, s1="one", s2="flat"),
             "direct": backcast(W, r_direct), "rigorous": backcast(W, r_golden, s1="one", s2="dl", line="ind_fe"),
             "generous": backcast(W, r_golden, s1="cut", X=2019, chimode="none"),
             "calibrated": backcast(W, r_dose, out="dl"),
             "cutoff": backcast(W, r_golden, s1="kappa", kappa=0.5, s2="cut")}

    call_of = lambda f: tuple(sorted(m for m in MEMBERS if f[m] >= LINE))
    if verbose:
        ids = MEMBERS + ["c_bal_pumps", "c_out_machine_tools", "c_book_machine_tools", "cz_claiming", "cz_accounts",
                         "cz_books"] + ["new_" + m for m in MEMBERS] + [
                             "book_" + m for m in MEMBERS if m != "machine_tools"]
        cols = [("truth", tr), ("golden", gold), ("S1 lost", lat["S1"]), ("S2 lost", lat["S2"]), ("reflex", reflex),
                ("hurried", hur), ("direct", drc), ("rigor", rig), ("gener", gen), ("calib", cal),
                ("cutoff", cut["cutoff"]), ("S1 over", over["S1"]), ("S2 over", over["S2"]),
                ("S1 short", short["S1"]), ("S2 short", short["S2"])]
        print("%-22s" % "figure" + "".join("%9s" % c for c, _ in cols) + "   family lo..hi")
        for fid in ids:
            fv = [f[fid] for f in fam]
            print("%-22s" % fid + "".join("%9.2f" % f[fid] for _, f in cols) + "   %.2f..%.2f" % (min(fv), max(fv)))
        print()
        for c, f in cols + list(cut.items()) + list(gens.items()):
            print("call %-50s %s" % (c, ", ".join(call_of(f)) or "none"))
        print()
        print("the cut rule with the accounts made, by the month output is dropped to the intake:")
        print("  %-10s %14s %14s  call" % ("from", "machine_tools", "rail_vehicles"))
        for m0 in range(H):
            f = s2p["the accounts made, output dropped to the intake from %s" % MONTHS[m0]]
            print("  %-10s %14.2f %14.2f  %s (%s)" % (MONTHS[m0], f["machine_tools"], f["rail_vehicles"],
                                                    "right" if call_of(f) == call_of(gold) else "wrong",
                                                    ", ".join(call_of(f))))
        for lab_, lg in lags.items():
            f = s2p["the accounts made, output dropped at the lag of " + lab_]
            print("  at the lag of %s (months by industry: %s): machine_tools %.2f, rail_vehicles %.2f, %s (%s)" % (
                lab_, " ".join("%.0f" % x for x in lg), f["machine_tools"], f["rail_vehicles"],
                "right" if call_of(f) == call_of(gold) else "wrong", ", ".join(call_of(f))))
        for lab_, fc in shares.items():
            f = s2p["the accounts made, the book as booked scaled by %s delivered share" % lab_]
            print("  the book as booked scaled by %s delivered share (by industry: %s): machine_tools %.2f, "
                  "rail_vehicles %.2f, work in machine tools' books %.2f months, %s (%s)" % (
                      lab_, " ".join("%.2f" % x for x in fc), f["machine_tools"], f["rail_vehicles"],
                      f["c_book_machine_tools"], "right" if call_of(f) == call_of(gold) else "wrong",
                      ", ".join(call_of(f))))
        print()
        for s, m in (("S1", "pumps"), ("S2", "machine_tools")):
            sp = max(abs(f[m] - gold[m]) for f in fam)
            print("margin in battery spreads on %s (spread %.3f): golden over the line %.1f, %s lost %.1f, "
                  "rigorous %.1f, calibrated %.1f, generous %.1f, cutoff %.1f, shortcut %.1f" % (
                      m, sp, (gold[m] - LINE) / sp, s, (gold[m] - lat[s][m]) / sp, (gold[m] - rig[m]) / sp,
                      (gold[m] - cal[m]) / sp, (gold[m] - gen[m]) / sp, (gold[m] - cut["cutoff"][m]) / sp,
                      (gold[m] - short[s][m]) / sp))
        print("check scores (points of contract hours): " + ", ".join("%s %.2f" % kv for kv in score.items()))
        part = {"S1 lost alone": backcast(W, r_golden, s1="one"), "S2 lost alone": backcast(W, r_golden, s2="flat"),
                "the book as booked": backcast(W, r_golden, chimode="none"),
                "entered 2025 or later a full account short": backcast(W, r_golden, s1="cut", X=2024),
                "claims once half the span is drawn": backcast(W, r_golden, s1="kappa", kappa=0.5),
                "calibration by class, books made": backcast(W, r_dose, out="book")}
        print("check scores of the partial routes: " + ", ".join("%s %.2f" % kv for kv in part.items()))
        print()
        print_battery(res, gold, tr, ids)
        print()
        print_refutations(W)
        print()
        print_people(W, gold, lat["S1"], tr)
        print()
        print_footprints(W, gold, asb, tr)
        print()

    def member(m):
        return {"lines": [LINE], "truth": float(tr[m]), "golden": float(gold[m]),
                "family": [float(f[m]) for f in fam],
                "routes": {"direct": float(drc[m]), "rigorous": float(rig[m])}}

    said = {
        "S1": "A working-time account is kept for every employee and opens at nil on the day of entry, and no record "
              "holds a balance: the allowance is claimed for an employee once that employee's own account is empty.",
        "S2": "An establishment works at capacity while its order book lasts, and no record holds the work standing "
              "in the books or the orders withdrawn: output has not yet fallen to the order intake.",
    }
    comp_of = {"S1": "c_bal_pumps", "S2": "c_book_machine_tools"}
    stumps = {s: {"axis": {"S1": "unit", "S2": "what"}[s], "opens": {"S1": "pumps", "S2": "machine_tools"}[s],
                  "said_out_loud": said[s], "steps_left": 4,
                  "precedents": {"S1": ["N13", "L63", "L62"], "S2": ["N13", "L65", "N28"]}[s],
                  "sides": {"over": {m: float(over[s][m]) for m in MEMBERS}},
                  "one_fact_shortcut": {"members": {m: float(short[s][m]) for m in MEMBERS},
                                        "component": float(short[s][comp_of[s]])}}
              for s in STUMPS}

    def fig(fid, block, sentence=None, memb=None, floor=None):
        if memb is not None:
            f = {"id": fid, "block": block, "member": memb}
        else:
            fv = [float(x[fid]) for x in fam]
            f = {"id": fid, "block": block, "golden": float(gold[fid]), "family": fv,
                 "lattice": {k: float(v[fid]) for k, v in lat.items()},
                 "routes": {"rigorous": float(rig[fid]), "generous": float(gen[fid]), "calibrated": float(cal[fid]),
                            "hedge": float(reflex[fid]), "cutoff": float(cut["cutoff"][fid])}}
            if floor is not None:
                g = float(gold[fid])
                lo, hi = min(fv + [g]), max(fv + [g])
                room = corelib.BAND_ROOM * (hi - lo)
                f["band"] = [min(lo - room, g - floor), max(hi + room, g + floor)]
        if sentence:
            f["sentence"] = sentence
        return f

    figs = [fig("c_bal_pumps", "component", floor=4.0), fig("c_book_machine_tools", "component", floor=0.25)]
    for m in MEMBERS:
        f = fig(m, "ask", sentence="row_" + m, memb=m)
        fv = [float(x[m]) for x in fam] + [float(gold[m])]
        room = corelib.BAND_ROOM * (max(fv) - min(fv))
        fl = min(SHARE_FLOOR[0], SHARE_FLOOR[1] * float(gold[m]))
        f["band"] = [min(min(fv) - room, float(gold[m]) - fl), max(max(fv) + room, float(gold[m]) + fl)]
        figs.append(f)
        figs.append(fig("new_" + m, "ask", sentence="row_" + m,
                        floor=min(SHARE_FLOOR[0], SHARE_FLOOR[1] * float(gold["new_" + m]))))
        if m != "machine_tools":      # machine tools' book is the second step's component
            figs.append(fig("book_" + m, "ask", sentence="row_" + m,
                            floor=max(BOOK_FLOOR[0], BOOK_FLOOR[1] * float(gold["book_" + m]))))
    figs += [fig("cz_claiming", "ask", sentence="causes", floor=0.05),
             fig("cz_accounts", "ask", sentence="causes", floor=0.05),
             fig("cz_books", "ask", sentence="causes", floor=0.05)]

    run_routes = {"generous": {m: float(gen[m]) for m in MEMBERS}, "calibrated": {m: float(cal[m]) for m in MEMBERS},
                  "hedge": {m: float(reflex[m]) for m in MEMBERS}}
    for lab, c in list(cut.items()) + list(gens.items()):
        run_routes[lab] = {m: float(c[m]) for m in MEMBERS}
    spec = {"task": "task30 architecture 2", "call": "lines", "v4_hardened": True,
            "members": {m: member(m) for m in MEMBERS}, "stumps": stumps,
            "lattice": {k: {m: float(v[m]) for m in MEMBERS} for k, v in lat.items()},
            "falsification": {"check": "each route run on the records to December 2025 with the 2026 orders as "
                                       "booked: its 2026 short-time hours by industry against the claims ledger, "
                                       "mean absolute gap in points of contract hours",
                              "observes_target": False, "truth": 0.0, "golden": float(score["golden"]),
                              "rivals": {k: float(v) for k, v in score.items() if k != "golden"}},
            "run_routes": run_routes, "figures": figs,
            "_extra": {"fams": fams, "settings": dict(list(cut.items()) + list(gens.items()))}}
    return spec


def price_extra(spec, extra):
    """What every swept family's route and each further run-route setting earns, priced with corelib's own rubric
    functions on the same figures and bands corelib grades (printed for the note; it changes nothing in the spec)."""
    figs, _ = corelib._figures(spec, spec["lattice"])
    gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in MEMBERS})
    fams = dict(extra["fams"])
    fams["run route settings"] = extra["settings"]
    worst = []
    for fam, routes in fams.items():
        hs, vs, right = [], [], []
        for name, r in routes.items():
            call = corelib._calls(spec, {m: r[m] for m in MEMBERS})
            vf = lambda f, r=r: r[f["id"]]
            h, v = corelib._score(figs, call == gcall, vf), corelib._score_v4(figs, call == gcall, vf)
            hs.append(h)
            vs.append(v)
            if call == gcall:
                right.append(name)
            print("priced [%s] %s: call %s, house %.0f, v4-ECF %.0f; pumps %.2f, bearings %.2f, machine_tools %.2f, "
                  "rail_vehicles %.2f, balance %.1f" % (
                      fam, name, "right" if call == gcall else "wrong", h, v, r["pumps"], r["bearings"],
                      r["machine_tools"], r["rail_vehicles"], r["c_bal_pumps"]))
        worst.append((fam, len(routes), len(right), max(hs), max(vs)))
    print()
    for fam, k, nr, h, v in worst:
        print("family priced, %s: %d routes, %d file the golden's call, highest price house %.0f and v4-ECF %.0f" % (
            fam, k, nr, h, v))
    print()


def main():
    spec = make_spec(SEED)
    extra = spec.pop("_extra", None)
    price_extra(spec, extra)
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
