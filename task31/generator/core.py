#!/usr/bin/env python3
"""task31 core (architecture 3): the carrier service review of a branch distributor.

The world on arrays, standard library and numpy only, seeded. Six contracted carriers deliver from the distribution
centres to 300 branches. The contract's service failure charge for a carrier is a share of its carriage: a credit of
CREDIT of the carriage of every consignment that reached the branch gate after the end of its booked slot, plus LOSS
times the carriage of the units lost in transit. Two things the records do not hold decide it.

S1 (when). No record holds the arrival at the gate. The driver confirms arrival on the handheld some time after it
(at once on some drops, later on others, each driver by habit and handheld), and the branch's goods-in desk keys the
check-in some time after it (each desk by its staffing). Both stamps are late, each by its own delay; their gap holds
no arrival time, so it identifies the two delays, and the lateness distribution is then recovered by deconvolving the
earlier stamp.

S2 (who). At the 190 branches that receive by exception a delivery is booked to the advice note and no shortage is
recorded at the door; what was lost in transit surfaces in the fortnightly category stock counts, pooled with the
branch's own shrinkage. The carriers' loss there is the delivery coefficient of the count losses, count cycle by
count cycle, net of what moves with sales and stock in each branch and category.

Nothing here reads a prompt or solves a task: every estimator below is arithmetic on this world's own arrays.
"""
import math
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 3106
C = 6
NAMES = ["K1", "K2", "K3", "K4", "K5", "K6"]
CREDIT = 0.20          # contract schedule 3: credit on the carriage of a late consignment
LOSS = 3.0             # contract schedule 4: units lost in transit are credited at three times their carriage
LINES = [2.5, 3.5]     # contract clause 14: under 2.5 renew, 2.5 to 3.5 improvement notice, 3.5 and over re-tender
J, JD = 300, 110       # branches; the first JD receive by count at the door (direct), the rest by exception (cross-dock)
NDRV = 50
DAYS = 300
NCAT, NWIN = 8, 26

# ---------------------------------------------------------------- the world's dials (the process, never the line)
PI_C = np.array([0.50, 0.18, 0.68, 0.25, 0.62, 0.22])      # share of drops a carrier's drivers confirm at once (old handheld)
ML_C = np.array([14.0, 27.0, 11.0, 22.0, 11.0, 25.0])       # mean minutes a late confirmation trails the arrival
LATE_M = np.array([[43.0, 41.0], [31.0, 29.0], [30.0, 28.0], [26.5, 24.5], [38.5, 35.5], [28.0, 26.0]])
LATE_SD = np.array([20.0, 21.0, 20.0, 16.0, 21.0, 22.0])
LATE_Q = np.array([0.035, 0.040, 0.050, 0.030, 0.045, 0.050])
N_C = np.array([24000, 27000, 23000, 26000, 22000, 28000])
XSHARE = np.array([0.55, 0.50, 0.68, 0.30, 0.62, 0.52])
BETA_D = np.array([0.15, 0.24, 0.18, 0.24, 0.22, 0.26]) / 100.0   # units lost per unit delivered, direct lanes
BETA_X = np.array([0.70, 0.48, 0.98, 0.62, 0.78, 0.75]) / 100.0   # the same on cross-dock lanes
REGION_SHRINK = np.array([0.85, 1.30, 1.20, 1.45, 1.05, 0.75])
PLAN = np.array([[1.00, 1.10], [0.90, 1.20], [1.10, 1.00], [1.25, 0.80], [1.00, 1.00], [0.95, 1.15]])  # 2027 draft award / 2026


def gmean(x, g, n):
    s = np.bincount(g, weights=x, minlength=n)
    k = np.bincount(g, minlength=n)
    return s / np.maximum(k, 1), k


def world(seed=SEED):
    rng = np.random.default_rng(seed)
    w = {}
    bt = np.r_[np.zeros(JD, int), np.ones(J - JD, int)]
    region = np.r_[np.arange(JD) % C, np.arange(J - JD) % C]
    second = np.where(rng.random(J) < 0.35, (region + rng.integers(1, C, J)) % C, -1)
    # ---- consignments
    car, brn = [], []
    for c in range(C):
        st = (rng.random(N_C[c]) < XSHARE[c]).astype(int)
        b = np.empty(N_C[c], int)
        for t in (0, 1):
            cand = np.where(((region == c) | (second == c)) & (bt == t))[0]
            wt = np.where(region[cand] == c, 1.0, 0.3)
            idx = np.where(st == t)[0]
            b[idx] = rng.choice(cand, size=len(idx), p=wt / wt.sum())
        car.append(np.full(N_C[c], c)); brn.append(b)
    car = np.concatenate(car); brn = np.concatenate(brn)
    n = len(car)
    trio = rng.integers(0, NDRV, (C, J, 3))
    drv = car * NDRV + trio[car, brn, rng.integers(0, 3, n)]
    day = rng.integers(0, DAYS, n)
    p2 = np.where(bt == 0, 0.60, 0.25)
    two = rng.random((J, DAYS)) < p2[:, None]
    clerks = 1 + two[brn, day].astype(int)
    sw = np.full(C * NDRV, 10 ** 6)
    sw[0:NDRV] = 0
    sw[2 * NDRV:3 * NDRV] = rng.integers(60, 240, NDRV)
    half = rng.random(NDRV) < 0.5
    sw[3 * NDRV:4 * NDRV] = np.where(half, rng.integers(150, 290, NDRV), 10 ** 6)
    sw[4 * NDRV:5 * NDRV] = rng.integers(0, 120, NDRV)
    new = (day >= sw[drv]).astype(int)
    dc = np.repeat(np.arange(C), NDRV)
    pi_old = np.clip(PI_C[dc] + rng.normal(0, 0.08, C * NDRV), 0.03, 0.9)
    pi_new = np.clip(pi_old + 0.28, 0.03, 0.93)
    ml = ML_C[dc] * np.exp(rng.normal(0, 0.30, C * NDRV))
    ka = rng.uniform(0.9, 1.1, C * NDRV)
    mb = np.where(bt == 0, 11.0, 6.0) * np.exp(rng.normal(0, 0.35, J))
    kb = rng.uniform(0.9, 1.1, J)
    st = bt[brn]
    beff = rng.normal(0, 4.0, J)
    L = -LATE_M[car, st] + LATE_SD[car] * rng.standard_normal(n) + beff[brn]
    L = L + np.where(rng.random(n) < LATE_Q[car], rng.exponential(50.0, n), 0.0)
    pi = np.where(new == 1, pi_new[drv], pi_old[drv])
    prompt = rng.random(n) < pi
    A = np.where(prompt, rng.exponential(0.15, n), rng.gamma(ka[drv], ml[drv] / ka[drv]))
    mbi = mb[brn] * np.where(clerks == 1, 1.7, 1.0)
    B = rng.gamma(kb[brn], mbi / kb[brn])
    charge = np.exp(rng.normal(4.0, 0.5, n)) * np.where(st == 1, 0.75, 1.0)
    # the files hold each stamp to the second and the carriage to the cent, so the arrays do too; every estimator
    # below reads oP, oR and charge and never L, A or B
    oP = np.round((L + A) * 60.0) / 60.0
    oR = np.round((L + B) * 60.0) / 60.0
    charge = np.round(charge, 2)
    w.update(n=n, car=car, brn=brn, drv=drv, day=day, clerks=clerks, new=new, st=st, L=L, oP=oP, oR=oR,
             charge=charge, bt=bt, region=region, second=second, prompt=prompt, A=A, B=B, two=two, sw=sw)
    # ---- the stock-count panel: branch x category x count cycle (a fortnight, 26 in the year)
    theta = np.array([0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 0.7, 1.6]) / 100.0     # unknown loss per unit sold
    psi = np.array([0.25, 0.40, 0.20, 0.50, 0.30, 0.60, 0.25, 0.45]) / 100.0  # and per unit held
    phi = REGION_SHRINK[region] * np.exp(rng.normal(0, 0.30, J)) * np.where(bt == 1, 1.25, 1.0)
    base = np.where(bt[:, None] == 1, 5000.0, 9000.0) * np.exp(rng.normal(0, 0.45, (J, NCAT)))
    ph = rng.uniform(0, 2 * np.pi, NCAT)
    amp = np.array([0.10, 0.45, 0.30, 0.60, 0.15, 0.50, 0.25, 0.40])
    wn = np.arange(NWIN)
    seas = 1 + amp[:, None] * np.sin(2 * np.pi * wn[None, :] / NWIN + ph[:, None])
    lead = 1 + amp[:, None] * np.sin(2 * np.pi * (wn[None, :] + 3.2) / NWIN + ph[:, None])
    S = base[:, :, None] * seas[None] * np.exp(rng.normal(0, 0.15, (J, NCAT, NWIN)))
    U = base[:, :, None] * lead[None] * np.exp(rng.normal(0, 0.22, (J, NCAT, NWIN)))
    K = base[:, :, None] * (0.9 + 0.5 * lead[None]) * np.exp(rng.normal(0, 0.10, (J, NCAT, NWIN)))
    sh2 = np.where(second >= 0, rng.uniform(0.15, 0.35, J), 0.0)
    Uc = np.zeros((C, J, NCAT, NWIN))
    for j in range(J):
        Uc[region[j], j] = U[j] * (1 - sh2[j])
        if second[j] >= 0:
            Uc[second[j], j] = U[j] * sh2[j]
    Uc = np.rint(Uc)
    beta = np.where(bt[None, :] == 1, BETA_X[:, None], BETA_D[:, None])                  # (C, J)
    short = rng.binomial(Uc.astype(int), np.broadcast_to(beta[:, :, None, None], Uc.shape))  # true transit loss
    shrink = rng.poisson(theta[None, :, None] * phi[:, None, None] * S + psi[None, :, None] * K)
    noise = np.rint(rng.normal(0, 0.0012 * K))
    ex = (bt == 1)
    Y = shrink + noise + np.where(ex[:, None, None], short.sum(0), 0)   # the count loss: at by-exception branches it holds the transit loss
    door = np.where(ex[None, :, None, None], 0, short)                 # booked at the door where the branch counts
    claims = np.where(ex[None, :, None, None], rng.binomial(short, 0.22), 0)   # by-exception branches claim what they notice
    # the stock system holds whole units: sales and stock held are filed as integers
    w.update(S=np.rint(S), K=np.rint(K), Uc=Uc, Y=Y, door=door, claims=claims, short=short, ex=ex)
    return w


# ============================================================ S1: the arrival behind two late stamps
def fit_delays(w, drv_cell="driver_dev", mu_cell="site_clerks", tail="mean", rows=None, floors=1.0):
    """The two delays from the gap between the stamps. Left of zero the gap falls at the desk's rate whatever the
    driver; right of zero at the driver's rate whatever the desk; the share right of zero then gives the share of
    confirmations made at once. Returns per row (lam, pi, mu)."""
    n = w["n"]
    D = w["oP"] - w["oR"]
    use = np.ones(n, bool) if rows is None else rows
    car = w["car"]

    def rate(x, g, ng):
        if tail == "median":
            order = np.lexsort((x, g))
            gs, xs = g[order], x[order]
            cnt = np.bincount(gs, minlength=ng)
            start = np.r_[0, np.cumsum(cnt)[:-1]]
            med = np.where(cnt > 0, xs[np.minimum(start + cnt // 2, len(xs) - 1)], np.nan)
            return np.log(2.0) / med, cnt
        if tail == "trim":
            cap = np.quantile(x, 0.99)
            m, cnt = gmean(np.minimum(x, cap), g, ng)
            return 1.0 / np.where(m > 0, m * 1.045, np.nan), cnt   # an exponential winsorised at its 99th centile keeps 95.7 per cent of its mean
        m, cnt = gmean(x, g, ng)
        return 1.0 / np.where(m > 0, m, np.nan), cnt

    # the desk's rate
    half = (w["day"] >= DAYS // 2).astype(int)
    if mu_cell == "site":
        gm, ngm = w["brn"], J
    elif mu_cell == "site_clerks_half":                # a freer desk cell: each half of the year apart
        gm, ngm = (w["brn"] * 2 + (w["clerks"] - 1)) * 2 + half, 4 * J
    else:
        gm, ngm = w["brn"] * 2 + (w["clerks"] - 1), 2 * J
    neg = use & (D < 0)
    mu_g, cnt = rate(-D[neg], gm[neg], ngm)
    st_g = w["st"] * 2 + (w["clerks"] - 1)
    mu_s, _ = rate(-D[neg], st_g[neg], 4)
    thin = (cnt < 25 * floors) | ~np.isfinite(mu_g)
    if mu_cell in ("site_shrunk", "site_eb"):
        strat = (np.arange(ngm) // 2 >= JD).astype(int) * 2 + np.arange(ngm) % 2
        back = mu_s[strat]
        if mu_cell == "site_shrunk":                   # a fixed prior weight of 60 gaps
            wgt = cnt / (cnt + 60.0)
        else:                                          # the weight the cells' own spread gives (between-cell variance over sampling variance)
            wgt = np.zeros(ngm)
            for q in range(4):
                r = (strat == q) & ~thin
                noise = (1.0 / back[r]) ** 2 / cnt[r]
                between = max(np.var(1.0 / mu_g[r]) - noise.mean(), 0.0)
                wgt[r] = between / (between + noise)
        mu_g = 1.0 / (wgt / np.where(thin, back, mu_g) + (1 - wgt) / back)
    mu = np.where(thin[gm], mu_s[st_g], mu_g[gm])
    if mu_cell == "lane_clerks":                       # the most pooled desk cell: lane type by clerks on duty
        mu = mu_s[st_g]
    # the driver's rate and the share confirmed at once
    if drv_cell == "driver":
        gd, ngd = w["drv"], C * NDRV
    elif drv_cell == "carrier_dev":
        gd, ngd = car * 2 + w["new"], 2 * C
    elif drv_cell == "driver_dev_lane":                # a freer driver cell: each lane type apart
        gd, ngd = (w["drv"] * 2 + w["new"]) * 2 + w["st"], 4 * C * NDRV
    else:
        gd, ngd = w["drv"] * 2 + w["new"], 2 * C * NDRV
    gc = car * 2 + w["new"]
    pos = use & (D > 0)

    def lam_pi(g, ng):
        lam_g, cp = rate(D[pos], g[pos], ng)
        lam_r = np.where(np.isfinite(lam_g[g]), lam_g[g], 0.05)
        sh, ca = gmean(pos[use].astype(float), g[use], ng)
        ex, _ = gmean((mu / (lam_r + mu))[use], g[use], ng)
        pi_g = np.clip(1.0 - sh / np.maximum(ex, 1e-9), 0.01, 0.97)
        return lam_g, pi_g, cp, ca

    lam_c, pi_c, _, _ = lam_pi(gc, 2 * C)
    lam_d, pi_d, cp, ca = lam_pi(gd, ngd)
    thin_d = (cp < 12 * floors) | (ca < 40 * floors) | ~np.isfinite(lam_d)
    if drv_cell in ("driver_dev_shrunk", "driver_dev_eb"):   # each driver cell drawn toward its carrier and handheld generation
        cell = np.arange(ngd)
        back = (cell // 2) // NDRV * 2 + cell % 2
        if drv_cell == "driver_dev_shrunk":            # fixed prior weights of 30 gaps and 100 consignments
            wl, wp = cp / (cp + 30.0), ca / (ca + 100.0)
        else:                                          # the weights the cells' own spread gives
            wl, wp = np.zeros(ngd), np.zeros(ngd)
            for q in range(2 * C):
                r = (back == q) & ~thin_d
                if r.sum() < 3:
                    continue
                nl = (1.0 / lam_c[q]) ** 2 / cp[r]
                bl = max(np.var(1.0 / lam_d[r]) - nl.mean(), 0.0)
                wl[r] = bl / (bl + nl)
                npi = pi_c[q] * (1 - pi_c[q]) / ca[r]
                bp = max(np.var(pi_d[r]) - npi.mean(), 0.0)
                wp[r] = bp / (bp + npi)
        lam_d = 1.0 / (wl / np.where(np.isfinite(lam_d), lam_d, lam_c[back]) + (1 - wl) / lam_c[back])
        pi_d = wp * pi_d + (1 - wp) * pi_c[back]
    lam = np.where(thin_d[gd], lam_c[gc], lam_d[gd])
    pi = np.where(thin_d[gd], pi_c[gc], pi_d[gd])
    return lam, pi, mu


def gap_loglik(w, fit):
    """The log-likelihood of the gap between the stamps under fitted delays (lam, pi, mu) per row: its sign is a
    draw with the chance (1 - pi) mu / (lam + mu) of the desk coming first, and its size falls at the driver's rate
    on that side and at the desk's on the other. Rows stamped in the same second are left out."""
    lam, pi, mu = fit
    D = w["oP"] - w["oR"]
    ppos = np.clip((1 - pi) * mu / (lam + mu), 1e-9, 1 - 1e-9)
    ll = np.where(D > 0, np.log(ppos) + np.log(lam) - lam * D, np.log(1 - ppos) + np.log(mu) + mu * D)
    return float(ll[D != 0].sum())


def kernels(rho, a, h, KE, shape=1.0):
    """Mass of the residual (the earlier stamp less the arrival) on each cell difference, per class. shape other
    than 1 gives the delays a Weibull form of that shape with the same mean residual."""
    ke = np.arange(KE + 1)
    lo = np.maximum(ke * h - h / 2.0, 0.0)
    hi = ke * h + h / 2.0
    if shape == 1.0:
        kv = (1 - a)[:, None] * (np.exp(-rho[:, None] * lo[None]) - np.exp(-rho[:, None] * hi[None]))
    else:
        sc = rho[:, None] * math.gamma(1.0 + 1.0 / shape)
        kv = (1 - a)[:, None] * (np.exp(-(sc * lo[None]) ** shape) - np.exp(-(sc * hi[None]) ** shape))
    kv[:, 0] += a
    return kv


def classes(rho, a, nr=6, na=6):
    """Rows bucketed on the residual's rate and on the weight of the at-once atom."""
    qr = np.quantile(rho, np.linspace(0, 1, nr + 1)[1:-1])
    br = np.searchsorted(qr, rho)
    ba = np.zeros(len(a), int)
    posa = a > 0
    if posa.any():
        qa = np.quantile(a[posa], np.linspace(0, 1, na + 1)[1:-1])
        ba[posa] = 1 + np.searchsorted(qa, a[posa])
    cls = br * (na + 1) + ba
    ncl = nr * (na + 1)
    rm, cnt = gmean(rho, cls, ncl)
    am, _ = gmean(a, cls, ncl)
    return cls, ncl, np.where(cnt > 0, rm, 1.0), am


def _erf(x):
    """The error function to 1.5e-7 (Abramowitz and Stegun 7.1.26); numpy carries none."""
    t = 1.0 / (1.0 + 0.3275911 * np.abs(x))
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return np.sign(x) * y


def deconvolve(o, rho, a, wt, h=2.0, iters=45, flat=False, nr=6, na=6, par=0, shape=1.0, align="edge", g0=None):
    """The lateness distribution of one carrier and lane type from the earlier stamp, by expectation-maximisation
    on a grid of h minutes; with par > 0 the distribution is a mixture of that many normals fitted by the same
    iteration. Returns the on-time share, the late share of carriage, the model's own prediction of the share of
    rows whose earlier stamp falls after the slot, and the chi-square of the earlier stamp's histogram in
    ten-minute bins against the fitted model, with its number of bins.

    Where the cells sit. align "edge" (the golden) puts a cell edge on the slot end: cell k holds the times later
    than (k - 1) h and no later than k h minutes after it, so the cells up to and including cell zero hold exactly
    the times at or before the slot end, to the second, and a stamp or an arrival one second after the slot end
    falls in cell one. align "node" centres a cell on the slot end instead (cell k runs from k h - h / 2 up to
    k h + h / 2) and counts that cell on time, which reads an arrival up to half a cell after the slot end as on
    time. Either way the residual between a stamp k cells after an arrival takes the delay's mass from k h - h / 2
    to k h + h / 2 minutes (from nought to h / 2 in the same cell, where the at-once share is added).

    With g0 the lateness distribution is taken as given and nothing is fitted: the shares, the prediction and the
    chi-square are then what that distribution gives for this stamp. The distribution is returned last."""
    kmin, kmax, KE = -int(260 / h), int(420 / h), int(160 / h)
    G = kmax - kmin + 1
    assert align == "edge" or not par
    ko = np.clip((np.ceil(o / h) if align == "edge" else np.floor(o / h + 0.5)).astype(int), kmin, kmax) - kmin
    cls, ncl, rm, am = classes(rho, a, nr, na)
    kv = kernels(rm, am, h, KE, shape)
    nn = np.zeros((ncl, G)); nw = np.zeros((ncl, G))
    np.add.at(nn, (cls, ko), 1.0)
    np.add.at(nw, (cls, ko), wt)
    kk = np.arange(G)[:, None] - np.arange(KE + 1)[None, :]
    ok = kk >= 0
    kkc = np.where(ok, kk, 0)
    g = np.full(G, 1.0 / G)
    if par:
        mo = float(np.median(o)); so = float(np.quantile(o, 0.75) - np.quantile(o, 0.25)) / 1.349
        init = [(mo - 4.0, so, 1.0), (mo + 1.5 * so, 2.5 * so, 0.08), (mo + 4.0 * so, 4.0 * so, 0.03), (mo - so, 0.6 * so, 0.3)][:par]
        pm_, ps_, pw_ = (np.array(v, float) for v in zip(*init))
        pw_ = pw_ / pw_.sum()
        x = (np.arange(G) + kmin - 0.5) * h
        edges = (np.arange(G + 1) + kmin - 1) * h

        def mix():
            cdf = 0.5 * (1.0 + _erf((edges[None, :] - pm_[:, None]) / (ps_[:, None] * np.sqrt(2.0))))
            mass = np.diff(cdf, axis=1)
            mass[:, 0] += cdf[:, 0]; mass[:, -1] += 1.0 - cdf[:, -1]
            return pw_[:, None] * mass

        comp = mix(); g = comp.sum(0)
    zero = -kmin                              # cells at or below this index are on time
    if g0 is not None:
        g = g0
    for it in range(0 if g0 is not None else 1 if flat else iters):
        gn = np.zeros(G)
        for c in range(ncl):
            if nn[c].sum() == 0:
                continue
            jt = g[kkc] * kv[c][None, :] * ok
            s = jt.sum(1, keepdims=True)
            r = jt / np.where(s > 0, s, 1.0)
            gn += np.bincount(kkc.ravel(), weights=(nn[c][:, None] * r).ravel(), minlength=G)
        if par:
            gam = comp / np.maximum(comp.sum(0), 1e-300) * gn[None, :]
            nj = np.maximum(gam.sum(1), 1e-9)
            pw_ = nj / nj.sum(); pm_ = (gam * x[None, :]).sum(1) / nj
            ps_ = np.maximum(np.sqrt((gam * (x[None, :] - pm_[:, None]) ** 2).sum(1) / nj), h)
            comp = mix(); g = comp.sum(0)
        else:
            g = gn / gn.sum()
    latec = 0.0; laten = 0.0
    for c in range(ncl):
        jt = (kv[c][None, :] * ok) if flat else (g[kkc] * kv[c][None, :] * ok)
        s = jt.sum(1, keepdims=True)
        r = jt / np.where(s > 0, s, 1.0)
        plate = (r * (kkc > zero)).sum(1)
        laten += (nn[c] * plate).sum(); latec += (nw[c] * plate).sum()
    cdf_e = np.cumsum(kv, 1)
    need = np.clip(zero - np.arange(G), -1, KE)   # the earlier stamp is after the slot when the residual passes this many cells
    pm = np.zeros(ncl)
    exp_o = np.zeros(G)
    for c in range(ncl):
        pm[c] = (g * np.where(need < 0, 1.0, 1.0 - cdf_e[c][np.maximum(need, 0)])).sum()
        pc = np.convolve(g, kv[c])
        pc[G - 1] += pc[G:].sum()
        exp_o += nn[c].sum() * pc[:G]
    nbin = max(1, int(round(10.0 / h)))
    idx = np.arange(G) // nbin
    E = np.bincount(idx, weights=exp_o); O = np.bincount(idx, weights=nn.sum(0))
    big = E >= 10.0
    x2 = float(((O[big] - E[big]) ** 2 / E[big]).sum())
    if E[~big].sum() > 0:
        x2 += float((O[~big].sum() - E[~big].sum()) ** 2 / E[~big].sum())
    return 1.0 - laten / nn.sum(), latec / nw.sum(), pm[cls], (x2, int(big.sum()) + int(E[~big].sum() > 0)), g


def s1_golden(w, drv_cell="driver_dev", mu_cell="site_clerks", tail="mean", h=2.0, rows=None, flat=False, scale=1.0,
              floors=1.0, iters=45, nr=6, na=6, par=0, halves=False, shape=1.0, align="edge", stamp="earlier", stretch=None):
    """One reading of the two stamps: the on-time share and the late share of carriage by carrier and lane type, the
    three statistics of the two-stamp rows as this reading predicts them, and the chi-square of the earlier stamp's
    histogram (summed over carriers and lane types, with its bins).

    stamp says which stamp is deconvolved: "earlier" (the golden: the earlier of the two, whose residual is nil with
    the at-once chance where the handheld came first and otherwise falls at the two delays' rates together), "desk"
    (the check-in alone, by the desk's delay) or "handheld" (the confirmation alone, by the at-once share and the
    driver's delay); the lateness distribution a single stamp gives is then put through the earlier stamp's residual,
    and the three statistics and the histogram are the earlier stamp's under it. stretch = (driver, desk, at-once) multiplies
    the fitted mean driver delay, the fitted mean desk delay and the fitted at-once share (the forcing table only)."""
    lam, pi, mu = fit_delays(w, drv_cell, mu_cell, tail, rows, floors)
    lam, mu = lam * scale, mu * scale          # scale moves both fitted delay rates together (the forcing table only)
    if stretch is not None:
        lam, mu, pi = lam / stretch[0], mu / stretch[1], np.clip(pi * stretch[2], 0.0, 0.99)
    D = w["oP"] - w["oR"]
    if stamp == "earlier":
        o = np.minimum(w["oP"], w["oR"])
        rho = lam + mu
        a = np.where(D < 0, pi / (pi + (1 - pi) * lam / rho), 0.0)
    else:
        om, rho_m = np.minimum(w["oP"], w["oR"]), lam + mu
        a_m = np.where(D < 0, pi / (pi + (1 - pi) * lam / rho_m), 0.0)
        o, rho, a = (w["oR"], mu, np.zeros(w["n"])) if stamp == "desk" else (w["oP"], lam, pi)
    ont = np.zeros((C, 2)); late = np.zeros((C, 2))
    pred = np.zeros(w["n"])
    x2 = 0.0; nb = 0
    first = w["day"] < DAYS // 2
    for c in range(C):
        for t in (0, 1):
            m = (w["car"] == c) & (w["st"] == t)
            on = 0.0; la = 0.0
            for q in ([m & first, m & ~first] if halves else [m]):
                o_, l_, pred[q], (x2q, nbq), gq = deconvolve(o[q], rho[q], a[q], w["charge"][q], h=h, iters=iters, flat=flat, nr=nr, na=na, par=par, shape=shape, align=align)
                if stamp != "earlier":     # the reading's lateness distribution, tested on the earlier stamp
                    _, _, pred[q], (x2q, nbq), _ = deconvolve(om[q], rho_m[q], a_m[q], w["charge"][q], h=h, nr=nr, na=na, shape=shape, align=align, g0=gq)
                on += o_ * q.sum(); la += l_ * w["charge"][q].sum()
                x2 += x2q; nb += nbq
            ont[c, t], late[c, t] = on / m.sum(), la / w["charge"][m].sum()
    return ont, late, check_stat(w, pred), (x2, nb)


def check_stat(w, pred, o=None):
    """Three statistics of the two-stamp rows that no arrival time enters, as a model of arrival and stamps predicts
    them and as the record holds them, in points, each with the record's own standard error: the share of rows whose
    earlier stamp is after the slot end; that share's gap between one-clerk and two-clerk days at the same branch;
    and its gap between a driver's old and new handheld. pred is the model's probability, row by row, that the
    earlier stamp is after the slot end (o names another stamp where a reading deconvolves that one alone)."""
    obs = ((np.minimum(w["oP"], w["oR"]) if o is None else o) > 0).astype(float)
    pbar = obs.mean()
    out = {"level": (100 * pred.mean(), 100 * pbar, 100 * np.sqrt(pbar * (1 - pbar) / len(obs)))}
    for tag, cell, flag in (("one clerk less two", w["brn"], w["clerks"] == 1), ("old handheld less new", w["drv"] * 2 + w["st"], w["new"] == 0)):
        ng = int(cell.max()) + 1
        n1 = np.bincount(cell[flag], minlength=ng).astype(float); n0 = np.bincount(cell[~flag], minlength=ng).astype(float)
        ok = (n1 >= 15) & (n0 >= 15)
        wg = np.where(ok, n1 * n0 / np.maximum(n1 + n0, 1), 0.0)
        res = []
        for v in (pred, obs):
            m1 = np.bincount(cell[flag], weights=v[flag], minlength=ng) / np.maximum(n1, 1)
            m0 = np.bincount(cell[~flag], weights=v[~flag], minlength=ng) / np.maximum(n0, 1)
            res.append(100 * (wg * (m1 - m0)).sum() / wg.sum())
        var = m1 * (1 - m1) / np.maximum(n1, 1) + m0 * (1 - m0) / np.maximum(n0, 1)
        res.append(100 * np.sqrt((wg ** 2 * var).sum()) / wg.sum())
        out[tag] = tuple(res)
    return out


def by_group(w, late_row):
    """(on-time share, late share of carriage) by carrier and lane type from a late indicator or probability per row."""
    ont = np.zeros((C, 2)); late = np.zeros((C, 2))
    g = w["car"] * 2 + w["st"]
    n = np.bincount(g, minlength=2 * C)
    ont = 1.0 - np.bincount(g, weights=late_row, minlength=2 * C) / n
    late = np.bincount(g, weights=late_row * w["charge"], minlength=2 * C) / np.bincount(g, weights=w["charge"], minlength=2 * C)
    return ont.reshape(C, 2), late.reshape(C, 2)


def two_way_effects(w):
    """The gap between the stamps regressed on a driver effect (driver by handheld generation) and a desk effect
    (site by clerks on duty) by alternating means, 25 passes. The gap fixes the two sets of effects only up to a
    constant common to both. Returns the effects as the passes leave them, each set's cell counts and the cells."""
    D = w["oP"] - w["oR"]
    gd, gj = w["drv"] * 2 + w["new"], w["brn"] * 2 + (w["clerks"] - 1)
    al = np.zeros(2 * C * NDRV); be = np.zeros(2 * J)
    for _ in range(25):
        al, ca = gmean(D + be[gj], gd, len(al))
        be, cb = gmean(al[gd] - D, gj, len(be))
    return al, be, ca, cb, gd, gj


def two_way_shift(w):
    """The rigorous standard route: the gap regressed on driver and desk effects; the common constant set so that the
    promptest tenth of the cells carries no delay (the smaller of the two sets' tenth centiles is taken off both
    sets and an effect left below nought is set to nought); each stamp moved back by its own effect; the arrival
    read as the average of the two shifted stamps."""
    al, be, ca, cb, gd, gj = two_way_effects(w)
    shift = min(np.quantile(al[ca > 0], 0.10), np.quantile(be[cb > 0], 0.10))
    al = np.maximum(al - shift, 0.0); be = np.maximum(be - shift, 0.0)
    return al[gd], be[gj]


def residual_kernel(w, fit):
    """Row by row, the fitted distribution of the earlier stamp less the arrival: nil with chance a0 (the at-once
    chance where the handheld came first), otherwise falling at the two delays' rates together."""
    lam, pi, mu = fit
    D = w["oP"] - w["oR"]
    rho = lam + mu
    return rho, np.where(D < 0, pi / (pi + (1 - pi) * lam / rho), 0.0)


def stamp_tests(w, fit, lhat):
    """A row-by-row arrival estimate put back through the fitted delays. Returns the three statistics of the
    two-stamp rows as those arrivals and delays predict them (check_stat), and, by carrier and lane type, the
    chi-square of the earlier stamp's histogram in ten-minute bins against the histogram they give, with its bins
    (bins expecting fewer than ten rows are taken together)."""
    rho, a0 = residual_kernel(w, fit)
    o = np.minimum(w["oP"], w["oR"])
    pred = np.where(lhat > 0, 1.0, (1 - a0) * np.exp(rho * np.minimum(lhat, 0.0)))
    edges = np.arange(-260.0, 420.0 + 1e-9, 10.0)
    g = w["car"] * 2 + w["st"]
    ng = 2 * C
    n_g = np.bincount(g, minlength=ng).astype(float)
    cum = np.stack([np.bincount(g, weights=np.where(e >= lhat, 1.0 - (1 - a0) * np.exp(-rho * np.maximum(e - lhat, 0.0)), 0.0),
                                minlength=ng) for e in edges], 1)           # rows expected at or before each edge
    E = np.diff(np.concatenate([np.zeros((ng, 1)), cum, n_g[:, None]], 1), axis=1)
    O = np.zeros_like(E)
    np.add.at(O, (g, np.searchsorted(edges, o, side="left")), 1.0)
    x2 = np.zeros(ng); bins = np.zeros(ng, int)
    for q in range(ng):
        big = E[q] >= 10.0
        x2[q] = ((O[q][big] - E[q][big]) ** 2 / E[q][big]).sum()
        if E[q][~big].sum() > 0:
            x2[q] += (O[q][~big].sum() - E[q][~big].sum()) ** 2 / E[q][~big].sum()
        bins[q] = int(big.sum()) + int(E[q][~big].sum() > 0)
    return check_stat(w, pred), x2, bins


def two_way_matched(w, fit):
    """The two-way regression with its constant set by the record instead of by the promptest tenth: the effects as
    the passes leave them (no floor), the arrival read as the average of the two shifted stamps less a constant, and
    the constant set so that the share of earlier stamps after the slot end, as the fitted delays give it from those
    arrivals, equals the record's. Returns the arrival estimate, the two shifted stamps and the mean shift of each."""
    al, be, ca, cb, gd, gj = two_way_effects(w)
    sP, sR = w["oP"] - al[gd], w["oR"] - be[gj]
    base = 0.5 * (sP + sR)
    rho, a0 = residual_kernel(w, fit)
    obs = float((np.minimum(w["oP"], w["oR"]) > 0).mean())
    lo, hi = -120.0, 120.0
    for _ in range(60):
        c = 0.5 * (lo + hi)
        lh = base - c
        level = float(np.where(lh > 0, 1.0, (1 - a0) * np.exp(rho * np.minimum(lh, 0.0))).mean())
        lo, hi = (c, hi) if level > obs else (lo, c)        # a larger constant moves every arrival earlier
    return base - c, sP - c, sR - c, (float((al[gd] + c).mean()), float((be[gj] + c).mean()))


def s1_routes(w, fit):
    """Every other way of reading the two stamps, each as (on-time, late carriage share) by carrier and lane type."""
    oP, oR = w["oP"], w["oR"]
    om = np.minimum(oP, oR)
    D = oP - oR
    lam, pi, mu = fit
    r = {}
    r["P"] = by_group(w, (oP > 0).astype(float))
    r["R"] = by_group(w, (oR > 0).astype(float))
    r["min"] = by_group(w, (om > 0).astype(float))
    al, be = two_way_shift(w)
    r["shift"] = by_group(w, ((0.5 * ((oP - al) + (oR - be))) > 0).astype(float))
    ma = (1 - pi) / lam; mbb = 1.0 / mu
    r["generous"] = by_group(w, (np.minimum(oP - ma, oR - mbb) > 0).astype(float))
    rho = lam + mu
    a0 = np.where(D < 0, pi / (pi + (1 - pi) * lam / rho), 0.0)
    r["meanres"] = by_group(w, ((om - (1 - a0) / rho) > 0).astype(float))   # the one-step fix: the earlier stamp less its mean residual
    for cut in (20, 45):
        keep = np.abs(D) <= cut
        g = w["car"] * 2 + w["st"]
        nk = np.bincount(g[keep], minlength=2 * C)
        lt = (om > 0).astype(float)
        ont = 1.0 - np.bincount(g[keep], weights=lt[keep], minlength=2 * C) / nk
        lc = np.bincount(g[keep], weights=(lt * w["charge"])[keep], minlength=2 * C) / np.bincount(g[keep], weights=w["charge"][keep], minlength=2 * C)
        r["cut%d" % cut] = (ont.reshape(C, 2), lc.reshape(C, 2))
    return r, (al, be)


# ============================================================ S2: the loss the door never counted
def _fit_cluster(X, y, bid, nb, k=C):
    """Least squares with its covariance clustered on the branch: the first k coefficients, their covariance, and
    each branch's influence on them."""
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    A = np.linalg.pinv(X.T @ X)
    e = y - X @ b
    sc = np.stack([np.bincount(bid, weights=X[:, q] * e, minlength=nb) for q in range(X.shape[1])], 1)
    psi = sc @ A
    return b[:k], (psi.T @ psi)[:k, :k], psi[:, :k]


def _wald(b, V):
    """A Wald chi-square of b against nil and its degrees of freedom (the rank of V)."""
    return float(b @ np.linalg.pinv(V) @ b), int(np.linalg.matrix_rank(V))


def s2_golden(w, controls="SK", weight=False, drop_first=False, trim=False, diff=False, level="bc", primary_only=False, mask=None,
              wpow=0.5, cyc=False, common=False, bycat=False, apart=None, cov=False, test=False):
    """The delivery coefficient of the count losses at the by-exception branches, by carrier: within each branch and
    category the loss, and each carrier's deliveries, are taken net of what moves with sales and stock there, and
    the pooled remainder is regressed. mask runs the same estimator on another set of branches; cov returns the
    coefficients with their covariance clustered on the branch. The other switches are the rebuilds of the battery:
    a trend beside sales and stock (controls "SKt"), the per-unit-sold form (weight with wpow 1), count-cycle effects
    by category (cyc), sales and stock slopes common to a category (common), the fit category by category (bycat),
    and the carriers taken apart (apart "main": all of a branch's deliveries on its main carrier; apart "alone": each
    carrier's deliveries on their own). test returns the chi-square that takes an apart model against the joint fit."""
    ex = w["ex"] if mask is None else mask
    S, K, Y = w["S"][ex], w["K"][ex], w["Y"][ex].astype(float)
    Uc = np.moveaxis(w["Uc"][:, ex], 0, -1)            # (Jx, cat, win, C)
    prim, sec = w["region"][ex], w["second"][ex]
    if primary_only:
        keep = (w["second"][ex] < 0)
        S, K, Y, Uc, prim, sec = S[keep], K[keep], Y[keep], Uc[keep], prim[keep], sec[keep]
    if drop_first:
        S, K, Y, Uc = S[..., 1:], K[..., 1:], Y[..., 1:], Uc[..., 1:, :]
    wk = Uc.sum((0, 2)) / Uc.sum((0, 1, 2))            # each category's share of a carrier's deliveries (cat, C)
    if diff:
        S, K, Y, Uc = np.diff(S, axis=-1), np.diff(K, axis=-1), np.diff(Y, axis=-1), np.diff(Uc, axis=-2)
    ncat = S.shape[1]
    if level == "b":                                   # one set of slopes per branch, categories stacked
        sh = S.shape
        S = S.reshape(sh[0], 1, -1); K = K.reshape(sh[0], 1, -1); Y = Y.reshape(sh[0], 1, -1)
        Uc = Uc.reshape(sh[0], 1, sh[1] * sh[2], C)
        cat = np.tile(np.repeat(np.arange(sh[1]), sh[2]), (sh[0], 1)).reshape(sh[0], 1, -1)
    nb, nw = S.shape[0], S.shape[-1]
    cols = [np.ones_like(S)] if not diff else []
    if not common:
        cols.append(S)
        if "K" in controls:
            cols.append(K)
        if "t" in controls:
            cols.append(np.broadcast_to(np.arange(nw, dtype=float), S.shape).copy())
    if level == "b":
        for k in range(1, NCAT):
            cols.append((cat == k).astype(float))
    Z = np.stack(cols, -1)                             # (.., win, p)
    wgt = np.maximum(np.abs(S), 1.0) ** (-wpow) if weight else np.ones_like(S)
    Zw = Z * wgt[..., None]
    ZtZ = np.einsum("...wp,...wq->...pq", Zw, Zw)
    inv = np.linalg.pinv(ZtZ)

    def resid(v):
        vw = v * wgt
        b = np.einsum("...pq,...wq,...w->...p", inv, Zw, vw)
        return vw - np.einsum("...wp,...p->...w", Zw, b)

    ry = resid(Y).ravel()
    ru = np.stack([resid(Uc[..., c]).ravel() for c in range(C)], 1)
    bid = np.repeat(np.arange(nb), ry.size // nb)
    X = ru
    if apart == "main":                                # a branch's whole deliveries, on its main carrier
        X = np.stack([ru.sum(1) * (prim[bid] == c) for c in range(C)], 1)
        if test:
            b12, V12, _ = _fit_cluster(np.concatenate([X, ru], 1), ry, bid, nb, k=2 * C)
            return _wald(b12[C:], V12[C:, C:])
    if apart == "alone" and test:                      # at the branches a carrier serves, do the others' deliveries add nothing
        out = []
        for c in range(C):
            rows_ = ((prim == c) | (sec == c))[bid]
            oth = [q for q in range(C) if q != c and np.abs(ru[rows_, q]).sum() > 0]
            bq, Vq, _ = _fit_cluster(ru[rows_][:, [c] + oth], ry[rows_], bid[rows_], nb, k=1 + len(oth))
            out.append(_wald(bq[1:], Vq[1:, 1:]))
        return out
    if common:                                         # sales and stock slopes common to a category, a level per branch and category
        rs, rk = resid(S), resid(K)
        ext = []
        for k in range(ncat):
            for v in (rs, rk):
                z = np.zeros_like(v); z[:, k] = v[:, k]; ext.append(z.ravel())
        X = np.concatenate([X, np.stack(ext, 1)], 1)
    if cyc:                                            # a count-cycle effect by category, through each unit's own projection
        M = (np.eye(nw)[None, None] - np.einsum("...wp,...pq,...vq->...wv", Zw, inv, Zw)) * wgt[..., None, :]
        Xd = np.zeros((nb, ncat, nw, ncat * nw))
        for k in range(ncat):
            Xd[:, k, :, k * nw:(k + 1) * nw] = M[:, k]
        X = np.concatenate([X, Xd.reshape(-1, ncat * nw)], 1)
    cid = (np.arange(ry.size) // nw) % ncat
    if trim:
        cap = np.quantile(np.abs(ry), 0.99)
        k2 = np.abs(ry) <= cap
        ry, X, bid, cid = ry[k2], X[k2], bid[k2], cid[k2]
    if bycat:                                          # six coefficients per category, weighted by the category's deliveries
        beta = np.zeros(C); psi = np.zeros((nb, C))
        for k in range(ncat):
            r = cid == k
            bk, _, pk = _fit_cluster(X[r], ry[r], bid[r], nb)
            beta += wk[k] * bk; psi += pk * wk[k][None, :]
        V = psi.T @ psi
    elif apart == "alone":
        beta = np.array([(X[:, c] @ ry) / (X[:, c] @ X[:, c]) for c in range(C)])
        psi = np.stack([np.bincount(bid, weights=X[:, c] * (ry - beta[c] * X[:, c]), minlength=nb) / (X[:, c] @ X[:, c]) for c in range(C)], 1)
        V = psi.T @ psi
    else:
        beta, V, _ = _fit_cluster(X, ry, bid, nb)
    return (beta, V) if cov else beta


def wald(w, cut, mask):
    """A threshold in place of the fit: heavy-delivery windows against light ones, by the branches' main carrier."""
    out = np.zeros(C)
    for c in range(C):
        m = mask & (w["region"] == c)
        Sm, Ym, Um = w["S"][m], w["Y"][m].astype(float), w["Uc"][:, m].sum(0)
        ratio = Um / Sm
        hi, lo = ratio > cut, ratio < 1.0 / cut
        out[c] = ((Ym[hi] / Sm[hi]).mean() - (Ym[lo] / Sm[lo]).mean()) / (ratio[hi].mean() - ratio[lo].mean())
    return out


def pooled(w, mask):
    """A pooled regression with no branch structure: loss on each carrier's deliveries, sales and stock by category."""
    S, K, Y = w["S"][mask], w["K"][mask], w["Y"][mask].astype(float)
    Uc = np.moveaxis(w["Uc"][:, mask], 0, -1)
    catS = np.zeros(S.shape + (NCAT,)); catK = np.zeros(S.shape + (NCAT,))
    for k in range(NCAT):
        catS[:, k, :, k] = S[:, k, :]; catK[:, k, :, k] = K[:, k, :]
    X = np.concatenate([Uc.reshape(-1, C), catS.reshape(-1, NCAT), catK.reshape(-1, NCAT), np.ones((S.size, 1))], 1)
    b, *_ = np.linalg.lstsq(X, Y.ravel(), rcond=None)
    return b[:C]


def stock_term(w):
    """At the counting branches, where every transit loss is booked at the door: the count loss per unit of stock held
    at given sales, within branch and category (coefficient per 1,000 units held, and its t ratio)."""
    m = ~w["ex"]
    S, K, Y = w["S"][m], w["K"][m], w["Y"][m].astype(float)
    d = lambda v: (v - v.mean(-1, keepdims=True)).ravel()
    X = np.stack([d(S), d(K)], 1)
    b, *_ = np.linalg.lstsq(X, d(Y), rcond=None)
    r = d(Y) - X @ b
    cov = np.linalg.inv(X.T @ X) * (r @ r) / (len(r) - 2 - S.shape[0] * S.shape[1])
    return 1000 * b[1], b[1] / np.sqrt(cov[1, 1])


def stock_term_cluster(w):
    """The same coefficient with its t ratio on errors clustered on the branch."""
    m = ~w["ex"]
    S, K, Y = w["S"][m], w["K"][m], w["Y"][m].astype(float)
    d = lambda v: (v - v.mean(-1, keepdims=True)).ravel()
    bid = np.repeat(np.arange(S.shape[0]), S[0].size)
    b, V, _ = _fit_cluster(np.stack([d(S), d(K)], 1), d(Y), bid, S.shape[0], k=2)
    return 1000 * b[1], b[1] / np.sqrt(V[1, 1])


def s2_routes(w):
    """Every other reading of the loss at the by-exception branches, units lost per unit delivered, by carrier."""
    ex = w["ex"]
    U_x = w["Uc"][:, ex].sum((1, 2, 3)); U_d = w["Uc"][:, ~ex].sum((1, 2, 3))
    r = {}
    bd = w["door"][:, ~ex].sum((1, 2, 3)) / U_d
    r["door"] = bd                                     # the door count where the branch counts (every route has it)
    r["booked"] = np.zeros(C)                          # the by-exception branches book no shortage
    r["transfer"] = bd.copy()                          # the counting branches' rate carried over
    r["claims"] = w["claims"][:, ex].sum((1, 2, 3)) / U_x
    prim = w["region"]
    Yx = np.array([w["Y"][ex & (prim == c)].sum() for c in range(C)], float)
    Sx = np.array([w["S"][ex & (prim == c)].sum() for c in range(C)])
    Ux = np.array([w["Uc"][:, ex & (prim == c)].sum() for c in range(C)])
    r["all_loss"] = Yx / Ux                            # every unit the counts lost, charged to the deliveries
    base = w["Y"][~ex].sum() / w["S"][~ex].sum()
    r["excess"] = (Yx / Sx - base) * Sx / Ux           # the one-step fix: the excess over the counting branches' loss per unit sold
    r["pooled"] = pooled(w, ex)
    for cut in (1.25, 1.5):
        r["wald%s" % cut] = wald(w, cut, ex)
    r["sales_only"] = s2_golden(w, controls="S")          # the fit with no stock term
    return r


# ============================================================ the decision's figures
def charge_rate(late, loss_d, loss_x, W):
    """The service failure charge as a percentage of carriage: the late credit plus the transit loss liability."""
    loss = np.stack([loss_d, loss_x], 1)
    return 100.0 * (CREDIT * (W * late).sum(1) + LOSS * (W * loss).sum(1)) / W.sum(1)


def figures_for(ont, late, lx, ld, W26, W27, N):
    """Every figure the answer blocks will state, on one reading of the stamps and one of the by-exception loss."""
    f = {}
    r27 = charge_rate(late, ld, lx, W27)
    r26 = charge_rate(late, ld, lx, W26)
    for c in range(C):
        f[NAMES[c]] = float(r27[c])
        f["R26_" + NAMES[c]] = float(r26[c])
    ot = 100.0 * (ont * N).sum(1) / N.sum(1)
    f["OT_K2"], f["OT_K4"] = float(ot[1]), float(ot[3])
    f["LX_K3"], f["LX_K5"] = float(1000 * lx[2]), float(1000 * lx[4])
    return f


def chi2_point(df, z=2.3263):
    """The 1 per cent point of chi-square on df degrees of freedom (Wilson and Hilferty)."""
    return df * (1.0 - 2.0 / (9.0 * df) + z * math.sqrt(2.0 / (9.0 * df))) ** 3


def cells_moved(w, fit, fit0):
    """How many of the golden's delay cells (a rate and an at-once share per driver and handheld generation, a rate
    per site and clerks on duty) a rebuild's delays leave changed."""
    gd, gm = w["drv"] * 2 + w["new"], w["brn"] * 2 + (w["clerks"] - 1)
    n = 0
    for v, v0, g in ((fit[0], fit0[0], gd), (fit[1], fit0[1], gd), (fit[2], fit0[2], gm)):
        ch = (np.abs(v - v0) > 1e-9 * np.abs(v0)).astype(float)
        n += int((np.bincount(g, weights=ch) > 0).sum())
    return n


def gap_shape(w):
    """The spread of each side of the gap inside the golden's cells (its coefficient of variation, 1 for an
    exponential), and the Weibull shape with that coefficient of variation over both sides."""
    D = w["oP"] - w["oR"]
    cvs = []; dev = []
    for m, g in ((D > 0, w["drv"] * 2 + w["new"]), (D < 0, w["brn"] * 2 + (w["clerks"] - 1))):
        x, gg = np.abs(D[m]), g[m]
        mean, cnt = gmean(x, gg, int(gg.max()) + 1)
        ok = cnt[gg] >= 40
        d = (x[ok] / mean[gg][ok] - 1.0) ** 2
        cvs.append(float(np.sqrt(d.mean()))); dev.append(d)
    cv = float(np.sqrt(np.concatenate(dev).mean()))
    lo, hi = 0.5, 2.0
    for _ in range(60):
        k = 0.5 * (lo + hi)
        c = math.sqrt(math.gamma(1 + 2 / k) / math.gamma(1 + 1 / k) ** 2 - 1)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return cvs, 0.5 * (lo + hi)


FIG_IDS = ["OT_K2", "OT_K4", "LX_K3", "LX_K5"]
R26_IDS = ["R26_" + m for m in NAMES]          # the same charge on the 2026 lane mix: printed for the note, never graded


def main():
    w = world()
    g = w["car"] * 2 + w["st"]
    W26 = np.bincount(g, weights=w["charge"], minlength=2 * C).reshape(C, 2)
    N = np.bincount(g, minlength=2 * C).reshape(C, 2).astype(float)
    W27 = W26 * PLAN
    ex = w["ex"]
    # ---- truth
    t_ont, t_late = by_group(w, (w["L"] > 0).astype(float))
    t_lx = w["short"][:, ex].sum((1, 2, 3)) / w["Uc"][:, ex].sum((1, 2, 3))
    t_ld = w["short"][:, ~ex].sum((1, 2, 3)) / w["Uc"][:, ~ex].sum((1, 2, 3))
    # ---- the golden and its battery. Each estimator's conventions are moved one at a time (and a few together), and
    # a rebuild sets the bands only where the data do not reject it: a delay-cell rebuild by the gap's own likelihood
    # (twice the log-likelihood it gives up against the 1 per cent point of chi-square on the cells it moves), every
    # reading of the stamps by the three statistics of the two-stamp rows (2.576 standard errors), a lateness family
    # by the earlier stamp's histogram, and a rebuild of the loss fit by its reading at the counting branches, where
    # the true value is nil (a chi-square on six carriers, clustered on the branch), or by the joint fit it nests in.
    # A reading that deconvolves one stamp alone is tested on the earlier stamp (the statistics and the histogram its
    # lateness distribution gives there). A grid with a cell centred on the slot end is tested like every other reading,
    # by the statistics: its cells read the stamps of the first half cell after the slot end as not after it.
    cvs, shp = gap_shape(w)
    odd = (w["day"] % 2 == 1)
    V1 = [("the golden", dict()),
          ("driver cells drawn toward the carrier's, weights from the cells' own spread", dict(drv_cell="driver_dev_eb")),
          ("driver cells drawn toward the carrier's, fixed weights", dict(drv_cell="driver_dev_shrunk")),
          ("driver cells by lane type as well", dict(drv_cell="driver_dev_lane")),
          ("desk cells drawn toward the lane type's, weights from the cells' own spread", dict(mu_cell="site_eb")),
          ("desk cells by half-year as well", dict(mu_cell="site_clerks_half")),
          ("thin-cell floors halved", dict(floors=0.5)),
          ("delay rates from the median", dict(tail="median")),
          ("delay rates from the trimmed mean", dict(tail="trim")),
          ("delays of a Weibull shape fitted to the gap", dict(shape=shp)),
          ("grid of 1 minute", dict(h=1.0)),
          ("grid of 3 minutes", dict(h=3.0)),
          ("25 iterations", dict(iters=25)),
          ("100 iterations", dict(iters=100)),
          ("kernel classes 3 by 3", dict(nr=3, na=3)),
          ("kernel classes 10 by 10", dict(nr=10, na=10)),
          ("lateness fitted half-year by half-year", dict(halves=True)),
          ("lateness a mixture of three normals", dict(par=3, iters=200)),
          ("grid of 3 minutes with the trimmed mean", dict(h=3.0, tail="trim")),
          ("driver and desk cells both drawn toward their pools", dict(drv_cell="driver_dev_eb", mu_cell="site_eb")),
          ("delays fitted on the odd days", dict(rows=odd)),
          ("delays fitted on the even days", dict(rows=~odd)),
          ("thin-cell floors doubled", dict(floors=2.0)),
          ("desk cells drawn toward the lane type's, a fixed weight of 60 gaps", dict(mu_cell="site_shrunk")),
          ("driver cells with the handheld generations together", dict(drv_cell="driver")),
          ("driver cells pooled to carrier and handheld generation", dict(drv_cell="carrier_dev")),
          ("desk cells with one and two clerks together", dict(mu_cell="site")),
          ("desk cells pooled to lane type and clerks", dict(mu_cell="lane_clerks")),
          ("lateness one normal", dict(par=1, iters=100)),
          ("lateness a mixture of two normals", dict(par=2, iters=200)),
          ("grid of half a minute", dict(h=0.5)),
          ("grid of half a minute, a cell centred on the slot end and counted on time", dict(h=0.5, align="node")),
          ("grid of 1 minute, a cell centred on the slot end and counted on time", dict(h=1.0, align="node")),
          ("grid of 2 minutes, a cell centred on the slot end and counted on time", dict(align="node")),
          ("the check-in alone, deconvolved by the desk's delay", dict(stamp="desk")),
          ("the confirmation alone, deconvolved by the driver's delay", dict(stamp="handheld"))]
    assert all(len(name) <= 76 for name, _ in V1)
    fit = fit_delays(w)
    ll0 = gap_loglik(w, fit)
    dkeys = ("drv_cell", "mu_cell", "tail", "rows", "floors")
    s1 = []; adm1 = []; why1 = []
    for name, v in V1:
        res = s1_golden(w, **v)
        fv = fit_delays(w, **{k: x for k, x in v.items() if k in dkeys})
        lr, mv = 2.0 * (ll0 - gap_loglik(w, fv)), cells_moved(w, fv, fit)
        zmax = max(abs(p_ - o_) / se for p_, o_, se in res[2].values())
        x2, nb = res[3]
        why = []
        if mv > 0 and lr > chi2_point(mv):
            why.append("the gap's likelihood gives up %.0f against %.0f on %d cells" % (lr, chi2_point(mv), mv))
        if zmax > 2.576:
            why.append("a two-stamp statistic misses by %.1f standard errors" % zmax)
        par = v.get("par", 0)
        if par:
            df = nb - 12 * (3 * par - 1)
            if x2 > chi2_point(df):
                why.append("the earlier stamp's histogram: chi-square %.0f on %d against %.0f" % (x2, df, chi2_point(df)))
            else:
                why.append("ok: histogram chi-square %.0f on %d against %.0f" % (x2, df, chi2_point(df)))
        if v.get("stamp"):                             # a single stamp's lateness distribution, tested on the earlier stamp
            df = nb - 12
            why.append("%sthe earlier stamp's histogram under its lateness distribution: chi-square %.0f on %d against %.0f" % (
                "" if x2 > chi2_point(df) else "ok: ", x2, df, chi2_point(df)))
        if v.get("align") == "node":                   # what the centred cell does to the record's own stamps
            hh = v.get("h", 2.0)
            om_ = np.minimum(w["oP"], w["oR"])
            why.append("%sits cells put %.3f points of the earlier stamps on the other side of the slot end" % (
                "" if zmax > 2.576 else "ok: ", 100.0 * float(((om_ > 0) & (om_ < hh / 2.0)).mean())))
        s1.append(res); adm1.append(not [x for x in why if not x.startswith("ok")])
        why1.append("; ".join(why) if why else "gap %.0f on %d cells, check %.1f" % (lr, mv, zmax))
    V2 = [("the golden", dict()),
          ("weighted by sales", dict(weight=True)),
          ("weighted by sales, first cycle out", dict(weight=True, drop_first=True)),
          ("first cycle out", dict(drop_first=True)),
          ("trimmed", dict(trim=True)),
          ("first differences", dict(diff=True)),
          ("single-carrier branches", dict(primary_only=True)),
          ("weighted by sales, trimmed", dict(weight=True, trim=True)),
          ("first differences, trimmed", dict(diff=True, trim=True)),
          ("single-carrier branches, weighted by sales", dict(primary_only=True, weight=True)),
          ("first cycle out, trimmed", dict(drop_first=True, trim=True)),
          ("per unit sold", dict(weight=True, wpow=1.0)),
          ("a trend beside sales and stock", dict(controls="SKt")),
          ("count-cycle effects by category", dict(cyc=True)),
          ("fitted category by category", dict(bycat=True)),
          ("slopes by branch, categories stacked", dict(level="b")),
          ("slopes by branch, trimmed", dict(level="b", trim=True)),
          ("slopes by branch, weighted by sales", dict(level="b", weight=True)),
          ("sales and stock slopes common to a category", dict(common=True)),
          ("no stock term", dict(controls="S")),
          ("a branch's deliveries on its main carrier", dict(apart="main")),
          ("each carrier's deliveries on their own", dict(apart="alone"))]
    s2 = []; adm2 = []; why2 = []; name2 = []
    for name, v in V2:
        b = s2_golden(w, **v)
        chi, df = _wald(*s2_golden(w, mask=~ex, cov=True, **v))
        why = "counting branches %.1f against %.1f" % (chi, chi2_point(df))
        ok = chi <= chi2_point(df)
        if v.get("apart") == "main":
            c2, d2 = s2_golden(w, test=True, **v)
            ok = ok and c2 <= chi2_point(d2)
            why += "; against the joint fit %.0f on %d" % (c2, d2)
        if v.get("apart") == "alone":
            tests = s2_golden(w, test=True, **v)
            ok = ok and all(c2 <= chi2_point(d2) for c2, d2 in tests)
            why += "; the other carriers' deliveries at the same branches %.0f to %.0f on 5" % (min(t[0] for t in tests), max(t[0] for t in tests))
        s2.append(b); adm2.append(ok); why2.append(why); name2.append(name)
    # two more rebuilds of the second estimator: the heavy-against-light contrast less its own reading at the counting
    # branches, where every transit loss is booked at the door and the contrast should read nothing
    for cut in (1.25, 1.5):
        s2.append(wald(w, cut, ex) - wald(w, cut, ~ex)); adm2.append(True); name2.append("heavy against light at %.2f, less its counting-branch reading" % cut)
        why2.append("its counting-branch reading is taken out by construction")
    waldcal = s2[len(V2)]
    a1 = [i for i in range(len(s1)) if adm1[i]]
    a2 = [i for i in range(len(s2)) if adm2[i]]
    r2 = s2_routes(w)
    r2["waldcal"] = waldcal
    g_ld = r2["door"]
    r1, (al, be) = s1_routes(w, fit)
    f_ont, f_late, f_chk, f_gof = s1_golden(w, flat=True)
    r1["flat"] = (f_ont, f_late)
    lh_m, sP_m, sR_m, shifts_m = two_way_matched(w, fit)
    r1["matched"] = by_group(w, (lh_m > 0).astype(float))
    r1["gold"] = (s1[0][0], s1[0][1])
    r2["gold"] = s2[0]
    D = w["oP"] - w["oR"]
    tie = np.abs(D) <= 2.0
    r1["ties"] = by_group({**w, "car": w["car"][tie], "st": w["st"][tie], "charge": w["charge"][tie]},
                          (np.minimum(w["oP"], w["oR"])[tie] > 0).astype(float))

    def F(k1, k2):
        return figures_for(r1[k1][0], r1[k1][1], r2[k2], g_ld, W26, W27, N)

    truth = figures_for(t_ont, t_late, t_lx, t_ld, W26, W27, N)
    gold = F("gold", "gold")
    # the family is every admitted reading of the stamps crossed with every admitted fit of the loss
    fam = [figures_for(s1[i][0], s1[i][1], s2[k], g_ld, W26, W27, N) for i in a1 for k in a2]
    lat = {"S1": F("min", "gold"), "S2": F("gold", "transfer"), "S1+S2": F("min", "transfer")}
    named = {"direct": F("P", "booked"), "rigorous": F("shift", "transfer")}
    runs = {
        "generous": F("generous", "all_loss"),
        "generous:rowwise": F("flat", "pooled"),
        "generous:baseline": F("shift", "excess"),
        "generous:flat_only": F("flat", "gold"),
        "generous:shift_only": F("shift", "gold"),
        "generous:meanres_only": F("meanres", "gold"),
        "generous:pooled_only": F("gold", "pooled"),
        "generous:excess_only": F("gold", "excess"),
        "hedge": F("P", "booked"),
        "hedge:earlier": F("min", "claims"),
        "hedge:desk": F("R", "booked"),
        "cutoff": F("cut20", "wald1.25"),
        "cutoff:45": F("cut45", "wald1.5"),
        "cutoff:ties": F("ties", "transfer"),
        "cutoff:wald_only": F("gold", "wald1.25"),
        "calibrated": F("shift", "waldcal"),
        "calibrated:earlier": F("min", "waldcal"),
        "calibrated:matched": F("matched", "waldcal"),
        "calibrated:matched_only": F("matched", "gold"),
    }
    sides = {"S1": {"over": F("generous", "gold"), "under": lat["S1"]}, "S2": {"over": F("gold", "all_loss"), "under": lat["S2"]}}
    ofs = {"S1": F("meanres", "gold"), "S2": F("gold", "excess")}

    # ---- the falsification check: three statistics of the two-stamp rows, each model's own prediction against the record
    def miss(chk):
        return sum(abs(v[0] - v[1]) for v in chk.values())

    g_chk = s1[0][2]
    om = np.minimum(w["oP"], w["oR"])
    rivals = {}
    for k, x in (("carrier stamp is the arrival", w["oP"]), ("desk stamp is the arrival", w["oR"]), ("earlier stamp is the arrival", om)):
        rivals[k] = miss(check_stat(w, np.full(w["n"], float((x > 0).mean()))))
    that = 0.5 * ((w["oP"] - al) + (w["oR"] - be))
    rivals["gap regressed on driver and desk, stamps shifted"] = miss(check_stat(w, ((that + np.minimum(al, be)) > 0).astype(float)))
    rivals["delay model applied row by row"] = miss(f_chk)
    # Every rival that files an arrival row by row is put back through the fitted delays: what the three statistics
    # and the earlier stamp's histogram would be if those were the arrivals. A rival is refused on the statistics
    # (2.576 standard errors of the record) or on the histogram (its chi-square against the 1 per cent point on the
    # bins less the twelve totals); the check's score is the larger of the two as a share of its refusal level.
    lam_f, pi_f, mu_f = fit
    rho_f, a0_f = residual_kernel(w, fit)
    arrivals = {"carrier stamp is the arrival": w["oP"], "desk stamp is the arrival": w["oR"], "earlier stamp is the arrival": om,
                "earlier stamp less its mean residual": om - (1 - a0_f) / rho_f,
                "both mean delays taken off, the earlier of the two": np.minimum(w["oP"] - (1 - pi_f) / lam_f, w["oR"] - 1.0 / mu_f),
                "gap regressed on driver and desk, promptest tenth at nought": that,
                "gap regressed on driver and desk, constant matched to the record": lh_m,
                "the world's own arrivals": w["L"]}
    tests = {k: stamp_tests(w, fit, x) for k, x in arrivals.items()}

    def zs(chk):
        return [(p_ - o_) / se_ for p_, o_, se_ in chk.values()]

    def ratio(chk, x2, df):
        return max(max(abs(z) for z in zs(chk)) / 2.576, x2 / chi2_point(df))

    g_ratio = ratio(g_chk, s1[0][3][0], s1[0][3][1] - 12)
    ratios = {k: ratio(chk, float(x2.sum()), int(bins.sum()) - 12) for k, (chk, x2, bins) in tests.items() if k != "the world's own arrivals"}
    ratios["delay model applied row by row"] = ratio(f_chk, f_gof[0], f_gof[1] - 12)
    fals = {"check": "the two-stamp rows, which no arrival time enters, read two ways and scored as a share of the refusal level "
                     "(1 or more is a refusal): three statistics (the share of rows whose earlier stamp is after the slot end, "
                     "that share's gap between one-clerk and two-clerk days at the same branch, its gap between the same driver's "
                     "old and new handheld), each as the estimator's arrivals and the fitted delays give it, against 2.576 standard "
                     "errors of the record; and the earlier stamp's histogram in ten-minute bins against the one they give, its "
                     "chi-square against the 1 per cent point; the score is the larger of the two",
            "observes_target": False, "truth": 0.0, "golden": g_ratio, "rivals": ratios}

    members = {}
    for m in NAMES:
        members[m] = {"lines": LINES, "truth": truth[m], "golden": gold[m], "family": [f[m] for f in fam],
                      "routes": {"direct": named["direct"][m], "rigorous": named["rigorous"][m]}}
    run_routes = {k: {m: v[m] for m in NAMES} for k, v in runs.items()}

    def figure(fid, block, ecf=False):
        d = {"id": fid, "block": block, "weight": 1.0, "golden": gold[fid], "family": [f[fid] for f in fam],
             "lattice": {k: v[fid] for k, v in lat.items()},
             "routes": dict({"rigorous": named["rigorous"][fid]}, **{k: v[fid] for k, v in runs.items()})}
        if ecf:
            d["ecf"] = True
        return d

    figures = [figure("OT_K2", "component"), figure("OT_K4", "component"), figure("LX_K3", "component"), figure("LX_K5", "component")]
    figures += [{"id": "R27_" + m, "block": "ask", "weight": 1.0, "member": m} for m in NAMES]
    spec = {
        "task": "task31", "call": "lines", "members": members,
        "stumps": {
            "S1": {"axis": "when", "opens": "K2",
                   "said_out_loud": "Neither stamp is the arrival: the driver's confirmation and the desk's check-in each trail it "
                                    "by their own delay, and the gap between them, which no arrival time enters, shows how long each one runs.",
                   "steps_left": 4, "precedents": ["L56", "L57", "N40"],
                   "sides": {"over": {m: sides["S1"]["over"][m] for m in NAMES}, "under": {m: sides["S1"]["under"][m] for m in NAMES}},
                   "one_fact_shortcut": {"members": {m: ofs["S1"][m] for m in NAMES}, "component": ofs["S1"]["OT_K2"]}},
            "S2": {"axis": "who", "opens": "K3",
                   "said_out_loud": "The branches that receive by exception book no shortage, so what their carriers lose in transit sits in "
                                    "the category stock counts with the branch's own shrinkage, and moves with what was delivered in each count window.",
                   "steps_left": 4, "precedents": ["N10", "L03", "L43"],
                   "sides": {"over": {m: sides["S2"]["over"][m] for m in NAMES}, "under": {m: sides["S2"]["under"][m] for m in NAMES}},
                   "one_fact_shortcut": {"members": {m: ofs["S2"][m] for m in NAMES}, "component": ofs["S2"]["LX_K5"]}},
        },
        "lattice": {k: {m: v[m] for m in NAMES} for k, v in lat.items()},
        "falsification": fals, "run_routes": run_routes, "figures": figures,
    }
    # ---- what the note quotes
    np.set_printoptions(precision=3, suppress=True, linewidth=170)

    def line(tag, f, ids=NAMES):
        print("%-34s %s" % (tag, "  ".join("%7.3f" % f[i] for i in ids)))

    print("2027 service failure charge, per cent of carriage      " + "  ".join("%7s" % m for m in NAMES))
    line("truth", truth); line("golden", gold)
    print("%-34s %s" % ("family spread", "  ".join("%7.3f" % max(abs(f[m] - gold[m]) for f in fam) for m in NAMES)))
    print("the battery: %d readings of the stamps (%d admitted) and %d fits of the loss (%d admitted); the family is their cross, %d rebuilds" % (
        len(s1), len(a1), len(s2), len(a2), len(fam)))
    print("delays' form: coefficient of variation of the gap's sides inside the golden's cells, driver side %.3f, desk side %.3f (an exponential's is 1); "
          "Weibull shape fitted %.3f" % (cvs[0], cvs[1], shp))

    def otc_(o):
        return 100.0 * (o * N).sum(1) / N.sum(1)

    print("readings of the stamps: on-time share at the gate K1 to K6, the 2027 rate with the golden's loss fit K1 to K6")
    for i, (name, v) in enumerate(V1):
        f = figures_for(s1[i][0], s1[i][1], s2[0], g_ld, W26, W27, N)
        print("  %-8s %-78s %s | %s | %s" % ("admitted" if adm1[i] else "REJECTED", name, " ".join("%6.2f" % x for x in otc_(s1[i][0])),
              " ".join("%6.3f" % f[m] for m in NAMES), why1[i]))
    print("fits of the by-exception loss: units lost per 1,000 K1 to K6, the 2027 rate with the golden's reading of the stamps K1 to K6")
    for i in range(len(s2)):
        f = figures_for(s1[0][0], s1[0][1], s2[i], g_ld, W26, W27, N)
        print("  %-8s %-78s %s | %s | %s" % ("admitted" if adm2[i] else "REJECTED", name2[i], " ".join("%6.2f" % (1000 * x) for x in s2[i]),
              " ".join("%6.3f" % f[m] for m in NAMES), why2[i]))
    print("%-34s %s" % ("family low", "  ".join("%7.3f" % min(f[m] for f in fam) for m in NAMES)))
    print("%-34s %s" % ("family high", "  ".join("%7.3f" % max(f[m] for f in fam) for m in NAMES)))
    print("%-34s %s" % ("components, family low", "  ".join("%9.3f" % min(f[i] for f in fam) for i in FIG_IDS)))
    print("%-34s %s" % ("components, family high", "  ".join("%9.3f" % max(f[i] for f in fam) for i in FIG_IDS)))
    for k in ("S1", "S2", "S1+S2"):
        line("lattice " + k, lat[k])
    line("direct (carrier stamp, booked)", named["direct"]); line("rigorous (shift, door rate)", named["rigorous"])
    for k in sorted(runs):
        line("run " + k, runs[k])
    line("S1 over (both mean delays off)", sides["S1"]["over"]); line("S2 over (all count loss)", sides["S2"]["over"])
    line("one fact S1 (mean residual)", ofs["S1"]); line("one fact S2 (excess rate)", ofs["S2"])
    print("other figures                      " + "  ".join("%9s" % i for i in FIG_IDS))
    for tag, f in (("truth", truth), ("golden", gold), ("lattice S1", lat["S1"]), ("lattice S2", lat["S2"]), ("lattice S1+S2", lat["S1+S2"]),
                   ("rigorous", named["rigorous"]), ("one fact S1", ofs["S1"]), ("one fact S2", ofs["S2"])):
        print("%-34s %s" % (tag, "  ".join("%9.3f" % f[i] for i in FIG_IDS)))
    print("%-34s %s" % ("family spread", "  ".join("%9.3f" % max(abs(f[i] - gold[i]) for f in fam) for i in FIG_IDS)))
    line("on the 2026 lane mix: golden", gold, R26_IDS); line("on the 2026 lane mix: direct", named["direct"], R26_IDS)
    print("on-time share by carrier and lane type, true ", (100 * t_ont).round(2).tolist())
    print("on-time share by carrier and lane type, gold ", (100 * s1[0][0]).round(2).tolist())
    print("by-exception loss per 1,000 units: true %s gold %s door-count lanes %s" % ((1000 * t_lx).round(2).tolist(),
          (1000 * s2[0]).round(2).tolist(), (1000 * g_ld).round(2).tolist()))
    print("readings of the by-exception loss per 1,000: " + "; ".join("%s %s" % (k, (1000 * r2[k]).round(2).tolist()) for k in
          ("transfer", "claims", "excess", "pooled", "all_loss", "wald1.25", "wald1.5", "waldcal", "sales_only")))
    print("check, predicted and observed (points): golden %s" % "; ".join("%s %.3f against %.3f (standard error %.3f)" % (k, p_, o_, se_) for k, (p_, o_, se_) in g_chk.items()))
    print("check misses: golden %.3f; %s" % (miss(g_chk), "; ".join("%s %.3f" % kv for kv in rivals.items())))
    pl = {"golden": s2_golden(w, mask=~ex), "no stock term": s2_golden(w, controls="S", mask=~ex), "heavy against light": wald(w, 1.25, ~ex),
          "pooled": pooled(w, ~ex)}
    print("counting branches, delivery coefficient per 1,000 (true value nil), mean absolute over carriers: " +
          "; ".join("%s %.2f" % (k, 1000 * np.abs(v).mean()) for k, v in pl.items()))
    print("stock term at the counting branches: %.2f per 1,000 units held, t %.1f" % stock_term(w))
    # ---- forcing: each fitted input moved by its spread across the rebuilds, and by a fifth, with the call under each
    lam0, _, mu0 = fit
    dev = 0.0
    for i in a1:
        fv = fit_delays(w, **{k: x for k, x in V1[i][1].items() if k in dkeys})
        dev = max(dev, abs((1.0 / fv[0]).mean() / (1.0 / lam0).mean() - 1.0), abs((1.0 / fv[2]).mean() / (1.0 / mu0).mean() - 1.0))
    print("mean fitted delays across the rebuilds: within %.1f per cent of the golden's" % (100 * dev))

    def klass(f):
        return tuple(int(sum(f[m] >= x for x in LINES)) for m in NAMES)

    for tag, sc in (("delay rates down by their spread", 1 - dev), ("delay rates up by their spread", 1 + dev),
                    ("delay rates down a fifth", 0.8), ("delay rates up a fifth", 1.2)):
        o_, l_, _, _ = s1_golden(w, scale=sc)
        f = figures_for(o_, l_, r2["gold"], g_ld, W26, W27, N)
        print("%-34s %s  call %s" % (tag, "  ".join("%7.3f" % f[m] for m in NAMES), "holds" if klass(f) == klass(gold) else "moves"))
    for tag, sc in (("loss rates down a fifth", 0.8), ("loss rates up a fifth", 1.2)):
        f = figures_for(r1["gold"][0], r1["gold"][1], r2["gold"] * sc, g_ld, W26, W27, N)
        print("%-34s %s  call %s" % (tag, "  ".join("%7.3f" % f[m] for m in NAMES), "holds" if klass(f) == klass(gold) else "moves"))
    # ---- what the Step-by-Step will carry: the fitted delays and every reading of the on-time share, by carrier
    lam_, pi_, mu_ = fit
    cn = np.bincount(w["car"], minlength=C).astype(float)
    print("consignments by carrier and lane type [direct, cross-dock]: %s; total %d" % (N.astype(int).tolist(), int(N.sum())))
    lag = ~w["prompt"]
    print("share of handheld confirmations made at once, by carrier: fitted %s, in the world %s" % (
        (np.bincount(w["car"], weights=pi_, minlength=C) / cn).round(3).tolist(),
        (np.bincount(w["car"], weights=w["prompt"].astype(float), minlength=C) / cn).round(3).tolist()))
    print("mean lag of the other confirmations, minutes, by carrier: fitted %s, in the world %s" % (
        (np.bincount(w["car"], weights=1.0 / lam_, minlength=C) / cn).round(1).tolist(),
        (np.bincount(w["car"][lag], weights=w["A"][lag], minlength=C) / np.bincount(w["car"][lag], minlength=C)).round(1).tolist()))
    sn = np.bincount(w["st"], minlength=2).astype(float)
    print("mean desk check-in delay, minutes, by lane type [direct, cross-dock]: fitted %s, in the world %s" % (
        (np.bincount(w["st"], weights=1.0 / mu_, minlength=2) / sn).round(1).tolist(),
        (np.bincount(w["st"], weights=w["B"], minlength=2) / sn).round(1).tolist()))
    print("mean delay behind the gate arrival, minutes, by carrier: handheld %s, desk %s, the earlier of the two %s" % (
        (np.bincount(w["car"], weights=w["A"], minlength=C) / cn).round(1).tolist(),
        (np.bincount(w["car"], weights=w["B"], minlength=C) / cn).round(1).tolist(),
        (np.bincount(w["car"], weights=np.minimum(w["A"], w["B"]), minlength=C) / cn).round(1).tolist()))
    print("share of consignments whose handheld confirmation is the earlier stamp, by carrier: %s" % (
        (np.bincount(w["car"], weights=(D < 0).astype(float), minlength=C) / cn).round(3).tolist()))

    def otc(o):
        return (100.0 * (o * N).sum(1) / N.sum(1)).round(2).tolist()

    print("on-time share at the gate by carrier, per cent: true %s" % otc(t_ont))
    for k, tag in (("gold", "golden"), ("P", "carrier stamp"), ("R", "desk stamp"), ("min", "earlier stamp"), ("shift", "two-way shift"),
                   ("meanres", "earlier stamp less its mean residual"), ("flat", "delay model, one kernel"), ("generous", "both mean delays off"),
                   ("cut20", "stamps within 20 minutes"), ("cut45", "stamps within 45 minutes"), ("ties", "stamps within 2 minutes")):
        print("  on-time share, %-38s %s" % (tag, otc(r1[k][0])))
    print("on-time share at the gate across the admitted rebuilds, K1 to K6: low %s high %s" % (
        np.min([otc(s1[i][0]) for i in a1], axis=0).round(2).tolist(), np.max([otc(s1[i][0]) for i in a1], axis=0).round(2).tolist()))
    print("by-exception loss per 1,000 across the admitted rebuilds, K1 to K6: low %s high %s" % (
        (1000 * np.min([s2[i] for i in a2], axis=0)).round(2).tolist(), (1000 * np.max([s2[i] for i in a2], axis=0)).round(2).tolist()))
    # ---- every coded route priced on both rubrics (corelib's own scoring, on the figures and bands of the spec)
    lat_k = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs_, _ = corelib._figures(spec, lat_k)
    gcall = corelib._calls(spec, {m: gold[m] for m in NAMES})

    def price(f):
        right = corelib._calls(spec, {m: f[m] for m in NAMES}) == gcall
        val = lambda g: f[g["member"]] if g["member"] is not None else f[g["id"]]
        landed = [g["id"] for g in figs_ if corelib._earned(g, val(g))]
        return right, corelib._score(figs_, right, val), corelib._score_v4(figs_, right, val, apply_ecf=True), landed

    priced = dict(("run " + k, v) for k, v in runs.items())
    priced.update({"one fact S1 (mean residual)": ofs["S1"], "one fact S2 (excess rate)": ofs["S2"],
                   "S1 over (both mean delays off)": sides["S1"]["over"], "S2 over (all count loss)": sides["S2"]["over"],
                   "direct": named["direct"], "rigorous": named["rigorous"], "partial: no stock term": F("gold", "sales_only")})
    for i, (name, v) in enumerate(V1):                 # a rebuild the data reject, filed all the same beside the other step's golden
        if not adm1[i]:
            priced["rejected reading: " + name[:44]] = figures_for(s1[i][0], s1[i][1], s2[0], g_ld, W26, W27, N)
    for i in range(len(s2)):
        if not adm2[i]:
            priced["rejected fit: " + name2[i][:44]] = figures_for(s1[0][0], s1[0][1], s2[i], g_ld, W26, W27, N)
    for k in sorted(priced):
        right, hs, v4, landed = price(priced[k])
        print("priced %-60s call %-5s house %5.1f  v4-ECF %5.1f  lands %s" % (k, "right" if right else "wrong", hs, v4, ", ".join(landed) or "none"))
    line("partial: no stock term", F("gold", "sales_only"))
    print("%-34s %s" % ("partial: no stock term", "  ".join("%9.3f" % F("gold", "sales_only")[i] for i in FIG_IDS)))
    # ================= the stage 4 judge's five findings: the figures and refusals the answer blocks owe ===========
    S4 = {}
    ix = {name: i for i, (name, _) in enumerate(V1)}

    def rate_s1(i):
        return figures_for(s1[i][0], s1[i][1], s2[0], g_ld, W26, W27, N)

    # ---- 1. where the grid's cells sit
    print("where the grid's cells sit: on-time share at the gate K1 to K6 | the three two-stamp statistics, predicted less observed in "
          "standard errors | points of the earlier stamps the cells put on the other side of the slot end | the battery's ruling")
    S4["grid"] = {}
    for tag, name, hh, node in (("cells ending on the slot end, 2 minutes (the golden)", "the golden", 2.0, False),
                                ("cells ending on the slot end, 1 minute", "grid of 1 minute", 1.0, False),
                                ("cells ending on the slot end, half a minute", "grid of half a minute", 0.5, False),
                                ("a cell centred on the slot end and counted on time, 2 minutes", "grid of 2 minutes, a cell centred on the slot end and counted on time", 2.0, True),
                                ("a cell centred on the slot end and counted on time, 1 minute", "grid of 1 minute, a cell centred on the slot end and counted on time", 1.0, True),
                                ("a cell centred on the slot end and counted on time, half a minute", "grid of half a minute, a cell centred on the slot end and counted on time", 0.5, True)):
        i = ix[name]
        wrongside = 100.0 * float(((om > 0) & (om < hh / 2.0)).mean()) if node else 0.0
        S4["grid"][tag] = {"on_time": otc_(s1[i][0]).tolist(), "z": zs(s1[i][2]), "wrong_side_points": wrongside, "admitted": bool(adm1[i]),
                           "rate": [rate_s1(i)[m] for m in NAMES]}
        print("  %-66s %s | %s | %.3f | %s" % (tag, " ".join("%6.2f" % x for x in otc_(s1[i][0])), " ".join("%5.1f" % z for z in zs(s1[i][2])),
              wrongside, "admitted" if adm1[i] else "REJECTED"))
    # ---- 2. the forcing sentence: each fitted delay moved on its own and both together
    fo, fe = fit_delays(w, rows=odd), fit_delays(w, rows=~odd)
    md = lambda fv: (float(((1 - fv[1]) / fv[0]).mean()), float((1.0 / fv[2]).mean()))     # mean driver delay (at-once drops at nought), mean desk delay
    d_all, d_odd, d_even = md(fit), md(fo), md(fe)
    io_, ie_ = ix["delays fitted on the odd days"], ix["delays fitted on the even days"]
    S4["delay_spread"] = {"mean_driver_delay": {"all": d_all[0], "odd": d_odd[0], "even": d_even[0]},
                          "mean_desk_delay": {"all": d_all[1], "odd": d_odd[1], "even": d_even[1]},
                          "apart_per_cent": [100 * abs(d_odd[0] / d_even[0] - 1), 100 * abs(d_odd[1] / d_even[1] - 1)],
                          "rate_odd": [rate_s1(io_)[m] for m in NAMES], "rate_even": [rate_s1(ie_)[m] for m in NAMES]}
    print("the delays' measured spread, fitted on the odd days and on the even days: mean driver delay %.2f and %.2f minutes (%.1f per cent apart; "
          "%.2f on all days), mean desk delay %.2f and %.2f minutes (%.1f per cent apart; %.2f on all days)" % (
              d_odd[0], d_even[0], 100 * abs(d_odd[0] / d_even[0] - 1), d_all[0], d_odd[1], d_even[1], 100 * abs(d_odd[1] / d_even[1] - 1), d_all[1]))
    cnc = np.bincount(w["car"], minlength=C).astype(float)
    bc = lambda fv: (np.bincount(w["car"], weights=(1 - fv[1]) / fv[0], minlength=C) / cnc, np.bincount(w["car"], weights=1.0 / fv[2], minlength=C) / cnc)
    (do_, ko_), (de_, ke_) = bc(fo), bc(fe)
    S4["delay_spread"]["by_carrier"] = {"driver_odd": do_.tolist(), "driver_even": de_.tolist(), "desk_odd": ko_.tolist(), "desk_even": ke_.tolist(),
                                        "driver_apart_per_cent": (100 * np.abs(do_ / de_ - 1)).tolist(), "desk_apart_per_cent": (100 * np.abs(ko_ / ke_ - 1)).tolist()}
    print("the same by carrier, K1 to K6: mean driver delay on the odd days %s, on the even days %s (%.1f to %.1f per cent apart); mean desk delay "
          "%s and %s (%.1f to %.1f per cent apart)" % (do_.round(2).tolist(), de_.round(2).tolist(), 100 * np.abs(do_ / de_ - 1).min(), 100 * np.abs(do_ / de_ - 1).max(),
                                                      ko_.round(2).tolist(), ke_.round(2).tolist(), 100 * np.abs(ko_ / ke_ - 1).min(), 100 * np.abs(ko_ / ke_ - 1).max()))
    print("%-44s %s" % ("the 2027 rate, delays from the odd days", "  ".join("%7.3f" % rate_s1(io_)[m] for m in NAMES)))
    print("%-44s %s" % ("the 2027 rate, delays from the even days", "  ".join("%7.3f" % rate_s1(ie_)[m] for m in NAMES)))
    S4["forcing"] = {}
    for tag, st in (("driver's delay shortened a fifth", (0.8, 1.0, 1.0)), ("driver's delay lengthened a fifth", (1.2, 1.0, 1.0)),
                    ("desk's delay shortened a fifth", (1.0, 0.8, 1.0)), ("desk's delay lengthened a fifth", (1.0, 1.2, 1.0)),
                    ("both delays shortened a fifth", (0.8, 0.8, 1.0)), ("both delays lengthened a fifth", (1.2, 1.2, 1.0)),
                    ("both delays shortened a tenth", (0.9, 0.9, 1.0)), ("both delays lengthened a tenth", (1.1, 1.1, 1.0)),
                    ("at-once share down a fifth", (1.0, 1.0, 0.8)), ("at-once share up a fifth", (1.0, 1.0, 1.2))):
        o_, l_, _, _ = s1_golden(w, stretch=st)
        f = figures_for(o_, l_, r2["gold"], g_ld, W26, W27, N)
        S4["forcing"][tag] = {"stretch": list(st), "rate": [f[m] for m in NAMES], "holds": klass(f) == klass(gold)}
        print("%-44s %s  call %s" % (tag, "  ".join("%7.3f" % f[m] for m in NAMES), "holds" if klass(f) == klass(gold) else "moves"))
    # ---- 3. the earlier stamp less its mean residual: two refusals
    means = {"from the earlier stamp": arrivals["earlier stamp less its mean residual"], "from the check-in": w["oR"] - 1.0 / mu_f,
             "from the confirmation": w["oP"] - (1 - pi_f) / lam_f}
    rec_ = {"from the earlier stamp": s1[0][0], "from the check-in": s1[ix["the check-in alone, deconvolved by the desk's delay"]][0],
            "from the confirmation": s1[ix["the confirmation alone, deconvolved by the driver's delay"]][0]}
    S4["mean_shift_by_stamp"] = {k: otc_(by_group(w, (x > 0).astype(float))[0]).tolist() for k, x in means.items()}
    S4["recovered_by_stamp"] = {k: otc_(x).tolist() for k, x in rec_.items()}
    for k in means:
        print("a stamp less its mean delay, on-time share K1 to K6, %-24s %s" % (k, " ".join("%6.2f" % x for x in S4["mean_shift_by_stamp"][k])))
    for k in rec_:
        print("the recovered distribution, on-time share K1 to K6, %-24s %s" % (k, " ".join("%6.2f" % x for x in S4["recovered_by_stamp"][k])))
    # ---- 3 and 4. which check refuses which rival
    print("rival arrivals put back through the fitted delays: share of earlier stamps after the slot end predicted against the record's | the three "
          "statistics, predicted less observed in standard errors | the earlier stamp's histogram, chi-square on bins less 12 against the 1 per "
          "cent point | the same for Cargas Levantia | for Meseta Carga | share of the refusal level | refused by | the three statistics' total miss in points")
    S4["rivals"] = {}
    S4["check_points"] = {"what": "the three statistics' total miss in points: the golden's own prediction, and each rival under its own "
                                  "model of arrival and stamps (the line `check misses`)", "golden": miss(g_chk), "rivals": dict(rivals)}
    for k, (chk, x2, bins) in tests.items():
        z = zs(chk)
        df = int(bins.sum()) - 12
        by = [t for t, bad in (("the statistics", max(abs(v) for v in z) > 2.576), ("the histogram", float(x2.sum()) > chi2_point(df))) if bad]
        car_ = {m: (float(x2[2 * c:2 * c + 2].sum()), int(bins[2 * c:2 * c + 2].sum()) - 2) for c, m in enumerate(NAMES)}
        S4["rivals"][k] = {"level": [chk["level"][0], chk["level"][1]], "z": z, "chi2": float(x2.sum()), "df": df, "point": chi2_point(df),
                           "by_carrier": {m: [v[0], v[1], chi2_point(v[1])] for m, v in car_.items()}, "refused_by": by,
                           "ratio": ratio(chk, float(x2.sum()), df), "miss_points": miss(chk)}
        print("  %-66s %6.3f against %6.3f | %s | %6.0f on %d against %.0f | %5.0f on %d against %.0f | %5.0f on %d against %.0f | %6.2f | %s | %.3f" % (
            k, chk["level"][0], chk["level"][1], " ".join("%6.1f" % v for v in z), x2.sum(), df, chi2_point(df),
            car_["K2"][0], car_["K2"][1], chi2_point(car_["K2"][1]), car_["K4"][0], car_["K4"][1], chi2_point(car_["K4"][1]),
            ratio(chk, float(x2.sum()), df), " and ".join(by) or "neither", miss(chk)))
    fz = zs(f_chk)
    print("  %-66s %6.3f against %6.3f | %s | %6.0f on %d against %.0f | share of the refusal level %.2f" % (
        "delay model applied row by row", f_chk["level"][0], f_chk["level"][1], " ".join("%6.1f" % v for v in fz), f_gof[0], f_gof[1] - 12,
        chi2_point(f_gof[1] - 12), ratios["delay model applied row by row"]))
    gz = zs(g_chk)
    print("  %-66s %6.3f against %6.3f | %s | %6.0f on %d against %.0f | share of the refusal level %.2f" % (
        "the golden (its histogram is the one it was fitted to)", g_chk["level"][0], g_chk["level"][1], " ".join("%6.1f" % v for v in gz),
        s1[0][3][0], s1[0][3][1] - 12, chi2_point(s1[0][3][1] - 12), g_ratio))
    S4["golden_check"] = {"z": gz, "chi2": s1[0][3][0], "df": s1[0][3][1] - 12, "point": chi2_point(s1[0][3][1] - 12), "ratio": g_ratio}
    # ---- 4. the two-way regression: its constant as coded, and matched to the record
    al0, be0, ca0, cb0, _, _ = two_way_effects(w)
    cut = min(np.quantile(al0[ca0 > 0], 0.10), np.quantile(be0[cb0 > 0], 0.10))
    fm = F("matched", "gold")
    S4["two_way"] = {"coded": {"mean_shift_driver": float(al.mean()), "mean_shift_desk": float(be.mean()),
                               "cells_floored": [int(((al0 - cut) < 0)[ca0 > 0].sum()), int((ca0 > 0).sum()), int(((be0 - cut) < 0)[cb0 > 0].sum()), int((cb0 > 0).sum())],
                               "on_time": otc_(r1["shift"][0]).tolist(), "rate_golden_loss": [F("shift", "gold")[m] for m in NAMES],
                               "rate_door_loss": [named["rigorous"][m] for m in NAMES],
                               "on_time_shifted_confirmation": otc_(by_group(w, ((w["oP"] - al) > 0).astype(float))[0]).tolist(),
                               "on_time_shifted_check_in": otc_(by_group(w, ((w["oR"] - be) > 0).astype(float))[0]).tolist(),
                               "disagreement_sd": float(np.std((w["oP"] - al) - (w["oR"] - be)))},
                     "matched": {"mean_shift_driver": shifts_m[0], "mean_shift_desk": shifts_m[1], "on_time": otc_(r1["matched"][0]).tolist(),
                                 "rate_golden_loss": [fm[m] for m in NAMES],
                                 "on_time_shifted_confirmation": otc_(by_group(w, (sP_m > 0).astype(float))[0]).tolist(),
                                 "on_time_shifted_check_in": otc_(by_group(w, (sR_m > 0).astype(float))[0]).tolist(),
                                 "disagreement_sd": float(np.std(sP_m - sR_m))}}
    T = S4["two_way"]
    print("two-way regression, the constant as coded (the smaller of the two sets' tenth centiles off both, effects below nought set to nought: "
          "%d of %d driver cells and %d of %d desk cells): mean shift %.2f minutes on the confirmation and %.2f on the check-in" % (
              tuple(T["coded"]["cells_floored"]) + (T["coded"]["mean_shift_driver"], T["coded"]["mean_shift_desk"])))
    print("two-way regression, the constant matched to the record's share of earlier stamps after the slot end: mean shift %.2f minutes on the "
          "confirmation and %.2f on the check-in" % (T["matched"]["mean_shift_driver"], T["matched"]["mean_shift_desk"]))
    for k, tag in (("coded", "constant as coded"), ("matched", "constant matched")):
        print("  %-18s on-time share K1 to K6 %s | the 2027 rate with the golden's loss fit %s" % (
            tag, " ".join("%6.2f" % x for x in T[k]["on_time"]), " ".join("%6.3f" % x for x in T[k]["rate_golden_loss"])))
        print("  %-18s the two shifted stamps disagree by %.1f minutes a consignment (standard deviation); on-time share from the shifted "
              "confirmation alone %s, from the shifted check-in alone %s" % (tag, T[k]["disagreement_sd"],
              " ".join("%6.2f" % x for x in T[k]["on_time_shifted_confirmation"]), " ".join("%6.2f" % x for x in T[k]["on_time_shifted_check_in"])))
    # ---- one step lost, the other made by any admitted rebuild: every wrong estimator of a step priced beside each
    # admitted rebuild of the other step (the lattice and the run routes pair it with the golden or one other fit)
    print("one step lost and the other made by any admitted rebuild: wrong calls of the pairings | house rubric low to high | v4-ECF low to high | "
          "pairings over 50 on either | the dearest pairing and what it lands")
    S4["cross"] = {}
    tags1 = (("P", "the carrier stamp"), ("R", "the desk stamp"), ("min", "the earlier stamp"), ("cut20", "stamps within 20 minutes"),
             ("cut45", "stamps within 45 minutes"), ("ties", "stamps within 2 minutes"), ("generous", "both mean delays taken off"),
             ("shift", "two-way regression, constant as coded"), ("matched", "two-way regression, constant matched to the record"),
             ("flat", "delay model applied row by row"), ("meanres", "the earlier stamp less its mean residual"))
    tags2 = (("booked", "the booked shortages"), ("transfer", "the door rate carried over"), ("claims", "the claims"),
             ("all_loss", "all count loss"), ("pooled", "the pooled rate"), ("wald1.25", "heavy against light at 1.25"),
             ("wald1.5", "heavy against light at 1.50"), ("excess", "the excess over the counting branches' loss per unit sold"))
    for step, tags in (("stamps", tags1), ("loss", tags2)):
        for key, tag in tags:
            if step == "stamps":
                ps = [(name2[k], price(figures_for(r1[key][0], r1[key][1], s2[k], g_ld, W26, W27, N))) for k in a2]
            else:
                ps = [(V1[i][0], price(figures_for(s1[i][0], s1[i][1], r2[key], g_ld, W26, W27, N))) for i in a1]
            top = max(ps, key=lambda t: (t[1][1], t[1][2]))
            over = sum(1 for _, t in ps if max(t[1], t[2]) > 50.0)
            S4["cross"]["%s: %s" % (step, tag)] = {"pairings": len(ps), "wrong_calls": sum(1 for _, t in ps if not t[0]),
                                                   "house": [min(t[1] for _, t in ps), max(t[1] for _, t in ps)],
                                                   "v4": [min(t[2] for _, t in ps), max(t[2] for _, t in ps)], "over_50": over,
                                                   "over_50_with": [n for n, t in ps if max(t[1], t[2]) > 50.0],
                                                   "each": [{"with": n, "call_right": t[0], "house": t[1], "v4": t[2], "lands": t[3]} for n, t in ps],
                                                   "dearest": {"with": top[0], "house": top[1][1], "v4": top[1][2], "lands": top[1][3]}}
            print("  %-6s %-56s %2d of %2d wrong | %5.1f to %5.1f | %5.1f to %5.1f | %2d over 50 | with %s: %s" % (
                step, tag, sum(1 for _, t in ps if not t[0]), len(ps), min(t[1] for _, t in ps), max(t[1] for _, t in ps),
                min(t[2] for _, t in ps), max(t[2] for _, t in ps), over, top[0], ", ".join(top[1][3]) or "none"))
            if over:
                print("         over 50 with: %s" % "; ".join("%s (%.1f, %.1f: %s)" % (n, t[1], t[2], ", ".join(x for x in t[3] if x.startswith("R27")))
                                                              for n, t in ps if max(t[1], t[2]) > 50.0))
    # ---- 5. the stock term's t on branch-clustered errors
    S4["stock_term"] = {"per_1000": float(stock_term(w)[0]), "t_classical": float(stock_term(w)[1]), "t_branch_clustered": float(stock_term_cluster(w)[1])}
    print("stock term at the counting branches, errors clustered on the branch: %.2f per 1,000 units held, t %.1f" % stock_term_cluster(w))
    spec["stage4"] = S4
    return spec


if __name__ == "__main__":
    sys.exit(corelib.run(main()))
