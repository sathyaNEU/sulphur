#!/usr/bin/env python3
"""task37 core: which of a state judicial branch's seven criminal courts get a pretrial release unit in 2027.

The world (a state judicial branch, seven criminal court locations, money bail set at arraignment):
  * a defendant arrested in custody is arraigned within a day; the arraignment judge sets money bail or releases.
    Twenty arraignment judges rotate across the seven courts each quarter-month (from the 1st, 8th, 15th and 22nd)
    on the Chief Court Administrator's calendar, seven different judges sitting at once.
  * a judge sets the amount from the charge class and the risk score, scaled by the judge's own severity, and higher
    for a defendant whose ties (family, work, a home) tell the judge there is money behind them. Ties also make
    posting easier. No file records ties.
  * a defendant posts within 72 hours with a chance that falls with the amount and rises with income and ties.
  * a defendant still held at 72 hours stays until release (a late posting, a bail review, a disposition), on a
    clock set by the court's backlog: days held run 3 + A + B x (pending cases over monthly disposition capacity).
  * the backlog is a stock: pending next month = pending + filings - dispositions, dispositions the lesser of the
    judges' capacity (cases per judge-month times sitting judges) and the stock over a minimum working time.
    COVID cut capacity in 2020 and early 2021; two courts get new judgeships in 2026 (the appointments order).
  * the cite-and-release law, in force from 1 July 2025, issues a summons instead of a custodial arrest for most
    misdemeanours, so money-bail arraignments fall (cases are still filed).
  * the 2027 bail schedule caps money bail by charge class (misdemeanour 250, class D felony 1,000, class C felony
    5,000; class A and B felonies uncapped).

The decision (the branch's pretrial plan, filed): a court gets a pretrial release unit in 2027 if defendants held
on money bail past 72 hours after arraignment will fill 20 or more of its jail beds on an average day in 2027.

The steps (each graded in the decision's words, none needing another's result):
  step1 (hard, S1)  the share of each court's money-bail defendants still held 72 hours after arraignment under the
                    2027 schedule, on the July to December 2025 caseload: how posting responds to a lower amount,
                    identified from the judges' rotation, not from the cross-section the judges' own discretion confounds
                    (S1: the amount effect read off the covariates at hand).
  step2 (hard, S2)  the days a 2027 defendant still held at 72 hours spends in jail: held days fitted against the
                    court's backlog (a stock rebuilt from filings and dispositions) and read at the backlog the 2026
                    judgeships leave in 2027, not at 2025's (S2: today's level, or a capacity ratio, held forward).
  step3 (demanding) each court's 2027 money-bail arraignments: the level since cite-and-release, carried through the
                    seasonal pattern, not the 2025 calendar year or the half year doubled.
  Combine: beds = arraignments x held share x days held / 365, against the line of 20.

Run: python3 core.py   (prints the routes, the battery and the corelib verdict; exit 0 on CORE PASS).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"), "/home/user/sulphur/.claude/skills/stumping"):
    if os.path.exists(os.path.join(p, "corelib.py")):
        sys.path.insert(0, p)
        break
import corelib  # noqa: E402

SEED = 3737
LINE = 20.0                                   # beds (filed: the pretrial plan)
T0 = (2019, 1)
NM = 84                                       # months January 2019 to December 2025
LAW = 12 * 6 + 6                              # index of July 2025: cite-and-release in force
ARR0 = 24                                     # the case-level arraignment record starts January 2021
COVID = (15, 27)                              # April 2020 to March 2021: capacity cut
CAPS = {"M": 250.0, "FD": 1000.0, "FC": 5000.0, "FB": None}
CLASSES = ["M", "FD", "FC", "FB"]
BASE = {"M": 1000.0, "FD": 4000.0, "FC": 15000.0, "FB": 50000.0}     # a judge of middling severity, risk 3
GRID = np.array([100, 150, 250, 500, 750, 1000, 1500, 2000, 2500, 3000, 5000, 7500, 10000, 15000, 20000, 25000,
                 35000, 50000, 75000, 100000, 150000, 250000], float)
SEAS = np.array([0.88, 0.84, 0.93, 0.97, 1.03, 1.07, 1.20, 1.18, 1.10, 1.00, 0.94, 0.92])   # arrests by month

# the world's posting law (logit of posting within 72 hours) and the judges' amount rule
ALPHA, B_INC, LAM, GAMMA = 0.60, 0.70, 0.85, 0.90
K_RES, SD_JUDGE, SD_EPS = 0.18, 0.30, 0.30
CLASS_POST = {"M": 0.25, "FD": 0.0, "FC": -0.15, "FB": -0.35}
# held days: 3 + A + B * Q, Q = pending / (kappa * judges); gamma-distributed with shape 1.6
A_DAYS, B_DAYS, SHAPE = 7.0, 12.5, 1.6
W0 = 0.85                                      # minimum working time of a case, months

# the seven courts: judges by period, capacity per judge-month, filings per month, pending at January 2019,
# money-bail arraignments per month before the law, share of them misdemeanours the law removes, class mix,
# mean log weekly income of their defendants (around log 400), and the 2026 judgeships
COURTS = {
    "Ashby":        dict(J=[(0, 6)], kap=62, F=322, n=105, law=0.12, mix=[0.45, 0.33, 0.16, 0.06], inc=-0.05, J26=[]),
    "Brennock":     dict(J=[(0, 5), (81, 4)], kap=60, F=268, n=40, law=0.16, mix=[0.30, 0.34, 0.22, 0.14],
                         inc=-0.20, J26=[]),
    "Calloway":     dict(J=[(0, 5), (42, 4)], kap=64, F=280, n=45, law=0.20, mix=[0.32, 0.32, 0.22, 0.14],
                         inc=-0.15, J26=[(84, 6)]),
    "Dunmore":      dict(J=[(0, 7)], kap=58, F=340, n=80, law=0.10, mix=[0.45, 0.35, 0.15, 0.05], inc=0.15, J26=[]),
    "Easterby":     dict(J=[(0, 3)], kap=66, F=152, n=38, law=0.24, mix=[0.38, 0.32, 0.18, 0.12], inc=0.05, J26=[]),
    "Fallowfield":  dict(J=[(0, 5)], kap=61, F=300, n=100, law=0.15, mix=[0.26, 0.34, 0.26, 0.14], inc=-0.30,
                         J26=[(90, 6)]),
    "Greyhaven":    dict(J=[(0, 8)], kap=63, F=480, n=175, law=0.25, mix=[0.36, 0.32, 0.20, 0.12], inc=-0.25,
                         J26=[]),
}
NAMES = list(COURTS)
NJ = 20                                         # arraignment judges on the rotation


def judges_at(c, t):
    j = None
    for start, v in COURTS[c]["J"] + COURTS[c]["J26"]:
        if t >= start:
            j = v
    return j


# ------------------------------------------------------------------ the world
def _rng(seed, *key):
    """A stream of its own for each part of the world, so a dial on one court never reshuffles another."""
    return np.random.default_rng([seed] + [int(k) for k in key])


def build_world(seed=SEED):
    rng = _rng(seed, 0)
    W = {"rng": rng}
    sev = rng.normal(0.0, SD_JUDGE, NJ)
    sev -= sev.mean()
    W["sev"] = sev
    # the backlog, month by month
    q = {}
    for ci, c in enumerate(NAMES):
        p = COURTS[c]
        rng = _rng(seed, 1, ci)
        P = np.zeros(NM + 1)
        F = np.zeros(NM)
        D = np.zeros(NM)
        Q = np.zeros(NM)
        P[0] = p["F"] * W0
        for t in range(NM):
            J = judges_at(c, t)
            cap = p["kap"] * J * rng.normal(1.0, 0.03)
            if COVID[0] <= t < COVID[1]:
                cap *= 0.60
            f = p["F"] * (0.75 if COVID[0] <= t < COVID[0] + 3 else 1.0) * (1.0 + 0.004 * (t - 42) / 12.0)
            F[t] = rng.poisson(f)
            Q[t] = P[t] / (p["kap"] * J)
            D[t] = min(cap, P[t] / W0)
            D[t] = float(rng.poisson(D[t]))
            P[t + 1] = max(P[t] + F[t] - D[t], 0.0)
        q[c] = {"P": P, "F": F, "D": D, "Q": Q}
    W["q"] = q
    # money-bail arraignments, monthly counts 2019 to 2025 (the branch's monthly statistics)
    cnt = {}
    for ci, c in enumerate(NAMES):
        p = COURTS[c]
        rng = _rng(seed, 2, ci)
        lam = np.array([p["n"] * SEAS[t % 12] * (0.7 if COVID[0] <= t < COVID[0] + 3 else 1.0) *
                        (1.0 - p["law"] if t >= LAW else 1.0) * (1.0 + 0.01 * (t - 42) / 12.0) for t in range(NM)])
        cnt[c] = rng.poisson(lam).astype(float)
    W["cnt"] = cnt
    # the arraignment rotation: each quarter-month (from the 1st, 8th, 15th and 22nd) the Chief Court
    # Administrator's calendar seats seven different judges of the twenty, one in each court
    rr = _rng(seed, 4)
    rot = np.array([[rr.permutation(NJ)[:len(NAMES)] for _ in range(4)] for _ in range(NM)])
    W["rot"] = rot
    # case-level arraignments January 2021 to December 2025
    rows = {k: [] for k in ("court", "t", "qtr", "cls", "risk", "inc", "ties", "judge", "amt", "post", "days")}
    for ci, c in enumerate(NAMES):
        p = COURTS[c]
        rng = _rng(seed, 3, ci)
        for t in range(ARR0, NM):
            n = int(cnt[c][t])
            if n == 0:
                continue
            # the arraignment judge of each week of this month (rotation), each defendant on one of four weeks
            wk = rot[t, :, ci]
            qtr = rng.integers(0, 4, n)          # the quarter-month of the arraignment (from the 1st, 8th, 15th, 22nd)
            jj = wk[qtr]
            mix = np.array(p["mix"], float)
            if t >= LAW:          # the law removes misdemeanours from custody
                mix = np.array([max(mix[0] - p["law"], 0.02), mix[1], mix[2], mix[3]])
                mix = mix / mix.sum()
            cls = rng.choice(4, n, p=mix)
            risk = np.clip(np.round(rng.normal(3.0 + 0.35 * cls, 1.2, n)), 1, 6)
            inc = rng.normal(p["inc"], 0.60, n)
            ties = rng.normal(0.0, 0.94, n) + 0.35 * (inc - p["inc"]) / 0.60
            la = (np.log(np.array([BASE[CLASSES[k]] for k in cls])) + sev[jj] + 0.12 * (risk - 3.0)
                  + K_RES * ties + rng.normal(0.0, SD_EPS, n))
            amt = GRID[np.abs(np.log(GRID)[None, :] - la[:, None]).argmin(1)]
            lg = (ALPHA + B_INC * inc + LAM * ties - GAMMA * (np.log(amt) - math.log(1000.0))
                  + np.array([CLASS_POST[CLASSES[k]] for k in cls]) - 0.10 * (risk - 3.0))
            post = (rng.random(n) < 1.0 / (1.0 + np.exp(-lg))).astype(float)
            mu = 3.0 + A_DAYS + B_DAYS * q[c]["Q"][t]
            days = np.where(post > 0, np.nan, 3.0 + rng.gamma(SHAPE, (mu - 3.0) / SHAPE, n))
            for k, v in (("court", np.full(n, ci)), ("t", np.full(n, t)), ("qtr", qtr), ("cls", cls), ("risk", risk), ("inc", inc),
                         ("ties", ties), ("judge", jj), ("amt", amt), ("post", post), ("days", days)):
                rows[k].append(v)
    A = {k: np.concatenate(v) for k, v in rows.items()}
    A["lamt"] = np.log(A["amt"])
    A["ext"] = NM + 9.0 / 30.0           # the extract: 9 January 2026, in months
    W["A"] = A
    return W


# ------------------------------------------------------------------ the 2027 world (truth)
def project_queue(P_end, F_mon, kap, w0, c, months=24):
    """Pending stock January 2026 to December 2027 from December 2025's closing stock, filings per month, capacity
    per judge-month and the minimum working time, with the judges the appointments order seats."""
    P = P_end
    Qs = []
    for k in range(months):
        t = NM + k
        J = judges_at(c, t)
        Qs.append(P / (kap * J))
        D = min(kap * J, P / w0)
        P = max(P + F_mon - D, 0.0)
    return np.array(Qs)


def truth(W):
    A, q = W["A"], W["q"]
    out = {}
    for ci, c in enumerate(NAMES):
        p = COURTS[c]
        # 2027 arraignments: the post-law expected level, a full year
        n27 = sum(p["n"] * SEAS[m] * (1.0 - p["law"]) * (1.0 + 0.01 * (96 + m - 42) / 12.0) for m in range(12))
        # held share at 72 hours under the caps, July to December 2025 caseload, the world's own law
        s = pool(A, ci)
        lg = world_logit(A, s, capped=True)
        h = float(np.mean(1.0 / (1.0 + np.exp(lg))))
        Qs = project_queue(q[c]["P"][NM], p["F"] * (1.0 + 0.004 * (96 - 42) / 12.0), p["kap"], W0, c)
        d = 3.0 + A_DAYS + B_DAYS * float(Qs[12:].mean())
        out[c] = {"N": n27, "s": h, "D": d, "beds": n27 * h * d / 365.0}
    return out


def pool(A, ci):
    return (A["court"] == ci) & (A["t"] >= LAW)


def capped_lamt(A, sel):
    la = A["lamt"][sel].copy()
    cls = A["cls"][sel]
    for k, cl in enumerate(CLASSES):
        if CAPS[cl] is not None:
            m = cls == k
            la[m] = np.minimum(la[m], math.log(CAPS[cl]))
    return la


def world_logit(A, sel, capped):
    la = capped_lamt(A, sel) if capped else A["lamt"][sel]
    cls = A["cls"][sel]
    return (ALPHA + B_INC * A["inc"][sel] + LAM * A["ties"][sel] - GAMMA * (la - math.log(1000.0))
            + np.array([CLASS_POST[CLASSES[k]] for k in cls]) - 0.10 * (A["risk"][sel] - 3.0))


# ------------------------------------------------------------------ estimators: step 1
def logit_fit(X, y, iters=60):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = X @ b
        p = 1.0 / (1.0 + np.exp(-eta))
        w = p * (1 - p) + 1e-9
        H = X.T @ (X * w[:, None]) + 1e-8 * np.eye(X.shape[1])
        g = X.T @ (y - p)
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-9:
            break
    return b


def probit_fit(X, y, iters=80):
    from math import erf
    b = logit_fit(X, y) / 1.6
    Phi = np.vectorize(lambda z: 0.5 * (1 + erf(z / math.sqrt(2))))
    for _ in range(iters):
        eta = X @ b
        P = np.clip(Phi(eta), 1e-9, 1 - 1e-9)
        phi = np.exp(-0.5 * eta ** 2) / math.sqrt(2 * math.pi)
        lam = np.where(y > 0, phi / P, -phi / (1 - P))
        g = X.T @ lam
        w = lam * (lam + eta)
        H = X.T @ (X * w[:, None]) + 1e-8 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        b += step
        if np.max(np.abs(step)) < 1e-9:
            break
    return b


def design(A, sel, inc="linear", risk="linear", court=True, extra=None):
    cols = [np.ones(sel.sum())]
    cls = A["cls"][sel]
    for k in range(1, 4):
        cols.append((cls == k).astype(float))
    if inc == "linear":
        cols.append(A["inc"][sel])
    elif inc == "bands":
        e = np.quantile(A["inc"], [0.2, 0.4, 0.6, 0.8])
        b = np.searchsorted(e, A["inc"][sel])
        for k in range(1, 5):
            cols.append((b == k).astype(float))
    if risk == "linear":
        cols.append(A["risk"][sel] - 3.0)
    elif risk == "levels":
        for r in range(2, 7):
            cols.append((A["risk"][sel] == r).astype(float))
    if court:
        ct = A["court"][sel]
        for k in range(1, len(NAMES)):
            cols.append((ct == k).astype(float))
    if extra is not None:
        cols += extra
    return np.column_stack(cols)


def judge_severity(A, sel, leave_out=True):
    """Each defendant's arraignment judge's severity: the judge's mean log amount net of class and risk, from the
    judge's other defendants (leave one out)."""
    X = design(A, sel, inc=None, court=True)
    y = A["lamt"][sel]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    jj = A["judge"][sel]
    s = np.bincount(jj, weights=r, minlength=NJ)
    n = np.bincount(jj, minlength=NJ).astype(float)
    if leave_out:
        return (s[jj] - r) / np.maximum(n[jj] - 1.0, 1.0)
    return s[jj] / n[jj]


def fit_s1(A, form="cf-logit", window=(ARR0, NM), inc="linear", risk="linear", leave_out=True, extra=None,
           g_set=None):
    """The posting model; returns a function giving each court's held share under the caps on its pool.
    forms: cf-logit / cf-probit (control function on the judge's severity), 2sls-lpm (linear 2SLS, a straight line
    carried to the cap), naive (the covariates at hand), judge-fe (the covariates and a fixed effect per judge)."""
    sel = (A["t"] >= window[0]) & (A["t"] < window[1])
    y = A["post"][sel]
    X = design(A, sel, inc=inc, risk=risk, extra=None if extra is None else [e[sel] for e in extra])
    la = A["lamt"][sel] - math.log(1000.0)
    if form in ("cf-logit", "cf-probit", "2sls-lpm"):
        z = judge_severity(A, sel, leave_out)
        X1 = np.column_stack([X, z])
        pi = np.linalg.lstsq(X1, la, rcond=None)[0]
        vhat = la - X1 @ pi
        if form == "2sls-lpm":
            lahat = X1 @ pi
            b = np.linalg.lstsq(np.column_stack([X, lahat]), y, rcond=None)[0]
            g = b[-1]

            def held(ci, extra_pool=None):
                s = pool(A, ci)
                d = capped_lamt(A, s) - A["lamt"][s]
                return float(np.mean(1.0 - A["post"][s] - g * d))
            return held, -g
        Z = np.column_stack([X, la, vhat])
        b = logit_fit(Z, y) if form == "cf-logit" else probit_fit(Z, y)
        g = b[-2] if g_set is None else -g_set
        bx, rho = b[:X.shape[1]], b[-1]
        inc_, risk_, extra_ = inc, risk, extra

        def held(ci):
            s = pool(A, ci)
            Xs = design(A, s, inc=inc_, risk=risk_, extra=None if extra_ is None else [e[s] for e in extra_])
            las = A["lamt"][s] - math.log(1000.0)
            Xs1 = np.column_stack([Xs, judge_severity_pool(A, s, sel, leave_out)])
            vs = las - Xs1 @ pi
            e0 = Xs @ bx + g * las + rho * vs
            e1 = Xs @ bx + g * (capped_lamt(A, s) - math.log(1000.0)) + rho * vs
            F = (lambda e: 1.0 / (1.0 + np.exp(-e))) if form == "cf-logit" else _Phi
            return float(np.mean(1.0 - A["post"][s] - (F(e1) - F(e0))))
        return held, -g
    if form == "judge-fe":
        jj = A["judge"][sel]
        X = np.column_stack([X] + [(jj == j).astype(float) for j in range(1, NJ)])
    Z = np.column_stack([X, la])
    b = logit_fit(Z, y)
    g = b[-1]
    bx = b[:-1]
    inc_, risk_, extra_, form_ = inc, risk, extra, form

    def held(ci):
        s = pool(A, ci)
        Xs = design(A, s, inc=inc_, risk=risk_, extra=None if extra_ is None else [e[s] for e in extra_])
        if form_ == "judge-fe":
            js = A["judge"][s]
            Xs = np.column_stack([Xs] + [(js == j).astype(float) for j in range(1, NJ)])
        las = A["lamt"][s] - math.log(1000.0)
        e0 = Xs @ bx + g * las
        e1 = Xs @ bx + g * (capped_lamt(A, s) - math.log(1000.0))
        return float(np.mean(1.0 - A["post"][s] - (1 / (1 + np.exp(-e1)) - 1 / (1 + np.exp(-e0)))))
    return held, -g


def _Phi(e):
    from math import erf
    return np.array([0.5 * (1 + erf(v / math.sqrt(2))) for v in e])


def judge_severity_pool(A, s, sel_fit, leave_out):
    """The judge severity of pool defendants, measured on the fitting window (the pool's own rows left out)."""
    X = design(A, sel_fit, inc=None, court=True)
    y = A["lamt"][sel_fit]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    jj = A["judge"][sel_fit]
    sm = np.bincount(jj, weights=r, minlength=NJ)
    n = np.bincount(jj, minlength=NJ).astype(float)
    Xp = design(A, s, inc=None, court=True)
    rp = A["lamt"][s] - Xp @ b
    jp = A["judge"][s]
    if leave_out:
        return (sm[jp] - rp) / np.maximum(n[jp] - 1.0, 1.0)
    return sm[jp] / n[jp]


def s1_observed(A, ci):
    s = pool(A, ci)
    return float(np.mean(1.0 - A["post"][s]))


def s1_band_read(A, ci):
    """The face read: a capped defendant posts at the rate the same class posted at the cap amount."""
    s = pool(A, ci)
    hist = (A["t"] >= ARR0)
    out = []
    for i in np.where(s)[0]:
        cl = CLASSES[A["cls"][i]]
        if CAPS[cl] is None or A["amt"][i] <= CAPS[cl]:
            out.append(1.0 - A["post"][i])
        else:
            out.append(np.nan)
    out = np.array(out)
    for k, cl in enumerate(CLASSES):
        if CAPS[cl] is None:
            continue
        at = hist & (A["cls"] == k) & (A["amt"] == CAPS[cl])
        r = 1.0 - float(A["post"][at].mean())
        m = np.isnan(out) & (A["cls"][s] == k)
        out[m] = r
    return float(np.mean(out))


def s1_cutoff(A, ci, cut):
    """Affordability as a cut: a defendant posts within 72 hours if the capped amount is at or under the cut."""
    s = pool(A, ci)
    return float(np.mean(np.exp(capped_lamt(A, s)) > cut * 1.0001))


# ------------------------------------------------------------------ estimators: step 2
def fit_queue(W, window=(36, NM), w0_grid=None, per_court_w0=False):
    """Capacity per judge-month and the minimum working time, fitted on dispositions = min(kappa J, P / w0)."""
    q = W["q"]
    w0_grid = np.arange(0.60, 1.21, 0.01) if w0_grid is None else w0_grid
    best = None
    res = {}
    for w0 in w0_grid:
        sse, kaps = 0.0, {}
        for c in NAMES:
            t = np.arange(*window)
            J = np.array([judges_at(c, k) for k in t], float)
            P, D = q[c]["P"][t], q[c]["D"][t]
            kg = np.arange(45.0, 80.01, 0.25)
            e = [np.sum((D - np.minimum(k * J, P / w0)) ** 2) for k in kg]
            kaps[c] = kg[int(np.argmin(e))]
            sse += min(e)
            if per_court_w0:
                res.setdefault(c, []).append((min(e), w0, kaps[c]))
        if best is None or sse < best[0]:
            best = (sse, w0, kaps)
    if per_court_w0:
        return {c: (min(res[c])[2], min(res[c])[1]) for c in NAMES}
    return {c: (best[2][c], best[1]) for c in NAMES}


def held_cohorts(W, t_lo=24, t_hi=78):
    """Mean days held of each court-month's defendants still held at 72 hours (cohorts with six months or more of
    follow-up before the extract)."""
    A = W["A"]
    rows = []
    for ci, c in enumerate(NAMES):
        for t in range(max(t_lo, ARR0), t_hi):
            m = (A["court"] == ci) & (A["t"] == t) & (A["post"] == 0)
            if m.sum() < 5:
                continue
            rows.append((ci, t, float(np.mean(seen_days(A, m))), int(m.sum())))
    return rows


def seen_days(A, m):
    """Days held as the booking record shows them at the extract: a defendant still in on 9 January 2026 counts
    the days to the extract (one such stay falls in the fitting cohorts)."""
    fol = (A["ext"] - A["t"][m] - 0.5) * 30.4
    return np.minimum(A["days"][m], fol)


def fit_days(W, qfit, form="linear", window=(24, 78), court_fx=False, qdef="capacity"):
    q = W["q"]
    rows = held_cohorts(W, *window)
    x, y, w, cc = [], [], [], []
    for ci, t, d, n in rows:
        c = NAMES[ci]
        kap = qfit[c][0]
        Q = q[c]["P"][t] / (kap * judges_at(c, t)) if qdef == "capacity" else q[c]["P"][t] / judges_at(c, t) / 60.0
        x.append(Q)
        y.append(d)
        w.append(n)
        cc.append(ci)
    x, y, w, cc = map(np.array, (x, y, w, cc))
    if form == "log":
        X = np.column_stack([np.ones_like(x), np.log(x)])
        Y = np.log(y - 3.0)
    else:
        X = np.column_stack([np.ones_like(x), x])
        Y = y
    if court_fx:
        X = np.column_stack([X] + [(cc == k).astype(float) for k in range(1, len(NAMES))])
    sw = np.sqrt(w)
    b = np.linalg.lstsq(X * sw[:, None], Y * sw, rcond=None)[0]
    return b, form, court_fx


def days_2027(W, qfit, dfit, fwin=(72, NM), qdef="capacity"):
    q = W["q"]
    b, form, court_fx = dfit
    out = {}
    for ci, c in enumerate(NAMES):
        kap, w0 = qfit[c]
        Fm = float(q[c]["F"][fwin[0]:fwin[1]].mean())
        Qs = project_queue(q[c]["P"][NM], Fm, kap, w0, c)[12:]
        if qdef != "capacity":
            Qs = Qs * kap / 60.0
        x = Qs
        if form == "log":
            v = 3.0 + np.exp(b[0] + b[1] * np.log(x) + (b[1 + ci] if court_fx and ci > 0 else 0.0))
        else:
            v = b[0] + b[1] * x + (b[1 + ci] if court_fx and ci > 0 else 0.0)
        out[c] = float(np.mean(v))
    return out


def days_2025(W, cut=None):
    """The 2025 level: mean days held of 2025's defendants still held at 72 hours, censored at the extract and
    closed at the last observed day (a careful run's Kaplan-Meier mean is the same to within a day here)."""
    A = W["A"]
    out = {}
    for ci, c in enumerate(NAMES):
        m = (A["court"] == ci) & (A["t"] >= 72) & (A["post"] == 0)
        d = A["days"][m]
        fol = (A["ext"] - A["t"][m] - 0.5) * 30.4
        obs = np.minimum(d, fol)
        if cut is not None:
            obs = obs[obs <= cut]
        out[c] = km_mean(obs, (d <= fol)[: len(obs)] if cut is None else np.ones(len(obs), bool))
    return out


def km_mean(t, ev, tmax=365.0):
    o = np.argsort(t)
    t, ev = t[o], ev[o]
    n = len(t)
    S, last, area = 1.0, 0.0, 0.0
    for i in range(n):
        area += S * (min(t[i], tmax) - last)
        last = min(t[i], tmax)
        if ev[i]:
            S *= 1.0 - 1.0 / (n - i)
    area += S * max(tmax - last, 0.0)
    return area


def days_trend(W):
    """A straight line through each court's yearly held days 2022 to 2025, carried to 2027."""
    A = W["A"]
    out = {}
    for ci, c in enumerate(NAMES):
        ys, xs = [], []
        for yr in range(3, 7):
            m = (A["court"] == ci) & (A["t"] >= 12 * yr) & (A["t"] < 12 * yr + 12) & (A["post"] == 0)
            ys.append(float(np.mean(seen_days(A, m))))
            xs.append(2019 + yr)
        b = np.polyfit(xs, ys, 1)
        out[c] = float(np.polyval(b, 2027))
    return out


def days_ratio(W, base):
    return {c: base[c] * judges_at(c, NM - 1) / judges_at(c, NM + 12) for c in NAMES}


def days_static(W, base):
    """Days held with the 2025 relation to pending per judge, the December 2025 stock spread over 2027's judges
    (no flows): the calibrated route."""
    q = W["q"]
    out = {}
    for c in NAMES:
        r = judges_at(c, NM - 1) / judges_at(c, NM + 12)
        out[c] = 3.0 + (base[c] - 3.0) * (0.5 + 0.5 * r)
    return out


def days_floor(W, qfit, dfit):
    """Over-corrected: every court's queue at its working floor in 2027."""
    b = dfit[0]
    out = {}
    for c in NAMES:
        kap, w0 = qfit[c]
        Fm = float(W["q"][c]["F"][72:NM].mean())
        out[c] = float(b[0] + b[1] * (Fm * w0 / (kap * judges_at(c, NM + 12))))
    return out


# ------------------------------------------------------------------ estimators: step 3
def n_2027(W, seas_win=(24, 72), form="ratio"):
    """2027 arraignments: the July to December 2025 counts over their seasonal factors, a full year."""
    out = {}
    for c in NAMES:
        x = W["cnt"][c]
        lo, hi = seas_win
        yrs = [x[t:t + 12] for t in range(lo, hi, 12)]
        if form == "ratio":
            f = np.mean([y / y.mean() for y in yrs], axis=0)
        elif form == "cma":     # ratio to a centred twelve-month moving average
            r = []
            for t in range(max(lo, 6), min(hi, LAW - 6)):
                ma = (0.5 * x[t - 6] + x[t - 5:t + 6].sum() + 0.5 * x[t + 6]) / 12.0
                r.append((t % 12, x[t] / ma))
            f = np.array([np.mean([v for m, v in r if m == k]) for k in range(12)])
        else:   # pooled across courts
            f = np.mean([[W["cnt"][d][t:t + 12] / W["cnt"][d][t:t + 12].mean() for t in range(lo, hi, 12)]
                         for d in NAMES], axis=(0, 1))
        h2 = x[LAW:NM]
        out[c] = float(h2.sum() / f[6:12].sum() * f.sum())
    return out


def n_alt(W, form, lo=24):
    """Two more defensible routes to the same estimand: the 2024 year scaled by July to December 2025 over July to
    December 2024 (a seasonal difference), and a Poisson fit of the monthly counts on month and the law's step, read
    for 2027 with no growth (the plan's basis)."""
    out = {}
    for c in NAMES:
        x = W["cnt"][c]
        if form == "seasdiff":
            out[c] = float(x[60:72].sum() * x[LAW:NM].sum() / x[LAW - 12:72].sum())
            continue
        t = np.arange(lo, NM)
        X = np.column_stack([np.ones(len(t))] + [((t % 12) == m).astype(float) for m in range(1, 12)]
                            + [(t >= LAW).astype(float)])
        y = x[lo:NM]
        b = np.zeros(X.shape[1])
        b[0] = math.log(y.mean())
        for _ in range(60):
            mu = np.exp(X @ b)
            step = np.linalg.solve(X.T @ (X * mu[:, None]), X.T @ (y - mu))
            b += step
            if np.max(np.abs(step)) < 1e-10:
                break
        tt = np.arange(12)
        X27 = np.column_stack([np.ones(12)] + [(tt == m).astype(float) for m in range(1, 12)] + [np.ones(12)])
        out[c] = float(np.exp(X27 @ b).sum())
    return out


def n_short(W, kind):
    out = {}
    for c in NAMES:
        x = W["cnt"][c]
        out[c] = float(x[72:NM].sum()) if kind == "year" else float(2.0 * x[LAW:NM].sum())
    return out


def falsify(A, g_g, g_n, proxy):
    """The judge-level slope of posting on severity: observed, and as each posting model predicts it."""
    sel = (A["t"] >= ARR0)
    z = judge_severity(A, sel, leave_out=False)
    jj = A["judge"][sel]
    X = design(A, sel, inc=None, risk=None, court=True)

    def slope(y):
        r = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        ry = np.bincount(jj, weights=r, minlength=NJ) / np.bincount(jj, minlength=NJ)
        zj = np.bincount(jj, weights=z, minlength=NJ) / np.bincount(jj, minlength=NJ)
        n = np.bincount(jj, minlength=NJ).astype(float)
        zc = zj - np.average(zj, weights=n)
        return float(np.sum(n * zc * ry) / np.sum(n * zc * zc))
    out = {"observed": slope(A["post"][sel])}
    y = A["post"][sel]
    Xf = design(A, sel)
    la = A["lamt"][sel] - math.log(1000.0)
    X1 = np.column_stack([Xf, judge_severity(A, sel, True)])
    pi = np.linalg.lstsq(X1, la, rcond=None)[0]
    v = la - X1 @ pi
    b = logit_fit(np.column_stack([Xf, la, v]), y)
    out["golden"] = slope(1 / (1 + np.exp(-(np.column_stack([Xf, la, v]) @ b))))
    b = logit_fit(np.column_stack([Xf, la]), y)
    out["naive"] = slope(1 / (1 + np.exp(-(np.column_stack([Xf, la]) @ b))))
    Xp = np.column_stack([Xf, proxy[sel], la])
    b = logit_fit(Xp, y)
    out["proxy"] = slope(1 / (1 + np.exp(-(Xp @ b))))
    return out


# ------------------------------------------------------------------ main
def main():
    W = build_world()
    A = W["A"]
    tru = truth(W)

    # --- golden ---
    held_g, g_g = fit_s1(A)
    s_g = {c: held_g(ci) for ci, c in enumerate(NAMES)}
    qf = fit_queue(W)
    df = fit_days(W, qf)
    d_g = days_2027(W, qf, df)
    n_g = n_2027(W)

    def beds(n, s, d):
        return {c: n[c] * s[c] * d[c] / 365.0 for c in NAMES}
    gold = beds(n_g, s_g, d_g)

    # --- S1 forms (the battery) and shortcuts ---
    s1_forms = {}
    for form in ("cf-logit", "cf-probit", "2sls-lpm"):
        for lo in (True, False):
            for inc in ("linear", "bands"):
                for risk in ("linear", "levels"):
                    if form != "cf-logit" and risk == "levels":
                        continue
                    h, _ = fit_s1(A, form=form, inc=inc, risk=risk, leave_out=lo)
                    s1_forms["%s lo=%s inc=%s risk=%s" % (form, lo, inc, risk)] = {c: h(ci) for ci, c in
                                                                                  enumerate(NAMES)}
    h, _ = fit_s1(A, window=(36, NM))
    s1_forms["cf-logit 2022-25"] = {c: h(ci) for ci, c in enumerate(NAMES)}
    h, _ = fit_s1(A, window=(48, NM))
    s1_forms["cf-logit 2023-25"] = {c: h(ci) for ci, c in enumerate(NAMES)}
    held_n, g_n = fit_s1(A, form="naive")
    s_naive = {c: held_n(ci) for ci, c in enumerate(NAMES)}
    held_fe, g_fe = fit_s1(A, form="judge-fe")
    s_fe = {c: held_fe(ci) for ci, c in enumerate(NAMES)}
    s_obs = {c: s1_observed(A, ci) for ci, c in enumerate(NAMES)}
    s_band = {c: s1_band_read(A, ci) for ci, c in enumerate(NAMES)}
    s_cut = {k: {c: s1_cutoff(A, ci, k) for ci, c in enumerate(NAMES)} for k in (500.0, 1000.0, 2500.0)}
    # one fact (judges set higher amounts for defendants with ties): add the recorded proxy for ties, the pretrial
    # interview's community-ties score (0 to 10), to the covariates
    rng2 = np.random.default_rng(SEED + 1)
    proxy = np.clip(np.round(5.0 + 1.5 * (0.45 * A["ties"] + rng2.normal(0.0, 1.0, len(A["ties"])))), 0.0, 10.0)
    A["ties_score"] = proxy            # shipped: the pretrial interview's community-ties score, 0 to 10
    held_p, g_p = fit_s1(A, form="naive", extra=[proxy])
    s_proxy = {c: held_p(ci) for ci, c in enumerate(NAMES)}
    # over-corrected: no response to the amount at all (the caps change nothing)
    s_over = s_obs

    # --- S2 forms and shortcuts ---
    s2_forms = {}
    for win in ((24, 78), (36, 78), (48, 78)):
        for form in ("linear", "log"):
            for fx in (False, True):
                if fx and form == "log":
                    continue
                dfv = fit_days(W, qf, form=form, window=win, court_fx=fx)
                s2_forms["days %s %s fx=%s" % (win, form, fx)] = days_2027(W, qf, dfv)
    for qwin in ((30, NM), (48, NM)):
        qv = fit_queue(W, window=qwin)
        s2_forms["queue fit %s" % (qwin,)] = days_2027(W, qv, fit_days(W, qv))
    qv = fit_queue(W, per_court_w0=True)
    s2_forms["queue w0 per court"] = days_2027(W, qv, fit_days(W, qv))
    for fw in ((60, NM), (78, NM)):
        s2_forms["filings %s" % (fw,)] = days_2027(W, qf, df, fwin=fw)
    d_25 = days_2025(W)
    d_trend = days_trend(W)
    d_ratio = days_ratio(W, d_25)
    d_static = days_static(W, d_25)
    d_cut = {k: days_2025(W, cut=k) for k in (120.0, 180.0)}
    d_over = days_floor(W, qf, df)

    # --- S3 forms ---
    n_forms = {}
    for win in ((24, 72), (36, 72), (48, 72), (24, 60)):
        for form in ("ratio", "pooled", "cma"):
            n_forms["seasonal %s %s" % (win, form)] = n_2027(W, win, form)
    n_forms["seasonal difference on 2024"] = n_alt(W, "seasdiff")
    for lo in (24, 36):
        n_forms["poisson month and law from %d" % lo] = n_alt(W, "poisson", lo)
    n_year = n_short(W, "year")
    n_half = n_short(W, "half")

    # --- members ---
    fam = {c: [] for c in NAMES}
    for sv in s1_forms.values():
        b = beds(n_g, sv, d_g)
        for c in NAMES:
            fam[c].append(b[c])
    for dv in s2_forms.values():
        b = beds(n_g, s_g, dv)
        for c in NAMES:
            fam[c].append(b[c])
    for nv in n_forms.values():
        b = beds(nv, s_g, d_g)
        for c in NAMES:
            fam[c].append(b[c])
    lattice = {"S1": beds(n_g, s_naive, d_g), "S2": beds(n_g, s_g, d_25), "S1+S2": beds(n_g, s_naive, d_25)}
    direct = beds(n_year, s_obs, d_25)
    rigorous = beds(n_g, s_fe, d_trend)
    members = {c: {"lines": [LINE], "truth": tru[c]["beds"], "golden": gold[c], "family": fam[c],
                   "routes": {"direct": direct[c], "rigorous": rigorous[c]}} for c in NAMES}
    run_routes = {
        "generous": beds(n_g, s_naive, d_ratio),
        "calibrated": beds(n_g, s_band, d_static),
        "hedge": beds(n_g, s_obs, d_25),
        "cutoff": beds(n_g, s_cut[1000.0], d_cut[180.0]),
    }
    for k in (500.0, 2500.0):
        run_routes["cutoff:cut-%d" % k] = beds(n_g, s_cut[k], d_cut[180.0])
    run_routes["cutoff:cut-1000-days-120"] = beds(n_g, s_cut[1000.0], d_cut[120.0])
    run_routes["generous:judge-fe"] = beds(n_g, s_fe, d_ratio)
    run_routes["hedge:trend"] = beds(n_g, s_obs, d_trend)

    route_s1 = {"rigorous": s_fe, "generous": s_naive, "calibrated": s_band, "hedge": s_obs, "cutoff": s_cut[1000.0]}
    route_s2 = {"rigorous": d_trend, "generous": d_ratio, "calibrated": d_static, "hedge": d_25, "cutoff": d_cut[180.0]}
    route_s3 = {r: n_g for r in route_s1}
    held_o, _ = fit_s1(A, g_set=2.0 * g_g - g_n)
    s_over = {c: held_o(ci) for ci, c in enumerate(NAMES)}

    # --- figures: each step's results in the decision's words, two sentences a step ---
    keys = ["S1", "S2", "S1+S2"]
    figures = []

    def fig(fid, step, sent, gold_v, fam_v, hurried, routes, scale):
        figures.append({"id": fid, "step": step, "sentence": sent, "golden": scale * gold_v,
                        "family": [scale * v for v in fam_v],
                        "lattice": {k: scale * (hurried if step_stump[step] in k.split("+") else gold_v) for k in keys},
                        "routes": {r: scale * v for r, v in routes.items()}})
    step_stump = {"step1": "S1", "step2": "S2", "step3": "none"}
    for sent, cs in (("held_a", ("Ashby", "Dunmore")), ("held_b", ("Brennock", "Greyhaven"))):
        for c in cs:
            fig("held_" + c.lower(), "step1", sent, s_g[c], [v[c] for v in s1_forms.values()], s_naive[c],
                {r: v[c] for r, v in route_s1.items()}, 100.0)
    for sent, cs in (("days_a", ("Calloway", "Dunmore")), ("days_b", ("Brennock", "Ashby"))):
        for c in cs:
            fig("days_" + c.lower(), "step2", sent, d_g[c], [v[c] for v in s2_forms.values()], d_25[c],
                {r: v[c] for r, v in route_s2.items()}, 1.0)
    for sent, cs in (("arr_a", ("Ashby", "Calloway")), ("arr_b", ("Dunmore", "Brennock"))):
        for c in cs:
            fig("arr_" + c.lower(), "step3", sent, n_g[c], [v[c] for v in n_forms.values()], n_g[c],
                {r: v[c] for r, v in route_s3.items()}, 1.0)

    # --- stumps ---
    stumps = {
        "S1": {"axis": "against", "opens": "Dunmore",
               "said_out_loud": "judges set higher amounts for defendants whose families they hear can pay, so across "
                                "defendants a higher amount and an easier posting go together for a reason no file "
                                "records, and the cross-section understates what a lower amount does",
               "steps_left": 4, "precedents": ["L79", "L82"],
               "sides": {"over": beds(n_g, s_over, d_g)},
               "one_fact_shortcut": {"members": beds(n_g, s_proxy, d_g),
                                     "figures": {f["id"]: 100.0 * s_proxy[f["id"].split("_")[1].capitalize()]
                                                 for f in figures if f["step"] == "step1"}}},
        "S2": {"axis": "when", "opens": "Calloway",
               "said_out_loud": "days held follow the court's backlog, and 2027's backlog is not 2025's: new "
                                "judgeships drain it in two courts and an unfilled seat grows it in another",
               "steps_left": 4, "precedents": ["L61", "N28", "L63"],
               "sides": {"over": beds(n_g, s_g, d_over)},
               "one_fact_shortcut": {"members": beds(n_g, s_g, d_ratio),
                                     "figures": {f["id"]: d_ratio[f["id"].split("_")[1].capitalize()]
                                                 for f in figures if f["step"] == "step2"}}},
    }
    steps = {"step1": {"title": "each court's money-bail defendants still held 72 hours after arraignment under the "
                                "2027 schedule", "stumps": ["S1"]},
             "step2": {"title": "the days a 2027 defendant still held at 72 hours spends in jail", "stumps": ["S2"]},
             "step3": {"title": "each court's 2027 money-bail arraignments", "stumps": []}}

    # --- falsification: each judge's posting against the judge's severity, within class and court ---
    fal = falsify(A, g_g, g_n, proxy)
    falsification = {"check": "across the rotation's twenty arraignment judges, the slope of each judge's 72-hour "
                              "posting share (net of class and court) on the judge's own amount level (net of class "
                              "and risk), 2021 to 2025",
                     "observes_target": False, "truth": fal["observed"], "golden": fal["golden"],
                     "rivals": {"covariates at hand": fal["naive"], "covariates and the interview's ties score": fal["proxy"]}}
    spec = {"task": "task37", "rubric": "v6", "call": "lines", "profile": "each", "members": members,
            "stumps": stumps, "lattice": lattice, "figures": figures, "falsification": falsification,
            "run_routes": run_routes, "steps": steps}

    return dict(spec=spec, s_over=s_over, fal=fal, W=W, tru=tru, s_g=s_g, d_g=d_g, n_g=n_g, gold=gold, fam=fam, s1_forms=s1_forms, s2_forms=s2_forms,
                n_forms=n_forms, s_naive=s_naive, s_fe=s_fe, s_obs=s_obs, s_band=s_band, s_cut=s_cut,
                s_proxy=s_proxy, d_25=d_25, d_trend=d_trend, d_ratio=d_ratio, d_static=d_static,
                d_cut=d_cut, d_over=d_over, n_year=n_year, n_half=n_half, lattice=lattice, direct=direct,
                rigorous=rigorous, members=members, run_routes=run_routes, route_s1=route_s1, route_s2=route_s2,
                route_s3=route_s3, g_g=g_g, g_n=g_n, g_fe=g_fe, g_p=g_p, beds=beds, qf=qf, df=df)


def diag(R):
    print("gamma golden %.3f naive %.3f judge-fe %.3f proxy %.3f (world %.2f)" % (
        R["g_g"], R["g_n"], R["g_fe"], R["g_p"], GAMMA))
    print("queue fit:", {c: R["qf"][c] for c in NAMES}, "days fit", R["df"][0])
    hdr = "%-12s %6s %6s %6s | %5s %5s %5s %5s %5s | %5s %5s %5s %5s | %6s %6s %6s"
    print(hdr % ("court", "truth", "gold", "famrg", "s_g", "s_nv", "s_ob", "s_bd", "s_fe", "d_g", "d_25", "d_tr", "d_ra",
                 "n_g", "n_yr", "n_hf"))
    for c in NAMES:
        f = R["fam"][c]
        print("%-12s %6.1f %6.1f %6.1f | %5.3f %5.3f %5.3f %5.3f %5.3f | %5.1f %5.1f %5.1f %5.1f | %6.0f %6.0f %6.0f" % (
            c, R["tru"][c]["beds"], R["gold"][c], max(f) - min(f), R["s_g"][c], R["s_naive"][c], R["s_obs"][c],
            R["s_band"][c], R["s_fe"][c], R["d_g"][c], R["d_25"][c], R["d_trend"][c], R["d_ratio"][c], R["n_g"][c],
            R["n_year"][c], R["n_half"][c]))
    print("truth s/D/N:", {c: "%.3f/%.1f/%.0f" % (R["tru"][c]["s"], R["tru"][c]["D"], R["tru"][c]["N"]) for c in NAMES})
    print("lattice:")
    for k, v in R["lattice"].items():
        print("  %-6s %s" % (k, " ".join("%5.1f" % v[c] for c in NAMES)))
    print("  direct %s" % " ".join("%5.1f" % R["direct"][c] for c in NAMES))
    print("  rigor  %s" % " ".join("%5.1f" % R["rigorous"][c] for c in NAMES))
    for k, v in R["run_routes"].items():
        print("  %-26s %s" % (k, " ".join("%5.1f" % v[c] for c in NAMES)))


if __name__ == "__main__":
    R = main()
    diag(R)
    print("falsification:", {k: round(v, 4) for k, v in R["fal"].items()})
    print("S1 over beds:", " ".join("%5.1f" % v for v in R["spec"]["stumps"]["S1"]["sides"]["over"].values()))
    print("S2 over beds:", " ".join("%5.1f" % v for v in R["spec"]["stumps"]["S2"]["sides"]["over"].values()))
    print("S1 one-fact :", " ".join("%5.1f" % v for v in R["spec"]["stumps"]["S1"]["one_fact_shortcut"]["members"].values()))
    print("S2 one-fact :", " ".join("%5.1f" % v for v in R["spec"]["stumps"]["S2"]["one_fact_shortcut"]["members"].values()))
    sys.exit(corelib.run(R["spec"]))
