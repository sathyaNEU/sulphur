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
PLACE = np.array([-0.130, -0.030, -0.130, 0.100, 0.024, 0.100])

# the cause of a call-out: door gear, controller, drive and mechanical, no equipment fault (classes D, B, M, U)
PI = np.array([[0.33, 0.34, 0.14, 0.19], [0.34, 0.27, 0.15, 0.24], [0.32, 0.24, 0.15, 0.29],
               [0.31, 0.38, 0.14, 0.17], [0.28, 0.22, 0.13, 0.37], [0.32, 0.25, 0.15, 0.28]])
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
            y = visit.sum(1)
            drv = (drive * inc).sum(1) * rng.normal(1.0, 0.03, size=n)
            cnt = np.stack([(inc * lifts * (kind == k)).sum(1) for k in range(NK)], 1)
            vis = np.stack([(inc * (kind == k)).sum(1) for k in range(NK)], 1)
            stdsum = cnt @ STD
            std_alloc = y[:, None] * (cnt * STD) / stdsum[:, None]
            man_alloc = np.stack([(visit * (kind == k)).sum(1) for k in range(NK)], 1) * rng.normal(1.0, 0.05, size=(n, 1))
            over = y / (stdsum + 0.6 * vis.sum(1)) > 1.2
            man = rng.random(n) < (0.07 + 0.30 * over)
            days.append({"d": d, "yr": yr, "y": y, "drive": drv, "cnt": cnt, "vis": vis, "man": man,
                         "alloc": np.where(man[:, None], man_alloc, std_alloc), "man_alloc": man_alloc})
    D = {k: np.concatenate([x[k] for x in days]) for k in ("y", "drive", "cnt", "vis", "man", "alloc", "man_alloc")}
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
    return f, D, co


# ---------------------------------------------------------------- S2: what a job and a site visit take
def fit_struct(D, rows, weights=None, robust=False, by_depot=0.0, use_drive=True):
    """Day hours on the day's site visits and its jobs by kind: access per visit and hours per job, with the drive
    taken from the vehicle record (or left to a per-visit term by depot). Returns (beta[d, k], visit[d])."""
    y = D["y"][rows] - (D["drive"][rows] if use_drive else 0.0)
    dep = D["d"][rows]
    X = np.concatenate([D["cnt"][rows], (D["sites"][rows][:, None] * (dep[:, None] == np.arange(ND))) if not use_drive
                        else D["sites"][rows][:, None]], 1)
    w = np.ones(len(y)) if weights is None else weights

    def ols(Xm, ym, wm):
        sw = np.sqrt(wm)
        return np.linalg.lstsq(Xm * sw[:, None], ym * sw, rcond=None)[0]

    b = ols(X, y, w)
    if robust:
        for _ in range(8):
            r = y - X @ b
            s = 1.4826 * np.median(np.abs(r - np.median(r)))
            b = ols(X, y, w * np.minimum(1.0, 1.345 * s / np.maximum(np.abs(r), 1e-9)))
    beta = np.tile(b[:NK], (ND, 1))
    access = np.full(ND, b[NK]) if use_drive else b[NK:NK + ND].copy()
    if by_depot > 0:
        for d in range(ND):
            sel = dep == d
            Xd = X[sel][:, :NK + 1] if use_drive else np.concatenate([X[sel][:, :NK], X[sel][:, NK + d:NK + d + 1]], 1)
            bd = ols(Xd, y[sel], w[sel])
            beta[d] = (1 - by_depot) * b[:NK] + by_depot * bd[:NK]
            access[d] = (1 - by_depot) * access[d] + by_depot * bd[NK]
    tdrive = np.array([D["drive"][rows][dep == d].sum() / D["sites"][rows][dep == d].sum() for d in range(ND)])
    return beta, (access + tdrive) if use_drive else access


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
def lca(tabs, alpha=0.01, strength=0.6, iters=1500, share_th=False, free_ph=False, free_al=False):
    """Latent classes on the three records of cause, by maximum likelihood (alpha is a floor of a hundredth of a
    count per cell, so no cell is ever empty): each group's class shares and close-code table, the parts and event
    tables shared across groups unless freed. tabs[g] is a 4 x 4 x 4 count table. Returns (pi[g, c], th[g, c, t],
    ph[c, p], al[c, a]), the last two by group when freed."""
    G = len(tabs)
    N = np.stack(tabs)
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
        ph = nrm((pp if free_ph else tile(pp.sum(0))) + alpha)
        aa = q.sum((2, 3))
        al = nrm((aa if free_al else tile(aa.sum(0))) + alpha)
    return pi, th, (ph if free_ph else ph[0]), (al if free_al else al[0])


def depot_tabs(co, years=YEARS):
    return [sum(c["tab"] for c in co if c["d"] == d and c["yr"] in years) for d in range(ND)]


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


def hours_struct(base, g, beta, visit, pib):
    """The 2026 hours by depot from hours per job and time per site visit: (planned, reactive, call-outs cleared)."""
    cleared = DESK * RHO * pib * base["calls"] * g
    left = base["calls"] * g - cleared
    planned = g * (base["visits"] * visit + (base["jobs"] * beta[:, 1:]).sum(1))
    return planned, left * (visit + beta[:, 0]), cleared


def hours_perjob(base, g, table, pib, add_visit=None):
    """The same from an all-in figure per job (travel and access inside), optionally with a per-visit term on top."""
    cleared = DESK * RHO * pib * base["calls"] * g
    left = base["calls"] * g - cleared
    planned = g * (base["jobs"] * table[:, 1:]).sum(1)
    reactive = left * table[:, 0]
    if add_visit is not None:
        planned = planned + g * base["visits"] * add_visit
        reactive = reactive + left * add_visit
    return planned, reactive, cleared


S2_VARIANTS = {
    "ols": {}, "wls": {"wls": True}, "trim": {"trim": True}, "recent": {"year": 2024}, "pool50": {"by_depot": 0.5},
    "pool100": {"by_depot": 1.0}, "huber": {"robust": True}, "multi": {"multi": True}, "nodrive": {"use_drive": False}}
S1_VARIANTS = {"lca": {}, "a05": {"alpha": 0.5}, "a1": {"alpha": 1.0}, "a2": {"alpha": 2.0},
               "recent": {"years": (2024, 2025)}, "dy": {"by_year": True}, "evdep": {"free_al": True},
               "ptdep": {"free_ph": True}, "free": {"free_ph": True, "free_al": True, "iters": 6000}}
FAMILY = [("wls", "lca"), ("trim", "lca"), ("recent", "lca"), ("pool50", "lca"), ("pool100", "lca"), ("huber", "lca"),
          ("multi", "lca"), ("nodrive", "lca"), ("ols", "a05"), ("ols", "a1"), ("ols", "a2"), ("ols", "recent"),
          ("ols", "dy"), ("ols", "evdep"), ("ols", "ptdep"), ("ols", "free"), ("wls", "free"), ("recent", "recent"),
          ("huber", "a2")]


def s2_fit(D, wls=False, trim=False, year=None, by_depot=0.7, robust=False, multi=False, use_drive=True):
    rows = np.ones(len(D["y"]), bool) if year is None else (D["yr"] >= year)
    if multi:
        rows &= D["sites"] >= 2
    w = (1.0 / D["sites"][rows]) if wls else None
    beta, visit = fit_struct(D, rows, weights=w, robust=robust, by_depot=by_depot, use_drive=use_drive)
    if trim:
        r = D["y"] - (D["sites"] * visit[D["d"]] + (D["cnt"] * beta[D["d"]]).sum(1))
        rows = rows & (np.abs(r - r[rows].mean()) <= 3.0 * r[rows].std())
        beta, visit = fit_struct(D, rows, by_depot=by_depot, use_drive=use_drive)
    return beta, visit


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
    p1, r1, _ = hours_struct(base, np.ones(ND), true_beta, true_visit, PI[:, 1])
    roster = ROSTER26.astype(float)
    line = roster * NET_HOURS
    g = line * (1.0 + PLACE) / (p1 + r1)

    def pack(parts):
        planned, reactive, cleared = parts
        allin = reactive / np.maximum(base["calls"] * g - cleared, 1e-9)
        return {"hours": planned + reactive, "planned": float(planned.sum()), "cleared": float(cleared.sum()),
                "freed": float((cleared * allin).sum()), "planned_d": planned, "cleared_d": cleared}

    s2 = {k: s2_fit(D, **kw) for k, kw in S2_VARIANTS.items()}
    s1 = {k: s1_fit(co, **kw) for k, kw in S1_VARIANTS.items()}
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
            return pack(hours_struct(base, g, s2["ols"][0], s2["ols"][1], pib[cause]))
        if hours == "flat":
            return pack(hours_perjob(base, g, T["onsite_flat"], pib[cause], add_visit=T["tdrive"]))
        if hours == "rest":
            return pack(hours_perjob(base, g, T["rest"], pib[cause], add_visit=T["tdrive"]))
        if hours == "dayfit":
            pl, re, cl = hours_perjob(base, g, T["dayfit"], pib[cause])
            return pack((pl + g * T["dayfix"], re, cl))
        if hours == "keyed+":
            return pack(hours_perjob(base, g, T["keyed"], pib[cause], add_visit=T["tdrive"]))
        return pack(hours_perjob(base, g, T[hours], pib[cause]))

    R = {"truth": pack(hours_struct(base, g, true_beta, true_visit, PI[:, 1])),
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
         "over S1": route("struct", "union"), "over S2": route("keyed+", "lca"),
         "fact S1": route("struct", "hierarchy"), "fact S1 event": route("struct", "event"),
         "fact S2": route("flat", "lca")}
    fam = [pack(hours_struct(base, g, s2[a][0], s2[a][1], s1[b])) for a, b in FAMILY]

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
    beta, visit = s2["ols"]
    check2 = {"golden": float((D["sites"] * visit[D["d"]] + (D["cnt"] * beta[D["d"]]).sum(1))[top].mean() / obs2)}
    for k in ("booked", "keyed", "origin", "pure", "earned"):
        check2[k] = float((D["cnt"] * T[k][D["d"]]).sum(1)[top].mean() / obs2)
    check2["rest"] = float(((D["cnt"] * T["rest"][D["d"]]).sum(1) + D["sites"] * T["tdrive"][D["d"]])[top].mean() / obs2)
    check2["dayfit"] = float((T["dayint"][D["d"]] + (D["cnt"] * T["dayfit"][D["d"]]).sum(1))[top].mean() / obs2)
    check2["flat"] = float(((D["cnt"] * T["onsite_flat"][D["d"]]).sum(1) + D["sites"] * T["tdrive"][D["d"]])[top].mean() / obs2)
    return {"R": R, "fam": fam, "line": line, "roster": roster, "g": g, "pib": pib, "s1": s1, "s2": s2, "T": T,
            "check1": check1, "check2": check2, "obs": (obs1, float(obs2)), "base": base, "D": D, "f": f}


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
    sys.exit(corelib.run(spec_from(W)))
