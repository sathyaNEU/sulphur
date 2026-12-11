#!/usr/bin/env python3
"""task34 architecture 3: which ONE of a credit union's five lending books gets the 2027 growth allowance.

The world (an invented Canadian prairie credit union, CAD, balance date 31 December 2026): five lending books
(residential mortgages RES, personal loans PER, commercial real estate CRE, agriculture AGR, vehicle and equipment VEH).
The growth framework files the rule: the allowance goes to the one book whose loans performing at the balance date earn
the most in 2027 after expected credit losses per dollar of the capital they need,

    RAROC_b = (m_b - PD27_b * LGD_b) / (LGD_b * u_b),

m_b the budgeted net margin (filed), PD27_b the share of the book's performing loans that default in 2027, LGD_b the
loss per dollar on default (market value at the balance date less the filed sale costs, plus the filed workout cost;
filed outright for RES, PER and VEH), and u_b the worst-year-in-a-thousand default rate on a large pool of such loans
less the long-run rate, on the book's long-run default rate (its pooled 1990-2026 record, filed definition) and the
book's own asset correlation in the one-factor convention. Three independent steps, each on its own records:

  step 1 (hard, S1, against): each book's 2027 default rate from the December early-warning trigger panel
         (2016-2026). The share of performing loans heading for default moves (personal loans up after an
         employer's September 2026 closure, vehicle loans down as the 2022-2023 dealer vintages ran off), and in 2026
         one trigger's relation to default moved too: the credit union's first skip-a-payment holiday (November and
         December 2026, every consumer loan) was taken most by members heading for default, so their instalments were
         not presented and the dishonoured-payment trigger fires far less among them. Nothing in the pack names it.
         Golden: each trigger's 2026 class rates freed in turn against the all-held fit on the 2026 sixteen-cell
         pattern counts, freed while the likelihood gain clears the information criterion, the others held at the
         labelled history's rates, the 2026 share by maximum likelihood (EM). The panel and the default record are
         one process: each December snapshot is the record's population at 1 January of the next year and its
         twelve-month defaults are the record's defaults that year, so the history's share moves with the regional
         factor. Wrong routes on both readings of the history: the history-fitted logit carries the history's share,
         and label-shift EM with every class rate held (R137's move) reads the holiday's missing dishonours as a
         lower share.
  step 2 (hard, S2, what): severity at market value for the CRE and agricultural books. The credit union's
         collateral indices are appraisal-based and heavily smoothed, each quarter a small partial move toward the
         market (log V_t = a log P_t + (1 - a) log V_{t-1}, a = 0.13); the local office market fell through 2023-2026,
         accelerating, far faster than the national one, and local farmland fell through 2025-2026 after its run-up.
         The index's own autocorrelation cannot tell smoothing from momentum (an AR(2) with exchangeable roots), so the
         textbook reverse filter over-corrects; carrying the national transaction-over-appraisal gap onto the local
         index, or a literature constant, under-corrects, because the local lag is larger than the national one.
         Golden: a identified on the national (provincial for farmland) appraisal-based and transaction-based pair,
         applied to the local index.
  step 3 (hard, S3, unit): each book's asset correlation from its annual default record 1990-2026 (loans performing
         at 1 January, defaults in the year), net of binomial sampling noise. The small books' records are small in
         their early years, so the raw dispersion of the annual rates is mostly counting noise. Golden: the
         one-factor binomial-mixture maximum likelihood (probit-normal, Gauss-Hermite). Strongest careful route: the
         Vasicek distribution fitted to the observed annual rates, which fits well and reads the noise as
         correlation.

The admission rule every step uses (the business words "as tight as the record can honestly support"): an estimator
that throws away information the record holds is refused where its sampling spread on the world's own design is
more than a third above the golden's (printed); a form that nests the golden's is admitted only when its added
parameters raise the log-likelihood by more than the 5 per cent chi-square, and where that test does not hold its size
on the world's own design (step 1, whose held class rates are themselves estimated from the history: printed) by more
than the information criterion (2 ln N for two parameters); a Bayesian form is admitted at a prior the record
overrides (its estimate stable as the prior widens), not at a default prior that moves it.

Arithmetic on the architect's world; nothing here reads a prompt or solves a task.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 2731
BOOKS = ("AGR", "CRE", "PER", "RES", "VEH")
TITLE = {"AGR": "Agriculture", "CRE": "Commercial real estate", "PER": "Personal loans",
         "RES": "Residential mortgages", "VEH": "Vehicle and equipment"}
Z999 = 3.090232306167813

# ---------------------------------------------------------------------------------------------------- numerics
_erfc = np.vectorize(math.erfc)


def Phi(x):
    return 0.5 * _erfc(-np.asarray(x, float) / math.sqrt(2.0))


def Phinv(p):
    p = np.atleast_1d(np.asarray(p, float))
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00,
         4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    out = np.empty_like(p)
    lo, hi = p < 0.02425, p > 1 - 0.02425
    mid = ~(lo | hi)
    q = np.sqrt(-2 * np.log(p[lo]))
    out[lo] = (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = np.sqrt(-2 * np.log(1 - p[hi]))
    out[hi] = -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p[mid] - 0.5
    r = q * q
    out[mid] = (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
    return out


def gh(nodes):
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    return x, w / w.sum()


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


# ============================================================================================ step 1: the triggers
TRIG = ("dishonoured payment", "over limit", "delinquent elsewhere on the bureau", "payment deferral request")
PATTERNS = np.array([[(j >> k) & 1 for k in range(4)] for j in range(16)], float)
# P(trigger at the December snapshot | the loan defaults in the next twelve months), and | it does not; stable in time
QD = {"PER": (0.46, 0.36, 0.44, 0.30), "VEH": (0.41, 0.22, 0.43, 0.34), "RES": (0.36, 0.17, 0.41, 0.37),
      "CRE": (0.31, 0.36, 0.26, 0.22), "AGR": (0.29, 0.41, 0.23, 0.27)}
QN = {"PER": (0.031, 0.052, 0.026, 0.013), "VEH": (0.023, 0.021, 0.021, 0.011), "RES": (0.006, 0.011, 0.008, 0.004),
      "CRE": (0.016, 0.031, 0.011, 0.009), "AGR": (0.021, 0.046, 0.013, 0.011)}
SNAP = list(range(2016, 2027))           # December snapshots; 2016-2025 carry their next-year outcome
NLOANS = {"PER": 9412, "VEH": 7583, "RES": 6287, "CRE": 637, "AGR": 853}   # performing at 31 December 2026
PANEL = ("PER", "VEH")                    # the consumer early-warning panel; the other books carry risk-rating PDs
GROW = {"PER": 0.025, "VEH": 0.03, "RES": 0.02, "CRE": 0.04, "AGR": 0.035}
PI_BASE = {"PER": 0.0265, "VEH": 0.0248, "RES": 0.0042, "CRE": 0.0145, "AGR": 0.0122}
PI_2026 = {"PER": 0.0715, "VEH": 0.0128, "RES": 0.0044, "CRE": 0.0150, "AGR": 0.0124}
# The November-December 2026 skip-a-payment holiday (the credit union's first, on every consumer loan): members heading
# for default took it most, so their instalments were not presented and the dishonoured-payment trigger fires less among
# them at the December 2026 snapshot (and a little less among the rest). Nothing in the pack names it.
HOLIDAY = {"trigger": 0, "D": 0.25, "N": 0.70}


def pattern_probs(q):
    q = np.asarray(q, float)
    return np.prod(np.where(PATTERNS > 0, q, 1 - q), axis=1)


def panel_n(b, y, R=None):
    """Loans performing at the book's December snapshot of year y (for the panel's books the record's count at 1 January
    y + 1, on the book's own growth path; the other books, internal only, on their trend)."""
    if R is not None and b in PANEL:
        return int(R[b]["path"][YEARS.index(y) + 1])
    return int(round(NLOANS[b] * (1 + GROW[b]) ** (SNAP.index(y) - 10)))


def world_triggers(rng, R):
    """Per book and snapshot: loans, the 16 trigger-pattern counts among loans that default within twelve months
    and among those that do not (history), and for 2026 the pattern counts only (the outcome is the forward truth).
    One process with the default record: for the panel's books, the December y snapshot is the record's population at
    1 January y + 1 and its twelve-month defaults are the record's defaults in y + 1 (drawn there, on the regional
    factor), so the panel's history share moves with the factor year by year."""
    W = {}
    for b in BOOKS:
        rows = []
        for i, y in enumerate(SNAP):
            n = panel_n(b, y, R)
            if y == 2026:
                nd = rng.binomial(n, PI_2026[b])
            elif b in PANEL:
                j = YEARS.index(y + 1)
                assert int(R[b]["n"][j]) == n
                nd = int(R[b]["d"][j])
            else:
                nd = rng.binomial(n, PI_BASE[b] * math.exp(0.06 * rng.standard_normal()))
            qd, qn = np.array(QD[b], float), np.array(QN[b], float)
            if y == 2026 and b in PANEL:
                qd[HOLIDAY["trigger"]] *= HOLIDAY["D"]
                qn[HOLIDAY["trigger"]] *= HOLIDAY["N"]
            cd = rng.multinomial(nd, pattern_probs(qd))
            cn = rng.multinomial(n - nd, pattern_probs(qn))
            rows.append({"year": y, "n": n, "nd": int(nd), "cd": cd, "cn": cn})
        W[b] = rows
    return W


def logit_fit(X, y1, y0, iters=40, ridge=1e-6):
    """Grouped logistic regression by Newton-Raphson: rows X, successes y1, failures y0."""
    beta = np.zeros(X.shape[1])
    n = y1 + y0
    for _ in range(iters):
        p = sigmoid(X @ beta)
        g = X.T @ (y1 - n * p) - ridge * beta
        H = (X * (n * p * (1 - p))[:, None]).T @ X + ridge * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        beta += step
        if np.abs(step).max() < 1e-10:
            break
    return beta


def hist_counts(rows, years):
    cd = sum(r["cd"] for r in rows if r["year"] in years)
    cn = sum(r["cn"] for r in rows if r["year"] in years)
    return cd, cn


def s1_logit(rows, years=range(2016, 2026), inter=False, drop=()):
    """The careful run's model: a per-book logit on the four triggers (and their pairwise interactions when asked),
    fitted on the labelled snapshots, applied to the 2026 patterns."""
    cd, cn = hist_counts(rows, years)
    keep = [j for j in range(4) if j not in drop]
    X = np.column_stack([np.ones(16), PATTERNS[:, keep]])
    if inter:
        X = np.column_stack([X] + [PATTERNS[:, i] * PATTERNS[:, j] for i in keep for j in keep if j > i])
    beta = logit_fit(X, cd.astype(float), cn.astype(float))
    p = sigmoid(X @ beta)
    return p


def s1_apply(rows, ppat):
    r = rows[-1]
    c26 = r["cd"] + r["cn"]
    return float((c26 * ppat).sum() / c26.sum())


def s1_em(c26, fD, fN, iters=500):
    pi = 0.05
    for _ in range(iters):
        num = pi * fD
        post = num / (num + (1 - pi) * fN)
        new = float((c26 * post).sum() / c26.sum())
        if abs(new - pi) < 1e-12:
            break
        pi = new
    return pi


def s1_invariant(rows, years=range(2016, 2026), form="ci", smooth=0.5):
    """Every class trigger rate held at the history's; the 2026 share by EM on the 2026 patterns (the label-shift
    reflex, R137): wrong here, because the holiday moved one trigger's rates within the classes."""
    cd, cn = hist_counts(rows, years)
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    if form == "ci":
        qd = (PATTERNS * cd[:, None]).sum(0) / cd.sum()
        qn = (PATTERNS * cn[:, None]).sum(0) / cn.sum()
        return s1_em(c26, pattern_probs(qd), pattern_probs(qn))
    if form == "cells":
        fD = (cd + smooth) / (cd.sum() + 16 * smooth)
        fN = (cn + smooth) / (cn.sum() + 16 * smooth)
        return s1_em(c26, fD, fN)
    raise ValueError(form)


def _held(q, keep):
    return np.prod([np.where(PATTERNS[:, j] > 0, q[j], 1 - q[j]) for j in keep], axis=0)


def s1_em_free(rows, free=(), drop=(), years=range(2016, 2026), form="ci", smooth=0.5, iters=4000):
    """EM for the 2026 share with the class trigger rates read off the labelled history, except the triggers in
    `free` (their 2026 rates within each class estimated with the share) and those in `drop` (left out). form "cells"
    takes the held triggers' joint pattern within each class from the history instead of independent rates.
    Returns the share and the 2026 log-likelihood."""
    cd, cn = hist_counts(rows, years)
    qd = (PATTERNS * cd[:, None]).sum(0) / cd.sum()
    qn = (PATTERNS * cn[:, None]).sum(0) / cn.sum()
    c26 = (rows[-1]["cd"] + rows[-1]["cn"]).astype(float)
    keep = [j for j in range(4) if j not in drop and j not in free]
    if form == "cells":
        key = (PATTERNS[:, keep] * (2 ** np.arange(len(keep)))).sum(1).astype(int)
        hd = np.bincount(key, weights=cd, minlength=2 ** len(keep)) + smooth
        hn = np.bincount(key, weights=cn, minlength=2 ** len(keep)) + smooth
        bD, bN = (hd / hd.sum())[key], (hn / hn.sum())[key]   # dropped and freed triggers summed out
    else:
        bD, bN = _held(qd, keep), _held(qn, keep)
    fd, fn = {j: qd[j] for j in free}, {j: qn[j] for j in free}
    pi = 0.05
    for it in range(iters):
        fD, fN = bD.copy(), bN.copy()
        for j in free:
            fD = fD * np.where(PATTERNS[:, j] > 0, fd[j], 1 - fd[j])
            fN = fN * np.where(PATTERNS[:, j] > 0, fn[j], 1 - fn[j])
        post = pi * fD / (pi * fD + (1 - pi) * fN)
        new = float((c26 * post).sum() / c26.sum())
        for j in free:
            fd[j] = float((c26 * post * PATTERNS[:, j]).sum() / (c26 * post).sum())
            fn[j] = float((c26 * (1 - post) * PATTERNS[:, j]).sum() / (c26 * (1 - post)).sum())
        if it > 50 and abs(new - pi) < 1e-13:
            pi = new
            break
        pi = new
    fD, fN = bD.copy(), bN.copy()
    for j in free:
        fD = fD * np.where(PATTERNS[:, j] > 0, fd[j], 1 - fd[j])
        fN = fN * np.where(PATTERNS[:, j] > 0, fn[j], 1 - fn[j])
    return pi, float((c26 * np.log(pi * fD + (1 - pi) * fN)).sum())


def s1_select(rows, years=range(2016, 2026)):
    """Which trigger's class rates did not carry into 2026: each freed in turn against the all-held fit (likelihood
    ratio, two parameters), the largest kept if it clears the 5 per cent chi-square (5.99)."""
    _, l0 = s1_em_free(rows, years=years)
    lr = [2 * (s1_em_free(rows, free=(j,), years=years)[1] - l0) for j in range(4)]
    j = int(np.argmax(lr))
    return (j if lr[j] > 5.99 else None), lr


def s1_freed(rows, years=range(2016, 2026), crit="bic"):
    """Which triggers' class rates did not carry into 2026: freed one at a time, each time the trigger whose freeing
    raises the 2026 likelihood most, while that gain clears the threshold, at most two. The golden's threshold is the
    information criterion on the 2026 counts (two parameters, 2 ln N); "lr5" is the 5 per cent chi-square (5.99), which
    treats the history's class rates as exact and so frees a trigger that did not move far more often than one time in
    twenty on this record (size_s1 prints it); the admission rule refuses it."""
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    thr = 2 * math.log(float(c26.sum())) if crit == "bic" else 5.99
    free, (_, ll) = [], s1_em_free(rows, years=years)
    while len(free) < 2:
        gains = [(2 * (s1_em_free(rows, free=tuple(free + [j]), years=years)[1] - ll), j) for j in range(4) if j not in free]
        g, j = max(gains)
        if g <= thr:
            break
        free.append(j)
        ll = s1_em_free(rows, free=tuple(free), years=years)[1]
    return tuple(free)


def s1_stepwise5(rows, years=range(2016, 2026)):
    """Triggers freed in turn while the 5 per cent chi-square rejects holding them (refused by the admission rule)."""
    return s1_em_free(rows, free=s1_freed(rows, years, "lr5"), years=years)[0]


def s1_golden(rows, years=range(2016, 2026), form="ci", smooth=0.5):
    """The golden: the triggers whose class rates moved found on the 2026 patterns (freed in turn while the likelihood
    gain clears the information criterion), their 2026 rates freed, the rest held at the history's, the 2026 share by
    maximum likelihood (EM)."""
    return s1_em_free(rows, free=s1_freed(rows, years), years=years, form=form, smooth=smooth)[0]


def s1_single(rows, years=range(2016, 2026)):
    """Only the first test's trigger freed (the one whose freeing gains most), the other three held."""
    j, _ = s1_select(rows, years)
    return s1_em_free(rows, free=(() if j is None else (j,)), years=years)[0]


def s1_drop(rows, years=range(2016, 2026), form="ci", smooth=0.5):
    """The moved trigger left out; the share by EM on the other three."""
    j, _ = s1_select(rows, years)
    return s1_em_free(rows, drop=(() if j is None else (j,)), years=years, form=form, smooth=smooth)[0]


def s1_scale(rows, years=range(2016, 2026)):
    """Proportional scaling: the history's default rate times the 2026 any-trigger share over the history's."""
    cd, cn = hist_counts(rows, years)
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    sel = PATTERNS.sum(1) >= 1
    h = (cd + cn)
    return float(cd.sum() / h.sum() * (c26[sel].sum() / c26.sum()) / (h[sel].sum() / h.sum()))


def s1_consensus(rows, years=range(2016, 2026)):
    """The one-fact shortcut once told that one trigger moved: the single-trigger corrections, the one furthest from
    the rest dropped, the other three averaged."""
    r = np.array([s1_rogan(rows, j, years) for j in range(4)])
    far = int(np.argmax(np.abs(r - np.median(r))))
    return float(np.delete(r, far).mean())


def held_two_plus(rows, pi, years=range(2016, 2026)):
    """The step 1 falsification statistic: the share of 2026 loans with two or more of the three triggers whose class
    rates carried (the moved one left out), implied by a 2026 share through the history's class rates."""
    j, _ = s1_select(rows, years)
    keep = [k for k in range(4) if k != j]
    cd, cn = hist_counts(rows, years)
    sel = PATTERNS[:, keep].sum(1) >= 2
    return float(pi * cd[sel].sum() / cd.sum() + (1 - pi) * cn[sel].sum() / cn.sum())


def s1_saerens(rows, inter=False, years=range(2016, 2026), drop=()):
    """The logit's posteriors re-weighted to the new share and iterated (prior-shift EM on the classifier)."""
    p = s1_logit(rows, years, inter, drop=drop)
    cd, cn = hist_counts(rows, years)
    pi0 = cd.sum() / (cd.sum() + cn.sum())
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    pi = pi0
    for _ in range(500):
        w1, w0 = pi / pi0, (1 - pi) / (1 - pi0)
        post = w1 * p / (w1 * p + w0 * (1 - p))
        new = float((c26 * post).sum() / c26.sum())
        if abs(new - pi) < 1e-12:
            break
        pi = new
    return pi


def s1_rogan(rows, which="any", years=range(2016, 2026)):
    cd, cn = hist_counts(rows, years)
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    if which == "any":
        sel = PATTERNS.sum(1) >= 1
    elif which == "two":
        sel = PATTERNS.sum(1) >= 2
    else:
        sel = PATTERNS[:, which] > 0
    se, fp = cd[sel].sum() / cd.sum(), cn[sel].sum() / cn.sum()
    s = c26[sel].sum() / c26.sum()
    return float((s - fp) / (se - fp))


def s1_lsq(rows, years=range(2016, 2026)):
    """The share that best reproduces the 2026 pattern frequencies (least squares on the 16 cells)."""
    cd, cn = hist_counts(rows, years)
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    fD, fN = cd / cd.sum(), cn / cn.sum()
    f = c26 / c26.sum()
    dv = fD - fN
    return float(((f - fN) * dv).sum() / (dv * dv).sum())


def s1_cutoff(rows, cut, years=range(2016, 2026)):
    """A cut instead of a model: the historical default rate of loans at or above the cut (and below it) carried to
    2026's counts."""
    cd, cn = hist_counts(rows, years)
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    sel = PATTERNS.sum(1) >= cut
    pa = cd[sel].sum() / (cd[sel].sum() + cn[sel].sum())
    pb = cd[~sel].sum() / (cd[~sel].sum() + cn[~sel].sum())
    return float((c26[sel].sum() * pa + c26[~sel].sum() * pb) / c26.sum())


def s1_share_route(rows, years=range(2016, 2026)):
    """The generous run: the logit with each snapshot's own intercept, the intercepts regressed on the snapshot's
    any-trigger share and carried to 2026's share."""
    cd_all, cn_all = hist_counts(rows, years)
    X = np.column_stack([np.ones(16), PATTERNS])
    beta = logit_fit(X, cd_all.astype(float), cn_all.astype(float))
    offs, shares = [], []
    for r in rows:
        if r["year"] not in years:
            continue
        lo, hi = -10.0, 10.0
        c = r["cd"] + r["cn"]
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if (c * sigmoid(X @ beta + mid)).sum() < r["nd"]:
                lo = mid
            else:
                hi = mid
        offs.append(0.5 * (lo + hi))
        shares.append(c[PATTERNS.sum(1) >= 1].sum() / c.sum())
    offs, shares = np.array(offs), np.array(shares)
    A = np.column_stack([np.ones_like(shares), shares])
    k = np.linalg.lstsq(A, offs, rcond=None)[0]
    c26 = rows[-1]["cd"] + rows[-1]["cn"]
    s26 = c26[PATTERNS.sum(1) >= 1].sum() / c26.sum()
    off26 = k[0] + k[1] * s26
    return float((c26 * sigmoid(X @ beta + off26)).sum() / c26.sum())


def s1_calibrated(rows):
    """The calibrated run: the logit's intercept moved so the 2025 snapshot reproduces 2026's realized defaults."""
    p = s1_logit(rows)
    r = rows[-2]
    c = r["cd"] + r["cn"]
    lo, hi = -10.0, 10.0
    lp = np.log(p / (1 - p))
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if (c * sigmoid(lp + mid)).sum() < r["nd"]:
            lo = mid
        else:
            hi = mid
    return s1_apply(rows, sigmoid(lp + 0.5 * (lo + hi)))


def two_plus_check(rows, pi, years=range(2016, 2026)):
    """The falsification statistic: the share of 2026 loans with two or more triggers implied by a prevalence through
    the history's class-conditional rates."""
    cd, cn = hist_counts(rows, years)
    sel = PATTERNS.sum(1) >= 2
    return float(pi * cd[sel].sum() / cd.sum() + (1 - pi) * cn[sel].sum() / cn.sum())


# ======================================================================================== step 2: the collateral
Q0 = 2006
NQ = 84                                   # 2006Q1 .. 2026Q4
A_CRE, A_FARM = 0.13, 0.22                # appraisal smoothing (share of the market move taken each quarter)
NAT_OFFICE = 0.25                         # the national office market's 2023-2026 fall as a share of the local one
APPR_NOISE = 0.0005                       # appraisal index noise per quarter (log)
LIT_A = 0.25                              # a smoothing constant a run takes from the literature
PHI = {"office": 0.50, "retail": 0.50, "industrial": 0.50, "farm": 0.70}   # momentum in true quarterly returns
SALE = {"CRE": 0.06, "AGR": 0.05}         # filed sale costs
WORKOUT = 0.06                            # filed workout cost on every default, a share of the balance


def qidx(year, q=1):
    return (year - Q0) * 4 + (q - 1)


def trend(kind):
    g = np.zeros(NQ)
    for t in range(NQ):
        y = Q0 + t // 4
        if kind.endswith("office"):
            g[t] = {2006: 0.010, 2007: 0.010, 2008: 0.004, 2009: -0.020}.get(y, 0.008 if y <= 2019 else 0.0)
            if y == 2020:
                g[t] = -0.010
            if y >= 2023:
                local = {2023: -0.014, 2024: -0.022, 2025: -0.032, 2026: -0.045}[y]
                g[t] = local if kind.startswith("loc") else NAT_OFFICE * local
        elif kind.endswith("retail"):
            g[t] = 0.007 if y <= 2019 else (-0.008 if y == 2020 else 0.002)
            if y >= 2023:
                g[t] = -0.007 if kind.startswith("loc") else -0.003
        elif kind.endswith("industrial"):
            g[t] = 0.008 if y <= 2019 else 0.012
            if y >= 2023:
                g[t] = 0.006 if kind.startswith("loc") else 0.009
        elif kind.endswith("farm"):
            g[t] = 0.011 if y <= 2020 else 0.026
            if y >= 2025:
                g[t] = {2025: -0.016, 2026: -0.034}[y] if kind.startswith("loc") else -0.008
    return g


def world_values(rng):
    """True log values (momentum around each market's trend), the appraisal-based series, the transaction series."""
    V = {}
    for kind in ("office", "retail", "industrial", "farm"):
        for where in ("nat", "loc"):
            k = where + "_" + kind
            tr = trend(k)
            g = np.zeros(NQ)
            dev = 0.0
            sig = 0.005 if kind != "farm" else 0.004
            for t in range(NQ):
                dev = PHI[kind] * dev + sig * rng.standard_normal()
                g[t] = tr[t] + dev
            x = np.cumsum(g)
            a = A_FARM if kind == "farm" else A_CRE
            v = np.zeros(NQ)
            v[0] = x[0] - 0.02
            for t in range(1, NQ):
                v[t] = a * x[t] + (1 - a) * v[t - 1] + APPR_NOISE * rng.standard_normal()
            txn = x + 0.010 * rng.standard_normal(NQ)
            V[k] = {"true": x, "appr": v, "txn": txn}
    return V


def world_collateral(rng, V):
    """CRE and agricultural loans: type, the quarter of the last full appraisal, its value, the balance at 2026Q4."""
    L = {}
    T = NQ - 1
    # CRE: office, retail, industrial; full appraisal at origination or five-year renewal
    n = NLOANS["CRE"]
    kinds = rng.choice(["office", "retail", "industrial"], size=n, p=[0.48, 0.26, 0.26])
    s = rng.integers(qidx(2017), T + 1, size=n)
    s = np.where(rng.random(n) < 0.55, rng.integers(qidx(2021, 3), qidx(2024, 4) + 1, size=n), s)
    ltv = rng.uniform(0.60, 0.80, size=n)
    amort = np.exp(-0.012 * (T - s) / 4.0)
    size = np.exp(rng.normal(14.6, 0.7, size=n))
    A = np.array([size[i] * math.exp(V["loc_" + kinds[i]]["true"][s[i]] + 0.04 * rng.standard_normal())
                  for i in range(n)])
    L["CRE"] = {"kind": kinds, "s": s, "A": A, "B": ltv * A * amort}
    # AGR: farmland, many re-appraised at the 2022-2024 peak at renewal
    n = NLOANS["AGR"]
    s = rng.integers(qidx(2015), T + 1, size=n)
    s = np.where(rng.random(n) < 0.55, rng.integers(qidx(2022), qidx(2024, 4) + 1, size=n), s)
    ltv = np.clip(rng.beta(5.5, 2.6, size=n) * 0.98, 0.25, 0.88)
    amort = np.exp(-0.025 * (T - s) / 4.0)
    size = np.exp(rng.normal(13.3, 0.8, size=n))
    A = size * np.exp(V["loc_farm"]["true"][s] + 0.05 * rng.standard_normal(n))
    L["AGR"] = {"kind": np.array(["farm"] * n), "s": s, "A": A, "B": ltv * A * amort}
    return L


def ols_a(v, x):
    """a from an appraisal series and the matching market series: v_t - v_{t-1} = a (x_t - v_{t-1})."""
    dv = v[1:] - v[:-1]
    gap = x[1:] - v[:-1]
    return float((dv * gap).sum() / (gap * gap).sum())


def desmooth(v, a):
    x = np.empty_like(v)
    x[0] = v[0]
    x[1:] = (v[1:] - (1 - a) * v[:-1]) / a
    return x


def ar1_a(v, years_from=2006):
    """The textbook reverse filter: the appraisal returns' first-order autocorrelation read as the smoothing."""
    r = np.diff(v)[qidx(years_from):]
    r = r - r.mean()
    rho1 = float((r[1:] * r[:-1]).sum() / (r * r).sum())
    return 1.0 - rho1


def severity(L, b, index_of):
    """Balance-weighted loss per dollar on default: the shortfall of the balance over the market value at the
    balance date net of sale costs, plus the workout cost."""
    d = L[b]
    T = NQ - 1
    mv = np.array([d["A"][i] * math.exp(index_of(d["kind"][i])[T] - index_of(d["kind"][i])[d["s"][i]])
                   for i in range(len(d["A"]))])
    short = np.maximum(0.0, d["B"] - (1 - SALE[b]) * mv)
    return float(short.sum() / d["B"].sum()) + WORKOUT


def s2_a_pair(V, kinds, form="levels", start=2006):
    """a identified on the national (provincial) appraisal-based and transaction-based pair, pooled over kinds."""
    num = den = 0.0
    for k in kinds:
        v, x = V["nat_" + k]["appr"], V["nat_" + k]["txn"]
        if form == "smooth2":
            x = np.concatenate([[x[0]], 0.5 * (x[1:] + x[:-1])])
        i0 = qidx(start)
        v, x = v[i0:], x[i0:]
        dv, gap = v[1:] - v[:-1], x[1:] - v[:-1]
        num += (dv * gap).sum()
        den += (gap * gap).sum()
    return num / den


def s2_routes(V, L, a_cre, a_farm, mode):
    """Severity for CRE and AGR with each kind's local market index from one route."""
    def idx(kind):
        return local_index(V, kind, mode, a_farm if kind == "farm" else a_cre)
    return {b: severity(L, b, idx) for b in ("CRE", "AGR")}


def local_index(V, kind, mode, a=None):
    """The local market index on one route. gap: the national transaction-over-appraisal gap carried onto the local
    appraisal index quarter by quarter; gap4: the same gap averaged over four quarters; lit: the textbook reverse
    filter at the literature's constant; persector: each sector's own national-pair smoothing."""
    loc, nat = V["loc_" + kind], V["nat_" + kind]
    if mode == "face":
        return loc["appr"]
    if mode == "national":
        return nat["txn"]
    if mode == "truth":
        return loc["true"]
    if mode == "gap":
        return loc["appr"] + (nat["txn"] - nat["appr"])
    if mode == "gap4":
        return loc["appr"] + np.convolve(nat["txn"] - nat["appr"], np.ones(4) / 4, mode="same")
    if mode == "lit":
        return desmooth(loc["appr"], LIT_A)
    if mode == "persector":
        return desmooth(loc["appr"], s2_a_pair(V, (kind,)))
    return desmooth(loc["appr"], a)


def office_change(V, a, mode):
    """The local office market's move from 2022Q4 to 2026Q4, on a route."""
    x = local_index(V, "office", mode, a)
    return float(math.exp(x[NQ - 1] - x[qidx(2022, 4)]) - 1)


# ===================================================================================== step 3: the default record
YEARS = list(range(1990, 2027))
REC = {  # 1 January counts in the first and last year (the growth path's anchors), long-run rate, asset correlation
    "AGR": (117, 907, 0.0130, 0.035), "CRE": (36, 633, 0.0150, 0.050),
    "PER": (2486, 9412, 0.0265, 0.035), "RES": (1793, 6248, 0.0042, 0.110), "VEH": (1214, 7583, 0.0245, 0.050)}


def cond_p(k, rho, z):
    return Phi((k - math.sqrt(rho) * z) / math.sqrt(1 - rho))


def phi2(k, rho, nodes=80):
    x, w = gh(nodes)
    return float((w * cond_p(k, rho, x) ** 2).sum())


def rho_from_var(p, v):
    """The asset correlation whose one-factor default-rate variance at long-run rate p is v."""
    k = float(Phinv(p)[0])
    lo, hi = 1e-7, 0.95
    if phi2(k, lo) - p * p >= v:
        return lo
    for _ in range(70):
        m = 0.5 * (lo + hi)
        if phi2(k, m) - p * p < v:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def u_of(pd, rho):
    return float(np.ravel(Phi((Phinv(pd)[0] + math.sqrt(rho) * Z999) / math.sqrt(1 - rho)))[0]) - pd


# Each book's count of performing loans grows along its own path: log growth about the book's trend with a year-to-year
# sd of GROWTH_SD, less the region's dips (2009; the 2015-2016 farm and energy downturn; 2020), pinned to the anchors
# (REC's first year and last year; for the panel's books the December 2026 snapshot, NLOANS).
GROWTH_SD = 0.035
DIPS = {2009: {"AGR": 0.03, "CRE": 0.06, "PER": 0.05, "RES": 0.04, "VEH": 0.07},
        2015: {"AGR": 0.05, "CRE": 0.04, "VEH": 0.05},
        2016: {"AGR": 0.06, "CRE": 0.05, "VEH": 0.03},
        2020: {"CRE": 0.04, "PER": 0.07, "RES": 0.01, "VEH": 0.06}}


def book_path(rng, b):
    """Loans performing at 1 January of each record year (and, for the panel's books, at 1 January 2027: the
    December 2026 snapshot), drawn on the record's own stream and bridged onto the anchors."""
    n0, n1 = REC[b][0], REC[b][1]
    yrs = YEARS + ([YEARS[-1] + 1] if b in PANEL else [])
    last = NLOANS[b] if b in PANEL else n1
    k = len(yrs) - 1
    g = GROWTH_SD * rng.standard_normal(k) - np.array([DIPS.get(y, {}).get(b, 0.0) for y in yrs[:-1]])
    lg = math.log(n0) + np.concatenate([[0.0], np.cumsum(g)])
    lg += np.arange(k + 1) / k * (math.log(last) - lg[-1])
    return np.round(np.exp(lg)).astype(int)


def world_record(rng):
    """Loans performing at 1 January and defaults in the year, per book, on one regional factor. The counts follow each
    book's growth path (book_path, on a stream spawned from the record's); for the panel's books the 1 January counts
    from 2017 are the December snapshots' (one population, two systems)."""
    rg = rng.spawn(1)[0]
    z = rng.standard_normal(len(YEARS))     # one regional factor; each book loads on it with its own correlation
    R = {}
    for b in BOOKS:
        n0, n1, pd, rho = REC[b]
        path = book_path(rg, b)
        n = path[:len(YEARS)]
        e = rng.standard_normal(len(YEARS))
        zb = 0.55 * z + math.sqrt(1 - 0.55 ** 2) * e
        p = cond_p(float(Phinv(pd)[0]), rho, zb)
        d = rng.binomial(n, p)
        R[b] = {"n": n, "d": d, "p": p, "path": path}
    return R


def _cdf(link, eta):
    if link == "probit":
        return Phi(eta)
    if link == "logit":
        return sigmoid(eta)
    return 1 - np.exp(-np.exp(eta))                 # complementary log-log


def _inv(link, p):
    if link == "probit":
        return Phinv(p)
    if link == "logit":
        return np.log(p / (1 - p))
    return np.log(-np.log(1 - p))


def _ll_mix(n, d, a, s, link, x, w):
    """The binomial-mixture log-likelihood, each year's integral over the factor by adaptive Gauss-Hermite
    quadrature centred on that year's mode (fixed nodes cannot resolve a year of several thousand loans)."""
    n = np.asarray(n, float)
    d = np.asarray(d, float)

    def g(z):
        P = np.clip(_cdf(link, a + s * z), 1e-300, 1 - 1e-16)
        return d * np.log(P) + (n - d) * np.log1p(-P) - 0.5 * z * z
    z = (_inv(link, np.clip((d + 0.5) / (n + 1.0), 1e-9, 1 - 1e-9)) - a) / s
    z = np.clip(z, -8, 8)
    h = 1e-3
    for _ in range(8):
        g0, gp, gm = g(z), g(z + h), g(z - h)
        d1 = (gp - gm) / (2 * h)
        d2 = (gp - 2 * g0 + gm) / (h * h)
        d2 = np.where(d2 < -1e-8, d2, -1.0)
        z = np.clip(z - d1 / d2, -8, 8)
    g0, gp, gm = g(z), g(z + h), g(z - h)
    d2 = (gp - 2 * g0 + gm) / (h * h)
    tau = 1.0 / np.sqrt(np.maximum(-d2, 1e-8))
    Z = z[:, None] + tau[:, None] * x[None, :]
    P = np.clip(_cdf(link, a + s * Z), 1e-300, 1 - 1e-16)
    lt = (d[:, None] * np.log(P) + (n - d)[:, None] * np.log1p(-P) - 0.5 * (Z * Z - x[None, :] ** 2)
          + np.log(w)[None, :] + np.log(tau)[:, None])
    m = lt.max(1, keepdims=True)
    return float((m[:, 0] + np.log(np.exp(lt - m).sum(1))).sum())


def _nelder_mead(f, x0, step, iters=300, tol=1e-10):
    pts = [np.array(x0, float)]
    for i in range(len(x0)):
        e = np.array(x0, float)
        e[i] += step[i]
        pts.append(e)
    vals = [f(p) for p in pts]
    for _ in range(iters):
        order = np.argsort(vals)
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        if abs(vals[-1] - vals[0]) < tol:
            break
        c = np.mean(pts[:-1], axis=0)
        xr = c + (c - pts[-1])
        fr = f(xr)
        if fr < vals[0]:
            xe = c + 2 * (c - pts[-1])
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = c + 0.5 * (pts[-1] - c)
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0] + 0.5 * (p - pts[0]) for p in pts]
                vals = [f(p) for p in pts]
    i = int(np.argmin(vals))
    return pts[i], vals[i]


def mle_mix(n, d, link="probit", nodes=20):
    x, w = gh(nodes)
    pbar = d.sum() / n.sum()
    a0 = float(_inv(link, np.array([pbar]))[0])
    best = None
    for s0 in (0.1, 0.25, 0.5):
        f = lambda v: 1e12 if v[1] <= 1e-4 else -_ll_mix(n, d, v[0], v[1], link, x, w)
        xo, fo = _nelder_mead(f, [a0 - 0.5 * s0 * s0, s0], [0.1, 0.05])
        if best is None or fo < best[1]:
            best = (xo, fo)
    (a, s), fo = best
    return float(a), float(abs(s)), -fo


def mixed_rho(n, d, link="probit", nodes=20):
    """The asset correlation of a binomial-mixture fit: the probit-normal one directly (rho = s^2 / (1 + s^2)), the
    others through the variance of the fitted default-probability distribution at its mean."""
    a, s, _ = mle_mix(n, d, link, nodes)
    if link == "probit":
        return s * s / (1 + s * s)
    x, w = gh(80)
    P = sigmoid(a + s * x) if link == "logit" else 1 - np.exp(-np.exp(a + s * x))
    mp = float((w * P).sum())
    return rho_from_var(mp, float((w * (P - mp) ** 2).sum()))


def betabin_rho(n, d):
    pbar = d.sum() / n.sum()
    lg = np.vectorize(math.lgamma)

    def ll(mu, th):
        a, b = mu / th, (1 - mu) / th
        return float((lg(d + a) + lg(n - d + b) - lg(n + a + b) - math.lgamma(a) - math.lgamma(b)
                      + math.lgamma(a + b)).sum())
    best = None
    for th in np.geomspace(1e-5, 0.3, 90):
        for mu in pbar * np.linspace(0.85, 1.15, 13):
            v = ll(mu, th)
            if best is None or v > best[0]:
                best = (v, mu, th)
    _, mu, th = best
    for f in (1.05, 1.01, 1.002):
        for _ in range(60):
            imp = False
            for m2, t2 in ((mu * f, th), (mu / f, th), (mu, th * f), (mu, th / f)):
                v = ll(m2, t2)
                if v > best[0]:
                    best, mu, th, imp = (v, m2, t2), m2, t2, True
            if not imp:
                break
    corr = th / (1 + th)
    return rho_from_var(mu, corr * mu * (1 - mu))


def mom_rho(n, d, net=True, weighted=True):
    dr = d / n
    pbar = d.sum() / n.sum()
    if weighted:
        w = n / n.sum()
        v = float((w * (dr - pbar) ** 2).sum())
        if net:
            v -= float((w * pbar * (1 - pbar) / n).sum())
        return rho_from_var(pbar, max(v, 1e-10))
    v = float(dr.var(ddof=1))
    if net:
        v -= float(np.mean(dr.mean() * (1 - dr.mean()) / n))
    return rho_from_var(float(dr.mean()), max(v, 1e-10))


def vasicek_rates(n, d):
    """The Vasicek distribution fitted to the observed annual rates (a zero year floored at half a default)."""
    dr = np.clip(d / n, 0.5 / n, 1)
    y = Phinv(dr)
    s2 = float(y.var())
    return s2 / (1 + s2)


def default_corr(n, d):
    """Default correlation (of the default indicators) read as the asset correlation: the recorded wrong reading."""
    a, s, _ = mle_mix(n, d)
    x, w = gh(80)
    P = Phi(a + s * x)
    mp = float((w * P).sum())
    return float((w * (P - mp) ** 2).sum()) / (mp * (1 - mp))


def mixed_rho_fixed_mean(n, d, nodes=40):
    """The probit-normal mixture with its mean held at the pooled long-run rate the policy files."""
    x, w = gh(nodes)
    pbar = d.sum() / n.sum()
    k = float(Phinv(pbar)[0])
    best = None
    for rho in np.geomspace(1e-4, 0.5, 240):
        a = k / math.sqrt(1 - rho)
        s = math.sqrt(rho / (1 - rho))
        v = _ll_mix(n, d, a, s, "probit", x, w)
        if best is None or v > best[0]:
            best = (v, rho)
    return best[1]


def mom_rho_mle_mean(n, d):
    a, s, _ = mle_mix(n, d)
    x, w = gh(80)
    mp = float((w * Phi(a + s * x)).sum())
    wt = n / n.sum()
    v = float((wt * (d / n - mp) ** 2).sum()) - float((wt * mp * (1 - mp) / n).sum())
    return rho_from_var(mp, max(v, 1e-10))


def mc_rho(n, d, draws=600, seed=97):
    """The same likelihood integrated by importance sampling (Monte Carlo draws about each year's mode)."""
    z = np.random.default_rng(seed).standard_normal(draws)
    w = np.full(draws, 1.0 / draws)
    a0, s0, _ = mle_mix(n, d, "probit", 20)
    f = lambda v: 1e12 if v[1] <= 1e-4 else -_ll_mix(n, d, v[0], v[1], "probit", z, w)
    (a, s), _ = _nelder_mead(f, [a0, s0], [0.02, 0.02])
    return s * s / (1 + s * s)


S3_FORMS = ("probit-normal ML, 20 adaptive nodes (golden)", "probit-normal ML, 10 nodes", "probit-normal ML, 40 nodes",
            "probit-normal ML, mean held at the pooled rate", "probit-normal ML, Monte Carlo integration",
            "logit-normal ML, mapped by variance", "cloglog-normal ML, mapped by variance", "beta-binomial ML, mapped",
            "probit-normal ML, Laplace approximation (one adaptive node)", "moments net of binomial noise, loan-weighted",
            "moments net of binomial noise, at the ML mean",
            "logit-normal variational Bayes, flat prior on the year effect's scale")


def vb_rho(n, d, vcp_p=10.0):
    """The logit-normal year effect fitted by variational Bayes on the loan-year rows (statsmodels'
    BinomialBayesMixedGLM, prior scale vcp_p on the log standard deviation), mapped to the asset correlation by the
    variance of the default rate it implies."""
    import warnings
    import pandas as pd
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    y = np.concatenate([np.r_[np.ones(int(dd)), np.zeros(int(nn - dd))] for nn, dd in zip(n, d)])
    yr = np.concatenate([np.full(int(nn), i) for i, nn in enumerate(n)])
    df = pd.DataFrame({"y": y, "year": yr})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = BinomialBayesMixedGLM.from_formula("y ~ 1", {"year": "0 + C(year)"}, df, vcp_p=vcp_p)
        r = m.fit_vb()
    a, s = float(r.fe_mean[0]), float(np.exp(r.vcp_mean[0]))
    x, w = gh(80)
    P = sigmoid(a + s * x)
    mp = float((w * P).sum())
    return rho_from_var(mp, float((w * (P - mp) ** 2).sum()))


def s3_family(n, d):
    return [mixed_rho(n, d, nodes=20), mixed_rho(n, d, nodes=10), mixed_rho(n, d, nodes=40),
            mixed_rho_fixed_mean(n, d), mc_rho(n, d), mixed_rho(n, d, "logit"), mixed_rho(n, d, "cloglog"),
            betabin_rho(n, d), mixed_rho(n, d, nodes=1), mom_rho(n, d), mom_rho_mle_mean(n, d), vb_rho(n, d)]


def lr_pd(R, b):
    return float(R[b]["d"].sum() / R[b]["n"].sum())


# ================================================================================================= the decision
LGD_FILED = {"RES": 0.16, "PER": 0.72, "VEH": 0.46}


def raroc(m, pd27, lgd, u):
    return (m - pd27 * lgd) / (lgd * u)


def place_margins(pd27, lgd, u, target):
    """The budgeted net margins (filed per book), placed once so each book's golden RAROC sits at its target."""
    return {b: round(target[b] * lgd[b] * u[b] + pd27[b] * lgd[b], 6) for b in BOOKS}


def core(seed=SEED):
    rng = np.random.default_rng(seed)
    R = world_record(np.random.default_rng(seed + 4))
    TW = world_triggers(np.random.default_rng(seed + 1), R)
    V = world_values(np.random.default_rng(seed + 2))
    L = world_collateral(np.random.default_rng(seed + 3), V)
    del rng

    # ---- step 1 figures per book on each route
    s1 = {}
    for b in BOOKS:
        rows = TW[b]
        p = s1_logit(rows)
        s1[b] = {
            "truth": rows[-1]["nd"] / rows[-1]["n"],
            "golden": s1_golden(rows),
            "inv": s1_invariant(rows),
            "drop": s1_drop(rows),
            "scale": s1_scale(rows),
            "consensus": s1_consensus(rows),
            "stepwise5": s1_stepwise5(rows),
            "logit": s1_apply(rows, p),
            "logit_int": s1_apply(rows, s1_logit(rows, inter=True)),
            "share": s1_share_route(rows),
            "calibrated": s1_calibrated(rows),
            "own2026": rows[-2]["nd"] / rows[-2]["n"],
            "cut1": s1_cutoff(rows, 1), "cut2": s1_cutoff(rows, 2), "cut3": s1_cutoff(rows, 3),
            "rogan_any": s1_rogan(rows, "any"),
            "oot": None,
        }
        # out-of-time check of the logit: fitted 2016-2024, its 2025 snapshot's predicted against realized
        p24 = s1_logit(rows, years=range(2016, 2025))
        r25 = rows[-2]
        c25 = r25["cd"] + r25["cn"]
        s1[b]["oot"] = (float((c25 * p24).sum()), r25["nd"])
        jm, _ = s1_select(rows)
        fam = [s1_golden(rows, form="cells"), s1_golden(rows, form="cells", smooth=0.1),
               s1_golden(rows, years=range(2019, 2026)), s1_golden(rows, years=range(2016, 2025)),
               s1_golden(rows, years=range(2021, 2026)), s1_drop(rows), s1_drop(rows, form="cells"),
               s1_saerens(rows, drop=(jm,)), s1_saerens(rows, inter=True, drop=(jm,)),
               s1_golden(rows, form="cells", years=range(2019, 2026)), s1_single(rows),
               s1_drop(rows, years=range(2019, 2026))]
        s1[b]["family"] = fam
        s1[b]["rogan_single"] = [s1_rogan(rows, k) for k in range(4)]
        s1[b]["moved"], s1[b]["lr"] = s1_select(rows)

    # ---- step 2: a on each pair, the local severities on each route
    a_cre = s2_a_pair(V, ("office", "retail", "industrial"))
    a_farm = s2_a_pair(V, ("farm",))
    a_cre_ar1 = float(np.mean([ar1_a(V["loc_" + k]["appr"]) for k in ("office", "retail", "industrial")]))
    a_farm_ar1 = ar1_a(V["loc_farm"]["appr"])
    sev = {
        "golden": s2_routes(V, L, a_cre, a_farm, "desmooth"),
        "truth": s2_routes(V, L, None, None, "truth"),
        "face": s2_routes(V, L, None, None, "face"),
        "national": s2_routes(V, L, None, None, "national"),
        "ar1": s2_routes(V, L, a_cre_ar1, a_farm_ar1, "desmooth"),
        "gap": s2_routes(V, L, None, None, "gap"),
        "gap4": s2_routes(V, L, None, None, "gap4"),
        "lit": s2_routes(V, L, None, None, "lit"),
        "persector": s2_routes(V, L, None, None, "persector"),
    }
    s2fam_a = [
        (s2_a_pair(V, ("office", "retail", "industrial"), "smooth2"), s2_a_pair(V, ("farm",), "smooth2")),
        (s2_a_pair(V, ("office", "retail", "industrial"), start=2010), s2_a_pair(V, ("farm",), start=2010)),
        (s2_a_pair(V, ("office", "retail", "industrial"), start=2014), s2_a_pair(V, ("farm",), start=2014)),
        (s2_a_pair(V, ("office",)), a_farm), (s2_a_pair(V, ("retail",)), a_farm),
        (s2_a_pair(V, ("industrial",)), a_farm), (s2_a_pair(V, ("office", "retail")), a_farm),
        (a_cre, s2_a_pair(V, ("farm",), start=2010)),
        (s2_a_pair(V, ("office", "industrial")), s2_a_pair(V, ("farm",), "smooth2")),
        (s2_a_pair(V, ("retail", "industrial")), s2_a_pair(V, ("farm",), start=2014)),
        (s2_a_pair(V, ("office", "retail", "industrial"), start=2018), s2_a_pair(V, ("farm",), start=2018)),
        (s2_a_pair(V, ("office", "retail", "industrial"), "smooth2", 2010), s2_a_pair(V, ("farm",), "smooth2", 2010)),
    ]
    sev["family"] = [s2_routes(V, L, ac, af, "desmooth") for ac, af in s2fam_a[:-1]] + [sev["persector"]]
    sev_cut = {y: s2_cutoff(V, L, y) for y in (2022, 2023, 2024)}
    office = {"golden": office_change(V, a_cre, "desmooth"), "truth": office_change(V, None, "truth"),
              "face": office_change(V, None, "face"), "national": office_change(V, None, "national"),
              "ar1": office_change(V, a_cre_ar1, "desmooth"),
              "gap": office_change(V, None, "gap"), "gap4": office_change(V, None, "gap4"),
              "lit": office_change(V, None, "lit"), "persector": office_change(V, None, "persector"),
              "family": [office_change(V, ac, "desmooth") for ac, _ in s2fam_a[:-1]] + [office_change(V, None, "persector")]}

    # ---- step 3: each book's asset correlation on each route
    s3 = {}
    for b in BOOKS:
        n, d = R[b]["n"], R[b]["d"]
        g = mixed_rho(n, d)
        s3[b] = {
            "truth": REC[b][3], "golden": g, "pd": lr_pd(R, b),
            "raw": mom_rho(n, d, net=False, weighted=False),
            "raw_w": mom_rho(n, d, net=False, weighted=True),
            "vasicek": vasicek_rates(n, d),
            "defcorr": default_corr(n, d),
            "net_unw": mom_rho(n, d, net=True, weighted=False),
            "family": s3_family(n, d),
            "cut": {c: mom_rho(n[n >= c], d[n >= c], net=False, weighted=False) for c in (100, 200, 300)},
            "vb_default": vb_rho(n, d, 1.0) if b in ("AGR", "CRE") else None,
        }

    for b in BOOKS:
        s3[b]["generous"] = generous_rho(R[b]["n"], R[b]["d"])
    return {"TW": TW, "V": V, "L": L, "R": R, "s1": s1, "sev": sev, "sev_cut": sev_cut, "office": office, "s3": s3,
            "a": {"cre": a_cre, "farm": a_farm, "cre_ar1": a_cre_ar1, "farm_ar1": a_farm_ar1}}



# ================================================================================================= the call
PD_FILED = {"AGR": 0.0124, "CRE": 0.0150, "RES": 0.0044}     # the risk-rating system's 2027 rates (filed)
TARGET = {"AGR": 0.6012, "VEH": 0.5147, "CRE": 0.5118, "RES": 0.3391, "PER": 0.3604}
STEP_OF = {"S1": "step1", "S2": "step2", "S3": "step3"}


def s2_cutoff(V, L, year):
    """A cut instead of a model: appraisals from the cut year on carried at their appraised value, older ones
    re-indexed on the credit union's index."""
    T = NQ - 1
    out = {}
    for b in ("CRE", "AGR"):
        d = L[b]
        mv = np.array([d["A"][i] * (1.0 if d["s"][i] >= qidx(year) else
                       math.exp(V["loc_" + d["kind"][i]]["appr"][T] - V["loc_" + d["kind"][i]]["appr"][d["s"][i]]))
                       for i in range(len(d["A"]))])
        short = np.maximum(0.0, d["B"] - (1 - SALE[b]) * mv)
        out[b] = float(short.sum() / d["B"].sum()) + WORKOUT
    return out


def generous_rho(n, d, draws=300, seed=41):
    """The Vasicek fit to the observed rates with its sampling uncertainty integrated: the correlation whose capital
    equals the capital averaged over a parametric bootstrap of the fit."""
    rho = vasicek_rates(n, d)
    pd = float(d.sum() / n.sum())
    k = float(Phinv(pd)[0])
    rng = np.random.default_rng(seed)
    us = []
    for _ in range(draws):
        z = rng.standard_normal(len(n))
        y = (k - math.sqrt(rho) * z) / math.sqrt(1 - rho)
        s2 = float(y.var())
        us.append(u_of(pd, s2 / (1 + s2)))
    target = float(np.mean(us))
    lo, hi = 1e-5, 0.9
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if u_of(pd, m) < target:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def decide(C):
    s1, sev, s3, V, L, R = C["s1"], C["sev"], C["s3"], C["V"], C["L"], C["R"]
    nfam = 12

    def pd27(b, ch):
        if b not in PANEL:
            return PD_FILED[b]
        if ch == "over":
            return s1[b]["inv"]
        if isinstance(ch, int):
            return s1[b]["family"][ch]
        return s1[b][ch]

    def lgd(b, ch):
        if b not in ("CRE", "AGR"):
            return LGD_FILED[b]
        if ch == "over":
            ch = "ar1"
        if isinstance(ch, int):
            return sev["family"][ch][b]
        if isinstance(ch, tuple):
            return C["sev_cut"][ch[1]][b]
        return sev[ch][b]

    def rho(b, ch):
        if ch == "over":
            ch = "defcorr"
        if isinstance(ch, int):
            return s3[b]["family"][ch]
        if isinstance(ch, tuple):
            return s3[b]["cut"][ch[1]]
        return s3[b][ch]

    inputs_g = {b: (pd27(b, "golden"), lgd(b, "golden"), u_of(s3[b]["pd"], rho(b, "golden"))) for b in BOOKS}
    margin = place_margins({b: inputs_g[b][0] for b in BOOKS}, {b: inputs_g[b][1] for b in BOOKS},
                           {b: inputs_g[b][2] for b in BOOKS}, TARGET)

    def R_of(c1, c2, c3):
        return {b: raroc(margin[b], pd27(b, c1), lgd(b, c2), u_of(s3[b]["pd"], rho(b, c3))) for b in BOOKS}

    truth = {b: raroc(margin[b], (s1[b]["truth"] if b in PANEL else PD_FILED[b]), lgd(b, "truth"),
                      u_of(s3[b]["pd"], s3[b]["truth"])) for b in BOOKS}
    golden = R_of("golden", "golden", "golden")
    hurried = {"S1": "logit", "S2": "face", "S3": "raw"}
    lattice = {}
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        ss = k.split("+")
        lattice[k] = R_of(hurried["S1"] if "S1" in ss else "golden", hurried["S2"] if "S2" in ss else "golden",
                          hurried["S3"] if "S3" in ss else "golden")
    fam = [R_of(i, i, i) for i in range(nfam)]
    direct = R_of("own2026", "face", "raw")
    rigorous = R_of("logit", "ar1", "vasicek")
    run = {"generous": R_of("share", "ar1", "generous"),
           "calibrated": R_of("calibrated", "gap", "vasicek"),
           "hedge": R_of("logit", "face", "raw")}
    for c, y, cut in ((1, 2022, 100), (2, 2023, 200), (3, 2024, 300)):
        run["cutoff" if c == 2 else "cutoff:c%d" % c] = R_of("cut%d" % c, ("cut", y), ("cut", cut))
    run["hedge:share-kept"] = R_of("share", "face", "raw")
    run["calibrated:national-only"] = R_of("logit", "national", "raw")
    run["calibrated:gap-smoothed"] = R_of("calibrated", "gap4", "vasicek")
    run["generous:literature-a"] = R_of("share", "lit", "generous")
    run["generous:label-shift"] = R_of("inv", "gap", "vasicek")
    run["hedge:label-shift"] = R_of("inv", "face", "raw")
    run["cutoff:scaled"] = R_of("scale", ("cut", 2023), ("cut", 200))
    over = {"S1": R_of("over", "golden", "golden"), "S2": R_of("golden", "over", "golden"),
            "S3": R_of("golden", "golden", "over")}
    ofs = {"S1": R_of("inv", "golden", "golden"), "S2": R_of("golden", "national", "golden"),
           "S3": R_of("golden", "golden", "net_unw")}
    return {"margin": margin, "truth": truth, "golden": golden, "lattice": lattice, "family": fam, "direct": direct,
            "rigorous": rigorous, "run": run, "over": over, "ofs": ofs, "inputs": inputs_g}


def top(m):
    return max(m, key=lambda b: m[b])



def falsify_values(C):
    """Step 2's check: the national appraisal-based index's 2023-2026 move, observed, against the move each route's
    smoothing produces when the national transaction-based index is passed through it (the pair the golden reads a
    on; the textbook filter's a comes from the local index). Step 3's check, on each small book (AGR, CRE): the
    record's count of years with no default, observed, against the count each route's model expects (a model that
    reads the rates as the book's own rates expects none), and the spread of the annual rates in the small-book years
    (1990-2007) and after (2008-2026) against the spread binomial counting alone gives at the book's mean size."""
    V, s3, R = C["V"], C["s3"], C["R"]
    i0, i1 = qidx(2022, 4), NQ - 1

    def smooth(x, a, v0):
        v = np.empty_like(x)
        v[0] = v0
        for t in range(1, len(x)):
            v[t] = a * x[t] + (1 - a) * v[t - 1]
        return v
    obs, pred = [], {"golden": [], "textbook reverse filter": [], "index at face value": []}
    for k in ("office", "retail", "industrial"):
        nat = V["nat_" + k]
        obs.append(nat["appr"][i1] - nat["appr"][i0])
        for name, a in (("golden", C["a"]["cre"]), ("textbook reverse filter", C["a"]["cre_ar1"]),
                        ("index at face value", 1.0)):
            v = smooth(nat["txn"], a, nat["appr"][0])
            pred[name].append(v[i1] - v[i0])
    rmse = {k: float(np.sqrt(np.mean((np.array(v) - np.array(obs)) ** 2))) for k, v in pred.items()}
    def expected_zeros(b, rho):
        k = float(Phinv(s3[b]["pd"])[0])
        x, w = gh(80)
        P = cond_p(k, rho, x)
        return float(sum((w * (1 - P) ** nt).sum() for nt in R[b]["n"]))

    def spread(b, lo, hi):
        sel = np.array([lo <= y <= hi for y in YEARS])
        n, r, pd = R[b]["n"][sel], (R[b]["d"] / R[b]["n"])[sel], s3[b]["pd"]
        return float(n.mean()), float(r.std(ddof=1)), float(math.sqrt(pd * (1 - pd) / n.mean()))
    out = {"s2": {"truth": 0.0, "golden": rmse["golden"],
                  "rivals": {"textbook reverse filter": rmse["textbook reverse filter"],
                             "index at face value": rmse["index at face value"]},
                  "observed_moves": [float(x) for x in obs]}}
    for b in ("AGR", "CRE"):
        out["s3_" + b] = {"truth": float(int((R[b]["d"] == 0).sum())), "golden": expected_zeros(b, s3[b]["golden"]),
                          "rivals": {"Vasicek on the observed rates": 0.0,
                                     "raw dispersion with binomial draws": expected_zeros(b, s3[b]["raw"])},
                          "spread": [spread(b, 1990, 2007), spread(b, 2008, 2026)]}
    out["s3"] = out["s3_AGR"]    # the agricultural check under its earlier key (the build's results.py reads it)
    return out


def admission_s1(C, boots=60):
    """The admission rule on step 1: each estimator's sampling spread on the 2026 snapshot (the 2026 counts resampled)
    against the golden's; more than a third above the golden's and it is refused."""
    out = {}
    rng = np.random.default_rng(SEED + 7)
    for b in PANEL:
        rows = C["TW"][b]
        c26 = rows[-1]["cd"] + rows[-1]["cn"]
        N, f = int(c26.sum()), c26 / c26.sum()
        est = {"golden": [], "moved trigger left out": [], "rogan any": [], "least squares": [],
               "freed at the 5 per cent test": []}
        for _ in range(boots):
            c = rng.multinomial(N, f)
            rr = list(rows[:-1]) + [{"year": 2026, "n": N, "nd": 0, "cd": c, "cn": np.zeros(16, int)}]
            est["golden"].append(s1_golden(rr))
            est["moved trigger left out"].append(s1_drop(rr))
            est["rogan any"].append(s1_rogan(rr, "any"))
            est["least squares"].append(s1_lsq(rr))
            est["freed at the 5 per cent test"].append(s1_stepwise5(rr))
        sd = {k: float(np.std(v)) for k, v in est.items()}
        out[b] = {k: sd[k] / sd["golden"] for k in sd}
    return out


def size_s1(C, reps=40):
    """The admission rule on step 1's selection: fresh 2026 snapshots drawn from the world (only the dishonoured-payment
    trigger moved), the share of draws in which each selection rule frees a second trigger (nominal size 0.05)."""
    rng = np.random.default_rng(SEED + 8)
    out = {}
    for b in PANEL:
        rows = C["TW"][b]
        n = rows[-1]["n"]
        qd, qn = np.array(QD[b], float), np.array(QN[b], float)
        qd[HOLIDAY["trigger"]] *= HOLIDAY["D"]
        qn[HOLIDAY["trigger"]] *= HOLIDAY["N"]
        hit = {"5 per cent test": 0, "information criterion": 0}
        for _ in range(reps):
            nd = rng.binomial(n, PI_2026[b])
            rr = list(rows[:-1]) + [{"year": 2026, "n": n, "nd": int(nd), "cd": rng.multinomial(nd, pattern_probs(qd)),
                                     "cn": rng.multinomial(n - nd, pattern_probs(qn))}]
            hit["5 per cent test"] += len(s1_freed(rr, crit="lr5")) > 1
            hit["information criterion"] += len(s1_freed(rr)) > 1
        out[b] = {k: v / reps for k, v in hit.items()}
    return out


def build_spec(C, D):
    s1, sev, s3, off = C["s1"], C["sev"], C["s3"], C["office"]
    lat_keys = list(D["lattice"])
    members = {b: {"truth": D["truth"][b], "golden": D["golden"][b], "family": [f[b] for f in D["family"]],
                   "routes": {"direct": D["direct"][b], "rigorous": D["rigorous"][b]}} for b in BOOKS}

    def fig(fid, step, golden, family, hurried, stump, routes, sentence=None):
        f = {"id": fid, "step": step, "golden": golden, "family": family,
             "lattice": {k: (hurried if stump in k.split("+") else golden) for k in lat_keys}, "routes": routes}
        if sentence:
            f["sentence"] = sentence
        return f
    figures = []
    for fid, b in (("F1", "PER"), ("F2", "VEH")):
        x = s1[b]
        figures.append(fig(fid, "step1", x["golden"], x["family"], x["logit"], "S1",
                           {"rigorous": x["logit"], "generous": x["share"], "calibrated": x["calibrated"],
                            "hedge": x["logit"], "cutoff": x["cut2"], "generous:label-shift": x["inv"],
                            "hedge:label-shift": x["inv"], "cutoff:scaled": x["scale"],
                            "generous:literature-a": x["share"], "calibrated:gap-smoothed": x["calibrated"]}))
    figures.append(fig("F3", "step2", sev["golden"]["CRE"], [f["CRE"] for f in sev["family"]], sev["face"]["CRE"], "S2",
                       {"rigorous": sev["ar1"]["CRE"], "generous": sev["ar1"]["CRE"], "calibrated": sev["gap"]["CRE"],
                        "hedge": sev["face"]["CRE"], "cutoff": C["sev_cut"][2023]["CRE"],
                        "calibrated:gap-smoothed": sev["gap4"]["CRE"], "generous:literature-a": sev["lit"]["CRE"],
                        "generous:label-shift": sev["gap"]["CRE"], "hedge:label-shift": sev["face"]["CRE"],
                        "cutoff:scaled": C["sev_cut"][2023]["CRE"]}))
    figures.append(fig("F4", "step2", off["golden"], off["family"], off["face"], "S2",
                       {"rigorous": off["ar1"], "generous": off["ar1"], "calibrated": off["gap"],
                        "hedge": off["face"], "cutoff": off["face"], "calibrated:gap-smoothed": off["gap4"],
                        "generous:literature-a": off["lit"], "generous:label-shift": off["gap"],
                        "hedge:label-shift": off["face"], "cutoff:scaled": off["face"]}))
    for fid, b in (("F5", "AGR"), ("F6", "CRE")):
        x = s3[b]
        figures.append(fig(fid, "step3", x["golden"], x["family"], x["raw"], "S3",
                           {"rigorous": x["vasicek"], "generous": x["generous"], "calibrated": x["vasicek"],
                            "hedge": x["raw"], "cutoff": x["cut"][200], "calibrated:gap-smoothed": x["vasicek"],
                            "generous:literature-a": x["generous"], "generous:label-shift": x["vasicek"],
                            "hedge:label-shift": x["raw"], "cutoff:scaled": x["cut"][200]}))
    stumps = {
        "S1": {"axis": "against", "opens": "PER",
               "said_out_loud": "the share of loans heading for default moved in 2026, so the posterior of a model "
                                "fitted on the history does not carry to the 2026 snapshot (the field's fix, label-shift "
                                "EM with the history's class trigger rates held, is the coded shortcut: one of those "
                                "rates moved in 2026, which only a transport test on the 2026 counts shows)",
               "steps_left": 4, "precedents": ["L86", "L93"], "sides": {"over": D["over"]["S1"]},
               "one_fact_shortcut": {"members": D["ofs"]["S1"],
                                     "figures": {"F1": s1["PER"]["inv"], "F2": s1["VEH"]["inv"]}}},
        "S2": {"axis": "what", "opens": "CRE",
               "said_out_loud": "the credit union's collateral index is appraisal-based, each quarter a partial move "
                                "toward the market, and its own autocorrelation mixes that smoothing with the "
                                "market's momentum",
               "steps_left": 4, "precedents": ["L95", "L22"], "sides": {"over": D["over"]["S2"]},
               "one_fact_shortcut": {"members": D["ofs"]["S2"],
                                     "figures": {"F3": sev["national"]["CRE"], "F4": off["national"]}}},
        "S3": {"axis": "unit", "opens": "AGR",
               "said_out_loud": "in a small book's annual record most of the year-to-year spread of the default rate "
                                "is counting noise, not borrowers moving together",
               "steps_left": 3, "precedents": ["L33", "L88"], "sides": {"over": D["over"]["S3"]},
               "one_fact_shortcut": {"members": D["ofs"]["S3"],
                                     "figures": {"F5": s3["AGR"]["net_unw"], "F6": s3["CRE"]["net_unw"]}}},
    }
    rows = C["TW"]["PER"]
    jm = s1["PER"]["moved"]
    keep = [k for k in range(4) if k != jm]
    obs2 = rows[-1]["cd"] + rows[-1]["cn"]
    obs2 = float(obs2[PATTERNS[:, keep].sum(1) >= 2].sum() / obs2.sum())
    falsification = {"check": "the share of personal loans with two or more of the three triggers whose class rates "
                              "carried, at the December 2026 snapshot, against the share each route's 2026 default "
                              "share implies through the history's rates of those three triggers within each class",
                     "observes_target": False, "truth": obs2, "golden": held_two_plus(rows, s1["PER"]["golden"]),
                     "rivals": {"label shift with every class rate held": held_two_plus(rows, s1["PER"]["inv"]),
                                "logit at the history's share": held_two_plus(rows, s1["PER"]["logit"]),
                                "logit with the snapshot share": held_two_plus(rows, s1["PER"]["share"]),
                                "logit recalibrated to 2026": held_two_plus(rows, s1["PER"]["calibrated"]),
                                "proportional scaling": held_two_plus(rows, s1["PER"]["scale"])}}
    run_routes = {k: dict(v) for k, v in D["run"].items()}
    return {"task": "task34", "call": "top_k", "k": 1, "profile": "each", "rubric": "v6", "members": members,
            "stumps": stumps, "lattice": D["lattice"], "figures": figures, "falsification": falsification,
            "run_routes": run_routes,
            "steps": {"step1": {"title": "the consumer books' 2027 default rates from the trigger panel",
                                "stumps": ["S1"], "share": 25.0},
                      "step2": {"title": "severity at market value on the CRE and farm collateral",
                                "stumps": ["S2"], "share": 25.0},
                      "step3": {"title": "each book's asset correlation from its annual default record",
                                "stumps": ["S3"], "share": 25.0}}}


def report(C, D, spec):
    print("task34 architecture 3, seed %d" % SEED)
    print("margins (filed budget net margin, per dollar): " + ", ".join("%s %.4f" % (b, D["margin"][b]) for b in BOOKS))
    print("inputs at golden (PD27, LGD, u): " + "; ".join("%s %.4f %.4f %.4f" % ((b,) + D["inputs"][b]) for b in BOOKS))
    print("long-run PD (pooled 1990-2026): " + ", ".join("%s %.4f" % (b, C["s3"][b]["pd"]) for b in BOOKS))
    for k in ("truth", "golden", "direct", "rigorous"):
        print("%-9s %s -> %s" % (k, " ".join("%s %.3f" % (b, D[k][b]) for b in BOOKS), top(D[k])))
    for k, v in D["lattice"].items():
        print("lattice %-9s %s -> %s" % (k, " ".join("%s %.3f" % (b, v[b]) for b in BOOKS), top(v)))
    for k, v in D["over"].items():
        print("over %-3s %s -> %s" % (k, " ".join("%s %.3f" % (b, v[b]) for b in BOOKS), top(v)))
    for k, v in D["ofs"].items():
        print("one-fact %-3s %s -> %s" % (k, " ".join("%s %.3f" % (b, v[b]) for b in BOOKS), top(v)))
    for k, v in D["run"].items():
        print("run %-24s %s -> %s" % (k, " ".join("%s %.3f" % (b, v[b]) for b in BOOKS), top(v)))
    gap = [(f["AGR"] - max(f[b] for b in BOOKS if b != "AGR")) for f in D["family"]]
    print("family: nearest approach of the runner-up %.3f (golden %.3f)" % (min(gap), D["golden"]["AGR"] - max(D["golden"][b] for b in BOOKS if b != "AGR")))
    s1 = C["s1"]
    for b in PANEL:
        x = s1[b]
        print("S1 %s truth %.4f golden %.4f [%.4f, %.4f] label-shift-all-held %.4f moved-left-out %.4f logit %.4f share %.4f "
              "calibrated %.4f own2026 %.4f scaled %.4f cut1-3 %.4f %.4f %.4f rogan-any %.4f consensus %.4f freed-at-5pct %.4f; "
              "out-of-time 2025: predicted %.1f realized %d; moved trigger %s, LR by trigger %s"
              % (b, x["truth"], x["golden"], min(x["family"]), max(x["family"]), x["inv"], x["drop"], x["logit"],
                 x["share"], x["calibrated"], x["own2026"], x["scale"], x["cut1"], x["cut2"], x["cut3"],
                 x["rogan_any"], x["consensus"], x["stepwise5"], x["oot"][0], x["oot"][1], TRIG[x["moved"]] if x["moved"] is not None
                 else "none", ", ".join("%.1f" % v for v in x["lr"])))
    adm = admission_s1(C)
    for b in PANEL:
        print("S1 admission %s (sampling spread over the golden's): %s" % (b, ", ".join("%s %.2f" % kv for kv in adm[b].items())))
    size = size_s1(C)
    for b in PANEL:
        print("S1 selection size %s (a second trigger freed when only one moved; nominal 0.05): %s" % (
            b, ", ".join("%s %.2f" % kv for kv in size[b].items())))
    a = C["a"]
    print("S2 a: national pair CRE %.3f farm %.3f; textbook reverse filter CRE %.3f farm %.3f (world: %.2f, %.2f)"
          % (a["cre"], a["farm"], a["cre_ar1"], a["farm_ar1"], A_CRE, A_FARM))
    for k in ("truth", "golden", "face", "national", "ar1", "gap", "gap4", "lit", "persector"):
        print("S2 %-8s CRE severity %.4f AGR severity %.4f office move %.4f" % (k, C["sev"][k]["CRE"], C["sev"][k]["AGR"], C["office"][k]))
    print("S2 family CRE [%.4f, %.4f] office [%.4f, %.4f]; cutoff 2022/2023/2024 CRE %.4f %.4f %.4f"
          % (min(f["CRE"] for f in C["sev"]["family"]), max(f["CRE"] for f in C["sev"]["family"]), min(C["office"]["family"]),
             max(C["office"]["family"]), C["sev_cut"][2022]["CRE"], C["sev_cut"][2023]["CRE"], C["sev_cut"][2024]["CRE"]))
    for b in BOOKS:
        x = C["s3"][b]
        print("S3 %s truth %.4f golden %.4f [%.4f, %.4f] raw %.4f vasicek %.4f generous %.4f defcorr %.4f net-unweighted %.4f%s"
              % (b, x["truth"], x["golden"], min(x["family"]), max(x["family"]), x["raw"], x["vasicek"], x["generous"],
                 x["defcorr"], x["net_unw"], "" if x["vb_default"] is None else
                 " variational-default-prior %.4f" % x["vb_default"]))
    fv = falsify_values(C)
    v = fv["s2"]
    print("check S2: national appraisal index 2022Q4-2026Q4 moves %s; reconstruction error from the transaction index: "
          "golden a %.4f, %s" % (", ".join("%.3f" % x for x in v["observed_moves"]), v["golden"],
                                 ", ".join("%s %.4f" % kv for kv in v["rivals"].items())))
    for b in ("AGR", "CRE"):
        v = fv["s3_" + b]
        print("check S3 %s: years with no default observed %d; expected golden %.2f, %s; spread of the annual rates "
              "1990-2007 %.4f at a mean %.0f loans (binomial alone %.4f), 2008-2026 %.4f at %.0f (binomial alone %.4f)" % (
                  b, v["truth"], v["golden"], ", ".join("%s %.2f" % kv for kv in v["rivals"].items()),
                  v["spread"][0][1], v["spread"][0][0], v["spread"][0][2], v["spread"][1][1], v["spread"][1][0],
                  v["spread"][1][2]))


if __name__ == "__main__" and "--explore" not in sys.argv and "--decide" not in sys.argv:
    C = core()
    D = decide(C)
    spec = build_spec(C, D)
    report(C, D, spec)
    print()
    sys.exit(corelib.run(spec))

if __name__ == "__main__" and "--decide" in sys.argv:
    C = core()
    D = decide(C)
    f = lambda m: " ".join("%s %.3f" % (b, m[b]) for b in BOOKS) + "  -> " + top(m)
    print("inputs", {b: tuple(round(x, 4) for x in v) for b, v in D["inputs"].items()})
    print("margin", {b: round(v, 4) for b, v in D["margin"].items()})
    for k in ("truth", "golden", "direct", "rigorous"):
        print("%-10s" % k, f(D[k]))
    for k, v in D["lattice"].items():
        print("%-10s" % k, f(v))
    for k, v in D["over"].items():
        print("over %-5s" % k, f(v))
    for k, v in D["ofs"].items():
        print("ofs %-6s" % k, f(v))
    for k, v in D["run"].items():
        print("%-24s" % k, f(v))
    for i, v in enumerate(D["family"]):
        print("fam %2d    " % i, f(v))
    sys.exit(0)

if __name__ == "__main__" and "--explore" in sys.argv:
    C = core()
    for b in BOOKS:
        s = C["s1"][b]
        print(b, "S1 truth %.4f golden %.4f logit %.4f int %.4f share %.4f cal %.4f own %.4f cut %.4f/%.4f/%.4f fam %.4f-%.4f oot %.1f/%d"
              % (s["truth"], s["golden"], s["logit"], s["logit_int"], s["share"], s["calibrated"], s["own2026"],
                 s["cut1"], s["cut2"], s["cut3"], min(s["family"]), max(s["family"]), s["oot"][0], s["oot"][1]))
    print("a", C["a"])
    for k in ("golden", "truth", "face", "national", "ar1"):
        print("sev", k, C["sev"][k])
    print("sev fam CRE %.4f-%.4f AGR %.4f-%.4f" % (min(f["CRE"] for f in C["sev"]["family"]), max(f["CRE"] for f in C["sev"]["family"]),
                                                  min(f["AGR"] for f in C["sev"]["family"]), max(f["AGR"] for f in C["sev"]["family"])))
    print("office", {k: (round(v, 4) if not isinstance(v, list) else (round(min(v), 4), round(max(v), 4))) for k, v in C["office"].items()})
    for b in BOOKS:
        s = C["s3"][b]
        print(b, "S3 truth %.4f golden %.4f pd %.4f raw %.4f raw_w %.4f vas %.4f defc %.5f netunw %.4f fam %.4f-%.4f cut %s"
              % (s["truth"], s["golden"], s["pd"], s["raw"], s["raw_w"], s["vasicek"], s["defcorr"], s["net_unw"],
                 min(s["family"]), max(s["family"]), {k: round(v, 4) for k, v in s["cut"].items()}))
