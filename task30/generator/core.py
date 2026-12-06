#!/usr/bin/env python3
"""task30 architecture 3, the core (stumping Part 1d, references/core-method.md).

The world: a lift maintenance contractor with six depots plans its 2026 engineer hours. Two things the plan needs
are held by no record. (S1, what) Which call-outs are controller faults, the kind the remote desk will clear from
January 2026: the technician's close code, the parts issue and the controller's own event class each record the
cause with their own errors, and the technicians' errors differ by depot. (S2, unit) What a job and a site visit
take: the timesheet spreads each day's paid hours over the job lines in proportion to standard times, so travel
and access time, which accrue per site visit, sit inside every per-job figure, and the 2026 schedule changes how
many jobs a visit carries.

Arithmetic on this world's own arrays: nothing here reads a prompt or solves a task. Standard library and numpy.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 30113
DEPOTS = ["Harnsea", "Colby Vale", "Thirlmoss", "Wexbourne", "Pennar", "Stowick"]
ND = len(DEPOTS)
KINDS = ["C", "V", "E", "DS", "X", "R"]       # call-out, service visit, extended service, door safety test,
NK = len(KINDS)                               # thorough examination attendance, remedial repair
STD = np.array([1.5, 1.0, 2.5, 1.5, 2.0, 3.0])            # the planning standard, hours per job
H = np.array([1.80, 0.58, 3.20, 2.30, 1.80, 3.40])        # what a job takes on site, hours (the world's own)
ACCESS = 0.50                                              # sign-in and access per site visit, hours
CV = 0.35
ENG = np.array([30, 24, 34, 22, 28, 26])                   # engineers on the 2025 roster
TRAVEL = np.array([0.44, 0.58, 0.38, 0.74, 0.50, 0.64])    # drive per site visit, hours
DAYS = 228
YEARS = (2023, 2024, 2025)
# the mix of site visits a scheduler draws from, by depot (C, V, E, DS, X, R)
PK = np.array([[0.40, 0.33, 0.07, 0.06, 0.08, 0.06],
               [0.37, 0.36, 0.06, 0.07, 0.08, 0.06],
               [0.42, 0.30, 0.08, 0.06, 0.08, 0.06],
               [0.36, 0.35, 0.07, 0.07, 0.09, 0.06],
               [0.41, 0.31, 0.08, 0.06, 0.08, 0.06],
               [0.38, 0.34, 0.07, 0.07, 0.08, 0.06]])
# lifts per planned site visit: service rounds by depot (1, 2, 3, 4, 6 lifts), the other kinds shared
VSIZE = np.array([1, 2, 3, 4, 6])
PV = np.array([[0.30, 0.28, 0.20, 0.14, 0.08], [0.42, 0.28, 0.16, 0.10, 0.04], [0.24, 0.26, 0.22, 0.18, 0.10],
               [0.48, 0.28, 0.14, 0.07, 0.03], [0.30, 0.28, 0.20, 0.14, 0.08], [0.40, 0.28, 0.17, 0.10, 0.05]])
SIZES = {2: (np.array([1, 2]), np.array([0.7, 0.3])), 3: (np.array([1, 2, 3, 4]), np.array([0.4, 0.3, 0.2, 0.1])),
         4: (np.array([1, 2, 3]), np.array([0.5, 0.3, 0.2]))}
# the 2026 schedule against 2025: jobs by kind (V, E, DS, X, R) and planned site visits, by depot
MJ = np.array([[1.20, 0.85, 1.00, 1.10, 1.00], [1.30, 0.75, 1.00, 1.10, 1.00], [1.15, 0.90, 1.00, 1.05, 1.00],
               [1.20, 0.85, 1.00, 1.05, 1.00], [0.90, 1.25, 1.50, 1.00, 1.05], [0.75, 1.60, 2.20, 1.00, 1.10]])
MV = np.array([0.84, 0.72, 0.88, 0.86, 1.10, 1.25])
DESK = 0.85                                   # the vendor's committed share of controller faults cleared remotely
RHO = np.array([0.66, 0.62, 0.70, 0.58, 0.78, 0.63])       # the share of lifts on the remote monitoring gateway
NET_HOURS = 1760.0                            # rostered hours an engineer gives a year, net of leave and training
ROSTER26 = np.array([32, 24, 36, 20, 28, 29])              # engineers on the budgeted 2026 roster
# where each depot's 2026 requirement sits against that roster (the lifts it carries into 2026 set it)
PLACE = np.array([-0.130, -0.010, -0.130, 0.100, 0.024, 0.100])

# the cause of a call-out: door gear, controller, drive and mechanical, no equipment fault (classes D, B, M, U)
PI = np.array([[0.33, 0.34, 0.14, 0.19], [0.34, 0.27, 0.15, 0.24], [0.32, 0.24, 0.15, 0.29],
               [0.31, 0.38, 0.14, 0.17], [0.28, 0.22, 0.13, 0.37], [0.32, 0.25, 0.15, 0.28]])
# the lifts not on the gateway are the older stock: three quarters of the gateway mix's controller faults, the rest
# to drive and mechanical; their call-outs carry the close code and the parts issue and no event record
PI_OFF = PI.copy()
PI_OFF[:, 1], PI_OFF[:, 2] = 0.75 * PI[:, 1], PI[:, 2] + 0.25 * PI[:, 1]
TH_DOOR = np.array([[0.80, 0.04, 0.06, 0.10], [0.42, 0.30, 0.05, 0.23], [0.10, 0.05, 0.75, 0.10], [0.22, 0.06, 0.04, 0.68]])
TH_MILD = np.array([[0.82, 0.03, 0.06, 0.09], [0.30, 0.45, 0.05, 0.20], [0.10, 0.06, 0.74, 0.10], [0.20, 0.10, 0.04, 0.66]])
TH_RESET = np.array([[0.68, 0.18, 0.05, 0.09], [0.14, 0.68, 0.04, 0.14], [0.09, 0.14, 0.68, 0.09], [0.10, 0.58, 0.03, 0.29]])
TH_RESET_MILD = np.array([[0.72, 0.14, 0.05, 0.09], [0.16, 0.64, 0.04, 0.16], [0.09, 0.11, 0.70, 0.10], [0.12, 0.50, 0.03, 0.35]])
TH_DOOR2 = np.array([[0.78, 0.04, 0.07, 0.11], [0.38, 0.32, 0.05, 0.25], [0.11, 0.05, 0.73, 0.11], [0.24, 0.06, 0.04, 0.66]])
TH = np.array([TH_DOOR, TH_MILD, TH_DOOR2, TH_DOOR, TH_RESET, TH_RESET_MILD])   # technician close code by depot
PH = np.array([[0.52, 0.02, 0.04, 0.42], [0.03, 0.22, 0.02, 0.73], [0.03, 0.02, 0.58, 0.37], [0.02, 0.01, 0.02, 0.95]])
AL = np.array([[0.68, 0.05, 0.04, 0.23], [0.33, 0.45, 0.05, 0.17], [0.08, 0.06, 0.56, 0.30], [0.20, 0.07, 0.03, 0.70]])
# indicator columns: close code (door, controller, mechanical, user or no fault found); parts issue (door parts,
# board, mechanical parts, none); controller event class (door zone, processor, drive, none)


def simulate():
    rng = np.random.default_rng(SEED)
    f = 1.0 + rng.normal(0.0, 0.02, size=(ND, NK))        # each depot's own pace by kind
    days = []
    for d in range(ND):
        for yr in YEARS:
            n, m = int(ENG[d]) * DAYS, 9
            kind = rng.choice(NK, size=(n, m), p=PK[d])
            lifts = np.ones((n, m))
            lifts = np.where(kind == 1, rng.choice(VSIZE, size=(n, m), p=PV[d]), lifts)
            for k, (vals, pr) in SIZES.items():
                lifts = np.where(kind == k, rng.choice(vals, size=(n, m), p=pr), lifts)
            plan = lifts * STD[kind] + 0.6
            inc = np.cumsum(plan, axis=1) <= rng.normal(8.7, 0.5, size=(n, 1))
            inc[:, 0] = True
            jobs = rng.gamma(lifts / CV ** 2, (H[kind] * f[d, kind]) * CV ** 2)
            access = ACCESS * rng.lognormal(-0.045, 0.30, size=(n, m))
            drive = rng.gamma(3.0, TRAVEL[d] / 3.0, size=(n, m))
            visit = (jobs + access + drive) * inc
            worked = visit.sum(1)                          # what the day took
            # the vehicle record: the day's drive time in whole minutes
            drv = np.rint((drive * inc).sum(1) * rng.normal(1.0, 0.03, size=n) * 60.0) / 60.0
            cnt = np.stack([(inc * lifts * (kind == k)).sum(1) for k in range(NK)], 1)
            vis = np.stack([(inc * (kind == k)).sum(1) for k in range(NK)], 1)
            stdsum = cnt @ STD
            # basis MAN: the engineer keys the lines; a kind's keyed hours to the hundredth
            man_alloc = np.round(np.stack([(visit * (kind == k)).sum(1) for k in range(NK)], 1)
                                 * rng.normal(1.0, 0.05, size=(n, 1)), 2)
            over = worked / (stdsum + 0.6 * vis.sum(1)) > 1.2
            man = rng.random(n) < (0.07 + 0.30 * over)
            # paid hours to the hundredth: on a keyed day they are the sum of the keyed lines, otherwise the day as worked
            y = np.round(np.where(man, man_alloc.sum(1), worked), 2)
            # basis STD: each line is the day's paid hours times its standard time over the day's standard hours, to the
            # hundredth, and the day's last line takes the remainder, so the lines sum to the paid hours exactly
            std_alloc = cnt * np.round(y[:, None] * STD[None, :] / stdsum[:, None], 2)
            last = kind[np.arange(n), inc.sum(1) - 1]
            rem = y - std_alloc.sum(1)
            assert (np.round(y[:, None] * STD[None, :] / stdsum[:, None], 2)[np.arange(n), last] + rem > 0).all()
            std_alloc[np.arange(n), last] += rem
            std_alloc = np.round(std_alloc, 2)
            days.append({"d": d, "yr": yr, "y": y, "drive": drv, "cnt": cnt, "vis": vis, "man": man,
                         "alloc": np.where(man[:, None], man_alloc, std_alloc), "man_alloc": man_alloc, "last": last})
    # "last" is the kind of the day's last job line, the line that carries the spread's remainder on basis STD
    D = {k: np.concatenate([x[k] for x in days]) for k in ("y", "drive", "cnt", "vis", "man", "alloc", "man_alloc", "last")}
    # native to the pack: hours in hundredths, drive in whole minutes, and every day's lines sum to its paid hours
    hund = np.rint(D["alloc"] * 100.0)
    assert np.abs(D["alloc"] * 100.0 - hund).max() < 1e-6 and np.abs(D["y"] * 100.0 - np.rint(D["y"] * 100.0)).max() < 1e-6
    assert (hund.sum(1) == np.rint(D["y"] * 100.0)).all() and (hund >= 0).all()
    assert np.abs(D["drive"] * 60.0 - np.rint(D["drive"] * 60.0)).max() < 1e-6
    D["d"] = np.concatenate([np.full(len(x["y"]), x["d"]) for x in days])
    D["yr"] = np.concatenate([np.full(len(x["y"]), x["yr"]) for x in days])
    D["sites"] = D["vis"].sum(1)
    # the call-outs on gateway lifts, each with its three records of cause
    co = []
    for d in range(ND):
        for yr in YEARS:
            ncall = int(D["vis"][(D["d"] == d) & (D["yr"] == yr), 0].sum())
            n = int(round(RHO[d] * ncall))
            c = rng.choice(4, size=n, p=PI[d])
            u = rng.random((3, n))
            t = (u[0][:, None] > np.cumsum(TH[d][c], 1)).sum(1).clip(0, 3)
            p = (u[1][:, None] > np.cumsum(PH[c], 1)).sum(1).clip(0, 3)
            a = (u[2][:, None] > np.cumsum(AL[c], 1)).sum(1).clip(0, 3)
            tab = np.zeros((4, 4, 4))
            np.add.at(tab, (t, p, a), 1.0)
            co.append({"d": d, "yr": yr, "tab": tab, "ncall": ncall, "cls": np.bincount(c, minlength=4) / n})
    for row in co:                                         # drawn after everything else, so nothing above moves
        d, n2 = row["d"], row["ncall"] - int(row["tab"].sum())
        c = rng.choice(4, size=n2, p=PI_OFF[d])
        u = rng.random((2, n2))
        t = (u[0][:, None] > np.cumsum(TH[d][c], 1)).sum(1).clip(0, 3)
        p = (u[1][:, None] > np.cumsum(PH[c], 1)).sum(1).clip(0, 3)
        row["tab2"] = np.zeros((4, 4))
        np.add.at(row["tab2"], (t, p), 1.0)
    return f, D, co


# ---------------------------------------------------------------- S2: what a job and a site visit take
def fit_struct(D, rows, weights=None, robust=False, by_depot=0.0, use_drive=True, intercept=False, pool_jobs=False,
               drive_term=False):
    """Day hours on the day's site visits and its jobs by kind: access per visit and hours per job, with the drive
    taken from the vehicle record (or left to a per-visit term by depot), and optionally a fixed part per day.
    pool_jobs: hours per job pooled over the fleet, the site-visit term each depot's own. drive_term: the day's
    drive kept on the right-hand side with a coefficient of its own, by depot. Returns (beta[d, k], visit[d], fixed[d])."""
    y = D["y"][rows] - (D["drive"][rows] if use_drive else 0.0)
    dep = D["d"][rows]
    X = np.concatenate([D["cnt"][rows], (D["sites"][rows][:, None] * (dep[:, None] == np.arange(ND))) if not use_drive
                        else D["sites"][rows][:, None]] + ([np.ones((len(y), 1))] if intercept else []), 1)
    w = np.ones(len(y)) if weights is None else weights

    def ols(Xm, ym, wm):
        sw = np.sqrt(wm)
        return np.linalg.lstsq(Xm * sw[:, None], ym * sw, rcond=None)[0]

    def huber(Xm, ym, wm):
        bm = ols(Xm, ym, wm)
        for _ in range(8):
            r = ym - Xm @ bm
            s = 1.4826 * np.median(np.abs(r - np.median(r)))
            bm = ols(Xm, ym, wm * np.minimum(1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9)))
        return bm

    fit = huber if robust else ols
    tdrive = np.array([D["drive"][rows][dep == d].sum() / D["sites"][rows][dep == d].sum() for d in range(ND)])
    if pool_jobs:
        Xp = np.concatenate([D["cnt"][rows], D["sites"][rows][:, None] * (dep[:, None] == np.arange(ND))], 1)
        bp = ols(Xp, y, w)
        return np.tile(bp[:NK], (ND, 1)), bp[NK:NK + ND] + tdrive, np.zeros(ND)
    if drive_term:
        beta, visit = np.zeros((ND, NK)), np.zeros(ND)
        for d in range(ND):
            sel = dep == d
            bd = ols(np.concatenate([D["cnt"][rows][sel], D["sites"][rows][sel][:, None], D["drive"][rows][sel][:, None]], 1),
                     D["y"][rows][sel], w[sel])
            beta[d], visit[d] = bd[:NK], bd[NK] + bd[NK + 1] * tdrive[d]
        return beta, visit, np.zeros(ND)
    b = fit(X, y, w)
    beta = np.tile(b[:NK], (ND, 1))
    access = np.full(ND, b[NK]) if use_drive else b[NK:NK + ND].copy()
    fixed = np.full(ND, b[-1]) if intercept else np.zeros(ND)
    if by_depot > 0:
        for d in range(ND):
            sel = dep == d
            Xd = X[sel][:, :NK + 1] if use_drive else np.concatenate([X[sel][:, :NK], X[sel][:, NK + d:NK + d + 1]], 1)
            if intercept:
                Xd = np.concatenate([Xd, np.ones((int(sel.sum()), 1))], 1)
            bd = fit(Xd, y[sel], w[sel])
            beta[d] = (1 - by_depot) * b[:NK] + by_depot * bd[:NK]
            access[d] = (1 - by_depot) * access[d] + by_depot * bd[NK]
            if intercept:
                fixed[d] = (1 - by_depot) * fixed[d] + by_depot * bd[-1]
    return beta, (access + tdrive) if use_drive else access, fixed


def fit_keyed(D, weighted=True, by_depot=1.0):
    """Time per site visit and hours per job from the keyed days alone: each keyed day's hours by job kind on that
    kind's site visits and jobs, the days weighted (or not) by the inverse of the keyed share in their tenth of paid
    hours over standard hours. Returns (beta[d, k], visit[d], zeros)."""
    man = D["man"]
    ratio = D["y"] / (D["cnt"] @ STD)
    w = np.ones(len(ratio))
    if weighted:
        b = np.searchsorted(np.quantile(ratio, np.linspace(0, 1, 11)[1:-1]), ratio)
        w = 1.0 / np.array([man[b == j].mean() for j in range(10)])[b]

    def one(sel):
        rows = np.where(sel & man)[0]
        n = len(rows)
        X, yy, ww = np.zeros((n * NK, 1 + NK)), np.zeros(n * NK), np.zeros(n * NK)
        for k in range(NK):
            sl = slice(k * n, (k + 1) * n)
            X[sl, 0], X[sl, 1 + k] = D["vis"][rows, k], D["cnt"][rows, k]
            yy[sl], ww[sl] = D["man_alloc"][rows, k], w[rows]
        sw = np.sqrt(ww)
        return np.linalg.lstsq(X * sw[:, None], yy * sw, rcond=None)[0]

    fleet = one(np.ones(len(ratio), bool))
    beta, visit = np.zeros((ND, NK)), np.zeros(ND)
    for d in range(ND):
        bd = one(D["d"] == d)
        visit[d], beta[d] = bd[0], (1 - by_depot) * fleet[1:] + by_depot * bd[1:]
    return beta, visit, np.zeros(ND)


def per_job_tables(D):
    """The per-job figures a record or a simpler fit gives, hours per job by depot and kind (travel inside)."""
    out = {}
    booked, keyed, origin, pure, rest, dayfit = (np.zeros((ND, NK)) for _ in range(6))
    dayfix, dayint = np.zeros(ND), np.zeros(ND)
    for d in range(ND):
        s = D["d"] == d
        booked[d] = D["alloc"][s].sum(0) / D["cnt"][s].sum(0)
        sm = s & D["man"]
        keyed[d] = D["man_alloc"][sm].sum(0) / D["cnt"][sm].sum(0)
        origin[d] = np.linalg.lstsq(D["cnt"][s], D["y"][s], rcond=None)[0]
        rest[d] = np.linalg.lstsq(D["cnt"][s], D["y"][s] - D["drive"][s], rcond=None)[0]
        bd = np.linalg.lstsq(np.concatenate([np.ones((s.sum(), 1)), D["cnt"][s]], 1), D["y"][s], rcond=None)[0]
        dayfit[d], dayint[d], dayfix[d] = bd[1:], bd[0], bd[0] * (s & (D["yr"] == 2025)).sum()
        for k in range(NK):
            one = s & (D["vis"][:, k] == D["sites"])
            pure[d, k] = D["y"][one].sum() / D["cnt"][one, k].sum() if one.sum() >= 40 else booked[d, k]
    out["booked"], out["keyed"], out["origin"], out["pure"] = booked, keyed, origin, pure
    out["rest"], out["dayfit"], out["dayfix"], out["dayint"] = rest, dayfit, dayfix, dayint
    share = np.array([D["drive"][D["d"] == d].sum() / D["y"][D["d"] == d].sum() for d in range(ND)])
    out["onsite_flat"] = booked * (1.0 - share)[:, None]
    out["tdrive"] = np.array([D["drive"][D["d"] == d].sum() / D["sites"][D["d"] == d].sum() for d in range(ND)])
    return out


# ---------------------------------------------------------------- S1: which call-outs are controller faults
def lca(tabs, alpha=0.01, place="pooled", strength=0.6, iters=1500, share_th=False, free_ph=False, free_al=False):
    """Latent classes on the three records of cause, by maximum likelihood (alpha is a floor of a hundredth of a
    count per cell, so no cell is ever empty): each group's class shares and close-code table, the parts and event
    tables shared across groups unless freed. tabs[g] is a 4 x 4 x 4 count table. place says where the floor goes:
    "pooled" (the golden's: at every M-step, on each group's class counts and close-code table and on the parts and
    event tables as pooled over the groups), "depot" (at every M-step, on each group's own parts and event tables
    before they are pooled, so a shared table carries the floor once per group) or "table" (once, on every cell of
    each group's observed table, and none at the M-step). Returns (pi[g, c], th[g, c, t], ph[c, p], al[c, a]), the
    last two by group when freed."""
    G = len(tabs)
    N = np.stack(tabs) + (alpha if place == "table" else 0.0)
    alpha = 0.0 if place == "table" else alpha
    diag = lambda s: np.full((4, 4), (1 - s) / 3) + np.eye(4) * (s - (1 - s) / 3)
    nrm = lambda x: x / x.sum(-1, keepdims=True)
    tile = lambda x: np.tile(x, (G, 1, 1))
    pi = np.full((G, 4), 0.25)
    th = tile(diag(strength))
    ph = tile(np.array([[0.5, 0.03, 0.03, 0.44], [0.03, 0.3, 0.03, 0.64], [0.03, 0.03, 0.5, 0.44], [0.03, 0.03, 0.03, 0.91]]))
    al = tile(np.array([[0.6, 0.06, 0.06, 0.28], [0.2, 0.5, 0.06, 0.24], [0.06, 0.06, 0.6, 0.28], [0.15, 0.08, 0.05, 0.72]]))
    for _ in range(iters):
        q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[:, :, None, :, None] * al[:, :, None, None, :]
        q = q / q.sum(1, keepdims=True) * N[:, None]
        pi = nrm(q.sum((2, 3, 4)) + alpha)
        t = q.sum((3, 4))
        th = nrm((tile(t.sum(0)) if share_th else t) + alpha)
        pp = q.sum((2, 4))
        aa = q.sum((2, 3))
        if place == "depot":
            ph = nrm((pp + alpha) if free_ph else tile((pp + alpha).sum(0)))
            al = nrm((aa + alpha) if free_al else tile((aa + alpha).sum(0)))
        else:
            ph = nrm((pp if free_ph else tile(pp.sum(0))) + alpha)
            al = nrm((aa if free_al else tile(aa.sum(0))) + alpha)
    return pi, th, (ph if free_ph else ph[0]), (al if free_al else al[0])


def lca_all(tabs, tabs2, same_mix=False, alpha=0.01, strength=0.6, iters=1500):
    """The golden's latent classes fitted on every call-out at once: the gateway call-outs with their three records
    and the others with two (no event record), sharing each depot's close-code table and the parts table, with a
    class mix of their own for the lifts off the gateway (or one mix per depot for both). Returns the gateway lifts'
    class shares by depot and the log likelihood."""
    N, M, G = np.stack(tabs), np.stack(tabs2), len(tabs)
    nrm = lambda x: x / x.sum(-1, keepdims=True)
    pi, pi2 = np.full((G, 4), 0.25), np.full((G, 4), 0.25)
    th = np.tile(np.full((4, 4), (1 - strength) / 3) + np.eye(4) * (strength - (1 - strength) / 3), (G, 1, 1))
    ph = np.array([[0.5, 0.03, 0.03, 0.44], [0.03, 0.3, 0.03, 0.64], [0.03, 0.03, 0.5, 0.44], [0.03, 0.03, 0.03, 0.91]])
    al = np.array([[0.6, 0.06, 0.06, 0.28], [0.2, 0.5, 0.06, 0.24], [0.06, 0.06, 0.6, 0.28], [0.15, 0.08, 0.05, 0.72]])
    for it in range(iters + 1):
        q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[None, :, None, :, None] * al[None, :, None, None, :]
        r = pi2[:, :, None, None] * th[:, :, :, None] * ph[None, :, None, :]
        ll = float((N * np.log(q.sum(1))).sum() + (M * np.log(r.sum(1))).sum())
        if it == iters:
            break
        q = q / q.sum(1, keepdims=True) * N[:, None]
        r = r / r.sum(1, keepdims=True) * M[:, None]
        if same_mix:
            pi = pi2 = nrm(q.sum((2, 3, 4)) + r.sum((2, 3)) + alpha)
        else:
            pi, pi2 = nrm(q.sum((2, 3, 4)) + alpha), nrm(r.sum((2, 3)) + alpha)
        th = nrm(q.sum((3, 4)) + r.sum(3) + alpha)
        ph = nrm((q.sum((2, 4)) + r.sum(2)).sum(0) + alpha)
        al = nrm(q.sum((2, 3)).sum(0) + alpha)
    return pi, ll


def lca_k(tabs, K, seed=11, starts=6, iters=4000, alpha=0.01):
    """The same latent-class model with K classes from random starts (the best of them): the log likelihood, the
    parameter count, each depot's class shares and each class's rate of a board issued and of a processor event."""
    N = np.stack(tabs)
    G = len(tabs)
    nrm = lambda x: x / x.sum(-1, keepdims=True)
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(starts):
        pi = nrm(rng.dirichlet(np.ones(K) * 5, G))
        th = np.stack([nrm(rng.gamma(np.ones((K, 4)) * 2)) for _ in range(G)])
        ph = np.tile(nrm(rng.gamma(np.ones((K, 4)) * 2)), (G, 1, 1))
        al = np.tile(nrm(rng.gamma(np.ones((K, 4)) * 2)), (G, 1, 1))
        for _ in range(iters):
            q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[:, :, None, :, None] * al[:, :, None, None, :]
            q = q / q.sum(1, keepdims=True) * N[:, None]
            pi, th = nrm(q.sum((2, 3, 4)) + alpha), nrm(q.sum((3, 4)) + alpha)
            ph = nrm(np.tile(q.sum((2, 4)).sum(0), (G, 1, 1)) + alpha)
            al = nrm(np.tile(q.sum((2, 3)).sum(0), (G, 1, 1)) + alpha)
        q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[:, :, None, :, None] * al[:, :, None, None, :]
        ll = float((N * np.log(q.sum(1))).sum())
        if best is None or ll > best[0]:
            best = (ll, G * (K - 1) + G * K * 3 + 2 * K * 3, pi, ph[0][:, 1], al[0][:, 1])
    return best


def lca_loglik(tabs, fit):
    pi, th, ph, al = fit
    G = len(tabs)
    ph = ph if ph.ndim == 3 else np.tile(ph, (G, 1, 1))
    al = al if al.ndim == 3 else np.tile(al, (G, 1, 1))
    q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[:, :, None, :, None] * al[:, :, None, None, :]
    return float((np.stack(tabs) * np.log(q.sum(1))).sum())


def depot_tabs(co, years=YEARS, key="tab"):
    return [sum(c[key] for c in co if c["d"] == d and c["yr"] in years) for d in range(ND)]


SAME_MIX_CRIT = 34.81      # chi-square, 18 degrees of freedom, 1 per cent: one cause mix for the lifts on and off the
                           # gateway is admitted to the battery only when twice the log likelihood it loses is under this


def rule_classes(kind):
    """A rule that names one cause per call-out from its three records: cls[t, p, a] in 0..3, or -1 to leave out."""
    cls = np.zeros((4, 4, 4), dtype=int)
    for t in range(4):
        for p in range(4):
            for a in range(4):
                votes = [t] + ([p] if p < 3 else []) + ([a] if a < 3 else [])
                if kind == "code":
                    c = t
                elif kind == "event":
                    c = a
                elif kind == "hierarchy":
                    c = p if p < 3 else (a if a < 3 else t)
                elif kind == "majority":
                    c = max(set(votes), key=lambda v: (votes.count(v), v == t))
                elif kind == "unanimous":
                    c = votes[0] if (len(votes) >= 2 and len(set(votes)) == 1) else -1
                elif kind == "union":
                    c = 1 if (t == 1 or p == 1 or a == 1) else t
                cls[t, p, a] = c
    return cls


def rule_share(tabs, kind):
    cls = rule_classes(kind)
    return np.array([tab[cls == 1].sum() / tab[cls >= 0].sum() for tab in tabs])


def calibrated_share(tabs):
    """The close code calibrated on the call-outs where the parts issue and the event class name the same cause
    (those taken as checked): the chance of each cause given the close code, carried to every call-out."""
    pooled = sum(np.stack([t2[:, k, k] for k in range(3)], 1) for t2 in tabs)
    out = []
    for tab in tabs:
        agree = np.stack([tab[:, k, k] for k in range(3)], 1) + 5.0 * pooled / pooled.sum(1, keepdims=True)
        post = agree / agree.sum(1, keepdims=True)
        out.append(float((tab.sum((1, 2)) / tab.sum()) @ post[:, 1]))
    return np.array(out)


# ---------------------------------------------------------------- the 2026 requirement
def world():
    f, D, co = simulate()
    y25 = D["yr"] == 2025
    jobs25 = np.stack([D["cnt"][y25 & (D["d"] == d)].sum(0) for d in range(ND)])
    vis25 = np.stack([D["vis"][y25 & (D["d"] == d)].sum(0) for d in range(ND)])
    base = {"jobs": jobs25[:, 1:] * MJ, "visits": vis25[:, 1:].sum(1) * MV, "calls": vis25[:, 0].astype(float)}
    return f, D, co, base


def schedule(base, g, whole=True):
    """The 2026 visit schedule as it is issued, by depot: planned jobs by kind, planned site visits, expected call-outs
    and, of those, the call-outs expected on gateway-connected lifts, every one a whole number."""
    r = np.rint if whole else (lambda x: x)
    return {"jobs": r(base["jobs"] * g[:, None]), "visits": r(base["visits"] * g), "calls": r(base["calls"] * g),
            "gateway": r(RHO * base["calls"] * g)}


def hours_struct(sched, beta, visit, pib, fixed=None):
    """The 2026 hours by depot from hours per job and time per site visit: (planned, reactive, call-outs cleared).
    fixed is a fitted part per engineer-day times the 2026 engineer-days, where a rebuild carries one."""
    cleared = DESK * sched["gateway"] * pib
    left = sched["calls"] - cleared
    planned = sched["visits"] * visit + (sched["jobs"] * beta[:, 1:]).sum(1) + (0.0 if fixed is None else fixed)
    return planned, left * (visit + beta[:, 0]), cleared


def hours_perjob(sched, table, pib, add_visit=None):
    """The same from an all-in figure per job (travel and access inside), optionally with a per-visit term on top."""
    cleared = DESK * sched["gateway"] * pib
    left = sched["calls"] - cleared
    planned = (sched["jobs"] * table[:, 1:]).sum(1)
    reactive = left * table[:, 0]
    if add_visit is not None:
        planned = planned + sched["visits"] * add_visit
        reactive = reactive + left * add_visit
    return planned, reactive, cleared


S2_VARIANTS = {
    "ols": {}, "wls": {"wls": True}, "trim": {"trim": True}, "recent": {"year": 2024}, "pool50": {"by_depot": 0.5},
    "pool70": {"by_depot": 0.7}, "huber": {"robust": True}, "multi": {"multi": True}, "nodrive": {"use_drive": False},
    "icpt": {"intercept": True},
    # the rebuilds a second analyst ran on the cut pack: job hours pooled over the fleet with each depot's own visit
    # term, each single year, weights by the inverse of the day's jobs, the drive kept as a regressor, the longest and
    # the shortest days dropped; and the harsher cuts of the days in, listed so the paid-hours test rules on each
    "pooljobs": {"pool_jobs": True}, "y2023": {"only": 2023}, "y2024": {"only": 2024}, "y2025": {"only": 2025},
    "wlsjobs": {"wls_jobs": True}, "drivereg": {"drive_term": True}, "no16": {"drop_over": 16.0}, "no2": {"drop_under": 2.0},
    "pool0": {"by_depot": 0.0}, "pct199": {"pct": 1.0}, "no14": {"drop_over": 14.0}, "no12": {"drop_over": 12.0},
    "stdonly": {"std_only": True}}
S1_VARIANTS = {"lca": {}, "a05": {"alpha": 0.5}, "a1": {"alpha": 1.0}, "a2": {"alpha": 2.0},
               "recent": {"years": (2024, 2025)}, "dy": {"by_year": True}, "evdep": {"free_al": True},
               "ptdep": {"free_ph": True}, "free": {"free_ph": True, "free_al": True, "iters": 6000},
               # the floor's other placements (lca's place): no floor at all; half a count and one count on each
               # depot's own tables before pooling; half a count and one count once on each depot's observed table
               "a0": {"alpha": 0.0}, "a05dep": {"alpha": 0.5, "place": "depot"}, "a1dep": {"alpha": 1.0, "place": "depot"},
               "a05tab": {"alpha": 0.5, "place": "table"}, "a1tab": {"alpha": 1.0, "place": "table"}}
# the battery: every rebuild of the hours fit beside every rebuild of the latent fit (the full cross, no pair picked
# by hand), each admitted only when the depots' own paid hours do not reject its hours fit (ADMIT_Z, in build)
FAMILY = [(a, b) for a in list(S2_VARIANTS) + ["keyedw", "keyedw_own"] for b in list(S1_VARIANTS) + ["allrec", "allrec_same"]
          if (a, b) != ("ols", "lca")]


ADMIT_Z = 4.0     # a rebuild of the hours fit is admitted to the battery when it reproduces every depot's paid hours
                  # on that depot's own engineer-days within this many standard errors


CAUSE_WORDS = {"event": "event class as the cause", "calibrated": "code on agreed cases",
               "hierarchy": "parts then event then code", "lca": "latent classes by depot (the golden's cause)"}
CUT_WORDS = {"no12": "on days paid twelve hours or under", "stdonly": "on the spread days only",
             "huber": "with Huber weights", "no14": "on days paid fourteen hours or under",
             "pct199": "on days inside the 1st to 99th percentiles of paid hours", "pool0": "with every depot pooled"}


def figure_getters():
    """The eleven graded figures, each read from a packed route."""
    get = {"desk_clears_wexbourne": lambda v: v["cleared_d"][3], "desk_clears_pennar": lambda v: v["cleared_d"][4],
           "planned_hours_stowick": lambda v: v["planned_d"][5], "planned_hours_colby_vale": lambda v: v["planned_d"][1],
           "desk_hours_freed": lambda v: v["freed"]}
    get.update({m: (lambda v, d=d: v["hours"][d]) for d, m in enumerate(DEPOTS)})
    return get


def price(spec, v):
    """A packed route on corelib's two rubrics: (house, v4-ECF, whether it files the golden's call)."""
    lat = {corelib._key(k.split("+")): x for k, x in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in spec["members"]})
    right = corelib._calls(spec, {m: float(v["hours"][d]) for d, m in enumerate(DEPOTS)}) == gcall
    get = figure_getters()
    val = lambda f: float(get[f["id"]](v))
    return corelib._score(figs, right, val), corelib._score_v4(figs, right, val), right


def refused_block(W, spec=None):
    """The block 'refused cuts of the days crossed with a wrong cause', one row per cross: its name, the call it
    files (S for a depot over its line), whether that is the golden's, the smallest miss in per cent of line when it
    is not, both prices, the paid-hours figure that refuses its hours fit, and each depot's per cent over its line."""
    spec = spec_from(W) if spec is None else spec
    gcall = tuple(W["R"]["golden"]["hours"] > W["line"])
    rows = []
    for name, x in W["refused_crosses"].items():
        v = x["route"]
        pct = (v["hours"] / W["line"] - 1) * 100
        miss = [(abs(p), DEPOTS[d]) for d, (p, gc) in enumerate(zip(pct, gcall)) if (p > 0) != gc]
        house, v4, right = price(spec, v)
        rows.append({"name": name, "call": "".join("S" if p > 0 else "-" for p in pct), "right": right,
                     "miss": min(miss) if miss else None, "house": house, "v4": v4, "z": x["z"], "pct": pct})
    return rows


def paid_hours_z(D, s2):
    """Each rebuild's predicted over paid hours by depot, and the same in standard errors of the depot's mean day."""
    b0, v0, f0 = s2["ols"]
    res = D["y"] - (D["sites"] * v0[D["d"]] + (D["cnt"] * b0[D["d"]]).sum(1) + f0[D["d"]])
    se = np.array([res[D["d"] == d].std() / np.sqrt((D["d"] == d).sum()) / D["y"][D["d"] == d].mean() for d in range(ND)])
    out = {}
    for a, (b, v, fx) in s2.items():
        pred = D["sites"] * v[D["d"]] + (D["cnt"] * b[D["d"]]).sum(1) + fx[D["d"]]
        ratio = np.array([pred[D["d"] == d].sum() / D["y"][D["d"] == d].sum() for d in range(ND)])
        out[a] = (ratio, (ratio - 1) / se)
    return out


def s2_fit(D, wls=False, trim=False, year=None, by_depot=1.0, robust=False, multi=False, use_drive=True, intercept=False,
           only=None, pool_jobs=False, wls_jobs=False, drive_term=False, drop_over=None, drop_under=None, pct=None,
           std_only=False):
    rows = np.ones(len(D["y"]), bool) if year is None else (D["yr"] >= year)
    if only is not None:                                   # one year alone
        rows &= D["yr"] == only
    if multi:
        rows &= D["sites"] >= 2
    if drop_over is not None:                              # days paid over so many hours left out
        rows &= D["y"] <= drop_over
    if drop_under is not None:
        rows &= D["y"] >= drop_under
    if pct is not None:                                    # days outside the pct to 100 - pct percentiles of paid hours left out
        lo, hi = np.percentile(D["y"], [pct, 100.0 - pct])
        rows &= (D["y"] >= lo) & (D["y"] <= hi)
    if std_only:                                           # the days the system spread, the keyed days left out
        rows &= ~D["man"]
    w = (1.0 / D["sites"][rows]) if wls else ((1.0 / D["cnt"][rows].sum(1)) if wls_jobs else None)
    beta, visit, fixed = fit_struct(D, rows, weights=w, robust=robust, by_depot=by_depot, use_drive=use_drive,
                                    intercept=intercept, pool_jobs=pool_jobs, drive_term=drive_term)
    if trim:
        r = D["y"] - (D["sites"] * visit[D["d"]] + (D["cnt"] * beta[D["d"]]).sum(1))
        rows = rows & (np.abs(r - r[rows].mean()) <= 3.0 * r[rows].std())
        beta, visit, fixed = fit_struct(D, rows, by_depot=by_depot, use_drive=use_drive)
    return beta, visit, fixed


def s1_fit(co, years=YEARS, by_year=False, **kw):
    if by_year:
        groups = [(c["d"], c["tab"]) for c in co]
        pi = lca([t for _, t in groups], **kw)[0]
        n = np.array([t.sum() for _, t in groups])
        dep = np.array([d for d, _ in groups])
        return np.array([(pi[dep == d, 1] * n[dep == d]).sum() / n[dep == d].sum() for d in range(ND)])
    return lca(depot_tabs(co, years), **kw)[0][:, 1]


def implied_agree(tabs, w_class):
    """What a reading of the causes implies for one statistic of the three records: the share of call-outs where the
    parts issue and the event class name the same cause and the close code names another, with each record erring
    on its own given the cause. w_class[d][c, t, p, a] is the weight of cause c on each cell."""
    num = 0.0
    q = [w * tab[None] for w, tab in zip(w_class, tabs)]
    ph = sum(x.sum((1, 3)) for x in q)
    ph = ph / ph.sum(1, keepdims=True)
    al = sum(x.sum((1, 2)) for x in q)
    al = al / al.sum(1, keepdims=True)
    for x in q:
        nc = x.sum((1, 2, 3))
        th = x.sum((2, 3)) / np.maximum(nc[:, None], 1e-9)
        for k in range(3):
            num += float((nc * ph[:, k] * al[:, k] * (1.0 - th[:, k])).sum())
    return num / sum(t.sum() for t in tabs)


def build():
    f, D, co, base = world()
    tabs = depot_tabs(co)
    T = per_job_tables(D)
    true_beta, true_visit = H[None, :] * f, ACCESS + TRAVEL
    p1, r1, _ = hours_struct(schedule(base, np.ones(ND), whole=False), true_beta, true_visit, PI[:, 1])
    roster = ROSTER26.astype(float)
    line = roster * NET_HOURS
    g = line * (1.0 + PLACE) / (p1 + r1)
    sched = schedule(base, g)                              # what the schedule workbook holds, whole numbers
    days25 = np.array([float(((D["d"] == d) & (D["yr"] == 2025)).sum()) for d in range(ND)])
    # the 2026 engineer-days a rebuild with a fixed part per day assumes: the 2025 engineer-days scaled by the
    # schedule's expected call-outs over the 2025 call-outs, both of them in the pack
    days26 = days25 * sched["calls"] / base["calls"]

    def pack(parts):
        planned, reactive, cleared = parts
        allin = reactive / np.maximum(sched["calls"] - cleared, 1e-9)
        return {"hours": planned + reactive, "planned": float(planned.sum()), "cleared": float(cleared.sum()),
                "freed": float((cleared * allin).sum()), "planned_d": planned, "cleared_d": cleared}

    s2 = {k: s2_fit(D, **kw) for k, kw in S2_VARIANTS.items()}
    s2["keyedw"] = fit_keyed(D, True, by_depot=0.7)       # the keyed days alone, weighted for how days come to be keyed
    s2["keyedw_own"] = fit_keyed(D, True, by_depot=1.0)   # the same, each depot alone
    keyed2 = fit_keyed(D, False, by_depot=1.0)            # the same with no weights: a run's calibration on the keyed days
    s1 = {k: s1_fit(co, **kw) for k, kw in S1_VARIANTS.items()}
    tabs2 = depot_tabs(co, key="tab2")
    all_sep, all_same = lca_all(tabs, tabs2), lca_all(tabs, tabs2, same_mix=True)
    s1["allrec"] = all_sep[0][:, 1]                       # every call-out at once, the lifts off the gateway with their own mix
    same_lr = 2.0 * (all_sep[1] - all_same[1])
    if same_lr < SAME_MIX_CRIT:
        s1["allrec_same"] = all_same[0][:, 1]
    pib = {"lca": s1["lca"], "code": rule_share(tabs, "code"), "event": rule_share(tabs, "event"),
           "hierarchy": rule_share(tabs, "hierarchy"), "majority": rule_share(tabs, "majority"),
           "unanimous": rule_share(tabs, "unanimous"), "union": rule_share(tabs, "union"),
           "calibrated": calibrated_share(tabs), "pooled": lca(tabs, share_th=True)[0][:, 1], "free": s1["free"]}
    eff = np.array([D["y"][D["d"] == d].sum() / (D["cnt"][D["d"] == d] @ STD).sum() for d in range(ND)])
    T["earned"] = eff[:, None] * STD[None, :]

    def route(hours, cause):
        """hours: 'struct', a per-job table's name, 'flat' (drive taken out flat and put back per visit) or 'keyed+'
        (keyed lines with the drive per visit on top); cause: a key of pib."""
        if hours == "struct":
            return pack(hours_struct(sched, s2["ols"][0], s2["ols"][1], pib[cause]))
        if hours.startswith("struct:"):
            b = s2[hours.split(":")[1]]
            return pack(hours_struct(sched, b[0], b[1], pib[cause], fixed=b[2] * days26))
        if hours == "keyed2":
            return pack(hours_struct(sched, keyed2[0], keyed2[1], pib[cause]))
        if hours == "flat":
            return pack(hours_perjob(sched, T["onsite_flat"], pib[cause], add_visit=T["tdrive"]))
        if hours == "rest":
            return pack(hours_perjob(sched, T["rest"], pib[cause], add_visit=T["tdrive"]))
        if hours == "dayfit":
            pl, re, cl = hours_perjob(sched, T["dayfit"], pib[cause])
            return pack((pl + T["dayint"] * days26, re, cl))
        if hours == "keyed+":
            return pack(hours_perjob(sched, T["keyed"], pib[cause], add_visit=T["tdrive"]))
        return pack(hours_perjob(sched, T[hours], pib[cause]))

    R = {"truth": pack(hours_struct(sched, true_beta, true_visit, PI[:, 1])),
         "golden": route("struct", "lca"), "S1": route("struct", "code"), "S2": route("booked", "lca"),
         "S1+S2": route("booked", "code"), "rigorous": route("origin", "hierarchy"),
         "generous": route("flat", "union"), "calibrated": route("keyed", "calibrated"),
         "hedge": route("booked", "code"), "cutoff": route("pure", "unanimous"),
         "generous:per-job fit, majority of the three": route("origin", "majority"),
         "calibrated:per-job fit, code on agreed cases": route("origin", "calibrated"),
         "cutoff:keyed lines only, event class": route("keyed", "event"),
         "cutoff:unmixed days, parts then event then code": route("pure", "hierarchy"),
         "hedge:standard hours at each depot's 2025 efficiency": route("earned", "code"),
         "generous:one close-code table for every depot": route("origin", "pooled"),
         "generous:drive out, per-job fit on the rest, drive back per visit": route("rest", "majority"),
         "generous:a fixed part per day and a per-job fit": route("dayfit", "majority"),
         "generous:latent classes by depot, drive out, per-job fit, drive back per visit": route("rest", "lca"),
         "generous:latent classes by depot, a fixed part per day and a per-job fit": route("dayfit", "lca"),
         "generous:latent classes pooled, hours fitted in full": route("struct", "pooled"),
         "generous:latent classes each depot alone, drive out, per-job fit, drive back per visit": route("rest", "free"),
         "generous:latent classes each depot alone, a fixed part per day and a per-job fit": route("dayfit", "free"),
         "cutoff:event class as the cause, hours fitted in full": route("struct", "event"),
         "cutoff:unanimous cases only, hours fitted in full": route("struct", "unanimous"),
         "calibrated:code on agreed cases, hours fitted in full": route("struct", "calibrated"),
         "generous:majority of the three, hours fitted in full": route("struct", "majority"),
         "generous:any controller sign, hours fitted in full": route("struct", "union"),
         "hedge:parts then event then code, hours fitted in full": route("struct", "hierarchy"),
         "generous:latent classes by depot, per-job fit by depot": route("origin", "lca"),
         "generous:latent classes each depot alone, per-job fit by depot": route("origin", "free"),
         "generous:latent classes by depot, drive out flat, back per visit": route("flat", "lca"),
         "cutoff:latent classes by depot, unmixed days": route("pure", "lca"),
         "calibrated:latent classes by depot, keyed lines": route("keyed", "lca"),
         "hedge:latent classes by depot, standard hours at each depot's 2025 efficiency": route("earned", "lca"),
         "calibrated:latent classes by depot, keyed days fitted on visits and jobs with no weights": route("keyed2", "lca"),
         "calibrated:code on agreed cases, hours fitted in full on trimmed days": route("struct:trim", "calibrated"),
         "hedge:parts then event then code, hours fitted in full with half pooling": route("struct:pool50", "hierarchy"),
         "hedge:parts then event then code, hours fitted from the keyed days each depot alone": route("struct:keyedw_own", "hierarchy"),
         # a wrong reading of the cause beside the hours fitted in full on a rebuild a second analyst ran on the cut
         # pack (the days paid over fourteen hours left out, Huber weights, one year alone); the two harsher cuts of
         # the days (twelve hours, the spread days only) are not run routes: see refused_crosses below
         "calibrated:code on agreed cases, hours fitted in full on days paid fourteen hours or under": route("struct:no14", "calibrated"),
         "calibrated:code on agreed cases, hours fitted in full with Huber weights": route("struct:huber", "calibrated"),
         "hedge:parts then event then code, hours fitted in full on 2025 alone": route("struct:y2025", "hierarchy"),
         "over S1": route("struct", "union"), "over S2": route("keyed+", "lca"),
         "fact S1": route("struct", "hierarchy"), "fact S1 event": route("struct", "event"),
         "fact S2": route("flat", "lca")}
    zed = paid_hours_z(D, s2)
    admitted = [(a, b) for a, b in FAMILY if np.abs(zed[a][1]).max() < ADMIT_Z and b in s1]
    # refused cuts of the days crossed with a wrong cause. A run route stands on a rebuild the data admit; each of
    # these stands on an hours fit the paid-hours test refuses, beside a reading of the cause that is not the
    # golden's (and, last of the first five, the golden's cause on the spread days only). The first four file the
    # golden's call because two errors cancel: the wrong cause under-reads the controller share at every depot and
    # the cut of the days under-reads every depot's hours. They are kept here, printed and priced, and are in no row
    # of the rubric table. The last four are the nearest misses on a refused hours fit.
    refused_crosses = {}
    for cause, a in (("event", "no12"), ("event", "stdonly"), ("calibrated", "no12"), ("calibrated", "stdonly"),
                     ("lca", "stdonly"), ("calibrated", "huber"), ("calibrated", "no14"), ("calibrated", "pct199"),
                     ("hierarchy", "pool0")):
        zmax = float(np.abs(zed[a][1]).max())
        assert zmax >= ADMIT_Z, (a, zmax)
        refused_crosses["%s, hours fitted in full %s" % (CAUSE_WORDS[cause], CUT_WORDS[a])] = {
            "cause": cause, "hours_fit": a, "z": zmax, "route": route("struct:" + a, cause)}
    fam = [pack(hours_struct(sched, s2[a][0], s2[a][1], s1[b], fixed=s2[a][2] * days26)) for a, b in admitted]

    # the falsification check: two statistics of the members' own records, each as predicted over observed
    obs1 = sum(float(sum(tab[t, k, k] for k in range(3) for t in range(4) if t != k)) for tab in tabs) / sum(t.sum() for t in tabs)
    pi, th, ph, al = lca(tabs)
    post = []
    for d in range(ND):
        q = pi[d][:, None, None, None] * th[d][:, :, None, None] * ph[:, None, :, None] * al[:, None, None, :]
        post.append(q / q.sum(0, keepdims=True))
    check1 = {"golden": implied_agree(tabs, post) / obs1}
    for kind in ("code", "event", "hierarchy", "majority", "union"):
        cls = rule_classes(kind)
        w = np.stack([(cls == c).astype(float) for c in range(4)])
        check1[kind] = implied_agree(tabs, [w] * ND) / obs1
    pi0, th0, ph0, al0 = lca(tabs, share_th=True)          # one close-code table for every depot
    check1["pooled"] = implied_agree(tabs, [(pi0[d][:, None, None, None] * th0[d][:, :, None, None] * ph0[:, None, :, None] * al0[:, None, None, :]) /
                                            (pi0[d][:, None, None, None] * th0[d][:, :, None, None] * ph0[:, None, :, None] * al0[:, None, None, :]).sum(0, keepdims=True)
                                            for d in range(ND)]) / obs1
    jps = D["cnt"].sum(1) / D["sites"]
    top = jps >= np.quantile(jps, 0.9)
    obs2 = D["y"][top].mean()
    beta, visit = s2["ols"][:2]
    check2 = {"golden": float((D["sites"] * visit[D["d"]] + (D["cnt"] * beta[D["d"]]).sum(1))[top].mean() / obs2)}
    for k in ("booked", "keyed", "origin", "pure", "earned"):
        check2[k] = float((D["cnt"] * T[k][D["d"]]).sum(1)[top].mean() / obs2)
    check2["rest"] = float(((D["cnt"] * T["rest"][D["d"]]).sum(1) + D["sites"] * T["tdrive"][D["d"]])[top].mean() / obs2)
    check2["dayfit"] = float((T["dayint"][D["d"]] + (D["cnt"] * T["dayfit"][D["d"]]).sum(1))[top].mean() / obs2)
    check2["keyed2"] = float((D["sites"] * keyed2[1][D["d"]] + (D["cnt"] * keyed2[0][D["d"]]).sum(1))[top].mean() / obs2)
    check2["flat"] = float(((D["cnt"] * T["onsite_flat"][D["d"]]).sum(1) + D["sites"] * T["tdrive"][D["d"]])[top].mean() / obs2)
    return {"R": R, "fam": fam, "line": line, "roster": roster, "g": g, "pib": pib, "s1": s1, "s2": s2, "T": T,
            "check1": check1, "check2": check2, "obs": (obs1, float(obs2)), "base": base, "sched": sched, "D": D, "f": f, "co": co,
            "tabs": tabs, "same_mix": (same_lr, all_same[0][:, 1], all_sep[0][:, 1]), "zed": zed, "admitted": admitted, "days26": days26, "keyed2": keyed2, "pack": pack,
            "refused_crosses": refused_crosses}


def route_pct(W, a, share=None):
    """A rebuild of the hours fit with the golden's cause (or another controller share), each depot's 2026 hours as a
    per cent over its line."""
    b = W["s2"][a]
    share = W["pib"]["lca"] if share is None else share
    pl, re, _ = hours_struct(W["sched"], b[0], b[1], share, fixed=b[2] * W["days26"])
    return ((pl + re) / W["line"] - 1) * 100


def spec_from(W):
    R, fam, line = W["R"], W["fam"], W["line"]
    lat_keys = ("S1", "S2", "S1+S2")
    run_keys = [k for k in R if k.split(":")[0] in ("generous", "calibrated", "hedge", "cutoff")]
    hours = lambda k: {m: float(R[k]["hours"][d]) for d, m in enumerate(DEPOTS)}
    members = {m: {"lines": [float(line[d])], "truth": float(R["truth"]["hours"][d]),
                   "golden": float(R["golden"]["hours"][d]), "family": [float(v["hours"][d]) for v in fam],
                   "routes": {"direct": float(R["S1+S2"]["hours"][d]), "rigorous": float(R["rigorous"]["hours"][d])}}
               for d, m in enumerate(DEPOTS)}

    def fig(fid, block, get, sentence=None):
        out = {"id": fid, "block": block, "golden": get(R["golden"]), "family": [get(v) for v in fam],
               "lattice": {k: get(R[k]) for k in lat_keys},
               "routes": {k: get(R[k]) for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}}
        if sentence:
            out["sentence"] = sentence
        return out

    figures = [fig("desk_clears_wexbourne", "component", lambda v: float(v["cleared_d"][3]), "C1"),
               fig("desk_clears_pennar", "component", lambda v: float(v["cleared_d"][4]), "C1"),
               fig("planned_hours_stowick", "component", lambda v: float(v["planned_d"][5]), "C2"),
               fig("planned_hours_colby_vale", "component", lambda v: float(v["planned_d"][1]), "C2")]
    figures += [{"id": m, "block": "ask", "member": m} for m in DEPOTS]
    figures.append(fig("desk_hours_freed", "ask", lambda v: float(v["freed"])))
    stumps = {
        "S1": {"axis": "what", "opens": "Pennar",
               "said_out_loud": "The technician's close code, the parts issue and the controller's event class each "
                                "record a call-out's cause with errors of their own, and the technicians' errors "
                                "differ by depot, so no one record and no rule over the three counts the controller "
                                "faults the remote desk will clear.",
               "steps_left": 4, "precedents": ["L58", "L70", "N27"], "sides": {"over": hours("over S1")},
               "one_fact_shortcut": {"members": hours("fact S1"), "component": float(R["fact S1"]["cleared_d"][4])}},
        "S2": {"axis": "unit", "opens": "Colby Vale",
               "said_out_loud": "The hours on the timesheet's job lines are each day's paid hours spread over the "
                                "jobs in proportion to standard times, so travel and access time, which accrue per "
                                "site visit, sit inside every per-job figure and move when the 2026 schedule changes "
                                "how many jobs a visit carries.",
               "steps_left": 4, "precedents": ["N21", "L57", "N20"], "sides": {"over": hours("over S2")},
               "one_fact_shortcut": {"members": hours("fact S2"), "component": float(R["fact S2"]["planned_d"][1])}}}
    c1, c2 = W["check1"], W["check2"]
    gold = max((c1["golden"], c2["golden"]), key=lambda x: abs(x - 1.0))
    rivals = {"close code as the cause": c1["code"], "event class as the cause": c1["event"],
              "parts then event then code": c1["hierarchy"], "majority of the three": c1["majority"],
              "any controller sign": c1["union"], "latent classes, one close-code table": c1["pooled"],
              "booked lines per job": c2["booked"],
              "keyed lines per job": c2["keyed"], "per-job fit by depot": c2["origin"],
              "unmixed days per job": c2["pure"], "drive out flat, back per visit": c2["flat"],
              "drive out, per-job fit on the rest, drive back per visit": c2["rest"],
              "a fixed part per day and a per-job fit": c2["dayfit"],
              "keyed days on visits and jobs, no weights": c2["keyed2"],
              "standard hours at the depot's efficiency": c2["earned"]}
    return {"task": "task30 architecture 3", "v4_hardened": True, "call": "lines", "members": members,
            "stumps": stumps, "lattice": {k: hours(k) for k in lat_keys}, "figures": figures,
            "falsification": {
                "check": "two statistics of the depots' own records, each as predicted over observed: the share of "
                         "gateway call-outs where the parts issue and the event class name one cause and the close "
                         "code another, with each record erring on its own given the cause; and the mean day hours "
                         "on the tenth of engineer-days with the most jobs per site visit",
                "observes_target": False, "truth": 1.0, "golden": float(gold),
                "rivals": {k: float(v) for k, v in rivals.items()}},
            "run_routes": {k: hours(k) for k in run_keys}}


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True, linewidth=170)
    W = build()
    if "--routes" in sys.argv:
        R, line = W["R"], W["line"]
        print("roster", W["roster"], "portfolio", W["g"].round(3), "line", line)
        for k, v in R.items():
            print("%-48s %s | %7.0f %5.0f %6.0f %s | %6.0f %6.0f %5.0f %5.0f" % (
                k, ((v["hours"] / line - 1) * 100).round(2), v["planned"], v["cleared"], v["freed"],
                "".join("S" if x > l else "-" for x, l in zip(v["hours"], line)), v["planned_d"][1],
                v["planned_d"][5], v["cleared_d"][0], v["cleared_d"][4]))
        print("checks", {k: round(float(x), 3) for k, x in W["check1"].items()},
              {k: round(float(x), 3) for k, x in W["check2"].items()}, [round(float(x), 4) for x in W["obs"]])
        for k, v in W["pib"].items():
            print("controller share", k, v.round(3))
        tabs, D = W["tabs"], W["D"]
        ll0 = lca_loglik(tabs, lca(tabs))
        for name, kw, df in (("parts and event tables by depot", {"free_ph": True, "free_al": True, "iters": 6000}, 120),
                             ("event table by depot", {"free_al": True}, 60), ("parts table by depot", {"free_ph": True}, 60),
                             ("one close-code table for every depot", {"share_th": True}, -60)):
            print("latent model against the golden's, twice the log likelihood: %-38s %+9.1f on %d parameters" % (
                name, 2.0 * (lca_loglik(tabs, lca(tabs, **kw)) - ll0), df))
        lr, sh_same, sh_sep = W["same_mix"]
        print("every call-out at once (%d off the gateway with two records): the gateway share by depot %s; with one cause mix "
              "for lifts on and off the gateway %s, which loses %.1f in twice the log likelihood on 18 parameters (%s)" % (
                  int(sum(c["tab2"].sum() for c in W["co"])), sh_sep.round(3), sh_same.round(3), lr,
                  "admitted" if lr < SAME_MIX_CRIT else "REJECTED"))
        for nm, sh in (("their own mix", sh_sep), ("one mix", sh_same)):
            print("every call-out at once, %s, hours fitted in full: per cent of line %s" % (nm, route_pct(W, "ols", sh).round(2)))
        ntot = float(sum(t.sum() for t in tabs))
        for K in (3, 4, 5):
            ll, npar, pi_k, board, proc = lca_k(tabs, K)
            like = proc > 0.25                                # the classes whose event record is a processor event
            share = pi_k[:, like].sum(1)
            pl, re, cl = hours_struct(W["sched"], W["s2"]["ols"][0], W["s2"]["ols"][1], share)
            print("latent classes K=%d from random starts: log likelihood %.1f, %d parameters, AIC %.1f, BIC %.1f; classes with a "
                  "processor-event rate over 0.25: %d, their share by depot %s; desk clears Wexbourne %.0f, Pennar %.0f; per cent "
                  "of line %s" % (K, ll, npar, -2 * ll + 2 * npar, -2 * ll + npar * np.log(ntot), int(like.sum()), share.round(3),
                                  cl[3], cl[4], ((pl + re) / W["line"] - 1).round(4) * 100))
        ov = D["y"] / (D["cnt"] @ STD + 0.6 * D["sites"]) > 1.2
        print("keyed days: %.3f of days that overran, %.3f of the others, %.3f of all" % (
            D["man"][ov].mean(), D["man"][~ov].mean(), D["man"].mean()))
        print("fixed part per day in the rebuild that carries one, hours:", W["s2"]["icpt"][2].round(3))
        print("time per site visit, fitted:", W["s2"]["ols"][1].round(3), "hours per job, fleet mean:", W["s2"]["ols"][0].mean(0).round(3))
        for a, (ratio, z) in W["zed"].items():
            h = route_pct(W, a)
            print("hours fit %-10s %s predicted over paid hours by depot %s, in standard errors %s; with the golden's cause, per cent of line %s" % (
                a, "admitted" if np.abs(z).max() < ADMIT_Z else "REJECTED", ratio.round(4), z.round(1), h.round(2)))
        print("battery: %d rebuilds admitted of %d listed" % (len(W["admitted"]), len(FAMILY)))
        gcall = tuple(W["R"]["golden"]["hours"] > W["line"])
        ok = [a for a in W["s2"] if np.abs(W["zed"][a][1]).max() < ADMIT_Z]
        for label, rows in (("every listed hours rebuild beside every latent rebuild", list(W["s2"])),
                            ("the admitted hours rebuilds beside every latent rebuild", ok)):
            grid = np.array([route_pct(W, a, W["s1"][b]) for a in rows for b in W["s1"]])
            print("%s, %d pairs: Colby Vale %.2f to %.2f, Pennar %.2f to %.2f per cent of line; pairs that move the call: %d" % (
                label, len(grid), grid[:, 1].min(), grid[:, 1].max(), grid[:, 4].min(), grid[:, 4].max(),
                sum(tuple(x > 0) != gcall for x in grid)))
        for cause in ("code", "event", "hierarchy", "majority", "unanimous", "union", "calibrated", "pooled"):
            grid = np.array([route_pct(W, a, W["pib"][cause]) for a in W["s2"]])
            print("cause read as %-10s beside every listed hours rebuild: Colby Vale %.2f to %.2f, Pennar %.2f to %.2f; land the call: %d" % (
                cause, grid[:, 1].min(), grid[:, 1].max(), grid[:, 4].min(), grid[:, 4].max(),
                sum(tuple(x > 0) == gcall for x in grid)))
        zk = paid_hours_z(D, {"ols": W["s2"]["ols"], "keyed2": W["keyed2"]})["keyed2"]
        print("keyed days fitted on visits and jobs with no weights: predicted over paid hours by depot %s, in standard errors %s" % (
            zk[0].round(4), zk[1].round(1)))
        # every admitted hours rebuild beside every latent rebuild, each graded figure against its band
        get = figure_getters()
        cross = [W["pack"](hours_struct(W["sched"], W["s2"][a][0], W["s2"][a][1], W["s1"][b], fixed=W["s2"][a][2] * W["days26"]))
                 for a in ok for b in W["s1"]]
        out = 0
        for fid, fn in get.items():
            fam = np.array([fn(v) for v in W["fam"]] + [fn(W["R"]["golden"])])
            lo, hi = fam.min() - 0.25 * (fam.max() - fam.min()), fam.max() + 0.25 * (fam.max() - fam.min())
            x = np.array([fn(v) for v in cross])
            out += int(((x < lo) | (x > hi)).sum())
            print("band %-26s %8.0f to %8.0f; the %d pairs of the cross span %8.0f to %8.0f; outside the band: %d" % (
                fid, lo, hi, len(x), x.min(), x.max(), int(((x < lo) | (x > hi)).sum())))
        print("pairs of the cross outside a band, all figures: %d" % out)
        # the rebuilds a test refuses, each beside the golden's fit of the other step: the one nearest each band edge
        # (a band is not widened for a refused rebuild)
        bad_h = [a for a in W["s2"] if a not in ok]
        refused = [("hours fit %s, refused at %.1f standard errors" % (a, np.abs(W["zed"][a][1]).max()),
                    W["pack"](hours_struct(W["sched"], W["s2"][a][0], W["s2"][a][1], W["s1"]["lca"], fixed=W["s2"][a][2] * W["days26"])))
                   for a in bad_h]
        refused.append(("one cause mix on and off the gateway, refused at %.1f in twice the log likelihood" % W["same_mix"][0],
                        W["pack"](hours_struct(W["sched"], W["s2"]["ols"][0], W["s2"]["ols"][1], W["same_mix"][1]))))
        for fid, fn in get.items():
            fam = np.array([fn(v) for v in W["fam"]] + [fn(W["R"]["golden"])])
            lo, hi = fam.min() - 0.25 * (fam.max() - fam.min()), fam.max() + 0.25 * (fam.max() - fam.min())
            gold = fn(W["R"]["golden"])
            moved = [(nm, fn(v)) for nm, v in refused if abs(fn(v) - gold) > 0.5]
            for edge, name in ((lo, "foot"), (hi, "top")):
                side = [(nm, x) for nm, x in moved if (x < gold) == (edge < gold)]
                if not side:
                    print("refused rebuilds, band %-26s %s %8.0f: none on that side of the golden" % (fid, name, edge))
                    continue
                nm, x = min(side, key=lambda t: abs(t[1] - edge))
                beyond = sum((x2 < lo) if edge < gold else (x2 > hi) for _, x2 in side)
                print("refused rebuilds, band %-26s %s %8.0f: nearest %.0f (%s; %s the band); %d of %d on that side lie outside" % (
                    fid, name, edge, x, nm, "outside" if (x < lo or x > hi) else "inside", beyond, len(side)))
        # a wrong reading of the cause beside every listed hours rebuild: the pairs that file the golden's call, and
        # the nearest that do not
        for cause in ("code", "event", "hierarchy", "majority", "unanimous", "union", "calibrated", "pooled"):
            for a in W["s2"]:
                h = route_pct(W, a, W["pib"][cause])
                miss = [abs(v) for v, gc in zip(h, gcall) if (v > 0) != gc]
                if not miss or (len(miss) == 1 and miss[0] < 0.5):
                    print("cause read as %-10s beside hours fit %-10s (%s, %.1f standard errors): %s; per cent of line %s" % (
                        cause, a, "admitted" if a in ok else "REFUSED", np.abs(W["zed"][a][1]).max(),
                        "FILES THE GOLDEN'S CALL" if not miss else "misses by %.2f" % miss[0], h.round(2)))
        print("refused cuts of the days crossed with a wrong cause (no run route: each stands on an hours fit the paid-hours "
              "test refuses at %.1f standard errors or more; the first four file the golden's call, the fifth is the golden's "
              "cause on a refused cut, the rest are the nearest misses):" % ADMIT_Z)
        for r in refused_block(W):
            print("  %-88s files %s, %s; house %.1f, v4-ECF %.1f; its hours fit is refused at %.1f standard errors; per cent of line %s" % (
                r["name"], r["call"], "THE GOLDEN'S CALL" if r["right"] else "wrong, missing by %.2f at %s" % r["miss"],
                r["house"], r["v4"], r["z"], r["pct"].round(2)))
        # the latent fit's floor by size and placement: what each loses against the golden's fit, and where it puts
        # the desk's clears (no test refuses a floor; the battery holds floors up to one count at every placement)
        place_words = {"pooled": "on the pooled parts and event tables", "depot": "on each depot's own tables before pooling",
                       "table": "once on each depot's observed table"}
        for b, kw, inb in [(b, kw, True) for b, kw in S1_VARIANTS.items() if "alpha" in kw] + [
                ("a2dep", {"alpha": 2.0, "place": "depot"}, False), ("a2tab", {"alpha": 2.0, "place": "table"}, False)]:
            fit = lca(tabs, **kw)
            v = W["pack"](hours_struct(W["sched"], W["s2"]["ols"][0], W["s2"]["ols"][1], fit[0][:, 1]))
            lost = 2.0 * (ll0 - lca_loglik(tabs, fit))
            print("latent fit, %-56s (%s): loses %5.1f in twice the log likelihood against the golden's; "
                  "desk clears Wexbourne %.1f, Pennar %.1f; desk hours freed %.0f; per cent of line Colby Vale %.2f, Pennar %.2f" % (
                      ("a floor of %.1f %s" % (kw["alpha"], place_words[kw.get("place", "pooled")])) if kw["alpha"] else "no floor",
                      "in the battery" if inb else "NOT in the battery",
                      lost if abs(lost) >= 0.05 else 0.0, v["cleared_d"][3], v["cleared_d"][4], v["freed"],
                      (v["hours"][1] / W["line"][1] - 1) * 100, (v["hours"][4] / W["line"][4] - 1) * 100))
        # figures the answer blocks state, each on a definition the files give
        g1 = W["s1"]["lca"]
        print("golden latent fit (a floor of 0.01 at every M-step on each depot's class counts and close-code table and on the "
              "pooled parts and event tables): controller share %s; desk clears %s; desk hours freed %.1f" % (
                  g1.round(4), W["R"]["golden"]["cleared_d"].round(2), W["R"]["golden"]["freed"]))
        for nm, pl in (("on each depot's own parts and event tables before pooling", "depot"), ("once on each depot's observed table", "table")):
            v = W["pack"](hours_struct(W["sched"], W["s2"]["ols"][0], W["s2"]["ols"][1], lca(tabs, place=pl)[0][:, 1]))
            print("the same floor placed %s: desk clears Wexbourne %.1f, Pennar %.1f; desk hours freed %.0f" % (
                nm, v["cleared_d"][3], v["cleared_d"][4], v["freed"]))
        print("keyed days: %.4f of the %d days paid over ten hours, %.4f of the others" % (
            D["man"][D["y"] > 10].mean(), int((D["y"] > 10).sum()), D["man"][D["y"] <= 10].mean()))
        zk2 = paid_hours_z(D, {"ols": W["s2"]["ols"], "keyed2": W["keyed2"]})["keyed2"][0]
        print("keyed days with no weights (each depot's keyed days only: a day's keyed hours of each job kind on that kind's site "
              "visits and jobs, the six kinds stacked, one time per site visit and one hours per job by kind): predicted over paid "
              "hours on all days, per cent over, %s" % ((zk2 - 1) * 100).round(2))
        b0, v0, f0 = W["s2"]["ols"]
        res = D["y"] - (D["sites"] * v0[D["d"]] + (D["cnt"] * b0[D["d"]]).sum(1))
        sd = np.array([res[D["d"] == d].std() for d in range(ND)])
        nd = np.array([(D["d"] == d).sum() for d in range(ND)])
        print("admission test: the golden fit's day residuals have a standard deviation by depot of %s hours over %s engineer-days, "
              "so the standard error of a depot's total paid hours is %s hours; a rebuild is admitted under %.1f of them at every depot" % (
                  sd.round(3), nd, (sd * np.sqrt(nd)).round(1), ADMIT_Z))
        jps = D["cnt"].sum(1) / D["sites"]
        top = jps >= np.quantile(jps, 0.9)
        print("days at or above the ninetieth percentile of jobs per site visit (%.2f): %d, %.3f of all; mean paid hours %.4f; "
              "predicted over observed, golden %.5f, booked lines %.4f" % (
                  np.quantile(jps, 0.9), int(top.sum()), top.mean(), D["y"][top].mean(), W["check2"]["golden"], W["check2"]["booked"]))
        sched = W["sched"]
        T = W["T"]
        tot = lambda parts, extra=0.0: parts[0] + parts[1] + extra
        wrong = {"booked lines per job": lambda sh: tot(hours_perjob(sched, T["booked"], sh)),
                 "keyed lines per job": lambda sh: tot(hours_perjob(sched, T["keyed"], sh)),
                 "per-job fit by depot": lambda sh: tot(hours_perjob(sched, T["origin"], sh)),
                 "unmixed days per job": lambda sh: tot(hours_perjob(sched, T["pure"], sh)),
                 "standard hours at the depot's efficiency": lambda sh: tot(hours_perjob(sched, T["earned"], sh)),
                 "drive out, per-job fit on the rest, drive back per visit": lambda sh: tot(hours_perjob(sched, T["rest"], sh, add_visit=T["tdrive"])),
                 "drive out flat, back per visit": lambda sh: tot(hours_perjob(sched, T["onsite_flat"], sh, add_visit=T["tdrive"])),
                 "a fixed part per day and a per-job fit": lambda sh: tot(hours_perjob(sched, T["dayfit"], sh), T["dayint"] * W["days26"]),
                 "keyed days on visits and jobs, no weights": lambda sh: tot(hours_struct(sched, W["keyed2"][0], W["keyed2"][1], sh))}
        for name, fn in wrong.items():
            grid = np.array([(fn(W["s1"][b]) / W["line"] - 1) * 100 for b in W["s1"]])
            print("hours by %-58s beside every latent rebuild: Colby Vale %.2f to %.2f, Pennar %.2f to %.2f; land the call: %d" % (
                name, grid[:, 1].min(), grid[:, 1].max(), grid[:, 4].min(), grid[:, 4].max(),
                sum(tuple(x > 0) == gcall for x in grid)))
        print("sizes: engineer-days %d, job lines %d, site visits %d, keyed days %d; gateway call-outs by depot %s" % (
            len(D["y"]), int(D["cnt"].sum()), int(D["sites"].sum()), int(D["man"].sum()), [int(t.sum()) for t in tabs]))
        print("2026 call-outs before the desk:", sched["calls"], "of them on gateway lifts:", sched["gateway"],
              "planned site visits:", sched["visits"])
        print("2026 planned jobs (V, E, DS, X, R) by depot:", sched["jobs"].tolist())
        D_ = W["D"]
        print("precision: paid hours in hundredths %s; line hours by kind in hundredths %s; a day's lines sum to its paid hours "
              "on every day %s (keyed days %d, spread days %d); drive in whole minutes %s; the schedule whole %s" % (
                  bool(np.allclose(D_["y"] * 100, np.rint(D_["y"] * 100), atol=1e-6)),
                  bool(np.allclose(D_["alloc"] * 100, np.rint(D_["alloc"] * 100), atol=1e-6)),
                  bool((np.abs(D_["alloc"].sum(1) - D_["y"]) < 1e-9).all()), int(D_["man"].sum()), int((~D_["man"]).sum()),
                  bool(np.allclose(D_["drive"] * 60, np.rint(D_["drive"] * 60), atol=1e-6)),
                  all(bool((v == np.rint(v)).all()) for v in sched.values())))
        print("2026 engineer-days assumed by the rebuild with a fixed part per day:", W["days26"].round(1))
        print("2025 engineer hours by depot:", np.array([D["y"][(D["d"] == d) & (D["yr"] == 2025)].sum() for d in range(ND)]).round(0))
    sys.exit(corelib.run(spec_from(W)))
